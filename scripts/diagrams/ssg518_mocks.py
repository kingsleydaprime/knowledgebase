"""Draw the pictures for SSG 518 Mock Exams 2 onwards (the real SSG 503 papers), and check every number and mark in them.

    python3 scripts/diagrams/ssg518_mocks.py      # run from the vault root

The papers are old-unilag-systems-engineering/500l/ssg-518-mock-exam-2.md (2019/2020) and -3.md (2016/2017). Mock 1
(2025/2026) is checked by ai_question_bank.py, and Mocks 6 to 8 (ours) by ai_mocks.py.
Output: artificial-intelligence/images/ssg518-m*.svg.
"""
import heapq
import os
import re
import sys
from fractions import Fraction as Fr
from math import log2

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ai_games import alphabeta, leaves_seen, pruned  # noqa: E402
from ai_question_bank import PAPER_1920, TREE_1920, coin, crypt, nim_moves, nim_value, table_info  # noqa: E402
from artificial_intelligence import OUT  # noqa: E402
from svgkit import ACCENT, FONT, INK, PIX, TRUE, Svg, save_dot  # noqa: E402
from systems_simulation import Plot  # noqa: E402

DIR = 'old-unilag-systems-engineering/500l/'
SUN = '#fde68a'

# ================================================================ Mock 2 (2019/2020)

BLIND = {'A': [('B', 1), ('C', 4)], 'B': [('D', 5), ('E', 6)], 'C': [('F', 1), ('G', 2)]}      # goal F
SMART = {'A': [('B', 1), ('C', 2)], 'B': [('G1', 6)], 'C': [('G2', 3)]}                        # G1, G2: the goal by two routes
SMART_H = {'A': 3, 'B': 2, 'C': 3, 'G1': 0, 'G2': 0}
CROSSINGS = [(3, 3), (3, 1), (3, 2), (3, 0), (3, 1), (1, 1), (2, 2), (0, 2), (0, 3), (0, 1), (0, 2), (0, 0)]
NAMES = {(): 'A', (0,): 'B', (1,): 'C', (0, 0): 'D', (0, 1): 'E', (1, 0): 'F', (1, 1): 'G'}
NAMES.update({(i, j, k): 'HIJKLMNO'[4 * i + 2 * j + k] for i in (0, 1) for j in (0, 1) for k in (0, 1)})
ROADS = {('Hostel', 'Main gate'): 5, ('Main gate', 'Class'): 15, ('Hostel', 'Library'): 8, ('Library', 'Class'): 7}


def visit(tree, key, goal):
    """Expand nodes in the order given by key(count, depth, g, name); stop when a goal is expanded. Returns [(name, g)]."""
    out, n = [], 0
    front = [(key(0, 0, 0, 'A'), 'A', 0, 0)]
    while front:
        _, name, g, d = heapq.heappop(front)
        out.append((name, g))
        if name in goal:
            return out
        for kid, cost in tree.get(name, []):
            n += 1
            heapq.heappush(front, (key(n, d + 1, g + cost, kid), kid, g + cost, d + 1))
    raise AssertionError('no goal')


def tree_panel(s, x0, tree, pos, order, goal, head, foot, extra=None):
    """One small tree with the visiting number of each expanded node written beside it."""
    s.text(x0 + 105, 26, head, size=14, weight='bold')
    num = {name: i for i, (name, _) in enumerate(order, 1)}
    for par, ks in tree.items():
        for kid, cost in ks:
            (x1, y1), (x2, y2) = pos[par], pos[kid]
            s.line(x0 + x1, y1, x0 + x2, y2, width=2)
            mx, my = x0 + (x1 + x2) / 2, (y1 + y2) / 2
            s.rect(mx - 9, my - 9, 18, 17, '#ffffff')
            s.text(mx, my + 5, cost, size=12)
    for name, (x, y) in pos.items():
        done = name in num
        s.circle(x0 + x, y, 17, SUN if name in goal else '#dbeafe' if done else '#ffffff', INK)
        s.text(x0 + x, y + 5, name[0], size=14, weight='bold')
        if done:
            s.text(x0 + x + 21, y - 10, num[name], size=14, color=TRUE, weight='bold', anchor='start')
        if extra:
            side = 1 if x > 105 else -1
            s.text(x0 + x + 22 * side, y + 8, extra[name], size=12, anchor='start' if side > 0 else 'end')
    s.text(x0 + 105, 246, foot, size=13, color=ACCENT, weight='bold')


def blind_methods():
    pos = {'A': (105, 60), 'B': (55, 125), 'C': (155, 125), 'D': (25, 195), 'E': (80, 195), 'F': (130, 195), 'G': (185, 195)}
    orders = [visit(BLIND, k, 'F') for k in (lambda n, d, g, m: (d, n), lambda n, d, g, m: (-d, n), lambda n, d, g, m: (g, m))]
    assert [''.join(n for n, _ in o) for o in orders] == ['ABCDEF', 'ABDECF', 'ABCF']
    assert orders[2] == [('A', 0), ('B', 1), ('C', 4), ('F', 5)]
    s = Svg(700, 280, 'One tree searched three ways, goal F. Breadth-first visits A B C D E F, depth-first A B D E C F, and '
                      'uniform-cost A B C F at costs 0, 1, 4 and 5')
    for i, (head, o) in enumerate(zip(('Breadth-first', 'Depth-first', 'Uniform-cost'), orders)):
        tree_panel(s, 12 + 230 * i, BLIND, pos, o, 'F', head, ', '.join(n for n, _ in o))
    s.text(350, 270, 'red = order of visiting, on a line = cost of the step, yellow = goal', size=12, color='#374151')
    s.save('ssg518-m2-blind-methods.svg', OUT)


def heuristic_methods():
    pos = {'A': (105, 60), 'B': (75, 125), 'C': (145, 125), 'G1': (75, 195), 'G2': (145, 195)}
    h = SMART_H
    greedy = visit(SMART, lambda n, d, g, m: (h[m], n), ('G1', 'G2'))
    star = visit(SMART, lambda n, d, g, m: (g + h[m], n), ('G1', 'G2'))
    assert greedy == [('A', 0), ('B', 1), ('G1', 7)] and star == [('A', 0), ('B', 1), ('C', 2), ('G2', 5)]
    assert all(h[a] <= c + h[b] for a, ks in SMART.items() for b, c in ks)                   # consistent, so A* is right
    s = Svg(700, 280, 'Three heuristic methods. Greedy best-first follows the smallest h and reaches the goal at cost 7; A star '
                      'follows the smallest g plus h and reaches it at cost 5; hill climbing stops on a small peak below the '
                      'highest one')
    tree_panel(s, 12, SMART, pos, greedy, ('G1', 'G2'), 'Greedy: smallest h', 'path cost 1 + 6 = 7', {k: f'h = {v}' for k, v in h.items()})
    f = {'A': '0 + 3 = 3', 'B': '1 + 2 = 3', 'C': '2 + 3 = 5', 'G1': '7 + 0 = 7', 'G2': '5 + 0 = 5'}
    tree_panel(s, 242, SMART, pos, star, ('G1', 'G2'), 'A*: smallest f = g + h', 'path cost 2 + 3 = 5', f)
    x0 = 480
    s.text(x0 + 100, 26, 'Hill climbing: go uphill', size=14, weight='bold')
    s.line(x0, 210, x0 + 205, 210, width=2)
    s.path(f'M {x0} 195 C {x0 + 30} 190 {x0 + 35} 125 {x0 + 60} 125 C {x0 + 85} 125 {x0 + 85} 180 {x0 + 105} 180 '
           f'C {x0 + 130} 180 {x0 + 125} 65 {x0 + 155} 65 C {x0 + 185} 65 {x0 + 180} 195 {x0 + 205} 197', PIX, 3)
    s.circle(x0 + 18, 183, 6, INK)
    s.text(x0 + 26, 203, 'start', size=12, anchor='start')
    s.circle(x0 + 60, 125, 7, TRUE)
    s.text(x0 + 60, 110, 'stops here', size=12, color=TRUE, weight='bold')
    s.circle(x0 + 155, 65, 7, ACCENT)
    s.text(x0 + 155, 52, 'best', size=12, color=ACCENT, weight='bold')
    s.text(x0 + 100, 246, 'stuck on a local maximum', size=13, color=ACCENT, weight='bold')
    s.text(350, 270, 'red = order of visiting, on a line = cost of the step, yellow = goal', size=12, color='#374151')
    s.save('ssg518-m2-heuristic-methods.svg', OUT)


def crossings():
    s = Svg(640, 470, 'The eleven crossings of the missionaries and cannibals, one row for each state from the start, with '
                      'everyone on the start bank, to the end, with everyone on the far bank')
    s.text(150, 24, 'Start bank', size=14, weight='bold')
    s.text(490, 24, 'Far bank', size=14, weight='bold')

    def people(x, y, m, c):
        for i in range(m):
            s.path(f'M {x + 22 * i} {y + 7} l 14 0 l -7 -15 Z', PIX, 1, fill=PIX)
        for i in range(c):
            s.circle(x + 22 * (3 + i) + 14, y, 7, '#ea580c')
    for k, (m, c) in enumerate(CROSSINGS):
        y = 48 + 34 * k
        for a, b in ((m, c), (3 - m, 3 - c)):
            assert a == 0 or a >= b, (k, a, b)                                              # nobody is eaten
        if k:
            pm, pc = CROSSINGS[k - 1]
            dm, dc = abs(pm - m), abs(pc - c)
            assert 1 <= dm + dc <= 2 and ((m <= pm and c <= pc) if k % 2 else (m >= pm and c >= pc)), k
            arrow = '→' if k % 2 else '←'
            who = ' '.join(['M'] * dm + ['C'] * dc)
            s.text(322, y - 13, f'{k}: {arrow} {who}', size=12, weight='bold', color=ACCENT if k % 2 else TRUE)
        s.rect(262, y - 9, 120, 18, '#dbeafe')
        bx = 372 if k % 2 else 272
        s.path(f'M {bx - 9} {y - 3} l 18 0 l -4 9 l -10 0 Z', INK, 1, fill='#92400e')
        people(80, y, m, c)
        people(410, y, 3 - m, 3 - c)
    s.text(320, 458, 'triangle = missionary (M), circle = cannibal (C), brown = where the boat is', size=12, color='#374151')
    s.save('ssg518-m2-crossings.svg', OUT)


def letter_tree(name, title, solved):
    v, log = alphabeta(TREE_1920)
    cut = pruned(log)
    val = {e[1]: e[-1] for e in log if e[0] == 'node'} if solved else {}
    lines = ['digraph { bgcolor="white"; pad=0.2; nodesep=0.3; ranksep=0.45;',
             f'node [fontname="{FONT}", fontsize=14, style=filled, color="{INK}"];', f'edge [color="{INK}", dir=none, fontname="{FONT}", fontsize=13];']

    def add(node, path):
        gone = solved and any(path[:len(q)] == q for q in cut)
        leaf = not isinstance(node, list)
        lab = NAMES[path] + (f'\\n{node}' if leaf else f'\\n{val[path]}' if path in val else '')
        shape = 'plaintext' if leaf else 'box' if len(path) % 2 == 0 else 'circle'
        fill = '#e5e7eb' if gone else '#ffffff' if leaf else '#dbeafe' if len(path) % 2 == 0 else SUN
        lines.append(f'{NAMES[path]} [label="{lab}", shape={shape}, fillcolor="{fill}"' + (', fontcolor="#6b7280"' if gone else '') + '];')
        if path:
            kind = {(0, 1, 1): 'beta cut', (1, 1): 'alpha cut'}.get(path) if solved else None
            lines.append(f'{NAMES[path[:-1]]} -> {NAMES[path]}'
                         + (f' [label="  {kind}", style=dashed, color="{TRUE}", fontcolor="{TRUE}"]' if kind else '') + ';')
        if not leaf:
            for i, kid in enumerate(node):
                add(kid, path + (i,))
    add(TREE_1920, ())
    save_dot('\n'.join(lines + ['}']), name, title, OUT)


def check_mock2(text):
    v, log = alphabeta(TREE_1920)
    assert v == 6 and leaves_seen(log) == [6, 5, 8, 2, 1]
    assert [NAMES[p] for p in pruned(log)] == ['K', 'G']
    assert crypt(['BASE', 'BALL'], 'GAMES') == [{'A': 4, 'B': 7, 'E': 3, 'G': 1, 'L': 5, 'M': 9, 'S': 8}]
    left = []                                                       # the two tables of B, A and M in Step 3
    for c3 in (0, 1):
        for b in range(5, 10):
            a = 2 * b + c3 - 10
            m = 2 * a + 1 - 10 * c3
            if (2 * a + 1 >= 10) == bool(c3) and 0 <= a <= 9 and len({a, b, m, 5, 1}) == 5:
                left.append((c3, b, a, m))
    assert left == [(0, 7, 4, 9)]
    half = {(x, y): p / 2 for x, y, p in PAPER_1920}
    assert sum(p for *_, p in PAPER_1920) == 2
    _, px, py, hx, hy, hxy, i = table_info(half)
    assert [round(z, 4) for z in (hx, hy, hxy, hxy - hx, hxy - hy, i)] == [1.2261, 2.0888, 2.8125, 1.5864, 0.7237, 0.5024]
    for x, y, p in PAPER_1920:
        n = p / 2
        x, y = x.replace('*', '\\*'), y.replace('*', '\\*')
        assert f'| {x} | {y} | {p} | {n} | {float(-n) * log2(n):.5f} |' in text, (x, y)
    for name, ps in (('X', px), ('Y', py)):
        for k, p in ps.items():
            k = k.replace('*', '\\*')
            assert f'| ${name}$ = {k} | {p} | {float(-p) * log2(p):.4f} |' in text, (name, k, p)
    nim = re.findall(r'^\| ([\d-]+) \| (MIN|MAX) \| .* \| \*?\*?([01])\*?\*? \|$', text, re.M)
    seen, todo = {}, [((7,), 'MIN')]
    while todo:
        st, who = todo.pop()
        if (st, who) not in seen:
            seen[st, who] = nim_value(st, who)
            todo += [(k, 'MAX' if who == 'MIN' else 'MIN') for k in nim_moves(st)]
    got = {(tuple(int(n) for n in a.split('-')), w): int(u) for a, w, u in nim}
    assert got == seen, (got.items() ^ seen.items())
    assert ROADS['Hostel', 'Library'] + ROADS['Library', 'Class'] == 15 and ROADS['Hostel', 'Main gate'] + ROADS['Main gate', 'Class'] == 20


# ================================================================ Mock 3 (2016/2017)

LINE = (-12, 2, 3)                                                  # w0, w1, w2
LEFT = [(1, 1), (2, 1.6), (1, 2.4), (3, 0.8)]
RIGHT = [(5, 4), (3.6, 4.4), (5.4, 2.8), (4.6, 5)]
COINS = [(0.5, 1.0), (0.7, 0.881), (0.9, 0.469), (1.0, 0.0)]


def score(x, y):
    return LINE[0] + LINE[1] * x + LINE[2] * y


def coin_curve():
    s = Svg(600, 380, 'Entropy of a coin against the probability of heads: an arch, highest at 1 bit when the coin is fair, '
                      '0.881 at 0.7, 0.469 at 0.9 and 0 at 1')
    p = Plot(s, 70, 40, 480, 270, 0, 1, 0, 1.1)
    p.axes([0, .25, .5, .75, 1], [0, .25, .5, .75, 1], 'probability of heads', 'entropy (bits)')
    p.curve([(0, 0)] + [(k / 200, coin(k / 200)) for k in range(1, 200)] + [(1, 0)], PIX, width=3)
    for x, h in COINS:
        assert round(coin(x) if x < 1 else 0, 3) == h
        p.dot(x, h, ACCENT if x == .5 else TRUE, 6)
        a, b = p.P(x, h)
        lab = {.5: 'fair coin: 1 bit', .7: '0.7: 0.881', .9: '0.9: 0.469', 1: 'always heads: 0'}[x]
        s.text(a - 12 if x == 1 else a + (0 if x == .5 else 12), b - 12 if x in (.5, 1) else b, lab, size=13,
               weight='bold', color=ACCENT if x == .5 else TRUE, anchor='middle' if x == .5 else 'end' if x == 1 else 'start')
    s.save('ssg518-m3-coin.svg', OUT)


def cross(s, x, y, color):
    s.line(x - 6, y - 6, x + 6, y + 6, color=color, width=3)
    s.line(x - 6, y + 6, x + 6, y - 6, color=color, width=3)


def separable():
    s = Svg(700, 350, 'Left: two classes that one straight line can separate. Right: the XOR points, where the two crosses and '
                      'the two dots sit at opposite corners and no single line can separate them')
    p = Plot(s, 60, 50, 270, 230, 0, 6, 0, 6)
    p.axes([0, 2, 4, 6], [0, 2, 4, 6], 'x₁', 'x₂')
    s.text(195, 28, 'Linearly separable', size=14, weight='bold')
    assert all(score(*q) < 0 for q in LEFT) and all(score(*q) > 0 for q in RIGHT)
    for q in LEFT:
        p.dot(*q, PIX, 6)
    for q in RIGHT:
        cross(s, *p.P(*q), '#ea580c')
    p.curve([(0, 4), (6, 0)], ACCENT, width=3)
    p = Plot(s, 400, 50, 270, 230, -.5, 1.5, -.5, 1.5)
    p.axes([0, 1], [0, 1], 'x₁', 'x₂')
    s.text(535, 28, 'Not linearly separable: XOR', size=14, weight='bold')
    for a in (0, 1):
        for b in (0, 1):
            x, y = p.P(a, b)
            if a ^ b:
                cross(s, x, y, '#ea580c')
            else:
                p.dot(a, b, PIX, 7)
            s.text(x + 12, y - 8, f'({a}, {b})', size=12, anchor='start')
    s.text(350, 340, 'dot = class 0, cross = class 1', size=12, color='#374151')
    s.save('ssg518-m3-separable.svg', OUT)


def line_picture():
    s = Svg(600, 390, 'The line x2 = 4 minus two thirds of x1. It meets the x2 axis at 4 and falls 2 for every 3 across. '
                      'The point (5, 4) is on the positive side and (1, 1) on the negative side')
    p = Plot(s, 70, 40, 470, 280, 0, 7, 0, 6)
    p.axes(range(8), range(7), 'x₁', 'x₂')
    p.curve([(0, 4), (6, 0)], ACCENT, width=3)
    assert score(0, 4) == score(3, 2) == score(6, 0) == 0 and score(5, 4) == 10 and score(1, 1) == -7
    p.curve([(0, 4), (3, 4), (3, 2)], '#374151', width=2, dash='5 4')
    x, y = p.P(1.5, 4)
    s.text(x, y - 8, '3 across', size=12)
    x, y = p.P(3, 3)
    s.text(x + 8, y + 4, '2 down', size=12, anchor='start')
    p.dot(0, 4, TRUE, 6)
    x, y = p.P(0, 4)
    s.text(x + 10, y - 26, 'intercept: 4', size=13, weight='bold', color=TRUE, anchor='start')
    cross(s, *p.P(5, 4), '#ea580c')
    x, y = p.P(5, 4)
    s.text(x + 12, y - 14, '(5, 4): score 10, class 1', size=12, anchor='middle', color='#ea580c', weight='bold')
    p.dot(1, 1, PIX, 6)
    x, y = p.P(1, 1)
    s.text(x + 12, y + 4, '(1, 1): score −7, class 2', size=12, anchor='start', color=PIX, weight='bold')
    s.save('ssg518-m3-line.svg', OUT)


def small_game():
    tree = [[3, 5], [2, 9]]
    v, log = alphabeta(tree)
    assert v == 3 and leaves_seen(log) == [3, 5, 2] and pruned(log) == [(1, 1)]
    box = 'shape=box, fillcolor="#dbeafe"'
    ring = f'shape=circle, fillcolor="{SUN}"'
    save_dot(f'''digraph {{ bgcolor="white"; pad=0.2; nodesep=0.5; ranksep=0.4;
      node [fontname="{FONT}", fontsize=14, style=filled, color="{INK}"]; edge [color="{INK}", dir=none, fontname="{FONT}", fontsize=13];
      A [label="MAX\\n3", {box}]; B [label="MIN\\n3", {ring}]; C [label="MIN\\n2", {ring}];
      a [label="3", shape=plaintext, fillcolor="#ffffff"]; b [label="5", shape=plaintext, fillcolor="#ffffff"];
      c [label="2", shape=plaintext, fillcolor="#ffffff"]; d [label="9", shape=plaintext, fillcolor="#e5e7eb", fontcolor="#6b7280"];
      A -> B; A -> C; B -> a; B -> b; C -> c; C -> d [label="  cut", style=dashed, color="{TRUE}", fontcolor="{TRUE}"]; }}''',
             'ssg518-m3-minimax.svg', 'A small game tree. MIN takes 3 from 3 and 5, and 2 from 2 and 9, so MAX takes 3. '
             'Alpha-beta cuts the leaf 9', OUT)


def check_mock3(text):
    for m, n in ((10, 60466176), (20, 3656158440062976)):
        assert 6 ** m == n and f'{n:,}' in text
    assert (6 ** 11 - 1) // 5 == sum(6 ** k for k in range(11)) == 72559411 and '72,559,411' in text
    assert (6 ** 3 - 1) / 5 == 1 + 6 + 36 == 43
    assert round(6 ** 10 / 1e6) == 60 and round(6 ** 20 / 1e6 / 3.15576e7) == 116
    assert crypt(['RED', 'ROE'], 'DEER') == [{'D': 1, 'E': 8, 'O': 0, 'R': 9}]
    fact = 1
    for k in range(1, 21):
        fact *= k
        if k == 10:
            assert fact == 3628800 and '3{,}628{,}800' in text
    assert fact == 2432902008176640000 and round(fact / 1e6 / 3.15576e7, -3) == 77000
    for n in (10, 20, 30):
        assert f'| {n} | {n * n} | {2 ** n:,} |' in text, n
    assert (round(log2(.9), 4), round(log2(.1), 4), round(coin(.9), 4)) == (-.152, -3.3219, .469)
    assert (round(.9 * log2(.9), 4), round(.1 * log2(.1), 4)) == (-.1368, -.3322)
    for a in (0, 1):
        for b in (0, 1):
            assert (a + b - 2 * a * b > .5) == bool(a ^ b)
            assert f'| {a} | {b} | {a ^ b} | {a * b} | {a + b - 2 * a * b} |' in text


# ================================================================ the paper itself

def check_paper(name, minutes, choose, total, marks):
    with open(DIR + name) as f:
        text = f.read()
    for bit in (f'minutes: {minutes}\n', f'choose: {choose}\n', f'out of {total} marks', f'**{minutes // 60} hours**'):
        assert bit in text, bit
    qs = re.split(r'^## (?:Question \d|About.*)\n', text, flags=re.M)[1:]
    got = [[int(m) for m in re.findall(r'<!-- q: [^\n]*marks="(\d+)"', q)] for q in qs]
    assert got == marks + [[]], got
    ids = re.findall(r'<!-- q: \w+ id="([0-9a-f]{8})"', text)
    assert len(ids) == len(set(ids)) == sum(map(len, marks)), 'question ids'
    parts = re.findall(r'marks="(\d+)" -->\n(.*?)<details><summary>Solution</summary>(.*?)</details>', text, re.S)
    assert len(parts) == len(ids)
    for m, body, sol in parts:
        assert re.findall(r'\((\d+) marks?\)', body) == [m], body[:80]
        given = [int(x) for x in re.findall(r'\((\d+) marks?[):]', sol)]
        assert sum(given) == int(m), (body[:80], given)
        assert '**Revise:**' in sol, body[:80]
        for block in re.findall(r'\\begin\{aligned\}\n(.*?)\n\\end', sol, re.S):
            lines = block.split('\n')
            if '&&' in block:
                assert '&&' not in lines[-1] and all('&&' in ln for ln in lines[:-1]), lines   # the answer has no note
    assert not re.search(r'\\\\[a-zA-Z]', text), 'doubled backslash'
    for img in re.findall(r'\]\(\.\./\.\./([^)]+\.svg)\)', text):
        assert os.path.exists(img), img
    for link in re.findall(r'\[\[([^|\]#]+)', text):
        assert os.path.exists(link + '.md'), link
    return text


if __name__ == '__main__':
    blind_methods()
    heuristic_methods()
    crossings()
    letter_tree('ssg518-m2-tree.svg', 'The 2019/2020 game tree. A is the root, a square; B and C are circles; D, E, F and G are '
                'squares; the leaves H to O are 6, 5, 8, 10, 2, 1, 15 and 18', False)
    letter_tree('ssg518-m2-alpha-beta.svg', 'The 2019/2020 game tree solved with alpha-beta: D is 6, E is 8, B is 6, F is 2, C is '
                '2 and A is 6. K is cut off at E (a beta cut) and G, with N and O, at C (an alpha cut)', True)
    check_mock2(check_paper('ssg-518-mock-exam-2.md', 120, 3, 60, [[3, 5, 4, 8], [2, 15, 3], [2, 8, 1, 4, 5], [1, 12, 7], [5, 3, 3, 9]]))
    for draw in (coin_curve, separable, line_picture, small_game):
        draw()
    check_mock3(check_paper('ssg-518-mock-exam-3.md', 180, 4, 100, [
        [5, 10, 7, 3, 3, 3, 3], [6, 8, 2, 2, 2, 2], [8, 4, 10], [6, 5, 7, 4], [6, 8, 8], [4, 8, 4, 6]]))
    print('all SSG 518 Mock 2 and 3 numbers check out')
