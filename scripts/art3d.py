"""3D drawing helpers and animated cards for the profile README (standard library only).

GitHub shows README images without JavaScript, so every scene is projected to 2D
here and animated with CSS. Visitors who prefer reduced motion get a still picture.
"""
import math
import textwrap
from html import escape

BG, PANEL, EDGE = '#0b1424', '#101d30', '#2a4358'
TEAL, BLUE, PURPLE, AMBER, CORAL = '#60f6db', '#7ea7ff', '#a69cff', '#ffca7e', '#fc9781'
TEXT, MUTED = '#d7eafa', '#9db6cf'
MONO = 'font-family="Consolas,Menlo,monospace"'
SANS = 'font-family="Segoe UI,Arial,sans-serif"'
CALM = '@media(prefers-reduced-motion:reduce){*{animation:none!important}}'
GROW = ('@keyframes grow{from{transform:scaleY(0)}}@keyframes lift{from{transform:translateY(var(--h))}}'
        '.g{animation:grow 1.4s cubic-bezier(.2,.8,.2,1) both}.l{animation:lift 1.4s cubic-bezier(.2,.8,.2,1) both}')


def n(value):
    return f'{value:.1f}'.rstrip('0').rstrip('.') if '.' in f'{value:.1f}' else f'{value:.1f}'


def shade(color, factor):
    parts = [int(color[i:i + 2], 16) for i in (1, 3, 5)]
    if factor <= 1:
        parts = [p * factor for p in parts]
    else:
        parts = [p + (255 - p) * (factor - 1) for p in parts]
    return '#' + ''.join(f'{min(255, max(0, round(p))):02x}' for p in parts)


def svg(width, height, body, css='', label=''):
    title = f'<title>{escape(label)}</title>' if label else ''
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
            f'viewBox="0 0 {width} {height}">{title}<style>{css}{CALM}</style>{body}</svg>')


def text(x, y, value, fill=TEXT, size=15, font=SANS, weight=500, anchor='start', extra=''):
    return (f'<text x="{n(x)}" y="{n(y)}" fill="{fill}" {font} font-weight="{weight}" '
            f'font-size="{size}" text-anchor="{anchor}"{extra}>{escape(str(value))}</text>')


class Space:
    """An axonometric view: x runs right and forward, y runs left and forward, z is up."""

    def __init__(self, origin, ex, ey):
        self.o, self.ex, self.ey = origin, ex, ey

    def at(self, x, y, z=0):
        return (self.o[0] + x * self.ex[0] + y * self.ey[0],
                self.o[1] + x * self.ex[1] + y * self.ey[1] - z)

    def quad(self, x, y, w, d, z=0):
        points = [self.at(x, y, z), self.at(x + w, y, z), self.at(x + w, y + d, z), self.at(x, y + d, z)]
        return 'M' + 'L'.join(f'{n(a)} {n(b)}' for a, b in points) + 'Z'

    def face(self, axis, start, body):
        # Work near pixel scale so browsers keep the animated faces sharp.
        return (f'<g transform="matrix({axis[0] / 30:.4f} {axis[1] / 30:.4f} 0 1 {n(start[0])} {n(start[1])})">{body}</g>')

    def box(self, x, y, w, d, h, color, z=0, delay=None, left='', right='', top=''):
        """A solid box. left/right hold extra detail in face units (30 units per cell across, y in pixels, up is negative)."""
        wait = f' style="animation-delay:{delay:.2f}s"' if delay is not None else ''
        rise = f' style="--h:{n(h)}px;animation-delay:{delay:.2f}s"' if delay is not None else ''
        g, l = (' class="g"', ' class="l"') if delay is not None else ('', '')
        a = self.face(self.ex, self.at(x, y + d, z),
                      f'<g{g}{wait}><rect y="{n(-h)}" width="{w * 30:.1f}" height="{n(h)}" fill="{shade(color, .62)}"/>{left}</g>')
        b = self.face(self.ey, self.at(x + w, y, z),
                      f'<g{g}{wait}><rect y="{n(-h)}" width="{d * 30:.1f}" height="{n(h)}" fill="{shade(color, .4)}"/>{right}</g>')
        return f'{a}{b}<g{l}{rise}><path d="{self.quad(x, y, w, d, z + h)}" fill="{color}"/>{top}</g>'


def flipbook(frames, seconds, name, alternate=False):
    """Play pre-rendered 3D frames one after another."""
    count = len(frames)
    css = (f'@keyframes {name}{{0%{{visibility:visible}}{100 / count:.3f}%,100%{{visibility:hidden}}}}'
           f'.{name}{{visibility:hidden;animation:{name} {seconds}s step-end infinite}}'
           f'@media(prefers-reduced-motion:reduce){{.{name}0{{visibility:visible}}}}')
    order = frames + frames[-2:0:-1] if alternate else frames
    if alternate:
        return flipbook(order, seconds, name)
    body = ''.join(f'<g class="{name}{" " + name + "0" if i == 0 else ""}" '
                   f'style="animation-delay:{i * seconds / count - seconds:.3f}s">{frame}</g>'
                   for i, frame in enumerate(frames))
    return css, body


def spinning_cube(cx, cy, size, color, seconds=3, count=30, name='c', tilt=.5):
    """A cube turning about its vertical axis; a quarter turn repeats seamlessly."""
    frames = []
    for i in range(count):
        turn = math.pi / 2 * i / count
        corners = [(math.cos(turn + k * math.pi / 2) * size, math.sin(turn + k * math.pi / 2) * size) for k in range(4)]
        def flat(p, z):
            return f'{n(cx + p[0])} {n(cy + p[1] * tilt - z)}'
        half = size * .62
        out = ''
        for k in range(4):
            a, b = corners[k], corners[(k + 1) % 4]
            facing = (a[1] + b[1]) / 2
            if facing > 0.01:
                light = .42 + .34 * (1 - (a[0] + b[0]) / 2 / size) / 2
                out += f'<path d="M{flat(a, -half)}L{flat(b, -half)}L{flat(b, half)}L{flat(a, half)}Z" fill="{shade(color, light)}"/>'
        out += '<path d="M' + 'L'.join(flat(p, half) for p in corners) + f'Z" fill="{color}"/>'
        frames.append(out)
    return flipbook(frames, seconds, name)


def slab(x, y, w, h, depth, face=PANEL, edge=EDGE, side='#1c3145'):
    """A thick panel seen from slightly above right."""
    return (f'<path d="M{x} {y + h}l{depth} {depth}h{w}v-{h}l-{depth}-{depth}v{h}Z" fill="{side}"/>'
            f'<path d="M{x + w} {y}l{depth} {depth}v{h}l-{depth}-{depth}Z" fill="{shade(side, .65)}"/>'
            f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{face}" stroke="{edge}" stroke-width="2"/>')


FLOAT = '@keyframes float{50%{transform:translateY(-5px)}}.f{animation:float 5s ease-in-out infinite}'
SHINE = ('@keyframes shine{0%,55%{transform:translateX(-260px)}100%{transform:translateX(1100px)}}'
         '.sh{animation:shine 6s ease-in infinite}')


def project_card(name, description, language, color):
    cube_css, cube = spinning_cube(70, 86, 30, color)
    lines = textwrap.wrap(description, 62) or ['']
    if len(lines) > 2:
        lines = [lines[0], textwrap.shorten(' '.join(lines[1:]), 60, placeholder='…')]
    body = ('<ellipse cx="430" cy="161" rx="400" ry="6" fill="#000" opacity=".35"/><g class="f">'
            + slab(8, 10, 850, 134, 10)
            + '<clipPath id="k"><rect x="9" y="11" width="848" height="132"/></clipPath>'
              '<g clip-path="url(#k)"><path class="sh" d="M0 0h70l-60 150h-70Z" fill="#fff" opacity=".07"/></g>'
            + cube + text(132, 49, name, TEAL, 23, MONO, 700)
            + ''.join(text(132, 78 + 23 * i, line, TEXT, 17) for i, line in enumerate(lines))
            + f'<rect x="132" y="117" width="10" height="10" fill="{color}"/>' + text(150, 127, language, MUTED, 15, MONO)
            + text(836, 50, '↗', color, 28, SANS, 600, 'end') + '</g>')
    return svg(880, 170, body, cube_css + FLOAT + SHINE, f'{name}: {description}')


def calendar_card(total, days, levels):
    """The contribution year as a 3D skyline; busier days are taller."""
    first, last = min(days), max(days)
    offset = (first.weekday() + 1) % 7
    space = Space((92, 84), (13.9, 2.7), (-9, 6.6))
    heights = [0, 18, 32, 48, 66]
    floor, towers, months = '', '', ''
    cells = []
    for day, level in days.items():
        col, row = divmod((day - first).days + offset, 7)
        cells.append((row, col, day, level))
    for row, col, day, level in sorted(cells):
        floor += space.quad(col + .1, row + .1, .8, .8)
        if day.day == 1 and col < 51:
            x, y = space.at(col + .3, 7.6)
            months += text(x, y + 12, f'{day:%b}', MUTED, 13)
        if level:
            towers += space.box(col + .1, row + .1, .8, .8, heights[level], levels[level], delay=.2 + col * .03)
    base = space.box(-.4, -.4, 54, 8, 9, '#16263b', z=-10)
    body = (f'<rect width="880" height="330" rx="6" fill="{BG}"/>'
            + text(866, 34, f'{total} contributions', TEXT, 24, SANS, 700, 'end')
            + text(866, 58, f'Year ending {last:%d %b %Y}', MUTED, 15, SANS, 400, 'end')
            + base + f'<path d="{floor}" fill="{levels[0]}"/>' + towers + months)
    pulse = '@keyframes glow{50%{filter:brightness(1.25)}}'
    return svg(880, 330, body, GROW + pulse, f'{total} contributions in the year ending {last}')


def stats_card(values):
    body, css = f'<rect width="880" height="176" rx="6" fill="{BG}"/>', GROW + FLOAT
    for i, ((value, label), color) in enumerate(zip(values, [TEAL, BLUE, PURPLE])):
        cx = 150 + 290 * i
        space = Space((cx, 82), (46, 13), (-46, 13))
        body += space.box(-.2, -.2, 2.4, 2.4, 8, '#1b3047', z=-8) + space.box(0, 0, 2, 2, 14, shade(color, .55), delay=.2 * i)
        layers = ''.join(text(cx + k, 84 + k, value, shade(color, .4), 50, MONO, 700, 'middle') for k in range(6, 0, -1))
        body += (f'<g class="f" style="animation-delay:{-1.3 * i}s">{layers}'
                 + text(cx, 84, value, color, 50, MONO, 700, 'middle') + '</g>'
                 + text(cx, 166, label, TEXT, 17, SANS, 500, 'middle'))
    return svg(880, 176, body, css, ', '.join(f'{v} {l.lower()}' for v, l in values))
