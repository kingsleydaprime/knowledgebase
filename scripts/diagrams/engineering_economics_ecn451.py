"""Draw the pictures added when the ECN 451 lessons were rewritten in simple words, and
check every number their worked steps and quizzes print.

    python3 scripts/diagrams/engineering_economics_ecn451.py      # run from the vault root

Lessons so far: 01, 04, 05, 06, 07, 08, 09, 11, 12, 13, 14, 15, 16, 17, 18, 19, 22, 23, 24 (2026-12-23). Output: engineering-economics/images/ecn451-*.svg.
The older pictures of these lessons are in engineering_economics.py and engineering_economics_sweep.py.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from svgkit import FONT, INK, Svg, save_dot  # noqa: E402
from maths_sweep import BLUE, GREEN, GREY, ORANGE, RED, Plot, arrow  # noqa: E402

OUT = os.path.join('engineering-economics', 'images')
PALE = '#d1d5db'
M = 1_000_000
LIGHT = '#60a5fa'


def naira(v):
    return f'₦{v:,.0f}'


# ---------------- lesson 01 ----------------

BUDGET, YEARS = 500_000, 3
# option -> (parts paid today, running cost a year, salvage value)
GEN = {'A': ([('new generator', 480_000, BLUE)], 240_000, 120_000),
       'B': ([('repair', 150_000, BLUE), ('solar panels', 300_000, GREEN)], 150_000, 60_000)}


def life_cost(today, run, years, salvage):
    return today + run * years - salvage


def gen_cost(k, run=None):
    parts, r, sv = GEN[k]
    return life_cost(sum(p[1] for p in parts), r if run is None else run, YEARS, sv)


def make(n):
    return 300_000 + 250 * n


def buy(n):
    return 500 * n


BRIDGES = [('Bridge 1', 900, True), ('Bridge 2', 280, True), ('Bridge 3', 200, False)]


def check_01():
    assert BUDGET - 480_000 == 20_000 and BUDGET - 150_000 - 300_000 == 50_000
    assert 240_000 * 3 == 720_000 and 150_000 * 3 == 450_000
    assert gen_cost('A') == 1_080_000 and gen_cost('B') == 840_000
    assert gen_cost('A') - gen_cost('B') == 240_000
    assert gen_cost('B', 220_000) == 1_050_000 and gen_cost('B', 250_000) == 1_140_000
    assert gen_cost('B', 230_000) == gen_cost('A')
    assert 900 / 300 == 3 and 900 - 300 == 600 and 300 - 280 == 20
    assert (buy(1000), make(1000)) == (500_000, 550_000)
    assert (buy(2000), make(2000)) == (1_000_000, 800_000)
    # quiz, on fresh numbers
    assert life_cost(200_000, 50_000, 4, 40_000) == 360_000
    assert 300 * 20_000 - (1_500_000 + 300 * 14_000) == 300_000


def two_questions():
    src = (f'digraph {{ bgcolor="white"; pad=0.25; rankdir=TB; nodesep=0.7; ranksep=0.45;\n'
           f'node [fontname="{FONT}", fontsize=14, shape=box, style="rounded,filled", color="{INK}", penwidth=1.2];\n'
           f'edge [fontname="{FONT}", fontsize=13, color="{INK}"];\n'
           'i [label="A design", fillcolor="#f3f4f6"];\n'
           'w [label="Will it work?", fillcolor="#dbeafe"];\n'
           'm [label="Is it worth the money?", fillcolor="#fef3c7"];\n'
           'g [label="A good solution", fillcolor="#bbf7d0"];\n'
           'n1 [label="Not a solution", fillcolor="#fecaca"];\n'
           'n2 [label="Works, but a bad choice", fillcolor="#fecaca"];\n'
           'i -> w; w -> m [label="  yes"]; m -> g [label="  yes"];\n'
           '{rank=same; w -> n1 [label=" no "];}\n{rank=same; m -> n2 [label=" no "];}\n}')
    save_dot(src, 'ecn451-two-questions.svg',
             'A design faces two questions. Will it work? If no, it is not a solution. If yes: is it worth the money? '
             'If no, it works but is a bad choice. If yes, it is a good solution', OUT)


def scarcity():
    s = Svg(700, 250, 'The same 500,000 naira spent two ways. Option A: 480,000 on a new generator, 20,000 left. '
                      'Option B: 150,000 on repairs and 300,000 on solar panels, 50,000 left')
    x0, scale = 40, 620 / BUDGET
    for k, y in (('A', 50), ('B', 155)):
        x, left = x0, BUDGET
        s.text(x0, y - 12, f'Option {k}', size=15, anchor='start', weight='bold')
        for lab, v, col in GEN[k][0]:
            s.rect(x, y, v * scale, 46, col)
            s.text(x + v * scale / 2, y + 20, lab, size=13, color='#ffffff', weight='bold')
            s.text(x + v * scale / 2, y + 37, naira(v), size=13, color='#ffffff')
            x, left = x + v * scale, left - v
        s.rect(x, y, left * scale, 46, PALE)
        s.text(x0 + BUDGET * scale, y + 64, f'{naira(left)} left', size=13, anchor='end')
    s.save('ecn451-scarcity.svg', OUT)


def generator_cash_flow():
    s = Svg(700, 330, 'Cash flow of option A on a time line. Money out, arrows down: 480,000 today and 240,000 in each '
                      'of years 1, 2 and 3. Money in, arrow up: 120,000 at the end of year 3')
    base, k = 120, 150 / 480_000
    xs = [90, 260, 430, 600]
    s.line(50, base, 650, base, INK, 2)
    for i, x in enumerate(xs):
        s.line(x, base - 5, x, base + 5, INK, 2)
        v = 480_000 if i == 0 else 240_000
        arrow(s, x, base + 4, x, base + v * k + 12, RED, 3)
        s.text(x, base + v * k + 32, naira(v), size=14, color=RED, weight='bold')
        s.text(x - 12, base - 12, 'today' if i == 0 else f'year {i}', size=13, anchor='end')
    arrow(s, xs[3], base - 4, xs[3], base - 120_000 * k - 22, GREEN, 3)
    s.text(xs[3], base - 120_000 * k - 32, naira(120_000), size=14, color=GREEN, weight='bold')
    s.text(50, 30, 'up = money in', size=13, color=GREEN, anchor='start')
    s.text(50, 50, 'down = money out', size=13, color=RED, anchor='start')
    s.save('ecn451-generator-cash-flow.svg', OUT)


def seven_steps():
    steps = [('1. Identify the problem', 'What is wrong?'), ('2. Develop alternatives', 'What could we do?'),
             ('3. Estimate the cash flows', 'What will each one cost and earn?'),
             ('4. Compare the options', 'Which one wins on money?'),
             ('5. Consider the risk', 'What if our numbers are wrong?'),
             ('6. Select the best option', 'Which one do we choose?'),
             ('7. Implement and monitor', 'Did it do what we expected?')]
    body = [f'n{i} [label=<<b>{a}</b><br/>{b}>, width=3.6];' for i, (a, b) in enumerate(steps)]
    body += [f'n{i} -> n{i + 1};' for i in range(6)]
    save_dot(f'digraph {{ bgcolor="white"; pad=0.25; rankdir=TB; ranksep=0.28;\n'
             f'node [fontname="{FONT}", fontsize=14, shape=box, style="rounded,filled", fillcolor="#dbeafe", '
             f'color="{INK}", penwidth=1.2];\nedge [color="{INK}"];\n' + '\n'.join(body) + '\n}',
             'ecn451-seven-steps.svg',
             'The seven steps in order, each with its question. 1 identify the problem, 2 develop alternatives, '
             '3 estimate the cash flows, 4 compare the options, 5 consider the risk, 6 select the best option, '
             '7 implement and monitor', OUT)


def three_year_cost():
    s = Svg(700, 300, 'Three-year cost of the two options. A: 480,000 today plus 720,000 running, minus 120,000 back, is '
                      '1,080,000. B: 450,000 today plus 450,000 running, minus 60,000 back, is 840,000')
    x0, scale = 40, 610 / 1_200_000
    for k, y in (('A', 55), ('B', 180)):
        parts, run, sv = GEN[k]
        today, x = sum(p[1] for p in parts), x0
        s.text(x0, y - 12, f'Option {k}', size=15, anchor='start', weight='bold')
        for lab, v, col in (('paid today', today, BLUE), ('running, 3 years', run * YEARS, ORANGE)):
            s.rect(x, y, v * scale, 42, col)
            s.text(x + v * scale / 2, y + 18, lab, size=13, color='#111827' if col == ORANGE else '#ffffff', weight='bold')
            s.text(x + v * scale / 2, y + 34, naira(v), size=13, color='#111827' if col == ORANGE else '#ffffff')
            x += v * scale
        s.rect(x - sv * scale, y + 48, sv * scale, 12, GREEN)
        s.text(x - sv * scale - 8, y + 59, f'{naira(sv)} back when sold', size=13, color=GREEN, anchor='end')
        s.text(x0, y + 59, f'total {naira(gen_cost(k))}', size=15, anchor='start', weight='bold')
    s.save('ecn451-three-year-cost.svg', OUT)


def flip():
    s = Svg(700, 360, 'Option B costs more in total as its yearly running cost rises. It stays below option A, 1,080,000, '
                      'until the running cost reaches 230,000 a year')
    p = Plot(s, 100, 300, 560, 250, (100, 300), (600, 1300))
    p.axes(xt=(100, 150, 200, 250, 300), yt=(600, 800, 1000, 1200))
    p.curve(lambda r: gen_cost('A') / 1000, RED, 100, 300)
    p.curve(lambda r: gen_cost('B', r * 1000) / 1000, BLUE, 100, 300)
    s.line(p.X(230), p.Y(1080), p.X(230), p.y0, GREY, 1.5, '5 4')
    for r, t, dx, dy, an in ((150, 'our estimate', 10, 20, 'start'), (230, '230: same cost', 12, 24, 'start')):
        s.circle(p.X(r), p.Y(gen_cost('B', r * 1000) / 1000), 6, INK)
        s.text(p.X(r) + dx, p.Y(gen_cost('B', r * 1000) / 1000) + dy, t, size=13, anchor=an)
    s.text(p.X(104), p.Y(1080) - 10, 'option A', size=14, color=RED, anchor='start', weight='bold')
    s.text(p.X(104), p.Y(840), 'option B', size=14, color=BLUE, anchor='start', weight='bold')
    s.text(380, 345, "B's running cost each year (thousands of naira)", size=13)
    s.text(100, 28, 'three-year cost (thousands of naira)', size=13, anchor='start')
    s.save('ecn451-flip.svg', OUT)


def bridges():
    s = Svg(640, 360, 'Three bridge designs against a budget of 300 million naira. Bridge 1 is strong but costs 900 million. '
                      'Bridge 2 is strong and costs 280 million. Bridge 3 costs 200 million but fails the strength test')
    base, k = 285, 235 / 900
    for i, (lab, v, ok) in enumerate(BRIDGES):
        x = 130 + i * 165
        good = ok and v <= 300
        s.rect(x, base - v * k, 80, v * k, GREEN if good else PALE)
        s.text(x + 40, base - v * k + 22, f'₦{v}m', size=15, weight='bold', color='#ffffff' if good else INK)
        s.text(x + 40, base + 22, lab, size=14, weight='bold')
        s.text(x + 40, base + 41, 'strong enough' if ok else 'too weak', size=13, color=GREEN if ok else RED)
        s.text(x + 40, base + 60, 'can pay' if v <= 300 else 'cannot pay', size=13, color=GREEN if v <= 300 else RED)
    s.line(60, base, 600, base, INK, 1.8)
    s.line(60, base - 300 * k, 600, base - 300 * k, RED, 2, '7 4')
    s.text(600, base - 300 * k - 26, 'budget: ₦300 million', size=13, color=RED, anchor='end', weight='bold')
    s.save('ecn451-bridges.svg', OUT)


def make_or_buy():
    s = Svg(700, 370, 'Cost of making and of buying against the number of casings. At 1,000 casings buying is cheaper, '
                      '500,000 against 550,000. At 2,000 making is cheaper, 800,000 against 1,000,000')
    p = Plot(s, 100, 300, 540, 250, (0, 2500), (0, 1250))
    p.axes(xt=(500, 1000, 1500, 2000, 2500), yt=(250, 500, 750, 1000, 1250))
    p.curve(lambda n: buy(n) / 1000, BLUE, 0, 2500)
    p.curve(lambda n: make(n) / 1000, ORANGE, 0, 2500)
    for n in (1000, 2000):
        s.line(p.X(n), p.y0, p.X(n), p.Y(max(buy(n), make(n)) / 1000), GREY, 1.5, '5 4')
        s.circle(p.X(n), p.Y(buy(n) / 1000), 6, BLUE)
        s.circle(p.X(n), p.Y(make(n) / 1000), 6, ORANGE)
    s.text(p.X(2150), p.Y(1150) - 8, 'buy', size=15, color=BLUE, anchor='end', weight='bold')
    s.text(p.X(2300), p.Y(780), 'make', size=15, color='#b45309', anchor='middle', weight='bold')
    s.text(370, 350, 'number of casings', size=13)
    s.text(100, 28, 'total cost (thousands of naira)', size=13, anchor='start')
    s.save('ecn451-make-or-buy.svg', OUT)


# ---------------- lesson 04 ----------------

def forward(p, i):
    return p * (1 + i)


def back(f, i):
    return f / (1 + i)


def loan(principal, i, years=2):
    """Equal parts of the principal each year, plus interest on what is still owed: [(part, interest)]."""
    part = principal / years
    return [(part, i * (principal - part * k)) for k in range(years)]


def close(a, b):
    return abs(a - b) < 1e-6


# (year, naira: + in and - out, name)
MACHINE = ([(0, -600_000, 'first cost'), (2, -150_000, 'overhaul'), (3, 120_000, 'salvage value')]
           + [(y, -80_000, 'O&M') for y in (1, 2, 3)] + [(y, 400_000, 'revenue') for y in (1, 2, 3)])
LOAN = loan(200_000, 0.10)
LOAN_FLOWS = [(0, 200_000, '')] + [(k + 1, -(a + b), '') for k, (a, b) in enumerate(LOAN)]
SHOP = [(y, -120_000, 'rent') for y in (0, 1, 2)] + [(y, 250_000, 'revenue') for y in (1, 2, 3)]
QUIZ_MACHINE = [(0, -50_000, 'cost')] + [(y, 20_000, 'earned') for y in (1, 2, 3)] + [(3, 5_000, 'sold')]


def check_04():
    assert close(forward(100, 0.10), 110) and close(back(110, 0.10), 100)
    assert close(forward(100_000, 0.10), 110_000)
    assert 110_000 - 106_000 == 4_000 and 115_000 - 110_000 == 5_000
    assert close(back(330_000, 0.10), 300_000) and close(forward(300_000, 0.10), 330_000)
    assert 300_000 - 290_000 == 10_000
    assert LOAN == [(100_000, 20_000), (100_000, 10_000)]
    assert [f[1] for f in LOAN_FLOWS] == [200_000, -120_000, -110_000]
    assert close(0.10 * 120_000, 12_000)
    # quiz, on fresh numbers
    assert close(forward(50_000, 0.12), 56_000) and close(back(230_000, 0.15), 200_000)
    assert close(sum(loan(2_000, 0.10)[0]), 1_200) and close(sum(loan(6_000, 0.05)[1]), 3_150)


def cash_flow(name, title, flows, side, longest=130):
    """Arrows on a time line, all to one scale. Two flows of one year on the same side stand next to each other."""
    k = longest / max(abs(f[1]) for f in flows)
    up, down = (max([abs(f[1]) for f in flows if f[1] * d > 0], default=0) * k for d in (1, -1))
    base, last = 100 + up, max(f[0] for f in flows)
    step = 165 if last <= 3 else 510 / last
    s = Svg(700, round(base + down + 60), title)
    s.text(20, 26, side, size=14, anchor='start', weight='bold')
    s.text(20, 46, 'up = money in', size=13, color=GREEN, anchor='start')
    s.text(20, 64, 'down = money out', size=13, color=RED, anchor='start')
    s.line(40, base, min(80 + step * last + 105, 685), base, INK, 2)
    for y in range(last + 1):
        x = 80 + step * y
        s.line(x, base - 6, x, base + 6, INK, 2)
        s.text(x - 10, base - 9, y, size=14, anchor='end', weight='bold')
    seen = {}
    for y, v, lab in sorted(flows, key=lambda f: (f[0], -abs(f[1]))):
        d = 1 if v > 0 else -1
        n = seen[y, d] = seen.get((y, d), -1) + 1
        x, tip, col = 80 + step * y + 70 * n, base - d * abs(v) * k, GREEN if d > 0 else RED
        arrow(s, x, base, x, tip, col, 3)
        if d > 0:
            s.text(x, tip - (26 if lab else 10), naira(v), size=14, color=col, weight='bold')
            s.text(x, tip - 10, lab, size=13, color=col)
        else:
            s.text(x, tip + 20, naira(-v), size=14, color=col, weight='bold')
            s.text(x, tip + 36, lab, size=13, color=col)
    s.save(name, OUT)


def one_year():
    s = Svg(700, 230, 'Moving money one year at 10 percent. 100 naira today times 1.10 is 110 naira in one year, which is '
                      'compounding. 110 naira divided by 1.10 is 100 naira today, which is discounting')
    for x, v, lab in ((40, 100, 'today'), (520, 110, 'in one year')):
        s.rect(x, 80, 140, 70, '#dbeafe', stroke=BLUE, width=1.5)
        s.text(x + 70, 124, naira(v), size=22, weight='bold')
        s.text(x + 70, 176, lab, size=14)
    arrow(s, 200, 95, 500, 95, GREEN, 3)
    s.text(350, 60, 'compounding: go forward', size=14, color=GREEN, weight='bold')
    s.text(350, 82, '× 1.10', size=16, color=GREEN)
    arrow(s, 500, 135, 200, 135, ORANGE, 3)
    s.text(350, 160, '÷ 1.10', size=16, color='#b45309')
    s.text(350, 182, 'discounting: come back', size=14, color='#b45309', weight='bold')
    s.save('ecn451-one-year.svg', OUT)


def two_bars(name, title, heading, rows, note):
    """rows: (label, [(part label, naira, colour)])"""
    h = 94 + 78 * len(rows)
    s = Svg(700, h, title)
    k = 480 / max(sum(p[1] for p in r[1]) for r in rows)
    s.text(20, 28, heading, size=15, anchor='start', weight='bold')
    for j, (lab, parts) in enumerate(rows):
        y, x = 60 + 78 * j, 20
        s.text(x, y, lab, size=14, anchor='start')
        for plab, v, col in parts:
            s.rect(x, y + 10, v * k, 36, col)
            if plab:
                s.text(x + v * k / 2, y + 33, plab, size=13, color='#ffffff', weight='bold')
            x += v * k
        s.text(x + 10, y + 34, naira(sum(p[1] for p in parts)), size=16, anchor='start', weight='bold')
    s.text(20, h - 20, note, size=14, anchor='start', color=GREEN, weight='bold')
    s.save(name, OUT)


def year_marks():
    s = Svg(700, 190, 'A time line marked 0, 1, 2 and 3. Year 1 is the space between 0 and 1. The mark at 1 is both the '
                      'end of year 1 and the start of year 2')
    base, xs = 80, [70, 250, 430, 610]
    s.line(50, base, 640, base, INK, 2)
    for i, x in enumerate(xs):
        s.line(x, base - 9, x, base + 9, INK, 2.5)
        s.text(x, base + 28, i, size=16, weight='bold')
        if i < 3:
            s.rect(x + 6, base - 42, 168, 26, '#dbeafe')
            s.text(x + 90, base - 24, f'year {i + 1}', size=14)
    s.circle(xs[1], base, 6, RED)
    s.text(xs[0], 146, 'start of year 1', size=13)
    s.text(xs[1], 146, 'end of year 1', size=13, color=RED, weight='bold')
    s.text(xs[1], 166, '= start of year 2', size=13, color=RED, weight='bold')
    s.text(xs[2], 146, 'end of year 2', size=13)
    s.text(xs[2], 166, '= start of year 3', size=13)
    s.text(xs[3], 146, 'end of year 3', size=13)
    s.save('ecn451-year-marks.svg', OUT)


def lesson_04():
    one_year()
    f = forward(100_000, 0.10)
    two_bars('ecn451-now-or-later.svg', 'Both offers one year from now. 100,000 naira saved at 10 percent becomes 110,000. '
             'Waiting gives 106,000. Taking it today is ahead by 4,000', 'What you have one year from now',
             [('take it today and save it', [('₦100,000', 100_000, BLUE), ('', f - 100_000, GREEN)]),
              ('wait for next year', [('₦106,000', 106_000, GREY)])],
             f'Taking it today is ahead by {naira(f - 106_000)}. The green part is the interest.')
    p = back(330_000, 0.10)
    two_bars('ecn451-promise-today.svg', 'Both offers today. The promise of 330,000 naira in one year is worth 300,000 today '
             'at 10 percent. The cash is 290,000. The promise is better by 10,000', 'What each offer is worth today',
             [('the promise: ₦330,000 ÷ 1.10', [('', p, BLUE)]), ('the cash', [('', 290_000, GREY)])],
             f'The promise is better by {naira(p - 290_000)}.')
    two_bars('ecn451-loan-payments.svg', 'The two loan payments. Payment 1 is 100,000 of principal and 20,000 of interest, '
             '120,000. Payment 2 is 100,000 of principal and 10,000 of interest, 110,000', 'What you pay each year',
             [(f'payment {k + 1}: interest {naira(b)}', [('principal ₦100,000', a, BLUE), ('', b, ORANGE)])
              for k, (a, b) in enumerate(LOAN)], 'The orange part is the interest. It is smaller in year 2.')
    year_marks()
    cash_flow('ecn451-five-kinds.svg', 'Cash flow diagram of a machine from the owner\'s side. Down: first cost 600,000 today, '
              'O and M 80,000 at 1, 2 and 3, overhaul 150,000 at 2. Up: revenue 400,000 at 1, 2 and 3, salvage value 120,000 '
              'at 3', MACHINE, "The owner's side")
    cash_flow('ecn451-loan-borrower.svg', 'The loan from the borrower\'s side: 200,000 up at 0, 120,000 down at 1, 110,000 '
              'down at 2', LOAN_FLOWS, "The borrower's side", 90)
    cash_flow('ecn451-loan-bank.svg', 'The loan from the bank\'s side: 200,000 down at 0, 120,000 up at 1, 110,000 up at 2',
              [(y, -v, n) for y, v, n in LOAN_FLOWS], "The bank's side", 90)
    cash_flow('ecn451-shop.svg', 'The shop from the owner\'s side: rent 120,000 down at 0, 1 and 2, revenue 250,000 up at 1, '
              '2 and 3', SHOP, "The shop owner's side")
    cash_flow('ecn451-quiz-machine.svg', 'The machine from the owner\'s side: 50,000 down at 0, 20,000 up at 1, 2 and 3, and '
              'a separate 5,000 up at 3', QUIZ_MACHINE, "The owner's side")


# ---------------- lesson 05 ----------------

def simple(p, i, n):
    return p + p * i * n


def compound(p, i, n):
    return p * (1 + i) ** n


def discount(f, i, n):
    return f / (1 + i) ** n


FIVE = [discount(1_000, 0.10, n) for n in range(1, 6)]


def fair_rows(k, i=0.10):
    """Every line of the fair generator table, to the nearest naira: today, three running costs, salvage."""
    parts, run, salvage = GEN[k]
    return [sum(p[1] for p in parts)] + [round(discount(run, i, n)) for n in (1, 2, 3)] + [-round(discount(salvage, i, 3))]


def check_05():
    assert close(200_000 * 0.05 * 4, 40_000) and close(simple(200_000, 0.05, 4), 240_000)
    assert [round(compound(100_000, 0.10, n), 6) for n in (1, 2, 3)] == [110_000, 121_000, 133_100]
    assert close(133_100 - simple(100_000, 0.10, 3), 3_100) and close(1.1 ** 3, 1.331)
    assert close(1.08 ** 3, 1.259712) and close(compound(500_000, 0.08, 3), 629_856)
    assert close(1.2 ** 3, 1.728) and close(discount(432_000, 0.20, 3), 250_000)
    assert close(simple(100_000, 0.10, 5), 150_000) and close(compound(100_000, 0.10, 5), 161_051)
    assert close(simple(100_000, 0.10, 20), 300_000) and round(compound(100_000, 0.10, 20)) == 672_750
    assert close(compound(100_000, 0.05, 2), 110_250)
    assert [round(v, 2) for v in FIVE] == [909.09, 826.45, 751.31, 683.01, 620.92]
    assert round(sum(round(v, 2) for v in FIVE), 2) == 3_790.78 and round(sum(FIVE)) == 3_791 and 4_000 - 3_791 == 209
    assert close(1.1 ** 4, 1.4641) and close(1.1 ** 5, 1.61051)
    assert fair_rows('A') == [480_000, 218_182, 198_347, 180_316, -90_158] and sum(fair_rows('A')) == 986_687
    assert fair_rows('B') == [450_000, 136_364, 123_967, 112_697, -45_079] and sum(fair_rows('B')) == 777_949
    assert 986_687 - 777_949 == 208_738
    # quiz, on fresh numbers
    assert close(compound(10_000, 0.20, 2), 14_400) and close(simple(10_000, 0.20, 2), 14_000)
    assert round(sum(discount(2_000, 0.10, n) for n in (1, 2, 3)), 2) == 4_973.70
    assert close(150_000 * 0.06 * 3, 27_000) and close(compound(200_000, 0.12, 3), 280_985.6)
    assert round(discount(800_000, 0.10, 2), 2) == 661_157.02
    assert close(compound(50_000, 0.10, 2) - simple(50_000, 0.10, 2), 500)
    assert close(0.10 * compound(60_000, 0.10, 2), 7_260)


def chain(name, title, values, op, col, back=False, note=None):
    """One box a year, joined by arrows that say what to multiply or divide by. values[0] is today."""
    n = len(values)
    w, gap = 118, (660 - 118 * n) / (n - 1)
    s = Svg(700, 190 if note else 160, title)
    for j, v in enumerate(values):
        x = 20 + j * (w + gap)
        s.rect(x, 60, w, 54, '#dbeafe', stroke=BLUE, width=1.5)
        s.text(x + w / 2, 94, naira(v), size=18, weight='bold')
        s.text(x + w / 2, 138, 'today' if j == 0 else f'year {j}', size=14)
        if j < n - 1:
            a, b = x + w + 6, x + w + gap - 6
            arrow(s, *((b, 87, a, 87) if back else (a, 87, b, 87)), col, 3)
            s.text((a + b) / 2, 44, op, size=15, color=col, weight='bold')
    if note:
        s.text(350, 172, note, size=14, color=GREEN, weight='bold')
    s.save(name, OUT)


def simple_or_compound():
    s = Svg(700, 370, '100,000 naira at 10 percent for 20 years. Simple interest is a straight line that reaches 300,000. '
                      'Compound interest is a curve that reaches 672,750')
    p = Plot(s, 100, 300, 540, 250, (0, 20), (0, 700))
    p.axes(xt=(5, 10, 15, 20), yt=(100, 200, 300, 400, 500, 600, 700))
    p.curve(lambda n: simple(100, 0.10, n), BLUE, 0, 20)
    p.curve(lambda n: compound(100, 0.10, n), RED, 0, 20)
    s.circle(p.X(20), p.Y(300), 6, BLUE)
    s.circle(p.X(20), p.Y(compound(100, 0.10, 20)), 6, RED)
    s.text(p.X(19.6), p.Y(300) + 30, 'simple: ₦300,000', size=14, color=BLUE, anchor='end', weight='bold')
    s.text(p.X(18.6), p.Y(672) + 6, 'compound: ₦672,750', size=14, color=RED, anchor='end', weight='bold')
    s.text(370, 350, 'years', size=13)
    s.text(100, 28, 'what ₦100,000 becomes (thousands of naira)', size=13, anchor='start')
    s.save('ecn451-simple-or-compound.svg', OUT)


def payments_today(name, title, amount, i, n):
    """n equal payments, each with the part that is left when it is brought back to today."""
    s = Svg(700, 330, title)
    base, k, gap = 260, 190 / amount, 610 / n
    worth = [discount(amount, i, y) for y in range(1, n + 1)]
    s.text(20, 28, f'Each payment is {naira(amount)}. The blue part is what it is worth today.', size=15, anchor='start',
           weight='bold')
    for j, v in enumerate(worth):
        x = 60 + gap * j
        s.rect(x, base - amount * k, 80, amount * k, PALE)
        s.rect(x, base - v * k, 80, v * k, BLUE)
        s.text(x + 40, base - v * k + 24, naira(v), size=15, color='#ffffff', weight='bold')
        s.text(x + 40, base + 22, f'year {j + 1}', size=14)
    s.line(40, base, 660, base, INK, 1.8)
    s.text(20, 312, f'Together they are worth about {naira(sum(worth))} today, not {naira(amount * n)}.', size=14,
           anchor='start', color=GREEN, weight='bold')
    s.save(name, OUT)


def lesson_05():
    two_bars('ecn451-simple-years.svg', 'Simple interest on 200,000 naira at 5 percent. The interest grows by the same 10,000 '
             'each year: 210,000, 220,000, 230,000 and 240,000', 'What your cousin owes, with simple interest',
             [(f'after {n} year' + 's' * (n > 1), [('principal ₦200,000', 200_000, BLUE),
                                                   ('', simple(200_000, 0.05, n) - 200_000, ORANGE)]) for n in (1, 2, 3, 4)],
             'The orange part is the interest: ₦10,000 more each year.')
    two_bars('ecn451-compound-years.svg', 'Compound interest on 100,000 naira at 10 percent. After year 1: 110,000. Year 2: '
             '121,000, of which 1,000 is interest on interest. Year 3: 133,100, of which 3,100 is interest on interest',
             'What ₦100,000 becomes, with compound interest',
             [(f'after {n} year' + 's' * (n > 1), [('principal ₦100,000', 100_000, BLUE), ('', 10_000 * n, ORANGE)]
               + ([('', compound(100_000, 0.10, n) - simple(100_000, 0.10, n), RED)] if n > 1 else [])) for n in (1, 2, 3)],
             'Orange: interest on the principal. Red: interest on interest.')
    chain('ecn451-forward-three.svg', 'Going forward at 8 percent: 500,000 today, 540,000 after 1 year, 583,200 after 2 years, '
          '629,856 after 3 years', [compound(500_000, 0.08, n) for n in range(4)], '× 1.08', GREEN)
    chain('ecn451-back-three.svg', 'Coming back at 20 percent: 432,000 in year 3, 360,000 in year 2, 300,000 in year 1, '
          '250,000 today', [discount(432_000, 0.20, 3 - n) for n in range(4)], '÷ 1.20', '#b45309', back=True)
    simple_or_compound()
    chain('ecn451-equivalent.svg', 'At 10 percent, 100,000 today, 110,000 in one year and 121,000 in two years are equivalent',
          [compound(100_000, 0.10, n) for n in range(3)], '× 1.10', GREEN, note='At 10%, these three are equivalent.')
    payments_today('ecn451-five-payments.svg', 'Five payments of 1,000 naira, at the end of years 1 to 5. In today\'s money '
                   'at 10 percent they are worth 909, 826, 751, 683 and 621 naira', 1_000, 0.10, 5)
    a, b = sum(fair_rows('A')), sum(fair_rows('B'))
    two_bars('ecn451-generator-fair.svg', 'Cost of the generator options in today\'s money at 10 percent. Option A is 986,687 '
             'naira and option B is 777,949', "The cost of 3 years of power, in today's money",
             [('option A: new generator', [('', a, BLUE)]), ('option B: repair and solar panels', [('', b, GREEN)])],
             f'Option B is cheaper by {naira(a - b)}.')


# ---------------- lesson 06 ----------------

def factor(kind, i, n):
    g = (1 + i) ** n
    return {'F/P': g, 'P/F': 1 / g, 'P/A': (g - 1) / (i * g), 'A/P': i * g / (g - 1), 'F/A': (g - 1) / i,
            'A/F': i / (g - 1)}[kind]


def schedule(principal, i, n):
    """The amortisation table: (owed, interest, payment, off the loan, left) for each year."""
    pay, rows = principal * factor('A/P', i, n), []
    for _ in range(n):
        interest = i * principal
        rows.append(tuple(round(v, 6) for v in (principal, interest, pay, pay - interest, principal - pay + interest)))
        principal -= pay - interest
    return rows


LOAN3 = schedule(331_000, 0.10, 3)


def check_06():
    def f(*a):
        return round(factor(*a), 4)

    assert f('F/P', 0.10, 3) == 1.331 and f('P/F', 0.10, 3) == 0.7513 and close(500_000 * 0.7513, 375_650)
    parts = [round(1 / 1.1 ** n, 4) for n in range(1, 6)]
    assert parts == [0.9091, 0.8264, 0.7513, 0.6830, 0.6209] and close(sum(parts), 3.7907) and f('P/A', 0.10, 5) == 3.7908
    assert close(0.10 * 1.61051, 0.161051) and close(0.10 * 1.4641, 0.14641)
    assert f('P/A', 0.10, 4) == 3.1699 and close(200_000 * 3.1699, 633_980)
    assert [round(discount(200_000, 0.10, n)) for n in (1, 2, 3, 4)] == [181_818, 165_289, 150_263, 136_603]
    assert close(331_000 / 0.331, 1_000_000) and close(331_000 * factor('A/P', 0.10, 3), 133_100)
    assert LOAN3 == [(331_000, 33_100, 133_100, 100_000, 231_000), (231_000, 23_100, 133_100, 110_000, 121_000),
                     (121_000, 12_100, 133_100, 121_000, 0)]
    assert f('F/A', 0.10, 4) == 4.641 and close(100_000 * 4.641, 464_100)
    assert close(sum(compound(100_000, 0.10, n) for n in range(4)), 464_100)
    assert f('A/F', 0.10, 5) == 0.1638 and close(1_000_000 * 0.1638, 163_800) and 163_800 * 5 == 819_000
    assert f('A/P', 0.10, 5) == 0.2638 and close(factor('A/P', 0.10, 5), factor('A/F', 0.10, 5) + 0.10)
    assert close(50_000 * 4.641, 232_050) and close(232_050 * 1.10, 255_255)
    assert close(sum(compound(50_000, 0.10, n) for n in (4, 3, 2, 1)), 255_255)
    # quiz, on fresh numbers: (kind, rate, years, table factor, amount, printed answer, exact answer, tolerance)
    for k, i, n, tab, amt, shown, exact, tol in (
            ('P/F', 0.12, 4, 0.6355, 300_000, 190_650, 190_655.42, 30), ('P/A', 0.09, 6, 4.4859, 75_000, 336_443, 336_443.89, 30),
            ('A/P', 0.12, 5, 0.2774, 2_000_000, 554_800, 554_819.46, 60), ('F/A', 0.08, 6, 7.3359, 50_000, 366_795, 366_796.45, 30),
            ('A/F', 0.09, 6, 0.1329, 800_000, 106_320, 106_335.83, 20)):
        assert f(k, i, n) == tab and abs(amt * tab - shown) <= 0.5, (k, amt * tab)
        assert abs(amt * factor(k, i, n) - exact) < 0.01 and abs(shown - exact) <= tol, (k, amt * factor(k, i, n))
    assert [round(v, d) for v, d in ((1.12 ** 4, 4), (1.09 ** 6, 4), (1.12 ** 5, 4), (1.08 ** 6, 5))] == [
        1.5735, 1.6771, 1.7623, 1.58687]
    assert round(0.09 * 1.6771, 5) == 0.15094 and round(0.12 * 1.7623, 5) == 0.21148


def factor_map():
    s = Svg(700, 400, 'P is one amount today, F is one amount later, A is equal yearly payments. P to F is F/P, F to P is '
                      'P/F, A to P is P/A, P to A is A/P, A to F is F/A, F to A is A/F')
    for x, y, big, small in ((30, 40, 'P', 'one amount today'), (490, 40, 'F', 'one amount later'),
                             (250, 300, 'A', 'the same amount every year')):
        s.rect(x, y, 200 if big == 'A' else 180, 76, '#dbeafe', stroke=BLUE, width=1.5)
        c = x + (100 if big == 'A' else 90)
        s.text(c, y + 38, big, size=28, weight='bold')
        s.text(c, y + 62, small, size=13)
    for x1, y1, x2, y2, lab, tx, ty, col in (
            (218, 62, 482, 62, 'F/P', 350, 50, GREEN), (482, 98, 218, 98, 'P/F', 350, 122, '#b45309'),
            (90, 124, 262, 292, 'A/P', 142, 224, GREEN), (322, 292, 150, 124, 'P/A', 268, 206, '#b45309'),
            (378, 292, 550, 124, 'F/A', 432, 206, GREEN), (610, 124, 438, 292, 'A/F', 560, 224, '#b45309')):
        arrow(s, x1, y1, x2, y2, col, 3)
        s.text(tx, ty, lab, size=18, color=col, weight='bold')
    s.save('ecn451-factor-map.svg', OUT)


def lesson_06():
    cash_flow('ecn451-factor-pf.svg', 'The company\'s side: 375,650 naira down at 0 and 500,000 up at the end of year 3',
              [(0, -375_650, 'saved today'), (3, 500_000, 'ready to pay')], "The company's side", 110)
    payments_today('ecn451-factor-pa.svg', 'Four savings of 200,000 naira. In today\'s money at 10 percent they are worth '
                   '181,818, 165,289, 150,263 and 136,603 naira', 200_000, 0.10, 4)
    two_bars('ecn451-amortisation.svg', 'Three equal payments of 133,100 naira. Interest falls from 33,100 to 23,100 to 12,100, '
             'so the part that pays the loan rises from 100,000 to 110,000 to 121,000', 'What is inside each equal payment',
             [(f'year {y + 1}: interest {naira(r[1])}', [(f'to the loan {naira(r[3])}', r[3], BLUE), ('', r[1], ORANGE)])
              for y, r in enumerate(LOAN3)], 'Orange is interest. It shrinks as the loan shrinks.')
    two_bars('ecn451-factor-fa.svg', 'Four deposits of 100,000 naira at the end of year 4: 133,100, 121,000, 110,000 and 100,000',
             'What each deposit has become at the end of year 4',
             [(f'saved at the end of year {y}', [('₦100,000', 100_000, BLUE)]
               + ([('', compound(100_000, 0.10, 4 - y) - 100_000, ORANGE)] if y < 4 else [])) for y in (1, 2, 3, 4)],
             'Together: ₦464,100. The orange part is interest.')
    cash_flow('ecn451-factor-af.svg', 'The factory\'s side: 163,800 naira down at the end of each of years 1 to 5, and 1,000,000 '
              'up at the end of year 5', [(y, -163_800, 'saved') for y in range(1, 6)] + [(5, 1_000_000, 'target')],
              "The factory's side")
    factor_map()
    cash_flow('ecn451-start-deposits.svg', 'Deposits of 50,000 naira down at 0, 1, 2 and 3, and 255,255 naira up at the end of '
              'year 4', [(y, -50_000, 'saved') for y in range(4)] + [(4, 255_255, 'collected')], "The saver's side")


# ---------------- lesson 07 ----------------

def arithmetic(base, g, n):
    return [base + k * g for k in range(n)]


def geometric(first, g, n):
    return [first * (1 + g) ** k for k in range(n)]


def worth_today(bills, i):
    return [discount(v, i, y) for y, v in enumerate(bills, 1)]


def a_g(i, n):
    return 1 / i - n / ((1 + i) ** n - 1)


def p_g(i, n):
    return ((1 + i) ** n - 1 - i * n) / (i * i * (1 + i) ** n)


def geometric_worth(first, g, i, n):
    return n * first / (1 + i) if g == i else first * (1 - ((1 + g) / (1 + i)) ** n) / (i - g)


BILLS = arithmetic(50_000, 10_000, 5)
WASTE = arithmetic(90_000, -10_000, 5)


def check_07():
    assert BILLS == [50_000, 60_000, 70_000, 80_000, 90_000] and WASTE == BILLS[::-1] and average(BILLS) == 70_000
    assert (52_000 - 34_000) / 3 == 6_000 and arithmetic(34_000, 6_000, 6) == [34_000, 40_000, 46_000, 52_000, 58_000, 64_000]
    assert round(5 / 0.61051, 4) == 8.1899 and round(a_g(0.10, 5), 4) == 1.8101 and round(p_g(0.10, 5), 4) == 6.8618
    assert close(50_000 + 10_000 * 1.8101, 68_101) and close(90_000 - 10_000 * 1.8101, 71_899)
    assert close(50_000 * 3.7908, 189_540) and close(10_000 * 6.8618, 68_618) and 189_540 + 68_618 == 258_158
    assert round(68_101 * 3.7908) == 258_157 and round(sum(worth_today(BILLS, 0.10))) == 258_157
    assert [round(v) for v in worth_today(BILLS, 0.10)] == [45_455, 49_587, 52_592, 54_641, 55_883]
    assert round(50_000 * factor('P/A', 0.10, 5)) == 189_539 and round(258_158 * 1.61051) == 415_766
    assert [round(v) for v in geometric(100_000, 0.05, 3)] == [100_000, 105_000, 110_250]
    assert round(1.05 / 1.10, 6) == 0.954545 and round((1.05 / 1.10) ** 3, 5) == 0.86974 and close(0.13026 / 0.05, 2.6052)
    fuel = worth_today(geometric(100_000, 0.05, 3), 0.10)
    assert [round(v) for v in fuel] == [90_909, 86_777, 82_832] and 90_909 + 86_777 + 82_832 == 260_518
    assert close(sum(fuel), geometric_worth(100_000, 0.05, 0.10, 3)) and round(sum(fuel)) == 260_518
    assert close(sum(worth_today(geometric(110_000, 0.10, 4), 0.10)), 400_000)
    assert close(geometric_worth(110_000, 0.10, 0.10, 4), 400_000)
    # quiz, on fresh numbers
    assert (46_000 - 28_000) / 3 == 6_000 and [round(v) for v in geometric(20_000, 0.20, 3)] == [20_000, 24_000, 28_800]
    assert round(a_g(0.08, 4), 4) == 1.4040 and abs(20_000 + 5_000 * a_g(0.08, 4) - 27_019.8) < 0.1
    assert round(factor('P/A', 0.09, 4), 4) == 3.2397 and round(p_g(0.09, 4), 4) == 4.5113
    assert abs(sum(worth_today(arithmetic(30_000, 2_000, 4), 0.09)) - 106_214) < 3
    assert round(1.08 / 1.12, 6) == 0.964286 and round((1.08 / 1.12) ** 3, 5) == 0.89664
    assert abs(geometric_worth(60_000, 0.08, 0.12, 3) - 155_040) < 5
    assert close(geometric_worth(56_000, 0.12, 0.12, 5), 250_000)


def columns(name, title, heading, cols, note, line=None):
    """Stacked columns. cols: (year label, [(naira, colour, text inside)], text on top); line: naira, drawn dashed."""
    s = Svg(700, 350, title)
    base, k = 270, 185 / max(sum(p[0] for p in c[1]) for c in cols)
    gap = 600 / len(cols)
    w = min(80, gap - 20)
    s.text(20, 28, heading, size=15, anchor='start', weight='bold')
    for j, (lab, parts, top) in enumerate(cols):
        x, y = 60 + gap * j, base
        for v, col, inside in parts:
            y -= v * k
            s.rect(x, y, w, v * k, col)
            if inside:
                s.text(x + w / 2, y + (v * k / 2 + 5 if line else min(v * k / 2 + 5, 24)), inside, size=13, color='#ffffff', weight='bold')
        s.text(x + w / 2, y - 8, top, size=14, weight='bold')
        s.text(x + w / 2, base + 22, lab, size=14)
    s.line(40, base, 660, base, INK, 1.8)
    if line:
        s.line(40, base - line * k, 660, base - line * k, RED, 2.5, '8 5')
    s.text(20, 330, note, size=14, anchor='start', color=RED if line else GREEN, weight='bold')
    s.save(name, OUT)


def lesson_07():
    def plain(bills, col=BLUE, inside=False):
        return [(f'year {y}', [(v, col, naira(v) if inside else '')], '' if inside else naira(v)) for y, v in enumerate(bills, 1)]

    def today(bills, i):
        return [(f'year {y}', [(p, BLUE, naira(p)), (v - p, PALE, '')], naira(v))
                for y, (v, p) in enumerate(zip(bills, worth_today(bills, i)), 1)]

    columns('ecn451-gradient-parts.svg', 'Generator bills for five years. The blue base is 50,000 naira every year. The orange '
            'gradient part is 0, 10,000, 20,000, 30,000 and 40,000 naira', 'The generator bill each year',
            [(f'year {y}', [(50_000, BLUE, 'base')] + ([(v - 50_000, ORANGE, '')] if y > 1 else []), naira(v))
             for y, v in enumerate(BILLS, 1)], 'Orange is the gradient part. It starts in year 2.')
    columns('ecn451-gradient-find.svg', 'Repair costs of the pump: 34,000, 40,000, 46,000, 52,000, 58,000 and 64,000 naira',
            'The pump: ₦6,000 more every year', plain(arithmetic(34_000, 6_000, 6)),
            'From year 1 to year 4 there are 3 steps, not 4.')
    columns('ecn451-gradient-flat.svg', 'The five generator bills with a dashed line across them at 68,101 naira',
            'The rising bills, and one flat payment', plain(BILLS, inside=True), 'Dashed line: ₦68,101 every year has the same value.',
            line=68_101)
    columns('ecn451-gradient-today.svg', 'The five generator bills. Brought back to today they are worth 45,455, 49,587, '
            '52,592, 54,641 and 55,883 naira', 'On top: the bill. Blue: what it is worth today.', today(BILLS, 0.10),
            'The blue parts add up to about ₦258,157.')
    columns('ecn451-gradient-falling.svg', 'Waste of 90,000, 80,000, 70,000, 60,000 and 50,000 naira, with a dashed line at '
            '71,899 naira', 'The falling waste, and one flat amount', plain(WASTE, GREEN, inside=True),
            'Dashed line: ₦71,899 every year has the same value.', line=71_899)
    columns('ecn451-geometric-today.svg', 'Fuel bills of 100,000, 105,000 and 110,250 naira. Brought back to today they are '
            'worth 90,909, 86,777 and 82,832 naira', 'On top: the fuel bill. Blue: what it is worth today.',
            today(geometric(100_000, 0.05, 3), 0.10), 'The blue parts add up to about ₦260,518.')


# ---------------- lesson 08 ----------------

def effective(r, m=None):
    """The true yearly rate; m=None means continuous compounding."""
    return math.exp(r) - 1 if m is None else (1 + r / m) ** m - 1


def replace_fund(cost, i, n):
    """Money in the bank that buys a replacement every n years, forever."""
    return cost / ((1 + i) ** n - 1)


OFTEN = [('yearly', 1), ('6 months', 2), ('3 months', 4), ('monthly', 12), ('daily', 365), ('non-stop', None)]


def check_08():
    assert round(1.01 ** 12, 5) == 1.12683 and round(effective(0.12, 12) * 100, 2) == 12.68
    assert round(100_000 * (1 + effective(0.12, 12))) == 112_683 and round(100_000_000 * 1.12683 - 112_000_000) == 683_000
    assert close(0.174 / 12, 0.0145) and round(1.0145 ** 12, 4) == 1.1886 and round(effective(0.174, 12) * 100, 2) == 18.86
    assert round(100_000 * (1 + effective(0.174, 12))) == 118_857
    assert [round(effective(0.12, m) * 100, 2) for _, m in OFTEN] == [12.00, 12.36, 12.55, 12.68, 12.75, 12.75]
    assert round(math.exp(0.12), 4) == 1.1275
    assert round(math.exp(0.24), 5) == 1.27125 and round(25_000 * 1.27125) == 31_781
    assert round(1.01 ** 36, 6) == 1.430769 and round(factor('A/P', 0.01, 36), 6) == 0.033214
    assert round(1_200_000 * 0.033214) == round(1_200_000 * factor('A/P', 0.01, 36)) == 39_857
    assert 36 * 39_857 == 1_434_852 and 1_434_852 - 1_200_000 == 234_852
    assert close(5_000_000 * 0.09, 450_000)
    assert close(360_000 / 0.09, 4_000_000) and close(360_000 / 0.045, 8_000_000)
    assert round(replace_fund(100_000, 0.10, 5)) == 163_797 and round(163_797 * 1.61051) == 263_797
    assert 120_000 + 163_797 + 300_000 == 583_797 and close(30_000 / 0.10, 300_000)
    # quiz, on fresh numbers
    assert round(effective(0.08, 4), 7) == 0.0824322 and round(effective(0.18, 12), 6) == 0.195618
    assert round(1.0075 ** 36, 6) == 1.308645 and round(factor('A/P', 0.0075, 36), 4) == 0.0318
    assert abs(900_000 * factor('A/P', 0.0075, 36) - 28_619.76) < 0.01 and close(900_000 * 0.0318, 28_620)
    assert round(10_000 * math.exp(0.4), 2) == 14_918.25 and close(200_000 / 0.08, 2_500_000)
    assert round(1.1 ** 10, 5) == 2.59374 and round(50_000 / 1.59374) == 31_373
    assert abs(50_000 + replace_fund(50_000, 0.10, 10) - 81_372.70) < 0.01


def lesson_08():
    y, mth = 112_000, 100_000 * (1 + effective(0.12, 12))
    two_bars('ecn451-monthly-or-yearly.svg', 'What you owe on 100,000 naira after one year at 12 percent. Compounded once a '
             'year: 112,000. Compounded monthly: 112,683', 'What you owe on ₦100,000 after one year, at 12%',
             [('interest added once a year', [('₦100,000', 100_000, BLUE), ('', 12_000, ORANGE)]),
              ('interest added every month', [('₦100,000', 100_000, BLUE), ('', 12_000, ORANGE), ('', mth - y, RED)])],
             'Red: ₦683 of interest on interest.')
    b = 100_000 * (1 + effective(0.174, 12))
    two_bars('ecn451-two-banks.svg', 'What you owe on 100,000 naira after one year. Bank A, 18 percent compounded yearly: '
             '118,000. Bank B, 17.4 percent compounded monthly: 118,857', 'What you owe on ₦100,000 after one year',
             [('Bank A: 18%, added yearly', [('₦100,000', 100_000, BLUE), ('', 18_000, ORANGE)]),
              ('Bank B: 17.4%, added monthly', [('₦100,000', 100_000, BLUE), ('', b - 100_000, ORANGE)])],
             f'Bank A is cheaper by {naira(b - 118_000)}.')
    columns('ecn451-how-often.svg', 'The extra above 12 percent: 0 for yearly, then 0.36, 0.55, 0.68, 0.75 for daily and 0.75 '
            'for continuous compounding', 'How far the effective rate rises above 12%',
            [(lab, [((effective(0.12, m) - 0.12) * 100, BLUE, '')], f'{effective(0.12, m) * 100:.2f}%') for lab, m in OFTEN],
            'The columns show only the part above 12%. They soon stop rising.')
    two_bars('ecn451-monthly-loan.svg', 'You borrow 1,200,000 naira and pay back 1,434,852 in 36 monthly payments. The extra '
             '234,852 is interest', '36 payments of ₦39,857',
             [('you borrow', [('', 1_200_000, BLUE)]), ('you pay back', [('', 1_200_000, BLUE), ('interest', 234_852, ORANGE)])],
             'Interest: ₦234,852 in 3 years.')
    columns('ecn451-forever-fund.svg', 'A fund of 5,000,000 naira earns 450,000 naira of interest every year. Only the interest '
            'is spent, so the fund stays the same', 'The fund at the end of each year, before you pay the bill',
            [(f'year {n}', [(5_000_000, BLUE, '₦5 million'), (450_000, ORANGE, '')], '+ ₦450,000') for n in (1, 2, 3, 4, 5)],
            'Spend the orange part each year. The blue part never finishes.')
    two_bars('ecn451-borehole.svg', 'The donor gives 7,000,000 naira: 3,000,000 drills the borehole and 4,000,000 stays in the '
             'bank', "The donor's ₦7,000,000",
             [('to drill the borehole', [('', 3_000_000, BLUE)]), ('to keep in the bank at 9%', [('', 4_000_000, GREEN)])],
             'The green part earns ₦360,000 every year, forever.')
    fund = replace_fund(100_000, 0.10, 5)
    columns('ecn451-replace-forever.svg', 'A fund of 163,797 naira grows to 263,797 every 5 years. 100,000 buys a new pump and '
            '163,797 stays, again and again', 'The fund at 10%, just before each new pump',
            [('today', [(fund, BLUE, naira(fund))], '')]
            + [(f'year {n}', [(fund, BLUE, naira(fund)), (100_000, ORANGE, 'pump')], naira(fund + 100_000)) for n in (5, 10, 15)],
            'Each time, orange buys the pump and blue starts again.')
    two_bars('ecn451-pump-forever.svg', 'Three parts of the capitalised cost: 120,000 naira for the first pump, 163,797 for all '
             'the replacements and 300,000 for the running cost', 'What the ₦583,797 is for',
             [('the first pump', [('', 120_000, BLUE)]), ('all the later pumps', [('', fund, ORANGE)]),
              ('running it, forever', [('', 300_000, GREEN)])], 'Only the first part is spent today. The rest stays in the bank.')


# ---------------- lesson 09 ----------------

NEXT_OVEN = [2_500_000 * 1.1 ** y for y in range(6)]


def real_rate(nominal, f):
    return (1 + nominal) / (1 + f) - 1


def nominal_rate(real, f):
    assert close(100 * ((1 + real) * (1 + f) - 1), 100 * (real + f + real * f))
    return (1 + real) * (1 + f) - 1


def check_09():
    # the rice, and 4
    assert 800_000 / 80_000 == 10 and close(800_000 * 1.10, 880_000) and close(80_000 * 1.15, 92_000)
    assert round(880_000 / 92_000, 3) == 9.565 and round(1.10 / 1.15, 4) == 0.9565 and round(real_rate(0.10, 0.15), 4) == -0.0435
    # 1: the index
    assert (132 - 120) / 120 == 0.1 and (199.5 - 210) / 210 == -0.05
    # 2 and 3: the salary and the oven
    assert close(165_000 / 1.2, 137_500) and round(1.1 ** 5, 5) == 1.61051
    assert [round(v) for v in NEXT_OVEN] == [2_500_000, 2_750_000, 3_025_000, 3_327_500, 3_660_250, 4_026_275]
    assert 4_026_275 - 2_500_000 == 1_526_275
    # the quick way
    for n, f, true in ((0.05, 0.02, 2.94), (0.15, 0.10, 4.55), (0.40, 0.30, 7.69)):
        assert round(100 * real_rate(n, f), 2) == true
    # 5: the nominal MARR
    assert round(nominal_rate(0.08, 0.15), 6) == 0.242 and round(100 * 1.08 * 1.15, 2) == 124.20
    # 6: one payment, two ways, and the mistake
    assert round(500_000 / 1.1 ** 3) == 375_657 and round(500_000 * 1.06 ** 3) == 595_508
    assert round(nominal_rate(0.10, 0.06), 6) == 0.166 and round(595_508 / 1.166 ** 3) == 375_657
    assert round(500_000 / 1.166 ** 3) == 315_409 and 375_657 - 315_409 == 60_248
    # the quiz, and mock exam 3's nominal 600,000
    assert (275 - 250) / 250 == 0.1 and 100_000 / 1.25 == 80_000 and round(M * 1.2 ** 3) == 1_728_000
    assert round(real_rate(0.15, 0.09), 7) == 0.0550459 and round(nominal_rate(0.08, 0.05), 6) == 0.134
    assert round(1.155 ** 2, 6) == 1.334025 and round(750_000 / 1.155 ** 2) == 562_208 and real_rate(0.12, 0.18) < 0
    assert round(600_000 / (1 + nominal_rate(0.08, 0.06)) ** 3) == 399_910


def steps(name, title, heading, rows, note):
    """Rows of boxes joined by arrows. rows: (label, [(text in box, text under it)], [text over each arrow])"""
    s = Svg(700, 60 + 130 * len(rows) + 30, title)
    s.text(20, 28, heading, size=15, anchor='start', weight='bold')
    for r, (lab, boxes, ops) in enumerate(rows):
        y, w, gap = 72 + 130 * r, 130, (660 - 130 * len(boxes)) / (len(boxes) - 1)
        s.text(20, y - 12, lab, size=14, anchor='start')
        for j, (txt, sub) in enumerate(boxes):
            x = 20 + j * (w + gap)
            s.rect(x, y, w, 50, '#dbeafe', stroke=BLUE, width=1.5)
            s.text(x + w / 2, y + 32, txt, size=18, weight='bold')
            s.text(x + w / 2, y + 72, sub, size=14)
            if j < len(ops):
                arrow(s, x + w + 6, y + 25, x + w + gap - 6, y + 25, RED, 3)
                s.text(x + w + gap / 2, y + 12, ops[j], size=14, color=RED, weight='bold')
    s.text(20, 72 + 130 * len(rows), note, size=14, anchor='start', color=GREEN, weight='bold')
    s.save(name, OUT)


def rice_bags():
    s = Svg(700, 270, 'Bags of rice: 10 bags before saving, and about 9.57 bags after one year in the bank')
    s.text(20, 28, 'How much rice can your money buy?', size=15, anchor='start', weight='bold')
    for y, lab, bags in ((74, 'before: ₦800,000 at ₦80,000 a bag', 10), (164, 'after: ₦880,000 at ₦92,000 a bag', 880 / 92)):
        s.text(20, y - 12, lab, size=14, anchor='start')
        for j in range(10):
            s.rect(20 + 54 * j, y, 46, 44, PALE)
            part = min(1, bags - j)
            s.rect(20 + 54 * j, y, 46 * part, 44, BLUE)
        s.text(570, y + 28, f'{bags:.3g} bags', size=16, anchor='start', weight='bold')
    s.text(20, 250, 'More naira, but less rice. The grey part is what you lost.', size=14, anchor='start', color=GREEN, weight='bold')
    s.save('ecn451-rice-bags.svg', OUT)


def lesson_09():
    columns('ecn451-price-index.svg', 'The price index rises from 120 to 132. The extra 12 is 10 percent of 120',
            'The consumer price index', [('last year', [(120, BLUE, '')], '120'), ('this year', [(120, BLUE, ''), (12, ORANGE, '')], '132')],
            'The orange part is 12. Out of 120, that is 10%.')
    columns('ecn451-pay-rise.svg', 'The old salary is 150,000 naira. The new one is 165,000, but it buys only what 137,500 '
            'bought before', 'Your salary, before and after',
            [('old salary', [(150_000, BLUE, '')], '₦150,000'), ('new salary', [(165_000, ORANGE, '')], '₦165,000'),
             ('what the new one buys', [(137_500, GREEN, '')], '₦137,500')], 'The number went up. What it buys went down.')
    columns('ecn451-next-oven.svg', 'The price of the same oven: 2,500,000 naira today, then 2,750,000, 3,025,000, 3,327,500, '
            '3,660,250 and 4,026,275 in year 5', 'The price of the same oven',
            [('today' if y == 0 else f'year {y}', [(2_500_000, BLUE, '')] + ([(v - 2_500_000, ORANGE, '')] if y else []), naira(v))
             for y, v in enumerate(NEXT_OVEN)], 'Blue is the price today. Orange is inflation.')
    rice_bags()
    steps('ecn451-real-then-inflation.svg', '100 naira grows by the real rate to 108, then by inflation to 124.20. Together '
          'that is 24.2 percent', 'What ₦100 must become in one year',
          [('first the real gain, then the rising prices', [('₦100', 'today'), ('₦108', 'you are 8% richer'),
                                                            ('₦124.20', 'prices are covered too')], ['× 1.08', '× 1.15'])],
          '1.08 × 1.15 = 1.242, so the nominal rate is 24.2%.')
    steps('ecn451-two-roads-home.svg', 'Two roads to the same present worth of 375,657 naira: 500,000 real naira divided by '
          '1.10 three times, or 595,508 nominal naira divided by 1.166 three times', 'Two roads to the same present worth',
          [('real money with the real rate', [('₦500,000', 'real, year 3'), ('₦375,657', 'today')], ['÷ 1.10³']),
           ('nominal money with the nominal rate', [('₦595,508', 'nominal, year 3'), ('₦375,657', 'today')], ['÷ 1.166³'])],
          'Match the money and the rate, and both roads agree.')


# ---------------- lesson 11 ----------------

def present_worth(flows, i):
    """flows[0] is today, flows[1] is the end of year 1, and so on."""
    return sum(v / (1 + i) ** y for y, v in enumerate(flows))


SHOP2 = [-1_500_000, 400_000, 600_000, 900_000, 300_000]


def check_11():
    def f(*a):
        return round(factor(*a), 4)

    # MARR and the pass mark
    assert close(100_000 * 1.12, 112_000)
    assert [round(present_worth([-100_000, v], 0.12)) for v in (106_000, 112_000, 118_000)] == [-5_357, 0, 5_357]
    assert [round(v / 1.12) for v in (106_000, 112_000, 118_000)] == [94_643, 100_000, 105_357]
    # 1: the oven
    assert f('P/A', 0.12, 5) == 3.6048 and f('P/F', 0.12, 5) == 0.5674
    assert close(700_000 * 3.6048, 2_523_360) and close(300_000 * 0.5674, 170_220)
    assert 2_523_360 + 170_220 == 2_693_580 and 2_693_580 - 2_500_000 == 193_580
    assert round(present_worth([-2_500_000] + [700_000] * 4 + [1_000_000], 0.12)) == 193_571
    # 2: the second shop
    assert [round(1.1 ** y, 4) for y in (1, 2, 3, 4)] == [1.1, 1.21, 1.331, 1.4641]
    assert [round(v) for v in worth_today(SHOP2[1:], 0.10)] == [363_636, 495_868, 676_183, 204_904]
    assert 363_636 + 495_868 + 676_183 + 204_904 == 1_740_591 and round(present_worth(SHOP2, 0.10)) == 240_591
    assert sum(SHOP2) == 700_000 and round(present_worth(SHOP2, 0.20)) == -84_491
    # 3: machine A or machine B
    assert f('P/A', 0.10, 4) == 3.1699 and close(1_200_000 * 3.1699, 3_803_880) and close(1_700_000 * 3.1699, 5_388_830)
    assert 3_803_880 - 3_000_000 == 803_880 and 5_388_830 - 4_200_000 == 1_188_830
    # 4: two pumps, 3 years and 6 years
    assert f('P/A', 0.10, 6) == 4.3553 and f('P/F', 0.10, 3) == 0.7513 and f('P/A', 0.10, 3) == 2.4869
    assert close(100_000 * 0.7513, 75_130) and close(20_000 * 4.3553, 87_106) and close(15_000 * 4.3553, 65_329.5)
    assert 100_000 + 75_130 + 87_106 == 262_236 and 160_000 + 65_330 == 225_330 and 262_236 - 225_330 == 36_906
    assert close(100_000 + 20_000 * 2.4869, 149_738)
    # 5: the dump truck
    assert f('P/A', 0.09, 10) == 6.4177 and f('P/F', 0.09, 10) == 0.4224
    assert close(9_000_000 * 6.4177, 57_759_300) and close(2_000_000 * 6.4177, 12_835_400)
    assert close(10_000_000 * 0.4224, 4_224_000) and 50_000_000 + 12_835_400 == 62_835_400
    assert 62_835_400 - 4_224_000 == 58_611_400 and 57_759_300 - 58_611_400 == -852_100
    assert round(58_611_400 / 6.4177) == 9_132_773
    # quiz, on fresh numbers
    assert close(600_000 * 3.6048, 2_162_880) and close(200_000 * 0.5674, 113_480)
    assert 2_162_880 + 113_480 - 2_000_000 == 276_360
    assert abs(present_worth([-2_000_000] + [600_000] * 4 + [800_000], 0.12) - 276_351.09) < 0.01
    assert close(300_000 * 3.1699, 950_970) and abs(present_worth([-900_000] + [300_000] * 4, 0.10) - 50_970) < 20
    assert [round(v) for v in worth_today([330_000, 363_000, 399_300], 0.10)] == [300_000] * 3
    assert close(present_worth([-800_000, 330_000, 363_000, 399_300], 0.10), 100_000)
    assert f('P/A', 0.10, 5) == 3.7908 and round(650_000 / 3.7908) == 171_468
    assert round(50_000 / 1.21) == 41_322 and abs(50_000 + 50_000 / 1.21 - 91_322.31) < 0.01


def alternative_types():
    s = Svg(700, 330, 'Three types of alternatives. Independent: a car and a house, you can have both. Mutually exclusive: '
                      'solar panels or a generator, only one. Contingent: the battery needs the solar panels first')
    for y, name, a, mid, b, note in ((20, 'Independent', 'a car', 'and', 'a house', 'you can take both, one or none'),
                                     (125, 'Mutually exclusive', 'solar panels', 'or', 'a generator', 'you can take only one'),
                                     (230, 'Contingent', 'solar panels', '', 'a battery', 'the battery needs the panels first')):
        s.text(20, y + 40, name, size=15, anchor='start', weight='bold')
        s.text(20, y + 62, note, size=13, anchor='start')
        for x, lab in ((290, a), (540, b)):
            s.rect(x, y + 18, 140, 54, '#dbeafe', stroke=BLUE, width=1.5)
            s.text(x + 70, y + 50, lab, size=15, weight='bold')
        if mid:
            s.text(485, y + 51, mid, size=18, color=GREEN if mid == 'and' else RED, weight='bold')
        else:
            arrow(s, 436, y + 45, 534, y + 45, ORANGE, 3)
    s.save('ecn451-alternative-types.svg', OUT)


def same_end():
    s = Svg(700, 250, 'Pump X lasts 3 years, so it is bought twice to cover 6 years. Pump Y lasts 6 years and is bought once. '
                      'Both now end at year 6')
    x0, step = 110, 92
    for y, lab, col, spans in ((40, 'pump X', ORANGE, ((0, 3, 'first pump X'), (3, 6, 'second pump X'))),
                               (115, 'pump Y', BLUE, ((0, 6, 'one pump Y'),))):
        s.text(20, y + 32, lab, size=15, anchor='start', weight='bold')
        for a, b, inside in spans:
            s.rect(x0 + a * step + 2, y, (b - a) * step - 4, 50, col)
            s.text(x0 + (a + b) / 2 * step, y + 31, inside, size=15, color='#ffffff', weight='bold')
    s.line(x0, 190, x0 + 6 * step, 190, INK, 2)
    for n in range(7):
        s.line(x0 + n * step, 184, x0 + n * step, 196, INK, 2)
        s.text(x0 + n * step, 214, n, size=14, weight='bold')
    s.text(350, 240, 'Now both cover the same 6 years.', size=14, color=GREEN, weight='bold')
    s.save('ecn451-same-end.svg', OUT)


def lesson_11():
    alternative_types()
    columns('ecn451-marr-hurdle.svg', 'Three projects against a MARR of 12 percent. The solar panels earn 18 percent and the '
            'delivery van earns 14 percent, so they pass. The cold room earns 9 percent, so it fails',
            'What each project earns in a year',
            [(lab, [(v, col, '')], f'{v}%') for lab, v, col in (('solar panels', 18, GREEN), ('delivery van', 14, GREEN),
                                                                ('cold room', 9, PALE))],
            'Dashed line: the MARR, 12%. The cold room does not reach it.', line=12)
    cash_flow('ecn451-oven-flow.svg', 'The oven: 2,500,000 naira down at 0, 700,000 up at the end of each of years 1 to 5, and '
              '300,000 up at the end of year 5 when it is sold',
              [(0, -2_500_000, 'buy the oven')] + [(y, 700_000, 'earned') for y in range(1, 6)] + [(5, 300_000, 'sell it')],
              "The baker's side", 150)
    two_bars('ecn451-oven-worth.svg', 'The oven costs 2,500,000 naira. What it brings is worth 2,693,580 today: 2,523,360 from '
             'the yearly money and 170,220 from selling it', "The oven, in today's money at 12%",
             [('what it costs', [('', 2_500_000, RED)]),
              ('what it brings', [('yearly money ₦2,523,360', 2_523_360, BLUE), ('', 170_220, ORANGE)])],
             'It brings ₦193,580 more than it costs. The orange part is from selling it.')
    columns('ecn451-shop-today.svg', 'The second shop earns 400,000, 600,000, 900,000 and 300,000 naira. Brought back to today '
            'they are worth 363,636, 495,868, 676,183 and 204,904 naira', 'On top: the money that comes in. Blue: what it is '
            'worth today.', [(f'year {y}', [(p, BLUE, naira(p)), (v - p, PALE, '')], naira(v))
                             for y, (v, p) in enumerate(zip(SHOP2[1:], worth_today(SHOP2[1:], 0.10)), 1)],
            'The blue parts add up to ₦1,740,591. The shop costs ₦1,500,000.')
    two_bars('ecn451-machines-worth.svg', 'What each machine brings, in today\'s money. Machine A brings 3,803,880, which is its '
             'cost of 3,000,000 and 803,880 more. Machine B brings 5,388,830, which is its cost of 4,200,000 and 1,188,830 more',
             "What each machine brings, in today's money",
             [('machine A', [('its cost ₦3,000,000', 3_000_000, BLUE), ('', 803_880, GREEN)]),
              ('machine B', [('its cost ₦4,200,000', 4_200_000, BLUE), ('', 1_188_830, GREEN)])],
             'Green is the present worth: ₦803,880 for A and ₦1,188,830 for B.')
    same_end()
    two_bars('ecn451-pumps-six-years.svg', 'The cost of six years of pumping in today\'s money. Pump X: 100,000 for the first, '
             '75,130 for the second and 87,106 to run, 262,236 in all. Pump Y: 160,000 and 65,330 to run, 225,330 in all',
             "The cost of 6 years of water, in today's money",
             [('pump X, bought twice', [('first', 100_000, BLUE), ('second', 75_130, LIGHT), ('running', 87_106, ORANGE)]),
              ('pump Y, bought once', [('pump', 160_000, BLUE), ('running', 65_330, ORANGE)])],
             'Pump Y is cheaper by ₦36,906.')
    two_bars('ecn451-truck.svg', 'The dump truck at 9 percent. Its income is worth 57,759,300 naira today and its costs are worth '
             '58,611,400', "The truck, in today's money at 9%",
             [('what it brings', [('', 57_759_300, GREEN)]), ('what it costs', [('', 58_611_400, RED)])],
             'It is short by ₦852,100, so do not buy it.')


# ---------------- lesson 12 ----------------

LEASE, DRIVE, OWN = 150, 40, 2_147_980      # naira per km leased, per km driven, and a year to own


def check_12():
    def f(*a):
        return round(factor(*a), 4)

    # 1: the oven of lesson 11
    assert f('A/P', 0.12, 5) == 0.2774 and f('A/F', 0.12, 5) == 0.1574
    assert close(2_500_000 * 0.2774, 693_500) and close(300_000 * 0.1574, 47_220)
    assert 700_000 + 47_220 == 747_220 and 747_220 - 693_500 == 53_720 and 693_500 - 47_220 == 646_280
    exact = present_worth([-2_500_000] + [700_000] * 4 + [1_000_000], 0.12) * factor('A/P', 0.12, 5)
    assert abs(exact - 53_720) < 30
    # 2: machines A and B of lesson 11
    assert f('A/P', 0.10, 4) == 0.3155 and round(803_880 * 0.3155) == 253_624 and round(1_188_830 * 0.3155) == 375_076
    # 3: pumps X and Y of lesson 11
    assert f('A/P', 0.10, 3) == 0.4021 and f('A/P', 0.10, 6) == 0.2296
    assert close(100_000 * 0.4021 + 20_000, 60_210) and close(160_000 * 0.2296 + 15_000, 51_736) and 60_210 - 51_736 == 8_474
    six = (100_000 + 100_000 * factor('P/F', 0.10, 3)) * factor('A/P', 0.10, 6) + 20_000
    assert close(six, 100_000 * factor('A/P', 0.10, 3) + 20_000)              # one life or two, the same yearly cost
    # 4: lease or buy
    assert f('A/F', 0.10, 3) == 0.3021 and close(5_000_000 * 0.4021, 2_010_500) and close(1_200_000 * 0.3021, 362_520)
    assert 2_010_500 - 362_520 == 1_647_980 and 1_647_980 + 500_000 == OWN and round(OWN / (LEASE - DRIVE)) == 19_527
    assert LEASE * 30_000 == 4_500_000 and DRIVE * 30_000 + OWN == 3_347_980
    # 5: future worth
    assert f('F/P', 0.10, 4) == 1.4641 and round(1_188_830 * 1.4641) == 1_740_566 and round(803_880 * 1.4641) == 1_176_961
    # quiz, on fresh numbers
    assert close(2_000_000 * 0.2774, 554_800) and close(200_000 * 0.1574, 31_480) and 600_000 + 31_480 - 554_800 == 76_680
    assert abs(-2_000_000 * factor('A/P', 0.12, 5) + 600_000 + 200_000 * factor('A/F', 0.12, 5) - 76_662.48) < 0.01
    assert close(36_000 * 0.2296, 8_265.6) and close(250_000 * 1.4641, 366_025) and 3_400_000 / (250 - 80) == 20_000
    assert f('A/P', 0.10, 8) == 0.1874 and close(30_000 * 0.1874 + 2_400, 8_022) and close(24_000 * 0.3155 + 3_000, 10_572)
    assert f('A/F', 0.10, 4) == 0.2155 and close(1_000_000 * 0.3155, 315_500) and close(200_000 * 0.2155, 43_100)
    assert abs(1_000_000 * factor('A/P', 0.10, 4) - 200_000 * factor('A/F', 0.10, 4) - 272_376.64) < 0.01


def lease_or_buy():
    s = Svg(700, 380, 'Yearly cost against kilometres driven in a year. Leasing starts at 0 and rises fast. Buying starts at '
                      '2,147,980 naira and rises slowly. The lines cross at 19,527 kilometres')
    p = Plot(s, 100, 310, 540, 250, (0, 40), (0, 6))
    p.axes(xt=(10, 20, 30, 40), yt=(1, 2, 3, 4, 5, 6))
    p.curve(lambda x: LEASE * x / 1000, ORANGE, 0, 40)
    p.curve(lambda x: (DRIVE * x * 1000 + OWN) / M, BLUE, 0, 40)
    x0 = OWN / (LEASE - DRIVE) / 1000
    s.circle(p.X(x0), p.Y(LEASE * x0 / 1000), 7, GREEN)
    s.text(p.X(x0) - 14, p.Y(LEASE * x0 / 1000) - 12, 'equal at 19,527 km', size=14, color=GREEN, anchor='end', weight='bold')
    s.text(p.X(32), p.Y(5.4), 'lease', size=15, color='#b45309', anchor='end', weight='bold')
    s.text(p.X(36), p.Y(3.0), 'buy', size=15, color=BLUE, weight='bold')
    s.text(370, 360, 'thousands of km driven in a year', size=13)
    s.text(100, 30, 'cost for one year (millions of naira)', size=13, anchor='start')
    s.save('ecn451-lease-or-buy.svg', OUT)


def lesson_12():
    columns('ecn451-spread-price.svg', 'A price of 2,500,000 naira today has the same value as 693,500 naira at the end of each '
            'of 5 years', 'One big price, or five equal bills (at 12%)',
            [('today', [(2_500_000, RED, '')], '₦2,500,000')]
            + [(f'year {y}', [(693_500, BLUE, '')], '₦693,500') for y in range(1, 6)],
            'The red price and the five blue bills have the same value.')
    two_bars('ecn451-oven-yearly.svg', 'Each year the oven brings 747,220 naira: 700,000 earned and 47,220 from selling it. '
             'Each year it costs 693,500', 'One year of the oven',
             [('what it brings', [('earned ₦700,000', 700_000, BLUE), ('', 47_220, ORANGE)]),
              ('its price, spread over 5 years', [('', 693_500, RED)])],
             '₦53,720 is left every year. Orange is the salvage value, spread out.')
    two_bars('ecn451-capital-recovery.svg', 'The price of the oven is 693,500 naira a year. Selling it gives back 47,220 a year, '
             'so owning it costs 646,280 a year', 'What it costs to own the oven for a year',
             [('its price, spread', [('', 693_500, RED)]), ('after the salvage value comes off', [('', 646_280, BLUE)])],
             'Selling the oven at the end saves ₦47,220 a year.')
    two_bars('ecn451-machines-yearly.svg', 'Annual worth: machine A 253,624 naira a year, machine B 375,076 naira a year',
             'What each machine is worth in a year',
             [('machine A', [('', 253_624, BLUE)]), ('machine B', [('', 375_076, GREEN)])], 'Machine B is better, as before.')
    two_bars('ecn451-pumps-yearly.svg', 'The cost of one year. Pump X: 40,210 for the pump and 20,000 to run, 60,210. Pump Y: '
             '36,736 for the pump and 15,000 to run, 51,736', 'The cost of one year of water',
             [('pump X, lasts 3 years', [('pump', 40_210, BLUE), ('running', 20_000, ORANGE)]),
              ('pump Y, lasts 6 years', [('pump', 36_736, BLUE), ('running', 15_000, ORANGE)])],
             'Pump Y is cheaper by ₦8,474 every year.')
    columns('ecn451-same-every-year.svg', 'Pump X costs 60,210 naira in each of 6 years. The first pump covers years 1 to 3 and '
            'the second covers years 4 to 6', 'Pump X, bought twice: the cost of each year',
            [(f'year {y}', [(60_210, BLUE if y < 4 else LIGHT, 'first' if y < 4 else 'second')], '₦60,210') for y in range(1, 7)],
            'A new pump changes nothing. Every year still costs ₦60,210.')
    lease_or_buy()
    columns('ecn451-future-worth.svg', 'The 1,188,830 naira of machine B grows at 10 percent to 1,740,566 naira at the end of '
            'year 4', 'Machine B: its present worth, carried to the end at 10%',
            [('today' if y == 0 else f'year {y}', [(1_188_830, BLUE, '')] + ([(compound(1_188_830, 0.10, y) - 1_188_830, ORANGE,
              '')] if y else []), naira(compound(1_188_830, 0.10, y))) for y in range(5)],
            'Orange is the interest. The last column is the future worth.')


# ---------------- lesson 13 ----------------

OVEN = [-2_500_000] + [700_000] * 4 + [1_000_000]
QUARRY = [-10_000_000, 23_000_000, -13_200_000]


def rate_between(i1, pw1, i2, pw2):
    """Where the straight line between two trials crosses 0."""
    return i1 + (i2 - i1) * pw1 / (pw1 - pw2)


def true_irr(flows, lo=0.0, hi=1.0):
    """The IRR of flows that change sign once, by halving."""
    for _ in range(100):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if present_worth(flows, mid) > 0 else (lo, mid)
    return lo


def err(flows, outside):
    """Costs back to today and receipts on to the end, both at the outside rate."""
    n = len(flows) - 1
    cost = sum(-v / (1 + outside) ** y for y, v in enumerate(flows) if v < 0)
    end = sum(v * (1 + outside) ** (n - y) for y, v in enumerate(flows) if v > 0)
    return (end / cost) ** (1 / n) - 1


def check_13():
    def f(*a):
        return round(factor(*a), 4)

    # the curve, the palm oil and the grinder
    assert sum(OVEN) == 1_300_000 and round(present_worth(OVEN, 0.12)) == 193_571 and present_worth(OVEN, 0.20) < 0
    assert close(250_000 / 200_000 - 1, 0.25)
    assert close(220_000 * 1.2, 264_000) and 264_000 - 144_000 == 120_000 and close(120_000 * 1.2, 144_000)
    assert close(present_worth([-220_000, 144_000, 144_000], 0.20), 0)
    # 2: the oven
    assert (f('P/A', 0.14, 5), f('P/F', 0.14, 5), f('P/A', 0.15, 5), f('P/F', 0.15, 5)) == (3.4331, 0.5194, 3.3522, 0.4972)
    assert close(700_000 * 3.4331, 2_403_170) and close(300_000 * 0.5194, 155_820)
    assert close(700_000 * 3.3522, 2_346_540) and close(300_000 * 0.4972, 149_160)
    assert 2_403_170 + 155_820 - 2_500_000 == 58_990 and 2_346_540 + 149_160 - 2_500_000 == -4_300
    assert round(rate_between(14, 58_990, 15, -4_300), 2) == 14.93 == round(100 * true_irr(OVEN), 2)
    # 3: the second shop
    at17, at18 = ([round(v) for v in worth_today(SHOP2[1:], i)] for i in (0.17, 0.18))
    assert at17 == [341_880, 438_308, 561_934, 160_095] and at18 == [338_983, 430_911, 547_768, 154_737]
    assert sum(at17) == 1_502_217 and sum(at18) == 1_472_399
    assert round(rate_between(17, 2_217, 18, -27_601), 2) == 17.07 == round(100 * true_irr(SHOP2), 2)
    assert round(rate_between(10, present_worth(SHOP2, 0.10), 20, present_worth(SHOP2, 0.20)), 2) == 17.40
    # 4: two stalls, and the extra money
    assert close(130 / 100, 1.30) and close(250 / 200, 1.25) and close((250 - 130) / (200 - 100), 1.20)
    assert round(130_000 / 1.1 - 100_000) == 18_182 and round(250_000 / 1.1 - 200_000) == 27_273
    # the quarry has two IRRs, and one ERR
    assert all(abs(present_worth(QUARRY, i)) < 1e-3 for i in (0.10, 0.20)) and present_worth(QUARRY, 0.15) > 0
    assert present_worth(QUARRY, 0.05) < 0 and present_worth(QUARRY, 0.25) < 0
    # 5: the oven's ERR
    assert 2 ** 5 == 32 and f('F/A', 0.12, 5) == 6.3528 and close(700_000 * 6.3528, 4_446_960)
    assert close(4_746_960 / 2_500_000, 1.898784) and round(1.898784 ** 0.2, 4) == 1.1368
    assert round(100 * err(OVEN, 0.12), 2) == 13.68 and round(compound(700_000, 0.12, 4)) == 1_101_464
    # quiz
    assert close(1_080 / 900, 1.2) and close(1_950 / 1_500, 1.3) and rate_between(8, 60, 10, -20) == 9.5
    assert round(rate_between(12, 28.06, 14, -24.01), 2) == 13.08
    assert round(400 * factor('P/A', 0.20, 3)) == 843 and round(400 * factor('P/A', 0.25, 3)) == 781
    assert all(abs(present_worth([-5_000_000, 12_000_000, -7_150_000], i)) < 1e-3 for i in (0.10, 0.30))
    assert f('P/A', 0.09, 3) == 2.5313 and close(400_000 * 2.5313, 1_012_520) and close(400_000 * 2.4869, 994_760)
    assert round(rate_between(9, 12_520, 10, -5_240), 2) == 9.70 == round(100 * true_irr([-1_000_000] + [400_000] * 3), 2)
    assert close(300_000 * 1.1 + 300_000, 630_000) and round(100 * err([-500_000, 300_000, 300_000], 0.10), 2) == 12.25


def rate_plot(title, heading, flows, xr, yr, xt, yt, unit=1_000):
    """Present worth against the rate in percent, with a line at 0. Returns the picture and its axes, not yet saved."""
    s = Svg(700, 380, title)
    p = Plot(s, 100, 310, 540, 250, xr, yr)
    p.axes(xt=xt, yt=yt)
    s.line(p.X(xr[0]), p.Y(0), p.X(xr[1]), p.Y(0), INK, 1.5)
    p.curve(lambda r: present_worth(flows, r / 100) / unit, BLUE, *xr)
    s.text(370, 360, 'interest rate (%)', size=13)
    s.text(100, 30, heading, size=13, anchor='start')
    return s, p


def oven_rate_curve():
    s, p = rate_plot('Present worth of the oven against the interest rate. It is 1,300,000 naira at 0 percent, 193,571 at '
                     '12 percent, 0 at about 14.9 percent, and below 0 after that',
                     'present worth of the oven (thousands of naira)', OVEN, (0, 30), (-800, 1400), (5, 10, 15, 20, 25, 30),
                     (-800, -400, 0, 400, 800, 1200))
    r = 100 * true_irr(OVEN)
    s.circle(p.X(12), p.Y(193.571), 6, BLUE)
    s.text(p.X(12) + 10, p.Y(193.571) - 12, 'at 12%: ₦193,571', size=14, color=BLUE, anchor='start', weight='bold')
    s.circle(p.X(r), p.Y(0), 7, GREEN)
    s.text(p.X(r) - 8, p.Y(0) + 28, 'PW = 0: the IRR', size=14, color=GREEN, anchor='end', weight='bold')
    s.text(p.X(6), p.Y(1100), 'above 0: earns more than this rate', size=13, color=GREEN, anchor='start')
    s.text(p.X(29.5), p.Y(-180), 'below 0: earns less', size=13, color=RED, anchor='end')
    s.save('ecn451-oven-rate-curve.svg', OUT)


def oven_line():
    s = Svg(700, 350, 'A straight line joins plus 58,990 naira at 14 percent and minus 4,300 naira at 15 percent. It crosses 0 '
                      'at 14.93 percent')
    p = Plot(s, 100, 280, 500, 220, (13.8, 15.2), (-30, 70))
    p.axes(xt=(14, 14.5, 15), yt=(0, 20, 40, 60))
    s.line(p.X(13.8), p.Y(0), p.X(15.2), p.Y(0), INK, 1.5)
    s.line(p.X(14), p.Y(58.99), p.X(15), p.Y(-4.3), ORANGE, 3)
    s.line(p.X(14), p.Y(58.99), p.X(14), p.Y(0), GREY, 1.5, '5 4')
    r = rate_between(14, 58.99, 15, -4.3)
    s.circle(p.X(14), p.Y(58.99), 6, BLUE)
    s.text(p.X(14) + 14, p.Y(58.99) + 2, '14%: +₦58,990', size=14, color=BLUE, anchor='start', weight='bold')
    s.circle(p.X(15), p.Y(-4.3), 6, RED)
    s.text(p.X(15) + 6, p.Y(-4.3) + 24, '15%: −₦4,300', size=14, color=RED, weight='bold')
    s.circle(p.X(r), p.Y(0), 6, GREEN)
    s.text(p.X(r) + 4, p.Y(0) - 16, 'IRR about 14.93%', size=14, color=GREEN, anchor='start', weight='bold')
    s.text(350, 330, 'interest rate (%)', size=13)
    s.text(100, 30, 'present worth (thousands of naira)', size=13, anchor='start')
    s.save('ecn451-oven-line.svg', OUT)


def shop_line():
    s, p = rate_plot('Present worth of the second shop from 10 to 20 percent. The curve crosses 0 at 17.07 percent. The '
                     'straight line from 10 to 20 percent crosses at 17.40 percent',
                     'present worth of the second shop (thousands of naira)', SHOP2, (10, 20), (-100, 250),
                     (10, 12, 14, 16, 18, 20), (-100, 0, 100, 200))
    a, b = (present_worth(SHOP2, i) / 1_000 for i in (0.10, 0.20))
    s.line(p.X(10), p.Y(a), p.X(20), p.Y(b), ORANGE, 2.5)
    wide = rate_between(10, a, 20, b)
    s.circle(p.X(100 * true_irr(SHOP2)), p.Y(0), 5, GREEN)
    s.circle(p.X(wide), p.Y(0), 5, ORANGE)
    s.text(p.X(17) - 8, p.Y(0) + 26, 'curve: 17.07%', size=14, color=GREEN, anchor='end', weight='bold')
    s.text(p.X(wide) + 6, p.Y(0) - 16, 'long straight line: 17.40%', size=14, color='#b45309', weight='bold', anchor='start')
    s.save('ecn451-shop-line.svg', OUT)


def quarry():
    s, p = rate_plot('Present worth of the quarry against the interest rate. It is 0 at 10 percent, just above 0 between '
                     'them, and 0 again at 20 percent', 'present worth of the quarry (thousands of naira)', QUARRY, (5, 25),
                     (-80, 40), (5, 10, 15, 20, 25), (-80, -40, 0, 40))
    for r, dx, side in ((10, -8, 'end'), (20, 8, 'start')):
        s.circle(p.X(r), p.Y(0), 7, RED)
        s.text(p.X(r) + dx, p.Y(0) - 16, f'0 at {r}%', size=15, color=RED, anchor=side, weight='bold')
    s.save('ecn451-quarry.svg', OUT)


def three_rates():
    s = Svg(700, 170, 'A line of rates: the MARR and outside rate at 12 percent, the ERR at 13.68 percent and the IRR at 14.93 '
                      'percent')

    def X(r):
        return 60 + (r - 11) * 116

    s.line(X(11), 95, X(16), 95, INK, 2)
    for r in range(11, 17):
        s.line(X(r), 89, X(r), 101, INK, 1.5)
        s.text(X(r), 122, f'{r}%', size=13, color=GREY)
    for r, lab, col in ((12, 'MARR', ORANGE), (100 * err(OVEN, 0.12), 'ERR', GREEN), (100 * true_irr(OVEN), 'IRR', BLUE)):
        s.circle(X(r), 95, 8, col)
        s.text(X(r), 52, lab, size=15, color='#b45309' if col == ORANGE else col, weight='bold')
        s.text(X(r), 74, f'{r:.4g}%', size=14)
    s.text(20, 152, 'The oven passes both ways: 13.68% and 14.93% are more than 12%.', size=14, anchor='start', color=GREEN,
           weight='bold')
    s.save('ecn451-three-rates.svg', OUT)


def lesson_13():
    oven_rate_curve()
    two_bars('ecn451-palm-oil.svg', 'The trader paid 200,000 naira and got back 250,000: the 200,000 and another 50,000, which '
             'is 25 percent of what was paid', 'One year of palm oil',
             [('paid', [('', 200_000, RED)]), ('got back a year later', [('the ₦200,000', 200_000, BLUE), ('+25%', 50_000, GREEN)])],
             'The extra ₦50,000 is 25% of ₦200,000.')
    columns('ecn451-grinder.svg', 'Money still inside the grinder: 220,000 naira at the start, 264,000 after a year of 20 '
            'percent, 120,000 after the first 144,000 is paid out, 144,000 after another year, and 0 after the second 144,000',
            'The money still inside the grinder, earning 20% a year',
            [('start', [(220_000, BLUE, '')], '₦220,000'), ('end of year 1', [(220_000, BLUE, ''), (44_000, ORANGE, '')], '₦264,000'),
             ('take ₦144,000', [(120_000, BLUE, '')], '₦120,000'),
             ('end of year 2', [(120_000, BLUE, ''), (24_000, ORANGE, '')], '₦144,000'), ('take ₦144,000', [(0, BLUE, '')], '₦0')],
            'Orange is the 20% earned that year.')
    oven_line()
    shop_line()
    two_bars('ecn451-stalls.svg', 'Present worth at 10 percent: the small stall with an IRR of 30 percent is worth 18,182 naira, '
             'and the big stall with an IRR of 25 percent is worth 27,273 naira', 'Present worth of each stall at 10%',
             [('small stall, IRR 30%', [('', 18_182, BLUE)]), ('big stall, IRR 25%', [('', 27_273, GREEN)])],
             'The lower percentage brings more money.')
    quarry()
    columns('ecn451-oven-reinvested.svg', "The oven's money at the end of year 5. Each 700,000 naira has grown at 12 percent, the "
            'earliest one the most, to 1,101,464. Selling the oven adds 300,000',
            'What each amount has become at the end of year 5',
            [(f'from year {y}', [(700_000, BLUE, '')] + ([(compound(700_000, 0.12, 5 - y) - 700_000, ORANGE, '')] if y < 5 else []),
              naira(compound(700_000, 0.12, 5 - y))) for y in range(1, 6)] + [('oven sold', [(300_000, GREEN, '')], '₦300,000')],
            'Orange is what the money earned outside the oven, at 12%.')
    three_rates()


# ---------------- lesson 14 ----------------

PRINTER = [-480_000, 150_000, 180_000, 200_000, 220_000]


def payback(flows, i=0.0):
    """Years until the money in equals flows[0], taking it to come evenly inside a year."""
    left = -flows[0]
    for y, v in enumerate(flows[1:]):
        v = discount(v, i, y + 1)
        if v >= left:
            return y + left / v
        left -= v


def check_14():
    pa20 = round(factor('P/A', 0.10, 20), 4)
    assert pa20 == 8.5136
    # 1: the road, conventional and modified, in millions
    assert close(100 * pa20, 851.36) and close(20 * pa20, 170.272) and close(600 + 170.272, 770.272)
    assert round(851.36 / 770.272, 2) == 1.11 and close(851.36 - 170.272, 681.088) and round(681.088 / 600, 2) == 1.14
    # 2: the bridge kept forever
    assert close(49 / 0.10, 490) and close(12 / 0.10, 120) and round(490 / 520, 2) == 0.94
    assert 490 / 400 == 1.225 and 100 / 50 == 2 and 7_000 / 5_000 == 1.4
    # 3: two roads
    assert 15 / 10 == 1.5 and round(20 / 14, 2) == 1.43 and (20 - 15) / (14 - 10) == 1.25
    # 4: the printing machine
    assert [round(v) for v in worth_today(PRINTER[1:], 0.10)] == [136_364, 148_760, 150_263, 150_263]
    assert 480_000 - 136_364 == 343_636 and 343_636 - 148_760 == 194_876 and 194_876 - 150_263 == 44_613
    assert payback(PRINTER) == 2.75 and round(payback(PRINTER, 0.10), 2) == 3.30 == round(3 + 44_613 / 150_263, 2)
    # 5: the soap factory
    assert close(21 / 120 * 100, 17.5) and (120 + 20) / 35 == 4
    # quiz
    assert 9 / 12 == 0.75 and 22 / 16 == 1.375 and (39 - 30) / (26 - 20) == 1.5 and (90 - 30) / 40 == 1.5
    assert close(6 * pa20, 51.0816) and close(30 + pa20, 38.5136) and round(51.0816 / 38.5136, 3) == 1.326
    assert 300_000 / 60_000 == 5 and close(12 / 80 * 100, 15)
    assert [round(present_worth([-200_000] + [50_000] * n, 0.10)) for n in (5, 6)] == [-10_461, 17_763]
    assert [round(v) for v in worth_today([60_000] * 2, 0.10)] == [54_545, 49_587]
    assert round(payback([-100_000, 60_000, 60_000], 0.10), 2) == 1.92 == round(1 + 45_455 / 49_587, 2)


def who_it_touches():
    s = Svg(700, 250, 'Three boxes. Benefits are good things for the people, such as saved fuel and time, and go on top. '
                      'Disbenefits are bad things for the people, such as noise and lost farms, and are taken away from the '
                      'top. Costs are what the government pays, to build and to maintain, and go below')
    for x, y, w, col, fill, head, line in (
            (20, 20, 310, GREEN, '#d1fae5', 'benefits', 'saved fuel, saved time, fewer accidents'),
            (370, 20, 310, RED, '#fee2e2', 'disbenefits', 'noise, dust, lost farms'),
            (20, 150, 660, BLUE, '#dbeafe', 'costs', 'what the government pays: to build it and to maintain it')):
        s.rect(x, y, w, 80, fill, stroke=col, width=1.5)
        s.text(x + w / 2, y + 34, head, size=17, color=col, weight='bold')
        s.text(x + w / 2, y + 60, line, size=14)
    s.text(350, 68, '−', size=26, weight='bold')
    s.line(20, 125, 680, 125, INK, 3)
    s.save('ecn451-who-it-touches.svg', OUT)


def payback_lines():
    s = Svg(700, 390, 'The total so far, starting at minus 480,000 naira. Without discounting it reaches 0 at 2.75 years. '
                      'Discounted at 10 percent it reaches 0 at 3.30 years')
    p = Plot(s, 100, 320, 540, 260, (0, 4), (-500, 300))
    p.axes(xt=(1, 2, 3, 4), yt=(-400, -200, 0, 200))
    s.line(p.X(0), p.Y(0), p.X(4), p.Y(0), INK, 1.5)
    for i, col in ((0.0, BLUE), (0.10, ORANGE)):
        total = [PRINTER[0] / 1000]
        for v in worth_today(PRINTER[1:], i):
            total.append(total[-1] + v / 1000)
        for y in range(4):
            s.line(p.X(y), p.Y(total[y]), p.X(y + 1), p.Y(total[y + 1]), col, 3)
        s.circle(p.X(payback(PRINTER, i)), p.Y(0), 6, col)
    s.text(p.X(2.75) - 10, p.Y(0) - 14, 'simple: 2.75 years', size=14, color=BLUE, anchor='end', weight='bold')
    s.text(p.X(3.30) + 4, p.Y(0) + 28, 'discounted: 3.30 years', size=14, color='#b45309', weight='bold', anchor='start')
    s.text(370, 370, 'years', size=13)
    s.text(100, 30, 'total so far (thousands of naira)', size=13, anchor='start')
    s.save('ecn451-payback-lines.svg', OUT)


def lesson_14():
    who_it_touches()
    two_bars('ecn451-road-bcr.svg', 'The road. Benefits after the lost crops: 851,360,000 naira. Costs: 600,000,000 to build and '
             '170,272,000 to maintain, 770,272,000 together', 'The road over 20 years, as money today',
             [('benefits', [('', 851.36 * M, GREEN)]),
              ('costs', [('to build', 600 * M, BLUE), ('to maintain', 170.272 * M, ORANGE)])],
             'The green bar is 1.11 times as long as the costs.')
    two_bars('ecn451-bridge-forever.svg', 'The bridge. Benefits: 490,000,000 naira. Costs: 400,000,000 to build and 120,000,000 '
             'to look after, 520,000,000 together', 'The bridge, forever, as money today',
             [('benefits', [('', 490 * M, GREEN)]),
              ('costs', [('to build', 400 * M, BLUE), ('to look after', 120 * M, ORANGE)])],
             'The benefits are shorter than the costs: 0.94.')
    two_bars('ecn451-two-roads.svg', 'Moving from road A to road B costs 4,000,000,000 naira more and brings 5,000,000,000 naira '
             'more benefit', 'What changes when you move from road A to road B',
             [('extra cost', [('', 4_000 * M, RED)]), ('extra benefit', [('', 5_000 * M, GREEN)])],
             'The extra money is well spent: 5 ÷ 4 = 1.25.')
    payback_lines()
    two_bars('ecn451-soap-factory.svg', 'The factory needs 140,000,000 naira: 120,000,000 of fixed capital and 20,000,000 to start '
             'up. Four years of 35,000,000 naira give the same amount', 'How many years of cash flow fill the cost?',
             [('money put in', [('fixed capital', 120 * M, BLUE), ('start-up', 20 * M, ORANGE)]),
              ('cash flow', [(f'year {y}', 35 * M, (GREEN, '#10b981')[y % 2]) for y in range(1, 5)])],
             'Four years of cash flow fill it exactly.')
    two_bars('ecn451-payback-blind.svg', 'Machine P brings in 100,000 naira a year for 2 years and stops. Machine Q brings in '
             '100,000 a year for 5 years. Both cost 200,000 and pay back in 2 years', 'All the money each machine brings in',
             [(f'machine {who}', [(f'year {y}', 100_000, BLUE if y < 3 else GREEN) for y in range(1, n + 1)])
              for who, n in (('P', 2), ('Q', 5))], 'Blue pays back the ₦200,000. Payback never sees the green.')


# ---------------- lesson 15 ----------------

def book_value(fc, sv, n):
    """The book value at the end of years 0 to n, with the same depreciation every year."""
    return [fc - y * (fc - sv) / n for y in range(n + 1)]


ALL_AT_ONCE, SHARED = [700_000 - 2_200_000] + [700_000] * 4, [700_000 - 440_000] * 5      # the baker's profits


def check_15():
    # 1: the oven
    assert 2_500_000 - 300_000 == 2_200_000 and 2_200_000 / 5 == 440_000 and 3 * 440_000 == 1_320_000
    assert book_value(2_500_000, 300_000, 5) == [2_500_000, 2_060_000, 1_620_000, 1_180_000, 740_000, 300_000]
    # 2: its profit two ways
    assert ALL_AT_ONCE[0] == -1_500_000 and SHARED[0] == 260_000 and sum(ALL_AT_ONCE) == sum(SHARED) == 1_300_000
    # 3: the two mixers
    assert round(factor('P/A', 0.10, 4), 4) == 3.1699 and round(factor('P/F', 0.10, 4), 4) == 0.6830
    assert close(180_000 * 3.1699, 570_582) and close(90_000 * 3.1699, 285_291) and close(300_000 * 0.6830, 204_900)
    assert 700_000 + 570_582 == 1_270_582 and 2_400_000 + 285_291 - 204_900 == 2_480_391
    assert 2_480_391 - 1_270_582 == 1_209_809
    # 4 and 5: the quarry
    assert (96 * M - 6 * M) / 600_000 == 150 and 150 * 80_000 == 12 * M and 96 - 12 - 6 == 78
    assert close(0.05 * 120 * M, 6 * M) and 0.5 * 10 * M == 5 * M
    # the bag of rice, and the quiz
    assert 80_000 / 4 == 20_000 and 5_000_000 - 500_000 == 4_500_000 and 6_000_000 / 8 == 750_000
    assert 6_000_000 - 2_200_000 == 3_800_000 and book_value(900_000, 100_000, 4)[3] == 300_000
    assert 40 * M / 200_000 * 15_000 == 3 * M and close(0.15 * 80 * M, 12 * M) and 0.5 * 30 * M == 15 * M


def profit_two_ways():
    s = Svg(700, 390, 'Profit of each year. Written all at once: a loss of 1,500,000 naira in year 1, then 700,000 a year. '
                      'Shared equally: 260,000 every year')
    zero, k = 150, 110 / M
    s.text(20, 28, 'The profit of each year', size=15, anchor='start', weight='bold')
    for x, col, lab in ((250, ORANGE, 'all in year 1'), (420, BLUE, 'shared equally')):
        s.rect(x, 16, 16, 16, col)
        s.text(x + 24, 29, lab, size=14, anchor='start')
    for y in range(5):
        x = 50 + 126 * y
        for dx, v, col in ((0, ALL_AT_ONCE[y], ORANGE), (54, SHARED[y], BLUE)):
            h = abs(v) * k
            s.rect(x + dx, zero - h if v > 0 else zero, 46, h, col)
            if v > 0:
                s.text(x + dx + 23, zero - h - 8, naira(v), size=12, weight='bold')
            else:
                s.text(x + dx + 54, zero + h - 4, '−' + naira(-v), size=14, color=RED, anchor='start', weight='bold')
        s.text(x + 50, 348, f'year {y + 1}', size=14)
    s.line(40, zero, 680, zero, INK, 1.8)
    s.text(20, 376, 'Both ways add up to ₦1,300,000 in 5 years.', size=14, anchor='start', color=GREEN, weight='bold')
    s.save('ecn451-profit-two-ways.svg', OUT)


def lesson_15():
    columns('ecn451-oven-book-value.svg', 'Book value of the oven: 2,500,000 naira when new, then 2,060,000, 1,620,000, '
            '1,180,000, 740,000 and 300,000 at the end of year 5', 'What the oven is worth in the books',
            [('new' if y == 0 else f'year {y}', [(v, BLUE, '')] + ([(2_500_000 - v, PALE, '')] if y else []), naira(v))
             for y, v in enumerate(book_value(2_500_000, 300_000, 5))],
            'Blue is the book value. Grey is the depreciation so far.')
    profit_two_ways()
    two_bars('ecn451-old-or-new.svg', 'Present worth of the cost of 4 years: repairing the old mixer 1,270,582 naira, buying a '
             'new one 2,480,391 naira', "The cost of 4 years, in today's money",
             [('repair the old mixer (defender)', [('', 1_270_582, GREEN)]),
              ('buy a new mixer (challenger)', [('', 2_480_391, RED)])], 'The old mixer wins, for now.')
    two_bars('ecn451-quarry-year.svg', 'The quarry cost 96,000,000 naira. This year 12,000,000 was dug out, 78,000,000 of stone '
             'is left, and the land is worth 6,000,000', 'Where the price of the quarry is after one year',
             [('what the company paid', [('dug out', 12 * M, RED), ('stone still in the ground', 78 * M, BLUE),
                                         ('', 6 * M, GREEN)])],
             'Red is the depletion of this year, ₦12,000,000. The green end is the land.')
    two_bars('ecn451-depletion-choice.svg', 'Percentage depletion is 6,000,000 naira, the limit is 5,000,000, and cost depletion '
             'is 12,000,000', 'How much depletion can the quarry use?',
             [('5% of the sales', [('allowed', 5 * M, BLUE), ('', 1 * M, RED)]), ('the limit on that way', [('', 5 * M, ORANGE)]),
              ('cost depletion', [('', 12 * M, GREEN)])], 'The red part is over the limit. Cost depletion is the biggest, so use it.')


# ---------------- lesson 16 ----------------

def declining(bv, k, years, sv=0):
    """(depreciation, closing book value) of each year, never going below the salvage value."""
    out = []
    for _ in range(years):
        d = min(k * bv, bv - sv)
        bv -= d
        out.append((d, bv))
    return out


def switching(bv, n):
    """(DDB, straight line on what is left) of each year for an asset worth nothing at the end; the bigger one is used."""
    out = []
    for y in range(n):
        out.append((2 / n * bv, bv / (n - y)))
        bv -= max(out[-1])
    assert abs(bv) < 0.01
    return out


KEKE = book_value(3_600_000, 600_000, 6)
CAR = [8 * M] + [bv for _, bv in declining(8 * M, 0.25, 5, 1_500_000)]
OVEN_DDB = [round(d) for d, _ in declining(2_500_000, 0.4, 5, 300_000)]
SEWING = switching(1 * M, 4)


def check_16():
    # 1: the keke
    assert KEKE[0] - KEKE[1] == 500_000 and KEKE[4] == 1_600_000 and KEKE[6] == 600_000
    # 2 and 3: the car
    assert CAR[:4] == [8 * M, 6 * M, 4_500_000, 3_375_000] and round(0.75 ** 5, 6) == 0.237305
    assert round(8 * M * 0.237305) == 1_898_440 and abs(CAR[5] - 1_898_440) < 5 and CAR[5] > 1_500_000
    # 4 and 5: the oven
    assert OVEN_DDB == [1_000_000, 600_000, 360_000, 216_000, 24_000] and sum(OVEN_DDB) == 2_200_000
    assert 2_500_000 - sum(OVEN_DDB[:4]) == 324_000 and close(0.4 * 324_000, 129_600) and 324_000 - 129_600 == 194_400
    # 6: the sewing machine
    assert [round(a) for a, _ in SEWING] == [500_000, 250_000, 125_000, 62_500]
    assert [round(b) for _, b in SEWING] == [250_000, 166_667, 125_000, 125_000]
    assert declining(1 * M, 0.5, 4)[3][1] == 62_500
    # the quiz
    assert 2 / 8 == 0.25 and book_value(7_200_000, 1_200_000, 6)[1] == 6_200_000 and book_value(9 * M, 1 * M, 8)[3] == 6 * M
    assert close(declining(10 * M, 0.2, 3, 2 * M)[2][1], 5_120_000)
    q = declining(10 * M, 0.4, 3)
    assert [round(d) for d, _ in q[:2]] == [4 * M, 2_400_000] and round(q[2][1]) == 2_160_000
    q = declining(4 * M, 0.5, 4, 800_000)
    assert q[1][1] == 1 * M and q[2][0] == 200_000 and q[3][0] == 0
    assert round(declining(3 * M, 0.4, 3)[2][1]) == 648_000 and close(0.4 * 648_000, 259_200) and 648_000 / 2 == 324_000


def pairs(name, title, heading, legend, rows, note):
    """Two columns a year, side by side. legend: ((label, colour), (label, colour)); rows: [(naira, naira)]"""
    s = Svg(700, 380, title)
    base, k, gap = 290, 190 / max(max(r) for r in rows), 640 / len(rows)
    s.text(20, 28, heading, size=15, anchor='start', weight='bold')
    for x, (lab, col) in zip((20, 330), legend):
        s.rect(x, 44, 16, 16, col)
        s.text(x + 24, 57, lab, size=14, anchor='start')
    for y, r in enumerate(rows):
        x = 30 + gap * y + (gap - 116) / 2
        for dx, v, (_, col) in zip((0, 60), r, legend):
            s.rect(x + dx, base - v * k, 56, v * k, col)
            s.text(x + dx + 28, base - v * k - 8, f'{v:,.0f}', size=13, weight='bold')
        s.text(x + 58, base + 22, f'year {y + 1}', size=14)
    s.line(30, base, 670, base, INK, 1.8)
    s.text(20, 358, note, size=14, anchor='start', color=GREEN, weight='bold')
    s.save(name, OUT)


def lesson_16():
    def years(values):
        return [('new' if y == 0 else f'year {y}', [(v, BLUE, '')] + ([(values[0] - v, PALE, '')] if y else []), naira(v))
                for y, v in enumerate(values)]
    columns('ecn451-keke-straight-line.svg', 'Book value of the keke: 3,600,000 naira when new, then down by 500,000 every '
            'year to 600,000 at the end of year 6', 'What the keke is worth in the books', years(KEKE),
            'Blue is the book value. It goes down by ₦500,000 every year.')
    chain('ecn451-car-chain.svg', 'Book value of the car: 8,000,000 naira today, then 6,000,000, 4,500,000 and 3,375,000. '
          'Each year is the one before times 0.75', CAR[:4], '× 0.75', RED, note='It loses 25% each year, so it keeps 75%.')
    columns('ecn451-car-five-years.svg', 'Book value of the car over 5 years, falling quickly at first and slowly later, from '
            '8,000,000 naira to about 1,898,000', 'What the car is worth in the books', years(CAR),
            'Blue is the book value. The big drops come first.')
    columns('ecn451-oven-ddb.svg', 'Depreciation of the oven by double declining balance: 1,000,000 naira in year 1, then '
            '600,000, 360,000 and 216,000', 'Depreciation of the oven each year, by DDB',
            [(f'year {y + 1}', [(d, ORANGE, '')], naira(d)) for y, d in enumerate(OVEN_DDB[:4])],
            'Each one is 40% of what was left when the year started.')
    columns('ecn451-salvage-stop.svg', 'The oven starts year 5 at 324,000 naira. The formula would take it to 194,400, below '
            'the salvage value line. The rule stops it at 300,000', 'The book value of the oven in year 5',
            [('start of year 5', [(324_000, BLUE, '')], '₦324,000'), ('if you follow the formula', [(194_400, RED, '')], '₦194,400'),
             ('if you stop at SV', [(300_000, GREEN, '')], '₦300,000')],
            'The red line is the salvage value, ₦300,000. Never go below it.', line=300_000)
    pairs('ecn451-oven-two-methods.svg', 'Depreciation of the oven each year. Straight line: 440,000 naira every year. Double '
          'declining balance: 1,000,000, 600,000, 360,000, 216,000 and 24,000', 'Depreciation of the oven each year, in naira',
          (('double declining balance', ORANGE), ('straight line', BLUE)), [(d, 440_000) for d in OVEN_DDB],
          'Both ways add up to ₦2,200,000 in 5 years.')
    pairs('ecn451-switch.svg', 'Each year of the sewing machine, by DDB and by straight line on what is left. DDB wins in years '
          '1 and 2, they are equal in year 3, and straight line wins in year 4', 'The two answers for each year, in naira',
          (('double declining balance', ORANGE), ('straight line on what is left', BLUE)), SEWING,
          'Use the taller one each year. In year 4, that is straight line.')


# ---------------- lesson 17 ----------------

def syd(fc, sv, n):
    """The depreciation of each year by sum-of-the-years digits."""
    return [(fc - sv) * (n - y) / (n * (n + 1) / 2) for y in range(n)]


def left_after(fc, charges):
    """The book value at the start, then after each charge."""
    return [fc - sum(charges[:y]) for y in range(len(charges) + 1)]


LAPTOP = syd(600_000, 100_000, 4)
OVEN_SYD = left_after(2_500_000, syd(2_500_000, 300_000, 5))
COPIES = [120_000, 40_000, 90_000]
FUND = [360_360 * 1.1 ** y for y in range(5)]


def check_17():
    # 1 and 2: SYD
    assert LAPTOP == [200_000, 150_000, 100_000, 50_000] and sum(LAPTOP) == 500_000
    assert [round(d) for d in syd(2_500_000, 300_000, 5)] == [733_333, 586_667, 440_000, 293_333, 146_667]
    assert [round(v) for v in OVEN_SYD] == [2_500_000, 1_766_667, 1_180_000, 740_000, 446_667, 300_000]
    # DDB falls fastest, then SYD, then straight line
    for a, b, c in list(zip(left_after(2_500_000, OVEN_DDB), OVEN_SYD, book_value(2_500_000, 300_000, 5)))[1:5]:
        assert a < b < c
    # 3: the photocopier
    assert (1_500_000 - 300_000) / 400_000 == 3 and [3 * c for c in COPIES] == [360_000, 120_000, 270_000]
    assert 1_500_000 - 3 * sum(COPIES) == 750_000 and (1_500_000 - 300_000) / 200_000 == 6
    # 4: the sinking fund
    assert round(factor('A/F', 0.10, 5), 4) == 0.1638 and close(2_200_000 * 0.1638, 360_360)
    assert [round(d) for d in FUND] == [360_360, 396_396, 436_036, 479_639, 527_603]
    assert round(sum(FUND)) - 2_200_000 == 34 and 5 * 360_360 == 1_801_800
    # 5: MACRS
    assert [round(9 * M * f) for f in (0.10, 0.18, 0.144)] == [900_000, 1_620_000, 1_296_000]
    assert 900_000 + 1_620_000 + 1_296_000 == 3_816_000 and 9 * M - 3_816_000 == 5_184_000
    # the quiz
    assert syd(1_600_000, 100_000, 5)[0] == 500_000 and syd(1_600_000, 100_000, 5)[2] == 300_000
    assert round(syd(3_600_000, 600_000, 6)[1]) == 714_286 and left_after(1_200_000, syd(1_200_000, 200_000, 4))[2] == 500_000
    assert 7_500_000 / 150_000 * 30_000 == 1_500_000 and close(1 * M * 0.1638, 163_800)


def oven_three_methods():
    s = Svg(700, 420, 'Book value of the oven over 5 years by three methods. All start at 2,500,000 naira and end at 300,000. '
                      'Double declining balance falls fastest, then sum-of-the-years digits, then straight line')
    s.text(20, 28, 'What the oven is worth in the books', size=15, anchor='start', weight='bold')
    p = Plot(s, 70, 360, 590, 250, (0, 5), (0, 2.5))
    p.axes(range(0, 6), (0, 0.5, 1, 1.5, 2, 2.5))
    s.text(365, 404, 'years', size=14)
    s.text(78, 98, '₦ million', size=13, anchor='start')
    for x, lab, col, values in ((60, 'straight line', BLUE, book_value(2_500_000, 300_000, 5)),
                                (230, 'sum-of-the-years digits', GREEN, OVEN_SYD),
                                (460, 'double declining balance', ORANGE, left_after(2_500_000, OVEN_DDB))):
        s.rect(x, 46, 16, 16, col)
        s.text(x + 24, 59, lab, size=14, anchor='start')
        for y in range(5):
            s.line(p.X(y), p.Y(values[y] / M), p.X(y + 1), p.Y(values[y + 1] / M), col, 2.5)
        for y, v in enumerate(values):
            p.dot(y, v / M, col, 4)
    s.save('ecn451-oven-three-methods.svg', OUT)


def lesson_17():
    columns('ecn451-laptop-syd.svg', 'Depreciation of the laptop by sum-of-the-years digits: 200,000 naira in year 1, then '
            '150,000, 100,000 and 50,000', 'Depreciation of the laptop each year',
            [(f'year {y + 1}', [(50_000, BLUE if j % 2 else LIGHT, '') for j in range(4 - y)], naira(d))
             for y, d in enumerate(LAPTOP)], 'Each block is one part, ₦50,000. There are 10 blocks.')
    columns('ecn451-oven-syd.svg', 'Book value of the oven by sum-of-the-years digits: 2,500,000 naira when new, then 1,766,667, '
            '1,180,000, 740,000, 446,667 and 300,000', 'What the oven is worth in the books',
            [('new' if y == 0 else f'year {y}', [(v, BLUE, '')] + ([(2_500_000 - v, PALE, '')] if y else []), naira(v))
             for y, v in enumerate(OVEN_SYD)], 'Blue is the book value. It stops at the salvage value by itself.')
    oven_three_methods()
    columns('ecn451-photocopier.svg', 'Depreciation of the photocopier: 360,000 naira for 120,000 copies, 120,000 for 40,000 '
            'copies and 270,000 for 90,000 copies', 'Depreciation of the photocopier each year',
            [(f'year {y + 1}: {c:,} copies', [(3 * c, BLUE, '')], naira(3 * c)) for y, c in enumerate(COPIES)],
            'Each copy uses up ₦3 of its value.')
    columns('ecn451-sinking-fund.svg', 'Growth of the sinking fund each year: 360,360 naira, then 396,396, 436,036, 479,639 and '
            '527,603. The deposit is the same and the interest grows', 'How much the fund grows each year',
            [(f'year {y + 1}', [(360_360, BLUE, 'deposit')] + ([(d - 360_360, GREEN, '')] if y else []), naira(d))
             for y, d in enumerate(FUND)], 'Blue is the deposit, the same every year. Green is the interest.')
    two_bars('ecn451-macrs.svg', 'The price of the machine after 3 years: 900,000, 1,620,000 and 1,296,000 naira written off, '
             'and 5,184,000 still in the books', 'Where the price of the machine is after 3 years',
             [('what the machine cost', [('year 1', 900_000, RED), ('year 2', 1_620_000, ORANGE), ('year 3', 1_296_000, GREEN),
                                         ('still in the books', 5_184_000, BLUE)])],
             'The blue part is the book value, ₦5,184,000.')


# ---------------- lesson 18 ----------------

SL_SAVED = [440_000 * 0.30] * 5
DDB_SAVED = [d * 0.30 for d in OVEN_DDB]
REAL_SAVED = [132_000 / 1.1 ** y for y in range(1, 6)]


def cash_after_tax(sales, expenses, d, rate):
    """(tax, net profit, cash flow), checked against the short formula."""
    gp = sales - expenses
    tax = (gp - d) * rate
    assert close(gp - d - tax + d, gp * (1 - rate) + d * rate)
    return tax, gp - d - tax, gp - tax


def check_18():
    # the uncle, and 1: the oven
    assert close(10_000 * 0.3, 3_000) and close(8_000 * 0.3, 2_400) and close(2_000 * 0.3, 600)
    assert close(700_000 * 0.3, 210_000) and close(260_000 * 0.3, 78_000) and close(440_000 * 0.3, 132_000)
    assert 700_000 - 210_000 == 490_000 and 700_000 - 78_000 == 622_000 and 210_000 - 78_000 == 132_000
    # 2: the block factory, and the short way
    assert [round(v) for v in cash_after_tax(5 * M, 3_800_000, 400_000, 0.30)] == [240_000, 560_000, 960_000]
    assert close(1_200_000 * 0.7, 840_000) and close(400_000 * 0.3, 120_000)
    # 3: straight line or DDB
    assert [round(v) for v in DDB_SAVED] == [300_000, 180_000, 108_000, 64_800, 7_200]
    assert close(sum(DDB_SAVED), 660_000) and close(sum(SL_SAVED), 660_000)
    pf = [round(factor('P/F', 0.10, y), 4) for y in range(1, 6)]
    assert pf == [0.9091, 0.8264, 0.7513, 0.6830, 0.6209] and round(factor('P/A', 0.10, 5), 4) == 3.7908
    rows = [round(a * b) for a, b in zip(DDB_SAVED, pf)]
    assert rows == [272_730, 148_752, 81_140, 44_258, 4_470] and sum(rows) == 551_350
    assert round(132_000 * 3.7908) == 500_386 and 551_350 - 500_386 == 50_964
    # 4: the sale
    assert close((1_400_000 - 1_180_000) * 0.3, 66_000) and 1_400_000 - 66_000 == 1_334_000 and 220_000 - 66_000 == 154_000
    # 5: rising prices
    assert [round(v) for v in REAL_SAVED] == [120_000, 109_091, 99_174, 90_158, 81_962] and round(1.1 ** 3, 3) == 1.331
    # the quiz
    assert round(60_000 * factor('P/A', 0.12, 3)) == 144_110
    assert round(sum(v / 1.12 ** y for y, v in enumerate((90_000, 60_000, 30_000), 1))) == 149_542
    assert close(cash_after_tax(800, 450, 100, 0.30)[1], 175) and close(cash_after_tax(1_000, 600, 150, 0.20)[2], 350)
    assert close(10 * M * 0.3, 3 * M) and close(declining(50 * M, 0.4, 1)[0][0] * 0.3, 6 * M)
    assert round(200_000 * 0.35 * 3.1699) == 221_893 and (1_500_000 - 900_000) * 0.25 == 150_000


def lesson_18():
    two_bars('ecn451-oven-tax.svg', "The baker's 700,000 naira. Without depreciation, 210,000 goes to tax and she keeps "
             '490,000. With depreciation, 78,000 goes to tax and she keeps 622,000', 'Who gets the ₦700,000 from the oven?',
             [('without depreciation', [('she keeps ₦490,000', 490_000, BLUE), ('tax ₦210,000', 210_000, RED)]),
              ('with depreciation', [('she keeps ₦622,000', 622_000, BLUE), ('tax', 78_000, RED)])],
             'Tax falls from ₦210,000 to ₦78,000. She keeps ₦132,000 more.')
    two_bars('ecn451-block-factory.svg', 'The gross profit of 1,200,000 naira: 240,000 goes to tax, 560,000 is net profit and '
             '400,000 is depreciation. The last two stay, 960,000 in all', 'Where the gross profit goes',
             [('gross profit', [('tax', 240_000, RED), ('net profit ₦560,000', 560_000, BLUE),
                                ('depreciation', 400_000, GREEN)])], 'Only the red part leaves. Blue and green stay: ₦960,000.')
    pairs('ecn451-tax-timing.svg', 'Tax saved each year. DDB: 300,000, 180,000, 108,000, 64,800 and 7,200 naira. Straight '
          'line: 132,000 every year', 'Tax saved each year, in naira',
          (('double declining balance', ORANGE), ('straight line', BLUE)), list(zip(DDB_SAVED, SL_SAVED)),
          'Both save ₦660,000. Double declining balance saves it sooner.')
    two_bars('ecn451-oven-sold.svg', 'The selling price of 1,400,000 naira: 1,180,000 is the book value, 154,000 is the gain '
             'she keeps and 66,000 is tax', 'Where the selling price goes',
             [('selling price', [('book value ₦1,180,000', 1_180_000, BLUE), ('', 154_000, GREEN), ('', 66_000, RED)])],
             'Green is the gain she keeps, ₦154,000. Red is the tax, ₦66,000.')
    columns('ecn451-shrinking-saving.svg', "The tax saving is 132,000 naira every year, but in today's prices it is worth "
            '120,000, 109,091, 99,174, 90,158 and 81,962', "What the ₦132,000 is worth in today's prices",
            [(f'year {y}', [(v, BLUE, ''), (132_000 - v, PALE, '')], naira(v)) for y, v in enumerate(REAL_SAVED, 1)],
            'Blue is what it can buy. Grey is what rising prices took.')


# ---------------- lesson 19 ----------------

EXPERTS = [400, 430, 520]                                              # millions of naira
FUEL = {2021: 4.0, 2022: 4.6, 2023: 5.1, 2024: 5.9, 2025: 6.4}         # millions of naira


def average(xs):
    return sum(xs) / len(xs)


def analogy(cost, old, new, price_rise=0.0):
    return cost * new / old * (1 + price_rise)


def next_cost(costs):
    """The last cost plus the average yearly increase."""
    return costs[-1] + (costs[-1] - costs[0]) / (len(costs) - 1)


def check_19():
    assert 585 - 450 == 135 and close(135 / 450 * 100, 30)
    assert 40 * 20 == 800
    assert sum(EXPERTS) == 1_350 and average(EXPERTS) == 450 and max(EXPERTS) - min(EXPERTS) == 120
    assert 90 * 11 == 990 and close(analogy(90, 6, 11), 165) and 90 / 6 * 11 == 165
    assert 10 / 8 == 1.25 and close(analogy(40, 8, 10), 50) and close(analogy(40, 8, 10, 0.20), 60)
    assert close(next_cost(list(FUEL.values())), 7.0) and close((6.4 - 4.0) / 4, 0.6)
    # quiz, on fresh numbers
    assert (25 - 20) / 20 * 100 == 25 and average([60, 66, 84]) == 70
    assert close(analogy(80, 4, 10), 200) and close(analogy(30, 5, 8), 48) and close(analogy(30, 5, 8, 0.10), 52.8)
    assert close(next_cost([300_000, 340_000, 390_000, 420_000]), 460_000)


def technique_choice():
    q = 'fillcolor="#fef3c7"'
    a = 'fillcolor="#bbf7d0"'
    save_dot(f'digraph {{ bgcolor="white"; pad=0.25; rankdir=TB; nodesep=0.7; ranksep=0.45;\n'
             f'node [fontname="{FONT}", fontsize=14, shape=box, style="rounded,filled", color="{INK}", penwidth=1.2];\n'
             f'edge [fontname="{FONT}", fontsize=13, color="{INK}"];\n'
             f'd [label="Is the design finished?", {q}]; s [label="Do you have the cost\\nof a similar project?", {q}];\n'
             f't [label="Do you have costs\\nfrom past years?", {q}];\n'
             f'D [label="Detailed estimate", {a}]; A [label="Analogy", {a}]; T [label="Time series", {a}];\n'
             f'E [label="Expert judgement", {a}];\n'
             'd -> s [label="  no"]; s -> t [label="  no"]; t -> E [label="  no"];\n'
             '{rank=same; d -> D [label=" yes "];}\n{rank=same; s -> A [label=" yes "];}\n'
             '{rank=same; t -> T [label=" yes "];}\n}', 'ecn451-technique-choice.svg',
             'Is the design finished? Yes: detailed estimate. No: do you have the cost of a similar project? Yes: analogy. '
             'No: do you have costs from past years? Yes: time series. No: expert judgement', OUT)


def three_experts():
    s = Svg(700, 220, 'Three expert estimates on a line: 400, 430 and 520 million naira. Their average is 450 million')
    base = 120

    def X(v):
        return 60 + (v - 380) * 580 / 160

    s.rect(X(400), base - 8, X(520) - X(400), 16, '#dbeafe')
    s.line(40, base, 660, base, INK, 2)
    for i, v in enumerate(EXPERTS):
        s.circle(X(v), base, 8, BLUE)
        s.text(X(v), base + 32, f'₦{v} million', size=14, weight='bold')
        s.text(X(v), base + 50, f'expert {i + 1}', size=13)
    m = average(EXPERTS)
    arrow(s, X(m), base - 46, X(m), base - 5, GREEN, 3)
    s.text(X(m), base - 56, f'average: ₦{m:.0f} million', size=15, color=GREEN, weight='bold')
    s.text(350, 206, 'the pale band is the range, from the lowest to the highest', size=13)
    s.save('ecn451-three-experts.svg', OUT)


def fuel_trend():
    s = Svg(700, 350, 'Fuel cost from 2021 to 2025: 4.0, 4.6, 5.1, 5.9 and 6.4 million naira. The trend carried on gives 7.0 '
                      'million in 2026')
    x0, y0, sx, sy = 90, 290, 105, 30

    def P(year, v):
        return x0 + 30 + (year - 2021) * sx, y0 - v * sy

    s.line(x0, y0, 670, y0, INK, 1.8)
    s.line(x0, y0, x0, 50, INK, 1.8)
    for v in range(0, 8, 2):
        s.line(x0 - 5, y0 - v * sy, x0, y0 - v * sy, INK, 1.5)
        s.text(x0 - 12, y0 - v * sy + 5, v, size=13, anchor='end')
    s.text(x0, 28, 'fuel cost (millions of naira)', size=13, anchor='start')
    nxt = next_cost(list(FUEL.values()))
    s.line(*P(2021, 4.0), *P(2025, 6.4), GREY, 2, '6 4')
    s.line(*P(2025, 6.4), *P(2026, nxt), GREEN, 2.5, '6 4')
    for y, v in {**FUEL, 2026: nxt}.items():
        x, yy = P(y, v)
        col = GREEN if y == 2026 else BLUE
        s.circle(x, yy, 7, col)
        s.text(x, yy - 16, f'{v:.1f}', size=15, color=col, weight='bold')
        s.text(x, y0 + 22, y, size=13)
    s.text(P(2026, 0)[0], y0 + 42, 'estimate', size=13, color=GREEN, weight='bold')
    s.save('ecn451-fuel-trend.svg', OUT)


def lesson_19():
    two_bars('ecn451-overrun.svg', 'The estimate of 450 million naira against the actual cost of 585 million. The extra 135 '
             'million is the overrun', 'What the town planned, and what it paid',
             [('estimate', [('', 450 * M, BLUE)]), ('actual cost', [('', 450 * M, BLUE), ('overrun', 135 * M, RED)])],
             'The red part is ₦135 million, which is 30% of the estimate.')
    two_bars('ecn451-build-and-run.svg', 'Building the plant costs 450 million naira. Running it for 20 years at 40 million a '
             'year costs 800 million', 'The money for one plant',
             [('to build it (initial cost)', [('', 450 * M, BLUE)]),
              ('to run it for 20 years (O&M)', [('', 40 * 20 * M, ORANGE)])],
             'The bigger bill is the one people forget.')
    technique_choice()
    three_experts()
    two_bars('ecn451-pipe.svg', 'Six kilometres of pipe cost 90 million naira, 15 million for each. Eleven kilometres at 15 '
             'million each is 165 million', 'Each block is 1 km of pipe, at ₦15 million',
             [(f'{who}: {n} km', [('', 15 * M, (BLUE, LIGHT)[j % 2]) for j in range(n)])
              for who, n in (('the town nearby', 6), ('our town', 11))], 'Same price for each km, more km.')
    two_bars('ecn451-classrooms.svg', 'The old 8 classrooms cost 40 million naira. Ten at the old prices cost 50 million. At '
             'today\'s prices they cost 60 million', 'One step for each difference',
             [('8 classrooms, old prices', [('', 40 * M, BLUE)]),
              ('10 classrooms, old prices (× 1.25)', [('', 40 * M, BLUE), ('size', 10 * M, ORANGE)]),
              ("10 classrooms, today's prices (× 1.20)", [('', 40 * M, BLUE), ('size', 10 * M, ORANGE),
                                                          ('price', 10 * M, RED)])],
             'Size adds ₦10 million. Prices add another ₦10 million.')
    fuel_trend()


# ---------------- lesson 22 ----------------

MILL = (2_500_000, -532_640)


def chance(happened, checked):
    return happened / checked


def check_22():
    assert chance(3, 10) == 0.3 and chance(20, 100) == 0.2
    assert chance(3, 20) == 0.15 and close(1 - 0.15, 0.85)
    assert 40_000 * 1_500 == 60_000_000 and 40_000 * 1_800 == 72_000_000 and 72 - 60 == 12
    f5, f4 = (round(factor('P/A', 0.10, n), 4) for n in (5, 4))
    assert (f5, f4) == (3.7908, 3.1699)
    assert close(2_000_000 * 1.4, 2_800_000) and close(800_000 * f5, 3_032_640)
    assert (2_500_000, round(2_500_000 - 800_000 * f5)) == MILL
    assert abs(present_worth([0] + [800_000] * 5, 0.10) - 3_032_640) < 20
    # quiz, on fresh numbers
    assert chance(2, 40) == 0.05 and chance(14, 40) == 0.35 and close(1 - chance(4, 50), 0.92)
    assert 25_000 * 1_400 == 35_000_000 and 25_000 * 1_610 == 40_250_000 and 40_250_000 - 35_000_000 == 5_250_000
    assert close(500_000 * f4, 1_584_950)
    assert close(400_000 * f4, 1_267_960) and round(1_200_000 - 400_000 * f4) == -67_960


def two_bags():
    s = Svg(700, 270, 'Two bags. The first shows 3 red balls and 7 blue balls, so the chance of red is 3 out of 10. The '
                      'second is closed, so the chance of red is unknown')
    for x, head, fill in ((60, 'bag 1: you can see inside', '#f3f4f6'), (390, 'bag 2: closed', '#6b7280')):
        s.text(x + 125, 28, head, size=15, weight='bold')
        s.rect(x, 48, 250, 140, fill, stroke=INK, width=2)
    for j in range(10):
        s.circle(95 + 45 * (j % 5), 90 + 56 * (j // 5), 17, RED if j < 3 else BLUE)
    s.text(515, 138, '?', size=60, color='#ffffff', weight='bold')
    s.text(185, 216, 'chance of red: 3 out of 10', size=15)
    s.text(515, 216, 'chance of red: nobody told you', size=15)
    s.text(185, 246, 'risk', size=18, color=GREEN, weight='bold')
    s.text(515, 246, 'uncertainty', size=18, color=RED, weight='bold')
    s.save('ecn451-two-bags.svg', OUT)


def breakdown_years():
    bad = (4, 11, 18)
    assert len(bad) == 3
    s = Svg(700, 210, 'Twenty squares, one for each year. Three are red, the years the generator broke down. 3 out of 20 is '
                      '15 percent')
    s.text(20, 28, 'Each square is one year of records', size=15, anchor='start', weight='bold')
    for y in range(1, 21):
        x, top = 20 + 66 * ((y - 1) % 10), 48 + 60 * ((y - 1) // 10)
        s.rect(x, top, 56, 48, RED if y in bad else PALE)
        s.text(x + 28, top + 30, y, size=15, color='#ffffff' if y in bad else INK, weight='bold')
    s.text(20, 192, 'Red: the generator broke down. That is 3 out of 20, or 15%.', size=14, anchor='start', color=RED,
           weight='bold')
    s.save('ecn451-breakdown-years.svg', OUT)


def which_condition():
    q = 'fillcolor="#fef3c7"'
    a = 'fillcolor="#bbf7d0"'
    save_dot(f'digraph {{ bgcolor="white"; pad=0.25; rankdir=TB; nodesep=0.7; ranksep=0.4;\n'
             f'node [fontname="{FONT}", fontsize=14, shape=box, style="rounded,filled", color="{INK}", penwidth=1.2];\n'
             f'edge [fontname="{FONT}", fontsize=13, color="{INK}"];\n'
             f'k [label="Do you know what will happen?", {q}]; r [label="Do you have records to count?", {q}];\n'
             f'g [label="Can anyone give an honest\\nguess of the chances?", {q}];\n'
             f'C [label="Certainty", {a}]; R [label="Risk", {a}];\n'
             f'P [label="Uncertainty: partial ignorance\\nwork as if it was risk", {a}];\n'
             'X [label="Uncertainty: complete ignorance\\nuse special rules", fillcolor="#fecaca"];\n'
             'k -> r [label="  no"]; r -> g [label="  no"]; g -> X [label="  no"];\n'
             '{rank=same; k -> C [label=" yes "];}\n{rank=same; r -> R [label=" yes "];}\n'
             '{rank=same; g -> P [label=" yes "];}\n}', 'ecn451-which-condition.svg',
             'Three questions in order. Do you know what will happen? Yes: certainty. No: do you have records to count? Yes: '
             'risk. No: can anyone give an honest guess of the chances? Yes: partial ignorance, work as if it was risk. No: '
             'complete ignorance, use special rules', OUT)


def five_news():
    rows = [('Diesel goes up by 40%', 'a price', 'Market', '#dbeafe'),
            ('The new oven bakes half of what was promised', 'a machine', 'Technical', '#fef3c7'),
            ('The naira falls, and you owe dollars', 'the cost of money', 'Financial', '#fecaca'),
            ('A new import duty on flour', 'the government', 'Regulatory or political', '#ede9fe'),
            ('A flood closes the site for six weeks', 'nature', 'Environmental', '#bbf7d0')]
    s = Svg(700, 330, 'Five pieces of news and their categories. Diesel goes up by 40 percent: market. The new oven bakes half '
                      'of what was promised: technical. The naira falls and you owe dollars: financial. A new import duty on '
                      'flour: regulatory or political. A flood closes the site for six weeks: environmental')
    for x, head in ((20, 'The news'), (350, 'Where it started'), (505, 'Category')):
        s.text(x, 28, head, size=15, anchor='start', weight='bold')
    for j, (news, start, cat, col) in enumerate(rows):
        y = 44 + 56 * j
        s.rect(12, y, 676, 46, col)
        s.text(20, y + 29, news, size=14, anchor='start')
        s.text(350, y + 29, start, size=14, anchor='start')
        s.text(505, y + 29, cat, size=14, anchor='start', weight='bold')
    s.save('ecn451-five-news.svg', OUT)


def mill_turns_bad():
    s = Svg(700, 300, 'The present worth of the mill is 2,500,000 naira above zero before the diesel price jumps, and 532,640 '
                      'below zero after')
    zero, k = 210, 140 / MILL[0]
    s.text(20, 28, 'The present worth of the flour mill', size=15, anchor='start', weight='bold')
    for x, v, lab in zip((170, 420), MILL, ('before the jump', 'after the jump')):
        h = abs(v) * k
        s.rect(x, zero - h if v > 0 else zero, 110, h, GREEN if v > 0 else RED)
        s.text(x + 55, zero - h - 10 if v > 0 else zero + h + 20, naira(v).replace('₦-', '−₦'), size=15, weight='bold')
        s.text(x + 55, zero + 24 if v > 0 else zero - 12, lab, size=14)
    s.line(60, zero, 640, zero, INK, 2)
    s.text(52, zero + 5, '0', size=14, anchor='end')
    s.text(20, 284, 'Above zero: accept. Below zero: reject.', size=14, anchor='start', color=GREEN, weight='bold')
    s.save('ecn451-mill-turns-bad.svg', OUT)


def lesson_22():
    two_bags()
    breakdown_years()
    which_condition()
    five_news()
    two_bars('ecn451-naira-falls.svg', 'The oven costs 60 million naira at 1,500 naira to a dollar, and 72 million at 1,800. '
             'The extra is 12 million', 'What the $40,000 oven costs in naira',
             [('₦1,500 for a dollar', [('', 60 * M, BLUE)]),
              ('₦1,800 for a dollar', [('', 60 * M, BLUE), ('extra', 12 * M, RED)])],
             'The red part is ₦12,000,000. The oven did not change.')
    mill_turns_bad()


# ---------------- lesson 23 ----------------

ADA, BOLA = [(4_500, 0.5), (5_500, 0.5)], [(-5_000, 0.5), (15_000, 0.5)]
ZOBO = [(2_000, 0.4), (10_000, 0.6)]
FACTORY = [(50, 0.2), (20, 0.5), (-10, 0.3)]


def expected(bets):
    """bets: [(outcome, probability)]"""
    assert close(sum(p for _, p in bets), 1)
    return sum(x * p for x, p in bets)


def variance(bets):
    mu = expected(bets)
    return sum(p * (x - mu) ** 2 for x, p in bets)


def spread(bets):
    return math.sqrt(variance(bets))


def check_23():
    assert close(expected([(1_000, 0.3), (0, 0.7)]), 300)
    assert expected(ADA) == expected(BOLA) == 5_000
    assert (variance(ADA), spread(ADA)) == (250_000, 500) and (variance(BOLA), spread(BOLA)) == (100_000_000, 10_000)
    assert spread(BOLA) / spread(ADA) == 20
    assert chance(20, 50) == 0.4 and close(expected(ZOBO), 6_800) and (4 * 2_000 + 6 * 10_000) / 10 == 6_800
    assert close(expected(FACTORY), 17) and close(50 * 0.2 + 20 * 0.5 + 10 * 0.3, 23)
    rows = [(33, 1_089, 217.8), (3, 9, 4.5), (-27, 729, 218.7)]
    for (x, p), (d, sq, w) in zip(FACTORY, rows):
        assert x - 17 == d and d * d == sq and close(p * sq, w)
    assert close(variance(FACTORY), 441) and close(spread(FACTORY), 21)
    assert 40_000 / 100_000 == 0.40 and 100_000 / 500_000 == 0.20
    assert expected([(0, 0.5), (100_000, 0.5)]) == 50_000
    # quiz, on fresh numbers
    assert 50_000 / 200_000 == 0.25 and 36_000 / 120_000 == 0.30 and 75_000 / 250_000 == 0.30
    assert expected([(0, 0.5), (120_000, 0.5)]) == 60_000
    assert close(expected([(200, 0.3), (50, 0.7)]), 95) and close(expected([(-30, 0.2), (60, 0.5), (150, 0.3)]), 69)
    assert chance(10, 40) == 0.25 and expected([(4_000, 0.25), (12_000, 0.75)]) == 10_000
    assert variance([(10, 0.5), (30, 0.5)]) == 100 and spread([(-20, 0.5), (60, 0.5)]) == 40
    machine = [(200, 0.25), (600, 0.75)]
    assert expected(machine) == 500 and variance(machine) == 30_000 and round(spread(machine), 3) == 173.205
    plan = [(30, 0.3), (10, 0.6), (-20, 0.1)]
    assert close(expected(plan), 13) and close(variance(plan), 201) and round(spread(plan), 3) == 14.177


def signed(v):
    return naira(v).replace('₦-', '−₦')


def two_stalls():
    s = Svg(700, 290, "Ada's two outcomes, 4,500 and 5,500 naira, sit close to the average of 5,000. Bola's two outcomes, a "
                      'loss of 5,000 and a gain of 15,000, sit far from the same average')

    def X(v):
        return 110 + (v + 5_000) * 500 / 20_000
    s.text(20, 28, 'What each stall makes in a day', size=15, anchor='start', weight='bold')
    s.text(X(5_000), 62, 'average for both: ₦5,000', size=14, color=RED, weight='bold')
    for y, name, bets, col in ((120, 'Ada', ADA, GREEN), (210, 'Bola', BOLA, ORANGE)):
        s.text(20, y + 5, name, size=16, anchor='start', weight='bold')
        s.line(X(-5_000), y, X(15_000), y, PALE, 3)
        s.line(X(bets[0][0]), y, X(bets[1][0]), y, col, 5)
        for (v, _), anchor, dx in zip(bets, ('end', 'start') if name == 'Ada' else ('middle', 'middle'), (6, -6)):
            s.circle(X(v), y, 9, col)
            s.text(X(v) + (dx if name == 'Ada' else 0), y + 32, signed(v), size=14, anchor=anchor, weight='bold')
    s.line(X(5_000), 72, X(5_000), 250, RED, 2.5, '8 5')
    s.text(20, 276, 'The same average. Bola can land much further from it.', size=14, anchor='start', color=GREEN,
           weight='bold')
    s.save('ecn451-two-stalls.svg', OUT)


def boom_normal_slump():
    s = Svg(700, 320, 'A boom adds 10, a normal economy adds 10 more, and a slump takes 3 away. The expected return is 17 percent')
    base, k, at = 250, 8.5, 0
    s.text(20, 28, 'What each state adds to the expected return', size=15, anchor='start', weight='bold')
    s.line(30, base, 670, base, INK, 1.8)
    for j, ((x, p), name) in enumerate(zip(FACTORY, ('boom', 'normal', 'slump'))):
        part, left = round(x * p, 6), 50 + 160 * j
        top = base - max(at, at + part) * k
        s.rect(left, top, 110, abs(part) * k, GREEN if part > 0 else RED)
        s.text(left + 55, top - 10, f'{part:+.0f}'.replace('-', '−'), size=16, weight='bold')
        s.text(left + 55, base + 22, name, size=14)
        s.text(left + 55, base + 42, f'{x} × {p}'.replace('-', '−'), size=14)
        at += part
        s.line(left + 110, base - at * k, left + 160, base - at * k, GREY, 1.5, '4 4')
    assert close(at, 17)
    s.rect(530, base - at * k, 110, at * k, BLUE)
    s.text(585, base - at * k - 10, '17%', size=18, weight='bold')
    s.text(585, base + 22, 'expected return', size=14)
    s.save('ecn451-boom-normal-slump.svg', OUT)


def factory_spread():
    s = Svg(700, 250, 'The returns minus 10, 20 and 50 percent on a line, with the mean at 17. One standard deviation each side '
                      'reaches from minus 4 to 38 percent')

    def X(v):
        return 70 + (v + 10) * 560 / 60
    lo, hi = 17 - 21, 17 + 21
    assert (lo, hi) == (-4, 38)
    s.text(20, 28, 'The three returns of the factory', size=15, anchor='start', weight='bold')
    s.rect(X(lo), 78, X(hi) - X(lo), 74, '#dbeafe')
    s.text((X(lo) + X(17)) / 2, 100, '21', size=15, color=BLUE, weight='bold')
    s.text((X(17) + X(hi)) / 2, 100, '21', size=15, color=BLUE, weight='bold')
    s.line(X(-10), 125, X(50), 125, INK, 2)
    s.line(X(17), 66, X(17), 152, RED, 2.5, '8 5')
    s.text(X(17), 58, 'mean 17%', size=14, color=RED, weight='bold')
    for x, p in FACTORY:
        s.circle(X(x), 125, 9, ORANGE)
        s.text(X(x), 176, f'{x}%'.replace('-', '−'), size=15, weight='bold')
        s.text(X(x), 196, f'chance {p}', size=14)
    s.text(20, 234, 'The blue box is one standard deviation on each side: from −4% to 38%.', size=14, anchor='start',
           color=BLUE, weight='bold')
    s.save('ecn451-factory-spread.svg', OUT)


def coin_or_cash():
    s = Svg(700, 240, 'A line of sure amounts from 0 to 100,000 naira. Someone who accepts less than the expected value of '
                      '50,000 is risk averse, someone who wants exactly 50,000 is risk neutral, and someone who wants more is a '
                      'risk lover')
    s.text(20, 28, 'The smallest sure amount you would take, in place of the coin', size=15, anchor='start', weight='bold')
    s.rect(50, 100, 300, 44, GREEN)
    s.rect(350, 100, 300, 44, ORANGE)
    s.text(200, 128, 'less than ₦50,000', size=15, color='#ffffff', weight='bold')
    s.text(500, 128, 'more than ₦50,000', size=15, color='#ffffff', weight='bold')
    s.line(350, 88, 350, 156, INK, 4)
    s.text(350, 78, 'exactly ₦50,000: risk neutral', size=15, weight='bold')
    s.text(200, 184, 'risk averse', size=17, color=GREEN, weight='bold')
    s.text(500, 184, 'risk lover', size=17, color='#b45309', weight='bold')
    for x, v in ((50, '₦0'), (350, 'expected value'), (650, '₦100,000')):
        s.text(x, 222, v, size=14)
    s.save('ecn451-coin-or-cash.svg', OUT)


def lesson_23():
    two_stalls()
    columns('ecn451-zobo-days.svg', 'Ten days of selling zobo: 4 rainy days at 2,000 naira and 6 dry days at 10,000. The dashed '
            'line shows the average, 6,800 naira a day', 'Ten days like your records: 4 rainy, 6 dry',
            [('rain', [(2_000, BLUE, '')], '2,000')] * 4 + [('dry', [(10_000, ORANGE, '')], '10,000')] * 6,
            'The dashed line is the average: ₦6,800 a day. No single day pays it.', line=6_800)
    boom_normal_slump()
    steps('ecn451-square-then-root.svg', "Ada's distance of 500 is squared to 250,000, averaged, and the square root brings back "
          "500. Bola's distance of 10,000 is squared to 100,000,000, averaged, and the square root brings back 10,000",
          'From the distance to the standard deviation',
          [('Ada', [('500', 'distance'), ('250,000', 'variance'), ('500', 'standard deviation')], ['square, average', 'square root']),
           ('Bola', [('10,000', 'distance'), ('100,000,000', 'variance'), ('10,000', 'standard deviation')],
            ['square, average', 'square root'])],
          'The square root brings you back to naira.')
    factory_spread()
    two_bars('ecn451-risk-per-100.svg', 'For every 100 naira of expected profit, the bakery has 40 naira of spread and the block '
             'factory has 20', 'Spread for every ₦100 of expected profit',
             [('Bakery: CV = 0.40', [('', 40, RED)]), ('Block factory: CV = 0.20', [('', 20, GREEN)])],
             'The block factory is bigger, but it has half the risk for its size.')
    coin_or_cash()


# ---------------- lesson 24 ----------------

# profit in thousands of naira for a big, a normal and a small crowd
POTS = {'Big pot': (90, 30, -30), 'Medium pot': (50, 40, 0), 'Small pot': (20, 20, 15)}
CROWD = (0.3, 0.5, 0.2)


def regrets(table):
    """table: {strategy: payoffs, one per state}. Returns the same shape, filled with regrets."""
    best = [max(col) for col in zip(*table.values())]
    return {k: tuple(b - v for b, v in zip(best, row)) for k, row in table.items()}


def hurwicz(row, a):
    return a * max(row) + (1 - a) * min(row)


def winner(scores, pick=max):
    """The strategy with the best score; pick=min for regrets. A tie is an error."""
    top = pick(scores.values())
    names = [k for k, v in scores.items() if close(v, top)]
    assert len(names) == 1, names
    return names[0]


def check_24():
    bets = {k: list(zip(row, CROWD)) for k, row in POTS.items()}
    third = {k: [(v, 1 / 3) for v in row] for k, row in POTS.items()}
    assert [round(expected(b), 6) for b in bets.values()] == [36, 35, 19]
    assert [round(spread(b), 2) for b in bets.values()] == [42, 18.03, 2]
    assert [round(expected(b), 2) for b in third.values()] == [30, 30, 18.33]
    assert [round(spread(b), 2) for b in third.values()][:2] == [48.99, 21.60]
    assert winner({k: min(r) for k, r in POTS.items()}) == 'Small pot'
    assert winner({k: max(r) for k, r in POTS.items()}) == 'Big pot'
    assert regrets(POTS) == {'Big pot': (0, 10, 45), 'Medium pot': (40, 0, 15), 'Small pot': (70, 20, 0)}
    assert winner({k: max(r) for k, r in regrets(POTS).items()}, min) == 'Medium pot'
    for a, scores, best in ((0.6, [42, 30, 18], 'Big pot'), (0.2, [-6, 10, 16], 'Small pot')):
        got = {k: hurwicz(r, a) for k, r in POTS.items()}
        assert [round(v, 6) for v in got.values()] == scores and winner(got) == best
    assert close(hurwicz(POTS['Big pot'], 3 / 7), hurwicz(POTS['Medium pot'], 3 / 7)) and round(3 / 7, 2) == 0.43
    assert close(hurwicz(POTS['Medium pot'], 1 / 3), hurwicz(POTS['Small pot'], 1 / 3))
    # quiz, on fresh numbers
    plant = {'Big': (40, 20, -15), 'Medium': (25, 18, 0), 'Small': (12, 10, 6)}
    assert winner({k: min(r) for k, r in plant.items()}) == 'Small' and winner({k: max(r) for k, r in plant.items()}) == 'Big'
    assert regrets(plant) == {'Big': (0, 0, 21), 'Medium': (15, 2, 6), 'Small': (28, 10, 0)}
    assert close(expected(list(zip(plant['Big'], CROWD))), 19) and close(hurwicz(plant['Big'], 0.6), 18)
    assert round((30 - 5 + 10) / 3, 2) == 11.67 and close(hurwicz((50, -20), 0.4), 8)
    assert regrets({'X': (20, 0), 'Y': (12, 10)}) == {'X': (0, 10), 'Y': (8, 0)}
    assert regrets({'A': (35, 10, -10), 'B': (20, 15, 5), 'C': (8, 8, 8)})['A'] == (0, 5, 18)


def pot_lines(name, title, heading, note, draw):
    """One line per pot on a shared naira axis. draw(s, X, y, payoffs) adds what the picture is about."""
    s = Svg(700, 350, title)

    def X(v):
        return 170 + (v + 30) * 480 / 120
    s.text(20, 28, heading, size=15, anchor='start', weight='bold')
    for v in (-30, 0, 30, 60, 90):
        s.line(X(v), 50, X(v), 282, PALE, 1)
        s.text(X(v), 302, f'{v}'.replace('-', '−'), size=14)
    for j, (pot, row) in enumerate(POTS.items()):
        y = 90 + 76 * j
        s.text(20, y + 5, pot, size=15, anchor='start', weight='bold')
        draw(s, X, y, row)
    s.text(20, 336, note, size=14, anchor='start', color=GREEN, weight='bold')
    s.save(name, OUT)


def draw_spread(s, X, y, row):
    bets = list(zip(row, CROWD))
    mu, sd = expected(bets), spread(bets)
    s.rect(X(mu - sd), y - 18, X(mu + sd) - X(mu - sd), 36, LIGHT)
    s.line(X(mu), y - 24, X(mu), y + 24, RED, 3)
    s.text(X(mu), y - 28, f'{mu:.0f}', size=14, color=RED, weight='bold')


def draw_average(s, X, y, row):
    mu = sum(row) / 3
    s.line(X(min(row)), y, X(max(row)), y, LIGHT, 4)
    for v in row:
        s.circle(X(v), y, 8, BLUE)
    s.line(X(mu), y - 20, X(mu), y + 20, RED, 3)
    s.text(X(mu), y - 24, f'{mu:.4g}', size=14, color=RED, weight='bold')


def draw_ends(s, X, y, row):
    lo, hi = min(row), max(row)
    s.line(X(lo), y, X(hi), y, PALE, 6)
    for v, col, mark, anchor, dx in ((lo, RED, 15, 'end', -14), (hi, GREEN, 90, 'start', 14)):
        s.circle(X(v), y, 9, col)
        if v == mark:
            s.circle(X(v), y, 4, '#ffffff')
        s.text(X(v) if v in (-30, 90) else X(v) + dx, y - 16 if v in (-30, 90) else y + 5, f'{v}'.replace('-', '−'), size=14,
               color=col, weight='bold', anchor='middle' if v in (-30, 90) else anchor)


def pots_regret():
    table = regrets(POTS)
    small = min(max(r) for r in table.values())
    s = Svg(700, 290, 'The regret table with the biggest regret in each row marked: 45 for the big pot, 40 for the medium pot and '
                      '70 for the small pot. The smallest of these is 40')
    s.text(20, 28, 'Regret, in thousands of naira', size=15, anchor='start', weight='bold')
    for j, head in enumerate(('big crowd', 'normal crowd', 'small crowd')):
        s.text(230 + 150 * j, 62, head, size=14)
    for i, (pot, row) in enumerate(table.items()):
        y = 74 + 58 * i
        s.text(20, y + 31, pot, size=15, anchor='start', weight='bold')
        for j, v in enumerate(row):
            big = v == max(row)
            col = (GREEN if v == small else RED) if big else '#f3f4f6'
            s.rect(160 + 150 * j, y, 140, 48, col)
            s.text(230 + 150 * j, y + 31, v, size=18, color='#ffffff' if big else INK, weight='bold')
    s.text(20, 274, 'Coloured: the biggest regret in each row. Green is the smallest of them.', size=14, anchor='start', color=GREEN,
           weight='bold')
    s.save('ecn451-pots-regret.svg', OUT)


def pots_hurwicz():
    s = Svg(700, 390, 'The score of each pot as the optimism index goes from 0 to 1. The small pot is highest for a low index, the '
                      'medium pot for a short part in the middle, and the big pot from about 0.43 upwards')
    s.text(20, 28, 'The Hurwicz score of each pot', size=15, anchor='start', weight='bold')
    p = Plot(s, 60, 320, 500, 250, (0, 1), (-30, 90))
    s.rect(p.X(0), 70, p.X(1 / 3) - p.X(0), 250, '#dcfce7')
    s.rect(p.X(1 / 3), 70, p.X(3 / 7) - p.X(1 / 3), 250, '#dbeafe')
    s.rect(p.X(3 / 7), 70, p.X(1) - p.X(3 / 7), 250, '#fef3c7')
    p.axes((0, 0.2, 0.4, 0.6, 0.8, 1), (-30, 0, 30, 60, 90), 'optimism index α (0 is Wald, 1 is maximax)', '')
    s.line(p.X(0), p.Y(0), p.X(1), p.Y(0), GREY, 1, '3 4')
    for (pot, row), col in zip(POTS.items(), (ORANGE, BLUE, GREEN)):
        s.line(p.X(0), p.Y(min(row)), p.X(1), p.Y(max(row)), col, 3)
        s.text(p.X(1) + 12, p.Y(max(row)) + 5, pot, size=14, color='#b45309' if col == ORANGE else col, anchor='start', weight='bold')
    for a, pot in ((0.2, 'Small pot'), (0.6, 'Big pot')):
        v = hurwicz(POTS[pot], a)
        p.dot(a, v, INK, 6)
        s.text(p.X(a) - 8, p.Y(v) - 12, f'{v:.0f}', size=15, weight='bold')
    s.text(20, 380, 'The colour behind shows which pot is highest.', size=14, anchor='start', color=GREEN, weight='bold')
    s.save('ecn451-pots-hurwicz.svg', OUT)


def lesson_24():
    pot_lines('ecn451-pots-spread.svg', 'The mean and one standard deviation each side for the three pots. The big pot has a mean of 36 '
              'and reaches from minus 6 to 78. The medium pot has a mean of 35 and reaches from about 17 to 53. The small pot has a '
              'mean of 19 and reaches from 17 to 21', 'Expected value (red) and spread (blue), ₦ thousand',
              'Big and medium have nearly the same average, but not the same spread.', draw_spread)
    pot_lines('ecn451-pots-laplace.svg', "The three payoffs of each pot on a line, with the average marked. The big pot and the medium "
              "pot both average 30, but the big pot's payoffs are much further apart. The small pot averages 18.33",
              'Payoffs (blue) and their plain average (red), ₦ thousand', 'A tie at 30. The medium pot has less spread.', draw_average)
    pot_lines('ecn451-pots-worst-best.svg', 'Each pot drawn from its worst payoff to its best: big from minus 30 to 90, medium from 0 to '
              '50, small from 15 to 20. The small pot has the highest worst payoff, and the big pot has the highest best payoff',
              'Worst payoff (red) and best payoff (green), ₦ thousand', 'White centre: the highest worst (small pot) and the highest best '
              '(big pot).', draw_ends)
    pots_regret()
    pots_hurwicz()


if __name__ == '__main__':
    check_01()
    check_04()
    check_05()
    check_06()
    check_07()
    check_08()
    check_09()
    check_11()
    check_12()
    check_13()
    check_14()
    check_15()
    check_16()
    check_17()
    check_18()
    check_19()
    check_22()
    check_23()
    check_24()
    for f in (two_questions, scarcity, generator_cash_flow, seven_steps, three_year_cost, flip, bridges, make_or_buy):
        f()
    lesson_04()
    lesson_05()
    lesson_06()
    lesson_07()
    lesson_08()
    lesson_09()
    lesson_11()
    lesson_12()
    lesson_13()
    lesson_14()
    lesson_15()
    lesson_16()
    lesson_17()
    lesson_18()
    lesson_19()
    lesson_22()
    lesson_23()
    lesson_24()
    print('ecn451: numbers checked, 134 pictures drawn')
