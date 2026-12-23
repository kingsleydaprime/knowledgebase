"""Draw the pictures added when the ECN 451 lessons were rewritten in simple words, and
check every number their worked steps and quizzes print.

    python3 scripts/diagrams/engineering_economics_ecn451.py      # run from the vault root

Lessons so far: 01 (2026-12-23). Output: engineering-economics/images/ecn451-*.svg.
The older pictures of these lessons are in engineering_economics.py and engineering_economics_sweep.py.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from svgkit import FONT, INK, Svg, save_dot  # noqa: E402
from maths_sweep import BLUE, GREEN, GREY, ORANGE, RED, Plot, arrow  # noqa: E402

OUT = os.path.join('engineering-economics', 'images')
PALE = '#d1d5db'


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


if __name__ == '__main__':
    check_01()
    for f in (two_questions, scarcity, generator_cash_flow, seven_steps, three_year_cost, flip, bridges, make_or_buy):
        f()
    print('ecn451: numbers checked, 8 pictures drawn')
