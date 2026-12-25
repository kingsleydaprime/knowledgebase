"""Check every number and mark in the three SSG 132 mock exams, then draw their pictures.

    python3 scripts/diagrams/ssg132_mocks.py

Run from the vault root. Papers: old-unilag-systems-engineering/100l/ssg-132-mock-exam-1.md to -3.md. Every answer is worked
out here on its own (derivatives by small steps, loads and shapes by strips), then looked for in the solution.
Output: mathematics/images/s132-*.svg and statics/images/s132-*.svg.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ssg141_mocks as base  # noqa: E402
from calculus_117 import COS, EX, at, fits, lim, middle, travelled  # noqa: E402
from mechanics_kit import BLUE, GREEN, GREY, INK, ORANGE, RED, SKY, WOOD, Pic, Plot, arrow, deg, near, rad, sqrt  # noqa: E402
from ssg141_mocks import has  # noqa: E402
from statics_132 import centre, chain, down, lami, load, mark, still, sup, supports, up, vec  # noqa: E402

TOPICS = ('04-sets/01-sets', '11-axiomatic-set-theory', '02-vectors/01-vectors-1', '05-direction-cosines', '02-limit-of-function/01-definition',
          '04-continuity/01-definition', '06-defining-derivative/01-definition', '07-derivative-rules/01-rules', '08-applications/01-related-rates',
          '01-mean-value-theorems', '01-curve-sketching', '01-lhopitals-rule', '01-vector-functions', '-taylor-and-maclaurin-series-',
          '02-equilibrium-of-coplanar-forces', '03-lamis-theorem', '05-distributed-forces', '06-centroids', '01-kinematics-of-a-particle-1')
sin, cos, exp, log = math.sin, math.cos, math.exp, math.log


def paper(n):
    return base.paper(n, 'ssg-132', TOPICS)


def d1(f, x, h=1e-5):
    return (f(x + h) - f(x - h)) / 2 / h


def d2(f, x, h=1e-4):
    return (f(x + h) - 2 * f(x) + f(x - h)) / h / h


def same(f, g, *xs):
    """g is the derivative of f."""
    for x in xs or (.4, 1.3, 2.1):
        near(d1(f, x), g(x), 1e-5 * max(1, abs(g(x))))


def flat(f, *pts):
    """Turning points (x, y, 'max' or 'min')."""
    for x, y, k in pts:
        near(f(x), y, 1e-9), near(d1(f, x), 0, 1e-6)
        assert (d2(f, x) < 0) == (k == 'max') and abs(d2(f, x)) > .1


def best(f, a, b, x, v, sign=1):
    """x is where f is greatest (sign 1) or least (sign -1) in [a, b]."""
    got = max((a + (b - a) * i / 20000 for i in range(1, 20000)), key=lambda t: sign * f(t))
    near(got, x, 2e-3 * (b - a)), near(f(x), v, 1e-6)


def power(A):
    out = [frozenset()]
    for a in A:
        out += [s | {a} for s in out]
    return set(out)


def pull(*fs):
    x, y = sum(f[0] for f in fs), sum(f[1] for f in fs)
    return x, y, math.hypot(x, y), f'{deg(math.atan2(y, x)):.1f}'


def meet(W, a, b, c):
    """Three forces at a point: W is between the angles, and a, b, c are opposite T1, T2 and W."""
    k = W / sin(rad(c))
    T1, T2 = k * sin(rad(a)), k * sin(rad(b))
    assert a + b + c == 360
    still(vec(W, 0), vec(T1, b), vec(T2, -a), tol=1e-9)
    return T1, T2


def mock1():
    p = paper(1)
    U = set(range(1, 11))
    A, B = {2, 3, 5, 7}, {v for v in U if v % 2}
    assert A | B == {1, 2, 3, 5, 7, 9} and A - B == {2} and U - (A | B) == (U - A) & (U - B) == {4, 6, 8, 10} and U - A == {1, 4, 6, 8, 9, 10} and U - B == {2, 4, 6, 8, 10}
    has(p['1a'], '1, 2, 3, 5, 7, 9', '2', '4, 6, 8, 10')
    two = frozenset({2})
    assert {2, 1} == {1, 2} != {1, two} and len(power({1, two})) == 4
    has(p['1b'], 'same elements', 'is equal', 'is not')
    v = (2, 1, 2)
    assert math.hypot(*v) == 3 and tuple(90 * c / 3 for c in v) == (60, 30, 60)
    has(p['1c'], '(2, 1, 2)', '3 m', '(60, 30, 60)')
    lim(lambda x: (x * x - 9) / (x - 3), 3, 6, tol=.02), lim(lambda x: (2 * x * x + 1) / (x * x - 5), None, 2)
    has(p['2a'], '6', 'k = 6', '2')
    same(lambda x: x * x + 3 * x, lambda x: 2 * x + 3)
    has(p['2b'], '2x + 3', 'the limit does not exist')
    same(lambda x: x ** 3 * log(x), lambda x: 3 * x * x * log(x) + x * x), same(lambda x: sin(4 * x ** 3), lambda x: 12 * x * x * cos(4 * x ** 3), .3, .8), same(lambda x: exp(2 * x) / (x + 1), lambda x: exp(2 * x) * (2 * x + 1) / (x + 1) ** 2)
    has(p['2c'], '3x^2\\ln x + x^2', '12x^2\\cos(4x^3)', 'e^{2x}(2x + 1)')
    near(d1(lambda t: math.pi * (.5 * t) ** 2, 12), 18.85, .01), near(d1(lambda t: 2 * math.pi * .5 * t, 12), 3.1416, 1e-4)
    has(p['3a'], '18.8', '3.14')
    best(lambda y: y * (60 - 1.5 * y), 0, 40, 20, 600)
    has(p['3b'], '20 m', '30 m', '600')
    near(middle(lambda x: x ** 3 + x, 0, 3, [sqrt(3)]), 10)
    has(p['3c'], '1.73')
    f = lambda x: x ** 3 - 6 * x * x + 9 * x  # noqa: E731
    flat(f, (1, 4, 'max'), (3, 0, 'min')), near(d2(f, 2), 0, 1e-4), near(f(2), 2)
    has(p['4a'], 'x = 0', 'x = 3', '(1, 4)', '(3, 0)', '(2, 2)')
    lim(lambda x: (exp(x) - 1 - x) / x / x, 0, .5), fits(EX[:4], exp), near(at(EX[:3], .1), 1.105)
    has(p['4b'], 'tfrac12', '1.105')
    x, y, R, a = pull((10, 0), (0, 7), (-4, 0), (0, 1))
    assert (x, y, R, a) == (6, 8, 10, '53.1')
    has(p['5a'], '10 N', '53.1°')
    T1, T2 = lami(120, 45, 60)
    assert (f'{T1:.1f}', f'{T2:.1f}') == ('62.1', '87.8')
    has(p['5b'], '62.1 N', '87.8 N')
    a, b, *_ = supports(6, lambda x: 100, ((300, 2),))
    near(a, 500, .01), near(b, 400, .01)
    has(p['5c'], '600 N', '400 N', '500 N')
    A, x, y = centre(lambda x, y: y <= 2 or x <= 4, 0, 8, 0, 6)
    near(A, 32, .1), near(x, 3, .02), near(y, 2.5, .02)
    has(p['6a'], '3 cm', '2.5 cm')
    v = lambda t: 2 * t if t < 5 else 10 if t < 15 else 10 - 2.5 * (t - 15)  # noqa: E731
    near(sum(v((i + .5) / 100) / 100 for i in range(1900)), 145, .01), near(v(19), 0)
    has(p['6b'], '10 m/s', '2.5 m/s', '145 m')
    vel = [d1(g, 1) for g in (lambda t: t * t, lambda t: t ** 3, lambda t: 6 * t)]
    near(math.hypot(*vel), 7, 1e-6), near(d2(lambda t: t ** 3, 1), 6, 1e-4)
    has(p['6c'], '(2, 3, 6)', '7 m/s', '(2, 6, 0)')


def mock2():
    p = paper(2)
    s = lambda t: t ** 3 - 6 * t * t + 9 * t  # noqa: E731
    near(d1(s, 1), 0, 1e-6), near(d1(s, 3), 0, 1e-6), near(d2(s, 4), 12, 1e-3), near(travelled(s, 0, 4), 12, 1e-3)
    has(p['1a'], '1 s', '3 s', '12 m/s', '12 m')
    for t in (0, .3, 1.7):
        r = (lambda u: 4 * cos(3 * u), lambda u: 4 * sin(3 * u))
        near(math.hypot(*(d1(g, t) for g in r)), 12, 1e-6), [near(d2(g, t), -9 * g(t), 1e-3) for g in r]
    has(p['1b'], '-12\\sin3t', '12 m/s', '-9')
    A, x, y = centre(lambda x, y: not (x > 4 and y > 2), 0, 6, 0, 4)
    near(A, 20, .1), near(x, 2.6, .02), near(y, 1.8, .02)
    has(p['1c'], '2.6 cm', '1.8 cm')
    assert 35 + 28 - (60 - 8) == 11 and 24 + 17 == 41 == 52 - 11
    has(p['2a'], '11', '41', '8')
    has(p['2b'], 'x \\notin x', 'separation')
    near(.25 + .25 + cos(rad(45)) ** 2, 1), near(200 * cos(rad(45)), 141.4, .1)
    has(p['2c'], '45°', '(100, 100, 141)')
    T, N = 80 / cos(rad(40)), 80 * math.tan(rad(40))
    still(vec(T, 130), (N, 0), (0, -80), tol=1e-9)
    assert (f'{T:.1f}', f'{N:.1f}') == ('104.4', '67.1')
    has(p['3a'], '104 N', '67.1 N')
    x, y, R, a = pull((8, 0), vec(6, 60), vec(4, 120))
    near(x, 9), near(y, 8.66, .001)
    assert f'{R:.1f}' == '12.5' and a == '43.9'
    has(p['3b'], '12.5 N', '43.9°')
    a, b, *_ = supports(6, lambda x: 50 * x, ((200, 3),))
    near(a, 400, .01), near(b, 700, .01)
    has(p['3c'], '900 N', '700 N', '400 N')
    lim(lambda x: sin(3 * x) / x, 0, 3)
    assert 2 * 3 - 1 == 2 ** 2 + 1
    has(p['4a'], '3', '3')
    same(lambda x: 1 / x, lambda x: -1 / x / x)
    g = lambda x: x * x if x <= 1 else 2 * x - 1  # noqa: E731
    near(d1(g, 1), 2, 1e-4), near((g(1) - g(1 - 1e-6)) / 1e-6, 2, 1e-4)
    has(p['4b'], '-1/x^2', 'yes')
    same(lambda x: x * x * cos(x), lambda x: 2 * x * cos(x) - x * x * sin(x)), same(lambda x: log(5 * x * x + 1), lambda x: 10 * x / (5 * x * x + 1)), same(lambda x: sin(x) / x, lambda x: (x * cos(x) - sin(x)) / x / x)
    has(p['4c'], '2x\\cos x - x^2\\sin x', '10x', 'x\\cos x - \\sin x')
    assert middle(lambda x: x * x - 10 * x + 16, 2, 8, [5]) == 0 and 210 / 2.5 == 84
    has(p['5a'], 'c = 5', '84 km/h')
    near(d1(lambda t: math.hypot(80 + 4 * t, 60), 0), 3.2, 1e-6)
    has(p['5b'], '3.2 m/s')
    best(lambda x: x * (12 - 2 * x) ** 2, 0, 6, 2, 128)
    has(p['5c'], 'x = 2', '128 cm')
    f = lambda x: 2 * x / (x * x + 1)  # noqa: E731
    flat(f, (1, 1, 'max'), (-1, -1, 'min')), lim(f, None, 0, tol=.05), same(f, lambda x: 2 * (1 - x * x) / (x * x + 1) ** 2)
    has(p['6a'], '(0, 0)', 'y = 0', '(1, 1)', '(-1, -1)')
    lim(lambda x: (1 - cos(2 * x)) / x / x, 0, 2)
    h = math.pi / 90
    near(.5 - sin(math.pi / 3) * h - .25 * h * h, cos(rad(62)), 1e-5)
    assert f'{cos(rad(62)):.4f}' == '0.4695' and f'{h:.5f}' == '0.03491'
    has(p['6b'], '2', '0.5 - 0.8660h - 0.25h^2', '0.4695')


def mock3():
    p = paper(3)
    v = (2 * 2, 2 ** 2, 7)
    assert math.hypot(*v) == 9
    has(p['1a'], '(4, 4, 7)', '9 m/s', '49, 49, 79')
    best(lambda r: 2 * math.pi * r * r + 500 * math.pi / r, .5, 20, 5, 150 * math.pi, -1)
    has(p['1b'], '5 cm', '10 cm')
    r = lambda t: (.75 / math.pi * (500 * math.pi / 3 + 100 * t)) ** (1 / 3)  # noqa: E731
    near(r(0), 5), near(d1(r, 0), .3183, 1e-4), near(d1(lambda t: 4 * math.pi * r(t) ** 2, 0), 40, 1e-4)
    has(p['1c'], '0.318 cm/s', '40 cm')
    parts = {'M': 19, 'P': 16, 'C': 14, 'MP': 9, 'MC': 6, 'PC': 4, 'MPC': 6}
    n = lambda *k: sum(v for q, v in parts.items() if all(c in q for c in k))  # noqa: E731
    assert (n('M'), n('P'), n('C'), n('M', 'P'), n('M', 'C'), n('P', 'C')) == (40, 35, 30, 15, 12, 10) and 80 - sum(parts.values()) == 6 and 19 + 16 + 14 == 49
    has(p['2a'], '6', '49')
    num = [frozenset()]
    for _ in range(4):
        num.append(num[-1] | {num[-1]})
    assert num[4] == frozenset(num[:4]) and num[2] in num[4] and num[2] <= num[4]
    has(p['2b'], '0, 1, 2, 3', 'separation', 'x \\in A \\mid x \\notin B')
    assert all(sqrt(1 + x) < 1 + x / 2 for x in (1e-3, .1, 1, 50))
    has(p['2c'], '\\sqrt{1 + x} < 1')
    lim(lambda x: (sqrt(x) - 2) / (x - 4), 4, .25)
    f = lambda x: x ** 3 + x - 5  # noqa: E731
    assert f(1) == -3 and f(2) == 5
    has(p['3a'], '14', 'continuous')
    same(sqrt, lambda x: .5 / sqrt(x))
    has(p['3b'], '1/2\\sqrt x', 'there is no limit')
    same(lambda x: exp(3 * x) * cos(x), lambda x: exp(3 * x) * (3 * cos(x) - sin(x))), same(lambda x: (x * x + 3) ** 5, lambda x: 10 * x * (x * x + 3) ** 4), same(lambda x: log(x) / x / x, lambda x: (1 - 2 * log(x)) / x ** 3)
    has(p['3c'], 'e^{3x}(3\\cos x - \\sin x)', '10x(x^2 + 3)^4', '1 - 2\\ln x')
    f = lambda x: x ** 4 - 2 * x * x  # noqa: E731
    flat(f, (0, 0, 'max'), (1, -1, 'min'), (-1, -1, 'min')), near(d2(f, 1 / sqrt(3)), 0, 1e-4), near(f(1 / sqrt(3)), -5 / 9), near(f(sqrt(2)), 0)
    has(p['4a'], '1.41', '(0, 0)', '(1, -1)', '(-1, -1)', '0.577, -0.556')
    near(100 ** 2 / exp(100), 0, 1e-30), fits(COS[:5], cos)
    assert f'{at(COS[:5], .5):.4f}' == f'{cos(.5):.4f}' == '0.8776'
    has(p['4b'], '0', '0.8776')
    a = math.asin(5 / 13)
    near(130 * sin(a), 50), near(130 * cos(a), 120)
    has(p['5a'], '50 N', '120 N')
    P, Q = meet(50, 120, 140, 100)
    assert (f'{P:.1f}', f'{Q:.1f}') == ('44.0', '32.6')
    has(p['5b'], '44.0 N', '32.6 N')
    x, y, R, a = pull((12, 0), (0, 20), (-5, 0), (0, 4))
    assert (x, y, R, a) == (7, 24, 25, '73.7')
    has(p['5c'], '25 N', '73.7°')
    a, b, *_ = supports(8, lambda x: 150 * (x > 4), ((200, 4),))
    near(a, 250, .01), near(b, 550, .01)
    has(p['6a'], '600 N', '550 N', '250 N')
    A, x, y = centre(lambda x, y: y <= 4 - x * x, 0, 2, 0, 4)
    near(A, 16 / 3, .01), near(x, .75, .01), near(y, 1.6, .01)
    has(p['6b'], '0.75', '1.6')
    near(25 + 20 * 5 - 5 * 25, 0), near(25 + 20 * 2 - 5 * 4, 45)
    has(p['6c'], '45 m', '5 s', '30 m/s')


def save(s, n, where='mathematics'):
    s.save('s132-' + n + '.svg', where + '/images')


def curve(n, f, xr, yr, xt, yt, dots, title, size=(480, 330)):
    s = Pic(*size, title)
    p = Plot(s, (40, 20, size[0] - 80, size[1] - 50), xr, yr, xt, yt)
    p.curve(f, *xr)
    for x, y, lab, dx, dy, anchor in dots:
        p.dot(x, y, lab, RED, dx=dx, dy=dy, anchor=anchor)
    save(s, n)


def plank(n, L, k, draw, forces, ends, dims, title):
    s = Pic(round(L * k + 110), 290, title)
    s.rect(55, 150, L * k, 12, WOOD, INK, 1.6)
    draw(s, 55, 150, k)
    for x, h, lab in forces:
        down(s, 55 + k * x, 150, h, lab)
    up(s, 59, 162, ends[0]), up(s, 51 + L * k, 162, ends[1]), s.t(38, 160, 'A'), s.t(72 + L * k, 160, 'B')
    for j, (x, lab) in enumerate(dims):
        s.dim(55, 248 + 24 * j, 55 + k * x, 248 + 24 * j, lab, 13, BLUE)
    save(s, n, 'statics')


def draw():
    s = Pic(440, 260, 'Two pens')
    s.rect(60, 30, 330, 180, '#dcfce7', INK, 3), s.line(225, 30, 225, 210, INK, 3), s.dim(60, 232, 390, 232, 'x', 14, BLUE), s.t(42, 126, 'y', BLUE)
    save(s, 'm1-pens')
    curve('m1-cubic', lambda x: x ** 3 - 6 * x * x + 9 * x, (-.4, 4.4), (-1.5, 6), (1, 2, 3, 4), (2, 4), ((1, 4, 'max (1, 4)', 0, -14, 'middle'), (2, 2, '(2, 2)', 12, -4, 'start'), (3, 0, 'min (3, 0)', 0, 36, 'middle')), 'A cubic')
    s = Pic(440, 330, 'Four pulls, tip to tail')
    q = chain(s, 80, 290, ((10, 0, '10 N', BLUE, (0, 22)), (0, 7, '7 N', GREEN, (26, 0)), (-4, 0, '4 N', ORANGE, (10, -12)), (0, 1, '1 N', '#7c3aed', (24, 0))), 28)
    arrow(s, *q[0], *q[-1], RED, 3.4), s.t(146, 170, '10 N', RED), s.arc(80, 290, 48, 0, 53.1, INK), s.t(146, 268, '53.1°', size=13), near(math.dist(q[0], q[-1]), 280)
    save(s, 'm1-polygon', 'statics')
    plank('m1-beam', 6, 72, lambda s, x, y, k: (load(s, x, y, k, lambda t: 1, 0, 6, 42, BLUE, 13), s.t(x + 330, y - 54, '100 N/m', BLUE, 13)), ((2, 88, '300 N'),), ('500 N', '400 N'), ((2, '2 m'),), 'A shelf')

    def shape(n, w, h, k, xt, yt, title):
        s = Pic(round(w * k + 90), round(h * k + 70), title)
        return s, Plot(s, (40, 20, w * k, h * k), (0, w), (0, h), xt, yt)
    s, p = shape('m1-step', 9, 7, 42, (4, 8), (2, 6), 'A step')
    s.poly([p.P(*q) for q in ((0, 0), (8, 0), (8, 2), (0, 2))], BLUE, INK, 2, .3), s.poly([p.P(*q) for q in ((0, 2), (4, 2), (4, 6), (0, 6))], GREEN, INK, 2, .3), p.seg(4, 1, 2, 4, GREY), mark(p, 4, 1, '(4, 1)', c=BLUE), mark(p, 2, 4, '(2, 4)', c=GREEN), mark(p, 3, 2.5, 'G (3, 2.5)', -10, 5, anchor='end')
    save(s, 'm1-step', 'statics')
    s, p = shape('m2-corner', 7, 5, 56, (4, 6), (2, 4), 'A corner cut off')
    s.poly([p.P(*q) for q in ((0, 0), (6, 0), (6, 2), (4, 2), (4, 4), (0, 4))], SKY), p.seg(4, 4, 6, 4, GREY), p.seg(6, 2, 6, 4, GREY), mark(p, 5, 3, 'cut off', -22, -12, GREY), mark(p, 3, 2, '(3, 2)', 10, -6, BLUE), mark(p, 2.6, 1.8, 'G (2.6, 1.8)', -10, 20, anchor='end')
    save(s, 'm2-corner', 'statics')
    s = Pic(480, 330, 'Three pulls, tip to tail')
    q = chain(s, 70, 285, ((8, 0, '8 N', BLUE, (0, 22)), (*vec(6, 60), '6 N', GREEN, (28, 6)), (*vec(4, 120), '4 N', ORANGE, (26, -4))), 27)
    arrow(s, *q[0], *q[-1], RED, 3.4), s.t(168, 158, '12.5 N', RED), s.arc(70, 285, 52, 0, 43.9, INK), s.t(144, 266, '43.9°', size=13)
    save(s, 'm2-polygon', 'statics')
    plank('m2-beam', 6, 72, lambda s, x, y, k: (load(s, x, y, k, lambda t: t, 0, 6, 90, BLUE, 11), s.t(x + 6 * k - 6, y - 100, '300 N/m', BLUE, 13)), ((3, 78, '200 N'), (4, 112, '900 N')), ('400 N', '700 N'), ((4, '4 m'),), 'A growing load')
    s = Pic(520, 350, 'A kite')
    x, y = 60, 312
    s.line(x, y, x + 360, y, GREY, 1.6, '6 5'), s.line(x + 360, y, x + 360, y - 270, GREY, 1.6, '6 5'), s.line(x, y, x + 360, y - 270, INK, 2.4), s.poly([(x + 360, y - 292), (x + 378, y - 270), (x + 360, y - 236), (x + 342, y - 270)], '#fca5a5'), arrow(s, x + 384, y - 270, x + 432, y - 270, BLUE), s.t(x + 410, y - 282, '4 m/s', BLUE, 13), s.t(x + 165, y - 140, '100 m', INK, anchor='end'), s.t(x + 180, y + 24, 'x = 80 m', GREY), s.t(x + 370, y - 130, '60 m', GREY, anchor='start')
    save(s, 'm2-kite')
    curve('m2-curve', lambda x: 2 * x / (x * x + 1), (-5, 5), (-1.6, 1.6), (-4, -2, 2, 4), (-1, 1), ((1, 1, 'max (1, 1)', 0, -12, 'middle'), (-1, -1, 'min (−1, −1)', 0, 24, 'middle')), 'Up, then fading away', (540, 270))
    s = Pic(480, 380, 'Three subjects')
    s.rect(15, 15, 450, 350, '#ffffff', INK, 1.6)
    for x, y, c in ((185, 145, SKY), (295, 145, WOOD), (240, 235, '#bbf7d0')):
        s.add(f'<circle cx="{x}" cy="{y}" r="98" fill="{c}" fill-opacity=".55" stroke="{INK}" stroke-width="2"/>')
    for v, x, y in ((19, 140, 125), (16, 340, 125), (14, 240, 300), (9, 240, 110), (6, 172, 215), (4, 308, 215), (6, 430, 340)):
        s.t(x, y, str(v), size=19)
    s.t(240, 185, '6', RED, 21), s.t(80, 50, 'Maths, 40', BLUE, 13.5), s.t(400, 50, 'Physics, 35', '#b45309', 13.5), s.t(95, 335, 'Chemistry, 30', GREEN, 13.5)
    save(s, 'm3-venn')
    curve('m3-w', lambda x: x ** 4 - 2 * x * x, (-1.75, 1.75), (-1.5, 2), (-1, 1), (-1, 1), ((0, 0, 'max (0, 0)', 10, -12, 'start'), (1, -1, 'min (1, −1)', 0, 24, 'middle'), (-1, -1, 'min (−1, −1)', 0, 24, 'middle'), (1 / sqrt(3), -5 / 9, None, 0, 0, 'start'), (-1 / sqrt(3), -5 / 9, None, 0, 0, 'start')), 'A W')
    s = Pic(400, 340, 'Three strings on a ring')
    x, y = 200, 160
    for a, n, c, L in ((90, 'P', BLUE, 118), (-10, 'Q', GREEN, 100), (-130, 'R', RED, 130)):
        s.arr(x, y, a, L, n, c)
    s.arc(x, y, 34, -7, 87, INK), s.t(x + 48, y - 36, '100°', size=13), s.arc(x, y, 40, -127, -13, INK), s.t(x + 34, y + 58, '120°', size=13), s.arc(x, y, 34, 93, 227, INK), s.t(x - 58, y - 16, '140°', size=13), s.ball(x, y, 8, fill='#ffffff')
    save(s, 'm3-ring', 'statics')
    plank('m3-beam', 8, 54, lambda s, x, y, k: (load(s, x, y, k, lambda t: 1, 4, 8, 50, '#b45309'), s.t(x + 7.2 * k, y - 60, '150 N/m', '#b45309', 13)), ((4, 58, '200 N'), (6, 88, '600 N')), ('250 N', '550 N'), ((6, '6 m'),), 'Sand on half a plank')
    s = Pic(420, 340, 'Under a falling curve')
    p = Plot(s, (40, 20, 330, 280), (0, 2.5), (0, 4.6), (1, 2), (2, 4))
    f = lambda x: 4 - x * x  # noqa: E731
    p.shade(f, 0, 2), p.curve(f, 0, 2), mark(p, .75, 1.6, 'G (0.75, 1.6)', 10, 5), p.text(1.75, 2.9, 'y = 4 − x²', BLUE)
    save(s, 'm3-area', 'statics')


if __name__ == '__main__':
    mock1(), mock2(), mock3()
    draw()
    print(f'SSG 132 mocks: {base.FOUND} answers found, every mark adds up')
