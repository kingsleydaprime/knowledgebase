"""Check the numbers in statics lessons 02, 03, 05 and 06, then draw their pictures.

    python3 scripts/diagrams/statics_132.py

Run from the vault root. Every set of forces is added up again as vectors, with moments, and every load and shape is cut into
strips, so nothing here trusts the formulas in the lessons.
Output: statics/images/eql-*.svg, lam-*.svg, dst-*.svg and cen-*.svg.
"""
import math
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mechanics_kit import BLUE, GREEN, GREY, INK, ORANGE, RED, SAND, SKY, WOOD, Pic, Plot, area, arrow, at, deg, near, rad, sqrt  # noqa: E402

LESSONS = {2: '02-equilibrium-of-coplanar-forces', 3: '03-lamis-theorem-and-the-polygon-of-forces', 5: '05-distributed-forces', 6: '06-centroids-and-centres-of-gravity'}
OUT = 'statics/images'
SEEN = 0
cos, sin = (lambda a: math.cos(rad(a))), (lambda a: math.sin(rad(a)))


def said(n, *texts):
    """Each answer is printed in the lesson."""
    global SEEN
    clean = lambda v: re.sub(r'\\(?:mathbf|text|dfrac|tfrac|frac)|\\,|[{}\s*$]', '', str(v))  # noqa: E731
    t = clean(open(f'statics/{LESSONS[n]}.md').read())
    for x in texts:
        assert re.search(r'(?<![\d.])' + re.escape(clean(x)), t), (n, x)
        SEEN += 1


def f3(v):
    return f'{float(f"{v:.3g}"):g}'


def vec(F, a):
    """A force of size F at a degrees anticlockwise from the right."""
    return F * cos(a), F * sin(a)


def add(*fs):
    return sum(f[0] for f in fs), sum(f[1] for f in fs)


def still(*fs, tol=.02):
    """The forces at a point add up to nothing."""
    x, y = add(*fs)
    assert math.hypot(x, y) < tol * max(math.hypot(*f) for f in fs), (x, y)


def supports(L, w=lambda x: 0, points=(), n=20000):
    """The two end supports of a beam, from a load w(x) cut into strips, and point loads (force, place)."""
    h = L / n
    strips = [(w((i + .5) * h) * h, (i + .5) * h) for i in range(n)] + list(points)
    W, M = sum(f for f, _ in strips), sum(f * x for f, x in strips)
    return W - M / L, M / L, W, M / W


def centre(inside, x0, x1, y0, y1, n=600):
    """The centroid of a shape, by counting small squares."""
    dx, dy = (x1 - x0) / n, (y1 - y0) / n
    A = X = Y = 0
    for i in range(n):
        for j in range(n):
            x, y = x0 + (i + .5) * dx, y0 + (j + .5) * dy
            if inside(x, y):
                A, X, Y = A + 1, X + x, Y + y
    return A * dx * dy, X / A, Y / A


def ell_shape(x, y):
    return 0 <= x <= 6 and 0 <= y <= 2 or 0 <= x <= 2 and 0 <= y <= 8


def check_forces():
    x, y = add((30, 40), (-10, 24), (0, -43))
    near(math.hypot(30, 40), 50), near(math.hypot(10, 24), 26)
    assert (x, y) == (20, 21) and math.hypot(x, y) == 29 and f'{deg(math.atan2(y, x)):.1f}' == '46.4'
    said(2, '29 N', '46.4°')
    T = 60 / cos(30)
    still((0, -60), (T * sin(30), 0), vec(T, 120))
    assert f3(T) == '69.3' and f3(T / 2) == '34.6'
    said(2, '69.3 N', '34.6 N')
    still((-60, 0), (0, 80), (60, -80))
    said(2, '60 N', '80 N', '1 m', '900 N')
    a, b, *_ = supports(6, points=((600, 2), (200, 3)))
    near(a, 500), near(b, 300)
    said(2, '300 N', '500 N')
    a, b, *_ = supports(4, points=((200, 3), (400, 4.5)))
    near(a, 0, 1e-9)
    said(2, '0.5 m')
    assert math.hypot(12, 5) == 13 and f'{deg(math.atan(5 / 12)):.1f}' == '22.6' and math.hypot(8, 15) == 17 and f'{deg(math.atan(15 / 8)):.1f}' == '61.9'
    a, b, *_ = supports(8, points=((500, 6), (300, 4)))
    near(a, 275), near(b, 525), near(480 * 1.5, 400 * 1.8)
    assert f'{10 / cos(40):.1f}' == '13.1'
    said(2, '13 N', '22.6°', '17 N', '61.9°', '1.5 m', '525 N', '275 N', '13.1 N')


def lami(W, a1, a2):
    """Tensions in two ropes rising at a1 (left) and a2 (right) to the level, by solving the two balance equations."""
    d = cos(a1) * sin(a2) + sin(a1) * cos(a2)
    T1, T2 = W * cos(a2) / d, W * cos(a1) / d
    still(vec(T1, 180 - a1), vec(T2, a2), (0, -W), tol=1e-9)
    return T1, T2


def check_lami():
    T1, T2 = lami(100, 30, 60)
    assert (f3(T1), f3(T2)) == ('50', '86.6')
    said(3, '50 N', '86.6 N')
    T1, T2 = lami(200, 45, 30)
    assert (f3(T1), f3(T2), f'{T1:.1f}', f'{T2:.1f}') == ('179', '146', '179.3', '146.4')
    said(3, '179 N', '146 N', '207.06')
    T, N = 50 / cos(30), 50 * math.tan(rad(30))
    still(vec(T, 120), (N, 0), (0, -50), tol=1e-9)
    assert (f3(T), f3(N)) == ('57.7', '28.9')
    said(3, '57.7 N', '28.9 N')
    N, S = 90, math.hypot(240, 90)
    near(N * 4, 240 * 1.5)  # moments about the foot
    assert f3(S) == '256'
    said(3, '90 N', '256 N')
    x, y = add((30, 0), vec(40, 60), (0, 20))
    assert f3(math.hypot(x, y)) == '74.1' and f'{deg(math.atan2(y, x)):.1f}' == '47.5'
    said(3, '74.1 N', '47.5°')
    still((20, 0), (0, 15), (-8, 0), (0, -20), (-12, 5))
    said(3, '13 N', '22.6°')
    near(lami(40, 30, 30)[0], 40)
    k = 90 / sin(110)
    T1, T2 = k * sin(130), k * sin(120)
    still((0, -90), vec(T2, 270 + 130), vec(T1, 270 - 120), tol=1e-9)
    assert (f3(T1), f3(T2)) == ('73.4', '82.9')
    said(3, '40 N', '73.4 N', '82.9 N')
    still((8, 0), (0, 6), (-8, -6))
    x, y = add((10, 0), vec(10, 60), vec(10, 120))
    near(math.hypot(x, y), 20), near(deg(math.atan2(y, x)), 60)
    said(3, '20 N', '60°')


def check_loads():
    for w, L, pts, want, tell in (
            (lambda x: 200, 6, (), (600, 600, 1200, 3), ('1200 N', '600 N')),
            (lambda x: 300 * (x < 4), 8, (), (900, 300, 1200, 2), ('900 N', '300 N')),
            (lambda x: 400 * x / 6, 6, (), (400, 800, 1200, 4), ('800 N', '400 N')),
            (lambda x: 100 + 50 * x, 6, (), (600, 900, 1500, 3.6), ('1500 N', '3.6 m', '900 N')),
            (lambda x: 30 * x * x, 4, (), (160, 480, 640, 3), ('640 N', '3 m')),
            (lambda x: 50 + 200 * (x > 5), 10, ((700, 3),), (990, 1210, 2200, 5.5), ('1210 N', '990 N')),
            (lambda x: 120, 5, (), (300, 300, 600, 2.5), ('600 N', '300 N')),
            (lambda x: 250 * (x > 8), 12, (), (500 / 3, 2500 / 3, 1000, 10), ('833 N', '167 N')),
            (lambda x: 600 - 600 * x / 9, 9, (), (1800, 900, 2700, 3), ('900 N', '1800 N')),
            (lambda x: 40 * x, 3, (), (60, 120, 180, 2), ('180 N', '2 m'))):
        got = supports(L, w, pts)
        for g, v in zip(got, want):
            assert abs(g - v) < 1e-3 * max(1, abs(v)), (got, want)
        said(5, *tell)
    _, _, W, y = supports(2, lambda h: 1000 * 10 * h * 3)
    near(W, 60000, 1), near(2 - y, .6667, 1e-3)
    said(5, '60\\,000 N', '0.667 m')


def check_centres():
    near((50 * 4 + 20 * 10) / 100, 4)
    said(6, '4 m')
    A, x, y = centre(ell_shape, 0, 6, 0, 8)
    near(x, 2, .02), near(y, 3, .02)
    said(6, '2 cm', '3 cm')
    A, x, y = centre(lambda x, y: not (5 < x < 7 and 2 < y < 4), 0, 8, 0, 6, 480)
    near(A, 44, .1), near(x, 168 / 44, .01), near(y, 3, .01)
    assert f3(168 / 44) == '3.82'
    said(6, '3.82 cm')
    A, x, y = centre(lambda x, y: y <= 4 or y <= 7 - abs(x - 3), 0, 6, 0, 7)
    near(A, 33, .1), near(y, 93 / 33, .01)
    assert f3(93 / 33) == '2.82'
    said(6, '2.82 m')
    A, x, y = centre(lambda x, y: y <= x * x, 0, 3, 0, 9)
    near(A, 9, .03), near(x, 2.25, .01), near(y, 2.7, .01)
    said(6, '2.25', '2.7')
    A, x, y = centre(lambda x, y: x * x + y * y <= 9, -3, 3, 0, 3)
    near(y, 4 / math.pi, .01)
    assert f3(4 / math.pi) == '1.27'
    said(6, '4r3\\pi', '1.27')
    assert f'{deg(math.atan(2 / 5)):.1f}' == '21.8' and f'{deg(math.atan(.25)):.1f}' == '14.0'
    said(6, '21.8°', '14.0°')
    near((10 + 80 + 110) / 40, 5)
    A, x, y = centre(lambda x, y: y > 6 or 2 < x < 4, 0, 6, 0, 8)
    near(y, 5, .02)
    A, x, y = centre(lambda x, y: math.hypot(x - 7, y - 5) > 2, 0, 10, 0, 10)
    near(x, 4.71, .01)
    A, x, y = centre(lambda x, y: y <= 2 * x, 0, 6, 0, 12)
    near(x, 4, .02), near(y, 4, .02)
    said(6, '5 m', '5 cm', '4.71 cm', '4')


def save(s, n):
    s.save(n + '.svg', OUT)


def sup(s, x, y, lab=None):
    """A triangle support whose tip is at (x, y)."""
    s.poly([(x, y), (x - 13, y + 22), (x + 13, y + 22)], SAND)
    if lab:
        s.t(x, y + 40, lab)


def beam(s, x0, y, L, k, marks=True):
    s.rect(x0, y, L * k, 12, WOOD, INK, 1.6), sup(s, x0 + 6, y + 12, 'A'), sup(s, x0 + L * k - 6, y + 12, 'B')


def load(s, x0, y, k, w, a, b, h, c=BLUE, n=9, labs=()):
    """A load diagram over a beam whose top is y: w(x) from a to b, h pixels for the greatest value."""
    top = max(w(a + (b - a) * i / 60) for i in range(61))
    P = lambda x: (x0 + k * x, y - h * w(x) / top)  # noqa: E731
    pts = [P(a + (b - a) * i / 60) for i in range(61)]
    s.poly([(x0 + k * a, y), *pts, (x0 + k * b, y)], c, c, 1.8, .18)
    for i in range(n):
        x = a + (b - a) * i / (n - 1)
        p = P(x)
        if y - p[1] > 16:
            arrow(s, *p, p[0], y - 2, c, 1.6)
    return P


def down(s, x, y, n, lab, c=RED):
    """A single force that ends on the beam at (x, y)."""
    arrow(s, x, y - n, x, y - 2, c, 3.2), s.t(x, y - n - 8, lab, c)


def up(s, x, y, lab):
    arrow(s, x, y + 52, x, y + 4, GREEN, 3), s.t(x, y + 68, lab, GREEN)


def draw_eql():
    s = Pic(420, 260, 'Coplanar forces')
    s.poly([(60, 230), (330, 230), (400, 40), (130, 40)], '#ecfdf5', GREY, 1.4)
    s.arr(230, 135, 20, 95, 'P', RED), s.arr(230, 135, 145, 90, 'Q', BLUE), s.arr(230, 135, 260, 72, 'R', GREEN), s.ball(230, 135, 12, fill='#ffffff')
    save(s, 'eql-ring')
    s = Pic(420, 250, 'Splitting a force')
    a = deg(math.atan(.75))
    s.arr(70, 200, a, 250, '50 N', RED), s.arr(70, 200, 0, 200, None, BLUE), s.arr(270, 200, 90, 150, None, GREEN), s.t(170, 224, '40 N along', BLUE), s.t(284, 130, '30 N up', GREEN, anchor='start'), s.arc(70, 200, 45, 0, a, INK), s.t(130, 190, 'θ')
    save(s, 'eql-split')
    s = Pic(560, 300, 'Three pulls and their resultant')
    k = 2.6
    for x, fs in ((150, ((30, 40, '50 N', BLUE), (-10, 24, '26 N', GREEN), (0, -43, '43 N', ORANGE))), (400, ((20, 21, '29 N', RED),))):
        for u, v, lab, c in fs:
            s.arr(x, 160, deg(math.atan2(v, u)), k * math.hypot(u, v), lab, c)
        s.ball(x, 160, 10, fill='#ffffff')
    s.arc(400, 160, 40, 0, 46.4, INK), s.line(400, 160, 470, 160, GREY, 1.4, '5 4'), s.t(462, 146, '46.4°', size=13), s.t(285, 166, '=', size=24)
    save(s, 'eql-ex1')
    s = Pic(460, 250, 'A moment')
    s.ball(90, 125, 26, fill=SAND), s.rect(90, 113, 270, 24, SAND, INK, 2), s.ball(90, 125, 12, fill='#ffffff'), s.t(90, 84, 'nut', GREY), s.arr(345, 113, 270, 105, 'F', RED), s.dim(90, 175, 345, 175, 'd', 16, BLUE), s.arc(90, 125, 62, 60, -30, GREEN, head=True)
    save(s, 'eql-moment')
    s = Pic(420, 320, 'A lamp and two strings')
    s.line(90, 25, 250, 25, INK, 4), s.line(170, 25, 170, 300, GREY, 1.4, '6 5')
    x, y = 170 + 175 * math.tan(rad(30)), 200
    s.line(170, 25, x, y, INK, 2), s.ball(x, y, 15), s.arr(x, y, 270, 78, '60 N', RED), s.arr(x, y, 0, 60, 'P', BLUE), s.arr(x, y, 120, 92, None, GREEN), s.t(x + 4, y - 72, 'T', GREEN), s.arc(170, 25, 60, 270, 300, INK), s.t(192, 106, '30°', size=13)
    save(s, 'eql-ex2')
    s = Pic(520, 330, 'A crate on a smooth ramp')
    f = s.slope(480, 285, 340, .75)
    a = deg(math.atan(.75))
    c = f(230, 24)
    s.block(*c, 66, 48, None, -a), s.arr(*f(263, 24), 180 - a, 75, 'T', BLUE), s.arr(*f(230, 48), 90 - a, 65, 'N', GREEN), s.arr(*c, 270, 100, '100 N', RED), s.arr(*c, -a, 60, None, ORANGE), s.t(*f(150, 40), '60 N', ORANGE), s.arr(*c, 270 - a, 80, '80 N', ORANGE)
    save(s, 'eql-ex3')
    s = Pic(520, 220, 'A seesaw')
    sup(s, 260, 122), s.rect(60, 110, 400, 12, WOOD, INK, 1.6), down(s, 80, 110, 60, '300 N'), down(s, 350, 110, 85, '600 N'), s.dim(80, 175, 260, 175, '2 m', 15, BLUE), s.dim(260, 175, 350, 175, '1 m', 15, BLUE)
    save(s, 'eql-ex4')
    s = Pic(560, 290, 'A plank on two supports')
    k = 75
    s.rect(50, 120, 6 * k, 12, WOOD, INK, 1.6), down(s, 50 + 2 * k, 120, 80, '600 N'), down(s, 50 + 3 * k, 120, 45, '200 N'), up(s, 54, 132, '500 N'), up(s, 46 + 6 * k, 132, '300 N'), s.t(30, 122, 'A'), s.t(68 + 6 * k, 122, 'B'), s.dim(50, 225, 50 + 2 * k, 225, '2 m', 15, BLUE), s.dim(50, 262, 50 + 3 * k, 262, '3 m', 15, BLUE)
    save(s, 'eql-ex5')
    s = Pic(560, 240, 'About to tip')
    s.rect(50, 110, 6 * k, 12, WOOD, INK, 1.6), sup(s, 56, 126), sup(s, 50 + 4 * k, 122, 'C'), s.t(30, 118, 'A'), down(s, 50 + 3 * k, 110, 50, '200 N'), down(s, 50 + 4.5 * k, 110, 75, '400 N'), s.dim(50 + 3 * k, 195, 50 + 4 * k, 195, '1 m', 15, BLUE), s.dim(50 + 4 * k, 195, 50 + 4.5 * k, 195, '0.5', 15, BLUE)
    save(s, 'eql-ex6')


def chain(s, x, y, fs, k):
    """Arrows tip to tail, (Fx, Fy, label, colour, where the label sits). Gives back every corner."""
    q = [(x, y)]
    for u, v, lab, c, (dx, dy) in fs:
        x2, y2 = x + k * u, y - k * v
        arrow(s, x, y, x2, y2, c, 3)
        if lab:
            s.t((x + x2) / 2 + dx, (y + y2) / 2 + dy, lab, c)
        x, y = x2, y2
        q.append((x, y))
    return q


def hang(s, x, y, a1, a2, r, names, W, L1, L2):
    """Two ropes from a level ceiling to a point."""
    top = y - r
    p, q = x - r / math.tan(rad(a1)), x + r / math.tan(rad(a2))
    s.line(p - 25, top, q + 25, top, INK, 4), s.line(x, y, p, top, INK, 2), s.line(x, y, q, top, INK, 2)
    s.arr(x, y, 180 - a1, L1, None, BLUE), s.arr(x, y, a2, L2, None, GREEN), s.arr(x, y, 270, 80, W, RED), s.circle(x, y, 6, INK)
    s.t(p + 58, top + 20, f'{a1}°', size=13), s.t(q - 48, top + 20, f'{a2}°', size=13)
    u, v = at(x, y, 180 - a1, L1), at(x, y, a2, L2)
    s.t(u[0] - 4, u[1] + 24, names[0], BLUE, anchor='end'), s.t(v[0] + 14, v[1] + 16, names[1], GREEN, anchor='start')


def draw_lam():
    s = Pic(560, 280, 'The triangle of forces')
    P, Q = vec(120, 25), vec(110, 150)
    R = tuple(-v for v in add(P, Q))
    for v, n, c in ((P, 'P', RED), (Q, 'Q', BLUE), (R, 'R', GREEN)):
        s.arr(150, 135, deg(math.atan2(v[1], v[0])), math.hypot(*v), n, c)
    s.ball(150, 135, 9, fill='#ffffff')
    q = chain(s, 370, 180, ((*P, 'P', RED, (8, 24)), (*Q, 'Q', BLUE, (14, -6)), (*R, 'R', GREEN, (-14, 0))), 1.15)
    near(q[0][0], q[-1][0]), near(q[0][1], q[-1][1])
    save(s, 'lam-triangle')
    s = Pic(380, 330, "Lami's theorem")
    for a, n, c in ((25, 'P', RED), (150, 'Q', BLUE), (265, 'R', GREEN)):
        s.arr(190, 165, a, 125, n, c)
    for a1, a2, n, c in ((150, 265, 'α', RED), (265, 385, 'β', BLUE), (25, 150, 'γ', GREEN)):
        s.arc(190, 165, 38 if n != 'β' else 46, a1 + 3, a2 - 3, c, lab=n, size=17)
    s.ball(190, 165, 7, fill='#ffffff')
    save(s, 'lam-angles')
    s = Pic(480, 290, 'A lamp on two wires')
    hang(s, 240, 170, 30, 60, 120, ('T1', 'T2'), '100 N', 72, 104)
    s.arc(240, 170, 30, 60, 150, INK), s.t(234, 128, '90°', size=13), s.arc(240, 170, 34, -90, 60, GREY), s.t(292, 190, '150°', GREY, 13), s.arc(240, 170, 40, 150, 270, GREY), s.t(180, 200, '120°', GREY, 13)
    save(s, 'lam-ex1')
    s = Pic(640, 290, 'A sign on two chains')
    hang(s, 150, 150, 45, 30, 105, ('T1', 'T2'), '200 N', 98, 80)
    T1, T2 = lami(200, 45, 30)
    chain(s, 470, 70, ((0, -200, '200 N', RED, (-32, 0)), (*vec(T2, 30), 'T2', GREEN, (12, 20)), (*vec(T1, 135), 'T1', BLUE, (16, -8))), .9)
    save(s, 'lam-ex2')
    s = Pic(360, 330, 'A ball against a wall')
    s.wall(90, 20, 320)
    r = 42
    x, y = 90 + r, 215
    top = y - r / math.tan(rad(30)) * 1
    s.line(90, y - r / math.tan(rad(30)), x, y, INK, 1.4, '5 4'), s.ball(x, y, r)
    L = r / sin(30)
    e = at(x, y, 120, r)
    s.line(90, top, *e, INK, 2.4), s.arr(x, y, 120, 78, None, GREEN), s.t(x - 14, y - 58, 'T', GREEN, anchor='start'), s.arr(x, y, 0, 80, 'N', BLUE), s.arr(x, y, 270, 82, '50 N', RED), s.circle(x, y, 5, INK), s.t(72, top + 34, '30°', size=13, anchor='end'), near(L * cos(30), y - top)
    save(s, 'lam-ex3')
    s = Pic(440, 380, 'A ladder and the three-force rule')
    k, x0, y0 = 62, 90, 330
    foot, mid, topp = (x0 + 3 * k, y0), (x0 + 1.5 * k, y0 - 2 * k), (x0, y0 - 4 * k)
    s.wall(x0, 30, y0), s.ground(x0, 420, y0), s.line(*foot, *topp, '#b45309', 6)
    X = (x0 + 1.5 * k, y0 - 4 * k)
    s.line(*mid, *X, GREY, 1.6, '6 5'), s.line(*foot, *X, GREY, 1.6, '6 5'), s.line(*topp, *X, GREY, 1.6, '6 5'), s.circle(*X, 6, ORANGE), s.t(X[0] + 12, X[1] - 10, 'they meet here', ORANGE, 13, 'start')
    s.arr(*topp, 0, 60, None, BLUE), s.t(x0 + 34, topp[1] - 12, 'N', BLUE), s.arr(*mid, 270, 85, '240 N', RED), s.arr(*foot, deg(math.atan2(4, -1.5)), 95, None, GREEN), s.t(foot[0] - 2, foot[1] - 88, 'S', GREEN, anchor='start'), s.dim(x0, 352, foot[0], 352, '3 m', 15), s.dim(290 + 40, topp[1], 330, y0, '4 m', -14)
    save(s, 'lam-ex4')
    s = Pic(560, 260, 'The order does not matter')
    A, B, C = (55, 0, None, BLUE, (0, 0)), (35, 60, None, GREEN, (0, 0)), (-20, 45, None, ORANGE, (0, 0))
    for x, o in ((70, (A, B, C)), (330, (C, A, B))):
        q = chain(s, x, 225, o, 1.75)
        arrow(s, *q[0], *q[-1], RED, 3.4), s.circle(*q[0], 6, INK), s.t(q[0][0] - 4, q[0][1] + 24, 'start', GREY, 13), s.t(q[-1][0] + 12, q[-1][1] + 2, 'end', GREY, 13, 'start')
    save(s, 'lam-order')
    s = Pic(420, 320, 'A resultant by drawing')
    k = 4.6
    q = chain(s, 70, 285, ((30, 0, '30 N', BLUE, (0, 22)), (*vec(40, 60), '40 N', GREEN, (34, 6)), (0, 20, '20 N', ORANGE, (32, 4))), k)
    arrow(s, *q[0], *q[-1], RED, 3.4), s.t(150, 150, '74.1 N', RED), s.arc(70, 285, 55, 0, 47.5, INK), s.t(138, 262, '47.5°', size=13)
    save(s, 'lam-ex5')
    s = Pic(480, 330, 'The missing force')
    k = 12.5
    q = chain(s, 90, 225, ((20, 0, '20 N', BLUE, (-20, 22)), (0, 15, '15 N', GREEN, (30, 0)), (-8, 0, '8 N', ORANGE, (0, -12)), (0, -20, '20 N', '#7c3aed', (-28, -40))), k)
    arrow(s, *q[-1], *q[0], RED, 3.4), s.circle(*q[0], 6, INK), s.t(64, 220, 'start', GREY, 13, 'end'), s.t(160, 288, '13 N closes it', RED), near(math.dist(q[-1], q[0]), 13 * k)
    save(s, 'lam-ex6')


def draw_dst():
    s = Pic(600, 220, 'One point, or spread out')
    s.rect(30, 130, 230, 12, WOOD, INK, 1.6), sup(s, 42, 142), sup(s, 248, 142), down(s, 145, 130, 70, 'one point')
    s.rect(330, 130, 230, 12, WOOD, INK, 1.6), sup(s, 342, 142), sup(s, 548, 142), load(s, 330, 130, 230, lambda x: 1, 0, 1, 48, '#b45309'), s.t(445, 68, 'spread out', '#b45309')
    save(s, 'dst-what')
    s = Pic(640, 200, 'Load diagrams')
    for i, (n, w) in enumerate((('uniform', lambda x: 1), ('triangle', lambda x: x), ('trapezium', lambda x: .35 + .65 * x))):
        x = 25 + 208 * i
        s.rect(x, 130, 175, 11, WOOD, INK, 1.6), load(s, x, 130, 175, w, 0, 1, 82, n=8), s.t(x + 87, 170, n)
    save(s, 'dst-shapes')
    s = Pic(600, 250, 'Where the resultant acts')
    for i, (w, c, a, b) in enumerate(((lambda x: 1, .5, 'L/2', 'L/2'), (lambda x: x, 2 / 3, '2L/3', 'L/3'))):
        x, k = 30 + 290 * i, 240
        s.rect(x, 150, k, 11, WOOD, INK, 1.6), load(s, x, 150, k, w, 0, 1, 80, n=9), down(s, x + c * k, 150, 112, 'W'), s.dim(x, 190, x + c * k, 190, a, 16), s.dim(x + c * k, 190, x + k, 190, b, 16)
        near(supports(1, w)[3], c, 1e-4)
    save(s, 'dst-two')

    def fig(name, L, parts, forces, marks, k, h=90, ends=None, height=250):
        s = Pic(round(L * k + 100), height, name)
        y = 150
        beam(s, 50, y, L, k)
        for w, a, b, hh, c in parts:
            load(s, 50, y, k, w, a, b, hh, c)
        for x, n, lab in forces:
            down(s, 50 + k * x, y, n, lab)
        for j, (x, lab) in enumerate(marks):
            s.dim(50, 212 + 26 * j, 50 + k * x, 212 + 26 * j, lab, 15, BLUE)
        if ends:
            s.t(24, y + 30, ends[0], GREEN, 13), s.t(50 + L * k + 28, y + 30, ends[1], GREEN, 13)
        return s
    s = fig('An even load', 6, ((lambda x: 1, 0, 6, 60, BLUE),), ((3, 100, '1200 N'),), ((3, '3 m'),), 70, ends=('600', '600'))
    s.t(110, 80, '200 N/m', BLUE, 13), save(s, 'dst-ex1')
    s = fig('Half loaded', 8, ((lambda x: 1, 0, 4, 60, BLUE),), ((2, 100, '1200 N'),), ((2, '2 m'),), 55, ends=('900', '300'))
    s.t(232, 80, '300 N/m', BLUE, 13), save(s, 'dst-ex2')
    s = fig('A triangular load', 6, ((lambda x: x, 0, 6, 90, BLUE),), ((4, 112, '1200 N'),), ((4, '4 m'),), 70, ends=('400', '800'))
    s.t(462, 50, '400 N/m', BLUE, 13), save(s, 'dst-ex3')
    s = Pic(520, 260, 'A trapezium in two parts')
    beam(s, 50, 150, 6, 70)
    s.poly([(50, 150), (470, 150), (470, 128), (50, 128)], BLUE, BLUE, 1.6, .25), s.poly([(50, 128), (470, 128), (470, 62)], ORANGE, ORANGE, 1.6, .25), s.t(145, 144, '600 N', BLUE, 13), s.t(400, 118, '900 N', '#b45309', 13), down(s, 50 + 3.6 * 70, 150, 118, '1500 N'), s.dim(50, 215, 50 + 3.6 * 70, 215, '3.6 m', 15, BLUE)
    save(s, 'dst-ex4')
    s = fig('A curved load', 4, ((lambda x: x * x, 0, 4, 105, BLUE),), ((3, 118, '640 N'),), ((3, '3 m'),), 95)
    s.t(180, 110, 'w = 30x²', BLUE), save(s, 'dst-ex5')
    s = Pic(560, 295, 'Everything together')
    beam(s, 50, 160, 10, 46), load(s, 50, 160, 46, lambda x: 1, 0, 10, 20, GREY, 14), s.poly([(280, 140), (510, 140), (510, 78), (280, 78)], '#b45309', '#b45309', 1.6, .18), s.t(395, 114, 'sand, 200 N/m', '#b45309', 13), down(s, 50 + 3 * 46, 160, 95, '700 N'), s.t(100, 132, '50 N/m', GREY, 12.5), down(s, 50 + 7.5 * 46, 80, 32, '1000 N'), s.dim(50, 226, 50 + 3 * 46, 226, '3 m', 15, BLUE), s.dim(50, 264, 50 + 7.5 * 46, 264, '7.5 m', 15, BLUE)
    save(s, 'dst-ex6')
    s = Pic(470, 300, 'Water against a wall')
    s.rect(210, 50, 190, 200, '#bfdbfe'), s.line(210, 50, 400, 50, '#3b82f6', 2.5), s.line(204, 30, 204, 252, INK, 12), s.ground(60, 420, 252)
    for i in range(1, 9):
        h = i / 8
        arrow(s, 214 + 110 * h, 50 + 200 * h - 4, 214, 50 + 200 * h - 4, BLUE, 1.7)
    s.line(212, 50, 326, 250, BLUE, 1.8), arrow(s, 206, 250 - 66.7, 120, 250 - 66.7, RED, 3.4), s.t(112, 189, '60 000 N', RED, anchor='end'), s.dim(160, 250, 160, 183.3, '0.667 m', -10, GREY), s.dim(415, 50, 415, 250, '2 m', -12)
    save(s, 'dst-ex7')


def mark(p, x, y, lab, dx=9, dy=-8, c=RED, anchor='start'):
    p.dot(x, y, lab, c, dx, dy, anchor)


def draw_cen():
    s = Pic(560, 200, 'Balance points')
    s.rect(30, 80, 220, 16, WOOD, INK, 1.8), s.poly([(140, 98), (128, 160), (152, 160)], '#f5d0a9'), s.t(140, 62, 'G', RED), s.circle(140, 88, 5, RED), s.t(140, 185, 'ruler', GREY, 13)
    s.rect(330, 82, 170, 12, WOOD, INK, 1.8), s.rect(488, 56, 40, 64, '#9ca3af', INK, 1.8)
    g = (170 * 12 * 1 * 415 + 40 * 64 * 6 * 508) / (170 * 12 + 40 * 64 * 6)
    s.circle(g, 88, 5, RED), s.t(g, 46, 'G', RED), s.poly([(g, 96), (g - 12, 160), (g + 12, 160)], '#f5d0a9'), s.t(430, 185, 'hammer', GREY, 13)
    save(s, 'cen-balance')
    s = Pic(600, 210, 'Shapes to know')
    s.rect(30, 50, 140, 100, SKY, INK, 2), s.circle(100, 100, 5, RED), s.line(30, 50, 170, 150, GREY, 1, '5 4'), s.line(30, 150, 170, 50, GREY, 1, '5 4')
    s.poly([(220, 150), (370, 150), (270, 30)], SKY), s.circle((220 + 370 + 270) / 3, 110, 5, RED), s.dim(385, 110, 385, 150, 'h/3', -10)
    s.path('M 440 150 A 70 70 0 0 1 580 150 Z', INK, 2, SKY), s.circle(510, 150 - 4 * 70 / 3 / math.pi, 5, RED), s.dim(430, 150, 430, 150 - 29.7, '', 10), s.t(510, 180, '4r/3π above the flat side', RED, 12.5)
    save(s, 'cen-shapes')
    s = Pic(560, 210, 'Bags on a pole')
    s.rect(40, 80, 460, 10, WOOD, INK, 1.6)
    for x, w in ((0, 30), (4, 50), (10, 20)):
        X = 44 + 45.2 * x
        s.line(X, 90, X, 112, INK, 2), s.ball(X, 112 + w * .45, w * .45, fill='#fca5a5'), s.t(X, 118 + 50 * .9 + 18, f'{w} N', RED)
    arrow(s, 44 + 4 * 45.2, 76, 44 + 4 * 45.2, 28, GREEN, 3.2)
    s.t(44 + 4 * 45.2 + 14, 40, 'hold here, at 4 m', GREEN, anchor='start')
    save(s, 'cen-ex1')

    def plate(name, w, h, k, xt, yt, title):
        s = Pic(round(w * k + 90), round(h * k + 70), title)
        return s, Plot(s, (40, 20, w * k, h * k), (0, w), (0, h), xt, yt)
    s, p = plate('ex2', 7, 9, 34, (2, 6), (2, 8), 'An L-shape')
    s.poly([p.P(*q) for q in ((0, 0), (6, 0), (6, 2), (0, 2))], BLUE, INK, 2, .3), s.poly([p.P(*q) for q in ((0, 2), (2, 2), (2, 8), (0, 8))], GREEN, INK, 2, .3)
    p.seg(3, 1, 1, 5, GREY), mark(p, 3, 1, '(3, 1)', c=BLUE), mark(p, 1, 5, '(1, 5)', -20, -14, GREEN), mark(p, 2, 3, 'G (2, 3)', 10, 5), save(s, 'cen-ex2')
    s, p = plate('ex3', 9, 7, 40, (4, 8), (3, 6), 'A plate with a hole')
    s.poly([p.P(*q) for q in ((0, 0), (8, 0), (8, 6), (0, 6))], SKY), s.poly([p.P(*q) for q in ((5, 2), (7, 2), (7, 4), (5, 4))], '#ffffff'), mark(p, 6, 3, None, c=GREY), mark(p, 4, 3, None, c=GREY), mark(p, 168 / 44, 3, 'G (3.82, 3)', -9, -10, anchor='end'), save(s, 'cen-ex3')
    s, p = plate('ex4', 7, 8, 38, (3, 6), (2, 4, 7), 'The front of a house')
    s.poly([p.P(*q) for q in ((0, 0), (6, 0), (6, 4), (0, 4))], SKY), s.poly([p.P(*q) for q in ((0, 4), (6, 4), (3, 7))], '#fca5a5'), p.seg(3, 0, 3, 7, GREY), mark(p, 3, 2, 'rectangle, 2 m', c=BLUE, dy=14), mark(p, 3, 5, '5 m', c=INK), mark(p, 3, 93 / 33, 'G, 2.82 m', dy=0), save(s, 'cen-ex4')
    s = Pic(420, 330, 'Under a curve')
    p = Plot(s, (40, 20, 330, 270), (0, 3.4), (0, 9.8), (1, 2, 3), (3, 6, 9))
    p.shade(lambda x: x * x, 0, 3), p.curve(lambda x: x * x, 0, 3.1), p.seg(3, 0, 3, 9, INK, None), mark(p, 2.25, 2.7, 'G', 10, 5), p.text(1.1, 5.4, 'G (2.25, 2.7)', RED), save(s, 'cen-ex5')
    s = Pic(460, 260, 'A half circle')
    p = Plot(s, (30, 20, 390, 200), (-3.4, 3.4), (0, 3.49), (-3, 3), (3,))
    p.shade(lambda x: sqrt(max(0, 9 - x * x)), -3, 3), p.curve(lambda x: sqrt(max(0, 9 - x * x)), -3, 3), mark(p, 0, 4 / math.pi, 'G, 1.27 up', 12, 5), save(s, 'cen-ex6')
    s = Pic(380, 400, 'An L-shape hanging from its corner')
    k, t, X, Y = 34, math.atan(.4), 170, 50

    def H(x, y):
        """Turn the plate about the pin (0, 8) until G is straight below it."""
        u, v = x * k, (y - 8) * k
        return X + u * math.cos(t) + v * math.sin(t), Y - (-u * math.sin(t) + v * math.cos(t))
    near(H(2, 3)[0], X, 1e-6)
    s.poly([H(*q) for q in ((0, 8), (2, 8), (2, 2), (6, 2), (6, 0), (0, 0))], SKY), s.line(X, Y, X, 385, GREY, 1.6, '6 5'), s.circle(X, Y, 7, INK), s.t(X, 32, 'pin'), s.circle(*H(2, 3), 6, RED), s.t(H(2, 3)[0] + 16, H(2, 3)[1] + 5, 'G', RED), s.arc(X, Y, 120, 270 - deg(t), 270, ORANGE), s.t(X - 28, Y + 146, '21.8°', ORANGE, 13)
    save(s, 'cen-ex7')
    s = Pic(600, 290, 'Safe, and about to fall')
    for x0, b, h, n in ((290, 90, 50, 'safe'), (580, 45, 130, 'falls')):
        tan = .36
        f = s.slope(x0, 245, 250, tan, '')
        a = deg(math.atan(tan))
        c = f(120, h / 2)
        s.block(*c, b, h, None, -a), s.circle(*c, 5, RED), s.line(*c, c[0], 245, RED, 2, '6 5'), s.t(x0 - 125, 275, n)
        assert (h / 2 * tan > b / 2) == (n == 'falls')
    save(s, 'cen-topple')


if __name__ == '__main__':
    check_forces(), check_lami(), check_loads(), check_centres()
    draw_eql(), draw_lam(), draw_dst(), draw_cen()
    print(f'statics 132: every number holds, {SEEN} answers found in the lessons')
