"""Draw the pictures for the six GEG 413 mock exams, and check every number and mark in them.

    python3 scripts/diagrams/geg413_mocks.py      # run from the vault root

The papers are old-unilag-systems-engineering/400l/geg-413-mock-exam-1.md to -6.md: 1 = 2025/26, 2 = 2024/25,
3 = 2019/20, 4 = a real paper with no year on it, 5 and 6 are ours. The answers are computed here and each one must
be printed in its paper. Output: mathematics/images/geg413-m<paper>-*.svg.
"""
import os
import re
import sys
from fractions import Fraction as Fr
from math import comb, exp, factorial, gamma, lgamma, log, pi, sqrt

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from statistics_geg413 import (  # noqa: E402
    BLUE, GREEN, GREY, ORANGE, OUT, PURPLE, RED, Phi, anova, arrow, bar, binom, box, chi2pdf, close, fmt, fn_pts, fpdf,
    gamma_pdf, npdf, pois, shade, simpson, tpdf, upper_point, vline)
from svgkit import INK, Svg  # noqa: E402
from systems_simulation import Plot  # noqa: E402

PAPER = 'old-unilag-systems-engineering/400l/geg-413-mock-exam-%d.md'
FREQ = [3, 6, 3, 2, 4, 1, 0, 0, 1]
CUBES = [4, 10, 14, 8, 4]
PROCESSES = [[2, 5, 10, 11], [7, 11, 14, 16], [3, 8, 9, 12]]
LINES = [[12, 14, 13], [16, 18, 17, 17], [13, 15, 14]]
TRIPS = ([2, 3, 4, 5, 6], [5, 7, 8, 10, 10])
FUEL = ([10, 20, 30, 40, 50], [14, 19, 23, 30, 34])
BRIDGE_P = [0.2, 0.4, 0.4]
BRIDGE = {'no': {2: [110, 140, 170], 3: [-50, 140, 170], 4: [-100, -50, 420]},
          'yes': {2: [110, 140, 170], 3: [-100, 140, 170], 4: [-200, -100, 620]}}
GEN = {'small': [40, 40, 40], 'medium': [20, 60, 60], 'large': [-30, 50, 110]}
GEN_P = [0.3, 0.5, 0.2]


def light(x):
    return 0.75 * (1 - (x - 1) ** 2)


def tank(x):
    return 6 * (x - 2) * (3 - x)


def score(x):
    return 4 * x * (9 - x * x) / 81


def ev(p, row):
    return sum(a * b for a, b in zip(p, row))


# ================================================================ pictures

def save(s, name):
    s.save(f'geg413-{name}.svg', OUT)


def pdf_plot(title, f, a, b, top, xticks, yticks, xlabel, xfmt=str, yfmt=fmt(1), h=330):
    s = Svg(620, h, title)
    p = Plot(s, 80, 40, 500, h - 110, a, b, 0, top)
    p.axes(xticks, yticks, xlabel, 'f(x)', xfmt=xfmt, yfmt=yfmt)
    return s, p


def groups_plot(name, title, groups, labels, top, step, ylabel):
    grand, means, *_ = anova(groups)
    s = Svg(620, 360, title)
    p = Plot(s, 80, 30, 500, 270, 0, 3.7, 0, top)
    p.axes([], range(0, top + 1, step), '', ylabel)
    p.curve([(0, grand), (3.7, grand)], GREY, width=1.8, dash='7 5')
    s.text(p.left + p.w - 4, p.P(0, grand)[1] - 6, f'overall mean {grand:g}', size=12, color=GREY, anchor='end')
    for i, (g, m, lab, col) in enumerate(zip(groups, means, labels, (BLUE, ORANGE, GREEN))):
        c = i + 0.5
        p.curve([(c - 0.25, m), (c + 0.25, m)], col, width=4)
        s.text(p.P(c - 0.28, m)[0], p.P(0, m)[1] + 5, f'{m:g}', size=14, color=col, weight='bold', anchor='end')
        for j, v in enumerate(g):
            p.dot(c - 0.12 + 0.24 * j / (len(g) - 1), v, col, 6)
        s.text(p.P(c, 0)[0], p.top + p.h + 20, lab, size=13, weight='bold')
    save(s, name)


def draw_m1():
    s, p = pdf_plot('The life of a warning light: 0.352 of the area is beyond 1.2 thousand hours', light, 0, 2, 0.9,
                    [0, 0.4, 0.8, 1.2, 1.6, 2], [0, 0.3, 0.6, 0.9], 'life (thousands of hours)')
    shade(p, light, 1.2, 2, GREEN)
    p.curve(fn_pts(light, 0, 2), BLUE)
    vline(p, 1.2, GREEN, top=light(1.2))
    s.text(p.P(1.5, 0)[0], p.P(0, 0.25)[1], '0.352', size=17, weight='bold', color=GREEN)
    save(s, 'm1-light')

    groups_plot('m1-anova', 'Twelve strengths by process, with means 7, 12 and 8 and overall mean 9', PROCESSES,
                ['Process 1', 'Process 2', 'Process 3'], 18, 3, 'strength')

    s = Svg(640, 270, 'Tree of bids: Olive wins with probability 0.15 + 0.175 = 0.325')
    s.circle(50, 130, 6, INK)
    for y, pr, lab, col, wins in ((70, '0.3', 'Base does not bid', ORANGE, ('0.5', '0.15')), (190, '0.7', 'Base bids', BLUE, ('0.25', '0.175'))):
        s.line(50, 130, 180, y, color=col, width=2.2)
        s.text(110, (130 + y) / 2 - 10, pr, size=13, weight='bold', color=col)
        box(s, 180, y - 20, 150, 40, lab, col)
        s.line(330, y, 450, y, color=col, width=2.2)
        s.text(390, y - 8, wins[0], size=13, weight='bold', color=col)
        box(s, 450, y - 20, 165, 40, f'Olive wins: {wins[1]}', GREEN)
    s.text(320, 252, 'Olive wins: 0.15 + 0.175 = 0.325, and 0.15 of that is without Base.', size=13, weight='bold')
    save(s, 'm1-bids')

    s = Svg(620, 340, 'Frequencies of the values 0 to 8, with mode 1, median 2 and mean 2.35')
    p = Plot(s, 70, 50, 510, 220, -0.6, 8.6, 0, 7)
    p.axes(range(9), range(0, 8), 'x', 'frequency')
    for x, f in enumerate(FREQ):
        if f:
            bar(p, x - 0.35, x + 0.35, f, BLUE)
    for x, lab, col, yy in ((1, 'mode 1', PURPLE, 42), (2, 'median 2', GREEN, 26), (2.35, 'mean 2.35', RED, 42)):
        px = p.P(x, 0)[0]
        s.line(px, p.top + p.h, px, yy + 5, color=col, width=2, dash='5 4')
        s.text(px + (0 if x < 2.2 else 6), yy, lab, size=12, color=col, weight='bold', anchor='middle' if x < 2.2 else 'start')
    save(s, 'm1-freq')
    two_normals('m1-signals', 'Signals 0 and 1 with a cut-off at 0.5: both errors are 0.3085', 0, 1, 1, 0.5, -3, 4,
                range(-3, 5), 'received value x', 'a 0 was sent', 'a 1 was sent', '0.3085', '0.3085')


def two_normals(name, title, m0, m1, sd, c, a, b, ticks, xlabel, lab0, lab1, t1, t2):
    s = Svg(640, 370, title)
    top = npdf(m0, m0, sd) * 1.15
    p = Plot(s, 40, 50, 570, 220, a, b, 0, top)
    p.axes(ticks, [], xlabel, '')
    f0, f1 = (lambda x: npdf(x, m0, sd)), (lambda x: npdf(x, m1, sd))
    shade(p, f0, c, b, RED, 0.45)
    shade(p, f1, a, c, ORANGE, 0.45)
    p.curve(fn_pts(f0, a, b), BLUE)
    p.curve(fn_pts(f1, a, b), GREEN)
    vline(p, c, INK, f'cut-off {c:g}', size=13)
    s.text(p.P(m0 - sd, 0)[0] - 8, p.P(0, f0(m0 - sd))[1] - 8, lab0, size=13, color=BLUE, weight='bold', anchor='end')
    s.text(p.P(m1 + sd, 0)[0] + 8, p.P(0, f1(m1 + sd))[1] - 8, lab1, size=13, color=GREEN, weight='bold', anchor='start')
    s.rect(110, 335, 16, 16, RED, opacity=0.45)
    s.text(132, 348, f'Type I error: {t1}', size=13, anchor='start')
    s.rect(350, 335, 16, 16, ORANGE, opacity=0.45)
    s.text(372, 348, f'Type II error: {t2}', size=13, anchor='start')
    save(s, name)


def draw_m2():
    se = 75 / sqrt(40)
    f = lambda x: npdf(x, 500, se)  # noqa: E731
    s = Svg(620, 330, 'The sample mean if the claim is true: 465 is 2.95 standard errors below 500')
    p = Plot(s, 50, 50, 530, 210, 455, 545, 0, f(500) * 1.1)
    p.axes(range(460, 541, 20), [], 'sample mean (naira)', '')
    shade(p, f, 455, 465, RED, 0.6)
    p.curve(fn_pts(f, 455, 545), BLUE)
    vline(p, 500, GREY, 'claimed mean 500', size=12)
    vline(p, 465, RED, top=f(500) * 0.45)
    s.text(p.P(465, 0)[0], p.P(0, f(500) * 0.45)[1] - 22, 'our sample: 465', size=13, color=RED, weight='bold')
    s.text(p.P(465, 0)[0], p.P(0, f(500) * 0.45)[1] - 6, 'area below it: 0.0016', size=12, color=RED)
    save(s, 'm2-clt')

    s = Svg(640, 340, 'Expected score of each bid, not vulnerable and vulnerable')
    p = Plot(s, 70, 50, 540, 220, 0, 7, 0, 200)
    p.axes([], range(0, 201, 50), '', 'expected score')
    for g, (key, lab) in enumerate((('no', 'not vulnerable'), ('yes', 'vulnerable'))):
        vals = {b: ev(BRIDGE_P, BRIDGE[key][b]) for b in (2, 3, 4)}
        for i, (b, v) in enumerate(vals.items()):
            x = 0.4 + g * 3.5 + i
            best = v == max(vals.values())
            bar(p, x, x + 0.8, v, GREEN if best else BLUE, 0.6 if best else 0.3)
            s.text(p.P(x + 0.4, 0)[0], p.P(0, v)[1] - 7, f'{v:.0f}', size=14, weight='bold', color=GREEN if best else INK)
            s.text(p.P(x + 0.4, 0)[0], p.top + p.h + 17, f'bid {b}', size=12)
        s.text(p.P(1.8 + g * 3.5, 0)[0], p.top + p.h + 42, lab, size=14, weight='bold')
    save(s, 'm2-bridge')

    s = Svg(620, 280, 'Venn diagram with A only 0.4, both 0.1, B only 0.2 and neither 0.3')
    s.rect(30, 20, 560, 240, '#f9fafb', stroke='#9ca3af')
    for cx, r, col in ((240, 95, BLUE), (375, 72, ORANGE)):
        s.add(f'<circle cx="{cx}" cy="140" r="{r}" fill="{col}" fill-opacity="0.2" stroke="{col}" stroke-width="2"/>')
    for x, y, t in ((210, 146, '0.4'), (319, 146, '0.1'), (395, 146, '0.2'), (555, 245, '0.3')):
        s.text(x, y, t, size=18, weight='bold')
    s.text(170, 50, 'A: 0.5', size=15, weight='bold', color=BLUE)
    s.text(440, 65, 'B: 0.3', size=15, weight='bold', color='#b45309')
    save(s, 'm2-venn')

    s, p = pdf_plot('Standard normal, and the same variable given that it is positive', npdf, -3, 3, 0.9, range(-3, 4),
                    [0, 0.2, 0.4, 0.6, 0.8], 'x (in units of σ)')
    half = lambda x: 2 * npdf(x)  # noqa: E731
    shade(p, half, 0, 3, GREEN, 0.2)
    p.curve(fn_pts(npdf, -3, 3), BLUE)
    p.curve([(0, 0), (0, half(0))] + fn_pts(half, 0, 3), GREEN)
    vline(p, sqrt(2 / pi), RED, top=half(0.798))
    s.text(p.P(0.9, 0)[0], p.P(0, 0.68)[1], 'mean 0.798σ', size=13, color=RED, weight='bold', anchor='start')
    s.text(p.P(1.5, 0)[0], p.P(0, 0.32)[1], 'given X > 0', size=13, color=GREEN, weight='bold', anchor='start')
    s.text(p.P(-1.2, 0)[0], p.P(0, 0.24)[1], 'all of X', size=13, color=BLUE, weight='bold', anchor='end')
    save(s, 'm2-half')


def draw_m3():
    s = Svg(620, 340, 'The cdf of March rainfall: up to one-third at 1, then to 1 at 2')
    p = Plot(s, 80, 30, 500, 240, -0.5, 2.8, 0, 1.15)
    p.axes([0, 1, 2], [0, 1 / 3, 1], 'rainfall x', 'F(x)', yfmt=lambda v: '1/3' if 0 < v < 1 else f'{v:g}')
    p.curve([(-0.5, 0), (0, 0), (1, 1 / 3), (2, 1), (2.8, 1)], BLUE, width=3.5)
    for q in ((0, 0), (1, 1 / 3), (2, 1)):
        p.dot(*q, RED, 6)
    s.text(p.P(0.45, 0)[0], p.P(0, 0.24)[1], 'x/3', size=15, weight='bold', color=BLUE, anchor='end')
    s.text(p.P(1.42, 0)[0], p.P(0, 0.7)[1], '(2x − 1)/3', size=15, weight='bold', color=BLUE, anchor='end')
    save(s, 'm3-rain')

    s = Svg(560, 330, 'A circle of radius R, a smaller circle of radius a, and a strip at x')
    cx, cy, big, small, off = 270, 160, 130, 62, 85
    s.add(f'<circle cx="{cx}" cy="{cy}" r="{big}" fill="{BLUE}" fill-opacity="0.12" stroke="{BLUE}" stroke-width="2.5"/>')
    s.add(f'<circle cx="{cx}" cy="{cy}" r="{small}" fill="{GREEN}" fill-opacity="0.35" stroke="{GREEN}" stroke-width="2"/>')
    s.line(cx - 160, cy, cx + 175, cy, color=GREY)
    s.line(cx, cy + 140, cx, cy - 150, color=GREY)
    half = sqrt(big ** 2 - off ** 2)
    s.line(cx + off, cy - half, cx + off, cy + half, color=RED, width=5)
    s.text(cx + off + 6, cy + 18, 'x', size=14, weight='bold', color=RED, anchor='start')
    s.text(cx + off + 62, cy - half + 2, 'length 2√(R² − x²)', size=13, weight='bold', color=RED, anchor='start')
    d = 1 / sqrt(2)
    arrow(s, cx, cy, cx - big * d, cy - big * d, BLUE)
    s.text(cx - 76, cy - 52, 'R', size=16, weight='bold', color=BLUE)
    arrow(s, cx, cy, cx - small * d, cy + small * d, GREEN)
    s.text(cx - 14, cy + 34, 'a', size=16, weight='bold', color='#065f46')
    s.text(cx, 322, 'P(within a) = small area ÷ big area = a²/R²', size=13)
    save(s, 'm3-circle')

    s, p = pdf_plot('The pdf of the score, with mean 1.6, median 1.624 and mode 1.732', score, 0, 3, 0.6, range(4),
                    [0, 0.2, 0.4, 0.6], 'score x', h=350)
    p.curve(fn_pts(score, 0, 3), BLUE, width=3)
    for x, lab, col, dx, yy, anc in ((1.6, 'mean 1.6', RED, -10, 0.2, 'end'), (sqrt(9 - sqrt(40.5)), 'median 1.624', GREEN, -14, 0.32, 'end'),
                                     (sqrt(3), 'mode 1.732', PURPLE, 10, 0.2, 'start')):
        vline(p, x, col, top=score(x))
        s.text(p.P(x, 0)[0] + dx, p.P(0, yy)[1], lab, size=13, color=col, weight='bold', anchor=anc)
    save(s, 'm3-score')


def draw_m4():
    cum = [sum(FREQ[:i + 1]) for i in range(9)]
    s = Svg(620, 350, 'Cumulative frequency curve: 3, 9, 12, 14, 18, 19, 19, 19, 20')
    p = Plot(s, 70, 30, 510, 250, 0, 8.4, 0, 22)
    p.axes(range(9), range(0, 21, 5), 'x', 'cumulative frequency')
    p.curve(list(enumerate(cum)), BLUE, width=3)
    for x, c in enumerate(cum):
        p.dot(x, c, BLUE, 5)
        s.text(p.P(x, 0)[0] + 8, p.P(0, c)[1] + 16, c, size=12, weight='bold')
    p.curve([(2, 12), (2, 0)], RED, width=1.8, dash='5 4')
    s.text(p.P(2.1, 0)[0], p.P(0, 2)[1], 'median 2: the 10th and 11th values are here', size=13, color=RED, weight='bold', anchor='start')
    save(s, 'm4-ogive')

    s = Svg(640, 270, 'Switching network: S1 in parallel with S2 followed by the pair S3 and S4')
    for y in (50, 170):
        s.line(80, y, 560, y, width=2)
    for x in (80, 560):
        s.line(x, 50, x, 170, width=2)
    s.line(30, 110, 80, 110, width=2)
    s.line(560, 110, 610, 110, width=2)
    s.rect(330, 135, 170, 70, '#ffffff')
    for y in (135, 205):
        s.line(330, y, 500, y, width=2)
    for x in (330, 500):
        s.line(x, 135, x, 205, width=2)
    for x, y, lab in ((320, 50, 'S1'), (190, 170, 'S2'), (415, 135, 'S3'), (415, 205, 'S4')):
        s.rect(x - 32, y - 16, 64, 32, '#dbeafe', stroke=BLUE, width=1.5)
        s.text(x, y + 5, lab, size=14, weight='bold')
    for x, lab in ((25, 'a'), (616, 'b')):
        s.text(x, 100, lab, size=17, weight='bold')
    s.text(415, 176, 'pair: 0.75', size=13, weight='bold', color=GREEN)
    s.text(250, 208, 'lower branch: 0.375', size=13, weight='bold', color='#b45309')
    s.text(320, 255, 'whole network: 1 − 0.5 × 0.625 = 0.6875', size=14, weight='bold')
    save(s, 'm4-network')

    s, p = pdf_plot('Weekly petrol sales: a capacity of 2.865 leaves 5 percent of the area to its right', tank, 2, 3, 1.7,
                    [2, 2.2, 2.4, 2.6, 2.8, 3], [0, 0.5, 1, 1.5], 'weekly sales (tens of thousands of litres)')
    shade(p, tank, 2.865, 3, RED, 0.5)
    p.curve(fn_pts(tank, 2, 3), BLUE, width=3)
    vline(p, 2.5, GREY, top=1.5)
    s.text(p.P(2.51, 0)[0], p.P(0, 0.3)[1], 'mean 2.5', size=13, color=GREY, weight='bold', anchor='start')
    vline(p, 2.865, RED, top=1.2)
    s.text(p.P(2.875, 0)[0], p.P(0, 1.2)[1], 'capacity 2.865', size=12, color=RED, weight='bold', anchor='start')
    s.text(p.P(2.925, 0)[0], p.P(0, 0.6)[1], '5%', size=15, color=RED, weight='bold', anchor='start')
    save(s, 'm4-tank')
    fit_plot('m4-trips', 'Trips a day against household size with the line 2.8 + 1.3x', *TRIPS, 0, 7, 0, 12, range(8),
             range(0, 13, 2), 'household size', 'trips a day', 'ŷ = 2.8 + 1.3x')


def fit(xs, ys):
    n = len(xs)
    mx, my = sum(xs) / n, sum(ys) / n
    sxx = sum((x - mx) ** 2 for x in xs)
    b1 = sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / sxx
    sst = sum((y - my) ** 2 for y in ys)
    sse = sst - b1 * b1 * sxx
    se = sqrt(sse / (n - 2))
    return my - b1 * mx, b1, sxx, sst, sse, se, b1 / (se / sqrt(sxx))


def fit_plot(name, title, xs, ys, x0, x1, y0, y1, xt, yt, xl, yl, lab):
    b0, b1, *_ = fit(xs, ys)
    s = Svg(620, 340, title)
    p = Plot(s, 80, 30, 500, 240, x0, x1, y0, y1)
    p.axes(xt, yt, xl, yl)
    a, b = xs[0], xs[-1]
    p.curve([(a, b0 + b1 * a), (b, b0 + b1 * b)], GREEN, width=3)
    for x, y in zip(xs, ys):
        px, _ = p.P(x, y)
        s.line(px, p.P(x, y)[1], px, p.P(x, b0 + b1 * x)[1], color=RED, width=2)
        p.dot(x, y, BLUE, 6)
    s.text(p.left + 20, p.top + 24, lab, size=15, color=GREEN, weight='bold', anchor='start')
    s.text(p.left + p.w - 6, p.top + p.h - 14, 'red: the errors', size=12, color=RED, anchor='end')
    save(s, name)


def draw_m5():
    edges, cum = [20, 25, 30, 35, 40, 45], [0, 4, 14, 28, 36, 40]
    med = 30 + 6 / 14 * 5
    s = Svg(620, 350, 'Ogive of cube strength, with the median read off at about 32.1')
    p = Plot(s, 70, 30, 510, 250, 20, 46, 0, 42)
    p.axes(edges, range(0, 41, 10), 'strength (MPa)', 'cumulative frequency')
    p.curve(list(zip(edges, cum)), BLUE, width=3)
    for x, c in zip(edges, cum):
        p.dot(x, c, BLUE, 5)
        s.text(p.P(x, 0)[0] - 10, p.P(0, c)[1] - 8, c, size=12, weight='bold', anchor='end' if c else 'start')
    p.curve([(20, 20), (med, 20), (med, 0)], RED, width=1.8, dash='5 4')
    s.text(p.P(med, 0)[0] + 6, p.P(0, 5)[1], 'median 32.1', size=13, color=RED, weight='bold', anchor='start')
    save(s, 'm5-ogive')

    f = lambda t: gamma_pdf(t, 3, 0.5)  # noqa: E731
    s, p = pdf_plot('Weeks until the third breakdown: 0.6767 of the area is beyond 4 weeks', f, 0, 18, 0.16, range(0, 19, 3),
                    [0, 0.05, 0.1, 0.15], 'weeks t', yfmt=fmt(2))
    shade(p, f, 4, 18, GREEN)
    p.curve(fn_pts(f, 0, 18), BLUE)
    vline(p, 4, GREEN, top=f(4))
    vline(p, 6, RED, top=f(6))
    s.text(p.P(6.2, 0)[0], p.P(0, 0.02)[1], 'mean 6', size=13, color=RED, weight='bold', anchor='start')
    s.text(p.P(8, 0)[0], p.P(0, 0.042)[1], '0.6767', size=17, color='#065f46', weight='bold')
    save(s, 'm5-wait')
    groups_plot('m5-anova', 'Ten times by line, with means 13, 17 and 14 and overall mean 14.9', LINES, ['Line A', 'Line B', 'Line C'],
                20, 4, 'minutes per unit')
    two_normals('m5-power', 'The weld test: cut-off 103.29, Type I error 0.05 and Type II error 0.1963', 100, 105, 2, 103.29, 93, 112,
                range(94, 113, 2), 'sample mean (MPa)', 'mean 100', 'mean 105', '0.05', '0.1963')


def draw_m6():
    edges, f = [0, 10, 20, 40, 70], [6, 14, 16, 9]
    s = Svg(620, 340, 'Histogram with unequal classes: densities 0.6, 1.4, 0.8 and 0.3')
    p = Plot(s, 80, 30, 500, 240, 0, 70, 0, 1.6)
    p.axes(range(0, 71, 10), [0, 0.4, 0.8, 1.2, 1.6], 'journey time (minutes)', 'frequency density', yfmt=fmt(1))
    for a, b, k in zip(edges, edges[1:], f):
        bar(p, a, b, k / (b - a), BLUE)
        x = p.P((a + b) / 2, 0)[0]
        s.text(x, p.P(0, k / (b - a))[1] - 7, f'{k / (b - a):.1f}', size=14, weight='bold')
        s.text(x, p.P(0, 0.1)[1], f'{k} workers' if b - a > 10 else k, size=12)
    save(s, 'm6-density')

    g = lambda x: npdf(x, 50, 0.04)  # noqa: E731
    s = Svg(620, 330, 'Shaft diameters: 0.9104 of them lie between 49.92 and 50.06 mm')
    p = Plot(s, 50, 40, 530, 220, 49.86, 50.14, 0, 11)
    p.axes([49.88, 49.92, 49.96, 50, 50.04, 50.08, 50.12], [], 'diameter (mm)', '', xfmt=fmt(2))
    shade(p, g, 49.92, 50.06, GREEN)
    p.curve(fn_pts(g, 49.86, 50.14), BLUE)
    vline(p, 49.92, RED, '49.92', top=4)
    vline(p, 50.06, RED, '50.06', top=6)
    s.text(p.P(49.995, 0)[0], p.P(0, 4)[1], '0.9104', size=18, color='#065f46', weight='bold')
    save(s, 'm6-shaft')
    fit_plot('m6-fuel', 'Fuel against load with the line 8.7 + 0.51x', *FUEL, 0, 60, 0, 40, range(0, 61, 10), range(0, 41, 10),
             'load (kW)', 'litres an hour', 'ŷ = 8.7 + 0.51x')

    post = lambda x: 252 * x ** 6 * (1 - x) ** 2  # noqa: E731
    s, p = pdf_plot('Posterior pdf of p, with its top at 0.75 and its mean at 0.7', post, 0, 1, 3.4, [0, 0.2, 0.4, 0.6, 0.8, 1],
                    range(4), 'success probability p', yfmt=str)
    p.curve(fn_pts(post, 0, 1), BLUE, width=3)
    p.curve([(0, 1), (1, 1)], GREY, width=1.8, dash='7 5')
    s.text(p.P(0.03, 0)[0], p.P(0, 1)[1] - 8, 'prior: uniform', size=13, color=GREY, anchor='start')
    for x, lab, col, yy in ((0.7, 'Bayes 0.7', RED, 0.5), (0.75, 'maximum likelihood 0.75', GREEN, 3.2)):
        vline(p, x, col, top=post(x))
        s.text(p.P(x, 0)[0] - 8, p.P(0, yy)[1], lab, size=13, color=col, weight='bold', anchor='end')
    save(s, 'm6-posterior')

    s = Svg(560, 320, 'Expected payoff: small 40, medium 48, large 38')
    p = Plot(s, 80, 30, 440, 230, 0, 3, 0, 60)
    p.axes([], range(0, 61, 20), '', 'thousand naira a day')
    for i, (k, row) in enumerate(GEN.items()):
        v = ev(GEN_P, row)
        col = GREEN if k == 'medium' else BLUE
        bar(p, i + 0.2, i + 0.8, v, col, 0.6 if k == 'medium' else 0.3)
        s.text(p.P(i + 0.5, 0)[0], p.P(0, v)[1] - 8, f'{v:.0f}', size=16, weight='bold', color=col)
        s.text(p.P(i + 0.5, 0)[0], p.top + p.h + 20, k, size=14, weight='bold')
    save(s, 'm6-payoff')


# ================================================================ the numbers: (computed value, how the paper prints it)

def norm_table(z, printed):
    close(Phi(z), printed, 5.1e-5)


def nums_1():
    b6 = [binom(6, 0.6, k) for k in range(7)]
    one = simpson(light, 1.2, 2)
    bulb = simpson(lambda x: 6 * (0.25 - (x - 2) ** 2), 1.8, 2.5)
    p6 = [pois(6, k) for k in range(8)]
    grand, means, ssb, ssw, f = anova(PROCESSES)
    assert (grand, means, ssb, ssw) == (9, [7, 12, 8], 56, 142)
    close(upper_point(lambda x: fpdf(x, 2, 9), 0.05, 3, 6, 400), 4.26, 5e-2)
    win = 0.3 * 0.5 + 0.7 * 0.25
    assert Fr(15, 36) - Fr(21, 36) == 4 * Fr(6, 36) - Fr(30, 36) == Fr(-1, 6)
    assert sum(a + b < 7 for a in range(1, 7) for b in range(1, 7)) == 15
    assert (sum(FREQ), sum(x * k for x, k in enumerate(FREQ)), sum(x * x * k for x, k in enumerate(FREQ))) == (20, 47, 189)
    norm_table(0.5, 0.6915)
    close(simpson(light, 0, 2), 1)
    return [(b6[0], '0.0041'), (b6[1], '0.0369'), (b6[2], '0.1382'), (sum(b6[3:]), r'\mathbf{0.8208}'), (b6[6], r'\mathbf{0.0467}'),
            (one, r'\mathbf{0.352}'), (one ** 5, r'\mathbf{0.0054}'), (binom(5, 1 - one, 1), '0.0497'), (one ** 4, '0.015352'),
            (1 - one ** 5 - binom(5, 1 - one, 1), r'\mathbf{0.9449}'), (f, r'\mathbf{1.77}'), (ssw / 9, '15.78'),
            *[(p6[k], v) for k, v in enumerate(('0.0025', '0.0149', '0.0446', '0.0892', '0.1339', '0.1606'))],
            (sum(p6[:5]), r'\mathbf{0.2851}'), (p6[7], r'\mathbf{0.1377}'), (1 - sum(p6[:5]), r'\mathbf{0.7149}'),
            (p6[4] + p6[5], r'\mathbf{0.2945}'), (win, r'\mathbf{0.325}'), (0.15 / win, r'\mathbf{0.4615}'),
            ((120 * 4.17 + 180 * 3.61) / 300, r'\mathbf{3.834}'), (64 / 12, r'\mathbf{5.333}'), (bulb, r'\mathbf{0.784}'),
            (bulb ** 4, r'\mathbf{0.378}'), (1 - bulb ** 4, r'\mathbf{0.622}'), (sqrt(3.9275), r'\mathbf{1.98}'),
            (sqrt((189 - 47 ** 2 / 20) / 19), '2.03'), (exp(0.1), '1.105'), (1 - Phi(0.5), r'\mathbf{0.3085}')]


def nums_2():
    two = lambda n: 1 - 0.99 ** n - n * 0.01 * 0.99 ** (n - 1)  # noqa: E731
    assert two(167) <= 0.5 < two(168)
    assert all(two(n) < two(n + 1) for n in range(1, 200))
    s35 = [pois(3.5, k) for k in range(7)]
    emv = {k: [ev(BRIDGE_P, r) for r in v.values()] for k, v in BRIDGE.items()}
    for got, want in ((emv['no'], [146, 114, 128]), (emv['yes'], [146, 104, 168])):
        for a, b in zip(got, want):
            close(a, b)
    sq = ev(BRIDGE_P, [x * x for x in BRIDGE['yes'][4]])
    close(sq, 165760)
    d, w, p = [-300, 100, 250], [200, 50, -100], [0.2, 0.5, 0.3]
    close(ev(p, d), 65)
    close(ev(p, w), 35)
    close(ev(p, [a * b for a, b in zip(d, w)]), -17000)
    assert Fr(10, 15) * Fr(9, 14) == Fr(3, 7) and Fr(10, 15) * Fr(5, 14) == Fr(5, 21) and Fr(5, 15) * Fr(4, 14) == Fr(2, 21)
    norm_table(2.95, 0.9984)
    pm = lambda m: exp(-m) * (1 + m)  # noqa: E731
    for n, p_ in ((7, 0.3), (12, 0.45)):                      # Q1(b) for two binomials
        close(sum(x * x * binom(n, p_, x) for x in range(n + 1)), n * p_ * (1 - p_) + (n * p_) ** 2)
    m = simpson(lambda x: x * 2 * npdf(x), 0, 12)
    close(m, sqrt(2 / pi))
    close(simpson(lambda x: x * x * 2 * npdf(x), 0, 12) - m * m, 1 - 2 / pi)
    return [(75 / sqrt(40), r'\mathbf{11.86}'), (Phi(-35 / (75 / sqrt(40))), r'\mathbf{0.0016}'), (pm(1.6), '0.5249'), (pm(1.7), '0.4932'),
            (0.99 ** 167, '0.1867'), (1.67 * 0.99 ** 166, '0.3149'), (two(167), '**0.4984**'), (0.99 ** 168, '0.1848'),
            (1.68 * 0.99 ** 167, '0.3136'), (two(168), '0.5016'), (sqrt(1.6533), r'\mathbf{1.29}'), (exp(-3.5), '0.030197'),
            *[(s35[k], v) for k, v in enumerate(('0.0302', '0.1057', '0.1850', '0.2158', '0.1888', '0.1322', '0.0771'))],
            (sum(s35), '0.9347'), (1 - sum(s35), r'\mathbf{0.0653}'), (sqrt(sq - 168 ** 2), r'\mathbf{370.9}'),
            (sqrt(ev(BRIDGE_P, [x * x for x in BRIDGE['no'][2]]) - 146 ** 2), '22.4'), (0.75 / 0.8, r'\mathbf{0.9375}'),
            (0.9 ** 8, '0.43047'), (binom(10, 0.1, 2), r'\mathbf{0.1937}'), (pois(1, 2), r'\mathbf{0.1839}'),
            (exp(-2.5), r'\mathbf{0.0821}'), (1 - exp(-2.5), r'\mathbf{0.9179}'), (-17000 - 65 * 35, r'\mathbf{-19275}')]


def nums_3():
    q = 0.7                                                   # geometric with p = 0.3
    g = [(x, 0.3 * q ** (x - 1)) for x in range(1, 400)]
    m = sum(x * p for x, p in g)
    close(m, 1 / 0.3)
    close(sum(x * x * p for x, p in g) - m * m, 0.7 / 0.09)
    for a, b in ((2, 5), (-1, 4)):
        close(simpson(lambda x: x * x / (b - a), a, b), (a * a + a * b + b * b) / 3)
    mom = [simpson(lambda x: x ** k * score(x), 0, 3) for k in range(5)]
    close(mom[0], 1)
    for k in range(1, 5):
        close(mom[k], 8 * 3 ** k / ((k + 2) * (k + 4)))
    med = sqrt(9 - sqrt(40.5))
    close(simpson(score, 0, med), 0.5)
    assert score(sqrt(3)) > max(score(1.72), score(1.74))
    b200 = [binom(200, 0.05, k) for k in range(6)]
    close(sum(comb(200, k) * 0.05 ** k * 0.95 ** (200 - k) for k in range(6)), sum(b200))
    e = [10 ** k / factorial(k) for k in range(6)]
    close(simpson(lambda x: 2 * sqrt(max(0, 4 - x * x)) / (pi * 4), -2, 2, 40000), 1, 1e-4)
    return [(0.9 ** 6, '0.53144'), (0.9 ** 5, '0.59049'), (0.6 * 0.9 ** 5, '0.35429'), (0.9 ** 6 + 0.6 * 0.9 ** 5, r'\mathbf{0.8857}'),
            (25 * exp(-6), '0.0620'), (1 - 25 * exp(-6), r'\mathbf{0.9380}'), (0.99 ** 10, '0.90438'), (0.1 * 0.99 ** 9, '0.09135'),
            (1 - 0.99 ** 10 - 0.1 * 0.99 ** 9, r'\mathbf{0.0043}'), (mom[1], '**1.6**'), (mom[2], '**3**'), (mom[3], '**6.171**'),
            (mom[4], '**13.5**'), (sqrt(3), r'\mathbf{1.732}'), (med ** 2, '2.636'), (med, r'\mathbf{1.624}'), (0.95 ** 200, '0.000035'),
            *[(b200[k], v) for k, v in enumerate(('0.00004', '0.00037', '0.00193', '0.00671', '0.01740', '0.03590'))],
            (sum(b200), r'\mathbf{0.0623}'), (e[3], '166.67'), (e[4], '416.67'), (e[5], '833.33'), (sum(e), '1477.67'),
            (sum(e) * exp(-10), r'\mathbf{0.0671}')]


def nums_4():
    bulb = simpson(lambda x: 6 * (0.25 - (x - 1.5) ** 2), 1.2, 2)
    mt = simpson(lambda x: x * tank(x), 2, 3)
    close(mt, 2.5)
    cap = lambda v: 3 * v * v - 2 * v ** 3  # noqa: E731
    close(simpson(tank, 2, 2.865), 0.95, 5e-4)
    b0, b1, sxx, sst, sse, se, t = fit(*TRIPS)
    for got, want in ((b0, 2.8), (b1, 1.3), (sxx, 10), (sst, 18), (sse, 1.1)):
        close(got, want)
    close(upper_point(lambda x: tpdf(x, 3), 0.05, 1, 5, 400), 2.353, 2e-3)
    p10 = sum(pois(10, k) for k in range(9))
    p100 = sum(exp(-100 + k * log(100) - lgamma(k + 1)) for k in range(81))
    norm_table(1.95, 0.9744)
    d20 = [binom(20, 1 / 6, k) for k in range(6)]
    dice = [(r + b, r - b, r) for r in range(1, 7) for b in range(1, 7)]
    assert all(sum(x == s for x, _, _ in dice) == 6 - abs(s - 7) for s in range(2, 13))
    assert all(sum(y == d for _, y, _ in dice) == 6 - abs(d) for d in range(-5, 6))
    exy = sum(r * x for x, _, r in dice) / 36
    ys = (1.3, -0.4, 2.1)                                     # Q6(c): check the inverse and the sum of squares at a point
    x = ((ys[0] + 2 * ys[1] + ys[2]) / 3, (ys[0] - ys[1] + ys[2]) / 3, (ys[0] - ys[1] - 2 * ys[2]) / 3)
    for got, want in zip((sum(x), x[0] - x[1], x[1] - x[2]), ys):
        close(got, want, 1e-9)
    close(sum(v * v for v in x), (ys[0] ** 2 + 2 * ys[1] ** 2 + 2 * ys[2] ** 2 + 2 * ys[1] * ys[2]) / 3, 1e-9)
    return [(sqrt(3.9275), r'\mathbf{1.98}'), (1 - 0.5 * 0.625, r'\mathbf{0.6875}'),
            (simpson(lambda u: u * u * tank(u), 2, 3) - 6.25, r'\mathbf{0.05}'), (cap(0.86), '0.9467'), (cap(0.87), '0.9537'),
            (cap(0.865), '0.9502'), (bulb, '0.896'), (bulb ** 3, r'\mathbf{0.7193}'), (1 - sse / sst, r'\mathbf{0.939}'), (se, r'\mathbf{0.606}'),
            (sqrt(4.5), r'\mathbf{2.12}'), (se / sqrt(10), '0.1915'), (t, r'\mathbf{6.79}'), (p10, r'\mathbf{0.3328}'), (p100, '0.0226'),
            (Phi(-1.95), r'\mathbf{0.0256}'), (Phi(-2), '0.0228'), (91 / 6, '15.167'), (exy, '27.417'), (exy - 24.5, r'\mathbf{2.917}'),
            ((exy - 24.5) / (1.71 * 2.42), r'\mathbf{0.705}'), (1 / sqrt(2), '0.707'),
            *[(d20[k], v) for k, v in enumerate(('0.0261', '0.1043', '0.1982', '0.2379', '0.2022', '0.1294'))],
            (sum(d20), '0.8982'), (1 - sum(d20), r'\mathbf{0.1018}')]


def nums_5():
    mids = [22.5, 27.5, 32.5, 37.5, 42.5]
    sm, sq = ev(CUBES, mids), ev(CUBES, [m * m for m in mids])
    assert (sum(CUBES), sm, sq) == (40, 1290, 42850)
    close(upper_point(lambda x: chi2pdf(x, 15), 0.05, 15, 40, 150), 25.00, 5e-3)
    close(upper_point(lambda x: tpdf(x, 15), 0.025, 1, 4, 80), 2.131, 6e-4)
    close(upper_point(lambda x: fpdf(x, 15, 10), 0.05, 2, 4, 200), 2.85, 6e-3)
    close(upper_point(lambda x: fpdf(x, 2, 7), 0.05, 3, 6, 500), 4.74, 1e-2)
    grand, means, ssb, ssw, f = anova(LINES)
    for got, want in ((grand, 14.9), (ssb, 30.9), (ssw, 6)):
        close(got, want)
    assert sum(x * x for g in LINES for x in g) == 2257
    ex, ey, exy = Fr(2, 3) * (Fr(1, 3) + Fr(1, 2)), Fr(1, 3) * (Fr(1, 2) + Fr(4, 3)), Fr(2, 3) * (Fr(1, 6) + Fr(1, 3))
    assert (ex, ey, exy, exy - ex * ey) == (Fr(5, 9), Fr(11, 18), Fr(1, 3), Fr(-1, 162))
    close(simpson(lambda x: simpson(lambda y: Fr(2, 3) * (x + 2 * y) * x * y, 0, 1, 20), 0, 1, 20), 1 / 3)
    close(simpson(lambda x: gamma_pdf(x, 3, 0.5), 4, 90), 5 * exp(-2))
    assert sum((40, 10, 25, 60, 35, 30)) == 200
    norm_table(0.855, 0.8037)
    return [(sm / 40, r'\mathbf{32.25}'), (sqrt(sq / 40 - 32.25 ** 2), r'\mathbf{5.585}'), (30 + 30 / 14, r'\mathbf{32.14}'),
            (0.8 ** 6, '0.262144'), (56 * 0.8 ** 6 * 0.0075, r'\mathbf{0.1101}'), (8 * 0.15 * 0.85, r'\mathbf{1.02}'),
            (-8 * 0.15 * 0.05, r'\mathbf{-0.06}'), (0.95 ** 8, '0.6634'), (1 - 0.95 ** 8, r'\mathbf{0.3366}'), (gamma(4.5), r'\mathbf{11.63}'),
            (5 * exp(-2), r'\mathbf{0.6767}'), (225 / 15, r'\mathbf{15.0}'), (2.131 * 1.5, '3.20'), (84 - 3.1965, '80.80'),
            (84 + 3.1965, '87.20'), (36 / 16, r'\mathbf{2.25}'), (149 ** 2 / 10, '2220.1'), (6 / 7, '0.857'), (f, r'\mathbf{18.0}'),
            (100 + 1.645 * 2, r'\mathbf{103.29}'), (Phi(-0.855), r'\mathbf{0.1963}'), (1 - Phi(-0.855), r'\mathbf{0.8037}'),
            (6 / 200, r'\mathbf{0.03}')]


def nums_6():
    d = [x - 3 for x in (1, 2, 2, 3, 3, 3, 4, 6)]
    m = [sum(v ** k for v in d) / 8 for k in range(5)]
    assert (m[1], m[2], m[3], m[4]) == (0, 2, 2.25, 12.5)
    b0, b1, sxx, sst, sse, se, t = fit(*FUEL)
    for got, want in ((b0, 8.7), (b1, 0.51), (sxx, 1000), (sst, 262), (sse, 1.9)):
        close(got, want)
    close(upper_point(lambda x: tpdf(x, 3), 0.025, 2, 5, 600), 3.182, 2e-3)
    close(upper_point(lambda x: tpdf(x, 8), 0.05, 1, 4, 100), 1.860, 6e-4)
    a, b = [binom(20, 0.1, k) for k in range(5)], [binom(20, 0.3, k) for k in range(5)]
    norm_table(1.5, 0.9332)
    close(Phi(2), 0.9772, 6e-5)
    close(1 - Phi(2.326), 0.01, 5e-5)
    close(simpson(lambda p: 252 * p ** 6 * (1 - p) ** 2, 0, 1), 1)
    close(sum(pois(2, i) * pois(3, j) for i in range(3) for j in range(3 - i)), 18.5 * exp(-5))
    close(simpson(lambda y: 0.5 * exp(-y / 2), 0, 3), simpson(lambda y: chi2pdf(y, 2), 1e-12, 3), 1e-4)
    emv = [ev(GEN_P, r) for r in GEN.values()]
    for got, want in zip(emv, (40, 48, 38)):
        close(got, want)
    best = [max(r[j] for r in GEN.values()) for j in range(3)]
    assert best == [40, 60, 110] and [max(x - y for x, y in zip(best, r)) for r in GEN.values()] == [70, 50, 70]
    return [(m[3] / m[2] ** 1.5, r'\mathbf{0.795}'), (m[4] / 4, r'\mathbf{3.125}'), (0.01 + 0.009 + 0.01, r'\mathbf{0.029}'),
            (0.01 / 0.029, r'\mathbf{0.3448}'), (0.009 / 0.029, r'\mathbf{0.3103}'), (0.99 * 0.95, r'\mathbf{0.9405}'),
            (0.05 / 0.0595, r'\mathbf{0.8403}'), (18.5 * exp(-5), r'\mathbf{0.1247}'), (0.9332 - 0.0228, r'\mathbf{0.9104}'),
            (50 + 2.326 * 0.04, r'\mathbf{50.093}'), (1 - sse / sst, r'\mathbf{0.993}'), (se, r'\mathbf{0.796}'), (0.796 / sqrt(1000), '0.02517'),
            (t, r'\mathbf{20.3}'), (8.7 + 0.51 * 35, r'\mathbf{26.55}'),
            *[(a[k], v) for k, v in enumerate(('0.1216', '0.2702', '0.2852', '0.1901', '0.0898'))],
            *[(b[k], v) for k, v in enumerate(('0.0008', '0.0068', '0.0278', '0.0716', '0.1304'))],
            (sum(a), '0.9568'), (1 - sum(a), r'\mathbf{0.0432}'), (sum(b), r'\mathbf{0.2375}'),
            (252 * factorial(7) * 2 / factorial(10), r'\mathbf{0.7}'), (ev(GEN_P, best) - 48, r'\mathbf{16}')]


# ================================================================ the papers

SHAPE = {1: (150, 5, 7, 100), 2: (150, 4, 6, 80), 3: (120, 4, 6, 80), 4: (135, 4, 6, 80), 5: (150, 5, 7, 100), 6: (150, 5, 7, 100)}


def check_paper(n):
    with open(PAPER % n) as f:
        text = f.read()
    minutes, choose, count, total = SHAPE[n]
    for bit in (f'minutes: {minutes}\n', f'choose: {choose}\n', f'out of {total} marks'):
        assert bit in text, (n, bit)
    qs = re.split(r'^## (?:Question \d|About.*)\n', text, flags=re.M)[1:-1]
    assert len(qs) == count
    for i, q in enumerate(qs, 1):
        marks = [int(m) for m in re.findall(r'<!-- q: [^\n]*marks="(\d+)"', q)]
        assert sum(marks) == 20, (n, i, marks)
    ids = re.findall(r'<!-- q: \w+ id="([0-9a-f]{8})"', text)
    parts = re.findall(r'marks="(\d+)" -->\n(.*?)<details><summary>Solution</summary>(.*?)</details>', text, re.S)
    assert len(ids) == len(set(ids)) == len(parts)
    for m, body, sol in parts:
        assert re.findall(r'\((\d+) marks?\)', body) == [m], (n, body[:80])
        given = [int(x) for x in re.findall(r'\((\d+) marks?[^)]*\)', sol)]
        assert sum(given) == int(m), (n, body[:80], m, given)
        assert '**Revise:**' in sol
        for block in re.findall(r'\\begin\{aligned\}\n(.*?)\n\\end', sol, re.S):
            lines = re.split(r' \\\\\n', block)
            assert '&&' not in lines[-1] and all('&&' in ln for ln in lines[:-1]), (n, lines)
    pics = re.findall(r'\]\(\.\./\.\./([^)]+\.svg)\)', text)
    for img in pics:
        assert os.path.exists(img), img
    for link in re.findall(r'\[\[([^|\]#]+)', text):
        assert os.path.exists(link + '.md'), link
    answers = globals()[f'nums_{n}']()
    for value, shown in answers:
        num = re.search(r'-?\d+(\.\d+)?', shown).group(0)
        places = len(num.split('.')[1]) if '.' in num else 0
        assert abs(value - float(num)) <= 0.5 * 10 ** -places + 1e-9, (n, value, shown)
        assert shown in text, (n, 'not printed', shown)
    return len(answers), len(pics)


if __name__ == '__main__':
    for k in range(1, 7):
        globals()[f'draw_m{k}']()
    done = [check_paper(k) for k in range(1, 7)]
    print(f'GEG 413 mocks: {sum(a for a, _ in done)} answers and {sum(b for _, b in done)} pictures check out')
