"""Check the numbers of Analytical Layout Procedures, then draw its pictures.

    python3 scripts/diagrams/analytical_layout.py

Run from the vault root. Lesson: facility-planning/04-analytical-layout-procedures.md. Output: facility-planning/images/ana-*.svg.
"""
import math
from itertools import combinations, permutations

from calculus_117 import arrow
from facility_layout import LILAC, MINT, OUT, ROSE, SAND, between, used
from mock_kit import BLUE, GREEN, GREY, INK, ORANGE, RED, SKY, Pic
from robust_norms import box

LESSON = 'facility-planning/04-analytical-layout-procedures.md'
ROUTES = ((50, 'ABCE'), (30, 'ACDE'), (40, 'ABDBCE'))
SCORE = dict(A=4, E=3, I=2, O=1, U=0, X=-1)
CLINIC = {('reception', 'doctor'): 'A', ('reception', 'laboratory'): 'I', ('reception', 'pharmacy'): 'E', ('reception', 'generator'): 'U', ('laboratory', 'generator'): 'O',
          ('doctor', 'laboratory'): 'E', ('doctor', 'pharmacy'): 'I', ('doctor', 'generator'): 'X', ('laboratory', 'pharmacy'): 'O', ('pharmacy', 'generator'): 'U'}
ROOMS = ('reception', 'doctor', 'laboratory', 'pharmacy', 'generator')
FOUR = {(1, 2): 10, (1, 3): 30, (1, 4): 50, (2, 3): 20, (2, 4): 30, (3, 4): 20}


def fromto(routes):
    F = {}
    for n, r in routes:
        for p in zip(r, r[1:]):
            F[p] = F.get(p, 0) + n
    return F


def row(order, F, step=10):
    """Z for departments in a row."""
    return sum(f * step * abs(order.index(a) - order.index(b)) for (a, b), f in F.items())


def swap(o, a, b):
    return tuple(b if x == a else a if x == b else x for x in o)


def swaps(o, F, cost=row):
    return {p: cost(swap(o, *p), F) for p in combinations(sorted(o), 2)}


def rel(chart, a, b):
    return chart.get((a, b)) or chart[b, a]


def tcr(chart, room, score=SCORE):
    return sum(score[v] for k, v in chart.items() if room in k)


def check():
    F = fromto(ROUTES)
    assert F == {('A', 'B'): 90, ('B', 'C'): 90, ('C', 'E'): 90, ('A', 'C'): 30, ('C', 'D'): 30, ('D', 'E'): 30, ('B', 'D'): 40, ('D', 'B'): 40}
    into, out = (sum(v for k, v in F.items() if k[i] == 'B') for i in (1, 0))
    assert into == out == 130 and (row('ABCDE', F), row('ADBCE', F), row('ABDCE', F)) == (6400, 6800, 6200)
    assert [tcr(CLINIC, r) for r in ROOMS] == [9, 8, 7, 6, 0]
    assert row((1, 2, 3, 4), FOUR) == 3200 and list(swaps((1, 2, 3, 4), FOUR).values()) == [2900, 2600, 2900, 2900, 2400, 2900]
    assert list(swaps((1, 4, 3, 2), FOUR).values()) == [2500, 2600, 2500, 2500, 3200, 2500]
    assert min(row(p, FOUR) for p in permutations((1, 2, 3, 4))) == row((2, 4, 1, 3), FOUR) == 2300
    assert math.factorial(10) == 3628800 and 41.9 < 3628800 / 86400 < 42.1 and math.comb(20, 2) == 190 and math.factorial(5) == 120
    assert fromto(((60, 'PQR'), (25, 'PRQR')))['Q', 'R'] == 85
    T = {('A', 'B'): 30, ('B', 'C'): 40, ('C', 'A'): 20}
    assert row('ABC', T) == 1100 and row('CAB', T) == 1300 and 4 + 3 + 1 + 0 + 1 - 1 == 8


def band(s, p, q, v, gap=36):
    """The lines of a relationship diagram: A four, E three, I two, O one, X a zigzag."""
    d = math.hypot(q[0] - p[0], q[1] - p[1])
    ux, uy = (q[0] - p[0]) / d, (q[1] - p[1]) / d
    at = lambda t, o: (p[0] + t * ux - o * uy, p[1] + t * uy + o * ux)  # noqa: E731
    if v == 'X':
        n = 14
        s.path('M ' + ' L '.join('%.1f %.1f' % at(gap + (d - 2 * gap) * i / n, 0 if i in (0, n) else 8 * (-1) ** i) for i in range(n + 1)), RED, 2.6)
        return
    n, c = {'A': (4, RED), 'E': (3, ORANGE), 'I': (2, GREEN), 'O': (1, BLUE), 'U': (0, GREY)}[v]
    for i in range(n):
        o = 6 * (i - (n - 1) / 2)
        s.line(*at(gap, o), *at(d - gap, o), INK if v == 'X' else c, 2.4)


def pictures():
    made = []

    def save(s, n):
        s.save(n, OUT), made.append(n)

    s = Pic(680, 190, 'What every procedure does')
    for i, (a, b, c) in enumerate((('who needs whom?', 'two charts', SKY), ('draw a plan', 'circles, then blocks', SAND), ('make it better', 'swap and compare', MINT))):
        box(s, 15 + 232 * i, 40, 186, 74, a, b, c)
        if i:
            arrow(s, 15 + 232 * i - 42, 77, 15 + 232 * i - 4, 77, INK, 3.4)
    s.path('M 620 114 L 620 155 L 530 155', GREEN, 3), arrow(s, 530, 155, 530, 118, GREEN, 3), s.t(518, 176, 'again, until nothing helps', GREEN, 14.5, 'end')
    save(s, 'ana-three.svg')

    F = fromto(ROUTES)

    def chart(s, x, y, w, h, names, fill):
        for i, n in enumerate(names):
            s.t(x + w * (i + .5), y - 10, n, INK, 16), s.t(x - 16, y + h * (i + .5) + 6, n, INK, 16)
            for j, m in enumerate(names):
                v = F.get((n, m), '')
                s.rect(x + w * j, y + h * i, w, h, '#cbd5e1' if i == j else fill(i, j, v), INK, 1.4), s.t(x + w * (j + .5), y + h * (i + .5) + 6, str(v), INK, 16)

    s = Pic(500, 310, 'How to read a from-to chart')
    chart(s, 130, 70, 66, 44, 'ABCDE', lambda i, j, v: '#fde68a' if (i, j) == (1, 2) else SKY if i == 1 and j < 2 or j == 2 and i < 1 else '#ffffff')
    s.t(295, 18, 'to', BLUE, 18), s.t(60, 185, 'from', BLUE, 18), arrow(s, 72, 136, 104, 136, RED, 4), arrow(s, 295, 23, 295, 43, RED, 3)
    save(s, 'ana-fromto.svg')

    s = Pic(660, 330, 'The flows of the workshop')
    at = {'A': (60, 165), 'B': (230, 75), 'C': (400, 165), 'D': (400, 290), 'E': (600, 165)}
    off = {('B', 'D'): 9, ('D', 'B'): 9}
    for (a, b), f in F.items():
        p, q = at[a], at[b]
        d = math.hypot(q[0] - p[0], q[1] - p[1])
        nx, ny, o = -(q[1] - p[1]) / d, (q[0] - p[0]) / d, off.get((a, b), 0)
        p, q = (p[0] + o * nx, p[1] + o * ny), (q[0] + o * nx, q[1] + o * ny)
        c = RED if (a, b) == ('D', 'B') else BLUE
        between(s, p, q, c, f / 12, 34)
        k = .5 if (a, b) != ('A', 'C') else .4
        x, y = p[0] + k * (q[0] - p[0]) + o * nx, p[1] + k * (q[1] - p[1]) + o * ny
        s.circle(x, y, 14, '#ffffff', c), s.t(x, y + 5, str(f), INK, 14)
    for (n, (x, y)), w in zip(at.items(), ('store', 'saw', 'drill', 'paint', 'packing')):
        s.circle(x, y, 32, SAND, INK), s.t(x, y - 1, n, INK, 17), s.t(x, y + 16, w, INK, 12.5)
    s.t(150, 285, 'red: back to the saw', RED, 15)
    save(s, 'ana-ex1.svg')

    s = Pic(620, 320, 'What the places in the chart mean')
    chart(s, 60, 50, 66, 48, 'ABCDE', lambda i, j, v: '#ffffff' if not v else '#86efac' if j == i + 1 else '#fde68a' if j > i else '#fca5a5')
    for y, c, n in ((90, '#86efac', 'to the neighbour'), (150, '#fde68a', 'a jump over others'), (210, '#fca5a5', 'backwards')):
        s.rect(415, y - 17, 26, 24, c, INK, 1.4), s.t(452, y, n, INK, 16, 'start')
    save(s, 'ana-diagonal.svg')

    s = Pic(640, 330, 'A relationship chart')
    names, h = ('reception', 'doctor', 'laboratory', 'pharmacy', 'generator'), 52
    col = dict(A='#fca5a5', E='#fdba74', I='#86efac', O=SKY, U='#ffffff', X='#cbd5e1')
    for i, n in enumerate(names):
        s.rect(30, 30 + h * i, 200, h, '#f8fafc', INK, 1.6), s.t(130, 30 + h * i + 32, n, INK, 16)
    for i in range(5):
        for j in range(i + 1, 5):
            x, y = 0, 30 + h * (i + j + 1) / 2
            v = rel(CLINIC, names[i], names[j])
            x = 230 + (j - i - 1) * h * .9 + h * .45
            s.poly([(x - h * .45, y), (x, y - h / 2), (x + h * .45, y), (x, y + h / 2)], col[v], INK, 1.6), s.t(x, y + 6, v, INK, 17)
    for i, (k, n) in enumerate((('A', 'must'), ('E', 'especially'), ('I', 'important'), ('O', 'ordinary'), ('U', 'unimportant'), ('X', 'keep apart'))):
        s.rect(480, 40 + 42 * i, 28, 28, col[k], INK, 1.4), s.t(494, 60 + 42 * i, k, INK, 16), s.t(518, 60 + 42 * i, n, INK, 15, 'start')
    save(s, 'ana-rel.svg')

    s = Pic(700, 330, 'The clinic as circles and bands')
    at = {'reception': (240, 150), 'doctor': (80, 60), 'laboratory': (70, 255), 'pharmacy': (240, 285), 'generator': (630, 60)}
    for (a, b), v in CLINIC.items():
        if (a, b) != ('laboratory', 'generator'):
            band(s, at[a], at[b], v, 46)
    s.path('M 114 242 Q 330 200 594 86', BLUE, 2.4)
    for n, (x, y) in at.items():
        s.circle(x, y, 44, ROSE if n == 'generator' else SKY, INK), s.t(x, y - 2, n, INK, 14), s.t(x, y + 17, str(tcr(CLINIC, n)), RED, 15)
    for i, (c, n) in enumerate(((RED, 'four lines: A'), (ORANGE, 'three lines: E'), (GREEN, 'two lines: I'), (BLUE, 'one line: O'), (RED, 'zigzag: X'))):
        s.t(480, 200 + 26 * i, n, c, 15, 'start')
    save(s, 'ana-clinic.svg')

    s = Pic(720, 270, 'From circles to blocks')
    for x, n in ((110, '1 circles'), (355, '2 real sizes'), (600, '3 blocks in the walls')):
        s.t(x, 24, n, INK, 16)
    c4 = {'1': (60, 90, SKY), '2': (165, 90, SAND), '3': (60, 200, MINT), '4': (165, 200, LILAC)}
    for (a, b), v in ((('1', '2'), 'A'), (('1', '3'), 'E'), (('2', '4'), 'I'), (('3', '4'), 'O')):
        band(s, c4[a][:2], c4[b][:2], v, 25)
        X = {'1': (305, 95), '2': (420, 95), '3': (305, 210), '4': (420, 210)}
        band(s, X[a], X[b], v, 20)
    for n, (x, y, c) in c4.items():
        s.circle(x, y, 25, c, INK), s.t(x, y + 6, n, INK, 16)
    for n, w, h_ in (('1', 88, 68), ('2', 60, 68), ('3', 88, 48), ('4', 60, 48)):
        x, y = {'1': (305, 95), '2': (420, 95), '3': (305, 210), '4': (420, 210)}[n]
        s.rect(x - w / 2, y - h_ / 2, w, h_, c4[n][2], INK, 1.8), s.t(x, y + 6, n, INK, 16)
    k = 1.25
    for n, x, y, w, h_ in (('1', 507, 70, 88 * k, 68 * k), ('2', 507 + 88 * k, 70, 60 * k, 68 * k), ('3', 507, 70 + 68 * k, 88 * k, 48 * k), ('4', 507 + 88 * k, 70 + 68 * k, 60 * k, 48 * k)):
        s.rect(x, y, w, h_, c4[n][2], INK, 1.4), s.t(x + w / 2, y + h_ / 2 + 6, n, INK, 16)
    s.rect(507, 70, 148 * k, 116 * k, 'none', INK, 4.5), arrow(s, 208, 145, 246, 145, GREEN, 3.4), arrow(s, 462, 145, 498, 145, GREEN, 3.4)
    save(s, 'ana-diagram.svg')

    s = Pic(680, 440, 'The steps of SLP')
    B = {'1': (250, 12, '1 the data', SKY), '2': (90, 82, '2 flow', SKY), '3': (410, 82, '3 activities', SKY), '4': (250, 152, '4 relationship diagram', SAND), '5': (20, 222, '5 space', SKY), '6': (250, 222, '6 space diagram', SAND), '7': (480, 222, '7 limits', SKY), '8': (250, 302, '8 several plans', MINT), '9': (250, 378, '9 compare, choose', MINT)}
    for x, y, n, c in B.values():
        s.rect(x, y, 180, 44, c, INK, 2), s.t(x + 90, y + 27, n, INK, 15)
    for a in ((290, 56, 200, 80), (390, 56, 480, 80), (200, 126, 290, 150), (480, 126, 390, 150), (340, 196, 340, 220), (200, 244, 247, 244), (480, 244, 433, 244), (340, 266, 340, 300), (340, 346, 340, 376)):
        arrow(s, *a, INK, 2.8)
    save(s, 'ana-slp.svg')

    s = Pic(660, 300, 'All six swaps')
    V = {'start': 3200, **{f'{a} and {b}': z for (a, b), z in swaps((1, 2, 3, 4), FOUR).items()}}
    for i, (n, z) in enumerate(V.items()):
        x, h_ = 20 + 91 * i, z / 3200 * 210
        s.rect(x, 262 - h_, 72, h_, GREY if not i else GREEN if z == min(V.values()) else BLUE, INK, 1.4, .8), s.t(x + 36, 254 - h_, f'{z:,}', INK, 15), s.t(x + 36, 284, n, INK, 15)
    s.line(12, 262, 648, 262, INK, 2)
    save(s, 'ana-swap.svg')

    s = Pic(640, 300, 'Two valleys')
    f = valley
    s.path('M ' + ' L '.join(f'{40 + 5.6 * i:.1f} {f(i / 100):.1f}' for i in range(101)), INK, 3.4)
    for u, c, n, w in ((LOW[0], ORANGE, 'local optimum', '2,400'), (LOW[1], GREEN, 'global optimum', '2,300')):
        s.circle(40 + 560 * u, f(u) - 13, 12, c), s.t(40 + 560 * u, f(u) + 24, f'{n}: {w}', c, 15)
    s.t(26, 40, 'Z', INK, 17), s.t(600, 292, 'different plans', GREY, 14, 'end')
    save(s, 'ana-local.svg')
    used(LESSON, OUT, made)


def valley(u):
    """A curve on the page with two valleys; the right one is deeper."""
    return 135 - 70 * math.cos(4 * math.pi * u) + 60 * u


LOW = [max((i / 1000 for i in r), key=valley) for r in (range(100, 400), range(600, 900))]

if __name__ == '__main__':
    check()
    pictures()
    print('all numbers agree; pictures drawn')
