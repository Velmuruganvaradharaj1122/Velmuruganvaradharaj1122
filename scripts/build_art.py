"""Rebuild the static 3D artwork. Run by hand after changing a design: python3 scripts/build_art.py"""
import math
import re
from pathlib import Path

from pixel_room import mug, room, runner, status_bar
from art3d import AMBER, BG, BLUE, EDGE, MONO, PURPLE, SANS, TEAL, TEXT, n, shade, spinning_cube, svg, text

ASSETS = Path(__file__).resolve().parents[1] / 'assets/profile'
TECH = [('Languages and interfaces', TEAL, [
            ('typescript', 'TypeScript', 'https://www.typescriptlang.org'), ('javascript', 'JavaScript', 'https://developer.mozilla.org/docs/Web/JavaScript'),
            ('python', 'Python', 'https://www.python.org'), ('react', 'React', 'https://react.dev'), ('tailwindcss', 'Tailwind CSS', 'https://tailwindcss.com')]),
        ('APIs and databases', BLUE, [
            ('fastapi', 'FastAPI', 'https://fastapi.tiangolo.com'), ('nodejs', 'Node.js', 'https://nodejs.org'), ('express', 'Express', 'https://expressjs.com'),
            ('postgresql', 'PostgreSQL', 'https://www.postgresql.org'), ('mysql', 'MySQL', 'https://www.mysql.com'), ('mongodb', 'MongoDB', 'https://www.mongodb.com')]),
        ('Design and delivery', PURPLE, [
            ('git', 'Git', 'https://git-scm.com'), ('github', 'GitHub', 'https://github.com'), ('docker', 'Docker', 'https://www.docker.com'), ('figma', 'Figma', 'https://www.figma.com')])]


def logo_card(slug, name, color, index):
    """A thick card that turns in 3D with an unmodified logo floating above its face.

    Logos come from Devicon (MIT, see assets/icons) and are never redrawn or recoloured.
    """
    source = (ASSETS.parent / f'icons/{slug}.svg').read_text(encoding='utf8')
    box = re.search(r'viewBox="([^"]+)"', source)[1]
    inner = source[source.index('>', source.index('<svg')) + 1:source.rindex('</svg>')]
    css, tilt, stops = '', .24, 24
    delay = -index * .45

    def layer(key, z):
        frames = ''
        for k in range(stops + 1):
            turn = 2 * math.pi * k / stops
            yaw, lift = .62 * math.sin(turn), 5 * math.cos(turn * 2)
            pitch = tilt + .1 * math.cos(turn)
            a, b, d = math.cos(yaw), math.sin(yaw) * math.sin(pitch), math.cos(pitch)
            x, y = z * math.sin(yaw), z * math.cos(yaw) * -math.sin(pitch) + lift
            frames += f'{100 * k / stops:.2f}%{{transform:matrix({a:.3f},{b:.3f},0,{d:.3f},{75 + x:.2f},{74 + y:.2f})}}'
        return f'@keyframes {key}{{{frames}}}.{key}{{animation:{key} 7s linear {delay:.2f}s infinite;transform:matrix(.86,.12,0,.96,{75 + z * .5:.1f},{74 - z * .2:.1f})}}'

    body = '<ellipse class="sd" cx="75" cy="146" rx="42" ry="5" fill="#000" opacity=".45"/>'
    for i in range(9):
        css += layer(f'z{i}', -12 + i * 1.5)
        body += f'<rect class="z{i}" x="-48" y="-48" width="96" height="96" rx="14" fill="{shade(color, .38 + .03 * i)}"/>'
    css += layer('zf', 1.5) + layer('zl', 15)
    css += ('@keyframes sd{50%{transform:scaleX(.8)}}.sd{transform-origin:75px 146px;animation:sd 3.5s ease-in-out infinite}'
            '@keyframes gl{0%,60%{transform:translateX(-120px)}100%{transform:translateX(130px)}}.gl{animation:gl 7s ease-in ' + f'{delay:.2f}s infinite}}')
    body += (f'<g class="zf"><rect x="-48" y="-48" width="96" height="96" rx="14" fill="#f6f9ff" stroke="{color}" stroke-width="3"/>'
             '<clipPath id="f"><rect x="-46" y="-46" width="92" height="92" rx="12"/></clipPath>'
             '<ellipse cx="0" cy="34" rx="25" ry="4" fill="#0b1424" opacity=".12"/>'
             f'<g clip-path="url(#f)"><path class="gl" d="M-10-60h26l-30 120h-26Z" fill="{color}" opacity=".28"/></g></g>'
             f'<g class="zl"><svg x="-30" y="-32" width="60" height="60" viewBox="{box}">{inner}</svg></g>')
    body += text(75, 172, name, TEXT, 16, SANS, 600, 'middle')
    return svg(150, 182, f'<rect width="150" height="182" rx="10" fill="{BG}"/>' + body, css, name)


def mini_logo(slug, name, index):
    """An unmodified logo that gently bobs and turns."""
    source = (ASSETS.parent / f'icons/{slug}.svg').read_text(encoding='utf8')
    box = re.search(r'viewBox="([^"]+)"', source)[1]
    inner = source[source.index('>', source.index('<svg')) + 1:source.rindex('</svg>')]
    turn = {'react': 'rotate(360deg)'}.get(slug)
    css = (f'@keyframes m{{to{{transform:{turn}}}}}.m{{animation:m 8s linear infinite;transform-origin:32px 32px}}' if turn else
           f'@keyframes m{{0%,100%{{transform:translateY(3px) scaleX(1)}}50%{{transform:translateY(-3px) scaleX(.78)}}}}.m{{animation:m 3s ease-in-out {-index * .6:.1f}s infinite;transform-origin:32px 32px}}')
    return svg(64, 64, f'<g class="m"><svg x="6" y="6" width="52" height="52" viewBox="{box}">{inner}</svg></g>', css, name)


def tech_section():
    out = []
    for title, _, items in TECH:
        cards = []
        for slug, name, url in items:
            cards.append(f'<a href="{url}"><img src="./assets/profile/logo-{slug}.svg" width="15%" alt="{name}" title="{name}" /></a>')
        out.append(f'<p align="center">\n<strong>{title}</strong><br/><br/>\n' + '\n'.join(cards) + '\n</p>')
    return '\n\n'.join(out)


def header(title, color):
    css, cube = spinning_cube(30, 28, 17, color, 2.4)
    css += '@keyframes run{from{transform:translateX(0)}to{transform:translateX(var(--w))}}.u{animation:run 4s ease-in-out infinite alternate}'
    start = 66 + len(title) * 14.5 + 24
    layers = ''.join(text(62 + k, 36 + k, title, shade(color, .35), 25, MONO, 700) for k in (3, 2, 1))
    body = (cube + layers + text(62, 36, title, color, 25, MONO, 700)
            + f'<path d="M{n(start)} 28H866" stroke="{EDGE}" stroke-width="3"/>'
            f'<rect class="u" style="--w:{n(850 - start)}px" x="{n(start)}" y="22" width="13" height="13" fill="{color}"/>')
    return svg(880, 56, body, css, title)


def divider():
    css, body = '', ''
    for i, color in enumerate([BLUE, TEAL, AMBER, TEAL, BLUE]):
        c, cube = spinning_cube(384 + 28 * i, 15, 8, color, 2.4 + .3 * i, 20, f'c{i}_')
        css, body = css + c, body + cube
    return svg(880, 30, f'<path d="M0 15H350M530 15H880" stroke="{EDGE}" stroke-width="2"/>' + body, css)


def button(icon, label, color, width):
    css = '@keyframes push{0%,70%,100%{transform:translate(0,0)}80%{transform:translate(3px,3px)}}.v{animation:push 4s ease-in-out infinite}'
    body = (f'<path d="M7 7h{width - 10}v36H7Z" fill="{shade(color, .35)}"/><g class="v"><path d="M2 2h{width - 10}v36H2Z" fill="#12253c" stroke="{color}" stroke-width="2"/>'
            + text(16, 26, icon, color, 16, MONO, 700) + text(16 + 10 * len(icon) + 10, 26, label, TEXT, 16, SANS, 600) + '</g>')
    return svg(width, 46, body, css, label)


if __name__ == '__main__':
    art = {'room': room(), 'runner': runner(), 'mug': mug(), 'status': status_bar(), 'divider': divider(),
           'tech': header('Tech stack', PURPLE), 'repos': header('Selected projects', '#fcbb7f'), 'activity': header('GitHub activity', TEAL),
           'btn-linkedin': button('in', 'LinkedIn', BLUE, 134), 'btn-github': button('{}', 'Repositories', AMBER, 162),
           'btn-demo': button('▶', 'Live demo', TEAL, 142), 'btn-code': button('</>', 'Code', PURPLE, 122)}
    art.update({f'mini-{slug}': mini_logo(slug, name, i) for i, (slug, name) in enumerate(
        [('python', 'Python'), ('typescript', 'TypeScript'), ('react', 'React'), ('fastapi', 'FastAPI')])})
    order = [(slug, name, color) for _, color, items in TECH for slug, name, _ in items]
    art.update({f'logo-{slug}': logo_card(slug, name, color, i) for i, (slug, name, color) in enumerate(order)})
    for name, content in art.items():
        (ASSETS / f'{name}.svg').write_text(content, encoding='utf8', newline='\n')
        print(f'{name}.svg {len(content) // 1024} KB')
