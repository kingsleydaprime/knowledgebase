"""Check every number and mark in the three GEG 124 mock exams, then draw their pictures.

    python3 scripts/diagrams/geg124_mocks.py

Run from the vault root. Papers: old-unilag-systems-engineering/100l/geg-124-mock-exam-1.md to -3.md. Every answer is
worked out here on its own, then looked for in the solution. Output: rigid-body-dynamics/images/geg124-*.svg.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ssg141_mocks as base  # noqa: E402
from calculus_117 import travelled  # noqa: E402
from mechanics_124 import G, fall, hit, mean, save  # noqa: E402
from mechanics_kit import BLUE, GREEN, GREY, INK, ORANGE, RED, SKY, Pic, area, arrow, at, deg, near, sqrt  # noqa: E402
from ssg141_mocks import has  # noqa: E402

TOPICS = ('01-kinematics-of-a-particle-', '02-kinetics-of-a-particle/01', '02-kinetics-of-a-particle/02', '03-energy-and-momentum-methods/01',
          '03-energy-and-momentum-methods/02', '04-impulsive-motion', '11-systems-of-particles', '12-rotation-about-a-fixed-axis-and-plane-motion/01',
          '12-rotation-about-a-fixed-axis-and-plane-motion/02')


def paper(n):
    t = open(f'old-unilag-systems-engineering/100l/geg-124-mock-exam-{n}.md').read()
    assert '02-kinematics-of-a-particle-2|' in t
    return base.paper(n, 'geg-124', [x for x in TOPICS if x[:3] != '01-'])


def mock1():
    p = paper(1)
    s = lambda t: t ** 3 - 6 * t * t + 9 * t  # noqa: E731
    near(travelled(s, 0, 4), 12, 1e-3)
    assert [s(t) for t in (0, 1, 3, 4)] == [0, 4, 0, 4]
    has(p['1a'], 't = 1 s', 't = 3 s', '12 m')
    near(26 * 5 / 13, 10), near(math.hypot(24, 10 - 15), 24.5, 1e-3)
    has(p['1b'], 't = 2 s', '48 m', '5 m', '24.5')
    a = (40 - .25 * 60) / 10
    assert a == 2.5 and 4 * (G - a) == 30
    has(p['2a'], '2.5 m/s', '30 N')
    assert f'{deg(math.atan(225 / 900)):.1f}' == '14.0'
    has(p['2b'], '14.0°', '0.25')
    assert 60 - 25 == 35 and f'{sqrt(60):.2f}' == '7.75'
    has(p['3a'], '35 J', '7 N', '7.75')
    assert 30000 / 600 == 50 and (30000 / 20 - 600) / 900 == 1
    has(p['3b'], '50 m/s', '1 m/s')
    assert hit(3, 5, 2, -5, .5) == (-1, 4, 45)
    has(p['4a'], '-1 m/s', '4 m/s', '45 J')
    near(sqrt(1.8 / 3.2), .75), near(.5 * (sqrt(64) + sqrt(36)), 7), near(7 / .02, 350)
    has(p['4b'], '0.75', '7 N s', '350 N')
    assert (mean((2, 0), (3, 0), (5, 4)), mean((2, 5), (3, 0), (5, 0))) == (2, 1) and 30 / 10 == 3
    has(p['5a'], '(2, 1)', '3 m/s', 'equal and opposite pairs')
    assert 2 / .25 == 8 and .5 * 6 * 4 == 12 and .5 * 1.5 * 64 == 48
    has(p['5b'], '8 rad/s', '12 J', '48 J', '36 J of work')
    w = 600 * 2 * math.pi / 60
    assert f'{w / 10:.2f}' == '6.28' and f'{4 * w / 10:.1f}' == '25.1' and f'{2 * w * w:.0f}' == '7896'
    has(p['6a'], '6.28', '25.1', '7896 J')
    assert f'{sqrt(2 * 6 / (G / 3)):.2f}' == '1.90'
    has(p['6b'], r'\tfrac23g\sin\theta', '1.90 s')


def mock2():
    p = paper(2)
    assert math.hypot(6, 8) == 10 and f'{deg(math.atan(6 / 8)):.1f}' == '36.9'
    has(p['1a'], '10 m/s', '36.9°', 'forwards')
    x, y, h = (lambda t: 3 * t), (lambda t: t * t), 1e-4
    v = lambda t: math.hypot(x(t + h) - x(t - h), y(t + h) - y(t - h)) / 2 / h  # noqa: E731
    near(v(2), 5), near((v(2 + 1e-3) - v(2 - 1e-3)) / 2e-3, 1.6, 1e-4), near(sqrt(4 - 2.56), 1.2)
    assert f'{25 / 1.2:.1f}' == '20.8'
    has(p['1b'], '5 m/s', '2 m/s', '1.6', '1.2', '20.8 m')
    has(p['2a'], 50 * 12, 50 * 8, 500 * 12)
    s = fall(lambda v: G - .25 * v, t1=4)[2]
    near(s, 40 * (1 - math.exp(-1)), 1e-3)
    assert f'{s:.1f}' == '25.3'
    has(p['2b'], '10 - 0.25v', '40 m/s', '25.3')
    near(.5 * 500 * .04, 10), near(sqrt((10 - .2) / .05), 14)
    has(p['3a'], '10 J', '14 m/s', '10 m')
    assert 1200 * G * 15 / 300 == 600 and 600 / .75 == 800
    has(p['3b'], '600 W', '800 W')
    assert hit(.05, 320, 3.95, 0, 0)[::2] == (4, 2528) and 32 / 16 == 2
    has(p['4a'], '4 m/s', '2528 J', '2 m')
    assert hit(1, 6, 1, 0, 2 / 3)[:2] == (1, 5) and f'{deg(math.atan(4)):.1f}' == '76.0'
    has(p['4b'], '(1, 4)', '(5, 0)', '76.0°')
    assert hit(3, 5, 2, -5, 0) == (1, 1, 60) and .5 * 25 * 5 == 62.5
    has(p['5a'], '1 m/s', '2.5 J', '60 J', 'stick together')
    assert 2 + 4 * .25 == 3 == 9 / 3
    has(p['5b'], '3 rad/s', '6 rad/s', '18 kg m')
    w = sqrt(3 * G / .3)
    near(w, 10), near(2 * w * w * .15 + 20, 50)
    has(p['6a'], '10 rad/s', '3 m/s', '50 N')
    h = 1e-6
    near((6 - sqrt(42.25 - (2.5 + 1.2 * h) ** 2)) / h, .5, 1e-4)
    has(p['6b'], '0.2 rad/s', '0.5 m/s')


def mock3():
    p = paper(3)
    v = lambda t: 12 * t - 3 * t * t  # noqa: E731
    near(area(v, 0, 4), 32)
    assert v(2) == 12 and v(4) == 0
    has(p['1a'], '12t - 3t^2', '12 m/s', 't = 4 s', '32 m')
    assert f'{math.hypot(4, 9):.2f}' == '9.85' and f'{deg(math.atan(9 / 4)):.1f}' == '66.0'
    has(p['1b'], '9.85', '66.0°')
    near((100 - 60 - .25 * 80) / 10, 2), near(16 / 2 / 8, 1)
    has(p['2a'], '2 m/s', '1 m')
    near(3 / .8, 3.75), near(3.75 * .6 * .6 / .3, 4.5)
    assert f'{sqrt(4.5):.2f}' == '2.12' and f'{2 * math.pi * .6 / sqrt(4.5):.2f}' == '1.78'
    has(p['2b'], '3.75 N', '2.12', '1.78 s')
    near(sqrt(2 * G * 1.8), 6), near(1.8 / .5, 3.6)
    has(p['3a'], '6 m/s', '3.6 m')
    assert .02 * 400 / 4 == 2 and 4 * 2 / .1 == 80 and 40 * 20 == 800
    has(p['3b'], '2 m/s', '80 N', '800 N')
    a, b, _ = hit(1, 6, 2, 0, .5)
    assert (a, b) == (0, 3) and hit(2, -2 / 3 * b, 1, a, .5)[:2] == (-1, -2)
    has(p['4a'], '3 m/s', '-1 m/s', '-2 m/s')
    assert f'{math.hypot(12, 3):.1f}' == '12.4' and f'{deg(math.atan(.25)):.1f}' == '14.0'
    near(.1 * (169 - 153), 1.6)
    has(p['4b'], '12.4', '14.0°', '1.6 J')
    assert 80 * (3 - 1) == 160 * 1
    has(p['5a'], '1 m')
    assert 20 / 10 == 2 and 20 * .5 / 2.5 == 4 and 2 + 4 * .5 == 4
    has(p['5b'], '2 m/s', '4 rad/s', '4 m/s')
    a = 20 / (8 + .5 * 4)
    assert a == 2 and 5 * (G - a) == 40 and 3 * (G + a) == 36
    has(p['6a'], '2 m/s', '40 N', '36 N')
    near(.7 * 2 * 49, 68.6), near(68.6 / 20, 3.43), near(49 / 20, 2.45)
    has(p['6b'], '68.6 J', '3.43 m', '2.45 m')


def draw():
    s = Pic(560, 345, 'A block pulled across a table')
    s.poly([(30, 170), (400, 170), (400, 190), (30, 190)], '#e5e7eb'), s.line(60, 190, 60, 320, INK, 3), s.line(370, 190, 370, 320, INK, 3)
    s.ball(415, 150, 17, None, '#e5e7eb'), s.circle(415, 150, 3, INK), s.block(200, 142, 80, 54, '6 kg'), s.rope((240, 133), (415, 133)), s.rope((432, 150), (432, 225)), s.block(432, 248, 56, 46, '4 kg')
    s.arr(200, 170, 270, 80, '60 N', RED), s.arr(200, 115, 90, 70, 'N', GREEN), s.arr(242, 133, 0, 80, None, BLUE), s.t(290, 122, 'T', BLUE), s.arr(160, 160, 180, 70, 'friction', ORANGE), s.arr(432, 271, 270, 36, '40 N', RED), s.arr(438, 224, 90, 45, 'T', BLUE, side=-12)
    save(s, 'geg124-m1-table.svg')
    s = Pic(520, 270, 'A cylinder on a slope')
    f = s.slope(480, 230, 380, math.tan(math.pi / 6), '30°')
    c = f(230, 40)
    s.ball(*c, 40), s.circle(*c, 4, INK), s.t(c[0] - 12, c[1] - 8, 'G'), s.arr(*c, 270, 90, 'mg', RED), s.arr(*f(230, 0), 150, 70, None, ORANGE), s.t(*f(280, 18), 'F', ORANGE), s.arr(*f(230, 0), 60, 100, None, GREEN), s.t(*f(210, 100), 'N', GREEN)
    save(s, 'geg124-m1-roll.svg')
    s = Pic(440, 290, 'Walking in the rain')
    s.arr(280, 40, 270, 197, None, BLUE), s.t(292, 150, '8: the rain', BLUE, anchor='start'), arrow(s, 280, 240, 130, 240, GREEN), s.t(205, 264, '6: walking, turned round', GREEN, 13), arrow(s, 280, 40, 133, 236, RED), s.t(185, 130, '10', RED, anchor='end'), s.arc(280, 40, 60, 233.13, 270, INK), s.t(254, 122, '36.9°', size=12.5)
    save(s, 'geg124-m2-rain.svg')
    s = Pic(600, 290, 'A slanted hit')
    k = 20
    for x, t in ((130, 'before'), (400, 'after')):
        s.line(x - 60, 170, x + 170, 170, GREY, 1.3, '6 5'), s.t(x + 30, 28, t), s.ball(x, 170, 20, 'A'), s.ball(x + 40, 170, 20, 'B', SKY)
    arrow(s, 130 - 17 - 5 * k, 170 + 12 + 5 * k * 2 / 3, 130 - 17, 170 + 12, GREEN, 3), s.t(70, 262, '(6, 4)', GREEN), s.arr(461, 170, 0, 5 * k, '(5, 0)', RED, side=16), arrow(s, 405, 150, 405 + k, 150 - 4 * k, GREEN, 3), s.t(432, 74, '(1, 4)', GREEN, anchor='start')
    save(s, 'geg124-m2-oblique.svg')
    s = Pic(400, 350, 'A ladder and its instantaneous centre')
    k, x, y = 42, 110, 300
    s.wall(x, 20, y), s.ground(x, 370, y), s.line(x + 5, y - 6 * k, x + 2.5 * k, y - 5, '#b45309', 6), s.line(x, y - 6 * k, x + 2.5 * k, y - 6 * k, GREY, 1.6, '6 5'), s.line(x + 2.5 * k, y - 6 * k, x + 2.5 * k, y, GREY, 1.6, '6 5')
    s.circle(x + 2.5 * k, y - 6 * k, 6, RED), s.t(x + 2.5 * k + 14, y - 6 * k - 4, 'C', RED), s.arr(x + 2.5 * k + 4, y - 8, 0, 65, None, GREEN), s.t(x + 2.5 * k + 45, y - 18, '1.2 m/s', GREEN), s.t(x + 1.25 * k, y - 6 * k - 9, '2.5 m', BLUE), s.t(x + 2.5 * k + 9, y - 3 * k, '6 m', BLUE, anchor='start'), s.t(x + 1.5 * k, y - 3.5 * k, '6.5 m', '#b45309', anchor='start'), s.arr(x + 6, y - 6 * k, 270, 50, None, GREEN)
    save(s, 'geg124-m2-ladder.svg')
    s = Pic(540, 350, 'Up the ramp')
    f = s.slope(500, 300, 340, .75)
    a = deg(math.atan(.75))
    c = f(230, 24)
    s.block(*c, 70, 48, None, -a), s.arr(*f(265, 24), 180 - a, 80, None, BLUE), s.t(*f(310, 44), '100 N', BLUE), s.arr(*c, 270, 100, '100 N', RED), s.arr(*f(230, 48), 90 - a, 70, 'N = 80 N', GREEN), s.arr(*f(195, 6), -a, 50, None, ORANGE), s.t(*f(140, 26), '20 N', ORANGE)
    save(s, 'geg124-m3-ramp.svg')
    s = Pic(600, 400, 'Hit, bounce, hit again')
    s.wall(540, 20, 385, False)
    for k, (t, xa, va, xb, vb) in enumerate((('start', 130, 6, 280, 0), ('first hit', 280, 0, 330, 3), ('off the wall', 280, 0, 480, -2), ('second hit', 200, -2, 330, -1))):
        y = 70 + 95 * k
        s.line(90, y + 18, 540, y + 18, INK, 1.6), s.t(12, y, t, GREY, 13, 'start')
        for x, v, n, r, c in ((xa, va, 'A', 14, '#fde68a'), (xb, vb, 'B', 18, SKY)):
            s.ball(x, y + 18 - r, r, n, c, size=12.5)
            if v:
                q = 1 if v > 0 else -1
                s.arr(x + q * (r + 3), y + 18 - r, 0 if v > 0 else 180, 14 + 9 * abs(v), str(abs(v)), RED)
            else:
                s.t(x, y - 24, 'at rest', GREY, 12)
    save(s, 'geg124-m3-wall.svg')
    s = Pic(560, 260, 'Walking on a boat')
    k = 60
    for y, x0, m in ((100, 220, 0), (225, 220 - k, 3)):
        s.path(f'M {x0 - 10} {y - 25} L {x0 + 3.6 * k} {y - 25} L {x0 + 3.2 * k} {y} L {x0 + 14} {y} Z', INK, 2, '#fde68a'), s.line(30, y - 6, 530, y - 6, '#60a5fa', 3)
        x = x0 + m * k + 8
        s.ball(x, y - 78, 9), s.line(x, y - 69, x, y - 42, INK, 4), s.line(x, y - 42, x - 7, y - 25, INK, 4), s.line(x, y - 42, x + 7, y - 25, INK, 4)
    s.t(40, 60, 'before', GREY, 13, 'start'), s.t(40, 185, 'after', GREY, 13, 'start')
    g = mean((80, 228), (160, 220 + 1.7 * k))
    near(g, mean((80, 160 + 3 * k + 8), (160, 160 + 1.7 * k)))
    s.line(g, 20, g, 245, ORANGE, 1.8, '6 5'), s.t(g + 8, 30, 'G stays here', ORANGE, 13, 'start'), s.t(120, 218, '← 1 m', RED, 13)
    save(s, 'geg124-m3-boat.svg')


if __name__ == '__main__':
    mock1(), mock2(), mock3()
    draw()
    print(f'GEG 124 mocks: {base.FOUND} answers found, every mark adds up')
