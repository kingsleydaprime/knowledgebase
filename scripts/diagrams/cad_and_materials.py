"""Check the numbers in three GET 102 lessons, then draw their pictures.

    python3 scripts/diagrams/cad_and_materials.py

Run from the vault root. Lessons: engineering-design-and-prototyping/21 (CAD packages) and 45 (rendering), and
engineering-materials-and-the-environment/08 (materials selection 1). Output: images/cadp-*, ren-* and sel-*.svg in those subjects.
"""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import physics_101 as P1  # noqa: E402
import society_kit as K  # noqa: E402
from drawing_kit import (BLUE, C30, GREEN, GREY, INK, LEFT, ORANGE, RED, RIGHT, SAND, SKY, TOP, WOOD, Pic, arrow, bar, fit, flat, iso, isometric, near,  # noqa: E402
                         rad, words)
from physics_101 import said  # noqa: E402
from society_kit import PURPLE, box, person, tick  # noqa: E402

EDP, MAT = 'engineering-design-and-prototyping/images', 'engineering-materials-and-the-environment/images'
L = bar(0, 6, 0, 5, 0, 1) | bar(0, 1, 0, 5, 1, 4)
cos = math.cos


def S(w, h, t):
    return Pic(w, h, t)


def out(s, n):
    fit(s)
    s.save(n + '.svg', MAT if n.startswith('sel') else EDP)


def rows(n, title, data, note=None):
    K.OUT = MAT if n.startswith('sel') else EDP
    K.bars(n, title, data, note=note, W=640, left=190)


def check():
    near(3600 / 20, 180), near(2000 / 20, 100), near(1500 / 10, 150), near(9000 / 50, 180), near(9000 / 20, 450)
    said('engineering-design-and-prototyping/21-', '180 mm', '100 mm', '150 mm', '500 mm', '1:50')
    near(7.85 * 20, 157), near(.75 * 20, 15), near(200 * cos(rad(30)), 173, .3), near(200 * cos(rad(60)), 100), near(254 / 25.4 * 300, 3000), near(190.5 / 25.4 * 300, 2250)
    near(3000 * 2250, 6.75e6), near(1.5e6 * 100 / 5e6, 30), near(101.6 / 25.4 * 300, 1200), near(150 * cos(rad(60)), 75), near(2e6 * 400 / 10e6, 80)
    said('engineering-design-and-prototyping/45-', '157 g', '15', '173', '3000', '2250', '30 seconds', '120 seconds', '1200', '75', '80 seconds', '180 seconds')
    near(7850 * .002 * 1500, 23550), near(2700 * .002 * 5000, 27000), near(27000 / 23550, 1.15, .005)
    for s_, p, A, C in ((150e6, 1500, 4e-4, 9420), (400e6, 2400, 1.5e-4, 5652)):
        near(60000 / s_, A), near(7850 * A * 2 * p, C, 1e-6)
    assert 200 + 4 * 60 - 20 == 420 and 420 - 80 == 340 and 180 + 150 - 30 == 300
    for m, t in (((8, 3, 7), 6.3), ((5, 8, 9), 6.7), ((9, 9, 3), 7.8)):
        near(sum(w * v for w, v in zip((.5, .3, .2), m)), t)
    near(.6 * 5.5 + .4 * 9.5, 7.1), near(8000 * 2000 / 400, 40000), near(2800 * 5000 / 250, 56000), near(7800 * .001 * 1500, 11700)
    said('engineering-materials-and-the-environment/08-', '₦23550', '₦27000', '₦9420', '₦5652', '₦420000', '₦340000', '6.3', '6.7', '7.8', '₦11700', '250 mm^2', '₦300000', '7.1', '40000', '56000')


# ------------------------------------------------------------------ 21 CAD packages
def window(s, x, y, w, h, title=''):
    s.rect(x, y, w, h, '#ffffff', INK, 2), s.rect(x, y, w, 20, '#334155', INK, 1)
    for i, c in enumerate(('#f87171', '#fbbf24', '#4ade80')):
        s.circle(x + 12 + 14 * i, y + 10, 4, c)
    if title:
        s.t(x + w / 2, y + 15, title, '#ffffff', 12)


def bracket(s, x, y, k, fills=(TOP, LEFT, RIGHT), w=2, hole=True):
    P = isometric(s, L, x, y, k, w, fills)
    if hole:   # a hole in the floor plate, seen from above: a circle becomes an ellipse
        c = P(3.6, 2.5, 1)
        s.add(f'<ellipse cx="{c[0]:.1f}" cy="{c[1]:.1f}" rx="{1.2247 * .8 * k:.1f}" ry="{.7071 * .8 * k:.1f}" fill="#ffffff" stroke="{INK}" stroke-width="{w}"/>')
    return P


def cad():
    s = S(700, 260, 'Drafting and modelling')
    window(s, 10, 10, 320, 220, '2D drafting'), flat(s, L, 'front', 50, 60, 20), flat(s, L, 'right', 200, 60, 20), flat(s, L, 'top', 50, 156 - 4, 14)
    window(s, 370, 10, 320, 220, '3D modeller'), bracket(s, 400, 140, 14), flat(s, L, 'front', 606, 50, 10), flat(s, L, 'top', 606, 110, 10), s.arr(574, 100, 0, 22, None, GREY)
    s.t(170, 254, 'lines on a flat page'), s.t(530, 254, 'a solid gives the flat views')
    out(s, 'cadp-two')
    s = S(720, 330, 'A CAD screen')
    window(s, 10, 10, 640, 330, 'bracket'), s.rect(11, 31, 638, 46, '#e2e8f0', GREY, 1)
    for i, t in enumerate(('Sketch', 'Extrude', 'Hole', 'Fillet', 'Pattern')):
        s.rect(70 + 82 * i, 38, 74, 32, '#ffffff', GREY, 1), s.t(107 + 82 * i, 59, t, size=12.5)
    s.rect(11, 78, 140, 236, '#f8fafc', GREY, 1), s.rect(520, 160, 129, 154, '#f8fafc', GREY, 1), s.rect(11, 315, 638, 24, '#e2e8f0', GREY, 1)
    for i, t in enumerate(('▸ bracket', '   Sketch 1', '   Extrude 1', '   Hole 1', '   Fillet 1')):
        s.text(24, 122 + 24 * i, t, size=13, anchor='start')
    bracket(s, 230, 210, 19), isometric(s, bar(0, 1, 0, 1, 0, 1), 572, 122, 26, 1.6)
    for i, t in enumerate(('thickness', '5 mm', 'hole', '10 mm')):
        s.t(584, 196 + 26 * i, t, INK if i % 2 else GREY, 13)
    s.t(330, 331, 'units: mm   snap: on', GREY, 12.5)
    for i, (x, y) in enumerate(((210, 104), (40, 54), (130, 98), (634, 96), (634, 176), (30, 327)), 1):
        s.circle(x, y, 12, RED), s.t(x, y + 5, str(i), '#ffffff', 13)
    out(s, 'cadp-gui')
    s = S(700, 330, 'Six workspaces round one model')
    bracket(s, 290, 200, 14)
    for (n, t, c), (x, y) in zip((('Design', 'make the shape', BLUE), ('Drawing', 'flat views with sizes', GREEN), ('Animation', 'parts that move', ORANGE), ('Render', 'a picture like a photo', PURPLE), ('Simulation', 'loads and bending', RED), ('Manufacture', 'the path of the tool', GREY)), ((20, 20), (270, 10), (520, 20), (20, 230), (270, 250), (520, 230))):
        box(s, x, y, 180, 62, t, c, 13.5, n)
        q = {20: (200, 62 if y < 100 else 246), 270: (360, 72 if y < 100 else 250), 520: (520, 62 if y < 100 else 246)}[x]
        e = {20: (282, 130 if y < 100 else 200), 270: (360, 118 if y < 100 else 232), 520: (442, 130 if y < 100 else 200)}[x]
        arrow(s, *e, *q, GREY, 1.8)
    out(s, 'cadp-work')
    s = S(700, 230, 'Layers')

    def sheet(x, y, c, op=.55):
        s.poly([(x, y), (x + 190, y), (x + 230, y + 110), (x + 40, y + 110)], c, GREY, 1.4, op)
        return lambda u, v: (x + 190 * u + 40 * v, y + 110 * v)
    for i, (t, c) in enumerate((('walls', '#f1f5f9'), ('wiring', '#fef9c3'), ('sizes', '#dcfce7'))):
        q = sheet(10 + 226 * i, 30, c)
        if i == 0:
            s.poly([q(.12, .15), q(.88, .15), q(.88, .85), q(.12, .85)], '#ffffff', INK, 4), s.line(*q(.5, .15), *q(.5, .55), INK, 4)
        if i == 1:
            s.rope(q(.3, .85), q(.3, .5), q(.7, .5), q(.7, .85), color=ORANGE, w=2.5), s.circle(*q(.3, .5), 6, '#fbbf24', INK), s.circle(*q(.7, .5), 6, '#fbbf24', INK)
        if i == 2:
            s.dim(*q(.12, .95), *q(.88, .95), '6 m', -11), s.dim(*q(.06, .15), *q(.06, .85), '4 m', -12)
        s.t(130 + 226 * i, 170, t, BLUE)
    s.t(346, 206, 'put on top of one another, they make the plan', GREY)
    out(s, 'cadp-layers')
    s = S(700, 250, 'History against synchronous')
    for x, a, b, n in ((40, 5, 5, 'history: change step 1, and the rest is worked out again'), (400, 5, 5, 'synchronous: pull the face')):
        P = isometric(s, bar(0, a, 0, 3, 0, 2), x, 110, 24)
        c = P(2.5, 1.5, 2)
        s.add(f'<ellipse cx="{c[0]:.1f}" cy="{c[1]:.1f}" rx="26" ry="15" fill="#ffffff" stroke="{INK}" stroke-width="2"/>')
        words(s, x + 100, 238, n, 260, 14, INK, '700')
    for i, t in enumerate(('1. sketch', '2. extrude', '3. hole')):
        s.rect(236, 60 + 30 * i, 96, 24, '#fee2e2' if i == 0 else '#f1f5f9', GREY, 1.2), s.t(284, 77 + 30 * i, t, RED if i == 0 else INK, 13)
    f = P(5, 1.5, 1)
    s.arr(*f, -30, 56, None, RED, w=4)
    out(s, 'cadp-sync')
    s = S(680, 250, 'Files that travel')
    bracket(s, 20, 140, 16)
    for i, (f, t, c) in enumerate((('STEP', 'another engineer', BLUE), ('STL', 'a 3D printer', GREEN), ('DXF', 'a laser cutter', ORANGE), ('PDF', 'a client', PURPLE))):
        y = 14 + 58 * i
        arrow(s, 180, 125, 292, y + 23, GREY, 1.8), box(s, 300, y, 90, 46, '', c, 15, f), arrow(s, 394, y + 23, 436, y + 23, c, 2.2), box(s, 442, y, 200, 46, t, c, 14.5)
    out(s, 'cadp-files')
    s = S(700, 230, 'Choosing a package')
    for i, (a, b, c) in enumerate((('floor plans of 40 flats', 'AutoCAD', BLUE), ('phone holder, 3D printed, one laptop', 'Fusion 360', GREEN), ('foreign STEP file, thicker wall', 'Solid Edge', ORANGE))):
        y = 14 + 66 * i
        box(s, 10, y, 290, 52, a, c, 14.5), arrow(s, 304, y + 26, 350, y + 26, c, 2.4), box(s, 356, y, 150, 52, '', c, 16, b)
        s.text(522, y + 31, ('flat, with layers', 'one program for all', 'pull a face')[i], size=14, color=GREY, anchor='start')
    out(s, 'cadp-ex1')

    def gate(s, x, y, w, h, n=7, c=INK):
        s.rect(x, y, w, h, 'none', c, 2.4), s.line(x + w / 2, y, x + w / 2, y + h, c, 2.4)
        for i in range(1, 2 * n):
            s.line(x + w * i / 2 / n, y, x + w * i / 2 / n, y + h, c, 1)
        s.line(x, y + h * .2, x + w, y + h * .2, c, 1.4), s.line(x, y + h * .8, x + w, y + h * .8, c, 1.4)
    s = S(600, 360, 'Three viewports on a sheet')
    s.rect(10, 10, 560, 340, '#ffffff', INK, 2.4)
    for x, y, w, h, t in ((30, 30, 320, 200, 'gate  1:20'), (370, 30, 180, 200, 'section  1:10'), (30, 250, 200, 84, 'hinge  1:2')):
        s.rect(x, y, w, h, '#f8fafc', BLUE, 1.6), s.t(x + w / 2, y + h - 8, t, BLUE, 13.5)
    gate(s, 64, 50, 252, 140), s.rect(440, 50, 14, 150, SAND, INK, 2), s.rect(436, 70, 40, 12, SAND, INK, 1.6), s.rect(436, 160, 40, 12, SAND, INK, 1.6)
    s.rect(70, 262, 50, 44, SAND, INK, 2), s.rect(130, 262, 50, 44, SAND, INK, 2), s.rect(119, 258, 12, 52, WOOD, INK, 2)
    s.rect(370, 290, 180, 44, '#ffffff', INK, 1.4), s.t(460, 308, 'SCHOOL GATE', size=13), s.t(460, 325, 'all sizes in mm', GREY, 12)
    out(s, 'cadp-view')
    s = S(520, 350, 'The gate on A4')
    k = 1.6
    s.rect(10, 10, 297 * k, 210 * k, '#ffffff', INK, 2.2), gate(s, 104, 60, 180 * k, 100 * k), s.dim(104, 236, 104 + 180 * k, 236, '180 mm', 13), s.dim(88, 60, 88, 220, '100 mm', 10), s.t(248, 300, 'scale 1:20, on a sheet of 297 by 210 mm', GREY)
    out(s, 'cadp-ex2')
    s = S(620, 200, 'Letters in the model and on paper')
    s.rect(10, 20, 280, 130, '#f8fafc', BLUE, 1.6), s.t(108, 112, 'Door', INK, 66), s.dim(208, 64, 208, 112, '150 mm', -10), s.t(150, 176, 'in the full-size model'), s.arr(310, 85, 0, 70, None, RED), s.t(345, 70, '÷ 50', RED)
    s.rect(420, 40, 130, 90, '#ffffff', INK, 1.6), s.t(485, 88, 'Door', INK, 15), s.t(485, 176, '3 mm on paper')
    out(s, 'cadp-ex3')
    s = S(420, 290, 'The bracket')
    P = bracket(s, 60, 160, 30, w=2.4)
    a, b, m = P(1, 0, 1.8), P(1.8, 0, 1), P(1.25, 0, 1.25)
    a2, b2, m2 = P(1, 5, 1.8), P(1.8, 5, 1), P(1.25, 5, 1.25)
    s.path(f'M {a[0]:.1f} {a[1]:.1f} Q {m[0]:.1f} {m[1]:.1f} {b[0]:.1f} {b[1]:.1f} L {b2[0]:.1f} {b2[1]:.1f} Q {m2[0]:.1f} {m2[1]:.1f} {a2[0]:.1f} {a2[1]:.1f} Z', INK, 1.8, '#bfdbfe'), s.path(f'M {a[0]:.1f} {a[1]:.1f} Q {m[0]:.1f} {m[1]:.1f} {b[0]:.1f} {b[1]:.1f} L {P(1, 0, 1)[0]:.1f} {P(1, 0, 1)[1]:.1f} Z', 'none', 0, LEFT)
    for t, q, dx, dy in (('60', P(3, 0, 0), -16, 20), ('50', P(6, 2.5, 0), 20, 18), ('40', P(0, 0, 2), -20, 5)):
        s.t(q[0] + dx, q[1] + dy, t)
    s.t(330, 60, 'fillet R5', RED), s.line(300, 66, (m2[0] + a[0]) / 2 + 20, (m2[1] + a[1]) / 2 + 6, RED, 1.2), s.t(400, 110, 'hole 10', RED), s.line(372, 112, P(3.6, 2.5, 1)[0] + 8, P(3.6, 2.5, 1)[1] - 4, RED, 1.2)
    out(s, 'cadp-bracket')


# ------------------------------------------------------------------ 45 rendering
GR = 0


def ball(s, x, y, r, c0, c1, c2='#ffffff', spec=.9, name=None):
    """A lit ball: a gradient from light (top left) to dark."""
    global GR
    GR += 1
    s.add(f'<radialGradient id="b{GR}" cx="0.35" cy="0.3" r="0.8"><stop offset="0" stop-color="{c2}" stop-opacity="1"/><stop offset="{1 - spec:.2f}" stop-color="{c0}"/><stop offset="1" stop-color="{c1}"/></radialGradient>')
    s.add(f'<ellipse cx="{x + 5}" cy="{y + r}" rx="{r}" ry="{r * .22:.1f}" fill="#94a3b8" fill-opacity="0.45"/>'), s.circle(x, y, r, f'url(#b{GR})')
    if name:
        s.t(x, y + r + 32, name)


def lamp(s, x, y, k=1.0):
    s.circle(x, y, 12 * k, '#fde047', ORANGE)
    for a in range(0, 360, 45):
        s.line(x + 17 * k * cos(rad(a)), y + 17 * k * math.sin(rad(a)), x + 25 * k * cos(rad(a)), y + 25 * k * math.sin(rad(a)), ORANGE, 2)


def camera(s, x, y):
    s.rect(x - 20, y - 13, 32, 26, '#334155', INK, 1.5), s.poly([(x + 12, y - 5), (x + 24, y - 11), (x + 24, y + 11), (x + 12, y + 5)], '#64748b', INK, 1.4)


STEELS, OAK, PAINT = ('#f1f5f9', '#94a3b8', '#64748b'), ('#f3d9a4', '#c08a4a', '#96622c'), ('#fecaca', '#ef4444', '#b91c1c')


def render():
    s = S(720, 220, 'What a render needs')
    for i, t in enumerate(('1. model', '2. materials', '3. lights', '4. camera')):
        s.rect(10 + 116 * i, 40, 104, 110, '#f8fafc', GREY, 1.4), s.t(62 + 116 * i, 172, t)
    isometric(s, L, 24, 104, 8, 1.4, ('#e5e7eb', '#d1d5db', '#9ca3af')), ball(s, 158, 90, 17, '#c08a4a', '#7c4a1c'), ball(s, 200, 104, 17, '#cbd5e1', '#475569'), lamp(s, 294, 95), camera(s, 408, 95)
    s.arr(478, 95, 0, 40), s.rect(530, 20, 180, 150, '#e0f2fe', INK, 2), s.rect(530, 118, 180, 52, '#d6c3a5', INK, 1), s.add('<ellipse cx="628" cy="138" rx="62" ry="13" fill="#78716c" fill-opacity="0.4"/>'), isometric(s, L, 572, 104, 11, 1, OAK), s.t(620, 192, 'the render')
    out(s, 'ren-four')
    s = S(560, 220, 'Same mass, different look')
    isometric(s, L, 40, 120, 18, 2, STEELS), isometric(s, L, 320, 120, 18, 2, OAK), s.t(140, 226, 'steel, looks like steel'), s.t(420, 226, 'steel, looks like oak'), s.t(140, 250, 'mass: 157 g', GREEN), s.t(420, 250, 'mass: 157 g', GREEN)
    out(s, 'ren-two')
    rows('ren-ex1', 'The mass comes from the physical material', [('steel that looks like oak', 157, GREY, '157 g'), ('real oak', 15, ORANGE, '15 g')])
    s = S(700, 150, 'Five appearances')
    for i, (n, a, b, c, q) in enumerate((('plain', '#60a5fa', '#1d4ed8', '#93c5fd', .8), ('rough', '#b45309', '#7c2d12', '#c2703d', .5), ('shiny', '#94a3b8', '#1e293b', '#ffffff', .88), ('clear', '#e0f2fe', '#7dd3fc', '#ffffff', .5), ('wood', '#d6a15c', '#8a5a2b', '#f3d9a4', .8))):
        x = 70 + 136 * i
        ball(s, x, 60, 42, a, b, c, q, n)
        if n == 'wood':
            for d in (-24, -8, 8, 24):
                h = math.sqrt(40 ** 2 - d * d)
                s.path(f'M {x + d} {60 - h:.1f} Q {x + d * 1.5} 60 {x + d} {60 + h:.1f}', '#7c4a1c', 1.6)
        if n == 'rough':
            r = random.Random(4)
            for _ in range(46):
                a_, d = r.uniform(0, 6.28), 38 * math.sqrt(r.random())
                s.circle(x + d * cos(a_), 60 + d * math.sin(a_), 1.4, '#5b1f0a')
        if n == 'shiny':
            s.add(f'<ellipse cx="{x - 14}" cy="42" rx="9" ry="5" fill="#ffffff"/>'), s.path(f'M {x - 34} 74 Q {x} 96 {x + 34} 74', '#e2e8f0', 2)
        if n == 'clear':
            s.line(x - 60, 72, x + 60, 72, '#7dd3fc', 1), s.path(f'M {x - 38} 72 Q {x} 40 {x + 38} 72', BLUE, 1.6)
    out(s, 'ren-look')
    s = S(640, 250, "Lambert's cosine law")
    for i, a in enumerate((0, 60)):
        x, y = 150 + 330 * i, 190
        w = 40 / cos(rad(a))
        s.line(x - 120, y, x + 130, y, INK, 3), s.line(x - w, y, x + w, y, ORANGE, 7), s.line(x, y, x, 20, GREY, 1.4, '5 4')
        for d in (-1, 0, 1):
            q = (x + d * w, y)
            arrow(s, q[0] + 130 * math.sin(rad(a)), q[1] - 130 * cos(rad(a)), q[0], q[1] - 4, ORANGE, 2.2)
        s.t(x, y + 26, 'bright' if not a else 'twice the length: half as bright')
        if a:
            s.arc(x, y, 60, 90, 30, INK), s.t(x + 34, y - 66, '60°')
    s.t(150, 12, 'normal', GREY, 13)
    out(s, 'ren-lambert')
    s = S(620, 170, 'A roof at three angles')
    for i, (a, b) in enumerate(((30, 173), (60, 100), (90, 0))):
        g = int(60 + 180 * b / 200)
        x = 110 + 200 * i
        s.rect(x - 70, 96, 140, 30, f'#{g:02x}{g:02x}{int(g * .85):02x}', INK, 2), s.line(x, 96, x, 20, GREY, 1.2, '5 4')
        d = (math.sin(rad(a)), cos(rad(a)))
        arrow(s, x + 80 * d[0], 92 - 80 * d[1], x + 4 * d[0], 92 - 4 * d[1], ORANGE, 3), s.t(x, 154, f'{a}°: {b}')
    out(s, 'ren-ex2')
    s = S(620, 250, 'Following one ray backwards')
    s.line(20, 220, 600, 220, INK, 2.5), camera(s, 50, 110), s.rect(120, 60, 10, 100, '#bae6fd', BLUE, 1.4), s.t(125, 48, 'picture', BLUE, 13), ball(s, 330, 160, 56, '#f87171', '#991b1b', spec=.85), lamp(s, 240, 26, 1.1)
    p = (330 - 56 * cos(rad(38)), 160 - 56 * math.sin(rad(38)))
    s.t(50, 146, 'camera', GREY, 13), arrow(s, 78, 110, p[0] - 3, p[1], RED, 2.4), arrow(s, *p, 190, 217, RED, 2.4), arrow(s, 190, 217, 233, 58, ORANGE, 2.4)
    for i, (x, y) in enumerate(((180, 104), (256, 186), (198, 150)), 1):
        s.t(x, y, str(i), RED if i < 3 else ORANGE, 15)
    s.t(286, 32, 'lamp', ORANGE, 13)
    out(s, 'ren-ray')
    s = S(520, 170, 'Few pixels and many pixels')
    for x0, n in ((20, 10), (280, 44)):
        q = 200 / n
        for a in range(n):
            for b in range(int(n * .5)):
                if (b + .5) < n * .5 * (a + .5) / n:
                    s.rect(x0 + a * q, 120 - (b + 1) * q, q + .3, q + .3, BLUE)
    s.dim(20, 134, 220, 134, 'one inch: 10 dpi', 14), s.dim(280, 134, 480, 134, 'one inch: 44 dpi', 14)
    out(s, 'ren-dpi')
    s = S(480, 330, 'A print of 10 by 7.5 inches')
    s.rect(60, 20, 360, 270, '#bae6fd', INK, 2), s.poly([(60, 290), (60, 210), (160, 130), (230, 200), (310, 110), (420, 220), (420, 290)], '#86efac', INK, 1.4), lamp(s, 360, 70), s.dim(60, 306, 420, 306, '3000 pixels (10 inches)', 13), s.dim(44, 20, 44, 290, '2250', 6)
    out(s, 'ren-ex3')
    s = S(700, 210, 'Rays and noise')
    r = random.Random(2)
    for i, (n, lab) in enumerate(((1, '25 rays'), (.5, '100 rays: half'), (.25, '400 rays: a quarter'))):
        for a in range(26):
            for b in range(20):
                g = min(255, max(0, 150 + 70 * (a / 26) + r.gauss(0, 46 * n)))
                s.rect(16 + 230 * i + 8 * a, 14 + 8 * b, 8.3, 8.3, f'#{int(g):02x}{int(g):02x}{int(min(255, g * 1.05)):02x}')
        s.t(120 + 230 * i, 200, lab)
    out(s, 'ren-noise')
    rows('ren-ex4', 'Half the noise takes four times as long', [('100 rays per pixel', 30, BLUE, '30 seconds'), ('400 rays, half the noise', 120, ORANGE, '120 seconds')])
    s = S(700, 230, 'Three stages of a render')
    for i, t in enumerate(('1. grey model', '2. small, noisy test', '3. final picture')):
        x = 14 + 230 * i
        s.rect(x, 14, 210, 170, '#f1f5f9' if i == 0 else '#dbeafe', INK, 1.6)
        if i:
            s.rect(x, 120, 210, 64, '#d6c3a5', INK, 1), s.add(f'<ellipse cx="{x + 112}" cy="150" rx="82" ry="17" fill="#57534e" fill-opacity="0.4"/>')
        bracket(s, x + 34, 110, 13, ('#e5e7eb', '#d1d5db', '#9ca3af') if i == 0 else PAINT, 1.6 if i == 0 else .8)
        if i == 1:
            for _ in range(700):
                g = r.choice(('#000000', '#ffffff'))
                s.rect(x + r.uniform(1, 205), 14 + r.uniform(1, 165), 3, 3, g, opacity=.3)
        s.t(x + 105, 208, t)
    out(s, 'ren-steps')


# ------------------------------------------------------------------ 08 materials selection
def bucket(s, x, y, c):
    s.path(f'M {x - 42} {y} L {x - 30} {y + 84} A 30 7 0 0 0 {x + 30} {y + 84} L {x + 42} {y} Z', INK, 2, c), s.path(f'M {x - 42} {y} A 42 10 0 1 0 {x + 42} {y} A 42 10 0 1 0 {x - 42} {y} Z', INK, 2, '#ffffff'), s.path(f'M {x - 42} {y} Q {x} {y - 66} {x + 42} {y}', INK, 2)


def select():
    s = S(680, 270, 'Three buckets')
    for i, (n, c, g, b) in enumerate((('plastic', '#60a5fa', 'light, no rust', 'cracks in the sun'), ('steel', '#94a3b8', 'strong, cheap', 'heavy, rusts'), ('aluminium', '#e2e8f0', 'light, no rust', 'dents, dearer'))):
        x = 110 + 225 * i
        bucket(s, x, 60, c), s.t(x, 180, n, BLUE, 16), tick(s, x - 74, 206, True, .7), s.text(x - 58, 211, g, size=14, anchor='start'), tick(s, x - 74, 234, False, .7), s.text(x - 58, 239, b, size=14, anchor='start')
    out(s, 'sel-buckets')
    s = S(720, 230, 'The funnel of selection')
    s.poly([(20, 20), (560, 86), (560, 134), (20, 200)], '#eff6ff', BLUE, 2)
    r = random.Random(7)
    C = [BLUE, GREEN, ORANGE, RED, PURPLE, GREY]
    for i, n in enumerate((26, 9, 4, 2)):
        x = 80 + 130 * i
        h = 74 - 16 * i
        for j in range(n):
            s.circle(x + r.uniform(-40, 40) * (1 if i < 2 else .5), 110 + r.uniform(-1, 1) * h * .78 * (1 if n > 2 else .3), 6, C[j % 6])
    s.circle(630, 110, 15, GREEN, INK), tick(s, 630, 110, True, .7)
    for i, t in enumerate(('all materials', 'screen', 'rank', 'research')):
        s.t(80 + 130 * i, 224, t)
        if i:
            s.line(15 + 130 * i, 20 + 66 * (130 * i - 5) / 540, 15 + 130 * i, 200 - 66 * (130 * i - 5) / 540, GREY, 1.6, '6 4')
    s.t(630, 160, 'test, decide'), s.arr(566, 110, 0, 36)
    out(s, 'sel-steps')
    s = S(680, 230, 'One pan, two parts')
    s.path('M 60 110 L 80 160 L 250 160 L 270 110 Z', INK, 2.4, '#94a3b8'), s.rect(268, 112, 170, 20, '#1e293b', INK, 1.6)
    for x in (110, 165, 220):
        s.path(f'M {x - 9} 206 Q {x - 12} 184 {x} 172 Q {x + 12} 184 {x + 9} 206 Z', ORANGE, 1.5, '#fdba74')
    s.t(165, 40, 'pan: must carry heat', RED), s.t(165, 62, 'must not rust or crack', GREY, 13), s.line(165, 70, 165, 106, GREY, 1.2), s.t(440, 40, 'handle: must stop heat', BLUE), s.t(440, 62, 'must survive 120 °C, must not shatter', GREY, 13), s.line(400, 70, 370, 108, GREY, 1.2)
    out(s, 'sel-pan')
    s = S(600, 250, 'Screening four materials')
    for j, t in enumerate(('survives 120 °C', 'stops heat', "doesn't shatter")):
        s.t(230 + 135 * j, 30, t, BLUE, 13.5)
    data = (('aluminium', 200, 200, 0), ('polyethylene', 80, .4, 0), ('phenolic', 170, .2, 0), ('glass', 400, 1.1, 1))
    for i, (n, a, b, c) in enumerate(data):
        y = 66 + 46 * i
        ok = (a >= 120, b < 1, not c)
        s.rect(10, y - 22, 560, 42, '#dcfce7' if all(ok) else '#f8fafc', GREY, 1), s.text(24, y + 5, n, size=14.5, anchor='start', weight='700')
        for j, v in enumerate(ok):
            tick(s, 230 + 135 * j, y, v)
    assert [n for n, a, b, c in data if a >= 120 and b < 1 and not c] == ['phenolic']
    out(s, 'sel-ex1')
    s = S(680, 170, 'From volume to money')
    isometric(s, bar(0, 3, 0, 2, 0, 1), 20, 80, 26), s.t(76, 150, 'volume V'), s.arr(170, 80, 0, 70), s.t(205, 66, '× ρ', RED, 16)
    s.rect(280, 100, 130, 16, '#94a3b8', INK, 2), s.rect(300, 60, 90, 40, WOOD, INK, 2), s.t(345, 86, 'kg'), s.t(345, 150, 'mass ρV'), s.arr(430, 80, 0, 70), s.t(465, 66, '× p', RED, 16)
    for i in range(3):
        s.rect(530 + 8 * i, 60 + 8 * i, 100, 44, '#bbf7d0', GREEN, 1.8)
    s.t(596, 104, '₦', GREEN, 22), s.t(590, 150, 'cost ρVp')
    out(s, 'sel-cost')
    rows('sel-ex2', 'The same plate in two materials', [('steel (₦1,500 per kg)', 23550, GREY, '₦23,550'), ('aluminium (₦5,000 per kg)', 27000, BLUE, '₦27,000')])
    s = S(640, 240, 'Same load, thinner bar')
    for i, (n, q) in enumerate((('weak', 200), ('stronger', 400), ('strongest', 800))):
        x, w = 110 + 200 * i, 60 * math.sqrt(200 / q)
        s.line(x - 50, 20, x + 50, 20, INK, 4), s.rect(x - w / 2, 22, w, 110, '#94a3b8', INK, 2), s.block(x, 154, 84, 44, 'load F'), s.t(x, 204, n), s.t(x, 226, f'σ = {q} MPa', GREY, 13)
    out(s, 'sel-same')
    s = S(560, 230, 'Two tie bars')
    for i, (n, A, c, f) in enumerate((('mild steel', 400, '₦9,420', '#94a3b8'), ('strong steel', 150, '₦5,652', '#60a5fa'))):
        x, w = 140 + 260 * i, 6 * math.sqrt(A)
        s.rect(x - w / 2, 80 - w / 2, w, w, f, INK, 2), s.t(x, 172, f'{A} mm²'), s.t(x, 196, n, GREY), s.t(x, 222, c, GREEN, 17)
    out(s, 'sel-ex3')
    s = S(600, 330, 'The iceberg of cost')
    s.rect(10, 110, 580, 210, '#bae6fd', 'none'), s.poly([(230, 110), (260, 60), (300, 30), (350, 66), (380, 110)], '#ffffff', INK, 2), s.poly([(230, 110), (380, 110), (470, 170), (440, 260), (310, 306), (170, 262), (130, 170)], '#e0f2fe', INK, 2), s.line(10, 110, 590, 110, BLUE, 2.4), s.t(306, 92, 'price', size=15)
    for t, y in (('repairs', 150), ('painting', 180), ('stoppages', 210), ('fuel and power', 240), ('disposal', 270)):
        s.t(300, y, t, '#1e3a8a', 15)
    out(s, 'sel-iceberg')
    s = S(640, 330, 'Money spent over 20 years')
    from mechanics_kit import Plot
    s.t(310, 298, 'years', GREY, 13)
    p = Plot(s, (90, 30, 440, 230), (0, 20), (0, 480), (4, 8, 12, 16, 20), (100, 200, 300, 400))
    m = [(0, 0), (0, 200)]
    for y in (4, 8, 12, 16):
        m += [(y, m[-1][1]), (y, m[-1][1] + 60)]
    m += [(20, m[-1][1]), (20, m[-1][1] - 20)]
    assert m[-1][1] == 420
    for q, c in ((m, GREY), ([(0, 0), (0, 420), (20, 420), (20, 340)], BLUE)):
        s.path('M ' + ' L '.join('%.1f %.1f' % p.P(*v) for v in q), c, 3.2)
    s.t(p.P(6, 420)[0], p.P(0, 420)[1] - 8, 'stainless steel', BLUE), s.t(p.P(6.6, 0)[0], p.P(0, 210)[1], 'mild steel', GREY), s.t(p.P(20, 0)[0] + 8, p.P(0, 440)[1] + 2, '₦420,000', GREY, 13.5, 'start'), s.t(p.P(20, 0)[0] + 8, p.P(0, 340)[1] + 5, '₦340,000', BLUE, 13.5, 'start'), s.t(90, 16, '₦ thousand', INK, 13)
    out(s, 'sel-ex4')
    s = S(640, 220, 'Three weighted scores')
    for i, (n, m) in enumerate((('plastic', (9, 9, 3)), ('aluminium', (5, 8, 9)), ('steel', (8, 3, 7)))):
        x, y = 120, 20 + 50 * i
        s.t(108, y + 22, n, anchor='end')
        for w, v, c in zip((.5, .3, .2), m, (BLUE, GREEN, ORANGE)):
            s.rect(x, y, w * v * 52, 32, c, '#ffffff', 1), s.t(x + w * v * 26, y + 22, f'{w * v:g}', '#ffffff', 13)
            x += w * v * 52
        s.t(x + 12, y + 22, f'{sum(a * b for a, b in zip((.5, .3, .2), m)):.1f}', INK, 16, 'start')
    for i, (t, c) in enumerate((('cost', BLUE), ('lightness', GREEN), ('life', ORANGE))):
        s.rect(130 + 130 * i, 180, 16, 16, c), s.text(152 + 130 * i, 193, t, size=14, anchor='start')
    out(s, 'sel-ex5')


if __name__ == '__main__':
    check()
    cad(), render(), select()
    print(f'{P1.SEEN} answers found in the lessons')
