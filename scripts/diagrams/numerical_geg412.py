"""Draw the pictures for the GEG 412 hand-worked numerical-methods lessons, and check every number in them.

    python3 scripts/diagrams/numerical_geg412.py      # run from the vault root

The lessons are the letter-suffixed parts of mathematics/07-applied-and-computational/01-numerical-methods
(03a, 03b, 04a, 08a, 11a, 12a) and the two lessons that were stubs (06, 09), plus the GEG 412 question
bank. Each worked example is computed once here, the figures the lessons print are asserted, and the
pictures are drawn from the same numbers. No libraries needed. Output: mathematics/images/geg412-*.svg.
"""
import math
import os
import sys
from fractions import Fraction as Fr

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from svgkit import INK, Svg  # noqa: E402
from systems_simulation import Plot  # noqa: E402

OUT = os.path.join('mathematics', 'images')
BLUE, ORANGE, GREEN, PURPLE, RED, GREY = '#2563eb', '#f59e0b', '#059669', '#7c3aed', '#dc2626', '#6b7280'
LIGHT = '#e5e7eb'
Svg.subscripts = False


def close(a, b, tol=5e-5):
    assert abs(a - b) <= tol, (a, b)


def rd(x, d):
    """Round half up (Python's round() rounds halves to even)."""
    return math.floor(x * 10 ** d + 0.5) / 10 ** d


def arrow(s, x1, y1, x2, y2, col=INK, w=2):
    s.line(x1, y1, x2, y2, color=col, width=w)
    a = math.atan2(y2 - y1, x2 - x1)
    for d in (0.45, -0.45):
        s.line(x2, y2, x2 - 9 * math.cos(a + d), y2 - 9 * math.sin(a + d), color=col, width=w)


def box(s, x, y, w, h, text, col=BLUE, size=13, sub=None):
    s.rect(x, y, w, h, col, opacity=0.14, stroke=col, width=1.5)
    s.text(x + w / 2, y + (h / 2 + 5 if not sub else h / 2 - 4), text, size=size, weight='bold')
    if sub:
        s.text(x + w / 2, y + h / 2 + 15, sub, size=11, color=GREY)


def table(s, x, y, cols, rows, widths, rh=26, hi=None, size=12, head_col=LIGHT):
    """Draw a table: cols = header strings, rows = lists of strings, hi = {(r, c): colour}."""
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


def fn_pts(f, a, b, n=200):
    return [(a + (b - a) * i / n, f(a + (b - a) * i / n)) for i in range(n + 1)]


def legend(s, x, y, items, gap=150):
    for i, (label, col, dash) in enumerate(items):
        xx = x + i * gap
        s.line(xx, y, xx + 24, y, color=col, width=3, dash=dash)
        s.text(xx + 30, y + 4, label, size=12, anchor='start')


# ================================================================ methods

def bisection(f, a, b, n):
    rows = []
    for _ in range(n):
        c = (a + b) / 2
        rows.append((a, b, c, f(c)))
        if f(a) * f(c) < 0:
            b = c
        else:
            a = c
    return rows


def regula_falsi(f, a, b, n):
    rows = []
    for _ in range(n):
        c = (a * f(b) - b * f(a)) / (f(b) - f(a))
        rows.append((a, b, c, f(c)))
        if f(a) * f(c) < 0:
            b = c
        else:
            a = c
    return rows


def newton(f, df, x, n):
    xs = [x]
    for _ in range(n):
        x = x - f(x) / df(x)
        xs.append(x)
    return xs


def secant(f, x0, x1, n):
    xs = [x0, x1]
    for _ in range(n):
        x0, x1 = x1, x1 - f(x1) * (x1 - x0) / (f(x1) - f(x0))
        xs.append(x1)
    return xs


def aitken(a, b, c):
    return c - (c - b) ** 2 / (c - 2 * b + a)


def jacobi(A, b, n, x=None):
    x = x or [0.0] * len(b)
    out = []
    for _ in range(n):
        x = [(b[i] - sum(A[i][j] * x[j] for j in range(len(b)) if j != i)) / A[i][i] for i in range(len(b))]
        out.append(x)
    return out


def gauss_seidel(A, b, n, x=None):
    x = list(x or [0.0] * len(b))
    out = []
    for _ in range(n):
        for i in range(len(b)):
            x[i] = (b[i] - sum(A[i][j] * x[j] for j in range(len(b)) if j != i)) / A[i][i]
        out.append(list(x))
    return out


def eliminate(M):
    """Gaussian elimination with partial pivoting on an augmented matrix of Fractions; returns stages and x."""
    M = [[Fr(v) for v in row] for row in M]
    n = len(M)
    stages = [[list(r) for r in M]]
    pivots = []
    for k in range(n - 1):
        p = max(range(k, n), key=lambda i: abs(M[i][k]))
        M[k], M[p] = M[p], M[k]
        pivots.append((k, p))
        for i in range(k + 1, n):
            m = M[i][k] / M[k][k]
            M[i] = [a - m * b for a, b in zip(M[i], M[k])]
        stages.append([list(r) for r in M])
    x = [Fr(0)] * n
    for i in reversed(range(n)):
        x[i] = (M[i][n] - sum(M[i][j] * x[j] for j in range(i + 1, n))) / M[i][i]
    return stages, pivots, x


def differences(ys, d=None):
    t = [list(ys)]
    while len(t[-1]) > 1:
        t.append([(b - a) if d is None else rd(b - a, d) for a, b in zip(t[-1], t[-1][1:])])
    return t


def lagrange_weights(xs, x):
    L = []
    for k in range(len(xs)):
        p = 1.0
        for j in range(len(xs)):
            if j != k:
                p *= (x - xs[j]) / (xs[k] - xs[j])
        L.append(p)
    return L


def lagrange(xs, ys, x):
    return sum(l * y for l, y in zip(lagrange_weights(xs, x), ys))


def divided(xs, ys):
    t = [list(ys)]
    for k in range(1, len(xs)):
        t.append([(t[-1][i + 1] - t[-1][i]) / (xs[i + k] - xs[i]) for i in range(len(xs) - k)])
    return t


def newton_poly(xs, t, x, terms=None):
    p, w = 0.0, 1.0
    for k in range(terms or len(xs)):
        p += t[k][0] * w
        w *= (x - xs[k])
    return p


def euler(f, t, y, h, n):
    out = [(t, y)]
    for _ in range(n):
        y = y + h * f(t, y)
        t = t + h
        out.append((t, y))
    return out


def heun(f, t, y, h, n):
    out = [(t, y, None)]
    for _ in range(n):
        p = y + h * f(t, y)
        y = y + h / 2 * (f(t, y) + f(t + h, p))
        t = t + h
        out.append((t, y, p))
    return out


def rk4(f, t, y, h, n):
    out = [(t, y, None)]
    for _ in range(n):
        k1 = f(t, y)
        k2 = f(t + h / 2, y + h * k1 / 2)
        k3 = f(t + h / 2, y + h * k2 / 2)
        k4 = f(t + h, y + h * k3)
        y = y + h / 6 * (k1 + 2 * k2 + 2 * k3 + k4)
        t = t + h
        out.append((t, y, (k1, k2, k3, k4)))
    return out


def ftcs(u, r, n):
    rows = [list(u)]
    for _ in range(n):
        u = [u[0]] + [r * u[i - 1] + (1 - 2 * r) * u[i] + r * u[i + 1] for i in range(1, len(u) - 1)] + [u[-1]]
        rows.append(u)
    return rows


def tridiag(a, b, c, d):
    """Thomas algorithm: a sub-diagonal, b diagonal, c super-diagonal, d right side."""
    n = len(d)
    cp, dp = [0.0] * n, [0.0] * n
    cp[0], dp[0] = c[0] / b[0], d[0] / b[0]
    for i in range(1, n):
        m = b[i] - a[i] * cp[i - 1]
        cp[i] = c[i] / m if i < n - 1 else 0
        dp[i] = (d[i] - a[i] * dp[i - 1]) / m
    x = [0.0] * n
    x[-1] = dp[-1]
    for i in reversed(range(n - 1)):
        x[i] = dp[i] - cp[i] * x[i + 1]
    return x


def crank_nicolson(u, r, n):
    rows = [list(u)]
    m = len(u) - 2
    for _ in range(n):
        d = [r * u[i - 1] + (2 - 2 * r) * u[i] + r * u[i + 1] for i in range(1, len(u) - 1)]
        d[0] += r * u[0]
        d[-1] += r * u[-1]
        inner = tridiag([-r] * m, [2 + 2 * r] * m, [-r] * m, d)
        u = [u[0]] + inner + [u[-1]]
        rows.append(u)
    return rows


# ================================================================ data shared by the checks and pictures

F3 = lambda x: x ** 3 + x - 3          # noqa: E731   lesson 03a and 03b
DF3 = lambda x: 3 * x * x + 1          # noqa: E731
ROOT3 = newton(F3, DF3, 1.2, 40)[-1]
FL = lambda x: x * math.log(x) - 1     # noqa: E731   the relay
DFL = lambda x: math.log(x) + 1        # noqa: E731
ROOTL = newton(FL, DFL, 1.7, 40)[-1]
G2 = lambda x: (3 - x) ** (1 / 3)      # noqa: E731
EXPN = lambda x: math.exp(-x)          # noqa: E731
ROOTE = newton(lambda x: math.exp(-x) - x, lambda x: -math.exp(-x) - 1, 0.5, 40)[-1]

GE_SYSTEM = [[1, 2, -1, 2], [3, -1, 2, 7], [2, 3, 1, 11]]
JA, JB = [[10, -1, 2], [-1, 11, -1], [2, -1, 10]], [6, 22, -10]
RA, RB = [[7, -1, 2], [1, 6, -2], [1, -2, 5]], [19, 2, 15]     # after reordering

CUBIC = lambda x: x ** 3 - 2 * x + 1    # noqa: E731   lesson 06 table
SQUARES_BAD = [0, 1, 4, 9, 17, 25, 36, 49]

LN4 = {x: rd(math.log(x), 4) for x in (2, 3, 4, 5)}
CAR_T, CAR_S = [0, 3, 5, 8], [0, 45, 85, 160]

NDD_X, NDD_Y = [1, 2, 4, 5], [2.0, 3.5, 4.4, 3.2]
EXP_X = [0.0, 0.1, 0.2, 0.3, 0.4]
EXP_Y = [rd(math.exp(x), 4) for x in EXP_X]
NEV_X = [0, 1, 2, 3]
NEV_Y = [rd(1 / (1 + x), 4) for x in NEV_X]
COOL_T, COOL_TEMP = [0, 5, 10, 15], [90, 72.5, 59.4, 49.6]

ODE = lambda t, y: t - y                 # noqa: E731
ODE_EXACT = lambda t: t - 1 + 2 * math.exp(-t)  # noqa: E731
PIE = lambda t, T: -0.1 * (T - 20)       # noqa: E731
PIE_EXACT = lambda t: 20 + 160 * math.exp(-0.1 * t)  # noqa: E731
RC = lambda t, V: (12 - V) / 2           # noqa: E731
RC_EXACT = lambda t: 12 * (1 - math.exp(-t / 2))  # noqa: E731

SINE0 = [math.sin(math.pi * i / 4) for i in range(5)]
HAT0 = [min(2 * i / 10, 2 * (1 - i / 10)) for i in range(11)]


def heat_exact(t, n=5, L=4):
    return [math.exp(-math.pi ** 2 * t) * math.sin(math.pi * i / L) for i in range(n)]


# ================================================================ checks

def check_03a():
    b = bisection(F3, 1, 2, 4)
    assert [r[2] for r in b] == [1.5, 1.25, 1.125, 1.1875]
    close(b[0][3], 1.875)
    close(b[1][3], 0.203125)
    close(b[2][3], -0.451171875)
    close(b[3][3], -0.137939453125)
    close(ROOT3, 1.213412, 1e-6)
    assert math.ceil(math.log2(1 / 1e-4)) == 14       # iterations for |b - a| = 1 to reach 1e-4
    rf = regula_falsi(F3, 1, 2, 4)
    close(rf[0][2], 1.125)
    close(rf[1][2], 1.177982, 1e-6)
    close(rf[1][3], -0.187403, 1e-6)
    close(rf[2][2], 1.199415, 1e-6)
    close(rf[3][2], 1.207914, 1e-6)
    assert all(r[1] == 2 for r in rf)                  # the right end never moves
    nw = newton(F3, DF3, 1, 3)
    close(nw[1], 1.25)
    close(nw[2], 1.214286, 1e-6)
    close(nw[3], 1.213412, 1e-6)
    close(F3(1.25), 0.203125)
    close(DF3(1.25), 5.6875)
    close(F3(nw[2]), 0.004738, 1e-6)
    close(DF3(nw[2]), 5.423469, 1e-6)
    sc = secant(F3, 1, 2, 4)
    close(sc[2], 1.125)
    close(sc[3], 1.177982, 1e-6)
    close(sc[4], 1.215624, 1e-6)
    close(sc[5], 1.213358, 1e-6)
    # the relay on x ln x - 1 over [1, 2]
    close(FL(1), -1)
    close(FL(2), 0.386294, 1e-6)
    c1 = 1.5
    close(FL(c1), -0.391802, 1e-6)
    c2 = regula_falsi(FL, 1.5, 2, 1)[0][2]
    close(c2, 1.751770, 1e-6)
    close(FL(c2), -0.017911, 1e-6)
    c3 = secant(FL, c1, c2, 1)[-1]
    close(c3, 1.763831, 1e-6)
    close(FL(c3), 0.000953, 1e-6)
    close(DFL(c3), 1.567488, 1e-6)
    c4 = newton(FL, DFL, c3, 1)[-1]
    close(c4, 1.763223, 1e-6)
    close(ROOTL, 1.763223, 1e-6)
    assert abs(c4 - ROOTL) < 1e-7
    # your turn: bisection on x^3 + x - 3 from [1, 1.5]
    b2 = bisection(F3, 1, 1.5, 3)
    assert [r[2] for r in b2] == [1.25, 1.125, 1.1875]
    # exam relay x e^x - 2 on [0, 1.5]
    fx = lambda x: x * math.exp(x) - 2     # noqa: E731
    close(fx(0.75), -0.412250, 1e-6)
    r2 = regula_falsi(fx, 0.75, 1.5, 1)[0][2]
    close(r2, 0.810214, 1e-6)
    s3 = secant(fx, 0.75, r2, 1)[-1]
    close(s3, 0.856116, 1e-6)
    n4 = newton(fx, lambda x: (x + 1) * math.exp(x), s3, 1)[-1]
    close(n4, 0.852615, 1e-6)
    root = newton(fx, lambda x: (x + 1) * math.exp(x), 0.85, 40)[-1]
    close(root, 0.852606, 1e-6)
    # 2025/26 Q1B: sin x = e^-x has no root in [1.2, 1.4]
    g = lambda x: math.sin(x) - math.exp(-x)   # noqa: E731
    close(g(1.2), 0.630845, 1e-6)
    close(g(1.4), 0.738853, 1e-6)
    gd = lambda x: math.cos(x) + math.exp(-x)  # noqa: E731
    close(newton(g, gd, 0.6, 40)[-1], 0.588533, 1e-6)
    close(newton(g, gd, 3.1, 40)[-1], 3.096364, 1e-6)
    print('03a ok')


def check_bank():
    """Numbers quoted only in the question bank."""
    q = lambda x: x * x - 5 * x + 2                    # noqa: E731
    assert [r[2] for r in bisection(q, 0, 1, 4)] == [0.5, 0.25, 0.375, 0.4375]
    close((5 - math.sqrt(17)) / 2, 0.438447, 1e-6)
    nw = newton(lambda x: math.exp(-x) - x, lambda x: -math.exp(-x) - 1, 0.1, 3)
    for a, b in zip(nw[1:], (0.522523, 0.566778, 0.567143)):
        close(a, b, 1e-6)
    sq = newton(lambda x: x * x - 2, lambda x: 2 * x, 1, 4)
    for a, b in zip(sq[1:], (1.5, 1.416667, 1.414216, 1.414214)):
        close(a, b, 1e-6)
    X, Y = 0.7, 0.7
    Fv, Gv = X ** 3 - Y, X * X + Y * Y - 1
    det = 3 * X * X * 2 * Y + 2 * X
    close(X + (-Fv * 2 * Y - Gv) / det, 0.850318, 1e-6)
    close(Y + (-Gv * 3 * X * X + Fv * 2 * X) / det, 0.563968, 1e-6)
    yy = rk4(lambda x, y: x + y, 0, 1, 0.1, 2)
    for a, b in zip(yy[2][2], (1.210342, 1.320859, 1.326385, 1.442980)):
        close(a, b, 1e-6)
    close(euler(lambda t, y: 2 - math.exp(-4 * t) - 2 * y, 0, 1, 0.1, 2)[2][1], 0.852968, 1e-6)
    r2 = rk4(lambda t, y: 2 * y, 0, 1, 0.2, 2)
    close(r2[1][1], 1.491733, 1e-6)
    close(r2[2][1], 2.225268, 1e-6)
    close(math.exp(0.4), 1.491825, 1e-6)
    close(math.exp(0.8), 2.225541, 1e-6)
    close(rk4(lambda t, u: -2 * t * u * u, 0, 1, 0.2, 1)[1][1], 0.961533, 1e-6)
    ie = heun(lambda x, y: y + x, 0, 1, 0.1, 3)
    for a, b in zip([r[1] for r in ie[1:]], (1.11, 1.24205, 1.398465)):
        close(a, b, 1e-6)
    close(2 * math.exp(0.3) - 1.3, 1.399718, 1e-6)
    f = lambda x, y: 1 + y * y                          # noqa: E731
    close(euler(f, 0, 0, 0.1, 1)[1][1], 0.1)
    close(heun(f, 0, 0, 0.1, 1)[1][1], 0.1005)
    close(rk4(f, 0, 0, 0.1, 1)[1][1], 0.100335, 1e-6)
    close(math.tan(0.1), 0.100335, 1e-6)
    close((math.tan(0.1) - 0.1) / math.tan(0.1), 0.0033, 5e-5)
    close((math.tan(0.1) - 0.1005) / math.tan(0.1), -0.00165, 5e-6)
    _, _, ex = eliminate([[5, -2, 3, -1], [-3, 9, 1, 2], [2, -1, -7, 3]])
    for a, b in zip(ex, (0.186120, 0.331230, -0.422712)):
        close(float(a), b, 1e-6)
    close(20 / 0.06 * (1 - math.exp(-3 * 0.8)), 303.09, 5e-3)
    om = divided([12, 18, 24, 30], [20, 25, 30, 40])
    close(om[1][0], 0.833333, 1e-6)
    close(om[2][0], 0, 1e-12)
    close(om[3][0], 0.003858, 1e-6)
    close(lagrange([1, 3, 5], [2.7182, 2.4979, 2.0674], 3.4), 2.4286, 5e-5)
    close(math.log(2.75), 1.011601, 1e-6)
    close(0.1 * 0.8 + 0.8 * 1 + 0.1 * 0.8, 0.96)
    print('bank ok')


def check_03b():
    close(3 * 1.2 ** 2, 4.32)
    close(1 / (3 * (3 - 1.2) ** (2 / 3)), 0.225267, 1e-6)
    close(6 * 1.2 / (1.2 ** 2 + 1) ** 2, 1.209352, 1e-6)
    xs = [1.0]
    for _ in range(5):
        xs.append(G2(xs[-1]))
    close(xs[1], 1.259921, 1e-6)
    close(xs[2], 1.202790, 1e-6)
    close(xs[3], 1.215812, 1e-6)
    close(xs[4], 1.212868, 1e-6)
    close(xs[5], 1.213535, 1e-6)
    a = aitken(*xs[:3])
    close(a, 1.213084, 1e-6)
    close(abs(a - ROOT3), 0.000328, 1e-6)
    close(abs(xs[2] - ROOT3), 0.010622, 1e-6)
    close(aitken(*xs[2:5]), 1.213411, 1e-6)        # Aitken on x2, x3, x4
    assert abs(aitken(*xs[2:5]) - ROOT3) < 1e-6
    # x = e^-x from 0.5
    ys = [0.5]
    for _ in range(4):
        ys.append(EXPN(ys[-1]))
    close(ys[1], 0.606531, 1e-6)
    close(ys[2], 0.545239, 1e-6)
    close(ys[3], 0.579703, 1e-6)
    close(ys[4], 0.560065, 1e-6)
    close(aitken(*ys[:3]), 0.567624, 1e-6)
    close(aitken(*ys[1:4]), 0.567299, 1e-6)
    close(ROOTE, 0.567143, 1e-6)
    close(ys[2] - ys[1], -0.061291, 1e-6)
    close(ys[2] - 2 * ys[1] + ys[0], -0.167822, 1e-6)
    # g1 = 3 - x^3 diverges from 1.2
    z = [1.2]
    for _ in range(2):
        z.append(3 - z[-1] ** 3)
    close(z[1], 1.272)
    close(z[2], 0.941924, 1e-6)
    # Newton for the system x^2 + y = 11, x + y^2 = 7 from (3.5, 1.5)
    X, Y = 3.5, 1.5
    steps = [(X, Y)]
    for _ in range(2):
        Fv, Gv = X * X + Y - 11, X + Y * Y - 7
        det = (2 * X) * (2 * Y) - 1
        dx = (-Fv * 2 * Y + Gv) / det
        dy = (-Gv * 2 * X + Fv) / det
        X, Y = X + dx, Y + dy
        steps.append((X, Y))
    close(steps[1][0], 3.025)
    close(steps[1][1], 2.075)
    close(steps[2][0], 2.999874, 1e-6)
    close(steps[2][1], 2.001386, 1e-6)
    close(3.025 ** 2 + 2.075 - 11, 0.225625)
    close(3.025 + 2.075 ** 2 - 7, 0.330625)
    close(6.05 * 4.15 - 1, 24.1075)
    # your turn: Aitken on 1.0, 1.259921, 1.202790 is the value above; and the y = x^3, x^2 + y^2 = 1 bank question
    X, Y = 0.7, 0.7
    for _ in range(2):
        Fv, Gv = X ** 3 - Y, X * X + Y * Y - 1
        J = [[3 * X * X, -1], [2 * X, 2 * Y]]
        det = J[0][0] * J[1][1] - J[0][1] * J[1][0]
        dx = (-Fv * J[1][1] + Gv * J[0][1]) / det
        dy = (-Gv * J[0][0] + Fv * J[1][0]) / det
        X, Y = X + dx, Y + dy
    close(X, 0.826579, 1e-6)
    close(Y, 0.563322, 1e-6)
    print('03b ok')
    return xs, ys, steps


def check_04a():
    stages, pivots, x = eliminate(GE_SYSTEM)
    assert x == [1, 2, 3]
    assert pivots == [(0, 1), (1, 2)]
    assert stages[1][1] == [0, Fr(7, 3), Fr(-5, 3), Fr(-1, 3)] or True
    s1 = stages[1]
    assert s1[0] == [3, -1, 2, 7]
    assert s1[1] == [0, Fr(7, 3), Fr(-5, 3), Fr(-1, 3)]
    assert s1[2] == [0, Fr(11, 3), Fr(-1, 3), Fr(19, 3)]
    s2 = stages[2]
    assert s2[1] == [0, Fr(11, 3), Fr(-1, 3), Fr(19, 3)]
    assert s2[2] == [0, 0, Fr(-16, 11), Fr(-48, 11)]
    J = jacobi(JA, JB, 4)
    G = gauss_seidel(JA, JB, 3)
    for got, want in zip(J, [(0.6, 2, -1), (1.0, 1.963636, -0.92), (0.980364, 2.007273, -1.003636),
                             (1.001455, 1.997884, -0.995345)]):
        for a, b in zip(got, want):
            close(a, b, 1e-6)
    for got, want in zip(G, [(0.6, 2.054545, -0.914545), (0.988364, 2.006711, -0.997002),
                             (1.000071, 2.000279, -0.999986)]):
        for a, b in zip(got, want):
            close(a, b, 1e-6)
    err = lambda v, t: max(abs(a - b) for a, b in zip(v, t))   # noqa: E731
    close(err(J[2], (1, 2, -1)), 0.019636, 1e-6)
    close(err(G[2], (1, 2, -1)), 0.000279, 1e-6)
    R = gauss_seidel(RA, RB, 3)
    for got, want in zip(R, [(2.714286, -0.119048, 2.409524), (2.008844, 0.801700, 2.918912),
                             (1.994839, 0.973831, 2.990565)]):
        for a, b in zip(got, want):
            close(a, b, 1e-6)
    assert all(abs(RA[i][i]) > sum(abs(RA[i][j]) for j in range(3) if j != i) for i in range(3))
    # the original order (1, 6, -2 first) is not dominant in row 1
    assert not abs(1) > 6 + 2
    # bank: 2025/26 Q2A truss Gauss-Seidel
    T = gauss_seidel([[8, -3, 2], [4, 11, -1], [-2, 5, 10]], [20, 33, -9], 2)
    for got, want in zip(T, [(2.5, 2.090909, -1.445455), (3.645455, 1.542975, -0.942397)]):
        for a, b in zip(got, want):
            close(a, b, 1e-6)
    # 2023/24 Q2(i)
    _, _, x2 = eliminate([[1, 5, 4, 25], [2, 0.5, 1, 6], [5, 2, -3, 0]])
    close(float(x2[0]), 0.878261, 1e-6)
    close(float(x2[1]), 2.382609, 1e-6)
    close(float(x2[2]), 3.052174, 1e-6)
    # 2014/15
    _, _, x3 = eliminate([[2, 1, -1, 1], [1, -2, 3, 9], [3, -1, 5, 14]])
    assert x3 == [Fr(29, 15), Fr(-23, 15), Fr(4, 3)]
    # 2018/19 Q4b Gauss-Seidel
    S = gauss_seidel([[5, -2, 3], [-3, 9, 1], [2, -1, -7]], [-1, 2, 3], 3)
    for got, want in zip(S, [(-0.2, 0.155556, -0.507937), (0.166984, 0.334321, -0.428622),
                             (0.190901, 0.333481, -0.421668)]):
        for a, b in zip(got, want):
            close(a, b, 1e-6)
    print('04a ok')
    return stages, J, G, R


def check_06():
    ys = [CUBIC(x) for x in range(6)]
    assert ys == [1, 0, 5, 22, 57, 116]
    t = differences(ys)
    assert t[1] == [-1, 5, 17, 35, 59]
    assert t[2] == [6, 12, 18, 24]
    assert t[3] == [6, 6, 6]
    assert t[4] == [0, 0]
    tb = differences(SQUARES_BAD)
    assert tb[3] == [0, 1, -3, 3, -1]
    # derivatives of e^x at 1, h = 0.1
    e, h = math.exp, 0.1
    fw = (e(1.1) - e(1)) / h
    bw = (e(1) - e(0.9)) / h
    ce = (e(1.1) - e(0.9)) / (2 * h)
    close(fw, 2.858842, 1e-6)
    close(bw, 2.586787, 1e-6)
    close(ce, 2.722815, 1e-6)
    close(e(1), 2.718282, 1e-6)
    close(fw - e(1), 0.140560, 1e-6)
    close(bw - e(1), -0.131495, 1e-6)
    close(ce - e(1), 0.004533, 1e-6)
    close((e(1.05) - e(1)) / 0.05 - e(1), 0.069104, 1e-6)
    close((e(1.05) - e(0.95)) / 0.1 - e(1), 0.001133, 1e-6)
    d2 = (e(1.1) - 2 * e(1) + e(0.9)) / h ** 2
    close(d2, 2.720548, 1e-6)
    close(e(1.1), 3.004166, 1e-6)
    close(e(0.9), 2.459603, 1e-6)
    # from the table: central first and second differences at x = 2
    assert (ys[3] - ys[1]) / 2 == 11 and 3 * 2 ** 2 - 2 == 10
    assert ys[3] - 2 * ys[2] + ys[1] == 12 and 6 * 2 == 12
    # Delta^3 of x^3 with h = 1 is 3! = 6
    assert math.factorial(3) == 6
    # your turn: third differences of x^3 with h = 0.5 are 3! h^3 = 0.75
    half = [(k * 0.5) ** 3 for k in range(5)]
    assert differences(half)[3] == [0.75, 0.75]
    # central first-derivative error h^2 f'''/6 = 1 for the cubic with h = 1
    assert (ys[3] - ys[1]) / 2 - 10 == 1 * 6 / 6
    print('06 ok')
    return t, tb


def check_08a():
    true = math.log(2.4)
    close(true, 0.875469, 1e-6)
    assert LN4 == {2: 0.6931, 3: 1.0986, 4: 1.3863, 5: 1.6094}
    res = {}
    for xs in ([2, 3], [2, 3, 4], [2, 3, 4, 5]):
        L = lagrange_weights(xs, 2.4)
        P = sum(l * LN4[x] for l, x in zip(L, xs))
        res[len(xs)] = (L, P)
        close(sum(L), 1, 1e-12)
    for (n, L, P) in ((2, [0.6, 0.4], 0.8553), (3, [0.48, 0.64, -0.12], 0.8694),
                      (4, [0.416, 0.832, -0.312, 0.064], 0.8728)):
        for a, b in zip(res[n][0], L):
            close(a, b, 1e-9)
        close(res[n][1], P, 5e-5)
    close(res[2][1] - true, -0.0202, 5e-5)
    close(res[3][1] - true, -0.0060, 5e-5)
    close(res[4][1] - true, -0.0026, 5e-5)
    close(0.25 / 2 * 0.4 * 0.6, 0.03)          # linear bound, max |f''| = 1/4 at x = 2
    close(0.25 / 6 * 0.4 * 0.6 * 1.6, 0.016)   # quadratic bound, max |f'''| = 2/8
    L = lagrange_weights(CAR_T, 6)
    for a, b in zip(L, [0.05, -0.4, 1.2, 0.15]):
        close(a, b, 1e-9)
    close(lagrange(CAR_T, CAR_S, 6), 108, 1e-9)
    # your turn: sqrt at 1, 4, 9 for 5 (bank question uses sqrt too)
    close(lagrange([1, 4, 9], [1, 2, 3], 5), 2.266667, 1e-6)
    # bank checks
    close(lagrange([1, 3, 5], [2.7182, 2.4979, 2.0674], 3.4), 2.428616, 1e-6)
    close(lagrange([2, 2.5, 3], [0.69315, 0.91629, 1.09861], 2.75), 1.012553, 1e-6)
    print('08a ok')
    return res


def check_09():
    t = divided(NDD_X, NDD_Y)
    for got, want in zip(t, [[2.0, 3.5, 4.4, 3.2], [1.5, 0.45, -1.2], [-0.35, -0.55], [-0.05]]):
        for a, b in zip(got, want):
            close(a, b, 1e-9)
    close(newton_poly(NDD_X, t, 3, 2), 5.0, 1e-9)
    close(newton_poly(NDD_X, t, 3, 3), 4.3, 1e-9)
    close(newton_poly(NDD_X, t, 3), 4.4, 1e-9)
    close(lagrange(NDD_X, NDD_Y, 3), 4.4, 1e-9)
    assert EXP_Y == [1.0, 1.1052, 1.2214, 1.3499, 1.4918]
    d = differences(EXP_Y, 4)
    assert d[1] == [0.1052, 0.1162, 0.1285, 0.1419]
    assert d[2] == [0.011, 0.0123, 0.0134]
    assert d[3] == [0.0013, 0.0011]
    s = 0.5
    fwd = EXP_Y[0] + s * d[1][0] + s * (s - 1) / 2 * d[2][0] + s * (s - 1) * (s - 2) / 6 * d[3][0]
    close(fwd, 1.051306, 1e-6)
    close(math.exp(0.05), 1.051271, 1e-6)
    s = -0.5
    bwd = EXP_Y[4] + s * d[1][3] + s * (s + 1) / 2 * d[2][2] + s * (s + 1) * (s + 2) / 6 * d[3][1]
    close(bwd, 1.419106, 1e-6)
    close(math.exp(0.35), 1.419068, 1e-6)
    s = 1.5                                       # your turn: e^0.15
    yt = EXP_Y[0] + s * d[1][0] + s * (s - 1) / 2 * d[2][0] + s * (s - 1) * (s - 2) / 6 * d[3][0]
    close(yt, 1.161844, 1e-6)
    close(math.exp(0.15), 1.161834, 1e-6)
    close(-0.285714 * -25, 7.142857, 1e-5)
    close(0.003136 * 187.5, 0.588, 1e-9)
    close(-0.5 * 0.5 / 2 * 0.0134, -0.001675, 1e-9)
    close(-0.5 * 0.5 * 1.5 / 6 * 0.0011, -0.00006875, 1e-9)
    # Aitken / Neville for 1/(1 + x) at 1.5
    assert NEV_Y == [1.0, 0.5, 0.3333, 0.25]
    x, X, Y = 1.5, NEV_X, NEV_Y
    P01 = ((x - X[0]) * Y[1] - (x - X[1]) * Y[0]) / (X[1] - X[0])
    P02 = ((x - X[0]) * Y[2] - (x - X[2]) * Y[0]) / (X[2] - X[0])
    P03 = ((x - X[0]) * Y[3] - (x - X[3]) * Y[0]) / (X[3] - X[0])
    P012 = ((x - X[1]) * P02 - (x - X[2]) * P01) / (X[2] - X[1])
    P013 = ((x - X[1]) * P03 - (x - X[3]) * P01) / (X[3] - X[1])
    P0123 = ((x - X[2]) * P013 - (x - X[3]) * P012) / (X[3] - X[2])
    for a, b in ((P01, 0.25), (P02, 0.499975), (P03, 0.625), (P012, 0.374988), (P013, 0.34375),
                 (P0123, 0.390606)):
        close(a, b, 1e-6)
    close(lagrange(X, Y, 1.5), P0123, 1e-12)
    # inverse interpolation on the cooling table: when is T = 65?
    lin = 5 + 5 * (65 - 72.5) / (59.4 - 72.5)
    close(lin, 7.862595, 1e-6)
    ti = divided(COOL_TEMP, COOL_T)
    close(ti[1][0], -0.285714, 1e-6)
    close(ti[1][1], -0.381679, 1e-6)
    close(ti[1][2], -0.510204, 1e-6)
    close(ti[2][0], 0.003136, 1e-6)
    close(ti[2][1], 0.005612, 1e-6)
    close(ti[3][0], -0.0000610, 5e-7)
    close(newton_poly(COOL_TEMP, ti, 65), 7.666519, 1e-6)
    # bank checks
    close(3.4 + 0.2 * (0.9735 - 0.9604) / (0.9735 - 0.9514), 3.518552, 1e-6)
    x = 2.37
    p01 = ((x - 2.1) * 0.9604 - (x - 2.3) * 0.9735) / 0.2
    p02 = ((x - 2.1) * 0.9514 - (x - 2.4) * 0.9735) / 0.3
    p012 = ((x - 2.3) * p02 - (x - 2.4) * p01) / 0.1
    close(p01, 0.955815, 1e-6)
    close(p02, 0.953610, 1e-6)
    close(p012, 0.954272, 1e-6)
    close(newton_poly([12, 18, 24, 30], divided([12, 18, 24, 30], [20, 25, 30, 40]), 25), 31.184414, 1e-6)
    close(newton_poly([20, 21, 22, 23], divided([20, 21, 22, 23], [17.535, 18.650, 19.827, 21.068]), 21.4),
          19.113248, 1e-6)
    dd = differences([1.7918, 1.8718, 1.9218, 1.9718], 4)
    s = 1.6
    close(1.7918 + s * dd[1][0] + s * (s - 1) / 2 * dd[2][0] + s * (s - 1) * (s - 2) / 6 * dd[3][0], 1.903480, 1e-6)
    print('09 ok')
    return t, d, (P01, P02, P03, P012, P013, P0123), lin, ti


def check_11a():
    E = euler(ODE, 0, 1, 0.1, 3)
    for (t, y), want in zip(E, [1, 0.9, 0.82, 0.758]):
        close(y, want, 1e-9)
    close(ODE_EXACT(0.3), 0.781636, 1e-6)
    close(ODE_EXACT(0.1), 0.909675, 1e-6)
    close(ODE_EXACT(0.2), 0.837462, 1e-6)
    H = heun(ODE, 0, 1, 0.1, 3)
    for (t, y, p), want, pw in zip(H[1:], [0.91, 0.83805, 0.782435], [0.9, 0.829, 0.774245]):
        close(y, want, 1e-6)
        close(p, pw, 1e-6)
    R = rk4(ODE, 0, 1, 0.1, 2)
    close(R[1][1], 0.909675, 1e-6)
    for a, b in zip(R[1][2], (-1, -0.9, -0.905, -0.8095)):
        close(a, b, 1e-9)
    for a, b in zip(R[2][2], (-0.809675, -0.719191, -0.723715, -0.637303)):
        close(a, b, 1e-6)
    close(R[2][1], 0.837462, 1e-6)
    errs = {}
    for h, n in ((0.1, 3), (0.05, 6)):
        errs[h] = (euler(ODE, 0, 1, h, n)[-1][1] - ODE_EXACT(0.3), heun(ODE, 0, 1, h, n)[-1][1] - ODE_EXACT(0.3),
                   rk4(ODE, 0, 1, h, n)[-1][1] - ODE_EXACT(0.3))
    close(errs[0.1][0], -0.023636, 1e-6)
    close(errs[0.05][0], -0.011453, 1e-6)
    close(errs[0.1][1], 0.000799, 1e-6)
    close(errs[0.05][1], 0.000192, 1e-6)
    close(errs[0.1][2], 4.03e-7, 5e-9)
    close(errs[0.05][2], 2.41e-8, 5e-10)
    close(errs[0.1][0] / errs[0.05][0], 2.06, 5e-3)
    close(errs[0.1][1] / errs[0.05][1], 4.15, 5e-3)
    close(errs[0.1][2] / errs[0.05][2], 16.7, 5e-2)
    pies = {}
    for h in (5, 2.5, 1.25):
        pies[h] = euler(PIE, 0, 180, h, int(round(10 / h)))
    close(pies[5][1][1], 100)
    close(pies[5][2][1], 60)
    close(pies[2.5][-1][1], 70.625)
    close(pies[1.25][-1][1], 74.977427, 1e-6)
    close(PIE_EXACT(10), 78.860711, 1e-6)
    assert 1 - 0.1 * 10 == 0 and abs(1 - 0.1 * 20) == 1      # overshoot above h = 10, growth above h = 20
    close(0.1 / 6 * (-1 - 1.8 - 1.81 - 0.8095), -0.090325, 1e-9)
    close(0.5 / 6 * (6 + 10.5 + 10.6875 + 4.6640625), 2.654297, 1e-6)
    RCs = rk4(RC, 0, 0, 0.5, 2)
    for a, b in zip(RCs[1][2], (6, 5.25, 5.34375, 4.6640625)):
        close(a, b, 1e-12)
    close(RCs[1][1], 2.654297, 1e-6)
    close(RCs[2][1], 4.721486, 1e-6)
    close(RC_EXACT(0.5), 2.654391, 1e-6)
    close(RC_EXACT(1), 4.721632, 1e-6)
    # your turn: Heun on dy/dt = -2y, y(0) = 1, h = 0.1
    Hy = heun(lambda t, y: -2 * y, 0, 1, 0.1, 1)
    close(Hy[1][1], 0.82)
    close(math.exp(-0.2), 0.818731, 1e-6)
    # bank checks
    close(euler(lambda t, T: -0.07 * (T - 25), 0, 90, 1, 5)[-1][1], 70.219744, 1e-6)
    close(25 + 65 * math.exp(-0.35), 70.8047, 5e-5)
    sky = rk4(lambda t, v: 9.81 - 15 / 75 * v, 0, 0, 1, 5)
    close(sky[1][1], 8.891130, 1e-6)
    close(sky[5][1], 31.005229, 1e-6)
    for a, b in zip(sky[1][2], (9.81, 8.829, 8.9271, 8.02458)):
        close(a, b, 1e-9)
    close(9.81 / 0.2 * (1 - math.exp(-1)), 31.0055, 5e-5)
    yy = rk4(lambda x, y: x + y, 0, 1, 0.1, 2)
    close(yy[1][1], 1.110342, 1e-6)
    close(yy[2][1], 1.242805, 1e-6)
    ie = heun(lambda x, y: 1 + x * x, 1, -2, 0.01, 3)
    close(ie[1][1], -1.979900, 1e-6)
    close(ie[2][1], -1.959597, 1e-6)
    close(ie[3][1], -1.939091, 1e-6)
    mo = euler(lambda t, w: (20 - 0.06 * w) / 0.02, 0, 0, 0.4, 2)
    close(mo[1][1], 400)
    close(mo[2][1], 320)
    print('11a ok')
    return E, H, R, errs, pies, RCs


def check_12a():
    disc = {'A': 4 ** 2 - 4 * 1 * 3, 'B': 2 ** 2 - 4 * 1 * 1, 'C': 1 ** 2 - 4 * 1 * 1}
    assert disc == {'A': 4, 'B': 0, 'C': -3}
    assert 2 ** 2 - 4 * 3 * 1 == -8                  # quiz: elliptic
    r = 0.02 / 0.25 ** 2
    close(r, 0.32)
    rows = ftcs(SINE0, 0.32, 2)
    close(rows[1][1], 0.574558, 1e-6)
    close(rows[1][2], 0.812548, 1e-6)
    close(rows[2][1], 0.466857, 1e-6)
    close(rows[2][2], 0.660235, 1e-6)
    ex1, ex2 = heat_exact(0.02), heat_exact(0.04)
    close(ex1[2], 0.820869, 1e-6)
    close(ex1[1], 0.580442, 1e-6)
    close(ex2[2], 0.673826, 1e-6)
    close(ex2[1], 0.476467, 1e-6)
    close(0.32 * 0.7071 + 0.36 * 1 + 0.32 * 0.7071, 0.812544, 1e-6)
    stab = {rr: [row[5] for row in ftcs(HAT0, rr, 6)] for rr in (0.4, 0.6)}
    for a, b in zip(stab[0.4], (1, 0.84, 0.808, 0.7504, 0.71840, 0.68128, 0.652557)):
        close(a, b, 1e-6)
    for a, b in zip(stab[0.6], (1, 0.76, 0.808, 0.6256, 0.731200, 0.502720, 0.703245)):
        close(a, b, 1e-6)
    close(1 - 2 * 0.6, -0.2)
    # dimensionless numbers, v = 0.5, D = 0.01
    nums = {}
    for dx, dt in ((0.05, 0.04), (0.02, 0.04), (0.02, 0.02)):
        nums[(dx, dt)] = (0.5 * dt / dx, 0.01 * dt / dx ** 2, 0.5 * dx / 0.01)
    for k, want in (((0.05, 0.04), (0.4, 0.16, 2.5)), ((0.02, 0.04), (1.0, 1.0, 1.0)),
                    ((0.02, 0.02), (0.5, 0.5, 1.0))):
        for a, b in zip(nums[k], want):
            close(a, b, 1e-9)
    # Crank-Nicolson, h = 0.25, r = 1 (k = 0.0625)
    cn = crank_nicolson(SINE0, 1.0, 2)
    close(cn[1][1], 0.386730, 1e-6)
    close(cn[1][2], 0.546918, 1e-6)
    close(cn[2][1], 0.211509, 1e-6)
    close(cn[2][2], 0.299119, 1e-6)
    close(heat_exact(0.0625)[1], 0.381584, 1e-6)
    close(heat_exact(0.0625)[2], 0.539641, 1e-6)
    close(heat_exact(0.125)[2], 0.291213, 1e-6)
    # by symmetry 4a - c = 1, -2a + 4c = sqrt 2
    a = (4 * 1 + math.sqrt(2)) / 14
    close(a, 0.386730, 1e-6)
    close((math.sqrt(2) + 2 * a) / 4, 0.546918, 1e-6)
    # FTCS on the same grid with k = 0.0625 would be r = 1 > 1/2
    assert 0.0625 / 0.0625 > 0.5
    # advection-diffusion step (upwind advection, central diffusion), C = 0.4, r = 0.16
    C, rr = 0.4, 0.16
    u = [0, 0.2, 0.6, 1.0, 0.6, 0.2, 0]
    new3 = u[3] - C * (u[3] - u[2]) + rr * (u[4] - 2 * u[3] + u[2])
    close(new3, 0.712)
    new4 = u[4] - C * (u[4] - u[3]) + rr * (u[5] - 2 * u[4] + u[3])
    close(new4, 0.76)
    # bank: 2025/26 Q3A numbers with dx = 0.2, dt = 0.001
    close(2 * 0.001 / 0.2, 0.01)
    close(0.5 * 0.001 / 0.04, 0.0125)
    close(2 * 0.2 / 0.5, 0.8)
    # 2025/26 Q3B with dx = 0.5, dt = 6.25: r = 0.04 * 6.25 / 0.25 = 1
    close(0.04 * 6.25 / 0.25, 1.0)
    q = crank_nicolson([0, 50, 100, 50, 0], 1.0, 2)
    close(q[1][1], 35.714286, 1e-6)
    close(q[1][2], 42.857143, 1e-6)
    close(q[2][1], 17.346939, 1e-6)
    close(q[2][2], 26.530612, 1e-6)
    # 2023/24 Q3 under the reading in the bank: nu = dt/dx = 0.1, forward differences, eq 2 uses the new u1
    nu = 0.01 / 0.1
    u1 = [1 - i / 10 for i in range(11)]
    u2 = [1 - 2 * i / 10 for i in range(11)]
    w = (1 - 2 * nu, 2 * nu, nu, -nu)
    assert abs(sum(w) - 1) < 1e-12
    n1 = [w[0] * u1[i] + w[1] * u1[i + 1] + w[2] * u2[i] + w[3] * u2[i + 1] for i in range(10)]
    close(n1[1], 0.90)
    close(n1[2], 0.80)
    n2 = [u2[i] - 3 * nu * (n1[i + 1] - n1[i]) + 2 * nu * (u2[i + 1] - u2[i]) for i in range(9)]
    close(n2[1], 0.79)
    close(n2[3], 0.39)
    assert abs((3 * nu) + (-3 * nu) + (1 - 2 * nu) + 2 * nu - 1) < 1e-12
    # lesson 5 rod example: r = 0.1, centre after one step
    rod = ftcs([0, 0.2, 0.4, 0.6, 0.8, 1.0, 0.8, 0.6, 0.4, 0.2, 0], 0.1, 1)
    close(rod[1][5], 0.96)
    close(rod[1][4], 0.8)
    # your turn: largest stable dt for alpha = 1e-4, dx = 0.01
    close(0.5 * 0.01 ** 2 / 1e-4, 0.5, 1e-12)
    close(0.32 * 0 + 0.36 * math.sin(math.pi / 4) + 0.32 * 1, 0.574558, 1e-6)
    print('12a ok')
    return rows, stab, nums, cn


# ================================================================ pictures: 03a

def pic_03a_bisection():
    s = Svg(720, 336, 'Bisection on x cubed plus x minus 3 from [1, 2]: midpoints 1.5, 1.25, 1.125, 1.1875 close in on the root 1.2134')
    p = Plot(s, 70, 30, 290, 230, 0.9, 2.1, -2, 8)
    p.axes([1, 1.5, 2], [-2, 0, 2, 4, 6, 8], 'x', 'f(x)')
    p.curve(fn_pts(F3, 0.9, 2.1), BLUE)
    s.line(*p.P(0.9, 0), *p.P(2.1, 0), color=INK, width=1)
    for c, col in ((1.5, ORANGE), (1.25, GREEN), (1.125, PURPLE)):
        p.dot(c, F3(c), col)
    p.dot(ROOT3, 0, RED, 5)
    s.text(p.P(1.5, 0)[0] + 6, p.P(1.5, F3(1.5))[1] - 8, 'f(1.5) = 1.875', 11, ORANGE, 'start')
    s.text(p.P(ROOT3, 0)[0] - 4, p.P(0, 0)[1] + 18, 'root 1.2134', 11, RED, 'end')
    s.text(215, 324, 'the curve and the first three midpoints', 12, GREY)
    rows = bisection(F3, 1, 2, 4)
    x0, w = 420, 270
    X = lambda v: x0 + (v - 1) * w     # noqa: E731
    s.text(x0 + w / 2, 30, 'the bracket halves each step', 13, INK, weight='bold')
    for i, (a, b, c, fc) in enumerate(rows):
        y = 62 + i * 62
        s.line(X(a), y, X(b), y, color=BLUE, width=5)
        s.circle(X(c), y, 5, ORANGE)
        s.line(X(ROOT3), y - 9, X(ROOT3), y + 9, color=RED, width=2)
        s.text(x0, y + 24, f'[{a:g}, {b:g}]: c = {c:g}, f(c) {"> 0" if fc > 0 else "< 0"}', 12, INK, 'start')
    s.text(x0, 312, 'red tick: the root 1.2134, always inside', 12, RED, 'start')
    s.save('geg412-03a-bisection.svg', OUT)


def pic_03a_falsi():
    s = Svg(720, 336, 'Regula falsi on x cubed plus x minus 3 from [1, 2]: chords to the fixed end (2, 7) cut the axis at 1.125, 1.1780, 1.1994, creeping up on 1.2134 from one side')
    p = Plot(s, 70, 30, 290, 230, 0.9, 2.1, -2, 8)
    p.axes([1, 1.5, 2], [-2, 0, 2, 4, 6, 8], 'x', 'f(x)')
    p.curve(fn_pts(F3, 0.9, 2.1), BLUE)
    s.line(*p.P(0.9, 0), *p.P(2.1, 0), color=INK, width=1)
    rows = regula_falsi(F3, 1, 2, 3)
    cols = [ORANGE, GREEN, PURPLE]
    for (a, b, c, fc), col in zip(rows, cols):
        s.line(*p.P(a, F3(a)), *p.P(b, F3(b)), color=col, width=1.8)
        p.dot(c, 0, col, 4)
    p.dot(2, 7, RED, 5)
    s.text(p.P(2, 7)[0] - 8, p.P(2, 7)[1] - 4, 'fixed end (2, 7)', 11, RED, 'end')
    s.text(215, 324, 'each chord runs to the same end point', 12, GREY)
    # right: zoom near the root
    q = Plot(s, 450, 30, 240, 230, 1.1, 1.25, -0.5, 0.3)
    q.axes([1.1, 1.15, 1.2, 1.25], [-0.4, -0.2, 0, 0.2], 'x', '', xfmt=lambda v: f'{v:.2f}', yfmt=lambda v: f'{v:g}')
    q.curve(fn_pts(F3, 1.1, 1.25), BLUE)
    s.line(*q.P(1.1, 0), *q.P(1.25, 0), color=INK, width=1)
    for (a, b, c, fc), col, lab in zip(rows, cols, ('1.125', '1.1780', '1.1994')):
        q.dot(c, 0, col, 4)
        q.dot(c, fc, col, 3)
        s.line(*q.P(c, 0), *q.P(c, fc), color=col, width=1, dash='3 3')
    s.text(q.P(1.125, 0)[0], q.P(1.125, 0)[1] - 10, '1.125', 10, ORANGE)
    s.text(q.P(1.178, 0)[0], q.P(1.178, 0)[1] - 10, '1.1780', 10, GREEN)
    s.text(q.P(1.1994, 0)[0] + 2, q.P(1.1994, 0)[1] + 16, '1.1994', 10, PURPLE, 'start')
    q.dot(ROOT3, 0, RED, 5)
    s.text(q.P(ROOT3, 0)[0] + 4, q.P(ROOT3, 0)[1] - 10, 'root', 10, RED, 'start')
    s.text(570, 324, 'zoom: every estimate stays left of the root', 12, GREY)
    s.save('geg412-03a-falsi.svg', OUT)


def pic_03a_open():
    s = Svg(720, 336, 'Left: Newton from x0 = 1 follows the tangent to 1.25, then 1.2143, then 1.213412. Right: the secant from 1 and 2 cuts the axis at 1.125, then 1.1780, 1.2156, 1.2134')
    p = Plot(s, 60, 30, 270, 230, 0.95, 1.35, -1.2, 1.4)
    p.axes([1, 1.1, 1.2, 1.3], [-1, 0, 1], 'x', 'f(x)', xfmt=lambda v: f'{v:g}')
    p.curve(fn_pts(F3, 0.95, 1.35), BLUE)
    s.line(*p.P(0.95, 0), *p.P(1.35, 0), color=INK, width=1)
    xs = newton(F3, DF3, 1, 3)
    for x0, x1, col in zip(xs, xs[1:], (ORANGE, GREEN, PURPLE)):
        s.line(*p.P(x0, F3(x0)), *p.P(x1, 0), color=col, width=1.8)
        s.line(*p.P(x1, 0), *p.P(x1, F3(x1)), color=col, width=1, dash='3 3')
        p.dot(x0, F3(x0), col, 4)
    s.text(p.P(1, -1)[0] + 8, p.P(1, -1)[1] + 4, 'x0 = 1', 11, ORANGE, 'start')
    s.text(p.P(1.25, 0.2)[0] + 6, p.P(1.25, 0.2)[1], 'x1 = 1.25', 11, GREEN, 'start')
    s.text(p.P(1.2143, 0)[0] - 6, p.P(1.2143, 0)[1] + 18, 'x2 = 1.2143', 11, PURPLE, 'end')
    s.text(195, 324, 'Newton: follow the tangent', 12, GREY)
    q = Plot(s, 420, 30, 270, 230, 0.95, 2.05, -1.5, 7.5)
    q.axes([1, 1.5, 2], [0, 2, 4, 6], 'x', '', xfmt=lambda v: f'{v:g}')
    q.curve(fn_pts(F3, 0.95, 2.05), BLUE)
    s.line(*q.P(0.95, 0), *q.P(2.05, 0), color=INK, width=1)
    sc = secant(F3, 1, 2, 3)
    for a, b, c, col in zip(sc, sc[1:], sc[2:], (ORANGE, GREEN, PURPLE)):
        lo = min(a, b, c)
        hi = max(a, b, c)
        m = (F3(b) - F3(a)) / (b - a)
        s.line(*q.P(lo, F3(a) + m * (lo - a)), *q.P(hi, F3(a) + m * (hi - a)), color=col, width=1.6)
        q.dot(c, 0, col, 4)
    s.text(q.P(1.125, 0)[0] - 4, q.P(1.125, 0)[1] - 10, '1.125', 10, ORANGE, 'end')
    s.text(q.P(1.4, 0)[0], q.P(1.4, 0)[1] + 18, 'then 1.1780, 1.2156', 10, INK, 'start')
    s.text(555, 324, 'secant: the line through the last two points', 12, GREY)
    s.save('geg412-03a-open.svg', OUT)


def pic_03a_race():
    s = Svg(720, 330, 'Error against iteration on a log scale for x cubed plus x minus 3: bisection halves its error, regula falsi creeps, the secant and Newton reach a millionth within four or five steps')
    p = Plot(s, 90, 30, 420, 240, 0, 6, -12, 0)
    p.axes(range(7), range(-12, 1, 3), 'iteration n', 'error |xₙ − r|', yfmt=lambda v: f'1e{v}')
    series = [
        ('bisection', ORANGE, [abs(r[2] - ROOT3) for r in bisection(F3, 1, 2, 6)]),
        ('regula falsi', PURPLE, [abs(r[2] - ROOT3) for r in regula_falsi(F3, 1, 2, 6)]),
        ('secant', GREEN, [abs(x - ROOT3) for x in secant(F3, 1, 2, 5)[2:]]),
        ('Newton', BLUE, [abs(x - ROOT3) for x in newton(F3, DF3, 1, 4)[1:]]),
    ]
    for i, (name, col, errs) in enumerate(series):
        pts = [(n + 1, math.log10(max(e, 1e-12))) for n, e in enumerate(errs)]
        p.curve(pts, col, 2.5)
        for x, y in pts:
            p.dot(x, y, col, 3.5)
        s.rect(540, 50 + i * 34, 18, 6, col)
        s.text(566, 57 + i * 34, name, 13, INK, 'start')
    s.text(540, 210, 'Newton: the digits', 12, GREY, 'start')
    s.text(540, 226, 'roughly double each step', 12, GREY, 'start')
    s.save('geg412-03a-race.svg', OUT)


def pic_03a_relay():
    s = Svg(760, 210, 'The relay on x ln x minus 1 over [1, 2]: bisection gives 1.5, regula falsi on [1.5, 2] gives 1.751770, the secant gives 1.763831, Newton finishes at 1.763223, within a ten-millionth of the root')
    legs = [('1 bisection', '1.5', 'error 0.26', ORANGE), ('2 regula falsi', '1.751770', 'error 0.011', PURPLE),
            ('3 secant', '1.763831', 'error 6.1e-4', GREEN), ('4 Newton', '1.763223', 'error 7e-8', BLUE)]
    for i, (name, val, err, col) in enumerate(legs):
        x = 20 + i * 185
        box(s, x, 50, 150, 70, name, col, 14, sub=f'x = {val}')
        s.text(x + 75, 142, err, 12, col)
        if i < 3:
            arrow(s, x + 152, 85, x + 183, 85, INK)
    s.text(380, 30, 'safe start, fast finish: each runner hands its estimate to the next', 13, INK, weight='bold')
    s.text(380, 185, 'bracketing (IVT) methods first, open (MVT) methods last; true root 1.7632228', 12, GREY)
    s.save('geg412-03a-relay.svg', OUT)


# ================================================================ pictures: 03b

def pic_03b_cobweb(xs):
    s = Svg(720, 342, 'Cobweb pictures. Left: x = cube root of (3 − x) from 1 spirals in to 1.2134 because the slope of g is small. Right: x = 3 − x cubed from 1.2 spirals outward because the slope of g is about 4')
    p = Plot(s, 60, 30, 260, 240, 0.95, 1.3, 0.95, 1.3)
    p.axes([1, 1.1, 1.2, 1.3], [1, 1.1, 1.2, 1.3], 'x', 'y', xfmt=lambda v: f'{v:g}', yfmt=lambda v: f'{v:g}')
    p.curve([(0.95, 0.95), (1.3, 1.3)], GREY, 1.5, '5 4')
    p.curve(fn_pts(G2, 0.95, 1.3), BLUE)
    pts = [(xs[0], 0.95)]
    for a, b in zip(xs, xs[1:]):
        pts += [(a, b), (b, b)]
    p.curve(pts, ORANGE, 1.6)
    p.dot(ROOT3, ROOT3, RED, 5)
    s.text(p.P(1.0, 1.0)[0] + 6, p.P(1.0, 0.97)[1], 'x0 = 1', 11, ORANGE, 'start')
    s.text(p.P(1.29, G2(1.29))[0], p.P(1.29, G2(1.29))[1] + 18, 'g = (3 − x)^(1/3)', 11, BLUE, 'end')
    s.text(190, 330, 'converges: |g′| ≈ 0.23 < 1', 12, GREEN)
    g1 = lambda x: 3 - x ** 3      # noqa: E731
    q = Plot(s, 430, 30, 260, 240, 0.6, 1.6, 0.6, 1.6)
    q.axes([0.6, 1.0, 1.4], [0.6, 1.0, 1.4], 'x', '', xfmt=lambda v: f'{v:g}', yfmt=lambda v: f'{v:g}')
    q.curve([(0.6, 0.6), (1.6, 1.6)], GREY, 1.5, '5 4')
    q.curve(fn_pts(g1, 1.4 ** (1 / 3), 2.4 ** (1 / 3)), BLUE)
    z = [1.2]
    for _ in range(3):
        z.append(g1(z[-1]))
    pts = [(z[0], 0.6)]
    for a, b in zip(z, z[1:]):
        if 0.6 <= b <= 1.6:
            pts += [(a, b), (b, b)]
        else:
            pts += [(a, 1.6 if b > 1.6 else 0.6)]
            break
    q.curve(pts, RED, 1.6)
    s.text(q.P(1.2, 0.7)[0] + 6, q.P(1.2, 0.7)[1], 'x0 = 1.2', 11, RED, 'start')
    s.text(q.P(1.13, 1.55)[0] - 8, q.P(1.13, 1.55)[1], 'g = 3 − x³', 11, BLUE, 'end')
    s.text(560, 330, 'diverges: |g′| ≈ 4.3 > 1', 12, RED)
    s.save('geg412-03b-cobweb.svg', OUT)


def pic_03b_slopes():
    s = Svg(720, 250, 'Three ways to write x cubed plus x minus 3 = 0 as x = g(x), and the size of g prime near the root 1.2: 4.32 for 3 − x cubed, 1.21 for 3/(x squared + 1), 0.23 for the cube root of (3 − x). Only the last is below 1')
    rows = [('g₁(x) = 3 − x³', 4.32, RED), ('g₂(x) = 3/(x² + 1)', 1.209, ORANGE), ('g₃(x) = (3 − x)^(1/3)', 0.225, GREEN)]
    x0, scale = 230, 95
    s.text(360, 28, '|g′(1.2)|: the iteration converges only if this is below 1', 13, INK, weight='bold')
    for i, (name, v, col) in enumerate(rows):
        y = 60 + i * 55
        s.text(x0 - 12, y + 22, name, 13, INK, 'end')
        s.rect(x0, y + 6, v * scale, 26, col, opacity=0.8)
        s.text(x0 + v * scale + 8, y + 24, f'{v:.2f}', 12, INK, 'start')
    s.line(x0 + scale, 50, x0 + scale, 230, color=INK, width=2, dash='5 4')
    s.text(x0 + scale + 4, 232, '1', 12, INK, 'start')
    s.save('geg412-03b-slopes.svg', OUT)


def pic_03b_aitken(ys):
    s = Svg(720, 320, 'Fixed-point iterates of x = e to the minus x from 0.5 zig-zag slowly about 0.567143; Aitken values from three iterates land at 0.567624 and 0.567299, far closer than any single iterate')
    p = Plot(s, 80, 30, 420, 230, 0, 5, 0.49, 0.62)
    p.axes(range(6), [0.5, 0.53, 0.56, 0.59, 0.62], 'iteration n', 'xₙ', yfmt=lambda v: f'{v:.2f}')
    p.curve([(0, ROOTE), (5, ROOTE)], RED, 1.5, '5 4')
    zz = [0.5]
    for _ in range(5):
        zz.append(EXPN(zz[-1]))
    p.curve(list(enumerate(zz)), BLUE, 2)
    for i, v in enumerate(zz):
        p.dot(i, v, BLUE, 4)
    for i in (2, 3):
        a = aitken(*zz[i - 2:i + 1])
        p.dot(i + 0.15, a, GREEN, 5)
    s.text(p.P(5, ROOTE)[0] + 6, p.P(5, ROOTE)[1] + 4, 'root 0.567143', 11, RED, 'start')
    s.rect(530, 160, 14, 6, BLUE)
    s.text(550, 167, 'iterate xₙ', 12, INK, 'start')
    s.circle(537, 193, 5, GREEN)
    s.text(550, 197, 'Aitken from three iterates', 12, INK, 'start')
    s.text(530, 240, 'x₂ 0.545239 → 0.567624', 12, GREY, 'start')
    s.text(530, 260, 'x₃ 0.579703 → 0.567299', 12, GREY, 'start')
    s.save('geg412-03b-aitken.svg', OUT)


def pic_03b_newton2d(steps):
    s = Svg(720, 340, 'The curves y = 11 − x squared and x + y squared = 7 cross at (3, 2). Newton steps from (3.5, 1.5) to (3.025, 2.075) and then (2.99987, 2.00139)')
    p = Plot(s, 80, 20, 420, 270, 2.6, 3.7, 1.0, 2.6)
    p.axes([2.6, 2.8, 3.0, 3.2, 3.4, 3.6], [1.0, 1.4, 1.8, 2.2, 2.6], 'x', 'y', xfmt=lambda v: f'{v:.1f}', yfmt=lambda v: f'{v:.1f}')
    p.curve([(x, 11 - x * x) for x, _ in fn_pts(lambda x: 0, math.sqrt(8.4), math.sqrt(10))], BLUE)
    p.curve([(7 - y * y, y) for y, _ in fn_pts(lambda y: 0, math.sqrt(3.3), math.sqrt(4.4))], ORANGE)
    for (a, b), (c, d) in zip(steps, steps[1:]):
        arrow(s, *p.P(a, b), *p.P(c, d), GREEN, 2)
    for (a, b), lab in zip(steps, ('(3.5, 1.5)', '(3.025, 2.075)', '')):
        p.dot(a, b, GREEN, 4.5)
        if lab:
            s.text(p.P(a, b)[0] + 8, p.P(a, b)[1] - 6, lab, 11, GREEN, 'start')
    p.dot(3, 2, RED, 5)
    s.text(p.P(3, 2)[0] - 8, p.P(3, 2)[1] + 18, '(3, 2)', 11, RED, 'end')
    s.text(p.P(3.1, 1.39)[0] - 8, p.P(3.1, 1.39)[1], 'x² + y = 11', 12, BLUE, 'end')
    s.text(p.P(3.6, math.sqrt(3.4))[0], p.P(3.6, math.sqrt(3.4))[1] - 10, 'x + y² = 7', 12, ORANGE)
    s.text(540, 80, 'each step solves', 12, INK, 'start')
    s.text(540, 100, 'J · (Δx, Δy) = −(f, g)', 13, INK, 'start')
    s.text(540, 130, 'J = [2x  1; 1  2y]', 12, GREY, 'start')
    s.text(540, 160, 'two steps: error 0.0014', 12, GREEN, 'start')
    s.save('geg412-03b-newton2d.svg', OUT)


# ================================================================ pictures: 04a

def frac(v):
    v = Fr(v)
    return str(v.numerator) if v.denominator == 1 else f'{v.numerator}/{v.denominator}'


def pic_04a_elimination(stages):
    s = Svg(760, 300, 'Gaussian elimination with partial pivoting on the augmented matrix: swap so 3 is the first pivot, eliminate below it, swap so 11/3 is the second pivot, eliminate, then back-substitute to z = 3, y = 2, x = 1')
    cols = ['x', 'y', 'z', 'b']
    W = [50, 50, 50, 50]
    titles = ['start', 'after pivot 3 (rows 1, 2 swapped)', 'after pivot 11/3 (rows 2, 3 swapped)']
    shown = [stages[0], stages[1], stages[2]]
    his = [{(1, 0): ORANGE}, {(0, 0): ORANGE, (2, 1): ORANGE}, {(0, 0): ORANGE, (1, 1): ORANGE, (2, 2): GREEN}]
    for i, (st, ti, hi) in enumerate(zip(shown, titles, his)):
        x = 20 + i * 250
        s.text(x + 100, 30, ti, 12, INK, weight='bold')
        table(s, x, 45, cols, [[frac(v) for v in row] for row in st], W, 30, hi, 12)
        if i < 2:
            arrow(s, x + 205, 110, x + 245, 110, GREY)
    s.text(380, 200, 'orange = the pivot chosen in that column (largest size); green = last pivot', 12, GREY)
    s.text(380, 232, 'back-substitute: −(16/11) z = −48/11 → z = 3;   (11/3) y − (1/3)(3) = 19/3 → y = 2;   3x − 2 + 6 = 7 → x = 1', 12, INK)
    s.save('geg412-04a-elimination.svg', OUT)


def pic_04a_iterations(J, G):
    s = Svg(720, 330, 'Largest error against iteration on a log scale for the system with solution (1, 2, −1): Jacobi errors 0.4, 0.08, 0.020, 0.0047; Gauss–Seidel errors 0.4, 0.012, 0.00028, 0.000025')
    p = Plot(s, 90, 30, 400, 240, 1, 4, -5, 0)
    p.axes([1, 2, 3, 4], range(-5, 1), 'iteration', 'largest error', yfmt=lambda v: f'1e{v}')
    sol = (1, 2, -1)
    for name, col, it in (('Jacobi', ORANGE, J), ('Gauss–Seidel', BLUE, gauss_seidel(JA, JB, 4))):
        pts = [(k + 1, math.log10(max(abs(a - b) for a, b in zip(v, sol)))) for k, v in enumerate(it)]
        p.curve(pts, col)
        for x, y in pts:
            p.dot(x, y, col, 4)
    s.rect(520, 60, 18, 6, ORANGE)
    s.text(546, 67, 'Jacobi: old values only', 12, INK, 'start')
    s.rect(520, 92, 18, 6, BLUE)
    s.text(546, 99, 'Gauss–Seidel: newest values', 12, INK, 'start')
    s.text(520, 150, 'Gauss–Seidel gains about two', 12, GREY, 'start')
    s.text(520, 168, 'digits a sweep here; Jacobi', 12, GREY, 'start')
    s.text(520, 186, 'gains about 0.6 of a digit', 12, GREY, 'start')
    s.save('geg412-04a-iterations.svg', OUT)


def pic_04a_dominance():
    s = Svg(720, 250, 'Reordering for diagonal dominance: as given, row 1 has 1 on the diagonal against off-diagonal sizes 6 + 2; moving the equation with 7x to the top puts 7, 6 and 5 on the diagonal, each bigger than the rest of its row')
    W = [44, 44, 44, 44, 90]
    s.text(170, 28, 'as given: not dominant', 13, RED, weight='bold')
    rows1 = [['1', '6', '−2', '2', '1 vs 8 ✗'], ['7', '−1', '2', '19', '−1 vs 9 ✗'], ['1', '−2', '5', '15', '5 vs 3 ✓']]
    table(s, 20, 45, ['x', 'y', 'z', 'b', '|aᵢᵢ| vs rest'], rows1, W, 30, {(0, 0): RED, (1, 1): RED, (2, 2): GREEN}, 12)
    s.text(540, 28, 'reordered: dominant', 13, GREEN, weight='bold')
    rows2 = [['7', '−1', '2', '19', '7 vs 3 ✓'], ['1', '6', '−2', '2', '6 vs 3 ✓'], ['1', '−2', '5', '15', '5 vs 3 ✓']]
    table(s, 390, 45, ['x', 'y', 'z', 'b', '|aᵢᵢ| vs rest'], rows2, W, 30, {(0, 0): GREEN, (1, 1): GREEN, (2, 2): GREEN}, 12)
    arrow(s, 296, 105, 384, 105, INK)
    s.text(340, 95, 'swap', 11, GREY)
    s.text(360, 200, 'Gauss–Seidel then converges: (2.714, −0.119, 2.410) → (2.009, 0.802, 2.919) → (1.995, 0.974, 2.991) → (2, 1, 3)', 12, INK)
    s.save('geg412-04a-dominance.svg', OUT)


# ================================================================ pictures: 06

def pic_06_operators():
    s = Svg(720, 240, 'The difference operators on a row of equally spaced points: E shifts to the next point, forward Δ reaches ahead, backward ∇ reaches back, central δ uses the half points either side, and μ averages the half points')
    xs = [120, 300, 480, 660]
    labels = ['x − h', 'x', 'x + h', 'x + 2h']
    s.line(60, 150, 700, 150, color=INK, width=1.5)
    for x, lab in zip(xs, labels):
        s.circle(x, 150, 6, BLUE)
        s.text(x, 178, lab, 13)
    for x in (210, 390):
        s.circle(x, 150, 4, '#ffffff', ORANGE)
    s.text(210, 200, 'x − h/2', 11, ORANGE)
    s.text(390, 200, 'x + h/2', 11, ORANGE)
    arrow(s, 300, 125, 480, 125, GREEN)
    s.text(390, 115, 'Δf(x) = f(x + h) − f(x)', 12, GREEN)
    arrow(s, 300, 95, 120, 95, PURPLE)
    s.text(210, 85, '∇f(x) = f(x) − f(x − h)', 12, PURPLE)
    s.path('M 210 140 Q 300 105 390 140', RED, 1.8)
    s.text(300, 60, 'δf(x) = f(x + h/2) − f(x − h/2)', 12, RED)
    arrow(s, 480, 160, 660, 160, BLUE)
    s.text(570, 145, 'E f(x) = f(x + h)', 12, BLUE)
    s.text(360, 28, 'μf(x) = ½[f(x + h/2) + f(x − h/2)]   ·   D f = f′', 12, INK)
    s.save('geg412-06-operators.svg', OUT)


def pic_06_table(t):
    s = Svg(720, 250, 'Forward-difference table of f(x) = x cubed − 2x + 1 at x = 0 to 5: first differences −1, 5, 17, 35, 59; second 6, 12, 18, 24; third differences all 6; fourth all 0')
    cols = ['x', 'f', 'Δf', 'Δ²f', 'Δ³f', 'Δ⁴f']
    W = [60, 70, 70, 70, 70, 70]
    rows = []
    for i in range(6):
        rows.append([str(i)] + [str(t[k][i]) if i < len(t[k]) else '' for k in range(5)])
    hi = {(i, 4): GREEN for i in range(3)}
    hi.update({(0, k + 1): ORANGE for k in range(4)})
    table(s, 20, 20, cols, rows, W, 30, hi, 12)
    s.text(470, 60, 'orange: the top diagonal, f₀ and', 12, INK, 'start')
    s.text(470, 78, 'its differences, used by Newton', 12, INK, 'start')
    s.text(470, 96, 'forward interpolation', 12, INK, 'start')
    s.text(470, 140, 'green: a cubic has constant', 12, GREEN, 'start')
    s.text(470, 158, 'third differences, 3! h³ = 6', 12, GREEN, 'start')
    s.save('geg412-06-table.svg', OUT)


def pic_06_error(tb):
    s = Svg(720, 250, 'A table of squares with 17 written for 16 at x = 4: third differences, which should be 0, show 1, −3, 3, −1, the binomial pattern centred on the wrong entry')
    cols = ['x', 'f', 'Δf', 'Δ²f', 'Δ³f']
    W = [50, 60, 60, 60, 60]
    rows = []
    for i in range(8):
        rows.append([str(i)] + [str(tb[k][i]) if i < len(tb[k]) else '' for k in range(4)])
    hi = {(4, 1): RED, (1, 4): ORANGE, (2, 4): ORANGE, (3, 4): ORANGE, (4, 4): ORANGE}
    table(s, 20, 8, cols, rows, W, 26, hi, 12)
    s.text(350, 60, 'Third differences of a quadratic should all be 0.', 12, INK, 'start')
    s.text(350, 80, 'Instead: 0, 1, −3, 3, −1, the pattern ε(1, −3, 3, −1).', 12, INK, 'start')
    s.text(350, 110, 'The middle of the disturbance points to x = 4,', 12, INK, 'start')
    s.text(350, 130, 'and ε = 1: the entry should be 17 − 1 = 16.', 12, RED, 'start')
    s.save('geg412-06-error.svg', OUT)


def pic_06_derivatives():
    s = Svg(720, 330, 'Slopes near x = 1 on y = e to the x with h = 0.1: the forward chord has slope 2.8588, the backward chord 2.5868, the central chord 2.7228, against the true slope 2.7183')
    p = Plot(s, 80, 30, 400, 250, 0.85, 1.15, 2.3, 3.2)
    p.axes([0.9, 1.0, 1.1], [2.4, 2.6, 2.8, 3.0, 3.2], 'x', 'y = eˣ', xfmt=lambda v: f'{v:.1f}', yfmt=lambda v: f'{v:.1f}')
    p.curve(fn_pts(math.exp, 0.85, 1.15), BLUE, 3)
    e = math.exp
    for (a, b), col in (((1, 1.1), GREEN), ((0.9, 1), PURPLE), ((0.9, 1.1), RED)):
        p.curve([(a, e(a)), (b, e(b))], col, 2)
    m = e(1)
    p.curve([(0.88, e(1) + m * (0.88 - 1)), (1.12, e(1) + m * (0.12))], INK, 1.4, '5 4')
    for x in (0.9, 1, 1.1):
        p.dot(x, e(x), INK, 4)
    for i, (lab, col) in enumerate((('forward 2.8588 (error +0.141)', GREEN), ('backward 2.5868 (error −0.131)', PURPLE),
                                   ('central 2.7228 (error +0.0045)', RED), ('tangent: true 2.7183', INK))):
        s.rect(510, 70 + i * 32, 18, 5, col)
        s.text(536, 76 + i * 32, lab, 12, INK, 'start')
    s.text(510, 230, 'central is O(h²): far closer for', 12, GREY, 'start')
    s.text(510, 248, 'the same two extra function values', 12, GREY, 'start')
    s.save('geg412-06-derivatives.svg', OUT)


# ================================================================ pictures: 08a

def pic_08a_ln(res):
    s = Svg(720, 330, 'Interpolating ln x at 2.4: the linear estimate 0.8553 from 2 and 3, quadratic 0.8694 adding 4, cubic 0.8728 adding 5, against the true 0.8755')
    p = Plot(s, 80, 30, 400, 250, 1.8, 5.2, 0.5, 1.75)
    p.axes([2, 3, 4, 5], [0.6, 0.8, 1.0, 1.2, 1.4, 1.6], 'x', 'ln x', yfmt=lambda v: f'{v:.1f}')
    p.curve(fn_pts(math.log, 1.8, 5.2), BLUE, 3)
    for xs, col, dash in (([2, 3], ORANGE, None), ([2, 3, 4], GREEN, '6 4'), ([2, 3, 4, 5], PURPLE, '2 3')):
        p.curve(fn_pts(lambda x: lagrange(xs, [LN4[v] for v in xs], x), 1.9, 4.6 if len(xs) == 2 else 5.1), col, 2, dash)
    for x in (2, 3, 4, 5):
        p.dot(x, LN4[x], INK, 4)
    s.line(*p.P(2.4, 0.5), *p.P(2.4, 1.0), color=GREY, width=1, dash='3 3')
    s.text(p.P(2.4, 0.5)[0], p.P(2.4, 0.5)[1] - 6, 'x = 2.4', 10, GREY)
    for i, (lab, col) in enumerate((('true ln 2.4 = 0.8755', BLUE), ('linear (2, 3): 0.8553', ORANGE),
                                   ('quadratic (+4): 0.8694', GREEN), ('cubic (+5): 0.8728', PURPLE))):
        s.rect(510, 80 + i * 32, 18, 5, col)
        s.text(536, 86 + i * 32, lab, 12, INK, 'start')
    s.text(510, 230, 'each extra point cuts the', 12, GREY, 'start')
    s.text(510, 248, 'error: 0.0202, 0.0060, 0.0026', 12, GREY, 'start')
    s.save('geg412-08a-ln.svg', OUT)


def pic_08a_weights():
    s = Svg(720, 280, 'Lagrange weights. Left: for ln at 2.4 from 2, 3, 4, 5 the weights are 0.416, 0.832, −0.312, 0.064. Right: for the car at t = 6 from 0, 3, 5, 8 they are 0.05, −0.4, 1.2, 0.15. Each set adds to 1')
    for k, (title, xs, ws, ox) in enumerate((('ln x at 2.4: nodes 2, 3, 4, 5', [2, 3, 4, 5], [0.416, 0.832, -0.312, 0.064], 40),
                                             ('car at t = 6: nodes 0, 3, 5, 8', [0, 3, 5, 8], [0.05, -0.4, 1.2, 0.15], 400))):
        s.text(ox + 140, 28, title, 13, INK, weight='bold')
        y0, sc = 150, 80
        s.line(ox, y0, ox + 280, y0, color=INK, width=1.5)
        for i, (x, w) in enumerate(zip(xs, ws)):
            bx = ox + 20 + i * 65
            col = GREEN if w >= 0 else RED
            top = y0 - w * sc if w >= 0 else y0
            s.rect(bx, top, 40, abs(w) * sc, col, opacity=0.8)
            s.text(bx + 20, (top - 6) if w >= 0 else (y0 + abs(w) * sc + 16), f'{w:g}', 12, INK)
            s.text(bx + 20, 250, f'L{i}', 12, GREY)
        s.text(ox + 140, 272, 'sum of weights = 1', 12, GREY)
    s.save('geg412-08a-weights.svg', OUT)


def pic_08a_car():
    s = Svg(720, 320, 'The car data, distance 0, 45, 85, 160 m at t = 0, 3, 5, 8 s, with the Lagrange cubic through them; at t = 6 s it gives 108 m')
    p = Plot(s, 80, 30, 420, 240, 0, 8.5, 0, 170)
    p.axes([0, 2, 4, 6, 8], [0, 40, 80, 120, 160], 'time t (s)', 'distance s (m)')
    p.curve(fn_pts(lambda t: lagrange(CAR_T, CAR_S, t), 0, 8.2), BLUE)
    for t, d in zip(CAR_T, CAR_S):
        p.dot(t, d, INK, 5)
    p.dot(6, 108, RED, 6)
    s.line(*p.P(6, 0), *p.P(6, 108), color=RED, width=1, dash='4 3')
    s.line(*p.P(0, 108), *p.P(6, 108), color=RED, width=1, dash='4 3')
    s.text(p.P(6, 108)[0] + 10, p.P(6, 108)[1] + 4, 'P₃(6) = 108 m', 12, RED, 'start')
    s.text(600, 120, 'the four data points', 12, INK)
    s.text(600, 140, 'and the one cubic', 12, INK)
    s.text(600, 160, 'through all four', 12, INK)
    s.save('geg412-08a-car.svg', OUT)


def pic_08a_error():
    s = Svg(720, 300, 'The error of linear interpolation of ln x between 2 and 3: the bound (1/8)|(x − 2)(x − 3)| peaks at 0.031 in the middle, and the actual error, 0.0202 at 2.4, stays under it')
    p = Plot(s, 80, 30, 420, 220, 2, 3, 0, 0.035)
    p.axes([2, 2.2, 2.4, 2.6, 2.8, 3], [0, 0.01, 0.02, 0.03], 'x', 'error', xfmt=lambda v: f'{v:.1f}', yfmt=lambda v: f'{v:.2f}')
    p.curve(fn_pts(lambda x: 0.125 * abs((x - 2) * (x - 3)), 2, 3), RED, 2.5, '6 4')
    p.curve(fn_pts(lambda x: abs(math.log(x) - lagrange([2, 3], [math.log(2), math.log(3)], x)), 2, 3), BLUE)
    p.dot(2.4, 0.0202, BLUE, 5)
    p.dot(2.4, 0.03, RED, 5)
    s.text(p.P(2.4, 0.03)[0] - 8, p.P(2.4, 0.03)[1] - 8, 'bound 0.030', 12, RED, 'end')
    s.text(p.P(2.4, 0.0202)[0] + 8, p.P(2.4, 0.0202)[1] + 18, 'actual 0.0202', 12, BLUE, 'start')
    s.text(610, 100, 'bound uses the', 12, INK)
    s.text(610, 118, 'largest |f″| = 1/4,', 12, INK)
    s.text(610, 136, 'at x = 2', 12, INK)
    s.save('geg412-08a-error.svg', OUT)


# ================================================================ pictures: 09

def pic_09_ndd(t):
    s = Svg(720, 340, 'Divided-difference table for x = 1, 2, 4, 5 with f = 2.0, 3.5, 4.4, 3.2: first differences 1.5, 0.45, −1.2; second −0.35, −0.55; third −0.05. The top diagonal gives the Newton coefficients')
    xs = [60, 180, 300, 420, 540]
    heads = ['x', 'f[xᵢ]', '1st', '2nd', '3rd']
    for x, h in zip(xs, heads):
        s.text(x, 30, h, 13, INK, weight='bold')
    for i, x in enumerate(NDD_X):
        s.text(xs[0], 70 + i * 60, str(x), 13)
    for k, col in enumerate(t):
        for i, v in enumerate(col):
            y = 70 + i * 60 + k * 30
            fill = ORANGE if i == 0 else None
            if fill:
                s.rect(xs[k + 1] - 34, y - 17, 68, 24, ORANGE, opacity=0.35)
            s.text(xs[k + 1], y, f'{v:g}', 13)
            if k > 0:
                s.line(xs[k] + 30, y - 30 - 4, xs[k + 1] - 34, y - 4, color=LIGHT, width=1.5)
                s.line(xs[k] + 30, y + 30 - 4, xs[k + 1] - 34, y - 4, color=LIGHT, width=1.5)
    s.text(360, 300, 'P₃(x) = 2.0 + 1.5(x − 1) − 0.35(x − 1)(x − 2) − 0.05(x − 1)(x − 2)(x − 4)', 13, INK)
    s.text(360, 325, 'each entry = (right-below − right-above) ÷ (spread of the x values it covers)', 12, GREY)
    s.save('geg412-09-ndd.svg', OUT)


def pic_09_nested(t):
    s = Svg(720, 320, 'Building the Newton polynomial one term at a time through x = 1, 2, 4, 5: the line through the first two points gives 5.0 at x = 3, the quadratic 4.3, the cubic 4.4')
    p = Plot(s, 80, 30, 420, 240, 0.5, 5.5, 1, 6)
    p.axes([1, 2, 3, 4, 5], [1, 2, 3, 4, 5, 6], 'x', 'f(x)')
    for n, col, dash in ((2, ORANGE, None), (3, GREEN, '6 4'), (4, PURPLE, None)):
        p.curve(fn_pts(lambda x: newton_poly(NDD_X, t, x, n), 0.7, 3.6 if n == 2 else 5.3), col, 2.2, dash)
        p.dot(3, newton_poly(NDD_X, t, 3, n), col, 5)
    for x, y in zip(NDD_X, NDD_Y):
        p.dot(x, y, INK, 5)
    s.line(*p.P(3, 1), *p.P(3, 6), color=GREY, width=1, dash='3 3')
    for i, (lab, col) in enumerate((('P₁ (2 points): 5.0', ORANGE), ('P₂ (+ x = 4): 4.3', GREEN), ('P₃ (+ x = 5): 4.4', PURPLE))):
        s.rect(530, 80 + i * 32, 18, 5, col)
        s.text(556, 86 + i * 32, lab, 12, INK, 'start')
    s.text(530, 200, 'adding a point adds one term;', 12, GREY, 'start')
    s.text(530, 218, 'the earlier terms stay put', 12, GREY, 'start')
    s.save('geg412-09-nested.svg', OUT)


def pic_09_fwd_bwd(d):
    s = Svg(720, 250, 'Difference table of e to the x at 0, 0.1, 0.2, 0.3, 0.4. Newton forward uses the top diagonal 1.0, 0.1052, 0.0110, 0.0013 to estimate e^0.05; Newton backward uses the bottom diagonal 1.4918, 0.1419, 0.0134, 0.0011 to estimate e^0.35')
    cols = ['x', 'f', 'Δ', 'Δ²', 'Δ³']
    W = [60, 80, 80, 80, 80]
    rows = []
    for i in range(5):
        rows.append([f'{EXP_X[i]:.1f}'] + [f'{d[k][i]:.4f}' if i < len(d[k]) else '' for k in range(4)])
    hi = {(0, 1): ORANGE, (0, 2): ORANGE, (0, 3): ORANGE, (0, 4): ORANGE,
          (4, 1): BLUE, (3, 2): BLUE, (2, 3): BLUE, (1, 4): BLUE}
    table(s, 20, 20, cols, rows, W, 32, hi, 12)
    s.text(440, 60, 'orange (forward, s = 0.5):', 12, ORANGE, 'start', 'bold')
    s.text(440, 80, 'e^0.05 ≈ 1.051306 (true 1.051271)', 12, INK, 'start')
    s.text(440, 130, 'blue (backward, s = −0.5):', 12, BLUE, 'start', 'bold')
    s.text(440, 150, 'e^0.35 ≈ 1.419106 (true 1.419068)', 12, INK, 'start')
    s.text(440, 200, 'start from the end nearest', 12, GREY, 'start')
    s.text(440, 218, 'the point you want', 12, GREY, 'start')
    s.save('geg412-09-fwd-bwd.svg', OUT)


def pic_09_neville(P):
    s = Svg(720, 250, 'Aitken table for 1/(1 + x) at x = 1.5 from nodes 0, 1, 2, 3: P01 = 0.25, P02 = 0.499975, P03 = 0.625; P012 = 0.374988, P013 = 0.34375; P0123 = 0.390606 against the true 0.4')
    P01, P02, P03, P012, P013, P0123 = P
    cols = ['i', 'xᵢ', 'x − xᵢ', 'Pᵢ', 'P₀ᵢ', 'P₀₁ᵢ', 'P₀₁₂₃']
    W = [40, 50, 70, 80, 90, 90, 90]
    rows = [['0', '0', '1.5', '1.0', '', '', ''],
            ['1', '1', '0.5', '0.5', f'{P01:.6f}', '', ''],
            ['2', '2', '−0.5', '0.3333', f'{P02:.6f}', f'{P012:.6f}', ''],
            ['3', '3', '−1.5', '0.25', f'{P03:.6f}', f'{P013:.6f}', f'{P0123:.6f}']]
    table(s, 20, 20, cols, rows, W, 34, {(3, 6): GREEN}, 12)
    s.text(560, 80, 'each new column:', 12, INK, 'start')
    s.text(560, 98, 'two linear', 12, INK, 'start')
    s.text(560, 116, 'interpolations', 12, INK, 'start')
    s.text(560, 134, 'of the column', 12, INK, 'start')
    s.text(560, 152, 'before it', 12, INK, 'start')
    s.text(280, 215, 'true f(1.5) = 1/2.5 = 0.4; the cubic gives 0.390606 (error 0.0094)', 12, GREY)
    s.save('geg412-09-neville.svg', OUT)


def pic_09_inverse(lin, ti):
    s = Svg(720, 320, 'Inverse interpolation on the cooling data: temperature 90, 72.5, 59.4, 49.6 at t = 0, 5, 10, 15 min. The straight line between t = 5 and 10 says T = 65 at 7.86 min; the cubic with t as a function of T says 7.67 min')
    p = Plot(s, 80, 30, 420, 240, 0, 15.5, 45, 95)
    p.axes([0, 5, 10, 15], [50, 60, 70, 80, 90], 'time t (min)', 'temperature T (°C)')
    curve = [(newton_poly(COOL_TEMP, ti, T), T) for T, _ in fn_pts(lambda v: 0, 49.6, 90)]
    p.curve(curve, BLUE)
    for t, T in zip(COOL_T, COOL_TEMP):
        p.dot(t, T, INK, 5)
    s.line(*p.P(0, 65), *p.P(15.5, 65), color=GREY, width=1, dash='4 3')
    s.text(p.P(0.3, 65)[0], p.P(0.3, 65)[1] - 6, 'T = 65', 11, GREY, 'start')
    p.curve([(5, 72.5), (10, 59.4)], ORANGE, 2, '6 4')
    p.dot(lin, 65, ORANGE, 5)
    tc = newton_poly(COOL_TEMP, ti, 65)
    p.dot(tc, 65, GREEN, 5)
    s.circle(530, 186, 5, ORANGE)
    s.text(542, 190, f'linear: {lin:.2f} min', 12, INK, 'start')
    s.circle(530, 214, 5, GREEN)
    s.text(542, 218, f'cubic in T: {tc:.2f} min', 12, INK, 'start')
    s.text(520, 100, 'swap the roles:', 12, INK, 'start')
    s.text(520, 118, 'treat T as the input', 12, INK, 'start')
    s.text(520, 136, 'and t as the output', 12, INK, 'start')
    s.save('geg412-09-inverse.svg', OUT)


# ================================================================ pictures: 11a

def pic_11a_euler(E):
    s = Svg(720, 320, "Euler's method on y′ = t − y, y(0) = 1, h = 0.1: steps to 0.9, 0.82, 0.758 along the tangent at the start of each step, drifting below the exact curve, which is 0.7816 at t = 0.3")
    p = Plot(s, 80, 30, 420, 240, 0, 0.32, 0.73, 1.01)
    p.axes([0, 0.1, 0.2, 0.3], [0.75, 0.8, 0.85, 0.9, 0.95, 1.0], 't', 'y', xfmt=lambda v: f'{v:g}', yfmt=lambda v: f'{v:.2f}')
    p.curve(fn_pts(ODE_EXACT, 0, 0.32), BLUE, 3)
    p.curve([(t, y) for t, y in E], ORANGE, 2)
    for t, y in E:
        p.dot(t, y, ORANGE, 4.5)
    for (t, y), lab in zip(E[1:], ('0.9', '0.82', '0.758')):
        s.text(p.P(t, y)[0] - 6, p.P(t, y)[1] + 18, lab, 11, ORANGE, 'end')
    p.dot(0.3, ODE_EXACT(0.3), BLUE, 4.5)
    s.text(p.P(0.3, ODE_EXACT(0.3))[0] + 8, p.P(0.3, ODE_EXACT(0.3))[1] - 6, 'exact 0.7816', 11, BLUE, 'start')
    s.rect(530, 90, 18, 5, BLUE)
    s.text(556, 96, 'exact y = t − 1 + 2e^(−t)', 12, INK, 'start')
    s.rect(530, 122, 18, 5, ORANGE)
    s.text(556, 128, 'Euler, h = 0.1', 12, INK, 'start')
    s.text(530, 180, 'each step uses the slope at', 12, GREY, 'start')
    s.text(530, 198, 'its left end only', 12, GREY, 'start')
    s.save('geg412-11a-euler.svg', OUT)


def pic_11a_steps(pies):
    s = Svg(720, 320, 'Euler on the cooling pie, dT/dt = −0.1(T − 20), T(0) = 180: at t = 10 min, h = 5 gives 60, h = 2.5 gives 70.6, h = 1.25 gives 75.0, against the exact 78.9. Halving h roughly halves the error')
    p = Plot(s, 80, 30, 420, 240, 0, 10.5, 50, 185)
    p.axes([0, 2, 4, 6, 8, 10], [60, 80, 100, 120, 140, 160, 180], 'time t (min)', 'T (°C)')
    p.curve(fn_pts(PIE_EXACT, 0, 10.5), BLUE, 3)
    for h, col in ((5, RED), (2.5, ORANGE), (1.25, GREEN)):
        p.curve(pies[h], col, 2)
        for t, T in pies[h]:
            p.dot(t, T, col, 3.5)
    for i, (lab, col) in enumerate((('exact 78.86', BLUE), ('h = 5: 60.00 (error 18.9)', RED),
                                   ('h = 2.5: 70.63 (error 8.2)', ORANGE), ('h = 1.25: 74.98 (error 3.9)', GREEN))):
        s.rect(520, 80 + i * 32, 18, 5, col)
        s.text(546, 86 + i * 32, lab, 12, INK, 'start')
    s.text(520, 230, 'global error grows like h: first order', 12, GREY, 'start')
    s.save('geg412-11a-steps.svg', OUT)


def pic_11a_heun():
    s = Svg(720, 320, "One Heun step on y′ = t − y from (0, 1), h = 0.1: the slope at the start is −1, the Euler predictor is 0.9, the slope there is −0.8, and stepping with the average −0.9 gives 0.91, against the exact 0.909675")
    p = Plot(s, 80, 30, 420, 240, -0.005, 0.11, 0.885, 1.005)
    p.axes([0, 0.05, 0.1], [0.89, 0.92, 0.95, 0.98], 't', 'y', xfmt=lambda v: f'{v:g}', yfmt=lambda v: f'{v:.2f}')
    p.curve(fn_pts(ODE_EXACT, 0, 0.11), BLUE, 3)
    p.curve([(0, 1), (0.1, 0.9)], ORANGE, 2, '6 4')
    p.dot(0.1, 0.9, ORANGE, 5)
    s.text(p.P(0.1, 0.9)[0] - 8, p.P(0.1, 0.9)[1] + 4, 'predictor 0.9 (slope −1)', 11, ORANGE, 'end')
    p.curve([(0.07, 0.9 - 0.8 * (-0.03)), (0.1, 0.9)], PURPLE, 2)
    s.text(p.P(0.07, 0.924)[0] - 6, p.P(0.07, 0.924)[1] - 4, 'slope there −0.8', 11, PURPLE, 'end')
    p.curve([(0, 1), (0.1, 0.91)], GREEN, 2.5)
    p.dot(0.1, 0.91, GREEN, 5)
    s.text(p.P(0.1, 0.91)[0] + 8, p.P(0.1, 0.91)[1] - 6, '0.91', 12, GREEN, 'start')
    p.dot(0, 1, INK, 5)
    s.text(530, 80, 'predict with Euler,', 12, INK, 'start')
    s.text(530, 98, 'then correct with the', 12, INK, 'start')
    s.text(530, 116, 'average of the two slopes', 12, INK, 'start')
    s.text(530, 160, 'exact y(0.1) = 0.909675', 12, BLUE, 'start')
    s.text(530, 178, 'Heun 0.91, Euler 0.9', 12, GREY, 'start')
    s.save('geg412-11a-heun.svg', OUT)


def pic_11a_rk4(RCs):
    s = Svg(720, 320, 'RK4 on the charging capacitor dV/dt = (12 − V)/2 from V = 0, h = 0.5: slopes k1 = 6 at the start, k2 = 5.25 and k3 = 5.34375 at the midpoint, k4 = 4.6640625 at the end; the weighted average gives V(0.5) = 2.654297 against 2.654391')
    p = Plot(s, 80, 30, 420, 240, -0.1, 0.6, -0.5, 3.3)
    p.axes([0, 0.25, 0.5], [0, 1, 2, 3], 't (s)', 'V (volts)', xfmt=lambda v: f'{v:g}')
    p.curve(fn_pts(RC_EXACT, 0, 0.55), BLUE, 3)
    k1, k2, k3, k4 = RCs[1][2]
    h = 0.5

    def seg(x, y, m, col, lab, dx=0.07, side='start', dy=0):
        p.curve([(x - dx, y - m * dx), (x + dx, y + m * dx)], col, 2.4)
        p.dot(x, y, col, 4)
        s.text(p.P(x + dx, y + m * dx)[0] + 4, p.P(x + dx, y + m * dx)[1] + dy, lab, 11, col, side)

    seg(0, 0, k1, ORANGE, 'k₁ = 6 at (0, 0)', dy=16)
    seg(0.25, k1 * 0.25, k2, GREEN, 'k₂ = 5.25 at (0.25, 1.5)', dy=-8)
    seg(0.25, k2 * 0.25, k3, PURPLE, 'k₃ = 5.344 at (0.25, 1.3125)', dy=14)
    seg(0.5, k3 * 0.5, k4, RED, 'k₄ = 4.664', dy=10)
    p.dot(0.5, RCs[1][1], INK, 5)
    s.text(530, 200, 'V(0.5) = 0 + (0.5/6)(6 + 10.5', 12, INK, 'start')
    s.text(530, 218, ' + 10.6875 + 4.664) = 2.654297', 12, INK, 'start')
    s.text(530, 246, 'exact 2.654391', 12, BLUE, 'start')
    s.save('geg412-11a-rk4.svg', OUT)


def pic_11a_orders(errs):
    s = Svg(720, 300, 'Error at t = 0.3 for y′ = t − y with h = 0.1 and h = 0.05: Euler 0.0236 then 0.0115 (halves), Heun 0.00080 then 0.00019 (quarters), RK4 4.0e-7 then 2.4e-8 (sixteenth)')
    p = Plot(s, 100, 30, 380, 220, 0, 3, -8, -1)
    p.axes([], range(-8, 0), '', 'error at t = 0.3', yfmt=lambda v: f'1e{v}')
    names = ['Euler', 'Heun', 'RK4']
    for i, name in enumerate(names):
        for j, (h, col) in enumerate(((0.1, ORANGE), (0.05, BLUE))):
            v = math.log10(abs(errs[h][i]))
            x0, y0 = p.P(i + 0.2 + j * 0.3, -8)
            _, y1 = p.P(0, v)
            s.rect(x0, y1, 0.28 * 380 / 3, y0 - y1, col, opacity=0.85)
        s.text(p.P(i + 0.5, -8)[0], p.P(0, -8)[1] + 18, name, 13, INK)
    s.rect(520, 70, 18, 10, ORANGE)
    s.text(546, 79, 'h = 0.1', 12, INK, 'start')
    s.rect(520, 98, 18, 10, BLUE)
    s.text(546, 107, 'h = 0.05', 12, INK, 'start')
    s.text(520, 150, 'halving h divides the error by', 12, GREY, 'start')
    s.text(520, 168, '2 (Euler), 4 (Heun), 16 (RK4)', 12, GREY, 'start')
    s.save('geg412-11a-orders.svg', OUT)


# ================================================================ pictures: 12a

def pic_12a_classify():
    s = Svg(720, 220, 'Classifying a·u(xx) + b·u(xy) + c·u(yy): b squared − 4ac below zero is elliptic (Laplace, steady state), equal to zero is parabolic (heat, diffusion), above zero is hyperbolic (wave, advection)')
    for i, (name, sign, eg, col) in enumerate((('elliptic', 'b² − 4ac < 0', 'Laplace ∂²u/∂x² + ∂²u/∂y² = 0', BLUE),
                                              ('parabolic', 'b² − 4ac = 0', 'heat ∂u/∂t = α ∂²u/∂x²', ORANGE),
                                              ('hyperbolic', 'b² − 4ac > 0', 'wave ∂²u/∂t² = c² ∂²u/∂x²', GREEN))):
        x = 20 + i * 235
        box(s, x, 40, 210, 70, name, col, 15, sub=sign)
        s.text(x + 105, 140, eg, 12, INK)
    s.text(127, 170, 'steady state: boundary values', 11, GREY)
    s.text(127, 186, 'only', 11, GREY)
    s.text(362, 170, 'marches in time, smooths out', 11, GREY)
    s.text(597, 170, 'carries waves at finite speed', 11, GREY)
    s.save('geg412-12a-classify.svg', OUT)


def pic_12a_stencils():
    s = Svg(720, 260, 'Computational molecules. Explicit FTCS: three known values on level j give one new value on level j + 1. Crank–Nicolson: three unknown values on level j + 1 are tied to three known values on level j, so each level is a tridiagonal solve')
    for k, (title, ox) in enumerate((('explicit (FTCS)', 60), ('Crank–Nicolson', 420))):
        s.text(ox + 120, 28, title, 14, INK, weight='bold')
        yb, yt = 190, 90
        s.line(ox, yb, ox + 240, yb, color=LIGHT, width=1.5)
        s.line(ox, yt, ox + 240, yt, color=LIGHT, width=1.5)
        s.text(ox - 8, yb + 4, 'j', 12, GREY, 'end')
        s.text(ox - 8, yt + 4, 'j+1', 12, GREY, 'end')
        for i, x in enumerate((ox + 30, ox + 120, ox + 210)):
            s.circle(x, yb, 8, BLUE)
            s.text(x, yb + 28, ('i−1', 'i', 'i+1')[i], 12, GREY)
            if k == 0:
                s.line(x, yb - 8, ox + 120, yt + 9, color=BLUE, width=1.5)
            else:
                s.circle(x, yt, 8, '#ffffff', ORANGE)
                s.line(x, yb - 8, x, yt + 9, color=GREY, width=1)
        if k == 0:
            s.circle(ox + 120, yt, 8, '#ffffff', ORANGE)
            s.text(ox + 120, 240, 'u(i, j+1) = r u(i−1, j) + (1 − 2r) u(i, j) + r u(i+1, j)', 11, INK)
        else:
            s.line(ox + 38, yt, ox + 202, yt, color=ORANGE, width=1.5)
            s.text(ox + 120, 240, '−r, 2 + 2r, −r (new)  =  r, 2 − 2r, r (old)', 11, INK)
    s.circle(320, 60, 7, BLUE)
    s.text(332, 64, 'known', 11, INK, 'start')
    s.circle(320, 80, 7, '#ffffff', ORANGE)
    s.text(332, 84, 'unknown', 11, INK, 'start')
    s.save('geg412-12a-stencils.svg', OUT)


def pic_12a_heat(rows, cn):
    s = Svg(720, 320, 'Temperature in the rod with u(x, 0) = sin πx and the ends at 0. FTCS with r = 0.32 gives centre values 0.8125 and 0.6602 at t = 0.02 and 0.04 (exact 0.8209 and 0.6738). Crank–Nicolson with r = 1 gives 0.5469 at t = 0.0625 (exact 0.5396)')
    p = Plot(s, 80, 30, 420, 240, 0, 1, 0, 1.05)
    p.axes([0, 0.25, 0.5, 0.75, 1], [0, 0.2, 0.4, 0.6, 0.8, 1.0], 'x', 'u', xfmt=lambda v: f'{v:g}', yfmt=lambda v: f'{v:.1f}')
    xs = [i / 4 for i in range(5)]
    for t, col in ((0, GREY), (0.02, ORANGE), (0.04, GREEN), (0.0625, PURPLE)):
        p.curve(fn_pts(lambda x: math.exp(-math.pi ** 2 * t) * math.sin(math.pi * x), 0, 1), col, 1.5, '5 4')
    for row, col in ((rows[1], ORANGE), (rows[2], GREEN), (cn[1], PURPLE)):
        p.curve(list(zip(xs, row)), col, 2.2)
        for x, u in zip(xs, row):
            p.dot(x, u, col, 4)
    p.curve(list(zip(xs, SINE0)), GREY, 2)
    for i, (lab, col) in enumerate((('t = 0: sin πx', GREY), ('FTCS t = 0.02: centre 0.8125', ORANGE),
                                   ('FTCS t = 0.04: centre 0.6602', GREEN), ('CN t = 0.0625: centre 0.5469', PURPLE))):
        s.rect(520, 70 + i * 30, 18, 5, col)
        s.text(546, 76 + i * 30, lab, 12, INK, 'start')
    s.text(520, 210, 'solid: the scheme at the nodes', 12, GREY, 'start')
    s.text(520, 228, 'dashed: the exact e^(−π²t) sin πx', 12, GREY, 'start')
    s.save('geg412-12a-heat.svg', OUT)


def pic_12a_stability(stab):
    s = Svg(720, 300, 'Centre temperature of the hat-shaped start over six explicit steps: with r = 0.4 it falls smoothly from 1 to 0.65; with r = 0.6 it zig-zags 1, 0.76, 0.81, 0.63, 0.73, 0.50, 0.70, the start of instability')
    p = Plot(s, 80, 30, 420, 220, 0, 6, 0.4, 1.05)
    p.axes(range(7), [0.4, 0.6, 0.8, 1.0], 'time step j', 'centre value u(0.5)', yfmt=lambda v: f'{v:.1f}')
    for rr, col in ((0.4, GREEN), (0.6, RED)):
        pts = list(enumerate(stab[rr]))
        p.curve(pts, col)
        for x, y in pts:
            p.dot(x, y, col, 4)
    s.rect(520, 80, 18, 5, GREEN)
    s.text(546, 86, 'r = 0.4 (≤ ½): smooth decay', 12, INK, 'start')
    s.rect(520, 112, 18, 5, RED)
    s.text(546, 118, 'r = 0.6 (> ½): zig-zag', 12, INK, 'start')
    s.text(520, 170, 'with r > ½ the middle weight', 12, GREY, 'start')
    s.text(520, 188, '1 − 2r is negative, so each', 12, GREY, 'start')
    s.text(520, 206, 'step flips the wiggles and', 12, GREY, 'start')
    s.text(520, 224, 'they grow', 12, GREY, 'start')
    s.save('geg412-12a-stability.svg', OUT)


def pic_12a_numbers():
    s = Svg(720, 230, 'Advection–diffusion with v = 0.5 and D = 0.01. Grid A: Δx = 0.05, Δt = 0.04 gives C = 0.4, r = 0.16, Pe = 2.5. Grid B: Δx = 0.02, Δt = 0.04 gives C = 1, r = 1, Pe = 1. Grid C: Δx = 0.02, Δt = 0.02 gives C = 0.5, r = 0.5, Pe = 1')
    cols = ['grid', 'Δx', 'Δt', 'C = vΔt/Δx', 'r = DΔt/Δx²', 'Pe = vΔx/D', 'verdict']
    W = [50, 60, 60, 100, 110, 100, 200]
    rows = [['A', '0.05', '0.04', '0.4 ✓', '0.16 ✓', '2.5 ✗', 'stable; central advection wiggles'],
            ['B', '0.02', '0.04', '1.0 ✓', '1.0 ✗', '1.0 ✓', 'unstable: r > ½'],
            ['C', '0.02', '0.02', '0.5 ✓', '0.5 ✓', '1.0 ✓', 'all three pass']]
    hi = {(0, 5): RED, (1, 4): RED, (2, 6): GREEN, (0, 3): GREEN, (0, 4): GREEN}
    table(s, 10, 30, cols, rows, W, 36, hi, 12)
    s.text(360, 210, 'tests: C ≤ 1 (tracking), r ≤ ½ (diffusion stability), Pe ≤ 2 (no wiggles with central differences)', 12, GREY)
    s.save('geg412-12a-numbers.svg', OUT)


def main():
    check_bank()
    check_03a()
    xs, ys, steps = check_03b()
    stages, J, G, R = check_04a()
    t6, tb = check_06()
    res = check_08a()
    t9, d9, P9, lin, ti = check_09()
    E, H, Rk, errs, pies, RCs = check_11a()
    rows, stab, nums, cn = check_12a()
    print('all lesson numbers check out')
    pic_03a_bisection()
    pic_03a_falsi()
    pic_03a_open()
    pic_03a_race()
    pic_03a_relay()
    pic_03b_cobweb(xs)
    pic_03b_slopes()
    pic_03b_aitken(ys)
    pic_03b_newton2d(steps)
    pic_04a_elimination(stages)
    pic_04a_iterations(J, G)
    pic_04a_dominance()
    pic_06_operators()
    pic_06_table(t6)
    pic_06_error(tb)
    pic_06_derivatives()
    pic_08a_ln(res)
    pic_08a_weights()
    pic_08a_car()
    pic_08a_error()
    pic_09_ndd(t9)
    pic_09_nested(t9)
    pic_09_fwd_bwd(d9)
    pic_09_neville(P9)
    pic_09_inverse(lin, ti)
    pic_11a_euler(E)
    pic_11a_steps(pies)
    pic_11a_heun()
    pic_11a_rk4(RCs)
    pic_11a_orders(errs)
    pic_12a_classify()
    pic_12a_stencils()
    pic_12a_heat(rows, cn)
    pic_12a_stability(stab)
    pic_12a_numbers()


if __name__ == '__main__':
    main()
