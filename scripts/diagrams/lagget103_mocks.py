"""Check every number and mark in the three LAG-GET 103 mock exams, then draw their pictures.

    python3 scripts/diagrams/lagget103_mocks.py

Run from the vault root. Papers: unilag-ccmas-systems-engineering/100l/lag-get-103-mock-exam-1.md to -3.md. Every answer is
worked out here on its own, then looked for in the solution. Output: mathematics/images/lg103-*.svg.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ssg141_mocks as base  # noqa: E402
from applied_103 import d, dot, swing  # noqa: E402
from conics_103 import TAU, Conic, ell, grid, hyp, ln, par, parab, right  # noqa: E402
from mechanics_124 import fall, hit  # noqa: E402
from mechanics_kit import BLUE, GREEN, GREY, INK, ORANGE, RED, SKY, Pic, Plot, area, arrow, deg, near, sqrt  # noqa: E402
from ssg141_mocks import has  # noqa: E402

TOPICS = ('05-direction-cosines', '01-vector-spaces', '03-vectors-3', '01-vector-functions', '01-coordinate-geometry', '01-conic-sections-1',
          '02-conic-sections-2', '03-conic-sections-3', '01-kinematics-of-a-particle/', '02-kinetics-of-a-particle/', '13-simple-harmonic-motion',
          '17-the-elastic-string', '04-impulsive-motion')
G = 10


def cross(a, b):
    return a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]


def det(a, b, c):
    return dot(a, cross(b, c))


def ang(a, b):
    return f'{deg(math.acos(dot(a, b) / math.hypot(*a) / math.hypot(*b))):.1f}'


def f3(v):
    return f'{float(f"{v:.3g}"):g}'


def drop(m, l, lam):
    """A jump on an elastic rope, stepped through time: lowest point, greatest speed, and the pull upwards at the bottom."""
    a = lambda y: G - max(0, lam * (y - l) / l) / m  # noqa: E731
    _, y, _, top = swing(a, 0, stop=lambda t, x, v: t > .1 and v <= 0)
    return y, top, -a(y)


def paper(n):
    return base.paper(n, 'lag-get-103', TOPICS, 'unilag-ccmas')


def mock1():
    p = paper(1)
    a = (2, 6, 3)
    assert math.hypot(*a) == 7 and ang(a, (0, 0, 1)) == '64.6'
    has(p['1a'], '7 m', '64.6°', '(60, 180, 90)')
    assert det((1, 2, 1), (2, 1, 3), (4, 5, 5)) == 0 != det((1, 2, 1), (2, 1, 3), (0, 0, 1))
    has(p['1b'], 'w = 2u + v', 'All three are 0')
    a, b = (1, 2, 2), (3, 0, 4)
    assert dot(a, b) == 11 and ang(a, b) == '42.8' and cross(a, b) == (8, 2, -6) and f'{math.hypot(8, 2, 6) / 2:.2f}' == '5.10'
    has(p['2a'], '11', '42.8°', '(8, 2, -6)', '5.10')
    r = lambda t: (t * t, 2 * t, t)  # noqa: E731
    near(math.hypot(*d(r, 1)), 3, 1e-6), near(math.hypot(*d(r, sqrt(5))), 5, 1e-6)
    has(p['2b'], '(2, 2, 1)', '3 m/s', '(2, 0, 0)', '2.24 s')
    c = Conic(1, 1, -6, 4, -12)
    c.tangent((6, 2), -3 / 4, 26 / 4)
    has(p['3a'], '(3, -2)', '5', '(6, 2)', '26')
    near(1.5 ** 2, 4 * 1.25 * .45)
    c = Conic(0, 1, -12, 0, 0)
    c.tangent((3, 6), 1, 3), c.normal((3, 6), 1, -1, 9), near(max(c.meets(-1, 9)), 27), near(c.at(27, -18), 0)
    has(p['3b'], '1.25 m', 'y = x + 3', 'y = -x + 9', '(27, -18)')
    Conic(9, 25, 0, 0, -225).ratio((4, 0), .8, x=6.25)
    r = sqrt(34)
    Conic(9, -25, 0, 0, -225).ratio((r, 0), r / 5, x=25 / r)
    assert f'{r:.2f} {r / 5:.2f}' == '5.83 1.17'
    has(p['4a'], 'ellipse', '(\\pm4, 0)', '0.8', 'hyperbola', '(\\pm5.83, 0)', '1.17', 'y = \\pm\\frac35x')
    v = lambda t: 6 * t - t * t  # noqa: E731
    near(area(v, 0, 6), 36, 1e-6)
    has(p['4b'], '6t - t^2', f'{v(3)} m/s', 't = 6 s', '36 m')
    near(fall(lambda v: -(10 + .025 * v * v), 20, top=True)[1], 20 * math.log(2), 1e-3)
    has(p['5a'], f'{f3(20 * math.log(2))} m', '20 m')
    w = TAU * 10
    assert (f3(w), f3(w * .02), f'{w * w * .02:.1f}', f3(w * sqrt(3e-4))) == ('62.8', '1.26', '79.0', '1.09')
    has(p['5b'], '62.8', '1.26', '79.0', '1.09')
    assert 50 * .4 == 20 and 50 / 2 == 25 and f3(TAU / 5) == '1.26'
    has(p['6a'], '0.4 m', 'SHM', '1.26 s', '1.5 m/s', 'slack')
    assert hit(2, 4, 1, 0, .5) == (2, 4, 4)
    has(p['6b'], '2 m/s', '4 m/s', '4 N s', '4 J')


def mock2():
    p = paper(2)
    a = (12, 16, -15)
    assert math.hypot(*a) == 25 and ang(a, (0, 0, 1)) == '126.9' and [400 * v / 25 for v in a] == [192, 256, -240]
    has(p['1a'], '25 m', '(0.48, 0.64, -0.6)', '126.9°', '36.9°', '(192, 256, -240)')
    assert det((1, 0, 2), (0, 1, 1), (2, 3, 7)) == 0 != det((1, 0, 2), (0, 1, 1), (2, 3, 6))
    has(p['1b'], 'k = 7', 'c = 2a + 3b', 'No')
    a, b = (-1, 2, 0), (-1, 0, 3)
    assert ang(a, b) == '81.9' and cross(a, b) == (6, 3, 2) and math.hypot(6, 3, 2) / 2 == 3.5
    has(p['2a'], '(-1, 2, 0)', '(-1, 0, 3)', '81.9°', '(6, 3, 2)', '3.5')
    r = lambda t: (t ** 3 + t, 4 * t - t * t)  # noqa: E731
    v = lambda t: (3 * t * t + 1, 4 - 2 * t)  # noqa: E731
    for t in (0, 1, 2):
        [near(x, y, 1e-6) for x, y in zip(d(r, t), v(t))], [near(x, y, 1e-6) for x, y in zip(d(v, t), (6 * t, -2))]
    assert r(2) == (10, 4) and v(2)[1] == 0 and v(0) == (1, 4)
    has(p['2b'], '(3t^2 + 1)', 't = 2 s', '10\\,\\mathbf i + 4\\,\\mathbf j')
    c = Conic(1, 1, -8, -12, 27)
    near(c.at(1, 2), 0), near(c.at(7, 10), 0), near(c.at(9, 6), 0)
    has(p['3a'], '(x - 4)^2 + (y - 6)^2 = 25', '36', 'on')
    c = Conic(64, 100, 0, 0, -6400)
    c.ratio((6, 0), .6, x=100 / 6), c.tangent((6, 6.4), -.6, 10)
    has(p['3b'], '6 m', '20 m', 'y = -0.6x + 10')
    Conic(0, 1, -8, -6, 1).ratio((1, 3), 1, x=-3), Conic(1, -1, 0, 0, -9).ratio((sqrt(18), 0), sqrt(2), x=9 / sqrt(18))
    has(p['4a'], '(-1, 3)', '(1, 3)', 'x = -3', 'rectangular hyperbola', 'y = \\pm x', '1.41')
    v = lambda t: .5 * t if t < 40 else 20 if t < 110 else 130 - t  # noqa: E731
    near(sum(area(v, *q) for q in ((0, 39.999999), (40, 109.999999), (110, 130))), 2000, 1e-2)
    assert f3(2000 / 130) == '15.4'
    has(p['4b'], '20 m/s', '400 m', '200 m', '1400 m', '130 s', '15.4')
    assert 12 - 5 - 6 == 1 and 32 * 25 == 800
    near(16 * 2.4, 38.4)
    has(p['5a'], '1 m', '38.4 m', '5 m/s')
    for x, v in ((5, 24), (12, 10)):
        assert v * v == 4 * (169 - x * x)
    near(13 * math.sin(2 * math.pi / 12), 6.5)
    has(p['5b'], '2 rad/s', '13 cm', '3.14 s', f'{f3(math.pi / 12)} s')
    near(2 * sqrt(10 / 1.6), 5), near(20 * .3 / .5, 12), near(area(lambda x: 40 * x, 0, .3), 1.8, 1e-6)
    has(p['6a'], '5 s', '2.5 hours', '12 N', '1.8 J')
    assert f3(math.hypot(6, 4)) == '7.21' and f'{deg(math.atan(4 / 6)):.1f}' == '33.7' and .25 * (100 - 52) == 12
    has(p['6b'], '7.21', '33.7°', '6 N s', '12 J')


def mock3():
    p = paper(3)
    assert ang((1, 1, 1), (1, 0, 0)) == '54.7' and ang((1, 1, 1), (1, 1, -1)) == '70.5' and f'{52 / sqrt(3):.1f}' == '30.0'
    has(p['1a'], '(0.577, 0.577, 0.577)', '54.7°', '70.5°', '30.0 N')
    a, b, c = (1, 1, 0), (0, 1, 1), (1, 0, 1)
    assert det(a, b, c) != 0 and tuple(2 * x + 3 * y + z for x, y, z in zip(a, b, c)) == (3, 5, 4)
    has(p['1b'], 'Only zeros work', '(3, 5, 4) = 2a + 3b + c')
    F, s = (2, 3, -1), (4, -1, 2)
    assert dot(F, s) == 3 and ang(F, s) == '79.9' and cross((1, 2, 0), F) == (-2, 1, -1) and f3(sqrt(6)) == '2.45'
    has(p['2a'], '3 J', '79.9°', '(-2, 1, -1)', '2.45')
    r = lambda t: (5 * math.cos(t), 5 * math.sin(t), 12 * t)  # noqa: E731
    v = lambda t: d(r, t, 1e-4)  # noqa: E731
    for t in (0, 1, 4):
        near(math.hypot(*v(t)), 13, 1e-5), near(dot(v(t), d(v, t, 1e-3)), 0, 1e-3)
    has(p['2b'], '13 m/s', '130 m', '0')
    Conic(1, 1, -4, -2, -20).tangent((5, 5), -3 / 4, 35 / 4)
    has(p['3a'], '5', '(x - 2)^2 + (y - 1)^2 = 25', '(5, 5)')
    for y in (0, 500):
        x = 680 * sqrt(1 + y * y / 537600)
        near(math.dist((x, y), (-1000, 0)) - math.dist((x, y), (1000, 0)), 1360, 1e-6)
    c = Conic(2, -3, 0, 0, -6)
    c.tangent((3, 2), 1, -1), c.normal((3, 2), 1, -1, 5)
    has(p['3b'], '462\\,400', '537\\,600', 'y = x - 1', 'y = -x + 5')
    q = sqrt(12)
    for P in Conic(4, 1, -8, 6, -3).points():
        near(math.dist(P, (1, -3 + q)) + math.dist(P, (1, -3 - q)), 8)
    assert f'{q - 3:.2f} {-3 - q:.2f}' == '0.46 -6.46'
    Conic(0, 1, -20, 0, 0).ratio((5, 0), 1, x=-5)
    has(p['4a'], '(1, -3)', '(1, 0.46)', '(1, -6.46)', '(5, 0)', 'x = -5')
    assert f'{deg(math.asin(.75)):.1f}' == '48.6' and f3(60 / sqrt(7)) == '22.7' and f3(sqrt(7)) == '2.65'
    has(p['4b'], '15 s', '45 m', '5 m/s', '48.6°', '22.7 s')
    _, x, v = fall(lambda v: G - .2 * v, t1=5)
    assert f'{v:.1f} {x:.1f}' == '31.6 92.0'
    has(p['5a'], '50 m/s', '31.6', '92.0 m', '125 m')
    near(20 * .04, .8), near(80 * .0025, .2)
    has(p['5b'], '20 rad/s', '0.314 s', '0.2 J', '0.8 m/s', f'{f3(.05 / sqrt(2))} m')
    y, top, a = drop(50, 12, 2000)
    near(y, 24, 1e-2), near(top, sqrt(270), 1e-2), near(a, 30, 1e-2)
    has(p['6a'], '24 m', '30 m/s', f'{f3(sqrt(270))} m/s')
    a, b, lost = hit(300, 4, 100, -8, .5)
    assert (a, b, lost) == (-.5, 5.5, 4050) and 100 * (b + 8) == 1350
    has(p['6b'], '-0.5 m/s', '5.5 m/s', '1350 N s', '4050 J')


def draw():
    save = lambda s, n: s.save('lg103-' + n + '.svg', 'mathematics/images')  # noqa: E731
    s, p = grid('y² = 12x', (-4, 31), (-21, 20), 12, (10, 20, 30), (-10, 10))
    par(p, parab(3), -3, 3), ln(p, 1, 3, -4, 14, RED), ln(p, -1, 9, -4, 29, GREEN), right(p, (3, 6), 1, .9), p.dot(3, 6, '(3, 6)', dx=16, dy=5), p.dot(27, -18, '(27, −18)', dx=-10, dy=14, anchor='end'), p.text(9, 17.5, 'tangent', RED), p.text(18, -4, 'normal', GREEN)
    save(s, 'm1-parabola')
    s = Pic(480, 300, 'A zip line')
    s.ground(40, 450, 250), s.line(70, 250, 70, 40, INK, 8), s.line(70, 40, 350, 250, RED, 3), s.circle(350, 250, 5, INK), s.t(84, 34, 'A', INK), s.t(362, 240, 'B', INK), s.t(230, 140, '25 m', RED), s.t(210, 280, '20 m along the ground', BLUE), s.t(56, 150, '15 m', INK, anchor='end'), s.arc(350, 250, 60, 143.13, 180, GREEN), s.t(268, 240, '36.9°', GREEN, 13)
    near(math.hypot(12, 16), 20)
    save(s, 'm2-zip')
    s, p = grid('The whispering room', (-12, 12), (-9.5, 9.5), 22, (-10, 10), (-8, 8))
    par(p, ell(10, 8), 0, TAU, INK, 4)
    for t, c in ((1.9, ORANGE), (.7, GREEN), (4.4, BLUE)):
        q = ell(10, 8)(t)
        near(math.dist(q, (6, 0)) + math.dist(q, (-6, 0)), 20), p.seg(-6, 0, *q, c, None, 2), p.seg(6, 0, *q, c, None, 2)
    p.dot(-6, 0, '6 m', RED, dx=-6, dy=20, anchor='end'), p.dot(6, 0, '6 m', RED, dx=6, dy=20)
    save(s, 'm2-room')
    s = Pic(520, 240, 'A train between two stations')
    p = Plot(s, (45, 20, 430, 180), (0, 138), (0, 24), (40, 110, 130), (20,), 't')
    v = lambda t: .5 * t if t < 40 else 20 if t < 110 else 130 - t  # noqa: E731
    p.shade(v, 0, 130), p.curve(v, 0, 130), p.text(27, 4, '400 m'), p.text(75, 9, '1400 m'), p.text(117, 4, '200 m')
    save(s, 'm2-train')
    s, p = grid('A tangent and a normal', (-1.5, 7), (-3.5, 5.5), 46, (3, 5), (2, 4))
    par(p, hyp(sqrt(3), sqrt(2)), -2.2, 2.4), ln(p, 1, -1, -1, 6.3, RED), ln(p, -1, 5, -.5, 7, GREEN), right(p, (3, 2), 1, .25), p.dot(3, 2, '(3, 2)', dx=16, dy=5), p.text(4.6, 4.9, 'y = x − 1', RED), p.text(1.5, 4.4, 'y = −x + 5', GREEN)
    save(s, 'm3-hyperbola')
    s = Pic(600, 260, 'Across a river')
    for x in (20, 320):
        s.rect(x, 50, 260, 160, '#dbeafe'), s.line(x, 50, x + 260, 50, INK, 3), s.line(x, 210, x + 260, 210, INK, 3), s.arr(x + 165, 135, 0, 60, None, BLUE), s.t(x + 195, 158, 'river, 3', BLUE, 13)
    k = 32
    arrow(s, 60, 208, 60, 208 - 4 * k, GREEN), arrow(s, 60, 208 - 4 * k, 60 + 3 * k, 208 - 4 * k, BLUE), arrow(s, 60, 208, 60 + 3 * k, 208 - 4 * k, RED, 3.2), s.t(48, 150, '4', GREEN), s.t(108, 70, '3', BLUE), s.t(126, 160, '5', RED)
    h = sqrt(7)
    arrow(s, 460, 208, 460 - 3 * k, 208 - h * k, GREEN), arrow(s, 460 - 3 * k, 208 - h * k, 460, 208 - h * k, BLUE), arrow(s, 460, 208, 460, 208 - h * k, RED, 3.2), s.t(396, 180, '4', GREEN), s.t(410, 114, '3', BLUE), s.t(470, 185, '2.65', RED, anchor='start')
    s.t(150, 238, 'pointing straight across', GREY, 13), s.t(450, 238, 'pointing 48.6° upstream', GREY, 13)
    save(s, 'm3-river')


if __name__ == '__main__':
    mock1(), mock2(), mock3()
    draw()
    print(f'LAG-GET 103 mocks: {base.FOUND} answers found, every mark adds up')
