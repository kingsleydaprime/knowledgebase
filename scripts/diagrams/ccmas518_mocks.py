"""Check the three CCMAS SSG 518 mock exams (Machine Learning and AI), then draw their pictures.

    python3 scripts/diagrams/ccmas518_mocks.py

Run from the vault root. Papers: unilag-ccmas-systems-engineering/500l/ssg-518-mock-exam-1.md to -3.md. The paths, games,
puzzles and lights are run again here. Output: artificial-intelligence/images/ccmas518-*.svg.
"""
from collections import deque
from itertools import permutations, product
from math import inf, isclose, log2

from mock_kit import BLUE, GREEN, GREY, INK, ORANGE, RED, SKY, WOOD, Paper, Pic, arrow, axes, curve, drawn

OUT = 'artificial-intelligence/images'
MINT = '#d1fae5'
ROADS = {('D', 'A'): 4, ('D', 'B'): 2, ('B', 'A'): 1, ('A', 'G'): 5, ('B', 'C'): 7, ('C', 'G'): 1}


def km(a, b):
    return ROADS.get((a, b), ROADS.get((b, a), inf))


def minimax(t, top=True):
    return t if isinstance(t, int) else (max if top else min)(minimax(c, not top) for c in t)


def alphabeta(t, top=True, a=-inf, b=inf, seen=None):
    if isinstance(t, int):
        seen.append(t)
        return t
    v = -inf if top else inf
    for c in t:
        w = alphabeta(c, not top, a, b, seen)
        v = max(v, w) if top else min(v, w)
        a, b = (max(a, v), b) if top else (a, min(b, v))
        if a >= b:
            break
    return v


def entropy(ps):
    return -sum(p * log2(p) for p in ps if p)


def slide(start, goal='12345678.'):
    seen, q = {start: 0}, deque([start])
    while q:
        s = q.popleft()
        if s == goal:
            return seen[s]
        i = s.index('.')
        for j in (i - 3, i + 3, i - 1, i + 1):
            if 0 <= j < 9 and (abs(i - j) == 3 or i // 3 == j // 3):
                t = list(s)
                t[i], t[j] = t[j], t[i]
                t = ''.join(t)
                if t not in seen:
                    seen[t] = seen[s] + 1
                    q.append(t)


def river():
    """States are the banks of farmer, goat, dog, yams. Which first moves are safe?"""
    ok = lambda s: not (s[1] == s[2] != s[0] or s[1] == s[3] != s[0])  # noqa: E731
    first = {n: ok(tuple(int(i in (0, k)) for i in range(4))) for k, n in enumerate(('alone', 'goat', 'dog', 'yams'))}
    return len(list(product((0, 1), repeat=4))), first


def lights(row, n):
    out = [row]
    for _ in range(n):
        r = [0, *out[-1], 0]
        out.append([int(r[i - 1] + r[i + 1] == 1) for i in range(1, len(r) - 1)])
    return out


def check():
    m1, m2, m3 = P = [Paper(f'unilag-ccmas-systems-engineering/500l/ssg-518-mock-exam-{n}.md') for n in (1, 2, 3)]
    near = lambda a, b: isclose(a, b, abs_tol=5e-4)  # noqa: E731
    # mock 1
    ways = {}
    for n in range(4):
        for mid in permutations('ABC', n):
            p = ('D', *mid, 'G')
            c = sum(km(a, b) for a, b in zip(p, p[1:]))
            if c < inf:
                ways[p] = c
    assert ways == {tuple('DAG'): 9, tuple('DBAG'): 8, tuple('DBCG'): 10, tuple('DABCG'): 13}
    t = [[3, 12], [8, 2], [4, 6]]
    assert minimax(t) == 4 and [min(x) for x in t] == [3, 2, 4] and sum(t[0]) / 2 == 7.5 and sum(t[2]) / 2 == 5
    assert near(entropy([1 / 2, 1 / 4, 1 / 8, 1 / 8]), 1.75) and near(entropy([1 / 4] * 4), 2)
    m1.has('3a', 1.75), m1.has('4c', 520, 130), m1.has('6a', 30, -20, 40)
    mb = [9000, 7000, 5000, 3000]
    assert sum(b > 4500 for b in mb) == 3 and sum(mb[:3]) - 3 * 4500 == 7500
    m1.has('6b', 3, 7500)
    # mock 2
    near4 = {'S': 'AB', 'A': 'BGS', 'B': 'AS'}
    assert 1 + 2 + sum(len(near4[c]) for c in near4['S']) == 8
    m2.has('1a', 8)
    f = {'A': (4, 6), 'B': (7, 5), 'C': (3, 9)}
    assert [min(f, key=lambda n: k(*f[n])) for k in (lambda g, h: g, lambda g, h: h, lambda g, h: g + h)] == ['C', 'B', 'A']
    tray = '1234857.6'
    assert sum(a != b and a != '.' for a, b in zip(tray, '12345678.')) == 3 and slide(tray) == 3
    t, seen = [[6, 9, 7], [4, 8, 3], [7, 5, 9]], []
    assert alphabeta(t, seen=seen) == minimax(t) == 6 and seen == [6, 9, 7, 4, 7, 5]
    x = [4, 6, 8, 10, 12]
    assert sum(x) / 5 == 8 and sum((v - 8) ** 2 for v in x) / 5 == 8
    m2.has('4b', 8, 2)
    assert near(entropy([.8, .2]), .7219) and near(entropy([.9, .1]), entropy([.1, .9]))
    m2.has('5a', .722)
    assert [a - b for a, b in ((90, 110), (60, 75), (45, 50))] == [-20, -15, -5] and 13000 - 6000 == 7000
    m2.has('6b', 7000)
    # mock 3
    n, first = river()
    assert n == 16 and first == {'alone': False, 'goat': True, 'dog': False, 'yams': False}
    m3.has('1a', 16)
    t = [[[7, 3], [5, 9]], [[2, 8], [6, 1]]]
    assert minimax(t) == 7 and [minimax(c, False) for c in t] == [7, 6] and 3 ** 4 == 81 and 1.49e6 < 35 ** 4 < 1.51e6
    m3.has('3b', 81), m3.has('4a', 5, 25)
    assert [[i + 1 for i, v in enumerate(r) if v] for r in lights([0, 0, 0, 1, 0, 0, 0], 3)] == [[4], [3, 5], [2, 6], [1, 3, 5, 7]]
    m3.has('6a', 3), m3.has('6b', .03125, 5)
    return P


def node(s, x, y, t, kind):
    """MAX is a square, MIN is a circle, an end value is plain."""
    if kind == 'max':
        s.rect(x - 19, y - 17, 38, 34, SKY, INK, 2)
    elif kind == 'min':
        s.circle(x, y, 19, WOOD, INK)
    s.t(x, y + 5, str(t))


def game(name, title, t, w, h, top=True, cut=()):
    """Draw a game tree with its backed-up values. cut holds the numbers (from 0) of leaves that were pruned."""
    s, leaf, step = Pic(w, h, title), [0], 85
    size = lambda q: 1 if isinstance(q, int) else sum(map(size, q))  # noqa: E731
    gap = (w - 110) / size(t)

    def go(q, y, up):
        if isinstance(q, int):
            x, n = 85 + gap * (leaf[0] + .5), leaf[0]
            leaf[0] += 1
            return x, q, 'leaf', n in cut
        kids = [go(c, y + step, not up) for c in q]
        x = sum(k[0] for k in kids) / len(kids)
        for kx, kv, kind, gone in kids:
            s.line(x, y, kx, y + step, GREY if gone else INK, 1.6, '5 4' if gone else None)
        for kx, kv, kind, gone in kids:
            if kind == 'leaf':
                s.rect(kx - 13, y + step - 14, 26, 28, '#ffffff'), s.t(kx, y + step + 5, str(kv), GREY if gone else INK)
                if gone:
                    s.line(kx - 13, y + step + 13, kx + 13, y + step - 13, RED, 2)
            else:
                node(s, kx, y + step, kv, kind)
        return x, (max if up else min)(k[1] for k in kids if not k[3]), 'max' if up else 'min', False

    x, v, kind, _ = go(t, 35, top)
    node(s, x, 35, v, kind)
    d, y, up = t, 35, top
    while not isinstance(d, int):
        s.t(38, y + 5, 'MAX' if up else 'MIN', BLUE if up else ORANGE)
        d, y, up = d[0], y + step, not up
    s.save(name, OUT)


def draw():
    s = Pic(620, 280, 'The map of the gas delivery')
    at = {'D': (70, 140), 'A': (330, 60), 'G': (550, 140), 'B': (210, 220), 'C': (440, 230)}
    best = {('D', 'B'), ('B', 'A'), ('A', 'G')}
    for (a, b), k in ROADS.items():
        (x1, y1), (x2, y2) = at[a], at[b]
        s.line(x1, y1, x2, y2, GREEN if (a, b) in best else INK, 4 if (a, b) in best else 2)
        dx, dy = {('B', 'A'): (16, 8), ('C', 'G'): (16, 10), ('B', 'C'): (0, 22), ('D', 'B'): (-10, 18)}.get((a, b), (0, -12))
        s.t((x1 + x2) / 2 + dx, (y1 + y2) / 2 + dy, str(k), GREEN if (a, b) in best else INK)
    s.add('<path d="M75,118 Q180,40 305,42 M355,46 Q470,55 540,116" fill="none" stroke="#2563eb" stroke-width="2.2" stroke-dasharray="6 5"/>')
    for n, (x, y) in at.items():
        s.circle(x, y, 20, MINT if n == 'D' else WOOD if n == 'G' else SKY, INK), s.t(x, y + 5, n)
    s.t(330, 24, 'fewest roads: 2 roads, 9 km', BLUE), s.t(300, 268, 'shortest: 3 roads, 8 km', GREEN)
    s.save('ccmas518-m1-map.svg', OUT)

    game('ccmas518-m1-minimax.svg', 'Minimax for three moves', [[3, 12], [8, 2], [4, 6]], 560, 235)
    game('ccmas518-m2-alphabeta.svg', 'Alpha-beta pruning on nine values', [[6, 9, 7], [4, 8, 3], [7, 5, 9]], 640, 235, cut={4, 5, 8})
    game('ccmas518-m3-minimax.svg', 'A three-level minimax', [[[7, 3], [5, 9]], [[2, 8], [6, 1]]], 640, 320)

    s = Pic(560, 250, 'The search tree from S, two levels deep')
    pts = {'S': (280, 35), 'A': (170, 125), 'B': (420, 125)}
    kids = {'S': [('A', 170, 125), ('B', 420, 125)], 'A': [('B', 80, 215), ('G', 170, 215), ('S', 260, 215)], 'B': [('A', 370, 215), ('S', 470, 215)]}
    for p, cs in kids.items():
        for _, x, y in cs:
            s.line(*pts[p], x, y, INK, 1.8)
    s.circle(280, 35, 19, MINT, INK), s.t(280, 40, 'S')
    for cs in kids.values():
        for n, x, y in cs:
            s.circle(x, y, 19, {'S': MINT, 'G': WOOD}.get(n, SKY), INK), s.t(x, y + 5, n)
    s.save('ccmas518-m2-tree.svg', OUT)

    s = Pic(520, 330, 'Entropy of a coin')
    p = axes(s, 60, 280, 420, 230, (0, 1), (0, 1), (0, .2, .5, .8, 1), (0, .5, 1), 'probability of heads', 'entropy (bits)')
    curve(s, p, lambda q: entropy([q, 1 - q]), 0, 1, BLUE, 3)
    for x in (0, .5, 1):
        s.circle(*p(x, entropy([x, 1 - x])), 5.5, RED)
    s.t(p(.5, 1)[0] + 70, p(.5, 1)[1] - 12, 'highest: 1 bit', RED)
    s.save('ccmas518-m2-entropy.svg', OUT)

    s = Pic(460, 390, 'A new mango and the two class means')
    p = axes(s, 60, 335, 300, 300, (0, 10), (0, 10), range(0, 11, 2), range(0, 11, 2), 'sweetness', 'firmness')
    new = p(6, 4)
    for x, y, t, c in ((8, 3, 'ripe (8, 3)', GREEN), (3, 8, 'unripe (3, 8)', ORANGE)):
        s.line(*new, *p(x, y), c, 2, '5 4'), s.circle(*p(x, y), 8, c), s.t(p(x, y)[0], p(x, y)[1] + (26 if t[0] == 'r' else -16), t, c)
    s.circle(*new, 7, RED), s.t(new[0] - 12, new[1] + 20, 'new (6, 4)', RED, 14, 'end')
    s.save('ccmas518-m3-distance.svg', OUT)

    s = Pic(520, 235, 'The row of lights, step by step')
    for r, row in enumerate(lights([0, 0, 0, 1, 0, 0, 0], 3)):
        s.t(85, 57 + 48 * r, 'start' if r == 0 else f'step {r}', INK, 14, 'end')
        for i, v in enumerate(row):
            s.rect(110 + 54 * i, 34 + 48 * r, 46, 36, '#facc15' if v else '#e5e7eb', INK, 1.6)
    for i in range(7):
        s.t(133 + 54 * i, 24, str(i + 1), GREY, 13)
    s.save('ccmas518-m3-lights.svg', OUT)


if __name__ == '__main__':
    P = check()
    draw()
    drawn(P)
