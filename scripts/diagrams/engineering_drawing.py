"""Check the numbers in the six engineering drawing lessons, then draw their pictures.

    python3 scripts/diagrams/engineering_drawing.py

Run from the vault root. Lessons: engineering-drawing-and-workshop-practice/01 to 05 and 16. The flat views come from the
solids themselves (drawing_kit.py). Output: engineering-drawing-and-workshop-practice/images/skt-*, ort-*, iso-*, sec-*, con-* and dev-*.svg.
"""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from drawing_kit import (BLUE, C30, DRAW, GREEN, GREY, INK, LEFT, ORANGE, RED, RIGHT, SAND, SKY, TOP, WOOD, Pic, arrow, at, bar, fit, flat, hatch, iso,  # noqa: E402
                         isometric, near, rad, sqrt, symbol, view, volume, words)
import physics_101 as P1  # noqa: E402
from physics_101 import said  # noqa: E402
from society_kit import person  # noqa: E402

pi, cos, sin, deg = math.pi, math.cos, math.sin, math.degrees
D = DRAW.replace('images', '')
STEP = bar(0, 6, 0, 4, 0, 2) | bar(0, 2, 0, 4, 2, 4)
CHAN = bar(0, 6, 0, 4, 0, 3) - bar(2, 4, 0, 4, 1, 3)
MIX = (bar(0, 5, 0, 3, 0, 1) | bar(0, 2, 0, 3, 1, 3)) - bar(4, 5, 1, 3, 0, 1)
BRACKET = bar(0, 6, 0, 4, 0, 1) | bar(0, 2, 0, 4, 1, 5)
SLOT = bar(0, 6, 0, 4, 0, 4) - bar(3, 6, 0, 4, 2, 4) - bar(1, 2, 0, 4, 2, 4)
Q1 = bar(0, 5, 0, 3, 0, 1) | bar(0, 3, 0, 3, 1, 3)
Q2 = bar(0, 4, 0, 3, 0, 3) - bar(1, 3, 0, 3, 2, 3)
CONST = '#94a3b8'


def S(w, h, t):
    return Pic(w, h, t)


def out(s, n):
    fit(s)
    s.save(n + '.svg', DRAW)


# ------------------------------------------------------------------ checks
def check():
    near(100 / 2000 * 800, 40), near(math.hypot(30, 30), 42.4, .05), near(.7 * 42.4, 29.7, .05), near(1 / sqrt(2), .71, .005)
    assert len(STEP) == 64 and 6 * 4 * 4 - 4 * 4 * 2 == 64
    said(D + '01-', '40 mm', '42.4 mm', '29.7 mm', '100 mm', '20 mm', '64', '79.1 mm')
    # views: which lines are full and which are dashed
    kinds = lambda s, w: {(e, a, b, c, d) for e, a, b, c, d in view(s, w)[2]}  # noqa: E731
    assert ('dashed', 0, 2, 4, 2) in kinds(STEP, 'left') and ('solid', 0, 2, 4, 2) in kinds(STEP, 'right')
    assert ('solid', 2, 0, 2, 4) in kinds(STEP, 'top') and ('dashed', 0, 1, 4, 1) in kinds(CHAN, 'right')
    assert ('solid', 3, 0, 3, 3) in kinds(Q1, 'top') and ('solid', 0, 1, 3, 1) in kinds(Q1, 'right') and ('dashed', 0, 2, 3, 2) in kinds(Q2, 'left')
    assert volume(MIX, 1) == 25 and volume(BRACKET, 1) == 56 and volume(SLOT, 1) == 64
    near((277 - 60) / 320, .68, .005), near((190 - 60) / 220, .59, .005), near(340 / 800, .425), near(217 / 500, .434)
    said(D + '16-', '20 mm', '30 mm', '50 mm', '25 cm^3', '0.68', '0.59', '1:2', '1:5', '45 mm')
    k = cos(rad(45)) / cos(rad(30))
    near(k, .816, .0006), near(80 * C30, 69.3, .05), near(40 * sqrt(2), 56.6, .05), near(k * 60, 49, .05), near(.816 * 40, 32.6, .05), near(.816 * 30, 24.5, .05), near(1 / k, 1.22, .006)
    near(math.hypot(60, 30), 67.1, .05), near(math.hypot(60 * C30, 60), 79.4, .05), near(60 * C30, 52, .05), near(60 * C30 / 3, 17.3, .05), near(40 * C30, 34.6, .05)
    said(D + '02-', '49.0 mm', '32.6 mm', '24.5 mm', '56 cm^3', '67.1 mm', '79.4 mm', '52.0 mm', '17.3 mm', '64 cm^3', '40.8 mm', '34.6 mm', '46 cm^3', '100 mm')
    assert 2 * 30 * 40 == 2400 and 2 * (10 * 15 + 20 * 35) == 1700 and 50 * 20 == 1000 and 2 * 52 * 12 == 1248 and 2 * 30 * 35 == 2100 and 2 * (100 + 600) == 1400
    said(D + '03-', '2400 mm^2', '1700 mm^2', '850 mm^2', '1000 mm^2', '1248 mm^2', '2100 mm^2', '1400 mm^2')
    near(sqrt(2000), 44.7, .05), near(60 * C30, 52, .05), near((60 * C30 / 60) ** 2 + .25, 1)
    assert [64 * (x / 60) ** 2 for x in (15, 30, 45, 60)] == [4, 16, 36, 64]
    for e, f in ((1, 25), (2 / 3, 20), (1.5, 30)):
        near(50 * e / (1 + e), f), near(f / (50 - f), e)
    near(32 * .75 ** 2, 18), near(40 * 1.5 / 2.5, 24), near(50 * C30, 43.3, .05)
    said(D + '04-', '44.7 cm', '120 cm', '52.0 mm', '4 mm', '25 mm', '20 mm', '30 mm', '15 mm', '18 mm', '24 mm', '12 mm')
    near(pi * 70, 219.9, .05), near(pi * 50, 157.1, .05), near(pi * 50 / 12, 13.1, .05), near(60 + 25 * cos(rad(30)), 81.7, .06), near(60 + 25 * cos(rad(150)), 38.3, .06)
    near(sqrt(1800), 42.4, .05), near(sqrt(3400), 58.3, .05), near(math.hypot(28, 45), 53), near(pi * 100 + 25, 339.2, .05)
    # the sector's arc really goes once round the base
    for r, L, a in ((30, 50, 216), (60, 100, 216), (30, 50, 216), (50, 80, 225), (40, 100, 144)):
        near(L * rad(a), 2 * pi * r, 1e-6)
    said(D + '05-', '200 mm', '10800 mm^2', '227.9 mm', '81.7 mm', '13.1 mm', '50 mm', '216°', '100 mm', '42.4 mm', '58.3 mm', '53', '339.2 mm', '225°', '144°', '75 mm')


# ------------------------------------------------------------------ 01 sketching
def wob(s, pts, color=INK, w=2.2, k=1.2, seed=1):
    """A hand-drawn line through the points: a little unsteady."""
    r, q = random.Random(seed), []
    for (a, b), (c, d) in zip(pts, pts[1:]):
        n = max(3, int(math.hypot(c - a, d - b) / 14))
        q += [(a + (c - a) * i / n + r.uniform(-k, k), b + (d - b) * i / n + r.uniform(-k, k)) for i in range(n)]
    q.append(pts[-1])
    d = f'M {q[0][0]:.1f} {q[0][1]:.1f} ' + ' '.join(f'Q {a:.1f} {b:.1f} {(a + c) / 2:.1f} {(b + e) / 2:.1f}' for (a, b), (c, e) in zip(q[1:], q[2:])) + f' L {q[-1][0]:.1f} {q[-1][1]:.1f}'
    s.path(d, color, w)


def ring(cx, cy, rx, ry, a0=0, a1=360, n=60):
    return [(cx + rx * cos(rad(a0 + (a1 - a0) * i / n)), cy - ry * sin(rad(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]


def curve(s, pts, color=BLUE, w=2.8, dash=None):
    s.path('M ' + ' L '.join(f'{x:.1f} {y:.1f}' for x, y in pts), color, w, dash=dash)


def boxed(s, x, y, w, h, color=CONST, wd=1.1):
    s.rect(x, y, w, h, 'none', color, wd)


def cube_lines(s, P, X, Y, Z, color=CONST, w=1.2):
    c = [(i, j, k) for i in (0, X) for j in (0, Y) for k in (0, Z)]
    for a in c:
        for b in c:
            if a < b and sum(p != q for p, q in zip(a, b)) == 1:
                s.line(*P(*a), *P(*b), color, w)


def views3(s, solid, x, y, k, first=True, gap=34, names=True, side=None):
    """Three views in line. (x, y) is the top left corner of the front view."""
    X, Y, Z = (max(c[i] for c in solid) + 1 for i in range(3))
    side = side or ('left' if first else 'right')
    flat(s, solid, 'front', x, y, k, 'front' if names else None, below=not first)if not first else flat(s, solid, 'front', x, y, k)
    if first:
        flat(s, solid, side, x + X * k + gap, y, k, f'from the {side}' if names else None)
        flat(s, solid, 'top', x, y + Z * k + gap, k, 'top' if names else None)
        if names:
            s.t(x + X * k / 2, y - 9, 'front', GREY, 13)
    else:
        flat(s, solid, side, x + X * k + gap, y, k, f'from the {side}' if names else None)
        flat(s, solid, 'top', x, y - gap - Y * k, k, 'top' if names else None, below=False)


def sketching():
    s = S(700, 230, 'Words against a sketch')
    person(s, 60, 200, 1.2), s.rect(100, 40, 190, 92, '#f1f5f9', GREY, 1.5), words(s, 195, 86, 'A gate, with a small door in it, not at the end, near the middle…', 176, 14)
    s.t(195, 160, '“Which side? How big?”', RED)
    s.t(345, 120, 'or', GREY, 16)
    x, y = 410, 40
    wob(s, [(x, y), (x + 240, y), (x + 240, y + 140), (x, y + 140), (x, y)], w=2.6), wob(s, [(x + 120, y), (x + 120, y + 140)], seed=2)
    wob(s, [(x + 140, y + 140), (x + 140, y + 34), (x + 196, y + 34), (x + 196, y + 140)], BLUE, 2.6, seed=3), s.circle(x + 187, y + 92, 3.5, INK)
    for k in (20, 45, 70, 95):
        wob(s, [(x + k, y + 4), (x + k, y + 136)], GREY, 1.4, seed=k)
    s.t(x + 120, y + 168, '“Ahhh! That one!”', GREEN)
    out(s, 'skt-gate')
    s = S(560, 170, 'Pencil grades')
    for i, (n, c, w, t) in enumerate((('2H', '#9ca3af', 1.2, 'light and thin: helping lines'), ('HB', '#4b5563', 2.6, 'in the middle: outline and writing'), ('2B', '#111827', 5.5, 'dark and thick: shading'))):
        y = 36 + 48 * i
        s.t(36, y + 6, n, size=17), wob(s, [(70, y), (270, y)], c, w, .8, i), s.text(290, y + 5, t, size=14, anchor='start')
    out(s, 'skt-pencils')
    s = S(720, 130, 'A straight line in four steps')
    for i, t in enumerate(('1. two dots', '2. light strokes', '3. correct it', '4. one dark line')):
        x = 20 + 178 * i
        for p in (x, x + 140):
            s.circle(p, 50, 4.5, RED)
        if i == 1:
            for k in range(4):
                s.line(x + 36 * k, 50 + (-2, 2, -1, 1)[k], x + 36 * k + 32, 50 + (1, -1, 2, 0)[k], '#9ca3af', 1.4)
        if i == 2:
            s.line(x, 50, x + 140, 50, '#6b7280', 1.6), s.line(x + 40, 47, x + 90, 52, '#9ca3af', 1.2)
        if i == 3:
            s.line(x, 50, x + 140, 50, INK, 3.2)
        s.t(x + 70, 100, t)
    out(s, 'skt-line')
    s = S(560, 250, 'Measuring with a pencil')
    person(s, 70, 230, 1.35), s.line(92, 150, 190, 118, '#6b3e1f', 8), s.line(190, 92, 190, 146, ORANGE, 6), s.t(196, 176, 'pencil', ORANGE)
    s.rect(380, 30, 90, 180, WOOD, INK, 2.5), s.circle(456, 122, 4, INK)
    s.dim(380, 226, 470, 226, '1 width', 12), s.line(380, 120, 470, 120, RED, 2, '6 4'), s.dim(492, 30, 492, 120, '1', -12), s.dim(492, 120, 492, 210, '2', -12)
    s.line(190, 100, 380, 60, CONST, 1, '4 4'), s.line(190, 138, 380, 200, CONST, 1, '4 4')
    out(s, 'skt-thumb')
    s = S(420, 270, 'A door at 1 to 20')
    s.rect(120, 25, 88, 220, WOOD, INK, 2.5), s.circle(196, 140, 4, INK), s.dim(100, 25, 100, 245, '100 mm', 12), s.dim(120, 258, 208, 258, '', 0), s.t(250, 262, '40 mm'), s.t(310, 110, 'real door:', GREY), s.t(310, 132, '2000 by 800 mm', GREY)
    out(s, 'skt-ex1')
    s = S(720, 200, 'A circle from a box')
    for i, t in enumerate(('1. square', '2. centre lines', '3. diagonals, 7 tenths', '4. the circle')):
        x, y, r = 95 + 178 * i, 88, 66
        boxed(s, x - r, y - r, 2 * r, 2 * r)
        if i > 0:
            s.line(x - r, y, x + r, y, CONST, 1.1), s.line(x, y - r, x, y + r, CONST, 1.1)
        if i > 1:
            s.line(x - r, y - r, x + r, y + r, CONST, 1.1), s.line(x - r, y + r, x + r, y - r, CONST, 1.1)
        if i == 3:
            wob(s, ring(x, y, r, r), BLUE, 2.8, .7)
        if i:
            for a in range(0, 360, 90 if i == 1 else 45):
                s.circle(*at(x, y, a, r), 4, RED)
        s.t(x, 184, t)
    out(s, 'skt-circle')
    s = S(420, 280, 'The mark on the diagonal')
    x, y, k = 150, 140, 3.6
    boxed(s, x - 30 * k, y - 30 * k, 60 * k, 60 * k), s.line(x, y, x + 30 * k, y - 30 * k, CONST, 1.5), curve(s, ring(x, y, 30 * k, 30 * k), BLUE, 2.2)
    s.circle(x, y, 4, INK)
    m = at(x, y, 45, 29.7 * k)
    s.circle(*m, 5, RED), s.t(300, 100, '29.7 mm', RED, anchor='start'), s.t(270, 34, '42.4 mm', INK, anchor='start')
    s.line(238, 66, 296, 95, RED, 1), s.dim(x - 30 * k, y + 30 * k + 14, x + 30 * k, y + 30 * k + 14, '60 mm', 12)
    out(s, 'skt-ex2')
    s = S(640, 200, 'A circle seen from lower and lower')
    for i, (q, t) in enumerate(((1, 'from above'), (.5, 'from an angle'), (.18, 'from the side, almost'))):
        x = 110 + 210 * i
        boxed(s, x - 70, 90 - 70 * q, 140, 140 * q), curve(s, ring(x, 90, 70, 70 * q)), s.t(x, 188, t)
    out(s, 'skt-ellipse')
    s = S(700, 250, 'Flat views and one pictorial sketch')
    views3(s, STEP, 40, 40, 20, True), isometric(s, STEP, 430, 150, 26), s.t(140, 272, 'orthographic: flat', BLUE), s.t(560, 272, 'pictorial: looks solid', BLUE)
    out(s, 'skt-two')
    s = S(520, 230, 'A cabinet drawing')
    d = (40, -40)
    s.poly([(80, 80), (260, 80), (260 + d[0], 80 + d[1]), (80 + d[0], 80 + d[1])], TOP), s.poly([(260, 80), (300, 40), (300, 160), (260, 200)], RIGHT), s.rect(80, 80, 180, 120, LEFT, INK, 2)
    s.ball(170, 140, 36, fill='#ffffff'), s.arc(260, 80, 30, 0, 45, INK), s.line(260, 80, 306, 80, GREY, 1, '4 3'), s.t(318, 72, '45°'), s.t(400, 130, 'the front: true shape'), s.t(400, 154, 'the circle stays a circle', GREY, 13), s.t(200, 28, 'depth: half', RED)
    out(s, 'skt-oblique')
    s = S(420, 230, 'A radio in oblique')
    k = 2.4
    x, y, a, b, c = 50, 70, 100 * k, 60 * k, 20 * k * sin(rad(45))
    s.poly([(x, y), (x + a, y), (x + a + c, y - c), (x + c, y - c)], TOP), s.poly([(x + a, y), (x + a + c, y - c), (x + a + c, y - c + b), (x + a, y + b)], RIGHT), s.rect(x, y, a, b, LEFT, INK, 2)
    s.ball(x + 65, y + 72, 40, fill='#475569'), s.ball(x + 190, y + 100, 13, fill=WOOD), s.rect(x + 130, y + 22, 90, 34, '#ffffff', INK, 1.5)
    s.t(170, 236, '100 mm'), s.t(26, 146, '60', anchor='middle'), s.t(362, 58, '20 mm', RED)
    out(s, 'skt-ex3')
    s = S(720, 240, 'Box first, then cut')
    for i, t in enumerate(('1. light box at 30°', '2. mark the step', '3. cut and darken')):
        ox, k = 20 + 240 * i, 21
        P = iso(ox, 140, k)
        if i == 2:
            isometric(s, STEP, ox, 140, k, 2.4)
        cube_lines(s, P, 6, 4, 4)
        if i == 1:
            curve(s, [P(2, 0, 4), P(2, 0, 2), P(6, 0, 2), P(6, 4, 2)], RED, 2.2), curve(s, [P(2, 0, 4), P(2, 4, 4)], RED, 2.2)
        s.t(ox + 105, 230, t)
    out(s, 'skt-iso')
    s = S(420, 290, 'The step in its box')
    P = isometric(s, STEP, 60, 170, 30, 2.4)
    cube_lines(s, P, 6, 4, 4), s.t(P(3, 0, 0)[0] - 16, P(3, 0, 0)[1] + 22, '6'), s.t(P(6, 2, 0)[0] + 14, P(6, 2, 0)[1] + 18, '4'), s.t(P(0, 0, 2)[0] - 14, P(0, 0, 2)[1], '4'), s.t(P(1, 0, 4)[0] - 8, P(1, 0, 4)[1] + 18, '2', '#1e3a8a'), s.t(P(6, 0, 1)[0] - 12, P(6, 0, 1)[1], '2', '#1e3a8a')
    out(s, 'skt-ex4')
    s = S(640, 230, 'Two kinds of guide paper')
    for k in range(12):
        s.line(20 + 20 * k, 20, 20 + 20 * k, 180, '#cbd5e1', 1)
        if k < 9:
            s.line(20, 20 + 20 * k, 240, 20 + 20 * k, '#cbd5e1', 1)
    flat(s, STEP, 'front', 60, 60, 20), s.t(130, 214, 'squared paper')
    P = iso(330, 122, 20)
    for a in range(-6, 16):
        for b in range(-8, 14):
            q = P(a, b, 0)
            if 300 < q[0] < 620 and 14 < q[1] < 192:
                s.circle(*q, 1.6, GREY)
    isometric(s, STEP, *P(1, 1, 0), 20), s.t(460, 214, 'isometric dots')
    out(s, 'skt-grids')
    s = S(640, 200, 'Kinds of line')
    for i, (n, c, w, d) in enumerate((('outline', INK, 3.2, None), ('hidden', INK, 1.8, '8 5'), ('centre', RED, 1.6, '18 5 4 5'), ('construction', CONST, 1, None))):
        s.line(30, 34 + 40 * i, 160, 34 + 40 * i, c, w, d), s.text(176, 39 + 40 * i, n, size=14.5, anchor='start', weight='700')
    s.line(330, 40, 600, 40, CONST, 1), s.line(330, 140, 600, 140, CONST, 1), s.rect(360, 40, 200, 100, 'none', INK, 3.2)
    for x in (430, 490):
        s.line(x, 40, x, 140, INK, 1.8, '8 5')
    s.line(460, 22, 460, 160, RED, 1.6, '18 5 4 5'), s.t(460, 186, 'a block with a hole down its middle', GREY, 13)
    out(s, 'skt-lines')
    s = S(400, 230, 'A small step block')
    B = bar(0, 4, 0, 3, 0, 2) | bar(0, 2, 0, 3, 2, 3)
    P = isometric(s, B, 90, 135, 32, 2.4)
    cube_lines(s, P, 4, 3, 3)
    out(s, 'skt-q-step')


# ------------------------------------------------------------------ 16 orthographic
def eye(s, x, y, right=True):
    d = 1 if right else -1
    s.path(f'M {x - 15 * d} {y} Q {x} {y - 14} {x + 15 * d} {y} Q {x} {y + 14} {x - 15 * d} {y} Z', INK, 2, '#ffffff'), s.circle(x + 4 * d, y, 5, INK)


def ortho():
    s = S(620, 250, 'Parallel lines onto a sheet of glass')
    k = 24
    isometric(s, STEP, 340, 160, k)
    P = iso(340, 160, k)
    G = lambda x, z: (P(x, -7, z)[0], P(x, -7, z)[1])  # noqa: E731
    s.poly([G(-1, -1), G(7, -1), G(7, 5), G(-1, 5)], '#e0f2fe', BLUE, 1.5, .55)
    F = [(0, 0), (6, 0), (6, 2), (2, 2), (2, 4), (0, 4)]
    for x, z in F:
        s.line(*G(x, z), *P(x, 0, z), ORANGE, 1.2, '5 4')
    s.poly([G(*p) for p in F], '#ffffff', INK, 2.6), s.t(200, 330, 'the front view', INK), s.t(530, 250, 'the object', INK), s.t(330, 24, 'parallel lines', ORANGE)
    out(s, 'ort-glass')
    s = S(720, 260, 'Three directions and three views')
    P = isometric(s, STEP, 60, 160, 24)
    s.arr(20, 222, 30, 46, None, RED), s.t(34, 246, 'front', RED), s.arr(270, 246, 150, 46, None, GREEN), s.t(292, 238, 'side', GREEN), s.arr(P(1, 2, 4)[0], 0, 270, 40, None, BLUE), s.t(P(1, 2, 4)[0] + 24, 12, 'top', BLUE)
    for w, x, c, a, b in (('front', 340, RED, 'width', 'height'), ('top', 490, BLUE, 'width', 'depth'), ('right', 640, GREEN, 'depth', 'height')):
        q = 18 if w != 'right' else 15
        n = flat(s, STEP, w, x - 10, 70, q)
        s.t(x - 10 + n[0] / 2, 54, {'right': 'side'}.get(w, w), c), s.t(x - 10 + n[0] / 2, 74 + n[1] + 18, a, GREY, 13), s.add(f'<text x="{x - 18}" y="{70 + n[1] / 2}" font-size="13" fill="{GREY}" text-anchor="middle" font-weight="700" font-family="system-ui, sans-serif" transform="rotate(-90 {x - 18} {70 + n[1] / 2})">{b}</text>')
    out(s, 'ort-three')
    s = S(720, 290, 'The glass box opened')
    P = iso(50, 190, 19)
    isometric(s, STEP, *P(1, 1, 1), 19), cube_lines(s, P, 8, 6, 6, BLUE, 1.6), s.t(150, 280, 'the glass box'), s.arr(300, 150, 0, 50)
    x, y, k = 400, 146, 17
    for bx, by, w, h in ((x - k, y - k, 8 * k, 6 * k), (x - k, y - 7 * k, 8 * k, 6 * k), (x + 7 * k, y - k, 6 * k, 6 * k)):
        s.rect(bx, by, w, h, '#e0f2fe', BLUE, 1.6, .5)
    flat(s, STEP, 'front', x, y, k), flat(s, STEP, 'top', x, y - 6 * k, k), flat(s, STEP, 'right', x + 8 * k, y, k), s.t(x + 50, 280, 'opened flat (third angle)')
    out(s, 'ort-box')
    s = S(640, 220, 'Where the plane stands')
    for i, (n, o, p) in enumerate((('First angle', 250, 420), ('Third angle', 420, 250))):
        y = 60 + 104 * i
        s.t(70, y + 5, n, BLUE, 15), eye(s, 165, y), s.line(185, y, 470, y, ORANGE, 1.4, '5 4'), s.block(o, y, 60, 44), s.rect(p - 5, y - 40, 10, 80, '#bae6fd', BLUE, 1.6), s.t(o, y + 50, 'object', GREY, 13), s.t(p + 12, y - 28, 'plane', BLUE, 13, 'start')
        s.t(560, y + 5, 'eye, object, plane' if i == 0 else 'eye, plane, object', GREY, 13)
    out(s, 'ort-between')
    s = S(420, 270, 'The four angles')
    s.line(60, 135, 360, 135, BLUE, 4), s.line(210, 20, 210, 250, BLUE, 4)
    for t, x, y in (('1st', 130, 80), ('2nd', 290, 80), ('3rd', 290, 195), ('4th', 130, 195)):
        s.t(x, y - 26, t, INK if t[0] in '13' else CONST, 18)
    s.block(130, 100, 50, 30), s.block(290, 215, 50, 30), eye(s, 24, 100), s.t(330, 126, 'level plane', BLUE, 12.5), s.t(258, 34, 'upright plane', BLUE, 12.5)
    out(s, 'ort-quad')
    for n, f in (('ort-first', True), ('ort-third', False)):
        s = S(560, 290, 'First angle' if f else 'Third angle')
        views3(s, STEP, 190, 40 if f else 160, 22, f, 40)
        s.arr(110, 84 if f else 204, 0, 50, None, RED) if f else s.arr(510, 204, 180, 46, None, RED)
        s.t(80, 72 if f else 192, 'look from', RED, 13) if f else s.t(500, 180, 'look from', RED, 13)
        s.t(80, 110, 'the left', RED, 13) if f else s.t(500, 232, 'the right', RED, 13)
        symbol(s, 60, 245 if f else 50, 44, 1 if f else 3)
        out(s, n)
    s = S(600, 200, 'The two symbols')
    symbol(s, 60, 80, 90, 1), symbol(s, 360, 80, 90, 3), s.t(140, 170, 'First angle', BLUE, 16), s.t(455, 170, 'Third angle', BLUE, 16)
    out(s, 'ort-symbol')
    s = S(620, 190, 'A full line and a dashed line')
    isometric(s, STEP, 30, 105, 19), flat(s, STEP, 'right', 300, 40, 25, 'from the right: seen'), flat(s, STEP, 'left', 470, 40, 25, 'from the left: hidden')
    out(s, 'ort-hidden')
    s = S(560, 290, 'Example 1 in first angle')
    x, y, k = 90, 40, 24
    views3(s, STEP, x, y, k, True, 44), s.dim(x - 16, y, x - 16, y + 4 * k, '40', 12), s.dim(x + 6 * k + 14, y + 2 * k, x + 6 * k + 14, y + 4 * k, '20', -10), s.dim(x, y + 4 * k + 14, x + 6 * k, y + 4 * k + 14, '60', 11), s.dim(x - 16, y + 4 * k + 44, x - 16, y + 8 * k + 44, '40', 12), s.dim(x, y + 8 * k + 62, x + 2 * k, y + 8 * k + 62, '', 0), s.t(x + 24, y + 8 * k + 58 - 2, '') , symbol(s, 400, 230, 50, 1)
    s.dim(x + 6 * k + 44, y + 4 * k + 34, x + 10 * k + 44, y + 4 * k + 34, '40', 12)
    out(s, 'ort-ex1')
    s = S(560, 290, 'Example 2 in third angle')
    y = 168
    views3(s, STEP, x, y, k, False, 38), s.dim(x - 16, y, x - 16, y + 4 * k, '40', 12), s.dim(x - 16, y - 38 - 4 * k, x - 16, y - 38, '40', 12), s.dim(x + 6 * k + 12, y + 2 * k, x + 6 * k + 12, y + 4 * k, '20', -8), symbol(s, 400, 70, 50, 3), s.t(x + 6 * k - 30, y + 12, '60 wide', GREY, 12.5)
    out(s, 'ort-ex2')
    s = S(640, 290, 'A channel')
    isometric(s, CHAN, 30, 160, 26), views3(s, CHAN, 350, 180, 22, False, 40), s.dim(330, 180, 330, 246, '30', 12), s.t(350 + 22, 232, ''), s.t(416, 240, '10 high', GREY, 12.5)
    out(s, 'ort-ex3')
    s = S(520, 300, 'A plate with a round hole')
    x, k = 90, 4
    s.rect(x, 24, 320, 120, 'none', INK, 2.6)
    s.add(f'<circle cx="{x + 160}" cy="84" r="40" fill="none" stroke="{INK}" stroke-width="2.6"/>'), s.line(x + 100, 84, x + 220, 84, RED, 1.4, '14 4 3 4'), s.line(x + 160, 14, x + 160, 290, RED, 1.4, '14 4 3 4')
    s.rect(x, 176, 320, 72, 'none', INK, 2.6)
    for q in (30, 50):
        s.line(x + q * k, 176, x + q * k, 248, INK, 1.8, '7 5'), s.line(x + q * k, 84, x + q * k, 176, CONST, 1)
    s.dim(x, 264, x + 120, 264, '30', 11), s.dim(x, 286, x + 200, 286, '', 0), s.t(x + 222, 290, '50'), s.t(460, 90, 'top', GREY), s.t(460, 216, 'front', GREY)
    out(s, 'ort-ex4')
    s = S(560, 330, 'Lines that carry the sizes')
    x, y, k, g = 90, 190, 24, 40
    views3(s, STEP, x, y, k, False, g, False)
    for u in (0, 2, 6):
        s.line(x + u * k, y - g - 4 * k, x + u * k, y + 4 * k + 14, CONST, 1)
    for v in (0, 2, 4):
        s.line(x - 14, y + v * k, x + 10 * k + g, y + v * k, CONST, 1)
    cx, cy = x + 6 * k + g, y - g
    s.line(cx - 10, cy + 10, cx + 4 * k + 14, cy - 4 * k - 14, RED, 2), s.t(cx + 4 * k + 34, cy - 4 * k - 4, '45°', RED)
    for v in (0, 4):
        s.line(x + 6 * k, cy - v * k, cx + v * k, cy - v * k, ORANGE, 1.6), s.line(cx + v * k, cy - v * k, cx + v * k, y, ORANGE, 1.6)
    out(s, 'ort-mitre')
    s = S(460, 270, 'Three views to read')
    views3(s, MIX, 70, 150, 26, False, 42)
    out(s, 'ort-ex5')
    s = S(380, 240, 'The block found')
    isometric(s, MIX, 70, 130, 32, 2.4)
    out(s, 'ort-ex5b')
    s = S(600, 420, 'Three views on an A4 sheet')
    k = 1.85
    s.rect(15, 15, 297 * k, 210 * k * .98, '#ffffff', INK, 2), s.rect(15 + 10 * k, 15 + 8 * k, 277 * k, 190 * k, 'none', BLUE, 1.6)
    x, y = 15 + 30 * k, 15 + 28 * k
    s.rect(x, y, 100 * k, 60 * k, TOP, INK, 2), s.rect(x, y + 80 * k, 100 * k, 50 * k, LEFT, INK, 2), s.rect(x + 120 * k, y + 80 * k, 60 * k, 50 * k, RIGHT, INK, 2)
    for t, a, b in (('top: 100 × 60', 50, 32), ('front: 100 × 50', 50, 107), ('side: 60 × 50', 150, 107)):
        s.t(x + a * k, y + b * k, t)
    s.t(x + 170 * k, y + 20 * k, 'scale 1:2', RED, 17)
    out(s, 'ort-ex6')
    s = S(340, 230, 'A block to draw')
    isometric(s, Q1, 60, 135, 30, 2.4)
    out(s, 'ort-q1')
    s = S(460, 280, 'Its views in third angle')
    views3(s, Q1, 70, 150, 26, False, 42), symbol(s, 330, 60, 44, 3)
    out(s, 'ort-q1a')
    s = S(460, 280, 'A slotted block in first angle')
    views3(s, Q2, 70, 40, 28, True, 42), symbol(s, 330, 210, 44, 1)
    out(s, 'ort-q2a')


# ------------------------------------------------------------------ 02 isometric
def iso_poly(s, P, pts, fill, w=2):
    s.poly([P(*p) for p in pts], fill, INK, w)


def four_centre(s, P, k, d, color=BLUE, w=3, show=0):
    """The four-centre ellipse on the top face of a d by d square at z = 0. show: how much of the building to draw."""
    A, B, C, E = P(0, 0, 0), P(d, 0, 0), P(d, d, 0), P(0, d, 0)     # left, bottom, right, top
    mid = lambda p, q: ((p[0] + q[0]) / 2, (p[1] + q[1]) / 2)  # noqa: E731
    AB, BC, CE, EA = mid(A, B), mid(B, C), mid(C, E), mid(E, A)
    s.poly([A, B, C, E], 'none', CONST, 1.6)
    X = lambda p, q, t: (p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t)  # noqa: E731
    c3, c4 = X(E, AB, 2 / 3), X(E, BC, 2 / 3)
    if show >= 1:
        for p, q in ((E, AB), (E, BC), (B, CE), (B, EA)):
            s.line(*p, *q, ORANGE, 1.3)
        for t, p, dx, dy in (('1', E, 0, -10), ('2', B, 0, 20), ('3', c3, -14, 5), ('4', c4, 14, 5)):
            s.circle(*p, 4, RED), s.t(p[0] + dx, p[1] + dy, t, RED)
    R, r = d * k * C30, d * k * C30 / 3
    near(math.dist(E, AB), R, 1e-6), near(math.dist(c3, AB), r, 1e-6), near(math.dist(c3, EA), r, 1e-6)
    arc = lambda c, q, rr, a, b: curve(s, [at(*c, a + (b - a) * i / 40, rr) for i in range(41)], color, w)  # noqa: E731
    if show >= 2 or not show:
        arc(E, 0, R, -120, -60), arc(B, 0, R, 60, 120)
    if show >= 3 or not show:
        arc(c3, 0, r, 120, 240), arc(c4, 0, r, -60, 60)
    return E, AB, c3, EA


def isometrics():
    s = S(420, 260, 'A cube with a corner facing you')
    isometric(s, bar(0, 1, 0, 1, 0, 1), 110, 170, 110, 2.6)
    P = iso(110, 170, 110)
    c = P(1, 0, 1)
    for a, b, l in ((30, 150, '120°'), (150, 270, '120°'), (270, 390, '120°')):
        s.arc(*c, 26, a, b, RED), s.t(*[v + w for v, w in zip(at(*c, (a + b) / 2, 48), (0, 5))], l, RED, 13)
    b = P(1, 0, 0)
    s.line(b[0] - 110, b[1], b[0] + 110, b[1], GREY, 1.4, '6 4'), s.arc(*b, 60, 0, 30, INK), s.arc(*b, 60, 150, 180, INK), s.t(b[0] + 84, b[1] - 12, '30°'), s.t(b[0] - 84, b[1] - 12, '30°')
    out(s, 'iso-cube')
    s = S(460, 280, 'Which lines are true')
    k = 3
    P = isometric(s, bar(0, 1, 0, 1, 0, 1), 90, 190, 40 * k)
    s.line(*P(0, 0, 1), *P(1, 1, 1), RED, 2.4, '7 4'), s.line(*P(1, 0, 1), *P(0, 1, 1), ORANGE, 2.4, '7 4'), s.t(330, 54, '69.3 mm', RED, anchor='start'), s.line(326, 50, 262, 66, RED, 1), s.t(64, 40, '40 mm', ORANGE), s.line(90, 40, 194, 48, ORANGE, 1)
    s.t(P(.5, 0, 0)[0] - 26, P(.5, 0, 0)[1] + 16, '40 mm'), s.t(P(1, .5, 0)[0] + 26, P(1, .5, 0)[1] + 16, '40 mm'), s.t(P(0, 0, .5)[0] - 32, P(0, 0, .5)[1], '40 mm')
    out(s, 'iso-lines')
    s = S(560, 170, 'The isometric scale')
    s.rect(40, 30, 400, 34, WOOD, INK, 2), s.t(240, 53, '100 mm, flat on the paper'), s.rect(40, 96, 326.4, 34, '#fed7aa', INK, 2), s.t(203, 119, '81.6 mm, leaning away'), s.line(366.4, 90, 366.4, 150, RED, 1.6, '5 4'), s.t(480, 118, '× 0.816', RED, 16)
    out(s, 'iso-scale')
    s = S(620, 250, 'Drawing and projection of one box')
    for ox, q, t, L in ((50, 2, 'drawing: true lengths', ('60', '40', '30')), (380, 2 * .816, 'projection: × 0.816', ('49.0', '32.6', '24.5'))):
        P = iso(ox, 120, q)
        iso_poly(s, P, ((0, 0, 0), (60, 0, 0), (60, 0, 30), (0, 0, 30)), LEFT), iso_poly(s, P, ((60, 0, 0), (60, 40, 0), (60, 40, 30), (60, 0, 30)), RIGHT), iso_poly(s, P, ((0, 0, 30), (60, 0, 30), (60, 40, 30), (0, 40, 30)), TOP)
        s.t(P(30, 0, 0)[0] - 16, P(30, 0, 0)[1] + 18, L[0]), s.t(P(60, 20, 0)[0] + 18, P(60, 20, 0)[1] + 16, L[1]), s.t(ox - 20, 95, L[2]), s.t(ox + 90, 238, t, BLUE)
    out(s, 'iso-ex1')
    s = S(740, 210, 'Drawing a box in five steps')
    for i, t in enumerate(('1. level line', '2. three axes', '3. sizes', '4. close the box', '5. darken')):
        cx, cy, k = 74 + 148 * i, 156, 17
        P = iso(cx - 4 * C30 * k + 0, cy - 2 * k, k)
        P0 = lambda a, b, c, P=P: P(a, b, c)  # noqa: E731
        q = P(4, 0, 0)
        s.line(cx - 62, q[1], cx + 62, q[1], GREY, 1.2, '5 4')
        if 0 < i < 4:
            for a in (30, 90, 150):
                s.line(*q, *at(*q, a, 70), CONST, 1.3)
        if i == 2:
            for p in ((0, 0, 0), (4, 3, 0), (4, 0, 3)):
                s.circle(*P(*p), 4.5, RED)
        if i == 3:
            for a, b in (((0, 0, 0), (4, 0, 0)), ((4, 0, 0), (4, 3, 0)), ((4, 0, 0), (4, 0, 3)), ((0, 0, 0), (0, 0, 3)), ((0, 0, 3), (4, 0, 3)), ((4, 3, 0), (4, 3, 3)), ((4, 0, 3), (4, 3, 3)), ((0, 0, 3), (0, 3, 3)), ((0, 3, 3), (4, 3, 3))):
                s.line(*P(*a), *P(*b), BLUE, 1.6)
        if i == 4:
            isometric(s, bar(0, 4, 0, 3, 0, 3), *P(0, 0, 0), k, 2.6)
        s.circle(*q, 4, INK), s.t(cx, 200, t, size=13)
    out(s, 'iso-steps')
    s = S(460, 330, 'An L bracket in its box')
    P = isometric(s, BRACKET, 80, 210, 32, 2.4)
    cube_lines(s, P, 6, 4, 5), s.t(P(3, 0, 0)[0] - 18, P(3, 0, 0)[1] + 20, '60'), s.t(P(6, 2, 0)[0] + 20, P(6, 2, 0)[1] + 18, '40'), s.t(P(0, 0, 2.5)[0] - 20, P(0, 0, 2.5)[1], '50'), s.t(P(1, 0, 5)[0] - 4, P(1, 0, 5)[1] + 22, '20', '#1e3a8a'), s.t(P(5.4, 0, .5)[0], P(5.4, 0, .5)[1] + 3, '10', '#1e3a8a', 12)
    out(s, 'iso-ex2')

    def wedge(s, ox, oy, k, w=2.4):
        P = iso(ox, oy, k)
        iso_poly(s, P, ((0, 0, 3), (6, 0, 0), (6, 4, 0), (0, 4, 3)), TOP, w), iso_poly(s, P, ((0, 0, 0), (6, 0, 0), (0, 0, 3)), LEFT, w)
        return P
    s = S(660, 250, 'A slope from its two ends')
    for i, t in enumerate(('1. mark both ends on the box', '2. join them')):
        ox = 60 + 320 * i
        if i:
            wedge(s, ox, 120, 26)
        P = iso(ox, 120, 26)
        cube_lines(s, P, 6, 4, 3)
        for p in ((0, 0, 3), (6, 0, 0)):
            s.circle(*P(*p), 6, RED)
        s.t(ox + 120, 240, t)
    out(s, 'iso-slope')
    s = S(480, 270, 'The wedge')
    P = wedge(s, 90, 130, 32)
    s.t(P(3, 0, 0)[0] - 20, P(3, 0, 0)[1] + 20, '60'), s.t(P(6, 2, 0)[0] + 20, P(6, 2, 0)[1] + 18, '40'), s.t(66, 90, '30'), s.t(400, 60, 'real slope: 67.1 mm', GREEN), s.t(400, 84, 'drawn: 79.4 mm', RED), s.line(*P(0, 0, 3), *P(6, 0, 0), RED, 3)
    out(s, 'iso-ex3')
    s = S(740, 210, 'The four-centre method')
    for i, t in enumerate(('1. rhombus', '2. lines from the wide corners', '3. two big arcs', '4. two small arcs')):
        four_centre(s, iso(12 + 184 * i, 100, 15.5), 15.5, 6, show=i or .5), s.t(94 + 184 * i, 196, t, size=12)
    out(s, 'iso-circle')
    s = S(520, 330, 'The two radii')
    P = iso(60, 160, 38)
    E, AB, c3, EA = four_centre(s, P, 38, 6, show=3)
    s.line(*E, *AB, GREEN, 3), s.line(*c3, *EA, RED, 3), s.t((E[0] + AB[0]) / 2 + 54, (E[1] + AB[1]) / 2 + 46, 'R = 52.0 mm', GREEN, 15), s.t(80, 60, 'r = 17.3 mm', RED, 15), s.t(440, 250, 'D = 60 mm', INK, 15)
    out(s, 'iso-ex4')
    s = S(520, 310, 'Views of a block with a step and a slot')
    views3(s, SLOT, 80, 176, 26, False, 44)
    out(s, 'iso-ex5')
    s = S(440, 300, 'The block in isometric')
    isometric(s, SLOT, 80, 180, 32, 2.4)
    out(s, 'iso-ex5b')
    s = S(380, 270, 'A block with a step')
    isometric(s, bar(0, 5, 0, 3, 0, 2) | bar(0, 2, 0, 3, 2, 4), 70, 170, 32, 2.4)
    out(s, 'iso-q1')


# ------------------------------------------------------------------ 03 sections
def cl(s, x1, y1, x2, y2, w=1.4):
    s.line(x1, y1, x2, y2, RED, w, '14 4 3 4')


def cutline(s, pts, letter='A', up=True):
    """A cutting plane with thick ends, arrows and letters. The arrows point up the page (away from the reader) or down."""
    for p, q in zip(pts, pts[1:]):
        s.line(*p, *q, INK, 1.6, '14 4 3 4')
    for (x, y), d in ((pts[0], 1), (pts[-1], -1)):
        s.line(x, y, x + 16 * d, y, INK, 4), arrow(s, x, y, x, y + (-26 if up else 26), INK, 2.4), s.t(x - 14 * d, y + (-20 if up else 26), letter, size=17)


def bush(s, x, y, k, R, H, h, cb, cr, left='cut', right='cut'):
    """A round bush, its middle at x and its top at y. R, h and cr are radii: outside, hole and counterbore; cb is how deep it goes."""
    for d, how in ((-1, left), (1, right)):
        if how == 'cut':
            hatch(s, [(x + d * cr * k, y), (x + d * R * k, y), (x + d * R * k, y + H * k), (x + d * h * k, y + H * k), (x + d * h * k, y + cb * k), (x + d * cr * k, y + cb * k)], up=True)
            s.line(x, y + cb * k, x + d * h * k, y + cb * k, INK, 2.2), s.line(x, y, x + d * cr * k, y, INK, 2.4), s.line(x, y + H * k, x + d * h * k, y + H * k, INK, 2.4)
        else:
            s.poly([(x, y), (x + d * R * k, y), (x + d * R * k, y + H * k), (x, y + H * k)], SKY, INK, 2.4) if how == 'plain' else s.poly([(x, y), (x + d * R * k, y), (x + d * R * k, y + H * k), (x, y + H * k)], '#ffffff', INK, 2.4)
            s.line(x, y + 2, x, y + H * k - 2, '#ffffff' if how != 'plain' else SKY, 4)
            if how == 'dashed':
                for a, b, c, e in ((cr, 0, cr, cb), (h, cb, h, H), (0, cb, cr, cb)):
                    s.line(x + d * a * k, y + b * k, x + d * c * k, y + e * k, INK, 1.7, '7 5')
    cl(s, x, y - 14, x, y + H * k + 14)


def sections():
    B = dict(R=30, H=50, h=10, cb=15, cr=20)
    s = S(600, 250, 'Outside and cut open')
    bush(s, 150, 30, 3.6, **B, left='dashed', right='dashed'), bush(s, 440, 30, 3.6, **B), s.t(150, 240, 'from outside: dashed lines'), s.t(440, 240, 'in section: clear')
    out(s, 'sec-why')

    def plan(s, x, y, w, h, r):
        s.rect(x, y, w, h, SKY, INK, 2.4), s.ball(x + w / 2, y + h / 2, r, fill='#ffffff'), cl(s, x + w / 2, y - 8, x + w / 2, y + h + 8)
    s = S(640, 220, 'A cutting plane')
    plan(s, 70, 50, 180, 110, 30), cutline(s, [(40, 105), (280, 105)])
    for q in ((390, 450), (510, 570)):
        hatch(s, [(q[0], 60), (q[1], 60), (q[1], 150), (q[0], 150)])
    s.line(450, 60, 510, 60, INK, 2.4), s.line(450, 150, 510, 150, INK, 2.4), cl(s, 480, 46, 480, 164), s.t(480, 196, 'SECTION A–A', size=16), s.t(160, 196, 'top view', GREY)
    out(s, 'sec-mark')
    s = S(560, 230, 'What is hatched')
    hatch(s, [(60, 40), (170, 40), (170, 170), (60, 170)]), hatch(s, [(240, 40), (350, 40), (350, 170), (240, 170)]), s.line(170, 40, 240, 40, INK, 2.4), s.line(170, 170, 240, 170, INK, 2.4), cl(s, 205, 24, 205, 186)
    s.t(460, 80, 'cut material: hatched', GREY, 13.5), s.line(380, 76, 330, 90, GREY, 1.2), s.t(460, 130, 'hole: white', GREY, 13.5), s.line(420, 126, 214, 120, GREY, 1.2), s.t(205, 212, 'edges behind the cut: full lines', GREY, 13.5), s.line(205, 198, 205, 174, GREY, 1.2)
    out(s, 'sec-hatch')
    s = S(560, 360, 'Example 1')
    k = 4
    plan(s, 90, 30, 80 * k, 130, 10 * k), cutline(s, [(60, 95), (440, 95)])
    x, y = 90, 200
    for a, b in ((0, 30), (50, 80)):
        hatch(s, [(x + a * k, y), (x + b * k, y), (x + b * k, y + 110), (x + a * k, y + 110)]), s.dim(x + a * k, y + 124, x + b * k, y + 124, '30', 11)
    s.line(x + 120, y, x + 200, y, INK, 2.4), s.line(x + 120, y + 110, x + 200, y + 110, INK, 2.4), cl(s, x + 160, y - 10, x + 160, y + 120), s.dim(x - 14, y, x - 14, y + 110, '40', 12), s.t(490, 260, 'A–A', size=16), s.t(250, 330 + 16, '20', GREY)
    out(s, 'sec-ex1')
    s = S(440, 290, 'A stepped bush')
    bush(s, 220, 40, 4, **B), s.dim(100, 262, 340, 262, '60', 12), s.dim(356, 40, 356, 100, '15', -10), s.dim(356, 100, 356, 240, '35', -10), s.dim(180, 222, 260, 222, '', 0), s.t(242, 214, '20'), s.t(242, 70, '40')
    out(s, 'sec-ex2')
    s = S(420, 280, 'A half section')
    bush(s, 210, 30, 4, **B, left='plain'), s.t(130, 262, 'outside'), s.t(290, 262, 'inside')
    out(s, 'sec-half')
    s = S(420, 280, 'The area of a half section')
    x, y, k = 120, 30, 4
    hatch(s, [(x + 80, y), (x + 120, y), (x + 120, y + 200), (x + 40, y + 200), (x + 40, y + 60), (x + 80, y + 60)]), s.line(x + 80, y + 60, x + 120, y + 60, RED, 2), cl(s, x, y - 14, x, y + 214)
    s.t(310, 64, '10 × 15 = 150'), s.t(310, 160, '20 × 35 = 700'), s.t(210, 264, 'total: 850 mm²', BLUE, 16)
    out(s, 'sec-ex3')

    def plate(s, x, y, k, h1=60):
        s.rect(x, y, 100 * k, 130, SKY, INK, 2.4), s.ball(x + 25 * k, y + 92, 10 * k, fill='#ffffff'), s.ball(x + 70 * k, y + 44, 15 * k, fill='#ffffff')
        cutline(s, [(x - 30, y + 92), (x + 46 * k, y + 92), (x + 46 * k, y + 44), (x + 100 * k + 30, y + 44)], 'B')

    def cutplate(s, x, y, k, t=20):
        for a, b in ((0, 15), (35, 55), (85, 100)):
            hatch(s, [(x + a * k, y), (x + b * k, y), (x + b * k, y + t * k), (x + a * k, y + t * k)])
        for a, b in ((15, 35), (55, 85)):
            s.line(x + a * k, y, x + b * k, y, INK, 2.4), s.line(x + a * k, y + t * k, x + b * k, y + t * k, INK, 2.4), cl(s, x + (a + b) / 2 * k, y - 10, x + (a + b) / 2 * k, y + t * k + 10)
    s = S(460, 290, 'An offset section')
    plate(s, 80, 24, 2.8), cutplate(s, 80, 196, 2.8), s.t(220, 282, 'SECTION B–B', size=15)
    out(s, 'sec-offset')
    s = S(560, 190, 'The plate in section')
    cutplate(s, 60, 40, 4.4)
    for a, b, t in ((0, 15, '15'), (15, 35, '20'), (35, 55, '20'), (55, 85, '30'), (85, 100, '15')):
        s.dim(60 + a * 4.4, 150, 60 + b * 4.4, 150, t, 14, BLUE if a in (0, 35, 85) else GREY)
    out(s, 'sec-ex4')
    s = S(740, 220, 'Four smaller sections')
    for i, t in enumerate(('broken-out', 'revolved', 'removed', 'aligned')):
        s.t(95 + 184 * i, 204, t, BLUE)
    s.rect(20, 60, 150, 80, SKY, INK, 2.2), s.path('M 70 60 Q 60 90 78 100 Q 100 116 122 98 Q 136 84 126 60', INK, 1.6, '#ffffff'), s.path('M 72 62 Q 62 88 80 98 L 86 98 L 86 62 Z', 'none', 0, SAND)
    hatch(s, [(72, 61), (88, 61), (88, 99), (78, 97), (69, 84)], 7), hatch(s, [(108, 61), (125, 61), (127, 80), (118, 97), (108, 101)], 7), cl(s, 98, 50, 98, 112)
    s.rect(204, 78, 150, 44, SKY, INK, 2.2), hatch(s, ring(279, 100, 13, 30), 7)
    s.rect(388, 60, 150, 36, SKY, INK, 2.2), cl(s, 463, 46, 463, 176), hatch(s, ring(463, 142, 13, 24), 7), s.t(486, 58 - 6, 'C–C', size=12.5)
    c = (640, 100)
    s.ball(*c, 58, fill=SKY), s.ball(*c, 14, fill='#ffffff')
    for a in (90, 210, 330):
        s.ball(*at(*c, a, 40), 8, fill='#ffffff')
    s.arc(*c, 40, 330, 270, RED, 2, head=True), s.add(f'<circle cx="{c[0]}" cy="{c[1] + 40}" r="8" fill="none" stroke="{RED}" stroke-width="1.8" stroke-dasharray="4 3"/>'), cl(s, 640, 30, 640, 170)
    out(s, 'sec-kinds')

    def joint(s, x, y, k, sizes=False):
        for j, u in ((0, True), (1, False)):
            for d in (-1, 1):
                a, b = x + d * 9 * k, x + d * 35 * k
                hatch(s, [(a, y + 12 * k * j), (b, y + 12 * k * j), (b, y + 12 * k * (j + 1)), (a, y + 12 * k * (j + 1))], up=u, fill=SAND if j == 0 else '#fde68a')
        s.rect(x - 8 * k, y - 2, 16 * k, 24 * k + 12 * k, '#ffffff', INK, 2.2), s.rect(x - 13 * k, y - 10 * k, 26 * k, 10 * k, '#ffffff', INK, 2.2), s.rect(x - 13 * k, y + 24 * k, 26 * k, 11 * k, '#ffffff', INK, 2.2)
        cl(s, x, y - 14 * k, x, y + 40 * k)
    s = S(520, 260, 'Two plates and a bolt')
    joint(s, 200, 80, 4), s.t(430, 104, 'one plate', GREY), s.t(430, 156, 'the other way', GREY), s.t(400, 48, 'bolt: not hatched', RED), s.line(330, 46, 252, 58, RED, 1.2)
    out(s, 'sec-bolt')
    s = S(520, 270, 'The bolted joint with sizes')
    joint(s, 220, 80, 4), s.dim(80, 242, 184, 242, '26', 12), s.dim(256, 242, 360, 242, '26', 12), s.dim(376, 80, 376, 128, '12', -10), s.dim(376, 128, 376, 176, '12', -10), s.t(454, 110, '2 plates')
    out(s, 'sec-ex5')
    s = S(420, 260, 'A bush in section')
    bush(s, 210, 36, 4.6, 25, 40, 5, 10, 15)
    out(s, 'sec-q2')
    s = S(460, 260, 'A shaft in a hub')
    k = 3
    hatch(s, [(170, 40), (290, 40), (290, 40 + 20 * k), (170, 40 + 20 * k)]), hatch(s, [(170, 40 + 40 * k), (290, 40 + 40 * k), (290, 40 + 60 * k), (170, 40 + 60 * k)]), s.rect(60, 100, 340, 60, '#ffffff', INK, 2.4), cl(s, 40, 130, 420, 130), s.t(110, 122, 'shaft', GREY), s.t(230, 244, 'hub', GREY)
    out(s, 'sec-q4')


# ------------------------------------------------------------------ 04 conics
def cone(s, x, y, r, h):
    """A cone from the side: tip at (x, y - h), with a rounded base."""
    s.path(f'M {x - r} {y} A {r} {r * .28:.1f} 0 0 0 {x + r} {y} L {x} {y - h} Z', INK, 2, SKY), s.path(f'M {x - r} {y} A {r} {r * .28:.1f} 0 0 1 {x + r} {y}', GREY, 1.2, dash='5 4')


def ell(a, b, n=72, a0=0, a1=360):
    return [(a * cos(rad(a0 + (a1 - a0) * i / n)), b * sin(rad(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]


def two_circles(s, x, y, k, a, b, one=False):
    for r in (a, b):
        s.add(f'<circle cx="{x}" cy="{y}" r="{r * k:.1f}" fill="none" stroke="{CONST}" stroke-width="1.4"/>')
    for t in range(0, 360, 30):
        s.line(x, y, *at(x, y, t, a * k), CONST, 1)
        u, v = at(x, y, t, a * k), at(x, y, t, b * k)
        if one and t == 30:
            s.line(*u, u[0], v[1], RED, 2), s.line(*v, u[0], v[1], GREEN, 2), s.t(u[0] + 8, (u[1] + v[1]) / 2 - 6, 'upright', RED, 13, 'start'), s.t((u[0] + v[0]) / 2 - 8, v[1] + 17, 'level', GREEN, 13)
        elif not one:
            s.line(*u, u[0], v[1], '#fca5a5', 1.2), s.line(*v, u[0], v[1], '#86efac', 1.2)
        s.circle(x + a * k * cos(rad(t)), y - b * k * sin(rad(t)), 4, ORANGE)
    curve(s, [(x + p * k, y - q * k) for p, q in ell(a, b)])


def conics():
    s = S(740, 290, 'Four cuts of a cone')
    r, h = 62, 107.4
    near(deg(math.atan(h / r)), 60, .02)
    for i, (t, a, c) in enumerate((('circle', 0, .45), ('ellipse', 30, .5), ('parabola', 60, .45), ('hyperbola', 82, .4))):
        x, y = 95 + 184 * i, 150
        cone(s, x, y, r, h)
        # the cut starts on the left side of the cone (or on the base) and rises to the right
        m = math.tan(rad(a))
        px, py = (x - r * (1 - c), y - h * c) if i < 2 else (x + r * (.05 if i == 2 else .35), y + 6)
        if i < 2:   # meets the right side: y - h + (X - x) * h / r = py - m (X - px)
            q = (py - (y - h) + m * px + x * h / r) / (m + h / r)
            e = (q, py - m * (q - px))
        else:       # meets the right side of the cone
            q = (py - (y - h) + m * px + x * h / r) / (m + h / r) if i == 3 else (py - (y - h) + m * px + x * h / r) / (m + h / r)
            e = (q, py - m * (q - px))
        d = at(0, 0, a, 16)
        s.line(px - d[0], py - d[1], e[0] + d[0], e[1] + d[1], RED, 3)
        X, Y = x, 220
        if i == 0:
            curve(s, ring(X, Y, 28, 28))
        elif i == 1:
            curve(s, ring(X, Y, 46, 26))
        elif i == 2:
            curve(s, [(X + u, Y - 28 + 56 * (u / 44) ** 2) for u in range(-44, 45, 2)])
        else:
            curve(s, [(X + 46 * u / 20, Y - 28 + 56 * (sqrt(1 + 8 * (u / 20) ** 2) - 1) / 2) for u in range(-20, 21)])
        s.t(x, 278, t, BLUE, 15.5)
    out(s, 'con-cuts')
    s = S(460, 290, 'Four cuts by angle')
    x, y, r = 210, 240, 120
    h = r * math.tan(rad(60))
    s.poly([(x - r, y), (x + r, y), (x, y - h)], SKY), s.arc(x - r, y, 34, 0, 60, INK), s.t(x - r + 52, y - 14, '60°')
    for a, c, t, px, py, L in ((0, BLUE, '', x - 60, y - 128, 125), (35, GREEN, '35° ellipse', x - 78, y - 70, 170), (60, ORANGE, '', x + 14, y, 96), (80, RED, '80° hyperbola', x + 66, y, 138)):
        q = at(px, py, a, L)
        s.line(px, py, *q, c, 3), s.t(q[0] + 10, q[1] + (5 if a < 50 else -2 if a == 80 else 10), t, c, 14, 'start')
    s.t(x - 68, y - 123, '0° circle', BLUE, 14, 'end'), s.t(x + 6, y + 22, '60° parabola', ORANGE)
    out(s, 'con-ex1')

    def oval(s, x, y, k, a, b):
        c = sqrt(a * a - b * b)
        curve(s, [(x + p * k, y - q * k) for p, q in ell(a, b)], INK, 2.6)
        for d in (-1, 1):
            s.circle(x + d * c * k, y, 5, RED)
        return c
    s = S(520, 290, 'The parts of an ellipse')
    x, y, k = 250, 140, 3.2
    c = oval(s, x, y, k, 60, 40)
    s.line(x - 192, y, x + 192, y, GREY, 1.2, '6 4'), s.line(x, y - 128, x, y + 128, GREY, 1.2, '6 4')
    p = (x + 60 * k * cos(rad(62)), y - 40 * k * sin(rad(62)))
    near(math.dist(p, (x - c * k, y)) + math.dist(p, (x + c * k, y)), 120 * k, 1e-6)
    s.line(x - c * k, y, *p, BLUE, 2), s.line(*p, x + c * k, y, BLUE, 2), s.circle(*p, 5, BLUE), s.t(p[0] + 20, p[1] - 8, 'P', BLUE), s.dim(x, y + 14, x - 192, y + 14, 'a', -12), s.t(x + 12, y + 80, 'b'), s.t(x + c * k, y + 22, 'focus', RED, 13), s.t(x + 46, y - 6, 'c'), s.t(x, 284, 'the two blue lines always add up to 2a', BLUE, 13.5)
    out(s, 'con-ellipse')
    s = S(520, 260, 'Pins and string')
    x, y, k = 250, 130, 3
    c = oval(s, x, y, k, 60, 38)
    p = (x + 60 * k * cos(rad(50)), y - 38 * k * sin(rad(50)))
    s.rope((x - c * k, y), p, (x + c * k, y), color=ORANGE, w=3), s.line(*p, p[0] + 26, p[1] - 34, '#a16207', 7), s.t(p[0] + 74, p[1] - 26, 'pencil', '#a16207'), s.t(x - c * k, y + 24, 'pin', RED), s.t(x + c * k, y + 24, 'pin', RED), s.t(x - 60, y - 52, 'string', ORANGE)
    out(s, 'con-string')
    s = S(540, 290, 'An oval table')
    x, y, k = 260, 130, 3.1
    c = oval(s, x, y, k, 60, 40)
    s.dim(x - c * k, y + 18, x, y + 18, '44.7', 13), s.dim(x, y + 18, x + c * k, y + 18, '44.7', 13), s.line(x, y - 124, x, y + 124, GREY, 1.2, '6 4'), s.dim(x - 186, 270, x + 186, 270, '120 cm', 12) , s.dim(x + 206, y - 124, x + 206, y + 124, '80 cm', -10)
    out(s, 'con-ex2')
    s = S(560, 400, 'Two circles')
    two_circles(s, 230, 200, 3, 60, 40, True)
    out(s, 'con-circles')
    s = S(520, 270, 'One point of the ellipse')
    x, y, k = 60, 230, 6
    curve(s, [(x + p * k, y - q * k) for p, q in ell(60, 40, a1=90)]), s.line(x, y, x + 390, y, INK, 1.6), s.line(x, y - 0, x, y - 220, INK, 1.6)
    p = (x + 60 * k * cos(rad(30)), y - 20 * k)
    s.line(*p, p[0], y, RED, 1.8, '6 4'), s.line(*p, x, p[1], RED, 1.8, '6 4'), s.circle(*p, 6, ORANGE), s.t(p[0] + 14, p[1] - 8, '(52.0, 20)', ORANGE, anchor='start'), s.t((x + p[0]) / 2, y + 22, '52.0 mm', RED), s.t(x + 30, p[1] + 60, '20 mm', RED)
    out(s, 'con-ex3')

    def para(s, x, y, k, w, h, n=4, grid=True):
        """Vertex at (x, y), half width w, drop h."""
        boxed(s, x - w * k, y, 2 * w * k, h * k, INK, 1.8)
        for d in (-1, 1):
            for i in range(1, n + 1):
                u, v = x + d * w * k * i / n, y + h * k * i / n
                s.line(u, y, u, y + h * k, CONST, 1), s.line(x, y, x + d * w * k, v, '#fdba74', 1.2)
                q = (u, y + h * k * (i / n) ** 2)
                near((q[1] - y) / (q[0] - x), (v - y) / (d * w * k), 1e-9), s.circle(*q, 4.5, RED)
                if grid:
                    s.t(u, y - 8, str(i), size=13), s.t(x + d * (w * k + 14), v + 5, str(i), ORANGE, 13)
        curve(s, [(x + w * k * i / 30, y + h * k * (i / 30) ** 2) for i in range(-30, 31)])
    s = S(520, 280, 'The rectangle method')
    para(s, 260, 36, 3.6, 60, 60)
    out(s, 'con-parabola')
    s = S(560, 300, 'An arch and its drops')
    x, y, k = 270, 36, 3.7
    curve(s, [(x + 60 * k * i / 30, y + 64 * k * (i / 30) ** 2) for i in range(-30, 31)]), s.line(x - 222, y + 64 * k, x + 222, y + 64 * k, INK, 2), s.line(x, y, x + 240, y, GREY, 1.2, '6 4')
    for u, d in ((15, 4), (30, 16), (45, 36), (60, 64)):
        s.line(x + u * k, y, x + u * k, y + d * k, RED, 2), s.t(x + u * k + 6, y + d * k / 2 + (5 if u > 15 else 22), str(d), RED, 14, 'start'), s.t(x + u * k, y - 8, str(u), GREY, 13)
    out(s, 'con-ex4')

    def by_focus(s, x, y, k, d, e, color, pm, lab=None):
        """Focus d right of the directrix at x. The curve r = e p, cut off at p = pm."""
        pts, v = [], d / (1 + e)
        for i in range(201):
            p = v + (pm - v) * i / 200
            q = (e * p) ** 2 - (p - d) ** 2
            if q >= 0:
                pts.append((x + p * k, sqrt(q) * k))
        curve(s, [(a, y - b) for a, b in reversed(pts)] + [(a, y + b) for a, b in pts], color)
        if lab:
            s.t(pts[-1][0] + 6, y - pts[-1][1] + 5, lab, color, 14, 'start')
        return x + v * k
    s = S(600, 330, 'Three curves from one rule')
    x, y, k = 60, 160, 1.9
    s.line(x, 14, x, 306, INK, 2.6), s.t(x + 4, 324, 'directrix', INK, 13), s.line(x, y, 560, y, GREY, 1.1, '6 4'), s.circle(x + 50 * k, y, 5, RED), s.t(x + 50 * k + 10, y + 18, 'F', RED)
    by_focus(s, x, y, k, 50, 2 / 3, GREEN, 150, None), by_focus(s, x, y, k, 50, 1, BLUE, 75, 'e = 1'), by_focus(s, x, y, k, 50, 1.5, ORANGE, 62), s.t(x + 40, 40, 'e = 1.5', ORANGE, 14), s.t(x + 150 * k + 8, y - 30, 'e = 2/3', GREEN, 14, 'start')
    out(s, 'con-ecc')
    s = S(560, 150, 'Three vertices')
    k = 9
    s.line(50, 20, 50, 110, INK, 2.6), s.line(50, 65, 520, 65, GREY, 1.2), s.circle(500, 65, 6, RED), s.t(500, 96, 'F', RED), s.t(50, 132, 'directrix', size=13)
    for f, c, t in ((25, BLUE, 'e = 1'), (20, GREEN, 'e = 2/3'), (30, ORANGE, 'e = 1.5')):
        s.circle(500 - f * k, 65, 6, c), s.t(500 - f * k, 46, str(f), c, 15), s.t(500 - f * k, 92 + (0 if f != 25 else 18), t, c, 13)
    out(s, 'con-ex5')
    s = S(520, 320, 'Arcs from the focus')
    x, y, k, d = 60, 160, 4, 40
    s.line(x, 14, x, 306, INK, 2.6), s.line(x, y, 480, y, GREY, 1.1, '6 4'), s.circle(x + d * k, y, 5, RED), s.t(x + d * k + 12, y + 20, 'F', RED)
    by_focus(s, x, y, k, d, 1, BLUE, 52)
    for p in (25, 32, 40, 48):
        q = sqrt(p * p - (p - d) ** 2)
        s.line(x + p * k, y - q * k - 18, x + p * k, y + q * k + 18, CONST, 1.2)
        for g in (-1, 1):
            s.circle(x + p * k, y + g * q * k, 4.5, ORANGE)
    p = 48
    q = sqrt(p * p - (p - d) ** 2)
    s.line(x + d * k, y, x + p * k, y - q * k, RED, 2), s.t(330, 70, 'compass open to p', RED, 14, 'start'), s.dim(x, 300, x + p * k, 300, 'p', -12)
    out(s, 'con-focus')

    def hyp(s, x, y, k, n, xs, lab=True):
        s.line(x, y, x + 78 * k, y, INK, 2), s.line(x, y, x, y - 62 * k, INK, 2), s.t(x - 12, y + 16, 'O')
        curve(s, [(x + u * k, y - n / u * k) for u in [n / 60 + (75 - n / 60) * i / 60 for i in range(61)]])
    s = S(520, 330, 'Points of a hyperbola')
    x, y, k = 50, 290, 4.4
    hyp(s, x, y, k, 900, ())
    s.line(x, y - 45 * k, x + 76 * k, y - 45 * k, CONST, 1.4), s.line(x + 20 * k, y, x + 20 * k, y - 60 * k, CONST, 1.4), s.circle(x + 20 * k, y - 45 * k, 6, RED), s.t(x + 20 * k + 14, y - 45 * k - 8, 'P', RED)
    for u in (30, 45, 60):
        m = 45 / u
        s.line(x, y, x + u * k, y - 45 * k, '#fdba74', 1.4), s.line(x + u * k, y - 45 * k, x + u * k, y - 900 / u * k, GREEN, 1.6), s.line(x + 20 * k, y - 20 * m * k, x + u * k, y - 20 * m * k, GREEN, 1.6), near(20 * m, 900 / u), s.circle(x + u * k, y - 900 / u * k, 4.5, ORANGE)
    out(s, 'con-hyper')
    s = S(480, 320, 'Three points on the curve')
    hyp(s, x, 280, 4.2, 900, ())
    for u in (20, 30, 60):
        s.circle(x + u * 4.2, 280 - 900 / u * 4.2, 5.5, ORANGE), s.t(x + u * 4.2 + 12, 280 - 900 / u * 4.2 - 8, f'({u}, {900 // u})', INK, 14, 'start')
    out(s, 'con-ex6')
    s = S(420, 340, 'An ellipse from two circles')
    two_circles(s, 210, 170, 3.1, 50, 30)
    out(s, 'con-q2')


# ------------------------------------------------------------------ 05 development
def sector(s, x, y, L, a, k, mid=270, inner=0, fill=SKY):
    """A sector of radius L and angle a, or a slice of a ring; mid is the direction of its middle."""
    a0, a1 = mid - a / 2, mid + a / 2
    o = [at(x, y, a0 + (a1 - a0) * i / 80, L * k) for i in range(81)]
    n = [at(x, y, a1 - (a1 - a0) * i / 80, inner * k) for i in range(81)] if inner else [(x, y)]
    s.poly(o + n, fill, INK, 2.4)
    return a0, a1


def cylinder(s, x, y, w, h, fill=SKY):
    r = w * .16
    s.path(f'M {x - w / 2} {y} L {x - w / 2} {y + h} A {w / 2} {r} 0 0 0 {x + w / 2} {y + h} L {x + w / 2} {y}', INK, 2.2, fill), s.path(f'M {x - w / 2} {y} A {w / 2} {r} 0 1 0 {x + w / 2} {y} A {w / 2} {r} 0 1 0 {x - w / 2} {y} Z', INK, 2.2, TOP)


def develop():
    s = S(700, 250, 'A tin opened out')
    cylinder(s, 90, 70, 100, 130), s.line(90, 87, 90, 216, RED, 2.4, '6 4'), s.arr(170, 135, 0, 50)
    s.rect(270, 80, 314, 130, SKY, INK, 2.4), s.t(427, 150, 'the side'), s.ball(350, 40, 32, fill=TOP), s.ball(620 + 24, 145, 32, fill=TOP), s.t(350, 45, 'lid', size=13), s.t(644, 150, 'base', size=13)
    out(s, 'dev-tin')
    s = S(720, 240, 'Three ways to open')
    x = 20
    for i, w in enumerate((60, 40, 60, 40)):
        s.rect(x, 90, w, 70, (LEFT, RIGHT)[i % 2], INK, 2), x + 0
        x += w
    sector(s, 350, 90, 90, 130, 1), [s.line(350, 90, *at(350, 90, 270 + d, 90), CONST, 1.2) for d in (-40, -15, 15, 40)]
    p = [(500 + 30 * i, 80 if i % 2 else 160) for i in range(8)]
    for a, b, c in zip(p, p[1:], p[2:]):
        s.poly([a, b, c], TOP, INK, 1.8)
    for t, x in (('parallel line', 120), ('radial line', 350), ('triangulation', 605)):
        s.t(x, 220, t, BLUE, 15)
    out(s, 'dev-methods')

    def cross(s, x, y, k, a, b, h, lid=True):
        for i, w in enumerate((a, b, a, b)):
            s.rect(x + sum((a, b, a, b)[:i]) * k, y, w * k, h * k, (LEFT, RIGHT)[i % 2], INK, 2.2)
        s.rect(x, y + h * k, a * k, b * k, TOP, INK, 2.2)
        if lid:
            s.rect(x, y - b * k, a * k, b * k, TOP, INK, 2.2)
    s = S(560, 290, 'A box opened out')
    cross(s, 50, 100, 2.2, 60, 40, 30), None, s.dim(50, 296, 490, 296, '200 mm all the way round', 13)
    for t, x, y in (('front', 116, 138), ('side', 226, 138), ('back', 336, 138), ('side', 446, 138), ('bottom', 116, 214), ('top', 116, 60), ('60', 116, 278), ('40', 226, 92), ('30', 506, 138)):
        s.t(x, y, t, size=13.5)
    out(s, 'dev-ex1')
    s = S(600, 220, 'A cylinder and its rectangle')
    cylinder(s, 90, 50, 100, 120), s.t(90, 30, 'd'), s.t(152, 116, 'h'), s.arr(180, 110, 0, 40), s.rect(250, 50, 314, 120, SKY, INK, 2.4), s.t(407, 200, 'πd'), s.t(578, 116, 'h')
    out(s, 'dev-cyl')
    s = S(600, 260, 'A paint tin and its seam')
    k = 2.2
    s.rect(50, 20, 219.9 * k, 100 * k * .88, SKY, INK, 2.4), s.rect(50 + 219.9 * k, 20, 8 * k, 193.6, '#fed7aa', INK, 2), s.dim(50, 230, 50 + 219.9 * k, 230, '219.9', 12), s.t(50 + 224 * k, 246, '8', ORANGE, 15), s.t(290, 120, '100 mm high')
    out(s, 'dev-ex2')

    def elbow(s, x, y, k, r, h0, nums=True, tab=False):
        g = 2 * pi * r / 12
        T = lambda i: h0 - 0 + r * cos(rad(30 * i - 180))  # noqa: E731   the seam is on the shortest line
        pts = [(x + g * i / 5 * k, y - (h0 + r * cos(rad(30 * i / 5 - 180))) * k) for i in range(61)]
        s.poly([(x, y)] + pts + [(x + 12 * g * k, y)], SKY, INK, 2.4)
        for i in range(13):
            s.line(x + g * i * k, y, x + g * i * k, y - T(i) * k, CONST if 0 < i < 12 else INK, 1.2)
            if nums:
                s.t(x + g * i * k, y - T(i) * k - 9, f'{T(i):.3g}', GREY, 12), s.t(x + g * i * k, y + 17, f'{(30 * i - 180) % 360 if (30 * i) % 360 != 180 else 0}°', size=11)
        return g
    s = S(740, 260, 'A slanted pipe')
    x, y, r, h0 = 110, 210, 60, 90
    pt = lambda t: (x - r * cos(rad(t)), y - h0 - r * cos(rad(t)))  # noqa: E731
    s.poly([(x - r, y), (x + r, y), pt(180), pt(0)], SKY, INK, 2.4)
    for t in range(0, 181, 30):
        s.line(pt(t)[0], y, *pt(t), CONST, 1.2)
    s.arr(200, 150, 0, 40), elbow(s, 280, 210, 1.15, 60 / 1.0, 90 / 1.0, False), s.t(110, 240, 'front view', GREY), s.t(490, 240, 'the pattern', GREY)
    out(s, 'dev-cut')
    s = S(700, 300, 'The pattern of the elbow')
    g = None
    k = 620 / (pi * 50)
    elbow(s, 40, 360, k, 25, 60), s.t(350, 392, 'seam on the shortest line; the lines are 13.1 mm apart', GREY, 13.5)
    out(s, 'dev-ex3')

    def conepic(s, x, y, r, h, names=True):
        cone(s, x, y, r, h), s.line(x, y, x, y - h, GREY, 1.4, '5 4'), s.line(x, y, x + r, y, GREEN, 2.4), s.line(x + r, y, x, y - h, RED, 3)
        if names:
            s.t(x + r / 2, y - 7, 'r', GREEN, 15), s.t(x - 10, y - h / 2, 'h', size=15), s.t(x + r / 2 + 14, y - h / 2 - 4, 'L', RED, 15)
    s = S(620, 260, 'A cone and its sector')
    conepic(s, 110, 190, 72, 96), s.arr(210, 140, 0, 46)
    a0, a1 = sector(s, 420, 130, 120, 216, 1, 270)
    s.line(420, 130, *at(420, 130, a1, 120), RED, 3), s.arc(420, 130, 30, a0, a1, INK, 2), s.t(420, 184, 'θ', size=16), s.t(*[v + w for v, w in zip(at(420, 130, a1, 66), (0, 22))], 'L', RED, 15), s.t(420, 248 - 14 + 0, '2πr', GREEN, 15)
    out(s, 'dev-cone')
    s = S(420, 300, 'A funnel sector')
    a0, a1 = sector(s, 210, 130, 50, 216, 2.6)
    s.arc(210, 130, 30, a0, a1, INK, 2), s.t(210, 184, '216°', size=16), s.t(*[v + w for v, w in zip(at(210, 130, a1, 70), (0, -16))], '50 mm', RED, 15), s.t(210, 286, '188.5 mm = once round the base', GREEN, 14)
    near(50 * rad(216), 188.5, .05)
    out(s, 'dev-ex4')
    s = S(620, 270, 'A frustum')
    x, y = 120, 220
    s.path(f'M {x - 80} {y} A 80 20 0 0 0 {x + 80} {y} L {x + 40} {y - 100} L {x - 40} {y - 100} Z', INK, 2.2, SKY), s.path(f'M {x - 40} {y - 100} A 40 10 0 1 0 {x + 40} {y - 100} A 40 10 0 1 0 {x - 40} {y - 100} Z', INK, 2, TOP), s.line(x - 40, y - 100, x, y - 200, GREY, 1.6, '6 4'), s.line(x + 40, y - 100, x, y - 200, GREY, 1.6, '6 4'), s.t(x + 74, y - 170, 'missing cone', GREY, 13), s.arr(250, 150, 0, 46)
    sector(s, 450, 130, 100, 216, 1.25, 270, 50)
    out(s, 'dev-frustum')
    s = S(460, 320, 'The bucket pattern')
    a0, a1 = sector(s, 230, 140, 100, 216, 1.6, 270, 50)
    s.line(230, 140, *at(230, 140, a1, 80), GREY, 1.4, '5 4'), s.line(230, 140, *at(230, 140, a0, 80), GREY, 1.4, '5 4'), s.arc(230, 140, 26, a0, a1, INK, 2), s.t(230, 188, '216°'), s.t(186, 104, '50', RED, 15), s.t(112, 58, '100 to here', RED, 14)
    out(s, 'dev-ex5')
    s = S(420, 280, 'The true length of a corner edge')
    P = iso(60, 190, 160)
    A, B, C, E, T, M = P(0, 0, 0), P(1, 0, 0), P(1, 1, 0), P(0, 1, 0), P(.5, .5, .95), P(.5, .5, 0)
    s.poly([A, B, T], LEFT, INK, 2, .8), s.poly([B, C, T], RIGHT, INK, 2, .8), s.line(*A, *E, GREY, 1.4, '5 4'), s.line(*E, *C, GREY, 1.4, '5 4'), s.line(*E, *T, GREY, 1.4, '5 4')
    s.poly([M, C, T], '#fecaca', RED, 2.4, .75), s.t(M[0] - 14, (M[1] + T[1]) / 2, 'h', size=15), s.t((M[0] + C[0]) / 2, M[1] + 18, 'q', size=15), s.t((T[0] + C[0]) / 2 + 60, (T[1] + C[1]) / 2 - 16, 'true length L', RED, 15)
    out(s, 'dev-pyr')
    s = S(460, 380, 'The pattern of the pyramid')
    k, x, y = 3.4, 230, 40
    L = sqrt(3400)
    a = deg(2 * math.asin(30 / L))
    pts = [at(x, y, 270 - 2 * a + a * i, L * k) for i in range(5)]
    near(math.dist(pts[0], pts[1]), 60 * k, 1e-6)
    for i in range(4):
        s.poly([(x, y), pts[i], pts[i + 1]], (LEFT, RIGHT)[i % 2], INK, 2.2)
    p, q = pts[2], pts[3]
    n = ((q[1] - p[1]), -(q[0] - p[0]))
    n = n if n[1] > 0 else (-n[0], -n[1])
    s.poly([p, q, (q[0] + n[0], q[1] + n[1]), (p[0] + n[0], p[1] + n[1])], TOP, INK, 2.2), s.t((p[0] + q[0] + n[0]) / 2, (p[1] + q[1] + n[1]) / 2 + 5, 'base'), s.t(x - 28, y + 100, '58.3', RED), s.t((pts[1][0] + pts[2][0]) / 2 - 14, (pts[1][1] + pts[2][1]) / 2 + 20, '60')
    out(s, 'dev-ex6')
    s = S(640, 270, 'A square to round duct')
    P = iso(30, 190, 20)
    sq = [(0, 0, 0), (8, 0, 0), (8, 8, 0), (0, 8, 0)]
    c = [(4 + 2.8 * cos(rad(225 + 22.5 * i)), 4 + 2.8 * sin(rad(225 + 22.5 * i)), 6) for i in range(17)]
    for i in range(4):          # front side: from (0,0) to (8,0); right side: (8,0) to (8,8)
        s.poly([P(*sq[1]), P(*c[2 + i]), P(*c[3 + i])], TOP, INK, 1.6)
    for i in (0, 1):
        s.poly([P(*sq[0]), P(*c[i]), P(*c[i + 1])], LEFT, INK, 1.6), s.poly([P(*sq[2]), P(*c[6 + i]), P(*c[7 + i])], RIGHT, INK, 1.6)
    s.poly([P(*sq[0]), P(*sq[1]), P(*c[2])], LEFT, INK, 2), s.poly([P(*sq[1]), P(*sq[2]), P(*c[6])], RIGHT, INK, 2), s.poly([P(*q) for q in c[:16]], '#ffffff', INK, 2.2), s.line(*P(*sq[1]), *P(*c[4]), RED, 3)
    x, y, k = 420, 220, 3.4
    s.poly([(x, y), (x + 28 * k, y), (x, y - 45 * k)], '#fee2e2', RED, 2), s.t(x + 48, y + 20, 'top view: 28', INK), s.t(x - 14, y - 80, 'height: 45', INK, 14, 'end'), s.t(x + 64, y - 90, 'true: 53', RED, 15, 'start')
    out(s, 'dev-tri')
    s = S(460, 260, 'A box without a lid')
    k, x, y = 3, 155, 80
    s.rect(x, y, 150, 90, TOP, INK, 2.2), s.rect(x, y - 60, 150, 60, LEFT, INK, 2.2), s.rect(x, y + 90, 150, 60, LEFT, INK, 2.2), s.rect(x - 60, y, 60, 90, RIGHT, INK, 2.2), s.rect(x + 150, y, 60, 90, RIGHT, INK, 2.2)
    for t, a, b in (('50', 230, 246), ('30', 80, 130), ('20', 125, 72), ('base 50 × 30', 230, 130), ('20', 320, 54)):
        s.t(a, b, t)
    out(s, 'dev-q5')


if __name__ == '__main__':
    check()
    sketching(), ortho(), isometrics(), sections(), conics(), develop()
    print(f'{P1.SEEN} answers found in the lessons')
