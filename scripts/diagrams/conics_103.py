"""Check the numbers in the three conic sections lessons, then draw their pictures.

    python3 scripts/diagrams/conics_103.py

Run from the vault root. Lessons: mathematics/03-geometry-trigonometry/03-coordinate-geometry/02-conic-sections/. Foci and
directrices are tested by measuring distances from points on the curve, and tangents by counting where the line meets it.
Output: mathematics/images/con-*.svg, par-*.svg, ell-*.svg and hyp-*.svg.
"""
import math
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mechanics_kit import BLUE, GREEN, GREY, INK, ORANGE, RED, SAND, SKY, WOOD, Pic, Plot, arrow, near, sqrt  # noqa: E402

DIR = 'mathematics/03-geometry-trigonometry/03-coordinate-geometry/02-conic-sections/'
OUT = 'mathematics/images'
SEEN = 0


def said(n, *texts):
    """Each answer is printed in the lesson."""
    global SEEN
    clean = lambda v: re.sub(r'\\(?:mathbf|text|dfrac|tfrac|frac)|[{}\s*$]', '', str(v))  # noqa: E731
    t = clean(open(f'{DIR}0{n}-conic-sections-{n}.md').read())
    for x in texts:
        assert re.search(r'(?<![\d.])' + re.escape(clean(x)), t), (n, x)
        SEEN += 1


class Conic:
    """A x² + B y² + D x + E y + F = 0."""

    def __init__(self, A, B, D, E, F):
        self.c = (A, B, D, E, F)

    def at(self, x, y):
        A, B, D, E, F = self.c
        return A * x * x + B * y * y + D * x + E * y + F

    def meets(self, m, k):
        """x values where y = mx + k meets it; the same value twice is a tangent."""
        A, B, D, E, F = self.c
        a, b, c = A + B * m * m, 2 * B * m * k + D + E * m, B * k * k + E * k + F
        d = b * b - 4 * a * c
        if abs(d) < 1e-9:
            d = 0
        return [] if d < 0 else [(-b - sqrt(d)) / 2 / a, (-b + sqrt(d)) / 2 / a]

    def points(self):
        A, B, D, E, F = self.c
        for i in range(-60, 61):
            x = i / 3.7
            a, b, c = B, E, A * x * x + D * x + F
            d = b * b - 4 * a * c if a else -1
            if d >= 0:
                yield x, (-b + sqrt(d)) / 2 / a
                yield x, (-b - sqrt(d)) / 2 / a

    def ratio(self, S, e, x=None, y=None):
        """Distance to the focus S is e times the distance to the line x = ... or y = ..."""
        n = 0
        for p in self.points():
            near(math.dist(p, S), e * abs(p[0] - x if x is not None else p[1] - y), 1e-7)
            n += 1
        assert n > 5

    def tangent(self, P, m, k):
        near(self.at(*P), 0), near(m * P[0] + k, P[1])
        a, b = self.meets(m, k)
        near(a, b, 1e-6), near(a, P[0], 1e-6)

    def normal(self, P, mt, m, k):
        near(mt * m, -1), near(m * P[0] + k, P[1])


def check():
    Conic(0, 1, -12, 0, 0).ratio((3, 0), 1, x=-3)
    said(1, '(3, 0)', 'x = -3', '12')
    near(2 ** 2, 4 * 2 * .5)
    said(1, '2 m')
    Conic(0, 1, -8, -4, 12).ratio((3, 2), 1, x=-1)
    said(1, '(1, 2)', '(3, 2)', 'x = -1')
    c = Conic(0, 1, -8, 0, 0)
    c.tangent((2, 4), 1, 2), c.normal((2, 4), 1, -1, 6)
    near(max(c.meets(-1, 6)), 18), near(c.at(18, -12), 0)
    said(1, 'x + 2', '-x + 6', '(18, -12)')
    c = Conic(0, 1, -16, 0, 0)
    c.tangent((1, 4), 2, 2)
    assert len(c.meets(2, 4)) == 0 and c.meets(2, -4)[0] != c.meets(2, -4)[1]
    said(1, 'y = 2x + 2', '(1, 4)')
    for x in (1, 2, 5):
        near(math.dist((x, x * x / 6), (0, 1.5)), x * x / 6 + 1.5)
    near(8 ** 2, 16 * 4)
    said(1, '(0, 1.5)', 'y = -1.5', 'y^2 = 16x', '(4, 0)')
    c = Conic(0, 1, -4, 0, 0)
    c.tangent((4, 4), .5, 2), c.normal((4, 4), .5, -2, 12)
    Conic(0, 1, -4, 6, 1).ratio((-1, -3), 1, x=-3)
    said(1, 'y = \\frac12x + 2', 'y = -2x + 12', '(-2, -3)', '(-1, -3)')
    c = Conic(0, 1, -12, 0, 0)
    c.tangent((3, 6), 1, 3)
    # the ellipse
    c = Conic(9, 25, 0, 0, -225)
    c.ratio((4, 0), .8, x=6.25), c.ratio((-4, 0), .8, x=-6.25)
    said(2, '(\\pm4, 0)', '0.8', 'x = \\pm6.25', '10', '6')
    Conic(4, 9, 0, 0, -36).ratio((sqrt(5), 0), sqrt(5) / 3, x=9 / sqrt(5))
    assert f'{sqrt(5) / 3:.3f}' == '0.745'
    said(2, 'a = 3', 'b = 2', '0.745')
    for p in Conic(16, 25, 0, 0, -400).points():
        near(math.dist(p, (3, 0)) + math.dist(p, (-3, 0)), 10)
    said(2, '10 m', '8 m', '\\dfrac{x^2}{25} + \\dfrac{y^2}{16} = 1')
    r = sqrt(5)
    for p in Conic(9, 4, -18, 16, -11).points():
        near(math.dist(p, (1, -2 + r)) + math.dist(p, (1, -2 - r)), 6)
    assert (f'{r - 2:.2f}', f'{-2 - r:.2f}') == ('0.24', '-4.24')
    said(2, '(1, -2)', '(1, 0.24)', '(1, -4.24)')
    c = Conic(1, 4, 0, 0, -20)
    c.tangent((4, 1), -1, 5), c.normal((4, 1), -1, 1, -3)
    said(2, 'y = -x + 5', 'y = x - 3')
    c = Conic(16, 9, 0, 0, -144)
    c.tangent((-9 / 5, 16 / 5), 1, 5), c.tangent((9 / 5, -16 / 5), 1, -5)
    said(2, 'y = x + 5', 'y = x - 5', '0.6')
    for p in Conic(25, 169, 0, 0, -4225).points():
        near(math.dist(p, (12, 0)) + math.dist(p, (-12, 0)), 26)
    said(2, '\\dfrac{x^2}{169} + \\dfrac{y^2}{25} = 1')
    c = Conic(1, 3, 0, 0, -12)
    c.tangent((3, 1), -1, 4), c.normal((3, 1), -1, 1, -2)
    said(2, 'y = -x + 4', 'y = x - 2')
    r = sqrt(12)
    for p in Conic(1, 4, -6, 8, -3).points():
        near(math.dist(p, (3 + r, -1)) + math.dist(p, (3 - r, -1)), 8)
    assert (f'{3 + r:.2f}', f'{3 - r:.2f}') == ('6.46', '-0.46')
    said(2, '(3, -1)', '(6.46, -1)', '(-0.46, -1)')
    # the hyperbola
    c = Conic(9, -16, 0, 0, -144)
    c.ratio((5, 0), 1.25, x=3.2), c.ratio((-5, 0), 1.25, x=-3.2)
    for p in c.points():
        near(abs(math.dist(p, (5, 0)) - math.dist(p, (-5, 0))), 8)
    said(3, '(\\pm4, 0)', '(\\pm5, 0)', '1.25', 'x = \\pm3.2', 'y = \\pm\\frac34x')
    c = Conic(9, -4, 0, 0, -36)
    c.ratio((sqrt(13), 0), sqrt(13) / 2, x=4 / sqrt(13))
    assert f'{sqrt(13) / 2:.2f}' == '1.80'
    said(3, '1.80', 'y = \\pm\\frac32x')
    for y in (0, 300, -900):
        x = 340 * sqrt(1 + y * y / 134400)
        near(math.dist((x, y), (-500, 0)) - math.dist((x, y), (500, 0)), 680, 1e-6)
    said(3, '340', '\\dfrac{x^2}{115\\,600} - \\dfrac{y^2}{134\\,400} = 1')
    c = Conic(1, -2, 0, 0, -8)
    near(c.at(4, 2), 0), near(-2 * 4 / (-4 * 2), 1)
    near(sum(abs(v - 4) for v in Conic(1, -2, 0, 0, -8).meets(1, -2)), 0, 1e-6)
    said(3, 'y = x - 2', 'y = -x + 6')
    f = lambda x: 12 / x  # noqa: E731
    near((f(2 + 1e-5) - f(2 - 1e-5)) / 2e-5, -3, 1e-6), near(2 - 18 + 16, 0)
    said(3, 'y = -3x + 12', 'x - 3y + 16 = 0', '(4, 0)', '(0, 12)')
    c = Conic(4, -1, -8, -4, -4)
    for x, y in c.points():
        near((x - 1) ** 2 - (y + 2) ** 2 / 4, 1)
    said(3, '(1, -2)', 'y + 2 = \\pm2(x - 1)')
    Conic(36, -64, 0, 0, -2304).ratio((10, 0), 1.25, x=6.4)
    said(3, '(\\pm10, 0)', '1.25')
    for p in Conic(64, -36, 0, 0, -2304).points():
        near(abs(math.dist(p, (10, 0)) - math.dist(p, (-10, 0))), 12)
    said(3, '\\dfrac{x^2}{36} - \\dfrac{y^2}{64} = 1')
    c = Conic(1, -3, 0, 0, -6)
    near(c.at(3, 1), 0), near(sum(abs(v - 3) for v in c.meets(1, -2)), 0, 1e-6)
    near(2, -8 / 4 + 4)
    said(3, 'y = x - 2', 'y = -x + 4', 'y = -\\frac14x + 4', '(16, 0)', '(0, 4)')
    for x, y in Conic(1, -4, 2, 16, -19).points():
        near((x + 1) ** 2 / 4 - (y - 2) ** 2, 1)
    said(3, '(-1, 2)', '(1, 2)', '(-3, 2)')


def grid(title, xr, yr, k, xt=(), yt=(), pad=30):
    """Axes with the same scale both ways: k pixels for 1."""
    w, h = (xr[1] - xr[0]) * k, (yr[1] - yr[0]) * k
    s = Pic(round(w + 2 * pad + 10), round(h + 2 * pad), title)
    return s, Plot(s, (pad, pad, w, h), xr, yr, xt, yt)


def par(p, f, a, b, color=BLUE, width=2.8, dash=None):
    """A curve (x(t), y(t)), cut at the edges of the box."""
    run = []
    for i in range(402):
        x, y = f(a + (b - a) * i / 400)
        if i < 401 and p.xr[0] <= x <= p.xr[1] and p.yr[0] <= y <= p.yr[1]:
            run.append('%.1f %.1f' % p.P(x, y))
        elif len(run) > 1:
            p.s.path('M ' + ' L '.join(run), color, width, dash=dash)
            run = []


def ln(p, m, k, x1, x2, color, dash=None, width=2.4):
    p.seg(x1, m * x1 + k, x2, m * x2 + k, color, dash, width)


def right(p, P, m, r=.35):
    """A small square where a tangent of gradient m meets the normal."""
    u = 1 / sqrt(1 + m * m)
    a, b = (r * u, r * m * u), (-r * m * u, r * u)
    x, y = P
    p.seg(x + a[0], y + a[1], x + a[0] + b[0], y + a[1] + b[1], INK, None, 1.4), p.seg(x + b[0], y + b[1], x + a[0] + b[0], y + a[1] + b[1], INK, None, 1.4)


def ell(a, b, h=0, k=0):
    return lambda t: (h + a * math.cos(t), k + b * math.sin(t))


def hyp(a, b, sgn=1, h=0, k=0):
    return lambda t: (h + sgn * a * math.cosh(t), k + b * math.sinh(t))


def parab(a, h=0, k=0):
    return lambda t: (h + a * t * t, k + 2 * a * t)


TAU = 2 * math.pi


def draw():
    save = lambda s, n: s.save(n, OUT)  # noqa: E731
    s = Pic(640, 250, 'Cutting a cone')
    for i, (n, c) in enumerate((('circle', GREEN), ('ellipse', BLUE), ('parabola', ORANGE), ('hyperbola', RED))):
        x = 85 + 157 * i
        s.poly([(x, 30), (x - 60, 190), (x + 60, 190)], SAND)
        s.add(f'<ellipse cx="{x}" cy="190" rx="60" ry="13" fill="{SAND}" stroke="{INK}" stroke-width="2"/>')
        q = {'circle': (-52, 130, 52, 130), 'ellipse': (-58, 150, 40, 98), 'parabola': (-20, 62, 34, 206), 'hyperbola': (26, 72, 26, 208)}[n]
        s.line(x + q[0], q[1], x + q[2], q[3], c, 4), s.t(x, 234, n, c)
    save(s, 'con-cuts.svg')
    s, p = grid('Three curves with one focus and one directrix', (-4, 7), (-4.5, 4.5), 38)
    # focus at the origin, directrix x = -2: r = 2e / (1 - e cos t)
    for e, c in ((.5, GREEN), (1, BLUE), (2, RED)):
        f = lambda t, e=e: (2 * e / (1 - e * math.cos(t)) * math.cos(t), 2 * e / (1 - e * math.cos(t)) * math.sin(t))  # noqa: E731
        lo = {.5: 0, 1: .05, 2: math.acos(.5) + .02}[e]
        for t in (2.2, 3, 4):
            q = f(t)
            near(math.hypot(*q), e * (q[0] + 2))
        par(p, f, lo, TAU - lo, c)
    p.seg(-2, -4.5, -2, 4.5, GREY, None, 2.4), p.dot(0, 0, 'S', dx=8, dy=18), p.text(-2.9, 4, 'directrix', GREY), p.text(1.6, 1.25, 'e = 0.5', GREEN), p.text(4.9, 3.4, 'e = 1', BLUE), p.text(1.1, 4.1, 'e = 2', RED)
    save(s, 'con-ecc.svg')
    s, p = grid('What a parabola is', (-2.5, 6), (-5, 5), 34)
    par(p, parab(1), -2.5, 2.5), p.seg(-1, -5, -1, 5, RED, None, 2.6), p.dot(1, 0, 'focus', dx=10, dy=18), p.dot(0, 0, 'vertex', INK, dx=-8, dy=18, anchor='end')
    for y, c in ((2.8, GREEN), (4, ORANGE), (-4.4, GREY)):
        P = (y * y / 4, y)
        near(math.dist(P, (1, 0)), P[0] + 1), p.seg(1, 0, *P, c, None, 2), p.seg(-1, y, *P, c, None, 2), p.dot(*P, color=c)
    p.text(-1.8, 4.5, 'directrix', RED)
    save(s, 'par-def.svg')
    s, p = grid('y² = 12x', (-4, 8), (-8, 8), 24, (-3, 3, 6), (-6, 6))
    par(p, parab(3), -2, 2), p.seg(-3, -8, -3, 8, RED, None, 2.4), p.seg(3, -6, 3, 6, GREEN, None, 2.8), p.dot(3, 0, '(3, 0)', dx=9, dy=-6), p.text(4.6, 2.9, '12 long', GREEN), p.text(-3.1, 8.4, 'x = −3', RED)
    save(s, 'par-ex1.svg')
    s, p = grid('A satellite dish', (-3, 3), (-.5, 3.4), 80, (-2, 2), (.5, 2))
    par(p, lambda t: (t, t * t / 8), -2, 2, INK, 5)
    for x in (-1.5, -.8, .8, 1.5):
        q = (x, x * x / 8)
        arrow(s, *p.P(x, 3.2), *p.P(*q), BLUE, 1.8), arrow(s, *p.P(*q), *p.P(0, 2), ORANGE, 1.8)
    p.dot(0, 2, 'focus, 2 m up', RED, dx=12, dy=-10), p.text(2.35, .5, '(2, 0.5)', INK)
    save(s, 'par-ex2.svg')
    s, p = grid('A moved parabola', (-2, 7), (-4, 8), 32, (-1, 1, 3, 5), (2, 4, 6))
    par(p, parab(2, 1, 2), -2, 2), p.seg(-1, -4, -1, 8, RED, None, 2.4), p.seg(-2, 2, 7, 2, GREY), p.dot(1, 2, '(1, 2)', INK, dx=8, dy=20), p.dot(3, 2, 'focus (3, 2)', dx=8, dy=-10), p.text(-.2, 7.4, 'x = −1', RED)
    save(s, 'par-ex3.svg')
    s, p = grid('A tangent and a normal', (-1, 6), (-1, 5), 54)
    par(p, parab(.75), 0, 2.6), par(p, parab(.75), -.5, 0)
    P, m = (.75 * 1.44, 1.8), 1.5 / 1.8
    ln(p, m, P[1] - m * P[0], -1, 4.5, RED), ln(p, -1 / m, P[1] + P[0] / m, 0, 3.1, GREEN), right(p, P, m, .28), p.dot(*P), p.text(3.9, 4.55, 'tangent', RED), p.text(3.1, .35, 'normal', GREEN)
    save(s, 'par-tannorm.svg')
    s, p = grid('Chords turning into the tangent', (-1, 7), (0, 6.5), 50)
    par(p, parab(1), 0, 2.6), p.dot(1, 2, 'P', INK, dx=-6, dy=-10, anchor='end')
    for y, c in ((5, GREY), (4, ORANGE), (3, GREEN)):
        q = (y * y / 4, y)
        m = 4 / (y + 2)
        near(m, (y - 2) / (q[0] - 1)), ln(p, m, 2 - m, -.5, min(6.8, q[0] + .8), c, None, 2), p.dot(*q, color=c)
    ln(p, 1, 1, -.8, 5, RED, None, 3), p.text(4.3, 6, 'tangent', RED)
    save(s, 'par-chord.svg')
    s, p = grid('Tangent and normal to y² = 8x', (-2, 7), (-4, 8), 34, (2, 4, 6), (2, 4, 6))
    par(p, parab(2), -1.5, 2), ln(p, 1, 2, -2, 5.5, RED), ln(p, -1, 6, -1.5, 7, GREEN), right(p, (2, 4), 1), p.dot(2, 4, '(2, 4)', dx=12, dy=5), p.text(4, 7.5, 'y = x + 2', RED), p.text(6, 1.4, 'y = −x + 6', GREEN)
    save(s, 'par-ex4.svg')
    s, p = grid('The normal meets the parabola again', (-1, 21), (-14, 14), 17, (5, 10, 15), (-10, 10))
    par(p, parab(2), -4, 4), ln(p, -1, 6, -1, 19.5, GREEN), p.dot(2, 4, '(2, 4)', dx=14, dy=5), p.dot(18, -12, '(18, −12)', dx=-10, dy=14, anchor='end')
    save(s, 'par-ex5.svg')
    s, p = grid('Three lines of gradient 2', (-3, 5.4), (-8, 10), 28, (1, 3), (4, 8))
    par(p, parab(4), -1.2, 1.3)
    ln(p, 2, 2, -3, 3.8, RED, None, 3), ln(p, 2, 6, -3, 2, GREY, '7 5'), ln(p, 2, -4, -2, 5, GREEN, '7 5'), p.dot(1, 4, '(1, 4)', dx=10, dy=12), p.text(-1.9, 6.6, 'misses', GREY), p.text(3.2, -4.6, 'crosses twice', GREEN), p.text(4.75, 9.5, 'touches', RED)
    save(s, 'par-ex6.svg')

    s, p = grid('Two pins and a string', (-6, 6), (-4, 4.2), 42)
    par(p, ell(5, 3), 0, TAU)
    P = ell(5, 3)(1.05)
    p.seg(-4, 0, *P, ORANGE, None, 2.6), p.seg(4, 0, *P, ORANGE, None, 2.6), p.dot(-4, 0, 'S′', RED, dx=-4, dy=20), p.dot(4, 0, 'S', RED, dx=-4, dy=20), p.dot(*P, 'P', INK, dx=6, dy=-10)
    a, b = math.dist(P, (-4, 0)), math.dist(P, (4, 0))
    near(a + b, 10), p.text(-.9, 1.85, f'{a:.1f}', ORANGE), p.text(3.75, 1.5, f'{b:.1f}', ORANGE), p.text(2.9, -3.8, f'{a:.1f} + {b:.1f} = 10', ORANGE)
    save(s, 'ell-string.svg')
    s, p = grid('The parts of an ellipse', (-6, 6), (-4, 4.2), 42)
    par(p, ell(5, 3), 0, TAU), p.seg(0, 0, 0, 3, GREEN, None, 3), p.seg(0, 0, 4, 0, RED, None, 3), p.seg(0, 3, 4, 0, ORANGE, None, 3), p.seg(0, 3, -4, 0, ORANGE), p.dot(4, 0, 'S', RED, dx=4, dy=18), p.dot(-4, 0, 'S′', RED, dx=-6, dy=18, anchor='end'), p.text(-.3, 1.2, 'b', GREEN), p.text(2, -.55, 'c', RED), p.text(2.3, 1.75, 'a', ORANGE)
    p.seg(-5, -3.6, 5, -3.6, GREY, None, 1.6), p.text(2.4, -3.45, 'major axis, 2a', GREY)
    save(s, 'ell-parts.svg')
    s, p = grid('x²/25 + y²/9 = 1', (-7.5, 7.5), (-4, 4), 36, (-5, 5), (-3, 3))
    par(p, ell(5, 3), 0, TAU)
    for x in (-1, 1):
        p.seg(6.25 * x, -4, 6.25 * x, 4, RED, None, 2.2), p.dot(4 * x, 0, '(4, 0)' if x > 0 else '(−4, 0)', dx=0, dy=-12, anchor='middle')
    p.text(6.85, 3.4, '6.25', RED), p.text(-6.95, 3.4, '−6.25', RED)
    save(s, 'ell-ex1.svg')
    s, p = grid('4x² + 9y² = 36', (-4, 4), (-2.6, 2.6), 58, (-3, 3), (-2, 2))
    par(p, ell(3, 2), 0, TAU), [p.dot(v, 0) for v in (-sqrt(5), sqrt(5))], p.seg(0, 0, 3, 0, RED, None, 3), p.seg(0, 0, 0, 2, GREEN, None, 3), p.text(1.2, .2, 'a = 3', RED), p.text(.5, 1.1, 'b = 2', GREEN)
    save(s, 'ell-ex2.svg')
    s, p = grid('A flower bed', (-6, 6), (-5.2, 5.2), 38)
    par(p, ell(5, 4), 0, TAU, GREEN, 4), p.seg(-3, 0, 0, 4, ORANGE, None, 2.4), p.seg(3, 0, 0, 4, ORANGE, None, 2.4), p.dot(-3, 0, 'peg', RED, dx=0, dy=20, anchor='middle'), p.dot(3, 0, 'peg', RED, dx=0, dy=20, anchor='middle'), p.text(-2, 2.2, '5', ORANGE), p.text(2, 2.2, '5', ORANGE), p.text(1.5, -.55, '3', RED), p.text(.3, 1.7, '4', GREEN), p.text(3.1, -4.9, '10 m long, 8 m wide', INK)
    save(s, 'ell-ex3.svg')
    s, p = grid('A tall ellipse', (-2.5, 4.5), (-6, 2), 44, (-1, 1, 3), (-5, -2, 1))
    par(p, ell(2, 3, 1, -2), 0, TAU), p.dot(1, -2, '(1, −2)', INK), p.dot(1, sqrt(5) - 2, '(1, 0.24)', dx=-6, dy=-10), p.dot(1, -2 - sqrt(5), '(1, −4.24)', dx=0, dy=-12, anchor='middle')
    save(s, 'ell-ex4.svg')
    s, p = grid('Tangents all round an ellipse', (-6, 6), (-4, 4), 40)
    par(p, ell(5, 3), 0, TAU)
    for i in range(8):
        t = TAU * i / 8 + .4
        x, y = ell(5, 3)(t)
        m = -9 * x / 25 / y
        d = 1.2 / sqrt(1 + m * m)
        c = RED if x > 0 and y > 0 else GREEN
        p.seg(x - d, y - m * d, x + d, y + m * d, c, None, 2.8), p.dot(x, y, color=c)
        assert (m < 0) == (x * y > 0)
    save(s, 'ell-grad.svg')
    s, p = grid('Tangent and normal to an ellipse', (-5.5, 7), (-3.5, 4), 42, (-4, -2, 2, 4, 6), (-2, 2))
    par(p, ell(sqrt(20), sqrt(5)), 0, TAU), ln(p, -1, 5, 1.3, 6.8, RED), ln(p, 1, -3, .2, 6.5, GREEN), right(p, (4, 1), 1, .3), p.dot(4, 1, '(4, 1)', dx=-14, dy=5, anchor='end'), p.text(2.7, 3.5, 'y = −x + 5', RED), p.text(5.6, 3.5, 'y = x − 3', GREEN)
    save(s, 'ell-ex5.svg')
    s, p = grid('Two tangents with gradient 1', (-6, 6), (-6, 6), 34, (-3, 3), (-4, 4))
    par(p, ell(3, 4), 0, TAU), ln(p, 1, 5, -6, 1, RED), ln(p, 1, -5, -1, 6, RED), p.dot(-1.8, 3.2), p.dot(1.8, -3.2), p.text(-3.9, 3.4, 'y = x + 5', RED), p.text(4.1, -3.6, 'y = x − 5', RED)
    save(s, 'ell-ex6.svg')

    s, p = grid('What a hyperbola is', (-9, 9), (-6, 6), 30)
    par(p, hyp(4, 3), -2, 2), par(p, hyp(4, 3, -1), -2, 2)
    P = hyp(4, 3)(1.15)
    p.seg(-5, 0, *P, ORANGE, None, 2.4), p.seg(5, 0, *P, ORANGE, None, 2.4), p.dot(-5, 0, 'S′', RED, dx=-6, dy=20), p.dot(5, 0, 'S', RED, dx=6, dy=20), p.dot(*P, 'P', INK, dx=8, dy=14)
    a, b = math.dist(P, (-5, 0)), math.dist(P, (5, 0))
    near(a - b, 8), p.text(-1.2, 2.3, f'{a:.1f}', ORANGE), p.text(6.9, 1.7, f'{b:.1f}', ORANGE), p.text(-.0, -6.7, f'{a:.1f} − {b:.1f} = 8', ORANGE)
    save(s, 'hyp-def.svg')

    def box(p, a, b, h=0, k=0, c=BLUE):
        par(p, hyp(a, b, 1, h, k), -3, 3, c), par(p, hyp(a, b, -1, h, k), -3, 3, c)
        for q in (-1, 1):
            lo, hi = max(p.xr[0], h - (p.yr[1] - k) * a / b, h - (k - p.yr[0]) * a / b), min(p.xr[1], h + (p.yr[1] - k) * a / b, h + (k - p.yr[0]) * a / b)
            p.seg(lo, k + q * b / a * (lo - h), hi, k + q * b / a * (hi - h), ORANGE)
    s, p = grid('The box and its diagonals', (-9, 9), (-6, 6), 30)
    box(p, 4, 3)
    for q in (-1, 1):
        p.seg(-4, 3 * q, 4, 3 * q, GREY, None), p.seg(4 * q, -3, 4 * q, 3, GREY, None)
    p.text(2, .25, 'a', RED), p.seg(0, 0, 4, 0, RED, None, 3), p.seg(0, 0, 0, 3, GREEN, None, 3), p.text(-.4, 1.4, 'b', GREEN), p.text(-4.6, 5.4, 'asymptotes', ORANGE)
    save(s, 'hyp-box.svg')
    s, p = grid('x²/16 − y²/9 = 1', (-9, 9), (-6, 6), 30, (-4, 4), (-3, 3))
    box(p, 4, 3), p.dot(5, 0, '(5, 0)', RED, dx=6, dy=-8), p.dot(-5, 0, '(−5, 0)', RED, dx=-6, dy=-8, anchor='end'), p.text(-5.4, 5.4, 'y = −¾x', ORANGE), p.text(5.2, 5.4, 'y = ¾x', ORANGE)
    save(s, 'hyp-ex1.svg')
    s, p = grid('9x² − 4y² = 36', (-6, 6), (-7, 7), 30, (-2, 2), (-3, 3))
    box(p, 2, 3), p.text(-2.3, 6.3, 'y = −1.5x', ORANGE), p.text(2.4, 6.3, 'y = 1.5x', ORANGE)
    save(s, 'hyp-ex2.svg')
    s = Pic(560, 330, 'Where was the bang?')
    p = Plot(s, (30, 20, 480, 280), (-900, 1300), (-640, 640))
    par(p, hyp(340, sqrt(134400)), -2.5, 2.5, BLUE), par(p, hyp(340, sqrt(134400), -1), -1.6, 1.6, GREY, 1.6, '6 5')
    P = hyp(340, sqrt(134400))(.9)
    p.seg(500, 0, *P, ORANGE, None, 2), p.seg(-500, 0, *P, ORANGE, None, 2), p.dot(500, 0, 'Ada', RED, dx=8, dy=20), p.dot(-500, 0, 'Bola', RED, dx=-4, dy=20, anchor='middle'), p.dot(*P, 'bang?', INK, dx=10, dy=5), p.text(-190, 300, '680 m longer', ORANGE)
    save(s, 'hyp-ex3.svg')
    s, p = grid('Tangent and normal to a hyperbola', (-2, 8.5), (-4.5, 5), 42, (2, 4, 6), (-2, 2, 4))
    par(p, hyp(sqrt(8), 2), -2, 2), ln(p, 1, -2, -.5, 6.8, RED), ln(p, -1, 6, 1.2, 8.3, GREEN), right(p, (4, 2), 1, .3), p.dot(4, 2, '(4, 2)', dx=16, dy=5), p.text(5.2, 4.5, 'y = x − 2', RED), p.text(1.2, 3.5, 'y = −x + 6', GREEN)
    save(s, 'hyp-ex4.svg')
    s, p = grid('xy = 12', (0, 13), (0, 13), 26, (2, 4, 6, 12), (2, 3, 6, 12))
    par(p, lambda t: (t, 12 / t), .93, 13)
    for (x, y), c in (((2, 6), RED), ((4, 3), GREEN), ((6, 2), ORANGE)):
        a, b = p.P(0, y)
        s.rect(a, b, x * 26, y * 26, c, c, 1.6, .22), p.dot(x, y, f'({x}, {y})', c, dx=9, dy=-8)
    save(s, 'hyp-rect.svg')
    s, p = grid('A tangent to xy = 12', (-2, 9), (-2, 13.5), 27, (2, 4, 6), (6, 12))
    par(p, lambda t: (t, 12 / t), .9, 9), ln(p, -3, 12, -.4, 4.6, RED), ln(p, 1 / 3, 16 / 3, -2, 8, GREEN), right(p, (2, 6), -3, .5), p.dot(2, 6, '(2, 6)', dx=22, dy=24), p.dot(4, 0, '(4, 0)', RED, dx=8, dy=-8), p.dot(0, 12, '(0, 12)', RED, dx=10, dy=2), p.text(6.6, 8.3, 'normal', GREEN)
    save(s, 'hyp-ex5.svg')
    s = Pic(640, 190, 'Which conic is it?')
    for i, (n, sg, f, fs) in enumerate((('circle', 'A = B', ell(1.6, 1.6), 1), ('parabola', 'A = 0 or B = 0', parab(.5, -1.4), 0), ('ellipse', 'same sign', ell(2, 1.2), 1), ('hyperbola', 'opposite signs', hyp(.9, .9), 2))):
        p = Plot(s, (15 + 157 * i, 12, 140, 120), (-2.4, 2.4), (-2.05, 2.05))
        par(p, f, *((0, TAU) if fs == 1 else (-3, 3)))
        if fs == 2:
            par(p, hyp(.9, .9, -1), -3, 3)
        s.t(85 + 157 * i, 156, n), s.t(85 + 157 * i, 178, sg, ORANGE, 12.5)
    save(s, 'con-which.svg')
    s, p = grid('4x² − y² − 8x − 4y − 4 = 0', (-4, 6), (-8, 4), 34, (-1, 1, 3), (-6, -2, 2))
    box(p, 1, 2, 1, -2), p.dot(1, -2, '(1, −2)', INK, dx=0, dy=44, anchor='middle')
    save(s, 'hyp-ex6.svg')


if __name__ == '__main__':
    check(), draw()
    print(f'conics: every number holds, {SEEN} answers found in the lessons')
