"""Check the numbers in the kinetics, energy, momentum, impact and rotation lessons, then draw their pictures.

    python3 scripts/diagrams/mechanics_124.py

Run from the vault root. Lessons: rigid-body-dynamics/02, 03, 04, 11 and 12. Forces, collisions and motions are worked out
here on their own (the motions with drag by stepping through time), and each answer is looked for in its lesson.
Output: rigid-body-dynamics/images/knt-*.svg, enr-*.svg, imp-*.svg, sys-*.svg and rot-*.svg.
"""
import math
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mechanics_kit import (BLUE, GREEN, GREY, INK, ORANGE, RBD, RED, SAND, SKY, WOOD, Pic, Plot, at, area, arrow, deg, near, rad, sqrt)  # noqa: E402

G = 10
SEEN = 0


def said(lesson, *texts):
    """Each answer is printed in the lesson."""
    global SEEN
    clean = lambda v: re.sub(r'\\(?:mathbf|text|dfrac|frac)|[{}\s*$]', '', str(v))  # noqa: E731
    t = clean(open(f'rigid-body-dynamics/{lesson}.md').read())
    for x in texts:
        assert re.search(r'(?<![\d.])' + re.escape(clean(x)), t), (lesson, x)
        SEEN += 1


def fall(a, v0=0., t1=None, x1=None, top=False, h=1e-4):
    """Step a motion with acceleration a(v) until a time, a distance or the top. Gives back t, x, v."""
    t = x = 0.
    v = v0
    while not (t1 is not None and t >= t1 - h / 2 or x1 is not None and x >= x1 or top and v <= 0):
        k = v + a(v) * h / 2
        x += k * h
        v += a(k) * h
        t += h
    return t, x, v


def check_kinetics():
    L = '02-kinetics-of-a-particle/01-kinetics-of-a-particle-1'
    assert (100 - 20) / 40 == 2 and 60 * (G + 1.5) == 690 and 60 * (G - 1.5) == 510
    n = 20 * G - 100 * .6
    assert n == 140 and (100 * .8 - .25 * n) / 20 == 2.25
    a = (10 * G * .6 - .5 * 10 * G * .8) / 10
    assert a == 2 and sqrt(2 * a * 4) == 4
    a = (30 - 20) / 5
    assert a == 2 and 2 * (G + a) == 24 == 3 * (G - a)
    near(area(lambda t: 3 * t, 0, 4), 24), near(area(lambda t: 1.5 * t * t, 0, 4), 32)
    assert (180 - 30) / 50 == 3 and 70 * 8 == 560 and 20 / 8 == 2.5 and (30 - .25 * 40) / 5 == 4 and sqrt(2 * 4 * 2) == 4
    said(L, '2 m/s}^2', '6 m/s', '690 N', '510 N', '2.25 m/s', '4 m/s', '24 N', '24 m/s', '32 m', '560 N', '2.5 m/s')
    L = '02-kinetics-of-a-particle/02-kinetics-of-a-particle-2'
    assert sqrt(.5 * G * 45) == 15 and f'{sqrt(.2 * G * 45):.1f}' == '9.5' and f'{deg(math.atan(400 / 800)):.1f}' == '26.6'
    T = 5 / .8
    assert T == 6.25 and f'{sqrt(T * .6 * .75 / .5):.2f}' == '2.37' and sqrt(G * 1.6) == 4
    near(2 * 36 / 1.6 - 20, 25)
    y = lambda x, u, s, c: x * s / c - G * x * x / (2 * u * u * c * c)  # noqa: E731
    near(y(30, 25, .6, .8), 11.25), near(y(16, 20, .6, .8), 7)
    for d in (15, 75):
        near(400 * math.sin(rad(2 * d)) / G, 20)
    v = fall(lambda v: G - .5 * v, t1=2)[2]
    near(v, 20 * (1 - math.exp(-1)), 1e-3), near(fall(lambda v: G - .1 * v * v, x1=5)[2], sqrt(100 * (1 - math.exp(-1))), 1e-3)
    near(fall(lambda v: -G - .1 * v * v, 10, top=True)[1], 5 * math.log(2), 1e-3)
    assert f'{v:.1f}' == '12.6' and f'{sqrt(100 * (1 - math.exp(-1))):.2f}' == '7.95' and f'{5 * math.log(2):.2f}' == '3.47'
    near(sqrt(.4 * G * 100), 20), near(2 * 19 + 20, 58), near(fall(lambda v: G - .4 * v, t1=math.log(2) / .4)[2], 12.5, 1e-3)
    assert f'{math.log(2) / .4:.2f}' == '1.73'
    said(L, '15 m/s', '26.6°', '6.25 N', '2.37', '25 N', '11.25 m', '15°', '75°', '20 m/s', '12.6', '7.95', '3.47', '58 N', '7 m', '25 m/s', '1.73 s')


def hit(m1, u1, m2, u2, e):
    """Both velocities after a direct impact, from the two equations."""
    v1 = (m1 * u1 + m2 * u2 - m2 * e * (u1 - u2)) / (m1 + m2)
    v2 = v1 + e * (u1 - u2)
    near(m1 * u1 + m2 * u2, m1 * v1 + m2 * v2)
    ke = lambda *p: sum(m * v * v / 2 for m, v in p)  # noqa: E731
    lost = ke((m1, u1), (m2, u2)) - ke((m1, v1), (m2, v2))
    assert lost > -1e-9
    return round(v1, 9), round(v2, 9), round(lost, 6)


def check_energy():
    L = '03-energy-and-momentum-methods/01-energy-and-momentum-methods-1'
    near(50 * 10 * math.cos(rad(60)) - 150, 100), near(.5 * 1000 * 400 / 5000, 40), near(sqrt(800 * .01 / .5), 4), near(sqrt(2 * G * 5), 10)
    near(area(lambda x: 800 * x, 0, .1), 4)
    near(2.5 - 2.5 * .6, 1), near(30 * G * 5 - .5 * 30 * 64, 540), near(540 / 12, 45), near(6000 * 10 / 60 / .8, 1250)
    assert f'{sqrt(20):.2f}' == '4.47' and 40000 / 1000 == 40 and (40000 / 20 - 1000) / 1000 == 1
    near(sqrt(2 * 25 * 8 / 4), 10), near(9 / 20, .45), near(60 * G * 4 / 8, 300), near(sqrt(60 - 7.2 * 5), sqrt(24))
    assert f'{sqrt(24):.2f}' == '4.90'
    said(L, '100 J', '40 m', '4 m/s', '10 m/s', '4.47', '540 J', '45 N', '1250 W', '40 m/s', '1 m/s^2', '0.45 m', '300 W', '4.90')
    L = '03-energy-and-momentum-methods/02-energy-and-momentum-methods-2'
    near(.4 * 20 / .01, 800), near(.15 * -20 - .15 * 30, -7.5), near(area(lambda t: 600 * (1 - abs(t - .01) / .01), 0, .02) / .5, 12)
    assert math.hypot(.5 * 12, .5 * 16) == 10 and f'{deg(math.atan(8 / 6)):.1f}' == '53.1'
    assert hit(3000, 4, 1000, 0, 0) == (3, 3, 6000) and 60 * 2 / 120 == 1
    near(1000 * 12 / 2500, 4.8), near(1500 * 8 / 2500, 4.8)
    assert f'{4.8 * sqrt(2):.2f}' == '6.79' and 5 * 12 == 60 and 60 * 5 / .2 == 1500 and .25 * 18 == 4.5 and hit(4, 5, 2, -4, 0)[0] == 2
    assert hit(.5, 10, 2, 0, 0)[0] == 2 and .5 * 2.5 * 4 / (.4 * 25) == .5
    said(L, '8 N s', '800 N', '7.5 N s', '12 m/s', '10 N s', '53.1°', '3 m/s', '6000 J', '-1 m/s', '6.79', '60 N', '1500 N', '4.5 N s', '2 m/s', '0.5 m')


def check_impact():
    L = '04-impulsive-motion'
    near(sqrt(2 * G * 1.8), 6), near(9 / 20, .45), near(1.8 * .25, .45)
    assert hit(2, 6, 1, 0, .5) == (3, 6, 9) and hit(3, 4, 1, -4, .5)[:2] == (1, 5) and hit(2, 4, 2, 0, .5)[:2] == (1, 3)
    assert f'{math.hypot(8, 3):.2f}' == '8.54' and f'{deg(math.atan(3 / 8)):.1f}' == '20.6' and f'{deg(math.atan(6 / 8)):.1f}' == '36.9' and f'{sqrt(10):.2f}' == '3.16'
    assert hit(2, 6, 1, 0, 0)[0] == 4 and hit(.02, 300, 1.98, 0, 0)[0] == 3 and .5 * .02 * 300 ** 2 == 900
    near(sqrt(1.6 / 2.5), .8)
    assert hit(4, 5, 2, 2, 0)[0] == 4 and hit(1, 9, 2, 0, 2 / 3) == (-1, 5, 15) and hit(5, 7, 5, 0, 1)[:2] == (0, 7)
    assert f'{math.hypot(5, 9):.1f}' == '10.3' and f'{deg(math.atan(9 / 5)):.1f}' == '60.9'
    said(L, '0.45 m', '3 m/s', '6 m/s', '1 m/s', '5 m/s', '6 N s', '9 J', '8.54', '20.6°', '(1, 3)', '(3, 0)', '4 m/s', '4 N s', '0.8', '-1 m/s', '15 J', '10.3', '60.9°')


def mean(*mx):
    return sum(m * x for m, x in mx) / sum(m for m, x in mx)


def check_systems():
    L = '11-systems-of-particles-and-rigid-bodies'
    near(mean((2, 0), (3, 2), (5, 6)), 3.6)
    assert (mean((1, 0), (2, 6), (3, 2)), mean((1, 0), (2, 0), (3, 4))) == (3, 2) and 20 / 10 == 2 and mean((1, 30), (1, 90)) == 60
    vg = mean((2, 6), (4, 0))
    assert vg == 2 and .5 * 6 * vg ** 2 == 12 and .5 * 2 * 4 ** 2 + .5 * 4 * 2 ** 2 == 24 and .5 * 2 * 36 == 36
    assert 2 * 5 * 3 - 6 * 4 == 6 and 6 / (2 * 3 * .25) == 4
    near(.64 * 2 / .16, 8), near(mean((1, 0), (4, 2.5), (5, 6)), 4), near(mean((3, 4), (5, 0)), 1.5), near(.36 * 4 / .16, 9)
    assert mean((1, 8), (3, 0)) == 2 and hit(1, 8, 3, 0, 0) == (2, 2, 24)
    said(L, '3.6 m', '(3, 2)', '2 m/s^2', '90 m', '12 J', '24 J', '6 kg m^2', '4 rad/s^2', '8 rad/s', '4 m', '1.5 m/s', '9 rad/s', '32 J')


def check_rotation():
    L = '12-rotation-about-a-fixed-axis-and-plane-motion/01-rotation-about-a-fixed-axis'
    w = 300 * 2 * math.pi / 60
    assert f'{w:.1f}' == '31.4' and f'{w / 5:.2f}' == '6.28' and f'{w * 2.5:.1f}' == '78.5'
    near(w * 2.5 / (2 * math.pi), 12.5), near(math.hypot(.3 * 20, .3 * 100), 30.6, 1e-3)
    near(.5 * 20 * .09 * 40 / 8, 4.5)
    a = 40 / (4 + .5 * 8)                                                    # mg = (m + I/r²)a
    assert a == 5 and 4 * (G - a) == 20
    # the falling rod, stepped through time from level: I·α = mg(l/2)cos θ
    th = om = 0.
    while th < math.pi / 2:
        om += 1.5 * G / 1.2 * math.cos(th) * 1e-5
        th += om * 1e-5
    near(om, 5, 1e-3)
    # the swinging rod: a quarter of the swing from a small angle
    th, om, t = .02, 0., 0.
    while th > 0:
        om -= 1.5 * G / .6 * math.sin(th) * 1e-5
        th += om * 1e-5
        t += 1e-5
    near(4 * t, 2 * math.pi * .2, 1e-3)
    assert f'{2 * math.pi * .2:.2f}' == '1.26' and .5 * 6 / (.5 + 2 * .25) == 3 and f'{sqrt(24):.1f}' == '4.9'
    near(12 * .4 / (.5 * 10 * .16), 6)
    T = 2 * math.pi * sqrt(2 / 30)
    assert f'{T:.2f}' == '1.62' and f'{sqrt(2 / 30):.4f}' == '0.2582' and f'{sqrt(20 / (1 + .5 * .12 * 25)):.2f}' == '2.83'
    said(L, '6.28', '12.5 turns', '3 m/s', '30.6', '4.5 N m', '5 m/s^2', '20 N', '5 rad/s', '6 m/s', '1.26 s', '3 rad/s', '25 rad', '6 rad/s^2', '1.62 s', '2.83')


def check_plane():
    L = '12-rotation-about-a-fixed-axis-and-plane-motion/02-plane-motion-of-a-rigid-body'
    assert 6 / .3 == 20 and 2 / 4 == .5
    h = 1e-6                                                                 # the ladder's top, by moving the foot a little
    near((4 - sqrt(25 - (3 + 2 * h) ** 2)) / h, 1.5, 1e-4), near((8 - sqrt(100 - (6 + 6 * h) ** 2)) / h, 4.5, 1e-4)
    near(400 * .3, 120)
    # a point on the rim of the rolling wheel is a cycloid: check the speeds and the acceleration
    P = lambda t, a: (6 * t + .3 * math.cos(a - 20 * t), .3 + .3 * math.sin(a - 20 * t))  # noqa: E731
    for a, v in ((math.pi / 2, 12), (-math.pi / 2, 0)):
        p, q = P(-h, a), P(h, a)
        near(math.dist(p, q) / 2 / h, v, 1e-3)
    p, q, r = (P(t, -math.pi / 2)[1] for t in (-1e-4, 0, 1e-4))
    near((p - 2 * q + r) / 1e-8, 120, 1e-3)
    assert 36 / 9 == 4 and 3 * 4 / 48 == .25
    near(2 / 3 * G * .6, 4), near(.6 * (G - 2 / 3 * G), 2)
    for k, s in ((.4, '3.16'), (.5, '3.06'), (1, '2.65')):
        assert f'{sqrt(14 / (1 + k)):.2f}' == s
    v, s, t = 7., 0., 0.
    while s < v:
        v -= .2 * G * 1e-5
        s += .2 * G / .4 * 1e-5
        t += 1e-5
    near(t, 1, 1e-3), near(v, 5, 1e-3)
    assert .75 * 4 * 9 == 27 and 27 / 40 == .675 and 10 * .5 / 2 == 2.5
    said(L, '20 rad/s', '12 m/s', '0', '0.5 rad/s', '1.5 m/s', '120 m/s^2', '4 m/s^2', '12 N', '0.25', '6.67', '2 N', '3.16', '3.06', '2.65', '1 s', '5 m/s', '8 rad/s', '4.5 m/s', '2.5 m/s', '27 J', '0.675 m')


# ------------------------------------------------------------------ pictures
def save(s, name):
    s.save(name, RBD)


def draw_kinetics():
    s = Pic(300, 260, 'Weight')
    s.ball(150, 50, 18), s.line(150, 68, 150, 130, INK, 5), s.line(150, 130, 128, 185, INK, 5), s.line(150, 130, 172, 185, INK, 5), s.line(118, 95, 182, 95, INK, 5)
    s.ground(50, 250, 187), s.t(205, 60, '60 kg', BLUE), s.arr(150, 110, 270, 118), s.t(162, 232, '600 N', RED, anchor='start')
    save(s, 'knt-weight.svg')
    s = Pic(460, 290, 'The forces on a box')
    s.ground(30, 430, 190), s.block(230, 155, 90, 70, None)
    s.arr(230, 155, 270, 100, 'weight, mg', RED), s.arr(230, 120, 90, 75, 'normal reaction, N', GREEN), s.arr(275, 155, 0, 80, 'T or P', BLUE), s.arr(185, 180, 180, 75, 'friction', ORANGE)
    save(s, 'knt-forces.svg')
    s = Pic(460, 190, 'A loaded wheelbarrow')
    s.ground(30, 430, 140), s.block(230, 100, 80, 50, '40 kg'), s.ball(260, 130, 10, fill='#9ca3af'), s.arr(270, 95, 0, 100, '100 N', GREEN), s.arr(190, 95, 180, 30, '20 N', ORANGE)
    s.arr(200, 50, 0, 70, 'a = ?', BLUE)
    save(s, 'knt-ex1.svg')
    s = Pic(520, 320, 'A person in a lift')
    for x, t, n, d in ((130, '(i) speeding up upwards', 690, 90), (390, '(ii) speeding up downwards', 510, 270)):
        s.rect(x - 70, 50, 140, 220, SAND, INK, 2), s.t(x, 32, t, size=13.5), s.ball(x, 160, 14)
        s.arr(x, 146, 90, n / 9.5, f'N = {n}', GREEN, side=-8, size=13), s.arr(x, 174, 270, 600 / 9.5, '600', RED, side=8, size=13)
        s.arr(x + 95, 160 + (30 if d == 90 else -30), d, 60, '1.5', BLUE)
    save(s, 'knt-ex2.svg')
    s = Pic(480, 330, 'Pulling at an angle')
    s.ground(30, 440, 200), s.block(210, 165, 90, 70, '20 kg'), s.arr(210, 200, 270, 90, '200 N', RED), s.arr(210, 130, 90, 63, 'N', GREEN), s.arr(165, 190, 180, 55, 'friction', ORANGE)
    x, y = 255, 145
    s.arr(x, y, deg(math.atan(.75)), 120, '100 N', BLUE), s.line(x, y, x + 96, y, BLUE, 1.6, '5 4'), s.line(x + 96, y, x + 96, y - 72, BLUE, 1.6, '5 4')
    s.t(x + 60, y + 18, '80 N', BLUE, 13), s.t(x + 104, y - 30, '60 N', BLUE, 13, 'start')
    save(s, 'knt-ex3.svg')
    s = Pic(520, 350, 'A box on a rough slope')
    f = s.slope(480, 300, 340, .75)
    a = deg(math.atan(.75))
    x, y = f(230, 24)
    s.block(x, y, 70, 48, None, -a), s.arr(x, y, 270, 120, '100 N', RED), s.arr(x, y, -a, 72 + 35, '60 N', BLUE, side=0), s.arr(x, y, 270 - a, 96, '80 N', BLUE), s.arr(*f(230, 48), 90 - a, 80, 'N = 80 N', GREEN), s.arr(*f(265, 8), 180 - a, 60, None, ORANGE), s.t(*f(325, 26), '40 N', ORANGE)
    save(s, 'knt-ex4.svg')
    s = Pic(420, 360, 'Two masses over a pulley')
    s.line(210, 20, 210, 70, INK, 3), s.line(150, 20, 270, 20, INK, 4), s.ball(210, 80, 40, fill=SAND), s.circle(210, 80, 4, INK), s.rope((170, 80), (170, 220)), s.rope((250, 80), (250, 170))
    s.block(170, 245, 56, 50, '3 kg'), s.block(250, 192, 46, 44, '2 kg')
    s.arr(170, 270, 270, 45, '30 N', RED), s.arr(250, 214, 270, 32, '20 N', RED), s.arr(170, 215, 90, 45, 'T', GREEN, side=10), s.arr(250, 165, 90, 45, 'T', GREEN, side=-10)
    s.arr(90, 200, 270, 55, 'a', BLUE), s.arr(330, 240, 90, 55, 'a', BLUE)
    save(s, 'knt-ex5.svg')
    s = Pic(560, 270, 'A force that grows')
    for x0, f, yr, yt, lab, dot, c in ((40, lambda t: 3 * t, (0, 14), (3, 6, 9, 12), 'a = 3t', (4, 12, '12'), ORANGE), (320, lambda t: 1.5 * t * t, (0, 28), (6, 12, 18, 24), 'v = 1.5t²', (4, 24, '24'), GREEN)):
        p = Plot(s, (x0, 40, 190, 185), (0, 4.6), yr, range(1, 5), yt, xlab='t', name=lab)
        p.curve(f, 0, 4, c), p.dot(*dot, color=c, dx=6, dy=-6)
    save(s, 'knt-ex6.svg')
    # curves
    s = Pic(360, 330, 'A car on a circle')
    s.add(f'<circle cx="180" cy="175" r="120" fill="none" stroke="{SAND}" stroke-width="26"/>'), s.circle(180, 175, 4, INK), s.t(180, 200, 'centre')
    x, y = at(180, 175, 60, 120)
    s.block(x, y, 34, 18, None, -30, BLUE), s.arr(x, y, 150, 95, 'velocity', GREEN), s.arr(x, y, 240, 85, None, RED), s.t(212, 122, 'force', RED, anchor='end')
    save(s, 'knt-centre.svg')

    def car(s, x, y, a=0):
        c, si = math.cos(rad(a)), math.sin(rad(a))
        P = lambda p, q: (x + p * c - q * si, y - p * si - q * c)  # noqa: E731
        s.poly([P(-45, 12), P(45, 12), P(45, 40), P(30, 40), P(20, 62), P(-20, 62), P(-30, 40), P(-45, 40)], WOOD)
        for p in (-32, 32):
            s.ball(*P(p, 10), 10, fill='#9ca3af')
        return P
    s = Pic(480, 300, 'A flat bend')
    s.ground(30, 450, 190), car(s, 260, 190), s.arr(260, 155, 270, 90, 'mg', RED), s.arr(260, 128, 90, 85, 'N', GREEN), s.arr(215, 182, 180, 90, 'friction', ORANGE), s.t(80, 110, '← to the centre', GREY)
    save(s, 'knt-ex7.svg')
    s = Pic(500, 330, 'A banked bend')
    a = 26.565
    s.poly([(80, 290), (440, 290), (440, 110)], SAND), s.arc(80, 290, 60, 0, a, INK, lab='θ')
    P = car(s, 260, 200, a)
    x, y = P(0, 30)
    s.arr(x, y, 270, 75, 'mg', RED), s.arr(x, y, 90 + a, 112, 'N', GREEN), s.line(x, y, x, y - 100, GREEN, 1.6, '5 4'), s.line(x, y - 100, x - 50, y - 100, GREEN, 1.6, '5 4')
    s.t(x + 8, y - 72, 'N cos θ', GREEN, 13, 'start'), s.t(x - 25, y - 108, 'N sin θ', GREEN, 13), s.t(90, 130, '← to the centre', GREY)
    save(s, 'knt-ex8.svg')
    s = Pic(420, 330, 'A conical pendulum')
    s.line(150, 30, 270, 30, INK, 4), s.line(210, 30, 210, 230, GREY, 1.5, '5 4'), s.add(f'<ellipse cx="210" cy="230" rx="150" ry="34" fill="none" stroke="{GREY}" stroke-width="1.5" stroke-dasharray="5 4"/>')
    s.rope((210, 30), (360, 230)), s.arc(210, 30, 50, 270, 270 + 36.87, INK, lab='θ'), s.line(210, 230, 360, 230, BLUE, 2), s.t(280, 222, '0.75 m', BLUE), s.t(330, 130, '1.25 m')
    s.arr(360, 230, 126.87, 95, 'T', GREEN, side=-12), s.arr(360, 230, 270, 70, '5 N', RED), s.ball(360, 230, 11)
    save(s, 'knt-ex9.svg')
    s = Pic(360, 330, 'Over the top')
    s.add(f'<circle cx="180" cy="190" r="125" fill="none" stroke="{GREY}" stroke-width="1.5" stroke-dasharray="5 4"/>'), s.circle(180, 190, 4, INK), s.t(196, 212, 'centre'), s.rope((180, 190), (180, 65))
    s.block(180, 62, 34, 28, None), s.arr(172, 76, 270, 60, 'mg = 20 N', RED, side=-10), s.arr(188, 76, 270, 80, 'T', GREEN, side=10), s.arr(197, 55, 0, 85, 'v', BLUE), s.dim(180, 190, 305, 190, '1.6 m', -14)
    save(s, 'knt-ex10.svg')
    y = lambda x: .75 * x - x * x / 80  # noqa: E731
    s = Pic(540, 300, 'The path of a throw')
    p = Plot(s, (30, 20, 470, 235), (0, 64), (0, 32))
    p.curve(y, 0, 60), p.seg(0, 0, 42, 31.5, GREY), p.text(30, 28, 'x tan θ: no gravity', GREY), p.seg(28, 21, 28, y(28), RED, None, 2.5), p.text(29, 15, 'fallen: gx² / 2u²cos²θ', RED, anchor='start'), p.dot(28, y(28), 'y', dx=-12, dy=16, anchor='end')
    save(s, 'knt-path.svg')
    s = Pic(560, 270, 'Over the wall')
    p = Plot(s, (40, 20, 470, 205), (0, 64), (0, 15), (10, 20, 30, 40, 50, 60), (5, 10))
    q, r = p.P(30, 10), p.P(30, 0)
    s.rect(q[0] - 4, q[1], 8, r[1] - q[1], '#b45309'), p.curve(y, 0, 60), p.dot(30, 11.25, '11.25 m', dx=0, dy=-10, anchor='middle'), p.text(33, 4, 'wall, 10 m', '#b45309', anchor='start')
    save(s, 'knt-ex11.svg')
    s = Pic(560, 300, 'Two ways to hit one spot')
    p = Plot(s, (40, 20, 470, 235), (0, 23), (0, 20.5), (5, 10, 15, 20), (5, 10, 15, 20))
    for d, c in ((15, GREEN), (75, BLUE)):
        p.curve(lambda x, d=d: x * math.tan(rad(d)) - G * x * x / (800 * math.cos(rad(d)) ** 2), 0, 20, c)
    p.text(10, 2.4, '15°', GREEN), p.text(10, 16.7, '75°', BLUE), p.dot(20, 0, None)
    save(s, 'knt-ex12.svg')
    s = Pic(540, 250, 'The drag grows')
    for x, d, t, v in ((90, 0, 'just dropped', 0), (270, 45, 'faster', 40), (450, 80, 'terminal velocity', 70)):
        s.ball(x, 120, 18), s.arr(x, 138, 270, 80, 'mg' if d < 80 else 'mg', RED), s.t(x, 24, t, size=13.5)
        if d:
            s.arr(x, 102, 90, d * .75, None, ORANGE), s.t(x + 10, 102 - d * .4, 'drag', ORANGE, 13, 'start')
        if v:
            s.arr(x + 45, 100, 270, v, 'v', BLUE)
        else:
            s.t(x + 45, 125, 'v = 0', BLUE, 13)
    save(s, 'knt-drag.svg')
    s = Pic(540, 280, 'Speed with drag')
    p = Plot(s, (40, 20, 450, 215), (0, 10.5), (0, 25), range(2, 11, 2), (5, 10, 15, 20), xlab='t')
    p.curve(lambda t: 10 * t, 0, 2.5, GREY, 2), p.seg(0, 20, 10.5, 20, RED), p.curve(lambda t: 20 * (1 - math.exp(-.5 * t)), 0, 10, GREEN), p.dot(2, 20 * (1 - math.exp(-1)), '12.6 m/s after 2 s', dx=10, dy=16), p.text(2.7, 23, 'no air', GREY, anchor='start'), p.text(7.5, 21, 'terminal velocity, 20 m/s', RED)
    save(s, 'knt-ex13.svg')
    s = Pic(540, 270, 'Speed against distance')
    p = Plot(s, (40, 20, 450, 205), (0, 21), (0, 12), (5, 10, 15, 20), (2, 4, 6, 8, 10), xlab='x')
    p.seg(0, 10, 21, 10, RED), p.curve(lambda x: 10 * sqrt(1 - math.exp(-.2 * x)), 0, 20, GREEN), p.dot(5, 10 * sqrt(1 - math.exp(-1)), '7.95 m/s after 5 m', dx=8, dy=20), p.text(15, 10.6, 'terminal velocity, 10 m/s', RED)
    save(s, 'knt-ex14.svg')
    s = Pic(420, 290, 'How high?')
    Y = lambda h: 250 - 42 * h  # noqa: E731
    s.ground(40, 380, 250)
    for x, h, c, t in ((130, 5, GREY, 'no air: 5 m'), (290, 5 * math.log(2), GREEN, 'with air: 3.47 m')):
        s.arr(x, 250, 90, 42 * h, None, c), s.ball(x, Y(h) - 9, 9), s.t(x, Y(h) - 26, t, c)
    save(s, 'knt-ex15.svg')


def bars(s, x, y, parts, k, w=60):
    """A stacked bar standing on y: (value, label, colour)."""
    for v, lab, c in parts:
        h = v * k
        s.rect(x - w / 2, y - h, w, h, c, INK, 1.5, .55), s.t(x, y - h / 2 + 5, lab, size=12.5)
        y -= h


def two(s, y, *balls):
    """Balls on a line: (x, radius, label, velocity, colour)."""
    for x, r, lab, v, c in balls:
        s.ball(x, y - r, r, lab, c, size=12.5)
        if v:
            d = 1 if v > 0 else -1
            s.arr(x + d * (r + 3), y - r, 0 if v > 0 else 180, 14 + 10 * abs(v), f'{abs(v):g} m/s', RED, size=13)
        else:
            s.t(x, y - 2 * r - 8, 'at rest', GREY, 12.5)


def before_after(name, title, b, a, w=600, h=230):
    s = Pic(w, h, title)
    for y, t, balls in ((h / 2 - 15, 'before', b), (h - 20, 'after', a)):
        s.t(18, y - 20, t, GREY, 13, 'start'), s.line(75, y, w - 15, y, INK, 2), two(s, y, *balls)
    save(s, name)


def draw_energy():
    s = Pic(600, 190, 'The sign of work')
    for x, a, t, c in ((100, 0, 'helps: W = Fs', GREEN), (300, 90, 'across: W = 0', GREY), (500, 180, 'against: W = −Fs', RED)):
        s.ground(x - 85, x + 85, 130), s.block(x, 105, 50, 48, None), s.arr(*at(x, 105, a, 26), a, 48 if a != 90 else 34, 'F', c), s.t(x, 172, t, c), s.arr(x - 30, 20, 0, 60, None, BLUE), s.t(x - 38, 25, 's', BLUE, anchor='end')
    save(s, 'enr-sign.svg')
    s = Pic(520, 230, 'Pulling a sledge')
    s.ground(30, 490, 160), s.block(170, 138, 90, 40, 'sledge'), s.arr(215, 130, 60, 95, '50 N', BLUE), s.arc(215, 130, 34, 0, 60, INK, lab='60°'), s.line(215, 130, 285, 130, GREY, 1.4, '5 4'), s.arr(125, 150, 180, 45, '15 N', ORANGE), s.dim(170, 195, 470, 195, '10 m', 16)
    save(s, 'enr-ex1.svg')
    s = Pic(420, 270, 'Stretching a spring')
    p = Plot(s, (50, 25, 310, 200), (0, 5), (0, 5), xlab=' ')
    s.t(395, 245, 'stretch', INK, 13, 'end')
    p.shade(lambda x: x, 0, 4, GREEN), p.curve(lambda x: x, 0, 4.7, BLUE), p.seg(4, 0, 4, 4, GREY), p.text(2.75, 1.1, 'work = ½ × x × kx', GREEN), p.text(4.1, 2, 'kx', INK, anchor='start'), s.t(p.P(4, 0)[0], p.P(4, 0)[1] + 20, 'x'), s.t(50, 16, 'force')
    save(s, 'enr-spring.svg')
    s = Pic(560, 180, 'Stopping a car')
    s.ground(20, 540, 120)
    for x, o in ((110, 1), (440, .35)):
        s.poly([(x - 45, 108), (x + 45, 108), (x + 45, 84), (x + 26, 84), (x + 14, 62), (x - 20, 62), (x - 32, 84), (x - 45, 84)], WOOD, op=o), s.ball(x - 26, 110, 10, fill='#9ca3af'), s.ball(x + 26, 110, 10, fill='#9ca3af')
    s.arr(158, 90, 0, 70, '20 m/s', GREEN), s.arr(155, 45, 180, 70, '5000 N', RED), s.t(440, 48, 'stopped'), s.dim(110, 145, 440, 145, 's = ?', 16)
    save(s, 'enr-ex2.svg')

    def spring(s, x1, x2, y, n=8):
        d = (x2 - x1) / n
        s.path(f'M {x1} {y} ' + ' '.join(f'L {x1 + d * (k + .5):.1f} {y + (12 if k % 2 else -12)}' for k in range(n)) + f' L {x2} {y}', INK, 2.2)
    s = Pic(560, 220, 'Fired by a spring')
    for y, x, t in ((85, 110, 'squeezed: ½kx² = 4 J'), (190, 160, 'let go: ½mv² = 4 J')):
        s.ground(30, 530, y), s.wall(40, y - 55, y), spring(s, 40, x, y - 22), s.t(400, y - 45, t, BLUE)
        q = x + 22 if y == 85 else 260
        s.block(q, y - 22, 44, 42, None)
    s.arr(285, 168, 0, 60, '4 m/s', GREEN)
    save(s, 'enr-ex3.svg')
    s = Pic(600, 270, 'Energy changes its form')
    s.path('M ' + ' L '.join(f'{x} {40 + 150 * (1 - ((x - 300) / 260) ** 2):.1f}' for x in range(40, 561, 5)), INK, 2.5)
    for x in (70, 170, 300):
        h = ((x - 300) / 260) ** 2 / (230 / 260) ** 2
        y = 40 + 150 * (1 - ((x - 300) / 260) ** 2)
        s.ball(x + (8 if x < 300 else 0), y - 11, 9)
        s.rect(x - 14, 262 - 48 * h, 28, 48 * h, BLUE, INK, 1, .6), s.rect(x - 14, 214, 28, 48 * (1 - h), ORANGE, INK, 1, .6)
    s.t(400, 232, 'orange: kinetic, ½mv²', ORANGE, 13, 'start'), s.t(400, 254, 'blue: potential, mgh', BLUE, 13, 'start')
    save(s, 'enr-swap.svg')
    s = Pic(440, 290, 'A twisting slide')
    s.ground(30, 420, 250), s.path('M 90 50 C 200 50 60 130 170 140 S 160 215 260 225 S 330 248 390 248', BLUE, 6), s.line(80, 50, 80, 250, INK, 3), s.dim(50, 50, 50, 250, '5 m', 10), s.ball(95, 38, 9), s.arr(330, 225, 0, 60, '10 m/s', GREEN, side=16)
    save(s, 'enr-ex4.svg')
    s = Pic(440, 330, 'A swing')
    k, x, y = 100, 150, 30
    q = (x + 2.5 * .8 * k, y + 1.5 * k)
    s.line(60, y, 400, y, INK, 5), s.rope((x, y), q), s.rope((x, y), (x, y + 250)), s.path(f'M {q[0]} {q[1]} A 250 250 0 0 1 {x} {y + 250}', GREY, 1.6, dash='5 4'), s.ball(*q, 11), s.ball(x, y + 250, 11)
    s.line(x, q[1], *q, GREY, 1.4, '5 4'), s.arc(x, y, 50, 270, 323.13, INK, lab='θ'), s.dim(x - 25, y, x - 25, q[1], '1.5 m', 10), s.dim(x - 25, q[1], x - 25, y + 250, '1 m', 10, BLUE), s.t(270, 90, '2.5 m')
    s.arr(x + 14, y + 262, 0, 60, 'v = ?', GREEN)
    save(s, 'enr-ex5.svg')
    s = Pic(440, 270, 'Where the energy went')
    s.line(40, 230, 400, 230, INK, 2), bars(s, 120, 230, [(1500, '1500 J', BLUE)], .13, 90), bars(s, 310, 230, [(960, '960 J', ORANGE), (540, '540 J', RED)], .13, 90), s.t(120, 252, 'top: potential'), s.t(310, 252, 'bottom'), s.t(362, 110 - 35, 'heat', RED, 13, 'start'), s.t(362, 170, 'kinetic', ORANGE, 13, 'start')
    save(s, 'enr-ex6.svg')
    s = Pic(560, 200, 'A borehole pump')
    s.block(280, 90, 110, 70, 'pump, 80%'), s.arr(70, 90, 0, 145, None, BLUE, w=6), s.t(140, 72, '1250 W in', BLUE), s.arr(340, 90, 0, 130, None, GREEN, w=5), s.t(410, 72, '1000 W: water', GREEN), s.arr(280, 128, 270, 35, '250 W lost', RED, w=2)
    save(s, 'enr-ex7.svg')
    s = Pic(540, 280, 'Driving force against speed')
    p = Plot(s, (60, 20, 420, 215), (0, 55), (0, 4.4), (10, 20, 30, 40, 50), (1, 2, 3, 4), xlab='v')
    p.curve(lambda v: 40 / v, 9.2, 54, GREEN), p.seg(0, 1, 54, 1, RED, None, 2.4), p.dot(40, 1, 'greatest speed', dx=0, dy=-14, anchor='middle'), p.dot(20, 2, '20 m/s: 2000 N', dx=10, dy=-6), p.seg(20, 1, 20, 2, ORANGE, None, 2.5), p.text(19.4, 1.3, '1000 N left', ORANGE, anchor='end'), p.text(8, .55, 'resistance', RED), s.t(34, 14, 'kN', GREY, 12)
    save(s, 'enr-ex8.svg')
    # momentum
    s = Pic(540, 210, 'Momentum')
    s.ground(20, 520, 160), s.block(110, 125, 120, 66, '1000 kg'), s.ball(320, 149, 10), s.t(320, 130, '0.4 kg', size=13), s.arr(175, 110, 0, 40, '2 m/s', GREEN), s.arr(335, 149, 0, 40, '2 m/s', GREEN), s.t(110, 60, 'mv = 2000 kg m/s', RED), s.t(360, 60, 'mv = 0.8 kg m/s', RED)
    save(s, 'enr-mom.svg')
    s = Pic(560, 270, 'Two ways to land')
    p = Plot(s, (40, 20, 470, 210), (0, 10.5), (0, 9), xlab='t')
    f, g = (lambda t: 8 * math.sin(math.pi * (t - .5)) if .5 < t < 1.5 else 0), (lambda t: math.sin(math.pi * (t - 2) / 8) if 2 < t < 10 else 0)
    near(area(f, .5, 1.5), area(g, 2, 10))
    p.shade(f, .5, 1.5, RED), p.shade(g, 2, 10, GREEN), p.curve(f, .5, 1.5, RED), p.curve(g, 2, 10, GREEN), p.text(1.8, 7, 'stiff legs: huge force', RED, anchor='start'), p.text(6, 1.5, 'bent knees: small force, long time', GREEN), s.t(48, 14, 'force', GREY, 13, 'start')
    save(s, 'enr-landing.svg')
    s = Pic(520, 170, 'A free kick')
    s.ground(20, 500, 130), s.ball(130, 114, 15), s.t(130, 84, 'at rest', GREY, 13), s.arr(40, 114, 0, 68, None, RED, w=5), s.t(70, 98, '8 N s', RED), s.ball(320, 114, 15), s.arr(338, 114, 0, 85, '20 m/s', GREEN), s.t(130, 40, 'before'), s.t(340, 40, 'after')
    save(s, 'enr-ex9.svg')
    s = Pic(520, 190, 'Hit back')
    s.t(18, 60, 'before', GREY, 13, 'start'), s.t(18, 140, 'after', GREY, 13, 'start')
    s.ball(110, 55, 12), s.arr(125, 55, 0, 180, '+30 m/s', GREEN), s.rect(400, 20, 14, 150, '#b45309', INK), s.ball(380, 135, 12), s.arr(365, 135, 180, 120, '−20 m/s', RED), s.t(435, 100, 'bat', '#b45309', anchor='start')
    save(s, 'enr-ex10.svg')
    s = Pic(460, 270, 'Force against time')
    p = Plot(s, (60, 20, 330, 205), (0, 2.4), (0, 700), (1, 2), (200, 400, 600), xlab=' ')
    f = lambda t: 600 * max(0, 1 - abs(t - 1))  # noqa: E731
    p.shade(f, 0, 2, GREEN), p.curve(f, 0, 2, GREEN), p.text(1, 210, 'area = 6 N s', GREEN), p.dot(1, 600, '600 N'), s.t(400, 252, 't, in hundredths of a second', GREY, 12.5, 'end')
    save(s, 'enr-ex11.svg')
    s = Pic(420, 310, 'Round the corner')
    x, y, k = 220, 260, 25
    s.arr(x, y, 0, 6 * k, None, BLUE), s.t(x + 80, y + 22, 'before: 6', BLUE), s.arr(x, y, 90, 8 * k, None, GREEN), s.t(x - 10, y - 90, 'after: 8', GREEN, anchor='end'), arrow(s, x + 6 * k, y, x + 3, y - 8 * k + 4, RED, 3), s.t(x + 90, y - 105, 'impulse: 10 N s', RED, anchor='start'), s.arc(x + 6 * k, y, 34, 126.87, 180, INK), s.t(x + 92, y - 12, '53.1°', size=12.5)
    save(s, 'enr-ex12.svg')
    s = Pic(480, 210, 'Two skaters')
    for x, d in ((200, -1), (280, 1)):
        s.ball(x, 60, 14), s.line(x, 74, x, 125, INK, 5), s.line(x, 125, x - 12, 165, INK, 5), s.line(x, 125, x + 12, 165, INK, 5), s.line(x, 92, 240, 92, INK, 4), s.arr(x + d * 20, 110, 0 if d > 0 else 180, 85, 'F', RED)
    s.line(40, 172, 440, 172, '#60a5fa', 4)
    save(s, 'enr-skaters.svg')
    s = Pic(560, 230, 'Two trucks lock together')
    for y, xs in ((95, (150, 380)), (205, (260, 335))):
        s.line(70, y, 540, y, INK, 2), s.t(14, y - 20, 'before' if y == 95 else 'after', GREY, 13, 'start'), s.block(xs[0], y - 26, 90, 46, '3 t'), s.block(xs[1], y - 20, 58, 34, '1 t', fill=SKY)
    s.arr(198, 69, 0, 60, '4 m/s', GREEN), s.t(380, 45, 'at rest', GREY, 13), s.arr(368, 185, 0, 48, '3 m/s', GREEN)
    save(s, 'enr-ex13.svg')
    s = Pic(520, 220, 'Stepping off a canoe')
    s.path('M 120 140 L 330 140 L 305 172 L 145 172 Z', INK, 2, WOOD), s.line(20, 165, 500, 165, '#60a5fa', 4), s.t(225, 160, '120 kg'), s.ball(360, 62, 12), s.line(360, 74, 360, 112, INK, 5), s.line(360, 112, 345, 142, INK, 5), s.line(360, 112, 380, 138, INK, 5), s.arr(385, 90, 0, 70, '2 m/s', GREEN), s.arr(112, 140, 180, 38, '1 m/s', RED), s.t(360, 38, '60 kg')
    save(s, 'enr-ex14.svg')
    s = Pic(420, 330, 'A crash at a junction')
    x, y, k = 120, 270, 15
    s.arr(x, y, 0, 12 * k, None, BLUE), s.t(x + 90, y + 24, 'car: 12 000', BLUE), s.arr(x, y, 90, 12 * k, None, GREEN), s.t(x - 8, y - 110, 'van:', GREEN, anchor='end'), s.t(x - 8, y - 90, '12 000', GREEN, anchor='end'), s.arr(x, y, 45, 12 * k * sqrt(2), None, RED), s.t(x + 100, y - 145, 'together', RED, anchor='end'), s.line(x + 180, y, x + 180, y - 180, GREY, 1.4, '5 4'), s.line(x, y - 180, x + 180, y - 180, GREY, 1.4, '5 4'), s.arc(x, y, 40, 0, 45, INK, lab='45°')
    save(s, 'enr-ex15.svg')
    s = Pic(500, 220, 'A steady jet')
    s.wall(360, 30, 190, False)
    s.rect(120, 95, 236, 16, '#60a5fa'), s.rect(344, 95, 12, 85, '#60a5fa'), s.rect(40, 85, 80, 36, WOOD, INK, 2), s.t(80, 108, 'hose', size=13), s.t(235, 80, '5 kg every second, 12 m/s', BLUE, 13), s.arr(375, 103, 0, 60, '60 N', RED)
    save(s, 'enr-ex16.svg')


def draw_impact():
    s = Pic(560, 170, 'The scale of bounciness')
    X = lambda e: 60 + 440 * e  # noqa: E731
    s.line(X(0), 110, X(1), 110, INK, 3)
    for e, t, c in ((0, 'wet clay', RED), (.75, 'tennis ball', ORANGE), (1, 'perfect bounce', GREEN)):
        s.circle(X(e), 110, 7, c), s.t(X(e), 138, f'e = {e:g}'), s.t(X(e) - (12 if e == 1 else 0), 90 if e != .75 else 90, t, c, 13)
    s.t(X(0), 40, 'stays together', GREY, 13), s.t(X(1) - 10, 40, 'loses nothing', GREY, 13)
    save(s, 'imp-scale.svg')
    s = Pic(460, 330, 'A dropped ball')
    Y = lambda h: 290 - 135 * h  # noqa: E731
    s.ground(40, 420, 290), s.ball(130, Y(1.8) - 11, 11), s.arr(130, Y(1.8), 270, 200, '6 m/s', RED), s.dim(90, Y(1.8), 90, 290, '1.8 m', 12), s.arr(290, 288, 90, 48, None, GREEN), s.t(302, 270, '3 m/s', GREEN, anchor='start'), s.ball(290, Y(.45) - 11, 11), s.dim(250, Y(.45), 250, 290, '0.45 m', 12)
    save(s, 'imp-ex1.svg')
    before_after('imp-ex2.svg', 'One ball hits another', [(150, 24, '2 kg', 6, WOOD), (380, 17, '1', 0, SKY)], [(230, 24, '2 kg', 3, WOOD), (380, 17, '1', 6, SKY)])
    before_after('imp-ex3.svg', 'Head-on', [(150, 27, '3 kg', 4, WOOD), (450, 17, '1', -4, SKY)], [(230, 27, '3 kg', 1, WOOD), (380, 17, '1', 5, SKY)])
    s = Pic(420, 270, 'Energy before and after')
    s.line(50, 230, 380, 230, INK, 2), bars(s, 130, 230, [(36, '36 J', BLUE)], 5, 80), bars(s, 290, 230, [(9, '2 kg: 9 J', WOOD), (18, '1 kg: 18 J', SKY), (9, 'lost: 9 J', RED)], 5, 100), s.t(130, 252, 'before'), s.t(290, 252, 'after')
    save(s, 'imp-ex4.svg')
    s = Pic(540, 250, 'A slanted bounce')
    x, y, k = 260, 195, 21
    s.ground(30, 510, y)
    arrow(s, x - 8 * k, y - 6 * k, x - 4, y - 3, RED, 3), arrow(s, x, y, x + 8 * k, y - 3 * k, GREEN, 3), s.t(x - 8 * k + 70, y - 6 * k + 18, '10 m/s', RED, anchor='start'), s.t(x + 8 * k + 8, y - 3 * k, '8.54 m/s', GREEN, anchor='start')
    s.line(x - 8 * k, y - 6 * k, x - 8 * k, y, GREY, 1.4, '5 4'), s.t(x - 8 * k - 8, y - 3 * k, '6', GREY, anchor='end'), s.t(x - 4 * k, y + 24, '8', GREY), s.line(x + 8 * k, y - 3 * k, x + 8 * k, y, GREY, 1.4, '5 4'), s.t(x + 8 * k + 8, y - 20, '3', GREY, anchor='start'), s.t(x + 4 * k, y + 24, '8', GREY)
    s.arc(x, y, 60, 143.13, 180, INK), s.t(x - 84, y - 14, '36.9°', size=12.5), s.arc(x, y, 60, 0, 20.56, INK), s.t(x + 84, y - 10, '20.6°', size=12.5), s.ball(x, y - 9, 9)
    save(s, 'imp-ex5.svg')
    s = Pic(500, 230, 'The line of centres')
    s.line(30, 115, 470, 115, GREY, 1.6, '7 5'), s.ball(200, 115, 50, None), s.ball(300, 115, 50, None, SKY), s.circle(200, 115, 4, INK), s.circle(300, 115, 4, INK), s.line(250, 40, 250, 190, GREY, 1.2, '3 4'), s.arr(304, 115, 0, 90, None, RED), s.arr(196, 115, 180, 90, None, RED), s.t(385, 98, 'push on B', RED), s.t(115, 98, 'push on A', RED), s.t(200, 98, 'A'), s.t(300, 98, 'B'), s.t(440, 145, 'line of centres', GREY, 13), s.t(250, 210, 'across: no push', GREY, 13)
    save(s, 'imp-line.svg')
    s = Pic(560, 300, 'Snooker')
    k = 26
    for x0, t in ((60, 'before'), (330, 'after')):
        s.line(x0, 210, x0 + 215, 210, GREY, 1.3, '6 5'), s.t(x0 + 100, 30, t), s.ball(x0 + 40, 210, 20, 'A'), s.ball(x0 + 80, 210, 20, 'B', SKY)
    arrow(s, 100 - 4 * k * .8, 210 + 3 * k * .8, 100 - 17, 210 + 12, GREEN, 3), s.t(64, 282, '(4, 3)', GREEN), s.arr(431, 210, 0, 3 * k, '(3, 0)', RED, side=16), arrow(s, 377, 191, 377 + k, 191 - 3 * k, GREEN, 3), s.t(377 + k + 6, 191 - 3 * k, '(1, 3)', GREEN, anchor='start'), s.t(168, 170, 'at rest', GREY, 13)
    save(s, 'imp-ex6.svg')
    s = Pic(560, 230, 'A string goes tight')
    for y, x1, x2 in ((95, 170, 330), (205, 170, 360)):
        s.ground(70, 540, y), s.t(12, y - 20, 'before' if y == 95 else 'after', GREY, 13, 'start'), s.block(x2, y - 22, 60, 42, '2 kg'), s.block(x1 - 20, y - 18, 46, 34, '1 kg', fill=SKY)
    s.path('M 173 78 C 210 110 240 60 300 74', INK, 2), s.rope((173, 185), (330, 185)), s.arr(364, 73, 0, 75, '6 m/s', GREEN), s.arr(394, 183, 0, 52, '4 m/s', GREEN), s.arr(178, 172, 0, 45, 'J', RED), s.arr(325, 172, 180, 45, 'J', RED)
    save(s, 'imp-ex7.svg')
    s = Pic(520, 270, 'A ballistic pendulum')
    s.line(150, 25, 420, 25, INK, 4), s.rope((250, 25), (250, 170)), s.block(250, 190, 70, 42, '1.98 kg', size=12.5), s.arr(70, 190, 0, 100, '300 m/s', RED, side=16), s.rect(52, 185, 16, 9, INK)
    s.rope((250, 25), (347, 133)), s.block(361, 149, 70, 42, None, 0, SKY), s.line(290, 190, 470, 190, GREY, 1.4, '5 4'), s.line(400, 149, 470, 149, GREY, 1.4, '5 4'), s.dim(455, 149, 455, 190, '0.45 m', -10), s.arr(250, 235, 0, 60, '3 m/s', GREEN)
    save(s, 'imp-ex8.svg')


def draw_systems():
    s = Pic(520, 270, 'A group of particles')
    P = ((150, 170), (270, 90), (320, 200))
    s.add(f'<ellipse cx="245" cy="150" rx="150" ry="100" fill="{SKY}" stroke="{GREY}" stroke-width="1.6" stroke-dasharray="7 5"/>')
    for a, b in ((0, 1), (1, 2), (2, 0)):
        for p, q in ((P[a], P[b]), (P[b], P[a])):
            d = math.dist(p, q)
            u = ((q[0] - p[0]) / d, (q[1] - p[1]) / d)
            arrow(s, p[0] + 14 * u[0], p[1] + 14 * u[1], p[0] + 48 * u[0], p[1] + 48 * u[1], GREEN, 2.4)
    for p in P:
        s.ball(*p, 11)
    s.arr(335, 200, 0, 90, 'external', RED), s.t(110, 36, 'internal: in pairs', GREEN)
    save(s, 'sys-group.svg')
    s = Pic(540, 190, 'Three on a line')
    X = lambda v: 60 + 70 * v  # noqa: E731
    s.line(40, 110, 510, 110, INK, 3)
    for x, m in ((0, 2), (2, 3), (6, 5)):
        s.ball(X(x), 110 - 10 - 2 * m, 10 + 2 * m, f'{m}'), s.t(X(x), 134, f'x = {x}', size=12.5)
    s.poly([(X(3.6), 112), (X(3.6) - 14, 140), (X(3.6) + 14, 140)], ORANGE), s.t(X(3.6), 162, 'G: 3.6 m', ORANGE)
    save(s, 'sys-ex1.svg')
    s = Pic(460, 330, 'Three in a plane')
    p = Plot(s, (50, 25, 360, 260), (0, 7), (0, 5), range(1, 7), range(1, 5))
    pts = ((0, 0, 1), (6, 0, 2), (2, 4, 3))
    for a, b in ((0, 1), (1, 2), (2, 0)):
        p.seg(*pts[a][:2], *pts[b][:2], GREY)
    for x, y, m in pts:
        s.ball(*p.P(x, y), 9 + 3 * m, f'{m}', size=13)
    p.dot(3, 2), s.t(p.P(3, 2)[0], p.P(3, 2)[1] + 24, 'G (3, 2)', ORANGE)
    save(s, 'sys-ex2.svg')
    s = Pic(560, 280, 'A spinning spanner')
    y = lambda x: 235 - 190 * (1 - ((x - 280) / 240) ** 2) * .95  # noqa: E731
    ends = []
    for k in range(121):
        x = 60 + 440 * k / 120
        ends.append(at(x, y(x), 60 - k * 6.2, 36))
    s.path('M ' + ' L '.join(f'{a:.1f} {b:.1f}' for a, b in ends), GREY, 1.4, dash='4 4')
    s.path('M ' + ' L '.join(f'{x} {y(x):.1f}' for x in range(60, 501, 5)), BLUE, 2.6)
    for k in range(0, 121, 20):
        x = 60 + 440 * k / 120
        a, b = at(x, y(x), 60 - k * 6.2, 36), at(x, y(x), 240 - k * 6.2, 22)
        s.line(*a, *b, INK, 7), s.circle(*a, 9, INK), s.circle(x, y(x), 5, ORANGE)
    s.t(280, 130, 'G: a smooth curve', BLUE), s.t(280, 265, 'an end: loops', GREY)
    save(s, 'sys-spanner.svg')
    s = Pic(480, 170, 'The pull on a pair')
    s.ground(30, 450, 130), s.block(120, 106, 60, 46, '4 kg'), s.block(280, 101, 76, 56, '6 kg'), s.path('M 150 106 ' + ' '.join(f'L {155 + 10 * k} {106 + (9 if k % 2 else -9)}' for k in range(8)) + ' L 242 106', INK, 2), s.arr(318, 101, 0, 80, '20 N', RED)
    gx = mean((4, 120), (6, 280))
    s.circle(gx, 60, 6, ORANGE), s.t(gx - 12, 65, 'G', ORANGE, anchor='end'), s.arr(gx + 8, 60, 0, 60, 'a = 2', BLUE)
    save(s, 'sys-ex3.svg')
    s = Pic(560, 290, 'A rocket bursts')
    p = Plot(s, (30, 20, 480, 215), (0, 100), (0, 11), (30, 60, 90), xlab=' ')
    f = lambda x: 10 * (1 - ((x - 30) / 30) ** 2)  # noqa: E731
    p.curve(f, 0, 30, BLUE)
    p.s.path('M ' + ' L '.join('%.1f %.1f' % p.P(x, f(x)) for x in range(30, 61)), GREY, 2, dash='6 5')
    p.curve(lambda x: 10 * (1 - ((x - 30) / 60) ** 2), 30, 90, GREEN), p.seg(30, 10, 30, 0, GREEN, None, 2.6)
    p.dot(30, 10, 'burst', RED), p.dot(60, 0, 'G', GREY, dx=6), p.dot(30, 0, None, GREEN), p.dot(90, 0, None, GREEN)
    save(s, 'sys-ex4.svg')
    s = Pic(440, 260, 'Two kinds of energy')
    s.line(50, 220, 400, 220, INK, 2), bars(s, 130, 220, [(36, 'total: 36 J', BLUE)], 5, 100), bars(s, 300, 220, [(12, '½Mv²: 12 J', GREEN), (24, 'about G: 24 J', ORANGE)], 5, 120)
    save(s, 'sys-ex5.svg')
    s = Pic(460, 250, 'Angular momentum of a particle')
    s.circle(180, 200, 5, INK), s.t(180, 224, 'O'), s.line(40, 70, 420, 70, GREY, 1.5, '6 5'), s.ball(320, 70, 11), s.arr(309, 70, 180, 90, 'mv', RED, side=-14), s.line(180, 200, 180, 70, BLUE, 2.4), s.t(168, 140, 'd', BLUE, anchor='end'), s.line(180, 82, 192, 82, INK, 1.3), s.line(192, 82, 192, 70, INK, 1.3), s.arc(180, 200, 40, 20, 160, GREEN, head=True)
    save(s, 'sys-ang.svg')
    s = Pic(520, 270, 'Two particles pass O')
    s.circle(260, 150, 5, INK), s.t(260, 174, 'O'), s.line(260, 150, 350, 150, BLUE, 2), s.t(305, 142, '3 m', BLUE), s.ball(350, 190, 13, '2'), s.arr(350, 176, 90, 90, '5 m/s', GREEN), s.line(260, 150, 140, 150, BLUE, 2), s.t(200, 142, '4 m', BLUE), s.ball(140, 200, 10, '1'), s.arr(140, 189, 90, 105, '6 m/s', RED)
    s.t(400, 240, 'anticlockwise: 30', GREEN), s.t(120, 240, 'clockwise: 24', RED)
    save(s, 'sys-ex6.svg')
    s = Pic(480, 210, 'A turning dumb-bell')
    s.line(90, 110, 390, 110, INK, 5), s.ball(90, 110, 24, '3 kg', size=12.5), s.ball(390, 110, 24, '3 kg', size=12.5), s.circle(240, 110, 7, ORANGE), s.arc(240, 110, 48, 20, 160, GREEN, 3, head=True), s.t(240, 46, '6 N m', GREEN), s.dim(90, 160, 240, 160, '0.5 m'), s.dim(240, 160, 390, 160, '0.5 m')
    save(s, 'sys-ex7.svg')
    s = Pic(560, 250, 'Pull the masses in')
    for x, r, w in ((160, 100, '2 rad/s'), (430, 50, '8 rad/s')):
        s.add(f'<circle cx="{x}" cy="120" r="{r}" fill="none" stroke="{GREY}" stroke-width="1.4" stroke-dasharray="5 4"/>'), s.line(x - r, 120, x + r, 120, INK, 3), s.ball(x - r, 120, 12), s.ball(x + r, 120, 12), s.circle(x, 120, 5, ORANGE), s.t(x, 240, w, GREEN), s.t(x + r / 2, 112, '0.8 m' if r == 100 else '0.4', BLUE, 12.5)
    s.arr(285, 120, 0, 50, None, GREY)
    save(s, 'sys-ex8.svg')
    s = Pic(420, 270, 'A solid body in small pieces')
    s.path('M 90 130 C 80 50 190 30 260 50 S 380 120 340 190 S 200 250 140 220 S 95 180 90 130 Z', INK, 2.4, WOOD)
    for x, y in ((150, 90), (290, 90), (300, 185), (170, 195), (230, 70)):
        s.line(210, 140, x, y, BLUE, 1.5), s.rect(x - 7, y - 7, 14, 14, '#ffffff', INK, 1.5)
    s.t(262, 120, 'r', BLUE), s.t(290, 74, 'm'), s.circle(210, 140, 6, ORANGE), s.arc(210, 140, 34, 200, 330, GREEN, head=True), s.t(212, 192, 'ω', GREEN)
    save(s, 'sys-rigid.svg')


def disc(s, x, y, r, fill=WOOD):
    s.ball(x, y, r, None, fill), s.circle(x, y, 4, INK)


def draw_rotation():
    s = Pic(360, 290, 'The angle turned')
    disc(s, 180, 150, 110, SKY), s.line(180, 150, 290, 150, GREY, 2, '6 5'), s.line(180, 150, *at(180, 150, 50, 110), INK, 5), s.arc(180, 150, 46, 0, 50, BLUE, 2.4, lab='θ'), s.arc(180, 150, 124, 60, 110, GREEN, 3, head=True), s.t(150, 20, 'ω', GREEN, 17)
    save(s, 'rot-angle.svg')
    s = Pic(500, 270, 'Speeding up steadily')
    p = Plot(s, (50, 20, 400, 210), (0, 5.8), (0, 38), range(1, 6), (10, 20, 30), xlab='t')
    f = lambda t: 2 * math.pi * t  # noqa: E731
    p.shade(f, 0, 5, GREEN), p.curve(f, 0, 5, GREEN), p.dot(5, f(5), '31.4 rad/s', dx=-8, dy=-8, anchor='end'), p.text(3.5, 7, 'area = 78.5 rad', GREEN)
    save(s, 'rot-ex1.svg')
    s = Pic(440, 300, 'Points on a turning disc')
    disc(s, 200, 160, 115, SKY)
    for r in (55, 115):
        s.arr(200 + r, 160, 90, r * .95, f'v = rω' if r > 60 else None, GREEN), s.circle(200 + r, 160, 5, INK)
    a = at(200, 160, 215, 115)
    s.circle(*a, 5, INK), s.arr(*a, 35, 70, None, ORANGE), s.t(122, 178, 'rω²', ORANGE), s.arr(*a, 305, 50, 'rα', RED)
    s.line(200, 160, 315, 160, BLUE, 1.6), s.t(285, 178, 'r', BLUE)
    save(s, 'rot-point.svg')
    s = Pic(460, 230, 'The acceleration at the rim')
    s.arr(380, 180, 180, 300, 'aₙ = 30', ORANGE, side=16), s.arr(380, 180, 90, 60, 'aₜ = 6', GREEN), s.arr(380, 180, 180 - deg(math.atan(.2)), 306, 'a = 30.6', INK, side=-16), s.circle(380, 180, 6, INK), s.t(60, 206, 'to the centre', GREY, 13)
    save(s, 'rot-ex2.svg')
    s = Pic(640, 190, 'Five bodies')
    s.add(f'<circle cx="70" cy="80" r="38" fill="none" stroke="{INK}" stroke-width="6"/>'), s.circle(70, 80, 4, RED), disc(s, 190, 80, 40), s.circle(190, 80, 4, RED), s.ball(310, 80, 40, None, '#fcd34d'), s.add('<ellipse cx="298" cy="66" rx="14" ry="9" fill="#ffffff" fill-opacity="0.7"/>'), s.circle(310, 80, 4, RED)
    s.line(385, 80, 485, 80, INK, 7), s.circle(435, 80, 5, RED), s.line(525, 80, 625, 80, INK, 7), s.circle(525, 80, 5, RED)
    for x, a, b in ((70, 'hoop', 'mr²'), (190, 'disc', '½mr²'), (310, 'solid ball', '⅖mr²'), (435, 'rod, middle', 'ml²/12'), (572, 'rod, end', 'ml²/3')):
        s.t(x, 150, a, size=13), s.t(x, 173, b, BLUE)
    save(s, 'rot-table.svg')
    s = Pic(420, 250, 'A grinding wheel')
    disc(s, 200, 125, 80, SAND), s.arc(200, 125, 98, 50, 130, GREEN, 3, head=True), s.t(200, 18, '40 rad/s', GREEN), s.arc(200, 125, 50, -20, -110, RED, 3, head=True), s.t(262, 215, 'friction 4.5 N m', RED, anchor='start'), s.line(200, 125, 280, 125, BLUE, 1.6), s.t(240, 118, '0.3 m', BLUE, 13)
    save(s, 'rot-ex3.svg')
    s = Pic(440, 330, 'A bucket and a drum')
    disc(s, 180, 100, 62, WOOD), s.t(180, 85, '8 kg'), s.rope((242, 100), (242, 220)), s.poly([(218, 220), (266, 220), (260, 264), (224, 264)], SKY), s.t(242, 247, '4 kg', size=13)
    s.arr(242, 264, 270, 40, '40 N', RED), s.arr(242, 218, 90, 40, 'T', GREEN, side=14), s.arr(242, 102, 270, 42, 'T', GREEN, side=16), s.arr(330, 200, 270, 60, 'a', BLUE), s.arc(180, 100, 76, 120, 60, BLUE, 2.4, head=True), s.t(180, 18, 'α', BLUE)
    save(s, 'rot-ex4.svg')
    s = Pic(440, 300, 'A falling rod')
    s.line(110, 50, 330, 50, INK, 8), s.line(110, 50, 110, 270, '#93c5fd', 8), s.circle(110, 50, 7, ORANGE), s.path('M 330 50 A 220 220 0 0 1 110 270', GREY, 1.5, dash='5 4'), s.circle(220, 50, 6, RED), s.t(220, 34, 'G', RED), s.circle(110, 160, 6, RED), s.t(125, 165, 'G', RED, anchor='start'), s.dim(80, 50, 80, 160, '0.6 m', 10), s.arr(110, 270, 180, 60, '6 m/s', GREEN), s.t(104, 32, 'hinge', ORANGE)
    save(s, 'rot-ex5.svg')
    s = Pic(400, 330, 'A compound pendulum')
    a = at(180, 60, 295, 150)
    s.path(f'M 160 40 C 210 20 230 60 250 120 S 330 230 270 270 S 180 200 170 130 S 130 60 160 40 Z', INK, 2.4, WOOD)
    s.line(180, 60, 180, 290, GREY, 1.5, '5 4'), s.line(180, 60, *a, BLUE, 2.2), s.circle(180, 60, 6, ORANGE), s.t(162, 66, 'O', ORANGE, anchor='end'), s.circle(*a, 6, RED), s.t(a[0] + 12, a[1] + 2, 'G', RED, anchor='start'), s.arr(*a, 270, 75, 'mg', RED), s.arc(180, 60, 70, 270, 295, INK, lab='θ'), s.t(232, 130, 'h', BLUE)
    save(s, 'rot-pendulum.svg')
    s = Pic(360, 300, 'A swinging rod')
    q = at(180, 40, 285, 220)
    s.line(180, 40, *at(180, 40, 255, 220), '#93c5fd', 7), s.line(180, 40, *q, INK, 8), s.circle(180, 40, 7, ORANGE), s.circle(*at(180, 40, 285, 110), 6, RED), s.t(228, 150, 'G', RED, anchor='start'), s.arc(180, 40, 236, 257, 283, GREEN, 2, head=True), s.t(232, 90, '0.3 m', BLUE, anchor='start'), s.t(180, 294, 'there and back: 1.26 s', GREEN)
    save(s, 'rot-ex6.svg')
    s = Pic(520, 230, 'Clay on a turntable')
    for x, w, t in ((130, '6 rad/s', 'before'), (380, '3 rad/s', 'after')):
        s.add(f'<ellipse cx="{x}" cy="130" rx="100" ry="34" fill="{SKY}" stroke="{INK}" stroke-width="2"/>'), s.circle(x, 130, 5, INK), s.t(x, 25, t), s.t(x, 200, w, GREEN)
    s.ball(180, 65, 12, None, '#b45309'), s.arr(180, 78, 270, 34, None, RED), s.ball(430, 122, 12, None, '#b45309'), s.line(380, 130, 420, 124, BLUE, 1.8), s.t(396, 118, '0.5 m', BLUE, 12)
    save(s, 'rot-ex7.svg')


def draw_plane():
    s = Pic(640, 230, 'Two motions in one')
    for x, t in ((100, 'translation'), (320, 'rotation about G'), (540, 'rolling')):
        disc(s, x, 115, 58, SKY), s.t(x, 215, t)
    s.t(210, 122, '+', size=26), s.t(430, 122, '=', size=26)
    for y in (57, 115, 173):
        s.arr(100, y, 0, 45, None, GREEN)
    s.arr(320, 57, 0, 45, None, ORANGE), s.arr(320, 173, 180, 45, None, ORANGE), s.arr(540, 57, 0, 88, None, RED), s.arr(540, 115, 0, 45, None, RED), s.circle(540, 173, 5, RED)
    save(s, 'rot-plane.svg')
    s = Pic(460, 270, 'A rolling wheel')
    s.ground(30, 430, 230), disc(s, 170, 135, 95, SKY), s.arr(170, 40, 0, 160, '12 m/s', RED), s.arr(170, 135, 0, 80, None, GREEN), s.t(275, 140, '6 m/s', GREEN, anchor='start'), s.circle(170, 230, 6, ORANGE), s.t(170, 258, 'at rest', ORANGE), s.t(160, 128, 'G', anchor='end')
    for r in (24, 48, 72):
        s.line(170 + (95 - r) * 0, 135 - r, 170 + 80 + r * 80 / 95, 135 - r, GREY, .8, '3 4')
    save(s, 'rot-roll.svg')
    s = Pic(460, 310, 'The instantaneous centre')
    A, B, C = (90, 230), (260, 260), (190, 60)
    s.path('M 60 220 C 60 170 290 200 300 250 S 90 300 60 220 Z', INK, 2, WOOD)
    for p, n in ((A, 'A'), (B, 'B')):
        d = math.dist(p, C)
        ang = deg(math.atan2(C[1] - p[1], p[0] - C[0]))
        s.line(*p, *C, GREY, 1.5, '6 5'), s.arr(*p, ang + 90, d * (.42 if n == 'B' else .5), f'v of {n}', GREEN), s.circle(*p, 5, INK), s.t(p[0] - 14, p[1] + 5, n)
    s.circle(*C, 6, RED), s.t(C[0], C[1] - 14, 'C', RED), s.arc(*C, 36, 235, 295, RED, head=True), s.t(C[0] + 2, C[1] + 56, 'ω', RED)
    save(s, 'rot-ic.svg')
    s = Pic(440, 330, 'A sliding ladder')
    k, x, y = 52, 110, 270
    s.wall(x, 30, y), s.ground(x, 400, y), s.line(x + 5, y - 4 * k, x + 3 * k, y - 5, '#b45309', 6), s.line(x, y - 4 * k, x + 3 * k, y - 4 * k, GREY, 1.6, '6 5'), s.line(x + 3 * k, y - 4 * k, x + 3 * k, y, GREY, 1.6, '6 5')
    s.circle(x + 3 * k, y - 4 * k, 6, RED), s.t(x + 3 * k + 14, y - 4 * k - 4, 'C', RED), s.arr(x + 3 * k + 4, y - 8, 0, 70, None, GREEN), s.t(x + 3 * k + 45, y - 18, '2 m/s', GREEN), s.arr(x + 6, y - 4 * k, 270, 60, None, GREEN), s.t(x - 14, y - 4 * k + 40, 'v = ?', GREEN, anchor='end'), s.t(x + 1.5 * k, y - 4 * k - 9, '3 m', BLUE), s.t(x + 3 * k + 9, y - 2 * k, '4 m', BLUE, anchor='start'), s.t(x + 1.6 * k, y - 2.3 * k, '5 m', '#b45309', anchor='start')
    save(s, 'rot-ladder.svg')
    s = Pic(400, 260, 'The point on the road')
    s.ground(40, 360, 220), disc(s, 190, 130, 90, SKY), s.circle(190, 220, 6, ORANGE), s.arr(190, 216, 90, 62, '120', RED, side=-12), s.arr(190, 130, 0, 60, None, GREEN), s.t(290, 135, '6 m/s', GREEN, anchor='start'), s.t(190, 248, 'v = 0, but a is not 0', ORANGE)
    save(s, 'rot-ex8.svg')
    s = Pic(520, 350, 'A disc on a slope')
    f = s.slope(480, 300, 340, .75)
    a = deg(math.atan(.75))
    c = f(230, 42)
    disc(s, *c, 42), s.arr(*c, 270, 95, '60 N', RED), s.arr(*c, -a, 95, '36 N', BLUE), s.arr(*c, 270 - a, 90, None, BLUE), s.t(c[0] - 62, c[1] + 88, '48 N', BLUE), s.arr(*f(230, 0), 180 - a, 75, None, ORANGE), s.t(*f(290, 18), 'F', ORANGE), s.arr(*f(230, 84), 90 - a, 55, 'N', GREEN)
    save(s, 'rot-ex9.svg')
    s = Pic(360, 300, 'A falling reel')
    s.rope((222, 30), (222, 150)), s.path('M 206 30 L 238 30', INK, 5), disc(s, 170, 150, 52), s.arr(222, 150, 90, 70, 'T = 2 N', GREEN, side=-12), s.arr(170, 150, 270, 100, '6 N', RED), s.arr(80, 120, 270, 60, 'a', BLUE)
    save(s, 'rot-ex10.svg')
    s = Pic(560, 260, 'The great race')
    f = s.slope(520, 225, 480, .38, 'θ')
    for d, n, c in ((95, 'ball', '#fcd34d'), (112 + 65, 'disc', WOOD), (290, 'hoop', '#ffffff')):
        q = f(d, 21)
        s.ball(*q, 20, None, c), s.t(q[0] + 8, q[1] - 30, n)
        if n == 'disc':
            s.circle(*q, 3, INK)
    s.add('<ellipse cx="%.1f" cy="%.1f" rx="7" ry="4" fill="#ffffff"/>' % (f(95, 21)[0] - 6, f(95, 21)[1] - 8))
    save(s, 'rot-ex11.svg')
    s = Pic(500, 270, 'From skidding to rolling')
    p = Plot(s, (45, 20, 390, 210), (0, 2.2), (0, 8), (1, 2), (1, 3, 5, 7), xlab='t')
    p.curve(lambda t: 7 - 2 * t if t < 1 else 5, 0, 2.1, GREEN), p.curve(lambda t: 5 * t if t < 1 else 5, 0, 1, ORANGE), p.dot(1, 5, 'rolls from here: 5 m/s', INK, dx=6, dy=-12), p.text(.35, 7.1, 'v = 7 − 2t', GREEN), p.text(.62, 1.9, 'rω = 5t', ORANGE, anchor='start')
    save(s, 'rot-ex12.svg')


if __name__ == '__main__':
    todo = [n[6:] for n in list(globals()) if n.startswith('check_')]
    for n in todo:
        globals()['check_' + n]()
    for n in todo:
        if len(sys.argv) < 2 or n in sys.argv[1:]:
            globals()['draw_' + n]()
    print(f'mechanics 124: every number holds, {SEEN} answers found in the lessons')
