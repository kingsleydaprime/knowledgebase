"""Check the numbers in the direction cosine, vector function, simple harmonic motion, and elastic string and pendulum
lessons, then draw their pictures.

    python3 scripts/diagrams/applied_103.py

Run from the vault root. Derivatives are taken numerically, and the swings are stepped through time from the forces alone, so
nothing here trusts the formulas in the lessons.
Output: mathematics/images/dcos-*.svg and vfun-*.svg, physics/images/shm-*.svg, rigid-body-dynamics/images/els-*.svg and pen-*.svg.
"""
import math
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from conics_103 import grid, par  # noqa: E402
from mechanics_kit import BLUE, GREEN, GREY, INK, ORANGE, RED, SAND, SKY, WOOD, Pic, Plot, area, arrow, at, deg, near, rad, sqrt  # noqa: E402

DC = 'mathematics/04-linear-algebra/02-vectors/05-direction-cosines'
VF = 'mathematics/06-calculus/07-vector-calculus/01-vector-functions'
SH = 'physics/13-simple-harmonic-motion'
ES = 'rigid-body-dynamics/17-the-elastic-string-and-the-simple-pendulum'
G, PI = 10, math.pi
cos, sin = math.cos, math.sin
SEEN = 0


def said(lesson, *texts):
    """Each answer is printed in the lesson."""
    global SEEN
    clean = lambda v: re.sub(r'\\(?:mathbf|text|dfrac|tfrac|frac)|[{}\s*$]', '', str(v))  # noqa: E731
    t = clean(open(lesson + '.md').read())
    for x in texts:
        assert re.search(r'(?<![\d.])' + re.escape(clean(x)), t), (lesson, x)
        SEEN += 1


def f3(v):
    return f'{float(f"{v:.3g}"):g}'


def d(f, t, h=1e-5):
    return tuple((a - b) / 2 / h for a, b in zip(f(t + h), f(t - h)))


def dot(a, b):
    return sum(x * y for x, y in zip(a, b))


def swing(acc, x, v=0., stop=None, h=1e-4):
    """Step x'' = acc(x) until stop(t, x, v). Gives back t, x, v and the greatest speed."""
    t, top = 0., abs(v)
    while not stop(t, x, v):
        k = v + acc(x) * h / 2
        x += k * h
        v = k + acc(x) * h / 2
        t += h
        top = max(top, abs(v))
    return t, x, v, top


def check_vectors():
    ang = lambda a, i: deg(math.acos(a[i] / math.hypot(*a)))  # noqa: E731
    a = (2, 3, 6)
    assert math.hypot(*a) == 7 and [f'{ang(a, i):.1f}' for i in range(3)] == ['73.4', '64.6', '31.0']
    said(DC, '27', '73.4°', '64.6°', '31.0°')
    b = (3, 4, 12)
    assert math.hypot(*b) == 13 and f'{ang(b, 2):.1f}' == '22.6'
    said(DC, '13 m', '22.6°')
    near(cos(rad(60)) ** 2 + cos(rad(45)) ** 2 + cos(rad(120)) ** 2, 1)
    said(DC, '60°', '120°')
    F = [260 * v / 13 for v in b]
    near(math.hypot(*F), 260)
    said(DC, '(60, 80, 240)')
    assert f'{deg(math.acos(dot(a, (1, 2, 2)) / 21)):.1f}' == '17.8' and f'{ang((4, -4, 7), 1):.1f}' == '116.4'
    said(DC, '17.8°', '116.4°', '45°', '(30, -60, 60)', '90°')
    near(math.hypot(4, 4, 7), 9), near(2 * cos(rad(60)) ** 2 + cos(rad(45)) ** 2, 1)
    near(dot((1, 2, 2), (2, 1, -2)), 0), near(math.hypot(30, 60, 60), 90)

    r = lambda t: (t ** 3, 2 * t * t, 4 * t)  # noqa: E731
    v = lambda t: d(r, t)  # noqa: E731
    [near(p, q, 1e-6) for p, q in zip(v(1), (3, 4, 4))], [near(p, q, 1e-3) for p, q in zip(d(v, 1, 1e-3), (6, 4, 0))]
    assert f'{math.hypot(3, 4, 4):.2f}' == '6.40'
    said(VF, '(3, 4, 4)', '6.40', '(6, 4, 0)')
    r = lambda t: (3 * cos(2 * t), 3 * sin(2 * t))  # noqa: E731
    h = lambda t: (3 * cos(t), 3 * sin(t), 4 * t)  # noqa: E731
    for t in (0, .7, 2.2):
        near(dot(r(t), d(r, t)), 0, 1e-6), near(math.hypot(*d(r, t)), 6, 1e-6), near(math.hypot(*d(h, t)), 5, 1e-6)
    [near(p / 5, q, 1e-6) for p, q in zip(d(h, 0), (0, .6, .8))]
    said(VF, '6 m/s', '5', '0, 35, 45')
    ab = lambda t: (dot((t, t * t), (t * t, 1)),)  # noqa: E731
    for t in (1, 2):
        near(d(ab, t)[0], 3 * t * t + 2 * t, 1e-5)
    said(VF, '3t^2 + 2t')
    r = lambda t: (8 * t, 2 + 15 * t - 5 * t * t)  # noqa: E731
    acc = d(lambda t: d(r, t, 1e-3), 1, 1e-3)
    near(acc[0], 0, 1e-4), near(acc[1], -10, 1e-4), near(d(r, 0)[1], 15, 1e-5)
    assert r(0) == (0, 2) and r(1) == (8, 12)
    said(VF, '(2 + 15t - 5t^2)', '(8, 12)')
    near(area(lambda t: 6 * t, 0, 2) / 2, 6, 1e-6), near(4 * 2 / 2, 4)
    said(VF, '6\\,\\mathbf i + 4\\,\\mathbf j')
    near(math.hypot(5, 12), 13), near(2 * 9 + 1, 19), near(area(lambda t: 6 * t * t, 0, 1), 2, 1e-6)
    said(VF, '13 m/s', '19\\,\\mathbf i + 8\\,\\mathbf j', '(2, 1, -5)')


def check_shm():
    T = lambda w2: 4 * swing(lambda x: -w2 * x, .1, stop=lambda t, x, v: x <= 0)[0]  # noqa: E731
    near(T(400), 2 * PI / 20, 1e-3)
    assert f3(PI / 10) == '0.314' and f3(10 / PI) == '3.18'
    said(SH, '20 rad/s', '0.314', '3.18')
    _, _, v, _ = swing(lambda x: -25 * x, .1, stop=lambda t, x, v: x <= .06)
    near(abs(v), .4, 1e-2)
    said(SH, '0.5 m/s', '2.5 m/s', '0.4 m/s')
    near(7 + 3 * cos(PI / 6 * 2), 8.5)
    said(SH, '2 hours')
    for x, v in ((3, 8), (4, 6)):
        near(v * v, 4 * (25 - x * x))
    said(SH, '2 rad/s', '5 m')
    _, _, v, _ = swing(lambda x: -400 * x, .1, stop=lambda t, x, v: x <= .05, h=1e-5)
    near(.25 * v * v, .75, 1e-2)
    assert f3(sqrt(3)) == '1.73'
    said(SH, '1 J', '0.75 J', '1.73')
    assert f3(sqrt(250)) == '15.8' and f3(sqrt(250) / 2 / PI) == '2.52'
    said(SH, '15.8', '2.52')
    near(T(4), PI, 1e-3)
    said(SH, '3.14', '1 m/s', '0.8 m/s')
    assert f3(.2 * sin(PI / 3)) == '0.173' and f3(.3 / sqrt(2)) == '0.212'
    near(.5 * .2 * 100 * .09, .9)
    said(SH, '0.173', '0.9 J', '0.212')


def check_string():
    # hanging: x is the extension; the string only pulls
    def hang(m, l, lam):
        return lambda x: G - max(0, lam * x / l) / m
    a = hang(1, 2, 80)
    near(a(.25), 0)
    t, x, _, top = swing(a, .35, stop=lambda t, x, v: t > .1 and v >= 0 and x > .25 or t > 2)
    t2, *_ = swing(a, .35, stop=lambda t, x, v: x <= .25)
    near(4 * t2, .993, 2e-3), near(top, .632, 2e-3)
    said(ES, '0.25 m', '0.993', '0.632')
    # the bungee jump: y is how far they have fallen
    fall = lambda y: G - max(0, 2400 * (y - 10) / 10) / 60  # noqa: E731
    t, y, v, top = swing(fall, 0, stop=lambda t, x, v: t > .1 and v <= 0)
    near(y, 20, 1e-2), near(top, 15, 1e-2), near(fall(12.5), 0)
    said(ES, '20 m', '2400 N', '15 m/s')
    puck = lambda x: -max(0, 8 * (x - 1)) / 2  # noqa: E731
    t, *_, top = swing(puck, 1.5, stop=lambda t, x, v: x <= 0)
    near(t, 1 + PI / 4, 1e-3), near(top, 1, 1e-3)
    assert f3(t) == '1.79'
    said(ES, '1 m/s', '1.79')
    bob = lambda l: lambda q: -G / l * sin(q)  # noqa: E731
    t, *_ = swing(bob(10 * 4 / 4 / PI ** 2), .01, stop=lambda t, x, v: x <= 0)
    near(4 * t, 2, 1e-3)
    assert f3(10 / PI ** 2) == '1.01'
    said(ES, '1.01 m')
    t, *_, top = swing(bob(.4), rad(5), stop=lambda t, x, v: x <= 0)
    near(4 * t, 1.257, 2e-3), near(.4 * top, .1745, 1e-3)
    assert f3(5 * .4 * rad(5)) == '0.175' and f3(.4 * (1 - cos(rad(5)))) == '0.00152'
    assert f'{rad(10):.4f} {sin(rad(10)):.4f}' == '0.1745 0.1736'
    said(ES, '1.26', '0.175', '0.0349', '0.1745', '0.1736')
    near(hang(3, 1.6, 120)(.4), 0), near(120 / 3 / 1.6, 25)
    y = swing(lambda y: G - max(0, 20 * (y - 1)) / .5, 0, stop=lambda t, x, v: t > .1 and v <= 0)[1]
    near(y, 2, 1e-3)
    assert f3(10 * 1.6 ** 2 / 4 / PI ** 2) == '0.648'
    said(ES, '0.4 m', '2 m', '2.5 m', '0.648')


def space(s, ox, oy, k):
    """Three axes in space, x to the lower left, y to the right, z up."""
    P = lambda x, y, z: (ox + k * (y - .55 * x), oy + k * (.42 * x - z))  # noqa: E731
    def axes(a, b, c):
        for e, n in (((a, 0, 0), 'x'), ((0, b, 0), 'y'), ((0, 0, c), 'z')):
            arrow(s, *P(0, 0, 0), *P(*e), GREY, 1.6)
            q = P(*[v * 1.07 for v in e])
            s.t(q[0], q[1] + 5, n, GREY)
    return P, axes


def boxed(s, P, a, b, c):
    for i in (0, 1):
        for j in (0, 1):
            s.line(*P(0, i * b, j * c), *P(a, i * b, j * c), GREY, 1.2, '5 4'), s.line(*P(i * a, 0, j * c), *P(i * a, b, j * c), GREY, 1.2, '5 4'), s.line(*P(i * a, j * b, 0), *P(i * a, j * b, c), GREY, 1.2, '5 4')


def arc3(s, P, a, b, r, lab, c):
    """An arc from direction a to direction b, both unit vectors, in space."""
    w = math.acos(dot(a, b))
    q = [tuple(r * (sin(w * (1 - t)) * u + sin(w * t) * v) / sin(w) for u, v in zip(a, b)) for t in [i / 20 for i in range(21)]]
    s.path('M ' + ' L '.join('%.1f %.1f' % P(*p) for p in q), c, 2.4)
    m = P(*[1.22 * v for v in q[10]])
    if lab:
        s.t(m[0], m[1] + 5, lab, c, 15)


def draw_vectors():
    save = lambda s, n: s.save('dcos-' + n + '.svg', 'mathematics/images')  # noqa: E731
    s = Pic(360, 350, 'A vector in space')
    P, axes = space(s, 130, 270, 34)
    axes(3.6, 4.6, 7.2), boxed(s, P, 2, 3, 6), arrow(s, *P(0, 0, 0), *P(2, 3, 6), RED, 3.2), s.line(*P(0, 0, 0), *P(2, 3, 0), BLUE, 2.4)
    for p, n in (((1, 3, 0), '2'), ((2, 1.5, 0), '3'), ((2, 3, 3), '6')):
        q = P(*p)
        s.t(q[0] + (13 if n != '3' else 0), q[1] + (18 if n == '3' else 8 if n == '2' else 5), n, INK, 15)
    q = P(2, 3, 6)
    s.t(q[0] + 42, q[1] + 12, '(2, 3, 6)', RED, anchor='start')
    save(s, 'box')
    s = Pic(360, 350, 'Direction cosines')
    P, axes = space(s, 130, 260, 34)
    u = [v / 7 for v in (2, 3, 6)]
    axes(4.6, 5.2, 6.9), arrow(s, *P(0, 0, 0), *P(*[7 * v for v in u]), RED, 3.2)
    arc3(s, P, (1, 0, 0), u, 2.1, 'α', ORANGE), arc3(s, P, (0, 1, 0), u, 2.4, 'β', GREEN), arc3(s, P, (0, 0, 1), u, 3.6, 'γ', BLUE)
    q = P(2, 3, 6)
    s.t(q[0] + 12, q[1] + 4, 'a', RED, 16)
    save(s, 'angles')
    s = Pic(560, 200, 'One direction, three lengths')
    for i, (n, lab, c) in enumerate(((14, '(4, 6, 12), length 14', GREY), (7, '(2, 3, 6), length 7', BLUE), (1, '(2/7, 3/7, 6/7), length 1', RED))):
        x, y = 40 + 45 * i, 90 + 36 * i
        arrow(s, x, y, *at(x, y, 20, 17 * n), c, 3), s.t(*[a + b for a, b in zip(at(x, y, 20, 17 * n), (14, 6))], lab, c, 13.5, 'start')
    save(s, 'ratios')
    s = Pic(620, 240, 'Three right triangles')
    for i, (c, n, k) in enumerate(((2, 'x', RED), (3, 'y', GREEN), (6, 'z', BLUE))):
        x, y, a = 30 + 205 * i, 195, math.acos(c / 7)
        near(math.hypot(c, sqrt(49 - c * c)), 7)
        X, Y = x + 23 * c, y - 23 * sqrt(49 - c * c)
        s.line(x, y, X, Y, INK, 2.4), s.line(X, Y, X, y, GREY, 1.6, '5 4'), s.line(x, y, X, y, k, 3.4), s.t((x + X) / 2, y + 20, f'{c}, along {n}', k, 13.5), s.t((x + X) / 2 - 9, (y + Y) / 2 - 6, '7', INK), s.arc(x, y, 26, 0, deg(a), k), s.t(X + 8 if i < 2 else x + 56, y - 40 if i < 2 else y - 11, f'{deg(a):.1f}°', k, 13.5, 'start')
    save(s, 'ex1')
    s = Pic(380, 370, 'A cable on a mast')
    P2 = lambda x, y, z: (90 + 26 * x + 11 * y, 335 - 9 * y - 20 * z)  # noqa: E731  east to the right, north into the page
    s.poly([P2(0, 0, 0), P2(6, 0, 0), P2(6, 8, 0), P2(0, 8, 0)], '#ecfdf5', GREY, 1.2), s.line(*P2(4, 6, 0), *P2(4, 6, 12), INK, 6), arrow(s, *P2(1, 2, 0), *P2(4, 6, 12), RED, 3), s.line(*P2(1, 2, 0), *P2(4, 2, 0), BLUE, 2.4), s.line(*P2(4, 2, 0), *P2(4, 6, 0), GREEN, 2.4)
    q = P2(2.5, 2, 0); s.t(q[0], q[1] + 18, '3 east', BLUE, 13)
    q = P2(4, 4, 0); s.t(q[0] + 14, q[1] + 8, '4 north', GREEN, 13, 'start')
    q = P2(4, 6, 6); s.t(q[0] + 12, q[1], '12 up', INK, 13, 'start'), s.t(q[0] - 74, q[1] - 6, '13 m', RED)
    q = P2(1, 2, 0); s.t(q[0] - 10, q[1] + 6, 'A', INK, anchor='end')
    q = P2(4, 6, 12); s.t(q[0] + 14, q[1] + 4, 'B', INK)
    save(s, 'ex2')
    s = Pic(360, 330, 'Two answers')
    P, axes = space(s, 130, 165, 30)
    axes(4.2, 4.6, 4.4), s.line(*P(0, 0, 0), *P(0, 0, -4), GREY, 1.4, '5 4')
    for z, c, lab, g in ((.5, RED, '60°', BLUE), (-.5, ORANGE, '120°', GREEN)):
        u = (.5, sqrt(.5), z)
        near(math.hypot(*u), 1), arrow(s, *P(0, 0, 0), *P(*[4.4 * v for v in u]), c, 3), arc3(s, P, (0, 0, 1), u, 1.3 if z > 0 else 2.6, None, g)
    s.t(P(0, 0, 0)[0] - 26, P(0, 0, 0)[1] - 44, '60°', BLUE), s.t(P(0, 0, 0)[0] + 76, P(0, 0, 0)[1] + 34, '120°', GREEN)
    save(s, 'ex3')
    s = Pic(420, 170, 'Three parts of a 260 N pull')
    for i, (n, v, c) in enumerate((('x', 60, RED), ('y', 80, GREEN), ('z', 240, BLUE))):
        s.t(30, 42 + 46 * i, n, c), s.rect(50, 22 + 46 * i, v * 1.15, 28, c, INK, 1.4, .6), s.t(60 + v * 1.15, 42 + 46 * i, f'{v} N', c, 13.5, 'start')
    save(s, 'ex4')
    s = Pic(420, 210, 'The angle between two lines')
    a = deg(math.acos(20 / 21))
    s.arr(40, 170, 12, 300, '(2, 3, 6)', RED), s.arr(40, 170, 12 + a, 215, '(1, 2, 2)', BLUE), s.arc(40, 170, 120, 12, 12 + a, INK), s.t(*at(40, 164, 12 + a / 2, 152), '17.8°')
    save(s, 'ex5')

    save = lambda s, n: s.save('vfun-' + n + '.svg', 'mathematics/images')  # noqa: E731
    s = Pic(400, 330, 'The tip of a vector function')
    p = Plot(s, (40, 20, 320, 280), (0, 3.6), (0, 10), (1, 2, 3), (1, 4, 9))
    p.curve(lambda x: x * x, 0, 3.15)
    for t in (1, 2, 3):
        arrow(s, *p.P(0, 0), *p.P(t, t * t), RED, 2.4), s.t(p.P(t, t * t)[0] + 10, p.P(t, t * t)[1] + 5, f't = {t}', ORANGE, 13, 'start')
    save(s, 'tip')
    s = Pic(440, 320, 'Chords turning into a tangent')
    p = Plot(s, (30, 20, 360, 270), (0, 4), (0, 3.2))
    f = lambda x: 3 - .3 * (x - 3.2) ** 2  # noqa: E731
    p.curve(f, .1, 4), p.dot(.8, f(.8), 'r(t)', INK, dx=-8, dy=-8, anchor='end')
    for h, c in ((2.4, GREY), (1.6, ORANGE), (.8, GREEN)):
        arrow(s, *p.P(.8, f(.8)), *p.P(.8 + h, f(.8 + h)), c, 2.2)
    m = d(lambda x: (f(x),), .8)[0]
    p.seg(.3, f(.8) - .5 * m, 1.9, f(.8) + 1.1 * m, RED, None, 3), p.text(1.55, 3.05, 'tangent', RED), p.text(3.3, 2.7, 'Δr', GREY)
    save(s, 'tangent')
    s = Pic(620, 230, 'Three components')
    for i, (n, g, m, c, top) in enumerate((('x = t³', lambda t: t ** 3, 3, RED, 4), ('y = 2t²', lambda t: 2 * t * t, 4, GREEN, 5), ('z = 4t', lambda t: 4 * t, 4, BLUE, 7))):
        p = Plot(s, (35 + 200 * i, 30, 150, 160), (0, 1.6), (0, top), (1,), (g(1),), 't', n)
        p.curve(g, 0, 1.6, c), p.dot(1, g(1), f'slope {m}', c, dx=-10, dy=-8, anchor='end'), near(d(lambda t: (g(t),), 1)[0], m, 1e-6)
        p.seg(.6, g(1) - .4 * m, 1.4, g(1) + .4 * m, INK, '5 4', 1.8)
    save(s, 'ex1')
    s, p = grid('Velocity on a circle', (-5, 5), (-4.6, 5), 34, (-3, 3), (-3, 3))
    par(p, lambda t: (3 * cos(t), 3 * sin(t)), 0, 2 * PI)
    for q in (25, 130, 250):
        x, y = 3 * cos(rad(q)), 3 * sin(rad(q))
        p.seg(0, 0, x, y, INK, None, 2), arrow(s, *p.P(x, y), *p.P(x - .65 * y, y + .65 * x), RED, 2.8), p.dot(x, y)
    p.text(1.5, .2, 'r', INK), p.text(2.2, 3.3, 'v', RED, 15)
    save(s, 'ex2')
    s = Pic(300, 360, 'A spiral')
    P3 = lambda t: (150 + 80 * cos(t), 310 - 26 * sin(t) - 18 * t)  # noqa: E731
    s.line(150, 330, 150, 25, GREY, 1.6)
    s.path('M ' + ' L '.join('%.1f %.1f' % P3(i / 20) for i in range(0, 262)), BLUE, 3)
    arrow(s, *P3(0), P3(0)[0] + 12, P3(0)[1] - 62, RED, 3), s.t(P3(0)[0] + 20, P3(0)[1] - 30, 'v', RED), s.t(P3(0)[0] - 4, P3(0)[1] + 20, 't = 0')
    save(s, 'ex3')
    s = Pic(420, 300, 't³ + t²')
    p = Plot(s, (40, 20, 330, 240), (0, 1.8), (0, 7), (1,), (2,), 't')
    p.curve(lambda t: t ** 3 + t * t, 0, 1.62), p.seg(.65, .25, 1.75, 5.75, RED, None, 2.4), p.dot(1, 2, 'slope 5', RED, dx=12, dy=8)
    save(s, 'ex4')
    s = Pic(520, 300, 'A stone thrown from a wall')
    p = Plot(s, (40, 20, 440, 240), (0, 27), (0, 14), (8, 16, 24), (2, 12))
    p.curve(lambda x: 2 + 15 * x / 8 - 5 * x * x / 64, 0, 25), p.dot(0, 2, '(0, 2)', INK, dx=10, dy=12), p.dot(8, 12, '(8, 12), after 1 s', dx=-8, dy=-12, anchor='end'), arrow(s, *p.P(0, 2), *p.P(4, 9.5), RED, 2.6), p.text(1.4, 8.4, 'v', RED, 15)
    save(s, 'ex5')
    s = Pic(560, 230, 'Two areas')
    for i, (n, g, A, c) in enumerate((('x part: 6t', lambda t: 6 * t, 12, RED), ('y part: 4', lambda t: 4, 8, BLUE))):
        p = Plot(s, (40 + 270 * i, 32, 210, 160), (0, 2.4), (0, 14), (1, 2), (4, 12), 't', n)
        p.shade(g, 0, 2, c), p.curve(g, 0, 2, c), near(area(g, 0, 2), A, 1e-6), p.text(1.4, 2 if i else 3, f'area {A}', INK)
    save(s, 'ex6')


def spring(s, x1, x2, y, n=9, c=INK):
    q = [(x1, y), (x1 + 10, y)] + [(x1 + 10 + (x2 - x1 - 20) * (i + .5) / n, y + (9 if i % 2 else -9)) for i in range(n)] + [(x2 - 10, y), (x2, y)]
    s.path('M ' + ' L '.join('%.1f %.1f' % p for p in q), c, 2.2)


def draw_shm():
    save = lambda s, n: s.save('shm-' + n + '.svg', 'physics/images')  # noqa: E731
    s = Pic(540, 330, 'What simple harmonic motion is')
    s.line(300, 15, 300, 310, GREY, 1.6, '6 5'), s.t(300, 325, 'centre', GREY, 13)
    for i, x in enumerate((120, 60, -120)):
        y = 90 + 95 * i
        s.wall(40, y - 40, y), s.ground(40, 520, y), spring(s, 40, 300 + x - 25, y - 23), s.block(300 + x, y - 23, 50, 44)
        s.arr(300 + x, y - 56, 180 if x > 0 else 0, abs(x) * .75, 'a', RED)
    save(s, 'def')
    s = Pic(520, 400, 'x, v and a in simple harmonic motion')
    for i, (n, g, c) in enumerate((('x', lambda t: cos(t), BLUE), ('v', lambda t: -sin(t), GREEN), ('a', lambda t: -cos(t), RED))):
        p = Plot(s, (40, 20 + 125 * i, 440, 105), (0, 4 * PI), (-1.2, 1.2), (), (), 't')
        p.curve(g, color=c), s.t(22, 77 + 125 * i, n, c, 16)
    for k in range(5):
        s.line(40 + 110 * k, 20, 40 + 110 * k, 380, GREY, 1, '4 5')
    s.t(260, 394, 'dashed lines: half a period apart', GREY, 12.5)
    save(s, 'graphs')
    s = Pic(420, 340, 'The shadow of a circle')
    s.add(f'<circle cx="190" cy="150" r="115" fill="{SKY}" stroke="{INK}" stroke-width="2"/>'), s.line(50, 150, 350, 150, INK, 1.6)
    q = at(190, 150, 50, 115)
    s.line(190, 150, *q, INK, 2.4), s.line(*q, q[0], 150, ORANGE, 2, '6 5'), s.line(190, 150, q[0], 150, RED, 4.5), s.arc(190, 150, 34, 0, 50, BLUE), s.t(236, 138, 'ωt', BLUE), s.t(212, 100, 'A', INK), s.circle(*q, 8, ORANGE), s.circle(q[0], 150, 8, RED), s.t(232, 176, 'A cos ωt', RED), s.arc(190, 150, 140, 55, 85, GREY, head=True), s.t(190, 310, 'the shadow swings from side to side', GREY, 13)
    save(s, 'circle')
    s = Pic(460, 280, 'The energy in the swing')
    p = Plot(s, (40, 20, 370, 210), (-1.25, 1.25), (0, 1.2), ((-1, '−A'), (1, 'A')), ())
    p.curve(lambda x: x * x, -1, 1, RED), p.curve(lambda x: 1 - x * x, -1, 1, GREEN), p.curve(lambda x: 1, -1, 1, INK), p.text(-.62, 1.06, 'total', INK), p.text(.62, .8, 'kinetic', GREEN), p.text(.0, .1, 'potential', RED)
    save(s, 'energy')
    s = Pic(560, 200, 'A mass on a spring')
    s.wall(20, 60, 140), s.ground(20, 210, 140), spring(s, 20, 130, 115), s.block(158, 115, 56, 48, '0.5 kg')
    p = Plot(s, (260, 30, 260, 140), (0, .7), (-1.3, 1.3), (.314, .628), (), 't')
    p.curve(lambda t: cos(20 * t)), s.t(345, 28, 'T = 0.314 s', ORANGE, 13)
    save(s, 'ex1')
    s = Pic(440, 270, 'Speed against place')
    p = Plot(s, (45, 20, 350, 200), (-.12, .12), (0, .6), (-.1, .06, .1), (.4, .5))
    p.curve(lambda x: 5 * sqrt(max(0, .01 - x * x)), -.1, .1), p.dot(0, .5, '0.5 m/s', dx=10, dy=-10), p.dot(.06, .4, '0.4 m/s', RED, dx=12, dy=-6)
    save(s, 'ex2')
    s = Pic(540, 290, 'The tide')
    p = Plot(s, (45, 20, 440, 220), (0, 13), (0, 11), (2, 6, 12), (4, 7, 10), 't')
    p.curve(lambda t: 7 + 3 * cos(PI * t / 6), 0, 13), p.seg(0, 8.5, 13, 8.5, RED), p.text(8, 8.8, 'the ship needs 8.5 m', RED), p.dot(2, 8.5, 'leave by here', dx=12, dy=-10), near(7 + 3 * cos(PI), 4)
    save(s, 'ex3')
    s = Pic(440, 290, 'Two speeds')
    p = Plot(s, (45, 20, 350, 225), (0, 5.8), (0, 11), (3, 4, 5), (6, 8, 10))
    p.curve(lambda x: 2 * sqrt(max(0, 25 - x * x)), 0, 5), p.dot(3, 8, '8 m/s', dx=10, dy=-6), p.dot(4, 6, '6 m/s', dx=10, dy=-6), p.dot(5, 0, 'end', RED, dx=6, dy=-10)
    save(s, 'ex4')
    s = Pic(420, 260, 'Where the energy is')
    for x, parts, n in ((120, ((1, 'spring 1 J', RED),), 'at the end'), (290, ((.25, 'spring 0.25 J', RED), (.75, 'motion 0.75 J', GREEN)), 'halfway')):
        y = 215
        for v, lab, c in parts:
            s.rect(x - 65, y - 180 * v, 130, 180 * v, c, INK, 1.5, .5), s.t(x, y - 90 * v + 5, lab, size=13)
            y -= 180 * v
        s.t(x, 240, n, GREY)
    save(s, 'ex5')
    s = Pic(440, 230, 'Beans on a plate')
    s.rect(90, 110, 200, 14, SAND, INK, 2), s.line(190, 124, 190, 200, INK, 6)
    for x in (115, 145, 172, 205, 235, 262):
        s.ball(x, 103, 7)
    s.arr(340, 60, 270, 90, 'ω²A', RED), s.arr(60, 60, 270, 70, 'g', BLUE), s.t(190, 50, 'the top of the swing', GREY, 13)
    save(s, 'ex6')


def draw_string():
    save = lambda s, n: s.save(n + '.svg', 'rigid-body-dynamics/images')  # noqa: E731
    s = Pic(460, 280, 'Tension against extension')
    p = Plot(s, (40, 20, 370, 210), (-.6, 1.4), (0, 1.35), ((1, 'l'),), ())
    p.curve(lambda x: 0 if x < 0 else x, -.6, 1.3, BLUE, 3.4), p.seg(0, 1, 1, 1, ORANGE), p.dot(1, 1, 'T = λ', dx=-12, dy=-10, anchor='end'), p.text(-.3, .08, 'slack', GREY), p.text(.62, .35, 'slope λ/l', BLUE, anchor='start')
    save(s, 'els-hooke')
    s = Pic(500, 330, 'Three lengths of one string')
    s.line(30, 30, 470, 30, INK, 4)
    for x, y, n, m in ((90, 150, 'no load', 0), (240, 200, 'at rest', 1), (390, 260, 'pulled down', 1)):
        s.path('M ' + ' L '.join('%.1f %.1f' % (x + (0 if i in (0, 16) else 7 if i % 2 else -7), 30 + (y - 30) * i / 16) for i in range(17)), INK, 2)
        if m:
            s.block(x, y + 18, 40, 36, 'm')
        s.t(x, 322, n, GREY, 13)
    s.line(60, 150, 450, 150, GREY, 1.4, '6 5'), s.line(200, 200, 450, 200, GREY, 1.4, '6 5'), s.dim(30, 30, 30, 150, 'l', -14), s.dim(185, 150, 185, 200, 'd', 14), s.dim(440, 200, 440, 260, 'x', -14)
    save(s, 'els-hang')
    s = Pic(300, 330, 'Hanging at rest')
    s.line(90, 25, 210, 25, INK, 4), s.line(150, 25, 150, 205, BLUE, 2.6), s.block(150, 228, 56, 46, '1 kg'), s.arr(150, 205, 90, 70, None, GREEN), s.t(162, 145, '10 N', GREEN, anchor='start'), s.arr(150, 251, 270, 55, '10 N', RED), s.dim(70, 25, 70, 205, '2.25 m', 14)
    save(s, 'els-ex1')
    s = Pic(500, 270, 'The extension against time')
    p = Plot(s, (45, 20, 410, 210), (0, 2.4), (0, .42), (.993, 1.99), (.15, .25, .35), 't')
    p.curve(lambda t: .25 + .1 * cos(sqrt(40) * t)), p.seg(0, .25, 2.4, .25, ORANGE), p.text(1.25, .03, 'slack only at 0', GREY)
    save(s, 'els-ex2')
    s = Pic(520, 360, 'A bungee jump')
    Y = lambda v: 40 + 13.5 * v  # noqa: E731
    s.line(30, 40, 490, 40, INK, 6), s.t(40, 28, 'bridge', GREY, 13, 'start')
    for x, v, n in ((130, 0, 'start'), (270, 10, 'rope tight'), (410, 20, 'lowest')):
        if v:
            s.line(x, 40, x, Y(v), BLUE, 2.6)
        s.ball(x, Y(v) + 12, 10), s.t(x + 20, Y(v) + 18, n, INK, 13, 'start')
    s.dim(225, 40, 225, Y(10), '10 m', 14), s.dim(365, 40, 365, Y(20), '20 m', 14), s.line(150, Y(10), 262, Y(10), GREY, 1.2, '6 5')
    save(s, 'els-ex3')
    s = Pic(480, 290, 'Speed against the distance fallen')
    p = Plot(s, (45, 20, 390, 225), (0, 22), (0, 17), (10, 12.5, 20), (15,), 'm')
    p.curve(lambda y: sqrt(max(0, 20 * y - (0 if y < 10 else 4 * (y - 10) ** 2))), 0, 20), p.dot(12.5, 15, 'fastest: 15 m/s', RED, dx=0, dy=-12, anchor='middle'), p.dot(10, sqrt(200), 'rope tight', dx=-12, dy=4, anchor='end')
    save(s, 'els-ex4')
    s = Pic(460, 260, 'Tight, then slack')
    p = Plot(s, (45, 20, 370, 195), (0, 2), (0, 1.25), (.785, 1.785), (1,), 't')
    p.curve(lambda t: sin(2 * t) if t < PI / 4 else 1, 0, 1 + PI / 4), p.seg(PI / 4, 0, PI / 4, 1, GREY), p.text(.42, .2, 'tight', RED), p.text(1.28, .5, 'slack', GREEN)
    save(s, 'els-ex5')

    def pend(s, x, y, a, l, r=14, lab=None, dash=None, c=WOOD):
        q = at(x, y, 270 + a, l)
        s.line(x, y, *q, INK, 2.2, dash), s.ball(*q, r, lab, c)
        return q
    s = Pic(420, 340, 'The forces on a bob')
    s.line(110, 25, 250, 25, INK, 4), s.line(180, 25, 180, 290, GREY, 1.4, '6 5')
    a = 32
    q = pend(s, 180, 25, a, 205)
    s.arc(180, 25, 60, 270, 270 + a, BLUE), s.t(202, 105, 'θ', BLUE), s.arc(180, 25, 205, 256, 312, GREY)
    s.arr(*q, 270, 95, 'mg', RED), s.arr(*q, 90 + a, 75, None, GREEN), s.t(q[0] - 14, q[1] - 72, 'T', GREEN), s.arr(*q, 180 + a, 95 * sin(rad(a)), None, ORANGE, w=3.4), s.t(q[0] - 58, q[1] + 58, 'mg sin θ', ORANGE), s.t(262, 118, 'l', INK)
    save(s, 'pen-forces')
    s = Pic(460, 290, 'θ and sin θ')
    p = Plot(s, (45, 20, 370, 225), (0, 1.65), (0, 1.65), ((rad(10), '10°'), (rad(45), '45°'), (rad(90), '90°')), (1,), 'θ')
    p.curve(lambda x: x, color=GREY), p.curve(sin), p.text(1.12, 1.35, 'θ', GREY, 15), p.text(1.35, .85, 'sin θ', BLUE, 14)
    save(s, 'pen-small')
    s = Pic(460, 280, 'Period against length')
    p = Plot(s, (45, 20, 370, 215), (0, 4.5), (0, 4.6), ((1.01, '1.01'), 2, 4), (2, 4), 'l')
    p.curve(lambda l: 2 * PI * sqrt(l / 10)), p.dot(10 / PI ** 2, 2, 'T = 2 s', dx=10, dy=14)
    save(s, 'pen-ex6')
    s = Pic(360, 310, 'A 5 degree swing')
    s.line(120, 25, 240, 25, INK, 4), pend(s, 180, 25, 5, 215, c='#f3f4f6', dash='6 5'), pend(s, 180, 25, -5, 215, c='#f3f4f6', dash='6 5')
    q = pend(s, 180, 25, 0, 215)
    s.arr(q[0], q[1] + 32, 0, 70, '0.175 m/s', RED), s.t(212, 150, '5°', BLUE), s.dim(80, 25, 80, 240, '0.4 m', 14)
    save(s, 'pen-ex7')


if __name__ == '__main__':
    check_vectors(), check_shm(), check_string()
    draw_vectors(), draw_shm(), draw_string()
    print(f'applied 103: every number holds, {SEEN} answers found in the lessons')
