"""Mobile manipulation: the hand on the map, where to park, how the base's error grows, tipping, and sharing one speed. No numpy.

    python3 scripts/diagrams/mobile_manipulation.py

checks robotics/22 (mobile manipulation), then draws its pictures: robotics/images/mm-*.svg. Run from the vault root.
"""
import re
from math import atan2, cos, hypot, radians, sin, sqrt

from calculus_117 import arrow
from mock_kit import BLUE, GREEN, GREY, INK, ORANGE, RED, SAND, SKY, Pic, axes

OUT = 'robotics/images'
LESSON = 'robotics/22-mobile-manipulation.md'
near = lambda a, b, tol=1e-9: abs(a - b) <= tol  # noqa: E731


def hand(xb, yb, th, a, b):
    """The hand on the map. th in degrees."""
    c, s = cos(radians(th)), sin(radians(th))
    return xb + a * c - b * s, yb + a * s + b * c


def park(R, h, hs):
    return sqrt(R ** 2 - (h - hs) ** 2)


def worst(e, r, delta):
    return e + r * delta


def tip(mb, db, ma, da, d):
    """The load that just turns the robot over its front wheels."""
    return (mb * db - ma * da) / d


def share(v, wb, wa):
    return v * wa / (wb + wa), v * wb / (wb + wa)


def check():
    t = open(LESSON, encoding='utf-8').read()
    says = lambda *xs: [t.index(x) for x in xs]  # noqa: E731
    assert 3 + 6 - 6 == 3 and 3 + 7 - 6 == 4
    x, y = hand(4, 2, 90, .6, .2)
    assert near(x, 3.8) and near(y, 2.6)
    x, y = hand(2, 1, 36.8699, .5, .1)
    assert near(x, 2.34, 1e-6) and near(y, 1.38, 1e-6)
    assert near(park(1, 1.5, .9), .8) and near(park(1, .1, .9), .6) and near(.8 * .8, .64)
    assert near(radians(1), .01745, 5e-6) and near(2 * .01745, .0349) and near(worst(.02, .8, .0349), .0479, 5e-5)
    assert near(100 * radians(1), 1.7, .05)                                    # one degree at 1 m
    assert near(tip(30, .25, 10, .3, .75), 6)
    vb, va = share(.5, 4, 1)
    assert near(vb, .1) and near(va, .4)
    cost = lambda q: 4 * q ** 2 + (.5 - q) ** 2  # noqa: E731
    assert all(cost(vb) <= cost(i / 1000) + 1e-12 for i in range(501))         # no other split is cheaper
    says(r'\mathbf{3.8 \text{ m}}', r'\mathbf{2.34 \text{ m}}', r'\mathbf{1.38 \text{ m}}', r'\mathbf{0.0479 \text{ m}}', r'\mathbf{6 \text{ kg}}')
    # the worked problems
    ans = [float(v) for v in re.findall(r'q: exact id="\w+" answer="([\d.]+)"', t)]
    mine = [hand(3, 5, 90, .7, -.1)[0], park(1.3, 1.2, .7), worst(.01, .7, .05), tip(50, .2, 12, .3, .8), share(.6, 1, 3)[0]]
    assert len(ans) == 5 and all(near(a, b, 1e-9) for a, b in zip(ans, mine)), (ans, mine)
    used, made = set(re.findall(r'images/(mm-[\w-]+\.svg)', t)), set(re.findall(r"'(mm-[\w-]+\.svg)'", open(__file__, encoding='utf-8').read()))
    assert used == made, used ^ made


def base(s, x, y, w=130, h=46):
    """A base seen from the side; (x, y) is the middle of its underside, on the floor. Gives the top."""
    for q in (-w / 2 + 22, w / 2 - 22):
        s.ball(x + q, y - 13, 13, fill='#475569')
    s.rect(x - w / 2, y - 22 - h, w, h, SKY, INK, 2)
    return y - 22 - h


def limb(s, *pts):
    for (x1, y1), (x2, y2) in zip(pts, pts[1:]):
        s.line(x1, y1, x2, y2, BLUE, 11)
    for x, y in pts[:-1]:
        s.ball(x, y, 8, fill='#ffffff')


def robot_map(s, P, k, xb, yb, th, a, b, names=False):
    """A robot from above on a map. P: map -> page, k: pixels for one metre."""
    c, n = cos(radians(th)), sin(radians(th))
    q = lambda u, v: P(xb + u * c - v * n, yb + u * n + v * c)  # noqa: E731
    r = 30 / k
    s.poly([q(-r, -r), (q(r, -r)), q(r, r), q(-r, r)], SKY)
    s.poly([q(r, -.35 * r), q(1.35 * r, 0), q(r, .35 * r)], INK)
    s.line(*q(0, 0), *q(a, 0), GREEN, 3), s.line(*q(a, 0), *q(a, b), ORANGE, 3)
    s.circle(*q(0, 0), 5, INK), s.circle(*q(a, b), 8, RED)
    return q


def pictures():
    Pic.subscripts = True
    s = Pic(640, 340, 'An arm on wheels')
    s.ground(20, 620, 300)
    for i in range(4):
        y = 60 + 68 * i
        s.line(480, y, 610, y, '#92400e', 6)
        for j in range(6 if i != 1 else 0):
            s.rect(492 + 19 * j, y - 48 + 4 * (j % 3), 16, 45 - 4 * (j % 3), ('#fca5a5', '#fde68a', '#a7f3d0')[(i + j) % 3], INK, 1.2)
    s.line(480, 40, 480, 300, '#92400e', 6), s.line(610, 40, 610, 300, '#92400e', 6)
    for j in (2, 3, 4, 5):
        s.rect(492 + 19 * j, 128 - 46, 16, 43, '#bfdbfe', INK, 1.2)
    top = base(s, 220, 300, 160, 56)
    limb(s, (250, top), (270, 130), (380, 90), (425, 106))
    s.rect(425, 84, 14, 44, '#fca5a5', INK, 2), s.t(432, 72, 'book', INK, 14)
    s.t(150, 150, 'the arm', BLUE, 16), s.t(150, 170, 'does the work', GREY, 14), s.t(70, 262, 'the base', INK, 16), s.t(70, 282, 'brings it there', GREY, 14)
    s.save('mm-robot.svg', OUT)

    s = Pic(560, 380, 'The hand, from the base and from the map')
    P = lambda x, y: (70 + 100 * x, 330 - 100 * y)  # noqa: E731
    arrow(s, 70, 330, 530, 330, INK), arrow(s, 70, 330, 70, 30, INK), s.t(520, 354, 'x', INK, 16), s.t(50, 44, 'y', INK, 16)
    q = robot_map(s, P, 100, 1.4, .8, 36.87, 2.1, .7)
    o, h = P(1.4, .8), q(2.1, .7)
    s.line(o[0], o[1], o[0] + 150, o[1], GREY, 1.5, '5 4'), s.arc(*o, 92, 0, 36.87, INK, lab='θ')
    for p, l1, l2 in ((o, 'x_b', 'y_b'),):
        s.line(p[0], p[1], p[0], 330, GREY, 1.2, '4 4'), s.line(p[0], p[1], 70, p[1], GREY, 1.2, '4 4'), s.t(p[0], 354, 'x_b', GREY, 16), s.t(60, p[1] + 5, 'y_b', GREY, 16, 'end')
    m1, m2 = q(1.35, -.16), q(2.28, .35)
    s.t(m1[0], m1[1] + 5, 'a', GREEN, 18), s.t(m2[0], m2[1] + 5, 'b', ORANGE, 18), s.t(h[0], h[1] - 16, 'hand', RED, 16)
    s.save('mm-frames.svg', OUT)

    for name, (xb, yb, th, a, b), xr, yr, step in (('mm-ex1.svg', (4, 2, 90, .6, .2), (3, 5), (1.5, 3), .5), ('mm-ex2.svg', (2, 1, 36.8699, .5, .1), (1.5, 3), (.5, 1.75), .25)):
        k = 480 / (xr[1] - xr[0])
        H = k * (yr[1] - yr[0])
        s = Pic(600, H + 90, 'The hand on the map')
        ticks = lambda r: [r[0] + step * i for i in range(int((r[1] - r[0]) / step + 1.001))]  # noqa: E731
        P = axes(s, 70, H + 35, 480, H, xr, yr, ticks(xr), ticks(yr), 'x (m)', 'y (m)', fx=lambda v: f'{v:g}', fy=lambda v: f'{v:g}')
        q = robot_map(s, P, k, xb, yb, th, a, b)
        hx, hy = hand(xb, yb, th, a, b)
        p = P(xb, yb)
        s.t(p[0] + 44, p[1] + 42, f'base ({xb}, {yb})', INK, 15, 'start'), s.t(P(hx, hy)[0] - 14, P(hx, hy)[1] - 10, f'hand ({hx:.4g}, {hy:.4g})', RED, 15, 'end')
        m = q(a * .62, -.13 * 240 / k)
        s.t(m[0], m[1] + 5, f'{a}', GREEN, 15), s.t(*[u + d for u, d in zip(q(a + 22 / k, b / 2), (0, 5))], f'{b}', ORANGE, 15)
        s.save(name, OUT)

    def shelf_side(s, x0, y0, k, hs, h, R, lab, col, labels=True):
        d = park(R, h, hs)
        S, B = (x0, y0 - hs * k), (x0 + d * k, y0 - h * k)
        s.line(*S, *B, col, 5), s.line(*S, B[0], S[1], GREEN, 3), s.line(B[0], S[1], *B, ORANGE, 3)
        s.ball(*S, 9, fill='#ffffff'), s.circle(*B, 8, RED), s.line(B[0], B[1] + 9, B[0] + 60, B[1] + 9, '#92400e', 6)
        return S, B

    s = Pic(600, 360, 'Pythagoras between the shoulder and the shelf')
    s.ground(30, 580, 330)
    S, B = shelf_side(s, 160, 330, 200, .9, 1.5, 1.0, '', BLUE)
    s.line(160, 330 - 48, 160, S[1], INK, 10), base(s, 140, 330, 110, 26), s.ball(*S, 9, fill='#ffffff')
    s.line(B[0] + 60, 20, B[0] + 60, 330, '#92400e', 6), s.t(B[0] + 14, B[1] - 14, 'book', RED, 15)
    s.t((S[0] + B[0]) / 2 - 14, (S[1] + B[1]) / 2 - 12, 'R', BLUE, 18), s.t((S[0] + B[0]) / 2, S[1] + 24, 'd_max', GREEN, 16), s.t(B[0] + 8, (S[1] + B[1]) / 2 + 10, 'h − h_s', ORANGE, 15, 'start')
    s.dim(80, 330, 80, S[1], 'h_s', 14), s.line(80, S[1], S[0] - 10, S[1], GREY, 1, '4 4'), s.dim(530, 330, 530, B[1] + 6, 'h', 12)
    s.save('mm-park.svg', OUT)

    s = Pic(640, 400, 'A high shelf and a low shelf')
    s.ground(30, 620, 370)
    k, y0 = 210, 370
    for x0, h, c in ((90, 1.5, BLUE), (390, .1, BLUE)):
        s.line(x0, y0, x0, y0 - .9 * k, INK, 8)
        S, B = shelf_side(s, x0, y0, k, .9, h, 1.0, '', c)
        d = park(1, h, .9)
        s.t((S[0] + B[0]) / 2 + (-20 if h > 1 else 0), S[1] + (22 if h > 1 else -12), f'{d:.1f} m', GREEN, 16)
        s.t(B[0] + 10, (S[1] + B[1]) / 2 + 5, f'{abs(h - .9):.1f} m', ORANGE, 15, 'start'), s.t((S[0] + B[0]) / 2 - 16, (S[1] + B[1]) / 2 + (-8 if h > 1 else 18), '1.0 m', BLUE, 15, 'end')
    s.t(180, 28, 'top shelf, 1.5 m', INK, 16), s.t(480, 28, 'bottom shelf, 0.1 m', INK, 16)
    s.save('mm-shelves.svg', OUT)

    s = Pic(620, 300, 'A small turn moves the hand a lot')
    o, L, d = (110, 210), 420, 16
    for th, c, op in ((0, '#94a3b8', 1), (d, BLUE, 1)):
        q = lambda u, v, th=th: (o[0] + u * cos(radians(th)) + v * sin(radians(th)), o[1] - u * sin(radians(th)) + v * cos(radians(th)))  # noqa: E731
        s.poly([q(-42, -34), q(42, -34), q(42, 34), q(-42, 34)], '#e2e8f0' if th == 0 else SKY, c, 2, .7), s.line(*q(0, 0), *q(L, 0), c, 5), s.circle(*q(L, 0), 8, RED if th else '#94a3b8')
    s.circle(*o, 5, INK), s.arc(*o, 170, 0, d, INK, lab='δ', size=17), s.arc(*o, L, 1.5, d - 1.5, RED, 2.6)
    s.t(546, 156, 'r δ', RED, 18, 'start'), s.t(330, 234, 'r', INK, 18), s.t(530, 240, 'where it thinks', GREY, 14), s.t(530, 258, 'the hand is', GREY, 14), s.t(500, 76, 'where the hand is', RED, 14)
    s.save('mm-error.svg', OUT)

    s = Pic(620, 210, 'The error against what the gripper forgives')
    k = 90
    s.rect(130, 40, 2 * k, 44, '#fdba74', INK, 1.6), s.rect(130 + 2 * k, 40, 2.79 * k, 44, '#fca5a5', INK, 1.6), s.rect(130, 120, k, 44, '#86efac', INK, 1.6)
    s.t(130 + k, 68, '2 cm', INK, 15), s.t(130 + 3.4 * k, 68, '2.8 cm', INK, 15), s.t(130 + 4.79 * k + 10, 68, '4.8', RED, 16, 'start'), s.t(130 + k / 2, 148, '1 cm', INK, 15)
    s.t(130 + k, 30, 'from the place', GREY, 14), s.t(130 + 3.4 * k, 30, 'from the direction', GREY, 14), s.t(118, 68, 'the error', INK, 15, 'end'), s.t(118, 148, 'forgiven', INK, 15, 'end')
    s.t(250, 148, 'the camera must take away the rest', GREY, 14, 'start')
    s.save('mm-ex4.svg', OUT)

    s = Pic(620, 370, 'Will it fall over?')
    s.ground(20, 600, 300)
    W = 270                                       # the front wheel
    top = base(s, W - 58, 300, 160, 56)
    limb(s, (W - 40, top), (W - 20, 130), (W + 90, 100), (W + 215, 130)), s.rect(W + 200, 134, 30, 34, '#fca5a5', INK, 2)
    s.line(W, 60, W, 336, RED, 2, '6 4'), s.poly([(W, 300), (W - 11, 320), (W + 11, 320)], RED), s.t(W, 48, 'it turns over here', RED, 14)
    for x, y, l, c in ((W - 95, 250, 'base', INK), (W + 75, 105, 'arm', BLUE), (W + 215, 151, 'load', RED)):
        s.circle(x, y, 5, c), arrow(s, x, y, x, y + (32 if l == 'base' else 58), c, 3)
    s.t(W - 95, 240, 'm_b', INK, 15), s.t(W + 84, 170, 'arm, m_a', BLUE, 14, 'start'), s.t(W + 238, 156, 'load, m', RED, 14, 'start')
    s.dim(W - 95, 330, W, 330, 'd_b', 14), s.dim(W, 240, W + 75, 240, 'd_a', -10, BLUE), s.dim(W, 280, W + 215, 280, 'd', -10, RED)
    s.save('mm-tip.svg', OUT)

    s = Pic(620, 250, 'A seesaw over the front wheels')
    x0, k = 220, 400
    s.line(x0 - 180, 150, x0 + 340, 150, INK, 6), s.poly([(x0, 153), (x0 - 18, 190), (x0 + 18, 190)], '#94a3b8')
    for d, m, l, c, w in ((-.25, 30, 'base 30 kg', SKY, 88), (.3, 10, 'arm 10 kg', '#dbeafe', 76), (.75, 6, 'load 6 kg', '#fee2e2', 76)):
        x = x0 + d * k
        s.rect(x - w / 2, 147 - 1.6 * m - 14, w, 1.6 * m + 14, c, INK, 2), s.t(x, 147 - 1.6 * m - 24, l, INK, 14)
        s.dim(x0, 208, x, 208, f'{abs(d)} m', 13 if d < 0 else 13) if d != .3 else s.t(x, 172, '0.3 m', GREY, 13)
    s.t(x0 - 100, 243, '30 × 0.25 = 7.5', INK, 14), s.t(x0 + 200, 243, '10 × 0.3 + 6 × 0.75 = 7.5', INK, 14)
    s.save('mm-ex5.svg', OUT)

    s = Pic(560, 170, 'Two speeds add up')
    arrow(s, 60, 60, 500, 60, RED, 5), s.t(280, 44, 'the hand: v', RED, 16)
    arrow(s, 60, 110, 146, 110, INK, 5), arrow(s, 150, 110, 500, 110, BLUE, 5), s.t(104, 138, 'wheels: v_b', INK, 15), s.t(325, 138, 'arm: v_a', BLUE, 15)
    s.save('mm-share.svg', OUT)

    s = Pic(620, 190, 'Who moves more?')
    for i, (wb, wa) in enumerate(((4, 1), (1, 4))):
        vb, va = share(.5, wb, wa)
        y, k = 40 + 72 * i, 720
        s.rect(210, y, vb * k, 38, '#cbd5e1', INK, 1.6), s.rect(210 + vb * k, y, va * k, 38, '#93c5fd', INK, 1.6)
        s.t(198, y + 16, f'wheels cost {wb},', INK, 14, 'end'), s.t(198, y + 34, f'arm costs {wa}', INK, 14, 'end'), s.t(210 + vb * k / 2, y + 25, f'{vb:.1f}', INK, 15), s.t(210 + (vb + va / 2) * k, y + 25, f'{va:.1f}', INK, 15)
    s.t(250, 26, 'wheels', GREY, 14), s.t(420, 26, 'arm', BLUE, 14), s.t(390, 178, 'speed in m/s; each bar is 0.5 long', GREY, 13)
    s.save('mm-ex6.svg', OUT)


if __name__ == '__main__':
    check()
    pictures()
    print('all numbers agree; pictures drawn')
