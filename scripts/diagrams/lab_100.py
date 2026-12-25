"""Check the numbers in the 100-level errors, graphs and lab-work lessons, then draw their pictures.

    python3 scripts/diagrams/lab_100.py

Run from the vault root. Lessons: 05-probability-statistics/04-random-variables-and-distributions/11 and 12 (the theory
of errors), and physics/03 and 24 to 27. Output: mathematics/images/err-*.svg and physics/images/*.svg.
Every table of readings is fitted here by least squares, and the line drawn in the lesson must agree with the fit.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from calculus_100 import BLUE, GREEN, GREY, INK, ORANGE, PI, RED, Plot  # noqa: E402
from svgkit import Svg  # noqa: E402

MATHS, PHYS = 'mathematics/images', 'physics/images'
sqrt, sin, cos, rad = math.sqrt, math.sin, math.cos, math.radians
LIGHT, WATER, METAL = '#fef3c7', '#bfdbfe', '#9ca3af'


# ------------------------------------------------------------------ helpers the mock exam scripts use too
def near(a, b, tol=1e-6):
    assert abs(a - b) <= tol, (a, b)


def shown(v, text):
    """v rounds to exactly the number printed in the lesson."""
    d = len(text.split('.')[1]) if '.' in text else 0
    assert abs(v - float(text)) <= .5 * 10 ** -d * 1.0001, (v, text)


def fit(xs, ys):
    """Least squares slope and intercept."""
    n = len(xs)
    mx, my = sum(xs) / n, sum(ys) / n
    m = sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / sum((x - mx) ** 2 for x in xs)
    return m, my - m * mx


def mean(v):
    return sum(v) / len(v)


def sd(v):
    m = mean(v)
    return sqrt(sum((x - m) ** 2 for x in v) / (len(v) - 1))


def graph(name, title, xs, ys, p1, p2, xr, yr, xt, yt, xlab, ylab, dx=None, dy=None, out=PHYS, size=(520, 330), tol=.03, extra=None, start=None, end=None):
    """Points, the best line through p1 and p2 (which must agree with least squares), and the slope triangle."""
    m = (p2[1] - p1[1]) / (p2[0] - p1[0])
    c = p1[1] - m * p1[0]
    fm, fc = fit(xs, ys)
    span = max(ys) - min(ys)
    assert abs(fm - m) <= tol * abs(m), ('slope', fm, m)
    assert abs(fc - c) <= .03 * max(span, abs(c)), ('intercept', fc, c)
    s = Svg(*size, title)
    p = Plot(s, (62, 40, size[0] - 95, size[1] - 100), xr, yr, xt, yt, xlab=' ')
    s.text(size[0] / 2, size[1] - 14, xlab, size=14, weight='600')
    s.text(14, 24, ylab, size=14, anchor='start', weight='600')
    p.curve(lambda x: m * x + c, start, end, BLUE)
    p.seg(p1[0], p1[1], p2[0], p1[1], GREEN), p.seg(p2[0], p1[1], p2[0], p2[1], GREEN)
    if dx:
        x, y = p.P((p1[0] + p2[0]) / 2, p1[1])
        s.text(x, y + (-7 if p1[1] <= yr[0] + .02 * (yr[1] - yr[0]) or m < 0 else 17), dx, size=13, color=GREEN, weight='700')
    if dy:
        x, y = p.P(p2[0], (p1[1] + p2[1]) / 2)
        right = x < size[0] - 120
        s.text(x + (8 if right else -8), y + (18 if not right else 4), dy, size=13, color=GREEN, anchor='start' if right else 'end', weight='700')
    for x, y in zip(xs, ys):
        px, py = p.P(x, y)
        s.line(px - 5, py - 5, px + 5, py + 5, ORANGE, 2.4), s.line(px - 5, py + 5, px + 5, py - 5, ORANGE, 2.4)
    if extra:
        extra(s, p)
    s.save(name, out)
    return m, c


def arrow(s, x1, y1, x2, y2, color=INK, width=2):
    a = math.atan2(y2 - y1, x2 - x1)
    s.line(x1, y1, x2, y2, color, width)
    for d in (2.6, -2.6):
        s.line(x2, y2, x2 + 10 * cos(a + d), y2 + 10 * sin(a + d), color, width)


def dial(name, title, major, sub, value, labels, unit, note=None, out=PHYS, scales=None):
    """A pointer meter. major = divisions, sub = small divisions in each, value in divisions."""
    s = Svg(460, 285 if not note else 300, title)
    cx, cy, R = 230, 245, 190
    ang = lambda v: PI - rad(30) - (PI - rad(60)) * v / major  # noqa: E731
    P = lambda r, v: (cx + r * cos(ang(v)), cy - r * sin(ang(v)))  # noqa: E731
    s.rect(15, 15, 430, 255, '#f8fafc', INK, 2)
    n = major * sub
    for i in range(n):
        s.line(*P(R, i / sub), *P(R, (i + 1) / sub), INK, 2)
    for i in range(n + 1):
        big = i % sub == 0
        s.line(*P(R, i / sub), *P(R - (18 if big else 9 if (sub != 10 or i % 5) else 13), i / sub), INK, 2 if big else 1.1)
    for row, (labs, col) in enumerate(scales or [(labels, INK)]):
        for i, l in enumerate(labs):
            x, y = P(R + 14 if row == 0 else R - 32, i)
            s.text(x, y + 4, l, size=13, color=col, weight='700')
    s.line(cx, cy, *P(R - 4, value), RED, 2.6), s.circle(cx, cy, 7, INK), s.text(cx - 60, cy - 62, unit, size=20, weight='700')
    if note:
        s.text(230, 292, note, size=13)
    s.save(name, out)


def screen(name, title, traces, note=None, marks=None, out=PHYS):
    """An oscilloscope screen, 10 by 8 divisions. traces: (f(x in divisions from the left) -> divisions above the middle, colour)."""
    k = 36
    s = Svg(420, 340 if note else 318, title)
    x0, y0 = 30, 15
    X, Y = (lambda x: x0 + k * x), (lambda y: y0 + 4 * k - k * y)
    s.rect(x0, y0, 10 * k, 8 * k, '#0f2d1f', INK, 2)
    for i in range(11):
        s.line(X(i), Y(-4), X(i), Y(4), '#3f6b54', 1.6 if i == 5 else .8)
    for j in range(-4, 5):
        s.line(X(0), Y(j), X(10), Y(j), '#3f6b54', 1.8 if j == 0 else .8)
    for f, col in traces:
        s.path('M ' + ' L '.join(f'{X(i / 40):.1f} {Y(f(i / 40)):.1f}' for i in range(401)), col, 2.6)
    for (xa, ya, xb, yb, t) in marks or ():
        arrow(s, X(xa), Y(ya), X(xb), Y(yb), '#fbbf24', 2), arrow(s, X(xb), Y(yb), X(xa), Y(ya), '#fbbf24', 2)
        s.text((X(xa) + X(xb)) / 2 + (6 if xa == xb else 0), (Y(ya) + Y(yb)) / 2 - (6 if ya == yb else -4), t, size=13, color='#fde68a', anchor='start' if xa == xb else 'middle', weight='700')
    if note:
        s.text(210, 330, note, size=13.5, weight='600')
    s.save(name, out)


def bars(name, title, rows, note=None, out=MATHS, unit='%', big=None, names=130):
    """Error budget: one bar for each part, and the total."""
    s = Svg(520, 46 + 38 * len(rows) + (24 if note else 0), title)
    top = big or max(v for _, v, _ in rows)
    for i, (t, v, c) in enumerate(rows):
        y = 28 + 38 * i
        s.text(names, y + 16, t, size=14, anchor='end', weight='700')
        s.rect(names + 10, y, max(2, (430 - names) * v / top), 23, c, opacity=.85)
        s.text(names + 18 + (430 - names) * v / top, y + 16, f'{v:g}{unit}', size=14, anchor='start', weight='700')
    if note:
        s.text(260, 46 + 38 * len(rows) + 12, note, size=13.5)
    s.save(name, out)


def whiskers(name, title, rows, lo, hi, ticks, unit, out=MATHS, note=None):
    """rows: (label, value, error, colour) drawn as a dot with an arm each side, on one number line."""
    s = Svg(540, 88 + 44 * len(rows) + (20 if note else 0), title)
    X = lambda v: 130 + 370 * (v - lo) / (hi - lo)  # noqa: E731
    base = 34 + 44 * len(rows)
    for t in ticks:
        s.line(X(t), 14, X(t), base, '#e5e7eb', 1), s.line(X(t), base, X(t), base + 6, INK, 1.4), s.text(X(t), base + 22, f'{t:g}', size=12.5)
    s.line(125, base, 505, base, INK, 1.6), s.text(315, base + 42, unit, size=13, weight='600')
    for i, (l, v, e, c) in enumerate(rows):
        y = 34 + 44 * i
        s.line(X(v - e), y, X(v + e), y, c, 4), s.line(X(v - e), y - 8, X(v - e), y + 8, c, 3), s.line(X(v + e), y - 8, X(v + e), y + 8, c, 3)
        s.circle(X(v), y, 6, c, '#ffffff'), s.text(118, y + 5, l, size=13.5, color=c, anchor='end', weight='700')
    if note:
        s.text(290, base + 62, note, size=13.5)
    s.save(name, out)


# ------------------------------------------------------------------ the theory of errors 1 and 2
def errors():
    d = [1.52, 1.55, 1.53, 1.51, 1.54]
    near(mean(d), 1.53), near((max(d) - min(d)) / 2, .02), shown(.02 / 1.53, '0.0131')
    near(54 - 52, 2), assert_pct(.2, 2.0, 10)
    near(270 / (10 * 5 * 2), 2.7), shown(100 / 270, '0.37'), shown(.37 + 1 + 2 + 5, '8.37'), shown(.0837 * 2.7, '0.226')
    shown(PI * 8 / 6, '4.189'), shown(.03 * 4.189, '0.126')
    T = 40.2 / 20
    near(T, 2.01), shown(4 * PI ** 2, '39.478'), shown(4 * PI ** 2 * 1 / T ** 2, '9.77'), shown(20 / 40.2, '0.50'), shown(.012 * 9.77, '0.117'), shown(20 / 2.01, '9.95')
    m = [1.28, 1.27, 1.29]
    near(mean(m) - .03, 1.25)
    # part 2
    t = [40.1, 40.5, 40.3, 40.2, 40.4]
    near(mean(t), 40.3), near(sum((x - 40.3) ** 2 for x in t), .1), shown(sd(t), '0.158'), shown(sd(t) / sqrt(5), '0.0707')
    Phi = lambda z: .5 * (1 + math.erf(z / sqrt(2)))  # noqa: E731
    shown(100 * (2 * Phi(1) - 1), '68'), shown(100 * (2 * Phi(2) - 1), '95'), shown(100 * (2 * Phi(3) - 1), '99.7'), shown(100 * (2 * Phi(.6745) - 1), '50')
    assert 200 * .95 == 190 and 200 * .16 == 32
    near((.16 / .02) ** 2, 64), near(sqrt(.3 ** 2 + .4 ** 2), .5), near(sqrt(3 ** 2 + 4 ** 2), 5), near(.05 * 24, 1.2)
    near(sqrt(.03 ** 2 + .04 ** 2), .05), near(.12 / .05, 2.4), shown(.6745 * .158, '0.107')
    # quiz answers
    q = [2.41, 2.44, 2.40, 2.43, 2.42]
    near(mean(q), 2.42), near((max(q) - min(q)) / 2, .02)
    near(8.0 + 12.0, 20), near(6 / 2, 3), near(100 * .1 / 5 + 100 * .02 / 1, 4), near(3 * 2, 6)
    q = [9.6, 9.8, 10.0, 9.7, 9.9]
    near(mean(q), 9.8), shown(sd(q), '0.158'), near(sqrt(6 ** 2 + 8 ** 2), 10), near(.5 / sqrt(25), .1), near((9.92 - 9.80) / .04, 3), assert_pct(.05, 2.5, 2)

    s = Svg(560, 270, 'Accuracy and precision on a target')
    import random
    rng = random.Random(4)
    for i, (t, off, sp, c) in enumerate((('precise and accurate', 0, 9, GREEN), ('precise, not accurate', 38, 9, ORANGE), ('neither', 30, 34, RED))):
        cx, cy = 100 + 180 * i, 115
        for r, f in ((80, '#f3f4f6'), (55, '#e5e7eb'), (30, '#fee2e2'), (9, '#fca5a5')):
            s.circle(cx, cy, r, f, GREY)
        for j in range(6):
            a = 2 * PI * j / 6 + .4
            r = sp * (.55 + .45 * rng.random())
            s.circle(cx + off + r * cos(a), cy - off * .6 + r * sin(a), 5, c, '#ffffff')
        s.text(cx, 222, t, size=14, color=c, weight='700')
        s.text(cx, 244, ('small random, no systematic', 'systematic error', 'large random, and systematic')[i], size=11.5)
    s.save('err-targets.svg', MATHS)
    s = Svg(540, 200, 'A stretched tape')
    for y, n, k, c, t in ((40, 10, 44, GREEN, 'a good tape'), (110, 10, 47.5, RED, 'a tape that has stretched')):
        s.rect(40, y, n * k, 26, c, INK, 1, .25)
        for i in range(n + 1):
            s.line(40 + i * k, y, 40 + i * k, y + 13, INK, 1.4), s.text(40 + i * k, y + 42, i, size=11.5)
        s.text(44, y - 8, t, size=13.5, color=c, anchor='start', weight='700')
    s.line(40 + 6 * 44, 30, 40 + 6 * 44, 145, BLUE, 2, '5 4'), s.text(40 + 6 * 44, 184, 'the same cloth: 6.0 on one, less on the other, every time', size=13, color=BLUE, weight='600')
    s.save('err-tape.svg', MATHS)
    s = Svg(540, 170, 'Reading a ruler between two marks')
    X = lambda v: 40 + 46 * (v - 40)  # noqa: E731  millimetres
    s.rect(30, 70, 480, 60, LIGHT, INK, 1.4), s.rect(30, 30, X(46.4) - 30, 36, METAL, INK, 1.2)
    for i in range(41, 50):
        s.line(X(i), 70, X(i), 70 + (26 if i % 5 == 0 else 16), INK, 1.8), s.text(X(i), 114, i, size=12)
    s.line(X(46.4), 20, X(46.4), 100, RED, 2, '5 4'), s.text(X(46.4) + 10, 45, 'nearest mark: 46 mm', size=13, color=RED, anchor='start', weight='600'), s.text(270, 155, 'millimetres', size=12.5)
    s.save('err-ruler.svg', MATHS)
    whiskers('err-ex1.svg', 'Five readings and their mean', [(f'reading {i + 1}', v, .0004, GREY) for i, v in enumerate(d)] + [('mean', 1.53, .02, GREEN)], 1.50, 1.56, (1.50, 1.52, 1.54, 1.56), 'm')
    s = Svg(540, 210, 'A small difference between two big readings')
    for x, h, t, c in ((60, 130, '54.0 ± 0.1', BLUE), (220, 125, '52.0 ± 0.1', GREY), (380, 5, '2.0 ± 0.2', RED)):
        s.rect(x, 170 - h, 90, h, c, opacity=.7), s.text(x + 45, 190, t + ' g', size=14, weight='700')
    s.text(105, 30, 'beaker + water', size=13), s.text(265, 34, 'empty beaker', size=13), s.text(425, 155, 'water: 10% error', size=13.5, color=RED, weight='700'), s.text(185, 110, '−', size=26, weight='700'), s.text(345, 110, '=', size=26, weight='700')
    s.save('err-ex2.svg', MATHS)
    bars('err-ex3.svg', 'Which reading spoils the density?', [('mass', .37, BLUE), ('length', 1, BLUE), ('width', 2, BLUE), ('thickness', 5, RED), ('density', 8.37, GREEN)])
    s = Svg(520, 200, 'One, two and three of the same error')
    for i, (t, n, c) in enumerate((('d has 1%', 1, BLUE), ('d² has 2%', 2, ORANGE), ('d³ has 3%', 3, RED))):
        for j in range(n):
            s.rect(170 + 90 * j, 30 + 50 * i, 84, 30, c, opacity=.8), s.text(212 + 90 * j, 50 + 50 * i, '1%', size=14, color='#ffffff', weight='700')
        s.text(155, 50 + 50 * i, t, size=15, anchor='end', weight='700')
    s.text(260, 188, 'a cube uses d three times, so its error comes in three times', size=13.5)
    s.save('err-ex4.svg', MATHS)
    bars('err-ex5.svg', 'Error in g: 20 swings against 1 swing', [('time 20 swings', 1.2, GREEN), ('time 1 swing', 20.1, RED)], note='Error in g. The same thumb on the same stopwatch.')
    s = Svg(540, 200, 'A zero error')
    for y, v, t, c in ((30, 0, 'jaws closed: it says 0.03 mm', RED), (110, 1, 'wire in the jaws: it says 1.28 mm', BLUE)):
        s.rect(40, y, 26, 50, METAL, INK, 1.5), s.rect(66 + 60 * v, y, 26, 50, METAL, INK, 1.5), s.line(92 + 60 * v, y + 25, 280, y + 25, INK, 8)
        if v:
            s.circle(96, y + 25, 29, '#fcd34d', INK)
        s.text(300, y + 30, t, size=14, color=c, anchor='start', weight='700')
    s.text(270, 190, 'true diameter = 1.28 − 0.03 = 1.25 mm', size=14.5, color=GREEN, weight='700')
    s.save('err-ex6.svg', MATHS)
    # part 2
    g = lambda z: math.exp(-z * z / 2)  # noqa: E731
    s = Svg(560, 330, 'The normal law of errors')
    p = Plot(s, (30, 30, 500, 210), (-3.6, 3.6), (0, 1.08), [(k, 'μ' if k == 0 else f'μ{"+" if k > 0 else "−"}{abs(k) if abs(k) > 1 else ""}σ') for k in range(-3, 4)], (), xlab=' ')
    p.shade(g, -3, 3, RED, .18), p.shade(g, -2, 2, ORANGE, .28), p.shade(g, -1, 1, GREEN, .45), p.curve(g)
    for y, k, t, c in ((272, 1, '68%', GREEN), (292, 2, '95%', ORANGE), (312, 3, '99.7%', RED)):
        a, b = p.P(-k, 0)[0], p.P(k, 0)[0]
        s.line(a, y, 252, y, c, 2.5), s.line(308, y, b, y, c, 2.5), s.text(280, y + 5, t, size=14, color=c, weight='700')
    s.save('err-normal.svg', MATHS)
    s = Svg(540, 290, 'Narrow and wide')
    p = Plot(s, (30, 25, 480, 215), (-4, 4), (0, .85), [(0, 'μ')], (), xlab=' ')
    p.curve(lambda z: exp_n(z, .5), color=GREEN), p.curve(lambda z: exp_n(z, 1.3), color=RED)
    p.text(1.45, .6, 'small σ: precise', GREEN), p.text(2.7, .17, 'large σ: scattered', RED), s.text(270, 275, 'the error x', size=14, weight='600')
    s.save('err-sigmas.svg', MATHS)
    s = Svg(540, 200, 'Distances from the mean')
    t = [40.1, 40.5, 40.3, 40.2, 40.4]
    X = lambda v: 60 + 700 * (v - 40.0)  # noqa: E731
    s.line(50, 150, 490, 150, INK, 1.6), s.line(X(40.3), 20, X(40.3), 150, GREEN, 2.4), s.text(X(40.3), 14, 'mean 40.3', size=13.5, color=GREEN, weight='700')
    for i, v in enumerate(t):
        y = 40 + 21 * i
        s.line(X(40.3), y, X(v), y, ORANGE, 2.4), s.circle(X(v), y, 6, BLUE, '#ffffff'), s.text(X(v) + (12 if v >= 40.3 else -12), y + 5, f'{v - 40.3:+.1f}'.replace('-', '−').replace('+0.0', '0').replace('−0.0', '0'), size=13, anchor='start' if v >= 40.3 else 'end', weight='700')
    for k in range(6):
        s.text(X(40.0 + k / 10), 170, f'{40 + k / 10:.1f}', size=12.5)
    s.text(270, 192, 'time for 20 swings, in seconds', size=13)
    s.save('err2-ex1.svg', MATHS)
    s = Svg(540, 290, 'Where 200 readings fall')
    p = Plot(s, (30, 25, 480, 215), (-3.6, 3.6), (0, 1.08), [(k, f'{50 + .02 * k:.2f}') for k in range(-3, 4)], (), xlab=' ')
    p.shade(g, -2, 2, GREEN, .3), p.shade(g, 1, 3.6, RED, .4), p.curve(g), p.text(0, .35, '95%: 190 readings', INK), p.text(2.55, .42, '16%: 32 readings', RED), s.text(270, 275, 'reading, in mm', size=14, weight='600')
    s.save('err2-ex2.svg', MATHS)
    whiskers('err2-ex3.svg', 'One reading against the mean of five', (('one reading', 40.3, .158, RED), ('mean of 5', 40.3, .0707, GREEN)), 40.0, 40.6, (40.0, 40.1, 40.2, 40.3, 40.4, 40.5, 40.6), 's')
    s = Svg(520, 310, 'The standard error falls slowly')
    p = Plot(s, (62, 35, 420, 215), (0, 100), (0, .17), range(0, 101, 20), (.04, .08, .12, .16), xlab=' ')
    p.curve(lambda n: .16 / sqrt(n) if n else 9, 1, 100), s.text(14, 22, 'standard error (s)', size=13.5, anchor='start', weight='600'), s.text(270, 298, 'number of readings, n', size=13.5, weight='600')
    p.dot(4, .08, 'n = 4'), p.dot(16, .04, 'n = 16'), p.dot(64, .02, 'n = 64: 0.02 s')
    s.save('err2-ex4.svg', MATHS)
    s = Svg(520, 260, 'Errors at right angles')
    k = 420
    x0, y0 = 110, 200
    s.line(x0, y0, x0 + .4 * k, y0, BLUE, 5), s.line(x0 + .4 * k, y0, x0 + .4 * k, y0 - .3 * k, ORANGE, 5), s.line(x0, y0, x0 + .4 * k, y0 - .3 * k, GREEN, 5)
    s.text(x0 + .2 * k, y0 + 24, '0.4 mm', size=15, color=BLUE, weight='700'), s.text(x0 + .4 * k + 12, y0 - .15 * k, '0.3 mm', size=15, color=ORANGE, anchor='start', weight='700')
    s.text(x0 + .2 * k - 14, y0 - .15 * k - 14, '0.5 mm', size=15, color=GREEN, anchor='end', weight='700'), s.text(260, 250, 'square both, add, take the square root', size=13.5)
    s.save('err2-ex5.svg', MATHS)
    bars('err2-ex6.svg', 'Percentage errors in quadrature', [('voltage', 3, BLUE), ('current', 4, BLUE), ('power (probable)', 5, GREEN), ('power (worst)', 7, RED)], names=150)
    whiskers('err2-ex7.svg', 'Two values of g', (('group A', 9.78, .03, BLUE), ('group B', 9.90, .04, RED)), 9.7, 10.0, (9.7, 9.8, 9.9, 10.0), 'm/s²')


def exp_n(z, sg):
    return math.exp(-z * z / 2 / sg / sg) / (sg * sqrt(2 * PI))


def assert_pct(e, v, pct):
    near(100 * e / v, pct)


# ------------------------------------------------------------------ errors and graphs
N = [0, 1, 2, 3, 4, 5]
EXT = [0, 2.1, 3.9, 6.0, 8.1, 10.0]
CELL_I, CELL_V = [.2, .4, .6, .8, 1.0], [1.40, 1.31, 1.19, 1.10, 1.00]
FALL_S, FALL_T = [.2, .4, .6, .8, 1.0], [.202, .286, .350, .404, .452]
SAG_L, SAG_Y = [10, 20, 30, 40], [.5, 4.0, 13.5, 32.0]


def graphs():
    m, _ = graph('graph-spring.svg', 'Extension against load', N, EXT, (0, 0), (5, 10), (0, 5.8), (0, 11.5), range(0, 6), (2, 4, 6, 8, 10), 'load (N)', 'extension (cm)', '5 N', '10 cm')
    near(m, 2), near(1 / m, .5), near(3.5 * m, 7)
    m, c = graph('graph-cell.svg', 'Voltage against current for a cell', CELL_I, CELL_V, (.2, 1.4), (1.0, 1.0), (0, 1.15), (0, 1.75), (0, .2, .4, .6, .8, 1.0), (.5, 1.0, 1.5), 'current (A)', 'voltage (V)', None, None,
                 extra=lambda s, p: (p.dot(0, 1.5, 'intercept 1.5 V', RED), p.text(.62, 1.47, '0.8 A', GREEN), p.text(1.08, 1.2, '−0.4 V', GREEN)))
    near(m, -.5), near(c, 1.5)
    t2 = [round(t * t, 4) for t in FALL_T]
    assert [f'{v:.3f}' for v in t2] == ['0.041', '0.082', '0.122', '0.163', '0.204'], t2
    m, _ = graph('graph-fall-line.svg', 'Distance against time squared', t2, FALL_S, (0, 0), (.204, 1.0), (0, .235), (0, 1.15), (0, .05, .1, .15, .2), (.2, .4, .6, .8, 1.0), 'time² (s²)', 'distance (m)', '0.204 s²', '1.00 m',
                 extra=lambda s, p: None)
    shown(m, '4.90'), near(2 * 4.9, 9.8)
    s = Svg(520, 330, 'Distance against time')
    p = Plot(s, (62, 40, 425, 230), (0, .52), (0, 1.15), (0, .1, .2, .3, .4, .5), (.2, .4, .6, .8, 1.0), xlab=' ')
    p.curve(lambda x: 4.9 * x * x)
    for x, y in zip(FALL_T, FALL_S):
        p.dot(x, y)
    s.text(260, 316, 'time (s)', size=14, weight='600'), s.text(14, 24, 'distance (m)', size=14, anchor='start', weight='600')
    s.save('graph-fall-curve.svg', PHYS)
    lx, ly = [round(math.log10(v), 3) for v in SAG_L], [round(math.log10(v), 3) for v in SAG_Y]
    assert lx == [1.0, 1.301, 1.477, 1.602] and ly == [-.301, .602, 1.130, 1.505], (lx, ly)
    m, c = graph('graph-log.svg', 'log sag against log length', lx, ly, (1, -.301), (1.602, 1.505), (.9, 1.75), (-.6, 1.9), (1.0, 1.2, 1.4, 1.6), (-.5, .5, 1.0, 1.5), 'log L', 'log y', '0.602', '1.806')
    near(m, 3, 1e-9), near(c, -3.301, 1e-9), near(10 ** c, 5e-4, 1e-6)
    s = Svg(520, 330, 'Steepest, shallowest and best')
    p = Plot(s, (62, 40, 425, 230), (0, .235), (0, 1.2), (0, .05, .1, .15, .2), (.2, .4, .6, .8, 1.0), xlab=' ')
    for x, y in zip(t2, FALL_S):
        a, b = p.P(x, y - .045), p.P(x, y + .045)
        s.line(*a, *b, ORANGE, 2.2), s.line(a[0] - 5, a[1], a[0] + 5, a[1], ORANGE, 2.2), s.line(b[0] - 5, b[1], b[0] + 5, b[1], ORANGE, 2.2)
        assert y - .045 <= 5.1 * x <= y + .045 and y - .045 <= 4.7 * x <= y + .045, (x, y)
    p.curve(lambda x: 5.1 * x, color=RED), p.curve(lambda x: 4.7 * x, color=GREEN), p.curve(lambda x: 4.9 * x)
    s.text(300, 62, 'steepest: 5.1', size=13.5, color=RED, weight='700', anchor='end'), s.text(320, 222, 'shallowest: 4.7', size=13.5, color=GREEN, weight='700', anchor='start')
    s.text(260, 316, 'time² (s²)', size=14, weight='600'), s.text(14, 24, 'distance (m)', size=14, anchor='start', weight='600')
    s.save('graph-slope-error.svg', PHYS)
    near((5.1 - 4.7) / 2, .2), near(2 * .2, .4)
    s = Svg(560, 270, 'A bad scale and a good scale')
    for x0, xr, yr, xt, yt, t, col in ((45, (0, 30), (0, 60), (0, 10, 20, 30), (20, 40, 60), 'bad: squeezed in a corner', RED), (325, (0, 5.5), (0, 11), range(0, 6), (2, 4, 6, 8, 10), 'good: fills the paper', GREEN)):
        p = Plot(s, (x0, 40, 200, 180), xr, yr, xt, yt, xlab=' ')
        for a, b in zip(N, EXT):
            p.dot(a, b, color=col)
        s.text(x0 + 100, 24, t, size=14, color=col, weight='700')
    s.text(280, 262, 'the same six readings', size=13.5)
    s.save('graph-scales.svg', PHYS)
    s = Svg(540, 290, 'A straight line and what m and c do')
    p = Plot(s, (45, 20, 440, 230), (0, 6), (0, 9), range(1, 7), (2, 4, 6, 8))
    p.curve(lambda x: 2 + x), p.dot(0, 2, 'c: where it cuts the y-axis', RED, dx=14, dy=20), p.seg(2, 4, 5, 4, GREEN), p.seg(5, 4, 5, 7, GREEN), p.text(3.5, 3.35, 'across', GREEN), p.text(5.45, 5.4, 'up', GREEN), p.text(2.4, 6.6, 'm = up ÷ across', GREEN)
    s.save('graph-mxc.svg', PHYS)
    s = Svg(540, 290, 'Reading between the points, and beyond them')
    p = Plot(s, (62, 35, 440, 200), (0, 8.4), (0, 17), range(0, 9), (4, 8, 12, 16), xlab=' ')
    p.curve(lambda x: 2 * x, 0, 5), p.seg(5, 10, 8, 16, RED, '7 5', 2.4), p.dot(3.5, 7, 'between: 3.5 N gives 7 cm', GREEN, dx=12, dy=14), p.dot(8, 16, 'beyond: a guess', RED, dx=-12, dy=4, anchor='end')
    for a, b in zip(N, EXT):
        p.dot(a, b)
    s.text(280, 278, 'load (N)', size=14, weight='600'), s.text(14, 22, 'extension (cm)', size=14, anchor='start', weight='600')
    s.save('graph-between.svg', PHYS)
    # quiz
    near((12 - 2) / (5 - 0), 2), near(fit([1, 2, 3, 4], [7, 9, 11, 13])[0], 2), near(fit([1, 2, 3, 4], [7, 9, 11, 13])[1], 5)
    near(4 * PI ** 2 / 4, 9.87, .01), near(2 * 3.2, 6.4)


# ------------------------------------------------------------------ lab work 1: meters and the oscilloscope
RES_V, RES_I = [0, 1.0, 2.0, 3.0, 4.0, 5.0], [0, .021, .040, .061, .079, .100]
LAMP_V, LAMP_I = [.5, 1.0, 2.0, 4.0, 6.0], [.10, .15, .25, .40, .50]


def cell(s, x, y, c=INK):
    """A battery symbol across a horizontal wire at (x, y)."""
    s.rect(x - 5, y - 3, 10, 6, '#ffffff')
    s.line(x - 5, y - 16, x - 5, y + 16, c, 2), s.line(x + 5, y - 8, x + 5, y + 8, c, 5)


def meter(s, x, y, t, c):
    s.circle(x, y, 19, '#ffffff', c), s.circle(x, y, 18, '#ffffff', c), s.text(x, y + 6, t, size=17, color=c, weight='700')


def circuit(name, title, part, note, out=PHYS):
    """Battery, variable resistor, ammeter in series, one part, voltmeter across it."""
    s = Svg(480, 300, title)
    s.path('M 70 50 L 410 50 L 410 180 L 70 180 Z', INK, 2)
    cell(s, 150, 50), s.text(150, 28, 'battery', size=13)
    s.rect(265, 40, 70, 20, '#ffffff', INK, 2), arrow(s, 275, 74, 325, 26, INK, 2), s.text(342, 28, 'variable resistor', size=13, anchor='start')
    meter(s, 70, 115, 'A', BLUE), s.text(98, 120, 'ammeter: in line', size=13, color=BLUE, anchor='start', weight='600')
    s.rect(205, 169, 80, 22, LIGHT, INK, 2), s.text(245, 185, part, size=14, weight='700')
    s.path('M 185 180 L 185 240 L 305 240 L 305 180', GREEN, 2), meter(s, 245, 240, 'V', GREEN), s.text(320, 245, 'voltmeter: across', size=13, color=GREEN, anchor='start', weight='600')
    s.circle(185, 180, 4, INK), s.circle(305, 180, 4, INK), s.text(240, 288, note, size=13.5)
    s.save(name, out)


def flat(v):
    return lambda x: v


def lab1():
    m, _ = graph('lab-ohm.svg', 'Voltage against current for a resistor', RES_I, RES_V, (0, 0), (.1, 5), (0, .115), (0, 5.7), (0, .02, .04, .06, .08, .1), range(1, 6), 'current (A)', 'voltage (V)', '0.100 A', '5.0 V')
    near(m, 50)
    assert [f'{v / i:.1f}' for v, i in zip(LAMP_V, LAMP_I)] == ['5.0', '6.7', '8.0', '10.0', '12.0']
    near(5 * 3.2 / 5, 3.2), near(50 * 3.2 / 5, 32), near(.5 * 3.2 / 5, .32)
    near(3 * 2, 6), near(4 * 5, 20), near(1 / .02, 50), shown(6 / sqrt(2), '4.24'), near(2.5 * 5, 12.5), near(1 / 8 * 360, 45)
    # quiz
    near(2 * 5, 10), near(5 * .2, 1), near(1 / .001, 1000), shown(10 / sqrt(2), '7.07'), near(8 / .4, 20), near(100 * 3.4 / 5, 68), near(1.5 / 6 * 360, 90)
    circuit('lab-circuit.svg', 'The circuit for measuring a resistance', 'R', 'the current passes through A, and V only looks from outside')
    s = Svg(540, 250, 'Water in a pipe and electricity in a wire')
    s.rect(60, 30, 80, 130, '#ffffff', INK, 2), s.rect(61, 60, 78, 99, WATER), s.rect(140, 140, 260, 18, WATER, INK, 1.5), s.rect(255, 143, 30, 12, METAL, INK, 1)
    s.text(100, 22, 'full tank', size=13), arrow(s, 165, 130, 230, 130, BLUE, 2.5)
    s.text(196, 118, 'flow', size=13, color=BLUE, weight='700'), s.text(270, 182, 'narrow part', size=13), s.line(50, 60, 50, 158, RED, 2.5), s.text(24, 112, 'push', size=13, color=RED, weight='700')
    for i, (a, b, c) in enumerate((('push', 'voltage V, in volts', RED), ('flow', 'current I, in amperes', BLUE), ('narrow part', 'resistance R, in ohms', INK))):
        s.text(90 + 180 * i, 218, a, size=13.5, color=c, weight='700'), s.text(90 + 180 * i, 238, b, size=12.5, color=c)
    s.save('lab-water.svg', PHYS)
    dial('lab-meter.svg', 'One pointer, three ranges', 5, 10, 3.2, None, 'V', scales=[(('0', '1', '2', '3', '4', '5'), INK), (('0', '10', '20', '30', '40', '50'), BLUE)])
    s = Svg(520, 230, 'Parallax: look from straight above')
    s.rect(60, 180, 400, 12, LIGHT, INK, 1.2), s.line(260, 118, 260, 142, RED, 5), s.text(272, 134, 'pointer', size=13, color=RED, anchor='start', weight='700')
    for x in range(80, 460, 20):
        s.line(x, 180, x, 187, INK, 1.2)
    for x, c, t, end in ((260, GREEN, 'right', 260), (120, ORANGE, 'too big', 260 + (180 - 130) * 140 / 100), (400, ORANGE, 'too small', 260 - (180 - 130) * 140 / 100)):
        s.circle(x, 30, 9, c), s.line(x, 38, end, 180, c, 2, '6 4'), s.text(x, 14, t, size=13, color=c, weight='700')
    s.text(260, 215, 'the eye that is not above the pointer reads the wrong mark', size=13.5)
    s.save('lab-parallax.svg', PHYS)
    s = Svg(520, 330, 'Current against voltage for a lamp')
    p = Plot(s, (62, 40, 425, 230), (0, 6.6), (0, .6), range(1, 7), (.1, .2, .3, .4, .5), xlab=' ')
    pts = ' L '.join('%.1f %.1f' % p.P(x, y) for x, y in zip([0] + LAMP_V, [0] + LAMP_I))
    s.path('M ' + pts, BLUE, 2.4), p.seg(0, 0, 3, .6, GREY)
    for x, y in zip(LAMP_V, LAMP_I):
        p.dot(x, y)
    p.text(5.1, .36, 'at 6 V: 12 Ω', INK), p.text(1.85, .1, 'at 0.5 V: 5 Ω', INK), p.text(3.75, .56, 'if R never changed', GREY, 12)
    s.text(260, 316, 'voltage (V)', size=14, weight='600'), s.text(14, 24, 'current (A)', size=14, anchor='start', weight='600')
    s.save('lab-lamp.svg', PHYS)
    wave = lambda x: 3 * sin(2 * PI * x / 4)  # noqa: E731
    screen('lab-scope-wave.svg', 'A wave on the screen', [(wave, '#4ade80')], '2 V/div and 5 ms/div', [(1, 3.4, 5, 3.4, '4 div'), (9, 0, 9, 3, '3 div')])
    screen('lab-scope-dc.svg', 'A battery on the screen', [(flat(0), '#64748b'), (flat(2.5), '#4ade80')], '5 V/div. Grey: input at 0. Green: battery connected.', [(5.5, 0, 5.5, 2.5, '2.5 div')])
    screen('lab-scope-phase.svg', 'Two waves, one late', [(lambda x: 3 * sin(2 * PI * x / 8), '#4ade80'), (lambda x: 2 * sin(2 * PI * (x - 1) / 8), '#f87171')], 'one cycle is 8 div, and the red wave is 1 div late', [(4, -.0, 5, -.0, '1 div')])
    s = Svg(560, 250, 'Inside an oscilloscope')
    s.path('M 40 90 L 200 90 L 440 30 L 440 210 L 200 150 L 40 150 Z', INK, 2, '#f8fafc'), s.line(440, 30, 440, 210, '#22c55e', 7)
    s.rect(60, 105, 30, 30, '#fca5a5', INK, 1.2), s.line(150, 100, 200, 100, BLUE, 4), s.line(150, 140, 200, 140, BLUE, 4), s.line(225, 96, 225, 144, ORANGE, 4), s.line(255, 88, 255, 152, ORANGE, 4)
    s.path('M 90 120 L 175 120 Q 215 118 440 70', GREEN, 2.5), s.circle(440, 70, 7, '#22c55e')
    for x, y, t, c in ((75, 172, 'electron gun', RED), (130, 70, 'Y plates: up and down', BLUE), (215, 198, 'X plates: left to right', ORANGE), (440, 232, 'screen that glows', '#15803d')):
        s.text(x, y, t, size=13, color=c, weight='700')
    s.save('lab-scope-tube.svg', PHYS)


# ------------------------------------------------------------------ lab work 2: mechanics and resonance
PEND_L, PEND_T20 = [.40, .60, .80, 1.00, 1.20], [25.4, 31.1, 35.9, 40.1, 43.9]
MASS_M, MASS_T20 = [.10, .20, .30, .40, .50], [9.7, 13.2, 15.9, 18.2, 20.3]
FRIC_N, FRIC_F = [2, 4, 6, 8, 10], [.6, 1.2, 1.7, 2.4, 3.0]
TUBE_F, TUBE_L = [256, 288, 320, 384, 512], [.322, .285, .256, .211, .156]
RES_F, RES_A = [1.0, 1.2, 1.4, 1.5, 1.6, 1.7, 1.8, 2.0, 2.2], [1.6, 2.4, 4.5, 7.1, 10.0, 7.1, 4.5, 2.4, 1.6]


def squares(t20, places=2):
    return [round((t / 20) ** 2, places) for t in t20]


def pendulum(s, x, y, L, a, c=BLUE):
    X, Y = x + L * sin(rad(a)), y + L * cos(rad(a))
    s.line(x, y, X, Y, INK, 1.8), s.circle(X, Y, 11, c, INK)
    return X, Y


def curve_through(s, p, xs, ys, color=BLUE):
    """A smooth curve through the points (Catmull-Rom)."""
    P = [p.P(x, y) for x, y in zip(xs, ys)]
    P = [P[0]] + P + [P[-1]]
    d = 'M %.1f %.1f' % P[1]
    for i in range(1, len(P) - 2):
        a, b, c, e = P[i - 1:i + 3]
        d += ' C %.1f %.1f %.1f %.1f %.1f %.1f' % (b[0] + (c[0] - a[0]) / 6, b[1] + (c[1] - a[1]) / 6, c[0] - (e[0] - b[0]) / 6, c[1] - (e[1] - b[1]) / 6, *c)
    s.path(d, color, 2.6)


def resonance(name, title, fs, amps, f0, f1, f2, half, xr, yr, xt, yt, xlab, ylab, out=PHYS):
    s = Svg(520, 330, title)
    p = Plot(s, (62, 40, 425, 230), xr, yr, xt, yt, xlab=' ')
    curve_through(s, p, fs, amps)
    for x, y in zip(fs, amps):
        p.dot(x, y)
    p.seg(f0, 0, f0, max(amps), GREEN), p.seg(xr[0], half, f2, half, RED), p.seg(f1, 0, f1, half, RED), p.seg(f2, 0, f2, half, RED)
    x, y = p.P(f2, half)
    s.text(x + 12, y - 8, '0.707 of the top', size=13, color=RED, anchor='start', weight='700')
    s.text(260, 316, xlab, size=14, weight='600'), s.text(14, 24, ylab, size=14, anchor='start', weight='600')
    s.save(name, out)


def tube(s, x, top, water, bottom, w, lab, c=BLUE, quarters=1):
    """A resonance tube: air from top to water, with the sound's standing wave drawn as an envelope."""
    s.rect(x, water, w, bottom - water, WATER), s.path(f'M {x} {top} L {x} {bottom} L {x + w} {bottom} L {x + w} {top}', INK, 2)
    n = 60
    for sg in (1, -1):
        s.path('M ' + ' L '.join(f'{x + w / 2 + sg * (w / 2 - 4) * cos(quarters * PI / 2 * k / n):.1f} {top + (water - top) * k / n:.1f}' for k in range(n + 1)), c, 2)
    s.line(x - 14, top, x - 14, water, RED, 2), s.text(x - 22, (top + water) / 2, lab, size=15, color=RED, anchor='end', weight='700')


def lab2():
    t2 = squares(PEND_T20)
    assert t2 == [1.61, 2.42, 3.22, 4.02, 4.82], t2
    m, _ = graph('lab-pend-graph.svg', 'T² against length', PEND_L, t2, (0, 0), (1.2, 4.82), (0, 1.35), (0, 5.5), (0, .2, .4, .6, .8, 1.0, 1.2), range(1, 6), 'length (m)', 'T² (s²)', '1.20 m', '4.82 s²')
    shown(m, '4.02'), shown(4 * PI ** 2 / 4.02, '9.82'), shown(100 * abs(9.82 - 9.81) / 9.81, '0.1')
    t2 = squares(MASS_T20)
    assert t2 == [.24, .44, .63, .83, 1.03], t2
    m, c = graph('lab-spring-graph.svg', 'T² against mass', MASS_M, t2, (0, .04), (.5, 1.03), (0, .57), (0, 1.2), (0, .1, .2, .3, .4, .5), (.2, .4, .6, .8, 1.0), 'mass (kg)', 'T² (s²)', '0.50 kg', '0.99 s²')
    near(m, 1.98), near(c, .04), shown(4 * PI ** 2 / 1.98, '19.9'), shown(.04 / 1.98, '0.020')
    near(100 * (74 - 50) / (50 - 20), 80)
    m, _ = graph('lab-friction.svg', 'Friction against the pressing force', FRIC_N, FRIC_F, (0, 0), (10, 3), (0, 11.5), (0, 3.5), range(0, 11, 2), (1, 2, 3), 'normal force N (N)', 'friction F (N)', '10 N', '3.0 N')
    near(m, .3)
    near(2 * 512 * (.489 - .156), 341, .02), near((48.9 - 3 * 15.6) / 2, 1.05)
    inv = [round(1000 / f, 2) for f in TUBE_F]
    assert inv == [3.91, 3.47, 3.12, 2.6, 1.95], inv
    m, c = graph('lab-tube-graph.svg', 'Tube length against 1/f', inv, TUBE_L, (0, -.01), (4, .33), (0, 4.4), (-.04, .38), (1, 2, 3, 4), (.1, .2, .3), '1/f (thousandths of a second)', 'length (m)', None, None,
                 extra=lambda s, p: (p.dot(0, -.01, 'intercept −0.01 m', RED, dx=8, dy=-14), p.text(3.62, .14, '0.34 m', GREEN)))
    near(m, .085), near(4 * m * 1000, 340), near(c, -.01)
    near(1.6 / .2, 8), shown(.707 * 10, '7.07')
    # quiz
    shown(4 * PI ** 2 / 4.05, '9.75'), near(60 * 20 / 24, 50), near(2 * 440 * (.57 - .185), 338.8), near(500 / 25, 20), near(4 * PI ** 2 / 1.6, 24.67, .01), near(12 / 40, .3)
    s = Svg(460, 320, 'A simple pendulum')
    s.rect(130, 24, 200, 14, METAL, INK, 1.4), s.line(230, 38, 230, 292, GREY, 1.4, '5 5')
    pendulum(s, 230, 38, 220, 0, '#cbd5e1'), pendulum(s, 230, 38, 220, -14, '#cbd5e1')
    x, y = pendulum(s, 230, 38, 220, 14)
    s.text(330, 150, 'length l', size=15, color=RED, anchor='start', weight='700'), s.text(330, 170, 'from the support to', size=12.5, anchor='start'), s.text(330, 186, 'the middle of the bob', size=12.5, anchor='start')
    s.text(208, 110, 'small', size=13, anchor='end'), s.text(208, 126, 'angle', size=13, anchor='end'), s.text(230, 308, 'count as it passes the middle: there it moves fastest', size=13)
    s.save('lab-pendulum.svg', PHYS)
    s = Svg(460, 290, 'A mass on a spring')
    s.rect(60, 20, 340, 12, METAL, INK, 1.2)
    for x, L, c in ((130, 110, GREY), (240, 150, BLUE), (350, 190, GREY)):
        n = 9
        d = f'M {x} 32 ' + ' '.join(f'L {x + (12 if k % 2 else -12)} {32 + L * (k + .5) / n:.1f}' for k in range(n)) + f' L {x} {32 + L}'
        s.path(d, INK, 1.8), s.rect(x - 22, 32 + L, 44, 34, c, INK, 1.2, .75), s.text(x, 32 + L + 22, 'm', size=15, weight='700')
    s.text(130, 200, 'highest', size=13), s.text(240, 236, 'rest', size=13), s.text(350, 278, 'lowest', size=13)
    s.save('lab-spring.svg', PHYS)
    s = Svg(540, 220, 'A balanced metre rule')
    X = lambda cm: 40 + 4.6 * cm  # noqa: E731
    s.rect(X(0), 90, 460, 14, LIGHT, INK, 1.4), s.path(f'M {X(50)} 104 L {X(50) - 16} 136 L {X(50) + 16} 136 Z', INK, 1.5, METAL)
    for cm in range(0, 101, 10):
        s.line(X(cm), 90, X(cm), 97, INK, 1.2), s.text(X(cm), 82, cm, size=11.5)
    for cm, t, c in ((20, 'X', ORANGE), (74, '100 g', BLUE)):
        s.line(X(cm), 104, X(cm), 140, INK, 1.5), s.rect(X(cm) - 26, 140, 52, 28, c, INK, 1.2, .8), s.text(X(cm), 159, t, size=14, color='#ffffff', weight='700')
    for a, b, t in ((20, 50, '30 cm'), (50, 74, '24 cm')):
        arrow(s, X(a), 55, X(b), 55, GREEN, 2), arrow(s, X(b), 55, X(a), 55, GREEN, 2), s.text((X(a) + X(b)) / 2, 45, t, size=14, color=GREEN, weight='700')
    s.text(270, 205, '80 g × 30 cm = 100 g × 24 cm', size=14.5, weight='700')
    s.save('lab-moments.svg', PHYS)
    s = Svg(500, 220, 'Pulling a block')
    s.line(40, 160, 460, 160, INK, 3), s.rect(150, 90, 120, 70, '#fcd34d', INK, 1.6), s.text(210, 130, 'block', size=14, weight='700')
    arrow(s, 270, 125, 390, 125, BLUE, 3), s.text(400, 130, 'pull P', size=14, color=BLUE, anchor='start', weight='700'), arrow(s, 150, 153, 70, 153, RED, 3), s.text(100, 143, 'friction F', size=14, color=RED, weight='700')
    arrow(s, 210, 90, 210, 30, GREEN, 3), s.text(222, 44, 'normal force N', size=14, color=GREEN, anchor='start', weight='700'), arrow(s, 210, 160, 210, 205, INK, 3), s.text(222, 200, 'weight', size=14, anchor='start', weight='700')
    s.save('lab-block.svg', PHYS)
    s = Svg(560, 330, 'The first two resonances of a tube')
    tube(s, 110, 60, 60 + 15.6 * 4.4, 300, 60, 'l₁'), tube(s, 360, 60, 60 + 48.9 * 4.4, 300, 60, 'l₂', quarters=3)
    for x in (140, 390):
        s.line(x - 7, 14, x - 7, 40, INK, 3), s.line(x + 7, 14, x + 7, 40, INK, 3), s.line(x - 7, 40, x + 7, 40, INK, 3)
    s.text(162, 30, 'tuning fork', size=13, anchor='start'), s.text(185, 105, 'a quarter of a wave', size=13, color=BLUE, anchor='start', weight='600'), s.text(435, 170, 'three quarters', size=13, color=BLUE, anchor='start', weight='600'), s.text(435, 188, 'of a wave', size=13, color=BLUE, anchor='start', weight='600')
    s.text(185, 220, 'water', size=13, color=BLUE, anchor='start'), s.text(280, 322, 'l₂ − l₁ is exactly half a wave', size=14, weight='700')
    s.save('lab-tube.svg', PHYS)
    resonance('lab-resonance.svg', 'A resonance curve', RES_F, RES_A, 1.6, 1.5, 1.7, 7.07, (.9, 2.3), (0, 11.5), (1.0, 1.2, 1.4, 1.6, 1.8, 2.0, 2.2), (2, 4, 6, 8, 10), 'driving frequency (Hz)', 'amplitude (cm)')
    s = Svg(520, 230, 'Pushing a swing')
    for x, t, c in ((130, 'pushed in time: it grows', GREEN), (390, 'pushed at any time: it fights you', RED)):
        s.line(x - 60, 24, x + 60, 24, INK, 4)
        for a in ((-40, -28, -14, 0) if c == GREEN else (-12, 0)):
            pendulum(s, x, 24, 140, a, c)
        s.text(x, 212, t, size=13.5, color=c, weight='700')
    s.save('lab-swing.svg', PHYS)


# ------------------------------------------------------------------ lab work 3: heat, and lab work 4: light and viscosity
HEAT_T, HEAT_TH = [0, 60, 120, 180, 240, 300], [25.0, 28.3, 31.4, 34.5, 37.8, 41.0]
COOL_T, COOL_TH = [0, 5, 10, 15, 20], [85.0, 67.4, 55.0, 46.2, 40.0]
SNELL_I, SNELL_R = [20, 30, 40, 50, 60], [13.0, 19.5, 25.5, 30.5, 35.5]
LENS_U, LENS_V = [15, 20, 25, 30, 40], [30.0, 20.0, 16.7, 15.0, 13.3]
BALL_R, BALL_V = [1.0, 1.5, 2.0, 2.5], [.0100, .0226, .0400, .0624]


def lab3():
    near(.150 * 4200 + .100 * 400, 670), near(670 * 8, 5360), shown(5360 / (.2 * 67), '400')
    m, _ = graph('lab-heater-graph.svg', 'Temperature against time', HEAT_T, HEAT_TH, (0, 25), (300, 41), (0, 340), (20, 44), range(0, 301, 60), (25, 30, 35, 40), 'time (s)', 'temperature (°C)', '300 s', '16 °C')
    shown(m, '0.0533'), near(12 * 4, 48), shown(48 / (1.0 * .0533), '901'), near(48 * 300 / 16, 900)
    ex = [t - 25 for t in COOL_TH]
    assert [f'{v:.1f}' for v in ex] == ['60.0', '42.4', '30.0', '21.2', '15.0'] and all(abs(b / a - .707) < .002 for a, b in zip(ex, ex[1:]))
    near(25 + 15 / 2, 32.5)
    si, sr = [round(sin(rad(v)), 3) for v in SNELL_I], [round(sin(rad(v)), 3) for v in SNELL_R]
    assert si == [.342, .5, .643, .766, .866] and sr == [.225, .334, .431, .508, .581], (si, sr)
    m, _ = graph('lab-snell-graph.svg', 'sin i against sin r', sr, si, (0, 0), (.6, .9), (0, .68), (0, 1.02), (0, .1, .2, .3, .4, .5, .6), (.2, .4, .6, .8, 1.0), 'sin r', 'sin i', '0.60', '0.90')
    near(m, 1.5)
    near(1 / (1 / 30 + 1 / 60), 20), near(60 / 30, 2)
    xs, ys = [round(1 / v, 3) for v in LENS_U], [round(1 / v, 3) for v in LENS_V]
    assert xs == [.067, .05, .04, .033, .025] and ys == [.033, .05, .06, .067, .075], (xs, ys)
    m, c = graph('lab-lens-graph.svg', '1/v against 1/u', xs, ys, (0, .1), (.1, 0), (0, .115), (0, .12), (0, .02, .04, .06, .08, .1), (.02, .04, .06, .08, .1), '1/u (per cm)', '1/v (per cm)', None, None, end=.1,
                 extra=lambda s, p: (p.dot(0, .1, 'cuts at 0.10', RED), p.dot(.1, 0, None, RED), p.text(.098, .012, '0.10', RED)))
    near(m, -1), near(1 / c, 10)
    eta = 2 * .001 ** 2 * 9.8 * (7800 - 1260) / (9 * .01)
    shown(eta, '1.42'), near(.2 / 20, .01), near(7800 - 1260, 6540)
    r2 = [r * r for r in BALL_R]
    assert r2 == [1, 2.25, 4, 6.25]
    m, _ = graph('lab-stokes-graph.svg', 'Terminal speed against radius squared', r2, BALL_V, (0, 0), (6, .06), (0, 7), (0, .072), range(0, 8), (.01, .02, .03, .04, .05, .06), 'r² (mm²)', 'terminal speed (m/s)', '6 mm²', '0.060 m/s')
    near(m * 1e6, 10000), shown(2 * 9.8 * 6540 / (9 * 10000), '1.42')
    # quiz
    near((.1 * 4200 * 5) / (.05 * 60), 700), near(50 * 420 / (2 * 21), 500), shown(sin(rad(45)) / sin(rad(28)), '1.51'), near(1 / (1 / 24 + 1 / 12), 8), near(.3 / 12, .025)
    s = Svg(560, 280, 'The method of mixtures')
    for x, fill, t in ((40, '#fecaca', '1. heat the metal'), (330, WATER, '2. drop it in cool water')):
        s.rect(x, 90, 170, 130, '#ffffff', INK, 2), s.rect(x + 1, 125, 168, 94, fill), s.text(x + 85, 250, t, size=14, weight='700')
    s.rect(105, 160, 40, 36, METAL, INK, 1.4), s.line(125, 60, 125, 160, INK, 1.4), s.rect(400, 170, 40, 36, METAL, INK, 1.4)
    s.path('M 135 70 Q 260 5 408 84', ORANGE, 2.5), arrow(s, 400, 78, 414, 92, ORANGE, 2.5), s.text(275, 30, 'quickly!', size=14, color=ORANGE, weight='700')
    s.text(125, 145, '100 °C', size=14, color=RED, weight='700'), s.text(415, 270, 'start 25 °C, end 33 °C', size=13.5, color=BLUE, weight='700'), s.line(480, 40, 480, 190, RED, 3), s.text(480, 34, 'thermometer', size=12.5)
    s.save('lab-mixtures.svg', PHYS)
    s = Svg(500, 260, 'Heating a metal block electrically')
    s.rect(130, 90, 220, 140, METAL, INK, 2, .7), s.rect(180, 50, 24, 150, '#fca5a5', INK, 1.4), s.rect(290, 40, 9, 150, '#ffffff', INK, 1.3), s.rect(292.5, 110, 4, 76, RED)
    s.path('M 187 50 L 187 26 L 60 26 L 60 110', INK, 2), s.path('M 197 50 L 197 38 L 84 38 L 84 110', INK, 2), s.rect(36, 110, 76, 44, LIGHT, INK, 1.5), s.text(74, 130, '12 V', size=13, weight='700'), s.text(74, 147, '4 A', size=13, weight='700')
    s.text(192, 220, 'heater', size=13, weight='600'), s.text(295, 212, 'thermometer', size=13, weight='600'), s.text(365, 150, '1.0 kg block', size=14, anchor='start', weight='700'), s.text(365, 170, 'wrapped in foam', size=12.5, anchor='start')
    s.save('lab-heater.svg', PHYS)
    s = Svg(520, 330, 'A cooling curve')
    p = Plot(s, (62, 40, 425, 230), (0, 34), (0, 95), range(0, 31, 5), (20, 40, 60, 80), xlab=' ')
    f = lambda t: 25 + 60 * .5 ** (t / 10)  # noqa: E731
    p.curve(f), p.seg(0, 25, 34, 25, GREEN), p.text(28, 14, 'room: 25 °C', GREEN)
    for x, y in zip(COOL_T, COOL_TH):
        near(f(x), y, .06), p.dot(x, y)
    p.dot(30, 32.5, '32.5', RED, dx=0, dy=-12, anchor='middle')
    for a, b in ((0, '60'), (10, '30'), (20, '15')):
        p.seg(a, 25, a, f(a), RED), p.text(a + 1.5, 25 + (f(a) - 25) / 2 - 3, b, RED)
    s.text(260, 316, 'time (minutes)', size=14, weight='600'), s.text(14, 24, 'temperature (°C)', size=14, anchor='start', weight='600')
    s.save('lab-cooling.svg', PHYS)
    s = Svg(500, 320, 'Light bends in a glass block')
    x0, y0 = 220, 110
    s.rect(80, y0, 340, 110, '#dbeafe', INK, 1.8, .8), s.line(x0, 30, x0, 220, GREY, 1.4, '6 4')
    i, r = 50, math.degrees(math.asin(sin(rad(50)) / 1.5))
    a = (x0 - 90 * math.tan(rad(i)), y0 - 90)
    b = (x0 + 110 * math.tan(rad(r)), y0 + 110)
    arrow(s, *a, x0, y0, RED, 2.8), s.line(x0, y0, *b, RED, 2.8), arrow(s, *b, b[0] + 70 * math.tan(rad(i)), b[1] + 70, RED, 2.8), s.line(b[0], b[1] - 40, b[0], b[1] + 70, GREY, 1.4, '6 4')
    s.text(x0 - 22, y0 - 44, 'i', size=18, color=ORANGE, weight='700'), s.text(x0 + 16, y0 + 66, 'r', size=18, color=GREEN, weight='700'), s.text(x0 + 6, 28, 'normal: a line at 90° to the surface', size=12.5, anchor='start'), s.text(360, y0 + 60, 'glass', size=15, weight='600'), s.text(360, y0 - 20, 'air', size=15, weight='600')
    s.save('lab-refraction.svg', PHYS)
    s = Svg(560, 250, 'An image made by a lens')
    X, ax = (lambda cm: 200 + 4.6 * cm), 120
    s.line(40, ax, 530, ax, INK, 1.2), s.path(f'M 200 50 Q 216 {ax} 200 190 Q 184 {ax} 200 50 Z', BLUE, 2, '#dbeafe')
    h = 32
    arrow(s, X(-30), ax, X(-30), ax - h, GREEN, 3), arrow(s, X(60), ax, X(60), ax + 2 * h, ORANGE, 3)
    s.line(X(-30), ax - h, X(0), ax - h, RED, 1.8), s.line(X(0), ax - h, X(60), ax + 2 * h, RED, 1.8), s.line(X(-30), ax - h, X(60), ax + 2 * h, RED, 1.8)
    s.circle(X(20), ax, 4, INK), s.text(X(20), ax - 12, 'F', size=14, weight='700')
    s.text(X(-30), ax - h - 10, 'object', size=13, color=GREEN, weight='700'), s.text(X(60) + 8, ax + 40, 'image', size=13, color=ORANGE, anchor='start', weight='700')
    for a, b, t, y in ((-30, 0, 'u = 30 cm', 215), (0, 60, 'v = 60 cm', 215), (0, 20, 'f', ax + 22)):
        arrow(s, X(a), y, X(b), y, GREY, 1.6), arrow(s, X(b), y, X(a), y, GREY, 1.6), s.text((X(a) + X(b)) / 2, y + 18, t, size=13.5, weight='700')
    s.save('lab-lens.svg', PHYS)
    s = Svg(500, 330, 'A ball falling through a thick liquid')
    s.rect(60, 50, 110, 260, '#fef9c3', INK, 2), s.line(60, 50, 170, 50, '#ffffff', 3)
    for y, c in ((80, '#cbd5e1'), (112, '#cbd5e1'), (155, '#94a3b8'), (200, '#94a3b8'), (245, '#94a3b8'), (290, '#94a3b8')):
        s.circle(115, y, 8, c, INK)
    s.line(50, 155, 180, 155, RED, 2.5), s.line(50, 245, 180, 245, RED, 2.5), s.text(188, 160, 'start the clock', size=13, color=RED, anchor='start', weight='700'), s.text(188, 250, 'stop the clock', size=13, color=RED, anchor='start', weight='700'), s.text(188, 100, 'still speeding up', size=12.5, anchor='start'), s.text(188, 205, 'steady speed v', size=13, anchor='start', weight='600')
    s.circle(400, 180, 22, '#94a3b8', INK), arrow(s, 400, 202, 400, 280, INK, 3), s.text(400, 300, 'weight', size=13.5, weight='700'), arrow(s, 388, 159, 388, 110, BLUE, 3), arrow(s, 412, 159, 412, 90, GREEN, 3)
    s.text(374, 128, 'upthrust', size=13, color=BLUE, anchor='end', weight='700'), s.text(420, 82, 'viscous drag', size=13, color=GREEN, weight='700')
    s.save('lab-stokes.svg', PHYS)


if __name__ == '__main__':
    errors()
    graphs()
    lab1(), lab2(), lab3()
    print('100-level errors, graphs and lab work: every number checked')
