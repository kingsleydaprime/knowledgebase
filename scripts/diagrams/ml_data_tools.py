"""Draw the pictures for machine-learning section 02 (Python and Data Tools) as small SVG files.

    python3 scripts/diagrams/ml_data_tools.py      # run from the vault root

Every number the eight lessons quote is worked out here first from Mama Put's real data,
machine-learning/data/mama_put_sales.csv, with plain Python (no NumPy or pandas needed),
and asserted: the first week, the totals and takings, the busy-day count, the rainy and dry
averages, the 104 weeks, the scaled days, the describe numbers, the bands, the month table,
the price merge, the best days, the histogram, the box plots and the correlations. If an
assert fails, the lesson is wrong: fix the lesson, then draw. Output: machine-learning/images/dt-*.svg.
"""
import csv
import math
import os
import statistics as st
import sys
from collections import Counter, defaultdict

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from svgkit import INK, PIX, TRUE, ACCENT, Svg  # noqa: E402

OUT = os.path.join('machine-learning', 'images')
DATA = os.path.join('machine-learning', 'data', 'mama_put_sales.csv')
ORANGE = '#f59e0b'
GREY = '#9ca3af'
SOFT = '#374151'
DAYS = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']
SHORT = [d[:3] for d in DAYS]


# ---------- the data, and every number the lessons quote ----------

def load():
    with open(DATA) as f:
        rows = list(csv.DictReader(f))
    for r in rows:
        for k in ('weekend', 'rained', 'payday_week', 'plates_sold'):
            r[k] = int(r[k])
        r['temp_c'] = float(r['temp_c'])
    return rows


ROWS = load()
P = [r['plates_sold'] for r in ROWS]
WEEK = P[:7]
WEEKS = [P[i * 7:(i + 1) * 7] for i in range(104)]
USUAL = [sum(c) / 104 for c in zip(*WEEKS)]


def quantile(v, q):
    """pandas' and NumPy's default (linear) quantile."""
    v = sorted(v)
    k = (len(v) - 1) * q
    f = int(k)
    c = min(f + 1, len(v) - 1)
    return v[f] + (v[c] - v[f]) * (k - f)


def corr(a, b):
    ma, mb = st.mean(a), st.mean(b)
    return (sum((x - ma) * (y - mb) for x, y in zip(a, b))
            / math.sqrt(sum((x - ma) ** 2 for x in a) * sum((y - mb) ** 2 for y in b)))


def mean_by(key, rows=ROWS):
    g = defaultdict(list)
    for r in rows:
        g[r[key]].append(r['plates_sold'])
    return {k: st.mean(v) for k, v in g.items()}


def level(p):
    return 'quiet' if p <= 59 else ('normal' if p <= 89 else 'busy')


CORR_COLS = ['weekend', 'rained', 'temp_c', 'payday_week', 'plates_sold']
CORR = {(a, b): corr([r[a] for r in ROWS], [r[b] for r in ROWS]) for a in CORR_COLS for b in CORR_COLS}


def check():
    # Python for Data
    assert WEEK == [61, 51, 63, 52, 53, 93, 86] and WEEK[5:7] == [93, 86]
    assert [p * 1500 for p in WEEK] == [91500, 76500, 94500, 78000, 79500, 139500, 129000]
    assert [p for p in WEEK if p >= 70] == [93, 86]
    assert sum(WEEK) == 459 and f'{459 / 7:.1f}' == '65.6' and (min(WEEK), max(WEEK)) == (51, 93)
    assert [p // 12 + (1 if p % 12 else 0) for p in WEEK] == [6, 5, 6, 5, 5, 8, 8]
    # NumPy 1
    assert (len(P), sum(P), round(st.mean(P), 1), min(P), max(P)) == (731, 54920, 75.1, 37, 131)
    assert sum(P) * 1500 == 82380000 and sum(p >= 100 for p in P) == 61
    # NumPy 2
    rainy = [r['plates_sold'] for r in ROWS if r['rained']]
    dry = [r['plates_sold'] for r in ROWS if not r['rained']]
    assert (len(rainy), round(st.mean(rainy), 1), round(st.mean(dry), 1)) == (177, 62.8, 79.1)
    assert ROWS[0]['weekday'] == 'Monday' and ROWS[727]['date'] == '2025-12-28'
    assert WEEKS[:3] == [[61, 51, 63, 52, 53, 93, 86], [63, 62, 54, 53, 65, 77, 83], [63, 63, 65, 74, 58, 90, 80]]
    assert [round(u, 1) for u in USUAL] == [66.6, 66.4, 69.0, 68.6, 68.0, 94.1, 92.5]
    totals = [sum(w) for w in WEEKS]
    assert totals[:3] == [459, 457, 493] and (totals.index(max(totals)), max(totals)) == (86, 712)
    assert ROWS[86 * 7]['date'] == '2025-08-25'
    assert [round(a - b, 1) for a, b in zip(WEEKS[0], USUAL)] == [-5.6, -15.4, -6.0, -16.6, -15.0, -1.1, -6.5]
    m, sd = st.mean(P), st.pstdev(P)
    assert (round(m, 2), round(sd, 2)) == (75.13, 17.44)
    assert [round((p - m) / sd, 2) for p in P[:3]] == [-0.81, -1.38, -0.7]
    assert [r['rained'] for r in ROWS[:7]] == [0, 0, 0, 1, 1, 0, 0]
    # pandas 1
    assert round(st.stdev(P), 1) == 17.5 and [quantile(P, q) for q in (.25, .5, .75)] == [63, 74, 88]
    assert P[5] == 93
    rw = [r['plates_sold'] for r in ROWS if r['rained'] and r['weekend']]
    assert (len(rw), round(st.mean(rw), 1)) == (49, 82.3)
    assert [(i, ROWS[i]['date'], ROWS[i]['weekday'], p) for i, p in enumerate(P) if p >= 125] == [
        (300, '2024-10-27', 'Sunday', 127), (608, '2025-08-31', 'Sunday', 128), (727, '2025-12-28', 'Sunday', 131)]
    # pandas 2
    assert Counter(level(p) for p in P) == {'normal': 435, 'busy': 161, 'quiet': 135}
    assert {k: round(v, 1) for k, v in mean_by('rained').items()} == {0: 79.1, 1: 62.8}
    wk = mean_by('weekend')
    assert (round(wk[0], 1), round(wk[1], 1)) == (67.9, 93.3) and Counter(r['weekend'] for r in ROWS) == {0: 523, 1: 208}
    wd = mean_by('weekday')
    assert [round(wd[d], 1) for d in DAYS] == [66.8, 66.8, 69.2, 68.6, 68.0, 94.1, 92.5]
    month = defaultdict(list)
    for r in ROWS:
        month[int(r['date'][5:7])].append(r)
    assert [round(st.mean(x['plates_sold'] for x in month[k]), 1) for k in range(1, 13)] == [
        74.3, 75.4, 77.5, 69.6, 70.5, 71.4, 72.7, 80.5, 75.2, 72.1, 81.2, 81.1]
    assert [sum(x['rained'] for x in month[k]) for k in range(1, 13)] == [6, 3, 2, 26, 26, 28, 26, 2, 24, 29, 1, 4]
    assert st.median([61, 63]) == 62
    # pandas 3
    year = defaultdict(int)
    for r in ROWS:
        year[r['date'][:4]] += r['plates_sold']
    assert (year['2024'], year['2025']) == (26143, 28777)
    assert (year['2024'] * 1500, year['2025'] * 1800) == (39214500, 51798600)
    assert year['2024'] * 1500 + year['2025'] * 1800 == 91013100 and 28777 * 300 == 8633100
    assert Counter(r['date'][:4] for r in ROWS) == {'2024': 366, '2025': 365}
    best = sorted(range(len(P)), key=lambda i: (-P[i], ROWS[i]['date']))[:5]
    assert [(i, P[i]) for i in best] == [(727, 131), (608, 128), (300, 127), (454, 124), (118, 121)]
    assert all(ROWS[i]['weekday'] == 'Sunday' and not ROWS[i]['rained'] and ROWS[i]['payday_week'] for i in best)
    xmas = next(r for r in ROWS if r['date'] == '2024-12-25')
    assert (xmas['weekday'], xmas['plates_sold'], xmas['rained']) == ('Wednesday', 83, 0)
    # Visualisation 1
    hist = Counter((p // 10) * 10 for p in P)
    assert [hist[b] for b in range(30, 140, 10)] == [5, 43, 87, 168, 152, 115, 100, 39, 12, 9, 1]
    assert hist[60] + hist[70] + hist[80] == 435
    # Visualisation 2
    c = {k: round(v, 2) for k, v in CORR.items()}
    assert [c[(k, 'plates_sold')] for k in CORR_COLS] == [0.66, -0.4, 0.25, 0.5, 1.0]
    assert c[('temp_c', 'rained')] == -0.72
    assert round(79.1 - 62.8) == 16 and round(2.8 / 19.1, 2) == 0.15 and round(62.8 / 79.1, 2) == 0.79


# ---------- drawing helpers ----------

class Plot:
    """Data coordinates to SVG pixels, with axes, ticks and labels."""

    def __init__(self, s, x0, y0, w, h, xr, yr):
        self.s, self.x0, self.y0, self.w, self.h, self.xr, self.yr = s, x0, y0, w, h, xr, yr

    def X(self, x):
        return self.x0 + (x - self.xr[0]) / (self.xr[1] - self.xr[0]) * self.w

    def Y(self, y):
        return self.y0 + self.h - (y - self.yr[0]) / (self.yr[1] - self.yr[0]) * self.h

    def axes(self, xlabel, ylabel, yticks=()):
        s = self.s
        for t in yticks:
            s.line(self.x0, self.Y(t), self.x0 + self.w, self.Y(t), '#eef2f6', 1)
            s.text(self.x0 - 8, self.Y(t) + 4, f'{t:g}', 11, anchor='end')
        s.line(self.x0, self.y0 + self.h, self.x0 + self.w, self.y0 + self.h, INK, 1.2)
        s.line(self.x0, self.y0, self.x0, self.y0 + self.h, INK, 1.2)
        if xlabel:
            s.text(self.x0 + self.w / 2, self.y0 + self.h + 36, xlabel, 12)
        if ylabel:
            s.add(f'<text x="{self.x0 - 40:.1f}" y="{self.y0 + self.h / 2:.1f}" font-size="12" fill="{INK}" '
                  f'text-anchor="middle" font-family="system-ui, sans-serif" '
                  f'transform="rotate(-90 {self.x0 - 40:.1f} {self.y0 + self.h / 2:.1f})">{ylabel}</text>')


def arrow(s, x1, y1, x2, y2, color=INK, width=1.6):
    s.line(x1, y1, x2, y2, color, width)
    a = math.atan2(y2 - y1, x2 - x1)
    pts = [(x2, y2), (x2 - 9 * math.cos(a - 0.4), y2 - 9 * math.sin(a - 0.4)),
           (x2 - 9 * math.cos(a + 0.4), y2 - 9 * math.sin(a + 0.4))]
    s.path('M ' + ' L '.join(f'{x:.1f} {y:.1f}' for x, y in pts) + ' Z', color, 1, color)


def cell(s, x, y, w, h, text, fill='#ffffff', stroke=INK, size=13, color=INK, weight='normal', sw=1.1):
    s.rect(x, y, w, h, fill, stroke, sw)
    s.text(x + w / 2, y + h / 2 + size * 0.36, text, size, color, weight=weight)


def naira(n):
    return f'{n:,}'


# ---------- Python for Data ----------

def list_slicing():
    s = Svg(560, 200, 'The first week as a list: indexes 0 to 6 above, negative indexes -7 to -1 below, '
                      'and the slice week[5:7] outlined: Saturday 93 and Sunday 86')
    x0, w = 80, 64
    for i, (d, p) in enumerate(zip(SHORT, WEEK)):
        x = x0 + i * w
        s.text(x + w / 2, 40, str(i), 13, PIX, weight='bold')
        cell(s, x, 50, w, 56, '', '#dbeafe' if i >= 5 else '#ffffff')
        s.text(x + w / 2, 72, d, 11, SOFT)
        s.text(x + w / 2, 94, str(p), 16, weight='bold')
        s.text(x + w / 2, 126, str(i - 7), 13, TRUE, weight='bold')
    s.rect(x0 + 5 * w - 3, 47, 2 * w + 6, 62, 'none', ORANGE, 3)
    s.text(x0 + 6 * w, 150, 'week[5:7] = [93, 86]', 13, ORANGE, weight='bold')
    s.text(x0 + 6 * w, 168, 'starts at 5, stops before 7', 11, SOFT)
    s.text(70, 40, 'index', 11, PIX, 'end')
    s.text(70, 126, 'from the end', 11, TRUE, 'end')
    s.text(x0 + 2.5 * w, 168, 'week[0] = 61     week[-1] = 86', 12, SOFT)
    s.save('dt-list-slicing.svg', OUT)


def comprehension():
    s = Svg(560, 250, 'Two comprehensions on the first week: p * 1500 turns every day into naira; '
                      'p for p in week if p >= 70 keeps only 93 and 86')
    x0, w = 30, 72
    s.text(20, 30, '[p * 1500 for p in week]', 13, ACCENT, 'start', 'bold')
    for i, p in enumerate(WEEK):
        x = x0 + i * w
        cell(s, x, 40, w - 6, 30, str(p))
        arrow(s, x + (w - 6) / 2, 72, x + (w - 6) / 2, 92, ACCENT)
        cell(s, x, 94, w - 6, 30, naira(p * 1500), '#d1fae5', size=11)
    s.text(20, 160, '[p for p in week if p >= 70]', 13, ORANGE, 'start', 'bold')
    for i, p in enumerate(WEEK):
        x = x0 + i * w
        keep = p >= 70
        cell(s, x, 170, w - 6, 30, str(p), '#fef3c7' if keep else '#f3f4f6', ORANGE if keep else GREY,
             color=INK if keep else GREY, sw=2 if keep else 1)
        s.text(x + (w - 6) / 2, 220, 'kept' if keep else 'dropped', 11, ORANGE if keep else GREY,
               weight='bold' if keep else 'normal')
    s.text(280, 244, 'busy = [93, 86]', 12, SOFT)
    s.save('dt-comprehension.svg', OUT)


def pots():
    s = Svg(520, 200, '61 plates in pots of 12: five full pots make 60 (61 // 12 = 5), one more pot holds the '
                      '1 left over (61 % 12 = 1), six pots in all; 61 / 12 = 5.083 is plain division')
    for i in range(6):
        x = 30 + i * 78
        full = i < 5
        s.path(f'M {x} 60 L {x + 8} 120 L {x + 56} 120 L {x + 64} 60 Z', INK, 1.4, '#fde68a' if full else '#fff7ed')
        s.text(x + 32, 96, '12' if full else '1', 16, INK, weight='bold')
    s.text(185, 145, '61 // 12 = 5 full pots', 13, PIX, weight='bold')
    s.text(422, 145, '61 % 12 = 1 left', 13, TRUE, weight='bold')
    s.path('M 30 40 L 30 32 L 406 32 L 406 40', PIX, 1.4)
    s.text(260, 182, '6 pots in all.   61 / 12 = 5.083 is ordinary division: not a count of pots.', 12, SOFT)
    s.save('dt-pots.svg', OUT)


# ---------- NumPy 1 ----------

def list_vs_array():
    s = Svg(560, 250, 'A Python list holds arrows to separate objects, each with its own type label; '
                      'a NumPy array is one block of int64 numbers side by side')
    s.text(130, 24, 'Python list', 14, weight='bold')
    for i, p in enumerate(WEEK[:4]):
        x = 30 + i * 50
        cell(s, x, 36, 46, 30, '•')
        bx, by = 20 + i * 62, 130 + (i % 2) * 50
        arrow(s, x + 23, 66, bx + 26, by)
        s.rect(bx, by, 54, 40, '#f3f4f6', INK, 1)
        s.text(bx + 27, by + 15, 'int', 10, SOFT)
        s.text(bx + 27, by + 32, str(p), 13, weight='bold')
    s.text(140, 240, 'scattered objects, checked one by one', 11, SOFT)
    s.text(420, 24, 'NumPy array', 14, weight='bold')
    s.rect(300, 36, 240, 44, '#dbeafe', INK, 1.4)
    for i, p in enumerate(WEEK[:4]):
        s.text(330 + i * 60, 64, str(p), 15, weight='bold')
        if i:
            s.line(300 + i * 60, 36, 300 + i * 60, 80, INK, 1)
    s.text(420, 104, 'dtype int64: 8 bytes each,', 12, PIX, weight='bold')
    s.text(420, 120, 'one label for the whole block', 12, PIX)
    s.text(420, 150, 'one solid block of memory:', 11, SOFT)
    s.text(420, 166, 'a C loop runs straight down it', 11, SOFT)
    s.save('dt-list-vs-array.svg', OUT)


def vectorised():
    s = Svg(560, 230, 'One multiplication by 1500 turns the whole first week into naira at once; '
                      'the plain Python loop does it as seven separate steps')
    x0, w = 30, 72
    for i, p in enumerate(WEEK):
        cell(s, x0 + i * w, 30, w - 6, 30, str(p))
        cell(s, x0 + i * w, 110, w - 6, 30, naira(p * 1500), '#d1fae5', size=11)
    s.rect(x0 - 6, 24, 7 * w + 6, 42, 'none', PIX, 1.5)
    arrow(s, 280, 68, 280, 104, PIX, 3)
    s.text(300, 92, 'plates * 1500   (all at once)', 13, PIX, 'start', 'bold')
    s.text(280, 172, 'The loop from the last lesson, for comparison:', 12, SOFT)
    for i in range(7):
        x = x0 + i * w + (w - 6) / 2
        arrow(s, x, 182, x, 204, GREY, 1.2)
    s.text(280, 224, 'seven small steps, one at a time', 11, GREY)
    s.save('dt-vectorised.svg', OUT)


# ---------- NumPy 2 ----------

def boolean_mask():
    rained = [r['rained'] for r in ROWS[:7]]
    s = Svg(560, 250, 'The first week with its rained column; the mask rained == 1 is True only on Thursday '
                      'and Friday, so plates[rained == 1] keeps 52 and 53')
    x0, w = 120, 60
    rows = [('plates', WEEK), ('rained', rained), ('rained == 1', ['True' if r else 'False' for r in rained])]
    for j, (name, vals) in enumerate(rows):
        y = 30 + j * 44
        s.text(x0 - 10, y + 21, name, 12, SOFT, 'end', 'bold')
        for i, v in enumerate(vals):
            on = rained[i] == 1
            fill = '#fef3c7' if (on and j == 2) else '#ffffff'
            cell(s, x0 + i * w, y, w - 6, 32, str(v), fill, ORANGE if on else INK, 11 if j == 2 else 13,
                 sw=2 if on else 1)
    for i in range(7):
        s.text(x0 + i * w + (w - 6) / 2, 20, SHORT[i], 10, SOFT)
    arrow(s, x0 + 3.5 * w, 168, x0 + 3.5 * w, 190, ORANGE, 2)
    s.text(x0 - 10, 216, 'plates[rained == 1]', 12, SOFT, 'end', 'bold')
    cell(s, x0 + 3 * w, 198, w - 6, 32, '52', '#fef3c7', ORANGE, sw=2)
    cell(s, x0 + 4 * w, 198, w - 6, 32, '53', '#fef3c7', ORANGE, sw=2)
    s.save('dt-boolean-mask.svg', OUT)


def axis_sums():
    s = Svg(600, 260, 'The first three weeks as a 3 by 7 grid; axis=0 runs down the columns, one value per '
                      'column; axis=1 runs across the rows, one total per row: 459, 457 and 493')
    x0, y0, w, h = 60, 40, 56, 34
    for i, d in enumerate(SHORT):
        s.text(x0 + i * w + w / 2, y0 - 10, d, 11, SOFT)
    for j, wk in enumerate(WEEKS[:3]):
        s.text(x0 - 10, y0 + j * h + 22, f'week {j}', 11, SOFT, 'end')
        for i, p in enumerate(wk):
            cell(s, x0 + i * w, y0 + j * h, w, h, str(p))
        cell(s, x0 + 7 * w + 46, y0 + j * h, 60, h, str(sum(wk)), '#d1fae5', ACCENT, weight='bold')
    arrow(s, x0 + 7 * w + 6, y0 + 1.5 * h, x0 + 7 * w + 42, y0 + 1.5 * h, ACCENT, 2.5)
    s.text(x0 + 7 * w + 76, y0 - 10, 'axis=1', 12, ACCENT, weight='bold')
    s.text(x0 + 7 * w + 76, y0 + 3 * h + 18, 'one total per row', 11, ACCENT)
    arrow(s, x0 + 5.5 * w, y0 + 3 * h + 6, x0 + 5.5 * w, y0 + 3 * h + 40, PIX, 2.5)
    s.text(x0 + 3.5 * w, y0 + 3 * h + 60, 'axis=0: down the columns, one value per column', 12, PIX, weight='bold')
    s.text(x0 + 3.5 * w, y0 + 3 * h + 80, '(over all 104 weeks: the usual Monday to Sunday)', 11, SOFT)
    s.text(300, 250, 'The axis you name is the one that disappears.', 12, SOFT, weight='bold')
    s.save('dt-axis-sums.svg', OUT)


def broadcasting():
    s = Svg(620, 270, 'weeks (104 by 7) minus usual (7 numbers): the usual row is reused for every row without '
                      'being copied, giving another 104 by 7 table; shapes (104, 7) and (7,) match on the right')
    def grid(x, y, label, fill):
        for j in range(4):
            for i in range(7):
                s.rect(x + i * 22, y + j * 18, 22, 18, fill, INK, 0.8)
        s.text(x + 77, y + 92, '⋮', 14)
        s.text(x + 77, y - 8, label, 12, weight='bold')
    grid(20, 50, 'weeks (104, 7)', '#ffffff')
    s.text(185, 92, '−', 26, weight='bold')
    s.text(300, 42, 'usual (7,)', 12, ORANGE, weight='bold')
    for i, u in enumerate(USUAL):
        cell(s, 205 + i * 26, 50, 26, 18, f'{u:.1f}', '#fef3c7', ORANGE, 8.5)
    for j in range(1, 4):
        s.rect(205, 50 + j * 18, 182, 18, 'none', ORANGE, 0.9)
        s.add(f'<rect x="205" y="{50 + j * 18}" width="182" height="18" fill="none" stroke="{ORANGE}" '
              f'stroke-dasharray="4 3" stroke-width="1"/>')
    s.text(296, 140, 'reused for every row, not copied', 10.5, ORANGE)
    s.text(405, 92, '=', 22, weight='bold')
    grid(430, 50, 'extra (104, 7)', '#d1fae5')
    s.text(310, 200, 'line the shapes up from the right:', 12, SOFT)
    s.text(310, 222, '(104, 7)', 14, weight='bold')
    s.text(310, 242, '(   7,)', 14, ORANGE, weight='bold')
    s.text(310, 262, '7 matches 7; the missing size is filled by reuse', 11, ACCENT)
    s.save('dt-broadcasting.svg', OUT)


# ---------- pandas 1 ----------

COLS = ['date', 'weekday', 'weekend', 'rained', 'temp_c', 'payday_week', 'plates_sold']


def dataframe_anatomy():
    widths = [88, 82, 66, 58, 58, 86, 80]
    s = Svg(620, 290, 'The first five rows of the DataFrame: column names along the top, the index 0 to 4 '
                      'down the left, and the plates_sold column outlined as one Series')
    x0, y0, h = 60, 60, 28
    xs = [x0]
    for w in widths:
        xs.append(xs[-1] + w)
    for i, c in enumerate(COLS):
        cell(s, xs[i], y0, widths[i], h, c, '#dbeafe', size=10.5, weight='bold')
    for j in range(5):
        r = ROWS[j]
        cell(s, x0 - 36, y0 + (j + 1) * h, 36, h, str(j), '#fef3c7', size=12, weight='bold')
        for i, c in enumerate(COLS):
            cell(s, xs[i], y0 + (j + 1) * h, widths[i], h, str(r[c]), size=11)
    s.rect(xs[6] - 3, y0 - 3, widths[6] + 6, 6 * h + 6, 'none', ORANGE, 3)
    s.text(xs[6] + 40, y0 + 6 * h + 24, 'one Series:', 12, ORANGE, weight='bold')
    s.text(xs[6] + 40, y0 + 6 * h + 40, 'df["plates_sold"]', 12, ORANGE)
    s.text(x0 - 18, y0 + 6 * h + 24, 'the index', 12, '#b45309', weight='bold')
    s.text(260, y0 - 18, 'the columns, each with a name', 12, PIX, weight='bold')
    s.text(260, 280, 'the whole table: the DataFrame, df', 12, SOFT, weight='bold')
    s.save('dt-dataframe-anatomy.svg', OUT)


def loc_iloc():
    s = Svg(600, 240, 'Three rows sorted by plates so their labels read 2, 0, 1; df.loc[0] finds the row '
                      'labelled 0, now in the middle (61 plates); df.iloc[0] takes the top row, labelled 2 (63 plates)')
    rows = sorted([(0, WEEK[0]), (1, WEEK[1]), (2, WEEK[2])], key=lambda t: -t[1])
    assert rows == [(2, 63), (0, 61), (1, 51)]
    x0, y0, h = 230, 60, 36
    cell(s, x0, y0 - h, 50, h, 'label', '#fef3c7', size=11, weight='bold')
    cell(s, x0 + 50, y0 - h, 110, h, 'plates_sold', '#dbeafe', size=11, weight='bold')
    for j, (lab, p) in enumerate(rows):
        cell(s, x0, y0 + j * h, 50, h, str(lab), '#fef3c7', weight='bold')
        cell(s, x0 + 50, y0 + j * h, 110, h, str(p))
        s.text(x0 + 180, y0 + j * h + 23, f'position {j}', 11, SOFT, 'start')
    arrow(s, 120, 110, x0 - 6, y0 + 1.5 * h, PIX, 2.2)
    s.text(110, 96, 'df.loc[0]', 14, PIX, 'end', 'bold')
    s.text(110, 116, 'finds the label 0', 11, PIX, 'end')
    s.text(110, 132, '→ 61 plates', 11, PIX, 'end')
    arrow(s, 120, 40, x0 - 6, y0 + 0.5 * h, ACCENT, 2.2)
    s.text(110, 30, 'df.iloc[0]', 14, ACCENT, 'end', 'bold')
    s.text(110, 48, 'top row → 63 plates', 11, ACCENT, 'end')
    s.text(300, 210, 'loc follows the label wherever the row goes; iloc counts from the top.', 12, SOFT)
    s.save('dt-loc-iloc.svg', OUT)


# ---------- pandas 2 ----------

def cut_levels():
    counts = Counter(level(p) for p in P)
    s = Svg(600, 190, 'Plates sold from 30 to 135 cut into bands: up to 59 is quiet (135 days), 60 to 89 '
                      'normal (435), 90 and up busy (161)')
    pl = Plot(s, 30, 70, 540, 40, (30, 135), (0, 1))
    bands = [('quiet', 30, 59.5, '#fecaca', counts['quiet']), ('normal', 59.5, 89.5, '#dbeafe', counts['normal']),
             ('busy', 89.5, 135, '#d1fae5', counts['busy'])]
    for name, a, b, fill, n in bands:
        s.rect(pl.X(a), 70, pl.X(b) - pl.X(a), 40, fill, INK, 1)
        s.text((pl.X(a) + pl.X(b)) / 2, 88, name, 14, weight='bold')
        s.text((pl.X(a) + pl.X(b)) / 2, 104, f'{n} days', 12, SOFT)
    for t in range(30, 140, 10):
        s.line(pl.X(t), 110, pl.X(t), 116, INK, 1)
        s.text(pl.X(t), 132, str(t), 10.5, SOFT)
    for edge in (59, 89):
        s.line(pl.X(edge + 0.5), 56, pl.X(edge + 0.5), 120, ORANGE, 2.2)
        s.text(pl.X(edge + 0.5), 50, f'edge {edge}', 11, ORANGE, weight='bold')
    s.text(300, 160, 'bins=[0, 59, 89, 200]: each band includes its right edge (59 is quiet, 60 is normal)', 11.5, SOFT)
    s.save('dt-cut-levels.svg', OUT)


def groupby_picture():
    wk = mean_by('weekend')
    n = Counter(r['weekend'] for r in ROWS)
    s = Svg(620, 230, 'Split, apply, combine: 731 days split by weekend into 523 weekdays and 208 weekend '
                      'days; the mean of each group, 67.9 and 93.3; combined into one small table')
    s.text(90, 26, 'split', 14, PIX, weight='bold')
    s.text(300, 26, 'apply: mean', 14, ORANGE, weight='bold')
    s.text(510, 26, 'combine', 14, ACCENT, weight='bold')
    cell(s, 20, 90, 120, 50, '731 days', '#f3f4f6', weight='bold')
    for j, g in enumerate((0, 1)):
        y = 44 + j * 100
        arrow(s, 142, 115, 196, y + 25, PIX)
        cell(s, 200, y, 150, 50, f'weekend = {g}: {n[g]} days', '#dbeafe', size=12)
        arrow(s, 352, y + 25, 392, y + 25, ORANGE)
        cell(s, 396, y, 64, 50, f'{wk[g]:.1f}', '#fef3c7', ORANGE, 15, weight='bold')
        arrow(s, 462, y + 25, 498, 115 - 12 + j * 24, ACCENT)
    cell(s, 500, 80, 40, 24, 'weekend', '#ffffff', size=9)
    cell(s, 540, 80, 60, 24, 'plates', '#ffffff', size=9)
    for j, g in enumerate((0, 1)):
        cell(s, 500, 104 + j * 24, 40, 24, str(g), '#d1fae5', size=11)
        cell(s, 540, 104 + j * 24, 60, 24, f'{wk[g]:.1f}', '#d1fae5', size=11, weight='bold')
    s.text(310, 220, 'df.groupby("weekend")["plates_sold"].mean()', 12, SOFT)
    s.save('dt-groupby.svg', OUT)


# ---------- pandas 3 ----------

def merge_picture():
    pick = [ROWS[0], next(r for r in ROWS if r['date'] == '2024-12-25'), ROWS[366], ROWS[727]]
    assert pick[2]['date'] == '2025-01-01'
    price = {'2024': 1500, '2025': 1800}
    s = Svg(640, 250, 'Four sales rows matched on year to the prices table (2024 at 1,500 naira, 2025 at 1,800); '
                      f'the merged rows carry their price: {", ".join(r["date"] + " " + str(r["plates_sold"]) for r in pick)}')
    s.text(110, 24, 'sales (left)', 13, weight='bold')
    s.text(330, 24, 'prices', 13, weight='bold')
    s.text(530, 24, 'merged', 13, weight='bold')
    for j, r in enumerate(pick):
        y = 40 + j * 44
        cell(s, 20, y, 92, 32, r['date'], size=11)
        cell(s, 112, y, 50, 32, str(r['plates_sold']), size=12)
        cell(s, 162, y, 50, 32, r['date'][:4], '#fef3c7', ORANGE, 12, weight='bold')
        ty = 70 if r['date'][:4] == '2024' else 120
        s.line(214, y + 16, 290, ty, ORANGE if r['date'][:4] == '2024' else PIX, 1.3, dash='4 3')
        cell(s, 440, y, 92, 32, r['date'], size=11)
        cell(s, 532, y, 40, 32, str(r['plates_sold']), size=11)
        cell(s, 572, y, 56, 32, naira(price[r['date'][:4]]), '#d1fae5', ACCENT, 11, weight='bold')
    for j, (yr, pr) in enumerate(price.items()):
        y = 54 + j * 50
        cell(s, 292, y, 54, 32, yr, '#fef3c7', ORANGE, 12, weight='bold')
        cell(s, 346, y, 64, 32, naira(pr), '#d1fae5', ACCENT, 12, weight='bold')
    s.text(320, 236, 'df.merge(prices, on="year", how="left")', 12, SOFT)
    s.save('dt-merge.svg', OUT)


def join_types():
    s = Svg(620, 230, 'Joining 731 days to a price card with only 2024: the left join keeps all 731 rows with '
                      'price NaN for the 365 days of 2025; the inner join keeps only the 366 days of 2024')
    for k, (title, keep) in enumerate((('how="left": 731 rows', True), ('how="inner": 366 rows', False))):
        x = 30 + k * 310
        s.text(x + 130, 28, title, 13, weight='bold')
        s.rect(x, 40, 260, 70, '#d1fae5', INK, 1)
        s.text(x + 130, 70, '2024: 366 rows', 13, weight='bold')
        s.text(x + 130, 92, 'price 1,500', 12, ACCENT)
        if keep:
            s.rect(x, 110, 260, 70, '#f3f4f6', GREY, 1)
            s.text(x + 130, 140, '2025: 365 rows', 13, GREY, weight='bold')
            s.text(x + 130, 162, 'price NaN', 12, TRUE)
        else:
            s.add(f'<rect x="{x}" y="110" width="260" height="70" fill="none" stroke="{GREY}" '
                  f'stroke-dasharray="5 4" stroke-width="1"/>')
            s.text(x + 130, 150, '2025 rows gone', 12, GREY)
    s.text(310, 215, 'Neither raises an error, so check len(df) before and after every merge.', 12, SOFT, weight='bold')
    s.save('dt-join-types.svg', OUT)


# ---------- Visualisation 1 ----------

def weekday_bars():
    wd = mean_by('weekday')
    s = Svg(560, 300, 'Bar chart: average plates by weekday, 66.8, 66.8, 69.2, 68.6, 68.0, 94.1 and 92.5, '
                      'with the y axis from 0; the weekend bars stand about 25 plates taller')
    pl = Plot(s, 70, 40, 460, 200, (0, 7), (0, 100))
    s.text(300, 24, 'Weekends sell about 25 more plates', 14, weight='bold')
    pl.axes('', 'average plates sold', (0, 20, 40, 60, 80, 100))
    for i, d in enumerate(DAYS):
        v = wd[d]
        s.rect(pl.X(i + 0.15), pl.Y(v), pl.X(0.7) - pl.X(0), pl.Y(0) - pl.Y(v), '#3b82f6' if i < 5 else ORANGE)
        s.text(pl.X(i + 0.5), pl.Y(v) - 6, f'{v:.1f}', 10.5, SOFT)
        s.text(pl.X(i + 0.5), 258, SHORT[i], 11)
    s.save('dt-chart-weekday-bars.svg', OUT)


def figure_axes():
    s = Svg(560, 330, 'The Figure is the whole canvas; inside it one Axes, the chart, with a title, a y axis and '
                      'label, an x axis and label, the plotted data and a legend; fig.savefig saves the Figure')
    s.rect(10, 10, 540, 310, '#f9fafb', INK, 2)
    s.text(60, 32, 'Figure', 13, INK, 'start', 'bold')
    s.text(400, 32, 'fig, ax = plt.subplots()', 11, SOFT)
    s.rect(60, 50, 440, 240, '#ffffff', PIX, 2)
    s.text(480, 68, 'Axes', 13, PIX, 'end', 'bold')
    s.text(280, 76, 'ax.set_title(…)', 12, weight='bold')
    pl = Plot(s, 130, 90, 330, 150, (0, 6), (0, 10))
    s.line(130, 240, 460, 240, INK, 1.4)
    s.line(130, 90, 130, 240, INK, 1.4)
    s.path('M ' + ' L '.join(f'{pl.X(x):.1f} {pl.Y(y):.1f}' for x, y in [(0, 2), (1, 3.5), (2, 3), (3, 5), (4, 6.5),
                                                                          (5, 6), (6, 8)]), ORANGE, 2.5)
    s.text(330, 205, 'ax.plot / ax.bar / ax.hist / ax.scatter', 11, ORANGE)
    s.rect(380, 96, 76, 26, '#ffffff', GREY, 1)
    s.text(418, 113, 'ax.legend()', 10, SOFT)
    s.text(295, 262, 'x axis', 11, SOFT)
    s.text(295, 280, 'ax.set_xlabel(…)', 11, weight='bold')
    s.add(f'<text x="92" y="165" font-size="11" fill="{INK}" text-anchor="middle" font-weight="bold" '
          f'font-family="system-ui, sans-serif" transform="rotate(-90 92 165)">ax.set_ylabel(…)</text>')
    s.add(f'<text x="112" y="165" font-size="11" fill="{SOFT}" text-anchor="middle" '
          f'font-family="system-ui, sans-serif" transform="rotate(-90 112 165)">y axis</text>')
    s.text(280, 312, 'fig.savefig("plots/chart.png") saves the whole Figure', 11, SOFT)
    s.save('dt-figure-axes.svg', OUT)


def histogram():
    hist = Counter((p // 10) * 10 for p in P)
    s = Svg(560, 300, 'Histogram of 731 days in bins of 10 plates: 5, 43, 87, 168, 152, 115, 100, 39, 12, 9 '
                      'and 1 days from the 30s to the 130s')
    pl = Plot(s, 70, 30, 460, 200, (30, 140), (0, 180))
    pl.axes('plates sold', 'number of days', (0, 40, 80, 120, 160))
    for b in range(30, 140, 10):
        n = hist[b]
        s.rect(pl.X(b), pl.Y(n), pl.X(10) - pl.X(0) - 1, pl.Y(0) - pl.Y(n), '#3b82f6', INK, 0.6)
        s.text(pl.X(b + 5), pl.Y(n) - 5, str(n), 10, SOFT)
        s.text(pl.X(b), 247, str(b), 10, SOFT)
    s.text(pl.X(140), 247, '140', 10, SOFT)
    s.save('dt-chart-hist.svg', OUT)


def scatter():
    s = Svg(560, 320, 'Scatter of 731 days, temperature across and plates up: dry days in blue sit mostly at '
                      'the warm end, rainy days in orange at the cool end and lower down; the clouds overlap')
    pl = Plot(s, 70, 30, 440, 220, (21, 38), (30, 135))
    pl.axes('temperature (°C)', 'plates sold', (40, 60, 80, 100, 120))
    for t in range(22, 39, 2):
        s.text(pl.X(t), 267, str(t), 10, SOFT)
    for r in ROWS:
        col = ORANGE if r['rained'] else '#3b82f6'
        s.add(f'<circle cx="{pl.X(r["temp_c"]):.1f}" cy="{pl.Y(r["plates_sold"]):.1f}" r="2.2" fill="{col}" '
              f'fill-opacity="0.5"/>')
    s.circle(400, 18, 4, '#3b82f6')
    s.text(410, 22, 'dry', 11, SOFT, 'start')
    s.circle(450, 18, 4, ORANGE)
    s.text(460, 22, 'rained', 11, SOFT, 'start')
    s.save('dt-chart-scatter.svg', OUT)


# ---------- Visualisation 2 ----------

def boxplots():
    s = Svg(580, 320, 'Box plots of plates by weekday: each box runs from the 25% to the 75% quartile with a '
                      'median line, whiskers to the usual range, and outliers as dots; Saturday and Sunday sit higher')
    pl = Plot(s, 70, 30, 480, 230, (0, 7), (30, 135))
    pl.axes('', 'plates sold', (40, 60, 80, 100, 120))
    stats = {}
    for i, d in enumerate(DAYS):
        v = [r['plates_sold'] for r in ROWS if r['weekday'] == d]
        q1, med, q3 = (quantile(v, q) for q in (.25, .5, .75))
        iqr = q3 - q1
        lo = min(x for x in v if x >= q1 - 1.5 * iqr)
        hi = max(x for x in v if x <= q3 + 1.5 * iqr)
        out = sorted(x for x in v if x < q1 - 1.5 * iqr or x > q3 + 1.5 * iqr)
        stats[d] = (q1, med, q3, lo, hi, out)
        cx = pl.X(i + 0.5)
        fill = '#fde68a' if i >= 5 else '#dbeafe'
        s.line(cx, pl.Y(lo), cx, pl.Y(q1), INK, 1.2)
        s.line(cx, pl.Y(q3), cx, pl.Y(hi), INK, 1.2)
        s.line(cx - 10, pl.Y(lo), cx + 10, pl.Y(lo), INK, 1.2)
        s.line(cx - 10, pl.Y(hi), cx + 10, pl.Y(hi), INK, 1.2)
        s.rect(cx - 22, pl.Y(q3), 44, pl.Y(q1) - pl.Y(q3), fill, INK, 1.2)
        s.line(cx - 22, pl.Y(med), cx + 22, pl.Y(med), INK, 2.4)
        for o in out:
            s.add(f'<circle cx="{cx:.1f}" cy="{pl.Y(o):.1f}" r="3" fill="none" stroke="{TRUE}" stroke-width="1.3"/>')
        s.text(cx, 278, SHORT[i], 11)
    assert stats['Monday'][:3] == (60, 66, 75) and stats['Saturday'][:3] == (86, 93, 101)
    assert stats['Sunday'][:3] == (83, 92.5, 99) and stats['Sunday'][5] == [124, 127, 128, 131]
    assert [stats[d][:3] for d in DAYS[1:5]] == [(57, 66, 75), (63, 69, 76), (62, 67.5, 76), (59, 67, 77)]
    s.text(310, 306, 'box: middle half of the days · thick line: median · dots: outliers', 11, SOFT)
    s.save('dt-boxplot-weekday.svg', OUT)


def heatmap():
    names = ['weekend', 'rained', 'temp_c', 'payday_week', 'plates_sold']
    s = Svg(560, 445, 'Correlation heatmap of weekend, rained, temp_c, payday_week and plates_sold: plates_sold '
                      'is 0.66 with weekend, -0.40 with rained, 0.25 with temp_c and 0.50 with payday_week; '
                      'temp_c and rained are -0.72; other pairs are near 0')

    def colour(v):
        if v >= 0:
            t = v
            r, g, b = 255 - int(t * (255 - 220)), 255 - int(t * (255 - 38)), 255 - int(t * (255 - 38))
        else:
            t = -v
            r, g, b = 255 - int(t * (255 - 37)), 255 - int(t * (255 - 99)), 255 - int(t * (255 - 235))
        return f'#{r:02x}{g:02x}{b:02x}'
    x0, y0, w = 150, 30, 72
    for j, a in enumerate(names):
        s.text(x0 - 8, y0 + j * w + w / 2 + 4, a, 11.5, anchor='end', weight='bold' if a == 'plates_sold' else 'normal')
        for i, b in enumerate(names):
            v = CORR[(a, b)]
            s.rect(x0 + i * w, y0 + j * w, w, w, colour(v), '#ffffff', 2)
            s.text(x0 + i * w + w / 2, y0 + j * w + w / 2 + 5, f'{v:.2f}', 13,
                   '#ffffff' if abs(v) > 0.6 else INK, weight='bold')
    for i, b in enumerate(names):
        s.add(f'<text x="{x0 + i * w + w / 2:.1f}" y="{y0 + 5 * w + 14:.1f}" font-size="11" fill="{INK}" '
              f'text-anchor="end" font-family="system-ui, sans-serif" '
              f'transform="rotate(-35 {x0 + i * w + w / 2:.1f} {y0 + 5 * w + 14:.1f})">{b}</text>')
    s.rect(x0 - 2, y0 + 4 * w - 2, 5 * w + 4, w + 4, 'none', ORANGE, 3)
    s.save('dt-corr-heatmap.svg', OUT)


def honest_axis():
    dry, wet = 79.1, 62.8
    s = Svg(600, 290, 'The same two numbers, dry 79.1 and rainy 62.8: with the y axis from 60 the rainy bar looks '
                      'a seventh of the dry one; with the y axis from 0 it is clearly about four fifths of it')
    for k, (lo, title, colr) in enumerate(((60, 'y axis from 60: misleading', TRUE), (0, 'y axis from 0: honest', ACCENT))):
        x = 70 + k * 290
        pl = Plot(s, x, 50, 200, 180, (0, 2), (lo, 85))
        s.text(x + 100, 30, title, 13, colr, weight='bold')
        ticks = (60, 70, 80) if lo else (0, 20, 40, 60, 80)
        pl.axes('', '' if k else 'plates', ticks)
        for i, (name, v) in enumerate((('dry', dry), ('rained', wet))):
            s.rect(pl.X(i + 0.2), pl.Y(v), pl.X(0.6) - pl.X(0), pl.Y(lo) - pl.Y(v), '#3b82f6' if i == 0 else ORANGE)
            s.text(pl.X(i + 0.5), pl.Y(v) - 6, f'{v}', 11, SOFT)
            s.text(pl.X(i + 0.5), 250, name, 11)
    s.text(300, 280, 'Same data. A bar\'s length is read as its value, so bar charts start at 0.', 12, SOFT, weight='bold')
    s.save('dt-honest-axis.svg', OUT)


def main():
    check()
    for draw in (list_slicing, comprehension, pots, list_vs_array, vectorised, boolean_mask, axis_sums,
                 broadcasting, dataframe_anatomy, loc_iloc, cut_levels, groupby_picture, merge_picture,
                 join_types, weekday_bars, figure_axes, histogram, scatter, boxplots, heatmap, honest_axis):
        draw()


if __name__ == '__main__':
    main()
