"""Check every number and mark in the three GEG 115 mock exams, then draw their pictures.

    python3 scripts/diagrams/geg115_mocks.py

Run from the vault root. Papers: old-unilag-systems-engineering/100l/geg-115-mock-exam-1.md to -3.md. Every answer is
worked out here on its own, then looked for in the solution. Output: mathematics/images/geg115-*.svg.
"""
import os
import sys
from fractions import Fraction as F
from itertools import combinations, product

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ssg141_mocks as base  # noqa: E402
from calculus_100 import BLUE, E, GREEN, INK, ORANGE, OUT, Plot, area, exp, ln, near, sqrt  # noqa: E402
from series_100 import bars, divide, dots, fact, feed, interval, level, limit, mult, partial, radius, rising  # noqa: E402
from ssg141_mocks import has  # noqa: E402
from svgkit import Svg  # noqa: E402

LESSONS = ('04-sets/01-sets', '02-discrete-math/02-logic', '04-logic/01-gates', '04-logic/02-boolean', '04-sets-relations', '05-induction',
           '01-sequences-and-convergence-1', '02-sequences-and-convergence-2', 'convergence-tests-1', 'convergence-tests-2', '05-power', '06-power', 'Cauchy',
           'monotone convergence')


def paper(n):
    return base.paper(n, 'geg-115', LESSONS if n > 1 else LESSONS[:-1])


def table(f, k):
    return [bool(f(*v)) for v in product((1, 0), repeat=k)]


def rows(p, k, col):
    """One column of a printed truth table, as booleans."""
    lines = [r.strip('| \n').replace('*', '').split('|') for r in p.split('\n') if r.startswith('|')][2:]
    assert len(lines) == 2 ** k, len(lines)
    return [r[col].strip() in ('T', '1') for r in lines]


def three(a, b, c, ab, ac, bc, abc):
    """The regions of three sets: a, b, c only; ab, ac, bc only; all."""
    return (a - ab - ac + abc, b - ab - bc + abc, c - ac - bc + abc, ab - abc, ac - abc, bc - abc, abc)


IMP = lambda a, b: (not a) or b  # noqa: E731


def mock1():
    p = paper(1)
    r = three(70, 55, 45, 30, 25, 20, 12)
    assert r == (27, 17, 12, 18, 13, 8, 12)
    has(p['1a'], 120 - sum(r), sum(r[:3]), sum(r[3:6]))
    U = set(range(1, 13))
    A, B = {x for x in U if x % 3 == 0}, {x for x in U if 12 % x == 0}
    assert U - (A | B) == (U - A) & (U - B)
    show = lambda s: r'\{' + ', '.join(map(str, sorted(s))) + r'\}'  # noqa: E731
    for s in (A, B, U - A, U - B):
        assert show(s) in p['1b'], s
    has(p['1b'], *map(show, (A & B, A | B, A - B, U - (A | B))))
    f, g = (lambda a, b, c: IMP(a and b, c)), (lambda a, b, c: IMP(a, IMP(b, c)))
    assert table(f, 3) == table(g, 3) == rows(p['2a'], 3, 4) == rows(p['2a'], 3, 6)
    assert rows(p['2a'], 3, 3) == table(lambda a, b, c: a and b, 3) and rows(p['2a'], 3, 5) == table(lambda a, b, c: IMP(b, c), 3)
    assert table(lambda a, b, c: a & b | a & (b | c) | b & (b | c), 3) == table(lambda a, b, c: b | a & c, 3)
    has(p['2b'], 'B + AC'), has(p['2c'], 2 * 6, 6 * 6)
    assert sum(1 for k in range(4) for _ in combinations('abc', k)) == 8
    has(p['3a'], 8, 2 ** 10), has(p['3b'], 5)
    assert len({n % 5 for n in range(-30, 30)}) == 5
    assert all(sum(4 * k - 1 for k in range(1, n + 1)) == n * (2 * n + 1) for n in range(1, 50))
    limit(lambda n: (5 * n * n - 3 * n) / (2 * n * n + 9), 2.5), limit(lambda n: sqrt(n * n + 8 * n) - n, 4)
    has(p['4a'], r'\frac52', 4)
    a = feed(lambda x: F(x + 6, 2), F(2), 30)
    assert rising(a) and max(a) < 6 and a[:4] == [2, 4, 5, F(11, 2)]
    near(float(a[-1]), 6), has(p['4b'], '5.5', 'L = 6'.replace(' = ', '&=')), has(p['4c'], 'N = 200')
    assert F(2, 200) == F(1, 100)
    near(partial(lambda k: 9 * (2 / 3) ** k, 200, 0), 27), has(p['5a'], 9 + 6 + 4, 27)
    limit(lambda n: n * n / (3 * n * n + 1), 1 / 3), limit(lambda n: n * n * (2 * n + 1) / (n ** 3 + n), 2)
    assert all(F(5 ** (n + 1), fact(n + 1)) / F(5 ** n, fact(n)) == F(5, n + 1) for n in range(1, 30))
    has(p['5b'], 'diverges', 'converges', 0, 2)
    near(radius(lambda n: -ln(n) - n * ln(4)), 4, 1e-3), has(p['6a'], 'R = 4', '[-3, 5)')
    c = [2 * (-2) ** k for k in range(4)]
    assert c == [2, -4, 8, -16] and [F(v, k + 1) for k, v in enumerate(c)] == [2, -2, F(8, 3), -4]
    v = .3 - .045 + 8 * .15 ** 3 / 3
    assert f'{v:.3f}' == '0.264' and f'{ln(1.3):.4f}' == '0.2624' and abs(v - ln(1.3)) < 4 * .15 ** 4
    has(p['6b'], '2 - 4x + 8x^2 - 16x^3', r'2x - 2x^2 + \frac{8x^3}{3} - 4x^4', '0.264')


def mock2():
    p = paper(2)
    both = 52 + 41 - (80 - 6)
    has(p['1a'], both, 52 - both, 41 - both)
    assert table(lambda a, b, c: a and not (b or c), 3) == table(lambda a, b, c: (a and not b) and (a and not c), 3)
    has(p['1c'], 6, 2 ** 6)
    assert all(IMP(IMP(a, b) and IMP(b, c) and not c, not a) for a, b, c in product((0, 1), repeat=3))
    assert not all(IMP(IMP(a, b) and b, a) for a, b in product((0, 1), repeat=2))
    has(p['2a'], 'valid', 'not valid'), has(p['2b'], r'\exists x\, \forall y\, (\neg F(x, y) \vee \neg S(y))')
    maj = [a + b + c >= 2 for a, b, c in product((0, 1), repeat=3)]
    assert rows(p['2c'], 3, 3) == maj == [bool(b & c | a & c | a & b) for a, b, c in product((0, 1), repeat=3)]
    sop = [bool((1 - a) & b & c | a & (1 - b) & c | a & b & (1 - c) | a & b & c) for a, b, c in product((0, 1), repeat=3)]
    assert sop == maj
    has(p['2c'], 'BC + AC + AB', r'\overline{A}BC + A\overline{B}C + AB\overline{C} + ABC'), has(p['3a'], r'g^{-1}(y) = \dfrac{y - 1}{2}')
    T = lambda n: 0 if n == 0 else 1 + T(n // 2)  # noqa: E731
    has(p['3b'], T(13))
    assert all((n ** 3 + 2 * n) % 3 == 0 for n in range(1, 99))
    limit(lambda n: (-1) ** n / (n + 3), 0), limit(lambda n: (3 * 2 ** n + 5) / (2 ** n - 1), 3, 60), has(p['4a'], 0, 3)
    a = lambda n: abs(F(5 * n - 2, n + 1) - 5)  # noqa: E731
    assert a(99) == F(7, 100) > a(100) and all(a(n) == F(7, n + 1) for n in range(1, 50))
    has(p['4b'], 'N = 99')
    a = lambda n: F(n * n, 2 ** n)  # noqa: E731
    assert all(a(n + 1) / a(n) <= F(8, 9) for n in range(3, 200)) and a(4) / a(3) == F(8, 9)
    b = lambda n: F((-1) ** n * n, n + 1)  # noqa: E731
    assert min(abs(b(n + 1) - b(n)) for n in range(1, 200)) == F(7, 6)
    has(p['4c'], r'\frac89', r'\frac76', 'converges', 'diverges')
    assert all(sum(F(4, (k + 1) * (k + 2)) for k in range(1, n + 1)) == 2 - F(4, n + 2) for n in range(1, 40))
    has(p['5a'], 2)
    v = area(lambda x: x * exp(-x * x), 1, 12)
    near(v, 1 / (2 * E)), has(p['5b'], r'\frac{1}{2e}', f'{v:.3f}', 'converges')
    limit(lambda n: n / (2 * n + 1), .5), has(p['5c'], r'\frac12', 'conditionally')
    near(radius(lambda n: -2 * ln(n) - n * ln(2)), 2, 1e-3), has(p['6a'], 'R = 2', '[-5, -1]')
    assert mult([1, 2, 3, 4], [1, -1, 1, -1]) == [1, 1, 2, 2] and divide([1, 1, 0, 0], [1, -2, 0, 0]) == [1, 3, 6, 12]
    has(p['6b'], '1 + x + 2x^2 + 2x^3'), has(p['6c'], '1 + 3x + 6x^2 + 12x^3', r'|x| < \frac12')


def mock3():
    p = paper(3)
    x = 60 - (34 + 30 + 27 - 14 - 11 - 12)
    r = three(34, 30, 27, 14, 12, 11, x)
    assert r == (14, 11, 10, 8, 6, 5, 6) and sum(r) == 60
    has(p['1a'], x, r[0])
    assert table(lambda a, b: a & b | a & (1 - b), 2) == table(lambda a, b: a, 2) and table(lambda a, b: a & ((1 - a) | b), 2) == table(lambda a, b: a & b, 2)
    has(p['1b'], 'A', r'A \cap B'), has(p['1c'], 'False', 'True')
    S = {1, 2, frozenset({3})}
    assert 3 not in S and {1} <= S and set() <= S
    f = [lambda a, b: IMP(a, b), lambda a, b: IMP(b, a), lambda a, b: IMP(not a, not b), lambda a, b: IMP(not b, not a)]
    assert [rows(p['2a'], 2, k + 2) for k in range(4)] == [table(g, 2) for g in f] and table(f[0], 2) == table(f[3], 2) != table(f[1], 2)
    has(p['2a'], 'contrapositive'), has(p['2b'], r'\overline{A}B + A\overline{B}', 2 * 2 + 2 * 6 + 6)
    assert table(lambda a, b: (not ((not a) or b)) or (a and b), 2) == table(lambda a, b: a, 2)
    has(p['2c'], 'A'), has(p['3a'], 'bijection')
    D = (1, 2, 3, 4, 6, 12)
    assert [(a, b) for a, b in combinations(D, 2) if b % a] == [(2, 3), (3, 4), (4, 6)]
    has(p['3b'], '2 and 3', '3 and 4')
    a = [3, 5]
    while len(a) < 30:
        a.append(3 * a[-1] - 2 * a[-2])
    assert a == [2 ** n + 1 for n in range(1, 31)]
    has(p['3c'], a[2], a[3], '2^n + 1')
    a = feed(lambda x: F(6, 10) * x + 200, F(100), 40)
    assert rising(a) and max(a) < 500 and float(a[3]) == 413.6
    near(float(a[-1]), 500), has(p['4a'], a[1], a[2], 500)
    limit(lambda n: (2 * n - 1) * (n + 4) / (n * n + 1), 2), limit(lambda n: n - sqrt(n * n - 4 * n), 2), has(p['4b'], 2)
    assert F(1, 2 ** 10) < F(1, 1000) < F(1, 2 ** 9)
    has(p['4c'], r'\frac{1}{2^n}', 'N = 10')
    assert F(2, 10) + F(7, 90) == F(5, 18) and str(5 / 18)[:6] == '0.2777'
    has(p['5a'], r'\frac{5}{18}')
    limit(lambda n: n / (2 * n + 5), .5), limit(lambda n: n / (n + 2), 1), has(p['5b'], r'\frac12', 'converges', 'diverges'), has(p['5c'], 'diverges')
    near(radius(lambda n: -ln(n + 1) - n * ln(4), step=2), 2, 1e-3), has(p['6a'], 'R = 2', '[-2, 2]')
    near(partial(lambda k: k / 5 ** k, 60), 5 / 16), has(p['6b'], r'\frac{5}{16}')
    t = area(lambda x: 1 / (1 - x ** 3), 0, .2)
    assert f'{t:.4f}' == '0.2004' and f'{.2 ** 7 / 7:.7f}' == '0.0000018' and round(.2 + .2 ** 4 / 4, 9) == .2004
    has(p['6c'], '0.2004')


# ------------------------------------------------------------------ pictures
def venn3(name, title, names, r, out=None):
    s = Svg(480, 400, title)
    s.rect(10, 10, 460, 380, 'none', stroke=INK, width=1.6)
    for (x, y), c in zip(((190, 160), (290, 160), (240, 250)), (BLUE, ORANGE, GREEN)):
        s.add(f'<circle cx="{x}" cy="{y}" r="95" fill="{c}" fill-opacity="0.18" stroke="{c}" stroke-width="2.2"/>')
    for (x, y, a), n, c in zip(((95, 70, 'middle'), (385, 70, 'middle'), (345, 340, 'start')), names, (BLUE, ORANGE, GREEN)):
        s.text(x, y, n, size=16, color=c, weight='700', anchor=a)
    for (x, y), v in zip(((145, 145), (335, 145), (240, 315), (240, 118), (180, 222), (300, 222), (240, 188)), r):
        s.text(x, y + 6, v, size=20, weight='700')
    if out is not None:
        s.text(50, 365, out, size=20, weight='700')
    s.save(name, OUT)


def gate(s, x, y, kind, w=74, h=46):
    """A gate as its usual shape; returns the x of its output."""
    if kind == 'AND':
        s.path(f'M {x} {y - h / 2} H {x + w - h / 2} A {h / 2} {h / 2} 0 0 1 {x + w - h / 2} {y + h / 2} H {x} Z', BLUE, 2, '#dbeafe')
    elif kind == 'OR':
        s.path(f'M {x - 6} {y - h / 2} Q {x + w * .65} {y - h / 2} {x + w} {y} Q {x + w * .65} {y + h / 2} {x - 6} {y + h / 2} Q {x + 12} {y} {x - 6} {y - h / 2} Z', ORANGE, 2, '#fef3c7')
    else:
        s.path(f'M {x} {y - 15} L {x + 30} {y} L {x} {y + 15} Z', GREEN, 2, '#d1fae5')
        s.add(f'<circle cx="{x + 35}" cy="{y}" r="5" fill="#ffffff" stroke="{GREEN}" stroke-width="2"/>')
        s.text(x + 14, y - 20, 'NOT', size=11.5, color=GREEN, weight='700')
        return x + 40
    s.text(x + w / 2 - 3, y + 5, kind, size=13, weight='700')
    return x + w


def wire(s, *pts):
    s.path('M ' + ' L '.join(f'{x:.1f} {y:.1f}' for x, y in pts), INK, 1.8)


def draw():
    venn3('geg115-m1-venn.svg', 'How 120 students travel', ('Danfo', 'BRT', 'Keke'), three(70, 55, 45, 30, 25, 20, 12), 13)
    venn3('geg115-m3-venn.svg', 'What 60 farmers grow', ('Maize', 'Yam', 'Cassava'), three(34, 30, 27, 14, 12, 11, 6))

    s = Svg(460, 260, 'Rice and beans')
    s.rect(10, 10, 440, 240, 'none', stroke=INK, width=1.6)
    for x, c, n, tx in ((180, BLUE, 'Rice', 90), (280, ORANGE, 'Beans', 372)):
        s.add(f'<circle cx="{x}" cy="135" r="88" fill="{c}" fill-opacity="0.18" stroke="{c}" stroke-width="2.2"/>'), s.text(tx, 48, n, size=16, color=c, weight='700')
    for x, y, v in ((138, 141, 33), (230, 141, 19), (322, 141, 22), (45, 232, 6)):
        s.text(x, y, v, size=20, weight='700')
    s.save('geg115-m2-venn.svg', OUT)

    s = Svg(460, 200, 'The circuit for B + AC')
    for y, n in ((50, 'A'), (74, 'C'), (150, 'B')):
        s.text(26, y + 5, n, size=17, weight='700')
    wire(s, (42, 50), (130, 50)), wire(s, (42, 74), (130, 74)), wire(s, (42, 150), (240, 150), (240, 114), (282, 114))
    x = gate(s, 130, 62, 'AND')
    wire(s, (x, 62), (240, 62), (240, 92), (282, 92)), s.text(222, 52, 'AC', size=14)
    x = gate(s, 280, 103, 'OR')
    wire(s, (x, 103), (410, 103)), s.text(428, 109, 'F', size=18, weight='700')
    s.save('geg115-m1-circuit.svg', OUT)

    s = Svg(500, 290, 'At least two of three judges')
    for y, a, b in ((55, 'A', 'B'), (145, 'A', 'C'), (235, 'B', 'C')):
        s.text(40, y - 6, a, size=17, weight='700'), s.text(40, y + 18, b, size=17, weight='700')
        wire(s, (56, y - 12), (140, y - 12)), wire(s, (56, y + 12), (140, y + 12))
        x = gate(s, 140, y, 'AND')
        s.text(x + 24, y - 8, a + b, size=14)
        ty = 145 + (y - 145) / 6
        wire(s, (x, y), (270, y), (270, ty), (324, ty))
    x = gate(s, 320, 145, 'OR', 84, 60)
    wire(s, (x, 145), (450, 145)), s.text(468, 151, 'F', size=18, weight='700')
    s.save('geg115-m2-circuit.svg', OUT)

    s = Svg(560, 270, 'A staircase light')
    s.text(24, 56, 'A', size=17, weight='700'), s.text(24, 216, 'B', size=17, weight='700')
    wire(s, (40, 50), (110, 50)), wire(s, (40, 210), (110, 210))
    a, b = gate(s, 110, 50, 'NOT'), gate(s, 110, 210, 'NOT')
    wire(s, (a, 50), (250, 50)), wire(s, (b, 210), (250, 210))                                  # not A, not B
    wire(s, (75, 210), (75, 110), (215, 110), (215, 74), (250, 74))                              # B to the top gate
    wire(s, (55, 50), (55, 150), (215, 150), (215, 186), (250, 186))                             # A to the bottom gate
    s.circle(75, 210, 4, INK), s.circle(55, 50, 4, INK)
    s.text(192, 42, 'not A', size=13), s.text(192, 228, 'not B', size=13), s.text(150, 103, 'B', size=13), s.text(150, 167, 'A', size=13)
    for y, ty in ((62, 119), (198, 141)):
        x = gate(s, 250, y, 'AND')
        wire(s, (x, y), (355, y), (355, ty), (402, ty))
    x = gate(s, 400, 130, 'OR')
    wire(s, (x, 130), (510, 130)), s.text(528, 136, 'F', size=18, weight='700')
    s.save('geg115-m3-circuit.svg', OUT)

    s = Svg(520, 290, 'Drilling a borehole')
    p = Plot(s, (45, 20, 430, 235), (.4, 9.6), (0, 33), range(1, 10), (9, 15, 19), xlab='h')
    bars(p, lambda n: 27 * (1 - (2 / 3) ** n), range(1, 10)), level(p, 27, 'never past 27 m'), level(p, 30, 'water: 30 m', BLUE)
    s.save('geg115-m1-drill.svg', OUT)

    s = Svg(520, 280, 'Fish in the pond')
    p = Plot(s, (50, 20, 425, 225), (0, 12.5), (0, 560), range(1, 13), (100, 200, 300, 400), xlab='n')
    v = feed(lambda x: .6 * x + 200, 100, 12)
    level(p, 500, '500 fish'), dots(p, lambda n: v[n - 1], range(1, 13), r=5)
    s.save('geg115-m3-pond.svg', OUT)

    s = Svg(340, 330, 'What divides what')
    at = {1: (170, 290), 2: (100, 205), 3: (240, 205), 4: (100, 115), 6: (240, 115), 12: (170, 35)}
    for a, b in ((1, 2), (1, 3), (2, 4), (2, 6), (3, 6), (4, 12), (6, 12)):
        assert b % a == 0
        s.line(*at[a], *at[b], width=2)
    for n, (x, y) in at.items():
        s.circle(x, y, 21, '#dbeafe', BLUE), s.text(x, y + 6, n, size=17, weight='700')
    s.save('geg115-m3-order.svg', OUT)

    interval('geg115-m1-interval.svg', '−3 ≤ x < 5', -3, 5, 1, (True, False), (-5, 7))
    interval('geg115-m2-interval.svg', '−5 ≤ x ≤ −1', -5, -1, -3, (True, True), (-7, 1))
    interval('geg115-m3-interval.svg', '−2 ≤ x ≤ 2', -2, 2, 0, (True, True), (-4, 4))


if __name__ == '__main__':
    mock1()
    mock2()
    mock3()
    draw()
    print(f'GEG 115 mocks: marks add up, {base.FOUND} answers found, every topic in every paper')
