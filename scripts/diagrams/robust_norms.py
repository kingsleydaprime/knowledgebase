"""The H2 and H-infinity norms of small systems, one-state designs for each, and the performance tests, without numpy.

    python3 scripts/diagrams/robust_norms.py

checks control-theory/118 (H2 and H-infinity control), then draws its pictures: control-theory/images/hi-*.svg. Run from the vault root.
"""
import math
import re

from calculus_117 import arrow
from mock_kit import BLUE, GREEN, GREY, GRID, INK, ORANGE, RED, SKY, Pic, axes, curve

OUT = 'control-theory/images'
LESSON = 'control-theory/118-h2-and-h-infinity-control.md'
near = lambda a, b, tol=1e-9: abs(a - b) <= tol  # noqa: E731


def size(num, den, w):
    """|num/den| at s = jw; coefficients with the highest power first."""
    f = lambda c: abs(sum(a * (1j * w) ** (len(c) - 1 - i) for i, a in enumerate(c)))  # noqa: E731
    return f(num) / f(den)


def hinf(*sys, hi=1e3):
    """The peak, by looking: a fine sweep, then a finer one round the best point. sys = (num, den), ... for one column of outputs."""
    g = lambda w: math.sqrt(sum(size(n, d, w) ** 2 for n, d in sys))  # noqa: E731
    ws = [0] + [1e-3 * (hi / 1e-3) ** (i / 4000) for i in range(4001)]
    b = max(ws, key=g)
    ws = [b * (.99 + .02 * i / 2000) for i in range(2001)]
    b = max(ws, key=g)
    return g(b), b


def h2(*sys, n=200000):
    """The H2 norm, by adding up the area. w = tan(x) brings infinity to pi/2."""
    a = 0
    for i in range(n):
        x = (i + .5) * math.pi / 2 / n
        a += sum(size(p, q, math.tan(x)) ** 2 for p, q in sys) / math.cos(x) ** 2
    return math.sqrt(a * math.pi / 2 / n / math.pi)


def second(b, a1, a0):
    """(H-infinity, H2) of b / (s^2 + a1 s + a0), from the formulas."""
    top = b / (a1 * math.sqrt(a0 - a1 * a1 / 4)) if a1 * a1 < 2 * a0 else b / a0
    return top, b / math.sqrt(2 * a1 * a0)


def room(a, q, r, K):
    """(H-infinity, H2 squared) from w to (sqrt(q) x, sqrt(r) u) for x' = ax + u + w, u = -Kx."""
    return math.sqrt(q + r * K * K) / (K - a), (q + r * K * K) / (2 * (K - a))


def best(a, q, r):
    """(K for H2, K for H-infinity); the second needs a < 0."""
    return a + math.sqrt(a * a + q / r), q / (r * abs(a))


def tests(c, w, w1, w2):
    """|W1 S| and |W2 T| for L = c/s."""
    m = math.hypot(w, c)
    return w1 * w / m, w2 * c / m


TABLE = ((5, 1.2, .1), (9, .8, .2), (16, .5, .5), (35, .3, 1.2))


def check():
    t = open(LESSON, encoding='utf-8').read()
    for b, a in ((1, 8), (6, 2), (3, 6), (3, 18)):
        assert near(hinf(([b], [1, a]))[0], b / a, 1e-6) and near(h2(([b], [1, a]), n=20000), b / math.sqrt(2 * a), 1e-4)
    for a1, a0, p, q in ((1, 10, .3203, .2236), (4, 10, .102, .1118), (2, 26, .1, .0981)):
        f = second(1, a1, a0)
        assert near(f[0], p, 5e-4) and near(f[1], q, 5e-4)
        assert near(hinf(([1], [1, a1, a0]))[0], f[0], 1e-6) and near(h2(([1], [1, a1, a0]), n=20000), f[1], 1e-4)
    assert near(hinf(([1], [1, 1, 10]))[1], 3.1, .05)
    # the cold room: the formulas against the sweep and the area, and the best K by trying them all
    Ks = [i / 100 for i in range(1, 3001)]
    for a, q in ((-1, 8), (-2, 21), (-3, 16)):
        k2, k8 = best(a, q, 1)
        assert near(min(Ks, key=lambda K: room(a, q, 1, K)[1]), k2, .011) and near(min(Ks, key=lambda K: room(a, q, 1, K)[0]), k8, .02)
        for K in (k2, k8):
            sys = ([math.sqrt(q)], [1, K - a]), ([K], [1, K - a])
            assert near(hinf(*sys)[0], room(a, q, 1, K)[0], 1e-6) and near(h2(*sys, n=20000) ** 2, room(a, q, 1, K)[1], 1e-3)
    assert best(-1, 8, 1) == (2, 8) and best(-2, 21, 1)[0] == 3
    assert near(room(-1, 8, 1, 2)[0], 1.15, .005) and near(room(-1, 8, 1, 2)[1], 2) and near(room(-1, 8, 1, 8)[0], .943, .001) and near(room(-1, 8, 1, 8)[1], 4)
    assert near(room(-1, 8, 1, 4)[0], .98, .001) and near(room(-1, 8, 1, 4)[1], 2.4)
    lo, hi, g = 0, 2, room(-1, 8, 1, 8)[0]
    for v in (1, .5, .75, .875, .9375):
        assert v == (lo + hi) / 2
        yes = v >= g
        lo, hi = (lo, v) if yes else (v, hi)
        assert f'| {v:g} | {"yes" if yes else "no"} | {lo:g} and {hi:g} |' in t, v
    for w, a, b in TABLE:
        p, q = tests(12, w, a, b)
        s = f'{p + q:.2f}'
        row = f'| {w} | {a:g} | {b:g} | {p:.2f} | {q:.2f} | ' + (f'**{s}**' if w == 16 else s) + ' |'
        assert row in t, row
    assert near(sum(tests(12, 16, .5, 1.5)), 1.3)
    used, made = set(re.findall(r'images/(hi-[\w-]+\.svg)', t)), set(re.findall(r"'(hi-[\w-]+\.svg)'", open(__file__, encoding='utf-8').read()))
    assert used == made, used ^ made


# ------------------------------------------------------------------ drawings
def box(s, x, y, w, h, a, b='', c=SKY, e=INK):
    s.rect(x, y, w, h, c, e, 2.2)
    s.t(x + w / 2, y + h / 2 + (-3 if b else 5), a)
    if b:
        s.t(x + w / 2, y + h / 2 + 16, b, size=14)


def summer(s, x, y, minus='below'):
    s.add(f'<circle cx="{x}" cy="{y}" r="15" fill="#ffffff" stroke="{INK}" stroke-width="2"/>'), s.t(x, y + 5, '+', size=15)
    if minus:
        s.t(x - 14, y + 34, '−', RED, 18)


def feedback(name, title, plant, ctrl, wlab, zlab, xlab, note=''):
    s = Pic(680, 240, title)
    summer(s, 200, 70), box(s, 280, 42, 180, 56, *plant), box(s, 280, 152, 180, 56, *ctrl, '#ffedd5', ORANGE)
    arrow(s, 70, 70, 183, 70, RED, 2.6), arrow(s, 215, 70, 278, 70, INK, 2.2), arrow(s, 460, 70, 650, 70, INK, 2.2)
    s.line(560, 70, 560, 180, INK, 2.2), arrow(s, 560, 180, 462, 180, INK, 2.2), s.line(280, 180, 200, 180, INK, 2.2), arrow(s, 200, 180, 200, 87, INK, 2.2)
    s.t(120, 58, wlab, RED), s.t(610, 58, xlab, BLUE), s.t(226, 200, 'push u', GREY, 13)
    s.t(610, 96, zlab, BLUE, 13)
    s.save(name, OUT)


def pictures():
    feedback('hi-loop.svg', 'The panel in the wind', ('panel and motor', '1 / s(s + 1)'), ('controller', 'Kp + Kd s'), 'wind w', 'z = angle', 'angle θ')
    feedback('hi-room.svg', 'The cold room', ('cold room', '1 / (s + 1)'), ('controller', 'K'), 'open door w', 'z = (x, u)', 'temperature x')

    g = lambda a1: lambda w: size([1], [1, a1, 10], w)  # noqa: E731
    s = Pic(640, 350, 'The two norms on one gain curve')
    P = axes(s, 66, 288, 540, 230, (0, 9), (0, .36), range(0, 10), [0, .1, .2, .3], 'frequency (rad/s)', 'gain', fy=lambda v: f'{v:g}')
    s.poly([P(0, 0)] + [P(9 * i / 120, g(1)(9 * i / 120)) for i in range(121)] + [P(9, 0)], '#bfdbfe', '#bfdbfe', 1, .8)
    curve(s, P, g(1), 0, 9)
    x, y = P(3.08, .32)
    s.circle(x, y, 6, RED), s.line(P(0, 0)[0], y, x, y, RED, 1.8, '6 4'), s.t(x + 14, y + 2, 'H-infinity norm: the top', RED, 15, 'start')
    s.t(*P(3.05, .06), 'H2 norm: from the area', BLUE, 15)
    s.save('hi-two-sizes.svg', OUT)

    s = Pic(560, 300, 'The gain of a system with one state')
    P = axes(s, 70, 240, 460, 185, (0, 40), (0, .15), range(0, 41, 8), [0, .05, .1, .15], 'frequency (rad/s)', 'gain', fy=lambda v: f'{v:g}')
    curve(s, P, lambda w: size([1], [1, 8], w), 0, 40)
    s.circle(*P(0, .125), 6, RED), s.t(P(0, 0)[0] + 14, P(0, .125)[1] - 6, 'top: 0.125, at frequency 0', RED, 15, 'start')
    s.save('hi-first.svg', OUT)

    s = Pic(640, 350, 'The panel in the wind, without and with a brake')
    P = axes(s, 66, 288, 540, 230, (0, 9), (0, .36), range(0, 10), [0, .1, .2, .3], 'frequency of the gusts (rad/s)', 'gain from wind to angle', fy=lambda v: f'{v:g}')
    curve(s, P, g(1), 0, 9, GREY, 3), curve(s, P, g(4), 0, 9, GREEN, 3)
    s.t(*P(3.6, .3), 'no brake: top 0.32', GREY, 15, 'start'), s.t(*P(1.5, .055), 'with a brake: top 0.10', GREEN, 15)
    s.save('hi-panel.svg', OUT)

    s = Pic(640, 370, 'The two norms of the cold room against K')
    P = axes(s, 60, 306, 550, 250, (0, 14), (0, 6), range(0, 15, 2), range(0, 7), 'gain K', '')
    curve(s, P, lambda K: room(-1, 8, 1, K)[1], 0, 11, BLUE, 3), curve(s, P, lambda K: room(-1, 8, 1, K)[0], 0, 14, RED, 3)
    s.circle(*P(2, 2), 7, BLUE), s.t(P(2, 2)[0], P(2, 2)[1] - 14, 'K = 2', BLUE, 15), s.circle(*P(8, .943), 7, RED), s.t(P(8, 1)[0], P(8, 1)[1] + 24, 'K = 8', RED, 15)
    s.t(*P(8.6, 5.1), 'H2 norm, squared', BLUE, 15, 'end'), s.t(*P(13.8, 1.35), 'H-infinity norm', RED, 15, 'end')
    s.save('hi-design.svg', OUT)

    s = Pic(700, 230, 'The loop with its two weights')
    summer(s, 70, 130), arrow(s, 10, 130, 53, 130, INK, 2.2), arrow(s, 85, 130, 238, 130, INK, 2.2)
    box(s, 240, 102, 200, 56, 'controller and plant', 'L(s)'), s.line(440, 130, 690, 130, INK, 2.2)
    s.line(570, 130, 570, 205, INK, 2.2), s.line(570, 205, 70, 205, INK, 2.2), arrow(s, 70, 205, 70, 147, INK, 2.2)
    s.line(150, 130, 150, 45, BLUE, 2.4), arrow(s, 150, 45, 178, 45, BLUE, 2.4), box(s, 180, 20, 80, 50, 'W1', c='#dbeafe', e=BLUE), arrow(s, 260, 45, 330, 45, BLUE, 2.4), s.t(338, 50, 'W1 S', BLUE, 15, 'start')
    s.line(480, 130, 480, 45, ORANGE, 2.4), arrow(s, 480, 45, 508, 45, ORANGE, 2.4), box(s, 510, 20, 80, 50, 'W2', c='#ffedd5', e=ORANGE), arrow(s, 590, 45, 634, 45, ORANGE, 2.4), s.t(640, 50, 'W2 T', ORANGE, 15, 'start')
    s.t(118, 120, 'error', GREY, 13), s.t(650, 120, 'output', GREY, 13)
    s.save('hi-weights.svg', OUT)

    s = Pic(600, 340, 'Robust performance at four frequencies')
    P = lambda v: 270 - 210 * v  # noqa: E731
    for v in (0, .25, .5, .75, 1):
        s.line(60, P(v), 420, P(v), RED if v == 1 else GRID, 2 if v == 1 else 1, '7 4' if v == 1 else None), s.text(52, P(v) + 4, f'{v:g}', size=12, anchor='end')
    for i, (w, a, b) in enumerate(TABLE):
        p, q = tests(12, w, a, b)
        x = 84 + 86 * i
        s.rect(x, P(p), 56, P(0) - P(p), BLUE, BLUE, 1, .85), s.rect(x, P(p + q), 56, P(p) - P(p + q), ORANGE, ORANGE, 1, .85)
        s.t(x + 28, P(p + q) - 8, f'{p + q:.2f}'), s.t(x + 28, 290, w)
    s.line(60, P(0), 420, P(0), INK, 1.6), s.t(240, 318, 'frequency (rad/s)', GREY, 13)
    s.rect(446, 90, 20, 20, ORANGE), s.t(474, 105, 'W2 T', anchor='start'), s.rect(446, 122, 20, 20, BLUE), s.t(474, 137, 'W1 S', anchor='start'), s.t(430, P(1) + 5, 'limit', RED, 14, 'start')
    s.save('hi-tests.svg', OUT)


if __name__ == '__main__':
    check()
    pictures()
    print('all numbers agree; pictures drawn')
