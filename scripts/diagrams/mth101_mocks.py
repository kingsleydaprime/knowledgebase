"""Check every number and mark in the three MTH 101 mock exams, then draw their pictures.

    python3 scripts/diagrams/mth101_mocks.py

Run from the vault root. Papers: unilag-ccmas-systems-engineering/100l/mth-101-mock-exam-1.md to -3.md. Every answer is
worked out here on its own, then looked for in the solution. Output: mathematics/images/mth101-*.svg.
"""
import cmath
import math
import os
import sys
from fractions import Fraction as F

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ssg141_mocks as base  # noqa: E402
from algebra_100 import croots, expand, roots, same_roots, series  # noqa: E402
from calculus_100 import BLUE, GREEN, GREY, INK, ORANGE, OUT, RED, Plot, near, sqrt  # noqa: E402
from geg115_mocks import three, venn3  # noqa: E402
from series_100 import bars, dots, feed, level, limit, partial, rising  # noqa: E402
from ssg141_mocks import has  # noqa: E402
from svgkit import Svg  # noqa: E402

TOPICS = ('04-sets/01-sets', '01-number-systems', '05-induction', 'sequences-and-convergence-', 'series-and-convergence-tests-', 'the-theory-of-quadratic-equations-',
          'the-binomial-theorem-', '01-complex-numbers', '02-de-moivres-theorem', '02-graphs-and-identities', '06-the-factor-formulae')
C, PI = math.comb, math.pi
rad = math.radians
S, K = (lambda d: math.sin(rad(d))), (lambda d: math.cos(rad(d)))
SPORT, FOOD = three(48, 35, 30, 15, 14, 12, 6), three(35, 30, 28, 12, 10, 9, 3)


def paper(n):
    return base.paper(n, 'mth-101', TOPICS, guide='unilag-ccmas')


def nth(z, n):
    """All the nth roots of z."""
    r, t = cmath.polar(z)
    return [cmath.rect(r ** (1 / n), (t + 2 * k * PI) / n) for k in range(n)]


def match(found, want):
    assert len(found) == len(want) and all(min(abs(f - w) for w in want) < 1e-9 for f in found) and all(min(abs(f - w) for f in found) < 1e-9 for w in want)


def zeros(f, lo, hi, step=.5):
    """Angles in degrees, on a half-degree grid, where f is 0; and no sign change is missed between them."""
    n = round((hi - lo) / step)
    g = [lo + step * k for k in range(n + 1)]
    z = [x for x in g if abs(f(x)) < 1e-9]
    for a, b in zip(g, g[1:]):
        assert f(a) * f(b) > -1e-12 or a in z or b in z, (a, b)
    return z


def mock1():
    p = paper(1)
    assert SPORT == (25, 14, 10, 9, 8, 6, 6)
    has(p['1a'], 90 - sum(SPORT), sum(SPORT[:3]), SPORT[0] + SPORT[1] + SPORT[3])
    assert F(27, 99) == F(3, 11)
    near(3 / 11, .2727272727, 1e-9), has(p['1b'], r'\frac{3}{11}', 'irrational')
    assert all((3 * q * q) != p2 * p2 for q in range(1, 400) for p2 in range(1, 800))
    assert all(sum(k * (k + 1) for k in range(1, n + 1)) == F(n * (n + 1) * (n + 2), 3) for n in range(1, 50))
    has(p['2a'], r'\frac{(k + 1)(k + 2)(k + 3)}{3}', 'every')
    a = lambda n: F(4 * n + 1, n + 3)  # noqa: E731
    limit(lambda n: float(a(n)), 4)
    assert all(a(n + 1) - a(n) == F(11, (n + 4) * (n + 3)) and abs(a(n) - 4) == F(11, n + 3) for n in range(1, 99))
    assert next(n for n in range(1, 999) if abs(a(n) - 4) < F(1, 10)) == 108
    has(p['2b'], 4, r'\frac{11}{(n + 4)(n + 3)}', 'increasing', 'n = 108')
    near(10 + 2 * partial(lambda k: 10 * .6 ** k, 200), 40), has(p['3a'], '40 m')
    limit(lambda n: ((n + 1) / n) ** 2 / 3, 1 / 3), has(p['3a'], r'\frac13', 'converges')
    x, y = roots(2, -6, 3)
    near(x + y, 3), near(x * y, 1.5), near(x * x + y * y, 6), same_roots((1, -4, 1), (x / y, y / x))
    has(p['3b'], 6, 'x^2 - 4x + 1 = 0')
    assert expand(2, -1, 5) == [32, -80, 80, -40, 10, -1] and round(32 - .8 + .008, 3) == 31.208 and f'{1.99 ** 5:.5f}' == '31.20796'
    has(p['4a'], '32 - 80x + 80x^2 - 40x^3 + 10x^4 - x^5', '31.208')
    t = {18 - 3 * r: C(9, r) * 3 ** (9 - r) * (-1) ** r for r in range(10)}
    assert C(9, 6) == 84 and C(9, 5) == 126 and t[0] == 2268 and t[3] == -10206
    has(p['4b'], '2268', '-10{,}206')
    z, w = 2 + 3j, 1 - 1j
    assert z * w == 5 + 1j and z / w == (-1 + 5j) / 2 and z + w == 3 + 2j
    near(abs(z), sqrt(13)), has(p['5a'], '5 + i', r'\frac{-1 + 5i}{2}', r'\sqrt{13}', '3 + 2i')
    near(abs((sqrt(3) + 1j) ** 6 + 64), 0), match(nth(-8, 3), [1 + sqrt(3) * 1j, -2, 1 - sqrt(3) * 1j])
    has(p['5b'], '-64', r'1 + i\sqrt3', '-2', r'1 - i\sqrt3')
    near(rad(150), 5 * PI / 6), near(12 * rad(150), 10 * PI), near(72 * rad(150), 60 * PI)
    assert f'{10 * PI:.1f}' == '31.4' and f'{60 * PI:.1f}' == '188.5'
    near(S(210), -.5), near(K(300), .5), near(math.tan(rad(225)), 1)
    has(p['6a'], r'\dfrac{5\pi}{6}', '31.4 cm', '188.5 cm', r'-\frac12', r'\frac12', 1)
    A, B = math.asin(3 / 5), math.acos(5 / 13)
    near(math.sin(A + B), 63 / 65)
    assert zeros(lambda t: S(5 * t) - S(3 * t), 0, 90) == [0, 22.5, 67.5]
    has(p['6b'], r'\frac{63}{65}', '0°, 22.5°, 67.5°')


def mock2():
    p = paper(2)
    U = set(range(1, 16))
    A, B = {n for n in U if n > 1 and all(n % d for d in range(2, n))}, {n for n in U if n % 2}
    assert U - (A & B) == (U - A) | (U - B)
    has(p['1a'], *(r'\{' + ', '.join(map(str, sorted(s))) + r'\}' for s in (A, B, A & B, A - B, U - (A & B), U - A, U - B)))
    D = lambda k: (k - 2) ** 2 - 4 * (k + 1)  # noqa: E731
    assert all(D(k) == k * (k - 8) for k in range(-20, 20)) and [k for k in range(-20, 20) if D(k) < 0] == list(range(1, 8))
    assert (D(-1), D(1), D(9)) == (9, -7, 9) and roots(1, 6, 9) == [-3, -3]
    has(p['1b'], 'k(k - 8)', 'k = 0', 'k = 8', '0 < k < 8', 'x = -3')
    assert all((6 ** n + 4) % 5 == 0 for n in range(1, 99))
    has(p['2a'], '5(6m - 4)', 'every')
    limit(lambda n: (3 * n * n + 5) / (n * n + 2 * n), 3), limit(lambda n: sqrt(n * n + 12 * n) - n, 6)
    has(p['2b'], 3, 6, 'diverges')
    match(croots(1, -4, 13), [2 + 3j, 2 - 3j]), near(abs(2 + 3j), sqrt(13))
    has(p['3a'], r'2 \pm 3i', r'\sqrt{13}', 'conjugates')
    for t in range(0, 360, 11):
        near(S(3 * t), 3 * S(t) - 4 * S(t) ** 3)
    match(nth(1, 5), [cmath.exp(2j * k * PI / 5) for k in range(5)])
    has(p['3b'], '3s - 4s^3', r'\frac{2k\pi}{5}')
    assert series(F(1, 2), 1, 4) == [1, F(1, 2), F(-1, 8), F(1, 16)] and series(F(1, 2), 4, 4) == [1, 2, -2, 4]
    assert round(1 + .02 - .0002 + .000004, 6) == 1.019804 == round(sqrt(1.04), 6)
    has(p['4a'], '1 + 2x - 2x^2 + 4x^3', r'|x| < \dfrac14', '1.019804')
    assert [(a, n) for a in range(-60, 61) for n in range(1, 60) if expand(1, a, n)[1:2] == [12] and expand(1, a, n)[2:3] == [60]] == [(2, 6)]
    has(p['4b'], '= a', 'n = 6')
    limit(lambda n: n * n * (n + 4) / (n ** 3 + 2), 1), has(p['5a'], 1, 'converges', 'conditional')
    assert F(13, 99) == F(13, 99) and str(13 / 99)[:8] == '0.131313'
    has(p['5b'], r'\frac{13}{99}', 'irrational', 'Integers')
    d = lambda t: 5 + 2 * S(30 * t)  # noqa: E731
    near(d(3), 7), near(d(9), 3), near(d(1), 6), near(d(5), 6), near(d(2.5 + 12), d(2.5))
    assert zeros(lambda t: d(t) - 6, 0, 12) == [1, 5]
    has(p['6a'], '7 m', '3 m', '12 hours', 't = 1', 't = 5', '240°, 300°')
    assert zeros(lambda t: S(t) + sqrt(3) / 2, 0, 359.5) == [240, 300]
    for t in range(1, 40, 3):
        near((K(t) - K(3 * t)) / (S(3 * t) - S(t)), S(2 * t) / K(2 * t)), near(K(t) - K(3 * t), 2 * S(2 * t) * S(t))
    near(K(15), (sqrt(6) + sqrt(2)) / 4), has(p['6b'], r'\tan 2A', r'\frac{\sqrt6 + \sqrt2}{4}')


def mock3():
    p = paper(3)
    x = 65 - (35 + 30 + 28 - 12 - 10 - 9)
    assert x == 3 and FOOD == (16, 12, 12, 9, 7, 6, 3) and sum(FOOD) == 65
    has(p['1a'], '3 = x'.replace(' = ', r'} &\;\mathbf{= '), FOOD[0], sum(FOOD[3:6]))
    assert all(sum(k * 2 ** (k - 1) for k in range(1, n + 1)) == (n - 1) * 2 ** n + 1 for n in range(1, 50))
    has(p['1b'], r'k\,2^{k+1} + 1', 'every')
    a = feed(lambda x: sqrt(2 * x + 8), 1, 40)
    assert [f'{v:.2f}' for v in a[1:4]] == ['3.16', '3.78', '3.95'] and rising(a[:15]) and max(a[:15]) < 4
    near(a[-1], 4), has(p['2a'], '3.16', '3.78', 'below 4', 'increasing', 'L = 4')
    assert F(375, 900) == F(5, 12)
    near(5 / 12, .4166666667, 1e-9), has(p['2b'], r'\frac{5}{12}', 'true', 'false')
    r = roots(1, -50, -75000)
    assert r == [-250, 300] and 6000 / 300 == 20 and 6000 / 250 == 24
    has(p['3a'], '₦300', 20)
    z = (1 + 3j) / (1 - 2j)
    near(abs(z - (-1 + 1j)), 0), near(cmath.phase(z), 3 * PI / 4), near(abs(z), sqrt(2))
    has(p['3b'], '-1 + i', r'\sqrt2', r'\dfrac{3\pi}{4}')
    match(nth(-4, 4), [1 + 1j, -1 + 1j, -1 - 1j, 1 - 1j]), has(p['4a'], '1 + i', '-1 + i', '-1 - i', '1 - i')
    assert C(5, 2) * 8 == 80 and C(5, 3) * 4 == 40 and sum(C(5, r) * 2 ** (5 - r) for r in range(6)) == 243
    has(p['4b'], '80x^3y^2', '40x^2y^3', 243)
    assert [2 * c for c in series(F(1, 3), F(-1, 8), 3)] == [2, F(-1, 12), F(-1, 288)]
    v = 2 - .1 / 12 - .01 / 288
    assert f'{v:.5f}' == '1.99163' == f'{7.9 ** (1 / 3):.5f}' and f'{.1 / 12:.7f}' == '0.0083333' and f'{.01 / 288:.7f}' == '0.0000347'
    has(p['5a'], r'2 - \frac{x}{12} - \frac{x^2}{288}', '|x| < 8', '1.99163')
    d = feed(lambda x: .3 * x + 200, 200, 40)
    assert [round(v, 1) for v in d[:4]] == [200, 260, 278, 283.4] and f'{d[-1]:.1f}' == '285.7'
    limit(lambda n: (2 * n + 1) / (5 * n - 2), .4), has(p['5b'], '278 mg', '285.7 mg', r'\frac25', 'diverges')
    near(rad(240), 4 * PI / 3)
    assert f'{35 * rad(240):.1f}' == '146.6' and zeros(lambda t: 2 * K(t) ** 2 - K(t) - 1, 0, 359.5) == [0, 120, 240]
    has(p['6a'], r'\dfrac{4\pi}{3}', '146.6 cm', '0°, 120°, 240°')
    near(K(105) + K(15), sqrt(2) / 2)
    A = math.acos(.8)
    near(math.sin(2 * A), 24 / 25), near(math.cos(2 * A), 7 / 25), has(p['6b'], r'\frac{\sqrt2}{2}', r'\frac{24}{25}', r'\frac{7}{25}')


# ------------------------------------------------------------------ pictures
def argand(name, title, R, pts, extra=None, circle=None, size=360):
    """pts: (z, label, colour, dx, dy, anchor)."""
    s = Svg(size, size, title)
    k, o = (size / 2 - 30) / R, size / 2
    P = lambda z: (o + k * z.real, o - k * z.imag)  # noqa: E731
    s.line(15, o, size - 15, o), s.line(o, 15, o, size - 15), s.text(size - 18, o + 18, 'Re', size=13), s.text(o + 17, 24, 'Im', size=13)
    for v in range(-int(R), int(R) + 1):
        if v:
            s.line(o + k * v, o - 3, o + k * v, o + 3), s.line(o - 3, o - k * v, o + 3, o - k * v)
            s.text(o + k * v, o + 17, str(v).replace('-', '−'), size=11, color=GREY)
            s.text(o - 8, o - k * v + 4, f'{v}i'.replace('-', '−').replace('1i', 'i'), size=11, color=GREY, anchor='end')
    if circle:
        s.add(f'<circle cx="{o}" cy="{o}" r="{k * circle:.1f}" fill="none" stroke="{GREY}" stroke-width="1.3" stroke-dasharray="5 4"/>')
    if extra:
        extra(s, P, k)
    for z, lab, c, dx, dy, an in pts:
        s.line(*P(0j), *P(z), c, 2.4), s.circle(*P(z), 5.5, c, '#ffffff')
        s.text(P(z)[0] + dx, P(z)[1] + dy, lab, size=14, color=c, anchor=an, weight='700')
    s.save(name, OUT)


def arc(s, x, y, r, a, b, color, width=2, fill='none'):
    """Anticlockwise from a to b degrees."""
    s.path(f'M {x + r * K(a):.1f} {y - r * S(a):.1f} A {r} {r} 0 {int(b - a > 180)} 0 {x + r * K(b):.1f} {y - r * S(b):.1f}', color, width, fill)


def draw():
    venn3('mth101-m1-venn.svg', 'What 90 students play', ('Football', 'Basketball', 'Athletics'), SPORT, 12)
    venn3('mth101-m3-venn.svg', 'What 70 people bought', ('Akara', 'Moi moi', 'Puff-puff'), FOOD, 5)

    s = Svg(540, 270, 'A bouncing ball')
    p = Plot(s, (40, 20, 470, 215), (0, 9), (0, 11), (), (2, 4, 6, 8, 10), xlab='')
    p.curve(lambda x: 10 * (1 - x * x), 0, 1)
    x, h = 1., 6.
    for k in range(6):
        w = sqrt(h / 10)
        p.curve(lambda t: h - 10 * (t - x - w) ** 2, x, x + 2 * w)
        if k < 3:
            p.dot(x + w, h, f'{h:.4g} m', dx=0, dy=-10, anchor='middle')
        x, h = x + 2 * w, h * .6
    p.dot(0, 10, 'dropped from 10 m', dx=10, dy=4)
    s.save('mth101-m1-bounce.svg', OUT)

    def side(s, P, k):
        for a, b in ((2 + 3j, 3 + 2j), (1 - 1j, 3 + 2j)):
            s.line(*P(a), *P(b), GREY, 1.5, '5 4')
    argand('mth101-m1-argand.svg', 'z, w and z + w', 4, ((2 + 3j, 'z = 2 + 3i', BLUE, 6, -10, 'middle'), (1 - 1j, 'w = 1 − i', GREEN, 8, 18, 'start'), (3 + 2j, 'z + w = 3 + 2i', ORANGE, 12, -11, 'middle')), side)
    argand('mth101-m1-roots.svg', 'The cube roots of −8', 3, ((1 + sqrt(3) * 1j, '1 + i√3', BLUE, 8, -8, 'start'), (-2 + 0j, '−2', BLUE, -10, -9, 'end'), (1 - sqrt(3) * 1j, '1 − i√3', BLUE, 8, 18, 'start')), circle=2)
    argand('mth101-m2-argand.svg', 'Two conjugate roots', 4, ((2 + 3j, '2 + 3i', BLUE, 9, 0, 'start'), (2 - 3j, '2 − 3i', ORANGE, 9, 8, 'start')), lambda s, P, k: s.line(*P(2 + 3j), *P(2 - 3j), GREY, 1.4, '5 4'))
    argand('mth101-m2-roots.svg', 'The fifth roots of 1', 1.5, [(z, ('1' if not k else f'k = {k}'), BLUE if k else ORANGE, 24 * z.real / abs(z), -20 * z.imag / abs(z) + (5 if k else -8), 'middle') for k, z in enumerate(cmath.exp(2j * PI * k / 5) for k in range(5))], circle=1)
    argand('mth101-m3-argand.svg', 'z = −1 + i', 2, ((-1 + 1j, 'z = −1 + i', BLUE, 0, -13, 'middle'),), lambda s, P, k: (arc(s, *P(0j), 40, 0, 135, ORANGE), s.text(P(0j)[0] + 40, P(0j)[1] - 42, '3π/4', size=14, color=ORANGE, weight='700'), s.text(P(-.5 + .5j)[0] - 14, P(-.5 + .5j)[1] + 14, '√2', size=14, color=BLUE, weight='700')))

    def square(s, P, k):
        c = [1 + 1j, -1 + 1j, -1 - 1j, 1 - 1j]
        for a, b in zip(c, c[1:] + c[:1]):
            s.line(*P(a), *P(b), ORANGE, 1.6)
    argand('mth101-m3-roots.svg', 'The fourth roots of −4', 2.2, ((1 + 1j, '1 + i', BLUE, 9, -8, 'start'), (-1 + 1j, '−1 + i', BLUE, -9, -8, 'end'), (-1 - 1j, '−1 − i', BLUE, -9, 18, 'end'), (1 - 1j, '1 − i', BLUE, 9, 18, 'start')), square, sqrt(2))

    s = Svg(440, 230, 'A sector of 150°')
    x, y, r = 240, 185, 140
    s.path(f'M {x} {y} L {x + r} {y} A {r} {r} 0 0 0 {x + r * K(150):.1f} {y - r * S(150):.1f} Z', BLUE, 2.4, '#dbeafe')
    arc(s, x, y, 28, 0, 150, ORANGE), s.text(x + 14, y - 38, '150° = 5π/6', size=14, color=ORANGE, weight='700')
    s.text(x + 70, y + 20, '12 cm', size=14, weight='700'), s.text(x + 5, y - 85, 'area 60π cm²', size=15, weight='700'), s.text(x + 128, y - 118, 'arc 10π cm', size=14, color=BLUE, weight='700')
    s.save('mth101-m1-sector.svg', OUT)

    s = Svg(500, 260, 'k(k − 8)')
    f = lambda k: k * (k - 8)  # noqa: E731
    p = Plot(s, (30, 20, 435, 215), (-2, 10), (-19, 21), range(-2, 11), (-15, -10, -5, 5, 10, 15), xlab='k')
    p.curve(f, -2, 0, GREEN), p.curve(f, 0, 8, RED), p.curve(f, 8, 10, GREEN), p.dot(0, 0), p.dot(8, 0), p.text(4, -7, 'D < 0: no real roots', RED)
    s.save('mth101-m2-range.svg', OUT)

    s = Svg(560, 260, 'The tide')
    p = Plot(s, (40, 20, 480, 210), (0, 24.5), (0, 8), range(0, 25, 3), (1, 2, 3, 4, 5, 6, 7), xlab='t')
    level(p, 6, '6 m', GREEN), p.curve(lambda t: 5 + 2 * S(30 * t), 0, 24), p.dot(1, 6, 't = 1', dx=-2, dy=-10, anchor='middle'), p.dot(5, 6, 't = 5', dx=8, dy=-9)
    s.save('mth101-m2-tide.svg', OUT)

    s = Svg(500, 270, 'Climbing to 4')
    p = Plot(s, (45, 20, 415, 215), (0, 8.5), (0, 4.9), range(1, 9), (1, 2, 3, 4), xlab='n')
    v = feed(lambda x: sqrt(2 * x + 8), 1, 8)
    level(p, 4, 'limit 4'), dots(p, lambda n: v[n - 1], range(1, 9), r=5)
    s.save('mth101-m3-seq.svg', OUT)

    s = Svg(520, 270, 'One tablet a day')
    p = Plot(s, (50, 20, 425, 215), (.4, 8.6), (0, 330), range(1, 9), (100, 200), xlab='day')
    d = feed(lambda x: .3 * x + 200, 200, 8)
    bars(p, lambda n: d[n - 1], range(1, 9)), level(p, 200 / .7, '285.7 mg')
    s.save('mth101-m3-dose.svg', OUT)

    s = Svg(540, 220, 'A rolling wheel')
    x, y, r = 110, 110, 70
    s.line(20, y + r, 520, y + r, INK, 2.5), s.circle(x, y, r, '#dbeafe', GREY)
    arc(s, x, y, r, 30, 270, ORANGE, 5), s.line(x, y, x, y + r, BLUE, 2.2), s.line(x, y, x + r * K(30), y - r * S(30), BLUE, 2.2)
    arc(s, x, y, 18, 30, 270, ORANGE), s.text(x - 36, y - 18, '240°', size=14, color=ORANGE, weight='700'), s.text(x + 28, y + 42, '35 cm', size=13.5, color=BLUE, weight='700')
    e = x + r * rad(240)
    s.line(x, y + r, e, y + r, ORANGE, 5), s.circle(e, y, r, 'none', GREY), s.text((x + e) / 2 + 10, y + r + 26, 'rolls 146.6 cm', size=14.5, color=ORANGE, weight='700')
    s.save('mth101-m3-wheel.svg', OUT)


if __name__ == '__main__':
    mock1()
    mock2()
    mock3()
    draw()
    print(f'MTH 101 mocks: marks add up, {base.FOUND} answers found, every topic in every paper')
