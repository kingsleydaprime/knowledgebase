"""Check the numbers of Computerised Layout Approaches, then draw its pictures.

    python3 scripts/diagrams/computer_layout.py

Run from the vault root. Lesson: facility-planning/05-computerised-layout-approaches.md. Output: facility-planning/images/com-*.svg.
"""
import math

from analytical_layout import CLINIC, FOUR, LOW, ROOMS, SCORE, rel, row, swap, tcr, valley
from calculus_117 import arrow
from facility_layout import LILAC, MINT, OUT, ROSE, SAND, mark, near, used
from mock_kit import BLUE, GREEN, GREY, INK, ORANGE, RED, SKY, Pic
from robust_norms import box

LESSON = 'facility-planning/05-computerised-layout-approaches.md'
ALDEP = dict(A=64, E=16, I=4, O=1, U=0, X=-1024)
HALL = {'A': (5, 10), 'B': (20, 5), 'C': (20, 15), 'D': (35, 10)}
BLOCK = {'A': (0, 0, 10, 20), 'B': (10, 0, 20, 10), 'C': (10, 10, 20, 10), 'D': (30, 0, 10, 20)}
TRIPS = {('A', 'B'): 10, ('A', 'C'): 20, ('A', 'D'): 40, ('B', 'C'): 5, ('B', 'D'): 10, ('C', 'D'): 30}


def centroid(*parts):
    """parts: (area, x, y)."""
    A = sum(p[0] for p in parts)
    return tuple(sum(p[0] * p[i] for p in parts) / A for i in (1, 2))


def change(P, a, b):
    Q = dict(P)
    Q[a], Q[b] = P[b], P[a]
    return Q


def craft(P, F):
    """Every round: ({pair: Z after its swap}, the pair that was swapped or None)."""
    out = []
    while True:
        names = sorted(P)
        S = {(a, b): mark(F, change(P, a, b)) for i, a in enumerate(names) for b in names[i + 1:]}
        best = min(S, key=S.get)
        if S[best] >= mark(F, P):
            return out + [(S, None)], P
        P = change(P, *best)
        out.append((S, best))


def corelap(chart, rooms, score=SCORE):
    """Order and places on a grid of unit squares: [(room, place, rating, {place: rating})]."""
    first = max(rooms, key=lambda r: tcr(chart, r))
    at, out = {first: (0, 0)}, [(first, (0, 0), 0, {})]
    while len(at) < len(rooms):
        left = [r for r in rooms if r not in at]
        nxt = max(left, key=lambda r: (max(score[rel(chart, r, p)] for p in at), tcr(chart, r)))
        free = {(x + dx, y + dy) for x, y in at.values() for dx, dy in ((1, 0), (0, 1), (-1, 0), (0, -1))} - set(at.values())
        R = {}
        for q in free:
            R[q] = sum(score[rel(chart, nxt, p)] * (1 if abs(q[0] - x) + abs(q[1] - y) == 1 else .5) for p, (x, y) in at.items() if max(abs(q[0] - x), abs(q[1] - y)) == 1)
        # among equal places take right first, then up, as the lesson does
        q = max(R, key=lambda q: (R[q], q[0], q[1]))
        at[nxt] = q
        out.append((nxt, q, R[q], R))
    return out


def aldep(chart, at):
    rooms = list(at)
    return sum(ALDEP[rel(chart, a, b)] for i, a in enumerate(rooms) for b in rooms[i + 1:] if abs(at[a][0] - at[b][0]) + abs(at[a][1] - at[b][1]) == 1)


GOOD = {'reception': (0, 0), 'doctor': (1, 0), 'laboratory': (1, 1), 'pharmacy': (0, 1), 'generator': (1, 2)}
BAD = {**GOOD, 'generator': (2, 0)}


def check():
    cx, cy = centroid((200, 10, 5), (100, 5, 15))
    assert near(cx, 8.33, .005) and near(cy, 8.33, .005)
    rounds, _ = craft(HALL, TRIPS)
    assert mark(TRIPS, HALL) == 2650 and rounds[0][0] == {('A', 'B'): 2200, ('A', 'C'): 2500, ('A', 'D'): 2650, ('B', 'C'): 2650, ('B', 'D'): 2100, ('C', 'D'): 2400}
    assert [r[1] for r in rounds] == [('B', 'D'), ('A', 'C'), None] and rounds[1][0]['A', 'C'] == 1950
    steps = corelap(CLINIC, ROOMS)
    assert [s[0] for s in steps] == ['reception', 'doctor', 'laboratory', 'pharmacy', 'generator'] and {s[0]: s[1] for s in steps} == GOOD
    lab, pha, gen = steps[2], steps[3], steps[4]
    assert lab[2] == 4 and lab[3][0, 1] == 3.5 and lab[3][2, 0] == 3 and pha[2] == 5 and sorted(pha[3].values())[-2] < 5 and gen[2] == 1
    assert aldep(CLINIC, GOOD) == 98 and aldep(CLINIC, BAD) == -927
    assert row((1, 4, 3, 2), FOUR) == 2400 and swap((1, 4, 3, 2), 1, 2) == (2, 4, 3, 1) and row((2, 4, 3, 1), FOUR) == 2500 and swap((2, 4, 3, 1), 1, 3) == (2, 4, 1, 3) and row((2, 4, 1, 3), FOUR) == 2300
    assert near(math.exp(-.5), .607, .0005) and near(math.exp(-5), .0067, .00005)
    assert centroid((300, 10, 0), (100, 18, 0))[0] == 12 and mark({('P', 'Q'): 5, ('P', 'R'): 30, ('Q', 'R'): 20}, {'P': (0, 0), 'Q': (20, 0), 'R': (10, 0)}) == 600
    assert 64 + 16 + 4 + 1 == 85 and near(math.exp(-1.5), .223, .0005)


COL = {'reception': SKY, 'doctor': MINT, 'laboratory': SAND, 'pharmacy': LILAC, 'generator': ROSE}
SHORT = {'reception': 'reception', 'doctor': 'doctor', 'laboratory': 'lab', 'pharmacy': 'pharmacy', 'generator': 'generator'}


def clinic(s, x, y, k, at, new=None, size=13):
    """Rooms as squares; y grows upwards in the plan."""
    for n, (a, b) in at.items():
        s.rect(x + a * k, y - (b + 1) * k, k, k, COL[n], RED if n == new else INK, 3.4 if n == new else 1.8), s.t(x + (a + .5) * k, y - (b + .5) * k + 5, SHORT[n], INK, size)


def hall(s, x, y, k, at, moved=()):
    """The hall with every department drawn at the block whose centroid it holds."""
    where = {HALL[n]: BLOCK[n] for n in HALL}
    col = dict(A=SKY, B=SAND, C=MINT, D=LILAC)
    for n, c in at.items():
        a, b, w, h = where[c]
        s.rect(x + a * k, y + b * k, w * k, h * k, col[n], INK, 1.8), s.t(x + c[0] * k, y + c[1] * k + 6, n, RED if n in moved else INK, 19)


def pictures():
    made = []

    def save(s, n):
        s.save(n, OUT), made.append(n)

    s = Pic(700, 270, 'Two families of layout programs')
    s.t(170, 24, 'improvement', BLUE, 17), s.t(530, 24, 'construction', GREEN, 17), s.line(350, 20, 350, 255, GREY, 1.4, '5 5')
    hall(s, 20, 50, 3, HALL), hall(s, 200, 50, 3, change(change(HALL, 'B', 'D'), 'A', 'C')), arrow(s, 145, 80, 194, 80, BLUE, 4), s.t(80, 138, '2,650', INK, 16), s.t(260, 138, '1,950', INK, 16)
    s.t(170, 185, 'begins with a plan, and swaps', INK, 15), s.t(170, 215, 'CRAFT', BLUE, 18)
    s.rect(375, 50, 80, 80, '#ffffff', INK, 2), s.t(415, 95, 'empty', GREY, 14)
    for i, m in enumerate((1, 2, 4)):
        clinic(s, 490 + 72 * i, 120, 30, dict(list(GOOD.items())[:m]), size=0.1), arrow(s, (460, 526, 623)[i], 90, (484, 556, 632)[i], 90, GREEN, 2.6) if i < 2 else None
    s.t(530, 185, 'begins with nothing, and places', INK, 15), s.t(530, 215, 'CORELAP, ALDEP', GREEN, 18)
    save(s, 'com-families.svg')

    s = Pic(560, 280, 'A plan as a table of letters')
    G = ('AAABBBBB', 'AAABBBBB', 'AAACCCDD', 'AAACCCDD', 'AAACCCDD')
    for r, L in enumerate(G):
        for c, v in enumerate(L):
            s.rect(30 + 42 * c, 30 + 42 * r, 42, 42, dict(A=SKY, B=SAND, C=MINT, D=LILAC)[v], GREY, 1), s.t(51 + 42 * c, 57 + 42 * r, v, INK, 16)
    s.rect(30, 30, 336, 210, 'none', INK, 3.4), s.t(390, 70, 'one square = 10 m²', INK, 15, 'start')
    for i, v in enumerate('ABCD'):
        s.t(390, 110 + 26 * i, f'{v}: {sum(L.count(v) for L in G)} squares', INK, 15, 'start')
    save(s, 'com-grid.svg')

    s = Pic(700, 230, 'The loop of CRAFT')
    for i, (a, b, c) in enumerate((('centroids', 'the middles', SKY), ('cost', 'Z = Σ f c d', SKY), ('try all swaps', 'only guesses', SAND), ('best swap', 'do it', MINT))):
        box(s, 12 + 174 * i, 40, 146, 66, a, b, c)
        if i:
            arrow(s, 12 + 174 * i - 25, 73, 12 + 174 * i - 3, 73, INK, 3)
    s.path('M 607 106 L 607 150 L 85 150', GREEN, 3), arrow(s, 85, 150, 85, 110, GREEN, 3), s.t(250, 142, 'it got better: again', GREEN, 15), arrow(s, 433, 106, 433, 186, RED, 3), s.t(433, 208, 'nothing helps: stop', RED, 15)
    save(s, 'com-craft.svg')

    s = Pic(480, 330, 'The centroid of an L')
    k, x0, y0 = 13, 80, 290
    P = lambda x, y: (x0 + x * k, y0 - y * k)  # noqa: E731
    s.rect(*P(0, 10), 20 * k, 10 * k, SKY, INK, 2), s.rect(*P(0, 20), 10 * k, 10 * k, SAND, INK, 2)
    for p, n, c, dx, dy in (((10, 5), '200 m², middle (10, 5)', BLUE, 0, 24), ((5, 15), '100 m²', ORANGE, 0, -14), ((25 / 3, 25 / 3), 'centroid (8.33, 8.33)', RED, 14, 4)):
        s.circle(*P(*p), 6 if c != RED else 8, c), s.t(P(*p)[0] + dx, P(*p)[1] + dy, n, c, 15, 'start' if dx else 'middle')
    s.t(*P(5, 13), 'middle (5, 15)', ORANGE, 14), s.t(*P(10, -2), '20 m', INK, 15), s.t(*P(-3, 9.6), '20 m', INK, 15)
    save(s, 'com-centroid.svg')

    s = Pic(700, 190, 'Two rounds of CRAFT')
    rounds, _ = craft(HALL, TRIPS)
    at = HALL
    for i in range(3):
        moved = rounds[i - 1][1] if i else ()
        at = change(at, *moved) if i else at
        hall(s, 15 + 240 * i, 40, 4.8, at, moved), s.t(111 + 240 * i, 164, f'{mark(TRIPS, at):,} m', GREEN if i == 2 else INK, 17), s.t(111 + 240 * i, 26, ('start', 'B and D swapped', 'A and C swapped')[i], INK, 15)
        if i:
            arrow(s, 15 + 240 * i - 42, 88, 15 + 240 * i - 6, 88, INK, 3)
    save(s, 'com-ex2.svg')

    s = Pic(620, 270, 'Why the guess of CRAFT can be wrong')
    k, x0 = 13, 50
    for y, parts, head in ((45, (('A', 0, 30, SKY), ('B', 30, 10, SAND)), 'before'), (165, (('B', 0, 10, SAND), ('A', 10, 30, SKY)), 'after the swap')):
        s.t(x0, y - 12, head, INK, 15, 'start')
        for n, a, w, c in parts:
            s.rect(x0 + a * k, y, w * k, 50, c, INK, 2), s.circle(x0 + (a + w / 2) * k, y + 25, 6, GREEN), s.t(x0 + (a + w / 2) * k + 12, y + 20, n, INK, 17, 'start'), s.t(x0 + (a + w / 2) * k, y + 70, f'{a + w / 2:g}', GREEN, 15)
    for x, n in ((15, 'guess B: 15'), (35, 'guess A: 35')):
        s.circle(x0 + x * k, 190, 6, RED), s.t(x0 + x * k, 252, n, RED, 15), s.line(x0 + x * k, 198, x0 + x * k, 238, RED, 1.4, '4 4')
    save(s, 'com-wrong.svg')

    s = Pic(560, 270, 'Full and half in CORELAP')
    for r in range(3):
        for c in range(3):
            m = (r, c) == (1, 1)
            side = (r + c) % 2
            s.rect(40 + 74 * c, 25 + 74 * r, 74, 74, ORANGE if m else MINT if side else SAND, INK, 1.8, .85), s.t(77 + 74 * c, 67 + 74 * r, 'placed' if m else 'full' if side else 'half', INK, 16)
    s.t(300, 95, 'a whole side: score × 1', GREEN, 16, 'start'), s.t(300, 135, 'only a corner: score × 0.5', ORANGE, 16, 'start')
    save(s, 'com-placing.svg')

    s = Pic(740, 300, 'CORELAP builds the clinic')
    x = 8
    for i in range(5):
        now = dict(list(GOOD.items())[:i + 1])
        clinic(s, x, 250, 70, now, list(now)[-1] if i else None, 12.5), s.t(x + (35 if not i else 70), 278, f'step {i + 1}', INK, 15)
        x += 80 if not i else 155
    save(s, 'com-ex3.svg')

    s = Pic(560, 290, 'The sweep of ALDEP')
    for c in range(4):
        s.rect(60 + 110 * c, 30, 110, 210, (SKY, SAND, MINT, LILAC)[c], INK, 1.8)
    for c in range(4):
        a, b = (52, 214) if c % 2 == 0 else (214, 52)
        arrow(s, 115 + 110 * c, a, 115 + 110 * c, b, BLUE, 4)
        if c < 3:
            s.line(115 + 110 * c, b, 225 + 110 * c, b, BLUE, 4)
    s.dim(60, 256, 170, 256, 'width of a strip', 14)
    save(s, 'com-sweep.svg')

    s = Pic(620, 330, 'The ALDEP score of two plans')
    clinic(s, 40, 270, 80, GOOD), clinic(s, 340, 270, 80, BAD, 'generator')
    s.t(120, 306, 'score 98', GREEN, 19), s.t(460, 306, 'score −927', RED, 19), s.circle(500, 230, 13, '#ffffff', RED), s.t(500, 236, 'X', RED, 17)
    save(s, 'com-ex4.svg')

    s = Pic(640, 300, 'Annealing')
    X = lambda u: 40 + 560 * u  # noqa: E731
    s.path('M ' + ' L '.join(f'{X(i / 100):.1f} {valley(i / 100):.1f}' for i in range(101)), INK, 3.4)
    a, b = LOW
    s.circle(X(a), valley(a) - 13, 12, '#fdba74', ORANGE), s.circle(X(b), valley(b) - 13, 12, GREEN)
    s.path(f'M {X(a) + 10:.0f} {valley(a) - 30:.0f} Q {X(.48):.0f} -50 {X(b) - 26:.0f} {valley(b) - 38:.0f}', RED, 3, dash='7 5'), arrow(s, X(b) - 34, valley(b) - 52, X(b) - 16, valley(b) - 26, RED, 3)
    s.t(X(.68), 50, 'hot: it may jump', RED, 16, 'start'), s.t(X(b), valley(b) + 24, 'cold: it stays here', GREEN, 16)
    save(s, 'com-anneal.svg')
    used(LESSON, OUT, made)


if __name__ == '__main__':
    check()
    pictures()
    print('all numbers agree; pictures drawn')
