"""Draw the pictures added when the SSG 531 control lessons were rewritten in simple words, and
check every number their worked steps print.

    python3 scripts/diagrams/control_ssg531.py      # run from the vault root

Lessons so far: 87, 89, 91 (2026-12-22). Output: control-theory/images/ssg531-*.svg.
The older pictures of these lessons are in control_theory.py (fig_30 to fig_32) and
control_sweep.py (two_views to tunnel_load).
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from svgkit import INK, Svg  # noqa: E402
from maths_sweep import BLUE, GREEN, GREY, LIGHT, ORANGE, PURPLE, RED, Plot, arrow  # noqa: E402
from control_sweep import (OUT, capacitor, close, inductor, label, mv, path_xy, pend, plane,  # noqa: E402
                           resistor, sim, source, wire)
from control_theory import TD_H, TD_HP, eig2, td_equilibria  # noqa: E402


def quad(tr, det):
    """(trace, det) -> the square root's inside, then both eigenvalues, by the quadratic formula."""
    d = tr * tr - 4 * det
    return d, (tr + math.sqrt(d)) / 2 if d >= 0 else None, (tr - math.sqrt(d)) / 2 if d >= 0 else None


# ---------------- lesson 87 ----------------

def pendulum_states():
    s = Svg(700, 300, 'The pendulum and its two states. Left: a ball on a rod, swung to the right. x1 is the angle from '
                      'hanging straight down, x2 is how fast that angle changes, and gravity pulls the ball down. Right: '
                      'the two places it can rest, hanging down (x1 = 0) and balanced upright (x1 = pi)')
    px, py, L, th = 170, 50, 170, math.radians(38)
    s.line(px - 45, py, px + 45, py, INK, 3)
    s.line(px, py, px, py + 200, GREY, 1.5, '5 4')
    bx, by = px + L * math.sin(th), py + L * math.cos(th)
    s.line(px, py, bx, by, INK, 3)
    s.circle(bx, by, 14, BLUE)
    r = 70
    s.path(f'M {px} {py + r} A {r} {r} 0 0 0 {px + r * math.sin(th):.1f} {py + r * math.cos(th):.1f}', PURPLE, 2.5)
    label(s, px + 30, py + 98, 'x₁', PURPLE, 17)
    arrow(s, bx + 12, by - 10, bx + 12 + 48 * math.cos(th), by - 10 - 48 * math.sin(th), ORANGE, 2.5)
    label(s, bx + 58, by - 48, 'x₂', ORANGE, 17)
    arrow(s, bx, by + 16, bx, by + 62, RED, 2.5)
    label(s, bx + 10, by + 48, 'gravity', RED, 12, 'start')
    label(s, 170, 285, 'x₁: angle in radians     x₂: speed of the angle', INK, 12, 'middle', 'normal')
    for cx, up, col, t1, t2 in ((450, False, GREEN, 'hanging down', 'x₁ = 0'), (600, True, RED, 'balanced upright', 'x₁ = π')):
        y0 = 150
        y1 = y0 - 85 if up else y0 + 85
        s.line(cx, y0, cx, y1, INK, 3)
        s.circle(cx, y0, 5, INK)
        s.circle(cx, y1, 12, col)
        label(s, cx, 268, t1, col, 13)
        label(s, cx, 286, t2, col, 13)
    s.save('ssg531-pendulum-states.svg', OUT)


def one_arrow():
    f = lambda x: [2 * x[0] ** 2, x[1]]
    assert f([1, 1]) == [2, 1] and (1 + 2, 1 + 1) == (3, 2)
    s = Svg(700, 300, 'The arrow of f = (2 x1 squared, x2) at the point (1, 1) is (2, 1): 2 to the right and 1 up, so it '
                      'points to (3, 2). The curve through (1, 1) runs along the arrow at that point, with slope 1/2')
    pp = plane(s, 60, 265, 400, 230, (0, 4), (0, 2.6))
    for t in (1, 2, 3):
        label(s, pp.X(t), pp.Y(0) + 17, str(t), GREY, 11)
    for t in (1, 2):
        label(s, pp.X(0) - 10, pp.Y(t) + 4, str(t), GREY, 11)
    _, a = sim(f, [1.0, 1.0], 0.375, 400)
    _, b = sim(lambda x: [-v for v in f(x)], [1.0, 1.0], 0.9, 400)
    assert close(a[-1][0], 4.0, 1e-3)                    # x1 = 1/(1 - 2t)
    path_xy(pp, b[::-1] + a, BLUE, 2.5)
    s.line(pp.X(1), pp.Y(1), pp.X(3), pp.Y(1), GREY, 1.5, '5 4')
    s.line(pp.X(3), pp.Y(1), pp.X(3), pp.Y(2), GREY, 1.5, '5 4')
    arrow(s, pp.X(1), pp.Y(1), pp.X(3), pp.Y(2), ORANGE, 3)
    pp.dot(1, 1, RED, 5)
    label(s, pp.X(1), pp.Y(1) + 20, '(1, 1)', RED, 12)
    label(s, pp.X(3), pp.Y(2) - 10, '(3, 2)', ORANGE, 12)
    label(s, pp.X(2), pp.Y(1) + 18, '2 to the right', GREY, 12)
    label(s, pp.X(3) + 8, pp.Y(1.5) + 4, '1 up', GREY, 12, 'start')
    label(s, 490, 110, 'orange: the arrow (2, 1)', ORANGE, 12.5, 'start')
    label(s, 490, 135, 'blue: the real path', BLUE, 12.5, 'start')
    label(s, 490, 160, 'they agree at (1, 1)', INK, 12.5, 'start', 'normal')
    s.save('ssg531-one-arrow.svg', OUT)


def small_step():
    s = Svg(700, 260, 'A tiny step along a trajectory. In a tiny time dt the state moves f1 times dt to the right and f2 '
                      'times dt up. The slope is up over right, so dt cancels and the slope is f2 over f1')
    x0, y0, x1, y1 = 110, 200, 370, 70
    s.path(f'M 50 215 Q 90 210 {x0} {y0} Q 240 135 {x1} {y1} Q 400 55 425 30', BLUE, 2.5)
    s.line(x0, y0, x1, y0, GREY, 2, '6 4')
    s.line(x1, y0, x1, y1, GREY, 2, '6 4')
    s.circle(x0, y0, 5, RED)
    s.circle(x1, y1, 5, RED)
    label(s, 95, 190, 'now', RED, 12, 'end')
    label(s, 380, 90, 'a moment later', RED, 12, 'start')
    label(s, 240, 222, 'right: f₁ × Δt', INK, 14)
    label(s, 380, 145, 'up: f₂ × Δt', INK, 14, 'start')
    label(s, 500, 185, 'slope = up ÷ right', PURPLE, 14, 'start')
    label(s, 500, 210, '= f₂ ÷ f₁', PURPLE, 14, 'start')
    s.save('ssg531-small-step.svg', OUT)


# ---------------- lesson 89 ----------------

def eigen_arrows():
    A = [[-3, 2], [2, -3]]
    assert mv(A, [1, 1]) == [-1, -1] and mv(A, [1, -1]) == [-5, 5] and mv(A, [1, 0]) == [-3, 2]
    assert quad(-6, 5) == (16, -1.0, -5.0)               # the lesson's quadratic: -6, 5 -> 16 -> -1, -5
    s = Svg(760, 290, 'The matrix (-3 2; 2 -3) at three points. At (1, 1) it gives (-1, -1): straight back along the same '
                      'line, so that line is an eigenvector with eigenvalue -1. At (1, -1) it gives (-5, 5): the same '
                      'line, five times as long, eigenvalue -5. At (1, 0) it gives (-3, 2): off the line, not an eigenvector')
    for i, (v, col, t1, t2) in enumerate((([1, 1], BLUE, 'eigenvector', '(−1, −1) = −1 × (1, 1)'),
                                          ([1, -1], ORANGE, 'eigenvector', '(−5, 5) = −5 × (1, −1)'),
                                          ([1, 0], RED, 'not an eigenvector', '(−3, 2): it leaves the line'))):
        w = mv(A, v)
        pp = plane(s, 20 + 250 * i, 230, 220, 200, (-5.5, 5.5), (-5, 5))
        n = 6
        s.line(pp.X(-n * v[0] * .85), pp.Y(-n * v[1] * .8), pp.X(n * v[0] * .85), pp.Y(n * v[1] * .8), LIGHT, 5)
        arrow(s, pp.X(0), pp.Y(0), pp.X(w[0]), pp.Y(w[1]), col, 3)
        pp.dot(v[0], v[1], INK, 5)
        label(s, pp.X(v[0]) + 9, pp.Y(v[1]) + (14 if v[1] <= 0 else 4), f'({v[0]}, {v[1]})'.replace('-', '−'), INK, 12, 'start')
        label(s, 130 + 250 * i, 256, t2, col, 12.5)
        label(s, 130 + 250 * i, 276, t1, col, 12.5, 'middle', 'normal')
    s.save('ssg531-eigen-arrows.svg', OUT)


def fast_and_slow():
    s = Svg(720, 270, 'The two parts of a stable node, both starting at 1. The slow part, e to the minus t, is still 0.37 '
                      'after 1 second. The fast part, e to the minus 5t, is already down to 0.01')
    assert round(math.exp(-1), 2) == 0.37 and round(math.exp(-5), 2) == 0.01
    pl = Plot(s, 70, 220, 380, 180, (0, 3), (0, 1.1))
    pl.axes(xt=(0, 1, 2, 3), yt=(0, 0.5, 1), xl='time t (s)')
    pl.curve(lambda x: math.exp(-x), BLUE, 0, 3)
    pl.curve(lambda x: math.exp(-5 * x), ORANGE, 0, 3)
    pl.dot(1, math.exp(-1), BLUE)
    pl.dot(1, math.exp(-5), ORANGE)
    label(s, 480, 90, 'slow: λ₁ = −1', BLUE, 13, 'start')
    label(s, 480, 108, '0.37 left after 1 second', BLUE, 12, 'start', 'normal')
    label(s, 480, 145, 'fast: λ₂ = −5', ORANGE, 13, 'start')
    label(s, 480, 163, '0.01 left after 1 second', ORANGE, 12, 'start', 'normal')
    s.save('ssg531-fast-and-slow.svg', OUT)


def polar_spiral():
    a, b = -0.2, 1.0
    f = lambda z: [a * z[0] - b * z[1], b * z[0] + a * z[1]]
    ts, xs = sim(f, [1.0, 0.0], 14.0, 4000)
    for t, x in list(zip(ts, xs))[::500]:
        assert close(math.hypot(*x), math.exp(a * t), 1e-6)          # r = r0 e^(alpha t)
    s = Svg(700, 300, 'A point on a spiral, described by r and theta. r is its distance from the origin and theta is the '
                      'angle it has turned. With alpha = -0.2 the distance shrinks as the angle turns, so it spirals in')
    pp = plane(s, 60, 280, 330, 260, (-1.15, 1.15), (-0.95, 0.95), 'z₁', 'z₂')
    path_xy(pp, xs, BLUE, 2.2, arrow_at=0.4)
    x = min(zip(ts, xs), key=lambda q: abs(q[0] - 0.9))[1]
    s.line(pp.X(0), pp.Y(0), pp.X(x[0]), pp.Y(x[1]), PURPLE, 2.5)
    pp.dot(x[0], x[1], RED, 5)
    label(s, pp.X(x[0] / 2) - 10, pp.Y(x[1] / 2) - 6, 'r', PURPLE, 17, 'end')
    R = 40
    th = math.atan2(x[1], x[0])
    s.path(f'M {pp.X(0) + R:.1f} {pp.Y(0):.1f} A {R} {R} 0 0 0 {pp.X(0) + R * math.cos(math.atan2(pp.Y(0) - pp.Y(x[1]), pp.X(x[0]) - pp.X(0))):.1f} '
           f'{pp.Y(0) - R * math.sin(math.atan2(pp.Y(0) - pp.Y(x[1]), pp.X(x[0]) - pp.X(0))):.1f}', ORANGE, 2.5)
    label(s, pp.X(0) + 52, pp.Y(0) - 16, 'θ', ORANGE, 17)
    label(s, 430, 110, 'r: distance from the origin', PURPLE, 13, 'start')
    label(s, 430, 135, 'θ: angle it has turned', ORANGE, 13, 'start')
    label(s, 430, 175, 'here α = −0.2 and β = 1:', INK, 12.5, 'start', 'normal')
    label(s, 430, 195, 'r shrinks while θ grows', INK, 12.5, 'start', 'normal')
    assert 0 < th < math.pi / 2
    s.save('ssg531-polar-spiral.svg', OUT)


def repeated():
    s = Svg(700, 330, 'Two stable nodes with the same eigenvalue twice, -1 and -1. Left, k = 0: every path is a straight '
                      'line into the origin, a star node. Right, k = 1: every path bends round and enters along the one '
                      'eigenvector, the horizontal axis, a degenerate node')
    for i, k in enumerate((0, 1)):
        pp = plane(s, 40 + 340 * i, 310, 280, 260, (-2, 2), (-2, 2), 'z₁', 'z₂')
        if k:
            s.line(pp.X(-2), pp.Y(0), pp.X(2), pp.Y(0), ORANGE, 3)
        for d in range(0, 360, 30):
            x0 = [1.85 * math.cos(math.radians(d)), 1.85 * math.sin(math.radians(d))]
            ts, xs = sim(lambda z: [-z[0] + k * z[1], -z[1]], x0, 7.0, 210)
            e = math.exp(-ts[-1])
            assert close(xs[-1][0], e * (x0[0] + k * x0[1] * ts[-1]), 1e-5) and close(xs[-1][1], x0[1] * e, 1e-5)
            path_xy(pp, xs, BLUE, 1.8, arrow_at=0.05)
        pp.dot(0, 0, RED, 4)
        label(s, 180 + 340 * i, 32, ['k = 0: star node', 'k = 1: degenerate node'][i], INK, 14)
    s.save('ssg531-repeated-eigenvalues.svg', OUT)


def zero_eigen():
    s = Svg(700, 330, 'Portraits with a zero eigenvalue. The green line is a whole line of equilibria. Left: eigenvalues 0 '
                      'and -1, every path drops straight onto the line and stops. Right: both eigenvalues 0, every path '
                      'off the line slides along beside it for ever, to the right above the line and to the left below it')
    for i in (0, 1):
        pp = plane(s, 40 + 340 * i, 310, 280, 260, (-2, 2), (-2, 2), 'z₁', 'z₂')
        s.line(pp.X(-2), pp.Y(0), pp.X(2), pp.Y(0), GREEN, 5)
        if i == 0:
            for c in (-1.6, -0.8, 0.8, 1.6):
                for y in (1.8, -1.8):
                    arrow(s, pp.X(c), pp.Y(y), pp.X(c), pp.Y(y * 0.12), BLUE, 2)
        else:
            for y in (1.6, 1.0, 0.5, -0.5, -1.0, -1.6):
                arrow(s, pp.X(-0.9 * abs(y) if y > 0 else 0.9 * abs(y)), pp.Y(y),
                      pp.X(0.9 * y), pp.Y(y), BLUE, 2)            # length grows with |z2|: speed = z2
        label(s, 180 + 340 * i, 32, ['eigenvalues 0 and −1', 'both eigenvalues 0'][i], INK, 14)
    s.save('ssg531-zero-eigenvalues.svg', OUT)


# ---------------- lesson 91 ----------------

def pendulum_working():
    d = 0.5 ** 2 - 4 * 10                                # bottom: lam^2 + 0.5 lam + 10
    assert d == -39.75 and round(math.sqrt(-d), 3) == 6.305 and round(math.sqrt(-d) / 2, 2) == 3.15
    d, a, b = quad(-0.5, -10)                            # top: lam^2 + 0.5 lam - 10
    assert d == 40.25 and round(math.sqrt(d), 3) == 6.344 and (round(a, 2), round(b, 2)) == (2.92, -3.42)
    assert close((-0.5 + 6.344) / 2, 2.922, 1e-9) and close((-0.5 - 6.344) / 2, -3.422, 1e-9)


def pendulum_settles():
    ts, xs = sim(pend(0.5), [0.5, 0.0], 12.0, 3000)
    ups = [t for t, a, b in zip(ts, xs, xs[1:]) if a[0] < 0 <= b[0]]
    T = ups[1] - ups[0]
    assert round(2 * math.pi / 3.15, 1) == 2.0 and round(T, 1) == 2.0 and abs(xs[-1][0]) < 0.05
    assert all(abs(x[0]) <= 0.51 * math.exp(-0.25 * t) + 0.01 for t, x in zip(ts, xs))
    s = Svg(720, 270, 'The pendulum with friction let go from 0.5 radians. It swings once every 2 seconds, which comes from '
                      'the 3.15 in the eigenvalue, and each swing is smaller, which comes from the minus 0.25')
    pl = Plot(s, 70, 220, 400, 180, (0, 12), (-0.6, 0.6))
    pl.axes(xt=(0, 2, 4, 6, 8, 10, 12), yt=(-0.5, 0, 0.5), xl='time (s)', yl='angle x₁ (rad)')
    s.line(pl.X(0), pl.Y(0), pl.X(12), pl.Y(0), GREY, 1)
    for sg in (1, -1):
        pl.curve(lambda t: sg * 0.5 * math.exp(-0.25 * t), ORANGE, 0, 12, w=1.8)
    s.path('M ' + ' L '.join(f'{pl.X(t):.1f} {pl.Y(x[0]):.1f}' for t, x in list(zip(ts, xs))[::10]), PURPLE, 2.5)
    label(s, 490, 95, '−0.25: the swings die away', ORANGE, 12.5, 'start')
    label(s, 490, 113, '(orange: e to the −0.25t)', ORANGE, 11.5, 'start', 'normal')
    label(s, 490, 150, '3.15: how fast it swings', PURPLE, 12.5, 'start')
    label(s, 490, 168, 'one swing every 2 seconds', PURPLE, 11.5, 'start', 'normal')
    s.save('ssg531-pendulum-settles.svg', OUT)


def tunnel_working():
    R, C, L, V = 1.5, 2.0, 5.0, 1.2                      # kOhm, pF, uH, V; time ns, current mA
    assert 1 / C == 0.5 and 1 / L == 0.2                 # mA/pF = V/ns; V/uH = mA/ns
    x = 0.0626
    assert round(td_equilibria()[0][0], 4) == x
    t = [17.76, -207.58 * x, 688.86 * x ** 2, -905.24 * x ** 3, 418.6 * x ** 4]
    assert [round(v, 2) for v in t] == [17.76, -12.99, 2.7, -0.22, 0.01], t
    assert round(sum(t), 2) == 7.25 and round(17.76 - 12.99 + 2.70 - 0.22 + 0.01, 2) == 7.26
    a = -3.62
    assert round(-0.5 * TD_HP(td_equilibria()[0][0]), 2) == a
    tr, det = a - 0.3, a * -0.3 - 0.5 * -0.2
    assert round(tr, 2) == -3.92 and round(det, 3) == 1.186
    d, l1, l2 = quad(tr, det)
    assert round(tr * tr, 4) == 15.3664 and round(4 * det, 3) == 4.744 and round(d, 4) == 10.6224
    assert round(math.sqrt(d), 2) == 3.26 and (round(l1, 2), round(l2, 2)) == (-0.33, -3.59)
    rows = []
    for x1, _ in td_equilibria():
        a = -0.5 * TD_HP(x1)
        l = sorted(round(z.real, 2) for z in eig2(a, 0.5, -0.2, -0.3))
        rows.append((round(a, 2), l))
    assert rows == [(-3.62, [-3.59, -0.33]), (1.82, [-0.25, 1.77]), (-1.44, [-1.34, -0.4])]
    for x1, x2 in ((0.063, 0.758), (0.285, 0.610), (0.884, 0.210)):
        assert close(TD_H(x1), x2, 0.004) and close((1.2 - x1) / 1.5, x2, 0.001)


def tunnel_circuit():
    s = Svg(700, 280, 'The tunnel-diode circuit. A 1.2 V supply u feeds a 1.5 kilo-ohm resistor R and a 5 microhenry '
                      'inductor L in a line. The current through them is x2. They feed a 2 picofarad capacitor C and the '
                      'tunnel diode side by side. The voltage across both is x1, and the diode takes current h(x1)')
    t, b = 70, 230
    source(s, 100, t, b, 'u = 1.2 V')
    wire(s, 100, t, 140, t)
    resistor(s, 140, t, 240, t)
    inductor(s, 240, t, 350, t)
    wire(s, 350, t, 560, t)
    wire(s, 100, b, 560, b)
    capacitor(s, 430, t, 430, b, BLUE)
    s.line(560, t, 560, 135, INK, 2)
    s.line(560, 165, 560, b, INK, 2)
    s.path('M 545 135 L 575 135 L 560 163 Z', PURPLE, 2, '#ede9fe')
    s.path('M 548 159 L 548 165 L 572 165 L 572 159', PURPLE, 2.5)
    label(s, 190, t - 18, 'R = 1.5 kΩ', INK, 12.5)
    label(s, 295, t - 18, 'L = 5 μH', INK, 12.5)
    arrow(s, 360, t - 14, 405, t - 14, ORANGE, 2.5)
    label(s, 382, t - 24, 'x₂', ORANGE, 15)
    label(s, 412, 172, 'C = 2 pF', BLUE, 12.5, 'end')
    arrow(s, 480, b - 15, 480, t + 15, RED, 2)
    label(s, 488, 156, 'x₁', RED, 15, 'start')
    label(s, 585, 146, 'tunnel diode', PURPLE, 12.5, 'start')
    label(s, 585, 164, 'current h(x₁)', PURPLE, 12.5, 'start', 'normal')
    s.save('ssg531-tunnel-circuit.svg', OUT)


def centre_tips():
    s = Svg(760, 300, 'One linearisation, three different answers. For mu = 1 the path spirals into the origin. For mu = 0 '
                      'it goes round the same circle for ever. For mu = -1 it spirals away. The Jacobian at the origin is '
                      'the same in all three')
    for i, mu in enumerate((1, 0, -1)):
        f = lambda x: [-x[1] - mu * x[0] * (x[0] ** 2 + x[1] ** 2), x[0] - mu * x[1] * (x[0] ** 2 + x[1] ** 2)]
        r0, T = (0.95, 25.0) if mu == 1 else (0.6, 6.3) if mu == 0 else (0.25, 7.45)
        ts, xs = sim(f, [r0, 0.0], T, 6000)
        want = r0 / math.sqrt(1 + 2 * mu * r0 ** 2 * T)          # r' = -mu r^3 solved
        assert close(math.hypot(*xs[-1]), want, 1e-3), (mu, math.hypot(*xs[-1]), want)
        pp = plane(s, 20 + 250 * i, 270, 220, 220, (-1.05, 1.05), (-1.05, 1.05))
        col = (GREEN, GREY, RED)[i]
        path_xy(pp, xs, col, 2.2, arrow_at=0.12 if mu >= 0 else 0.8)
        pp.dot(0, 0, INK, 4)
        label(s, 130 + 250 * i, 26, ('μ = 1: spirals in', 'μ = 0: circles for ever', 'μ = −1: spirals out')[i], col, 13.5)
    label(s, 380, 292, 'same Jacobian at the origin, eigenvalues +j and −j, every time', INK, 12.5, 'middle', 'normal')
    s.save('ssg531-centre-tips.svg', OUT)


if __name__ == '__main__':
    n = 0
    for fn in (pendulum_states, one_arrow, small_step, eigen_arrows, fast_and_slow, polar_spiral, repeated, zero_eigen,
               pendulum_working, pendulum_settles, tunnel_working, tunnel_circuit, centre_tips):
        fn()
        n += 1
    print(n, 'checks passed')
