"""Check the three SSG 525 mock exams (Facility Planning, old UNILAG), then draw their pictures.

    python3 scripts/diagrams/ssg525_mocks.py

Run from the vault root. Papers: old-unilag-systems-engineering/500l/ssg-525-mock-exam-1.md to -3.md. The sums come from
facility_layout.py, material_handling.py, analytical_layout.py and computer_layout.py. Output: facility-planning/images/s525-*.svg.
"""
import math
from itertools import combinations, product

from analytical_layout import band, fromto, row, swaps, tcr
from calculus_117 import arrow
from computer_layout import aldep, centroid, corelap
from facility_layout import LILAC, MINT, OUT, ROSE, SAND, balance, machines, near, person, up
from material_handling import crane, cycle, even, fit, trucks
from mock_kit import BLUE, GREEN, GREY, INK, ORANGE, RED, SKY, Paper, Pic, axes, curve, drawn
from robust_norms import box

SHEETS = {'A': (.5, []), 'B': (.7, ['A']), 'C': (.4, ['A']), 'D': (.6, ['B', 'C']), 'E': (.8, ['D'])}
LAMPS = {'A': (.6, []), 'B': (.9, ['A']), 'C': (.5, ['A']), 'D': (.7, ['B']), 'E': (.6, ['C', 'D']), 'F': (.4, ['E'])}
PAINT = {('office', 'workshop'): 'I', ('office', 'paint'): 'X', ('office', 'canteen'): 'O', ('workshop', 'paint'): 'A', ('workshop', 'canteen'): 'U', ('paint', 'canteen'): 'X'}
EAT = {('H', 'K'): 'A', ('H', 'S'): 'O', ('H', 'T'): 'I', ('K', 'S'): 'E', ('K', 'T'): 'X', ('S', 'T'): 'U'}


def depots(fixed, serve):
    """Cost of every set of open depots; each town takes the cheapest open one."""
    return {S: sum(fixed[i] for i in S) + sum(min(serve[i][j] for i in S) for j in range(len(serve[S[0]]))) for r in range(1, len(fixed) + 1) for S in combinations(sorted(fixed), r)}


def check():
    m1, m2, m3 = P = [Paper(f'old-unilag-systems-engineering/500l/ssg-525-mock-exam-{n}.md') for n in (1, 2, 3)]
    # mock 1
    C = depots({'A': 90, 'B': 70}, {'A': (40, 70, 50), 'B': (60, 30, 80)})
    assert C == {('A',): 250, ('B',): 240, ('A', 'B'): 280}
    m1.has('1a', '250', '240', '280')
    n = up(machines(960, 4, 8, .75))
    assert n == 11 and near(n * 6 / .75, 88)
    m1.has('2a', '10.67', '11', '88')
    assert 480 / 60 * .75 == 6 and 45 / .75 == 60 and 45 / 6 == 7.5 and even(0, 40, 9000, 10) == 300 and 40 * 300 == 12000
    m1.has('3a', '6 m/min', '60', '7.5'), m1.has('3b', '300')
    F = fromto(((40, 'ABCD'), (25, 'ACBD'), (35, 'ABD')))
    assert F == {('A', 'B'): 75, ('B', 'C'): 40, ('C', 'D'): 40, ('A', 'C'): 25, ('C', 'B'): 25, ('B', 'D'): 60}
    m1.has('4a', '75', '60', '100')
    assert [tcr(PAINT, r) for r in ('workshop', 'office', 'paint', 'canteen')] == [6, 2, 2, 0]
    m1.has('4b', '6', '2', '0')
    assert centroid((400, 10, 10), (100, 25, 5)) == (13, 9)
    m1.has('5a', '13', '9')
    area = dict(A=200, B=300, C=200, D=100)
    assert [a + b for a, b in combinations('ABCD', 2) if area[a] == area[b] or abs(ord(a) - ord(b)) == 1] == ['AB', 'AC', 'BC', 'CD']
    assert near(480 / 400, 1.2) and near(sum(t for t, _ in SHEETS.values()), 3) and balance(SHEETS, 1.2) == [['A', 'B'], ['C', 'D'], ['E']] and near(3 / 3.6, .833, .0005)
    m1.has('6a', '1.2', '2.5', '3', '83.3')
    assert cycle(90, 60, .5, .5) == 4 and near(trucks(15, 4, .8), 1.25)
    m1.has('6b', '4', '1.25', '2')
    # mock 2
    reach, cost = {1: 'PQ', 2: 'QRS', 3: 'RT', 4: 'PT'}, {1: 5, 2: 8, 3: 4, 4: 6}
    sets = {s: sum(cost[i] for i in s) for r in range(1, 5) for s in combinations(reach, r) if set(''.join(reach[i] for i in s)) == set('PQRST')}
    assert min(sets, key=sets.get) == (2, 4) and sets[2, 4] == 14 and sets[1, 2, 3] == 17 and all(2 in s for s in sets)
    m2.has('1a', '14', '17')
    f = (40, 25, 10, 30)
    assert [sum(a * b for a, b in zip(f, d)) for d in ((20, 10, 20, 10), (10, 10, 10, 20))] == [1550, 1350]
    m2.has('2a', '1550', '1350')
    assert fit((1.2, 1.0, 1.5), (.4, .5, .3)) == [3, 2, 5] and fit((1.2, 1.0, 1.5), (.5, .4, .3))[:2] == [2, 2] and 30 * 12 == 360 and 750 / 30 == 25
    m2.has('3a', '30', '360', '25')
    assert near(crane(40, 9, 2.5, .6), 16) and near(9 / .6, 15) and 3600 / 48 == 75
    m2.has('3b', '16', '48', '75')
    T = {(1, 2): 20, (1, 3): 50, (2, 3): 10}
    assert row((1, 2, 3), T) == 1300 and swaps((1, 2, 3), T) == {(1, 2): 900, (1, 3): 1300, (2, 3): 1000}
    m2.has('4a', '1300', '900', '1000')
    assert [tcr(EAT, r) for r in 'HKST'] == [7, 6, 4, 1]
    steps = corelap(EAT, 'HKST')
    at = {s[0]: s[1] for s in steps}
    assert at == {'H': (0, 0), 'K': (1, 0), 'S': (1, 1), 'T': (-1, 0)} and [s[2] for s in steps[2:]] == [3.5, 2]
    assert steps[2][3][0, 1] == 2.5 and steps[2][3][2, 0] == 3 and steps[3][3][0, 1] == steps[3][3][0, -1] == 1.5
    assert aldep(EAT, at) == 84 and aldep(EAT, {**at, 'T': (2, 0)}) == -944 and near(math.exp(-.8), .449, .0005)
    m2.has('5a', '7', '6', '4', '1', '3.5', '2', '1.5'), m2.has('5b', '84', '-944'), m2.has('5c', '0.449')
    assert even(0, 30, 12000, 6) == 500 and 30 * 800 - 12000 - 6 * 800 == 7200
    m2.has('6a', '500', '7200'), m2.has('6b', '55', '65')
    # mock 3
    price, gain = (5, 4, 3), (12, 9, 6)
    best = max((sum(g * y for g, y in zip(gain, Y)), Y) for Y in product((0, 1), repeat=3) if sum(c * y for c, y in zip(price, Y)) <= 8)
    assert best == (18, (1, 0, 1)) and 12 + .75 * 9 == 18.75 and 5 + .75 * 4 == 8
    m3.has('1a', '18', '18.75')
    assert near(sum(t for t, _ in LAMPS.values()), 3.7) and [sorted(s) for s in balance(LAMPS, 1.5)] == [['A', 'B'], ['C', 'D'], ['E', 'F']] and near(3.7 / 1.5, 2.47, .005) and near(3.7 / 4.5, .822, .0005)
    m3.has('2a', '1.5', '2.47', '3', '82.2')
    assert cycle(100, 50, 1, 1) == 6 and near(trucks(12, 6, .8), 1.5) and near(trucks(12, cycle(50, 50, 1, 1), .8), 1)
    m3.has('3a', '6', '2', '50')
    G = {('A', 'B'): 50, ('B', 'C'): 30, ('C', 'D'): 40, ('D', 'B'): 20}
    assert row('ABCD', G) == 1600 and row('ABDC', G) == 1700
    m3.has('4a', '1600', '1700')
    assert math.factorial(8) == 40320 and math.factorial(12) == 479001600 and near(479001.6 / 86400, 5.5, .05)
    m3.has('4c', '40', '479000')
    H = {('P', 'Q'): 30, ('P', 'R'): 50, ('Q', 'R'): 10}
    assert 2 * row('PQR', H, 16) == 4480 and {k: 2 * z for k, z in swaps('PQR', H, lambda o, F: row(o, F, 16)).items()} == {('P', 'Q'): 3200, ('P', 'R'): 4480, ('Q', 'R'): 3840}
    m3.has('5a', '4480', '3200')
    assert 64 + 16 + 16 + 4 == 100 and 64 + 64 + 16 - 1024 == -880 and (50.6 - 50.2) / 50.2 < .01
    m3.has('5b', '100', '-880')
    assert near(68 / .7, 97.1, .05) and near(68 * 1.3, 88.4) and near(10 / 24, .417, .0005)
    m3.has('6a', '68', '97.1'), m3.has('6b', '6', '12', '0.417')
    return P


def pictures():
    s = Pic(620, 350, 'Hands or a truck')
    P = axes(s, 90, 290, 500, 250, (0, 500), (0, 20), range(0, 501, 100), range(0, 21, 4), 'loads a day', '₦ thousand a day')
    curve(s, P, lambda n: .04 * n, 0, 500, BLUE, 3), curve(s, P, lambda n: 9 + .01 * n, 0, 500, ORANGE, 3)
    s.circle(*P(300, 12), 7, RED), s.line(*P(300, 12), *P(300, 0), RED, 1.4, '5 4'), s.t(P(300, 0)[0] + 8, P(0, 1)[1], '300', RED, 16, 'start')
    s.t(*P(415, 18.3), 'hands', BLUE, 16, 'end'), s.t(*P(20, 10.6), 'truck', ORANGE, 16, 'start'), s.t(*P(150, 3), 'hands are cheaper', BLUE, 15, 'start'), s.t(*P(400, 11), 'truck is cheaper', ORANGE, 15)
    s.save('s525-m1-cost.svg', OUT)

    s = Pic(720, 260, 'A line and a shop')
    s.t(165, 28, 'product layout', BLUE, 16), s.t(540, 28, 'process layout', ORANGE, 16), s.line(345, 15, 345, 245, GREY, 1.4, '5 5')
    for i in range(4):
        s.rect(15 + 82 * i, 100, 56, 50, SKY, INK, 1.8), s.t(43 + 82 * i, 131, str(i + 1), INK, 17)
        if i:
            arrow(s, 15 + 82 * i - 25, 125, 15 + 82 * i - 2, 125, BLUE, 3)
    for x, y, n in ((365, 45, 'cut'), (545, 45, 'sew'), (455, 150, 'iron')):
        s.rect(x, y, 160, 90, '#f8fafc', INK, 1.8), s.t(x + (10 if n != 'iron' else 150), y + (20 if n != 'iron' else 52), n, GREY, 14, 'start' if n != 'iron' else 'end')
        for j in range(3):
            s.rect(x + 14 + 48 * j, y + 60, 36, 18, SKY, INK, 1.2)
    for pts, c in (([(425, 82), (590, 82), (590, 172), (562, 172)], RED), ([(490, 200), (490, 95), (650, 95)], GREEN)):
        s.circle(*pts[0], 5, c)
        for a, b in zip(pts, pts[1:]):
            arrow(s, *a, *b, c, 3)
    s.t(425, 72, 'order 1', RED, 13.5), s.t(500, 202, 'order 2', GREEN, 13.5, 'start')
    s.save('s525-m2-layouts.svg', OUT)

    s = Pic(420, 250, 'The restaurant')
    for n, x, y, c in (('toilets', 50, 130, ROSE), ('hall', 150, 130, SKY), ('kitchen', 250, 130, SAND), ('store', 250, 30, MINT)):
        s.rect(x, y, 100, 100, c, INK, 2), s.t(x + 50, y + 55, n, INK, 16)
    s.save('s525-m2-restaurant.svg', OUT)

    s = Pic(560, 290, 'A cell in the shape of a U')
    for x, y, n in ((120, 30, '1'), (270, 30, '2'), (420, 110, '3'), (270, 200, '4'), (120, 200, '5')):
        box(s, x, y, 90, 56, n)
    for a in ((40, 58, 115, 58), (212, 58, 266, 58), (362, 62, 440, 106), (440, 170, 362, 224), (268, 228, 214, 228), (118, 228, 42, 228)):
        arrow(s, *a, GREEN, 3.4)
    person(s, 270, 142, RED, 1.4), s.t(300, 150, 'worker', RED, 15, 'start'), s.t(60, 44, 'in', GREEN, 15), s.t(60, 250, 'out', GREEN, 15)
    s.save('s525-m3-cell.svg', OUT)

    s = Pic(700, 270, 'A relationship diagram for a school')
    at = {'reception': (170, 80), 'office': (300, 80), 'library': (300, 215), 'toilets': (60, 200), 'store': (460, 215), 'generator': (640, 80)}
    for a, b, v in (('reception', 'office', 'A'), ('office', 'library', 'E'), ('reception', 'toilets', 'I'), ('library', 'store', 'O'), ('office', 'generator', 'X')):
        band(s, at[a], at[b], v, 44)
    for n, (x, y) in at.items():
        s.circle(x, y, 42, ROSE if n == 'generator' else SKY, INK), s.t(x, y + 5, n, INK, 14)
    s.save('s525-m3-school.svg', OUT)


if __name__ == '__main__':
    P = check()
    pictures()
    drawn(P)
