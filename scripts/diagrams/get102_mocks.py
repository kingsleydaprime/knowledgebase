"""Check every number and mark in the three GET 102 mock exams, then draw their pictures.

    python3 scripts/diagrams/get102_mocks.py

Run from the vault root. Papers: unilag-ccmas-systems-engineering/100l/get-102-mock-exam-1.md to -3.md. Every answer is worked
out here on its own, then looked for in the solution. Output: engineering-drawing-and-workshop-practice/images/g102-*.svg.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ssg141_mocks as base  # noqa: E402
from drawing_kit import (BLUE, C30, GREEN, GREY, INK, ORANGE, RED, SKY, TOP, LEFT, RIGHT, Pic, at, bar, hatch, iso, isometric, near, rad, sqrt,  # noqa: E402
                         symbol, view, volume)
from engineering_drawing import S, boxed, bush, cl, cube_lines, curve, out, sector, views3  # noqa: E402
from ssg141_mocks import has  # noqa: E402

pi, cos, sin = math.pi, math.cos, math.sin
TOPICS = ('40-design', '01-freehand', '16-orth', '23-eng', '02-iso', '03-sect', '04-conic', '05-dev', '06-sheet', '20-cad', '21-cad', '45-ren', '08-mat')
A = bar(0, 6, 0, 4, 0, 1) | bar(0, 6, 3, 4, 1, 4) | bar(2, 4, 1, 3, 1, 2)
B = bar(0, 2, 0, 3, 0, 4) | bar(2, 4, 0, 3, 0, 2) | bar(4, 6, 0, 3, 0, 1)
C = (bar(0, 5, 0, 4, 0, 2) | bar(0, 2, 0, 4, 2, 4)) - bar(3, 5, 1, 3, 0, 2)


def paper(n):
    return base.paper(n, 'get-102', TOPICS, 'unilag-ccmas')


def m1():
    p = paper(1)
    near(120 / 3000 * 1800, 72), near(math.hypot(40, 40), 56.6, .05), near(.7 * 56.57, 39.6, .05), has(p['1b'], '72', '39.6')
    lines = lambda s, w: {tuple(q) for q in view(s, w)[2]}  # noqa: E731
    assert ('solid', 0, 3, 6, 3) in lines(A, 'top') and not any(q[0] == 'dashed' for q in lines(A, 'right'))
    near(.816 * 80, 65.3, .05), near(.816 * 50, 40.8, .05), near(.816 * 40, 32.6, .05), near(50 * C30, 43.3, .05), near(50 * C30 / 3, 14.4, .05)
    has(p['2b'], '65.3', '40.8', '32.6', '43.3', '14.4')
    assert 2 * (15 * 20 + 25 * 40) == 2600
    has(p['3a'], '2600 mm^2')
    near(30 * sin(rad(60)), 26, .05), near(sqrt(2500 - 900), 40), has(p['3b'], '25 mm', '26.0 mm', '40 mm')
    near(math.hypot(50, 120), 130), near(50 / 130 * 360, 138.5, .05), near(130 * rad(50 / 130 * 360), 2 * pi * 50, 1e-6), near(pi * 100 + 10, 324.2, .05)
    has(p['4a'], '130 mm', '138.5°', '324.2')
    near(pi * 30 * 3 * 300 / 1000, 84.8, .05), near(pi / 2 * 4.8, 7.54, .005), near(88 + 7.54, 95.5, .05), has(p['4b'], '84.8 kN', '7.54 mm', '95.5')
    has(p['5a'], '2.5'), near(4800 / 50, 96), has(p['5b'], '96 mm')
    a, b = 40000 / 160e6, 40000 / 100e6
    near(a, 2.5e-4), near(b, 4e-4), near(7850 * a * 1.5 * 1500, 4416, .5), near(2700 * b * 1.5 * 5000, 8100, 1e-6), near(7850 * a * 1.5, 2.94, .005), near(2700 * b * 1.5, 1.62, .005)
    has(p['6a'], '₦4416', '₦8100'), near(240 * cos(rad(45)), 170, .5), near(152.4 / 25.4 * 300, 1800), has(p['6b'], '170', '1800')


def m2():
    p = paper(2)
    has(p['1a'], '120', '50', '40')
    assert 30 + 4 * 6 - 2 == 52 and 45 - 5 == 40
    has(p['1b'], '₦52000', '₦40000')
    got = [tuple(q) for q in view(B, 'left')[2] if q[0] == 'dashed']
    assert sorted(got) == [('dashed', 0, 1, 3, 1), ('dashed', 0, 2, 3, 2)], got
    assert (20 + 25 + 15) * 25 == 1500
    has(p['2b'], '1500 mm^2')
    near(math.hypot(80, 60), 100), near(80 * C30, 69.3, .05), near(math.hypot(80 * C30, 100), 121.7, .05), has(p['3a'], '100', '121.7 mm')
    assert [48 * (x / 80) ** 2 for x in (20, 40, 60, 80)] == [3, 12, 27, 48]
    has(p['3b'], '3 mm', '12', '27', '48')
    for a, h in zip(range(0, 181, 30), (110, 104.6, 90, 70, 50, 35.4, 30)):
        near(70 + 40 * cos(rad(a)), h, .05), has(p['4b'], f'{h:g}')
    near(pi * 80 / 12, 20.9, .05), has(p['4b'], '20.9')
    near(2e6 * 200 / 8e6, 50), has(p['5a'], '50 seconds', '200'), has(p['6a'], '50 mm'), near(240 / 96, 2.5), has(p['6b'], '2.5')


def m3():
    p = paper(3)
    assert volume(C, 1) == 48
    has(p['1a'], '48 cm^3')
    for e, f in ((.5, 20), (1, 30), (2, 40)):
        near(60 * e / (1 + e), f), near(f / (60 - f), e), has(p['2a'], str(f))
    near(math.hypot(20, 21), 29), near(29 * 70 / 20, 101.5), near(70 / 101.5 * 360, 248.3, .05), near((101.5 - 29) * rad(70 / 101.5 * 360), 2 * pi * 50, 1e-6)
    has(p['2b'], '29 mm', '101.5 mm', '72.5', '248.3°'), has(p['3a'], '3000 mm^2')
    assert 260 * 180 - 4 * 900 == 43200
    near(4 * pi * 10 * 1.5 * 280 / 1000, 52.8, .05), has(p['3b'], '260', '180', '43200 mm^2', '52.8 kN')
    for m, t in (((8, 6, 7), 7), ((5, 9, 8), 7.2), ((9, 4, 5), 6.2)):
        near(sum(a * b for a, b in zip((.4, .4, .2), m)), t), has(p['4a'], f'{t:.1f}')
    near(2.7 * 12, 32.4), near(50.8 / 25.4 * 600, 1200), has(p['4b'], '32.4', '1200'), has(p['5b'], '1:50')
    near(80 * C30, 69.3, .05), near(80 * C30 / 3, 23.1, .05), has(p['6b'], '69.3 mm', '23.1 mm')


def draw():
    for n, s_ in ((1, A), (2, B), (3, C)):
        s = S(400, 300, f'The object of mock {n}')
        isometric(s, s_, 40, 180, 28, 2.4), out(s, f'g102-{n}-iso')
        s = S(500, 330, f'The views of mock {n}')
        views3(s, s_, 70, 40 if n == 2 else 180, 26, n == 2, 44), symbol(s, 380, 230 if n == 2 else 70, 44, 1 if n == 2 else 3), out(s, f'g102-{n}-views')
    s = S(440, 300, 'A bush in full section')
    bush(s, 220, 40, 3.4, 40, 60, 15, 20, 25), out(s, 'g102-1-bush')
    s = S(640, 300, 'The patterns of a hood and its chimney')
    a0, a1 = sector(s, 170, 20, 130, 138.5, 1.4)
    s.t(170, 90, '138.5°'), s.t(*[v + w for v, w in zip(at(170, 20, a1, 120), (26, -6))], '130 mm', RED), s.rect(370, 60, 243, 150, SKY, INK, 2.4), s.dim(370, 226, 613, 226, '324.2 mm', 13), s.t(490, 140, '200 mm high'), out(s, 'g102-1-hood')
    s = S(560, 160, 'A plate with two holes in section')
    k = 4
    for a, b in ((0, 20), (40, 65), (105, 120)):
        hatch(s, [(30 + a * k, 20), (30 + b * k, 20), (30 + b * k, 95), (30 + a * k, 95)]), s.dim(30 + a * k, 110, 30 + b * k, 110, str(b - a), 13, BLUE)
    for a, b in ((20, 40), (65, 105)):
        s.line(30 + a * k, 20, 30 + b * k, 20, INK, 2.4), s.line(30 + a * k, 95, 30 + b * k, 95, INK, 2.4), cl(s, 30 + (a + b) / 2 * k, 8, 30 + (a + b) / 2 * k, 106)
    out(s, 'g102-2-plate')
    s = S(460, 320, 'A ramp in its box')
    P = iso(40, 160, 28)
    s.poly([P(0, 0, 6), P(8, 0, 0), P(8, 5, 0), P(0, 5, 6)], TOP), s.poly([P(0, 0, 0), P(8, 0, 0), P(0, 0, 6)], LEFT), cube_lines(s, P, 8, 5, 6)
    for t, q, dx, dy in (('80', P(4, 0, 0), -18, 20), ('50', P(8, 2.5, 0), 20, 18), ('60', P(0, 0, 3), -18, 5)):
        s.t(q[0] + dx, q[1] + dy, t)
    out(s, 'g102-2-ramp')
    s = S(560, 220, 'A parabolic arch')
    x, y, k = 270, 36, 2.8
    curve(s, [(x + 80 * k * i / 30, y + 48 * k * (i / 30) ** 2) for i in range(-30, 31)]), s.line(x - 224, y + 48 * k, x + 224, y + 48 * k, INK, 2), s.line(x, y, x + 236, y, GREY, 1.2, '6 4')
    for u, d in ((20, 3), (40, 12), (60, 27), (80, 48)):
        s.line(x + u * k, y, x + u * k, y + d * k, RED, 2), s.t(x + u * k + 6, y + d * k / 2 + (5 if d > 3 else 18), str(d), RED, 14, 'start'), s.t(x + u * k, y - 8, str(u), GREY, 13)
    out(s, 'g102-2-arch')
    s = S(700, 330, 'The pattern of a slanted pipe')
    k, g = 2.4, pi * 80 / 12
    h = lambda a: 70 + 40 * cos(rad(a - 180))  # noqa: E731
    s.poly([(40, 300)] + [(40 + g * i / 5 * k, 300 - h(6 * i) * k) for i in range(61)] + [(40 + 12 * g * k, 300)], SKY, INK, 2.4)
    for i in range(13):
        s.line(40 + g * i * k, 300, 40 + g * i * k, 300 - h(30 * i) * k, GREY, 1), s.t(40 + g * i * k, 291 - h(30 * i) * k, f'{round(h(30 * i), 1):g}', GREY, 12.5)
    for x in (40, 40 + 12 * g * k):
        s.line(x, 300, x, 300 - 30 * k, RED, 4)
    s.t(40 + 6 * g * k, 324, 'red: the seam', RED), out(s, 'g102-2-pipe')
    s = S(560, 140, 'Three vertices')
    s.line(50, 20, 50, 100, INK, 2.6), s.line(50, 60, 540, 60, GREY, 1.2), s.circle(530, 60, 6, RED), s.t(530, 90, 'F', RED), s.t(50, 122, 'directrix', size=13)
    for f, c, t in ((20, GREEN, 'e = 0.5'), (30, BLUE, 'e = 1'), (40, ORANGE, 'e = 2')):
        s.circle(530 - 8 * f, 60, 6, c), s.t(530 - 8 * f, 42, str(f), c, 15), s.t(530 - 8 * f, 88, t, c, 13)
    out(s, 'g102-3-vertex')
    s = S(420, 400, 'The pattern of a bucket')
    a0, a1 = sector(s, 210, 170, 101.5, 70 / 101.5 * 360, 1.5, 270, 72.5)
    for a, r, t in ((a1, 72.5, '72.5'), (a0, 101.5, '101.5')):
        s.line(210, 170, *at(210, 170, a, r * 1.5), RED, 1.6, '6 4')
    s.t(258, 118, '72.5', RED), s.t(196, 112, '101.5', RED), s.arc(210, 170, 26, a0, a1, INK, 2), s.t(210, 216, '248.3°'), out(s, 'g102-3-bucket')
    s = S(560, 380, 'The blank of a tray')
    k, x, y = 1.7, 40, 20
    s.poly([(x + a * k, y + b * k) for a, b in ((30, 0), (230, 0), (230, 30), (260, 30), (260, 150), (230, 150), (230, 180), (30, 180), (30, 150), (0, 150), (0, 30), (30, 30))], SKY, INK, 2.4), s.rect(x + 30 * k, y + 30 * k, 200 * k, 120 * k, 'none', RED, 1.6)
    boxed(s, x, y, 260 * k, 180 * k), s.t(x + 130 * k, y + 94 * k, 'base 200 × 120'), s.t(x + 130 * k, y + 18 * k, 'wall 30', GREY, 13), s.dim(x, y + 194 * k, x + 260 * k, y + 194 * k, '260 mm', 13), s.dim(x + 272 * k, y, x + 272 * k, y + 180 * k, '180 mm', -10), out(s, 'g102-3-tray')


if __name__ == '__main__':
    m1(), m2(), m3(), draw()
    print(f'{base.FOUND} answers found in the papers')
