"""Check the numbers in the differential equations lessons, then draw their pictures. No numpy.

    python3 scripts/diagrams/ode_lessons.py

Lessons: mathematics/06-calculus/05-ode/01 to 04 (what ODEs are; separable and homogeneous; linear and exact; Picard and
applications). Each solution is put back into its equation numerically. Output: mathematics/images/ode-*.svg.
Run from the vault root.
"""
import glob
import re
from fractions import Fraction as Fr
from math import atan2, cos, e, exp, hypot, log, pi, sin, sqrt

from calculus_100 import Plot, area, d1, d2
from calculus_117 import arrow
from mechanics_kit import BLUE, GREEN, GREY, INK, ORANGE, RED, SAND, SKY, WOOD, Pic

OUT = 'mathematics/images'
LESSONS = sorted(glob.glob('mathematics/06-calculus/05-ode/0[1-4]-*.md'))
MINT, ROSE = '#dcfce7', '#fee2e2'


# ------------------------------------------------------------------ checks
def near(a, b, tol=1e-6):
    assert abs(a - b) <= tol * max(1, abs(b)), (a, b)


def solves(y, f, start, xs):
    """y' = f(x, y) at each x in xs, and y passes through start."""
    near(y(start[0]), start[1])
    for x in xs:
        near(d1(y, x), f(x, y(x)), 1e-5)


def rk4(f, x, y, end, n=10000):
    h = (end - x) / n
    for _ in range(n):
        a = f(x, y); b = f(x + h / 2, y + h * a / 2); c = f(x + h / 2, y + h * b / 2); d = f(x + h, y + h * c)  # noqa: E702
        x, y = x + h, y + h * (a + 2 * b + 2 * c + d) / 6
    return y


# polynomials as lists of coefficients, lowest power first
def integ(p):
    return [Fr(0)] + [Fr(c) / (i + 1) for i, c in enumerate(p)]


def add(p, q):
    n = max(len(p), len(q))
    return [(p[i] if i < len(p) else 0) + (q[i] if i < len(q) else 0) for i in range(n)]


def mul(p, q):
    r = [Fr(0)] * (len(p) + len(q) - 1)
    for i, a in enumerate(p):
        for j, b in enumerate(q):
            r[i + j] += a * b
    return r


def picard(rhs, y0, steps):
    """The guesses y1, y2, ... for y' = rhs(y), y(0) = y0, with rhs working on coefficient lists."""
    out, y = [], [Fr(y0)]
    for _ in range(steps):
        y = add([Fr(y0)], integ(rhs(y)))
        while len(y) > 1 and y[-1] == 0:
            y.pop()
        out.append(y)
    return out


val = lambda p, x: float(sum(c * Fr(x) ** i for i, c in enumerate(p)))  # noqa: E731
XS = (.2, .5, .8)
YS = (1.2, 1.7, 2.3)
s21 = lambda x: sqrt(x * x + 9)  # noqa: E731
s22 = lambda x: 3 * exp(x * x)  # noqa: E731
s23 = lambda x: 1 / (1 - x)  # noqa: E731
s24 = lambda x: x * log(x) + 2 * x  # noqa: E731
s25 = lambda x: x * sqrt(2 * log(x) + 4)  # noqa: E731
s26 = lambda x: x / (1 - log(x))  # noqa: E731
s31 = lambda x: 3 - 3 * exp(-2 * x)  # noqa: E731
s32 = lambda x: x * x + 3 / x  # noqa: E731
s33 = lambda x: x ** 3 + 2 * x * x  # noqa: E731
s34 = lambda x: .5 * exp(x) + .5 * exp(-x)  # noqa: E731
F35 = lambda x, y: x * x + x * y + y * y  # noqa: E731
F36 = lambda x, y: x * x * y + 3 * x + 2 * y * y  # noqa: E731
tea = lambda t: 30 + 60 * .5 ** (t / 10)  # noqa: E731
salt = lambda t: 300 - 300 * exp(-.1 * t)  # noqa: E731
volt = lambda t: 12 - 12 * exp(-.5 * t)  # noqa: E731
town = lambda t: 5000 * exp(.03 * t)  # noqa: E731
P1 = picard(lambda y: y, 1, 3)
P2 = picard(lambda y: add([0, 1], y), 1, 2)
P3 = picard(lambda y: add([0, 1], mul(y, y)), 0, 2)


def check():
    T = [open(p, encoding='utf-8').read() for p in LESSONS]
    says = lambda k, *xs: [T[k - 1].index(x) for x in xs]  # noqa: E731
    # 01
    y = lambda x: 5 * exp(-2 * x)  # noqa: E731
    solves(y, lambda x, y: -2 * y, (0, 5), XS)
    assert any(abs(x * d1(lambda x: x * x, x) - 3 * x * x) > .01 for x in XS)       # x squared fails
    solves(lambda x: x ** 3, lambda x, y: 3 * y / x, (1, 1), XS)
    solves(lambda x: 3 * x * x + 2, lambda x, y: 6 * x, (1, 5), XS)
    solves(lambda x: 2 * x * x, lambda x, y: 2 * y / x, (1, 2), XS)
    # 02
    solves(s21, lambda x, y: x / y, (0, 3), XS), near(s21(4), 5)
    solves(s22, lambda x, y: 2 * x * y, (0, 3), XS), near(s22(1), 8.15, 1e-3)
    solves(s23, lambda x, y: y * y, (0, 1), XS), near(s23(.5), 2), near(s23(.9), 10)
    solves(lambda x: 1 / (.5 - x), lambda x, y: y * y, (0, 2), (.1, .3))
    solves(s24, lambda x, y: (x + y) / x, (1, 2), YS), near(s24(2), 5.386, 1e-4)
    solves(s25, lambda x, y: (x * x + y * y) / (x * y), (1, 2), YS), near(s25(2), 4.642, 1e-4)
    solves(s26, lambda x, y: y / x + (y / x) ** 2, (1, 1), YS), near(s26(2), 6.518, 1e-4)
    near(area(lambda v: 1 / v, 1, 3), 1.099, 1e-3)
    assert abs(d1(lambda x: exp(x * x) + 3, .5) - 2 * .5 * (exp(.25) + 3)) > 1       # C added too late fails
    says(2, r'\sqrt{x^2 + 9}', '5.386', '6.518')
    # 03
    solves(s31, lambda x, y: 6 - 2 * y, (0, 0), XS), near(s31(1), 2.594, 1e-4)
    solves(s32, lambda x, y: 3 * x - y / x, (1, 4), YS), near(s32(2), 5.5)
    solves(s33, lambda x, y: (x ** 3 + 2 * y) / x, (1, 3), YS), near(s33(2), 16)
    solves(s34, lambda x, y: exp(x) - y, (0, 1), XS), near(s34(1), 1.543, 1e-3), near(.5 * e, 1.359, 1e-3), near(.5 / e, .184, 1e-3)
    for F, M, N in ((F35, lambda x, y: 2 * x + y, lambda x, y: x + 2 * y), (F36, lambda x, y: 2 * x * y + 3, lambda x, y: x * x + 4 * y),
                    (lambda x, y: x * x * y, lambda x, y: 2 * x * y, lambda x, y: x * x)):
        for x in XS:
            for v in YS:
                near(d1(lambda q: F(q, v), x), M(x, v), 1e-5), near(d1(lambda q: F(x, q), v), N(x, v), 1e-5)
    near(F35(1, 1), 3), near(F36(1, 1), 6), near(F36(0, sqrt(3)), 6), near(sqrt(3), 1.732, 1e-3)
    solves(lambda x: 3 / x ** 2, lambda x, y: -2 * y / x, (1, 3), YS)
    says(3, 'ode-hill', r'\mathbf{x^2 + xy + y^2 = 3}', r'\mathbf{x^2y + 3x + 2y^2 = 6}')
    # 04
    assert P1 == [[1, 1], [1, 1, Fr(1, 2)], [1, 1, Fr(1, 2), Fr(1, 6)]]
    assert P2 == [[1, 1, Fr(1, 2)], [1, 1, 1, Fr(1, 6)]] and P3 == [[0, 0, Fr(1, 2)], [0, 0, Fr(1, 2), 0, 0, Fr(1, 20)]]
    near(val(P1[2], 1), 2.667, 1e-3), near(val(P2[1], .5), 1.771, 1e-3), near(2 * exp(.5) - 1.5, 1.797, 1e-3)
    solves(lambda x: 2 * exp(x) - x - 1, lambda x, y: x + y, (0, 1), XS)
    assert round(2 * exp(.5) - 1.5 - val(P2[1], .5), 3) == .027 or round(1.797 - 1.771, 3) == .026
    near(val(P3[1], 1), .55), near(rk4(lambda x, y: x + y * y, 0, 0, 1), .557, 5e-4)
    k = log(2) / 10
    near(k, .0693, 1e-3), near(tea(10), 60), near(tea(20), 45), near(tea(30), 37.5), near(k * 30, 2.079, 1e-3)
    solves(tea, lambda t, y: -k * (y - 30), (0, 90), (3, 12, 25))
    solves(salt, lambda t, y: 30 - .1 * y, (0, 0), (3, 12, 25)), near(salt(10), 189.6, 1e-3)
    solves(volt, lambda t, y: (12 - y) / 2, (0, 0), (1, 3)), near(volt(4), 10.38, 1e-3), near(volt(2), 7.59, 1e-3)
    near(log(2) / .03, 23.1, 1e-3), near(town(2 * log(2) / .03), 20000)
    for n, v in ((1, 63.2), (2, 86.5), (3, 95.0), (5, 99.3)):
        assert round(100 * (1 - exp(-n)), 1) == v
    # the typed answers, in the order they stand in the lessons
    mine = [[3, 3, 2 * 9 + 1, -4],
            [5, 2 * exp(2), .25, 3 * (log(3) + 4), 3],
            [5 - 5 * exp(-2), (2 * 8 + 6) / 2, 5, 2],
            [1 + 2 + 2, 40, 250, 9 - 9 / e, log(2) / .05]]
    solves(lambda x: 2 * exp(2 * x * x), lambda x, y: 4 * x * y, (0, 2), XS)
    solves(lambda x: 2 * x * x + 6 / x, lambda x, y: 6 * x - y / x, (1, 8), YS)
    assert [val(p, 1) for p in picard(lambda y: [2 * c for c in y], 1, 2)] == [3, 5]
    n = 0
    for t, m in zip(T, mine):
        ans = [float(v) for v in re.findall(r'q: exact id="\w+" answer="([-\d.]+)"', t)]
        assert len(ans) == len(m), (ans, m)
        for a, b in zip(ans, m):
            near(a, b)
            n += 1
    used = set(re.findall(r'images/(ode-[\w-]+\.svg)', ''.join(T)))
    made = {f'ode-{x.rstrip(chr(95))}.svg' for x in SIZE}
    assert used == made, used ^ made
    print(f'{n} typed answers checked; {len(used)} pictures')


# ------------------------------------------------------------------ drawing helpers
SIZE = {}


def pic(title, w=600, h=300):
    """Each function below draws the picture ode-<its name>.svg."""
    def wrap(f):
        SIZE[f.__name__] = (f, title, w, h)
        return f
    return wrap


def plot(s, xr, yr, xt=(), yt=(), box=(60, 30, 480, 215), xl='x', name=None):
    return Plot(s, box, xr, yr, xt, yt, xl, name)


def boxes(s, items, per=3, top=20, w=170, h=62, gap=20, fills=(SKY,)):
    """Boxes read left to right, row by row, joined by arrows. An item is a text or a list of lines."""
    x0 = (s.w - per * w - (per - 1) * gap) / 2
    for i, it in enumerate(items):
        x, y = x0 + (i % per) * (w + gap), top + (i // per) * (h + 34)
        s.rect(x, y, w, h, fills[i % len(fills)], INK, 1.8)
        ls = it if isinstance(it, (list, tuple)) else [it]
        for j, t in enumerate(ls):
            s.t(x + w / 2, y + h / 2 + 5 + 19 * (j - (len(ls) - 1) / 2), t, size=14)
        if i + 1 < len(items):
            if (i + 1) % per:
                arrow(s, x + w + 2, y + h / 2, x + w + gap - 2, y + h / 2, INK, 2)
            else:
                m = y + h + 17
                s.line(x + w / 2, y + h, x + w / 2, m, INK, 2), s.line(x + w / 2, m, x0 + w / 2, m, INK, 2)
                arrow(s, x0 + w / 2, m, x0 + w / 2, y + h + 33, INK, 2)


def tank(s, x, y, w, h, level):
    s.rect(x, y + h * (1 - level), w, h * level, '#93c5fd', 'none')
    for a in ((x, y, x, y + h), (x, y + h, x + w, y + h), (x + w, y + h, x + w, y)):
        s.line(*a, INK, 3)


def ladder(s, rows, top=14, h=40):
    """Questions on the left, what to do on the right."""
    for i, (q, a) in enumerate(rows):
        y = top + i * (h + 12)
        s.rect(20, y, 300, h, SKY, INK, 1.8), s.t(170, y + h / 2 + 5, q)
        if a:
            arrow(s, 322, y + h / 2, 358, y + h / 2, GREEN, 2.4), s.rect(360, y, 220, h, MINT, INK, 1.8), s.t(470, y + h / 2 + 5, a)
        if i + 1 < len(rows):
            arrow(s, 170, y + h, 170, y + h + 11, INK, 2)


# ------------------------------------------------------------------ 01
@pic('A tank that fills at 20 litres a minute')
def tank_(s):
    tank(s, 50, 70, 130, 170, .35)
    s.line(20, 45, 115, 45, INK, 6), s.line(115, 45, 115, 58, INK, 6), arrow(s, 115, 62, 115, 170, BLUE, 4)
    s.t(115, 28, '20 litres a minute', BLUE), s.t(115, 222, '50 litres')
    p = plot(s, (0, 6), (0, 190), range(7), (0, 50, 100, 150), (270, 40, 270, 205), 't')
    p.curve(lambda t: 50 + 20 * t), p.dot(0, 50, '50 at the start', dx=12, dy=18), p.text(4.1, 160, 'y = 50 + 20t', BLUE, 14)


@pic('One car: its place, its speed and its acceleration', 600, 400)
def notation(s):
    for i, (f, lab, c, top) in enumerate(((lambda t: 3 * t * t - t ** 3 / 3 * 1.0, 'y, its place', BLUE, 40), (lambda t: 6 * t - t * t, "y', its speed", GREEN, 10), (lambda t: 6 - 2 * t, "y'', its acceleration", ORANGE, 8))):
        p = plot(s, (0, 6), (-8 if i == 2 else 0, top), range(7) if i == 2 else (), (), (60, 28 + 122 * i, 330, 92), 't')
        p.curve(f, color=c), s.t(430, 78 + 122 * i, lab, c, 15, 'start')
        if i:
            s.text(430, 98 + 122 * i, 'the slope of the one above', size=12, anchor='start', color=GREY)


@pic('How to check a solution', 600, 100)
def check_(s):
    boxes(s, [['take', 'the function'], 'differentiate it', ['put it in', 'both sides'], ['the same for', 'every x?']], 4, 18, 128, 60, 18, (SKY, SKY, SKY, MINT))


@pic('y = 5 e^(-2x)')
def ex1(s):
    p = plot(s, (0, 2), (0, 6), (0, .5, 1, 1.5, 2), (0, 2.5, 5))
    f = lambda x: 5 * exp(-2 * x)  # noqa: E731
    p.curve(f)
    a = log(2) / 2
    p.seg(0, 5, .35, 1.5, ORANGE, None, 2.4), p.dot(0, 5, 'height 5, slope −10', dx=14, dy=2)
    p.seg(a - .25, 3.75, a + .35, .75, GREEN, None, 2.4), p.dot(a, 2.5, 'height 2.5, slope −5', GREEN, dx=14, dy=-4)


@pic('2x squared and 3x squared are not the same')
def ex2(s):
    p = plot(s, (0, 2), (0, 12), (0, 1, 2), (0, 3, 6, 9, 12))
    p.curve(lambda x: 2 * x * x), p.curve(lambda x: 3 * x * x, color=ORANGE)
    p.text(1.72, 4.2, 'left: 2x²', BLUE, 15), p.text(1.3, 7.8, 'right: 3x²', ORANGE, 15), p.dot(0, 0)


@pic('One equation, a family of solutions')
def family(s):
    p = plot(s, (0, 6), (0, 290), range(7), (0, 50, 100, 150), xl='t')
    for c in (0, 50, 100, 150):
        p.curve(lambda t: c + 20 * t, color=BLUE if c == 50 else '#93c5fd', width=4 if c == 50 else 2)
        p.text(5.3, 20 * 5.3 + c + 14, f'C = {c}', BLUE if c == 50 else GREY, 13)
    p.dot(0, 50, 'our tank', dx=12, dy=18)


@pic('The family y = 3x squared + C')
def ex3(s):
    p = plot(s, (-1.6, 1.6), (-4, 10), (-1, 1), (2, 5, 8))
    for c in (-3, 0, 2, 5):
        p.curve(lambda x: 3 * x * x + c, color=BLUE if c == 2 else '#93c5fd', width=4 if c == 2 else 2)
    p.dot(1, 5, '(1, 5)', dx=-12, dy=0, anchor='end'), p.dot(0, 2, 'C = 2', GREEN, dx=10, dy=16)


@pic('Two balls from one hand with two speeds')
def order(s):
    s.ground(30, 570, 262)
    p = plot(s, (0, 10), (0, 6), (), (), (60, 30, 480, 230), 'x')
    for v, c in ((5.2, BLUE), (7.2, ORANGE)):
        q = v * v / 9.8 * 1.0
        f = lambda x: 1.5 + x - x * x / (2 * q)  # noqa: E731,B023
        p.curve(f, color=c)
    p.dot(0, 1.5, None, INK)
    s.t(76, 226, '1. the same place', INK, 14, 'start'), s.t(330, 70, '2. two different speeds,', INK, 14, 'start'), s.t(330, 90, 'so two different paths', INK, 14, 'start')


@pic('Order 2, degree 3', 600, 190)
def degree(s):
    s.text(300, 112, "( y'' )³  +  ( y' )⁵  =  x", size=38, weight='600')
    arrow(s, 170, 44, 208, 78, BLUE, 2.4), s.t(120, 36, 'two dashes: order 2', BLUE, 15)
    arrow(s, 238, 160, 249, 112, GREEN, 2.4), s.t(228, 178, 'power 3: degree 3', GREEN, 15)
    arrow(s, 420, 160, 378, 112, RED, 2.4), s.t(440, 178, 'a lower derivative: ignore', RED, 15)


@pic('Clear the root first', 600, 180)
def ex4(s):
    s.rect(20, 50, 230, 80, ROSE, INK, 1.8), s.text(135, 98, "y'' = √(1 + y')", size=24, weight='600')
    arrow(s, 258, 90, 342, 90, INK, 2.6), s.t(300, 76, 'square', INK)
    s.rect(350, 50, 230, 80, MINT, INK, 1.8), s.text(465, 98, "(y'')² = 1 + y'", size=24, weight='600')
    s.t(135, 36, 'a root in the way', RED), s.t(465, 36, 'now read it', GREEN), s.t(465, 156, 'order 2, degree 2', GREEN, 16)


@pic('What breaks linearity', 600, 230)
def linear(s):
    for x, head, c, fill, rows in ((20, 'fine', GREEN, MINT, ('x² y', 'y sin x', "eˣ y'")), (310, 'not linear', RED, ROSE, ('y²', "y y'", 'sin y'))):
        s.rect(x, 40, 270, 175, fill, INK, 1.8), s.t(x + 135, 28, head, c, 17)
        for i, r in enumerate(rows):
            s.text(x + 135, 85 + 50 * i, r, size=24, weight='600')


@pic('sin y and y agree for small angles')
def ex5(s):
    p = plot(s, (0, 2), (0, 2), (0, .5, 1, 1.5, 2), (0, .5, 1, 1.5, 2), xl='y')
    p.curve(lambda x: x, color=ORANGE), p.curve(sin)
    assert abs(sin(.5) - .5) / .5 < .05 < abs(sin(1) - 1)
    p.text(1.45, 1.75, 'y', ORANGE, 16), p.text(1.7, .84, 'sin y', BLUE, 16), p.seg(.5, 0, .5, 1.9), p.text(.25, 1.6, 'nearly', GREY), p.text(.25, 1.42, 'the same', GREY)


@pic('Four questions for every equation', 600, 220)
def classify(s):
    ladder(s, [('one independent variable?', 'ordinary (ODE)'), ('highest derivative?', 'order'), ('its power, with roots cleared?', 'degree'), ('does every y stand alone?', 'linear')])


@pic('The family y = C x squared')
def ex6(s):
    p = plot(s, (-1.8, 1.8), (-4.5, 6.5), (-1, 1), (-4, 2, 4, 6))
    for c in (-1, .5, 1, 2, 4):
        p.curve(lambda x: c * x * x, color=BLUE if c == 2 else '#93c5fd', width=3.4 if c == 2 else 2)
    p.seg(.5, 0, 1.6, 4.4, ORANGE, None, 2.4), p.dot(1, 2), p.text(.95, -3.7, 'at (1, 2): slope = 2 × 2 ÷ 1 = 4', ORANGE, 14)


# ------------------------------------------------------------------ 02
def letter(s, x, y, t, c):
    s.rect(x - 24, y - 24, 48, 48, c, INK, 1.8), s.text(x, y + 8, t, size=22, weight='600')


@pic('Separating the variables', 600, 210)
def separate(s):
    s.rect(20, 40, 220, 150, '#ffffff', INK, 1.8), s.rect(330, 40, 110, 150, SKY, INK, 1.8), s.rect(465, 40, 110, 150, WOOD, INK, 1.8)
    for x, y, t in ((70, 80, 'y'), (185, 145, 'dy'), (185, 85, 'x'), (80, 150, 'dx')):
        letter(s, x, y, t, '#93c5fd' if 'y' in t else '#fbbf24')
    for x, y, t in ((385, 80, 'y'), (385, 150, 'dy'), (520, 80, 'x'), (520, 150, 'dx')):
        letter(s, x, y, t, '#93c5fd' if 'y' in t else '#fbbf24')
    arrow(s, 250, 115, 320, 115, INK, 3), s.t(130, 26, 'mixed'), s.t(385, 26, 'all the y'), s.t(520, 26, 'all the x'), s.text(452, 122, '=', size=22)


@pic('The area under 1 over y')
def lnarea(s):
    p = plot(s, (0, 4), (0, 2), range(5), (0, .5, 1, 1.5), xl='y')
    p.shade(lambda y: 1 / y, 1, 3), p.curve(lambda y: 1 / y, .4, 4), p.text(1.75, .22, 'area = ln 3 = 1.099', INK, 14), p.text(1.0, 1.55, '1/y', BLUE, 17)


@pic('Separable equations in five steps', 600, 180)
def seplist(s):
    boxes(s, ['1. check', '2. separate', ['3. integrate,', 'with + C'], '4. find C', ['5. make y', 'the subject']], 3, 14)


@pic('y = root of x squared + 9')
def ex21(s):
    p = plot(s, (0, 6), (0, 7), range(7), (0, 3, 5))
    p.curve(s21), p.seg(2.5, 5 - 1.5 * .8, 5.5, 5 + 1.5 * .8, ORANGE, None, 2.4), p.dot(0, 3, '(0, 3)', GREEN, 10, 18), p.dot(4, 5, '(4, 5): slope 4 ÷ 5 = 0.8', dx=10, dy=20)


@pic('y = 3 e^(x squared)')
def ex22(s):
    p = plot(s, (0, 1.2), (0, 12), (0, .5, 1), (0, 3, 6, 9))
    p.curve(s22), p.dot(0, 3, '(0, 3)', GREEN, 10, 18), p.dot(1, s22(1), '(1, 8.15)', dx=-12, anchor='end')


@pic('y = 1 over (1 - x) blows up at x = 1')
def ex23(s):
    p = plot(s, (0, 1.4), (0, 12), (0, .5, 1), (0, 1, 2, 10))
    p.curve(s23, 0, .99), p.seg(1, 0, 1, 12, RED), p.dot(.5, 2, '(0.5, 2)', dx=8, dy=18), p.dot(.9, 10, '(0.9, 10)', dx=-12, anchor='end'), p.text(1.2, 7, 'never gets here', RED, 14)


@pic('Solutions of y prime = y squared')
def lost(s):
    p = plot(s, (-2, 2), (-3, 3), (-2, -1, 1, 2), (-2, 2))
    for c in (.5, 1.2, 2.2):
        p.curve(lambda x: 1 / (c - x), -2, c - .01, '#93c5fd', 2.2), p.curve(lambda x: 1 / (-c - x), -c + .01, 2, '#93c5fd', 2.2)
    p.seg(-2, 0, 2, 0, RED, None, 4.5), p.text(-1.2, 1.3, 'y = 0, the lost one', RED, 15)


@pic('Along each ray the slope is the same', 600, 330)
def rays(s):
    k, x0, y0 = 62, 130, 300
    for i in range(1, 7):
        for j in range(0, 5):
            m = (i * i + j * j) / (i * j) if j else None
            if m is None:
                continue
            q = 17 / hypot(1, m)
            x, y = x0 + k * i, y0 - k * j
            c = ORANGE if i == j else GREEN if i == 2 * j else GREY
            s.line(x - q, y + q * m, x + q, y - q * m, c, 3)
    s.line(x0, y0, x0 + 4.5 * k, y0 - 4.5 * k, ORANGE, 1.4, '5 4'), s.line(x0, y0, x0 + 6.35 * k, y0 - 3.175 * k, GREEN, 1.4, '5 4')
    s.line(x0, y0, x0 + 6.8 * k, y0, INK, 1.8), s.line(x0, y0, x0, 14, INK, 1.8), s.t(x0 + 6.8 * k + 12, y0 + 5, 'x'), s.t(x0 - 12, 24, 'y')
    s.t(x0 + 4.65 * k, 22, 'y/x = 1', ORANGE, 14, 'start'), s.t(562, 96, 'y/x = 0.5', GREEN)


@pic('The product rule for y = vx')
def vx(s):
    x, y, w, h = 150, 60, 260, 150
    s.rect(x, y + 40, w, h, SKY, INK, 2), s.rect(x + w, y + 40, 50, h, '#fed7aa', INK, 2), s.rect(x, y, w, 40, '#bbf7d0', INK, 2)
    s.text(x + w / 2, y + 40 + h / 2 + 8, 'y = v x', size=24, weight='600'), s.t(x + w / 2, y + 26, 'x × (growth of v)', size=15)
    s.t(x + w / 2, y + 40 + h + 24, 'x', BLUE, 17), s.t(x - 16, y + 40 + h / 2, 'v', BLUE, 17)
    s.t(x + w + 62, y + 40 + h / 2 + 5, 'v × (growth of x)', ORANGE, 14, 'start')


def through(s, f, xr, yr, xt, yt, a, b, la, lb, wall=None, wl=None):
    p = plot(s, xr, yr, xt, yt)
    p.curve(f, a, xr[1] if wall is None else wall - .01)
    p.dot(a, f(a), la, GREEN, 10, 18), p.dot(b, f(b), lb, dx=-12, anchor='end')
    if wall:
        p.seg(wall, 0, wall, yr[1], RED), p.text(wall + .33, yr[1] * .5, wl, RED, 14)
    return p


@pic('y = x ln x + 2x')
def ex24(s):
    through(s, s24, (0, 3), (0, 9), range(4), (0, 2, 4, 6, 8), 1, 2, '(1, 2)', '(2, 5.386)')


@pic('y = x root (2 ln x + 4)')
def ex25(s):
    through(s, s25, (0, 3), (0, 8), range(4), (0, 2, 4, 6), 1, 2, '(1, 2)', '(2, 4.642)')


@pic('y = x over (1 - ln x)')
def ex26(s):
    through(s, s26, (0, 3.5), (0, 20), range(4), (0, 5, 10, 15), 1, 2, None, '(2, 6.518)', e, 'x = 2.718').dot(1, 1, '(1, 1)', GREEN, -14, -12)


# ------------------------------------------------------------------ 03
@pic('A leaking bucket under a tap', 600, 290)
def bucket(s):
    s.poly([(212, 130), (388, 130), (372, 240), (228, 240)], '#93c5fd', 'none')
    s.line(200, 60, 228, 240, INK, 3), s.line(400, 60, 372, 240, INK, 3), s.line(228, 240, 290, 240, INK, 3), s.line(310, 240, 372, 240, INK, 3)
    s.line(230, 22, 300, 22, INK, 7), s.line(300, 22, 300, 36, INK, 7), arrow(s, 300, 42, 300, 122, GREEN, 4), arrow(s, 300, 240, 300, 280, RED, 4)
    s.t(316, 40, 'Q: the tap', GREEN, 16, 'start'), s.t(318, 272, 'P y: the hole takes more when y is big', RED, 15, 'start'), s.t(300, 192, 'y: what is inside', size=16)


@pic('Matching with the product rule', 600, 210)
def factor(s):
    for y, a, b, c in ((60, "μ y'", 'μ P y', '#ffffff'), (150, "μ y'", "μ' y", '#ffffff')):
        s.rect(210, y - 26, 130, 50, SKY, INK, 1.8), s.rect(390, y - 26, 130, 50, WOOD, INK, 1.8)
        s.text(275, y + 7, a, size=21, weight='600'), s.text(455, y + 7, b, size=21, weight='600'), s.text(365, y + 7, '+', size=21)
    s.t(190, 60, 'our left side', INK, 14, 'end'), s.t(190, 150, "slope of (μ y)", INK, 14, 'end')
    s.line(275, 86, 275, 122, GREEN, 3), s.line(455, 86, 455, 122, ORANGE, 3), s.t(285, 109, 'the same', GREEN, 14, 'start'), s.t(465, 109, "if μ' = μ P", ORANGE, 14, 'start')


@pic('Linear equations in six steps', 600, 180)
def linlist(s):
    boxes(s, [['1. standard form,', 'read P'], '2. find μ', ['3. multiply', 'everything'], ["4. left side:", 'slope of (μ y)'], ['5. integrate,', 'with + C'], ['6. divide by μ,', 'find C']], 3, 14)


def settle(s, f, xr, yr, xt, yt, end, dots, xl='x', box=(60, 30, 480, 215), lab=None):
    p = plot(s, xr, yr, xt, yt, box, xl)
    p.seg(0, end, xr[1], end, RED), p.curve(f)
    for x, t, dx, dy, a in dots:
        p.dot(x, f(x), t, dx=dx, dy=dy, anchor=a)
    if lab:
        p.text(*lab, RED, 14)
    return p


@pic('y = 3 - 3 e^(-2x)')
def ex31(s):
    settle(s, s31, (0, 3), (0, 3.6), range(4), (0, 1, 2, 3), 3, [(1, '(1, 2.594)', 8, 20, 'start')], lab=(.5, 3.2, 'settles at 3'))


@pic('y = x squared + 3 over x')
def ex32(s):
    p = plot(s, (0, 3), (0, 10), range(4), (0, 2, 4, 6, 8))
    p.curve(s32, .3, 3), p.dot(1, 4, '(1, 4)', GREEN, -4, -12), p.dot(2, 5.5, '(2, 5.5)', dx=10, dy=16)


@pic('y = x cubed + 2x squared')
def ex33(s):
    through(s, s33, (0, 2.4), (0, 20), (0, 1, 2), (0, 3, 8, 16), 1, 2, '(1, 3)', '(2, 16)')


@pic('A growing part and a fading part')
def ex34(s):
    p = plot(s, (0, 2), (0, 4), (0, 1, 2), (0, 1, 2, 3))
    p.curve(lambda x: .5 * exp(x), color=ORANGE, width=2), p.curve(lambda x: .5 * exp(-x), color=GREEN, width=2), p.curve(s34, width=3.6)
    p.dot(1, s34(1), '1.543', dx=-8, dy=-10, anchor='end', color=BLUE), p.text(1.62, 1.75, 'follows the push', ORANGE), p.text(1.5, .38, 'left from the start', GREEN), p.text(1.45, 3.1, 'the sum', BLUE, 15)


def level(F, C, cx, cy, n=240, far=6):
    """Points of the ring F = C round the centre, by bisection along each direction."""
    pts = []
    for i in range(n + 1):
        a = 2 * pi * i / n
        lo, hi = 0, far
        for _ in range(50):
            m = (lo + hi) / 2
            lo, hi = (m, hi) if F(cx + m * cos(a), cy + m * sin(a)) < C else (lo, m)
        pts.append((cx + lo * cos(a), cy + lo * sin(a)))
    return pts


def ring(s, P, pts, c, w):
    s.path('M ' + ' L '.join('%.1f %.1f' % P(*q) for q in pts), c, w)


@pic('Walking at one height round a hill', 600, 320)
def hill(s):
    F = lambda x, y: (x / 1.6) ** 2 + y * y  # noqa: E731
    P = lambda x, y: (250 + 78 * x, 165 - 78 * y)  # noqa: E731
    for C in (.2, .8, 1.8, 3.2):
        ring(s, P, level(F, C, 0, 0), BLUE if C == 1.8 else '#93c5fd', 4 if C == 1.8 else 2)
    x, y = 1.25, sqrt(1.8 - (1.25 / 1.6) ** 2)
    x2 = 1.85
    y2 = sqrt(1.8 - (x2 / 1.6) ** 2)
    a, b, c = P(x, y), P(x2, y), P(x2, y2)
    arrow(s, *a, *b, ORANGE, 3), arrow(s, *b, *c, GREEN, 3), s.circle(*a, 7, RED)
    s.t(445, 50, 'dx: down a little', ORANGE, 15, 'start'), s.t(445, 74, 'dy: up again', GREEN, 15, 'start')
    s.t(250, 169, 'the top'), s.t(470, 268, 'your path: F = C', BLUE, 15)


@pic('Why the exactness test works', 600, 270)
def exacttest(s):
    for x, y, t, c in ((300, 34, 'F', WOOD), (130, 130, 'M', SKY), (470, 130, 'N', SKY)):
        s.rect(x - 50, y - 24, 100, 48, c, INK, 1.8), s.text(x, y + 8, t, size=22, weight='600')
    s.rect(170, 212, 260, 48, MINT, INK, 1.8), s.t(300, 241, 'one mixed derivative', size=16)
    arrow(s, 250, 50, 160, 104, INK, 2.4), arrow(s, 350, 50, 440, 104, INK, 2.4), arrow(s, 140, 156, 230, 210, INK, 2.4), arrow(s, 460, 156, 370, 210, INK, 2.4)
    s.t(180, 68, 'by x', BLUE, 15), s.t(420, 68, 'by y', ORANGE, 15), s.t(158, 194, 'by y', ORANGE, 15), s.t(442, 194, 'by x', BLUE, 15)


@pic('x squared + xy + y squared = 3', 600, 320)
def ex35(s):
    p = plot(s, (-3.2, 3.2), (-2.4, 2.4), (-2, -1, 1, 2), (-2, -1, 1, 2), (120, 20, 370, 277))
    for C in (1, 3, 4.2):
        ring(s, p.P, level(F35, C, 0, 0), BLUE if C == 3 else '#93c5fd', 3.6 if C == 3 else 2)
    p.dot(1, 1, '(1, 1)', dx=10, dy=-8), p.text(2.4, 1.6, 'F = 3', BLUE, 15)


@pic('x squared y + 3x + 2 y squared = 6')
def ex36(s):
    f = lambda x: (-x * x + sqrt(x ** 4 + 8 * (6 - 3 * x))) / 4  # noqa: E731
    near(f(1), 1), near(f(0), sqrt(3))
    p = plot(s, (-1, 2.4), (0, 2.6), (-1, 1, 2), (0, 1, 2))
    p.curve(f, -1, 2), p.dot(1, 1, '(1, 1)', dx=10, dy=-6), p.dot(0, sqrt(3), '1.732', GREEN, 12, -6)


@pic('Repairing an equation with a factor')
def ex37(s):
    for y, a, b, c, f in ((40, 'M by y: 2', 'N by x: 1', 'not equal', ROSE), (180, 'M by y: 2x', 'N by x: 2x', 'equal', MINT)):
        s.rect(20, y, 190, 78, f, INK, 1.8), s.t(115, y + 24, a), s.t(115, y + 45, b), s.t(115, y + 67, c, RED if 'not' in c else GREEN)
    arrow(s, 115, 120, 115, 176, INK, 2.6), s.t(128, 153, 'times x', INK, 14, 'start')
    p = plot(s, (0, 4), (0, 6), range(5), (0, 3), (290, 40, 250, 200))
    p.curve(lambda x: 3 / x ** 2, .71, 4), p.dot(1, 3, '(1, 3)', dx=10, dy=-4), p.text(2.6, 2, 'y = 3/x²', BLUE, 15)


@pic('Choosing a method', 600, 270)
def which(s):
    ladder(s, [('(something of x) × (of y)?', 'separate'), ("y' + P(x) y = Q(x)?", 'integrating factor'), ('same power in every term?', 'put y = vx'), ('M dx + N dy = 0 and exact?', 'find F'), ('R has only x in it?', 'multiply, then exact')], 10)


# ------------------------------------------------------------------ 04
def guesses(s, ps, true, xr, yr, xt, yt, at, labs, last):
    p = plot(s, xr, yr, xt, yt, (60, 20, 400, 230))
    for q, c in zip(ps, (GREY, ORANGE, GREEN)[-len(ps):]):
        p.curve(lambda x: val(q, x), color=c, width=2.2)
    p.curve(true, color=BLUE, width=3.6)
    p.seg(at, 0, at, yr[1])
    for i, (t, c) in enumerate(zip(labs, [*(GREY, ORANGE, GREEN)[-len(ps):], BLUE])):
        s.t(478, 210 - 34 * i, t, c, 14, 'start')
    s.t(478, 240, last, INK, 14, 'start')
    return p


@pic('Guesses that come closer')
def picard_(s):
    p = plot(s, (0, 1.2), (0, 3.4), (), (1,), (60, 20, 400, 230))
    for q, c in (([Fr(1)], GREY), (P1[0], ORANGE), (P1[1], GREEN)):
        p.curve(lambda x: val(q, x), color=c)
    p.curve(exp, width=3.8)
    for y, t, c in ((1, 'guess 0', GREY), (2.2, 'guess 1', ORANGE), (2.86, 'guess 2', GREEN), (3.32, 'the truth', BLUE)):
        s.t(470, p.P(0, y)[1] + 5, t, c, 15, 'start')
    p.dot(0, 1, None, INK)


@pic('Start plus all the changes')
def integral(s):
    f = lambda t: 1 + .5 * t  # noqa: E731
    a = plot(s, (0, 4.4), (0, 4), ((3, 'x'),), (), (40, 45, 230, 190), 't', 'how fast y changes')
    a.shade(f, 0, 3), a.curve(f, 0, 4.2), a.text(1.6, .75, 'the changes', INK, 14)
    b = plot(s, (0, 4.4), (0, 9), ((3, 'x'),), (), (340, 45, 210, 190), 't', 'y itself')
    F = lambda t: 2 + t + .25 * t * t  # noqa: E731
    near(F(3) - 2, area(f, 0, 3))
    b.curve(F, 0, 4), b.seg(0, 2, 3, 2), b.seg(3, 2, 3, F(3), ORANGE, None, 5), b.dot(0, 2, None, GREEN), b.dot(3, F(3))
    b.text(1.1, 1.2, 'the start', GREEN, 13), b.text(3.85, 3.6, 'added', ORANGE, 13)


@pic('The Picard loop', 600, 230)
def picloop(s):
    for x, y, a, b, c in ((40, 20, 'put the guess', 'in f(t, y)', SKY), (350, 20, 'integrate from', 'the start to x', SKY), (350, 145, 'add the starting', 'value', SKY), (40, 145, 'a better', 'guess', MINT)):
        s.rect(x, y, 210, 64, c, INK, 1.8), s.t(x + 105, y + 28, a, size=15), s.t(x + 105, y + 48, b, size=15)
    arrow(s, 254, 52, 346, 52, INK, 2.6), arrow(s, 455, 88, 455, 141, INK, 2.6), arrow(s, 346, 177, 254, 177, INK, 2.6), arrow(s, 145, 141, 145, 88, INK, 2.6)


@pic('Picard for y prime = y')
def ex41(s):
    guesses(s, P1, exp, (0, 1.2), (0, 3.4), (0, .5, 1), (0, 1, 2, 3), 1, ('guess 1: 2', 'guess 2: 2.5', 'guess 3: 2.667', 'truth: 2.718'), 'at x = 1')


@pic('Picard for y prime = x + y')
def ex42(s):
    guesses(s, P2, lambda x: 2 * exp(x) - x - 1, (0, 1), (0, 3.6), (0, .5, 1), (0, 1, 2, 3), .5, (f'guess 1: {val(P2[0], .5):.3f}', 'guess 2: 1.771', 'truth: 1.797'), 'at x = 0.5')


@pic('Picard for y prime = x + y squared')
def ex43(s):
    pts = [(i / 40, rk4(lambda x, y: x + y * y, 0, 0, i / 40, 200) if i else 0) for i in range(49)]
    f = lambda x: pts[min(47, int(x * 40))][1] + (x * 40 - min(47, int(x * 40))) * (pts[min(47, int(x * 40)) + 1][1] - pts[min(47, int(x * 40))][1])  # noqa: E731
    guesses(s, P3, f, (0, 1.2), (0, 1), (0, .5, 1), (0, .5, 1), 1, ('guess 1: 0.5', 'guess 2: 0.55', 'computer: 0.557'), 'at x = 1')


@pic('One road or two')
def unique(s):
    a = plot(s, (0, 2), (0, 4), (), (), (40, 45, 220, 190), 'x', 'one road')
    a.curve(lambda x: exp(.65 * x)), a.dot(0, 1, None, GREEN)
    b = plot(s, (0, 2), (0, 4), (), (), (330, 45, 220, 190), 'x', 'two roads')
    b.curve(lambda x: x * x), b.seg(0, 0, 2, 0, ORANGE, None, 4.5), b.dot(0, 0, None, GREEN), b.text(1.2, 2.6, 'y = x²', BLUE, 15), b.text(1.4, .3, 'y = 0', ORANGE, 15)


@pic('In minus out', 600, 170)
def inout(s):
    s.rect(210, 20, 180, 80, SKY, INK, 2), s.t(300, 66, 'what is there', size=16)
    arrow(s, 90, 60, 204, 60, GREEN, 4), arrow(s, 396, 60, 510, 60, RED, 4), s.t(140, 46, 'in', GREEN, 17), s.t(455, 46, 'out', RED, 17)
    s.t(300, 142, 'rate of change = in − out', size=18)


@pic('Tea that cools in a room at 30 degrees')
def ex44(s):
    settle(s, tea, (0, 40), (0, 100), (0, 10, 20, 30, 40), (0, 30, 60, 90), 30, [(0, '90', 10, 0, 'start'), (10, '60', 8, -6, 'start'), (20, '45', 8, -8, 'start'), (30, '37.5', 4, -10, 'start')], 'min', (60, 30, 460, 215), (6, 21, 'the room, 30°C'))


@pic('Salt in a stirred tank')
def ex45(s):
    tank(s, 50, 90, 130, 140, .75)
    arrow(s, 20, 50, 82, 100, GREEN, 4), arrow(s, 182, 215, 226, 215, RED, 4)
    s.t(24, 34, 'in: 30 g a minute', GREEN, 13.5, 'start'), s.t(115, 256, 'out: 0.1 S', RED), s.t(115, 178, 'S grams'), s.line(130, 64, 130, 150, INK, 3), s.line(116, 150, 144, 150, INK, 4)
    settle(s, salt, (0, 40), (0, 340), (0, 10, 20, 30, 40), (0, 100, 200, 300), 300, [(10, '189.6', 8, 18, 'start')], 't', (285, 40, 260, 205))


@pic('Charging a capacitor')
def ex46(s):
    s.line(50, 80, 95, 80, INK, 2.4), s.rect(95, 66, 60, 28, WOOD, INK, 2), s.line(155, 80, 205, 80, INK, 2.4), s.t(125, 56, '2000 Ω')
    s.line(205, 80, 205, 146, INK, 2.4), s.line(185, 146, 225, 146, INK, 4), s.line(185, 158, 225, 158, INK, 4), s.line(205, 158, 205, 230, INK, 2.4), s.t(178, 156, 'v', BLUE, 17, 'end')
    s.line(205, 230, 50, 230, INK, 2.4), s.line(50, 230, 50, 160, INK, 2.4), s.line(38, 160, 62, 160, INK, 5), s.line(28, 146, 72, 146, INK, 2.4), s.line(50, 146, 50, 80, INK, 2.4), s.t(82, 158, '12 V', INK, 14, 'start')
    settle(s, volt, (0, 10), (0, 14), (0, 2, 4, 6, 8, 10), (0, 4, 8, 12), 12, [(2, '7.59', 8, 16, 'start'), (4, '10.38', 8, 18, 'start')], 's', (290, 40, 260, 205))


@pic('A town that grows by 3 per cent a year')
def ex47(s):
    d = log(2) / .03
    p = plot(s, (0, 55), (0, 24000), (0, 10, 20, 30, 40, 50), (0, 5000, 10000, 20000), (75, 20, 440, 230), 'yr')
    p.curve(town, 0, 51), p.dot(0, 5000, None, GREEN), p.dot(d, 10000, '23.1 years', dx=-10, anchor='end'), p.dot(2 * d, 20000, '46.2 years', dx=-10, anchor='end')


@pic('The part of the gap that is closed')
def tau(s):
    f = lambda t: 100 * (1 - exp(-t))  # noqa: E731
    p = plot(s, (0, 5.4), (0, 112), ((0, '0'), (1, 'τ'), (2, '2τ'), (3, '3τ'), (4, '4τ'), (5, '5τ')), (0, 50, 100), xl='t')
    p.seg(0, 100, 5.4, 100, RED), p.curve(f)
    for n in (1, 2, 3, 5):
        p.dot(n, f(n), f'{f(n):.1f}%', dx=4, dy=20)


if __name__ == '__main__':
    check()
    for n, (f, title, w, h) in SIZE.items():
        s = Pic(w, h, title)
        f(s)
        s.save(f'ode-{n.rstrip("_").replace("_", "-")}.svg', OUT)
