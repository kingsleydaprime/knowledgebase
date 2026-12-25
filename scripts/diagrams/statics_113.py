"""Check the numbers in statics lessons 01, 04, 08, 09 and 10 and in the Spheres lesson, then draw their pictures.

    python3 scripts/diagrams/statics_113.py

Run from the vault root. Forces are added up again as vectors, trusses are solved as one set of equations for all the joints,
beams are cut into strips, the catenary is stepped along link by link, and friction on a post is added up in small angles.
Output: statics/images/fnl-*, rig-*, trs-*, bmc-*, cbl-*, frc-*.svg and mathematics/images/sph-*.svg.
"""
import math
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mechanics_kit import BLUE, GREEN, GREY, INK, ORANGE, RED, SAND, SKY, WOOD, Pic, arrow, at, deg, near, rad, sqrt  # noqa: E402
from statics_132 import add, beam, cos, down, load, sin, still, sup, supports, up, vec  # noqa: E402

OUT = 'statics/images'
SEEN = 0
BROWN = '#b45309'
clean = lambda v: re.sub(r'\\(?:mathbf|text|dfrac|tfrac|frac)|\\,|[{}\s*$]', '', str(v))  # noqa: E731


def said(path, *texts):
    """Each answer is printed in the lesson."""
    global SEEN
    t = clean(open(path + '.md').read())
    for x in texts:
        assert re.search(r'(?<![\d.])' + re.escape(clean(x)), t), (path, x)
        SEEN += 1


def f3(v):
    return f'{float(f"{v:.3g}"):g}'


def gauss(A, b):
    n = len(A)
    M = [list(map(float, r)) + [float(c)] for r, c in zip(A, b)]
    for i in range(n):
        k = max(range(i, n), key=lambda r: abs(M[r][i]))
        M[i], M[k] = M[k], M[i]
        assert abs(M[i][i]) > 1e-9, 'not determinate'
        for r in range(n):
            if r != i:
                f = M[r][i] / M[i][i]
                M[r] = [u - f * v for u, v in zip(M[r], M[i])]
    return [M[i][n] / M[i][i] for i in range(n)]


def truss(joints, bars, pin, roller, loads):
    """Every joint at once: 2j equations for the bar forces (tension +) and the three support forces."""
    names = list(joints)
    n = 2 * len(names)
    assert len(bars) + 3 == n
    A, b = [[0] * n for _ in range(n)], [0] * n
    for k, (p, q) in enumerate(bars):
        (x1, y1), (x2, y2) = joints[p], joints[q]
        L = math.hypot(x2 - x1, y2 - y1)
        for j, s in ((p, 1), (q, -1)):
            i = 2 * names.index(j)
            A[i][k], A[i + 1][k] = s * (x2 - x1) / L, s * (y2 - y1) / L
    m = len(bars)
    A[2 * names.index(pin)][m] = A[2 * names.index(pin) + 1][m + 1] = A[2 * names.index(roller) + 1][m + 2] = 1
    for j, w in loads.items():
        b[2 * names.index(j) + 1] = w
    r = gauss(A, b)
    return {p + q: v for (p, q), v in zip(bars, r)} | {'H': r[m], 'Rpin': r[m + 1], 'Rrol': r[m + 2]}


def inside(L, xs, pts=(), w=lambda x: 0, n=8000):
    """Shear just after and bending at each place in xs: everything on the left of the cut. pts are (upward force, place)."""
    out = []
    for x in xs:
        h = x / n if x else 0
        V = sum(f for f, a in pts if a <= x) - sum(w((i + .5) * h) * h for i in range(n) if x)
        M = sum(f * (x - a) for f, a in pts if a < x) - sum(w((i + .5) * h) * h * (x - (i + .5) * h) for i in range(n) if x)
        out.append((V, M))
    return out


def top(L, pts, w=lambda x: 0, n=800):
    return max((abs(m), x) for x in [L * i / n for i in range(n + 1)] for _, m in inside(L, (x,), pts, w, 400))


def check_laws():
    p = 'statics/01-forces-and-newtons-laws'
    near((70 - 30) / 20, 2), near((100 - 80) / 8, 2.5), near(30 / 10 * 4, 12), near(30 - 12, 6 * 3), near(50 * 1.6, 80)
    said(p, '40 N', '2 m/s', '2.5 m/s', '100 N', '250 N', '3 m/s', '12 N', '80 N')
    near((130 - 30) / 25, 4), near(700 - 140, 560), near(50 - 14, 36), near((5000 - 1000) / 2000, 2), near(400 + 1600, 2000)
    said(p, '4 m/s', '560 N', '36 N', '2000 N', '150 N', '350 N')


def check_rigid():
    p = 'statics/04-equilibrium-of-rigid-bodies'
    still((-400, 300), (400, 0), (0, -300))
    a, b, *_ = supports(8, points=((400, 3),))
    near(a, 250), near(b, 150)
    assert f3(math.hypot(300, 250)) == '391'
    said(p, '500 N', '400 N', '150 N', '250 N', '391 N', '1400 N', '2200 N m')
    S = (200 * 1.5 + 600 * 2.4) / 4
    near(S, 435), near(5 * .8 * .6, 2.4)
    said(p, '435 N', '800 N')
    T = (100 + 500) / 1.2
    near(T, 500), near(350 - T * .6, 50), near(T * .8, 400)
    near(4 * 780, 240 * 3 + 400 * 6), near(640 - 780, -140)
    said(p, '50 N', '780 N', '-140 N')
    a, b, *_ = supports(10, points=((600, 2), (400, 5)))
    near(a, 680), near(b, 320), near(80 * 1.5 + 150, 270), near(sqrt(6.5 ** 2 - 2.5 ** 2), 6), near(240 * 1.25 / 6, 50), near((240 + 800) / 1.6, 650), near(270 / 1.2, 225)
    said(p, '680 N', '320 N', '130 N', '270 N m', '650 N', '225 N')


J1 = {'A': (0, 0), 'B': (6, 0), 'C': (12, 0), 'D': (3, 4), 'E': (9, 4)}
B1 = [('A', 'B'), ('B', 'C'), ('D', 'E'), ('A', 'D'), ('D', 'B'), ('B', 'E'), ('E', 'C')]
J2 = {'A': (0, 0), 'b': (3, 0), 'c': (6, 0), 'd': (9, 0), 'E': (12, 0), 'B': (3, 4), 'C': (6, 4), 'D': (9, 4)}
B2 = [('A', 'b'), ('b', 'c'), ('c', 'd'), ('d', 'E'), ('B', 'C'), ('C', 'D'), ('A', 'B'), ('D', 'E'), ('B', 'b'), ('C', 'c'), ('D', 'd'), ('B', 'c'), ('c', 'D')]


def check_truss():
    p = 'statics/08-trusses-and-structures'

    def want(t, **k):
        for n, v in k.items():
            near(t[n], v, 1e-6)
    want(truss({'A': (0, 0), 'B': (6, 0), 'C': (3, 4)}, [('A', 'B'), ('A', 'C'), ('B', 'C')], 'A', 'B', {'C': 1200}), AB=450, AC=-750, BC=-750, Rpin=600)
    still((0, -600), vec(1000, 180 - deg(math.atan(.75))), (800, 0))
    want(truss(J1, B1, 'A', 'C', {'B': 2000}), AB=750, BC=750, DE=-1500, AD=-1250, DB=1250, BE=1250, EC=-1250)
    t = truss(J2, B2, 'A', 'E', {'b': 600, 'c': 1200})
    want(t, Rpin=1050, BC=-1125, bc=787.5, Bc=562.5, Dd=0, Cc=0)
    near(400 * 1.5, 600)
    said(p, '750 N', '450 N', '1000 N', '800 N', '1250 N', '1500 N', '1125 N', '787.5 N', '562.5 N', '600 N')
    want(truss({'A': (0, 0), 'B': (8, 0), 'C': (4, 3)}, [('A', 'B'), ('A', 'C'), ('B', 'C')], 'A', 'B', {'C': 900}), AB=600, AC=-750)
    still((0, -240), (-576, 0), (624 * 12 / 13, 624 * 5 / 13))
    want(truss(J1, B1, 'A', 'C', {'B': 1600}), DE=-1200)
    near(360 * .9 / 1.8, 180)
    assert f3(400 / .6) == '667'
    said(p, '624 N', '576 N', '1200 N', '667 N', '180 N', '7')


CASES = {  # length, (upward force, place), spread load
    'ex1': (6, ((400, 0), (-600, 2), (200, 6)), lambda x: 0), 'ex2': (6, ((600, 0), (600, 6)), lambda x: 200),
    'ex4': (8, ((700, 0), (-400, 2), (500, 8)), lambda x: 100), 'ex5': (6, ((200, 0), (-600, 2), (600, 4), (-200, 6)), lambda x: 0)}


def check_beams():
    p = 'statics/09-beams-and-cables/01-shear-force-and-bending-moment'
    for n, best, where in (('ex1', 800, 2), ('ex2', 900, 3), ('ex4', 1250, 3)):
        L, pts, w = CASES[n]
        V, M = inside(L, (L,), pts, w)[0]
        near(V, 0, .01), near(M, 0, .01)
        m, x = top(L, pts, w)
        near(m, best, .5), near(x, where, .02)
    L, pts, w = CASES['ex5']
    got = inside(L, (0, 2, 3, 4), pts)
    assert [round(v) for v, _ in got] == [200, -400, -400, 200] and [round(m) for _, m in got] == [0, 400, 0, -400]
    near(inside(8, (2,), CASES['ex4'][1], CASES['ex4'][2])[0][1], 1200, .1)
    near(inside(2, (2,), ((-300, 0),), lambda x: 100)[0][1], -800, .1)
    said(p, '-200 N', '800 N m', '3 m', '900 N m', '500 N', '-800 N m', '1250 N m', '400 N m', '-400 N m')
    near(top(10, ((300, 0), (-600, 5), (300, 10)))[0], 1500), near(top(4, ((1000, 0), (1000, 4)), lambda x: 500)[0], 1000, .5)
    m, x = top(5, ((400, 0), (-250, 1), (-500, 3), (350, 5)))
    near(m, 700), near(x, 3)
    near(inside(3, (3,), (), lambda x: 150)[0][1], -675, .1)
    m, x = top(6, ((675, 0), (225, 6)), lambda x: 300 * (x < 3))
    near(m, 759.4, .5), near(x, 2.25, .02)
    said(p, '1500 N m', '1000 N m', '700 N m', '-675 N m', '759 N m', '2.25 m')


def chainlink(w, H, x1, n=100000):
    """Step along a hanging chain from its lowest point: the pull across stays H, the pull up is the weight passed."""
    x = y = s = 0
    ds = x1 / n
    while x < x1:
        V = w * (s + ds / 2)
        T = math.hypot(H, V)
        x, y, s = x + ds * H / T, y + ds * V / T, s + ds
    return y, s, math.hypot(H, w * s)


def check_cables():
    p = 'statics/09-beams-and-cables/02-cables'
    assert (f3(math.hypot(400, 300)), f3(math.hypot(1200, 300)), f3(math.hypot(600, 400)), f3(800 / 600)) == ('500', '1240', '721', '1.33')
    still((-600, 300), (0, -400), (600, 100)), near(100 / 600 * 4, 2 - 800 / 600)  # the slope from B to C
    near(500 * 1600 / 40, 20000)
    assert f3(math.hypot(20000, 10000)) == '22400'
    said(p, '500 N', '1240 N', '600 N', '1.33 m', '721 N', '20\\,000 N', '22\\,400 N', '1 m')
    y, s, T = chainlink(20, 400, 20)
    assert (f'{y:.1f}', f'{2 * s:.1f}', f'{T:.0f}') == ('10.9', '47.0', '617')
    said(p, '10.9 m', '47.0 m', '617 N')
    assert f3(math.hypot(600, 240)) == '646' and f3(math.hypot(45000, 18000)) == '48500' and f3(725 * 3 / 950) == '2.29'
    near((725 * 6 - 1500) / 3, 950)
    y, s, T = chainlink(15, 750, 30)
    assert (f'{y:.2f}', f'{2 * s:.1f}') == ('9.27', '63.7')
    said(p, '646 N', '950 N', '2.29 m', '45\\,000 N', '48\\,500 N', '50 m', '9.27 m', '63.7 m')


def grip(mu, th, n=200000):
    """Pull ratio round a post, one small angle at a time: dT = mu T dθ."""
    T = 1
    for _ in range(n):
        T += mu * T * th / n
    return T


def wedge(W, al, mu):
    la = math.atan(mu)
    R = W / math.cos(rad(al) + la)
    P = R * math.sin(rad(al) + la) + mu * W
    n, t = R * math.cos(la), R * math.sin(la)  # split again across and along the face
    near(n * cos(al) - t * sin(al), W, 1e-6), near(t, mu * n, 1e-6), near(n * sin(al) + t * cos(al) + mu * W, P, 1e-6)
    return R, P


def check_friction():
    p = 'statics/10-friction'
    T = 100 / 1.1
    near(T * .8, .5 * (200 - .6 * T)), near((4 * 320 - 300) / 600, 1.6333, 1e-3)
    assert f3(T) == '90.9' and f3(1.63333 * 5 / 3) == '2.72'
    said(p, '50 N', '60 N', '2 m/s', '90.9 N', '20 N', '100 N', '2.72 m')
    R, P = wedge(2000, 10, .25)
    assert f3(R) == '2190' and round(P) == 1392 and f'{deg(math.atan(.25)):.2f}' == '14.04'
    said(p, '1392 N')
    g = grip(.3, 2 * math.pi)
    assert f3(50 * g) == '329' and f3(50 * g * g) == '2170' and f'{math.exp(1.885):.3f}' == '6.586'
    T2 = 500 / grip(.25, math.pi)
    assert f3(T2) == '228' and f3((500 - T2) * .2) == '54.4'
    said(p, '329 N', '2170 N', '54.4 N m')
    near(260 * 5 / 13, 100), near(.25 * 260 * 12 / 13, 60)
    assert f'{math.tan(rad(22)):.3f}' == '0.404' and f3(1200 / grip(.2, 3 * math.pi)) == '182'
    said(p, '140 N', '0.404', '40 N', '160 N', '0.375', '182 N')


def check_spheres():
    p = 'mathematics/03-geometry-trigonometry/07-analytic-geometry-3d/03-spheres'
    d = math.dist
    f = lambda x, y, z: x * x + y * y + z * z - 2 * x + 4 * y - 6 * z - 2  # noqa: E731
    g = lambda x, y, z: x * x + y * y + z * z - 4 * x + 6 * y - 2 * z - 11  # noqa: E731
    h = lambda x, y, z: x * x + y * y + z * z + 2 * x - 8 * y + 4 * z + 5  # noqa: E731
    for F, c, r in ((f, (1, -2, 3), 4), (g, (2, -3, 1), 5), (h, (-1, 4, -2), 4)):
        for u, v in ((.3, 1.1), (2, 4), (1, 5)):
            near(F(c[0] + r * math.sin(u) * math.cos(v), c[1] + r * math.sin(u) * math.sin(v), c[2] + r * math.cos(u)), 0, 1e-9)
    near(d((1, 0, 2), (3, 2, 3)), 3), near(d((5, 4, 4), (3, 2, 3)), 3)
    near(2 * 3 + 3 + 8, 17), near(abs(2 + 2 + 4 - 17) / 3, 3), near(9 / 3, 3), near(d((2, 2, 1), (0, 0, 0)), 3)
    for t, q in ((1, (1, 2, 2)), (2, (2, -1, -2))):
        assert (t, 5 - 3 * t, 6 - 4 * t) == q and sum(v * v for v in q) == 9
    near(d((2, 0, -1), (4, 3, 5)), 7), near(d((2, 1, 2), (0, 0, 0)), 3)
    said(p, '(2, -3, 1)', '5', '17', '4', '(2, 2, 1)', '(1, 2, 2)', '(2, -1, -2)', '49', '(-1, 4, -2)', '12', '(-2, 1, 2)')


def save(s, n, out=OUT):
    s.save(n + '.svg', out)


def fbox(s, x, y, w, h, lab, forces, fill=WOOD):
    """A box with forces that leave from the middle of its sides: (angle, length, label, colour)."""
    for a, n, l, c in forces:
        ex, ey = x + (w / 2 if abs(math.cos(rad(a))) > .7 else 0) * (1 if math.cos(rad(a)) > 0 else -1), y - (h / 2 if abs(math.sin(rad(a))) > .7 else 0) * (1 if math.sin(rad(a)) > 0 else -1)
        s.arr(ex, ey, a, n, l, c)
    s.block(x, y, w, h, lab, fill=fill)


def draw_laws():
    s = Pic(560, 190, 'A force is an arrow')
    for x, n, l in ((70, 70, '40 N'), (320, 140, '80 N')):
        s.ground(x - 50, x + 200, 130), fbox(s, x, 100, 60, 58, None, ((0, n, l, RED),))
    save(s, 'fnl-arrow')
    s = Pic(480, 290, 'The kinds of force')
    s.ground(40, 440, 180), fbox(s, 230, 145, 90, 68, None, ((270, 75, 'weight W', RED), (90, 75, 'normal reaction N', GREEN), (0, 90, 'tension T', BLUE), (180, 75, 'friction F', ORANGE)))
    save(s, 'fnl-kinds')
    s = Pic(560, 230, 'Inertia')
    s.rect(60, 50, 330, 115, '#fde047', INK, 2), s.ground(20, 540, 192)
    for x in (125, 325):
        s.ball(x, 170, 22, fill='#4b5563')
    for x in (170, 290):
        s.rect(x, 66, 60, 44, SKY, INK, 1.4)
    s.ball(208, 84, 11, fill='#a16207'), s.line(204, 95, 188, 145, INK, 7), s.arr(222, 84, 0, 120, None, RED), s.t(330, 40, 'body carries on', RED, 13), s.arr(478, 130, 180, 82, None, BLUE), s.t(480, 118, 'bus slows down', BLUE, 13, 'middle')
    save(s, 'fnl-inertia')
    s = Pic(560, 240, 'The second law')
    for x, k, a in ((90, 1, 110), (350, 2, 55)):
        s.ground(x - 60, x + 190, 170)
        for i in range(k):
            s.block(x, 145 - 50 * i, 60, 48, 'm')
        s.arr(x - 82, 145, 0, 48, None, RED), s.t(x - 62, 130, 'F', RED), s.arr(x + 40, 145, 0, a, None, GREEN), s.t(x + 40 + a / 2, 130, 'a' if k == 1 else 'a / 2', GREEN), s.t(x + 40, 215, 'mass m' if k == 1 else 'mass 2m')
    save(s, 'fnl-second')
    s = Pic(560, 260, 'Mass and weight')
    for x, n, l, w, c in ((140, 120, '500 N', 'Earth', '#bbf7d0'), (420, 22, '80 N', 'Moon', SAND)):
        s.rect(x - 110, 105, 220, 14, c, INK, 1.5), s.block(x, 75, 80, 58, '50 kg'), s.arr(x, 104, 270, n, l, RED), s.t(x, 28, w)
    save(s, 'fnl-moon')
    s = Pic(520, 220, 'Walking')
    s.ground(40, 480, 150), s.line(270, 20, 250, 80, '#a16207', 16), s.line(250, 80, 215, 138, '#a16207', 14), s.poly([(205, 132), (250, 140), (262, 150), (205, 150)], '#374151'), s.arr(205, 172, 180, 110, None, ORANGE), s.t(130, 198, 'foot pushes ground', ORANGE, 13), s.arr(262, 138, 0, 110, None, GREEN), s.t(370, 126, 'ground pushes foot', GREEN, 13)
    save(s, 'fnl-third')
    s = Pic(600, 270, 'Two kinds of pair')
    fbox(s, 140, 120, 90, 32, 'book', ((90, 62, 'table pushes book', GREEN), (270, 62, 'Earth pulls book', RED)), SKY)
    s.t(140, 250, 'balanced: on one body', INK, 13)
    fbox(s, 440, 82, 90, 32, 'book', ((90, 32, 'table pushes book', GREEN),), SKY), s.rect(345, 142, 190, 13, WOOD, INK, 1.8), s.rect(351, 155, 10, 68, WOOD, INK, 1.4), s.rect(519, 155, 10, 68, WOOD, INK, 1.4), arrow(s, 440, 157, 440, 200, ORANGE, 2.8), s.t(440, 218, 'book pushes table', ORANGE), s.t(440, 250, 'action and reaction: two bodies', INK, 13)
    save(s, 'fnl-pairs')
    s = Pic(480, 260, 'Lamp and drone')
    s.line(80, 24, 180, 24, INK, 4), s.line(130, 24, 130, 120, GREY, 2), s.ball(130, 130, 16), s.arr(130, 114, 90, 62, None, GREEN), s.t(142, 74, '40 N', GREEN, anchor='start'), s.arr(130, 146, 270, 62, '40 N', RED), s.t(130, 248, 'at rest', GREY)
    s.block(340, 130, 80, 22), s.line(290, 116, 390, 116, INK, 3), s.arr(340, 116, 90, 62, '40 N', GREEN), s.arr(340, 142, 270, 62, '40 N', RED), s.t(340, 248, 'steady 3 m/s', GREY)
    save(s, 'fnl-ex1')
    s = Pic(480, 190, 'A trolley')
    fbox(s, 230, 95, 110, 60, '20 kg', ((0, 110, '70 N', RED), (180, 50, '30 N', ORANGE))), s.ball(195, 134, 9, fill=GREY), s.ball(265, 134, 9, fill=GREY), s.ground(40, 440, 144)
    save(s, 'fnl-ex2')
    s = Pic(300, 280, 'A bucket')
    s.poly([(110, 110), (190, 110), (178, 170), (122, 170)], '#bfdbfe'), s.arr(150, 110, 90, 78, '100 N', GREEN), s.arr(150, 170, 270, 62, '80 N', RED), s.arr(230, 165, 90, 50, 'a', BLUE)
    save(s, 'fnl-ex3')
    s = Pic(560, 330, 'Stacked crates')
    s.block(110, 120, 70, 60, '10 kg'), s.block(110, 190, 100, 78, '15 kg'), s.ground(30, 190, 230)
    fbox(s, 290, 160, 70, 60, '10 kg', ((90, 55, '100 N', GREEN), (270, 55, '100 N', RED)))
    fbox(s, 460, 160, 100, 78, '15 kg', ()), arrow(s, 430, 60, 430, 119, ORANGE, 2.8), s.t(430, 50, '100 N', ORANGE), arrow(s, 440, 200, 440, 260, RED, 2.8), s.t(425, 278, '150 N', RED), arrow(s, 485, 290, 485, 201, GREEN, 2.8), s.t(485, 308, '250 N', GREEN)
    save(s, 'fnl-ex4')
    s = Pic(600, 180, 'Two boxes')
    s.block(170, 90, 80, 60, '6 kg'), s.block(240, 98, 60, 44, '4 kg', fill=SKY), s.arr(48, 90, 0, 80, None, RED), s.t(86, 78, '30 N', RED), s.ground(40, 320, 121), s.arr(278, 60, 0, 40, 'a', GREEN)
    s.block(500, 98, 60, 44, '4 kg', fill=SKY), s.arr(400, 98, 0, 68, None, ORANGE), s.t(432, 86, '12 N', ORANGE), s.ground(380, 580, 121)
    save(s, 'fnl-ex5')


def ladder(s, x0, y0, k, foot, topp):
    s.wall(x0, y0 - k * topp - 30, y0), s.ground(x0, x0 + k * foot + 90, y0), s.line(x0 + k * foot, y0, x0, y0 - k * topp, BROWN, 6)
    return lambda f: (x0 + k * foot * (1 - f), y0 - k * topp * f)


def turn(s, x, y, r, a1, a2, lab, c=ORANGE):
    s.arc(x, y, r, a1, a2, c, 2.6, head=True), s.t(x, y - r - 8, lab, c)


def draw_rigid():
    s = Pic(560, 260, 'Particle and rigid body')
    s.arr(130, 130, 40, 85, None, BLUE), s.arr(130, 130, 140, 85, None, GREEN), s.arr(130, 130, 270, 75, 'W', RED), s.circle(130, 130, 8, INK), s.t(130, 245, 'particle', GREY)
    s.rect(330, 40, 110, 170, WOOD, INK, 2), s.circle(335, 70, 6, INK), s.circle(335, 180, 6, INK), s.circle(428, 128, 5, INK), s.arr(428, 128, 0, 60, 'P', BLUE), s.arr(385, 125, 270, 50, 'W', RED), s.arr(330, 70, 180, 45, 'R', GREEN), s.t(385, 245, 'rigid body', GREY)
    save(s, 'rig-two')
    s = Pic(640, 240, 'Three supports')
    s.rect(30, 90, 150, 12, WOOD, INK, 1.6), s.ball(60, 113, 10, fill=SAND), s.ground(30, 95, 124), arrow(s, 60, 192, 60, 130, GREEN, 3), s.t(76, 180, 'R', GREEN), s.t(105, 225, 'roller: 1')
    s.rect(240, 90, 150, 12, WOOD, INK, 1.6), sup(s, 270, 102), s.circle(270, 100, 4, INK), arrow(s, 270, 192, 270, 130, GREEN, 3), s.t(286, 180, 'V', GREEN), arrow(s, 205, 96, 252, 96, BLUE, 3), s.t(222, 84, 'H', BLUE), s.t(315, 225, 'hinge: 2')
    s.wall(470, 50, 150), s.rect(470, 90, 150, 12, WOOD, INK, 1.6), arrow(s, 482, 192, 482, 108, GREEN, 3), s.t(498, 180, 'V', GREEN), arrow(s, 412, 96, 462, 96, BLUE, 3), s.t(430, 84, 'H', BLUE), turn(s, 505, 96, 30, -70, 100, 'M'), s.t(545, 225, 'fixed end: 3')
    save(s, 'rig-supports')
    s = Pic(560, 300, 'Cut the ladder loose')
    f = ladder(s, 50, 260, 42, 3, 5)
    s.line(360 + 126, 260, 360, 50, BROWN, 6), s.arr(360, 50, 0, 62, 'S', BLUE), s.arr(423, 155, 270, 60, 'W', RED), arrow(s, 486, 285, 486, 262, GREEN, 3), s.t(500, 292, 'N', GREEN), s.arr(484, 258, 180, 60, 'F', ORANGE), s.t(265, 155, '→', GREY, 34)
    save(s, 'rig-fbd')
    s = Pic(600, 260, 'Counting unknowns')
    for i, (l, r, t) in enumerate((('p', 'r', '3: solvable'), ('f', '', '3: solvable'), ('p', 'p', '4: too many'), ('r', 'r', '2: it can roll'))):
        x, y = 50 + 290 * (i % 2), 50 + 120 * (i // 2)
        s.rect(x, y, 200, 12, WOOD, INK, 1.6)
        for e, k in ((x + 14, l), (x + 186, r)):
            if k == 'p':
                sup(s, e, y + 12)
            elif k == 'r':
                s.ball(e, y + 22, 9, fill=SAND), s.line(e - 18, y + 32, e + 18, y + 32, INK, 2)
            elif k == 'f':
                s.wall(x, y - 24, y + 36)
        s.t(x + 100, y + 62, t, GREEN if i < 2 else RED)
    save(s, 'rig-count')
    a = deg(math.atan(.75))
    s = Pic(480, 300, 'The joint of a crane')
    s.wall(60, 20, 270), s.line(60, 200, 300, 200, '#d6a94a', 9), s.line(60, 20, 300, 200, INK, 2), s.arr(300, 200, 180 - a, 130, None, BLUE), s.t(222, 112, '500 N', BLUE, anchor='start'), s.arr(300, 200, 0, 92, '400 N', GREEN), s.arr(300, 200, 270, 72, '300 N', RED), s.circle(300, 200, 7, INK), s.t(248, 192, 'θ', size=16)
    save(s, 'rig-ex1')
    s = Pic(580, 280, 'A slanted load')
    k = 58
    beam(s, 60, 120, 8, k), down(s, 60 + 3 * k, 120, 78, '400 N'), arrow(s, 60 + 3 * k, 114, 60 + 3 * k + 70, 114, ORANGE, 3), s.t(60 + 3 * k + 98, 108, '300 N', ORANGE), arrow(s, 118, 146, 74, 146, BLUE, 3), s.t(146, 151, '300 N', BLUE)
    s.t(30, 160, '250 N', GREEN), arrow(s, 34, 146, 34, 100, GREEN, 3), s.t(556, 160, '150 N', GREEN), arrow(s, 552, 146, 552, 110, GREEN, 3), s.dim(60, 215, 60 + 3 * k, 215, '3 m', 14, BLUE), s.dim(60, 250, 60 + 8 * k, 250, '8 m', 14, BLUE)
    save(s, 'rig-ex2')
    s = Pic(500, 285, 'A balcony')
    s.wall(90, 40, 220), s.rect(90, 110, 300, 14, WOOD, INK, 1.6), down(s, 240, 110, 52, '600 N'), down(s, 384, 110, 66, '800 N'), arrow(s, 104, 196, 104, 128, GREEN, 3), s.t(150, 192, '1400 N', GREEN), turn(s, 130, 117, 42, -20, 110, ''), s.t(168, 58, '2200 N m', ORANGE), s.dim(90, 222, 240, 222, '1 m', 13, BLUE), s.dim(90, 250, 390, 250, '2 m', 13, BLUE)
    save(s, 'rig-ex3')
    s = Pic(460, 370, 'A man on a ladder')
    f = ladder(s, 90, 300, 62, 3, 4)
    s.arr(*f(1), 0, 62, '435 N', BLUE), s.arr(*f(.5), 270, 45, '200 N', RED), s.arr(*f(.8), 270, 85, '600 N', RED), s.circle(*f(.8), 7, RED), arrow(s, 276, 345, 276, 304, GREEN, 3), s.t(318, 345, '800 N', GREEN), s.arr(270, 292, 180, 58, None, ORANGE), s.t(190, 290, '435 N', ORANGE, 13), s.dim(90, 335, 270, 335, '3 m', 14), s.dim(76, 52, 76, 300, '4 m', 12)
    save(s, 'rig-ex4')
    s = Pic(480, 310, 'A shop sign')
    k, x, y = 130, 110, 200
    s.wall(x, 0 + 10, 290), s.rect(x, y - 6, 2 * k, 12, WOOD, INK, 1.6), s.line(x, y - 1.5 * k, x + 2 * k, y, INK, 2), s.arr(x + 2 * k, y, 180 - a, 120, None, BLUE), s.t(x + 1.6 * k, y - 78, '500 N', BLUE, anchor='start'), s.arr(x + k, y + 6, 270, 40, '100 N', RED), s.arr(x + 2 * k, y + 6, 270, 62, '250 N', RED), arrow(s, 38, y, x - 10, y, GREEN, 3), s.t(44, y - 12, '400 N', GREEN), arrow(s, x + 12, y + 46, x + 12, y + 9, GREEN, 3), s.t(x + 42, y + 44, '50 N', GREEN), s.circle(x, y, 6, INK)
    save(s, 'rig-ex5')
    s = Pic(560, 270, 'It must be held down')
    k = 75
    s.rect(55, 120, 6 * k, 12, WOOD, INK, 1.6), sup(s, 55 + 4 * k, 132, None), down(s, 55 + 3 * k, 120, 45, '240 N'), down(s, 55 + 6 * k - 6, 120, 70, '400 N'), down(s, 61, 120, 36, '140 N', ORANGE), s.t(61, 156, 'A'), arrow(s, 55 + 4 * k, 212, 55 + 4 * k, 158, GREEN, 3), s.t(55 + 4 * k + 40, 205, '780 N', GREEN), s.t(55 + 4 * k - 26, 152, 'C'), s.dim(55, 240, 55 + 4 * k, 240, '4 m', 14, BLUE), s.dim(55 + 4 * k, 240, 55 + 6 * k, 240, '2 m', 14, BLUE)
    save(s, 'rig-ex6')


def trs(s, x0, y0, k, joints, bars, forces, labs=True, names=True):
    P = lambda j: (x0 + k * joints[j][0], y0 - k * joints[j][1])  # noqa: E731
    for p, q in bars:
        v = forces.get(p + q)
        c = INK if v is None else GREY if v == 0 else BLUE if v > 0 else RED
        a, b = P(p), P(q)
        s.line(*a, *b, c, 5)
        if labs and v is not None:
            mx, my = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
            flat = abs(a[1] - b[1]) < 1
            t = f'{abs(v):g} {"T" if v > 0 else "C"}' if v else '0'
            s.t(mx + (0 if flat else 10 if (b[0] - a[0]) * (b[1] - a[1]) < 0 else 10), my - (10 if flat else -4), t, c, 13, 'middle' if flat else 'start')
    for j in joints:
        s.circle(*P(j), 6, INK)
        if names:
            s.t(P(j)[0] - 14, P(j)[1] + (20 if joints[j][1] == 0 else -10), j)
    return P


def draw_truss():
    s = Pic(560, 220, 'Why triangles')
    s.poly([(50, 170), (150, 170), (150, 70), (50, 70)], 'none', GREY, 2), s.poly([(50, 170), (150, 170), (200, 84), (100, 84)], 'none', RED, 5), s.arr(20, 80, 0, 52, None, ORANGE), s.t(125, 205, 'folds')
    s.poly([(360, 170), (480, 170), (420, 66)], 'none', GREEN, 6), s.arr(345, 72, 0, 56, None, ORANGE), s.t(420, 205, 'holds')
    save(s, 'trs-why')
    s = Pic(560, 170, 'Tension and compression')
    for y, c, n, sg in ((50, BLUE, 'tension', 1), (120, RED, 'compression', -1)):
        s.rect(130, y - 7, 300, 14, WOOD, INK, 1.6), s.ball(90, y, 9, fill='#ffffff'), s.ball(470, y, 9, fill='#ffffff')
        (arrow(s, 100, y, 128, y, c, 3), arrow(s, 460, y, 432, y, c, 3)) if sg > 0 else (arrow(s, 128, y, 101, y, c, 3), arrow(s, 432, y, 459, y, c, 3))
        s.t(280, y + 5, n, c)
    save(s, 'trs-bar')
    s = Pic(600, 220, 'Counting')
    for x, bars, t, c in ((50, ((0, 1), (1, 2), (2, 0)), '3 + 3 = 6', GREEN), (240, ((0, 1), (1, 2), (2, 3), (3, 0)), '4 + 3 < 8', RED), (430, ((0, 1), (1, 2), (2, 3), (3, 0), (0, 2), (1, 3)), '6 + 3 > 8', ORANGE)):
        q = [(x, 150), (x + 110, 150), (x + 55, 60)] if len(bars) == 3 else [(x, 150), (x + 110, 150), (x + 110, 45), (x, 45)]
        for i, j in bars:
            s.line(*q[i], *q[j], c, 5)
        for v in q:
            s.circle(*v, 6, INK)
        s.t(x + 55, 190, t, c)
    save(s, 'trs-count')
    s = Pic(470, 330, 'A roof frame')
    P = trs(s, 100, 250, 45, {'A': (0, 0), 'B': (6, 0), 'C': (3, 4)}, [('A', 'B'), ('A', 'C'), ('C', 'B')], {'AB': 450, 'AC': -750, 'CB': -750})
    down(s, P('C')[0], P('C')[1] - 6, 36, '1200 N', ORANGE), up(s, P('A')[0] + 4, 256, '600 N'), up(s, P('B')[0], 256, '600 N')
    save(s, 'trs-ex1')
    s = Pic(440, 300, 'A wall bracket')
    s.wall(70, 20, 260)
    P = {'A': (70, 210), 'B': (70, 45), 'C': (290, 210)}.get
    s.line(*P('B'), *P('C'), BLUE, 5), s.line(*P('A'), *P('C'), RED, 5), s.t(196, 118, '1000 T', BLUE, anchor='start'), s.t(180, 200, '800 C', RED), s.arr(290, 210, 270, 50, '600 N', ORANGE)
    for j in 'ABC':
        s.circle(*P(j), 6, INK)
    s.t(310, 205, 'C'), s.t(52, 216, 'A', anchor='end'), s.t(52, 50, 'B', anchor='end')
    save(s, 'trs-ex2')
    s = Pic(600, 330, 'A small bridge')
    P = trs(s, 60, 220, 40, J1, B1, {'AB': 750, 'BC': 750, 'DE': -1500, 'AD': -1250, 'DB': 1250, 'BE': 1250, 'EC': -1250})
    s.arr(*P('B'), 270, 60, '2000 N', ORANGE), up(s, P('A')[0], 226, '1000 N'), up(s, P('C')[0], 226, '1000 N')
    save(s, 'trs-ex3')
    s = Pic(560, 200, 'Bars that carry nothing')
    s.line(130, 110, 40, 50, GREY, 5), s.line(130, 110, 220, 50, GREY, 5), s.circle(130, 110, 7, INK), s.t(75, 105, '0', GREY, 18), s.t(185, 105, '0', GREY, 18), s.t(130, 175, 'both are zero')
    s.line(320, 60, 520, 60, BLUE, 5), s.line(420, 60, 460, 140, GREY, 5), s.circle(420, 60, 7, INK), s.t(460, 100, '0', GREY, 18, 'start'), s.t(420, 175, 'the odd one is zero')
    save(s, 'trs-zero')
    s = Pic(620, 560, 'One cut')
    P = trs(s, 60, 200, 40, J2, B2, {}, names=False)
    s.line(60 + 4.5 * 40, 15, 60 + 4.5 * 40, 235, ORANGE, 2.5, '8 6'), s.t(60 + 4.5 * 40, 252, 'cut', ORANGE), s.arr(*P('b'), 270, 40, '600 N', RED), s.arr(*P('c'), 270, 40, '1200 N', RED), up(s, 60, 206, '1050 N')
    J, y0, k = {'A': (0, 0), 'b': (3, 0), 'B': (3, 4)}, 480, 40
    Q = trs(s, 150, y0, k, J, [('A', 'b'), ('A', 'B'), ('B', 'b')], {}, names=False)
    arrow(s, Q('B')[0] + 95, Q('B')[1], Q('B')[0] + 12, Q('B')[1], RED, 3.4), s.t(Q('B')[0] + 140, Q('B')[1] + 5, '1125 N, C', RED), s.arr(*Q('B'), -deg(math.atan(4 / 3)), 95, '562.5 N, T', BLUE), s.arr(*Q('b'), 0, 90, '787.5 N, T', BLUE), s.arr(*Q('b'), 270, 36, '600 N', RED), up(s, 150, y0 + 6, '1050 N')
    save(s, 'trs-ex4')
    s = Pic(580, 325, 'A stepladder')
    x, y, k = 160, 240, 90
    s.ground(20, 300, y), s.line(x - 1.5 * k, y, x, y - 2 * k, BROWN, 6), s.line(x + 1.5 * k, y, x, y - 2 * k, BROWN, 6), s.line(x - .75 * k, y - k, x + .75 * k, y - k, BLUE, 3), s.circle(x, y - 2 * k, 6, INK), down(s, x, y - 2 * k - 6, 28, '800 N'), s.t(x, y - k - 10, 'tie', BLUE), s.dim(x - 1.5 * k, 280, x + 1.5 * k, 280, '3 m', 14)
    x = 380
    s.line(x + 1.5 * k, y, x, y - 2 * k, BROWN, 6), s.circle(x, y - 2 * k, 6, INK), s.t(x - 18, y - 2 * k + 4, 'pin'), s.arr(x + .75 * k, y - k, 180, 56, '600 N', BLUE), up(s, x + 1.5 * k, y, '400 N'), s.dim(x, y + 25, x + 1.5 * k, y + 25, '1.5 m', 14), s.dim(x - 50, y - 2 * k, x - 50, y - k, '1 m', 12)
    save(s, 'trs-ex5')


def diagram(s, x0, y0, k, L, f, H, c, labs, fill=True, n=240, scale=None):
    """A shear or bending diagram on a base line at y0. f(x) is the value; H pixels for the greatest one."""
    v = [f(L * i / n) for i in range(n + 1)]
    m = scale or max(map(abs, v))
    pts = [(x0 + k * L * i / n, y0 - H * u / m) for i, u in enumerate(v)]
    s.poly([(x0, y0), *pts, (x0 + k * L, y0)], c, c, 2, .2), s.line(x0, y0, x0 + k * L, y0, INK, 1.8)
    for x, val, t, dx, dy in labs:
        s.t(x0 + k * x + dx, y0 - H * val / m + dy, t, c, 13)


def bmc(name, title, L, k, pts, w, dl, vlabs, mlabs, extra=lambda s, x0: None, H=48, M=55):
    s = Pic(round(L * k + 130), 445 if name == 'bmc-ex5' else 400, title)
    x0 = 75
    s.rect(x0, 95, L * k, 11, WOOD, INK, 1.6)
    if w(L / 2) > 0:
        load(s, x0, 95, k, w, 0, L, 26, BLUE, 13)
    for x, n, t in dl:
        down(s, x0 + k * x, 95, n, t)
    extra(s, x0)
    V, B = (lambda x: inside(L, (min(x, L - 1e-9),), pts, w, 300)[0][0]), (lambda x: inside(L, (x,), pts, w, 300)[0][1])
    s.t(30, 230, 'V', GREEN, 17), s.t(30, 382, 'M', BLUE, 17)
    diagram(s, x0, 225, k, L, V, H, GREEN, vlabs), diagram(s, x0, 377, k, L, B, M, BLUE, mlabs)
    save(s, name)


def ends(k, L, a, b):
    def go(s, x0):
        for x, t in ((x0 + 5, a), (x0 + k * L - 5, b)):
            arrow(s, x, 140, x, 109, GREEN, 3), s.t(x, 156, t, GREEN, 13)
    return go


def draw_beams():
    s = Pic(560, 300, 'Cut the beam')
    beam(s, 60, 80, 6, 72), down(s, 60 + 2 * 72, 80, 48, '600 N'), s.line(60 + 3.5 * 72, 40, 60 + 3.5 * 72, 130, ORANGE, 2.4, '7 5'), s.t(60 + 3.5 * 72 + 24, 48, 'cut', ORANGE)
    s.rect(60, 210, 3.5 * 72, 12, WOOD, INK, 1.6), down(s, 60 + 2 * 72, 210, 44, '600 N'), arrow(s, 65, 262, 65, 226, GREEN, 3), s.t(108, 262, '400 N', GREEN), arrow(s, 318, 182, 318, 246, ORANGE, 3), s.t(318, 264, 'V', ORANGE), s.arc(322, 216, 40, -75, 75, BLUE, 2.8, head=True), s.t(380, 222, 'M', BLUE)
    save(s, 'bmc-cut')
    s = Pic(560, 180, 'Signs')
    s.path('M 40 70 Q 140 150 240 70', WOOD, 16), s.path('M 40 70 Q 140 150 240 70', INK, 1), s.t(140, 160, 'sagging: M is +', GREEN), s.path('M 320 110 Q 420 30 520 110', WOOD, 16), s.path('M 320 110 Q 420 30 520 110', INK, 1), s.t(420, 160, 'hogging: M is −', RED)
    save(s, 'bmc-signs')
    C = CASES
    bmc('bmc-ex1', 'One load', 6, 68, C['ex1'][1], C['ex1'][2], ((2, 60, '600 N'),), ((1, 400, '400 N', 0, -8), (4, -200, '−200 N', 0, 18)), ((2, 800, '800 N m', 0, -8),), ends(68, 6, '400 N', '200 N'))
    bmc('bmc-ex2', 'A uniform load', 6, 68, C['ex2'][1], C['ex2'][2], (), ((0, 600, '600', -20, 6), (6, -600, '−600', 24, 6), (3, 0, '0 at 3 m', 36, -8)), ((3, 900, '900 N m', 0, -8),), lambda s, x: (ends(68, 6, '600 N', '600 N')(s, x), s.t(x + 204, 60, '200 N/m', BLUE, 13)))
    s = Pic(480, 470, 'A cantilever')
    x0, k = 90, 165
    s.wall(x0, 40, 150), s.rect(x0, 95, 2 * k, 11, WOOD, INK, 1.6), load(s, x0, 95, k, lambda x: 1, 0, 2, 26, BLUE, 12), s.t(x0 + 150, 60, '100 N/m', BLUE, 13), down(s, x0 + 2 * k - 5, 95, 56, '300 N')
    s.t(30, 230, 'V', GREEN, 17), s.t(30, 345, 'M', BLUE, 17), diagram(s, x0, 235, k, 2, lambda x: 500 - 100 * x, 55, GREEN, ((0, 500, '500 N', 24, -8), (2, 300, '300 N', -20, -8))), diagram(s, x0, 340, k, 2, lambda x: -300 * (2 - x) - 50 * (2 - x) ** 2, 85, BLUE, ((0, -800, '−800 N m', 10, 22),))
    save(s, 'bmc-ex3')
    bmc('bmc-ex4', 'Two kinds of load', 8, 54, C['ex4'][1], C['ex4'][2], ((2, 62, '400 N'),), ((0, 700, '700', -18, 4), (2, 500, '500', 16, -4), (2.5, 100, '100', 6, -8), (3, 0, '0 at 3 m', 46, -14), (8, -500, '−500', 24, 6)), ((3, 1250, '1250 N m', 8, -8),), lambda s, x: (ends(54, 8, '700 N', '500 N')(s, x), s.t(x + 330, 60, '100 N/m', BLUE, 13)))
    bmc('bmc-ex5', 'An overhang', 6, 68, C['ex5'][1], C['ex5'][2], ((2, 60, '600 N'), (6, 40, '200 N')), ((1, 200, '200', 0, -8), (3, -400, '−400', 0, 18), (5, 200, '200', 0, -8)), ((2, 400, '400 N m', 0, -8), (4, -400, '−400 N m', 0, 20), (3, 0, '0 at 3 m', 40, -10)),
        lambda s, x: [(arrow(s, x + q, 140, x + q, 109, GREEN, 3), s.t(x + q, 156, t, GREEN, 13)) for q, t in ((5, '200 N'), (4 * 68, '600 N'))], H=42, M=42)


def curve_(s, f, x0, y0, k, a, b, c=INK, w=3, n=80, dash=None):
    s.path('M ' + ' L '.join(f'{x0 + k * (a + (b - a) * i / n):.1f} {y0 - k * f(a + (b - a) * i / n):.1f}' for i in range(n + 1)), c, w, dash=dash)


def poles(s, xs, y, yb):
    for x in xs:
        s.line(x, y - 14, x, yb, BROWN, 8)


def draw_cables():
    s = Pic(600, 200, 'A clothes line')
    poles(s, (30, 270, 330, 570), 40, 185), s.line(30, 40, 150, 100, INK, 2.5), s.line(150, 100, 270, 40, INK, 2.5), curve_(s, lambda x: x * x * 60 / 120 ** 2, 450, 100, 1, -120, 120, INK, 2.5)
    for x, y in [(150, 100)] + [(450 + d, 100 - d * d * 60 / 14400) for d in (-80, -48, -16, 16, 48, 80)]:
        s.poly([(x - 14, y), (x + 14, y), (x + 11, y + 32), (x - 11, y + 32)], SKY, INK, 1.4)
    save(s, 'cbl-line')
    s = Pic(560, 330, 'A piece of cable')
    f = lambda x: x * x / 260  # noqa: E731
    curve_(s, f, 200, 240, 1, -60, 150, INK, 5)
    for x, sg in ((-60, -1), (150, 1)):
        px, py, m = 200 + x, 240 - f(x), 2 * x / 260
        arrow(s, px, py, px + sg * 90, py, BLUE, 3), arrow(s, px, py, px, py - 90 * abs(m), GREEN, 3), arrow(s, px, py, px + sg * 90, py - 90 * abs(m), RED, 3)
        s.t(px + sg * 104, py + 9, 'H', BLUE), s.t(px - sg * 14, py - 90 * abs(m) + 4, 'V', GREEN), s.t(px + sg * 102, py - 90 * abs(m) - 4, 'T', RED)
    s.arr(230, 246, 270, 50, 'loads', ORANGE)
    save(s, 'cbl-piece')
    s = Pic(600, 290, 'Slack and tight')
    for x, h, t in ((30, 3, '500 N'), (320, 1, '1240 N')):
        k = 31
        poles(s, (x, x + 8 * k), 60, 262), s.line(x, 60, x + 4 * k, 60 + h * k, INK, 3), s.line(x + 8 * k, 60, x + 4 * k, 60 + h * k, INK, 3), s.arr(x + 4 * k, 60 + h * k, 270, 50, '600 N', RED), s.t(x + 1.9 * k, 60 + h * k / 2 + 26, t, BLUE), s.line(x, 60, x + 8 * k, 60, GREY, 1.3, '5 4'), s.t(x + 4 * k + 8, 56 + h * k / 2 + 6, f'{h} m', GREY, 13, 'start')
    save(s, 'cbl-ex1')
    s = Pic(560, 300, 'Two loads')
    k, x, y = 46, 50, 60
    P = [(x, y), (x + 4 * k, y + 2 * k), (x + 8 * k, y + 4 / 3 * k), (x + 10 * k, y)]
    s.rope(*P, w=3), s.line(*P[0], *P[3], GREY, 1.3, '5 4'), s.arr(*P[1], 270, 62, '400 N', RED), s.arr(*P[2], 270, 50, '300 N', RED), s.t(x + 4 * k + 8, y + 50, '2 m', GREY, 13, 'start'), s.line(P[1][0], y, *P[1], GREY, 1.3, '5 4'), s.line(P[2][0], y, *P[2], GREY, 1.3, '5 4'), s.t(P[2][0] - 8, y + 34, '1.33 m', GREY, 13, 'end'), s.t(498, 104, '721 N', BLUE, anchor='start')
    for (px, py), n, dx, dy in zip(P, 'ABCD', (-16, -18, -16, 16), (0, 10, 16, 0)):
        s.circle(px, py, 6, INK), s.t(px + dx, py + dy, n)
    s.dim(x, 252, x + 4 * k, 252, '4 m', 14, BLUE), s.dim(x + 4 * k, 252, x + 8 * k, 252, '4 m', 14, BLUE), s.dim(x + 8 * k, 252, x + 10 * k, 252, '2 m', 14, BLUE)
    save(s, 'cbl-ex2')
    s = Pic(500, 310, 'Half a suspension cable')
    curve_(s, lambda x: x * x / 520, 90, 190, 1, 0, 300, INK, 4), s.rect(90, 238, 300, 12, WOOD, INK, 1.5)
    for i in range(1, 7):
        s.line(90 + 46 * i, 190 - (46 * i) ** 2 / 520, 90 + 46 * i, 238, GREY, 1.4)
    s.arr(90, 190, 180, 50, 'H', BLUE), s.arr(390, 190 - 173, 0, 44, 'H', BLUE), s.arr(240, 250, 270, 28, 'wL/2', RED), s.dim(390, 266, 240, 266, 'L/4', -14, GREY), s.dim(412, 190, 412, 17, 'h', 12, GREY), s.line(90, 190, 412, 190, GREY, 1.2, '5 4')
    save(s, 'cbl-road')
    s = Pic(560, 220, 'A footbridge')
    poles(s, (40, 520), 44, 205), curve_(s, lambda x: x * x / 80, 280, 104, 12, -20, 20, INK, 4), s.rect(40, 150, 480, 9, WOOD, INK, 1.4)
    for i in range(-9, 10):
        s.line(280 + 24 * i, 104 - 12 * (2 * i) ** 2 / 80, 280 + 24 * i, 150, GREY, 1.2)
    s.line(40, 44, 520, 44, GREY, 1.2, '5 4'), s.t(292, 78, '5 m', GREY, 13, 'start'), s.dim(40, 185, 520, 185, '40 m', 14, BLUE), s.t(150, 40 - 8, 'steepest here: 22 400 N', RED, 13)
    save(s, 'cbl-ex3')
    s = Pic(560, 200, 'A power line')
    poles(s, (40, 520), 44, 185), s.path('M ' + ' L '.join(f'{280 + 9.6 * x:.1f} {74 - 30 * x * x / 625:.1f}' for x in range(-25, 26)), INK, 2.6), s.line(40, 44, 520, 44, GREY, 1.2, '5 4'), s.t(290, 64, '1 m', GREY, 13, 'start'), s.dim(40, 150, 520, 150, '50 m', 14, BLUE), s.t(280, 98, '8 N/m', RED, 13)
    save(s, 'cbl-ex4')
    s = Pic(500, 340, 'A catenary')
    k, x0, y0 = 95, 250, 300
    curve_(s, math.cosh, x0, y0, k, -1.75, 1.75, INK, 4), s.line(20, y0, 480, y0, INK, 1.6), s.line(x0, y0, x0, 30, INK, 1.4), s.t(488, y0 - 8, 'x'), s.t(x0 + 14, 36, 'y'), s.t(x0 - 14, y0 - 42, 'c', RED), curve_(s, math.cosh, x0, y0, k, 0, 1.4, ORANGE, 6), s.t(x0 + 78, y0 - 142, 's', ORANGE, 17), s.circle(x0 + 1.4 * k, y0 - k * math.cosh(1.4), 6, RED), s.t(x0 + 1.4 * k + 12, y0 - k * math.cosh(1.4) + 14, '(x, y)', RED, anchor='start')
    save(s, 'cbl-cat')
    s = Pic(560, 285, 'A chain and a parabola')
    k, Y = 11.5, 195
    curve_(s, lambda x: x * x / 40, 280, Y, k, -20, 20, ORANGE, 2.4, dash='7 5')
    curve_(s, lambda x: 20 * math.cosh(x / 20) - 20, 280, Y, k, -20, 20, INK, 4), s.t(280, 150, 'parabola: 10 m deep', '#b45309', 13), s.t(280, 222, 'chain: 10.9 m deep', INK, 13), s.dim(50, 245, 510, 245, '40 m', 14, BLUE)
    save(s, 'cbl-ex5')


def draw_friction():
    s = Pic(500, 220, 'Bumps')
    up_ = [(60 + 20 * i, 110 + (9 if i % 2 else -5) + (4 if i % 3 == 0 else 0)) for i in range(20)]
    s.poly([(60, 40), *up_, (440, 40)], WOOD), s.poly([(60, 190), *[(x, y + 7) for x, y in up_], (440, 190)], SAND), s.arr(310, 70, 0, 80, 'pull', BLUE), s.arr(230, 70, 180, 80, 'friction', ORANGE), s.t(250, 160, 'the ground')
    save(s, 'frc-bumps')
    s = Pic(520, 290, 'Friction against the push')
    s.line(60, 240, 490, 240, INK, 2), s.line(60, 240, 60, 30, INK, 2), s.t(440, 264, 'your push'), s.t(66, 24, 'friction', anchor='start'), s.line(60, 240, 240, 70, BLUE, 4), s.line(240, 70, 256, 112, ORANGE, 4), s.line(256, 112, 480, 112, ORANGE, 4), s.line(60, 70, 240, 70, GREY, 1.3, '5 4'), s.t(250, 62, 'limit, μs N', RED, anchor='start'), s.t(370, 102, 'sliding, μk N', ORANGE), s.t(200, 170, 'still: friction = push', BLUE, anchor='start'), s.circle(240, 70, 6, RED)
    save(s, 'frc-graph')
    s = Pic(600, 310, 'The angle of friction')
    la, x, y = 26, 140, 195
    s.ground(30, 260, y), s.block(x, y - 24, 84, 46, None), s.arr(x, y, 90, 120, 'N', GREEN), s.arr(x, y, 180, 120 * math.tan(rad(la)), None, ORANGE), s.t(x - 40, y + 26, 'μN', ORANGE), s.arr(x, y, 90 + la, 120 / cos(la), None, RED), s.t(x - 74, y - 116, 'R', RED), s.arc(x, y, 60, 90, 90 + la, INK), s.t(x - 17, y - 72, 'λ', size=16)
    f = s.slope(560, 250, 240, math.tan(rad(la)), 'λ')
    s.block(*f(140, 21), 62, 40, None, -la), s.t(440, 290, 'about to slide', GREY)
    save(s, 'frc-angle')
    s = Pic(580, 210, 'Two pushes')
    for x, a, b, n in ((130, 50, 50, 'stays'), (410, 100, 60, 'slides')):
        s.ground(x - 110, x + 150, 130), s.block(x, 102, 76, 54, '200 N'), s.arr(x + 38, 102, 0, a * .8, f'{a} N', RED), s.arr(x - 38, 122, 180, b * .8, f'{b} N', ORANGE), s.t(x, 185, n)
    save(s, 'frc-ex1')
    s = Pic(480, 260, 'Pulling up and forward')
    a = deg(math.atan(.75))
    s.ground(30, 450, 170), s.block(190, 138, 90, 62, '200 N'), s.arr(235, 120, a, 125, '90.9 N', RED), s.arr(145, 160, 180, 75, None, ORANGE), s.t(98, 148, 'friction', ORANGE, 13), arrow(s, 190, 232, 190, 176, GREEN, 3), s.t(206, 226, 'N', GREEN), s.arc(235, 120, 38, 0, a, INK), s.line(235, 120, 300, 120, GREY, 1.2, '4 4'), s.t(284, 114, 'θ')
    save(s, 'frc-ex2')
    s = Pic(620, 270, 'Two ends of the range')
    for x0, P, fa, n in ((290, '20 N', 1, 'about to slide down'), (595, '100 N', 0, 'about to slide up')):
        f = s.slope(x0, 215, 240, .75)
        s.block(*f(165, 20), 58, 38, None, -a), s.arr(*f(195, 20), 180 - a, 40 if fa else 62, None, BLUE), s.t(*f(238 if fa else 262, 34), P, BLUE), s.arr(*(f(134, 6) if not fa else f(194, 4)), -a if not fa else 180 - a, 46, None, ORANGE), s.t(*f(200 if fa else 95, -26), '40 N', ORANGE), s.t(x0 - 120, 250, n)
    save(s, 'frc-ex3')
    s = Pic(460, 370, 'About to slip')
    f = ladder(s, 90, 300, 62, 3, 4)
    u = 1.63333 / 3
    s.arr(*f(1), 0, 62, '320 N', BLUE), down(s, f(.5)[0], f(.5)[1] - 2, 62, '200 N'), s.arr(*f(u), 270, 72, '600 N', RED), s.circle(*f(u), 8, RED), s.t(f(u)[0] + 30, f(u)[1] + 10, '2.72 m along', RED, 13, 'start'), arrow(s, 276, 348, 276, 304, GREEN, 3), s.t(318, 346, '800 N', GREEN), s.arr(270, 292, 180, 50, None, ORANGE), s.t(238, 326, '320 N', ORANGE)
    save(s, 'frc-ex4')
    s = Pic(560, 330, 'A wedge')
    al, la = 14, 16

    def wed(s, x, y, L):
        s.poly([(x, y), (x + L, y), (x + L, y - L * math.tan(rad(al)))], '#fca5a5')
        return lambda d: (x + d, y - d * math.tan(rad(al)))
    s.ground(30, 530, 250)
    g = wed(s, 150, 250, 260)
    q, r = g(60), g(230)
    s.poly([q, r, (r[0], 90), (q[0], 90)], WOOD), s.t((q[0] + r[0]) / 2 + 40, 130, 'load'), s.arr(500, 228, 180, 80, None, RED), s.t(460, 214, 'P', RED)
    m = g(145)
    s.line(*m, *at(*m, 90 + al, 70), GREY, 1.6, '5 4'), s.arr(*m, 90 + al + la, 82, None, BLUE), s.t(m[0] - 58, m[1] - 74, 'R1', BLUE), s.line(290, 250, 290, 310, GREY, 1.6, '5 4'), arrow(s, *at(290, 250, 270 - la, 66), 290, 252, GREEN, 3), s.t(256, 318, 'R2', GREEN), s.t(m[0] - 31, m[1] - 78, 'λ', size=15), s.t(280, 300, 'λ', size=15)
    save(s, 'frc-wedge')
    s = Pic(600, 330, 'Machine and wedge apart')
    al = 10
    s.poly([(80, 150), (230, 150 - 150 * math.tan(rad(al))), (230, 50), (80, 50)], WOOD), s.wall(76, 40, 170), s.t(155, 80, 'machine'), down(s, 200, 50, 26, '2000 N')
    c = (155, 137)
    b = at(*c, 270 - 24.04, 100)
    b2 = at(*c, -90 + 24.04, 100)
    arrow(s, *b2, *c, BLUE, 3.2), s.line(*c, c[0], c[1] + 100, GREY, 1.4, '5 4'), s.t(b2[0] + 14, b2[1] + 14, 'R1 = 2190 N', BLUE), s.t(126, 214, '24.04°', INK, 12.5)
    x = 340
    s.poly([(x, 220), (x + 200, 220), (x + 200, 220 - 200 * math.tan(rad(al)))], '#fca5a5')
    d = (x + 100, 220 - 100 * math.tan(rad(al)))
    arrow(s, *at(*d, 90 + 24.04, 95), *d, BLUE, 3.2), s.t(x + 48, 96, 'R1', BLUE), s.arr(x + 262, 208, 180, 56, None, RED), s.t(x + 236, 190, 'P', RED), arrow(s, x + 80, 290, x + 80, 224, GREEN, 3), s.t(x + 80, 308, '2000 N', GREEN), s.arr(x + 110, 232, 0, 62, '500 N', ORANGE)
    save(s, 'frc-ex5')
    s = Pic(480, 300, 'A rope round a post')
    x, y, r = 230, 130, 60
    s.ball(x, y, r, None, '#d6a94a'), s.path(f'M {x - r - 3} {y} A {r + 3} {r + 3} 0 0 1 {x + r + 3} {y}', INK, 5), s.arr(x - r - 3, y, 270, 60, 'T2', GREEN), s.arr(x + r + 3, y, 270, 118, 'T1', RED, w=4), s.arc(x, y, 34, 0, 180, INK, lab='θ', head=True), s.line(x - r, y, x + r, y, GREY, 1.2, '5 4')
    save(s, 'frc-post')
    s = Pic(610, 245, 'Turns multiply')
    for x, n, h, t in ((150, 1, 70, '329 N'), (430, 2, 125, '2170 N')):
        s.rect(x - 28, 20, 56, 190, '#d6a94a', INK, 1.8)
        for i in range(n):
            s.path(f'M {x - 30} {100 + 22 * i} Q {x} {118 + 22 * i} {x + 30} {100 + 22 * i}', INK, 5)
        s.arr(x - 30, 100, 180, 34, '50 N', GREEN), s.arr(x + 30, 100 + 22 * (n - 1), 0, h * .5, t, RED, w=3.6)
        s.t(x, 234, f'{n} turn' + 's' * (n > 1), GREY, 13)
    save(s, 'frc-ex6')
    s = Pic(520, 260, 'A belt on a pulley')
    x, y, r = 360, 125, 75
    s.ball(x, y, r, None, SAND), s.path(f'M 170 {y - r - 3} L {x} {y - r - 3} A {r + 3} {r + 3} 0 0 1 {x} {y + r + 3} L 170 {y + r + 3}', INK, 5), s.arr(170, y - r - 3, 180, 90, '500 N', RED, w=4), s.arr(170, y + r + 3, 180, 50, '228 N', GREEN, w=4), s.line(x, y, x, y - r, GREY, 1.6), s.t(x + 34, y - 28, '0.2 m', GREY, 13), s.circle(x, y, 5, INK), s.arc(x, y, 34, -60, 200, ORANGE, 2.6, head=True), s.t(x, y + 58, '54.4 N m', ORANGE, 13)
    save(s, 'frc-ex7')


def globe(s, x, y, r, fill=SKY):
    s.add(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{fill}" fill-opacity=".6" stroke="{INK}" stroke-width="2"/>')
    s.add(f'<ellipse cx="{x}" cy="{y}" rx="{r}" ry="{r * .28:.1f}" fill="none" stroke="{GREY}" stroke-width="1.4" stroke-dasharray="5 4"/>')


def draw_spheres():
    out = 'mathematics/images'

    def sv(s, n):
        save(s, 'sph-' + n, out)
    s = Pic(380, 290, 'What a sphere is')
    globe(s, 180, 145, 115)
    q = at(180, 145, 40, 115)
    s.line(180, 145, *q, RED, 3), s.circle(180, 145, 5, INK), s.circle(*q, 6, RED), s.t(168, 166, 'C(a, b, c)'), s.t(q[0] + 10, q[1] - 10, 'P(x, y, z)', RED, 13, 'start'), s.t(216, 98, 'r', RED, 17)
    sv(s, 'what')
    s = Pic(420, 270, 'Inside, on, outside')
    globe(s, 170, 135, 100), s.circle(170, 135, 4, INK)
    for d, t, c, a in ((55, 'inside: 3', GREEN, 115), (100, 'on: 9', BLUE, 35), (150, 'outside: 14', RED, -25)):
        q = at(170, 135, a, d)
        s.circle(*q, 6, c), s.t(q[0] + 10, q[1] + 5 - (8 if d == 100 else 0), t, c, 13, 'start')
    sv(s, 'where')
    s = Pic(620, 220, 'Three planes')
    for x, p, t in ((110, 88, 'misses'), (310, 60, 'touches'), (510, 32, 'cuts')):
        globe(s, x, 115, 60), s.line(x - 90, 115 - p, x + 90, 115 - p, ORANGE, 4), s.t(x, 205, t), s.line(x, 115, x, 115 - p, GREY, 1.6, '4 3'), s.t(x + 12, 118 - p / 2, 'p', GREY)
        if p == 60:
            s.circle(x, 55, 6, RED)
        if p == 32:
            h = sqrt(60 * 60 - 32 * 32)
            s.line(x - h, 83, x + h, 83, RED, 5)
    sv(s, 'planes')
    for n, c, r in (('ex1', '(1, −2, 3)', '4'), ('ex2', '(2, −3, 1)', '5')):
        s = Pic(300, 230, 'A sphere')
        globe(s, 150, 115, 92), s.line(150, 115, 242, 115, RED, 3), s.t(196, 106, r, RED, 17), s.circle(150, 115, 5, INK), s.t(138, 142, c)
        sv(s, n)
    s = Pic(420, 250, 'A diameter')
    globe(s, 205, 125, 100)
    p, q = at(205, 125, 205, 100), at(205, 125, 25, 100)
    s.line(*p, *q, RED, 3), s.circle(*p, 6, RED), s.circle(*q, 6, RED), s.circle(205, 125, 5, INK), s.t(p[0] - 10, p[1] + 8, 'A(1, 0, 2)', RED, 13, 'end'), s.t(q[0] + 26, q[1] - 12, 'B(5, 4, 4)', RED, 13), s.t(212, 150, '(3, 2, 3)', size=13), s.t(158, 130 - 0, '3', RED)
    sv(s, 'ex3')
    s = Pic(440, 280, 'A tangent plane')
    globe(s, 170, 170, 92)
    q = at(170, 170, 35, 92)
    d = at(0, 0, 125, 105)
    s.poly([(q[0] + d[0] - 10, q[1] + d[1]), (q[0] + d[0] + 24, q[1] + d[1] - 6), (q[0] - d[0] + 24, q[1] - d[1] - 6), (q[0] - d[0] - 10, q[1] - d[1])], ORANGE, ORANGE, 1.4, .35), s.line(170, 170, *q, RED, 3), arrow(s, *q, *at(*q, 35, 66), RED, 3), s.circle(*q, 5, INK), s.circle(170, 170, 5, INK), s.t(q[0] + 64, q[1] - 46, '(2, 1, 2)', RED, 13), s.t(300, 135, 'P(3, 3, 4)', INK, 13, 'start'), s.t(160, 193, '(1, 2, 2)', size=13)
    sv(s, 'ex4')
    s = Pic(360, 290, 'The cut')
    k = 24
    globe(s, 180, 155, 5 * k), s.line(60 - 20, 155 - 3 * k, 320, 155 - 3 * k, ORANGE, 3), s.poly([(180, 155), (180, 155 - 3 * k), (180 + 4 * k, 155 - 3 * k)], '#fecaca', RED, 2.6, .7), s.t(166, 124, '3', RED, 17), s.t(226, 74, '4', RED, 17), s.t(242, 130, '5', RED, 17)
    sv(s, 'ex5')
    s = Pic(420, 250, 'In and out')
    globe(s, 200, 125, 95)
    p, q = at(200, 125, 150, 95), at(200, 125, -20, 95)
    u = ((q[0] - p[0]) * .32, (q[1] - p[1]) * .32)
    arrow(s, p[0] - u[0], p[1] - u[1], q[0] + u[0], q[1] + u[1], BLUE, 3), s.circle(*p, 6, RED), s.circle(*q, 6, RED), s.t(p[0] + 14, p[1] - 12, '(1, 2, 2)', RED, 13, 'start'), s.t(q[0] + 14, q[1] - 8, '(2, −1, −2)', RED, 13, 'start')
    sv(s, 'ex6')


if __name__ == '__main__':
    check_laws(), check_rigid(), check_truss(), check_beams(), check_cables(), check_friction(), check_spheres()
    draw_laws(), draw_rigid(), draw_truss(), draw_beams(), draw_cables(), draw_friction(), draw_spheres()
    print(f'statics 113: every number holds, {SEEN} answers found in the lessons')
