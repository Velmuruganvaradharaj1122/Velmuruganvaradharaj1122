"""Regenerate the profile graphics with the standard library and GitHub public data."""
import json
from html import escape as html_escape
import os
import re
import time
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from urllib.parse import quote
from urllib.request import Request, urlopen
from xml.etree import ElementTree

from art3d import AMBER, BLUE, CORAL, PURPLE, TEAL
from pixel_cards import calendar_card, project_card, stats_card
from pixel_room import phase_at, room, song_for, status_bar

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / 'assets/profile'
LOGIN = os.getenv('GITHUB_REPOSITORY_OWNER', 'Velmuruganvaradharaj1122')
COLORS = ['#23334a', '#245863', '#258e86', '#4bceb0', '#9cffe0']
# Finished projects, three per row: repository, title (13 letters at most), description, language, scene, live page.
PAGES = 'https://velmuruganvaradharaj1122.github.io/'
PROJECTS = [
    ('Know_You', 'KNOW YOU', 'Your GitHub and LinkedIn network as an interactive 3D city.', 'TypeScript', 'city', PAGES + 'Know_You/'),
    ('Digital-seller', 'SAREE STORE', 'Handloom saree shop with filters, cart, wishlist and admin demo.', 'JavaScript', 'shop', PAGES + 'Digital-seller/'),
    ('Chatbot_ai', 'CHATBOT', 'Chat assistant with voice input, dark mode and chat export.', 'JavaScript', 'chat', PAGES + 'Chatbot_ai/bot.html'),
    ('Memory_game', 'MEMORY GAME', 'Flip and match the cards in a quick, responsive browser game.', 'JavaScript', 'memory', PAGES + 'Memory_game/'),
    ('Todo_app', 'MONEY TRACKER', 'Track income, expenses and balance, saved in your browser.', 'JavaScript', 'money', PAGES + 'Todo_app/'),
    ('Movie_search_app', 'MOVIE SEARCH', 'Search films, open the details and keep your favourites.', 'React', 'movie', None),
    ('Shopping-Cart-Application', 'SHOPPING CART', 'Product list and cart with quantities and live totals.', 'React', 'cart', None),
    ('Digital-clock', 'DIGITAL CLOCK', 'A clean clock that updates every second.', 'JavaScript', 'clock', None),
    ('word_game_python', 'WORD GAME', 'Guess the hidden word in the terminal with colour hints.', 'Python', 'words', None),
]
INDIA = timezone(timedelta(hours=5, minutes=30))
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


def latest_commit():
    """The newest commit a person made in one of the listed projects."""
    fields = """{ nameWithOwner defaultBranchRef { target { ... on Commit { history(first: 10) { nodes {
        messageHeadline committedDate author { name } } } } } } }"""
    query = 'query { ' + ' '.join(f'r{i}: repository(owner: "{LOGIN}", name: "{project[0]}") {fields}' for i, project in enumerate(PROJECTS)) + ' }'
    result = json.loads(fetch('https://api.github.com/graphql', json.dumps({'query': query}).encode()))
    found = []
    for index, project in enumerate(PROJECTS):
        repo = (result.get('data') or {}).get(f'r{index}') or {}
        for commit in (((repo.get('defaultBranchRef') or {}).get('target') or {}).get('history') or {}).get('nodes', []):
            if '[bot]' not in (commit['author'].get('name') or '') and not commit['messageHeadline'].startswith('Merge '):
                found.append((commit['committedDate'], project[0], commit['messageHeadline']))
                break
    if not found:
        raise ValueError('GitHub did not return any project commits')
    newest = max(found, key=lambda item: datetime.fromisoformat(item[0].replace('Z', '+00:00')))
    return {'repo': newest[1], 'message': newest[2]}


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


def render(total, days, repos, followers, commit, now):
    last = max(days)
    active = sum(level > 0 for level in days.values())
    for value in [repos, followers, active]:
        if type(value) is not int or value < 0:
            raise ValueError('Invalid GitHub statistics')
    heat_path, stats_path = ASSETS / 'calendar.svg', ASSETS / 'stats.svg'
    readme_path = ROOT / 'README.md'
    heat_svg = calendar_card(total, days, COLORS)
    stats = stats_card([(repos, 'Public repositories'), (followers, 'Followers'), (active, 'Active days')])
    week = [days.get(last - timedelta(days=6 - i), 0) for i in range(7)]
    project = next(item for item in PROJECTS if item[0] == commit['repo'])
    state = {**commit, 'title': project[1].title(), 'phase': phase_at(now.hour), 'song': song_for(phase_at(now.hour), now.date()), 'week': week, 'awake': days.get(now.date(), 0) > 0}
    scene, status = room(state), status_bar(state)
    for svg in [heat_svg, stats, scene, status]:
        ElementTree.fromstring(svg)
    md = readme_path.read_text(encoding='utf8')
    generated = {heat_path: heat_svg, stats_path: stats, readme_path: md, ASSETS / 'room.svg': scene, ASSETS / 'status.svg': status,
                 ASSETS / 'live.json': json.dumps(commit, indent=2) + '\n'}
    rows = []
    for start in range(0, len(PROJECTS), 3):
        tiles, buttons = [], []
        for index, (repo, title, description, language, view, live) in enumerate(PROJECTS[start:start + 3], start):
            code = f'https://github.com/{LOGIN}/{repo}'
            card = project_card(title, description, language, [TEAL, AMBER, BLUE, CORAL, PURPLE][index % 5], view, bool(live))
            ElementTree.fromstring(card)
            path = ASSETS / f'project-{repo}.svg'
            generated[path] = card
            alt = html_escape(f'{title.title()}: {description}', quote=True)
            tiles.append(f'<a href="{live or code}"><img src="./assets/profile/{path.name}" width="32%" alt="{alt}" /></a>')
            if live:
                buttons.append(f'<a href="{live}"><img src="./assets/profile/tile-demo.svg" width="16%" alt="{title.title()} live demo" /></a>'
                               f'<a href="{code}"><img src="./assets/profile/tile-code.svg" width="16%" alt="{title.title()} code" /></a>')
            else:
                buttons.append(f'<a href="{code}"><img src="./assets/profile/tile-code-wide.svg" width="32%" alt="{title.title()} code" /></a>')
        rows.append('<p align="center">\n' + '\n'.join(tiles) + '\n<br/>\n' + '\n'.join(buttons) + '\n</p>')
    section = '<!-- PROJECTS:START -->\n' + '\n\n'.join(rows) + '\n<!-- PROJECTS:END -->'
    md, count = re.subn(r'<!-- (PINNED_)?PROJECTS:START -->.*?<!-- (PINNED_)?PROJECTS:END -->', lambda _: section, md, flags=re.S)
    if count != 1:
        raise ValueError('Missing project section in README')
    for name, alt in [('calendar', f'{total} contributions in the year ending {last}.'),
                      ('stats', f'{repos} public repositories, {followers} followers and {active} active days as of {last}.')]:
        start = f'<img src="./assets/profile/{name}.svg" width="100%" alt="'
        md = replace_one(md, re.escape(start) + '[^"]*"', start + alt + '"')
    md = replace_one(md, r'<sub>(?:Snapshot from|Last updated) [0-9]+ [A-Za-z]+ [0-9]{4}', f'<sub>Last updated {last:%d %B %Y}')
    title, artists = state['song']
    link = 'https://open.spotify.com/search/' + quote(f"{title} {artists.split(',')[0]}")
    bar = f'<a href="{link}"><img align="right" src="./assets/profile/status.svg" width="400" alt="Listen to {html_escape(title)} on Spotify" /></a>'
    md = replace_one(md, r'<a href="[^"]*"><img align="right" src="\./assets/profile/status\.svg"[^>]*></a>', bar)
    generated[readme_path] = md
    return generated


if __name__ == '__main__':
    user = json.loads(fetch(f'https://api.github.com/users/{LOGIN}'))
    total, days = calendar()
    try:
        commit = latest_commit()
    except (OSError, KeyError, TypeError, ValueError) as error:
        print(f'Keeping the last known commit: {error}')
        commit = json.loads((ASSETS / 'live.json').read_text(encoding='utf8'))
    files = render(total, days, user['public_repos'], user['followers'], commit, datetime.now(INDIA))
    for path, content in files.items():
        path.write_text(content, encoding='utf8', newline='\n')
    print(f"Through {max(days)}: {total} contributions, {sum(v > 0 for v in days.values())} active days, "
          f"{user['public_repos']} public repositories, {user['followers']} followers.")

