"""Draw the pictures for the topics added to the ECN 451 lessons on 2026-12-24, and check their numbers.

    python3 scripts/diagrams/ecn451_gaps.py      # run from the vault root

Topics: explicit and implicit cost (lesson 02), revenue- and cost-dominated cash flow diagrams (04), accounting rate of
return (18), internal and external economies of scale (20), profitability index (36). Lesson 04 also uses
ecn451-m2-two-diagrams.svg, drawn by ecn451_mocks.py. Output: engineering-economics/images/ecn451-*.svg.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from engineering_economics_ecn451 import OUT, naira, syd, two_bars  # noqa: E402
from maths_sweep import BLUE, GREEN, GREY, ORANGE, RED, arrow  # noqa: E402
from svgkit import FONT, INK, Svg, save_dot  # noqa: E402
from systems_simulation import Plot  # noqa: E402

LESSONS = {'02': '02-cost-concepts-1', '04': '04-time-value-of-money-1', '18': '18-depreciation-4',
           '20': '20-cost-estimation-2', '36': '36-capital-budgeting-2'}


def arr(cost, scrap, incomes, dep, rate):
    """(profit after tax of each year, ARR on the average investment, ARR on the first cost)"""
    after = [(i - d) * (1 - rate) for i, d in zip(incomes, dep)]
    avg = sum(after) / len(after)
    return after, 100 * avg / ((cost + scrap) / 2), 100 * avg / cost


def pa(i, n):
    return round((1 - (1 + i) ** -n) / i, 4)


# ================================================================ checks

def check():
    text = {}
    for k, name in LESSONS.items():
        with open(f'engineering-economics/{name}.md') as f:
            text[k] = f.read()

    def has(k, *bits):
        for b in bits:
            assert b in text[k], (k, b)

    # 02: the tailor, then the fish farm
    assert 400_000 - 50_000 - 80_000 == 270_000 and 270_000 - 150_000 == 120_000
    assert 900_000 - 500_000 - (150_000 + 100_000) == 150_000
    has('02', '**₦270,000**', '**₦120,000**', 'answer="150000"')

    # 18: the van, the grinding machine, two quiz questions
    after, avg, first = arr(5_000_000, 1_000_000, [1_800_000] * 4, [1_000_000] * 4, 0.30)
    assert [round(a) for a in after] == [560_000] * 4 and (f'{avg:.2f}', f'{first:.1f}') == ('18.67', '11.2')
    dep = syd(900_000, 180_000, 3)
    assert [round(d) for d in dep] == [360_000, 240_000, 120_000]
    after, avg, _ = arr(900_000, 180_000, [300_000, 400_000, 500_000], dep, 0.30)
    assert [round(a) for a in after] == [-42_000, 112_000, 266_000] and round(sum(after)) == 336_000 and f'{avg:.2f}' == '20.74'
    assert round((160_000 - 60_000) * 0.3 + 380_000 * 0.3) == 144_000          # loss used in year 2: the same tax
    assert round(arr(800_000, 200_000, [350_000] * 3, [200_000] * 3, 0.40)[1], 6) == 18
    assert f'{arr(600_000, 0, [320_000, 330_000, 340_000], syd(600_000, 0, 3), 0.30)[1]:.2f}' == '30.33'
    has('18', '18.67', '11.2%', '20.74', '−42,000 | 112,000 | 266,000 | **336,000**', 'answer="18"', 'answer="30.33"')

    # 36: the cold room, the car wash, 10 million to share, two quiz questions
    assert (pa(0.10, 5), round(1.1 ** -5, 4), pa(0.12, 4), pa(0.10, 4)) == (3.7908, 0.6209, 3.0373, 3.1699)
    pv = 600_000 * 3.7908 + 300_000 * 0.6209
    assert round(pv) == 2_460_750 and f'{pv / 2e6:.2f}' == '1.23' and round(pv - 2e6) == 460_750
    assert round(250_000 * 3.0373) == 759_325 and f'{759_325 / 900_000:.2f}' == '0.84'
    ab = {'A': (10, 13), 'B': (6, 8.4), 'C': (4, 5.4)}
    assert {k: round(p / c, 2) for k, (c, p) in ab.items()} == {'A': 1.3, 'B': 1.4, 'C': 1.35}
    assert round(8.4 - 6 + 5.4 - 4, 6) == 3.8 > 13 - 10
    assert f'{120_000 * 3.1699 / 400_000:.2f}' == '0.95' and round(120_000 * 3.1699) == 380_388
    assert round(4.2 - 3 + 4.05 - 3, 6) == 2.25 > round(7.8 - 6, 6) == 1.8
    has('36', '2{,}460{,}750', '1.23', '759{,}325', '0.84', '₦3.8 million', '380,388', '₦2.25 million')


# ================================================================ pictures

def two_profits():
    paid = ('explicit', 130_000, GREY)
    two_bars('ecn451-two-profits.svg', "The tailor's 400,000 naira of sales, twice. Accounting profit: 130,000 of explicit cost and "
             '270,000 of profit. Economic profit: 130,000 of explicit cost, 150,000 of implicit cost and 120,000 of profit',
             "The tailor's sales for one month",
             [('Accounting profit: take off explicit costs only', [paid, ('profit 270,000', 270_000, GREEN)]),
              ('Economic profit: take off implicit costs too',
               [paid, ('implicit 150,000', 150_000, ORANGE), ('profit 120,000', 120_000, GREEN)])],
             'Explicit cost: rent 50,000 + assistant 80,000 = 130,000')


def barber_school():
    s = Svg(760, 330, 'The barber: 600,000 naira down at 0, then 250,000 up in each of years 1 to 4. The school: 600,000 down at 0, '
                      '50,000 down in each of years 1 to 4, and 100,000 up in year 4')
    k, base = 130 / 600_000, 140
    for left, head, sub, flows in (
            (30, 'The barber: revenue-dominated', 'money comes in every year', [(0, -600_000)] + [(y, 250_000) for y in range(1, 5)]),
            (410, 'The school: cost-dominated', 'the only money in is the sale',
             [(0, -600_000)] + [(y, -50_000) for y in range(1, 5)] + [(4, 100_000)])):
        s.text(left + 160, 26, head, size=15, weight='bold')
        s.text(left + 160, 46, sub, size=13)
        s.line(left, base, left + 325, base, INK, 2)
        for y in range(5):
            x = left + 25 + 68 * y
            s.line(x, base - 5, x, base + 5, INK, 2)
            s.text(x - 8, base + (18 if flows[1][1] > 0 and y else -8), y, size=13, anchor='end', weight='bold')
        for y, v in flows:
            x, tip, col = left + 25 + 68 * y, base - k * v, GREEN if v > 0 else RED
            arrow(s, x, base, x, tip, col, 3)
            s.text(x, tip + (-8 if v > 0 else 20), naira(abs(v)), size=13, color=col, weight='bold')
    s.line(380, 60, 380, 295, '#d1d5db')
    s.text(380, 318, 'up = money in, down = money out', size=13)
    s.save('ecn451-barber-school.svg', OUT)


def average_investment():
    s = Svg(640, 360, 'The value of the van falls in a straight line from 5,000,000 naira to 1,000,000 naira over 4 years. The middle '
                      'is 3,000,000 naira, the average investment')
    p = Plot(s, 100, 40, 480, 250, 0, 4, 0, 5_000_000)
    p.axes(range(5), range(0, 5_000_001, 1_000_000), 'year', '', yfmt=lambda v: f'{v:,}')
    p.curve([(0, 5_000_000), (4, 1_000_000)], BLUE, width=3)
    p.curve([(0, 3_000_000), (4, 3_000_000)], RED, dash='7 5')
    for y, v in ((0, 5_000_000), (4, 1_000_000)):
        p.dot(y, v, BLUE, 6)
    p.dot(2, 3_000_000, RED, 7)
    x, y = p.P(0, 5_000_000)
    s.text(x + 14, y + 2, 'cost', size=14, color=BLUE, weight='bold', anchor='start')
    x, y = p.P(4, 1_000_000)
    s.text(x - 12, y + 18, 'scrap value', size=14, color=BLUE, weight='bold', anchor='end')
    x, y = p.P(2, 3_000_000)
    s.text(x + 14, y - 12, 'average investment: ₦3,000,000', size=14, color=RED, weight='bold', anchor='start')
    s.save('ecn451-average-investment.svg', OUT)


def van_arr():
    two_bars('ecn451-van-arr.svg', 'The average profit of 560,000 naira a year beside the average investment of 3,000,000 naira',
             'The van', [('Average profit in a year', [('', 560_000, GREEN)]), ('Average investment', [('', 3_000_000, BLUE)])],
             'The profit is 18.67% of the investment')


def grinder_arr():
    two_bars('ecn451-grinder-arr.svg', 'The total income of 1,200,000 naira over 3 years: 720,000 is depreciation, 144,000 is tax and '
             '336,000 is profit after tax', 'The grinding machine, all 3 years together',
             [('Income before depreciation and tax', [('depreciation 720,000', 720_000, GREY), ('tax', 144_000, RED),
                                                      ('profit 336,000', 336_000, GREEN)])],
             'Tax is 144,000. Average profit = 336,000 ÷ 3 = 112,000 a year')


def internal_external():
    save_dot(f'''digraph {{ bgcolor="white"; pad=0.25; rankdir=TB; nodesep=0.5; ranksep=0.35;
        node [fontname="{FONT}", fontsize=14, shape=box, style="rounded,filled", color="{INK}", penwidth=1.2, width=3.6];
        edge [color="{INK}"];
        a1 [label=<<b>INTERNAL</b><br/>one cement firm grows>, fillcolor="#dbeafe"];
        a2 [label="it buys in bulk, and spreads\\none kiln over more bags", fillcolor="#f3f4f6"];
        a3 [label=<<b>only that firm</b><br/>has a lower unit cost>, fillcolor="#d1fae5"];
        b1 [label=<<b>EXTERNAL</b><br/>many computer shops<br/>gather in one area>, fillcolor="#fef3c7"];
        b2 [label="suppliers, repairers and\\ntrained workers come to them", fillcolor="#f3f4f6"];
        b3 [label=<<b>every shop there</b><br/>has a lower unit cost>, fillcolor="#d1fae5"];
        a1 -> a2 -> a3; b1 -> b2 -> b3; }}''', 'ecn451-internal-external.svg',
             "Internal: one cement firm grows, buys in bulk and spreads one kiln over more bags, and only that firm's unit cost falls. "
             'External: many computer shops gather in one area, suppliers, repairers and trained workers come, and every '
             "shop's unit cost falls", OUT)


def cold_room_pi():
    two_bars('ecn451-cold-room-pi.svg', 'The cold room costs 2,000,000 naira. What it brings in is worth 2,460,750 naira today: '
             '2,274,480 from the five years and 186,270 from the sale', "The cold room, in today's money",
             [('Investment', [('', 2_000_000, RED)]),
              ('Money it brings in', [('five years: 2,274,480', 2_274_480, GREEN), ('', 186_270, BLUE)])],
             'Blue is the sale: 186,270. PI = 2,460,750 ÷ 2,000,000 = 1.23')


def car_wash_pi():
    two_bars('ecn451-car-wash-pi.svg', 'The car wash costs 900,000 naira. The 1,000,000 naira it brings in over 4 years is worth only '
             '759,325 naira today', 'The car wash',
             [('Investment', [('', 900_000, RED)]), ('Money in, just added up', [('', 1_000_000, GREY)]),
              ("Money in, in today's money", [('', 759_325, GREEN)])], 'PI = 759,325 ÷ 900,000 = 0.84, below 1')


def share_ten_million():
    two_bars('ecn451-share-ten-million.svg', 'What 10 million naira earns. Project A: an NPV of 3 million. Projects B and C together: 2.4 '
             'million and 1.4 million, 3.8 million in all', 'The NPV you get from ₦10 million',
             [('Project A alone', [('A', 3_000_000, GREY)]),
              ('Projects B and C', [('B: 2,400,000', 2_400_000, GREEN), ('C: 1,400,000', 1_400_000, BLUE)])],
             'B and C have the highest PIs: 1.40 and 1.35, against 1.30')


if __name__ == '__main__':
    check()
    pictures = (two_profits, barber_school, average_investment, van_arr, grinder_arr, internal_external, cold_room_pi,
                car_wash_pi, share_ten_million)
    for draw in pictures:
        draw()
    print(f'ecn451 gaps: numbers checked, {len(pictures)} pictures drawn')
