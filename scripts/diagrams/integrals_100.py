"""Check the numbers in three 100-level lessons, then draw their pictures.

    python3 scripts/diagrams/integrals_100.py

Run from the vault root. Lessons: improper integrals and mean value theorems for integrals (Calculus 2), and moments of
inertia (statics). Areas, averages and second moments are worked out numerically here, so no answer is taken on trust.
Output: mathematics/images/improp-*.svg, mvt-*.svg and inertia-*.svg.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from calculus_100 import (BLUE, E, GREEN, GREY, INK, ORANGE, OUT, PI, RED, Plot, antiderivative, area, cos, d1, exp,  # noqa: E402
                          ln, near, sin, sqrt)
from svgkit import GRID, Svg  # noqa: E402


def mean(f, a, b):
    return area(f, a, b) / (b - a)


def second_moment(rects, axis, n=20000):
    """rects: (width, bottom, top). Adds up y² dA strip by strip."""
    return sum(w * area(lambda y: (y - axis) ** 2, lo, hi, n) for w, lo, hi in rects)


def centroid(rects):
    A = sum(w * (hi - lo) for w, lo, hi in rects)
    return sum(w * (hi - lo) * (hi + lo) / 2 for w, lo, hi in rects) / A, A


def disc(r, axis):
    return area(lambda y: 2 * sqrt(r * r - y * y) * (y - axis) ** 2, -r, r)


def check():
    # improper integrals
    near(sum(.5 ** k for k in range(1, 60)), 1)
    for b, s, t in ((10, .9, 2.30), (100, .99, 4.61), (1000, .999, 6.91)):
        near(1 - 1 / b, s), near(ln(b), t, 2e-3)
        near(area(lambda u: exp(-u), 0, ln(b)), 1 - 1 / b)      # 1/x² with x = eᵘ
    for p in (2, 3, 1.5):
        near(area(lambda u: exp((1 - p) * u), 0, 60, 200000), 1 / (p - 1), 1e-4)
    near(area(lambda x: exp(-2 * x), 0, 30, 100000), .5)
    near(area(lambda x: x * exp(-x), 0, 40, 100000), 1)
    near(20 * exp(-20), 20 * 2e-9, .05)
    near(2 * math.atan(1e9), PI)
    near(area(lambda u: 2.0, 0, 1), 2)                            # 1/√x with x = u²
    antiderivative(lambda x: 2 * sqrt(x), lambda x: 1 / sqrt(x)), antiderivative(lambda x: -1 / x, lambda x: x ** -2)
    antiderivative(math.atan, lambda x: 1 / (1 + x * x))
    antiderivative(lambda x: ln(ln(x)), lambda x: 1 / (x * ln(x)), (2, 3, 5))
    assert (f'{1 / E:.3f}', f'{area(lambda x: exp(-x * x), 1, 9, 50000):.3f}') == ('0.368', '0.139')
    near(-1 / 3 - 1, -4 / 3)
    # mean value theorems
    near(mean(lambda x: x * x, 0, 3), 3)
    T = lambda t: 25 + 9 * sin(PI * t / 12)  # noqa: E731
    near(mean(T, 0, 12), 25 + 18 / PI)
    assert f'{25 + 18 / PI:.1f}' == '30.7'
    f = lambda x: 6 * x - x * x  # noqa: E731
    near(mean(f, 0, 6), 6), near(f(3 + sqrt(3)), 6), near(f(3 - sqrt(3)), 6)
    assert (f'{3 - sqrt(3):.2f}', f'{3 + sqrt(3):.2f}') == ('1.27', '4.73')
    assert f'{area(lambda x: sqrt(1 + x ** 3), 0, 2):.2f}' == '3.24'
    near(d1(lambda x: area(lambda t: sqrt(t ** 4 + 5), 1, x, 2000), 1.7), sqrt(1.7 ** 4 + 5))
    near(d1(lambda x: area(cos, 0, x * x, 2000), 1.1), 2.2 * cos(1.21))
    near(area(lambda x: x ** 3, 0, 1) / area(lambda x: x * x, 0, 1), .75)
    near(mean(lambda x: 3 * x * x, 1, 3), 13), near(mean(lambda x: 2 * x + 1, 1, 7), 2 * 4 + 1)
    near(mean(sin, 0, PI), .637, 1e-3)
    near(d1(lambda x: area(lambda t: exp(t * t), 0, 3 * x, 4000), .4), 3 * exp(9 * .16), 1e-4)
    # moments of inertia
    near(second_moment([(30, -1.5, 1.5)], 0), 67.5), near(second_moment([(3, -15, 15)], 0), 6750)
    near(second_moment([(4, 0, 6)], 3), 4 * 6 ** 3 / 12), near(second_moment([(4, 0, 6)], 0), 288)
    tri = lambda axis: area(lambda y: 6 * (1 - y / 9) * (y - axis) ** 2, 0, 9)  # noqa: E731
    near(tri(3), 6 * 9 ** 3 / 36), near(tri(0), 6 * 9 ** 3 / 12)
    near(disc(2, 0), 4 * PI), near(disc(2, -2), 20 * PI)
    assert f'{20 * PI:.1f}' == '62.8'
    I = second_moment([(100, -100, -90), (10, -90, 90), (100, 90, 100)], 0)
    near(I, 22926667), near(100 * 200 ** 3 / 12, 66666667), near(90 * 180 ** 3 / 12, 43740000)
    assert (round(3800 / 20000, 2), round(I / 66666667, 2), f'{sqrt(I / 3800):.1f}') == (.19, .34, '77.7')
    tee = [(20, 0, 60), (60, 60, 80)]
    near(centroid(tee)[0], 50), near(second_moment(tee, 50), 1360000)
    near(second_moment(tee[:1], 50), 840000), near(second_moment(tee[1:], 50), 520000)
    assert f'{sqrt(75):.2f}' == '8.66'
    near(area(lambda x: 3 * x * x, 0, 2), 8), near(area(lambda x: 3 * x * x, -1, 1), 6 * 4 / 12)
    assert f'{sqrt(8 / 6):.2f}' == '1.15'
    near(2 * 10 * .09, 1.8), near(2 * 10 * .81, 16.2)
    near(sqrt(disc(4, 0) / (16 * PI)), 2), near(200 + 50 * 96, 5000)
    tube = second_moment([(60, -30, 30)], 0) - second_moment([(40, -20, 20)], 0)
    near(tube, 866667)
    assert f'{sqrt(tube / 2000):.1f}' == '20.8'


# ------------------------------------------------------------------ pictures
def simple(name, title, f, xr, yr, xt, yt, a, b, lab, at, curve=None, size=(440, 260)):
    s = Svg(*size, title)
    p = Plot(s, (40, 20, size[0] - 75, size[1] - 50), xr, yr, xt, yt)
    p.shade(f, a, b), p.curve(f, *(curve or ())), p.text(*at, lab, BLUE, 15)
    s.save(name + '.svg', OUT)


def draw_improper():
    s = Svg(560, 170, 'Half, then half of what is left, and so on')
    x, w = 20.0, 520.0
    for k in range(1, 9):
        w /= 2
        s.rect(x, 40, w, 80, (ORANGE, '#f59e0b', '#fbbf24', '#fcd34d')[(k - 1) % 4], stroke='#ffffff', width=1.5)
        if k < 5:
            s.text(x + w / 2, 86, f'1/{2 ** k}', size=16 if k < 4 else 12, weight='700')
        x += w
    s.rect(20, 40, 520, 80, 'none', stroke=INK, width=2)
    s.text(280, 150, 'one whole loaf, however long you go on', size=14, weight='600')
    s.save('improp-bread.svg', OUT)

    simple('improp-ex1', 'y = 1/x² from 1 onwards', lambda x: x ** -2 if x > .3 else 99, (0, 8), (0, 1.6), (1, 2, 4, 6), (.5, 1), 1, 8, 'total area 1', (3.2, .35))
    s = Svg(480, 290, 'Area so far, as the stopping point moves')
    p = Plot(s, (45, 20, 380, 220), (1, 100), (0, 5), (1, 25, 50, 75, 100), (1, 2, 3, 4), xlab='b')
    p.curve(ln, color=RED), p.curve(lambda b: 1 - 1 / b)
    p.text(55, 4.4, 'area under 1/x: keeps climbing', RED), p.text(60, 1.25, 'area under 1/x²: settles at 1', BLUE)
    s.save('improp-ex2.svg', OUT)
    simple('improp-ex3', 'y = e^(−2x)', lambda x: exp(-2 * x), (0, 3), (0, 1.1), (1, 2), (.5, 1), 0, 3, 'area ½', (.7, .5))
    simple('improp-ex4', 'y = xe^(−x)', lambda x: x * exp(-x), (0, 8), (0, .45), (1, 2, 4, 6), (.2, .4), 0, 8, 'area 1', (1.6, .13))
    s = Svg(520, 250, 'y = 1/(1 + x²)')
    p = Plot(s, (25, 20, 465, 195), (-6, 6), (0, 1.15), (-4, -2, 2, 4), (1,))
    f = lambda x: 1 / (1 + x * x)  # noqa: E731
    p.shade(f, -6, 0, ORANGE), p.shade(f, 0, 6), p.curve(f)
    p.text(-.75, .22, 'π/2', ORANGE, 16), p.text(.75, .22, 'π/2', BLUE, 16)
    s.save('improp-ex5.svg', OUT)
    s = Svg(400, 300, 'y = 1/√x from 0 to 1')
    p = Plot(s, (40, 20, 320, 240), (0, 1.5), (0, 6), (.5, 1), (2, 4))
    f = lambda x: 1 / sqrt(x) if x > 0 else 99  # noqa: E731
    p.shade(lambda x: min(6, f(x)), 0, 1), p.curve(f), p.text(.5, .7, 'area 2', BLUE, 15)
    p.text(.22, 5.2, '↑ goes up forever', GREY, 12.5, 'start')
    s.save('improp-ex6.svg', OUT)
    s = Svg(440, 290, 'y = 1/x² has a break at 0')
    p = Plot(s, (25, 20, 380, 235), (-1.6, 1.6), (0, 12), (-1, 1), (4, 8))
    f = lambda x: x ** -2 if abs(x) > .01 else 99  # noqa: E731
    p.shade(lambda x: min(12, f(x)), -1, 0, RED, .2), p.shade(lambda x: min(12, f(x)), 0, 1, RED, .2)
    p.curve(f), p.seg(0, 0, 0, 12, RED), p.text(.95, 6, 'break at x = 0', RED)
    s.save('improp-ex7.svg', OUT)
    s = Svg(440, 270, 'One curve under another')
    p = Plot(s, (40, 20, 365, 205), (0, 4), (0, 1.1), (1, 2, 3), (.5, 1))
    a, b = lambda x: exp(-x), lambda x: exp(-x * x)  # noqa: E731
    p.shade(a, 1, 4), p.shade(b, 1, 4, ORANGE, .6), p.curve(a), p.curve(b, color=ORANGE)
    p.text(2.2, .32, 'e^(−x): area 0.368', BLUE, anchor='start'), p.text(.12, .12, 'e^(−x²)', ORANGE, anchor='start')
    s.save('improp-ex8.svg', OUT)


def draw_mvt():
    s = Svg(620, 230, 'A heap, and the same amount spread flat')
    f = lambda x: 5.4 * sin(PI * x / 6) ** 2 + .3  # noqa: E731
    m = mean(f, 0, 6)
    for x0, g, lab in ((20, f, 'a heap'), (330, lambda x: m, 'shaken flat: the average height')):
        p = Plot(s, (x0, 40, 250, 160), (0, 6), (0, 6.2), name=lab)
        p.shade(g, 0, 6, ORANGE, .45), p.curve(g, color=ORANGE)
    s.save('mvt-garri.svg', OUT)

    s = Svg(420, 310, 'The average of x² on [0, 3] is 3')
    p = Plot(s, (35, 20, 340, 255), (0, 3.4), (0, 10), (1, 2, 3), (3, 6, 9))
    q = lambda x: x * x  # noqa: E731
    p.shade(lambda x: 3, 0, 3, ORANGE, .3), p.shade(q, 0, 3), p.curve(q, 0, 3.15)
    p.seg(0, 3, 3, 3, ORANGE, None, 2.6), p.text(.75, 3.5, 'average height 3', ORANGE)
    s.save('mvt-ex1.svg', OUT)

    s = Svg(480, 270, 'Temperature from 6 a.m. to 6 p.m.')
    p = Plot(s, (45, 20, 395, 205), (0, 12), (22, 36), ((0, '6 a.m.'), (6, 'noon'), (12, '6 p.m.')), (25, 30, 35), xlab=' ')
    p.curve(lambda t: 25 + 9 * sin(PI * t / 12))
    p.seg(0, 25 + 18 / PI, 12, 25 + 18 / PI, ORANGE), p.text(6, 29.3, 'average 30.7 °C', ORANGE), p.text(6, 34.6, 'highest 34 °C', BLUE)
    s.save('mvt-ex2.svg', OUT)

    s = Svg(700, 230, 'Too short, too tall, and just right')
    f = lambda x: 3 + 1.6 * sin(1.5 * x + .3) + .25 * x  # noqa: E731
    ys = [f(4 * k / 400) for k in range(401)]
    for x0, h, lab, c in ((20, min(ys), 'lowest: too small', RED), (250, mean(f, 0, 4), 'average: just right', GREEN), (480, max(ys), 'highest: too big', ORANGE)):
        p = Plot(s, (x0, 40, 185, 160), (0, 4), (0, 5.6), name=lab)
        p.shade(lambda x: h, 0, 4, c, .3), p.seg(0, h, 4, h, c, None, 2), p.curve(f)
    s.save('mvt-why.svg', OUT)

    s = Svg(400, 300, 'x² meets its average at √3')
    p = Plot(s, (35, 20, 320, 245), (0, 3.2), (0, 10), (1, 2, 3), (3, 6, 9))
    p.curve(q, 0, 3), p.seg(0, 3, 3, 3, ORANGE), p.seg(sqrt(3), 0, sqrt(3), 3), p.dot(sqrt(3), 3, 'c = √3 ≈ 1.73', dx=12, dy=18)
    s.save('mvt-ex3.svg', OUT)

    s = Svg(460, 310, '6x − x² meets its average twice')
    p = Plot(s, (35, 20, 385, 255), (0, 6.4), (0, 10), (1, 2, 3, 4, 5, 6), (3, 6, 9))
    p.curve(lambda x: 6 * x - x * x, 0, 6), p.seg(0, 6, 6.4, 6, ORANGE)
    for c, l in ((3 - sqrt(3), '1.27'), (3 + sqrt(3), '4.73')):
        p.seg(c, 0, c, 6), p.dot(c, 6, 'c ≈ ' + l, dx=12 if c < 3 else -12, dy=20, anchor='start' if c < 3 else 'end')
    s.save('mvt-ex4.svg', OUT)

    s = Svg(400, 270, 'A step that skips its average')
    p = Plot(s, (35, 20, 325, 215), (0, 2.2), (0, 4), (1, 2), (1, 2, 3))
    p.seg(0, 1, 1, 1, BLUE, None, 3.5), p.seg(1, 3, 2, 3, BLUE, None, 3.5), p.seg(0, 2, 2, 2, ORANGE)
    s.circle(*p.P(1, 1), 5, '#ffffff', BLUE), s.circle(*p.P(1, 3), 5, BLUE)
    p.text(.5, 2.2, 'average 2: never reached', ORANGE, 12.5)
    s.save('mvt-jump.svg', OUT)

    s = Svg(400, 290, 'Between a small and a big rectangle')
    p = Plot(s, (35, 20, 320, 235), (0, 2.3), (0, 3.6), (1, 2), (1, 2, 3))
    g = lambda x: sqrt(1 + x ** 3)  # noqa: E731
    p.shade(lambda x: 3, 0, 2, ORANGE, .18), p.shade(g, 0, 2), p.shade(lambda x: 1, 0, 2, GREEN, .5), p.curve(g, 0, 2)
    p.text(1, .45, 'small: 2', INK), p.text(.7, 2.6, 'big: 6', ORANGE), p.text(1.62, 1.35, '3.24', BLUE)
    s.save('mvt-ex5.svg', OUT)

    s = Svg(460, 280, 'The extra strip when the end moves')
    p = Plot(s, (30, 20, 395, 215), (0, 6), (0, 5), ((1, 'a'), (4, 'x'), (4.4, '  x + h')))
    g = lambda x: 2 + .12 * x * x  # noqa: E731
    p.shade(g, 1, 4), p.shade(g, 4, 4.4, ORANGE, .7), p.curve(g), p.text(2.5, 1.2, 'area so far', BLUE, 15)
    p.text(4.55, 2.2, 'new strip:', ORANGE, 13, 'start'), p.text(4.55, 1.8, 'about f(x) × h', ORANGE, 13, 'start')
    s.save('mvt-strip.svg', OUT)


def dash(s, x1, x2, y, lab=None, color=RED):
    s.line(x1, y, x2, y, color=color, width=2, dash='7 5')
    if lab:
        s.text(x2 + 8, y + 5, lab, size=13, color=color, anchor='start', weight='700')


def dim(s, x, y1, y2, lab, color=INK):
    """An upright measuring line with its label on the right."""
    s.line(x, y1, x, y2, color=color, width=1.4)
    for y in (y1, y2):
        s.line(x - 5, y, x + 5, y, color=color, width=1.4)
    s.text(x + 9, (y1 + y2) / 2 + 5, lab, size=13.5, color=color, anchor='start', weight='700')


STEEL = '#bfdbfe'


def draw_inertia():
    s = Svg(560, 260, 'The same ruler, two ways')
    s.rect(30, 121, 210, 21, STEEL, stroke=BLUE, width=1.8)
    dash(s, 15, 255, 131.5)
    s.text(135, 100, 'flat: 30 mm × 3 mm', size=14, weight='700')
    s.rect(400, 26, 21, 210, STEEL, stroke=BLUE, width=1.8)
    dash(s, 340, 480, 131)
    dim(s, 445, 26, 131, '15 mm')
    s.text(375, 70, 'on its edge', size=14, anchor='end', weight='700')
    s.save('inertia-ruler.svg', OUT)

    s = Svg(420, 290, 'One thin strip of a rectangle')
    s.rect(90, 30, 170, 220, '#eff6ff', stroke=BLUE, width=2)
    s.rect(90, 78, 170, 14, ORANGE, opacity=0.75)
    dash(s, 70, 300, 140)
    s.text(175, 272, 'b', size=16, weight='700')
    dim(s, 62, 30, 250, '')
    s.text(48, 145, 'h', size=16, weight='700')
    dim(s, 280, 85, 140, 'y')
    s.text(175, 70, 'b wide, dy thick', size=13, color=ORANGE, weight='700')
    s.text(306, 145, 'the axis', size=13, color=RED, anchor='start', weight='700')
    s.save('inertia-strip.svg', OUT)

    s = Svg(600, 130, 'I for the ruler, flat and on its edge')
    for y, v, lab in ((30, 67.5, 'flat'), (80, 6750, 'on its edge')):
        s.text(100, y + 17, lab, size=14, anchor='end', weight='600')
        s.rect(112, y, v / 6750 * 400, 26, ORANGE if v < 100 else BLUE, opacity=0.8)
        s.text(120 + v / 6750 * 400, y + 18, f'{v:g} mm⁴', size=13.5, anchor='start', weight='700') if v < 100 else s.text(500, y + 18, '6750 mm⁴', size=13.5, anchor='end', color='#ffffff', weight='700')
    s.save('inertia-ruler-bars.svg', OUT)

    s = Svg(600, 210, 'Three common shapes and their centroid lines')
    s.rect(40, 30, 110, 140, STEEL, stroke=BLUE, width=2)
    s.path('M 230 170 L 370 170 L 280 30 Z', BLUE, width=2, fill=STEEL)
    s.circle(500, 100, 68, STEEL, BLUE)
    for x1, x2, y in ((25, 165, 100), (225, 380, 170 - 140 / 3), (420, 580, 100)):
        dash(s, x1, x2, y)
    for x, lab in ((95, 'rectangle'), (300, 'triangle: ⅓ of the way up'), (500, 'circle')):
        s.text(x, 197, lab, size=13.5, weight='600')
    s.save('inertia-shapes.svg', OUT)

    s = Svg(400, 250, 'From the centre of a circle to its edge')
    s.circle(150, 115, 88, STEEL, BLUE)
    dash(s, 40, 262, 115, 'centroid: 4π', GREEN)
    dash(s, 40, 262, 203, 'edge: 20π')
    dim(s, 150, 115, 203, 'd = 2 cm')
    s.save('inertia-ex3.svg', OUT)

    s = Svg(420, 310, 'An I-beam is a rectangle with two parts taken out')
    x0, y0, k = 60, 20, 1.3
    s.rect(x0, y0, 100 * k, 200 * k, STEEL, stroke=BLUE, width=2)
    for x in (0, 55):
        s.rect(x0 + x * k, y0 + 10 * k, 45 * k, 180 * k, '#ffffff', stroke=ORANGE, width=1.5)
        s.text(x0 + (x + 22.5) * k, y0 + 60 * k, 'empty', size=12.5, color=ORANGE, weight='600')
    dash(s, 40, 215, y0 + 100 * k)
    dim(s, 232, y0, y0 + 200 * k, '200 mm')
    dim(s, 325, y0 + 10 * k, y0 + 190 * k, '180 mm', ORANGE)
    s.text(x0 + 50 * k, 303, '100 mm wide', size=13.5, weight='700')
    s.save('inertia-ibeam.svg', OUT)

    s = Svg(470, 300, 'The balance point of a T-shape')
    Y = lambda y: 270 - 3 * y  # noqa: E731
    s.rect(60, Y(80), 180, 60, STEEL, stroke=BLUE, width=2)
    s.rect(120, Y(60), 60, 180, STEEL, stroke=BLUE, width=2)
    for y, l in ((30, 'leg'), (70, 'plate')):
        s.circle(150, Y(y), 5, INK)
        s.text(162, Y(y) + 5, f'{l}: {y}', size=13, anchor='start', weight='600')
    dash(s, 40, 262, Y(50), 'balance point: 50 mm')
    s.line(40, Y(0), 262, Y(0), width=1.4)
    s.text(270, Y(0) + 5, 'measure from here: 0', size=13, anchor='start')
    s.save('inertia-tee.svg', OUT)

    s = Svg(620, 150, 'Where the 1,360,000 comes from')
    x = 20.0
    for v, lab, c in ((360, 'leg: own', BLUE), (480, 'leg: moved', '#60a5fa'), (40, '', ORANGE), (480, 'plate: moved', '#fbbf24')):
        w = v / 1360 * 580
        s.rect(x, 40, w, 50, c, stroke='#ffffff', width=1.5, opacity=0.8)
        if lab:
            s.text(x + w / 2, 62, lab, size=12.5, weight='700')
            s.text(x + w / 2, 79, f'{v},000', size=12.5, weight='600')
        else:
            s.line(x + w / 2, 92, x + w / 2, 108, color=ORANGE)
            s.text(x + w / 2, 124, 'plate: own 40,000', size=12.5, color='#92400e', weight='700')
        x += w
    s.text(20, 26, 'I = 1,360,000 mm⁴', size=14, anchor='start', weight='700')
    s.save('inertia-tee-bars.svg', OUT)

    s = Svg(560, 270, 'Squeezed into two thin lines')
    s.rect(110, 24, 21, 210, STEEL, stroke=BLUE, width=1.8)
    s.text(270, 135, '→', size=26)
    kk = 7 * sqrt(75)
    for sg in (-1, 1):
        s.line(360, 129 + sg * kk, 440, 129 + sg * kk, color=BLUE, width=6)
    dash(s, 60, 190, 129), dash(s, 340, 460, 129)
    dim(s, 470, 129 - kk, 129, 'k = 8.66 mm')
    s.text(120, 258, 'the real shape', size=13.5, weight='600')
    s.text(400, 258, 'same area, same I', size=13.5, weight='600')
    s.save('inertia-gyration.svg', OUT)

    s = Svg(560, 180, 'Two buckets, near and far')
    for cx, r, lab in ((110, 40, '0.3 m: I = 1.8'), (390, 120, '0.9 m: I = 16.2')):
        s.line(cx - r, 80, cx + r, 80, color=GREY, width=4)
        s.circle(cx, 80, 17, '#fde68a', INK)
        for sg in (-1, 1):
            s.circle(cx + sg * r, 80, 14, '#93c5fd', BLUE)
        s.text(cx, 150, lab + ' kg m²', size=14, weight='700')
    s.save('inertia-buckets.svg', OUT)


if __name__ == '__main__':
    check()
    draw_improper()
    draw_mvt()
    draw_inertia()
    print('integrals 100: every area, average and second moment checks')
