"""Draw the pictures for the GEG 413 hand-worked statistics lessons, and check every number in them.

    python3 scripts/diagrams/statistics_geg413.py      # run from the vault root

The lessons are the letter-suffixed parts of mathematics/05-probability-statistics (01a, 03-probability/01a,
04-random-variables-and-distributions/01a to 01d and 04a, 05-inference-and-estimation/01a to 01c), the lessons
that were stubs (multinomial, gamma, covariance and correlation, regression, analysis of variance), the payoff-table
part of operations research (14a) and the GEG 413 question bank. Each worked example is computed once here, the
figures the lessons print are asserted, and the pictures are drawn from the same numbers. No libraries needed:
the chi-square, t and F tail areas are integrated with Simpson's rule. Output: mathematics/images/geg413-*.svg
(and operations-research/images/geg413-*.svg for 14a).
"""
import math
import os
import sys
from fractions import Fraction as Fr
from math import comb, exp, factorial, lgamma, log, pi, sqrt

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from svgkit import INK, Svg  # noqa: E402
from systems_simulation import Plot  # noqa: E402

OUT = os.path.join('mathematics', 'images')
OUT_OR = os.path.join('operations-research', 'images')
BLUE, ORANGE, GREEN, PURPLE, RED, GREY = '#2563eb', '#f59e0b', '#059669', '#7c3aed', '#dc2626', '#6b7280'
LIGHT = '#e5e7eb'
Svg.subscripts = False


def close(a, b, tol=5e-5):
    assert abs(a - b) <= tol, (a, b)


def rd(x, d):
    """Round half up (Python's round() rounds halves to even)."""
    return math.floor(x * 10 ** d + 0.5) / 10 ** d


# ================================================================ probability helpers

def Phi(z):
    return 0.5 * (1 + math.erf(z / sqrt(2)))


def npdf(x, mu=0.0, sd=1.0):
    return exp(-0.5 * ((x - mu) / sd) ** 2) / (sd * sqrt(2 * pi))


def binom(n, p, k):
    return comb(n, k) * p ** k * (1 - p) ** (n - k)


def pois(lam, k):
    return exp(-lam) * lam ** k / factorial(k)


def simpson(f, a, b, n=4000):
    h = (b - a) / n
    s = f(a) + f(b)
    for i in range(1, n):
        s += (4 if i % 2 else 2) * f(a + i * h)
    return s * h / 3


def chi2pdf(x, k):
    return 0.0 if x <= 0 else exp((k / 2 - 1) * log(x) - x / 2 - k / 2 * log(2) - lgamma(k / 2))


def tpdf(x, k):
    return exp(lgamma((k + 1) / 2) - lgamma(k / 2)) / sqrt(k * pi) * (1 + x * x / k) ** (-(k + 1) / 2)


def fpdf(x, a, b):
    if x <= 0:
        return 0.0
    return exp(lgamma((a + b) / 2) - lgamma(a / 2) - lgamma(b / 2) + (a / 2) * log(a / b)
               + (a / 2 - 1) * log(x) - (a + b) / 2 * log(1 + a * x / b))


def upper_point(pdf, alpha, lo, hi, top):
    """The c with area alpha to the right of c (bisection on a Simpson integral)."""
    for _ in range(60):
        m = (lo + hi) / 2
        if simpson(pdf, m, top) > alpha:
            lo = m
        else:
            hi = m
    return (lo + hi) / 2


def gamma_pdf(x, a, lam):
    return 0.0 if x <= 0 else exp(a * log(lam) + (a - 1) * log(x) - lam * x - lgamma(a))


# ================================================================ drawing helpers

def arrow(s, x1, y1, x2, y2, col=INK, w=2):
    s.line(x1, y1, x2, y2, color=col, width=w)
    a = math.atan2(y2 - y1, x2 - x1)
    for d in (0.45, -0.45):
        s.line(x2, y2, x2 - 9 * math.cos(a + d), y2 - 9 * math.sin(a + d), color=col, width=w)


def box(s, x, y, w, h, text, col=BLUE, size=13, sub=None):
    s.rect(x, y, w, h, col, opacity=0.14, stroke=col, width=1.5)
    s.text(x + w / 2, y + (h / 2 + 5 if not sub else h / 2 - 4), text, size=size, weight='bold')
    if sub:
        s.text(x + w / 2, y + h / 2 + 15, sub, size=11, color=GREY)


def table(s, x, y, cols, rows, widths, rh=26, hi=None, size=12, head_col=LIGHT):
    """Draw a table: cols = header strings, rows = lists of strings, hi = {(r, c): colour}."""
    hi = hi or {}
    cx = x
    for c, w in zip(cols, widths):
        s.rect(cx, y, w, rh, head_col, stroke='#9ca3af')
        s.text(cx + w / 2, y + rh / 2 + 5, c, size=size, weight='bold')
        cx += w
    for r, row in enumerate(rows):
        cx = x
        for c, (v, w) in enumerate(zip(row, widths)):
            fill = hi.get((r, c), '#ffffff')
            s.rect(cx, y + (r + 1) * rh, w, rh, fill, stroke='#d1d5db', opacity=0.35 if fill != '#ffffff' else 1)
            s.text(cx + w / 2, y + (r + 1) * rh + rh / 2 + 5, v, size=size)
            cx += w


def fn_pts(f, a, b, n=200):
    return [(a + (b - a) * i / n, f(a + (b - a) * i / n)) for i in range(n + 1)]


def legend(s, x, y, items, gap=150):
    for i, (label, col, dash) in enumerate(items):
        xx = x + i * gap
        s.line(xx, y, xx + 24, y, color=col, width=3, dash=dash)
        s.text(xx + 30, y + 4, label, size=12, anchor='start')


def bar(p, x0, x1, h, col, opacity=0.35):
    (ax, ay), (bx, by) = p.P(x0, h), p.P(x1, p.y0)
    p.s.rect(ax, ay, bx - ax, by - ay, col, stroke=col, width=1.2, opacity=opacity)


def shade(p, f, a, b, col, opacity=0.3, n=120):
    pts = [p.P(a, p.y0)] + [p.P(*q) for q in fn_pts(f, a, b, n)] + [p.P(b, p.y0)]
    d = 'M ' + ' L '.join(f'{x:.1f} {y:.1f}' for x, y in pts) + ' Z'
    p.s.add(f'<path d="{d}" fill="{col}" fill-opacity="{opacity}" stroke="none"/>')


def vline(p, x, col, label=None, dash='5 4', top=None, size=11, dy=-6):
    (px, py0), (_, py1) = p.P(x, p.y0), p.P(x, p.y1 if top is None else top)
    p.s.line(px, py0, px, py1, color=col, width=1.8, dash=dash)
    if label:
        p.s.text(px, py1 + dy, label, size=size, color=col, weight='bold')


def fmt(d):
    return lambda v: f'{v:.{d}f}'


# ================================================================ frequency tables (02-dispersion/01a)

GOALS_X, GOALS_F = [0, 1, 2, 3, 4, 5], [4, 7, 5, 2, 1, 1]
LIFE_F = [5, 12, 18, 10, 5]   # classes 0-10, ..., 40-50
SKEW = [2, 3, 3, 3, 4, 4, 5, 8]


def grouped_median(edges, f, pos):
    cf = 0
    for (lo, hi), fi in zip(zip(edges, edges[1:]), f):
        if cf + fi >= pos:
            return lo + (pos - cf) / fi * (hi - lo)
        cf += fi


def check_freq():
    n = sum(GOALS_F)
    sfx = sum(x * f for x, f in zip(GOALS_X, GOALS_F))
    sfx2 = sum(x * x * f for x, f in zip(GOALS_X, GOALS_F))
    assert (n, sfx, sfx2) == (20, 32, 86)
    m = sfx / n
    close(m, 1.6)
    close(sqrt(sfx2 / n - m * m), 1.319, 5e-4)
    close(sqrt((sfx2 - n * m * m) / (n - 1)), 1.353, 5e-4)
    edges = [0, 10, 20, 30, 40, 50]
    mids = [5, 15, 25, 35, 45]
    n = sum(LIFE_F)
    sfx = sum(x * f for x, f in zip(mids, LIFE_F))
    sfx2 = sum(x * x * f for x, f in zip(mids, LIFE_F))
    assert (n, sfx, sfx2) == (50, 1230, 36450)
    close(sfx / n, 24.6)
    close(grouped_median(edges, LIFE_F, 25), 24.444, 5e-4)
    close(20 + 6 / (6 + 8) * 10, 24.286, 5e-4)
    close(sqrt(sfx2 / n - (sfx / n) ** 2), 11.128, 5e-4)
    close(grouped_median(edges, LIFE_F, 12.5), 16.25)
    close(grouped_median(edges, LIFE_F, 37.5), 32.5)
    dens = [8 / 2, 15 / 3, 20 / 5, 7 / 10]
    assert dens == [4, 5, 4, 0.7]
    m = sum(SKEW) / len(SKEW)
    mom = [sum((x - m) ** k for x in SKEW) / len(SKEW) for k in (2, 3, 4)]
    assert m == 4 and mom == [3, 6.75, 34.5]
    close(mom[1] / mom[0] ** 1.5, 1.299, 5e-4)
    close(mom[2] / mom[0] ** 2, 3.833, 5e-4)
    close((m - 3) / sqrt(3), 0.577, 5e-4)
    close((40 * 12 + 60 * 15) / 100, 13.8)
    # Your turn: the exam frequency table
    xs, fs = range(9), [3, 6, 3, 2, 4, 1, 0, 0, 1]
    n = sum(fs)
    assert (sum(x * f for x, f in zip(xs, fs)), sum(x * x * f for x, f in zip(xs, fs))) == (47, 189)
    m = sum(x * f for x, f in zip(xs, fs)) / n
    v = sum(f * (x - m) ** 2 for x, f in zip(xs, fs)) / n
    close(m, 2.35)
    close(sqrt(v), 1.98, 5e-3)
    close(sqrt(v * n / (n - 1)), 2.03, 5e-3)


def draw_freq():
    s = Svg(640, 330, 'Goals per match: bar chart with the mean, median and mode')
    p = Plot(s, 70, 40, 520, 220, -0.6, 5.6, 0, 8)
    p.axes(range(6), range(0, 9, 2), 'goals in a match, x', 'number of matches, f')
    for x, f in zip(GOALS_X, GOALS_F):
        bar(p, x - 0.3, x + 0.3, f, BLUE)
        s.text(p.P(x, f)[0], p.P(x, f)[1] - 6, str(f), size=12, weight='bold')
    vline(p, 1.6, RED, 'mean 1.6', top=7.6)
    vline(p, 1.0, GREEN, 'median = mode = 1', top=8.2)
    s.text(320, 316, 'n = 20,  Σfx = 32,  Σfx² = 86,  population SD 1.319,  sample SD 1.353', size=12, color=GREY)
    s.save('geg413-freq-goals.svg', OUT)

    s = Svg(660, 360, 'Lifetimes: histogram and ogive with the median and quartiles read off')
    p = Plot(s, 70, 40, 240, 230, 0, 50, 0, 20)
    p.axes(range(0, 51, 10), range(0, 21, 5), 'lifetime (hundreds of hours)', 'frequency')
    for i, f in enumerate(LIFE_F):
        bar(p, 10 * i, 10 * i + 10, f, BLUE)
    vline(p, 24.6, RED, 'mean 24.6', top=19.5)
    s.text(190, 22, 'Histogram', size=13, weight='bold')
    q = Plot(s, 400, 40, 240, 230, 0, 50, 0, 50)
    q.axes(range(0, 51, 10), range(0, 51, 10), 'lifetime (hundreds of hours)', 'cumulative frequency')
    cf = [0, 5, 17, 35, 45, 50]
    q.curve([(10 * i, c) for i, c in enumerate(cf)], GREEN)
    for i, c in enumerate(cf):
        q.dot(10 * i, c, GREEN)
    for pos, val, lab, col in ((12.5, 16.25, 'Q1 16.25', PURPLE), (25, 24.444, 'median 24.44', RED),
                               (37.5, 32.5, 'Q3 32.5', ORANGE)):
        (ax, ay), (bx, by) = q.P(0, pos), q.P(val, pos)
        s.line(ax, ay, bx, by, color=col, width=1.4, dash='4 3')
        s.line(bx, by, bx, q.P(val, 0)[1], color=col, width=1.4, dash='4 3')
    s.text(520, 22, 'Ogive (cumulative frequency)', size=13, weight='bold')
    legend(s, 300, 340, [('Q1 16.25', PURPLE, '4 3'), ('median 24.44', RED, '4 3'), ('Q3 32.5', ORANGE, '4 3')], gap=125)
    s.save('geg413-freq-ogive.svg', OUT)

    s = Svg(640, 320, 'Unequal class widths: plot frequency density, not frequency')
    p = Plot(s, 70, 40, 500, 210, 0, 20, 0, 6)
    p.axes([0, 2, 5, 10, 20], range(0, 7), 'time (minutes)', 'frequency density')
    for (a, b), f in zip([(0, 2), (2, 5), (5, 10), (10, 20)], [8, 15, 20, 7]):
        bar(p, a, b, f / (b - a), GREEN)
        x, y = p.P((a + b) / 2, f / (b - a))
        s.text(x, y - 20, f'{f} ÷ {b - a}', size=11, color=GREY)
        s.text(x, y - 6, f'= {f / (b - a):g}', size=11, weight='bold')
    s.text(320, 300, 'Area of each bar = its frequency. A plain-frequency bar for 10–20 would be 10 times too big.',
           size=12, color=GREY)
    s.save('geg413-freq-density.svg', OUT)

    s = Svg(640, 260, 'A right-skewed data set: mode 3, median 3.5, mean 4')
    p = Plot(s, 60, 40, 540, 120, 1, 9, 0, 3.5)
    p.axes(range(1, 10), [], 'value', '')
    counts = {}
    for x in SKEW:
        counts[x] = counts.get(x, 0) + 1
        p.dot(x, counts[x] - 0.4, BLUE, r=9)
    vline(p, 3, GREEN, 'mode 3', top=3.3)
    vline(p, 3.5, ORANGE, 'median 3.5', top=3.3, dy=-20)
    vline(p, 4, RED, 'mean 4', top=3.3)
    s.text(320, 230, 'm₂ = 3,  m₃ = 6.75,  m₄ = 34.5:  skewness 1.299 (long right tail),  kurtosis 3.833 (> 3)',
           size=12, color=GREY)
    s.text(320, 250, 'The 8 pulls the mean to the right of the mode: mean > median > mode.', size=12, color=GREY)
    s.save('geg413-freq-skew.svg', OUT)


# ================================================================ probability by hand (03-probability/01a)

def check_prob():
    assert 3 * 2 * 4 * 2 == 48
    gg, gy, yg, yy = Fr(6, 10) * Fr(5, 9), Fr(6, 10) * Fr(4, 9), Fr(4, 10) * Fr(6, 9), Fr(4, 10) * Fr(3, 9)
    assert (gg, gy, yg, yy) == (Fr(1, 3), Fr(4, 15), Fr(4, 15), Fr(2, 15)) and gg + gy + yg + yy == 1
    assert yg + yy == Fr(2, 5)
    pa, pb, pab = Fr(6, 10), Fr(4, 10), Fr(2, 10)
    pu = pa + pb - pab
    assert (pab / pb, pab / pa, pu, pa / pu, pab / pu) == (Fr(1, 2), Fr(1, 3), Fr(4, 5), Fr(3, 4), Fr(1, 4))
    assert pab != pa * pb
    pd = 0.5 * 0.01 + 0.3 * 0.02 + 0.2 * 0.03
    close(pd, 0.017)
    close(0.2 * 0.03 / pd, 0.3529, 5e-5)
    close(0.5 * 0.01 / pd, 0.2941, 5e-5)
    close(0.3 * 0.02 / pd, 0.3529, 5e-5)
    pc = 0.6 + 0.4 * 0.25
    close(pc, 0.7)
    close(0.6 / pc, 0.857, 5e-4)
    rel = lambda q: 1 - (1 - q * q) * (1 - q)
    close(rel(0.5), 0.625)
    close(rel(0.9), 0.981, 5e-4)
    close(0.75 / (0.75 + 0.25 * 0.2), 0.9375)       # 2024/25 Q4b


def draw_prob():
    s = Svg(640, 150, 'Counting outcomes: multiply the number of choices at each stage')
    stages = [('3', 'body styles'), ('2', 'engines'), ('4', 'colours'), ('2', 'trims')]
    for i, (n, lab) in enumerate(stages):
        box(s, 20 + i * 130, 40, 100, 60, n, BLUE, size=20, sub=lab)
        if i < 3:
            s.text(20 + i * 130 + 115, 76, '×', size=20, weight='bold')
    s.text(565, 76, '= 48', size=22, weight='bold', color=GREEN)
    s.text(320, 130, 'Each car is one path that makes one choice at every stage.', size=12, color=GREY)
    s.save('geg413-prob-count.svg', OUT)

    s = Svg(640, 340, 'Tree for drawing one ball into each hand from 6 green and 4 yellow')
    root = (60, 170)
    firsts = [('G', 90, '6/10', GREEN), ('Y', 250, '4/10', ORANGE)]
    outs = {'G': [('G', '5/9', '1/3'), ('Y', '4/9', '4/15')], 'Y': [('G', '6/9', '4/15'), ('Y', '3/9', '2/15')]}
    for c, y, pr, col in firsts:
        s.line(root[0], root[1], 230, y, color=col, width=2.2)
        s.text(140, (root[1] + y) / 2 - 8, pr, size=12, weight='bold', color=col)
        s.circle(240, y, 14, col)
        s.text(240, y + 5, c, size=13, color='#ffffff', weight='bold')
        for j, (c2, pr2, joint) in enumerate(outs[c]):
            y2 = y - 40 + 80 * j
            col2 = GREEN if c2 == 'G' else ORANGE
            s.line(254, y, 420, y2, color=col2, width=2.2)
            s.text(335, (y + y2) / 2 - 8, pr2, size=12, weight='bold', color=col2)
            s.circle(430, y2, 14, col2)
            s.text(430, y2 + 5, c2, size=13, color='#ffffff', weight='bold')
            s.text(460, y2 + 5, f'{c}{c2}:  {joint}', size=13, anchor='start', weight='bold')
    s.circle(*root, 6, INK)
    s.text(240, 22, 'left hand', size=12, color=GREY)
    s.text(430, 22, 'right hand', size=12, color=GREY)
    s.text(320, 330, 'Left hand yellow = {YG, YY}: 4/15 + 2/15 = 2/5. The four outcomes add to 1.', size=12, color=GREY)
    s.save('geg413-prob-tree.svg', OUT)

    s = Svg(640, 290, 'Venn diagram with P(A) = 0.6, P(B) = 0.4 and P(A and B) = 0.2')
    s.rect(30, 30, 580, 210, '#f9fafb', stroke='#9ca3af')
    s.add(f'<circle cx="250" cy="135" r="95" fill="{BLUE}" fill-opacity="0.2" stroke="{BLUE}" stroke-width="2"/>')
    s.add(f'<circle cx="380" cy="135" r="85" fill="{ORANGE}" fill-opacity="0.2" stroke="{ORANGE}" stroke-width="2"/>')
    s.text(200, 140, '0.4', size=18, weight='bold')
    s.text(318, 140, '0.2', size=18, weight='bold')
    s.text(420, 140, '0.2', size=18, weight='bold')
    s.text(570, 225, '0.2', size=16, weight='bold', color=GREY)
    s.text(180, 60, 'A', size=18, weight='bold', color=BLUE)
    s.text(450, 70, 'B', size=18, weight='bold', color=ORANGE)
    for i, txt in enumerate(['P(A | B) = 0.2/0.4 = 1/2', 'P(B | A) = 0.2/0.6 = 1/3', 'P(A or B) = 0.8']):
        s.text(120 + 200 * i, 262, txt, size=12)
    for i, txt in enumerate(['P(A | A or B) = 0.6/0.8 = 3/4', 'P(A and B | A or B) = 0.2/0.8 = 1/4']):
        s.text(180 + 280 * i, 282, txt, size=12)
    s.save('geg413-prob-venn.svg', OUT)

    s = Svg(660, 300, "Bayes' theorem as areas: where the defective parts come from")
    p = Plot(s, 70, 40, 540, 170, 0, 1, 0, 0.035)
    p.axes([0, 0.5, 0.8, 1.0], [0, 0.01, 0.02, 0.03], 'share of all parts by supplier', 'defect rate', xfmt=fmt(1), yfmt=fmt(2))
    for (a, b), r, lab, col, share in (((0, .5), .01, 'S1', BLUE, '0.005'), ((.5, .8), .02, 'S2', GREEN, '0.006'),
                                       ((.8, 1), .03, 'S3', ORANGE, '0.006')):
        bar(p, a, b, r, col, opacity=0.45)
        x, y = p.P((a + b) / 2, r)
        s.text(x, y - 8, f'{lab}: area {share}', size=12, weight='bold')
    s.text(330, 268, 'P(D) = 0.005 + 0.006 + 0.006 = 0.017;  P(S3 | D) = 0.006 / 0.017 = 0.3529:', size=12)
    s.text(330, 286, 'S3 makes only 20% of the parts but 35% of the defectives.', size=12, color=GREY)
    s.save('geg413-prob-bayes.svg', OUT)

    s = Svg(640, 230, 'Switches 1 and 2 in series, in parallel with switch 3')
    s.circle(60, 110, 6, INK)
    s.text(60, 135, 'a', size=14, weight='bold')
    s.circle(580, 110, 6, INK)
    s.text(580, 135, 'b', size=14, weight='bold')
    s.line(60, 110, 120, 110, width=2)
    s.line(520, 110, 580, 110, width=2)
    s.line(120, 60, 120, 170, width=2)
    s.line(520, 60, 520, 170, width=2)
    s.line(120, 60, 200, 60, width=2)
    box(s, 200, 40, 80, 40, 'switch 1', BLUE, size=12)
    s.line(280, 60, 360, 60, width=2)
    box(s, 360, 40, 80, 40, 'switch 2', BLUE, size=12)
    s.line(440, 60, 520, 60, width=2)
    s.line(120, 170, 280, 170, width=2)
    box(s, 280, 150, 80, 40, 'switch 3', ORANGE, size=12)
    s.line(360, 170, 520, 170, width=2)
    s.text(320, 215, 'P(path) = 1 − (1 − p²)(1 − p);  it is 0.625 at p = 0.5 and 0.981 at p = 0.9', size=12)
    s.save('geg413-prob-network.svg', OUT)


# ================================================================ random variables by hand (04/01a)

def solve_inc(F, target, lo, hi):
    for _ in range(80):
        m = (lo + hi) / 2
        if F(m) < target:
            lo = m
        else:
            hi = m
    return (lo + hi) / 2


def check_rv():
    xs, ps = [0, 1, 2], [0.3, 0.6, 0.1]
    m = sum(x * q for x, q in zip(xs, ps))
    ex2 = sum(x * x * q for x, q in zip(xs, ps))
    close(m, 0.8)
    close(ex2, 1.0)
    close(ex2 - m * m, 0.36)
    k = Fr(3, 32)
    F2 = lambda x: k * (2 * x * x - Fr(x ** 3, 3))
    assert F2(4) == 1 and F2(2) - F2(1) == Fr(11, 32)
    close(simpson(lambda x: x * 3 / 32 * x * (4 - x), 0, 4), 2)
    close(simpson(lambda x: x * x * 3 / 32 * x * (4 - x), 0, 4), 4.8)
    # piecewise
    assert Fr(2, 4) + Fr(1, 2) == 1
    close(simpson(lambda x: x / 4, 0, 2) + simpson(lambda x: x / 2, 2, 3), 1.75)
    F4 = lambda x: 4 * x ** 3 - 3 * x ** 4
    close(simpson(lambda x: x * 12 * x * x * (1 - x), 0, 1), 0.6)
    close(simpson(lambda x: x * x * 12 * x * x * (1 - x), 0, 1), 0.4)
    close(solve_inc(F4, 0.5, 0, 1), 0.6143, 5e-5)
    close(solve_inc(F4, 0.95, 0, 1), 0.9024, 5e-5)
    # Your turn: 2019/20 Q1 rainfall cdf, F(1.5) = 1/3 + 2(0.5)/3 = 2/3
    assert Fr(1, 3) + Fr(2, 3) * Fr(1, 2) == Fr(2, 3)


def draw_rv():
    s = Svg(660, 300, 'A discrete random variable: its pmf and its step cdf')
    p = Plot(s, 60, 40, 230, 190, -0.5, 2.5, 0, 0.7)
    p.axes([0, 1, 2], [0, 0.2, 0.4, 0.6], 'x', 'p(x)', yfmt=fmt(1))
    for x, q in zip([0, 1, 2], [0.3, 0.6, 0.1]):
        a, b = p.P(x, 0), p.P(x, q)
        s.line(a[0], a[1], b[0], b[1], color=BLUE, width=4)
        p.dot(x, q, BLUE)
        s.text(b[0] + 22, b[1] + 4, f'{q}', size=12, weight='bold')
    vline(p, 0.8, RED, 'mean 0.8', top=0.66)
    q = Plot(s, 390, 40, 240, 190, -0.5, 2.8, 0, 1.1)
    q.axes([0, 1, 2], [0, 0.3, 0.9, 1.0], 'x', 'F(x)', yfmt=fmt(1))
    for a, b, h in ((-0.5, 0, 0), (0, 1, 0.3), (1, 2, 0.9), (2, 2.8, 1.0)):
        q.curve([(a, h), (b, h)], GREEN, width=3)
        if a >= 0:
            q.dot(a, h, GREEN)
    s.text(175, 22, 'pmf', size=13, weight='bold')
    s.text(510, 22, 'cdf: jumps of 0.3, 0.6, 0.1', size=13, weight='bold')
    s.text(330, 290, 'E(X) = 0.8,  E(X²) = 1.0,  Var(X) = 1.0 − 0.64 = 0.36', size=12, color=GREY)
    s.save('geg413-rv-pmf.svg', OUT)

    s = Svg(640, 300, 'The pdf f(x) = 3x(4 − x)/32 with P(1 < X < 2) shaded')
    p = Plot(s, 70, 40, 520, 200, 0, 4, 0, 0.45)
    p.axes(range(5), [0, 0.1, 0.2, 0.3, 0.4], 'x', 'f(x)', yfmt=fmt(1))
    f = lambda x: 3 / 32 * x * (4 - x)
    shade(p, f, 1, 2, BLUE, 0.35)
    p.curve(fn_pts(f, 0, 4), BLUE)
    x, y = p.P(1.5, 0.15)
    s.text(x, y, '11/32', size=14, weight='bold')
    vline(p, 2, RED, 'mean 2 (symmetry)', top=0.42)
    s.text(320, 290, 'k = 3/32 makes the total area 1;  E(X²) = 4.8,  Var(X) = 4.8 − 4 = 0.8', size=12, color=GREY)
    s.save('geg413-rv-k.svg', OUT)

    s = Svg(660, 300, 'A piecewise pdf and its cdf')
    p = Plot(s, 60, 40, 230, 190, -0.5, 3.5, 0, 0.6)
    p.axes([0, 1, 2, 3], [0, 0.25, 0.5], 'x', 'f(x)', yfmt=fmt(2))
    bar(p, 0, 2, 0.25, BLUE)
    bar(p, 2, 3, 0.5, ORANGE)
    s.text(*p.P(1, 0.3), 'area 1/2', size=12, weight='bold')
    s.text(*p.P(2.5, 0.55), 'area 1/2', size=12, weight='bold')
    q = Plot(s, 390, 40, 240, 190, -0.5, 3.5, 0, 1.1)
    q.axes([0, 1, 2, 3], [0, 0.5, 1.0], 'x', 'F(x)', yfmt=fmt(1))
    q.curve([(-0.5, 0), (0, 0), (2, 0.5), (3, 1), (3.5, 1)], GREEN)
    q.dot(2, 0.5, RED)
    s.text(q.P(2, 0.5)[0] + 40, q.P(2, 0.5)[1] + 4, 'median 2', size=12, color=RED, weight='bold')
    s.text(175, 22, 'f: 1/4 on (0, 2), 1/2 on (2, 3)', size=13, weight='bold')
    s.text(510, 22, 'F: x/4, then 1/2 + (x − 2)/2', size=13, weight='bold')
    s.text(330, 290, 'The cdf is continuous; its slope changes where the pdf jumps.  E(X) = 0.5 + 1.25 = 1.75', size=12, color=GREY)
    s.save('geg413-rv-piecewise.svg', OUT)

    s = Svg(640, 300, 'The pdf 12x²(1 − x): mean, median, mode and 95th percentile')
    p = Plot(s, 70, 40, 520, 200, 0, 1, 0, 2.0)
    p.axes([0, 0.2, 0.4, 0.6, 0.8, 1.0], [0, 0.5, 1.0, 1.5, 2.0], 'x', 'f(x)', xfmt=fmt(1), yfmt=fmt(1))
    f = lambda x: 12 * x * x * (1 - x)
    shade(p, f, 0.9024, 1, ORANGE, 0.45)
    p.curve(fn_pts(f, 0, 1), BLUE)
    vline(p, 0.6, RED, top=1.95)
    vline(p, 0.6143, PURPLE, top=1.95)
    vline(p, 2 / 3, GREEN, top=1.95)
    vline(p, 0.9024, ORANGE, top=1.95)
    legend(s, 90, 22, [('mean 0.6', RED, '5 4'), ('median 0.614', PURPLE, '5 4'), ('mode 2/3', GREEN, '5 4'),
                       ('95th percentile 0.902', ORANGE, '5 4')], gap=125)
    s.text(320, 290, 'Left skew: mean < median < mode.  Var(X) = 0.4 − 0.36 = 0.04.  The shaded tail has area 0.05.',
           size=12, color=GREY)
    s.save('geg413-rv-percentile.svg', OUT)


# ================================================================ moment-generating functions (04/01b)

def deriv(f, x, h=1e-4):
    return (f(x + h) - f(x - h)) / (2 * h)


def deriv2(f, x, h=1e-3):
    return (f(x + h) - 2 * f(x) + f(x - h)) / (h * h)


def check_mgf():
    M = lambda t: 0.2 + 0.5 * exp(t) + 0.3 * exp(2 * t)
    close(deriv(M, 0), 1.1, 1e-6)
    close(deriv2(M, 0), 1.7, 1e-5)
    close(1.7 - 1.1 ** 2, 0.49)
    Mb = lambda t: (0.3 * exp(t) + 0.7) ** 8
    close(deriv(Mb, 0), 2.4, 1e-6)
    close(deriv2(Mb, 0) - 2.4 ** 2, 1.68, 1e-4)
    Mp = lambda t: exp(3 * (exp(t) - 1))
    close(deriv(Mp, 0), 3, 1e-6)
    close(deriv2(Mp, 0) - 9, 3, 1e-4)
    Me = lambda t: 2 / (2 - t)
    close(deriv(Me, 0), 0.5, 1e-6)
    close(deriv2(Me, 0), 0.5, 1e-4)
    Mn = lambda t: exp(3 * t + 8 * t * t)
    close(deriv(Mn, 0), 3, 1e-6)
    close(deriv2(Mn, 0) - 9, 16, 1e-3)
    Mc = math.cosh
    close(deriv(Mc, 0), 0, 1e-9)
    close(deriv2(Mc, 0), 1, 1e-5)
    for k in range(6):   # the convolution of Poisson(2) and Poisson(3) is Poisson(5)
        close(sum(pois(2, j) * pois(3, k - j) for j in range(k + 1)), pois(5, k), 1e-12)
    Mg = lambda t: 0.25 * exp(t) / (1 - 0.75 * exp(t))
    close(deriv(Mg, 0), 4, 1e-5)
    close(deriv2(Mg, 0) - 16, 12, 1e-2)


def draw_mgf():
    s = Svg(640, 300, 'The mgf M(t) = 0.2 + 0.5e^t + 0.3e^2t and its tangent at t = 0')
    p = Plot(s, 70, 40, 520, 200, -1, 1, 0, 3.5)
    p.axes([-1, -0.5, 0, 0.5, 1], [0, 1, 2, 3], 't', 'M(t)', xfmt=fmt(1))
    M = lambda t: 0.2 + 0.5 * exp(t) + 0.3 * exp(2 * t)
    p.curve(fn_pts(M, -1, 1), BLUE)
    p.curve([(-0.9, 1 - 0.99), (1, 1 + 1.1)], RED, width=2, dash='6 4')
    p.dot(0, 1, INK)
    s.text(*p.P(-0.55, 1.6), 'M(0) = 1 always', size=12, weight='bold')
    s.text(*p.P(0.62, 1.25), "slope M'(0) = 1.1 = E(X)", size=12, color=RED, weight='bold')
    s.text(320, 290, "M''(0) = 1.7 = E(X²), so Var(X) = 1.7 − 1.21 = 0.49", size=12, color=GREY)
    s.save('geg413-mgf-tangent.svg', OUT)

    s = Svg(660, 300, 'Poisson(2) plus an independent Poisson(3) is Poisson(5)')
    p = Plot(s, 70, 50, 540, 180, -0.6, 12.6, 0, 0.3)
    p.axes(range(0, 13), [0, 0.1, 0.2, 0.3], 'count', 'probability', yfmt=fmt(1))
    for k in range(13):
        bar(p, k - 0.38, k - 0.13, pois(2, k), BLUE, 0.5)
        bar(p, k - 0.12, k + 0.13, pois(3, k), GREEN, 0.5)
        bar(p, k + 0.14, k + 0.39, pois(5, k), ORANGE, 0.6)
    s.rect(300, 22, 14, 10, BLUE, opacity=0.5)
    s.text(320, 32, 'Poisson(2)', size=12, anchor='start')
    s.rect(410, 22, 14, 10, GREEN, opacity=0.5)
    s.text(430, 32, 'Poisson(3)', size=12, anchor='start')
    s.rect(520, 22, 14, 10, ORANGE, opacity=0.6)
    s.text(540, 32, 'Poisson(5)', size=12, anchor='start')
    s.text(330, 290, 'exp(2(eᵗ − 1)) × exp(3(eᵗ − 1)) = exp(5(eᵗ − 1)): multiply the mgfs and read off the new λ.', size=12, color=GREY)
    s.save('geg413-mgf-poisson-sum.svg', OUT)

    s = Svg(640, 300, 'The fair ±1 bet: M(t) = cosh t and its Taylor series')
    p = Plot(s, 70, 40, 520, 200, -2, 2, 0, 4)
    p.axes([-2, -1, 0, 1, 2], [0, 1, 2, 3, 4], 't', 'M(t)')
    p.curve(fn_pts(math.cosh, -2, 2), BLUE)
    p.curve(fn_pts(lambda t: 1 + t * t / 2, -2, 2), ORANGE, dash='6 4')
    legend(s, 120, 30, [('cosh t = (eᵗ + e⁻ᵗ)/2', BLUE, None), ('1 + t²/2!', ORANGE, '6 4')], gap=230)
    s.text(320, 290, 'cosh t = 1 + t²/2! + t⁴/4! + …: no odd powers, so E(X), E(X³), … are 0 and every even moment is 1.',
           size=12, color=GREY)
    s.save('geg413-mgf-cosh.svg', OUT)

    s = Svg(660, 300, 'Two distributions identified from their mgfs')
    p = Plot(s, 60, 50, 240, 180, -0.5, 8.5, 0, 0.35)
    p.axes(range(0, 9), [0, 0.1, 0.2, 0.3], 'x', 'p(x)', yfmt=fmt(1))
    for k in range(9):
        bar(p, k - 0.3, k + 0.3, binom(8, 0.3, k), BLUE, 0.5)
    vline(p, 2.4, RED, 'mean 2.4', top=0.33)
    s.text(180, 26, '(0.3eᵗ + 0.7)⁸: binomial n = 8, p = 0.3', size=12, weight='bold')
    q = Plot(s, 390, 50, 240, 180, -10, 16, 0, 0.11)
    q.axes([-9, -5, -1, 3, 7, 11, 15], [0, 0.05, 0.1], 'x', 'f(x)', yfmt=fmt(2))
    q.curve(fn_pts(lambda x: npdf(x, 3, 4), -10, 16), GREEN)
    vline(q, 3, RED, 'μ = 3', top=0.105)
    s.text(510, 26, 'exp(3t + 8t²): normal, μ = 3, σ² = 16', size=12, weight='bold')
    s.text(330, 290, 'Binomial: variance np(1 − p) = 1.68.  Normal: σ = 4, so the curve spans about −9 to 15 (μ ± 3σ).',
           size=12, color=GREY)
    s.save('geg413-mgf-identify.svg', OUT)


# ================================================================ discrete distributions (04/01c)

def p_two_or_more(n, p):
    return 1 - (1 - p) ** n - n * p * (1 - p) ** (n - 1)


def check_discrete():
    close(binom(8, 0.9, 8), 0.4305, 5e-5)
    close(binom(8, 0.9, 8) + binom(8, 0.9, 7), 0.8131, 5e-5)
    close(sum(binom(8, 0.9, k) for k in range(9)), 1, 1e-12)
    close(8 * 0.9, 7.2)
    close(8 * 0.9 * 0.1, 0.72)
    close(0.8 ** 2 * 0.2, 0.128)
    close(1 - 0.8 ** 3, 0.488)
    close(1 / 0.2, 5)
    close(0.8 / 0.04, 20)
    close(pois(4, 0), 0.0183, 5e-5)
    close(sum(pois(4, k) for k in range(3)), 0.2381, 5e-5)
    close(1 - sum(pois(4, k) for k in range(3)), 0.7619, 5e-5)
    close(binom(500, 0.004, 3), 0.18081, 5e-6)
    close(pois(2, 3), 0.18045, 5e-6)
    n = 2
    while p_two_or_more(n + 1, 0.005) <= 0.1:
        n += 1
    assert n == 106
    close(p_two_or_more(106, 0.005), 0.0991, 5e-5)
    close(p_two_or_more(107, 0.005), 0.1006, 5e-5)
    # Your turn: 2019/20 Q3c, Poisson with 6 expected
    close(1 - exp(-6) * (1 + 6 + 18), 0.938, 5e-4)


def draw_discrete():
    s = Svg(660, 300, 'Binomial n = 8, p = 0.9 and geometric p = 0.2')
    p = Plot(s, 60, 50, 240, 180, -0.5, 8.5, 0, 0.5)
    p.axes(range(9), [0, 0.1, 0.2, 0.3, 0.4, 0.5], 'parts that pass, x', 'p(x)', yfmt=fmt(1))
    for k in range(9):
        bar(p, k - 0.3, k + 0.3, binom(8, 0.9, k), ORANGE if k >= 7 else BLUE, 0.55)
    s.text(*p.P(5.2, 0.42), 'P(X ≥ 7) = 0.8131', size=12, color=ORANGE, weight='bold')
    s.text(180, 26, 'Binomial: mean 7.2, variance 0.72', size=12, weight='bold')
    q = Plot(s, 390, 50, 240, 180, 0.5, 10.5, 0, 0.25)
    q.axes(range(1, 11), [0, 0.1, 0.2], 'trial of first success, x', 'p(x)', yfmt=fmt(1))
    for k in range(1, 11):
        bar(q, k - 0.3, k + 0.3, 0.8 ** (k - 1) * 0.2, GREEN if k <= 3 else BLUE, 0.55)
    s.text(*q.P(6.5, 0.2), 'P(X ≤ 3) = 0.488', size=12, color=GREEN, weight='bold')
    s.text(510, 26, 'Geometric: mean 5, variance 20', size=12, weight='bold')
    s.text(330, 290, 'Each geometric bar is 0.8 times the one before: the probabilities form a geometric series.', size=12, color=GREY)
    s.save('geg413-disc-binom-geom.svg', OUT)

    s = Svg(640, 310, 'Poisson with mean 4: P(X ≤ 2) and P(X > 2)')
    p = Plot(s, 70, 40, 520, 200, -0.6, 12.6, 0, 0.22)
    p.axes(range(13), [0, 0.05, 0.1, 0.15, 0.2], 'calls in an hour, x', 'p(x)', yfmt=fmt(2))
    for k in range(13):
        bar(p, k - 0.32, k + 0.32, pois(4, k), GREEN if k <= 2 else BLUE, 0.55)
    s.text(*p.P(1, 0.2), 'P(X ≤ 2) = 0.2381', size=12, color=GREEN, weight='bold')
    s.text(*p.P(8, 0.17), 'P(X > 2) = 0.7619', size=12, color=BLUE, weight='bold')
    s.text(320, 300, 'P(0) = e⁻⁴ = 0.0183;  P(X ≤ 2) = e⁻⁴(1 + 4 + 8) = 13e⁻⁴', size=12, color=GREY)
    s.save('geg413-disc-poisson.svg', OUT)

    s = Svg(660, 300, 'Binomial (500, 0.004) against Poisson (2), and choosing a box size')
    p = Plot(s, 60, 50, 240, 180, -0.5, 8.5, 0, 0.3)
    p.axes(range(9), [0, 0.1, 0.2, 0.3], 'defective chips, x', 'p(x)', yfmt=fmt(1))
    for k in range(9):
        bar(p, k - 0.35, k, binom(500, 0.004, k), BLUE, 0.55)
        bar(p, k, k + 0.35, pois(2, k), ORANGE, 0.55)
    s.text(180, 26, 'blue binomial, orange Poisson', size=12, weight='bold')
    s.text(*p.P(5.6, 0.2), 'P(3): 0.18081 vs 0.18045', size=11, weight='bold')
    q = Plot(s, 390, 50, 240, 180, 0, 200, 0, 0.3)
    q.axes([0, 50, 100, 150, 200], [0, 0.1, 0.2, 0.3], 'items in the box, n', 'P(2 or more defective)', yfmt=fmt(1))
    q.curve([(n, p_two_or_more(n, 0.005)) for n in range(2, 201)], GREEN)
    q.curve([(0, 0.1), (200, 0.1)], RED, width=1.5, dash='5 4')
    q.dot(106, p_two_or_more(106, 0.005), RED)
    s.text(*q.P(60, 0.15), 'n = 106: P = 0.0991', size=12, color=RED, weight='bold')
    s.text(510, 26, 'p = 0.005; limit 0.1', size=12, weight='bold')
    s.text(330, 290, 'np = 2 in both panels on the left; at n = 107 the box would pass the limit (0.1006).', size=12, color=GREY)
    s.save('geg413-disc-approx-box.svg', OUT)


# ================================================================ continuous distributions (04/01d)

def check_continuous():
    close(5 / 15, 1 / 3)
    close(7.5, (0 + 15) / 2)
    close(15 ** 2 / 12, 18.75)
    close(exp(-3000 / 2000), 0.2231, 5e-5)
    close(exp(-3000 / 2000) / exp(-1000 / 2000), 0.3679, 5e-5)
    close(2000 * log(2), 1386.3, 0.05)
    close(Phi(2) - Phi(-1.5), 0.9104, 5e-5)
    z95 = solve_inc(Phi, 0.95, 0, 3)
    close(z95, 1.645, 5e-4)
    close(100 + 2 * z95, 103.29, 5e-3)
    surv = 1 - 1.5 ** 3 / 8
    close(surv, 0.578125, 1e-12)
    close(surv ** 4, 0.1117, 5e-5)
    close(1 - surv ** 4, 0.8883, 5e-5)
    close(simpson(npdf, -10, 10), 1, 1e-9)
    # Your turn: 2025/26 Q4b, uniform on [2, 10]
    assert Fr(7 - 4, 8) == Fr(3, 8) and Fr(64, 12) == Fr(16, 3)


def draw_continuous():
    s = Svg(660, 300, 'Uniform waiting time and the exponential lifetime')
    p = Plot(s, 60, 50, 240, 170, -2, 17, 0, 0.1)
    p.axes([0, 5, 10, 15], [0, 0.05, 0.1], 'wait (minutes)', 'f(x)', yfmt=fmt(2))
    bar(p, 0, 15, 1 / 15, BLUE, 0.2)
    bar(p, 5, 10, 1 / 15, BLUE, 0.5)
    s.text(*p.P(7.5, 0.08), 'P(5 < X < 10) = 1/3', size=12, weight='bold')
    s.text(180, 26, 'Uniform on 0–15: f = 1/15', size=12, weight='bold')
    q = Plot(s, 390, 50, 240, 170, 0, 8000, 0, 0.0005)
    q.axes([0, 2000, 4000, 6000, 8000], [0, 0.00025, 0.0005], 'lifetime (hours)', 'f(x)', yfmt=lambda v: '0' if v == 0 else f'{v * 1e4:g}e-4')
    f = lambda x: exp(-x / 2000) / 2000
    shade(q, f, 3000, 8000, ORANGE, 0.45)
    q.curve(fn_pts(f, 0, 8000), GREEN)
    vline(q, 1386.3, PURPLE, 'median 1386', top=0.00048)
    s.text(*q.P(5200, 0.00016), 'P(X > 3000) = 0.2231', size=12, color=ORANGE, weight='bold')
    s.text(510, 26, 'Exponential, mean 2000 h', size=12, weight='bold')
    s.text(330, 290, 'Uniform: mean 7.5, variance 18.75.  Exponential: P(X > 3000 | X > 1000) = e⁻¹ = 0.3679, memoryless.',
           size=12, color=GREY)
    s.save('geg413-cont-unif-exp.svg', OUT)

    s = Svg(640, 310, 'Normal with mean 100 and SD 2: P(97 < X < 104) and the 95th percentile')
    p = Plot(s, 70, 40, 520, 200, 92, 108, 0, 0.22)
    p.axes(range(92, 109, 2), [0, 0.1, 0.2], 'x', 'f(x)', yfmt=fmt(1))
    f = lambda x: npdf(x, 100, 2)
    shade(p, f, 97, 104, BLUE, 0.35)
    p.curve(fn_pts(f, 92, 108), BLUE)
    vline(p, 103.29, RED, top=0.12)
    s.text(p.P(103.6, 0.1)[0], p.P(103.6, 0.1)[1], '95th percentile 103.29', size=11, color=RED, weight='bold', anchor='start')
    s.text(*p.P(99.4, 0.06), '0.9104', size=14, weight='bold')
    s.text(320, 300, 'z = (97 − 100)/2 = −1.5 and (104 − 100)/2 = 2:  Φ(2) − Φ(−1.5) = 0.97725 − 0.06681 = 0.9104',
           size=12, color=GREY)
    s.save('geg413-cont-normal.svg', OUT)

    s = Svg(660, 300, 'Lifetime pdf 3x²/8 and four independent bulbs')
    p = Plot(s, 60, 50, 260, 170, 0, 2, 0, 1.6)
    p.axes([0, 0.5, 1, 1.5, 2], [0, 0.5, 1, 1.5], 'lifetime (thousand hours)', 'f(x)', xfmt=fmt(1), yfmt=fmt(1))
    f = lambda x: 3 * x * x / 8
    shade(p, f, 1.5, 2, GREEN, 0.45)
    p.curve(fn_pts(f, 0, 2), GREEN)
    s.text(*p.P(0.9, 1.0), 'P(X > 1.5) = 0.578', size=12, color=GREEN, weight='bold')
    for i in range(4):
        box(s, 400 + i * 62, 80, 50, 50, '0.578', GREEN, size=12)
    s.text(522, 60, 'each bulb survives 1500 h', size=12, weight='bold')
    s.text(522, 160, 'all four: 0.578125⁴ = 0.1117', size=13, weight='bold')
    s.text(522, 185, 'at least one fails: 1 − 0.1117 = 0.8883', size=13, weight='bold', color=RED)
    s.text(330, 290, 'Independence turns one area into a power: multiply the single-bulb probability.', size=12, color=GREY)
    s.save('geg413-cont-bulbs.svg', OUT)


# ================================================================ multinomial (04/02)

def multinom(xs, ps):
    n = sum(xs)
    c = factorial(n)
    for x in xs:
        c //= factorial(x)
    pr = 1.0
    for x, q in zip(xs, ps):
        pr *= q ** x
    return c, c * pr


def check_multinomial():
    c, pr = multinom([1] * 6, [1 / 6] * 6)
    assert c == 720
    close(pr, 0.015432, 5e-7)
    c, pr = multinom([7, 2, 1], [0.7, 0.2, 0.1])
    assert c == 360
    close(pr, 0.11859, 5e-6)
    c, pr = multinom([2, 1, 2], [0.5, 0.1, 0.4])
    assert c == 30
    close(pr, 0.12)
    close(10 * 0.7 * 0.3, 2.1)
    close(10 * 0.2 * 0.8, 1.6)
    close(10 * 0.1 * 0.9, 0.9)
    close(-10 * 0.7 * 0.2, -1.4)
    close(-1.4 / sqrt(2.1 * 1.6), -0.7638, 5e-5)
    close(binom(10, 0.7, 7), 0.26683, 5e-6)
    total = sum(multinom([a, b, 10 - a - b], [0.7, 0.2, 0.1])[1] for a in range(11) for b in range(11 - a))
    close(total, 1, 1e-12)
    close(sum(multinom([7, b, 3 - b], [0.7, 0.2, 0.1])[1] for b in range(4)), binom(10, 0.7, 7), 1e-12)
    # Your turn: 4 children, blood groups O, A, B, AB with 0.45, 0.4, 0.1, 0.05; two O, one A, one B
    c, pr = multinom([2, 1, 1, 0], [0.45, 0.4, 0.1, 0.05])
    assert c == 12
    close(pr, 0.0972, 5e-5)


def draw_multinomial():
    s = Svg(660, 230, 'A multinomial probability is (number of orderings) × (probability of one ordering)')
    rows = [('six dice, one of each face', '6!/(1!·…·1!) = 720', '(1/6)⁶', '0.015432'),
            ('5 cars: 2 red, 1 amber, 2 green', '5!/(2!1!2!) = 30', '0.5²·0.1·0.4² = 0.004', '0.12')]
    table(s, 20, 40, ['outcome', 'orderings', 'one ordering', 'probability'], [list(r) for r in rows],
          [210, 160, 170, 100], rh=40, size=12, hi={(0, 3): GREEN, (1, 3): GREEN})
    s.text(330, 200, 'Every ordering with the same counts has the same probability, so count them and multiply.',
           size=12, color=GREY)
    s.save('geg413-multi-orderings.svg', OUT)

    s = Svg(640, 400, 'Joint distribution of grade-A and grade-B counts in a sample of 10')
    cell = 30
    x0, y0 = 90, 30
    mx = max(multinom([a, b, 10 - a - b], [0.7, 0.2, 0.1])[1] for a in range(11) for b in range(11 - a))
    for a in range(11):
        for b in range(11 - a):
            pr = multinom([a, b, 10 - a - b], [0.7, 0.2, 0.1])[1]
            x, y = x0 + a * cell, y0 + (10 - b) * cell
            s.rect(x, y, cell - 2, cell - 2, BLUE, opacity=0.05 + 0.9 * pr / mx)
            if (a, b) == (7, 2):
                s.rect(x, y, cell - 2, cell - 2, 'none', stroke=RED, width=2.5)
    for a in range(11):
        s.text(x0 + a * cell + 14, y0 + 11 * cell + 14, str(a), size=11)
    for b in range(11):
        s.text(x0 - 10, y0 + (10 - b) * cell + 19, str(b), size=11, anchor='end')
    s.text(x0 + 165, y0 + 11 * cell + 36, 'grade A count', size=12)
    s.text(40, 190, 'B', size=12)
    s.text(500, 80, 'P(7, 2, 1) = 0.1186', size=13, weight='bold', color=RED, anchor='middle')
    s.text(500, 120, 'means 7, 2, 1', size=12, anchor='middle')
    s.text(500, 145, 'Cov(A, B) = −10(0.7)(0.2) = −1.4', size=12, anchor='middle')
    s.text(500, 170, 'ρ = −0.764', size=12, anchor='middle')
    s.text(500, 210, 'Darker = more likely.', size=12, color=GREY, anchor='middle')
    s.text(500, 230, 'The cloud slopes down:', size=12, color=GREY, anchor='middle')
    s.text(500, 250, 'more A leaves less room for B.', size=12, color=GREY, anchor='middle')
    s.save('geg413-multi-joint.svg', OUT)


# ================================================================ gamma (04/03)

def check_gamma():
    close(math.gamma(5), 24, 1e-9)
    close(math.gamma(3.5), 2.5 * 1.5 * 0.5 * sqrt(pi), 1e-9)
    close(math.gamma(3.5), 3.3234, 5e-5)
    close(math.gamma(0.5), sqrt(pi), 1e-12)
    close(3 / 2, 1.5)
    close(3 / 4, 0.75)
    tail = exp(-4) * (1 + 4 + 8)
    close(tail, 0.2381, 5e-5)
    close(simpson(lambda x: gamma_pdf(x, 3, 2), 2, 40), tail, 1e-8)
    close(1 - exp(-1) * 2, 0.2642, 5e-5)
    close(simpson(lambda x: gamma_pdf(x, 2, 0.5), 1e-12, 2), 0.2642, 5e-5)
    close(exp(-9.488 / 2) * (1 + 9.488 / 2), 0.0500, 5e-5)
    close(simpson(lambda x: chi2pdf(x, 4) - gamma_pdf(x, 2, 0.5), 0.01, 20), 0, 1e-12)
    # Your turn: Gamma(4, 0.5): mean 8, variance 16, P(X > 4) = e^-2 (1 + 2 + 2 + 4/3)
    close(exp(-2) * (1 + 2 + 2 + 4 / 3), 0.8571, 5e-5)


def draw_gamma():
    s = Svg(640, 300, 'The gamma function joins up the factorials')
    p = Plot(s, 70, 40, 520, 200, 0, 5.5, 0, 26)
    p.axes([0, 1, 2, 3, 4, 5], [0, 6, 12, 18, 24], 'α', 'Γ(α)')
    p.curve(fn_pts(math.gamma, 0.25, 5.05, 300), BLUE)
    for n, lab in ((1, '0! = 1'), (2, '1! = 1'), (3, '2! = 2'), (4, '3! = 6'), (5, '4! = 24')):
        p.dot(n, math.gamma(n), ORANGE)
        x, y = p.P(n, math.gamma(n))
        if n == 4:
            s.text(x - 8, y - 6, lab, size=11, anchor='end', weight='bold')
        else:
            s.text(x + 6, y - 8, lab, size=11, anchor='start', weight='bold')
    p.dot(0.5, sqrt(pi), GREEN)
    p.dot(3.5, math.gamma(3.5), GREEN)
    s.text(p.P(0.5, 6)[0], p.P(0.5, 6)[1], 'Γ(½) = √π', size=11, color=GREEN, weight='bold')
    s.text(p.P(3.62, 1.6)[0], p.P(3.62, 1.6)[1], 'Γ(3.5) = 3.323', size=11, color=GREEN, weight='bold', anchor='start')
    s.text(320, 290, 'Γ(α) = (α − 1)Γ(α − 1), so Γ(n) = (n − 1)! for whole n.', size=12, color=GREY)
    s.save('geg413-gamma-function.svg', OUT)

    s = Svg(640, 310, 'Gamma waiting times with rate 2 per minute for the 1st, 2nd and 3rd request')
    p = Plot(s, 70, 40, 520, 200, 0, 5, 0, 2)
    p.axes([0, 1, 2, 3, 4, 5], [0, 0.5, 1, 1.5, 2], 'time (minutes)', 'f(t)', yfmt=fmt(1))
    shade(p, lambda x: gamma_pdf(x, 3, 2), 2, 5, ORANGE, 0.4)
    for a, col in ((1, BLUE), (2, GREEN), (3, ORANGE)):
        p.curve(fn_pts(lambda x: gamma_pdf(x, a, 2), 0.001, 5), col)
    legend(s, 150, 30, [('α = 1 (exponential)', BLUE, None), ('α = 2', GREEN, None), ('α = 3', ORANGE, None)], gap=170)
    s.text(*p.P(2.9, 0.35), 'P(T₃ > 2) = 0.2381', size=12, color=ORANGE, weight='bold')
    s.text(320, 300, 'Mean α/λ: 0.5, 1 and 1.5 minutes. More events to wait for: later and more spread out.', size=12, color=GREY)
    s.save('geg413-gamma-waiting.svg', OUT)

    s = Svg(660, 300, 'Gamma rainfall (α = 2, λ = 0.5) and chi-square with 4 degrees of freedom')
    p = Plot(s, 60, 50, 240, 170, 0, 16, 0, 0.2)
    p.axes([0, 4, 8, 12, 16], [0, 0.1, 0.2], 'rainfall (cm)', 'f(x)', yfmt=fmt(1))
    shade(p, lambda x: gamma_pdf(x, 2, 0.5), 0.001, 2, GREEN, 0.45)
    p.curve(fn_pts(lambda x: gamma_pdf(x, 2, 0.5), 0.001, 16), GREEN)
    s.text(*p.P(10, 0.15), 'P(X ≤ 2) = 0.2642', size=12, color=GREEN, weight='bold')
    s.text(180, 26, 'Gamma(2, 0.5): mean 4, variance 8', size=12, weight='bold')
    q = Plot(s, 390, 50, 240, 170, 0, 16, 0, 0.2)
    q.axes([0, 4, 8, 12, 16], [0, 0.1, 0.2], 'x', 'f(x)', yfmt=fmt(1))
    shade(q, lambda x: chi2pdf(x, 4), 9.488, 16, RED, 0.45)
    q.curve(fn_pts(lambda x: chi2pdf(x, 4), 0.001, 16), PURPLE)
    s.text(*q.P(13, 0.045), 'area 0.05', size=12, color=RED, weight='bold')
    vline(q, 9.488, RED, '9.488', top=0.12)
    s.text(510, 26, 'χ² with 4 df = Gamma(2, 1/2)', size=12, weight='bold')
    s.text(330, 290, 'The same shape: χ²₄ is Gamma(2, 0.5), so its 5% point solves e^(−x/2)(1 + x/2) = 0.05.', size=12, color=GREY)
    s.save('geg413-gamma-rain-chi.svg', OUT)


# ================================================================ joint distributions, covariance and correlation (04/04)

INVEST = [(0.2, -300, 200), (0.5, 100, 50), (0.3, 250, -100)]


def check_cov():
    pts = [(r + b, r - b) for r in range(1, 7) for b in range(1, 7)]
    ex = Fr(sum(x for x, _ in pts), 36)
    ey = Fr(sum(y for _, y in pts), 36)
    exy = Fr(sum(x * y for x, y in pts), 36)
    assert (ex, ey, exy - ex * ey) == (7, 0, 0)
    p12, p0 = Fr(sum(1 for x, _ in pts if x == 12), 36), Fr(sum(1 for _, y in pts if y == 0), 36)
    p12_0 = Fr(sum(1 for x, y in pts if x == 12 and y == 0), 36)
    assert (p12, p0, p12_0) == (Fr(1, 36), Fr(1, 6), Fr(1, 36)) and p12 * p0 == Fr(1, 216)
    assert Fr(sum(1 for x, y in pts if x == 7 and y == 1), 36) == Fr(1, 36)
    # f = x + y on the unit square
    ex = Fr(7, 12)
    exy = Fr(1, 3)
    ex2 = Fr(5, 12)
    assert exy - ex * ex == Fr(-1, 144) and ex2 - ex * ex == Fr(11, 144)
    assert (exy - ex * ex) / (ex2 - ex * ex) == Fr(-1, 11)
    close(simpson(lambda x: x * (x + 0.5), 0, 1), 7 / 12)
    close(simpson(lambda x: x * x * (x + 0.5), 0, 1), 5 / 12)
    close(simpson(lambda x: simpson(lambda y: x * y * (x + y), 0, 1, 200), 0, 1, 200), 1 / 3, 1e-9)
    close((0.2 + 0.5) / (0.2 + 0.5), 1)
    # circle radius R = 1: k = 1/pi, marginal 2 sqrt(1 - x^2)/pi
    close(simpson(lambda x: 2 * sqrt(max(0.0, 1 - x * x)) / pi, -1, 1, 20000), 1, 1e-5)
    # red die and total
    cov = Fr(35, 12)
    close(float(cov), 2.9167, 5e-5)
    rho = float(cov) / (sqrt(35 / 12) * sqrt(35 / 6))
    close(rho, 1 / sqrt(2), 1e-12)
    close(rho, 0.7071, 5e-5)
    # investments
    ed = sum(p * d for p, d, _ in INVEST)
    ef = sum(p * f for p, _, f in INVEST)
    cov = sum(p * (d - ed) * (f - ef) for p, d, f in INVEST)
    vd = sum(p * (d - ed) ** 2 for p, d, _ in INVEST)
    vf = sum(p * (f - ef) ** 2 for p, _, f in INVEST)
    close(ed, 65)
    close(ef, 35)
    close(cov, -19275)
    close(vd, 37525)
    close(vf, 11025)
    close(sqrt(vd), 193.71, 5e-3)
    close(cov / sqrt(vd * vf), -0.9476, 5e-5)
    # Your turn: the half-normal
    sig = 1.0
    m = simpson(lambda x: x * 2 * npdf(x, 0, sig), 0, 12)
    close(m, sig * sqrt(2 / pi), 1e-9)
    close(simpson(lambda x: x * x * 2 * npdf(x, 0, sig), 0, 12) - m * m, sig ** 2 * (1 - 2 / pi), 1e-9)


def draw_cov():
    s = Svg(660, 330, 'Two dice: sum X and difference Y are uncorrelated but dependent')
    p = Plot(s, 70, 40, 300, 230, 1.5, 12.5, -5.8, 5.8)
    p.axes(range(2, 13), range(-5, 6), 'X = red + black', 'Y = red − black')
    for r in range(1, 7):
        for b in range(1, 7):
            p.dot(r + b, r - b, BLUE, r=5)
    p.dot(12, 0, RED, r=6)
    s.text(470, 70, 'Only 36 of the 121 grid points', size=12, anchor='middle')
    s.text(470, 90, 'can happen: a diamond.', size=12, anchor='middle')
    s.text(470, 130, 'P(X = 12) = 1/36,  P(Y = 0) = 1/6', size=12, anchor='middle')
    s.text(470, 150, 'P(X = 12, Y = 0) = 1/36 ≠ 1/216', size=12, anchor='middle', color=RED, weight='bold')
    s.text(470, 170, 'so X and Y are dependent', size=12, anchor='middle', color=RED)
    s.text(470, 210, 'Yet the diamond is symmetric about Y = 0:', size=12, anchor='middle')
    s.text(470, 230, 'Cov(X, Y) = Var(red) − Var(black) = 0', size=12, anchor='middle', weight='bold')
    s.text(330, 320, 'Zero correlation means no straight-line trend, not independence.', size=12, color=GREY)
    s.save('geg413-cov-dice-diamond.svg', OUT)

    s = Svg(660, 330, 'The joint pdf f = x + y on the unit square: a marginal and two conditionals')
    p = Plot(s, 60, 50, 240, 170, 0, 1, 0, 2)
    p.axes([0, 0.5, 1], [0, 0.5, 1, 1.5, 2], 'x', 'f_X(x)', xfmt=fmt(1), yfmt=fmt(1))
    p.curve(fn_pts(lambda x: x + 0.5, 0, 1), BLUE)
    s.text(180, 26, 'Marginal f_X(x) = x + ½', size=12, weight='bold')
    q = Plot(s, 390, 50, 240, 170, 0, 1, 0, 2)
    q.axes([0, 0.5, 1], [0, 0.5, 1, 1.5, 2], 'y', 'f(y | x)', xfmt=fmt(1), yfmt=fmt(1))
    for x0, col in ((0.1, GREEN), (0.9, ORANGE)):
        q.curve(fn_pts(lambda y: (x0 + y) / (x0 + 0.5), 0, 1), col)
    legend(s, 400, 290, [('given x = 0.1', GREEN, None), ('given x = 0.9', ORANGE, None)], gap=130)
    s.text(510, 26, 'Conditional f(y | x) = (x + y)/(x + ½)', size=12, weight='bold')
    s.text(330, 320, 'The conditional changes with x, so X and Y are dependent:  Cov = −1/144,  ρ = −1/11.', size=12, color=GREY)
    s.save('geg413-cov-unit-square.svg', OUT)

    s = Svg(660, 300, 'Uniform on a disc of radius R: the marginal of X is a semicircle')
    cx, cy, rr = 160, 150, 100
    s.add(f'<circle cx="{cx}" cy="{cy}" r="{rr}" fill="{BLUE}" fill-opacity="0.18" stroke="{BLUE}" stroke-width="2"/>')
    s.add(f'<circle cx="{cx}" cy="{cy}" r="{rr * 0.6}" fill="{ORANGE}" fill-opacity="0.3" stroke="{ORANGE}" stroke-width="1.5"/>')
    s.line(cx + 40, cy - 92, cx + 40, cy + 92, color=GREEN, width=2.5)
    s.text(cx + 48, cy - 70, 'x', size=12, color=GREEN, anchor='start', weight='bold')
    s.text(cx, cy + 5, 'a', size=13, weight='bold', color=ORANGE)
    s.text(cx, 275, 'f = 1/(πR²) inside; P(R ≤ a) = a²/R²', size=12)
    q = Plot(s, 380, 50, 240, 170, -1, 1, 0, 0.8)
    q.axes([-1, -0.5, 0, 0.5, 1], [0, 0.4, 0.8], 'x (units of R)', 'f_X(x)', xfmt=fmt(1), yfmt=fmt(1))
    q.curve(fn_pts(lambda x: 2 * sqrt(max(0.0, 1 - x * x)) / pi, -1, 1, 300), GREEN)
    s.text(500, 30, 'f_X(x) = 2√(R² − x²)/(πR²)', size=12, weight='bold')
    s.text(500, 290, 'Given x, Y is uniform on the green chord.', size=12, color=GREY)
    s.save('geg413-cov-disc.svg', OUT)

    s = Svg(660, 300, 'Positive and negative covariance: red die against total, and two investments')
    p = Plot(s, 60, 50, 240, 170, 0.5, 6.5, 1, 13)
    p.axes(range(1, 7), [2, 4, 6, 8, 10, 12], 'red die X', 'total Y')
    for r in range(1, 7):
        for b in range(1, 7):
            p.dot(r, r + b, BLUE, r=3.5)
    p.curve([(0.5, 4.5), (6.5, 10.5)], RED, width=2, dash='6 4')
    s.text(180, 26, 'Cov = 35/12 = 2.92,  ρ = 0.707', size=12, weight='bold')
    q = Plot(s, 390, 50, 240, 170, -400, 300, -150, 250)
    q.axes([-300, -100, 100, 300], [-100, 0, 100, 200], 'Dow Jones fund ($)', 'Weak-Economy fund ($)')
    for pr, d, f in INVEST:
        x, y = q.P(d, f)
        s.add(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{6 + 30 * pr:.1f}" fill="{ORANGE}" fill-opacity="0.35" stroke="{ORANGE}"/>')
        s.text(x, y + 4, f'{pr}', size=11, weight='bold')
    s.text(510, 26, 'Cov = −19,275,  ρ = −0.948', size=12, weight='bold')
    s.text(330, 290, 'Right panel: circle size = probability of recession (0.2), stable (0.5), expanding (0.3).', size=12, color=GREY)
    s.save('geg413-cov-scatter.svg', OUT)


# ================================================================ functions of random variables (04/04a)

def det3(m):
    return (m[0][0] * (m[1][1] * m[2][2] - m[1][2] * m[2][1]) - m[0][1] * (m[1][0] * m[2][2] - m[1][2] * m[2][0])
            + m[0][2] * (m[1][0] * m[2][1] - m[1][1] * m[2][0]))


def check_transform():
    close(1 - exp(-1), 0.6321, 5e-5)
    close(simpson(lambda y: 0.5 * exp(-y / 2), 0, 2), 0.6321, 5e-5)
    cauchy = lambda y: 1 / (pi * (1 + y * y))
    close(simpson(cauchy, -1, 1), 0.5, 1e-9)
    close(2 * Phi(1) - 1, 0.6827, 5e-5)
    close(simpson(lambda u: 2 * u * exp(-u * u / 2) / sqrt(2 * pi * u * u) if u else 2 / sqrt(2 * pi), 0, 1), 0.6827, 5e-5)  # y = u²
    close(0.5 - 0.5 * log(0.5), 0.8466, 5e-5)
    close(1 - exp(-0.5), 0.3935, 5e-5)
    close(sqrt(pi / 2), 1.2533, 5e-5)
    close(simpson(lambda r: r * r * exp(-r * r / 2), 0, 12), sqrt(pi / 2), 1e-9)
    A = [[1, 1, 1], [1, -1, 0], [0, 1, -1]]
    assert det3(A) == 3
    AAt = [[sum(A[i][k] * A[j][k] for k in range(3)) for j in range(3)] for i in range(3)]
    assert AAt == [[3, 0, 0], [0, 2, -1], [0, -1, 2]]
    inv = [[Fr(1, 3), 0, 0], [0, Fr(2, 3), Fr(1, 3)], [0, Fr(1, 3), Fr(2, 3)]]
    prod = [[sum(AAt[i][k] * inv[k][j] for k in range(3)) for j in range(3)] for i in range(3)]
    assert prod == [[1, 0, 0], [0, 1, 0], [0, 0, 1]]
    # Your turn: Y = 3X + 1 with X exponential(1): f_Y = e^{-(y-1)/3}/3 for y > 1, P(Y > 4) = e^{-1}
    close(simpson(lambda y: exp(-(y - 1) / 3) / 3, 4, 200), exp(-1), 1e-9)


def draw_transform():
    s = Svg(660, 310, 'Two transformations: −2 ln U is exponential; tan of a uniform angle is Cauchy')
    p = Plot(s, 60, 50, 240, 170, 0, 8, 0, 0.55)
    p.axes([0, 2, 4, 6, 8], [0, 0.25, 0.5], 'y = −2 ln u', 'f_Y(y)', yfmt=fmt(2))
    shade(p, lambda y: 0.5 * exp(-y / 2), 0, 2, GREEN, 0.4)
    p.curve(fn_pts(lambda y: 0.5 * exp(-y / 2), 0, 8), GREEN)
    s.text(*p.P(4.4, 0.3), 'P(Y ≤ 2) = 1 − e⁻¹ = 0.632', size=12, color=GREEN, weight='bold')
    s.text(180, 26, 'Y = −2 ln U, U uniform: exponential, mean 2', size=12, weight='bold')
    q = Plot(s, 390, 50, 240, 170, -5, 5, 0, 0.45)
    q.axes([-4, -2, 0, 2, 4], [0, 0.2, 0.4], 'y', 'f(y)', yfmt=fmt(1))
    q.curve(fn_pts(lambda y: 1 / (pi * (1 + y * y)), -5, 5), ORANGE)
    q.curve(fn_pts(npdf, -5, 5), BLUE, dash='6 4')
    legend(s, 400, 278, [('Cauchy 1/(π(1 + y²))', ORANGE, None), ('normal', BLUE, '6 4')], gap=170)
    s.text(510, 26, 'Y = tan X, X uniform on (−π/2, π/2)', size=12, weight='bold')
    s.text(330, 298, 'The Cauchy has tails so heavy that it has no mean.', size=12, color=GREY)
    s.save('geg413-trans-exp-cauchy.svg', OUT)

    s = Svg(660, 300, 'The square of a standard normal, and the product of two uniforms')
    p = Plot(s, 60, 50, 240, 170, 0, 4, 0, 1.6)
    p.axes([0, 1, 2, 3, 4], [0, 0.5, 1, 1.5], 'y = z²', 'f_Y(y)', yfmt=fmt(1))
    shade(p, lambda y: exp(-y / 2) / sqrt(2 * pi * y), 0.06, 1, PURPLE, 0.35)
    p.curve(fn_pts(lambda y: exp(-y / 2) / sqrt(2 * pi * y), 0.06, 4, 400), PURPLE)
    s.text(*p.P(2.4, 0.8), 'P(Y ≤ 1) = 0.6827', size=12, color=PURPLE, weight='bold')
    s.text(180, 26, 'Y = Z²: chi-square, 1 degree of freedom', size=12, weight='bold')
    q = Plot(s, 390, 50, 240, 170, 0, 1, 0, 4)
    q.axes([0, 0.25, 0.5, 0.75, 1], [0, 1, 2, 3, 4], 'z = xy', 'f_Z(z)', xfmt=fmt(2))
    shade(q, lambda z: -log(z), 0.02, 0.5, GREEN, 0.35)
    q.curve(fn_pts(lambda z: -log(z), 0.0183, 1), GREEN)
    s.text(*q.P(0.66, 2.2), 'P(Z ≤ 0.5) = 0.8466', size=12, color=GREEN, weight='bold')
    s.text(510, 26, 'Z = XY, X and Y uniform: f = −ln z', size=12, weight='bold')
    s.text(330, 290, 'Both pdfs are infinite at 0 but still have total area 1.', size=12, color=GREY)
    s.save('geg413-trans-square-product.svg', OUT)

    s = Svg(660, 300, 'Polar coordinates of two independent standard normals')
    p = Plot(s, 60, 50, 240, 170, 0, 4, 0, 0.7)
    p.axes([0, 1, 2, 3, 4], [0, 0.2, 0.4, 0.6], 'r', 'f_R(r)', yfmt=fmt(1))
    shade(p, lambda r: r * exp(-r * r / 2), 0, 1, BLUE, 0.35)
    p.curve(fn_pts(lambda r: r * exp(-r * r / 2), 0, 4), BLUE)
    vline(p, sqrt(pi / 2), RED, 'mean 1.253', top=0.66)
    s.text(*p.P(2.7, 0.45), 'P(R ≤ 1) = 0.3935', size=12, color=BLUE, weight='bold')
    s.text(180, 26, 'R: Rayleigh, f = r e^(−r²/2)', size=12, weight='bold')
    q = Plot(s, 390, 50, 240, 170, 0, 2 * pi, 0, 0.25)
    q.axes([0, pi / 2, pi, 3 * pi / 2, 2 * pi], [0, 0.1, 0.2], 'θ', 'f_Θ(θ)', xfmt=lambda v: '0' if v == 0 else ('π' if abs(v - pi) < 1e-9 else f'{v / pi:g}π'), yfmt=fmt(1))
    bar(q, 0, 2 * pi, 1 / (2 * pi), ORANGE, 0.35)
    s.text(510, 26, 'Θ: uniform on (0, 2π), height 1/(2π)', size=12, weight='bold')
    s.text(330, 290, 'f(r, θ) = r · f_XY(r cos θ, r sin θ) = (1/2π) · r e^(−r²/2): it splits, so R and Θ are independent.',
           size=12, color=GREY)
    s.save('geg413-trans-polar.svg', OUT)


# ================================================================ sampling distributions (05/01a)

def check_sampling():
    se = 75 / sqrt(40)
    z = (465 - 500) / se
    close(se, 11.86, 5e-3)
    close(z, -2.95, 5e-3)
    close(Phi(z), 0.0016, 5e-5)
    close(sum(pois(100, k) for k in range(81)), 0.0226, 5e-5)
    close(Phi((80.5 - 100) / 10), 0.0256, 5e-5)
    close(Phi(-2), 0.0228, 5e-5)
    c9 = upper_point(lambda x: chi2pdf(x, 9), 0.05, 1, 40, 200)
    close(c9, 16.919, 5e-4)
    close(c9 * 4 / 9, 7.520, 5e-4)
    t8 = upper_point(lambda x: tpdf(x, 8), 0.025, 0, 10, 400)
    close(t8, 2.306, 5e-4)
    close(t8 * 1.5 / 3, 1.153, 5e-4)
    f912 = upper_point(lambda x: fpdf(x, 9, 12), 0.05, 0.5, 20, 2000)
    close(f912, 2.80, 5e-3)
    assert 20 / 8 == 2.5 < f912
    close(simpson(lambda x: fpdf(x, 9, 12), 2.5, 2000, 20000), 0.071, 5e-4)
    # Your turn: mean 50, SD 12, n = 36: P(mean > 53)
    close(1 - Phi((53 - 50) / 2), 0.0668, 5e-5)


def draw_sampling():
    s = Svg(640, 310, 'Sampling distribution of the mean police spending, n = 40')
    p = Plot(s, 70, 40, 520, 200, 455, 545, 0, 0.036)
    p.axes(range(460, 545, 10), [0, 0.01, 0.02, 0.03], 'sample mean (₦)', 'density', yfmt=fmt(2))
    f = lambda x: npdf(x, 500, 75 / sqrt(40))
    shade(p, f, 455, 465, RED, 0.5)
    p.curve(fn_pts(f, 455, 545), BLUE)
    vline(p, 465, RED, 'observed 465', top=0.02)
    vline(p, 500, GREY, 'μ = 500', top=0.035)
    s.text(*p.P(522, 0.025), 'SE = 75/√40 = 11.86', size=12, weight='bold')
    s.text(320, 302, 'z = (465 − 500)/11.86 = −2.95, so P(mean ≤ 465) = 0.0016 if the claim μ = 500 were true.', size=12, color=GREY)
    s.save('geg413-samp-clt.svg', OUT)

    s = Svg(640, 310, 'Poisson with mean 100 and its normal approximation')
    p = Plot(s, 70, 40, 520, 200, 65, 135, 0, 0.045)
    p.axes(range(70, 135, 10), [0, 0.01, 0.02, 0.03, 0.04], 'customers in 10 hours', 'probability', yfmt=fmt(2))
    for k in range(66, 135):
        bar(p, k - 0.45, k + 0.45, pois(100, k), GREEN if k <= 80 else BLUE, 0.45)
    p.curve(fn_pts(lambda x: npdf(x, 100, 10), 65, 135), RED, width=2)
    s.text(*p.P(76, 0.02), 'P(X ≤ 80)', size=12, color=GREEN, weight='bold')
    s.text(320, 302, 'Exact 0.0226;  normal with continuity correction Φ(−1.95) = 0.0256;  without it Φ(−2) = 0.0228.',
           size=12, color=GREY)
    s.save('geg413-samp-poisson-normal.svg', OUT)

    s = Svg(660, 300, 'Chi-square with 9 df and t with 8 df: the table values used in the examples')
    p = Plot(s, 60, 50, 240, 170, 0, 30, 0, 0.11)
    p.axes([0, 10, 20, 30], [0, 0.05, 0.1], 'x', 'f(x)', yfmt=fmt(2))
    shade(p, lambda x: chi2pdf(x, 9), 16.919, 30, RED, 0.45)
    p.curve(fn_pts(lambda x: chi2pdf(x, 9), 0.01, 30), PURPLE)
    vline(p, 16.919, RED, '16.919', top=0.07)
    s.text(*p.P(23, 0.03), 'area 0.05', size=12, color=RED, weight='bold')
    s.text(180, 26, 'χ²₉: mean 9, variance 18', size=12, weight='bold')
    q = Plot(s, 390, 50, 240, 170, -4, 4, 0, 0.42)
    q.axes([-4, -2, 0, 2, 4], [0, 0.2, 0.4], 't', 'f(t)', yfmt=fmt(1))
    shade(q, lambda x: tpdf(x, 8), -2.306, 2.306, GREEN, 0.3)
    q.curve(fn_pts(npdf, -4, 4), BLUE, dash='6 4')
    q.curve(fn_pts(lambda x: tpdf(x, 8), -4, 4), GREEN)
    s.text(*q.P(0, 0.15), '0.95', size=13, weight='bold')
    s.text(*q.P(2.9, 0.12), '±2.306', size=12, color=GREEN, weight='bold')
    s.text(510, 26, 't₈ (solid) is wider than the normal (dashed)', size=12, weight='bold')
    s.text(330, 290, 'The t curve has heavier tails, so its 95% points (±2.306) lie outside the normal ±1.96.', size=12, color=GREY)
    s.save('geg413-samp-chi-t.svg', OUT)

    s = Svg(640, 300, 'The F distribution with 9 and 12 degrees of freedom')
    p = Plot(s, 70, 40, 520, 200, 0, 5, 0, 0.8)
    p.axes([0, 1, 2, 3, 4, 5], [0, 0.2, 0.4, 0.6, 0.8], 'F', 'f(F)', yfmt=fmt(1))
    shade(p, lambda x: fpdf(x, 9, 12), 2.797, 5, RED, 0.45)
    p.curve(fn_pts(lambda x: fpdf(x, 9, 12), 0.01, 5), PURPLE)
    vline(p, 2.797, RED, 'critical 2.80', top=0.35)
    vline(p, 2.5, GREEN, 'observed 2.5', top=0.55)
    s.text(320, 290, 'F = 20/8 = 2.5 falls short of the 5% point 2.80: no evidence the variances differ.', size=12, color=GREY)
    s.save('geg413-samp-f.svg', OUT)


# ================================================================ estimation (05/01b)

POIS_DATA = [2, 0, 3, 1, 4]
LIFE_DATA = [120, 80, 200, 150, 50]
NORM_DATA = [4.8, 5.1, 5.0, 4.7, 5.4]


def beta_pdf(x, a, b):
    return exp(lgamma(a + b) - lgamma(a) - lgamma(b) + (a - 1) * log(x) + (b - 1) * log(1 - x))


def check_estimation():
    lam = sum(POIS_DATA) / len(POIS_DATA)
    close(lam, 2)
    ll = lambda l: sum(x * log(l) - l - lgamma(x + 1) for x in POIS_DATA)
    assert ll(2) > ll(1.99) and ll(2) > ll(2.01)
    close(lam / 5, 0.4)
    close(lam / 2, 1.0)
    s = sum(LIFE_DATA)
    assert s == 600
    close(5 / s, 0.008333, 5e-7)
    lle = lambda l: 5 * log(l) - s * l
    assert lle(5 / 600) > lle(5 / 600 * 1.01) and lle(5 / 600) > lle(5 / 600 * 0.99)
    m = sum(NORM_DATA) / 5
    close(m, 5.0)
    ss = sum((x - m) ** 2 for x in NORM_DATA)
    close(ss, 0.30)
    close(ss / 5, 0.06)
    close(ss / 4, 0.075)
    close((3 + 1) / (10 + 2), 0.3333, 5e-5)
    close(simpson(lambda q: q * beta_pdf(q, 4, 8), 1e-9, 1 - 1e-9), 1 / 3, 1e-6)
    close(simpson(lambda q: q ** 3 * (1 - q) ** 7, 0, 1), factorial(3) * factorial(7) / factorial(11), 1e-12)
    close(6 / 700, 0.008571, 5e-7)
    close(simpson(lambda l: l * gamma_pdf(l, 6, 700), 1e-9, 0.1), 6 / 700, 1e-9)
    # Your turn: Bernoulli, 7 successes in 20 trials
    close(7 / 20, 0.35)
    close(8 / 22, 0.3636, 5e-5)


def draw_estimation():
    s = Svg(660, 300, 'Maximum likelihood: the exponential likelihood and the Poisson log-likelihood')
    p = Plot(s, 60, 50, 240, 170, 0, 0.03, 0, 1.1)
    p.axes([0, 0.01, 0.02, 0.03], [0, 0.5, 1], 'λ (per hour)', 'relative likelihood', xfmt=fmt(2), yfmt=fmt(1))
    lhat = 5 / 600
    rel = lambda l: exp(5 * log(l / lhat) - 600 * (l - lhat))
    p.curve(fn_pts(rel, 0.0002, 0.03), BLUE)
    vline(p, lhat, RED, 'MLE 5/600 = 0.00833', top=1.05)
    s.text(180, 26, 'Exponential lifetimes: L = λ⁵ e^(−600λ)', size=12, weight='bold')
    q = Plot(s, 390, 50, 240, 170, 0.5, 4, -16, -6)
    q.axes([1, 2, 3, 4], [-16, -12, -8], 'λ', 'ln L(λ)')
    ll = lambda l: sum(x * log(l) - l - lgamma(x + 1) for x in POIS_DATA)
    q.curve(fn_pts(ll, 0.5, 4), GREEN)
    vline(q, 2, RED, 'MLE = mean = 2', top=-6.6)
    s.text(510, 26, 'Poisson counts 2, 0, 3, 1, 4', size=12, weight='bold')
    s.text(330, 290, 'Each curve peaks at the estimate; taking logs moves neither peak.', size=12, color=GREY)
    s.save('geg413-est-likelihood.svg', OUT)

    s = Svg(640, 230, 'Normal sample: the MLEs of the mean and variance')
    p = Plot(s, 60, 40, 520, 90, 4.5, 5.6, 0, 1)
    p.axes([4.6, 4.8, 5.0, 5.2, 5.4], [], 'measurement', '', xfmt=fmt(1))
    for x in NORM_DATA:
        p.dot(x, 0.35, BLUE, r=8)
    vline(p, 5.0, RED, 'MLE of μ = 5.0', top=0.95)
    s.text(320, 200, 'Squared deviations 0.04, 0.01, 0, 0.09, 0.16 add to 0.30:', size=12)
    s.text(320, 220, 'MLE of σ² = 0.30/5 = 0.06 (biased);  unbiased s² = 0.30/4 = 0.075', size=12, weight='bold')
    s.save('geg413-est-normal.svg', OUT)

    s = Svg(660, 300, 'Bayes estimation: prior and posterior')
    p = Plot(s, 60, 50, 240, 170, 0, 1, 0, 3.2)
    p.axes([0, 0.25, 0.5, 0.75, 1], [0, 1, 2, 3], 'p', 'density', xfmt=fmt(2))
    p.curve([(0, 1), (1, 1)], GREY, dash='6 4')
    p.curve(fn_pts(lambda q: beta_pdf(q, 4, 8), 0.001, 0.999), BLUE)
    vline(p, 1 / 3, BLUE, top=3.1)
    vline(p, 0.3, RED, top=3.1)
    s.text(*p.P(0.75, 2.6), 'Bayes 4/12 = 0.333', size=11, color=BLUE, weight='bold')
    s.text(*p.P(0.75, 2.2), 'MLE 3/10 = 0.3', size=11, color=RED, weight='bold')
    s.text(180, 26, '3 successes in 10, uniform prior', size=12, weight='bold')
    q = Plot(s, 390, 50, 240, 170, 0, 0.025, 0, 200)
    q.axes([0, 0.01, 0.02], [0, 100, 200], 'λ (per hour)', 'density', xfmt=fmt(2))
    q.curve(fn_pts(lambda l: 100 * exp(-100 * l), 0, 0.025), GREY, dash='6 4')
    q.curve(fn_pts(lambda l: gamma_pdf(l, 6, 700), 0.00001, 0.025), GREEN)
    vline(q, 6 / 700, GREEN, 'Bayes 6/700', top=190)
    s.text(510, 26, 'Lifetimes, exponential prior α = 100', size=12, weight='bold')
    s.text(330, 290, 'Dashed: prior. Solid: posterior. The Bayes estimate is the posterior mean.', size=12, color=GREY)
    s.save('geg413-est-bayes.svg', OUT)


# ================================================================ hypothesis tests and decisions (05/01c)

def check_tests():
    close(sum(binom(200, 0.05, k) for k in range(6)), 0.0623, 5e-5)
    close(sum(pois(10, k) for k in range(6)), 0.0671, 5e-5)
    close(1 - sum(binom(200, 0.02, k) for k in range(6)), 0.2133, 5e-5)
    close(1 - sum(pois(4, k) for k in range(6)), 0.2149, 5e-5)
    close(1 - Phi(1), 0.1587, 5e-5)
    close(Phi(-0.5), 0.3085, 5e-5)
    close(Phi(-1.5), 0.0668, 5e-5)
    c = 50 + 2 * 1.645
    close(c, 53.29)
    close(Phi((c - 55) / 2), 0.1963, 5e-4)
    close(Phi(50 + 1.645 - 55), 0.0004, 5e-5)
    close(1 - Phi(0.5), 0.3085, 5e-5)
    thr = 0.5 + log(2)
    close(thr, 1.193, 5e-4)
    close(1 - Phi(thr), 0.1164, 5e-5)
    close(Phi(thr - 1), 0.5766, 5e-5)
    lam = lambda x: exp(x - 0.5)
    close(lam(0.6), 1.105, 5e-4)
    close(1 - sum(binom(20, 1 / 6, k) for k in range(6)), 0.1018, 5e-5)
    close(1 - sum(pois(3.5, k) for k in range(7)), 0.0653, 5e-5)
    # Your turn: a coin, 15 or more heads in 20 tosses
    close(sum(binom(20, 0.5, k) for k in range(15, 21)), 0.0207, 5e-5)


def draw_tests():
    s = Svg(660, 300, 'Memory chips: α under p = 0.05 and β under p = 0.02 for the rule "accept if X ≤ 5"')
    for i, (pp, title, region, col) in enumerate(((0.05, 'H0 true (p = 0.05): α = 0.0623', 'acc', RED),
                                                  (0.02, 'H1 true (p = 0.02): β = 0.2133', 'rej', ORANGE))):
        p = Plot(s, 60 + 330 * i, 50, 240, 170, -0.5, 18.5, 0, 0.21)
        p.axes(range(0, 19, 3), [0, 0.1, 0.2], 'failed chips, X', 'P(X)', yfmt=fmt(1))
        for k in range(19):
            err = (k <= 5) if region == 'acc' else (k > 5)
            bar(p, k - 0.35, k + 0.35, binom(200, pp, k), col if err else BLUE, 0.55)
        vline(p, 5.5, GREY, 'cut-off', top=0.2)
        s.text(180 + 330 * i, 26, title, size=12, weight='bold')
    s.text(330, 290, 'Highlighted bars are the error: accepting the improvement when it is not real (left), missing it when it is (right).',
           size=11, color=GREY)
    s.save('geg413-test-chips.svg', OUT)

    s = Svg(640, 330, 'Power curves for testing μ = 50 against μ > 50 (σ = 10)')
    p = Plot(s, 70, 40, 520, 190, 46, 60, 0, 1)
    p.axes(range(46, 61, 2), [0, 0.25, 0.5, 0.75, 1], 'true mean μ', 'P(reject H0)', yfmt=fmt(2))
    for c, sd, col, lab in ((52, 2, BLUE, 'n = 25, reject if mean ≥ 52'), (53.29, 2, GREEN, 'n = 25, reject if mean ≥ 53.29'),
                            (51.645, 1, ORANGE, 'n = 100, reject if mean ≥ 51.645')):
        p.curve(fn_pts(lambda m: 1 - Phi((c - m) / sd), 46, 60), col)
    vline(p, 50, GREY, 'α at μ = 50', top=0.9)
    legend(s, 80, 292, [('n = 25, c = 52', BLUE, None), ('n = 25, c = 53.29', GREEN, None), ('n = 100, c = 51.645', ORANGE, None)],
           gap=185)
    s.text(320, 318, 'At μ = 50 the height is α (0.159, 0.05, 0.05); at μ = 55, 1 − height is β (0.067, 0.196, 0.0004).',
           size=11, color=GREY)
    s.save('geg413-test-power.svg', OUT)

    s = Svg(640, 330, 'Binary communication: ML and MAP decision thresholds')
    p = Plot(s, 70, 40, 520, 190, -3, 4, 0, 0.45)
    p.axes([-3, -2, -1, 0, 1, 2, 3, 4], [0, 0.2, 0.4], 'received x', 'f(x | H)', yfmt=fmt(1))
    shade(p, npdf, 0.5, 4, RED, 0.3)
    shade(p, lambda x: npdf(x, 1), -3, 0.5, ORANGE, 0.3)
    p.curve(fn_pts(npdf, -3, 4), BLUE)
    p.curve(fn_pts(lambda x: npdf(x, 1), -3, 4), GREEN)
    vline(p, 0.5, INK, top=0.45, dash='5 4')
    vline(p, 1.193, PURPLE, top=0.45, dash='5 4')
    vline(p, 0.6, RED, top=0.45, dash='2 3')
    legend(s, 80, 22, [('ML threshold 0.5', INK, '5 4'), ('MAP threshold 1.193', PURPLE, '5 4'), ('received 0.6', RED, '2 3')], gap=180)
    legend(s, 80, 292, [('sent 0: N(0, 1)', BLUE, None), ('sent 1: N(1, 1)', GREEN, None)], gap=170)
    s.text(320, 318, 'ML: P_I = P_II = 0.3085 (shaded).  MAP with P(H0) = 2/3: P_I = 0.1164, P_II = 0.5766.', size=11, color=GREY)
    s.save('geg413-test-binary.svg', OUT)


# ================================================================ regression (05/02)

HX, HY = [2, 3, 4, 5, 6], [5, 7, 8, 10, 10]


def fit():
    n = len(HX)
    mx, my = sum(HX) / n, sum(HY) / n
    sxx = sum((x - mx) ** 2 for x in HX)
    sxy = sum((x - mx) * (y - my) for x, y in zip(HX, HY))
    b1 = sxy / sxx
    return mx, my, sxx, sxy, b1, my - b1 * mx


def check_regression():
    mx, my, sxx, sxy, b1, b0 = fit()
    assert (mx, my, sxx, sxy) == (4, 8, 10, 13)
    close(b1, 1.3)
    close(b0, 2.8)
    fitted = [b0 + b1 * x for x in HX]
    res = [y - f for y, f in zip(HY, fitted)]
    for a, b in zip(res, [-0.4, 0.3, 0, 0.7, -0.6]):
        close(a, b, 1e-9)
    sse = sum(r * r for r in res)
    sst = sum((y - my) ** 2 for y in HY)
    close(sse, 1.1, 1e-9)
    close(sst, 18)
    close(sst - sse, 16.9, 1e-9)
    close(1 - sse / sst, 0.9389, 5e-5)
    se = sqrt(sse / 3)
    close(se, 0.6055, 5e-5)
    close(sqrt(sst / 4), 2.121, 5e-4)
    close(se / sqrt(sxx), 0.1915, 5e-5)
    close(b1 / (se / sqrt(sxx)), 6.79, 5e-3)
    close(sqrt(1 - sse / sst), 0.969, 5e-4)
    close(b0 + b1 * 7, 11.9, 1e-9)
    t3 = upper_point(lambda x: tpdf(x, 3), 0.025, 0, 20, 2000)
    close(t3, 3.182, 1e-3)
    # Your turn: x = 1, 2, 3, 4; y = 2, 4, 5, 7
    xs, ys = [1, 2, 3, 4], [2, 4, 5, 7]
    mx, my = 2.5, 4.5
    b1 = sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / sum((x - mx) ** 2 for x in xs)
    close(b1, 1.6)
    close(my - b1 * mx, 0.5)


def draw_regression():
    mx, my, sxx, sxy, b1, b0 = fit()
    s = Svg(660, 300, 'Least-squares line for trips per day against household size')
    p = Plot(s, 60, 50, 260, 170, 1, 7, 3, 13)
    p.axes(range(1, 8), [4, 6, 8, 10, 12], 'household size x', 'trips per day y')
    p.curve([(1, b0 + b1), (7, b0 + 7 * b1)], RED, width=2)
    for x, y in zip(HX, HY):
        (ax, ay), (bx, by) = p.P(x, y), p.P(x, b0 + b1 * x)
        s.line(ax, ay, bx, by, color=ORANGE, width=2)
        p.dot(x, y, BLUE)
    p.dot(4, 8, INK, r=5)
    s.text(*p.P(2.6, 11.5), 'ŷ = 2.8 + 1.3x', size=13, color=RED, weight='bold')
    s.text(190, 26, 'Orange = residuals; the line passes through (4, 8)', size=12, weight='bold')
    q = Plot(s, 410, 50, 220, 170, 1.5, 6.5, -1, 1)
    q.axes(range(2, 7), [-1, -0.5, 0, 0.5, 1], 'x', 'residual', yfmt=fmt(1))
    q.curve([(1.5, 0), (6.5, 0)], GREY, width=1.5, dash='5 4')
    for x, y in zip(HX, HY):
        q.dot(x, y - (b0 + b1 * x), ORANGE)
    s.text(520, 26, 'Residuals −0.4, 0.3, 0, 0.7, −0.6', size=12, weight='bold')
    s.text(330, 290, 'Residuals add to 0. The slight arch is weak evidence of curvature with only five points.', size=12, color=GREY)
    s.save('geg413-reg-fit.svg', OUT)

    s = Svg(640, 230, 'Splitting the total variation: SST = SSR + SSE')
    total = 18
    x0, w = 60, 520
    s.rect(x0, 60, w * 16.9 / total, 50, GREEN, stroke=GREEN, opacity=0.4)
    s.rect(x0 + w * 16.9 / total, 60, w * 1.1 / total, 50, ORANGE, stroke=ORANGE, opacity=0.6)
    s.text(x0 + w * 16.9 / total / 2, 90, 'SSR = b₁²Sxx = 16.9 (explained by the line)', size=13, weight='bold')
    s.text(x0 + w - 10, 135, 'SSE = 1.1', size=12, weight='bold', anchor='end', color=ORANGE)
    s.text(320, 40, 'SST = Σ(y − ȳ)² = 18', size=13, weight='bold')
    s.text(320, 175, 'R² = 16.9/18 = 0.939;  standard error of estimate sₑ = √(1.1/3) = 0.606', size=12)
    s.text(320, 200, 'slope t = 1.3/(0.606/√10) = 6.79 > t₀.₀₂₅(3) = 3.182: the slope is significant', size=12)
    s.save('geg413-reg-anova.svg', OUT)


# ================================================================ analysis of variance (05/03)

FERT = [[20, 22, 21, 23], [25, 27, 26, 26], [22, 23, 24, 23]]
TENS = [[2, 5, 10, 11], [7, 11, 14, 16], [3, 8, 9, 12]]


def anova(groups):
    allx = [x for g in groups for x in g]
    grand = sum(allx) / len(allx)
    means = [sum(g) / len(g) for g in groups]
    ssb = sum(len(g) * (m - grand) ** 2 for g, m in zip(groups, means))
    ssw = sum((x - m) ** 2 for g, m in zip(groups, means) for x in g)
    k, n = len(groups), len(allx)
    return grand, means, ssb, ssw, (ssb / (k - 1)) / (ssw / (n - k))


def check_anova():
    grand, means, ssb, ssw, F = anova(FERT)
    assert (grand, means, ssb, ssw, F) == (23.5, [21.5, 26.0, 23.0], 42.0, 9.0, 21.0)
    allx = [x for g in FERT for x in g]
    cf = sum(allx) ** 2 / 12
    assert (sum(allx), sum(x * x for x in allx), cf) == (282, 6678, 6627)
    assert sum(sum(g) ** 2 / 4 for g in FERT) - cf == 42
    grand, means, ssb, ssw, F = anova(TENS)
    assert (grand, means, ssb, ssw) == (9, [7, 12, 8], 56, 142)
    close(ssw / 9, 15.78, 5e-3)
    close(F, 1.775, 5e-4)
    f29 = upper_point(lambda x: fpdf(x, 2, 9), 0.05, 0.5, 20, 2000)
    close(f29, 4.26, 5e-3)
    # Your turn: three groups of three
    g3 = [[4, 5, 6], [6, 7, 8], [8, 9, 10]]
    grand, means, ssb, ssw, F = anova(g3)
    assert (grand, means, ssb, ssw, F) == (7, [5, 7, 9], 24, 6, 12)
    f26 = upper_point(lambda x: fpdf(x, 2, 6), 0.05, 0.5, 30, 3000)
    close(f26, 5.14, 5e-3)


def draw_anova():
    s = Svg(660, 310, 'Two one-way ANOVAs: spread between groups against spread within them')
    for i, (groups, title, lo, hi, step, labels) in enumerate(
            ((FERT, 'Fertilisers: F = 21 (significant)', 18, 29, 2, ['A', 'B', 'C']),
             (TENS, 'Tensile strength: F = 1.77 (not significant)', 0, 18, 4, ['P1', 'P2', 'P3']))):
        grand, means, *_ = anova(groups)
        p = Plot(s, 70 + 330 * i, 50, 230, 190, 0.4, 3.6, lo, hi)
        p.axes([1, 2, 3], list(range(lo, hi + 1, step)), 'group', 'yield' if i == 0 else 'strength',
               xfmt=lambda v, L=labels: L[int(v) - 1])
        p.curve([(0.4, grand), (3.6, grand)], GREY, width=1.5, dash='5 4')
        for j, (g, m) in enumerate(zip(groups, means)):
            seen = {}
            for x in g:
                seen[x] = seen.get(x, 0) + 1
                p.dot(j + 1 + 0.12 * (seen[x] - 1), x, BLUE, r=4.5)
            (ax, ay), (bx, by) = p.P(j + 0.75, m), p.P(j + 1.25, m)
            s.line(ax, ay, bx, by, color=RED, width=3)
        s.text(185 + 330 * i, 26, title, size=12, weight='bold')
    s.text(330, 300, 'Red bars: group means. Dashed: grand mean. Left, the means are far apart and the groups tight; right, the reverse.',
           size=11, color=GREY)
    s.save('geg413-anova-groups.svg', OUT)

    s = Svg(640, 300, 'The F(2, 9) distribution with the two observed F values')
    p = Plot(s, 70, 40, 520, 200, 0, 8, 0, 1)
    p.axes(range(0, 9), [0, 0.5, 1], 'F', 'f(F)', yfmt=fmt(1))
    shade(p, lambda x: fpdf(x, 2, 9), 4.256, 8, RED, 0.45)
    p.curve(fn_pts(lambda x: fpdf(x, 2, 9), 0.001, 8), PURPLE)
    vline(p, 4.256, RED, '5% point 4.26', top=0.45)
    vline(p, 1.775, GREEN, 'tensile 1.77', top=0.65)
    s.text(*p.P(7.4, 0.2), 'fertilisers: 21 →', size=12, color=BLUE, weight='bold')
    s.text(320, 290, 'Reject H0 (all means equal) only when F lands in the shaded 5% tail.', size=12, color=GREY)
    s.save('geg413-anova-f.svg', OUT)


# ================================================================ payoff tables (operations-research/14a)

PROBS = [0.2, 0.4, 0.4]           # only two spades make, three make, four make
NV = {2: [110, 140, 170], 3: [-50, 140, 170], 4: [-100, -50, 420]}
VUL = {2: [110, 140, 170], 3: [-100, 140, 170], 4: [-200, -100, 620]}


def emv(row):
    return sum(p * x for p, x in zip(PROBS, row))


def sd(row):
    m = emv(row)
    return sqrt(sum(p * (x - m) ** 2 for p, x in zip(PROBS, row)))


def check_payoff():
    assert [round(emv(NV[b]), 6) for b in (2, 3, 4)] == [146, 114, 128]
    assert [round(emv(VUL[b]), 6) for b in (2, 3, 4)] == [146, 104, 168]
    close(sd(NV[2]), 22.45, 5e-3)
    close(sd(VUL[4]), 370.86, 5e-3)
    close(sd(NV[4]), 239.12, 5e-3)
    close(sum(p * max(NV[b][j] for b in NV) for j, p in enumerate(PROBS)), 246)
    close(sum(p * max(VUL[b][j] for b in VUL) for j, p in enumerate(PROBS)), 326)
    best = [max(NV[b][j] for b in NV) for j in range(3)]
    regret = {b: max(best[j] - NV[b][j] for j in range(3)) for b in NV}
    assert regret == {2: 250, 3: 250, 4: 210}
    assert max(NV, key=lambda b: max(NV[b])) == 4 and max(NV, key=lambda b: min(NV[b])) == 2
    lap = {b: sum(NV[b]) / 3 for b in NV}
    close(lap[2], 140)
    close(lap[3], 86.667, 5e-4)
    close(lap[4], 90)
    under = Fr(15, 36) - Fr(21, 36)
    seven = 4 * Fr(6, 36) - Fr(30, 36)
    assert under == seven == Fr(-1, 6)
    # Your turn: Hurwicz with optimism 0.6 on the not-vulnerable table
    hz = {b: 0.6 * max(NV[b]) + 0.4 * min(NV[b]) for b in NV}
    close(hz[2], 146)
    close(hz[3], 82)
    close(hz[4], 212)


def draw_payoff():
    s = Svg(660, 300, 'Bridge bidding payoff tables with expected scores')
    cols = ['bid', 'only 2 make (0.2)', '3 make (0.4)', '4 make (0.4)', 'EMV']
    for i, (tab, title, best) in enumerate(((NV, 'Not vulnerable', 2), (VUL, 'Vulnerable', 4))):
        rows = [[f'{b} spades'] + [str(x) for x in tab[b]] + [f'{emv(tab[b]):g}'] for b in (2, 3, 4)]
        hi = {(best - 2, c): GREEN for c in range(5)}
        s.text(330, 28 + 135 * i, title, size=13, weight='bold')
        table(s, 20, 38 + 135 * i, cols, rows, [90, 160, 120, 120, 120], rh=24, size=12, hi=hi)
    s.text(330, 292, 'Green row: the bid with the highest expected score. Vulnerability raises both the bonus and the penalty.',
           size=11, color=GREY)
    s.save('geg413-payoff-bridge.svg', OUT_OR)

    s = Svg(660, 300, 'The spread of the score: bid 2 against bid 4 when vulnerable')
    for i, (row, title, col) in enumerate(((VUL[2], 'Bid 2: mean 146, SD 22', BLUE), (VUL[4], 'Bid 4: mean 168, SD 371', ORANGE))):
        p = Plot(s, 60 + 330 * i, 50, 240, 170, -300, 700, 0, 0.5)
        p.axes([-200, 0, 200, 400, 600], [0, 0.2, 0.4], 'score', 'probability', yfmt=fmt(1))
        for x, pr in zip(row, PROBS):
            bar(p, x - 5, x + 5, pr, col, 0.8)
        vline(p, emv(row), RED, f'mean {emv(row):g}', top=0.48)
        s.text(180 + 330 * i, 26, title, size=12, weight='bold')
    s.text(330, 290, 'Bid 4 has the higher expected score but a 60% chance of a negative one: a risk-averse player may prefer bid 2.',
           size=11, color=GREY)
    s.save('geg413-payoff-spread.svg', OUT_OR)

    s = Svg(660, 280, 'Under or over seven: three ₦1 bets with the same expected loss')
    bets = [('under 7', [(1, 15 / 36), (-1, 21 / 36)]), ('over 7', [(1, 15 / 36), (-1, 21 / 36)]),
            ('exactly 7 (pays ₦4)', [(4, 6 / 36), (-1, 30 / 36)])]
    for i, (name, dist) in enumerate(bets):
        p = Plot(s, 50 + 210 * i, 50, 160, 150, -2, 5, 0, 1)
        p.axes([-1, 0, 1, 4], [0, 0.5, 1], 'win (₦)', '', yfmt=fmt(1))
        for x, pr in dist:
            bar(p, x - 0.35, x + 0.35, pr, GREEN if x > 0 else RED, 0.55)
            s.text(p.P(x, pr)[0], p.P(x, pr)[1] - 5, f'{round(pr * 36)}/36', size=11, weight='bold')
        s.text(130 + 210 * i, 30, name, size=12, weight='bold')
    s.text(330, 260, 'Each bet: expected value = −₦1/6. The house edge is the same whichever you choose.', size=12, color=GREY)
    s.save('geg413-payoff-dice.svg', OUT_OR)


# ================================================================ question bank answers

def check_bank():
    # undated paper
    q = 0.5
    close(1 - (1 - q) * (1 - q * (1 - (1 - q) ** 2)), 0.6875)                 # Q2b network
    surv = 6 * ((0.25 * 0.5 - 0.5 ** 3 / 3) - (0.25 * -0.3 - (-0.3) ** 3 / 3))
    close(surv, 0.896, 5e-4)
    close(surv ** 3, 0.7193, 5e-4)                                           # Q3c bulbs
    close(simpson(lambda x: x * 6 * (x - 2) * (3 - x), 2, 3), 2.5)
    close(simpson(lambda x: x * x * 6 * (x - 2) * (3 - x), 2, 3) - 6.25, 0.05)
    close(2 + solve_inc(lambda u: 3 * u * u - 2 * u ** 3, 0.95, 0, 1), 2.865, 5e-4)   # Q3b capacity
    close(sum(pois(10, k) for k in range(9)), 0.3328, 5e-5)                  # Q4g
    # 2019/20
    close(binom(6, 0.1, 0) + binom(6, 0.1, 1), 0.8857, 5e-5)
    close(1 - exp(-6) * (1 + 6 + 18), 0.938, 5e-4)
    close(1 - 0.99 ** 10 - 10 * 0.01 * 0.99 ** 9, 0.0043, 5e-5)              # Q4b bit errors
    close(simpson(lambda x: x * 4 * x * (9 - x * x) / 81, 0, 3), 1.6)
    close(sqrt(9 - sqrt(40.5)), 1.6236, 5e-4)
    # 2024/25
    close(p_two_or_more(167, 0.01), 0.4984, 5e-4)
    close(p_two_or_more(168, 0.01), 0.5016, 5e-4)
    close(sqrt(167 * 0.01 * 0.99), 1.286, 5e-4)
    close(Fr(1, 2) / Fr(7, 10), Fr(5, 7))
    close(1 - exp(-2.5), 0.9179, 5e-5)
    # 2025/26
    close(sum(binom(6, 0.6, k) for k in range(3, 7)), 0.8208, 5e-5)
    p12 = 0.75 * ((1 - 1 / 3) - (0.2 - 0.2 ** 3 / 3))
    close(p12, 0.352, 5e-4)
    close(p12 ** 5, 0.0054, 5e-5)
    close(1 - p12 ** 5 - 5 * (1 - p12) * p12 ** 4, 0.9449, 5e-4)
    s18 = 6 * ((0.25 * 0.5 - 0.5 ** 3 / 3) - (0.25 * -0.2 - (-0.2) ** 3 / 3))
    close(s18, 0.784, 5e-4)
    close(s18 ** 4, 0.378, 5e-4)
    close(0.15 / 0.325, 0.4615, 5e-5)
    close((120 * 4.17 + 180 * 3.61) / 300, 3.834, 5e-4)


# ================================================================ main

def main():
    for name in sorted(globals()):
        if name.startswith('check_'):
            globals()[name]()
    for name in sorted(globals()):
        if name.startswith('draw_'):
            globals()[name]()
    print('all GEG 413 numbers check out')


if __name__ == '__main__':
    main()
