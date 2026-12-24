"""Draw the pictures for the GEG 412 mock exams, and check every number, mark and topic in them.

    python3 scripts/diagrams/geg412_mocks.py      # run from the vault root

The papers are old-unilag-systems-engineering/400l/geg-412-mock-exam-1.md to -4.md. Each figure is worked out
here with the methods of numerical_geg412.py, then looked for in the paper, so a changed figure fails here.
Output: mathematics/images/geg412-m*.svg.
"""
import math
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from numerical_geg412 import (BLUE, GREEN, GREY, ORANGE, OUT, PURPLE, RED, aitken, arrow, box, crank_nicolson,  # noqa: E402
                              divided, eliminate, euler, fn_pts, ftcs, gauss_seidel, heun, jacobi, lagrange,
                              lagrange_weights, legend, newton, newton_poly, regula_falsi, rk4, secant)
from svgkit import INK, Svg  # noqa: E402
from systems_simulation import Plot  # noqa: E402

FOLDER = 'old-unilag-systems-engineering/400l'
COUNT = 0

# every topic on the GEG 412 course page, and words that must appear in Mock 3 or Mock 4
TOPICS = {
    'Errors, accuracy and stability': 'ill-conditioned', 'Applications to non-linear equations': 'root of',
    'Bisection, regula falsi, Newton and secant': 'regula falsi', 'Fixed-point iteration and Aitken': 'aitken',
    'Multi-variable Newton': 'jacobian', 'Linear systems': 'solve', 'Partial pivoting': 'partial pivoting',
    'Jacobi and Gauss–Seidel': 'jacobi method', 'Eigenvalues': 'eigenvalue', 'Finite difference operators': r'\\nabla',
    'Lagrange': 'lagrange', 'Divided differences': 'divided-difference', 'ODEs': 'runge–kutta', 'PDEs': 'hyperbolic',
    'Finite difference method': 'finite difference method', 'Finite element method': 'finite element method',
}


def paper(n):
    with open(f'{FOLDER}/geg-412-mock-exam-{n}.md') as f:
        return f.read()


def part(text, q, letter):
    """The text of one ### part of one question."""
    body = re.search(rf'^## Question {q}\n(.*?)(?=^## )', text, re.M | re.S).group(1)
    return re.search(rf'^### \({letter}\).*?(?=^### |\Z)', body, re.M | re.S).group(0)


def num(text, value, dp):
    """The value, rounded to dp places, must be printed in the text as a whole number, not inside a longer one."""
    global COUNT
    s = f'{abs(float(value)) + 1e-12:.{dp}f}'
    sign = '[-−]' if value < 0 and float(s) != 0 else ''
    assert re.search(rf'{sign}(?<![\d.]){re.escape(s)}(?!\d)', text), f'{s} (from {value}) not found'
    COUNT += 1


def nums(text, values, dp):
    for v in values:
        num(text, v, dp)


def check_shape(text):
    """Three questions of 20 marks; each part's marker, its question line and its solution agree on the marks."""
    for q in (1, 2, 3):
        body = re.search(rf'^## Question {q}\n(.*?)(?=^## )', text, re.M | re.S).group(1)
        total = 0
        for p in re.split(r'^### ', body, flags=re.M)[1:]:
            m = int(re.search(r'marks="(\d+)"', p).group(1))
            asked, solved = p.split('<details>')
            assert f'({m} marks)' in asked, p[:60]
            got = 0
            for t in re.findall(r'\(([^()]*\bmarks?\b[^()]*)\)', solved):
                k = int(re.match(r'(\d+)', t).group(1))
                got += k * (sum_each(solved, t) if 'each' in t and re.match(r'1 mark each|1 each', t) else 1)
            assert got == m, (q, p[:40], got, m)
            total += m
        assert total == 20, (q, total)


def sum_each(solved, _t):
    """'(1 mark each)' covers the numbered list that follows it."""
    return len(re.findall(r'^\d\. ', solved, re.M))


# ================================================================ Mock 1 (2025/26)

F1 = lambda x: math.sin(x) - math.exp(-x)      # noqa: E731
DF1 = lambda x: math.cos(x) + math.exp(-x)     # noqa: E731
SKY = rk4(lambda t, v: 9.81 - 0.2 * v, 0, 0, 1, 5)
ROD1 = crank_nicolson([0, 50, 100, 50, 0], 1, 2)


def checks_mock1():
    t = paper(1)
    check_shape(t)
    b = part(t, 1, 'b')
    root = newton(F1, DF1, 0.6, 30)[-1]
    nums(b, [math.sin(1.2), math.exp(-1.2), F1(1.2), math.sin(1.4), math.exp(-1.4), F1(1.4), F1(0.5), F1(0.7), F1(0.6), root], 6)
    s = secant(F1, 0.5, 0.6, 1)[-1]
    rf = regula_falsi(F1, 0.5, 0.7, 2)
    nw = newton(F1, DF1, rf[0][2], 1)[-1]
    nums(b, [s, rf[0][2], rf[0][3], DF1(rf[0][2]), nw, aitken(0.5, 0.6, s), s - 0.6, s - 1.2 + 0.5], 6)
    a2 = aitken(0.7, rf[0][2], rf[1][2])
    nums(b, [rf[1][2], a2], 6)
    assert abs(aitken(0.5, 0.6, s) - root) > abs(s - root)          # Aitken makes Hybrid 1 worse
    assert 17 <= (rf[1][2] - root) / abs(a2 - root) < 18
    c = part(t, 1, 'c')
    num(c, (0.9604 - 0.9735) / -0.1105, 6)
    num(c, 3.4 + 0.2 * (0.9604 - 0.9735) / (0.9514 - 0.9735), 4)
    a = part(t, 2, 'a')
    gs = gauss_seidel([[8, -3, 2], [4, 11, -1], [-2, 5, 10]], [20, 33, -9], 2)
    nums(a, gs[0][1:] + gs[1], 6)
    b = part(t, 2, 'b')
    T = [y for _, y in euler(lambda t, y: -0.07 * (y - 25), 0, 90, 1, 5)]
    nums(b, T[2:], 4)
    num(b, T[1], 2)
    num(b, T[5], 2)
    exact = 25 + 65 * math.exp(-0.35)
    num(b, exact, 2)
    num(b, exact - T[5], 2)
    c = part(t, 2, 'c')
    nums(c, SKY[1][2][:1], 2)
    nums(c, [SKY[1][2][1]], 3)
    nums(c, [SKY[1][2][2]], 4)
    nums(c, [SKY[1][2][3]], 5)
    for _, v, k in SKY[2:]:
        nums(c, list(k) + [v], 6)
    num(c, SKY[1][1], 6)
    ex = 49.05 * (1 - math.exp(-1))
    num(c, ex, 4)
    num(c, abs(ex - SKY[5][1]), 4)
    a = part(t, 3, 'a')
    C, r = 2 * 0.001 / 0.2, 0.5 * 0.001 / 0.04
    num(a, C, 2)
    num(a, r, 4)
    num(a, 2 * 0.2 / 0.5, 1)
    u = [x * (1 - x) for x in (0, 0.2, 0.4, 0.6, 0.8, 1)]
    nums(a, [u[i] - C / 2 * (u[i + 1] - u[i - 1]) + r * (u[i + 1] - 2 * u[i] + u[i - 1]) for i in range(1, 5)], 4)
    assert abs(0.5 * 0.04 / 0.5 - 0.04) < 1e-12                     # r = 1/2 gives a step of 0.04
    b = part(t, 3, 'b')
    assert abs(0.04 * 6.25 / 0.25 - 1) < 1e-12
    nums(b, ROD1[1][1:3] + ROD1[2][1:3], 3)
    nums(b, ROD1[1][1:3] + [2 * ROD1[1][1], 14 * ROD1[2][1]], 6)


# ================================================================ Mock 2 (2023/24)

F2 = lambda x: x * math.exp(x) - 2             # noqa: E731
DF2 = lambda x: (x + 1) * math.exp(x)          # noqa: E731


def relay(f, df, a, b):
    x1 = (a + b) / 2
    lo, hi = (a, x1) if f(a) * f(x1) < 0 else (x1, b)
    x2 = regula_falsi(f, lo, hi, 1)[0][2]
    x3 = secant(f, x1, x2, 1)[-1]
    x4 = newton(f, df, x3, 1)[-1]
    return [x1, x2, x3, x4], newton(f, df, x4, 30)[-1]


def checks_mock2():
    t = paper(2)
    check_shape(t)
    b = part(t, 1, 'b')
    xs, root = relay(F2, DF2, 0, 1.5)
    nums(b, [F2(1.5), F2(0.75), xs[1], F2(xs[1]), xs[2], F2(xs[2]), DF2(xs[2]), xs[3], root], 6)
    num(b, abs(xs[3] - xs[2]), 4)
    assert abs(abs(xs[3] - root) - 9.5e-6) < 1e-7
    c = part(t, 1, 'c')
    p01, p02 = lagrange([2.1, 2.3], [0.9735, 0.9604], 2.37), lagrange([2.1, 2.4], [0.9735, 0.9514], 2.37)
    nums(c, [p01, p02, lagrange([2.1, 2.3, 2.4], [0.9735, 0.9604, 0.9514], 2.37)], 6)
    a = part(t, 2, 'a')
    stages, _, x = eliminate([[1, 5, 4, 25], [2, 0.5, 1, 6], [5, 2, -3, 0]])
    nums(a, x + [stages[2][2][3], -0.3 / 4.6], 6)
    assert [float(v) for v in stages[2][1]] == [0, 4.6, 4.6, 25] and float(stages[2][2][2]) == 2.5
    b = part(t, 2, 'b')
    rk = rk4(lambda x, y: x + y, 0, 1, 0.1, 2)
    nums(b, [rk[1][1], rk[2][1], *rk[2][2], 2 * rk[2][2][1], 2 * rk[2][2][2]], 6)
    num(b, rk[1][2][3], 4)
    c = part(t, 2, 'c')
    nums(c, [y for _, y, _ in heun(lambda x, y: 1 + x * x, 1, -2, 0.01, 3)][1:], 6)
    nums(c, [1 + x * x for x in (1.01, 1.02, 1.03)], 4)
    # question 3, on eleven nodes, stepped from the weights
    w = [0.8, 0.2, 0.1, -0.1, 0.3, -0.3, 0.8, 0.2]
    b = part(t, 3, 'b')
    row = '| ' + ' | '.join(f'{v}'.replace('-', '−') for v in w) + ' |'
    assert row in b
    assert abs(sum(w[:4]) - 1) < 1e-12 and abs(sum(w[4:]) - 1) < 1e-12
    x = [i / 10 for i in range(11)]
    u1, u2 = [1 - v for v in x], [1 - 2 * v for v in x]
    n1 = [1.0] + [w[0] * u1[i] + w[1] * u1[i + 1] + w[2] * u2[i] + w[3] * u2[i + 1] for i in range(1, 10)]
    n2 = [1.0] + [w[4] * n1[i] + w[5] * n1[i + 1] + w[6] * u2[i] + w[7] * u2[i + 1] for i in range(1, 9)]
    for i in range(1, 9):
        assert abs(n1[i] - (1 - x[i])) < 1e-12 and abs(n2[i] - (0.99 - 2 * x[i])) < 1e-12
    nums(part(t, 3, 'd'), [n1[1], n2[1], n1[3], n2[3]], 2)


# ================================================================ Mock 3

F3 = lambda x: math.exp(x) + x - 4             # noqa: E731
DF3 = lambda x: math.exp(x) + 1                # noqa: E731
COLD_T, COLD_Y = [0, 2, 5, 6], [30, 22, 13, 11.4]
ROD3 = ftcs([0, 30, 60, 90, 60, 0], 0.4, 2)


def checks_mock3():
    t = paper(3)
    check_shape(t)
    a = part(t, 1, 'a')
    num(a, 0.0480 / 0.0121, 6)
    num(a, math.log2(0.0480 / 0.0121), 3)
    b = part(t, 1, 'b')
    xs, root = relay(F3, DF3, 0.5, 1.5)
    nums(b, [F3(0.5), F3(1.5), F3(1), xs[1], F3(xs[1]), xs[2], F3(xs[2]), DF3(xs[2]), xs[3], root], 6)
    num(b, abs(xs[3] - xs[2]), 5)
    num(b, abs(xs[3] - root), 8)
    c = part(t, 1, 'c')
    d = divided(COLD_T, COLD_Y)
    assert [[round(v, 9) for v in col] for col in d[1:]] == [[-4, -3, -1.6], [0.2, 0.35], [0.025]]
    num(c, newton_poly(COLD_T, d, 3), 2)
    a = part(t, 2, 'a')
    stages, _, x = eliminate([[1, 2, 3, 14], [4, 2, -1, 5], [2, -6, 2, -4]])
    assert x == [1, 2, 3]
    assert [float(v) for v in stages[1][1]] == [0, 1.5, 3.25, 12.75] and [float(v) for v in stages[1][2]] == [0, -7, 2.5, -6.5]
    nums(a, stages[2][2][2:] + [-1.5 / 7], 6)
    b = part(t, 2, 'b')
    nums(b, [173 / 29, 6221 / 1037], 6)
    A = lambda v: (5 * v[0] + 2 * v[1], 2 * v[0] + 2 * v[1])       # noqa: E731
    assert A((1, 0)) == (5, 2) and A((5, 2)) == (29, 14) and A((29, 14)) == (173, 86)
    assert 29 * 173 + 14 * 86 == 6221 and 29 ** 2 + 14 ** 2 == 1037 and 6 - 6221 / 1037 < 0.001
    assert 6 + 1 == 5 + 2 and 6 * 1 == 5 * 2 - 2 * 2
    c = part(t, 2, 'c')
    rk = rk4(lambda t, y: 2 - 0.5 * y, 0, 1, 0.5, 1)[1]
    ex = 4 - 3 * math.exp(-0.25)
    nums(c, [rk[1], rk[2][2], rk[2][3], ex, abs(rk[1] - ex)], 6)
    num(c, rk[2][1], 4)
    num(c, 1.75 - ex, 4)
    assert (1.75 - ex) / abs(rk[1] - ex) > 2000
    a = part(t, 3, 'a')
    assert [q * q - 4 * p * s for p, q, s in ((2, 3, 1), (1, 6, 9), (4, 2, 1))] == [1, 0, -12]
    assert 'hyperbolic' in a and 'parabolic' in a and 'elliptic' in a
    b = part(t, 3, 'b')
    assert [round(v, 9) for v in ROD3[1]] == [0, 30, 60, 66, 48, 0] and [round(v, 9) for v in ROD3[2]] == [0, 30, 50.4, 56.4, 36, 0]
    nums(b, ROD3[2][2:4], 1)
    assert abs(1e-4 * 40 / 0.01 - 0.4) < 1e-12 and abs(0.01 / 2e-4 - 50) < 1e-9
    c = part(t, 3, 'c')
    assert abs(6 * (2 / 3) - 3 * (2 / 3) - 2) < 1e-12 and abs(3 / 3 * 2 / 3 - 2 / 3) < 1e-12
    num(c, 2 / 3, 4)
    num(c, 3 * 0.5 * 0.5, 2)


# ================================================================ Mock 4

G4 = lambda x: math.log(x + 3)                 # noqa: E731
STAIRS = [1.0]
for _ in range(3):
    STAIRS.append(G4(STAIRS[-1]))
SYS_A, SYS_B = [[8, 1, -1], [1, -7, 2], [2, 1, 9]], [8, -4, 12]
CN4 = crank_nicolson([0, 60, 80, 60, 0], 1, 3)
EX4 = ftcs([0, 60, 80, 60, 0], 1, 3)


def checks_mock4():
    t = paper(4)
    check_shape(t)
    a = part(t, 1, 'a')
    nums(a, STAIRS[1:], 6)
    root = newton(lambda x: math.exp(x) - x - 3, lambda x: math.exp(x) - 1, 1.5, 30)[-1]
    acc = aitken(*STAIRS[1:])
    nums(a, [acc, root, STAIRS[3] - STAIRS[2], STAIRS[3] - 2 * STAIRS[2] + STAIRS[1]], 6)
    num(a, math.exp(1.5), 2)
    num(a, 1 / 4.5, 3)
    num(a, root - STAIRS[3], 4)
    num(a, acc - root, 4)
    b = part(t, 1, 'b')
    X, Y = 1.5, 1.3
    f, g, det = X * X + Y * Y - 4, X * X - Y - 1, -2 * X - 4 * X * Y
    num(b, det, 1)
    dx, dy = (-f * -1 - 2 * Y * -g) / det, (2 * X * -g - 2 * X * -f) / det
    y = (math.sqrt(13) - 1) / 2
    nums(b, [dx, dy, X + dx, Y + dy, math.sqrt(1 + y), y], 6)
    num(b, (X + dx) ** 2 + (Y + dy) ** 2 - 4, 5)
    num(b, (X + dx) ** 2 - (Y + dy) - 1, 5)
    assert [x ** 3 - x + 2 for x in range(5)] == [2, 2, 8, 26, 62]
    a = part(t, 2, 'a')
    J, S = jacobi(SYS_A, SYS_B, 2), gauss_seidel(SYS_A, SYS_B, 2)
    nums(a, J[0][1:] + J[1] + S[0][1:] + S[1], 6)
    worst = [[max(abs(v - 1) for v in row) for row in M] for M in (J, S)]
    num(a, worst[0][1], 3)
    num(a, worst[1][1], 3)
    num(a, worst[0][0], 2)
    num(a, worst[1][0], 2)
    b = part(t, 2, 'b')
    h = heun(lambda t, y: y - t * t, 0, 1, 0.2, 2)
    ex = 0.16 + 0.8 + 2 - math.exp(0.4)
    num(b, h[1][1], 3)
    num(b, h[2][2], 4)
    num(b, h[2][1], 5)
    num(b, ex, 6)
    num(b, ex - h[2][1], 4)
    w = lagrange_weights([1, 2, 4], 3)
    assert all(abs(p - q) < 1e-12 for p, q in zip(w, (-1 / 3, 1, 1 / 3)))
    assert abs(lagrange([1, 2, 4], [12, 20, 30], 3) - 26) < 1e-12
    a = part(t, 3, 'a')
    for name, dx, dt in (('A', 0.2, 0.2), ('B', 0.05, 0.1), ('C', 0.1, 0.2)):
        C, r, Pe = 0.4 * dt / dx, 0.02 * dt / dx ** 2, 0.4 * dx / 0.02
        assert f'| {name} | {C:.1f} | {r:.1f} | {Pe:.0f} |' in a, name
        assert (C <= 1 and r <= 0.5 and Pe <= 2 + 1e-9) == (name == 'C')
    b = part(t, 3, 'b')
    num(b, CN4[1][1], 2)
    num(b, CN4[1][2], 2)
    num(b, CN4[1][1], 6)
    for j, row in enumerate(EX4):
        assert f'| {j} | ' + ' | '.join(f'{v:.0f}'.replace('-', '−') for v in row[1:4]) + ' |' in b
    num(b, CN4[2][2], 1)
    num(b, CN4[3][2], 1)


def check_topics():
    both = (paper(3) + paper(4)).lower()
    for topic, words in TOPICS.items():
        assert re.search(words, both), topic
    with open(f'{FOLDER}/geg-412-numerical-methods-in-engineering.md') as f:
        assert len(re.findall(r'^\d+\. \*\*', f.read(), re.M)) == len(TOPICS)


# ================================================================ pictures

def pic_m1_root():
    s = Svg(640, 330, 'sin x − e^(−x) crosses zero at 0.5885, inside 0.5 to 0.7; over 1.2 to 1.4 it stays above zero')
    p = Plot(s, 80, 30, 520, 240, 0.2, 1.6, -0.8, 1.0)
    for a, b, col, lab in ((0.5, 0.7, GREEN, 'a root here'), (1.2, 1.4, RED, 'printed: no root')):
        x1, y1 = p.P(a, 1.0)
        x2, y2 = p.P(b, -0.8)
        s.rect(x1, y1, x2 - x1, y2 - y1, col, opacity=0.13)
        s.text((x1 + x2) / 2, y2 - 10, lab, 12, col, weight='bold')
    p.axes([0.2, 0.4, 0.6, 0.8, 1.0, 1.2, 1.4, 1.6], [-0.5, 0, 0.5, 1.0], 'x', 'f(x) = sin x − e^(−x)')
    s.line(*p.P(0.2, 0), *p.P(1.6, 0), color=INK, width=1.5)
    p.curve(fn_pts(F1, 0.2, 1.6), BLUE)
    p.dot(0.588533, 0, RED, 6)
    x, y = p.P(0.588533, 0)
    s.text(x - 10, y - 12, '0.5885', 13, INK, 'end', 'bold')
    s.save('geg412-m1-root.svg', OUT)


def pic_m1_skydiver():
    s = Svg(640, 330, 'The skydiver’s speed: Runge–Kutta gives 8.89, 16.17, 22.13, 27.01 and 31.01 m/s at 1 to 5 s, on the exact curve')
    p = Plot(s, 80, 30, 520, 240, 0, 6, 0, 52)
    p.axes(range(7), [0, 10, 20, 30, 40, 50], 'time (s)', 'speed (m/s)')
    s.line(*p.P(0, 49.05), *p.P(6, 49.05), color=GREY, dash='6 4')
    s.text(p.P(0.1, 49.05)[0], p.P(0, 49.05)[1] + 16, 'top speed 49.05', 12, GREY, 'start')
    p.curve(fn_pts(lambda t: 49.05 * (1 - math.exp(-0.2 * t)), 0, 6), BLUE)
    for t, v, _ in SKY:
        p.dot(t, v, ORANGE, 5.5)
        if t:
            x, y = p.P(t, v)
            s.text(x + 8, y + 18, f'{v:.2f}', 12, INK, 'start')
    legend(s, 330, 254, [('exact', BLUE, None)], 90)
    s.circle(440, 254, 5, ORANGE)
    s.text(452, 258, 'Runge–Kutta', 12, INK, 'start')
    s.save('geg412-m1-skydiver.svg', OUT)


def profile(name, title, xs, rows, labels, ylim, yticks, fmt, up=(), xlabel='x (m)'):
    """Temperature along a rod, one line per time level, with the values written at the nodes."""
    s = Svg(640, 350, title)
    p = Plot(s, 80, 30, 520, 235, xs[0], xs[-1], 0, ylim)
    p.axes([round(x, 3) for x in xs], yticks, xlabel, 'temperature')
    cols = [GREY, BLUE, ORANGE]
    for k, (row, col) in enumerate(zip(rows, cols)):
        pts = list(zip(xs, row))
        p.curve(pts, col)
        for i, (x, y) in enumerate(pts):
            p.dot(x, y, col, 4.5)
            same = any(abs(row[i] - rows[m][i]) < 1e-9 for m in range(k))
            if 0 < i < len(xs) - 1 and not same:
                px, py = p.P(x, y)
                s.text(px - (14 if up and (k, i) == (1, 4) else 0), py + (-10 if k == 0 or (k, i) in up else 19), f'{y:{fmt}}', 12, col, weight='bold')
    legend(s, 120, 332, [(lab, col, None) for lab, col in zip(labels, cols)], 160)
    s.save(name, OUT)


def pic_relay(name, xs, root, lo, labels):
    """Distance from the root after each runner, on a log scale."""
    err = [abs(x - root) for x in xs]
    s = Svg(640, 330, 'Distance from the root after each method: ' + ', '.join(f'{m} {v}' for m, v in zip(('bisection', 'regula falsi', 'secant', 'Newton'), labels)))
    p = Plot(s, 120, 30, 440, 235, 0.5, 4.5, lo, 0)
    p.axes([1, 2, 3, 4], range(lo, 1), '', '',
           xfmt=lambda i: ('', 'bisection', 'regula falsi', 'secant', 'Newton')[i],
           yfmt=lambda e: '1' if e == 0 else f'{10.0 ** e:.{-e}f}')
    pts = [(i + 1, math.log10(e)) for i, e in enumerate(err)]
    p.curve(pts, BLUE)
    for (i, y), lab in zip(pts, labels):
        p.dot(i, y, [BLUE, GREEN, ORANGE, RED][i - 1], 6)
        px, py = p.P(i, y)
        s.text(px + 8, py - 9, lab, 12, INK, 'start', 'bold')
    s.text(120, 18, 'distance from the root', 12, INK)
    s.text(340, 312, 'each line down is ten times closer', 12, GREY)
    s.save(name, OUT)


def pic_m2_weights():
    s = Svg(700, 330, 'New species 1 takes 0.8, 0.2 of species 1 and 0.1, −0.1 of species 2 from the old level; new species 2 takes 0.8, 0.2 of itself from the old level and 0.3, −0.3 of species 1 from the new level')
    for left, head in ((20, 'species 1'), (365, 'species 2')):
        s.text(left + 155, 26, f'the new value of {head}', 14, INK, weight='bold')
    def node(cx, cy, lab, col):
        box(s, cx - 34, cy - 18, 68, 36, lab, col, 12)
    def feed(x1, y1, x2, y2, lab, lx, ly, col):
        arrow(s, x1, y1, x2, y2, col, 2)
        s.text(lx, ly, lab, 13, col, weight='bold')
    # left: u1 new from the old level only
    node(175, 80, 'u¹ at i', PURPLE)
    for cx, lab, w, col, lx in ((55, 'u¹ at i', '0.8', BLUE, 64), (135, 'u¹ at i+1', '0.2', BLUE, 162), (215, 'u² at i', '0.1', ORANGE, 222), (295, 'u² at i+1', '−0.1', ORANGE, 290)):
        node(cx, 250, lab, col)
        feed(cx, 230, 175 + (cx - 175) * 0.2, 101, w, lx, 186 if abs(cx - 175) > 100 else 200, col)
    # right: u2 new from the old level and the new level of species 1
    node(420, 80, 'u² at i', PURPLE)
    for cx, lab, w, lx in ((400, 'u² at i', '0.8', 386), (480, 'u² at i+1', '0.2', 484)):
        node(cx, 250, lab, ORANGE)
        feed(cx, 230, 420 + (cx - 420) * 0.2, 101, w, lx, 190, ORANGE)
    node(545, 80, 'u¹ at i', BLUE)
    node(640, 80, 'u¹ at i+1', BLUE)
    feed(509, 80, 457, 80, '0.3', 483, 70, BLUE)
    s.path('M 640 61 C 610 30, 480 30, 440 57', BLUE, 2)
    s.line(440, 57, 451, 54, color=BLUE, width=2)
    s.line(440, 57, 447, 47, color=BLUE, width=2)
    s.text(625, 40, '−0.3', 13, BLUE, 'start', 'bold')
    s.text(350, 292, 'top row: new level, j + 1        bottom row: old level, j', 12, GREY)
    s.text(350, 314, 'each species’ own weights add to 1; the other species’ weights cancel', 12, GREY)
    s.save('geg412-m2-weights.svg', OUT)


def pic_m3_coldroom():
    s = Svg(640, 330, 'The cold room: readings 30, 22, 13 and 11.4 °C at 0, 2, 5 and 6 hours, and 18.45 °C read from the curve at 3 hours')
    p = Plot(s, 80, 30, 520, 240, 0, 6.5, 0, 35)
    p.axes(range(7), [0, 10, 20, 30], 'hours after switching on', 'temperature (°C)')
    d = divided(COLD_T, COLD_Y)
    p.curve(fn_pts(lambda t: newton_poly(COLD_T, d, t), 0, 6), BLUE)
    for t, y in zip(COLD_T, COLD_Y):
        p.dot(t, y, BLUE, 5.5)
        x, yy = p.P(t, y)
        s.text(x + 10, yy - 8, f'{y}', 12, INK, 'start')
    x, y = p.P(3, 18.45)
    s.line(x, p.P(3, 0)[1], x, y, color=RED, dash='5 4')
    p.dot(3, 18.45, RED, 6.5)
    s.text(x + 10, y - 8, '18.45 at 3 hours', 13, RED, 'start', 'bold')
    s.save('geg412-m3-coldroom.svg', OUT)


def pic_m3_power():
    s = Svg(560, 330, 'The power method on (5 2; 2 2): the vector turns from 0° to 21.8° to 25.8°, towards the eigenvector at 26.6°')
    ox, oy, L = 70, 270, 400
    e = math.atan2(1, 2)
    s.line(ox, oy, ox + 440 * math.cos(e), oy - 440 * math.sin(e), color=GREEN, width=2, dash='7 5')
    s.text(ox + 440 * math.cos(e) - 6, oy - 440 * math.sin(e) - 12, 'eigenvector (2, 1), 26.6°', 13, GREEN, 'end', 'bold')
    for v, lab, col, r, dy in (((1, 0), 'start (1, 0), 0°', GREY, L, 20), ((5, 2), 'step 1: (5, 2), 21.8°', BLUE, 330, 22), ((29, 14), 'step 2: (29, 14), 25.8°', ORANGE, 230, 0)):
        a = math.atan2(v[1], v[0])
        x, y = ox + r * math.cos(a), oy - r * math.sin(a)
        arrow(s, ox, oy, x, y, col, 3)
        if v[0] == 29:
            s.text(x - 40, y - 26, lab, 13, col, 'end', 'bold')
        else:
            s.text(x + (30 if dy == 22 else 0), y + (46 if dy == 22 else dy), lab, 13, col, 'middle', 'bold')
    for v, deg in (((5, 2), 21.8), ((29, 14), 25.8), ((2, 1), 26.6)):
        assert abs(math.degrees(math.atan2(v[1], v[0])) - deg) < 0.05
    s.save('geg412-m3-power.svg', OUT)


def pic_m3_elements():
    s = Svg(640, 330, 'Three straight elements through 0, 0.667, 0.667, 0 under the exact curve 3x(1 − x), which reaches 0.75 in the middle')
    p = Plot(s, 80, 30, 520, 235, 0, 1, 0, 0.9)
    p.axes([0, 0.333, 0.5, 0.667, 1], [0, 0.25, 0.5, 0.75], 'x', 'u(x)')
    p.curve(fn_pts(lambda x: 3 * x * (1 - x), 0, 1), BLUE)
    pts = [(0, 0), (1 / 3, 2 / 3), (2 / 3, 2 / 3), (1, 0)]
    p.curve(pts, ORANGE)
    for q in pts:
        p.dot(*q, ORANGE, 5.5)
    x, y = p.P(0.5, 0.75)
    s.text(x, y - 10, '0.75', 13, BLUE, weight='bold')
    s.text(x, p.P(0, 2 / 3)[1] + 20, '0.667', 13, ORANGE, weight='bold')
    legend(s, 200, 322, [('exact', BLUE, None), ('three elements', ORANGE, None)], 130)
    s.save('geg412-m3-elements.svg', OUT)


def pic_m4_stairs():
    s = Svg(640, 360, 'x = ln(x + 3) from 1: stairs between the curve and y = x through 1.386, 1.478 and 1.499, towards 1.505')
    p = Plot(s, 80, 30, 520, 270, 0.95, 1.6, 1.25, 1.6)
    p.axes([1.0, 1.1, 1.2, 1.3, 1.4, 1.5, 1.6], [1.3, 1.4, 1.5, 1.6], 'x', 'y')
    p.curve([(1.25, 1.25), (1.6, 1.6)], GREY)
    p.curve(fn_pts(G4, 0.95, 1.6), BLUE)
    pts = [(1.0, 1.25)]
    for a, b in zip(STAIRS, STAIRS[1:]):
        pts += [(a, b), (b, b)]
    p.curve(pts, ORANGE, 2)
    for i, (a, b) in enumerate(zip(STAIRS, STAIRS[1:]), 1):
        p.dot(a, b, ORANGE, 5)
    for a, b, lab, dx, dy in ((STAIRS[0], STAIRS[1], 'x₁ = 1.386', 6, -12), (STAIRS[1], STAIRS[2], 'x₂ = 1.478', -8, -12)):
        x, y = p.P(a, b)
        s.text(x + dx, y + dy, lab, 12, INK, 'start' if dx > 0 else 'end', 'bold')
    p.dot(1.505241, 1.505241, RED, 6)
    x, y = p.P(1.505241, 1.505241)
    s.text(x + 12, y + 18, 'root 1.505', 13, RED, 'start', 'bold')
    s.text(p.P(1.6, 1.6)[0] - 34, p.P(1.6, 1.6)[1] + 12, 'y = x', 12, GREY, 'end')
    s.text(p.P(1.18, 1.45)[0], p.P(1.18, 1.45)[1] - 4, 'y = ln(x + 3)', 12, BLUE, 'start')
    s.save('geg412-m4-stairs.svg', OUT)


def pic_m4_curves():
    s = Svg(460, 440, 'The circle of radius 2 and y = x² − 1 cross at (1.517, 1.303); Newton starts at (1.5, 1.3)')
    p = Plot(s, 60, 25, 350, 350, -2.5, 2.5, -2.5, 2.5)
    p.axes([-2, -1, 0, 1, 2], [-2, -1, 0, 1, 2], 'x', 'y')
    p.curve([(2 * math.cos(a / 60 * math.pi), 2 * math.sin(a / 60 * math.pi)) for a in range(121)], BLUE)
    p.curve(fn_pts(lambda x: x * x - 1, -1.85, 1.85), ORANGE)
    x, y = p.P(1.51749, 1.302776)
    s.circle(x, y, 6, RED)
    s.line(x - 8, y + 4, x - 70, y + 40, color=RED, width=1.2)
    s.text(x - 72, y + 54, '(1.517, 1.303)', 13, RED, 'middle', 'bold')
    s.text(*p.P(-1.0, -2.2), 'circle, radius 2', 12, BLUE)
    s.text(p.P(0, -1)[0], p.P(0, -1)[1] + 18, 'y = x² − 1', 12, ORANGE)
    s.save('geg412-m4-curves.svg', OUT)


def pic_m4_iterations():
    s = Svg(640, 320, 'Biggest error after 0, 1, 2 iterations: Jacobi 1, 0.43, 0.095; Gauss–Seidel 1, 0.29, 0.040')
    p = Plot(s, 80, 30, 380, 230, 0, 2, 0, 1.05)
    p.axes([0, 1, 2], [0, 0.25, 0.5, 0.75, 1.0], 'iteration', 'biggest error')
    for M, col, name, dy in ((jacobi, BLUE, 'Jacobi', -10), (gauss_seidel, ORANGE, 'Gauss–Seidel', 18)):
        e = [1.0] + [max(abs(v - 1) for v in row) for row in M(SYS_A, SYS_B, 2)]
        p.curve(list(enumerate(e)), col)
        for i, v in enumerate(e):
            p.dot(i, v, col, 5)
        x, y = p.P(1, e[1])
        s.text(x + (10 if dy < 0 else -10), y + dy, f'{e[1]:.2f}', 12, col, 'start' if dy < 0 else 'end', 'bold')
        x, y = p.P(2, e[2])
        s.text(x + 12, y + (-8 if dy < 0 else 6), f'{name}: {e[2]:.3f}', 12, col, 'start', 'bold')
    s.save('geg412-m4-iterations.svg', OUT)


def pic_m4_rod():
    s = Svg(640, 340, 'The middle of the rod over three 100 s steps: Crank–Nicolson 80, 45.7, 24.5, 13.5; explicit 80, 40, 0, 40')
    p = Plot(s, 80, 30, 520, 235, 0, 3, -10, 90)
    p.axes([0, 1, 2, 3], [0, 20, 40, 60, 80], 'steps of 100 s', 'middle temperature (°C)')
    for rows, col, fmt, up in ((CN4, BLUE, '.1f', -12), (EX4, RED, '.0f', 20)):
        y = [r[2] for r in rows]
        p.curve(list(enumerate(y)), col)
        for i, v in enumerate(y):
            p.dot(i, v, col, 5)
            if i:
                px, py = p.P(i, v)
                off = -12 if (col == RED and i == 3) else (20 if col == BLUE and i == 3 else up)
                s.text(px + (-6 if i == 3 else 0), py + off, f'{v:{fmt}}', 12, col, 'end' if i == 3 else 'middle', 'bold')
    legend(s, 180, 326, [('Crank–Nicolson', BLUE, None), ('explicit, r = 1', RED, None)], 170)
    s.save('geg412-m4-rod.svg', OUT)


def main():
    checks_mock1()
    checks_mock2()
    checks_mock3()
    checks_mock4()
    check_topics()
    print(f'all four papers check out ({COUNT} printed figures found)')
    pic_m1_root()
    pic_m1_skydiver()
    profile('geg412-m1-rod.svg', 'Crank–Nicolson on the rod: 50, 100, 50 becomes 35.7, 42.9, 35.7, then 17.3, 26.5, 17.3',
            [0, 0.5, 1, 1.5, 2], ROD1, ['start', 'after 1 step', 'after 2 steps'], 115, [0, 25, 50, 75, 100], '.1f', xlabel='x')
    xs, root = relay(F2, DF2, 0, 1.5)
    pic_relay('geg412-m2-relay.svg', xs, root, -6, ['0.10', '0.042', '0.0035', '0.0000095'])
    pic_m2_weights()
    xs, root = relay(F3, DF3, 0.5, 1.5)
    pic_relay('geg412-m3-relay.svg', xs, root, -8, ['0.074', '0.011', '0.00032', '0.00000004'])
    pic_m3_coldroom()
    pic_m3_power()
    profile('geg412-m3-rod.svg', 'The rod by the explicit method: 30, 60, 90, 60, then 30, 60, 66, 48, then 30, 50.4, 56.4, 36',
            [0, 0.1, 0.2, 0.3, 0.4, 0.5], ROD3, ['start', 'after 40 s', 'after 80 s'], 105, [0, 25, 50, 75, 100], 'g', up={(1, 3)})
    pic_m3_elements()
    pic_m4_stairs()
    pic_m4_curves()
    pic_m4_iterations()
    pic_m4_rod()


if __name__ == '__main__':
    main()
