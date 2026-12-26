"""Check the three SSG 526 mock exams (Mechanics of the Continua), then draw their pictures.

    python3 scripts/diagrams/ssg526_mocks.py

Run from the vault root. Papers: old-unilag-systems-engineering/500l/ssg-526-mock-exam-1.md to -3.md. Every tensor answer is
worked out again here with whole matrices. Output: continuum-mechanics/images/ssg526-*.svg.
"""
from math import cos, isclose, pi, sqrt

from mock_kit import BLUE, GREEN, GREY, INK, ORANGE, RED, SAND, SKY, WOOD, Paper, Pic, arrow, axes, drawn

OUT = 'continuum-mechanics/images'
R3 = range(3)


# ------------------------------------------------------------------ small matrices as lists
def near(a, b, tol=1e-4):
    if isinstance(a, (list, tuple)):
        return len(a) == len(b) and all(near(x, y, tol) for x, y in zip(a, b))
    return isclose(a, b, abs_tol=tol)


def T(A):
    return [list(r) for r in zip(*A)]


def dot(a, b):
    return sum(x * y for x, y in zip(a, b))


def mul(A, B):
    return [dot(r, B) for r in A] if not isinstance(B[0], list) else [[dot(r, c) for c in T(B)] for r in A]


def half(A, sign):
    return [[(A[i][j] + sign * A[j][i]) / 2 for j in range(len(A))] for i in range(len(A))]


def det(A):
    return A[0][0] if len(A) == 1 else sum((-1) ** j * A[0][j] * det([r[:j] + r[j + 1:] for r in A[1:]]) for j in range(len(A)))


def eig(A):
    m, r = (A[0][0] + A[1][1]) / 2, sqrt(((A[0][0] - A[1][1]) / 2) ** 2 + A[0][1] ** 2)
    return [m - r, m + r]


def eps(i, j, k):
    return (i - j) * (j - k) * (k - i) / 2


def slope(f, x, h=1e-6):
    """Matrix of slopes df_i/dx_j."""
    cols = []
    for j in range(len(x)):
        up, dn = f([v + h * (i == j) for i, v in enumerate(x)]), f([v - h * (i == j) for i, v in enumerate(x)])
        cols.append([(u - d) / (2 * h) for u, d in zip(up, dn)])
    return T(cols)


def trace(A):
    return sum(A[i][i] for i in range(len(A)))


def check():
    m1, m2, m3 = P = [Paper(f'old-unilag-systems-engineering/500l/ssg-526-mock-exam-{n}.md') for n in (1, 2, 3)]
    # mock 1
    assert mul([[2, 1], [3, 4]], [5, 2]) == [12, 23] and eps(1, 0, 2) == -1 and eps(0, 1, 2) == 1 and eps(0, 0, 1) == 0
    m1.has('1b', 12, 23)
    c, s = cos(pi / 6), .5
    Q = [[c, s], [-s, c]]
    assert near(mul(mul(Q, [[80, 0], [0, 0]]), T(Q)), [[60, -34.641], [-34.641, 20]], 1e-3)
    m1.has('2a', '60.0', -34.6)
    A = [[4, 7], [1, 2]]
    assert half(A, 1) == [[4, 4], [4, 2]] and half(A, -1) == [[0, 3], [-3, 0]]
    m1.has('2c', 4, 3)
    path = lambda t: 25 + 3 * (7 + 4 * t) - 2 * t  # noqa: E731
    assert near(path(1) - path(0), 10)
    m1.has('3b', 10)
    F = slope(lambda X: [1.2 * X[0] + .5 * X[1], .9 * X[1], X[2]], [0, 0, 0])
    assert near(det(F), 1.08) and near(1350 / 1.08, 1250) and near(mul(F, [1, 1, 0])[:2], [1.7, .9])
    m1.has('4a', 1.08), m1.has('4b', '1250')
    n = [.8, .6]
    t = mul([[60, 20], [20, 30]], n)
    assert near(t, [60, 34]) and near(dot(t, n), 68.4) and near(sqrt(dot(t, t) - 68.4 ** 2), 8.8)
    m1.has('5a', 60, 34, 68.4, 8.8)
    d = [110, 50, -10]
    assert sum(d) / 3 == 50 and [x - 50 for x in d] == [60, 0, -60]
    m1.has('5b', 50, 60, 0, -60)
    assert near(trace(slope(lambda x: [3 * x[0], -x[1], -2 * x[2]], [1, 1, 1])), 0) and near(1000 * 9.81 * 12, 117720)
    m1.has('6b', -2), m1.has('6c', 117720, 118)
    # mock 2
    a, b = [1, 2, 3], [4, 0, 1]
    assert [sum(eps(i, j, k) * a[j] * b[k] for j in R3 for k in R3) for i in R3] == [2, 11, -8] and dot(a, [2, 11, -8]) == 0
    m2.has('1a', 2, 11, -8, 0)
    assert [[x * y for y in (3, -1)] for x in (1, 2)] == [[3, -1], [6, -2]] and sum(eps(i, j, k) ** 2 for i in R3 for j in R3 for k in R3) == 6
    for j, k, m, n in ((j, k, m, n) for j in R3 for k in R3 for m in R3 for n in R3):
        assert sum(eps(i, j, k) * eps(i, m, n) for i in R3) == (j == m) * (k == n) - (j == n) * (k == m)
    m2.has('1b', 1), m2.has('1c', 6)
    assert near(eig([[70, 24], [24, 50]]), [34, 86])
    m2.has('2a', 60, 26, 86, 34)
    L = slope(lambda x: [6 * x[1], 0], [0, .1])
    assert near(half(L, 1), [[0, 3], [3, 0]]) and near(half(L, -1), [[0, 3], [-3, 0]])
    m2.has('3a', 3), m2.has('3b', 5, 15)
    F = [[0, -.5], [2, 0]]
    assert mul(T(F), F) == [[4, 0], [0, .25]] and det(F) == 1 and mul([[0, -1], [1, 0]], [[2, 0], [0, .5]]) == F
    m2.has('4b', 4, .25, 2, .5, 1)
    m2.has('5b', 6000 // 20, 6000 // 16)
    G = slope(lambda x: [40 * x[0], -10 * x[1], -10 * x[1], 5 * x[1]], [1, 2])
    assert near([-(G[0][0] + G[1][1]), -(G[2][0] + G[3][1])], [-30, -5])
    m2.has('6a', -30, -5), m2.has('6b', 10, 4, 6)
    # mock 3
    Q = [[.8, .6], [-.6, .8]]
    assert near(mul(Q, T(Q)), [[1, 0], [0, 1]]) and near(mul(Q, [5, 10]), [10, 5])
    m3.has('1b', 10, 5)
    assert near(trace(slope(lambda x: [x[0] ** 2, x[0] * x[1], 3 * x[2]], [2, 1, 0])), 9)
    m3.has('1c', 9)
    assert near(eig([[5, 2], [2, 2]]), [1, 6])
    m3.has('2a', 7, 6, '6or1')
    assert [3 ** k for k in (0, 1, 2, 4)] == [1, 3, 9, 81]
    x = lambda X, t: X * (1 + .5 * t)  # noqa: E731
    assert x(4, 2) == 8 and near((x(4, 2.001) - x(4, 1.999)) / .002, 2)
    m3.has('3b', 2)
    H = slope(lambda x: [.002 * x[0] + .004 * x[1], .001 * x[0] - .003 * x[1]], [0, 0])
    assert near(half(H, 1), [[.002, .0025], [.0025, -.003]], 1e-9)
    m3.has('4a', .002, -.003, .0025)
    L = slope(lambda x: [-2 * x[1], 2 * x[0]], [1, 1])
    assert near(L[1][0] - L[0][1], 4) and near(half(L, 1), [[0, 0], [0, 0]])
    m3.has('4b', 4, 2, 0)
    assert near([det(m) for m in ([[1.5, 0], [0, .8]], [[1, 0], [0, -1]], [[1, 2], [.5, 1]])], [1.2, -1, 0])
    d = [-20, -50, -80]
    assert -sum(d) / 3 == 50 and [v + 50 for v in d] == [30, 0, -30]
    m3.has('5b', 50, 30, 0, -30), m3.has('5c', 70, 90)
    g = 3 / .002
    w = 2 * (.2 * g) * (g / 2)
    assert near([g, .2 * g, w, w / 1.6e6], [1500, 300, 450000, .28125])
    m3.has('6a', 1500, 300, 450000, .28)
    return P


def man(s, x, y, col=INK):
    s.circle(x, y - 34, 8, col), s.line(x, y - 26, x, y - 8, col, 3)
    s.line(x, y - 8, x - 7, y + 6, col, 3), s.line(x, y - 8, x + 7, y + 6, col, 3), s.line(x - 9, y - 18, x + 9, y - 18, col, 3)


def draw():
    s = Pic(680, 270, 'Two ways to watch a river')
    s.rect(20, 150, 640, 70, SKY)
    for y in (168, 208):
        for x in (60, 480, 575):
            arrow(s, x, y, x + 45, y, BLUE, 1.8)
    for x, o in ((120, 1), (290, 0)):
        c = ORANGE if o else GREY
        s.add(f'<path d="M{x - 38},176 Q{x},204 {x + 38},176 Z" fill="{WOOD if o else "none"}" stroke="{c}" stroke-width="2"/>'), man(s, x, 172, INK if o else GREY)
    arrow(s, 170, 158, 240, 158, ORANGE, 2.2)
    s.t(205, 60, 'Lagrangian: rides with', ORANGE), s.t(205, 80, 'the same water', ORANGE)
    s.rect(420, 112, 24, 118, SAND, INK), s.rect(370, 100, 124, 14, SAND, INK), man(s, 432, 92)
    s.line(432, 116, 432, 190, RED, 2, '5 4'), s.circle(432, 192, 5, RED)
    s.t(560, 60, 'Eulerian: stays at', RED), s.t(560, 80, 'one place', RED)
    s.t(340, 252, 'the water flows this way', BLUE)
    s.save('ssg526-m1-watch.svg', OUT)

    s = Pic(480, 330, 'What F does to the unit square')
    p = axes(s, 60, 274, 380, 240, (0, 1.9), (0, 1.2), (0, .5, 1, 1.5), (0, .5, 1), 'x1', 'x2')
    F = [[1.2, .5], [0, .9]]
    sq = [(0, 0), (1, 0), (1, 1), (0, 1)]
    new = [tuple(mul(F, list(q))) for q in sq]
    a = '<g opacity="0.75">'
    s.add(a), s.poly([p(*q) for q in sq], SKY, BLUE), s.poly([p(*q) for q in new], WOOD, RED), s.add('</g>')
    for (x, y), dx, dy, an in ((new[1], 14, -10, 'start'), (new[2], -6, -10, 'end'), (new[3], 10, 18, 'start')):
        q = p(x, y)
        s.circle(*q, 4.5, RED), s.t(q[0] + dx, q[1] + dy, f'({x:g}, {y:g})', RED, 14, an)
    q = p(0.03, 1.05)
    s.t(q[0] + 4, q[1], 'before', BLUE, 14, 'start')
    s.save('ssg526-m1-square.svg', OUT)

    s = Pic(470, 330, 'Traction on a cut')
    ox, oy, k = 150, 200, 2
    A, B = (ox - 72, oy + 96), (ox + 72, oy - 96)
    s.add(f'<path d="M{A[0]},{A[1]} L{B[0]},{B[1]} L18,{B[1]} L18,{A[1]} Z" fill="{SAND}"/>'), s.line(*A, *B, INK, 2.5)
    tip = lambda x, y: (ox + k * x, oy - k * y)  # noqa: E731
    e, q = tip(68.4 * .8, 68.4 * .6), tip(60, 34)
    arrow(s, ox, oy, *q, RED, 3), arrow(s, ox, oy, *e, GREEN, 2.6), arrow(s, *e, *q, BLUE, 2.6)
    s.t(e[0] + 2, e[1] - 10, 'normal part 68.4', GREEN, 14, 'start'), s.t(q[0] + 14, q[1] + 18, 'traction (60, 34)', RED, 14, 'start'), s.t(q[0] + 14, q[1] - 4, 'shear 8.8', BLUE, 14, 'start')
    s.t(62, 190, 'the body'), s.t(A[0] + 14, A[1] + 4, 'the cut', INK, 14, 'start')
    s.save('ssg526-m1-traction.svg', OUT)

    s = Pic(500, 380, "Mohr's circle for 70, 50 and 24")
    p = axes(s, 60, 334, 400, 300, (20, 100), (-30, 30), (20, 34, 60, 86, 100), (-24, 0, 24), 'normal stress (MPa)', 'shear stress (MPa)')
    c, r = p(60, 0), p(86, 0)[0] - p(60, 0)[0]
    s.line(*p(20, 0), *p(100, 0), INK, 1.5), s.circle(*c, r, 'none', BLUE), s.line(*p(70, 24), *p(50, -24), GREY, 1.8, '5 4')
    for x, y, t, dx, dy, an, col in ((70, 24, '(70, 24)', 8, -8, 'start', RED), (50, -24, '(50, −24)', -8, 20, 'end', RED), (60, 0, 'centre 60', 10, 18, 'start', INK), (86, 0, '86', 8, -8, 'start', GREEN), (34, 0, '34', -8, -8, 'end', GREEN)):
        q = p(x, y)
        s.circle(*q, 4.5, col), s.t(q[0] + dx, q[1] + dy, t, col, 14, an)
    s.save('ssg526-m2-mohr.svg', OUT)

    s = Pic(640, 270, 'Stretch, then turn')
    for x, w, h, t in ((80, 80, 80, 'square'), (290, 160, 40, 'stretched'), (540, 40, 160, 'then turned')):
        s.rect(x - w / 2, 120 - h / 2, w, h, SKY, INK, 2), s.t(x, 240, t)
        q = {80: (x + w / 2, 120), 290: (x + w / 2, 120), 540: (x, 120 - h / 2)}[x]
        s.circle(*q, 6, RED)
    arrow(s, 135, 80, 200, 80, GREEN, 2.6), s.t(167, 66, 'U: stretch', GREEN), arrow(s, 395, 80, 500, 80, ORANGE, 2.6), s.t(445, 66, 'R: turn 90°', ORANGE)
    s.save('ssg526-m2-polar.svg', OUT)

    s = Pic(660, 260, 'Shear flow: stretching and spinning')
    s.rect(30, 30, 330, 16, GREY), s.rect(30, 206, 330, 16, GREY), s.rect(30, 46, 330, 160, SKY)
    for i in range(1, 6):
        arrow(s, 60, 206 - 28 * i, 60 + 24 * i, 206 - 28 * i, BLUE, 2.2)
    s.t(95, 246, 'speed grows with height', BLUE, 14, 'start')
    s.poly([(230, 170), (290, 170), (290, 110), (230, 110)], 'none', GREY, 1.6), s.poly([(230, 170), (290, 170), (325, 110), (265, 110)], WOOD, RED)
    s.rect(400, 50, 235, 60, '#d1fae5', INK), s.t(517, 75, 'D: the shape changes'), s.t(517, 97, '3 per second', GREEN)
    s.rect(400, 140, 235, 60, WOOD, INK), s.t(517, 165, 'W: it only turns'), s.t(517, 187, '3 per second', ORANGE)
    s.save('ssg526-m2-shear.svg', OUT)

    s = Pic(660, 250, 'A strip before and after')
    k, x0 = 45, 60
    for y, L, X, t in ((60, 6, 4, 'before: 0 to 6 cm'), (155, 12, 8, 'at t = 2 s: 0 to 12 cm')):
        s.rect(x0, y - 16, L * k, 32, WOOD, INK, 2), s.circle(x0 + X * k, y, 6, RED), s.t(x0 + X * k, y - 26, f'at {X} cm', RED, 14)
        for i in range(0, L + 1, 2):
            s.line(x0 + i * k, y + 16, x0 + i * k, y + 23, INK, 1.5), s.t(x0 + i * k, y + 38, str(i), GREY, 12)
        s.t(x0 + 5, y - 26, t, INK, 14, 'start')
    s.line(x0, 25, x0, 180, INK, 4)
    arrow(s, x0 + 4 * k, 222, x0 + 8 * k, 222, GREEN, 2.6), s.line(x0 + 4 * k, 200, x0 + 4 * k, 226, GREY, 1.3, '4 4'), s.line(x0 + 8 * k, 200, x0 + 8 * k, 226, GREY, 1.3, '4 4'), s.t(x0 + 6 * k, 242, 'displacement 4 cm', GREEN, 14)
    s.save('ssg526-m3-strip.svg', OUT)

    s = Pic(460, 330, 'Positive stresses on a small square')
    s.rect(130, 120, 140, 140, SKY, INK, 2.2)
    for a, t, x, y, col, an in (((272, 190, 350, 190), 'σ11', 358, 195, RED, 'start'), ((284, 235, 284, 145), 'σ21', 294, 150, BLUE, 'start'), ((200, 118, 200, 45), 'σ22', 200, 36, RED, 'middle'), ((155, 106, 245, 106), 'σ12', 262, 104, BLUE, 'middle')):
        arrow(s, *a, col, 2.8), s.t(x, y, t, col, 16, an)
    s.t(200, 195, 'material'), arrow(s, 50, 300, 110, 300, INK, 1.8), arrow(s, 50, 300, 50, 240, INK, 1.8), s.t(122, 305, 'x1'), s.t(50, 230, 'x2')
    s.save('ssg526-m3-element.svg', OUT)


if __name__ == '__main__':
    P = check()
    draw()
    drawn(P)
