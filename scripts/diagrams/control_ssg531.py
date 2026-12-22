"""Draw the pictures added when the SSG 531 control lessons were rewritten in simple words, and
check every number their worked steps print.

    python3 scripts/diagrams/control_ssg531.py      # run from the vault root

Lessons so far: 87, 89, 91, 105, 93, 95, 97, 107, 108, 109, 110 (2026-12-22). Output: control-theory/images/ssg531-*.svg.
The older pictures of these lessons are in control_theory.py (fig_30 to fig_34) and
control_sweep.py (two_views to bendixson_examples, and lyap_bowl to gd_steps); 97 and 107 to 110's are in
control_wave34.py (lesson56, lesson107_decomposition, lesson61, lesson62, lesson63).
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from svgkit import INK, Svg  # noqa: E402
from maths_sweep import BLUE, GREEN, GREY, LIGHT, ORANGE, PURPLE, RED, Plot, arrow  # noqa: E402
from control_sweep import (OUT, capacitor, close, contour, inductor, label, lyap_solve2, mv, path_xy, pend, plane,  # noqa: E402
                           resistor, sim, source, wire)
from control_theory import TD_H, TD_HP, eig2, pb_f, polar_sys, td_equilibria  # noqa: E402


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


# ---------------- lesson 105 ----------------

def lyapunov_working():
    """Every number in lesson 105's steps and quiz answers."""
    A, P = [[0, 1], [-2, -3]], lyap_solve2([[0, 1], [-2, -3]])
    assert quad(-3, 2) == (1, -1.0, -2.0)
    p1, p2, p3 = P[0][0], P[0][1], P[1][1]
    assert all(close(a, b, 1e-12) for a, b in ((p1, 1.25), (p2, 0.25), (p3, 0.25)))
    PA = [[-2 * p2, p1 - 3 * p2], [-2 * p3, p2 - 3 * p3]]         # the lesson's PA in letters
    for i in range(2):
        for j in range(2):
            assert close(PA[i][j], sum(P[i][k] * A[k][j] for k in range(2)), 1e-12)
            assert close(PA[i][j] + PA[j][i], -1 if i == j else 0, 1e-12)
    assert close(p1 * p3 - p2 * p2, 0.25, 1e-12) and 1.25 * 0.25 == 0.3125 and 0.25 ** 2 == 0.0625
    V = lambda a, b: p1 * a * a + 2 * p2 * a * b + p3 * b * b
    assert V(1, 1) == 2 and (mv(A, [1, 1]) == [1, -5])
    assert 2.5 * 1 * 1 + 0.5 * (1 * 1 + 1 * -5) + 0.5 * 1 * -5 == -2      # V dot at (1, 1), equal to -(1 + 1)
    d, big, small = quad(1.5, 0.25)                               # eigenvalues of P
    assert d == 1.25 and round(math.sqrt(d), 3) == 1.118 and round(big, 3) == 1.309
    assert round(2 * 1.309, 3) == 2.618 and round(1 / 2.618, 2) == 0.38
    for a, q in ((-3, 1),):
        assert close(-q / (2 * a), 1 / 6, 1e-12)
    assert close(-1 / (0.5 ** 2 - 1), 4 / 3, 1e-12) and 2 / 4 == 0.5 and 2 / 10 == 0.2
    B = [[1.5, 0.5], [0.5, 1.0]]
    assert all(close(x, y, 1e-12) for x, y in zip(sum(lyap_solve2([[0, 1], [-1, -1]]), []), sum(B, [])))


def energy_bowl():
    f = lambda x: mv([[0, 1], [-1, -1]], x)
    V = lambda x: 1.5 * x[0] ** 2 + x[0] * x[1] + x[1] ** 2
    ts, xs = sim(f, [2.0, 0.0], 8.0, 1600)
    v = [V(x) for x in xs]
    assert v[0] == 6 and all(b < a for a, b in zip(v, v[1:])) and v[-1] < 0.01
    s = Svg(740, 290, 'Energy that only falls. Left: a ball rolling down inside a bowl, where V is the height and V is 0 at '
                      'the bottom. Right: V against time for a system that settles. It starts at 6 and always goes down, so '
                      'its slope V dot is always negative')
    pb = Plot(s, 40, 235, 260, 180, (-2.1, 2.1), (0, 4.4))
    pb.curve(lambda x: x * x, BLUE, -2.05, 2.05, w=3)
    for x, o in ((-1.75, 1), (-1.1, 1), (0, 1)):
        s.circle(pb.X(x) + (8 if x else 0), pb.Y(x * x) - 9, 9, ORANGE)
    arrow(s, pb.X(-1.75) + 24, pb.Y(3.0) - 8, pb.X(-1.1) + 12, pb.Y(1.5) - 12, INK, 2)
    label(s, 170, 258, 'bottom: V = 0', INK, 12.5)
    label(s, 170, 30, 'V is the height in the bowl', BLUE, 13)
    pl = Plot(s, 390, 235, 300, 180, (0, 8), (0, 6.5))
    pl.axes(xt=(0, 2, 4, 6, 8), yt=(0, 2, 4, 6), xl='time (s)')
    s.path('M ' + ' L '.join(f'{pl.X(t):.1f} {pl.Y(y):.1f}' for t, y in list(zip(ts, v))[::10]), PURPLE, 2.8)
    label(s, 540, 30, 'V against time: only downhill', PURPLE, 13)
    label(s, pl.X(2.4), pl.Y(3.2), 'the slope is V̇, and it', INK, 12, 'start', 'normal')
    label(s, pl.X(2.4), pl.Y(3.2) + 18, 'is always negative', INK, 12, 'start', 'normal')
    s.save('ssg531-energy-bowl.svg', OUT)


def leftover_shrinks():
    k = 2.618
    s = Svg(740, 300, 'Why the leftover loses near the origin. The good part, r squared, pulls the energy down. The leftover '
                      'can push it up by at most 2.618 r cubed. Below r = 0.38 the good part is bigger; above it the '
                      'leftover could be')
    r0 = 1 / k
    assert round(r0, 2) == 0.38 and close(r0 ** 2, k * r0 ** 3, 1e-12)
    pl = Plot(s, 70, 245, 400, 200, (0, 0.6), (0, 0.5))
    s.rect(pl.X(0), pl.Y(0.5), pl.X(r0) - pl.X(0), 200, GREEN, opacity=0.12)
    pl.axes(xt=(0, 0.1, 0.2, 0.3, 0.38, 0.5, 0.6), yt=(0, 0.1, 0.2, 0.3, 0.4, 0.5), xl='distance from the origin, r')
    pl.curve(lambda r: r * r, BLUE, 0, 0.6)
    pl.curve(lambda r: k * r ** 3, RED, 0, 0.575)
    pl.dot(r0, r0 ** 2, INK, 5)
    label(s, 490, 90, 'blue: the good part, r²', BLUE, 12.5, 'start')
    label(s, 490, 108, '(pulls the energy down)', BLUE, 12, 'start', 'normal')
    label(s, 490, 143, 'red: the most the leftover', RED, 12.5, 'start')
    label(s, 490, 161, 'can push up, 2.618r³', RED, 12.5, 'start')
    label(s, 490, 196, 'green: blue wins for sure,', GREEN, 12.5, 'start')
    label(s, 490, 214, 'so the energy must fall', GREEN, 12.5, 'start')
    s.save('ssg531-leftover-shrinks.svg', OUT)


def downhill():
    g = lambda x: [2 * x[0], 4 * x[1]]                            # P = x1^2 + 2 x2^2
    P = lambda a, b: a * a + 2 * b * b
    assert g([1, 1]) == [2, 4] and 2 ** 2 + 4 ** 2 == 20
    s = Svg(720, 320, 'A gradient system on the valley P = x1² + 2 x2². The ellipses join points of equal height. Every path '
                      'runs straight downhill, crossing each ellipse at a right angle, and ends at the lowest point')
    pp = plane(s, 50, 300, 380, 270, (-2.1, 2.1), (-1.5, 1.5))
    for c in (0.3, 1, 2.2, 4):
        contour(pp, P, c, BLUE, 1.4)
    for x0 in ([1.9, 0.6], [1.2, 1.2], [-1.0, 1.25], [-1.9, 0.45], [-1.4, -1.0], [0.8, -1.3], [1.8, -0.7]):
        _, xs = sim(lambda x: [-v for v in g(x)], x0, 5.0, 1000)
        assert math.hypot(*xs[-1]) < 1e-3 and all(P(*b) < P(*a) for a, b in zip(xs, xs[1:]))
        path_xy(pp, xs, PURPLE, 2, arrow_at=0.06)
    pp.dot(0, 0, RED, 5)
    label(s, 455, 100, 'blue: points of equal height', BLUE, 12.5, 'start')
    label(s, 455, 128, 'purple: paths, straight downhill', PURPLE, 12.5, 'start')
    label(s, 455, 156, 'red: the lowest point', RED, 12.5, 'start')
    s.save('ssg531-downhill.svg', OUT)


# ---------------- lesson 93 ----------------

def polar_point():
    x1, x2 = 3, 4
    r, th = math.hypot(x1, x2), math.atan2(x2, x1)
    assert r == 5 and round(math.degrees(th)) == 53 and close(r * math.cos(th), 3, 1e-9) and close(r * math.sin(th), 4, 1e-9)
    assert (3 * 1 + 4 * 0) / 5 == 0.6 and (3 * 0 - 4 * 1) / 25 == -0.16      # moving right at speed 1
    s = Svg(700, 300, 'The point (3, 4) described in two ways. By x1 and x2: 3 across and 4 up. By r and theta: 5 away from '
                      'the origin, at an angle of 53 degrees')
    pp = plane(s, 50, 270, 330, 240, (-0.5, 5.5), (-0.5, 4.8))      # not equal scales, so the angle is drawn from pixels
    X, Y = pp.X, pp.Y
    s.line(X(3), Y(0), X(3), Y(4), GREY, 2, '6 4')
    s.line(X(0), Y(0), X(3), Y(4), PURPLE, 3)
    s.line(X(0), Y(0), X(3), Y(0), GREY, 2.5)
    pp.dot(3, 4, RED, 6)
    label(s, X(3) + 10, Y(4) - 4, '(3, 4)', RED, 13, 'start')
    label(s, X(1.5), Y(0) + 18, 'x₁ = 3', GREY, 13)
    label(s, X(3) + 10, Y(2), 'x₂ = 4', GREY, 13, 'start')
    label(s, X(1.3) - 12, Y(2.1), 'r = 5', PURPLE, 14, 'end')
    a, R = math.atan2(Y(0) - Y(4), X(3) - X(0)), 42
    s.path(f'M {X(0) + R:.1f} {Y(0):.1f} A {R} {R} 0 0 0 {X(0) + R * math.cos(a):.1f} {Y(0) - R * math.sin(a):.1f}', ORANGE, 2.5)
    label(s, X(0) + 52, Y(0) - 17, 'θ', ORANGE, 16)
    label(s, 430, 95, 'x₁ and x₂: how far across, how far up', GREY, 12.5, 'start')
    label(s, 430, 125, 'r: how far from the origin', PURPLE, 12.5, 'start')
    label(s, 430, 155, 'θ: which direction', ORANGE, 12.5, 'start')
    s.save('ssg531-polar-point.svg', OUT)


def rate_curve(s, x0, g, title, inside, outside):
    """r dot against r, with arrows on the r line: right where g > 0, left where g < 0."""
    pl = Plot(s, x0, 200, 270, 150, (0, 1.7), (-1.1, 1.1))
    s.line(pl.X(0), pl.Y(0), pl.X(1.7), pl.Y(0), INK, 1.5)
    s.line(pl.X(0), pl.Y(-1.1), pl.X(0), pl.Y(1.1), INK, 1.5)
    ok = [i / 400 * 1.7 for i in range(401) if abs(g(i / 400 * 1.7)) <= 1.1]
    s.path('M ' + ' L '.join(f'{pl.X(r):.1f} {pl.Y(g(r)):.1f}' for r in ok), BLUE, 2.6)
    for r, sign in ((0.5, inside), (1.35, outside)):
        assert (g(r) > 0) == (sign > 0) and g(r) != 0
        y = pl.Y(-1.1) + 26
        arrow(s, pl.X(r) - 26 * sign, y, pl.X(r) + 26 * sign, y, GREEN if sign > 0 else RED, 3)
    s.line(pl.X(1), pl.Y(0), pl.X(1), pl.Y(-1.1) + 36, ORANGE, 1.5, '4 4')
    pl.dot(1, 0, ORANGE, 6)
    up = g(1.1) > 0                                       # the curve climbs there: label on the left
    label(s, pl.X(1) + (-8 if up else 8), pl.Y(0) - 10, 'r = 1', ORANGE, 12, 'end' if up else 'start')
    label(s, pl.X(1.7), pl.Y(0) + 16, 'r', GREY, 13, 'end')
    label(s, pl.X(0) + 8, pl.Y(1.1) + 6, 'ṙ', GREY, 14, 'start')
    label(s, x0 + 135, 28, title, INK, 13)


G1A, G1B, G1C = (lambda r: -r * (r * r - 1)), (lambda r: r * (r * r - 1)), (lambda r: -r * (r * r - 1) ** 2)


def ring_rates():
    assert (G1A(0.5), G1A(1.5)) == (0.375, -1.875) and (G1B(0.5), G1B(1.5)) == (-0.375, 1.875)
    assert (round(G1C(0.5), 2), round(G1C(1.5), 2)) == (-0.28, -2.34)
    assert (0.25 - 1) ** 2 == 0.5625 and (2.25 - 1) ** 2 == 1.5625
    for g, r0, end in ((G1A, 0.2, 1), (G1A, 1.6, 1), (G1B, 0.9, 0), (G1C, 1.6, 1), (G1C, 0.9, 0)):
        _, xs = sim(polar_sys(g), [r0, 0.0], 60.0, 12000)
        assert abs(math.hypot(*xs[-1]) - end) < 0.08, (r0, math.hypot(*xs[-1]))
    f = lambda x: [x[1] - x[0] * (x[0] ** 2 + x[1] ** 2 - 1), -x[0] - x[1] * (x[0] ** 2 + x[1] ** 2 - 1)]
    for p in ([0.6, 0.3], [-1.2, 0.7], [0.1, -1.4]):              # example 1a: polar form = the x1, x2 form
        r, v = math.hypot(*p), f(p)
        assert close((p[0] * v[0] + p[1] * v[1]) / r, G1A(r), 1e-9)
        assert close((p[0] * v[1] - p[1] * v[0]) / r ** 2, -1, 1e-9)
    assert round(2 * math.pi, 2) == 6.28 and round(2 * math.pi / 3, 2) == 2.09
    q = lambda r: r * (r - 1) * (r - 2)                           # quiz
    assert (q(0.5), q(1.5), q(2.5)) == (0.375, -0.375, 1.875)
    q = lambda r: r * (r - 1) ** 2
    assert (q(0.5), q(1.5)) == (0.125, 0.375)
    s = Svg(480, 270, 'Example 1a: the speed of r plotted against r. Inside the ring, r less than 1, it is positive, so r '
                      'grows. Outside, it is negative, so r shrinks. Both arrows point at r = 1')
    rate_curve(s, 40, G1A, 'ṙ = −r(r² − 1)', 1, -1)
    label(s, 330, 105, 'above the line:', GREEN, 12, 'start')
    label(s, 330, 122, 'r grows', GREEN, 12, 'start', 'normal')
    label(s, 330, 160, 'below the line:', RED, 12, 'start')
    label(s, 330, 177, 'r shrinks', RED, 12, 'start', 'normal')
    s.save('ssg531-ring-stable.svg', OUT)
    s = Svg(660, 270, 'Left, example 1b: r shrinks inside the ring and grows outside it, so both arrows point away from r = 1. '
                      'Right, example 1c: r shrinks on both sides, so the outside arrow points at r = 1 and the inside '
                      'arrow points away')
    rate_curve(s, 30, G1B, '1b: ṙ = r(r² − 1)', -1, 1)
    rate_curve(s, 360, G1C, '1c: ṙ = −r(r² − 1)²', -1, -1)
    s.save('ssg531-ring-unstable-semi.svg', OUT)


# ---------------- lesson 95 ----------------

def spread_squeeze():
    s = Svg(720, 280, 'Divergence as spreading. Left: arrows point away from the middle, the flow spreads out, and the '
                      'divergence is plus 2. Middle: arrows point round in a circle, nothing spreads, divergence 0. Right: '
                      'arrows point to the middle, the flow squeezes, divergence minus 2')
    for i, (f, div, t1, t2, col) in enumerate(((lambda a, b: (a, b), 2, 'spreads out', 'divergence +2', RED),
                                               (lambda a, b: (b, -a), 0, 'only turns', 'divergence 0', GREY),
                                               (lambda a, b: (-a, -b), -2, 'squeezes in', 'divergence −2', BLUE))):
        h = 1e-5
        got = (f(0.3 + h, 0.2)[0] - f(0.3 - h, 0.2)[0] + f(0.3, 0.2 + h)[1] - f(0.3, 0.2 - h)[1]) / (2 * h)
        assert close(got, div, 1e-6)
        pp = Plot(s, 25 + 235 * i, 225, 200, 180, (-2.4, 2.4), (-2.4, 2.4))
        for a in (-1.6, 0, 1.6):
            for b in (-1.6, 0, 1.6):
                if a or b:
                    u, v = f(a, b)
                    m = 0.62 / math.hypot(u, v)
                    arrow(s, pp.X(a - u * m), pp.Y(b - v * m), pp.X(a + u * m), pp.Y(b + v * m), col, 2.2)
        pp.dot(0, 0, INK, 4)
        label(s, 125 + 235 * i, 28, t1, col, 13.5)
        label(s, 125 + 235 * i, 258, t2, col, 13)
    s.save('ssg531-spread-squeeze.svg', OUT)


def in_or_out():
    s = Svg(720, 310, 'Checking a fence. Left, a disc: at the edge, grad V points straight out. The flow points in when f dot '
                      'grad V is negative, along the edge when it is zero, and out when it is positive. Right, a ring: '
                      'nothing may cross the outer edge outwards, and nothing may cross the inner edge inwards')
    cx, cy, R = 180, 170, 95
    s.circle(cx, cy, R, '#fff7ed', ORANGE)
    def at(deg, rad, x0=cx):
        return x0 + rad * math.cos(math.radians(deg)), cy - rad * math.sin(math.radians(deg))
    for deg, way, col, text, off in ((90, 0, GREY, 'along: 0', (0, -14)), (0, 1, RED, 'out: +', (52, -14)),
                                     (200, -1, GREEN, 'in: −', (-32, 22))):
        x, y = at(deg, R)
        ux, uy = math.cos(math.radians(deg)), -math.sin(math.radians(deg))
        d = (ux * way, uy * way) if way else (-uy, ux)
        k = 36
        arrow(s, x, y, x + d[0] * k, y + d[1] * k, col, 3)
        s.circle(x, y, 4, INK)
        label(s, x + off[0], y + off[1], text, col, 13)
    x, y = at(-50, R)
    x2, y2 = at(-50, R + 42)
    arrow(s, x, y, x2, y2, PURPLE, 2.5)
    label(s, x2 + 6, y2 + 4, '∇V: straight out', PURPLE, 12.5, 'start')
    label(s, cx, cy + 5, 'the disc M', ORANGE, 13)
    label(s, cx, 26, 'which way does the flow cross?', INK, 13)
    ox = 540
    s.circle(ox, cy, R, '#fff7ed', ORANGE)
    s.circle(ox, cy, 38, '#ffffff', ORANGE)
    for deg in (20, 90, 160, 235, 305):
        a, b = at(deg, R, ox), at(deg, R - 24, ox)
        arrow(s, *a, *b, GREEN, 2.5)
        a, b = at(deg, 38, ox), at(deg, 62, ox)
        arrow(s, *a, *b, GREEN, 2.5)
    label(s, ox, cy + 5, 'hole', GREY, 12.5)
    label(s, ox, 26, 'a ring that traps the flow', INK, 13)
    label(s, ox, 292, 'both edges push into the ring', GREEN, 12.5)
    s.save('ssg531-in-or-out.svg', OUT)


def turns(f, n=720):
    """How many full turns f makes on one counter-clockwise walk round the unit circle."""
    ang = [math.atan2(*reversed(f(math.cos(2 * math.pi * i / n), math.sin(2 * math.pi * i / n)))) for i in range(n + 1)]
    return round(sum((b - a + math.pi) % (2 * math.pi) - math.pi for a, b in zip(ang, ang[1:])) / (2 * math.pi))


def index_turns():
    node, saddle = (lambda a, b: (a, b)), (lambda a, b: (a, -b))
    assert turns(node) == 1 and turns(saddle) == -1 and turns(lambda a, b: (b, -a)) == 1
    assert turns(lambda a, b: (-a, -b)) == 1 and turns(lambda a, b: (-0.2 * a - b, a - 0.2 * b)) == 1
    s = Svg(700, 330, 'The index. Walk once round each resting point, counter-clockwise, from stop 1 to stop 8. Round a node '
                      'the arrow also turns once counter-clockwise: index plus 1. Round a saddle the arrow turns once '
                      'clockwise: index minus 1')
    for i, (f, t, u, col) in enumerate(((node, 'a node: +1', 'the arrow turns the same way as you', GREEN),
                                        (saddle, 'a saddle: −1', 'the arrow turns the opposite way', RED))):
        cx, cy, R = 180 + 340 * i, 165, 78
        s.path(f'M {cx - R} {cy} A {R} {R} 0 1 0 {cx + R} {cy} A {R} {R} 0 1 0 {cx - R} {cy}', LIGHT, 2)
        s.circle(cx, cy, 5, INK)
        for k in range(8):
            c, d = math.cos(k * math.pi / 4), math.sin(k * math.pi / 4)
            u1, v1 = f(c, d)
            x, y = cx + R * c, cy - R * d
            arrow(s, x, y, x + 40 * u1, y - 40 * v1, col, 2.8)
            s.circle(x, y, 3.5, INK)
            side = 14 if i and k in (2, 6) else 0                 # keep 3 and 7 clear of the saddle's arrows
            label(s, cx + (R - 17) * c + side, cy - (R - 17) * d + 4, str(k + 1), GREY, 12)
        label(s, cx, 24, t, col, 14.5)
        label(s, cx, 312, u, INK, 12.5, 'middle', 'normal')
    s.save('ssg531-index-turns.svg', OUT)


def index_count():
    f = lambda x: [x[1], x[0] - x[0] ** 3]
    assert f([1, 0]) == f([-1, 0]) == f([0, 0]) == [0, 0]
    assert quad(0, -1)[1:] == (1.0, -1.0) and 0 - 1 * (1 - 3) == 2       # saddle at 0, a centre (det 2) at +-1
    s = Svg(720, 300, 'The system x1 dot = x2, x2 dot = x1 minus x1 cubed. The small closed orbit goes round one centre: the '
                      'count is 1. The big closed orbit goes round two centres and one saddle: 2 minus 1 is also 1')
    pp = plane(s, 40, 280, 430, 250, (-2, 2), (-1.5, 1.5))
    for x0, col, w in (([1.35, 0.0], GREEN, 2.6), ([1.75, 0.0], PURPLE, 2.6)):
        ts, xs = sim(f, x0, 14.0, 7000)
        k = min(range(800, len(xs)), key=lambda i: math.hypot(xs[i][0] - x0[0], xs[i][1]))
        assert math.hypot(xs[k][0] - x0[0], xs[k][1]) < 0.01           # it closes
        lo = min(x[0] for x in xs)
        assert (lo > 0) == (col == GREEN)
        path_xy(pp, xs[:k + 1] + [xs[0]], col, w, arrow_at=0.2)
    for x, col, t in ((-1, GREEN, '+1'), (0, RED, '−1'), (1, GREEN, '+1')):
        pp.dot(x, 0, col, 6)
        label(s, pp.X(x) + 9, pp.Y(0) + 19, t, col, 14, 'start')
    label(s, 495, 95, 'small orbit: one centre', GREEN, 12.5, 'start')
    label(s, 495, 113, 'count: 1', GREEN, 12.5, 'start', 'normal')
    label(s, 495, 150, 'big orbit: two centres', PURPLE, 12.5, 'start')
    label(s, 495, 168, 'and one saddle', PURPLE, 12.5, 'start')
    label(s, 495, 186, 'count: 2 − 1 = 1', PURPLE, 12.5, 'start', 'normal')
    s.save('ssg531-index-count.svg', OUT)


def trap_working():
    """Lesson 95's Poincaré–Bendixson steps and quiz answers."""
    for i in range(200):
        a, b = 1.7 * math.cos(i * 1.7) * (i % 17 + 1) / 17, 1.7 * math.sin(i * 1.7) * (i % 13 + 1) / 13
        u, v = pb_f([a, b])
        c = a * a + b * b
        dot = 2 * a * u + 2 * b * v
        assert close(dot, 2 * c - 2 * c * c - 2 * a * b, 1e-9) and dot <= 3 * c - 2 * c * c + 1e-9
        assert close(a * v - b * u, -2 * a * a - b * b, 1e-9)            # only zero at the origin
    assert 3 * 1.5 - 2 * 1.5 ** 2 == 0 and 3 * 2 - 2 * 4 == -2 and 3 - 2 == 1
    z = eig2(1, 1, -2, 1)
    assert all(close(w.real, 1, 1e-9) and close(abs(w.imag), math.sqrt(2), 1e-9) for w in z)
    assert 2 ** 2 - 4 * 3 == -8 and round(math.sqrt(8) / 2, 3) == round(math.sqrt(2), 3)
    _, xs = sim(pb_f, [0.05, 0.0], 60.0, 12000)
    assert max(math.hypot(*x) for x in xs) < math.sqrt(1.5)
    assert 2 * -2 - 5 * -1 == 1 and 1 + -4 == -3 and 0 + 1 == 1 and -1 + -1 == -2
    assert round(math.exp(-1), 2) == 0.37 and round(0.25 * math.exp(-1), 3) == 0.092
    assert round(0.25 * math.exp(-2), 3) == 0.034


# ---------------- lesson 97 ----------------

def push_and_brake():
    f = lambda x: x * x - 1                                       # mu = 1
    assert f(0) == -1 and f(1) == f(-1) == 0 and f(2) == 3
    s = Svg(700, 250, 'A ball swinging left and right. Between minus 1 and 1 the damping is negative, so the ball is pushed '
                      'along and gains energy. Outside, the damping is positive, so the ball is braked and loses energy')
    X = lambda x: 350 + 120 * x
    y = 130
    s.rect(X(-2.5), y - 45, 180, 90, RED, opacity=0.13)
    s.rect(X(1), y - 45, 180, 90, RED, opacity=0.13)
    s.rect(X(-1), y - 45, 240, 90, GREEN, opacity=0.15)
    s.line(X(-2.5), y + 45, X(2.5), y + 45, INK, 2)
    for t in (-2, -1, 0, 1, 2):
        s.line(X(t), y + 45, X(t), y + 51)
        label(s, X(t), y + 67, str(t).replace('-', '−'), GREY, 12, weight='normal')
    label(s, X(0), y + 92, 'position x', INK, 12.5, weight='normal')
    s.circle(X(0), y, 13, BLUE)
    arrow(s, X(0) + 18, y, X(0) + 85, y, GREEN, 4)
    s.circle(X(1.9), y, 13, BLUE)
    arrow(s, X(1.9) - 18, y, X(1.9) - 72, y, RED, 4)
    label(s, X(0), 62, 'middle: damping is negative', GREEN, 13)
    label(s, X(0), 44, 'PUSH, gains energy', GREEN, 13)
    for c in (-1.75, 1.75):
        label(s, X(c), 44, 'BRAKE, loses energy', RED, 13)
        label(s, X(c), 62, 'damping is positive', RED, 13)
    s.save('ssg531-push-and-brake.svg', OUT)


def adding_damping():
    f = lambda x: 5 * (x * x - 1)
    F = lambda x: 5 * (x ** 3 / 3 - x)
    n = 20000
    for b in (1, 2, math.sqrt(3)):
        assert close(sum(f((i + 0.5) * b / n) * b / n for i in range(n)), F(b), 1e-6)
    assert round(F(1), 2) == -3.33 and round(F(2), 2) == 3.33 and abs(F(math.sqrt(3))) < 1e-12 and round(math.sqrt(3), 2) == 1.73
    s = Svg(720, 320, 'Left: the damping f for mu = 5. From 0 to 1 it is below the line, so the area counts as negative. After '
                      '1 it is above the line. Right: the total F. It falls to minus 3.33 at x = 1, comes back to 0 at '
                      'x = 1.73, and then keeps rising')
    pl = Plot(s, 55, 265, 270, 215, (0, 2.1), (-6, 17.5))
    for a, b, col in ((0, 1, GREEN), (1, 2, RED)):
        pts = [(a + (b - a) * i / 60) for i in range(61)]
        s.add('<path d="M ' + ' L '.join(f'{pl.X(x):.1f} {pl.Y(f(x)):.1f}' for x in pts) +
              f' L {pl.X(b):.1f} {pl.Y(0):.1f} L {pl.X(a):.1f} {pl.Y(0):.1f} Z" fill="{col}" fill-opacity="0.2"/>')
    pl.axes(yt=(-5, 0, 5, 10, 15))
    s.line(pl.X(0), pl.Y(0), pl.X(2.1), pl.Y(0), INK, 1.3)
    for t in (1, 2):
        label(s, pl.X(t) + 9, pl.Y(0) + 16, str(t), GREY, 12, weight='normal')
    pl.curve(f, BLUE, 0, 2.05)
    label(s, 190, 28, 'the damping f(x) = 5(x² − 1)', BLUE, 13.5)
    label(s, pl.X(0.47), pl.Y(0) - 8, 'below: area is −', GREEN, 12)
    label(s, pl.X(1.75), pl.Y(0) - 22, 'above:', RED, 12)
    label(s, pl.X(1.75), pl.Y(0) - 8, 'area +', RED, 12)
    label(s, 190, 300, 'position x', INK, 12.5, weight='normal')
    pl = Plot(s, 415, 265, 270, 215, (0, 2.3), (-4.5, 5.5))
    pl.axes(yt=(-4, -2, 0, 2, 4))
    s.line(pl.X(0), pl.Y(0), pl.X(2.3), pl.Y(0), INK, 1.3)
    pl.curve(F, PURPLE, 0, 2.17)
    label(s, 550, 28, 'the total so far, F(x)', PURPLE, 13.5)
    pl.dot(1, F(1), INK, 5)
    label(s, pl.X(1), pl.Y(F(1)) + 20, 'lowest: (1, −3.33)', INK, 12)
    pl.dot(math.sqrt(3), 0, INK, 5)
    label(s, pl.X(math.sqrt(3)) - 8, pl.Y(0) - 10, 'back to 0 at 1.73', INK, 12, 'end')
    label(s, 550, 300, 'position x', INK, 12.5, weight='normal')
    s.save('ssg531-adding-damping.svg', OUT)


def folds():
    F = lambda x: 5 * (x ** 3 / 3 - x)
    r3 = math.sqrt(3)
    assert round(F(-1), 2) == 3.33 and round(F(1), 2) == -3.33 and abs(F(r3)) < 1e-12 and abs(F(-r3)) < 1e-12
    s = Svg(640, 290, 'The curve F for mu = 5. It rises to a fold at (minus 1, 3.33), falls to a fold at (1, minus 3.33), and '
                      'rises again. It is 0 at minus 1.73, 0 and 1.73')
    pl = Plot(s, 60, 250, 380, 215, (-2.2, 2.2), (-6.5, 6.5))
    pl.axes(xt=(-2, -1, 0, 1, 2), yt=(-6, -3, 0, 3, 6), xl='position x')
    s.line(pl.X(-2.2), pl.Y(0), pl.X(2.2), pl.Y(0), INK, 1.2)
    pl.curve(F, PURPLE, -2.13, 2.13, w=3)
    for x in (-1, 1):
        s.line(pl.X(x) - 32, pl.Y(F(x)), pl.X(x) + 32, pl.Y(F(x)), RED, 2)
        pl.dot(x, F(x), RED, 5.5)
        label(s, pl.X(x), pl.Y(F(x)) + (22 if x > 0 else -12), 'fold', RED, 13)
    for x in (-r3, r3):
        pl.dot(x, 0, INK, 5)
    label(s, 465, 90, 'purple: the curve F(x)', PURPLE, 13, 'start')
    label(s, 465, 125, 'red: flat there, slope 0', RED, 13, 'start')
    label(s, 465, 160, 'black: F is 0', INK, 13, 'start')
    label(s, 465, 178, 'at −1.73 and 1.73', INK, 12.5, 'start', 'normal')
    s.save('ssg531-folds.svg', OUT)


def lienard_working():
    """The Lienard transformation, the energy rule and the F = x^3 - 2x example."""
    F = lambda x: 5 * (x ** 3 / 3 - x)
    for x, v in ((0.4, 1.1), (1.7, -0.6), (-2.1, 0.3)):
        a = 5 * (1 - x * x) * v - x                               # x double dot, from the equation
        assert close(a + 5 * (x * x - 1) * v, -x, 1e-9)           # y dot = x double dot + f(x) x dot = -x
        y = v + F(x)
        assert close(x * (y - F(x)) + y * (-x), -x * F(x), 1e-9)  # E dot = -x F(x)
    assert close(-1 * F(1), 3.333, 1e-3) and close(-2 * F(2), -6.667, 1e-3)
    G = lambda x: x ** 3 - 2 * x
    assert G(1) == -1 and G(2) == 4 and round(math.sqrt(2), 2) == 1.41 and abs(G(math.sqrt(2))) < 1e-12
    ends = []
    for x0 in ([0.1, 0.0], [3.0, 0.0]):
        _, xs = sim(lambda p: [p[1] - G(p[0]), -p[0]], x0, 60.0, 12000)
        ends.append(max(p[0] for p in xs[-4000:]))
    assert close(ends[0], ends[1], 1e-3)                          # both starts reach the same loop
    return ends[0]


def energy_in_out():
    F = lambda x: 5 * (x ** 3 / 3 - x)
    g = lambda x: -x * F(x)
    r3 = math.sqrt(3)
    assert g(1) > 0 > g(2) and abs(g(r3)) < 1e-12
    s = Svg(640, 300, 'The rate at which the energy changes, minus x times F of x, for mu = 5. Between minus 1.73 and 1.73 it '
                      'is positive, so energy goes in. Outside it is negative, so energy goes out')
    pl = Plot(s, 60, 255, 360, 215, (-2.15, 2.15), (-11.5, 5.5))
    s.rect(pl.X(-r3), 40, pl.X(r3) - pl.X(-r3), 215, GREEN, opacity=0.12)
    s.rect(pl.X(-2.15), 40, pl.X(-r3) - pl.X(-2.15), 215, RED, opacity=0.12)
    s.rect(pl.X(r3), 40, pl.X(2.15) - pl.X(r3), 215, RED, opacity=0.12)
    pl.axes(xt=(-1.73, -1, 0, 1, 1.73), yt=(-10, -5, 0, 5), xl='position x')
    s.line(pl.X(-2.15), pl.Y(0), pl.X(2.15), pl.Y(0), INK, 1.3)
    pl.curve(g, PURPLE, -2.13, 2.13)
    label(s, pl.X(0), 28, 'how fast the energy changes, Ė = −xF(x)', PURPLE, 13)
    label(s, 440, 110, 'green, small x:', GREEN, 13, 'start')
    label(s, 440, 128, 'energy goes in', GREEN, 12.5, 'start', 'normal')
    label(s, 440, 170, 'red, large x:', RED, 13, 'start')
    label(s, 440, 188, 'energy goes out', RED, 12.5, 'start', 'normal')
    s.save('ssg531-energy-in-out.svg', OUT)


def mu_compare():
    s = Svg(720, 400, 'Van der Pol, x against time. Top, mu = 1: a smooth wave, amplitude 2.01, period 6.66 seconds. Bottom, '
                      'mu = 5: slow creeping, then a sudden jump, amplitude 2.02, period 11.61 seconds')
    for k, (mu, col, amp, per, t) in enumerate(((1, BLUE, 2.01, 6.66, 'μ = 1: a smooth wave'),
                                                (5, ORANGE, 2.02, 11.61, 'μ = 5: creep, jump, creep, jump'))):
        ts, xs = sim(lambda x: [x[1], mu * (1 - x[0] ** 2) * x[1] - x[0]], [2.0, 0.0], 100.0, 20000)
        v = [p[0] for p in xs]
        up = [i for i in range(1, len(v)) if v[i - 1] < 0 <= v[i]]
        zero = lambda i: ts[i - 1] - v[i - 1] / (v[i] - v[i - 1]) * (ts[i] - ts[i - 1])
        assert round(zero(up[-1]) - zero(up[-2]), 2) == per and round(max(v[10000:]), 2) == amp
        t0 = zero(up[-6])
        pl = Plot(s, 60, 165 + 185 * k, 620, 120, (0, 30), (-2.5, 2.5))
        pl.axes(xt=(0, 5, 10, 15, 20, 25, 30), yt=(-2, 0, 2), xl='time (s)' if k else '')
        s.line(pl.X(0), pl.Y(0), pl.X(30), pl.Y(0), GREY, 1)
        s.path('M ' + ' L '.join(f'{pl.X(a - t0):.1f} {pl.Y(b):.1f}' for a, b in list(zip(ts, v))[::4]
                                 if 0 <= a - t0 <= 30), col, 2.6)
        label(s, 60, 32 + 185 * k, t, col, 14, 'start')
        label(s, 680, 32 + 185 * k, f'amplitude {amp}, period {per} s', col, 13, 'end')
    s.save('ssg531-mu-compare.svg', OUT)


def lienard_example():
    amp = lienard_working()
    F = lambda x: x ** 3 - 2 * x
    s = Svg(700, 310, 'The worked example. Left: F = x cubed minus 2x. It is 0 at x = 0, negative up to x = 1.41, 0 again '
                      'there, and then rises for ever. Right: a path starting near the middle and one starting far out both '
                      'end on the same loop')
    pl = Plot(s, 55, 265, 260, 215, (0, 2.1), (-1.8, 5))
    pl.axes(xt=(0, 0.5, 1, 1.41, 2), yt=(-1, 0, 1, 2, 3, 4, 5), xl='position x')
    s.line(pl.X(0), pl.Y(0), pl.X(2.1), pl.Y(0), INK, 1.3)
    pl.curve(F, PURPLE, 0, 2.08)
    pl.dot(math.sqrt(2), 0, INK, 5)
    label(s, pl.X(1.38), pl.Y(0) - 12, 'p = 1.41', INK, 12.5, 'end')
    label(s, 185, 28, 'F(x) = x³ − 2x', PURPLE, 13.5)
    pp = plane(s, 390, 280, 270, 235, (-2.7, 2.7), (-3, 3), 'x', 'y')
    g = lambda p: [p[1] - F(p[0]), -p[0]]
    for x0, col in (([0.15, 0.0], BLUE), ([2.5, 2.6], ORANGE)):
        _, xs = sim(g, x0, 40.0, 16000)
        path_xy(pp, xs[:7000], col, 1.8, arrow_at=0.1)
    _, xs = sim(g, [amp, F(amp)], 40.0, 16000)
    path_xy(pp, xs[-4000:], INK, 3)
    pp.dot(0, 0, RED, 4)
    label(s, 525, 28, 'every start ends on the black loop', INK, 13)
    s.save('ssg531-lienard-example.svg', OUT)


# ---------------- lesson 107 ----------------

def split_idea():
    s = Svg(700, 300, 'One motion split into two. At a point on a hill, the green arrow points straight downhill and the orange '
                      'arrow points along the slope. Put them end to end and you get the blue arrow, the real motion')
    cx, cy = 190, 160
    for r in (45, 80, 115):
        s.circle(cx, cy, r, 'none', LIGHT if r != 80 else GREY)
    s.circle(cx, cy, 4, RED)
    label(s, cx, cy + 20, 'lowest point', RED, 12)
    px, py = cx + 80 * math.cos(math.radians(40)), cy - 80 * math.sin(math.radians(40))
    dn, tn = (-math.cos(math.radians(40)), math.sin(math.radians(40))), (-math.sin(math.radians(40)), -math.cos(math.radians(40)))
    assert abs(dn[0] * tn[0] + dn[1] * tn[1]) < 1e-12             # a right angle
    a, b = 42, 75
    arrow(s, px, py, px + a * dn[0], py + a * dn[1], GREEN, 3.5)
    arrow(s, px, py, px + b * tn[0], py + b * tn[1], ORANGE, 3.5)
    ex, ey = px + a * dn[0] + b * tn[0], py + a * dn[1] + b * tn[1]
    s.line(px + a * dn[0], py + a * dn[1], ex, ey, GREY, 1.3, '4 4')
    s.line(px + b * tn[0], py + b * tn[1], ex, ey, GREY, 1.3, '4 4')
    arrow(s, px, py, ex, ey, BLUE, 3.5)
    s.circle(px, py, 6, INK)
    label(s, 350, 90, 'grey: points of equal height', GREY, 13, 'start')
    label(s, 350, 125, 'green: straight downhill, −∇P', GREEN, 13, 'start')
    label(s, 350, 160, 'orange: the rest, h (here it only turns)', ORANGE, 13, 'start')
    label(s, 350, 195, 'blue: the real motion, both together', BLUE, 13, 'start')
    s.save('ssg531-split-idea.svg', OUT)


def remainder_cases():
    s = Svg(700, 280, 'The leftover, seen on the lines of equal height. Left: it runs along the line, so the height does not '
                      'change because of it. Right: part of it points uphill, so it can push the height up')
    for i, (t, col, ang) in enumerate((('∇P · h = 0: safe', GREEN, 90), ('∇P · h is positive: check', RED, 35))):
        cx, cy = 175 + 350 * i, 185
        for r in (40, 75, 110):
            s.path(f'M {cx - r} {cy + 30} A {r} {r} 0 0 1 {cx + r} {cy + 30}', GREY if r == 75 else LIGHT, 1.8)
        s.circle(cx, cy + 30, 4, RED)
        label(s, cx, cy + 50, 'low', RED, 12)
        x, y = cx, cy + 30 - 75
        arrow(s, x, y, x, y - 55, PURPLE, 3)                       # uphill
        a = math.radians(ang)
        arrow(s, x, y, x + 72 * math.sin(a), y - 72 * math.cos(a), ORANGE, 3.5)
        s.circle(x, y, 5, INK)
        label(s, x - 10, y - 42, '∇P, uphill', PURPLE, 12.5, 'end')
        label(s, x + 72 * math.sin(a) + 6, y - 72 * math.cos(a) + 4, 'h', ORANGE, 14, 'start')
        label(s, cx, 28, t, col, 14)
    s.save('ssg531-remainder-cases.svg', OUT)


def gradient_or_not():
    s = Svg(700, 330, 'Two systems. Left, the two slopes are equal, 0.5 and 0.5: a pure gradient system, whose paths run '
                      'straight to the bottom. Right, the slopes are 1 and minus 1: not a gradient system, and its path '
                      'spirals')
    for i, (A, t, u, col) in enumerate((([[-1, 0.5], [0.5, -1]], 'slopes 0.5 and 0.5: equal', 'only downhill', GREEN),
                                        ([[-0.3, 1], [-1, -0.3]], 'slopes 1 and −1: not equal', 'it turns as well', RED))):
        z = eig2(*A[0], *A[1])
        assert (abs(z[0].imag) < 1e-12) == (i == 0) and all(w.real < 0 for w in z)
        pp = plane(s, 50 + 340 * i, 285, 250, 240, (-2.1, 2.1), (-2.02, 2.02))
        for k in range(5 if i == 0 else 2):
            th = 2 * math.pi * k / (5 if i == 0 else 2) + 0.35
            _, xs = sim(lambda x: mv(A, x), [1.9 * math.cos(th), 1.9 * math.sin(th)], 14.0, 3000)
            path_xy(pp, xs, BLUE, 2.2, arrow_at=0.05)
        pp.dot(0, 0, INK, 5)
        label(s, 175 + 340 * i, 28, t, col, 13.5)
        label(s, 175 + 340 * i, 312, u, INK, 12.5, weight='normal')
    s.save('ssg531-gradient-or-not.svg', OUT)


def s_and_k():
    S, K = [[-2, 1], [1, -4]], [[0, 2], [-2, 0]]
    s = Svg(700, 320, 'The two parts of a matrix, drawn round a circle. Left: every arrow Kx runs along the circle, at a right '
                      'angle to the line from the origin. Right: every arrow Sx points to the inside of the circle')
    for i, (M, t, col) in enumerate(((K, 'Kx: runs along the circle', ORANGE), (S, 'Sx: points inside', GREEN))):
        cx, cy, R = 175 + 350 * i, 170, 85
        s.circle(cx, cy, R, 'none', GREY)
        s.circle(cx, cy, 4, INK)
        for k in range(8):
            c, d = math.cos(k * math.pi / 4), math.sin(k * math.pi / 4)
            u, v = mv(M, [c, d])
            dot = c * u + d * v
            assert abs(dot) < 1e-12 if i == 0 else dot < 0
            m = 42 / math.hypot(u, v)
            arrow(s, cx + R * c, cy - R * d, cx + R * c + m * u, cy - R * d - m * v, col, 3)
            s.circle(cx + R * c, cy - R * d, 3.5, INK)
        label(s, cx, 28, t, col, 14)
    s.save('ssg531-s-and-k.svg', OUT)


def split_working():
    """Lesson 107's written steps and quiz answers."""
    assert round(math.sqrt(20), 3) == 4.472 and round((-6 + 4.472) / 2, 3) == -0.764 and round((-6 - 4.472) / 2, 3) == -5.236
    assert quad(-6, 4)[0] == 20 and quad(0, -2)[0] == 8 and round(math.sqrt(2), 3) == 1.414
    assert quad(-6, 7)[0] == 8 and round(math.sqrt(8), 3) == 2.828
    assert round((-6 + 2.828) / 2, 3) == -1.586 and round((-6 - 2.828) / 2, 3) == -4.414
    assert quad(-3, -0.25)[0] == 10 and round((-3 + 3.162) / 2, 3) == 0.081 and round((-3 - 3.162) / 2, 3) == -3.081
    assert quad(-3, 2)[1:] == (-1.0, -2.0)
    assert close(-1 * -0.1 - 3 * 0.01, 0.07, 1e-12)
    P = lambda a, b: a * a - a * b + 2 * b * b                    # example 2's potential: minus its slopes are Sx
    for a, b in ((2, 1), (-1, 3)):
        h = 1e-5
        g = [-(P(a + h, b) - P(a - h, b)) / (2 * h), -(P(a, b + h) - P(a, b - h)) / (2 * h)]
        assert all(close(x, y, 1e-6) for x, y in zip(g, mv([[-2, 1], [1, -4]], [a, b])))
    for x in ((1.2, 0.7), (-2.0, 3.1)):                            # example 3 in polar form
        q = 9 - x[0] ** 2 - x[1] ** 2
        f = [x[0] * q - 2 * x[1], x[1] * q + 2 * x[0]]
        r2 = x[0] ** 2 + x[1] ** 2
        assert close(x[0] * f[0] + x[1] * f[1], r2 * (9 - r2), 1e-9) and close((x[0] * f[1] - x[1] * f[0]) / r2, 2, 1e-9)
    assert 4.5 * 9 == 40.5 and 81 / 4 == 20.25 and round(math.pi, 2) == 3.14
    _, xs = sim(lambda x: [x[1], -2 * x[0] - 3 * x[1]], [1.0, -0.1], 4.0, 4000)
    half = [(a * a + b * b) / 2 for a, b in xs]
    assert round(half[0], 3) == 0.505 and round(max(half), 3) == 0.515
    assert 12.5 * 25 == 312.5 and 625 / 4 == 156.25


# ---------------- lesson 108 ----------------

def loop_and_wedge():
    sat = lambda u: max(-1, min(1, u))
    assert all(0 < sat(u) / u <= 1 for u in (0.2, 1, 1.5, 3, 50, -4))
    s = Svg(740, 300, 'Left: the loop. The linear part G feeds the nonlinear part phi, and what phi gives is taken away at the '
                      'start of the loop. Right: the wedge between two lines of slope a and slope b. The curve phi must '
                      'stay inside it')
    s.rect(125, 70, 110, 55, BLUE, opacity=0.14, stroke=BLUE, width=1.8)
    label(s, 180, 95, 'G(s)', BLUE, 15)
    label(s, 180, 114, 'linear, known', BLUE, 11.5, weight='normal')
    s.rect(125, 185, 110, 55, ORANGE, opacity=0.14, stroke=ORANGE, width=1.8)
    label(s, 180, 210, 'φ', ORANGE, 17)
    label(s, 180, 230, 'a curve, not known', ORANGE, 11, weight='normal')
    s.circle(65, 97, 13, '#ffffff', INK)
    label(s, 65, 102, '−', INK, 16)
    arrow(s, 78, 97, 125, 97, INK, 2)
    s.line(235, 97, 300, 97, INK, 2)
    s.line(300, 97, 300, 212, INK, 2)
    arrow(s, 300, 212, 235, 212, INK, 2)
    s.line(125, 212, 65, 212, INK, 2)
    arrow(s, 65, 212, 65, 110, INK, 2)
    label(s, 270, 88, 'u', INK, 14)
    label(s, 95, 230, 'φ(u)', INK, 13)
    label(s, 180, 35, 'the loop', INK, 14)
    pl = Plot(s, 410, 265, 290, 215, (-3.2, 3.2), (-3.2, 3.2))
    a, b = 0.35, 1.6
    X, Y = pl.X, pl.Y
    for sg in (1, -1):
        s.add(f'<path d="M {X(0):.1f} {Y(0):.1f} L {X(sg * 3.2 / b):.1f} {Y(sg * 3.2):.1f} L {X(sg * 3.2):.1f} {Y(sg * 3.2):.1f} '
              f'L {X(sg * 3.2):.1f} {Y(sg * 3.2 * a):.1f} Z" fill="{GREEN}" fill-opacity="0.13"/>')
    s.line(X(-3.2), Y(0), X(3.2), Y(0), INK, 1.2)
    s.line(X(0), Y(-3.2), X(0), Y(3.2), INK, 1.2)
    s.line(X(-3.2), Y(-3.2 * a), X(3.2), Y(3.2 * a), GREEN, 2)
    s.line(X(-3.2 / b), Y(-3.2), X(3.2 / b), Y(3.2), GREEN, 2)
    phi = lambda u: 0.75 * u + 0.45 * math.sin(1.7 * u)
    assert all(a < phi(u) / u < b for u in [k / 50 for k in range(1, 161)])
    pl.curve(phi, ORANGE, -3.15, 3.15, w=3)
    label(s, X(3.15), Y(3.2 * a) + 18, 'slope a', GREEN, 12.5, 'end')
    label(s, X(1.45), Y(2.75), 'slope b', GREEN, 12.5, 'end')
    label(s, X(2.5), Y(2.3) - 8, 'φ', ORANGE, 17)
    label(s, 555, 35, 'the wedge from slope a to slope b', INK, 14)
    label(s, X(3.2), Y(0) + 16, 'u', INK, 13)
    s.save('ssg531-loop-and-wedge.svg', OUT)


def lag(w, num, *poles):
    d = 1 + 0j
    for p in poles:
        d *= p + 1j * w
    return num / d


def curve_of_points():
    pts = {w: lag(w, 1, 1, 2) for w in (0, 0.5, 1, 2)}
    assert pts[0] == 0.5 and abs(pts[1] - (0.1 - 0.3j)) < 1e-12 and abs(pts[2] - (-0.05 - 0.15j)) < 1e-12
    s = Svg(700, 330, 'The curve of 1 over (s + 1)(s + 2). Each frequency gives one point: 0.5 when omega is 0, then 0.1 minus '
                      '0.3j when omega is 1, then minus 0.05 minus 0.15j when omega is 2, and closer and closer to 0 after '
                      'that. The dashed half is the mirror image')
    pl = Plot(s, 50, 305, 420, 280, (-0.15, 0.55), (-0.38, 0.38))
    X, Y = pl.X, pl.Y
    s.line(X(-0.15), Y(0), X(0.55), Y(0), INK, 1.2)
    s.line(X(0), Y(-0.38), X(0), Y(0.38), INK, 1.2)
    ws = [0] + [10 ** (-2 + i * 5 / 500) for i in range(501)]
    for sg in (1, -1):
        s.path('M ' + ' L '.join(f'{X(z.real):.1f} {Y(sg * z.imag):.1f}' for z in (lag(w, 1, 1, 2) for w in ws)), BLUE,
               2.8 if sg == 1 else 1.8, dash=None if sg == 1 else '6 5')
    for w, dx, dy, an, t in ((0, -8, -10, 'end', 'ω = 0'), (1, 10, 20, 'start', 'ω = 1: 0.1 − 0.3j'),
                             (2, -8, 16, 'end', 'ω = 2')):
        z = pts[w]
        s.circle(X(z.real), Y(z.imag), 5.5, RED)
        label(s, X(z.real) + dx, Y(z.imag) + dy, t, RED, 13, an)
    label(s, 495, 100, 'solid: ω from 0 upwards', BLUE, 13, 'start')
    label(s, 495, 125, 'dashed: its mirror image', BLUE, 13, 'start', 'normal')
    label(s, 495, 165, 'across: the plain part', INK, 12.5, 'start', 'normal')
    label(s, 495, 185, 'up: the part with j', INK, 12.5, 'start', 'normal')
    s.save('ssg531-curve-of-points.svg', OUT)


def slopes_to_disc():
    a, b = 1, 2
    c, r = -(1 / a + 1 / b) / 2, (1 / a - 1 / b) / 2
    assert (c, r) == (-0.75, 0.25) and close(-1 / 1.25, -0.8, 1e-12) and close(-1 / 1.6, -0.625, 1e-12)
    s = Svg(700, 260, 'From slopes to a disc, for the sector from 1 to 2. Slope 1 gives the point minus 1, slope 1.25 gives '
                      'minus 0.8, slope 2 gives minus 0.5. The disc is the circle drawn with minus 1 and minus 0.5 as the '
                      'two ends of its diameter. Its centre is minus 0.75 and its radius is 0.25')
    X = lambda x: 560 + 400 * x
    y = 135
    s.circle(X(c), y, 100, '#fee2e2', RED)
    s.line(X(-1.25), y, X(0.2), y, INK, 1.4)
    s.line(X(0), y - 95, X(0), y + 95, INK, 1.2)
    label(s, X(0) + 7, y + 17, '0', INK, 13, 'start')
    for k, dy, an, dx in ((1, -10, 'end', -8), (1.25, 22, 'middle', 0), (2, -10, 'start', 8)):
        s.circle(X(-1 / k), y, 5.5, PURPLE)
        label(s, X(-1 / k) + dx, y + dy, f'−{1 / k:g}', PURPLE, 13.5, an)
    label(s, X(-1) - 8, y + 20, 'slope a = 1', PURPLE, 12, 'end', 'normal')
    label(s, X(-0.5) + 8, y + 20, 'slope b = 2', PURPLE, 12, 'start', 'normal')
    label(s, X(-0.8), y + 40, 'slope 1.25', PURPLE, 12, weight='normal')
    s.circle(X(c), y, 4, RED)
    label(s, X(c), y - 12, 'centre −0.75', RED, 12.5)
    label(s, X(c), y - 58, 'keep out', RED, 14)
    s.save('ssg531-slopes-to-disc.svg', OUT)


def circle_working():
    """Lesson 108's written steps and quiz answers."""
    assert (1 + 1j) * (2 + 1j) == 1 + 3j and (1 + 2j) * (2 + 2j) == -2 + 6j and (-2) ** 2 + 6 ** 2 == 40
    assert abs(lag(2, 6, 1, 2) - (-0.3 - 0.9j)) < 1e-12
    r3 = math.sqrt(3)
    assert abs((1 + r3 * 1j) ** 2 - (-2 + 2 * r3 * 1j)) < 1e-12 and abs((1 + r3 * 1j) ** 3 + 8) < 1e-12
    ws = [10 ** (-2 + i * 5 / 20000) for i in range(20001)]
    left = lambda *a: min((lag(w, *a).real, w) for w in ws)
    assert round(left(1, 1, 2)[0], 3) == -0.057 and round(left(1, 1, 2)[1], 1) == 2.5 and round(left(6, 1, 2)[0], 3) == -0.343
    assert round(left(1, 1, 1, 1)[0], 3) == -0.25 and round(left(1, 1, 1, 1)[1], 2) == 1.0
    assert round(left(1, 1, 1)[0], 3) == -0.125                   # quiz: 1/(s + 1)^2
    assert round(min(abs(lag(w, 1, 1, 1, 1) + 0.75) for w in ws), 3) == 0.536
    assert -0.75 + 0.625 == -0.125 and (1 / 4 + 1 / 16) / 2 == 0.15625 and (1 / 4 - 1 / 16) / 2 == 0.09375
    assert 0.15625 - 0.125 == 0.03125
    # slope k turns the loop into (s + 1)^3 + k = 0: a wave that lasts at k = 8, growing at 16, dying at 4
    grow = lambda k: k ** (1 / 3) * 0.5 - 1                       # real part of the pair of poles
    assert abs(grow(8)) < 1e-12 and grow(16) > 0 > grow(4)
    assert close((1 / 2 + 1 / 6) / 2, 1 / 3, 1e-12) and close((1 / 2 - 1 / 6) / 2, 1 / 6, 1e-12)


# ---------------- lesson 109 ----------------

WS = [0] + [10 ** (-2 + i * 5 / 1000) for i in range(1001)]


def cpath(s, pl, pts, col, w=2.8, dash=None):
    s.path('M ' + ' L '.join(f'{pl.X(z.real):.1f} {pl.Y(z.imag):.1f}' for z in pts), col, w, dash=dash)


def axes0(s, pl):
    s.line(pl.X(pl.xr[0]), pl.Y(0), pl.X(pl.xr[1]), pl.Y(0), INK, 1.2)
    s.line(pl.X(0), pl.Y(pl.yr[0]), pl.X(0), pl.Y(pl.yr[1]), INK, 1.2)


def tilted_line():
    """The textbook Popov plot: Re G across, omega Im G up, and a line of slope 1/q through -1/b."""
    f = lambda w: complex(lag(w, 6, 1, 2).real, w * lag(w, 6, 1, 2).imag)
    pts = [f(w) for w in WS]
    q, c = 0.5, -0.1
    assert all(z.real - q * z.imag + 0.1 > 0 for z in pts) and min(z.real for z in pts) < c
    s = Svg(740, 340, 'The textbook Popov plot, with the real part of G across and omega times the imaginary part up. The upright '
                      'line at minus 0.1, for q = 0, cuts the curve. The tilted line, for q = 0.5, goes through the same point '
                      'and misses it')
    pl = Plot(s, 50, 305, 440, 270, (-1.3, 3.2), (-2.3, 0.5))
    X, Y = pl.X, pl.Y
    axes0(s, pl)
    s.line(X(c), Y(-2.3), X(c), Y(0.5), GREY, 2, '6 5')
    s.line(X(c - 2.3 * q), Y(-2.3), X(c + 0.5 * q), Y(0.5), GREEN, 3)
    cpath(s, pl, pts, BLUE)
    s.circle(X(c), Y(0), 5.5, RED)
    label(s, X(c) - 10, Y(0) - 10, '−1/b = −0.1', RED, 12.5, 'end')
    label(s, 510, 80, 'blue: the curve', BLUE, 13, 'start')
    label(s, 510, 115, 'dashed: upright, q = 0.', GREY, 13, 'start')
    label(s, 510, 135, 'It cuts the curve.', GREY, 13, 'start')
    label(s, 510, 170, 'green: tilted, q = 0.5.', GREEN, 13, 'start')
    label(s, 510, 190, 'The curve stays on one side.', GREEN, 13, 'start')
    label(s, 510, 235, 'across: Re G', INK, 12.5, 'start', 'normal')
    label(s, 510, 255, 'up: ω × Im G', INK, 12.5, 'start', 'normal')
    s.save('ssg531-tilted-line.svg', OUT)


def popov_push():
    s = Svg(740, 340, 'How the multiplier helps. For 6 over (s + 1)(s + 2) and q = 0.5, each point of the curve is pushed to the '
                      'right by omega times q times the depth of the point below the axis. The points for omega = 2, 3 and 5 '
                      'all end up right of the line at minus 0.1')
    pl = Plot(s, 50, 305, 440, 270, (-0.6, 0.85), (-1.05, 0.12))
    X, Y = pl.X, pl.Y
    s.rect(X(-0.6), Y(0.12), X(-0.1) - X(-0.6), Y(-1.05) - Y(0.12), RED, opacity=0.10)
    s.line(X(-0.1), Y(-1.05), X(-0.1), Y(0.12), RED, 2.2)
    axes0(s, pl)
    cpath(s, pl, [z for z in (lag(w, 6, 1, 2) for w in WS) if z.imag > -1.05 and z.real < 0.6 and abs(z) < 1.2], BLUE)
    push = {}
    for w in (2, 3, 5):
        g = lag(w, 6, 1, 2)
        push[w] = -w * 0.5 * g.imag
        assert g.real < -0.1 < g.real + push[w]
        s.circle(X(g.real), Y(g.imag), 5, BLUE)
        arrow(s, X(g.real) + 7, Y(g.imag), X(g.real + push[w]) - 3, Y(g.imag), PURPLE, 2.6)
        label(s, X(g.real + push[w]) + 9, Y(g.imag) + 5, f'ω = {w}', PURPLE, 13, 'start')
    assert round(push[3], 3) == 0.623 and abs(push[2] - 0.9) < 1e-12
    label(s, 510, 80, 'pink: left of −0.1', RED, 13, 'start')
    label(s, 510, 115, 'blue: G alone', BLUE, 13, 'start')
    label(s, 510, 150, 'purple: the push,', PURPLE, 13, 'start')
    label(s, 510, 170, 'ω × q × depth', PURPLE, 13, 'start')
    label(s, 510, 205, 'Deeper points get', INK, 12.5, 'start', 'normal')
    label(s, 510, 225, 'a bigger push.', INK, 12.5, 'start', 'normal')
    s.save('ssg531-popov-push.svg', OUT)


def q_bounds():
    need = lambda w: (-lag(w, 6, 1, 2).real - 0.1) / (-w * lag(w, 6, 1, 2).imag)
    assert round(need(2), 3) == 0.111 and round(need(3), 3) == 0.179
    ws = [0.5 + k / 1000 for k in range(20000)]
    top = max((need(w), w) for w in ws)
    assert round(top[0], 3) == 0.182 and round(top[1], 1) == 3.3
    s = Svg(720, 310, 'The smallest q that each frequency asks for. Omega = 2 asks for 0.111, omega = 3 asks for 0.179, and the '
                      'highest anywhere is 0.182, near omega = 3.3. The choice q = 0.5 is above them all')
    pl = Plot(s, 70, 255, 440, 220, (0, 9), (-0.1, 0.6))
    X, Y = pl.X, pl.Y
    s.rect(X(0), Y(0.6), 440, Y(top[0]) - Y(0.6), GREEN, opacity=0.10)
    pl.axes((0, 2, 4, 6, 8), (0, 0.2, 0.4, 0.6), 'frequency ω')
    pl.curve(need, BLUE, 1.33, 8.4)
    s.line(X(0), Y(0.5), X(9), Y(0.5), PURPLE, 2.6)
    for w in (2, 3):
        s.circle(X(w), Y(need(w)), 5.5, RED)
    label(s, X(2) + 6, Y(need(2)) + 20, '0.111', RED, 13, 'start')
    label(s, X(3), Y(need(3)) - 11, '0.179', RED, 13)
    label(s, 525, Y(0.5) + 5, 'our choice: q = 0.5', PURPLE, 13, 'start')
    label(s, 525, Y(0.3), 'green: q big enough', GREEN, 13, 'start')
    label(s, 525, Y(0.3) + 20, 'for every frequency', GREEN, 13, 'start')
    label(s, 525, Y(0.07), 'blue: the q that each', BLUE, 13, 'start')
    label(s, 525, Y(0.07) + 20, 'frequency asks for', BLUE, 13, 'start')
    s.save('ssg531-q-bounds.svg', OUT)


def sector_shift():
    phi = lambda u: 2 * u + 0.55 * math.sin(1.5 * u)
    us = [k / 50 for k in range(1, 151)]
    assert all(1 < phi(u) / u < 3 for u in us) and all(0 < (phi(u) - u) / u < 2 for u in us)
    s = Svg(720, 320, 'Shifting a sector. Left: phi lies between the lines of slope 1 and slope 3. Right: after taking away the line '
                      'of slope 1, what is left lies between slope 0 and slope 2')
    for x0, lo, hi, g, col, t1, t2 in ((40, 1, 3, phi, ORANGE, 'before: φ in [1, 3]', 'φ'),
                                       (400, 0, 2, lambda u: phi(u) - u, PURPLE, 'after: φ₁ = φ − u in [0, 2]', 'φ₁')):
        pl = Plot(s, x0, 280, 280, 225, (0, 3), (-0.6, 6.6))
        X, Y = pl.X, pl.Y
        top = min(3, 6.6 / hi)
        s.add(f'<path d="M {X(0):.1f} {Y(0):.1f} L {X(top):.1f} {Y(hi * top):.1f} L {X(3):.1f} {Y(min(6.6, 3 * hi)):.1f} '
              f'L {X(3):.1f} {Y(3 * lo):.1f} Z" fill="{GREEN}" fill-opacity="0.13"/>')
        s.line(X(0), Y(0), X(3), Y(0), INK, 1.3)
        s.line(X(0), Y(-0.3), X(0), Y(6.6), INK, 1.3)
        s.line(X(0), Y(0), X(3), Y(3 * lo), GREEN, 2.4)
        s.line(X(0), Y(0), X(top), Y(hi * top), GREEN, 2.4)
        pl.curve(g, col, 0, 2.95, w=3)
        label(s, x0 + 140, 30, t1, INK, 14)
        label(s, X(2.95), Y(3 * lo) + (32 if lo else 18), f'slope {lo}', GREEN, 12.5, 'end')
        label(s, X(1.55), Y(1.62 * hi) - 6, f'slope {hi}', GREEN, 12.5, 'end')
        label(s, X(2.8), Y(g(2.8)) - 12, t2, col, 17)
    arrow(s, 335, 160, 385, 160, INK, 2.5)
    s.save('ssg531-sector-shift.svg', OUT)


def popov_working():
    """Lesson 109's written steps and quiz answers."""
    assert (1 + 3j) * (2 + 3j) == -7 + 9j and 49 + 81 == 130
    g = 6 / (-7 + 9j)
    assert abs(g - (-42 - 54j) / 130) < 1e-12 and round(g.real, 3) == -0.323 and round(g.imag, 3) == -0.415
    assert round(3 * 0.415, 3) == 1.245 and round(0.223 / 1.245, 3) == 0.179 and round(-0.323 + 0.6225 + 0.1, 2) == 0.4
    r3 = math.sqrt(3)
    assert abs((1 + r3 * 1j) ** 2 - (-2 + 2 * r3 * 1j)) < 1e-12 and close(4 + 12, 16)
    g = lag(r3, 1, 1, 1)
    assert abs(g - (-2 - 2 * r3 * 1j) / 16) < 1e-12 and round(g.imag, 3) == -0.217
    assert abs(-r3 * g.imag - 0.375) < 1e-12 and abs(0.075 / 0.375 - 0.2) < 1e-12
    for w in WS:                                               # both hand proofs, q = 0.5
        assert abs((1 + 0.5j * w) * lag(w, 6, 1, 2) - (3 - 3j * w) / (1 + w * w)) < 1e-12
        assert abs((1 + 1j * w) ** 2 - ((1 - w * w) + 2j * w)) < 1e-6
        assert abs(((1 + 0.5j * w) * lag(w, 1, 1, 1)).real - 1 / (1 + w * w) ** 2) < 1e-12
    ga = lambda s: 1 / (s * s + 3 * s + 3)
    p = (-3 + r3 * 1j) / 2
    assert abs(p * p + 3 * p + 3) < 1e-12 and round(r3 / 2, 3) == 0.866 and 9 - 12 == -3
    assert abs(ga(2j) - (-1 - 6j) / 37) < 1e-12 and round(-1 / 37, 3) == -0.027 and round(6 / 37, 3) == 0.162
    low = min((ga(1j * w).real + 0.5, w) for w in WS)
    assert round(low[0], 3) == 0.448 and round(low[1], 1) == 2.9
    # example 4: the crossing, and the straight line in the sector that keeps a wave going
    w = math.sqrt(11)
    assert abs((1 + 1j * w) * (2 + 1j * w) * (3 + 1j * w) + 60) < 1e-9 and round(w, 2) == 3.32
    assert round(-5 / 60 + 1 / 20, 3) == -0.033 and abs(1 + 12 * lag(w, 5, 1, 2, 3)) < 1e-9 and 0 < 12 < 20
    # quiz
    assert abs(((1 + 0.5j) * lag(1, 1, 1, 1)).real + 0.05 - 0.3) < 1e-12 and lag(1, 1, 1, 1) == -0.5j
    assert round(0.2 / 1.8, 3) == 0.111 and 5 - 2 == 3


# ---------------- lesson 110 ----------------

def n_sat(A):
    return 1 if A <= 1 else 2 / math.pi * (math.asin(1 / A) + math.sqrt(1 - 1 / A ** 2) / A)


def main_sine(g, k=1, n=20000):
    """Height of the k-th sine inside the wave g(sin)."""
    return 2 / n * sum(g(math.sin(2 * math.pi * i / n)) * math.sin(2 * math.pi * k * i / n) for i in range(n))


def sat_run(h=0.005, end=70):
    f = lambda x: (x[1], x[2], -3 * x[2] - 3 * x[1] - x[0] + 10 * max(-1, min(1, -x[0])))
    x, t, out = (0.1, 0.0, 0.0), 0.0, []
    while t < end:
        out.append((t, x[0]))
        k1 = f(x)
        k2 = f([a + h / 2 * b for a, b in zip(x, k1)])
        k3 = f([a + h / 2 * b for a, b in zip(x, k2)])
        k4 = f([a + h * b for a, b in zip(x, k3)])
        x = tuple(a + h / 6 * (p + 2 * q + 2 * r + u) for a, p, q, r, u in zip(x, k1, k2, k3, k4))
        t += h
    return out


def tops(run):
    return [run[i] for i in range(1, len(run) - 1) if run[i - 1][1] < run[i][1] >= run[i + 1][1]]


def wave_envelope():
    run = sat_run()
    pk = tops(run)
    end = [p for p in pk if p[0] > 45]
    assert round(max(y for _, y in end), 3) == 1.462 and round(end[-1][0] - end[-2][0], 2) in (3.63, 3.64)
    pts = [(0, 0.1)] + [p for p in pk if p[1] > 0.09 and p[0] > 1 and p[0] < 46]
    assert all(a[1] < b[1] + 1e-3 for a, b in zip(pts[1:], pts[2:]))
    s = Svg(720, 310, 'A wave that starts small and grows until it settles at size 1.46. The orange line drawn over its peaks is '
                      'the envelope. It climbs, then goes flat')
    pl = Plot(s, 60, 265, 630, 230, (0, 45), (-1.8, 1.8))
    X, Y = pl.X, pl.Y
    s.line(X(0), Y(0), X(45), Y(0), INK, 1.2)
    s.line(X(0), Y(-1.8), X(0), Y(1.8), INK, 1.2)
    for v in (-1, 1):
        label(s, X(0) - 8, Y(v) + 4, f'{v}'.replace('-', '−'), GREY, 12, 'end', 'normal')
    s.path('M ' + ' L '.join(f'{X(t):.1f} {Y(y):.1f}' for t, y in run[::8] if t <= 45), PURPLE, 2)
    pts = [p for p in pts if p[0] <= 45] + [(45, 1.462)]
    for sg in (1, -1):
        s.path('M ' + ' L '.join(f'{X(t):.1f} {Y(sg * y):.1f}' for t, y in pts), ORANGE, 3.2 if sg == 1 else 1.8,
               dash=None if sg == 1 else '6 5')
    label(s, X(1), Y(1.35), 'the envelope A(t): the size of the wave', ORANGE, 13.5, 'start')
    label(s, 375, 298, 'time in seconds', INK, 12.5, weight='normal')
    s.save('ssg531-wave-envelope.svg', OUT)


def relay_sine():
    M = 2
    sq = lambda v: M if v > 0 else -M if v < 0 else 0
    H = 4 * M / math.pi
    assert abs(main_sine(sq) - H) < 1e-3 and round(H, 2) == 2.55 and abs(main_sine(sq, 3) / H - 1 / 3) < 1e-3
    s = Svg(740, 300, 'A relay with M = 2. The input is a sine of size A. The output is a square wave of height 2. The biggest sine '
                      'inside that square wave has height 4M over pi, which is 2.55')
    for x0, name in ((40, 'in: a sine of size A'), (400, 'out: a square wave of height M')):
        pl = Plot(s, x0, 265, 300, 200, (0, 4 * math.pi), (-3, 3))
        X, Y = pl.X, pl.Y
        s.line(X(0), Y(0), X(4 * math.pi), Y(0), INK, 1.2)
        label(s, x0 + 150, 35, name, INK, 14)
        if x0 == 40:
            pl.curve(lambda t: 1.5 * math.sin(t), BLUE, 0, 4 * math.pi, w=3)
            s.line(X(math.pi / 2), Y(0), X(math.pi / 2), Y(1.5), BLUE, 1.6, '4 4')
            label(s, X(math.pi / 2) + 8, Y(0.6), 'A', BLUE, 15, 'start')
        else:
            d = f'M {X(0):.1f} {Y(0):.1f} '
            for k in range(4):
                v = M if k % 2 == 0 else -M
                d += f'L {X(k * math.pi):.1f} {Y(v):.1f} L {X((k + 1) * math.pi):.1f} {Y(v):.1f} '
            s.path(d + f'L {X(4 * math.pi):.1f} {Y(0):.1f}', ORANGE, 3)
            pl.curve(lambda t: H * math.sin(t), GREEN, 0, 4 * math.pi, w=2.6)
            label(s, x0 + 5, 288, 'orange: out, M = 2', ORANGE, 13, 'start')
            label(s, x0 + 150, 288, 'green: main sine, 4M/π', GREEN, 13, 'start')
    s.save('ssg531-relay-sine.svg', OUT)


def back_in_step():
    s = Svg(740, 230, 'Why the crossover frequency matters. A sine goes into L. At this frequency it comes out half a turn late, '
                      'which is upside down. The minus sign of the feedback turns it over again, so it arrives in step with '
                      'the wave that started')
    for i, (name, sg, col) in enumerate((('1. the wave starts', 1, BLUE), ('2. after L: upside down', -1, ORANGE),
                                         ('3. after the minus sign', 1, GREEN))):
        x0 = 25 + 245 * i
        pl = Plot(s, x0, 185, 200, 120, (0, 4 * math.pi), (-1.25, 1.25))
        assert abs(math.sin(0.7 - math.pi) + math.sin(0.7)) < 1e-12
        s.line(pl.X(0), pl.Y(0), pl.X(4 * math.pi), pl.Y(0), INK, 1.2)
        pl.curve(lambda t, g=sg: g * math.sin(t), col, 0, 4 * math.pi, w=3)
        label(s, x0 + 100, 40, name, col, 13.5)
        if i < 2:
            arrow(s, x0 + 207, 125, x0 + 238, 125, INK, 2.2)
    label(s, 370, 215, 'Wave 3 is in step with wave 1, so the loop can push itself', INK, 12.5, weight='normal')
    s.save('ssg531-back-in-step.svg', OUT)


def relay_crossing():
    L = lambda w: 2 / (1j * w * (1j * w + 1) * (1j * w + 2))
    r2 = math.sqrt(2)
    assert abs(L(r2) + 1 / 3) < 1e-12
    s = Svg(720, 310, 'The curve of 2 over s(s + 1)(s + 2), seen close up. It crosses the real axis at minus one third, when omega is '
                      '1.41. So its distance from 0 there is one third')
    pl = Plot(s, 50, 275, 440, 240, (-1.1, 0.3), (-0.65, 0.2))
    X, Y = pl.X, pl.Y
    axes0(s, pl)
    cpath(s, pl, [z for z in (L(w) for w in WS[1:]) if z.real > -1.1 and z.imag > -0.65], BLUE)
    s.line(X(-1 / 3), Y(0), X(0), Y(0), RED, 5)
    s.circle(X(-1 / 3), Y(0), 6, RED)
    label(s, X(-1 / 3) - 8, Y(0) - 12, '−1/3', RED, 14, 'end')
    label(s, X(0) + 7, Y(0) + 18, '0', INK, 13, 'start')
    label(s, 510, 90, 'blue: L, for ω from', BLUE, 13, 'start')
    label(s, 510, 110, 'slow to fast', BLUE, 13, 'start')
    label(s, 510, 150, 'red: the crossing,', RED, 13, 'start')
    label(s, 510, 170, 'at ω = 1.41', RED, 13, 'start')
    label(s, 510, 205, 'length |L| = 1/3', RED, 13, 'start')
    s.save('ssg531-relay-crossing.svg', OUT)


def saturation_gain():
    clip = lambda v: max(-1, min(1, 1.5 * v))
    assert abs(main_sine(clip) / 1.5 - n_sat(1.5)) < 1e-3 and round(n_sat(1.5), 3) == 0.781
    lo, hi = 1, 3
    for _ in range(60):
        m = (lo + hi) / 2
        lo, hi = (m, hi) if n_sat(m) > 0.8 else (lo, m)
    assert round(lo, 3) == 1.456
    s = Svg(740, 320, 'Left: a sine of size 1.5 with its tops cut flat at 1. The main sine inside it is 1.17 high, which is 0.781 of '
                      '1.5. Right: the gain N(A) stays at 1 up to size 1, then falls. It is 0.8 at size 1.46')
    pl = Plot(s, 30, 270, 310, 215, (0, 4 * math.pi), (-1.8, 1.8))
    X, Y = pl.X, pl.Y
    s.line(X(0), Y(0), X(4 * math.pi), Y(0), INK, 1.2)
    pl.curve(lambda t: 1.5 * math.sin(t), GREY, 0, 4 * math.pi, w=1.8)
    pl.curve(lambda t: clip(math.sin(t)), ORANGE, 0, 4 * math.pi, w=3.2)
    pl.curve(lambda t: 1.5 * n_sat(1.5) * math.sin(t), GREEN, 0, 4 * math.pi, w=2.2)
    assert round(1.5 * n_sat(1.5), 2) == 1.17
    label(s, 185, 30, 'a wave of size 1.5, cut at 1', INK, 14)
    label(s, 40, 290, 'grey: in', GREY, 12.5, 'start')
    label(s, 110, 290, 'orange: out', ORANGE, 12.5, 'start')
    label(s, 200, 290, 'green: main sine', GREEN, 12.5, 'start')
    pl = Plot(s, 420, 265, 290, 205, (0, 4), (0, 1.15))
    X, Y = pl.X, pl.Y
    pl.axes((0, 1, 2, 3, 4), (0, 0.5, 1), 'size A of the wave')
    pl.curve(n_sat, PURPLE, 0.01, 4, w=3)
    s.line(X(0), Y(0.8), X(lo), Y(0.8), RED, 1.6, '5 4')
    s.line(X(lo), Y(0.8), X(lo), Y(0), RED, 1.6, '5 4')
    s.circle(X(lo), Y(0.8), 5.5, RED)
    label(s, X(lo) + 10, Y(0.8) - 4, 'N = 0.8 at A = 1.46', RED, 13, 'start')
    label(s, 565, 30, 'the gain N(A)', INK, 14)
    s.save('ssg531-saturation-gain.svg', OUT)


def envelope_working():
    """Lesson 110's written steps and quiz answers."""
    r2, r3 = math.sqrt(2), math.sqrt(3)
    bottom = lambda s: s * (s + 1) * (s + 2)
    assert abs(bottom(1j * r2) + 6) < 1e-12 and round(3 * math.pi, 3) == 9.425 and round(8 / 9.425, 3) == 0.849
    assert round(r2, 3) == 1.414 and round(2 * math.pi / r2, 2) == 4.44 and round(6.283 / 1.414, 2) == 4.44
    assert round(0.88 / 0.849 - 1, 2) == 0.04 and round(4.55 / 4.44 - 1, 2) == 0.02
    # saturation: the hand steps for N(1.5), then the table
    assert round(1 / 1.5, 4) == 0.6667 and round(0.6667 ** 2, 4) == 0.4445 and round(math.sqrt(0.5555), 4) == 0.7453
    assert round(math.asin(1 / 1.5), 4) == 0.7297 and round(0.6667 * 0.7453, 4) == 0.4969
    assert round(0.7297 + 0.4969, 4) == 1.2266 and round(2 / math.pi, 4) == 0.6366 and round(0.6366 * 1.2266, 3) == 0.781
    assert [round(n_sat(a), 3) for a in (1, 1.4, 1.45, 1.456, 1.46, 1.5)] == [1, 0.825, 0.802, 0.8, 0.798, 0.781]
    assert abs(lag(r3, 10, 1, 1, 1) + 1.25) < 1e-12 and round(2 * math.pi / r3, 2) == 3.63
    assert [round(1.25 * n_sat(a), 2) for a in (1, 1.456, 2, 3)] == [1.25, 1.0, 0.76, 0.52]
    assert [round(0.75 * n_sat(a), 2) for a in (1, 1.456, 2, 3)] == [0.75, 0.6, 0.46, 0.31]
    assert round(100 * (1.462 / 1.456 - 1), 1) == 0.4 and round(100 * (3.64 / 3.63 - 1), 1) == 0.3
    # how much weaker the second-biggest sine is, coming out of the nonlinear part and then out of L
    clip = lambda v: max(-1, min(1, 1.456 * v))
    L1, L2 = lambda w: abs(2 / bottom(1j * w)), lambda w: abs(lag(w, 10, 1, 1, 1))
    assert round(main_sine(clip, 3) / main_sine(clip), 2) == 0.14
    assert round(L1(3 * r2) / L1(r2) / 3, 3) == 0.023 and round(0.14 * L2(3 * r3) / L2(r3), 3) == 0.008
    # quiz
    assert round(4 / (3 * math.pi), 3) == 0.424 and round(n_sat(4), 3) == 0.315 and 1 / 1.25 == 0.8
    assert round(math.asin(0.25), 4) == 0.2527 and round(math.sqrt(0.9375), 4) == 0.9682 and round(0.25 * 0.9682, 4) in (0.242, 0.2421)
    assert round(0.6366 * 0.4948, 3) == 0.315


if __name__ == '__main__':
    n = 0
    for fn in (pendulum_states, one_arrow, small_step, eigen_arrows, fast_and_slow, polar_spiral, repeated, zero_eigen,
               pendulum_working, pendulum_settles, tunnel_working, tunnel_circuit, centre_tips,
               lyapunov_working, energy_bowl, leftover_shrinks, downhill, polar_point, ring_rates, spread_squeeze,
               in_or_out, index_turns, index_count, trap_working,
               push_and_brake, adding_damping, folds, energy_in_out, mu_compare, lienard_example, split_idea, remainder_cases,
               gradient_or_not, s_and_k, split_working, loop_and_wedge, curve_of_points, slopes_to_disc, circle_working,
               tilted_line, popov_push, q_bounds, sector_shift, popov_working, wave_envelope, relay_sine, back_in_step,
               relay_crossing, saturation_gain, envelope_working):
        fn()
        n += 1
    print(n, 'checks passed')
