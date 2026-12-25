"""Check every number and mark in the three GEG 128 mock exams, then draw their pictures.

    python3 scripts/diagrams/geg128_mocks.py

Run from the vault root. Papers: old-unilag-systems-engineering/100l/geg-128-mock-exam-1.md to -3.md. Every answer is
worked out numerically here, then looked for in the solution. Output: mathematics/images/geg128-*.svg.
"""
import math
import os
import sys
from fractions import Fraction as F

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ssg141_mocks as base  # noqa: E402
from calculus_100 import (BLUE, E, GREEN, GREY, INK, ORANGE, OUT, PI, RED, Plot, antiderivative, area, cos, d1, exp, ln,  # noqa: E402
                          near, sin, sqrt)
from integrals_100 import STEEL, centroid, dash, dim, mean, second_moment  # noqa: E402
from mth102_mocks import rules  # noqa: E402
from ssg141_mocks import has  # noqa: E402
from svgkit import Svg  # noqa: E402

atan = math.atan
TOPICS = ('01-integration-by-parts', '02-partial-fractions', '03-calculus-2/03-applications', '04-change-of-variables',
          '05-improper', '06-reduction', '07-mean-value', '01-riemann', '02-quadrature', 'statics/07')


def paper(n):
    return base.paper(n, 'geg-128', TOPICS)


def length(f, a, b):
    return area(lambda x: sqrt(1 + d1(f, x) ** 2), a, b, 4000)


def riemann(f, a, b, n):
    """Right-hand rectangles, in exact fractions."""
    w = F(b - a, n)
    return sum(f(a + k * w) * w for k in range(1, n + 1))


def mock1():
    p = paper(1)
    assert all(riemann(lambda x: 3 * x, 0, 2, n) == 6 * (1 + F(1, n)) for n in (1, 2, 7, 50))
    has(p['1a'], '6')
    near(area(lambda x: x * x + 4 / x ** 2, 1, 3), 34 / 3)
    near(d1(lambda x: area(sin, 0, x ** 3, 3000), .9), 3 * .81 * sin(.729))
    has(p['1b'], r'\frac{34}{3}', '(2x + 5)^3', r'3x^2\sin(x^3)')
    near(area(lambda t: 6 * t + 2, 1, 3), 28), has(p['1c'], '28')
    v = 4 * ln(4) - 4
    near(area(lambda x: ln(x) / sqrt(x), 1, 4), v), has(p['2a'], r'4\ln 4 - 4', f'{v:.3f}')
    antiderivative(lambda x: 3 * ln(abs(x + 2)) + 4 * ln(abs(x - 3)), lambda x: (7 * x - 1) / ((x + 2) * (x - 3)), (.3, 2, 5))
    has(p['2b'], r'3\ln|x + 2| + 4\ln|x - 3| + C')
    near(area(lambda x: x / (x * x + 1) ** 2, 0, 1), .25), has(p['2c'], r'\frac14')
    near(area(lambda u: 3 * exp(-3 * u), 0, 30, 100000), 1)            # x = eᵘ
    antiderivative(lambda x: ln(x - 2), lambda x: 1 / (x - 2), (3, 5, 9))
    near(area(lambda u: 3 * u, 0, 2), 6)                                # x = u³
    has(p['3a'], '1', 'diverges', '6')
    v = 2 - 5 / E
    near(area(lambda x: x * x * exp(-x), 0, 1), v), near(area(lambda x: x * exp(-x), 0, 1), 1 - 2 / E)
    has(p['3b'], r'2 - \dfrac5e', f'{v:.3f}')
    near(area(lambda x: 4 * x - x * x, 0, 4), 32 / 3), has(p['4a'], r'\frac{32}{3}')
    v = PI * area(lambda x: (x * x + 1) ** 2, 0, 1)
    near(v, 28 * PI / 15), has(p['4b'], r'\frac{28\pi}{15}', f'{v:.2f}')
    near(length(lambda x: (x * x + 2) ** 1.5 / 3, 0, 3), 12, 1e-4), has(p['4c'], '12')
    f = lambda x: x * x - 2 * x + 3  # noqa: E731
    near(mean(f, 0, 3), 3), near(f(0), 3), near(f(2), 3), has(p['5a'], '3', 'c = 0', 'c = 2')
    has(p['5b'], *[f'{v:.0f}' for v in rules([0, 4, 7, 9, 8, 5, 0], 10)], 'Too small')
    f = lambda x: 10 / (1 + x * x)  # noqa: E731
    assert (f(1), f(2)) == (5, 2) and f'{area(f, 1, 2):.2f}' == '3.22'
    has(p['5c'], '2', '5')
    near(second_moment([(7, -2.5, 2.5)], 0), 7 * 5 ** 3 / 12), has(p['6a'], r'\frac{bh^3}{12}')
    tube = lambda y: second_moment([(80, 0, 120)], y) - second_moment([(60, 20, 100)], y)  # noqa: E731
    Ic, Ib = tube(60), tube(0)
    near(Ic, 8960000), near(Ib, 26240000)
    has(p['6b'], '8960000', '26240000', f'{sqrt(Ic / 4800):.1f}')


def mock2():
    p = paper(2)
    assert all(riemann(lambda x: 6 * x * x, 0, 1, n) == (1 + F(1, n)) * (2 + F(1, n)) for n in (1, 2, 7, 50))
    has(p['1a'], '2')
    f = lambda x: 3.5 if x < 2 else 5 / 3  # noqa: E731
    near(area(f, 0, 2 - 1e-9), 7), near(area(f, 2, 5), 5), near(area(lambda x: 2 * f(x) + 3, 0, 5), 39, 1e-3)
    has(p['1b'], '5', '39', '-5')
    G = lambda x: area(lambda t: t * t - 4 * t + 3, 0, x, 3000)  # noqa: E731
    near(G(1), 4 / 3)
    assert G(1) > max(G(.8), G(1.2)) and G(3) < min(G(2.8), G(3.2))
    has(p['1c'], 'x = 1', 'x = 3', r'\frac43')
    v = 2 + 4 * ln(2)
    near(area(lambda x: (2 * x * x + 3 * x + 5) / (x + 1), 0, 1), v), has(p['2a'], r'2 + 4\ln 2', f'{v:.3f}')
    near(area(lambda x: x * x * sin(x), 0, PI / 2), PI - 2), has(p['2b'], r'\pi - 2', f'{PI - 2:.3f}')
    near(area(lambda x: cos(x) / (1 + sin(x)), 0, PI / 2), ln(2)), has(p['2c'], r'\ln 2', f'{ln(2):.3f}')
    near(area(lambda x: 1 / sqrt(16 - x * x), 0, 2), PI / 6), has(p['3a'], r'\frac{\pi}{6}')
    near(area(lambda x: 1 / (1 + sin(x)), 0, PI / 2), 1), has(p['3b'], '1')
    near(area(lambda x: x * exp(-x * x), 0, 9), .5), antiderivative(lambda x: -ln(3 - x), lambda x: 1 / (3 - x))
    has(p['3c'], r'\frac12', 'diverges')
    I = [area(lambda x: sin(x) ** n, 0, PI / 2) for n in range(9)]
    for n in range(2, 9):
        near(I[n], (n - 1) / n * I[n - 2])
    near(I[4], 3 * PI / 16), near(I[6], 5 * PI / 32)
    near(area(lambda x: sin(x) ** 4 * cos(x) ** 2, 0, PI / 2), PI / 32), has(p['4a'], r'\frac{\pi}{32}')
    c2 = area(lambda x: x ** 3, 0, 2) / area(lambda x: x, 0, 2)
    near(c2, 2), near(mean(lambda x: x * x, 0, 2), 4 / 3), has(p['4b'], r'\sqrt2', f'{sqrt(c2):.3f}')
    near(area(lambda x: abs(4 * x - x ** 3), -2, 2), 8), has(p['5a'], '8')
    v = 2 * PI * area(lambda x: x * (4 * x - x * x), 0, 4)
    near(v, 128 * PI / 3), has(p['5b'], r'\frac{128\pi}{3}', f'{v:.1f}')
    v = length(math.cosh, -ln(3), ln(3))
    near(v, 8 / 3, 1e-4), has(p['5c'], r'\frac83', f'{v:.2f}')
    assert f'{2 * ln(3):.2f}' == '2.20'
    g = .5 / sqrt(3)
    T, G2 = (1 + E) / 2, (exp(.5 - g) + exp(.5 + g)) / 2
    assert (f'{.5 - g:.5f}', f'{.5 + g:.5f}', f'{exp(.5 - g):.4f}', f'{exp(.5 + g):.4f}') == ('0.21132', '0.78868', '1.2353', '2.2005')
    t, q, true = (round(v, 4) for v in (T, G2, E - 1))
    has(p['6a'], f'{t:.4f}', f'{q:.4f}', f'{t - true:.4f}', f'{true - q:.4f}')
    tri = lambda axis: area(lambda y: 120 * (1 - y / 90) * (y - axis) ** 2, 0, 90)  # noqa: E731
    near(tri(30), 2430000), near(tri(0), 7290000), has(p['6b'], '2430000', '7290000', f'{sqrt(tri(30) / 5400):.1f}')
    rod = area(lambda x: 4 / 1.5 * x * x, 0, 1.5)
    near(rod, 3), has(p['6c'], '3', f'{sqrt(rod / 4):.3f}')


def mock3():
    p = paper(3)
    f = lambda x: 16 - x * x  # noqa: E731
    near(area(f, 0, 4), 128 / 3)
    has(p['1a'], sum(map(f, range(4))), sum(map(f, range(1, 5))), r'\frac{128}{3}', '42.67')
    near(area(lambda x: 2 * x - 4, 0, 3), -3), near(area(lambda x: abs(2 * x - 4), 0, 3), 5), has(p['1b'], '-3', '5')
    near(area(lambda x: 3 * x * x + 2, 1, 2), 9), near(area(lambda x: 3 * x * x + 2, 0, 1.7), 1.7 ** 3 + 3.4)
    has(p['1c'], 'f(x) = 3x^2 + 2', '9')
    antiderivative(lambda x: 2 * ln(x + 1) + ln(x * x + 1) / 2 + atan(x), lambda x: (3 * x * x + 2 * x + 3) / ((x + 1) * (x * x + 1)))
    has(p['2a'], r'2\ln|x + 1| + \tfrac12\ln(x^2 + 1) + \tan^{-1}x + C')
    v = PI / 4 - ln(2) / 2
    near(area(atan, 0, 1), v), has(p['2b'], r'\frac{\pi}{4} - \frac12\ln 2', f'{v:.3f}')
    near(area(lambda x: exp(x) / (1 + exp(x)), 0, ln(3)), ln(2)), has(p['2c'], r'\ln 2', f'{ln(2):.3f}')
    v = 2 * ln(1.5)
    near(area(lambda x: 1 / (sqrt(x) * (1 + sqrt(x))), 1, 4), v), has(p['3a'], r'2\ln\frac32', f'{v:.3f}')
    near(area(lambda u: exp(-u), 0, 40, 100000), 1), has(p['3b'], r'\pi', 'diverges')            # x = eᵘ
    v = area(lambda u: 1 / (exp(2 * u) + 1), 0, 30, 100000)                                        # x = eᵘ
    near(v, ln(2) / 2)
    assert v < .5
    has(p['3c'], r'\frac12\ln 2', f'{v:.3f}', 'converges')
    J = [area(lambda x: x * ln(x) ** n, 1, E) for n in range(5)]
    for n in range(1, 5):
        near(J[n], E * E / 2 - n / 2 * J[n - 1])
    near(J[1], (E * E + 1) / 4), near(J[2], (E * E - 1) / 4), has(p['4a'], r'\dfrac{e^2 - 1}{4}', f'{J[2]:.3f}')
    near(area(lambda x: sin(x) ** 11, 0, PI / 2), 256 / 693), near(area(lambda x: sin(x) ** 4, 0, PI), 3 * PI / 8)
    has(p['4b'], r'\frac{256}{693}', r'\dfrac{3\pi}{8}')
    near(mean(sqrt, 0, 9), 2, 1e-4), has(p['4c'], '2', 'c = 4')
    near(area(lambda x: sqrt(x) - x / 2, 0, 4), 4 / 3, 1e-4), has(p['5a'], r'\frac43')
    v = PI * area(lambda x: x - x * x / 4, 0, 4)
    near(v, 8 * PI / 3), has(p['5b'], r'\frac{8\pi}{3}', f'{v:.2f}')
    v = length(lambda x: x ** 3 / 6 + 1 / (2 * x), 1, 2)
    near(v, 17 / 12), has(p['5c'], r'\frac{17}{12}', f'{v:.3f}')
    ys = [0, .0625, .2474, .5333, .8415]
    assert ys == [round(sin((k / 4) ** 2), 4) for k in range(5)] and f'{area(lambda x: sin(x * x), 0, 1):.4f}' == '0.3103'
    r = [round(v, 4) for v in rules(ys, .25)]
    has(p['6a'], *[f'{v:.4f}' for v in r], *[f'{abs(v - .3103) / .3103 * 100:.1f}\\%' for v in r])
    u = [(10, 0, 2), (2, 2, 12)]
    y, a = centroid(u)
    I = second_moment(u, y)
    near(y, 4), has(p['6b'], f'{y:.0f}', f'{I:.1f}', f'{sqrt(I / a):.2f}')


# ------------------------------------------------------------------ pictures
def between(p, top, bottom, a, b, color=BLUE):
    xs = [a + (b - a) * k / 150 for k in range(151)]
    pts = [(x, top(x)) for x in xs] + [(x, bottom(x)) for x in reversed(xs)]
    p.s.add('<path d="M ' + ' L '.join('%.1f %.1f' % p.P(*q) for q in pts) + f' Z" fill="{color}" fill-opacity="0.3"/>')


def draw():
    s = Svg(420, 320, 'Between y = 6x − x² and y = 2x')
    p = Plot(s, (40, 20, 340, 265), (0, 6.3), (0, 10), (2, 4, 6), (2, 4, 6, 8))
    f, g = lambda x: 6 * x - x * x, lambda x: 2 * x
    between(p, f, g, 0, 4), p.curve(f), p.curve(g, color=GREEN), p.dot(4, 8, '(4, 8)', dx=12, dy=5), p.dot(0, 0)
    p.text(2.05, 5.9, 'area 32/3', BLUE, 14)
    s.save('geg128-m1-area.svg', OUT)

    s = Svg(420, 300, 'The average height of y = x² − 2x + 3')
    p = Plot(s, (40, 20, 340, 240), (0, 3.4), (0, 6.6), (1, 2, 3), (1, 2, 3, 4, 5, 6))
    f = lambda x: x * x - 2 * x + 3  # noqa: E731
    p.shade(f, 0, 3), p.curve(f, 0, 3), p.seg(0, 3, 3, 3, RED), p.dot(0, 3, 'c = 0', dx=8, dy=-10), p.dot(2, 3, 'c = 2', dx=-8, dy=-10, anchor='end')
    p.text(3.05, 2.75, 'average', RED, 13)
    s.save('geg128-m1-average.svg', OUT)

    s = Svg(440, 310, 'A hollow steel tube')
    s.rect(60, 20, 176, 264, STEEL, stroke=BLUE, width=2), s.rect(82, 64, 132, 176, '#ffffff', stroke=BLUE, width=2)
    dash(s, 40, 256, 152, 'centre')
    dim(s, 350, 20, 284, '120 mm')
    s.text(148, 90, 'hole:', size=13, weight='600'), s.text(148, 108, '60 mm × 80 mm', size=13, weight='600')
    s.text(148, 302, '80 mm', size=13.5, weight='700')
    s.save('geg128-m1-tube.svg', OUT)

    s = Svg(420, 340, 'Two equal pieces between y = x³ and y = 4x')
    p = Plot(s, (25, 15, 360, 305), (-2.7, 2.7), (-9.5, 9.5), (-2, -1, 1, 2), (-8, -4, 4, 8))
    f, g = lambda x: x ** 3, lambda x: 4 * x
    between(p, g, f, 0, 2), between(p, f, g, -2, 0, ORANGE), p.curve(f), p.curve(g, color=GREEN)
    p.dot(2, 8, '(2, 8)', dx=-10, dy=0, anchor='end'), p.dot(-2, -8, '(−2, −8)', dx=11, dy=6), p.dot(0, 0)
    p.text(.75, 5.2, 'area 4', BLUE, 14), p.text(-.75, -5.6, 'area 4', ORANGE, 14)
    s.save('geg128-m2-leaves.svg', OUT)

    s = Svg(440, 270, 'A hanging rope')
    p = Plot(s, (30, 20, 370, 215), (-1.5, 1.5), (0, 2), (-1, 1), (1,))
    k = ln(3)
    p.seg(-k, 0, -k, 5 / 3, INK, None, 5), p.seg(k, 0, k, 5 / 3, INK, None, 5), p.curve(math.cosh, -k, k, ORANGE, 3.2)
    p.dot(-k, 5 / 3), p.dot(k, 5 / 3), p.text(.45, 1.3, 'length 8/3', ORANGE, 14)
    s.save('geg128-m2-rope.svg', OUT)

    s = Svg(460, 280, 'The centroid of a triangle')
    s.path('M 40 235 L 320 235 L 180 25 Z', BLUE, fill=STEEL, width=2)
    dash(s, 30, 335, 165, 'centroid')
    dim(s, 212, 165, 235, '30 mm'), s.line(180, 25, 180, 235, color=GREY, width=1.4, dash='4 4')
    s.text(172, 130, '90 mm', size=13.5, anchor='end', weight='700'), s.text(180, 257, '120 mm', size=13.5, weight='700')
    s.save('geg128-m2-triangle.svg', OUT)

    s = Svg(680, 300, 'Rectangles above and below y = 16 − x²')
    f = lambda x: 16 - x * x  # noqa: E731
    for left, shift, col, name in ((40, 0, ORANGE, 'left edges: 50'), (380, 1, GREEN, 'right edges: 34')):
        p = Plot(s, (left, 35, 250, 230), (0, 4.4), (0, 17), (1, 2, 3, 4), (4, 8, 12, 16), name=name)
        for k in range(4):
            x, y = p.P(k, f(k + shift))
            x2, y0 = p.P(k + 1, 0)
            if y0 > y:
                s.rect(x, y, x2 - x, y0 - y, col, stroke=col, width=1.4, opacity=.35)
        p.curve(f, 0, 4)
    s.save('geg128-m3-sums.svg', OUT)

    s = Svg(520, 260, 'The endless trumpet')
    p = Plot(s, (30, 20, 440, 215), (0, 9), (-1.2, 1.2), (1, 3, 5, 7), (1,))
    between(p, lambda x: 1 / x, lambda x: -1 / x, 1, 9), p.curve(lambda x: 1 / x, 1, 9), p.curve(lambda x: -1 / x, 1, 9)
    x, y = p.P(1, 0)
    s.add(f'<ellipse cx="{x:.1f}" cy="{y:.1f}" rx="13" ry="{y - p.P(1, 1)[1]:.1f}" fill="{STEEL}" stroke="{BLUE}" stroke-width="2.4"/>')
    p.text(4.6, .55, 'y = 1/x, spun round: volume π', BLUE, 14)
    s.save('geg128-m3-trumpet.svg', OUT)

    s = Svg(420, 270, 'Between y = √x and y = x/2')
    p = Plot(s, (40, 20, 340, 215), (0, 5), (0, 2.5), (1, 2, 3, 4), (1, 2))
    f, g = lambda x: sqrt(max(x, 0)), lambda x: x / 2
    between(p, f, g, 0, 4), p.curve(f), p.curve(g, color=GREEN), p.dot(4, 2, '(4, 2)', dx=2, dy=22), p.dot(0, 0)
    p.text(3.3, .75, 'shaded area: 4/3', BLUE, 14)
    s.save('geg128-m3-area.svg', OUT)

    s = Svg(460, 310, 'The centroid of a gutter')
    Y = lambda y: 275 - 21 * y  # noqa: E731
    for x, y, w, h in ((60, 2, 210, 2), (60, 12, 21, 10), (249, 12, 21, 10)):
        s.rect(x, Y(y), w, 21 * h, STEEL, stroke=BLUE, width=2)
    dash(s, 40, 290, Y(4), 'centroid: 4 cm')
    s.line(40, Y(0), 290, Y(0), width=1.4), s.text(298, Y(0) + 5, 'measure from here: 0', size=13, anchor='start')
    s.text(165, Y(1) + 5, 'floor: 10 cm × 2 cm', size=13, weight='600'), s.text(165, Y(8), 'walls: 1 cm × 10 cm', size=13, weight='600')
    s.save('geg128-m3-gutter.svg', OUT)


if __name__ == '__main__':
    mock1()
    mock2()
    mock3()
    draw()
    print(f'GEG 128 mocks: marks add up, {base.FOUND} answers found, every topic in every paper')
