"""Check the three LAG-SSG 555 mock exams (Control Theory II, CCMAS), then draw their pictures.

    python3 scripts/diagrams/ccmas555_mocks.py

Run from the vault root. Papers: unilag-ccmas-systems-engineering/500l/lag-ssg-555-mock-exam-1.md to -3.md. Every response is
put back into its differential equation (solves2 from ode_lessons.py). Output: control-theory/images/c555-*.svg.
"""
from math import cos, exp, log2, pi, sin

from calculus_117 import arrow
from mock_kit import BLUE, GREEN, GREY, INK, ORANGE, RED, SKY, WOOD, Paper, Pic, axes, curve, drawn
from ode_lessons import near, solves2

OUT = 'control-theory/images'
free1 = lambda t: .8 * exp(-t) - .2 * exp(-4 * t)  # noqa: E731
forced1 = lambda t: .3 - .4 * exp(-t) + .1 * exp(-4 * t)  # noqa: E731
total1 = lambda t: .3 + .4 * exp(-t) - .1 * exp(-4 * t)  # noqa: E731
free2 = lambda t: (.5 + t) * exp(-2 * t)  # noqa: E731
forced2 = lambda t: .5 - free2(t)  # noqa: E731
shake = lambda t: 2 * sin(t) - 2 * t * exp(-t)  # noqa: E731


def laplace(f, s, n=60000, end=60):
    """The integral of f(t) e^(-st) from 0 on, by the midpoint rule."""
    h = end / n
    return h * sum(f((k + .5) * h) * exp(-s * (k + .5) * h) for k in range(n))


def check():
    m1, m2, m3 = P = [Paper(f'unilag-ccmas-systems-engineering/500l/lag-ssg-555-mock-exam-{n}.md') for n in (1, 2, 3)]
    # mock 1
    near(80, (4 + 3 + 9) * 5), m1.has('2a', '3', '15 kPa', '45'), near(12 / 6 + 12 / 3, 6), near(12 / 6, 2), m1.has('2b', '2 L/min', '4 L/min', '6 L/min')
    assert 12 / 3 == 4 and 20 / 4 == 5
    m1.has('2c', '4', '5'), near(log2(16), 4), near(log2(16) - log2(2), 3), m1.has('3a', '4 bits', '1 bit', '3 bits')
    for room, T in ((20, 35.3), (10, 34.3)):
        near(T, room + .5 * 18 * (37 - T))
    m1.has('3c', '333', '35.3', '34.3')
    near(8 / (.5 * 1 + 2), 16 / (1 + 4)), near(16 / 4 * 6, 24), m1.has('4a', '-4', '4', '24 rad/s')
    assert all(2 * s * s + 8 * s + 6 == 0 for s in (-1, -3))
    m1.has('4b', '-1', '-3')
    for s in (.7, 2):
        near(laplace(lambda t: 4 + 3 * exp(-2 * t), s), (7 * s + 8) / (s * (s + 2)), 1e-5)
    m1.has('4c', '7s+8', 'e^-1.5s')
    m1.has('5b', '8', '-6', '0.5')
    solves2(free1, (2, 10, 8), start=(.6, 0)), solves2(forced1, (2, 10, 8), lambda t: 2.4, (0, 0)), solves2(total1, (2, 10, 8), lambda t: 2.4, (.6, 0))
    for t in (0, .4, 2):
        near(free1(t) + forced1(t), total1(t))
    m1.has('6a', '0.8', '-0.2'), m1.has('6b', '0.3 m', '0.1', '-0.4'), m1.has('6c', '0.6 m', '0.3 m')
    # mock 2
    v = 16
    near(v / 10 + v / 40, 2), near(24 - 4 * 2, v), m2.has('1a', '16 V', '1.6 A', '0.4 A', '2 A', '0.125v')
    near(16 / .2, 80), near(34 - .05 * 80, 30), near(80 * .15, 12), m2.has('1b', '80 W', '30 °C', '12 °C')
    assert 24 - 8 - 15 == 1
    m2.has('1c', '23 V', '1 V')
    solves2(free2, (1, 4, 4), start=(.5, 0)), solves2(forced2, (1, 4, 4), lambda t: 2, (0, 0)), m2.has('2a', '0.5 C', '-0.5', '-1'), m2.has('2c', '2i')
    solves2(lambda t: cos(2 * t), (1, 0, 4))
    near((4 - 6 * -.2 - 20 * .1) / 2, 1.6), m2.has('3b', '2.6', '1.6'), near(.15 * 40, 6), near(.8 * 40, 32), m2.has('3c', '6 million', '32 million', '8 million')
    x1, x2 = .22, .02
    near(1500 * (x1 - x2), 300), near(1500 * (x2 - x1) + 15000 * x2, 0), m2.has('4b', '0.02 m', '0.22 m'), m2.has('4c', '24', '-6', '-4')
    near(-sum(p * log2(p) for p in (.5, .25, .25)), 1.5), near(log2(3), 1.585, 1e-3), m2.has('5a', '1.5 bits', '1.585')
    h, u = [3, 2, 1, 0], [1, 2, 0, 0]
    assert [sum(h[k] * u[n - k] for k in range(n + 1)) for n in range(4)] == [3, 8, 5, 2]
    m2.has('5b', '8', '5')
    assert 32 - 15 == 17
    m2.has('5c', '17'), near(-30 / 150, -.2), near(45 / 30, 1.5), m2.has('6a', '-0.2', '1.5 m/s'), near(6 * 2 / (1 * 4), 3), m2.has('6b', '3')
    assert all(s * s + 7 * s + 10 == 0 for s in (-2, -5))
    m2.has('6c', '-2', '-5', '2')
    # mock 3
    near(12 / 60, .2), near(12 / 4, 3), m3.has('1b', '0.2 m', '3 m/s')
    a, b = -.5 * 4 + 1, .5 * 4 - .25 * 1
    near(a, -1), near(b, 1.75), near(4 + a * .1, 3.9), near(1 + b * .1, 1.175), m3.has('2b', '-1 m/min', '1.75', '3.9 m', '1.175 m')
    for s in (.7, 2):
        near(laplace(lambda t: 2 - 2 * exp(-3 * t), s), 6 / (s * (s + 3)), 1e-5)
    m3.has('3a', '6', '2'), near(3 * 2, 6), m3.has('3c', '4 seconds', '6')
    near(log2(64), 6), m3.has('4a', '6 bits', '360 bits', '90 bits')
    assert 6 * 60 == 360 and 1.5 * 60 == 90
    solves2(shake, (1, 2, 1), lambda t: 4 * cos(t), (0, 0)), near(20 * exp(-10), .00091, 5e-3), near(exp(-10), .0000454, 1e-3)
    m3.has('5a', '2sin t', '-2'), m3.has('5b', '0.00091')
    near(60 / 300, .2), near(60 / 200, .3), near(60 / .5, 120), m3.has('6a', '0.2 m', '0.3 m', '0.5 m', '120 N/m')
    near(9 + 2.5, 5 + 6.5), m3.has('6b', '5 L/min', '6.5 L/min', '11.5')
    return P


# ------------------------------------------------------------------ drawings
def network(name, title, ground, first, between, second, w=640, h=300):
    """Two nodes above a reference line. first and second hang between their node and the reference; between joins the nodes."""
    s = Pic(w, h, title)
    top, bot, L, R = 95, 235, (50, 60 + 85 * len(first)), (w - 60 - 85 * len(second), w - 50)
    s.line(L[0], top, L[1], top, INK, 5), s.line(R[0], top, R[1], top, INK, 5), s.line(30, bot, w - 30, bot, INK, 5)
    s.t(sum(L) / 2, top - 16, 'x₁', BLUE, 20), s.t(sum(R) / 2, top - 16, 'x₂', BLUE, 20), s.t(w / 2, bot + 30, ground, GREY, 15)
    for side, els in ((L, first), (R, second)):
        for i, e in enumerate(els):
            x = side[0] + (side[1] - side[0]) * (i + .5) / len(els)
            if e == 'F':
                arrow(s, x, bot - 4, x, top + 6, RED, 4), s.t(x + 14, 170, 'F', RED, 18, 'start')
            else:
                s.line(x, top, x, bot, INK, 2.4), s.rect(x - 24, 145, 48, 40, WOOD if e[0] == 'M' else SKY if e[0] == 'K' else '#dcfce7', INK, 2), s.t(x, 171, e, size=17)
    for i, e in enumerate(between):
        y = top if len(between) == 1 else top - 26 + 52 * i
        x1, x2, m = L[1], R[0], (L[1] + R[0]) / 2
        if y != top:
            s.line(x1 + 14, top, x1 + 14, y, INK, 2.4), s.line(x2 - 14, top, x2 - 14, y, INK, 2.4)
        s.line(x1 if y == top else x1 + 14, y, x2 if y == top else x2 - 14, y, INK, 2.4), s.rect(m - 26, y - 18, 52, 36, SKY if e[0] == 'K' else '#dcfce7', INK, 2), s.t(m, y + 6, e, size=17)
    if len(between) > 1:
        s.line(L[1], top, L[1] + 14, top, INK, 2.4), s.line(R[0] - 14, top, R[0], top, INK, 2.4)
    s.save(name, OUT)


def flowgraph(name, title, nodes, forward, back, over=(), selfs=(), w=660, h=230):
    """Nodes in a row; back branches curve below, over branches curve above, self-loops sit on top."""
    s = Pic(w, h, title)
    y, X = 105 if not over else 120, {n: 45 + (w - 90) * i / (len(nodes) - 1) for i, n in enumerate(nodes)}
    for (a, b), g in zip(zip(nodes, nodes[1:]), forward):
        arrow(s, X[a] + 8, y, X[b] - 9, y, INK, 2.6), s.t((X[a] + X[b]) / 2, y - 12, g, BLUE, 17)

    def bow(a, b, g, d, c):
        x1, x2 = X[a], X[b]
        k = 1 if d > 0 else -1
        s.path(f'M {x1:.0f} {y + 9 * k} Q {(x1 + x2) / 2:.0f} {y + 2 * d} {x2:.0f} {y + 11 * k}', c, 2.6)
        q = 1 if x2 > x1 else -1
        s.path(f'M {x2 - 11 * q:.0f} {y + 14 * k} L {x2:.0f} {y + 11 * k} L {x2 - 5 * q:.0f} {y + 23 * k}', c, 2.6)
        s.t((x1 + x2) / 2, y + d + (22 if d > 0 else -10), g, c, 17)
    for a, b, g in back:
        bow(a, b, g, 52, RED)
    for a, b, g in over:
        bow(a, b, g, -62, GREEN)
    for a, g in selfs:
        s.path(f'M {X[a] - 7:.0f} {y - 9} C {X[a] - 45:.0f} {y - 70} {X[a] + 45:.0f} {y - 70} {X[a] + 7:.0f} {y - 11}', RED, 2.6)
        s.path(f'M {X[a] + 5:.0f} {y - 25} L {X[a] + 7:.0f} {y - 11} L {X[a] + 19:.0f} {y - 19}', RED, 2.6), s.t(X[a], y - 64, g, RED, 17)
    leaves, enters = {e[0] for e in back}, {e[1] for e in back}
    for n in nodes:  # keep each name clear of the red arcs
        side = 14 * ((n in leaves) - (n in enters))
        s.circle(X[n], y, 8, INK), s.t(X[n] + side, y + (48 if n in leaves & enters else 32), n, INK, 18)
    s.save(name, OUT)


def pictures():
    s = Pic(620, 420, 'A pulse is one step minus another')
    for y, up, down, c, lab in ((110, 1, 9, GREEN, 'first step'), (230, 3, 9, ORANGE, 'second step'), (350, 1, 3, BLUE, 'first − second')):
        p = axes(s, 60, y, 400, 70, (0, 5), (0, 5), range(6), (0, 4), '', '', False)
        pts = [(0, 0), (up, 0), (up, 4)] + ([(down, 4), (down, 0), (5, 0)] if down < 5 else [(5, 4)])
        s.path('M ' + ' L '.join('%.1f %.1f' % p(*q) for q in pts), c, 4), s.t(480, y - 30, lab, c, 16, 'start')
    s.t(260, 398, 'time (s), with volts on the side', GREY, 14)
    s.save('c555-m1-pulse.svg', OUT)

    network('c555-m1-lorry.svg', 'The network of a lorry and its trailer', 'the road (it does not move)', ['F', 'M₁'], ['K', 'f₁'], ['M₂', 'f₂'])
    flowgraph('c555-m1-graph.svg', 'A signal flow graph with two loops', ['R', 'x₁', 'x₂', 'C'], ['1', '2', '4'], [('x₂', 'x₁', '−3')], selfs=[('x₂', '0.5')])

    s = Pic(600, 330, 'The flap: free, forced and total')
    p = axes(s, 60, 275, 420, 230, (0, 5), (0, .7), range(6), (0, .3, .6), 'time (s)', 'metres')
    for f, c, w, lab, y in ((free1, GREEN, 2.6, 'free', .07), (forced1, ORANGE, 2.6, 'forced', .235), (total1, BLUE, 4, 'total', .335)):
        curve(s, p, f, 0, 5, c, w), s.t(490, p(0, y)[1] + 5, lab, c, 16, 'start')
    s.save('c555-m1-flap.svg', OUT)

    s = Pic(600, 330, 'The charge: free, forced and total')
    p = axes(s, 60, 275, 420, 230, (0, 4), (0, .6), range(5), (0, .25, .5), 'time (s)', 'coulombs')
    for f, c, w in ((free2, GREEN, 2.8), (forced2, ORANGE, 2.8), (lambda t: free2(t) + forced2(t), BLUE, 4)):
        curve(s, p, f, 0, 4, c, w)
    s.t(490, p(0, .5)[1] + 5, 'total', BLUE, 16, 'start'), s.t(*p(2.4, .1), 'free', GREEN, 16), s.t(*p(2.4, .38), 'forced', ORANGE, 16)
    s.save('c555-m2-charge.svg', OUT)

    network('c555-m2-bus.svg', 'The network of one corner of a bus', 'the road (it does not move)', ['F', 'M₁'], ['K₁', 'f'], ['M₂', 'K₂'])
    flowgraph('c555-m2-graph.svg', 'A signal flow graph with two loops apart', ['R', 'a', 'b', 'c', 'd', 'C'], ['1', '3', '2', '4', '1'], [('b', 'a', '−2'), ('d', 'c', '−1')])

    s = Pic(560, 300, 'Two poles and a zero')
    X = lambda v: 430 + 75 * v  # noqa: E731
    s.rect(40, 25, 390, 240, '#ecfdf5'), s.line(40, 145, 530, 145, INK, 2), s.line(430, 25, 430, 265, INK, 2), s.t(543, 150, 'σ', INK, 17), s.t(446, 36, 'jω', INK, 16, 'start')
    for v in range(-5, 2):
        s.line(X(v), 141, X(v), 149, INK, 1.4), v and s.text(X(v), 172, str(v).replace('-', '−'), size=14)
    for v in (-1, -4):
        s.line(X(v) - 10, 135, X(v) + 10, 155, RED, 4), s.line(X(v) - 10, 155, X(v) + 10, 135, RED, 4), s.t(X(v), 120, 'pole', RED, 16)
    s.add(f'<circle cx="{X(-2)}" cy="145" r="10" fill="none" stroke="{BLUE}" stroke-width="4"/>'), s.t(X(-2), 120, 'zero', BLUE, 16), s.t(140, 50, 'stable side', GREEN, 15)
    s.save('c555-m2-splane.svg', OUT)

    network('c555-m3-door.svg', 'The network of a door pulled through a damper', 'the wall (it does not move)', ['F'], ['f'], ['M', 'K'])
    flowgraph('c555-m3-graph.svg', 'Read the equations from this graph', ['R', 'a', 'b', 'c', 'C'], ['2', '3', '−4', '1'], [('b', 'a', '−1'), ('c', 'b', '0.5')], over=[('a', 'C', '1')], h=250)

    s = Pic(800, 290, 'How a drone holds its height')
    y = 110
    for x, w, a, b, c in ((190, 110, 'computer', 'controller', WOOD), (375, 95, 'rotors', 'actuator', WOOD), (570, 95, 'drone', 'plant', SKY)):
        s.rect(x, y - 32, w, 64, c, INK, 2), s.t(x + w / 2, y - 2, a, size=16), s.t(x + w / 2, y + 19, b, GREY, 13.5)
    s.ball(125, y, 15, None, '#ffffff'), s.t(125, y + 6, '+', size=17), s.t(108, y + 32, '−', RED, 20)
    for x1, x2, lab, sub in ((10, 108, '20 m', 'reference'), (142, 188, 'error', ''), (302, 373, 'command', ''), (472, 568, 'thrust', ''), (667, 785, 'height (output)', '')):
        arrow(s, x1, y, x2, y, INK, 2.6), s.t((x1 + x2) / 2 - 2, y - 14, lab, BLUE, 14), sub and s.t((x1 + x2) / 2 - 2, y + 22, sub, GREY, 13)
    arrow(s, 617, 25, 617, y - 35, RED, 3), s.t(630, 42, 'wind (disturbance)', RED, 15, 'start')
    s.rect(330, 205, 130, 60, '#dcfce7', INK, 2), s.t(395, 232, 'barometer', size=16), s.t(395, 252, 'sensor', GREY, 13.5)
    s.line(740, y, 740, 235, INK, 2.6), arrow(s, 740, 235, 463, 235, INK, 2.6), s.line(330, 235, 125, 235, INK, 2.6), arrow(s, 125, 235, 125, y + 18, INK, 2.6), s.t(225, 226, 'measured height', BLUE, 14)
    s.save('c555-m3-drone.svg', OUT)

    s = Pic(620, 320, 'The motion and its steady part')
    p = axes(s, 60, 265, 470, 215, (0, 4 * pi), (-2.4, 2.4), (0, pi, 2 * pi, 3 * pi, 4 * pi), (-2, 0, 2), 'time (s)', 'mm', fx=lambda v: f'{v:.1f}')
    curve(s, p, lambda t: 2 * sin(t), 0, 4 * pi, '#fdba74', 6), curve(s, p, shake, 0, 4 * pi, BLUE, 2.8)
    s.t(*p(1.9, 2.15), '2 sin t', ORANGE, 16, 'start'), s.t(*p(1.55, -1.1), 'whole motion', BLUE, 15)
    s.save('c555-m3-shake.svg', OUT)


if __name__ == '__main__':
    P = check()
    Pic.subscripts = False
    pictures()
    drawn(P)
