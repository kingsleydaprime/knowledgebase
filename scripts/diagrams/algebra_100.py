"""Check the numbers in the quadratic and binomial lessons, then draw their pictures.

    python3 scripts/diagrams/algebra_100.py

Run from the vault root. Lessons: mathematics/01-core/02-algebra/04-quadratic-equations and 09-binomial-theorem, and the
factor formulae in 03-geometry-trigonometry/04-trigonometry/06-the-factor-formulae. Roots, coefficients and series are
worked out here on their own, so no answer is taken on trust. Output: mathematics/images/quad-*.svg, binom-*.svg, trig-factor*.svg.
"""
import math
import os
import sys
from fractions import Fraction as F

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from calculus_100 import BLUE, GREEN, GREY, INK, ORANGE, OUT, RED, Plot, near, sqrt  # noqa: E402
from svgkit import Svg  # noqa: E402

C = math.comb


# ------------------------------------------------------------------ helpers the mock exam script uses too
def roots(a, b, c):
    """Real roots, smaller first."""
    d = b * b - 4 * a * c
    assert d >= 0, d
    return sorted(((-b - sqrt(d)) / (2 * a), (-b + sqrt(d)) / (2 * a)))


def croots(a, b, c):
    """Both roots, complex allowed."""
    d = complex(b * b - 4 * a * c) ** .5
    return (-b + d) / (2 * a), (-b - d) / (2 * a)


def same_roots(eq, want, tol=1e-9):
    """eq = (a, b, c) has exactly the roots in want."""
    a, b, c = eq
    p, q = want
    near(abs(-b / a - (p + q)), 0, tol), near(abs(c / a - p * q), 0, tol)


def expand(a, b, n):
    """(a + b x)^n: coefficients of 1, x, x^2, …"""
    return [C(n, r) * a ** (n - r) * b ** r for r in range(n + 1)]


def series(n, b, k):
    """(1 + b x)^n for any n: the first k coefficients, in exact fractions."""
    out, c = [], F(1)
    for r in range(k):
        out.append(c * F(b) ** r)
        c = c * (F(n) - r) / (r + 1)
    return out


def at(coef, x):
    return sum(float(c) * x ** k for k, c in enumerate(coef))


def check():
    # quadratics 1
    for eq, want in (((1, 7, 10), (-5, -2)), ((1, -2, -15), (-3, 5)), ((2, 7, 3), (-3, -.5)), ((1, 6, 4), (-3 - sqrt(5), -3 + sqrt(5))),
                     ((1, -5, 3), ((5 - sqrt(13)) / 2, (5 + sqrt(13)) / 2)), ((2, -8, 5), (2 - sqrt(1.5), 2 + sqrt(1.5))),
                     ((2, 5, -4), ((-5 - sqrt(57)) / 4, (-5 + sqrt(57)) / 4)), ((1, -4, -3), (2 - sqrt(7), 2 + sqrt(7))), ((1, 3, -40), (-8, 5)),
                     ((1, -9, 20), (4, 5)), ((3, -10, -8), (-F(2, 3), 4)), ((1, 8, 3), (-4 - sqrt(13), -4 + sqrt(13))),
                     ((3, 4, -2), ((-4 - sqrt(40)) / 6, (-4 + sqrt(40)) / 6)), ((1, 5, -84), (-12, 7)), ((1, -6, 0), (0, 6))):
        same_roots(eq, want)
        near(roots(*eq)[0], float(want[0])), near(roots(*eq)[1], float(want[1]))
    r2 = lambda *e: [f'{v:.2f}' for v in roots(*e)]  # noqa: E731
    assert r2(1, 6, 4) == ['-5.24', '-0.76'] and r2(1, -5, 3) == ['0.70', '4.30'] and r2(2, -8, 5) == ['0.78', '3.22']
    assert r2(2, 5, -4) == ['-3.14', '0.64'] and r2(1, -4, -3) == ['-0.65', '4.65'] and r2(3, 4, -2) == ['-1.72', '0.39']
    assert r2(1, 8, 3) == ['-7.61', '-0.39']
    near(3 / roots(1, -4, -3)[1], roots(1, -4, -3)[1] - 4)
    # quadratics 2
    D = lambda a, b, c: b * b - 4 * a * c  # noqa: E731
    assert (D(2, -3, -1), D(4, -12, 9), D(1, 2, 5)) == (17, 0, -16) and roots(4, -12, 9) == [1.5, 1.5]
    assert D(1, 6, 9) == D(1, -6, 9) == 0 and all((D(1, k, k + 3) > 0) == ((k - 6) * (k + 2) > 0) for k in range(-30, 30))
    assert D(1, 10, 25) == 0 and all((D(1, 4, m) >= 0) == (m <= 4) for m in range(-20, 20)) and D(3, 2, 1) == -8
    s, p = F(-5, 2), F(-3)                                            # 2x² + 5x − 6
    same_roots((2, 5, -6), roots(2, 5, -6)), near(sum(roots(2, 5, -6)), float(s))
    a, b = roots(1, -6, 4)                                            # sum 6, product 4
    near(a * a + b * b, 28), near(1 / a + 1 / b, 1.5), near(a ** 3 + b ** 3, 144), near((b - a) ** 2, 20)
    near(a / b + b / a, 7)
    a, b = croots(2, -4, 5)                                           # sum 2, product 5/2: complex roots, real answers
    near(abs(a * a + b * b - (-1)), 0)
    same_roots((2, -1, -15), (3, F(-5, 2))), same_roots((3, 5, -2), (F(1, 3), -2))
    a, b = roots(1, -5, 2)
    same_roots((1, -9, 16), (a + 2, b + 2)), same_roots((2, -5, 1), (1 / a, 1 / b)), same_roots((1, -21, 4), (a * a, b * b))
    same_roots((1, -8, 12), (2, 6))
    a, b = roots(1, -7, 3)
    near(a * a + b * b, 43), near(1 / a + 1 / b, 7 / 3), same_roots((1, -14, 12), (2 * a, 2 * b)), same_roots((1, -10, 16), (2, 8))
    # binomial 1
    assert expand(2, 1, 4) == [16, 32, 24, 8, 1] and expand(-3, 2, 4) == [81, -216, 216, -96, 16]
    assert [C(5, r) for r in range(6)] == [1, 5, 10, 10, 5, 1] and [5 - 2 * r for r in range(6)] == [5, 3, 1, -1, -3, -5]
    assert C(8, 5) * 2 ** 3 == 448 == expand(2, 1, 8)[5] and C(8, 5) == 56 == C(8, 3)
    assert C(6, 4) * 2 ** 4 == 240 and 12 - 3 * 4 == 0
    assert C(6, 2) * 2 ** 2 == 60 and C(6, 3) * -8 == -160
    v = [F(C(5, r), 50 ** r) for r in range(6)]
    assert [float(x) for x in v[:4]] == [1, .1, .004, .00008] and f'{float(sum(v[:4])):.5f}' == '1.10408' and f'{1.02 ** 5:.8f}' == '1.10408080'
    assert f'{1000000 * 1.02 ** 5:.0f}' == '1104081'
    assert expand(1, 3, 4) == [1, 12, 54, 108, 81] and expand(2, -1, 5) == [32, -80, 80, -40, 10, -1]
    assert C(9, 3) == 84 and 9 - 3 * 3 == 0 and expand(1, -2, 7)[3] == -280 and C(5, 2) * 9 == 90 and C(8, 4) == 70 and C(10, 3) == 120
    assert f'{.99 ** 6:.4f}' == '0.9415' and round(1 - .06 + .0015 - .00002, 5) == .94148
    # binomial 2
    assert series(-2, 1, 5) == [1, -2, 3, -4, 5] and series(F(1, 2), 1, 4) == [1, F(1, 2), F(-1, 8), F(1, 16)]
    assert series(F(-1, 3), -3, 4) == [1, 1, 2, F(14, 3)]
    assert [2 * c for c in series(F(1, 2), F(1, 4), 3)] == [2, F(1, 4), F(-1, 64)]
    assert [c / 9 for c in series(-2, F(-1, 3), 4)] == [F(1, 9), F(2, 27), F(1, 27), F(4, 243)]
    e = series(F(-1, 2), -1, 3)
    assert e == [1, F(1, 2), F(3, 8)] and [e[0], e[1] + 2, e[2] + 2 * e[1]] == [1, F(5, 2), F(11, 8)]
    assert round(1 + .01 - .00005, 5) == 1.00995 and f'{sqrt(1.02):.6f}' == '1.009950'
    assert f'{1003 ** (1 / 3):.5f}' == '10.00999' and round(10 * (1 + .001 - .000001), 5) == 10.00999
    assert series(F(1, 3), 1, 3) == [1, F(1, 3), F(-1, 9)]
    assert series(-1, 1, 4) == [1, -1, 1, -1] and round(at(series(-1, 1, 4), .5), 3) == .625 and round(at(series(-1, 1, 4), 2), 3) == -5
    assert series(-1, 2, 4) == [1, -2, 4, -8] and series(F(1, 2), 2, 3) == [1, 1, F(-1, 2)] and series(-3, 1, 3) == [1, -3, 6]
    assert [3 * c for c in series(F(1, 2), F(1, 9), 3)] == [3, F(1, 6), F(-1, 216)]
    assert f'{sqrt(.96):.4f}' == '0.9798' and round(1 - .02 - .0002, 4) == .9798
    g = series(-1, -3, 3)
    assert g == [1, 3, 9] and [g[0], g[1] + 1, g[2] + g[1]] == [1, 4, 12]
    # factor formulae
    s, c, d = (lambda t: math.sin(math.radians(t))), (lambda t: math.cos(math.radians(t))), range(0, 360, 7)
    for P in d:
        for Q in d:
            h, k = (P + Q) / 2, (P - Q) / 2
            near(s(P) + s(Q), 2 * s(h) * c(k)), near(s(P) - s(Q), 2 * c(h) * s(k))
            near(c(P) + c(Q), 2 * c(h) * c(k)), near(c(P) - c(Q), -2 * s(h) * s(k))
    assert [t for t in range(1, 90) if abs(s(4 * t) - s(2 * t)) < 1e-9] == [30]
    assert (f'{s(45) + s(15):.3f}', f'{c(45) + c(15):.3f}', f'{math.tan(math.radians(30)):.3f}') == ('0.966', '1.673', '0.577')
    near(s(75) + s(15), sqrt(6) / 2), near(c(75) - c(15), -sqrt(2) / 2)
    assert f'{s(75) + s(15):.4f}' == '1.2247'
    near(s(50) + s(10), c(20))
    for t in range(1, 40, 3):
        near((s(3 * t) + s(t)) / (c(3 * t) + c(t)), s(2 * t) / c(2 * t))
    assert [t for t in range(181) if abs(s(3 * t) + s(t)) < 1e-9] == [0, 90, 180]
    assert [t for t in range(181) if abs(c(5 * t) + c(t)) < 1e-9 and t <= 90] == [30, 45, 90]


# ------------------------------------------------------------------ pictures
def curve(name, title, eq, marks, xr, yr, xt, yt, extra=None, size=(500, 290)):
    """A parabola with its roots marked. marks: (x, label)."""
    a, b, c = eq
    f = lambda x: a * x * x + b * x + c  # noqa: E731
    s = Svg(*size, title)
    p = Plot(s, (30, 20, size[0] - 65, size[1] - 45), xr, yr, xt, yt)
    p.curve(f)
    for k, (x, lab) in enumerate(marks):                        # labels go between the roots, where the curve is below the axis
        near(f(x), 0, 1e-9)
        p.dot(x, 0, lab, dx=-9 if k else 9, dy=-9, anchor='end' if k else 'start')
    if extra:
        extra(p, f)
    s.save(name, OUT)


def squares(name, title, half, side_lab, halfs, corner, whole, size=(520, 270)):
    """x² + 2hx laid out as a square with a corner missing."""
    s = Svg(*size, title)
    X, H, x0, y0 = 130, 55, 40, 35
    s.rect(x0, y0, X, X, '#dbeafe', stroke=BLUE, width=2), s.text(x0 + X / 2, y0 + X / 2 + 6, 'x²', size=20, weight='700')
    s.rect(x0 + X, y0, H, X, '#fef3c7', stroke=ORANGE, width=2), s.text(x0 + X + H / 2, y0 + X / 2 + 6, halfs, size=16, weight='700')
    s.rect(x0, y0 + X, X, H, '#fef3c7', stroke=ORANGE, width=2), s.text(x0 + X / 2, y0 + X + H / 2 + 6, halfs, size=16, weight='700')
    s.add(f'<rect x="{x0 + X}" y="{y0 + X}" width="{H}" height="{H}" fill="#d1fae5" stroke="{GREEN}" stroke-width="2" stroke-dasharray="6 4"/>')
    s.text(x0 + X + H / 2, y0 + X + H / 2 + 6, corner, size=16, color=GREEN, weight='700')
    for v, lab in ((X / 2, 'x'), (X + H / 2, half)):
        s.text(x0 + v, y0 - 10, lab, size=15), s.text(x0 - 16, y0 + v + 5, lab, size=15)
    for k, (t, c) in enumerate(((side_lab, INK), ('is the square without its corner.', INK), (f'Add the corner, {corner}:', GREEN), (whole, INK))):
        s.text(255, 80 + 32 * k, t, size=15.5, color=c, anchor='start', weight='700' if k in (0, 3) else 'normal')
    s.save(name, OUT)


def pair(name, title, eqs, size=(560, 250)):
    """Old and new curve side by side. eqs: (heading, (a, b, c), xr, yr, xt)."""
    s = Svg(*size, title)
    w = size[0] / len(eqs)
    for i, (h, (a, b, c), xr, yr, xt) in enumerate(eqs):
        p = Plot(s, (w * i + 24, 46, w - 55, size[1] - 78), xr, yr, xt, ())
        s.text(w * i + w / 2, 24, h, size=13.5, weight='700')
        p.curve(lambda x: a * x * x + b * x + c, color=(BLUE, ORANGE, GREEN)[i])
        if b * b - 4 * a * c >= 0:
            for r in set(roots(a, b, c)):
                p.dot(r, 0)
    s.save(name, OUT)


def draw_quad():
    curve('quad-what.svg', 'Where the curve crosses 0', (1, -4, 3), ((1, 'x = 1'), (3, 'x = 3')), (-1.2, 5.2), (-2, 6), range(-1, 6), (2, 4),
          lambda p, f: p.text(2, 4.6, 'y = x² − 4x + 3', BLUE))
    s = Svg(520, 230, 'A yard of 40 square metres')
    s.rect(60, 40, 260, 140, '#d1fae5', stroke=GREEN, width=2.5)
    s.text(190, 118, 'area = 40 m²', size=17, weight='700'), s.text(190, 204, 'x + 3', size=17, weight='700'), s.text(38, 116, 'x', size=17, weight='700')
    s.text(345, 95, 'x(x + 3) = 40', size=17, anchor='start', weight='700'), s.text(345, 128, 'x² + 3x − 40 = 0', size=17, anchor='start', weight='700')
    s.save('quad-yard.svg', OUT)
    s = Svg(560, 210, 'Splitting a square into two brackets')
    for x0, a, b, t in ((50, 2, 5, 'x² + 7x + 10'), (330, 3, 4, 'x² + 7x + 12')):
        X, u = 80, 12
        W, V = X + b * u, X + a * u
        s.rect(x0, 40, X, X, '#dbeafe', stroke=BLUE, width=2), s.text(x0 + X / 2, 86, 'x²', size=17, weight='700')
        s.rect(x0 + X, 40, b * u, X, '#fef3c7', stroke=ORANGE, width=2), s.text(x0 + X + b * u / 2, 86, f'{b}x', size=15, weight='700')
        s.rect(x0, 40 + X, X, a * u, '#fef3c7', stroke=ORANGE, width=2), s.text(x0 + X / 2, 45 + X + a * u / 2, f'{a}x', size=15, weight='700')
        s.rect(x0 + X, 40 + X, b * u, a * u, '#d1fae5', stroke=GREEN, width=2), s.text(x0 + X + b * u / 2, 45 + X + a * u / 2, a * b, size=15, weight='700')
        s.text(x0 + X / 2, 30, 'x', size=15), s.text(x0 + X + b * u / 2, 30, b, size=15), s.text(x0 - 14, 85, 'x', size=15), s.text(x0 - 14, 45 + X + a * u / 2, a, size=15)
        s.text(x0 + W / 2, 40 + V + 28, f'{t} = (x + {a})(x + {b})', size=14, weight='700')
    s.save('quad-split.svg', OUT)
    curve('quad-ex1.svg', 'x² + 7x + 10 = 0', (1, 7, 10), ((-5, '−5'), (-2, '−2')), (-7.4, 1), (-3.2, 7), range(-7, 1), (3, 6))
    curve('quad-ex2.svg', 'x² − 2x − 15 = 0', (1, -2, -15), ((-3, '−3'), (5, '5')), (-5, 7), (-18, 12), range(-5, 8), (-15, -10, -5, 5, 10))
    curve('quad-ex3.svg', '2x² + 7x + 3 = 0', (2, 7, 3), ((-3, '−3'), (-.5, '−½')), (-4.4, 1), (-4, 7), range(-4, 2), (3, 6))
    squares('quad-square.svg', 'Completing the square', '3', 'x² + 6x', '3x', '9', 'x² + 6x + 9 = (x + 3)²')
    curve('quad-ex4.svg', 'x² + 6x + 4 = 0', (1, 6, 4), ((-3 - sqrt(5), '−5.24'), (-3 + sqrt(5), '−0.76')), (-7, 1), (-6, 6), range(-7, 1), (-3, 3),
          lambda p, f: (p.seg(-3, 0, -3, -5, GREY), p.dot(-3, -5, 'x = −3', GREEN, dx=0, dy=19, anchor='middle')))
    curve('quad-ex5.svg', 'x² − 5x + 3 = 0', (1, -5, 3), (((5 - sqrt(13)) / 2, '0.70'), ((5 + sqrt(13)) / 2, '4.30')), (-1, 6), (-4.4, 6), range(-1, 7), (-2, 2, 4),
          lambda p, f: (p.seg(2.5, 0, 2.5, -3.25, GREY), p.dot(2.5, -3.25, 'x = 2.5', GREEN, dx=0, dy=19, anchor='middle')))
    curve('quad-ex6.svg', '2x² − 8x + 5 = 0', (2, -8, 5), ((2 - sqrt(1.5), '0.78'), (2 + sqrt(1.5), '3.22')), (-.6, 4.6), (-4.4, 7), range(0, 5), (-2, 2, 4, 6),
          lambda p, f: (p.seg(2, 0, 2, -3, GREY), p.dot(2, -3, 'x = 2', GREEN, dx=0, dy=19, anchor='middle')))
    s = Svg(560, 170, 'What the formula says')
    X = lambda v: 60 + (v - 0) / 8 * 440  # noqa: E731
    s.line(40, 95, 520, 95, width=2)
    for v, t, c in ((1, 'one root', ORANGE), (4, 'the middle, −b/2a', GREEN), (7, 'the other root', ORANGE)):
        s.circle(X(v), 95, 7, c, '#ffffff'), s.text(X(v), 128, t, size=14.5, color=c, weight='700')
    for a, b in ((1, 4), (4, 7)):
        s.line(X(a) + 10, 65, X(b) - 10, 65, BLUE, 2), s.text((X(a) + X(b)) / 2, 50, '√(b² − 4ac) / 2a', size=14.5, color=BLUE, weight='700')
        for e, d in ((X(a) + 10, 1), (X(b) - 10, -1)):
            s.path(f'M {e + 8 * d:.1f} 60 L {e:.1f} 65 L {e + 8 * d:.1f} 70', BLUE, 2)
    s.save('quad-formula.svg', OUT)
    curve('quad-ex7.svg', '2x² + 5x − 4 = 0', (2, 5, -4), ((roots(2, 5, -4)[0], '−3.14'), (roots(2, 5, -4)[1], '0.64')), (-4.4, 2), (-8, 7), range(-4, 3), (-6, -3, 3, 6))
    s = Svg(500, 300, 'x − 4 meets 3/x')
    p = Plot(s, (30, 20, 435, 255), (-3, 6.4), (-7, 6), range(-3, 7), (-6, -4, -2, 2, 4))
    p.curve(lambda x: 3 / x if x else 99, -3, -.4), p.curve(lambda x: 3 / x, .4, 6.4), p.curve(lambda x: x - 4, color=GREEN)
    for x, t, dx, an in ((roots(1, -4, -3)[0], 'x = −0.65', -12, 'end'), (roots(1, -4, -3)[1], 'x = 4.65', -8, 'end')):
        p.dot(x, x - 4, t, dx=dx, dy=-2 if x < 0 else -12, anchor=an)
    p.text(1.6, 4, 'y = 3/x', BLUE), p.text(2.9, -2.2, 'y = x − 4', GREEN)
    s.save('quad-ex8.svg', OUT)
    s = Svg(460, 260, 'A ladder of 13 metres')
    s.line(60, 220, 60, 30, INK, 5), s.line(40, 220, 420, 220, INK, 2), s.line(60, 50, 60 + 170 * 5 / 12, 220, ORANGE, 5)
    s.text(31, 138, 'x + 7', size=16, weight='700'), s.text(96, 244, 'x', size=16, weight='700')
    s.text(118, 128, '13 m', size=16, color=ORANGE, weight='700', anchor='start')
    s.text(200, 110, 'x² + (x + 7)² = 13²', size=16, anchor='start', weight='700')
    assert 5 * 5 + (5 + 7) ** 2 == 13 * 13
    same_roots((2, 14, 49 - 169), (5, -12))
    s.save('quad-ladder.svg', OUT)

    pair('quad-three.svg', 'Two roots, one root, none', (('D > 0: two real roots', (1, 0, -2), (-2.6, 2.6), (-3, 4), ()), ('D = 0: one repeated root', (1, 0, 0), (-2.6, 2.6), (-3, 4), ()),
                                                     ('D < 0: no real root', (1, 0, 1.5), (-2.6, 2.6), (-3, 4), ())), (620, 220))
    pair('quad-nature.svg', 'Three equations, three kinds of root', (('2x² − 3x − 1', (2, -3, -1), (-1.4, 2.9), (-3, 5), range(-1, 3)), ('4x² − 12x + 9', (4, -12, 9), (-.5, 3.5), (-3, 9), range(0, 4)),
                                                                  ('x² + 2x + 5', (1, 2, 5), (-4, 2.4), (-3, 11), range(-4, 3))), (640, 230))
    pair('quad-equal.svg', 'k = 6 and k = −6', (('k = 6: x² + 6x + 9', (1, 6, 9), (-6.5, .9), (-2, 9), range(-6, 1)), ('k = −6: x² − 6x + 9', (1, -6, 9), (-.9, 6.5), (-2, 9), range(0, 7))))
    s = Svg(520, 280, 'k² − 4k − 12')
    f = lambda k: k * k - 4 * k - 12  # noqa: E731
    p = Plot(s, (30, 20, 455, 235), (-5, 9), (-18, 22), range(-5, 10), (-15, -10, -5, 5, 10, 15), xlab='k')
    p.curve(f, -5, -2, GREEN), p.curve(f, -2, 6, RED), p.curve(f, 6, 9, GREEN), p.dot(-2, 0), p.dot(6, 0)
    p.text(-1.8, 17, 'above 0: k < −2', GREEN), p.text(4.9, 17, 'above 0: k > 6', GREEN), p.text(2, -7, 'below 0', RED)
    s.save('quad-range.svg', OUT)
    s = Svg(560, 185, 'Where the sum and the product sit')
    for x, t, c in ((70, 'a', INK), (105, 'x²', INK), (150, '+', INK), (190, 'b', BLUE), (217, 'x', INK), (262, '+', INK), (300, 'c', GREEN), (345, '=', INK), (380, '0', INK)):
        s.text(x, 60, t, size=30, color=c, weight='700')
    s.path('M 190 72 L 150 120', BLUE, 2), s.path('M 300 72 L 370 120', GREEN, 2)
    s.text(140, 145, 'sum: α + β = −b/a', size=17, color=BLUE, weight='700'), s.text(400, 145, 'product: αβ = c/a', size=17, color=GREEN, weight='700')
    s.save('quad-sumprod.svg', OUT)
    curve('quad-ex4b.svg', '2x² + 5x − 6 = 0', (2, 5, -6), ((roots(2, 5, -6)[0], 'α'), (roots(2, 5, -6)[1], 'β')), (-4.6, 2.2), (-11, 7), range(-4, 3), (-9, -6, -3, 3, 6),
          lambda p, f: (p.seg(-1.25, 0, -1.25, f(-1.25), GREY), p.text(-1.25, 1.2, 'halfway: −5/4', GREEN)))
    s = Svg(520, 245, 'The square on α + β')
    A, B = 120, 65
    for x, y, w, h, c, e, t in ((40, 35, A, A, '#dbeafe', BLUE, 'α²'), (40 + A, 35, B, A, '#fef3c7', ORANGE, 'αβ'), (40, 35 + A, A, B, '#fef3c7', ORANGE, 'αβ'), (40 + A, 35 + A, B, B, '#dbeafe', BLUE, 'β²')):
        s.rect(x, y, w, h, c, stroke=e, width=2), s.text(x + w / 2, y + h / 2 + 6, t, size=17, weight='700')
    for v, t in ((A / 2, 'α'), (A + B / 2, 'β')):
        s.text(40 + v, 25, t, size=16), s.text(24, 35 + v + 5, t, size=16)
    for k, t in enumerate(('whole square: (α + β)²', 'take away the two orange', 'pieces, 2αβ', 'left: α² + β²')):
        s.text(255, 75 + 30 * k, t, size=15.5, anchor='start', color=ORANGE if k in (1, 2) else INK, weight='700')
    s.save('quad-alpha.svg', OUT)
    a, b = roots(1, -6, 4)
    curve('quad-ex5b.svg', 'x² − 6x + 4 = 0', (1, -6, 4), ((a, 'α'), (b, 'β')), (-1, 7), (-6.4, 6), range(-1, 8), (-4, -2, 2, 4),
          lambda p, f: (p.seg(a, -2, b, -2, GREEN, None), p.text(3, -1.2, 'β − α = 2√5', GREEN)))
    curve('quad-ex7b.svg', 'Built from its roots', (2, -1, -15), ((-2.5, '−2.5'), (3, '3')), (-4, 4.6), (-18, 14), range(-4, 5), (-15, -10, -5, 5, 10))
    a, b = roots(1, -5, 2)
    s = Svg(560, 270, 'Both roots move 2 to the right')
    p = Plot(s, (25, 20, 505, 225), (-1, 8), (-5.4, 6), range(-1, 9), (-4, -2, 2, 4))
    p.curve(lambda x: x * x - 5 * x + 2), p.curve(lambda x: x * x - 9 * x + 16, color=ORANGE)
    for r, c, t, e in ((a, BLUE, 'α', 0), (b, BLUE, 'β', 1), (a + 2, ORANGE, 'α + 2', 0), (b + 2, ORANGE, 'β + 2', 1)):
        p.dot(r, 0, t, c, dx=-8 if e else 8, anchor='end' if e else 'start')
    s.save('quad-shift.svg', OUT)
    pair('quad-recip.svg', 'Roots turned upside down', (('x² − 5x + 2 = 0: 0.44, 4.56', (1, -5, 2), (-.6, 5.4), (-5, 5), range(0, 6)), ('2x² − 5x + 1 = 0: 0.22, 2.28', (2, -5, 1), (-.6, 3), (-3, 4), range(0, 4))))
    assert [f'{v:.2f}' for v in (a, b, 1 / b, 1 / a)] == ['0.44', '4.56', '0.22', '2.28']
    curve('quad-ex10.svg', 'One root three times the other', (1, -8, 12), ((2, '2'), (6, '3 × 2 = 6')), (-1, 9), (-5, 13), range(-1, 10), (-3, 3, 6, 9, 12))


def pascal(s, x, y, rows, dx=46, dy=36, hot=(), size=17):
    for n in range(rows):
        for r in range(n + 1):
            px, py = x + (r - n / 2) * dx, y + n * dy
            if (n, r) in hot:
                s.circle(px, py - 6, 15, '#fef3c7', ORANGE)
            s.text(px, py, C(n, r), size=size, weight='700')
        s.text(x - rows * dx / 2 - 38, y + n * dy, f'n = {n}', size=13, color=GREY)


def terms(name, title, vals, labs, hot=None, note=None, size=(540, 260), neg=False):
    """Bars for the size of each term or coefficient."""
    s = Svg(*size, title)
    m = max(abs(float(v)) for v in vals)
    low = abs(min(0, *map(float, vals)))
    H = (size[1] - 110 - (20 if neg else 0)) * m / (max(map(float, vals)) + low)      # one scale for up and down
    base, w = size[1] - 60 - (20 if neg else 0) - H * low / m, (size[0] - 60) / len(vals)
    for k, (v, l) in enumerate(zip(vals, labs)):
        h, x = float(v) / m * H, 30 + k * w
        c = ORANGE if k == hot else (RED if v < 0 else BLUE)
        s.rect(x + w * .15, min(base, base - h), w * .7, abs(h), c, stroke=c, width=1.5, opacity=.45)
        s.text(x + w / 2, base - h - 8 if h >= 0 else base - h + 17, str(v).replace('-', '−'), size=14, weight='700')
        s.text(x + w / 2, size[1] - 32, l, size=14)
    s.line(25, base, size[0] - 25, base, width=1.5)
    if note:
        s.text(size[0] / 2, size[1] - 10, note, size=13.5, color=ORANGE, weight='700')
    s.save(name, OUT)


def draw_binom():
    s = Svg(580, 270, 'Picking one letter from each bracket')
    s.text(290, 30, '(a + b)(a + b)(a + b)', size=19, weight='700')
    for k, (w, t, lab) in enumerate(((['aaa'], 'a³', '1 way'), (['aab', 'aba', 'baa'], '3a²b', '3 ways'), (['abb', 'bab', 'bba'], '3ab²', '3 ways'), (['bbb'], 'b³', '1 way'))):
        x = 80 + 140 * k
        assert len(w) == C(3, k)
        s.rect(x - 58, 55, 116, 140, '#dbeafe' if k % 2 == 0 else '#fef3c7', stroke=BLUE if k % 2 == 0 else ORANGE, width=1.8)
        for j, v in enumerate(w):
            s.text(x, 90 + 32 * j if len(w) > 1 else 122, v, size=18)
        s.text(x, 184, lab, size=13.5, color=GREY), s.text(x, 225, t, size=20, weight='700')
    s.text(290, 257, 'together: a³ + 3a²b + 3ab² + b³', size=15, weight='700')
    s.save('binom-pick.svg', OUT)
    s = Svg(480, 270, "Pascal's triangle")
    pascal(s, 270, 35, 7, hot=((3, 1), (3, 2), (4, 2)))
    s.save('binom-pascal.svg', OUT)
    terms('binom-ex1.svg', '(x + 2)⁴', [1, 8, 24, 32, 16], ['x⁴', 'x³', 'x²', 'x', '1'], size=(480, 240))
    terms('binom-ex2.svg', '(2x − 3)⁴', [16, -96, 216, -216, 81], ['x⁴', 'x³', 'x²', 'x', '1'], size=(480, 290), neg=True)
    terms('binom-ex3.svg', '(x + 1/x)⁵', [1, 5, 10, 10, 5, 1], ['x⁵', 'x³', 'x', '1/x', '1/x³', '1/x⁵'], size=(500, 240))
    s = Svg(560, 230, 'Choosing 2 brackets out of 4')
    from itertools import combinations
    picks = list(combinations(range(4), 2))
    assert len(picks) == C(4, 2) == 6
    for k, pk in enumerate(picks):
        x, y = 40 + 175 * (k % 3), 40 + 95 * (k // 3)
        for j in range(4):
            on = j in pk
            s.rect(x + 34 * j, y, 30, 38, '#fef3c7' if on else '#dbeafe', stroke=ORANGE if on else BLUE, width=2)
            s.text(x + 34 * j + 15, y + 26, 'b' if on else 'a', size=18, weight='700', color=ORANGE if on else BLUE)
    s.text(280, 212, '4 brackets, b from 2 of them: 6 ways, so 6a²b²', size=15, weight='700')
    s.save('binom-choose.svg', OUT)
    s = Svg(580, 225, 'The parts of one term')
    s.text(290, 95, '56 · 2³ · x⁵', size=32, weight='700')
    for x, tx, a, b, c in ((222, 95, 'how many ways', '8 choose 5 = 56', INK), (288, 290, 'the first part, 2,', 'to the power 8 − 5 = 3', BLUE), (352, 487, 'the second part, x,', 'to the power r = 5', ORANGE)):
        s.line(x, 108, tx, 145, c, 1.8), s.text(tx, 166, a, size=14, color=c, weight='700'), s.text(tx, 186, b, size=14, color=c)
    s.text(290, 40, 'One term of (2 + x)⁸', size=16, color=GREY)
    s.save('binom-term.svg', OUT)
    terms('binom-ex4.svg', '(2 + x)⁸', expand(2, 1, 8), ['1', 'x', 'x²', 'x³', 'x⁴', 'x⁵', 'x⁶', 'x⁷', 'x⁸'], 5, 'the x⁵ term: 448')
    terms('binom-ex5.svg', '(x² + 2/x)⁶', [C(6, r) * 2 ** r for r in range(7)], ['x¹²', 'x⁹', 'x⁶', 'x³', '1', '1/x³', '1/x⁶'], 4, 'the constant term, r = 4: 240')
    terms('binom-ex6.svg', '(1 + 2x)⁶', expand(1, 2, 6), ['1', 'x', 'x²', 'x³', 'x⁴', 'x⁵', 'x⁶'], 2, 'with a = 2, the x² term is 60')
    terms('binom-ex7.svg', '(x − 2y)⁶', expand(1, -2, 6), ['x⁶', 'x⁵y', 'x⁴y²', 'x³y³', 'x²y⁴', 'xy⁵', 'y⁶'], 3, 'the middle one of 7 terms', size=(540, 300), neg=True)
    s = Svg(560, 200, '1.02⁵ piece by piece')
    for k, (v, t, w) in enumerate((('1', 'the money itself', 230), ('0.1', '5 × 0.02', 110), ('0.004', '10 × 0.02²', 40), ('0.00008', '10 × 0.02³', 6))):
        s.rect(170, 22 + 42 * k, w, 28, (BLUE, ORANGE, GREEN, RED)[k], opacity=.5), s.text(155, 42 + 42 * k, v, size=16, anchor='end', weight='700'), s.text(182 + w, 42 + 42 * k, t, size=14, anchor='start')
    s.text(280, 193, 'each piece is much smaller than the one before (bars not to scale)', size=12.5, color=GREY)
    s.save('binom-ex8.svg', OUT)
    s = Svg(480, 260, 'Rows add up to powers of 2')
    pascal(s, 230, 35, 6)
    for n in range(6):
        assert sum(C(n, r) for r in range(n + 1)) == 2 ** n
        s.text(400, 35 + 36 * n, f'adds to {2 ** n}', size=14, color=ORANGE, weight='700')
    s.save('binom-rows.svg', OUT)

    # part 2
    def fit(name, title, f, polys, xr, yr, xt, yt, lo, hi, labels, size=(540, 300)):
        s = Svg(*size, title)
        p = Plot(s, (30, 20, size[0] - 65, size[1] - 45), xr, yr, xt, yt)
        a, b = p.P(lo, 0)[0], p.P(hi, 0)[0]
        s.rect(a, 20, b - a, size[1] - 45, GREEN, opacity=.1)
        p.curve(f, max(xr[0], lo + .001) if name in ('binom-valid.svg', 'binom-ex9.svg', 'binom-ex10.svg', 'binom-ex12.svg') else xr[0])
        for c, col in zip(polys, (ORANGE, RED)):
            p.curve(lambda x: at(c, x), color=col, width=2)
        for x, y, t, c in labels:
            p.text(x, y, t, c)
        s.save(name, OUT)
        return p
    fit('binom-valid.svg', '1/(1 + x) and four terms', lambda x: 1 / (1 + x), [series(-1, 1, 4)], (-1.3, 2.2), (-3, 5), (-1, 1, 2), (-2, 2, 4), -1, 1,
        ((1.75, .85, '1/(1 + x)', BLUE), (.85, -2.4, '1 − x + x² − x³', ORANGE), (.5, 4.5, 'works here', GREEN)))
    fit('binom-ex9.svg', '1/(1 + x)²', lambda x: (1 + x) ** -2, [series(-2, 1, 4)], (-1.3, 1.6), (-3, 7), (-1, 1), (2, 4, 6), -1, 1,
        ((1.3, .9, '1/(1 + x)²', BLUE), (.5, -2, 'four terms', ORANGE), (.5, 6, 'works for |x| < 1', GREEN)))
    fit('binom-ex10.svg', '√(1 + x)', lambda x: sqrt(max(0, 1 + x)), [series(F(1, 2), 1, 4)], (-1.4, 2.6), (-.4, 2.6), (-1, 1, 2), (1, 2), -1, 1,
        ((2.1, 1.45, '√(1 + x)', BLUE), (1.75, 2.35, 'four terms', ORANGE), (.5, .25, 'works for |x| < 1', GREEN)))
    fit('binom-ex11.svg', '1/∛(1 − 3x)', lambda x: (1 - 3 * x) ** (-1 / 3) if x < 1 / 3 else 99, [series(F(-1, 3), -3, 4)], (-.62, .62), (-.6, 3), ((-F(1, 3), '−⅓'), (F(1, 3), '⅓')), (1, 2), -1 / 3, 1 / 3,
        ((-.48, 1.1, '1/∛(1 − 3x)', BLUE), (.5, 1.7, 'four terms', ORANGE), (-.17, 2.6, 'works for |x| < ⅓', GREEN)))
    s = Svg(560, 175, 'Three widths')
    X = lambda v: 280 + v * 58  # noqa: E731
    for k, (r, t, c) in enumerate(((1, '(1 + x)ⁿ: |x| < 1', BLUE), (1 / 3, '(1 − 3x)ⁿ: |x| < ⅓', ORANGE), (4, '(4 + x)ⁿ: |x| < 4', GREEN))):
        y = 45 + 38 * k
        s.line(X(-4.5), y, X(4.5), y, GREY, 1), s.line(X(-r), y, X(r), y, c, 8), s.text(X(-4.5), y - 11, t, size=13, color=c, anchor='start', weight='700')
    for v in range(-4, 5):
        s.text(X(v), 158, str(v).replace('-', '−'), size=12)
    s.save('binom-widths.svg', OUT)
    fit('binom-ex12.svg', '√(4 + x)', lambda x: sqrt(max(0, 4 + x)), [[2, F(1, 4), F(-1, 64)]], (-6, 10), (-.6, 4.4), (-4, 4, 8), (1, 2, 3, 4), -4, 4,
        ((7.8, 3.95, '√(4 + x)', BLUE), (8, 2.5, 'three terms', ORANGE), (2, .5, 'works for |x| < 4', GREEN)))
    fit('binom-ex13.svg', '1/(3 − x)²', lambda x: (3 - x) ** -2 if x < 2.95 else 99, [[c / 9 for c in series(-2, F(-1, 3), 4)]], (-4, 4.4), (-.4, 1.4), (-3, 3), (.5, 1), -3, 3,
        ((1.55, 1.1, '1/(3 − x)²', BLUE), (3.75, .65, 'four terms', ORANGE), (-1.2, 1.1, 'works for |x| < 3', GREEN)))
    fit('binom-ex14.svg', '(1 + 2x)/√(1 − x)', lambda x: (1 + 2 * x) / sqrt(1 - x) if x < .999 else 99, [[1, F(5, 2), F(11, 8)]], (-1.4, 1.3), (-2, 7), (-1, 1), (2, 4, 6), -1, 1,
        ((.62, 6.2, 'exact', BLUE), (1.1, 2.2, 'three terms', ORANGE), (-.45, 5, 'works for |x| < 1', GREEN)))
    s = Svg(540, 175, 'Homing in on √1.02')
    X = lambda v: 60 + (v - 1) / .0105 * 400  # noqa: E731
    s.line(40, 90, 510, 90, width=1.5)
    for v, t, y, c in ((1, '1 term: 1', 60, BLUE), (1.01, '2 terms: 1.01', 60, ORANGE), (1.00995, '3 terms: 1.00995', 130, GREEN)):
        s.circle(X(v), 90, 6, c, '#ffffff'), s.text(X(v), y, t, size=14, color=c, weight='700', anchor='middle' if v == 1 else 'end')
    s.text(270, 162, 'the calculator says 1.0099505', size=13.5, color=GREY)
    assert f'{sqrt(1.02):.7f}' == '1.0099505'
    s.save('binom-ex15.svg', OUT)
    s = Svg(480, 210, 'A cube of 1003')
    for x, a, t, v, c in ((70, 100, '10', '1000', BLUE), (290, 104, '10.01', '1003', ORANGE)):
        q = 28
        s.rect(x, 60, a, a, '#ffffff', stroke=c, width=2.2)
        s.path(f'M {x} 60 l {q} -{q} h {a} v {a} l -{q} {q} M {x + a} 60 l {q} -{q}', c, 2.2)
        s.text(x + a / 2, 116, v, size=18, weight='700'), s.text(x + a / 2, 184, f'edge {t}', size=14.5, color=c, weight='700')
    s.save('binom-ex16.svg', OUT)


def draw_trig():
    s = Svg(560, 280, 'Two waves added')
    r = math.radians
    p = Plot(s, (30, 20, 480, 235), (0, 385), (-2.3, 2.3), (90, 180, 270, 360), (-2, -1, 1, 2), xlab='θ°')
    p.curve(lambda t: math.sin(r(3 * t)), 0, 360, color=BLUE, width=1.6), p.curve(lambda t: math.sin(r(t)), 0, 360, color=GREEN, width=1.6)
    p.curve(lambda t: math.sin(r(3 * t)) + math.sin(r(t)), 0, 360, color=ORANGE, width=3)
    for t in (0, 90, 180, 270, 360):
        p.dot(t, 0)
    p.text(235, 1.6, 'sin 3θ + sin θ = 2 sin 2θ cos θ', ORANGE)
    s.save('trig-factor.svg', OUT)
    s = Svg(520, 170, 'Halfway and half the gap')
    X = lambda v: 50 + v / 90 * 420  # noqa: E731
    s.line(40, 85, 490, 85, width=1.5)
    for v, t, c in ((15, 'Q = 15°', BLUE), (45, 'halfway: 45°', GREEN), (75, 'P = 75°', BLUE)):
        s.circle(X(v), 85, 6, c, '#ffffff'), s.text(X(v), 115, t, size=14.5, color=c, weight='700')
    for a, b in ((15, 45), (45, 75)):
        s.line(X(a) + 8, 62, X(b) - 8, 62, ORANGE, 2), s.text((X(a) + X(b)) / 2, 50, 'half the gap: 30°', size=13.5, color=ORANGE, weight='700')
    s.text(260, 150, 'sin 75° + sin 15° = 2 sin 45° cos 30°', size=15, weight='700')
    s.save('trig-factor-half.svg', OUT)
    s = Svg(520, 260, 'cos 5θ + cos θ')
    p = Plot(s, (30, 20, 440, 215), (0, 96), (-2.3, 2.3), (15, 30, 45, 60, 75, 90), (-2, -1, 1, 2), xlab='θ°')
    p.curve(lambda t: math.cos(r(5 * t)) + math.cos(r(t)), 0, 90, color=ORANGE)
    for t in (30, 45, 90):
        near(math.cos(r(5 * t)) + math.cos(r(t)), 0), p.dot(t, 0)
    p.text(22, 1.7, 'cos 5θ + cos θ', ORANGE)
    s.save('trig-factor-cos.svg', OUT)
    s = Svg(460, 330, 'The sum points halfway')
    A, R, ox, oy = 20, 150, 70, 290
    pt = lambda d, k=1: (ox + k * R * math.cos(r(d)), oy - k * R * math.sin(r(d)))  # noqa: E731
    s.line(ox - 20, oy, 440, oy, GREY), s.line(ox, oy + 15, ox, 30, GREY)
    s.path(f'M {ox + R} {oy} A {R} {R} 0 0 0 {ox} {oy - R}', GREY, 1.2, dash='4 4')
    x, y = pt(A)[0] + pt(3 * A)[0] - ox, pt(A)[1] + pt(3 * A)[1] - oy
    near(math.degrees(math.atan2(oy - y, x - ox)), 2 * A)
    for d in (A, 3 * A):
        s.line(*pt(d), x, y, GREY, 1.4, '5 4'), s.line(ox, oy, *pt(d), BLUE, 3), s.circle(*pt(d), 5, BLUE)
    s.line(ox, oy, x, y, ORANGE, 3.4), s.circle(x, y, 5, ORANGE)
    s.text(pt(A)[0] + 30, pt(A)[1] + 14, 'angle A', size=14, color=BLUE, weight='700'), s.text(pt(3 * A)[0] + 2, pt(3 * A)[1] - 24, 'angle 3A', size=14, color=BLUE, weight='700')
    s.text(x + 14, y - 10, 'their sum: angle 2A', size=14, color=ORANGE, weight='700')
    s.save('trig-factor-arrows.svg', OUT)


if __name__ == '__main__':
    check()
    draw_quad()
    draw_binom()
    draw_trig()
    print('algebra 100: every number holds')
