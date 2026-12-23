"""Sweep wave-2 diagrams for engineering-economics lessons 01-09.

    python3 scripts/diagrams/engineering_economics_sweep.py   # run from the vault root

Every number printed in lessons 01-09 (worked examples and the new worked-problem
quizzes) is asserted in check_sweep_numbers() before anything is drawn, and most
drawing functions re-assert their own values. Output: engineering-economics/images/*.svg.
The original engineering_economics.py is left untouched; this script imports its
interest-factor functions, its Plot helper and its OUT directory.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from svgkit import INK, GRID, PIX, TRUE, ACCENT, FONT, Svg, save_dot  # noqa: E402
from engineering_economics import pf, fp, pa, ap, fa, af, ag, pg, close, Plot, OUT  # noqa: E402

ORANGE = '#f59e0b'
GREY = '#6b7280'
DARKORANGE = '#b45309'


def money(v):
    return f'{v:,.0f}'


def check_sweep_numbers():
    # ---- 02: cost equation, semi-variable ----
    assert 10 + 5 * 20 == 110 and 10 + 5 * 0 == 10
    assert 6000 + 85 * 240 == 26400
    assert 7000 + 95 * 60 == 12700 and 4000 + 70 * 180 == 16600
    assert 15000 + 120 * 0 == 15000 and 18000 + 45 * 300 == 31500
    assert 7000000 - 1000000 == 6000000
    # ---- 03: average and marginal cost, cost sheets ----
    assert close((12000 + 35 * 400) / 400, 65, 1e-9) and close((12000 + 35 * 800) / 800, 50, 1e-9)
    assert 9000 + 42 * 200 == 17400 and 9000 + 42 * 201 == 17442 and 17442 - 17400 == 42
    assert (7000 + 2800, 9800 + 2600, 12400 + 1000, 13400 + 900, 20000 - 14300) == (9800, 12400, 13400, 14300, 5700)
    assert (9000 + 4000, 13000 + 3000, 16000 + 2500, 18500 + 2000, 18000 - 20500) == (13000, 16000, 18500, 20500, -2500)
    assert close((9500 + 28 * 500) / 500, 47, 1e-9)
    assert (8500 + 3200, 11700 + 2600, 14300 + 1700, 16000 + 1100, 24000 - 17100) == (11700, 14300, 16000, 17100, 6900)
    assert 9500 + 28 * 80 == 11740 and 9500 + 28 * 81 == 11768 and 11768 - 11740 == 28
    assert 9500 / 500 == 19 and 23500 / 500 == 47
    # ---- 04: loans and timing ----
    assert (500 + 0.08 * 1000, 500 + 0.08 * 500) == (580, 540)
    assert (2000 + 0.06 * 4000, 2000 + 0.06 * 2000) == (2240, 2120)
    assert (3000 + 0.05 * 6000, 3000 + 0.05 * 3000) == (3300, 3150)
    # ---- 05: simple, compound, present worth, equivalence ----
    assert 200000 * 0.05 * 4 == 40000 and 200000 + 40000 == 240000
    assert close(250000 * fp(.09, 4), 352895.40, 0.01) and close(fp(.09, 4), 1.41158161, 1e-8)
    assert close(360000 * pf(.12, 3), 256240.89, 0.01) and close(pf(.12, 3), 0.71178025, 1e-8)
    assert close(80000 * fp(.1, 3), 106480, 1e-6) and 106480 - 80000 - 24000 == 2480
    pvs = [1000 * pf(.1, t) for t in range(1, 6)]
    assert [round(x, 2) for x in pvs] == [909.09, 826.45, 751.31, 683.01, 620.92]
    assert close(sum(pvs), 3790.79, 0.01)
    assert close(100000 * fp(.1, 5), 161051, 1e-6) and 100000 * (1 + .1 * 5) == 150000
    assert close(450000 * pf(.08, 4), 330763.43, 0.01) and close(75000 * fp(.07, 3), 91878.23, 0.01)
    assert 90000 * (1 + .05 * 6) == 117000
    assert close(60000 * fp(.1, 2), 72600, 1e-6) and close(60000 * fp(.1, 2) * .1, 7260, 1e-6)
    assert close(3000 * pa(.1, 3), 7460.56, 0.01)
    # ---- 06: the six factors (lecture numbers) and beginning-of-period ----
    assert close(500000 * pf(.1, 3), 375657.40, 0.01)
    assert close(500000 * fp(.08, 5), 734664.04, 0.01)
    assert close(200000 * pa(.1, 4), 633973.09, 0.01)
    assert close(1000000 * ap(.1, 5), 263797.48, 0.01)
    assert close(100000 * fa(.1, 4), 464100, 1e-6)
    assert close(1000000 * af(.1, 5), 163797.48, 0.01)
    assert close(50000 * fa(.1, 4) * 1.1, 255255, 1e-6)
    assert close(400000 * fp(.06, 4), 504990.78, 0.01) and close(75000 * pa(.09, 6), 336443.89, 0.01)
    assert close(800000 * af(.09, 6), 106335.83, 0.01) and close(1500000 * ap(.09, 4), 463002.99, 0.01)
    # ---- 07: gradient ----
    assert close(ag(.1, 5), 1.8101, 5e-5) and close(pa(.1, 5), 3.7908, 5e-5) and close(pg(.1, 5), 6.8618, 5e-5)
    assert close(50000 + 10000 * ag(.1, 5), 68101.26, 0.01)
    assert close(50000 * pa(.1, 5) + 10000 * pg(.1, 5), 258157.35, 0.01)
    assert close(8000 * pg(.1, 5), 54894.41, 0.01)
    assert close(90000 - 10000 * ag(.1, 5), 71898.74, 0.01)
    assert close(30000 + 7000 * ag(.09, 5), 42797.38, 0.01) and close(6000 * pg(.09, 4), 27067.94, 0.01)
    assert 28000 + 3 * 6000 == 46000
    assert 34000 + 3 * 6000 == 52000 and (46000 - 28000) / 3 == 6000
    assert 18000 + 4 * 4500 == 36000
    assert close(8000 * pg(.1, 5) * fp(.1, 5), 88408, 0.01)
    # ---- 08: nominal/effective, continuous, capitalized ----
    assert close((1 + .12 / 12) ** 12 - 1, 0.12682503, 1e-8)
    assert close((1 + .12 / 4) ** 4 - 1, 0.12550881, 1e-8)
    assert close((1 + .0525 / 365) ** 365 - 1, 0.05389858, 1e-8)
    assert close(math.exp(.1) - 1, 0.10517092, 1e-8)
    assert close(25000 * math.exp(.24), 31781.23, 0.01)
    assert close(ap(.01, 36), 0.03321431, 1e-8) and close(1200000 * ap(.01, 36), 39857.17, 0.01)
    assert 450000 / .09 == 5000000 and 75 / .06 == 1250
    assert close(10000 + 10000 / (1.1 ** 5 - 1), 26379.75, 0.01)
    assert close(10000 + 10000 / (1.1 ** 5 - 1) + 3000 / .1, 56379.75, 0.01)
    assert close((1 + .10 / 4) ** 4 - 1, 0.10381289, 1e-8)
    assert close(40000 * math.exp(-.21), 32423.37, 0.01)
    assert close(300000 / .07, 4285714.29, 0.01)
    assert close(900000 * ap(.09 / 12, 36), 28619.76, 0.01)
    # effective-rate bars at r = 12%
    assert [round((1 + .12 / m) ** m - 1, 4) for m in (1, 2, 4, 12, 365)] == [0.12, 0.1236, 0.1255, 0.1268, 0.1275]
    assert round(math.exp(.12) - 1, 4) == 0.1275
    # ---- 09: inflation and Fisher ----
    assert close((132 - 120) / 120, 0.1, 1e-9) and close((199.5 - 210) / 210, -0.05, 1e-9)
    assert 75000 / 1.25 == 60000 and 100000 / 1.25 == 80000 and 90000 / 1.2 == 75000
    assert close(1.12 / 1.04 - 1, 0.07692308, 1e-8)
    assert close(1.06 * 1.09 - 1, 0.1554, 1e-9)
    assert close(500000 * 1.166 ** -3, 315409.20, 0.01)
    assert close((318 - 300) / 300, 0.06, 1e-9) and close(1.28 / 1.22 - 1, 0.04918033, 1e-8)
    assert close(1.05 * 1.11 - 1, 0.1655, 1e-9)
    # ---- 01: scarcity scenario ----
    assert 480000 + 20000 == 500000 and 150000 + 300000 + 50000 == 500000
    assert 900000000 == 3 * 300000000


# ---------- generic helpers ----------

def arrow(s, x, base, h, up, color):
    if up:
        s.line(x, base, x, base - h, color=color, width=3)
        s.path(f'M {x - 7:.1f} {base - h + 10:.1f} L {x:.1f} {base - h:.1f} L {x + 7:.1f} {base - h + 10:.1f}', color, 3)
    else:
        s.line(x, base, x, base + h, color=color, width=3)
        s.path(f'M {x - 7:.1f} {base + h - 10:.1f} L {x:.1f} {base + h:.1f} L {x + 7:.1f} {base + h - 10:.1f}', color, 3)


def timeline(name, title, n, arrows, equiv=None, equiv_year=None, equiv_anchor='middle'):
    """arrows: list of (year, signed amount, label). Height is scaled so the largest amount is 100px."""
    W, H = 190 + n * 125, 370
    s = Svg(W, H, title)
    base, left, step = 195, 75, 125
    maxabs = max(abs(a[1]) for a in arrows)
    scale = 100.0 / maxabs
    s.line(left - 35, base, left + n * step + 45, base, width=2)
    for y in range(n + 1):
        x = left + y * step
        s.line(x, base - 5, x, base + 5, width=2)
        s.text(x, base + 24, y, size=12, color='#374151')
    s.text(left + n * step + 62, base + 24, 'year', size=12, color='#374151', anchor='end')
    offsets = {}
    for y, amt, label in arrows:
        up = amt > 0
        k = offsets.get((y, up), 0)
        offsets[(y, up)] = k + 1
        x = left + y * step + k * 26
        h = max(abs(amt) * scale, 22)
        color = PIX if up else TRUE
        arrow(s, x, base, h, up, color)
        ly = base - h - 9 if up else base + h + 20
        s.text(x, ly, label, size=12, color=color, weight='bold')
    if equiv is not None:
        ex = left + (equiv_year or 0) * step
        s.text(ex, 48, equiv, size=14, color=DARKORANGE, anchor=equiv_anchor, weight='bold')
    s.save(name, OUT)


def two_rows(name, title, rows, n, unit_for_100):
    """rows: list of (row label, arrows). One shared amount scale across rows."""
    W, H = 300 + n * 118, 430
    s = Svg(W, H, title)
    left, step = 205, 118
    for r, (label, arrows) in enumerate(rows):
        base = 150 + r * 190
        for j, ln in enumerate(label.split('\\n')):
            s.text(18, base - 58 + j * 17, ln, size=13, anchor='start', weight='bold')
        s.line(left - 30, base, left + n * step + 35, base, width=2)
        for y in range(n + 1):
            x = left + y * step
            s.line(x, base - 5, x, base + 5, width=2)
            s.text(x, base + 22, y, size=11, color='#374151')
        offsets = {}
        for y, amt, lab in arrows:
            up = amt > 0
            k = offsets.get((y, up), 0)
            offsets[(y, up)] = k + 1
            x = left + y * step + k * 24
            h = max(abs(amt) / unit_for_100 * 100, 18)
            color = PIX if up else TRUE
            arrow(s, x, base, h, up, color)
            s.text(x, base - h - 8 if up else base + h + 18, lab, size=11, color=color, weight='bold')
    s.text(left + n * step + 30, 32, 'year', size=12, color='#374151', anchor='end')
    s.save(name, OUT)


def bars(name, title, items, ymax, ylabel, fmt):
    """items: (label tuple of lines, value, colour)."""
    n = len(items)
    W, H = 200 + n * 118, 400
    s = Svg(W, H, title)
    left, top, hgt, baseline = 95, 55, 255, 310
    span = W - left - 45
    bw = min(64, span / n * 0.55)
    slot = span / n
    for tick in range(5):
        v = ymax * tick / 4
        y = baseline - hgt * tick / 4
        s.line(left, y, left + span, y, color=GRID, width=0.8)
        s.text(left - 7, y + 4, fmt(v), size=11, color='#374151', anchor='end')
    s.line(left, baseline, left + span, baseline, width=1.8)
    s.add(f'<text x="26.0" y="{top + hgt / 2:.1f}" font-size="12" fill="{INK}" text-anchor="middle" '
          f'font-family="system-ui, sans-serif" transform="rotate(-90 26.0 {top + hgt / 2:.1f})">{ylabel}</text>')
    for i, (lines, v, color) in enumerate(items):
        cx = left + slot * i + slot / 2
        bh = v / ymax * hgt if ymax else 0
        if bh > 1:
            s.rect(cx - bw / 2, baseline - bh, bw, bh, color, opacity=0.85)
        s.text(cx, baseline - bh - 8 if bh > 1 else baseline - 8, fmt(v), size=12, weight='bold')
        for j, ln in enumerate(lines):
            s.text(cx, baseline + 20 + j * 16, ln, size=11, color='#374151')
    s.save(name, OUT)


def stacked_bars(name, title, groups, ymax, ylabel, fmt, total_fmt=None, hline=None):
    """groups: (label_lines, [(value, colour, seg_label)], total_label_or_None)."""
    n = len(groups)
    W, H = 200 + n * 122, 410
    s = Svg(W, H, title)
    left, top, hgt, baseline = 95, 55, 255, 315
    span = W - left - 45
    bw = min(70, span / n * 0.58)
    slot = span / n
    for tick in range(5):
        v = ymax * tick / 4
        y = baseline - hgt * tick / 4
        s.line(left, y, left + span, y, color=GRID, width=0.8)
        s.text(left - 7, y + 4, fmt(v), size=11, color='#374151', anchor='end')
    s.line(left, baseline, left + span, baseline, width=1.8)
    s.add(f'<text x="26.0" y="{top + hgt / 2:.1f}" font-size="12" fill="{INK}" text-anchor="middle" '
          f'font-family="system-ui, sans-serif" transform="rotate(-90 26.0 {top + hgt / 2:.1f})">{ylabel}</text>')
    for i, (lines, segs, total) in enumerate(groups):
        cx = left + slot * i + slot / 2
        y = baseline
        for v, color, lab in segs:
            sh = v / ymax * hgt
            y -= sh
            if sh > 2:
                s.rect(cx - bw / 2, y, bw, sh, color, opacity=0.9)
            if lab and sh >= 15:
                s.text(cx, y + sh / 2 + 4, lab, size=11, color='#ffffff', weight='bold')
            elif lab:
                s.text(cx + bw / 2 + 6, y + sh / 2 + 4, lab, size=10, color=INK, anchor='start')
        if total:
            s.text(cx, y - 9, total, size=12, weight='bold')
        for j, ln in enumerate(lines):
            s.text(cx, baseline + 20 + j * 16, ln, size=11, color='#374151')
    if hline is not None:
        hv, hlab = hline
        hy = baseline - hv / ymax * hgt
        s.line(left, hy, left + span, hy, color=TRUE, width=2, dash='7 4')
        s.text(left + 8, hy - 9, hlab, size=12, color=TRUE, anchor='start', weight='bold')
    s.save(name, OUT)


def layer_bars(name, title, layers, sales, ymax):
    """layers: (label lines, [increment segments], cumulative total). Plus a sales bar."""
    groups = []
    palette = [PIX, ORANGE, ACCENT, '#7c3aed']
    for i, (lines, segs, total) in enumerate(layers):
        groups.append((lines, [(v, palette[min(j, 3)], money(v)) for j, v in enumerate(segs)], money(total)))
    groups.append((('Sales',), [(sales, '#9ca3af', money(sales))], money(sales)))
    stacked_bars(name, title, groups, ymax, '₦', money)


# ---------- lesson 01 ----------

# ---------- lesson 02 ----------

def ee02_cost_equation():
    assert 10 + 5 * 20 == 110
    s = Svg(620, 390, 'Total cost line for y equals 10 plus 5x: at zero output the total cost is the fixed cost 10, '
                      'the line rises by 5 for every extra unit, and making 20 units costs 110')
    p = Plot(s, 95, 35, 400, 270, 0, 30, 0, 170)
    p.axes(range(0, 31, 10), range(0, 171, 40), 'output x (units)', 'total cost y (₦)',
           yfmt=lambda v: money(v))
    p.curve([(x, 10 + 5 * x) for x in range(0, 31)], PIX)
    p.dot(0, 10, TRUE, 5)
    p.dot(20, 110, ACCENT, 6)
    x0, y0 = p.P(0, 10)
    s.text(x0 + 10, y0 - 10, 'fixed cost 10', size=12, color=TRUE, anchor='start', weight='bold')
    x1, y1 = p.P(20, 110)
    s.text(x1 + 10, y1 - 10, '20 units: 110', size=12, color=ACCENT, anchor='start', weight='bold')
    s.text(*p.P(13, 128), 'rises 5 per unit', size=12, color=PIX, weight='bold')
    s.save('ee-02-cost-equation.svg', OUT)


def ee02_cost_sorting():
    src = (f'digraph {{ bgcolor="white"; pad=0.25; rankdir=LR; nodesep=0.35; ranksep=0.45;\n'
           f'node [fontname="{FONT}", fontsize=12, shape=box, style="rounded,filled", fillcolor="#dbeafe", '
           f'color="{INK}", penwidth=1.2];\n'
           f'edge [fontname="{FONT}", fontsize=11, color="{INK}", fontcolor="#374151"];\n'
           'start [label="A cost lands on your desk", width=2.2];\n'
           'q1 [label="Already paid and\\ncannot be recovered?", shape=diamond, fillcolor="#fee2e2"];\n'
           'sunk [label="SUNK: ignore it\\nfor this decision", fillcolor="#fee2e2"];\n'
           'q2 [label="Changes with each\\nunit made?", shape=diamond, fillcolor="#fef3c7"];\n'
           'var [label="VARIABLE:\\ncount it per unit", fillcolor="#fef3c7"];\n'
           'q3 [label="Same however much\\nyou make?", shape=diamond, fillcolor="#dcfce7"];\n'
           'fix [label="FIXED: count it\\nonce per period", fillcolor="#dcfce7"];\n'
           'start -> q1; q1 -> sunk [label="yes"]; q1 -> q2 [label="no"];\n'
           'q2 -> var [label="yes"]; q2 -> q3 [label="no"];\n'
           'q3 -> fix [label="yes"];\n}')
    save_dot(src, 'ee-02-cost-sorting.svg',
             'Sorting a cost with three questions: if it is already paid and cannot be recovered it is a sunk cost to '
             'ignore, if it changes with each unit made it is a variable cost to count per unit, and if it is the '
             'same however much you make it is a fixed cost to count once per period', OUT)


def ee02_semivariable():
    assert 6000 + 85 * 240 == 26400
    s = Svg(620, 390, 'Semi-variable electricity cost: a fixed standing charge of 6,000 naira plus 85 naira for every '
                      'kilowatt-hour used, so 240 kilowatt-hours cost 26,400 naira; the line starts at 6,000 on the '
                      'cost axis, not at zero')
    p = Plot(s, 95, 35, 400, 270, 0, 300, 0, 32)
    p.axes(range(0, 301, 60), range(0, 33, 8), 'kilowatt-hours used', 'cost (₦ thousand)',
           yfmt=lambda v: f'{v:,.0f}k')
    p.curve([(x, (6000 + 85 * x) / 1000) for x in range(0, 301, 10)], PIX)
    p.dot(0, 6, TRUE, 5)
    p.dot(240, 26.4, ACCENT, 6)
    x0, y0 = p.P(0, 6)
    s.text(x0 + 12, y0 - 10, 'fixed charge 6,000', size=12, color=TRUE, anchor='start', weight='bold')
    x1, y1 = p.P(240, 26.4)
    s.text(x1 + 10, y1 - 10, '240 kWh: 26,400', size=12, color=ACCENT, anchor='start', weight='bold')
    s.text(*p.P(150, 10), 'plus 85 per kWh', size=12, color=PIX, weight='bold')
    s.save('ee-02-semivariable.svg', OUT)


# ---------- lesson 03 ----------

def ee03_average_cost():
    assert close(35 + 12000 / 400, 65, 1e-9) and close(35 + 12000 / 800, 50, 1e-9)
    s = Svg(640, 400, 'Average cost for a workshop with fixed cost 12,000 naira and variable cost 35 naira per unit: '
                      'average cost is 65 naira at 400 units and falls to 50 naira at 800 units, because the fixed '
                      'cost is spread over more units while the 35 naira per unit part never changes')
    p = Plot(s, 95, 35, 420, 280, 0, 900, 0, 200)
    p.axes(range(0, 901, 200), range(0, 201, 50), 'output (units)', 'average cost (₦)', yfmt=money)
    p.curve([(x, 35 + 12000 / x) for x in range(45, 901, 15)], PIX)
    p.curve([(0, 35), (900, 35)], GREY, width=1.5, dash='5 4')
    s.text(*p.P(860, 44), 'variable 35', size=11, color=GREY, anchor='end', weight='bold')
    for x, y in ((400, 65), (800, 50)):
        p.dot(x, y, ACCENT, 6)
        px, py = p.P(x, y)
        s.text(px, py - 14, f'{x} units: ₦{y}', size=12, color=ACCENT, weight='bold')
    s.save('ee-03-average-cost.svg', OUT)


def ee03_marginal_cost():
    assert 9000 + 42 * 201 - (9000 + 42 * 200) == 42
    s = Svg(640, 400, 'Marginal cost from total cost near 200 units for a workshop with fixed cost 9,000 naira and '
                      'variable cost 42 naira per unit: total cost is 17,400 naira at 200 units and 17,442 naira at '
                      '201 units, and the orange segment between those two points, the marginal cost of the 201st '
                      'unit, is 42 naira')
    p = Plot(s, 105, 35, 400, 280, 190, 215, 16900, 18000)
    p.axes(range(190, 216, 5), range(17000, 18001, 250), 'output (units)', 'total cost (₦)', yfmt=money)
    p.curve([(x, 9000 + 42 * x) for x in range(190, 216)], PIX)
    p.curve([(200, 17400), (201, 17442)], ORANGE, width=5)
    for x, y in ((200, 17400), (201, 17442)):
        p.dot(x, y, ACCENT, 6)
    x1, y1 = p.P(200, 17400)
    s.text(x1 - 8, y1 + 22, '200 units: 17,400', size=12, color=ACCENT, anchor='end', weight='bold')
    x2, y2 = p.P(201, 17442)
    s.text(x2 + 12, y2 - 14, '201 units: 17,442', size=12, color=ACCENT, anchor='start', weight='bold')
    s.text(*p.P(208, 17620), 'one more unit: +42', size=12, color=DARKORANGE, weight='bold')
    s.save('ee-03-marginal-cost.svg', OUT)


def ee03_cost_sheet():
    layer_bars('ee-03-cost-sheet.svg',
               'Cost sheet built in layers from direct material 7,000 and direct labour 2,800: prime cost 9,800, '
               'plus factory expenses 2,600 gives works cost 12,400, plus administrative expenses 1,000 gives cost '
               'of production 13,400, plus selling expenses 900 gives total cost 14,300, against sales of 20,000',
               [(('Prime', 'cost'), [7000, 2800], 9800),
                (('Works', 'cost'), [9800, 2600], 12400),
                (('Cost of', 'production'), [12400, 1000], 13400),
                (('Total cost', 'of sales'), [13400, 900], 14300)],
               20000, 20000)


def ee03_cost_sheet_loss():
    assert 9000 + 4000 + 3000 + 2500 + 2000 == 20500 and 18000 - 20500 == -2500
    layer_bars('ee-03-cost-sheet-loss.svg',
               'Cost sheet that ends in a loss: prime cost 13,000 from material 9,000 and labour 4,000, plus factory '
               'overhead 3,000 gives works cost 16,000, plus administrative overhead 2,500 gives 18,500, plus selling '
               'overhead 2,000 gives total cost 20,500, which is above sales of 18,000, so the result is a loss of '
               '2,500',
               [(('Prime', 'cost'), [9000, 4000], 13000),
                (('Works', 'cost'), [13000, 3000], 16000),
                (('Cost of', 'production'), [16000, 2500], 18500),
                (('Total cost', 'of sales'), [18500, 2000], 20500)],
               18000, 22000)


# ---------- lesson 04 ----------

def ee04_loan_fresh():
    assert (2000 + 240, 2000 + 120) == (2240, 2120)
    timeline('ee-04-loan-fresh.svg',
             'Cash flow diagram of a 4,000 naira loan at 6 percent from the borrower side: an upward arrow of 4,000 '
             'at year 0, a downward repayment of 2,240 at the end of year 1 (half the principal plus interest on the '
             'full 4,000) and a downward repayment of 2,120 at the end of year 2 (half the principal plus interest '
             'on the 2,000 still owed)',
             2, [(0, 4000, '+4,000'), (1, -2240, '−2,240'), (2, -2120, '−2,120')])


def ee04_lender_side():
    timeline('ee-04-lender-side.svg',
             'The same 4,000 naira loan at 6 percent drawn from the lender side: a downward arrow of 4,000 at year 0 '
             'when the money leaves the bank, and upward arrows of 2,240 at the end of year 1 and 2,120 at the end of '
             'year 2 when the repayments come back; every arrow is the opposite way round from the borrower side',
             2, [(0, -4000, '−4,000'), (1, 2240, '+2,240'), (2, 2120, '+2,120')])


def ee04_timing():
    two_rows('ee-04-timing.svg',
             'Start-of-period and end-of-period flows on one project: rent of 120,000 a year is paid at the start of '
             'each year, so its downward arrows sit at years 0, 1 and 2, while revenue of 250,000 a year arrives at '
             'the end of each year, so its upward arrows sit at years 1, 2 and 3; the two rows use the same naira '
             'scale',
             [('Rent paid at the START\\nof each year (₦120,000)', [(0, -120000, '−120,000'), (1, -120000, '−120,000'),
                                                                    (2, -120000, '−120,000')]),
              ('Revenue at the END\\nof each year (₦250,000)', [(1, 250000, '+250,000'), (2, 250000, '+250,000'),
                                                               (3, 250000, '+250,000')])],
             3, 250000)



def ee04_pump_sketch():
    assert 15000 + 4000 == 19000
    timeline('ee-04-pump-sketch.svg',
             'Cash flow diagram of a pump costing 36,000 naira at time 0: a downward arrow of 36,000 at year 0, '
             'upward arrows of 15,000 at the ends of years 1, 2 and 3, and a separate upward arrow of 4,000 '
             'salvage at the end of year 3, drawn beside the year-3 earnings rather than added to them',
             3, [(0, -36000, '−36,000'), (1, 15000, '+15,000'), (2, 15000, '+15,000'),
                 (3, 15000, '+15,000'), (3, 4000, '+4,000')])


# ---------- lesson 05 ----------

def ee05_growth_compare():
    assert close(100000 * fp(.1, 5), 161051, 1e-6)
    s = Svg(640, 400, 'Growth of 100,000 naira at 10 percent over 5 years under simple interest, a straight line '
                      'reaching 150,000, and compound interest, a curve reaching 161,051 naira; the two lines agree '
                      'at year 0 and at year 1, then compound pulls ahead because interest earns interest')
    p = Plot(s, 105, 35, 410, 280, 0, 5, 90000, 170000)
    p.axes(range(0, 6), range(100000, 170001, 20000), 'years', 'amount (₦)', yfmt=money)
    p.curve([(t, 100000 * (1 + .1 * t)) for t in range(6)], GREY, dash='6 4')
    p.curve([(t, 100000 * fp(.1, t)) for t in range(6)], PIX)
    p.dot(5, 150000, GREY, 5)
    p.dot(5, 161051, ACCENT, 6)
    cx, cy = p.P(5, 161051)
    s.text(cx - 12, cy - 4, 'compound 161,051', size=12, color=ACCENT, anchor='end', weight='bold')
    s.text(*p.P(5, 150000), 'simple 150,000 ', size=12, color=GREY, anchor='end', weight='bold')
    s.text(*p.P(3.2, 100000 * fp(.1, 3) + 9000), 'compound bends up', size=12, color=PIX, weight='bold')
    s.save('ee-05-growth-compare.svg', OUT)


def ee05_future_worth():
    assert close(250000 * fp(.09, 4), 352895.40, 0.01)
    timeline('ee-05-future-worth.svg',
             'Single-payment future worth: 250,000 naira invested today at 9 percent compounded annually grows to '
             '352,895 naira at the end of year 4, shown as a downward investment arrow at year 0 and an upward '
             'amount arrow at year 4',
             4, [(0, -250000, '−250,000'), (4, 352895, '+352,895')], equiv='F = 352,895 at year 4', equiv_year=4)


def ee05_present_worth():
    assert close(360000 * pf(.12, 3), 256240.89, 0.01)
    timeline('ee-05-present-worth.svg',
             'Single-payment present worth: 360,000 naira receivable at the end of year 3 is worth 256,241 naira '
             'today at 12 percent compounded annually, shown as an upward arrow of 360,000 at year 3 with its '
             'present worth marked at year 0',
             3, [(3, 360000, '+360,000')], equiv='P = 256,241 today', equiv_year=0, equiv_anchor='start')


def ee05_equivalence_plans():
    assert close(sum(1000 * pf(.1, t) for t in range(1, 6)), 3790.79, 0.01)
    two_rows('ee-05-equivalence-plans.svg',
             'Two payment plans at 10 percent on the same naira scale: plan A pays 1,000 naira at the end of each of '
             'years 1 to 5, five small upward arrows totalling 5,000, while plan B pays 5,000 naira now at year 0; '
             'brought back to today, plan A is worth 3,791 naira, so plan B is worth more even though both plans '
             'pay 5,000 in total',
             [('Plan A: ₦1,000 a year\\nfor 5 years', [(t, 1000, '1,000') for t in range(1, 6)]),
              ('Plan B: ₦5,000\\nnow', [(0, 5000, '+5,000')])],
             5, 5000)


# ---------- lesson 06 ----------

def ee06_pf():
    assert close(500000 * pf(.1, 3), 375657.40, 0.01)
    timeline('ee-06-pf.svg',
             'Present worth of a single payment: 500,000 naira payable at the end of year 3 is worth 375,657 naira '
             'today at 10 percent, the P/F factor applied to one future amount',
             3, [(3, 500000, '+500,000')], equiv='P = 375,657 today', equiv_year=0, equiv_anchor='start')


def ee06_fp():
    assert close(500000 * fp(.08, 5), 734664.04, 0.01)
    timeline('ee-06-fp.svg',
             'Future worth of a single payment: 500,000 naira invested today at 8 percent grows to 734,664 naira at '
             'the end of year 5, the F/P factor applied to one present amount',
             5, [(0, -500000, '−500,000'), (5, 734664, '+734,664')], equiv='F = 734,664 at year 5', equiv_year=5)


def ee06_pa():
    assert close(200000 * pa(.1, 4), 633973.09, 0.01)
    timeline('ee-06-pa.svg',
             'Present worth of an annuity: savings of 200,000 naira at the end of each of years 1 to 4 are worth '
             '633,973 naira today at 10 percent, the P/A factor applied to four equal yearly amounts',
             4, [(t, 200000, '+200,000') for t in range(1, 5)], equiv='P = 633,973 today', equiv_year=0,
             equiv_anchor='start')


def ee06_ap():
    assert close(1000000 * ap(.1, 5), 263797.48, 0.01)
    timeline('ee-06-ap.svg',
             'Capital recovery on a loan: 1,000,000 naira borrowed today at 10 percent is repaid with five equal '
             'end-of-year payments of 263,797 naira, the A/P factor applied to one present amount',
             5, [(0, 1000000, '+1,000,000')] + [(t, -263797, '−263,797') for t in range(1, 6)])


def ee06_fa():
    assert close(100000 * fa(.1, 4), 464100, 1e-6)
    timeline('ee-06-fa.svg',
             'Future worth of an annuity: saving 100,000 naira at the end of each of years 1 to 4 at 10 percent '
             'accumulates to 464,100 naira at the end of year 4, the F/A factor applied to four equal deposits',
             4, [(t, -100000, '−100,000') for t in range(1, 5)] + [(4, 464100, '+464,100')],
             equiv='F = 464,100 at year 4', equiv_year=4)


def ee06_af():
    assert close(1000000 * af(.1, 5), 163797.48, 0.01)
    timeline('ee-06-af.svg',
             'Sinking fund: to have 1,000,000 naira at the end of year 5 at 10 percent, save 163,797 naira at the '
             'end of each of years 1 to 5; the deposits are drawn downward and the 1,000,000 target upward at '
             'year 5, the A/F factor applied to one future amount',
             5, [(t, -163797, '−163,797') for t in range(1, 6)] + [(5, 1000000, '+1,000,000')])


def ee06_beginning():
    assert close(50000 * fa(.1, 4) * 1.1, 255255, 1e-6)
    timeline('ee-06-beginning.svg',
             'Payments at the start of each year: depositing 50,000 naira at the starts of years 1 to 4, shown at '
             'years 0 to 3, at 10 percent is worth 255,255 naira at the end of year 4, which is the ordinary '
             'end-of-year total of 232,050 multiplied by 1.1 because every deposit earns one extra year of interest',
             4, [(t, -50000, '−50,000') for t in range(0, 4)] + [(4, 255255, '+255,255')],
             equiv='F = 255,255 at year 4', equiv_year=4)


# ---------- lesson 07 ----------

def ee07_gradient_split():
    assert close(50000 + 10000 * ag(.1, 5), 68101.26, 0.01)
    groups = []
    for t in range(1, 6):
        segs = [(50000, PIX, '50,000')]
        if 10000 * (t - 1):
            segs.append((10000 * (t - 1), ORANGE, money(10000 * (t - 1))))
        groups.append(((f'Year {t}',), segs, money(50000 + 10000 * (t - 1))))
    stacked_bars('ee-07-gradient-split.svg',
                 'A rising maintenance cost split into a flat base of 50,000 naira every year, in blue, plus a '
                 'gradient of 0, 10,000, 20,000, 30,000 and 40,000 naira in orange: the yearly totals are 50,000, '
                 '60,000, 70,000, 80,000 and 90,000 naira, and the dashed line at 68,101 naira is the equal yearly '
                 'amount with the same worth at 10 percent',
                 groups, 100000, '₦', money, hline=(68101, 'equal yearly 68,101'))


def ee07_gradient_present():
    assert close(50000 * pa(.1, 5) + 10000 * pg(.1, 5), 258157.35, 0.01)
    arrows = [(t, -(50000 + 10000 * (t - 1)), f'−{money(50000 + 10000 * (t - 1))}') for t in range(1, 6)]
    timeline('ee-07-gradient-present.svg',
             'Present worth of the rising maintenance bills: payments of 50,000, 60,000, 70,000, 80,000 and 90,000 '
             'naira at the ends of years 1 to 5 are worth 258,157 naira today at 10 percent, found as the base '
             'annuity plus the gradient part',
             5, arrows, equiv='P = 258,157 today', equiv_year=0, equiv_anchor='start')


def ee07_gradient_pure():
    assert close(8000 * pg(.1, 5), 54894.41, 0.01)
    bars('ee-07-gradient-pure.svg',
         'A pure gradient series with no base amount: nothing in year 1, then 8,000, 16,000, 24,000 and 32,000 '
         'naira in years 2 to 5, worth 54,894 naira today at 10 percent',
         [((f'Year {t}',), 8000 * (t - 1), ORANGE if t > 1 else '#d1d5db') for t in range(1, 6)],
         36000, '₦', money)


def ee07_gradient_declining():
    assert close(90000 - 10000 * ag(.1, 5), 71898.74, 0.01)
    bars('ee-07-gradient-declining.svg',
         'A falling gradient series: costs of 90,000, 80,000, 70,000, 60,000 and 50,000 naira in years 1 to 5, a '
         'base of 90,000 with a gradient of minus 10,000 a year; at 10 percent the equal yearly amount is 71,899 '
         'naira, because the A/G factor is simply multiplied by a negative gradient',
         [((f'Year {t}',), 90000 - 10000 * (t - 1), PIX) for t in range(1, 6)],
         100000, '₦', money)



def ee07_identify():
    assert 34000 + 3 * 6000 == 52000
    bars('ee-07-identify.svg',
         'A cost of 34,000 naira in year 1 rising by 6,000 naira a year: yearly amounts of 34,000, 40,000, 46,000 '
         'and 52,000 naira over 4 years, so the base amount is 34,000 naira and the gradient G is 6,000 naira',
         [((f'Year {t}',), 34000 + 6000 * (t - 1), PIX) for t in range(1, 5)],
         58000, '₦', money)


def ee07_gradient_future():
    assert close(8000 * pg(.1, 5) * fp(.1, 5), 88408, 0.01)
    arrows = [(t, 8000 * (t - 1), f'+{money(8000 * (t - 1))}') for t in range(2, 6)]
    timeline('ee-07-gradient-future.svg',
             'Future worth of a pure gradient series: amounts of 0, 8,000, 16,000, 24,000 and 32,000 naira at the '
             'ends of years 1 to 5 at 10 percent accumulate to 88,408 naira at the end of year 5, found by moving '
             'the gradient to today with P/G and then forward with F/P',
             5, arrows, equiv='F = 88,408 at year 5', equiv_year=5)


# ---------- lesson 08 ----------

def ee08_effective_bars():
    vals = [(1, (1 + .12 / 1) ** 1 - 1), (2, (1 + .12 / 2) ** 2 - 1), (4, (1 + .12 / 4) ** 4 - 1),
            (12, (1 + .12 / 12) ** 12 - 1), (365, (1 + .12 / 365) ** 365 - 1), (None, math.exp(.12) - 1)]
    bars('ee-08-effective-bars.svg',
         'Effective annual rate for a nominal 12 percent a year as the number of compounding periods per year rises '
         'from 1 to 2, 4, 12 and 365 and finally continuous compounding: 12.00, 12.36, 12.55, 12.68, 12.75 and '
         '12.75 percent; the rate rises quickly at first and then levels off at the continuous limit',
         [((f'm = {m}',) if m else ('continuous',), v * 100, PIX) for m, v in vals],
         14, 'effective rate (%)', lambda v: f'{v:.1f}%')


def ee08_monthly_loan():
    assert close(1200000 * ap(.01, 36), 39857.17, 0.01)
    n, W, H = 3, 700, 380
    s = Svg(W, H, 'A 1,200,000 naira loan at 12 percent a year compounded monthly, repaid with 36 monthly payments '
                  'of 39,857 naira: the rate per month is 1 percent and there are 36 payment periods, shown as small '
                  'downward arrows at every month tick from month 1 to month 36')
    base, left, top = 200, 80, 30
    s.line(left - 30, base, left + 540, base, width=2)
    for m in range(37):
        x = left + m * 15
        major = m % 12 == 0
        s.line(x, base - (7 if major else 4), x, base + (7 if major else 4), width=1.6 if major else 1)
        if m:
            arrow(s, x, base, 26, False, PIX)
        if major:
            s.text(x, base + 26, m // 12, size=12, color='#374151')
    s.text(left + 540 + 38, base + 5, 'year', size=12, color='#374151', anchor='end')
    s.text(left, base - 62, '36 monthly payments of 39,857', size=13, color=PIX, anchor='start', weight='bold')
    s.text(left, 52, 'P = 1,200,000 today · i = 1% per month · n = 36', size=14, color=DARKORANGE,
           anchor='start', weight='bold')
    s.save('ee-08-monthly-loan.svg', OUT)


def ee08_continuous():
    assert close(25000 * math.exp(.24), 31781.23, 0.01)
    s = Svg(640, 400, 'Growth of 25,000 naira at 6 percent over 4 years: continuous compounding reaches 31,781 '
                      'naira at year 4, just above the 31,562 naira reached by compounding once a year, because '
                      'interest is added at every moment instead of once a year')
    p = Plot(s, 105, 35, 410, 280, 0, 4, 24000, 33000)
    p.axes(range(0, 5), range(25000, 33001, 2000), 'years', 'amount (₦)', yfmt=money)
    p.curve([(t / 4, 25000 * math.exp(.06 * t / 4)) for t in range(17)], PIX)
    p.curve([(t, 25000 * fp(.06, t)) for t in range(5)], GREY, dash='6 4')
    p.dot(4, 25000 * math.exp(.24), ACCENT, 6)
    x, y = p.P(4, 25000 * math.exp(.24))
    s.text(x - 12, y - 14, 'continuous: 31,781', size=12, color=ACCENT, anchor='end', weight='bold')
    s.text(*p.P(3.3, 27200), 'once a year: 31,562 at year 4', size=12, color=GREY, weight='bold')
    s.save('ee-08-continuous.svg', OUT)


def ee08_capitalized():
    assert 450000 / .09 == 5000000
    arrows = [(t, 450000, '+450,000') for t in range(1, 6)]
    timeline('ee-08-capitalized.svg',
             'Capitalized cost of a yearly maintenance bill of 450,000 naira forever at 9 percent: setting aside '
             '5,000,000 naira today earns exactly 450,000 naira of interest a year, shown for years 1 to 5 with '
             'the understanding that the five arrows repeat forever and the 5,000,000 principal is never touched',
             5, arrows, equiv='P = 5,000,000 today', equiv_year=0, equiv_anchor='start')


def ee08_replacement():
    assert close(10000 + 10000 / (1.1 ** 5 - 1), 26379.75, 0.01)
    timeline('ee-08-replacement.svg',
             'Capitalized cost with replacement: a 10,000 naira pump replaced every 5 years forever at 10 percent '
             'needs 26,380 naira set aside today; the downward arrows at years 0, 5 and 10 are the first three '
             'pumps, and the pattern repeats forever',
             10, [(0, -10000, '−10,000'), (5, -10000, '−10,000'), (10, -10000, '−10,000')],
             equiv='capitalized cost = 26,380 today', equiv_year=0, equiv_anchor='start')


# ---------- lesson 09 ----------

def ee09_price_index():
    assert close((132 - 120) / 120, 0.1, 1e-9)
    bars('ee-09-price-index.svg',
         'Consumer price index rising from 120 last year to 132 this year: the increase of 12 on a base of 120 is '
         'an inflation rate of 10 percent',
         [(('Last year',), 120, PIX), (('This year',), 132, ORANGE)],
         145, 'price index', lambda v: f'{v:.0f}')


def ee09_real_salary():
    assert 75000 / 1.25 == 60000
    bars('ee-09-real-salary.svg',
         'Nominal wage of 75,000 naira against its real wage of 60,000 naira in base-year prices: dividing by the '
         'price index 1.25, prices 25 percent above the base year, removes the inflation part of the rise',
         [(('Nominal', 'wage'), 75000, PIX), (('Real', 'wage'), 60000, ACCENT)],
         85000, '₦', money)


def ee09_fisher_growth():
    assert close(1.12 / 1.04 - 1, 0.07692308, 1e-8) and close(1.07692308 * 1.04, 1.12, 1e-8)
    s = Svg(720, 260, 'The Fisher equation as two steps of growth over one year: 1.00 naira grows by the real rate '
                      'of 7.69 percent to 1.0769 naira, then by inflation of 4 percent to 1.12 naira, which is the '
                      'nominal growth of 12 percent; nominal growth is real growth and inflation compounded together')
    boxes = [(30, '₦1.00', 'today', PIX), (250, '₦1.0769', 'after real growth\\n×1.0769 (+7.69%)', ACCENT),
             (490, '₦1.12', 'nominal in 1 year\\n×1.04 inflation (+4%)', ORANGE)]
    for x, big, small, color in boxes:
        s.rect(x, 70, 190, 105, '#ffffff', stroke=color, width=2.5)
        s.text(x + 95, 118, big, size=20, color=color, weight='bold')
        for j, ln in enumerate(small.split('\\n')):
            s.text(x + 95, 142 + j * 18, ln, size=12, color='#374151')
    for x in (220, 440):
        s.line(x, 122, x + 30, 122, color=INK, width=2.5)
        s.path(f'M {x + 22:.1f} 114.0 L {x + 30:.1f} 122.0 L {x + 22:.1f} 130.0', INK, 2.5)
    s.text(360, 218, '1 + nominal = (1 + real) × (1 + inflation)', size=14, color=INK, weight='bold')
    s.save('ee-09-fisher-growth.svg', OUT)


def ee09_combined_discount():
    assert close(500000 * 1.166 ** -3, 315409.20, 0.01)
    timeline('ee-09-combined-discount.svg',
             'Discounting a real future amount with the combined rate: 500,000 naira in year 3 at a real rate of '
             '10 percent and inflation of 6 percent uses the combined rate of 16.6 percent, giving a present worth '
             'of 315,409 naira today',
             3, [(3, 500000, '+500,000')], equiv='P = 315,409 today', equiv_year=0, equiv_anchor='start')


if __name__ == '__main__':
    check_sweep_numbers()
    ee02_cost_equation()
    ee02_cost_sorting()
    ee02_semivariable()
    ee03_average_cost()
    ee03_marginal_cost()
    ee03_cost_sheet()
    ee03_cost_sheet_loss()
    ee04_loan_fresh()
    ee04_lender_side()
    ee04_timing()
    ee04_pump_sketch()
    ee05_growth_compare()
    ee05_future_worth()
    ee05_present_worth()
    ee05_equivalence_plans()
    ee06_pf()
    ee06_fp()
    ee06_pa()
    ee06_ap()
    ee06_fa()
    ee06_af()
    ee06_beginning()
    ee07_gradient_split()
    ee07_gradient_present()
    ee07_gradient_pure()
    ee07_gradient_declining()
    ee07_identify()
    ee07_gradient_future()
    ee08_effective_bars()
    ee08_monthly_loan()
    ee08_continuous()
    ee08_capitalized()
    ee08_replacement()
    ee09_price_index()
    ee09_real_salary()
    ee09_fisher_growth()
    ee09_combined_discount()


# ---------- wave 3 (lessons 10-19), appended; existing functions unchanged ----------

def check_sweep_numbers_10_19():
    from engineering_economics import straight_line, double_declining, syd, npv, irr  # noqa: F401
    # 10: bracket creep, indexation, FIFO/LIFO, depreciation tax
    assert close(1150000 * 1.08, 1242000, 1e-6) and close(1200000 * 1.08, 1296000, 1e-6)
    assert close(1242000 / 1.08, 1150000, 1e-6)
    assert (200 * 40 + 50 * 55, 200 * 55 + 50 * 40, 250 * 80) == (10750, 13000, 20000)
    assert (20000 - 10750, 20000 - 250 * 55, 20000 - 13000) == (9250, 6250, 7000)
    assert (2000000 * .3, 2800000 * .3) == (600000.0, 840000.0)
    assert (300 * 25 + 100 * 35, 400 * 35, 300 * 60) == (11000, 14000, 18000)
    assert close(2500000 * 1.12, 2800000, 1e-6)
    assert close(640000 * 1.25, 800000, 1e-6) and close(800000 / 1.25, 640000, 1e-9)
    assert 300000 * 3.1699 - 900000 == 50970
    assert close(650000 / 3.7908, 171468, 1)
    assert close(36000 * 0.2296, 8265.6, 1e-6) and 250000 * 1.4641 == 366025.0
    assert 24000 * 0.3155 + 3000 == 10572.0 and 30000 * 0.1874 + 2400 == 8022.0
    # 11: present worth (exact factors; slides/lecture used rounded tables)
    assert close(-2500000 + 700000 * pa(.12, 5) + 300000 * pf(.12, 5), 193571.40, 0.01)
    assert close(-3000000 + 1200000 * pa(.1, 4), 803838.54, 0.01)
    assert close(-4200000 + 1700000 * pa(.1, 4), 1188771.26, 0.01)
    assert close(9000 * pa(.09, 10), 57758.92, 0.01)
    assert close(50000 + 2000 * pa(.09, 10) - 10000 * pf(.09, 10), 58611.21, 0.01)
    assert close((50000 + 2000 * pa(.09, 10) - 10000 * pf(.09, 10)) / pa(.09, 10), 9132.80, 0.01)
    assert close((800000 - 100000 * pf(.1, 5)) / pa(.1, 5), 194658.24, 0.01)
    # 12: annual worth, different lives, lease-buy, future worth
    assert close(-3000000 * ap(.1, 4) + 1200000, 253587.59, 0.01)
    assert close(-4200000 * ap(.1, 4) + 1700000, 375022.62, 0.01)
    assert close(-4000000 * ap(.1, 6) + 900000 + 400000 * af(.1, 6), 33413.43, 0.01)
    assert close(10000 * ap(.1, 3) + 2000, 6021.15, 0.01) and close(16000 * ap(.1, 6) + 1500, 5173.72, 0.01)
    buy_fixed = 5000 * ap(.1, 3) - 1200 * af(.1, 3) + 500
    assert close(buy_fixed, 2148.04, 0.01) and close(buy_fixed / 0.11, 19527.6, 0.5)
    assert close((-4200000 + 1700000 * pa(.1, 4)) * fp(.1, 4), 1740480, 0.5)
    assert close(3400 / 0.17, 20000, 1e-6)
    # 13: IRR fresh interpolation + incremental
    f = [-2000, 900, 900, 900]
    assert close(npv(.15, f), 54.90, 0.01) and close(npv(.17, f), -11.37, 0.01)
    assert close(15 + 2 * npv(.15, f) / (npv(.15, f) - npv(.17, f)), 16.66, 0.01)
    assert close(1300 / 1.1 - 1000, 181.82, 0.01) and close(2500 / 1.1 - 2000, 272.73, 0.01)
    assert close(1080 / 900 - 1, 0.20, 1e-9) and close(1950 / 1500 - 1, 0.30, 1e-9)
    assert close(8 + 2 * 60 / (60 + 20), 9.5, 1e-9)
    # 14: BCR, payback (simple 2.75y, discounted ~3.30y), ROI/payout
    assert close(49 / 52, 0.9423, 5e-5) and close(15 / 10, 1.5, 1e-9) and close(20 / 14, 1.4286, 5e-5)
    assert (150000 + 180000 + 200000) == 530000 and close(2 + 150000 / 200000, 2.75, 1e-9)
    cfs = [150000, 180000, 200000, 220000]
    disc = [c * pf(.1, t) for t, c in enumerate(cfs, 1)]
    assert close(-480000 + sum(cfs[:2]), -150000, 1e-6) and close(-480000 + sum(cfs[:3]), 50000, 1e-6)
    assert close(-480000 + sum(disc[:3]), -44613.07, 0.01)
    assert close(3 + (480000 - sum(disc[:3])) / disc[3], 3.30, 0.01)
    assert close(22 / 16, 1.375, 1e-9) and close(21 / 120 * 100, 17.5, 1e-9)
    assert 540000 / 180000 == 3 and 9000000 / 60000000 * 100 == 15
    assert 11000000 - 1500000 == 9500000 and 9200000 - 4400000 == 4800000 and 6000000 / 8 == 750000
    assert (7200000 - 1200000) / 6 == 1000000 and straight_line(6000000, 0, 6)[0] == 1000000
    assert close(book_values_check(8400000, straight_line(8400000, 900000, 7))[4], 4114285.71, 0.01)
    assert [round(d,2) for d in double_declining(5000000, 0, 5)][:2] == [2000000, 1200000]
    assert (120000000 + 20000000) / 35000000 == 4.0
    # 15: bus spread, amounts/book value, defender vs challenger
    assert 50000000 / 10 == 5000000 and 8400000 - 900000 == 7500000 and 8400000 - 3000000 == 5400000
    assert close(700000 + 180000 * pa(.1, 4), 1270575.78, 0.01)
    assert close(2400000 + 90000 * pa(.1, 4) - 300000 * pf(.1, 4), 2480383.85, 0.01)
    assert (7200000 - 1200000) / 6 == 1000000
    # 16: straight line + DDB tables and floor
    assert straight_line(12000000, 2000000, 5)[0] == 2000000
    assert [round(d, 2) for d in double_declining(8500000, 500000, 5)] == [3400000, 2040000, 1224000, 734400, 440640]
    assert double_declining(6000000, 600000, 4) == [3000000, 1500000, 750000, 150000]
    assert double_declining(3000000, 600000, 4) == [1500000, 750000, 150000, 0]
    # 17: SYD (both), units, ACRS, sinking fund
    assert syd(6000000, 600000, 4) == [2160000, 1620000, 1080000, 540000]
    assert [round(d, 2) for d in syd(2500000, 500000, 5)] == [666666.67, 533333.33, 400000.0, 266666.67, 133333.33]
    assert (20000 * 100, 30000 * 100, 25000 * 100) == (2000000, 3000000, 2500000)
    assert (9000 * 0.10, 9000 * 0.18, 9000 * 0.144) == (900.0, 1620.0, 1296.0)
    assert close(2700000 * af(.08, 6), 368051.54, 0.01)
    assert close(3000000 * 5 / 21, 714285.71, 0.01) and 7 * 8 / 2 == 28
    assert (9000000 - 1000000) / 200000 == 40
    # 18: tax saving, after-tax cash flow, timing PVs
    assert 750000 * .35 == 262500 and 200 * .3 == 60
    assert close((200 - 50) * .3, 45, 1e-6) and close(200 * .7 + 50 * .3, 155, 1e-6) and close((200 - 50) * .7 + 50, 155, 1e-6)
    assert close((900 - 520) * .75 + 120 * .25, 315, 1e-9) and close((380 - 120) * .75, 195, 1e-9)
    assert close(75000 * pa(.1, 4), 237740, 1)
    assert close(120000 / 1.1 + 90000 / 1.1**2 + 60000 / 1.1**3 + 30000 / 1.1**4, 249040, 1)
    assert 1800000 * .3 == 540000 and close(70000 * pa(.1, 4), 221890.58, 0.01)
    assert (400 * .8 + 150 * .2) == 350 and (400 - 150) * .8 == 200
    assert (400 - 80) * .75 == 240 and close(70000 * 3.1699, 221893, 1e-6)
    # 19: analogy scaling, expert range
    assert 18000000 * 11 / 6 == 33000000 and (380 + 520) / 2 == 450
    assert 9000000 * 8 / 3 == 24000000 and 250000000 * 1.2 == 300000000


def book_values_check(fc, charges):
    bv, out = fc, [fc]
    for d in charges:
        bv -= d
        out.append(bv)
    return out


# ---------- lesson 10 ----------

def ee10_bracket_creep():
    assert close(1150000 * 1.08, 1242000, 1e-6)
    stacked_bars('ee-10-bracket-creep.svg',
                 'Bracket creep without indexation: income of 1,150,000 naira rises by 8 percent inflation to '
                 '1,242,000 naira, crossing the unchanged tax threshold of 1,200,000 naira, even though dividing '
                 'by 1.08 shows the real income is still exactly 1,150,000 naira',
                 [(('Income', 'before'), [(1150000, PIX, '1,150,000')], None),
                  (('Income', 'after 8%'), [(1242000, ORANGE, '1,242,000')], None)],
                 1400000, '₦', money, hline=(1200000, 'threshold 1,200,000'))


def ee10_indexation():
    assert close(1200000 * 1.08, 1296000, 1e-6)
    bars('ee-10-indexation.svg',
         'Indexation moves the threshold with prices: the threshold of 1,200,000 naira becomes 1,296,000 naira '
         'after 8 percent inflation, safely above the inflated income of 1,242,000 naira, so no bracket creep '
         'occurs and the taxpayer stays in the same bracket as before',
         [(('Threshold', 'before'), 1200000, GREY), (('Threshold', 'indexed'), 1296000, ACCENT),
          (('Income', 'after 8%'), 1242000, ORANGE)],
         1400000, '₦', money)


def ee10_fifo():
    assert (200 * 40 + 50 * 55, 200 * 55 + 50 * 40) == (10750, 13000)
    bars('ee-10-fifo.svg',
         'Profit on selling 250 units at 80 naira each, revenue 20,000 naira, under three cost measures: FIFO '
         'charges the oldest cheap stock for a profit of 9,250 naira, LIFO charges the newest stock for 7,000 '
         'naira, and current replacement cost gives the real profit of 6,250 naira, so FIFO overstates profit '
         'by 3,000 naira of inventory holding gain',
         [(('FIFO', 'profit'), 9250, ORANGE), (('LIFO', 'profit'), 7000, PIX),
          (('Current-cost', 'profit'), 6250, ACCENT)],
         10000, '₦', money)


def ee10_depreciation_tax():
    assert (2000000 * .3, 2800000 * .3) == (600000.0, 840000.0)
    bars('ee-10-depreciation-tax.svg',
         'Yearly depreciation tax saving at 30 percent on an asset bought for 10,000,000 naira: on the historical '
         'cost the allowance is 2,000,000 naira saving 600,000 naira of tax, but on the replacement cost of '
         '14,000,000 naira the allowance would be 2,800,000 naira saving 840,000 naira, so inflation hides '
         '240,000 naira of tax saving a year',
         [(('Historical-cost', 'saving'), 600000, ORANGE), (('Replacement-cost', 'saving'), 840000, ACCENT)],
         950000, '₦', money)


def ee10_fifo_author():
    assert (100 * 10 + 50 * 12, 3000 - 1600, 3000 - 150 * 14) == (1600, 1400, 900)
    bars('ee-10-fifo-author.svg',
         'The lesson FIFO example: buying 100 units at 10, 100 at 12 and 100 at 14 naira and selling 150 at '
         '20 naira, FIFO cost of goods sold is 1,600 naira for a profit of 1,400 naira, while at current '
         'replacement cost of 14 naira the profit is only 900 naira, so 500 naira is an inventory holding gain',
         [(('FIFO', 'profit'), 1400, ORANGE), (('Current-cost', 'profit'), 900, ACCENT)],
         1600, '₦', money)


# ---------- lesson 11 ----------

def timeline_wide(name, title, n, arrows, equiv=None, equiv_year=None, equiv_anchor='middle'):
    """Like timeline(), but same-year arrows are offset 58px so their labels do not collide."""
    W, H = 190 + n * 125, 370
    s = Svg(W, H, title)
    base, left, step = 195, 75, 125
    maxabs = max(abs(a[1]) for a in arrows)
    scale = 100.0 / maxabs
    s.line(left - 35, base, left + n * step + 45, base, width=2)
    for y in range(n + 1):
        x = left + y * step
        s.line(x, base - 5, x, base + 5, width=2)
        s.text(x, base + 24, y, size=12, color='#374151')
    s.text(left + n * step + 62, base + 24, 'year', size=12, color='#374151', anchor='end')
    offsets = {}
    for y, amt, label in arrows:
        up = amt > 0
        k = offsets.get((y, up), 0)
        offsets[(y, up)] = k + 1
        x = left + y * step + k * 58
        h = max(abs(amt) * scale, 22)
        color = PIX if up else TRUE
        arrow(s, x, base, h, up, color)
        s.text(x, base - h - 9 if up else base + h + 20, label, size=12, color=color, weight='bold')
    if equiv is not None:
        ex = left + (equiv_year or 0) * step
        s.text(ex, 48, equiv, size=14, color=DARKORANGE, anchor=equiv_anchor, weight='bold')
    s.save(name, OUT)



def ee11_single_pw():
    assert close(-2500000 + 700000 * pa(.12, 5) + 300000 * pf(.12, 5), 193571.40, 0.01)
    arrows = [(0, -2500000, '−2,500,000')] + [(t, 700000, '+700,000') for t in range(1, 6)] + [(5, 300000, '+300,000')]
    timeline_wide('ee-11-single-pw.svg',
             'Present worth of a single machine at a 12 percent MARR: first cost of 2,500,000 naira at year 0, '
             'net benefits of 700,000 naira at the ends of years 1 to 5, salvage of 300,000 naira at year 5, '
             'giving a present worth of 193,571 naira today, so the project is accepted',
             5, arrows, equiv='PW = 193,571 today', equiv_year=0, equiv_anchor='start')


def ee11_machines_ab():
    two_rows('ee-11-machines-ab.svg',
             'Two mutually exclusive machines over 4 years at 10 percent on one shared naira scale: machine A '
             'costs 3,000,000 naira at year 0 and returns 1,200,000 naira a year, machine B costs 4,200,000 '
             'naira and returns 1,700,000 naira a year; with exact factors their present worths are 803,839 '
             'naira for A and 1,188,771 naira for B, so B is chosen',
             [('Machine A', [(0, -3000000, '−3,000,000'), (1, 1200000, '+1,200,000'), (2, 1200000, '+1,200,000'),
                             (3, 1200000, '+1,200,000'), (4, 1200000, '+1,200,000')]),
              ('Machine B', [(0, -4200000, '−4,200,000'), (1, 1700000, '+1,700,000'), (2, 1700000, '+1,700,000'),
                             (3, 1700000, '+1,700,000'), (4, 1700000, '+1,700,000')])],
             4, 7000000)


def ee11_dump_truck():
    assert close(9000 * pa(.09, 10), 57758.92, 0.01)
    bars('ee-11-dump-truck.svg',
         'Dump truck present worths at 9 percent with exact factors: present worth of benefits 57,759 dollars '
         'against present worth of costs 58,611 dollars, a net present worth of minus 852 dollars, so the truck '
         'is not bought at a yearly benefit of 9,000 dollars; the break-even yearly benefit is 9,133 dollars',
         [(('PV of', 'benefits'), 57759, ACCENT), (('PV of', 'costs'), 58611, TRUE)],
         65000, '$', money)


def ee11_min_benefit():
    assert close((800000 - 100000 * pf(.1, 5)) / pa(.1, 5), 194658.24, 0.01)
    timeline_wide('ee-11-min-benefit.svg',
             'Finding the minimum yearly benefit that makes present worth zero: first cost 800,000 naira, salvage '
             '100,000 naira at year 5, interest 10 percent over 5 years, and the equal yearly benefit A of '
             '194,658 naira found by rearranging the present worth formula to PW equals zero',
             5, [(0, -800000, '−800,000')] + [(1, 194658, 'A')] + [(t, 194658, 'A') for t in range(2, 6)] + [(5, 100000, '+100,000')],
             equiv='A = 194,658 a year', equiv_year=5)


# ---------- lesson 12 ----------

def ee12_aw_ab():
    assert close(-3000000 * ap(.1, 4) + 1200000, 253587.59, 0.01)
    bars('ee-12-aw-ab.svg',
         'Annual worths of machines A and B over 4 years at 10 percent with exact factors: A earns 253,587 '
         'naira a year and B earns 375,022 naira a year, so B is preferred, exactly as present worth ranked them',
         [(('Machine A', 'AW'), 253587, PIX), (('Machine B', 'AW'), 375022, ACCENT)],
         420000, '₦ per year', money)


def ee12_pumps_eac():
    assert close(10000 * ap(.1, 3) + 2000, 6021.15, 0.01)
    bars('ee-12-pumps-eac.svg',
         'Equivalent annual cost of two pumps with different lives at 10 percent: pump X costs 6,021 naira a year '
         'over its 3-year life, pump Y costs 5,174 naira a year over its 6-year life, so Y is cheaper per year '
         'and is chosen',
         [(('Pump X', '3 years'), 6021, ORANGE), (('Pump Y', '6 years'), 5174, ACCENT)],
         6800, '₦ per year', money)


def ee12_lease_buy():
    bf = 5000 * ap(.1, 3) - 1200 * af(.1, 3) + 500
    assert close(bf, 2148.04, 0.01)
    s = Svg(640, 400, 'Lease-or-buy break-even at 10 percent: leasing costs 0.15 dollars per kilometre while '
                      'buying costs 0.04 dollars per kilometre plus a fixed equivalent annual cost of about '
                      '2,148 dollars a year; the lines cross at about 19,528 kilometres a year')
    p = Plot(s, 100, 35, 420, 280, 0, 40000, 0, 6200)
    p.axes(range(0, 40001, 10000), range(0, 6001, 1500), 'kilometres a year', 'equivalent annual cost ($)',
           xfmt=money, yfmt=money)
    p.curve([(x, 0.15 * x) for x in (0, 40000)], ORANGE)
    p.curve([(x, 0.04 * x + bf) for x in (0, 40000)], PIX)
    x0 = bf / 0.11
    p.dot(x0, 0.15 * x0, TRUE, 6)
    px, py = p.P(x0, 0.15 * x0)
    s.text(px - 10, py - 14, 'break-even 19,528 km', size=12, color=TRUE, anchor='end', weight='bold')
    s.text(*p.P(30000, 0.15 * 30000 + 250), 'lease 0.15x', size=12, color=DARKORANGE, weight='bold')
    s.text(*p.P(30000, 0.04 * 30000 + bf - 350), 'buy 0.04x + 2,148', size=12, color=PIX, weight='bold')
    s.save('ee-12-lease-buy.svg', OUT)


def ee12_fresh_aw():
    assert close(-4000000 * ap(.1, 6) + 900000 + 400000 * af(.1, 6), 33413.43, 0.01)
    arrows = [(0, -4000000, '−4,000,000')] + [(t, 900000, '+900,000') for t in range(1, 7)] + [(6, 400000, '+400,000')]
    timeline_wide('ee-12-fresh-aw.svg',
             'Annual worth built straight from the cash flows: first cost 4,000,000 naira, yearly net benefit '
             '900,000 naira for 6 years and salvage 400,000 naira at year 6 at 10 percent give an annual worth '
             'of 33,413 naira a year, a small positive yearly profit',
             6, arrows, equiv='AW = 33,413 a year', equiv_year=0, equiv_anchor='start')


def ee12_fw_b():
    assert close((-4200000 + 1700000 * pa(.1, 4)) * fp(.1, 4), 1740480, 0.5)
    timeline('ee-12-fw-b.svg',
             'Future worth of machine B at the end of year 4: its present worth of 1,188,771 naira grown forward '
             'at 10 percent for 4 years is a future worth of 1,740,480 naira, the same decision as present '
             'worth and annual worth seen from the end of the project',
             4, [(0, -4200000, '−4,200,000')] + [(t, 1700000, '+1,700,000') for t in range(1, 5)],
             equiv='FW = 1,740,480 at year 4', equiv_year=4)


def ee12_textbook_pw():
    arrows = [(0, -40000, '−40,000')] + [(t, 10000, '+10,000') for t in range(1, 11)] + [(10, 5000, '+5,000')]
    timeline_wide('ee-12-textbook-pw.svg',
                  'Textbook machine over 10 years at 15 percent: first cost 40,000 at year 0, yearly benefit '
                  '10,000 at the ends of years 1 to 10 and salvage 5,000 at year 10; its present worth is '
                  '11,424 with exact factors 11,424, and spreading that present worth over 10 years gives an '
                  'annual worth of about 2,276 a year',
                  10, arrows, equiv='PW = 11,424 today', equiv_year=0, equiv_anchor='start')


# ---------- lesson 13 ----------

def ee13_pw_interp():
    from engineering_economics import npv
    f = [-2000, 900, 900, 900]
    p15, p17 = npv(.15, f), npv(.17, f)
    assert close(p15, 54.90, 0.01) and close(p17, -11.37, 0.01)
    s = Svg(640, 400, 'Present worth of investing 2,000 naira to receive 900 naira a year for 3 years: at 15 '
                      'percent the present worth is plus 54.90 naira and at 17 percent it is minus 11.37 naira, '
                      'so the straight line between the two trial points crosses zero at about 16.66 percent, '
                      'the interpolated internal rate of return')
    p = Plot(s, 100, 35, 430, 280, 12, 20, -120, 120)
    p.axes(range(12, 21, 2), range(-100, 101, 50), 'discount rate (%)', 'present worth (₦)', xfmt=lambda v: f'{v}%')
    p.curve([(12, npv(.12, f)), (15, p15), (16.66, 0), (17, p17), (20, npv(.20, f))], PIX)
    p.curve([(15, p15), (17, p17)], ORANGE, width=4)
    for x, y in ((15, p15), (17, p17)):
        p.dot(x, y, ACCENT, 6)
    p.dot(16.66, 0, TRUE, 6)
    x1, y1 = p.P(15, p15)
    s.text(x1, y1 - 14, '15%: +54.90', size=12, color=ACCENT, weight='bold')
    x2, y2 = p.P(17, p17)
    s.text(x2 + 8, y2 - 16, '17%: −11.37', size=12, color=ACCENT, anchor='start', weight='bold')
    x3, y3 = p.P(16.66, 0)
    s.text(x3 - 8, y3 + 34, 'IRR ≈ 16.66%', size=13, color=TRUE, anchor='end', weight='bold')
    s.save('ee-13-pw-interp.svg', OUT)


def ee13_incremental_bars():
    assert close(1300 / 1.1 - 1000, 181.82, 0.01)
    bars('ee-13-incremental-bars.svg',
         'Present worths at a 10 percent MARR for two one-year projects: project A, costing 1,000 naira and '
         'returning 1,300 naira, has a present worth of 182 naira, while project B, costing 2,000 naira and '
         'returning 2,500 naira, has a present worth of 273 naira, so B adds more money despite its lower '
         'percentage return',
         [(('Project A', 'PW'), 182, PIX), (('Project B', 'PW'), 273, ACCENT)],
         320, '₦', money)


# ---------- lesson 14 ----------

def ee14_bcr_road():
    bars('ee-14-bcr-road.svg',
         'Benefit-cost ratio of a road project: present value of benefits 18 billion naira against present '
         'value of costs 12 billion naira, a ratio of 1.5, so every naira spent returns 1.50 naira of benefit '
         'and the project is accepted',
         [(('PV of', 'benefits'), 18, ACCENT), (('PV of', 'costs'), 12, TRUE)],
         21, '₦ billion', lambda v: f'{v:.0f}')


def ee14_bcr_cap():
    assert close(49 / 52, 0.9423, 5e-5)
    bars('ee-14-bcr-cap.svg',
         'A capitalized public project that fails the benefit-cost test: capitalized benefits of 49 million '
         'dollars against capitalized costs of 52 million dollars, being 40 million first cost plus 12 million '
         'capitalized perpetual annual cost, a benefit-cost ratio of 0.94 and a net of minus 3 million dollars',
         [(('Capitalized', 'benefits'), 49, ACCENT), (('Capitalized', 'costs'), 52, TRUE)],
         60, '$ million', lambda v: f'{v:.0f}')


def ee14_bcr_mutex():
    bars('ee-14-bcr-mutex.svg',
         'Two mutually exclusive projects and the extra step between them: A has a benefit-cost ratio of 1.50, '
         'B has 1.43, but the incremental step from A to B brings 5 more benefit for 4 more cost, an '
         'incremental ratio of 1.25 above 1, so the extra spending adds value when money is not limited',
         [(('A', 'BCR'), 1.5, PIX), (('B', 'BCR'), 1.43, GREY), (('Incremental', 'A to B'), 1.25, ACCENT)],
         1.75, 'ratio', lambda v: f'{v:.2f}'.rstrip('0').rstrip('.') if v else '0')


def ee14_payback():
    cfs = [150000, 180000, 200000, 220000]
    disc = [c * pf(.1, t) for t, c in enumerate(cfs, 1)]
    assert close(-480000 + sum(disc[:3]), -44613.07, 0.01)
    s = Svg(660, 420, 'Cumulative cash flow for a 480,000 naira machine bringing in 150,000, 180,000, 200,000 '
                      'and 220,000 naira over 4 years: undiscounted, the cumulative line crosses zero at 2.75 '
                      'years, the simple payback; discounted at 10 percent it crosses at about 3.30 years, the '
                      'discounted payback')
    p = Plot(s, 110, 35, 420, 290, 0, 4, -500000, 300000)
    p.axes(range(0, 5), range(-400000, 300001, 200000), 'year', 'cumulative cash flow (₦)', yfmt=money)
    p.curve([(t, -480000 + sum(cfs[:t])) for t in range(5)], PIX)
    p.curve([(t, -480000 + sum(disc[:t])) for t in range(5)], ORANGE)
    p.dot(2.75, 0, PIX, 6)
    p.dot(3.30, 0, TRUE, 6)
    s.text(*p.P(2.75, 65000), 'simple 2.75 years', size=12, color=PIX, anchor='end', weight='bold')
    s.text(*p.P(3.30, -65000), 'discounted 3.30 years', size=12, color=TRUE, anchor='start', weight='bold')
    s.text(*p.P(0.7, -480000 + 150000 + 60000), 'undiscounted', size=12, color=PIX, weight='bold')
    s.text(*p.P(1.2, -480000 + sum(disc[:1]) - 70000), 'discounted at 10%', size=12, color=DARKORANGE, weight='bold')
    s.save('ee-14-payback.svg', OUT)


def ee14_roi():
    assert close(21 / 120 * 100, 17.5, 1e-9) and (120.0 + 20.0) / 35.0 == 4.0
    bars('ee-14-roi.svg',
         'Return on investment and payout time for a plant with fixed capital 120 million naira and start-up '
         'cost 20 million naira: annual profit of 21 million naira is a return on investment of 17.5 percent, '
         'and with annual cash flow of 35 million naira the payout time is 140 divided by 35, four years',
         [(('Fixed +', 'start-up'), 140, GREY), (('Annual', 'profit'), 21, ORANGE), (('Annual', 'cash flow'), 35, ACCENT)],
         160, '₦ million', lambda v: f'{v:.0f}')


# ---------- lesson 15 ----------

def ee15_bus_spread():
    s = Svg(660, 420, 'Book value of a 50 million naira bus over 10 years two ways: charging the whole cost to '
                      'year 1 drops the book value to zero at once, while spreading 5 million naira a year '
                      'brings it down in a straight line to zero at year 10')
    p = Plot(s, 105, 35, 430, 290, 0, 10, 0, 55)
    p.axes(range(0, 11, 2), range(0, 51, 10), 'year', 'book value (₦ million)', yfmt=lambda v: f'{v:.0f}')
    p.curve([(0, 50), (1, 0), (10, 0)], TRUE, dash='6 4')
    p.curve([(t, 50 - 5 * t) for t in range(11)], PIX)
    p.dot(0, 50, INK, 5)
    s.text(*p.P(1.7, 5), 'all in year 1', size=12, color=TRUE, weight='bold')
    s.text(*p.P(6, 27), 'spread: 5m a year', size=12, color=PIX, weight='bold')
    s.save('ee-15-bus-spread.svg', OUT)


def ee15_amounts_bv():
    assert 8400000 - 900000 == 7500000 and 8400000 - 3000000 == 5400000
    bars('ee-15-amounts-bv.svg',
         'Three amounts for a machine with first cost 8,400,000 naira and salvage value 900,000 naira: the '
         'depreciable amount is 7,500,000 naira, and after 3,000,000 naira of depreciation has been charged '
         'the book value stands at 5,400,000 naira',
         [(('First', 'cost'), 8400000, GREY), (('Depreciable', 'amount'), 7500000, PIX),
          (('Book value', 'now'), 5400000, ACCENT)],
         9500000, '₦', money)


def ee15_defender():
    assert close(700000 + 180000 * pa(.1, 4), 1270575.78, 0.01)
    bars('ee-15-defender.svg',
         'Present worth of future costs at 10 percent over 4 years: keeping the defender machine, with a '
         '700,000 naira overhaul now and 180,000 naira a year to run, costs 1,270,576 naira in present worth, '
         'while the challenger at 2,400,000 naira plus 90,000 naira a year less its salvage costs 2,480,384 '
         'naira, so the defender is kept',
         [(('Defender', 'future cost'), 1270576, ACCENT), (('Challenger', 'future cost'), 2480384, TRUE)],
         2800000, '₦ (present worth)', money)


# ---------- lesson 16 ----------

def ee16_sl_bv():
    from engineering_economics import straight_line
    bvs = book_values_check(12000000, straight_line(12000000, 2000000, 5))
    assert bvs == [12000000, 10000000, 8000000, 6000000, 4000000, 2000000]
    s = Svg(640, 400, 'Straight line book value of a 12 million naira asset with salvage value 2 million naira '
                      'over 5 years: depreciation of 2 million naira a year brings the book value down in equal '
                      'steps from 12 million to exactly the 2 million salvage value')
    p = Plot(s, 110, 35, 420, 280, 0, 5, 0, 13)
    p.axes(range(0, 6), range(0, 13, 2), 'year', 'book value (₦ million)', yfmt=lambda v: f'{v:.0f}')
    p.curve([(t, b / 1e6) for t, b in enumerate(bvs)], PIX)
    for t, b in enumerate(bvs):
        p.dot(t, b / 1e6, PIX, 4)
    xs, ys = p.P(5, 2)
    s.line(p.left, ys, p.left + p.w, ys, color=GREY, width=1.2, dash='5 4')
    s.text(p.left + 8, ys - 7, 'salvage value 2m', size=11, color=GREY, anchor='start', weight='bold')
    s.save('ee-16-sl-bv.svg', OUT)


def ee16_ddb_charges():
    from engineering_economics import double_declining
    ch = double_declining(8500000, 500000, 5)
    assert [round(d, 2) for d in ch] == [3400000, 2040000, 1224000, 734400, 440640]
    bars('ee-16-ddb-charges.svg',
         'Double declining balance charges at k equals 0.4 on an asset costing 8,500,000 naira: charges of '
         '3,400,000, 2,040,000, 1,224,000, 734,400 and 440,640 naira over 5 years, falling each year as the '
         'rate is applied to the shrinking book value',
         [((f'Year {t}',), c, PIX) for t, c in enumerate(ch, 1)],
         3800000, '₦', money)


def ee16_floor_charges():
    from engineering_economics import double_declining
    ch = double_declining(6000000, 600000, 4)
    assert ch == [3000000, 1500000, 750000, 150000]
    bars('ee-16-floor-charges.svg',
         'Double declining balance at k equals 0.5 on a 6,000,000 naira generator with salvage value 600,000 '
         'naira: charges of 3,000,000, 1,500,000 and 750,000 naira, then in year 4 only 150,000 naira instead '
         'of the formula 375,000 naira, because the book value must not fall below the salvage floor',
         [((f'Year {t}',), c, PIX if t < 4 else ORANGE) for t, c in enumerate(ch, 1)],
         3400000, '₦', money)


# ---------- lesson 17 ----------

def ee17_syd_charges():
    from engineering_economics import syd
    ch = syd(6000000, 600000, 4)
    assert ch == [2160000, 1620000, 1080000, 540000]
    bars('ee-17-syd-charges.svg',
         'Sum-of-the-years digits charges on a 6,000,000 naira generator with salvage 600,000 naira over 4 '
         'years: fractions 4/10, 3/10, 2/10 and 1/10 of the 5,400,000 naira depreciable amount give charges '
         'of 2,160,000, 1,620,000, 1,080,000 and 540,000 naira',
         [((f'Year {t}',), c, PIX) for t, c in enumerate(ch, 1)],
         2400000, '₦', money)


def ee17_syd_fresh():
    from engineering_economics import syd
    ch = syd(2500000, 500000, 5)
    assert [round(d, 2) for d in ch] == [666666.67, 533333.33, 400000.0, 266666.67, 133333.33]
    bars('ee-17-syd-fresh.svg',
         'Sum-of-the-years digits on a 2,500,000 naira asset with salvage 500,000 naira over 5 years: the '
         'digits sum to 15, so charges are 5/15, 4/15, 3/15, 2/15 and 1/15 of 2,000,000 naira, namely '
         '666,667, 533,333, 400,000, 266,667 and 133,333 naira',
         [((f'Year {t}',), c, PIX) for t, c in enumerate(ch, 1)],
         750000, '₦', money)


def ee17_units():
    outs = [(20000, 2000000), (30000, 3000000), (25000, 2500000)]
    bars('ee-17-units.svg',
         'Units-of-production depreciation on a 15,000,000 naira machine at 100 naira per unit: output of '
         '20,000 units charges 2,000,000 naira in year 1, 30,000 units charges 3,000,000 naira in year 2 and '
         '25,000 units charges 2,500,000 naira in year 3, following use rather than time',
         [((f'Year {t}', f'{u:,} units'), c, PIX) for t, (u, c) in enumerate(outs, 1)],
         3400000, '₦', money)


def ee17_sinking():
    assert close(2700000 * af(.08, 6), 368051.54, 0.01)
    arrows = [(t, -368052, '−368,052') for t in range(1, 7)] + [(6, 2700000, '+2,700,000')]
    timeline('ee-17-sinking.svg',
             'Sinking-fund depreciation on an asset with depreciable amount 2,700,000 naira over 6 years at '
             '8 percent: a yearly charge of 368,052 naira, deposited at 8 percent, builds up to exactly '
             '2,700,000 naira by the end of year 6',
             6, arrows, equiv='builds to 2,700,000 at year 6', equiv_year=6)


# ---------- lesson 18 ----------

def ee18_tax_saving():
    assert 750000 * .35 == 262500
    bars('ee-18-tax-saving.svg',
         'Tax saving from one year of depreciation: a charge of 750,000 naira deducted before tax at a 35 '
         'percent tax rate saves 262,500 naira of tax, real cash that stays in the firm even though the '
         'depreciation itself is not a cash outflow',
         [(('Depreciation', 'charge'), 750000, GREY), (('Tax saved', 'at 35%'), 262500, ACCENT)],
         850000, '₦', money)


def ee18_aftertax():
    assert close((200 - 50) * .3, 45, 1e-6) and close(200 * .7 + 50 * .3, 155, 1e-6) and close((200 - 50) * .7 + 50, 155, 1e-6)
    bars('ee-18-aftertax.svg',
         'One year of after-tax cash flow in the lesson example units: gross profit 200 after sales 500 less '
         'expenses 300, taxable profit 150 after depreciation 50, tax 45, net profit 105, and cash flow 155 '
         'after adding depreciation back, which also equals 200 times 0.7 plus 50 times 0.3',
         [(('Gross', 'profit'), 200, PIX), (('Taxable', 'profit'), 150, GREY), (('Net', 'profit'), 105, ORANGE),
          (('Cash', 'flow'), 155, ACCENT)],
         230, '₦ (example units)', money)


def ee18_fresh_cf():
    assert close((900 - 520) * .75 + 120 * .25, 315, 1e-9)
    bars('ee-18-fresh-cf.svg',
         'A fresh after-tax cash flow year: sales 900 less expenses 520 give gross profit 380, depreciation '
         '120 at a 25 percent tax rate gives net profit 195, and adding depreciation back gives a cash flow '
         'of 315, matching 380 times 0.75 plus 120 times 0.25',
         [(('Gross', 'profit'), 380, PIX), (('Net', 'profit'), 195, ORANGE), (('Cash', 'flow'), 315, ACCENT)],
         430, '₦ (example units)', money)


def ee18_timing():
    sl = [75000] * 4
    syds = [120000, 90000, 60000, 30000]
    s = Svg(660, 410, 'Yearly tax savings at 30 percent on a 1,000,000 naira asset over 4 years: straight line '
                      'saves a flat 75,000 naira a year, while sum-of-the-years digits saves 120,000, 90,000, '
                      '60,000 and 30,000 naira; both total 300,000 naira, but the earlier SYD savings are '
                      'worth 249,040 naira today against 237,740 naira for straight line at 10 percent')
    left, baseline, hgt = 95, 320, 250
    span = 660 - left - 50
    slot = span / 4
    for tick in range(5):
        v = 150000 * tick / 4  # noqa: F841 (grid labels drawn below with fmt)
        y = baseline - hgt * tick / 4
        s.line(left, y, left + span, y, color=GRID, width=0.8)
        s.text(left - 7, y + 4, money(v), size=11, color='#374151', anchor='end')
    s.line(left, baseline, left + span, baseline, width=1.8)
    for t in range(4):
        cx = left + slot * t + slot / 2
        for k, (v, color) in enumerate([(sl[t], PIX), (syds[t], ORANGE)]):
            x = cx - 52 + k * 40
            h = v / 150000 * hgt
            s.rect(x, baseline - h, 32, h, color, opacity=0.9)
            s.text(x + 16, baseline - h - 7, money(v), size=10, weight='bold')
        s.text(cx, baseline + 20, f'Year {t + 1}', size=11, color='#374151')
    for k, (lab, color) in enumerate([('Straight line', PIX), ('SYD', ORANGE)]):
        y = 60 + k * 24
        s.line(400, y - 4, 425, y - 4, color=color, width=4)
        s.text(431, y, lab, size=12, anchor='start', weight='bold')
    s.text(400, 118, 'PV: SL 237,740 · SYD 249,040', size=12, color=INK, anchor='start', weight='bold')
    s.save('ee-18-timing.svg', OUT)


# ---------- lesson 19 ----------

def ee19_flowchart():
    src = (f'digraph {{ bgcolor="white"; pad=0.25; rankdir=TB; nodesep=0.3; ranksep=0.35;\n'
           f'node [fontname="{FONT}", fontsize=13, shape=box, style="rounded,filled", fillcolor="#dbeafe", '
           f'color="{INK}", penwidth=1.2];\n'
           f'n0 [label="Project stage?\\nData available?\\nAccuracy needed?", width=3];\n'
           f'n1 [label="Idea stage, little data:\\nEXPERT JUDGEMENT (A1)", fillcolor="#fee2e2"];\n'
           f'n2 [label="A similar project was built:\\nANALOGY ESTIMATION (A2)", fillcolor="#fef3c7"];\n'
           f'n3 [label="Design and data are detailed:\\nFORMULA + DETAILED METHODS (lessons 20-21)", fillcolor="#dcfce7"];\n'
           f'n0 -> n1; n0 -> n2; n0 -> n3;\n}}')
    save_dot(src, 'ee-19-technique-choice.svg',
             'Choosing a cost estimation technique from three questions: at the idea stage with little data use '
             'expert judgement, when a similar project was already built use analogy estimation, and when the '
             'design and data are detailed use the formula and detailed methods of the next lessons', OUT)


def ee19_analogy():
    assert 18000000 * 11 / 6 == 33000000
    bars('ee-19-analogy.svg',
         'Analogy estimation of a road: a similar completed 6 kilometre road cost 18,000,000 naira, so scaling '
         'by the adjustment factor 11 over 6 estimates the new 11 kilometre road at 33,000,000 naira',
         [(('Built road', '6 km'), 18000000, PIX), (('New road', '11 km est.'), 33000000, ACCENT)],
         37000000, '₦', money)


def ee19_experts():
    assert (380 + 520) / 2 == 450
    bars('ee-19-experts.svg',
         'Three experts estimate the same water treatment plant at 380, 450 and 520 million naira: the middle '
         'judgement of 450 million naira, also the midpoint of the range 380 to 520, is the working estimate, '
         'while the spread itself warns how unsure the idea stage is',
         [(('Expert 1',), 380, GREY), (('Expert 2',), 450, PIX), (('Expert 3',), 520, GREY)],
         580, '₦ million', lambda v: f'{v:.0f}')


if __name__ == '__main__':
    check_sweep_numbers_10_19()
    ee10_bracket_creep()
    ee10_indexation()
    ee10_fifo()
    ee10_fifo_author()
    ee10_depreciation_tax()
    ee11_single_pw()
    ee11_machines_ab()
    ee11_dump_truck()
    ee11_min_benefit()
    ee12_aw_ab()
    ee12_pumps_eac()
    ee12_lease_buy()
    ee12_fresh_aw()
    ee12_fw_b()
    ee12_textbook_pw()
    ee13_pw_interp()
    ee13_incremental_bars()
    ee14_bcr_road()
    ee14_bcr_cap()
    ee14_bcr_mutex()
    ee14_payback()
    ee14_roi()
    ee15_bus_spread()
    ee15_amounts_bv()
    ee15_defender()
    ee16_sl_bv()
    ee16_ddb_charges()
    ee16_floor_charges()
    ee17_syd_charges()
    ee17_syd_fresh()
    ee17_units()
    ee17_sinking()
    ee18_tax_saving()
    ee18_aftertax()
    ee18_fresh_cf()
    ee18_timing()
    ee19_flowchart()
    ee19_analogy()
    ee19_experts()


# ---------- wave 4 (lessons 20-29), appended; existing functions unchanged ----------

def check_sweep_numbers_20_29():
    from engineering_economics import mean_sd
    # 20: parametric, capacity, detailed, index
    assert close(500 * 16 ** 0.6, 2639, 0.5) and close(185 * 25 ** 0.72, 1877.97, 0.01)
    assert close(120 * 2 ** 0.6, 182, 0.5) and close(450 * (120 / 300) ** 0.65, 248.06, 0.01)
    assert 260 + 75 + 48 + 17 + 10 == 410 and 120 + 40 + 30 + 10 == 200
    assert 310 + 85 + 52 + 14 + 9 == 470
    assert close(240 * 315 / 175, 432, 1e-9) and close(420 * 30 ** 0.55, 2726.88, 0.01)
    assert close(96 * 2 ** 0.7, 155.95, 0.01) and close(65 * 196 / 140, 91, 1e-9)
    # 21: learning curve
    b80 = math.log(.8) / math.log(2)
    assert [round(100 * x ** b80, 1) for x in (1, 2, 4, 8)] == [100, 80, 64, 51.2]
    assert close(100 * 10 ** b80, 47.7, 0.05)
    assert [round(400 * .85 ** k, 2) for k in range(5)] == [400, 340, 289, 245.65, 208.8]
    assert close(400 * 10 ** (math.log(.85) / math.log(2)), 233.13, 0.01)
    assert close(85 + 12 + 6.5 + 3.8, 107.3, 1e-9) and close((12 + 6.5 + 3.8) / 85 * 100, 26.24, 0.01)
    assert close(90 * .8 ** 5, 29.49, 0.01)
    assert close(300 * .85 ** 3, 184.24, 0.01) and close(120 * 10 ** b80, 57.18, 0.01)
    # 22: diesel effect PW impact
    assert close(800000 * pa(.1, 5), 3032629.42, 0.01)
    assert close(500000 * 3.1699, 1584950, 1e-6)
    # 23: EV / sigma / CV (mean_sd returns (mean, sd))
    assert mean_sd([100, 1000], [.4, .6])[0] == 640
    assert close(mean_sd([100, 1000], [.4, .6])[1], 440.91, 0.01)
    assert mean_sd([-10, 10], [.5, .5]) == (0, 10) and mean_sd([-1000, 1000], [.5, .5]) == (0, 1000)
    m, sd = mean_sd([-50, 120, 300], [.3, .5, .2])
    assert (m, round(sd, 2)) == (105, 122.17)
    assert close(30000 / 100000, 0.30, 1e-9) and close(40000 / 150000, 0.2667, 5e-5)
    assert 75000 / 250000 == 0.3
    assert close(.2 * -30 + .5 * 60 + .3 * 150, 69, 1e-9) and mean_sd([-20, 60], [.5, .5]) == (20, 40)
    # 24: payoff rules on the pricing table + WP minis
    P = [.35, .5, .15]
    assert close(mean_sd([25, 15, -10], P)[0], 14.75, 1e-9) and close(mean_sd([25, 15, -10], P)[1], 11.34, 0.01)
    assert close(mean_sd([15, 20, -5], P)[0], 14.5, 1e-9) and close(mean_sd([15, 20, -5], P)[1], 8.5, 1e-9)
    eq = [1 / 3] * 3
    assert close(mean_sd([25, 15, -10], eq)[1], 14.72, 0.01) and close(mean_sd([15, 20, -5], eq)[1], 10.80, 0.01)
    assert close((30 - 5 + 10) / 3, 11.67, 0.01) and .4 * 50 + .6 * -20 == 8
    assert max(20 - 20, 10 - 0) == 10 and max(20 - 12, 10 - 10) == 8
    # 25: sensitivity (benefit table, switching, worst case) + WP given-factor arithmetic
    assert [round(-100 + a * pa(.1, 5), 2) for a in (24, 30, 36)] == [-9.02, 13.72, 36.47]
    assert close(100 / pa(.1, 5), 26.38, 0.005) and close((30 - 100 / pa(.1, 5)) / 30 * 100, 12.07, 0.01)
    assert close(30 * pa(.1, 5), 113.72, 0.005) and close(-110 + 24 * pa(.12, 5), -23.49, 0.01)
    assert close(-80 + 25 * 3.7908, 14.77, 1e-9) and close(80 / 3.7908, 21.10, 0.01)
    assert close((25 - 80 / 3.7908) / 25 * 100, 15.59, 0.01)
    # 26: contribution/BEP/target/MOS + WP arithmetic
    assert (50 - 30, 40000 / 20, 40000 / .4, (40000 + 10000) / 20) == (20, 2000, 100000, 2500)
    assert close(55000 / 27, 2037.04, 0.01) and math.ceil(55000 / 27) == 2038
    assert (120 - 75, 90000 / 45, (90000 + 45000) / 45) == (45, 2000, 3000)
    assert close((300000 - 240000) / 300000 * 100, 20, 1e-9)
    # 27: lecture exercise sorting, two options, DOL + WP
    assert (12 + 35 + 40 + 2, 129 - 89, 160000 - 2 * 10000, 120000 + 140000 + 80000) == (89, 40, 140000, 340000)
    assert (340000 / 40, (340000 + 40000) / 40, 9500 * 129, 10000 - 8500) == (8500, 9500, 1225500, 1500)
    assert close((15000 - 1000) / (1.5 - 0.5), 14000, 1e-9)
    assert close(400000 / 60000, 6.67, 0.005) and (11000 * 40 - 340000, 9000 * 40 - 340000) == (100000, 20000)
    assert close((20000 - 8000) / (2 - 0.8), 10000, 1e-6) and 300000 / 75000 == 4 and 50000 * 1.4 == 70000
    # 28: mixes (lecture examples) + WP redesigned to divide cleanly
    assert close(5 * 4.06 + 10.50, 30.80, 1e-9) and math.ceil(36000 / 30.8) == 1169
    assert (5845 * 7 + 1169 * 15) == 58450 and close(36000 / (30.8 / 50), 58442, 0.5)
    assert close(5 * 4.20 + 6 * 9.80, 79.8, 1e-9) and close(43890 / 79.8, 550, 1e-9) and (2750 * 8 + 3300 * 14, 74400 - 68200) == (68200, 6200)
    assert (2 * 6 + 3 + 3 * 6, (80000 + 52000) / 33, 8000 * 22 + 4000 * 15 + 12000 * 19) == (33, 4000, 464000)
    assert close(21000 / 58000, 0.36207, 5e-6) and close(10000 / (21000 / 58000), 27619.05, 0.01)
    assert (2 * 5 + 3 * 7, 62000 / 31, (62000 + 31000) / 31) == (31, 2000, 3000)
    # 29: market aggregation
    assert [4 + 6 + 2 + 8, 3 + 5 + 2 + 6, 2 + 4 + 2 + 4, 1 + 3 + 2 + 2] == [20, 16, 12, 8]
    assert [1+2+2+3, 2+3+2+5, 3+4+2+7, 4+5+2+9] == [8, 12, 16, 20]
    assert 5 + 9 + 11 + 3 == 28 and 42 - 30 == 12
    assert [6, 9, 12, 15, 18] == [3 * q for q in (2, 3, 4, 5, 6)]


# ---------- lesson 20 ----------

def ee20_param_curve():
    assert close(500 * 16 ** 0.6, 2639, 0.5)
    s = Svg(640, 400, 'Parametric cost curve C equals 500 X to the power 0.6: cost rises with the parameter X but '
                      'ever more slowly, reaching 2,639 at X equals 16 and about 5,278 at X equals 32, because '
                      'the exponent 0.6 is below 1')
    p = Plot(s, 100, 35, 420, 280, 0, 32, 0, 5500)
    p.axes(range(0, 33, 8), range(0, 5001, 1000), 'parameter X', 'cost C', yfmt=money)
    p.curve([(x, 500 * x ** 0.6) for x in range(1, 33)], PIX)
    p.dot(16, 500 * 16 ** 0.6, ACCENT, 6)
    x, y = p.P(16, 500 * 16 ** 0.6)
    s.text(x + 10, y - 12, 'X=16: C=2,639', size=12, color=ACCENT, anchor='start', weight='bold')
    s.text(*p.P(24, 500 * 24 ** 0.6 + 700), 'bends over: exponent < 1', size=12, color=PIX, weight='bold')
    s.save('ee-20-param-curve.svg', OUT)


def ee20_capacity_bars():
    assert close(120 * 2 ** 0.6, 182, 0.5)
    bars('ee-20-capacity-bars.svg',
         'Capacity factoring with exponent 0.6: a 100 MW plant costs 120 billion naira and a 200 MW plant is '
         'estimated at 182 billion naira, so doubling capacity multiplies cost by only about 1.52, the '
         'economies-of-scale effect',
         [(('100 MW',), 120, PIX), (('200 MW', 'est.'), 182, ACCENT)],
         200, '₦ billion', lambda v: f'{v:.0f}')


def ee20_detailed():
    assert 260 + 75 + 48 + 17 + 10 == 410
    stacked_bars('ee-20-detailed.svg',
                 'A detailed bottom-up estimate totalling 410 million naira: equipment 260, installation 75, '
                 'labour 48, utilities 17 and testing 10, each component costed separately and added up',
                 [(('Total', 'estimate'), [(260, PIX, '260'), (75, ORANGE, '75'), (48, ACCENT, '48'),
                                           (17, '#7c3aed', ''), (10, GREY, '')], '410')],
                 460, '₦ million', money)


def ee20_index():
    assert close(240 * 315 / 175, 432, 1e-9)
    bars('ee-20-index.svg',
         'Adjusting an old cost by a cost index: a project costing 240 million naira when the index was 175 '
         'costs 432 million naira when the index is 315, the old cost scaled by the ratio 315 over 175',
         [(('Old cost', 'index 175'), 240, GREY), (('New cost', 'index 315'), 432, ACCENT)],
         480, '₦ million', money)


# ---------- lesson 21 ----------

def ee21_curve():
    b = math.log(.8) / math.log(2)
    assert [round(100 * x ** b, 1) for x in (1, 2, 4, 8)] == [100, 80, 64, 51.2]
    s = Svg(640, 400, 'Learning curve on an 80 percent rate with first unit 100 hours: hours per unit fall to '
                      '80 at unit 2, 64 at unit 4 and 51.2 at unit 8, following Y equals 100 X to the power '
                      'minus 0.322, flattening as cumulative output grows')
    p = Plot(s, 100, 35, 420, 280, 1, 16, 40, 110)
    p.axes(range(1, 17, 3), range(40, 111, 20), 'cumulative units built', 'hours per unit')
    p.curve([(x / 2, 100 * (x / 2) ** b) for x in range(2, 33)], PIX)
    for x in (1, 2, 4, 8, 16):
        p.dot(x, 100 * x ** b, ACCENT, 5)
    s.text(*p.P(10, 100 * 10 ** b + 6), 'unit 10: about 47.7 hours', size=12, color=ACCENT, weight='bold')
    s.save('ee-21-curve.svg', OUT)


def ee21_doubles85():
    vals = [400 * .85 ** k for k in range(5)]
    assert [round(v, 2) for v in vals] == [400, 340, 289, 245.65, 208.8]
    bars('ee-21-doubles85.svg',
         'An 85 percent learning curve with first unit 400 hours: hours fall to 340 at unit 2, 289 at unit 4, '
         '245.65 at unit 8 and 208.80 at unit 16, each doubling of cumulative output cutting hours to 85 '
         'percent of what they were',
         [((f'Unit {u}',), v, PIX) for u, v in zip((1, 2, 4, 8, 16), vals)],
         440, 'hours per unit', lambda v: f'{v:.0f}')


def ee21_scope():
    assert close(85 + 12 + 6.5 + 3.8, 107.3, 1e-9)
    stacked_bars('ee-21-scope.svg',
                 'Scope creep on a bungalow budget: the estimated 85 million naira house grows by a boys '
                 'quarters at 12 million, a bigger kitchen at 6.5 million and a borehole at 3.8 million, '
                 'reaching 107.3 million naira, a 26.2 percent overrun from additions nobody estimated',
                 [(('Final', 'cost'), [(85, PIX, '85'), (12, ORANGE, '12'), (6.5, TRUE, '6.5'),
                                       (3.8, '#7c3aed', '3.8')], '107.3')],
                 120, '₦ million', lambda v: f'{v:.0f}')


# ---------- lesson 22 ----------

def ee22_decision_lanes():
    src = (f'digraph {{ bgcolor="white"; pad=0.25; rankdir=TB; nodesep=0.3; ranksep=0.35;\n'
           f'node [fontname="{FONT}", fontsize=13, shape=box, style="rounded,filled", fillcolor="#dbeafe", '
           f'color="{INK}", penwidth=1.2, width=3.0];\n'
           f'n0 [label="Are the outcomes known?", shape=diamond, fillcolor="#dcfce7"];\n'
           f'n1 [label="CERTAINTY\\nrare: just compare the known outcomes"];\n'
           f'n2 [label="Can probabilities be estimated from data?\\n(no history, new situation)", shape=diamond, fillcolor="#fef3c7"];\n'
           f'n3 [label="RISK\\nexpected value, standard deviation (lesson 23)"];\n'
           f'n4 [label="UNCERTAINTY\\npartial ignorance: assign subjective probabilities, treat as risk\\ncomplete ignorance: Laplace, Wald, maximax, Savage, Hurwicz (lesson 24)", fillcolor="#fee2e2"];\n'
           f'n0 -> n1 [label="yes"]; n0 -> n2 [label="no"];\n'
           f'n2 -> n3 [label="yes"]; n2 -> n4 [label="no"];\n}}')
    save_dot(src, 'ee-22-decision-lanes.svg',
             'Sorting a decision into certainty, risk or uncertainty with two questions: are the outcomes known, '
             'which is certainty, and can probabilities be estimated from data, which is risk; if not, it is '
             'uncertainty, handled by subjective probabilities under partial ignorance or by the five rules of '
             'lesson 24 under complete ignorance', OUT)


def ee22_categories():
    src = (f'digraph {{ bgcolor="white"; pad=0.25; rankdir=LR; nodesep=0.3; ranksep=0.4;\n'
           f'node [fontname="{FONT}", fontsize=12, shape=box, style="rounded,filled", fillcolor="#dbeafe", '
           f'color="{INK}", penwidth=1.2, width=2.6];\n'
           f'market [label="MARKET\\nsteel and diesel prices\\nmove"];\n'
           f'technical [label="TECHNICAL\\nmachine breaks,\\ninverter underperforms", fillcolor="#fef3c7"];\n'
           f'financial [label="FINANCIAL\\ninterest and exchange\\nrates move", fillcolor="#fee2e2"];\n'
           f'regulatory [label="REGULATORY / POLITICAL\\nsubsidy removed,\\ntariff imposed", fillcolor="#ede9fe"];\n'
           f'environmental [label="ENVIRONMENTAL\\nflood, drought,\\nextreme heat", fillcolor="#dcfce7"];\n'
           f'market -> technical [style=invis]; technical -> financial [style=invis]; '
           f'financial -> regulatory [style=invis]; regulatory -> environmental [style=invis];\n}}')
    save_dot(src, 'ee-22-categories.svg',
             'The five categories of risk in engineering economics side by side: market risk from input and output '
             'prices, technical risk from failures, financial risk from interest and exchange rates, regulatory or '
             'political risk from government actions, and environmental risk from natural events', OUT)


def ee22_diesel_effect():
    assert close(800000 * pa(.1, 5), 3032629.42, 0.01)
    bars('ee-22-diesel-effect.svg',
         'A market-risk effect traced into money: diesel price rises push a plant running cost from 2,000,000 '
         'naira to 2,800,000 naira a year, and the extra 800,000 naira a year over 5 years at 10 percent is '
         'worth 3,032,629 naira in present worth',
         [(('Running cost', 'before'), 2000000, PIX), (('Running cost', 'after'), 2800000, ORANGE)],
         3200000, '₦ per year', money)


# ---------- lesson 23 ----------

def ee23_ev_contrib():
    stacked_bars('ee-23-ev-contrib.svg',
                 'Expected value built from its parts: profit 100 with probability 0.4 contributes 40 and profit '
                 '1,000 with probability 0.6 contributes 600, totalling an expected value of 640 that is itself '
                 'never actually received',
                 [(('Expected', 'value'), [(40, PIX, '40'), (600, ACCENT, '600')], '640')],
                 720, '₦', money)


def ee23_recession_dist():
    stacked_bars('ee-23-recession-dist.svg',
                 'The recession bet outcome by outcome: 100 naira with probability 0.4 and 1,000 naira with '
                 'probability 0.6, with the expected value of 640 naira drawn as the dashed red line between '
                 'them; the standard deviation of about 441 naira measures how far outcomes stray from it',
                 [(('Recession', 'p=0.4'), [(100, ORANGE, '100')], None),
                  (('No recession', 'p=0.6'), [(1000, PIX, '1,000')], None)],
                 1150, '₦', money, hline=(640, 'mean 640'))


def ee23_spread_bars():
    bars('ee-23-spread-bars.svg',
         'Same expected value, very different risk: a plus-or-minus 10 naira bet has standard deviation 10 '
         'naira, while a plus-or-minus 1,000 naira bet has standard deviation 1,000 naira, both with mean zero',
         [(('±10 bet', 'σ'), 10, PIX), (('±1,000 bet', 'σ'), 1000, TRUE)],
         1150, '₦ (standard deviation)', money)


def ee23_cv_bars():
    bars('ee-23-cv-bars.svg',
         'Coefficient of variation compares spread per unit of expected return: project A has mean 100,000 and '
         'standard deviation 30,000 for a CV of 0.30, project B has mean 150,000 and standard deviation 40,000 '
         'for a CV of 0.267, so B is less risky per unit of return despite its bigger standard deviation',
         [(('Project A', 'CV'), 0.30, ORANGE), (('Project B', 'CV'), 0.267, ACCENT)],
         0.34, 'CV = σ/μ', lambda v: f'{v:.2f}' if v else '0')


def ee23_fresh_dist():
    from engineering_economics import mean_sd
    vals, probs = [-50, 120, 300], [.3, .5, .2]
    m, sd = mean_sd(vals, probs)
    assert (m, round(sd, 2)) == (105, 122.17)
    s = Svg(640, 400, 'A fresh three-outcome bet in thousands of naira: minus 50 with probability 0.3, 120 with '
                      'probability 0.5 and 300 with probability 0.2, giving an expected value of 105 and a '
                      'standard deviation of 122.17, drawn as outcome points with the mean marked')
    p = Plot(s, 100, 35, 420, 280, -120, 360, -8, 110)
    p.axes(range(-100, 361, 100), range(0, 101, 25), 'profit (₦ thousand)', 'probability (%)',
           yfmt=lambda v: f'{v:.0f}')
    for x, pr in zip(vals, probs):
        p.dot(x, pr * 100, ACCENT, 7)
        px, py = p.P(x, pr * 100)
        s.text(px, py - 14, f'{x} (p={pr})', size=12, color=ACCENT, weight='bold')
    mx, _ = p.P(m, 0)
    s.line(mx, p.top, mx, p.top + p.h, color=TRUE, width=2, dash='6 4')
    s.text(mx + 8, p.top + 16, 'mean 105, σ 122.17', size=12, color=TRUE, anchor='start', weight='bold')
    s.text(*p.P(-40, 88), 'fresh bet: −50 / 120 / 300', size=12, color=INK, weight='bold')
    s.save('ee-23-fresh-dist.svg', OUT)


# ---------- lesson 24 ----------

def ee24_means_bars():
    from engineering_economics import mean_sd
    P = [.35, .5, .15]
    means = [(lab, mean_sd(v, P)[0]) for lab, v in
             [('Raise price', [25, 15, -10]), ('No change', [15, 20, -5]), ('Lower price', [15, 0, 5])]]
    bars('ee-24-means-bars.svg',
         'Expected returns under risk with probabilities 0.35, 0.50 and 0.15: Raise price 14.75 percent, No '
         'change 14.5 percent and Lower price 6.0 percent, with Raise price also carrying the widest spread',
         [((lab,), v, c) for (lab, v), c in zip(means, (ORANGE, PIX, ACCENT))],
         17, 'expected return (%)', lambda v: f'{v:.2f}'.rstrip('0').rstrip('.') if v else '0')


def ee24_laplace_bars():
    bars('ee-24-laplace-bars.svg',
         'Laplace averages under complete ignorance, all states equally likely: Raise price and No change tie '
         'at 10 percent, Lower price averages 6.67 percent, and the tie is broken for No change by its smaller '
         'spread, 10.80 against 14.72',
         [(('Raise', 'price'), 10, ORANGE), (('No change',), 10, PIX), (('Lower', 'price'), 6.67, ACCENT)],
         12, 'average return (%)', lambda v: f'{v:.2f}'.rstrip('0').rstrip('.') if v else '0')


def ee24_range_chart():
    rows = [('Raise price', -10, 25), ('No change', -5, 20), ('Lower price', 0, 15)]
    s = Svg(640, 400, 'Each pricing strategy drawn from its worst payoff to its best: Raise price spans minus 10 '
                      'to 25 percent, No change minus 5 to 20, and Lower price 0 to 15; Wald maximin picks '
                      'Lower price for the best worst case, 0, while maximax picks Raise price for the best '
                      'best case, 25')
    p = Plot(s, 155, 35, 380, 280, -18, 30, 0, 4)
    p.axes(range(-10, 31, 10), range(0, 4), '', '', yfmt=lambda v: ['', 'Raise price', 'No change', 'Lower price'][int(v)])
    for i, (lab, lo, hi) in enumerate(rows):
        y = 1 + i
        p.curve([(lo, y), (hi, y)], PIX, width=5)
        p.dot(lo, y, TRUE, 6)
        p.dot(hi, y, ACCENT, 6)
        hx, hy = p.P(hi, y)
        s.text(hx + 10, hy - 9, f'{hi}', size=12, color=ACCENT, anchor='start', weight='bold')
        lx, ly = p.P(lo, y)
        s.text(lx - 10, ly - 9, f'{lo}', size=12, color=TRUE, anchor='end', weight='bold')
    s.text(*p.P(6, 3.6), 'worst → best payoff range', size=12, color=INK, weight='bold')
    s.save('ee-24-range-chart.svg', OUT)


def ee24_regret_bars():
    bars('ee-24-regret-bars.svg',
         'Maximum regret under the Savage rule: Raise price risks a worst regret of 15, No change 10 and Lower '
         'price 20, so No change is chosen for the smallest maximum regret',
         [(('Raise', 'price'), 15, ORANGE), (('No change',), 10, PIX), (('Lower', 'price'), 20, ACCENT)],
         23, 'maximum regret (%)', lambda v: f'{v:.0f}')


def ee24_hurwicz_bars():
    bars('ee-24-hurwicz-bars.svg',
         'Hurwicz scores with optimism index 0.6 on the pricing strategies: Raise price scores 11, No change '
         '10 and Lower price 9, so a fairly optimistic manager chooses Raise price',
         [(('Raise', 'price'), 11, ORANGE), (('No change',), 10, PIX), (('Lower', 'price'), 9, ACCENT)],
         13, 'Hurwicz score (%)', lambda v: f'{v:.0f}')


# ---------- lesson 25 ----------

def ee25_benefit_line():
    assert [round(-100 + a * pa(.1, 5), 2) for a in (24, 30, 36)] == [-9.02, 13.72, 36.47]
    s = Svg(640, 400, 'Present worth against annual benefit for a 100 million naira project over 5 years at 10 '
                      'percent: present worth is minus 9.02 million at a benefit of 24 million, plus 13.72 '
                      'million at the base benefit of 30 million and plus 36.47 million at 36 million, '
                      'crossing zero at the break-even benefit of 26.38 million')
    p = Plot(s, 105, 35, 420, 280, 20, 40, -25, 45)
    p.axes(range(20, 41, 5), range(-20, 41, 20), 'annual benefit (₦ million)', 'present worth (₦ million)')
    p.curve([(a, -100 + a * pa(.1, 5)) for a in range(20, 41)], PIX)
    for a in (24, 30, 36):
        p.dot(a, -100 + a * pa(.1, 5), ACCENT, 5)
    be = 100 / pa(.1, 5)
    p.dot(be, 0, TRUE, 6)
    x, y = p.P(be, 0)
    s.text(x - 12, y + 38, 'switching benefit 26.38m', size=12, color=TRUE, anchor='end', weight='bold')
    s.text(*p.P(30.5, 15.5), 'base 30m: +13.72', size=12, color=ACCENT, anchor='start', weight='bold')
    s.save('ee-25-benefit-line.svg', OUT)


def ee25_scenario_bars():
    assert close(-110 + 24 * pa(.12, 5), -23.49, 0.01)
    bars('ee-25-scenario-bars.svg',
         'A worst-case scenario for the 100 million naira project: with benefit down 20 percent to 24 million, '
         'first cost up 10 percent to 110 million and MARR up to 12 percent all at once, the present value of '
         'benefits is 86.5 million against the 110 million cost, a present worth of minus 23.5 million',
         [(('PV of', 'benefits'), 86.5, ACCENT), (('First', 'cost'), 110, TRUE)],
         125, '₦ million', lambda v: f'{v:.1f}'.rstrip('0').rstrip('.') if v else '0')


# ---------- lesson 26 ----------

def ee26_contribution():
    stacked_bars('ee-26-contribution.svg',
                 'One pure-water bag decomposed: price 50 naira is variable cost 30 naira plus contribution '
                 '20 naira, the amount each bag contributes towards the 40,000 naira monthly fixed cost',
                 [(('One bag', '₦50'), [(30, GREY, '30'), (20, ACCENT, '20')], '50')],
                 56, '₦', money)


def ee26_purewater_chart():
    s = Svg(660, 420, 'Break-even chart for the pure water business: revenue 50 naira a bag and total cost '
                      '40,000 naira fixed plus 30 naira a bag cross at 2,000 bags, and the target-profit point '
                      'for 10,000 naira profit sits at 2,500 bags, with budgeted sales of 3,000 bags beyond it')
    p = Plot(s, 105, 35, 430, 290, 0, 3500, 0, 180000)
    p.axes(range(0, 3501, 500), range(0, 180001, 60000), 'bags a month', 'naira', yfmt=money)
    p.curve([(0, 40000), (3500, 40000)], GREY, dash='6 4')
    p.curve([(x, 40000 + 30 * x) for x in (0, 3500)], TRUE)
    p.curve([(0, 0), (3500, 50 * 3500)], PIX)
    p.dot(2000, 100000, INK, 6)
    p.dot(2500, 125000, ACCENT, 6)
    x, y = p.P(2000, 100000)
    s.text(x - 10, y - 12, 'break-even 2,000 bags', size=12, anchor='end', weight='bold')
    x2, y2 = p.P(2500, 125000)
    s.text(x2 + 10, y2 + 20, 'target profit 2,500', size=12, color=ACCENT, anchor='start', weight='bold')
    s.text(*p.P(3300, 50 * 3300 - 12000), 'revenue', size=12, color=PIX, weight='bold')
    s.text(*p.P(3300, 40000 + 30 * 3300 + 14000), 'total cost', size=12, color=TRUE, weight='bold')
    s.save('ee-26-purewater-chart.svg', OUT)


def ee26_mos_bars():
    bars('ee-26-mos-bars.svg',
         'Margin of safety for the pure water business in sales value: budgeted sales of 150,000 naira against '
         'break-even sales of 100,000 naira, a margin of safety of 50,000 naira, one third of budget, so sales '
         'can fall by a third before losses start',
         [(('Budgeted', 'sales'), 150000, PIX), (('Break-even', 'sales'), 100000, TRUE)],
         170000, '₦ a month', money)


def ee26_ceil_chart():
    assert math.ceil(55000 / 27) == 2038
    s = Svg(640, 400, 'Profit against units near break-even for price 65, variable cost 38 and fixed cost '
                      '55,000 naira: contribution is 27 naira a unit, profit crosses zero at 2,037.04 units, so '
                      'the whole-unit break-even is 2,038 units, the first quantity that actually profits')
    p = Plot(s, 105, 35, 420, 280, 1950, 2150, -1500, 1500)
    p.axes(range(1950, 2151, 50), range(-1000, 1001, 500), 'units sold', 'profit (₦)', yfmt=money)
    p.curve([(x, 27 * x - 55000) for x in range(1950, 2151, 10)], PIX)
    p.dot(55000 / 27, 0, TRUE, 6)
    p.dot(2038, 27 * 2038 - 55000, ACCENT, 6)
    x, y = p.P(55000 / 27, 0)
    s.text(x - 10, y + 26, 'zero at 2,037.04', size=12, color=TRUE, anchor='end', weight='bold')
    gx, gy = p.P(2038, 26)
    s.text(gx + 12, gy - 10, '2,038 units: +₦26', size=12, color=ACCENT, anchor='start', weight='bold')
    s.save('ee-26-ceil-chart.svg', OUT)


# ---------- lesson 27 ----------

def ee27_var_stack():
    assert (12 + 35 + 40 + 2, 129 - 89) == (89, 40)
    stacked_bars('ee-27-var-stack.svg',
                 'Lecture 9 exercise 1 decomposed per unit at a price of 129 naira: materials 12, direct labour '
                 '35, variable overhead 40 and distribution 2 make variable cost 89 naira, leaving contribution '
                 'of 40 naira a unit',
                 [(('One unit', 'sold at ₦129'), [(12, PIX, '12'), (35, ORANGE, '35'), (40, ACCENT, '40'),
                                                  (2, '#7c3aed', '2'), (40, GREY, '40 contrib')], '129')],
                 145, '₦ per unit', money)


def ee27_units_bars():
    bars('ee-27-units-bars.svg',
         'Lecture 9 exercise 1 quantities: break-even at 8,500 units, 9,500 units for a 40,000 naira profit, '
         'against a budget of 10,000 units, leaving a margin of safety of 1,500 units or 15 percent',
         [(('Break-even',), 8500, TRUE), (('Target', 'profit'), 9500, ORANGE), (('Budget',), 10000, PIX)],
         11200, 'units', money)


def ee27_two_options():
    s = Svg(660, 420, 'Total cost of hand tools at 1,000 dollars plus 1.50 per unit against an automated '
                      'process at 15,000 dollars plus 0.50 per unit: the lines cross at 14,000 units, beyond '
                      'which automation is cheaper, reached after 2.8 years at 5,000 units a year')
    p = Plot(s, 105, 35, 430, 290, 0, 20000, 0, 36000)
    p.axes(range(0, 20001, 5000), range(0, 36001, 12000), 'units', 'total cost ($)', yfmt=money)
    p.curve([(0, 1000), (20000, 1000 + 1.5 * 20000)], ORANGE)
    p.curve([(0, 15000), (20000, 15000 + 0.5 * 20000)], PIX)
    p.dot(14000, 22000, TRUE, 6)
    x, y = p.P(14000, 22000)
    s.text(x + 10, y - 14, 'cross at 14,000 units', size=12, color=TRUE, anchor='start', weight='bold')
    s.text(*p.P(17000, 1000 + 1.5 * 17000 - 2500), 'hand', size=12, color=DARKORANGE, weight='bold')
    s.text(*p.P(17000, 15000 + 0.5 * 17000 + 3000), 'automated', size=12, color=PIX, weight='bold')
    s.save('ee-27-two-options.svg', OUT)


def ee27_dol_bars():
    assert close(400000 / 60000, 6.67, 0.005)
    bars('ee-27-dol-bars.svg',
         'Operating leverage at the 10,000-unit budget: profit is 60,000 naira at budget, about 100,000 naira '
         'after a 10 percent sales rise, and about 20,000 naira after a 10 percent sales fall, a degree of '
         'operating leverage of 6.67 swinging profit by about 67 percent either way',
         [(('Sales −10%',), 20000, TRUE), (('Budget',), 60000, PIX), (('Sales +10%',), 100000, ACCENT)],
         115000, '₦ profit', money)


# ---------- lesson 28 ----------

def ee28_mix_contrib():
    assert close(5 * 4.06 + 10.50, 30.80, 1e-9)
    stacked_bars('ee-28-mix-contrib.svg',
                 'Contribution per mix for lecture 9 example 2: five units of M at contribution 4.06 give '
                 '20.30 and one unit of N at contribution 10.50 gives 10.50, totalling 30.80 per mix of '
                 '5 M plus 1 N against fixed cost 36,000',
                 [(('One mix', '5M + 1N'), [(20.3, PIX, '5×4.06'), (10.5, ACCENT, '10.50')], '30.80')],
                 35, '₦', lambda v: f'{v:.2f}'.rstrip('0').rstrip('.') if v else '0')


def ee28_bep_methods():
    bars('ee-28-bep-methods.svg',
         'Break-even sales for lecture 9 example 2 by two methods: the mix method, rounding 1,168.8 mixes up '
         'to 1,169 whole mixes, gives revenue 58,450, while the average C/S ratio method gives 58,442, the '
         'small gap being rounding of whole mixes',
         [(('Mix', 'method'), 58450, PIX), (('C/S ratio', 'method'), 58442, ACCENT)],
         65000, '₦', money)


def ee28_mos_bars():
    bars('ee-28-mos-bars.svg',
         'Margin of safety for lecture 9 example 4: break-even revenue 68,200 against budgeted sales of '
         '74,400, a margin of safety of 6,200 naira or 8.3 percent of budget',
         [(('Break-even', 'revenue'), 68200, TRUE), (('Budgeted', 'sales'), 74400, PIX)],
         82000, '₦', money)


def ee28_target_stack():
    assert (8000 * 22 + 4000 * 15 + 12000 * 19) == 464000
    stacked_bars('ee-28-target-stack.svg',
                 'Target-profit sales revenue for lecture 9 example 5: 4,000 mixes of 2 F, 1 G and 3 H give '
                 '8,000 F at 22, 4,000 G at 15 and 12,000 H at 19, revenues of 176,000, 60,000 and 228,000 '
                 'totalling 464,000 to cover fixed cost 80,000 plus target profit 52,000',
                 [(('Target', 'sales'), [(176000, PIX, 'F 176,000'), (60000, ORANGE, 'G 60,000'),
                                         (228000, ACCENT, 'H 228,000')], '464,000')],
                 520000, '₦', money)


def ee28_cs_bars():
    bars('ee-28-cs-bars.svg',
         'Contribution-to-sales ratios in the multi-product chart data: X at 62.5 percent, Y at 33.3 percent '
         'and Z at 16.7 percent, plotted highest first so the overall break-even and each product segment '
         'can be read off',
         [(('X',), 62.5, ACCENT), (('Y',), 33.3, PIX), (('Z',), 16.7, GREY)],
         72, 'C/S ratio (%)', lambda v: f'{v:.1f}'.rstrip('0').rstrip('.') if v else '0')


# ---------- lesson 29 ----------

def ee29_shift():
    d1 = [(6, 5), (9, 4), (12, 3), (15, 2), (18, 1)]
    d2 = [(x + 4, y) for x, y in d1]
    s = Svg(640, 400, 'Demand curves shifting and moving: the original market demand through quantities 6, 9, '
                      '12, 15 and 18 kilograms at prices 5 to 1 naira, a rightward shift to a new curve when '
                      'income rises, and a movement down along the original curve when the price itself falls')
    p = Plot(s, 95, 35, 420, 280, 0, 26, 0, 6)
    p.axes(range(0, 26, 5), range(0, 7), 'quantity (kg a week)', 'price (₦ per kg)')
    p.curve(d1, PIX)
    p.curve(d2, ORANGE)
    for x, y in d1:
        p.dot(x, y, PIX, 4)
    for x, y in d2:
        p.dot(x, y, ORANGE, 4)
    s.text(*p.P(17, 1.7), 'D1', size=14, color=PIX, weight='bold')
    s.text(*p.P(21, 1.7), 'D2 shifted right', size=13, color=DARKORANGE, weight='bold')
    (x1, y1), (x2, y2) = p.P(12, 3), p.P(15, 2)
    s.line(x1, y1, x2, y2, color=TRUE, width=2.5, dash='5 4')
    s.path(f'M {x2 - 9:.1f} {y2 - 6:.1f} L {x2:.1f} {y2:.1f} L {x2 - 2:.1f} {y2 + 9:.1f}', TRUE, 2.5)
    s.text(*p.P(7, 5.5), 'price fall: move along D1', size=12, color=TRUE, weight='bold')
    s.save('ee-29-shift.svg', OUT)


if __name__ == '__main__':
    check_sweep_numbers_20_29()
    ee20_param_curve()
    ee20_capacity_bars()
    ee20_detailed()
    ee20_index()
    ee21_curve()
    ee21_doubles85()
    ee21_scope()
    ee22_decision_lanes()
    ee22_categories()
    ee22_diesel_effect()
    ee23_ev_contrib()
    ee23_recession_dist()
    ee23_spread_bars()
    ee23_cv_bars()
    ee23_fresh_dist()
    ee24_means_bars()
    ee24_laplace_bars()
    ee24_range_chart()
    ee24_regret_bars()
    ee24_hurwicz_bars()
    ee25_benefit_line()
    ee25_scenario_bars()
    ee26_contribution()
    ee26_purewater_chart()
    ee26_mos_bars()
    ee26_ceil_chart()
    ee27_var_stack()
    ee27_units_bars()
    ee27_two_options()
    ee27_dol_bars()
    ee28_mix_contrib()
    ee28_bep_methods()
    ee28_mos_bars()
    ee28_target_stack()
    ee28_cs_bars()
    ee29_shift()


# ---------- wave 5 (lessons 30-38), appended; existing functions unchanged ----------

def check_sweep_numbers_30_38():
    # 30: elasticity (author cement, fresh salt, revenue, income, cross) + WP arithmetic
    assert close(30 / 20, 1.5, 1e-9) and close(4 / 20, 0.2, 1e-9)
    assert (12000 * 70, 10000 * 100, 240 * 480, 200 * 500) == (840000, 1000000, 115200, 100000)
    assert close(100 / 100, 1, 1e-9) and close(10 / -20, -0.5, 1e-9)
    assert close(25 / 10, 2.5, 1e-9) and close(-10 / -20, 0.5, 1e-9)
    # 31: fresh isoquant MRTS steps + WP MRTS
    assert [20 - 15, 15 - 12, 12 - 10, 10 - 9] == [5, 3, 2, 1]
    assert (18 - 14) / (6 - 4) == 2
    # 32: fresh TP table + cost-pull + WP
    assert [12 * L - L * L for L in range(1, 7)] == [11, 20, 27, 32, 35, 36]
    assert [11, 9, 7, 5, 3, 1] == [11] + [12 * L - L * L - (12 * (L - 1) - (L - 1) ** 2) for L in range(2, 7)]
    assert close((100 * 50 + 35) / 101, 49.85, 0.01)
    assert 145 - 120 == 25 and 96 / 6 == 16
    # 33: fresh equilibrium/surplus/shifts/surpluses + WP
    assert close((90 - 15) / 5, 15, 1e-9) and 90 - 3 * 15 == 45
    assert ((15 + 2 * 20) - (90 - 3 * 20), (90 - 3 * 10) - (15 + 2 * 10)) == (25, 25)
    assert close((120 - 20) / 5, 20, 1e-9) and 120 - 2 * 20 == 80
    assert (5000 - 3500, 3500 - 2800) == (1500, 700)
    assert close((100 - 40) / 5, 12, 1e-9) and 100 - 2 * 12 == 76
    assert close((80 - 10) / 5, 14, 1e-9) and 80 - 2 * 14 == 52
    assert (10 + 3 * 18) - (80 - 2 * 18) == 20 and 4500 - 3200 == 1300
    # 34: credit rounds + MARR flip + WP first loan
    assert [round(100000 * .8 ** k) for k in range(4)] == [100000, 80000, 64000, 51200]
    assert close(100000 / .2, 500000, 1e-6) and close(200000 * .75, 150000, 1e-6)
    assert close(-5000000 + 1400000 * pa(.15, 5), -306982.86, 0.01)
    assert close(-5000000 + 1400000 * pa(.1, 5), 307101.48, 0.01)
    assert close(-5000000 + 1400000 * 3.790787, 307101, 1) and close(50000 * .3 * 10 / 365, 410.96, 0.01)
    # 36: shadow prices + timing PW comparison
    assert (200 * 250 * 1500, 200 * 250 * 900) == (75000000, 45000000)
    assert 150 * 200 * 900 == 27000000
    assert close(50000 / 1.1, 45454.55, 0.01) and close(5000 * pa(.1, 10), 30722.84, 0.01)
    # 37: crash vs delay
    assert (3000000 - 2400000, 1500000 * 2) == (600000, 3000000)
    # 38: contract outcomes + monitoring variance
    assert (50000000 - 56000000, 56000000 * .1, 56000000 + 56000000 * .1) == (-6000000, 5600000, 61600000)
    assert 10500000 - 9000000 == 1500000
    assert close(80000000 * 1.1, 88000000, 1e-6)


# ---------- lesson 30 ----------

def ee30_pct_bars():
    bars('ee-30-pct-bars.svg',
         'Percentage changes behind two elasticities: cement price up 20 percent with quantity down 30 percent '
         'gives elasticity 1.5, while salt price up 20 percent with quantity down only 4 percent gives '
         'elasticity 0.2, so cement demand is elastic and salt demand is inelastic',
         [(('Cement', 'Δprice +20%'), 20, PIX), (('Cement', 'Δqty −30%'), 30, ORANGE),
          (('Salt', 'Δprice +20%'), 20, PIX), (('Salt', 'Δqty −4%'), 4, ACCENT)],
         34, 'percent change (absolute)', lambda v: f'{v:.0f}%')


def ee30_spectrum():
    s = Svg(640, 420, 'The five demand curves of price elasticity: perfectly elastic horizontal at the top, '
                      'relatively elastic fairly flat, unit elastic as a rectangular hyperbola, relatively '
                      'inelastic steep, and perfectly inelastic vertical on the right; price is vertical and '
                      'quantity horizontal')
    p = Plot(s, 95, 35, 420, 300, 0, 12, 0, 11)
    p.axes(range(0, 13, 3), range(0, 12, 2), 'quantity', 'price')
    p.curve([(0, 9), (12, 9)], TRUE)
    p.curve([(0, 10), (12, 5.5)], ORANGE)
    p.curve([(x / 2, 24 / (x / 2)) for x in range(5, 25)], PIX)
    p.curve([(0, 4), (12, 1)], ACCENT)
    p.curve([(8, 0), (8, 11)], GREY)
    for lab, x, y, c, anch in [('perfectly elastic ∞', 11.8, 9.55, TRUE, 'end'), ('elastic >1', 9.5, 7.3, DARKORANGE, 'middle'),
                               ('unit =1', 4.3, 7.0, PIX, 'middle'), ('inelastic <1', 9.5, 2.2, ACCENT, 'middle')]:
        s.text(*p.P(x, y), lab, size=12, color=c, weight='bold', anchor=anch)
    s.text(*p.P(7.7, 10.5), 'perfectly inelastic 0', size=12, color=GREY, anchor='end', weight='bold')
    s.save('ee-30-spectrum.svg', OUT)


def ee30_revenue_bars():
    bars('ee-30-revenue-bars.svg',
         'Total revenue before and after a 20 percent price rise: cement revenue falls from 1,000,000 naira to '
         '840,000 naira because elastic demand loses more sales than the price gain, while salt revenue rises '
         'from 100,000 naira to 115,200 naira because inelastic demand keeps buying',
         [(('Cement', 'before ₦1,000k'), 1000, GREY), (('Cement', 'after ₦840k'), 840, TRUE),
          (('Salt', 'before ₦100k'), 100, GREY), (('Salt', 'after ₦115.2k'), 115.2, ACCENT)],
         1150, '₦ thousand', lambda v: f'{v:.0f}')


def ee30_income_lines():
    s = Svg(640, 400, 'Income elasticity in two directions: shirts bought rise from 50 to 100 as income rises '
                      'from 25,000 to 50,000 naira, an income elasticity of plus 1 for a normal good, while bus '
                      'rides rise from 200 to 220 as income falls from 50,000 to 40,000 naira, an income '
                      'elasticity of minus 0.5 for an inferior good')
    p = Plot(s, 100, 35, 420, 280, 20, 55, 0, 240)
    p.axes(range(20, 56, 10), range(0, 241, 60), 'income (₦ thousand a month)', 'quantity a month',
           xfmt=lambda v: f'{v:.0f}k')
    p.curve([(25, 50), (50, 100)], ACCENT)
    p.curve([(40, 220), (50, 200)], ORANGE)
    p.dot(25, 50, ACCENT, 5); p.dot(50, 100, ACCENT, 5)
    p.dot(40, 220, ORANGE, 5); p.dot(50, 200, ORANGE, 5)
    s.text(*p.P(42, 128), 'shirts: normal, ei = +1', size=12, color=ACCENT, weight='bold')
    s.text(*p.P(38, 185), 'bus rides: inferior, ei = −0.5', size=12, color=DARKORANGE, weight='bold')
    s.save('ee-30-income-lines.svg', OUT)


def ee30_cross_panels():
    s = Svg(640, 560, 'Cross elasticity in two panels: coffee quantity rises with the price of tea, substitutes '
                      'with cross elasticity plus 1.5 when tea rises 10 percent and coffee rises 15 percent; '
                      'car purchases fall as petrol price rises, complements with cross elasticity minus 1.5 '
                      'when petrol rises 10 percent and car buying falls 15 percent')
    top = Plot(s, 100, 40, 420, 200, 0, 12, 0, 120)
    top.axes(range(0, 13, 4), range(0, 121, 40), 'price of tea (index)', 'coffee bought (units)',
             xfmt=lambda v: f'{v:.0f}')
    top.curve([(x, 40 + 6 * x) for x in range(0, 13, 2)], ACCENT)
    s.text(*top.P(6, 105), 'coffee vs tea price: substitutes (+)', size=13, color=ACCENT, weight='bold')
    bot = Plot(s, 100, 300, 420, 200, 0, 12, 0, 120)
    bot.axes(range(0, 13, 4), range(0, 121, 40), 'price of petrol (index)', 'cars bought (units)',
             xfmt=lambda v: f'{v:.0f}')
    bot.curve([(x, 100 - 6 * x) for x in range(0, 13, 2)], TRUE)
    s.text(*bot.P(6, 105), 'cars vs petrol price: complements (−)', size=13, color=TRUE, weight='bold')
    s.save('ee-30-cross-panels.svg', OUT)


# ---------- lesson 31 ----------

def ee31_fresh_isoquant():
    pts = [(2, 20), (3, 15), (4, 12), (5, 10), (6, 9)]
    assert [pts[i][1] - pts[i + 1][1] for i in range(4)] == [5, 3, 2, 1]
    s = Svg(620, 400, 'A fresh isoquant for 60 units of output: combinations (2 machines, 20 workers), (3, 15), '
                      '(4, 12), (5, 10) and (6, 9) joined by a convex curve, with successive drops in workers '
                      'of 5, 3, 2 and 1 per extra machine giving diminishing MRTS of 5, 3, 2 and 1')
    p = Plot(s, 95, 35, 420, 280, 0, 7, 0, 24)
    p.axes(range(0, 8), range(0, 25, 5), 'machines (X)', 'workers (Y)')
    p.curve(pts, PIX)
    for (x, y), lab in zip(pts, 'ABCDE'):
        p.dot(x, y, PIX, 5)
        px, py = p.P(x, y)
        s.text(px + 9, py - 7, lab, size=13, weight='bold', anchor='start')
    for i in range(4):
        (x0, y0), (x1, y1) = pts[i], pts[i + 1]
        p.curve([(x0, y0), (x0, y1), (x1, y1)], ORANGE, width=1.5, dash='4 3')
        px, py = p.P(x0, (y0 + y1) / 2)
        s.text(px - 6, py + 4, f'−{y0 - y1}', size=11, color=DARKORANGE, anchor='end')
    s.text(*p.P(6.2, 14), 'Q = 60', size=13, color=PIX, weight='bold')
    s.save('ee-31-fresh-isoquant.svg', OUT)


def ee31_straight_line():
    s = Svg(620, 400, 'Perfect substitutes: an isoquant that is a straight line from 10 workers with no machines '
                      'to 5 machines with no workers, slope minus 2, because one machine always replaces '
                      'exactly 2 workers at a constant MRTS of 2')
    p = Plot(s, 95, 35, 420, 280, 0, 6, 0, 12)
    p.axes(range(0, 7), range(0, 13, 2), 'machines (X)', 'workers (Y)')
    p.curve([(0, 10), (5, 0)], PIX, width=3)
    for x in range(6):
        p.dot(x, 10 - 2 * x, PIX, 4)
    s.text(*p.P(2.6, 7.6), 'MRTS = 2 everywhere', size=13, color=PIX, weight='bold')
    s.text(*p.P(4.4, 3.4), 'straight line', size=12, color=INK, weight='bold')
    s.save('ee-31-straight-line.svg', OUT)


# ---------- lesson 32 ----------

def ee32_mp_bars():
    mps = [11, 9, 7, 5, 3, 1]
    assert mps == [11] + [12 * L - L * L - (12 * (L - 1) - (L - 1) ** 2) for L in range(2, 7)]
    bars('ee-32-mp-bars.svg',
         'Marginal product of each worker when total product is 12L minus L squared: marginal products of 11, '
         '9, 7, 5, 3 and 1 units for workers 1 to 6, falling from the very first worker because this '
         'production function is already in diminishing returns',
         [((f'Worker {t}',), v, PIX) for t, v in enumerate(mps, 1)],
         12.5, 'units (MP)', lambda v: f'{v:.0f}')


def ee32_scale_bars():
    bars('ee-32-scale-bars.svg',
         'Returns to scale from a base output of 1,000 units when all inputs double: constant returns give '
         '2,000 units, increasing returns give 2,600 units, and decreasing returns give only 1,300 units',
         [(('Constant', '×2 inputs'), 2000, PIX), (('Increasing', '×2 inputs'), 2600, ACCENT),
          (('Decreasing', '×2 inputs'), 1300, TRUE)],
         2900, 'output (units)', money)


def ee32_cost_pull():
    assert close((100 * 50 + 35) / 101, 49.85, 0.01)
    bars('ee-32-cost-pull.svg',
         'Marginal cost pulling average cost down: average cost is 50.00 naira at 100 units, and one more unit '
         'at a marginal cost of 35 naira pulls the average at 101 units down to 49.85 naira',
         [(('AC at', '100 units'), 50, PIX), (('AC at', '101 units'), 49.85, ACCENT)],
         56, '₦ per unit', lambda v: f'{v:.2f}'.rstrip('0').rstrip('.') if v else '0')


# ---------- lesson 33 ----------

def ee33_fresh_chart():
    s = Svg(640, 400, 'Fresh equilibrium for demand Qd equals 90 minus 3P and supply Qs equals 15 plus 2P: the '
                      'curves cross at price 15 and quantity 45, while at price 20 quantity supplied 55 exceeds '
                      'quantity demanded 30, a surplus of 25 marked with a dashed line')
    p = Plot(s, 95, 35, 420, 280, 0, 100, 0, 30)
    p.axes(range(0, 101, 25), range(0, 31, 10), 'quantity', 'price')
    p.curve([(30, 20), (90, 0)], PIX)
    p.curve([(15, 0), (55, 20)], ORANGE)
    p.dot(45, 15, INK, 6)
    x, y = p.P(45, 15)
    s.text(x - 10, y + 24, 'equilibrium (45, 15)', size=12, anchor='end', weight='bold')
    p.curve([(30, 20), (55, 20)], TRUE, width=1.5, dash='5 4')
    s.text(*p.P(6, 21.5), 'P=20: surplus 25', size=12, color=TRUE, weight='bold')
    s.text(*p.P(72, 6), 'D', size=14, color=PIX, weight='bold')
    s.text(*p.P(48, 22), 'S', size=14, color=DARKORANGE, weight='bold')
    s.save('ee-33-fresh-chart.svg', OUT)


def ee33_shift_chart():
    s = Svg(640, 420, 'Demand shifting right from Qd equals 100 minus 2P to 120 minus 2P against supply '
                      'Qs equals 20 plus 3P: equilibrium rises from price 16 quantity 68 to price 20 quantity '
                      '80, both higher, as the shift table predicts for a demand increase')
    p = Plot(s, 95, 35, 420, 290, 0, 130, 0, 32)
    p.axes(range(0, 131, 25), range(0, 33, 8), 'quantity', 'price')
    p.curve([(100, 0), (20, 40)], PIX, width=2)
    p.curve([(120, 0), (40, 40)], ORANGE, width=2)
    p.curve([(20, 0), (116, 32)], ACCENT, width=2)
    p.dot(68, 16, INK, 6); p.dot(80, 20, INK, 6)
    x, y = p.P(68, 16)
    s.text(x - 10, y + 20, '(68,16)', size=12, anchor='end', weight='bold')
    x2, y2 = p.P(80, 20)
    s.text(x2 + 12, y2 - 18, '(80,20)', size=12, anchor='start', weight='bold')
    s.text(*p.P(96, 2), 'D1', size=13, color=PIX, weight='bold')
    s.text(*p.P(112, 4), 'D2 →', size=13, color=DARKORANGE, weight='bold')
    s.text(*p.P(102, 26), 'S', size=13, color=ACCENT, weight='bold')
    s.save('ee-33-shift-chart.svg', OUT)


def ee33_surplus_bars():
    assert (5000 - 3500, 3500 - 2800) == (1500, 700)
    bars('ee-33-surplus-bars.svg',
         'Consumer and producer surplus at a price of 3,500 naira: the buyer willing to pay 5,000 naira keeps '
         '1,500 naira of consumer surplus, and the seller who would accept 2,800 naira keeps 700 naira of '
         'producer surplus',
         [(('Consumer', 'surplus'), 1500, ACCENT), (('Producer', 'surplus'), 700, PIX)],
         1700, '₦', money)


# ---------- lesson 34 ----------

def ee34_credit_rounds():
    rounds = [100000, 80000, 64000, 51200]
    assert [round(100000 * .8 ** k) for k in range(4)] == rounds
    bars('ee-34-credit-rounds.svg',
         'Credit creation rounds from an initial deposit of 100,000 naira with a 20 percent reserve: deposits '
         'of 100,000, then 80,000 lent and re-deposited, 64,000 and 51,200 naira, shrinking by a fifth each '
         'round towards a system total of 500,000 naira',
         [((f'Round {t}',), v / 1000, PIX) for t, v in enumerate(rounds, 1)],
         112, '₦ thousand deposited', lambda v: f'{v:.0f}')


def ee34_marr_flip():
    assert close(-5000000 + 1400000 * pa(.15, 5), -306982.86, 0.01)
    s = Svg(640, 360, 'A project whose verdict flips with the interest rate: first cost 5,000,000 naira and '
                      'benefits of 1,400,000 naira a year for 5 years give a present worth of minus 306,983 '
                      'naira at a 15 percent MARR and plus 307,101 naira at 10 percent, so cheaper money alone '
                      'makes it acceptable')
    p = Plot(s, 120, 40, 400, 240, -450000, 450000, 0, 3)
    p.axes([-400000, -200000, 0, 200000, 400000], [], '', '',
           xfmt=lambda v: f'{v/1000:.0f}k')
    # two horizontal bars manually around the zero line
    zx, _ = p.P(0, 0)
    for i, (lab, v, color) in enumerate([('MARR 15%: PW −306,983', -306983, TRUE),
                                         ('MARR 10%: PW +307,101', 307101, ACCENT)]):
        y = 110 + i * 100
        x1, _ = p.P(v, 0)
        lo, hi = min(zx, x1), max(zx, x1)
        s.rect(lo, y - 18, hi - lo, 36, color, opacity=0.85)
        s.text((lo + hi) / 2, y - 26, lab, size=13, color=color, weight='bold')
    s.line(zx, 60, zx, 270, color=INK, width=1.8)
    s.text(zx + 8, 78, 'PW = 0', size=12, color=INK, anchor='start', weight='bold')
    s.save('ee-34-marr-flip.svg', OUT)


def ee34_deposit_choice():
    rows = [
        'digraph { bgcolor="white"; pad=0.25; rankdir=TB; nodesep=0.3; ranksep=0.35;',
        'node [fontname="{FONT}", fontsize=12, shape=box, style="rounded,filled", fillcolor="#dbeafe", color="{INK}", penwidth=1.2, width=3.0];',
        'n0 [label="Many withdrawals daily, no interest needed?"];',
        'n1 [label="CURRENT account\\n(traders, unlimited withdrawals)"];',
        'n2 [label="Saving small amounts with withdrawal limits?\\nSAVINGS account"];',
        'n3 [label="Lump sum locked for a period at higher interest?\\nFIXED deposit"];',
        'n4 [label="Regular monthly instalments?\\nRECURRING deposit"];',
        'n0 -> n1 [label="yes"]; n0 -> n2 [label="no"];',
        'n2 -> n3 [label="no, lump sum locked"];',
        'n2 -> n4 [label="monthly instalments"];',
        '}',
    ]
    save_dot(chr(10).join(rows), 'ee-34-deposit-choice.svg',
             'Choosing a deposit account by need: many daily withdrawals without interest point to a current account, small savings with withdrawal limits to a savings account, a lump sum locked for a period to a fixed deposit, and regular monthly instalments to a recurring deposit', OUT)

def ee34_loan_choice():
    rows = [
        'digraph { bgcolor="white"; pad=0.25; rankdir=TB; nodesep=0.3; ranksep=0.35;',
        'node [fontname="{FONT}", fontsize=12, shape=box, style="rounded,filled", fillcolor="#dbeafe", color="{INK}", penwidth=1.2, width=3.0];',
        'n0 [label="How long is the money needed, and for what?"];',
        'n1 [label="OVERDRAFT\\nbridging a short cash gap", fillcolor="#fef3c7"];',
        'n2 [label="TERM LOAN\\nmore than one year, e.g. a machine", fillcolor="#dcfce7"];',
        'n3 [label="MONEY AT CALL\\novernight, between banks", fillcolor="#fee2e2"];',
        'n4 [label="CASH CREDIT\\nagainst stocks and shares", fillcolor="#ede9fe"];',
        'n0 -> n1 [label="days/weeks gap"];',
        'n0 -> n2 [label="over a year"];',
        'n0 -> n3 [label="overnight, interbank"];',
        'n0 -> n4 [label="against inventory"];',
        '}',
    ]
    save_dot(chr(10).join(rows), 'ee-34-loan-choice.svg',
             'Choosing a form of bank lending by need: a short cash gap is an overdraft, money for over a year is a term loan, overnight interbank lending is money at call, and borrowing against stocks and shares is cash credit', OUT)

# ---------- lesson 35 ----------

def ee35_levels():
    src = (f'digraph {{ bgcolor="white"; pad=0.25; rankdir=TB; nodesep=0.3; ranksep=0.35;\n'
           f'node [fontname="{FONT}", fontsize=13, shape=box, style="rounded,filled", fillcolor="#dbeafe", '
           f'color="{INK}", penwidth=1.2, width=3.0];\n'
           f'n0 [label="How big, how structured, how long?", shape=diamond, fillcolor="#fef3c7"];\n'
           f'n1 [label="OPERATING\\nlower management, routine, small, short term\\nminor office equipment", fillcolor="#dcfce7"];\n'
           f'n2 [label="ADMINISTRATIVE\\nmiddle management, semi-structured\\nbalancing equipment", fillcolor="#dbeafe"];\n'
           f'n3 [label="STRATEGIC\\ntop management, unstructured, major, long term\\ndiversification project", fillcolor="#fee2e2"];\n'
           f'n0 -> n1 [label="small, routine"];\n'
           f'n0 -> n2 [label="middle"];\n'
           f'n0 -> n3 [label="major, direction-changing"];\n}}')
    save_dot(src, 'ee-35-levels.svg',
             'Routing a capital decision to its level: small routine decisions go to operating management, '
             'semi-structured ones to administrative middle management, and major direction-changing ones to '
             'strategic top management', OUT)


# ---------- lesson 36 ----------

def ee36_shadow_bars():
    assert (200 * 250 * 1500, 200 * 250 * 900) == (75000000, 45000000)
    bars('ee-36-shadow-bars.svg',
         'Shadow pricing of project labour: hiring 200 workers for 250 days costs 75,000,000 naira at the '
         'market wage of 1,500 naira a day, but at a shadow wage of 900 naira in an area of high unemployment '
         'the economic cost is 45,000,000 naira, 30,000,000 naira lower',
         [(('Market wage', 'cost'), 75, TRUE), (('Shadow wage', 'cost'), 45, ACCENT)],
         85, '₦ million', lambda v: f'{v:.0f}')


def ee36_timing_bars():
    assert close(50000 / 1.1, 45454.55, 0.01) and close(5000 * pa(.1, 10), 30722.84, 0.01)
    bars('ee-36-timing-bars.svg',
         'Why profit maximisation ignores timing: 50,000 naira of profit in year 1 is worth 45,455 naira today '
         'at 10 percent, while the same expected 50,000 spread as 5,000 a year for 10 years is worth only '
         '30,723 naira today, before any risk difference',
         [(('₦50k in', 'year 1 only'), 45455, ACCENT), (('₦5k a year', 'for 10 years'), 30723, PIX)],
         51000, '₦ (present worth)', money)


# ---------- lesson 37 ----------

def ee37_cycle():
    stages = ['Idea', 'Identification', 'Evaluation\\n(appraisal)', 'Selection', 'Execution\\n(implementation)',
              'Operation and review']
    body = [f'n{i} [label="{t}", width=2.4];' for i, t in enumerate(stages)]
    body += [f'n{i} -> n{i + 1};' for i in range(len(stages) - 1)]
    body.append('n5 -> n0 [label="  lessons feed the next idea", style=dashed, color="#b45309", constraint=false];')
    src = (f'digraph {{ bgcolor="white"; pad=0.25; rankdir=TB; nodesep=0.3; ranksep=0.3;\n'
           f'node [fontname="{FONT}", fontsize=13, shape=box, style="rounded,filled", fillcolor="#dbeafe", '
           f'color="{INK}", penwidth=1.2];\n'
           f'edge [fontname="{FONT}", fontsize=11, color="{INK}", fontcolor="#374151"];\n' + '\n'.join(body) + '\n}')
    save_dot(src, 'ee-37-cycle.svg',
             'The project cycle in order: idea, identification, evaluation or appraisal, selection, execution or '
             'implementation, then operation and review, with a dashed arrow from review back to idea because '
             'lessons learned feed the next project', OUT)


def ee37_tradeoff_bars():
    assert (1500000 * 2, 3000000 - 2400000) == (3000000, 600000)
    bars('ee-37-tradeoff-bars.svg',
         'Crashing a project against the delay penalty: overtime costing 2,400,000 naira finishes two months '
         'early and avoids a delay penalty of 1,500,000 naira a month, 3,000,000 naira in all, a net saving '
         'of 600,000 naira before any quality risk',
         [(('Crash', 'overtime'), 2400000, ORANGE), (('Delay', 'penalty avoided'), 3000000, ACCENT)],
         3400000, '₦', money)


# ---------- lesson 38 ----------

def ee38_wbs():
    src = (f'digraph {{ bgcolor="white"; pad=0.2; rankdir=TB; nodesep=0.35; ranksep=0.4;\n'
           f'node [fontname="{FONT}", fontsize=12, shape=box, style="rounded,filled", fillcolor="#dbeafe", '
           f'color="{INK}", penwidth=1.2];\n'
           f'root [label="Hostel project", fillcolor="#fee2e2"];\n'
           f'a [label="Foundation"];\n'
           f'b [label="Walls"];\n'
           f'c [label="Roof"];\n'
           f'd [label="Plumbing"];\n'
           f'e [label="Electrics"];\n'
           f'root -> a; root -> b; root -> c; root -> d; root -> e;\n}}')
    save_dot(src, 'ee-38-wbs.svg',
             'A work breakdown structure for a hostel project: the whole project at the top split into foundation, '
             'walls, roof, plumbing and electrics below, each of which splits further into its own tasks', OUT)


def ee38_gantt():
    acts = [('Foundation', 0, 2), ('Walls', 2, 6), ('Plumbing', 4, 7), ('Electrics', 5, 8), ('Roof', 6, 8)]
    s = Svg(660, 360, 'A simple Gantt chart in weeks: foundation weeks 1 to 2, walls 3 to 6, plumbing 5 to 7, '
                      'electrics 6 to 8 and roof 7 to 8, with plumbing and electrics overlapping the walls, and '
                      'the foundation-to-roof chain finishing the project at week 8')
    left, top, step, rowh = 130, 50, 52, 30
    for wk in range(9):
        x = left + wk * step
        s.line(x, top, x, top + 5 * rowh + 30, color=GRID, width=0.8)
        s.text(x, top + 5 * rowh + 48, wk, size=11, color='#374151')
    s.text(left + 8 * step, top + 5 * rowh + 68, 'week', size=12, color='#374151', anchor='end')
    colors = [PIX, ACCENT, ORANGE, '#7c3aed', TRUE]
    for i, (lab, a, b) in enumerate(acts):
        y = top + i * rowh
        s.text(left - 10, y + 18, lab, size=12, anchor='end', weight='bold')
        s.rect(left + a * step, y + 4, (b - a) * step, 20, colors[i], opacity=0.9)
    s.text(left + 6 * step, top - 14, 'critical chain: foundation → walls → roof = 8 weeks', size=12,
           color=TRUE, weight='bold')
    s.save('ee-38-gantt.svg', OUT)


def ee38_contract():
    assert (50000000 - 56000000, 56000000 * .1) == (-6000000, 5600000)
    s = Svg(640, 360, 'Who carries a 6,000,000 naira cost overrun on a 50,000,000 naira job: under a fixed-price '
                      'contract the seller agreed one price and loses 6,000,000 naira, while under cost-plus '
                      'at a 10 percent fee the seller profits 5,600,000 naira and the buyer pays 61,600,000 '
                      'naira in total')
    p = Plot(s, 150, 40, 380, 220, -9000000, 9000000, 0, 3)
    p.axes([-6000000, 0, 6000000], [], '', '', xfmt=lambda v: f'{v/1000000:.0f}m')
    zx, _ = p.P(0, 0)
    for i, (lab, v, color) in enumerate([('Fixed price: seller −₦6,000,000', -6000000, TRUE),
                                         ('Cost-plus 10%: seller +₦5,600,000', 5600000, ACCENT)]):
        y = 100 + i * 100
        x1, _ = p.P(v, 0)
        lo, hi = min(zx, x1), max(zx, x1)
        s.rect(lo, y - 18, hi - lo, 36, color, opacity=0.85)
        s.text((lo + hi) / 2, y - 26, lab, size=13, color=color, weight='bold')
    s.line(zx, 60, zx, 250, color=INK, width=1.8)
    s.text(zx, 275, 'break-even for seller', size=12, color=INK, weight='bold')
    s.save('ee-38-contract.svg', OUT)


if __name__ == '__main__':
    check_sweep_numbers_30_38()
    ee30_pct_bars()
    ee30_spectrum()
    ee30_revenue_bars()
    ee30_income_lines()
    ee30_cross_panels()
    ee31_fresh_isoquant()
    ee31_straight_line()
    ee32_mp_bars()
    ee32_scale_bars()
    ee32_cost_pull()
    ee33_fresh_chart()
    ee33_shift_chart()
    ee33_surplus_bars()
    ee34_credit_rounds()
    ee34_marr_flip()
    ee34_deposit_choice()
    ee34_loan_choice()
    ee35_levels()
    ee36_shadow_bars()
    ee36_timing_bars()
    ee37_cycle()
    ee37_tradeoff_bars()
    ee38_wbs()
    ee38_gantt()
    ee38_contract()


# ---------- wave 6 (testing papers + lonely-equation sweep), appended ----------

def check_sweep_numbers_30_38():
    from engineering_economics import mean_sd, straight_line, double_declining, syd, npv, irr
    # lonely-equation pictures (lessons 01-29)
    assert close(8000 + 55 * 150, 16250, 1e-9)  # 02 cost line point
    assert close(28 + 9000 / 300, 58, 1e-9) and close(28 + 9000 / 600, 43, 1e-9)  # 03 AC points
    assert 100000 + 5 * 10000 == 150000  # 05 simple stack
    assert close(200000 * fp(.09, 3), 259005.80, 0.01)  # 05 compound timeline
    assert [round((1 + .18 / m) ** m - 1, 4) for m in (1, 4, 12, 365)] == [0.18, 0.1925, 0.1956, 0.1972]
    assert round(math.exp(.18) - 1, 4) == 0.1972
    assert close((207 - 180) / 180, 0.15, 1e-9)  # 09 pi bars
    assert close(800000 / 1.188 ** 2, 566836, 1)  # 09 combined timeline (d=18.8%)
    assert close(-1800000 + 520000 * pa(.1, 4) + 150000 * pf(.1, 4), -49218, 1)  # 11 PW timeline
    assert close(-3000000 * ap(.1, 5) + 800000 + 250000 * af(.1, 5), 49557, 1)  # 12 AW timeline
    f13 = [-3000, 1200, 1200, 1200]
    assert close(npv(.09, f13), 37.55, 0.01) and close(npv(.11, f13), -67.54, 0.01)
    assert close(9 + 2 * npv(.09, f13) / (npv(.09, f13) - npv(.11, f13)), 9.71, 0.01)
    assert close(27 / 15, 1.8, 1e-9)  # 14 BCR bars
    assert straight_line(9000000, 1000000, 8) == [1000000] * 8  # 16 SL line
    assert [round(d, 2) for d in syd(3600000, 600000, 6)] == [857142.86, 714285.71, 571428.57, 428571.43, 285714.29, 142857.14]
    assert (800 - 500, (300 - 100) * .7, (300 - 100) * .7 + 100) == (300, 140.0, 240.0)  # 18 CF bars
    b90 = math.log(.9) / math.log(2)
    assert close(250 * 16 ** b90, 164.03, 0.01)  # 21 curve endpoint-ish (unit 16)
    # sketch answer pictures
    assert (3000 + 420, 3000 + 210) == (3420, 3210)  # CP1 cash-flow sketch loan
    assert [round(v, 2) for v in book_values_check(10000000, straight_line(10000000, 2000000, 5))] == [10000000, 8400000, 6800000, 5200000, 3600000, 2000000]
    assert double_declining(10000000, 2000000, 5) == [4000000, 2400000, 1440000, 160000, 0]
    assert 70000 / 35 == 2000 and 110000 / 55 == 2000  # CP3 / Mock2 BE sketches
    assert close((120 - 30) / 5, 18, 1e-9) and 120 - 3 * 18 == 66  # Mock3 equilibrium sketch
    # question bank new questions
    assert (15000 + 6000, 21000 + 4500, 25500 + 2800, 28300 + 2200, 38000 - 30500) == (21000, 25500, 28300, 30500, 7500)
    assert (18000 + 42 * 300, (18000 + 42 * 300) / 300) == (30600, 102.0)
    assert close(40000 * pa(.12, 6) + 8000 * pg(.12, 6), 235897.67, 0.01)
    assert close((1.0375) ** 4 - 1, 0.1587, 5e-5) and 120000 / .08 == 1500000
    assert close(-2200000 + 650000 * pa(.12, 5) + 250000 * pf(.12, 5), 284961.25, 0.01)
    assert close(1250 / 1000 - 1, 0.25, 1e-9) and close(850 / 800 - 1, 0.0625, 1e-9)
    assert close(1300 / 1.1 - 1000, 181.82, 0.01) and close(2100 / 1.1 - 1800, 109.09, 0.01)
    assert double_declining(7200000, 800000, 4) == [3600000, 1800000, 900000, 100000]
    assert (1200 - 700, (500 - 200) * .75, (500 - 200) * .75 + 200) == (500, 225.0, 425.0)
    assert close(600 * (200 / 500) ** 0.7, 315.93, 0.01)
    assert close(300 * 10 ** (math.log(.85) / math.log(2)), 174.85, 0.01)
    assert mean_sd([-100, 200, 500], [.25, .5, .25])[0] == 200 and close(mean_sd([-100, 200, 500], [.25, .5, .25])[1], 212.13, 0.01)
    assert close(-70 + 20 * pa(.1, 5), 5.82, 0.01) and close(70 / pa(.1, 5), 18.47, 0.005)
    assert close((30000 - 12000) / (3 - 1.2), 10000, 1e-6)
    assert (2 * 6 + 1 * 9, 27000 / 21, 2 * 15 + 26) == (21, 1285.7142857142857, 56)
    assert (100 * 1000, 112 * 700) == (100000, 78400)
    assert close((110 - 20) / 5, 18, 1e-9) and 110 - 2 * 18 == 74
    assert (120 * 180 * 1600, 120 * 180 * 1100) == (34560000, 23760000)
    assert (80000000 - 74000000) == 6000000 and close(74000000 * 1.12, 82880000, 1e-6)
    # checkpoint 1 numbers
    assert 25000 + 85 * 0 == 25000 and 48000 / 600 == 80
    assert close(180000 * fp(.09, 3), 233105.22, 0.01)
    assert close(90000 * pa(.08, 6), 416059.17, 0.01) and close(1200000 * ap(.11, 5), 324684.37, 0.01)
    assert close(25000 + 6000 * ag(.1, 5), 35860.76, 0.01)
    assert close((1 + .15 / 4) ** 4 - 1, 0.1587, 5e-5) and close(500000 * pf(.1, 4), 341506.73, 0.01)
    assert 90000 / .06 == 1500000 and close(1.18 / 1.11 - 1, 0.0631, 5e-5)
    assert (200 * 30 + 100 * 45, 27000 - 10500, 27000 - 300 * 45) == (10500, 16500, 13500)
    assert 3003 - 2960 == 43 and close(600000 * pf(.12, 3), 427068.15, 0.01)
    assert close(7000 * pg(.1, 5), 48032.61, 0.01) and 90000 / .06 == 1500000 and close(88000 / 1.1, 80000, 1e-6)
    # checkpoint 2 numbers
    assert close(14 + 2 * 45 / (45 + 15), 15.5, 1e-9)
    assert close(-2600000 + 750000 * pa(.1, 4), -222601, 1) and close(54000 * ap(.1, 5), 14245, 1)
    assert 27 / 18 == 1.5 and close(2 + 150000 / 300000, 2.5, 1e-9) and 11500000 - 1500000 == 10000000
    assert (9600000 - 1200000) / 7 == 1200000 and double_declining(6000000, 0, 5)[1] == 1440000
    assert close(syd(4200000, 600000, 6)[2], 685714.29, 0.01) and (12000000 - 2000000) / 250000 == 40
    assert 2400000 * .25 == 600000 and close(600 * .8 + 250 * .2, 530, 1e-9)
    assert close(22000000 * 13 / 5, 57200000, 1e-6) and close(260 * 12 ** 0.8, 1898.1, 0.05)
    assert close(300 * (400 / 250) ** 0.65, 407.19, 0.01)
    assert close(150000 * fp(.11, 3), 205144.65, 0.01) and close((1.0075) ** 12 - 1, 0.0938, 5e-5)
    assert close(250 * .85 ** 3, 153.53, 0.01)
    # checkpoint 3 numbers
    assert close(.3 * -40 + .45 * 80 + .25 * 200, 74, 1e-9)
    assert 50000 / 200000 == 0.25 and max(30 - 30, 20 - 8) == 12 and max(30 - 16, 20 - 20) == 14
    assert .5 * 40 + .5 * -10 == 15 and close(48 / pa(.1, 5), 12.66, 0.01)
    assert (95 - 58, 74000 / 37) == (37, 2000) and close(95000 / 285000 * 100, 33.33, 0.01)
    assert 480000 / 120000 == 4 and (4 * 6 + 11, 70000 / 35) == (35, 2000)
    assert 6 + 11 + 4 == 21 and close(-3400000 + 950000 * pa(.12, 5), 24538, 1)
    assert 6 * 7 / 2 == 21 and 3200000 * .25 == 800000
    assert close(10000 / (21000 / 58000), 27619.05, 0.01)
    # mock 1 (2025/2026 real paper numbers, re-asserted)
    assert close(-85 + 18 * pa(.14, 8) + 10 * pf(.14, 8), 2.01, 0.01)
    assert close((-85 + 18 * pa(.14, 8) + 10 * pf(.14, 8)) * ap(.14, 8), 0.43, 0.01)
    m1 = [-85] + [18] * 7 + [28]
    assert close(npv(.14, m1), 2.01, 0.01) and close(npv(.20, m1), -13.61, 0.01) and close(irr(m1), 0.1467, 5e-5)
    assert (120 / 6, 120 * 2 / 6) == (20.0, 40.0)
    assert close(1.10 * 1.09 - 1, 0.199, 1e-9)
    assert close(43000 / 79.8, 538.85, 0.01) and math.ceil(43000 / 79.8) == 539 and 539 * 124 == 66836
    # mock 2 fresh numbers (same format)
    assert close(-45 + 12 * pa(.12, 6) + 5 * pf(.12, 6), 6.87, 0.01)
    assert close((-45 + 12 * pa(.12, 6) + 5 * pf(.12, 6)) * ap(.12, 6), 1.67, 0.01)
    m2 = [-45] + [12] * 5 + [17]
    assert close(npv(.18, m2), -1.18, 0.01) and close(irr(m2), 0.1702, 5e-5)
    assert close(84 / 6, 14, 1e-9) and close(84 * 6 / 21, 24, 1e-9) and close(14 * .3, 4.2, 1e-9) and close(24 * .3, 7.2, 1e-9)
    assert close(1.09 * 1.07 - 1, 0.1663, 1e-9)
    assert (40 + 35 + 25 + 5, 150 - 105, 900000 + (500000 - 50000) + 250000) == (105, 45, 1600000)
    assert close(1600000 / 45, 35555.56, 0.01) and math.ceil(1600000 / 45) == 35556 and 1800000 / 45 == 40000
    assert close(1765 * 112, 197680, 1e-9) and close((260000 - 197680) / 260000 * 100, 23.97, 0.01)
    # mock 3 fresh numbers (same format)
    assert close(-60 + 15 * pa(.1, 5) + 8 * pf(.1, 5), 1.83, 0.005)
    assert close((-60 + 15 * pa(.1, 5) + 8 * pf(.1, 5)) * ap(.1, 5), 0.48, 0.005)
    m3 = [-60] + [15] * 4 + [23]
    assert close(npv(.12, m3), -1.39, 0.01) and close(irr(m3), 0.1112, 5e-5)
    assert close(-3000000 + 900000 * pa(.12, 5) + 200000 * pf(.12, 5), 357783.95, 0.01)
    assert close((-3000000 + 900000 * pa(.12, 5) + 200000 * pf(.12, 5)) * ap(.12, 5), 99252.75, 0.01)
    assert close(600000 / 1.1448 ** 3, 399910.11, 0.01)
    assert close(.25 * 45 + .5 * 10 + .25 * -25, 10, 1e-9)
    assert close(55 / pa(.1, 5), 14.51, 0.005) and close(-57.75 + 16.2 * pa(.12, 5), 0.65, 0.005)
    assert max(45 - 25, 15 - 15, 8 - -5) == 20 and close(.6 * 45 + .4 * -25, 17, 1e-9)
    assert 50 / 25 == 2 and close(20 / 40, 0.5, 1e-9)


# ---------- lonely-equation pictures (lessons 01-29) ----------

def ee_lonely02():
    s = Svg(640, 400, 'Total cost line for a fresh cost equation, fixed cost 8,000 naira plus 55 naira a unit: '
                      'the line starts at 8,000 on the cost axis and reaches 16,250 naira at 150 units')
    p = Plot(s, 95, 35, 420, 280, 0, 200, 0, 20000)
    p.axes(range(0, 201, 50), range(0, 20001, 5000), 'output (units)', 'total cost (₦)', yfmt=money)
    p.curve([(x, 8000 + 55 * x) for x in range(0, 201, 10)], PIX)
    p.dot(0, 8000, TRUE, 5); p.dot(150, 16250, ACCENT, 6)
    x0, y0 = p.P(0, 8000)
    s.text(x0 + 10, y0 - 12, 'fixed 8,000', size=12, color=TRUE, anchor='start', weight='bold')
    x1, y1 = p.P(150, 16250)
    s.text(x1 + 10, y1 - 12, '150 units: 16,250', size=12, color=ACCENT, anchor='start', weight='bold')
    s.save('ee-lonely02-costline.svg', OUT)


def ee_lonely03():
    s = Svg(640, 400, 'Average cost curve for fixed cost 9,000 naira and variable cost 28 naira a unit: average '
                      'cost is 58 naira at 300 units and 43 naira at 600 units, falling towards the 28 naira '
                      'variable cost as the fixed cost spreads thinner')
    p = Plot(s, 100, 35, 420, 280, 100, 800, 30, 120)
    p.axes(range(100, 801, 100), range(40, 121, 20), 'output (units)', 'average cost (₦)', yfmt=money)
    p.curve([(x, 28 + 9000 / x) for x in range(100, 801, 25)], PIX)
    p.curve([(100, 28), (800, 28)], GREY, width=1.5, dash='5 4')
    for x, y in ((300, 58), (600, 43)):
        p.dot(x, y, ACCENT, 6)
        px, py = p.P(x, y)
        s.text(px, py - 14, f'{x}: ₦{y}', size=12, color=ACCENT, weight='bold')
    s.save('ee-lonely03-ac.svg', OUT)


def ee_lonely05_simple():
    stacked_bars('ee-lonely05-simple.svg',
                 'Simple interest stack for 100,000 naira at 10 percent simple for 5 years: the 100,000 naira '
                 'principal plus five equal years of 10,000 naira interest, totalling 150,000 naira, interest '
                 'always worked out on the original principal',
                 [(('After 5 years',), [(100000, PIX, 'principal')] + [(10000, ORANGE, '10,000')] * 5, '150,000')],
                 170000, '₦', money)


def ee_lonely05_compound():
    assert close(200000 * fp(.09, 3), 259005.80, 0.01)
    timeline_wide('ee-lonely05-compound.svg',
                  'Compound growth of a fresh single sum: 200,000 naira invested today at 9 percent compounded '
                  'annually grows to 259,006 naira at the end of year 3, each year multiplying the whole '
                  'balance including interest already earned',
                  3, [(0, -200000, '−200,000'), (3, 259006, '+259,006')],
                  equiv='F = 259,006 at year 3', equiv_year=3)


def ee_lonely08_effective():
    vals = [(1, .18), (4, (1 + .18 / 4) ** 4 - 1), (12, (1 + .18 / 12) ** 12 - 1),
            (365, (1 + .18 / 365) ** 365 - 1), (None, math.exp(.18) - 1)]
    bars('ee-lonely08-effective.svg',
         'Effective annual rate for a nominal 18 percent as compounding frequency rises: 18.00 percent yearly, '
         'about 19.25 percent quarterly, 19.56 percent monthly and about 19.72 percent daily and continuous, '
         'levelling off at the continuous limit',
         [((f'm={m}',) if m else ('continuous',), v * 100, PIX) for m, v in vals],
         21.5, 'effective rate (%)', lambda v: f'{v:.1f}%')


def ee_lonely09_pi():
    bars('ee-lonely09-pi.svg',
         'Measuring inflation from the consumer price index: the index rises from 180 to 207, an increase of '
         '27 on a base of 180, an inflation rate of 15 percent',
         [(('Last year', '180'), 180, PIX), (('This year', '207'), 207, ORANGE)],
         230, 'price index', lambda v: f'{v:.0f}')


def ee_lonely09_combined():
    assert close(800000 / 1.188 ** 2, 566836, 1)
    timeline_wide('ee-lonely09-combined.svg',
                  'Discounting with the combined rate on fresh figures: 800,000 naira in 2 years at a real '
                  'rate of 10 percent and inflation of 8 percent uses the combined rate of 18.8 percent, '
                  'giving a present worth of 566,836 naira today',
                  2, [(2, 800000, '+800,000')], equiv='P = 566,836 today', equiv_year=0, equiv_anchor='start')


def ee_lonely11_pw():
    assert close(-1800000 + 520000 * pa(.1, 4) + 150000 * pf(.1, 4), -49218, 1)
    arrows = [(0, -1800000, '−1,800,000')] + [(t, 520000, '+520,000') for t in range(1, 5)] + [(4, 150000, '+150,000')]
    timeline_wide('ee-lonely11-pw.svg',
                  'Present worth formula on a fresh project: first cost 1,800,000 naira, benefits of 520,000 '
                  'naira for 4 years and salvage 150,000 naira at 10 percent give a present worth of minus '
                  '49,218 naira today, so this project is rejected at that MARR',
                  4, arrows, equiv='PW = −49,218 today', equiv_year=0, equiv_anchor='start')


def ee_lonely12_aw():
    assert close(-3000000 * ap(.1, 5) + 800000 + 250000 * af(.1, 5), 49557, 1)
    arrows = [(0, -3000000, '−3,000,000')] + [(t, 800000, '+800,000') for t in range(1, 6)] + [(5, 250000, '+250,000')]
    timeline_wide('ee-lonely12-aw.svg',
                  'Annual worth formula on a fresh project: first cost 3,000,000 naira spread with A/P, yearly '
                  'benefit 800,000 naira kept, salvage 250,000 naira turned into a yearly saving with A/F, '
                  'giving an annual worth of 49,557 naira a year at 10 percent over 5 years',
                  5, arrows, equiv='AW = 49,557 a year', equiv_year=0, equiv_anchor='start')


def ee_lonely13_interp():
    from engineering_economics import npv
    f = [-3000, 1200, 1200, 1200]
    assert close(npv(.09, f), 37.55, 0.01) and close(npv(.11, f), -67.54, 0.01)
    s = Svg(640, 400, 'Interpolation on a fresh project investing 3,000 naira for three yearly returns of 1,200 '
                      'naira: present worth is plus 37.55 naira at 9 percent and minus 67.54 naira at 11 '
                      'percent, so the straight line between the trials crosses zero at about 9.71 percent')
    p = Plot(s, 100, 35, 420, 280, 6, 14, -220, 220)
    p.axes(range(6, 15, 2), range(-200, 201, 100), 'discount rate (%)', 'present worth (₦)', xfmt=lambda v: f'{v}%')
    p.curve([(i / 10, npv(i / 100, f)) for i in range(60, 141, 5)], PIX)
    p.curve([(9, npv(.09, f)), (11, npv(.11, f))], ORANGE, width=4)
    for x in (9, 11):
        p.dot(x, npv(x / 100, f), ACCENT, 6)
    p.dot(9.71, 0, TRUE, 6)
    x1, y1 = p.P(9, npv(.09, f))
    s.text(x1, y1 - 14, '9%: +37.55', size=12, color=ACCENT, weight='bold')
    x2, y2 = p.P(11, npv(.11, f))
    s.text(x2 + 8, y2 + 24, '11%: −67.54', size=12, color=ACCENT, anchor='start', weight='bold')
    x3, y3 = p.P(9.71, 0)
    s.text(x3 - 8, y3 + 30, 'IRR ≈ 9.71%', size=12, color=TRUE, anchor='end', weight='bold')
    s.save('ee-lonely13-interp.svg', OUT)


def ee_lonely14_bcr():
    bars('ee-lonely14-bcr.svg',
         'Benefit-cost ratio on fresh figures: present value of benefits 27 billion naira against present '
         'value of costs 15 billion naira, a ratio of 1.8, so every naira of cost returns 1.80 naira of benefit',
         [(('PV of', 'benefits'), 27, ACCENT), (('PV of', 'costs'), 15, TRUE)],
         30, '₦ billion', lambda v: f'{v:.0f}')


def ee_lonely16_sl():
    from engineering_economics import straight_line
    bvs = book_values_check(9000000, straight_line(9000000, 1000000, 8))
    assert bvs == [9000000 - 1000000 * t for t in range(9)]
    s = Svg(640, 400, 'Straight line book value on a fresh asset costing 9,000,000 naira with salvage value '
                      '1,000,000 naira over 8 years: a yearly charge of 1,000,000 naira brings the book value '
                      'down in equal steps to exactly the salvage value')
    p = Plot(s, 110, 35, 420, 280, 0, 8, 0, 10)
    p.axes(range(0, 9), range(0, 11, 2), 'year', 'book value (₦ million)', yfmt=lambda v: f'{v:.0f}')
    p.curve([(t, b / 1e6) for t, b in enumerate(bvs)], PIX)
    for t, b in enumerate(bvs):
        p.dot(t, b / 1e6, PIX, 4)
    xs, ys = p.P(8, 1)
    s.line(p.left, ys, p.left + p.w, ys, color=GREY, width=1.2, dash='5 4')
    s.text(p.left + 8, ys - 7, 'salvage 1m', size=11, color=GREY, anchor='start', weight='bold')
    s.save('ee-lonely16-sl.svg', OUT)


def ee_lonely17_syd():
    from engineering_economics import syd
    ch = syd(3600000, 600000, 6)
    assert [round(d, 2) for d in ch] == [857142.86, 714285.71, 571428.57, 428571.43, 285714.29, 142857.14]
    bars('ee-lonely17-syd.svg',
         'Sum-of-the-years digits charges on a fresh 3,600,000 naira asset with salvage 600,000 naira over 6 '
         'years: digits sum to 21, so charges are fractions 6/21 down to 1/21 of 3,000,000 naira, from '
         '857,143 naira down to 142,857 naira',
         [((f'Year {t}',), c, PIX) for t, c in enumerate(ch, 1)],
         950000, '₦', money)


def ee_lonely18_cf():
    bars('ee-lonely18-cf.svg',
         'Annual cash flow formula on fresh figures in example units: sales 800 less expenses 500 give gross '
         'profit 300, depreciation 100 at a 30 percent tax rate gives net profit 140, and cash flow is 240 '
         'after adding depreciation back, matching 300 times 0.7 plus 100 times 0.3',
         [(('Gross', 'profit'), 300, PIX), (('Net', 'profit'), 140, ORANGE), (('Cash', 'flow'), 240, ACCENT)],
         340, '₦ (example units)', money)


def ee_lonely21_curve():
    b = math.log(.9) / math.log(2)
    s = Svg(640, 400, 'Learning curve on a fresh 90 percent rate with first unit 250 hours: hours per unit fall '
                      'along Y equals 250 X to the power minus 0.152, reaching about 165 hours at unit 16, '
                      'each doubling of output cutting hours to 90 percent')
    p = Plot(s, 100, 35, 420, 280, 1, 16, 140, 260)
    p.axes(range(1, 17, 3), range(140, 261, 30), 'cumulative units built', 'hours per unit')
    p.curve([(x / 2, 250 * (x / 2) ** b) for x in range(2, 33)], PIX)
    for x in (1, 2, 4, 8, 16):
        p.dot(x, 250 * x ** b, ACCENT, 5)
    s.text(*p.P(10, 250 * 10 ** b + 8), 'unit 10: about 176 hours', size=12, color=ACCENT, weight='bold')
    s.save('ee-lonely21-curve.svg', OUT)


# ---------- sketch answer pictures for the papers ----------

def ee_cp1_cashflow():
    assert (3000 + 420, 3000 + 210) == (3420, 3210)
    timeline_wide('ee-cp1-cashflow.svg',
                  'Checkpoint cash flow diagram: borrowing 6,000 naira at 7 percent, an upward arrow of 6,000 '
                  'at year 0, downward repayments of 3,420 at the end of year 1 (half principal plus interest '
                  'on the full 6,000) and 3,210 at the end of year 2 (half principal plus interest on the '
                  '3,000 still owed), from the borrower side',
                  2, [(0, 6000, '+6,000'), (1, -3420, '−3,420'), (2, -3210, '−3,210')])


def ee_cp2_bv():
    from engineering_economics import straight_line, double_declining
    sl = book_values_check(10000000, straight_line(10000000, 2000000, 5))
    dd = book_values_check(10000000, double_declining(10000000, 2000000, 5))
    assert sl == [10000000, 8400000, 6800000, 5200000, 3600000, 2000000]
    assert dd == [10000000, 6000000, 3600000, 2160000, 2000000, 2000000]
    s = Svg(640, 400, 'Book value sketch answer for a 10,000,000 naira asset with salvage 2,000,000 naira over '
                      '5 years: straight line falls in equal 1,600,000 steps to salvage at year 5, while double '
                      'declining balance falls 10, 6, 3.6, 2.16 million then stops at the 2,000,000 salvage '
                      'floor from year 4')
    p = Plot(s, 110, 35, 420, 280, 0, 5, 0, 11)
    p.axes(range(0, 6), range(0, 11, 2), 'year', 'book value (₦ million)', yfmt=lambda v: f'{v:.0f}')
    p.curve([(t, b / 1e6) for t, b in enumerate(sl)], PIX)
    p.curve([(t, b / 1e6) for t, b in enumerate(dd)], ORANGE)
    for t, b in enumerate(sl):
        p.dot(t, b / 1e6, PIX, 4)
    for t, b in enumerate(dd):
        p.dot(t, b / 1e6, ORANGE, 4)
    xs, ys = p.P(5, 2)
    s.line(p.left, ys, p.left + p.w, ys, color=GREY, width=1.2, dash='5 4')
    s.text(p.left + 8, ys - 7, 'salvage floor 2m', size=11, color=GREY, anchor='start', weight='bold')
    s.text(*p.P(3.4, 8.6), 'straight line', size=12, color=PIX, weight='bold')
    s.text(*p.P(3.4, 4.6), 'double declining', size=12, color=DARKORANGE, weight='bold')
    s.save('ee-cp2-bv.svg', OUT)


def ee_cp3_be_chart():
    assert 70000 / 35 == 2000
    s = Svg(660, 420, 'Break-even chart answer for price 90, variable cost 55 and fixed cost 70,000 naira: '
                      'revenue and total cost cross at 2,000 units, with budgeted sales of 2,500 units beyond '
                      'break-even giving a margin of safety of 500 units')
    p = Plot(s, 105, 35, 430, 290, 0, 3000, 0, 300000)
    p.axes(range(0, 3001, 500), range(0, 300001, 100000), 'units', 'naira', yfmt=money)
    p.curve([(0, 70000), (3000, 70000)], GREY, dash='6 4')
    p.curve([(x, 70000 + 55 * x) for x in (0, 3000)], TRUE)
    p.curve([(0, 0), (3000, 90 * 3000)], PIX)
    p.dot(2000, 180000, INK, 6)
    x, y = p.P(2000, 180000)
    s.text(x - 10, y - 12, 'break-even 2,000 units', size=12, anchor='end', weight='bold')
    xs, _ = p.P(2500, 0)
    s.line(xs, p.top + 30, xs, p.top + p.h, color=ORANGE, width=1.5, dash='4 3')
    s.text(*p.P(2500, 40000), 'budget 2,500', size=12, color=DARKORANGE, weight='bold')
    s.save('ee-cp3-be-chart.svg', OUT)


def ee_mock2_be_chart():
    assert close(1600000 / 45, 35555.56, 0.01) and math.ceil(1600000 / 45) == 35556
    s = Svg(660, 420, 'Break-even chart answer for price 150, variable cost 105 and fixed cost 1,600,000 naira: '
                      'revenue and total cost cross at 35,556 units (35,555.6 exactly), with the target-profit '
                      'point for 200,000 naira profit at 40,000 units beyond it')
    p = Plot(s, 105, 35, 430, 290, 0, 45000, 0, 7000000)
    p.axes(range(0, 45001, 10000), range(0, 7000001, 2000000), 'units', 'naira', yfmt=money)
    p.curve([(0, 1600000), (45000, 1600000)], GREY, dash='6 4')
    p.curve([(x, 1600000 + 105 * x) for x in (0, 45000)], TRUE)
    p.curve([(0, 0), (45000, 150 * 45000)], PIX)
    p.dot(1600000 / 45, 150 * 1600000 / 45, INK, 6)
    p.dot(40000, 150 * 40000, ACCENT, 6)
    x, y = p.P(1600000 / 45, 150 * 1600000 / 45)
    s.text(x - 12, y + 28, 'break-even 35,556 units', size=12, anchor='end', weight='bold')
    x2, y2 = p.P(40000, 150 * 40000)
    s.text(x2 + 10, y2 - 14, 'target 40,000', size=12, color=ACCENT, anchor='start', weight='bold')
    s.save('ee-mock2-be-chart.svg', OUT)

def ee_mock3_equilibrium():
    assert close((120 - 30) / 5, 18, 1e-9) and 120 - 3 * 18 == 66
    s = Svg(640, 400, 'Equilibrium sketch answer for demand Qd equals 120 minus 3P and supply Qs equals 30 '
                      'plus 2P: the curves cross at price 18 and quantity 66')
    p = Plot(s, 95, 35, 420, 280, 0, 110, 0, 32)
    p.axes(range(0, 111, 25), range(0, 33, 8), 'quantity', 'price')
    p.curve([(120, 0), (0, 40)], PIX)
    p.curve([(30, 0), (94, 32)], ORANGE)
    p.dot(66, 18, INK, 6)
    x, y = p.P(66, 18)
    s.text(x - 10, y + 24, 'equilibrium (66, 18)', size=12, anchor='end', weight='bold')
    s.text(*p.P(96, 5), 'D', size=14, color=PIX, weight='bold')
    s.text(*p.P(82, 26), 'S', size=14, color=DARKORANGE, weight='bold')
    s.save('ee-mock3-equilibrium.svg', OUT)


if __name__ == '__main__':
    check_sweep_numbers_30_38()
    ee_lonely02()
    ee_lonely03()
    ee_lonely05_simple()
    ee_lonely05_compound()
    ee_lonely08_effective()
    ee_lonely09_pi()
    ee_lonely09_combined()
    ee_lonely11_pw()
    ee_lonely12_aw()
    ee_lonely13_interp()
    ee_lonely14_bcr()
    ee_lonely16_sl()
    ee_lonely17_syd()
    ee_lonely18_cf()
    ee_lonely21_curve()
    ee_cp1_cashflow()
    ee_cp2_bv()
    ee_cp3_be_chart()
    ee_mock2_be_chart()
    ee_mock3_equilibrium()
