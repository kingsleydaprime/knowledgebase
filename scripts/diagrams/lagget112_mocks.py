"""Check every number and mark in the three LAG-GET 112 mock exams, then draw their pictures.

    python3 scripts/diagrams/lagget112_mocks.py          # check with Python, and draw
    python3 scripts/diagrams/lagget112_mocks.py --calc   # also run the Excel answers in LibreOffice Calc

Run from the vault root. Papers: unilag-ccmas-systems-engineering/100l/lag-get-112-mock-exam-1.md to -3.md. Each answer
is worked out here on its own, then looked for in the solution. Output: mathematics/images/lag112-*.svg.
"""
import math
import os
import re
import statistics as st
import sys
from fractions import Fraction as F
from itertools import combinations, permutations, product

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from excel_basics import BLUE, GREEN, GREY, ORANGE, binom, phi, scatter, stem_leaf, verify  # noqa: E402
from svgkit import GRID, TRUE, Svg  # noqa: E402

OUT = 'mathematics/images'
FOUND = 0
# the nine topics on the course page, by the lesson each paper must send you back to
TOPICS = ('06-combinatorics', '03-probability/01-probability', '03-bayes-theorem', '01-distributions', '01-inference',
          '01-descriptive-statistics', 'reduction-pca', 'excel/0')


def paper(n):
    return open(f'unilag-ccmas-systems-engineering/100l/lag-get-112-mock-exam-{n}.md').read()


def parts(t):
    """{'1a': text of Question 1 (a), ...}"""
    out = {}
    for q, body in re.findall(r'^## Question (\d)\n(.*?)(?=^## )', t, re.M | re.S):
        for p in re.split(r'^### ', body, flags=re.M)[1:]:
            out[q + p[1]] = p
    return out


def has(p, *texts):
    global FOUND
    clean = lambda x: re.sub(r'\\mathbf|[{}*$\s]', '', x.replace('}{', '|'))  # noqa: E731
    for x in texts:
        s, sol = clean(str(x)), clean(p.split('<details>')[1])
        assert re.search(rf'(?<![\d.]){re.escape(s)}(?!\d)' if s[0].isdigit() else re.escape(s), sol), (p[:40], x)
        FOUND += 1


def check_shape(n):
    t = paper(n)
    totals = {}
    for k, p in parts(t).items():
        m = int(re.search(r'marks="(\d+)"', p).group(1))
        asked, solved = p.split('<details>')
        assert f'({m} marks)' in asked, (n, k)
        got = sum(int(v) for v in re.findall(r'\((\d+) marks?\)', solved))
        assert got == m, (n, k, 'adds to', got, 'not', m)
        totals[k[0]] = totals.get(k[0], 0) + m
    assert totals == {str(q): 15 for q in range(1, 7)}, (n, totals)
    for topic in TOPICS:
        assert topic in t, (n, topic)


def d4(x):
    return f'{float(x) + 1e-12:.4f}'


def moments(dist):
    m = sum(x * p for x, p in dist.items())
    return m, sum(x * x * p for x, p in dist.items()) - m * m


STEM = [34, 41, 47, 52, 38, 45, 56, 63, 41, 50, 49, 58, 36, 44, 61]
HIST = [(0, 10, 5), (10, 20, 12), (20, 40, 16), (40, 50, 7)]
CARS = [(1, 12), (2, 10), (4, 8), (5, 7), (7, 4), (9, 3)]


def mock1():
    p = parts(paper(1))
    ways = [''.join(w) for w in permutations('LAGOS')]
    has(p['1a'], len(ways), sum(w[0] in 'AO' for w in ways))
    people = ['m'] * 6 + ['w'] * 5
    teams = list(combinations(range(11), 4))
    good = sum(sum(people[i] == 'w' for i in c) == 2 for c in teams)
    assert (good, len(teams), F(good, len(teams))) == (150, 330, F(5, 11))
    has(p['1b'], 150, 330, d4(5 / 11))
    a, b, ab = F(1, 2), F(2, 5), F(1, 5)
    assert (a + b - ab, ab / b, ab == a * b) == (F(7, 10), a, True)
    has(p['1c'], '0.7', '0.5')
    la, lb = F(6, 10) * F(2, 100), F(4, 10) * F(5, 100)
    assert float(la + lb) == 0.032 and float(lb / (la + lb)) == 0.625 and (1000 * la, 1000 * lb) == (12, 20)
    has(p['2b'], '0.032', '0.625')
    dist = {0: F(1, 10), 1: F(3, 10), 2: F(4, 10), 3: F(2, 10)}
    m, v = moments(dist)
    assert sum(dist.values()) == 1 and (m, v) == (F(17, 10), F(81, 100))
    has(p['3a'], '0.4', '0.6')
    has(p['3b'], '1.7')
    has(p['3c'], '0.81', '0.9')
    has(p['4a'], d4(binom(2, 5, .2)), d4(1 - .8 ** 5))
    assert round(9 * 0.0498 / 2, 4) == 0.2241 and d4(math.exp(-3) * 4.5) == '0.2240'
    has(p['4c'], d4(phi(1.5)), '0.6826')
    assert abs((2 * 0.8413 - 1) - 0.6826) < 1e-9
    s = sorted(STEM)
    assert (len(s), s[7], st.median(s), st.multimode(s)) == (15, 47, 47, [41])
    pay = [60, 65, 70, 75, 80, 90, 400]
    assert (sum(pay), st.mean(pay), st.median(pay)) == (840, 120, 75)
    assert 6 / math.sqrt(36) == 1
    has(p['5c'], d4(1 - 0.9772), d4(1 - phi(2)))
    assert [4 + 2, 4 - 2] == [6, 2] and F(6, 8) == F(3, 4)
    has(p['6a'], r'75\%')
    cost = [2500 * 4, 1200 * 10, 800 * 5, 4000 * 3]
    has(p['6b'], sum(cost), '=D2*$F$1', '=B2*C2')
    assert sum(c > 10000 for c in cost) == 2


def mock2():
    p = parts(paper(2))
    has(p['1a'], f'{26 ** 3 * 1000:,}', f'{math.perm(26, 3) * math.perm(10, 3):,}')
    lines = [w for w in permutations('ABCDE')]
    near = sum(abs(w.index('A') - w.index('B')) == 1 for w in lines)
    has(p['1b'], near, len(lines) - near)
    rolls = list(product(range(1, 7), repeat=2))
    assert [F(sum(f(r) for r in rolls), 36) for f in (lambda r: sum(r) == 7, lambda r: 6 in r, lambda r: sum(r) >= 10)] == [F(1, 6), F(11, 36), F(1, 6)]
    pos = .95 * .01 + .1 * .99
    has(p['2a'], d4(pos), d4(.0095 / pos))
    has(p['2b'], '990', '1,085')
    q = round(.0095 / pos, 4)
    has(p['2c'], f'{.95 * q / (.95 * q + .1 * (1 - q)):.3f}')
    m, v = moments({600: F(1, 6), 300: F(1, 6), -150: F(4, 6)})
    assert (m, v) == (50, 87500)
    has(p['3a'], f'{math.sqrt(v):.2f}')
    assert F(1, 2) * 2 * 1 == 1 and F(1, 2) * F(1, 2) == F(1, 4)
    has(p['4a'], d4(.75 ** 2 * .25))
    e2 = 0.1353
    has(p['4b'], d4(2 * e2), d4(1 - 3 * e2))
    assert abs((1 - 3 * math.exp(-2)) - (1 - binom(0, 200, .01) - binom(1, 200, .01))) < 0.003
    assert sum(f for *_, f in HIST) == 40 and [f / (b - a) for a, b, f in HIST] == [.5, 1.2, .8, .7]
    has(p['5b'], sum(f * (a + b) // 2 for a, b, f in HIST), '25')
    assert sum(f * (a + b) / 2 for a, b, f in HIST) / 40 == 25
    assert 4000 / math.sqrt(64) == 500 and 4000 / math.sqrt(256) == 250
    X, Y = [1, 2, 3], [1, 3, 2]
    assert (st.variance(X), st.variance(Y), st.covariance(X, Y)) == (1, 1, 0.5)
    xs = [6, 9, 15, 9, 11]
    assert (sum(xs) / 5, st.median(xs), sum(x > 9 for x in xs), xs[0] + xs[1] * 2) == (10, 9, 2, 24)
    has(p['6b'], '=A3*$A$5', '24')


def mock3():
    p = parts(paper(3))
    nums = list(permutations('123456', 4))
    has(p['1a'], len(nums), sum(int(n[-1]) % 2 == 0 for n in nums))
    assert 40 - (25 + 18 - 8) == 5
    draws = list(permutations('RRRRRBBB', 2))
    assert F(sum(d == ('R', 'R') for d in draws), len(draws)) == F(5, 14)
    assert F(sum(d[0] != d[1] for d in draws), len(draws)) == F(15, 28)
    has(p['1c'], '0.357', '0.536')
    bad = [.5 * .01, .3 * .02, .2 * .05]
    has(p['2a'], *[f'{b / sum(bad):.3f}' for b in bad])
    assert F(45, 50) == F(45, 60) * F(60, 200) / F(50, 200) == F(9, 10)
    heads = {k: F(math.comb(3, k), 8) for k in range(4)}
    assert moments(heads) == (F(3, 2), F(3, 4))
    a = 0.3487 + 0.3874
    assert d4(.9 ** 10) == '0.3487' and d4(.9 ** 9) == '0.3874'
    has(p['4a'], d4(a), d4(binom(0, 10, .1) + binom(1, 10, .1)))
    has(p['4b'], d4(1 - phi(1.5)), '33.4', '84')
    assert d4(1 - phi((84 - 60) / 12)) == '0.0228' and abs(500 * .0668 - 33.4) < 1e-9
    assert abs(1.2 / 6 - 0.2) < 1e-12 and abs((49.7 - 50) / 0.2 + 1.5) < 1e-9
    has(p['5c'], d4(phi(-1.5)))
    assert [round(100 * s / 10) for s in (5, 8, 9.5, 10)] == [50, 80, 95, 100]
    has(p['6b'], f'{4 / math.sqrt(2):.3f}')
    has(p['6c'], math.comb(12, 3), d4(sum(binom(k, 10, 1 / 6) for k in range(3))), d4(1 - phi(1.5)))


def calc_answers():
    d = {'A1': 6, 'A2': 9, 'A3': 15, 'A4': 9, 'A5': 11, 'D2': 10000, 'D3': 12000, 'D4': 4000, 'D5': 12000}
    n = verify([('=SUM(A1:A5)/5', 10), ('=MEDIAN(A1:A5)', 9), ('=COUNTIF(A1:A5,">9")', 2), ('=IF(A3>=15,"Big","Small")', 'Big'),
                ('=A1+A2*2', 24), ('=SUM(D2:D5)', 38000), ('=COUNTIF(D2:D5,">10000")', 2), ('=COMBIN(12,3)', 220),
                ('=BINOM.DIST(2,10,1/6,TRUE)', 0.77523), ('=1-NORM.DIST(78,60,12,TRUE)', 0.06681)], d)
    print(f'LibreOffice Calc agrees with all {n} formulas')


# ------------------------------------------------------------------ pictures
def bell(s, left, top, w, h, mu, sd, fills, ticks):
    """fills: (from, to, colour) stretches to shade."""
    X = lambda x: left + (x - mu + 3.6 * sd) / (7.2 * sd) * w  # noqa: E731
    Y = lambda x: top + h - math.exp(-((x - mu) / sd) ** 2 / 2) * h * 0.94  # noqa: E731
    lo, hi = mu - 3.6 * sd, mu + 3.6 * sd
    for a, b, col in fills:
        a, b = max(a, lo), min(b, hi)
        pts = [a + (b - a) * k / 80 for k in range(81)]
        s.add(f'<path d="M {X(a):.1f} {top + h} ' + ' '.join(f'L {X(x):.1f} {Y(x):.1f}' for x in pts)
              + f' L {X(b):.1f} {top + h} Z" fill="{col}" fill-opacity="0.45"/>')
    pts = [lo + (hi - lo) * k / 150 for k in range(151)]
    s.path('M ' + ' L '.join(f'{X(x):.1f} {Y(x):.1f}' for x in pts), BLUE, width=2.4)
    s.line(left, top + h, left + w, top + h, width=1.4)
    for v in ticks:
        s.line(X(v), top + h, X(v), top + h + 5)
        s.text(X(v), top + h + 19, v, size=12.5)
    return X


def draw():
    s = Svg(600, 290, 'Which machine made the leaking bottle?')
    for y, m, pm, leak in ((80, 'A', 0.6, 0.02), (210, 'B', 0.4, 0.05)):
        s.line(40, 145, 180, y, width=2)
        s.text(100, y + (12 if m == 'A' else -2), pm, size=13.5, color=BLUE, weight='700')
        s.circle(196, y, 16, '#dbeafe', BLUE)
        s.text(196, y + 5, m, size=14, weight='700')
        for dy, lab, p, col in ((-34, 'leaks', leak, TRUE), (34, 'fine', 1 - leak, GREEN)):
            s.line(212, y, 360, y + dy, width=2)
            s.text(286, y + dy * 0.5 + (-9 if dy < 0 else 18), f'{p:.2f}', size=13.5, color=BLUE, weight='700')
            s.text(370, y + dy + 5, lab, size=14, anchor='start', color=col, weight='600')
            s.text(430, y + dy + 5, f'{pm} × {p:.2f} = {pm * p:.3f}', size=14, anchor='start')
    s.circle(40, 145, 4, '#1f2933')
    s.save('lag112-m1-tree.svg', OUT)

    s = Svg(760, 250, 'Bags of rice')
    for x, fill, ticks, lab in ((25, [(0, 53, '#60a5fa')], (46, 50, 53), 'below 53 kg: 0.9332'),
                                (405, [(48, 52, '#34d399')], (48, 50, 52), 'between 48 and 52 kg: 0.6826')):
        s.text(x + 165, 24, lab, size=14, weight='700')
        bell(s, x, 40, 330, 170, 50, 2, fill, ticks)
    s.save('lag112-m1-normal.svg', OUT)

    s = Svg(330, 200, 'Stem-and-leaf plot of 15 scores')
    stem_leaf(s, 15, 28, STEM, 'Key: 4 | 7 means 47. Circled: the median', hi=[8])
    s.save('lag112-m1-stem.svg', OUT)

    s = Svg(420, 400, 'Two principal components')
    r2 = math.sqrt(2)
    P = lambda a, b: (210 + 30 * (a + b) / r2, 200 - 30 * (a - b) / r2)  # noqa: E731
    for k in range(60):                                     # an even spread with variances 6 and 2 along the two directions
        r, t = math.sqrt((k + 0.5) / 60) * 2, k * 2.399963
        s.circle(*P(r * math.cos(t) * math.sqrt(6), r * math.sin(t) * r2), 4, '#93c5fd')
    s.line(15, 200, 405, 200, color=GREY)
    s.line(210, 15, 210, 385, color=GREY)
    for (a, b), col, lab, dx, dy in (((2 * math.sqrt(6), 0), ORANGE, 'PC 1: 6', -8, -12), ((0, -2 * r2), GREEN, 'PC 2: 2', -14, -10)):
        x, y = P(a, b)
        s.line(210, 200, x, y, color=col, width=3.5)
        s.circle(x, y, 6, col)
        s.text(x + dx, y + dy, lab, size=14.5, color=col, weight='700')
    s.save('lag112-m1-pca.svg', OUT)

    s = Svg(400, 390, 'The totals of two dice')
    s.text(222, 20, 'second die', size=13, color=GREY)
    s.text(8, 32, 'first', size=13, color=GREY, anchor='start')
    s.text(8, 47, 'die', size=13, color=GREY, anchor='start')
    for i in range(6):
        s.text(77 + 50 * i, 42, i + 1, size=14, weight='700')
        s.text(42, 78 + 50 * i, i + 1, size=14, weight='700')
        for j in range(6):
            t = i + j + 2
            col = ORANGE if t == 7 else GREEN if t >= 10 else '#ffffff'
            s.rect(54 + 50 * j, 50 + 50 * i, 46, 46, col, stroke=GRID, opacity=0.35 if col != '#ffffff' else 1)
            s.text(77 + 50 * j, 78 + 50 * i, t, size=15, weight='700' if col != '#ffffff' else 'normal')
    s.text(60, 374, 'orange: total 7', size=13, color=ORANGE, anchor='start', weight='700')
    s.text(200, 374, 'green: total 10 or more', size=13, color=GREEN, anchor='start', weight='700')
    s.save('lag112-m2-dice.svg', OUT)

    s = Svg(430, 280, 'The density f(x) = x/2')
    s.add('<path d="M 60 230 L 220 230 L 220 140 Z" fill="#93c5fd" fill-opacity="0.8"/>')
    s.line(40, 230, 410, 230, width=1.5)
    s.line(60, 30, 60, 245, width=1.5)
    s.line(60, 230, 380, 50, color=BLUE, width=2.6)
    s.line(380, 50, 380, 230, color=BLUE, width=2, dash='6 5')
    s.line(60, 50, 380, 50, color=GRID, dash='4 4')
    s.line(60, 140, 220, 140, color=GRID, dash='4 4')
    for x, v in ((60, 0), (220, 1), (380, 2)):
        s.text(x, 250, v, size=13)
    s.text(50, 54, '1', size=13, anchor='end')
    s.text(50, 144, '0.5', size=13, anchor='end')
    s.text(175, 218, 'area 0.25', size=13, weight='700')
    s.text(220, 271, 'x (hours)', size=13)
    s.text(250, 105, 'f(x) = x/2', size=14, color=BLUE, weight='700', anchor='end')
    s.save('lag112-m2-density.svg', OUT)

    s = Svg(460, 310, 'Histogram of ages, by frequency density')
    X, Y = lambda v: 60 + v * 7.5, lambda v: 255 - v * 160  # noqa: E731
    for v in (0.2, 0.4, 0.6, 0.8, 1.0, 1.2):
        s.line(60, Y(v), 440, Y(v), color=GRID, width=0.8)
        s.text(52, Y(v) + 4, v, size=12, color=GREY, anchor='end')
    for a, b, f in HIST:
        d = f / (b - a)
        s.rect(X(a), Y(d), X(b) - X(a), 255 - Y(d), ORANGE if a == 10 else '#93c5fd', stroke='#1f2933', width=1.5, opacity=0.75)
        s.text((X(a) + X(b)) / 2, Y(d) - 7, d, size=13, weight='700')
    s.line(60, 255, 445, 255, width=1.5)
    s.line(60, 35, 60, 255, width=1.5)
    for v in (0, 10, 20, 40, 50):
        s.text(X(v), 273, v, size=12.5)
    s.text(250, 298, 'Age (years)', size=13, weight='600')
    s.text(20, 22, 'Frequency density', size=13, anchor='start', weight='600')
    s.save('lag112-m2-hist.svg', OUT)

    s = Svg(400, 290, 'Heads in three throws')
    for k, n in enumerate((1, 3, 3, 1)):
        s.rect(75 + 80 * k, 240 - 62 * n, 44, 62 * n, BLUE, opacity=0.75)
        s.text(97 + 80 * k, 232 - 62 * n, f'{n}/8', size=14, weight='700')
        s.text(97 + 80 * k, 259, k, size=14)
    s.line(50, 240, 385, 240, width=1.5)
    s.line(50, 30, 50, 240, width=1.5)
    s.text(217, 282, 'Number of heads', size=13, weight='600')
    s.text(14, 20, 'Probability', size=13, anchor='start', weight='600')
    s.save('lag112-m3-heads.svg', OUT)

    s = Svg(520, 270, 'Exam scores, mean 60 and standard deviation 12')
    X = bell(s, 25, 25, 470, 200, 60, 12, [(78, 200, '#fbbf24'), (84, 200, '#dc2626')], (36, 48, 60, 78, 84))
    s.line(X(80), 200, X(82), 128, color=GREY)
    s.text(X(76), 118, 'above 78: 0.0668', size=13, anchor='start', weight='700', color='#92400e')
    s.line(X(87), 220, X(90), 178, color=GREY)
    s.text(X(85), 168, 'above 84: 0.0228', size=13, anchor='start', weight='700', color=TRUE)
    s.save('lag112-m3-normal.svg', OUT)
    scatter('lag112-m3-scatter.svg', 'Price against age of six cars', CARS, 'Age (years)', '₦ million', (0, 10, 1), (0, 14, 2))


if __name__ == '__main__':
    for n in (1, 2, 3):
        check_shape(n)
    mock1()
    mock2()
    mock3()
    if '--calc' in sys.argv:
        calc_answers()
    draw()
    print(f'LAG-GET 112 mocks: marks add up, {FOUND} answers found, every topic in every paper')
