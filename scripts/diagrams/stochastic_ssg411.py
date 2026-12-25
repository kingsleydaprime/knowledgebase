"""Draw the pictures for the SSG 411 stochastic-models lessons, and check every number in them.

    python3 scripts/diagrams/stochastic_ssg411.py      # run from the vault root

The lessons are the letter-suffixed parts of mathematics/05-probability-statistics/06-stochastic-processes
(02 to 05, 07), the filled stub 06-continuous-time-stochastic-processes, the Chebyshev lesson
04-random-variables-and-distributions/06, the finite-queue part of operations research (19) and the SSG 411
question bank. Each worked example is computed once here, the figures the lessons print are asserted, and the
pictures are drawn from the same numbers. Steady states and absorbing-chain matrices are solved exactly with
fractions, so the printed fractions (90/151 and so on) are checked, not just their decimals. No libraries needed.
Output: mathematics/images/ssg411-*.svg (and operations-research/images/ssg411-*.svg for 19).
"""
import math
import os
import random
import sys
from fractions import Fraction as Fr
from math import comb, exp, factorial, sqrt

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from svgkit import INK, Svg  # noqa: E402
from systems_simulation import Plot  # noqa: E402

OUT = os.path.join('mathematics', 'images')
OUT_OR = os.path.join('operations-research', 'images')
BLUE, ORANGE, GREEN, PURPLE, RED, GREY = '#2563eb', '#f59e0b', '#059669', '#7c3aed', '#dc2626', '#6b7280'
LIGHT = '#e5e7eb'
Svg.subscripts = False


def close(a, b, tol=5e-5):
    assert abs(a - b) <= tol, (a, b)


def binom(n, p, k):
    return comb(n, k) * p ** k * (1 - p) ** (n - k)


def pois(lam, k):
    return exp(-lam) * lam ** k / factorial(k)


def pois_cdf(lam, k):
    return sum(pois(lam, j) for j in range(k + 1))


def Phi(z):
    return 0.5 * (1 + math.erf(z / sqrt(2)))


# ================================================================ exact matrix helpers

def F(rows):
    """A matrix of Fractions from decimal entries, read as written (0.1 is exactly 1/10)."""
    return [[Fr(str(x)) for x in r] for r in rows]


def mul(A, B):
    return [[sum(A[i][k] * B[k][j] for k in range(len(B))) for j in range(len(B[0]))] for i in range(len(A))]


def vecmul(v, A):
    return [sum(v[k] * A[k][j] for k in range(len(v))) for j in range(len(A[0]))]


def mpow(A, n):
    R = [[Fr(int(i == j)) for j in range(len(A))] for i in range(len(A))]
    for _ in range(n):
        R = mul(R, A)
    return R


def solve(M, b):
    """Gauss-Jordan elimination in fractions: M x = b."""
    n = len(M)
    A = [list(r) + [bb] for r, bb in zip(M, b)]
    for c in range(n):
        p = next(r for r in range(c, n) if A[r][c] != 0)
        A[c], A[p] = A[p], A[c]
        A[c] = [x / A[c][c] for x in A[c]]
        for r in range(n):
            if r != c and A[r][c] != 0:
                A[r] = [a - A[r][c] * q for a, q in zip(A[r], A[c])]
    return [A[i][-1] for i in range(n)]


def steady(P):
    """pi P = pi with sum 1: drop the last balance equation, replace it by the sum."""
    n = len(P)
    M = [[P[j][i] - (1 if i == j else 0) for j in range(n)] for i in range(n - 1)] + [[Fr(1)] * n]
    return solve(M, [Fr(0)] * (n - 1) + [Fr(1)])


def inverse(A):
    n = len(A)
    cols = [solve(A, [Fr(int(i == j)) for i in range(n)]) for j in range(n)]
    return [[cols[j][i] for j in range(n)] for i in range(n)]


def row_sums_one(P):
    return all(sum(r) == 1 for r in P)


def is_regular(P, upto=20):
    Q = P
    for _ in range(upto):
        if all(x > 0 for r in Q for x in r):
            return True
        Q = mul(Q, P)
    return False


# ================================================================ drawing helpers

def arrowhead(s, x2, y2, ang, col=INK, w=2, size=9):
    for d in (0.42, -0.42):
        s.line(x2, y2, x2 - size * math.cos(ang + d), y2 - size * math.sin(ang + d), color=col, width=w)


def arrow(s, x1, y1, x2, y2, col=INK, w=2):
    s.line(x1, y1, x2, y2, color=col, width=w)
    arrowhead(s, x2, y2, math.atan2(y2 - y1, x2 - x1), col, w)


def label(s, x, y, text, size=12, col=INK, weight='bold'):
    wdt = 0.6 * size * len(text) + 6
    s.rect(x - wdt / 2, y - size + 1, wdt, size + 5, '#ffffff', opacity=0.9)
    s.text(x, y + 2, text, size=size, color=col, weight=weight)


def state(s, x, y, name, col=BLUE, r=24, size=14):
    s.add(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r}" fill="{col}" fill-opacity="0.14" '
          f'stroke="{col}" stroke-width="2"/>')
    s.text(x, y + 5, name, size=size, weight='bold')


def edge(s, a, b, text, bend=28, r=24, col=INK, lab_off=10, size=12):
    """Curved arrow from point a to point b (both node centres), labelled at its middle."""
    (ax, ay), (bx, by) = a, b
    dx, dy = bx - ax, by - ay
    L = math.hypot(dx, dy)
    nx, ny = -dy / L, dx / L
    cx, cy = (ax + bx) / 2 + nx * bend, (ay + by) / 2 + ny * bend

    def toward(px, py, qx, qy, d):
        l = math.hypot(qx - px, qy - py)
        return px + (qx - px) / l * d, py + (qy - py) / l * d
    sx, sy = toward(ax, ay, cx, cy, r)
    ex, ey = toward(bx, by, cx, cy, r + 2)
    s.path(f'M {sx:.1f} {sy:.1f} Q {cx:.1f} {cy:.1f} {ex:.1f} {ey:.1f}', col, width=1.8)
    arrowhead(s, ex, ey, math.atan2(ey - cy, ex - cx), col, 1.8)
    mx, my = 0.25 * sx + 0.5 * cx + 0.25 * ex, 0.25 * sy + 0.5 * cy + 0.25 * ey
    sgn = 1 if bend >= 0 else -1
    label(s, mx + nx * lab_off * sgn, my + ny * lab_off * sgn + 4, text, size=size)


def loop(s, c, text, ang, r=24, col=INK, size=12):
    """Self-loop on the node at c, pointing outward at angle ang (radians, screen coordinates)."""
    x, y = c
    a1, a2 = ang - 0.55, ang + 0.55
    sx, sy = x + r * math.cos(a1), y + r * math.sin(a1)
    ex, ey = x + (r + 2) * math.cos(a2), y + (r + 2) * math.sin(a2)
    c1x, c1y = x + 2.9 * r * math.cos(a1 - 0.25), y + 2.9 * r * math.sin(a1 - 0.25)
    c2x, c2y = x + 2.9 * r * math.cos(a2 + 0.25), y + 2.9 * r * math.sin(a2 + 0.25)
    s.path(f'M {sx:.1f} {sy:.1f} C {c1x:.1f} {c1y:.1f} {c2x:.1f} {c2y:.1f} {ex:.1f} {ey:.1f}', col, width=1.8)
    arrowhead(s, ex, ey, math.atan2(ey - c2y, ex - c2x), col, 1.8)
    label(s, x + 2.75 * r * math.cos(ang), y + 2.75 * r * math.sin(ang) + 5, text, size=size)


def diagram(s, pos, P, names, loops, bend=26, skip_zero=True, size=12):
    """Transition diagram: pos = list of node centres, P = matrix (rows = from), loops = outward angles."""
    n = len(P)
    for i in range(n):
        for j in range(n):
            if i == j or (skip_zero and P[i][j] == 0):
                continue
            edge(s, pos[i], pos[j], fmtp(P[i][j]), bend=bend, size=size)
    for i in range(n):
        if P[i][i] != 0:
            loop(s, pos[i], fmtp(P[i][i]), loops[i], size=size)
    for i in range(n):
        state(s, *pos[i], names[i])


def fmtp(x):
    x = float(x)
    if x == 1:
        return '1'
    t = f'{x:.4f}'.rstrip('0')
    return t[1:] if t.startswith('0.') else t


def table(s, x, y, cols, rows, widths, rh=26, hi=None, size=12, head_col=LIGHT):
    hi = hi or {}
    cx = x
    for c, w in zip(cols, widths):
        s.rect(cx, y, w, rh, head_col, stroke='#9ca3af')
        s.text(cx + w / 2, y + rh / 2 + 5, c, size=size, weight='bold')
        cx += w
    for r, row in enumerate(rows):
        cx = x
        for c, (v, w) in enumerate(zip(row, widths)):
            fill = hi.get((r, c), '#ffffff')
            s.rect(cx, y + (r + 1) * rh, w, rh, fill, stroke='#d1d5db', opacity=0.35 if fill != '#ffffff' else 1)
            s.text(cx + w / 2, y + (r + 1) * rh + rh / 2 + 5, v, size=size)
            cx += w


def bar(p, x0, x1, h, col, opacity=0.55):
    (ax, ay), (bx, by) = p.P(x0, h), p.P(x1, p.y0)
    p.s.rect(ax, ay, bx - ax, by - ay, col, stroke=col, width=1.2, opacity=opacity)


def vline(p, x, col, label_=None, dash='5 4', size=11):
    (px, py0), (_, py1) = p.P(x, p.y0), p.P(x, p.y1)
    p.s.line(px, py0, px, py1, color=col, width=1.8, dash=dash)
    if label_:
        p.s.text(px, py1 - 6, label_, size=size, color=col, weight='bold')


def legend(s, x, y, items, gap=150):
    for i, (lab, col, dash) in enumerate(items):
        xx = x + i * gap
        s.line(xx, y, xx + 24, y, color=col, width=3, dash=dash)
        s.text(xx + 30, y + 4, lab, size=12, anchor='start')


def fmt(d):
    return lambda v: f'{v:.{d}f}'


# ================================================================ 02: process types and the Bernoulli process

def check_types():
    # label-cutting machine, failure probability 0.1 per use (2025/26 Q3b)
    close(0.9 ** 6, 0.5314, 5e-5)
    close(0.9 ** 3 * 0.1, 0.0729, 5e-5)
    close(1 / 0.1, 10)
    # tagged order forms, Binomial(4, 0.1) (2024/25 Q1c)
    close(binom(4, 0.1, 0), 0.6561, 5e-5)
    close(binom(4, 0.1, 1), 0.2916, 5e-5)
    close(binom(4, 0.1, 2), 0.0486, 5e-5)
    close(sum(binom(4, 0.1, k) for k in range(3)), 0.9963, 5e-5)
    # Bernoulli mean and variance at p = 0.1
    close(0.1 * 0.9, 0.09)
    # your turn: a quality test passes with p = 0.8 per item; first fail at the 3rd item
    close(0.8 ** 2 * 0.2, 0.128)
    close(0.8 ** 5, 0.32768, 5e-6)


def draw_types():
    rng = random.Random(411)
    s = Svg(680, 520, 'The four kinds of stochastic process, by time and by state')
    panels = [(60, 50, 'Discrete time, discrete state', 'a Markov chain: machine state each morning'),
              (390, 50, 'Discrete time, continuous state', 'closing share price each day'),
              (60, 300, 'Continuous time, discrete state', 'a Poisson count: customers so far'),
              (390, 300, 'Continuous time, continuous state', 'room temperature, read continuously')]
    for k, (x, y, t, sub) in enumerate(panels):
        s.text(x + 120, y - 18, t, size=13, weight='bold')
        if k == 0:
            p = Plot(s, x, y, 240, 130, -0.5, 10.5, 0.5, 3.5)
            p.axes(range(0, 11, 2), [1, 2, 3], 'day n', 'state', yfmt=lambda v: ['', 'OK', 'Slow', 'Faulty'][v])
            st = 1
            for n in range(11):
                p.dot(n, st, BLUE)
                st = min(3, max(1, st + rng.choice([-1, 0, 0, 1])))
        elif k == 1:
            p = Plot(s, x, y, 240, 130, -0.5, 10.5, 90, 110)
            p.axes(range(0, 11, 2), [90, 100, 110], 'day n', 'price')
            v = 100
            for n in range(11):
                p.dot(n, v, ORANGE)
                v += rng.uniform(-3, 3)
        elif k == 2:
            p = Plot(s, x, y, 240, 130, 0, 10, 0, 12)
            p.axes(range(0, 11, 2), [0, 4, 8, 12], 'time t', 'N(t)')
            t, c, pts = 0.0, 0, [(0, 0)]
            while True:
                t += rng.expovariate(0.6)
                if t > 10 or c == 12:
                    break
                pts += [(t, c), (t, c + 1)]
                c += 1
            pts.append((10, c))
            p.curve(pts, GREEN)
        else:
            p = Plot(s, x, y, 240, 130, 0, 10, 20, 30)
            p.axes(range(0, 11, 2), [20, 25, 30], 'time t', 'degrees C')
            v, pts = 25.0, []
            for i in range(401):
                pts.append((i / 40, v))
                v += rng.gauss(0, 0.18) + (25 - v) * 0.01
            p.curve(pts, PURPLE, width=1.6)
        s.text(x + 120, y + 188, sub, size=11, color=GREY)
    s.text(340, 512, 'Time can be counted in steps or run continuously; the state can be a category, a count or a real number.',
           size=12, color=GREY)
    s.save('ssg411-process-types.svg', OUT)

    s = Svg(680, 320, 'Waiting for the first failure, and counting tagged forms')
    p = Plot(s, 70, 50, 250, 190, 0.4, 12.6, 0, 0.11)
    p.axes(range(1, 13), [0, 0.05, 0.1], 'use on which the first failure happens, k', 'P(first failure at k)',
           yfmt=fmt(2))
    for k in range(1, 13):
        bar(p, k - 0.32, k + 0.32, 0.9 ** (k - 1) * 0.1, RED if k == 4 else BLUE)
    s.text(*p.P(7.6, 0.098), 'k = 4: 0.9³(0.1) = 0.0729', size=12, color=RED, weight='bold')
    s.text(195, 28, 'Label cutter: geometric, p = 0.1', size=13, weight='bold')
    q = Plot(s, 420, 50, 220, 190, -0.6, 4.6, 0, 0.75)
    q.axes(range(5), [0, 0.25, 0.5, 0.75], 'tagged forms in a sample of 4, x', 'P(X = x)', yfmt=fmt(2))
    for k in range(5):
        bar(q, k - 0.32, k + 0.32, binom(4, 0.1, k), GREEN if k < 3 else ORANGE)
    s.text(*q.P(2.9, 0.62), 'P(X < 3) = 0.9963', size=12, color=GREEN, weight='bold')
    s.text(530, 28, 'Tagged forms: binomial (4, 0.1)', size=13, weight='bold')
    s.text(340, 300, 'Same Bernoulli trials (p = 0.1) asked two ways: when the first one happens, and how many in 4 trials.',
           size=12, color=GREY)
    s.save('ssg411-bernoulli.svg', OUT)


# ================================================================ 03: n-step probabilities

INS = F([[0.98, 0.02], [0.78, 0.22]])
DELL = F([[0.90, 0.10], [0.35, 0.65]])
M3 = F([[0.6, 0.2, 0.2], [0.9, 0.02, 0.08], [0.4, 0, 0.6]])
ITEM = F([[0.99, 0.01], [0.12, 0.88]])
GROC = F([[0.7, 0.3], [0.2, 0.8]])
T21 = F([[0, 0.7, 0.3], [0.8, 0, 0.2], [0.4, 0.6, 0]])


def check_nstep():
    for P in (INS, DELL, M3, ITEM, GROC, T21):
        assert row_sums_one(P)
    s0 = [Fr('0.9'), Fr('0.1')]
    s1 = vecmul(s0, INS)
    s2 = vecmul(s1, INS)
    assert s1 == [Fr('0.96'), Fr('0.04')] and s2 == [Fr('0.972'), Fr('0.028')]
    # notes' version with 97%
    n97 = F([[0.97, 0.03], [0.78, 0.22]])
    assert vecmul(s0, n97) == [Fr('0.951'), Fr('0.049')]
    # Dell / Gateway after 5 years
    P5 = mpow(DELL, 5)
    close(float(P5[0][0]), 0.7890, 5e-5)
    close(float(P5[0][1]), 0.2110, 5e-5)
    close(float(P5[1][0]), 0.7386, 5e-5)
    close(float(P5[1][1]), 0.2614, 5e-5)
    close(0.55 ** 5, 0.0503, 5e-5)
    # 2021/22 Q3c: powers of the diagram's matrix
    M2 = mul(M3, M3)
    assert M2 == F([[0.62, 0.124, 0.256], [0.59, 0.1804, 0.2296], [0.48, 0.08, 0.44]])
    M3_3 = mul(M2, M3)
    assert M3_3 == F([[0.586, 0.12648, 0.28752], [0.6082, 0.121608, 0.270192], [0.536, 0.0976, 0.3664]])
    # item quality: P(X4 = 1 | X1 = 1) = (P^3)_11 (states 0, 1)
    I3 = mpow(ITEM, 3)
    close(float(I3[1][1]), 0.6848, 5e-5)
    I2 = mul(ITEM, ITEM)
    close(float(I2[1][1]), 0.7756, 5e-5)
    close(float(I2[1][0]), 0.2244, 5e-5)
    # grocery: S0 P^3
    g = [Fr('0.6'), Fr('0.4')]
    for _ in range(3):
        g = vecmul(g, GROC)
    assert g == [Fr('0.425'), Fr('0.575')]
    # 2021/22 Q4c: T^2
    assert mul(T21, T21) == F([[0.68, 0.18, 0.14], [0.08, 0.68, 0.24], [0.48, 0.28, 0.24]])
    # mice: Tuesday
    mice = F([[0.3, 0.7], [0.2, 0.8]])
    assert vecmul([Fr('0.5'), Fr('0.5')], mice) == [Fr('0.25'), Fr('0.75')]
    # item quality picture: P(defective) at items 1 to 4 from a defective start, and where it settles
    v = [Fr(0), Fr(1)]
    for _ in range(3):
        v = vecmul(v, ITEM)
    assert v == [Fr('0.315228'), Fr('0.684772')]
    assert steady(ITEM) == [Fr(12, 13), Fr(1, 13)]


def draw_nstep():
    s = Svg(680, 300, 'Insurance drivers: the transition diagram and the share of low-risk drivers year by year')
    diagram(s, [(110, 150), (290, 150)], INS, ['R', "R'"], [math.pi, 0], bend=40)
    s.text(200, 40, 'R = low risk, R\' = not low risk', size=12, weight='bold')
    s.text(200, 268, 'Each row of P adds to 1: 0.98 + 0.02, 0.78 + 0.22', size=11, color=GREY)
    p = Plot(s, 440, 50, 200, 180, -0.5, 5.5, 0.8, 1.0)
    p.axes(range(6), [0.8, 0.85, 0.9, 0.95, 1.0], 'year k', 'P(low risk)', yfmt=fmt(2))
    v = [Fr('0.9'), Fr('0.1')]
    for k in range(6):
        bar(p, k - 0.3, k + 0.3, float(v[0]), ORANGE if k in (1, 2) else BLUE)
        v = vecmul(v, INS)
    s.text(*p.P(1, 0.991), '0.96', size=11, color=ORANGE, weight='bold')
    s.text(*p.P(2.2, 0.998), '0.972', size=11, color=ORANGE, weight='bold')
    s.text(540, 290, 'Settles at 0.975 = 0.78 / 0.80', size=11, color=GREY)
    s.save('ssg411-insurance.svg', OUT)

    s = Svg(680, 312, 'Dell and Gateway owners: P(owning a Dell) year by year from each start')
    p = Plot(s, 80, 40, 360, 200, 0, 10, 0, 1)
    p.axes(range(11), [0, 0.25, 0.5, 0.75, 1], 'year k', 'P(owns a Dell)', yfmt=fmt(2))
    for start, col in ((0, BLUE), (1, ORANGE)):
        v = [Fr(int(start == 0)), Fr(int(start == 1))]
        pts = []
        for k in range(11):
            pts.append((k, float(v[0])))
            v = vecmul(v, DELL)
        p.curve(pts, col)
        for x, y in pts:
            p.dot(x, y, col, r=3.2)
    p.curve([(0, 7 / 9), (10, 7 / 9)], GREY, width=1.4, dash='5 4')
    p.dot(5, float(mpow(DELL, 5)[0][0]), RED)
    p.dot(5, float(mpow(DELL, 5)[1][0]), RED)
    s.text(*p.P(5.6, 0.86), '0.789', size=12, color=RED, weight='bold')
    s.text(*p.P(5.6, 0.66), '0.739', size=12, color=RED, weight='bold')
    s.text(*p.P(8.8, 0.81), '7/9', size=12, color=GREY, weight='bold')
    legend(s, 470, 70, [('starts with a Dell', BLUE, None)])
    legend(s, 470, 96, [('starts with a Gateway', ORANGE, None)])
    s.text(560, 140, 'P = [0.90 0.10; 0.35 0.65]', size=12, anchor='middle')
    s.text(560, 164, 'gap shrinks by 0.55 a year', size=12, color=GREY)
    s.text(340, 304, 'Year 5 is the 5th power: (P⁵) row 1 for a Dell owner, row 2 for a Gateway owner.', size=12, color=GREY)
    s.save('ssg411-dell.svg', OUT)

    s = Svg(680, 330, 'The three-state chain of 2021/22 Question 3, and its matrix')
    pos = [(110, 250), (330, 250), (220, 90)]
    diagram(s, pos, M3, ['A', 'B', 'C'], [math.pi, 0, -math.pi / 2], bend=24)
    table(s, 430, 90, ['from \\ to', 'A', 'B', 'C'],
          [['A', '0.6', '0.2', '0.2'], ['B', '0.9', '0.02', '0.08'], ['C', '0.4', '0', '0.6']],
          [70, 52, 52, 52])
    s.text(543, 230, 'Each row adds to 1.', size=12, color=GREY)
    s.text(543, 252, 'No arrow from C to B: entry 0.', size=12, color=GREY)
    s.save('ssg411-three-state.svg', OUT)

    s = Svg(680, 300, 'Item quality: the transition diagram and the chance an item is defective, from a defective first item')
    diagram(s, [(110, 150), (290, 150)], ITEM, ['0', '1'], [math.pi, 0], bend=40)
    s.text(200, 40, '0 = good, 1 = defective', size=12, weight='bold')
    s.text(200, 268, 'Each row of P adds to 1: 0.99 + 0.01, 0.12 + 0.88', size=11, color=GREY)
    p = Plot(s, 440, 50, 200, 180, -0.5, 7.5, 0, 1)
    p.axes(range(8), [0, 0.25, 0.5, 0.75, 1], 'item k', 'P(defective)', yfmt=fmt(2))
    v = [Fr(0), Fr(1)]
    for k in range(8):
        bar(p, k - 0.3, k + 0.3, float(v[1]), ORANGE if k == 3 else BLUE)
        v = vecmul(v, ITEM)
    s.text(*p.P(3.9, 0.72), '0.6848', size=11, color=ORANGE, weight='bold')
    p.curve([(0, 1 / 13), (7, 1 / 13)], GREY, width=1.4, dash='5 4')
    s.text(540, 290, 'Settles at 1/13 = 0.077', size=11, color=GREY)
    s.save('ssg411-defective.svg', OUT)


# ================================================================ 04: steady state and regular chains

WEATHER = F([[0.70, 0.10, 0.20], [0.50, 0.25, 0.25], [0.40, 0.30, 0.30]])
P2526 = F([[0.2, 0.1, 0.7], [0.4, 0.1, 0.5], [0.3, 0.4, 0.3]])
A_NOTES = F([[0.1, 0.1, 0.8], [0.4, 0.4, 0.2], [0.1, 0.2, 0.7]])
B21 = F([[0.1, 0.2, 0.7], [0.3, 0.1, 0.6], [0.2, 0.1, 0.7]])
GM = F([[0.85, 0.10, 0.05], [0.10, 0.80, 0.10], [0.25, 0.15, 0.60]])
CABLE = F([[0.71, 0.12, 0.17], [0.32, 0.34, 0.34], [0.02, 0.02, 0.96]])
Q2C = F([[0.5, 0.3, 0.2], [0.4, 0.4, 0.2], [0.2, 0.5, 0.3]])


def check_steady():
    for P in (WEATHER, P2526, A_NOTES, B21, GM, CABLE, Q2C):
        assert row_sums_one(P) and is_regular(P)
    assert steady(DELL) == [Fr(7, 9), Fr(2, 9)]
    assert steady(INS) == [Fr(39, 40), Fr(1, 40)]
    assert steady(GROC) == [Fr(2, 5), Fr(3, 5)]
    assert steady(F([[0.3, 0.7], [0.2, 0.8]])) == [Fr(2, 9), Fr(7, 9)]
    # weather, by "set pi1 = 1": 0.75 x - 0.3 y = 0.1 and -0.25 x + 0.7 y = 0.2
    x = Fr(13, 45)
    y = Fr(7, 18)
    assert Fr('0.75') * x - Fr('0.3') * y == Fr('0.1') and -Fr('0.25') * x + Fr('0.7') * y == Fr('0.2')
    assert 1 + x + y == Fr(151, 90)
    assert steady(WEATHER) == [Fr(90, 151), Fr(26, 151), Fr(35, 151)]
    close(90 / 151, 0.596, 5e-4)
    close(26 / 151, 0.172, 5e-4)
    close(35 / 151, 0.232, 5e-4)
    assert steady(P2526) == [Fr(43, 146), Fr(35, 146), Fr(68, 146)]
    close(43 / 146, 0.2945, 5e-5)
    close(35 / 146, 0.2397, 5e-5)
    close(68 / 146, 0.4658, 5e-5)
    assert steady(A_NOTES) == [Fr(14, 83), Fr(19, 83), Fr(50, 83)]
    assert steady(B21) == [Fr(21, 109), Fr(13, 109), Fr(75, 109)]
    assert steady(GM) == [Fr(26, 53), Fr(19, 53), Fr(8, 53)]
    close(26 / 53, 0.491, 5e-4)
    close(19 / 53, 0.358, 5e-4)
    close(8 / 53, 0.151, 5e-4)
    cab = steady(CABLE)
    assert cab == [Fr(98, 904), Fr(41, 904), Fr(765, 904)]
    close(float(cab[0]), 0.1084, 5e-5)
    close(float(cab[1]), 0.0454, 5e-5)
    close(float(cab[2]), 0.8462, 5e-5)
    assert steady(Q2C) == [Fr(32, 81), Fr(31, 81), Fr(18, 81)]
    # long-run cost per step (2025/26 Q1b)
    close(0.2 * 4 + 0.5 * 1 + 0.3 * 6, 3.1)
    assert Fr(1, 5) * 4 + Fr(1, 2) * 1 + Fr(3, 10) * 6 == Fr(31, 10)
    assert Fr(7, 9) * Fr('0.10') == Fr(2, 9) * Fr('0.35')  # Dell/Gateway: flow across the cut balances
    # ON/OFF switch: P = [[1-a, a], [b, 1-b]] -> (b, a)/(a+b); example a = 0.2, b = 0.3
    a, b = Fr('0.2'), Fr('0.3')
    assert steady([[1 - a, a], [b, 1 - b]]) == [Fr(3, 5), Fr(2, 5)]
    # periodic chain is not regular
    assert not is_regular(F([[0, 1], [1, 0]]))
    # T of 2021/22 has zeros but T^2 > 0: regular
    assert is_regular(T21) and any(x == 0 for r in T21 for x in r)
    assert steady(T21) == [Fr(2, 5), Fr(2, 5), Fr(1, 5)]


def draw_steady():
    s = Svg(680, 350, 'Island of Joy weather: the chain, and the distribution settling from a sunny start')
    pos = [(160, 100), (70, 260), (250, 260)]
    diagram(s, pos, WEATHER, ['S', 'C', 'R'], [-math.pi / 2, 0.75 * math.pi, 0.25 * math.pi], bend=24, size=11)
    s.text(160, 30, 'S sunny, C cloudy, R rainy', size=12, weight='bold')
    p = Plot(s, 350, 40, 290, 200, 0, 8, 0, 1)
    p.axes(range(9), [0, 0.25, 0.5, 0.75, 1], 'day n', 'probability', yfmt=fmt(2))
    v = [Fr(1), Fr(0), Fr(0)]
    hist = []
    for n in range(9):
        hist.append(v)
        v = vecmul(v, WEATHER)
    pi = steady(WEATHER)
    for j, col in enumerate((ORANGE, GREY, BLUE)):
        p.curve([(n, float(hist[n][j])) for n in range(9)], col)
        p.curve([(0, float(pi[j])), (8, float(pi[j]))], col, width=1.2, dash='4 4')
    s.text(*p.P(6.5, 0.66), 'sunny 90/151 = 0.596', size=11, color=ORANGE, weight='bold')
    s.text(*p.P(6.5, 0.29), 'rainy 35/151', size=11, color=BLUE, weight='bold')
    s.text(*p.P(6.5, 0.10), 'cloudy 26/151', size=11, color=GREY, weight='bold')
    s.text(340, 338, 'Within about four days the start is forgotten: every row of Pⁿ approaches (0.596, 0.172, 0.232).',
           size=12, color=GREY)
    s.save('ssg411-weather.svg', OUT)

    s = Svg(680, 350, 'The 2025/26 chain on S1, S2, S3: irreducible, aperiodic, and its steady state')
    pos = [(170, 90), (80, 260), (260, 260)]
    diagram(s, pos, P2526, ['S1', 'S2', 'S3'], [-math.pi / 2, 0.75 * math.pi, 0.25 * math.pi], bend=24, size=11)
    p = Plot(s, 430, 60, 200, 180, -0.6, 2.6, 0, 0.5)
    p.axes(range(3), [0, 0.25, 0.5], 'state', 'long-run share', xfmt=lambda v: f'S{v + 1}', yfmt=fmt(2))
    pi = steady(P2526)
    for j in range(3):
        bar(p, j - 0.3, j + 0.3, float(pi[j]), GREEN)
        s.text(*p.P(j, float(pi[j]) + 0.03), ['43/146', '35/146', '68/146'][j], size=11, weight='bold')
    s.text(530, 40, 'π = (0.2945, 0.2397, 0.4658)', size=12, weight='bold')
    s.text(340, 340, 'Every arrow is present, so each state reaches every other (irreducible); self-loops make it aperiodic.',
           size=12, color=GREY)
    s.save('ssg411-regular.svg', OUT)

    s = Svg(680, 300, 'Dell and Gateway in the long run: the diagram and the steady shares 7/9 and 2/9')
    diagram(s, [(110, 150), (290, 150)], DELL, ['D', 'G'], [math.pi, 0], bend=40)
    s.text(200, 40, 'D = Dell, G = Gateway', size=12, weight='bold')
    s.text(200, 268, 'Each row of P adds to 1: 0.90 + 0.10, 0.35 + 0.65', size=11, color=GREY)
    p = Plot(s, 440, 50, 200, 180, -0.6, 1.6, 0, 0.85)
    p.axes(range(2), [0, 0.25, 0.5, 0.75], 'state', 'long-run share', xfmt=lambda v: 'DG'[v], yfmt=fmt(2))
    pi = steady(DELL)
    for j in range(2):
        bar(p, j - 0.3, j + 0.3, float(pi[j]), GREEN if j == 0 else BLUE)
        s.text(*p.P(j, float(pi[j]) + 0.03), ['7/9', '2/9'][j], size=12, weight='bold')
    s.text(540, 290, 'π = (7/9, 2/9) = (0.778, 0.222)', size=11, color=GREY)
    s.save('ssg411-dell-steady.svg', OUT)

    s = Svg(680, 320, 'Long-run cost per step: the steady shares times the costs add to 3.1 units')
    shares = [Fr(1, 5), Fr(1, 2), Fr(3, 10)]
    costs = [4, 1, 6]
    p = Plot(s, 60, 50, 240, 190, -0.6, 2.6, 0, 0.6)
    p.axes(range(3), [0, 0.25, 0.5], 'state', 'long-run share', xfmt=lambda v: f'{v + 1}', yfmt=fmt(2))
    for j in range(3):
        bar(p, j - 0.3, j + 0.3, float(shares[j]), BLUE)
        s.text(*p.P(j, float(shares[j]) + 0.025), ['0.2', '0.5', '0.3'][j], size=12, weight='bold')
    s.text(180, 32, 'Long-run shares π', size=12, weight='bold')
    p = Plot(s, 400, 50, 240, 190, -0.6, 2.6, 0, 2)
    p.axes(range(3), [0, 0.5, 1, 1.5, 2], 'state', 'share × cost per step', xfmt=lambda v: f'{v + 1}', yfmt=fmt(1))
    for j in range(3):
        c = shares[j] * costs[j]
        bar(p, j - 0.3, j + 0.3, float(c), ORANGE if j == 2 else GREEN)
        s.text(*p.P(j, float(c) + 0.07), ['0.8', '0.5', '1.8'][j], size=12, weight='bold')
    s.text(520, 32, 'Each share times its cost', size=12, weight='bold')
    s.text(340, 302, '0.2(4) + 0.5(1) + 0.3(6) = 0.8 + 0.5 + 1.8 = 3.1 units per step', size=12, color=GREY)
    s.save('ssg411-longrun-cost.svg', OUT)


# ================================================================ 05: absorbing chains

def check_absorbing():
    # farms: states A, B (absorbing), Farming
    Q = [[Fr('0.5')]]
    R = [[Fr('0.1'), Fr('0.4')]]
    Fm = inverse([[1 - Q[0][0]]])
    assert Fm == [[Fr(2)]]
    assert mul(Fm, R) == [[Fr('0.2'), Fr('0.8')]]
    # notes: Q = [0.3], R = [0.2, 0.5]
    Fn = inverse([[1 - Fr('0.3')]])
    assert Fn == [[Fr(10, 7)]]
    assert mul(Fn, [[Fr('0.2'), Fr('0.5')]]) == [[Fr(2, 7), Fr(5, 7)]]
    # gambler's ruin on 0..3, p = 1/2: transient 1, 2; absorbing 0, 3
    Qg = [[Fr(0), Fr(1, 2)], [Fr(1, 2), Fr(0)]]
    Rg = [[Fr(1, 2), Fr(0)], [Fr(0), Fr(1, 2)]]
    IQ = [[Fr(int(i == j)) - Qg[i][j] for j in range(2)] for i in range(2)]
    Fg = inverse(IQ)
    assert Fg == [[Fr(4, 3), Fr(2, 3)], [Fr(2, 3), Fr(4, 3)]]
    assert mul(Fg, Rg) == [[Fr(2, 3), Fr(1, 3)], [Fr(1, 3), Fr(2, 3)]]
    assert [sum(r) for r in Fg] == [2, 2]
    # your turn: Q = [0.6], R = [0.3, 0.1]
    Fy = inverse([[1 - Fr('0.6')]])
    assert Fy == [[Fr(5, 2)]] and mul(Fy, [[Fr('0.3'), Fr('0.1')]]) == [[Fr(3, 4), Fr(1, 4)]]
    # the notes' 4-state matrix: 2 and 4 absorbing, but 1 and 3 can never reach them
    P4 = F([[0.6, 0, 0.4, 0], [0, 1, 0, 0], [0.9, 0, 0.1, 0], [0, 0, 0, 1]])
    assert row_sums_one(P4) and not is_regular(P4)
    Pk = mpow(P4, 30)
    assert Pk[0][1] == 0 and Pk[0][3] == 0 and Pk[2][1] == 0 and Pk[2][3] == 0


def draw_absorbing():
    s = Svg(680, 330, 'Farms bought by two companies: an absorbing chain and where it ends')
    pos = [(90, 230), (330, 230), (210, 90)]
    P = [[1, 0, 0], [0, 1, 0], [0.1, 0.4, 0.5]]
    diagram(s, pos, P, ['A', 'B', 'F'], [math.pi / 2, math.pi / 2, -math.pi / 2], bend=0)
    s.text(210, 320, 'A, B: sold to company A or B (absorbing). F: still farming.', size=11, color=GREY)
    p = Plot(s, 470, 60, 170, 170, -0.6, 1.6, 0, 1)
    p.axes(range(2), [0, 0.25, 0.5, 0.75, 1], 'company', 'share of farms bought', xfmt=lambda v: 'AB'[v],
           yfmt=fmt(2))
    bar(p, -0.3, 0.3, 0.2, ORANGE)
    bar(p, 0.7, 1.3, 0.8, BLUE)
    s.text(*p.P(0, 0.26), '0.2', size=12, weight='bold')
    s.text(*p.P(1, 0.86), '0.8', size=12, weight='bold')
    s.text(555, 36, 'F = (1 - 0.5)⁻¹ = 2;  FR = [0.2, 0.8]', size=12, weight='bold')
    s.save('ssg411-farms.svg', OUT)

    s = Svg(680, 280, "Gambler's ruin with 0 to 3 naira: two absorbing ends")
    xs = [100, 260, 420, 580]
    pos = [(x, 120) for x in xs]
    Pg = [[1, 0, 0, 0], [0.5, 0, 0.5, 0], [0, 0.5, 0, 0.5], [0, 0, 0, 1]]
    diagram(s, pos, Pg, ['0', '1', '2', '3'], [-math.pi / 2] * 4, bend=26)
    state(s, xs[0], 120, '0', RED)
    state(s, xs[3], 120, '3', GREEN)
    table(s, 150, 190, ['start', 'P(ruined)', 'P(reaches 3)', 'expected bets'],
          [['1', '2/3', '1/3', '2'], ['2', '1/3', '2/3', '2']], [70, 100, 110, 110])
    s.save('ssg411-gamblers-ruin.svg', OUT)


# ================================================================ 02: the Poisson process

def check_poisson():
    close(pois(0.5, 0) + pois(0.5, 1), 0.9098, 5e-5)                       # injuries
    close(1 - exp(-3) * (1 + 3 + 4.5), 0.5768, 5e-5)                         # ice cream >= 3
    close(pois_cdf(3, 7), 0.9881, 5e-5)                                     # <= 7
    close(1 - pois_cdf(12, 20), 0.0116, 5e-5)                               # month (4 weeks), > 20
    close(pois(10 / 3, 2), 0.1982, 5e-5)                                    # grocery
    close(pois(10 / 3, 3), 0.2202, 5e-5)
    close(pois(20 / 3, 7), 0.1478, 5e-5)
    close(pois(10 / 3, 3) * pois(20 / 3, 7), 0.0325, 5e-5)
    # E[X^2] = lambda^2 + lambda, numerically for lambda = 3
    close(sum(k * k * pois(3, k) for k in range(80)), 12, 1e-9)
    close(sum(k * (k - 1) * pois(3, k) for k in range(80)), 9, 1e-9)
    # waiting times: rate 2 per hour; 10th event
    close(10 / 2, 5)
    close(exp(-2 * 2), 0.0183, 5e-5)
    # S_n is gamma: P(S_3 > 1) at rate 2 equals P(N(1) < 3)
    close(pois_cdf(2, 2), 0.6767, 5e-5)
    # your turn: calls at 4 an hour, P(no call in 30 minutes), P(at least 2 in 30 minutes)
    close(exp(-2), 0.1353, 5e-5)
    close(1 - 3 * exp(-2), 0.5940, 5e-5)


def draw_poisson():
    s = Svg(680, 322, 'A Poisson process: the count N(t) jumps by one at each event; the gaps are exponential')
    p = Plot(s, 70, 40, 560, 190, 0, 3, 0, 8)
    p.axes([0, 0.5, 1, 1.5, 2, 2.5, 3], [0, 2, 4, 6, 8], '', 'N(t)', xfmt=lambda v: f'{v:g}')
    s.text(350, 286, 'time t (hours)', size=12)
    times = [0.4, 0.75, 1.3, 1.55, 2.1, 2.35, 2.8]   # one illustrative run, about 2.3 events an hour
    pts = [(0, 0)]
    for i, tt in enumerate(times):
        pts += [(tt, i), (tt, i + 1)]
    pts.append((3, len(times)))
    p.curve(pts, BLUE)
    prev = 0.0
    for i, tt in enumerate(times[:4]):
        (x0, y0), (x1, _) = p.P(prev, 0), p.P(tt, 0)
        s.line(x0 + 1, y0 + 26, x1 - 1, y0 + 26, color=ORANGE, width=3)
        s.text((x0 + x1) / 2, y0 + 40, f'T{i + 1}', size=11, color=ORANGE, weight='bold')
        prev = tt
    for tt in times:
        p.dot(tt, 0, RED, r=3)
    s.text(340, 312, 'Red dots: event times S1, S2, ...  Orange: the gaps T1, T2, ..., each exponential with mean 1/λ.',
           size=12, color=GREY)
    s.save('ssg411-poisson-path.svg', OUT)

    s = Svg(680, 320, 'Ice-cream packs: Poisson with 3 a week, and 12 in a four-week month')
    p = Plot(s, 70, 50, 250, 190, -0.6, 10.6, 0, 0.25)
    p.axes(range(0, 11, 2), [0, 0.1, 0.2], 'packs in a week, x', 'P(X = x)', yfmt=fmt(1))
    for k in range(11):
        bar(p, k - 0.32, k + 0.32, pois(3, k), ORANGE if k >= 3 else BLUE)
    s.text(*p.P(7, 0.2), 'P(X ≥ 3) = 0.5768', size=12, color=ORANGE, weight='bold')
    s.text(*p.P(7, 0.17), 'P(X ≤ 7) = 0.9881', size=12, weight='bold')
    s.text(195, 30, 'One week: λ = 3', size=13, weight='bold')
    q = Plot(s, 410, 50, 240, 190, 1.5, 26.5, 0, 0.12)
    q.axes(range(2, 27, 4), [0, 0.04, 0.08, 0.12], 'packs in a month, x', 'P(X = x)', yfmt=fmt(2))
    for k in range(2, 27):
        bar(q, k - 0.36, k + 0.36, pois(12, k), RED if k > 20 else BLUE)
    s.text(*q.P(21.5, 0.075), 'P(X > 20) = 0.0116', size=12, color=RED, weight='bold')
    s.text(530, 30, 'Four weeks: λ = 12', size=13, weight='bold')
    s.text(340, 305, 'The rate scales with the length of the interval: 3 a week is 12 in four weeks.', size=12, color=GREY)
    s.save('ssg411-icecream.svg', OUT)

    s = Svg(680, 220, 'Grocery arrivals at 10 an hour: two disjoint intervals are independent')
    x0, x1 = 60, 620
    y = 90
    s.line(x0, y, x1, y, width=2)
    for frac, lab in ((0, '10:00'), (1 / 3, '10:20'), (1, '11:00')):
        xx = x0 + frac * (x1 - x0)
        s.line(xx, y - 8, xx, y + 8, width=2)
        s.text(xx, y + 26, lab, size=12)
    s.rect(x0, y - 40, (x1 - x0) / 3, 28, ORANGE, opacity=0.25, stroke=ORANGE)
    s.text(x0 + (x1 - x0) / 6, y - 21, '20 min: λt = 10/3', size=12, weight='bold')
    s.rect(x0 + (x1 - x0) / 3, y - 40, 2 * (x1 - x0) / 3, 28, BLUE, opacity=0.18, stroke=BLUE)
    s.text(x0 + 2 * (x1 - x0) / 3, y - 21, '40 min: λt = 20/3', size=12, weight='bold')
    s.text(x0 + (x1 - x0) / 6, 150, 'P(3) = 0.2202', size=12, color=ORANGE, weight='bold')
    s.text(x0 + 2 * (x1 - x0) / 3, 150, 'P(7) = 0.1478', size=12, color=BLUE, weight='bold')
    s.text(340, 190, 'Both together: 0.2202 × 0.1478 = 0.0325, because the counts do not overlap.', size=12, color=GREY)
    s.save('ssg411-grocery.svg', OUT)


# ================================================================ 07: memoryless, superposition, thinning

def check_memoryless():
    # thinning (Example 18.2): men ~ Poisson(5), independent of women
    close(pois(5, 10), 0.0181, 5e-5)
    close(1 - pois_cdf(5, 9), 0.0318, 5e-5)
    # hitchhiker (Example 18.3): pick-up rate 1 per hour, P(N(2) <= 1)
    close(exp(-2) * 3, 0.4060, 5e-5)
    # order of events (Example 18.4)
    close((5 / 6) ** 5, 0.4019, 5e-5)
    close(sum(comb(6, k) * (5 / 6) ** k * (1 / 6) ** (6 - k) for k in (5, 6)), 11 * 5 ** 5 / 6 ** 6, 1e-12)
    close(11 * 5 ** 5 / 6 ** 6, 0.7368, 5e-5)
    # three friends (Example 18.5): rates 2, 1, 0.4 per hour
    assert Fr(2) / (2 + 1 + Fr(2, 5)) == Fr(10, 17)
    close(10 / 17, 0.5882, 5e-5)
    close(1 / (2 + 1 + 0.4) * 60, 17.65, 5e-3)
    # memoryless check with rate 0.5: P(X > 3 | X > 1) = P(X > 2)
    close(exp(-0.5 * 3) / exp(-0.5 * 1), exp(-0.5 * 2), 1e-12)
    close(exp(-1), 0.3679, 5e-5)
    # ferry: E[total wait] = lambda T^2 / 2; with lambda = 2 per minute, T = 15
    close(2 * 15 ** 2 / 2, 225)
    # simulate the ferry to be sure of the formula (mean of sum of (T - arrival time))
    rng = random.Random(1)
    tot, runs = 0.0, 20000
    for _ in range(runs):
        t = rng.expovariate(2)
        while t < 15:
            tot += 15 - t
            t += rng.expovariate(2)
    close(tot / runs, 225, 3)
    # parking: two hours a day, passes at rate lam; lam = 0.5 -> 1 - e^-1
    close(1 - exp(-2 * 0.5), 0.6321, 5e-5)
    # displaced customer (2024/25 Q4b(i)): lam1 = 1, lam2 = 2, mu = 0.5
    l1, l2, mu = 1.0, 2.0, 0.5
    close(l1 / (l1 + mu) * l2 / (l2 + mu), 0.5333, 5e-5)
    # (ii) stays longer than 1 time unit but does not complete: A ~ Exp(mu), S = T1 + T2
    exact = mu / (l2 - l1) * (l2 * exp(-(mu + l1)) / (mu + l1) - l1 * exp(-(mu + l2)) / (mu + l2))
    two_term = (exp(-(mu + l1)) * mu / (l1 + mu)
                + l1 * mu / (l2 - l1) * (exp(-(mu + l1)) / (mu + l1) - exp(-(mu + l2)) / (mu + l2)))
    close(exact, two_term, 1e-12)
    close(exact, 0.1323, 5e-5)
    rng = random.Random(2)
    hits = sum(1 for _ in range(200000)
               if (lambda a, t: 1 < a < t)(rng.expovariate(mu), rng.expovariate(l1) + rng.expovariate(l2)))
    close(hits / 200000, exact, 3e-3)
    # maintenance (2024/25 Q1b): mu = 2 per day, h = 0.5 day, repair mean 1/lam = 0.25 day.
    # E[W] = (1 - mu h e^-mu h - e^-mu h) / (mu e^-mu h) = (e^(mu h) - 1 - mu h) / mu; the 1/mu matters when mu != 1
    m, h = 2.0, 0.5
    EW = (1 - m * h * exp(-m * h) - exp(-m * h)) / (m * exp(-m * h))
    close(EW, (exp(m * h) - 1 - m * h) / m, 1e-12)
    close(exp(-m * h), 0.3679, 5e-5)
    close(EW, 0.3591, 5e-5)
    close(EW + h, 0.8591, 5e-5)
    close((EW + h) / (EW + h + 0.25), 0.7746, 5e-5)
    # check EW by simulation: total time spent in completed maintenance cycles before the first gap > h
    rng = random.Random(3)
    tot = 0.0
    for _ in range(100000):
        while True:
            g = rng.expovariate(m)
            if g > h:
                break
            tot += g
    close(tot / 100000, EW, 4e-3)


def draw_memoryless():
    s = Svg(680, 290, 'Thinning: one Poisson stream of customers splits into two independent streams')
    arrow(s, 60, 140, 230, 140, BLUE, 3)
    s.text(140, 122, 'all customers', size=12, weight='bold')
    s.text(140, 165, 'λ = 10 an hour', size=12)
    s.circle(260, 140, 26, '#ffffff', GREY)
    s.text(260, 145, 'p = ½', size=12, weight='bold')
    arrow(s, 285, 125, 450, 70, ORANGE, 3)
    arrow(s, 285, 155, 450, 210, PURPLE, 3)
    s.text(530, 62, 'women: rate 5', size=13, color=ORANGE, weight='bold')
    s.text(530, 82, 'exactly 10 seen', size=12)
    s.text(530, 210, 'men: rate 5', size=13, color=PURPLE, weight='bold')
    s.text(530, 230, 'P(10) = 0.0181', size=12)
    s.text(530, 250, 'P(≥ 10) = 0.0318', size=12)
    s.text(340, 282, 'The two thinned streams are independent, so knowing the women tells you nothing about the men.',
           size=12, color=GREY)
    s.save('ssg411-thinning.svg', OUT)

    s = Svg(680, 312, 'Competing exponential clocks: who rings first, and when')
    p = Plot(s, 80, 50, 260, 190, -0.6, 2.6, 0, 0.7)
    p.axes(range(3), [0, 0.2, 0.4, 0.6], 'friend', 'P(calls first)', xfmt=lambda v: 'ABC'[v], yfmt=fmt(1))
    rates = [2, 1, 0.4]
    for j, (r, col) in enumerate(zip(rates, (ORANGE, BLUE, GREEN))):
        pr = r / sum(rates)
        bar(p, j - 0.3, j + 0.3, pr, col)
        s.text(*p.P(j, pr + 0.03), ['10/17', '5/17', '2/17'][j], size=12, weight='bold')
    s.text(210, 30, 'Rates 2, 1, 0.4 per hour', size=13, weight='bold')
    q = Plot(s, 420, 50, 220, 190, 0, 2, 0, 1)
    q.axes([0, 0.5, 1, 1.5, 2], [0, 0.5, 1], 'hours', 'P(no call yet)', xfmt=lambda v: f'{v:g}', yfmt=fmt(1))
    for r, col in zip(rates, (ORANGE, BLUE, GREEN)):
        q.curve([(t / 50, exp(-r * t / 50)) for t in range(101)], col, width=1.6)
    q.curve([(t / 50, exp(-3.4 * t / 50)) for t in range(101)], RED, width=2.6)
    for lab, r, col in (('A', 2, ORANGE), ('B', 1, BLUE), ('C', 0.4, GREEN)):
        s.text(*q.P(1.6, exp(-r * 1.6) + 0.04), lab, size=12, color=col, weight='bold')
    s.text(*q.P(1.1, 0.16), 'first call: rate 3.4', size=12, color=RED, weight='bold')
    s.text(530, 30, 'The minimum is exponential too', size=13, weight='bold')
    s.text(340, 304, 'P(A first) = 2 / (2 + 1 + 0.4); the time of the first call has mean 1/3.4 hour, about 17.6 minutes.',
           size=12, color=GREY)
    s.save('ssg411-race.svg', OUT)

    s = Svg(680, 312, 'The ferry: passengers arrive at random; each waits until the boat leaves at time T')
    p = Plot(s, 80, 50, 400, 190, 0, 15, 0, 15)
    p.axes([0, 5, 10, 15], [0, 5, 10, 15], 'arrival time of a passenger (minutes)', 'that passenger’s wait')
    pts = [(0, 15), (15, 0), (15, 0), (0, 0)]
    d = 'M ' + ' L '.join(f'{x:.1f} {y:.1f}' for x, y in (p.P(*q) for q in pts)) + ' Z'
    s.add(f'<path d="{d}" fill="{ORANGE}" fill-opacity="0.18" stroke="none"/>')
    p.curve([(0, 15), (15, 0)], ORANGE)
    rng = random.Random(5)
    t = rng.expovariate(0.5)
    while t < 15:
        p.curve([(t, 0), (t, 15 - t)], BLUE, width=1.5)
        p.dot(t, 15 - t, BLUE, r=3)
        t += rng.expovariate(0.5)
    s.text(580, 80, 'Wait of one passenger', size=12, weight='bold')
    s.text(580, 100, 'arriving at time s: T − s', size=12)
    s.text(580, 140, 'Given n arrivals, they are', size=12)
    s.text(580, 160, 'uniform on [0, T]: mean wait T/2', size=12)
    s.text(580, 200, 'E[total] = λT · T/2 = λT²/2', size=13, color=ORANGE, weight='bold')
    s.text(340, 304, 'The shaded triangle has area T²/2; arrivals at rate λ make the expected sum of the blue lines λT²/2.',
           size=12, color=GREY)
    s.save('ssg411-ferry.svg', OUT)


# ================================================================ 04/06: Chebyshev's inequality

def check_chebyshev():
    close(1 - 1 / 2 ** 2, 0.75)
    close(1 - 1 / 3 ** 2, 0.8889, 5e-5)
    close(2 * Phi(2) - 1, 0.9545, 5e-5)
    close(2 * Phi(3) - 1, 0.9973, 5e-5)
    # machine output: mean 50, sd 5; within 40 to 60 -> k = 2
    close(10 / 5, 2)
    # sample size: P(|mean - mu| < 0.5 sigma) >= 0.95 -> 4/n <= 0.05
    n = 1
    while 1 / (0.5 ** 2 * n) > 0.05:
        n += 1
    assert n == 80
    # fair die, mean 3.5, var 35/12; P(|X - 3.5| >= 2.5) exact 1/3 vs bound
    var = sum((k - 3.5) ** 2 for k in range(1, 7)) / 6
    close(var, 35 / 12, 1e-12)
    close(var / 2.5 ** 2, 0.4667, 5e-5)
    # your turn: mean 100, sd 8, interval 84 to 116 -> k = 2, at least 0.75; 76 to 124 -> k = 3, 0.8889
    close(16 / 8, 2)
    close(24 / 8, 3)


def draw_chebyshev():
    s = Svg(680, 312, "Chebyshev's guarantee against what a normal distribution actually gives")
    p = Plot(s, 80, 50, 400, 190, 1, 4, 0, 1)
    p.axes([1, 1.5, 2, 2.5, 3, 3.5, 4], [0, 0.25, 0.5, 0.75, 1], 'k (standard deviations from the mean)',
           'P(within kσ)', xfmt=lambda v: f'{v:g}', yfmt=fmt(2))
    p.curve([(1 + i / 100, 1 - 1 / (1 + i / 100) ** 2) for i in range(301)], RED)
    p.curve([(1 + i / 100, 2 * Phi(1 + i / 100) - 1) for i in range(301)], BLUE)
    p.dot(2, 0.75, RED)
    p.dot(2, 2 * Phi(2) - 1, BLUE)
    s.text(*p.P(2.25, 0.66), '0.75', size=12, color=RED, weight='bold')
    s.text(*p.P(2.15, 0.87), '0.9545', size=12, color=BLUE, weight='bold')
    legend(s, 510, 90, [('Chebyshev: 1 − 1/k²', RED, None)])
    legend(s, 510, 116, [('normal: 2Φ(k) − 1', BLUE, None)])
    s.text(590, 160, 'The bound holds for every', size=12)
    s.text(590, 178, 'distribution, so it is weaker', size=12)
    s.text(590, 196, 'than any single one.', size=12)
    s.text(340, 304, 'At k = 2 Chebyshev promises at least 75%; a normal variable actually gives 95.45%.', size=12,
           color=GREY)
    s.save('ssg411-chebyshev.svg', OUT)


# ================================================================ OR 19: finite queues

def mm1(lam, mu):
    r = lam / mu
    return dict(rho=r, p0=1 - r, L=r / (1 - r), Lq=r * r / (1 - r), W=1 / (mu - lam), Wq=lam / (mu * (mu - lam)))


def mm1n(lam, mu, N):
    r = lam / mu
    p0 = (1 - r) / (1 - r ** (N + 1))
    ps = [p0 * r ** n for n in range(N + 1)]
    L = sum(n * p for n, p in enumerate(ps))
    le = lam * (1 - ps[N])
    Lq = L - (1 - p0)
    return dict(ps=ps, L=L, lam_eff=le, Lq=Lq, Wq=Lq / le, W=L / le)


def check_queue():
    d = mm1(24, 40)           # 2 cars every 5 minutes = 24 an hour; service mean 1.5 min = 40 an hour
    close(d['rho'], 0.6)
    close(d['p0'], 0.4)
    close(d['Lq'], 0.9)
    close(d['L'], 1.5)
    close(d['Wq'], 0.0375)
    close(d['Wq'] * 60, 2.25)
    close(d['W'] * 60, 3.75)
    close(0.6 ** 11, 0.0036, 5e-5)
    q = mm1n(5, 8, 5)
    for got, want in zip(q['ps'], [0.399, 0.249, 0.156, 0.097, 0.061, 0.038]):
        close(got, want, 5e-4)
    close(sum(q['ps']), 1, 1e-12)
    close(1 - q['ps'][5], 0.962, 5e-4)
    close(5 * 0.038, 0.19)
    close(q['L'], 1.286, 5e-4)
    # with the paper's rounded table values
    tab = [0.399, 0.249, 0.156, 0.097, 0.061, 0.038]
    close(sum(n * p for n, p in enumerate(tab)), 1.286, 5e-4)
    close(5 * (1 - 0.038), 4.81)
    close(1.286 - (1 - 0.399), 0.685, 5e-4)
    close(0.685 / 4.81, 0.1424, 5e-5)
    close(0.1424 * 60, 8.54, 5e-3)
    close(1.286 / 4.81, 0.2674, 5e-5)
    close(q['Wq'], 0.1424, 5e-4)
    # your turn: M/M/1/3, lambda = 6, mu = 6 (rho = 1): all four states equal, 1/4 each
    lam = 6
    ps = [0.25] * 4
    close(lam * ps[3], 1.5)
    close(sum(n * p for n, p in enumerate(ps)), 1.5)


def draw_queue():
    s = Svg(680, 310, 'Drive-in: M/M/1 with ρ = 0.6; the chance there are more than 10 cars')
    p = Plot(s, 80, 50, 540, 190, -0.6, 14.6, 0, 0.45)
    p.axes(range(15), [0, 0.1, 0.2, 0.3, 0.4], 'cars at the restaurant, n', 'P(n)', yfmt=fmt(1))
    for n in range(15):
        bar(p, n - 0.32, n + 0.32, 0.4 * 0.6 ** n, RED if n > 10 else (GREEN if n == 0 else BLUE))
    s.text(*p.P(0.9, 0.42), 'idle: p0 = 0.4', size=12, color=GREEN, weight='bold', anchor='start')
    s.text(*p.P(11, 0.08), 'n > 10: 0.6¹¹ = 0.0036', size=12, color=RED, weight='bold')
    s.text(340, 298, 'Each bar is 0.6 times the one before: p(n) = (1 − ρ)ρⁿ. Lq = 0.9 car, Wq = 2.25 minutes.',
           size=12, color=GREY)
    s.save('ssg411-drive-in.svg', OUT_OR)

    q = mm1n(5, 8, 5)
    s = Svg(680, 310, 'M/M/1/5: at most five in the system; arrivals that find it full are lost')
    p = Plot(s, 80, 50, 300, 190, -0.6, 5.6, 0, 0.45)
    p.axes(range(6), [0, 0.1, 0.2, 0.3, 0.4], 'customers in the system, n', 'P(n)', yfmt=fmt(1))
    for n, pn in enumerate(q['ps']):
        bar(p, n - 0.32, n + 0.32, pn, RED if n == 5 else BLUE)
        s.text(*p.P(n, pn + 0.015), f'{pn:.3f}', size=11, weight='bold')
    s.text(530, 80, 'λ = 5 an hour, μ = 8 an hour', size=12, weight='bold')
    s.text(530, 110, 'turned away: P5 = 0.038', size=12, color=RED)
    s.text(530, 130, 'rate lost: 5 × 0.038 = 0.19 an hour', size=12, color=RED)
    s.text(530, 160, 'effective λ = 5(1 − 0.038) = 4.81', size=12)
    s.text(530, 180, 'L = 1.286,  Lq = 0.685', size=12)
    s.text(530, 200, 'Wq = 0.685 / 4.81 = 0.142 h', size=12)
    s.text(340, 298, "Little's law must use the rate of customers who actually get in, not the arrival rate.", size=12,
           color=GREY)
    s.save('ssg411-mm15.svg', OUT_OR)


# ================================================================ question bank extras

def check_bank():
    # 2023/24 Q1b(iii) Dell steady state written two ways
    assert Fr('0.35') / Fr('0.45') == Fr(7, 9)
    # 2024/25 Q2c parking with lam = 1: 1 - e^-2
    close(1 - exp(-2), 0.8647, 5e-5)
    # 2021/22 Q1a ferry: lambda T^2 / 2 (checked by simulation in check_memoryless)
    # 2025/26 Q6d: (b, a)/(a + b) checked in check_steady


# ================================================================ main

def main():
    for name in sorted(globals()):
        if name.startswith('check_'):
            globals()[name]()
    for name in sorted(globals()):
        if name.startswith('draw_'):
            globals()[name]()
    print('all SSG 411 numbers check out')


if __name__ == '__main__':
    main()
