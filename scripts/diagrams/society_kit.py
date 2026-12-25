"""Drawing helpers for the engineers-in-society pictures: people, boxes that wrap their text, chains, cycles, bars and columns."""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lab_100 import BLUE, GREEN, GREY, INK, ORANGE, RED, arrow  # noqa: E402,F401
from svgkit import Svg  # noqa: E402,F401

OUT = 'engineers-in-society/images'
PURPLE = '#7c3aed'
TINT = {BLUE: '#dbeafe', GREEN: '#dcfce7', RED: '#fee2e2', ORANGE: '#ffedd5', PURPLE: '#ede9fe', GREY: '#f1f5f9', INK: '#f1f5f9'}
SKINS = ['#8d5524', '#6b3e1f', '#a86b3c', '#7a4a26']


def wide(t, size):
    """A safe guess at the width of a line of text."""
    return sum(.33 if c in "il.,'|:;!()[]jtfrI " else .88 if c in 'mwMW₦' else .68 if c.isupper() else .56 for c in t) * size


def wrap(t, w, size):
    out = []
    for part in t.split('|'):
        line = ''
        for word in part.split():
            new = (line + ' ' + word).strip()
            if wide(new, size) > w and line:
                out.append(line)
                line = word
            else:
                line = new
        out.append(line)
    for ln in out:
        assert wide(ln, size) <= w + 1, ('too wide', ln, w)
    return out


def words(s, x, y, t, w, size=14, color=INK, weight='normal', anchor='middle', gap=1.28):
    """Wrapped text whose middle is at y ('|' forces a new line)."""
    L = wrap(t, w, size)
    y0 = y - (len(L) - 1) * size * gap / 2 + size * .36
    for i, ln in enumerate(L):
        s.text(x, y0 + i * size * gap, ln, size=size, color=color, weight=weight, anchor=anchor)
    return len(L) * size * gap


def box(s, x, y, w, h, t='', color=BLUE, size=14, head=None, fill=None, dash=None):
    """A box with an optional bold heading and wrapped text."""
    d = f' stroke-dasharray="{dash}"' if dash else ''
    s.add(f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="9" fill="{fill or TINT[color]}" stroke="{color}" stroke-width="1.8"{d}/>')
    if head and not t:
        words(s, x + w / 2, y + h / 2, head, w - 12, size, INK, '700')
    elif head:
        a, b = wrap(head, w - 12, size + 1), wrap(t, w - 14, size)
        total = len(a) * (size + 1) * 1.25 + len(b) * size * 1.28 + 4
        assert total <= h - 6, ('too tall', head, total, h)
        yy = y + (h - total) / 2
        ha = len(a) * (size + 1) * 1.25
        words(s, x + w / 2, yy + ha / 2, head, w - 12, size + 1, color, '700')
        words(s, x + w / 2, yy + ha + 4 + len(b) * size * .64, t, w - 14, size)
    elif t:
        hh = len(wrap(t, w - 14, size)) * size * 1.28
        assert hh <= h - 4, ('too tall', t, hh, h)
        words(s, x + w / 2, y + h / 2, t, w - 14, size)


def person(s, x, y, k=1.0, shirt=BLUE, skin=0, hat=None, face='smile'):
    """A person whose feet are at (x, y); about 92k tall."""
    s.path(f'M {x - 9 * k} {y} L {x - 7 * k} {y - 34 * k} M {x + 9 * k} {y} L {x + 7 * k} {y - 34 * k}', INK, 6 * k)
    s.path(f'M {x - 17 * k} {y - 30 * k} L {x - 14 * k} {y - 62 * k} Q {x} {y - 70 * k} {x + 14 * k} {y - 62 * k} L {x + 17 * k} {y - 30 * k} Z', INK, 1.2, shirt)
    s.circle(x, y - 79 * k, round(12 * k, 1), SKINS[skin % 4], INK)
    for d in (-4, 4):
        s.circle(x + d * k, y - 81 * k, round(1.5 * k, 1), '#ffffff')
    q = {'smile': 5, 'sad': -4, 'flat': 0}[face]
    s.path(f'M {x - 5 * k} {y - 75 * k} Q {x} {y - (75 - q) * k} {x + 5 * k} {y - 75 * k}', '#ffffff', 1.5 * k)
    if hat:
        s.path(f'M {x - 16 * k} {y - 85 * k} L {x + 16 * k} {y - 85 * k} L {x + 12 * k} {y - 87 * k} Q {x} {y - 105 * k} {x - 12 * k} {y - 87 * k} Z', INK, 1.2, hat)


def tick(s, x, y, ok=True, k=1.0):
    if ok:
        s.path(f'M {x - 9 * k} {y} L {x - 2 * k} {y + 8 * k} L {x + 11 * k} {y - 9 * k}', GREEN, 4 * k)
    else:
        s.path(f'M {x - 8 * k} {y - 8 * k} L {x + 8 * k} {y + 8 * k} M {x + 8 * k} {y - 8 * k} L {x - 8 * k} {y + 8 * k}', RED, 4 * k)


def chain(name, title, items, w=None, h=96, W=760, size=14, colors=None, rows=1, note=None):
    """Boxes joined by arrows, left to right, in one or more rows. items: (head, text) or text."""
    per = math.ceil(len(items) / rows)
    gap = 26
    w = w or (W - 30 - gap * (per - 1)) / per
    H = rows * (h + 34) + 6 + (28 if note else 0)
    s = Svg(W, H, title)
    x0 = (W - per * w - gap * (per - 1)) / 2
    for i, it in enumerate(items):
        r, c = divmod(i, per)
        x, y = x0 + c * (w + gap), 20 + r * (h + 34)
        head, t = it if isinstance(it, tuple) else (None, it)
        box(s, x, y, w, h, t, (colors or [BLUE, GREEN, ORANGE, PURPLE, RED])[i % len(colors or range(5))], size, head)
        if i < len(items) - 1:
            if c < per - 1:
                arrow(s, x + w + 3, y + h / 2, x + w + gap - 3, y + h / 2, INK, 2.2)
            else:
                yy = y + h + 17
                s.path(f'M {x + w / 2} {y + h} L {x + w / 2} {yy} L {x0 + w / 2} {yy}', INK, 2)
                arrow(s, x0 + w / 2, yy, x0 + w / 2, y + h + 32, INK, 2)
    if note:
        words(s, W / 2, H - 20, note, W - 30, 14, GREY, '600')
    s.save(name + '.svg', OUT)


def cycle(name, title, items, W=620, H=400, bw=170, bh=74, size=14, middle=None, colors=None):
    """Boxes round an oval, with arrows going clockwise."""
    s = Svg(W, H, title)
    n = len(items)
    cx, cy, rx, ry = W / 2, H / 2, W / 2 - bw / 2 - 16, H / 2 - bh / 2 - 14
    P = lambda a: (cx + rx * math.sin(a), cy - ry * math.cos(a))  # noqa: E731
    C = [P(2 * math.pi * i / n) for i in range(n)]

    def edge(p, q):
        dx, dy = q[0] - p[0], q[1] - p[1]
        t = min((bw / 2 + 7) / abs(dx) if dx else 9, (bh / 2 + 7) / abs(dy) if dy else 9)
        return p[0] + dx * t, p[1] + dy * t
    for i in range(n):
        a, b = edge(C[i], C[(i + 1) % n]), edge(C[(i + 1) % n], C[i])
        arrow(s, *a, *b, INK, 2.4)
    for i, it in enumerate(items):
        head, t = it if isinstance(it, tuple) else (None, it)
        box(s, C[i][0] - bw / 2, C[i][1] - bh / 2, bw, bh, t, (colors or [BLUE, GREEN, ORANGE, PURPLE, RED])[i % len(colors or range(5))], size, head)
    if middle:
        words(s, cx, cy, middle, W - 2 * bw - 60, 15, GREY, '700')
    s.save(name + '.svg', OUT)


def columns(name, title, cols, W=760, size=14, rh=44, hh=40, note=None):
    """Columns with a coloured heading and a list of boxes. cols: (heading, colour, [items])."""
    n = max(len(c[2]) for c in cols)
    H = 24 + hh + n * (rh + 8) + 12 + (26 if note else 0)
    s = Svg(W, H, title)
    w = (W - 20 - 14 * (len(cols) - 1)) / len(cols)
    for i, (h, col, items) in enumerate(cols):
        x = 10 + i * (w + 14)
        s.rect(x, 14, w, hh, col), words(s, x + w / 2, 14 + hh / 2, h, w - 10, 15, '#ffffff', '700')
        for j, t in enumerate(items):
            box(s, x, 14 + hh + 8 + j * (rh + 8), w, rh, t, col, size)
    if note:
        words(s, W / 2, H - 18, note, W - 30, 14, GREY, '600')
    s.save(name + '.svg', OUT)


def bars(name, title, rows, unit='', W=700, left=170, note=None, top=None, fmt='{:,g}'):
    """Horizontal bars drawn to scale. rows: (label, value, colour, optional text)."""
    H = 24 + 44 * len(rows) + (30 if note else 0)
    s = Svg(W, H, title)
    m = top or max(r[1] for r in rows)
    k = (W - left - 120) / m
    for i, r in enumerate(rows):
        y = 16 + 44 * i
        s.rect(left, y, max(r[1] * k, 1.5), 30, r[2])
        words(s, left - 10, y + 15, r[0], left - 16, 14, INK, '600', 'end')
        s.text(left + r[1] * k + 8, y + 20, r[3] if len(r) > 3 else fmt.format(r[1]) + unit, size=14.5, color=r[2], anchor='start', weight='700')
    if note:
        words(s, W / 2, H - 18, note, W - 30, 14, GREY, '600')
    s.save(name + '.svg', OUT)


def timeline(name, title, events, W=780, note=None, H=230):
    """Evenly spaced events above and below a line, so labels never collide. events: (date, text, colour)."""
    s = Svg(W, H + (26 if note else 0), title)
    m = H / 2
    arrow(s, 14, m, W - 12, m, INK, 3)
    n = len(events)
    dx = (W - 60) / n
    for i, (d, t, c) in enumerate(events):
        x = 30 + dx * (i + .5)
        up = i % 2 == 0
        s.line(x, m, x, m + (-22 if up else 22), c, 2), s.circle(x, m, 6, c, INK)
        w = min(2 * dx - 8, 2 * min(x, W - x) - 6)
        L = wrap(t, w, 13)
        y0 = m - 32 - len(L) * 16 if up else m + 38
        s.text(x, y0, d, size=14.5, color=c, weight='700')
        for j, ln in enumerate(L):
            s.text(x, y0 + 17 + j * 16, ln, size=13)
    if note:
        words(s, W / 2, s.h - 16, note, W - 30, 14, GREY, '600')
    s.save(name + '.svg', OUT)
