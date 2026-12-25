"""Drawing helpers for the chemistry lessons: atoms with shells, molecules, beakers, orbital boxes, energy pictures and the periodic table."""
import math
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import physics_101 as P1  # noqa: E402
import society_kit as K  # noqa: E402
from mechanics_kit import Pic, at  # noqa: E402
from physics_102 import BLUE, GREEN, GREY, INK, ORANGE, PURPLE, RED, WATER, Plot, arrow, fit, near  # noqa: E402,F401
from physics_101 import said  # noqa: E402,F401
from society_kit import tick, words  # noqa: E402,F401
from svgkit import Svg  # noqa: E402

IMG = 'chemistry/images'
os.makedirs(IMG, exist_ok=True)
Svg.subscripts = True
SUB, SUP = str.maketrans('0123456789', '₀₁₂₃₄₅₆₇₈₉'), str.maketrans('0123456789+-', '⁰¹²³⁴⁵⁶⁷⁸⁹⁺⁻')
COL = {'H': '#f8fafc', 'C': '#475569', 'N': '#3b82f6', 'O': '#ef4444', 'Cl': '#22c55e', 'Na': '#a855f7', 'S': '#facc15', 'Mg': '#84cc16', 'F': '#86efac', 'P': '#fb923c', 'Fe': '#c2703d',
       'Ca': '#a3a3a3', 'K': '#c084fc', 'He': '#a5f3fc', 'Ne': '#a5f3fc', 'Br': '#b45309', 'Al': '#cbd5e1', 'Cu': '#d97706', 'Zn': '#94a3b8', 'Li': '#d8b4fe', 'B': '#fda4af', 'Be': '#bef264', 'I': '#7e22ce'}
RAD = {'H': .62, 'C': 1, 'N': .95, 'O': .92, 'F': .85, 'Cl': 1.15, 'Na': 1.2, 'S': 1.15}
DARK = {'C', 'N', 'O', 'Na', 'Br', 'I', 'Fe', 'Cu'}


def u(f):
    """H2SO4 -> H₂SO₄, Fe^3+ -> Fe³⁺, for the text in a picture. A number at the start or after a space stays big."""
    f = re.sub(r'\^(\d*[+-]|\d+)', lambda m: m[1].translate(SUP), f)
    return re.sub(r'(?<=[A-Za-z)\]])\d+', lambda m: m[0].translate(SUB), f).replace('<=>', '⇌').replace('->', '→')


def S(w, h, t):
    return Pic(w, h, t)


def out(s, n):
    fit(s)
    s.save(n + '.svg', IMG)


def _kit(f):
    def g(n, *a, **k):
        K.OUT = IMG
        return f(n, *a, **k)
    return g


bars, chain, columns, cycle, timeline = map(_kit, (K.bars, K.chain, K.columns, K.cycle, K.timeline))


def ball(s, x, y, sym, r=20, lab=True, c=None):
    r = r * RAD.get(sym, 1.05)
    s.circle(x, y, round(r, 1), c or COL.get(sym, '#e2e8f0'), INK)
    if lab:
        s.t(x, y + r * .3, sym if lab is True else lab, '#ffffff' if sym in DARK else INK, round(r * .85))


def mol(s, x, y, atoms, bonds=(), r=20, lab=True):
    """Balls and sticks. atoms: [(symbol, dx, dy)], bonds: [(i, j, order)]."""
    for i, j, *o in bonds:
        bond(s, x + atoms[i][1], y + atoms[i][2], x + atoms[j][1], y + atoms[j][2], o[0] if o else 1)
    for a, dx, dy in atoms:
        ball(s, x + dx, y + dy, a, r, lab)


def bond(s, x1, y1, x2, y2, o=1, c=INK, w=2.6, gap=4):
    L = math.hypot(x2 - x1, y2 - y1)
    nx, ny = -(y2 - y1) / L, (x2 - x1) / L
    if o == 'w':
        s.poly([(x1, y1), (x2 + nx * 6, y2 + ny * 6), (x2 - nx * 6, y2 - ny * 6)], c, c, 1)
    elif o == 'd':
        for i in range(1, 8):
            t = i / 7.5
            s.line(x1 + (x2 - x1) * t + nx * 6 * t, y1 + (y2 - y1) * t + ny * 6 * t, x1 + (x2 - x1) * t - nx * 6 * t, y1 + (y2 - y1) * t - ny * 6 * t, c, 2)
    elif o == 'h':
        s.line(x1, y1, x2, y2, BLUE, 2.4, '3 5')
    elif o == 1.5:
        s.line(x1, y1, x2, y2, c, w), s.line(x1 + nx * gap * 1.6, y1 + ny * gap * 1.6, x2 + nx * gap * 1.6, y2 + ny * gap * 1.6, c, w * .8, '5 4')
    else:
        for k in {1: (0,), 2: (-1, 1), 3: (-2, 0, 2)}[o]:
            s.line(x1 + nx * gap * k * .8, y1 + ny * gap * k * .8, x2 + nx * gap * k * .8, y2 + ny * gap * k * .8, c, w)


def struct(s, x, y, atoms, bonds, size=18, hi=None):
    """A drawn formula: letters joined by lines. atoms: [(text, dx, dy[, colour])]; an empty text is a corner."""
    for i, j, *o in bonds:
        (p, q) = (atoms[i], atoms[j])
        a, b = (x + p[1], y + p[2]), (x + q[1], y + q[2])
        L = math.dist(a, b)
        f, g = (12 / L if p[0] else 0), (12 / L if q[0] else 0)
        for e, z, k in ((p, a, 1), (q, b, -1)):       # a bond on the side of the text starts after the text
            n = len(e[0].lstrip('<'))
            left = e[0].startswith('<')
            if n > 1 and (b[0] - a[0]) * k * (-1 if left else 1) > abs(b[1] - a[1]) * .35:
                wd = sum(size * (.36 if ch.isdigit() else .62) for ch in e[0].lstrip('<')) - 6
                g2 = max((wd + 3) / max(abs(b[0] - a[0]), 1), 12 / L)
                if e is p:
                    f = g2
                else:
                    g = g2
        bond(s, a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f, b[0] - (b[0] - a[0]) * g, b[1] - (b[1] - a[1]) * g, o[0] if o else 1)
    for a in atoms:
        if a[0]:
            t, an, dx = u(a[0]), 'middle', 0
            if len(t) > 1:                       # keep the first letter on the bond's end
                an, dx = ('end', 6) if t[0] == '<' else ('start', -6)
                t = t.lstrip('<')
            s.t(x + a[1] + dx, y + a[2] + size * .35, t, a[3] if len(a) > 3 else INK, size, an)


def ell(s, x, y, rx, ry, fill, stroke='none', w=1.6):
    p = [(x + rx * math.cos(a * math.pi / 24), y + ry * math.sin(a * math.pi / 24)) for a in range(48)]
    s.poly(p, fill, stroke, w)


def row(s, x, y, f, size=20, gap=24, nums=None, c=INK, bc=RED):
    """A condensed formula in one line: 'CH3-CH(OH)-CH=CH2'. (..) hangs above its carbon, {..} below; '=' or '#' inside makes the
    branch's bond double or triple. nums: numbers under the groups. Gives back the middle of each group's first letter, and the end."""
    import re
    wide = lambda t: sum(size * (.42 if ch.isdigit() else .30 if ch in '+-^' else .56 if ch.islower() else .70) for ch in t)  # noqa: E731
    pos, k = [], 0
    for m in re.finditer(r'([^-=#(){}]+)((?:\([^)]*\)|\{[^}]*\})*)([-=#]?)', f):
        t, br, b = m.groups()
        w, cx = wide(t), x + size * .35
        s.t(x, y, u(t), c, size, 'start')
        for q in re.findall(r'\([^)]*\)|\{[^}]*\}', br):
            up, v = q[0] == '(', q[1:-1]
            o = {'=': 2, '#': 3}.get(v[0], 1)
            v = v.lstrip('=#')
            if up:
                bond(s, cx, y - size * .86, cx, y - size * .86 - 20, o, bc), s.t(x, y - size * .86 - 25, u(v), bc, size, 'start')
            else:
                bond(s, cx, y + 6, cx, y + 26, o, bc), s.t(x, y + 26 + size * .86, u(v), bc, size, 'start')
        if nums:
            s.t(cx, y + 22, str(nums[k]), BLUE, 13)
        pos.append(cx)
        k += 1
        x += w + 3
        if b:
            bond(s, x, y - size * .34, x + gap, y - size * .34, {'-': 1, '=': 2, '#': 3}[b], c)
            x += gap + 4
    return pos + [x]


def ring(s, x, y, r=34, kind='benzene'):
    """A six-ring with a corner on top. Gives back its corners."""
    p = [at(x, y, 90 - 60 * i, r) for i in range(6)]
    s.poly(p, 'none', INK, 2.6)
    if kind == 'benzene':
        s.circle(x, y, round(r * .58, 1), 'none', INK)
    return p


def atom(s, x, y, sym, shells, r0=20, dr=16, c=None, val=RED, q=None, note=None, cross=None):
    """A nucleus with electron shells; the last shell is drawn in red. cross=k draws k crosses among the outer electrons."""
    for i in range(len(shells)):
        s.circle(x, y, r0 + dr * (i + 1), 'none', '#94a3b8')
    s.circle(x, y, r0, c or COL.get(sym, '#fde68a'), INK), s.t(x, y + 5, sym, '#ffffff' if sym in DARK and not c else INK, 15)
    for i, n in enumerate(shells):
        R, last = r0 + dr * (i + 1), i == len(shells) - 1
        for k in range(n):
            a = 90 - 360 * k / n if n <= 4 else 90 - 90 * (k // 2) + (9 if k % 2 else -9) * (14 / R * 2.2)
            px, py = at(x, y, a, R)
            if last and cross and k >= n - cross:
                s.line(px - 4, py - 4, px + 4, py + 4, GREEN, 2.4), s.line(px - 4, py + 4, px + 4, py - 4, GREEN, 2.4)
            else:
                s.circle(px, py, 4.2, val if last else BLUE)
    R = r0 + dr * len(shells)
    if q:
        s.t(x + R * .8 + 8, y - R * .8, q, INK, 17, 'start')
    if note:
        s.t(x, y + R + 24, note)
    return R


def dots(s, x, y, sym, n, c=RED, size=24, order=None):
    """A Lewis symbol: n outer electrons round the letter."""
    s.t(x, y + size * .35, sym, INK, size)
    d = 20
    spots = {'r': (d, 0), 'l': (-d, 0), 't': (0, -d), 'b': (0, d)}
    seq = order or ('rltb' if n <= 4 else 'rltb')
    cnt = {k: 0 for k in seq}
    for i in range(n):
        cnt[seq[i % 4]] += 1
    for k, m in cnt.items():
        dx, dy = spots[k]
        for j in range(m):
            o = 0 if m == 1 else (-5 if j == 0 else 5)
            s.circle(x + dx + (o if dy else 0), y + dy + (o if dx else 0), 3.2, c)


def beaker(s, x, y, w, h, level=.6, c=WATER, lab=None, size=14):
    """A beaker standing on y with its left side at x."""
    s.rect(x, y - h * level, w, h * level, c)
    s.path(f'M {x - 6} {y - h} L {x} {y - h + 6} L {x} {y} L {x + w} {y} L {x + w} {y - h + 6} L {x + w + 6} {y - h}', INK, 2.4)
    if lab:
        s.t(x + w / 2, y + 20, lab, INK, size)


def flask(s, x, y, w, h, level=.45, c=WATER, lab=None):
    """A conical flask standing on y with its middle at x."""
    n = w * .16
    lx = lambda t: n + (w / 2 - n) * (1 - t)  # noqa: E731  half width at height t of the cone
    H = h * .7
    s.poly([(x - w / 2, y), (x + w / 2, y), (x + lx(level), y - H * level), (x - lx(level), y - H * level)], c, c, 1)
    s.path(f'M {x - n} {y - h} L {x - n} {y - H} L {x - w / 2} {y} L {x + w / 2} {y} L {x + n} {y - H} L {x + n} {y - h}', INK, 2.4)
    if lab:
        s.t(x, y + 20, lab)


def flame(s, x, y, k=1.0):
    s.path(f'M {x} {y} Q {x - 14 * k} {y - 14 * k} {x} {y - 40 * k} Q {x + 14 * k} {y - 14 * k} {x} {y} Z', ORANGE, 2, '#fde047')


def orb(s, x, y, groups, d=30, lab=True):
    """Orbital boxes. groups: [('2p', [2, 1, 1])] gives three boxes with arrows."""
    for name, bx in groups:
        for i, n in enumerate(bx):
            s.rect(x + i * d, y, d, d, '#ffffff', INK, 1.8)
            if n:
                s.arr(x + i * d + d * (.34 if n == 2 else .5), y + d - 5, 90, d - 11, None, RED, w=2)
            if n == 2:
                s.arr(x + i * d + d * .68, y + 5, 270, d - 11, None, BLUE, w=2)
        if lab:
            s.t(x + len(bx) * d / 2, y + d + 18, name)
        x += len(bx) * d + 14
    return x


def levels(s, x, w, items, y0, k, c=INK):
    """Horizontal energy lines. items: (value, label, colour)."""
    for v, t, c in items:
        s.line(x, y0 - v * k, x + w, y0 - v * k, c, 3), s.t(x + w + 8, y0 - v * k + 5, t, c, 14, 'start')


def profile(s, box, r, p, top, labs=('reactants', 'products'), c=RED, axes=True, lower=None):
    """An energy profile: reactants at r, products at p, hill at top (numbers from 0 to 1 of the box height)."""
    x, y, w, h = box
    Y = lambda v: y + h - v * h  # noqa: E731
    if axes:
        arrow(s, x, y + h, x, y - 6, INK, 2), arrow(s, x, y + h, x + w + 6, y + h, INK, 2), s.t(x + 6, y - 12, 'energy', GREY, 13), s.t(x + w, y + h + 20, 'time →', GREY, 13, 'end')

    def draw(t, c, dash=None):
        s.path(f'M {x + 10} {Y(r)} L {x + w * .28} {Y(r)} Q {x + w * .38} {Y(r)} {x + w * .43} {Y((r + t) / 2 + .02)} Q {x + w * .5} {Y(t + (t - max(r, p)) * .35)} {x + w * .57} {Y((p + t) / 2 + .02)} Q {x + w * .62} {Y(p)} {x + w * .72} {Y(p)} L {x + w - 10} {Y(p)}', c, 3, 'none', dash)
    draw(top, c)
    if lower:
        draw(lower, GREEN, '7 5')
    s.t(x + w * .15 + 4, Y(r) - 10, labs[0]), s.t(x + w * .86, Y(p) + (20 if p > .15 else -10), labs[1])
    return Y


SYMS = ('H He Li Be B C N O F Ne Na Mg Al Si P S Cl Ar K Ca Sc Ti V Cr Mn Fe Co Ni Cu Zn Ga Ge As Se Br Kr Rb Sr Y Zr Nb Mo Tc Ru Rh Pd Ag Cd In Sn Sb Te I Xe Cs Ba').split()


def place(z):
    """Period and column (1 to 18) of element z, for z up to 56."""
    if z == 1:
        return 1, 1
    if z == 2:
        return 1, 18
    for p, a in ((2, 3), (3, 11)):
        if a <= z < a + 8:
            return p, z - a + 1 if z - a < 2 else z - a + 11
    for p, a in ((4, 19), (5, 37), (6, 55)):
        if a <= z < a + 18:
            return p, z - a + 1


def ptable(s, x, y, d, fill, zs=range(1, 55), num=True, size=13):
    """The top of the periodic table. fill(z) gives a colour, or None to leave the cell white."""
    for z in zs:
        p, g = place(z)
        cx, cy = x + (g - 1) * d, y + (p - 1) * d
        s.rect(cx, cy, d, d, fill(z) or '#ffffff', INK, 1), s.t(cx + d / 2, cy + d * .66, SYMS[z - 1], INK, size)
        if num:
            s.text(cx + 3, cy + 10, z, size=8, color=GREY, anchor='start')


def gas(s, x, y, w, h, items, seed=1, r=9, wall=True, c='#f8fafc'):
    """A box with molecules at free places. items: [(symbols, count)], symbols like 'O' or 'OO' or 'HOH'."""
    import random
    rnd = random.Random(seed)
    if wall:
        s.rect(x, y, w, h, c, INK, 2)
    done = []
    for syms, n in items:
        L = r * (1 + .8 * (len(syms) - 1)) + 3
        for _ in range(n):
            for _ in range(4000):
                px, py = rnd.uniform(x + L + 2, x + w - L - 2), rnd.uniform(y + L + 2, y + h - L - 2)
                if all(math.hypot(px - q[0], py - q[1]) > L + q[2] + 1 for q in done):
                    break
            done.append((px, py, L))
            a = rnd.uniform(0, 180)
            for i, e in enumerate(syms):
                ball(s, *at(px, py, a, (i - (len(syms) - 1) / 2) * r * 1.5), e, r, False)


def seen():
    print(f'{P1.SEEN} answers found in the lessons')
