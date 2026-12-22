"""Draw the pictures for the SSG 438 lessons and check every number in them.

    python3 scripts/diagrams/bio_inspired_ssg438.py      # run from the vault root

Covers bio-inspired-computing 01 (emergence, cooperation, adaptation), 03 (biological and
artificial neurons), 07 (particle swarm optimisation) and 08 (teaching-learning-based
optimisation), and the SSG 438 question bank. Every worked-example, exercise and quiz figure
is asserted before anything is drawn. The convergence pictures come from short seeded runs of
the algorithms written here. No libraries needed.
Output: bio-inspired-computing/images/bi-*.svg.
"""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from svgkit import INK, PIX, TRUE, ACCENT, Svg  # noqa: E402
from systems_simulation import Plot  # noqa: E402

OUT = os.path.join('bio-inspired-computing', 'images')
ORANGE = '#f59e0b'
GREY = '#9ca3af'
PURPLE = '#7c3aed'


def close(a, b, tol=1e-9):
    return abs(a - b) <= tol


def r4(v):
    return tuple(round(x, 4) for x in v)


# ---------------------------------------------------------------- 07: particle swarm optimisation

def pso_velocity(v, x, pb, gb, w, c1, c2, r1, r2):
    return tuple(w * vi + c1 * a * (p - xi) + c2 * b * (g - xi)
                 for vi, xi, p, g, a, b in zip(v, x, pb, gb, r1, r2))


def sphere(x):
    return sum(t * t for t in x)


def check_07():
    # worked example 1: one particle, one update
    v = pso_velocity((0.5, 1.0), (3, -2), (2, -1), (1, 1), 0.7, 1.5, 1.5, (0.4, 0.6), (0.5, 0.2))
    assert r4(v) == (-1.75, 2.5)
    x = (3 - 1.75, -2 + 2.5)
    assert r4(x) == (1.25, 0.5)
    # worked example 2: pBest and gBest after the move (minimise x1^2 + x2^2)
    assert sphere((2, -1)) == 5 and sphere((1, 1)) == 2 and close(sphere(x), 1.8125)
    # worked example 3: three particles on f = (x - 2)^2, starting still, pBest = start
    f = lambda t: (t - 2) ** 2
    xs = [-4, 1, 4.5]
    assert [f(t) for t in xs] == [36, 1, 6.25]
    g = 1
    new = [t + 1.5 * r * (g - t) for t, r in zip(xs, (0.5, 0.3, 0.8))]
    assert r4(new) == (-0.25, 1.0, 0.3)
    assert r4([f(t) for t in new]) == (5.0625, 1.0, 2.89)
    # worked example 4: hitting the wall
    x4 = 4.6 + 0.9 * 1.0 + 1.5 * 0.7 * (4.8 - 4.6) + 1.5 * 0.9 * (4.9 - 4.6)
    v4 = 0.9 * 1.0 + 1.5 * 0.7 * 0.2 + 1.5 * 0.9 * 0.3
    assert round(v4, 3) == 1.515 and round(x4, 3) == 6.115
    # your turn
    vt = pso_velocity((0.2,), (1.0,), (1.5,), (3.0,), 0.9, 2, 2, (0.5,), (0.25,))
    assert r4(vt) == (1.68,) and round(1.0 + vt[0], 2) == 2.68
    # quiz
    assert r4(pso_velocity((1.0,), (2.0,), (2.0,), (2.0,), 0.8, 1.5, 1.5, (0.3,), (0.6,))) == (0.8,)
    assert r4(pso_velocity((0.0,), (0.0,), (1.0,), (2.0,), 0.5, 2, 2, (0.5,), (0.5,))) == (3.0,)
    return x


def run_pso(f, lo, hi, n=6, iters=30, seed=4, w=0.7, c=1.5):
    rnd = random.Random(seed)
    X = [[lo + rnd.random() * (hi - lo) for _ in range(2)] for _ in range(n)]
    V = [[0.0, 0.0] for _ in range(n)]
    P = [x[:] for x in X]
    G = min(P, key=f)[:]
    hist = [f(G)]
    for _ in range(iters):
        for i in range(n):
            for j in range(2):
                V[i][j] = (w * V[i][j] + c * rnd.random() * (P[i][j] - X[i][j])
                           + c * rnd.random() * (G[j] - X[i][j]))
                X[i][j] = min(hi, max(lo, X[i][j] + V[i][j]))
            if f(X[i]) < f(P[i]):
                P[i] = X[i][:]
        G = min(P + [G], key=f)[:]
        hist.append(f(G))
    return hist, G


# ---------------------------------------------------------------- 08: teaching-learning-based optimisation

def check_08():
    L = {1: (2, 3), 2: (-1, 4), 3: (1, -1), 4: (4, 2)}
    assert [sphere(v) for v in L.values()] == [13, 17, 2, 20]
    mean = tuple(sum(v[j] for v in L.values()) / 4 for j in range(2))
    assert mean == (1.5, 2.0)
    T = L[3]
    # worked example 1: teacher phase for learner 1, TF = 1, r = (0.5, 0.4)
    d1 = (0.5 * (T[0] - 1 * mean[0]), 0.4 * (T[1] - 1 * mean[1]))
    n1 = (2 + d1[0], 3 + d1[1])
    assert r4(d1) == (-0.25, -1.2) and r4(n1) == (1.75, 1.8) and round(sphere(n1), 4) == 6.3025
    # worked example 2: teacher phase for learner 4, TF = 2, r = (0.3, 0.5)
    d4 = (0.3 * (T[0] - 2 * mean[0]), 0.5 * (T[1] - 2 * mean[1]))
    n4 = (4 + d4[0], 2 + d4[1])
    assert r4(d4) == (-0.6, -2.5) and r4(n4) == (3.4, -0.5) and round(sphere(n4), 2) == 11.81
    # worked example 3: learner phase, learner 2 with partner 3 (the partner is better)
    n2 = (-1 + 0.6 * (1 - -1), 4 + 0.5 * (-1 - 4))
    assert r4(n2) == (0.2, 1.5) and round(sphere(n2), 2) == 2.29
    # worked example 4: learner 3 (better) with partner learner 1 (1.75, 1.8): rejected
    n3 = (1 + 0.9 * (1 - 1.75), -1 + 0.8 * (-1 - 1.8))
    assert r4(n3) == (0.325, -3.24) and round(sphere(n3), 2) == 10.6 and sphere(n3) > 2
    # bounding: x = 9 moved by +2.5 on [-10, 10] is clipped to 10
    assert min(10, 9 + 2.5) == 10
    # your turn: teacher phase, TF = 1, learner (3, 1), teacher (1, -1), mean (1.5, 2), r = (0.2, 0.5)
    ny = (3 + 0.2 * (1 - 1.5), 1 + 0.5 * (-1 - 2))
    assert r4(ny) == (2.9, -0.5) and round(sphere(ny), 2) == 8.66 and sphere(ny) < 10
    # quiz
    assert r4((5 + 0.4 * (2 - 2 * 3),)) == (3.4,)
    return L, n1, n4, n2, n3


def run_tlbo(f, lo, hi, n=6, iters=30, seed=7):
    rnd = random.Random(seed)
    X = [[lo + rnd.random() * (hi - lo) for _ in range(2)] for _ in range(n)]
    clip = lambda v: [min(hi, max(lo, t)) for t in v]
    hist = [min(f(x) for x in X)]
    for _ in range(iters):
        for i in range(n):
            T = min(X, key=f)
            M = [sum(x[j] for x in X) / n for j in range(2)]
            TF = rnd.choice((1, 2))
            new = clip([X[i][j] + rnd.random() * (T[j] - TF * M[j]) for j in range(2)])
            if f(new) < f(X[i]):
                X[i] = new
            k = rnd.choice([m for m in range(n) if m != i])
            s = 1 if f(X[i]) < f(X[k]) else -1
            new = clip([X[i][j] + s * rnd.random() * (X[i][j] - X[k][j]) for j in range(2)])
            if f(new) < f(X[i]):
                X[i] = new
        hist.append(min(f(x) for x in X))
    return hist, min(X, key=f)


# ---------------------------------------------------------------- pictures

def moves(name, title, pts, arrows, box, ticks, labels):
    """pts: [(x, y, colour)], arrows: [((x0, y0), (x1, y1), colour)], labels: [(x, y, text, colour, anchor)]."""
    s = Svg(560, 400, title)
    x0, x1, y0, y1 = box
    p = Plot(s, 70, 20, 440, 320, x0, x1, y0, y1)
    p.axes(ticks[0], ticks[1], 'x\u2081', 'x\u2082')
    for (a, b), (c, d), col in arrows:
        (X0, Y0), (X1, Y1) = p.P(a, b), p.P(c, d)
        s.line(X0, Y0, X1, Y1, color=col, width=2)
        L = math.hypot(X1 - X0, Y1 - Y0)
        ux, uy = (X1 - X0) / L, (Y1 - Y0) / L
        s.path(f'M {X1 - 10 * ux - 5 * uy:.1f} {Y1 - 10 * uy + 5 * ux:.1f} L {X1:.1f} {Y1:.1f} '
               f'L {X1 - 10 * ux + 5 * uy:.1f} {Y1 - 10 * uy - 5 * ux:.1f} Z', col, width=1, fill=col)
    for a, b, col in pts:
        p.dot(a, b, col, r=5.5)
    for a, b, t, col, anc in labels:
        s.text(*p.P(a, b), t, size=11, color=col, anchor=anc, weight='bold')
    s.save(name, OUT)


def convergence(name, title, hist, ylabel, note):
    s = Svg(560, 330, title)
    top = max(hist)
    k = 10 ** math.floor(math.log10(top))
    ymax = next(m * k for m in (1, 2, 5, 10) if m * k >= top)
    p = Plot(s, 80, 20, 440, 240, 0, len(hist) - 1, 0, ymax)
    step = 5
    p.axes(list(range(0, len(hist), step)), [round(ymax * j / 5, 6) for j in range(6)], 'iteration', ylabel,
           yfmt=lambda y: f'{y:g}')
    p.curve([(i, h) for i, h in enumerate(hist)], PIX)
    for i, h in enumerate(hist):
        p.dot(i, h, PIX, r=2.5)
    s.text(*p.P(len(hist) - 1, ymax * 0.9), note, size=11, anchor='end', color=ACCENT, weight='bold')
    s.save(name, OUT)


def pictures_07(x_new):
    moves('bi-07-we1-update.svg',
          'Worked example 1: the particle at (3, -2) is pulled by its own best (2, -1) and the swarm best (1, 1); '
          'with its old velocity it moves to (1.25, 0.5)',
          [(3, -2, INK), (2, -1, ORANGE), (1, 1, TRUE), (1.25, 0.5, PIX)],
          [((3, -2), (1.25, 0.5), PIX)], (-1, 4, -3, 2), ([-1, 0, 1, 2, 3, 4], [-3, -2, -1, 0, 1, 2]),
          [(3.08, -2.25, 'now (3, \u22122)', INK, 'start'), (2.1, -1.0, 'own best (2, \u22121)', '#b45309', 'start'),
           (1.0, 1.25, 'swarm best (1, 1)', TRUE, 'middle'), (1.1, 0.35, 'new (1.25, 0.5)', PIX, 'end')])
    moves('bi-07-we2-bests.svg',
          'Worked example 2: on f = x1 squared plus x2 squared, the new position (1.25, 0.5) scores 1.8125, better than '
          'the old own best (5) and the old swarm best (2), so it becomes both',
          [(2, -1, ORANGE), (1, 1, GREY), (1.25, 0.5, TRUE), (0, 0, ACCENT)],
          [], (-1, 3, -2, 2), ([-1, 0, 1, 2, 3], [-2, -1, 0, 1, 2]),
          [(2.1, -1.0, 'old own best, f = 5', '#b45309', 'start'), (1.1, 1.15, 'old swarm best, f = 2', '#6b7280', 'start'),
           (1.35, 0.42, 'new best of both, f = 1.8125', TRUE, 'start'), (0.05, -0.2, 'true minimum (0, 0)', ACCENT, 'start')])
    s = Svg(560, 220, 'Worked example 3: on f = (x - 2) squared, particle 1 jumps from -4 to -0.25 and particle 3 from 4.5 '
                      'to 0.3, both towards the swarm best at 1; particle 2 is the swarm best and stays')
    sx = lambda t: 50 + (t + 5) * 46
    s.line(sx(-5), 120, sx(5), 120, width=1.5)
    for t in range(-5, 6):
        s.line(sx(t), 115, sx(t), 125, width=1)
        s.text(sx(t), 142, str(t), size=11, color='#374151')
    s.line(sx(2), 100, sx(2), 135, color=ACCENT, width=2, dash='4 3')
    s.text(sx(2), 92, 'minimum at 2', size=11, color=ACCENT, weight='bold')
    for a, b, lab, y in ((-4, -0.25, 'particle 1', 70), (4.5, 0.3, 'particle 3', 55)):
        s.line(sx(a), y, sx(b), y, color=PIX, width=2)
        d = 1 if b > a else -1
        s.path(f'M {sx(b) - 10 * d} {y - 5} L {sx(b)} {y} L {sx(b) - 10 * d} {y + 5} Z', PIX, fill=PIX)
        s.circle(sx(a), y, 5, INK)
        s.text((sx(a) + sx(b)) / 2, y - 8, lab, size=11, color=PIX, weight='bold')
    s.circle(sx(1), 120, 6, TRUE, '#ffffff')
    s.text(sx(1), 175, 'particle 2 = swarm best, x = 1, f = 1', size=11, color=TRUE, weight='bold')
    s.text(280, 205, 'after one step: f = 5.06, 1, 2.89 (down from 36, 1, 6.25)', size=11)
    s.save('bi-07-we3-swarm.svg', OUT)
    s = Svg(560, 200, 'Worked example 4: the update would take the particle from 4.6 to 6.115, past the upper bound of 5, '
                      'so its position is clamped to 5')
    sx = lambda t: 60 + (t - 3) * 120
    s.line(sx(3), 110, sx(6.5), 110, width=1.5)
    for t in (3, 4, 5, 6):
        s.line(sx(t), 105, sx(t), 115, width=1)
        s.text(sx(t), 132, str(t), size=11, color='#374151')
    s.rect(sx(5), 60, sx(6.5) - sx(5), 70, '#fee2e2', opacity=0.7)
    s.line(sx(5), 55, sx(5), 135, color=TRUE, width=2.5)
    s.text(sx(5), 48, 'upper bound 5', size=11, color=TRUE, weight='bold')
    s.line(sx(4.6), 85, sx(6.115), 85, color=GREY, width=2, dash='5 4')
    s.circle(sx(6.115), 85, 5, GREY)
    s.text(sx(6.115), 75, '6.115 (outside)', size=11, color='#6b7280')
    s.circle(sx(4.6), 110, 5, INK)
    s.text(sx(4.6), 160, 'start 4.6', size=11)
    s.circle(sx(5), 110, 6, PIX, '#ffffff')
    s.text(sx(5) + 8, 160, 'clamped to 5', size=11, color=PIX, anchor='start', weight='bold')
    s.save('bi-07-we4-clamp.svg', OUT)


def pictures_08(L, n1, n4, n2, n3):
    moves('bi-08-we1-teacher.svg',
          'Teacher phase: the teacher (1, -1) pulls learner 1 from (2, 3) to (1.75, 1.8) and learner 4 from (4, 2) to '
          '(3.4, -0.5); the class mean is (1.5, 2)',
          [(2, 3, INK), (4, 2, INK), (-1, 4, INK), (1, -1, TRUE), (1.5, 2, ORANGE), (n1[0], n1[1], PIX), (n4[0], n4[1], PIX)],
          [((2, 3), n1, PIX), ((4, 2), n4, PIX)], (-2, 5, -2, 5), ([-2, -1, 0, 1, 2, 3, 4, 5], [-2, -1, 0, 1, 2, 3, 4, 5]),
          [(2.1, 3.15, 'learner 1 (2, 3)', INK, 'start'), (4.0, 2.25, 'learner 4', INK, 'middle'),
           (-0.9, 4.15, 'learner 2', INK, 'start'), (1.1, -1.35, 'teacher (1, \u22121)', TRUE, 'start'),
           (1.4, 2.25, 'mean (1.5, 2)', '#b45309', 'end'), (1.85, 1.5, '(1.75, 1.8)', PIX, 'start'),
           (3.5, -0.85, '(3.4, \u22120.5)', PIX, 'start')])
    moves('bi-08-we3-learner.svg',
          'Learner phase: learner 2 at (-1, 4) copies from its better partner (1, -1) and moves to (0.2, 1.5), score '
          '2.29; learner 3 tries to move away from a worse partner, lands at (0.325, -3.24), scores 10.6 and is rejected',
          [(-1, 4, INK), (1, -1, TRUE), (n2[0], n2[1], PIX), (1.75, 1.8, INK), (n3[0], n3[1], GREY)],
          [((-1, 4), n2, PIX), ((1, -1), n3, GREY)], (-2, 3, -4, 5), ([-2, -1, 0, 1, 2, 3], [-4, -2, 0, 2, 4]),
          [(-0.9, 4.2, 'learner 2 (\u22121, 4)', INK, 'start'), (1.1, -0.8, 'learner 3 (1, \u22121)', TRUE, 'start'),
           (0.35, 1.5, 'accepted (0.2, 1.5)', PIX, 'start'), (1.85, 1.9, 'partner (1.75, 1.8)', INK, 'start'),
           (0.45, -3.4, 'rejected (0.325, \u22123.24)', '#6b7280', 'start')])


# ---------------------------------------------------------------- AI 03/12: genetic algorithms by hand

OUT_GA = os.path.join('artificial-intelligence', '03-heuristic-search', 'images')
OUT_ML = os.path.join('machine-learning', 'images')


def decode(bits, lo, hi):
    return lo + (hi - lo) * int(bits, 2) / (2 ** len(bits) - 1)


def check_ga():
    # worked example 1
    assert int('10011', 2) == 19 and round(decode('10011', 1, 7), 4) == 4.6774
    # worked example 2: 1010|0110 with 0 <= x1 <= 3, -2 <= x2 <= 2; maximise f = x1^2 - x2 + 3
    x1, x2 = decode('1010', 0, 3), decode('0110', -2, 2)
    assert close(x1, 2.0) and close(x2, -0.4) and close(x1 ** 2 - x2 + 3, 7.4)
    # worked example 3: roulette wheel
    F = [7.4, 3.0, 5.6, 4.0]
    cum = [sum(F[:k + 1]) for k in range(4)]
    assert [round(c, 1) for c in cum] == [7.4, 10.4, 16.0, 20.0]
    pick = lambda R: next(k + 1 for k, c in enumerate(cum) if R * cum[-1] <= c + 1e-12)
    assert [pick(R) for R in (0.45, 0.83, 0.12, 0.61)] == [2, 4, 1, 3]
    # worked example 4: minimisation fitness 1/(1 + f)
    fs = [12, 5, 20]
    Fm = [1 / (1 + f) for f in fs]
    tot = sum(Fm)
    assert [round(v, 4) for v in Fm] == [0.0769, 0.1667, 0.0476] and round(tot, 4) == 0.2912
    assert [round(v / tot, 3) for v in Fm] == [0.264, 0.572, 0.164]
    # worked example 5: one-point crossover at 3, then mutation of bit 6 of child 1
    a, b = '10110010', '01101100'
    c1, c2 = a[:3] + b[3:], b[:3] + a[3:]
    assert (c1, c2) == ('10101100', '01110010')
    m = c1[:5] + ('0' if c1[5] == '1' else '1') + c1[6:]
    assert m == '10101000'
    # decimal coding
    assert (int('2507') / 100, int('1164') / 100) == (25.07, 11.64)
    # your turn: 01101 on 2 <= x <= 5
    assert int('01101', 2) == 13 and round(decode('01101', 2, 5), 3) == 3.258
    # quiz
    assert round(decode('111', -1, 1), 3) == 1.0 and round(decode('0000', 3, 9), 3) == 3.0
    assert round(decode('0101', 0, 15), 3) == 5.0
    return cum


def pictures_ga(cum):
    s = Svg(560, 170, 'Worked example 1: the 5-bit string 10011 is 19 out of a largest value of 31, so it sits 19/31 of '
                      'the way from 1 to 7, at x = 4.677')
    sx = lambda t: 50 + (t - 1) * 75
    s.line(sx(1), 90, sx(7), 90, width=1.5)
    for t in range(1, 8):
        s.line(sx(t), 85, sx(t), 95, width=1)
        s.text(sx(t), 112, str(t), size=11, color='#374151')
    s.text(sx(1), 135, '00000 \u2192 1', size=11, color='#374151')
    s.text(sx(7), 135, '11111 \u2192 7', size=11, color='#374151')
    s.circle(sx(4.6774), 90, 6, TRUE, '#ffffff')
    s.text(sx(4.6774), 70, '10011 = 19 \u2192 x = 1 + 6(19/31) = 4.677', size=12, color=TRUE, weight='bold')
    s.save('hs-ga11a-we1-decode.svg', OUT_GA)
    F = [7.4, 3.0, 5.6, 4.0]
    s = Svg(560, 330, 'Worked example 3: a roulette wheel with slices 7.4, 3.0, 5.6 and 4.0 out of 20; the pointer at '
                      '0.45 of the wheel (9.0) lands in chromosome 2, the one at 0.83 (16.6) in chromosome 4')
    cx, cy, r = 200, 165, 115
    cols = [PIX, ORANGE, ACCENT, PURPLE]
    start = 0.0
    for k, f in enumerate(F):
        a0, a1 = 2 * math.pi * start / 20, 2 * math.pi * (start + f) / 20
        large = 1 if a1 - a0 > math.pi else 0
        x0, y0 = cx + r * math.sin(a0), cy - r * math.cos(a0)
        x1, y1 = cx + r * math.sin(a1), cy - r * math.cos(a1)
        s.path(f'M {cx} {cy} L {x0:.1f} {y0:.1f} A {r} {r} 0 {large} 1 {x1:.1f} {y1:.1f} Z', '#ffffff', width=2,
               fill=cols[k])
        am = (a0 + a1) / 2
        s.text(cx + 0.62 * r * math.sin(am), cy - 0.62 * r * math.cos(am) + 4, f'C{k + 1}: {f}', size=12,
               color='#ffffff', weight='bold')
        start += f
    for R, lab in ((0.45, '0.45 \u2192 9.0'), (0.83, '0.83 \u2192 16.6')):
        a = 2 * math.pi * R
        s.line(cx, cy, cx + (r + 18) * math.sin(a), cy - (r + 18) * math.cos(a), color=INK, width=2.5)
        s.text(cx + (r + 30) * math.sin(a), cy - (r + 30) * math.cos(a) + 4, lab, size=11, weight='bold',
               anchor='start' if math.sin(a) > 0 else 'end')
    rows = [('C1', '0 to 7.4'), ('C2', '7.4 to 10.4'), ('C3', '10.4 to 16.0'), ('C4', '16.0 to 20.0')]
    s.text(450, 80, 'cumulative ranges', size=12, weight='bold')
    for k, (c, rng) in enumerate(rows):
        s.rect(385, 95 + 30 * k, 14, 14, cols[k])
        s.text(407, 107 + 30 * k, f'{c}: {rng}', size=12, anchor='start')
    s.save('hs-ga11a-we3-roulette.svg', OUT_GA)
    s = Svg(560, 260, 'Worked example 5: parents 10110010 and 01101100 are cut after bit 3 and swap tails, giving '
                      '10101100 and 01110010; mutation then flips bit 6 of the first child, giving 10101000')

    def row(y, bits, label, colours):
        s.text(30, y + 20, label, size=12, anchor='start', weight='bold')
        for k, ch in enumerate(bits):
            s.rect(200 + 36 * k, y, 32, 30, colours[k], stroke=INK, width=1)
            s.text(216 + 36 * k, y + 20, ch, size=14, weight='bold')
    A, B = '#dbeafe', '#fef3c7'
    row(20, '10110010', 'parent 1', [A] * 8)
    row(60, '01101100', 'parent 2', [B] * 8)
    s.line(200 + 36 * 3 - 2, 12, 200 + 36 * 3 - 2, 100, color=TRUE, width=2.5, dash='5 3')
    s.text(200 + 36 * 3 - 2, 118, 'cut after bit 3', size=11, color=TRUE, weight='bold')
    row(135, '10101100', 'child 1', [A] * 3 + [B] * 5)
    row(175, '01110010', 'child 2', [B] * 3 + [A] * 5)
    row(215, '10101000', 'child 1 mutated', [A] * 3 + [B] * 2 + ['#fecaca'] + [B] * 2)
    s.save('hs-ga11a-we5-crossover.svg', OUT_GA)


# ---------------------------------------------------------------- ML 08/03: backpropagation by hand

def sig(x):
    return 1 / (1 + math.exp(-x))


def check_bp():
    I, T, eta = (1.0, 0.5), 0.8, 0.5
    w11, w21, w12, w22, v1, v2 = 0.4, 0.3, -0.2, 0.6, 0.5, -0.4
    n1, n2 = w11 * I[0] + w21 * I[1], w12 * I[0] + w22 * I[1]
    h1, h2 = sig(n1), sig(n2)
    no = v1 * h1 + v2 * h2
    o = sig(no)
    E = 0.5 * (T - o) ** 2
    assert round(n1, 2) == 0.55 and round(n2, 2) == 0.10 and round(h1, 4) == 0.6341 and round(h2, 4) == 0.5250
    assert round(no, 4) == 0.1071 and round(o, 4) == 0.5267 and round(E, 4) == 0.0373
    do = -(T - o) * o * (1 - o)
    assert round(do, 4) == -0.0681
    nv1, nv2 = v1 - eta * do * h1, v2 - eta * do * h2
    assert round(nv1, 4) == 0.5216 and round(nv2, 4) == -0.3821
    dh1, dh2 = do * v1 * h1 * (1 - h1), do * v2 * h2 * (1 - h2)
    assert round(dh1, 5) == -0.00790 and round(dh2, 5) == 0.00679
    nw = (w11 - eta * dh1 * I[0], w21 - eta * dh1 * I[1], w12 - eta * dh2 * I[0], w22 - eta * dh2 * I[1])
    assert [round(t, 4) for t in nw] == [0.4040, 0.3020, -0.2034, 0.5983]
    o2 = sig(nv1 * sig(nw[0] * I[0] + nw[1] * I[1]) + nv2 * sig(nw[2] * I[0] + nw[3] * I[1]))
    assert round(o2, 4) == 0.5327 and round(0.5 * (T - o2) ** 2, 4) == 0.0357
    g = lambda x: math.exp(-(x - 0.5) ** 2 / 2)
    assert round(g(0.55), 4) == 0.9988 and round(g(0.10), 4) == 0.9231
    dw = 0.9 * -0.02 - eta * do * h1
    assert round(do * h1, 4) == -0.0432 and round(dw, 4) == 0.0036
    # your turn: same net, target 0.2
    do_t = -(0.2 - o) * o * (1 - o)
    assert round(do_t, 4) == 0.0815 and round(v1 - eta * do_t * h1, 4) == 0.4742
    # quiz
    assert round(sig(0), 2) == 0.5 and round(0.7 * (1 - 0.7), 2) == 0.21
    assert round(-(1 - 0.6) * 0.6 * 0.4, 3) == -0.096
    return (n1, n2, h1, h2, no, o, E, do, nv1, nv2, dh1, dh2, nw)


def network_picture(name, title, vals, show_new=False):
    n1, n2, h1, h2, no, o, E, do, nv1, nv2, dh1, dh2, nw = vals
    s = Svg(600, 330, title)
    P = {'I1': (90, 110), 'I2': (90, 230), 'H1': (300, 110), 'H2': (300, 230), 'O': (500, 170)}
    edges = [('I1', 'H1', 0.4, nw[0]), ('I2', 'H1', 0.3, nw[1]), ('I1', 'H2', -0.2, nw[2]), ('I2', 'H2', 0.6, nw[3]),
             ('H1', 'O', 0.5, nv1), ('H2', 'O', -0.4, nv2)]
    for a, b, w0, w1 in edges:
        (x0, y0), (x1, y1) = P[a], P[b]
        s.line(x0 + 28, y0, x1 - 28, y1, color=GREY, width=1.6)
        t = 0.3 if a.startswith('I') else 0.45
        lx, ly = x0 + 28 + t * (x1 - x0 - 56), y0 + t * (y1 - y0) - 8
        if a == 'I1' and b == 'H2':
            lx, ly = x0 + 28 + 0.7 * (x1 - x0 - 56), y0 + 0.7 * (y1 - y0) + 2
        if a == 'I2' and b == 'H1':
            lx, ly = x0 + 28 + 0.7 * (x1 - x0 - 56), y0 + 0.7 * (y1 - y0) - 2
        txt = f'{w0:g} \u2192 {w1:.4f}' if show_new else f'{w0:g}'
        tw = 6.6 * len(txt)
        s.rect(lx - tw / 2 - 2, ly - 12, tw + 4, 16, '#ffffff')
        s.text(lx, ly, txt, size=11, color=PURPLE if show_new else INK, weight='bold')
    labels = {'I1': ('I\u2081 = 1.0', ''), 'I2': ('I\u2082 = 0.5', ''),
              'H1': ('H\u2081', f'net {n1:.2f}, out {h1:.4f}'), 'H2': ('H\u2082', f'net {n2:.2f}, out {h2:.4f}'),
              'O': ('O', f'net {no:.4f}, out {o:.4f}')}
    for k, (x, y) in P.items():
        s.circle(x, y, 28, '#dbeafe' if k.startswith('I') else ('#fef3c7' if k.startswith('H') else '#d1fae5'), INK)
        s.text(x, y + 5, labels[k][0], size=12, weight='bold')
        if labels[k][1]:
            s.text(x, y - 38 if k == 'H1' else y + 46, labels[k][1], size=11, color='#374151')
    s.text(500, 260, f'target 0.8, error E = {E:.4f}', size=11, color=TRUE, weight='bold')
    if show_new:
        s.text(300, 300, f'output delta {do:.4f}; hidden deltas {dh1:.5f} and {dh2:.5f}; learning rate 0.5',
               size=11, color=PURPLE)
    s.save(name, OUT_ML)


def gaussian_picture():
    s = Svg(560, 320, 'Worked example 4: the Gaussian activation with a = 1, b = 0.5, c = 1 is a bell peaking at 1 when '
                      'the net input is 0.5; net input 0.55 gives 0.9988 and 0.10 gives 0.9231, against sigmoid outputs '
                      'of 0.6341 and 0.5250')
    p = Plot(s, 70, 20, 450, 240, -3, 4, 0, 1.1)
    p.axes([-3, -2, -1, 0, 1, 2, 3, 4], [0, 0.25, 0.5, 0.75, 1.0], 'net input', 'output', yfmt=lambda y: f'{y:g}')
    p.curve([(x / 20, math.exp(-(x / 20 - 0.5) ** 2 / 2)) for x in range(-60, 81)], PIX)
    p.curve([(x / 20, sig(x / 20)) for x in range(-60, 81)], ORANGE)
    for x in (0.55, 0.10):
        p.dot(x, math.exp(-(x - 0.5) ** 2 / 2), PIX)
        p.dot(x, sig(x), ORANGE)
    s.text(*p.P(1.6, 0.8), 'Gaussian, a = 1, b = 0.5, c = 1', size=11, anchor='start', color=PIX, weight='bold')
    s.text(*p.P(1.6, 0.68), 'sigmoid', size=11, anchor='start', color='#b45309', weight='bold')
    s.text(*p.P(-2.9, 1.03), 'Gaussian: 0.9988 and 0.9231', size=11, anchor='start', color=PIX)
    s.text(*p.P(-2.9, 0.9), 'sigmoid: 0.6341 and 0.5250', size=11, anchor='start', color='#b45309')
    s.save('bp-02a-we4-gaussian.svg', OUT_ML)


# ---------------------------------------------------------------- 01: emergence, cooperation and adaptation

def check_01():
    # Hamilton's rule rB > C
    assert 0.5 * 3 > 1 and round(0.5 * 3, 2) == 1.5          # full sibling helps
    assert 0.125 * 3 < 1 and round(0.125 * 3, 3) == 0.375    # cousin: no
    assert round(1 / 0.125, 1) == 8.0                         # cousin needs B > 8C
    # relative fitness and one generation of selection
    wA = 40 / 50
    assert wA == 0.8
    p = 0.5
    wbar = p * wA + (1 - p) * 1.0
    p1 = p * wA / wbar
    assert round(wbar, 2) == 0.9 and round(p1, 3) == 0.444
    ps = [0.5]
    for _ in range(10):
        q = ps[-1]
        ps.append(q * wA / (q * wA + (1 - q)))
    assert round(ps[2], 3) == 0.39 and round(ps[10], 3) == 0.097
    # your turn: half-sibling r = 0.25, B = 6, C = 1
    assert 0.25 * 6 > 1 and 0.25 * 6 == 1.5
    # quiz
    assert 0.5 * 1.5 < 1 and 30 / 60 == 0.5
    return ps


def pictures_01(ps):
    s = Svg(560, 300, "Hamilton's rule: helping pays when r times B is bigger than C. For a full sibling, r B = 0.5 x 3 = "
                      '1.5, above the cost of 1; for a cousin, r B = 0.125 x 3 = 0.375, below it')
    p = Plot(s, 80, 20, 420, 210, 0, 3, 0, 2)
    p.axes([], [0, 0.5, 1, 1.5, 2], '', 'benefit to the helper\u2019s genes, r B', yfmt=lambda y: f'{y:g}')
    for x, v, lab, col in ((0.75, 1.5, 'full sibling, r = 0.5', ACCENT), (2.25, 0.375, 'cousin, r = 0.125', TRUE)):
        (X0, Y0), (X1, Y1) = p.P(x - 0.35, v), p.P(x + 0.35, 0)
        s.rect(X0, Y0, X1 - X0, Y1 - Y0, col, opacity=0.85)
        s.text(*p.P(x, v + 0.08), f'r B = {v:g}', size=12, weight='bold', color=col)
        s.text(*p.P(x, -0.18), lab, size=11)
    p.curve([(0, 1), (3, 1)], INK, width=2, dash='6 4')
    s.text(*p.P(2.98, 1.06), 'cost C = 1', size=11, anchor='end', weight='bold')
    s.save('bi-01-hamilton.svg', OUT)
    s = Svg(560, 320, 'Selection by relative fitness: type A has 0.8 the fitness of type B, so its share falls from 0.5 to '
                      '0.444 after one generation, 0.390 after two, and below 0.1 after ten')
    p = Plot(s, 80, 20, 440, 240, 0, 10, 0, 0.6)
    p.axes(list(range(0, 11)), [0, 0.1, 0.2, 0.3, 0.4, 0.5, 0.6], 'generation', 'share of type A', yfmt=lambda y: f'{y:g}')
    p.curve([(i, v) for i, v in enumerate(ps)], PIX)
    for i, v in enumerate(ps):
        p.dot(i, v, PIX, r=3.5)
    s.text(*p.P(1.2, 0.47), '0.444', size=11, anchor='start', color=TRUE, weight='bold')
    s.text(*p.P(9.8, 0.04), '0.097 after 10', size=11, anchor='end', color=TRUE, weight='bold')
    s.save('bi-01-selection.svg', OUT)
    s = Svg(620, 250, 'Emergence: each bird follows three local rules (keep apart, match heading, stay close), and the '
                      'flock shape appears at the level of the group, though no bird is following a flock plan')
    rnd = random.Random(3)
    for k in range(26):
        a = 2 * math.pi * k / 26
        x = 160 + 110 * math.cos(a) * (0.6 + 0.4 * rnd.random())
        y = 125 + 55 * math.sin(2 * a) * (0.6 + 0.4 * rnd.random())
        s.path(f'M {x:.1f} {y:.1f} l 12 -4 l -4 4 l 4 4 Z', INK, width=1, fill=PIX)
    s.text(160, 225, 'the flock: a shape no bird plans', size=12, weight='bold')
    for k, t in enumerate(('1. separation: don\u2019t crowd your neighbours', '2. alignment: steer like your neighbours',
                           '3. cohesion: move towards your neighbours')):
        s.text(305, 90 + 30 * k, t, size=12, anchor='start')
    s.text(305, 60, 'each bird, locally:', size=12, anchor='start', weight='bold')
    s.save('bi-01-flock.svg', OUT)


# ---------------------------------------------------------------- 03: biological and artificial neurons

def check_03():
    step = lambda x, th: 1 if x >= th else 0
    AND = [step(a + b, 2) for a in (0, 1) for b in (0, 1)]
    OR = [step(a + b, 1) for a in (0, 1) for b in (0, 1)]
    assert AND == [0, 0, 0, 1] and OR == [0, 1, 1, 1]
    # worked example 2: sigmoid neuron with bias
    net = 0.6 * 2 + (-0.3) * 1 + 0.1
    assert close(net, 1.0) and round(sig(net), 4) == 0.7311
    assert round(sig(0.6 * 2 + (-0.3) * 1 - 1.4), 4) == 0.3775    # bias -1.4: net -0.5
    # worked example 4: Hebb
    assert round(0.5 + 0.1 * 1 * 1, 2) == 0.6 and round(0.5 + 0.1 * 1 * 0, 2) == 0.5
    # your turn: weights 0.5, 0.5, bias -0.7, step at 0
    yt = [1 if 0.5 * a + 0.5 * b - 0.7 >= 0 else 0 for a in (0, 1) for b in (0, 1)]
    assert yt == [0, 0, 0, 1]
    # quiz
    assert round(0.2 * 1 + 0.4 * 0.5 + 0.1, 2) == 0.5
    return AND, OR


def pictures_03():
    s = Svg(600, 260, 'A biological neuron and the artificial neuron that copies it: dendrites bring in signals '
                      '(inputs and weights), the cell body sums them (the sum and activation), the axon carries the '
                      'output, and synapses set how strongly each signal counts (the weights)')
    s.circle(150, 120, 38, '#fef3c7', INK)
    s.text(150, 125, 'soma', size=12, weight='bold')
    for a in (150, 180, 210, 240):
        r = math.radians(a)
        s.line(150 + 38 * math.cos(r), 120 - 38 * math.sin(r), 150 + 95 * math.cos(r), 120 - 95 * math.sin(r),
               color=PURPLE, width=2)
    s.text(45, 40, 'dendrites', size=12, color=PURPLE, weight='bold', anchor='start')
    s.line(188, 120, 300, 120, color=ACCENT, width=4)
    s.text(245, 108, 'axon', size=12, color=ACCENT, weight='bold')
    for dy in (-12, 0, 12):
        s.circle(306, 120 + dy, 5, ORANGE)
    s.text(306, 150, 'synapses', size=12, color='#b45309', weight='bold')
    s.line(330, 30, 330, 210, color=GREY, width=1, dash='4 4')
    for k, y in enumerate((70, 120, 170)):
        s.circle(370, y, 14, '#dbeafe', INK)
        s.text(370, y + 4, f'x{k + 1}', size=11, weight='bold')
        s.line(384, y, 466, 120, color=INK, width=1.5)
        s.text(420, y + (120 - y) * 0.45 - 6, f'w{k + 1}', size=11, color='#b45309', weight='bold')
    s.circle(490, 120, 26, '#fef3c7', INK)
    s.text(490, 116, '\u03a3', size=14, weight='bold')
    s.text(490, 132, 'f', size=12, weight='bold')
    s.line(516, 120, 575, 120, color=ACCENT, width=3)
    s.text(560, 108, 'out', size=12, color=ACCENT, weight='bold')
    s.text(470, 235, 'net = \u03a3 w x + b,  out = f(net)', size=12)
    s.save('bi-03-neuron.svg', OUT)


def pictures_03b(AND, OR):
    s = Svg(560, 230, 'A McCulloch-Pitts neuron with both weights 1: with threshold 2 it fires only for inputs (1, 1), '
                      'which is AND; lowering the threshold to 1 makes it fire for any 1, which is OR')
    hdr = ['x\u2081', 'x\u2082', 'sum', 'threshold 2 (AND)', 'threshold 1 (OR)']
    xs = [60, 120, 180, 300, 450]
    for x, h in zip(xs, hdr):
        s.text(x, 40, h, size=12, weight='bold')
    rows = [(a, b) for a in (0, 1) for b in (0, 1)]
    for k, (a, b) in enumerate(rows):
        y = 75 + 35 * k
        s.rect(30, y - 20, 500, 30, '#f3f4f6' if k % 2 else '#ffffff')
        for x, v in zip(xs, (a, b, a + b, AND[k], OR[k])):
            col = ACCENT if (x >= 300 and v == 1) else INK
            s.text(x, y, str(v), size=13, color=col, weight='bold' if x >= 300 else 'normal')
    s.save('bi-03-and-or.svg', OUT)
    s = Svg(560, 320, 'Worked example 2: the same neuron with bias 0.1 has net input 1.0 and output 0.7311; with bias '
                      '-1.4 the net input drops to -0.5 and the output to 0.3775. The bias slides the neuron along the '
                      'sigmoid')
    p = Plot(s, 70, 20, 450, 240, -4, 4, 0, 1)
    p.axes([-4, -3, -2, -1, 0, 1, 2, 3, 4], [0, 0.25, 0.5, 0.75, 1], 'net input', 'output', yfmt=lambda y: f'{y:g}')
    p.curve([(x / 20, sig(x / 20)) for x in range(-80, 81)], PIX)
    p.dot(1.0, sig(1.0), TRUE)
    p.dot(-0.5, sig(-0.5), ORANGE)
    s.text(*p.P(1.15, 0.69), 'bias 0.1: net 1.0, out 0.7311', size=11, anchor='start', color=TRUE, weight='bold')
    s.text(*p.P(-0.65, 0.42), 'bias \u22121.4: net \u22120.5, out 0.3775', size=11, anchor='end', color='#b45309',
           weight='bold')
    s.save('bi-03-bias.svg', OUT)


# ---------------------------------------------------------------- the SSG 438 2020/21 paper

def check_bank():
    dec5 = lambda b, lo, hi: lo + (hi - lo) * int(b, 2) / 31
    rows = [('01001', '10010', -715.25), ('10011', '10101', -956.08), ('00100', '01010', -478.64),
            ('01100', '10001', -739.86), ('10010', '00110', -542.92)]
    for h, e, f in rows:
        RH, RE = dec5(h, 11, 20), dec5(e, 14, 40)
        assert round(3 * RH + RE - 2 * RE * RH + 7, 2) == f
    z = lambda a, b: a * a + 2 * b * b - a * b - a + 2 * b
    assert [round(z(a, b), 2) for a, b in ((12.38, 8.39), (10, 17.82), (27.17, 3.07), (28.04, 14.54), (23.65, 9.60),
                                            (15.92, 19.15))] == [194.58, 582.54, 652.62, 802.4, 512.15, 704.4]
    assert z(10, 2) == 82 and 2 * 10 - 2 - 1 > 0 and 4 * 2 - 10 + 2 == 0
    g = lambda x: 2 * math.exp(-(x - 2.6) ** 2 / (2 * 1.5 ** 2))
    n1, n2 = 0.35 * 2 + 0.42 * -1, 0.54 * 2 + 0.13 * -1
    assert round(g(n1), 4) == 0.6047 and round(g(n2), 4) == 1.0921
    no = 0.38 * g(n1) + 0.55 * g(n2)
    assert round(no, 4) == 0.8305 and round(g(no), 4) == 0.9973
    H1, H2 = sig(n1), sig(n2)
    O = sig(0.38 * H1 + 0.55 * H2)
    assert round(H1, 4) == 0.5695 and round(H2, 4) == 0.7211 and round(O, 4) == 0.6486
    assert round((1 - O) ** 2, 4) == 0.1235 and round(0.5 * (1 - O) ** 2, 4) == 0.0617
    dO = (1 - O) * O * (1 - O)
    d1, d2 = dO * 0.38 * H1 * (1 - H1), dO * 0.55 * H2 * (1 - H2)
    assert round(dO, 4) == 0.0801 and round(d1, 5) == 0.00746 and round(d2, 5) == 0.00886
    new = [0.38 + dO * H1, 0.55 + dO * H2, 0.35 + d1 * 2, 0.42 - d1, 0.54 + d2 * 2, 0.13 - d2]
    assert [round(t, 4) for t in new] == [0.4256, 0.6077, 0.3649, 0.4125, 0.5577, 0.1211]
    X, P, r = [1.02, 0.58, 5.48, 5.98], [6, 2, 8, 3], [0.09, 0.7, 0.1, 0.6]
    assert [round(x + ri * (x - q), 4) for x, q, ri in zip(X, P, r)] == [0.5718, -0.414, 5.228, 7.768]
    f = lambda v: 2 * v[0] ** 2 - v[1] ** 2 + v[2] ** 2 - 2 * v[3] ** 2
    assert f((7, 2, 8, 0)) == 158 and f((8, 0, 8, 0)) == 192 and round(f((8, 1.552, 8, 0)), 2) == 189.59
    assert round(f((7.589, 0.605, 7.16, 0)), 1) == 166.1
    # class exercises: check the box corners and a grid, not just the notes' answer
    fp = lambda a, b: a * a - a * b + b * b + 2 * a + 4 * b + 3
    grid = [(i / 10, j / 10) for i in range(-50, 51) for j in range(-50, 51)]
    best = max(grid, key=lambda v: fp(*v))
    assert best == (-5.0, 5.0) and fp(-5, 5) == 88 and fp(5, 5) == 58
    zc = lambda a, b: a ** 3 + b ** 3 - 3 * a * b
    low = min(((i / 10, j / 10) for i in range(-30, 31) for j in range(0, 41)), key=lambda v: zc(*v))
    assert low == (-3.0, 0.0) and zc(-3, 0) == -27 and zc(1, 1) == -1
    fg = lambda x, y, zz: x * y * zz + x * y + x * zz + y * zz - x - y - zz
    assert fg(2, 5, 10) == 163 and all(fg(2, 5, 10) <= fg(x, y, zz) for x in (2, 5) for y in (5, 10) for zz in (10, 15))


def main():
    x_new = check_07()
    check_bank()
    tl = check_08()
    hp, gp = run_pso(lambda v: (v[0] - 1) ** 2 + (v[1] + 2) ** 2, -5, 5)
    assert all(b <= a for a, b in zip(hp, hp[1:])) and hp[-1] < 1e-3
    ht, gt = run_tlbo(lambda v: (v[0] - 1) ** 2 + (v[1] + 2) ** 2, -5, 5)
    assert all(b <= a for a, b in zip(ht, ht[1:])) and ht[-1] < 1e-3
    pictures_07(x_new)
    convergence('bi-07-convergence.svg',
                'A seeded run of six particles on f = (x1 - 1) squared + (x2 + 2) squared: the best score found falls '
                'towards 0 as the swarm closes on (1, -2)', hp, 'best f so far', f'after 30 iterations: f = {hp[-1]:.1e}')
    pictures_08(*tl)
    pictures_ga(check_ga())
    vals = check_bp()
    network_picture('bp-02a-we1-forward.svg', 'Worked example 1: the forward pass through a 2-2-1 network; hidden outputs 0.6341 and 0.5250, output 0.5267 against a target of 0.8, error 0.0373', vals)
    network_picture('bp-02a-we3-updated.svg', 'Worked examples 2 and 3: every weight after one backpropagation step with learning rate 0.5; the output weights grow and the hidden weights shift slightly', vals, show_new=True)
    gaussian_picture()
    pictures_01(check_01())
    pictures_03()
    pictures_03b(*check_03())
    convergence('bi-08-convergence.svg',
                'A seeded run of six learners on the same function: the best score in the class falls towards 0',
                ht, 'best f in the class', f'after 30 iterations: f = {ht[-1]:.1e}')
    print('bio_inspired_ssg438: all numbers asserted, pictures drawn')


if __name__ == '__main__':
    main()
