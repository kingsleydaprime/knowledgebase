"""Check every number in the lessons written to close the 100-level topic gaps, then draw their pictures.

    python3 scripts/diagrams/gaps_100l.py      # run from the vault root

Lessons: mathematics/02-discrete-math/05-induction-and-recursion.md (worked examples 1-3 and the quiz),
mathematics/02-discrete-math/12-ordinals-and-transfinite-induction.md, and
operations-research/03-the-geometry-of-linear-programs.md (minimising). Each answer is worked out here,
then looked for in the lesson, so a changed answer fails here.
Output: mathematics/images/ind-*.svg, ord-*.svg; operations-research/images/lp-min-*.svg.
"""
import math
import os
import sys
from fractions import Fraction as F

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from inequalities import BLUE, GREEN, ORANGE, Graph, vertices  # noqa: E402
from svgkit import INK, Svg  # noqa: E402

IND = 'mathematics/02-discrete-math/05-induction-and-recursion.md'
ORD = 'mathematics/02-discrete-math/12-ordinals-and-transfinite-induction.md'
LP = 'operations-research/03-the-geometry-of-linear-programs.md'
FOUND = 0


def look(path, *texts):
    global FOUND
    body = open(path).read()
    for t in texts:
        assert t in body, (path, t)
        FOUND += 1


# ------------------------------------------------------------------ induction
def check_induction():
    # worked example 1: 1x2 + 2x3 + ... + n(n+1) = n(n+1)(n+2)/3
    for n in range(1, 60):
        assert sum(k * (k + 1) for k in range(1, n + 1)) == n * (n + 1) * (n + 2) // 3
    assert [n * (n + 1) * (n + 2) // 3 for n in range(1, 6)] == [2, 8, 20, 40, 70]
    # worked example 2: 5^n - 1 is a multiple of 4
    for n in range(1, 60):
        assert (5 ** n - 1) % 4 == 0
    assert [(5 ** n - 1) // 4 for n in range(1, 5)] == [1, 6, 31, 156]
    # the step: 5(4m + 1) - 1 = 20m + 4 = 4(5m + 1)
    for m in range(50):
        assert 5 * (4 * m + 1) - 1 == 4 * (5 * m + 1)
    # worked example 3: n! > 2^n from n = 4 on, and not before
    assert [math.factorial(n) > 2 ** n for n in range(1, 4)] == [False, False, False]
    assert all(math.factorial(n) > 2 ** n for n in range(4, 40))
    # quiz
    for m in range(50):
        assert 6 * (5 * m + 1) - 1 == 5 * (6 * m + 1)
    assert min(n for n in range(1, 30) if all(math.factorial(k) > 3 ** k for k in range(n, 40))) == 7
    assert math.factorial(6) == 720 and 3 ** 6 == 729 and math.factorial(7) == 5040 and 3 ** 7 == 2187
    assert min(n for n in range(1, 30) if all(2 ** k > k * k for k in range(n, 60))) == 5
    for n in range(1, 40):
        assert sum(2 ** k for k in range(n)) == 2 ** n - 1
    look(IND, r'\frac{n(n + 1)(n + 2)}{3}', '= 4(5m + 1)', '24 > 16', 'answer="7"', 'answer="5"', 'answers="6m + 1|6m+1"')


# ------------------------------------------------------------------ ordinals, written as Cantor normal form pairs
# an ordinal below w^2 is (a, b) meaning w*a + b
def succ(o):
    return (o[0], o[1] + 1)


def add(x, y):
    """x + y for ordinals below w^2: if y has a w part, the finite end of x is swallowed."""
    if y[0] == 0:
        return (x[0], x[1] + y[1])
    return (x[0] + y[0], y[1])


def countdown(start, choices):
    """Step down one at a time; at a limit (b == 0, a > 0) jump to w*(a-1) + the next choice."""
    o, steps, path = start, 0, [start]
    choices = list(choices)
    while o != (0, 0):
        o = (o[0] - 1, choices.pop(0)) if o[1] == 0 else (o[0], o[1] - 1)
        steps += 1
        path.append(o)
    return steps, path


def check_ordinals():
    W = (1, 0)
    assert add((0, 1), W) == W                       # 1 + w = w
    assert add(W, (0, 1)) == (1, 1) != W             # w + 1 is bigger
    assert add((0, 5), W) == W and add(W, (0, 5)) == (1, 5)
    assert add(W, W) == (2, 0)                       # w + w = w2
    assert add((1, 3), (1, 0)) == (2, 0)             # (w + 3) + w = w2
    for a in range(4):
        for b in range(6):
            assert add((0, 0), (a, b)) == (a, b)     # 0 + x = x
    steps, path = countdown((2, 0), [3, 4])
    assert steps == 9, steps
    assert path == [(2, 0), (1, 3), (1, 2), (1, 1), (1, 0), (0, 4), (0, 3), (0, 2), (0, 1), (0, 0)]
    assert countdown((1, 2), [1000000])[0] == 1000003
    assert countdown((2, 0), [0, 0])[0] == 2
    look(ORD, '1 + \\omega = \\omega', '9 steps', '1{,}000{,}003', 'answer="2"', 'answer="9"', 'answer="1000003"')


# ------------------------------------------------------------------ minimising an LP
IRON = (-1, -1, -6)   # x + y >= 6, written as -x - y <= -6
ZINC = (-2, -1, -8)   # 2x + y >= 8
MIN = [IRON, ZINC, (-1, 0, 0), (0, -1, 0)]


def check_lp():
    assert vertices(MIN) == {(0, 8), (2, 4), (6, 0)}
    cost = {p: 50 * p[0] + 30 * p[1] for p in vertices(MIN)}
    assert cost == {(0, 8): 240, (2, 4): 220, (6, 0): 300}
    # quiz: 2x + y >= 10, x + 3y >= 15, cost 4x + 5y (corners (0, 10), (3, 4), (15, 0))
    q = [(-2, -1, -10), (-1, -3, -15), (-1, 0, 0), (0, -1, 0)]
    assert vertices(q) == {(0, 10), (3, 4), (15, 0)}
    assert min(4 * x + 5 * y for x, y in vertices(q)) == 32
    look(LP, '(2, 4)', '220', '240', '300', 'answer="32"')


# ------------------------------------------------------------------ pictures
def bars(name, title, rows, note, out='mathematics/images', top=None):
    """rows: (label, value, text on the bar, colour)."""
    w, h = 560, 300
    s = Svg(w, h, title)
    top = top or max(v for _, v, _, _ in rows)
    base, left, bw = h - 46, 50, (w - 80) / len(rows)
    s.line(left - 10, base, w - 20, base, width=1.6)
    for i, (lab, v, txt, col) in enumerate(rows):
        x = left + i * bw + bw * 0.15
        hh = (base - 50) * v / top
        s.rect(x, base - hh, bw * 0.7, hh, col, opacity=0.85)
        s.text(x + bw * 0.35, base - hh - 8, txt, size=13, weight='600')
        s.text(x + bw * 0.35, base + 20, lab, size=13, color='#374151')
    s.text(w / 2, 24, note, size=13, color='#374151')
    s.save(name, out)


def draw_induction():
    bars('ind-ex1-sums.svg', 'The sums 1×2 + 2×3 + … + n(n+1)',
         [(f'n = {n}', n * (n + 1) * (n + 2) // 3, str(n * (n + 1) * (n + 2) // 3), BLUE) for n in range(1, 6)],
         'Each bar adds one more term; the formula n(n+1)(n+2)/3 gives the same height')
    bars('ind-ex2-fives.svg', '5^n − 1 is always 4 times a whole number',
         [(f'n = {n}', 5 ** n - 1, f'{5 ** n - 1} = 4×{(5 ** n - 1) // 4}', ORANGE) for n in range(1, 5)],
         '5^n − 1 for n = 1 to 4')
    w, h = 560, 320
    s = Svg(w, h, 'n! against 2^n')
    base, left, bw = h - 46, 50, (w - 80) / 6
    s.line(left - 10, base, w - 20, base, width=1.6)
    top = math.log10(720) + 0.3
    for i, n in enumerate(range(1, 7)):
        for j, (v, col) in enumerate(((math.factorial(n), BLUE), (2 ** n, ORANGE))):
            x = left + i * bw + 6 + j * (bw - 12) / 2
            hh = (base - 50) * (math.log10(v) + 0.3) / top
            s.rect(x, base - hh, (bw - 16) / 2, hh, col, opacity=0.85)
            s.text(x + (bw - 16) / 4, base - hh - 6, str(v), size=11, weight='600')
        s.text(left + i * bw + bw / 2, base + 20, f'n = {n}', size=13, color='#374151')
    s.text(w / 2, 22, 'blue: n!    orange: 2^n    (heights on a log scale)', size=13, color='#374151')
    s.line(left + 3 * bw - 2, 40, left + 3 * bw - 2, base, color=GREEN, width=2, dash='6 4')
    s.text(left + 3 * bw + 6, 52, 'from n = 4, n! wins', size=13, color=GREEN, anchor='start', weight='600')
    s.save('ind-ex3-factorial.svg', 'mathematics/images')


def ladder(s, y, x0, x1, label, col):
    """0, 1, 2, ... squeezed towards the right end, which is the limit."""
    for k in range(40):
        x = x1 - (x1 - x0) * 0.62 ** k
        s.line(x, y - 9 * 0.9 ** k, x, y + 9 * 0.9 ** k, color=col, width=2 * 0.93 ** k + 0.4)
        if k < 4:
            s.text(x, y + 26, label(k), size=13, color=INK)


def draw_ordinals():
    w, h = 620, 150
    s = Svg(w, h, 'The ordinals up to ω·2')
    y = 70
    s.line(30, y, 600, y, color='#9ca3af', width=1.2)
    ladder(s, y, 30, 300, lambda k: str(k), BLUE)
    s.add(f'<circle cx="300" cy="{y}" r="7" fill="{GREEN}"/>')
    s.text(300, y - 18, 'ω', size=16, color=GREEN, weight='700')
    ladder(s, y, 300, 570, lambda k: f'ω+{k}' if k else '', ORANGE)
    s.add(f'<circle cx="570" cy="{y}" r="7" fill="{GREEN}"/>')
    s.text(570, y - 18, 'ω·2', size=16, color=GREEN, weight='700')
    s.text(310, 128, 'every whole number comes before ω; ω, ω+1, ω+2, … come before ω·2', size=13, color='#374151')
    s.save('ord-ladder.svg', 'mathematics/images')

    steps, path = countdown((2, 0), [3, 4])
    names = {(2, 0): 'ω·2', (1, 0): 'ω'}
    nm = lambda o: names.get(o, f'ω+{o[1]}' if o[0] == 1 else str(o[1]))  # noqa: E731
    s = Svg(w, 130, 'A countdown from ω·2 that must end')
    gap = (w - 60) / (len(path) - 1)
    for i, o in enumerate(path):
        x = 30 + i * gap
        lim = o[1] == 0 and o[0] > 0
        s.add(f'<circle cx="{x:.1f}" cy="60" r="17" fill="{GREEN if lim else "#ffffff"}" stroke="{GREEN if lim else BLUE}" stroke-width="2.5"/>')
        s.text(x, 65, nm(o), size=12, color='#ffffff' if lim else INK, weight='700')
        if i:
            s.text(x - gap / 2, 38, 'you pick' if path[i - 1][1] == 0 else '−1', size=11,
                   color=ORANGE if path[i - 1][1] == 0 else '#6b7280')
    s.text(w / 2, 112, f'{steps} steps; at each green limit you choose how far down to jump', size=13, color='#374151')
    s.save('ord-countdown.svg', 'mathematics/images')


def draw_lp():
    s = Svg(560, 480, 'The cheapest mix of tablets')
    g = Graph(s, 40, 30, 480, 414, -1, 10, -1, 10)
    g.shade(MIN)
    g.grid()
    g.boundary(-1, -1, -6, BLUE)
    g.boundary(-2, -1, -8, ORANGE)
    g.boundary(50, 30, 220, GREEN, dash='7 5')
    for (x, y), dx, dy in (((0, 8), 10, -4), ((2, 4), 10, 4), ((6, 0), 6, -10)):
        g.dot(x, y, f'({x}, {y})', dx=dx, dy=dy)
    g.label(6.2, 1.4, 'iron: x + y = 6', BLUE)
    g.label(0.3, 9.3, 'zinc: 2x + y = 8', ORANGE)
    g.label(3.4, 1.0, 'cost 220', GREEN)
    g.label(5.5, 7.5, 'allowed: goes on for ever', INK)
    s.save('lp-min-tablets.svg', 'operations-research/images')


if __name__ == '__main__':
    check_induction()
    check_ordinals()
    check_lp()
    draw_induction()
    draw_ordinals()
    draw_lp()
    print(f'gaps_100l: all checks pass, {FOUND} answers found in the lessons')
