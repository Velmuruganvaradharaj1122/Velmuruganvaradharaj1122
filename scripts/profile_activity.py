"""Regenerate the profile graphics with the standard library and GitHub public data."""
import json
from html import escape as html_escape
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


def pinned_repositories():
    query = """query($login: String!) {
      user(login: $login) {
        pinnedItems(first: 6, types: REPOSITORY) {
          nodes { ... on Repository {
            name nameWithOwner url description
            primaryLanguage { name }
          } }
        }
      }
    }"""
    payload = json.dumps({'query': query, 'variables': {'login': LOGIN}}).encode()
    result = json.loads(fetch('https://api.github.com/graphql', payload))
    if result.get('errors') or not result.get('data', {}).get('user'):
        raise ValueError('GitHub did not return the pinned repositories')
    nodes = result['data']['user']['pinnedItems']['nodes']
    return [repo for repo in nodes if repo and repo.get('nameWithOwner')]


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


def render(total, days, repos, followers, pinned=None):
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
    generated = {heat_path: heat_svg, stats_path: stats, readme_path: md}
    if pinned is not None:
        project_cards = []
        for repo in pinned:
            name = repo['name']
            full_name = repo['nameWithOwner']
            language = (repo.get('primaryLanguage') or {}).get('name') or 'Software project'
            description = (repo.get('description') or 'A pinned project from my GitHub profile.').strip()
            description = re.sub(r'\s+', ' ', description)
            slug = re.sub(r'[^A-Za-z0-9_.-]+', '-', name).strip('-.')[:80] or 'repository'
            card_path = ASSETS / f'project-{slug}.svg'
            from xml.sax.saxutils import escape
            safe_name, safe_language = map(escape, (name, language))
            card_description = escape(description[:72])
            color = '#add995' if len(name) % 2 else '#89ceff'
            card = (f'<svg xmlns="http://www.w3.org/2000/svg" width="620" height="106" viewBox="0 0 620 106">'
                    f'<path d="M3 0h614v3h3v100h-3v3h-614v-3h-3v-100h3Z" fill="#334755"/>'
                    f'<path d="M4 1h612v3h3v98h-3v3h-612v-3h-3v-98h3Z" fill="#101b26"/>'
                    f'<circle cx="24" cy="24" r="6" fill="{color}"/>'
                    f'<text x="44" y="31" fill="#60f6db" font-family="Consolas,Menlo,monospace" font-weight="700" font-size="18">{safe_name}</text>'
                    f'<text x="600" y="32" fill="#89ceff" font-family="Segoe UI,Arial,sans-serif" font-weight="600" font-size="22" text-anchor="end">↗</text>'
                    f'<text x="18" y="60" fill="#d7eafa" font-family="Segoe UI,Arial,sans-serif" font-weight="500" font-size="15">{card_description}</text>'
                    f'<rect x="19" y="80" width="9" height="9" fill="{color}"/>'
                    f'<text x="38" y="90" fill="#aebfd4" font-family="Consolas,Menlo,monospace" font-size="14">{safe_language}</text></svg>')
            ElementTree.fromstring(card)
            generated[card_path] = card
            project_cards.append(f'<p align="center">\n<a href="https://github.com/{html_escape(full_name, quote=True)}"><img src="./assets/profile/{card_path.name}" width="100%" alt="{html_escape(name, quote=True)} — {html_escape(language, quote=True)}. {html_escape(description, quote=True)}" /></a>\n</p>')
        section = '<!-- PINNED_PROJECTS:START -->\n' + ('\n\n'.join(project_cards) if project_cards else '<p align="center">Pin repositories on GitHub to feature them here.</p>') + '\n<!-- PINNED_PROJECTS:END -->'
        md, count = re.subn(r'<!-- PINNED_PROJECTS:START -->.*?<!-- PINNED_PROJECTS:END -->', lambda _: section, md, flags=re.S)
        if count == 0:
            anchor = '<img src="./assets/profile/repos.svg" width="100%" alt="Selected projects" />'
            if anchor not in md:
                raise ValueError('Missing featured-project section in README')
            md = md.replace(anchor, anchor + '\n\n' + section, 1)
        generated[readme_path] = md
    for name, alt in [('calendar', f'{total} contributions in the year ending {last}.'),
                      ('stats', f'{repos} public repositories, {followers} followers and {active} active days as of {last}.')]:
        start = f'<img src="./assets/profile/{name}.svg" width="100%" alt="'
        md = replace_one(md, re.escape(start) + '[^"]*"', start + alt + '"')
    md = replace_one(md, r'<sub>(?:Snapshot from|Last updated) [0-9]+ [A-Za-z]+ [0-9]{4}', f'<sub>Last updated {last:%d %B %Y}')
    generated[readme_path] = md
    return generated


if __name__ == '__main__':
    user = json.loads(fetch(f'https://api.github.com/users/{LOGIN}'))
    total, days = calendar()
    try:
        pinned = pinned_repositories()
        print(f"Found {len(pinned)} pinned repositories.")
    except (OSError, KeyError, TypeError, ValueError) as error:
        print(f"Keeping the current featured projects because pinned repositories could not be read: {error}")
        pinned = None
    files = render(total, days, user['public_repos'], user['followers'], pinned)
    for path, content in files.items():
        path.write_text(content, encoding='utf8', newline='\n')
    print(f"Through {max(days)}: {total} contributions, {sum(v > 0 for v in days.values())} active days, "
          f"{user['public_repos']} public repositories, {user['followers']} followers.")

