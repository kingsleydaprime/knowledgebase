"""Check every number and mark in the three GEG 117 mock exams, then draw their pictures.

    python3 scripts/diagrams/geg117_mocks.py

Run from the vault root. Papers: old-unilag-systems-engineering/100l/geg-117-mock-exam-1.md to -3.md. Every answer is
worked out here on its own, then looked for in the solution. Output: mathematics/images/geg117-*.svg.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ssg141_mocks as base  # noqa: E402
from calculus_100 import BLUE, E, GREEN, GREY, INK, ORANGE, OUT, PI, RED, Plot, area, cos, d1, d2, exp, inflection, ln, near, sin, sqrt, tan, turning  # noqa: E402
from calculus_117 import SIN, at, curves, fits, lim, middle, taylor, travelled  # noqa: E402
from ssg141_mocks import has  # noqa: E402
from svgkit import Svg  # noqa: E402

TOPICS = ('02-limit-of-function/01-definition', '04-continuity/01-definition', '06-defining-derivative/01-definition', '07-derivative-rules/01-rules',
          '08-applications/01-related-rates', '09-mean-value-theorems/01', '10-curve-sketching/01', '11-lhopitals-rule/01', 'taylor-and-maclaurin-series-', '01-kinematics-of-a-particle-1')


def paper(n):
    return base.paper(n, 'geg-117', TOPICS)


def same(f, df, xs=(.3, .7, 1.1, 1.4)):
    """df is the derivative of f."""
    for x in xs:
        near(d1(f, x), df(x), 1e-4)


def best(f, a, b, x, sign=1):
    """x gives the biggest f on [a, b] (sign=-1: the smallest)."""
    assert all(sign * f(x) >= sign * f(a + (b - a) * k / 5000) - 1e-9 for k in range(1, 5000))
    near(d1(f, x), 0, 1e-4)


cubic, slant, xex = (lambda x: x ** 3 - 12 * x + 16), (lambda x: x * x / (x - 1)), (lambda x: x * exp(-x))
S1, S3 = (lambda t: 2 * t ** 3 - 21 * t * t + 60 * t), (lambda t: t ** 3 - 12 * t * t + 36 * t)


def bus(t):
    return 2 * t if t < 8 else 16 if t < 28 else 16 - 4 * (t - 28)


def mock1():
    p = paper(1)
    lim(lambda x: (x * x - 2 * x - 15) / (x - 5), 5, 8), lim(lambda x: (sqrt(x + 25) - 5) / x, 0, .1), near((4e14 - 1e7) / (2e14 + 7), 2)
    has(p['1a'], 8, r'\frac{1}{10}', 2)
    a, b = 7, -6
    assert a + b == 1 and 3 * a + b == 15 and 2 != a
    has(p['1b'], a, 'b = -6', 'not differentiable')
    same(lambda x: x ** 4 * ln(x), lambda x: 4 * x ** 3 * ln(x) + x ** 3), same(lambda x: (x * x + 1) / (x - 3), lambda x: (x * x - 6 * x - 1) / (x - 3) ** 2)
    same(lambda x: cos(x ** 3 + 1), lambda x: -3 * x * x * sin(x ** 3 + 1)), same(lambda x: 2 * x * x - 5 * x, lambda x: 4 * x - 5)
    has(p['2a'], r'4x^3\ln x + x^3', r'\frac{x^2 - 6x - 1}{(x - 3)^2}', r'-3x^2\sin(x^3 + 1)'), has(p['2b'], '4x - 5')
    h = lambda t: (12 * (8 * PI / 12 + 2 * t) / PI) ** (1 / 3)  # noqa: E731  the depth, from the volume, 2 m at t = 0
    near(h(0), 2), near(d1(h, 0), 2 / PI)
    has(p['3a'], f'{2 / PI:.3f}')
    S = lambda x: x * x + 4 * x * 32 / x ** 2  # noqa: E731
    best(S, .5, 20, 4, -1)
    assert S(4) == 48 and 32 / 16 == 2
    has(p['3b'], '4 m', '2 m', '48 m')
    assert middle(lambda x: x ** 3 - 2 * x * x, 0, 2, [4 / 3]) == 0
    has(p['4a'], r'c = \dfrac43')
    turning(cubic, -2, 32, 'max'), turning(cubic, 2, 0, 'min'), inflection(cubic, 0, 16)
    assert cubic(-4) == 0 and all(cubic(x) == (x - 2) ** 2 * (x + 4) for x in range(-6, 7))
    has(p['4b'], 'x = 2', 'x = -4', '(-2, 32)', '(2, 0)', '(0, 16)')
    lim(lambda x: (exp(4 * x) - 1) / sin(2 * x), 0, 2), lim(lambda x: (1 - cos(3 * x)) / x ** 2, 0, 4.5), lim(lambda x: x * x * ln(x), 0, 0, 1)
    has(p['5a'], 2, r'\frac92', 0)
    c = taylor([0, 2, -4, 16])
    assert c[1:3] == [2, -2] and c[3] * 3 == 8
    fits(c, lambda x: ln(1 + 2 * x), h=.01)
    assert f'{at(c, .05):.4f}' == '0.0953' == f'{ln(1.1):.4f}'
    has(p['5b'], r'2x - 2x^2 + \frac83x^3', '0.0953')
    near(d1(S1, 2), 0), near(d1(S1, 5), 0), near(d2(S1, 3.5), 0, 1e-3), near(travelled(S1, 0, 6), 90, 1e-3)
    assert [S1(t) for t in (0, 2, 5, 6)] == [0, 52, 25, 36]
    has(p['6a'], 't = 2 s', 't = 5 s', '3.5 s', '90 m')
    near(area(bus, 0, 32), 416, 1e-3)
    assert bus(8) == 16 and bus(32) == 0
    has(p['6b'], '16 m/s', '416 m')


def mock2():
    p = paper(2)
    lim(lambda x: (x * x + x - 12) / (x - 3), 3, 7)
    g = lambda x: exp(x) + x - 3  # noqa: E731
    assert g(0) == -2 and f'{g(1):.3f}' == '0.718'
    has(p['1a'], 'k = 7', -2, '0.718', 'intermediate value theorem')
    lim(lambda x: (1 / (x + 3) - .25) / (x - 1), 1, -1 / 16)
    has(p['1b'], r'-\frac{1}{16}', 'is differentiable', "g'(1) = 2")
    near(middle(ln, 1, E, [E - 1]), 1 / (E - 1))
    assert f'{E - 1:.2f}' == '1.72' and all(abs(sin(a / 3) - sin(b / 3)) <= abs(a - b) / 3 + 1e-12 for a in range(-20, 20) for b in range(-20, 20))
    has(p['2a'], 'e - 1', r'\le |b - a|')
    r = lambda t: (3 * (500 * PI / 3 + 100 * t) / (4 * PI)) ** (1 / 3)  # noqa: E731
    near(r(0), 5), near(d1(r, 0), 1 / PI), near(d1(lambda t: 4 * PI * r(t) ** 2, 0), 40)
    has(p['2b'], f'{1 / PI:.3f}', '40 cm')
    P = lambda x: x * x * (30 - x)  # noqa: E731
    best(P, 0, 30, 20)
    assert P(20) == 4000
    has(p['3a'], 'x = 20', 'y = 10', 4000)
    turning(slant, 0, 0, 'max'), turning(slant, 2, 4, 'min')
    for x in (-3, .5, 2.5, 7):
        near(slant(x), x + 1 + 1 / (x - 1)), near(d1(slant, x), x * (x - 2) / (x - 1) ** 2), near(d2(slant, x), 2 / (x - 1) ** 3, 1e-3)
    has(p['3b'], 'x = 1', 'y = x + 1', '(0, 0)', '(2, 4)')
    same(lambda x: ln(sin(x)), lambda x: 1 / tan(x)), same(lambda x: x * exp(-x * x), lambda x: (1 - 2 * x * x) * exp(-x * x)), same(tan, lambda x: 1 / cos(x) ** 2)
    has(p['4a'], r'\cot x', '(1 - 2x^2)e^{-x^2}', r'\sec^2x')
    y, y1, y2 = (lambda x: exp(2 * x) * sin(x)), (lambda x: exp(2 * x) * (2 * sin(x) + cos(x))), (lambda x: exp(2 * x) * (3 * sin(x) + 4 * cos(x)))
    same(y, y1), same(y1, y2)
    for x in (.2, 1, 2):
        near(y2(x) - 4 * y1(x) + 5 * y(x), 0)
    has(p['4b'], r'e^{2x}(2\sin x + \cos x)', r'e^{2x}(3\sin x + 4\cos x)', 0)
    lim(lambda x: (x ** 5 - 1) / (x * x - 1), 1, 2.5), lim(lambda x: 1 / x - 1 / sin(x), 0, 0)
    assert abs((1 + 4 / 1e7) ** 1e7 - E ** 4) < 1e-3
    has(p['5a'], r'\frac52', 0, 'e^4')
    c = [.5, -sqrt(3) / 2, -.25]
    fits(c, cos, PI / 3)
    v = at(c, PI / 180)
    assert f'{v:.4f}' == '0.4848' == f'{cos(61 * PI / 180):.4f}' and f'{PI / 180:.5f}' == '0.01745' and f'{sqrt(3) / 2 * PI / 180:.5f}' == '0.01511' and f'{.25 * (PI / 180) ** 2:.5f}' == '0.00008'
    has(p['5b'], r'\frac12 - \frac{\sqrt3}{2}', '0.4848')
    h = lambda t: 25 * t - 5 * t * t  # noqa: E731
    turning(h, 2.5, 31.25, 'max')
    assert h(5) == 0 and h(1) == h(4) == 20
    has(p['6a'], '31.25 m', '5 s', 't = 1 s', 't = 4 s')
    s = lambda t: 5 * sin(2 * t)  # noqa: E731
    same(s, lambda t: 10 * cos(2 * t)), same(lambda t: 10 * cos(2 * t), lambda t: -20 * sin(2 * t)), same(lambda t: 10 * cos(2 * t), lambda t: -4 * s(t))
    has(p['6b'], r'10\cos 2t', r'-20\sin 2t', 'a = -4s', '10 cm/s', 's = 0')


def mock3():
    p = paper(3)
    lim(lambda x: (x * x + 5 * x + 6) / (x + 2), -2, 1), lim(lambda x: (x - 9) / (sqrt(x) - 3), 9, 6)
    assert 2 ** 2 + 1 == 7 - 2 == 5
    has(p['1a'], 1, 6, 5, 'not differentiable')
    f = lambda x: (x * x - 4) / (x * x - 5 * x + 6)  # noqa: E731
    lim(f, 2, -4, tol=1e-2)
    assert abs(f(3.0001)) > 1e4
    has(p['1b'], -4, 'removable', 'infinite')
    same(sqrt, lambda x: 1 / (2 * sqrt(x))), has(p['2a'], r'\frac{1}{2\sqrt x}')
    same(lambda x: x ** 3 * exp(2 * x), lambda x: x * x * (3 + 2 * x) * exp(2 * x)), same(lambda x: ln((1 + x) / (1 - x)), lambda x: 2 / (1 - x * x), (.1, .4, .7)), same(lambda x: sin(3 * x) ** 2, lambda x: 3 * sin(6 * x))
    has(p['2b'], 'x^2(3 + 2x)e^{2x}', r'\frac{2}{1 - x^2}', r'3\sin 6x')
    assert middle(lambda x: x + 4 / x, 1, 4, [2]) == 0
    g = lambda x: x ** 5 + 2 * x - 4  # noqa: E731
    assert g(1) == -1 and g(2) == 32
    has(p['3a'], 'c = 2', 'exactly one', 'intermediate value theorem')
    s = lambda x: 1.5 * x / 4.5  # noqa: E731
    near(s(3) / 1.5, (3 + s(3)) / 6), near(1.2 * s(1), .4), has(p['3b'], '0.4 m/s')
    R = lambda n: (800 + 50 * n) * (100 - 5 * n)  # noqa: E731
    best(R, 0, 20, 2)
    assert R(2) == 81000 == 900 * 90
    has(p['4a'], '₦900', '₦81,000')
    turning(xex, 1, 1 / E, 'max'), inflection(xex, 2, 2 / E ** 2)
    has(p['4b'], f'(1, {1 / E:.3f})', f'(2, {2 / E ** 2:.3f})', 'y = 0')
    lim(lambda x: (exp(x) - exp(-x)) / x, 0, 2), lim(lambda x: x * x * exp(-3 * x), None, 0), lim(lambda x: x ** x, 0, 1, 1, .01)
    has(p['5a'], 2, 0, 1)
    v = at(SIN[:4], .4)
    assert f'{v:.5f}' == '0.38933' and f'{sin(.4):.5f}' == '0.38942' and sin(.4) - v < .4 ** 5 / 120 and f'{.4 ** 5 / 120:.6f}' == '0.000085'
    has(p['5b'], r'x - \frac{x^3}{6}', '0.38933', '0.000085')
    assert 20 * 10 == 2 * 10 ** 2 == 200 and 4 * 10 == 40
    has(p['6a'], 't = 10 s', '200 m', '40 m/s')
    near(d1(S3, 2), 0), near(d1(S3, 6), 0), near(d2(S3, 2), -12, 1e-3), near(d2(S3, 6), 12, 1e-3), near(d1(S3, 4), -12), near(travelled(S3, 0, 6), 64, 1e-3)
    assert (S3(0), S3(2), S3(6)) == (0, 32, 0)
    has(p['6b'], 't = 2 s', 't = 6 s', '-12 cm', '12 cm', '64 cm', '-12 cm/s')


# ------------------------------------------------------------------ pictures
def draw():
    curves('geg117-m1-pieces.svg', 'Three pieces', ((lambda x: x * x, BLUE, -1.5, 1), (lambda x: 7 * x - 6, GREEN, 1, 3), (lambda x: 2 * x + 9, ORANGE, 3, 5)), (-1.8, 5.2), (0, 20.5), range(-1, 6), (5, 10, 15, 20),
           ((-.8, 3, 'x²', BLUE), (1.35, 8.5, '7x − 6', GREEN), (4.3, 15.6, '2x + 9', ORANGE)), ((1, 1, None, dict(color=INK)), (3, 15, None, dict(color=INK))))
    s = Svg(440, 310, 'The funnel tank')
    k, x0, y0 = 40, 180, 275
    X, Y = (lambda x: x0 + k * x), (lambda y: y0 - k * y)
    s.path(f'M {X(0)} {Y(0)} L {X(-1)} {Y(2)} L {X(1)} {Y(2)} Z', 'none', 0, '#bfdbfe')
    s.path(f'M {X(-3)} {Y(6)} L {X(0)} {Y(0)} L {X(3)} {Y(6)}', INK, 2.6), s.line(X(-3), Y(6), X(3), Y(6), INK, 1.6)
    s.line(X(0), Y(6), X(3), Y(6), GREEN, 3.5), s.text(X(1.5), Y(6) + 20, '3 m', size=14, color=GREEN, weight='700')
    s.line(X(0), Y(2), X(1), Y(2), BLUE, 3.5), s.text(X(1) + 10, Y(2) + 5, 'r = 1 m', size=14, color=BLUE, anchor='start', weight='700')
    s.line(X(-3) - 20, Y(0), X(-3) - 20, Y(6), GREY, 1.6), s.text(X(-3) - 30, Y(3), '6 m', size=14, anchor='end', weight='700')
    s.line(X(-1) - 16, Y(0), X(-1) - 16, Y(2), BLUE, 1.6), s.text(X(-1) - 24, Y(1) + 12, 'h = 2 m', size=14, color=BLUE, anchor='end', weight='700')
    s.save('geg117-m1-cone.svg', OUT)
    curves('geg117-m1-cubic.svg', 'y = x³ − 12x + 16', ((cubic, BLUE, None, None),), (-5, 4.6), (-12, 40), range(-4, 5), (-10, 10, 20, 30), (),
           ((-2, 32, 'max (−2, 32)', dict(dx=0, dy=-10, anchor='middle')), (2, 0, 'min (2, 0)', dict(dx=0, dy=-12, anchor='middle')), (0, 16, 'inflection (0, 16)', dict(dx=10, dy=-4)), (-4, 0, '(−4, 0)', dict(dx=-8, dy=-9, anchor='end'))), size=(520, 330))
    curves('geg117-m1-motion.svg', 'Where the particle is', ((S1, BLUE, 0, 6),), (0, 6.6), (0, 62), range(1, 7), (10, 20, 30, 40, 50), (),
           ((2, 52, '52 m', dict(dx=0, dy=-11, anchor='middle')), (5, 25, '25 m', dict(dx=0, dy=22, anchor='middle')), (6, 36, '36 m', dict(dx=8, dy=4))), xlab='t')
    curves('geg117-m1-bus.svg', 'The bus', ((bus, GREEN, 0, 32),), (0, 34), (0, 20), (8, 16, 28, 32), (4, 8, 12, 16), ((5.7, 3, '64 m', GREEN), (18, 7, '320 m', GREEN), (29.3, 3, '32', GREEN)), xlab='t', shade=((bus, 0, 32, GREEN),), segs=((8, 0, 8, 16), (28, 0, 28, 16)))
    curves('geg117-m2-join.svg', 'A smooth join', ((lambda x: x * x, BLUE, -1.4, 1), (lambda x: 2 * x - 1, GREEN, 1, 2.6)), (-1.6, 2.8), (-.4, 4.4), (-1, 1, 2), (1, 2, 3, 4), ((-.75, 1.3, 'x²', BLUE), (2.45, 2.9, '2x − 1', GREEN)), ((1, 1, 'slope 2 from both sides', dict(dx=10, dy=14)),))
    curves('geg117-m2-slant.svg', 'y = x²/(x − 1)', ((slant, BLUE, -4.5, .999), (slant, BLUE, 1.001, 6)), (-4.5, 6), (-6, 9.5), range(-4, 7), (-4, -2, 2, 4, 6, 8), ((4.5, 4.4, 'y = x + 1', ORANGE), (1.6, -5, 'x = 1', ORANGE)),
           ((0, 0, 'max (0, 0)', dict(color=GREEN, dx=-10, dy=-24, anchor='end')), (2, 4, 'min (2, 4)', dict(color=GREEN, dx=0, dy=-14))), size=(520, 360), segs=((-4.5, -3.5, 6, 7, ORANGE), (1, -6, 1, 9.5, ORANGE)))
    curves('geg117-m2-ball.svg', 'Up and down', ((lambda t: 25 * t - 5 * t * t, BLUE, 0, 5),), (0, 5.6), (0, 37), range(1, 6), (10, 20, 30), (),
           ((2.5, 31.25, '31.25 m', dict(dx=0, dy=-11, anchor='middle')), (1, 20, '1 s', dict(dx=-10, dy=-6, anchor='end')), (4, 20, '4 s', dict(dx=10, dy=-6)), (5, 0, None)), xlab='t', segs=((0, 20, 5.6, 20, GREY),))
    curves('geg117-m3-corner.svg', 'A corner at 2', ((lambda x: x * x + 1, BLUE, -.5, 2), (lambda x: 7 - x, GREEN, 2, 6)), (-.8, 6.2), (0, 6.2), range(1, 7), range(1, 7), ((.75, 2.6, 'x² + 1', BLUE), (4.6, 3.4, '7 − x', GREEN)), ((2, 5, '(2, 5)', dict(dx=8, dy=-8)),))
    s = Svg(540, 260, 'The shadow')
    k, y0 = 32, 215                                                       # child 9 m from the lamp, so the shadow is 3 m
    X = lambda x: 60 + k * x  # noqa: E731
    s.line(30, y0, 520, y0, INK, 2.5), s.line(X(0), y0, X(0), y0 - 6 * k, INK, 4), s.circle(X(0), y0 - 6 * k, 8, ORANGE)
    s.line(X(0), y0 - 6 * k, X(12), y0, ORANGE, 1.8, '6 4'), s.line(X(9), y0, X(9), y0 - 1.5 * k, BLUE, 6), s.line(X(9), y0, X(12), y0, GREY, 6)
    s.text(X(0) - 12, y0 - 3 * k, '6 m', size=14, anchor='end', weight='700'), s.text(X(9) - 12, y0 - .75 * k + 5, '1.5 m', size=14, color=BLUE, anchor='end', weight='700')
    s.text(X(4.5), y0 + 24, 'x', size=16, weight='700'), s.text(X(10.5), y0 + 24, 's: the shadow', size=14, color=GREY, weight='700')
    s.save('geg117-m3-shadow.svg', OUT)
    curves('geg117-m3-xex.svg', 'y = x e to the −x', ((xex, BLUE, None, None),), (-.6, 6), (-.6, .55), range(1, 7), (-.4, -.2, .2, .4), (),
           ((1, 1 / E, 'max (1, 0.368)', dict(dx=0, dy=-11, anchor='middle')), (2, 2 / E ** 2, 'inflection (2, 0.271)', dict(dx=8, dy=-8)), (0, 0, None)))
    curves('geg117-m3-chase.svg', 'The chase', ((lambda t: 20 * t, BLUE, 0, 11), (lambda t: 2 * t * t, ORANGE, 0, 11)), (0, 11.5), (0, 250), range(2, 12, 2), (50, 100, 150, 200), ((4, 112, 'car', BLUE), (6.6, 58, 'motorbike', ORANGE)), ((10, 200, 'caught: 10 s, 200 m', dict(color=INK, dx=-12, dy=-8, anchor='end')),), xlab='t')


if __name__ == '__main__':
    mock1()
    mock2()
    mock3()
    draw()
    print(f'GEG 117 mocks: marks add up, {base.FOUND} answers found, every topic in every paper')
