"""Check every number in the finite element lessons, then draw their pictures.

    python3 scripts/diagrams/finite_element.py

Run from the vault root. A small truss solver works each example out, and it also reads the NASTRAN decks printed in
lesson 09, so a wrong card fails here. Output: finite-element-method/images/fem-*.svg.
"""
import math
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from calculus_117 import arrow  # noqa: E402
from mechanics_kit import BLUE, GREEN, GREY, INK, ORANGE, RED, SAND, SKY, WOOD, Pic  # noqa: E402
from svgkit import flowchart  # noqa: E402

DIR = 'finite-element-method'
OUT = DIR + '/images'
L1, L2, L3, L4, L5, L6, L7, L9 = (open(f'{DIR}/{n}.md').read() for n in ('01-what-the-finite-element-method-is', '02-truss-elements', '03-beam-elements', '04-rigid-elements-in-an-elastic-environment', '05-static-analysis-of-complex-structures', '06-odes-in-a-finite-element-formulation', '07-dynamic-analysis-of-complex-structures', '09-nastran'))


def near(a, b, tol=1e-9):
    assert abs(a - b) <= tol * max(1, abs(b)), (a, b)


# ------------------------------------------------------------------ solvers
def solve(A, b):
    n = len(b)
    M = [r[:] + [v] for r, v in zip(A, b)]
    for i in range(n):
        p = max(range(i, n), key=lambda r: abs(M[r][i]))
        assert abs(M[p][i]) > 1e-9, 'singular'
        M[i], M[p] = M[p], M[i]
        for r in range(n):
            if r != i:
                f = M[r][i] / M[i][i]
                M[r] = [x - f * y for x, y in zip(M[r], M[i])]
    return [M[i][n] / M[i][i] for i in range(n)]


def fea(n, els, loads, fixed):
    """els: (dofs, matrix). Gives (movements, reactions)."""
    K = [[0.0] * n for _ in range(n)]
    for d, k in els:
        for i, a in enumerate(d):
            for j, b in enumerate(d):
                K[a][b] += k[i][j]
    free = [i for i in range(n) if i not in fixed]
    u = [0.0] * n
    for i, v in zip(free, solve([[K[i][j] for j in free] for i in free], [loads.get(i, 0) for i in free])):
        u[i] = v
    return u, [sum(K[i][j] * u[j] for j in range(n)) - loads.get(i, 0) for i in range(n)]


def springs(ks, loads, fixed):
    return fea(len(ks) + 1, [((i, i + 1), [[k, -k], [-k, k]]) for i, k in enumerate(ks)], loads, fixed)


def truss(nodes, bars, loads, fixed):
    """nodes {id: (x, y)}, bars [(a, b, E, A)]. Gives movements, reactions, bar forces and stresses."""
    ix = {n: 2 * i for i, n in enumerate(nodes)}
    els, geo = [], []
    for a, b, E, A in bars:
        dx, dy = nodes[b][0] - nodes[a][0], nodes[b][1] - nodes[a][1]
        L = math.hypot(dx, dy)
        c, s, k = dx / L, dy / L, E * A / L
        q = [-c, -s, c, s]
        els.append(((ix[a], ix[a] + 1, ix[b], ix[b] + 1), [[k * x * y for y in q] for x in q]))
        geo.append((a, b, k, c, s, A))
    F = {ix[n] + d: v for n, f in loads.items() for d, v in enumerate(f) if v}
    u, r = fea(2 * len(nodes), els, F, {ix[n] + d for n, d in fixed})
    U = {n: (u[i], u[i + 1]) for n, i in ix.items()}
    R = {n: (r[i], r[i + 1]) for n, i in ix.items()}
    N = [k * (c * (U[b][0] - U[a][0]) + s * (U[b][1] - U[a][1])) for a, b, k, c, s, _ in geo]
    return U, R, N, [n / g[5] for n, g in zip(N, geo)], els


def beam(n, els, loads, fixed):
    """els: ((dofs, 4x4 matrix), ...) for beam elements, dofs v, theta per node."""
    K = [[0.0] * n for _ in range(n)]
    for d, k in els:
        for i, a in enumerate(d):
            for j, b in enumerate(d):
                K[a][b] += k[i][j]
    free = [i for i in range(n) if i not in fixed]
    u = [0.0] * n
    for i, v in zip(free, solve([[K[i][j] for j in free] for i in free], [loads.get(i, 0) for i in free])):
        u[i] = v
    return u, [sum(K[i][j] * u[j] for j in range(n)) - loads.get(i, 0) for i in range(n)]


def deck(text):
    """Read the NASTRAN cards of a flat truss and solve it."""
    G, C, P, M, S, F = {}, [], {}, {}, set(), {}
    for line in text.split('\n'):
        f = line.split(',')
        if f[0] == 'GRID':
            assert f[2] == '' and all('.' in v for v in f[3:6]) and float(f[5]) == 0
            G[int(f[1])] = (float(f[3]), float(f[4]))
        elif f[0] == 'CROD':
            C.append([int(v) for v in f[1:]])
        elif f[0] == 'PROD':
            assert '.' in f[3]
            P[int(f[1])] = (int(f[2]), float(f[3]))
        elif f[0] == 'MAT1':
            assert f[3] == '' and f[4] == '0.3'
            M[int(f[1])] = float(f[2])
        elif f[0] == 'SPC1':
            S |= {(int(n), int(d)) for n in f[3:] for d in f[2]}
        elif f[0] == 'FORCE':
            assert f[3] == ''
            F[int(f[2])] = (float(f[4]) * float(f[5]), float(f[4]) * float(f[6]))
    for n in G:   # no rod can hold these four
        assert all((n, d) in S for d in (3, 4, 5, 6)), n
    return truss(G, [(a, b, M[P[p][0]], P[p][1]) for _, p, a, b in C], F, {(n, d - 1) for n, d in S if d < 3})


# ------------------------------------------------------------------ the checks
def has(t, *xs):
    for x in xs:
        assert x in t, x


def check():
    u, r = springs([300, 200], {2: 600}, {0})
    near(u[1], 2), near(u[2], 5), near(r[0], -600)
    u, r = springs([100, 50], {2: 200}, {0})
    near(u[1], 2), near(u[2], 6)
    u, r = springs([100, 150], {1: 500}, {0, 2})
    near(u[1], 2), near(r[0], -200), near(r[2], -300)
    u, r = springs([200, 100, 100], {1: 100, 2: 300}, {0, 3})
    near(u[1], 1), near(u[2], 2), near(100 * (u[2] - u[1]), 100)
    u, r = springs([500, 250], {2: 1000}, {0})
    near(u[2], 6)
    u, r = springs([120, 180], {1: 600}, {0, 2})
    near(u[1], 2), near(350 * (3.2 - 1.2), 700)
    has(L1, 'answer="650"', 'answer="6"', 'answer="2"', 'answer="700"')
    # lesson 02
    k = truss({1: (0, 0), 2: (600, 800)}, [(1, 2, 2e5, 100)], {}, {(1, 0), (1, 1), (2, 0)})[4][0][1]
    near(k[0][0], 7200), near(k[0][1], 9600), near(k[1][1], 12800), near(k[0][3], -9600)
    k = truss({1: (0, 0), 2: (2000, 1500)}, [(1, 2, 2e5, 250)], {}, {(1, 0), (1, 1), (2, 0)})[4][0][1]
    near(k[0][0], 12800), near(k[0][1], 9600), near(k[1][1], 7200)
    B = {1: (0, 0), 2: (0, 1500), 3: (2000, 0)}
    w = {(1, 0), (1, 1), (2, 0), (2, 1)}
    U, R, N, S, _ = truss(B, [(1, 3, 2e5, 400), (2, 3, 2e5, 625)], {3: (0, -12000)}, w)
    near(U[3][0], -.4), near(U[3][1], -1.2), near(N[0], -16000), near(N[1], 20000), near(S[0], -40), near(S[1], 32)
    U5, _, N5, *_ = truss(B, [(1, 3, 2e5, 400), (2, 3, 2e5, 312.5)], {3: (0, -12000)}, w)   # the practice task
    near(N5[0], -16000), near(N5[1], 20000)
    assert U5[3][1] < U[3][1]
    near(70000 * 300 / 1500, 14000), near((0 - 2000) / 2500, -.8), near(50000 * .8 * .8, 32000), near(-15000 / 300, -50)
    assert math.hypot(1500, 2000) == 2500
    # lesson 09: solve the printed decks
    d1, d2 = [m for m in re.findall(r'```text\n(.*?)```', L9, re.S) if 'ENDDATA' in m]
    assert open(f'{DIR}/data/bracket.bdf').read() == d1
    has(d1, 'SPC = 1', 'LOAD = 2', 'SOL 101', 'CEND', 'BEGIN BULK')
    U, R, N, S, _ = deck(d1)
    near(U[3][0], -.4), near(U[3][1], -1.2), near(R[1][0], 16000), near(R[1][1], 0), near(R[2][0], -16000), near(R[2][1], 12000)
    near(S[0], -40), near(S[1], 32)
    U, R, N, S, _ = deck(d2)
    near(U[4][0], 0), near(U[4][1], -.5), near(N[0], 10000), near(N[1], 20000), near(N[2], 10000), near(S[0], 40), near(S[1], 62.5)
    U, R, N, S, _ = deck(d1.replace('200000.0', '200.0'))   # the units mistake
    near(U[3][0], -400), near(U[3][1], -1200), near(S[0], -40), near(S[1], 32)
    near(24000 / 480, 50), near(10000 * 1500 / (2e5 * 200), .375), near(-12500 + 8000, -4500)
    # lesson 03: beams
    # cantilever: E=2e5 MPa, I=2e6 mm^4, L=1000 mm -> EI/L^3 = 400 N/mm, tip load -960 N
    ke = [[400 * x for x in row] for row in [[12, 6000, -12, 6000], [6000, 4000000, -6000, 2000000], [-12, -6000, 12, -6000], [6000, 2000000, -6000, 4000000]]]
    u, r = beam(4, [((0, 1, 2, 3), ke)], {2: -960}, {0, 1})
    near(u[2], -0.8), near(u[3], -0.0012), near(r[0], 960), near(r[1], 960000)
    # fixed-fixed: two elements of 500 mm, midspan load -768 N
    ke = [[3200 * x for x in row] for row in [[12, 3000, -12, 3000], [3000, 1000000, -3000, 500000], [-12, -3000, 12, -3000], [3000, 500000, -3000, 1000000]]]
    u, r = beam(6, [((0, 1, 2, 3), ke), ((2, 3, 4, 5), ke)], {2: -768}, {0, 1, 4, 5})
    near(u[2], -0.01), near(u[3], 0), near(r[0], 384), near(r[1], 96000), near(r[4], 384), near(r[5], -96000)
    has(L3, '400 \\text{ N/mm}', '2{,}400{,}000', '1{,}600{,}000{,}000', '800{,}000{,}000',
        '781.25 \\text{ N/mm}', '9375', '3{,}750{,}000', '2{,}000{,}000{,}000', '1{,}000{,}000{,}000',
        '-0.8 \\text{ mm}', '-0.0012 \\text{ rad}', '960 \\text{ N}', '960{,}000 \\text{ N mm}',
        '-0.01 \\text{ mm}', '96{,}000 \\text{ N mm}', '384 \\text{ N}')
    # lesson 04: rigid elements
    has(L4, '16{,}000 \\text{ N}', '-4{,}000 \\text{ N}', '40 \\text{ mm}', '0.013 \\text{ rad}', '53.3',
        '16{,}000 \\text{ N}', '-8{,}000 \\text{ N}', '32 \\text{ mm}', '12{,}000 \\text{ N}',
        '4{,}000 \\text{ N}', '30 \\text{ mm}', '10 \\text{ mm}', '0.005')
    # lesson 05: complex structures - roof truss and bracket
    nodes = {1: (0, 0), 2: (4000, 0), 3: (2000, 1500)}
    U, R, N, S, _ = truss(nodes, [(1, 3, 2e5, 500), (2, 3, 2e5, 500)], {3: (0, -28800)},
                          {(1, 0), (1, 1), (2, 0), (2, 1)})
    near(U[3][0], 0), near(U[3][1], -1), near(N[0], -24000), near(N[1], -24000), near(S[0], -48), near(S[1], -48)
    near(R[1][0], 19200), near(R[1][1], 14400), near(R[2][0], -19200), near(R[2][1], 14400)
    B = {1: (0, 0), 2: (0, 1500), 3: (2000, 0)}
    U, R, N, S, _ = truss(B, [(1, 3, 2e5, 400), (2, 3, 2e5, 625)], {3: (0, -12000)},
                          {(1, 0), (1, 1), (2, 0), (2, 1)})
    near(U[3][0], -.4), near(U[3][1], -1.2), near(N[0], -16000), near(N[1], 20000), near(S[0], -40), near(S[1], 32)
    # lesson 06: ODEs
    has(L6, '900', '-300', '300', '-450', '150', '100')
    # lesson 07: dynamics
    near(math.sqrt(4), 2), near(math.sqrt(16), 4), near(2 * math.pi / 2, 3.14, 0.01), near(2 * math.pi / 4, 1.57, 0.01)
    has(L7, '2 \\text{ rad/s}', '4 \\text{ rad/s}', '3.14 \\text{ s}', '1.57 \\text{ s}', '(1, 1)', '(1, -1)',
        '-3 \\text{ mm}', '0 \\text{ mm}', '1 \\text{ rad/s}', '3 \\text{ rad/s}')
    near(RESP[0], -3), near(RESP[1], 0, 1e-6)
    # every calculated quiz answer in lessons 03 to 07, worked out here
    def quiz(text, **want):
        got = {i: float(a) for i, a in re.findall(r'q: exact id="(\w+)" answer="([^"]+)"', text)}
        want = {k[1:]: v for k, v in want.items()}
        assert got.keys() == want.keys(), got.keys() ^ want.keys()
        for k, v in want.items():
            assert abs(got[k] - v) < .005 * max(1, abs(v)) and (got[k] == round(v, 3) or got[k] == round(v, 2)), (k, got[k], v)

    def tip(EI, L, F):   # cantilever: tip movement and wall moment from the matrix
        kb = EI / L**3
        m = [[kb * x for x in r] for r in [[12, 6 * L, -12, 6 * L], [6 * L, 4 * L * L, -6 * L, 2 * L * L], [-12, -6 * L, 12, -6 * L], [6 * L, 2 * L * L, -6 * L, 4 * L * L]]]
        u, r = beam(4, [((0, 1, 2, 3), m)], {2: -F}, {0, 1})
        return u[2], r[1]

    def mid(EI, L, F):   # fixed at both ends: middle movement, wall moment and wall force from the matrix
        h = L / 2
        kb = EI / h**3
        m = [[kb * x for x in r] for r in [[12, 6 * h, -12, 6 * h], [6 * h, 4 * h * h, -6 * h, 2 * h * h], [-12, -6 * h, 12, -6 * h], [6 * h, 2 * h * h, -6 * h, 4 * h * h]]]
        u, r = beam(6, [((0, 1, 2, 3), m), ((2, 3, 4, 5), m)], {2: -F}, {0, 1, 4, 5})
        return u[2], r[1], r[0]

    quiz(L3, q03c1d2e3=2e5 * 1e6 / 500**3, q03d2e3f4=tip(6e11, 2000, 450)[0], q03e3f4a5=tip(4e11, 1500, 400)[1], q03f4a5b6=mid(4e11, 800, 500)[1])
    m = mid(4e11, 600, 3200)   # the practice task
    near(m[0], -.009), near(m[1], 240000), near(m[2], 1600)
    has(L3, '$-0.009$ mm', '$240{,}000$ N mm', '1,600 N up')
    quiz(L4, q04a6b7c8=25000 * 5000 / 4000, q04b7c8d9=25000 - 31250, q04c8d9e0=30000 * 4000 / 6000, q04d9e0f1=12000 / 800)
    near(15000 * 2000 / 3000, 10000), near(10000 / 250, 40), near(5000 / 250, 20)
    quiz(L5, q05f5a6b7=25000, q05a6b7c8=20000 * (.6 * .5 - .8 * .25), q05b7c8d9=4500, q05c8d9e0=15 / 5000)
    U, R, N, S, _ = truss({1: (0, 0), 2: (3000, 0), 3: (1500, 2000)}, [(1, 3, 2e5, 625), (2, 3, 2e5, 625)], {3: (0, -64000)}, {(1, 0), (1, 1), (2, 0), (2, 1)})
    near(U[3][1], -1), near(N[0], -40000), near(R[1][1], 32000), near(R[1][0], 24000)
    quiz(L6, q06a6b7c8=400, q06b6c7d8=5, q06c7d8e9=-450, q06d8e9f0=600 / 4)
    quiz(L7, q07b6c7d8=13 - 12, q07c7d8e9=math.sqrt(25), q07d8e9f0=2 * math.pi / 5, q07e9f0a1=2 * math.cos(math.pi) + 4 * math.cos(2 * math.pi))
    print('all numbers agree')


# ------------------------------------------------------------------ pictures
def coil(s, x1, y1, x2, y2, color=INK, n=7, amp=9):
    """A spring from one point to another."""
    L = math.hypot(x2 - x1, y2 - y1)
    c, d = (x2 - x1) / L, (y2 - y1) / L
    e = 14
    pts = [(0, 0), (e, 0)] + [(e + (L - 2 * e) * (i + .5) / (2 * n), amp * (-1) ** i) for i in range(2 * n)] + [(L - e, 0), (L, 0)]
    s.path('M ' + ' L '.join(f'{x1 + c * a - d * b:.1f} {y1 + d * a + c * b:.1f}' for a, b in pts), color, 2.2)


def node(s, x, y, n, dy=-16, dx=0):
    s.circle(x, y, 7, INK)
    s.t(x + dx, y + dy, n, INK, 14)


def bar(s, x1, y1, x2, y2, color=BLUE, w=7, lab=None, off=20, size=14, dash=None):
    s.line(x1, y1, x2, y2, color, w, dash)
    if lab:
        a = math.atan2(y2 - y1, x2 - x1)
        s.t((x1 + x2) / 2 + off * math.sin(a), (y1 + y2) / 2 - off * math.cos(a) + 5, lab, color, size)


def row(name, title, ks, xs, fixed, loads, moves, reacts=(), w=620):
    """Springs in a row. xs: node positions; loads {node: text}; moves {node: text}."""
    s = Pic(w, 190, title)
    y = 85
    for i, k in enumerate(ks):
        coil(s, xs[i], y, xs[i + 1], y, BLUE if i % 2 == 0 else GREEN)
        s.t((xs[i] + xs[i + 1]) / 2, y + 36, k, BLUE if i % 2 == 0 else GREEN)
    for i in fixed:
        s.wall(xs[i], y - 40, y + 40, left=i == 0)
    for i, x in enumerate(xs):
        node(s, x, y, i + 1, dx=0 if i not in fixed else (14 if i == 0 else -14))
    for i, t in loads.items():
        s.arr(xs[i], y - 38 if i < len(xs) - 1 else y, 0, 52, t)
    for i, t in moves.items():
        s.t(xs[i], 160, t, ORANGE)
    for i, t in reacts:
        s.t(xs[i] + (6 if i == 0 else -6), 160, t, RED, anchor='start' if i == 0 else 'end')
    s.save(name, OUT)


def lesson1():
    row('fem-terms.svg', 'Two springs in a row: elements, nodes, support and load', ['element 1', 'element 2'], [70, 270, 470], {0}, {2: 'F'},
        {0: 'support', 1: 'node', 2: 'node'})
    s = Pic(620, 230, 'The stretch of a spring is the difference between its two end movements')
    coil(s, 90, 60, 330, 60, GREY), node(s, 90, 60, '1'), node(s, 330, 60, '2')
    s.t(560, 65, 'before', GREY)
    coil(s, 150, 160, 480, 160, BLUE), node(s, 150, 160, '1', -14), node(s, 480, 160, '2', -14)
    s.t(560, 165, 'after')
    for x, x2, t in ((90, 150, '2 mm'), (330, 480, '5 mm')):
        s.line(x, 70, x, 200, GREY, 1.2, '4 4')
        s.dim(x, 195, x2, 195, t, 18, ORANGE)
    s.save('fem-stretch.svg', OUT)
    s = Pic(620, 160, 'One spring element with its two node forces and two node movements')
    coil(s, 190, 80, 430, 80, BLUE)
    node(s, 190, 80, '1', 26), node(s, 430, 80, '2', 26)
    s.arr(110, 80, 0, 70), s.t(90, 85, 'f₁', RED), s.arr(440, 80, 0, 70, 'f₂')
    s.arr(190, 42, 0, 46, 'u₁', ORANGE), s.arr(430, 42, 0, 46, 'u₂', ORANGE), s.t(310, 125, 'k', BLUE)
    s.save('fem-spring-element.svg', OUT)
    s = Pic(560, 330, 'Two element squares placed in the big matrix, overlapping at row 2, column 2')
    x0, y0, c = 130, 50, 85
    s.rect(x0, y0, 2 * c, 2 * c, BLUE, BLUE, 2.5, .15), s.rect(x0 + c, y0 + c, 2 * c, 2 * c, GREEN, GREEN, 2.5, .15)
    V = [['300', '−300', '0'], ['−300', '300 + 200', '−200'], ['0', '−200', '200']]
    for i in range(3):
        s.t(x0 + c * i + c / 2, y0 - 14, f'u{"₁₂₃"[i]}', ORANGE), s.t(x0 - 24, y0 + c * i + c / 2 + 5, f'row {i + 1}', GREY, 13)
        for j in range(3):
            s.rect(x0 + c * j, y0 + c * i, c, c, 'none', GREY, .8)
            s.t(x0 + c * j + c / 2, y0 + c * i + c / 2 + (5 if i * j != 1 else -4), V[i][j], INK, 14)
    s.t(x0 + 1.5 * c, y0 + 1.5 * c + 18, '= 500', RED, 15)
    s.t(x0 + 3 * c + 20, y0 + 45, 'spring 1', BLUE, anchor='start'), s.t(x0 + 3 * c + 20, y0 + 215, 'spring 2', GREEN, anchor='start')
    s.save('fem-assembly.svg', OUT)
    flowchart([('1. Divide into elements', 'fixed'), ('2. Element stiffness matrices', 'prog'), ('3. Assemble: add at shared nodes', 'prog'), ('4. Write K u = F', 'prog'),
               ('5. Put in the supports', 'prog'), ('6. Solve for the movements u', 'prog'), ('7. Go back: forces and reactions', 'data'), ('8. Check: loads + reactions = 0', 'data')],
              'fem-steps.svg', 'The eight steps of a finite element analysis', OUT)
    row('fem-ex1.svg', 'Two springs from a wall pulled with 600 N', ['300 N/mm', '200 N/mm'], [70, 270, 470], {0}, {2: '600 N'}, {1: '2 mm', 2: '5 mm'}, [(0, 'R = −600 N')])
    row('fem-turn1.svg', 'Two softer springs from a wall pulled with 200 N', ['100 N/mm', '50 N/mm'], [70, 270, 470], {0}, {2: '200 N'}, {1: '? mm', 2: '? mm'})
    row('fem-ex2.svg', 'A load on a node between two walls', ['100 N/mm', '150 N/mm'], [70, 310, 550], {0, 2}, {1: '500 N'}, {1: '2 mm'}, [(0, '−200 N'), (2, '−300 N')])
    row('fem-ex3.svg', 'Three springs between two walls with two loads', ['200 N/mm', '100 N/mm', '100 N/mm'], [60, 230, 400, 570], {0, 3}, {1: '100 N', 2: '300 N'}, {1: '1 mm', 2: '2 mm'})
    s = Pic(620, 230, 'A curve followed by two straight pieces and by eight')
    for x0, n in ((30, 2), (330, 8)):
        f = lambda t, x0=x0: (x0 + 260 * t, 170 - 130 * math.sin(math.pi * t) ** 1.4 * (0.55 + 0.9 * t) / 1.15)  # noqa: E731
        s.path('M ' + ' L '.join('%.1f %.1f' % f(k / 80) for k in range(81)), GREY, 5)
        p = [f(k / n) for k in range(n + 1)]
        s.path('M ' + ' L '.join('%.1f %.1f' % q for q in p), RED, 2.2)
        for q in p:
            s.circle(*q, 4, RED)
        s.t(x0 + 130, 210, f'{n} pieces')
    s.save('fem-mesh.svg', OUT)


def lesson2():
    s = Pic(560, 290, 'A truss element with four movements')
    bar(s, 110, 220, 390, 90)
    for x, y, n in ((110, 220, '1'), (390, 90, '2')):
        node(s, x, y, n, 26)
        s.arr(x, y, 0, 60, 'u' + '₁₂'[int(n) - 1], ORANGE), s.arr(x, y, 90, 55, 'v' + '₁₂'[int(n) - 1], GREEN)
    s.save('fem-truss-element.svg', OUT)
    s = Pic(600, 190, 'A bar pulled along its length gets longer by delta')
    s.wall(60, 50, 130)
    s.rect(60, 70, 360, 40, SKY, INK, 2), s.rect(420, 70, 40, 40, ORANGE, ORANGE, 1.5, .25)
    s.arr(462, 90, 0, 70, 'F'), s.dim(60, 145, 420, 145, 'L', 18), s.dim(420, 145, 460, 145, 'δ', 18, ORANGE)
    s.t(240, 95, 'E, cut area A', BLUE)
    s.save('fem-bar-stiffness.svg', OUT)
    s = Pic(600, 330, 'The part of each movement that lies along the bar')
    x, y, th = 250, 200, math.radians(35)
    c, d = math.cos(th), math.sin(th)
    bar(s, x - 210 * c, y + 210 * d, x, y), s.line(x, y, x + 260 * c, y - 260 * d, GREY, 1.3, '5 5')
    s.line(x - 210 * c, y + 210 * d, x - 210 * c + 90, y + 210 * d, GREY, 1.3), s.arc(x - 210 * c, y + 210 * d, 55, 0, 35, GREY, lab='θ')
    u, v = 150, 120
    s.arr(x, y, 0, u, 'u', ORANGE), s.arr(x, y, 90, v, 'v', GREEN)
    for (px, py), (qx, qy) in (((x + u, y), (x + u * c * c, y - u * c * d)), ((x, y - v), (x + v * d * c, y - v * d * d))):
        s.line(px, py, qx, qy, GREY, 1.3, '4 3')
    for n, col, off, lab in ((u * c, ORANGE, 9, 'c·u'), (v * d, GREEN, -9, 's·v')):
        s.line(x + off * d, y + off * c, x + n * c + off * d, y - n * d + off * c, col, 4)
    s.t(x + 66, y - 20 + 5, 'c·u', ORANGE), s.t(x + 22, y - 48, 's·v', GREEN)
    node(s, x, y, '', 0)
    s.save('fem-along.svg', OUT)
    s = Pic(560, 330, 'The matrix of a sloping bar as four blocks')
    x0, y0, w = 130, 50, 65
    T = ['c²', 'cs', 'cs', 's²']
    for bi in range(2):
        for bj in range(2):
            col = BLUE if bi == bj else RED
            s.rect(x0 + 2 * w * bj, y0 + 2 * w * bi, 2 * w, 2 * w, col, INK, 2, .13)
            for q in range(4):
                s.t(x0 + 2 * w * bj + w * (q % 2) + w / 2, y0 + 2 * w * bi + w * (q // 2) + w / 2 + 5, ('' if bi == bj else '−') + T[q], col, 16)
    for i, n in enumerate(('u₁', 'v₁', 'u₂', 'v₂')):
        s.t(x0 + w * i + w / 2, y0 - 14, n, ORANGE), s.t(x0 - 20, y0 + w * i + w / 2 + 5, n, ORANGE)
    s.t(x0 - 70, y0 + 2 * w + 6, 'k ×', INK, 18), s.t(x0 + 4 * w + 18, y0 + w, 'plus', BLUE, anchor='start'), s.t(x0 + 4 * w + 18, y0 + 3 * w, 'plus on the', BLUE, anchor='start')
    s.t(x0 + 4 * w + 18, y0 + 3 * w + 18, 'diagonal', BLUE, anchor='start')
    s.save('fem-blocks.svg', OUT)
    for name, X, Y, lab, cs in (('fem-truss-ex1.svg', 600, 800, 'L = 1000 mm', ('c = 0.6', 's = 0.8')), ('fem-truss-turn.svg', 2000, 1500, 'L = ?', ('k = ?', ''))):
        s = Pic(480, 320, f'A bar from (0, 0) to ({X}, {Y}) mm')
        f = 220 / max(X, Y)
        a, b, p, q = 110, 270, 110 + X * f, 270 - Y * f
        s.line(a, b, p, b, GREY, 1.3, '5 4'), s.line(p, b, p, q, GREY, 1.3, '5 4')
        bar(s, a, b, p, q), node(s, a, b, '1 (0, 0)', 26), node(s, p, q, f'2 ({X}, {Y})', -16)
        s.t((a + p) / 2 + 12, b + 24, f'{X} mm', GREY), s.t(p + 10, (b + q) / 2, f'{Y} mm', GREY, anchor='start')
        s.t((a + p) / 2 - 14, (b + q) / 2 - 12, lab, BLUE, anchor='end')
        s.t(p + 85, q + 40, cs[0], ORANGE, anchor='start'), s.t(p + 85, q + 62, cs[1], ORANGE, anchor='start')
        s.save(name, OUT)
    s = Pic(620, 355, 'The wall bracket and its load')
    bracket(s), s.t(230, 283, 'bar 1: A = 400 mm²', BLUE), s.t(265, 130, 'bar 2: A = 625 mm²', GREEN, anchor='start')
    s.dim(90, 318, 345, 318, '2000 mm to node 3', 18), s.dim(66, 255, 66, 30, '1500', -8, GREY)
    s.save('fem-bracket.svg', OUT)
    s = Pic(660, 355, 'The bracket before and after loading, movement drawn 300 times too big')
    f = .15
    x3, y3 = 390 - .4 * 300 * f, 255 + 1.2 * 300 * f
    s.wall(90, 15, 310)
    s.line(90, 255, 390, 255, GREY, 2, '6 5'), s.line(90, 30, 390, 255, GREY, 2, '6 5')
    bar(s, 90, 255, x3, y3, RED), bar(s, 90, 30, x3, y3, GREEN)
    s.t(190, 318, '−16,000 N (squashed)', RED), s.t(265, 130, '20,000 N (stretched)', GREEN, anchor='start')
    node(s, 90, 255, '1', -14, 14), node(s, 90, 30, '2', 0, 20), node(s, x3, y3, '3', 26)
    s.circle(390, 255, 5, GREY)
    s.t(405, 255, 'before', GREY, anchor='start'), s.t(x3 + 20, y3 + 2, '0.4 mm left, 1.2 mm down', ORANGE, 13, 'start')
    s.save('fem-bracket-moved.svg', OUT)
    hanger('fem-three-bars.svg', 'Three bars holding one load', ('10,000 N', '20,000 N', '10,000 N'), ('', '', '', '4'))
    s = Pic(660, 220, 'What a truss element cannot show: bending, buckling and big movements')
    s.path('M 30 90 Q 110 150 190 90', BLUE, 7), s.arr(110, 45, 270, 60), s.t(110, 195, 'bending')
    s.path('M 250 110 Q 330 50 410 110', BLUE, 7), s.arr(215, 110, 0, 32), s.arr(445, 110, 180, 32), s.t(330, 195, 'buckling')
    s.line(490, 150, 640, 150, GREY, 3, '6 5'), s.line(490, 150, 596, 44, BLUE, 7), s.arc(490, 150, 70, 4, 41, ORANGE, head=True), s.t(565, 195, 'big movement')
    s.save('fem-limits.svg', OUT)


def bracket(s, load='12,000 N', up=0):
    """Drawn to one scale: 0.15 px for each mm. up: extra room above node 2."""
    s.wall(90, 15 + up, 295 + up)
    bar(s, 90, 255 + up, 390, 255 + up, BLUE), bar(s, 90, 30 + up, 390, 255 + up, GREEN)
    node(s, 90, 255 + up, '1', -14, 14), node(s, 90, 30 + up, '2', -8, 18), node(s, 390, 255 + up, '3', -16, 12)
    if load:
        s.arr(390, 262 + up, 270, 48, load)


def hanger(name, title, forces, names):
    s = Pic(560, 370, title)
    f = .13
    pts = [(280 - 1200 * f, 60), (280, 60), (280 + 1200 * f, 60), (280, 60 + 1600 * f)]
    s.line(80, 60, 480, 60, INK, 2.5)
    for k in range(28):
        s.line(80 + 14 * k + 10, 60, 80 + 14 * k + 20, 51, GREY, 1)
    for p, col in zip(pts[:3], (BLUE, GREEN, BLUE)):
        bar(s, *p, *pts[3], col)
    for (x, y), n in zip(pts, names):
        s.circle(x, y, 7, INK)
        s.t(x + (-20 if x < 200 else 20), y + (22 if y < 100 else 6), n)
    s.t(180, 180, forces[0], BLUE, anchor='end'), s.t(290, 130, forces[1], GREEN, anchor='start'), s.t(380, 180, forces[2], BLUE, anchor='start')
    s.arr(280, 275, 270, 55, '36,000 N')
    s.save(name, OUT)


def box(s, x, y, w, h, head, lines, fill, size=13):
    s.rect(x, y, w, h, fill, INK, 1.6)
    s.t(x + w / 2, y + 22, head, INK, 14.5)
    for i, t in enumerate(lines):
        s.text(x + w / 2, y + 42 + 17 * i, t, size=size)


def lesson9():
    s = Pic(660, 150, 'Pre-processor, solver, post-processor')
    for x, h, t, c in ((15, 'Pre-processor', ('you draw the part', 'and make the mesh'), WOOD), (245, 'NASTRAN', ('the solver:', 'does the sums'), SKY), (475, 'Post-processor', ('draws the results', 'in colour'), '#d1fae5')):
        box(s, x, 35, 165, 80, h, t, c)
    s.arr(182, 75, 0, 58, None, INK), s.arr(412, 75, 0, 58, None, INK), s.t(211, 62, '.bdf', RED), s.t(441, 62, '.f06', RED)
    s.save('fem-nas-flow.svg', OUT)
    s = Pic(560, 330, 'The three parts of a deck')
    for y, h, t, c, e in ((15, 'Executive control', ('SOL 101: what kind of problem',), WOOD, 'CEND'), (115, 'Case control', ('which loads and supports,', 'which results to print'), SKY, 'BEGIN BULK'),
                          (215, 'Bulk data', ('GRID, CROD, PROD, MAT1,', 'SPC1, FORCE'), '#d1fae5', 'ENDDATA')):
        box(s, 40, y, 300, 85, h, t, c)
        s.t(360, y + 78, '← ' + e, RED, anchor='start')
    s.save('fem-nas-deck.svg', OUT)
    s = Pic(640, 320, 'How the cards name each other')
    for x, y, h, t, c in ((250, 20, 'case control', 'SPC = 1, LOAD = 2', WOOD), (20, 125, 'SPC1', 'held nodes', SKY), (250, 125, 'GRID', 'nodes', '#d1fae5'), (480, 125, 'FORCE', 'loaded node', SKY),
                          (20, 235, 'MAT1', 'material', SKY), (250, 235, 'CROD', 'bars', '#d1fae5')):
        box(s, x, y, 140, 58, h, (t,), c)
    arrow(s, 250, 60, 110, 122, INK, 2), arrow(s, 390, 60, 530, 122, INK, 2)
    arrow(s, 162, 154, 247, 154, INK, 2), arrow(s, 478, 154, 393, 154, INK, 2), arrow(s, 320, 233, 320, 186, INK, 2)
    box(s, 480, 235, 140, 58, 'PROD', ('area',), SKY), arrow(s, 392, 264, 477, 264, INK, 2)
    s.path('M 550 295 Q 550 312 520 312 L 120 312 Q 90 312 90 297', INK, 2), arrow(s, 90, 306, 90, 296, INK, 2)
    s.save('fem-nas-links.svg', OUT)
    s = Pic(560, 320, 'The six directions at a grid point')
    x, y = 260, 190
    for a, n, q, r in ((0, '1 slide', '4 turn', 'x'), (90, '2 slide', '5 turn', 'y'), (215, '3 slide', '6 turn', 'z')):
        px, py = s.arr(x, y, a, 130, None, BLUE)
        s.t(px + (32 if a == 0 else 0 if a == 90 else -14), py + (5 if a == 0 else -10 if a == 90 else 20), r, INK, 16)
        cx, cy = x + 85 * math.cos(math.radians(a)), y - 85 * math.sin(math.radians(a))
        s.arc(cx, cy, 17, 40, 320, ORANGE, 2.2, head=True)
        at = {0: (cx, cy - 30, cy + 40), 90: (cx + 62, cy - 12, cy + 10), 215: (cx - 58, cy - 12, cy + 8)}[a]
        s.t(at[0], at[1], n, BLUE), s.t(at[0], at[2], q, ORANGE)
    s.circle(x, y, 8, INK)
    s.save('fem-nas-six.svg', OUT)
    s = Pic(660, 345, 'The bracket with its cards')
    bracket(s, load='FORCE,2,3,,12000.0,…')
    s.t(230, 283, 'CROD,1,10,1,3', BLUE), s.t(265, 130, 'CROD,2,20,2,3', GREEN, anchor='start'), s.t(425, 250, 'GRID,3,,2000.0,…', INK, anchor='start')
    s.t(120, 245, 'GRID,1', INK, anchor='start'), s.t(122, 27, 'GRID,2', INK, anchor='start'), s.t(95, 326, 'wall: SPC1,1,123456,1,2', RED, anchor='start')
    s.save('fem-nas-bracket.svg', OUT)
    s = Pic(660, 400, 'The bracket with its results')
    bracket(s, up=60)
    s.arr(14, 315, 0, 66, None, ORANGE), s.t(40, 303, '16,000 N', ORANGE, 13)
    s.arr(80, 90, 180, 60, None, ORANGE), s.t(42, 112, '16,000 N', ORANGE, 13)
    s.arr(90, 80, 90, 50, None, ORANGE), s.t(102, 42, '12,000 N', ORANGE, 13, 'start')
    s.t(230, 343, '−40 MPa', RED), s.t(265, 190, '32 MPa', GREEN, anchor='start')
    s.t(425, 305, 'T1 = −0.4 mm', ORANGE, anchor='start'), s.t(425, 325, 'T2 = −1.2 mm', ORANGE, anchor='start')
    s.save('fem-nas-results.svg', OUT)
    hanger('fem-nas-three.svg', 'The three-bar hanger with node and bar numbers', ('bar 1', 'bar 2', 'bar 3'), '1234')
    s = Pic(640, 260, 'The same bracket with the right and the wrong E')
    for x0, e, d, t, col in ((40, 'E = 200000.0', 3, '1.2 mm down', GREEN), (360, 'E = 200.0', 95, '1200 mm down', RED)):
        s.wall(x0, 30, 170), s.line(x0, 130, x0 + 190, 130, GREY, 2, '5 5'), s.line(x0, 40, x0 + 190, 130, GREY, 2, '5 5')
        bar(s, x0, 130, x0 + 190 - d / 3, 130 + d, col, 5), bar(s, x0, 40, x0 + 190 - d / 3, 130 + d, col, 5)
        s.t(x0 + 110, 24, e, col), s.t(x0 + 95, 250, t, col)
    s.save('fem-nas-mistake.svg', OUT)


def lesson3():
    s = Pic(620, 230, 'A beam element: each node moves up or down and turns')
    s.line(110, 140, 490, 140, BLUE, 6)
    for x, n in ((110, '1'), (490, '2')):
        s.arr(x, 128, 90, 60, f'v{SUB[n]}', ORANGE)
        s.arc(x, 140, 34, -55, 55, GREEN, 2.4, head=True)
        s.t(x + 44, 124, f'θ{SUB[n]}', GREEN)
        node(s, x, 140, n, 28)
    s.dim(110, 190, 490, 190, 'L', 16)
    s.save('fem-beam-element.svg', OUT)

    s = Pic(600, 200, 'One beam: E, I and L')
    s.line(110, 110, 490, 110, BLUE, 6)
    node(s, 110, 110, '1', 26), node(s, 490, 110, '2', 26)
    s.dim(110, 155, 490, 155, 'L = 1000 mm', 16)
    s.t(300, 60, 'E = 200,000 MPa', BLUE)
    s.t(300, 84, 'I = 2,000,000 mm⁴', BLUE)
    s.save('fem-beam-matrix.svg', OUT)

    # the bent shapes are drawn from the true curves, stretched so that they can be seen
    def bent(f, x1, x2, y, big):
        s.path('M ' + ' L '.join(f'{x1 + (x2 - x1) * k / 60:.1f} {y + big * f(k / 60):.1f}' for k in range(61)), ORANGE, 3, dash='7 5')

    s = Pic(620, 270, 'Cantilever fixed at node 1, loaded at node 2')
    s.wall(100, 50, 170)
    s.line(100, 110, 480, 110, BLUE, 6)
    bent(lambda z: z * z * (3 - z) / 2, 100, 480, 110, 40)
    node(s, 100, 110, '1', -16, 16), node(s, 480, 110, '2')
    s.arr(480, 160, 270, 40, '960 N', RED)
    s.t(120, 60, 'fixed: v₁ = 0, θ₁ = 0', INK, 13, 'start')
    s.t(300, 172, 'bent shape, drawn much bigger', ORANGE, 13)
    s.dim(100, 238, 480, 238, '1000 mm', 14)
    s.save('fem-cantilever.svg', OUT)

    s = Pic(620, 270, 'Fixed-fixed beam, loaded at midspan node 2')
    s.wall(110, 50, 170), s.wall(510, 50, 170, left=False)
    s.line(110, 110, 510, 110, BLUE, 6)
    bent(lambda z: (lambda q: q * q * (3 - 4 * q) * 4)(min(z, 1 - z)), 110, 510, 110, 32)
    node(s, 110, 110, '1', -16, 16), node(s, 310, 110, '2'), node(s, 510, 110, '3', -16, -16)
    s.arr(310, 150, 270, 40, '768 N', RED)
    s.t(410, 172, 'bent shape, drawn much bigger', ORANGE, 13, 'middle')
    s.dim(110, 230, 310, 230, '500 mm', 14), s.dim(310, 230, 510, 230, '500 mm', 14)
    s.save('fem-fixed-fixed.svg', OUT)


SUB = {'1': '₁', '2': '₂'}


def lesson4():
    s = Pic(620, 290, 'A rigid bar pinned at A, held by a spring, loaded at the end')   # 0.1 px for each mm
    s.wall(110, 110, 190)
    s.line(110, 150, 510, 150, BLUE, 9)
    s.line(380, 30, 440, 30, INK, 2.5)
    coil(s, 410, 30, 410, 146, GREEN)
    s.t(428, 90, 'k = 400 N/mm', GREEN, 14, 'start')
    node(s, 110, 150, 'A', -16, 16)
    s.t(230, 134, 'rigid bar', BLUE)
    s.arr(510, 158, 270, 42, '12,000 N', RED)
    s.dim(110, 200, 410, 200, '3000 mm', 14)
    s.dim(110, 248, 510, 248, '4000 mm', 14)
    s.save('fem-rigid-bar.svg', OUT)

    s = Pic(620, 290, 'A rigid base on two springs, loaded off-centre')   # 0.1 px for each mm
    s.line(110, 110, 510, 110, BLUE, 9)
    for x, n in ((110, 'A'), (510, 'B')):
        coil(s, x, 114, x, 200, GREEN)
        s.ground(x - 40, x + 40, 200)
        node(s, x, 110, n, 5, -22 if n == 'A' else 22)
    s.t(128, 162, 'k = 400 N/mm', GREEN, 14, 'start'), s.t(492, 162, 'k = 400 N/mm', GREEN, 14, 'end')
    s.t(360, 94, 'rigid base', BLUE)
    s.arr(210, 50, 270, 52, None, RED)
    s.t(210, 40, '16,000 N', RED)
    s.dim(110, 78, 210, 78, '1000 mm', -14)
    s.dim(110, 240, 510, 240, '4000 mm', 14)
    s.save('fem-rigid-base.svg', OUT)


def lesson5():
    s = Pic(620, 290, 'Roof truss: two sloping bars hold a load at the apex')   # 0.09 px for each mm
    s.wall(130, 155, 245), s.wall(490, 155, 245, left=False)
    bar(s, 130, 200, 310, 65, BLUE, 7, 'bar 1'), bar(s, 310, 65, 490, 200, BLUE, 7, 'bar 2')
    node(s, 130, 200, '1', 26, 14), node(s, 490, 200, '2', 26, -14), node(s, 310, 65, '3')
    s.arr(310, 76, 270, 50, '28,800 N', RED)
    s.dim(130, 250, 490, 250, '4000 mm', 14)
    s.save('fem-roof-truss.svg', OUT)


def lesson6():
    s = Pic(620, 200, 'A wall, a spring, a mass, a spring and a mass in a row')
    s.wall(70, 50, 140)
    s.ground(70, 560, 140)
    coil(s, 70, 105, 210, 105, GREEN), coil(s, 290, 105, 430, 105, GREEN)
    s.block(250, 105, 80, 68, 'm₁ = 2 kg'), s.block(470, 105, 80, 68, 'm₂ = 3 kg')
    s.t(140, 82, 'k₁ = 600 N/m', GREEN), s.t(360, 82, 'k₂ = 300 N/m', GREEN)
    s.arr(230, 52, 0, 40, 'x₁', ORANGE), s.arr(450, 52, 0, 40, 'x₂', ORANGE)
    s.save('fem-two-masses.svg', OUT)


def lesson7():
    s = Pic(640, 230, 'Two mode shapes: in phase and out of phase')
    for x0, head, note, m in ((40, 'Mode 1: (1, 1)', 'together, in phase', (1, 1)), (350, 'Mode 2: (1, −1)', 'against each other, out of phase', (1, -1))):
        s.t(x0 + 125, 28, head, INK, 15)
        s.line(x0, 120, x0 + 250, 120, GREY, 1.5, '5 5')
        for k, d in enumerate(m):
            x, y = x0 + 70 + 110 * k, 120 + 45 * d
            s.ball(x, y, 17, str(k + 1), SKY)
            s.arr(x, 120, -90 * d, 24, None, ORANGE)
        s.t(x0 + 125, 212, note, INK, 13)
    s.save('fem-mode-shapes.svg', OUT)

    s = Pic(640, 250, 'The masses at the start and at t = pi/3 s; down is plus')   # 10 px for each mm
    for x0, head, u in ((40, 'Start, t = 0', (6, 0)), (350, 't = π/3 s', RESP)):
        s.t(x0 + 125, 28, head, INK, 15)
        s.line(x0, 120, x0 + 250, 120, GREY, 1.5, '5 5')
        for k, d in enumerate(u):
            x, y = x0 + 70 + 110 * k, 120 + 10 * d
            s.ball(x, y, 15, str(k + 1), SKY)
            s.t(x + 22, y + (-12 if abs(d) < .5 else 5), f'{d:.0f} mm'.replace('-', '−').replace('−0', '0'), RED if abs(d) > .5 else INK, 14, 'start')
    s.t(320, 232, 'down is plus; the dashed line is the rest position', GREY, 13)
    s.save('fem-response.svg', OUT)


# u at t = pi/3 for a start of (6, 0) mm: 3 mm of each mode
RESP = [3 * math.cos(2 * math.pi / 3) + d * 3 * math.cos(4 * math.pi / 3) for d in (1, -1)]


if __name__ == '__main__':
    check()
    lesson1(), lesson2(), lesson3(), lesson4(), lesson5(), lesson6(), lesson7(), lesson9()
    used = set(re.findall(r'images/(fem-[\w-]+\.svg)', L1 + L2 + L3 + L4 + L5 + L6 + L7 + L9))
    made = {f for f in os.listdir(OUT) if f.startswith('fem-')}
    assert used == made, used ^ made
