"""Draw solids made of small cubes: isometric pictures, and the three flat views with their hidden lines worked out.

A solid is a set of (x, y, z) cells: x goes right along the front, y goes back, z goes up. The views come from the cells
themselves, so a view can never disagree with the object. Used by engineering_drawing.py and get102_mocks.py.
"""
import math
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mechanics_kit import BLUE, GREEN, GREY, INK, ORANGE, RED, SAND, SKY, WOOD, Pic, at, near, rad, sqrt  # noqa: E402,F401
from society_kit import arrow, wide, words  # noqa: E402,F401

DRAW = 'engineering-drawing-and-workshop-practice/images'
TOP, LEFT, RIGHT = '#dbeafe', '#93c5fd', '#60a5fa'
C30, S30 = math.cos(rad(30)), .5


def bar(x0, x1, y0, y1, z0, z1):
    return {(x, y, z) for x in range(x0, x1) for y in range(y0, y1) for z in range(z0, z1)}


def iso(ox, oy, k):
    """Isometric axes: x runs down to the right, y runs up to the right (back), z runs up."""
    return lambda x, y, z: (ox + (x + y) * C30 * k, oy + (x - y) * S30 * k - z * k)


def isometric(s, solid, ox, oy, k, w=2, fills=(TOP, LEFT, RIGHT)):
    """The front face is on the left, the right-hand face on the right. (ox, oy) is the bottom left corner."""
    P = iso(ox, oy, k)
    # faces seen: top (+z), front (-y), right (+x)
    F = {'t': ((0, 0, 1), ((0, 0, 1), (1, 0, 1), (1, 1, 1), (0, 1, 1)), ((0, -1, 0), (1, 0, 0), (0, 1, 0), (-1, 0, 0)), fills[0]),
         'f': ((0, -1, 0), ((0, 0, 0), (1, 0, 0), (1, 0, 1), (0, 0, 1)), ((0, 0, -1), (1, 0, 0), (0, 0, 1), (-1, 0, 0)), fills[1]),
         'r': ((1, 0, 0), ((1, 0, 0), (1, 1, 0), (1, 1, 1), (1, 0, 1)), ((0, 0, -1), (0, 1, 0), (0, 0, 1), (0, -1, 0)), fills[2])}
    add = lambda a, b: tuple(p + q for p, q in zip(a, b))  # noqa: E731
    for c in sorted(solid, key=lambda c: c[0] - c[1] + c[2]):
        for n, pts, nb, fill in F.values():
            if add(c, n) in solid:
                continue
            q = [P(*add(c, p)) for p in pts]
            s.add('<path d="M ' + ' L '.join(f'{x:.1f} {y:.1f}' for x, y in q) + f' Z" fill="{fill}" stroke="{fill}" stroke-width="0.8"/>')
            for i, d in enumerate(nb):
                m = add(c, d)
                if m in solid and add(m, n) not in solid:
                    continue            # the same flat face carries on: no line
                (a, b), (c2, d2) = q[i], q[(i + 1) % 4]
                s.add(f'<line x1="{a:.1f}" y1="{b:.1f}" x2="{c2:.1f}" y2="{d2:.1f}" stroke="{INK}" stroke-width="{w}" stroke-linecap="round"/>')
    return P


def view(solid, way):
    """The solid and dashed lines of one flat view, as unit segments. way: front, top, left or right."""
    X, Y, Z = (max(c[i] for c in solid) + 1 for i in range(3))
    # each view: size, and (u, v, depth) -> cell. u goes right on the paper, v goes up on the paper, depth goes away from the eye
    U, V, D, cell = {'front': (X, Z, Y, lambda u, v, d: (u, d, v)), 'top': (X, Y, Z, lambda u, v, d: (u, v, Z - 1 - d)),
                     'right': (Y, Z, X, lambda u, v, d: (X - 1 - d, u, v)), 'left': (Y, Z, X, lambda u, v, d: (d, Y - 1 - u, v))}[way]
    col = lambda u, v: [0 <= u < U and 0 <= v < V and cell(u, v, d) in solid for d in range(D)]  # noqa: E731

    def edge(a, b):
        A, B = col(*a), col(*b)
        first = lambda c: c.index(True) if True in c else None  # noqa: E731
        if first(A) != first(B):
            return 'solid'
        # surfaces that face the eye or face away, behind the first one
        flips = lambda c: {d for d in range(1, D) if c[d] != c[d - 1]} | ({D} if c[-1] else set())  # noqa: E731
        return 'dashed' if flips(A) != flips(B) else None
    out = []
    for u in range(U + 1):
        for v in range(V):
            e = edge((u - 1, v), (u, v))
            if e:
                out.append((e, u, v, u, v + 1))
    for v in range(V + 1):
        for u in range(U):
            e = edge((u, v - 1), (u, v))
            if e:
                out.append((e, u, v, u + 1, v))
    return U, V, merge(out)


def merge(segs):
    """Join unit pieces on the same line into long ones."""
    out = []
    for e, a, b, c, d in sorted(segs, key=lambda s: (s[0], s[1] != s[3], s[1] if s[1] == s[3] else s[2], s[2] if s[1] == s[3] else s[1])):
        if out and out[-1][0] == e and out[-1][3:] == [a, b] and ((out[-1][1] == a == c) or (out[-1][2] == b == d)):
            out[-1][3:] = [c, d]
        else:
            out.append([e, a, b, c, d])
    return out


def flat(s, solid, way, x, y, k, name=None, w=2.6, below=True, fill='#ffffff'):
    """Draw one flat view with its top left corner at (x, y). Gives back its width and height on the paper."""
    U, V, segs = view(solid, way)
    P = lambda u, v: (x + u * k, y + (V - v) * k)  # noqa: E731
    s.rect(x, y, U * k, V * k, fill, opacity=0 if fill == '#ffffff' else 1)
    for e, a, b, c, d in sorted(segs):
        s.line(*P(a, b), *P(c, d), INK if e == 'solid' else GREY, w if e == 'solid' else 1.8, None if e == 'solid' else '7 5')
    if name:
        s.t(x + U * k / 2, y + V * k + 20 if below else y - 9, name, GREY, 13)
    return U * k, V * k


def volume(solid, cell):
    return len(solid) * cell ** 3


def symbol(s, x, y, k, angle):
    """The first or third angle symbol, k tall."""
    R, r, L = k / 2, k / 4, k * .95
    cx, tx = (x + L + k * .8, x) if angle == 1 else (x + R, x + k + k * .3)
    s.poly([(tx, y - r), (tx + L, y - R), (tx + L, y + R), (tx, y + r)], SKY)
    for q in (R, r):
        s.add(f'<circle cx="{cx:.1f}" cy="{y:.1f}" r="{q:.1f}" fill="{SKY if q == R else "#ffffff"}" stroke="{INK}" stroke-width="2"/>')
    s.line(tx - 8, y, tx + L + 8, y, RED, 1.2, '10 3 2 3')
    s.line(cx - R - 7, y, cx + R + 7, y, RED, 1.2, '10 3 2 3'), s.line(cx, y - R - 7, cx, y + R + 7, RED, 1.2, '10 3 2 3')


def hatch(s, pts, gap=9, up=True, fill=SAND, color=GREY):
    """A cut face: filled, with thin lines at 45 degrees, clipped to the shape."""
    n = f'h{len(s.parts)}'
    d = 'M ' + ' L '.join(f'{x:.1f} {y:.1f}' for x, y in pts) + ' Z'
    s.add(f'<clipPath id="{n}"><path d="{d}"/></clipPath><path d="{d}" fill="{fill}"/>')
    x0, x1 = min(p[0] for p in pts), max(p[0] for p in pts)
    y0, y1 = min(p[1] for p in pts), max(p[1] for p in pts)
    h, q = y1 - y0, []
    c = x0 - h
    while c < x1 + h:
        q.append(f'M {c:.1f} {y1 if up else y0:.1f} L {c + h:.1f} {y0 if up else y1:.1f}')
        c += gap * sqrt(2)
    s.add(f'<path d="{" ".join(q)}" stroke="{color}" stroke-width="1.1" clip-path="url(#{n})"/>')
    s.add(f'<path d="{d}" fill="none" stroke="{INK}" stroke-width="2.4"/>')


def fit(s, m=14):
    """Make the canvas fit the drawing, so that nothing is cut off."""
    X, Y = [], []
    num = lambda v: [float(q) for q in re.findall(r'-?\d+\.?\d*', v)]  # noqa: E731
    for p in s.parts:
        at_ = lambda k: float(re.search(rf' {k}="(-?[\d.]+)', p).group(1))  # noqa: E731
        if p.startswith('<line'):
            X += [at_('x1'), at_('x2')]
            Y += [at_('y1'), at_('y2')]
        elif p.startswith('<rect'):
            X += [at_('x'), at_('x') + at_('width')]
            Y += [at_('y'), at_('y') + at_('height')]
        elif p.startswith('<circle'):
            X += [at_('cx') - at_('r'), at_('cx') + at_('r')]
            Y += [at_('cy') - at_('r'), at_('cy') + at_('r')]
        elif p.startswith('<text') and 'rotate' not in p:
            t = re.sub('<[^>]+>', '', p)
            w = wide(t, at_('font-size')) * 1.03
            a = re.search('text-anchor="(\\w+)"', p).group(1)
            x = at_('x') - (0 if a == 'start' else w if a == 'end' else w / 2)
            X += [x, x + w] if t.strip() else []
            Y += [at_('y') - at_('font-size') * .8, at_('y') + 4] if t.strip() else []
        elif p.startswith('<path') and 'clip-path=' not in p:
            for c, v in re.findall(r'([MLQA])([^MLQAZ]*)', re.search(' d="([^"]*)"', p).group(1)):
                n = num(v)[-2:] if c == 'A' else num(v)
                X += n[::2]
                Y += n[1::2]
    x0, y0 = min(X) - m, min(Y) - m
    s.parts = [f'<g transform="translate({-x0:.1f} {-y0:.1f})">'] + s.parts + ['</g>']
    s.w, s.h = round(max(X) + m - x0), round(max(Y) + m - y0)
