"""Check the formulas in the first two Excel lessons, then draw their pictures (and two for descriptive statistics).

    python3 scripts/diagrams/excel_basics.py          # check with Python, and draw
    python3 scripts/diagrams/excel_basics.py --calc   # also work every formula out in LibreOffice Calc (a few seconds)

Run from the vault root. Output: excel/images/xl-*.svg, mathematics/images/desc-*.svg.
"""
import csv
import html
import math
import os
import re
import statistics as st
import subprocess
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from svgkit import ACCENT, GRID, INK, TRUE, Svg  # noqa: E402

OUT = 'excel/images'
BLUE, ORANGE, GREEN, HEAD, GREY = '#2563eb', '#d97706', ACCENT, '#eef2f7', '#6b7280'

SHOP = [('Meat pie', 500, 40), ('Puff-puff', 100, 150), ('Chin chin', 300, 25), ('Zobo', 400, 30)]
SCORES = [('Ada', 62), ('Bola', 45), ('Chidi', 71), ('Dayo', 38), ('Efe', 55), ('Funmi', 45), ('Gozie', 84), ('Hauwa', 40)]
DICE = [8, 12, 9, 11, 7, 13]
TIMES = [23, 41, 15, 30, 27, 12, 52, 35, 21, 46, 18, 34, 23]


# ------------------------------------------------------------------ LibreOffice
def calc(cells):
    """cells: {'A1': number, text, or '=FORMULA'} -> {'A1': what Calc shows}, worked out by LibreOffice."""
    rows = max(int(''.join(c for c in k if c.isdigit())) for k in cells)
    body = ''
    for r in range(1, rows + 1):
        body += '<table:table-row>'
        for c in 'ABCDEFGHIJKL':
            v = cells.get(f'{c}{r}')
            if v is None:
                body += '<table:table-cell/>'
            elif isinstance(v, str) and v.startswith('='):
                # inside a file, functions newer than Excel 2007 carry a hidden _xlfn. prefix
                v = re.sub(r'\b([A-Z]+\.(?:S\.)?[A-Z]+)\(', r'_xlfn.\1(', v)
                body += f'<table:table-cell table:formula="msoxl:{html.escape(v, quote=True)}"/>'
            elif isinstance(v, str):
                body += f'<table:table-cell office:value-type="string"><text:p>{html.escape(v)}</text:p></table:table-cell>'
            else:
                body += f'<table:table-cell office:value-type="float" office:value="{v}"/>'
        body += '</table:table-row>'
    ns = ' '.join(f'xmlns:{n}="urn:oasis:names:tc:opendocument:xmlns:{n}:1.0"' for n in ('office', 'table', 'text'))
    ns += ' xmlns:msoxl="http://schemas.microsoft.com/office/excel/formula"'
    doc = (f'<?xml version="1.0" encoding="UTF-8"?><office:document {ns} office:version="1.2" '
           'office:mimetype="application/vnd.oasis.opendocument.spreadsheet"><office:body><office:spreadsheet>'
           f'<table:table table:name="S">{body}</table:table></office:spreadsheet></office:body></office:document>')
    with tempfile.TemporaryDirectory() as d:
        with open(f'{d}/t.fods', 'w') as f:
            f.write(doc)
        # its own profile folder, so an open LibreOffice window is never touched; last token False = full precision
        subprocess.run(['soffice', f'-env:UserInstallation=file://{d}/profile', '--headless', '--convert-to',
                        'csv:Text - txt - csv (StarCalc):44,34,76,1,,0,false,false', '--outdir', d, f'{d}/t.fods'],
                       check=True, capture_output=True, timeout=60)
        with open(f'{d}/t.csv', encoding='utf-8') as f:
            got = list(csv.reader(f))
    return {k: got[int(k[1:]) - 1]['ABCDEFGHIJKL'.index(k[0])] for k in cells}


def verify(cases, data):
    """cases: [(formula, expected)]; each is put in its own row of column L beside the data."""
    cells = dict(data)
    for i, (f, _) in enumerate(cases):
        cells[f'L{i + 1}'] = f
    got = calc(cells)
    for i, (f, want) in enumerate(cases):
        g = got[f'L{i + 1}']
        number = isinstance(want, (int, float)) and not g.startswith(('#', 'Err'))
        ok = abs(float(g) - want) < 6e-5 if number else g == want
        assert ok, (f, 'Calc shows', g, 'expected', want)
    return len(cases)


def binom(k, n, p):
    return math.comb(n, k) * p ** k * (1 - p) ** (n - k)


def phi(z):
    return (1 + math.erf(z / math.sqrt(2))) / 2


def check():
    xs = [s for _, s in SCORES]
    assert (sum(xs), st.mean(xs), st.median(xs), st.mode(xs), min(xs), max(xs)) == (440, 55, 50, 45, 38, 84)
    assert (sum(x >= 40 for x in xs), sum(40 <= x < 60 for x in xs), sum(x >= 60 for x in xs)) == (7, 4, 3)
    assert sum((x - 55) ** 2 for x in xs) == 1860 and st.pvariance(xs) == 232.5
    assert sum(DICE) == 60 and sorted(TIMES)[6] == 27 == st.median(TIMES)
    assert [p * n for _, p, n in SHOP] == [20000, 15000, 7500, 12000]


def check_calc():
    data = {f'A{i + 2}': n for i, (n, _) in enumerate(SCORES)}
    data |= {f'B{i + 2}': s for i, (_, s) in enumerate(SCORES)}
    data |= {'C1': 6, 'C2': 4, 'C3': 8, 'D4': 18, 'G1': 0.075, 'E1': 1.4, 'E2': 1.4}
    data |= {f'F{i + 1}': v for i, v in enumerate((4, 9, 7, 12, 3))}
    data |= {f'H{i + 1}': v for i, v in enumerate((15, 50, 32, 50, 8, 71))}
    data |= {f'I{i + 2}': p for i, (_, p, _) in enumerate(SHOP)}
    data |= {f'J{i + 2}': n for i, (_, _, n) in enumerate(SHOP)}
    n = verify([
        ('=I2*J2', 20000), ('=600*40', 24000), ('=I2*J2*$G$1', 1500), ('=I3*J3*$G$1', 1125), ('=I4*J4*$G$1', 562.5),
        ('=I5*J5*$G$1', 900), ('=I3*J3*G2', 0), ('=2+3*4', 14), ('=(2+3)*4', 20), ('=12/(2*3)', 2), ('=12/2*3', 18),
        ('=-2^2', 4), ('=-(2^2)', -4), ('=7/2', 3.5), ('=7^2', 49), ('=5+3*6', 23), ('=(C1-C2)/C3', 0.25), ('=8/60', 0.1333),
        ('=11/60', 0.18333), ('=7/60', 0.11667), ('=13/60', 0.21667),
        ('=SUM(B2:B9)', 440), ('=AVERAGE(B2:B9)', 55), ('=MEDIAN(B2:B9)', 50), ('=MODE.SNGL(B2:B9)', 45), ('=MIN(B2:B9)', 38),
        ('=MAX(B2:B9)', 84), ('=COUNT(B2:B9)', 8), ('=COUNTA(A2:A9)', 8), ('=COUNTIF(B2:B9,">=40")', 7),
        ('=COUNTIF(B2:B9,">=40")-COUNTIF(B2:B9,">=60")', 4), ('=IF(B2>=40,"Pass","Fail")', 'Pass'),
        ('=IF(B5>=40,"Pass","Fail")', 'Fail'), ('=IF(B9>=40,"Pass","Fail")', 'Pass'), ('=ROUND(10000/3,2)', 3333.33),
        ('=ROUND(10000/3,0)', 3333), ('=ROUND(10000/3,-2)', 3300), ('=SUM(E1:E2)', 2.8), ('=VAR.S(B2:B9)', 1860 / 7),
        ('=VAR.P(B2:B9)', 232.5), ('=STDEV.S(B2:B9)', math.sqrt(1860 / 7)), ('=FACT(5)', 120), ('=PERMUT(5,2)', 20),
        ('=COMBIN(5,2)', 10), ('=COMBIN(7,3)', 35), ('=BINOM.DIST(3,10,0.5,FALSE)', 0.11719),
        ('=BINOM.DIST(3,10,0.5,TRUE)', 0.17188), ('=POISSON.DIST(2,3,FALSE)', 0.22404), ('=NORM.DIST(185,170,10,TRUE)', 0.93319),
        ('=1-NORM.DIST(185,170,10,TRUE)', 0.06681), ('=MEDIAN(F1:F5)', 7), ('=COUNTIF(H1:H6,">=50")', 3),
        ('=IF(D4>18,"High","Low")', 'Low')], data)
    print(f'LibreOffice Calc agrees with all {n} formulas')


# ------------------------------------------------------------------ drawing
class Sheet:
    """A small picture of a spreadsheet. rows are lists of cell texts, starting at A1."""

    def __init__(self, s, x, y, widths, rows, first='A', rh=28):
        self.s, self.x, self.y, self.w, self.rh, self.first = s, x, y, widths, rh, first
        n = len(rows)
        s.rect(x, y, 34 + sum(widths), rh, HEAD)
        s.rect(x, y, 34, rh * (n + 1), HEAD)
        for c, w in enumerate(widths):
            s.text(self.cx(c) + w / 2, y + 19, chr(ord(first) + c), size=12.5, color=GREY, weight='600')
        for r, row in enumerate(rows):
            s.text(x + 17, y + rh * (r + 1) + 19, r + 1, size=12.5, color=GREY, weight='600')
            for c, v in enumerate(row):
                if v == '':
                    continue
                num = isinstance(v, (int, float))
                right = num or (isinstance(v, str) and v[:1] in '0123456789' and v[:1] != '')
                s.text(self.cx(c) + (widths[c] - 8 if right else 8), y + rh * (r + 1) + 19, v, size=13,
                       anchor='end' if right else 'start', weight='700' if r == 0 and not num else 'normal')
        for r in range(n + 2):
            s.line(x, y + rh * r, x + 34 + sum(widths), y + rh * r, color=GRID, width=1)
        for c in range(len(widths) + 1):
            s.line(self.cx(c), y, self.cx(c), y + rh * (n + 1), color=GRID, width=1)
        s.line(x, y, x, y + rh * (n + 1), color=GRID, width=1)

    def cx(self, c):
        return self.x + 34 + sum(self.w[:c])

    def mark(self, addr, color, fill=False, to=None):
        c, r = ord(addr[0]) - ord(self.first), int(addr[1:])
        r2 = int(to[1:]) if to else r
        c2 = ord(to[0]) - ord(self.first) if to else c
        self.s.rect(self.cx(c), self.y + self.rh * r, sum(self.w[c:c2 + 1]), self.rh * (r2 - r + 1), color if fill else 'none',
                    stroke=color, width=2.4, opacity=0.14 if fill else 1)


def bar(s, x, y, w, cell, f):
    s.rect(x, y, 56, 26, '#ffffff', GRID)
    s.text(x + 28, y + 18, cell, size=12.5, weight='600')
    s.rect(x + 62, y, w - 62, 26, '#ffffff', GRID)
    s.text(x + 72, y + 18, f, size=13.5, anchor='start', color=BLUE, weight='600')


def draw_two():
    head = ['Item', 'Price', 'Sold']
    s = Svg(400, 192, 'The data typed in')
    Sheet(s, 15, 12, [120, 100, 100], [head] + [list(r) for r in SHOP])
    s.save('xl-data.svg', OUT)

    s = Svg(500, 228, 'The first formula, =B2*C2')
    bar(s, 15, 12, 454, 'D2', '=B2*C2')
    sh = Sheet(s, 15, 48, [120, 100, 100, 100], [head + ['Money'], list(SHOP[0]) + [20000]] + [list(r) for r in SHOP[1:]])
    sh.mark('B2', BLUE)
    sh.mark('C2', TRUE)
    sh.mark('D2', GREEN, True)
    s.save('xl-first.svg', OUT)

    s = Svg(880, 210, 'Copying the formula down')
    for x, lab, col in ((15, 'What the cells show', [p * n for _, p, n in SHOP]), (450, 'The formulas behind them', [f'=B{r}*C{r}' for r in range(2, 6)])):
        s.text(x + 200, 20, lab, size=14, weight='700')
        sh = Sheet(s, x, 30, [110, 85, 80, 100], [head + ['Money']] + [list(r) + [m] for r, m in zip(SHOP, col)])
        sh.mark('D2', GREEN, True, 'D5')
    s.save('xl-fill.svg', OUT)

    money = [p * n for _, p, n in SHOP]
    for name, title, vals, fs, col in (
            ('xl-wrong.svg', 'Without the dollar signs', [1500, 0, 0, 0], [f'=D{r}*G{r - 1}' for r in range(2, 6)], TRUE),
            ('xl-absolute.svg', 'With the dollar signs', [1500, 1125, 562.5, 900], [f'=D{r}*$G$1' for r in range(2, 6)], GREEN)):
        s = Svg(700, 192, title)
        rows = [['Item', 'Money', 'Fee', 'Rate', 0.075]] + [[SHOP[i][0], money[i], vals[i], '', ''] for i in range(4)]
        sh = Sheet(s, 15, 12, [100, 90, 90, 70, 80], rows)
        # columns are A, D, E, F, G in the lesson: relabel the heads
        for c, letter in enumerate('ADEFG'):
            s.rect(sh.cx(c) + 2, 14, sh.w[c] - 4, 24, HEAD)
            s.text(sh.cx(c) + sh.w[c] / 2, 31, letter, size=12.5, color=GREY, weight='600')
        s.rect(sh.cx(2), 12 + 56, 90, 28 * 4, col, stroke=col, width=2.4, opacity=0.14)
        s.rect(sh.cx(4), 12 + 28, 80, 28, 'none', stroke=BLUE, width=2.4)
        s.text(505, 31, 'Formula in column E', size=13, anchor='start', weight='700')
        for i, f in enumerate(fs):
            s.text(505, 12 + 56 + 28 * i + 19, f, size=13.5, anchor='start', color=INK if i == 0 or col == GREEN else TRUE, weight='600')
        s.save(name, OUT)

    s = Svg(480, 200, 'One formula with mixed references fills the table')
    qty, price = [1, 2, 5, 10], [100, 300, 500]
    bar(s, 15, 12, 454, 'D4', '=$A4*D$1')
    sh = Sheet(s, 15, 48, [90, 82, 82, 82, 82], [[''] + qty] + [[p] + [p * q for q in qty] for p in price])
    sh.mark('B1', ORANGE, True, 'E1')
    sh.mark('A2', BLUE, True, 'A4')
    sh.mark('D4', GREEN, True)
    s.save('xl-mixed.svg', OUT)

    s = Svg(540, 276, 'Relative frequency of each face')
    rows = [['Face', 'Count', 'Rel. freq.']] + [[i + 1, c, f'{c / 60:.4f}'.rstrip('0')] for i, c in enumerate(DICE)] + [['Total', 60, '']]
    sh = Sheet(s, 15, 12, [80, 90, 110], rows)
    sh.mark('B8', BLUE)
    sh.mark('C2', GREEN, True, 'C7')
    for i in range(6):
        s.text(365, 12 + 28 * (i + 2) + 19, f'=B{i + 2}/$B$8', size=13.5, anchor='start', weight='600')
    s.text(365, 12 + 28 + 19, 'Formula in column C', size=13, anchor='start', weight='700')
    s.save('xl-dice.svg', OUT)


def draw_three():
    xs = [v for _, v in SCORES]
    s = Svg(290, 304, 'The scores of eight students')
    Sheet(s, 15, 12, [120, 100], [['Name', 'Score']] + [list(r) for r in SCORES])
    s.save('xl-scores.svg', OUT)

    s = Svg(620, 170, 'Mode 45, median 50, mean 55')
    X = lambda v: 30 + (v - 30) / 60 * 560  # noqa: E731
    s.line(30, 100, 590, 100, width=1.5)
    for v in range(30, 91, 10):
        s.line(X(v), 96, X(v), 104)
        s.text(X(v), 122, v, size=12, color=GREY)
    for v in sorted(set(xs)):
        for k in range(xs.count(v)):
            s.circle(X(v), 90 - 15 * k, 6, BLUE, '#ffffff')
    for v, lab, col, y in ((45, 'mode 45', ORANGE, 144), (50, 'median 50', GREEN, 160), (55, 'mean 55', TRUE, 144)):
        s.line(X(v), 40, X(v), 106, color=col, width=2, dash='5 4')
        s.text(X(v), y, lab, size=13, color=col, weight='700')
    s.save('xl-averages.svg', OUT)

    s = Svg(560, 150, 'Counting the scores in groups')
    for i, (lab, vals, col) in enumerate((('below 40', [38], TRUE), ('40 to 59', [40, 45, 45, 55], ORANGE), ('60 and above', [62, 71, 84], GREEN))):
        y = 20 + 40 * i
        s.text(120, y + 20, lab, size=14, anchor='end', weight='600')
        for k, v in enumerate(vals):
            s.rect(135 + 62 * k, y, 56, 30, col, opacity=0.18, stroke=col)
            s.text(163 + 62 * k, y + 20, v, size=14)
        s.text(400, y + 20, f'count = {len(vals)}', size=14, anchor='start', weight='700', color=col)
    s.save('xl-countif.svg', OUT)

    s = Svg(430, 340, 'IF writes Pass or Fail')
    bar(s, 15, 12, 374, 'C5', '=IF(B5>=40,"Pass","Fail")')
    sh = Sheet(s, 15, 48, [120, 100, 120], [['Name', 'Score', 'Result']] + [[n, v, 'Pass' if v >= 40 else 'Fail'] for n, v in SCORES])
    sh.mark('C5', TRUE, True)
    sh.mark('B5', BLUE)
    s.save('xl-if.svg', OUT)

    s = Svg(660, 170, 'Looking rounded and being rounded')
    for x, lab, rows, col in ((15, 'Button only: looks like 1 + 1 = 3', [['1', '1.4'], ['1', '1.4'], ['3', '2.8']], TRUE),
                              (345, 'With ROUND: 1 + 1 = 2', [['1', '1'], ['1', '1'], ['2', '2']], GREEN)):
        s.text(x + 145, 24, lab, size=13.5, weight='700', color=col)
        for r, (shown, real) in enumerate([['shown', 'really holds']] + rows):
            for c, v in enumerate((['', '', '', 'SUM'][r], shown, real)):
                s.text(x + 30 + 100 * c + (10 if c else 0), 55 + 28 * r, v, size=13 if r == 0 else 15, color=GREY if r == 0 else INK,
                       weight='700' if r == 3 else 'normal')
        s.line(x, 119, x + 290, 119, color=GREY)
    s.save('xl-round.svg', OUT)

    s = Svg(600, 260, 'How far each score is from the mean')
    s.line(30, 130, 580, 130, width=1.5)
    s.text(34, 122, 'mean 55', size=12, anchor='start', color=GREY)
    for i, (n, v) in enumerate(SCORES):
        d, x = v - 55, 120 + 58 * i
        col = GREEN if d > 0 else TRUE
        if d:
            s.rect(x - 16, 130 - max(d, 0) * 3.2, 32, abs(d) * 3.2, col, opacity=0.35, stroke=col)
        s.text(x, 130 - d * 3.2 + (-7 if d >= 0 else 17), str(d).replace('-', '−'), size=13, weight='700', color=col if d else INK)
        s.text(x, 250, n, size=12)
    s.save('xl-spread.svg', OUT)

    s = Svg(620, 190, 'Ordered pairs and committees from 5 people')
    P = 'ABCDE'
    pairs = [a + b for i, a in enumerate(P) for b in P[i + 1:]]
    assert len(pairs) == math.comb(5, 2) == 10 and math.perm(5, 2) == 20
    s.text(310, 22, 'PERMUT(5,2) = 20: all of these', size=14, weight='700', color=ORANGE)
    for k, p in enumerate(pairs):
        for r, q in enumerate((p, p[::-1])):
            s.rect(20 + 58 * k, 36 + 38 * r, 50, 30, ORANGE, opacity=0.18, stroke=ORANGE)
            s.text(45 + 58 * k, 56 + 38 * r, q, size=14)
        s.rect(20 + 58 * k, 148, 50, 30, GREEN, opacity=0.18, stroke=GREEN)
        s.text(45 + 58 * k, 168, p, size=14)
    s.text(310, 136, 'COMBIN(5,2) = 10: each pair once', size=14, weight='700', color=GREEN)
    s.save('xl-count.svg', OUT)

    s = Svg(820, 280, 'FALSE picks one bar, TRUE adds them up')
    for x0, lab, on in ((30, 'FALSE: exactly 3 → 0.1172', lambda k: k == 3), (440, 'TRUE: 3 or fewer → 0.1719', lambda k: k <= 3)):
        s.text(x0 + 175, 24, lab, size=14, weight='700')
        for k in range(11):
            h = binom(k, 10, 0.5) * 750
            s.rect(x0 + 32 * k, 250 - h, 26, h, ORANGE if on(k) else '#cbd5e1')
            s.text(x0 + 32 * k + 13, 267, k, size=12)
        s.line(x0 - 6, 250, x0 + 356, 250, width=1.4)
    s.save('xl-binom.svg', OUT)


def stem_leaf(s, x, y, data, key, hi=None):
    """Draws the plot; hi marks the nth leaf (from 1) in order. Used by the mock exams too."""
    data, n = sorted(data), 0
    s.text(x + 30, y, 'Stem', size=13.5, weight='700')
    s.text(x + 72, y, 'Leaves', size=13.5, anchor='start', weight='700')
    stems = range(data[0] // 10, data[-1] // 10 + 1)
    for r, stem in enumerate(stems):
        s.text(x + 30, y + 28 * (r + 1), stem, size=16, weight='600')
        for k, v in enumerate([v for v in data if v // 10 == stem]):
            n += 1
            if hi and n in hi:
                s.circle(x + 80 + 26 * k, y + 28 * (r + 1) - 5.5, 12, '#fde68a', ORANGE)
            s.text(x + 80 + 26 * k, y + 28 * (r + 1), v % 10, size=16)
    s.line(x + 56, y - 14, x + 56, y + 28 * len(stems) + 8, width=1.6)
    s.text(x + 14, y + 28 * len(stems) + 32, key, size=13, anchor='start', color=GREY)


def draw_desc():
    s = Svg(360, 225, 'Stem-and-leaf plot of travel times')
    stem_leaf(s, 15, 28, TIMES, 'Key: 2 | 7 means 27 minutes. Circled: the median', hi=[7])
    s.save('desc-stem-leaf.svg', 'mathematics/images')
    scatter('desc-scatter.svg', 'Score against hours of reading', [(1, 40), (2, 45), (3, 55), (4, 58), (5, 70), (6, 74)],
            'Hours of reading', 'Score', (0, 7, 1), (30, 80, 10))


def scatter(name, title, pts, xl, yl, xr, yr, out='mathematics/images'):
    s = Svg(480, 320, title)
    X = lambda v: 60 + (v - xr[0]) / (xr[1] - xr[0]) * 390  # noqa: E731
    Y = lambda v: 260 - (v - yr[0]) / (yr[1] - yr[0]) * 235  # noqa: E731
    for v in range(xr[0], xr[1] + 1, xr[2]):
        s.line(X(v), 25, X(v), 260, color=GRID, width=0.8)
        s.text(X(v), 277, v, size=12, color=GREY)
    for v in range(yr[0], yr[1] + 1, yr[2]):
        s.line(60, Y(v), 450, Y(v), color=GRID, width=0.8)
        s.text(53, Y(v) + 4, v, size=12, color=GREY, anchor='end')
    s.line(60, 260, 450, 260, width=1.5)
    s.line(60, 25, 60, 260, width=1.5)
    s.text(255, 304, xl, size=13, weight='600')
    s.text(60, 17, yl, size=13, weight='600')
    for p in pts:
        s.circle(X(p[0]), Y(p[1]), 6, BLUE, '#ffffff')
    s.save(name, out)


if __name__ == '__main__':
    check()
    if '--calc' in sys.argv:
        check_calc()
    draw_two()
    draw_three()
    draw_desc()
    print('Excel lessons: all answers check')
