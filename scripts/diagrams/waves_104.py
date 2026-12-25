"""Check the numbers in the vibration, wave and sound lessons of physics, then draw their pictures.

    python3 scripts/diagrams/waves_104.py

Run from the vault root. Lessons: physics/14 to 20. The damped, driven and coupled swings are stepped through time from the forces
alone, and the wave equation is tested with small differences, so nothing here trusts the formulas in the lessons.
Output: physics/images/dam-*, cou-*, wav-*, sup-*, weq-*, dop-* and snd-*.svg.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import physics_101 as P1  # noqa: E402
import society_kit as K  # noqa: E402
from physics_101 import said  # noqa: E402
from physics_102 import (BLUE, GREEN, GREY, IMG, INK, METAL, ORANGE, PURPLE, RED, SAND, SKY, WATER, WOOD, Plot, S, arrow, at, cos, near, out, pi,  # noqa: E402
                         rad, rows, sin, sqrt, tick)
from society_kit import person  # noqa: E402
from svgkit import Svg  # noqa: E402

Svg.subscripts = True
exp, log = math.exp, math.log
AIR = 340


# ------------------------------------------------------------------ checks
def step(acc, x, v, t1, h=1e-4):
    """Step the bodies x with speeds v under acc(x, v, t). Yields t, x."""
    n = round(t1 / h)
    for i in range(n + 1):
        t = i * h
        yield t, x
        a = acc(x, v, t)
        m = [p + q * h / 2 for p, q in zip(v, a)]
        y = [p + q * h / 2 for p, q in zip(x, v)]
        a = acc(y, m, t + h / 2)
        x, v = [p + q * h for p, q in zip(x, m)], [p + q * h for p, q in zip(v, a)]


def wave_speed(f, pt, dims):
    """The speed that makes f(x..., t) obey the wave equation at the point: from second differences only."""
    h = 1e-3
    def second(i):
        a, b = list(pt), list(pt)
        a[i] += h
        b[i] -= h
        return (f(*a) + f(*b) - 2 * f(*pt)) / h / h
    return sqrt(second(dims) / sum(second(i) for i in range(dims)))


def check():
    # 14: step the swings
    X = [x[0] for t, x in step(lambda x, v, t: [-25 * x[0] - 6 * v[0]], [1.], [0.], 4)]
    zero = [i * 1e-4 for i in range(1, len(X)) if X[i - 1] > 0 >= X[i]]
    near(zero[1] - zero[0], pi / 2, 1e-3)
    late = [abs(x[0]) for t, x in step(lambda x, v, t: [(-200 * x[0] - .5 * v[0] + 2 * cos(20 * t)) / .5], [0.], [0.], 24, 1e-3) if t > 20]
    near(max(late), .2, .001)
    late = [abs(x[0]) for t, x in step(lambda x, v, t: [(-200 * x[0] - .5 * v[0] + 2 * cos(10 * t)) / .5], [0.], [0.], 24, 1e-3) if t > 20]
    near(max(late), 4 / sqrt(300 ** 2 + 100), 1e-4), near(8 * exp(-1), 2.94, .005), near(log(2) / .5, 1.39, .005), near(.9 ** 5, .59, .001), near(.9 ** 10, .35, .002), near(2 * 250 * sqrt(64), 4000), near(6 * exp(-1), 2.21, .005), near(exp(-5), .0067, .0001)
    said('physics/14-', '2.94 cm', '1.39 s', '0.59', '0.35', '1.57 s', '4000 kg/s', '0.20 m', '0.013 m', '2.0 s', '10', '2.21 cm', '0.81', '8.0 rad/s', '120 kg/s', '0.050 m')
    # 15
    P = lambda k, c, m: (lambda x, v, t: [(-k * x[0] + c * (x[1] - x[0])) / m, (-k * x[1] - c * (x[1] - x[0])) / m])  # noqa: E731
    for t, x in step(P(50, 11, .5), [4., 0.], [0., 0.], .5):
        pass
    near(x[0], 2.49, .005), near(x[1], -1.35, .005)
    amp = {}
    for t, x in step(P(50, 11, .5), [4., 0.], [0., 0.], 3.2):
        amp[round(t, 4)] = 50 * (x[0] ** 2)
    near(max(v for t, v in amp.items() if 1.45 < t < 1.7), 0, 14)
    w = lambda s: sqrt(100 * s)  # noqa: E731
    for s, r in ((.381966, 1.618), (2.618034, -.618)):
        near((2 - s), r, 1e-3), near((1 - s) * r, 1, 1e-3)
    near(w(.382), 6.18, .005), near(w(2.618), 16.2, .03), near(sqrt(9.8 / .392 + 11), 6), near(sqrt(162.5), 12.7, .05)
    said('physics/15-', '10 rad/s', '12 rad/s', '25 N/m', '12 N/m', '2.49 cm', '-1.35 cm', '1.57 s', '3.14 s', '5.0 rad/s', '6.0 rad/s', '6.18 rad/s', '16.2 rad/s', '12.7 rad/s', '6.28 s', '3.0 cm', '22 N/m')
    # 16
    near(12 / 30 * 1.5, .6), near(wave_speed(lambda x, t: .05 * sin(8 * pi * t - 4 * pi * x), (.1, .03), 1), 2, 1e-3), near(sqrt(64 * 2 / .02), 80), near(100 / (100 * pi), .318, .0005), near(100 / (400 * pi), .0796, .0001), near(sqrt(40 / .025), 40)
    said('physics/16-', '3.0 m', '0.60 m/s', '4.0 Hz', '0.50 m', '2.0 m/s', '80 m/s', '0.318 W/m^2', '0.0796 W/m^2', '1.36 m', '5.0 m/s', '40 m/s', '180°', '0.020 W/m^2')
    # 17: add the waves point by point
    top = lambda A, p: max(A * sin(t / 500) + A * sin(t / 500 - rad(p)) for t in range(3200))  # noqa: E731
    near(top(5, 90), 7.07, .003), near(top(5, 120), 5, .003), near(top(4, 60), 6.93, .003), near(1.25 / (AIR / 680), 2.5), near(1.2 / (AIR / 850), 3), near(528 / 1.2, 440), near(4 * cos(rad(60)) ** 2, 1), near(6 * cos(rad(30)) ** 2, 4.5)
    said('physics/17-', '-2.0 cm', '8.0', '2.5', '7.07 mm', '5.0 mm', '50 Hz', '150 Hz', '30 m/s', '1.0 W/m^2', '3.0', '6.93 cm', '440 Hz', '600 Hz', '4.5 W/m^2')
    # 18
    for f, p, d, v in ((lambda x, t: .02 * sin(3 * x - 12 * t), (.3, .1), 1, 4), (lambda x, t: (x - 5 * t) ** 2, (.3, .1), 1, 5), (lambda x, t: .04 * sin(2 * x) * cos(10 * t), (.3, .05), 1, 5),
                       (lambda x, y, t: .01 * sin(3 * x + 4 * y - 20 * t), (.3, .1, .02), 2, 4), (lambda x, y, z, t: sin(2 * x + 3 * y + 6 * z - 2380 * t / 1000), (.3, .1, .2, .1), 3, .34), (lambda x, t: (x + 2 * t) ** 3, (.3, .1), 1, 2),
                       (lambda x, t: .1 * sin(5 * x - 40 * t), (.3, .1), 1, 8), (lambda x, y, t: .02 * sin(6 * x + 8 * y - 20 * t), (.1, .05, .02), 2, 2)):
        near(wave_speed(f, p, d), v, 2e-3 * v)
    dr = lambda v, a, b, m, n: v / 2 * sqrt((m / a) ** 2 + (n / b) ** 2)  # noqa: E731
    near(dr(24, .3, .4, 1, 1), 50), near(dr(24, .3, .4, 2, 1), 85.4, .05), near(dr(70.71, .5, .5, 1, 1), 100, .01), near(2380 / 2 / pi, 379, .3), near(2 * pi / 5, 1.26, .005)
    said('physics/18-', '4 m/s', '5 m/s', '5 rad/m', '1.26 m', '379 Hz', '50 Hz', '85.4 Hz', '8 m/s', '2 m/s', '100 Hz')
    # 19
    k = 2 * pi / 10
    W = lambda q: sqrt(9.8 * q)  # noqa: E731
    near(W(k) / k, 3.95, .005), near((W(k + 1e-5) - W(k - 1e-5)) / 2e-5, 1.97, .006), near(AIR * .6, 204), near(800 / 306 * 340, 889, .5), near(800 / 374 * 340, 727, .5), near(2 * 30 / 3e8 * 1e10, 2000), near(54 / 11, 4.9, .01)
    said('physics/19-', '5.0 m/s', '4.9 m/s', '4.0 m/s', '3.95 m/s', '1.97 m/s', '204 m', '445 Hz', '889 Hz', '727 Hz', '720 Hz', '2000 Hz', '1200 m', '6 m/s', '12 m/s', '259 Hz', '660 Hz', '450 Hz')
    # 20
    vs = lambda T, g=1.4, M=.029: sqrt(g * 8.31 * T / M)  # noqa: E731
    near(vs(273), 331, .5), near(vs(300), 347, .5), near(273 * (400 / 331) ** 2, 399, .5), near(sqrt(2.2e6), 1480, 5), near(sqrt(2e11 / 7850), 5050, 5), near(1020 / 5050, .2, .003), near(10 * math.log10(2e7), 73, .02), near(vs(293, 1.667, .004), 1007, .5), near(sqrt(7e10 / 2800), 5000)
    said('physics/20-', '331 m/s', '347 m/s', '399 K', '1480 m/s', '5050 m/s', '2.80', '70 dB', '73 dB', '680 Hz', '1360', '340 Hz', '1020', '1007 m/s', '5000 m/s', '60 dB', '500 Hz', '1500', '0.85 m')


# ------------------------------------------------------------------ small parts
def hspring(s, x1, x2, y, n=8, c=INK, w=9, width=2):
    """A spring that lies on its side."""
    d = (x2 - x1 - 16) / (2 * n)
    s.rope((x1, y), (x1 + 8, y), *[(x1 + 8 + d * (i + .5), y + (w if i % 2 else -w)) for i in range(2 * n)], (x2 - 8, y), (x2, y), color=c, w=width)


def curve(s, f, x1, x2, c=BLUE, w=2.8, dash=None, n=240):
    s.path('M ' + ' L '.join(f'{x1 + (x2 - x1) * i / n:.1f} {f(x1 + (x2 - x1) * i / n):.1f}' for i in range(n + 1)), c, w, dash=dash)


def speaker(s, x, y, k=1.0, c='#475569'):
    s.rect(x - 14 * k, y - 11 * k, 14 * k, 22 * k, c, INK, 1.6), s.poly([(x, y - 11 * k), (x + 18 * k, y - 26 * k), (x + 18 * k, y + 26 * k), (x, y + 11 * k)], c)


def ear(s, x, y, c='#8d5524'):
    s.circle(x, y, 15, c, INK), s.path(f'M {x - 6} {y - 4} Q {x} {y - 11} {x + 6} {y - 4} Q {x + 7} {y + 3} {x} {y + 6}', '#ffffff', 2)


def rings(s, x, y, lam, n, c=BLUE, r0=0, w=1.8):
    for i in range(1, n + 1):
        s.add(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r0 + lam * i:.1f}" fill="none" stroke="{c}" stroke-width="{w}"/>')


def graph(n, title, box, xr, yr, curves, xlab, ylab, xt=(), yt=(), W=620, H=270, dots=(), extra=None):
    """One graph with several curves: (function, colour, from, to)."""
    s = S(W, H, title)
    p = Plot(s, box, xr, yr, xt, yt, xlab)
    for f, c, *r in curves:
        p.curve(f, *(r[:2] or (None, None)), c, 2.8)
    for d in dots:
        p.dot(*d[:2], d[2], d[3], *(d[4:] or (9, -8)))
    s.t(box[0], box[1] - 10, ylab, GREY, 13)
    if extra:
        extra(s, p)
    out(s, n)


def car(s, x, y, c='#ef4444', k=1.0):
    s.poly([(x - 40 * k, y - 14 * k), (x - 26 * k, y - 34 * k), (x + 14 * k, y - 34 * k), (x + 30 * k, y - 14 * k)], '#bfdbfe'), s.rect(x - 50 * k, y - 16 * k, 100 * k, 18 * k, c, INK, 1.6), s.circle(x - 28 * k, y + 4 * k, 9 * k, '#1f2937', INK), s.circle(x + 28 * k, y + 4 * k, 9 * k, '#1f2937', INK)


# ------------------------------------------------------------------ 14 damping
def damping():
    env = lambda A, g: (lambda t: A * exp(-g * t))  # noqa: E731
    neg = lambda f: (lambda t: -f(t))  # noqa: E731
    e = env(1, .35)
    graph('dam-decay', 'A swing that dies away', (50, 30, 480, 190), (0, 10), (-1.1, 1.1), ((lambda t: e(t) * cos(4 * t), BLUE), (e, ORANGE), (neg(e), ORANGE)), 'time', 'x', extra=lambda s, p: s.t(p.P(3.2, 0)[0], p.P(0, .62)[1], 'the amplitude shrinks', ORANGE, 14, 'start'))
    s = S(620, 200, 'Spring and drag')
    s.wall(30, 50, 150), hspring(s, 30, 200, 100), s.block(235, 100, 70, 56, 'm'), s.line(270, 100, 350, 100, INK, 5), s.rect(330, 60, 200, 80, '#fef3c7', INK, 2.4), s.line(380, 72, 380, 128, INK, 6), s.line(350, 100, 380, 100, INK, 5), s.t(465, 106, 'oil', ORANGE), s.arr(225, 58, 180, 80, '−kx', RED), s.arr(400, 44, 180, 70, None, ORANGE), s.t(414, 49, '−bv', ORANGE, 14, 'start'), s.arr(235, 156, 0, 60, 'v', GREEN), out(s, 'dam-forces')
    s = S(700, 210, 'Small and big damping')
    for x, g, t, c in ((40, .15, 'small γ: takes long', BLUE), (380, .8, 'big γ: dies at once', RED)):
        p = Plot(s, (x, 30, 280, 150), (0, 10), (-1.1, 1.1), xlab=' ')
        p.curve(lambda u: exp(-g * u) * cos(4 * u), color=c), s.t(x + 150, 20, t, c)
    out(s, 'dam-gamma')
    e = env(8, .5)
    graph('dam-ex1', 'From 8.0 cm down', (60, 30, 470, 190), (0, 5), (-9, 9), ((lambda t: e(t) * cos(9 * t), '#93c5fd'), (e, BLUE)), 'time in s', 'A in cm', range(1, 6), (4, 8), dots=((log(2) / .5, 4, '4.0 cm at 1.39 s', RED, 9, -14), (2, 8 / math.e, '2.94 cm at 2.0 s', GREEN, 12, 2)))
    s = S(700, 250, 'Five swings')
    for j, (t, c, q) in enumerate((('amplitude', BLUE, 1), ('energy', RED, 2))):
        for i in range(6):
            h = 150 * .9 ** (i * q)
            s.rect(40 + 340 * j + 48 * i, 200 - h, 36, h, c), s.t(58 + 340 * j + 48 * i, 194 - h, f'{100 * .9 ** (i * q):.0f}%', c, 12), s.t(58 + 340 * j + 48 * i, 218, str(i), GREY, 13)
        s.t(180 + 340 * j, 240, f'{t} after each swing', c)
    out(s, 'dam-ex2')
    w0 = 2
    lt = lambda t: exp(-.3 * t) * (cos(1.977 * t) + .3 / 1.977 * sin(1.977 * t))  # noqa: E731
    cr = lambda t: (1 + w0 * t) * exp(-w0 * t)  # noqa: E731
    q = sqrt(36 - 4)
    hv = lambda t: ((6 + q) * exp(-(6 - q) * t) - (6 - q) * exp(-(6 + q) * t)) / (2 * q)  # noqa: E731
    graph('dam-kinds', 'Three kinds of damping', (50, 30, 480, 200), (0, 9), (-.8, 1.1), ((lt, BLUE), (cr, GREEN), (hv, RED)), 'time', 'x', H=280, extra=lambda s, p: (s.t(*p.P(4.7, .55), 'heavy', RED, 14, 'start'), s.t(*p.P(2.9, .08), 'critical', GREEN, 14, 'start'), s.t(*p.P(2.1, -.66), 'light', BLUE, 14, 'start')))
    f = lambda t: exp(-3 * t) * (cos(4 * t) + .75 * sin(4 * t))  # noqa: E731
    graph('dam-ex3', 'A swing in oil', (60, 30, 470, 190), (0, 2.4), (-.25, 1.1), ((f, BLUE),), 'time in s', 'x', (.5, 1, 1.5, 2), dots=((pi / 2, f(pi / 2), None, RED),), extra=lambda s, p: (s.dim(*p.P(0, -.18), *p.P(pi / 2, -.18), 'one period: 1.57 s', 14, RED)))
    s = S(720, 260, 'A shock absorber')
    s.rect(50, 30, 140, 22, '#ef4444', INK), s.t(120, 20, '250 kg'), K_spring(s, 90, 52, 170), s.rect(142, 52, 8, 50, '#94a3b8', INK, 1.4), s.rect(134, 96, 24, 74, METAL, INK, 2), s.line(70, 170, 170, 170, INK, 4), s.circle(120, 206, 30, '#1f2937', INK), s.circle(120, 206, 14, METAL, INK), s.line(20, 238, 220, 238, INK, 3), s.t(74, 116, 'k', INK, 15, 'end'), s.t(170, 140, 'b', INK, 15, 'start')
    p = Plot(s, (300, 40, 360, 170), (0, 6), (-1.1, 1.1), xlab='time')
    p.curve(lambda t: exp(-.35 * t) * cos(4 * t), color=RED), p.curve(lambda t: (1 + 4 * t) * exp(-4 * t), color=GREEN), s.t(*p.P(.9, .9), 'critical: calm', GREEN, 14, 'start'), s.t(*p.P(2.4, -.85), 'worn out: bounces', RED, 14, 'start'), out(s, 'dam-ex4')
    R = lambda b: (lambda w: 1 / sqrt((1 - w * w) ** 2 + (b * w) ** 2))  # noqa: E731
    graph('dam-curve', 'Resonance curves', (60, 30, 460, 210), (0, 2.2), (0, 8), ((R(.13), BLUE), (R(.3), GREEN), (R(.8), RED)), 'driving frequency', 'amplitude', H=290, extra=lambda s, p: (p.seg(1, 0, 1, 7.7), s.t(*p.P(1.12, 6.8), 'little damping', BLUE, 14, 'start'), s.t(*p.P(1.16, 2.8), 'more', GREEN, 14, 'start'), s.t(*p.P(1.45, 1.35), 'a lot', RED, 14, 'start'), s.t(p.P(1, 0)[0], p.P(0, 0)[1] + 20, 'natural', GREY, 13)))
    f = lambda w: 4 / sqrt((400 - w * w) ** 2 + w * w)  # noqa: E731
    graph('dam-ex5', 'The same force at every frequency', (60, 30, 460, 210), (0, 40), (0, .22), ((f, BLUE),), 'driver in rad/s', 'A in m', (10, 20, 30, 40), (.1, .2), H=300, dots=((20, .2, '0.20 m', RED), (10, f(10), '0.013 m', GREEN, 0, -12)))
    s = S(700, 230, 'Enemy and friend')
    s.path('M 30 150 Q 105 200 180 150 Q 255 100 330 150', INK, 9), s.path('M 30 150 Q 105 100 180 150 Q 255 200 330 150', GREY, 2, dash='6 5')
    for i in range(4):
        person(s, 60 + 34 * i, [168, 176, 172, 160][i], .62, '#4d7c0f')
    s.t(180, 215, 'left, right: in step'), s.rect(420, 60, 230, 110, '#fef3c7', INK, 2.4), s.line(440, 100, 630, 100, INK, 2)
    for i in range(11):
        s.line(440 + 19 * i, 92, 440 + 19 * i, 108, INK, 1.4)
    s.line(554, 78, 554, 122, RED, 3.4), s.circle(470, 145, 12, '#475569', INK), s.circle(600, 145, 12, '#475569', INK), s.t(536, 215, 'the dial picks one station'), out(s, 'dam-uses')
    P = [(t, x[0]) for t, x in step(lambda x, v, t: [-49 * x[0] - .9 * v[0] + 24 * cos(9 * t)], [0.], [0.], 14, 1e-3)]
    s = S(660, 240, 'Transient, then steady')
    p = Plot(s, (50, 30, 540, 170), (0, 14), (-1.6, 1.6), xlab='time')
    s.rect(p.P(0, 0)[0], 30, p.P(5.6, 0)[0] - 50, 170, '#fee2e2', opacity=.6), s.path('M ' + ' L '.join('%.1f %.1f' % p.P(*q) for q in P[::20]), BLUE, 2.4), s.t(p.P(2.8, 0)[0], 20, 'transient', RED), s.t(p.P(9.8, 0)[0], 20, 'steady state', GREEN), out(s, 'dam-transient')
    graph('dam-ex6', 'The transient dies', (60, 30, 460, 190), (0, 11), (0, 105), ((lambda t: 100 * exp(-t / 2), RED),), 'time in s', 'left in %', (2, 4, 6, 8, 10), (50, 100), dots=((2, 100 / math.e, '37% after 2.0 s', BLUE), (10, 100 * exp(-5), 'under 1%', GREEN, -10, -14)))


def K_spring(s, x, y1, y2, c=INK, n=7, w=12):
    d = (y2 - y1 - 16) / (2 * n)
    s.rope((x, y1), (x, y1 + 8), *[(x + (w if i % 2 else -w), y1 + 8 + d * (i + .5)) for i in range(2 * n)], (x, y2 - 8), (x, y2), color=c, w=2)


# ------------------------------------------------------------------ 15 coupled
def blocks(s, y, x1=0, x2=0, lab=('k', 'k_c', 'k'), m='m', W=600, a=None, c=(BLUE, GREEN)):
    """Two blocks between two walls, moved x1 and x2 from rest. a draws an arrow above each."""
    L, R, p, q = 30, W - 30, W * .36 + x1, W * .64 + x2
    s.wall(L, y - 45, y + 35), s.wall(R, y - 45, y + 35, False), s.ground(L, R, y + 26, 1.6)
    hspring(s, L, p - 28, y), hspring(s, p + 28, q - 28, y, 7, ORANGE), hspring(s, q + 28, R, y)
    for x, col, n in ((p, '#bfdbfe', '1'), (q, '#bbf7d0', '2')):
        s.rect(x - 28, y - 25, 56, 50, col, INK, 2), s.t(x, y + 5, m if m != 'n' else n)
    for x, t, col in (((L + p - 28) / 2, lab[0], INK), ((p + q) / 2, lab[1], ORANGE), ((q + 28 + R) / 2, lab[2], INK)):
        s.t(x, y - 18, t, col, 14)
    for x, v, col in ((p, (a or (0, 0))[0], c[0]), (q, (a or (0, 0))[1], c[1])):
        if v:
            arrow(s, x, y - 40, x + v, y - 40, RED, 3)
    return p, q


def coupled():
    s = S(720, 230, 'Two bottles on one string')
    for x0, (a, b) in ((20, (24, 0)), (380, (0, 24))):
        for x in (x0 + 10, x0 + 290):
            s.rect(x - 6, 30, 12, 170, WOOD, INK, 1.6)
        s.path(f'M {x0 + 10} 40 Q {x0 + 150} 62 {x0 + 290} 40', INK, 2)
        for x, d in ((x0 + 95, a), (x0 + 205, b)):
            for v, o in ((-d, .35), (d, 1)) if d else ((0, 1),):
                q, r = at(x, 52, 270 + v, 80)
                s.line(x, 52, q, r, INK if o == 1 else GREY, 1.8), s.rect(q - 9, r, 18, 34, '#86efac' if o == 1 else '#dcfce7', INK if o == 1 else GREY, 1.6), s.rect(q - 4, r - 9, 8, 10, '#86efac' if o == 1 else '#dcfce7', INK if o == 1 else GREY, 1.4)
    s.t(170, 218, 'at first'), s.t(530, 218, 'some seconds later'), out(s, 'cou-bottles')
    s = S(620, 170, 'The model')
    p, q = blocks(s, 80)
    for x, t in ((p, 'x₁'), (q, 'x₂')):
        s.line(x, 112, x, 140, GREY, 1.4), s.arr(x, 132, 0, 44, t, RED)
    out(s, 'cou-model')
    s = S(620, 180, 'The forces')
    p, q = blocks(s, 80, 14, 40, a=None)
    s.arr(p - 34, 130, 180, 70, 'k x₁', BLUE), s.arr(p + 34, 130, 0, 46, None, ORANGE), s.t(p + 56, 156, 'k_c(x₂ − x₁)', ORANGE), s.arr(q - 34, 130, 180, 46, None, ORANGE), s.arr(q + 6, 130, 180, 32, None, BLUE), s.t(q + 14, 135, 'k x₂', BLUE, 14, 'start'), out(s, 'cou-forces')
    s = S(620, 300, 'Two modes')
    blocks(s, 80, 26, 26, a=(46, 46)), blocks(s, 215, -26, 26, a=(-46, 46)), s.t(310, 140, 'mode 1: together, the middle spring sleeps', GREY), s.t(310, 275, 'mode 2: against each other', GREY), out(s, 'cou-modes')
    s = S(640, 330, 'The two modes in time')
    for y, w, t in ((30, 10, 'together: 10 rad/s'), (185, 12, 'against: 12 rad/s')):
        p = Plot(s, (40, y, 460, 115), (0, 2), (-1.15, 1.15), (.5, 1, 1.5, 2) if y > 100 else (), (), ' ')
        p.curve(lambda u: cos(w * u), color=BLUE), p.curve((lambda u: .94 * cos(w * u)) if w == 10 else (lambda u: -cos(w * u)), color=GREEN), s.t(270, y - 10, t)
    s.t(520, 60, 'block 1', BLUE, 14, 'start'), s.t(520, 82, 'block 2', GREEN, 14, 'start'), s.t(500, 326, 'time in s', GREY, 13, 'end'), out(s, 'cou-ex1')
    s = S(620, 130, 'The springs found')
    blocks(s, 70, lab=('25 N/m', '12 N/m', '25 N/m'), m='1 kg'), out(s, 'cou-ex2')
    s = S(660, 200, 'A mix of two modes')
    for x, a, b, t in ((30, 4, 0, 'the start'), (250, 2, 2, 'together'), (470, 2, -2, 'against')):
        s.line(x, 110, x + 150, 110, INK, 1.6)
        for i, (v, c) in enumerate(((a, BLUE), (b, GREEN))):
            q = x + 40 + 70 * i
            s.rect(q - 18, 110 - max(v, 0) * 20, 36, max(abs(v) * 20, 1), c), s.t(q, 110 - v * 20 - 8 if v >= 0 else 110 - v * 20 + 18, f'{v:g} cm'.replace('-', '−'), c)
        s.t(x + 75, 186, t)
    s.t(215, 116, '=', INK, 24), s.t(435, 116, '+', INK, 24), out(s, 'cou-mix')
    f1, f2 = lambda t: 2 * cos(10 * t) + 2 * cos(12 * t), lambda t: 2 * cos(10 * t) - 2 * cos(12 * t)
    s = S(640, 210, 'After half a second')
    p, q = blocks(s, 80, f1(.5) * 14, f2(.5) * 14)
    for x0, x, t, c in ((216, p, '+2.49 cm', BLUE), (384, q, '−1.35 cm', GREEN)):
        s.line(x0, 40, x0, 136, GREY, 1.6, '5 4'), arrow(s, x0, 130, x, 130, RED, 3), s.t(x0, 160, t, c)
    out(s, 'cou-ex3')
    s = S(660, 330, 'The swing goes over')
    for y, f, c, t in ((20, f1, BLUE, 'x₁'), (170, f2, GREEN, 'x₂')):
        p = Plot(s, (50, y, 520, 120), (0, 6.6), (-4.3, 4.3), (pi / 2, pi, 3 * pi / 2, 2 * pi) and [(round(v * pi / 2, 4), f'{v * pi / 2:.2f}') for v in range(1, 5)] if y > 100 else (), (4,), ' ')
        p.curve(f, color=c, width=2.2), s.t(22, y + 65, t, c, 16)
    s.t(570, 322, 'time in s', GREY, 13, 'end'), out(s, 'cou-beats')
    graph('cou-ex4', 'Who has the energy?', (50, 30, 480, 170), (0, 3.6), (0, 1.1), ((lambda t: cos(t) ** 2, BLUE), (lambda t: sin(t) ** 2, GREEN)), 'time in s', 'energy', ((1.571, '1.57'), (3.142, '3.14')), H=260, extra=lambda s, p: (s.t(*p.P(.1, 1.03), 'block 1', BLUE, 14, 'start'), s.t(*p.P(1.57, 1.05), 'block 2', GREEN)))
    s = S(480, 230, 'Two pendulums')
    s.ground(60, 420, 20), s.line(160, 20, 160, 150, INK, 2), s.line(320, 20, 320, 150, INK, 2), hspring(s, 178, 302, 168, 7, ORANGE), s.ball(160, 168, 18, '', '#bfdbfe'), s.ball(320, 168, 18, '', '#bbf7d0'), s.dim(130, 20, 130, 168, '0.392 m', 10), s.t(240, 146, '2.2 N/m', ORANGE), s.t(160, 212, '0.40 kg'), s.t(320, 212, '0.40 kg'), out(s, 'cou-ex5')
    for n, L in (('cou-chain', (('', ''), ('', ''))), ('cou-ex6', (('1', '1.62'), ('1', '−0.62')))):
        s = S(620, 300, 'One block under another')
        for x, (a, b), t in ((130, (30, 48.6), 'slow: 6.18 rad/s' if L[0][0] else 'slow: together'), (420, (40, -24.8), 'fast: 16.2 rad/s' if L[0][0] else 'fast: against')):
            s.line(x - 50, 20, x + 50, 20, INK, 4), K_spring(s, x, 20, 90), s.rect(x - 28, 90, 56, 40, '#bfdbfe', INK, 2), K_spring(s, x, 130, 200, ORANGE), s.rect(x - 28, 200, 56, 40, '#bbf7d0', INK, 2)
            for y, v, q in ((110, a, L[0 if x < 200 else 1][0]), (220, b, L[0 if x < 200 else 1][1])):
                s.arr(x + 50, y - v / 2, -90 if v > 0 else 90, abs(v), None, RED)
                if q:
                    s.t(x + 66, y + 5, q, RED, 15, 'start')
            s.t(x, 278, t)
        out(s, n)


# ------------------------------------------------------------------ 16 waves
def waves():
    s = S(640, 200, 'The wave at the stadium')
    for i in range(12):
        u = exp(-((i - 5) / 1.6) ** 2)
        person(s, 40 + 48 * i, 168 - 42 * u, .72, [BLUE, GREEN, ORANGE][i % 3], i)
        s.rect(24 + 48 * i, 168 - 42 * u if u > .05 else 160, 32, 184 - (168 - 42 * u if u > .05 else 160), WOOD, INK, 1.4)
    s.arr(300, 30, 0, 110, 'the wave', RED), out(s, 'wav-stadium')
    s = S(640, 270, 'Two kinds of wave')
    curve(s, lambda x: 60 - 32 * sin((x - 40) / 28), 40, 520, BLUE, 4), s.arr(530, 60, 0, 60, None, GREEN), s.arr(84, 24, 90, 20, None, RED), s.arr(84, 30, -90, 24, None, RED), s.t(280, 122, 'transverse: shakes across', INK)
    x, xs = 40, []
    while x < 520:
        xs.append(x)
        x += 9 - 6 * cos((x - 40) / 80 * pi)
    for x in xs:
        s.line(x, 160, x, 210, BLUE, 2)
    s.arr(530, 185, 0, 60, None, GREEN), s.arr(270, 226, 0, 26, None, RED), s.arr(262, 226, 180, 26, None, RED), s.t(200, 150, 'compression', GREY, 13), s.t(280, 150, 'rarefaction', GREY, 13), s.t(280, 260, 'longitudinal: shakes along', INK), out(s, 'wav-kinds')
    s = S(520, 250, 'A bell without air')
    s.path('M 90 200 L 90 90 Q 90 20 170 20 Q 250 20 250 90 L 250 200 Z', INK, 2.4, '#f8fafc'), s.rect(70, 200, 200, 18, METAL, INK, 2), s.line(170, 22, 170, 80, INK, 2), s.path('M 140 130 Q 146 80 170 80 Q 194 80 200 130 Z', INK, 2, '#fbbf24'), s.circle(170, 138, 7, '#92400e', INK), s.t(170, 180, 'no air', GREY), s.arr(262, 80, 0, 90, 'light gets out', GREEN), s.line(262, 140, 300, 140, RED, 3), s.t(312, 145, 'sound does not', RED, 14, 'start'), out(s, 'wav-medium')
    s = S(640, 260, 'The words of a wave')
    p = Plot(s, (40, 40, 520, 160), (0, 2.6), (-1.3, 1.3), xlab='x')
    p.curve(lambda x: sin(2 * pi * x)), s.dim(*p.P(.25, 1.15), *p.P(1.25, 1.15), 'wavelength λ', -14, RED), s.dim(*p.P(2.25, 0), *p.P(2.25, 1), 'A', -10, GREEN), s.dim(*p.P(2.25, 0), *p.P(2.25, 1), '', -10, GREEN), s.t(p.P(1.25, 0)[0] + 42, p.P(0, 1)[1] + 4, 'crest', INK, 13, 'start'), s.t(p.P(1.75, 0)[0], p.P(0, -1)[1] + 20, 'trough', INK, 13), out(s, 'wav-words')
    s = S(640, 250, 'One period later')
    for y, d, t in ((60, 0, 'now'), (170, 120, 'one period later')):
        curve(s, lambda x: y - 30 * sin((x - 40) / 120 * 2 * pi), 40, 560, BLUE), s.circle(70 + d, y - 30, 7, RED), s.t(576, y + 5, t, GREY, 14, 'start')
    s.line(70, 34, 70, 214, GREY, 1.4, '5 4'), s.line(190, 144, 190, 214, GREY, 1.4, '5 4'), s.dim(70, 212, 190, 212, 'λ', 14, RED), out(s, 'wav-speed')
    s = S(600, 240, 'A radio mast')
    s.rope((60, 210), (90, 40), (120, 210), w=3), s.line(70, 150, 110, 150, INK, 2), s.line(80, 100, 100, 100, INK, 2), curve(s, lambda x: 90 - 34 * sin((x - 110) / 110 * 2 * pi), 110, 500), s.dim(137.5, 40, 247.5, 40, '3.0 m', -14, RED), s.arr(506, 90, 0, 40, None, GREEN), s.t(320, 170, '100 MHz'), s.line(30, 212, 520, 212, INK, 2.4), out(s, 'wav-ex1')
    s = S(600, 200, 'A canoe on waves')
    curve(s, lambda x: 120 - 18 * sin((x - 30) / 150 * 2 * pi), 30, 560, BLUE, 3.4), s.path('M 170 88 Q 220 128 270 88 L 262 88 Q 220 100 178 88 Z', INK, 2, '#92400e'), person(s, 220, 104, .6), s.dim(67.5, 166, 217.5, 166, '1.5 m', 16, RED), s.line(217.5, 140, 217.5, 166, GREY, 1.2, '4 4'), s.line(67.5, 104, 67.5, 166, GREY, 1.2, '4 4'), s.arr(420, 60, 0, 70, '0.60 m/s', GREEN), out(s, 'wav-ex2')
    s = S(720, 240, 'In space and in time')
    for x, t, l, d in ((40, 'at one moment', 'x', 'λ'), (400, 'at one place', 't', 'T')):
        p = Plot(s, (x, 50, 270, 130), (0, 2.2), (-1.2, 1.2), xlab=l)
        p.curve(lambda u: sin(2 * pi * u), color=BLUE if l == 'x' else GREEN), s.dim(*p.P(.25, 1.25), *p.P(1.25, 1.25), d, -12, RED), s.t(x + 135, 215, t)
    out(s, 'wav-eq')
    s = S(640, 230, 'The wave of the example')
    p = Plot(s, (60, 40, 480, 140), (0, 1.2), (-.06, .06), (.5, 1), (.05,), 'x in m')
    p.curve(lambda x: .05 * sin(-4 * pi * x), color=BLUE), p.curve(lambda x: .05 * sin(8 * pi * .03 - 4 * pi * x), color=ORANGE), s.t(200, 24, 't = 0', BLUE), s.t(330, 24, '0.03 s later', ORANGE), out(s, 'wav-ex3')
    for n, pts in (('wav-phase', ((.25, BLUE, 'A'), (1.25, BLUE, 'B'), (1.75, RED, 'C'))), ('wav-ex4', ((.25, RED, None), (.5, BLUE, None)))):
        s = S(640, 230, 'Phase')
        p = Plot(s, (40, 40, 520, 140), (0, 2.6), (-1.2, 1.2), xlab='x')
        p.curve(lambda x: sin(2 * pi * x), color='#93c5fd')
        for x, c, t in pts:
            q = p.P(x, sin(2 * pi * x))
            s.circle(*q, 8, c, INK)
            if t:
                s.t(q[0] + 16, q[1] - 6 if q[1] < 110 else q[1] + 14, t, c, 15)
        if n == 'wav-phase':
            s.t(300, 216, 'A and B: in phase.  B and C: out of phase.', GREY)
        else:
            s.dim(*p.P(.25, -1.05), *p.P(.5, -1.05), '0.15 m', 14, RED), s.dim(*p.P(1.25, 1.12), *p.P(2.25, 1.12), '0.60 m', -12)
        out(s, n)
    s = S(560, 150, 'A tight string')
    s.line(120, 70, 420, 70, INK, 4), s.arr(116, 70, 180, 70, 'T', RED), s.arr(424, 70, 0, 70, 'T', RED), s.rect(230, 60, 80, 20, '#fbbf24', INK, 1.8), s.dim(230, 96, 310, 96, '1 m of it: μ kg', 16), out(s, 'wav-string')
    s = S(560, 150, 'A pulse')
    curve(s, lambda x: 90 - 44 * exp(-((x - 190) / 18) ** 2), 50, 450, INK, 3.4), s.arr(216, 60, 0, 60, '80 m/s', RED), s.arr(454, 90, 0, 50, '64 N', GREEN), s.dim(50, 116, 450, 116, '2.0 m', 16), out(s, 'wav-ex5')
    s = S(560, 260, 'Spreading out')
    o = (40, 130)
    s.circle(*o, 9, '#fbbf24', INK)
    for y1, y2 in ((-34, -34), (34, 34)):
        s.line(o[0], o[1], 460, 130 + 3.09 * y1, GREY, 1.4)
    s.rect(236, 98, 20, 64, '#fca5a5', INK, 1.8), s.rect(440, 25, 20, 210, '#fecaca', INK, 1.8), s.line(440, 130, 460, 130, INK, 1.6), s.line(450, 25, 450, 235, INK, 1.6), s.t(236, 54, 'r: 1 square', INK, 14, 'end'), s.t(490, 135, '2r: 4 squares', INK, 14, 'start'), out(s, 'wav-sphere')
    rows('wav-ex6', 'Twice as far, a quarter', [('5.0 m away', .318, RED, '0.318 W/m²'), ('10 m away', .0796, BLUE, '0.0796 W/m²')])


# ------------------------------------------------------------------ 17 superposition
def superpose():
    s = S(640, 330, 'Two pulses')
    b = lambda c, h: (lambda x: h * exp(-((x - c) / 24) ** 2))  # noqa: E731
    for y, c1, c2, t in ((70, 150, 450, 'before'), (180, 300, 300, 'they add'), (290, 450, 150, 'after')):
        f, g = b(c1, 34), b(c2, 24)
        curve(s, lambda x: y - f(x) - g(x), 40, 560, BLUE, 3.4), s.t(576, y, t, GREY, 14, 'start')
        if c1 != c2:
            s.arr(c1 + 34, y - 26, 0, 40, None, RED), s.arr(c2 - 34, y - 18, 180, 40, None, GREEN)
    out(s, 'sup-pulses')
    s = S(420, 260, 'Add with the sign')
    s.line(30, 120, 390, 120, INK, 1.8)
    for x, v, c, t in ((90, 3, BLUE, '+3.0'), (200, -5, RED, '−5.0'), (310, -2, GREEN, '−2.0 cm')):
        s.arr(x, 120, 90 if v > 0 else -90, abs(v) * 22, t, c, w=5)
    out(s, 'sup-ex1')
    s = S(720, 290, 'Constructive and destructive')
    for x0, sg, t in ((30, 1, 'crest on crest'), (390, -1, 'crest on trough')):
        for y, A, c in ((40, 18, BLUE), (100, 18 * sg, GREEN)):
            curve(s, lambda x: y - A * sin((x - x0) / 45 * pi), x0, x0 + 270, c, 2.6)
        s.t(x0 - 12, 77, '+', INK, 20), curve(s, lambda x: 195 - 18 * (1 + sg) * sin((x - x0) / 45 * pi), x0, x0 + 270, RED, 3.6), s.t(x0 + 135, 266, t + (': big' if sg > 0 else ': nothing'))
    out(s, 'sup-inter')
    s = S(640, 340, 'Two sources')
    a, b_ = (70, 125), (70, 215)
    for q, c in ((a, '#60a5fa'), (b_, '#34d399')):
        for i in range(1, 15):
            run = [p for p in (at(*q, u / 2, 30 * i) for u in range(-180, 181)) if p[0] <= 490 and 10 <= p[1] <= 330]
            cut = [0] + [j for j in range(1, len(run)) if math.dist(run[j - 1], run[j]) > .6 * i] + [len(run)]
            for j, k in zip(cut, cut[1:]):
                if k - j > 1:
                    s.path('M ' + ' L '.join(f'{x:.1f} {y:.1f}' for x, y in run[j:k]), c, 1.6)
    for m, c in ((0, RED), (1, RED), (-1, RED), (.5, GREY), (-.5, GREY)):
        pts = []
        for i in range(0, 421, 6):
            x = 70 + i
            lo, hi = -200., 520.
            g = lambda y: math.dist((x, y), a) - math.dist((x, y), b_) - 30 * m  # noqa: E731
            for _ in range(50):
                mid = (lo + hi) / 2
                lo, hi = (mid, hi) if g(mid) < 0 else (lo, mid)
            if 12 < lo < 328:
                pts.append((x, lo))
        s.path('M ' + ' L '.join(f'{x:.1f} {y:.1f}' for x, y in pts), c, 3, dash=None if c == RED else '6 5')
        s.t(pts[-1][0] + 10, pts[-1][1] + 5, {0: '0: loud', 1: 'λ: loud', -1: 'λ: loud', .5: '½λ: quiet', -.5: '½λ: quiet'}[m], c, 14, 'start') if pts[-1][0] > 480 else None
    s.circle(*a, 7, INK), s.circle(*b_, 7, INK), out(s, 'sup-path')
    s = S(620, 280, 'A quiet seat')
    speaker(s, 60, 60), speaker(s, 60, 220), s.line(82, 60, 460, 60, BLUE, 2.4), s.line(82, 220, 460, 60, RED, 2.4), person(s, 484, 128, .9), s.t(270, 46, '4.00 m', BLUE), s.t(300, 172, '5.25 m', RED), s.t(484, 156, 'crest on trough', GREY), out(s, 'sup-ex2')
    graph('sup-phase', 'In step, partly, and out of step', (60, 30, 460, 180), (0, 180), (0, 2.2), ((lambda d: 2 * cos(rad(d / 2)), BLUE),), 'phase difference in degrees', 'amplitude', (90, 180), (1, 2), H=280, dots=((0, 2, '2A', RED, 10, -8), (90, sqrt(2), '1.41A', GREEN), (180, 0, '0', RED, -4, -12)))
    graph('sup-ex3', '120 degrees apart', (60, 40, 460, 180), (0, 720), (-6, 6), ((lambda t: 5 * sin(rad(t)), BLUE), (lambda t: 5 * sin(rad(t - 120)), GREEN), (lambda t: 5 * sin(rad(t)) + 5 * sin(rad(t - 120)), RED)), 'phase in degrees', 'mm', (360, 720), (5,), H=280, extra=lambda s, p: s.t(300, 20, 'blue + green = red: 5.0 mm', RED))
    s = S(640, 200, 'A standing wave')
    for k, c, w, d in ((1, BLUE, 3.2, None), (-1, BLUE, 1.6, '6 5'), (.5, '#93c5fd', 1.4, None), (-.5, '#93c5fd', 1.4, None)):
        curve(s, lambda x: 90 - 44 * k * sin((x - 50) / 160 * pi), 50, 530, c, w, d)
    for i in range(4):
        s.circle(50 + 160 * i, 90, 7, RED), s.t(50 + 160 * i, 160, 'node', RED, 13)
    for i in range(3):
        s.t(130 + 160 * i, 34, 'antinode', GREEN, 13)
    s.dim(210, 176, 370, 176, '½ λ', 16), out(s, 'sup-standing')

    def modes(n, labs):
        s = S(600, 90 * len(labs) + 20, 'Modes of a string')
        for i, (m, t) in enumerate(labs):
            y = 50 + 90 * i
            for sg, d in ((1, None), (-1, '6 5')):
                curve(s, lambda x: y - 30 * sg * sin((x - 50) / 360 * m * pi), 50, 410, BLUE, 3 if sg > 0 else 1.6, d)
            for j in range(m + 1):
                s.circle(50 + 360 * j / m, y, 6, RED)
            s.t(432, y + 5, t, INK, 14, 'start')
        out(s, n)
    modes('sup-harmonics', ((1, 'f₁: L = ½λ'), (2, '2f₁: L = λ'), (3, '3f₁: L = 1½λ'))), modes('sup-ex4', ((1, '50 Hz'), (3, '150 Hz')))
    s = S(640, 190, 'From node to node')
    for sg, d in ((1, None), (-1, '6 5')):
        curve(s, lambda x: 80 - 36 * sg * sin((x - 50) / 120 * pi), 50, 530, BLUE, 3 if sg > 0 else 1.6, d)
    s.dim(50, 132, 170, 132, '0.30 m', 16, RED), s.dim(170, 132, 410, 132, 'λ = 0.60 m', 16, GREEN), out(s, 'sup-ex5')
    s = S(700, 250, 'Through a gap')
    for x0, g, t in ((20, 110, 'wide gap'), (380, 22, 'narrow gap')):
        for i in range(5):
            s.line(x0 + 10 + 22 * i, 20, x0 + 10 + 22 * i, 200, BLUE, 2)
        s.rect(x0 + 116, 14, 10, 96 - g / 2, INK), s.rect(x0 + 116, 110 + g / 2, 10, 96 - g / 2, INK)
        for i in range(1, 7):
            r = 22 * i
            if g > 60:
                s.path(f'M {x0 + 126 + r * .8:.1f} {110 - g / 2 - r * .45:.1f} Q {x0 + 126 + r:.1f} {110 - g / 2:.1f} {x0 + 126 + r:.1f} {110 - g / 2 + 12:.1f} L {x0 + 126 + r:.1f} {110 + g / 2 - 12:.1f} Q {x0 + 126 + r:.1f} {110 + g / 2:.1f} {x0 + 126 + r * .8:.1f} {110 + g / 2 + r * .45:.1f}', BLUE, 2)
            else:
                p = [at(x0 + 126, 110, a, r) for a in range(-86, 87, 4)]
                p = [q for q in p if 14 < q[1] < 206]
                s.path('M ' + ' L '.join(f'{a:.1f} {b:.1f}' for a, b in p), BLUE, 2)
        s.t(x0 + 140, 236, t)
    out(s, 'sup-diff')
    s = S(660, 200, 'A rope through two slots')
    curve(s, lambda x: 90 - 34 * sin((x - 30) / 30 * pi), 30, 386, BLUE, 3.4), s.line(414, 90, 580, 90, BLUE, 3.4)
    for x, v in ((210, 1), (400, 0)):
        s.rect(x - 14, 20, 28, 140, '#fde68a', INK, 1.8, opacity=.85)
        s.rect(x - 3, 34, 6, 112, INK) if v else s.rect(x - 11, 87, 22, 6, INK)
    curve(s, lambda x: 90 - 34 * sin((x - 30) / 30 * pi), 196, 224, BLUE, 3.4), s.t(210, 184, 'upright slot: goes through'), s.t(440, 184, 'level slot: stops', RED), out(s, 'sup-polar')
    s = S(660, 220, 'Two polaroids')
    for x, a in ((180, 90), (400, 30)):
        s.circle(x, 90, 52, '#e2e8f0', INK)
        for k in (-30, -15, 0, 15, 30):
            c = sqrt(50 ** 2 - k * k)
            nx, ny = at(x, 90, a + 90, k)
            s.line(*at(nx, ny, a, c), *at(nx, ny, a + 180, c), GREY, 1.6)
    for x, w, t in ((20, 9, '8.0'), (240, 5, '4.0'), (460, 2, '1.0 W/m²')):
        s.arr(x, 90, 0, 100, None, ORANGE, w=w), s.t(x + 48, 64, t, ORANGE, 16)
    s.t(180, 172, 'first'), s.t(400, 172, 'turned by 60°'), out(s, 'sup-ex6')


# ------------------------------------------------------------------ 18 wave equation
def drumskin(s, x, y, w, h, m, n):
    N = 24
    for i in range(N):
        for j in range(N):
            v = sin(m * pi * (i + .5) / N) * sin(n * pi * (j + .5) / N)
            s.rect(x + w * i / N, y + h * j / N, w / N + .4, h / N + .4, RED if v > 0 else BLUE, opacity=round(abs(v) * .85, 2))
    s.rope((x, y), (x + w, y), (x + w, y + h), (x, y + h), (x, y), w=2.4)
    for i in range(m):
        for j in range(n):
            s.t(x + w * (i + .5) / m, y + h * (j + .5) / n + 7, '−' if (i + j) % 2 else '+', '#ffffff', 22)


def waveeq():
    s = S(640, 230, 'More bent, more pull')
    f = lambda x: 120 - 60 * sin((x - 40) / 170 * pi)  # noqa: E731
    curve(s, f, 40, 550, BLUE, 3.6), s.line(40, 120, 560, 120, GREY, 1.2, '5 4')
    for x, d in ((125, 1), (295, -1), (465, 1)):
        s.arr(x, f(x), -90 if d > 0 else 90, 46, None, RED, w=3.4)
    s.circle(210, 120, 6, GREEN), s.t(125, 46, 'very bent: a strong pull back', RED, 13), s.t(222, 108, 'straight: no pull', GREEN, 13, 'start'), out(s, 'weq-bend')
    s = S(720, 240, 'A photo and a film')
    for x, t, l, c in ((40, 'a photo of the string', 'x', BLUE), (400, 'one point, as time goes', 't', GREEN)):
        p = Plot(s, (x, 40, 270, 140), (0, 2), (-1.2, 1.2), xlab=l)
        p.curve(lambda u: sin(2 * pi * u * (1 if l == 'x' else .8)), color=c), s.t(x + 135, 218, t)
        q = p.P(.15, sin(.3 * pi * (1 if l == 'x' else .8)))
        k = 2 * pi * (1 if l == 'x' else .8) * cos(.3 * pi * (1 if l == 'x' else .8)) * (140 / 2.4) / 135
        s.line(q[0] - 24, q[1] + 24 * k, q[0] + 24, q[1] - 24 * k, RED, 2.4), s.t(q[0] + 40, 30, 'slope' if l == 'x' else 'speed', RED, 13, 'start')
    out(s, 'weq-partial')
    s = S(520, 220, 'A small piece of string')
    curve(s, lambda x: 170 - 100 * sin((x - 60) / 400 * pi), 60, 460, '#93c5fd', 2), curve(s, lambda x: 170 - 100 * sin((x - 60) / 400 * pi), 170, 330, BLUE, 6)
    g = lambda x: -100 * pi / 400 * cos((x - 60) / 400 * pi)  # noqa: E731
    for x, sg in ((170, -1), (330, 1)):
        y = 170 - 100 * sin((x - 60) / 400 * pi)
        s.arr(x, y, math.degrees(math.atan2(-g(x) * sg, sg)), 86, 'T', RED)
    s.dim(170, 190, 330, 190, 'Δx', 14), out(s, 'weq-derive')
    b = lambda c: (lambda x: 100 - 60 * exp(-((x - c) / 26) ** 2) - 24 * exp(-((x - c - 46) / 16) ** 2))  # noqa: E731
    s = S(620, 170, 'A shape that slides')
    curve(s, b(120), 30, 260, BLUE, 3.4), curve(s, b(370), 280, 540, ORANGE, 3.4), s.dim(120, 124, 370, 124, 'v t', 16, RED), s.t(120, 26, 't = 0', BLUE), s.t(370, 26, 'later', ORANGE), out(s, 'weq-slide')
    K.OUT = IMG
    K.chain('weq-test', 'Three steps', [('1. twice with x', 'hold t still'), ('2. twice with t', 'hold x still'), ('3. divide', 't one ÷ x one = v²')], h=74, W=700)
    graph('weq-ex1', 'It moves', (60, 40, 480, 140), (0, 5), (-.024, .024), ((lambda x: .02 * sin(3 * x), BLUE), (lambda x: .02 * sin(3 * x - 1.2), ORANGE)), 'x in m', ' ', range(1, 6), (.02,), H=250, extra=lambda s, p: (s.dim(*p.P(pi / 6, .0225), *p.P(pi / 6 + .4, .0225), '0.4 m', -12, RED), s.t(330, 24, 't = 0', BLUE), s.t(430, 24, '0.1 s later', ORANGE)))
    graph('weq-ex2', 'A U-shape slides', (50, 40, 440, 170), (-2, 8), (0, 6), ((lambda x: x * x, BLUE), (lambda x: (x - 5) ** 2, ORANGE)), 'x', 'y', range(0, 8, 1), (), extra=lambda s, p: (s.t(*p.P(.95, 5.2), 't = 0', BLUE), s.t(*p.P(5, 5.2), 't = 1', ORANGE), s.arr(*p.P(1.7, .6), 0, 60, None, RED)))
    s = S(620, 200, 'Up and down in one place')
    for k in (1, .7, .3, -.3, -.7, -1):
        curve(s, lambda x: 90 - 56 * k * sin((x - 40) / 160 * pi), 40, 520, BLUE if abs(k) == 1 else '#93c5fd', 3 if abs(k) == 1 else 1.5)
    for i in range(4):
        s.circle(40 + 160 * i, 90, 6, RED)
    s.dim(40, 164, 200, 164, '½ λ = 1.57 m', 16), out(s, 'weq-ex3')
    for n, d in (('weq-2d', None), ('weq-ex4', 1)):
        s = S(480, 270, 'A slanting wave')
        s.rect(20, 20, 260, 220, WATER, INK, 1.6)
        for i in range(-3, 9):
            c = 40 * i
            pts = [(20 + (c + 0) / .6 - .8 / .6 * v, 240 - v) for v in range(0, 221, 2)]
            pts = [q for q in pts if 20 <= q[0] <= 280]
            if len(pts) > 2:
                s.line(*pts[0], *pts[-1], '#60a5fa', 1.4)
        s.arr(90, 190, 0, 60, None, GREEN), s.arr(150, 190, 90, 80, None, ORANGE), s.arr(90, 190, 53.13, 100, None, RED, w=3.6), s.t(120, 214, '3 = k_x' if d else 'k_x', GREEN, 15), s.t(160, 156, '4 = k_y' if d else 'k_y', ORANGE, 15, 'start'), s.t(104, 138, 'k = 5' if d else 'k', RED, 16, 'end')
        s.t(300, 130, 'crests' if not d else 'λ = 1.26 m', BLUE, 14, 'start'), out(s, n)
    s = S(620, 250, 'Flat and round waves')
    for i in range(6):
        x = 40 + 36 * i
        s.poly([(x, 60), (x + 40, 30), (x + 40, 170), (x, 200)], '#bfdbfe', BLUE, 1.6, .55)
    s.arr(240, 215, 0, 60, None, RED), s.t(140, 236, 'flat waves'), rings(s, 480, 115, 24, 4, BLUE), s.circle(480, 115, 8, '#fbbf24', INK), s.t(480, 236, 'round waves'), out(s, 'weq-3d')
    s = S(460, 260, 'A box with the diagonal 7')
    ox, oy, a, b_, c = 60, 200, 60, 90, 150   # 2, 3 and 6 drawn as depth, width, height
    P = lambda x, y, z: (ox + y * 40 + x * 34, oy + 10 - z * 27 - x * 14)  # noqa: E731
    for e in (((0, 0, 0), (0, 3, 0)), ((0, 0, 0), (2, 0, 0)), ((0, 0, 0), (0, 0, 6)), ((0, 3, 0), (2, 3, 0)), ((0, 3, 0), (0, 3, 6)), ((2, 0, 0), (2, 3, 0)), ((2, 0, 0), (2, 0, 6)), ((0, 0, 6), (0, 3, 6)), ((0, 0, 6), (2, 0, 6)), ((2, 3, 0), (2, 3, 6)), ((0, 3, 6), (2, 3, 6)), ((2, 0, 6), (2, 3, 6))):
        s.line(*P(*e[0]), *P(*e[1]), GREY, 1.6)
    s.line(*P(0, 0, 0), *P(2, 3, 6), RED, 3.4), s.t(120, 230, '3'), s.t(P(1, 3, 0)[0] + 10, P(1, 3, 0)[1] + 14, '2', INK, 14, 'start'), s.t(P(0, 0, 3)[0] - 10, P(0, 0, 3)[1], '6', INK, 14, 'end'), s.t(290, 110, 'k = 7', RED, 17, 'start'), s.t(290, 136, '379 Hz', RED, 15, 'start'), out(s, 'weq-ex5')
    s = S(700, 200, 'Modes of a skin')
    for i, (m, n, t) in enumerate(((1, 1, 'f₁₁'), (2, 1, 'f₂₁'), (2, 2, 'f₂₂'))):
        drumskin(s, 20 + 225 * i, 20, 190, 130, m, n), s.t(115 + 225 * i, 180, t, INK, 16)
    out(s, 'weq-drum')
    s = S(520, 260, 'Two modes of the drum')
    for i, (m, t) in enumerate(((1, '50 Hz'), (2, '85.4 Hz'))):
        drumskin(s, 40 + 240 * i, 20, 150, 200, m, 1), s.t(115 + 240 * i, 246, t, INK, 16)
    s.dim(26, 20, 26, 220, '0.40', 8), out(s, 'weq-ex6')


# ------------------------------------------------------------------ 19 Doppler and friends
def doppler():
    s = S(640, 210, 'A crest and its group')
    for y, c, ph, t in ((50, 190, 0, 'now'), (150, 330, 180, 'later')):
        g = lambda x: 40 * exp(-((x - c) / 62) ** 2)  # noqa: E731
        curve(s, lambda x: y - g(x) * cos((x - 170 - ph) / 36 * 2 * pi), 30, 560, BLUE, 2.4, n=600), curve(s, lambda x: y - g(x), 30, 560, ORANGE, 1.6, '6 4'), s.t(580, y + 5, t, GREY, 14, 'start')
        x = 170 + ph
        s.circle(x, y - g(x) * 1, 7, RED)
    s.t(330, 24, 'the crest (red) went farther than the group', RED, 13, 'start'), out(s, 'dop-packet')
    s = S(640, 220, 'Groups')
    curve(s, lambda x: 40 - 16 * sin((x - 30) / 20 * 2 * pi), 30, 570, BLUE, 1.8, n=700), curve(s, lambda x: 85 - 16 * sin((x - 30) / 22.5 * 2 * pi), 30, 570, GREEN, 1.8, n=700), curve(s, lambda x: 165 - 16 * (sin((x - 30) / 20 * 2 * pi) + sin((x - 30) / 22.5 * 2 * pi)), 30, 570, RED, 2, n=900)
    e = lambda x: 32 * abs(cos((x - 30) * pi * (1 / 20 - 1 / 22.5)))  # noqa: E731
    curve(s, lambda x: 165 - e(x), 30, 570, ORANGE, 1.8, '6 4'), curve(s, lambda x: 165 + e(x), 30, 570, ORANGE, 1.8, '6 4'), s.t(582, 170, 'sum', RED, 14, 'start'), s.t(582, 128, 'envelope', ORANGE, 14, 'start'), out(s, 'dop-groups')
    s = S(680, 250, 'With and without dispersion')
    for x, f, t, c in ((40, lambda k: k, 'no dispersion', BLUE), (370, lambda k: 2.2 * sqrt(k), 'deep water', RED)):
        p = Plot(s, (x, 40, 240, 150), (0, 5), (0, 5.4), xlab='k')
        p.curve(f, .01, 4.8, c), s.t(x, 30, 'ω', size=15), s.t(x + 130, 226, t, c)
    out(s, 'dop-disp')
    graph('dop-ex1', 'The slope is the group velocity', (60, 40, 420, 170), (9, 12), (46, 58), ((lambda k: 50 + 4 * (k - 10), ORANGE, 9.4, 11.7),), 'k in rad/m', 'ω in rad/s', (10, 11), (50, 54), H=270, dots=((10, 50, '(10, 50)', BLUE, 10, 18), (11, 54, '(11, 54)', BLUE, 10, 18)), extra=lambda s, p: s.t(*p.P(10.3, 55.4), 'slope 4.0', ORANGE, 15, 'end'))
    s = S(640, 170, 'In one second')
    curve(s, lambda x: 80 - 14 * sin((x - 30) / 90 * pi), 30, 560, BLUE, 3), s.arr(52, 40, 0, 316, None, RED), s.t(384, 45, 'crest: 3.95 m', RED, 14, 'start'), s.arr(52, 126, 0, 158, None, ORANGE), s.t(226, 131, 'group: 1.97 m', ORANGE, 14, 'start'), out(s, 'dop-ex2')
    for n, a, b, c in (('dop-echo', 'there', 'and back', 'd'), ('dop-ex3', '0.6 s', '0.6 s', '204 m')):
        s = S(640, 230, 'An echo')
        person(s, 60, 180, 1), s.poly([(480, 182), (500, 60), (540, 30), (590, 40), (610, 182)], '#a8a29e'), s.line(20, 182, 610, 182, INK, 2.4), s.arr(100, 90, 0, 380, None, BLUE), s.arr(484, 124, 180, 380, None, RED), s.t(290, 78, a, BLUE), s.t(290, 112, b, RED), s.dim(60, 202, 480, 202, c, 16), out(s, n)
    s = S(660, 220, 'Beats')
    f, g = lambda x: sin((x - 30) / 18 * 2 * pi), lambda x: sin((x - 30) / 20 * 2 * pi)
    curve(s, lambda x: 40 - 18 * f(x), 30, 570, BLUE, 1.6, n=900), curve(s, lambda x: 85 - 18 * g(x), 30, 570, GREEN, 1.6, n=900), curve(s, lambda x: 160 - 18 * (f(x) + g(x)), 30, 570, RED, 2, n=1100)
    for x, t in ((30, 'loud'), (120, 'soft'), (210, 'loud'), (300, 'soft'), (390, 'loud'), (480, 'soft'), (565, 'loud')):
        s.t(x, 216, t, GREY, 13)
    out(s, 'dop-beats')
    s = S(560, 140, 'Two answers')
    s.line(40, 70, 520, 70, INK, 2.4)
    for x, t, c in ((130, '435', GREY), (280, '440: the fork', BLUE), (430, '445', RED)):
        s.circle(x, 70, 7, c), s.t(x, 48, t, c, 15)
    s.arr(140, 96, 0, 70, None, GREY), s.arr(440, 96, 0, 70, None, RED), s.t(170, 124, 'nearer: slower beats', GREY, 13), s.t(440, 124, 'farther: faster beats', RED, 13), out(s, 'dop-ex4')

    def siren(n, labs):
        s = S(640, 270, 'A moving siren')
        for i in range(1, 7):
            rings(s, 300 - 11 * i, 130, 19 * i, 1, BLUE)
        s.rect(272, 116, 56, 26, '#ffffff', INK, 2), s.rect(316, 122, 12, 10, '#bfdbfe', INK, 1), s.circle(284, 144, 6, '#1f2937', INK), s.circle(316, 144, 6, '#1f2937', INK), s.t(292, 135, '+', RED, 18), s.arr(334, 130, 0, 50, None, RED), ear(s, 70, 130), ear(s, 450, 130), s.t(70, 170, labs[0], ORANGE, 15), s.t(450, 170, labs[1], GREEN, 15)
        if len(labs) > 2:
            s.rect(272, 90, 56, 20, '#ffffff'), s.t(300, 105, labs[2], INK, 14)
        out(s, n)
    siren('dop-siren', ('lower', 'higher')), siren('dop-ex5', ('727 Hz', '889 Hz', '800 Hz'))
    s = S(640, 220, 'Signs by thinking')
    for i, (a, b, t, c) in enumerate(((40, 0, 'source comes: higher, below v − v_s', GREEN), (-40, 0, 'source goes: lower, below v + v_s', RED), (0, -40, 'you come: higher, on top v + v_o', GREEN), (0, 40, 'you go: lower, on top v − v_o', RED))):
        y = 30 + 50 * i
        speaker(s, 60, y, .7), ear(s, 200, y)
        if a:
            s.arr(84 if a > 0 else 40, y, 0 if a > 0 else 180, 34, None, INK)
        if b:
            s.arr(222 if b > 0 else 178, y, 0 if b > 0 else 180, 34, None, INK)
        s.t(280, y + 5, t, c, 14, 'start')
    out(s, 'dop-signs')
    s = S(620, 220, 'A moving listener')
    for i in range(1, 9):
        p = [at(520, 110, a, 44 * i) for a in range(150, 211, 3)]
        s.path('M ' + ' L '.join(f'{a:.1f} {b:.1f}' for a, b in p if b < 200 and b > 10), BLUE, 1.8)
    s.path('M 496 130 Q 500 84 520 84 Q 540 84 544 130 Z', INK, 2, '#fbbf24'), s.circle(520, 138, 6, '#92400e', INK), s.t(520, 170, '680 Hz'), car(s, 110, 126), s.arr(166, 112, 0, 50, None, RED), s.t(110, 76, '20 m/s', RED), s.t(110, 170, 'hears 720 Hz', GREEN), out(s, 'dop-ex6')
    s = S(620, 200, 'A radar')
    s.rect(30, 80, 34, 46, '#475569', INK, 2), s.line(47, 126, 47, 170, INK, 3), car(s, 500, 150), s.arr(444, 120, 180, 50, None, GREY), s.arr(76, 84, 0, 340, None, BLUE), s.arr(440, 60, 180, 360, None, RED), s.t(246, 106, '1.0 × 10¹⁰ Hz', BLUE), s.t(250, 48, '2000 Hz more', RED), s.t(500, 184, '30 m/s'), out(s, 'dop-ex7')


# ------------------------------------------------------------------ 20 sound
def layers(s, x1, x2, y1, y2, lam, c=BLUE):
    x = x1
    while x < x2:
        s.line(x, y1, x, y2, c, 1.9)
        x += lam / 9 * (1 - .72 * cos((x - x1) / lam * 2 * pi))


def pipes(n, open_, closed):
    s = S(660, 90 * len(open_) + 40, 'Pipes')
    for x0, L, end in ((30, open_, False), (360, closed, True)):
        for i, (m, t) in enumerate(L):
            y = 40 + 90 * i
            s.line(x0, y - 24, x0 + 190, y - 24, INK, 3), s.line(x0, y + 24, x0 + 190, y + 24, INK, 3)
            if end:
                s.line(x0 + 190, y - 25, x0 + 190, y + 25, INK, 5)
            f = (lambda x: 20 * cos((x - x0) / 190 * m * pi)) if not end else (lambda x: 20 * cos((x - x0) / 190 * m * pi / 2))
            curve(s, lambda x: y - f(x), x0, x0 + 190, BLUE, 2.8), curve(s, lambda x: y + f(x), x0, x0 + 190, BLUE, 1.6, '6 4'), s.t(x0 + 202, y + 5, t, INK, 14, 'start')
        s.t(x0 + 95, 90 * len(L) + 24, 'closed at one end' if end else 'open at both ends', GREY)
    out(s, n)


def sound():
    s = S(660, 270, 'What the air does')
    speaker(s, 40, 70, 1.4), layers(s, 80, 560, 30, 110, 120), ear(s, 600, 70)
    p = Plot(s, (80, 150, 480, 80), (0, 4), (-1.2, 1.2), xlab='x')
    p.curve(lambda x: cos(2 * pi * x), color=RED), s.t(66, 160, 'p', RED, 16, 'end'), s.t(200, 24, 'squeezed', GREY, 13), s.t(260, 126, 'thin', GREY, 13), out(s, 'snd-what')
    s = S(700, 140, 'What we can hear')
    for x, w, c, t, u in ((20, 150, '#ddd6fe', 'infrasound', 'elephants'), (170, 320, '#bbf7d0', 'audible sound', 'people'), (490, 180, '#fecaca', 'ultrasound', 'bats, scans')):
        s.rect(x, 30, w, 50, c, INK, 1.8), s.t(x + w / 2, 60, t), s.t(x + w / 2, 24, u, GREY, 13)
    s.t(170, 104, '20 Hz'), s.t(490, 104, '20,000 Hz'), out(s, 'snd-range')
    rows('snd-speeds', 'How fast is sound?', [('air, 0 °C', 331, BLUE, '331 m/s'), ('water', 1480, GREEN, '1480 m/s'), ('steel', 5050, RED, '5050 m/s')])
    v = lambda T: sqrt(1.4 * 8.31 * T / .029)  # noqa: E731
    graph('snd-temp', 'Sound likes heat', (70, 40, 440, 170), (200, 420), (250, 430), ((v, RED),), 'temperature in K', 'v in m/s', (200, 273, 300, 400), (300, 400), H=270)
    s = S(560, 200, 'Cold and hot')
    for y, d, t, w, c in ((50, 331, '0 °C', '331 m/s', BLUE), (130, 347, '27 °C', '347 m/s', RED)):
        s.t(50, y + 5, t, c, 16), s.arr(90, y, 0, d * .9, w, c, w=5)
    out(s, 'snd-ex1')
    graph('snd-ex2', 'When is it 400 m/s?', (70, 40, 440, 170), (200, 450), (250, 440), ((v, RED),), 'temperature in K', 'v in m/s', (273, 399), (331, 400), H=270, dots=((273, 331, None, BLUE), (398.7, 400, None, GREEN)))
    s = S(640, 200, 'Squeezing water and a rod')
    s.circle(140, 90, 40, WATER, BLUE)
    for a in range(0, 360, 45):
        arrow(s, *at(140, 90, a, 78), *at(140, 90, a, 46), RED, 2.6)
    s.t(140, 95, 'K'), s.t(140, 192, 'liquid: from all sides'), s.rect(340, 74, 200, 32, METAL, INK, 2), s.t(440, 95, 'E'), s.arr(290, 90, 0, 44, None, RED), s.arr(590, 90, 180, 44, None, RED), s.t(440, 192, 'rod: along its length'), out(s, 'snd-media')
    s = S(600, 210, 'Water and steel')
    s.rect(20, 20, 250, 110, WATER, BLUE, 1.8), s.add(f'<ellipse cx="90" cy="76" rx="32" ry="16" fill="#fb923c" stroke="{INK}" stroke-width="1.8"/>'), s.poly([(60, 76), (40, 60), (40, 92)], '#fb923c'), s.circle(108, 72, 3, INK), s.arr(136, 76, 0, 60, None, RED), s.t(145, 160, 'water: 1480 m/s'), s.rect(320, 60, 230, 12, METAL, INK, 1.6), s.rect(320, 72, 230, 16, '#94a3b8', INK, 1.4), s.rect(306, 88, 258, 10, '#64748b', INK, 1.4), s.arr(340, 44, 0, 170, None, RED), s.t(435, 160, 'steel: 5050 m/s'), out(s, 'snd-ex3')
    s = S(660, 200, 'A blow on a rail')
    s.rect(30, 140, 580, 14, METAL, INK, 1.8), person(s, 70, 140, .85, ORANGE), s.line(86, 110, 116, 134, INK, 3), s.rect(108, 124, 22, 14, '#475569', INK), person(s, 570, 140, .85), s.arr(140, 90, 0, 380, None, BLUE), s.t(330, 78, 'air: 3.00 s', BLUE), s.arr(140, 128, 0, 380, None, RED), s.t(330, 118, 'steel: 0.20 s', RED), s.dim(100, 172, 570, 172, '1020 m', 16), out(s, 'snd-ex4')
    s = S(720, 220, 'Three things in a note')
    for x, t, f, g in ((20, 'pitch', lambda u: sin(u), lambda u: sin(2 * u)), (260, 'loudness', lambda u: .45 * sin(u), lambda u: 1.15 * sin(u)), (500, 'quality', lambda u: sin(u), lambda u: .8 * sin(u) + .45 * sin(3 * u + .5))):
        for y, h, c in ((50, f, BLUE), (130, g, RED)):
            curve(s, lambda q: y - 24 * h((q - x) / 190 * 4 * pi), x, x + 190, c, 2.6)
        s.t(x + 95, 196, t, INK, 16)
    out(s, 'snd-three')
    s = S(560, 330, 'A ladder of sounds')
    s.line(120, 20, 120, 300, INK, 3)
    for d, t in ((0, 'the softest you can hear'), (30, 'a whisper'), (60, 'talk'), (85, 'damage begins'), (90, 'a generator beside you'), (120, 'pain')):
        y = 300 - d * 2.3
        s.line(112, y, 128, y, INK, 2.4), s.t(104, y + 5, f'{d}', RED if d >= 85 else BLUE, 14, 'end'), s.t(140, y + (10 if d == 85 else 0 if d == 90 else 5), t, RED if d >= 85 else INK, 14, 'start')
    s.t(120, 324, 'dB', GREY), out(s, 'snd-db')
    rows('snd-ex5', 'One and two generators', [('one', 70, BLUE, '70 dB'), ('two', 73, RED, '73 dB')])
    pipes('snd-pipes', ((1, 'L = ½λ'), (2, 'L = λ')), ((1, 'L = ¼λ'), (3, 'L = ¾λ'))), pipes('snd-ex6', ((1, '680 Hz'), (2, '1360 Hz')), ((1, '340 Hz'), (3, '1020 Hz')))


if __name__ == '__main__':
    check()
    for f in (damping, coupled, waves, superpose, waveeq, doppler, sound):
        f()
    print(f'{P1.SEEN} answers found in the lessons')
