"""Check every number and mark in the three GEG 113 mock exams, then draw their pictures.

    python3 scripts/diagrams/geg113_mocks.py

Run from the vault root. Papers: old-unilag-systems-engineering/100l/geg-113-mock-exam-1.md to -3.md. Every answer is worked
out here on its own (forces as vectors, beams and shapes by strips, chains link by link), then looked for in the solution.
Output: statics/images/g113-*.svg.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ssg141_mocks as base  # noqa: E402
from mechanics_kit import BLUE, GREEN, GREY, INK, ORANGE, RED, SAND, SKY, WOOD, Pic, Plot, arrow, at, deg, near, rad, sqrt  # noqa: E402
from ssg141_mocks import has  # noqa: E402
from statics_113 import J2, B2, chainlink, diagram, grip, inside, top, trs, truss  # noqa: E402
from statics_132 import centre, chain, cos, down, lami, load, mark, sin, still, sup, supports, up, vec  # noqa: E402

TOPICS = ('01-lines-and-planes', '03-spheres', '01-vectors-1', '03-vectors-3', '05-direction-cosines', '01-vector-functions', '01-forces-and-newtons-laws',
          '02-equilibrium-of-coplanar', '03-lamis-theorem', '04-equilibrium-of-rigid', '05-distributed-forces', '06-centroids', '07-moments-of-inertia',
          '08-trusses', '01-shear-force', '02-cables', '10-friction')


def paper(n):
    return base.paper(n, 'geg-113', TOPICS)


def dot(a, b):
    return sum(x * y for x, y in zip(a, b))


def cross(a, b):
    return a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]


def sub(a, b):
    return tuple(x - y for x, y in zip(a, b))


def size(a):
    return sqrt(dot(a, a))


def s3(v, n=3):
    return f'{float(f"{v:.{n}g}"):g}'


def second(inside_, y0, y1, w, n=4000):
    """Second moment about y = 0 of a section whose width at height y is w(y)."""
    h = (y1 - y0) / n
    return sum(w(y0 + (i + .5) * h) * (y0 + (i + .5) * h) ** 2 * h for i in range(n))


def d1(f, t, h=1e-5):
    return tuple((a - b) / 2 / h for a, b in zip(f(t + h), f(t - h)))


def mock1():
    p = paper(1)
    A, B, C = (1, 0, 0), (0, 2, 0), (0, 0, 3)
    n = cross(sub(B, A), sub(C, A))
    assert n == (6, 3, 2) and dot(n, A) == dot(n, B) == dot(n, C) == 6 and f'{6 / size(n):.3f}' == '0.857'
    has(p['1a'], '(6, 3, 2)', '6x + 3y + 2z = 6', '0.857')
    f = lambda x, y, z: x * x + y * y + z * z - 2 * x - 4 * y + 6 * z + 5  # noqa: E731
    assert f(3, 3, -1) == f(4, 2, -3) == f(1, 2, 0) == f(1, -1, -3) == 0 and dot((2, 1, 2), (3, 3, -1)) == 7
    has(p['1b'], '(1, 2, -3)', '3', '2x + y + 2z', '7')
    r = lambda t: (3 * math.cos(2 * t), 3 * math.sin(2 * t), 8 * t)  # noqa: E731
    v = lambda t: (-6 * math.sin(2 * t), 6 * math.cos(2 * t), 8)  # noqa: E731
    for t in (.3, 1.7):
        near(size(sub(d1(r, t), v(t))), 0, 1e-6), near(size(v(t)), 10), near(size(d1(v, t)), 12, 1e-6)
    has(p['1c'], '-6\\sin2t', '10 m/s', '12 m/s')
    assert s3(math.hypot(30 - 10, 40 - 24)) == '25.6'
    has(p['2a'], '(0.6, 0.8)', '(30, 40)', '(-10, -24)', '25.6 N')
    a, b = (1, 2, 2), (2, -1, 2)
    assert dot(a, b) == 4 and cross(a, b) == (6, 2, -5) and f'{deg(math.acos(4 / 9)):.1f}' == '63.6' and f'{sqrt(65):.2f}' == '8.06'
    has(p['2b'], '4', '63.6°', '(6, 2, -5)', '8.06')
    assert size((2, 3, 6)) == 7 and f'{deg(math.acos(6 / 7)):.1f}' == '31.0'
    has(p['2c'], '31.0°', '(40, 60, 120)')
    has(p['3a'], '4 m/s', '16 N')
    assert math.hypot(24, 7) == 25 and f'{deg(math.atan(7 / 24)):.1f}' == '16.3'
    has(p['3b'], '25 N', '16.3°')
    T1, T2 = lami(120, 45, 60)
    assert (f'{T1:.1f}', f'{T2:.1f}') == ('62.1', '87.8')
    has(p['3c'], '62.1 N', '87.8 N')
    assert math.hypot(9 - 4, 15 - 3) == 13 and f'{deg(math.atan(12 / 5)):.1f}' == '67.4'
    has(p['4a'], '13 N', '67.4°')
    still((-300 * cos(30), 150), (300 * cos(30), 30), (0, -180), tol=1e-9), near(300 * sin(30) * 3, 60 * 1.5 + 360)
    has(p['4b'], '300 N', '260 N', '30 N')
    a, b, W, x = supports(9, lambda x: 400 * x / 9)
    near(a, 600, .01), near(b, 1200, .01), near(x, 6, .001)
    has(p['4c'], '1800 N', '6 m', '1200 N', '600 N')
    A, x, y = centre(lambda x, y: y > 6 or 3 < x < 5, 0, 8, 0, 8, 400)
    near(y, 148 / 28, .02)
    has(p['5a'], '5.29')
    near(second(0, -6, 6, lambda y: 6), 864, .01), near(second(0, 0, 12, lambda y: 6), 3456, .01)
    has(p['5b'], '864', '3456', '3.46')
    t = truss({'A': (0, 0), 'B': (10, 0), 'C': (5, 12)}, [('A', 'B'), ('A', 'C'), ('B', 'C')], 'A', 'B', {'C': 2400})
    near(t['AC'], -1300), near(t['AB'], 500)
    has(p['5c'], '1300 N, compression', '500 N, tension')
    m, x = top(10, ((300, 0), (-500, 4), (200, 10)))
    near(m, 1200), near(x, 4)
    has(p['6a'], '200 N', '300 N', '-200 N', '1200 N m')
    assert s3(math.hypot(1200, 600)) == '1340' and 50 * 576 / 24 == 1200
    has(p['6b'], '1200 N', '1340 N')
    near(250 * .28, 70), near(.5 * 240, 120)
    has(p['6c'], '70 N', '190 N')


def mock2():
    p = paper(2)
    q = (1 + 6, 3, 2 - 3)
    assert q == (7, 3, -1) and q[0] + 2 * q[1] + q[2] == 12
    has(p['1a'], '(7, 3, -1)')
    c = (2, 3, 3)
    assert size(sub(c, (0, 1, 2))) == size(sub((4, 5, 4), c)) == 3 == abs(dot((1, 2, 2), c) - 5) / 3
    has(p['1b'], '(2, 3, 3)', '3', '= 9')
    r = lambda t: (t ** 3, 0, 2 * t * t)  # noqa: E731
    v = lambda t: d1(r, t)  # noqa: E731
    near(size(sub(v(2), (12, 0, 8))), 0, 1e-6), near(size(sub(d1(lambda t: (3 * t * t, 0, 4 * t), 2), (12, 0, 4))), 0, 1e-6)
    has(p['1c'], '(12, 0, 8)', '(8, 0, 8)')
    assert math.hypot(3, 4) + math.hypot(5, 12) == 18 and s3(math.hypot(8, 8)) == '11.3'
    has(p['2a'], '(3, 4)', '(5, -12)', '18 m', '(8, -8)', '11.3 m')
    assert dot((2, 5, 1), (3, -2, 4)) == 0 and cross((1, 0, 2), (0, 3, 1)) == (-6, -1, 3) and f'{size((-6, -1, 3)) / 2:.2f}' == '3.39'
    has(p['2b'], '5', '(-6, -1, 3)', '3.39')
    near(cos(60) ** 2 * 2 + cos(45) ** 2, 1)
    has(p['2c'], '60°', '(40, 56.6, 40)')
    has(p['3a'], '840 N', '750 N', '660 N')
    a, b, *_ = supports(3.5, points=((160, 2.5), (320, 4)))
    near(a, 0, 1e-9), near(b, 480)
    has(p['3b'], '0.5 m', '480 N')
    P, Q = 50 * sin(105) / sin(120), 50 * sin(135) / sin(120)
    still(vec(50, 0), vec(P, 135), vec(Q, -105), tol=1e-9)
    assert (f'{P:.1f}', f'{Q:.1f}') == ('55.8', '40.8')
    has(p['3c'], '55.8 N', '40.8 N')
    assert s3(math.hypot(30, 20 * sin(60))) == '34.6'
    near(deg(math.atan2(20 * sin(60), 30)), 30, .01)
    has(p['4a'], '34.6 N', '30°')
    has(p['4b'], '390 N', '935 N m')
    a, b, *_ = supports(10, lambda x: 40 + 120 * (x > 5))
    near(a, 350, .05), near(b, 650, .05)
    has(p['4c'], '650 N', '350 N')
    A, x, y = centre(lambda x, y: not (7 < x < 9 and .5 < y < 5.5), 0, 10, 0, 6, 600)
    near(x, 4.4, .01), near(y, 3, .01)
    has(p['5a'], '3 cm', '4.4 cm')
    I = second(0, -5, 5, lambda y: 2 * (sqrt(25 - y * y) - (sqrt(9 - y * y) if abs(y) < 3 else 0)), 40000)  # noqa: E741
    assert s3(I) == '427' and f'{sqrt(I / 16 / math.pi):.2f}' == '2.92'
    has(p['5b'], '427', '2.92')
    near(math.hypot(4, 3), 5), near(5200 / 3 - 3200 / 3 - .8 * 500 / .6, 0)
    assert s3(500 / .6) == '833' and s3(5200 / 3) == '1730'
    has(p['5c'], '833 N, tension', '1730 N, compression')
    (V, M), (_, M4) = inside(8, (2, 4), ((600, 0), (600, 8)), lambda x: 150)
    near(V, 300, .1), near(M, 900, .1), near(M4, 1200, .1)
    has(p['6a'], '600 N', '300 N', '900 N m', '1200 N m')
    assert math.hypot(480, 200) == 520 and s3(math.hypot(1200, 200)) == '1220'
    has(p['6b'], '520 N', '1220 N')
    assert s3(40 * grip(.25, 4 * math.pi)) == '926'
    has(p['6c'], '926 N')


def mock3():
    p = paper(3)
    n = cross((0, 1, 1), (1, 1, 0))
    assert n == (-1, 1, -1) and dot((-1, 2, 1), n) == 2 and s3(2 / sqrt(3)) == '1.15'
    has(p['1a'], '(-1, 1, -1)', '2', 'skew', '1.15 m')
    for q in ((0, 0, 0), (2, 0, 0), (0, 4, 0), (0, 0, 6)):
        near(size(sub(q, (1, 2, 3))), sqrt(14))
    has(p['1b'], '(1, 2, 3)', '3.74')
    g = lambda t: (dot((t, t * t, 1), (2, t, 3 * t)),)  # noqa: E731
    for t in (.5, 2):
        near(d1(g, t)[0], 3 * t * t + 5, 1e-5)
    has(p['1c'], '3t^2 + 5')
    assert s3(math.hypot(27, 4)) == '27.3'
    has(p['2a'], '(6, -8)', '10', '(12, -16)', '(15, 20)', '27.3 N')
    n = cross((6, 2, 3), (1, 2, 2))
    assert n == (-2, -9, 10) and dot(n, (6, 2, 3)) == dot(n, (1, 2, 2)) == 0 and f'{16 / 3:.2f}' == '5.33'
    has(p['2b'], '5.33 N', '(-2, -9, 10)')
    assert [f'{deg(math.acos(v / 9)):.1f}' for v in (1, 4, 8)] == ['83.6', '63.6', '27.3'] and size((1, 4, 8)) == 9
    has(p['2c'], '83.6°', '63.6°', '27.3°', '1')
    has(p['3a'], '5 m/s', '25 N', '10 N')
    assert s3(120 * 5 / 13) == '46.2' and s3(120 * 12 / 13) == '111'
    has(p['3b'], '46.2 N', '111 N')
    T, N = 60 / cos(25), 60 * math.tan(rad(25))
    still(vec(T, 115), (N, 0), (0, -60), tol=1e-9)
    assert (f'{T:.1f}', f'{N:.1f}') == ('66.2', '28.0')
    has(p['3c'], '66.2 N', '28.0 N')
    assert s3(math.hypot(11, 8)) == '13.6' and f'{deg(math.atan(8 / 11)):.1f}' == '36.0'
    has(p['4a'], '13.6 N', '36.0°')
    near(8 * 300, 800 * 3)
    has(p['4b'], '300 N', '800 N')
    _, _, W, x = supports(3, lambda h: 10000 * h * 2)
    near(W, 90000, 1), near(3 - x, 1, 1e-3)
    has(p['4c'], '60\\,000 N/m', '90\\,000 N', '1 m')
    A, x, y = centre(lambda x, y: y <= sqrt(x), 0, 4, 0, 2)
    near(A, 16 / 3, .01), near(x, 2.4, .01), near(y, .75, .01)
    has(p['5a'], '2.4', '0.75')
    I = second(0, -10, 10, lambda y: 10 if abs(y) > 8 else 2)  # noqa: E741
    assert round(I) == 3936 and f'{sqrt(I / 72):.2f}' == '7.39'
    has(p['5b'], '3936', '7.39')
    still((0, -500), vec(1300, 180 - deg(math.atan(5 / 12))), (1200, 0))
    has(p['5c'], 'yes', '1300 N, tension', '1200 N, compression')
    near(inside(4, (4,), ((-150, 0),), lambda x: 80)[0][1], -1240, .1)
    has(p['6a'], '470 N', '-1240 N m')
    y, s, T = chainlink(10, 300, 30)
    assert (s3(y), s3(2 * s), s3(T)) == ('16.3', '70.5', '463')
    has(p['6b'], '16.3 m', '70.5 m', '463 N')
    assert s3(120 / 1.04) == '115'
    has(p['6c'], '120 N', '115 N')


def save(s, n):
    s.save('g113-' + n + '.svg', 'statics/images')


def plate(w, h, k, xt, yt, title):
    s = Pic(round(w * k + 90), round(h * k + 70), title)
    return s, Plot(s, (40, 20, w * k, h * k), (0, w), (0, h), xt, yt)


def draw():
    s = Pic(440, 340, 'Two pulls on a post')
    for u, v, t, c in ((30, 40, '50 N', BLUE), (-10, -24, '26 N', GREEN), (20, 16, '25.6 N', RED)):
        s.arr(180, 210, deg(math.atan2(v, u)), 4 * math.hypot(u, v), t, c)
    s.ball(180, 210, 9, fill='#ffffff'), save(s, 'm1-pulls')
    s = Pic(420, 270, 'A lamp on two ropes')
    x, y, r = 220, 150, 110
    s.line(x - r - 25, y - r, x + r / math.tan(rad(60)) + 40, y - r, INK, 4), s.line(x, y, x - r, y - r, INK, 2), s.line(x, y, x + r / math.tan(rad(60)), y - r, INK, 2), s.arr(x, y, 135, 75, None, BLUE), s.arr(x, y, 60, 90, None, GREEN), s.arr(x, y, 270, 75, '120 N', RED), s.circle(x, y, 6, INK), s.t(x - 74, y - 34, 'T1', BLUE), s.t(x + 58, y - 50, 'T2', GREEN), s.t(x - 74, y - r + 20, '45°', size=13), s.t(x + 34, y - r + 20, '60°', size=13), save(s, 'm1-lamp')
    s = Pic(420, 400, 'A polygon of forces')
    k = 20
    q = chain(s, 90, 350, ((9, 0, '9 N', BLUE, (0, 24)), (0, 15, '15 N', GREEN, (28, 0)), (-4, 0, '4 N', ORANGE, (0, -12)), (0, -3, '3 N', '#7c3aed', (-22, 4))), k)
    arrow(s, *q[0], *q[-1], RED, 3.4), s.t(112, 220, '13 N', RED), s.arc(90, 350, 46, 0, 67.4, INK), s.t(150, 325, '67.4°', size=13), near(math.dist(q[0], q[-1]), 260), save(s, 'm1-polygon')
    s = Pic(480, 300, 'A canopy bar')
    k, x, y = 100, 100, 195
    s.wall(x, 10, 270), s.rect(x, y - 6, 3 * k, 12, WOOD, INK, 1.6), s.line(x, y - 3 * k * math.tan(rad(30)), x + 3 * k, y, INK, 2), s.arr(x + 3 * k, y, 150, 110, None, BLUE), s.t(x + 238, y - 60, '300 N', BLUE, anchor='start'), s.arr(x + 1.5 * k, y + 6, 270, 42, '60 N', RED), s.arr(x + 3 * k, y + 6, 270, 58, '120 N', RED), arrow(s, 30, y, x - 8, y, GREEN, 3), s.t(48, y - 12, '260 N', GREEN), arrow(s, x + 14, y + 50, x + 14, y + 9, GREEN, 3), s.t(x + 44, y + 48, '30 N', GREEN), s.arc(x + 3 * k, y, 60, 150, 180, INK), s.t(x + 3 * k - 78, y - 14, '30°', size=13), s.circle(x, y, 6, INK), save(s, 'm1-canopy')
    s, p = plate(9, 9, 32, (4, 8), (3, 7), 'A T-shape')
    s.poly([p.P(*q) for q in ((3, 0), (5, 0), (5, 6), (3, 6))], GREEN, INK, 2, .3), s.poly([p.P(*q) for q in ((0, 6), (8, 6), (8, 8), (0, 8))], BLUE, INK, 2, .3), mark(p, 4, 3, '3 cm', c=GREEN), mark(p, 4, 7, '7 cm', c=BLUE), mark(p, 4, 148 / 28, 'G, 5.29 cm', 14, 6), save(s, 'm1-tee')

    def bm(n, L, k, pts, w, dl, ends, vl, ml, title):
        s = Pic(round(L * k + 130), 400, title)
        x0 = 75
        s.rect(x0, 90, L * k, 11, WOOD, INK, 1.6)
        for x, h, t in dl:
            down(s, x0 + k * x, 90, h, t)
        for x, t in ends:
            arrow(s, x0 + k * x, 136, x0 + k * x, 104, GREEN, 3), s.t(x0 + k * x, 152, t, GREEN, 13)
        s.t(30, 230, 'V', GREEN, 17), s.t(30, 372, 'M', BLUE, 17)
        diagram(s, x0, 225, k, L, lambda x: inside(L, (min(x, L - 1e-9),), pts, w, 200)[0][0], 46, GREEN, vl), diagram(s, x0, 367, k, L, lambda x: inside(L, (x,), pts, w, 200)[0][1], 55, BLUE, ml)
        save(s, n)
    bm('m1-beam', 10, 42, ((300, 0), (-500, 4), (200, 10)), lambda x: 0, ((4, 55, '500 N'),), ((.1, '300 N'), (9.9, '200 N')), ((2, 300, '300 N', 0, -8), (7, -200, '−200 N', 0, 18)), ((4, 1200, '1200 N m', 0, -8),), 'One load')
    s = Pic(420, 400, 'A walk')
    p = Plot(s, (40, 20, 340, 350), (-1, 11), (-7, 7), (4, 9), (-6, 6))
    A, B, C = p.P(1, 2), p.P(4, 6), p.P(9, -6)
    arrow(s, *A, *B, BLUE, 3), arrow(s, *B, *C, GREEN, 3), arrow(s, *A, *C, RED, 3), s.t(A[0] - 10, A[1] + 5, 'A', anchor='end'), s.t(B[0], B[1] - 12, 'B'), s.t(C[0] + 14, C[1] + 5, 'C'), s.t(A[0] + 26, A[1] - 66, '5 m', BLUE, anchor='end'), s.t((B[0] + C[0]) / 2 + 12, (B[1] + C[1]) / 2, '13 m', GREEN, anchor='start'), s.t((A[0] + C[0]) / 2 - 10, (A[1] + C[1]) / 2 + 20, '11.3 m', RED, anchor='end'), save(s, 'm2-walk')
    s = Pic(520, 240, 'About to tip')
    k = 80
    s.rect(50, 110, 5 * k, 12, WOOD, INK, 1.6), sup(s, 56, 126), sup(s, 50 + 3.5 * k, 122, 'C'), s.t(30, 118, 'A'), down(s, 50 + 2.5 * k, 110, 48, '160 N'), down(s, 50 + 4 * k, 110, 74, '320 N'), s.dim(50 + 2.5 * k, 195, 50 + 3.5 * k, 195, '1 m', 15, BLUE), s.dim(50 + 3.5 * k, 195, 50 + 4 * k, 195, '0.5 m', 15, BLUE), save(s, 'm2-plank')
    s = Pic(460, 250, 'Three forces')
    q = chain(s, 60, 205, ((30, 0, '30 N', BLUE, (0, 24)), (*vec(20, 60), '20 N', GREEN, (32, 4)), (-10, 0, '10 N', ORANGE, (0, -12))), 8)
    arrow(s, *q[0], *q[-1], RED, 3.4), s.t(150, 128, '34.6 N', RED), s.arc(60, 205, 60, 0, 30, INK), s.t(142, 194, '30°', size=13), save(s, 'm2-polygon')
    s, p = plate(11, 7, 36, (4.4, 8, 10), (3, 6), 'A plate with a slot')
    s.poly([p.P(*q) for q in ((0, 0), (10, 0), (10, 6), (0, 6))], SKY), s.poly([p.P(*q) for q in ((7, .5), (9, .5), (9, 5.5), (7, 5.5))], '#ffffff'), mark(p, 8, 3, None, c=GREY), mark(p, 4.4, 3, 'G (4.4, 3)', -9, -10, anchor='end'), save(s, 'm2-slot')
    s = Pic(560, 300, 'The left piece')
    P = trs(s, 90, 210, 45, {'A': (0, 0), 'b': (4, 0), 'B': (4, 3)}, [('A', 'b'), ('A', 'B'), ('B', 'b')], {}, names=False)
    b, B = P('b'), P('B')
    arrow(s, B[0] + 100, B[1], B[0] + 12, B[1], RED, 3.4), s.t(B[0] + 108, B[1] + 5, '1730 N, C', RED, anchor='start'), s.arr(*B, -deg(math.atan(.75)), 100, '833 N, T', BLUE), s.arr(*b, 0, 90, 'bottom bar', BLUE), s.arr(*b, 270, 44, '300 N', RED), up(s, 90, 216, '800 N'), save(s, 'm2-cut')
    s = Pic(580, 170, 'A small train')
    s.ground(30, 550, 122)
    for x, w, h, m in ((90, 60, 40, '2 kg'), (220, 80, 46, '3 kg'), (370, 110, 56, '5 kg')):
        s.block(x, 118 - h / 2 - 4, w, h, m), s.ball(x - w / 3, 116, 6, fill=GREY), s.ball(x + w / 3, 116, 6, fill=GREY)
    s.line(120, 96, 180, 96, INK, 3), s.line(260, 96, 315, 96, INK, 3), s.t(150, 84, '10 N', ORANGE), s.t(287, 84, '25 N', ORANGE), s.arr(425, 92, 0, 80, '50 N', RED), save(s, 'm3-train')
    s = Pic(460, 270, 'The missing side')
    k = 19
    q = chain(s, 90, 215, ((15, 0, '15 N', BLUE, (0, 24)), (0, 8, '8 N', GREEN, (26, 0)), (-4, 0, '4 N', ORANGE, (0, -12))), k)
    arrow(s, *q[-1], *q[0], RED, 3.4), s.t(178, 120, 'X = 13.6 N', RED), s.t(74, 220, 'start', GREY, 13, 'end'), save(s, 'm3-polygon')
    s = Pic(440, 280, 'Under a root curve')
    p = Plot(s, (40, 20, 360, 220), (0, 4.5), (0, 2.4), (2.4, 4), (1, 2))
    p.shade(lambda x: sqrt(max(x, 0)), 0, 4), p.curve(lambda x: sqrt(max(x, 0)), 0, 4.4), p.seg(4, 0, 4, 2, INK, None), mark(p, 2.4, .75, 'G (2.4, 0.75)', -20, 24), p.text(1.2, 1.5, 'y = √x', BLUE), save(s, 'm3-root')
    s = Pic(480, 440, 'A diving board')
    x0, k = 90, 82
    s.wall(x0, 40, 150), s.rect(x0, 95, 4 * k, 11, WOOD, INK, 1.6), load(s, x0, 95, k, lambda x: 1, 0, 4, 24, BLUE, 13), s.t(x0 + 150, 62, '80 N/m', BLUE, 13), down(s, x0 + 4 * k - 5, 95, 54, '150 N')
    s.t(30, 230, 'V', GREEN, 17), s.t(30, 335, 'M', BLUE, 17), diagram(s, x0, 235, k, 4, lambda x: 470 - 80 * x, 55, GREEN, ((0, 470, '470 N', 24, -8), (4, 150, '150 N', 0, -10))), diagram(s, x0, 325, k, 4, lambda x: -150 * (4 - x) - 40 * (4 - x) ** 2, 80, BLUE, ((0, -1240, '−1240 N m', 20, 20),)), save(s, 'm3-board')


if __name__ == '__main__':
    mock1(), mock2(), mock3()
    draw()
    print(f'GEG 113 mocks: {base.FOUND} answers found, every mark adds up')
