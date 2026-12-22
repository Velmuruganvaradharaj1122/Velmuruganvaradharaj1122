"""Pixel-art project cards, contribution skyline and counters that match the room."""
import random
import textwrap

from art3d import MONO, MUTED, SANS, TEAL, TEXT, shade, svg, text
from pixel_room import DAY, INK, Pixels, show

GOLD, WOOD = '#ffd066', '#8a5238'
FONT = {k: bytes.fromhex(v) for k, v in dict(
    A='7e1111117e', B='7f49494936', C='3e41414122', D='7f4141221c', E='7f49494941', F='7f09090901', G='3e4149497a', H='7f0808087f', I='00417f4100',
    J='2040413f01', K='7f08142241', L='7f40404040', M='7f020c027f', N='7f0408107f', O='3e4141413e', P='7f09090906', Q='3e4151215e', R='7f09192946',
    S='4649494931', T='01017f0101', U='3f4040403f', V='1f2040201f', W='3f4038403f', X='6314081463', Y='0708700807', Z='6151494543').items()}
FONT.update({k: bytes.fromhex(v) for k, v in {
    '0': '3e5149453e', '1': '00427f4000', '2': '4261514946', '3': '2141454b31', '4': '1814127f10', '5': '2745454539', '6': '3c4a494930',
    '7': '0171090503', '8': '3649494936', '9': '064949291e', '-': '0808080808', '_': '4040404040', '.': '0060600000', ' ': '0000000000'}.items()})


def write(p, x, y, words, size=1.0, color=GOLD, low='#ffb044', back='#a5512a'):
    """Write chunky letters with a lit top edge and a solid drop side."""
    cells = [((i * 6 + c), r) for i, ch in enumerate(words.upper()) for c, bits in enumerate(FONT.get(ch, FONT['-'])) for r in range(7) if bits >> r & 1]
    for c, r in cells:
        p.rect(x + c * size + size / 2, y + r * size + size / 2, size, size, back)
    for c, r in cells:
        p.rect(x + c * size, y + r * size, size, size, color if r < 4 else low)
        if size >= 1.5 and (c, r - 1) not in cells:
            p.rect(x + c * size, y + r * size, size, .5, '#fff3c4')


def scale(body):
    return f'<g transform="scale(2)">{body}</g>'


BASE = 'path{stroke-width:.2}@keyframes tw{50%{opacity:.3}}.tw{animation:tw 3s ease-in-out infinite}'


def plank(p, x, y, w, h=3):
    p.rect(x, y, w, h, '#b56f55'); p.rect(x, y, w, .8, '#f4b48d'); p.rect(x, y + h - .7, w, .7, '#74423f')


def view_city():
    rng, p = random.Random(8), Pixels()
    for y, h, c in [(0, 14, '#17235a'), (14, 12, '#2b3a80'), (26, 14, '#6a528f')]:
        p.rect(5, 5 + y, 70, h, c)
    p.oval(63, 13, 4.5, 4.5, '#fff1bf')
    for x, y in [(12, 9), (22, 13), (34, 8), (47, 12), (54, 8)]:
        p.rect(x, y, .5, .5, '#ffffff')
    p.poly([(5, 38), (75, 38), (75, 45), (5, 45)], '#1d3a55')
    q = Pixels(DAY, True)
    for x, w, h, c in [(8, 7, 17, '#5b8bdc'), (17, 8, 25, '#8a78e0'), (27, 7, 14, '#3fa6a6'), (36, 9, 22, '#e6976c'), (47, 7, 28, '#5b8bdc'), (56, 8, 18, '#cf7389'), (66, 6, 12, '#3fb98d')]:
        y = 40 - h
        q.poly([(x, y), (x + 2.5, y - 2), (x + w + 2.5, y - 2), (x + w, y)], shade(c, 1.35)); q.rect(x, y, w, h, c); q.poly([(x + w, y), (x + w + 2.5, y - 2), (x + w + 2.5, 38), (x + w, 40)], shade(c, .55))
        for a in range(int((w - 1) // 2)):
            for b in range(int((h - 3) // 3)):
                q.rect(x + 1 + a * 2, y + 2 + b * 3, 1, 1.5, '#ffe9a8' if rng.random() < .6 else shade(c, .6))
    p.rect(5, 41, 70, 4, '#1a2436')
    for x in range(7, 74, 6):
        p.rect(x, 43, 3, .5, '#c9d6f2')
    cars = ''.join(f'<rect class="go" style="animation-delay:{d}s" x="6" y="{y}" width="8" height="3" fill="{c}"/>' for y, c, d in [(83, '#ff8a75', 0), (87, GOLD, -2.6)])
    return show(p) + show(q) + f'<g clip-path="url(#v)">{cars}</g>'


def view_shop():
    p = Pixels()
    p.rect(5, 5, 70, 40, '#24357a'); p.rect(5, 39, 70, 6, '#4a5a94'); p.rect(5, 39, 70, .5, '#8ea2de')
    q = Pixels(DAY, True)
    q.rect(10, 14, 60, 27, '#f0d9b5'); q.rect(10, 38, 60, 3, '#b9825c'); q.rect(13, 21, 35, 16, '#3a2140'); q.rect(52, 21, 14, 20, '#8a5238'); q.rect(54, 23, 10, 9, '#9fd8f7'); q.rect(63, 33, 1, 2, GOLD)
    for i, (c, edge) in enumerate([('#d8365e', GOLD), ('#2fa37a', '#ffe9a8'), ('#7a4fd0', GOLD), ('#f08a3c', '#fff3c4')]):
        x = 15 + i * 8.2
        q.rect(x, 22.5, 6.5, 13, c); q.rect(x, 33.5, 6.5, 2, edge); q.rect(x + 4.5, 22.5, .7, 11, shade(c, .65)); q.rect(x + 1, 22.5, .5, 11, shade(c, 1.35))
        for y in (25, 28, 31):
            q.rect(x + 2.7, y, 1, 1, edge)
    q.rect(14, 21.8, 33, .7, '#c9d6f2')
    for i in range(10):
        q.rect(8 + i * 6.4, 11, 6.4, 7, '#d8365e' if i % 2 == 0 else '#fff6e6'); q.oval(11.2 + i * 6.4, 18, 3.2, 1.8, '#b32a4b' if i % 2 == 0 else '#e6d6c0')
    q.rect(24, 5.5, 32, 5.5, WOOD, True); q.rect(24.5, 5.5, 31, .6, '#d9956a')
    write(q, 28.5, 6.7, 'SAREES', .5, back='#4a2c28')
    q.poly([(4.5 + 1, 41), (9.5, 41), (9, 45), (6, 45)], '#d9805a'); q.oval(7.5, 38.5, 2.6, 3.2, '#3fb98d')
    return show(p) + show(q) + '<path class="tw" d="M26 46l56 0l0 26l-56 0z" fill="#fff6d8" opacity=".07"/>'


def wall(p, top='#24357a', floor='#4a5a94'):
    p.rect(5, 5, 70, 40, top); p.rect(5, 39, 70, 6, floor); p.rect(5, 39, 70, .5, shade(floor, 1.35))


def view_memory():
    p = Pixels(); wall(p, '#3a2a6e', '#5c4a9c')
    back, front = Pixels(DAY, True), ''
    spots = [(c, r) for r in range(2) for c in range(5)]
    signs = {(1, 0): 'star', (3, 1): 'star', (4, 0): 'heart', (0, 1): 'heart'}
    for c, r in spots:
        x, y = 9.5 + c * 12.5, 8 + r * 17
        back.rect(x, y, 10.5, 14.5, '#7f6cf0', True); back.rect(x + .5, y, 9.5, .6, '#b5a8ff'); back.rect(x + 1.5, y + 1.5, 7.5, 11.5, '#5a48c4'); back.rect(x + 4, y + 4, 2.5, 1, '#d9d2ff'); back.rect(x + 6, y + 5, 1, 2, '#d9d2ff'); back.rect(x + 4.7, y + 7, 1.2, 1.2, '#d9d2ff'); back.rect(x + 4.7, y + 9, 1.2, 1.2, '#d9d2ff')
        kind = signs.get((c, r))
        if kind:
            f = Pixels(DAY, True)
            f.rect(x, y, 10.5, 14.5, '#f6f9ff', True)
            if kind == 'star':
                f.poly([(x + 5.2, y + 2.5), (x + 6.6, y + 6), (x + 9.2, y + 6.3), (x + 7.2, y + 8.6), (x + 8, y + 12), (x + 5.2, y + 10), (x + 2.4, y + 12), (x + 3.2, y + 8.6), (x + 1.2, y + 6.3), (x + 3.8, y + 6)], GOLD)
            else:
                f.oval(x + 3.7, y + 5.7, 2, 2, '#ff5f7e'); f.oval(x + 6.8, y + 5.7, 2, 2, '#ff5f7e'); f.poly([(x + 1.7, y + 6.2), (x + 8.8, y + 6.2), (x + 5.2, y + 11.5)], '#ff5f7e'); f.rect(x + 3, y + 4.7, 1, 1, '#ffd0da')
            front += f'<g class="flip" style="animation-delay:{0 if kind == "star" else -3}s">{show(f)}</g>'
    return show(p) + show(back) + front


def view_chat():
    p = Pixels(); wall(p, '#1d3f6e', '#3f6a94')
    q = Pixels(DAY, True)
    q.rect(17.5, 9, 1, 4, '#93a5c8'); q.oval(18, 8.5, 1.6, 1.6, '#ff8a75'); q.rect(9, 13, 18, 12, '#c9d6ee', True); q.rect(9.5, 13, 17, .6, '#ffffff'); q.rect(11, 15, 14, 8, '#1a2650', True)
    q.rect(12.5, 27, 11, 11.5, '#aebede', True); q.rect(15, 29.5, 6, 4, '#ff8a75', True); q.rect(8.5, 28, 3, 7, '#8c9ec4', True); q.rect(24.5, 28, 3, 7, '#8c9ec4', True); q.rect(13, 38.5, 4, 3, '#8c9ec4'); q.rect(19, 38.5, 4, 3, '#8c9ec4')
    q.rect(33, 9, 37, 12, '#ffffff', True); q.poly([(31, 21), (33, 16), (36, 20)], '#ffffff'); q.rect(36, 12, 26, 1.5, '#7f9cff'); q.rect(36, 15.5, 19, 1.5, '#b5c4ee')
    q.rect(42, 25, 28, 10, TEAL, True); q.poly([(70, 35), (67, 32), (72, 33)], TEAL); q.rect(45, 28, 18, 1.5, '#17736a'); q.rect(45, 31, 12, 1.5, '#17736a')
    eyes = f'<g class="blink"><rect x="27" y="35" width="6" height="6" fill="{TEAL}"/><rect x="39" y="35" width="6" height="6" fill="{TEAL}"/></g>'
    dots = ''.join(f'<rect class="hop" style="animation-delay:{k * .2:.1f}s" x="{70 + k * 8}" y="80" width="4" height="4" fill="#ffffff"/>' for k in range(3))
    return show(p) + show(q) + eyes + dots


def view_money():
    p = Pixels(); wall(p, '#1f4a5c', '#2f7a78')
    q = Pixels(DAY, True)
    q.rect(9, 9, 34, 30, '#f6f0df', True); q.rect(9.5, 9, 33, 4, '#3f74e6'); q.rect(12, 10.3, 15, 1.4, '#ffffff')
    for i, (w, c) in enumerate([(12, '#2fa37a'), (9, '#e0506a'), (14, '#2fa37a'), (7, '#e0506a')]):
        q.rect(12, 16 + i * 5, w, 1.6, '#9aa6c0'); q.rect(32, 16 + i * 5, 7, 1.6, c); q.rect(12, 19 + i * 5, 27, .5, '#d6cdb4')
    for x, k in ((49, 4), (57, 7), (65, 5)):
        for n in range(k):
            q.rect(x, 36.5 - n * 3, 7, 2.6, '#f0b23e', True); q.rect(x + .5, 36.5 - n * 3, 6, .6, '#ffe59a')
    coin = Pixels(DAY, True)
    coin.oval(60.5, 11, 4.5, 4.5, '#ffca4f'); coin.oval(60.5, 11, 3.4, 3.4, '#ffe08a')
    coin.rect(58.7, 8.8, 4, .7, '#a5712a'); coin.rect(58.7, 10.3, 4, .7, '#a5712a'); coin.rect(61, 9, .8, 2.5, '#a5712a'); coin.line(59.3, 11.5, 61.5, 13.6, '#a5712a', .7)
    return show(p) + show(q) + f'<g class="hop">{show(coin)}</g>'


def view_movie():
    p = Pixels(); p.rect(5, 5, 70, 40, '#2a1230'); p.rect(5, 37, 70, 8, '#1a0b20')
    q = Pixels(DAY, True)
    q.rect(17, 8, 46, 23, '#e9f0ff'); q.rect(18, 9, 44, 21, '#24508a'); q.poly([(18, 30), (28, 19), (36, 27), (44, 16), (62, 30)], '#1b3560'); q.oval(53, 14, 3, 3, '#fff1bf')
    for side in (0, 1):
        for k in range(3):
            x = 6 + k * 3.4 if not side else 71 - k * 3.4
            q.rect(x, 6, 3.4, 30, ['#c92f45', '#9c2136', '#d8465a'][k])
    q.rect(5.5, 5.5, 69, 4, '#c92f45'); q.rect(5.5, 8.7, 69, .8, GOLD)
    for x in range(10, 70, 11):
        q.oval(x + 4, 38, 4.2, 4, '#7a3046'); q.rect(x, 38, 8.5, 7, '#7a3046'); q.rect(x + 1, 37, 6, .7, '#b0506a')
    q.rect(62, 32, 8, 10, '#ffffff'); q.rect(63.5, 32, 1.6, 10, '#d8365e'); q.rect(67, 32, 1.6, 10, '#d8365e')
    for x, y in [(63, 31), (65.5, 30), (68, 30.5), (69.5, 31.5)]:
        q.oval(x, y, 1.5, 1.4, '#ffe9a8')
    play = Pixels(DAY, True); play.oval(40, 19.5, 5, 5, '#ffffff'); play.poly([(38.5, 16.5), (38.5, 22.5), (43.5, 19.5)], '#d8365e')
    return show(p) + '<path class="tw" d="M80 10L36 62H124Z" fill="#cfe2ff" opacity=".12"/>' + show(q) + f'<g class="beat">{show(play)}</g>'


def view_cart():
    p = Pixels(); wall(p, '#3f5f8f', '#8fa3c8')
    q = Pixels(DAY, True)
    for r in range(2):
        y = 17 + r * 11
        for i, (c, h) in enumerate([('#ff8a75', 7), ('#ffca5f', 5), ('#3fb98d', 8), ('#a69cff', 6), ('#5b8bdc', 7), ('#e0607a', 5), ('#ffe59a', 7), ('#46b8b0', 6)]):
            x = 8 + ((i + r * 3) % 8) * 8
            q.rect(x, y - h, 5.5, h, c, True); q.rect(x + 1, y - h + 2, 3.5, 1.4, '#ffffff')
        plank(q, 5.5, y, 69, 2)
    c = Pixels(DAY, True)
    c.rect(33, 25, 5, 5, '#ff8a75', True); c.rect(39, 23, 4, 7, GOLD, True); c.rect(44, 25.5, 5, 5, '#a69cff', True)
    c.poly([(29, 28), (53, 28), (50, 37), (32, 37)], '#e9f0ff')
    for x in (34, 38, 42, 46):
        c.rect(x, 29, .7, 7, '#7f93bd')
    c.rect(31, 32, 20.5, .7, '#7f93bd'); c.line(29, 28, 26, 24, '#d8365e', 1.4); c.rect(23.5, 23, 3.5, 1.5, '#d8365e'); c.rect(33, 38.5, 17, 1, '#7f93bd'); c.oval(35, 41.5, 1.7, 1.7, '#22305e'); c.oval(48, 41.5, 1.7, 1.7, '#22305e')
    return show(p) + show(q) + f'<g class="roll">{show(c)}</g>'


def view_clock():
    p = Pixels(); wall(p, '#1a2458', '#5c3a44')
    q = Pixels(DAY, True)
    plank(q, 5, 38, 70, 4); q.rect(11, 12, 58, 25, '#c9d6ee', True); q.rect(11.5, 12, 57, .8, '#ffffff'); q.rect(14, 15, 52, 19, '#0c1430', True); q.rect(18, 9.5, 9, 2.5, '#ff8a75', True); q.rect(53, 9.5, 9, 2.5, '#ff8a75', True); q.rect(15, 37, 5, 1.5, '#7f93bd'); q.rect(60, 37, 5, 1.5, '#7f93bd')
    t = Pixels()
    for ch, x in (('0', 17.5), ('9', 28.5), ('4', 43), ('5', 54)):
        for c, bits in enumerate(FONT[ch]):
            for r in range(7):
                t.rect(x + c * 1.8, 18.3 + r * 1.8, 1.5, 1.5, TEAL if bits >> r & 1 else '#142446')
    colon = f'<g class="blink"><rect x="79" y="43" width="4" height="4" fill="{TEAL}"/><rect x="79" y="53" width="4" height="4" fill="{TEAL}"/></g>'
    return show(p) + show(q) + show(t) + colon


def view_words():
    p = Pixels(); wall(p, '#2c5a4e', '#8a5238')
    q = Pixels(DAY, True)
    plank(q, 5, 39, 70, 3)
    tiles = ''
    for r, (word, marks) in enumerate([('CRANE', '02100'), ('BRAIN', '02201'), ('TRAIL', '22222')]):
        for c, (ch, m) in enumerate(zip(word, marks)):
            x, y = 12 + c * 11.3, 6.5 + r * 10.6
            f = Pixels(DAY, True)
            base = ['#6b7896', '#d9a83a', '#3fa86c'][int(m)]
            f.rect(x, y, 10, 9.3, base, True); f.rect(x + .5, y, 9, .6, shade(base, 1.4))
            for k, bits in enumerate(FONT[ch]):
                for i in range(7):
                    if bits >> i & 1:
                        f.rect(x + 2.5 + k, y + 1.4 + i, 1, 1, '#ffffff')
            tiles += f'<g class="pop" style="animation-delay:{(r * 5 + c) * .25:.2f}s">{show(f)}</g>'
    return show(p) + show(q) + tiles


VIEWS = {'city': view_city, 'shop': view_shop, 'memory': view_memory, 'chat': view_chat, 'money': view_money,
         'movie': view_movie, 'cart': view_cart, 'clock': view_clock, 'words': view_words}


def project_card(title, description, language, color, view, live):
    """One tile of the three-column project wall."""
    p = Pixels(DAY, True)
    p.rect(1, 1, 82, 85, '#16204f', True); p.rect(1.5, 1, 81, .6, '#4d62ad')
    p.rect(5, 4, 74, 44, WOOD, True); p.rect(5.5, 4, 73, .8, '#d9956a'); p.rect(5.5, 47, 73, .8, '#5a3226')
    plank(p, .5, 84, 83, 3.5)
    t = Pixels(DAY, True)
    write(t, 42 - (len(title) * 6 - 1) / 2, 52, title)
    lines = textwrap.wrap(description, 33)[:3]
    body = scale(f'{show(p)}<g transform="translate(4 2)">{VIEWS[view]()}</g>{show(t)}')
    body += ''.join(text(168, 266 + 22 * i, line, TEXT, 17.5, SANS, 500, 'middle') for i, line in enumerate(lines))
    body += f'<rect x="16" y="319" width="11" height="11" fill="{color}"/>' + text(33, 330, language, MUTED, 15, MONO)
    if live:
        body += f'<circle class="tw" cx="283" cy="325" r="5" fill="{TEAL}"/>' + text(294, 330, 'LIVE', TEAL, 14, MONO, 700)
    css = (BASE + '@keyframes go{to{transform:translateX(150px)}}.go{animation:go 5.5s linear infinite}'
           '@keyframes flip{0%,45%{visibility:hidden}50%,95%{visibility:visible}100%{visibility:hidden}}.flip{animation:flip 6s step-end infinite}'
           '@keyframes blink{50%{opacity:.1}}.blink{animation:blink 1.6s steps(1) infinite}@keyframes hop{0%,60%,100%{transform:translateY(0)}30%{transform:translateY(-4px)}}.hop{animation:hop 1.4s ease-in-out infinite}'
           '@keyframes beat{50%{transform:scale(1.14)}}.beat{transform-origin:80px 39px;animation:beat 1.8s ease-in-out infinite}'
           '@keyframes roll{0%,100%{transform:translateX(-16px)}50%{transform:translateX(24px)}}.roll{animation:roll 6s ease-in-out infinite}'
           '@keyframes pop{0%{opacity:0}4%,92%{opacity:1}97%,100%{opacity:0}}.pop{animation:pop 9s linear both infinite}')
    return svg(336, 356, '<clipPath id="v"><path d="M10 10h140v80h-140z"/></clipPath>' + body, css, f'{title.title()}: {description}')


def calendar_card(total, days, levels):
    """A pixel town: one building per week, one window per day, brighter for busier days."""
    first, last = min(days), max(days)
    offset = (first.weekday() + 1) % 7
    rng = random.Random(3)
    sky, town, lights, labels, stars = Pixels(), Pixels(DAY, True), '', '', ''
    for y, h, c in [(0, 26, '#101845'), (26, 18, '#17235a'), (44, 16, '#26337a'), (60, 14, '#4a4288'), (74, 14, '#7a5290')]:
        sky.rect(0, y, 220, h, c)
    sky.oval(16, 13, 7, 7, '#fff1bf'); sky.oval(14, 11, 1.6, 1.6, '#ecdca0'); sky.oval(18.5, 15.5, 1.2, 1.2, '#ecdca0')
    for i in range(9):                                      # distant temple tower
        half = 12 - i * 1.2
        sky.rect(62 - half, 52 - i * 3.2, half * 2, 3.4, '#33306f'); sky.rect(62 - half, 52 - i * 3.2, half * 2, .5, '#504a94')
    for x in range(0, 220, 9):
        h = rng.randrange(6, 20)
        sky.rect(x, 74 - h, 9, h + 6, rng.choice(['#2a2c68', '#302f70']))
    for _ in range(42):
        stars += f'<rect class="tw" style="animation-delay:{-rng.random() * 3:.1f}s" x="{rng.randrange(40, 436)}" y="{rng.randrange(4, 70)}" width="1" height="1" fill="#fff"/>'
    walls = ['#3c5490', '#4a4a8c', '#35607e', '#56477f', '#41598f']
    glow = [None, '#c98a3c', '#ffb84d', '#ffd66e', '#fff3b0']
    weeks = {}
    for day, level in days.items():
        col, row = divmod((day - first).days + offset, 7)
        weeks.setdefault(col, {})[row] = level
        if day.day == 1 and col < 52:
            labels += text((4 + col * 4) * 4, 383, f'{day:%b}', MUTED, 14)
    for col, week in sorted(weeks.items()):
        x, c = 4 + col * 4, walls[col % 5]
        roof = rng.choice([0, 1, 2, 3])
        top = 55 - roof
        town.rect(x, top, 3.5, 88 - top, c); town.rect(x, top, 3.5, .5, shade(c, 1.4)); town.rect(x + 3, top + .5, .5, 87.5 - top, shade(c, .65))
        if roof == 3:
            town.rect(x + 1.5, top - 3, .5, 3, '#8ea2de')
        elif roof == 1:
            town.rect(x + .5, top - 1.5, 2, 1.5, shade(c, .8))
        for row in range(7):
            level = week.get(row)
            if level is None:
                continue
            wx, wy = x + .75, 58 + row * 4
            if level:
                lights += (f'<g class="on" style="animation-delay:{.3 + col * .03:.2f}s"><rect x="{wx * 2 - 3}" y="{wy * 2 - 3}" width="10" height="11" rx="3" fill="{glow[level]}" opacity="{.12 + .1 * level:.2f}"/>'
                           f'<rect x="{wx * 2}" y="{wy * 2}" width="4" height="5" fill="{glow[level]}"/></g>')
            else:
                town.rect(wx, wy, 2, 2.5, shade(c, .52))
    street = Pixels()
    street.rect(0, 88, 220, 1, '#8ea2de'); street.rect(0, 89, 220, 1.5, '#4a5a94'); street.rect(0, 90.5, 220, 8.5, '#1a2140')
    cars = ''.join(f'<g class="{k}" style="animation-delay:{d}s"><rect x="-14" y="{y}" width="12" height="4" rx="1" fill="{c}"/><rect x="-11" y="{y - 3}" width="6" height="3" fill="#bfe6ff"/><rect x="-12" y="{y + 3}" width="2" height="2" fill="{INK}"/><rect x="-6" y="{y + 3}" width="2" height="2" fill="{INK}"/></g>'
                   for k, d, y, c in [('drive', 0, 173, '#ff8a75'), ('drive', -9, 173, TEAL), ('drive', -15, 173, GOLD)])
    words = Pixels(DAY, True)
    label = f'{total} CONTRIBUTIONS'
    write(words, 216 - len(label) * 6, 6, label)
    body = (scale(show(sky) + stars + show(town) + lights + show(street) + cars + show(words))
            + text(862, 82, f'Year ending {last:%d %b %Y}', TEXT, 15, SANS, 500, 'end') + labels)
    css = (BASE + '@keyframes on{from{opacity:0}}.on{animation:on .5s steps(3) both}@keyframes drive{to{transform:translateX(470px)}}.drive{animation:drive 18s linear infinite}')
    return svg(880, 394, body, css, f'{total} contributions in the year ending {last}. Each building is a week and each lit window is an active day')


def stats_card(values):
    """Counters on hanging wooden boards."""
    body = ''
    for i, (value, label) in enumerate(values):
        cx, digits = 37 + 73 * i, str(value)
        b = Pixels(DAY, True)
        for x in (cx - 20, cx + 18.5):
            for y in range(0, 6, 2):
                b.rect(x, y, 1.5, 1.5, '#a9b6d8'); b.rect(x + .5, y + .5, .5, .5, INK)
        b.rect(cx - 31, 6, 62, 32, WOOD, True); b.rect(cx - 30.5, 6, 61, 1, '#d9956a'); b.rect(cx - 30.5, 37, 61, 1, '#5a3226')
        b.rect(cx - 28.5, 8.5, 57, 27, '#4a2c28'); b.rect(cx - 28.5, 8.5, 57, .5, '#2f1a19')
        for x in (cx - 30, cx + 29):
            for y in (7.5, 35.5):
                b.rect(x, y, 1, 1, '#ffd98a')
        t = Pixels(DAY, True)
        size = 2 if len(digits) < 5 else 1
        write(t, cx - (len(digits) * 6 - 1) * size / 2, 11.5, digits, size)
        body += (f'<g class="sway" style="transform-origin:{cx * 4}px 0;animation-delay:{-1.4 * i}s">{scale(show(b) + show(t))}'
                 + text(cx * 4, 131, label, '#ffe9c9', 17, SANS, 600, 'middle') + '</g>')
    css = BASE + '@keyframes sway{0%,100%{transform:rotate(-1deg)}50%{transform:rotate(1deg)}}.sway{animation:sway 5s ease-in-out infinite}'
    return svg(880, 166, body, css, ', '.join(f'{v} {name.lower()}' for v, name in values))


def lights():
    """A string of lights used between sections."""
    body = '<path d="M0 5Q110 15 220 5Q330 -1 440 11" fill="none" stroke="#7288c8" style="stroke-width:1"/>'
    for i in range(18):
        x = 13 + i * 24.3
        t = x / 440
        y = round(5 + (20 * (2 * t) * (1 - 2 * t) if t < .5 else -20 * (2 * t - 1) * (2 - 2 * t) * .6 + 6 * (2 * t - 1) ** 2)) + 1
        c = [GOLD, TEAL, '#ff8a75', '#b9a8ff'][i % 4]
        body += (f'<g class="tw" style="animation-delay:{-i * .35:.2f}s"><circle cx="{x:.1f}" cy="{y + 5}" r="6" fill="{c}" opacity=".2"/><rect x="{x - 1:.1f}" y="{y - 1}" width="2" height="3" fill="#7288c8"/>'
                 f'<ellipse cx="{x:.1f}" cy="{y + 5}" rx="2.4" ry="3.3" fill="{c}"/></g>')
    return svg(880, 48, scale(body), BASE)


def icon(kind):
    p, extra, css = Pixels(DAY, True), '', BASE
    if kind == 'keys':
        p.rect(1, 6, 16, 9, '#8295d2', True); p.rect(1.5, 6, 15, .7, '#c3d0f8')
        for r in range(3):
            for c in range(6):
                p.rect(2.2 + c * 2.4, 7.5 + r * 2.3, 1.7, 1.6, [TEAL, '#f3f7ff', GOLD, '#f3f7ff', '#ff8a75', '#f3f7ff'][(c + r * 2) % 6])
        extra = '<rect class="tw" x="9" y="19" width="4" height="3" fill="#16204f"/>'
    elif kind == 'folder':
        p.rect(1.5, 4, 7, 3, '#e0a040', True); p.rect(1.5, 5.5, 15, 10, '#e0a040', True); p.rect(3, 4.8, 11, 6, '#f3f7ff'); p.rect(4, 6, 7, .7, '#9db0d8')
        p.rect(1, 8, 16, 8, '#ffca5f', True); p.rect(1.5, 8, 15, .7, '#fff3c4'); p.rect(7, 11, 4, 2, '#b9782c', True)
    else:
        for dx, dy, c in [(-6, -4, '#2f9a76'), (6, -4, '#2f9a76'), (-3.5, -8, '#3fb98d'), (3.5, -8, '#3fb98d'), (0, -9, '#5fd9a9')]:
            p.poly([(8, 11), (9 + dx * .6 - 1.6, 11 + dy * .55), (9 + dx, 11 + dy), (9 + dx * .6 + 1.6, 11 + dy * .55), (10, 11)], c)
        p.poly([(4.5, 11), (13.5, 11), (12, 17), (6, 17)], '#d9805a'); p.rect(4, 10.5, 10, 2, '#f2a37c', True)
    return svg(36, 37, show(p) + extra, css).replace('width="36" height="37"', 'width="108" height="111"', 1)


def button(label, color, mark):
    width = 34 + len(label) * 6
    p = Pixels(DAY, True)
    p.rect(1, 2, width / 2 * 1.0, 11, shade(color, .4), True)
    top = Pixels(DAY, True)
    top.rect(1, 1, width / 2, 10, '#22347a', True); top.rect(1.5, 1, width / 2 - 1, .6, shade(color, 1.2)); top.rect(1.5, 10.2, width / 2 - 1, .8, '#141d4f')
    if mark == 'play':
        top.poly([(4.5, 3), (4.5, 9.5), (9.5, 6.2)], color)
    elif mark == 'code':
        top.line(6, 3.5, 4, 6, color); top.line(4, 6, 6, 8.5, color); top.line(9, 3.5, 11, 6, color); top.line(11, 6, 9, 8.5, color)
    elif mark == 'person':
        top.oval(7, 4.2, 1.8, 1.8, color); top.rect(4.2, 6.7, 5.6, 2.8, color, True)
    else:
        top.rect(4, 3, 7, 6.5, color, True); top.rect(5, 4.5, 5, .7, '#22347a'); top.rect(5, 6.5, 5, .7, '#22347a')
    words = Pixels()
    write(words, 14, 4.2, label, .5, '#ffffff', '#dbe6ff', '#0b1434')
    css = 'path{stroke-width:.2}@keyframes push{0%,72%,100%{transform:translateY(0)}80%,88%{transform:translateY(2px)}}.v{animation:push 4s steps(2) infinite}'
    w = width + 6
    return svg(w, 30, show(p) + f'<g class="v">{show(top)}{show(words)}</g>', css, label.capitalize()).replace(f'width="{w}" height="30"', f'width="{round(w * 1.5)}" height="45"', 1)


def grid_button(label, color, mark, units):
    """A button drawn to line up under a project tile."""
    p, top, words = Pixels(DAY, True), Pixels(DAY, True), Pixels()
    p.rect(1.5, 2.5, units - 3, 13, shade(color, .4), True)
    top.rect(1.5, 1.5, units - 3, 12, '#22347a', True); top.rect(2, 1.5, units - 4, .7, shade(color, 1.2)); top.rect(2, 12.7, units - 4, .8, '#141d4f')
    x = round((units - len(label) * 6 - 10) / 2)
    if mark == 'play':
        top.poly([(x, 4), (x, 11), (x + 5.5, 7.5)], color)
    else:
        for a, b in (((x + 2.5, 4.5), (x, 7)), ((x, 7), (x + 2.5, 9.5)), ((x + 4.5, 4.5), (x + 7, 7)), ((x + 7, 7), (x + 4.5, 9.5))):
            top.line(*a, *b, color)
    write(words, x + 10, 4, label, 1, '#ffffff', '#dbe6ff', '#0b1434')
    css = 'path{stroke-width:.2}@keyframes push{0%,72%,100%{transform:translateY(0)}80%,88%{transform:translateY(2px)}}.v{animation:push 4s steps(2) infinite}'
    return svg(units * 4, 68, scale(show(p) + f'<g class="v">{show(top)}{show(words)}</g>'), css, label.capitalize())
