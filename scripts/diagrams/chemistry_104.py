"""Check the numbers and formulas in chemistry lessons 21 to 26, then draw their pictures.

    python3 scripts/diagrams/chemistry_104.py

Run from the vault root. Isomers are counted by building every carbon skeleton, R and S are decided by the sense of rotation in the
drawing, and every equation drawn with react() must balance. Output: chemistry/images/c21-*.svg to c26-*.svg.
"""
import itertools
import math
import os
import random
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from chem_kit import (BLUE, COL, GREEN, GREY, INK, ORANGE, PURPLE, RED, WATER, Plot, S, arrow, at, ball, bars, beaker, bond, chain,  # noqa: E402
                      columns, ell, flame, flask, near, out, ring, row, said, seen, struct, u)
from chemistry_101 import M, count  # noqa: E402
from chemistry_102 import scale, solve  # noqa: E402

exp, ln, lg, sqrt, pi = math.exp, math.log, math.log10, math.sqrt, math.pi
WHITE = '#ffffff'


def atoms(f):
    return count(re.sub(r'[-=#{}]|\((?==)', '', f)) if '(=' not in f else count(re.sub(r'[-=#]', '', f.replace('(=O)', 'O')))


def skeletons(n):
    """How many carbon skeletons with n atoms exist, no atom with more than 4 neighbours: build and compare trees."""
    def canon(adj):
        def enc(v, p):
            return '(' + ''.join(sorted(enc(w, v) for w in adj[v] if w != p)) + ')'
        deg = {v: len(a) for v, a in adj.items()}
        left, leaves = set(adj), [v for v in adj if deg[v] <= 1]
        while len(left) > 2:
            nxt = []
            for v in leaves:
                left.discard(v)
                for w in adj[v]:
                    if w in left:
                        deg[w] -= 1
                        if deg[w] == 1:
                            nxt.append(w)
            leaves = nxt
        return max(enc(v, None) for v in left)
    level = {'()': {0: []}}
    for k in range(1, n):
        new = {}
        for adj in level.values():
            for v in adj:
                if len(adj[v]) < 4:
                    b = {a: list(c) for a, c in adj.items()}
                    b[v].append(k)
                    b[k] = [v]
                    new.setdefault(canon(b), b)
        level = new
    return len(level)


Z_ = dict(H=1, C=6, N=7, O=8, F=9, Cl=17, Br=35, I=53)


def hand(groups):
    """R or S from [(symbol, angle)] seen from the front, the fourth group pointing away."""
    a = [ang for _, ang in sorted(groups, key=lambda g: -Z_[g[0]])]
    turn = ((a[0] - a[1]) % 360, (a[1] - a[2]) % 360)
    return 'R' if turn[0] < 180 and turn[1] < 180 else 'S'


def checks():
    assert (skeletons(4), skeletons(5), skeletons(10)) == (2, 3, 75)
    assert hand([('Br', 90), ('Cl', -30), ('F', 210)]) == 'R' and hand([('Br', 90), ('F', -30), ('Cl', 210)]) == 'S'
    near(13.3 / .2, 66.5), near(10.5 / .2, 52.5)
    said('chemistry/21-', '3', '+66.5°', '+52.5°', '2', '8')
    near(4e-4 / .1, 4e-3), near(ln(2) / 4e-3, 173, .5), near(exp(-2.4), .091, .0005), near(ln(2) / 2e-3, 347, .5), near(.2 * .1 * .3, 6e-3)
    said('chemistry/22-', '4.0 \\times 10^{-3}', '173 s', '0.091', '6.0 \\times 10^{-3} mol/dm^3', '347 s')
    near(84000 / M('C2H4'), 3000), near(1600 / 64 * 22.4, 560), near(156250 / 62.5, 2500), near(M('C2H3Cl'), 62.5)
    assert next(n for n in range(1, 20) if 3 * n + 1 == 13) == 4
    said('chemistry/23-', '4', '3000', '560 dm^3', '7.5', '2500')
    near(90 / M('C6H12O6') * 2 * M('C2H5OH'), 46), near(4.6 / 46 / 2 * 22.4, 1.12)
    said('chemistry/24-', '46 g', '23', '1.12')
    near(.6 / (.5 * .02), 60), near(M('CH3COOH'), 60), near(11.7 / 17.6 * 100, 66.5, .05), near(M('CH3COOC2H5'), 88), near(.37 / .005, 74), near(M('C2H5COOH'), 74), near(.8 * .625 * 88, 44)
    said('chemistry/25-', '60 g/mol', '66.5\\%', '74 g/mol', '44')
    b = lambda K: 14 + lg(solve(lambda x: x * x - K * (.1 - x), 0, .1))  # noqa: E731
    near(b(4.4e-4), 11.8, .02), near(b(1.8e-5), 11.1, .03), near(14.9 / 18.6 * 100, 80.1, .02), near(24.6 / M('C6H5NO2') * M('C6H5NH2'), 18.6), near(14 / .311, 45, .02), near(M('C2H5NH2'), 45)
    said('chemistry/26-', '11.8', '80.1\\%', '11.1', '45 g/mol')


def react(name, title, rows, W=640, size=19, dy=56, top=44, gap=20, aw=70, plus=True):
    """Equations drawn with row(). rows: (left, above the arrow, right[, note]); left and right are formulas joined by ' + '."""
    n = 0
    hs = []
    for l, a, r, *o in rows:
        hs.append(top if '(' in re.sub(r'\([A-Z0-9a-z]+\)\d', '', l + r) else 24)
    s = S(W, sum(hs) + dy * len(rows), title)
    y = 6
    for (l, a, r, *o), h in zip(rows, hs):
        y += h
        x = 24

        def side(t, x):
            for i, f in enumerate(t.split(' + ')):
                if i:
                    s.t(x + 12, y, '+', INK, size)
                    x += 26
                x = row(s, x, y, f, size, gap)[-1] if re.search(r'[-=#(]', f) and '^' not in f else (s.t(x, y, u(f), INK, size, 'start'), x + sum(size * (.42 if c.isdigit() or c in '^+-' else .62 if c.islower() else .72) for c in f) + 4)[1]
            return x
        x = side(l, x) + 8
        s.arr(x, y - 6, 0, aw, None, INK), s.t(x + aw / 2, y - 14, a, RED, 13)
        x = side(r, x + aw + 10)
        if o:
            s.t(24, y + 25, o[0], BLUE, 14, 'start')
        y += dy
        n += 1
    out(s, name)


# ------------------------------------------------------------------ 21
def four(s, x, y, top, left, right, down, r=54, c='C', cols=(RED, BLUE, GREEN, INK)):
    """A tetrahedral carbon: top and left in the plane, right on a wedge, down on a dashed bond."""
    for a, o, t, k in ((90, 1, top, cols[0]), (205, 1, left, cols[1]), (335, 'w', right, cols[2]), (285, 'd', down, cols[3])):
        q = at(x, y, a, r)
        bond(s, *at(x, y, a, 9), *at(x, y, a, r - 16), o), s.t(q[0], q[1] + 6, u(t), k, 17, 'end' if a == 205 and len(t) > 1 else 'start' if a == 335 and len(t) > 1 else 'middle')
    s.t(x, y + 6, c, INK, 18)


def dbl(s, x, y, a, b, c, d, cols=(RED, INK, RED, INK)):
    """A double bond with a (upper left), b (lower left), c (upper right), d (lower right)."""
    bond(s, x + 8, y, x + 52, y, 2)
    s.t(x, y + 6, 'C', INK, 18), s.t(x + 60, y + 6, 'C', INK, 18)
    for t, k, ex, ey, an in ((a, cols[0], -34, -34, 'end'), (b, cols[1], -34, 34, 'end'), (c, cols[2], 94, -34, 'start'), (d, cols[3], 94, 34, 'start')):
        x0 = x if ex < 0 else x + 60
        sx = -1 if ex < 0 else 1
        s.line(x0 + sx * 9, y + (8 if ey > 0 else -8), x0 + sx * 25, y + (24 if ey > 0 else -24), INK, 2.6), s.t(x + ex + (6 if ex < 0 else -6), y + ey + (8 if ey > 0 else 4), u(t), k, 17, an)


def hand_pic(s, x, y, k=1, c='#d6a47c'):
    """A simple left or right hand (k = -1 mirrors it)."""
    p = [(-16, 40), (-20, 6), (-42, -10), (-36, -20), (-14, -8), (-14, -46), (-6, -48), (-4, -12), (0, -54), (8, -54), (8, -12), (14, -46), (22, -44), (20, -8), (28, -30), (34, -26), (26, 10), (18, 40)]
    s.poly([(x + k * a, y + b) for a, b in p], c, INK, 2)


def twentyone():
    s = S(640, 210, 'The family of isomers')
    for x, y, t, c in ((320, 26, 'isomers', '#e2e8f0'), (160, 94, 'structural', '#dbeafe'), (480, 94, 'stereoisomers', '#fee2e2'), (60, 162, 'chain', '#dbeafe'), (160, 162, 'position', '#dbeafe'), (264, 162, 'functional', '#dbeafe'), (400, 162, 'geometric', '#fee2e2'), (550, 162, 'mirror images', '#fee2e2')):
        w = len(t) * 9 + 22
        s.rect(x - w / 2, y - 18, w, 32, c, INK, 1.4), s.t(x, y + 4, t, INK, 15)
    for a, b in (((320, 40), (160, 76)), ((320, 40), (480, 76)), ((160, 108), (60, 144)), ((160, 108), (160, 144)), ((160, 108), (264, 144)), ((480, 108), (400, 144)), ((480, 108), (550, 144))):
        s.line(*a, *b, INK, 2)
    out(s, 'c21-tree')
    s = S(620, 250, 'Pairs')
    for y, a, b, t in ((50, 'CH3-CH2-CH2-CH3', 'CH3-CH(CH3)-CH3', 'chain'), (134, 'CH3-CH2-CH2-OH', 'CH3-CH(OH)-CH3', 'position'), (204, 'CH3-CH2-OH', 'CH3-O-CH3', 'functional')):
        row(s, 24, y, a), row(s, 310, y, b), s.t(520, y, t, BLUE, 16, 'start')
        assert atoms(a) == atoms(b)
    out(s, 'c21-structural')
    s = S(760, 150, 'Three of C5H12')
    for x, f, t in ((20, 'CH3-CH2-CH2-CH2-CH3', 'pentane'), (320, 'CH3-CH(CH3)-CH2-CH3', '2-methylbutane'), (570, 'CH3-C(CH3){CH3}-CH3', '2,2-dimethylpropane')):
        row(s, x, 70, f, 17, 18), s.t(x, 138, t, BLUE, 14, 'start')
    out(s, 'c21-ex1')
    s = S(520, 160, 'Cis and trans')
    dbl(s, 90, 64, 'CH3', 'H', 'CH3', 'H'), s.t(120, 146, 'cis: same side'), dbl(s, 350, 64, 'CH3', 'H', 'H', 'CH3', (RED, INK, INK, RED)), s.t(380, 146, 'trans: opposite sides'), out(s, 'c21-cis')
    s = S(520, 160, 'Z and E')
    dbl(s, 90, 64, 'winner', '', 'winner', ''), s.t(120, 146, 'Z: same side'), dbl(s, 360, 64, 'winner', '', '', 'winner', (RED, INK, INK, RED)), s.t(390, 146, 'E: opposite sides'), out(s, 'c21-ez')
    s = S(420, 150, 'E')
    dbl(s, 110, 64, 'Br', 'H', 'CH3', 'Cl', (RED, GREY, GREY, RED)), s.t(260, 40, '35 beats 1', RED, 14, 'start'), s.t(260, 104, '17 beats 6', RED, 14, 'start'), s.t(260, 72, 'opposite sides: E', INK, 16, 'start'), out(s, 'c21-ex2')
    s = S(560, 230, 'Mirror images')
    hand_pic(s, 80, 70), hand_pic(s, 200, 70, -1), s.line(140, 10, 140, 210, BLUE, 2, '6 5'), s.t(140, 226, 'mirror', BLUE, 13)
    for x, m in ((350, 1), (500, -1)):
        for a, o, t, c in ((90, 1, 'OH', RED), (205, 1, 'CH3', BLUE), (335, 'w', 'H', INK), (285, 'd', 'COOH', GREEN)):
            aa = a if m > 0 else 180 - a
            q = at(x, 90, aa, 46 if t != 'COOH' else 58)
            bond(s, *at(x, 90, aa, 9), *at(x, 90, aa, 32), o), s.t(q[0], q[1] + 6, u(t), c, 14)
        s.t(x, 96, 'C', INK, 17)
    s.line(425, 10, 425, 210, BLUE, 2, '6 5'), out(s, 'c21-hands')
    s = S(460, 190, 'Four different groups')
    four(s, 140, 86, 'OH', 'CH3', 'C2H5', 'H'), s.t(260, 60, 'four different groups:', INK, 15, 'start'), s.t(260, 86, 'a chiral centre', RED, 16, 'start'), out(s, 'c21-ex3')

    def wheel(s, x, y, g, t):
        for k, (n, a) in enumerate(g):
            q = at(x, y, a, 58)
            s.line(*at(x, y, a, 12), *at(x, y, a, 44), INK, 2.6), s.t(q[0], q[1] + 6, n, (RED, BLUE, GREEN)[k], 18)
        s.circle(x, y, 12, '#e2e8f0', INK)
        cw = g[1][1] < 0
        A = [math.radians(v) for v in (range(75, -20, -5) if cw else range(105, 200, 5))]
        p = [(x + 82 * math.cos(v), y - 82 * math.sin(v)) for v in A]
        s.path('M ' + ' L '.join(f'{a:.1f} {b:.1f}' for a, b in p), ORANGE, 3), arrow(s, *p[-2], *p[-1], ORANGE, 3), s.t(x, y + 96, t)
    s = S(560, 230, 'R and S')
    wheel(s, 140, 110, (('1', 90), ('2', -30), ('3', 210)), 'clockwise: R'), wheel(s, 400, 110, (('1', 90), ('2', 210), ('3', -30)), 'anticlockwise: S'), out(s, 'c21-rs')
    s = S(460, 230, 'R')
    wheel(s, 140, 110, (('Br', 90), ('Cl', -30), ('F', 210)), 'R'), s.t(260, 90, 'H points away from you', GREY, 15, 'start'), s.t(260, 120, '35, then 17, then 9', INK, 15, 'start'), out(s, 'c21-ex4')
    for n, lab in (('c21-light', None), ('c21-ex5', 1)):
        s = S(660, 190, 'Polarised light through a tube')
        s.circle(40, 80, 14, '#fde047', INK), s.rect(210, 50, 230, 60, '#dbeafe', INK, 2)
        for x, a, c in ((150, 90, RED), (520, 90 - 13.3 if lab else 60, RED)):
            s.circle(x, 80, 34, WHITE, INK), s.line(*at(x, 80, a, 32), *at(x, 80, a + 180, 32), c, 4)
        s.line(54, 80, 112, 80, ORANGE, 3), s.line(186, 80, 208, 80, ORANGE, 3), s.line(442, 80, 484, 80, ORANGE, 3), s.line(*at(520, 80, 90, 34), *at(520, 80, 270, 34), GREY, 1.6, '4 4'), s.t(150, 140, 'one plane'), s.t(325, 86, '0.10 g/cm³' if lab else 'the substance'), s.t(520, 140, 'turned by 13.3°' if lab else 'turned')
        if lab:
            s.dim(210, 128, 440, 128, '2.0 dm', 16)
        out(s, n)
    s = S(520, 170, 'Glove and hand')
    for x, k, t, c in ((90, 1, 'fits', GREEN), (330, -1, "doesn't fit", RED)):
        hand_pic(s, x, 70, 1), hand_pic(s, x + 100, 70, k, '#93c5fd'), s.t(x + 50, 150, t, c)
    out(s, 'c21-gloves')
    columns('c21-count', 'Two centres', [('centre 1: R', RED, ['R, R', 'R, S']), ('centre 1: S', BLUE, ['S, S', 'S, R']), ('four in all', GREEN, ['2 × 2 = 4'])], W=560, rh=34)
    s = S(620, 200, 'Looking along the bond')
    for x, off, t in ((90, 60, 'staggered'), (260, 17, 'eclipsed')):
        for i in range(3):
            a = 90 + 120 * i + off
            q = at(x, 84, a, 64)
            s.line(*at(x, 84, a, 34), *at(x, 84, a, 54), GREY, 2.6), s.t(q[0], q[1] + 5, 'H', GREY, 15)
        s.circle(x, 84, 34, WHITE, INK)
        for i in range(3):
            a = 90 + 120 * i
            q = at(x, 84, a, 64)
            s.line(x, 84, *at(x, 84, a, 54), INK, 2.6), s.t(q[0], q[1] + 5, 'H', INK, 15)
        s.t(x, 176, t)
    p = [(410, 70), (446, 112), (512, 96), (570, 122), (534, 78), (468, 92)]
    s.poly(p, 'none', INK, 3), s.t(490, 176, 'the chair'), out(s, 'c21-newman')


# ------------------------------------------------------------------ 22
def hills(s, box, pts, c=RED):
    """A smooth energy curve through (t, e) points that alternate between valleys and tops."""
    x, y, w, h = box
    q = []
    for (a, b), (d, e) in zip(pts, pts[1:]):
        for i in range(21):
            t = i / 20
            q.append((x + w * (a + (d - a) * t), y + h - h * (b + (e - b) * (1 - math.cos(pi * t)) / 2)))
    s.path('M ' + ' L '.join(f'{a:.1f} {b:.1f}' for a, b in q), c, 3)
    arrow(s, x, y + h, x, y - 6, INK, 2), arrow(s, x, y + h, x + w + 10, y + h, INK, 2), s.t(x - 4, y - 12, 'energy', GREY, 13, 'start')
    return lambda t, e: (x + w * t, y + h - h * e)


def twentytwo():
    s = S(600, 260, 'Two hills')
    P = hills(s, (50, 30, 500, 190), ((0, .4), (.1, .4), (.32, .92), (.52, .62), (.7, .78), (.9, .15), (1, .15)))
    for t, e, n, c, d in ((.32, .92, 'transition state', RED, -10), (.52, .62, 'intermediate', BLUE, 24), (.72, .78, 'transition state', RED, -10), (.06, .4, 'reactants', INK, 24), (.94, .15, 'products', INK, 22)):
        q = P(t, e)
        s.t(q[0], q[1] + d, n, c, 14)
    s.t(P(1, 0)[0], P(0, 0)[1] + 20, 'time', GREY, 13, 'end'), out(s, 'c22-profile')
    s = S(660, 230, 'Four kinds')
    for i, (t, f) in enumerate((('substitution', 0), ('addition', 1), ('elimination', 2), ('rearrangement', 3))):
        x, y = 40 + 320 * (i % 2), 50 + 110 * (i // 2)
        sq = lambda a, c, t='': (s.rect(a, y - 16, 30, 30, c, INK, 1.6), s.t(a + 15, y + 5, t, WHITE, 14))  # noqa: E731
        if f == 0:
            sq(x, BLUE), sq(x + 32, RED), s.arr(x + 76, y, 0, 50, None, INK), sq(x + 140, BLUE), sq(x + 172, GREEN)
        elif f == 1:
            sq(x, BLUE), s.t(x + 42, y + 6, '+', INK, 18), sq(x + 54, GREEN), s.arr(x + 96, y, 0, 40, None, INK), sq(x + 146, BLUE), sq(x + 178, GREEN)
        elif f == 2:
            sq(x, BLUE), sq(x + 32, RED), s.arr(x + 76, y, 0, 50, None, INK), sq(x + 140, BLUE), s.t(x + 182, y + 6, '+', INK, 18), sq(x + 194, RED)
        else:
            sq(x, BLUE), sq(x + 32, RED), sq(x + 64, GREEN), s.arr(x + 104, y, 0, 36, None, INK), sq(x + 150, BLUE), sq(x + 182, GREEN), sq(x + 214, RED)
        s.t(x + 100, y + 42, t)
    out(s, 'c22-kinds')
    columns('c22-ex1', 'Count', [('2 in, 2 out', BLUE, ['substitution']), ('2 in, 1 out', GREEN, ['addition: a pi bond goes']), ('a small one leaves', RED, ['elimination: a pi bond comes'])], W=700, rh=36)
    s = S(560, 270, 'The wheel of propagation')
    s.circle(270, 130, 74, 'none', GREY)
    for a, t, c in ((150, 'Cl•', GREEN), (330, u('CH3') + '•', RED)):
        q = at(270, 130, a, 74)
        s.circle(*q, 26, WHITE, c), s.t(q[0], q[1] + 6, t, c, 17)
    for a in (60, 240):
        q, z = at(270, 130, a + 4, 74), at(270, 130, a - 6, 74)
        arrow(s, *q, *z, INK, 3)
    s.t(180, 30, u('CH4') + ' in', BLUE, 15, 'end'), s.arr(188, 28, -28, 50, None, BLUE), s.t(420, 60, 'HCl out', INK, 15, 'start'), s.arr(334, 76, 14, 76, None, INK), s.t(440, 236, u('Cl2') + ' in', BLUE, 15, 'start'), s.arr(434, 230, 165, 80, None, BLUE), s.t(130, 216, u('CH3Cl') + ' out', INK, 15, 'end'), s.arr(216, 188, 200, 78, None, INK), s.t(40, 100, 'light starts it', ORANGE, 14, 'start'), out(s, 'c22-chain')
    s = S(700, 210, 'From behind')
    s.t(40, 96, u('HO^-'), BLUE, 20), s.arr(74, 90, 0, 40, None, RED)

    def umb(x, k, front, nuc=None, c1=INK):
        for a, o in ((100, 1), (200, 'w'), (250, 'd')):
            aa = a if k > 0 else 180 - a
            if k == 0:
                aa = (90, 250, 290)[(100, 200, 250).index(a)]
            q = at(x, 90, aa, 48)
            bond(s, *at(x, 90, aa, 9), *at(x, 90, aa, 34), o), s.t(q[0], q[1] + 6, 'H', INK, 16)
        s.t(x, 96, 'C', INK, 18)
    umb(170, 1, 0), bond(s, 180, 90, 212, 90), s.t(228, 96, 'Br', GREEN, 18), s.arr(250, 90, 0, 30, None, INK)
    umb(380, 0, 0), s.line(330, 90, 368, 90, RED, 2.4, '4 4'), s.line(392, 90, 424, 90, RED, 2.4, '4 4'), s.t(326, 96, 'HO', BLUE, 18, 'end'), s.t(440, 96, 'Br', GREEN, 18), s.arr(466, 90, 0, 34, None, INK)
    s.t(530, 96, 'HO', BLUE, 18), bond(s, 546, 90, 570, 90), umb(580, -1, 0), s.t(660, 96, u('Br^-'), GREEN, 18), s.t(170, 180, 'attack from behind'), s.t(380, 180, 'half and half'), s.t(590, 180, 'flipped over'), out(s, 'c22-sn2')
    s = S(680, 210, 'First out, then in')
    four(s, 90, 90, 'CH3', 'CH3', 'Br', 'CH3', cols=(INK, INK, GREEN, INK)), s.arr(170, 90, 0, 60, None, INK), s.t(200, 76, 'slow', RED, 14), s.circle(330, 90, 15, '#fecaca', RED), s.t(330, 96, u('C^+'), RED, 15)
    for a in (90, 210, 330):
        q = at(330, 90, a, 52)
        s.line(*at(330, 90, a, 15), *at(330, 90, a, 36), INK, 2.6), s.t(q[0], q[1] + 6, u('CH3'), INK, 15)
    s.t(330, 176, 'flat'), s.arr(420, 90, 0, 60, None, INK), s.t(450, 76, 'fast', GREEN, 14), s.t(500, 60, 'OH from one side', BLUE, 15, 'start'), s.t(500, 96, 'or from the other:', INK, 15, 'start'), s.t(500, 130, 'half and half', RED, 15, 'start'), out(s, 'c22-sn1')
    s = S(560, 200, 'What the rate says')
    for x, xl, f, c in ((50, 'RBr', lambda v: v, RED), (320, 'OH⁻', lambda v: .5, BLUE)):
        p = Plot(s, (x, 20, 180, 130), (0, 1), (0, 1.1), (), (), xl)
        p.curve(f, color=c, width=3), s.t(x - 4, 14, 'rate', GREY, 13, 'start')
    out(s, 'c22-ex2')
    s = S(560, 260, 'What is left')
    p = Plot(s, (60, 20, 420, 190), (0, 720), (0, 1.1), (173, 346, 600), (.091, .25, .5, 1), 'seconds')
    p.curve(lambda t: exp(-.004 * t), color=BLUE, width=3), s.circle(*p.P(173, .5), 5, RED), s.circle(*p.P(600, .091), 5, RED), s.t(p.P(185, 0)[0], p.P(0, .55)[1], 'half-life: 173 s', RED, 14, 'start'), s.t(56, 14, 'share left', GREY, 13, 'start'), out(s, 'c22-ex3')
    s = S(560, 210, 'E2')
    s.t(60, 40, u('HO^-'), BLUE, 20), s.t(150, 70, 'H', INK, 18), s.line(158, 80, 176, 108, INK, 2.6), s.t(184, 126, 'C', INK, 18), bond(s, 194, 120, 246, 120), s.t(256, 126, 'C', INK, 18), s.line(264, 128, 282, 156, INK, 2.6), s.t(294, 174, 'Br', GREEN, 18), s.path('M 82 32 Q 120 24 142 50', RED, 2.4), arrow(s, 136, 43, 144, 53, RED, 2.4), s.path('M 176 90 Q 206 74 218 106', RED, 2.4), arrow(s, 215, 98, 219, 110, RED, 2.4), s.path('M 282 134 Q 312 134 304 154', RED, 2.4), arrow(s, 307, 146, 302, 158, RED, 2.4), s.arr(350, 120, 0, 60, None, INK), s.t(440, 126, 'C', INK, 18), bond(s, 450, 120, 494, 120, 2), s.t(504, 126, 'C', INK, 18), out(s, 'c22-e2')
    columns('c22-map', 'Which way', [('primary', BLUE, ['SN2', 'heat: some E2']), ('secondary', ORANGE, [u('CN^-') + ': SN2', 'strong base: E2']), ('tertiary', RED, ['weak base: SN1', 'strong base: E2'])], W=620, rh=34)
    react('c22-ex4', 'Three predictions', [('CH3-CH2-Br', 'CN⁻: SN2', 'CH3-CH2-CN'), ('CH3-C(CH3){CH3}-Cl', 'water: SN1', 'CH3-C(CH3){CH3}-OH'), ('CH3-C(CH3){CH3}-Br', 'hot KOH: E2', 'CH3-C(CH3)=CH2')], W=600, dy=72, aw=96, top=52)
    s = S(660, 150, 'Addition')
    q = row(s, 30, 76, 'CH2=CH2', 20, 34)
    s.t(150, 24, u('H^+'), RED, 18), s.path('M 86 58 Q 100 24 134 20', RED, 2.4), arrow(s, 126, 20.5, 138, 19, RED, 2.4), s.arr(170, 70, 0, 50, None, INK), row(s, 240, 76, 'CH3-CH2', 20, 26), s.t(340, 62, '+', RED, 18), s.t(376, 24, u('Br^-'), GREEN, 18), s.arr(368, 30, 220, 28, None, GREEN, w=2), s.arr(400, 70, 0, 50, None, INK), row(s, 470, 76, 'CH3-CH2-Br', 20, 26), s.t(290, 126, 'the carbocation', BLUE, 14), out(s, 'c22-addition')


# ------------------------------------------------------------------ 23
def twentythree():
    s = S(680, 130, 'Four families')
    for x, f, t in ((20, 'CH3-CH3', 'alkane'), (170, 'CH2=CH2', 'alkene'), (320, 'CH#CH', 'alkyne')):
        row(s, x, 60, f), s.t(x + 45, 116, t, BLUE)
    ring(s, 540, 52, 38), s.t(540, 116, 'aromatic', BLUE), out(s, 'c23-families')
    s = S(480, 330, 'The refinery column')
    for i, (t, n, c) in enumerate((('gas', 'below 30 °C', '#e0f2fe'), ('petrol', '30–180 °C', '#fef9c3'), ('kerosene', '180–260 °C', '#fde68a'), ('diesel', '260–350 °C', '#fbbf24'), ('bitumen', 'above 350 °C', '#44403c'))):
        s.rect(60, 16 + 58 * i, 130, 58, c, INK, 1.8), s.arr(192, 45 + 58 * i, 0, 50, None, INK), s.t(252, 42 + 58 * i, t, INK, 16, 'start'), s.t(252, 60 + 58 * i, n, GREY, 13, 'start')
    out(s, 'c23-oil')
    s = S(420, 170, 'Two flames')
    for x, c, d, t in ((110, '#3b82f6', '#bfdbfe', 'enough air: ' + u('CO2')), (310, ORANGE, '#fde047', 'too little: CO, soot')):
        s.path(f'M {x} 126 Q {x - 38} 84 {x} 16 Q {x + 38} 84 {x} 126 Z', c, 3, d), s.rect(x - 10, 126, 20, 10, GREY), s.t(x, 160, t)
    out(s, 'c23-burn')
    s = S(560, 100, 'Volumes')
    s.rect(30, 24, 40, 40, BLUE, INK, 1.4), s.t(50, 86, '1')
    for i in range(7):
        s.rect(120 + 46 * i, 24, 40 if i < 6 else 20, 40, '#fecaca', INK, 1.4)
    s.t(280, 86, '6.5 of oxygen'), s.t(94, 52, '+', INK, 20), out(s, 'c23-ex1')
    s = S(480, 180, 'Bromine water')
    for x, c, t in ((80, '#b45309', 'bromine water'), (330, '#f8fafc', 'with an alkene')):
        s.path(f'M {x - 24} 16 L {x - 24} 116 Q {x} 150 {x + 24} 116 L {x + 24} 16', INK, 2.4, WHITE), s.path(f'M {x - 22.5} 50 L {x - 22.5} 115 Q {x} 147 {x + 22.5} 115 L {x + 22.5} 50 Z', INK, 1, c), s.t(x, 172, t)
    s.arr(150, 80, 0, 100, None, INK), out(s, 'c23-alkene')
    s = S(700, 230, 'Two ways')
    row(s, 20, 120, 'CH3-CH=CH2', 20, 24)
    for y, f, k, t, c in ((56, 'CH3-CH-CH3', 1, 'secondary: main way', GREEN), (184, 'CH3-CH2-CH2', 2, 'primary: hardly', RED)):
        s.arr(190, 114, 28 if y < 100 else -28, 66, None, c)
        q = row(s, 266, y, f, 20, 24)
        s.t(q[k] + 8, y - 20, '+', RED, 18), s.t(266, y + 28, t, c, 14, 'start'), s.arr(q[-1] + 14, y - 6, 0, 40, None, c), row(s, q[-1] + 66, y, 'CH3-CH(Br)-CH3' if k == 1 else 'CH3-CH2-CH2-Br', 20, 24)
    out(s, 'c23-markov')
    react('c23-ex2', 'Three products', [('CH2=CH-CH2-CH3', 'HCl', 'CH3-CH(Cl)-CH2-CH3'), ('CH2=C(CH3)-CH3', 'water, acid', 'CH3-C(OH){CH3}-CH3'), ('CH2=CH-CH3', 'HBr, peroxide', 'CH2(Br)-CH2-CH3')], W=640, dy=66, aw=104, top=52)
    s = S(640, 170, 'Polymerisation')
    for i in range(3):
        row(s, 60 + 170 * i, 40, 'CH2=CH2', 18, 26)
    s.arr(300, 62, 270, 36, None, INK), row(s, 90, 142, '-CH2-CH2-CH2-CH2-CH2-CH2-'.strip('-'), 18, 22), s.line(62, 136, 86, 136, INK, 2.6), s.line(436, 136, 460, 136, INK, 2.6), s.t(480, 142, '… and on', GREY, 15, 'start'), out(s, 'c23-polymer')
    s = S(560, 90, 'Many links')
    for i in range(9):
        s.circle(40 + 44 * i, 40, 19, '#bfdbfe' if i % 2 else '#fde68a', INK), s.t(40 + 44 * i, 45, '28', INK, 13)
    s.t(430, 46, '… 3000 of them', RED, 16, 'start'), out(s, 'c23-ex3')
    s = S(560, 190, 'Carbide and water')
    flask(s, 110, 160, 110, 100, .4, WATER, None)
    for i in range(4):
        s.rect(76 + 18 * i, 146, 15, 12, '#78716c', INK, 1.2)
    s.line(110, 60, 110, 40, INK, 3), s.line(110, 40, 330, 40, INK, 3), s.line(330, 40, 330, 80, INK, 6), s.path('M 330 80 Q 318 110 330 150 Q 342 110 330 80 Z', BLUE, 2, '#dbeafe'), s.t(180, 30, u('C2H2'), INK, 16), s.t(352, 120, 'over 3000 °C', RED, 15, 'start'), s.t(180, 140, u('CaC2') + ' + water', INK, 14, 'start'), out(s, 'c23-alkyne')
    chain('c23-ex4', 'From stone to gas', [(u('CaC2'), '1.6 kg'), ('moles', '25'), (u('C2H2'), '25 mol'), ('at STP', '560 dm³')], W=640)
    s = S(640, 190, 'In and out')
    ring(s, 80, 90, 36), s.t(80, 30, 'H', INK, 17), s.line(80, 54, 80, 36, INK, 2.6), s.t(156, 40, u('E^+'), RED, 20), s.arr(146, 44, 215, 34, None, RED), s.arr(170, 90, 0, 50, None, INK), s.t(196, 78, 'slow', RED, 13)
    p = ring(s, 300, 90, 36, 'none')
    s.line(*p[0], 282, 32, INK, 2.6), s.line(*p[0], 318, 32, INK, 2.6), s.t(276, 28, 'H', INK, 17), s.t(326, 28, 'E', RED, 17), s.t(300, 104, '+', RED, 22), s.arr(376, 90, 0, 50, None, INK), s.t(400, 78, 'fast', GREEN, 13), ring(s, 500, 90, 36), s.line(500, 54, 500, 38, INK, 2.6), s.t(500, 32, 'E', RED, 17), s.t(570, 96, '+ ' + u('H^+'), INK, 18), s.t(80, 168, 'peace'), s.t(300, 168, 'no peace'), s.t(500, 168, 'peace again'), out(s, 'c23-benzene')
    s = S(560, 210, 'Where to')
    for x, g, k, t, c in ((130, 'OH', (1, 3, 5), 'a giver: ortho and para', GREEN), (410, 'NO2', (2, 4), 'a taker: meta', RED)):
        p = ring(s, x, 100, 40)
        s.line(*p[0], x, 46, INK, 2.6), s.t(x, 38, u(g), c, 18)
        for i in k:
            q = at(x, 100, 90 - 60 * i, 62)
            s.circle(*q, 9, c, INK)
        s.t(x, 200, t)
    out(s, 'c23-direct')
    s = S(640, 180, 'Nitro first')
    for i, x in enumerate((70, 280, 500)):
        p = ring(s, x, 90, 36)
        if i:
            s.line(*p[0], x, 42, INK, 2.6), s.t(x, 34, u('NO2'), RED, 17)
        if i == 2:
            q = at(x, 90, -30, 56)
            s.line(*p[2], *at(x, 90, -30, 44), INK, 2.6), s.t(q[0] + 6, q[1] + 6, 'Br', GREEN, 17)
        if i < 2:
            s.arr(x + 60, 90, 0, 80, None, INK), s.t(x + 100, 76, u(('HNO3, H2SO4', 'Br2, FeBr3')[i]), INK, 13)
    out(s, 'c23-ex5')


# ------------------------------------------------------------------ 24
def spokes(name, title, mid, arms, W=640, H=330, r=(200, 118)):
    """A hub with labelled roads. arms: (angle, over the road, at the end)."""
    s = S(W, H, title)
    x, y = W / 2, H / 2
    for a, t, e in arms:
        ex, ey = x + r[0] * math.cos(math.radians(a)), y - r[1] * math.sin(math.radians(a))
        L = math.hypot(ex - x, ey - y)
        dx, dy = (ex - x) / L, (ey - y) / L
        k = min(58 / max(abs(dx), 1e-6), 26 / max(abs(dy), 1e-6))
        arrow(s, x + dx * k, y + dy * k, ex - dx * 16, ey - dy * 16, INK, 2.4)
        lx, ly = x + dx * (L * .5 + k * .4), y + dy * (L * .5 + k * .4)
        s.t(lx + (0 if abs(dy) < .3 else 10 if dx >= 0 else -10), ly + (14 if dy < -.3 else -8), t, RED, 13, 'middle' if abs(dy) < .3 else 'start' if dx >= 0 else 'end')
        s.t(ex + dx * 8, ey + 5 + dy * 8, e, BLUE, 16, 'middle' if abs(dx) < .3 else 'start' if dx > 0 else 'end')
    s.rect(x - 52, y - 22, 104, 44, '#fde68a', INK, 2), s.t(x, y + 7, mid, INK, 19), out(s, name)


def twentyfour():
    s = S(680, 170, 'Primary, secondary, tertiary')
    for x, f, t in ((20, 'CH3-CH2-OH', 'primary: 1 neighbour'), (240, 'CH3-CH(CH3)-OH', 'secondary: 2'), (470, 'CH3-C(CH3){CH3}-OH', 'tertiary: 3')):
        row(s, x, 74, f, 20, 24, bc=INK), s.t(x, 154, t, BLUE, 15, 'start')
    out(s, 'c24-classes')
    s = S(620, 190, 'Holding hands')
    for i in range(3):
        x = 50 + 90 * i
        y = 60 + 40 * (i % 2)
        s.circle(x, y, 15, COL['O'], INK), s.t(x, y + 5, 'O', WHITE, 14), s.circle(x + 24, y + 10, 9, WHITE, INK), s.t(x + 24, y + 14, 'H', INK, 11), s.line(x - 12, y - 10, x - 26, y - 22, INK, 2.6), s.t(x - 32, y - 24, 'R', INK, 15)
        if i < 2:
            s.line(x + 34, y + 10 + (4 if i == 0 else -4), x + 74, 60 + 40 * ((i + 1) % 2) + (0 if i == 0 else 4), BLUE, 3, '4 5')
    for i in range(3):
        x = 400 + 80 * i
        s.circle(x, 84, 15, COL['O'], INK), s.t(x, 89, 'O', WHITE, 14), s.line(x - 12, 74, x - 22, 62, INK, 2.6), s.line(x + 12, 74, x + 22, 62, INK, 2.6), s.t(x - 26, 58, 'R', INK, 14), s.t(x + 26, 58, 'R', INK, 14)
    s.t(140, 176, 'alcohol: hydrogen bonds'), s.t(480, 176, 'ether: none'), out(s, 'c24-hbond')
    s = S(720, 160, 'Count the neighbours')
    for x, f, t in ((20, 'CH3-CH2-CH2-OH', 'primary'), (270, 'CH3-C(CH3){CH3}-Cl', 'tertiary'), (480, 'CH3-CH(OH)-CH2-CH3', 'secondary')):
        row(s, x, 74, f, 20, 22, bc=INK), s.t(x, 148, t, RED, 16, 'start')
    out(s, 'c24-ex1')
    s = S(520, 200, 'Fermentation')
    flask(s, 120, 170, 130, 130, .6, '#fde68a')
    r = random.Random(4)
    for _ in range(18):
        s.circle(84 + r.random() * 72, 158 - r.random() * 40, 4, WHITE, ORANGE)
    s.line(120, 40, 120, 24, INK, 3), s.line(120, 24, 210, 24, INK, 3), s.arr(210, 24, 0, 30, None, INK), s.t(250, 30, u('CO2'), INK, 17, 'start'), s.t(220, 120, 'sugar + yeast, no air', INK, 15, 'start'), s.t(220, 148, 'up to about 15% ethanol', BLUE, 15, 'start'), out(s, 'c24-making')
    s = S(520, 110, 'The mass is shared')
    s.rect(30, 20, 360, 34, '#fde68a', INK, 1.6), s.t(210, 43, 'glucose: 90 g'), s.rect(30, 60, 184, 34, '#bfdbfe', INK, 1.6), s.t(122, 83, 'ethanol: 46 g'), s.rect(214, 60, 176, 34, '#e2e8f0', INK, 1.6), s.t(302, 83, u('CO2') + ': 44 g'), out(s, 'c24-ex2')
    spokes('c24-roads', 'Roads from an alcohol', 'R–OH', ((0, 'HX', 'halide'), (55, 'acid, 170 °C', 'alkene'), (125, 'acid, 140 °C', 'ether'), (180, 'Na', 'alkoxide, ' + u('H2')), (235, 'R–COOH', 'ester'), (305, 'dichromate', 'C=O')))
    s = S(660, 280, 'Oxidation')
    q = row(s, 20, 60, 'CH3-CH2-OH')
    s.arr(q[-1] + 8, 54, 0, 50, None, ORANGE)
    q = row(s, q[-1] + 72, 60, 'CH3-C(=O)-H')
    s.arr(q[-1] + 8, 54, 0, 50, None, ORANGE), row(s, q[-1] + 72, 60, 'CH3-C(=O)-OH'), s.t(20, 86, 'primary', BLUE, 14, 'start')
    q = row(s, 20, 154, 'CH3-CH(OH)-CH3', bc=INK)
    s.arr(q[-1] + 8, 148, 0, 50, None, ORANGE), row(s, q[-1] + 72, 154, 'CH3-C(=O)-CH3'), s.t(20, 180, 'secondary', BLUE, 14, 'start')
    q = row(s, 20, 246, 'CH3-C(OH){CH3}-CH3', bc=INK)
    s.arr(q[-1] + 8, 240, 0, 50, None, ORANGE), s.t(q[-1] + 74, 247, 'nothing', RED, 17, 'start'), s.t(q[-1] + 160, 247, 'tertiary', BLUE, 14, 'start'), out(s, 'c24-oxidation')
    columns('c24-ex3', 'Three answers', [('propan-1-ol', BLUE, ['propanoic acid']), ('butan-2-ol', ORANGE, ['butanone']), ('2-methylpropan-2-ol', RED, ['no reaction'])], W=600, rh=36)
    s = S(460, 180, 'Phenol')
    p = ring(s, 90, 106, 40)
    s.line(*p[0], 90, 50, INK, 2.6), s.t(90, 42, 'OH', RED, 19), s.arr(160, 100, 0, 90, None, INK), s.t(205, 88, u('FeCl3'), INK, 14), s.path('M 296 24 L 296 126 Q 320 160 344 126 L 344 24', INK, 2.4, WHITE), s.path('M 297.5 60 L 297.5 125 Q 320 157 342.5 125 L 342.5 60 Z', INK, 1, '#7c3aed'), s.t(364, 100, 'purple', PURPLE, 16, 'start'), out(s, 'c24-phenol')
    s = S(560, 130, 'Williamson')
    row(s, 30, 80, 'C2H5-O', 22, 24), s.t(118, 66, '−', RED, 20), s.path('M 128 62 Q 170 24 212 58', RED, 2.6), arrow(s, 205, 52, 216, 62, RED, 2.6), row(s, 214, 80, 'CH3-I', 22, 24), s.arr(306, 74, 0, 50, None, INK), row(s, 376, 80, 'C2H5-O-CH3', 22, 24), out(s, 'c24-williamson')
    s = S(640, 200, 'Two plans')
    s.t(20, 60, u('(CH3)3CO^-') + ' + ' + u('CH3I'), INK, 18, 'start'), s.arr(220, 54, 0, 60, None, GREEN), s.t(296, 60, 'the ether', GREEN, 18, 'start'), s.t(20, 140, u('CH3O^-') + ' + ' + u('(CH3)3CI'), INK, 18, 'start'), s.arr(220, 134, 0, 60, None, RED), s.t(296, 140, '2-methylpropene', RED, 18, 'start'), s.t(20, 84, 'methyl halide: room for SN2', GREY, 13, 'start'), s.t(20, 164, 'tertiary halide: no room, E2', GREY, 13, 'start'), out(s, 'c24-ex4')
    spokes('c24-hub', 'The hub', 'R–X', ((0, 'Mg, dry ether', 'Grignard'), (55, u('OH^-') + ', water', 'alcohol'), (125, u("R'O^-"), 'ether'), (180, u('CN^-'), 'nitrile'), (235, u('NH3'), 'amine'), (305, 'hot KOH, ethanol', 'alkene')))
    s = S(560, 190, 'Zaitsev')
    for y, f, w, t, c in ((50, 'CH3-CH=CH-CH3', 160, 'main', GREEN), (130, 'CH2=CH-CH2-CH3', 38, 'little', GREY)):
        row(s, 30, y, f), s.rect(270, y - 22, w, 28, c), s.t(280 + w, y - 2, t, c, 15, 'start')
    out(s, 'c24-ex5')
    s = S(560, 220, 'The ozone thief')
    s.circle(250, 110, 66, 'none', GREY)
    for a, t, c in ((180, 'Cl•', GREEN), (0, 'ClO•', RED)):
        q = at(250, 110, a, 66)
        s.circle(*q, 25, WHITE, c), s.t(q[0], q[1] + 6, t, c, 16)
    arrow(s, *at(250, 110, 95, 66), *at(250, 110, 82, 66), INK, 3), arrow(s, *at(250, 110, 275, 66), *at(250, 110, 262, 66), INK, 3), s.t(120, 34, u('O3') + ' in', BLUE, 16, 'end'), s.arr(126, 32, -14, 74, None, BLUE), s.t(390, 34, u('O2') + ' out', INK, 16, 'start'), s.arr(300, 56, 18, 84, None, INK), s.t(390, 196, 'O in', BLUE, 16, 'start'), s.arr(384, 192, 162, 78, None, BLUE), s.t(120, 196, u('O2') + ' out', INK, 16, 'end'), s.arr(202, 166, 198, 76, None, INK), out(s, 'c24-ozone')


# ------------------------------------------------------------------ 25
def twentyfive():
    s = S(620, 130, 'The carbonyl group')
    for x, f, t in ((20, 'R-C(=O)-H', 'aldehyde'), (230, "R-C(=O)-R'", 'ketone'), (440, 'R-C(=O)-OH', 'carboxylic acid')):
        row(s, x, 72, f, 24, 26), s.t(x + 10, 116, t, BLUE, 16, 'start')
    out(s, 'c25-group')
    bars('c25-boil', 'Boiling points', [('butane', .5, GREY, '0 °C'), ('propanal', 49, BLUE, '49 °C'), ('propanone', 56, BLUE, '56 °C'), ('propan-1-ol', 97, ORANGE, '97 °C'), ('ethanoic acid', 118, RED, '118 °C')], W=560, left=120)
    s = S(620, 130, 'Making them')
    for y, v in ((30, ('primary alcohol', 'aldehyde', 'carboxylic acid')), (90, ('secondary alcohol', 'ketone'))):
        for i, t in enumerate(v):
            s.rect(20 + 210 * i, y - 18, 150, 36, ('#dbeafe', '#fef9c3', '#fee2e2')[i], INK, 1.4), s.t(95 + 210 * i, y + 5, t, INK, 15)
            if i:
                s.arr(210 * i - 36, y, 0, 50, None, ORANGE)
    out(s, 'c25-making')
    s = S(620, 170, 'The attack')
    s.t(50, 106, u('Nu^-'), BLUE, 22), s.path('M 72 96 Q 110 70 146 94', RED, 2.6), arrow(s, 139, 89, 150, 98, RED, 2.6), s.t(166, 110, 'C', INK, 22), bond(s, 166, 90, 166, 54, 2, RED), s.t(166, 46, 'O', RED, 22), s.path('M 176 74 Q 200 66 182 44', RED, 2.4), arrow(s, 187, 51, 179, 41, RED, 2.4), s.t(206, 120, 'δ+', RED, 14), s.arr(230, 90, 0, 44, None, INK), s.t(340, 110, 'C', INK, 22), s.line(340, 90, 340, 56, INK, 2.6), s.t(344, 48, u('O^-'), RED, 22), s.line(314, 104, 328, 104, INK, 2.6), s.t(296, 111, 'Nu', BLUE, 20), s.arr(380, 90, 0, 50, None, INK), s.t(404, 78, u('H^+'), RED, 14), s.t(500, 110, 'C', INK, 22), s.line(500, 90, 500, 56, INK, 2.6), s.t(508, 48, 'OH', RED, 22), s.line(474, 104, 488, 104, INK, 2.6), s.t(456, 111, 'Nu', BLUE, 20), out(s, 'c25-addition')
    react('c25-ex1', 'Three products', [('CH3-C(=O)-CH3', u('NaBH4'), 'CH3-CH(OH)-CH3'), ('CH3-CH2-CH2-C(=O)-H', u('NaBH4'), 'CH3-CH2-CH2-CH2-OH'), ('CH3-C(=O)-H', 'HCN', 'CH3-CH(OH)-CN')], W=600, dy=40, top=52)
    s = S(560, 190, 'Three tests')
    for x, c, t, k in ((90, '#cbd5e1', 'silver mirror', 'aldehyde'), (270, '#b91c1c', 'brick-red', 'aldehyde'), (450, '#fde047', 'yellow solid', u('CH3-CO-'))):
        s.path(f'M {x - 24} 12 L {x - 24} 106 Q {x} 140 {x + 24} 106 L {x + 24} 12', INK, 2.4, WHITE), s.path(f'M {x - 22.5} 44 L {x - 22.5} 105 Q {x} 137 {x + 22.5} 105 L {x + 22.5} 44 Z', INK, 1, c), s.t(x, 162, t), s.t(x, 182, k, GREY, 14)
    out(s, 'c25-tests')
    chain('c25-ex2', 'Three clues', [('orange solid', 'has C=O'), ('no mirror', 'a ketone'), ('yellow solid', u('has CH3-CO')), ('4 carbons', 'butanone')], W=700)
    s = S(680, 130, 'The aldol reaction')
    q = row(s, 20, 80, 'CH3-C(=O)-H')
    s.t(q[-1] + 14, 80, '+', INK, 20)
    q = row(s, q[-1] + 30, 80, 'CH3-C(=O)-H')
    s.arr(q[-1] + 10, 74, 0, 50, None, INK), s.t(q[-1] + 35, 62, 'base', RED, 13), row(s, q[-1] + 74, 80, 'CH3-CH(OH)-CH2-C(=O)-H'), out(s, 'c25-aldol')
    s = S(560, 180, 'Sharing the charge')
    struct(s, 130, 90, [('<R', -40, 0), ('C', 0, 0), ('O', 36, -40, RED), ('O', 36, 40, RED)], [(0, 1), (1, 2, 1.5), (1, 3, 1.5)], 22), s.t(184, 54, '½−', RED, 16, 'start'), s.t(184, 146, '½−', RED, 16, 'start'), s.t(270, 80, 'two oxygens share one charge', INK, 15, 'start'), s.t(270, 108, 'a content ion, so an acid', BLUE, 15, 'start'), out(s, 'c25-acid')
    chain('c25-ex3', 'From the burette', [('NaOH', '20.0 cm³, 0.50'), ('moles', '0.010'), ('mass', '0.60 g'), ('molar mass', '60 g/mol')], W=680)
    s = S(680, 150, 'An ester forms')
    q = row(s, 20, 84, 'CH3-C(=O)-OH')
    s.rect(q[2] - 12, 62, 38, 30, 'none', BLUE, 2), s.t(q[-1] + 16, 84, '+', INK, 20)
    q = row(s, q[-1] + 32, 84, 'H-O-C2H5')
    s.rect(q[0] - 12, 62, 24, 30, 'none', BLUE, 2), s.arr(q[-1] + 8, 78, 0, 44, None, INK)
    q = row(s, q[-1] + 62, 84, 'CH3-C(=O)-O-C2H5')
    s.t(q[-1] + 8, 84, '+ ' + u('H2O'), BLUE, 20, 'start'), s.t(20, 134, 'the boxed parts leave as water', BLUE, 14, 'start'), out(s, 'c25-ester')
    bars('c25-ex4', 'Yield', [('possible', 17.6, GREY, '17.6 g'), ('obtained', 11.7, GREEN, '11.7 g')], W=500, left=90)
    s = S(600, 220, 'Soap')
    s.path('M 60 60 q 14 -22 28 0 t 28 0 t 28 0 t 28 0 t 28 0', INK, 3), s.circle(48, 62, 14, '#bfdbfe', BLUE), s.t(48, 68, '−', BLUE, 18), s.t(48, 106, 'head', BLUE, 14), s.t(130, 106, 'tail', ORANGE, 14), s.t(90, 134, 'likes water', BLUE, 13, 'end'), s.t(110, 134, 'likes oil', ORANGE, 13, 'start'), s.circle(420, 104, 46, '#fde68a', INK), s.t(420, 109, 'oil')
    for i in range(12):
        a = 30 * i
        s.line(*at(420, 104, a, 34 if i % 2 else 36), *at(420, 104, a, 68), INK, 2), s.circle(*at(420, 104, a, 76), 9, '#bfdbfe', BLUE)
    s.t(420, 212, 'soap carries the oil off'), out(s, 'c25-soap')
    s = S(560, 130, 'Cut the ester')
    q = row(s, 30, 74, 'CH3-CH2-C(=O)-O-CH3', 22, 26)
    s.line(q[3] - 24, 40, q[3] - 24, 100, RED, 3, '6 4'), s.t(30, 120, 'sodium propanoate', BLUE, 15, 'start'), s.t(q[3] - 6, 120, 'methanol', GREEN, 15, 'start'), out(s, 'c25-ex5')


# ------------------------------------------------------------------ 26
def nitro(s, x, y, g, size=18):
    """Nitrogen with three groups."""
    for a, t in zip((90, 210, 330), g):
        q = at(x, y, a, 50)
        s.line(*at(x, y, a, 12), *at(x, y, a, 34), INK, 2.6), s.t(q[0], q[1] + 6, u(t), INK if t == 'H' else BLUE, size - 2, 'end' if a == 210 and t != 'H' else 'start' if a == 330 and t != 'H' else 'middle')
    s.t(x, y + 7, 'N', RED, size + 3), s.circle(x - 4, y + 16, 2.6, RED), s.circle(x + 4, y + 16, 2.6, RED)


def twentysix():
    s = S(700, 160, 'Classes of amines')
    for i, (g, t) in enumerate(((('H', 'H', 'H'), 'ammonia'), (('R', 'H', 'H'), 'primary'), (('R', 'R', 'H'), 'secondary'), (('R', 'R', 'R'), 'tertiary'))):
        nitro(s, 80 + 170 * i, 70, g), s.t(80 + 170 * i, 142, t)
    out(s, 'c26-classes')
    s = S(660, 160, 'Count at the nitrogen')
    for x, g, t in ((110, ('C(CH3)3', 'H', 'H'), 'primary: 1'), (320, ('CH3', 'C2H5', 'H'), 'secondary: 2'), (530, ('C2H5', 'C2H5', 'C2H5'), 'tertiary: 3')):
        nitro(s, x, 70, g), s.t(x, 146, t)
    out(s, 'c26-ex1')
    s = S(640, 130, 'Base strength')
    s.line(40, 60, 600, 60, INK, 2.4)
    X = lambda K: 40 + (lg(K) + 10) * 78  # noqa: E731
    for K, t, up in ((4e-10, 'aniline', 0), (1.8e-5, 'ammonia', 0), (4.4e-4, 'methylamine', 1), (5.4e-4, 'dimethylamine', 0)):
        s.circle(X(K), 60, 6, RED), s.t(X(K), 40 if up else 90, t, INK, 14)
    s.t(40, 122, 'weaker', GREY, 13, 'start'), s.t(600, 122, 'stronger', GREY, 13, 'end'), out(s, 'c26-bases')
    s = S(620, 130, 'On the pH scale')
    scale(s, 40, 66, 520, ((7, 'pure water', 0), (11.8, 'methylamine: 11.8', 0))), out(s, 'c26-ex2')
    s = S(700, 170, 'Push and pull')
    for i, (f, t, d) in enumerate((('C2H5-NH2', 'pushed', 1), ('H-NH2', 'left alone', 0), ('C6H5-NH2', 'pulled by the ring', -1), ('CH3-C(=O)-NH2', 'pulled by C=O', -1))):
        x = 20 + 165 * i
        q = row(s, x, 90, f, 18, 24)
        if d:
            a, b = q[-2] - 34, q[-2] - 4
            arrow(s, *((a, 112, b, 112) if d > 0 else (b, 112, a, 112)), GREEN if d > 0 else RED, 3)
        s.t(x, 148, t, (RED, INK, GREEN)[d + 1], 14, 'start')
    out(s, 'c26-ex3')
    s = S(560, 230, 'Four roads')
    for i, (a, b) in enumerate((('halide', u('NH3')), ('nitrile', 'reduce'), ('nitro compound', 'reduce'), ('amide', u('Br2') + ', NaOH'))):
        y = 34 + 52 * i
        s.rect(20, y - 18, 150, 34, '#dbeafe', INK, 1.4), s.t(95, y + 4, a, INK, 15), s.arr(176, y, math.degrees(math.atan2(y - 112, 230)), math.hypot(230, y - 112) - 8, None, INK, w=2), s.t(186, y - 10 if i < 2 else y + 22, b, RED, 13, 'start')
    s.rect(410, 90, 120, 44, '#fde68a', INK, 2), s.t(470, 118, 'amine', INK, 18), out(s, 'c26-making')
    spokes('c26-reactions', 'What amines do', u('R-NH2'), ((0, 'acid', 'salt'), (55, 'acid chloride', 'amide'), (125, u('HNO2') + ', cold', u('N2') + ' gas'), (235, 'aniline, ' + u('HNO2'), 'diazonium ion'), (305, 'R–Br', 'secondary amine')))
    s = S(520, 160, 'An azo dye')
    s.rect(6, 6, 500, 146, '#ffedd5')
    p, q = ring(s, 100, 80, 38), ring(s, 320, 80, 38)
    s.line(133, 61, 176, 80, INK, 2.6), s.t(188, 87, 'N', BLUE, 20), bond(s, 198, 80, 226, 80, 2), s.t(236, 87, 'N', BLUE, 20), s.line(247, 80, 287, 61, INK, 2.6), s.line(353, 99, 384, 110, INK, 2.6), s.t(388, 116, 'OH', RED, 19, 'start'), s.t(212, 142, 'orange', ORANGE, 16), out(s, 'c26-azo')
    s = S(640, 170, 'Roads through a nitrile')
    s.t(50, 90, 'R–Br', INK, 20), s.arr(88, 84, 0, 90, None, INK), s.t(132, 72, u('CN^-'), RED, 14), s.rect(190, 62, 110, 44, '#fde68a', INK, 2), s.t(245, 91, 'R–C≡N', INK, 19), s.arr(306, 74, 24, 90, None, INK), s.arr(306, 94, -24, 90, None, INK), s.t(398, 44, 'R–COOH', BLUE, 19, 'start'), s.t(398, 140, u('R-CH2-NH2'), BLUE, 19, 'start'), s.t(330, 36, 'acid, water', RED, 13, 'end'), s.t(330, 146, 'reduce', RED, 13, 'end'), out(s, 'c26-nitrile')
    chain('c26-cassava', 'Safe garri', [('grate', 'HCN is set free'), ('ferment', 'days'), ('press', 'out with the water'), ('fry', 'out with the steam')], W=700)
    react('c26-ex4', 'One carbon more', [('CH3-CH2-Br', 'CN⁻', 'CH3-CH2-CN', '2 carbons, then 3'), ('CH3-CH2-CN', 'acid, water', 'CH3-CH2-C(=O)-OH', 'still 3: propanoic acid')], W=560, dy=60, aw=90, top=50)
    bars('c26-ex5', 'Yield', [('possible', 18.6, GREY, '18.6 g'), ('obtained', 14.9, GREEN, '14.9 g')], W=500, left=90)
    s = S(700, 150, 'A peptide bond')
    q = row(s, 20, 80, 'H2N-CH(R)-CO-NH-CH(R)-COOH', 22, 28, bc=GREEN)
    s.rect(q[2] - 14, 56, q[3] + 40 - q[2], 34, 'none', RED, 2.4), s.t((q[2] + q[3]) / 2 + 8, 120, 'the peptide bond', RED), out(s, 'c26-peptide')


if __name__ == '__main__':
    checks()
    for f in (twentyone, twentytwo, twentythree, twentyfour, twentyfive, twentysix):
        f()
    seen()
