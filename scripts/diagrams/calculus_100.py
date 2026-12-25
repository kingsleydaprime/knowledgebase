"""Check the numbers in three calculus lessons, then draw their pictures.

    python3 scripts/diagrams/calculus_100.py

Run from the vault root. Lessons: curve sketching (Calculus 1), and change of variables and reduction formulae
(Calculus 2). Derivatives and integrals are worked out numerically here, so no answer is taken on trust.
Output: mathematics/images/curve-*.svg, subst-*.svg and reduc-*.svg.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from svgkit import GRID, INK, Svg  # noqa: E402

OUT = 'mathematics/images'
BLUE, GREEN, ORANGE, RED, GREY = '#2563eb', '#059669', '#d97706', '#dc2626', '#6b7280'
E, PI = math.e, math.pi
sin, cos, tan, exp, ln, sqrt = math.sin, math.cos, math.tan, math.exp, math.log, math.sqrt


def d1(f, x, h=1e-5):
    return (f(x + h) - f(x - h)) / (2 * h)


def d2(f, x, h=1e-4):
    return (f(x + h) - 2 * f(x) + f(x - h)) / h ** 2


def area(f, a, b, n=20000):
    """Midpoint sum, so a slope that is infinite at an end does no harm."""
    h = (b - a) / n
    return h * math.fsum(f(a + (k + 0.5) * h) for k in range(n))


def near(a, b, tol=1e-5):
    assert abs(a - b) < tol * max(1, abs(b)), (a, b)


def turning(f, x, y, kind):
    near(f(x), y)
    near(d1(f, x), 0, 1e-4)
    s = d2(f, x)
    assert (s < -1e-3) if kind == 'max' else (s > 1e-3), (x, kind, s)


def inflection(f, x, y):
    near(f(x), y)
    assert d2(f, x - 0.05) * d2(f, x + 0.05) < 0, x


def antiderivative(F, f, xs=(0.3, 0.7, 1.1)):
    for x in xs:
        near(d1(F, x), f(x))


def check():
    # curve sketching
    near(d1(lambda x: x ** 4 - 4 * x ** 3, -1), -16)
    near(d1(lambda x: x ** 4 - 4 * x ** 3, 1), -8)
    turning(lambda x: x * x - 4 * x + 3, 2, -1, 'min')
    c = lambda x: x ** 3 - 3 * x + 2  # noqa: E731
    turning(c, 1, 0, 'min'), turning(c, -1, 4, 'max'), inflection(c, 0, 2)
    near(c(-2), 0)
    q = lambda x: x ** 4 - 4 * x ** 3  # noqa: E731
    turning(q, 3, -27, 'min'), inflection(q, 0, 0), inflection(q, 2, -16)
    r = lambda x: (x + 1) / (x - 2)  # noqa: E731
    near(r(1.9), -29), near(r(2.1), 31), near(r(1000), 1.003, 1e-4), near(d1(r, 4), -3 / 4), near(r(0), -.5)
    s = lambda x: x + 4 / x  # noqa: E731
    turning(s, 2, 4, 'min'), turning(s, -2, -4, 'max'), near(d2(s, 2), 1, 1e-4)
    t = lambda x: x * exp(-x)  # noqa: E731
    turning(t, 1, 1 / E, 'max'), inflection(t, 2, 2 / E ** 2)
    assert (round(1 / E, 3), round(2 / E ** 2, 3)) == (0.368, 0.271)
    turning(lambda x: x * x - 6 * x, 3, -9, 'min')
    turning(lambda x: x ** 3 - 12 * x, -2, 16, 'max'), turning(lambda x: x ** 3 - 12 * x, 2, -16, 'min')
    inflection(lambda x: x ** 3 - 6 * x * x, 2, -16)
    z = lambda x: 3 * x * x - x ** 3  # noqa: E731
    turning(z, 0, 0, 'min'), turning(z, 2, 4, 'max'), inflection(z, 1, 2)
    turning(lambda x: x + 9 / x, 3, 6, 'min'), turning(lambda x: x + 9 / x, -3, -6, 'max')
    # substitution
    antiderivative(lambda x: (x * x + 1) ** 4 / 4, lambda x: 2 * x * (x * x + 1) ** 3)
    antiderivative(lambda x: (3 * x + 2) ** 6 / 18, lambda x: (3 * x + 2) ** 5)
    antiderivative(lambda x: ln(x * x + 1) / 2, lambda x: x / (x * x + 1))
    antiderivative(lambda x: -ln(cos(x)), tan)
    antiderivative(lambda x: sin(x) ** 3 / 3, lambda x: sin(x) ** 2 * cos(x))
    antiderivative(lambda x: tan(x / 2), lambda x: 1 / (1 + cos(x)))
    antiderivative(lambda x: math.atan(x / 3) / 3, lambda x: 1 / (9 + x * x))
    antiderivative(lambda x: ln(3 * x * x + 4), lambda x: 6 * x / (3 * x * x + 4))
    near(area(lambda x: x * exp(x * x), 0, 2), (E ** 4 - 1) / 2)
    assert f'{(E ** 4 - 1) / 2:.2f}' == '26.80'
    near(area(lambda x: x * sqrt(x + 1), 0, 3), 116 / 15)
    near(area(lambda x: sqrt(4 - x * x), 0, 2), PI)
    near(area(lambda x: 1 / (1 + x * x), 0, 1), PI / 4)
    near(area(lambda x: 4 * (4 * x + 1) ** 3, 0, 1), 156)
    near(area(lambda x: sin(x) ** 3 * cos(x), 0, PI / 2), 0.25)
    near(area(lambda x: 1 / (9 + x * x), 0, 3), PI / 12)
    # reduction formulae
    antiderivative(lambda x: exp(x) * (x ** 3 - 3 * x * x + 6 * x - 6), lambda x: x ** 3 * exp(x))
    for n, v in enumerate((E - 1, 1, E - 2, 6 - 2 * E)):
        near(area(lambda x: x ** n * exp(x), 0, 1), v)
        near(area(lambda x: ln(x) ** n, 1, E), v)
    for n in (4, 5):
        F = lambda x: area(lambda u: sin(u) ** n, 0, x, 4000)  # noqa: E731
        G = lambda x: area(lambda u: sin(u) ** (n - 2), 0, x, 4000)  # noqa: E731
        near(F(1.1), -sin(1.1) ** (n - 1) * cos(1.1) / n + (n - 1) / n * G(1.1))
    for f in (sin, cos):
        for n, v in ((3, 2 / 3), (4, 3 * PI / 16), (5, 8 / 15), (6, 5 * PI / 32)):
            near(area(lambda x: f(x) ** n, 0, PI / 2), v)
    near(area(lambda x: tan(x) ** 2, 0, PI / 4), 1 - PI / 4)
    near(area(lambda x: tan(x) ** 4, 0, PI / 4), PI / 4 - 2 / 3)
    antiderivative(lambda x: x * exp(2 * x) / 2 - exp(2 * x) / 4, lambda x: x * exp(2 * x))


# ------------------------------------------------------------------ pictures
def num(v):
    return f'{v:g}'.replace('-', '−')


class Plot:
    """Axes in a box. The scales of x and y may differ; curves are cut at the edges of the box."""

    def __init__(self, s, box, xr, yr, xt=(), yt=(), xlab=None, name=None):
        self.s, self.box, self.xr, self.yr = s, box, xr, yr
        left, top, w, h = box
        for v in xt:
            v, lab = v if isinstance(v, tuple) else (v, num(v))
            x = self.P(v, 0)[0]
            s.line(x, top, x, top + h, color=GRID, width=0.7)
            s.text(x, min(self.P(0, max(0, yr[0]))[1] + 16, top + h + 16), lab, size=11.5, color='#374151')
        for v in yt:
            y = self.P(0, v)[1]
            s.line(left, y, left + w, y, color=GRID, width=0.7)
            s.text(self.P(max(0, xr[0]), 0)[0] - 6, y + 4, num(v), size=11.5, color='#374151', anchor='end')
        y0, x0 = self.P(0, max(0, yr[0]))[1], self.P(max(0, xr[0]), 0)[0]
        s.line(left, y0, left + w, y0, width=1.5)
        s.line(x0, top, x0, top + h, width=1.5)
        s.text(left + w + 10, y0 + 4, xlab or 'x', size=13, weight='600')
        if name:
            s.text(left + w / 2, top - 10, name, size=13.5, weight='700')

    def P(self, x, y):
        left, top, w, h = self.box
        return left + (x - self.xr[0]) / (self.xr[1] - self.xr[0]) * w, top + h - (y - self.yr[0]) / (self.yr[1] - self.yr[0]) * h

    def curve(self, f, a=None, b=None, color=BLUE, width=2.6):
        a, b = self.xr[0] if a is None else a, self.xr[1] if b is None else b
        run, n = [], 500
        for k in range(n + 2):
            x = a + (b - a) * k / n
            y = f(x) if k <= n else None
            if y is not None and self.yr[0] <= y <= self.yr[1]:
                run.append('%.1f %.1f' % self.P(x, y))
            elif run:
                self.s.path('M ' + ' L '.join(run), color, width=width)
                run = []

    def shade(self, f, a, b, color=BLUE, opacity=0.3):
        pts = [(a, 0)] + [(a + (b - a) * k / 200, f(a + (b - a) * k / 200)) for k in range(201)] + [(b, 0)]
        self.s.add('<path d="M ' + ' L '.join('%.1f %.1f' % self.P(*p) for p in pts) + f' Z" fill="{color}" fill-opacity="{opacity}"/>')

    def seg(self, x1, y1, x2, y2, color=GREY, dash='7 5', width=1.8):
        self.s.line(*self.P(x1, y1), *self.P(x2, y2), color=color, width=width, dash=dash)

    def dot(self, x, y, lab=None, color=ORANGE, dx=9, dy=-8, anchor='start'):
        px, py = self.P(x, y)
        self.s.circle(px, py, 5, color, '#ffffff')
        if lab:
            self.s.text(px + dx, py + dy, lab, size=13, color=color, anchor=anchor, weight='700')

    def text(self, x, y, t, color=INK, size=13, anchor='middle'):
        self.s.text(*self.P(x, y), t, size=size, color=color, anchor=anchor, weight='600')


def draw_curves():
    s = Svg(600, 290, 'Climbing, flat, going down, flat, climbing')
    f = lambda x: x ** 3 - 3 * x  # noqa: E731
    p = Plot(s, (20, 20, 555, 240), (-2.2, 2.2), (-3.2, 3.4))
    p.curve(f, -2.05, -1, GREEN), p.curve(f, -1, 1, RED), p.curve(f, 1, 2.05, GREEN)
    p.seg(-1.45, 2, -.55, 2, ORANGE, None), p.seg(.55, -2, 1.45, -2, ORANGE, None)
    p.dot(-1, 2, 'hilltop: slope 0', dx=0, dy=-14, anchor='middle')
    p.dot(1, -2, 'valley: slope 0', dx=0, dy=26, anchor='middle')
    p.text(-1.85, 1.1, 'climbing', GREEN)
    p.text(.55, .5, 'going down', RED), p.text(2.0, -.6, 'climbing', GREEN)
    s.save('curve-slope.svg', OUT)

    s = Svg(560, 220, 'A cup and a cap')
    for x0, sg, c, a, b in ((20, 1, GREEN, 'cup: f″ > 0', 'minimum'), (300, -1, RED, 'cap: f″ < 0', 'maximum')):
        p = Plot.__new__(Plot)
        p.s, p.box, p.xr, p.yr = s, (x0, 45, 240, 125), (-1.3, 1.3), ((-.15, 1.7) if sg > 0 else (-1.7, .15))
        p.curve(lambda x: sg * x * x, -1.25, 1.25, c)
        p.dot(0, 0, b, dx=0, dy=24 if sg > 0 else -12, anchor='middle')
        s.text(x0 + 120, 24, a, size=15, color=c, weight='700')
    s.save('curve-cup-cap.svg', OUT)

    s = Svg(620, 270, 'An inflection at 0, and none at 0')
    p = Plot(s, (20, 40, 260, 205), (-1.6, 1.6), (-2.2, 2.2), name='y = x³')
    p.curve(lambda x: x ** 3, None, 0, RED), p.curve(lambda x: x ** 3, 0, None, GREEN)
    p.dot(0, 0, 'the bend changes', dx=10, dy=22)
    p.text(-.85, -1.5, 'cap', RED, anchor='start'), p.text(.9, 1.6, 'cup', GREEN, anchor='end')
    p = Plot(s, (325, 40, 260, 205), (-1.6, 1.6), (-1.2, 3.2), name='y = x⁴')
    p.curve(lambda x: x ** 4, color=GREEN)
    p.dot(0, 0, 'no change', dx=0, dy=24, anchor='middle')
    p.text(-1.0, 2, 'cup', GREEN, anchor='start'), p.text(1.0, 2, 'cup', GREEN, anchor='end')
    s.save('curve-inflection.svg', OUT)

    s = Svg(760, 260, 'Three kinds of asymptote')
    p = Plot(s, (15, 40, 215, 200), (-1, 5), (-5, 5), name='vertical: x = 2')
    p.seg(2, -5, 2, 5, RED), p.curve(lambda x: 1 / (x - 2) if abs(x - 2) > .01 else 99)
    p = Plot(s, (265, 40, 215, 200), (-.5, 8), (-.5, 3.5), name='horizontal: y = 1')
    p.seg(-.5, 1, 8, 1, RED), p.curve(lambda x: 1 + 2 * exp(-.7 * x), 0)
    p = Plot(s, (515, 40, 215, 200), (-.7, 6), (-.7, 6), name='slant: y = x')
    p.seg(-.7, -.7, 6, 6, RED), p.curve(lambda x: x + 1 / x if x > .01 else 99)
    s.save('curve-asymptotes.svg', OUT)

    s = Svg(460, 330, 'y = x² − 4x + 3')
    p = Plot(s, (25, 20, 400, 290), (-1, 5), (-2, 6), (1, 2, 3, 4), (2, 4))
    p.curve(lambda x: x * x - 4 * x + 3)
    p.dot(1, 0, None, GREEN), p.dot(3, 0, None, GREEN), p.dot(0, 3, '(0, 3)', GREEN)
    p.dot(2, -1, 'minimum (2, −1)', dx=0, dy=22, anchor='middle')
    s.save('curve-ex1.svg', OUT)

    s = Svg(500, 380, 'y = x³ − 3x + 2')
    p = Plot(s, (25, 20, 440, 340), (-3, 3), (-3, 7), (-2, -1, 1, 2), (2, 4, 6))
    p.curve(lambda x: x ** 3 - 3 * x + 2)
    p.dot(-2, 0, '(−2, 0)', GREEN, dx=-9, dy=-8, anchor='end'), p.dot(-1, 4, 'maximum (−1, 4)', dx=0, dy=-13, anchor='middle')
    p.dot(0, 2, 'inflection (0, 2)', RED), p.dot(1, 0, 'minimum (1, 0)', dx=0, dy=34, anchor='middle')
    s.save('curve-ex2.svg', OUT)

    s = Svg(500, 380, 'y = x⁴ − 4x³')
    p = Plot(s, (30, 20, 430, 340), (-1.7, 5), (-32, 20), (-1, 1, 2, 3, 4), (-20, -10, 10))
    p.curve(lambda x: x ** 4 - 4 * x ** 3)
    p.dot(0, 0, 'flat, but no turn (0, 0)', RED, dx=8, dy=-12), p.dot(2, -16, 'inflection (2, −16)', RED, dx=-10, dy=6, anchor='end')
    p.dot(3, -27, 'minimum (3, −27)', dx=0, dy=22, anchor='middle'), p.dot(4, 0, '(4, 0)', GREEN, dx=10, dy=-9)
    s.save('curve-ex3.svg', OUT)

    s = Svg(520, 400, 'y = (x + 1)/(x − 2)')
    p = Plot(s, (25, 30, 455, 345), (-6, 10), (-7, 9), (-4, 4, 6, 8), (-6, -4, 4, 6, 8))
    p.seg(2, -7, 2, 9, RED), p.seg(-6, 1, 10, 1, RED)
    p.curve(lambda x: (x + 1) / (x - 2) if abs(x - 2) > .01 else 99)
    p.dot(-1, 0, '(−1, 0)', GREEN, dx=-2, dy=22, anchor='end'), p.dot(0, -.5, '(0, −½)', GREEN, dx=-8, dy=34, anchor='end')
    p.text(1.8, 8.2, 'x = 2', RED, anchor='end'), p.text(9.9, 1.9 + .5, 'y = 1', RED, anchor='end')
    s.save('curve-ex4.svg', OUT)

    s = Svg(500, 420, 'y = x + 4/x')
    p = Plot(s, (25, 25, 440, 375), (-8, 8), (-10, 10), (-6, -4, -2, 2, 4, 6), (-8, -4, 4, 8))
    p.seg(-8, -8, 8, 8, RED), p.curve(lambda x: x + 4 / x if abs(x) > .01 else 99)
    p.dot(2, 4, 'minimum (2, 4)', dx=16, dy=-54, anchor='middle'), p.dot(-2, -4, 'maximum (−2, −4)', dx=-16, dy=62, anchor='middle')
    p.text(6.2, 4.6, 'y = x', RED, anchor='start')
    s.save('curve-ex5.svg', OUT)

    s = Svg(540, 270, 'y = xe^(−x)')
    p = Plot(s, (45, 20, 460, 215), (0, 7), (0, .45), (1, 2, 3, 4, 5, 6), (.1, .2, .3, .4))
    p.curve(lambda x: x * exp(-x))
    p.dot(1, 1 / E, 'maximum (1, 0.368)', dx=4, dy=-12), p.dot(2, 2 / E ** 2, 'inflection (2, 0.271)', RED, dx=10, dy=-5)
    s.save('curve-ex6.svg', OUT)

    s = Svg(460, 340, 'y = 3x² − x³')
    p = Plot(s, (25, 20, 400, 300), (-1.6, 4), (-4, 6), (-1, 1, 2, 3), (-2, 2, 4))
    p.curve(lambda x: 3 * x * x - x ** 3)
    p.dot(0, 0, 'minimum (0, 0)', dx=8, dy=32), p.dot(1, 2, 'inflection (1, 2)', RED, dx=10, dy=6)
    p.dot(2, 4, 'maximum (2, 4)', dx=0, dy=-13, anchor='middle'), p.dot(3, 0, '(3, 0)', GREEN)
    s.save('curve-quiz.svg', OUT)


def draw_subst():
    s = Svg(700, 270, 'Doubling the width doubles the area')
    p = Plot(s, (30, 40, 190, 200), (0, 6 * 190 / 380), (0, 6.5), (1, 2, 3), (2, 4, 6), name='y = 2x: area 9')
    p.shade(lambda x: 2 * x, 0, 3), p.curve(lambda x: 2 * x, 0, 3)
    p = Plot(s, (290, 40, 380, 200), (0, 6), (0, 6.5), (1, 2, 3, 4, 5, 6), (2, 4, 6), xlab='u', name='y = u: area 18, twice too big')
    p.shade(lambda x: x, 0, 6, ORANGE), p.curve(lambda x: x, 0, 6, ORANGE)
    s.save('subst-stretch.svg', OUT)

    s = Svg(740, 130, 'Swap, integrate, swap back')
    for k, (a, lab) in enumerate((('2x(x² + 1)³ dx', 'swap in u'), ('u³ du', 'integrate'), ('u⁴/4', 'swap back'), ('(x² + 1)⁴/4', ''))):
        x = 12 + 188 * k
        s.rect(x, 45, 128, 46, '#dbeafe' if k in (0, 3) else '#ffedd5', stroke=BLUE if k in (0, 3) else ORANGE, width=1.6)
        s.text(x + 64, 73, a, size=14.5, weight='700')
        if lab:
            s.line(x + 130, 68, x + 180, 68, width=2)
            s.path(f'M {x + 174} 62 L {x + 184} 68 L {x + 174} 74', INK, width=2)
            s.text(x + 157, 116, lab, size=12.5, color=GREY)
    s.save('subst-flow.svg', OUT)

    s = Svg(700, 290, 'The same area in x and in u')
    p = Plot(s, (40, 40, 250, 215), (0, 2.2), (0, 115), (1, 2), (40, 80), name='y = xe^(x²), x from 0 to 2')
    p.shade(lambda x: x * exp(x * x), 0, 2), p.curve(lambda x: x * exp(x * x), 0, 2)
    p2 = Plot(s, (400, 40, 270, 215), (0, 4.4), (0, 115), (1, 2, 3, 4), (40, 80), xlab='u', name='y = ½eᵘ, u from 0 to 4')
    p2.shade(lambda u: exp(u) / 2, 0, 4, ORANGE), p2.curve(lambda u: exp(u) / 2, 0, 4, ORANGE)
    p.text(.75, 45, 'area 26.80', BLUE), p2.text(1.7, 45, 'area 26.80', ORANGE)
    s.save('subst-limits.svg', OUT)

    s = Svg(420, 280, 'y = x√(x + 1)')
    p = Plot(s, (35, 20, 350, 230), (0, 3.4), (0, 7), (1, 2, 3), (2, 4, 6))
    f = lambda x: x * sqrt(x + 1)  # noqa: E731
    p.shade(f, 0, 3), p.curve(f), p.text(2.25, 1.3, 'area 7.73', BLUE)
    s.save('subst-leftover.svg', OUT)

    s = Svg(420, 230, 'x = a sin θ')
    s.path('M 60 190 L 330 190 L 330 40 Z', INK, width=2.4, fill='#eff6ff')
    s.rect(314, 174, 16, 16, 'none', stroke=INK, width=1.4)
    s.path('M 112 190 A 52 52 0 0 0 105.5 164.7', ORANGE, width=2.4)
    s.text(128, 178, 'θ', size=16, color=ORANGE, weight='700')
    s.text(180, 100, 'a', size=17, weight='700')
    s.text(342, 120, 'x', size=17, anchor='start', color=BLUE, weight='700')
    s.text(195, 214, '√(a² − x²) = a cos θ', size=14.5, color=GREEN, weight='700')
    s.save('subst-triangle.svg', OUT)

    s = Svg(330, 300, 'A quarter circle of radius 2')
    p = Plot(s, (35, 20, 250, 250), (0, 2.2), (0, 2.2), (1, 2), (1, 2))
    p.shade(lambda x: sqrt(max(0, 4 - x * x)), 0, 2), p.curve(lambda x: sqrt(max(0, 4 - x * x)), 0, 2)
    p.text(.8, .8, 'area π', BLUE, 16)
    s.save('subst-circle.svg', OUT)

    s = Svg(420, 250, 'y = 1/(1 + x²)')
    f = lambda x: 1 / (1 + x * x)  # noqa: E731
    p = Plot(s, (40, 20, 345, 200), (0, 2.5), (0, 1.15), (1, 2), (.5, 1))
    p.shade(f, 0, 1), p.curve(f), p.text(.5, .35, 'π/4', BLUE, 16)
    s.save('subst-arctan.svg', OUT)


def stairs(s, x, y, names, color, end):
    """Steps going down to the right; the last one is the ground."""
    for k, n in enumerate(names):
        last = k == len(names) - 1
        top = y + 42 * k
        s.rect(x + 80 * k, top, 80, 42 * (len(names) - k), GREEN if last else color, stroke='#ffffff', width=2, opacity=0.35)
        s.text(x + 80 * k + 40, top + 27, n, size=16, weight='700')
        if not last:
            s.path(f'M {x + 80 * k + 58} {top - 8} q 32 2 38 34', ORANGE, width=2.2)
            s.path(f'M {x + 80 * k + 89} {top + 18} l 7 9 l 6 -10', ORANGE, width=2.2)
    s.text(x + 80 * len(names) + 8, y + 42 * len(names) - 15, end, size=14, color=GREEN, anchor='start', weight='700')


def draw_reduc():
    s = Svg(520, 230, 'Down the stairs to the easy integral')
    stairs(s, 20, 35, ('I₃', 'I₂', 'I₁', 'I₀'), BLUE, 'the ground: easy')
    s.text(130, 26, 'use the formula', size=13, color=ORANGE, anchor='start', weight='600')
    s.save('reduc-stairs.svg', OUT)

    s = Svg(560, 170, 'Reading the rule')
    for x, t, c in ((95, 'Iₙ', INK), (150, '=', INK), (225, 'xⁿeˣ', GREEN), (290, '−', INK), (345, 'n', ORANGE), (430, 'Iₙ₋₁', BLUE)):
        s.text(x, 60, t, size=30, color=c, weight='700')
    for x, c, a, b in ((225, GREEN, 'finished:', 'nothing left to integrate'), (345, ORANGE, 'a number', 'in front'), (450, BLUE, 'the same integral,', 'one power smaller')):
        if x == 225:
            s.line(x, 72, 190, 108, color=c)
            x = 170
        elif x == 345:
            s.line(x, 72, 335, 108, color=c)
            x = 320
        else:
            s.line(430, 72, 455, 108, color=c)
        s.text(x, 126, a, size=13, color=c, weight='600')
        s.text(x, 144, b, size=13, color=c, weight='600')
    s.save('reduc-parts.svg', OUT)

    s = Svg(480, 310, 'Four curves, four smaller areas')
    p = Plot(s, (40, 20, 250, 260), (0, 1.05), (0, 2.9), (.5, 1), (1, 2))
    for n, c, lab in ((0, BLUE, 'eˣ: 1.718'), (1, GREEN, 'xeˣ: 1'), (2, ORANGE, 'x²eˣ: 0.718'), (3, RED, 'x³eˣ: 0.563')):
        p.curve(lambda x: x ** n * exp(x), 0, 1, c)
        s.line(325, 80 + 32 * n, 350, 80 + 32 * n, color=c, width=3)
        s.text(358, 85 + 32 * n, lab, size=14, color=c, anchor='start', weight='700')
    s.text(325, 52, 'curve: area under it', size=13, color=GREY, anchor='start')
    s.save('reduc-ex3.svg', OUT)

    s = Svg(440, 220, 'sin²x + cos²x = 1')
    s.path('M 50 180 L 280 180 L 280 40 Z', INK, width=2.4, fill='#eff6ff')
    s.rect(264, 164, 16, 16, 'none', stroke=INK, width=1.4)
    s.text(110, 170, 'x', size=15, color=ORANGE, weight='700')
    s.text(155, 98, '1', size=17, weight='700')
    s.text(290, 116, 'sin x', size=15, color=BLUE, anchor='start', weight='700')
    s.text(165, 204, 'cos x', size=15, color=GREEN, weight='700')
    s.text(345, 60, 'cos²x = 1 − sin²x', size=14, weight='700')
    s.save('reduc-pyth.svg', OUT)

    s = Svg(600, 190, 'Moving Iₙ to the left')
    for y, a, b, c in ((50, 'Iₙ', 'finished part + (n − 1)Iₙ₋₂ − (n − 1)Iₙ', BLUE), (140, 'Iₙ + (n − 1)Iₙ = nIₙ', 'finished part + (n − 1)Iₙ₋₂', GREEN)):
        s.rect(15, y - 25, 185, 42, '#dbeafe' if c == BLUE else '#d1fae5', stroke=c)
        s.text(107, y + 2, a, size=14.5, weight='700')
        s.text(222, y + 2, '=', size=18, weight='700')
        s.rect(245, y - 25, 340, 42, '#dbeafe' if c == BLUE else '#d1fae5', stroke=c)
        s.text(415, y + 2, b, size=14.5, weight='700')
    s.text(300, 98, '↓  add (n − 1)Iₙ to both sides  ↓', size=13.5, color=ORANGE, weight='700')
    s.save('reduc-balance.svg', OUT)

    s = Svg(790, 230, 'Even and odd land on different grounds')
    stairs(s, 15, 40, ('I₆', 'I₄', 'I₂', 'I₀'), BLUE, 'π/2')
    stairs(s, 440, 82, ('I₅', 'I₃', 'I₁'), ORANGE, '1')
    s.text(15, 22, 'even powers', size=14, anchor='start', weight='700', color=BLUE)
    s.text(440, 22, 'odd powers', size=14, anchor='start', weight='700', color=ORANGE)
    s.save('reduc-two-stairs.svg', OUT)

    half = ((PI / 4, 'π/4'), (PI / 2, 'π/2'))
    for name, f, lab, x, title in (('reduc-ex5', lambda x: sin(x) ** 5, '8/15', 1.22, 'y = sin⁵x'), ('reduc-ex6', lambda x: cos(x) ** 6, '5π/32', .28, 'y = cos⁶x')):
        s = Svg(400, 260, title)
        p = Plot(s, (40, 35, 320, 190), (0, 1.7), (0, 1.1), half, (.5, 1), name=title)
        p.shade(f, 0, PI / 2), p.curve(f, 0, PI / 2), p.text(x, .28, lab, BLUE, 16)
        s.save(name + '.svg', OUT)

    s = Svg(440, 270, 'Powers of tan x')
    p = Plot(s, (40, 20, 250, 220), (0, .85), (0, 1.1), ((PI / 8, 'π/8'), (PI / 4, 'π/4')), (.5, 1))
    for n, c, y, lab in ((2, BLUE, 80, 'tan²x: 0.215'), (4, ORANGE, 112, 'tan⁴x: 0.119')):
        p.shade(lambda x: tan(x) ** n, 0, PI / 4, c), p.curve(lambda x: tan(x) ** n, 0, PI / 4, c)
        s.text(310, y, lab, size=14, color=c, anchor='start', weight='700')
    s.save('reduc-ex7.svg', OUT)


if __name__ == '__main__':
    check()
    draw_curves()
    draw_subst()
    draw_reduc()
    print('calculus 100: every derivative, turning point and integral checks')
