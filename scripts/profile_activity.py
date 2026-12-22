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

from art3d import AMBER, BLUE, CORAL, PURPLE, TEAL, calendar_card, project_card, stats_card

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / 'assets/profile'
LOGIN = os.getenv('GITHUB_REPOSITORY_OWNER', 'Velmuruganvaradharaj1122')
COLORS = ['#23334a', '#245863', '#258e86', '#4bceb0', '#9cffe0']
# Shown until repositories are pinned on GitHub.
FEATURED = [
    {'name': 'Know_You', 'description': 'A browser-based digital city simulator with community chat and interactive 3D assets.',
     'primaryLanguage': {'name': 'TypeScript'}},
    {'name': 'Digital-seller', 'description': 'Responsive handloom saree storefront with search, filters, cart, wishlist and a browser-local admin demo.',
     'primaryLanguage': {'name': 'JavaScript'}},
]
LIVE_DEMOS = {name: f'https://velmuruganvaradharaj1122.github.io/{name}/' for name in ['Know_You', 'Digital-seller']}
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
    for value in [repos, followers, active]:
        if type(value) is not int or value < 0:
            raise ValueError('Invalid GitHub statistics')
    heat_path, stats_path = ASSETS / 'calendar.svg', ASSETS / 'stats.svg'
    readme_path = ROOT / 'README.md'
    heat_svg = calendar_card(total, days, COLORS)
    stats = stats_card([(repos, 'Public repositories'), (followers, 'Followers'), (active, 'Active days')])
    for svg in [heat_svg, stats]:
        ElementTree.fromstring(svg)
    md = readme_path.read_text(encoding='utf8')
    generated = {heat_path: heat_svg, stats_path: stats, readme_path: md}
    if pinned is not None:
        project_cards = []
        for index, repo in enumerate(pinned or FEATURED):
            name = repo['name']
            url = html_escape(f"https://github.com/{repo.get('nameWithOwner') or LOGIN + '/' + name}", quote=True)
            language = (repo.get('primaryLanguage') or {}).get('name') or 'Software project'
            description = (repo.get('description') or 'A pinned project from my GitHub profile.').strip()
            description = re.sub(r'\s+', ' ', description)
            slug = re.sub(r'[^A-Za-z0-9_.-]+', '-', name).strip('-.')[:80] or 'repository'
            card_path = ASSETS / f'project-{slug}.svg'
            card = project_card(name, description, language, [TEAL, AMBER, BLUE, CORAL, PURPLE][index % 5])
            ElementTree.fromstring(card)
            generated[card_path] = card
            buttons = f'<a href="{url}"><img src="./assets/profile/btn-code.svg" alt="{html_escape(name)} code" /></a>'
            if name in LIVE_DEMOS and (repo.get('nameWithOwner') or LOGIN + '/').split('/')[0].lower() == LOGIN.lower():
                buttons = (f'<a href="{LIVE_DEMOS[name]}"><img src="./assets/profile/btn-demo.svg" '
                           f'alt="{html_escape(name)} live demo" /></a> &nbsp; ' + buttons)
            project_cards.append(f'<p align="center">\n<a href="{url}"><img src="./assets/profile/{card_path.name}" width="100%" '
                                 f'alt="{html_escape(name + ": " + description, quote=True)}" /></a>\n<br/>{buttons}\n</p>')
        section = '<!-- PINNED_PROJECTS:START -->\n' + '\n\n'.join(project_cards) + '\n<!-- PINNED_PROJECTS:END -->'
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

