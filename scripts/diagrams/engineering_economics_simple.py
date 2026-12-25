"""Draw the pictures of the engineering economics lessons that were written or rewritten in simple
words on 2026-12-25, and check the numbers their tables and worked steps print.

    python3 scripts/diagrams/engineering_economics_simple.py      # run from the vault root

Lessons: 25, 39 to 43, then 02, 03, 10, 20, 21 and 26 to 38. Output: engineering-economics/images/ees-*.svg.
The lessons on the ECN 451 page that were rewritten first are in engineering_economics_ecn451.py.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from svgkit import INK, Svg  # noqa: E402
from maths_sweep import BLUE, GREEN, GREY, ORANGE, RED, Plot, arrow  # noqa: E402
from engineering_economics_ecn451 import (LIGHT, OUT, PALE, chain, columns, naira, steps,  # noqa: E402,F401
                                          true_irr, two_bars)


def pf(i, n):
    """P/F as the tables print it, to 4 decimal places."""
    return round((1 + i) ** -n, 4)


def pa(i, n):
    return round((1 - (1 + i) ** -n) / i, 4)


def near(a, b, tol=6e-5):
    return abs(a - b) <= tol


def lines(name, title, heading, curves, xr, yr, xt, yt, xl, yl, note='', dots=(), size=(700, 400), extra=None, right=90):
    """Straight or curved lines on axes. curves: [(points, colour, label, (dx, dy), anchor)]; dots: [(x, y, colour, label, dx, dy, anchor)]"""
    w, h = size
    s = Svg(w, h, title)
    s.text(20, 28, heading, size=15, anchor='start', weight='bold')
    p = Plot(s, 90, h - 80, w - 90 - right, h - 150, xr, yr)
    for t in xt:
        s.line(p.X(t), p.y0, p.X(t), p.y0 + 5)
        s.text(p.X(t), p.y0 + 20, f'{t:,}'.replace('-', '−'), size=13)
    for t in yt:
        s.line(p.x0 - 5, p.Y(t), p.x0, p.Y(t))
        s.text(p.x0 - 9, p.Y(t) + 4, f'{t:,}'.replace('-', '−'), size=13, anchor='end')
    if extra:
        extra(s, p)
    s.line(p.x0, p.y0, p.x0 + p.w, p.y0, INK, 1.5)
    s.line(p.x0, p.y0, p.x0, p.y0 - p.h, INK, 1.5)
    if yr[0] < 0:
        s.line(p.x0, p.Y(0), p.x0 + p.w, p.Y(0), INK, 1.2, '3 4')
    s.text(p.x0 + p.w / 2, p.y0 + 40, xl, size=14)
    s.text(p.x0 - 60, p.y0 - p.h - 14, yl, size=14, anchor='start')
    for pts, col, lab, (dx, dy), anchor in curves:
        s.path('M ' + ' L '.join(f'{p.X(x):.1f} {p.Y(y):.1f}' for x, y in pts), col, 3)
        if lab:
            s.text(p.X(pts[-1][0]) + dx, p.Y(pts[-1][1]) + dy, lab, size=14, color=col, anchor=anchor, weight='bold')
    for x, y, col, lab, dx, dy, anchor in dots:
        s.circle(p.X(x), p.Y(y), 6, col)
        s.text(p.X(x) + dx, p.Y(y) + dy, lab, size=14, color=col, anchor=anchor, weight='bold')
    if note:
        s.text(20, h - 12, note, size=14, anchor='start', color=GREEN, weight='bold')
    s.save(name, OUT)


def boxes(name, title, heading, items, note='', cols=2):
    """Cards in a grid. items: [(bold title, [lines], fill colour)]"""
    rows = -(-len(items) // cols)
    w = (660 - 20 * (cols - 1)) / cols
    hh = 44 + 20 * max(len(i[1]) for i in items)
    s = Svg(700, 50 + rows * (hh + 16) + (34 if note else 10), title)
    s.text(20, 28, heading, size=15, anchor='start', weight='bold')
    for j, (head, body, fill) in enumerate(items):
        x, y = 20 + (j % cols) * (w + 20), 46 + (j // cols) * (hh + 16)
        s.rect(x, y, w, hh, fill, stroke=INK, width=1)
        s.text(x + 12, y + 24, head, size=15, anchor='start', weight='bold')
        for r, t in enumerate(body):
            s.text(x + 12, y + 46 + 20 * r, t, size=13, anchor='start')
    if note:
        s.text(20, 50 + rows * (hh + 16) + 18, note, size=14, anchor='start', color=GREEN, weight='bold')
    s.save(name, OUT)


CARD = ['#dbeafe', '#dcfce7', '#fef3c7', '#fee2e2', '#ede9fe', '#f3f4f6']


# ---------------- lesson 25 ----------------

def oven_pw(a=700_000, c=2_500_000, sv=300_000, i=0.12, n=5):
    return round(a * pa(i, n) + sv * pf(i, n) - c)


def lesson_25():
    assert [oven_pw(a) for a in (560_000, 700_000, 840_000)] == [-311_092, 193_580, 698_252]
    assert round((2_500_000 - 170_220) / 3.6048) == 646_299 and near(53_701 / 700_000, 0.0767)
    assert 2_523_360 + 170_220 == 2_693_580 and oven_pw(sv=0) == 23_360 and oven_pw(n=4) == -183_240
    assert oven_pw(630_000, 2_750_000) == -308_756 and oven_pw(770_000, 2_250_000) == 695_916

    lines('ees-25-money-line.svg', 'Present worth of the oven against the money it brings each year. At 560,000 naira it is '
          'about 311,000 below zero, at 700,000 it is about 194,000 above zero, at 840,000 it is about 698,000 above zero. '
          'It crosses zero at about 646,000', 'Present worth of the oven as the yearly money changes',
          [([(x, oven_pw(x * 1000) / 1000) for x in (500, 900)], BLUE, '', (0, 0), 'end')],
          (500, 900), (-600, 1000), (500, 600, 700, 800, 900), (-400, 0, 400, 800),
          'money the oven brings each year (₦ thousand)', 'present worth (₦ thousand)',
          'Left of the red dot, your yes becomes a no.',
          [(560, -311.092, INK, '−20%', 12, 18, 'start'), (700, 193.58, INK, 'our guess', 12, 18, 'start'),
           (840, 698.252, INK, '+20%', 12, 18, 'start'), (646.299, 0, RED, '₦646,299', -12, -10, 'end')])

    s = Svg(700, 300, 'How far each guess can go wrong before the oven becomes a bad buy. Yearly money: down 7.7 percent. '
                      'Price of the oven: up 7.7 percent. Interest rate: up 24.4 percent. Salvage value: even losing all '
                      'of it does not change the answer')
    s.text(20, 28, 'How far can each guess go wrong before yes becomes no?', size=15, anchor='start', weight='bold')
    k = 380 / 100
    irr = true_irr([-2_500_000] + [700_000] * 4 + [1_000_000])
    assert near(irr / 0.12 - 1, 0.2442)
    for j, (lab, v, t, col) in enumerate((('yearly money', 7.67, '7.7% down', RED), ('price of the oven', 7.74, '7.7% up', RED),
                                          ('interest rate', 24.4, '24.4% up', ORANGE),
                                          ('salvage value', 100, 'never', GREEN))):
        y = 50 + 52 * j
        s.text(20, y + 24, lab, size=14, anchor='start')
        s.rect(170, y, v * k, 36, col)
        s.text(170 + v * k + 10, y + 24, t, size=15, anchor='start', weight='bold')
    s.text(20, 282, 'The shortest bars are the guesses to check first.', size=14, anchor='start', color=GREEN, weight='bold')
    s.save('ees-25-room.svg', OUT)

    ch = range(-20, 21, 2)

    def exact(a=700_000, c=2_500_000, sv=300_000, i=0.12):
        return (a * (1 - (1 + i) ** -5) / i + sv * (1 + i) ** -5 - c) / 1000
    assert round(exact(i=0.096)) == 371 and round(exact(i=0.144)) == 33
    lines('ees-25-spider.svg', 'Spider diagram of the oven. All four lines meet at our guess, about 194 thousand naira. The '
          'yearly money line is the steepest and rises. The price line is nearly as steep and falls. The interest rate line falls '
          'gently and stays above zero. The salvage value line is nearly flat', 'Spider diagram of the oven',
          [([(d, exact(a=7000 * (100 + d))) for d in ch], BLUE, 'yearly money', (-8, -12), 'end'),
           ([(d, exact(c=25_000 * (100 + d))) for d in ch], RED, 'price', (8, 4), 'start'),
           ([(d, exact(i=0.0012 * (100 + d))) for d in ch], ORANGE, 'interest', (8, 8), 'start'),
           ([(d, exact(sv=3000 * (100 + d))) for d in ch], GREEN, 'salvage', (8, -2), 'start')],
          (-20, 20), (-400, 800), (-20, -10, 0, 10, 20), (-400, 0, 400, 800), 'change in the guess (%)',
          'present worth (₦ thousand)', 'The steepest line is the guess that matters most.',
          [(0, exact(), INK, '', 0, 0, 'start')])

    s = Svg(700, 300, 'Present worth of the oven in three scenarios: 308,756 naira below zero in the worst case, 193,580 above zero in '
                      'the base case and 695,916 above zero in the best case')
    s.text(20, 28, 'Present worth of the oven in three stories', size=15, anchor='start', weight='bold')
    zero, k = 190, 130 / 695_916
    for x, v, lab in ((90, -308_756, 'worst case'), (300, 193_580, 'base case'), (510, 695_916, 'best case')):
        h = abs(v) * k
        s.rect(x, zero - h if v > 0 else zero, 100, h, GREEN if v > 0 else RED)
        s.text(x + 50, zero - h - 10 if v > 0 else zero + h + 20, ('−' if v < 0 else '') + naira(abs(v)), size=15, weight='bold')
        s.text(x + 50, zero + 24 if v > 0 else zero - 12, lab, size=14)
    s.line(60, zero, 640, zero, INK, 2)
    s.text(52, zero + 5, '0', size=14, anchor='end')
    s.text(20, 284, 'Several guesses change together in each story.', size=14, anchor='start', color=GREEN, weight='bold')
    s.save('ees-25-three-stories.svg', OUT)


# ---------------- lesson 39 ----------------

NEW_COST = 1_200_000
WORTH = [800_000, 600_000, 450_000, 350_000, 250_000, 200_000]     # resale value at the end of years 1 to 6
RUN = [200_000, 240_000, 300_000, 420_000, 560_000, 720_000]


def eac_rows(i):
    """(running PW, total running PW, resale PW, PW of all costs, equal yearly cost) for each year it could be kept."""
    rows, cum = [], 0
    for n in range(1, 7):
        a = round(RUN[n - 1] * pf(i, n)) if i else RUN[n - 1]
        cum += a
        m = round(WORTH[n - 1] * pf(i, n)) if i else WORTH[n - 1]
        t = NEW_COST - m + cum
        rows.append((a, cum, m, t, round(t / (pa(i, n) if i else n))))
    return rows


def lesson_39():
    flat, ten = eac_rows(0), eac_rows(0.10)
    assert [r[4] for r in flat] == [600_000, 520_000, 496_667, 502_500, 534_000, 573_333]
    assert ten[3] == (286_860, 892_406, 239_050, 1_853_356, 584_673)
    assert [r[4] for r in ten] == [719_987, 624_786, 590_076, 584_673, 602_745, 627_661]
    assert round(400_000 * 1.1) + 420_000 - 250_000 == 610_000
    # the block machine, one more year at a time
    mv, run = [500_000, 380_000, 280_000, 200_000], [370_000, 440_000, 545_000]
    assert [round(mv[y] * 1.1) - mv[y + 1] + run[y] for y in range(3)] == [540_000, 578_000, 653_000]

    s = Svg(700, 380, 'Average cost a year of the new generator if kept 1 to 6 years, without interest. Loss of value a year falls: '
                      '400, 300, 250, 212.5, 190, 167 thousand. Running cost a year rises: 200, 220, 247, 290, 344, 407 thousand. '
                      'The total is lowest, 496,667 naira, at 3 years')
    s.text(20, 28, 'Average cost a year, if you keep it for…', size=15, anchor='start', weight='bold')
    for x, lab, col in ((20, 'value it loses', BLUE), (190, 'running it', ORANGE)):
        s.rect(x, 42, 16, 16, col)
        s.text(x + 24, 55, lab, size=14, anchor='start')
    base, k = 310, 210 / 600_000
    for n in range(1, 7):
        x = 40 + 105 * (n - 1)
        lose, runs = (NEW_COST - WORTH[n - 1]) / n, sum(RUN[:n]) / n
        s.rect(x, base - lose * k, 80, lose * k, BLUE)
        s.rect(x, base - (lose + runs) * k, 80, runs * k, ORANGE)
        s.text(x + 40, base - (lose + runs) * k - 8, f'{lose + runs:,.0f}', size=14, weight='bold',
               color=GREEN if n == 3 else INK)
        s.text(x + 40, base + 22, f'{n} year' + ('s' if n > 1 else ''), size=14)
    s.line(30, base, 670, base, INK, 1.8)
    s.text(20, 364, 'Blue shrinks, orange grows. The lowest column is 3 years.', size=14, anchor='start', color=GREEN, weight='bold')
    s.save('ees-39-two-forces.svg', OUT)

    lines('ees-39-service-life.svg', 'Equal yearly cost of the new generator at 10 percent interest: 719,987 naira if kept 1 year, '
          '624,786 for 2, 590,076 for 3, 584,673 for 4, 602,745 for 5 and 627,661 for 6. The lowest is 4 years',
          'Equal yearly cost, with 10% interest', [([(n + 1, r[4] / 1000) for n, r in enumerate(ten)], BLUE, '', (0, 0), 'end')],
          (1, 6), (540, 740), (1, 2, 3, 4, 5, 6), (550, 600, 650, 700), 'years you keep it', '₦ thousand a year',
          'The bottom of the curve is the economic service life.',
          [(n + 1, r[4] / 1000, GREEN if n == 3 else BLUE, '4 years: ₦584,673' if n == 3 else '', 0, 28, 'middle') for n, r in enumerate(ten)])

    two_bars('ees-39-old-or-new.svg', 'Cost of one more year with the old generator, 610,000 naira, against 584,673 naira a year for the new one',
             'Old generator or new one? Cost a year', [('keep the old one one more year', [('', 610_000, ORANGE)]),
                                                       ('buy the new one, keep it 4 years', [('', 584_673, BLUE)])],
             'The new one is cheaper by ₦25,327 a year. Replace now.')

    columns('ees-39-when.svg', 'Cost of keeping the block machine one more year: 540,000 naira in year 1, 578,000 in year 2 and 653,000 in '
            'year 3. The new machine costs 600,000 a year, drawn as a dashed line. The third column is above the line',
            'Cost of keeping the old block machine one more year',
            [('1st year more', [(540_000, GREEN, '₦540,000')], ''), ('2nd year more', [(578_000, GREEN, '₦578,000')], ''),
             ('3rd year more', [(653_000, ORANGE, '₦653,000')], '')],
            'Red line: the new machine, ₦600,000 a year. Change it after 2 years.', line=600_000)


# ---------------- lesson 40 ----------------

def lesson_40():
    assert 700_000 - 440_000 == 260_000 and 260_000 * 0.3 == 78_000 and 700_000 - 78_000 == 622_000
    assert round(622_000 * pa(.1, 5) + 300_000 * pf(.1, 5) - 2_500_000) == 44_148
    assert round(622_000 * pa(.12, 5) + 170_220 - 2_500_000) == -87_594
    assert near(true_irr([-2_500_000] + [622_000] * 4 + [922_000]), 0.1065) and near(10 + 2 * 44_148 / 131_742, 10.6702)
    a, b = 3_000_000 + (200_000 * .7 - 600_000 * .3) * pa(.1, 5), 1_500_000 + (600_000 * .7 - 300_000 * .3) * pa(.1, 5)
    assert (round(a), round(b), round(a - 600_000 * pf(.1, 1))) == (2_848_368, 2_750_964, 2_302_908)
    assert 551_350 - 500_386 + 44_148 == 95_112

    two_bars('ees-40-oven-year.svg', 'One year of the oven. 700,000 naira comes in: 78,000 goes to tax and 622,000 stays with the baker',
             'One year of the oven', [('what the oven brings', [('before tax', 700_000, BLUE)]), ('what she keeps', [('after tax', 622_000, GREEN)]), ('what goes to tax', [('', 78_000, RED)])],
             'Use the green bar in your present worth, not the blue one.')

    s = Svg(700, 300, 'Present worth cost of the two pumps after tax. Solar pump: 2,848,368 naira without the tax credit and 2,302,908 with '
                      'it. Diesel pump: 2,750,964')
    s.text(20, 28, 'What each pump costs in today\'s money, after tax', size=15, anchor='start', weight='bold')
    k = 380 / 3_000_000
    for j, (lab, v, col) in enumerate((('solar pump', 2_848_368, ORANGE), ('diesel pump', 2_750_964, GREY),
                                       ('solar with credit', 2_302_908, GREEN))):
        y = 54 + 66 * j
        s.text(20, y + 27, lab, size=14, anchor='start')
        s.rect(160, y, v * k, 42, col)
        s.text(160 + v * k + 10, y + 27, naira(v), size=15, anchor='start', weight='bold')
    s.text(20, 280, 'The tax credit changes the winner.', size=14, anchor='start', color=GREEN, weight='bold')
    s.save('ees-40-pumps.svg', OUT)

    s = Svg(700, 290, 'Interest of 200,000 naira on a loan of 1,000,000 naira. The tax saving pays 60,000 of it and the business pays 140,000')
    s.text(20, 28, 'Who pays the ₦200,000 of interest?', size=15, anchor='start', weight='bold')
    for j, (lab, parts) in enumerate((('what you pay the bank', [('₦200,000', 200, BLUE)]),
                                      ('what it really costs you', [('you: ₦140,000', 140, ORANGE), ('less tax: ₦60,000', 60, GREEN)]))):
        y, x = 80 + 90 * j, 20
        s.text(20, y - 10, lab, size=14, anchor='start')
        for t, v, col in parts:
            s.rect(x, y, v * 3.2, 46, col)
            s.text(x + v * 1.6, y + 29, t, size=14, color='#ffffff', weight='bold')
            x += v * 3.2
    s.text(20, 262, '₦140,000 out of ₦1,000,000 is 14%, not 20%.', size=14, anchor='start', color=GREEN, weight='bold')
    s.save('ees-40-loan.svg', OUT)

    s = Svg(700, 250, 'The after-tax cash flow in four boxes: money in minus expenses, minus depreciation gives taxable profit; times the tax '
                      'rate gives the tax; money in minus expenses minus tax gives the after-tax cash flow')
    s.text(20, 28, 'Depreciation only visits the tax line', size=15, anchor='start', weight='bold')
    for x, y, w, t, u, f in ((20, 60, 180, 'BTCF', 'money before tax', '#dbeafe'), (260, 60, 180, 'BTCF − D', 'taxable profit', '#fef3c7'),
                             (500, 60, 180, '× T', 'the tax', '#fee2e2'), (260, 170, 180, 'BTCF − tax', 'after-tax cash flow', '#dcfce7')):
        s.rect(x, y, w, 60, f, stroke=INK, width=1.2)
        s.text(x + w / 2, y + 27, t, size=17, weight='bold')
        s.text(x + w / 2, y + 48, u, size=13)
    arrow(s, 204, 90, 254, 90)
    arrow(s, 444, 90, 494, 90)
    arrow(s, 590, 124, 446, 190)
    arrow(s, 110, 124, 254, 190)
    s.save('ees-40-route.svg', OUT)


# ---------------- lesson 41 ----------------

def sheet(name, title, heading, rows, widths, note='', mark=()):
    """A picture of a spreadsheet. rows: lists of cell text; mark: cells such as 'B6' to colour."""
    cw, rh = widths, 30
    s = Svg(700, 50 + rh * (len(rows) + 1) + (40 if note else 14), title)
    s.text(20, 28, heading, size=15, anchor='start', weight='bold')
    y0, x0 = 44, 20
    s.rect(x0, y0, 34 + sum(cw), rh, '#e5e7eb')
    s.rect(x0, y0, 34, rh * (len(rows) + 1), '#e5e7eb')
    for r, row in enumerate(rows):
        y, x = y0 + rh * (r + 1), x0 + 34
        s.text(x0 + 17, y + 20, r + 1, size=13, color='#4b5563')
        for c, t in enumerate(row):
            cell = 'ABCDEFG'[c] + str(r + 1)
            if cell in mark:
                s.rect(x, y, cw[c], rh, '#bbf7d0')
            numeric = str(t)[:1] in '0123456789−₦' and str(t) != ''
            s.text(x + (cw[c] - 8 if numeric else 8), y + 20, t, size=14, anchor='end' if numeric else 'start',
                   weight='bold' if cell in mark else 'normal')
            x += cw[c]
    x = x0 + 34
    for c, w in enumerate(cw):
        s.text(x + w / 2, y0 + 20, 'ABCDEFG'[c], size=13, color='#4b5563')
        x += w
    xs = [x0, x0 + 34]
    for w in cw:
        xs.append(xs[-1] + w)
    for x in xs:
        s.line(x, y0, x, y0 + rh * (len(rows) + 1), GREY, 0.7)
    for r in range(len(rows) + 2):
        s.line(x0, y0 + rh * r, xs[-1], y0 + rh * r, GREY, 0.7)
    if note:
        s.text(20, y0 + rh * (len(rows) + 1) + 28, note, size=14, anchor='start', color=GREEN, weight='bold')
    s.save(name, OUT)


def lesson_41():
    """The numbers in these sheets came out of LibreOffice Calc 26.2 on 2026-12-25; here they are worked out again."""
    def pv(a, i=0.12, n=5, sv=300_000, c=2_500_000):
        return a * (1 - (1 + i) ** -n) / i + sv * (1 + i) ** -n - c
    assert round(pv(700_000)) == 193_571
    table = [round(pv(700_000 * (1 + d))) for d in (-.2, -.1, 0, .1, .2)]
    assert table == [-311_097, -58_763, 193_571, 445_906, 698_240], table
    esl = []
    for n in range(1, 7):
        t = NEW_COST + sum(RUN[k] / 1.1 ** (k + 1) for k in range(n)) - WORTH[n - 1] / 1.1 ** n
        esl.append(round(t * 0.1 / (1 - 1.1 ** -n)))
    assert esl == [720_000, 624_762, 590_091, 584_684, 602_754, 627_670], esl

    sheet('ees-41-oven-sheet.svg', 'A spreadsheet with the oven. A1 to B5 hold the price 2,500,000, the money a year 700,000, the years 5, the '
          'interest rate 12 percent and the salvage value 300,000. B6 shows the present worth, 193,571', 'The oven in a spreadsheet',
          [['Price', '2,500,000'], ['Money a year', '700,000'], ['Years', '5'], ['Interest rate', '12%'], ['Salvage value', '300,000'],
           ['Present worth', '193,571']], [220, 160], 'B6 holds a formula. Change any cell above it and B6 changes.', ('B6',))
    sheet('ees-41-what-if.svg', 'A what-if table in the spreadsheet. Changes of minus 20, minus 10, 0, plus 10 and plus 20 percent give present '
          'worths of minus 311,097, minus 58,763, 193,571, 445,906 and 698,240', 'One formula, copied down',
          [['Change', 'Present worth']] + [[c, f'{v:,}'.replace('-', '−')] for c, v in zip(('−20%', '−10%', '0%', '10%', '20%'), table)],
          [160, 200], 'The yes becomes a no somewhere between −10% and 0%.', ('B4',))
    sheet('ees-41-service-life.svg', 'A spreadsheet of the generator kept 1 to 6 years, with resale value, running cost and equal yearly cost. The '
          'yearly costs are 720,000, 624,762, 590,091, 584,684, 602,754 and 627,670. The lowest is year 4', 'The generator in a spreadsheet',
          [['Price', '1,200,000'], ['Rate', '10%'], ['', ''], ['Years kept', 'Resale', 'Running', 'EUAC']]
          + [[str(n + 1), f'{WORTH[n]:,}', f'{RUN[n]:,}', f'{esl[n]:,}'] for n in range(6)], [130, 130, 130, 130],
          'The lowest one is the economic service life: 4 years.', ('D8',))


# ---------------- lesson 42 ----------------

LOAVES = [0, 50, 90, 120, 140, 150]


def lesson_42():
    mp = [b - a for a, b in zip(LOAVES, LOAVES[1:])]
    mrp = [m * 200 for m in mp]
    assert mp == [50, 40, 30, 20, 10] and mrp == [10_000, 8_000, 6_000, 4_000, 2_000]
    assert sum(m >= 5_000 for m in mrp) == 3 and sum(m >= 3_500 for m in mrp) == 4
    assert [m * 300 for m in mp] == [15_000, 12_000, 9_000, 6_000, 3_000]
    assert 900 - 100 * 5 == 100 + 60 * 5 == 400 and (900 - 600, 100 + 360) == (300, 460)
    # bread and garri: 130 - 2b + g = 2b and 50 - 2g + b = g, then bread supply falls by 22
    assert 130 - 80 + 30 == 2 * 40 == 80 and 50 - 60 + 40 == 30
    assert 130 - 92 + 32 == 2 * 46 - 22 == 70 and 50 - 64 + 46 == 32 and (130 + 30 + 22) / 4 == 45.5

    columns('ees-42-hire.svg', 'What each worker adds in a day: 10,000 naira for the first, then 8,000, 6,000, 4,000 and 2,000. The wage of '
            '5,000 is a dashed line. The first three columns are above it', 'What each worker adds in a day',
            [(f'worker {n + 1}', [(v, GREEN if v >= 5_000 else GREY, naira(v) if v == 4_000 else '')], '' if v == 4_000 else naira(v)) for n, v in enumerate(mrp)],
            'Red line: the wage, ₦5,000. Hire the workers whose column is above it.', line=5_000)

    lines('ees-42-labour-market.svg', 'The market for bricklayers. The demand line falls and the supply line rises. They cross at a wage of 5 '
          'thousand naira a day and 400 workers. At a lowest legal wage of 6 thousand, employers want 300 workers and 460 people want the job',
          'The market for bricklayers in a town', [([(900 - 100 * w, w) for w in (2, 8.5)], BLUE, 'demand', (10, 2), 'start'),
                                                   ([(100 + 60 * w, w) for w in (1, 8.5)], ORANGE, 'supply', (0, -10), 'middle'),
                                                   ([(300, 6), (460, 6)], RED, '160 without work', (8, 5), 'start')],
          (0, 800), (0, 9), (0, 200, 400, 600, 800), (0, 2, 4, 5, 6, 8), 'number of workers', 'wage a day (₦ thousand)', '',
          [(400, 5, GREEN, '₦5,000 and 400 workers', 44, 5, 'start'), (300, 6, RED, '', 0, 0, 'end'), (460, 6, RED, '', 0, 0, 'end')])

    s = Svg(700, 300, 'Five machines a business could buy, with what each earns in a year: grinder 25 percent, mixer 20, van 16, cold room 12, '
                      'signboard 8. At an interest rate of 15 percent, the first three are worth buying')
    s.text(20, 28, 'What each machine earns in a year', size=15, anchor='start', weight='bold')
    for j, (lab, v) in enumerate((('grinder', 25), ('mixer', 20), ('van', 16), ('cold room', 12), ('signboard', 8))):
        y = 48 + 40 * j
        s.text(20, y + 21, lab, size=14, anchor='start')
        s.rect(130, y, v * 18, 30, GREEN if v > 15 else PALE)
        s.text(140 + v * 18, y + 21, f'{v}%', size=15, anchor='start', weight='bold')
    s.line(130 + 15 * 18, 40, 130 + 15 * 18, 250, RED, 2.5, '8 5')
    s.text(20, 282, 'Red line: the interest rate, 15%. Buy the ones that go past it.', size=14, anchor='start', color=RED, weight='bold')
    s.save('ees-42-capital.svg', OUT)

    s = Svg(700, 330, 'Bread and garri are linked. Flour costs more, so bread rises from 400 to 455 naira. Buyers move to garri, so garri rises '
                      'from 300 naira. Because garri costs more, some buyers return to bread. It settles at bread 460 and garri 320')
    s.text(20, 28, 'One price moves, and the others answer', size=15, anchor='start', weight='bold')
    for x, y, t, u, f in ((20, 60, 'Flour costs more', 'bakers bake less', '#fee2e2'), (380, 60, 'Bread goes up', '₦400 → ₦455', '#fef3c7'),
                          (380, 170, 'Buyers move to garri', 'garri goes up from ₦300', '#dbeafe'),
                          (20, 170, 'Some come back to bread', 'bread goes up a little more', '#dbeafe')):
        s.rect(x, y, 300, 66, f, stroke=INK, width=1.2)
        s.text(x + 150, y + 29, t, size=16, weight='bold')
        s.text(x + 150, y + 51, u, size=14)
    arrow(s, 324, 93, 374, 93, INK, 2.5)
    arrow(s, 530, 130, 530, 164, INK, 2.5)
    arrow(s, 376, 203, 326, 203, INK, 2.5)
    s.text(20, 280, 'It settles when both markets are quiet: bread ₦460, garri ₦320.', size=14, anchor='start', color=GREEN, weight='bold')
    s.save('ees-42-linked.svg', OUT)


# ---------------- lesson 43 ----------------

def lesson_43():
    # blocks: benefit 500 - 2Q, private cost 100 + 2Q, harm 80 a block
    assert 500 - 200 == 100 + 200 == 300 and 500 - 160 == 180 + 160 == 340 and 20 * 80 / 2 == 800
    # training: private benefit 300 - 2Q, cost 100 + 2Q, benefit to others 40
    assert 300 - 100 == 100 + 100 == 200 and 340 - 120 == 100 + 120 == 220 and 300 - 120 == 180
    want = {'Ada': (40, 30, 10), 'Bola': (30, 20, 10), 'Chidi': (20, 10, 5)}
    assert [sum(v[n] for v in want.values()) for n in range(3)] == [90, 60, 25]
    assert (4 + 2) / 2 == 3 < 3.5 and near(0.8 * 4 + 0.2 * 2, 3.6)

    def harm(s, p):
        s.path(f'M {p.X(80):.1f} {p.Y(340):.1f} L {p.X(100):.1f} {p.Y(380):.1f} L {p.X(100):.1f} {p.Y(300):.1f} Z', 'none', 0, '#fca5a5')
    q = (0, 160)
    lines('ees-43-dust.svg', 'The market for blocks. Buyers and the factory meet at 100 thousand blocks and 300 naira. When the 80 naira of harm '
          'from the dust is added to the cost, the lines meet at 80 thousand blocks and 340 naira. The triangle between them is the loss to society',
          'Too many blocks, because nobody pays for the dust',
          [([(x, 500 - 2 * x) for x in q[::-1]], BLUE, 'what buyers will pay', (16, 4), 'start'),
           ([(x, 100 + 2 * x) for x in q], ORANGE, 'factory\'s cost', (6, 6), 'start'),
           ([(x, 180 + 2 * x) for x in q], RED, 'cost with dust', (6, 0), 'start')],
          (0, 160), (100, 520), (0, 40, 80, 100, 120, 160), (100, 200, 300, 340, 400, 500), 'blocks (thousand a month)', '₦ for one block',
          'The pink triangle is what society loses.', [(100, 300, INK, 'the market: 100', 0, 26, 'middle'),
                                                       (80, 340, GREEN, 'best: 80', -12, 5, 'end')], size=(760, 420), extra=harm, right=130)

    q = (0, 100)
    lines('ees-43-training.svg', 'The market for first aid training. Alone, people buy 50 places at 200 naira thousand. When the 40 of benefit to '
          'others is added, the best number is 60', 'Too little training, because others gain for free',
          [([(x, 300 - 2 * x) for x in q], BLUE, 'gain to you', (6, 6), 'start'),
           ([(x, 340 - 2 * x) for x in q], GREEN, 'gain to all', (6, 0), 'start'),
           ([(x, 100 + 2 * x) for x in q], ORANGE, 'cost', (6, 4), 'start')],
          (0, 100), (80, 350), (0, 20, 40, 50, 60, 80, 100), (100, 200, 220, 300), 'people trained in a month', '₦ thousand for one person',
          'Without help, 10 people too few are trained.', [(50, 200, INK, 'the market: 50', 0, 26, 'middle'),
                                                           (60, 220, GREEN, 'best: 60', 0, -14, 'middle')], size=(760, 400), right=110)

    boxes('ees-43-four-goods.svg', 'Four kinds of goods. Private: used up and you can be kept out, such as a plate of rice. Common resource: used up '
          'but nobody can be kept out, such as fish in the lagoon. Club: not used up but you can be kept out, such as DStv. Public: not used up '
          'and nobody can be kept out, such as a street light', 'Two questions, four kinds of goods',
          [('Private good', ['used up: yes', 'can keep people out: yes', 'a plate of rice'], CARD[0]),
           ('Common resource', ['used up: yes', 'can keep people out: no', 'fish in the lagoon'], CARD[2]),
           ('Club good', ['used up: no', 'can keep people out: yes', 'a film on pay TV'], CARD[4]),
           ('Public good', ['used up: no', 'can keep people out: no', 'a street light'], CARD[1])])

    columns('ees-43-lights.svg', 'What the three neighbours together would pay for each street light: 90 thousand naira for the first, 60 for the '
            'second and 25 for the third. One light costs 50, drawn as a dashed line', 'What the whole street would pay for each light (₦ thousand)',
            [(f'light {n + 1}', [(v[n], c, str(v[n])) for v, c in zip(want.values(), (BLUE, GREEN, ORANGE))], '') for n in range(3)],
            'Red line: one light costs 50. Build two. (Blue Ada, green Bola, orange Chidi.)', line=50)

    steps('ees-43-lemons.svg', 'How a used car market fails. Buyers can not tell good from bad, so they offer 3.0 million. Good cars are worth 3.5 '
          'million to their owners, so those owners leave. Only bad cars remain, and the price falls to 2.0 million', 'How the good cars disappear',
          [('Buyers can\'t tell which car is good', [('₦3.0m', 'buyers offer this'), ('₦3.5m', 'good owners want'), ('₦2.0m', 'only bad cars left')],
            ['too low', 'they leave'])], 'Nobody told a lie, but the good cars are gone.')


# ---------------- lessons 20 and 21 (the other pictures are in engineering_economics_sweep.py) ----------------

def lesson_20():
    assert round(500 * 16 ** .6) == 2_639 and round(500 * 32 ** .6) == 4_000
    assert near(120 * 1.5157, 181.884, 1e-6) and near(450 * .55124, 248.058, 1e-6) and near(.4 ** .65, .55124)
    s = Svg(700, 240, 'Two bars for each of size and cost. The small plant has 40 percent of the size of the big one, but 55 percent of its cost')
    s.text(20, 28, 'The 120 MW plant, compared with the 300 MW plant', size=15, anchor='start', weight='bold')
    for j, (lab, v, col) in enumerate((('size', 40, BLUE), ('cost', 55, ORANGE))):
        y = 56 + 62 * j
        s.text(20, y + 26, lab, size=14, anchor='start')
        s.rect(90, y, 480, 40, PALE)
        s.rect(90, y, 4.8 * v, 40, col)
        s.text(100 + 4.8 * v, y + 26, f'{v}%', size=15, anchor='start', weight='bold')
    s.text(20, 218, 'It gives less than half of the power, but costs more than half of the money.', size=14, anchor='start',
           color=GREEN, weight='bold')
    s.save('ees-20-smaller.svg', OUT)
    two_bars('ees-20-bridge.svg', 'The same bridge cost 80 million naira when the index was 150 and costs 112 million now that it is 210',
             'The same bridge, in two years', [('index 150', [('', 80 * 1_000_000, BLUE)]),
                                               ('index 210', [('', 80 * 1_000_000, BLUE), ('higher prices', 32 * 1_000_000, RED)])],
             'The red part is only the change in prices.')


def lesson_21():
    h = [50 * .9 ** (0 if n == 1 else __import__('math').log2(n)) for n in (1, 2, 3, 4)]
    assert [round(v, 2) for v in h] == [50, 45, 42.31, 40.5] and near(sum(h), 177.81, .005)
    assert 400_000 - 355_620 == 44_380 and near(.85 ** 4, .52201)
    b = -0.32193
    pts = [(x / 2, 100 * (x / 2) ** b) for x in range(2, 37)]
    lines('ees-21-tenth.svg', 'The 80 percent learning curve. Unit 8 takes 51.2 hours, unit 10 takes 47.7 hours and unit 16 takes 41 hours',
          'Hours for each unit, 80% learning rate', [(pts, BLUE, '', (0, 0), 'end')], (0, 18), (0, 110), (1, 2, 4, 8, 10, 16),
          (0, 20, 40, 60, 80, 100), 'unit number', 'hours', 'Unit 10 must land between unit 8 and unit 16.',
          [(8, 51.2, INK, '51.2', -2, -14, 'middle'), (10, 47.65, GREEN, 'unit 10: 47.7', 6, 26, 'start'), (16, 40.96, INK, '41.0', 0, -14, 'middle')])
    columns('ees-21-gates.svg', 'Hours for each of the four gates: 50, 45, 42.31 and 40.5. A dashed line at 50 shows what you say if you forget '
            'about learning', 'Hours for each gate', [(f'gate {n + 1}', [(v, BLUE, f'{v:.2f}'.rstrip('0').rstrip('.'))], '') for n, v in enumerate(h)],
            'Red line: 50 hours each, if you forget about learning.', line=50)


# ---------------- lessons 26 to 28 ----------------

def lesson_26():
    assert 2_037 * 27 == 54_999 and 2_038 * 27 == 55_026 and 40_000 / 20 == 2_000 == 100_000 / 50
    lines('ees-26-chart.svg', 'Break-even chart for pure water. Money coming in rises from zero, total cost rises from 40,000 naira, and they '
          'meet at 2,000 bags and 100,000 naira. Selling 2,500 bags gives a profit of 10,000 naira', 'The pure water business in one month',
          [([(0, 0), (3500, 175)], BLUE, 'money in', (6, 4), 'start'), ([(0, 40), (3500, 145)], ORANGE, 'total cost', (6, 4), 'start'),
           ([(0, 40), (3500, 40)], '#9ca3af', 'fixed cost', (6, 4), 'start')], (0, 3500), (0, 180), (0, 1000, 2000, 2500, 3500),
          (0, 40, 100, 160), 'bags sold in a month', '₦ thousand', 'Left of the dot she loses. Right of it she gains.',
          [(2000, 100, INK, 'break-even', -12, -10, 'end'), (2500, 125, GREEN, 'profit ₦10,000', -12, -10, 'end')], size=(760, 400))
    boxes('ees-26-round-up.svg', 'With 2,037 units the contribution is 54,999 naira, 1 naira too small. With 2,038 units it is 55,026 naira, enough',
          'The fixed cost is ₦55,000', [('2,037 units', ['2,037 × 27 = ₦54,999', '₦1 short: still a loss'], '#fee2e2'),
                                       ('2,038 units', ['2,038 × 27 = ₦55,026', 'covered, and ₦26 more'], '#dcfce7')], 'Round up, never down.')


def lesson_27():
    assert 1_000_000 + 1_500 * 14_000 == 15_000_000 + 500 * 14_000 == 22_000_000
    assert (11_000 * 40 - 340_000, 9_000 * 40 - 340_000) == (100_000, 20_000)
    lines('ees-27-two-options.svg', 'Total cost by hand and by machine. By hand starts at 1 million naira and rises fast. The machine starts at 15 '
          'million and rises slowly. They cost the same, 22 million naira, at 14,000 parts', 'Total cost of making the parts',
          [([(0, 1), (20, 31)], ORANGE, 'by hand', (6, 4), 'start'), ([(0, 15), (20, 25)], BLUE, 'by machine', (6, 4), 'start')],
          (0, 20), (0, 33), (0, 5, 10, 14, 20), (0, 10, 22, 30), 'parts made (thousand)', '₦ million',
          'The lower line is the cheaper way. Before 14,000 parts it is hands, after that the machine.',
          [(14, 22, INK, 'the same cost', -8, -14, 'end')], size=(760, 400))


def lesson_28():
    s, c = (16, 24, 18), (10, 8, 3)
    assert sum(s) == 58 and sum(c) == 21 and [round(100 * b / a, 1) for a, b in zip(s, c)] == [62.5, 33.3, 16.7]
    assert round(10_000 / .36207) == 27_619 and round(21 / 58, 5) == .36207
    assert near(36_000 / .616, 58_441.56, .005) and round(6_200 / 74_400 * 100, 1) == 8.3
    lines('ees-28-pv.svg', 'P/V chart. Profit starts at a loss of 10 thousand naira. Selling X first brings it to zero at sales of 16 thousand, Y '
          'raises it to 8 and Z to 11 thousand at sales of 58 thousand. The dashed line of the normal mix crosses zero at 27.6 thousand',
          'Profit as the sales grow',
          [([(0, 0), (58, 0)], '#9ca3af', '', (0, 0), 'end'), ([(0, -10), (16, 0)], GREEN, '', (0, 0), 'end'),
           ([(16, 0), (40, 8)], BLUE, '', (0, 0), 'end'), ([(40, 8), (58, 11)], ORANGE, '', (0, 0), 'end'),
           *[([(a, -10 + a * 21 / 58), (a + 1.5, -10 + (a + 1.5) * 21 / 58)], INK, '', (0, 0), 'end') for a in range(0, 57, 3)]],
          (0, 60), (-12, 13), (0, 16, 27.6, 40, 58), (-10, 0, 8, 11), 'sales (₦ thousand)', 'profit (₦ thousand)',
          'Dashed: the normal mix. Solid: best product first.',
          [(27.6, 0, INK, 'break-even', 10, 20, 'start'), (8, -5, GREEN, 'X', -10, -8, 'end'), (28, 4, BLUE, 'Y', -8, -12, 'end'),
           (49, 9.5, ORANGE, 'Z', 0, -14, 'middle')])


# ---------------- lessons 29 to 32 ----------------

def lesson_29():
    q = [sum(r) for r in ((1, 2, 2, 3), (2, 3, 2, 5), (3, 4, 2, 7), (4, 5, 2, 9))]
    assert q == [8, 12, 16, 20]
    lines('ees-29-market.svg', 'The market demand curve of the four buyers: 8 kg at 120 naira, 12 at 100, 16 at 80 and 20 at 60',
          'Four buyers added together', [(list(zip(q, (120, 100, 80, 60))), BLUE, '', (0, 0), 'end')], (0, 24), (0, 140), (0, 8, 12, 16, 20),
          (0, 60, 80, 100, 120), 'kg a week', '₦ a kg', 'A lower price, a bigger quantity.',
          [(a, b, BLUE, f'{a} kg', 10, -8, 'start') for a, b in zip(q, (120, 100, 80, 60))])
    s = Svg(700, 330, 'Two small graphs. Left: the price of garri falls and the point slides down along the same curve. Right: salaries rise and the '
            'whole curve moves to the right')
    for x0, head, sub in ((30, 'Moving along the curve', "garri's own price fell"), (375, 'Shifting the curve', 'salaries rose')):
        s.text(x0, 28, head, size=15, anchor='start', weight='bold')
        s.text(x0, 50, sub, size=13, anchor='start')
        s.line(x0 + 30, 70, x0 + 30, 280, INK, 1.5)
        s.line(x0 + 30, 280, x0 + 290, 280, INK, 1.5)
        s.text(x0 + 160, 302, 'quantity', size=13)
        s.text(x0 + 24, 82, 'price', size=13, anchor='end')
        s.line(x0 + 55, 95, x0 + 205, 255, BLUE, 2.5)
    s.circle(30 + 85, 127, 6, INK)
    s.circle(30 + 165, 212.3, 6, GREEN)
    arrow(s, 30 + 105, 125, 30 + 180, 205, GREEN)
    s.line(375 + 125, 95, 375 + 275, 255, ORANGE, 2.5)
    for y in (135, 215):
        x = 375 + 55 + (y - 95) * 150 / 160
        arrow(s, x + 8, y, x + 60, y, ORANGE)
    s.save('ees-29-two-moves.svg', OUT)


def lesson_30():
    assert near(30 / 20, 1.5) and near(4 / 20, .2) and 12_000 * 70 == 840_000 and 240 * 480 == 115_200 and 1.25 * .75 == .9375
    s = Svg(760, 230, 'Five small demand curves. Perfectly inelastic is a vertical line, relatively inelastic is steep, unit elastic bends, '
            'relatively elastic is nearly flat and perfectly elastic is a horizontal line')
    for j, (a, b, pts) in enumerate((('perfectly', 'inelastic: 0', [(55, 45), (55, 160)]), ('relatively', 'inelastic: below 1', [(38, 45), (75, 155)]),
                                     ('unit', 'elastic: 1', [(18 + i * 5, 165 - 2100 / (18 + i * 5)) for i in range(0, 18)]),
                                     ('relatively', 'elastic: above 1', [(14, 80), (108, 120)]), ('perfectly', 'elastic: ∞', [(12, 100), (110, 100)]))):
        x0 = 20 + 148 * j
        s.line(x0 + 8, 40, x0 + 8, 165, INK, 1.5)
        s.line(x0 + 8, 165, x0 + 118, 165, INK, 1.5)
        for p, q in zip(pts, pts[1:]):
            s.line(x0 + p[0], p[1], x0 + q[0], q[1], BLUE, 2.8)
        s.text(x0 + 62, 188, a, size=13)
        s.text(x0 + 62, 206, b, size=13, weight='bold')
    s.text(20, 24, 'Price up the side, quantity along the bottom', size=13, anchor='start')
    s.save('ees-30-five.svg', OUT)
    boxes('ees-30-signs.svg', 'A plus sign means substitutes such as tea and coffee, a minus sign means complements such as petrol and cars',
          'The sign of the cross elasticity', [('+1.5: substitutes', ['tea costs 10% more', 'coffee sells 15% more'], '#dcfce7'),
                                              ('-1.5: complements', ['petrol costs 10% more', 'cars sell 15% less'], '#fee2e2')], 'The sign tells you the relationship.')


def lesson_32():
    tp = [10 * n * n - n ** 3 for n in range(0, 9)]
    assert tp[1:] == [9, 32, 63, 96, 125, 144, 147, 128]
    assert [b - a for a, b in zip(tp, tp[1:])] == [9, 23, 31, 33, 29, 19, 3, -19] and [tp[n] // n for n in range(1, 9)] == [9, 16, 21, 24, 25, 24, 21, 16]
    lines('ees-32-kitchen.svg', 'Meals a day for 1 to 8 cooks with one stove. The total rises to 147 meals at 7 cooks and falls to 128 at 8 cooks',
          'Meals in a day, one stove', [(list(enumerate(tp)), BLUE, '', (0, 0), 'end')], (0, 9), (0, 170), tuple(range(1, 9)), (0, 50, 100, 150),
          'cooks', 'meals', 'The fourth cook adds the most. The eighth makes it worse.',
          [(4, 96, GREEN, 'biggest step: +33', -10, -8, 'end'), (7, 147, INK, 'most meals: 147', 0, -14, 'middle'), (8, 128, RED, '128', 12, 5, 'start')])
    ac = [(q, 400 / q + q + 10) for q in range(6, 41)]
    mc = [(q, 2 * q + 10) for q in range(2, 36)]
    assert min(ac, key=lambda p: p[1]) == (20, 50) and 2 * 20 + 10 == 50
    lines('ees-32-u.svg', 'The average cost curve falls and then rises like the letter U. The marginal cost line crosses it at its lowest point',
          'Average cost and marginal cost', [(ac, BLUE, 'average cost', (6, 4), 'start'), (mc, ORANGE, 'marginal cost', (6, 4), 'start')],
          (0, 40), (0, 90), (0, 10, 20, 30, 40), (0, 25, 50, 75), 'units made', '₦ a unit', 'Left of the dot the average falls. Right of it the average rises.',
          [(20, 50, GREEN, 'cheapest', 0, 26, 'start')], size=(760, 400), right=130)


# ---------------- lessons 33 and 34 ----------------

def lesson_33():
    assert 90 - 3 * 15 == 15 + 2 * 15 == 45 and (15 + 40) - (90 - 60) == 25 == (90 - 30) - (15 + 20)
    assert 120 - 40 == 20 + 60 == 80 and 100 - 24 == 40 + 36 == 76
    lines('ees-33-gaps.svg', 'Demand and supply cross at a price of 15 and a quantity of 45. At a price of 20 there is a surplus of 25, and at a price '
          'of 10 there is a shortage of 25', 'Too high, too low, just right',
          [([(6, 28), (90, 0)], BLUE, 'demand', (6, -8), 'start'), ([(15, 0), (71, 28)], ORANGE, 'supply', (6, 4), 'start'),
           ([(30, 20), (55, 20)], RED, '', (0, 0), 'end'), ([(35, 10), (60, 10)], RED, '', (0, 0), 'end')],
          (0, 95), (0, 30), (0, 30, 45, 60, 90), (0, 10, 15, 20), 'quantity', 'price', 'The price moves until the gap is gone.',
          [(45, 15, GREEN, 'equilibrium', -14, 5, 'end'), (30, 20, RED, '', 0, 0, 'end'), (55, 20, RED, 'surplus 25', 14, -4, 'start'),
           (35, 10, RED, 'shortage 25', -14, 16, 'end'), (60, 10, RED, '', 0, 0, 'end')])
    lines('ees-33-shift.svg', 'When salaries rise the demand line moves right, and the crossing point moves from a price of 16 and a quantity of 68 to a '
          'price of 20 and a quantity of 80', 'Salaries rise: demand moves right',
          [([(40, 30), (100, 0)], BLUE, '', (0, 0), 'end'), ([(60, 30), (120, 0)], RED, '', (0, 0), 'end'),
           ([(20, 0), (110, 30)], ORANGE, 'supply', (6, 4), 'start')], (0, 125), (0, 32), (0, 40, 68, 80, 120), (0, 8, 16, 20, 28), 'quantity', 'price',
          'Both the price and the quantity rose.',
          [(68, 16, INK, 'before', -16, 5, 'end'), (80, 20, GREEN, 'after', 0, -16, 'middle')])
    s = Svg(700, 190, 'A price line. The seller accepts from 2,800 naira, the price is 3,500 and the buyer would pay up to 5,000. The seller gains 700 and '
            'the buyer gains 1,500')
    s.text(20, 28, 'One pair of shoes', size=15, anchor='start', weight='bold')
    X = lambda v: 60 + (v - 2_800) * 580 / 2_200
    s.rect(X(2_800), 70, X(3_500) - X(2_800), 44, ORANGE)
    s.rect(X(3_500), 70, X(5_000) - X(3_500), 44, BLUE)
    s.text((X(2_800) + X(3_500)) / 2, 97, 'seller gains ₦700', size=13, color='#ffffff', weight='bold')
    s.text((X(3_500) + X(5_000)) / 2, 97, 'buyer gains ₦1,500', size=13, color='#ffffff', weight='bold')
    for v, a, b in ((2_800, '₦2,800', 'seller accepts'), (3_500, '₦3,500', 'the price'), (5_000, '₦5,000', 'buyer would pay')):
        s.line(X(v), 60, X(v), 124, INK, 2)
        s.text(X(v), 144, a, size=14, weight='bold')
        s.text(X(v), 164, b, size=13)
    s.save('ees-33-shoes.svg', OUT)


def lesson_34():
    assert round(50_000 * .3 * 10 / 365, 2) == 410.96 and 1_400_000 * 3.3522 == 4_693_080 and round(1_400_000 * 3.7908) == 5_307_120
    assert (pa(.15, 5), pa(.10, 5)) == (3.3522, 3.7908)
    boxes('ees-34-accounts.svg', 'Current account for money that goes in and out every day, savings for a little left over, fixed deposit for one big sum, '
          'recurring deposit for the same amount every month', 'Which account?',
          [('Current', ['in and out all day', 'the trader'], '#dbeafe'), ('Savings', ['a little left over', 'the teacher'], '#dcfce7'),
           ('Fixed deposit', ['one big sum, locked', 'the man who sold land'], '#fef3c7'), ('Recurring deposit', ['the same every month', 'the student'], '#ede9fe')])
    two_bars('ees-34-overdraft.svg', 'Interest on an overdraft of 50,000 naira at 30 percent a year: 411 naira for 10 days and 15,000 naira for a year',
             'Interest on ₦50,000 at 30% a year', [('10 days', [('', 411, GREEN)]), ('a whole year', [('', 15_000, RED)])], 'Good for a few days. Bad for a year.')
    s = Svg(700, 230, 'The present worth of the same project: minus 306,920 naira at 15 percent and plus 307,120 naira at 10 percent')
    s.text(20, 28, 'One project, two interest rates', size=15, anchor='start', weight='bold')
    s.line(380, 48, 380, 180, INK, 2)
    s.rect(160, 58, 220, 44, RED)
    s.rect(380, 124, 220, 44, GREEN)
    s.text(270, 85, '−₦306,920', size=14, color='#ffffff', weight='bold')
    s.text(490, 151, '+₦307,120', size=14, color='#ffffff', weight='bold')
    s.text(20, 85, 'MARR 15%', size=14, anchor='start')
    s.text(20, 151, 'MARR 10%', size=14, anchor='start')
    s.text(380, 200, 'zero', size=13)
    s.text(20, 220, 'Cheaper money saves the project.', size=14, anchor='start', color=GREEN, weight='bold')
    s.save('ees-34-marr.svg', OUT)


# ---------------- lessons 35 to 38 (the other pictures are in engineering_economics_sweep.py) ----------------

def lesson_35():
    assert (pf(.05, 40), pf(.10, 40)) == (.1420, .0221) and 2.21 / 14.2 < 1 / 6
    two_bars('ees-35-forty-years.svg', '100 million naira in year 40 is worth 14.2 million naira today at 5 percent, but only 2.21 million at 10 percent',
             '₦100,000,000 in year 40, in today\'s money', [('at 5%', [('', 14_200_000, BLUE)]), ('at 10%', [('', 2_210_000, ORANGE)])],
             'Far away, a small change in the rate is a big change in the value.')
    boxes('ees-35-levels.svg', 'Three levels of decision. Operating: small and regular, lower managers. Administrative: medium, middle managers. '
          'Strategic: big, new and long, top management', 'Who decides?',
          [('Operating', ['small and regular', 'lower managers', 'a printer'], '#dcfce7'), ('Administrative', ['medium', 'middle managers', 'one more machine'], '#fef3c7'),
           ('Strategic', ['big, new and long', 'top management', 'a new business'], '#fee2e2')], cols=3)


def lesson_36():
    assert (pf(.10, 1), pa(.10, 10)) == (.9091, 6.1446) and round(50_000 * .9091) - round(5_000 * 6.1446) == 14_732


def lesson_37():
    boxes('ees-37-three.svg', 'Operations never end. A project ends and has one goal. A programme is many projects with a bigger goal', 'Does it end?',
          [('Operations', ['no end', 'teaching every term'], '#fee2e2'), ('Project', ['it ends, one goal', 'one school block'], '#dbeafe'),
           ('Programme', ['many projects', 'fifty school blocks'], '#dcfce7')], cols=3)
    s = Svg(700, 300, 'A triangle with quality at the top, time at the left and cost at the right. Pulling one corner moves the others')
    s.text(20, 28, 'Pull one corner, and the others move', size=15, anchor='start', weight='bold')
    s.path('M 350 85 L 190 245 L 510 245 Z', INK, 2.5, fill='#dbeafe')
    for x, y, a, b, c, anc in ((350, 72, 'Quality', '', GREEN, 'middle'), (176, 240, 'Time', 'finish on the date', ORANGE, 'end'), (524, 240, 'Cost', 'stay in the budget', RED, 'start')):
        s.text(x, y, a, size=16, color=c, weight='bold', anchor=anc)
        if b:
            s.text(x, y + 20, b, size=13, anchor=anc)
    s.text(350, 205, 'the project', size=14)
    s.save('ees-37-triangle.svg', OUT)


def lesson_38():
    assert 10_500_000 - 9_000_000 == 1_500_000 and 1_200_000 + 900_000 + 100_000 == 2_200_000 and 56_000_000 + 5_600_000 == 61_600_000
    two_bars('ees-38-week-six.svg', 'At week 6 the plan is 9 million naira and the actual spending is 10.5 million, which is 1.5 million over', 'Money spent by week 6',
             [('the plan', [('', 9_000_000, BLUE)]), ('what really happened', [('', 9_000_000, BLUE), ('over', 1_500_000, RED)])], 'Found in week 6, not at the end.')
    boxes('ees-38-contracts.svg', 'The job costs 6 million naira more than expected. Fixed price: the seller loses 6 million. Cost plus 10 percent: the buyer pays '
          '61.6 million and the seller earns 5.6 million', 'The job costs ₦6 million more than expected',
          [('Fixed price', ['buyer pays ₦50.0m', 'seller loses ₦6.0m'], '#fee2e2'), ('Cost plus 10%', ['buyer pays ₦61.6m', 'seller earns ₦5.6m'], '#dcfce7')],
          'The contract decides whose pocket it comes from.')


LESSONS = [lesson_25, lesson_39, lesson_40, lesson_41, lesson_42, lesson_43, lesson_20, lesson_21, lesson_26, lesson_27, lesson_28, lesson_29, lesson_30, lesson_32, lesson_33, lesson_34, lesson_35, lesson_36, lesson_37, lesson_38]

if __name__ == '__main__':
    for lesson in LESSONS:
        lesson()
    print('engineering economics in simple words: numbers checked, pictures drawn')
