"""Original animated pixel-art scenes for the profile README. Run through build_art.py."""
import random
import re
import textwrap
from pathlib import Path

from art3d import AMBER, CORAL, SANS, TEAL, shade, svg, text

W, H = 212, 119          # scene units; every unit is drawn as 2 x 2 fine pixels
INK = '#070b1f'


class Pixels:
    """A fine pixel canvas. Coordinates are scene units and may use halves."""

    def __init__(self, light=(1, 1, 1), outline=False):
        self.p, self.light, self.outline = {}, light, outline

    def put(self, x, y, color):
        self.p[x, y] = color

    def rect(self, x, y, w, h, color, soft=False):
        x0, y0, x1, y1 = round(x * 2), round(y * 2), round((x + w) * 2), round((y + h) * 2)
        for b in range(y0, y1):
            for a in range(x0, x1):
                if not (soft and a in (x0, x1 - 1) and b in (y0, y1 - 1)):
                    self.p[a, b] = color

    def oval(self, cx, cy, rx, ry, color, bottom=999):
        cx, cy, rx, ry = cx * 2, cy * 2, rx * 2, ry * 2
        for b in range(int(cy - ry) - 1, int(cy + ry) + 2):
            for a in range(int(cx - rx) - 1, int(cx + rx) + 2):
                if ((a + .5 - cx) / rx) ** 2 + ((b + .5 - cy) / ry) ** 2 <= 1 and b < bottom * 2:
                    self.p[a, b] = color

    def poly(self, points, color):
        pts = [(x * 2, y * 2) for x, y in points]
        for b in range(int(min(y for _, y in pts)), int(max(y for _, y in pts)) + 1):
            hits = []
            for (x0, y0), (x1, y1) in zip(pts, pts[1:] + pts[:1]):
                if (y0 <= b + .5) != (y1 <= b + .5):
                    hits.append(x0 + (b + .5 - y0) * (x1 - x0) / (y1 - y0))
            hits.sort()
            for left, right in zip(hits[::2], hits[1::2]):
                for a in range(round(left), round(right)):
                    self.p[a, b] = color

    def line(self, x0, y0, x1, y1, color, size=1.0):
        steps = int(max(abs(x1 - x0), abs(y1 - y0)) * 2) + 1
        for i in range(steps + 1):
            x, y = x0 + (x1 - x0) * i / steps, y0 + (y1 - y0) * i / steps
            self.oval(x, y, size / 2, size / 2, color) if size > 1 else self.rect(x, y, size, size, color)

    def sprite(self, x, y, rows, colors):
        """Place a small drawing, smoothing its diagonal edges as it is enlarged."""
        def at(i, j):
            return colors.get(rows[j][i]) if 0 <= j < len(rows) and 0 <= i < len(rows[j]) else None
        for j, row in enumerate(rows):
            for i in range(len(row)):
                e, up, down, left, right = at(i, j), at(i, j - 1), at(i, j + 1), at(i - 1, j), at(i + 1, j)
                four = [e] * 4
                if up != down and left != right:
                    four = [left if left == up else e, right if up == right else e, left if left == down else e, right if down == right else e]
                for k, c in enumerate(four):
                    if c:
                        self.p[round(x * 2) + i * 2 + k % 2, round(y * 2) + j * 2 + k // 2] = c

    def lit(self, color):
        rgb = [int(color[i:i + 2], 16) for i in (1, 3, 5)]
        return '#' + ''.join(f'{min(255, round(v * k)):02x}' for v, k in zip(rgb, self.light))

    def svg(self):
        cells = {k: self.lit(c) for k, c in self.p.items()}
        if self.outline:
            for x, y in list(self.p):
                for a, b in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
                    cells.setdefault((a, b), INK)
        runs = {}
        rows = {}
        for (x, y), c in cells.items():
            rows.setdefault(y, {})[x] = c
        for y, row in rows.items():
            xs = sorted(row)
            k = 0
            while k < len(xs):
                start, c = xs[k], row[xs[k]]
                while k + 1 < len(xs) and xs[k + 1] == xs[k] + 1 and row[xs[k + 1]] == c:
                    k += 1
                runs.setdefault(c, {}).setdefault((start, xs[k] - start + 1), []).append(y)
                k += 1
        out = ''
        for c, shapes in runs.items():
            d = ''
            for (x, w), ys in shapes.items():             # join identical rows into taller blocks
                ys.sort()
                top = prev = ys[0]
                for y in ys[1:] + [None]:
                    if y != prev + 1:
                        d += f'M{x} {top}h{w}v{prev + 1 - top}h-{w}z'
                        top = y
                    prev = y
            out += f'<path fill="{c}" stroke="{c}" d="{d}"/>'
        return out


def show(pixels, cls='', extra=''):
    return f'<g{f" class={chr(34)}{cls}{chr(34)}" if cls else ""}{extra}>{pixels.svg()}</g>'


DAY = (1, 1, 1)
COOL = (.80, .90, 1.08)       # lit by the monitor
WARM = (1.02, .92, .86)       # near the oil lamp
DIM = (.55, .62, .86)         # under the desk

# The room follows the time in India: sky bands, sky disc, buildings, wall and how strongly the lamps show.
PHASES = {
    'dawn': dict(sky=['#3a4a8f', '#6a63a8', '#a878a8', '#e09a94', '#f4b98a', '#ffd9a0'], disc=(20, 38, '#ffe3a3', '#ffd07a'), town=['#6b5f98', '#5f548c'], lit=.25,
                 palm='#3b3566', wall=('#2b3a78', '#5b5a98'), brick='#46549a', lamps=.7, stars=6),
    'day': dict(sky=['#4fa3e8', '#62b1ee', '#79c0f2', '#93cff5', '#afdef7', '#cdebf8'], disc=(49, 19, '#fff3b0', '#ffd95e'), town=['#8fa9d6', '#7d99cb'], lit=0,
                palm='#2c7a5c', wall=('#4668ad', '#6f93cf'), brick='#5d80c4', lamps=.35, stars=0),
    'evening': dict(sky=['#4b3f8c', '#7a4c96', '#b8588e', '#e8707a', '#ff9566', '#ffc077'], disc=(48, 40, '#ffe08a', '#ffb347'), town=['#5a3d78', '#4c3470'], lit=.55,
                    palm='#2f1f4e', wall=('#2e2c68', '#54407e'), brick='#46428a', lamps=.8, stars=4),
    'night': dict(sky=['#0f1744', '#17235a', '#223372', '#373f86', '#5a4a8e', '#86588f'], disc=(48.5, 20.5, '#fff1bf', '#ecdca0'), town=['#2b2f6b', '#242a62'], lit=.5,
                  palm='#10163f', wall=('#141d4f', '#22357a'), brick='#26397c', lamps=1, stars=20)}


def phase_at(hour):
    return 'dawn' if 5 <= hour < 8 else 'day' if 8 <= hour < 17 else 'evening' if 17 <= hour < 19 else 'night'


# 3 x 5 letters for the monitor, one octal digit per row
TINY = {'A': '25755', 'B': '65656', 'C': '34443', 'D': '65556', 'E': '74647', 'F': '74644', 'G': '34553', 'H': '55755', 'I': '72227', 'J': '11152', 'K': '55655', 'L': '44447', 'M': '57755', 'N': '65555', 'O': '25552', 'P': '65644', 'Q': '25563', 'R': '65655', 'S': '34216', 'T': '72222', 'U': '55557', 'V': '55552', 'W': '55775', 'X': '55255', 'Y': '55222', 'Z': '71247', '0': '75557', '1': '26227', '2': '61247', '3': '61216', '4': '55711', '5': '74616', '6': '34757', '7': '71222', '8': '75757', '9': '75716', '-': '00700', '_': '00007', '.': '00002', '/': '11244', ':': '02020', '#': '57575', '+': '02720', '&': '25356', "'": '22000', ',': '00024', '(': '12221', ')': '42224', '!': '22202', '?': '61202', ' ': '00000'}


def tiny(p, x, y, words, color):
    for i, ch in enumerate(words.upper()):
        for row, bits in enumerate(TINY.get(ch, TINY[' '])):
            for c in range(3):
                if int(bits) >> (2 - c) & 1:
                    p.rect(x + i * 2 + c * .5, y + row * .5, .5, .5, color)


def window(rng, look, night):
    f = Pixels(COOL, True)
    f.rect(6, 7, 57, 55, '#7f97dc'); f.rect(7, 8, 55, 53, '#5d76bf'); f.rect(8.5, 9.5, 52, 50, '#0c1136')
    v = Pixels()
    for (y, h), c in zip([(10, 9), (19, 9), (28, 8), (36, 7), (43, 7), (50, 9)], look['sky']):
        v.rect(9, y, 51, h, c)
    x, y, light, mark = look['disc']
    if night:
        v.oval(x, y, 6.5, 6.5, light); v.oval(x - 1.5, y - 1.5, 1.5, 1.5, mark); v.oval(x + 2, y + 2, 1.2, 1.2, mark); v.oval(x + 1, y - 3.5, .8, .8, mark)
    else:
        v.oval(x, y, 6.5, 6.5, mark); v.oval(x, y, 5, 5, light)
        for cx, cy, w in [(16, 16, 9), (40, 28, 10)]:
            v.oval(cx, cy, w / 2, 1.6, '#ffffff'); v.oval(cx - 1, cy - 1.4, w / 4, 1.8, '#ffffff')
    far, near = look['town']
    for x, w, h, c in [(9, 7, 12, far), (15, 5, 17, near), (40, 6, 15, far), (45.5, 6, 11, near), (51, 9, 17, far)]:
        v.rect(x, 59 - h, w, h, c)
        for a in range(int(w // 2)):
            for b in range(int(h // 3)):
                v.rect(x + .8 + a * 2, 60 - h + b * 3, 1, 1.5, '#ffd07f' if rng.random() < look['lit'] else shade(c, .8))
    for i in range(9):                                     # temple tower: carved, lit tiers
        half, y = 12 - i * 1.15, 55 - i * 3.8
        v.rect(29.5 - half, y, half * 2, 4, '#a5614a'); v.rect(29.5 - half, y, half * 2, .5, '#f0b07c'); v.rect(29.5 - half, y + .5, half * 2, .5, '#cf8560')
        v.rect(29.5 - half, y + 3.5, half * 2, .5, '#6f3d38'); v.rect(29.5 + half - 1.5, y + 1, 1.5, 2.5, '#83483d')
        count = max(1, int(half * 2 // 3))
        for k in range(count):
            v.rect(29.5 - count * 1.5 + k * 3 + 1, y + 1.5, 1, 2, '#ffdd92' if look['lit'] else '#6f3d38')
    v.rect(27, 55, 5, 4, '#5a2f30'); v.rect(28, 56, 3, 3, '#ffca7e')
    v.oval(29.5, 21.5, 3, 2.2, '#e39a6c'); v.rect(28, 18, .5, 2, '#ffe9a8'); v.rect(29.5, 17, .5, 3, '#ffe9a8'); v.rect(31, 18, .5, 2, '#ffe9a8')
    b = Pixels(COOL)
    b.rect(33.5, 9.5, 2, 50, '#7f97dc'); b.rect(33.5, 9.5, .5, 50, '#a9bcf2'); b.rect(8.5, 33, 52, 2, '#7f97dc'); b.rect(8.5, 33, 52, .5, '#a9bcf2')
    s = Pixels(COOL, True)
    s.rect(3.5, 61.5, 62, 3.5, '#8ea4e4', True); s.rect(4, 61.5, 61, .8, '#c3d0f8')
    return show(f) + show(v), show(b) + show(s)


def shelves():
    out = ''
    for x, y, w, light in [(141, 38, 64, COOL), (149, 66, 57, WARM)]:
        a = Pixels(light, True)
        a.rect(x + 6, y + 2, 2.5, 4.5, '#5b4562'); a.rect(x + w - 9, y + 2, 2.5, 4.5, '#5b4562')
        a.rect(x, y, w, 3, '#b8755c'); a.rect(x, y, w, .8, '#eaa883'); a.rect(x, y + 2.5, w, .5, '#7e4a45')
        out += show(a)
    books, x = Pixels(DAY, True), 144
    for w, h, c in [(3.5, 15, '#e0607a'), (4, 12.5, '#46b894'), (3, 16, '#6f86ea'), (3.5, 11.5, '#efae57'), (4, 14.5, '#9a78e6')]:
        books.rect(x, 37.5 - h, w, h, c); books.rect(x, 37.5 - h, .5, h, shade(c, 1.4)); books.rect(x + w - .5, 37.5 - h, .5, h, shade(c, .6))
        books.rect(x + .5, 39.5 - h, w - 1, 1, shade(c, 1.6)); books.rect(x + 1, 34, w - 2, 1, shade(c, .6))
        x += w + .5
    books.poly([(164.5, 25), (167.5, 24), (171, 37), (168, 37.5)], '#55a7e2'); books.line(165.5, 26.5, 168.5, 36.5, '#9ed4f7', .5)
    out += show(books)
    pot = Pixels(DAY, True)
    for dx, dy, c in [(-6, -5, '#2f9a76'), (6, -5, '#2f9a76'), (-3.5, -8, '#3fb98d'), (3.5, -8, '#3fb98d'), (0, -9.5, '#5fd9a9')]:
        pot.poly([(178 - 1.5, 31), (178 + dx * .7 - 1.8, 31 + dy * .55), (178 + dx, 31 + dy), (178 + dx * .7 + 1.8, 31 + dy * .55), (178 + 1.5, 31)], c)
    pot.poly([(173.5, 31), (182.5, 31), (181, 37.5), (175, 37.5)], '#d9805a'); pot.rect(173, 30, 10, 2, '#f2a37c', True); pot.rect(180, 32, 1, 5, '#ad5c43')
    out += show(pot)
    bot = Pixels(DAY, True)
    bot.rect(193.5, 20.5, 1, 3, '#93a5c8'); bot.oval(194, 20, 1.3, 1.3, '#ff8a75')
    bot.rect(188.5, 23, 11, 7, '#c9d6ee', True); bot.rect(189, 23, 10, .5, '#f3f7ff'); bot.rect(189.5, 24.5, 9, 4, '#1a2650', True)
    bot.rect(191, 25.5, 2, 2, TEAL); bot.rect(195, 25.5, 2, 2, TEAL)
    bot.rect(190, 30.5, 8, 4.5, '#aebede', True); bot.rect(192.5, 31.5, 3, 2, '#ff8a75'); bot.rect(187.5, 31, 2, 3.5, '#8c9ec4', True); bot.rect(198.5, 31, 2, 3.5, '#8c9ec4', True)
    bot.rect(190.5, 35.5, 2.5, 2, '#8c9ec4'); bot.rect(195, 35.5, 2.5, 2, '#8c9ec4')
    out += show(bot)
    radio = Pixels(DAY, True)
    radio.line(166, 55, 170, 49, '#aebede', .5); radio.rect(153, 55, 17, 10.5, '#a8506a', True); radio.rect(153.5, 55, 16, .8, '#dd8199'); radio.rect(153.5, 64.5, 16, .8, '#743349')
    for cx in (157, 166):
        radio.oval(cx, 60, 3, 3, '#3a1c33'); radio.oval(cx, 60, 2, 2, '#d8c5ae'); radio.oval(cx, 60, .8, .8, '#3a1c33')
    radio.rect(160.5, 57, 2.5, 1.5, '#ffd98a'); radio.rect(160.5, 60, 1, 1, TEAL); radio.rect(162, 60, 1, 1, '#ff8a75'); radio.rect(160.5, 62, 2.5, .5, '#e6aebd')
    out += show(radio)
    ball = Pixels(DAY, True)
    ball.rect(174.5, 64, 7, 1.7, '#8a6242', True); ball.oval(178, 60, 4.2, 4.2, '#c92f45'); ball.oval(176.5, 58.5, 1.3, 1, '#f0798a'); ball.line(175.5, 57, 180, 63, '#fff0e6', .5); ball.line(176.5, 56.5, 181, 62.2, '#f0b8b0', .5)
    out += show(ball)
    lamp = Pixels(DAY, True)
    lamp.rect(188, 63.5, 12, 2, '#c98a2c', True); lamp.rect(190, 62, 8, 1.8, '#f0bd55', True); lamp.rect(193, 54, 2, 8, '#d99b38'); lamp.rect(193, 54, .5, 8, '#ffe29a')
    lamp.oval(194, 58, 2.2, 1.3, '#f0bd55'); lamp.poly([(186.5, 52), (201.5, 52), (198, 55), (190, 55)], '#e5a844'); lamp.rect(186.5, 51.5, 15, .8, '#ffe9ae')
    return out + show(lamp)


def desk(week, lift):
    under = tuple(k * lift for k in DIM)
    a = Pixels(under)
    a.rect(0, 95, W, 24, '#1c2650')
    out = show(a)
    pc = Pixels(under, True)
    pc.rect(7, 99, 34, 20, '#53659f', True); pc.rect(7.5, 99, 33, .8, '#8ea2de'); pc.rect(9.5, 101, 19, 18, '#0d1534'); pc.rect(31, 102, 7, 1, '#a9bcf2'); pc.rect(31, 104.5, 7, 1, '#a9bcf2'); pc.oval(34.5, 110, 1.5, 1.5, '#a9bcf2')
    for x in (47, 67):
        for y in (99, 109.5):
            pc.rect(x, y, 18, 9, '#6a5a94', True); pc.rect(x + .5, y, 17, .6, '#a08fce'); pc.rect(x + 6, y + 3.5, 6, 1.2, '#ffd98a', True)
    pc.rect(145, 99, 33, 20, '#53659f', True)
    for y in range(101, 119, 5):
        pc.rect(147, y, 29, 4, '#111b40', True)
        for x in range(162, 174, 2):
            pc.rect(x, y + 1, 1, 2, '#6277b6')
    pc.rect(184, 104, 23, 15, '#c88f66'); pc.rect(184, 104, 23, .8, '#f0bd92'); pc.rect(194, 104, 3.5, 15, '#a87350'); pc.rect(187, 111, 4, 4, '#a87350')
    out += show(pc)
    top = Pixels(DAY, True)
    top.rect(-1, 92, W + 2, 4, '#b56f55'); top.rect(-1, 92, W + 2, .8, '#f4b48d'); top.rect(-1, 95, W + 2, 1, '#74423f')
    for x in range(8, 210, 23):
        top.rect(x, 93.5, 11, .5, '#9c5a49')
    out += show(top)
    small = Pixels(DAY, True)
    small.rect(56, 88, 8, 4, '#5a6ca8'); small.rect(50, 90.5, 20, 1.5, '#8295d2', True)
    small.rect(43, 66, 34, 23, '#7287c8', True); small.rect(43.5, 66, 33, .7, '#b3c2f4'); small.rect(45, 68, 30, 18.5, '#141d50'); small.rect(73, 87, 1.5, 1, TEAL)
    tiny(small, 47, 69, 'LAST 7 DAYS', '#8db1ff')            # each building is one day; taller means busier
    for i, level in enumerate(week):
        x, h = 46.5 + i * 4, [1.5, 4.5, 7, 9, 11][level]
        c = ['#33457c', '#5b8bdc', '#8a78e0', '#3fb98d', '#ffb84d'][level]
        small.rect(x, 83.5 - h, 3, h, c); small.rect(x, 83.5 - h, 3, .5, shade(c, 1.4)); small.rect(x + 2.5, 84 - h, .5, h - .5, shade(c, .6))
        for y in range(int(h // 3)):
            small.rect(x + .5, 85 - h + y * 3, .5, 1, '#ffe9a8'); small.rect(x + 1.5, 85 - h + y * 3, .5, 1, '#ffe9a8')
    small.rect(45, 83.5, 30, 3, '#24508a')
    out += show(small)
    big = Pixels(DAY, True)
    big.rect(105, 79, 9, 10, '#5a6ca8'); big.rect(99, 89.5, 21, 2.5, '#8295d2', True)
    big.rect(80, 39, 58, 41, '#7287c8', True); big.rect(80.5, 39, 57, .8, '#b3c2f4'); big.rect(82, 41, 54, 36, '#fbfdff'); big.rect(82, 41, 54, 5, '#3f74e6'); big.rect(82, 46, 10, 31, '#dbe6fb')
    for i, c in enumerate([CORAL, AMBER, TEAL]):
        big.oval(85 + i * 3.2, 43.5, 1, 1, c)
    big.rect(97, 42.5, 26, 2, '#8db1ff', True)
    for y in range(49, 76, 4):
        big.rect(84, y, 6, 1, '#88a3dd'); big.rect(94, y, 1, 1, '#b6c3dd')
    out += show(big)
    extra = Pixels(DAY, True)
    extra.rect(86, 88.5, 46, 3.5, '#a9b9ea', True)
    for x in range(87, 131, 2):
        extra.rect(x, 89, 1.5, 1, '#f3f7ff'); extra.rect(x, 90.5, 1.5, .8, '#d6e0fb')
    extra.rect(143, 82.5, 8.5, 9, '#c7d3e8', True); extra.rect(144, 83, 1, 8.5, '#ffffff'); extra.rect(149.5, 83, 1.5, 8.5, '#8f9fc2'); extra.rect(142, 81.5, 10.5, 1.5, '#f3f7ff', True); extra.rect(143.5, 82, 7.5, .7, '#7a4527')
    extra.rect(140.5, 90.5, 13.5, 1.5, '#dbe4f5', True)
    extra.poly([(193, 83), (208, 83), (206, 92), (195, 92)], '#4f7fe0'); extra.rect(192, 81.5, 17, 2, '#8db1ff', True); extra.rect(196, 86.5, 9, 1, '#ffd98a')
    return out + show(extra)


def sign():
    """A hanging wooden board with chunky, bevelled pixel letters."""
    b = Pixels(DAY, True)
    for x in (92, 125):
        for y in range(0, 7, 2):
            b.rect(x, y, 1.5, 1.5, '#a9b6d8'); b.rect(x + .5, y + .5, .5, .5, INK)
    b.rect(81.5, 6.5, 55, 24, '#8a5238', True); b.rect(82, 6.5, 54, 1, '#d9956a'); b.rect(82, 29.5, 54, 1, '#5a3226')
    b.rect(84, 9, 50, 19, '#4a2c28'); b.rect(84, 9, 50, .5, '#2f1a19')
    for y, x0, w in [(12, 85, 9), (12, 112, 14), (17, 86, 6), (17, 122, 10), (22, 85, 12), (22, 108, 9), (26, 118, 13), (26, 88, 8)]:
        b.rect(x0, y, w, .5, '#5f3a32')
    for x in (82.5, 134.5):
        for y in (8, 28):
            b.rect(x, y, 1, 1, '#ffd98a')
    fonts = {'V': ['##...##', '##...##', '##...##', '.##.##.', '.##.##.', '..###..', '...#...'], 'E': ['######', '######', '##....', '#####.', '##....', '######', '######'],
             'L': ['##....', '##....', '##....', '##....', '##....', '######', '######']}
    t = Pixels(DAY, True)
    for ch, x0 in (('V', 86), ('E', 103.5), ('L', 119)):
        cells = [(c, r) for r, row in enumerate(fonts[ch]) for c, v in enumerate(row) if v == '#']
        for c, r in cells:
            t.rect(x0 + c * 2 + 1, 12.5 + r * 2, 2, 2, '#b0562a')
        for c, r in cells:
            x, y = x0 + c * 2, 11.5 + r * 2
            t.rect(x, y, 2, 2, '#ffd066' if r < 4 else '#ffb044')
            if (c, r - 1) not in cells:
                t.rect(x, y, 2, .5, '#fff3c4')
            if (c - 1, r) not in cells:
                t.rect(x, y, .5, 2, '#ffe9a8')
    return show(b) + show(t)


def coder():
    chair = Pixels(DIM, True)
    chair.rect(103, 103, 32, 16, '#8a74c8', True); chair.rect(104, 103, 30, .8, '#c3b1f4'); chair.rect(107, 107, 24, 12, '#6a57a4', True)
    body, blue, dark, light = Pixels(DAY, True), '#2fa99c', '#1f7a7c', '#6ee6d2'
    body.poly([(112, 86), (126, 86), (133, 90), (135, 96), (134, 109), (104, 109), (103, 96), (105, 90)], blue)
    body.poly([(127, 87), (133, 90), (135, 96), (134, 109), (128, 109), (129.5, 97)], dark)
    body.line(106, 90.5, 112, 86.8, light, .8); body.line(104, 95, 105.8, 91, light, .8); body.rect(104, 106, 30, 3, dark); body.rect(105, 106, 28, .5, blue)
    body.poly([(111, 85), (127, 85), (125, 93), (119, 96), (113, 93)], dark); body.poly([(112.5, 85.5), (125.5, 85.5), (123.5, 91), (119, 93.5), (114.5, 91)], light); body.poly([(114, 85.5), (124, 85.5), (122.5, 89.5), (119, 91.5), (115.5, 89.5)], blue)
    body.line(119, 96, 119, 105, dark, .5); body.line(109, 99, 111, 104, dark, .5)
    head = Pixels(DAY, True)
    head.rect(115, 80, 8, 7, '#b97a58'); head.rect(120, 80, 3, 7, '#94593f')
    head.oval(110.6, 76.5, 1.6, 2.4, '#cf8f6b'); head.oval(127.4, 76.5, 1.6, 2.4, '#94593f')
    head.oval(119, 73.5, 8.2, 9, '#2a1f3d'); head.poly([(111.5, 76), (126.5, 76), (124, 83), (119, 84), (114, 83)], '#2a1f3d')
    for x0, y0, x1, y1 in [(113.5, 71, 115.5, 67.5), (116, 74, 118, 67), (120, 73, 121.5, 67.5), (123, 75, 124, 70), (114, 78, 115, 74.5), (118, 80, 119, 76)]:
        head.line(x0, y0, x1, y1, '#5a4678', .7)
    head.line(114.5, 66, 118, 64.9, '#8b74ad', .6)
    band = [(110.5, 73), (111.5, 68.5), (114, 65), (119, 63.5), (124, 65), (126.5, 68.5), (127.5, 73)]
    for a, b in zip(band, band[1:]):
        head.line(*a, *b, '#e9f0ff', 1.6)
    head.rect(107.5, 71.5, 4.5, 8.5, '#ff8a75', True); head.rect(108, 72, .8, 7, '#ffc4b6'); head.rect(126, 71.5, 4.5, 8.5, '#d9604f', True); head.rect(111, 73, 1, 5.5, '#48325c'); head.rect(126, 73, 1, 5.5, '#48325c')
    arms = ''
    for lift in (0, .7):
        arm = Pixels(DAY, True)
        arm.line(106.5, 93, 100.5, 91 - lift, blue, 5); arm.line(105.5, 91, 100.5, 89 - lift, light, .7); arm.oval(97.5, 89.5 - lift, 2.6, 1.9, '#d69a76'); arm.rect(95.3, 89.3 - lift, 1.5, 1, '#efb796')
        arm.line(131.5, 93, 134.5, 92 + lift - .7, dark, 5); arm.oval(131, 89.5 + lift - .7, 2.6, 1.9, '#b97a58')
        arms += show(arm, f'a{1 if lift else 0}')
    return show(chair) + arms + f'<g class="br">{show(body)}</g><g class="nod">{show(head)}</g>'


def cat(awake):
    c = Pixels(DAY, True)
    c.poly([(155.5, 83), (155.5, 77.5), (159, 80.5)], '#f0a35f'); c.poly([(162, 80.5), (165.5, 77.5), (165.5, 83)], '#f0a35f')
    c.oval(173, 86.2, 12.5, 6.2, '#e8944c', bottom=92); c.oval(160.5, 85.5, 6.2, 5.3, '#f4ab68', bottom=92); c.oval(170, 91, 9, 2, '#ffd9b0', bottom=92)
    for x in (169, 173.5, 178):
        c.line(x, 80.8, x + 1.2, 85, '#b9622f', 1.2)
    c.poly([(156.3, 81.5), (156.3, 79.3), (158, 81)], '#ffb9a6'); c.poly([(163, 81), (164.7, 79.3), (164.7, 81.5)], '#ffb9a6')
    for x in (157, 162):
        if awake:
            c.rect(x, 84, 2.5, 2.5, '#4a2418', True); c.rect(x + .5, 84.5, 1.5, 1.5, '#7ef0a0'); c.rect(x + 1, 84.5, .5, 1.5, '#142a1c')
        else:
            c.rect(x, 85.5, .5, .5, '#4a2418'); c.rect(x + .5, 86, 1.5, .5, '#4a2418'); c.rect(x + 2, 85.5, .5, .5, '#4a2418')
    c.rect(160, 87.5, 1, .7, '#e0607a'); c.rect(159.5, 88.5, .5, .5, '#4a2418'); c.rect(161, 88.5, .5, .5, '#4a2418'); c.rect(160, 82, .7, 2, '#c9703a'); c.rect(161.5, 82, .7, 2, '#c9703a')
    tails = ''
    for i, pts in enumerate([[(183, 90), (188, 91), (191.5, 89)], [(183, 90), (187.5, 89.5), (190.5, 85.5)]]):
        t = Pixels(DAY, True)
        for a, b in zip(pts, pts[1:]):
            t.line(*a, *b, '#e8944c', 2.6)
        t.oval(*pts[-1], 1.3, 1.3, '#ffd9b0')
        tails += show(t, f't{i}')
    return tails + f'<g class="cat">{show(c)}</g>'


def room(state):
    """state: phase, title, message, week (levels of the last seven days) and awake (active today)."""
    rng = random.Random(4)
    phase = state['phase']
    look, night = PHASES[phase], phase == 'night'
    wall = Pixels()
    for x, y in [(68, 12), (74, 15), (140, 52), (70, 66), (9, 74), (14, 77), (26, 71), (201, 72), (143, 60), (196, 12), (190, 9), (150, 11), (84, 34), (133, 34)]:
        wall.rect(x, y, 8, 2.5, look['brick'], True)
    back, front = window(rng, look, night)
    poster = Pixels(COOL, True)
    poster.rect(66.5, 32, 12, 24, '#5f7fd6'); poster.rect(67.5, 33, 10, 22, '#22347a')
    poster.poly([(72.5, 34.5), (75, 39), (75, 45), (70, 45), (70, 39)], '#f3f7ff'); poster.poly([(73, 35), (75, 39), (75, 45), (73, 45)], '#b9c9ee'); poster.oval(72.5, 40, 1.3, 1.3, '#4fc3e8')
    poster.poly([(70, 42), (68.3, 46.5), (70, 46.5)], '#ff7f8e'); poster.poly([(75, 42), (76.7, 46.5), (75, 46.5)], '#ff7f8e'); poster.poly([(71, 45.5), (74, 45.5), (72.5, 49)], '#ffca7e')
    poster.rect(69, 50.5, 7, 1, '#c9d6f2'); poster.rect(70, 52.5, 5, .7, '#8fa6e0')

    board = sign()

    news = Pixels()                                        # the latest commit, shown at the top of the screen
    tiny(news, 98.5, 42.2, state['title'][:13], '#17306e')
    tiny(news, 94, 48, 'LATEST COMMIT', '#2f62d8')
    words = textwrap.wrap(re.sub(r'[^A-Za-z0-9 .,:/#+&()!?_-]', '', state['message']), 20) or ['']
    if len(words) > 2:
        words = [words[0], words[1][:18].rstrip(' (') + '..']
    for i, line in enumerate(words):
        tiny(news, 94, 52 + i * 3.6, line, '#1b2547')
    code = ''
    lines = [[(3, 9, '#168a70'), (13.5, 13, '#d0602a')], [(3, 14, '#2f62d8'), (18.5, 8, '#8a4fd0')], [(6, 7, '#c0389a')], [(3, 8, '#8a4fd0')]]
    for i, parts in enumerate(lines):
        for k, (x, w, c) in enumerate(parts):
            code += f'<rect class="ty" style="animation-delay:{i * .9 + k * .4:.1f}s" x="{(92 + x) * 2}" y="{(60.5 + i * 4) * 2}" width="{w * 2}" height="3" rx="1" fill="{c}"/>'

    leaves = palm = ''
    for i in (0, 1):
        p = Pixels(DAY, True)
        for dx, dy, c in [(-9, -9, '#2f9a76'), (9, -8, '#2f9a76'), (-5.5, -15, '#3fb98d'), (5.5, -14, '#3fb98d'), (0, -19, '#5fd9a9')]:
            sway = i * .8 if dy < -10 else 0
            p.poly([(199.5, 82), (200.5 + dx * .55 - 2.3, 82 + dy * .5), (200.5 + dx + sway, 82 + dy), (200.5 + dx * .55 + 2.3, 82 + dy * .5), (201.5, 82)], c)
            p.line(200.5, 81, 200.5 + dx * .8 + sway, 82 + dy * .8, shade(c, 1.35), .5)
        leaves += show(p, f'l{i}')
        q = Pixels()
        q.line(55, 59, 53.5 + i * .5, 44, look['palm'], 1.4)
        for dx, dy in [(-6, 3), (-5.5, -1), (-2.5, -4), (3, -4), (5.5, -1), (6, 3)]:
            q.line(53.5 + i * .5, 44, min(59, 53.5 + dx * .6 + i * .5), 43 + dy * .7, look['palm'], 1.3); q.line(min(59, 53.5 + dx * .6 + i * .5), 43 + dy * .7, min(59, 53.5 + dx + i * .5), 44 + dy, look['palm'], 1)
        palm += show(q, f'l{i}')
    sky, live = '', ''
    for _ in range(look['stars']):
        x, y, z = rng.randrange(20, 80), rng.randrange(22, 62), rng.choice([1, 1, 2])
        if not 65 < x < 73 and not (46 < x < 72 and y > 32):
            sky += f'<rect class="tw" style="animation-delay:{-rng.random() * 3:.1f}s" x="{x}" y="{y}" width="{z}" height="{z}" fill="#fff"/>'
    live += '<g class="fl"><path d="M388 102c-7-5-3-10 0-17c3 7 7 12 0 17z" fill="#ffb347"/><path d="M388 101c-3-3-1-6 0-9c1 3 3 6 0 9z" fill="#fff6d8"/></g>'
    for i, x in enumerate((289, 294, 299)):
        live += f'<path class="sm" style="animation-delay:{-i * .9:.1f}s" d="M{x} 159q-4-5 0-9t0-9" fill="none" stroke="#e6eefa" stroke-width="1.6" stroke-linecap="round"/>'
    live += '<path d="M0 3Q83 10 166 3M260 3Q342 10 424 3" fill="none" stroke="#7288c8" stroke-width="1"/>'
    for i in range(18):
        x = 10 + i * 24
        if not 160 < x < 266:
            color = [AMBER, TEAL, CORAL, '#b9a8ff'][i % 4]
            live += f'<g class="tw" style="animation-delay:{-i * .35:.2f}s"><circle cx="{x}" cy="11" r="7" fill="{color}" opacity="{.22 * look["lamps"]:.2f}"/><rect x="{x - 1}" y="5" width="2" height="3" fill="#7288c8"/><ellipse cx="{x}" cy="11" rx="2.6" ry="3.6" fill="{color}"/></g>'
    for i, y in enumerate(range(101, 119, 5)):
        for k, x in enumerate((149, 152, 155)):
            live += f'<rect class="led" style="animation-delay:{-(i * 7 + k * 3) % 5 * .37:.2f}s" x="{x * 2}" y="{y * 2 + 3}" width="3" height="2" fill="{[TEAL, TEAL, AMBER][k]}"/>'
    for cy, c in ((212, TEAL), (230, '#ff6fd8')):
        live += (f'<g transform="translate(38 {cy})"><circle r="8" fill="none" stroke="{c}" stroke-width="4" opacity=".25"/><circle r="8" fill="none" stroke="{c}" stroke-width="1.6"/>'
                 '<g class="fan"><path d="M0 0Q3-7 6-3ZM0 0Q7 3 3 6ZM0 0Q-3 7-6 3ZM0 0Q-7-3-3-6Z" fill="#b3c2f4"/></g></g>')
    live += '<g clip-path="url(#sc)"><rect class="car" x="84" y="169" width="6" height="2" fill="#ffca7e"/><rect class="car" style="animation-delay:-2.4s" x="84" y="171" width="5" height="2" fill="#ff8a75"/></g>'
    zed = '' if state['awake'] else ''.join(f'<path class="z" style="animation-delay:{d}s" d="M{x} {y}h5l-5 6h5" fill="none" stroke="#e6eefa" stroke-width="1.4"/>' for x, y, d in [(312, 146, 0), (320, 140, -2)])
    glows = ''.join(f'<radialGradient id="g{i}"><stop stop-color="{c}" stop-opacity="{o}"/><stop offset="1" stop-color="{c}" stop-opacity="0"/></radialGradient>'
                    for i, (c, o) in enumerate([('#b48cff', .28 * look['lamps']), ('#7fb4ff', .55 * look['lamps']), ('#ffb347', .5 * look['lamps']), ('#7f9cff', .3)]))
    pools = '<ellipse cx="218" cy="34" rx="125" ry="85" fill="url(#g0)"/><ellipse cx="218" cy="118" rx="130" ry="95" fill="url(#g1)"/><ellipse cx="120" cy="156" rx="70" ry="55" fill="url(#g3)"/><ellipse cx="350" cy="60" rx="110" ry="70" fill="url(#g3)"/>'
    warm = '<circle class="tw" cx="388" cy="98" r="50" fill="url(#g2)"/>'
    spill = '<ellipse cx="218" cy="186" rx="110" ry="9" fill="url(#g1)"/>'
    css = ('path{stroke-width:.2}.sm,.z{stroke-width:1.6}@keyframes flip{0%{visibility:visible}50%,100%{visibility:hidden}}'
           '.a0,.t0,.l0{animation:flip .36s step-end infinite}.a1,.t1,.l1{visibility:hidden;animation:flip .36s step-end -.18s infinite}'
           '.t0{animation-duration:2.6s}.t1{animation-duration:2.6s;animation-delay:-1.3s}.l0{animation-duration:3.2s}.l1{animation-duration:3.2s;animation-delay:-1.6s}'
           '@keyframes ty{0%{transform:scaleX(0)}9%,86%{transform:scaleX(1);opacity:1}90%,100%{transform:scaleX(1);opacity:0}}.ty{transform-box:fill-box;animation:ty 9s steps(12) both infinite}'
           '@keyframes br{50%{transform:translateY(1px)}}.br,.cat{animation:br 3s ease-in-out infinite}@keyframes nod{0%,60%{transform:translateY(0)}70%,90%{transform:translateY(1.5px)}}.nod{animation:nod 1.4s ease-in-out infinite}'
           '@keyframes z{0%{transform:translate(0,5px);opacity:0}30%{opacity:.9}100%{transform:translate(-6px,-16px);opacity:0}}.z{animation:z 4s linear infinite}'
           '@keyframes tw{50%{opacity:.35}}.tw{animation:tw 3s ease-in-out infinite}@keyframes fl{50%{transform:scaleY(.86)}}.fl{transform-box:fill-box;transform-origin:bottom;animation:fl .5s ease-in-out infinite}'
           '@keyframes sm{0%{transform:translateY(5px);opacity:0}40%{opacity:.7}100%{transform:translateY(-9px);opacity:0}}.sm{animation:sm 2.7s linear infinite}'
           '@keyframes led{50%{opacity:.15}}.led{animation:led 1.1s steps(1) infinite}@keyframes fan{to{transform:rotate(360deg)}}.fan{animation:fan 1.2s linear infinite}'
           '@keyframes car{to{transform:translateX(70px)}}.car{animation:car 4s linear infinite}'
           '@keyframes sign{0%,100%{transform:rotate(-1.1deg)}50%{transform:rotate(1.1deg)}}.sign{transform-origin:218px 0;animation:sign 5s ease-in-out infinite}')
    body = (f'<defs><linearGradient id="w" x2="0" y2="1"><stop stop-color="{look["wall"][0]}"/><stop offset="1" stop-color="{look["wall"][1]}"/></linearGradient>{glows}'
            '<clipPath id="sc"><path d="M90 136h60v37h-60z"/></clipPath></defs>'
            f'<rect width="{W * 2}" height="{H * 2}" fill="url(#w)"/>{show(wall)}{pools}{back}{sky}{palm}{front}{show(poster)}'
            f'<g class="sign">{board}</g>{warm}{shelves()}{desk(state["week"], 1.35 if phase == "day" else 1)}{spill}{live}{show(news)}{code}{leaves}{cat(state["awake"])}{zed}{coder()}')
    art = svg(W * 2, H * 2, body, css, f'Pixel-art coding room, {phase} in India. Latest commit in {state["title"]}: {state["message"]}')
    return art.replace(f'width="{W * 2}" height="{H * 2}"', f'width="{W * 6}" height="{H * 6}"', 1)


def runner():
    """A small jogging developer carrying a laptop."""
    c = {'h': '#20182f', 's': '#c98a68', 'b': '#2f9c92', 'd': '#1f6c70', 'j': '#5b6fc0', 'w': '#f2f5ff', 'l': '#c9d6f2', 'o': CORAL}
    top = ['....hhhh....', '...hhhhhh...', '...hhssss...', '...ohsss....', '....sss.....', '...bbbbb....', '..bbbbbbll..', '..bdbbbslll.', '..s.bbb.ll..', '....bbb.....']
    legs = [['...jjjjj....', '..jjj.jjj...', '.jjj...jjj..', '.ww.....jj..', '........www.'], ['....jjjj....', '....jjjj....', '...jj.jj....', '..ww..jj....', '......www...'],
            ['...jjjjj....', '..jjj..jj...', '..jj...jjj..', '.jj.....ww..', 'www.........'], ['....jjjj....', '....jjjj....', '....jjjj....', '...jj.ww....', '..www.......']]
    body = ''
    for i, leg in enumerate(legs):
        p = Pixels(DAY, True); p.sprite(1, 1.5 + i % 2 * .5, top + leg, c)
        body += f'<g class="q" style="animation-delay:{i * .13 - .52:.2f}s">{p.svg()}</g>'
    css = '@keyframes q{0%{visibility:visible}25%,100%{visibility:hidden}}.q{visibility:hidden;animation:q .52s step-end infinite}@media(prefers-reduced-motion:reduce){.q:first-of-type{visibility:visible}}'
    return svg(28, 36, body, 'path{stroke-width:.2}' + css, 'Running developer').replace('width="28" height="36"', 'width="84" height="108"', 1)


def mug():
    p = Pixels(DAY, True)
    p.oval(14, 11.5, 3.4, 3.6, '#c9d6ec')
    for a in range(24, 34):
        for b in range(19, 28):
            if ((a + .5 - 28) / 3.8) ** 2 + ((b + .5 - 23) / 4.2) ** 2 <= 1:
                p.p.pop((a, b), None)
    p.rect(3, 7, 11, 9.5, '#f3f7ff', True); p.rect(11.5, 7.5, 2.5, 8.5, '#c3d0e8'); p.rect(4, 8, 1, 7, '#ffffff'); p.rect(2.5, 6, 12, 1.7, '#ffffff', True); p.rect(3.5, 6.5, 10, .8, '#7a4527')
    p.rect(1, 16.5, 16, 1.5, '#c07a5c', True); p.rect(6, 10, 4.5, 3.5, TEAL, True)
    steam = ''.join(f'<path class="s" style="animation-delay:{-i * .8:.1f}s" d="M{x} 11q-3-2.5 0-5t0-4" fill="none" stroke="#d7eafa" stroke-width="1.4" stroke-linecap="round"/>' for i, x in enumerate((11, 17, 23)))
    css = 'path{stroke-width:.2}@keyframes s{0%{transform:translateY(3px);opacity:0}40%{opacity:.8}100%{transform:translateY(-4px);opacity:0}}.s{stroke-width:1.4;animation:s 2.4s linear infinite}'
    return svg(36, 37, show(p) + steam, css, 'Coffee').replace('width="36" height="37"', 'width="108" height="111"', 1)


# Songs for each part of the day: title, artists. One is picked at every refresh.
SONGS = {
    'dawn': ('Morning boost', [('Viva La Vida', 'Coldplay'), ('Happy', 'Pharrell Williams'), ('Walking on Sunshine', 'Katrina and the Waves'), ('Good Life', 'OneRepublic')]),
    'day': ('Work energy', [('Blinding Lights', 'The Weeknd'), ('Uptown Funk', 'Mark Ronson, Bruno Mars'), ('Levitating', 'Dua Lipa'), ('Believer', 'Imagine Dragons'),
                            ("Can't Stop the Feeling!", 'Justin Timberlake')]),
    'evening': ('Sunset party', [('Shape of You', 'Ed Sheeran'), ('Cheap Thrills', 'Sia, Sean Paul'), ('Watermelon Sugar', 'Harry Styles'), ('Sunflower', 'Post Malone, Swae Lee')]),
    'night': ('Late-night coding', [('Wake Me Up', 'Avicii'), ('Starboy', 'The Weeknd, Daft Punk'), ('Titanium', 'David Guetta, Sia'), ("Don't Start Now", 'Dua Lipa'), ('Midnight City', 'M83')])}


def song_for(phase, day):
    songs = SONGS[phase][1]
    return songs[day.toordinal() % len(songs)]


def status_bar(state):
    """A music card: the song picked for this time of day."""
    title, artists = state['song']
    vibe, green = SONGS[state['phase']][0], '#1DB954'
    icon = (Path(__file__).resolve().parents[1] / 'assets/icons/spotify.svg').read_text(encoding='utf8')
    mark = re.search(r'<path d="[^"]+"', icon)[0] + f' fill="{green}"/>'
    css = ('@keyframes eq{0%,100%{transform:scaleY(.25)}50%{transform:scaleY(1)}}.e{transform-box:fill-box;transform-origin:bottom;animation:eq 1s ease-in-out infinite}'
           '@keyframes go{from{transform:scaleX(0)}to{transform:scaleX(1)}}.go{transform-origin:62px 0;animation:go 30s linear infinite}'
           '@keyframes dot{to{transform:translateX(424px)}}.dot{animation:dot 30s linear infinite}')
    bars = ''.join(f'<rect class="e" style="animation-duration:{d}s;animation-delay:{-d * i * .37:.2f}s" x="{458 + i * 6}" y="9" width="4" height="22" rx="1" fill="{green}"/>'
                   for i, d in enumerate((.9, 1.25, .75, 1.1, .95)))
    return svg(500, 58, f'<rect width="500" height="58" rx="7" fill="#fff"/><svg x="13" y="10" width="37" height="37" viewBox="0 0 24 24">{mark}</svg>'
               + text(62, 23, title, '#121212', 17, SANS, 700) + text(62, 40, artists, '#5f6672', 13.5, SANS, 500) + text(446, 23, vibe, '#15803d', 13, SANS, 600, 'end') + bars
               + f'<rect x="62" y="48" width="424" height="3" rx="1.5" fill="#e2e5ea"/><rect class="go" x="62" y="48" width="424" height="3" rx="1.5" fill="{green}"/><circle class="dot" cx="62" cy="49.5" r="4" fill="{green}"/>',
               css, f'{vibe}: {title} by {artists}. Listen on Spotify')
