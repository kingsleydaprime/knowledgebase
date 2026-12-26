"""Check the three SSG 533 mock exams (Computational Methods I, old UNILAG), then draw their pictures.

    python3 scripts/diagrams/ssg533_mocks.py

Run from the vault root. Papers: old-unilag-systems-engineering/500l/ssg-533-mock-exam-1.md to -3.md. The sums come from the
solvers in finite_element.py. Output: finite-element-method/images/s533-*.svg.
"""
import math

from finite_element import OUT, bar, beam, coil, fea, node, springs, truss
from mock_kit import BLUE, GREEN, GREY, INK, ORANGE, RED, SKY, Paper, Pic, drawn


def near(a, b, tol=1e-6):
    assert abs(a - b) <= tol * max(1, abs(b)), (a, b)


def same(a, b, tol=1e-6):
    assert len(a) == len(b), (a, b)
    for x, y in zip(a, b):
        near(x, y, tol)


def flex(kb, L):
    """The 4 x 4 matrix of a beam element."""
    return [[kb * v for v in r] for r in ((12, 6 * L, -12, 6 * L), (6 * L, 4 * L * L, -6 * L, 2 * L * L), (-12, -6 * L, 12, -6 * L), (6 * L, 2 * L * L, -6 * L, 4 * L * L))]


def base(loads, a, ka, kb, L=None):
    """A rigid part on springs at 0 and at a (ka None: a hinge at 0). Gives both forces, both sinkings and the tilt."""
    Fb = sum(W * b for W, b in loads) / a
    Fa = sum(W for W, _ in loads) - Fb
    da, db = Fa / ka if ka else 0, Fb / kb
    return Fa, Fb, da, db, (db - da) / a


def modes(m, K):
    """omega^2 and shape (1, r) for two masses; each pair is put back into K phi = omega^2 M phi."""
    (a, b), (c, d) = K
    p, q = a / m[0] + d / m[1], (a * d - b * c) / (m[0] * m[1])
    r = math.sqrt(p * p - 4 * q)
    out = []
    for w in ((p - r) / 2, (p + r) / 2):
        f = (1, (w * m[0] - a) / b)
        near(c * f[0] + d * f[1], w * m[1] * f[1])
        out.append((w, f[1]))
    return out


def chain(ks):
    """Stiffness matrix of masses in a row; ks[0] joins the first one to the wall. A last spring to a second wall may follow."""
    n = len(ks)
    return lambda free: [[(ks[i] + (ks[i + 1] if i + 1 < n else 0)) if i == j else -ks[max(i, j)] if abs(i - j) == 1 else 0 for j in range(free)] for i in range(free)]


def check():
    m1, m2, m3 = P = [Paper(f'old-unilag-systems-engineering/500l/ssg-533-mock-exam-{n}.md') for n in (1, 2, 3)]
    link = lambda a, b, k: ((a, b), [[k, -k], [-k, k]])  # noqa: E731
    # mock 1
    u, r = fea(3, [link(0, 1, 150), link(0, 1, 250), link(1, 2, 200)], {2: 800}, {0})
    same(u, (0, 2, 6)), near(r[0], -800), same((150 * u[1], 250 * u[1]), (300, 500))
    m1.has('1a', '600', '2 mm', '6 mm', '300', '500'), m1.has('1b', '400')
    U, R, N, S, els = truss({1: (0, 0), 2: (0, -2000), 3: (1500, 0)}, [(1, 3, 2e5, 225), (2, 3, 2e5, 625)], {3: (0, -16000)}, {(1, 0), (1, 1), (2, 0), (2, 1)})
    same(U[3], (.4, -.8)), same(N, (12000, -20000)), near(R[2][1], 16000), near(R[2][0], 12000)
    m1.has('2a', '30000', '50000', '48000', '24000', '32000', '2500'), m1.has('2b', '0.4', '-0.8', '12000', '-20000'), m1.has('2c', '16000', '12000')
    kb = 7e4 * 6e5 / 1e9
    u, r = beam(4, [((0, 1, 2, 3), flex(kb, 1000))], {2: -252}, {0, 1})
    near(kb, 42), same((12 * kb, 6000 * kb, 4e6 * kb), (504, 252000, 168e6)), same(u[2:], (-2, -.003)), near(r[0], 252), near(r[1], 252000)
    m1.has('3a', '42', '504', '252000', '168000000', '126', '-2 mm', '-0.003')
    k = flex(1, 1000)
    u, r = beam(6, [((0, 1, 2, 3), k), ((2, 3, 4, 5), k)], {2: -1000}, {0, 1, 4, 5})
    near(r[1], 250000), near(r[5], -250000), m1.has('3b', '250000')
    same(base([(9000, 1500)], 3000, 500, 250), (4500, 4500, 9, 18, .003)), same(base([(9000, 1000)], 3000, 500, 250), (6000, 3000, 12, 12, 0))
    m1.has('4a', '4500', '9 mm', '18', '0.003'), m1.has('4b', '12', '3000', '1000')
    assert chain((800, 400, 200))(2) == [[1200, -400], [-400, 600]]
    same((1200 / 4, 400 / 4, 400 / 2, 600 / 2), (300, 100, 200, 300))
    m1.has('5a', '1200', '-400', '600'), m1.has('5b', '300', '100', '200')
    (a, x), (b, y) = modes((2, 2), ((29, -21), (-21, 29)))
    same((a, x, b, y), (4, 1, 25, -1)), near(2 * 3.142 / 2, 3.14, .005), near(2 * 3.142 / 5, 1.26, .005)
    m1.has('6a', '441', '2 rad/s', '5 rad/s', '3.14', '1.26', '(1,1)', '(1,-1)'), m1.has('6c', '6 rad/s')
    # mock 2
    U, R, N, S, els = truss({1: (0, 1200), 2: (1600, 0)}, [(1, 2, 7e4, 400)], {}, {(n, d) for n in (1, 2) for d in (0, 1)})
    same([v for row in els[0][1] for v in row], (8960, -6720, -8960, 6720, -6720, 5040, 6720, -5040, -8960, 6720, 8960, -6720, 6720, -5040, -6720, 5040))
    m2.has('1a', '2000', '14000', '8960', '-6720', '5040')
    near(14000 * (.8 * .5 - .6 * -.5), 9800), near(9800 / 400, 24.5), m2.has('1b', '9800', '24.5')
    U, R, N, S, els = truss({1: (0, 0), 2: (1800, 0), 3: (900, 1200)}, [(1, 3, 2e5, 300), (2, 3, 2e5, 300)], {3: (14400, -25600)}, {(1, 0), (1, 1), (2, 0), (2, 1)})
    same(U[3], (.5, -.5)), same(N, (-4000, -28000)), near(els[0][1][0][0], 14400), near(els[0][1][0][1], 19200), near(els[0][1][1][1], 25600)
    m2.has('2a', '1500', '40000', '14400', '19200', '25600', '28800', '51200'), m2.has('2b', '0.5', '-0.5', '-4000', '-28000')
    k = flex(300, 1000)
    u, r = beam(6, [((0, 1, 2, 3), k), ((2, 3, 4, 5), k)], {2: -3600}, {0, 1, 4, 5})
    same((u[2], u[3], r[0], r[1], r[4]), (-.5, 0, 1800, 900000, 1800)), near(3600 * 2000 / 8, 900000)
    m2.has('3a', '300', '7200', '-0.5', '1800', '900000')
    same((2 * 1.5, 8 * 1.5, 1.5 / 2), (3, 12, .75)), m2.has('3b', '3 mm', '12', '0.75')
    F = base([(600, 2000)], 500, None, 800)
    same((F[0], F[1], F[3], F[4] * 3000), (-1800, 2400, 3, 18))
    G = base([(600, 2000)], 1000, None, 800)
    same((G[1], G[3], G[4] * 3000), (1200, 1.5, 4.5)), near(18 / 4.5, 4)
    m2.has('4a', '2400', '-1800', '3 mm', '18'), m2.has('4b', '1800'), m2.has('4c', '1200', '1.5', '4.5')
    assert chain((900000, 600000, 300000))(3) == [[1500000, -600000, 0], [-600000, 900000, -300000], [0, -300000, 300000]]
    assert chain((500, 200))(2) == [[700, -200], [-200, 200]]
    m2.has('5a', '1500000', '900000', '-600000', '-300000'), m2.has('5b', '500')
    move = lambda q, s: q[0] * math.cos(math.pi / 3) + s * q[1] * math.cos(math.pi)  # noqa: E731
    same((3 + 2, 3 - 2, move((3, 2), 1), move((3, 2), -1)), (5, 1, -.5, 3.5))
    m2.has('6a', '3 mm', '2 mm', '-0.5', '3.5')
    near(math.sqrt(2000 / 5), 20), near(2 * 3.142 / 20, .314, .0005), m2.has('6b', '20', '0.314')
    # mock 3
    u, r = fea(3, [link(0, 1, 100), link(1, 2, 100), link(0, 2, 50)], {2: 400}, {0})
    same(u, (0, 2, 4)), near(r[0], -400), m3.has('1a', '200', '150', '2 mm', '4 mm', '400')
    U, R, N, S, els = truss({1: (0, 0), 2: (3200, 0), 3: (1600, 1200)}, [(1, 2, 2e5, 192), (1, 3, 2e5, 250), (2, 3, 2e5, 250)], {3: (0, -10800)}, {(1, 0), (1, 1), (2, 1)})
    same((U[2][0], *U[3]), (.6, .3, -1)), same(N, (7200, -9000, -9000)), near(R[1][0], 0), near(R[1][1], 5400)
    K = [[0.] * 6 for _ in range(6)]
    for d, k in els:
        for i, a in enumerate(d):
            for j, b in enumerate(d):
                K[a][b] += k[i][j]
    same([K[i][j] for i in (2, 4, 5) for j in (2, 4, 5)], (28000, -16000, 12000, -16000, 32000, 0, 12000, 0, 18000))
    m3.has('2a', '12000', '25000', '16000', '9000', '28000', '32000', '18000'), m3.has('2b', '-1 mm', '0.6 mm', '0.3 mm', '20000', '10800'), m3.has('2c', '7200')
    kb = 2e5 * 640000 / 400 ** 3
    same((kb, 12 * kb, 2400 * kb, 640000 * kb, 320000 * kb), (2000, 24000, 4.8e6, 1.28e9, 6.4e8))
    m3.has('3a', '2000', '24000', '4800000', '1280000000', '640000000')
    u, r = beam(4, [((0, 1, 2, 3), flex(500, 1000))], {3: 1e6}, {0, 1})
    same(u[2:], (1, .002)), near(r[0], 0), near(r[1], -1e6), m3.has('3b', '1 mm', '0.002', '0 N')
    assert [flex(500, 1000)[i][j] for i in (2, 3) for j in (2, 3)] == [6000, -3e6, -3e6, 2e9]
    F = base([(6000, 600), (3000, 2000)], 2400, 250, 400)
    same(F[:4], (5000, 4000, 20, 10)), near(F[4], -.0042, .00005), near(20 + F[4] * 600, 17.5)
    m3.has('4a', '4000', '5000', '20', '10', '0.0042'), m3.has('4b', '17.5')
    assert chain((3000, 1500))(2) == [[4500, -1500], [-1500, 1500]]
    near(-(4500 * .01 - 1500 * .03) / 10, 0), near(-(-1500 * .01 + 1500 * .03) / 5, -6)
    m3.has('5a', '3000', '1500', '4500', '-1500'), m3.has('5b', '0 m/s', '-6')
    (a, x), (b, y) = modes((1, 1), ((5, -2), (-2, 2)))
    same((a, x, b, y), (1, 2, 6, -.5)), near(math.sqrt(6), 2.45, .001)
    same((5 * 2 + 2, -2 * 2 - 2), (6 * 2, 6 * -1))
    m3.has('6a', '1 rad/s', '2.45', '(1,2)', '(2,-1)'), m3.has('6b', '12', '-6', '6')
    return P


def roller(s, x, y):
    for dx in (-9, 9):
        s.circle(x + dx, y + 16, 6, '#ffffff', INK)
    s.ground(x - 40, x + 60, y + 23)


def pin(s, x, y):
    s.poly([(x, y), (x - 15, y + 23), (x + 15, y + 23)], SKY)
    s.ground(x - 40, x + 40, y + 23)


def pictures():
    s = Pic(640, 210, 'Two springs side by side, then one more')
    s.wall(70, 40, 170)
    coil(s, 70, 70, 290, 70, BLUE), coil(s, 70, 140, 290, 140, GREEN), s.line(290, 70, 290, 140, INK, 4), coil(s, 290, 105, 500, 105, ORANGE)
    s.t(180, 48, '150 N/mm', BLUE), s.t(180, 172, '250 N/mm', GREEN), s.t(395, 82, '200 N/mm', ORANGE)
    s.circle(290, 105, 7, INK), s.t(290, 58, '2'), node(s, 500, 105, '3'), s.t(86, 110, '1')
    s.arr(508, 105, 0, 55, '800 N')
    s.save('s533-m1-springs.svg', OUT)

    s = Pic(560, 400, 'A hoist on a flat bar and a strut')   # 0.14 px for each mm
    f = .14
    x, y = 150, 50
    s.wall(x, 20, y + 2000 * f + 25)
    a, b, c = (x, y), (x, y + 2000 * f), (x + 1500 * f, y)
    bar(s, *a, *c, BLUE, lab='bar 1, 225 mm²'), bar(s, *b, *c, GREEN)
    s.t(282, 215, 'bar 2, 625 mm²', GREEN, 14, 'start')
    node(s, *a, '1', -14, 14), node(s, *b, '2', 24, 14), node(s, *c, '3', 5, 20)
    s.arr(c[0], c[1] + 8, 270, 60, None), s.t(c[0] + 12, c[1] + 62, '16,000 N', RED, 14, 'start')
    s.dim(x, y + 2000 * f + 32, c[0], y + 2000 * f + 32, '1500 mm', 13), s.dim(110, y, 110, b[1], '2000 mm', 12)
    s.save('s533-m1-strut.svg', OUT)

    bend = lambda z: (lambda q: q * q * (3 - 4 * q) * 4)(min(z, 1 - z))  # noqa: E731
    s = Pic(620, 240, 'A beam fixed at both ends, bent by a load in the middle')
    s.wall(90, 40, 140), s.wall(530, 40, 140, left=False)
    s.line(90, 80, 530, 80, GREY, 1.5, '6 5')
    for lo, hi, c in ((0, .25, ORANGE), (.25, .75, BLUE), (.75, 1, ORANGE)):   # the moment changes sign at a quarter of the length
        s.path('M ' + ' L '.join(f'{90 + 440 * z:.1f} {80 + 60 * bend(z):.1f}' for z in (lo + (hi - lo) * i / 30 for i in range(31))), c, 6)
    s.arr(310, 84, 270, 46, None), s.t(322, 106, '1000 N', RED, 14, 'start')
    s.t(145, 62, 'hogs', ORANGE, 15), s.t(475, 62, 'hogs', ORANGE, 15), s.t(310, 172, 'sags', BLUE, 15)
    s.t(86, 172, '250,000 N mm', INK, 13, 'start'), s.t(534, 172, '250,000 N mm', INK, 13, 'end'), s.dim(90, 200, 530, 200, '2000 mm', 14)
    s.save('s533-m1-fixed.svg', OUT)

    s = Pic(640, 290, 'Two mode shapes')
    for x0, head, note, m in ((30, 'shape (1, 1)', 'slower', (1, 1)), (350, 'shape (1, −1)', 'faster', (1, -1))):
        s.t(x0 + 130, 24, head, INK, 15), s.line(x0 + 10, 42, x0 + 250, 42, INK, 2.5), s.line(x0, 170, x0 + 260, 170, GREY, 1.4, '5 5')
        at = [(x0 + 70 + 120 * i, 170 + 32 * d) for i, d in enumerate(m)]
        coil(s, at[0][0] + 17, at[0][1], at[1][0] - 17, at[1][1], GREEN, 5, 6)
        for i, ((x, y), d) in enumerate(zip(at, m)):
            coil(s, x, 42, x, y - 17, BLUE, 5, 7), s.ball(x, y, 17, str(i + 1), SKY)
            s.arr(x + (-34 if i == 0 else 34), 170, -90 * d, 40, None, ORANGE)
        s.t(x0 + 130, 272, note, INK, 15)
    s.save('s533-m1-modes.svg', OUT)

    s = Pic(560, 330, 'A water tank on two bars, in the wind')   # 0.15 px for each mm
    f = .15
    a, b, c = (140, 250), (140 + 1800 * f, 250), (140 + 900 * f, 250 - 1200 * f)
    bar(s, *a, *c, BLUE), bar(s, *b, *c, GREEN), pin(s, *a), pin(s, *b)
    s.t(172, 160, 'bar 1', BLUE), s.t(370, 160, 'bar 2', GREEN)
    node(s, *a, '1', 5, -22), node(s, *b, '2', 5, 22), node(s, *c, '3', 32)
    s.arr(c[0], 15, 270, 46, None), s.t(c[0] - 12, 34, '25,600 N', RED, 14, 'end'), s.arr(c[0] + 9, c[1], 0, 60, '14,400 N')
    s.dim(140, 292, b[0], 292, '1800 mm', 16)
    s.save('s533-m2-stand.svg', OUT)

    s = Pic(620, 240, 'The barrier arm on its own')   # 0.15 px for each mm
    s.line(90, 120, 540, 120, BLUE, 9), s.circle(90, 120, 8, INK), s.t(70, 112, 'A', INK, 16)
    s.arr(90, 128, 270, 50, None), s.t(80, 176, '1800 N', RED, 14, 'end')
    s.arr(165, 190, 90, 62, None, GREEN), s.t(176, 172, '2400 N', GREEN, 14, 'start')
    s.arr(390, 60, 270, 52, None), s.t(402, 82, '600 N', RED, 14, 'start')
    s.dim(90, 90, 165, 90, '500 mm', -14), s.dim(90, 215, 390, 215, '2000 mm', 14)
    s.save('s533-m2-arm.svg', OUT)

    s = Pic(560, 330, 'A house with three floors')
    s.ground(110, 390, 300)
    for i, (k, m) in enumerate((('900,000 N/m', 3000), ('600,000 N/m', 3000), ('300,000 N/m', 2000))):
        y = 300 - 85 * i
        s.line(160, y, 160, y - 60, GREEN, 5), s.line(340, y, 340, y - 60, GREEN, 5)
        s.rect(140, y - 85, 220, 26, SKY, INK, 2), s.t(250, y - 67, f'floor {i + 1}: {m} kg'), s.t(250, y - 24, k, GREEN)
        s.arr(366, y - 72, 0, 44, 'x' + '₁₂₃'[i], ORANGE)
    s.save('s533-m2-house.svg', OUT)

    s = Pic(640, 230, 'A spring that goes past a node')
    s.wall(70, 30, 190)
    coil(s, 70, 150, 270, 150, BLUE), coil(s, 270, 150, 480, 150, GREEN), coil(s, 70, 65, 480, 65, ORANGE, 12), s.line(480, 65, 480, 150, INK, 4)
    s.t(170, 186, '100 N/mm', BLUE), s.t(375, 186, '100 N/mm', GREEN), s.t(275, 42, '50 N/mm', ORANGE)
    s.t(86, 134, '1'), node(s, 270, 150, '2', -20), node(s, 480, 150, '3', 26), s.arr(488, 150, 0, 55, '400 N')
    s.save('s533-m3-jump.svg', OUT)

    f, a = .12, (120, 220)
    b, c = (120 + 3200 * f, 220), (120 + 1600 * f, 220 - 1200 * f)
    s = Pic(620, 310, 'A roof on a pin and a roller')   # 0.12 px for each mm
    bar(s, *a, *b, ORANGE), bar(s, *a, *c, BLUE), bar(s, *b, *c, BLUE), pin(s, *a), roller(s, *b)
    node(s, *a, '1', 0, -20), node(s, *b, '2', 0, 22), node(s, *c, '3', 5, 20)
    s.arr(c[0], 22, 270, 44, None), s.t(c[0] + 12, 42, '10,800 N', RED, 14, 'start')
    s.t(c[0], 208, '192 mm²', ORANGE), s.t(190, 130, '250 mm²', BLUE, 14, 'end'), s.t(434, 130, '250 mm²', BLUE, 14, 'start')
    s.dim(*[a[0], 268], b[0], 268, '3200 mm', 16)
    s.save('s533-m3-roof.svg', OUT)

    g = 45   # px for each mm of movement
    B, C = (b[0] + .6 * g, b[1]), (c[0] + .3 * g, c[1] + 1 * g)
    s = Pic(620, 300, 'The roof before and after loading')
    for p, q in ((a, b), (a, c), (b, c)):
        s.line(*p, *q, GREY, 2, '6 5')
    bar(s, *a, *B, ORANGE), bar(s, *a, *C, BLUE), bar(s, *B, *C, BLUE), pin(s, *a), roller(s, *B)
    s.circle(*c, 5, GREY), s.circle(*b, 5, GREY), node(s, *a, '1', 0, -20), node(s, *B, '2', 0, 22), node(s, *C, '3', 28)
    s.t(C[0] + 6, c[1] - 2, '0.3 mm right, 1 mm down', RED, 14, 'start'), s.t(B[0] - 6, B[1] - 34, '0.6 mm right', RED, 14, 'start')
    s.t(310, 285, 'dashed: before. The movements are drawn much bigger.', GREY, 13)
    s.save('s533-m3-roof-moved.svg', OUT)


if __name__ == '__main__':
    P = check()
    pictures()
    drawn(P)
