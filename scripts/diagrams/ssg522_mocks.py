"""Check the three SSG 522 mock exams (Systems Analysis and Dynamics), then draw their pictures.

    python3 scripts/diagrams/ssg522_mocks.py

Run from the vault root. Papers: old-unilag-systems-engineering/500l/ssg-522-mock-exam-1.md to -3.md. Each answer is worked out
here on its own, then looked for in the solution. Output: control-theory/images/ssg522-*.svg.
"""
import cmath
import math

import mock_kit
from mock_kit import BLUE, GREEN, GREY, INK, ORANGE, RED, SAND, Paper, Pic, axes, curve, drawn  # noqa: E402
from postulates_522 import coil, loop  # noqa: E402

OUT = 'control-theory/images'
exp = math.exp
bits = lambda *p: -sum(x * math.log2(x) for x in p)  # noqa: E731
closed = lambda g, h=1: g / (1 + g * h)  # noqa: E731


def rk(f, x, t, n=4000):
    """Runge-Kutta: solve x' = f(x) from the start x up to time t, as a check that uses no formula from the papers."""
    h = t / n
    for _ in range(n):
        a = f(x)
        b = f([u + h / 2 * v for u, v in zip(x, a)])
        c = f([u + h / 2 * v for u, v in zip(x, b)])
        d = f([u + h * v for u, v in zip(x, c)])
        x = [u + h / 6 * (p + 2 * q + 2 * r + s) for u, p, q, r, s in zip(x, a, b, c, d)]
    return x


def same(f, g):
    """Two transfer functions are equal if they agree at several complex points."""
    for s in (.3 + 1j, 2 - .7j, 5 + 4j):
        assert cmath.isclose(f(s), g(s), rel_tol=1e-9), s


def check():
    m1, m2, m3 = P = [Paper(f'old-unilag-systems-engineering/500l/ssg-522-mock-exam-{n}.md') for n in (1, 2, 3)]
    # mock 1
    assert loop(90, 3, 12) == [6, 18, 72]
    m1.has('1b', 6, 18, 72), m1.has('1c', f'{6 - 3.2 - 2.3:.1f}')
    m1.has('2a', 3, f'{bits(.5, .25, .125, .125):g}'), m1.has('2b', f'{bits(*[.25] * 4):g} bits')
    m1.has('3a', f'{4 * 2} N', f'{200 * (.12 - .04):g} N', f'{30 * (.5 - .1):g} N')
    same(lambda s: closed(5 * 2 / (s + 3)), lambda s: 10 / (s + 13))
    m1.has('4a', '-13', f'{10 / 13 * 2.6:g}')
    T = rk(lambda x: [(20 - x[0]) / 5], [8.], 5)[0]
    assert abs(T - (20 - 12 * exp(-1))) < 1e-9
    m1.has('5a', '-0.2', '0.3679', f'{12 * .3679:.3f}', f'{T:.1f}'), m1.has('5c', 20)
    a, b = closed(9), closed(9 * 1.2)
    m1.has('6a', '0.1', f'{b:.4f}', f'{(b - a) / a * 100:.1f}\\%')
    # mock 2
    y = lambda u: 3 * u + 2  # noqa: E731
    assert (y(1), y(4), y(5)) == (5, 14, 17) and y(1) + y(4) != y(5)
    m2.has('1a', 14, 17, 19), m2.has('1c', f'{80 / 1000:g}', f'{400 * .08:g} N', f'{600 * .08:g} N')
    m2.has('2a', '0.3113', f'{bits(.75, .25):.3f}'), m2.has('2b', f'{-math.log2(1 / 32):g} bits')
    same(lambda s: 1 / (2 * s + .2), lambda s: 5 / (10 * s + 1))
    assert abs(rk(lambda h: [(.4 - h[0] / 5) / 2], [0.], 200)[0] - 2) < 1e-6
    m2.has('3a', '-0.1', '2 m')
    same(lambda s: closed(4 * closed(3 / (s + 1), 2)), lambda s: 12 / (s + 19))
    m2.has('4a', '-19', f'{12 / 19:.3f}')
    c = lambda r, d: .9 / (1 + 10 * .9) * (10 * r + d)  # noqa: E731
    assert abs(c(20, -10) - c(20, 0) - c(0, -10)) < 1e-9
    m2.has('4b', f'{c(20, -10):.1f}', f'{c(0, -10):.1f}')
    for t in (.3, 1, 2):
        assert abs(rk(lambda x: [x[1], -6 * x[0] - 5 * x[1]], [1., 0.], t)[0] - (3 * exp(-2 * t) - 2 * exp(-3 * t))) < 1e-9
    wn, z = math.sqrt(50 / 2), 8 / (2 * math.sqrt(50 * 2))
    m2.has('5b', f'{wn:g} rad/s', f'{z:g}', f'{4 / (z * wn):g} s')
    v = lambda b: 560 * 6 / (560 + b)  # noqa: E731
    m2.has('6a', '6 m/s', '4 m/s', f'{(4 - 6) / 6 * 100:.1f}\\%', f'{v(40):g}', f'{v(60):.2f}', f'{(v(60) - v(40)) / v(40) * 100:.1f}\\%')
    m2.has('6c', f'{1 / (1 + 4):g}', f'{1 / 1.25:g}')
    # mock 3
    assert loop(12, 2, 4) == [2, 4, 8]
    m3.has('1a', '2 A', '4 V', '8 V'), m3.has('1b', f'{12 / 6:g} A', f'{12 / 4:g} A', f'{12 / 6 + 12 / 4:g} A')
    m3.has('2a', f'{math.log2(32):g} bits', f'{math.log2(10):.2f}')
    m3.has('3b', f'{.5 * 6 + .2 * 10:g} N·m')
    same(lambda s: 2 + 6 / (s + 3), lambda s: (2 * s + 12) / (s + 3)), m3.has('4a', 4)
    same(lambda s: closed(4 / (s + 6), 2), lambda s: 4 / (s + 14)), same(lambda s: closed(4 / (s + 6), -2), lambda s: 4 / (s - 2))
    m3.has('4b', '-14', '+2')
    w = rk(lambda x: [(4 * 2 - x[0]) / 3], [0.], 6)[0]
    m3.has('5a', 4, 3, f'{w:.2f}', 12)
    m3.has('5b', f'{25 + 60 * exp(-1):.1f}', f'{10 * math.log(2):.2f}')
    L = 1 / .05 - 1
    a, b, d = closed(L), closed(.75 * L), closed(19, 1.05)
    m3.has('6a', f'{L:g}', f'{.75 * L:g}', f'{b:.4f}', f'{(b - a) / a * 100:.1f}\\%'), m3.has('6b', f'{d:.4f}', f'{(d - .95) / .95 * 100:.1f}\\%')
    assert '1.6%' in m3['6c'] and '4.5%' in m3['6c']
    return P


# ------------------------------------------------------------------ small parts
def arrow(s, x1, y1, x2, y2, c=INK, w=2.6):
    mock_kit.arrow(s, x1, y1, x2, y2, c, w)


def blk(s, x, y, t, sub=None, w=110, h=54, c='#dbeafe'):
    s.rect(x - w / 2, y - h / 2, w, h, c, INK, 2)
    s.t(x, y + (6 if not sub else -2), t, size=17), sub and s.t(x, y + 17, sub, GREY, 13)


def frac(s, x, y, top, bot, w=100, h=62, c='#dbeafe'):
    s.rect(x - w / 2, y - h / 2, w, h, c, INK, 2), s.line(x - 28, y, x + 28, y, INK, 1.8), s.t(x, y - 9, top, size=17), s.t(x, y + 21, bot, size=17)


def summ(s, x, y, below='−'):
    s.circle(x, y, 17, '#ffffff', INK), s.t(x, y + 6, 'Σ', size=17), s.t(x - 27, y - 8, '+', GREEN, 17), below and s.t(x + 14, y + 36, below, RED, 20)


def plane(s, x0, y0, k, l, r, up):
    """An s-plane with its corner of axes at (x0, y0), k pixels a unit, and the unstable half shaded."""
    s.rect(x0, y0 - up * k, r * k, 2 * up * k, '#fee2e2'), s.t(x0 + r * k / 2, y0 + up * k - 10, 'unstable', RED, 14)
    arrow(s, x0 - l * k, y0, x0 + r * k + 14, y0, INK, 1.8), arrow(s, x0, y0 + up * k, x0, y0 - up * k - 14, INK, 1.8)
    s.t(x0 + r * k + 18, y0 + 22, 'real', GREY, 13, 'end'), s.t(x0 + 8, y0 - up * k - 4, 'imaginary', GREY, 13, 'start')


def cross(s, x, y, c):
    s.path(f'M {x - 8} {y - 8} L {x + 8} {y + 8} M {x + 8} {y - 8} L {x - 8} {y + 8}', c, 3.6)


def damper(s, x, y1, y2, c=ORANGE):
    m = (y1 + y2) / 2
    s.line(x, y1, x, m - 3, c, 2.6), s.line(x - 9, m - 3, x + 9, m - 3, c, 2.6)
    s.path(f'M {x - 14} {m - 14} L {x - 14} {m + 12} L {x + 14} {m + 12} L {x + 14} {m - 14}', c, 2.6), s.line(x, m + 12, x, y2, c, 2.6)


def papers_1():
    s = Pic(700, 260, 'The borehole loop')
    s.path('M 120 90 L 120 50 L 580 50 L 580 90 M 580 160 L 580 210 L 120 210 L 120 160', INK, 3)
    arrow(s, 190, 50, 226, 50, INK, 3), arrow(s, 460, 50, 496, 50, INK, 3), arrow(s, 370, 210, 334, 210, INK, 3)
    blk(s, 120, 125, 'pump', 'up 90 kPa', 140, 70, '#dcfce7'), blk(s, 350, 50, 'pipe, R = 3', 'down 18 kPa', 150, 64, '#ffedd5'), blk(s, 580, 125, 'sprinkler, R = 12', 'down 72 kPa', 180, 70)
    s.t(350, 145, 'q = 6 litres a minute', BLUE, 18)
    s.save('ssg522-m1-loop.svg', OUT)

    s = Pic(720, 290, 'Rare messages carry more information')
    N, pr, I = ('sunny', 'cloudy', 'rain', 'storm'), (.5, .25, .125, .125), (1, 2, 3, 3)
    assert all(-math.log2(p) == i for p, i in zip(pr, I))
    for x0, vals, top, c, head in ((50, pr, .5, BLUE, 'probability'), (400, I, 3, ORANGE, 'self-information, bits')):
        s.t(x0 + 140, 26, head, c, 16), s.line(x0, 240, x0 + 290, 240, INK, 1.8)
        for i, v in enumerate(vals):
            h = v / top * 170
            s.rect(x0 + 10 + 70 * i, 240 - h, 54, h, c, c, 1, .8), s.t(x0 + 37 + 70 * i, 232 - h, f'{v:g}', c, 15), s.t(x0 + 37 + 70 * i, 262, N[i], size=14)
    s.save('ssg522-m1-info.svg', OUT)

    s = Pic(760, 260, 'A room that keeps itself cool')
    arrow(s, 30, 90, 131, 90), summ(s, 150, 90), arrow(s, 168, 90, 246, 90), blk(s, 312, 90, 'controller', w=126, c='#ffedd5'), arrow(s, 376, 90, 416, 90)
    blk(s, 505, 90, 'plant', 'cooler and room', 172, 64), arrow(s, 592, 90, 740, 90), s.circle(660, 90, 5, INK)
    s.path('M 660 90 L 660 200 L 570 200 M 430 200 L 150 200 L 150 120', INK, 2.6), arrow(s, 600, 200, 572, 200), arrow(s, 150, 130, 150, 108), blk(s, 500, 200, 'thermometer', w=140, c='#dcfce7')
    s.t(66, 76, '24 °C', BLUE, 16), s.t(72, 116, 'reference', GREY, 14), s.t(206, 78, 'error', RED, 15), s.t(694, 70, 'output', GREY, 14), s.t(700, 116, 'room', BLUE, 14), s.t(706, 134, 'temperature', BLUE, 14)
    s.save('ssg522-m1-room.svg', OUT)

    s = Pic(560, 330, 'Every force on the mass')
    s.rect(210, 140, 150, 74, '#cbd5e1', INK, 2), s.t(285, 184, 'M', size=20)
    for x, t, c in ((230, 'K x', BLUE), (285, 'f dx/dt', ORANGE), (340, 'M d²x/dt²', GREEN)):
        arrow(s, x, 138, x, 62, c, 3.4)
    s.t(216, 78, 'spring: K x', BLUE, 15, 'end'), s.t(285, 48, 'damper: f dx/dt', ORANGE, 15), s.t(354, 78, 'inertia: M d²x/dt²', GREEN, 15, 'start')
    arrow(s, 285, 216, 285, 298, RED, 3.8), s.t(300, 290, 'F(t)', RED, 17, 'start'), arrow(s, 90, 150, 90, 220, INK, 2.4), s.t(90, 242, 'x, down', INK, 15)
    s.save('ssg522-m1-fbd.svg', OUT)

    s = Pic(520, 420, 'Two masses in a chain')
    s.rect(120, 16, 240, 14, '#94a3b8', INK, 1.5), coil(s, 240, 30, 120, BLUE), s.rect(170, 120, 140, 54, '#cbd5e1', INK, 2), s.t(240, 153, 'M1', size=18)
    coil(s, 206, 174, 274, GREEN), damper(s, 274, 174, 274), s.rect(170, 274, 140, 54, '#cbd5e1', INK, 2), s.t(240, 307, 'M2', size=18)
    s.t(218, 80, 'K1', BLUE, 17, 'end'), s.t(184, 230, 'K2', GREEN, 17, 'end'), s.t(296, 230, 'f2', ORANGE, 17, 'start'), arrow(s, 240, 330, 240, 396, RED, 3.6), s.t(254, 390, 'F', RED, 18, 'start')
    for y, t in ((130, 'x1'), (284, 'x2')):
        s.line(314, y, 390, y, GREY, 1.4, '5 4'), arrow(s, 376, y, 376, y + 44, INK, 2.4), s.t(390, y + 32, t, size=17, anchor='start')
    s.save('ssg522-m1-chain.svg', OUT)

    s = Pic(680, 220, 'The loop to draw')
    arrow(s, 30, 80, 121, 80), summ(s, 140, 80), arrow(s, 158, 80, 226, 80), blk(s, 280, 80, '5', w=104, c='#ffedd5'), arrow(s, 334, 80, 396, 80), frac(s, 450, 80, '2', 's + 3'), arrow(s, 502, 80, 650, 80)
    s.circle(580, 80, 5, INK), s.path('M 580 80 L 580 170 L 140 170 L 140 110', INK, 2.6), arrow(s, 380, 170, 340, 170), arrow(s, 140, 122, 140, 98), s.t(44, 66, 'R', BLUE, 18), s.t(636, 66, 'C', BLUE, 18), s.t(192, 68, 'E', RED, 17)
    s.save('ssg522-m1-block.svg', OUT)

    s = Pic(660, 380, 'Free, forced and total response')
    P = axes(s, 60, 315, 560, 265, (0, 25), (0, 22), range(0, 26, 5), range(0, 21, 5), 'time, minutes', 'T, degrees above the outside air')
    curve(s, P, lambda t: 8 * exp(-.2 * t), 0, 25, ORANGE, 3), curve(s, P, lambda t: 20 * (1 - exp(-.2 * t)), 0, 25, GREEN, 3), curve(s, P, lambda t: 20 - 12 * exp(-.2 * t), 0, 25, BLUE, 3.4)
    s.line(*P(0, 20), *P(25, 20), GREY, 1.6, '6 4')
    x, y = P(5, 20 - 12 * exp(-1))
    s.circle(x, y, 6, RED), s.t(x - 8, y - 10, '15.6', RED, 16, 'end'), s.t(*P(3.2, 5.6), 'free', ORANGE, 16, 'start'), s.t(*P(6.4, 13), 'forced', GREEN, 16, 'start'), s.t(*P(13, 17.4), 'total', BLUE, 16, 'start')
    s.save('ssg522-m1-response.svg', OUT)


def papers_2():
    s = Pic(620, 340, 'The binary entropy curve')
    P = axes(s, 66, 275, 510, 225, (0, 1), (0, 1.1), (0, .25, .5, .75, 1), (0, .5, 1), 'p, the chance that the lamp works', 'entropy, bits', fx=lambda v: f'{v:g}', fy=lambda v: f'{v:g}')
    curve(s, P, lambda p: bits(p, 1 - p), 1e-6, 1 - 1e-6, BLUE, 3, 300)
    for p, t, c, a, dx, dy in ((.5, 'fair coin: 1', GREEN, 'middle', 0, -10), (.75, 'lamp: 0.811', RED, 'end', -14, 22)):
        x, y = P(p, bits(p, 1 - p))
        s.circle(x, y, 6, c), s.t(x + dx, y + dy, t, c, 15, a)
    s.save('ssg522-m2-entropy.svg', OUT)

    s = Pic(760, 330, 'The tank and its level')
    s.rect(60, 130, 150, 130, '#bfdbfe'), s.path('M 60 80 L 60 260 L 210 260 L 210 80', INK, 3), s.line(60, 130, 210, 130, BLUE, 2)
    arrow(s, 100, 24, 100, 118, BLUE, 4), s.t(114, 44, 'q in', BLUE, 16, 'start'), arrow(s, 212, 246, 280, 246, BLUE, 4), s.t(250, 232, 'out', BLUE, 15), s.t(250, 274, 'pipe, R', size=14)
    arrow(s, 34, 260, 34, 132, INK, 2.2), s.t(20, 200, 'h', size=18), s.t(135, 290, 'area A', size=15)
    P = axes(s, 370, 265, 350, 215, (0, 50), (0, 2.2), range(0, 51, 10), (0, 1, 2), 'time, minutes', 'level h, metres')
    curve(s, P, lambda t: 2 * (1 - exp(-t / 10)), 0, 50, BLUE, 3), s.line(*P(0, 2), *P(50, 2), GREY, 1.6, '6 4')
    x, y = P(10, 2 * (1 - exp(-1)))
    s.circle(x, y, 6, RED), s.t(x + 12, y + 16, f'{2 * (1 - exp(-1)):.2f} m at 10 minutes', RED, 14, 'start')
    s.save('ssg522-m2-tank.svg', OUT)

    s, k = Pic(620, 380, 'Three systems on the s-plane'), 42
    plane(s, 330, 190, k, 6, 4, 4)
    for a, b, t, c in ((-2, 0, 'A', BLUE), (-5, 0, 'A', BLUE), (1, 0, 'B', RED), (0, 3, 'C', ORANGE), (0, -3, 'C', ORANGE)):
        x, y = 330 + a * k, 190 - b * k
        cross(s, x, y, c), s.t(x + (18 if not a else 0), y + (6 if not a else -16), t, c, 17), s.t(x + (-14 if not a else 0), y + (6 if not a else 28), f'{b:+d}j'.replace('-', '−') if not a else f'{a}'.replace('-', '−'), size=14, anchor='end' if not a else 'middle')
    s.t(180, 340, 'stable', GREEN, 15)
    s.save('ssg522-m2-splane.svg', OUT)

    s = Pic(760, 270, 'A loop inside a loop')
    arrow(s, 20, 80, 81, 80), summ(s, 100, 80), arrow(s, 118, 80, 176, 80), blk(s, 226, 80, '4', w=96, c='#ffedd5'), arrow(s, 275, 80, 331, 80), summ(s, 350, 80), arrow(s, 368, 80, 426, 80), frac(s, 480, 80, '3', 's + 1'), arrow(s, 532, 80, 735, 80)
    s.circle(590, 80, 5, INK), s.circle(660, 80, 5, INK)
    s.path('M 590 80 L 590 160 L 530 160 M 430 160 L 350 160 L 350 110', GREEN, 2.6), arrow(s, 556, 160, 532, 160, GREEN), arrow(s, 350, 122, 350, 98, GREEN), blk(s, 480, 160, '2', w=96, h=46, c='#dcfce7')
    s.path('M 660 80 L 660 235 L 100 235 L 100 110', INK, 2.6), arrow(s, 400, 235, 360, 235), arrow(s, 100, 122, 100, 98), s.t(32, 66, 'R', BLUE, 18), s.t(722, 66, 'C', BLUE, 18)
    s.save('ssg522-m2-nested.svg', OUT)

    s = Pic(620, 340, 'Pulled and let go')
    P = axes(s, 66, 275, 510, 225, (0, 3), (0, 1.1), (0, 1, 2, 3), (0, .5, 1), 'time, seconds', 'x, centimetres', fy=lambda v: f'{v:g}')
    curve(s, P, lambda t: 3 * exp(-2 * t) - 2 * exp(-3 * t), 0, 3, BLUE, 3.4)
    x, y = P(1, 3 * exp(-2) - 2 * exp(-3))
    s.circle(x, y, 6, RED), s.t(x + 10, y - 10, f'{3 * exp(-2) - 2 * exp(-3):.2f} cm after 1 second', RED, 15, 'start'), s.t(*P(.55, .85), 'x = 3e⁻²ᵗ − 2e⁻³ᵗ', BLUE, 17, 'start')
    s.save('ssg522-m2-free.svg', OUT)

    s = Pic(620, 330, 'The boat before and after the weeds')
    s.line(60, 265, 580, 265, INK, 1.8)
    for x0, head, vals, ch in ((90, 'open loop', (6, 4), '−33.3%'), (350, 'closed loop', (5.6, 5.42), '−3.2%')):
        for i, v in enumerate(vals):
            c = RED if i else BLUE
            s.rect(x0 + 90 * i, 265 - 30 * v, 74, 30 * v, c, c, 1, .8), s.t(x0 + 37 + 90 * i, 257 - 30 * v, f'{v:g}', c, 16), s.t(x0 + 37 + 90 * i, 284, 'weeds' if i else 'clean', size=14)
        s.t(x0 + 82, 310, head, size=16), s.t(x0 + 82, 48, ch, RED, 18)
    s.t(60, 28, 'speed, m/s', GREY, 14, 'start')
    s.save('ssg522-m2-boat.svg', OUT)


def papers_3():
    s = Pic(620, 290, 'Two lamps side by side')
    s.path('M 90 100 L 90 50 L 510 50 L 510 100 M 300 50 L 300 100 M 90 170 L 90 235 L 510 235 L 510 170 M 300 170 L 300 235', INK, 3)
    blk(s, 90, 135, '12 V', 'battery', 120, 70, '#dcfce7'), blk(s, 300, 135, '6 Ω', 'lamp 1', 110, 70), blk(s, 510, 135, '4 Ω', 'lamp 2', 110, 70, '#ffedd5')
    s.circle(300, 50, 6, INK), s.circle(300, 235, 6, INK), arrow(s, 170, 50, 215, 50), arrow(s, 390, 50, 435, 50), arrow(s, 215, 235, 170, 235)
    s.t(195, 36, '5 A', INK, 17), s.t(412, 36, '3 A', ORANGE, 17), s.t(314, 84, '2 A', BLUE, 17, 'start'), s.t(195, 262, '5 A', INK, 17)
    s.save('ssg522-m3-lamps.svg', OUT)

    s = Pic(760, 290, 'A step, continuous and discrete')
    for x0, xl, yl in ((60, 't, seconds', 'x(t), volts'), (440, 'n', 'x[n], volts')):
        P = axes(s, x0, 225, 280, 170, (0, 5), (0, 4), range(6), range(5), xl, yl)
        if x0 == 60:
            s.path('M %.1f %.1f L %.1f %.1f L %.1f %.1f L %.1f %.1f' % (*P(0, 0), *P(2, 0), *P(2, 3), *P(5, 3)), BLUE, 4)
        else:
            for n in range(6):
                v = 3 if n >= 2 else 0
                s.line(*P(n, 0), *P(n, v), ORANGE, 1.6, '4 4'), s.circle(*P(n, v), 7, ORANGE)
    s.save('ssg522-m3-signals.svg', OUT)

    s = Pic(740, 220, 'Two trolleys')
    s.rect(24, 40, 16, 130, '#94a3b8', INK, 1.5), s.rect(24, 170, 690, 12, SAND, INK, 1.2)
    s.path('M 40 110 L 56 110' + ''.join(f' L {63 + 14 * i} {97 if i % 2 else 123}' for i in range(8)) + ' L 172 110 L 190 110', BLUE, 2.8)
    s.path('M 320 110 L 372 110 M 372 100 L 372 120', ORANGE, 2.8), s.path('M 356 94 L 386 94 L 386 126 L 356 126 M 386 110 L 440 110', ORANGE, 2.8)
    for x, t, u in ((190, 'M1', 'x1'), (440, 'M2', 'x2')):
        s.rect(x, 76, 130, 72, '#cbd5e1', INK, 2), s.t(x + 65, 119, t, size=19), s.circle(x + 30, 159, 10, INK), s.circle(x + 100, 159, 10, INK)
        s.line(x, 72, x, 34, GREY, 1.4, '5 4'), arrow(s, x, 46, x + 56, 46, INK, 2.4), s.t(x + 66, 51, u, size=16, anchor='start')
    s.t(112, 82, 'K', BLUE, 18), s.t(372, 80, 'f', ORANGE, 18), arrow(s, 572, 110, 664, 110, RED, 3.8), s.t(676, 116, 'F', RED, 19, 'start')
    s.save('ssg522-m3-trolleys.svg', OUT)

    s = Pic(700, 330, 'The mechanical network of the trolleys')
    s.line(50, 280, 650, 280, INK, 4), s.t(350, 306, 'the reference (the wall and the floor)', GREY, 15)
    s.line(70, 60, 270, 60, INK, 3), s.line(430, 60, 630, 60, INK, 3), s.t(70, 46, 'x1', RED, 18, 'start'), s.t(630, 46, 'x2', RED, 18, 'end')
    for x, t in ((100, 'M1'), (470, 'M2')):
        s.line(x, 60, x, 142, INK, 2.6), s.rect(x - 30, 142, 60, 50, '#cbd5e1', INK, 2), s.t(x, 173, t, size=17), s.line(x, 192, x, 280, INK, 2.6)
    coil(s, 220, 60, 280, BLUE), s.t(248, 174, 'K', BLUE, 18, 'start')
    s.path('M 270 60 L 346 60 M 346 50 L 346 70', ORANGE, 2.8), s.path('M 330 44 L 360 44 L 360 76 L 330 76 M 360 60 L 430 60', ORANGE, 2.8), s.t(346, 32, 'f', ORANGE, 18)
    s.line(590, 60, 590, 280, RED, 2.6), s.circle(590, 170, 28, '#ffffff', RED), arrow(s, 590, 188, 590, 152, RED, 3), s.t(626, 176, 'F', RED, 18, 'start')
    s.save('ssg522-m3-network.svg', OUT)

    s, k = Pic(700, 270, 'Feedback moves the pole'), 34
    plane(s, 540, 135, k, 15, 4, 3)
    for a, t, c in ((-14, 'negative feedback', GREEN), (-6, 'the plant', BLUE), (2, 'positive', RED)):
        x = 540 + a * k
        cross(s, x, 135, c), s.t(max(x, 84), 172, f'{a:+d}'.replace('-', '−').replace('+', '+'), c, 16), s.t(max(x, 84), 194, t, c, 14)
    arrow(s, 326, 104, 76, 104, GREEN, 3), arrow(s, 346, 104, 604, 104, RED, 3), s.t(200, 92, 'faster', GREEN, 15), s.t(450, 92, 'towards danger', RED, 15)
    s.save('ssg522-m3-poles.svg', OUT)

    s = Pic(640, 360, 'A step test on a motor')
    P = axes(s, 60, 295, 540, 245, (0, 15), (0, 9), range(0, 16, 3), range(0, 9, 2), 'time, seconds', 'speed, rad/s')
    curve(s, P, lambda t: 8 * (1 - exp(-t / 3)), 0, 15, BLUE, 3.4), s.line(*P(0, 8), *P(15, 8), GREY, 1.6, '6 4')
    x, y = P(3, 8 * (1 - exp(-1)))
    s.line(P(0, 0)[0], y, x, y, RED, 1.8, '5 4'), s.line(x, y, x, 295, RED, 1.8, '5 4'), s.circle(x, y, 6, RED), s.t(x + 12, y + 18, '63.2% of 8 = 5.06', RED, 15, 'start'), s.t(*P(12.5, 8.25), 'settles at 8', GREY, 14)
    s.save('ssg522-m3-step.svg', OUT)

    s = Pic(640, 350, 'The tea cools')
    P = axes(s, 60, 285, 540, 235, (0, 40), (0, 60), range(0, 41, 10), range(0, 61, 10), 'time, minutes', 'difference from the room, °C')
    curve(s, P, lambda t: 60 * exp(-t / 10), 0, 40, BLUE, 3.4)
    for t, lab in ((10 * math.log(2), '30 °C at 6.93 minutes'), (10, '22 °C at 10 minutes')):
        x, y = P(t, 60 * exp(-t / 10))
        s.circle(x, y, 6, RED), s.t(x + 14, y - 2, lab, RED, 15, 'start')
    s.save('ssg522-m3-tea.svg', OUT)


if __name__ == '__main__':
    P = check()
    papers_1(), papers_2(), papers_3()
    drawn(P)
