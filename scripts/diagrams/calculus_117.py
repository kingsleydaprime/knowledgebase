"""Check the numbers in the mean value theorem, L'Hôpital, Taylor and kinematics lessons, then draw their pictures.

    python3 scripts/diagrams/calculus_117.py

Run from the vault root. Lessons: mathematics/06-calculus/02-calculus-1/09 and 11, 08-real-analysis/07 and 08, and
rigid-body-dynamics/01-kinematics-of-a-particle/01 and 02. Limits, slopes, coefficients and motions are worked out here on
their own. Output: mathematics/images/mvt-*.svg, lhop-*.svg, tay-*.svg and rigid-body-dynamics/images/kin-*.svg.
"""
import math
import os
import sys
from fractions import Fraction as F

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from calculus_100 import BLUE, E, GREEN, GREY, INK, ORANGE, OUT, PI, RED, Plot, area, cos, d1, exp, ln, near, sin, sqrt, tan  # noqa: E402
from series_100 import divide, mult  # noqa: E402
from svgkit import Svg  # noqa: E402

KIN = 'rigid-body-dynamics/images'
fact = math.factorial


# ------------------------------------------------------------------ helpers the mock exam script uses too
def lim(f, a, v, side=0, tol=5e-3, h=1e-3):
    """f(x) heads for v as x goes to a; a = None means infinity. Two distances, so it is still closing in."""
    pts = [(60., 600.)] if a is None else [(a + s * 10 * h, a + s * h) for s in ((1, -1) if not side else (side,))]
    for far, close in pts:
        assert abs(f(close) - v) <= abs(f(far) - v) + 1e-9 and abs(f(close) - v) < tol, (f(far), f(close), v)


def middle(f, a, b, cs):
    """The c values the mean value theorem promises: inside (a, b), and with the slope of the chord."""
    m = (f(b) - f(a)) / (b - a)
    for c in cs:
        assert a < c < b
        near(d1(f, c), m, 1e-4)
    g = [d1(f, a + (b - a) * (k + .5) / 2000) - m for k in range(2000)]
    assert sum(1 for p, q in zip(g, g[1:]) if p * q < 0) == len(cs), 'another c was missed'
    return m


def at(c, x):
    return sum(float(v) * x ** k for k, v in enumerate(c))


def taylor(derivs):
    """Coefficients from the values f(a), f'(a), f''(a), …"""
    return [F(d) / fact(k) for k, d in enumerate(derivs)]


def fits(c, f, a=0, h=.02):
    """The polynomial c in (x - a) matches f with an error of the next power or smaller."""
    n = len(c)
    for x in (h, -h):
        assert abs(at(c, x) - f(a + x)) < 60 * h ** n + 1e-14, (at(c, x), f(a + x))


EX = [F(1, fact(k)) for k in range(9)]
SIN = [F(0) if k % 2 == 0 else F((-1) ** (k // 2), fact(k)) for k in range(9)]
COS = [F(0) if k % 2 else F((-1) ** (k // 2), fact(k)) for k in range(9)]
LN = [F(0)] + [F((-1) ** (k + 1), k) for k in range(1, 9)]


def travelled(s, a, b, n=20000):
    t = [a + (b - a) * k / n for k in range(n + 1)]
    return sum(abs(s(q) - s(p)) for p, q in zip(t, t[1:]))


def check():
    # mean value theorems
    f = lambda x: x * x - 6 * x + 5  # noqa: E731
    assert f(1) == f(5) == 0 and middle(f, 1, 5, [3]) == 0 and f(3) == -4
    near(middle(lambda x: x ** 3 - x, 0, 2, [2 / sqrt(3)]), 3)
    assert f'{2 / sqrt(3):.3f}' == '1.155'
    near(middle(sqrt, 1, 9, [4]), .25)
    assert 126 / 1.4 == 90 or abs(126 / 1.4 - 90) < 1e-9
    g = lambda x: x ** 3 + 3 * x - 5  # noqa: E731
    assert g(1) == -1 and g(2) == 9 and min(d1(g, k / 10) for k in range(-50, 50)) >= 2.999
    assert all(ln(1 + x / 10) < x / 10 for x in range(1, 200))
    near(F(7, 3), 1.5 * 14 / 9), near((2 ** 3 - 1) / (2 ** 2 - 1), 3 * (14 / 9) ** 2 / (2 * 14 / 9))
    assert middle(lambda x: x * x + 2 * x, 1, 4, [2.5]) == 7
    middle(lambda x: x ** 3 - 3 * x, 0, sqrt(3), [1]), near(middle(lambda x: 1 / x, 1, 4, [2]), -.25)
    near(middle(lambda x: x ** 3, 0, 3, [sqrt(3)]), 9)
    assert (100 - 0) / 4 == 25
    # L'Hôpital
    lim(lambda x: sin(3 * x) / x, 0, 3), lim(lambda x: (1 - cos(x)) / x ** 2, 0, .5), lim(lambda x: ln(x) / (x - 1), 1, 1)
    lim(lambda x: x / exp(x), None, 0), lim(lambda x: x * x / exp(x), None, 0)
    f = lambda x: ln(x) / sqrt(x)  # noqa: E731
    assert f(1e4) > f(1e8) > f(1e12) and f(1e12) < 3e-5
    lim(lambda x: x * ln(x), 0, 0, 1, .01), lim(lambda x: 1 / x - 1 / (exp(x) - 1), 0, .5)
    assert abs((1 + 2 / 1e7) ** 1e7 - E ** 2) < 1e-4 and f'{E ** 2:.2f}' == '7.39' and f'{1.02 ** 100:.2f}' == '7.24'
    lim(lambda x: (x * x + 1) / (x + 2), 0, .5)
    lim(lambda x: (exp(2 * x) - 1) / x, 0, 2), lim(lambda x: tan(x) / x, 0, 1), lim(lambda x: (exp(x) - 1 - x) / x ** 2, 0, .5)
    lim(lambda x: (x ** 4 - 1) / (x ** 3 - 1), 1, 4 / 3, tol=2e-3), lim(lambda x: sin(5 * x) / (2 * x), 0, 2.5)
    assert abs((1 + 3 / 1e7) ** 1e7 - E ** 3) < 1e-4
    assert abs((3 * 1e7 + sin(1e7)) / 1e7 - 3) < 1e-5
    # Maclaurin
    fits(EX[:5], exp), fits(SIN[:6], sin), fits(COS[:5], cos), fits(LN[:5], lambda x: ln(1 + x))
    assert SIN[:6] == [0, 1, 0, F(-1, 6), 0, F(1, 120)] and COS[:5] == [1, 0, F(-1, 2), 0, F(1, 24)]
    assert taylor([0, 1, -1, 2, -6]) == LN[:5]
    c = [v * (-2) ** k for k, v in enumerate(EX)][:4]
    assert c == [1, -2, 2, F(-4, 3)]
    fits(c, lambda x: exp(-2 * x))
    c = mult(EX, SIN)[:4]
    assert c == [0, 1, 1, F(1, 3)]
    fits(c, lambda x: exp(x) * sin(x)), lim(lambda x: (x - sin(x)) / x ** 3, 0, 1 / 6)
    assert f'{1 - .02 + .2 ** 4 / 24:.5f}' == '0.98007' == f'{cos(.2):.5f}' and f'{.2 ** 4 / 24:.7f}' == '0.0000667'
    assert [v * 3 ** k for k, v in enumerate(SIN)][:4] == [0, 3, 0, F(-9, 2)] and mult(EX, COS)[:4] == [1, 1, 0, F(-1, 3)]
    assert taylor([1, 0, 1, 0, 5]) == [1, 0, F(1, 2), 0, F(5, 24)] and round(at(EX[:4], .1), 6) == 1.105167 and f'{exp(.1):.6f}' == '1.105171'
    fits([1, 0, F(1, 2), 0, F(5, 24)], lambda x: 1 / cos(x)), lim(lambda x: (cos(x) - 1 + x * x / 2) / x ** 4, 0, 1 / 24, h=1e-2)
    # Taylor about a
    fits(LN[:4], ln, 1)
    c = taylor([F(1, 2), F(-1, 4), F(2, 8), F(-6, 16)])
    assert c == [F(1, 2), F(-1, 4), F(1, 8), F(-1, 16)]
    fits(c, lambda x: 1 / x, 2)
    c = taylor([2, F(1, 4), F(-1, 32)])
    assert c == [2, F(1, 4), F(-1, 64)] and round(at(c, .2), 6) == 2.049375 and f'{sqrt(4.2):.6f}' == '2.049390'
    fits(c, sqrt, 4)
    c = taylor([4, 5, 6, 6])                                              # x³ + 2x + 1 about 1
    assert c == [4, 5, 3, 1] and all(at(c, x - 1) == x ** 3 + 2 * x + 1 for x in range(-5, 6))
    r = PI / 180
    v = .5 + sqrt(3) / 2 * 2 * r - .25 * (2 * r) ** 2
    assert f'{v:.4f}' == '0.5299' == f'{sin(32 * r):.4f}' and f'{2 * r:.4f}' == '0.0349'
    fits([.5, sqrt(3) / 2, -.25], sin, PI / 6)
    p3 = at(EX[:4], .5)
    assert f'{p3:.4f}' == '1.6458' and f'{exp(.5):.4f}' == '1.6487' and exp(.5) - p3 < 2 * .5 ** 4 / 24 and f'{2 * .5 ** 4 / 24:.4f}' == '0.0052'
    assert 3 / fact(7) > .0005 > 3 / fact(8) and f'{3 / fact(7):.5f}' == '0.00060' and f'{3 / fact(8):.5f}' == '0.00007'
    assert f'{sum(1 / fact(k) for k in range(8)):.4f}' == '2.7183'
    assert f'{.3 ** 3 / 6:.4f}' == '0.0045' and abs(sin(.3) - .3) < .0045 and f'{sin(.3):.4f}' == '0.2955'
    assert taylor([E, E, E]) == [F(E), F(E), F(E) / 2]
    c = taylor([3, F(1, 6), F(-1, 108)])
    assert c == [3, F(1, 6), F(-1, 216)]
    fits(c, sqrt, 9)
    assert taylor([1, -1, 2]) == [1, -1, 1]
    assert f'{.5 ** 3 / 6:.4f}' == '0.0208'
    # straight-line motion
    s = lambda t: t ** 3 - 9 * t * t + 24 * t  # noqa: E731
    assert [s(t) for t in (0, 2, 4, 5)] == [0, 20, 16, 20] and s(3) == 18
    near(d1(s, 2), 0), near(d1(s, 4), 0), near(d1(s, 3), -3), near(travelled(s, 0, 5), 28, 1e-3)
    v = lambda t: 3 * t * t - 4 * t + 3  # noqa: E731
    near(d1(v, 2), 8), near(area(v, 0, 2), 6)
    assert v(2) == 7 and 8 - 8 + 6 + 5 == 11
    near(25 ** 2 / (2 * 5), 62.5), near(25 - 5 * 5, 0), near(25 * 5 - .5 * 5 * 25, 62.5)
    h = lambda t: 15 + 10 * t - 5 * t * t  # noqa: E731
    assert h(1) == 20 and h(3) == 0 and 10 - 10 * 3 == -20
    assert .5 * 10 * 20 + 30 * 20 + .5 * 5 * 20 == 750
    x = lambda t: 40 * (1 - exp(-.5 * t))  # noqa: E731
    near(d1(x, 0), 20), near(d1(lambda t: d1(x, t, 1e-3), 1.5, 1e-3), -.5 * d1(x, 1.5), 1e-3), near(x(60), 40)
    assert f'{2 * ln(4):.2f}' == '2.77'
    y = lambda t: 3 * cos(2 * t)  # noqa: E731
    for t in (.1, .4, 1.):
        near(d1(y, t) ** 2, 4 * (9 - y(t) ** 2), 1e-3)
    s = lambda t: 2 * t ** 3 - 15 * t * t + 24 * t  # noqa: E731
    assert s(0) == 0 and s(1) == 11 and s(4) == -16 and s(5) == -5
    near(d1(s, 1), 0), near(d1(s, 4), 0), near(travelled(s, 0, 5), 49, 1e-3)
    assert 20 * 20 / (2 * 10) == 20
    # curved motion
    P = lambda t: (t * t, t ** 3 / 3)  # noqa: E731
    assert P(3) == (9, 9)
    near(math.hypot(6, 9), sqrt(117)), near(math.hypot(2 * 2, 2 ** 2), sqrt(32))
    vx, vy = 12., 16.
    assert (20 * .6, 20 * .8) == (12, 16) and 2 * vy / 10 == 3.2 and abs(vx * 3.2 - 38.4) < 1e-9 and vy ** 2 / 20 == 12.8
    assert sqrt(2 * 45 / 10) == 3 and 8 * 3 == 24
    near(math.hypot(8, 30), 31.05, 5e-3)
    assert f'{math.degrees(math.atan2(30, 8)):.0f}' == '75'
    assert 20 ** 2 / 50 == 8 and math.hypot(6, 8) == 10
    # r = (t², t³/3) at t = 2: v = (4, 4), a = (2, 4)
    sp = math.hypot(4, 4)
    at_, an = (4 * 2 + 4 * 4) / sp, abs(4 * 4 - 4 * 2) / sp
    near(at_, 3 * sqrt(2)), near(an, sqrt(2)), near(sp ** 2 / an, 32 / sqrt(2)), near(at_ ** 2 + an ** 2, 20)
    assert 25 - (-15) == 40 and math.hypot(3, 4) == 5 and 120 / 4 == 30 and 30 * 3 == 90
    assert f'{math.degrees(math.asin(3 / 4)):.1f}' == '48.6' and f'{sqrt(7):.2f}' == '2.65' and f'{120 / sqrt(7):.1f}' == '45.4'
    assert 30 * 30 * 1 / 10 == 90 and 2 * 15 / 10 == 3
    near(60 * 60 / 3600 * 1000 / 1000, 1), near(math.hypot(60, 80), 100)


# ------------------------------------------------------------------ pictures
def save(s, name):
    s.save(name, KIN if name.startswith('kin-') else OUT)


def mvt(name, title, f, a, b, cs, xr, yr, xt, yt, chord=True, size=(500, 300), labs=True, half=None):
    """The curve, its chord from a to b, and the tangents with the same slope."""
    s = Svg(*size, title)
    p = Plot(s, (40, 20, size[0] - 75, size[1] - 50), xr, yr, xt, yt)
    p.curve(f)
    m = (f(b) - f(a)) / (b - a)
    w = half or (b - a) * .28
    if chord:
        p.seg(a, f(a), b, f(b), GREEN, None, 2.2)
    for c in cs:
        near(d1(f, c), m, 1e-4)
        p.seg(c - w, f(c) - m * w, c + w, f(c) + m * w, ORANGE, None, 2.6), p.dot(c, f(c), 'c' if labs else None, dx=0, dy=22 if d1(lambda x: d1(f, x, 1e-3), c, 1e-3) > 0 else -12, anchor='middle')
        p.seg(c, 0, c, f(c), GREY)
    for x, l in ((a, 'A'), (b, 'B')):
        p.dot(x, f(x), l, GREEN, dx=-6 if x == a else 8, dy=-9, anchor='end' if x == a else 'start')
    save(s, name)


def curves(name, title, fs, xr, yr, xt, yt, labs=(), dots=(), size=(520, 290), xlab=None, shade=None, segs=()):
    """fs: (f, colour, a, b)."""
    s = Svg(*size, title)
    p = Plot(s, (40, 20, size[0] - 80, size[1] - 50), xr, yr, xt, yt, xlab=xlab)
    if shade:
        for f, a, b, c in shade:
            p.shade(f, a, b, c, .25)
    for f, c, a, b in fs:
        p.curve(f, a, b, c)
    for g in segs:
        p.seg(*g)
    for d in dots:
        p.dot(*d[:3], **(d[3] if len(d) > 3 else {}))
    for x, y, t, c in labs:
        p.text(x, y, t, c)
    save(s, name)


def draw_mvt():
    mvt('mvt-rolle.svg', "Rolle's theorem", lambda x: x * x - 6 * x + 5, 1, 5, [3], (-.2, 6.2), (-5.4, 4), range(0, 7), (-4, -2, 2))
    s = Svg(520, 240, 'A corner breaks it')
    p = Plot(s, (40, 25, 440, 180), (-1.5, 1.5), (-.25, 1.5), (-1, 1), (1,))
    p.curve(abs), p.seg(-1, 1, 1, 1, GREEN, None, 2.2), p.dot(-1, 1, 'A', GREEN, dx=-8, anchor='end'), p.dot(1, 1, 'B', GREEN), p.dot(0, 0, 'corner: no slope here', RED, dx=16, dy=-8)
    s.save('mvt-corner.svg', OUT)
    mvt('mvt-idea.svg', 'The chord and a tangent with its slope', lambda x: x ** 3 - x, 0, 2, [2 / sqrt(3)], (-.4, 2.5), (-1.5, 7), (1, 2), (2, 4, 6))
    f = lambda x: sqrt(x) if x >= 0 else -9  # noqa: E731
    mvt('mvt-sqrt.svg', '√x between 1 and 9', f, 1, 9, [4], (0, 10.4), (0, 3.7), range(1, 11), (1, 2, 3))
    s = Svg(560, 270, 'Tilting the picture')
    f, g = (lambda x: x ** 3 - x), (lambda x: x ** 3 - 4 * x)
    for x0, h, yr, t in ((30, f, (-1.5, 7), 'f(x), and its chord'), (310, g, (-4.3, 4.2), 'f(x) minus the chord')):
        p = Plot(s, (x0, 45, 210, 190), (-.3, 2.4), yr, (1, 2), (), name=t)
        c = 2 / sqrt(3)
        p.curve(h), p.seg(0, h(0), 2, h(2), GREEN, None, 2.2), p.dot(0, h(0), None, GREEN), p.dot(2, h(2), None, GREEN), p.dot(c, h(c), 'c', dx=0, dy=20, anchor='middle')
        m = (h(2) - h(0)) / 2
        p.seg(c - .5, h(c) - m * .5, c + .5, h(c) + m * .5, ORANGE, None, 2.6)
    s.save('mvt-tilt.svg', OUT)
    s = Svg(560, 230, 'Two gates on the expressway')
    s.line(30, 150, 530, 150, INK, 4)
    for x, t, u in ((70, 'gate A', '2:00 p.m.'), (490, 'gate B', '3:24 p.m.')):
        s.line(x, 150, x, 90, GREEN, 4), s.text(x, 78, t, size=15, color=GREEN, weight='700'), s.text(x, 176, u, size=14)
    s.text(280, 176, '126 km in 1.4 hours', size=15, weight='700'), s.rect(250, 118, 60, 22, ORANGE, opacity=.8), s.circle(263, 143, 7, INK), s.circle(297, 143, 7, INK)
    s.text(280, 45, 'average 90 km/h, so at some moment exactly 90', size=16, color=ORANGE, weight='700')
    s.save('mvt-gates.svg', OUT)
    curves('mvt-ln.svg', 'x and ln(1 + x)', ((lambda x: x, GREEN, 0, 4), (lambda x: ln(1 + x), BLUE, 0, 4)), (0, 4.2), (0, 4), (1, 2, 3, 4), (1, 2, 3), ((2.2, 3, 'y = x', GREEN), (3.3, 1.1, 'y = ln(1 + x)', BLUE)))
    curves('mvt-oneroot.svg', 'Always climbing', ((lambda x: x ** 3 + 3 * x - 5, BLUE, None, None),), (-1, 2.4), (-9, 14), (-1, 1, 2), (-5, 5, 10), ((.75, 11.5, 'slope never below 3', BLUE),),
           ((1.1542, 0, 'one crossing', dict(dx=-8, dy=-10, anchor='end')),))
    near(1.1542 ** 3 + 3 * 1.1542 - 5, 0, 1e-3)
    s = Svg(520, 300, 'The point (x², x³)')
    p = Plot(s, (45, 20, 430, 240), (0, 5), (0, 9.4), range(1, 6), (2, 4, 6, 8), xlab='g')
    pts = [(1 + k / 100) for k in range(101)]
    s.path('M ' + ' L '.join('%.1f %.1f' % p.P(x * x, x ** 3) for x in pts), BLUE, 2.6)
    c, m = 14 / 9, 7 / 3
    p.seg(1, 1, 4, 8, GREEN, None, 2.2), p.dot(1, 1, 'x = 1', GREEN, dx=10, dy=14), p.dot(4, 8, 'x = 2', GREEN, dx=8, dy=4)
    p.seg(c * c - .9, c ** 3 - m * .9, c * c + .9, c ** 3 + m * .9, ORANGE, None, 2.6), p.dot(c * c, c ** 3, 'c = 14/9', dx=10, dy=18)
    s.save('mvt-cauchy.svg', OUT)
    s = Svg(560, 220, 'What the slope says')
    for x0, h, t, c in ((20, lambda x: .3 + .9 * x + .25 * sin(3 * x), "f′ > 0: climbs", GREEN), (205, lambda x: 2.6 - .9 * x - .25 * sin(3 * x), "f′ < 0: falls", RED), (390, lambda x: 1.5, "f′ = 0: flat", BLUE)):
        p = Plot(s, (x0, 45, 140, 140), (0, 2.5), (0, 3), (), (), xlab='', name=t)
        p.curve(h, .1, 2.4, c)
    s.save('mvt-signs.svg', OUT)


def ratio(name, title, f, g, q, a, L, xr, yr, xt, yt, labs, hole=True, size=(560, 270)):
    """Left: top and bottom near a, both going to 0. Right: their ratio, heading for L."""
    s = Svg(*size, title)
    p = Plot(s, (30, 40, 215, 195), *xr[0:1], yr[0], xt, (), name='top and bottom')
    p.curve(f, color=BLUE), p.curve(g, color=GREEN)
    p2 = Plot(s, (310, 40, 215, 195), *xr[-1:], yr[1], xt, yt, name='top ÷ bottom')
    p2.curve(q, p2.xr[0], a - 1e-4 if a > p2.xr[0] else a + 1e-4, ORANGE), p2.curve(q, a + 1e-4, p2.xr[1], ORANGE)
    x, y = p2.P(a, L)
    s.circle(x, y, 5.5, '#ffffff', ORANGE)
    for w, px, py, t, c in labs:
        (p, p2)[w].text(px, py, t, c)
    s.save(name, OUT)


def draw_lhop():
    r2 = ((-2, 2),)
    ratio('lhop-ex1.svg', 'sin 3x over x', lambda x: sin(3 * x), lambda x: x, lambda x: sin(3 * x) / x if x else 3, 0, 3, r2, ((-1.6, 1.6), (-1, 3.6)), (-1, 1), (1, 2, 3), ((0, -1.2, 1.25, 'sin 3x', BLUE), (0, 1.55, 1.1, 'x', GREEN), (1, 1.1, 2.6, 'goes to 3', ORANGE)))
    ratio('lhop-ex2.svg', '1 − cos x over x²', lambda x: 1 - cos(x), lambda x: x * x, lambda x: (1 - cos(x)) / x ** 2 if abs(x) > 1e-3 else .5, 0, .5, r2, ((-.2, 2), (0, .7)), (-1, 1), (.5,), ((0, 1.35, .2, '1 − cos x', BLUE), (0, .65, 1.6, 'x²', GREEN), (1, 1.1, .6, 'goes to ½', ORANGE)))
    ratio('lhop-ex3.svg', 'ln x over x − 1', lambda x: ln(x) if x > 0 else -9, lambda x: x - 1, lambda x: ln(x) / (x - 1) if x > 0 and abs(x - 1) > 1e-6 else 1, 1, 1, ((0.05, 3),), ((-1.6, 2), (0, 2.6)), (1, 2, 3), (1, 2), ((0, 2.5, .55, 'ln x', BLUE), (0, 1.9, 1.5, 'x − 1', GREEN), (1, 2, 1.4, 'goes to 1', ORANGE)))
    s = Svg(560, 280, 'Close in, every smooth curve is a line')
    for x0, z, t in ((30, 1.6, 'from far away'), (310, .08, '20 times closer')):
        p = Plot(s, (x0, 40, 220, 200), (-z, z), (-z * 1.7, z * 1.7), (), (), name=t)
        p.curve(lambda x: 2 * x - x * x), p.curve(lambda x: x + .4 * x * x, color=GREEN)
        p.seg(-z * .8, -1.6 * z, z * .8, 1.6 * z, BLUE, '4 4', 1.2), p.seg(-z, -z, z, z, GREEN, '4 4', 1.2), p.dot(0, 0)
    s.text(280, 268, 'both curves pass through 0, and near it only the slopes matter', size=13.5, color=GREY)
    s.save('lhop-zoom.svg', OUT)
    s = Svg(540, 210, 'A race')
    for y, t, v, c, w in ((60, 'top: 3 m every second', 330, BLUE, 3), (130, 'bottom: 1 m every second', 110, GREEN, 1)):
        s.line(60, y, 500, y, GREY, 1), s.line(60, y, 60 + v, y, c, 6), s.circle(60 + v, y, 9, c), s.text(75, y - 16, t, size=15, color=c, anchor='start', weight='700')
    s.line(60, 35, 60, 150, INK, 3), s.text(60, 174, 'start: 0', size=13.5), s.text(290, 196, 'the ratio of the distances is the ratio of the speeds: 3', size=15, color=ORANGE, weight='700')
    s.save('lhop-race.svg', OUT)
    curves('lhop-ex4.svg', 'x and e to the x', ((lambda x: x, GREEN, 0, 4.4), (exp, BLUE, 0, 4.4), (lambda x: 20 * x / exp(x), ORANGE, 0, 4.4)), (0, 4.6), (0, 30), (1, 2, 3, 4), (10, 20), ((2.35, 22, 'eˣ', BLUE), (3.9, 1.5, '', GREEN), (4.2, 6.4, 'x', GREEN), (1.2, 9.4, '20 × x/eˣ', ORANGE)))
    curves('lhop-ex5.svg', 'ln x over √x', ((lambda x: ln(x) / sqrt(x) if x > 0 else -9, ORANGE, .8, 200),), (0, 205), (-.2, .9), (50, 100, 150, 200), (.5,), ((110, .62, 'climbs at first, then sinks slowly to 0', ORANGE),))
    curves('lhop-ex6.svg', 'x ln x', ((lambda x: x * ln(x) if x > 0 else -9, ORANGE, .0005, 1.6),), (-.15, 1.7), (-.6, .8), (.5, 1, 1.5), (-.5, .5), ((.45, .2, 'goes to 0 from below', ORANGE),))
    curves('lhop-ex7.svg', 'A difference that settles', ((lambda x: 1 / x, BLUE, .15, 5), (lambda x: 1 / (exp(x) - 1), GREEN, .15, 5), (lambda x: 1 / x - 1 / (exp(x) - 1), ORANGE, .002, 5)), (0, 5), (0, 4), (1, 2, 3, 4), (1, 2, 3), ((.95, 2.2, '1/x', BLUE), (2.9, .75, 'the difference starts at ½', ORANGE)))
    curves('lhop-ex8.svg', '(1 + 2/x) to the x', ((lambda x: (1 + 2 / x) ** x, ORANGE, .1, 60),), (0, 62), (0, 8.8), (10, 20, 30, 40, 50, 60), (2, 4, 6), ((40, 8.1, 'e² = 7.39', RED), (36, 5.7, '(1 + 2/x)ˣ', ORANGE)), segs=((0, E ** 2, 62, E ** 2, RED),))
    lim(lambda x: 1 / x - 1 / (exp(x) - 1), 0, .5)


def draw_taylor():
    def polys(name, title, f, cs, a, xr, yr, xt, yt, labs, size=(540, 300)):
        col = (GREEN, ORANGE, RED)
        curves(name, title, [(f, BLUE, None, None)] + [(lambda x, c=c: at(c, x - a), k, None, None) for c, k in zip(cs, col)], xr, yr, xt, yt, labs, ((a, f(a), None),), size)
    big = lambda f, ok: (lambda x: f(x) if ok(x) else 1e9)  # noqa: E731
    polys('tay-ex1.svg', 'eˣ and its copies', exp, [EX[:2], EX[:3], EX[:4]], 0, (-3, 2.6), (-2.5, 9), range(-3, 3), (2, 4, 6, 8), ((1.55, 7.6, 'eˣ', BLUE), (2.2, 2.4, '2 terms', GREEN), (-2.4, 3.3, '3 terms', ORANGE), (-2.1, -1.7, '4 terms', RED)))
    polys('tay-ex2.svg', 'sin x and its copies', sin, [SIN[:2], SIN[:4], SIN[:6]], 0, (-5, 5), (-2.6, 2.6), range(-4, 5, 2), (-2, -1, 1, 2), ((4.4, -.6, 'sin x', BLUE), (1.1, 2.1, 'x', GREEN), (2.3, -2.1, 'to x³', ORANGE), (3.1, 1.7, 'to x⁵', RED)))
    polys('tay-ex3.svg', 'cos x and its copies', cos, [COS[:3], COS[:5]], 0, (-5, 5), (-2.6, 2.6), range(-4, 5, 2), (-2, -1, 1, 2), ((4.6, .55, 'cos x', BLUE), (1.6, -2, 'to x²', GREEN), (2.8, 2.1, 'to x⁴', ORANGE)))
    polys('tay-ex4.svg', 'ln(1 + x) and its copies', big(lambda x: ln(1 + x), lambda x: x > -.999), [LN[:2], LN[:5]], 0, (-1.4, 2.4), (-2.6, 2.4), (-1, 1, 2), (-2, -1, 1, 2), ((2, .75, 'ln(1 + x)', BLUE), (1.1, 1.8, 'x', GREEN), (1.95, -2, 'to x⁴', ORANGE)))
    polys('tay-ex5.svg', 'e to the −2x', lambda x: exp(-2 * x), [[1, -2, 2, F(-4, 3)]], 0, (-1, 1.6), (-1.5, 6), (-1, 1), (2, 4), ((-.45, 4.6, 'e⁻²ˣ', BLUE), (.85, -1, 'to x³', GREEN)))
    polys('tay-ex6.svg', 'eˣ sin x', lambda x: exp(x) * sin(x), [[0, 1, 1, F(1, 3)]], 0, (-2.5, 2.2), (-2, 8), (-2, -1, 1, 2), (2, 4, 6), ((1.1, 6.3, 'eˣ sin x', BLUE), (-1.75, -1.4, 'to x³', GREEN)))
    curves('tay-ex7.svg', 'x and sin x', ((lambda x: x, GREEN, None, None), (sin, BLUE, None, None), (lambda x: x ** 3 / 6, ORANGE, None, None)), (0, 2.2), (0, 2.1), (1, 2), (1, 2), ((1.15, 1.6, 'x', GREEN), (1.95, .75, 'sin x', BLUE), (1.5, .3, 'x³/6', ORANGE)))
    polys('tay-ex8.svg', 'cos x near 0.2', cos, [COS[:3]], 0, (-.1, 1.5), (0, 1.15), (.2, .5, 1), (.5, 1), ((1.35, .35, 'cos x', BLUE), (.85, .45, '1 − x²/2', GREEN)))
    s = Svg(560, 250, 'Match one more thing each time')
    for k, (t, c) in enumerate((('height', EX[:1]), ('height and slope', EX[:2]), ('height, slope and bend', EX[:3]))):
        p = Plot(s, (15 + 185 * k, 45, 155, 165), (-1.5, 1.5), (-.7, 4), (), (), xlab='', name=t)
        p.curve(exp), p.curve(lambda x: at(c, x), color=ORANGE, width=2), p.dot(0, 1)
    s.text(280, 238, 'blue: eˣ    orange: the copy', size=13.5, color=GREY)
    s.save('tay-match.svg', OUT)
    # about a
    polys('tay-move.svg', 'Two copies of ln x', big(ln, lambda x: x > 0), [LN[:3], [ln(5), .2, F(-1, 50)]], 1, (0, 9), (-1.5, 3), range(1, 10), (-1, 1, 2), ())
    curves('tay-move.svg', 'Two copies of ln x', ((big(ln, lambda x: x > .01), BLUE, None, None), (lambda x: at(LN[:3], x - 1), GREEN, None, None), (lambda x: at([ln(5), .2, -.02], x - 5), ORANGE, None, None)), (0, 9), (-1.5, 3), range(1, 10), (-1, 1, 2),
           ((7.9, 1.65, 'ln x', BLUE), (5, -1, 'copied at 1', GREEN), (1.95, 1.75, '', ORANGE), (4.3, 2.1, 'copied at 5', ORANGE)), ((1, 0, None, dict(color=GREEN)), (5, ln(5), None)))
    polys('tay-ex9.svg', 'ln x about 1', big(ln, lambda x: x > .01), [LN[:2], LN[:4]], 1, (0, 3), (-2.4, 2.4), (1, 2, 3), (-2, -1, 1, 2), ((2.7, .75, 'ln x', BLUE), (2.3, 1.75, 'tangent', GREEN), (2.55, 2.1, '', ORANGE), (.62, -1.7, 'to (x − 1)³', ORANGE)))
    polys('tay-ex10.svg', '1/x about 2', big(lambda x: 1 / x, lambda x: x > .05), [[F(1, 2), F(-1, 4)], [F(1, 2), F(-1, 4), F(1, 8), F(-1, 16)]], 2, (0, 5), (-.6, 2.4), range(1, 6), (1, 2), ((4.5, .45, '1/x', BLUE), (.55, 1.15, 'tangent', GREEN), (.75, .55, '', ORANGE), (3.6, -.5, 'to (x − 2)³', ORANGE)))
    polys('tay-ex11.svg', '√x about 4', big(sqrt, lambda x: x >= 0), [[2, F(1, 4)], [2, F(1, 4), F(-1, 64)]], 4, (0, 12), (0, 4.4), range(2, 13, 2), (1, 2, 3, 4), ((11.5, 3.2, '√x', BLUE), (9, 3.7, 'tangent', GREEN), (1.3, .75, '', ORANGE), (1, 1.75, '', ORANGE), (11, 2.35, '3 terms', ORANGE)))
    polys('tay-ex12.svg', 'sin x about 30°', sin, [[.5, sqrt(3) / 2], [.5, sqrt(3) / 2, -.25]], PI / 6, (-1.5, 3), (-1.6, 2), ((PI / 6, '30°'), (PI / 2, '90°')), (-1, 1), ((2.7, .7, 'sin x', BLUE), (1.2, 1.6, 'tangent', GREEN), (2.55, 1.4, '3 terms', ORANGE)))
    curves('tay-error.svg', 'The gap after x = 0.5', ((exp, BLUE, None, None), (lambda x: at(EX[:4], x), ORANGE, None, None)), (0, 2.6), (0, 13), (.5, 1, 1.5, 2, 2.5), (4, 8, 12), ((1.8, 10, 'eˣ', BLUE), (2.35, 6, '4 terms', ORANGE), (.8, 3.6, 'no gap to see here', GREY)), ((.5, exp(.5), None),), segs=((2.4, at(EX[:4], 2.4), 2.4, exp(2.4), RED, None, 3),))
    s = Svg(540, 250, 'How fast the bound falls')
    for k in range(1, 9):
        v = 3 / fact(k)
        h = max(2, (math.log10(v) + 5) * 32)
        s.rect(28 + 63 * (k - 1), 195 - h, 42, h, BLUE if v > .0005 else GREEN, opacity=.5), s.text(49 + 63 * (k - 1), 187 - h, f'{v:.2g}' if v >= .01 else f'{v:.5f}', size=12, weight='700'), s.text(49 + 63 * (k - 1), 215, f'{k}!', size=13)
    y = 195 - (math.log10(.0005) + 5) * 32
    s.line(20, y, 530, y, RED, 1.8, '6 4'), s.text(60, y - 7, '0.0005', size=13, color=RED, weight='700'), s.text(270, 240, '3 ÷ n!  (each step up is 10 times bigger)', size=13, color=GREY)
    s.save('tay-bound.svg', OUT)
    curves('tay-ex15.svg', 'sin x and x', ((lambda x: x, GREEN, None, None), (sin, BLUE, None, None)), (0, 1.3), (0, 1.3), (.3, .6, .9, 1.2), (.3, .6, .9, 1.2), ((.75, 1, 'x', GREEN), (1.15, .75, 'sin x', BLUE)), ((.3, .3, 'gap below 0.0045', dict(dx=14, dy=12)),))


def arrow(s, x1, y1, x2, y2, c, w=2.6):
    t = math.atan2(y2 - y1, x2 - x1)
    s.line(x1, y1, x2, y2, c, w)
    s.path(f'M {x2 - 11 * cos(t - .4):.1f} {y2 - 11 * sin(t - .4):.1f} L {x2:.1f} {y2:.1f} L {x2 - 11 * cos(t + .4):.1f} {y2 - 11 * sin(t + .4):.1f}', c, w)


def track(name, title, s_, stops, span, unit='m'):
    """A line walked back and forth: stops = positions in order."""
    s = Svg(560, 70 + 34 * len(stops), title)
    X = lambda v: 50 + (v - span[0]) / (span[1] - span[0]) * 460  # noqa: E731
    y0 = 40 + 34 * (len(stops) - 1)
    s.line(30, y0, 530, y0, INK, 1.8)
    for v in range(span[0], span[1] + 1, span[2]):
        s.line(X(v), y0 - 4, X(v), y0 + 4), s.text(X(v), y0 + 20, str(v).replace('-', '−'), size=12.5)
    for k, (a, b) in enumerate(zip(stops, stops[1:])):
        y = 28 + 34 * k
        c = GREEN if b > a else RED
        arrow(s, X(a), y, X(b), y, c), s.text((X(a) + X(b)) / 2, y - 7, f'{abs(b - a)} {unit}', size=13.5, color=c, weight='700')
    save(s, name)


def draw_kin():
    track('kin-walk.svg', 'To the shop and back', None, (0, 50, 20), (0, 50, 10))
    s = Svg(540, 200, 'Down and up the ladder')
    for x, t, u, c in ((90, 's', 'position', BLUE), (270, 'v', 'velocity', GREEN), (450, 'a', 'acceleration', ORANGE)):
        s.circle(x, 100, 36, '#ffffff', c), s.text(x, 108, t, size=24, color=c, weight='700'), s.text(x, 158, u, size=14, color=c)
    for x in (130, 310):
        arrow(s, x, 86, x + 98, 86, INK, 2), arrow(s, x + 98, 114, x, 114, GREY, 2)
        s.text(x + 49, 72, 'differentiate', size=13), s.text(x + 49, 134, 'integrate, + C', size=13, color=GREY)
    save(s, 'kin-ladder.svg')
    p3 = lambda t: t ** 3 - 9 * t * t + 24 * t  # noqa: E731
    curves('kin-ex1.svg', 'Position against time', ((p3, BLUE, 0, 5.3),), (0, 5.6), (0, 27), range(1, 6), (5, 10, 15, 20, 25), (), ((2, 20, 'at rest', dict(dx=0, dy=-12, anchor='middle')), (4, 16, 'at rest', dict(dx=0, dy=22, anchor='middle'))), xlab='t')
    track('kin-ex2.svg', 'Forward, back, forward', None, (0, 20, 16, 20), (0, 20, 5))
    curves('kin-ex3.svg', 'Area under the velocity', ((lambda t: 3 * t * t - 4 * t + 3, GREEN, 0, 2.4),), (0, 2.6), (0, 11), (1, 2), (3, 6, 9), ((1.35, 1.1, 'area 6 m', GREEN), (1.7, 8, 'v = 3t² − 4t + 3', GREEN)), xlab='t', shade=((lambda t: 3 * t * t - 4 * t + 3, 0, 2, GREEN),))
    s = Svg(520, 270, 'Speed climbing in a straight line')
    p = Plot(s, (60, 20, 390, 200), (0, 5), (0, 10), (), (), xlab='t')
    p.shade(lambda t: 3, 0, 4, BLUE, .25), s.add('<path d="M %.1f %.1f L %.1f %.1f L %.1f %.1f Z" fill="%s" fill-opacity="0.3"/>' % (*p.P(0, 3), *p.P(4, 3), *p.P(4, 9), ORANGE))
    p.seg(0, 3, 4, 9, INK, None, 2.6), p.seg(4, 0, 4, 9, GREY), p.text(2, 1.3, 'rectangle: ut', BLUE), p.text(2.85, 4.6, 'triangle: ½ × t × at', ORANGE)
    s.text(p.P(0, 3)[0] - 12, p.P(0, 3)[1] + 5, 'u', size=16, weight='700'), s.text(p.P(4, 9)[0] + 14, p.P(4, 9)[1] + 5, 'v', size=16, weight='700'), s.text(p.P(4, 0)[0], p.P(4, 0)[1] + 20, 't', size=15)
    save(s, 'kin-suvat.svg')
    curves('kin-ex4.svg', 'Braking', ((lambda t: 25 - 5 * t, GREEN, 0, 5),), (0, 5.8), (0, 29), range(1, 6), (5, 10, 15, 20, 25), ((1.4, 8, 'area 62.5 m', GREEN),), ((0, 25, None), (5, 0, None)), xlab='t', shade=((lambda t: 25 - 5 * t, 0, 5, GREEN),))
    s = Svg(420, 330, 'Up, then down past the start')
    X = lambda v: 290 - v * 12  # noqa: E731
    s.rect(40, X(15), 90, 15 * 12, '#e5e7eb', stroke=GREY), s.line(20, X(0), 400, X(0), INK, 2.5), s.text(85, X(7), '15 m', size=15, weight='700')
    arrow(s, 165, X(15), 165, X(20) + 6, GREEN), arrow(s, 200, X(20), 200, X(0) - 6, RED), s.circle(182, X(20), 6, ORANGE), s.circle(165, X(15), 5, INK)
    s.text(215, X(20) + 5, 'top: 20 m, t = 1 s, v = 0', size=14, color=ORANGE, anchor='start', weight='700'), s.text(215, X(8), 'falls 20 m', size=14, color=RED, anchor='start', weight='700')
    s.text(215, X(0) - 12, 'lands at t = 3 s, 20 m/s', size=14, anchor='start', weight='700'), s.text(150, X(17), '10 m/s', size=13, color=GREEN, anchor='end', weight='700')
    save(s, 'kin-ex5.svg')
    v = lambda t: t if t < 20 else (20 if t < 50 else 20 - (t - 50) * 2)  # noqa: E731
    near(area(v, 0, 60), 200 + 600 + 100, .01)
    curves('kin-ex6.svg', 'A bus between two stops', ((v, GREEN, 0, 60),), (0, 65), (0, 25), (10, 20, 30, 40, 50, 60), (10, 20), ((13, 4, '200 m', GREEN), (35, 9, '600 m', GREEN), (53.2, 4, '100', GREEN)), xlab='t', shade=((v, 0, 60, GREEN),), segs=((20, 0, 20, 20), (50, 0, 50, 20)))
    curves('kin-ex7.svg', 'Slowing down for ever', ((lambda t: 20 * exp(-.5 * t), GREEN, 0, 10), (lambda t: 40 * (1 - exp(-.5 * t)), BLUE, 0, 10)), (0, 10.5), (0, 46), range(2, 11, 2), (10, 20, 30, 40), ((7.6, 33, 'distance s', BLUE), (1.9, 14, 'speed v', GREEN), (2.2, 43, 'never past 40 m', RED)), xlab='t', segs=((0, 40, 10.5, 40, RED),))
    curves('kin-ex8.svg', 'On a spring', ((lambda x: 2 * sqrt(max(0, 9 - x * x)), GREEN, -3, 3),), (-3.6, 3.6), (0, 7.4), (-3, -2, -1, 1, 2, 3), (2, 4, 6), ((0, 3, 'speed at each place', GREEN),), ((0, 6, 'fastest: 6 m/s', dict(dx=0, dy=-9, anchor='middle')), (3, 0, None), (-3, 0, None)))
    # curved paths
    s = Svg(540, 310, 'A path and its arrows')
    p = Plot(s, (40, 20, 450, 250), (0, 14), (0, 12), range(2, 15, 2), range(2, 13, 2))
    s.path('M ' + ' L '.join('%.1f %.1f' % p.P(t * t, t ** 3 / 3) for t in [k / 50 for k in range(166)]), BLUE, 2.6)
    arrow(s, *p.P(0, 0), *p.P(4, 8 / 3), GREY, 2), p.text(1.6, 2.1, 'r', GREY)
    arrow(s, *p.P(4, 8 / 3), *p.P(8, 8 / 3 + 4), GREEN), p.text(6.6, 7, 'v = (4, 4)', GREEN), arrow(s, *p.P(4, 8 / 3), *p.P(6, 8 / 3 + 4), ORANGE), p.text(4, 6.6, 'a = (2, 4)', ORANGE), p.dot(4, 8 / 3, 't = 2', INK, dy=18)
    save(s, 'kin-path.svg')
    y = lambda x: x * 16 / 12 - 5 * (x / 12) ** 2  # noqa: E731
    near(y(38.4), 0, 1e-9)
    s = Svg(560, 270, 'The flight of a ball')
    p = Plot(s, (30, 20, 495, 205), (0, 43), (0, 17), (10, 20, 30, 40), (5, 10, 15))
    p.curve(y, 0, 38.4), p.dot(19.2, 12.8, 'top: 12.8 m, t = 1.6 s', dx=0, dy=-11, anchor='middle'), p.dot(38.4, 0, None)
    arrow(s, *p.P(0, 0), *p.P(6, 8), GREEN), p.text(9, 5.6, '20 m/s', GREEN)
    for t in (.4, .8, 1.2, 2, 2.4, 2.8):
        p.dot(12 * t, y(12 * t), None, BLUE)
    s.text(p.P(30, 0)[0], p.P(0, 1.4)[1], 'range 38.4 m', size=13.5, color=ORANGE, weight='700')
    save(s, 'kin-proj.svg')
    y = lambda x: 45 - 5 * (x / 8) ** 2  # noqa: E731
    s = Svg(420, 330, 'Thrown off a roof')
    p = Plot(s, (45, 20, 330, 265), (0, 29), (0, 53), (8, 16, 24), (15, 30, 45))
    p.curve(y, 0, 24), p.dot(24, 0, None), arrow(s, *p.P(0, 45), *p.P(7, 45), GREEN), p.text(11, 45.5, '8 m/s', GREEN)
    for t in (0, 1, 2):
        p.dot(8 * t, y(8 * t), f't = {t}' if t else None, BLUE)
    arrow(s, *p.P(24, 0), *p.P(24 + 1.5, -5.6), ORANGE, 2), p.text(24.5, 4, 't = 3', ORANGE)
    save(s, 'kin-roof.svg')
    s = Svg(480, 300, 'Along the path and across it')
    R, ox, oy = 190, 240, 265
    P_ = lambda d, r=R: (ox + r * cos(math.radians(d)), oy - r * sin(math.radians(d)))  # noqa: E731
    s.path(f'M {P_(150)[0]:.1f} {P_(150)[1]:.1f} A {R} {R} 0 0 1 {P_(30)[0]:.1f} {P_(30)[1]:.1f}', BLUE, 3)
    x, yy = P_(90)
    s.line(x, yy, ox, oy, GREY, 1.4, '5 4'), s.circle(ox, oy, 4, GREY), s.text(ox + 12, oy - 60, 'ρ', size=18, color=GREY, anchor='start')
    arrow(s, x, yy, x + 100, yy, GREEN), s.text(x + 108, yy + 5, 'aₜ: changes the speed', size=13.5, color=GREEN, anchor='start', weight='700') if False else s.text(x + 60, yy - 12, 'aₜ changes the speed', size=13.5, color=GREEN, anchor='start', weight='700')
    arrow(s, x, yy, x, yy + 90, ORANGE), s.text(x - 12, yy + 62, 'aₙ turns the path', size=13.5, color=ORANGE, anchor='end', weight='700'), s.circle(x, yy, 6, INK)
    save(s, 'kin-tn.svg')
    s = Svg(460, 280, 'A car on a bend')
    x, yy = 90, 60
    arrow(s, x, yy, x + 150, yy, GREEN), s.text(x + 80, yy - 14, 'aₜ = 6 m/s²', size=14.5, color=GREEN, weight='700')
    arrow(s, x, yy, x, yy + 200 * .98, ORANGE), s.text(x + 10, yy + 150, 'aₙ = 8 m/s²', size=14.5, color=ORANGE, weight='700', anchor='start')
    arrow(s, x, yy, x + 150, yy + 196, INK), s.text(x + 170, yy + 185, 'a = 10 m/s²', size=14.5, weight='700', anchor='start'), s.circle(x, yy, 6, INK)
    s.line(x + 150, yy, x + 150, yy + 196, GREY, 1.2, '5 4'), s.line(x, yy + 196, x + 150, yy + 196, GREY, 1.2, '5 4')
    save(s, 'kin-bend.svg')
    s = Svg(560, 200, 'Two cars on one road')
    for yy, x, c, t, d in ((60, 130, BLUE, 'A: 25 m/s', 1), (140, 420, ORANGE, 'B: −15 m/s', -1)):
        s.line(20, yy + 20, 540, yy + 20, GREY, 1.5), s.rect(x - 28, yy - 6, 56, 20, c, opacity=.7), arrow(s, x + 36 * d, yy + 4, x + (36 + (100 if d > 0 else 60)) * d, yy + 4, c), s.text(x, yy - 16, t, size=14.5, color=c, weight='700')
    s.text(280, 190, 'from B, car A comes at 25 − (−15) = 40 m/s', size=15, weight='700')
    save(s, 'kin-rel.svg')
    s = Svg(560, 290, 'A boat and a river')
    for x0, t in ((20, 'point straight across'), (300, 'point upstream to land straight across')):
        s.rect(x0, 50, 240, 180, '#dbeafe'), s.line(x0, 50, x0 + 240, 50, INK, 3), s.line(x0, 230, x0 + 240, 230, INK, 3), s.text(x0 + 120, 268, t, size=13, weight='700')
    k = 40
    arrow(s, 60, 230, 60, 230 - 4 * k, BLUE), arrow(s, 60, 230 - 4 * k, 60 + 3 * k, 230 - 4 * k, GREEN), arrow(s, 60, 230, 60 + 3 * k, 230 - 4 * k, ORANGE)
    s.text(50, 150, '4', size=15, color=BLUE, weight='700'), s.text(120, 64, '3', size=15, color=GREEN, weight='700') if False else s.text(120, 88, '3', size=15, color=GREEN, weight='700'), s.text(136, 160, '5', size=15, color=ORANGE, weight='700')
    w = sqrt(7)
    arrow(s, 440, 230, 440 - 3 * k, 230 - w * k, BLUE), arrow(s, 440 - 3 * k, 230 - w * k, 440, 230 - w * k, GREEN), arrow(s, 440, 230, 440, 230 - w * k, ORANGE)
    s.text(362, 190, '4', size=15, color=BLUE, weight='700'), s.text(382, 114, '3', size=15, color=GREEN, weight='700'), s.text(464, 180, '2.65', size=15, color=ORANGE, weight='700')
    s.text(20, 34, 'blue: boat in the water    green: river    orange: what you see from the bank', size=12.5, color=GREY, anchor='start')
    save(s, 'kin-boat.svg')


if __name__ == '__main__':
    check()
    draw_mvt()
    draw_lhop()
    draw_taylor()
    draw_kin()
    print('calculus 117: every number holds')
