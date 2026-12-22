"""3D drawing helpers and animated cards for the profile README (standard library only).

GitHub shows README images without JavaScript, so every scene is projected to 2D
here and animated with CSS. Visitors who prefer reduced motion get a still picture.
"""
from html import escape

BG, PANEL, EDGE = '#0b1424', '#101d30', '#2a4358'
TEAL, BLUE, PURPLE, AMBER, CORAL = '#60f6db', '#7ea7ff', '#a69cff', '#ffca7e', '#fc9781'
TEXT, MUTED = '#d7eafa', '#9db6cf'
MONO = 'font-family="Consolas,Menlo,monospace"'
SANS = 'font-family="Segoe UI,Arial,sans-serif"'
CALM = '@media(prefers-reduced-motion:reduce){*{animation:none!important}}'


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
