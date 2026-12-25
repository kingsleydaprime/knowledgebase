"""Draw the pictures for the five SSG 439 mock exams, and check every number and mark in them.

    python3 scripts/diagrams/ssg439_mocks.py      # run from the vault root

The papers are old-unilag-systems-engineering/400l/ssg-439-mock-exam-1.md to -5.md: 1 = 2025/26, 2 = 2024/25,
3 = 2023/24, 4 and 5 are ours. The answers are computed here and each one must be printed in its paper.
Output: production-planning-and-inventory-control/images/ssg439-m<paper>-*.svg.
"""
import itertools
import os
import re
import sys
from math import ceil, sqrt

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ppc_ssg439 import OUT, close, drp, least_squares  # noqa: E402
from svgkit import INK, Svg  # noqa: E402
from systems_simulation import Plot  # noqa: E402

PAPER = 'old-unilag-systems-engineering/400l/ssg-439-mock-exam-%d.md'
BLUE, GREEN, ORANGE, RED, PURPLE, GREY = '#2563eb', '#059669', '#d97706', '#dc2626', '#7c3aed', '#4b5563'

APPLE = ([104, 101, 106, 99, 95, 109, 120, 98, 90, 103], [2.1, 1.9, 2.3, 1.5, 1.2, 2.7, 3.6, 1.4, 0.9, 2.0])
NURSING = [90, 80, 65, 70, 100, 85, 60, 75, 90, 85, 60, 75]
PASTE = [90, 110, 120, 90, 150, 140, 120, 100, 110, 120]                    # February to November
BITTERS = [37, 40, 41, 37, 45, 50, 43, 47, 56, 52, 55, 54]
PAINT = [30, 35, 20, 15, 10, 10, 15, 20, 30, 35, 30, 10, 12, 20, 30]
DIST = ([87, 122, 119, 130, 93, 124, 115], [13.1, 17.4, 15.3, 22.8, 11.6, 19.2, 14.7])
CEMENT = ([80, 90, 100, 110, 120], [12, 15, 17, 22, 24])
BAGS = [800, 1000, 1200, 1500, 1200]
ITEMS = {'P': (2000, 1.5), 'Q': (500, 80), 'R': (340, 5), 'S': (1000, 10), 'T': (5000, 0.5), 'U': (100, 300), 'V': (600, 8), 'W': (400, 20)}
SHIRTS = {'P': (4, 6), 'Q': (7, 3), 'R': (2, 5), 'S': (8, 7), 'T': (6, 9)}
MILK = [40, 46, 43, 50, 48]
SOLAR = [10, 12, 15, 18, 19, 22, 23]
TASKS = {'A': (4, ''), 'B': (5, 'A'), 'C': (3, 'A'), 'D': (6, 'B'), 'E': (2, 'C'), 'F': (4, 'DE'), 'G': (5, 'F')}
STATIONS = [['A', 'B'], ['D', 'C'], ['E', 'F'], ['G']]
LOAD = [250, 320, 270, 300]
MALT = [90, 100, 110, 100, 120, 110]
PRINT = {'V': (5, 7), 'W': (3, 12), 'X': (8, 14), 'Y': (2, 5)}


# ================================================================ sums used by the pictures and the checks

def fit(x, y):
    """Slope pieces by hand, as the papers show them, and cross-checked against the lesson script's function."""
    n, sx, sy = len(x), sum(x), sum(y)
    sxy, sxx, syy = sum(a * b for a, b in zip(x, y)), sum(a * a for a in x), sum(b * b for b in y)
    top, bx, by = n * sxy - sx * sy, n * sxx - sx ** 2, n * syy - sy ** 2
    b = top / bx
    a, r = sy / n - b * sx / n, top / sqrt(bx * by)
    la, lb, lr, _ = least_squares(x, y)
    for got, want in ((a, la), (b, lb), (r, lr)):
        close(got, want, 1e-9)
    return dict(a=a, b=b, r=r, sx=sx, sy=sy, sxy=sxy, sxx=sxx, syy=syy, top=top, bx=bx, by=by)


def makespan(seq):
    t1 = t2 = 0
    rows = []
    for j in seq:
        s1, t1 = t1, t1 + SHIRTS[j][0]
        s2 = max(t1, t2)
        t2 = s2 + SHIRTS[j][1]
        rows.append((j, s1, t1, s2, t2))
    return t2, rows


def one_machine(order):
    day, rows = 0, []
    for j in order:
        start, day = day, day + PRINT[j][0]
        rows.append((j, start, day, PRINT[j][1], max(0, day - PRINT[j][1])))
    return rows


def balance(c):
    done, out = [], []
    while len(done) < len(TASKS):
        st, left = [], c
        while ready := [t for t in TASKS if t not in done and set(TASKS[t][1]) <= set(done) and TASKS[t][0] <= left]:
            t = max(ready, key=lambda k: TASKS[k][0])
            assert sum(TASKS[k][0] == TASKS[t][0] for k in ready) == 1          # no ties, so there is one answer
            st.append(t)
            done.append(t)
            left -= TASKS[t][0]
        out.append(st)
    return out


def yearly(q, d, s, h, c=0):
    return q / 2 * h + d / q * s + d * c


def smooth(data, f, alpha):
    out = [f]
    for x in data:
        out.append(out[-1] + alpha * (x - out[-1]))
    return out


# ================================================================ pictures

def save(s, name):
    s.save(f'ssg439-{name}.svg', OUT)


def box(s, x, y, w, h, label, col, size=13):
    s.rect(x, y, w, h, col, opacity=0.15, stroke=col, width=1.5)
    s.text(x + w / 2, y + h / 2 + 5, label, size=size, weight='bold')


def arrow(s, x1, y1, x2, y2, col=INK, width=2, dash=None):
    d = sqrt((x2 - x1) ** 2 + (y2 - y1) ** 2)
    ux, uy = (x2 - x1) / d, (y2 - y1) / d
    s.line(x1, y1, x2 - 7 * ux, y2 - 7 * uy, color=col, width=width, dash=dash)
    p = [(x2, y2), (x2 - 10 * ux - 5 * uy, y2 - 10 * uy + 5 * ux), (x2 - 10 * ux + 5 * uy, y2 - 10 * uy - 5 * ux)]
    s.path('M ' + ' L '.join(f'{a:.1f} {b:.1f}' for a, b in p) + ' Z', col, width=1, fill=col)


def bars(p, vals, col, x0=1, width=0.6, opacity=0.35, labels=True, inside=False):
    for i, v in enumerate(vals):
        (a, t), (b, base) = p.P(x0 + i - width / 2, v), p.P(x0 + i + width / 2, p.y0)
        p.s.rect(a, t, b - a, base - t, col, opacity=opacity, stroke=col)
        if labels:
            p.s.text((a + b) / 2, base - 10 if inside else t - 6, f'{v:g}', size=12, weight='bold')


def scatter(name, title, x, y, xr, yr, xt, yt, xlab, ylab, at, eqn, start=None):
    f = fit(x, y)
    s = Svg(640, 350, title)
    p = Plot(s, 80, 30, 520, 250, *xr, *yr)
    p.axes(xt, yt, xlab, ylab)
    lo, hi = (start or min(x)), max(max(x), at)
    line = lambda v: f['a'] + f['b'] * v  # noqa: E731
    p.curve([(lo, line(lo)), (max(x), line(max(x)))], ORANGE)
    if hi > max(x):
        p.curve([(max(x), line(max(x))), (hi, line(hi))], ORANGE, dash='6 5')
    for a, b in zip(x, y):
        p.dot(a, b, BLUE)
    px, py = p.P(at, line(at))
    s.line(px, py, px, p.top + p.h, color=RED, width=1.3, dash='4 3')
    p.dot(at, line(at), RED, 6)
    s.text(px - 10, py - 10, f'{line(at):.4g}', size=14, color=RED, weight='bold', anchor='end')
    s.text(100, 54, eqn, size=14, color=ORANGE, weight='bold', anchor='start')
    save(s, name)


def draw_m1():
    s = Svg(660, 330, 'Flow shop: both jobs go wash, fill, cap. Job shop: job 1 goes cut, drill, paint and job 2 goes drill, paint, cut')
    s.text(20, 28, 'Flow shop: one route for every job', size=15, weight='bold', anchor='start')
    for x, t in ((130, 'Wash'), (310, 'Fill'), (490, 'Cap')):
        box(s, x, 55, 100, 64, t, GREY)
    for y, col, lab in ((75, BLUE, 'Job 1'), (100, ORANGE, 'Job 2')):
        s.text(42, y + 4, lab, size=13, color=col, weight='bold')
        for a, b in ((68, 130), (230, 310), (410, 490), (590, 642)):
            arrow(s, a, y, b, y, col)
    s.text(20, 170, 'Job shop: each job has its own route', size=15, weight='bold', anchor='start')
    for x, t in ((130, 'Cut'), (310, 'Drill'), (490, 'Paint')):
        box(s, x, 205, 100, 64, t, GREY)
    s.text(42, 229, 'Job 1', size=13, color=BLUE, weight='bold')
    for a, b in ((68, 130), (230, 310), (410, 490), (590, 642)):
        arrow(s, a, 225, b, 225, BLUE)
    s.text(335, 314, 'Job 2 starts at Drill', size=13, color=ORANGE, weight='bold', anchor='end')
    arrow(s, 350, 312, 350, 269, ORANGE)
    arrow(s, 410, 252, 490, 252, ORANGE)
    s.path('M 540 269 L 540 292 L 180 292 L 180 278', ORANGE, width=2)
    arrow(s, 180, 285, 180, 269, ORANGE)
    arrow(s, 130, 252, 68, 252, ORANGE)
    save(s, 'm1-flow-job')


def draw_m2():
    q = sqrt(2 * 5000 * 40 / 5)
    s = Svg(640, 350, 'Yearly cost against order size: holding and ordering cost meet at 283 units, where the total is lowest at 1,414 naira')
    p = Plot(s, 80, 30, 520, 250, 0, 700, 0, 3500)
    p.axes(range(0, 701, 100), range(0, 3501, 500), 'units in each order', 'cost a year (₦)')
    xs = [60 + 8 * i for i in range(81)]
    p.curve([(x, x / 2 * 5) for x in xs], BLUE)
    p.curve([(x, 5000 / x * 40) for x in xs], GREEN)
    p.curve([(x, yearly(x, 5000, 40, 5)) for x in xs if yearly(x, 5000, 40, 5) < 3500], ORANGE, width=3)
    px, py = p.P(q, 2 * q / 2 * 5)
    s.line(px, py, px, p.top + p.h, color=RED, width=1.3, dash='4 3')
    p.dot(q, q * 5, RED, 6)
    s.text(px, py - 14, '283 units: ₦1,414', size=14, color=RED, weight='bold')
    s.text(*p.P(600, 2040), 'total', size=14, color=ORANGE, weight='bold')
    s.text(*p.P(600, 1180), 'holding', size=14, color=BLUE, weight='bold')
    s.text(*p.P(600, 460), 'ordering', size=14, color=GREEN, weight='bold')
    save(s, 'm2-eoq')

    s = Svg(640, 330, 'One central store sends stock by air to four cities, and daily sales figures come back to it')
    box(s, 30, 125, 150, 80, 'Central store', GREEN)
    s.text(105, 188, 'all the spare stock', size=12, color=GREY)
    for i, t in enumerate(('Lagos', 'Abuja', 'Kano', 'Port Harcourt')):
        y = 20 + 75 * i
        box(s, 470, y, 140, 46, t, BLUE)
        arrow(s, 180, 145 + 12 * i, 470, y + 16, GREEN, 2.5)
        arrow(s, 470, y + 32, 180, 153 + 12 * i, ORANGE, 1.4, dash='5 4')
    s.text(30, 300, 'Green: goods by air', size=14, color=GREEN, weight='bold', anchor='start')
    s.text(30, 320, 'Orange: daily sales figures', size=14, color='#b45309', weight='bold', anchor='start')
    save(s, 'm2-hub')

    s = Svg(660, 350, 'Toothpaste orders from February to November as bars, with the 3-month moving average as a smoother line')
    p = Plot(s, 70, 30, 560, 250, 0.4, 10.6, 0, 180)
    p.axes([], range(0, 181, 30), '', 'orders')
    bars(p, PASTE, BLUE, opacity=0.25, inside=True)
    for i, m in enumerate('Feb Mar Apr May Jun Jul Aug Sep Oct Nov'.split(), 1):
        s.text(p.P(i, 0)[0], 298, m, size=12)
    ma = [(i + 1, sum(PASTE[i - 2:i + 1]) / 3) for i in range(2, 10)]
    p.curve(ma, ORANGE, width=3)
    for a, b in ma:
        p.dot(a, b, ORANGE, 5)
    s.text(350, 330, 'Bars: orders. Line: average of that month and the two before it.', size=13, color=GREY)
    save(s, 'm2-moving')

    scatter('m2-bitters', 'Bitters demand for 12 periods with the trend line, which reaches 57.6 at period 13', list(range(1, 13)), BITTERS,
            (0, 14), (30, 65), range(0, 15), range(30, 66, 5), 'period', 'demand', 13, 'Y = 35.21 + 1.724x')


def draw_m3():
    f15 = sum(PAINT[:14]) / 14
    f16 = f15 + 0.2 * (PAINT[14] - f15)
    s = Svg(660, 350, 'Paint demand for 15 weeks, the 14-week average of 20.86 and the week-16 forecast of 22.69')
    p = Plot(s, 70, 30, 560, 250, 0.4, 16.6, 0, 40)
    p.axes(range(1, 17), range(0, 41, 10), 'week', 'demand')
    bars(p, PAINT, BLUE, opacity=0.25, labels=False)
    p.curve([(0.7, f15), (14.4, f15)], ORANGE, dash='7 5')
    s.text(p.P(5.8, 0)[0], p.P(0, f15)[1] - 8, 'average of weeks 1–14: 20.86', size=13, color='#b45309', weight='bold')
    p.dot(15, f15, ORANGE, 6)
    p.dot(16, f16, RED, 7)
    s.text(p.P(16, 0)[0], p.P(0, f16)[1] - 12, '22.69', size=14, color=RED, weight='bold')
    save(s, 'm3-paint')
    scatter('m3-distributor', 'Sales against the economic index for seven years, with the line that gives 19.12 at an index of 127', *DIST,
            (80, 135), (8, 26), range(80, 136, 10), range(8, 27, 4), 'economic index', 'sales (1000 units)', 127, 'Y = −6.20 + 0.1993x')


def draw_m4():
    scatter('m4-cement', 'Cement sales against the permit index, with the line that gives 22.65 at an index of 115', *CEMENT,
            (75, 125), (8, 28), range(80, 121, 10), range(8, 29, 4), 'permit index', 'sales (1000 bags)', 115, 'Y = −13 + 0.31x')

    s = Svg(640, 350, 'Demand bars of 800, 1000, 1200, 1500 and 1200 bags against level production of 1100 a month')
    p = Plot(s, 80, 30, 520, 250, 0.4, 5.6, 0, 1800)
    p.axes(range(1, 6), range(0, 1801, 300), 'month', 'bags')
    bars(p, BAGS, BLUE, inside=True)
    p.curve([(0.4, 1100), (5.6, 1100)], ORANGE, width=3)
    s.text(p.P(0.45, 0)[0], p.P(0, 1100)[1] - 8, 'make 1,100 every month', size=13, color='#b45309', weight='bold', anchor='start')
    s.text(p.P(1.5, 0)[0], 340, 'stock builds up', size=13, color=GREEN, weight='bold')
    s.text(p.P(4, 0)[0], 340, 'stock is used up', size=13, color=RED, weight='bold')
    save(s, 'm4-aggregate')

    s = Svg(660, 360, 'Bearing stock falls with use, 500 arrive at the minimum of 260, and an order goes out at 540')
    p = Plot(s, 70, 30, 450, 270, 0, 32, 0, 1000)
    p.axes([], range(0, 1001, 200), 'time (days)', 'bearings in stock')
    for v, lab, col in ((940, 'maximum 940', PURPLE), (540, 're-order 540', ORANGE), (260, 'minimum 260', GREEN), (80, 'danger 80', RED)):
        p.curve([(0, v), (32, v)], col, width=1.6, dash='6 4')
        s.text(528, p.P(0, v)[1] + 5, lab, size=13, color=col, weight='bold', anchor='start')
    pts, day, stock = [(0, 760)], 0, 760
    while day < 32:                                                  # normal use: 40 a day, and 500 arrive at the minimum
        run = min((stock - 260) / 40, 32 - day)
        day, stock = day + run, stock - 40 * run
        pts.append((day, stock))
        if day < 32:
            stock += 500
            pts.append((day, stock))
    p.curve(pts, BLUE)
    p.dot(5.5, 540, ORANGE, 6)
    s.text(p.P(5.9, 0)[0], p.P(0, 570)[1], 'order', size=12, anchor='start')
    s.text(p.P(12.9, 0)[0], p.P(0, 790)[1], '500 arrive', size=12, anchor='start')
    save(s, 'm4-levels')

    vals = sorted(((d * c, k) for k, (d, c) in ITEMS.items()), reverse=True)
    s = Svg(640, 350, 'Running share of value for eight items: A items reach 70 percent, B items 88 percent and C items 100 percent')
    p = Plot(s, 80, 30, 520, 250, 0, 8, 0, 100)
    p.axes([], range(0, 101, 20), 'items, highest value first', '% of yearly value')
    run, pts = 0, [(0, 0)]
    for i, (v, k) in enumerate(vals):
        col = GREEN if i < 2 else ORANGE if i < 4 else GREY
        (x0, top), (x1, base) = p.P(i + 0.1, v / 1000), p.P(i + 0.9, 0)
        s.rect(x0, top, x1 - x0, base - top, col, opacity=0.5)
        s.text((x0 + x1) / 2, base + 17, k, size=13, weight='bold')
        run += v / 1000
        pts.append((i + 1, run))
    p.curve(pts, BLUE)
    for x, y, t, col in ((1.9, 74, 'A: 70 %', GREEN), (3.6, 91, 'A and B: 88 %', '#b45309')):
        s.text(*p.P(x, y), t, size=14, color=col, weight='bold', anchor='end' if x < 2 else 'middle')
    save(s, 'm4-abc')

    _, rows = makespan('RPTSQ')
    s = Svg(660, 240, 'Gantt chart for R, P, T, S, Q: cutting runs from 0 to 27 and sewing from 2 to 32')
    p = Plot(s, 90, 30, 540, 140, 0, 34, 0, 2)
    for x in range(0, 35, 2):
        px = p.P(x, 0)[0]
        s.line(px, 30, px, 170, color='#e5e7eb', width=0.8)
        s.text(px, 187, x, size=11, color=GREY)
    s.text(360, 208, 'hours', size=12)
    cols = dict(zip('PQRST', (BLUE, RED, GREEN, PURPLE, ORANGE)))
    for lane, lab, a, b in ((1.5, 'Cutting', 1, 2), (0.5, 'Sewing', 3, 4)):
        s.text(82, p.P(0, lane)[1] + 5, lab, size=13, anchor='end', weight='bold')
        for r in rows:
            (x0, y0), (x1, y1) = p.P(r[a], lane + 0.35), p.P(r[b], lane - 0.35)
            s.rect(x0, y0, x1 - x0, y1 - y0, cols[r[0]], stroke='#ffffff', width=1.5, opacity=0.85)
            s.text((x0 + x1) / 2, (y0 + y1) / 2 + 5, r[0], size=14, color='#ffffff', weight='bold')
    s.text(360, 230, 'Everything is finished at hour 32.', size=13, weight='bold')
    save(s, 'm4-gantt')

    s = Svg(560, 290, 'Bill of materials: a fan has 1 motor and 3 blades, and each motor has 2 coils')
    for a, b in (((300, 66), (190, 115)), ((300, 66), (410, 115)), ((190, 161), (190, 210))):
        s.line(*a, *b, width=2)
    box(s, 230, 20, 140, 46, 'Fan', GREEN, 15)
    box(s, 120, 115, 140, 46, 'Motor × 1', BLUE, 15)
    box(s, 340, 115, 140, 46, 'Blade × 3', BLUE, 15)
    box(s, 120, 210, 140, 46, 'Coil × 2', ORANGE, 15)
    for i in range(3):
        s.text(20, 48 + 95 * i, f'Level {i}', size=13, color=GREY, anchor='start')
    save(s, 'm4-bom')


def draw_m5():
    f = smooth(MILK, 40, 0.4)
    s = Svg(640, 340, 'Milk sales for five weeks as dots and the smoothed forecast as a line reaching 46.55 in week 6')
    p = Plot(s, 80, 30, 520, 240, 0.5, 6.5, 36, 54)
    p.axes(range(1, 7), range(36, 55, 4), 'week', 'cartons')
    p.curve(list(enumerate(f[:6], 1)), ORANGE, width=3)
    for i, v in enumerate(MILK, 1):
        p.dot(i, v, BLUE, 6)
    p.dot(6, f[5], RED, 7)
    s.text(p.P(6, 0)[0], p.P(0, f[5])[1] - 14, '46.55', size=14, color=RED, weight='bold')
    s.text(100, 52, '● sold', size=14, color=BLUE, weight='bold', anchor='start')
    s.text(100, 72, '— forecast', size=14, color='#b45309', weight='bold', anchor='start')
    save(s, 'm5-smoothing')

    scatter('m5-trend', 'Solar panel sales for years 1 to 7 with the trend line, dashed on to 30.5 at year 10', list(range(1, 8)), SOLAR,
            (0, 11), (0, 35), range(0, 12), range(0, 36, 5), 'year', 'sales (100 panels)', 10, 'Y = 8 + 2.25x')

    s = Svg(660, 290, 'A leads to B and C, B to D, C to E, D and E to F, and F to G, coloured by station')
    at = {'A': (60, 135), 'B': (180, 70), 'C': (180, 200), 'D': (310, 70), 'E': (310, 200), 'F': (440, 135), 'G': (570, 135)}
    col = {t: c for st, c in zip(STATIONS, (BLUE, GREEN, ORANGE, PURPLE)) for t in st}
    for t, (_, before) in TASKS.items():
        for b in before:
            (x1, y1), (x2, y2) = at[b], at[t]
            d = sqrt((x2 - x1) ** 2 + (y2 - y1) ** 2)
            arrow(s, x1 + 30 * (x2 - x1) / d, y1 + 30 * (y2 - y1) / d, x2 - 30 * (x2 - x1) / d, y2 - 30 * (y2 - y1) / d)
    for t, (x, y) in at.items():
        s.circle(x, y, 29, col[t])
        s.text(x, y - 1, t, size=17, color='#ffffff', weight='bold')
        s.text(x, y + 16, f'{TASKS[t][0]} min', size=12, color='#ffffff')
    for i, c in enumerate((BLUE, GREEN, ORANGE, PURPLE)):
        s.rect(90 + 130 * i, 255, 16, 16, c)
        s.text(112 + 130 * i, 268, f'station {i + 1}', size=13, anchor='start')
    save(s, 'm5-precedence')

    s = Svg(640, 360, 'Machine hours planned for four weeks against 288 available; weeks 2 and 4 are over by 32 and 12')
    p = Plot(s, 80, 30, 520, 270, 0.4, 4.6, 200, 340)
    p.axes(range(1, 5), range(200, 341, 20), 'week (the scale starts at 200 hours)', 'machine hours')
    for i, v in enumerate(LOAD, 1):
        for lo, hi, c in ((200, min(v, 288), BLUE), (288, v, RED)):
            if hi > lo:
                (x0, y0), (x1, y1) = p.P(i - 0.28, hi), p.P(i + 0.28, lo)
                s.rect(x0, y0, x1 - x0, y1 - y0, c, opacity=0.4)
        s.text(p.P(i, 0)[0], p.P(0, 210)[1], v, size=14, weight='bold')
    p.curve([(0.4, 288), (4.6, 288)], ORANGE, width=3)
    s.text(p.P(3, 0)[0], p.P(0, 288)[1] - 8, '288 available', size=13, color='#b45309', weight='bold')
    for i, h in ((2, 32), (4, 12)):
        (x0, y0), (x1, y1) = p.P(i - 0.3, 288 + h / 2), p.P(i - 1, LOAD[i - 2] + 2)
        arrow(s, x0, y0, x1 + 20, y1, RED)
        s.text(p.P(i, 0)[0], p.P(0, 288 + h)[1] - 6, f'{h} over', size=13, color=RED, weight='bold')
    save(s, 'm5-load')

    s = Svg(640, 350, 'Yearly cost: 1,236,000 at 360 bulbs, 1,187,400 at 400 and 1,173,700 at 800, which is the lowest')
    p = Plot(s, 90, 30, 510, 250, 100, 1100, 1150, 1300)
    p.axes(range(100, 1101, 100), range(1150, 1301, 25), 'bulbs in each order', 'cost a year (₦ thousand)')
    for lo, hi, c, col_ in ((150, 399, 500, BLUE), (400, 799, 480, PURPLE), (800, 1100, 470, GREEN)):
        p.curve([(q, yearly(q, 2400, 2700, 0.2 * c, c) / 1000) for q in range(lo, hi + 1, 7)], col_, width=3)
        s.text(*p.P((max(lo, 200) + hi) / 2, {500: 1253, 480: 1204, 470: 1184}[c]), f'₦{c} each', size=13, color=col_, weight='bold')
    for q, c, dy in ((360, 500, 20), (400, 480, 20), (800, 470, 22)):
        v = yearly(q, 2400, 2700, 0.2 * c, c)
        p.dot(q, v / 1000, RED, 6)
        s.text(p.P(q, 0)[0], p.P(0, v / 1000)[1] + dy, f'{q}: ₦{v:,.0f}', size=13, color=RED, weight='bold', anchor='end' if q == 360 else 'middle')
    save(s, 'm5-discount')

    _, _, ends = drp(MALT, 220, 30, 250, 1)
    s = Svg(640, 350, 'Closing stock of 130, 30, 170, 70, 200 and 90 crates over six weeks, never below the safety stock of 30')
    p = Plot(s, 80, 30, 520, 250, 0.4, 6.6, 0, 240)
    p.axes(range(1, 7), range(0, 241, 40), 'week', 'crates at the end of the week')
    bars(p, ends, BLUE)
    p.curve([(0.4, 30), (6.6, 30)], RED, width=2.2, dash='7 4')
    s.text(p.P(5.5, 0)[0], p.P(0, 30)[1] + 16, 'safety 30', size=12, color=RED, weight='bold')
    for w in (3, 5):
        s.text(p.P(w, 0)[0], p.P(0, ends[w - 1])[1] - 23, '250 arrive', size=13, color=GREEN, weight='bold')
    save(s, 'm5-drp')

    s = Svg(660, 270, 'The four jobs under SPT and EDD: V and X are late under SPT, and only X is late under EDD')
    p = Plot(s, 80, 30, 550, 170, 0, 20, 0, 2)
    for x in range(0, 21, 2):
        px = p.P(x, 0)[0]
        s.line(px, 30, px, 200, color='#e5e7eb', width=0.8)
        s.text(px, 217, x, size=11, color=GREY)
    for lane, lab, order in ((1.5, 'SPT', 'YWVX'), (0.5, 'EDD', 'YVWX')):
        s.text(70, p.P(0, lane)[1] + 5, lab, size=14, anchor='end', weight='bold')
        for j, a, b, due, late in one_machine(order):
            (x0, y0), (x1, y1) = p.P(a, lane + 0.36), p.P(b, lane - 0.36)
            s.rect(x0, y0, x1 - x0, y1 - y0, RED if late else GREEN, stroke='#ffffff', width=2, opacity=0.8)
            s.text((x0 + x1) / 2, (y0 + y1) / 2 - 3, j, size=15, color='#ffffff', weight='bold')
            s.text((x0 + x1) / 2, (y0 + y1) / 2 + 15, f'due {due}', size=12, color='#ffffff')
    s.text(355, 237, 'day', size=12)
    s.text(355, 260, 'Green jobs are on time. Red jobs finish after their due day.', size=13)
    save(s, 'm5-rules')


# ================================================================ the numbers: (computed value, how the paper prints it)

def row(*cells):
    return '| ' + ' | '.join(str(c) for c in cells) + ' |'


def reg_rows(x, y, fmt_xy, squares=True):
    out = []
    for a, b in zip(x, y):
        r = [f'{a}', f'{b}', fmt_xy.format(a * b), f'{a * a}']
        out.append(row(*r, *([f'{b * b:.2f}' if isinstance(b, float) else f'{b * b}'] if squares else [])))
    return out


def nums_1():
    f = fit(*APPLE)
    f13 = sum(NURSING) / 12
    assert sum(NURSING) == 935
    close(sum(APPLE[1]) / 10, 1.96)
    return [(f['sx'], '**1025**'), (f['sy'], '**19.6**'), (f['sxy'], '**2067.1**'), (f['sxx'], '**105673**'), (f['syy'], '**44.02**'),
            (f['top'], '581'), (f['bx'], '6105'), (f['by'], '56.04'), (sqrt(f['bx'] * f['by']), '584.9'), (f['r'], r'\mathbf{0.993}'),
            (f['b'], r'\mathbf{0.0952}'), (f['b'], '0.09517'), (0.09517 * 102.5, '9.755'), (f['a'], r'\mathbf{-7.79}'), (f['a'], '-7.795'),
            (0.09517 * 112, '10.659'), (f['a'] + f['b'] * 112, r'\mathbf{2.86}'), (f13, r'\mathbf{77.92}'), (80 - 77.92, '2.08'),
            (77.92 + 0.2 * 2.08, r'\mathbf{78.34}')], reg_rows(*APPLE, '{:.1f}')


def nums_2():
    f = fit(range(1, 13), BITTERS)
    q1, q2 = sqrt(2 * 10000 * 50 / 2), sqrt(2 * 5000 * 40 / 5)
    months = 'April May June July August September October November'.split()
    ma = [sum(PASTE[i:i + 3]) for i in range(8)]
    rows = [row(m, ' + '.join(map(str, PASTE[i:i + 3])), t, f'**{t / 3:.2f}**') for i, (m, t) in enumerate(zip(months, ma))]
    return [(q1, r'\mathbf{707.1}'), (10000 / q1, r'\mathbf{14.1}'), (q2, r'\mathbf{282.8}'), (q2 / 2 * 5, '707.1'), (yearly(q2, 5000, 40, 5), r'\mathbf{1414.2}'),
            (0.17 * 120, '20.4'), (0.17 * 120 + 0.33 * 100 + 0.5 * 110, r'\mathbf{108.4}'), (f['sx'], '**78**'), (f['sy'], '**557**'),
            (f['sxy'], '**3867**'), (f['sxx'], '**650**'), (f['top'], '2958'), (f['bx'], '1716'), (f['b'], r'\mathbf{1.724}'), (557 / 12, '46.42'),
            (f['a'], r'\mathbf{35.21}'), (f['a'] + 13 * f['b'], r'\mathbf{57.6}')], rows + reg_rows(range(1, 13), BITTERS, '{}', False)


def nums_3():
    f = fit(*DIST)
    f15 = sum(PAINT[:14]) / 14
    assert sum(PAINT[:14]) == 292 and sum(PAINT[11:14]) / 3 == 14
    return [(f15, r'\mathbf{20.86}'), (30 - f15, '9.14'), (f15 + 0.2 * (30 - f15), r'\mathbf{22.69}'), (14 + 0.2 * 16, '17.2'), (f['sx'], '**790**'),
            (f['sy'], '**114.1**'), (f['sxy'], '**13197.3**'), (f['sxx'], '**90764**'), (f['syy'], '**1947.59**'), (f['top'], '2242.1'), (f['bx'], '11248'),
            (f['by'], '614.32'), (f['b'], r'\mathbf{0.1993}'), (f['sy'] / 7, '16.3'), (f['sx'] / 7, '112.86'), (f['a'], r'\mathbf{-6.20}'),
            (f['r'], r'\mathbf{0.853}'), (0.19933 * 127, '25.315'), (f['a'] + 127 * f['b'], r'\mathbf{19.12}')], reg_rows(*DIST, '{:.1f}')


def nums_4():
    f = fit(*CEMENT)
    e = [a - b for a, b in zip((50, 54, 46, 60, 58), (48, 50, 50, 54, 56))]
    mad = sum(map(abs, e)) / 5
    assert e == [2, 4, -4, 6, 2] and sum(v * v for v in e) == 76
    rate, stock, ends = (sum(BAGS) - 300 + 100) / 5, 300, []
    for d in BAGS:
        stock += rate - d
        ends.append(stock)
    assert sum(BAGS) == 5700 and ends == [600, 700, 600, 200, 100]
    chase = [500, 1000, 1200, 1500, 1300]
    stock = 300
    for made, d in zip(chase, BAGS):
        stock += made - d
        assert stock in (0, 100)
    team = [18] + [m // 50 for m in chase]
    moves = [b - a for a, b in zip(team, team[1:])]
    hire, fire = sum(m for m in moves if m > 0), -sum(m for m in moves if m < 0)
    assert team[1:] == [10, 20, 24, 30, 26] and moves == [-8, 10, 4, 6, -4] and (hire, fire, stock) == (20, 12, 100)
    vals, run, rows = sorted(((d * c, k) for k, (d, c) in ITEMS.items()), reverse=True), 0, []
    for i, (v, k) in enumerate(vals, 1):
        run += v
        rows.append(row(i, k, f'{v:,.0f}', f'{v / 1000:.1f} %', f'{run / 1000:.1f} %', '**A**' if run <= 70000 else '**B**' if run <= 90000 else '**C**'))
    assert run == 100000
    times = {''.join(o): makespan(o)[0] for o in itertools.permutations(SHIRTS)}
    span, plan = makespan('RPTSQ')
    assert span == min(times.values()) == 32 and times['PQRST'] == 37
    rows += [row(j, f'{a}–{b}', f'{c}–{d}') for j, a, b, c, d in plan]
    motor = 100 - 30
    return [(f['sx'], '**500**'), (f['sy'], '**90**'), (f['sxy'], '**9310**'), (f['sxx'], '**51000**'), (f['syy'], '**1718**'), (f['top'], '1550'),
            (f['bx'], '5000'), (f['by'], '490'), (f['r'], r'\mathbf{0.990}'), (f['b'], r'\mathbf{0.31}'), (f['a'], r'\mathbf{-13}'),
            (f['a'] + 115 * f['b'], r'\mathbf{22.65}'), (mad, r'\mathbf{3.6}'), (76 / 5, r'\mathbf{15.2}'), (sum(e) / mad, r'\mathbf{2.78}'),
            (rate, r'\mathbf{1100}'), (rate / 50, r'\mathbf{22}'), (4 * 20000 + sum(ends) * 50, r'\mathbf{190{,}000}'),
            (hire * 20000 + fire * 30000 + 100 * 50, r'\mathbf{765{,}000}'), (60 * 9, r'\mathbf{540}'), (540 + 500 - 20 * 5, r'\mathbf{940}'),
            (540 - 40 * 7, r'\mathbf{260}'), (40 * 2, r'\mathbf{80}'), (12 / 15, r'\mathbf{0.8}'), (motor, r'\mathbf{70}'), (300 - 50, r'\mathbf{250}'),
            (2 * motor - 40, r'\mathbf{100}')], rows + reg_rows(*CEMENT, '{}')


def nums_5():
    sm = smooth(MILK, 40, 0.4)
    f = fit(range(1, 8), SOLAR)
    assert balance(9) == STATIONS and sum(t for t, _ in TASKS.values()) == 29 and ceil(29 / 9) == 4
    hours = 4 * 2 * 8 * 5 * 0.9
    assert sum(LOAD) == 1140 and [v - 288 for v in LOAD] == [-38, 32, -18, 12] and 250 + 32 == 270 + 12 == 282
    eoq = {c: sqrt(2 * 2400 * 2700 / (0.2 * c)) for c in (500, 480, 470)}
    assert eoq[470] < 800 and eoq[480] < 400 and 1 <= eoq[500] <= 399
    cost = {q: yearly(q, 2400, 2700, 0.2 * c, c) for q, c in ((360, 500), (400, 480), (800, 470))}
    price = lambda q: 500 if q < 400 else 480 if q < 800 else 470  # noqa: E731
    assert min(range(1, 2401), key=lambda q: yearly(q, 2400, 2700, 0.2 * price(q), price(q))) == 800
    receipts, releases, ends = drp(MALT, 220, 30, 250, 1)
    assert receipts == [0, 0, 250, 0, 250, 0] and releases == [0, 250, 0, 250, 0, 0]
    rows = [row('Closing stock', *ends)]
    for order, flow, late, many in (('YWVX', 35, 7, 2), ('YVWX', 37, 4, 1)):
        jobs = one_machine(order)
        assert (sum(j[2] for j in jobs), sum(j[4] for j in jobs), sum(j[4] > 0 for j in jobs)) == (flow, late, many)
        rows += [row(j, b - a, b, due, late_) for j, a, b, due, late_ in jobs]
    return [(sm[2], r'\mathbf{42.4}'), (sm[3], '42.64'), (50 - sm[3], '7.36'), (0.4 * (50 - sm[3]), '2.944'), (sm[4], '45.584'), (48 - sm[4], '2.416'),
            (0.4 * (48 - sm[4]), '0.966'), (sm[5], '**46.55**'), (410 / 3, r'\mathbf{136.67}'), (0.2 * 120 + 0.3 * 150 + 0.5 * 140, r'\mathbf{139}'),
            (f['sy'], '**119**'), (f['sxy'], '**539**'), (f['sxx'], '**140**'), (f['top'], '441'), (f['bx'], '196'), (f['b'], r'\mathbf{2.25}'),
            (f['a'], r'\mathbf{8}'), (f['a'] + 10 * f['b'], r'\mathbf{30.5}'), (450 / 50, r'\mathbf{9}'), (29 / 9, '3.22'), (29 / 36, r'\mathbf{0.806}'),
            (100 - 2900 / 36, r'\mathbf{19.4}'), (136 / 200, r'\mathbf{0.68}'), (136 / 160, r'\mathbf{0.85}'), (hours, r'\mathbf{288}'), (4 * hours, '1152'),
            (eoq[470], r'\mathbf{371.3}'), (eoq[480], r'\mathbf{367.4}'), (eoq[500], r'\mathbf{360}'), (cost[360], r'\mathbf{1{,}236{,}000}'),
            (cost[400], r'\mathbf{1{,}187{,}400}'), (cost[800], r'\mathbf{1{,}173{,}700}'), (cost[360] - cost[800], '₦62,300'),
            (400 * 0.5 * 1.2 / 30, r'\mathbf{8}'), (35 / 4, '**8.75**'), (7 / 4, '**1.75**'), (37 / 4, '**9.25**')], rows + reg_rows(range(1, 8), SOLAR, '{}', False)


# ================================================================ the papers

# minutes, questions to answer, total, marks for each question
SHAPE = {1: (120, 4, 70, [25] + [15] * 5), 2: (120, 3, 60, [20] * 5), 3: (90, 3, 70, [30] + [20] * 4), 4: (120, 4, 70, [25] + [15] * 5),
         5: (120, 4, 70, [25] + [15] * 5)}


def check_paper(n):
    with open(PAPER % n) as f:
        text = f.read()
    minutes, choose, total, each = SHAPE[n]
    for bit in (f'minutes: {minutes}\n', f'choose: {choose}\n', f'out of {total} marks'):
        assert bit in text, (n, bit)
    qs = re.split(r'^## (?:Question \d|About.*)\n', text, flags=re.M)[1:-1]
    assert [sum(int(m) for m in re.findall(r'<!-- q: [^\n]*marks="(\d+)"', q)) for q in qs] == each, n
    bad = []
    ids = re.findall(r'<!-- q: \w+ id="([0-9a-f]{8})"', text)
    parts = re.findall(r'marks="(\d+)" -->\n(.*?)<details><summary>Solution</summary>(.*?)</details>', text, re.S)
    assert len(ids) == len(set(ids)) == len(parts)
    for m, body, sol in parts:
        if re.findall(r'\((\d+) marks?\)', body) != [m]:
            bad.append((n, 'question marks', body[:70]))
        given = [int(x) for x in re.findall(r'\((\d+) marks?[^)]*\)', sol)]
        if given and sum(given) != int(m) or not given and 'mark' not in sol:
            bad.append((n, 'solution marks', body[:70], m, given))
        elif not given:
            bad.append((n, 'marks not in brackets', body[:70], m))
        if '**Revise:**' not in sol:
            bad.append((n, 'no Revise line', body[:70]))
    pics = re.findall(r'\]\(\.\./\.\./([^)]+\.svg)\)', text)
    bad += [(n, 'no picture', i) for i in pics if not os.path.exists(i)]
    bad += [(n, 'no lesson', k) for k in re.findall(r'\[\[([^|\]#]+)', text) if not os.path.exists(k + '.md')]
    answers, rows = globals()[f'nums_{n}']()
    for value, shown in answers:
        num = re.search(r'-?\d+(\.\d+)?', shown.replace('{,}', '').replace(',', '')).group(0)
        places = len(num.split('.')[1]) if '.' in num else 0
        if abs(value - float(num)) > 0.5 * 10 ** -places + 1e-9:
            bad.append((n, 'wrong number', value, shown))
        if shown not in text:
            bad.append((n, 'not printed', shown))
    bad += [(n, 'row not printed', r) for r in rows if r not in text]
    return len(answers) + len(rows), len(pics), bad


if __name__ == '__main__':
    for k in range(1, 6):
        globals()[f'draw_m{k}']()
    done = [check_paper(k) for k in range(1, 6)]
    problems = [b for *_, bs in done for b in bs]
    for b in problems:
        print(b)
    print(f'SSG 439 mocks: {sum(a for a, *_ in done)} answers and table rows, {sum(b for _, b, _ in done)} pictures, {len(problems)} problems')
    sys.exit(bool(problems))
