"""Draw the pictures for ECN 451 Mock Exam 2 (the real 2024/2025 GEG 501 paper), and check every number and mark in it.

    python3 scripts/diagrams/ecn451_mocks.py      # run from the vault root

The paper is old-unilag-systems-engineering/500l/ecn-451-mock-exam-2.md. Mocks 1 (2025/2026), 3 and 4 (ours) are
checked by engineering_economics_sweep.py. Output: engineering-economics/images/ecn451-m2-*.svg.
"""
import os
import re
import sys
from fractions import Fraction as Fr

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from engineering_economics_ecn451 import OUT, cash_flow, payback, syd  # noqa: E402
from svgkit import ACCENT, GRID, INK, PIX, TRUE, Svg  # noqa: E402
from systems_simulation import Plot  # noqa: E402

PAPER = 'old-unilag-systems-engineering/500l/ecn-451-mock-exam-2.md'
FLOWS = [-4_000_000, 780_000, 1_180_000, 1_080_000, 1_380_000, 1_380_000]
PLANNED, WITH_COST = [90_000, 120_000, 140_000, 70_000], [90_000, 70_000, 140_000, 70_000]
A = [[6, 4], [1, 2], [-1, 1], [0, 1]]
B, C = [24, 6, 1, 2], [5, 4]


def ac(q):
    return q * q - 21 * q + 500


def mc(q):
    return 3 * q * q - 42 * q + 500


# ================================================================ pictures

def simplex_path():
    s = Svg(620, 400, 'The allowed region and the path of the simplex method: (0, 0) with Z 0, then (4, 0) with Z 20, '
                      'then (3, 1.5) with Z 21')
    p = Plot(s, 70, 40, 510, 290, 0, 5, 0, 3)
    p.axes(range(6), range(4), 'X₁', 'X₂')
    corners = [(0, 0), (4, 0), (3, 1.5), (2, 2), (1, 2), (0, 1)]
    for x, y in corners:
        assert all(a * x + b * y <= c + 1e-9 for (a, b), c in zip(A, B)), (x, y)
    s.path('M ' + ' L '.join('%.1f %.1f' % p.P(*c) for c in corners) + ' Z', PIX, fill='#dbeafe')
    p.curve([(0, 0), (4, 0), (3, 1.5)], ACCENT, width=5)
    for n, (c, dx, dy) in enumerate((((0, 0), 12, -14), ((4, 0), 12, -14), ((3, 1.5), 14, -8)), 1):
        p.dot(*c, TRUE if n == 3 else ACCENT, 7)
        x, y = p.P(*c)
        s.text(x + dx, y + dy, f'{n}. Z = {5 * c[0] + 4 * c[1]:g}', size=14, anchor='start', weight='bold',
               color=TRUE if n == 3 else ACCENT)
    x, y = p.P(3, 1.5)
    s.text(x + 14, y + 10, 'best: (3, 1.5)', size=12, anchor='start', color=TRUE)
    x, y = p.P(1.3, 1)
    s.text(x, y, 'allowed answers', size=13, color='#1d4ed8')
    s.save('ecn451-m2-simplex-path.svg', OUT)


def npv_flows():
    cash_flow('ecn451-m2-npv-flows.svg', 'Cash flow diagram of the project: 4 million naira down today and net money in '
              'at the end of years 1 to 5', [(y, v, '') for y, v in enumerate(FLOWS)], 'Net flows of the project', 170)


def payback_lines():
    s = Svg(640, 370, 'Money recovered by year: as planned it passes 400,000 naira at about 3.71 years; with the extra '
                      '50,000 naira cost it reaches only 370,000 naira in 4 years')
    p = Plot(s, 90, 40, 510, 260, 0, 4, 0, 500_000)
    p.axes(range(5), range(0, 500_001, 100_000), 'year', '', yfmt=lambda v: f'{v:,}')
    p.curve([(0, 400_000), (4, 400_000)], TRUE, dash='7 5')
    s.text(p.left + 8, p.P(0, 400_000)[1] - 8, '₦400,000 to recover', size=12, color=TRUE, anchor='start')
    for flows, col, lab, at, dy in ((PLANNED, ACCENT, 'as planned', 2, -12), (WITH_COST, PIX, 'with the extra cost', 2, 26)):
        pts = [(y, sum(flows[:y])) for y in range(5)]
        p.curve(pts, col)
        for q in pts:
            p.dot(*q, col)
        x, y = p.P(*pts[at])
        s.text(x + (-8 if dy < 0 else 8), y + dy, lab, size=13, color=col, weight='bold', anchor='end' if dy < 0 else 'start')
    t = payback([-400_000] + PLANNED)
    p.dot(t, 400_000, TRUE, 6)
    s.text(p.P(t, 0)[0] - 6, p.P(0, 400_000)[1] - 12, f'{t:.2f} years', size=13, color=TRUE, weight='bold', anchor='end')
    s.save('ecn451-m2-payback.svg', OUT)


def ac_mc():
    s = Svg(620, 390, 'Average and marginal cost against output: they cross at output 10.5 and cost 389.75, the lowest '
                      'point of average cost')
    p = Plot(s, 80, 40, 490, 280, 0, 18, 300, 700)
    p.axes(range(0, 19, 3), range(300, 701, 100), 'output Q', 'cost for each unit')
    p.curve([(q / 10, ac(q / 10)) for q in range(0, 181)], PIX, width=3)
    top = next(q / 10 for q in range(105, 200) if mc(q / 10) > 700) - 0.1
    p.curve([(q / 10, mc(q / 10)) for q in range(0, int(top * 10) + 1)], '#ea580c', width=3)
    p.dot(10.5, 389.75, TRUE, 7)
    x, y = p.P(10.5, 389.75)
    s.line(x, y, x, p.top + p.h, color=TRUE, dash='5 4')
    s.text(x + 14, y + 26, 'MC = AC = 389.75', size=13, color=TRUE, weight='bold', anchor='start')
    s.text(x + 14, y + 42, 'at Q = 10.5', size=12, color=TRUE, anchor='start')
    s.text(p.P(16.2, 0)[0], p.P(0, ac(16.2))[1] - 12, 'AC', size=15, color=PIX, weight='bold')
    s.text(p.P(15, 0)[0] - 22, p.P(0, mc(15))[1], 'MC', size=15, color='#ea580c', weight='bold')
    s.save('ecn451-m2-ac-mc.svg', OUT)


def break_even():
    s = Svg(640, 380, 'Break-even chart of the water factory: revenue and total cost cross at 4,000 bags and 1.6 million naira')
    p = Plot(s, 90, 40, 510, 270, 0, 6000, 0, 2500)
    p.axes(range(0, 6001, 1000), range(0, 2501, 500), 'bags sold in a month', 'thousands of naira', xfmt=lambda v: f'{v:,}',
           yfmt=lambda v: f'{v:,}')
    p.curve([(0, 600), (6000, 2100)], TRUE)
    p.curve([(0, 0), (6000, 2400)], ACCENT)
    p.dot(4000, 1600, INK, 7)
    x, y = p.P(4000, 1600)
    s.text(x - 12, y - 12, 'break-even: 4,000 bags', size=13, weight='bold', anchor='end')
    x5, _ = p.P(5000, 0)
    s.line(x5, p.top, x5, p.top + p.h, dash='5 4')
    s.text(x5, p.top - 8, 'expected: 5,000', size=12)
    s.text(p.P(1500, 0)[0], p.P(0, 975)[1] - 12, 'total cost', size=13, color=TRUE, weight='bold')
    s.text(p.P(1700, 0)[0], p.P(0, 680)[1] + 26, 'revenue', size=13, color=ACCENT, weight='bold')
    s.save('ecn451-m2-break-even.svg', OUT)


def two_diagrams():
    s = Svg(700, 330, 'The bus: 10 million down, then 4 million up each year. The generator: 10 million down, 2 million down '
                      'each year and 1 million up in year 4')
    k, base = 12, 130
    for left, head, sub, flows in ((40, 'Revenue-dominated: a bus', 'most arrows point up', [(0, -10)] + [(y, 4) for y in range(1, 5)]),
                                   (380, 'Cost-dominated: a generator', 'most arrows point down',
                                    [(0, -10)] + [(y, -2) for y in range(1, 5)] + [(4, 1)])):
        s.text(left + 140, 26, head, size=14, weight='bold')
        s.text(left + 140, 44, sub, size=12, color='#374151')
        s.line(left, base, left + 280, base, width=2)
        for y in range(5):
            s.line(left + 15 + 60 * y, base - 4, left + 15 + 60 * y, base + 4)
            s.text(left + 15 + 60 * y - 8, base + (15 if y and flows[1][1] > 0 else -8), y, size=12, anchor='end', color='#374151')
        for y, v in flows:
            x, tip, col = left + 15 + 60 * y, base - k * v, ACCENT if v > 0 else TRUE
            d = 1 if v > 0 else -1
            s.line(x, base, x, tip + 8 * d, color=col, width=3)
            s.path(f'M {x - 6} {tip + 9 * d} L {x + 6} {tip + 9 * d} L {x} {tip} Z', col, 1, fill=col)
            s.text(x + (4 if v == 1 else 0), tip + (-7 if v > 0 else 17), f'₦{abs(v)}m', size=12, color=col, weight='bold')
    s.line(350, 30, 350, 290, color=GRID)
    s.text(350, 318, 'up = money in, down = money out', size=12, color='#374151')
    s.save('ecn451-m2-two-diagrams.svg', OUT)


# ================================================================ checks

def tableaux():
    """Every tableau of the simplex method, as (basis, rows with the Z row last)."""
    rows = [[Fr(v) for v in a] + [Fr(i == j) for j in range(4)] + [Fr(b)] for i, (a, b) in enumerate(zip(A, B))]
    rows.append([Fr(-c) for c in C] + [Fr(0)] * 5)
    names, basis = ['X_1', 'X_2', 'S_1', 'S_2', 'S_3', 'S_4'], ['S_1', 'S_2', 'S_3', 'S_4']
    out = [(basis[:], [r[:] for r in rows])]
    while min(rows[-1][:-1]) < 0:
        col = min(range(6), key=lambda j: rows[-1][j])
        row = min((i for i in range(4) if rows[i][col] > 0), key=lambda i: rows[i][-1] / rows[i][col])
        rows[row] = [v / rows[row][col] for v in rows[row]]
        for i in range(5):
            if i != row:
                rows[i] = [v - rows[i][col] * w for v, w in zip(rows[i], rows[row])]
        basis[row] = names[col]
        out.append((basis[:], [r[:] for r in rows]))
    return out


def check_simplex(q):
    tabs = re.findall(r'^\| Basis .*\n\| ---.*\n((?:\|.*\n)+)', q, re.M)
    want = tableaux()
    assert len(tabs) == len(want) == 3
    for text, (basis, rows) in zip(tabs, want):
        cells = [[c.strip().strip('*$').replace('−', '-') for c in ln.strip('|').split('|')] for ln in text.strip().split('\n')]
        got = {c[0]: [Fr(v) for v in c[1:8]] for c in cells}
        assert got == dict(zip(basis + ['Z'], rows)), (got, basis)
        ratios = {c[0]: c[8] for c in cells if len(c) > 9 or (len(c) == 9 and c[8])}
        col = min(range(6), key=lambda j: rows[-1][j])
        if rows[-1][col] < 0:
            for b, r in zip(basis, rows):
                if r[col] > 0:
                    assert abs(float(ratios[b].split('=')[1].strip(' *')) - float(r[-1] / r[col])) < 1e-9, b
    best = dict(zip(want[-1][0] + ['Z'], (r[-1] for r in want[-1][1])))
    assert best == {'X_1': 3, 'X_2': Fr(3, 2), 'S_3': Fr(5, 2), 'S_4': Fr(1, 2), 'Z': 21}


def check_money(text):
    pv = [f / 1.12 ** n for n, f in enumerate(FLOWS)]
    assert [round(1.12 ** -n, 6) for n in range(1, 6)] == [0.892857, 0.797194, 0.71178, 0.635518, 0.567427]
    for n in range(1, 6):
        assert f'| {n} | {FLOWS[n] // 1000:,} | {1.12 ** -n:.6f} | {pv[n] / 1000:.2f} |' in text, n
    npv = sum(pv)
    extra = 250_000 / 1.12 + 500_000 / 1.12 ** 3
    assert (round(npv), round(sum(pv[1:]) / 1000, 2), round(extra), round(npv - extra)) == (65904, 4065.90, 579104, -513200)
    assert npv / 4_000_000 < 0.02
    assert round(1.4 ** 0.2, 4) == 1.0696
    dep = syd(200_000, 40_000, 3)
    before = [i - d for i, d in zip((70_000, 90_000, 100_000), dep)]
    tax = [0.35 * b for b in before]
    after = [b - t for b, t in zip(before, tax)]
    for name, vals in (('Depreciation', dep), ('Profit before tax', before), ('Tax at 35%', tax), ('Profit after tax', after)):
        row = re.search(rf'^\| {name} \| (.+) \|$', text, re.M).group(1).replace('−', '-').replace('*', '').replace(',', '')
        assert [int(c) for c in row.split('|')] == [round(v) for v in vals] + [round(sum(vals))], name
    carried = 0.35 * (before[0] + before[1]) + tax[2]        # loss carried forward: the same total tax
    assert abs(carried - 35_000) < 1e-6 and round(sum(after)) == 65_000
    avg = sum(after) / 3
    assert (round(avg), f'{avg / 1200:.2f}', f'{avg / 2000:.2f}') == (21667, '18.06', '10.83')
    left = 400_000
    for y, f in enumerate(PLANNED[:3], 1):
        left -= f
        assert f'| {f + 30_000:,} | 30,000 | {f:,} | {left:,} |' in text, y
    assert left == 50_000 and round(payback([-400_000] + PLANNED), 2) == 3.71 and round(12 * 5 / 7) == 9
    assert sum(PLANNED) == 420_000 and sum(WITH_COST) == 370_000 and payback([-400_000] + WITH_COST) is None
    h = 1e-5
    for q in (1.0, 2.0, 5.0):
        tc = lambda x: 1.6 * x ** 3 + 4 * x ** 2 + 6  # noqa: E731
        assert abs(tc(q) / q - (1.6 * q * q + 4 * q + 6 / q)) < 1e-9
        assert abs((tc(q + h) - tc(q - h)) / (2 * h) - (4.8 * q * q + 8 * q)) < 1e-4
    assert ac(10.5) == mc(10.5) == 389.75 and ac(10.4) > 389.75 < ac(10.6)
    assert (10.5 ** 2, 21 * 10.5, 3 * 10.5 ** 2, 42 * 10.5) == (110.25, 220.5, 330.75, 441)
    assert 600_000 / (400 - 250) == 4000 and (5000 - 4000) / 5000 == 0.2
    assert (400 * 4000, 600_000 + 250 * 5000, 400 * 5000) == (1_600_000, 1_850_000, 2_000_000)
    pa, pf = (1 - 1.09 ** -6) / 0.09, 1.09 ** -6
    total = 45_000 * pa + 40_000 * pf
    assert (round(pa, 6), round(45_000 * pa), round(40_000 * pf), round(total)) == (4.485919, 201866, 23851, 225717)
    assert f'{total / 180_000:.2f}' == '1.25' and round(total) - 180_000 == 45_717


def check_paper():
    with open(PAPER) as f:
        text = f.read()
    for bit in ('minutes: 120\n', 'choose: 3\n', 'out of 70 marks', '**2 hours**'):
        assert bit in text, bit
    qs = re.split(r'^## (?:Question \d|About.*)\n', text, flags=re.M)[1:]
    assert [[int(m) for m in re.findall(r'<!-- q: [^\n]*marks="(\d+)"', q)] for q in qs] == [
        [2, 8, 20], [10, 4, 6], [10, 6, 4], [4, 6, 6, 4], [6, 4, 10], []]
    ids = re.findall(r'<!-- q: \w+ id="([0-9a-f]{8})"', text)
    assert len(ids) == len(set(ids)) == 16, 'question ids'
    parts = re.findall(r'marks="(\d+)" -->\n(.*?)<details><summary>Solution</summary>(.*?)</details>', text, re.S)
    assert len(parts) == 16
    for m, body, sol in parts:
        assert re.findall(r'\((\d+) marks?\)', body) == [m], body[:80]
        given = [int(x) for x in re.findall(r'\((\d+) marks?[):]', sol)]
        if 'can last (2 marks):' in sol:
            given.remove(2)                                  # that heading's 2 marks are the two points under it
        assert sum(given) == int(m), (body[:80], given)
        assert '**Revise:**' in sol
        for block in re.findall(r'\\begin\{aligned\}\n(.*?)\n\\end', sol, re.S):
            lines = block.split('\n')
            if '&&' not in block:
                continue                                     # the standard-form equations, not a calculation
            assert '&&' not in lines[-1] and all('&&' in ln for ln in lines[:-1]), lines   # the answer has no note
    for img in re.findall(r'\]\(\.\./\.\./([^)]+\.svg)\)', text):
        assert os.path.exists(img), img
    for link in re.findall(r'\[\[([^|\]#]+)', text):
        assert os.path.exists(link + '.md'), link
    check_simplex(qs[0])
    check_money(text)


if __name__ == '__main__':
    for draw in (simplex_path, npv_flows, payback_lines, ac_mc, break_even, two_diagrams):
        draw()
    check_paper()
    print('all ECN 451 Mock 2 numbers check out')
