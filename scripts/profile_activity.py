"""Regenerate the profile graphics with the standard library and GitHub public data."""
import json
import os
import re
import time
from datetime import date, datetime, timezone
from pathlib import Path
from urllib.request import Request, urlopen
from xml.etree import ElementTree

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / 'assets/profile'
LOGIN = os.getenv('GITHUB_REPOSITORY_OWNER', 'Velmuruganvaradharaj1122')
COLORS = ['#23334a', '#245863', '#258e86', '#4bceb0', '#9cffe0']
LEVELS = ['NONE', 'FIRST_QUARTILE', 'SECOND_QUARTILE', 'THIRD_QUARTILE', 'FOURTH_QUARTILE']


def fetch(url, payload=None):
    headers = {'User-Agent': 'profile-activity', 'Accept-Language': 'en'}
    if payload is not None:
        headers['Authorization'] = 'Bearer ' + os.environ['GH_TOKEN']
        headers['Content-Type'] = 'application/json'
    request = Request(url, data=payload, headers=headers)
    for attempt in range(3):
        try:
            with urlopen(request, timeout=20) as response:
                return response.read().decode()
        except OSError:
            if attempt == 2:
                raise
            time.sleep(3 * (attempt + 1))


def public_calendar():
    page = fetch(f'https://github.com/users/{LOGIN}/contributions')
    cells = re.findall(r'data-date="([\d-]+)"[^>]*data-level="([0-4])"', page)
    total = re.search(r'([0-9,]+)\s+contributions?\s+in the last year', page)
    if not total:
        raise ValueError('Missing calendar total')
    return int(total[1].replace(',', '')), {date.fromisoformat(d): int(v) for d, v in cells}


def api_calendar():
    query = """query($login: String!) {
      user(login: $login) {
        contributionsCollection {
          contributionCalendar {
            totalContributions
            weeks { contributionDays { date contributionLevel } }
          }
        }
      }
    }"""
    payload = json.dumps({'query': query, 'variables': {'login': LOGIN}}).encode()
    result = json.loads(fetch('https://api.github.com/graphql', payload))
    if result.get('errors'):
        raise ValueError('GitHub did not return a complete calendar')
    cal = result['data']['user']['contributionsCollection']['contributionCalendar']
    days = {date.fromisoformat(day['date']): LEVELS.index(day['contributionLevel'])
            for week in cal['weeks'] for day in week['contributionDays']}
    return cal['totalContributions'], days


def validate(total, days):
    if not 365 <= len(days) <= 372 or (max(days) - min(days)).days + 1 != len(days):
        raise ValueError('Missing calendar days')
    if not 0 <= (datetime.now(timezone.utc).date() - max(days)).days <= 1:
        raise ValueError('Stale calendar')
    active = sum(v > 0 for v in days.values())
    if total < active or bool(total) != bool(active):
        raise ValueError('Inconsistent contribution counts')


def calendar():
    if os.environ.get('GH_TOKEN'):
        try:
            total, days = api_calendar()
            validate(total, days)
            return total, days
        except (OSError, KeyError, TypeError, ValueError):
            print('Using public profile calendar as a fallback.')
    total, days = public_calendar()
    validate(total, days)
    return total, days


def replace_one(text, pattern, value):
    result, count = re.subn(pattern, lambda _: value, text)
    if count != 1:
        raise ValueError(f'Expected one matching field for {pattern}')
    return result


def render(total, days, repos, followers):
    last = max(days)
    active = sum(level > 0 for level in days.values())
    heat_path, stats_path = ASSETS / 'calendar.svg', ASSETS / 'stats.svg'
    readme_path = ROOT / 'README.md'
    heat = heat_path.read_text(encoding='utf8').split('</text>', 2)
    header = replace_one(heat[0], r'>[\d,]+ contributions?$', f'>{total} contributions')
    end = replace_one(heat[1], '>Year ending [^<]+$', '>Year ending '+last.strftime('%d %b %Y'))
    parts = [header, '</text>', end, '</text>']
    offset = (min(days).weekday() + 1) % 7
    columns = (len(days) + offset + 6) // 7
    step = 830 / columns
    for day, level in sorted(days.items()):
        col, row = divmod((day - min(days)).days + offset, 7)
        x = 25 + col * step
        if day.day == 1 and x < 843:
            parts.append(f'<text x="{x:.1f}" y="72" fill="#adbeda" font-family="Segoe UI,Arial,sans-serif" font-size="13">{day:%b}</text>')
        parts.append(f'<rect x="{x:.1f}" y="{84+16*row}" width="12.5" height="12.5" fill="{COLORS[level]}"/>')
    heat_svg = ''.join(parts) + '</svg>'
    stats = stats_path.read_text(encoding='utf8')
    for x, value in zip([110, 330, 550], [repos, followers, active]):
        if type(value) is not int or value < 0:
            raise ValueError('Invalid GitHub statistics')
        pattern = fr'<text x="{x}" y="48"[^>]*>[\d,]+</text>'
        tag = f'<text x="{x}" y="48" fill="#60f6db" font-family="Consolas,Menlo,monospace" font-weight="700" font-size="32" text-anchor="middle">{value}</text>'
        stats = replace_one(stats, pattern, tag)
    for svg in [heat_svg, stats]:
        ElementTree.fromstring(svg)
    md = readme_path.read_text(encoding='utf8')
    for name, alt in [('calendar', f'{total} contributions in the year ending {last}.'),
                      ('stats', f'{repos} public repositories, {followers} followers and {active} active days as of {last}.')]:
        start = f'<img src="./assets/profile/{name}.svg" width="100%" alt="'
        md = replace_one(md, re.escape(start) + '[^"]*"', start + alt + '"')
    md = replace_one(md, r'<sub>(?:Snapshot from|Last updated) [0-9]+ [A-Za-z]+ [0-9]{4}', f'<sub>Last updated {last:%d %B %Y}')
    return {heat_path: heat_svg, stats_path: stats, readme_path: md}


if __name__ == '__main__':
    user = json.loads(fetch(f'https://api.github.com/users/{LOGIN}'))
    total, days = calendar()
    files = render(total, days, user['public_repos'], user['followers'])
    for path, content in files.items():
        path.write_text(content, encoding='utf8', newline='\n')
    print(f"Through {max(days)}: {total} contributions, {sum(v > 0 for v in days.values())} active days, "
          f"{user['public_repos']} public repositories, {user['followers']} followers.")
