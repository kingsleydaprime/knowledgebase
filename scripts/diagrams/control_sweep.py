"""Draw the pictures added in the control theory picture sweep (from 2026-12-09), and check their numbers.

    python3 scripts/diagrams/control_sweep.py      # run from the vault root

The sweep (scripts/missing-pictures.py) found control lessons with no pictures and equation blocks
with no picture beside them. This script draws the pictures for them. Every number a picture
shows is computed here and asserted against the value the lesson prints.
Output: control-theory/images/sweep-*.svg.

Batch 1a (2026-12-09): modelling 1-5 (lessons 03-07).
Batch 1b (2026-12-09): block diagrams to steady-state error (lessons 09-19).
Batch 2 (2026-12-09): PID, root locus, frequency response, Nyquist 1 (lessons 21-29).
Batch 3a (2026-12-09): state space, controllability and pole placement (lessons 33-39).
Batch 3b (2026-12-09): Kalman filter, optimal control 1-4, LQR, LQG and MPC (lessons 41-47).
Batch 4 (2026-12-09): digital control, nonlinear systems, phase plane, limit cycles, Lyapunov, nonlinear design (48-66).
"""
import cmath
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from svgkit import INK, Svg  # noqa: E402
from maths_sweep import BLUE, GREEN, GREY, LIGHT, ORANGE, PURPLE, RED, Plot, arrow, box, contour  # noqa: E402
from control_theory import polymul, rk4, roots, tf_step  # noqa: E402

OUT = os.path.join('control-theory', 'images')


def close(a, b, tol=1e-3):
    return abs(a - b) <= tol


def poly(pl, ts, ys, col, w=2.5, dash=None):
    k = max(1, len(ts) // 300)                      # about 300 points is plenty on screen
    pts = list(zip(ts, ys))
    pts = pts[::k] + ([pts[-1]] if (len(pts) - 1) % k else [])
    d = 'M ' + ' L '.join(f'{pl.X(t):.1f} {pl.Y(y):.1f}' for t, y in pts)
    pl.s.path(d, col, w, dash=dash)


def peak(ts, ys):
    i = max(range(len(ys)), key=lambda k: ys[k])
    return ts[i], ys[i]


def first_cross(ts, ys, level):
    for i in range(1, len(ys)):
        if (ys[i - 1] - level) * (ys[i] - level) <= 0 and ys[i] != ys[i - 1]:
            f = (level - ys[i - 1]) / (ys[i] - ys[i - 1])
            return ts[i - 1] + f * (ts[i] - ts[i - 1])
    return None


# ---------------- drawing pieces: circuits and mechanics ----------------
# Each element is drawn lying along the x axis from (0, 0) to (L, 0), then turned into place.

class Part:
    def __init__(self, s, x1, y1, x2, y2):
        self.s = s
        self.L = math.hypot(x2 - x1, y2 - y1)
        a = math.degrees(math.atan2(y2 - y1, x2 - x1))
        s.add(f'<g transform="translate({x1:.1f} {y1:.1f}) rotate({a:.1f})">')

    def end(self):
        self.s.add('</g>')


def wire(s, x1, y1, x2, y2, col=INK, w=2):
    s.line(x1, y1, x2, y2, color=col, width=w)


def resistor(s, x1, y1, x2, y2, col=INK, body=40, peaks=6, amp=7):
    p = Part(s, x1, y1, x2, y2)
    a = (p.L - body) / 2
    pts = [f'L {a + body * (i + 0.5) / peaks:.1f} {amp if i % 2 else -amp}' for i in range(peaks)]
    s.path(f'M 0 0 L {a:.1f} 0 ' + ' '.join(pts) + f' L {a + body:.1f} 0 L {p.L:.1f} 0', col, 2)
    p.end()


def spring(s, x1, y1, x2, y2, col=INK):
    resistor(s, x1, y1, x2, y2, col, body=min(70, math.hypot(x2 - x1, y2 - y1) - 16), peaks=9, amp=9)


def inductor(s, x1, y1, x2, y2, col=INK, loops=4):
    p = Part(s, x1, y1, x2, y2)
    body = 10 * loops
    a = (p.L - body) / 2
    s.path(f'M 0 0 L {a:.1f} 0 ' + ' '.join(['a 5 5 0 0 1 10 0'] * loops) + f' L {p.L:.1f} 0', col, 2)
    p.end()


def capacitor(s, x1, y1, x2, y2, col=INK):
    p = Part(s, x1, y1, x2, y2)
    m = p.L / 2
    s.line(0, 0, m - 4, 0, col, 2)
    s.line(m + 4, 0, p.L, 0, col, 2)
    s.line(m - 4, -13, m - 4, 13, col, 3)
    s.line(m + 4, -13, m + 4, 13, col, 3)
    p.end()


def damper(s, x1, y1, x2, y2, col=INK):
    p = Part(s, x1, y1, x2, y2)
    a = (p.L - 40) / 2
    s.line(0, 0, a, 0, col, 2)
    s.path(f'M {a + 36:.1f} -11 L {a:.1f} -11 L {a:.1f} 11 L {a + 36:.1f} 11', col, 2)
    s.line(a + 22, -8, a + 22, 8, col, 3)
    s.line(a + 22, 0, p.L, 0, col, 2)
    p.end()


def source(s, x, y1, y2, label='', col=INK):
    """A voltage source standing upright between y1 (top, +) and y2 (bottom)."""
    m = (y1 + y2) / 2
    s.line(x, y1, x, m - 16, col, 2)
    s.line(x, m + 16, x, y2, col, 2)
    s.circle(x, m, 16, 'white', col)
    s.text(x, m - 3, '+', 13, col, weight='bold')
    s.text(x, m + 12, '−', 13, col, weight='bold')
    if label:
        s.text(x - 22, m + 5, label, 13, col, 'end', 'bold')


def wall(s, x, y1, y2, side=-1):
    """A fixed wall, hatched on `side` (-1 left, +1 right)."""
    s.line(x, y1, x, y2, INK, 3)
    y = y1 + 4
    while y < y2:
        s.line(x, y, x + side * 9, y + 9, GREY, 1.2)
        y += 10


def ground(s, x, y, w=60):
    s.line(x - w / 2, y, x + w / 2, y, INK, 3)
    xx = x - w / 2 + 4
    while xx < x + w / 2:
        s.line(xx, y, xx - 8, y + 9, GREY, 1.2)
        xx += 10


def mass(s, x, y, w, h, label, col=BLUE):
    s.rect(x, y, w, h, col, stroke=col, width=1.8, opacity=0.18)
    s.text(x + w / 2, y + h / 2 + 5, label, 15, INK, weight='bold')


def label(s, x, y, t, col=INK, size=13, anchor='middle', weight='bold'):
    s.text(x, y, t, size, col, anchor, weight)


def curved_arrow(s, cx, cy, r, a1, a2, col=INK, w=2):
    """A circular arrow around (cx, cy), from angle a1 to a2 in degrees (screen angles)."""
    p1 = (cx + r * math.cos(math.radians(a1)), cy + r * math.sin(math.radians(a1)))
    p2 = (cx + r * math.cos(math.radians(a2)), cy + r * math.sin(math.radians(a2)))
    sweep = 1 if a2 > a1 else 0
    large = 1 if abs(a2 - a1) > 180 else 0
    s.path(f'M {p1[0]:.1f} {p1[1]:.1f} A {r} {r} 0 {large} {sweep} {p2[0]:.1f} {p2[1]:.1f}', col, w)
    t = math.radians(a2) + (math.pi / 2 if sweep else -math.pi / 2)
    for d in (0.45, -0.45):
        s.line(p2[0], p2[1], p2[0] - 9 * math.cos(t + d), p2[1] - 9 * math.sin(t + d), col, w)


# ================= 03 Modelling 1 =================

def car_model():
    m, b, u = 1000.0, 50.0, 1000.0
    vss, tau = u / b, m / b
    assert vss == 20 and tau == 20 and u / m == 1.0
    v = lambda t: vss * (1 - math.exp(-t / tau))
    assert close(v(20), 12.64, 0.005) and close(v(80), 19.63, 0.005)
    s = Svg(760, 330, 'The car as a model. Left: the forces on the car, the engine push u = 1000 N forward and the drag '
                      'b v = 50 v backward, so m v-dot = u minus b v. Right: the speed that equation gives from rest, '
                      'starting at a slope of u/m = 1 m/s² and levelling off at u/b = 20 m/s; at 20 s it is 12.64 m/s, '
                      'at 80 s 19.63 m/s')
    # free body
    ground(s, 170, 200, 280)
    s.rect(95, 130, 150, 55, BLUE, stroke=BLUE, width=2, opacity=0.18)
    s.circle(130, 192, 10, INK)
    s.circle(210, 192, 10, INK)
    label(s, 170, 163, 'm = 1000 kg')
    arrow(s, 245, 150, 330, 150, GREEN, 3)
    label(s, 290, 140, 'u = 1000 N', GREEN)
    arrow(s, 95, 168, 25, 168, RED, 3)
    label(s, 60, 158, 'drag b v', RED)
    label(s, 170, 245, 'm v̇ = u − b v', INK, 16)
    label(s, 170, 268, 'b = 50 N per m/s', GREY, 12, weight='normal')
    # speed
    pl = Plot(s, 420, 280, 310, 220, (0, 100), (0, 22))
    pl.axes(xt=(0, 20, 40, 60, 80, 100), yt=(0, 5, 10, 15, 20), xl='time t (s)', yl='speed v (m/s)')
    s.line(pl.X(0), pl.Y(20), pl.X(100), pl.Y(20), GREY, 1, '4 3')
    s.line(pl.X(0), pl.Y(0), pl.X(20), pl.Y(20), ORANGE, 2, '6 4')
    label(s, pl.X(21), pl.Y(17), 'starts at slope u/m = 1 m/s²', ORANGE, 11, 'start')
    pl.curve(v, BLUE, 0, 100)
    pl.dot(20, v(20), BLUE)
    label(s, pl.X(22), pl.Y(v(20)) + 16, '12.64 at 20 s', BLUE, 11, 'start')
    label(s, pl.X(100), pl.Y(20) - 6, 'u/b = 20 m/s', GREY, 11, 'end')
    s.save('sweep-car-model.svg', OUT)


def analogy():
    # m x'' + c x' + k x = F with m=1, c=1, k=4; L C v'' + R C v' + v = vin with L=1, R=1, C=0.25
    m, c, k = 1.0, 1.0, 4.0
    L, R, C = 1.0, 1.0, 0.25
    # x/F = 1/(s²+s+4); with F = 4 N, x -> 1 m.   vC/vin = 1/(LC s² + RC s + 1) = 4/(s²+s+4)
    assert [L * C / (L * C), R * C / (L * C), 1 / (L * C)] == [1.0, 1.0, 4.0]
    assert [m, c, k] == [L, R, 1 / C]
    ts, ys = tf_step([4.0], [1.0, 1.0, 4.0], 12, 2400)
    ts2, ys2 = tf_step([4.0], [m, c, k], 12, 2400)
    assert max(abs(a - b) for a, b in zip(ys, ys2)) < 1e-12
    tp, yp = peak(ts, ys)
    assert close(yp, 1.444, 0.002) and close(tp, 1.62, 0.01)
    s = Svg(760, 490, 'The same equation in different clothes. Left: a mass m = 1 kg on a spring k = 4 N/m and damper '
                      'c = 1 N·s/m, pushed by F. Right: an RLC circuit with L = 1 H, R = 1 ohm, C = 0.25 F, driven by '
                      'v_in. Mass matches inductance, damping matches resistance, the spring matches 1/C. Below: a 4 N '
                      'push and a 1 V step give the very same curve, peaking at 1.44 at 1.62 s and settling at 1')
    # suspension, standing up
    ground(s, 120, 230, 160)
    spring(s, 85, 230, 85, 120, GREEN)
    damper(s, 155, 230, 155, 120, ORANGE)
    mass(s, 60, 80, 120, 40, 'm = 1', BLUE)
    arrow(s, 120, 30, 120, 76, RED, 2.5)
    label(s, 132, 48, 'F', RED, 15, 'start')
    label(s, 72, 180, 'k = 4', GREEN, 13, 'end')
    label(s, 172, 180, 'c = 1', ORANGE, 13, 'start')
    arrow(s, 205, 82, 205, 118, PURPLE, 2)
    label(s, 212, 105, 'x', PURPLE, 14, 'start')
    # RLC
    x0, x1, yT, yB = 450, 690, 70, 220
    source(s, x0, yT, yB, '', RED)
    label(s, x0 + 22, 150, 'v_in', RED, 13, 'start')
    resistor(s, x0, yT, 535, yT, ORANGE)
    inductor(s, 535, yT, 620, yT, BLUE)
    wire(s, 620, yT, x1, yT)
    capacitor(s, x1, yT, x1, yB, GREEN)
    wire(s, x0, yB, x1, yB)
    label(s, 492, yT - 16, 'R = 1', ORANGE)
    label(s, 578, yT - 16, 'L = 1', BLUE)
    label(s, x1 + 18, 140, 'C = 0.25', GREEN, 13, 'start')
    label(s, x1 - 14, 175, 'v_C', PURPLE, 13, 'end')
    # matches
    for i, (a, b2, col) in enumerate([('mass m', 'inductance L', BLUE), ('damping c', 'resistance R', ORANGE),
                                      ('spring k', '1 / capacitance', GREEN)]):
        label(s, 340, 120 + 28 * i, f'{a}  ↔  {b2}', col, 12.5)
    # shared response
    pl = Plot(s, 200, 430, 420, 150, (0, 12), (0, 1.6))
    pl.axes(xt=(0, 2, 4, 6, 8, 10, 12), yt=(0, 0.5, 1, 1.5), xl='time (s)', yl='x in m, or v_C in V')
    s.line(pl.X(0), pl.Y(1), pl.X(12), pl.Y(1), GREY, 1, '4 3')
    poly(pl, ts, ys, PURPLE)
    pl.dot(tp, yp, PURPLE)
    label(s, pl.X(tp) + 8, pl.Y(yp) - 4, f'peak {yp:.2f} at {tp:.2f} s', PURPLE, 11, 'start')
    label(s, pl.X(12), pl.Y(1) - 6, 'both curves: 4/(s² + s + 4)', INK, 11, 'end')
    s.save('sweep-analogy.svg', OUT)


def laplace_map():
    m, b = 1000.0, 50.0
    assert close(1 / b, 0.02, 1e-12) and m / b == 20.0
    s = Svg(760, 300, 'What the Laplace transform does to the car equation, stage by stage. In the time world, '
                      'm v-dot + b v = u is a differential equation. Laplace turns every derivative into a times-s, '
                      'giving m s V + b V = U, which is plain algebra. Factor and divide to get G(s) = V/U = 1/(ms + b) '
                      '= 1/(1000 s + 50) = 0.02/(20 s + 1)')
    label(s, 130, 30, 'time world', BLUE, 15)
    label(s, 500, 30, 's world', GREEN, 15)
    s.line(300, 40, 300, 285, GREY, 1, '5 4')
    box(s, 30, 50, 200, 60, 'm v̇ + b v = u', BLUE, 15, 'a differential equation')
    box(s, 380, 50, 240, 60, 'm s V + b V = U', GREEN, 15, 'an algebra equation')
    arrow(s, 232, 80, 376, 80, INK, 2.5)
    label(s, 304, 70, 'v̇ → s V', INK, 12)
    label(s, 304, 100, 'from rest', GREY, 11, weight='normal')
    box(s, 380, 140, 240, 50, '(m s + b) V = U', GREEN, 15, None)
    arrow(s, 500, 112, 500, 136, INK, 2)
    label(s, 630, 168, 'factor out V', GREY, 11, 'start', 'normal')
    box(s, 340, 215, 320, 60, 'G(s) = V/U = 1/(m s + b)', GREEN, 15, '= 1/(1000 s + 50) = 0.02/(20 s + 1)')
    arrow(s, 500, 192, 500, 211, INK, 2)
    label(s, 670, 240, 'divide', GREY, 11, 'start', 'normal')
    label(s, 130, 170, 'joining parts here means', GREY, 12, weight='normal')
    label(s, 130, 188, 'messy substitution', GREY, 12, weight='normal')
    label(s, 130, 230, 'joining parts there is', GREY, 12, weight='normal')
    label(s, 130, 248, 'just multiplying', GREEN, 12)
    s.save('sweep-laplace-map.svg', OUT)


# ================= 04 Modelling 2 =================

def rlc_step():
    L, C, R = 1.0, 0.25, 1.0
    den = [L * C, R * C, 1.0]
    assert [d / den[0] for d in den] == [1.0, 1.0, 4.0]
    wn = math.sqrt(4.0)
    zeta = 1.0 / (2 * wn)
    assert wn == 2 and zeta == 0.25
    os_ = math.exp(-math.pi * zeta / math.sqrt(1 - zeta ** 2))
    assert close(os_, 0.444, 0.001)
    ts, ys = tf_step([1.0], den, 14, 2800)
    tp, yp = peak(ts, ys)
    assert close(yp, 1 + os_, 0.002) and close(tp, math.pi / (wn * math.sqrt(1 - zeta ** 2)), 0.01)
    s = Svg(760, 300, 'The series RLC circuit with L = 1 H, R = 1 ohm, C = 0.25 F, output across the capacitor. Its '
                      'transfer function is 4/(s² + s + 4): natural frequency 2 rad/s, damping ratio 0.25. A 1 V step '
                      'overshoots to 1.44 V (44 percent) at 1.62 s, then rings down to 1 V')
    x0, x1, yT, yB = 50, 300, 80, 230
    source(s, x0, yT, yB, '', RED)
    label(s, x0 + 22, 160, 'V', RED, 14, 'start')
    resistor(s, x0, yT, 140, yT, ORANGE)
    inductor(s, 140, yT, 230, yT, BLUE)
    wire(s, 230, yT, x1, yT)
    capacitor(s, x1, yT, x1, yB, GREEN)
    wire(s, x0, yB, x1, yB)
    label(s, 95, yT - 16, 'R = 1 Ω', ORANGE)
    label(s, 185, yT - 16, 'L = 1 H', BLUE)
    label(s, x1 - 16, 150, 'C = 0.25 F', GREEN, 13, 'end')
    label(s, x1 + 16, 165, 'V_C', PURPLE, 14, 'start')
    label(s, 175, 270, 'V_C / V = 4 / (s² + s + 4)', INK, 14)
    pl = Plot(s, 420, 250, 310, 190, (0, 14), (0, 1.6))
    pl.axes(xt=(0, 2, 4, 6, 8, 10, 12, 14), yt=(0, 0.5, 1, 1.5), xl='time (s)', yl='V_C (V), 1 V step in')
    s.line(pl.X(0), pl.Y(1), pl.X(14), pl.Y(1), GREY, 1, '4 3')
    poly(pl, ts, ys, PURPLE)
    pl.dot(tp, yp, RED)
    label(s, pl.X(tp) + 8, pl.Y(yp) - 2, f'{yp:.2f} V at {tp:.2f} s: 44% over', RED, 11, 'start')
    label(s, pl.X(14), pl.Y(1) + 16, 'ω_n = 2, ζ = 0.25', GREY, 11, 'end', 'normal')
    s.save('sweep-rlc-step.svg', OUT)


def mesh_current():
    # every component 1: I2/V = s² / (2s² + 2s + 1); step V = 1 -> I2(s) = s / (2s² + 2s + 1)
    # Δ = (1 + s)(s + 1 + 1/s) - s², times s: (1+s)(s² + s + 1) - s³ = 2s² + 2s + 1
    assert polymul([1, 1], [1, 1, 1]) == [1, 2, 2, 1]
    i2 = lambda t: 0.5 * math.exp(-t / 2) * (math.cos(t / 2) - math.sin(t / 2))
    ts, ys = tf_step([1.0, 0.0, 0.0], [2.0, 2.0, 1.0], 12, 4800)
    assert max(abs(y - i2(t)) for t, y in zip(ts[1:], ys[1:])) < 1e-6
    assert close(i2(0), 0.5, 1e-12) and close(first_cross(ts, ys, 0.0), math.pi / 2, 0.005)
    tmin = min(range(len(ys)), key=lambda k: ys[k])
    assert close(ts[tmin], math.pi, 0.005) and close(ys[tmin], -0.104, 0.001)
    s = Svg(760, 310, 'Mesh analysis on the two-loop circuit with every part equal to 1. Left: loop 1 holds the source '
                      'V, R1 and the shared inductor L; loop 2 holds L, R2 and C; mesh currents I1 and I2 circulate '
                      'clockwise. Right: after a 1 V step, I2 jumps to 0.5 A, swings to -0.104 A at 3.14 s, and settles '
                      'to zero, because the capacitor blocks steady current: I2/V = s²/(2s² + 2s + 1)')
    x0, xm, x1, yT, yB = 50, 190, 330, 70, 230
    source(s, x0, yT, yB, '', RED)
    label(s, x0 + 22, 155, 'V', RED, 14, 'start')
    resistor(s, x0, yT, xm, yT, ORANGE)
    inductor(s, xm, yT, xm, yB, BLUE)
    resistor(s, xm, yT, x1, yT, ORANGE)
    capacitor(s, x1, yT, x1, yB, GREEN)
    wire(s, x0, yB, x1, yB)
    label(s, 120, yT - 16, 'R₁ = 1', ORANGE)
    label(s, 260, yT - 16, 'R₂ = 1', ORANGE)
    label(s, xm + 12, 210, 'L = 1', BLUE, 12, 'start')
    label(s, x1 + 18, 155, 'C = 1', GREEN, 12, 'start')
    curved_arrow(s, 125, 150, 30, 200, 480, PURPLE)
    label(s, 125, 156, 'I₁', PURPLE, 14)
    curved_arrow(s, 262, 150, 30, 200, 480, PURPLE)
    label(s, 262, 156, 'I₂', PURPLE, 14)
    label(s, 190, 275, 'shared L: −Ls off the diagonal', GREY, 12, weight='normal')
    pl = Plot(s, 440, 250, 290, 190, (0, 12), (-0.2, 0.6))
    pl.axes(xt=(0, 2, 4, 6, 8, 10, 12), yt=(-0.2, 0, 0.2, 0.4, 0.6), xl='time (s)', yl='I₂ (A), 1 V step in')
    s.line(pl.X(0), pl.Y(0), pl.X(12), pl.Y(0), GREY, 1, '4 3')
    poly(pl, ts, ys, PURPLE)
    pl.dot(0, 0.5, PURPLE)
    label(s, pl.X(0.3), pl.Y(0.5) - 6, 'jumps to 0.5', PURPLE, 11, 'start')
    pl.dot(ts[tmin], ys[tmin], RED)
    label(s, pl.X(ts[tmin]) + 6, pl.Y(ys[tmin]) + 16, f'{ys[tmin]:.3f} at {ts[tmin]:.2f} s', RED, 11, 'start')
    label(s, pl.X(12), pl.Y(0) - 8, 'settles to 0', GREY, 11, 'end', 'normal')
    s.save('sweep-mesh-current.svg', OUT)


def opamp_pi():
    R1, R2, C = 10e3, 20e3, 100e-6
    Kp, Ki = R2 / R1, 1 / (R1 * C)
    assert Kp == 2 and close(Ki, 1.0, 1e-12)
    u = lambda t: Kp + Ki * t
    assert u(4) == 6
    s = Svg(760, 320, 'An op-amp PI controller. Left: an inverting amplifier with input resistor R1 = 10 kilohm and '
                      'feedback R2 = 20 kilohm in series with C = 100 microfarad, so Kp = R2/R1 = 2 and '
                      'Ki = 1/(R1 C) = 1 per second. Right: for a 1 V step error, the output (sign flipped back by a '
                      'second inverter) jumps to Kp = 2 V at once and then climbs by Ki = 1 V every second, reaching 6 V at 4 s')
    # op-amp triangle: inputs at x=200, tip at x=290, centre y=180
    s.path('M 200 140 L 200 220 L 290 180 Z', INK, 2, fill='white')
    label(s, 210, 166, '−', INK, 16, 'start')
    label(s, 210, 210, '+', INK, 15, 'start')
    wire(s, 200, 160, 160, 160)
    resistor(s, 40, 160, 160, 160, ORANGE)
    s.circle(40, 160, 4, INK)
    label(s, 40, 148, 'V_i', RED, 14)
    label(s, 100, 144, 'R₁ = 10 kΩ', ORANGE, 12)
    wire(s, 200, 200, 180, 200)
    wire(s, 180, 200, 180, 245)
    ground(s, 180, 245, 30)
    wire(s, 160, 160, 160, 80)
    resistor(s, 160, 80, 240, 80, ORANGE)
    capacitor(s, 240, 80, 320, 80, GREEN)
    wire(s, 320, 80, 320, 180)
    wire(s, 290, 180, 340, 180)
    s.circle(340, 180, 4, INK)
    label(s, 350, 185, 'V_o', BLUE, 14, 'start')
    label(s, 200, 64, 'R₂ = 20 kΩ', ORANGE, 12)
    label(s, 280, 64, 'C = 100 μF', GREEN, 12)
    label(s, 190, 280, 'V_o/V_i = −(R₂/R₁ + 1/(R₁Cs))', INK, 13)
    label(s, 190, 300, 'K_p = 2,  K_i = 1 per second', GREY, 12, weight='normal')
    pl = Plot(s, 460, 260, 270, 200, (-0.5, 4), (0, 7))
    pl.axes(xt=(0, 1, 2, 3, 4), yt=(0, 2, 4, 6), xl='time (s)', yl='controller output (V)')
    poly(pl, [-0.5, 0, 0, 4], [0, 0, 2, 6], BLUE)
    s.line(pl.X(0), pl.Y(2), pl.X(4), pl.Y(2), GREY, 1, '4 3')
    label(s, pl.X(0.1), pl.Y(2) + 16, 'P part: jumps to K_p × 1 V = 2 V', ORANGE, 11, 'start')
    label(s, pl.X(1.2), pl.Y(4.6), 'I part: +1 V each second', GREEN, 11, 'start')
    pl.dot(4, 6, BLUE)
    label(s, pl.X(4) - 6, pl.Y(6) - 8, '6 V at 4 s', BLUE, 11, 'end')
    s.save('sweep-opamp-pi.svg', OUT)


def loading():
    # loaded: 1/(s² + 3s + 1); product of two unloaded stages: 1/(s+1)²
    p = sorted(r.real for r in roots([1, 3, 1]))
    assert close(p[0], -2.618, 0.001) and close(p[1], -0.382, 0.001)
    assert polymul([1, 1], [1, 1]) == [1, 2, 1]
    ts, yl = tf_step([1.0], [1.0, 3.0, 1.0], 12, 2400)
    _, yu = tf_step([1.0], [1.0, 2.0, 1.0], 12, 2400)
    tl, tu = first_cross(ts, yl, 0.5), first_cross(ts, yu, 0.5)
    assert close(tu, 1.678, 0.002) and close(tl, 2.225, 0.002)
    s = Svg(760, 320, 'Loading. Left: two RC stages in a row, R = 1 ohm and C = 1 F each. Right: the real response, '
                      '1/(s² + 3s + 1) with poles at -0.38 and -2.62, reaches half way at 2.22 s; the product of two '
                      'separate stages, 1/(s + 1)², would reach it at 1.68 s. The second stage drains current from '
                      'the first, so the real circuit is slower')
    x0, yT, yB = 40, 90, 220
    source(s, x0, yT, yB, '', RED)
    label(s, x0 + 22, 160, 'V_i', RED, 13, 'start')
    resistor(s, x0, yT, 150, yT, ORANGE)
    capacitor(s, 150, yT, 150, yB, GREEN)
    resistor(s, 150, yT, 270, yT, ORANGE)
    capacitor(s, 270, yT, 270, yB, GREEN)
    wire(s, x0, yB, 270, yB)
    wire(s, 270, yT, 320, yT)
    s.circle(320, yT, 4, INK)
    label(s, 330, yT + 5, 'V_o', BLUE, 13, 'start')
    label(s, 95, yT - 16, 'R', ORANGE)
    label(s, 215, yT - 16, 'R', ORANGE)
    label(s, 138, 175, 'C', GREEN, 13, 'end')
    label(s, 258, 175, 'C', GREEN, 13, 'end')
    arrow(s, 165, yT + 22, 215, yT + 22, PURPLE, 1.8)
    label(s, 190, yT + 42, 'stage 2 draws current', PURPLE, 11)
    label(s, 175, 260, 'stage 1 alone: 1/(s + 1)', GREY, 12, weight='normal')
    label(s, 175, 280, 'joined: 1/(s² + 3s + 1), not 1/(s + 1)²', INK, 12.5)
    pl = Plot(s, 440, 260, 290, 200, (0, 12), (0, 1.05))
    pl.axes(xt=(0, 2, 4, 6, 8, 10, 12), yt=(0, 0.5, 1), xl='time (s)', yl='V_o (V), 1 V step in')
    s.line(pl.X(0), pl.Y(0.5), pl.X(12), pl.Y(0.5), GREY, 1, '4 3')
    poly(pl, ts, yu, GREY, 2, '6 4')
    poly(pl, ts, yl, BLUE)
    pl.dot(tu, 0.5, GREY, 4)
    pl.dot(tl, 0.5, BLUE, 4)
    label(s, pl.X(tl) + 8, pl.Y(0.5) + 16, f'real: {tl:.2f} s', BLUE, 11, 'start')
    label(s, pl.X(tu) - 6, pl.Y(0.5) - 8, f'product: {tu:.2f} s', GREY, 11, 'end')
    s.save('sweep-loading.svg', OUT)


# ================= 05 Modelling 3 =================

def two_mass_drawing(s, y, show_f=True):
    wall(s, 30, y - 45, y + 45, -1)
    wall(s, 590, y - 45, y + 45, 1)
    spring(s, 30, y, 130, y, GREEN)
    mass(s, 130, y - 30, 90, 60, 'm₁', BLUE)
    spring(s, 220, y - 15, 380, y - 15, GREEN)
    damper(s, 220, y + 15, 380, y + 15, ORANGE)
    mass(s, 380, y - 30, 90, 60, 'm₂', BLUE)
    spring(s, 470, y, 590, y, GREEN)
    label(s, 80, y - 18, 'k₁', GREEN)
    label(s, 300, y - 32, 'k₂', GREEN)
    label(s, 300, y + 45, 'b', ORANGE)
    label(s, 530, y - 18, 'k₃', GREEN)
    if show_f:
        arrow(s, 120, y - 60, 170, y - 60, RED, 2.5)
        label(s, 110, y - 55, 'f', RED, 15, 'end')
    for x, t in ((175, 'x₁'), (425, 'x₂')):
        arrow(s, x - 20, y + 48, x + 20, y + 48, PURPLE, 1.8)
        label(s, x, y + 68, t, PURPLE, 13)


def two_mass():
    s = Svg(640, 290, 'The two-mass system: mass m1 tied to the left wall by spring k1, mass m2 tied to the right wall '
                      'by spring k3, and between them a spring k2 beside a damper b. Force f pushes m1; x1 and x2 are '
                      'the two displacements, one equation at each. The diagonal of each equation collects '
                      'everything touching that mass; k2 and b, shared, appear off the diagonal')
    two_mass_drawing(s, 120)
    label(s, 320, 240, 'at x₁:  (m₁s² + bs + k₁ + k₂) X₁ − (bs + k₂) X₂ = F', INK, 13)
    label(s, 320, 265, 'at x₂:  −(bs + k₂) X₁ + (m₂s² + bs + k₂ + k₃) X₂ = 0', INK, 13)
    s.save('sweep-two-mass.svg', OUT)


def two_mass_modes():
    # all ones; a = s²+s+2, b = s+1 -> (a-b)(a+b) = (s²+1)(s²+2s+3)
    a, bb = [1, 1, 2], [0, 1, 1]
    assert [x - y for x, y in zip(a, bb)] == [1, 0, 1] and [x + y for x, y in zip(a, bb)] == [1, 2, 3]
    lhs = [x - y for x, y in zip(polymul(a, a), polymul(bb, bb))]
    assert lhs == polymul([1, 0, 1], [1, 2, 3])

    def f(t, z):
        x1, v1, x2, v2 = z
        a1 = -x1 - (x1 - x2) - (v1 - v2)
        a2 = -x2 - (x2 - x1) - (v2 - v1)
        return [v1, a1, v2, a2]
    ts, zt = rk4(f, [0.1, 0, 0.1, 0], 0, 12, 4800)
    _, zo = rk4(f, [0.1, 0, -0.1, 0], 0, 12, 4800)
    # together: x1 = x2 = 0.1 cos t for ever
    assert max(abs(z[0] - 0.1 * math.cos(t)) for t, z in zip(ts, zt)) < 1e-9
    assert max(abs(z[0] - z[2]) for z in zt) < 1e-12
    # opposite: s² + 2s + 3 -> envelope e^{-t}, frequency sqrt 2
    assert max(abs(z[0] + z[2]) for z in zo) < 1e-12
    env = lambda t: 0.1 * math.exp(-t) * math.sqrt(1 + 0.5)   # amplitude of cos + sin/sqrt2 part
    assert all(abs(z[0]) <= env(t) + 1e-9 for t, z in zip(ts, zo))
    assert abs(zo[-1][0]) < 1e-6
    s = Svg(760, 350, 'The two natural motions of the two-mass system with every value 1. Left: both masses start '
                      '0.1 m to the right and move together; the middle spring and damper never stretch, so they '
                      'bounce for ever at 1 rad/s: the poles at plus and minus j. Right: the masses start 0.1 m apart in '
                      'opposite directions; that stretches the damper, so the motion dies away within about 5 s: '
                      'the poles of s² + 2s + 3, at -1 plus or minus 1.41 j')
    for k, (zs, title, sub) in enumerate([(zt, 'moving together', 's² + 1: never dies'),
                                          (zo, 'moving apart', 's² + 2s + 3: dies away')]):
        x0 = 60 + k * 370
        label(s, x0 + 140, 30, title, INK, 14)
        label(s, x0 + 140, 50, sub, GREY, 12, weight='normal')
        pl = Plot(s, x0, 280, 290, 200, (0, 12), (-0.12, 0.12))
        pl.axes(xt=(0, 2, 4, 6, 8, 10, 12), yt=(-0.1, 0, 0.1), xl='time (s)', yl='position (m)')
        s.line(pl.X(0), pl.Y(0), pl.X(12), pl.Y(0), GREY, 1, '4 3')
        poly(pl, ts, [z[0] for z in zs], BLUE, 2.5)
        poly(pl, ts, [z[2] for z in zs], ORANGE, 2.5, '6 4')
    label(s, 380, 340, 'blue: x₁    orange dashed: x₂', INK, 12)
    s.save('sweep-two-mass-modes.svg', OUT)


# ================= 06 Modelling 4 =================

def disk(s, cx, cy, rx, ry, col, text):
    s.add(f'<ellipse cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry}" fill="{col}" fill-opacity="0.18" '
          f'stroke="{col}" stroke-width="1.8"/>')
    label(s, cx, cy + 5, text, INK, 14)


def two_inertia():
    s = Svg(700, 260, 'The two-inertia system: torque T turns inertia J1, which has a damper B1 to ground; a shaft of '
                      'stiffness K joins it to inertia J2, which has a damper B2 to ground. One equation per angle: '
                      'theta1 and theta2. The shaft twists by theta1 minus theta2, so K is shared and appears off the diagonal')
    y = 110
    wire(s, 40, y, 150, y, INK, 4)
    curved_arrow(s, 80, y, 26, 120, 400, RED)
    label(s, 80, y - 38, 'T', RED, 15)
    disk(s, 175, y, 25, 60, BLUE, 'J₁')
    # shaft as a spring
    spring(s, 200, y, 440, y, GREEN)
    label(s, 320, y - 20, 'shaft K', GREEN)
    disk(s, 465, y, 25, 60, BLUE, 'J₂')
    wire(s, 490, y, 540, y, INK, 4)
    for cx, nm in ((175, 'B₁'), (465, 'B₂')):
        damper(s, cx, y + 60, cx, y + 120, ORANGE)
        ground(s, cx, y + 120, 40)
        label(s, cx + 22, y + 98, nm, ORANGE, 13, 'start')
    for cx, nm in ((175, 'θ₁'), (465, 'θ₂')):
        curved_arrow(s, cx, y, 78, -120, -60, PURPLE, 1.8)
        label(s, cx, y - 86, nm, PURPLE, 13)
    label(s, 620, 95, 'twist of the', GREY, 12, weight='normal')
    label(s, 620, 113, 'shaft: θ₁ − θ₂', GREY, 12, weight='normal')
    s.save('sweep-two-inertia.svg', OUT)


def gear_teeth(s, cx, cy, r, n, col):
    pts = []
    for i in range(2 * n):
        a = math.pi * i / n
        rr = r + (5 if i % 2 == 0 else -2)
        pts.append(f'{cx + rr * math.cos(a):.1f} {cy + rr * math.sin(a):.1f}')
    s.path('M ' + ' L '.join(pts) + ' Z', col, 1.5, fill=col)
    s.add(f'<circle cx="{cx}" cy="{cy}" r="{r - 3}" fill="white" fill-opacity="0.8"/>')
    s.circle(cx, cy, 4, INK)


def gears():
    N1, N2 = 25, 100
    th1, T1 = 360.0, 1.0
    th2, T2 = th1 * N1 / N2, T1 * N2 / N1
    assert th2 == 90 and T2 == 4 and T1 * th1 == T2 * th2
    s = Svg(700, 330, 'Gears with N1 = 25 teeth driving N2 = 100. Turning the small gear one full turn, 360 degrees, '
                      'turns the big one a quarter turn, 90 degrees, the other way. A 1 N·m torque in becomes 4 N·m '
                      'out. Work in equals work out: 1 × 360 = 4 × 90')
    r1, r2 = 30, 120
    c1, c2 = (150, 165), (150 + r1 + r2, 165)
    gear_teeth(s, *c1, r1, 12, ORANGE)
    gear_teeth(s, *c2, r2, 48, BLUE)
    curved_arrow(s, *c1, r1 + 20, 110, 400, RED)
    curved_arrow(s, *c2, r2 + 18, 40, -40, PURPLE)
    label(s, c1[0], c1[1] + r1 + 62, 'N₁ = 25', ORANGE, 14)
    label(s, c1[0], c1[1] + r1 + 82, 'θ₁ = 360°,  T₁ = 1 N·m', RED, 12)
    label(s, c2[0], 22, 'N₂ = 100', BLUE, 14)
    label(s, 480, 120, 'θ₂ = 90°', PURPLE, 15, 'start')
    label(s, 480, 145, 'T₂ = 4 N·m', PURPLE, 15, 'start')
    label(s, 480, 195, 'θ₂/θ₁ = N₁/N₂ = 1/4', INK, 13, 'start')
    label(s, 480, 215, 'T₂/T₁ = N₂/N₁ = 4', INK, 13, 'start')
    label(s, 480, 250, 'slower, stronger,', GREY, 12, 'start', 'normal')
    label(s, 480, 268, 'turning the other way', GREY, 12, 'start', 'normal')
    s.save('sweep-gears.svg', OUT)


def reflect():
    Jm, JL, BL, N1, N2 = 0.5, 8.0, 4.0, 25, 100
    r2 = (N1 / N2) ** 2
    Jeq, Beq = Jm + JL * r2, BL * r2
    assert r2 == 1 / 16 and Jeq == 1 and Beq == 0.25
    s = Svg(760, 300, 'Reflecting a load through gears. Top: a motor with Jm = 0.5 kg·m² drives, through 25:100 '
                      'gears, a load of 8 kg·m² with 4 N·m·s/rad of damping. Bottom: what the motor feels, as if '
                      'the gears were not there: the load shrinks by (25/100)² = 1/16, so 0.5 + 8/16 = 1 kg·m² of '
                      'inertia and 4/16 = 0.25 N·m·s/rad of damping')
    box(s, 30, 50, 150, 60, 'motor', ORANGE, 15, 'J_m = 0.5')
    wire(s, 180, 80, 260, 80, INK, 4)
    box(s, 260, 50, 120, 60, 'gears', GREY, 15, '25 : 100')
    wire(s, 380, 80, 460, 80, INK, 4)
    box(s, 460, 50, 220, 60, 'load', BLUE, 15, 'J = 8 · B = 4')
    label(s, 380, 150, '× (N₁/N₂)² = × (1/4)² = × 1/16', PURPLE, 14)
    arrow(s, 570, 115, 570, 185, PURPLE, 2)
    arrow(s, 105, 115, 105, 185, GREY, 1.5)
    box(s, 30, 190, 650, 70, 'motor alone, with the load folded in', GREEN, 15,
        'J_eq = 0.5 + 8 × 1/16 = 1   ·   B_eq = 4 × 1/16 = 0.25')
    label(s, 380, 290, 'a 16× heavier load feels like an equal partner to the motor', GREY, 12, weight='normal')
    s.save('sweep-gear-reflect.svg', OUT)


def dc_motor():
    s = Svg(760, 300, 'The DC motor, two halves joined by the two constants. Left, electrical: the armature voltage '
                      'e_a drives current i_a through resistance R_a and inductance L_a against the back emf '
                      'e_b = K_b omega. Right, mechanical: the current makes torque T_m = K_t i_a, which turns inertia J '
                      'against damping B. Faster spin, bigger back emf, less current: the motor brakes itself')
    x0, x1, yT, yB = 50, 320, 80, 230
    source(s, x0, yT, yB, '', RED)
    label(s, x0 + 22, 160, 'e_a', RED, 14, 'start')
    resistor(s, x0, yT, 160, yT, ORANGE)
    inductor(s, 160, yT, 260, yT, BLUE)
    wire(s, 260, yT, x1, yT)
    wire(s, x1, yT, x1, 125)
    s.circle(x1, 155, 30, 'white', INK)
    label(s, x1, 161, 'M', INK, 18)
    wire(s, x1, 185, x1, yB)
    wire(s, x0, yB, x1, yB)
    label(s, x1 - 40, 140, '+', INK, 14)
    label(s, x1 - 40, 182, '−', INK, 14)
    label(s, x1 - 50, 163, 'e_b', PURPLE, 13, 'end')
    label(s, 105, yT - 16, 'R_a', ORANGE)
    label(s, 210, yT - 16, 'L_a', BLUE)
    arrow(s, 90, yT + 18, 130, yT + 18, GREEN, 1.8)
    label(s, 110, yT + 36, 'i_a', GREEN, 13)
    # shaft
    wire(s, x1 + 30, 155, 470, 155, INK, 4)
    disk(s, 495, 155, 25, 60, BLUE, 'J')
    wire(s, 520, 155, 560, 155, INK, 4)
    damper(s, 495, 215, 495, 265, ORANGE)
    ground(s, 495, 265, 40)
    label(s, 517, 248, 'B', ORANGE, 13, 'start')
    curved_arrow(s, 495, 155, 75, -125, -55, PURPLE, 1.8)
    label(s, 495, 70, 'ω = θ̇_m', PURPLE, 13)
    label(s, 650, 110, 'T_m = K_t i_a', GREEN, 14)
    label(s, 650, 140, 'e_b = K_b ω', PURPLE, 14)
    label(s, 650, 180, 'back emf fights', GREY, 12, weight='normal')
    label(s, 650, 198, 'the supply', GREY, 12, weight='normal')
    s.save('sweep-dc-motor.svg', OUT)


def torque_speed():
    ea, w_nl, T_st, Ra = 100.0, 50.0, 100.0, 2.0
    Kb, Kt = ea / w_nl, Ra * T_st / ea
    assert Kb == 2 and Kt == 2
    T = lambda w: Kt / Ra * ea - Kt * Kb / Ra * w      # steady: T = (Kt/Ra) ea - (Kt Kb/Ra) w
    assert T(0) == T_st and T(w_nl) == 0 and T(25) == 50
    s = Svg(660, 330, 'The torque-speed line of the motor at e_a = 100 V: stall torque 100 N·m at zero speed, no-load '
                      'speed 50 rad/s at zero torque. The stall end gives K_t = R_a T_st / e_a = 2 × 100/100 = 2; '
                      'the no-load end gives K_b = e_a / omega = 100/50 = 2. In between, T = 100 - 2 omega, so 50 N·m at 25 rad/s')
    pl = Plot(s, 90, 270, 360, 220, (0, 60), (0, 110))
    pl.axes(xt=(0, 10, 20, 30, 40, 50, 60), yt=(0, 25, 50, 75, 100), xl='speed ω (rad/s)', yl='torque T (N·m)')
    pl.curve(T, BLUE, 0, 50)
    pl.dot(0, 100, RED)
    pl.dot(50, 0, GREEN)
    pl.dot(25, 50, GREY, 4)
    label(s, pl.X(1.5), pl.Y(100) - 8, 'stall: 100 N·m', RED, 12, 'start')
    label(s, pl.X(51), pl.Y(0) - 22, 'no load: 50 rad/s', GREEN, 12, 'start')
    label(s, pl.X(26), pl.Y(50) - 8, '25 rad/s, 50 N·m', GREY, 11, 'start', 'normal')
    label(s, 500, 90, 'K_t = R_a T_st / e_a', RED, 13, 'start')
    label(s, 500, 110, '= 2 × 100 / 100 = 2', RED, 13, 'start')
    label(s, 500, 160, 'K_b = e_a / ω_nL', GREEN, 13, 'start')
    label(s, 500, 180, '= 100 / 50 = 2', GREEN, 13, 'start')
    label(s, 500, 230, 'equal, as they', GREY, 12, 'start', 'normal')
    label(s, 500, 248, 'should be in SI', GREY, 12, 'start', 'normal')
    s.save('sweep-torque-speed.svg', OUT)


# ---------------- block diagrams, signal flow graphs, s-planes ----------------

def blk(s, x, y, w, h, text, col=BLUE, size=13):
    s.rect(x, y, w, h, col, stroke=col, width=1.8, opacity=0.14)
    label(s, x + w / 2, y + h / 2 + 5, text, INK, size)


def sumj(s, x, y, top='', left='+', bottom='−', r=12):
    s.circle(x, y, r, 'white', INK)
    s.line(x - r * 0.7, y - r * 0.7, x + r * 0.7, y + r * 0.7, INK, 1)
    s.line(x - r * 0.7, y + r * 0.7, x + r * 0.7, y - r * 0.7, INK, 1)
    if left:
        label(s, x - r - 6, y - 8, left, INK, 13)
    if bottom:
        label(s, x + r + 2, y + r + 12, bottom, INK, 14, 'start')
    if top:
        label(s, x + r + 2, y - r - 2, top, INK, 13, 'start')


def unity_loop(s, x, y, blocks, fb=None, r_label='R', c_label='C', gap=40):
    """R -> sum -> blocks... -> C, fed back underneath (through block `fb` if given). Returns x of C."""
    arrow(s, x, y, x + 48, y)
    label(s, x, y - 16, r_label, RED, 14, 'start')
    sx = x + 60
    sumj(s, sx, y)
    cx = sx + 12
    for text, w, col in blocks:
        arrow(s, cx, y, cx + gap - 2, y)
        blk(s, cx + gap, y - 22, w, 44, text, col)
        cx += gap + w
    arrow(s, cx, y, cx + 70, y)
    label(s, cx + 72, y + 5, c_label, PURPLE, 14, 'start')
    tap = cx + 35
    s.circle(tap, y, 3.5, INK)
    yb = y + 70
    if fb:
        text, w, col = fb
        mid = (sx + tap) / 2
        s.line(tap, y, tap, yb, INK, 2)
        arrow(s, tap, yb, mid + w / 2 + 2, yb)
        blk(s, mid - w / 2, yb - 20, w, 40, text, col)
        s.line(mid - w / 2, yb, sx, yb, INK, 2)
    else:
        s.path(f'M {tap} {y} L {tap} {yb} L {sx} {yb}', INK, 2)
    arrow(s, sx, yb, sx, y + 14)
    return cx


def splane(s, x0, y0, w, h, xr, yr, xt=(), yt=(), title=''):
    pl = Plot(s, x0, y0, w, h, xr, yr)
    s.rect(pl.X(0), y0 - h, pl.X(xr[1]) - pl.X(0), h, RED, opacity=0.06)
    s.rect(x0, y0 - h, pl.X(0) - x0, h, GREEN, opacity=0.05)
    s.line(x0, pl.Y(0), x0 + w, pl.Y(0), INK, 1.3)
    s.line(pl.X(0), y0, pl.X(0), y0 - h, INK, 1.3)
    for t in xt:
        s.line(pl.X(t), pl.Y(0) - 4, pl.X(t), pl.Y(0) + 4, INK, 1)
        s.text(pl.X(t), pl.Y(0) + 17, f'{t:g}', 10.5, GREY)
    for t in yt:
        s.line(pl.X(0) - 4, pl.Y(t), pl.X(0) + 4, pl.Y(t), INK, 1)
        s.text(pl.X(0) - 7, pl.Y(t) + 4, f'{t:g}j', 10.5, GREY, 'end')
    s.text(x0 + w - 2, pl.Y(0) - 6, 'Re', 11, GREY, 'end')
    s.text(pl.X(0) + 6, y0 - h + 12, 'Im', 11, GREY, 'start')
    if title:
        label(s, x0 + w / 2, y0 - h - 12, title, INK, 13)
    return pl


def xmark(s, x, y, col=GREY, r=6, w=2.5):
    s.line(x - r, y - r, x + r, y + r, col, w)
    s.line(x - r, y + r, x + r, y - r, col, w)


def node(s, x, y, name='', col=INK, below=False):
    s.circle(x, y, 5, col)
    if name:
        label(s, x, y + (20 if below else -10), name, col, 12)


def branch(s, x1, y1, x2, y2, gain='', col=INK, w=2, lab_dy=-8):
    s.line(x1, y1, x2, y2, col, w)
    mx, my = (x1 + x2) / 2, (y1 + y2) / 2
    a = math.atan2(y2 - y1, x2 - x1)
    tx, ty = mx + 5 * math.cos(a), my + 5 * math.sin(a)
    for d in (0.5, -0.5):
        s.line(tx, ty, tx - 9 * math.cos(a + d), ty - 9 * math.sin(a + d), col, w)
    if gain:
        label(s, mx, my + lab_dy, gain, col, 12)


def back_branch(s, x1, x2, y, gain, col=ORANGE, bulge=-40, w=2):
    """A feedback branch from node at x1 back to node at x2 (x2 < x1), curving above (bulge < 0) or below."""
    mx = (x1 + x2) / 2
    s.path(f'M {x1} {y} Q {mx} {y + 2 * bulge} {x2} {y}', col, w)
    ty = y + bulge
    for d in (0.5, -0.5):
        s.line(mx - 5, ty, mx - 5 + 9 * math.cos(d), ty + 9 * math.sin(d), col, w)
    label(s, mx, ty + (-8 if bulge < 0 else 18), gain, col, 12)


def sfg_solve(n, edges, src):
    """Solve a signal flow graph: x_j = sum over edges (i -> j, g) of g x_i, with x_src = 1. Exact fractions."""
    from fractions import Fraction
    A = [[Fraction(0)] * n for _ in range(n)]
    b = [Fraction(0)] * n
    for j in range(n):
        A[j][j] = Fraction(1)
    for i, j, g in edges:
        A[j][i] -= Fraction(g)
    A[src] = [Fraction(int(k == src)) for k in range(n)]
    b[src] = Fraction(1)
    for c in range(n):                                  # Gauss-Jordan
        p = next(r for r in range(c, n) if A[r][c] != 0)
        A[c], A[p], b[c], b[p] = A[p], A[c], b[p], b[c]
        for r in range(n):
            if r != c and A[r][c] != 0:
                f = A[r][c] / A[c][c]
                A[r] = [x - f * y for x, y in zip(A[r], A[c])]
                b[r] -= f * b[c]
    return [b[r] / A[r][r] for r in range(n)]


# ================= 09 Block diagrams 1 =================

def one_block():
    v = lambda t: 20 * (1 - math.exp(-t / 20))
    assert 1000 / 50 == 20 and close(v(20), 12.64, 0.005)
    s = Svg(760, 250, 'One block. The input U(s), a steady push of 1000 N from time 0, goes into the block holding the '
                      'car G(s) = 1/(1000 s + 50); the output V(s) is the speed, rising to 20 m/s, 12.64 m/s at 20 s. '
                      'Output = block × input: V(s) = G(s) U(s)')
    pin = Plot(s, 50, 190, 180, 120, (-10, 100), (0, 1200))
    pin.axes(xt=(0, 50, 100), yt=(0, 1000), xl='t (s)', yl='push u (N)')
    poly(pin, [-10, 0, 0, 100], [0, 0, 1000, 1000], RED)
    arrow(s, 250, 125, 300, 125, INK, 2)
    blk(s, 305, 95, 160, 60, 'G(s) = 1/(1000s + 50)', BLUE, 13)
    label(s, 385, 180, 'V(s) = G(s) U(s)', INK, 14)
    arrow(s, 470, 125, 520, 125, INK, 2)
    pout = Plot(s, 560, 190, 180, 120, (-10, 100), (0, 24))
    pout.axes(xt=(0, 50, 100), yt=(0, 10, 20), xl='t (s)', yl='speed v (m/s)')
    poly(pout, [-10, 0], [0, 0], BLUE)
    pout.curve(v, BLUE, 0, 100)
    pout.dot(20, v(20), BLUE, 4)
    label(s, pout.X(24), pout.Y(v(20)) + 14, '12.64 at 20 s', BLUE, 10.5, 'start')
    s.save('sweep-one-block.svg', OUT)


def cruise_loop():
    K, m, b, r = 500.0, 1000.0, 50.0, 20.0
    dc = K / (b + K)
    p_open, p_closed = -b / m, -(b + K) / m
    assert close(dc * r, 18.18, 0.005) and p_open == -0.05 and p_closed == -0.55
    tau = 1 / 0.55
    c = lambda t: dc * r * (1 - math.exp(-t / tau))
    assert close(tau, 1.82, 0.005) and close(c(tau), 0.632 * 18.18, 0.01)
    s = Svg(760, 450, 'The cruise control as a loop: 20 m/s reference, minus the measured speed, times a gain of 500, '
                      'into the car 1/(1000 s + 50). Bottom left: the closed-loop speed C/R = 500/(1000 s + 550) settles '
                      'at 18.18 m/s, 63 percent of the way after 1.82 s. Bottom right: feedback moved the pole from '
                      '-0.05 to -0.55, eleven times further from the axis, so eleven times faster')
    unity_loop(s, 60, 70, [('500', 80, ORANGE), ('1/(1000s + 50)', 150, BLUE)], r_label='R = 20')
    label(s, 380, 175, 'C/R = 500/(1000s + 550)', INK, 14)
    pl = Plot(s, 70, 395, 330, 170, (0, 10), (0, 22))
    pl.axes(xt=(0, 2, 4, 6, 8, 10), yt=(0, 10, 18.18, 20), xl='time (s)', yl='speed (m/s)')
    s.line(pl.X(0), pl.Y(20), pl.X(10), pl.Y(20), RED, 1.2, '5 4')
    label(s, pl.X(10), pl.Y(20) - 6, 'asked for 20', RED, 11, 'end')
    pl.curve(c, BLUE, 0, 10)
    pl.dot(tau, c(tau), BLUE, 4)
    label(s, pl.X(tau) + 8, pl.Y(c(tau)) + 14, '63% at 1.82 s', BLUE, 11, 'start')
    label(s, pl.X(10), pl.Y(18.18) + 16, 'settles at 18.18', BLUE, 11, 'end')
    sp = Plot(s, 450, 330, 280, 60, (-0.7, 0.1), (-1, 1))
    s.line(450, 300, 730, 300, INK, 1.3)
    s.line(sp.X(0), 270, sp.X(0), 330, INK, 1.3)
    for t in (-0.6, -0.4, -0.2, 0):
        s.line(sp.X(t), 296, sp.X(t), 304, INK, 1)
        s.text(sp.X(t), 320, f'{t:g}', 10.5, GREY)
    xmark(s, sp.X(-0.05), 300, GREY)
    xmark(s, sp.X(-0.55), 300, BLUE)
    arrow(s, sp.X(-0.08), 285, sp.X(-0.52), 285, PURPLE, 1.8)
    label(s, sp.X(-0.05), 270, 'car alone −0.05', GREY, 11)
    label(s, sp.X(-0.55), 350, 'with feedback −0.55', BLUE, 12)
    label(s, 590, 245, 'the pole moves left', PURPLE, 12)
    s.save('sweep-cruise-loop.svg', OUT)


# ================= 11 Block diagrams 3 =================

def mimo():
    s = Svg(720, 330, 'Two inputs, two outputs. R1 reaches C1 through T11 and C2 through T21; R2 reaches C1 through T12 '
                      'and C2 through T22. Each output adds what arrives from both inputs: C1 = T11 R1 + T12 R2, '
                      'C2 = T21 R1 + T22 R2. The crossing blocks T21 and T12 are the coupling. A shower: the hot and cold '
                      'taps both change the temperature and the flow')
    y1, y2 = 90, 230
    label(s, 30, y1 + 5, 'R₁', RED, 15, 'start')
    label(s, 30, y2 + 5, 'R₂', RED, 15, 'start')
    s.line(60, y1, 150, y1, INK, 2)
    s.line(60, y2, 150, y2, INK, 2)
    s.circle(150, y1, 3.5, INK)
    s.circle(150, y2, 3.5, INK)
    rows = [('T₁₁', y1, 55, BLUE), ('T₂₁', y1, 125, RED), ('T₁₂', y2, 195, RED), ('T₂₂', y2, 265, BLUE)]
    for name, ysrc, yb, col in rows:
        lc = col if col == RED else INK
        s.path(f'M 150 {ysrc} L 150 {yb} L 240 {yb}', lc, 2)
        arrow(s, 230, yb, 248, yb, lc)
        blk(s, 250, yb - 18, 80, 36, name, col)
    s.path('M 330 55 L 430 55 L 430 90', INK, 2)
    arrow(s, 430, 80, 430, 96)
    s.path('M 330 195 L 430 195 L 430 135', RED, 2)
    arrow(s, 430, 140, 430, 124, RED)
    s.path('M 330 125 L 395 125 L 395 210 L 405 210', RED, 2)
    arrow(s, 400, 210, 416, 210, RED)
    s.path('M 330 265 L 430 265 L 430 235', INK, 2)
    arrow(s, 430, 240, 430, 224)
    for ysum, name in ((110, 'C₁'), (210, 'C₂')):
        s.circle(430, ysum, 13, 'white', INK)
        label(s, 430, ysum + 5, '+', INK, 15)
        arrow(s, 443, ysum, 520, ysum)
        label(s, 528, ysum + 5, name, PURPLE, 15, 'start')
    label(s, 280, 312, 'red = coupling: one input reaching the other output', RED, 12)
    label(s, 640, 80, 'a shower', GREY, 12, weight='normal')
    for i, t in enumerate(['R₁ hot tap', 'R₂ cold tap', 'C₁ temperature', 'C₂ flow']):
        label(s, 640, 105 + 20 * i, t, INK, 12, weight='normal')
    label(s, 640, 200, 'each tap moves', GREY, 12, weight='normal')
    label(s, 640, 218, 'both outputs', GREY, 12, weight='normal')
    s.save('sweep-mimo.svg', OUT)


# ================= 13 Signal flow graphs 2 =================

def mason_parts():
    from fractions import Fraction as Fr
    G1, G2, G3, G4, G5, G6, H1, H2 = 1, 2, 1, 1, 3, 1, 1, 1
    P1, P2, L1, L2 = G1 * G2 * G3, G4 * G5 * G6, -G2 * H1, -G5 * H2
    D = 1 - (L1 + L2) + L1 * L2
    D1, D2 = 1 - L2, 1 - L1
    T = Fr(P1 * D1 + P2 * D2, D)
    assert (P1, P2, L1, L2, D, D1, D2) == (2, 3, -2, -3, 12, 4, 3) and T == Fr(17, 12)
    # nodes: 0 R, 1..4 upper, 5..8 lower, 9 C
    e = [(0, 1, 1), (1, 2, G1), (2, 3, G2), (3, 4, G3), (4, 9, 1), (3, 2, -H1),
         (0, 5, 1), (5, 6, G4), (6, 7, G5), (7, 8, G6), (8, 9, 1), (7, 6, -H2)]
    assert sfg_solve(10, e, 0)[9] == T
    s = Svg(760, 330, 'The parts of Mason\'s formula on a graph with two routes from R to C. Forward path 1 (green) '
                      'through gains 1, 2, 1 has P1 = 2; path 2 (blue) through 1, 3, 1 has P2 = 3. Loop L1 = 2 × -1 = -2 '
                      'sits on path 1, loop L2 = 3 × -1 = -3 on path 2; they share no node. Delta = 1 - (-2 - 3) + (-2)(-3) '
                      '= 12; path 1 misses L2, so Delta1 = 1 - L2 = 4; Delta2 = 1 - L1 = 3. T = (2 × 4 + 3 × 3)/12 = 17/12')
    yu, yl = 90, 230
    xs = [100, 170, 260, 350, 420]
    R, Cn = (40, 160), (480, 160)
    node(s, *R, 'R', RED)
    node(s, *Cn, 'C', PURPLE)
    for y, col, gains, lg in ((yu, GREEN, ('1', '2', '1'), '−1'), (yl, BLUE, ('1', '3', '1'), '−1')):
        for x in xs[:-1]:
            node(s, x, y, '', col)
        branch(s, R[0], R[1], xs[0], y, '', col)
        for k in range(3):
            branch(s, xs[k], y, xs[k + 1] if k < 2 else xs[3], y, gains[k], col,
                   lab_dy=-8 if y == yu else 20)
        branch(s, xs[3], y, Cn[0], Cn[1], '', col)
        back_branch(s, xs[2], xs[1], y, lg + (' (L₁ = −2)' if y == yu else ' (L₂ = −3)'), ORANGE,
                    bulge=-38 if y == yu else 38)
    label(s, 215, yu + 28, 'path 1', GREEN, 12)
    label(s, 215, yl - 16, 'path 2', BLUE, 12)
    tx = 530
    lines = [('P₁ = 1 × 2 × 1 = 2', GREEN), ('P₂ = 1 × 3 × 1 = 3', BLUE),
             ('L₁ = −2, L₂ = −3: not touching', ORANGE),
             ('Δ = 1 − (−2 − 3) + (−2)(−3) = 12', INK),
             ('Δ₁ = 1 − L₂ = 4   (path 1 misses L₂)', GREEN), ('Δ₂ = 1 − L₁ = 3   (path 2 misses L₁)', BLUE)]
    for i, (t, col) in enumerate(lines):
        label(s, tx, 60 + 30 * i, t, col, 12.5, 'start')
    label(s, tx, 250, 'T = (P₁Δ₁ + P₂Δ₂)/Δ', INK, 14, 'start')
    label(s, tx, 275, '= (2 × 4 + 3 × 3)/12 = 17/12', INK, 14, 'start')
    s.save('sweep-mason-parts.svg', OUT)


def delta_touching():
    from fractions import Fraction as Fr
    touch = sfg_solve(5, [(0, 1, 1), (1, 2, 1), (2, 3, 1), (3, 4, 1), (2, 1, -2), (3, 2, -3)], 0)[4]
    apart = sfg_solve(6, [(0, 1, 1), (1, 2, 1), (2, 3, 1), (3, 4, 1), (4, 5, 1), (2, 1, -2), (4, 3, -3)], 0)[5]
    assert touch == Fr(1, 6) and apart == Fr(1, 12)
    assert 1 - (-2 - 3) == 6 and 1 - (-2 - 3) + (-2) * (-3) == 12
    s = Svg(760, 270, 'The same two loops, gains -2 and -3, in two graphs. Left: they share a node (red), so they touch: '
                      'Delta = 1 - (-2 - 3) = 6 and the transfer function is 1/6. Right: they share no node, so their '
                      'product is added back: Delta = 1 - (-2 - 3) + (-2)(-3) = 12, and the transfer function is 1/12. '
                      'Both checked by solving the graph\'s equations directly')
    y = 140
    xs = [30, 95, 175, 255, 320]
    for i, x in enumerate(xs):
        node(s, x, y, ['R', '', '', '', 'C'][i], RED if i == 2 else INK)
    for a, b in zip(xs, xs[1:]):
        branch(s, a, y, b, y, '1')
    back_branch(s, xs[2], xs[1], y, '−2', ORANGE, -40)
    back_branch(s, xs[3], xs[2], y, '−3', PURPLE, 40)
    label(s, 175, 30, 'touching: they share a node', RED, 13)
    label(s, 175, 225, 'Δ = 1 − (−2 − 3) = 6', INK, 14)
    label(s, 175, 250, 'T = 1/6', GREY, 13)
    s.line(380, 20, 380, 260, GREY, 1, '5 4')
    xs = [410, 470, 545, 600, 675, 735]
    for i, x in enumerate(xs):
        node(s, x, y, ['R', '', '', '', '', 'C'][i])
    for a, b in zip(xs, xs[1:]):
        branch(s, a, y, b, y, '1')
    back_branch(s, xs[2], xs[1], y, '−2', ORANGE, -40)
    back_branch(s, xs[4], xs[3], y, '−3', PURPLE, 40)
    label(s, 572, 30, 'not touching', GREEN, 13)
    label(s, 572, 225, 'Δ = 1 − (−2 − 3) + (−2)(−3) = 12', INK, 14)
    label(s, 572, 250, 'T = 1/12', GREY, 13)
    s.save('sweep-delta-touching.svg', OUT)


# ================= 14 Time response 1 =================

def wn_speed():
    zeta = 0.5
    wd = math.sqrt(1 - zeta ** 2)
    os_ = math.exp(-math.pi * zeta / wd)
    assert close(os_, 0.163, 0.001)
    assert close(math.sqrt(16000 / 250), 8, 1e-12) and close(2000 / (2 * math.sqrt(16000 * 250)), 0.5, 1e-12)
    s = Svg(700, 320, 'Natural frequency sets the speed, damping ratio sets the shape. Three second-order step responses, '
                      'all with damping ratio 0.5, so all overshoot by the same 16 percent; with natural frequency 4, 8 '
                      'and 16 rad/s they peak at 0.91, 0.45 and 0.23 s. Doubling omega_n halves every time. The middle '
                      'one is the suspension, omega_n = 8')
    pl = Plot(s, 70, 270, 580, 210, (0, 3), (0, 1.3))
    pl.axes(xt=(0, 0.5, 1, 1.5, 2, 2.5, 3), yt=(0, 0.5, 1, 1.163), xl='time (s)', yl='output, unit step in')
    s.line(pl.X(0), pl.Y(1), pl.X(3), pl.Y(1), GREY, 1, '4 3')
    for wn, col in ((16, PURPLE), (8, BLUE), (4, ORANGE)):
        ts, ys = tf_step([wn * wn], [1, 2 * zeta * wn, wn * wn], 3, 6000)
        tp, yp = peak(ts, ys)
        assert close(yp, 1 + os_, 0.002) and close(tp, math.pi / (wn * wd), 0.002)
        poly(pl, ts, ys, col)
        pl.dot(tp, yp, col, 4)
        label(s, pl.X(1.6), pl.Y(0.62) + {16: 0, 8: 20, 4: 40}[wn], f'ω_n = {wn}: peak at {tp:.2f} s', col, 12, 'start')
    label(s, pl.X(3), pl.Y(0.25), 'ζ = 0.5 for all three: same 16% overshoot', INK, 12, 'end')
    s.save('sweep-wn-speed.svg', OUT)


# ================= 16 Stability 1 =================

def feedback_moves_poles():
    left = [r.real for r in roots([1, -1 + 3])]
    assert close(left[0], -2, 1e-9)
    right = roots(polymul(polymul([1, 1], [1, 1]), [1, 1])[:3] + [1 + 10])
    rr = sorted(right, key=lambda z: z.real)
    assert close(rr[0].real, -3.154, 0.001) and close(rr[2].real, 0.077, 0.001) and close(abs(rr[2].imag), 1.866, 0.001)
    s = Svg(760, 330, 'Feedback moves the poles. Left: the plant 1/(s - 1) has a pole at +1, unstable on its own; with '
                      'a gain of 3 in a loop, the closed-loop pole is at -2, stable. Right: the plant 1/(s + 1)³ has three '
                      'poles at -1, stable on its own; with a gain of 10 in a loop, two closed-loop poles move to '
                      '0.08 plus or minus 1.87 j, in the right half plane: unstable. Grey crosses are the plant, dots the closed loop')
    pa = splane(s, 50, 290, 300, 220, (-3, 2), (-2.2, 2.2), xt=(-2, -1, 1), yt=(-2, 2),
                title='1/(s − 1), gain 3: steadied')
    xmark(s, pa.X(1), pa.Y(0), GREY)
    s.circle(pa.X(-2), pa.Y(0), 6, GREEN)
    arrow(s, pa.X(0.9), pa.Y(0) - 18, pa.X(-1.9), pa.Y(0) - 18, PURPLE, 1.6)
    pb = splane(s, 420, 290, 300, 220, (-3.6, 1), (-2.2, 2.2), xt=(-3, -2, -1), yt=(-2, -1, 1, 2),
                title='1/(s + 1)³, gain 10: shaken apart')
    xmark(s, pb.X(-1), pb.Y(0), GREY)
    label(s, pb.X(-1), pb.Y(0) + 26, '×3', GREY, 11)
    for z in rr:
        s.circle(pb.X(z.real), pb.Y(z.imag), 6, RED if z.real > 0 else GREEN)
    label(s, pb.X(rr[2].real) + 10, pb.Y(abs(rr[2].imag)) + 4, '0.08 ± 1.87j', RED, 11, 'start')
    label(s, pb.X(rr[0].real), pb.Y(0) - 12, '−3.15', GREEN, 11)
    s.save('sweep-feedback-moves-poles.svg', OUT)


def routh_free_check():
    polys = [([1, 3, 2, 1], 'all there, all +', 'stable: 3 × 2 > 1', 0),
             ([1, -1, 2, 3], 'a sign change', 'unstable, stop here', 2),
             ([1, 1, 2, 8], 'all there, all +', 'but 1 × 2 < 8: unstable', 2)]
    s = Svg(780, 340, 'The free check and its limit, on three cubics. Left: s³ + 3s² + 2s + 1 has every coefficient '
                      'positive, and 3 × 2 > 1, so it is stable: all three roots in the left half. Middle: s³ - s² + 2s + 3 '
                      'has a sign change, so it is unstable at a glance: two roots on the right. Right: s³ + s² + 2s + 8 '
                      'passes the free check, but 1 × 2 < 8, and two roots sit on the right. The free check can only say no')
    for k, (c, chk, verdict, n_rhp) in enumerate(polys):
        rts = roots(c)
        assert sum(1 for z in rts if z.real > 1e-9) == n_rhp
        b1 = (c[1] * c[2] - c[0] * c[3]) / c[1]
        x0 = 30 + k * 255
        names = ['s³ + 3s² + 2s + 1', 's³ − s² + 2s + 3', 's³ + s² + 2s + 8'][k]
        label(s, x0 + 105, 28, names, INK, 14)
        label(s, x0 + 105, 50, 'free check: ' + chk, ORANGE if k == 1 else GREEN, 12)
        label(s, x0 + 105, 70, verdict, RED if n_rhp else GREEN, 12)
        pl = splane(s, x0, 320, 210, 220, (-3.5, 1.5), (-2.5, 2.5), xt=(-3, -2, -1, 1), yt=(-2, 2))
        for z in rts:
            s.circle(pl.X(z.real), pl.Y(z.imag), 6, RED if z.real > 0 else GREEN)
        if k == 2:
            assert b1 == -6
    s.save('sweep-routh-free-check.svg', OUT)


def routh_column_K():
    s = Svg(700, 330, 'The Routh first column for s³ + 3s² + 2s + K as K grows: 1 and 3 stay put, K rises, and '
                      '(6 - K)/3 falls, crossing zero at K = 6. All four are positive only for 0 < K < 6 (green band). '
                      'K = 6 is the ultimate gain')
    pl = Plot(s, 70, 280, 470, 220, (0, 8), (-1, 8))
    pl.axes(xt=(0, 1, 2, 3, 4, 5, 6, 7, 8), yt=(0, 2, 4, 6, 8), xl='gain K', yl='first-column entry')
    s.rect(pl.X(0), pl.Y(8), pl.X(6) - pl.X(0), pl.Y(-1) - pl.Y(8), GREEN, opacity=0.08)
    s.line(pl.X(0), pl.Y(0), pl.X(8), pl.Y(0), GREY, 1, '4 3')
    for f, col, name in ((lambda K: 1, GREY, 's³ row: 1'), (lambda K: 3, ORANGE, 's² row: 3'),
                         (lambda K: (6 - K) / 3, RED, 's¹ row: (6 − K)/3'), (lambda K: K, BLUE, 's⁰ row: K')):
        pl.curve(f, col, 0, 8)
    assert (6 - 6) / 3 == 0 and (6 - 7) / 3 < 0 and (6 - 2) / 3 > 0
    pl.dot(6, 0, RED)
    label(s, pl.X(6) + 6, pl.Y(0) + 18, 'K_u = 6', RED, 12, 'start')
    label(s, pl.X(3), pl.Y(7.4), 'stable: 0 < K < 6', GREEN, 13)
    for i, (t, col) in enumerate([('s³ row: 1', GREY), ('s² row: 3', ORANGE), ('s¹ row: (6 − K)/3', RED),
                                  ('s⁰ row: K', BLUE)]):
        label(s, 560, 90 + 26 * i, t, col, 12.5, 'start')
    s.save('sweep-routh-column-k.svg', OUT)


def routh_K_responses():
    s = Svg(780, 300, 'The loop K/(s(s + 1)(s + 2)) after a unit step, at three gains. K = 2: settles at 1. K = 6, the '
                      'ultimate gain: rings for ever with a period of 4.44 s. K = 7: the swings grow')
    out = {}
    for k, (K, col, title) in enumerate(((2, GREEN, 'K = 2: settles'), (6, ORANGE, 'K = 6: rings for ever'),
                                         (7, RED, 'K = 7: grows'))):
        ts, ys = tf_step([K], [1, 3, 2, K], 40, 8000)
        out[K] = (ts, ys)
        x0 = 50 + k * 250
        pl = Plot(s, x0, 250, 200, 180, (0, 40), (-0.5, 2.5))
        pl.axes(xt=(0, 10, 20, 30, 40), yt=(0, 1, 2), xl='time (s)')
        s.line(pl.X(0), pl.Y(1), pl.X(40), pl.Y(1), GREY, 1, '4 3')
        keep = [(t, y) for t, y in zip(ts, ys)]
        cut = next((i for i, (t, y) in enumerate(keep) if y > 2.45 or y < -0.45), len(keep))
        poly(pl, [t for t, _ in keep[:cut]], [y for _, y in keep[:cut]], col, 2)
        label(s, x0 + 100, 45, title, col, 13)
    ts, ys = out[2]
    assert abs(ys[-1] - 1) < 0.005
    ts, ys = out[6]
    pk = [ts[i] for i in range(1, len(ys) - 1) if ys[i] > ys[i - 1] and ys[i] >= ys[i + 1] and ts[i] > 15]
    period = (pk[-1] - pk[0]) / (len(pk) - 1)
    assert close(period, 2 * math.pi / math.sqrt(2), 0.01) and close(period, 4.44, 0.005)
    late = [y for t, y in zip(ts, ys) if t > 30]
    assert max(late) > 1.5                                  # still ringing hard
    ts, ys = out[7]
    late7 = [y for t, y in zip(ts, ys) if t > 30]
    early7 = [y for t, y in zip(ts, ys) if 5 < t < 15]
    assert max(late7) > max(early7)
    label(s, 400, 65, 'period 4.44 s = 2π/√2', ORANGE, 11)
    s.save('sweep-routh-k-responses.svg', OUT)


# ================= 17 Stability 2 =================

def routh_special_roots():
    r1 = sorted(roots([1, 2, 3, 6, 5, 3]), key=lambda z: (z.real, z.imag))
    assert close(r1[0].real, -1.67, 0.01)
    assert close(r1[1].real, -0.51, 0.01) and close(abs(r1[1].imag), 0.70, 0.01)
    assert close(r1[3].real, 0.34, 0.01) and close(abs(r1[3].imag), 1.51, 0.01)
    r2 = roots([1, 7, 6, 42, 8, 56])
    want = [complex(-7, 0), complex(0, math.sqrt(2)), complex(0, -math.sqrt(2)), complex(0, 2), complex(0, -2)]
    assert all(min(abs(z - w) for z in r2) < 1e-6 for w in want)
    s = Svg(760, 330, 'Where the roots of the two special cases sit. Left, case 1, s⁵ + 2s⁴ + 3s³ + 6s² + 5s + 3: '
                      'two sign changes, and two roots on the right at 0.34 plus or minus 1.51 j. Right, case 2, '
                      's⁵ + 7s⁴ + 6s³ + 42s² + 8s + 56: no sign changes, but four roots on the imaginary axis at '
                      'plus or minus 1.41 j and plus or minus 2 j, symmetric about the origin, plus one at -7')
    pa = splane(s, 50, 290, 300, 220, (-2.2, 1), (-2.4, 2.4), xt=(-2, -1, 1), yt=(-2, -1, 1, 2),
                title='case 1: a zero in the first column')
    for z in r1:
        s.circle(pa.X(z.real), pa.Y(z.imag), 6, RED if z.real > 0 else GREEN)
    label(s, pa.X(0.34) + 10, pa.Y(1.51) - 6, '0.34 ± 1.51j', RED, 11, 'start')
    pb = splane(s, 420, 290, 300, 220, (-7.6, 1.2), (-2.4, 2.4), xt=(-7, -6, -4, -2), yt=(-2, -1.41, 1.41, 2),
                title='case 2: a row of zeros')
    for z in r2:
        s.circle(pb.X(z.real), pb.Y(z.imag), 6, ORANGE if abs(z.real) < 1e-6 else GREEN)
    label(s, pb.X(-1.2), pb.Y(1.7), 'on the axis:', ORANGE, 11, 'end')
    label(s, pb.X(-1.2), pb.Y(1.7) + 16, 'P(s) = (s² + 2)(s² + 4)', ORANGE, 11, 'end')
    label(s, pb.X(-7), pb.Y(0) - 12, '−7', GREEN, 11)
    s.save('sweep-routh-special-roots.svg', OUT)


def param_T():
    f = lambda T: max(z.real for z in roots([1, 17 + T, 17 * T + 9, 153]))
    assert close(f(-0.1), 0.05, 0.005) and close(f(0.01), -0.005, 0.001) and abs(f(0.0)) < 1e-6
    assert 17 * 9 == 153
    Ts = [-0.5 + i * 0.005 for i in range(301)]
    s = Svg(700, 320, 'Stability against the parameter T for s³ + (17 + T)s² + (17T + 9)s + 153. The curve is the '
                      'largest real part of any root. It is above zero (unstable) for T below 0, crosses zero exactly at '
                      'T = 0, where 17 × 9 = 153, and stays below it for T above 0: +0.05 at T = -0.1, -0.005 at T = 0.01')
    pl = Plot(s, 80, 260, 520, 200, (-0.5, 1), (-0.5, 0.3))
    pl.axes(xt=(-0.5, 0, 0.5, 1), yt=(-0.4, -0.2, 0, 0.2), xl='parameter T', yl='largest real part of a root')
    s.rect(pl.X(-0.5), pl.Y(0.3), pl.X(0) - pl.X(-0.5), pl.Y(-0.5) - pl.Y(0.3), RED, opacity=0.07)
    s.rect(pl.X(0), pl.Y(0.3), pl.X(1) - pl.X(0), pl.Y(-0.5) - pl.Y(0.3), GREEN, opacity=0.07)
    s.line(pl.X(-0.5), pl.Y(0), pl.X(1), pl.Y(0), GREY, 1, '4 3')
    poly(pl, Ts, [f(T) for T in Ts], BLUE)
    pl.dot(-0.1, f(-0.1), RED, 4)
    label(s, pl.X(-0.1) + 4, pl.Y(f(-0.1)) + 18, '+0.05 at T = −0.1', RED, 11, 'start')
    pl.dot(0, 0, INK, 4)
    label(s, pl.X(0) + 8, pl.Y(0) - 10, 'T = 0: on the edge', INK, 11, 'start')
    label(s, pl.X(-0.25), pl.Y(0.25), 'unstable', RED, 12)
    label(s, pl.X(0.75), pl.Y(0.25), 'stable', GREEN, 12)
    s.save('sweep-param-t.svg', OUT)


# ================= 18 Steady-state error 1 =================

def type0_vs_type1():
    ts, y0 = tf_step([2], [1, 3], 14, 2800)             # L = 2/(s+1): closed 2/(s+3)
    _, y1 = tf_step([2], [1, 1, 2], 14, 2800)           # L = 2/(s(s+1)): closed 2/(s²+s+2)
    assert close(y0[-1], 2 / 3, 1e-4) and close(1 / (1 + 2), 1 - 2 / 3, 1e-12) and close(y1[-1], 1, 0.005)
    s = Svg(700, 320, 'Steady-state error, seen. A unit step reference (dashed). With loop gain L = 2/(s + 1), no '
                      'integrator, the output settles at 2/3 and leaves an error of 1/(1 + L(0)) = 1/3. With '
                      'L = 2/(s(s + 1)), one integrator, the output wobbles but ends exactly at 1: no error left')
    pl = Plot(s, 70, 270, 560, 210, (0, 14), (0, 1.4))
    pl.axes(xt=(0, 2, 4, 6, 8, 10, 12, 14), yt=(0, 0.333, 0.667, 1), xl='time (s)', yl='output')
    s.line(pl.X(0), pl.Y(1), pl.X(14), pl.Y(1), RED, 1.2, '5 4')
    poly(pl, ts, y0, ORANGE)
    poly(pl, ts, y1, BLUE)
    s.line(pl.X(12.5), pl.Y(2 / 3), pl.X(12.5), pl.Y(1), ORANGE, 1.5)
    label(s, pl.X(12.5) - 6, pl.Y(0.84), 'error 1/3', ORANGE, 11, 'end')
    label(s, pl.X(7), pl.Y(0.58), 'L = 2/(s + 1): settles at 2/3', ORANGE, 12)
    label(s, pl.X(7), pl.Y(1.25), 'L = 2/(s(s + 1)): ends at 1', BLUE, 12)
    label(s, pl.X(14), pl.Y(1) + 16, 'reference 1', RED, 11, 'end')
    s.save('sweep-sse-type0-type1.svg', OUT)


def three_inputs():
    # G = 10/(s(s+2)), type 1: Kp = inf, Kv = 5, Ka = 0. Closed loop 10/(s²+2s+10)
    Kv = 10 / 2
    assert Kv == 5
    s = Svg(780, 320, 'One type-1 system, G = 10/(s(s + 2)), so K_v = 5, under the three test inputs (dashed red '
                      'reference, blue output). Step: the error goes to 0. Ramp t: the output runs parallel, 1/K_v = 0.2 '
                      'behind. Parabola t²/2: the output falls further and further behind')
    cases = [('step: error → 0', lambda t: 1.0, (0, 1.5), (0, 1), 'error 0'),
             ('ramp t: error → 1/K_v = 0.2', lambda t: t, (0, 8), (0, 4, 8), 'error 0.2'),
             ('parabola t²/2: error grows', lambda t: t * t / 2, (0, 32), (0, 16, 32), 'error growing')]
    errs = {}
    for k, (title, r, yr, yt, note) in enumerate(cases):
        ts, ys = tf_step([10], [1, 2, 10], 8, 4000, u=r)
        e = [r(t) - y for t, y in zip(ts, ys)]
        errs[k] = (ts, e)
        x0 = 50 + k * 255
        pl = Plot(s, x0, 270, 200, 190, (0, 8), yr)
        pl.axes(xt=(0, 2, 4, 6, 8), yt=yt, xl='time (s)')
        poly(pl, ts, [r(t) for t in ts], RED, 2, '6 4')
        poly(pl, ts, ys, BLUE, 2.3)
        label(s, x0 + 100, 50, title, INK, 12.5)
    assert abs(errs[0][1][-1]) < 1e-3
    assert close(errs[1][1][-1], 0.2, 0.002)
    ts, e = errs[2]
    assert e[-1] > 1.4 and e[-1] > 1.9 * e[len(e) // 2] - 0.3
    s.save('sweep-sse-three-inputs.svg', OUT)


def gain_design():
    K = 672
    Kv = 5 * K / (6 * 7 * 8)
    assert Kv == 10
    den = polymul(polymul([1, 0], [1, 6]), polymul([1, 7], [1, 8]))
    den = [a + b for a, b in zip(den, [0, 0, 0, K, 5 * K])]
    assert den == [1, 21, 146, 1008, 3360]
    col = [1, 21, (21 * 146 - 1008) / 21]
    col.append((col[2] * 1008 - 21 * 3360) / col[2])
    col.append(3360)
    assert col[2] == 98 and close(col[3], 288, 1e-9) and all(c > 0 for c in col)
    ts, ys = tf_step([K, 5 * K], den, 10, 8000, u=lambda t: t)
    e = [t - y for t, y in zip(ts, ys)]
    assert close(e[-1], 0.1, 0.001)
    s = Svg(700, 310, 'The gain K = 672 at work on G = K(s + 5)/(s(s + 6)(s + 7)(s + 8)) following a ramp. The error '
                      'between the ramp and the output settles at 1/K_v = 0.1, as designed. Routh first column '
                      '1, 21, 98, 288, 3360: all positive, so the high gain is still stable')
    pl = Plot(s, 80, 260, 400, 200, (0, 10), (0, 0.4))
    pl.axes(xt=(0, 2, 4, 6, 8, 10), yt=(0, 0.1, 0.2, 0.3, 0.4), xl='time (s)', yl='error = ramp − output')
    s.line(pl.X(0), pl.Y(0.1), pl.X(10), pl.Y(0.1), GREY, 1, '4 3')
    poly(pl, ts, e, BLUE)
    label(s, pl.X(10), pl.Y(0.1) - 8, 'settles at 0.1 = 1/K_v', BLUE, 11.5, 'end')
    label(s, 500, 90, 'K_v = 5K/336 = 10', INK, 13, 'start')
    label(s, 500, 120, 'so K = 672', INK, 13, 'start')
    label(s, 500, 170, 'Routh first column:', GREY, 12, 'start', 'normal')
    label(s, 500, 192, '1, 21, 98, 288, 3360', GREEN, 13, 'start')
    label(s, 500, 214, 'all positive: stable', GREEN, 12, 'start')
    s.save('sweep-sse-gain-design.svg', OUT)


# ================= 19 Steady-state error 2 =================

def nonunity_equiv():
    s = Svg(760, 300, 'Two loops with the same closed-loop response. Top: the real loop, forward path G and sensor H '
                      'in the feedback. Bottom: a unity-feedback loop with the equivalent forward path '
                      'G_e = G/(1 + GH - G). Because the bottom loop has unity feedback, its error R - C is the real error, '
                      'and the error constants apply to G_e')
    unity_loop(s, 60, 60, [('G', 90, BLUE)], fb=('H', 70, ORANGE))
    label(s, 560, 65, 'the real loop: G, sensor H', INK, 12.5, 'start')
    s.line(20, 160, 740, 160, GREY, 1, '5 4')
    unity_loop(s, 60, 200, [('G_e = G/(1 + GH − G)', 200, GREEN)])
    label(s, 560, 205, 'same C/R, unity feedback:', INK, 12.5, 'start')
    label(s, 560, 225, 'use K_p, K_v, K_a on G_e', INK, 12.5, 'start')
    s.save('sweep-nonunity-equiv.svg', OUT)


def negative_error():
    num, den = [100, 500], [1, 15, 50, 100]
    assert polymul([1, 0], polymul([1, 10], [1, 5])) == [1, 15, 50, 0]
    assert 15 * 50 > 100
    Kp = 500 / -400
    assert Kp == -1.25 and 1 / (1 + Kp) == -4
    ts, ys = tf_step(num, den, 15, 3000)
    assert close(ys[-1], 5, 0.002)
    s = Svg(700, 300, 'The worked loop G = 100/(s(s + 10)) with sensor H = 1/(s + 5), after a unit step. The output '
                      'settles at 5, not 1: the error R - C is 1 - 5 = -4. The sensor passes only H(0) = 0.2 of the '
                      'output back, so the loop pushes until a fifth of the output matches the reference')
    pl = Plot(s, 70, 260, 420, 210, (0, 15), (0, 6))
    pl.axes(xt=(0, 5, 10, 15), yt=(0, 1, 2, 3, 4, 5, 6), xl='time (s)', yl='output')
    s.line(pl.X(0), pl.Y(1), pl.X(15), pl.Y(1), RED, 1.2, '5 4')
    label(s, pl.X(15), pl.Y(1) - 6, 'reference 1', RED, 11, 'end')
    poly(pl, ts, ys, BLUE)
    s.line(pl.X(13), pl.Y(1), pl.X(13), pl.Y(5), PURPLE, 1.5)
    label(s, pl.X(13) - 6, pl.Y(3), 'error −4', PURPLE, 11.5, 'end')
    label(s, pl.X(15), pl.Y(5) - 8, 'settles at 5', BLUE, 11, 'end')
    label(s, 510, 90, 'G_e(0) = 500/(−400)', INK, 12.5, 'start')
    label(s, 510, 112, 'K_p = −1.25', INK, 12.5, 'start')
    label(s, 510, 150, 'e_ss = 1/(1 + K_p)', INK, 12.5, 'start')
    label(s, 510, 172, '= 1/(−0.25) = −4', PURPLE, 12.5, 'start')
    label(s, 510, 215, 'sensor DC gain H(0) = 0.2', ORANGE, 12, 'start')
    label(s, 510, 235, '0.2 × 5 = 1: matched', ORANGE, 12, 'start')
    s.save('sweep-negative-error.svg', OUT)


def disturbance_loop():
    s = Svg(760, 250, 'Where the disturbance enters. The error R - C goes through the controller G1; the disturbance '
                      'D is added between controller and plant; the sum goes through the plant G2 to C, which is fed back. '
                      'The controller sees the error and pushes against D; how hard it can push in steady state is '
                      'G1 at s = 0')
    y = 90
    arrow(s, 40, y, 88, y)
    label(s, 40, y - 10, 'R', RED, 14, 'start')
    sumj(s, 100, y)
    arrow(s, 112, y, 158, y)
    blk(s, 160, y - 22, 110, 44, 'G₁ controller', ORANGE)
    arrow(s, 270, y, 358, y)
    s.circle(370, y, 12, 'white', INK)
    label(s, 370, y + 5, '+', INK, 14)
    arrow(s, 370, 20, 370, y - 12, RED)
    label(s, 378, 30, 'D disturbance', RED, 13, 'start')
    arrow(s, 382, y, 448, y)
    blk(s, 450, y - 22, 110, 44, 'G₂ plant', BLUE)
    arrow(s, 560, y, 660, y)
    label(s, 668, y + 5, 'C', PURPLE, 14, 'start')
    s.circle(610, y, 3.5, INK)
    s.path(f'M 610 {y} L 610 {y + 70} L 100 {y + 70}', INK, 2)
    arrow(s, 100, y + 70, 100, y + 14)
    label(s, 380, 215, 'E = R/(1 + G₁G₂) − G₂D/(1 + G₁G₂)', INK, 14)
    s.save('sweep-disturbance-loop.svg', OUT)


def disturbance_response():
    outs = {}
    for name, num, den in (('1000', [1], [1, 25, 1000]), ('10000', [1], [1, 25, 10000]),
                           ('I', [1, 0], [1, 25, 1000, 1000])):
        ts, ys = tf_step(num, den, 6, 12000)
        outs[name] = (ts, ys)
    assert close(outs['1000'][1][-1], 0.001, 1e-6) and close(outs['10000'][1][-1], 0.0001, 1e-6)
    assert abs(outs['I'][1][-1]) < 5e-6
    assert 25 * 1000 > 1000                          # Routh on s³ + 25s² + 1000s + 1000
    s = Svg(700, 320, 'A unit-step load on the position loop G2 = 1/(s(s + 25)), output in thousandths. With '
                      'G1 = 1000 the output is pushed 0.001 off target for good (error -0.001). With G1 = 10000 it is '
                      '0.0001. With an integrator in the controller, G1 = 1000(1 + 1/s), the push is worked off to zero')
    pl = Plot(s, 80, 270, 440, 220, (0, 6), (0, 1.6))
    pl.axes(xt=(0, 1, 2, 3, 4, 5, 6), yt=(0, 0.1, 0.5, 1, 1.5), xl='time (s)', yl='output C, in thousandths')
    for name, col, txt in (('1000', ORANGE, 'G₁ = 1000: stays at 0.001'),
                           ('10000', BLUE, 'G₁ = 10000: stays at 0.0001'),
                           ('I', GREEN, 'G₁ with an integrator: back to 0')):
        ts, ys = outs[name]
        poly(pl, ts, [1000 * y for y in ys], col)
    label(s, 540, 100, 'G₁ = 1000: 0.001', ORANGE, 12.5, 'start')
    label(s, 540, 125, 'G₁ = 10000: 0.0001', BLUE, 12.5, 'start')
    label(s, 540, 150, 'with an integrator: 0', GREEN, 12.5, 'start')
    label(s, 540, 200, 'e_D = −1/(0 + G₁(0))', INK, 12.5, 'start')
    s.save('sweep-disturbance-response.svg', OUT)


# ---------------- helpers for batch 2 ----------------

def deg(z):
    return math.degrees(cmath.phase(z))


def peval(c, s):
    return sum(a * s ** (len(c) - 1 - i) for i, a in enumerate(c))


def padd(a, b):
    n = max(len(a), len(b))
    a, b = [0] * (n - len(a)) + list(a), [0] * (n - len(b)) + list(b)
    return [x + y for x, y in zip(a, b)]


def locus_points(num, den, Ks):
    pts = []
    for K in Ks:
        pts += roots(padd(den, [K * c for c in num]))
    return pts


def kgrid(a=1e-3, b=1e4, n=1500):
    return [a * (b / a) ** (i / (n - 1)) for i in range(n)]


def vec(s, pl, frm, to, col, w=2):
    arrow(s, pl.X(frm.real), pl.Y(frm.imag), pl.X(to.real), pl.Y(to.imag), col, w)


def fopdt_pid(Kp, Ti, Td=0.0, beta=1.0, t1=120.0, dt=0.01, r=lambda t: 1.0, d=lambda t: 0.0,
              K=2.0, tau=10.0, theta=3.0):
    """PID (derivative on the measurement) on K e^{-theta s}/(tau s + 1), by small Euler steps."""
    n = int(round(theta / dt))
    buf = [0.0] * n
    y = yprev = I = 0.0
    Ki = Kp / Ti if Ti else 0.0
    Kd = Kp * Td
    ts, ys, us = [], [], []
    for k in range(int(round(t1 / dt)) + 1):
        t = k * dt
        e = r(t) - y
        u = Kp * (beta * r(t) - y) + I - Kd * (y - yprev) / dt
        I += Ki * e * dt
        buf.append(u)
        ud = buf.pop(0)
        ts.append(t)
        ys.append(y)
        us.append(u)
        yprev = y
        y += dt * (-y + K * (ud + d(t))) / tau
    return ts, ys, us


def logplot(s, x0, y0, w, h, wr, yr):
    return Plot(s, x0, y0, w, h, (math.log10(wr[0]), math.log10(wr[1])), yr)


def logx_ticks(pl, vals):
    for v in vals:
        x = pl.X(math.log10(v))
        pl.s.line(x, pl.y0, x, pl.y0 + 5)
        pl.s.text(x, pl.y0 + 18, f'{v:g}', 11, GREY)


def logcurve(pl, f, w0, w1, col, n=400, width=2.5, dash=None):
    ws = [w0 * (w1 / w0) ** (i / n) for i in range(n + 1)]
    poly(pl, [math.log10(w) for w in ws], [f(w) for w in ws], col, width, dash)


def frame(pl, yt=(), xl='', yl=''):
    s = pl.s
    s.line(pl.x0, pl.y0, pl.x0 + pl.w, pl.y0, INK, 1.5)
    s.line(pl.x0, pl.y0, pl.x0, pl.y0 - pl.h, INK, 1.5)
    for t in yt:
        s.line(pl.x0 - 5, pl.Y(t), pl.x0, pl.Y(t))
        s.text(pl.x0 - 8, pl.Y(t) + 4, f'{t:g}', 11, GREY, 'end')
    if xl:
        s.text(pl.x0 + pl.w / 2, pl.y0 + 36, xl, 12, INK)
    if yl:
        s.text(pl.x0 - 10, pl.y0 - pl.h - 10, yl, 12, INK, 'start')


# ================= 21 PID control 1 =================

def pid_terms():
    Kp, Ki, Kd, t0 = 1.0, 0.5, 1.0, 2.0
    e = lambda t: 2 * math.exp(-0.5 * t)
    now, area, slope = e(t0), 4 * (1 - math.exp(-1)), -math.exp(-1)
    assert close(now, 0.736, 0.001) and close(area, 2.528, 0.001) and close(slope, -0.368, 0.001)
    P, I, D = Kp * now, Ki * area, Kd * slope
    u = P + I + D
    assert close(u, 1.632, 0.001)
    s = Svg(760, 320, 'The three terms read off one error curve, e(t) = 2 e^(-t/2), at t = 2 s. P uses the error now, '
                      '0.736. I uses the area under the curve so far, 2.528 (shaded). D uses the slope now, -0.368 '
                      '(the tangent). With Kp = 1, Ki = 0.5, Kd = 1 the push is 0.736 + 1.264 - 0.368 = 1.632')
    pl = Plot(s, 70, 260, 400, 200, (0, 6), (0, 2.2))
    pl.axes(xt=(0, 1, 2, 3, 4, 5, 6), yt=(0, 0.5, 1, 1.5, 2), xl='time t (s)', yl='error e(t)')
    pts = [(t0 * i / 60, e(t0 * i / 60)) for i in range(61)]
    d = f'M {pl.X(0):.1f} {pl.Y(0):.1f} ' + ' '.join(f'L {pl.X(t):.1f} {pl.Y(y):.1f}' for t, y in pts) + \
        f' L {pl.X(t0):.1f} {pl.Y(0):.1f} Z'
    s.add(f'<path d="{d}" fill="{GREEN}" fill-opacity="0.18" stroke="none"/>')
    pl.curve(e, INK, 0, 6)
    s.line(pl.X(t0), pl.Y(0), pl.X(t0), pl.Y(now), ORANGE, 3)
    s.line(pl.X(0.8), pl.Y(now - 1.2 * slope), pl.X(3.6), pl.Y(now + 1.6 * slope), PURPLE, 2, '6 4')
    pl.dot(t0, now, ORANGE)
    label(s, pl.X(1), pl.Y(0.35), 'I: area 2.528', GREEN, 12)
    label(s, pl.X(t0) + 8, pl.Y(0.08), 'P: e = 0.736', ORANGE, 12, 'start')
    label(s, pl.X(2.6), pl.Y(1.25), 'D: slope −0.368 (dashed)', PURPLE, 12, 'start')
    # bars
    bx, base, sc = 560, 230, 70
    for i, (nm, v, col) in enumerate((('P', P, ORANGE), ('I', I, GREEN), ('D', D, PURPLE), ('u', u, BLUE))):
        x = bx + i * 45
        top = base - sc * max(v, 0)
        s.rect(x, min(base, top), 32, abs(sc * v), col, stroke=col, opacity=0.35)
        label(s, x + 16, base + 18 if v >= 0 else base - 8 - 0 * v, nm, col, 13)
        label(s, x + 16, (top - 6) if v >= 0 else base + sc * abs(v) + 14, f'{v:.3f}', col, 11)
    s.line(bx - 10, base, bx + 180, base, INK, 1.2)
    label(s, bx + 85, 60, 'K_p = 1, K_i = 0.5, K_d = 1', GREY, 11.5, weight='normal')
    s.save('sweep-pid-terms.svg', OUT)


def d_noise():
    A, wsig, eps, wn, N = 1.0, 0.5, 0.02, 40.0, 4.0
    g = lambda w: w / math.sqrt(1 + (w / N) ** 2)
    assert close(eps * wn, 0.8, 1e-12) and close(eps * g(wn), 0.0796, 0.0001) and close(A * g(wsig), 0.496, 0.001)
    ph = lambda w: math.pi / 2 - math.atan(w / N)
    y = lambda t: A * math.sin(wsig * t) + eps * math.sin(wn * t)
    dy = lambda t: A * wsig * math.cos(wsig * t) + eps * wn * math.cos(wn * t)
    fy = lambda t: A * g(wsig) * math.sin(wsig * t + ph(wsig)) + eps * g(wn) * math.sin(wn * t + ph(wn))
    s = Svg(760, 430, 'Why the D term is filtered. Top: a measurement, a slow 0.5 rad/s signal with tiny 40 rad/s noise of '
                      'size 0.02, which you can barely see. Middle: its plain derivative; differentiating multiplies each '
                      'part by its frequency, so the noise grows to 0.8 and swamps the 0.5 signal. Bottom: the filtered '
                      'derivative with N = 4: the signal still comes through at 0.496, the noise is cut to 0.08')
    rows = [(y, 'measurement y: noise 0.02, hard to see', BLUE, (-1.2, 1.2)),
            (dy, 'plain derivative: noise 0.8, bigger than the signal', RED, (-1.4, 1.4)),
            (fy, 'filtered derivative, N = 4: noise 0.08', GREEN, (-0.7, 0.7))]
    for k, (f, title, col, yr) in enumerate(rows):
        pl = Plot(s, 70, 130 + k * 135, 640, 95, (0, 25), yr)
        s.line(pl.X(0), pl.Y(0), pl.X(25), pl.Y(0), GREY, 1, '4 3')
        s.line(pl.x0, pl.y0, pl.x0, pl.y0 - pl.h, INK, 1.2)
        pl.curve(f, col, 0, 25, n=3000, w=1.6)
        label(s, 75, pl.y0 - pl.h - 6, title, col, 12.5, 'start')
    label(s, 710, 422, 'time (s), 0 to 25', GREY, 11, 'end', 'normal')
    s.save('sweep-d-noise.svg', OUT)


def d_kick():
    dt, Kp, Ki, Kd = 0.01, 2.0, 1.0, 1.0

    def run(on_error):
        y1 = y2 = 0.0                       # plant 1/(s+1)²: y1' = -y1 + u, y2' = -y2 + y1
        I = 0.0
        eprev, yprev = 0.0, 0.0
        ts, us, ys = [], [], []
        for k in range(int(8 / dt) + 1):
            t = k * dt
            r = 1.0 if t >= 1.0 else 0.0
            e = r - y2
            D = Kd * (e - eprev) / dt if on_error else -Kd * (y2 - yprev) / dt
            u = Kp * e + I + D
            I += Ki * e * dt
            ts.append(t)
            us.append(u)
            ys.append(y2)
            eprev, yprev = e, y2
            y1, y2 = y1 + dt * (-y1 + u), y2 + dt * (-y2 + y1)
        return ts, us, ys
    ts, ue, ye = run(True)
    _, um, ym = run(False)
    k = ts.index(1.0) if 1.0 in ts else min(range(len(ts)), key=lambda i: abs(ts[i] - 1))
    assert close(ue[k], Kp + Kd / dt, 1e-6) and close(um[k], Kp, 1e-6)
    assert max(abs(u) for u in ue[k + 1:]) < 10
    s = Svg(760, 330, 'Derivative kick. The setpoint steps from 0 to 1 at t = 1 s on the plant 1/(s + 1)², with Kp = 2, '
                      'Ki = 1, Kd = 1, computed every 0.01 s. Differentiating the error (red), the push spikes to '
                      '2 + 1/0.01 = 102 for one step. Differentiating the measurement (blue), it starts at Kp = 2: no kick')
    pl = Plot(s, 70, 280, 460, 220, (0, 8), (-1, 8))
    pl.axes(xt=(0, 1, 2, 4, 6, 8), yt=(0, 2, 4, 6, 8), xl='time (s)', yl='controller push u')
    clip = lambda us: [min(u, 7.9) for u in us]
    poly(pl, ts, clip(ue), RED, 2)
    poly(pl, ts, um, BLUE, 2.5)
    arrow(s, pl.X(1) + 30, pl.Y(7.2), pl.X(1) + 4, pl.Y(7.7), RED, 1.6)
    label(s, pl.X(1) + 34, pl.Y(7.0), 'spike: 2 + 1/0.01 = 102 (off the chart)', RED, 11.5, 'start')
    label(s, pl.X(1) + 8, pl.Y(2) + 18, 'starts at K_p = 2', BLUE, 11.5, 'start')
    label(s, 560, 110, 'red: K_d de/dt', RED, 12.5, 'start')
    label(s, 560, 135, 'blue: −K_d dy/dt', BLUE, 12.5, 'start')
    label(s, 560, 180, 'same loop, same gains;', GREY, 12, 'start', 'normal')
    label(s, 560, 198, 'only where D looks', GREY, 12, 'start', 'normal')
    label(s, 560, 216, 'has changed', GREY, 12, 'start', 'normal')
    s.save('sweep-d-kick.svg', OUT)


# ================= 22 PID control 2 =================

def lambda_vs_zn():
    K, tau, theta = 2.0, 10.0, 3.0
    zn = (1.2 * tau / (K * theta), 2 * theta, 0.5 * theta)
    lam = (tau / (K * (6 + theta)), tau)
    assert zn == (2.0, 6.0, 1.5) and close(lam[0], 0.556, 0.001) and lam[1] == 10
    ts, yz, _ = fopdt_pid(*zn, t1=80)
    _, yl, _ = fopdt_pid(lam[0], lam[1], 0.0, t1=80)
    oz, ol = max(yz) - 1, max(yl) - 1
    tz = settle(ts, yz)
    tl = settle(ts, yl)
    assert oz > 0.2 and ol < 0.01
    s = Svg(720, 320, f'The same plant, 2 e^(-3s)/(10 s + 1), after a unit setpoint step, with two tunings. '
                      f'Ziegler-Nichols PID (Kp = 2, Ti = 6 s, Td = 1.5 s) overshoots by {oz * 100:.0f} percent and rings. '
                      f'Lambda PI with lambda = 6 s (Kp = 0.56, Ti = 10 s) rises smoothly with no overshoot and is '
                      f'within 2 percent by {tl:.0f} s')
    pl = Plot(s, 70, 270, 440, 210, (0, 80), (0, 1.6))
    pl.axes(xt=(0, 20, 40, 60, 80), yt=(0, 0.5, 1, 1.5), xl='time (s)', yl='output')
    s.line(pl.X(0), pl.Y(1), pl.X(80), pl.Y(1), GREY, 1, '4 3')
    poly(pl, ts, yz, RED)
    poly(pl, ts, yl, GREEN)
    i = max(range(len(yz)), key=lambda k: yz[k])
    pl.dot(ts[i], yz[i], RED, 4)
    label(s, pl.X(ts[i]) + 8, pl.Y(yz[i]) - 4, f'{oz * 100:.0f}% over', RED, 11, 'start')
    label(s, 530, 100, 'Ziegler–Nichols PID', RED, 12.5, 'start')
    label(s, 530, 120, 'K_p = 2, T_i = 6, T_d = 1.5', RED, 11.5, 'start', 'normal')
    label(s, 530, 165, 'lambda PI, λ = 6 s', GREEN, 12.5, 'start')
    label(s, 530, 185, 'K_p = 0.56, T_i = 10', GREEN, 11.5, 'start', 'normal')
    label(s, 530, 205, f'no overshoot, settled by {tl:.0f} s', GREEN, 11.5, 'start', 'normal')
    s.save('sweep-lambda-vs-zn.svg', OUT)
    return oz, tl, tz


def settle(ts, ys, final=1.0, band=0.02):
    last = 0.0
    for t, y in zip(ts, ys):
        if abs(y - final) > band * abs(final):
            last = t
    return last


def setpoint_weighting():
    Kp, Ti, Td = 2.0, 6.0, 1.5
    dist = lambda t: -0.25 if t >= 60 else 0.0
    runs = {}
    for beta in (1.0, 0.5, 0.0):
        runs[beta] = fopdt_pid(Kp, Ti, Td, beta=beta, t1=120, d=dist)
    ts = runs[1.0][0]
    over = {b: max(y for t, y in zip(ts, runs[b][1]) if t < 60) - 1 for b in runs}
    assert over[1.0] > over[0.5] > over[0.0]
    k60 = ts.index(next(t for t in ts if t >= 60))
    # after the disturbance, every beta behaves the same (the loop has settled at 1 before t = 60)
    a = [y for t, y in zip(ts, runs[1.0][1]) if t >= 60]
    for b in (0.5, 0.0):
        bb = [y for t, y in zip(ts, runs[b][1]) if t >= 60]
        assert max(abs(x - y) for x, y in zip(a, bb)) < 0.01
    dip = min(a) - 1
    s = Svg(740, 320, f'Setpoint weighting on the Ziegler-Nichols PID. Setpoint step at 0 s, a load pushing the plant '
                      f'down at 60 s. With beta = 1 the setpoint overshoot is {over[1.0] * 100:.0f} percent, with 0.5 '
                      f'{over[0.5] * 100:.0f} percent, with 0 {over[0.0] * 100:.0f} percent. After 60 s the three curves '
                      f'lie on top of each other: the disturbance response (a dip of {abs(dip):.2f}) is the same for every beta')
    pl = Plot(s, 70, 270, 480, 210, (0, 120), (0, 1.5))
    pl.axes(xt=(0, 20, 40, 60, 80, 100, 120), yt=(0, 0.5, 1, 1.5), xl='time (s)', yl='output')
    s.line(pl.X(0), pl.Y(1), pl.X(120), pl.Y(1), GREY, 1, '4 3')
    for b, col in ((1.0, RED), (0.5, ORANGE), (0.0, GREEN)):
        poly(pl, ts, runs[b][1], col, 2.2)
    arrow(s, pl.X(60), pl.Y(1.45), pl.X(60), pl.Y(1.12), PURPLE, 1.8)
    label(s, pl.X(60), pl.Y(1.45) - 6, 'load hits', PURPLE, 11)
    for i, (b, col) in enumerate(((1.0, RED), (0.5, ORANGE), (0.0, GREEN))):
        label(s, 570, 100 + 24 * i, f'β = {b:g}: {over[b] * 100:.0f}% over', col, 12.5, 'start')
    label(s, 570, 190, 'after the load:', GREY, 12, 'start', 'normal')
    label(s, 570, 208, 'all three the same', GREY, 12, 'start', 'normal')
    s.save('sweep-setpoint-weighting.svg', OUT)


# ================= 23 Root locus 1 =================

def rl_conditions():
    p = [0, -1, -2]
    s0 = complex(0, math.sqrt(2))
    angs = [deg(s0 - q) for q in p]
    lens = [abs(s0 - q) for q in p]
    assert close(sum(angs), 180, 1e-9) and close(lens[0] * lens[1] * lens[2], 6, 1e-9)
    assert [round(a, 1) for a in angs] == [90.0, 54.7, 35.3]
    s = Svg(720, 330, 'The two conditions at one point. For L = K/(s(s + 1)(s + 2)), the point s = j1.414 on the '
                      'imaginary axis: arrows from the three poles at 0, -1 and -2. Their angles, 90, 54.7 and 35.3 degrees, '
                      'add to 180, so the point is on the locus. Their lengths, 1.414, 1.732 and 2.449, multiply to 6, '
                      'so K = 6 puts a pole there: the ultimate gain from Routh')
    pl = splane(s, 60, 290, 360, 240, (-2.6, 0.8), (-0.4, 2.0), xt=(-2, -1), yt=(1, 1.41))
    for q, col in zip(p, (BLUE, ORANGE, PURPLE)):
        xmark(s, pl.X(q), pl.Y(0), INK)
        vec(s, pl, complex(q, 0), s0, col)
    s.circle(pl.X(0), pl.Y(math.sqrt(2)), 6, RED)
    label(s, pl.X(0) - 12, pl.Y(math.sqrt(2)) - 10, 's = j1.414', RED, 12, 'end')
    rows = [('from 0:', 90.0, 1.414, BLUE), ('from −1:', 54.7, 1.732, ORANGE), ('from −2:', 35.3, 2.449, PURPLE)]
    label(s, 450, 70, 'angle', INK, 12.5, 'start')
    label(s, 560, 70, 'length', INK, 12.5, 'start')
    for i, (nm, a, l, col) in enumerate(rows):
        y = 100 + 28 * i
        label(s, 445, y, nm, col, 12.5, 'end')
        label(s, 450, y, f'{a:.1f}°', col, 12.5, 'start')
        label(s, 560, y, f'{l:.3f}', col, 12.5, 'start')
    s.line(450, 192, 680, 192, GREY, 1)
    label(s, 450, 215, 'sum = 180°', GREEN, 13, 'start')
    label(s, 560, 215, 'product = 6', GREEN, 13, 'start')
    label(s, 450, 250, 'angle: on the locus', INK, 12, 'start', 'normal')
    label(s, 450, 270, 'length: K = 6 puts a pole here', INK, 12, 'start', 'normal')
    s.save('sweep-rl-conditions.svg', OUT)


def rl_rules():
    p = [0, -1, -2]
    cen = sum(p) / 3
    assert cen == -1 and [180 * (2 * k + 1) / 3 for k in range(3)] == [60, 180, 300]
    pts = locus_points([1], [1, 3, 2, 0], kgrid(1e-3, 300, 1200))
    s = Svg(720, 360, 'The first rules on K/(s(s + 1)(s + 2)): three poles, no zeros, so three branches, all going to '
                      'infinity. Real axis: on the locus where an odd number of poles lie to the right, so between 0 and -1 '
                      'and left of -2 (thick). Asymptotes at 60, 180 and 300 degrees from the centroid (0 - 1 - 2)/3 = -1 '
                      '(dashed). The grey dots are the true locus, computed')
    pl = splane(s, 60, 330, 420, 290, (-4, 1.5), (-3, 3), xt=(-3, -2, -1, 1), yt=(-2, -1, 1, 2))
    for z in pts:
        if -4 < z.real < 1.5 and abs(z.imag) < 3:
            s.circle(pl.X(z.real), pl.Y(z.imag), 1.3, GREY)
    s.line(pl.X(-1), pl.Y(0), pl.X(0), pl.Y(0), RED, 5)
    s.line(pl.X(-4), pl.Y(0), pl.X(-2), pl.Y(0), RED, 5)
    for a in (60, 300):
        r = 3.4
        s.line(pl.X(-1), pl.Y(0), pl.X(-1 + r * math.cos(math.radians(a))), pl.Y(r * math.sin(math.radians(a))),
               PURPLE, 1.6, '6 4')
    for q in p:
        xmark(s, pl.X(q), pl.Y(0), INK)
    s.circle(pl.X(-1), pl.Y(0), 4, PURPLE)
    for x, n in ((-0.5, 1), (-1.5, 2), (-3, 3)):
        label(s, pl.X(x), pl.Y(0) + 36, f'{n} right', RED if n % 2 else GREY, 10.5)
    label(s, 500, 80, 'n = 3 poles, m = 0 zeros', INK, 12.5, 'start')
    label(s, 500, 105, '3 branches to infinity', INK, 12.5, 'start')
    label(s, 500, 145, 'real axis: odd count', RED, 12.5, 'start')
    label(s, 500, 165, 'to the right (thick red)', RED, 12.5, 'start')
    label(s, 500, 205, 'centroid (0 − 1 − 2)/3 = −1', PURPLE, 12.5, 'start')
    label(s, 500, 225, 'asymptotes 60°, 180°, 300°', PURPLE, 12.5, 'start')
    label(s, 500, 265, 'grey: the true locus', GREY, 12, 'start', 'normal')
    s.save('sweep-rl-rules.svg', OUT)


# ================= 24 Root locus 2 =================

def rl_test_point():
    s0 = complex(-3, 4)
    z, p1, p2 = -1, 0, -2
    a = [deg(s0 - z), deg(s0 - p1), deg(s0 - p2)]
    assert [round(x, 2) for x in a] == [116.57, 126.87, 104.04]
    tot = a[0] - a[1] - a[2]
    assert close(tot, -114.34, 0.01)
    s = Svg(720, 330, 'Testing s = -3 + 4j on the locus of K(s + 1)/(s(s + 2)). Arrows from the zero at -1 (angle '
                      '116.57 degrees) and the poles at 0 (126.87) and -2 (104.04). Zero angles add, pole angles subtract: '
                      '116.57 - 126.87 - 104.04 = -114.34 degrees, not 180, so the point is not on the locus')
    pl = splane(s, 60, 300, 380, 260, (-4, 1), (-0.6, 4.6), xt=(-3, -2, -1), yt=(2, 4))
    vec(s, pl, complex(z, 0), s0, GREEN)
    vec(s, pl, complex(p1, 0), s0, BLUE)
    vec(s, pl, complex(p2, 0), s0, ORANGE)
    s.circle(pl.X(z), pl.Y(0), 6, 'white', GREEN)
    xmark(s, pl.X(p1), pl.Y(0), BLUE)
    xmark(s, pl.X(p2), pl.Y(0), ORANGE)
    s.circle(pl.X(-3), pl.Y(4), 6, RED)
    label(s, pl.X(-3) - 10, pl.Y(4) - 6, '−3 + 4j', RED, 12, 'end')
    label(s, 470, 80, 'zero at −1:  +116.57°', GREEN, 12.5, 'start')
    label(s, 470, 108, 'pole at 0:  −126.87°', BLUE, 12.5, 'start')
    label(s, 470, 136, 'pole at −2:  −104.04°', ORANGE, 12.5, 'start')
    s.line(470, 150, 700, 150, GREY, 1)
    label(s, 470, 175, 'total: −114.34°', INK, 13, 'start')
    label(s, 470, 200, 'not ±180°: not on the locus', RED, 12.5, 'start')
    s.save('sweep-rl-test-point.svg', OUT)


def rl_gain_at_point():
    zeta = 0.358
    s0 = complex(-1.006, 2.627)
    dists = [abs(s0 - q) for q in (0, -4, -6)]
    K = dists[0] * dists[1] * dists[2]
    assert close(K, 63.2, 0.1)
    assert close(-s0.real / abs(s0), zeta, 0.001)
    rts = roots([1, 10, 24, K])
    assert min(abs(r - s0) for r in rts) < 0.01
    pts = locus_points([1], [1, 10, 24, 0], kgrid(1e-3, 2000, 1500))
    s = Svg(720, 350, 'Finding the gain at a point on the locus of K/(s(s + 4)(s + 6)). The line of zeta = 0.358 '
                      '(30 percent overshoot) crosses the locus at -1.006 + 2.627j. Its distances to the poles at 0, -4 '
                      'and -6 are 2.81, 3.98 and 5.64; their product is K = 63.2')
    pl = splane(s, 60, 320, 420, 280, (-7, 1), (-0.5, 4.5), xt=(-6, -4, -2), yt=(1, 2, 3, 4))
    for z in pts:
        if -7 < z.real < 1 and -0.5 < z.imag < 4.5:
            s.circle(pl.X(z.real), pl.Y(z.imag), 1.3, GREY)
    th = math.acos(zeta)
    s.line(pl.X(0), pl.Y(0), pl.X(-4.5 * math.cos(th)), pl.Y(4.5 * math.sin(th)), PURPLE, 1.6, '6 4')
    label(s, pl.X(-4.4 * math.cos(th)) - 6, pl.Y(4.4 * math.sin(th)), 'ζ = 0.358', PURPLE, 11.5, 'end')
    for q, col, dd in zip((0, -4, -6), (BLUE, ORANGE, GREEN), dists):
        xmark(s, pl.X(q), pl.Y(0), INK)
        s.line(pl.X(q), pl.Y(0), pl.X(s0.real), pl.Y(s0.imag), col, 2)
    s.circle(pl.X(s0.real), pl.Y(s0.imag), 6, RED)
    for i, (q, col, dd) in enumerate(zip((0, -4, -6), (BLUE, ORANGE, GREEN), dists)):
        label(s, 500, 90 + 26 * i, f'from {q:g}: {dd:.2f}', col, 12.5, 'start')
    s.line(500, 160, 690, 160, GREY, 1)
    label(s, 500, 185, f'K = 2.81 × 3.98 × 5.64', INK, 12.5, 'start')
    label(s, 500, 207, f'= {K:.1f}', INK, 13, 'start')
    label(s, 500, 245, 'grey: the locus', GREY, 12, 'start', 'normal')
    assert [round(d, 2) for d in dists] == [2.81, 3.98, 5.64]
    s.save('sweep-rl-gain-at-point.svg', OUT)


def rl_departure():
    pole = complex(-1, math.sqrt(2))
    th = 180 + deg(pole - (-2)) - deg(pole - pole.conjugate())
    assert close(th, 144.74, 0.01)
    # numerically: a small K moves the pole in direction th
    rts = roots([1, 2 + 1e-4, 3 + 2e-4])
    r = min(rts, key=lambda z: abs(z - pole))
    assert close(deg(r - pole), 144.74, 0.05)
    pts = locus_points([1, 2], [1, 2, 3], kgrid(1e-3, 300, 1500))
    # the branches lie on a circle about the zero, radius sqrt(3)
    assert all(abs(abs(z + 2) - math.sqrt(3)) < 1e-6 for z in pts if abs(z.imag) > 1e-6)
    s = Svg(720, 340, 'The departure angle for K(s + 2)/(s² + 2s + 3). Poles at -1 plus or minus 1.414j, zero at -2. '
                      'From the zero to the upper pole the angle is 54.74 degrees; from the other pole it is 90. So the '
                      'branch leaves at 180 + 54.74 - 90 = 144.74 degrees, up and to the left, and follows a circle of '
                      'radius 1.73 round the zero (grey, computed)')
    pl = splane(s, 60, 310, 380, 270, (-4.2, 0.6), (-2.2, 2.4), xt=(-3, -2, -1), yt=(-1.41, 1.41))
    for z in pts:
        if -4.2 < z.real < 0.6:
            s.circle(pl.X(z.real), pl.Y(z.imag), 1.3, GREY)
    vec(s, pl, complex(-2, 0), pole, GREEN)
    vec(s, pl, pole.conjugate(), pole, BLUE)
    d = complex(math.cos(math.radians(th)), math.sin(math.radians(th)))
    vec(s, pl, pole, pole + 0.9 * d, RED, 2.8)
    s.circle(pl.X(-2), pl.Y(0), 6, 'white', GREEN)
    xmark(s, pl.X(-1), pl.Y(math.sqrt(2)), INK)
    xmark(s, pl.X(-1), pl.Y(-math.sqrt(2)), INK)
    label(s, pl.X((pole + 0.9 * d).real) - 4, pl.Y((pole + 0.9 * d).imag) - 8, '144.74°', RED, 12, 'end')
    label(s, 470, 90, 'from the zero: +54.74°', GREEN, 12.5, 'start')
    label(s, 470, 116, 'from the other pole: −90°', BLUE, 12.5, 'start')
    s.line(470, 130, 700, 130, GREY, 1)
    label(s, 470, 155, 'θ_D = 180 + 54.74 − 90', RED, 12.5, 'start')
    label(s, 470, 177, '= 144.74°: up and left', RED, 12.5, 'start')
    s.save('sweep-rl-departure.svg', OUT)


# ================= 25 Root-locus design =================

def lead_angle():
    P, zc, pc = complex(-2, 4), -3, -12
    tz, tp = deg(P - zc), deg(P - pc)
    assert close(tz, 75.96, 0.01) and close(tp, 21.80, 0.01) and close(tz - tp, 54.16, 0.01)
    s = Svg(720, 320, 'Why a lead compensator leads. Its zero (at -3) is nearer the origin than its pole (at -12). Seen '
                      'from a point above the axis, here -2 + 4j, the arrow from the zero is steep (75.96 degrees) and the '
                      'arrow from the pole is shallow (21.80). Zero angles add and pole angles subtract, so the compensator '
                      'adds 54.16 degrees there')
    pl = splane(s, 50, 290, 420, 250, (-13, 1), (-0.5, 4.8), xt=(-12, -9, -6, -3), yt=(2, 4))
    vec(s, pl, complex(zc, 0), P, GREEN)
    vec(s, pl, complex(pc, 0), P, ORANGE)
    s.circle(pl.X(zc), pl.Y(0), 6, 'white', GREEN)
    xmark(s, pl.X(pc), pl.Y(0), ORANGE)
    s.circle(pl.X(P.real), pl.Y(P.imag), 6, RED)
    label(s, pl.X(P.real) + 10, pl.Y(P.imag) - 6, '−2 + 4j', RED, 12, 'start')
    label(s, pl.X(zc), pl.Y(0) + 22, 'zero −3', GREEN, 11)
    label(s, pl.X(pc), pl.Y(0) + 22, 'pole −12', ORANGE, 11)
    label(s, 500, 90, 'zero: +75.96°', GREEN, 13, 'start')
    label(s, 500, 116, 'pole: −21.80°', ORANGE, 13, 'start')
    s.line(500, 130, 700, 130, GREY, 1)
    label(s, 500, 155, 'net: +54.16° of lead', INK, 13, 'start')
    label(s, 500, 200, 'zero nearer the origin', GREY, 12, 'start', 'normal')
    label(s, 500, 218, '→ steeper → positive net', GREY, 12, 'start', 'normal')
    s.save('sweep-lead-angle.svg', OUT)


def lead_design():
    sd = complex(-2.014, 5.255)
    ang = -(deg(sd) + deg(sd + 4) + deg(sd + 6))
    assert close(ang, -233.08, 0.05)
    thc = -180 - ang
    assert close(thc, 53.08, 0.05)
    assert close(deg(sd + 5), 60.4, 0.05)
    pc = 42.97
    assert close(deg(sd + pc), 60.4 - 53.08, 0.1)
    Kc = abs(sd) * abs(sd + 4) * abs(sd + 6) * abs(sd + pc) / abs(sd + 5)
    assert close(Kc, 1425, 2)
    den_c = polymul(polymul([1, 0], [1, 4]), polymul([1, 6], [1, pc]))
    cl = padd(den_c, [1425 * c for c in [1, 5]])
    rts = sorted(roots(cl), key=lambda z: z.real)
    assert close(rts[0].real, -43.8, 0.1) and close(rts[1].real, -5.13, 0.02)
    assert close(rts[2].real, -2.01, 0.01) and close(abs(rts[2].imag), 5.26, 0.01)
    pu = locus_points([1], [1, 10, 24, 0], kgrid(1e-3, 3000, 1500))
    pc_pts = locus_points([1, 5], den_c, kgrid(1e-2, 2e4, 1800))
    ts, yu = tf_step([63.2], [1, 10, 24, 63.2], 6, 6000)
    tc, yc = tf_step([1425, 7125], cl, 6, 12000)
    su, sc = settle(ts, yu), settle(tc, yc)
    ou, oc = max(yu) - 1, max(yc) - 1
    assert close(ou, 0.28, 0.01) and close(oc, 0.31, 0.01) and close(su, 3.98, 0.01) and close(sc, 1.96, 0.01)
    s = Svg(780, 360, f'The lead design. Left: the uncompensated locus (grey) crosses the zeta = 0.358 line at '
                      f'-1.006 + 2.627j; the target -2.014 + 5.255j (red) is off it. With the lead (s + 5)/(s + 42.97), the '
                      f'new locus (blue) passes through the target. Right: step responses. Uncompensated K = 63.2: '
                      f'{ou * 100:.0f} percent over, settled by {su:.1f} s. Compensated K = 1425: {oc * 100:.0f} percent '
                      f'over, settled by {sc:.1f} s')
    pl = splane(s, 50, 320, 330, 270, (-8, 1), (-0.5, 7), xt=(-6, -4, -2), yt=(2, 4, 6))
    for z in pu:
        if -8 < z.real < 1 and -0.5 < z.imag < 7:
            s.circle(pl.X(z.real), pl.Y(z.imag), 1.2, GREY)
    for z in pc_pts:
        if -8 < z.real < 1 and -0.5 < z.imag < 7:
            s.circle(pl.X(z.real), pl.Y(z.imag), 1.2, BLUE)
    th = math.acos(0.358)
    s.line(pl.X(0), pl.Y(0), pl.X(-7 * math.cos(th)), pl.Y(7 * math.sin(th)), PURPLE, 1.4, '6 4')
    s.circle(pl.X(sd.real), pl.Y(sd.imag), 6, RED)
    s.circle(pl.X(-1.006), pl.Y(2.627), 5, INK)
    label(s, pl.X(sd.real) + 10, pl.Y(sd.imag) + 4, 'target', RED, 11.5, 'start')
    label(s, pl.X(-1.006) + 10, pl.Y(2.627) + 4, 'before', INK, 11.5, 'start')
    s.circle(pl.X(-5), pl.Y(0), 5, 'white', BLUE)
    label(s, 215, 345, 'grey: before · blue: with the lead', INK, 11.5)
    pr = Plot(s, 450, 300, 300, 230, (0, 6), (0, 1.5))
    pr.axes(xt=(0, 1, 2, 3, 4, 5, 6), yt=(0, 0.5, 1, 1.3), xl='time (s)', yl='output')
    s.line(pr.X(0), pr.Y(1), pr.X(6), pr.Y(1), GREY, 1, '4 3')
    poly(pr, ts, yu, GREY)
    poly(pr, tc, yc, BLUE)
    label(s, pr.X(6), pr.Y(0.35), f'before: settled {su:.1f} s', GREY, 11.5, 'end')
    label(s, pr.X(6), pr.Y(0.2), f'with lead: settled {sc:.1f} s', BLUE, 11.5, 'end')
    s.save('sweep-lead-design.svg', OUT)
    return su, sc, ou, oc


def lag_pair():
    sdom = complex(-0.331, 0.586)
    z, p = 0.053, 0.0056
    beta = 5 / 0.53
    assert close(beta, 9.43, 0.01) and close(1 / 18.9, z, 0.001) and close(1 / (beta * 18.9), p, 0.0002)
    a = deg(sdom + z) - deg(sdom + p)
    assert close(a, -3.7, 0.15)
    assert close(z / p, beta, 0.15)
    s = Svg(720, 320, 'The lag pair, zoomed to the origin. The zero at -0.053 and pole at -0.0056 sit almost on top of '
                      'each other next to the origin. Seen from the dominant pole at -0.331 + 0.586j, far away, their two '
                      'arrows are nearly parallel: they add only -3.7 degrees, so the locus barely moves. But at s = 0 '
                      'the pair multiplies the gain by 0.053/0.0056 = 9.4')
    pl = splane(s, 50, 290, 420, 250, (-0.45, 0.06), (-0.05, 0.68), xt=(-0.4, -0.3, -0.2, -0.1), yt=(0.2, 0.4, 0.586))
    vec(s, pl, complex(-z, 0), sdom, GREEN)
    vec(s, pl, complex(-p, 0), sdom, ORANGE)
    s.circle(pl.X(-z), pl.Y(0), 5, 'white', GREEN)
    xmark(s, pl.X(-p), pl.Y(0), ORANGE, 5)
    s.circle(pl.X(sdom.real), pl.Y(sdom.imag), 6, RED)
    label(s, pl.X(sdom.real) - 8, pl.Y(sdom.imag) - 6, 'dominant pole', RED, 11.5, 'end')
    label(s, pl.X(-z) - 4, pl.Y(0) + 26, '−0.053', GREEN, 10.5, 'end')
    label(s, pl.X(-p) + 4, pl.Y(0) + 40, '−0.0056', ORANGE, 10.5, 'end')
    label(s, 500, 90, 'angle added at the', INK, 12.5, 'start')
    label(s, 500, 110, 'dominant pole: −3.7°', INK, 12.5, 'start')
    label(s, 500, 150, 'gain added at s = 0:', INK, 12.5, 'start')
    label(s, 500, 170, '0.053/0.0056 = 9.4', GREEN, 12.5, 'start')
    label(s, 500, 215, 'hardly moves the poles,', GREY, 12, 'start', 'normal')
    label(s, 500, 233, 'multiplies K_v', GREY, 12, 'start', 'normal')
    s.save('sweep-lag-pair.svg', OUT)


def lag_ramp():
    K0 = 1.06
    den0 = [1, 3, 2, 0]
    cl0 = padd(den0, [K0])
    Kc = 0.97 * K0
    zc, pc = 0.053, 0.0056
    den1 = polymul(den0, [1, pc])
    num1 = [Kc, Kc * zc]
    cl1 = padd(den1, num1)
    assert max(r.real for r in roots(cl1)) < 0
    Kv0, Kv1 = K0 / 2, Kc * zc / (2 * pc)
    assert close(Kv0, 0.53, 1e-9) and close(Kv1, 4.87, 0.02)
    ts, y0 = tf_step([K0], cl0, 300, 30000, u=lambda t: t)
    _, y1 = tf_step(num1, cl1, 300, 30000, u=lambda t: t)
    e0 = [t - y for t, y in zip(ts, y0)]
    e1 = [t - y for t, y in zip(ts, y1)]
    assert close(e0[-1], 1 / Kv0, 0.01) and close(e1[-1], 1 / Kv1, 0.02)
    s = Svg(720, 310, f'The lag design following a ramp. The error without the lag (grey) settles at 1/K_v = 1/0.53 = '
                      f'1.89. With the lag (blue), K_v = {Kv1:.2f} and the error ends near 1/{Kv1:.2f} = {1 / Kv1:.2f}, '
                      f'about nine times smaller. The lag pole is slow, at -0.0056, so the last part of that drop takes a '
                      f'few hundred seconds')
    pl = Plot(s, 70, 260, 440, 200, (0, 300), (0, 2.2))
    pl.axes(xt=(0, 50, 100, 150, 200, 250, 300), yt=(0, 0.2, 1, 1.89), xl='time (s)', yl='ramp error')
    poly(pl, ts, e0, GREY)
    poly(pl, ts, e1, BLUE)
    label(s, pl.X(300), pl.Y(1.89) - 8, 'no lag: 1.89', GREY, 11.5, 'end')
    label(s, pl.X(300), pl.Y(0.2) - 8, f'with lag: {e1[-1]:.2f}', BLUE, 11.5, 'end')
    label(s, 530, 100, f'K_v: 0.53 → {Kv1:.2f}', INK, 12.5, 'start')
    label(s, 530, 140, 'slow tail: the lag pole', GREY, 12, 'start', 'normal')
    label(s, 530, 158, 'at −0.0056 takes its time', GREY, 12, 'start', 'normal')
    s.save('sweep-lag-ramp.svg', OUT)
    return e1[-1], Kv1


# ================= 26-28 Frequency response =================

def sine_through():
    w = 1.0
    G = 1 / complex(1, w)
    assert close(abs(G), 0.707, 0.001) and close(deg(G), -45, 1e-9)
    ts, ys = tf_step([1], [1, 1], 20, 8000, u=lambda t: math.sin(t))
    ss = lambda t: abs(G) * math.sin(t + math.radians(deg(G)))
    assert max(abs(y - ss(t)) for t, y in zip(ts, ys) if t > 10) < 1e-3
    s = Svg(720, 300, 'A sine wave through G = 1/(s + 1) at omega = 1 rad/s. Input (red): size 1. Output (blue): '
                      'after a short start-up it is a sine of the same frequency, size |G(j1)| = 0.707, shifted later by '
                      '45 degrees, an eighth of a cycle (0.785 s). G(j1) = 1/(1 + j)')
    pl = Plot(s, 70, 250, 600, 190, (0, 20), (-1.2, 1.2))
    pl.axes(xt=(0, 5, 10, 15, 20), yt=(-1, -0.707, 0, 0.707, 1), xl='time (s)')
    s.line(pl.X(0), pl.Y(0), pl.X(20), pl.Y(0), GREY, 1, '4 3')
    pl.curve(math.sin, RED, 0, 20, 600, 2)
    poly(pl, ts, ys, BLUE, 2.5)
    tpk = 2 * math.pi * 2 + math.pi / 2
    s.line(pl.X(tpk), pl.Y(1), pl.X(tpk + math.pi / 4), pl.Y(1), PURPLE, 2)
    label(s, pl.X(tpk + 0.4), pl.Y(1) - 8, '0.785 s later', PURPLE, 11)
    label(s, pl.X(20), pl.Y(1.12), 'input: size 1', RED, 11.5, 'end')
    label(s, pl.X(20), pl.Y(-1.0), 'output: size 0.707, 45° behind', BLUE, 11.5, 'end')
    s.save('sweep-sine-through.svg', OUT)


def LL(w, K=1.0):
    s_ = 1j * w
    return K / (s_ * (s_ + 1) * (s_ + 2))


def s_and_t():
    ws = [10 ** (-2 + 4 * i / 4000) for i in range(4001)]
    S = [abs(1 / (1 + LL(w))) for w in ws]
    T = [abs(LL(w) / (1 + LL(w))) for w in ws]
    Ms = max(S)
    vm = min(abs(1 + LL(w)) for w in ws)
    assert close(Ms, 1 / vm, 1e-9) and close(Ms, 1.57, 0.01) and close(vm, 0.64, 0.005)
    w0 = 0.7
    assert abs(1 / (1 + LL(w0)) + LL(w0) / (1 + LL(w0)) - 1) < 1e-12
    wpk = ws[S.index(Ms)]
    s = Svg(720, 320, f'S and T for our loop L = 1/(s(s + 1)(s + 2)), sizes against frequency. At low frequency |L| is '
                      f'large: T is near 1 (tracking) and S near 0 (disturbances rejected). At high frequency it is the '
                      f'other way round. In between S peaks at M_s = 1.57 near {wpk:.2f} rad/s: there disturbances are '
                      f'made 57 percent bigger, the price of rejecting them lower down')
    pl = logplot(s, 70, 260, 440, 200, (0.01, 100), (0, 1.8))
    frame(pl, yt=(0, 0.5, 1, 1.57), xl='frequency ω (rad/s)', yl='size')
    logx_ticks(pl, (0.01, 0.1, 1, 10, 100))
    s.line(pl.X(-2), pl.Y(1), pl.X(2), pl.Y(1), GREY, 1, '4 3')
    poly(pl, [math.log10(w) for w in ws], T, BLUE)
    poly(pl, [math.log10(w) for w in ws], S, RED)
    pl.dot(math.log10(wpk), Ms, RED, 4)
    label(s, pl.X(math.log10(wpk)) + 6, pl.Y(Ms) - 8, 'M_s = 1.57', RED, 11.5, 'start')
    label(s, pl.X(-1.6), pl.Y(1) - 8, '|T| ≈ 1', BLUE, 11.5, 'start')
    label(s, pl.X(-1.6), pl.Y(0) - 8, '|S| ≈ 0', RED, 11.5, 'start')
    label(s, pl.X(1.9), pl.Y(1) - 8, '|S| ≈ 1', RED, 11.5, 'end')
    label(s, pl.X(1.9), pl.Y(0) - 8, '|T| ≈ 0', BLUE, 11.5, 'end')
    label(s, 530, 100, 'blue: T = L/(1 + L)', BLUE, 12.5, 'start')
    label(s, 530, 125, 'red: S = 1/(1 + L)', RED, 12.5, 'start')
    label(s, 530, 165, 'S + T = 1 at every ω', INK, 12.5, 'start')
    label(s, 530, 185, '(as complex numbers)', GREY, 11.5, 'start', 'normal')
    s.save('sweep-s-and-t.svg', OUT)
    return wpk


def bandwidth():
    out = {}
    for K in (0.5, 1.0):
        ws = [10 ** (-2 + 3 * i / 6000) for i in range(6001)]
        Tm = [abs(LL(w, K) / (1 + LL(w, K))) for w in ws]
        wb = next(w for w, t in zip(ws, Tm) if t < 1 / math.sqrt(2))
        ts, ys = tf_step([K], [1, 3, 2, K], 30, 6000)
        tr = first_cross(ts, ys, 0.9) - first_cross(ts, ys, 0.1)
        out[K] = (wb, tr, ws, Tm, ts, ys)
    wb1, tr1 = out[1.0][:2]
    wb5, tr5 = out[0.5][:2]
    assert wb1 > wb5 and tr1 < tr5
    for K in out:
        assert 2.1 < out[K][0] * out[K][1] < 2.2          # the rule of thumb says 1.8: only rough
    s = Svg(780, 320, f'Bandwidth and speed for K/(s(s + 1)(s + 2)) at two gains. Left: the closed-loop size |T|; the '
                      f'bandwidth is where it falls 3 dB, to 0.707: {wb5:.2f} rad/s for K = 0.5 and {wb1:.2f} rad/s for '
                      f'K = 1. Right: the step responses; the wider loop rises (10 to 90 percent) in {tr1:.2f} s, the '
                      f'narrower in {tr5:.2f} s')
    pl = logplot(s, 60, 260, 300, 200, (0.01, 10), (0, 1.4))
    frame(pl, yt=(0, 0.707, 1), xl='frequency ω (rad/s)', yl='|T|')
    logx_ticks(pl, (0.01, 0.1, 1, 10))
    s.line(pl.X(-2), pl.Y(0.707), pl.X(1), pl.Y(0.707), GREY, 1, '4 3')
    pr = Plot(s, 450, 260, 300, 200, (0, 30), (0, 1.4))
    pr.axes(xt=(0, 10, 20, 30), yt=(0, 0.1, 0.9, 1), xl='time (s)', yl='step response')
    for K, col in ((0.5, ORANGE), (1.0, BLUE)):
        wb, tr, ws, Tm, ts, ys = out[K]
        poly(pl, [math.log10(w) for w in ws], Tm, col)
        pl.dot(math.log10(wb), 0.707, col, 4)
        poly(pr, ts, ys, col)
    label(s, pl.X(math.log10(wb5)) - 6, pl.Y(0.707) + 18, f'{wb5:.2f}', ORANGE, 11, 'end')
    label(s, pl.X(math.log10(wb1)) + 6, pl.Y(0.707) + 18, f'{wb1:.2f}', BLUE, 11, 'start')
    label(s, pr.X(30), pr.Y(0.4), f'K = 1: rise {tr1:.2f} s', BLUE, 11.5, 'end')
    label(s, pr.X(30), pr.Y(0.25), f'K = 0.5: rise {tr5:.2f} s', ORANGE, 11.5, 'end')
    s.save('sweep-bandwidth.svg', OUT)
    return wb1, tr1, wb5, tr5


def closed_loop_peak():
    zeta, wn = 0.456, 4.39
    Mp = 1 / (2 * zeta * math.sqrt(1 - zeta ** 2))
    wp = wn * math.sqrt(1 - 2 * zeta ** 2)
    wbw = wn * math.sqrt((1 - 2 * zeta ** 2) + math.sqrt(4 * zeta ** 4 - 4 * zeta ** 2 + 2))
    assert close(Mp, 1.23, 0.005) and close(wp, 3.35, 0.01) and close(wbw, 5.79, 0.01)
    Tm = lambda w: abs(wn * wn / complex(wn * wn - w * w, 2 * zeta * wn * w))
    ws = [0.01 * i for i in range(1, 2001)]
    k = max(range(len(ws)), key=lambda i: Tm(ws[i]))
    assert close(Tm(ws[k]), Mp, 0.001) and close(ws[k], wp, 0.01)
    assert close(Tm(wbw), 1 / math.sqrt(2), 1e-3)
    assert close(math.exp(-math.pi * zeta / math.sqrt(1 - zeta ** 2)), 0.20, 0.005)
    s = Svg(720, 310, 'The closed-loop frequency response for zeta = 0.456, omega_n = 4.39 rad/s (20 percent overshoot, '
                      '2 s settling). Its size rises to a peak M_p = 1.23 at omega_p = 3.35 rad/s, then falls through '
                      '0.707, the -3 dB line, at the bandwidth 5.79 rad/s')
    pl = Plot(s, 70, 260, 480, 200, (0, 12), (0, 1.4))
    pl.axes(xt=(0, 2, 4, 6, 8, 10, 12), yt=(0, 0.707, 1, 1.23), xl='frequency ω (rad/s)', yl='|T(jω)|')
    s.line(pl.X(0), pl.Y(0.707), pl.X(12), pl.Y(0.707), GREY, 1, '4 3')
    pl.curve(Tm, BLUE, 0.001, 12, 600)
    pl.dot(wp, Mp, RED)
    pl.dot(wbw, 0.707, GREEN)
    label(s, pl.X(wp) + 8, pl.Y(Mp) - 6, 'M_p = 1.23 at 3.35', RED, 11.5, 'start')
    label(s, pl.X(wbw) + 8, pl.Y(0.707) - 8, 'bandwidth 5.79', GREEN, 11.5, 'start')
    label(s, 570, 100, 'ζ = 0.456 → 20% over', INK, 12.5, 'start')
    label(s, 570, 122, 'ω_n = 4.39 → 2 s settle', INK, 12.5, 'start')
    label(s, 570, 165, 'ζ sets the peak,', GREY, 12, 'start', 'normal')
    label(s, 570, 183, 'ω_n sets the width', GREY, 12, 'start', 'normal')
    s.save('sweep-closed-loop-peak.svg', OUT)


def gain_for_pm():
    f = lambda w: -90 - math.degrees(math.atan(w)) - math.degrees(math.atan(w / 2)) + 135
    lo, hi = 0.1, 2.0
    for _ in range(80):
        mid = (lo + hi) / 2
        if f(lo) * f(mid) <= 0:
            hi = mid
        else:
            lo = mid
    wc = lo
    assert close(wc, 0.562, 0.001)
    K = 1 / abs(LL(wc))
    assert close(K, 1.34, 0.005) and close(6 / K, 4.48, 0.01) and close(20 * math.log10(6 / K), 13.0, 0.05)
    s = Svg(720, 380, 'Choosing K for a 45 degree phase margin on K/(s(s + 1)(s + 2)). Bottom: the phase, which gain '
                      'never changes, is -135 degrees at 0.562 rad/s, so that must become the crossover. Top: with K = 1 '
                      'the size there is 0.747 (-2.5 dB); raising K to 1/0.747 = 1.34 lifts the whole curve by 2.5 dB so '
                      'it crosses 0 dB at 0.562. Gain margin is then 6/1.34 = 4.48, 13.0 dB')
    pm = logplot(s, 80, 170, 440, 130, (0.05, 5), (-40, 30))
    frame(pm, yt=(-40, -20, 0, 20), yl='size (dB)')
    logx_ticks(pm, (0.1, 0.562, 1, 5))
    s.line(pm.X(math.log10(0.05)), pm.Y(0), pm.X(math.log10(5)), pm.Y(0), GREY, 1, '4 3')
    logcurve(pm, lambda w: 20 * math.log10(abs(LL(w))), 0.05, 5, GREY, dash='6 4')
    logcurve(pm, lambda w: 20 * math.log10(abs(LL(w, K))), 0.05, 5, BLUE)
    pm.dot(math.log10(wc), 0, BLUE, 4)
    pm.dot(math.log10(wc), 20 * math.log10(abs(LL(wc))), GREY, 4)
    label(s, pm.X(math.log10(5)), pm.Y(22), 'grey: K = 1 · blue: K = 1.34', INK, 11.5, 'end')
    pp = logplot(s, 80, 340, 440, 130, (0.05, 5), (-260, -80))
    frame(pp, yt=(-90, -135, -180, -225), xl='frequency ω (rad/s)', yl='phase (°)')
    logx_ticks(pp, (0.1, 0.562, 1, 5))
    s.line(pp.X(math.log10(0.05)), pp.Y(-135), pp.X(math.log10(5)), pp.Y(-135), GREY, 1, '4 3')
    s.line(pp.X(math.log10(0.05)), pp.Y(-180), pp.X(math.log10(5)), pp.Y(-180), RED, 1, '4 3')
    logcurve(pp, lambda w: deg(LL(w)) - (360 if deg(LL(w)) > 0 else 0), 0.05, 5, PURPLE)
    pp.dot(math.log10(wc), -135, PURPLE, 4)
    s.line(pm.X(math.log10(wc)), pm.y0 - pm.h, pm.X(math.log10(wc)), pp.y0, ORANGE, 1, '3 3')
    label(s, 545, 110, 'at 0.562 rad/s:', INK, 12.5, 'start')
    label(s, 545, 132, 'phase −135° → PM 45°', PURPLE, 12.5, 'start')
    label(s, 545, 154, 'K = 1 size 0.747', GREY, 12.5, 'start')
    label(s, 545, 176, 'so K = 1/0.747 = 1.34', BLUE, 12.5, 'start')
    label(s, 545, 230, 'GM = 6/1.34 = 4.48', INK, 12.5, 'start')
    label(s, 545, 252, '= 13.0 dB', INK, 12.5, 'start')
    s.save('sweep-gain-for-pm.svg', OUT)


# ================= 29 Nyquist 1 =================

def nyq_curve(f, w0=0.05, w1=50, n=1500):
    ws = [w0 * (w1 / w0) ** (i / n) for i in range(n + 1)]
    return [f(w) for w in ws]


def nyquist_two_gains():
    for K, Z in ((1, 0), (10, 2)):
        rts = roots([1, 3, 2, K])
        assert sum(1 for r in rts if r.real > 0) == Z
    assert close(LL(math.sqrt(2), 10).real, -10 / 6, 1e-9)
    s = Svg(780, 350, 'Counting encirclements. Our loop K/(s(s + 1)(s + 2)), with P = 0 open-loop poles on the right, '
                      'drawn for positive (solid) and negative (dashed) frequency. Left, K = 1: the curve crosses the '
                      'negative real axis at -0.167, to the right of -1, and never goes round it: N = 0, so Z = 0, stable. '
                      'Right, K = 10: it crosses at -1.67, left of -1, and goes round -1 twice clockwise: N = 2, so '
                      'Z = 2 poles on the right, unstable')
    for k, (K, xr, yr, title, col) in enumerate(((1, (-1.6, 0.4), (-1, 1), 'K = 1: N = 0, Z = 0, stable', GREEN),
                                                 (10, (-3, 0.6), (-1.8, 1.8), 'K = 10: N = 2, Z = 2, unstable', RED))):
        x0 = 50 + k * 390
        pl = Plot(s, x0, 310, 310, 250, xr, yr)
        s.line(x0, pl.Y(0), x0 + 310, pl.Y(0), INK, 1.2)
        s.line(pl.X(0), 310, pl.X(0), 60, INK, 1.2)
        pts = nyq_curve(lambda w: LL(w, K))
        inside = [z for z in pts if xr[0] <= z.real <= xr[1] and yr[0] <= z.imag <= yr[1]]
        poly(pl, [z.real for z in inside], [z.imag for z in inside], col, 2.3)
        poly(pl, [z.real for z in inside], [-z.imag for z in inside], col, 1.6, '6 4')
        s.circle(pl.X(-1), pl.Y(0), 5, INK)
        label(s, pl.X(-1), pl.Y(0) + 18, '−1', INK, 12)
        cross = -K / 6
        pl.dot(cross, 0, PURPLE, 4)
        label(s, pl.X(cross), pl.Y(0) - 10, f'{cross:.3g}', PURPLE, 11)
        label(s, x0 + 155, 45, title, col, 13)
        label(s, x0 + 155, 335, '−1 outside the loop the curve makes' if K == 1 else '−1 inside the loop the curve makes',
              col, 12)
    s.save('sweep-nyquist-two-gains.svg', OUT)


def margins_lie():
    num, den = [0.3, 0.3], [1, 0.5, 1, 0]
    Lf = lambda w: peval(num, 1j * w) / peval(den, 1j * w)
    assert max(r.real for r in roots(padd(den, num))) < 0
    ws = [10 ** (-2 + 4 * i / 40000) for i in range(40001)]
    vals = [Lf(w) for w in ws]
    gms = [1 / abs(a.real) for a, b in zip(vals, vals[1:]) if a.imag * b.imag < 0 and a.real < 0]
    pms = [180 - abs(deg(a)) for a, b in zip(vals, vals[1:]) if (abs(a) - 1) * (abs(b) - 1) < 0]
    k = min(range(len(vals)), key=lambda i: abs(1 + vals[i]))
    vm = abs(1 + vals[k])
    assert len(gms) == 1 and close(gms[0], 3.33, 0.01) and close(20 * math.log10(gms[0]), 10.5, 0.05)
    assert len(pms) == 1 and close(pms[0], 98.1, 0.2)
    assert close(vm, 0.48, 0.005) and close(1 / vm, 2.10, 0.01)
    ours = min(abs(1 + LL(w)) for w in ws)
    assert close(ours, 0.64, 0.005)
    near = vals[k]
    s = Svg(720, 360, 'Margins can lie. The loop 0.3(s + 1)/(s(s² + 0.5s + 1)) has a gain margin of 3.33 (10.5 dB) and '
                      'a phase margin of 98 degrees, both well past the targets. Yet its curve swings in to 0.48 from -1, '
                      'between the two places the margins measure, closer than our loop gets (0.64) with only 53 degrees '
                      'of phase margin. M_s = 1/0.48 = 2.1')
    pl = Plot(s, 60, 320, 380, 280, (-2.2, 0.8), (-2.2, 0.6))
    s.line(60, pl.Y(0), 440, pl.Y(0), INK, 1.2)
    s.line(pl.X(0), 320, pl.X(0), 40, INK, 1.2)
    s.add(f'<circle cx="{pl.X(0):.1f}" cy="{pl.Y(0):.1f}" r="{pl.X(1) - pl.X(0):.1f}" fill="none" stroke="{GREY}" '
          f'stroke-dasharray="4 3"/>')
    inside = [z for z in vals if -2.2 <= z.real <= 0.8 and -2.2 <= z.imag <= 0.6]
    poly(pl, [z.real for z in inside], [z.imag for z in inside], BLUE, 2.5)
    s.circle(pl.X(-1), pl.Y(0), 5, INK)
    label(s, pl.X(-1) - 4, pl.Y(0) - 8, '−1', INK, 12, 'end')
    s.line(pl.X(-1), pl.Y(0), pl.X(near.real), pl.Y(near.imag), RED, 2.5)
    label(s, pl.X((near.real - 1) / 2) - 4, pl.Y(near.imag / 2) + 18, '0.48', RED, 12.5, 'end')
    pl.dot(-1 / gms[0], 0, PURPLE, 4)
    label(s, pl.X(-1 / gms[0]) + 4, pl.Y(0) - 10, 'GM: crosses at −0.30', PURPLE, 11, 'start')
    label(s, 470, 80, 'gain margin 10.5 dB ✓', GREEN, 12.5, 'start')
    label(s, 470, 104, 'phase margin 98° ✓', GREEN, 12.5, 'start')
    label(s, 470, 128, 'closest to −1: 0.48 ✗', RED, 12.5, 'start')
    label(s, 470, 175, 'our loop, PM only 53°,', GREY, 12, 'start', 'normal')
    label(s, 470, 193, 'stays 0.64 away', GREY, 12, 'start', 'normal')
    label(s, 470, 240, 'M_s = 1/0.48 = 2.1', INK, 12.5, 'start')
    label(s, 470, 262, 'dashed: the unit circle', GREY, 11.5, 'start', 'normal')
    s.save('sweep-margins-lie.svg', OUT)


def ms_circle():
    Ms = 2.0
    r = 1 / Ms
    gm = Ms / (Ms - 1)
    pm = math.degrees(2 * math.asin(1 / (2 * Ms)))
    assert gm == 2 and close(pm, 28.96, 0.01)
    # the circle of radius r about -1 meets the unit circle where the angle from the negative real axis is pm
    pt = complex(-math.cos(math.radians(pm)), -math.sin(math.radians(pm)))
    assert close(abs(pt + 1), r, 1e-9)
    s = Svg(780, 360, 'What M_s = 2 guarantees. The curve must stay outside the red circle of radius 1/M_s = 0.5 around '
                      '-1. So it cannot cross the negative real axis left of -0.5: gain margin at least 2 (6 dB). And it '
                      'cannot cross the unit circle within 29 degrees of the negative real axis, where the red circle '
                      'meets it: phase margin at least 2 asin(1/4) = 29 degrees')
    pl = Plot(s, 60, 330, 380, 300, (-2.0, 0.6), (-1.4, 0.8))
    s.line(60, pl.Y(0), 440, pl.Y(0), INK, 1.2)
    s.line(pl.X(0), 330, pl.X(0), 30, INK, 1.2)
    rr = pl.X(1) - pl.X(0)
    s.add(f'<circle cx="{pl.X(0):.1f}" cy="{pl.Y(0):.1f}" r="{rr:.1f}" fill="none" stroke="{GREY}" stroke-dasharray="4 3"/>')
    s.add(f'<circle cx="{pl.X(-1):.1f}" cy="{pl.Y(0):.1f}" r="{rr * r:.1f}" fill="{RED}" fill-opacity="0.12" '
          f'stroke="{RED}" stroke-width="2"/>')
    s.circle(pl.X(-1), pl.Y(0), 4, INK)
    label(s, pl.X(-1), pl.Y(0) + 18, '−1', INK, 12)
    pl.dot(-0.5, 0, PURPLE, 5)
    label(s, pl.X(-0.5) + 4, pl.Y(0) - 10, '−0.5 → GM ≥ 2', PURPLE, 11.5, 'start')
    pl.dot(pt.real, pt.imag, ORANGE, 5)
    s.line(pl.X(0), pl.Y(0), pl.X(pt.real), pl.Y(pt.imag), ORANGE, 1.6)
    label(s, pl.X(pt.real) + 8, pl.Y(pt.imag) + 18, '29° → PM ≥ 29°', ORANGE, 11.5, 'start')
    label(s, pl.X(-1), pl.Y(0.62), 'radius 1/M_s = 0.5', RED, 12)
    label(s, 530, 90, 'M_s = 2', INK, 13, 'start')
    label(s, 530, 120, 'GM ≥ M_s/(M_s − 1) = 2', PURPLE, 12.5, 'start')
    label(s, 530, 145, 'PM ≥ 2 asin(1/(2M_s)) = 29°', ORANGE, 12.5, 'start')
    label(s, 530, 195, 'stay out of the red', GREY, 12, 'start', 'normal')
    label(s, 530, 213, 'and both margins follow', GREY, 12, 'start', 'normal')
    s.save('sweep-ms-circle.svg', OUT)


# ================= 33-36 State space =================

SA = [[0.0, 1.0], [-64.0, -8.0]]        # the suspension: m = 250, c = 2000, k = 16000
SB = [0.0, 0.004]


def mv(M, v):
    return [sum(a * b for a, b in zip(r, v)) for r in M]


def tr(M):
    return [list(r) for r in zip(*M)]


def lin_sim(A, B, x0, u, t1, n):
    """x' = A x + B u(t) by RK4 from x0."""
    f = lambda t, x: [a + b * u(t) for a, b in zip(mv(A, x), B)]
    return rk4(f, x0, 0.0, t1, n)


def charpoly(M):
    """Characteristic polynomial of a 2x2 or 3x3 matrix, highest power first."""
    if len(M) == 2:
        return [1.0, -(M[0][0] + M[1][1]), M[0][0] * M[1][1] - M[0][1] * M[1][0]]
    t = M[0][0] + M[1][1] + M[2][2]
    m2 = sum(M[i][i] * M[j][j] - M[i][j] * M[j][i] for i, j in ((0, 1), (0, 2), (1, 2)))
    det = (M[0][0] * (M[1][1] * M[2][2] - M[1][2] * M[2][1])
           - M[0][1] * (M[1][0] * M[2][2] - M[1][2] * M[2][0])
           + M[0][2] * (M[1][0] * M[2][1] - M[1][1] * M[2][0]))
    return [1.0, -t, m2, -det]


def ss_diagram(s, x, y, L=None, with_d=True, integ='∫', x0=False):
    """The state-space loop: u -> B -> sum -> integrator -> x -> C -> sum -> y, with A fed back and D across."""
    L = dict(dict(u='u', B='B', A='A', C='C', D='D', x='x', y='y', xd='ẋ'), **(L or {}))
    label(s, x, y - 12, L['u'], RED, 14)
    arrow(s, x + 12, y, x + 58, y)
    blk(s, x + 60, y - 20, 56, 40, L['B'], BLUE)
    s1 = x + 160
    arrow(s, x + 116, y, s1 - 13, y)
    sumj(s, s1, y, left='', bottom='+', top='')
    label(s, s1 - 20, y - 8, '+', INK, 13)
    arrow(s, s1 + 12, y, s1 + 40, y)
    label(s, s1 + 26, y - 8, L['xd'], INK, 12)
    blk(s, s1 + 42, y - 20, 54, 40, integ, PURPLE, 15)
    tap = s1 + 130
    s.line(s1 + 96, y, tap, y, INK, 2)
    s.circle(tap, y, 3.5, INK)
    label(s, tap, y - 12, L['x'], PURPLE, 14)
    arrow(s, tap, y, tap + 28, y)
    blk(s, tap + 30, y - 20, 56, 40, L['C'], GREEN)
    s2 = tap + 130
    if with_d:
        arrow(s, tap + 86, y, s2 - 13, y)
        sumj(s, s2, y, left='+', bottom='', top='+')
        arrow(s, s2 + 12, y, s2 + 52, y)
        label(s, s2 + 58, y + 5, L['y'], PURPLE, 14, 'start')
    else:
        arrow(s, tap + 86, y, tap + 140, y)
        label(s, tap + 146, y + 5, L['y'], PURPLE, 14, 'start')
    yb = y + 70                                       # A, fed back underneath
    s.line(tap, y, tap, yb, INK, 2)
    ax = (s1 + tap) / 2
    arrow(s, tap, yb, ax + 30, yb)
    blk(s, ax - 28, yb - 20, 56, 40, L['A'], ORANGE)
    s.line(ax - 28, yb, s1, yb, INK, 2)
    arrow(s, s1, yb, s1, y + 13)
    if with_d:                                         # D, straight across the top
        yt = y - 70
        s.circle(x + 34, y, 3.5, INK)
        s.line(x + 34, y, x + 34, yt, INK, 2)
        dx = (x + 34 + s2) / 2
        arrow(s, x + 34, yt, dx - 30, yt)
        blk(s, dx - 28, yt - 20, 56, 40, L['D'], GREY)
        s.line(dx + 28, yt, s2, yt, INK, 2)
        arrow(s, s2, yt, s2, y - 13)
    if x0:                                             # the starting state, dropped in at the integrator
        arrow(s, s1, y - 60, s1, y - 13, RED)
        label(s, s1, y - 66, x0 if isinstance(x0, str) else 'x(0)', RED, 13)
    return dict(s1=s1, tap=tap, s2=s2)


def ss_block():
    assert charpoly(SA) == [1.0, 8.0, 64.0]
    s = Svg(780, 300, 'The state-space form as a loop. The input u is pushed through B into the state; the state x '
                      'moves by itself through A, fed back around the integrator; the sensors read the state through '
                      'C, and D carries the input straight across to the output y. For the suspension: B = [0, 0.004], '
                      'A = [0 1; -64 -8], C = [1 0], D = 0')
    ss_diagram(s, 30, 150)
    label(s, 30, 285, 'ẋ = Ax + Bu,   y = Cx + Du', INK, 14, 'start')
    notes = [('B: where the input pushes', 'suspension: [0, 0.004]ᵀ', BLUE),
             ('A: how the state moves itself', '[0 1; −64 −8]', ORANGE),
             ('C: what the sensors read', '[1 0], position', GREEN),
             ('D: input straight to output', '0 for almost every plant', GREY)]
    for i, (a, b, col) in enumerate(notes):
        label(s, 585, 70 + 52 * i, a, col, 12.5, 'start')
        label(s, 585, 88 + 52 * i, b, GREY, 12, 'start', 'normal')
    s.save('sweep-ss-block.svg', OUT)


def ss_two_parts():
    x0, F = [-0.05, 0.0], 400.0
    ts, nat = lin_sim(SA, SB, x0, lambda t: 0.0, 2.0, 2000)
    _, frc = lin_sim(SA, SB, [0.0, 0.0], lambda t: F, 2.0, 2000)
    _, tot = lin_sim(SA, SB, x0, lambda t: F, 2.0, 2000)
    assert all(close(a[0] + b[0], c[0], 1e-12) for a, b, c in zip(nat, frc, tot))
    assert close(tot[-1][0], F / 16000, 1e-4) and close(F / 16000, 0.025, 1e-15)
    cm = lambda xs: [100 * x[0] for x in xs]
    s = Svg(760, 330, 'The solution in two parts, on the suspension released from 5 cm below rest while a steady '
                      '400 N push is applied. Grey: the natural response, the starting state dying away by itself, from '
                      '-5 cm to 0. Orange: the forced response, the push acting from rest, rising to 400/16000 = 2.5 cm. '
                      'Purple: the actual motion, which is exactly their sum at every instant')
    pl = Plot(s, 70, 280, 470, 230, (0, 2), (-6, 4))
    pl.axes(xt=(0, 0.5, 1, 1.5, 2), yt=(-5, -2.5, 0, 2.5), xl='time (s)', yl='position x₁ (cm)')
    s.line(pl.X(0), pl.Y(0), pl.X(2), pl.Y(0), GREY, 1, '4 3')
    poly(pl, ts, cm(nat), GREY, 2.5, '6 4')
    poly(pl, ts, cm(frc), ORANGE)
    poly(pl, ts, cm(tot), PURPLE, 3)
    label(s, 560, 90, 'natural: e^(At) x(0)', GREY, 12.5, 'start')
    label(s, 560, 108, 'the start, dying away', GREY, 11.5, 'start', 'normal')
    label(s, 560, 145, 'forced: the integral', ORANGE, 12.5, 'start')
    label(s, 560, 163, '400 N from rest → 2.5 cm', ORANGE, 11.5, 'start', 'normal')
    label(s, 560, 200, 'actual = natural + forced', PURPLE, 12.5, 'start')
    label(s, 560, 218, 'equal at every instant', PURPLE, 11.5, 'start', 'normal')
    s.save('sweep-ss-two-parts.svg', OUT)


def eig_poles():
    p = sorted(roots(charpoly(SA)), key=lambda z: z.imag)
    assert close(p[1].real, -4, 1e-9) and close(p[1].imag, 6.928, 0.001)
    wn, zeta = abs(p[1]), -p[1].real / abs(p[1])
    assert close(wn, 8, 1e-9) and close(zeta, 0.5, 1e-9)
    wd = p[1].imag
    ts, xs = lin_sim(SA, SB, [-0.05, 0.0], lambda t: 0.0, 1.5, 1500)
    ys = [100 * x[0] for x in xs]
    ups = [ts[i] for i in range(1, len(ys)) if ys[i - 1] < 0 <= ys[i]]
    downs = [ts[i] for i in range(1, len(ys)) if ys[i - 1] > 0 >= ys[i]]
    assert close(downs[0] - ups[0], math.pi / wd, 0.002) and close(2 * math.pi / wd, 0.907, 0.001)
    env = 5 / math.sqrt(1 - zeta ** 2)
    assert all(abs(y) <= env * math.exp(-4 * t) + 1e-9 for t, y in zip(ts, ys))
    s = Svg(780, 400, 'The eigenvalues of the suspension matrix A = [0 1; -64 -8] are -4 plus or minus 6.93j, the '
                      'poles. Middle: on the s plane they sit 8 from the origin (natural frequency 8) at 60 degrees from '
                      'the negative real axis (damping ratio cos 60 = 0.5). Right: the bounce after release from 5 cm; '
                      'the real part -4 sets the dying envelope e^(-4t), the imaginary part 6.93 sets one swing every '
                      '2 pi/6.93 = 0.91 s')
    rows = [('A = [0 1; −64 −8]', INK), ('det(sI − A)', INK), ('= s² + 8s + 64', INK), ('eigenvalues = poles', INK),
            ('−4 ± 6.93j', PURPLE)]
    for i, (t, col) in enumerate(rows):
        label(s, 20, 90 + 30 * i, t, col, 13.5, 'start')
    label(s, 20, 270, 'ω_n = |pole| = 8', BLUE, 12.5, 'start')
    label(s, 20, 295, 'ζ = cos 60° = 0.5', ORANGE, 12.5, 'start')
    pl = splane(s, 230, 370, 220, 330, (-10, 2), (-9, 9), xt=(-8, -4), yt=(-6.93, 6.93))
    rr = pl.X(8) - pl.X(0)
    s.add(f'<path d="M {pl.X(0):.1f} {pl.Y(8):.1f} A {rr:.1f} {rr:.1f} 0 0 0 {pl.X(0):.1f} {pl.Y(-8):.1f}" '
          f'fill="none" stroke="{BLUE}" stroke-dasharray="4 3"/>')
    for z in p:
        s.line(pl.X(0), pl.Y(0), pl.X(z.real), pl.Y(z.imag), BLUE, 1.5)
        xmark(s, pl.X(z.real), pl.Y(z.imag), PURPLE, 7, 3)
    s.path(f'M {pl.X(-1.6):.1f} {pl.Y(0):.1f} A {pl.X(0) - pl.X(-1.6):.1f} {pl.X(0) - pl.X(-1.6):.1f} 0 0 1 '
           f'{pl.X(-0.8):.1f} {pl.Y(1.386):.1f}', ORANGE, 2)
    label(s, pl.X(-2.1), pl.Y(0.9), '60°', ORANGE, 11)
    label(s, pl.X(-2.2), pl.Y(4.6), '8', BLUE, 12)
    tp = Plot(s, 520, 260, 240, 180, (0, 1.5), (-6, 6))
    tp.axes(xt=(0, 0.5, 1, 1.5), yt=(-5, 0, 5), xl='time (s)', yl='position (cm)')
    s.line(tp.X(0), tp.Y(0), tp.X(1.5), tp.Y(0), GREY, 1)
    for sg in (1, -1):
        tp.curve(lambda t, sg=sg: sg * env * math.exp(-4 * t), ORANGE, 0, 1.5, 150, 1.5)
    poly(tp, ts, ys, PURPLE)
    label(s, tp.X(0.42), tp.Y(4.4), 'e^(−4t)', ORANGE, 11.5, 'start')
    s.line(tp.X(ups[0]), tp.Y(-4.6), tp.X(ups[0] + 2 * math.pi / wd), tp.Y(-4.6), BLUE, 1.5)
    label(s, tp.X(ups[0] + math.pi / wd), tp.Y(-5.6), '0.91 s = 2π/6.93', BLUE, 11)
    s.save('sweep-eig-poles.svg', OUT)


def ss_to_tf():
    F = 1000.0
    ts, ys = tf_step([0.004], [1, 8, 64], 2.0, 2000, u=lambda t: F)
    _, xs = lin_sim(SA, SB, [0.0, 0.0], lambda t: F, 2.0, 2000)
    assert max(abs(a - b[0]) for a, b in zip(ys, xs)) < 1e-9
    assert close(ys[-1], 0.0625, 1e-4) and close(0.004 / 64, 1 / 16000, 1e-15)
    tp, yp = peak(ts, ys)
    assert close(yp / 0.0625 - 1, 0.163, 0.002)
    s = Svg(760, 310, 'Two routes to the same answer. The matrices A, B and C give the transfer function '
                      'C(sI - A)^-1 B = 0.004/(s² + 8s + 64). Pushing the suspension with a steady 1000 N, the curve from '
                      'that transfer function and the dots simulated from the matrices agree, settling at '
                      '1000/16000 = 6.25 cm, the push over the spring stiffness')
    box(s, 20, 70, 170, 46, 'A, B, C', ORANGE, 14, 'the state equations')
    arrow(s, 105, 120, 105, 160)
    label(s, 112, 146, 'C(sI − A)⁻¹B', INK, 12, 'start')
    box(s, 20, 165, 170, 46, '0.004/(s² + 8s + 64)', BLUE, 12.5, 'the transfer function')
    label(s, 105, 245, 'DC gain 0.004/64', GREY, 12, 'middle', 'normal')
    label(s, 105, 263, '= 1/16000 m per N', GREY, 12, 'middle', 'normal')
    pl = Plot(s, 280, 260, 440, 200, (0, 2), (0, 8))
    pl.axes(xt=(0, 0.5, 1, 1.5, 2), yt=(0, 2, 4, 6.25), xl='time (s)', yl='position (cm), 1000 N push')
    s.line(pl.X(0), pl.Y(6.25), pl.X(2), pl.Y(6.25), GREY, 1, '4 3')
    poly(pl, ts, [100 * y for y in ys], BLUE)
    for i in range(0, 2001, 80):
        pl.dot(ts[i], 100 * xs[i][0], ORANGE, 3.5)
    label(s, pl.X(1.95), pl.Y(3), 'line: from the transfer function', BLUE, 11.5, 'end')
    label(s, pl.X(1.95), pl.Y(3) + 18, 'dots: simulated from the matrices', ORANGE, 11.5, 'end')
    s.save('sweep-ss-to-tf.svg', OUT)


def car_sampled():
    a, b, T = -0.05, 0.001, 5.0
    assert close(math.exp(a * 0.1), 0.99501, 1e-5) and close((math.exp(a * 0.1) - 1) / a * b, 9.98e-5, 1e-7)
    Ad = math.exp(a * T)
    Bd = (Ad - 1) / a * b
    u = lambda t: 1000.0 if t < 40 else 400.0
    ts, xs = lin_sim([[a]], [b], [0.0], lambda t: 1000.0, 40.0, 4000)    # two pieces, so the step at 40 s is exact
    t2, x2 = lin_sim([[a]], [b], xs[-1], lambda t: 400.0, 40.0, 4000)
    ts, xs = ts + [40 + t for t in t2[1:]], xs + x2[1:]
    xk = [0.0]
    for k in range(16):
        xk.append(Ad * xk[-1] + Bd * u(T * k))
    for k in range(17):
        assert close(xk[k], xs[k * 500][0], 1e-6)
    assert close(xk[8], 20 * (1 - math.exp(-2)), 1e-9)
    s = Svg(760, 340, 'The car sampled every T = 5 s (spread out so the dots show; the lesson uses 0.1 s). Top: the '
                      'push, held constant between samples, 1000 N then 400 N from 40 s. Bottom: the true speed, line, '
                      'and the discrete model x[k+1] = 0.7788 x[k] + 0.004424 u[k], dots. Every dot lands exactly on '
                      'the line: 17.29 m/s at 40 s, heading for 8 m/s after the drop')
    pu = Plot(s, 80, 100, 520, 60, (0, 80), (0, 1200))
    pu.axes(yt=(0, 1000), yl='push u (N)')
    poly(pu, [0, 40, 40, 80], [1000, 1000, 400, 400], RED)
    for k in range(16):
        s.line(pu.X(5 * k), pu.Y(0), pu.X(5 * k), pu.Y(u(5 * k)), RED, 0.8, '2 3')
    pl = Plot(s, 80, 300, 520, 160, (0, 80), (0, 22))
    pl.axes(xt=(0, 10, 20, 30, 40, 50, 60, 70, 80), yt=(0, 8, 17.29), xl='time (s)', yl='speed v (m/s)')
    poly(pl, ts, [x[0] for x in xs], BLUE)
    for k in range(17):
        pl.dot(5 * k, xk[k], ORANGE, 4.5)
    label(s, 620, 200, 'A_d = e^(−0.05·5)', ORANGE, 12, 'start')
    label(s, 620, 218, '= 0.7788', ORANGE, 12, 'start')
    label(s, 620, 245, 'B_d = 0.004424', ORANGE, 12, 'start')
    label(s, 620, 280, 'dots on the line:', INK, 11.5, 'start', 'normal')
    label(s, 620, 296, 'exact, not approximate', INK, 11.5, 'start', 'normal')
    s.save('sweep-car-sampled.svg', OUT)


def phase_chain():
    s = Svg(760, 330, 'Phase variables as a chain of three integrators. The input, scaled by b0, joins the sum; the '
                      'sum is the third derivative of y. Each integrator turns one derivative into the next state down: '
                      'x3 = y double dot, x2 = y dot, x1 = y. The states are tapped and fed back through a2, a1 and a0 '
                      'with minus signs, which is the bottom row of A')
    y = 90
    label(s, 30, y - 12, 'u', RED, 14)
    arrow(s, 38, y, 66, y)
    blk(s, 68, y - 20, 46, 40, 'b₀', BLUE)
    sx = 160
    arrow(s, 114, y, sx - 13, y)
    sumj(s, sx, y, left='+', bottom='−', top='')
    xs = [sx]
    names = ['x₃ = ÿ', 'x₂ = ẏ', 'x₁ = y']
    xi = sx + 12
    taps = []
    for i in range(3):
        arrow(s, xi, y, xi + 36, y)
        blk(s, xi + 38, y - 20, 46, 40, '∫', PURPLE, 15)
        tap = xi + 38 + 46 + 40
        s.line(xi + 84, y, tap, y, INK, 2)
        s.circle(tap, y, 3.5, INK)
        label(s, tap - 20, y - 12, names[i], PURPLE, 12.5)
        taps.append(tap)
        xi = tap
    label(s, sx + 32, y - 26, 'ẋ₃', INK, 12)
    arrow(s, xi, y, xi + 60, y)
    label(s, xi + 66, y + 5, 'y', PURPLE, 14, 'start')
    gains = ['a₂', 'a₁', 'a₀']
    for i, tap in enumerate(taps):
        yy = y + 55 + 45 * i
        s.line(tap, y, tap, yy, INK, 2)
        bx = sx + 70 + 60 * i
        arrow(s, tap, yy, bx + 46, yy)
        blk(s, bx, yy - 16, 44, 32, gains[i], ORANGE)
        s.line(bx, yy, sx, yy, INK, 2)
    s.line(sx, y + 55 + 90, sx, y + 55, INK, 2)
    arrow(s, sx, y + 55, sx, y + 13)
    label(s, 30, 290, 'ẋ₁ = x₂,  ẋ₂ = x₃,  ẋ₃ = −a₀x₁ − a₁x₂ − a₂x₃ + b₀u', INK, 14, 'start')
    label(s, 30, 315, 'each integrator turns a state\'s derivative into the state, so the chain is the top rows of A; '
                      'the taps are the bottom row', GREY, 12, 'start', 'normal')
    s.save('sweep-phase-chain.svg', OUT)


def pv_worked():
    A = [[0.0, 1.0, 0.0], [0.0, 0.0, 1.0], [-24.0, -26.0, -9.0]]
    B = [0.0, 0.0, 24.0]
    assert charpoly(A) == [1.0, 9.0, 26.0, 24.0]
    rr = sorted(z.real for z in roots(charpoly(A)))
    assert all(close(a, b, 1e-6) for a, b in zip(rr, (-4, -3, -2)))
    ts, xs = lin_sim(A, B, [0.0, 0.0, 0.0], lambda t: 1.0, 5.0, 5000)
    x1, x2, x3 = ([x[i] for x in xs] for i in range(3))
    h = ts[1] - ts[0]
    for i in range(1, 4999, 250):
        assert close((x1[i + 1] - x1[i - 1]) / (2 * h), x2[i], 1e-4)
        assert close((x2[i + 1] - x2[i - 1]) / (2 * h), x3[i], 1e-4)
    assert close(x1[-1], 1.0, 1e-3)
    t2, p2 = peak(ts, x2)
    t3, p3 = peak(ts, x3)
    assert close(p2, 0.750, 0.001) and close(t2, math.log(2), 0.002) and close(p3, 1.859, 0.002)
    s = Svg(760, 320, 'The three phase variables of 24/(s³ + 9s² + 26s + 24) after a unit step. x1 is the output, '
                      'rising smoothly to 1 (the poles are -2, -3 and -4, all real, so no overshoot). x2 is its slope, '
                      'peaking at 0.75; x3 is the slope of x2, peaking at 1.86 then going negative as the rise slows. Each '
                      'state is the derivative of the one before')
    pl = Plot(s, 70, 270, 500, 210, (0, 5), (-1, 3))
    pl.axes(xt=(0, 1, 2, 3, 4, 5), yt=(-1, 0, 1, 2, 3), xl='time (s)', yl='state, unit step in')
    s.line(pl.X(0), pl.Y(0), pl.X(5), pl.Y(0), GREY, 1)
    s.line(pl.X(0), pl.Y(1), pl.X(5), pl.Y(1), GREY, 1, '4 3')
    poly(pl, ts, x3, ORANGE, 2.2)
    poly(pl, ts, x2, GREEN, 2.5)
    poly(pl, ts, x1, PURPLE, 3)
    pl.dot(t3, p3, ORANGE, 4)
    label(s, pl.X(t3) + 8, pl.Y(p3) + 2, f'x₃ = ÿ, peak {p3:.2f}', ORANGE, 11.5, 'start')
    pl.dot(t2, p2, GREEN, 4)
    label(s, pl.X(t2) + 6, pl.Y(p2) - 12, f'x₂ = ẏ, peak {p2:.2f}', GREEN, 11.5, 'start')
    label(s, pl.X(4.9), pl.Y(1) - 8, 'x₁ = y → 1', PURPLE, 12, 'end')
    label(s, 595, 90, 'A bottom row:', INK, 12.5, 'start')
    label(s, 595, 110, '−24, −26, −9', ORANGE, 13, 'start')
    label(s, 595, 145, 'poles: −2, −3, −4', INK, 12.5, 'start')
    label(s, 595, 180, 'x₂ peaks where', GREY, 11.5, 'start', 'normal')
    label(s, 595, 196, 'x₁ climbs fastest;', GREY, 11.5, 'start', 'normal')
    label(s, 595, 212, 'x₃ crosses 0 there', GREY, 11.5, 'start', 'normal')
    s.save('sweep-pv-worked.svg', OUT)


def rlc_states():
    L, C, R = 1.0, 0.25, 1.0
    A = [[0.0, 1 / C], [-1 / L, -R / L]]
    B = [0.0, 1 / L]
    assert charpoly(A) == [1.0, 1.0, 4.0]
    ts, xs = lin_sim(A, B, [0.0, 0.0], lambda t: 1.0, 14.0, 2800)
    vc, i = [x[0] for x in xs], [x[1] for x in xs]
    _, ref = tf_step([4.0], [1.0, 1.0, 4.0], 14.0, 2800)
    assert max(abs(a - b) for a, b in zip(vc, ref)) < 1e-9
    tv, pv = peak(ts, vc)
    ti, pi_ = peak(ts, i)
    assert close(pv, 1.444, 0.002) and close(tv, 1.62, 0.01)
    assert close(pi_, 0.356, 0.001) and close(ti, 0.68, 0.01) and abs(i[-1]) < 0.01
    s = Svg(760, 300, 'The series RLC circuit of lesson 04 (R = 1 ohm, L = 1 H, C = 0.25 F) with its two energy '
                      'stores as states: x1 = the capacitor voltage, x2 = the current. A 1 V step: the current surges '
                      'to 0.36 A at 0.68 s and rings down to 0 as the capacitor fills; the capacitor voltage overshoots to '
                      '1.44 V at 1.62 s and settles at 1 V')
    x0, x1, yT, yB = 50, 300, 80, 230
    source(s, x0, yT, yB, '', RED)
    label(s, x0 + 22, 160, 'v', RED, 14, 'start')
    resistor(s, x0, yT, 140, yT, ORANGE)
    inductor(s, 140, yT, 230, yT, BLUE)
    wire(s, 230, yT, x1, yT)
    capacitor(s, x1, yT, x1, yB, GREEN)
    wire(s, x0, yB, x1, yB)
    label(s, 95, yT - 16, 'R = 1 Ω', ORANGE)
    label(s, 185, yT - 16, 'L = 1 H', BLUE)
    label(s, x1 - 16, 150, 'C = 0.25 F', GREEN, 13, 'end')
    label(s, x1 + 16, 165, 'x₁ = v_C', PURPLE, 13, 'start')
    arrow(s, 240, yT + 18, 285, yT + 18, ORANGE, 1.8)
    label(s, 262, yT + 36, 'x₂ = i', ORANGE, 13)
    label(s, 175, 262, 'ẋ₁ = 4x₂,  ẋ₂ = v − x₁ − x₂', INK, 13.5)
    pl = Plot(s, 420, 250, 310, 190, (0, 14), (-0.4, 1.6))
    pl.axes(xt=(0, 2, 4, 6, 8, 10, 12, 14), yt=(0, 0.5, 1, 1.5), xl='time (s)', yl='1 V step in')
    s.line(pl.X(0), pl.Y(0), pl.X(14), pl.Y(0), GREY, 1)
    s.line(pl.X(0), pl.Y(1), pl.X(14), pl.Y(1), GREY, 1, '4 3')
    poly(pl, ts, i, ORANGE)
    poly(pl, ts, vc, PURPLE)
    pl.dot(tv, pv, PURPLE, 4)
    label(s, pl.X(tv) + 8, pl.Y(pv) - 2, 'v_C 1.44 V at 1.62 s', PURPLE, 11, 'start')
    pl.dot(ti, pi_, ORANGE, 4)
    label(s, pl.X(2.2), pl.Y(0.42), 'i 0.36 A at 0.68 s', ORANGE, 11, 'start')
    s.save('sweep-rlc-states.svg', OUT)


SA2 = [[0.0, 1.0], [-2.0, -3.0]]          # lesson 36's matrix, eigenvalues -1 and -2


def phi(t):
    e1, e2 = math.exp(-t), math.exp(-2 * t)
    return [[2 * e1 - e2, e1 - e2], [-2 * e1 + 2 * e2, -e1 + 2 * e2]]


def s_block():
    s = Svg(760, 300, 'The state equation in the s domain. Around the integrator 1/s: X = (1/s)(AX + BU + x(0)). '
                      'The starting state x(0) enters at the same sum as the input, a sudden kick into the integrator. '
                      'Solving the loop gives X = (sI - A)^-1 x(0) + (sI - A)^-1 B U: the same resolvent (sI - A)^-1 '
                      'acts on both, the zero-input part and the zero-state part')
    ss_diagram(s, 30, 120, L=dict(u='U(s)', x='X(s)', y='Y(s)', xd='sX'), with_d=False, integ='1/s', x0=True)
    label(s, 590, 70, 'around the loop:', INK, 12.5, 'start')
    label(s, 590, 92, 'sX = AX + BU + x(0)', INK, 12.5, 'start')
    label(s, 590, 135, 'so', GREY, 12, 'start', 'normal')
    label(s, 590, 158, '(sI − A)⁻¹ x(0)', RED, 13, 'start')
    label(s, 590, 176, 'zero-input', RED, 11.5, 'start', 'normal')
    label(s, 590, 205, '+ (sI − A)⁻¹ BU(s)', BLUE, 13, 'start')
    label(s, 590, 223, 'zero-state', BLUE, 11.5, 'start', 'normal')
    label(s, 30, 270, 'One loop, two sources: the start and the input go through the same (sI − A)⁻¹', GREY, 12.5,
          'start', 'normal')
    s.save('sweep-s-block.svg', OUT)


def phi_entries():
    assert phi(0) == [[1.0, 0.0], [0.0, 1.0]]
    cols = []
    for x0 in ([1.0, 0.0], [0.0, 1.0]):
        ts, xs = lin_sim(SA2, [0.0, 0.0], x0, lambda t: 0.0, 5.0, 1000)
        cols.append(xs)
    for k in range(0, 1001, 50):
        P = phi(ts[k])
        for j in range(2):
            for i in range(2):
                assert close(cols[j][k][i], P[i][j], 1e-8)
    s = Svg(780, 420, 'The four entries of the state transition matrix for A = [0 1; -2 -3], each a mix of e^-t and '
                      'e^-2t. At t = 0 they read 1, 0, 0, 1: the identity. The dots are the state simulated from '
                      'x(0) = [1, 0] (left column) and [0, 1] (right column): each column of Phi(t) is what one unit '
                      'start becomes')
    names = [['φ₁₁ = 2e⁻ᵗ − e⁻²ᵗ', 'φ₁₂ = e⁻ᵗ − e⁻²ᵗ'], ['φ₂₁ = −2e⁻ᵗ + 2e⁻²ᵗ', 'φ₂₂ = −e⁻ᵗ + 2e⁻²ᵗ']]
    for i in range(2):
        for j in range(2):
            pl = Plot(s, 70 + 370 * j, 190 + 185 * i, 300, 120, (0, 5), (-0.6, 1.1))
            pl.axes(xt=(0, 1, 2, 3, 4, 5) if i else (), yt=(-0.5, 0, 0.5, 1))
            s.line(pl.X(0), pl.Y(0), pl.X(5), pl.Y(0), GREY, 1)
            col = PURPLE if i == j else BLUE
            pl.curve(lambda t, i=i, j=j: phi(t)[i][j], col, 0, 5, 200)
            for k in range(0, 1001, 50):
                pl.dot(ts[k], cols[j][k][i], ORANGE, 2.8)
            pl.dot(0, phi(0)[i][j], RED, 5)
            label(s, pl.X(5), pl.Y(1.1) + 2, names[i][j], col, 12.5, 'end')
    label(s, 390, 410, 'time (s).  Line: Φ(t) from Laplace.  Dots: simulated.  Red: Φ(0) = I', INK, 12)
    s.save('sweep-phi-entries.svg', OUT)


def full_response():
    zi = lambda t: 2 * math.exp(-t) - math.exp(-2 * t)
    zs = lambda t: 0.5 - math.exp(-t) + 0.5 * math.exp(-2 * t)
    tot = lambda t: 0.5 + math.exp(-t) - 0.5 * math.exp(-2 * t)
    ts, xs = lin_sim(SA2, [0.0, 1.0], [1.0, 0.0], lambda t: 1.0, 6.0, 1200)
    for t, x in zip(ts, xs):
        assert close(zi(t) + zs(t), tot(t), 1e-12) and close(x[0], tot(t), 1e-8)
        assert close(x[1], -math.exp(-t) + math.exp(-2 * t), 1e-8)
    assert tot(0) == 1.0 and close(tot(6), 0.5, 0.003)
    s = Svg(760, 320, 'The full response of x1 for A = [0 1; -2 -3], B = [0, 1], x(0) = [1, 0] and a unit step. '
                      'Grey dashed: the zero-input part 2e^-t - e^-2t, the start dying away from 1. Orange: the '
                      'zero-state part, the step acting from rest, rising to 1/2. Purple: their sum, starting at 1 and '
                      'settling at 1/2. The dots are a simulation, on the line')
    pl = Plot(s, 70, 270, 480, 210, (0, 6), (0, 1.1))
    pl.axes(xt=(0, 1, 2, 3, 4, 5, 6), yt=(0, 0.5, 1), xl='time (s)', yl='x₁')
    s.line(pl.X(0), pl.Y(0.5), pl.X(6), pl.Y(0.5), GREY, 1, '4 3')
    ts2 = [6 * k / 300 for k in range(301)]
    poly(pl, ts2, [zi(t) for t in ts2], GREY, 2.5, '6 4')
    poly(pl, ts2, [zs(t) for t in ts2], ORANGE)
    poly(pl, ts2, [tot(t) for t in ts2], PURPLE, 3)
    for k in range(0, 1201, 60):
        pl.dot(ts[k], xs[k][0], INK, 3)
    label(s, 575, 85, 'zero-input', GREY, 12.5, 'start')
    label(s, 575, 103, '2e⁻ᵗ − e⁻²ᵗ', GREY, 12, 'start', 'normal')
    label(s, 575, 140, 'zero-state', ORANGE, 12.5, 'start')
    label(s, 575, 158, '½ − e⁻ᵗ + ½e⁻²ᵗ', ORANGE, 12, 'start', 'normal')
    label(s, 575, 195, 'total', PURPLE, 12.5, 'start')
    label(s, 575, 213, '½ + e⁻ᵗ − ½e⁻²ᵗ', PURPLE, 12, 'start', 'normal')
    label(s, 575, 245, 'starts at 1, settles at ½', INK, 11.5, 'start', 'normal')
    s.save('sweep-full-response.svg', OUT)


def modes_plane():
    st = lambda x0, t: mv(phi(t), x0)
    for t in (0.5, 1, 3):
        a = st([1.0, -1.0], t)
        b = st([-0.5, 1.0], t)
        assert close(a[1] / a[0], -1, 1e-9) and close(a[0], math.exp(-t), 1e-9)
        assert close(b[1] / b[0], -2, 1e-9) and close(b[0], -0.5 * math.exp(-2 * t), 1e-9)
    late = st([1.0, 0.0], 5)
    assert close(late[1] / late[0], -1, 0.01)
    P = [[1.0, 1.0], [-1.0, -2.0]]
    Pinv = [[2.0, 1.0], [-1.0, -1.0]]
    AP = [[sum(SA2[i][k] * P[k][j] for k in range(2)) for j in range(2)] for i in range(2)]
    Lam = [[sum(Pinv[i][k] * AP[k][j] for k in range(2)) for j in range(2)] for i in range(2)]
    assert Lam == [[-1.0, 0.0], [0.0, -2.0]]
    s = Svg(780, 400, 'The state plane of A = [0 1; -2 -3]. Blue line: the eigenvector [1, -1], eigenvalue -1, the '
                      'slow mode. Orange line: the eigenvector [1, -2], eigenvalue -2, the fast mode. A start on either '
                      'line stays on it and slides straight in. Every other start curves: its fast part dies first, so it '
                      'comes into the origin along the slow blue line')
    pl = Plot(s, 60, 370, 420, 330, (-1.3, 1.3), (-2.3, 2.3))
    s.line(pl.X(-1.3), pl.Y(0), pl.X(1.3), pl.Y(0), INK, 1.2)
    s.line(pl.X(0), pl.Y(-2.3), pl.X(0), pl.Y(2.3), INK, 1.2)
    label(s, pl.X(1.3), pl.Y(0) - 8, 'x₁', GREY, 12, 'end')
    label(s, pl.X(0) + 8, pl.Y(2.3) + 12, 'x₂', GREY, 12, 'start')
    s.line(pl.X(-1.3), pl.Y(1.3), pl.X(1.3), pl.Y(-1.3), BLUE, 2, '7 4')
    s.line(pl.X(-1.15), pl.Y(2.3), pl.X(1.15), pl.Y(-2.3), ORANGE, 2, '7 4')
    starts = [([1.0, 0.0], PURPLE), ([-1.0, 0.0], PURPLE), ([0.0, 2.0], PURPLE), ([0.0, -2.0], PURPLE),
              ([0.9, 1.2], PURPLE), ([-0.9, -1.2], PURPLE), ([1.0, -1.0], BLUE), ([-1.0, 1.0], BLUE),
              ([-1.0, 2.0], ORANGE), ([1.0, -2.0], ORANGE)]
    tt = [6 * k / 300 for k in range(301)]
    for x0, col in starts:
        pts = [st(x0, t) for t in tt]
        d = 'M ' + ' L '.join(f'{pl.X(p[0]):.1f} {pl.Y(p[1]):.1f}' for p in pts)
        s.path(d, col, 2.2)
        k = 12
        arrow(s, pl.X(pts[k][0]), pl.Y(pts[k][1]), pl.X(pts[k + 1][0]), pl.Y(pts[k + 1][1]), col, 2)
        pl.dot(x0[0], x0[1], col, 3.5)
    label(s, 510, 80, 'λ = −1, [1, −1]: slow', BLUE, 13, 'start')
    label(s, 510, 100, 'dies as e⁻ᵗ', BLUE, 12, 'start', 'normal')
    label(s, 510, 135, 'λ = −2, [1, −2]: fast', ORANGE, 13, 'start')
    label(s, 510, 155, 'dies as e⁻²ᵗ', ORANGE, 12, 'start', 'normal')
    label(s, 510, 195, 'on a line: stay on it', INK, 12.5, 'start')
    label(s, 510, 225, 'off the lines: the fast part', PURPLE, 12.5, 'start')
    label(s, 510, 243, 'goes first, so you arrive', PURPLE, 12.5, 'start')
    label(s, 510, 261, 'along the slow blue line', PURPLE, 12.5, 'start')
    label(s, 510, 305, 'in z = P⁻¹x the lines are', GREY, 12, 'start', 'normal')
    label(s, 510, 323, 'the axes: Φ = diag(e⁻ᵗ, e⁻²ᵗ)', GREY, 12, 'start', 'normal')
    s.save('sweep-modes-plane.svg', OUT)


# ================= 38 Controllability and observability =================

def ctrb(A, B):
    return [B, mv(A, B)]                                 # the columns B, AB (2 states)


def push_spread():
    J = 100.0                                             # a short hammer blow, 100 N s
    AB = mv(SA, SB)
    assert close(AB[0], 0.004, 1e-12) and close(AB[1], -0.032, 1e-12)
    xs0 = [J * b for b in SB]
    assert close(xs0[1], 0.4, 1e-12)
    ts, xs = lin_sim(SA, SB, xs0, lambda t: 0.0, 1.5, 3000)
    p = [100 * x[0] for x in xs]
    v = [x[1] for x in xs]
    tm, pm = peak(ts, p)
    assert close(pm, 2.73, 0.01) and close(tm, 0.151, 0.002)
    s = Svg(760, 360, 'Where a push goes, on the suspension at rest. A 100 N s blow lands on the speed only: the blue '
                      'arrow B, straight up to 0.4 m/s with no change of position. An instant later the speed has '
                      'started to move the position and is itself falling: the orange arrow AB, pointing right and '
                      'down. Between them B and AB cover both directions, so the input reaches every state. The '
                      'purple path is the motion that follows, reaching 2.73 cm')
    pl = Plot(s, 80, 320, 460, 270, (-1, 3), (-0.3, 0.5))
    s.line(pl.X(-1), pl.Y(0), pl.X(3), pl.Y(0), INK, 1.2)
    s.line(pl.X(0), pl.Y(-0.3), pl.X(0), pl.Y(0.5), INK, 1.2)
    for t in (-1, 1, 2, 3):
        s.text(pl.X(t), pl.Y(0) + 16, f'{t:g}', 10.5, GREY)
    for t in (-0.2, 0.2, 0.4):
        s.text(pl.X(0) - 7, pl.Y(t) + 4, f'{t:g}', 10.5, GREY, 'end')
    label(s, pl.X(1.5), pl.Y(0) + 34, 'position x₁ (cm)', GREY, 11.5, 'middle', 'normal')
    label(s, pl.X(0) + 8, pl.Y(0.5) + 12, 'speed x₂ (m/s)', GREY, 11.5, 'start', 'normal')
    poly(pl, p, v, PURPLE, 2.2)
    pl.dot(pm, v[ts.index(tm)], PURPLE, 4)
    label(s, pl.X(pm) + 8, pl.Y(v[ts.index(tm)]) - 10, '2.73 cm', PURPLE, 11.5, 'start')
    arrow(s, pl.X(0), pl.Y(0), pl.X(0), pl.Y(0.4), BLUE, 3)
    label(s, pl.X(0) - 10, pl.Y(0.3), 'B: push → speed', BLUE, 12.5, 'end')
    dt = 0.025
    arrow(s, pl.X(0), pl.Y(0.4), pl.X(100 * J * AB[0] * dt), pl.Y(0.4 + J * AB[1] * dt), ORANGE, 3)
    label(s, pl.X(100 * J * AB[0] * dt) + 8, pl.Y(0.4 + J * AB[1] * dt) - 6, 'AB: → position, speed falls', ORANGE,
          12.5, 'start')
    label(s, 575, 120, 'B = [0, 0.004]ᵀ', BLUE, 13, 'start')
    label(s, 575, 140, 'speed only', BLUE, 11.5, 'start', 'normal')
    label(s, 575, 175, 'AB = [0.004, −0.032]ᵀ', ORANGE, 13, 'start')
    label(s, 575, 195, 'position too', ORANGE, 11.5, 'start', 'normal')
    label(s, 575, 235, 'two different directions:', INK, 12, 'start', 'normal')
    label(s, 575, 253, 'the push reaches both states', INK, 12, 'start', 'normal')
    s.save('sweep-push-spread.svg', OUT)


def ctrb_columns():
    c1, c2 = ctrb(SA, SB)
    det = c1[0] * c2[1] - c2[0] * c1[1]
    assert close(det, -0.000016, 1e-12)
    A2, B2 = [[-1.0, 0.0], [0.0, -3.0]], [1.0, 0.0]
    d1, d2 = ctrb(A2, B2)
    assert d1 == [1.0, 0.0] and d2 == [-1.0, 0.0] and d1[0] * d2[1] - d2[0] * d1[1] == 0
    s = Svg(780, 340, 'The controllability test as a picture. Left, the suspension: the columns B = [0, 4] and '
                      'AB = [4, -32] (in thousandths) point in different directions and span a parallelogram of area '
                      '0.000016, not zero: rank 2, controllable. Right, A = diag(-1, -3) with B = [1, 0]: B and AB = [-1, 0] '
                      'lie on the same line, area zero, rank 1. The second state is never pushed')
    pa = Plot(s, 70, 300, 280, 230, (-2, 6), (-36, 8))
    s.line(pa.X(-2), pa.Y(0), pa.X(6), pa.Y(0), INK, 1.2)
    s.line(pa.X(0), pa.Y(-36), pa.X(0), pa.Y(8), INK, 1.2)
    for t in (-32, -16):
        s.text(pa.X(0) - 7, pa.Y(t) + 4, f'{t}', 10.5, GREY, 'end')
    s.text(pa.X(4), pa.Y(0) + 16, '4', 10.5, GREY)
    q = [(0, 0), (0, 4), (4, -28), (4, -32)]
    s.path('M ' + ' L '.join(f'{pa.X(a):.1f} {pa.Y(b):.1f}' for a, b in q) + ' Z', GREEN, 1)
    s.add(f'<path d="M {pa.X(0):.1f} {pa.Y(0):.1f} L {pa.X(0):.1f} {pa.Y(4):.1f} L {pa.X(4):.1f} {pa.Y(-28):.1f} '
          f'L {pa.X(4):.1f} {pa.Y(-32):.1f} Z" fill="{GREEN}" fill-opacity="0.15" stroke="none"/>')
    arrow(s, pa.X(0), pa.Y(0), pa.X(0), pa.Y(4), BLUE, 3)
    arrow(s, pa.X(0), pa.Y(0), pa.X(4), pa.Y(-32), ORANGE, 3)
    label(s, pa.X(0) - 8, pa.Y(4) - 2, 'B', BLUE, 13, 'end')
    label(s, pa.X(4) + 8, pa.Y(-32) + 4, 'AB', ORANGE, 13, 'start')
    label(s, pa.X(2.6), pa.Y(-10), 'area = |det| = 16', GREEN, 12, 'start')
    label(s, 210, 50, 'suspension: area ≠ 0, rank 2', GREEN, 13)
    label(s, 210, 330, 'units: thousandths', GREY, 11, 'middle', 'normal')
    pb = Plot(s, 450, 300, 280, 230, (-2, 2), (-2, 2))
    s.line(pb.X(-2), pb.Y(0), pb.X(2), pb.Y(0), INK, 1.2)
    s.line(pb.X(0), pb.Y(-2), pb.X(0), pb.Y(2), INK, 1.2)
    label(s, pb.X(2), pb.Y(0) - 8, 'x₁', GREY, 12, 'end')
    label(s, pb.X(0) + 8, pb.Y(2) + 12, 'x₂', GREY, 12, 'start')
    arrow(s, pb.X(0), pb.Y(0), pb.X(1), pb.Y(0), BLUE, 3)
    arrow(s, pb.X(0), pb.Y(0), pb.X(-1), pb.Y(0), ORANGE, 3)
    label(s, pb.X(1), pb.Y(0) - 10, 'B', BLUE, 13)
    label(s, pb.X(-1), pb.Y(0) - 10, 'AB', ORANGE, 13)
    s.line(pb.X(0), pb.Y(0.3), pb.X(0), pb.Y(1.7), RED, 2, '5 4')
    label(s, pb.X(0) + 10, pb.Y(1.2), 'x₂: never reached', RED, 12, 'start')
    label(s, 590, 50, 'diag(−1, −3), B = [1, 0]: one line, rank 1', RED, 13)
    s.save('sweep-ctrb-columns.svg', OUT)


def observe_pos():
    C = [1.0, 0.0]
    CA = [sum(C[k] * SA[k][j] for k in range(2)) for j in range(2)]
    assert CA == [0.0, 1.0]
    ts, xa = lin_sim(SA, SB, [-0.05, 0.0], lambda t: 0.0, 1.5, 1500)
    _, xb = lin_sim(SA, SB, [-0.05, 0.3], lambda t: 0.0, 1.5, 1500)
    ya, yb = [100 * x[0] for x in xa], [100 * x[0] for x in xb]
    assert ya[0] == yb[0] == -5.0
    k = ts.index(min(ts, key=lambda t: abs(t - 0.1)))
    assert close(yb[k] - ya[k], 1.85, 0.01)
    s = Svg(760, 320, 'The suspension seen through a position sensor only, C = [1 0]. Two starts with the same position, '
                      '-5 cm, but different speeds, 0 and 0.3 m/s. At t = 0 the sensor reads the same, but the readings '
                      'part at once (1.85 cm apart by 0.1 s), because speed shows up as the slope of the position: the row '
                      'CA = [0 1]. The observability matrix [C; CA] is the identity, rank 2: nothing is hidden')
    pl = Plot(s, 70, 270, 470, 210, (0, 1.5), (-6, 3))
    pl.axes(xt=(0, 0.5, 1, 1.5), yt=(-5, -2.5, 0, 2.5), xl='time (s)', yl='sensor reading y = x₁ (cm)')
    s.line(pl.X(0), pl.Y(0), pl.X(1.5), pl.Y(0), GREY, 1, '4 3')
    poly(pl, ts, ya, PURPLE)
    poly(pl, ts, yb, ORANGE)
    pl.dot(0, -5, INK, 5)
    label(s, pl.X(0) + 10, pl.Y(-5) + 16, 'same reading at t = 0', INK, 11.5, 'start')
    label(s, pl.X(0.3), pl.Y(1.6), 'start speed 0.3 m/s', ORANGE, 12, 'start')
    label(s, pl.X(0.55), pl.Y(-1.6), 'start speed 0', PURPLE, 12, 'start')
    label(s, 565, 100, 'C = [1 0]: position', GREEN, 12.5, 'start')
    label(s, 565, 125, 'CA = [0 1]: its slope,', GREEN, 12.5, 'start')
    label(s, 565, 143, 'which is the speed', GREEN, 12.5, 'start')
    label(s, 565, 180, '𝒪 = [C; CA] = I', INK, 13, 'start')
    label(s, 565, 200, 'rank 2: observable', INK, 12, 'start', 'normal')
    s.save('sweep-observe-pos.svg', OUT)


def car_unobservable():
    A, B = [[0.0, 1.0], [0.0, -0.05]], [0.0, 0.001]
    C = [0.0, 1.0]
    CA = [sum(C[k] * A[k][j] for k in range(2)) for j in range(2)]
    assert CA == [0.0, -0.05]                            # first column of [C; CA] all zero: rank 1
    u = lambda t: 1500.0 if t < 100 else 1000.0
    ts, xa = lin_sim(A, B, [0.0, 20.0], u, 200.0, 4000)
    _, xb = lin_sim(A, B, [10000.0, 20.0], u, 200.0, 4000)
    assert all(a[1] == b[1] for a, b in zip(xa, xb))
    assert all(close(b[0] - a[0], 10000, 1e-6) for a, b in zip(xa, xb))
    vmax = max(x[1] for x in xa)
    assert close(vmax, 20 + 10 * (1 - math.exp(-5)), 1e-3)
    s = Svg(760, 320, 'Two cars with only a speedometer. Car A starts at 0, car B 10 km further down the road, both at '
                      '20 m/s, with the same pushes: 1500 N for 100 s, then 1000 N. Left: their speeds are identical at '
                      'every instant, one line on top of the other. Right: their positions stay exactly 10 km apart for '
                      'ever. The speedometer cannot tell them apart: position is unobservable')
    pv = Plot(s, 60, 260, 290, 190, (0, 200), (0, 35))
    pv.axes(xt=(0, 100, 200), yt=(0, 20, 30), xl='time (s)', yl='speedometer (m/s)')
    poly(pv, ts, [x[1] for x in xa], BLUE, 5)
    poly(pv, ts, [x[1] for x in xb], ORANGE, 2, '6 4')
    label(s, pv.X(100), pv.Y(32), 'A and B: the same line', INK, 12)
    pp = Plot(s, 430, 260, 290, 190, (0, 200), (0, 18))
    pp.axes(xt=(0, 100, 200), yt=(0, 5, 10, 15), xl='time (s)', yl='position (km), hidden')
    poly(pp, ts, [x[0] / 1000 for x in xa], BLUE)
    poly(pp, ts, [x[0] / 1000 for x in xb], ORANGE)
    label(s, pp.X(150), pp.Y(xa[3000][0] / 1000) + 18, 'car A', BLUE, 12)
    label(s, pp.X(150), pp.Y(xb[3000][0] / 1000) - 10, 'car B', ORANGE, 12)
    arrow(s, pp.X(60), pp.Y(xa[1200][0] / 1000), pp.X(60), pp.Y(xb[1200][0] / 1000), RED, 1.6)
    label(s, pp.X(60) + 6, pp.Y((xa[1200][0] + 5000) / 1000), '10 km, always', RED, 11.5, 'start')
    s.save('sweep-car-unobservable.svg', OUT)


def duality():
    c1, c2 = ctrb(SA, SB)
    At, Bt = tr(SA), SB                                   # the dual reads with B transposed as its C
    O = [Bt, [sum(Bt[k] * At[k][j] for k in range(2)) for j in range(2)]]
    Cm = tr([c1, c2])                                     # controllability matrix, columns B, AB
    assert O == tr(Cm)
    s = Svg(780, 420, 'Duality as two diagrams. Top: the system, input through B, state moved by A, read through C. '
                      'Bottom: its dual, the same loop with every block transposed and B and C swapped: input through '
                      'C transposed, state moved by A transposed, read through B transposed. The controllability matrix '
                      'of the top is the transpose of the observability matrix of the bottom, so one test does both')
    label(s, 30, 30, 'the system (A, B, C): ask "controllable?"', INK, 13, 'start')
    ss_diagram(s, 30, 100, with_d=False)
    label(s, 30, 230, 'its dual (Aᵀ, Cᵀ, Bᵀ): ask "observable?"', INK, 13, 'start')
    ss_diagram(s, 30, 300, L=dict(B='Cᵀ', A='Aᵀ', C='Bᵀ'), with_d=False)
    label(s, 590, 90, 'suspension:', INK, 12.5, 'start')
    label(s, 590, 112, '𝒞 = [B, AB]', BLUE, 12.5, 'start')
    label(s, 590, 132, '= [0 0.004; 0.004 −0.032]', BLUE, 12, 'start', 'normal')
    label(s, 590, 290, 'dual:', INK, 12.5, 'start')
    label(s, 590, 312, '𝒪 = [Bᵀ; BᵀAᵀ] = 𝒞ᵀ', GREEN, 12.5, 'start')
    label(s, 590, 332, 'same rank, same answer', GREEN, 12, 'start', 'normal')
    s.save('sweep-duality.svg', OUT)


# ================= 39 Pole placement =================

def state_feedback():
    K = [16000.0, 2000.0]
    Acl = [[SA[i][j] - SB[i] * K[j] for j in range(2)] for i in range(2)]
    assert charpoly(Acl) == [1.0, 16.0, 128.0]
    s = Svg(760, 330, 'State feedback. The plant is the state-space loop: u through B, the state moved by A. Every '
                      'state is now tapped and fed back through the gain K, with a minus sign, to make the input: '
                      'u = -Kx. Around the whole loop ẋ = Ax - BKx = (A - BK)x, so the closed-loop poles are the '
                      'eigenvalues of A - BK, and K picks them')
    y = 110
    ss_diagram(s, 30, y, L=dict(u=''), with_d=False)
    yk = y + 150
    tap = 30 + 160 + 130
    s.line(tap, y + 70, tap, yk, INK, 2)
    s.circle(tap, y + 70, 3.5, INK)
    arrow(s, tap, yk, 220, yk)
    blk(s, 140, yk - 20, 80, 40, '−K', RED, 15)
    s.line(140, yk, 42, yk, INK, 2)
    arrow(s, 42, yk, 42, y + 4)
    s.circle(42, y, 3.5, INK)
    label(s, 30, y - 12, 'u', RED, 14)
    label(s, 52, yk - 30, 'u = −Kx', RED, 13, 'start')
    label(s, 590, 100, 'ẋ = Ax + Bu', INK, 13, 'start')
    label(s, 590, 125, '   = Ax − BKx', INK, 13, 'start')
    label(s, 590, 150, '   = (A − BK)x', PURPLE, 13.5, 'start')
    label(s, 590, 195, 'closed-loop poles', INK, 12, 'start', 'normal')
    label(s, 590, 213, '= eigenvalues of A − BK', INK, 12, 'start', 'normal')
    label(s, 590, 245, 'one gain per state:', GREY, 12, 'start', 'normal')
    label(s, 590, 263, 'K = [k₁ k₂ …]', GREY, 12, 'start', 'normal')
    s.save('sweep-state-feedback.svg', OUT)


def poles_move():
    p0 = sorted(roots([1, 8, 64]), key=lambda z: z.imag)[1]
    p1 = sorted(roots([1, 16, 128]), key=lambda z: z.imag)[1]
    assert close(p0.real, -4, 1e-9) and close(p0.imag, 6.928, 0.001)
    assert close(p1.real, -8, 1e-9) and close(p1.imag, 8, 1e-9)
    z1 = -p1.real / abs(p1)
    assert close(z1, 0.7071, 1e-4) and close(4 / 8, 0.5, 1e-12)
    assert close(math.exp(-math.pi * z1 / math.sqrt(1 - z1 ** 2)), 0.0432, 0.0001)
    assert close(abs(p0), 8, 1e-9)
    s = Svg(780, 440, 'Where the suspension poles go. Grey crosses: the passive poles -4 plus or minus 6.93j, '
                      'damping 0.5, 16 percent overshoot, on the dashed circle of radius 8. Green dots: the target, '
                      '-8 plus or minus 8j, on the 45 degree lines (damping 0.707, 4.3 percent overshoot) and on the '
                      'line Re s = -8 (settling in 4/8 = 0.5 s). Target polynomial: (s + 8)² + 64 = s² + 16s + 128')
    pl = splane(s, 60, 410, 260, 400, (-11, 2), (-10, 10), xt=(-8, -4), yt=(-8, -6.93, 6.93, 8))
    rr = pl.X(8) - pl.X(0)
    s.add(f'<path d="M {pl.X(0):.1f} {pl.Y(8):.1f} A {rr:.1f} {rr:.1f} 0 0 0 {pl.X(0):.1f} {pl.Y(-8):.1f}" '
          f'fill="none" stroke="{GREY}" stroke-dasharray="4 3"/>')
    for sg in (1, -1):
        s.line(pl.X(0), pl.Y(0), pl.X(-10), pl.Y(10 * sg), GREEN, 1.4, '6 4')
    s.line(pl.X(-8), pl.Y(-10), pl.X(-8), pl.Y(10), BLUE, 1.4, '6 4')
    for sg in (1, -1):
        xmark(s, pl.X(p0.real), pl.Y(sg * p0.imag), GREY, 7, 3)
        s.circle(pl.X(p1.real), pl.Y(sg * p1.imag), 7, GREEN)
        arrow(s, pl.X(p0.real - 0.4), pl.Y(sg * (p0.imag + 0.15)), pl.X(p1.real + 0.5), pl.Y(sg * (p1.imag - 0.1)),
              PURPLE, 2)
    label(s, pl.X(-5.2), pl.Y(-2.2), '45° lines: ζ = 0.707', GREEN, 11)
    label(s, pl.X(-8) + 6, pl.Y(-9.4), 'Re s = −8', BLUE, 11, 'start')
    label(s, 380, 90, 'passive', GREY, 13.5, 'start')
    label(s, 380, 112, '−4 ± 6.93j: ζ = 0.5, 16% over, about 1 s', GREY, 12.5, 'start', 'normal')
    label(s, 380, 160, 'target', GREEN, 13.5, 'start')
    label(s, 380, 182, '−8 ± 8j: ζ = 0.707, 4.3% over', GREEN, 12.5, 'start', 'normal')
    label(s, 380, 200, 'settles in 4/8 = 0.5 s', GREEN, 12.5, 'start', 'normal')
    label(s, 380, 250, '(s + 8)² + 64 = s² + 16s + 128', INK, 13.5, 'start')
    label(s, 380, 290, 'match it to det(sI − A + BK)', INK, 12.5, 'start', 'normal')
    label(s, 380, 308, '= s² + (8 + 0.004k₂)s + (64 + 0.004k₁)', INK, 12.5, 'start', 'normal')
    s.save('sweep-poles-move.svg', OUT)


def integral_action():
    d = -800.0                                            # passengers' weight arrives at t = 0.2 s
    load = lambda t: d if t >= 0.2 else 0.0
    K = [16000.0, 2000.0]
    Ka, kI = [48000.0, 4000.0], 256000.0                  # u = -48000 x1 - 4000 x2 + 256000 xI
    Aaug = [[0.0, 1.0, 0.0], [-64 - 0.004 * Ka[0], -8 - 0.004 * Ka[1], 0.004 * kI], [-1.0, 0.0, 0.0]]
    assert charpoly(Aaug) == [1.0, 24.0, 256.0, 1024.0]
    assert polymul([1, 16, 128], [1, 8]) == [1, 24, 256, 1024]

    def plain(t, x):
        u = -K[0] * x[0] - K[1] * x[1]
        return [x[1], -64 * x[0] - 8 * x[1] + 0.004 * (u + load(t))]

    def integ(t, x):
        u = -Ka[0] * x[0] - Ka[1] * x[1] + kI * x[2]
        return [x[1], -64 * x[0] - 8 * x[1] + 0.004 * (u + load(t)), 0.0 - x[0]]
    ts, xp = rk4(plain, [0.0, 0.0], 0.0, 2.0, 4000)
    _, xi = rk4(integ, [0.0, 0.0, 0.0], 0.0, 2.0, 4000)
    yp, yi = [100 * x[0] for x in xp], [100 * x[0] for x in xi]
    assert close(yp[-1], -2.5, 0.01) and abs(yi[-1]) < 0.01
    k = min(range(len(yi)), key=lambda i: yi[i])
    assert close(yi[k], -1.02, 0.02)
    s = Svg(760, 320, 'Integral action on the active suspension. At 0.2 s an 800 N load lands on the body. Orange: '
                      'state feedback alone, K = [16000 2000], sags and stays 2.5 cm low, 800/32000. Purple: with an '
                      'integrator added and three poles placed at -8 plus or minus 8j and -8, the body dips only 1.0 cm '
                      'and is pushed back to exactly 0')
    pl = Plot(s, 70, 270, 480, 210, (0, 2), (-3.2, 0.6))
    pl.axes(xt=(0, 0.5, 1, 1.5, 2), yt=(-3, -2.5, -2, -1, 0), xl='time (s)', yl='body position (cm)')
    s.line(pl.X(0), pl.Y(0), pl.X(2), pl.Y(0), GREY, 1, '4 3')
    s.line(pl.X(0.2), pl.Y(-3.2), pl.X(0.2), pl.Y(0.6), RED, 1, '3 3')
    label(s, pl.X(0.2) + 4, pl.Y(0.4), 'load on', RED, 11, 'start')
    poly(pl, ts, yp, ORANGE)
    poly(pl, ts, yi, PURPLE, 3)
    label(s, pl.X(1.95), pl.Y(-2.5) - 8, 'state feedback: 2.5 cm low for ever', ORANGE, 12, 'end')
    pl.dot(ts[k], yi[k], PURPLE, 4)
    label(s, pl.X(ts[k]) + 8, pl.Y(yi[k]) + 16, f'{yi[k]:.1f} cm, then back to 0'.replace('-', '−'), PURPLE, 12, 'start')
    label(s, 570, 95, 'with an integrator:', PURPLE, 12.5, 'start')
    label(s, 570, 115, 'ẋ_I = r − y', PURPLE, 12.5, 'start')
    label(s, 570, 145, 'u = −48000x₁ − 4000x₂', INK, 12, 'start', 'normal')
    label(s, 570, 163, '     + 256000x_I', INK, 12, 'start', 'normal')
    label(s, 570, 195, 'poles −8 ± 8j and −8:', INK, 12, 'start', 'normal')
    label(s, 570, 213, 's³ + 24s² + 256s + 1024', INK, 12, 'start', 'normal')
    s.save('sweep-integral-action.svg', OUT)


# ================= 41 Kalman filter =================

def kf_noise_model():
    import random
    rng = random.Random(4)
    n, q, r = 60, 0.2, 1.0                                # standard deviations of w and v
    x, xs, ys, ws, vs = 20.0, [], [], [], []
    for _ in range(n):
        xs.append(x)
        v = rng.gauss(0, r)
        vs.append(v)
        ys.append(x + v)
        w = rng.gauss(0, q)
        ws.append(w)
        x += w
    sd = lambda a: math.sqrt(sum((t - sum(a) / len(a)) ** 2 for t in a) / (len(a) - 1))
    assert 0.15 < sd(ws) < 0.25 and 0.8 < sd(vs) < 1.2
    drift = xs[-1] - 20
    assert close(drift, round(drift, 2), 0.006)
    s = Svg(760, 320, 'The two noises in the Kalman filter model, simulated. The model says the speed stays at 20 m/s '
                      '(grey dashed). The true speed (purple) wanders away from it a little every step: that is process '
                      f'noise w, size 0.2 per step, and here it has drifted {drift:+.2f} by step 60. The GPS readings '
                      '(orange dots) scatter about 1 m/s either side of the truth: that is measurement noise v')
    pl = Plot(s, 70, 270, 500, 210, (0, 60), (16, 24))
    pl.axes(xt=(0, 20, 40, 60), yt=(16, 18, 20, 22, 24), xl='step k', yl='speed (m/s)')
    s.line(pl.X(0), pl.Y(20), pl.X(60), pl.Y(20), GREY, 2, '6 4')
    for k, y in enumerate(ys):
        pl.dot(k, y, ORANGE, 3)
    poly(pl, list(range(n)), xs, PURPLE, 3)
    label(s, 590, 90, 'model: stays at 20', GREY, 12.5, 'start')
    label(s, 590, 130, 'truth drifts from it:', PURPLE, 12.5, 'start')
    label(s, 590, 148, 'process noise w, Q', PURPLE, 12.5, 'start')
    label(s, 590, 166, 'about 0.2 per step', PURPLE, 11.5, 'start', 'normal')
    label(s, 590, 206, 'readings scatter:', ORANGE, 12.5, 'start')
    label(s, 590, 224, 'measurement noise v, R', ORANGE, 12.5, 'start')
    label(s, 590, 242, 'about 1 m/s', ORANGE, 11.5, 'start', 'normal')
    s.save('sweep-kf-noise-model.svg', OUT)


def kf_sawtooth():
    Q, R, P = 0.5, 1.0, 4.0
    pts, Ks = [(0, P)], []
    for k in range(1, 9):
        Pm = P + Q
        K = Pm / (Pm + R)
        P = (1 - K) * Pm
        pts += [(k, Pm), (k, P)]
        Ks.append(K)
    assert close(pts[1][1], 4.5, 1e-12) and close(Ks[0], 0.818, 0.001) and close(pts[2][1], 0.818, 0.001)
    Pm_ss = (Q + math.sqrt(Q * Q + 4 * Q * R)) / 2
    assert Pm_ss == 1.0 and close(pts[-2][1], 1.0, 0.002) and close(pts[-1][1], 0.5, 0.002) and close(Ks[-1], 0.5, 0.002)
    s = Svg(760, 320, 'The error variance P of a one-state Kalman filter with Q = 0.5 and R = 1, starting unsure at '
                      'P = 4. Each step, predicting adds Q (orange, up) and measuring cuts P by the factor 1 - K (green, '
                      'down). The first measurement cuts 4.5 to 0.82 with a gain of 0.82. Within a few steps the saw '
                      'settles: up to 1, down to 0.5, with a steady gain of 0.5')
    pl = Plot(s, 70, 270, 500, 210, (0, 8), (0, 5))
    pl.axes(xt=range(9), yt=(0, 0.5, 1, 2, 3, 4, 5), xl='step k', yl='variance P')
    s.line(pl.X(0), pl.Y(1), pl.X(8), pl.Y(1), GREY, 1, '4 3')
    s.line(pl.X(0), pl.Y(0.5), pl.X(8), pl.Y(0.5), GREY, 1, '4 3')
    for i in range(0, len(pts) - 1, 2):
        (k0, p0), (k1, pm), (_, p1) = pts[i], pts[i + 1], pts[i + 2]
        s.line(pl.X(k0), pl.Y(p0), pl.X(k1), pl.Y(pm), ORANGE, 2.5)
        s.line(pl.X(k1), pl.Y(pm), pl.X(k1), pl.Y(p1), GREEN, 2.5)
        pl.dot(k1, p1, GREEN, 3.5)
    pl.dot(0, 4, INK, 4)
    label(s, pl.X(1) + 6, pl.Y(4.5) + 4, 'predict: 4 + 0.5 = 4.5', ORANGE, 11.5, 'start')
    label(s, pl.X(1) + 8, pl.Y(2.6), 'update: 4.5 × (1 − 0.82) = 0.82', GREEN, 11.5, 'start')
    label(s, 590, 100, 'predict: P⁻ = P + Q', ORANGE, 12.5, 'start')
    label(s, 590, 118, 'the model drifts: P grows', ORANGE, 11.5, 'start', 'normal')
    label(s, 590, 158, 'update: P = (1 − K)P⁻', GREEN, 12.5, 'start')
    label(s, 590, 176, 'a reading arrives: P shrinks', GREEN, 11.5, 'start', 'normal')
    label(s, 590, 216, 'settles: 1 ↔ 0.5, K = 0.5', INK, 12.5, 'start')
    s.save('sweep-kf-sawtooth.svg', OUT)


# ================= 42-45 Optimal control =================

def oc_cost_parts():
    x0 = 4.0
    c = -120 / 93                                         # best equal push: d/dc [1.5 c² + 5 (4 + 3c)²] = 0
    plans = [('gentle: −1, −1, −1', [-1.0] * 3, BLUE), ('all the way: −4/3 each', [-4 / 3] * 3, ORANGE),
             ('best: −1.29 each', [c] * 3, GREEN)]
    J = lambda us: 0.5 * sum(u * u for u in us) + 5 * (x0 + sum(us)) ** 2
    Js = [J(us) for _, us, _ in plans]
    assert close(Js[0], 6.5, 1e-12) and close(Js[1], 2.667, 0.001) and close(Js[2], 2.581, 0.001)
    for i in range(3):
        for d in (-0.01, 0.01):
            us = [c] * 3
            us[i] += d
            assert J(us) > Js[2]
    s = Svg(780, 330, 'One cost, three plans, for x(k+1) = x(k) + u(k) from 4 over 3 steps, with J = sum of u²/2 '
                      '(effort, blue) plus 5 x(3)² (ending away from 0, orange). Gentle pushes of -1 leave x(3) = 1: '
                      'J = 1.5 + 5 = 6.5. Pushing -4/3 each step reaches 0 exactly: J = 2.67, all effort. The best, '
                      '-1.29 each, stops just short at 0.13: J = 2.50 + 0.08 = 2.58')
    pl = Plot(s, 60, 270, 300, 200, (0, 3), (-0.3, 4.3))
    pl.axes(xt=(0, 1, 2, 3), yt=(0, 1, 2, 3, 4), xl='step k', yl='state x(k)')
    for name, us, col in plans:
        xs = [x0]
        for u in us:
            xs.append(xs[-1] + u)
        poly(pl, [0, 1, 2, 3], xs, col, 2.5)
        for k, x in enumerate(xs):
            pl.dot(k, x, col, 4)
    s.line(pl.X(0), pl.Y(0), pl.X(3), pl.Y(0), GREY, 1, '4 3')
    bx = 430
    pb = Plot(s, bx, 270, 320, 200, (0, 3), (0, 7))
    pb.axes(yt=(0, 2, 4, 6), yl='cost J')
    for i, (name, us, col) in enumerate(plans):
        eff = 0.5 * sum(u * u for u in us)
        term = 5 * (x0 + sum(us)) ** 2
        x = pb.X(i + 0.2)
        w = pb.X(0.6) - pb.X(0)
        s.rect(x, pb.Y(eff), w, pb.Y(0) - pb.Y(eff), BLUE, opacity=0.5)
        s.rect(x, pb.Y(eff + term), w, pb.Y(eff) - pb.Y(eff + term), ORANGE, opacity=0.6)
        label(s, x + w / 2, pb.Y(eff + term) - 6, f'{eff + term:.2f}', col, 12.5)
        label(s, x + w / 2, 290, name.split(':')[0], col, 12)
    label(s, bx + 200, 80, 'blue: effort, Σ u²/2', BLUE, 11.5, 'start')
    label(s, bx + 200, 98, 'orange: 5 x(3)²', ORANGE, 11.5, 'start')
    s.save('sweep-oc-cost-parts.svg', OUT)


def oc_lagrange():
    r = 2.0
    J = lambda u0, u1: 0.5 * (u0 * u0 + u1 * u1)
    assert J(1, 1) == 1.0 and close(J(1.1, 1.1) - J(1, 1), 0.21, 1e-12)
    for d in (-0.05, 0.05):
        assert J(1 + d, 1 - d) > J(1, 1)                  # along the constraint, (1, 1) is lowest
    s = Svg(760, 360, 'A Lagrange multiplier in a picture. Minimise J = (u0² + u1²)/2, circles of equal cost, '
                      'subject to u0 + u1 = 2, the line. The best point (1, 1) is where a circle just touches the line: '
                      'there the cost gradient (1, 1) points straight across the line, a multiple of the constraint\'s '
                      'own direction. The multiplier is the price: moving the line out to 2.2 raises the best cost from '
                      '1 to 1.21, about 1 per unit')
    pl = Plot(s, 40, 340, 320, 320, (-1.6, 2.5), (-1.6, 2.5))
    s.line(pl.X(-1.6), pl.Y(0), pl.X(2.5), pl.Y(0), INK, 1.2)
    s.line(pl.X(0), pl.Y(-1.6), pl.X(0), pl.Y(2.5), INK, 1.2)
    label(s, pl.X(2.5), pl.Y(0) - 8, 'u₀', GREY, 12, 'end')
    label(s, pl.X(0) + 8, pl.Y(2.5) + 12, 'u₁', GREY, 12, 'start')
    sc = pl.X(1) - pl.X(0)
    for Jv in (0.25, 0.5, 1.0):
        rad = math.sqrt(2 * Jv) * sc
        s.add(f'<circle cx="{pl.X(0):.1f}" cy="{pl.Y(0):.1f}" r="{rad:.1f}" fill="none" stroke="{BLUE}" '
              f'stroke-width="{2.5 if Jv == 1 else 1.2}"/>')
    s.line(pl.X(-0.3), pl.Y(2.3), pl.X(2.3), pl.Y(-0.3), RED, 2.5)
    s.line(pl.X(-0.1), pl.Y(2.3), pl.X(2.3), pl.Y(-0.1), RED, 1.5, '6 4')
    pl.dot(1, 1, GREEN, 6)
    arrow(s, pl.X(1), pl.Y(1), pl.X(1.45), pl.Y(1.45), GREEN, 2.5)
    label(s, pl.X(1.45) + 4, pl.Y(1.45) - 4, 'cost gradient', GREEN, 11.5, 'start')
    label(s, pl.X(-0.4), pl.Y(2.1), 'u₀ + u₁ = 2', RED, 12, 'end')
    label(s, 400, 80, 'circles: equal cost J', BLUE, 12.5, 'start')
    label(s, 400, 104, 'line: the constraint (dynamics)', RED, 12.5, 'start')
    label(s, 400, 140, 'best point: a circle just touches', GREEN, 12.5, 'start')
    label(s, 400, 158, 'the line; the gradient crosses it', GREEN, 12.5, 'start')
    label(s, 400, 176, 'square on: (1, 1), J = 1', GREEN, 12.5, 'start')
    label(s, 400, 220, 'dashed: target moved to 2.2', RED, 12, 'start', 'normal')
    label(s, 400, 238, 'best cost 1 → 1.21', INK, 12, 'start', 'normal')
    label(s, 400, 256, 'price ≈ 0.21/0.2 ≈ 1 per unit:', INK, 12, 'start', 'normal')
    label(s, 400, 274, 'that price is the multiplier', INK, 12, 'start', 'normal')
    s.save('sweep-oc-lagrange.svg', OUT)


def oc_bilinear_plant():
    need = lambda u0: -1 / (u0 + 1)
    assert need(0) == -1 and need(1) == -0.5 and need(-2) == 1
    s = Svg(760, 320, 'The plant of problem 2.1-1 from x0 = 1. Left: the chain, x1 = x0 u0 + 1 = u0 + 1, then '
                      'x2 = x1 u1 + 1, which must be 0. Right: the second input needed to land on 0, u1 = -1/(u0 + 1). '
                      'With u0 = 0 it is -1; as u0 approaches -1, x1 approaches 0 and the needed u1 shoots off to '
                      'infinity, because nothing times 0 plus 1 is 0')
    y = 120
    for i, (x, t) in enumerate([(40, 'x₀ = 1'), (190, 'x₁ = u₀ + 1'), (340, 'x₂ = 0')]):
        box(s, x, y - 24, 110 if i != 1 else 120, 48, t, PURPLE if i < 2 else GREEN, 13)
    arrow(s, 150, y, 188, y)
    label(s, 169, y - 32, '× u₀, + 1', ORANGE, 12)
    arrow(s, 310, y, 338, y)
    label(s, 324, y - 32, '× u₁, + 1', ORANGE, 12)
    label(s, 40, 205, 'cost: ½(u₀² + u₁²)', BLUE, 13, 'start')
    label(s, 40, 230, 'u₁ is forced: u₁ = −1/x₁', INK, 12.5, 'start', 'normal')
    pl = Plot(s, 490, 270, 240, 200, (-3, 2), (-3, 3))
    pl.axes(xt=(-3, -2, -1, 0, 1, 2), yt=(-3, -2, -1, 0, 1, 2, 3), xl='first input u₀', yl='u₁ needed')
    s.line(pl.X(-3), pl.Y(0), pl.X(2), pl.Y(0), GREY, 1)
    s.line(pl.X(-1), pl.Y(-3), pl.X(-1), pl.Y(3), RED, 1.2, '4 3')
    a = [-3 + i * 0.002 for i in range(800) if -1 / (-3 + i * 0.002 + 1) <= 3]
    poly(pl, a, [need(u) for u in a], BLUE)
    b = [u for u in (-0.999 + i * 0.003 for i in range(1000)) if u <= 2 and need(u) >= -3]
    poly(pl, b, [need(u) for u in b], BLUE)
    pl.dot(0, -1, BLUE, 4)
    label(s, pl.X(0) + 6, pl.Y(-1) + 16, '(0, −1)', BLUE, 11, 'start')
    label(s, pl.X(-1) + 4, pl.Y(2.6), 'u₀ = −1: x₁ = 0', RED, 11, 'start')
    s.save('sweep-oc-bilinear-plant.svg', OUT)


def oc_quartic():
    f = lambda l: l ** 4 - 2 * l * l - l + 1
    rr = sorted(z.real for z in roots([1, 0, -2, -1, 1]) if abs(z.imag) < 1e-9)
    assert len(rr) == 2 and close(rr[0], 0.5249, 1e-4) and close(rr[1], 1.4902, 1e-4)
    s = Svg(760, 300, 'The quartic lambda2⁴ - 2 lambda2² - lambda2 + 1 for x0 = 1, plotted. It crosses zero twice, '
                      'at 0.5249 and 1.4902, so there are two real candidates, not four (the other two roots are '
                      'complex). The first gives the cheaper plan, J = 0.335; the second gives J = 2.40')
    pl = Plot(s, 70, 260, 480, 210, (-1.5, 2), (-1.5, 3))
    pl.axes(xt=(-1, 0, 0.5249, 1, 1.4902, 2), yt=(-1, 0, 1, 2, 3), xl='λ₂', yl='λ₂⁴ − 2λ₂² − λ₂ + 1')
    s.line(pl.X(-1.5), pl.Y(0), pl.X(2), pl.Y(0), GREY, 1)
    pl.curve(f, PURPLE, -1.48, 1.78, 300)
    pl.dot(rr[0], 0, GREEN, 6)
    pl.dot(rr[1], 0, ORANGE, 6)
    label(s, pl.X(rr[0]) - 8, pl.Y(0) + 20, 'J = 0.335', GREEN, 12, 'end')
    label(s, pl.X(rr[1]) + 8, pl.Y(0) + 20, 'J = 2.40', ORANGE, 12, 'start')
    label(s, 575, 110, 'two real roots:', INK, 12.5, 'start')
    label(s, 575, 130, 'two candidates', INK, 12.5, 'start')
    label(s, 575, 165, 'the other two roots', GREY, 12, 'start', 'normal')
    label(s, 575, 183, 'are complex: no plan', GREY, 12, 'start', 'normal')
    s.save('sweep-oc-quartic.svg', OUT)


def me_effort_spread():
    plans = [('one shove', [5, 0, 0, 0, 0], RED), ('two pushes', [2.5, 2.5, 0, 0, 0], ORANGE),
             ('five equal', [1, 1, 1, 1, 1], GREEN)]
    Js = [0.5 * sum(u * u for u in us) for _, us, _ in plans]
    assert all(sum(us) == 5 for _, us, _ in plans) and Js == [12.5, 6.25, 2.5]
    s = Svg(760, 300, 'Why squared effort spreads the pushes. A cart at 0 must reach 5 in 5 steps, x(k+1) = x(k) + u(k), '
                      'with cost J = sum of u²/2. One shove of 5 costs 12.5; two pushes of 2.5 cost 6.25; five equal '
                      'pushes of 1 cost 2.5. Same total push, a fifth of the cost')
    for i, (name, us, col) in enumerate(plans):
        x0 = 50 + 240 * i
        pl = Plot(s, x0, 230, 190, 150, (-0.5, 4.5), (0, 5.5))
        pl.axes(xt=range(5), yt=(0, 1, 2.5, 5) if i == 0 else (), xl='step k', yl='push u(k)' if i == 0 else '')
        for k, u in enumerate(us):
            if u:
                s.rect(pl.X(k - 0.3), pl.Y(u), pl.X(0.6) - pl.X(0), pl.Y(0) - pl.Y(u), col, opacity=0.6)
        label(s, x0 + 95, 55, name, col, 13.5)
        label(s, x0 + 95, 285, f'J = {Js[i]:g}', col, 14)
    s.save('sweep-me-effort-spread.svg', OUT)


def runaway_push():
    xs = [3 * 2 ** k for k in range(6)]
    gain = [2 ** (4 - k) for k in range(5)]
    assert xs[-1] == 96 and gain == [16, 8, 4, 2, 1]
    s = Svg(760, 310, 'Left: the plant x(k+1) = 2x(k) left alone from 3, doubling to 96 by step 5. Right: how much a '
                      'push of 1 at step k moves the final state x5: 16 at step 0, then 8, 4, 2 and 1 at step 4. An early '
                      'push is doubled four times before the end, so it is worth sixteen late ones')
    pl = Plot(s, 60, 250, 300, 190, (-0.5, 5.5), (0, 100))
    pl.axes(xt=range(6), yt=(0, 24, 48, 96), xl='step k', yl='x(k), no input')
    for k, x in enumerate(xs):
        s.rect(pl.X(k - 0.3), pl.Y(x), pl.X(0.6) - pl.X(0), pl.Y(0) - pl.Y(x), RED, opacity=0.55)
        label(s, pl.X(k), pl.Y(x) - 6, str(x), RED, 11.5)
    pr = Plot(s, 440, 250, 280, 190, (-0.5, 4.5), (0, 18))
    pr.axes(xt=range(5), yt=(0, 4, 8, 16), xl='step k of the push', yl='effect of a push of 1 on x₅')
    for k, g in enumerate(gain):
        s.rect(pr.X(k - 0.3), pr.Y(g), pr.X(0.6) - pr.X(0), pr.Y(0) - pr.Y(g), BLUE, opacity=0.55)
        label(s, pr.X(k), pr.Y(g) - 6, f'×{g}', BLUE, 11.5)
    s.save('sweep-runaway-push.svg', OUT)


def me_inputs():
    lam = 96 / 341
    us = [-lam * 2 ** (4 - k) for k in range(5)]
    xs = [3.0]
    for u in us:
        xs.append(2 * xs[-1] + u)
    assert close(lam, 0.2815, 1e-4) and close(us[0], -4.504, 0.001) and close(xs[1], 1.496, 0.001)
    assert abs(xs[5]) < 1e-12 and close(0.5 * sum(u * u for u in us), 13.51, 0.005)
    assert close(sum(4 ** i for i in range(5)), 341, 0)
    s = Svg(760, 320, 'The minimum-energy plan for x(k+1) = 2x(k) + u(k) from 3 to 0 in 5 steps. Orange bars: the '
                      'inputs -4.504, -2.252, -1.126, -0.563, -0.282, each half the one before. Purple: the state, '
                      '3, 1.496, 0.739, 0.352, 0.141 and exactly 0 at step 5. Total cost 13.51')
    pl = Plot(s, 70, 270, 500, 240, (-0.5, 5.5), (-5.6, 3.5))
    pl.axes(yt=(-4.5, -2, 0, 1.5, 3), yl='')
    for k in range(6):
        s.text(pl.X(k), pl.Y(-5.6) + 18, str(k), 11, GREY)
    label(s, pl.X(2.5), pl.Y(-5.6) + 36, 'step k', INK, 12, 'middle', 'normal')
    s.line(pl.X(-0.5), pl.Y(0), pl.X(5.5), pl.Y(0), INK, 1.2)
    for k, u in enumerate(us):
        s.rect(pl.X(k - 0.25), pl.Y(0), pl.X(0.5) - pl.X(0), pl.Y(u) - pl.Y(0), ORANGE, opacity=0.6)
        label(s, pl.X(k), pl.Y(u) + 16, f'{u:.3f}'.replace('-', '−'), ORANGE, 11)
    poly(pl, list(range(6)), xs, PURPLE, 3)
    for k, x in enumerate(xs):
        pl.dot(k, x, PURPLE, 4.5)
    label(s, pl.X(0) + 10, pl.Y(3) + 4, 'x₀ = 3', PURPLE, 12, 'start')
    label(s, pl.X(5), pl.Y(0) - 12, 'x₅ = 0', PURPLE, 12)
    label(s, 595, 110, 'u(k) = −0.2815 × 2⁴⁻ᵏ', ORANGE, 12.5, 'start')
    label(s, 595, 130, 'halving each step', ORANGE, 11.5, 'start', 'normal')
    label(s, 595, 170, 'λ₅ = 96/341', INK, 12.5, 'start')
    label(s, 595, 190, '341 = 1 + 4 + 16 + 64 + 256', INK, 11.5, 'start', 'normal')
    label(s, 595, 230, 'J = ½ × 96²/341 = 13.51', INK, 12.5, 'start')
    s.save('sweep-me-inputs.svg', OUT)


def me_cost_vs_N():
    def Jn(N):
        G = sum(4 ** i for i in range(N))
        return 0.5 * (3 * 2 ** N) ** 2 / G
    vals = [Jn(N) for N in range(1, 7)]
    assert vals[0] == 18 and close(vals[1], 14.4, 1e-9) and close(vals[4], 13.51, 0.005)
    assert all(close(Jn(N), 13.5 * 4 ** N / (4 ** N - 1), 1e-9) for N in range(1, 7))
    s = Svg(760, 300, 'The minimum cost to reach 0 from 3 on x(k+1) = 2x(k) + u(k), against the number of steps N, '
                      'from the Gramian formula: 18 for one step, 14.4 for two, 13.71, 13.55, 13.51 for five. More steps '
                      'give more room to spread the effort, but the cost never falls below 13.5, because an early push '
                      'is already worth so much more than a late one')
    pl = Plot(s, 70, 250, 480, 190, (0.3, 6.7), (0, 20))
    pl.axes(xt=range(1, 7), yt=(0, 5, 10, 13.5, 18), xl='number of steps N', yl='minimum cost J*')
    s.line(pl.X(0.3), pl.Y(13.5), pl.X(6.7), pl.Y(13.5), GREY, 1, '4 3')
    for N, v in enumerate(vals, start=1):
        s.rect(pl.X(N - 0.3), pl.Y(v), pl.X(0.6) - pl.X(0), pl.Y(0) - pl.Y(v), BLUE, opacity=0.55)
        label(s, pl.X(N), pl.Y(v) - 6, f'{v:.2f}', BLUE, 11.5)
    label(s, 575, 100, 'J* = ½ × 96²/G for N = 5', INK, 12, 'start')
    label(s, 575, 120, 'G = 1 + 4 + … + 4ᴺ⁻¹', INK, 12, 'start')
    label(s, 575, 160, 'N = 1: 18', RED, 12, 'start')
    label(s, 575, 178, '(one push, all at once)', RED, 11.5, 'start', 'normal')
    label(s, 575, 215, 'floor: 13.5', GREY, 12, 'start')
    s.save('sweep-me-cost-vs-n.svg', OUT)


def plan_vs_feedback():
    N = 5
    G = lambda M: (4 ** M - 1) / 3
    plan = [-96 / 341 * 2 ** (4 - k) for k in range(N)]

    def run(feedback, gust):
        x, xs = 3.0, [3.0]
        for k in range(N):
            M = N - k
            u = -2 ** (M - 1) * 2 ** M * x / G(M) if feedback else plan[k]
            x = 2 * x + u + (gust if k == 2 else 0)
            xs.append(x)
        return xs
    a, b = run(False, 0), run(True, 0)
    assert all(close(p, q, 1e-12) for p, q in zip(a, b))
    ol, fb = run(False, 1.0), run(True, 1.0)
    assert close(ol[5], 4.0, 1e-12) and abs(fb[5]) < 1e-12
    s = Svg(760, 320, 'A plan against feedback on x(k+1) = 2x(k) + u(k) from 3, with a gust adding 1 to the state at '
                      'step 3. Grey: the undisturbed plan, reaching 0. Red: the same list of inputs played back after the '
                      'gust: the error doubles twice and the state ends at 4. Green: feedback, the best input worked out '
                      'from wherever the state actually is: it absorbs the gust and still ends at exactly 0')
    pl = Plot(s, 70, 270, 480, 220, (0, 5), (-0.5, 4.5))
    pl.axes(xt=range(6), yt=(0, 1, 2, 3, 4), xl='step k', yl='state x(k)')
    s.line(pl.X(0), pl.Y(0), pl.X(5), pl.Y(0), GREY, 1, '4 3')
    poly(pl, list(range(6)), a, GREY, 2.5, '6 4')
    poly(pl, list(range(6)), ol, RED, 2.5)
    poly(pl, list(range(6)), fb, GREEN, 3)
    for xs, col in ((ol, RED), (fb, GREEN)):
        for k, x in enumerate(xs):
            pl.dot(k, x, col, 4)
    arrow(s, pl.X(3) - 14, pl.Y(a[3]) + 2, pl.X(3) - 14, pl.Y(ol[3]) + 6, ORANGE, 2)
    label(s, pl.X(3) - 20, pl.Y((a[3] + ol[3]) / 2) + 4, 'gust +1', ORANGE, 12, 'end')
    label(s, pl.X(5) - 8, pl.Y(4) + 4, 'plan replayed: ends at 4', RED, 12, 'end')
    label(s, 575, 110, 'plan: inputs fixed', RED, 12.5, 'start')
    label(s, 575, 128, 'in advance, blind', RED, 11.5, 'start', 'normal')
    label(s, 575, 168, 'feedback: input from', GREEN, 12.5, 'start')
    label(s, 575, 186, 'the state as it is now:', GREEN, 11.5, 'start', 'normal')
    label(s, 575, 204, 'ends at exactly 0', GREEN, 11.5, 'start', 'normal')
    label(s, 575, 244, 'no gust: same inputs', INK, 12, 'start', 'normal')
    s.save('sweep-plan-vs-feedback.svg', OUT)


def sweep_diagram():
    s = Svg(760, 280, 'The sweep splits the two-point problem into two one-way jobs. Top, done once and offline: start '
                      'from the end weight S_N and run the Riccati equation backwards, S_N, S_(N-1), down to S_0, '
                      'producing a gain K_k at every step. Bottom, done live: start from the measured x_0 and run '
                      'forwards, each step using u_k = -K_k x_k')
    xs = [90 + 120 * i for i in range(6)]
    yt, yb = 90, 210
    label(s, 30, 40, 'offline, backwards: the Riccati sweep, needs no state', ORANGE, 13, 'start')
    label(s, 30, yb + 50, 'live, forwards: the plant with u_k = −K_k x_k', PURPLE, 13, 'start')
    for i, x in enumerate(xs):
        box(s, x - 30, yt - 20, 60, 40, f'S{"₀₁₂₃₄₅"[i]}' if i < 5 else 'S_N', ORANGE, 14)
        box(s, x - 30, yb - 20, 60, 40, f'x{"₀₁₂₃₄₅"[i]}' if i < 5 else 'x_N', PURPLE, 14)
        if i < 5:
            arrow(s, xs[i + 1] - 32, yt, x + 32, yt, ORANGE, 2.2)
            arrow(s, x + 32, yb, xs[i + 1] - 32, yb, PURPLE, 2.2)
            s.line((x + xs[i + 1]) / 2, yt + 6, (x + xs[i + 1]) / 2, yb - 26, GREY, 1.2, '3 3')
            arrow(s, (x + xs[i + 1]) / 2, yb - 40, (x + xs[i + 1]) / 2, yb - 8, GREY, 1.4)
            label(s, (x + xs[i + 1]) / 2 + 4, yt + 40, f'K{"₀₁₂₃₄"[i]}', GREY, 12, 'start')
    label(s, xs[5], yt - 30, 'start here', ORANGE, 11.5)
    label(s, xs[0], yb - 28, 'start here', PURPLE, 11.5)
    s.save('sweep-riccati-sweep.svg', OUT)


def cost_to_go():
    S = [0.0]                                             # x(k+1) = x(k) + u(k), Q = R = 1, S_N = 0: steps left 0..4
    for _ in range(4):
        S.append(S[-1] / (S[-1] + 1) + 1)
    assert S[1] == 1 and S[2] == 1.5 and close(S[3], 1.6, 1e-12) and close(S[4], 1.6154, 1e-4)
    for m in range(1, 5):                                 # play the gains from x = 2 with m steps left, add the cost
        x, cost = 2.0, 0.0
        for j in range(m, 0, -1):
            Sn = S[j - 1]
            K = Sn / (Sn + 1)
            u = -K * x
            cost += 0.5 * (x * x + u * u)
            x = x + u
        cost += 0.5 * S[0] * x * x
        assert close(cost, 0.5 * S[m] * 4, 1e-12)
    s = Svg(760, 320, 'The cost-to-go for x(k+1) = x(k) + u(k), Q = R = 1 and no end weight. Each parabola is '
                      'S x²/2: the best cost still to pay from state x with that many steps left. With 0 steps left it is '
                      '0; with 1 step S = 1, then 1.5, 1.6, 1.615. The dots are the cost actually paid from x = 2 '
                      'playing the gains, and they land on the parabolas')
    pl = Plot(s, 70, 270, 460, 220, (-2.5, 2.5), (0, 4))
    pl.axes(xt=(-2, -1, 0, 1, 2), yt=(0, 1, 2, 3, 4), xl='state x', yl='best cost still to pay')
    cols = [GREY, BLUE, GREEN, ORANGE, PURPLE]
    for m in range(5):
        xx = [-2.5 + 5 * i / 300 for i in range(301)]
        pts = [(x, 0.5 * S[m] * x * x) for x in xx if 0.5 * S[m] * x * x <= 4]
        poly(pl, [p[0] for p in pts], [p[1] for p in pts], cols[m], 2.4)
        pl.dot(2, 0.5 * S[m] * 4, cols[m], 4.5)
        label(s, 560, 85 + 30 * m, f'{m} step{"s" if m != 1 else ""} left: S = {S[m]:.3g}', cols[m], 12.5, 'start')
    label(s, 560, 250, 'dots: cost paid from x = 2', INK, 11.5, 'start', 'normal')
    s.save('sweep-cost-to-go.svg', OUT)


def riccati_cobweb():
    f = lambda S: 4 * S / (S + 1) + 1
    seq = [10.0]
    for _ in range(5):
        seq.append(f(seq[-1]))
    assert close(seq[1], 4.636, 0.001) and close(seq[2], 4.290, 0.001) and close(seq[5], 4.236, 0.001)
    fix = 2 + math.sqrt(5)
    assert close(f(fix), fix, 1e-12)
    s = Svg(760, 340, 'The scalar Riccati step S -> 4S/(S + 1) + 1 as a curve, with the line S_k = S_(k+1). Starting '
                      'at S5 = 10, go up to the curve (4.636), across to the line, up again (4.290) and so on: the staircase '
                      'closes in on the crossing at 2 + sqrt 5 = 4.236 within a few steps')
    pl = Plot(s, 70, 300, 360, 260, (3, 10.5), (3, 6))
    pl.axes(xt=(4.236, 6, 8, 10), yt=(3, 4.236, 5, 6), xl='S(k+1)', yl='S(k)')
    pl.curve(f, PURPLE, 3, 10.5, 200)
    s.line(pl.X(3), pl.Y(3), pl.X(6), pl.Y(6), GREY, 1.4, '5 4')
    d = f'M {pl.X(seq[0]):.1f} {pl.Y(3):.1f}'
    for a, b in zip(seq, seq[1:]):
        d += f' L {pl.X(a):.1f} {pl.Y(b):.1f} L {pl.X(b):.1f} {pl.Y(b):.1f}'
    s.path(d, ORANGE, 2)
    pl.dot(fix, fix, GREEN, 6)
    label(s, pl.X(10), pl.Y(seq[1]) - 10, 'S₄ = 4.636', ORANGE, 11.5, 'end')
    label(s, pl.X(fix) + 10, pl.Y(fix) + 18, '4.236', GREEN, 12, 'start')
    label(s, 470, 90, 'S shrinks: 10 → 4.636 → 4.290', ORANGE, 12.5, 'start')
    label(s, 470, 110, '→ 4.244 → 4.237 → 4.236', ORANGE, 12.5, 'start')
    label(s, 470, 150, 'it stops where the curve', GREEN, 12.5, 'start')
    label(s, 470, 168, 'meets the line: S = f(S)', GREEN, 12.5, 'start')
    label(s, 470, 186, 'S = 2 + √5', GREEN, 12.5, 'start')
    s.save('sweep-riccati-cobweb.svg', OUT)


def lyap_price():
    Sk = lambda K: (1 + K * K) / (1 - (2 - K) ** 2)
    g = (1 + math.sqrt(5)) / 2
    assert close(Sk(g), 2 + math.sqrt(5), 1e-12) and Sk(2) == 5 and close(Sk(1.5), 4.333, 0.001)
    best = min((1.01 + i * 0.0001 for i in range(19800)), key=Sk)
    assert close(best, g, 2e-4)
    s = Svg(760, 320, 'Pricing fixed gains on x(k+1) = 2x(k) + u(k) with Q = R = 1. For each constant gain K between '
                      '1 and 3 (where the loop is stable), the Lyapunov equation gives the cost matrix '
                      'S = (1 + K²)/(1 - (2 - K)²). Deadbeat, K = 2, costs 5; K = 1.5 costs 4.33. The lowest point is '
                      'K = 1.618, S = 4.236: the Riccati answer')
    pl = Plot(s, 70, 270, 480, 220, (1, 3), (3, 9))
    pl.axes(xt=(1, 1.5, 1.618, 2, 2.5, 3), yt=(3, 4.236, 5, 7, 9), xl='fixed gain K', yl='cost matrix S')
    kk = [k for k in (1.01 + i * 0.002 for i in range(990)) if Sk(k) <= 9]
    poly(pl, kk, [Sk(k) for k in kk], PURPLE)
    for K, col, t in ((g, GREEN, 'K = 1.618: 4.236, the lowest'), (2, ORANGE, 'deadbeat K = 2: 5'),
                      (1.5, BLUE, 'K = 1.5: 4.33')):
        pl.dot(K, Sk(K), col, 5)
    label(s, pl.X(1.75), pl.Y(3.55), 'K = 1.618: 4.236, the lowest', GREEN, 11.5, 'start')
    label(s, pl.X(2) + 10, pl.Y(5) + 16, 'deadbeat K = 2: 5', ORANGE, 11.5, 'start')
    label(s, pl.X(1.3), pl.Y(3.55), 'K = 1.5: 4.33', BLUE, 11.5)
    label(s, 575, 100, 'S = A_cᵀSA_c + Q + KᵀRK', INK, 12.5, 'start')
    label(s, 575, 120, 'with A_c = 2 − K:', INK, 12, 'start', 'normal')
    label(s, 575, 140, 'S = (1 + K²)/(1 − (2 − K)²)', INK, 12, 'start', 'normal')
    label(s, 575, 185, 'outside 1 < K < 3', RED, 12, 'start')
    label(s, 575, 203, 'the loop is unstable:', RED, 12, 'start', 'normal')
    label(s, 575, 221, 'no finite price', RED, 12, 'start', 'normal')
    s.save('sweep-lyap-price.svg', OUT)


def sum_to_integral():
    L = lambda t: math.exp(-2 * t)
    exact = (1 - math.exp(-4)) / 2
    s05 = sum(0.5 * L(0.5 * i) for i in range(4))
    s01 = sum(0.1 * L(0.1 * i) for i in range(20))
    assert close(exact, 0.4908, 1e-4) and close(s05, 0.7765, 1e-4) and close(s01, 0.5416, 1e-4)
    s = Svg(760, 300, 'From a sum to an integral. The running cost L(t) = e^(-2t) over 2 seconds. Left: charged every '
                      '0.5 s, the sum of the bars is 0.777. Middle: every 0.1 s, 0.542. Right: charged at every instant, '
                      'the area under the curve, 0.491. Discrete time adds bars; continuous time takes the area')
    for i, (dt, val, t) in enumerate(((0.5, s05, 'step 0.5: Σ = 0.777'), (0.1, s01, 'step 0.1: Σ = 0.542'),
                                      (None, exact, 'every instant: ∫ = 0.491'))):
        x0 = 55 + 240 * i
        pl = Plot(s, x0, 240, 190, 170, (0, 2), (0, 1.1))
        pl.axes(xt=(0, 1, 2), yt=(0, 0.5, 1) if i == 0 else (), xl='time (s)', yl='L(t)' if i == 0 else '')
        if dt:
            for k in range(int(round(2 / dt))):
                tt = k * dt
                s.rect(pl.X(tt), pl.Y(L(tt)), pl.X(dt) - pl.X(0), pl.Y(0) - pl.Y(L(tt)), BLUE, stroke=BLUE,
                       width=0.8, opacity=0.35)
        else:
            xx = [2 * j / 200 for j in range(201)]
            d = f'M {pl.X(0):.1f} {pl.Y(0):.1f} ' + ' '.join(f'L {pl.X(t):.1f} {pl.Y(L(t)):.1f}' for t in xx)
            s.add(f'<path d="{d} L {pl.X(2):.1f} {pl.Y(0):.1f} Z" fill="{GREEN}" fill-opacity="0.3" stroke="none"/>')
        pl.curve(L, PURPLE, 0, 2, 200)
        label(s, x0 + 95, 45, t, GREEN if not dt else BLUE, 13)
    s.save('sweep-sum-to-integral.svg', OUT)


def inductor_leak():
    leak = lambda t: 2 * math.exp(-t)
    assert close(leak(1), 0.736, 0.001) and close(math.exp(1), 2.718, 0.001)
    s = Svg(760, 300, 'The inductor problem. Left: a source u drives a 1 ohm resistor and a 1 H inductor in series, '
                      'current x, so x dot = -x + u. Right: what the resistor does on its own: a current of 2 A left alone '
                      'leaks away to 0.74 A in 1 second. Current pushed in early has longer to leak, which is why the '
                      'best voltage, of the form c e^t, rises: it ends 2.72 times higher than it starts')
    x0, x1, yT, yB = 50, 290, 80, 220
    source(s, x0, yT, yB, '', RED)
    label(s, x0 + 22, 155, 'u', RED, 14, 'start')
    resistor(s, x0, yT, 170, yT, ORANGE)
    wire(s, 170, yT, x1, yT)
    inductor(s, x1, yT, x1, yB, BLUE)
    wire(s, x0, yB, x1, yB)
    label(s, 110, yT - 16, 'R = 1 Ω', ORANGE)
    label(s, x1 - 14, 155, 'L = 1 H', BLUE, 13, 'end')
    arrow(s, 190, yT + 18, 250, yT + 18, PURPLE, 1.8)
    label(s, 220, yT + 36, 'current x', PURPLE, 13)
    label(s, 170, 262, 'ẋ = −x + u', INK, 14)
    pl = Plot(s, 410, 240, 320, 180, (0, 1), (0, 3))
    pl.axes(xt=(0, 0.5, 1), yt=(0, 0.736, 1, 2, 2.718), xl='time (s)', yl='')
    pl.curve(leak, PURPLE, 0, 1, 100)
    pl.curve(math.exp, RED, 0, 1, 100)
    label(s, pl.X(0.5), pl.Y(0.5), 'left alone: 2 A leaks to 0.74', PURPLE, 11.5, 'start')
    label(s, pl.X(0.55), pl.Y(2.4), 'best voltage shape eᵗ: ×2.72', RED, 11.5, 'end')
    s.save('sweep-inductor-leak.svg', OUT)


# ================= 46-47 LQR, LQG and MPC =================

def car_lqr(R, A=-0.05, B=0.001, Q=1.0):
    K = (A + math.sqrt(A * A + B * B * Q / R)) / B
    return K, A - B * K


def lqr_areas():
    K, p = car_lqr(1e-6)
    P = 0.951246
    assert close(K, 951.25, 0.01) and close(p, -1.00125, 1e-5)
    xq = 1 / (2 * -p)                                     # integral of x² with x = e^(pt)
    uq = 1e-6 * K * K / (2 * -p)
    assert close(xq, 0.4994, 1e-4) and close(uq, 0.4519, 1e-4) and close(xq + uq, P, 1e-5)
    s = Svg(760, 300, 'What the LQR cost adds up, on the car starting 1 m/s off target, with the gain found below. '
                      'Left: the speed error dies as e^-t, and Q x² summed over all time is the shaded area, 0.499. '
                      'Right: the force starts at 951 N and dies the same way, and R u² summed over time is 0.452. '
                      'The total, 0.951, is the cost J')
    pa = Plot(s, 70, 240, 260, 170, (0, 5), (0, 1.1))
    pa.axes(xt=(0, 1, 2, 3, 4, 5), yt=(0, 0.5, 1), xl='time (s)', yl='Q x²: error²')
    xx = [5 * i / 200 for i in range(201)]
    d = f'M {pa.X(0):.1f} {pa.Y(0):.1f} ' + ' '.join(f'L {pa.X(t):.1f} {pa.Y(math.exp(2 * p * t)):.1f}' for t in xx)
    s.add(f'<path d="{d} L {pa.X(5):.1f} {pa.Y(0):.1f} Z" fill="{PURPLE}" fill-opacity="0.3" stroke="none"/>')
    pa.curve(lambda t: math.exp(2 * p * t), PURPLE, 0, 5, 200)
    label(s, pa.X(1.4), pa.Y(0.55), 'area 0.499', PURPLE, 13, 'start')
    pb = Plot(s, 430, 240, 260, 170, (0, 5), (0, 1.1))
    pb.axes(xt=(0, 1, 2, 3, 4, 5), yt=(0, 0.5, 0.905), xl='time (s)', yl='R u²: (force/1000)²')
    d = f'M {pb.X(0):.1f} {pb.Y(0):.1f} ' + ' '.join(
        f'L {pb.X(t):.1f} {pb.Y(1e-6 * K * K * math.exp(2 * p * t)):.1f}' for t in xx)
    s.add(f'<path d="{d} L {pb.X(5):.1f} {pb.Y(0):.1f} Z" fill="{ORANGE}" fill-opacity="0.35" stroke="none"/>')
    pb.curve(lambda t: 1e-6 * K * K * math.exp(2 * p * t), ORANGE, 0, 5, 200)
    label(s, pb.X(1.4), pb.Y(0.55), 'area 0.452', ORANGE, 13, 'start')
    label(s, pb.X(0) + 8, pb.Y(0.905) - 6, 'u = 951 N at t = 0', ORANGE, 11, 'start')
    label(s, 380, 285, 'J = 0.499 + 0.452 = 0.951', INK, 14)
    s.save('sweep-lqr-areas.svg', OUT)


def lqr_sweep():
    A, B, Q, R = -0.05, 0.001, 1.0, 1e-6
    T = 10.0
    f = lambda tau, P: [2 * A * P[0] - P[0] ** 2 * B * B / R + Q]     # backwards time tau = T - t
    taus, Ps = rk4(f, [0.0], 0.0, T, 4000)
    P = [p[0] for p in Ps]
    assert close(P[-1], 0.951246, 1e-5)
    t_half = next(tau for tau, p in zip(taus, P) if p > 0.5 * 0.951246)
    assert close(t_half, 0.54, 0.02)
    ts = [T - tau for tau in taus]
    s = Svg(760, 300, 'Where the algebraic Riccati equation comes from, on the car. Run the continuous Riccati '
                      'equation backwards from the end of a 10 s horizon, P = 0 at t = 10. Within about 2 s of the end it '
                      'has settled at 0.951, and stays flat all the way back to the start. The flat value is the '
                      'solution of the algebraic equation, and the gain K = 1000 P = 951')
    pl = Plot(s, 70, 250, 480, 200, (0, 10), (0, 1.1))
    pl.axes(xt=(0, 2, 4, 6, 8, 10), yt=(0, 0.5, 0.951), xl='time t (s), horizon ends at 10', yl='P(t)')
    s.line(pl.X(0), pl.Y(0.951), pl.X(10), pl.Y(0.951), GREY, 1, '4 3')
    poly(pl, ts, P, PURPLE, 3)
    arrow(s, pl.X(9.4), pl.Y(0.4), pl.X(7.4), pl.Y(0.4), ORANGE, 2)
    label(s, pl.X(8.4), pl.Y(0.4) - 8, 'swept backwards', ORANGE, 11.5)
    pl.dot(10, 0, RED, 5)
    label(s, pl.X(10) - 10, pl.Y(0.1), 'P(10) = 0', RED, 11.5, 'end')
    label(s, pl.X(3), pl.Y(0.951) - 10, 'settled: P = 0.951', PURPLE, 12)
    label(s, 575, 100, 'forever = flat:', INK, 12.5, 'start')
    label(s, 575, 120, 'Ṗ = 0 gives', INK, 12.5, 'start')
    label(s, 575, 140, 'AᵀP + PA − PBR⁻¹BᵀP', INK, 12, 'start', 'normal')
    label(s, 575, 158, '+ Q = 0', INK, 12, 'start', 'normal')
    label(s, 575, 200, 'K = R⁻¹BᵀP = 951', GREEN, 12.5, 'start')
    s.save('sweep-lqr-sweep.svg', OUT)


def lqr_car_response():
    K, p = car_lqr(1e-6)
    ol = lambda t: math.exp(-0.05 * t)
    cl = lambda t: math.exp(p * t)
    assert close(-math.log(0.02) / 0.05, 78.2, 0.1) and close(-math.log(0.02) / -p, 3.91, 0.01)
    s = Svg(760, 300, 'The scalar LQR on the car, starting 1 m/s off target. Left: on its own (grey) the error decays '
                      'with time constant 20 s and is still 0.61 m/s after 10 s, within 2 percent only after 78 s; with '
                      'LQR (purple), pole at -1.00, it is within 2 percent in 3.9 s. Right: the cost, a force that starts '
                      'at 951 N and fades with the error')
    pa = Plot(s, 70, 240, 320, 180, (0, 10), (0, 1.1))
    pa.axes(xt=(0, 2, 4, 6, 8, 10), yt=(0, 0.5, 1), xl='time (s)', yl='speed error (m/s)')
    pa.curve(ol, GREY, 0, 10, 100)
    pa.curve(cl, PURPLE, 0, 10, 200)
    label(s, pa.X(9.8), pa.Y(ol(10)) + 18, 'no control: 0.61 at 10 s', GREY, 11.5, 'end')
    label(s, pa.X(2.0), pa.Y(0.3), 'LQR: 2% in 3.9 s', PURPLE, 12, 'start')
    pb = Plot(s, 470, 240, 260, 180, (0, 10), (0, 1100))
    pb.axes(xt=(0, 2, 4, 6, 8, 10), yt=(0, 500, 951), xl='time (s)', yl='force u (N)')
    pb.curve(lambda t: K * cl(t), ORANGE, 0, 10, 200)
    label(s, pb.X(1.2), pb.Y(800), 'u = −951 × error', ORANGE, 12, 'start')
    s.save('sweep-lqr-car-response.svg', OUT)


def lqr_tradeoff():
    cases = [(1e-5, BLUE), (1e-6, PURPLE), (1e-7, RED)]
    res = [(R, *car_lqr(R), col) for R, col in cases]
    assert close(res[0][1], 270.2, 0.1) and close(res[1][1], 951.2, 0.1) and close(res[2][1], 3112.7, 0.1)
    assert close(res[0][2], -0.320, 0.001) and close(res[2][2], -3.163, 0.001)
    s = Svg(780, 320, 'Turning the Q/R knob on the car, starting 1 m/s off. R = 10^-5 (blue): gain 270, pole -0.32, '
                      'slow and gentle, peak force 270 N. R = 10^-6 (purple, Bryson): gain 951, pole -1.00. R = 10^-7 '
                      '(red): gain 3113, pole -3.16, fast but asking for 3113 N at once. Each tenfold cut in R buys about '
                      '3 times the speed for about 3 times the force')
    pa = Plot(s, 70, 250, 300, 180, (0, 8), (0, 1.1))
    pa.axes(xt=(0, 2, 4, 6, 8), yt=(0, 0.5, 1), xl='time (s)', yl='speed error (m/s)')
    pb = Plot(s, 450, 250, 300, 180, (0, 8), (0, 3400))
    pb.axes(xt=(0, 2, 4, 6, 8), yt=(0, 270, 951, 2000, 3113), xl='time (s)', yl='force (N)')
    for i, (R, K, p, col) in enumerate(res):
        pa.curve(lambda t, p=p: math.exp(p * t), col, 0, 8, 200)
        pb.curve(lambda t, p=p, K=K: K * math.exp(p * t), col, 0, 8, 300)
        label(s, pa.X(8), pa.Y(1.05) + 16 * i, f'R = 10⁻{5 + i}: K = {K:.0f}, pole {p:.2f}'.replace('-', '−')
              .replace('10−', '10⁻'), col, 11, 'end')
    s.save('sweep-lqr-tradeoff.svg', OUT)


def mpc_receding():
    N, umax, r, x0 = 5, 2.0, 0.1, 10.0

    def solve(x):
        u = [0.0] * N
        for _ in range(6000):
            xs = [x]
            for v in u:
                xs.append(xs[-1] + v)
            g = [2 * r * u[i] + sum(2 * xs[k] for k in range(i + 1, N + 1)) for i in range(N)]
            u = [max(-umax, min(umax, ui - 0.015 * gi)) for ui, gi in zip(u, g)]
        return u
    cost = lambda x, u: sum((x + sum(u[:k])) ** 2 + r * u[k] ** 2 for k in range(N)) + (x + sum(u)) ** 2
    x, xs, us, plans = x0, [x0], [], {}
    for k in range(10):
        u = solve(x)
        for i in range(N):                                # nothing nearby in the box does better
            for d in (-0.01, 0.01):
                w = list(u)
                w[i] = max(-umax, min(umax, w[i] + d))
                assert cost(x, w) >= cost(x, u) - 1e-9
        if k in (0, 2, 4):
            pts = [x]
            for v in u:
                pts.append(pts[-1] + v)
            plans[k] = pts
        us.append(u[0])
        x = x + u[0] + 0.3                                # the real plant drifts 0.3 a step; the model doesn't know
        xs.append(x)
    assert all(abs(v) <= umax + 1e-12 for v in us)
    assert us[:5] == [-2.0] * 5 and close(xs[5], 1.5, 1e-9) and close(us[-1], -0.3, 0.002)
    assert close(xs[-1], 0.327, 0.002) and close(plans[0][5], 0.18, 0.005)
    s = Svg(760, 380, 'Receding-horizon control on a model x(k+1) = x(k) + u(k) from 10, with the push limited to '
                      '|u| <= 2 and a 5-step plan; the real plant also drifts up 0.3 a step, which the model does not know. '
                      'Top: at steps 0, 2 and 4 the controller plans 5 steps ahead (dashed), applies only the first move, '
                      'and plans again from the measured state; the solid line is what really happens. Bottom: the pushes '
                      'sit on the limit of -2 for 5 steps, then ease off to -0.3, holding the state at 0.33')
    pl = Plot(s, 70, 210, 520, 160, (0, 10), (-1, 11))
    pl.axes(xt=range(11), yt=(0, 2, 4, 6, 8, 10), yl='state x(k)')
    s.line(pl.X(0), pl.Y(0), pl.X(10), pl.Y(0), GREY, 1, '4 3')
    for k, col in ((0, BLUE), (2, GREEN), (4, ORANGE)):
        poly(pl, [k + i for i in range(N + 1)], plans[k], col, 2, '6 4')
        if k == 0:
            label(s, pl.X(N) - 6, pl.Y(-0.55), 'plan at 0', col, 11, 'end')
        else:
            label(s, pl.X(k + N), pl.Y(plans[k][-1]) - 16 - 12 * (k // 2), f'plan at {k}', col, 11)
    poly(pl, list(range(11)), xs, PURPLE, 3)
    for k, v in enumerate(xs):
        pl.dot(k, v, PURPLE, 4)
    pu = Plot(s, 70, 340, 520, 90, (0, 10), (-2.5, 0.5))
    pu.axes(xt=range(11), yt=(-2, 0), xl='step k', yl='applied push u(k)')
    s.line(pu.X(0), pu.Y(-2), pu.X(10), pu.Y(-2), RED, 1.5, '5 4')
    label(s, pu.X(10), pu.Y(-2) - 6, 'limit −2', RED, 11, 'end')
    for k, v in enumerate(us):
        s.rect(pu.X(k + 0.15), pu.Y(0), pu.X(0.7) - pu.X(0), pu.Y(v) - pu.Y(0), ORANGE, opacity=0.6)
    label(s, 610, 80, 'each step:', INK, 12.5, 'start')
    label(s, 610, 100, '1. measure x', INK, 12, 'start', 'normal')
    label(s, 610, 118, '2. plan 5 steps,', INK, 12, 'start', 'normal')
    label(s, 610, 136, '   inside the limits', INK, 12, 'start', 'normal')
    label(s, 610, 154, '3. apply the first', INK, 12, 'start', 'normal')
    label(s, 610, 172, '4. repeat', INK, 12, 'start', 'normal')
    s.save('sweep-mpc-receding.svg', OUT)


# ================= 48-66 Digital, nonlinear, Lyapunov, nonlinear design =================

SEEN = {}


def seen(key, value):
    """Record a computed number shown in a picture; the asserts below pin each one."""
    SEEN[key] = value
    return value


def sim(f, x0, t1, n):
    return rk4(lambda t, x: f(x), x0, 0.0, t1, n)


def ups(ts, ys):
    """Times of upward zero crossings (interpolated)."""
    out = []
    for i in range(1, len(ys)):
        if ys[i - 1] < 0 <= ys[i]:
            out.append(ts[i - 1] + (0 - ys[i - 1]) / (ys[i] - ys[i - 1]) * (ts[i] - ts[i - 1]))
    return out


def plane(s, x0, y0, w, h, xr, yr, xl='x₁', yl='x₂', ticks=True):
    pl = Plot(s, x0, y0, w, h, xr, yr)
    s.line(x0, pl.Y(0) if yr[0] < 0 < yr[1] else y0, x0 + w, pl.Y(0) if yr[0] < 0 < yr[1] else y0, INK, 1.2)
    s.line(pl.X(0) if xr[0] < 0 < xr[1] else x0, y0, pl.X(0) if xr[0] < 0 < xr[1] else x0, y0 - h, INK, 1.2)
    label(s, x0 + w, (pl.Y(0) if yr[0] < 0 < yr[1] else y0) - 6, xl, GREY, 12, 'end')
    label(s, (pl.X(0) if xr[0] < 0 < xr[1] else x0) + 6, y0 - h + 12, yl, GREY, 12, 'start')
    return pl


def path_xy(pl, xs, col, w=2.2, dash=None, arrow_at=None):
    pts = [(x[0], x[1]) for x in xs if pl.xr[0] <= x[0] <= pl.xr[1] and pl.yr[0] <= x[1] <= pl.yr[1]]
    if len(pts) < 2:
        return
    k = max(1, len(pts) // 400)
    pp = pts[::k]
    pl.s.path('M ' + ' L '.join(f'{pl.X(a):.1f} {pl.Y(b):.1f}' for a, b in pp), col, w, dash=dash)
    if arrow_at is not None:
        i = min(int(arrow_at * len(pp)), len(pp) - 2)
        arrow(pl.s, pl.X(pp[i][0]), pl.Y(pp[i][1]), pl.X(pp[i + 1][0]), pl.Y(pp[i + 1][1]), col, 2)


def sample_rate():
    K = 4.0
    tr = math.log(9) / 5                                  # continuous closed loop pole -5: 10-90% rise
    assert close(tr, 0.439, 0.001)
    cases = [(0.044, GREEN), (0.2, ORANGE), (0.5, RED)]
    poles = []
    s = Svg(780, 320, 'Choosing the sample rate, on the plant 1/(s + 1) with a proportional gain of 4, whose continuous '
                      'closed loop rises in 0.44 s. Sampled every 0.044 s (10 samples per rise, green) the steps follow '
                      'the smooth curve. Every 0.2 s (about 2 per rise, orange) it is coarse but works. Every 0.5 s '
                      '(less than 1 per rise, red) the discrete pole is at -0.97 and the loop rings, close to instability')
    for i, (T, col) in enumerate(cases):
        a = math.exp(-T)
        p = a - (1 - a) * K
        poles.append(p)
        x, xs = 0.0, [0.0]
        n = int(round(3 / T))
        for _ in range(n):
            x = a * x + (1 - a) * K * (1 - x)
            xs.append(x)
        pl = Plot(s, 60 + 245 * i, 250, 200, 170, (0, 3), (0, 1.6))
        pl.axes(xt=(0, 1, 2, 3), yt=(0, 0.8, 1.6) if i == 0 else (), xl='time (s)', yl='output' if i == 0 else '')
        pl.curve(lambda t: 0.8 * (1 - math.exp(-5 * t)), GREY, 0, 3, 150, 1.5)
        d = f'M {pl.X(0):.1f} {pl.Y(0):.1f}'
        for k in range(n):
            d += f' L {pl.X(k * T):.1f} {pl.Y(xs[k]):.1f} L {pl.X((k + 1) * T):.1f} {pl.Y(xs[k]):.1f}'
        s.path(d, col, 2)
        label(s, 160 + 245 * i, 55, f'T = {T:g} s: {tr / T:.1f} per rise', col, 12.5)
        label(s, 160 + 245 * i, 300, f'discrete pole {p:.2f}'.replace('-', '−'), col, 12)
    assert close(poles[0], 0.785, 0.001) and close(poles[1], 0.094, 0.001) and close(poles[2], -0.967, 0.001)
    s.save('sweep-sample-rate.svg', OUT)


def diff_eq_block():
    s = Svg(760, 300, 'A second-order difference equation as a picture. Each z^-1 box holds the previous sample. The '
                      'present and two past errors are weighted by b0, b1, b2 and added; the two past outputs are '
                      'weighted by a1 and a2 and subtracted. The sum is u[k]. Multiply, add, shift the history along')
    y = 80
    label(s, 30, y - 12, 'e[k]', RED, 13, 'start')
    xs = [60, 60, 60]
    taps = [(70, y), (70, y + 80), (70, y + 160)]
    s.line(50, y, 70, y, INK, 2)
    for i, (x, yy) in enumerate(taps):
        s.circle(x, yy, 3.5, INK)
        if i < 2:
            arrow(s, x, yy, x, yy + 28)
            blk(s, x - 25, yy + 30, 50, 30, 'z⁻¹', PURPLE)
            s.line(x, yy + 60, x, yy + 80, INK, 2)
        arrow(s, x, yy, 190, yy)
        blk(s, 192, yy - 16, 50, 32, f'b{"₀₁₂"[i]}', BLUE)
        s.line(242, yy, 330, yy, INK, 2)
    for i in range(3):
        label(s, 110, taps[i][1] - 8, ['e[k]', 'e[k−1]', 'e[k−2]'][i], GREY, 11)
    sx = 350
    s.line(330, y + 160, 330, y + 12, INK, 2)
    s.line(330, y + 80, 330, y + 80, INK, 2)
    sumj(s, sx, y, left='+', bottom='', top='')
    s.line(330, y, sx - 13, y, INK, 2)
    arrow(s, sx + 12, y, 600, y)
    label(s, 610, y + 5, 'u[k]', PURPLE, 14, 'start')
    ox = 560
    s.circle(ox, y, 3.5, INK)
    for i in range(2):
        yy = y + 80 * (i + 1)
        s.line(ox, y + 80 * i, ox, yy - 50, INK, 2)
        blk(s, ox - 25, yy - 50, 50, 30, 'z⁻¹', PURPLE)
        s.line(ox, yy - 20, ox, yy, INK, 2)
        s.circle(ox, yy, 3.5, INK)
        arrow(s, ox, yy, 492, yy)
        blk(s, 440, yy - 16, 50, 32, f'−a{"₁₂"[i]}', ORANGE)
        s.line(440, yy, sx, yy, INK, 2)
        label(s, ox + 8, yy - 6, ['u[k−1]', 'u[k−2]'][i], GREY, 11, 'start')
    s.line(sx, y + 160, sx, y + 12, INK, 2)
    arrow(s, sx, y + 30, sx, y + 13)
    label(s, 30, 285, 'u[k] = b₀e[k] + b₁e[k−1] + b₂e[k−2] − a₁u[k−1] − a₂u[k−2]', INK, 13.5, 'start')
    s.save('sweep-diff-eq-block.svg', OUT)


def pi_code():
    T, Kp, Ki = 0.1, 500.0, 100.0
    assert Kp + Ki * T / 2 == 505 and -Kp + Ki * T / 2 == -495
    a = math.exp(-0.05 * T)
    b = (1 - a) / 0.05 * 0.001
    v, u, e1, vs, us = 0.0, 0.0, 0.0, [0.0], []
    for k in range(600):
        e = 20 - v
        u = u + 505 * e - 495 * e1
        e1 = e
        us.append(u)
        v = a * v + b * u
        vs.append(v)

    def f(t, x):                                          # continuous PI: x = [v, integral of e]
        e = 20 - x[0]
        return [-0.05 * x[0] + 0.001 * (Kp * e + Ki * x[1]), e]
    ts, xc = rk4(f, [0.0, 0.0], 0.0, 60.0, 6000)
    gap = max(abs(vs[k] - xc[k * 10][0]) for k in range(601))
    tp, vp = peak([k * T for k in range(601)], vs)
    seen('pi gap', gap)
    seen('pi peak', vp)
    seen('pi peak t', tp)
    assert close(gap, 0.25, 0.005) and close(vp, 22.45, 0.01) and close(us[0], 10100, 1e-9) and close(us[-1], 1000, 1)
    s = Svg(760, 320, 'The car with the PI controller as code, u[k] = u[k-1] + 505 e[k] - 495 e[k-1], run every 0.1 s, '
                      'asked to go from 0 to 20 m/s. Left: the speed from the code (orange dots, every 2 s) lies on '
                      f'the continuous PI design (blue line), both peaking near 22.5 m/s; they never differ by more than {gap:.2f} m/s. Right: the '
                      'push the code computes, 10100 N on the first step, settling at 1000 N, the force that holds 20 m/s')
    pl = Plot(s, 60, 260, 320, 200, (0, 60), (0, 24))
    pl.axes(xt=(0, 20, 40, 60), yt=(0, 10, 20), xl='time (s)', yl='speed (m/s)')
    poly(pl, ts, [x[0] for x in xc], BLUE)
    for k in range(0, 601, 20):
        pl.dot(k * T, vs[k], ORANGE, 3.5)
    label(s, pl.X(58), pl.Y(8), 'line: continuous PI', BLUE, 11.5, 'end')
    label(s, pl.X(58), pl.Y(5), 'dots: the code', ORANGE, 11.5, 'end')
    pu = Plot(s, 450, 260, 280, 200, (0, 60), (0, 11000))
    pu.axes(xt=(0, 20, 40, 60), yt=(0, 1000, 5000, 10100), xl='time (s)', yl='push u[k] (N)')
    poly(pu, [k * T for k in range(600)], us, ORANGE)
    label(s, pu.X(4), pu.Y(10100) + 4, 'first step: 505 × 20 = 10100', ORANGE, 11.5, 'start')
    s.save('sweep-pi-code.svg', OUT)


def pend(c=0.0, w2=10.0):
    return lambda x: [x[1], -w2 * math.sin(x[0]) - c * x[1]]


def pendulum_nonlinear():
    out = {}
    for th in (0.3, 2.5):
        ts, xn = sim(pend(), [th, 0.0], 8.0, 8000)
        _, xl = sim(lambda x: [x[1], -10 * x[0]], [th, 0.0], 8.0, 8000)
        up_n = ups(ts, [x[1] for x in xn])
        out[th] = (ts, xn, xl, up_n[1] - up_n[0])
    Tl = 2 * math.pi / math.sqrt(10)
    T03, T25 = seen('T 0.3', out[0.3][3]), seen('T 2.5', out[2.5][3])
    assert close(Tl, 1.987, 0.001) and close(T03, 1.998, 0.003) and close(T25, 3.264, 0.003)
    s = Svg(780, 320, 'The pendulum x1 dot = x2, x2 dot = -10 sin x1 against its linearisation x2 dot = -10 x1. Left: '
                      'released from 0.3 rad the two curves almost coincide (periods 2.00 s and 1.99 s). Right: '
                      'released from 2.5 rad the real pendulum hangs near the top and swings with a period of 3.26 s, '
                      'while the linear model still says 1.99 s. Doubling the start no longer just doubles the motion')
    for i, th in enumerate((0.3, 2.5)):
        ts, xn, xl, T = out[th]
        pl = Plot(s, 60 + 380 * i, 250, 320, 180, (0, 8), (-th * 1.2, th * 1.2))
        pl.axes(xt=(0, 2, 4, 6, 8), yt=(-th, 0, th), xl='time (s)', yl='angle x₁ (rad)')
        s.line(pl.X(0), pl.Y(0), pl.X(8), pl.Y(0), GREY, 1)
        poly(pl, ts, [x[0] for x in xl], GREY, 2, '6 4')
        poly(pl, ts, [x[0] for x in xn], PURPLE, 2.6)
        label(s, 220 + 380 * i, 45, f'from {th} rad: period {T:.2f} s (linear 1.99 s)', PURPLE, 12.5)
    label(s, 400, 310, 'purple: the real pendulum    grey dashed: the linearised model', INK, 12)
    s.save('sweep-pendulum-nonlinear.svg', OUT)


def two_views():
    ts, xs = sim(pend(0.5), [2.0, 0.0], 10.0, 5000)
    assert close(xs[0][0], 2.0, 0) and abs(xs[-1][0]) < 0.05
    m = min(x[0] for x in xs)
    seen('two views min', m)
    assert close(m, -1.39, 0.01)
    s = Svg(780, 320, 'One motion, two views: the damped pendulum released from 2 rad. Left: the angle x1 (purple) and '
                      'speed x2 (orange) against time. Right: the same motion as one curve in the phase plane, x2 '
                      'against x1, spiralling into the origin. Time has gone; the shape of the motion is left, and '
                      'many starts can be drawn on one picture')
    pl = Plot(s, 60, 260, 320, 200, (0, 10), (-5, 5))
    pl.axes(xt=(0, 2, 4, 6, 8, 10), yt=(-4, -2, 0, 2, 4), xl='time (s)')
    s.line(pl.X(0), pl.Y(0), pl.X(10), pl.Y(0), GREY, 1)
    poly(pl, ts, [x[1] for x in xs], ORANGE)
    poly(pl, ts, [x[0] for x in xs], PURPLE, 2.8)
    label(s, 150, 40, 'angle x₁', PURPLE, 13)
    label(s, 260, 40, 'speed x₂', ORANGE, 13)
    pp = plane(s, 450, 280, 300, 230, (-2.5, 2.5), (-5, 5))
    path_xy(pp, xs, PURPLE, 2.4, arrow_at=0.05)
    pp.dot(2, 0, RED, 5)
    label(s, pp.X(2) + 38, pp.Y(0) + 20, 'start (2, 0)', RED, 11.5, 'end')
    s.save('sweep-two-views.svg', OUT)


def near_equilibrium():
    A = [[0.0, 1.0], [-10.0, -0.5]]
    s = Svg(780, 340, 'Why the linear catalogue matters. The damped pendulum (purple) and its linearisation at the bottom '
                      '(grey dashed), from the same starts. Left, close in (starts 0.2 from the origin): the two are '
                      'almost indistinguishable, both the same stable focus. Right, far out (starts 2.5 rad): they part '
                      'company, because sin x1 is no longer close to x1')
    gaps = []
    for i, (r, lim) in enumerate(((0.2, 0.3), (2.5, 3.2))):
        pp = plane(s, 60 + 380 * i, 300, 320, 240, (-lim, lim), (-lim * 3.6, lim * 3.6))
        for ang in (0, 2.1, 4.2):
            x0 = [r * math.cos(ang), r * 3.16 * math.sin(ang)]
            _, xn = sim(pend(0.5), x0, 6.0, 3000)
            _, xl = sim(lambda x: mv(A, x), x0, 6.0, 3000)
            path_xy(pp, xl, GREY, 2, '6 4')
            path_xy(pp, xn, PURPLE, 2.2, arrow_at=0.1)
            gaps.append(max(math.hypot(a[0] - b[0], (a[1] - b[1]) / 3.16) for a, b in zip(xn, xl)) / r)
        label(s, 220 + 380 * i, 45, ['close in: the two paths agree', 'far out: they part ways'][i], INK, 13)
    label(s, 390, 330, 'purple: the real pendulum     grey dashes: its simple straight-line version', INK, 12, 'middle', 'normal')
    seen('gap small', max(gaps[:3]))
    seen('gap big', max(gaps[3:]))
    assert max(gaps[:3]) < 0.01 and max(gaps[3:]) > 0.3
    s.save('sweep-near-equilibrium.svg', OUT)


def stable_node():
    l1, l2 = -1.0, -5.0                                   # slow, fast
    v1, v2 = (1.0, 1.0), (1.0, -1.0)
    M = [[v1[0], v2[0]], [v1[1], v2[1]]]
    Mi = [[0.5, 0.5], [0.5, -0.5]]
    A = [[sum(M[i][k] * [l1, l2][k] * Mi[k][j] for k in range(2)) for j in range(2)] for i in range(2)]
    assert A == [[-3.0, 2.0], [2.0, -3.0]]
    s = Svg(760, 380, 'A stable node: A = [-3 2; 2 -3], eigenvalues -1 (slow, eigenvector [1, 1], blue) and -5 (fast, '
                      '[1, -1], orange). Far from the origin the trajectories run parallel to the fast eigenvector, '
                      'because the fast part is large and changing quickly; close in they turn and enter tangent to the '
                      'slow eigenvector, because the fast part has already died')
    pp = plane(s, 60, 350, 400, 320, (-2, 2), (-2, 2), xl='x₁', yl='x₂')
    s.line(pp.X(-2), pp.Y(-2), pp.X(2), pp.Y(2), BLUE, 2, '7 4')
    s.line(pp.X(-2), pp.Y(2), pp.X(2), pp.Y(-2), ORANGE, 2, '7 4')
    for ang in range(0, 360, 30):
        x0 = [1.9 * math.cos(math.radians(ang + 15)), 1.9 * math.sin(math.radians(ang + 15))]
        _, xs = sim(lambda x: mv(A, x), x0, 6.0, 1200)
        path_xy(pp, xs, PURPLE, 1.8, arrow_at=0.02)
    late = mv([[math.exp(l1 * 4) * 0.5 + math.exp(l2 * 4) * 0.5, 0.5 * (math.exp(l1 * 4) - math.exp(l2 * 4))],
               [0.5 * (math.exp(l1 * 4) - math.exp(l2 * 4)), 0.5 * (math.exp(l1 * 4) + math.exp(l2 * 4))]], [1.0, 0.2])
    assert close(late[1] / late[0], 1.0, 1e-6)
    label(s, 490, 90, 'slow: λ = −1, [1, 1]', BLUE, 13, 'start')
    label(s, 490, 112, 'every path finishes along this line', BLUE, 12, 'start', 'normal')
    label(s, 490, 150, 'fast: λ = −5, [1, −1]', ORANGE, 13, 'start')
    label(s, 490, 172, 'far out, paths run beside this line', ORANGE, 12, 'start', 'normal')
    label(s, 490, 215, 'each path is a curve z₂ = C z₁⁵,', INK, 12, 'start', 'normal')
    label(s, 490, 233, 'which flattens onto the blue line', INK, 12, 'start', 'normal')
    s.save('sweep-stable-node.svg', OUT)


def jacobian_slopes():
    f = lambda x: -10 * math.sin(x)
    assert close(-10 * math.cos(0), -10, 1e-12) and close(-10 * math.cos(math.pi), 10, 1e-12)
    s = Svg(760, 300, 'The Jacobian entry for the pendulum is the slope of -10 sin x1. Purple: the restoring '
                      'acceleration -10 sin x1. At the bottom, x1 = 0, the tangent has slope -10 (green): pull back '
                      'towards the bottom, stable. At the top, x1 = pi, the tangent has slope +10 (red): push further '
                      'away, unstable. Close to each point the curve and its tangent agree; that is all linearisation uses')
    pl = Plot(s, 70, 250, 500, 200, (-1.2, 4.3), (-12, 12))
    pl.axes(xt=(-1, 0, 1, 2, 3.14, 4), yt=(-10, 0, 10), xl='angle x₁ (rad)', yl='−10 sin x₁')
    s.line(pl.X(-1.2), pl.Y(0), pl.X(4.3), pl.Y(0), GREY, 1)
    pl.curve(f, PURPLE, -1.2, 4.3, 200)
    pl.curve(lambda x: -10 * x, GREEN, -1.1, 1.1, 20, 2)
    pl.curve(lambda x: 10 * (x - math.pi), RED, math.pi - 1.1, math.pi + 1.1, 20, 2)
    pl.dot(0, 0, GREEN, 5)
    pl.dot(math.pi, 0, RED, 5)
    label(s, pl.X(-0.3), pl.Y(9), 'slope −10', GREEN, 12, 'end')
    label(s, pl.X(3.6), pl.Y(-9), 'slope +10', RED, 12, 'start')
    label(s, 590, 100, 'bottom: −10 cos 0 = −10', GREEN, 12.5, 'start')
    label(s, 590, 118, 'pulled back: stable', GREEN, 11.5, 'start', 'normal')
    label(s, 590, 160, 'top: −10 cos π = +10', RED, 12.5, 'start')
    label(s, 590, 178, 'pushed away: unstable', RED, 11.5, 'start', 'normal')
    s.save('sweep-jacobian-slopes.svg', OUT)


def pendulum_two_eq():
    for x0, want in (([0.0, 0.0], (-0.25, 3.152)), ([math.pi, 0.0], (2.922, -3.422))):
        A = [[0.0, 1.0], [-10 * math.cos(x0[0]), -0.5]]
        r = sorted(roots(charpoly(A)), key=lambda z: (z.imag, z.real))
        if x0[0] == 0:
            assert close(r[1].real, want[0], 1e-6) and close(abs(r[1].imag), want[1], 0.001)
        else:
            rr = sorted(z.real for z in r)
            assert close(rr[1], want[0], 0.001) and close(rr[0], want[1], 0.001)
    lp, lm = 2.922, -3.422
    s = Svg(780, 380, 'The damped pendulum near its two equilibria. Around the bottom (0, 0) the trajectories spiral in: '
                      'a stable focus, eigenvalues -0.25 plus or minus 3.15j. Around the top (pi, 0) they form a saddle: '
                      'only the two starts on the incoming line (slope -3.42, green) reach the top; everything else is '
                      'thrown off along the outgoing line (slope 2.92, red)')
    pa = plane(s, 50, 340, 320, 270, (-1, 1), (-3.5, 3.5))
    for ang in (0.3, 2.0, 3.6, 5.0):
        _, xs = sim(pend(0.5), [0.9 * math.cos(ang), 3.2 * math.sin(ang)], 12.0, 4000)
        path_xy(pa, xs, PURPLE, 1.8, arrow_at=0.03)
    label(s, 210, 50, 'bottom (0, 0): stable focus', GREEN, 13)
    pb = plane(s, 430, 340, 320, 270, (math.pi - 1, math.pi + 1), (-3.5, 3.5), xl='x₁', yl='')
    label(s, 422, 82, 'x₂', GREY, 12, 'end')
    for sg in (1, -1):
        s.line(pb.X(math.pi), pb.Y(0), pb.X(math.pi + sg * 1), pb.Y(sg * lp), RED, 2, '6 4')
        s.line(pb.X(math.pi), pb.Y(0), pb.X(math.pi + sg * 1), pb.Y(sg * lm), GREEN, 2, '6 4')
    for dx, dv in ((0.6, -1.5), (-0.6, 1.5), (0.6, -2.6), (-0.6, 2.6), (0.9, -0.5), (-0.9, 0.5)):
        _, xs = sim(pend(0.5), [math.pi + dx, dv], 3.0, 1500)
        path_xy(pb, xs, PURPLE, 1.8, arrow_at=0.1)
    pb.dot(math.pi, 0, RED, 5)
    label(s, 590, 50, 'top (π, 0): saddle', RED, 13)
    label(s, pb.X(math.pi + 0.55), pb.Y(2.9), 'out: 2.92', RED, 11.5, 'start')
    label(s, pb.X(math.pi - 0.5), pb.Y(3.1), 'in: −3.42', GREEN, 11.5, 'start')
    s.save('sweep-pendulum-two-eq.svg', OUT)


def tunnel_h(x):
    return 17.76 * x - 103.79 * x ** 2 + 229.62 * x ** 3 - 226.31 * x ** 4 + 83.72 * x ** 5


def tunnel_load():
    load = lambda x: (1.2 - x) / 1.5
    eq = []
    xs = [i / 20000 for i in range(20001)]
    for a, b in zip(xs, xs[1:]):
        if (tunnel_h(a) - load(a)) * (tunnel_h(b) - load(b)) <= 0:
            eq.append(a)
    assert len(eq) == 3
    want = [(0.063, 0.758), (0.285, 0.610), (0.884, 0.210)]
    for x, (wx, wy) in zip(eq, want):
        assert close(x, wx, 0.001) and close(load(x), wy, 0.001)
    s = Svg(760, 320, 'Where the tunnel-diode circuit can rest. Purple: the diode current h(x1), which rises, falls and '
                      'rises again. Orange: the line x2 = (1.2 - x1)/1.5 from the source and resistor. An equilibrium '
                      'needs both derivatives zero, so x2 = h(x1) and x2 = (1.2 - x1)/1.5: the three crossings, '
                      'Q1 = (0.063, 0.758), Q2 = (0.285, 0.610) and Q3 = (0.884, 0.210)')
    pl = Plot(s, 70, 270, 480, 220, (0, 1.1), (0, 1.1))
    pl.axes(xt=(0, 0.2, 0.4, 0.6, 0.8, 1.0), yt=(0, 0.5, 1.0), xl='capacitor voltage x₁ (V)', yl='current (mA)')
    hx = [x for x in (i / 1000 for i in range(1100)) if tunnel_h(x) <= 1.1]
    poly(pl, hx, [tunnel_h(x) for x in hx], PURPLE)
    pl.curve(load, ORANGE, 0, 1.1, 20)
    for i, (x, col) in enumerate(zip(eq, (GREEN, RED, GREEN))):
        pl.dot(x, load(x), col, 5.5)
        label(s, pl.X(x) + 8, pl.Y(load(x)) - 8, f'Q{i + 1}', col, 13, 'start')
    label(s, 575, 100, 'x₁ stops changing: x₂ = h(x₁)', PURPLE, 12.5, 'start')
    label(s, 575, 125, 'x₂ stops changing:', ORANGE, 12.5, 'start')
    label(s, 575, 143, 'x₂ = (1.2 − x₁)/1.5', ORANGE, 12.5, 'start')
    label(s, 575, 185, 'three crossings,', INK, 12, 'start', 'normal')
    label(s, 575, 203, 'three equilibria', INK, 12, 'start', 'normal')
    s.save('sweep-tunnel-load.svg', OUT)


def vdp(mu=1.0):
    return lambda x: [x[1], mu * (1 - x[0] ** 2) * x[1] - x[0]]


def limit_cycle():
    ts, xa = sim(vdp(), [0.1, 0.0], 40.0, 8000)
    _, xb = sim(vdp(), [3.5, 2.5], 40.0, 8000)
    u = ups(ts, [x[0] for x in xa])
    T = seen('vdp T', u[-1] - u[-2])
    amp = seen('vdp amp', max(x[0] for x in xa[6000:]))
    assert close(T, 6.66, 0.01) and close(amp, 2.01, 0.01)
    s = Svg(780, 340, 'A limit cycle: the Van der Pol oscillator x1 dot = x2, x2 dot = (1 - x1²) x2 - x1. Left: a start '
                      'near the origin (purple) spirals out and a start far away (orange) spirals in; both end on the '
                      'same closed orbit (green), amplitude 2.01. Right: x1 against time from the small start: it grows, '
                      'then repeats exactly every 6.66 s, x(t + T) = x(t)')
    pp = plane(s, 50, 310, 330, 260, (-3, 4), (-3.5, 3.5))
    path_xy(pp, xa[:4000], PURPLE, 1.8, arrow_at=0.2)
    path_xy(pp, xb[:3000], ORANGE, 1.8, arrow_at=0.05)
    path_xy(pp, xa[6500:], GREEN, 3.2)                   # 7.5 s: a bit more than one full turn
    label(s, pp.X(1.4), pp.Y(-2.6), 'the limit cycle', GREEN, 12, 'start')
    label(s, pp.X(1.4), pp.Y(-3.1), 'both starts end on it', INK, 12, 'start', 'normal')
    pl = Plot(s, 450, 250, 300, 180, (0, 40), (-3.4, 2.5))
    pl.axes(xt=(0, 10, 20, 30, 40), yt=(-2, 0, 2), xl='time (s)', yl='x₁')
    s.line(pl.X(0), pl.Y(0), pl.X(40), pl.Y(0), GREY, 1)
    poly(pl, ts, [x[0] for x in xa], PURPLE, 2)
    s.line(pl.X(u[-2]), pl.Y(-2.4), pl.X(u[-1]), pl.Y(-2.4), BLUE, 2)
    label(s, pl.X((u[-2] + u[-1]) / 2), pl.Y(-2.4) + 16, f'T = {T:.2f} s', BLUE, 11.5)
    s.save('sweep-limit-cycle.svg', OUT)


def fragile_centre():
    s = Svg(780, 300, 'Why a linear oscillator is fragile. Left: the centre x1 dot = x2, x2 dot = -x1 has a closed orbit '
                      'for every size. Middle: change the friction by -0.05 and the state slowly spirals out. Right: '
                      'change it by +0.05 and the state slowly spirals in. Either way, no closed orbit is left')
    pa = plane(s, 20, 280, 230, 230, (-2, 2), (-2, 2))
    for r in (0.5, 1.0, 1.5):
        ts, xs = sim(lambda x: [x[1], -x[0]], [r, 0.0], 2 * math.pi, 600)
        assert close(xs[-1][0], r, 1e-6) and abs(xs[-1][1]) < 1e-6
        path_xy(pa, xs, PURPLE, 2.2, arrow_at=0.3)
    label(s, 135, 28, 'no friction: a loop for every size', PURPLE, 12.5)
    for ox, c, r0, col, text in ((275, 0.05, 0.5, RED, 'friction −0.05: spirals out'),
                                 (530, -0.05, 1.7, BLUE, 'friction +0.05: spirals in')):
        pb = plane(s, ox, 280, 230, 230, (-2, 2), (-2, 2))
        _, xs = sim(lambda x: [x[1], -x[0] + c * x[1]], [r0, 0.0], 40.0, 4000)
        assert close(math.hypot(*xs[-1]), r0 * math.exp(c / 2 * 40), 0.08)
        path_xy(pb, xs, col, 1.8, arrow_at=0.55)
        pb.dot(r0, 0, INK, 4)
        label(s, ox + 115, 28, text, col, 12.5)
    s.save('sweep-fragile-centre.svg', OUT)


def shoelace(pts):
    return 0.5 * abs(sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(pts, pts[1:] + pts[:1])))


def divergence_area():
    A = [[0.0, 1.0], [-2.0, -1.0]]
    sq = []
    for i in range(41):
        sq.append([-0.25 + i * 0.0125, -0.25])
    for i in range(1, 41):
        sq.append([0.25, -0.25 + i * 0.0125])
    for i in range(1, 41):
        sq.append([0.25 - i * 0.0125, 0.25])
    for i in range(1, 40):
        sq.append([-0.25, 0.25 - i * 0.0125])
    sq = [[1.0 + p[0], p[1]] for p in sq]
    shapes = {0: sq}
    for t in (1.0, 2.0):
        shapes[t] = [sim(lambda x: mv(A, x), p, t, 200)[1][-1] for p in sq]
    a0, a1, a2 = (shoelace(shapes[k]) for k in (0, 1.0, 2.0))
    assert close(a0, 0.25, 1e-9) and close(a1 / a0, math.exp(-1), 1e-4) and close(a2 / a0, math.exp(-2), 1e-4)
    s = Svg(760, 340, 'What divergence measures. A square patch of starts, area 0.25, flowed forward under x1 dot = x2, '
                      'x2 dot = -2x1 - x2, whose divergence (the trace) is -1 everywhere. After 1 s the patch has area '
                      '0.092 (e^-1 of the start), after 2 s 0.034 (e^-2). A closed orbit would have to carry the region '
                      'inside it round and back to itself with the same area, so a divergence that never changes sign '
                      'rules it out')
    pp = plane(s, 60, 310, 420, 270, (-1.2, 1.4), (-1.5, 1.0))
    for k, col in ((0, BLUE), (1.0, GREEN), (2.0, ORANGE)):
        pts = shapes[k]
        d = 'M ' + ' L '.join(f'{pp.X(p[0]):.1f} {pp.Y(p[1]):.1f}' for p in pts) + ' Z'
        s.add(f'<path d="{d}" fill="{col}" fill-opacity="0.3" stroke="{col}" stroke-width="1.8"/>')
    label(s, pp.X(1.0), pp.Y(0.25) - 8, 't = 0: 0.25', BLUE, 12)
    c1 = [sum(p[i] for p in shapes[1.0]) / len(sq) for i in range(2)]
    c2 = [sum(p[i] for p in shapes[2.0]) / len(sq) for i in range(2)]
    label(s, pp.X(c1[0]) + 44, pp.Y(c1[1]) + 6, f't = 1 s: {a1:.3f}', GREEN, 12, 'start')
    label(s, pp.X(c2[0]), pp.Y(c2[1]) + 34, f't = 2 s: {a2:.3f}', ORANGE, 12)
    label(s, 510, 100, 'divergence = −1 everywhere', INK, 12.5, 'start')
    label(s, 510, 122, 'each second, 0.37 of it is left', INK, 12, 'start', 'normal')
    label(s, 510, 165, 'a closed orbit would bring', GREY, 12, 'start', 'normal')
    label(s, 510, 183, 'its inside back unchanged:', GREY, 12, 'start', 'normal')
    label(s, 510, 201, 'impossible if the area', GREY, 12, 'start', 'normal')
    label(s, 510, 219, 'always shrinks', GREY, 12, 'start', 'normal')
    s.save('sweep-divergence-area.svg', OUT)


def bendixson_examples():
    s = Svg(780, 330, 'Bendixson on two examples. Left: linear systems. With trace 0 (x2 dot = -x1) the orbits close '
                      '(purple); with trace -0.4 (x2 dot = -x1 - 0.4 x2) the divergence is -0.4 everywhere and the same '
                      'start spirals in (orange): no periodic solution. Right: the divergence 4x1² + 4x2² of the '
                      'nonlinear example, darker where it is bigger: zero only at the origin, positive everywhere else, so no closed orbit '
                      'can exist anywhere')
    pa = plane(s, 60, 300, 300, 240, (-1.5, 1.5), (-1.5, 1.5))
    _, xc = sim(lambda x: [x[1], -x[0]], [1.2, 0.0], 2 * math.pi, 600)
    _, xd = sim(lambda x: [x[1], -x[0] - 0.4 * x[1]], [1.2, 0.0], 15.0, 1500)
    assert close(xc[-1][0], 1.2, 1e-6) and math.hypot(*xd[-1]) < 0.06
    path_xy(pa, xc, PURPLE, 2.4, arrow_at=0.3)
    path_xy(pa, xd, ORANGE, 1.8, arrow_at=0.6)
    label(s, 210, 22, 'a + d = 0: it closes', PURPLE, 12.5)
    label(s, 210, 40, 'a + d = −0.4: it spirals in', ORANGE, 12.5)
    pb = plane(s, 450, 300, 280, 240, (-1.5, 1.5), (-1.5, 1.5))
    n = 24
    for i in range(n):
        for j in range(n):
            a, b = -1.5 + (i + 0.5) * 3 / n, -1.5 + (j + 0.5) * 3 / n
            s.rect(pb.X(a) - 5.9, pb.Y(b) - 5.05, 11.8, 10.1, RED, opacity=round(0.6 * (4 * a * a + 4 * b * b) / 18, 3))
    for a, b in ((1, 0), (1, 1), (-0.5, 0.5), (-1, -1)):
        pb.dot(a, b, INK, 3)
        label(s, pb.X(a) + 7, pb.Y(b) - 7, f'{4 * a * a + 4 * b * b:g}', INK, 12.5, 'start')
    pb.dot(0, 0, INK, 4)
    label(s, pb.X(0) + 7, pb.Y(0) + 16, '0', INK, 12.5, 'start')
    label(s, 590, 40, 'divergence = 4x₁² + 4x₂²', RED, 12.5)
    s.save('sweep-bendixson-examples.svg', OUT)


def ct_dt_equilibrium():
    s = Svg(760, 300, 'Equilibria in continuous and discrete time. Left: x dot = -0.7x, a smooth curve from 1 into 0; '
                      'started at 0 it stays at 0 (f(0) = 0). Right: x(k+1) = 0.5 x(k), dots halving from 1 towards 0; '
                      'started at 0 it stays at 0 (f(0) = 0, the next state equals the present one). In both, the '
                      'equilibrium is where the motion stops')
    pa = Plot(s, 60, 250, 300, 190, (0, 6), (-0.1, 1.1))
    pa.axes(xt=(0, 2, 4, 6), yt=(0, 0.5, 1), xl='time t', yl='x(t)')
    pa.curve(lambda t: math.exp(-0.7 * t), PURPLE, 0, 6, 150)
    s.line(pa.X(0), pa.Y(0), pa.X(6), pa.Y(0), GREEN, 3)
    label(s, 210, 45, 'CT: ẋ = −0.7x', PURPLE, 13)
    pb = Plot(s, 440, 250, 300, 190, (0, 6), (-0.1, 1.1))
    pb.axes(xt=(0, 2, 4, 6), yt=(0, 0.5, 1), xl='step k', yl='x(k)')
    for k in range(7):
        pb.dot(k, 0.5 ** k, ORANGE, 5)
        pb.dot(k, 0, GREEN, 4)
    assert 0.5 ** 6 == 0.015625
    label(s, 590, 45, 'DT: x(k+1) = 0.5x(k)', ORANGE, 13)
    label(s, 400, 292, 'green: started at the equilibrium 0, it stays there', GREEN, 12)
    s.save('sweep-ct-dt-equilibrium.svg', OUT)


def penV(x, w2=10.0):
    return 0.5 * x[1] ** 2 + w2 * (1 - math.cos(x[0]))


def vdot_along():
    ts, xs = sim(pend(0.5), [2.0, 0.0], 10.0, 10000)
    V = [penV(x) for x in xs]
    h = ts[1] - ts[0]
    err = max(abs((V[i + 1] - V[i - 1]) / (2 * h) - (-0.5 * xs[i][1] ** 2)) for i in range(1, len(V) - 1, 50))
    assert err < 1e-4 and close(V[0], 10 * (1 - math.cos(2)), 1e-12)
    seen('V0', V[0])
    assert close(V[0], 14.16, 0.01)
    s = Svg(780, 320, 'The derivative along trajectories, on the damped pendulum with V = x2²/2 + 10(1 - cos x1). Left: '
                      'level curves of V and the trajectory from (2, 0), crossing them inwards. Right: V along the '
                      'trajectory (purple) falling from 14.16, and its slope worked out two ways: by differentiating '
                      'the curve, and from the formula V dot = -0.5 x2² at each state (orange dots). They agree, without '
                      'ever solving for the trajectory\'s formula')
    pp = plane(s, 50, 290, 330, 230, (-2.5, 2.5), (-5, 5))
    for c in (2, 6, 10, 14.16):
        contour(pp, lambda a, b: penV([a, b]), c, BLUE, 1.2)
    path_xy(pp, xs, PURPLE, 2.2, arrow_at=0.02)
    label(s, pp.X(2.0), pp.Y(4.6), 'level curves of V', BLUE, 11.5, 'middle')
    pl = Plot(s, 460, 250, 290, 180, (0, 10), (-11, 15))
    pl.axes(xt=(0, 2, 4, 6, 8, 10), yt=(-10, -5, 0, 5, 10, 14.16), xl='time (s)')
    s.line(pl.X(0), pl.Y(0), pl.X(10), pl.Y(0), GREY, 1)
    poly(pl, ts, V, PURPLE, 2.6)
    poly(pl, ts, [-0.5 * x[1] ** 2 for x in xs], GREY, 1.5)
    for i in range(50, 10000, 400):
        pl.dot(ts[i], (V[i + 1] - V[i - 1]) / (2 * h), ORANGE, 3)
    label(s, pl.X(3), pl.Y(11), 'V(t)', PURPLE, 12, 'start')
    label(s, pl.X(3.2), pl.Y(-8.5), 'V̇ = −0.5x₂² (grey)', GREY, 11, 'start')
    label(s, pl.X(3.2), pl.Y(-8.5) + 14, 'slope of V(t) (dots)', ORANGE, 11, 'start')
    s.save('sweep-vdot-along.svg', OUT)


def energy_levels():
    ts, xs = sim(pend(0.0), [1.5, 0.0], 6.0, 6000)
    V = [penV(x) for x in xs]
    drift = max(abs(v - V[0]) for v in V)
    assert drift < 1e-6
    s = Svg(760, 330, 'The frictionless pendulum and its energy V = x2²/2 + 10(1 - cos x1) (with M R² = 1). Left: the '
                      'level curves of V, and a simulated trajectory from (1.5, 0): it runs exactly along the level '
                      'curve V = 9.29 and closes. Right: V along it stays at 9.29 to within a millionth: V dot = 0, '
                      'stable but not asymptotically stable')
    pp = plane(s, 50, 300, 360, 250, (-3.5, 3.5), (-7, 7))
    for c in (2, 5, 9.29, 15, 20, 25):
        contour(pp, lambda a, b: penV([a, b]), c, BLUE if c != 9.29 else GREEN, 1.2 if c != 9.29 else 1)
    path_xy(pp, xs, PURPLE, 3, arrow_at=0.1)
    assert close(V[0], 10 * (1 - math.cos(1.5)), 1e-12) and close(V[0], 9.29, 0.005)
    pl = Plot(s, 480, 250, 260, 180, (0, 6), (0, 12))
    pl.axes(xt=(0, 2, 4, 6), yt=(0, 9.29, 12), xl='time (s)', yl='V along the motion')
    poly(pl, ts, V, PURPLE, 3)
    label(s, pl.X(3), pl.Y(9.29) + 18, 'flat: V̇ = 0', PURPLE, 12)
    s.save('sweep-energy-levels.svg', OUT)


def radially_unbounded():
    s = Svg(780, 320, 'Radially unbounded or not. Left: V = x1² + x2², level curves are closed circles at every level, '
                      'so a trajectory that keeps lowering V is trapped. Right: V = x1² + x2²/(1 + x2²). Level 0.5 is '
                      'closed, but levels 1 and above are open: they run off to infinity in the x2 direction, so a '
                      'trajectory can lower V and still escape')
    pa = plane(s, 60, 290, 300, 240, (-2.5, 2.5), (-4, 4))
    pb = plane(s, 440, 290, 300, 240, (-2.5, 2.5), (-4, 4))
    for c, col in ((0.5, GREEN), (1.0, ORANGE), (2.0, RED)):
        contour(pa, lambda a, b: a * a + b * b, c, col, 2)
        if c < 1:
            contour(pb, lambda a, b: a * a + b * b / (1 + b * b), c, col, 2)
        else:
            for sg in (1, -1):
                ys = [-4 + 8 * i / 400 for i in range(401)]
                xx = [sg * math.sqrt(c - y * y / (1 + y * y)) for y in ys]
                poly(pb, xx, ys, col, 2)
        assert c < 1 or all(c - y * y / (1 + y * y) > 0 for y in (-1e6, 0, 1e6))
    label(s, 210, 40, 'x₁² + x₂²: every level closed', GREEN, 12.5)
    label(s, 590, 40, 'x₁² + x₂²/(1 + x₂²): levels ≥ 1 open', RED, 12.5)
    for c, col, y in ((0.5, GREEN, 60), (1.0, ORANGE, 78), (2.0, RED, 96)):
        label(s, 750, y + 160, f'V = {c:g}', col, 11.5, 'end')
    s.save('sweep-radially-unbounded.svg', OUT)


def lasalle_flats():
    ts, xs = sim(pend(0.5), [2.0, 0.0], 12.0, 12000)
    V = [penV(x) for x in xs]
    flats = [ts[i] for i in range(1, len(xs)) if xs[i - 1][1] * xs[i][1] < 0]
    assert all(V[i] <= V[i - 1] + 1e-12 for i in range(1, len(V)))
    assert len(flats) >= 5
    s = Svg(760, 320, 'LaSalle on the damped pendulum from 2 rad. The energy V never rises, but its slope -0.5 x2² is '
                      'zero at every instant the pendulum stops at the end of a swing (orange dots). Each stop lasts an '
                      'instant only: gravity starts it moving again, the energy falls again, and the only place it can '
                      'finally rest is the bottom')
    pl = Plot(s, 70, 260, 500, 210, (0, 12), (0, 15))
    pl.axes(xt=(0, 2, 4, 6, 8, 10, 12), yt=(0, 5, 10, 14.16), xl='time (s)', yl='energy V')
    poly(pl, ts, V, PURPLE, 3)
    for t in flats:
        i = min(range(len(ts)), key=lambda k: abs(ts[k] - t))
        pl.dot(t, V[i], ORANGE, 4.5)
    label(s, 590, 100, 'orange: x₂ = 0,', ORANGE, 12.5, 'start')
    label(s, 590, 118, 'so V̇ = 0 there', ORANGE, 12.5, 'start')
    label(s, 590, 158, 'flat for an instant,', INK, 12, 'start', 'normal')
    label(s, 590, 176, 'then falling again', INK, 12, 'start', 'normal')
    s.save('sweep-lasalle-flats.svg', OUT)


def better_V():
    f = pend(1.0, 1.0)
    ts, xs = sim(f, [1.0, 0.0], 10.0, 10000)
    E = [0.5 * x[1] ** 2 + (1 - math.cos(x[0])) for x in xs]
    W = [0.5 * x[1] ** 2 + 0.5 * (x[0] + x[1]) ** 2 + 2 * (1 - math.cos(x[0])) for x in xs]
    h = ts[1] - ts[0]
    dW = [(W[i + 1] - W[i - 1]) / (2 * h) for i in range(1, len(W) - 1)]
    form = [-(x[1] ** 2 + x[0] * math.sin(x[0])) for x in xs[1:-1]]
    assert max(abs(a - b) for a, b in zip(dW, form)) < 1e-4
    assert max(dW[:-1]) < 0
    dE = [-(x[1] ** 2) for x in xs]
    assert any(abs(v) < 1e-6 for v in dE[1:])
    s = Svg(760, 320, 'Two Lyapunov functions for the damped pendulum (D = 1, g/R = 1) from 1 rad. The energy (orange) '
                      'has a moment with zero slope, when the pendulum stops at the end of a swing, so on its own it only '
                      'proves stability. The better V = x2²/2 + (x1 + x2)²/2 + 2(1 - cos x1) (purple) falls at every '
                      'instant, with slope -(x2² + x1 sin x1): asymptotic stability, no LaSalle needed')
    pl = Plot(s, 70, 260, 500, 210, (0, 10), (0, 1.6))
    pl.axes(xt=(0, 2, 4, 6, 8, 10), yt=(0, 0.5, 1, 1.5), xl='time (s)', yl='V along the motion')
    poly(pl, ts, E, ORANGE, 2.5)
    poly(pl, ts, W, PURPLE, 3)
    i0 = next(i for i in range(1, len(xs)) if xs[i - 1][1] * xs[i][1] < 0)
    pl.dot(ts[i0], E[i0], RED, 5)
    label(s, pl.X(ts[i0]) + 8, pl.Y(E[i0]) - 10, 'energy: flat here', RED, 11.5, 'start')
    label(s, 590, 100, 'energy: V̇ = −x₂²', ORANGE, 12.5, 'start')
    label(s, 590, 118, 'zero when x₂ = 0', ORANGE, 11.5, 'start', 'normal')
    label(s, 590, 158, 'better V:', PURPLE, 12.5, 'start')
    label(s, 590, 176, 'V̇ = −(x₂² + x₁ sin x₁)', PURPLE, 11.5, 'start', 'normal')
    label(s, 590, 194, 'negative at every instant', PURPLE, 11.5, 'start', 'normal')
    s.save('sweep-better-v.svg', OUT)


def region_attraction():
    f = lambda x: [-x[0] + x[0] ** 3]
    s = Svg(760, 320, 'The region of attraction of x dot = -x + x³. Left: the rate f(x) = -x + x³ with its three '
                      'equilibria: 0 stable, plus and minus 1 unstable; arrows show the direction of motion. Right: '
                      'starts at 0.9, 0.5, -0.5 and -0.95 all drain to 0; starts at 1.05 and -1.05 run away. V = x² '
                      'falls exactly on -1 < x < 1, the region of attraction')
    pa = Plot(s, 60, 250, 300, 190, (-1.5, 1.5), (-1.2, 1.2))
    pa.axes(xt=(-1, 0, 1), yt=(-1, 0, 1), xl='x', yl='ẋ = −x + x³')
    s.line(pa.X(-1.5), pa.Y(0), pa.X(1.5), pa.Y(0), GREY, 1)
    pa.curve(lambda x: -x + x ** 3, PURPLE, -1.42, 1.42, 200)
    for x, col in ((0, GREEN), (1, RED), (-1, RED)):
        pa.dot(x, 0, col, 5.5)
    for a, b in ((-0.85, -0.3), (0.85, 0.3), (1.15, 1.45), (-1.15, -1.45)):
        arrow(s, pa.X(a), pa.Y(0) + 14, pa.X(b), pa.Y(0) + 14, ORANGE, 2)
    pb = Plot(s, 440, 250, 300, 190, (0, 4), (-1.6, 1.6))
    pb.axes(xt=(0, 1, 2, 3, 4), yt=(-1, 0, 1), xl='time', yl='x(t)')
    s.line(pb.X(0), pb.Y(1), pb.X(4), pb.Y(1), RED, 1, '4 3')
    s.line(pb.X(0), pb.Y(-1), pb.X(4), pb.Y(-1), RED, 1, '4 3')
    for x0 in (0.9, 0.5, -0.5, -0.95, 1.05, -1.05):
        t1 = 4.0 if abs(x0) < 1 else 1.1                  # outside, x blows up at t = -ln(1 - 1/x0²)/2 = 1.19 s
        ts, xs = rk4(lambda t, x: f(x), [x0], 0.0, t1, int(t1 * 1000))
        ys = [x[0] for x in xs]
        keep = [i for i, y in enumerate(ys) if abs(y) <= 1.6]
        poly(pb, [ts[i] for i in keep], [ys[i] for i in keep], GREEN if abs(x0) < 1 else RED, 2.2)
        if abs(x0) < 1:
            assert all(abs(b) < abs(a) for a, b in zip(ys, ys[1:])) and abs(ys[-1]) < 0.3
        else:
            assert abs(ys[keep[-1]]) > 1.5 and close(-math.log(1 - 1 / x0 ** 2) / 2, 1.19, 0.005)
    label(s, pb.X(4), pb.Y(1) - 6, '+1', RED, 11, 'end')
    s.save('sweep-region-attraction.svg', OUT)


def dt_lyapunov():
    x = [1.0, 0.5]
    pts, Vs = [list(x)], [x[0] ** 2 + x[1] ** 2]
    for _ in range(20):
        d = 1 + x[1] ** 2
        x = [x[1] / d, x[0] / d]
        pts.append(list(x))
        Vs.append(x[0] ** 2 + x[1] ** 2)
    for a, b, p in zip(Vs, Vs[1:], pts):
        assert close(b - a, a * (1 / (1 + p[1] ** 2) ** 2 - 1), 1e-12) and b <= a + 1e-15
    seen('dt V', Vs[:6])
    assert Vs[0] == 1.25 and close(Vs[1], 0.8, 1e-12) and close(Vs[2], 0.297, 0.0005) and close(Vs[3], 0.265, 0.0005)
    s = Svg(760, 320, 'MIT example 13.7 iterated from (1, 0.5). Left: the states, joined in order, jumping back and forth '
                      'as x1 and x2 trade places, each step closer in. Right: V = x1² + x2² at each step: 1.25, then 0.8, '
                      '0.297, 0.265 and on down. Every step V(next) - V(now) = V(now)[1/(1 + x2²)² - 1] is zero or negative')
    pp = plane(s, 60, 280, 300, 230, (-0.1, 1.1), (-0.1, 0.9))
    d = 'M ' + ' L '.join(f'{pp.X(p[0]):.1f} {pp.Y(p[1]):.1f}' for p in pts)
    s.path(d, GREY, 1, dash='3 3')
    for i, p in enumerate(pts):
        pp.dot(p[0], p[1], PURPLE if i else RED, 4.5 if i else 6)
    label(s, pp.X(1), pp.Y(0.5) - 12, 'start (1, 0.5)', RED, 11.5)
    pb = Plot(s, 450, 250, 290, 190, (-0.5, 10.5), (0, 1.4))
    pb.axes(xt=(0, 2, 4, 6, 8, 10), yt=(0, 0.5, 0.8, 1.25), xl='step k', yl='V = x₁² + x₂²')
    for k, v in enumerate(Vs[:11]):
        s.rect(pb.X(k - 0.3), pb.Y(v), pb.X(0.6) - pb.X(0), pb.Y(0) - pb.Y(v), BLUE, opacity=0.55)
    s.save('sweep-dt-lyapunov.svg', OUT)


def lyap_solve2(A, Q=((1, 0), (0, 1))):
    """Solve A^T P + P A = -Q for 2x2 symmetric P (unknowns p1, p2, p3) by Cramer."""
    a, b, c, d = A[0][0], A[0][1], A[1][0], A[1][1]
    M = [[2 * a, 2 * c, 0], [b, a + d, c], [0, 2 * b, 2 * d]]
    r = [-Q[0][0], -Q[0][1], -Q[1][1]]
    det3 = lambda m: (m[0][0] * (m[1][1] * m[2][2] - m[1][2] * m[2][1]) - m[0][1] * (m[1][0] * m[2][2] - m[1][2] * m[2][0])
                      + m[0][2] * (m[1][0] * m[2][1] - m[1][1] * m[2][0]))
    D = det3(M)
    sol = []
    for j in range(3):
        mj = [row[:] for row in M]
        for i in range(3):
            mj[i][j] = r[i]
        sol.append(det3(mj) / D)
    return [[sol[0], sol[1]], [sol[1], sol[2]]]


def quad(P, x):
    return P[0][0] * x[0] ** 2 + 2 * P[0][1] * x[0] * x[1] + P[1][1] * x[1] ** 2


A_L = [[0.0, 1.0], [-1.0, -1.0]]


def lyap_bowl():
    P = lyap_solve2(A_L)
    assert close(P[0][0], 1.5, 1e-12) and close(P[0][1], 0.5, 1e-12) and close(P[1][1], 1.0, 1e-12)
    ts, xs = sim(lambda x: mv(A_L, x), [2.0, 0.0], 10.0, 4000)
    V = [quad(P, x) for x in xs]
    assert all(b < a for a, b in zip(V, V[1:]))
    s = Svg(760, 340, 'A quadratic Lyapunov function for x dot = Ax with A = [0 1; -1 -1]. Solving PA + A^T P = -I gives '
                      'V = 1.5 x1² + x1 x2 + x2². The blue ellipses join points of equal energy. The path from (2, 0) crosses '
                      'every ellipse inwards, because V dot = -(x1² + x2²) is negative everywhere except the origin')
    pp = plane(s, 60, 310, 420, 270, (-2.5, 2.5), (-2.2, 2.2))
    for c in (0.5, 1.5, 3, 6):
        contour(pp, lambda a, b: quad(P, [a, b]), c, BLUE, 1.4)
    path_xy(pp, xs, PURPLE, 2.6, arrow_at=0.05)
    pp.dot(2, 0, RED, 5)
    label(s, 510, 100, 'blue: equal energy', BLUE, 13, 'start')
    label(s, 510, 120, 'V = 1.5x₁² + x₁x₂ + x₂²', BLUE, 12, 'start', 'normal')
    label(s, 510, 160, 'purple: the real path', PURPLE, 13, 'start')
    label(s, 510, 180, 'it crosses every ellipse', PURPLE, 12, 'start', 'normal')
    label(s, 510, 198, 'inwards, so V only falls', PURPLE, 12, 'start', 'normal')
    label(s, 510, 238, 'V̇ = −(x₁² + x₂²)', INK, 12.5, 'start')
    s.save('sweep-lyap-bowl.svg', OUT)


def lyap_integral():
    P = lyap_solve2(A_L)
    ts, c1 = sim(lambda x: mv(A_L, x), [1.0, 0.0], 15.0, 6000)    # columns of e^{At}
    _, c2 = sim(lambda x: mv(A_L, x), [0.0, 1.0], 15.0, 6000)
    h = ts[1] - ts[0]
    acc, run = [[0.0, 0.0], [0.0, 0.0]], {(0, 0): [], (0, 1): [], (1, 1): []}
    for k in range(len(ts)):
        E = [[c1[k][0], c2[k][0]], [c1[k][1], c2[k][1]]]   # e^{At}
        G = [[sum(E[m][i] * E[m][j] for m in range(2)) for j in range(2)] for i in range(2)]   # E^T E (Q = I)
        w = h * (0.5 if k in (0, len(ts) - 1) else 1)
        for key in run:
            acc[key[0]][key[1]] += w * G[key[0]][key[1]]
            run[key].append(acc[key[0]][key[1]])
    for key, target in (((0, 0), 1.5), ((0, 1), 0.5), ((1, 1), 1.0)):
        assert close(run[key][-1], target, 1e-4) and close(P[key[0]][key[1]], target, 1e-12)
    s = Svg(760, 310, 'The converse, built up: P as the integral of e^(A^T t) e^(At) for A = [0 1; -1 -1], Q = I. Each '
                      'entry of the running integral rises and levels off as e^(At) dies away: p11 at 1.5, p12 at 0.5, '
                      'p22 at 1.0. Those are exactly the numbers the Lyapunov equation gives, found without solving it')
    pl = Plot(s, 70, 260, 480, 210, (0, 15), (0, 1.8))
    pl.axes(xt=(0, 5, 10, 15), yt=(0, 0.5, 1, 1.5), xl='time added up so far (s)', yl='running total')
    for key, col, name in (((0, 0), PURPLE, 'p₁₁ → 1.5'), ((0, 1), ORANGE, 'p₁₂ → 0.5'), ((1, 1), GREEN, 'p₂₂ → 1.0')):
        poly(pl, ts, run[key], col, 2.6)
        label(s, pl.X(14.8), pl.Y(run[key][-1]) - 8, name, col, 12, 'end')
    label(s, 575, 100, 'the totals level off', INK, 12.5, 'start')
    label(s, 575, 125, 'because the system', GREY, 12, 'start', 'normal')
    label(s, 575, 143, 'settles: after a while,', GREY, 12, 'start', 'normal')
    label(s, 575, 161, 'nothing is left to add', GREY, 12, 'start', 'normal')
    s.save('sweep-lyap-integral.svg', OUT)


def lyap_hand_check():
    A = [[0.0, 1.0], [-2.0, -3.0]]
    P = lyap_solve2(A)
    assert close(P[0][0], 1.25, 1e-12) and close(P[0][1], 0.25, 1e-12) and close(P[1][1], 0.25, 1e-12)
    ts, xs = sim(lambda x: mv(A, x), [1.0, 1.0], 5.0, 5000)
    V = [quad(P, x) for x in xs]
    h = ts[1] - ts[0]
    slope = [(V[i + 1] - V[i - 1]) / (2 * h) for i in range(1, len(V) - 1)]
    form = [-(x[0] ** 2 + x[1] ** 2) for x in xs[1:-1]]
    assert max(abs(a - b) for a, b in zip(slope, form)) < 1e-4 and close(V[0], 2.0, 1e-12)
    s = Svg(760, 310, 'Checking the hand solution. With P = [1.25 0.25; 0.25 0.25] and A = [0 1; -2 -3], start at (1, 1), '
                      'where V = x^T P x = 2. Purple: V along the motion, falling to 0. Orange dots: its slope measured from '
                      'the curve. Grey line: -x^T x at each state. They match: V dot = -x^T x, exactly as PA + A^T P = -I '
                      'promised')
    pl = Plot(s, 70, 260, 480, 210, (0, 5), (-2.2, 2.2))
    pl.axes(xt=(0, 1, 2, 3, 4, 5), yt=(-2, -1, 0, 1, 2), xl='time (s)')
    s.line(pl.X(0), pl.Y(0), pl.X(5), pl.Y(0), GREY, 1)
    poly(pl, ts, V, PURPLE, 3)
    poly(pl, ts[1:-1], form, GREY, 1.6)
    for i in range(0, len(slope), 200):
        pl.dot(ts[i + 1], slope[i], ORANGE, 3.5)
    label(s, pl.X(0.3), pl.Y(2.05), 'the energy V, starting at 2', PURPLE, 12, 'start')
    label(s, pl.X(1.3), pl.Y(-1.2), 'dots: the slope of V, measured from the curve', ORANGE, 12, 'start')
    label(s, pl.X(1.3), pl.Y(-1.55), 'grey line: −(x₁² + x₂²)', GREY, 12, 'start')
    s.save('sweep-lyap-hand-check.svg', OUT)


def dt_lyap_scalar():
    P = 4 / 3
    assert close(0.25 * P - P, -1, 1e-12)
    xs = [1.0 * 0.5 ** k for k in range(6)]
    V = [P * x * x for x in xs]
    for k in range(5):
        assert close(V[k + 1] - V[k], -xs[k] ** 2, 1e-12)
    s = Svg(760, 290, 'The discrete Lyapunov equation on x(k+1) = 0.5 x(k) with Q = 1: P = 4/3. Starting at x = 1, V = (4/3) '
                      'x² is 1.333, 0.333, 0.083, 0.021 ... Each step V drops by exactly x(k)², the -Q term: 1, then '
                      '0.25, then 0.0625 (red brackets)')
    pl = Plot(s, 70, 240, 480, 190, (-0.5, 5.5), (0, 1.5))
    pl.axes(xt=range(6), yt=(0, 0.333, 1, 1.333), xl='step k', yl='V(k) = (4/3) x(k)²')
    for k, v in enumerate(V):
        s.rect(pl.X(k - 0.3), pl.Y(v), pl.X(0.6) - pl.X(0), pl.Y(0) - pl.Y(v), BLUE, opacity=0.55)
    for k in range(3):
        x = pl.X(k + 0.38)
        s.line(x, pl.Y(V[k]), x, pl.Y(V[k + 1]), RED, 2)
        label(s, x + 4, (pl.Y(V[k]) + pl.Y(V[k + 1])) / 2 + (4 if k < 2 else -6), f'−{xs[k] ** 2:g}', RED, 11.5, 'start')
    label(s, 575, 100, 'blue: the energy V', BLUE, 12.5, 'start')
    label(s, 575, 120, 'at each step', BLUE, 12, 'start', 'normal')
    label(s, 575, 155, 'red: how much it drops,', RED, 12.5, 'start')
    label(s, 575, 175, 'exactly −x(k)²', RED, 12, 'start', 'normal')
    s.save('sweep-dt-lyap-scalar.svg', OUT)


def indirect_disc():
    A = [[0.0, 1.0], [-2.0, -3.0]]
    P = lyap_solve2(A)
    lam = max(roots(charpoly(P)), key=lambda z: z.real).real
    assert close(lam, 1.309, 0.001) and close(1 / (2 * lam), 0.382, 0.001)
    r = 1 / (2 * lam)
    f = lambda x: [x[1], -2 * x[0] - 3 * x[1] + x[0] ** 2]           # h(x) = [0, x1²]: |h|/|x| <= |x1|
    vdot = lambda a, b: 2 * (P[0][0] * a + P[0][1] * b) * f([a, b])[0] + 2 * (P[0][1] * a + P[1][1] * b) * f([a, b])[1]
    for ang in range(0, 360, 10):
        a, b = 0.999 * r * math.cos(math.radians(ang)), 0.999 * r * math.sin(math.radians(ang))
        assert vdot(a, b) < 0
    s = Svg(760, 360, 'The indirect method on x dot = Ax + h(x), with A = [0 1; -2 -3] and h = [0, x1²]. Shaded: where '
                      'V dot < 0 for V = x^T P x, P from the hand solution. The green disc, radius 1/(2 x 1.309) = 0.38, '
                      'is where the proof guarantees it, since there |h|/|x| <= |x1| < 0.38. Trajectories from its edge '
                      'all settle at the origin. The true safe region is bigger: the proof is cautious, not wrong')
    pp = plane(s, 60, 330, 420, 290, (-1.2, 2.4), (-1.5, 1.5))
    nx, ny = 72, 60
    for i in range(nx):
        for j in range(ny):
            a = -1.2 + (i + 0.5) * 3.6 / nx
            b = -1.5 + (j + 0.5) * 3.0 / ny
            if vdot(a, b) < 0:
                s.rect(pp.X(a - 0.025), pp.Y(b + 0.025), pp.X(0.05) - pp.X(0), pp.Y(0) - pp.Y(0.05), BLUE, opacity=0.13)
    rx, ry = pp.X(r) - pp.X(0), pp.Y(0) - pp.Y(r)
    s.add(f'<ellipse cx="{pp.X(0):.1f}" cy="{pp.Y(0):.1f}" rx="{rx:.1f}" ry="{ry:.1f}" fill="{GREEN}" '
          f'fill-opacity="0.3" stroke="{GREEN}" stroke-width="2"/>')
    for ang in range(0, 360, 45):
        x0 = [r * math.cos(math.radians(ang)), r * math.sin(math.radians(ang))]
        _, xs = sim(f, x0, 8.0, 1600)
        assert math.hypot(*xs[-1]) < 1e-2
        path_xy(pp, xs, PURPLE, 1.6)
    label(s, 510, 100, 'blue: V really falls here', BLUE, 12.5, 'start')
    label(s, 510, 125, 'green disc, radius 0.38:', GREEN, 12.5, 'start')
    label(s, 510, 143, 'guaranteed by the proof', GREEN, 12, 'start', 'normal')
    label(s, 510, 183, 'purple: real paths from', PURPLE, 12, 'start', 'normal')
    label(s, 510, 201, 'the edge of the disc,', PURPLE, 12, 'start', 'normal')
    label(s, 510, 219, 'all settling at the origin', PURPLE, 12, 'start', 'normal')
    s.save('sweep-indirect-disc.svg', OUT)


def gd_steps():
    Q = (1.0, 10.0)
    s = Svg(780, 330, 'Gradient descent on f = (x1² + 10 x2²)/2, whose largest curvature is 10, so steps converge only for '
                      'alpha < 2/10 = 0.2. From (2, 1): alpha = 0.05 (green) creeps steadily in; alpha = 0.18 (orange) '
                      'zig-zags across the valley but converges; alpha = 0.21 (red) overshoots further each time and '
                      'diverges. In x2 each step multiplies by 1 - 10 alpha: 0.5, -0.8 and -1.1')
    pp = plane(s, 60, 300, 440, 250, (-0.5, 2.3), (-1.6, 1.6))
    for c in (0.5, 2, 5, 9):
        contour(pp, lambda a, b: 0.5 * (a * a + 10 * b * b), c, BLUE, 1.1)
    results = {}
    for alpha, col in ((0.05, GREEN), (0.18, ORANGE), (0.21, RED)):
        x = [2.0, 1.0]
        pts = [list(x)]
        for _ in range(12):
            x = [x[0] * (1 - alpha * Q[0]), x[1] * (1 - alpha * Q[1])]
            pts.append(list(x))
        results[alpha] = pts
        vis = [p for p in pts if abs(p[1]) <= 1.6]
        d = 'M ' + ' L '.join(f'{pp.X(p[0]):.1f} {pp.Y(p[1]):.1f}' for p in vis)
        s.path(d, col, 1.8)
        for p in vis:
            pp.dot(p[0], p[1], col, 3.2)
    assert abs(results[0.18][-1][1]) < abs(results[0.18][0][1]) and abs(results[0.21][-1][1]) > 3
    assert close(1 - 10 * 0.05, 0.5, 1e-12) and close(1 - 10 * 0.18, -0.8, 1e-12) and close(1 - 10 * 0.21, -1.1, 1e-12)
    label(s, 530, 100, 'α = 0.05: × 0.5 per step', GREEN, 12.5, 'start')
    label(s, 530, 125, 'α = 0.18: × −0.8, zig-zag', ORANGE, 12.5, 'start')
    label(s, 530, 150, 'α = 0.21: × −1.1, diverges', RED, 12.5, 'start')
    label(s, 530, 195, 'limit: α < 2/10 = 0.2', INK, 12.5, 'start')
    s.save('sweep-gd-steps.svg', OUT)


def relay_df():
    n = 20000
    b1 = 2 / n * sum((1 if math.sin(2 * math.pi * (k + 0.5) / n) >= 0 else -1) * math.sin(2 * math.pi * (k + 0.5) / n)
                     for k in range(n))
    assert close(b1, 4 / math.pi, 1e-6) and close(4 / math.pi, 1.273, 0.001)
    s = Svg(760, 300, 'The describing function of an ideal relay, M = 1. A sine of amplitude A = 1 goes in (grey). The '
                      'relay outputs a square wave of height 1 (purple). Its fundamental, the first Fourier term, is a '
                      'sine of amplitude 4/pi = 1.273 (orange), so N(1) = 1.273. Double the input amplitude and the '
                      'square wave is unchanged, so N halves: N(A) = 4/(pi A)')
    pl = Plot(s, 70, 240, 480, 190, (0, 2 * math.pi), (-1.5, 1.5))
    pl.axes(yt=(-1.273, -1, 0, 1, 1.273), xl='ωt (one period)')
    for t, name in ((0, '0'), (math.pi, 'π'), (2 * math.pi, '2π')):
        s.text(pl.X(t), pl.y0 + 18, name, 11, GREY)
    s.line(pl.X(0), pl.Y(0), pl.X(2 * math.pi), pl.Y(0), GREY, 1)
    pl.curve(math.sin, GREY, 0, 2 * math.pi, 200, 2)
    poly(pl, [0, 0, math.pi, math.pi, 2 * math.pi, 2 * math.pi], [0, 1, 1, -1, -1, 0], PURPLE, 2.8)
    pl.curve(lambda t: 4 / math.pi * math.sin(t), ORANGE, 0, 2 * math.pi, 200, 2.4)
    label(s, 575, 90, 'in: sin ωt, A = 1', GREY, 12.5, 'start')
    label(s, 575, 115, 'out: square wave, ±1', PURPLE, 12.5, 'start')
    label(s, 575, 140, 'fundamental: 4/π = 1.273', ORANGE, 12.5, 'start')
    label(s, 575, 180, 'N(A) = 4M/(πA)', INK, 13, 'start')
    s.save('sweep-relay-df.svg', OUT)


def relay_cycle():
    Lw = lambda w: 1 / (1j * w * (1j * w + 1) * (1j * w + 2))
    assert close(Lw(math.sqrt(2)).real, -1 / 6, 1e-12) and abs(Lw(math.sqrt(2)).imag) < 1e-12
    A_df = 4 / (6 * math.pi)
    assert close(A_df, 0.212, 0.001)

    def f(t, x):                                          # L = 1/(s(s+1)(s+2)) in phase variables, relay on -y
        u = -1.0 if x[0] > 0 else 1.0
        return [x[1], x[2], u - 3 * x[2] - 2 * x[1]]
    ts, xs = rk4(f, [0.1, 0.0, 0.0], 0.0, 60.0, 60000)
    ys = [x[0] for x in xs]
    u = ups(ts, ys)
    T = seen('relay T', u[-1] - u[-2])
    amp = seen('relay amp', max(ys[40000:]))
    assert close(T, 4.44, 0.15) and close(amp, 0.20, 0.03)
    s = Svg(780, 330, 'Predicting the relay limit cycle. Left: the Nyquist curve of L = 1/(s(s+1)(s+2)) crosses the '
                      'negative real axis at -1/6 when omega = 1.414; the relay\'s -1/N(A) = -pi A/4 runs along that '
                      'axis, and meets it at A = 0.212. Right: a simulation of the relay loop: it settles into an '
                      f'oscillation of amplitude {amp:.2f} with period {T:.2f} s, against the prediction 0.21 and 4.44 s')
    pp = Plot(s, 60, 290, 330, 230, (-0.8, 0.2), (-0.6, 0.15))
    s.line(pp.X(-0.8), pp.Y(0), pp.X(0.2), pp.Y(0), INK, 1.2)
    s.line(pp.X(0), pp.Y(-0.6), pp.X(0), pp.Y(0.15), INK, 1.2)
    nq = [Lw(0.3 * 10 ** (i / 200)) for i in range(400)]
    vis = [z for z in nq if -0.8 <= z.real <= 0.2 and -0.6 <= z.imag <= 0.15]
    poly(pp, [z.real for z in vis], [z.imag for z in vis], BLUE, 2.4)
    s.line(pp.X(-0.8), pp.Y(0), pp.X(0), pp.Y(0), RED, 3)
    pp.dot(-1 / 6, 0, PURPLE, 6)
    label(s, pp.X(-1 / 6), pp.Y(0) - 12, '−1/6: ω = 1.414, A = 0.212', PURPLE, 11.5)
    label(s, pp.X(-0.78), pp.Y(0) + 18, '−1/N(A) = −πA/4', RED, 11.5, 'start')
    label(s, pp.X(-0.1), pp.Y(-0.5), 'L(jω)', BLUE, 12, 'end')
    pl = Plot(s, 460, 250, 290, 180, (40, 60), (-0.35, 0.35))
    pl.axes(xt=(40, 50, 60), yt=(-0.2, 0, 0.2), xl='time (s)', yl='loop output')
    s.line(pl.X(40), pl.Y(0), pl.X(60), pl.Y(0), GREY, 1)
    poly(pl, ts[40000:], ys[40000:], PURPLE, 2.2)
    s.line(pl.X(40), pl.Y(A_df), pl.X(60), pl.Y(A_df), ORANGE, 1.2, '5 4')
    label(s, pl.X(59.5), pl.Y(A_df) - 6, 'predicted 0.212', ORANGE, 11, 'end')
    s.save('sweep-relay-cycle.svg', OUT)


def pendulum_motor():
    s = Svg(760, 300, 'The pendulum with a motor at the pivot: x1 dot = x2, x2 dot = -10 sin x1 + u. Left: gravity pulls '
                      'back with -10 sin x1, the motor adds torque u. Right: the torque needed just to hold the pendulum '
                      'still at angle x1 is u = 10 sin x1: 4.79 at 0.5 rad, the full 10 at pi/2, and back to 0 at the top. '
                      'A linear model, 10 x1, gets it badly wrong beyond about 0.5 rad')
    cx, cy, Lr = 150, 60, 170
    th = 0.6
    px, py = cx + Lr * math.sin(th), cy + Lr * math.cos(th)
    s.line(cx - 40, cy, cx + 40, cy, INK, 3)
    s.line(cx, cy, cx, cy + Lr + 20, GREY, 1, '4 3')
    s.line(cx, cy, px, py, INK, 3)
    s.circle(px, py, 14, BLUE)
    curved_arrow(s, cx, cy, 30, 40, 140, RED, 2)
    label(s, cx - 34, cy + 44, 'u', RED, 14, 'end')
    arrow(s, px, py + 14, px, py + 60, ORANGE, 2)
    label(s, px + 8, py + 52, 'gravity', ORANGE, 12, 'start')
    label(s, cx + 22, cy + 100, 'x₁', PURPLE, 13, 'start')
    assert close(10 * math.sin(0.5), 4.794, 0.001)
    pl = Plot(s, 400, 240, 330, 180, (0, math.pi), (0, 16))
    pl.axes(xt=(0, 0.5, 1, 2), yt=(0, 4.79, 10, 15.7), xl='angle x₁ (rad)', yl='torque to hold still')
    for t, name in ((math.pi / 2, 'π/2'), (math.pi, 'π')):
        s.text(pl.X(t), pl.y0 + 18, name, 11, GREY)
    pl.curve(lambda x: 10 * math.sin(x), PURPLE, 0, math.pi, 200)
    pl.curve(lambda x: 10 * x, GREY, 0, 1.6, 20, 1.6)
    pl.dot(0.5, 10 * math.sin(0.5), PURPLE, 4)
    label(s, pl.X(1.62), pl.Y(15.7) + 4, 'linear: 10x₁', GREY, 11.5, 'start')
    label(s, pl.X(2.4), pl.Y(8), '10 sin x₁', PURPLE, 12, 'start')
    s.save('sweep-pendulum-motor.svg', OUT)


def feedback_lin():
    k1, k2 = 16.0, 8.0
    ideal = lambda t: 2.5 * (1 + 4 * t) * math.exp(-4 * t)
    fl = lambda x: [x[1], -10 * math.sin(x[0]) + (10 * math.sin(x[0]) - k1 * x[0] - k2 * x[1])]
    lin = lambda x: [x[1], -10 * math.sin(x[0]) - 6 * x[0] - 8 * x[1]]   # poles at -4 on the linear model only
    assert polymul([1, 4], [1, 4]) == [1, 8, 16] and 10 + 6 == 16
    ts, xa = sim(fl, [2.5, 0.0], 3.0, 3000)
    _, xb = sim(lin, [2.5, 0.0], 3.0, 3000)
    for t, x in zip(ts, xa):
        assert close(x[0], ideal(t), 1e-7)
    miss = seen('fl miss', max(abs(x[0] - ideal(t)) for t, x in zip(ts, xb)))
    assert close(miss, 0.50, 0.005)
    s = Svg(760, 310, 'Feedback linearisation on the pendulum from 2.5 rad, target poles both at -4. Purple: '
                      'u = 10 sin x1 - 16 x1 - 8 x2 cancels gravity exactly, and the angle follows the target '
                      '2.5(1 + 4t)e^(-4t) (dots) at every angle. Orange: u = -6 x1 - 8 x2, which puts the poles at -4 '
                      'only on the linearised model; from 2.5 rad, where sin x1 is far from x1, it lags the target by up '
                      'to 0.50 rad')
    pl = Plot(s, 70, 260, 500, 210, (0, 3), (-0.1, 2.7))
    pl.axes(xt=(0, 0.5, 1, 1.5, 2, 2.5, 3), yt=(0, 1, 2, 2.5), xl='time (s)', yl='angle x₁ (rad)')
    s.line(pl.X(0), pl.Y(0), pl.X(3), pl.Y(0), GREY, 1)
    poly(pl, ts, [x[0] for x in xb], ORANGE, 2.4)
    poly(pl, ts, [x[0] for x in xa], PURPLE, 3)
    for i in range(0, 3001, 150):
        pl.dot(ts[i], ideal(ts[i]), INK, 2.8)
    label(s, 590, 100, 'cancels 10 sin x₁:', PURPLE, 12.5, 'start')
    label(s, 590, 118, 'exactly the target', PURPLE, 12, 'start', 'normal')
    label(s, 590, 158, 'linear design only:', ORANGE, 12.5, 'start')
    label(s, 590, 176, 'lags by up to 0.50 rad', ORANGE, 12, 'start', 'normal')
    label(s, 590, 216, 'dots: 2.5(1 + 4t)e⁻⁴ᵗ', INK, 12, 'start', 'normal')
    s.save('sweep-feedback-lin.svg', OUT)


def sliding_mode():
    lam, k = 2.0, 1.0
    d = lambda t: 0.5 * math.sin(2 * t)

    def f(t, x):
        sv = x[1] + lam * x[0]
        u = -lam * x[1] - k * (1 if sv > 0 else -1 if sv < 0 else 0)
        return [x[1], u + d(t)]
    ts, xs = rk4(f, [1.0, 1.0], 0.0, 5.0, 50000)
    sv = [x[1] + lam * x[0] for x in xs]
    t_hit = next(t for t, v in zip(ts, sv) if abs(v) < 1e-3)
    seen('t hit', t_hit)
    assert t_hit <= 3.0 / (k - 0.5) + 1e-9 and close(t_hit, 3.01, 0.005)
    i = ts.index(next(t for t in ts if t >= t_hit))
    x_hit = xs[i][0]
    for j in range(i, len(ts), 2000):
        assert close(xs[j][0], x_hit * math.exp(-lam * (ts[j] - ts[i])), 0.01)
    s = Svg(780, 330, 'Sliding mode on a double integrator with an unknown disturbance 0.5 sin 2t, lambda = 2, k = 1. Left: '
                      f'in the phase plane the state from (1, 1) is driven onto the line s = x2 + 2x1 = 0 (green), reaching '
                      f'it at {t_hit:.2f} s, then slides along it into the origin. Right: once on the line the position '
                      'follows x(t_hit) e^(-2(t - t_hit)) (dots) whatever the disturbance does')
    pp = plane(s, 50, 300, 330, 250, (-0.5, 2.0), (-2.5, 1.5))
    s.line(pp.X(-0.5), pp.Y(1.0), pp.X(1.25), pp.Y(-2.5), GREEN, 2.4, '7 4')
    path_xy(pp, xs, PURPLE, 2.2, arrow_at=0.1)
    pp.dot(1, 1, RED, 5)
    pp.dot(xs[i][0], xs[i][1], ORANGE, 5)
    label(s, pp.X(1.25) + 4, pp.Y(-2.3), 's = 0', GREEN, 12, 'start')
    label(s, pp.X(0.55), pp.Y(-0.25), f'reaches s = 0 at {t_hit:.2f} s', ORANGE, 11.5, 'start')
    pl = Plot(s, 460, 250, 290, 180, (0, 5), (-0.1, 1.9))
    pl.axes(xt=(0, 1, 2, 3, 4, 5), yt=(0, 1, 1.5), xl='time (s)', yl='position x₁')
    poly(pl, ts, [x[0] for x in xs], PURPLE, 2.6)
    for j in range(i, len(ts), 2500):
        pl.dot(ts[j], x_hit * math.exp(-lam * (ts[j] - ts[i])), INK, 3)
    s.line(pl.X(t_hit), pl.Y(-0.1), pl.X(t_hit), pl.Y(1.9), ORANGE, 1, '4 3')
    s.save('sweep-sliding-mode.svg', OUT)


def cbf_filter():
    b, alpha, dt = 5.0, 1.0, 0.001
    hf = lambda d, v: d - 5 - v * v / (2 * b)              # keep 5 m spare

    def run(filtered):
        d, v, t, out = 100.0, 10.0, 0.0, []
        while t < 30 and d > 0 and v >= 0:
            u = 2.0
            if filtered and v > 0:
                u = min(u, b * (alpha * hf(d, v) - v) / v)
                u = max(u, -b)
            out.append((t, d, v, u))
            d -= v * dt
            v = max(0.0, v + u * dt)
            t += dt
            if v == 0 and filtered:
                out.append((t, d, v, 0.0))
                break
        return out
    nom, fil = run(False), run(True)
    crash_v = seen('crash v', nom[-1][2])
    stop_d = seen('stop d', fil[-1][1])
    assert nom[-1][1] <= 0.02 and close(crash_v, 22.4, 0.2)
    assert all(hf(d, v) >= -1e-3 for _, d, v, _ in fil) and close(stop_d, 5.0, 0.01) and fil[-1][2] == 0
    s = Svg(760, 330, 'A safety filter (a control barrier function) around a controller you don\'t trust. A car 100 m from '
                      'a wall at 10 m/s; the untrusted controller keeps asking for +2 m/s². The safe set is speeds below '
                      'the braking curve v = sqrt(2 x 5 x (distance - 5)), stopping with 5 m to spare (green). Red: unfiltered, it hits the wall at '
                      f'{crash_v:.1f} m/s. Purple: filtered, the command is left alone while far from the curve, then '
                      f'overridden to brake, and the car stops {stop_d:.1f} m short')
    pl = Plot(s, 70, 280, 480, 230, (100, 0), (0, 26))
    pl.axes(xt=(100, 75, 50, 25, 0), yt=(0, 10, 20), xl='distance to the wall (m)', yl='speed (m/s)')
    pl.curve(lambda d: math.sqrt(2 * b * (d - 5)), GREEN, 5, 72.6, 200)
    xx = [d for d in (5 + i * 0.5 for i in range(201)) if math.sqrt(2 * b * (d - 5)) <= 26]
    d = f'M {pl.X(5):.1f} {pl.Y(0):.1f} ' + ' '.join(f'L {pl.X(q):.1f} {pl.Y(math.sqrt(2 * b * (q - 5))):.1f}' for q in xx)
    s.add(f'<path d="{d} L {pl.X(xx[-1]):.1f} {pl.Y(0):.1f} Z" fill="{GREEN}" fill-opacity="0.1" stroke="none"/>')
    poly(pl, [r[1] for r in nom], [r[2] for r in nom], RED, 2.4)
    poly(pl, [r[1] for r in fil], [r[2] for r in fil], PURPLE, 3)
    pl.dot(fil[-1][1], 0, PURPLE, 5)
    label(s, pl.X(2), pl.Y(24.6), f'crash at {crash_v:.1f} m/s', RED, 12, 'end')
    label(s, pl.X(44), pl.Y(22.5), 'braking curve', GREEN, 12, 'start')
    label(s, 575, 100, 'untrusted: always +2', RED, 12.5, 'start')
    label(s, 575, 140, 'filter: change the command', PURPLE, 12.5, 'start')
    label(s, 575, 158, 'only when it would leave', PURPLE, 12.5, 'start')
    label(s, 575, 176, 'the safe set', PURPLE, 12.5, 'start')
    label(s, 575, 216, f'stops {stop_d:.1f} m short', PURPLE, 12, 'start', 'normal')
    s.save('sweep-cbf-filter.svg', OUT)


# ================= Wave 29 (SSG 531): lessons 01-11 =================

def _w29_bars(s, x0, ybase, slot_w, hmax, vmax, items):
    """Vertical bars: items are (caption, value, colour, value_label)."""
    bw = min(74, slot_w - 26)
    for i, (cap, val, col, lab) in enumerate(items):
        cx = x0 + i * slot_w + slot_w / 2
        h = hmax * val / vmax
        s.rect(cx - bw / 2, ybase - h, bw, h, col, stroke=col, width=1.5, opacity=0.82)
        label(s, cx, ybase - h - 7, lab, col, 12)
        label(s, cx, ybase + 18, cap, INK, 11, weight='normal')


def wave29_01_boat():
    m, b, kp, ref, uff, hill = 1200.0, 80.0, 320.0, 15.0, 1200.0, 400.0
    v_open_flat, v_open_hill = uff / b, (uff - hill) / b
    v_cl_flat = kp * ref / (kp + b)
    v_cl_hill = (kp * ref - hill) / (kp + b)
    assert v_open_flat == 15 and v_open_hill == 10 and v_cl_flat == 12 and v_cl_hill == 11
    tau_o, tau_c = m / b, m / (kp + b)
    assert tau_o == 15 and tau_c == 3
    def vo(t):
        return v_open_flat if t < 20 else v_open_hill + (v_open_flat - v_open_hill) * math.exp(-(t - 20) / tau_o)
    def vc(t):
        return v_cl_flat if t < 20 else v_cl_hill + (v_cl_flat - v_cl_hill) * math.exp(-(t - 20) / tau_c)
    assert close(vc(23), 11 + math.exp(-1), 0.001) and close(vo(20), 15, 1e-9)
    s = Svg(640, 340, 'A boat with drag 80 newtons per metre per second, a fixed 1200 newton push, a feedback gain of '
                      '320 newtons per metre per second of error, and a 400 newton opposing current starting at 20 seconds. '
                      'Open loop falls from 15 to 10 metres per second. Closed loop, with a 15 metre per second reference, '
                      'sits at 12 before the current and 11 after it.')
    pl = Plot(s, 76, 248, 520, 210, (0, 60), (0, 16))
    pl.axes(xt=(0, 20, 40, 60), yt=(0, 5, 10, 15), yl='speed (m/s)')
    label(s, pl.X(30), 288, 'time (s)', GREY, 11, 'middle', 'normal')
    s.line(pl.X(0), pl.Y(15), pl.X(60), pl.Y(15), GREY, 1, '4 3')
    pl.curve(vo, ORANGE, 0, 60)
    pl.curve(vc, BLUE, 0, 60)
    s.line(pl.X(20), pl.Y(0), pl.X(20), pl.Y(16), GREY, 1, '4 3')
    label(s, pl.X(60), pl.Y(10) + 18, 'open loop: 15 to 10', ORANGE, 12, 'end')
    label(s, pl.X(60), pl.Y(11) - 8, 'closed loop: 12 to 11', BLUE, 12, 'end')
    label(s, pl.X(23), pl.Y(14), 'current starts', GREY, 11, 'start', 'normal')
    label(s, pl.X(59), pl.Y(15) - 6, 'reference 15', GREY, 11, 'end', 'normal')
    s.save('sweep-w29-01-boat.svg', OUT)


def wave29_01_wrong_drag():
    b_model, b_real, uff, kp, ref = 80.0, 120.0, 1200.0, 320.0, 15.0
    open_model, open_real = uff / b_model, uff / b_real
    cl_model = kp * ref / (kp + b_model)
    cl_real = kp * ref / (kp + b_real)
    assert open_model == 15 and open_real == 10 and cl_model == 12
    assert close(cl_real, 10.909, 0.001)
    assert close((open_model - open_real) / open_model, 1 / 3, 1e-9)
    assert close((cl_model - cl_real) / cl_model, 0.0909, 0.001)
    s = Svg(640, 340, 'The same boat when the real drag is 120 rather than the modelled 80 newtons per metre per second. '
                      'Open loop falls from 15 to 10 metres per second, a third low. Closed loop falls only from 12 to '
                      '10.91 metres per second, about 9 percent low.')
    s.line(70, 258, 610, 258, INK, 1.5)
    _w29_bars(s, 90, 258, 130, 200, 16, [
        ('open, modelled', open_model, GREY, '15'),
        ('open, real drag', open_real, ORANGE, '10'),
        ('closed, modelled', cl_model, GREY, '12'),
        ('closed, real drag', cl_real, BLUE, '10.91')])
    label(s, 70, 30, 'speed (m/s): the model was wrong, drag 80 assumed, 120 real', INK, 13, 'start')
    s.save('sweep-w29-01-wrong-drag.svg', OUT)


def wave29_01_loop_ratio():
    for L, want in [(9, 0.9), (19, 0.95), (99, 0.99), (18, 18 / 19), (1, 0.5), (2, 2 / 3)]:
        assert close(L / (1 + L), want, 1e-12)
    s = Svg(640, 340, 'Closed-loop ratio L over one plus L against loop gain L. At L = 9 the ratio is 0.90, at 19 it is '
                      '0.95, at 99 it is 0.99. Doubling the plant so L goes from 9 to 18 moves the ratio only to 0.947, '
                      'while at small L the same doubling moves it from 0.5 to 0.667.')
    pl = Plot(s, 76, 248, 520, 210, (0, 20), (0, 1.05))
    pl.axes(xt=(0, 5, 10, 15, 20), yt=(0, 0.5, 1.0), xl='loop gain L', yl='y/r = L/(1+L)')
    pl.curve(lambda L: L / (1 + L), BLUE, 0, 20)
    for L in (9, 19):
        x = min(L, 20)
        pl.dot(x, x / (1 + x), BLUE)
    pl.dot(9, 0.9, ORANGE)
    label(s, pl.X(9.4), pl.Y(0.9) - 4, 'L = 9: 0.90', ORANGE, 12, 'start')
    label(s, pl.X(11), pl.Y(0.95) + 18, 'L = 19: 0.95', BLUE, 11, 'start', 'normal')
    label(s, pl.X(2), pl.Y(0.5) - 8, 'L = 1: 0.5, L = 2: 0.667', GREY, 11, 'start', 'normal')
    s.save('sweep-w29-01-loop-ratio.svg', OUT)


def wave29_02_feedforward():
    kp, b, ref, hill = 400.0, 50.0, 20.0, 240.0
    noff = (kp * ref - hill) / (kp + b)
    perfect = kp * ref / (kp + b)
    partial = (kp * ref + 180 - hill) / (kp + b)
    assert perfect == 8000 / 450 and close(noff, 17.244, 0.001) and close(partial, 17.644, 0.001)
    tau = 1000.0 / (kp + b)
    def curve(t, uff):
        fin = (uff + kp * ref - hill) / (kp + b)
        return perfect if t < 20 else fin + (perfect - fin) * math.exp(-(t - 20) / tau)
    s = Svg(640, 340, 'Cruise control on a 240 newton hill starting at 20 seconds, drag 50, feedback gain 400, reference '
                      '20 metres per second. With no feedforward the car settles at 17.24 metres per second. A '
                      'feedforward of 240 newtons cancels the hill and it stays at 17.78. A feedforward of only 180 '
                      'newtons settles at 17.64.')
    pl = Plot(s, 76, 248, 520, 210, (0, 50), (16, 19))
    pl.axes(xt=(0, 10, 20, 30, 40, 50), yt=(17, 18, 19), yl='speed (m/s)')
    label(s, pl.X(25), 288, 'time (s)', GREY, 11, 'middle', 'normal')
    s.line(pl.X(20), pl.Y(16), pl.X(20), pl.Y(19), GREY, 1, '4 3')
    for uff, col, lab in [(0, ORANGE, 'no feedforward: 17.24'), (180, PURPLE, 'feedforward 180 N: 17.64'), (240, BLUE, 'feedforward 240 N: 17.78')]:
        pl.curve(lambda t, u=uff: curve(t, u), col, 0, 50)
        dy = {ORANGE: 16, PURPLE: 20, BLUE: -10}[col]
        label(s, pl.X(50), pl.Y((uff + kp * ref - hill) / (kp + b)) + dy, lab, col, 12, 'end')
    label(s, pl.X(21), pl.Y(18.7), 'hill and feedforward start', GREY, 11, 'start', 'normal')
    s.save('sweep-w29-02-feedforward.svg', OUT)


def wave29_02_requirements():
    zeta, wn, step = 0.65, 1.5, 40.0
    ts, ys = tf_step([step * wn * wn], [1, 2 * zeta * wn, wn * wn], 8, 3200)
    tp, yp = peak(ts, ys)
    assert close(yp, 42.72, 0.01) and close((yp - step) / step * 100, 6.81, 0.01)
    assert close(ys[-1], 40, 0.02)
    s = Svg(640, 340, 'A temperature step of 40 degrees with damping ratio 0.65 and natural frequency 1.5 per second. '
                      'The output peaks at a rise of 42.72 degrees at about 2.76 seconds, 6.8 percent overshoot, then '
                      'settles at the wanted 40 degrees rise.')
    pl = Plot(s, 76, 248, 520, 210, (0, 8), (0, 46))
    pl.axes(xt=(0, 2, 4, 6, 8), yt=(0, 10, 20, 30, 40), xl='time (s)', yl='temperature rise (degrees)')
    s.line(pl.X(0), pl.Y(40), pl.X(8), pl.Y(40), GREY, 1, '4 3')
    poly(pl, ts, ys, BLUE)
    pl.dot(tp, yp, RED)
    label(s, pl.X(tp) + 8, pl.Y(yp), f'peak rise {yp:.2f} at {tp:.2f} s: 6.8% over', RED, 12, 'start')
    label(s, pl.X(8), pl.Y(40) - 7, 'wanted 40', GREY, 11, 'end', 'normal')
    s.save('sweep-w29-02-requirements.svg', OUT)


def wave29_02_robustness():
    kp, b_model, b_real, ref, uff = 450.0, 50.0, 65.0, 25.0, 1250.0
    open_m, open_r = uff / b_model, uff / b_real
    cl_m, cl_r = kp * ref / (kp + b_model), kp * ref / (kp + b_real)
    assert open_m == 25 and cl_m == 22.5
    assert close(open_r, 19.231, 0.001) and close(cl_r, 21.845, 0.001)
    s = Svg(640, 340, 'Robustness counted for a 25 metre per second reference. Open loop was set for drag 50 and gets '
                      '25 metres per second on paper but 19.23 with real drag 65. Closed loop with gain 450 settles at '
                      '22.5 on paper and 21.84 with the real drag, a fall of about 3 percent.')
    s.line(70, 258, 610, 258, INK, 1.5)
    _w29_bars(s, 90, 258, 130, 200, 26, [
        ('open, modelled', open_m, GREY, '25'),
        ('open, real', open_r, ORANGE, '19.23'),
        ('closed, modelled', cl_m, GREY, '22.5'),
        ('closed, real', cl_r, BLUE, '21.84')])
    label(s, 70, 30, 'speed (m/s): drag modelled 50, real 65', INK, 13, 'start')
    s.save('sweep-w29-02-robustness.svg', OUT)


def wave29_03_tank():
    a, b, q = 5.0, 10.0, 30.0
    assert b / a == 2 and q / b == 3 and a / b == 0.5
    h = lambda t: 3 * (1 - math.exp(-2 * t))
    assert close(h(0.5), 1.896, 0.001) and close(h(2), 2.945, 0.001)
    s = Svg(640, 340, 'A tank level h obeying 5 h-dot plus 10 h equals inflow q. A step inflow of 30 units gives the '
                      'transfer function H over Q equals 0.1 over (0.5 s plus 1), a pole at minus 2 and a level rising '
                      'to 3 units, 1.90 at half a second and 2.95 at 2 seconds.')
    pl = Plot(s, 76, 248, 520, 210, (0, 2.5), (0, 3.4))
    pl.axes(xt=(0, 0.5, 1, 1.5, 2, 2.5), yt=(0, 1, 2, 3), xl='time (s)', yl='level h')
    s.line(pl.X(0), pl.Y(3), pl.X(2.5), pl.Y(3), GREY, 1, '4 3')
    pl.curve(h, BLUE, 0, 2.5)
    pl.dot(0.5, h(0.5), BLUE)
    label(s, pl.X(0.55), pl.Y(h(0.5)) - 18, '1.90 at 0.5 s', BLUE, 12, 'start')
    label(s, pl.X(2.5), pl.Y(3) - 7, 'settles at 3', GREY, 11, 'end', 'normal')
    label(s, pl.X(1.25), 36, 'H/Q = 0.1/(0.5s + 1), pole at -2', INK, 12)
    s.save('sweep-w29-03-tank.svg', OUT)


def wave29_03_suspension():
    m, c, k, F = 2.0, 6.0, 50.0, 120.0
    wn = math.sqrt(k / m)
    zeta = c / (2 * math.sqrt(m * k))
    assert wn == 5 and zeta == 0.3 and 1 / k * F == 2.4
    re = -c / (2 * m)
    im = math.sqrt(k / m - re * re)
    assert close(im, 4.7697, 0.001) and re == -1.5
    ts, ys = tf_step([F], [m, c, k], 6, 3000)
    tp, yp = peak(ts, ys)
    assert close(ys[-1], 2.4, 0.005) and close(yp, 3.29, 0.01)
    s = Svg(640, 340, 'A mass of 2 kg on a spring of 50 newtons per metre with damping 6, pushed by a steady 120 newtons. '
                      'The transfer function is 1 over (2 s squared plus 6 s plus 50), poles at minus 1.5 plus or minus '
                      '4.77j, natural frequency 5 and damping ratio 0.3. The displacement peaks at 3.29 metres at about '
                      '0.66 seconds and settles at 2.4 metres.')
    pl = Plot(s, 76, 248, 520, 210, (0, 6), (0, 3.6))
    pl.axes(xt=(0, 2, 4, 6), yt=(0, 1, 2, 3), xl='time (s)', yl='displacement x (m)')
    s.line(pl.X(0), pl.Y(2.4), pl.X(6), pl.Y(2.4), GREY, 1, '4 3')
    poly(pl, ts, ys, BLUE)
    pl.dot(tp, yp, RED)
    label(s, pl.X(tp) + 8, pl.Y(yp), f'peak {yp:.2f} at {tp:.2f} s', RED, 12, 'start')
    label(s, pl.X(6), pl.Y(2.4) + 16, 'settles at F/k = 2.4 m', GREY, 11, 'end', 'normal')
    s.save('sweep-w29-03-suspension.svg', OUT)


def wave29_04_rc_highpass():
    R, C, vin = 2000.0, 100e-6, 5.0
    tau = R * C
    assert tau == 0.2
    y = lambda t: vin * math.exp(-t / tau)
    assert close(y(0.2), 1.839, 0.001) and close(y(1.0), 0.0337, 0.001)
    s = Svg(640, 340, 'A series RC circuit with R = 2 kilohm and C = 100 microfarad, time constant 0.2 seconds, output taken '
                      'across the resistor. A 5 volt step appears across the resistor at once, then decays as 5 exp(-5t): '
                      '1.84 volts at 0.2 seconds and almost zero by 1 second. The capacitor blocks the steady signal, so '
                      'the DC gain is zero.')
    pl = Plot(s, 76, 248, 520, 210, (0, 1.2), (0, 5.5))
    pl.axes(xt=(0, 0.2, 0.4, 0.6, 0.8, 1.0, 1.2), yt=(0, 1, 2, 3, 4, 5), xl='time (s)', yl='output across R (V)')
    pl.curve(y, BLUE, 0, 1.2)
    pl.dot(0.2, y(0.2), BLUE)
    label(s, pl.X(0.24), pl.Y(y(0.2)) + 4, '1.84 V at one time constant, 0.2 s', BLUE, 12, 'start')
    label(s, pl.X(1.2), pl.Y(0) - 8, 'settles at 0 V: DC gain zero', GREY, 11, 'end', 'normal')
    s.save('sweep-w29-04-rc-highpass.svg', OUT)


def wave29_04_noninverting():
    R1, R2, C = 10000.0, 10000.0, 100e-6
    kp = 1 + R2 / R1
    ki = 1 / (R1 * C)
    assert kp == 2 and ki == 1
    y = lambda t: kp + ki * t
    assert y(4) == 6
    s = Svg(640, 340, 'A non-inverting op-amp PI circuit with R1 = 10 kilohm, feedback of R2 = 10 kilohm in series with '
                      'C = 100 microfarad. Its gain is 2 plus 1/s. For a 1 volt step the output jumps to 2 volts at once '
                      'and then climbs by 1 volt every second, reaching 6 volts at 4 seconds, with no sign flip.')
    pl = Plot(s, 76, 248, 520, 210, (0, 6), (0, 9))
    pl.axes(xt=(0, 1, 2, 3, 4, 5, 6), yt=(0, 2, 4, 6, 8), xl='time (s)', yl='output (V), 1 V step in')
    pl.curve(y, BLUE, 0, 6)
    pl.dot(4, 6, BLUE)
    label(s, pl.X(4.2), pl.Y(6), '6 V at 4 s', BLUE, 12, 'start')
    label(s, pl.X(0.15), pl.Y(2) - 8, 'jumps to Kp = 2 V at once', BLUE, 12, 'start')
    label(s, pl.X(6), pl.Y(8) - 4, 'climbs at Ki = 1 V per second', GREY, 11, 'end', 'normal')
    s.save('sweep-w29-04-noninverting.svg', OUT)


def wave29_04_loaded():
    R, C = 2.0, 1.0
    # real: 1/(R^2 C^2 s^2 + 3RC s + 1) = 1/(4s^2+6s+1); poles:
    disc = math.sqrt(36 - 16)
    p1, p2 = (-6 + disc) / 8, (-6 - disc) / 8
    assert close(p1, -0.191, 0.001) and close(p2, -1.309, 0.001)
    ts1, ys1 = tf_step([1.0], [4, 6, 1], 20, 4000)
    ts2, ys2 = tf_step([1.0], [4, 4, 1], 20, 4000)
    h1, h2 = first_cross(ts1, ys1, 0.5), first_cross(ts2, ys2, 0.5)
    assert close(h1, 4.45, 0.02) and close(h2, 3.36, 0.02)
    s = Svg(640, 340, 'Two cascaded RC stages with R = 2 ohm and C = 1 farad each. The real circuit is 1 over (4 s squared '
                      'plus 6 s plus 1), poles at minus 0.19 and minus 1.31, reaching half way at 4.45 seconds. The wrong '
                      'product of two separate stages would reach half way at 3.36 seconds.')
    pl = Plot(s, 76, 248, 520, 210, (0, 12), (0, 1.1))
    pl.axes(xt=(0, 3, 6, 9, 12), yt=(0, 0.5, 1.0), xl='time (s)', yl='output, unit step in')
    poly(pl, ts2, ys2, GREY, 2.2)
    poly(pl, ts1, ys1, BLUE, 2.6)
    s.line(pl.X(0), pl.Y(0.5), pl.X(12), pl.Y(0.5), GREY, 1, '4 3')
    label(s, pl.X(12), pl.Y(1) - 6, 'product of singles: half at 3.36 s', GREY, 11, 'end', 'normal')
    label(s, pl.X(10), pl.Y(ys1[2000]) - 8, 'real loaded circuit: half at 4.45 s', BLUE, 12, 'end')
    s.save('sweep-w29-04-loaded.svg', OUT)


def wave29_04_mesh():
    R1, R2, L, C = 2.0, 1.0, 1.0, 0.5
    # Delta*s = (R1+Ls)(s^2 + R2 s + 1/C) - (Ls)*s^2 ... with numbers: (s+2)(s^2+s+2) - s^3
    polyv = polymul([1, R1], [1, R2, 1 / C])
    polyv[0] -= L ** 3
    assert polyv == [0.0, 3.0, 4.0, 4.0]
    roots2 = roots([3, 4, 4])
    assert all(abs(r.real + 2 / 3) < 1e-6 for r in roots2)
    assert close(abs(roots2[0].imag), 0.9428, 0.001)
    s = Svg(640, 340, 'Mesh analysis on a two-loop circuit with R1 = 2 ohm, a shared inductor L = 1 henry, R2 = 1 ohm and '
                      'C = 0.5 farad. Mesh currents I1 and I2 both go clockwise. The determinant times s is 3 s squared '
                      'plus 4 s plus 4, so I2 over V equals s squared over (3 s squared plus 4 s plus 4), poles at '
                      'minus 0.67 plus or minus 0.94j.')
    x0, xm, x1, yT, yB = 46, 196, 346, 76, 236
    source(s, x0, yT, yB, '', RED)
    label(s, x0 + 20, 158, 'V', RED, 14, 'start')
    resistor(s, x0, yT, xm, yT, ORANGE)
    label(s, 121, yT - 14, 'R1 = 2', ORANGE, 12)
    inductor(s, xm, yT, xm, yB, BLUE)
    label(s, xm - 14, 160, 'L = 1', BLUE, 12, 'end')
    resistor(s, xm, yT, x1, yT, ORANGE)
    label(s, 271, yT - 14, 'R2 = 1', ORANGE, 12)
    capacitor(s, x1, yT, x1, yB, GREEN)
    label(s, x1 + 14, 160, 'C = 0.5', GREEN, 12, 'start')
    wire(s, x0, yB, x1, yB)
    label(s, 121, 170, 'I1', INK, 14)
    label(s, 271, 170, 'I2', INK, 14)
    arrow(s, 96, 120, 130, 120, GREY, 2)
    arrow(s, 246, 120, 280, 120, GREY, 2)
    label(s, 490, 96, 'Delta x s = 3s² + 4s + 4', INK, 13)
    label(s, 490, 126, 'I2/V = s² / (3s² + 4s + 4)', BLUE, 13)
    label(s, 490, 156, 'poles -0.67 ± 0.94j', PURPLE, 12)
    label(s, 490, 196, 'two zeros at s = 0:', GREY, 12, weight='normal')
    label(s, 490, 218, 'capacitor blocks steady I2', GREY, 12, weight='normal')
    s.save('sweep-w29-04-mesh.svg', OUT)


def wave29_05_single():
    m, c, k, F = 3.0, 12.0, 60.0, 120.0
    assert F / k == 2
    wn = math.sqrt(k / m)
    zeta = c / (2 * math.sqrt(m * k))
    assert close(wn, 4.4721, 0.001) and close(zeta, 0.4472, 0.001)
    ts, ys = tf_step([F], [m, c, k], 5, 3000)
    tp, yp = peak(ts, ys)
    assert close(ys[-1], 2, 0.005) and close(yp, 2.42, 0.02)
    s = Svg(640, 340, 'A mass of 3 kg on a spring of 60 newtons per metre with damping 12, pushed by a steady 120 newtons. '
                      'The transfer function is 1 over (3 s squared plus 12 s plus 60), poles at minus 2 plus or minus 4j. '
                      'The displacement peaks at 2.42 metres at about 0.79 seconds and settles at F over k, 2 metres.')
    pl = Plot(s, 76, 248, 520, 210, (0, 5), (0, 2.8))
    pl.axes(xt=(0, 1, 2, 3, 4, 5), yt=(0, 1, 2), xl='time (s)', yl='displacement x (m)')
    s.line(pl.X(0), pl.Y(2), pl.X(5), pl.Y(2), GREY, 1, '4 3')
    poly(pl, ts, ys, BLUE)
    pl.dot(tp, yp, RED)
    label(s, pl.X(tp) + 8, pl.Y(yp), f'peak {yp:.2f} at {tp:.2f} s', RED, 12, 'start')
    label(s, pl.X(5), pl.Y(2) + 16, 'settles at F/k = 2 m', GREY, 11, 'end', 'normal')
    s.save('sweep-w29-05-single.svg', OUT)


def wave29_05_springs():
    k1, k2, k3 = 200.0, 500.0, 350.0
    par = k1 + k2
    ser = par * k3 / (par + k3)
    assert par == 700 and close(ser, 233.333, 0.001)
    s = Svg(640, 340, 'Springs combined. Top: 200 and 500 newtons per metre in parallel on one mass act as one spring of '
                      '700 newtons per metre. Bottom: that 700 combination in series with a 350 spring acts as one spring '
                      'of 233 newtons per metre, softer than either part.')
    wall(s, 70, 60, 170, -1)
    spring(s, 70, 95, 185, 95, GREEN)
    spring(s, 70, 145, 185, 145, GREEN)
    mass(s, 185, 85, 110, 70, 'm', BLUE)
    label(s, 120, 82, 'k1 = 200', GREEN, 12)
    label(s, 120, 163, 'k2 = 500', GREEN, 12)
    label(s, 340, 110, 'parallel: 200 + 500 = 700 N/m', INK, 13, 'start')
    label(s, 340, 136, 'both ends move by the same x', GREY, 12, 'start', 'normal')
    wall(s, 70, 210, 300, -1)
    spring(s, 70, 255, 190, 255, GREEN)
    spring(s, 190, 255, 310, 255, PURPLE)
    mass(s, 310, 225, 110, 60, 'm', BLUE)
    label(s, 130, 242, '700', GREEN, 12)
    label(s, 250, 242, 'k3 = 350', PURPLE, 12)
    label(s, 450, 250, 'series: 233 N/m', INK, 13, 'start')
    label(s, 450, 276, 'softer than either part', GREY, 12, 'start', 'normal')
    s.save('sweep-w29-05-springs.svg', OUT)


def wave29_05_two_mass_values():
    m1, m2, k1, k2, k3, b = 1.0, 2.0, 10.0, 20.0, 30.0, 4.0
    D1 = [m1, b, k1 + k2]
    D2 = [m2, b, k2 + k3]
    coup = polymul([b, k2], [b, k2])
    prod = polymul(D1, D2)
    den = [prod[0], prod[1], prod[2] - coup[0], prod[3] - coup[1], prod[4] - coup[2]]
    assert den == [2.0, 12.0, 110.0, 160.0, 1100.0]
    assert D2[2] / den[4] * 100 == 50 / 11
    s = Svg(680, 340, 'A two-mass system with m1 = 1, m2 = 2, wall springs k1 = 10 and k3 = 30, a middle spring k2 = 20 '
                      'and damper b = 4. Force f pushes m1. The transfer function X1 over F has numerator 2 s squared '
                      'plus 4 s plus 50 and denominator 2 s to the fourth plus 12 s cubed plus 110 s squared plus 160 s '
                      'plus 1100. Under a steady 100 newtons the static deflections are x1 = 4.55 metres and x2 = 1.82 metres.')
    wall(s, 60, 110, 230, -1)
    spring(s, 60, 170, 150, 170, GREEN)
    label(s, 105, 156, 'k1 = 10', GREEN, 12)
    mass(s, 150, 140, 90, 60, 'm1 = 1', BLUE)
    spring(s, 240, 160, 340, 160, GREEN)
    damper(s, 240, 200, 340, 200, ORANGE)
    label(s, 290, 146, 'k2 = 20', GREEN, 12)
    label(s, 290, 222, 'b = 4', ORANGE, 12)
    mass(s, 340, 140, 90, 60, 'm2 = 2', BLUE)
    spring(s, 430, 170, 520, 170, GREEN)
    label(s, 475, 156, 'k3 = 30', GREEN, 12)
    wall(s, 520, 110, 230, 1)
    arrow(s, 180, 84, 195, 132, RED, 2.5)
    label(s, 150, 78, 'f', RED, 14, 'end')
    label(s, 195, 286, 'x1 = 4.55 m', BLUE, 12)
    label(s, 385, 286, 'x2 = 1.82 m', BLUE, 12)
    label(s, 340, 318, 'static, under a steady 100 N', GREY, 11, 'middle', 'normal')
    s.save('sweep-w29-05-two-mass-values.svg', OUT)


def wave29_06_two_inertia():
    J1, J2, B1, B2, K, T = 2.0, 4.0, 1.0, 2.0, 20.0, 10.0
    D1 = [J1, B1, K]
    D2 = [J2, B2, K]
    prod = polymul(D1, D2)
    den = [prod[0], prod[1], prod[2], prod[3], prod[4] - K * K]
    assert den == [8.0, 8.0, 122.0, 60.0, 0.0]
    ts, ys = tf_step([K * T], den, 10, 4000)
    assert close(ys[-1], 26.61, 0.02)
    s = Svg(640, 340, 'A two-inertia system with J1 = 2 and J2 = 4 joined by a shaft of stiffness 20, dampers 1 and 2 to '
                      'ground, driven by a steady torque of 10 newton metres at J1. Theta2 over T is 20 over '
                      '(8 s to the fourth plus 8 s cubed plus 122 s squared plus 60 s). The denominator has no constant '
                      'term, a pole at the origin, so theta2 does not settle: it ramps, reaching about 26.6 radians at '
                      '10 seconds and still rising.')
    pl = Plot(s, 76, 248, 520, 210, (0, 10), (0, 30))
    pl.axes(xt=(0, 2, 4, 6, 8, 10), yt=(0, 10, 20, 30), xl='time (s)', yl='angle theta2 (rad)')
    poly(pl, ts, ys, BLUE)
    pl.dot(10, ys[-1], BLUE)
    label(s, pl.X(10), pl.Y(ys[-1]) - 8, f'{ys[-1]:.1f} rad at 10 s, still rising', BLUE, 12, 'end')
    label(s, pl.X(5), 36, 'pole at the origin: no steady angle', RED, 12)
    s.save('sweep-w29-06-two-inertia.svg', OUT)


def wave29_06_reflect():
    ratio = 15 / 60
    jm, jl, bl = 1.0, 32.0, 8.0
    jeq = jm + jl * ratio * ratio
    beq = bl * ratio * ratio
    assert ratio == 0.25 and jeq == 3 and beq == 0.5 and jl * ratio * ratio == 2
    s = Svg(640, 340, 'A load of J = 32 and B = 8 behind 15 to 60 gears, ratio one quarter, on a motor with Jm = 1. Reflected '
                      'through the gears by the square of the ratio, the load looks like J = 2 and B = 0.5 at the motor, '
                      'so the motor feels Jeq = 3 and Beq = 0.5.')
    s.line(70, 258, 610, 258, INK, 1.5)
    _w29_bars(s, 90, 258, 130, 190, 34, [
        ('load J', jl, GREY, '32'),
        ('reflected J', jl * ratio * ratio, BLUE, '2'),
        ('motor Jm', jm, ORANGE, '1'),
        ('total Jeq', jeq, PURPLE, '3')])
    label(s, 70, 30, 'inertia (kg m²): the square of 1/4 is 1/16', INK, 13, 'start')
    s.save('sweep-w29-06-reflect.svg', OUT)


def wave29_06_torque_speed():
    ea, wnL, tst, ra = 60.0, 40.0, 45.0, 2.0
    kb = ea / wnL
    kt = ra * tst / ea
    assert kb == 1.5 and kt == 1.5
    line = lambda w: tst - tst * w / wnL
    assert line(20) == 22.5
    s = Svg(640, 340, 'The torque-speed line at 60 volts: stall torque 45 newton metres at zero speed, no-load speed 40 '
                      'radians per second at zero torque. The stall end gives Kt = 1.5 and the no-load end Kb = 1.5. '
                      'In between, at 20 radians per second, the motor holds 22.5 newton metres.')
    pl = Plot(s, 76, 248, 520, 210, (0, 45), (0, 50))
    pl.axes(xt=(0, 10, 20, 30, 40), yt=(0, 15, 30, 45), xl='speed omega (rad/s)', yl='torque (N m)')
    pl.curve(line, BLUE, 0, 40)
    pl.dot(0, tst, RED)
    pl.dot(wnL, 0, GREEN)
    label(s, pl.X(1), pl.Y(tst) - 8, 'stall: 45 N m gives Kt = 1.5', RED, 12, 'start')
    label(s, pl.X(wnL) - 4, pl.Y(0) - 10, 'no load: 40 rad/s gives Kb = 1.5', GREEN, 12, 'end')
    label(s, pl.X(20), pl.Y(line(20)) + 18, 'at 20 rad/s: 22.5 N m', BLUE, 12, 'middle')
    s.save('sweep-w29-06-torque-speed.svg', OUT)


def wave29_06_motor_speeds():
    ktb, ra, jeq, beq, ea, gear = 1.5, 2.0, 3.0, 0.5, 60.0, 0.25
    a = (beq + ktb * ktb / ra) / jeq
    gain = ktb / (ra * jeq)
    assert close(a, 0.541667, 0.000001) and gain == 0.25
    ts, ys = tf_step([ea * gain], [1, a], 20, 3000)
    assert close(ys[-1], 27.69, 0.02)
    s = Svg(640, 340, 'The geared motor of the worked examples at 60 volts: motor inertia 3, damping 0.5, Kt = Kb = 1.5, '
                      'Ra = 2, gears 15 to 60. The motor angle transfer function is 0.25 over (s (s + 0.542)). The motor '
                      'speed settles at 27.7 radians per second and the load speed, a quarter of it, at 6.9 radians per second.')
    pl = Plot(s, 76, 248, 520, 210, (0, 20), (0, 32))
    pl.axes(xt=(0, 5, 10, 15, 20), yt=(0, 10, 20, 30), xl='time (s)', yl='speed (rad/s)')
    poly(pl, ts, ys, BLUE)
    poly(pl, ts, [gear * y for y in ys], ORANGE)
    label(s, pl.X(20), pl.Y(ys[-1]) - 8, 'motor speed: 27.7 rad/s', BLUE, 12, 'end')
    label(s, pl.X(20), pl.Y(gear * ys[-1]) + 16, 'load speed: 6.9 rad/s', ORANGE, 12, 'end')
    s.save('sweep-w29-06-motor-speeds.svg', OUT)


def wave29_07_linearise():
    c, v0 = 0.8, 15.0
    f0 = c * v0 * v0
    slope = 2 * c * v0
    assert f0 == 180 and slope == 24
    assert close(f0 + slope * 5, 300, 1e-9) and c * 400 == 320
    s = Svg(640, 340, 'Drag force 0.8 v squared against speed, tangent at 15 metres per second where drag is 180 newtons '
                      'and the slope is 24 newtons per metre per second. The tangent predicts 300 newtons at 20 metres '
                      'per second against a true 320, close in the neighbourhood and worse further away.')
    pl = Plot(s, 76, 248, 520, 210, (0, 30), (0, 750))
    pl.axes(xt=(0, 10, 20, 30), yt=(0, 250, 500, 750), xl='speed v (m/s)', yl='drag force (N)')
    pl.curve(lambda v: c * v * v, BLUE, 0, 30)
    pl.curve(lambda v: f0 + slope * (v - v0), ORANGE, 0, 30)
    pl.dot(v0, f0, RED)
    label(s, pl.X(15), pl.Y(f0) - 10, '(15, 180): tangent slope 24', RED, 12, 'middle')
    label(s, pl.X(1), pl.Y(680), 'tangent: 300 N at 20 m/s, curve: 320 N', ORANGE, 11, 'start', 'normal')
    s.save('sweep-w29-07-linearise.svg', OUT)


def wave29_07_identify():
    K, tau, dead, step = 4.5, 10.0, 2.0, 2.0
    final = K * step
    assert final == 9
    y = lambda t: 0.0 if t < dead else final * (1 - math.exp(-(t - dead) / tau))
    assert close(y(12), final * (1 - math.exp(-1)), 0.001)
    assert close(y(22), 7.781, 0.001)
    s = Svg(640, 340, 'A step test on a heater: a 2 kilowatt step, output rising after a 2 second dead time towards 9 degrees, '
                      'reaching 63 percent of the rise, 5.7 degrees, at 12 seconds. The model is 4.5 exp(-2s) over (10s + 1): '
                      'gain 9 over 2, time constant 10 seconds once the dead time is subtracted.')
    pl = Plot(s, 76, 248, 520, 210, (0, 40), (0, 10))
    pl.axes(xt=(0, 10, 20, 30, 40), yt=(0, 3, 6, 9), xl='time (s)', yl='temperature rise (degrees)')
    s.line(pl.X(0), pl.Y(9), pl.X(40), pl.Y(9), GREY, 1, '4 3')
    pl.curve(y, BLUE, 0, 40)
    pl.dot(12, y(12), BLUE)
    label(s, pl.X(12), pl.Y(y(12)) - 8, '63% at 12 s: tau = 12 - 2 = 10 s', BLUE, 12, 'middle')
    label(s, pl.X(7), pl.Y(1.5), 'dead time 2 s', GREY, 11, 'middle', 'normal')
    s.line(pl.X(2), pl.Y(0), pl.X(2), pl.Y(1.2), GREY, 1, '4 3')
    s.save('sweep-w29-07-identify.svg', OUT)


def wave29_07_standard_form():
    # G = 20/(2s^2+6s+25): monic s^2+3s+12.5, wn=sqrt(12.5), 2*zeta*wn=3
    wn = math.sqrt(12.5)
    zeta = 3 / (2 * wn)
    assert close(wn, 3.5355, 0.001) and close(zeta, 0.4243, 0.001)
    ts, ys = tf_step([20.0], [2, 6, 25], 8, 3200)
    tp, yp = peak(ts, ys)
    assert close(ys[-1], 0.8, 0.002) and close(yp, 0.984, 0.005)
    s = Svg(640, 340, 'Step response of 20 over (2 s squared plus 6 s plus 25). In standard form the DC gain is 0.8, '
                      'natural frequency 3.54 and damping ratio 0.42, with poles at minus 1.5 plus or minus 3.19j. '
                      'The step overshoots to about 0.98 before settling at 0.8.')
    pl = Plot(s, 76, 248, 520, 210, (0, 8), (0, 1.1))
    pl.axes(xt=(0, 2, 4, 6, 8), yt=(0, 0.4, 0.8), xl='time (s)', yl='output, unit step in')
    s.line(pl.X(0), pl.Y(0.8), pl.X(8), pl.Y(0.8), GREY, 1, '4 3')
    poly(pl, ts, ys, BLUE)
    pl.dot(tp, yp, RED)
    label(s, pl.X(tp) + 8, pl.Y(yp), f'peak {yp:.2f}', RED, 12, 'start')
    label(s, pl.X(8), pl.Y(0.8) + 16, 'settles at 0.8', GREY, 11, 'end', 'normal')
    s.save('sweep-w29-07-standard-form.svg', OUT)


def wave29_08_analogy():
    # matched time constants: R*C = Rth*Cth = A*Rf = 100 s
    assert 2 * 50 == 0.4 * 250 == 20 * 5 == 100
    s = Svg(760, 310, 'One first-order lag in three domains, all with a 100 second time constant. Left, electrical: a source '
                      'drives R = 2 ohm into C = 50 farad. Middle, thermal: power P heats a body of capacitance '
                      'Cth = 250 joules per kelvin leaking to ambient through Rth = 0.4 kelvin per watt. Right, fluid: inflow '
                      'qi fills a tank of area A = 20 square metres draining through a resistance Rf = 5. Temperature, level '
                      'and voltage all obey the same equation in their own units.')
    # electrical
    x0, x1, yT, yB = 36, 200, 70, 200
    source(s, x0, yT, yB, '', RED)
    resistor(s, x0, yT, 118, yT, ORANGE)
    wire(s, 118, yT, x1, yT)
    capacitor(s, x1, yT, x1, yB, GREEN)
    wire(s, x0, yB, x1, yB)
    label(s, 77, yT - 14, 'R = 2', ORANGE, 12)
    label(s, x1 + 12, 140, 'C = 50', GREEN, 12, 'start')
    label(s, x1 - 12, 165, 'V', PURPLE, 13, 'end')
    label(s, 118, 252, 'electrical', INK, 13)
    label(s, 118, 274, 'tau = R.C = 100 s', GREY, 11, weight='normal')
    # thermal
    s.rect(310, 84, 130, 84, ORANGE, stroke=ORANGE, width=2, opacity=0.16)
    label(s, 375, 118, 'body', INK, 13)
    label(s, 375, 140, 'Cth = 250', ORANGE, 12)
    arrow(s, 330, 40, 345, 80, RED, 2.5)
    label(s, 318, 34, 'P in', RED, 12, 'end')
    resistor(s, 375, 168, 375, 224, ORANGE)
    ground(s, 375, 228, 90)
    label(s, 392, 200, 'Rth = 0.4', ORANGE, 12, 'start')
    label(s, 375, 252, 'thermal', INK, 13)
    label(s, 375, 274, 'tau = Rth.Cth = 100 s', GREY, 11, weight='normal')
    arrow(s, 452, 100, 486, 100, PURPLE, 2)
    label(s, 458, 90, 'T', PURPLE, 13, 'start')
    # fluid
    tx0, tx1, tyT, tyB = 560, 700, 70, 220
    s.line(tx0, tyT, tx0, tyB, INK, 2.5)
    s.line(tx1, tyT, tx1, tyB, INK, 2.5)
    s.line(tx0, tyB, tx1, tyB, INK, 2.5)
    s.rect(tx0 + 2, 130, tx1 - tx0 - 4, tyB - 130, BLUE, opacity=0.30)
    s.line(tx0 + 2, 130, tx1 - 2, 130, BLUE, 2)
    arrow(s, 600, 36, 600, 124, GREEN, 2.5)
    label(s, 594, 30, 'qi in', GREEN, 12, 'end')
    arrow(s, 660, 220, 660, 252, ORANGE, 2.5)
    label(s, 668, 244, 'Rf out', ORANGE, 12, 'start')
    label(s, 630, 170, 'A = 20', BLUE, 12)
    label(s, 706, 122, 'h', PURPLE, 13, 'start')
    label(s, 630, 252, 'fluid', INK, 13)
    label(s, 630, 274, 'tau = A.Rf = 100 s', GREY, 11, weight='normal')
    s.save('sweep-w29-08-analogy.svg', OUT)


def wave29_08_thermal_step():
    Rth, Cth, P, Tamb = 0.4, 250.0, 200.0, 25.0
    tau = Rth * Cth
    assert tau == 100 and P * Rth == 80
    rise = lambda t: P * Rth * (1 - math.exp(-t / tau))
    assert close(rise(100), 50.57, 0.01) and close(rise(300), 76.02, 0.01)
    s = Svg(700, 340, 'A heated block: 200 watts in, thermal capacitance 250 joules per kelvin, leaking to 25 degree '
                      'ambient through 0.4 kelvin per watt. The temperature rise follows 80 times (1 minus exp(-t/100)): '
                      '50.6 degrees at 100 seconds, 76.0 degrees at 300 seconds, heading for 80 degrees, 105 degrees '
                      'absolute.')
    s.rect(60, 96, 150, 96, ORANGE, stroke=ORANGE, width=2, opacity=0.16)
    label(s, 135, 132, 'block', INK, 13)
    label(s, 135, 156, 'Cth = 250 J/K', ORANGE, 12)
    arrow(s, 96, 44, 112, 92, RED, 2.5)
    label(s, 90, 38, 'P = 200 W', RED, 12, 'end')
    resistor(s, 135, 192, 135, 238, ORANGE)
    ground(s, 135, 242, 90)
    label(s, 150, 220, 'Rth = 0.4 K/W', ORANGE, 12, 'start')
    label(s, 135, 278, 'ambient 25 C', GREY, 11, weight='normal')
    pl = Plot(s, 300, 248, 360, 210, (0, 320), (0, 90))
    pl.axes(xt=(0, 100, 200, 300), yt=(0, 20, 40, 60, 80), xl='time (s)', yl='temperature rise (K)')
    s.line(pl.X(0), pl.Y(80), pl.X(320), pl.Y(80), GREY, 1, '4 3')
    pl.curve(rise, BLUE, 0, 320)
    pl.dot(100, rise(100), BLUE)
    label(s, pl.X(108), pl.Y(rise(100)), '50.6 K at 100 s', BLUE, 12, 'start')
    label(s, pl.X(320), pl.Y(80) - 7, 'settles at 80 K', GREY, 11, 'end', 'normal')
    s.save('sweep-w29-08-thermal-step.svg', OUT)


def wave29_08_thermal_circuit():
    Rth, Cth = 0.4, 250.0
    assert Rth * Cth == 100
    s = Svg(640, 300, 'The thermal balance as a circuit: power P flows into a node of thermal capacitance Cth = 250, '
                      'the node temperature T rises above ambient, and heat leaks to ambient through Rth = 0.4. '
                      'Stored heat is Cth times the temperature rise.')
    s.rect(240, 86, 170, 100, ORANGE, stroke=ORANGE, width=2, opacity=0.16)
    label(s, 325, 124, 'node T', INK, 14)
    label(s, 325, 150, 'Cth = 250 J/K', ORANGE, 12)
    arrow(s, 120, 60, 285, 82, RED, 2.5)
    label(s, 110, 52, 'P in', RED, 13, 'end')
    resistor(s, 325, 186, 325, 238, ORANGE)
    ground(s, 325, 242, 100)
    label(s, 340, 216, 'Rth = 0.4 K/W', ORANGE, 12, 'start')
    label(s, 325, 268, 'ambient', GREY, 12, weight='normal')
    arrow(s, 420, 110, 470, 110, PURPLE, 2)
    label(s, 428, 100, 'T - Tamb', PURPLE, 12, 'start')
    label(s, 140, 160, 'heat stored', GREY, 12, 'middle', 'normal')
    label(s, 140, 182, 'changes at Cth dT/dt', GREY, 12, 'middle', 'normal')
    s.save('sweep-w29-08-thermal-circuit.svg', OUT)


def wave29_08_thermal_parallel():
    R1, R2, Cth = 0.5, 1.5, 250.0
    Req = R1 * R2 / (R1 + R2)
    assert Req == 0.375 and Req * Cth == 93.75 and 200 * Req == 75
    s = Svg(640, 330, 'One heated node losing heat to ambient through two parallel paths, R1 = 0.5 and R2 = 1.5 kelvin per '
                      'watt. Parallel resistances combine as Req = R1 R2 over (R1 plus R2) = 0.375 kelvin per watt. With '
                      'Cth = 250 the time constant is 93.8 seconds, and a 200 watt heater settles 75 degrees above ambient.')
    s.rect(70, 116, 150, 96, ORANGE, stroke=ORANGE, width=2, opacity=0.16)
    label(s, 145, 150, 'node T', INK, 13)
    label(s, 145, 174, 'Cth = 250', ORANGE, 12)
    arrow(s, 100, 60, 116, 112, RED, 2.5)
    label(s, 94, 54, 'P in', RED, 12, 'end')
    resistor(s, 220, 140, 330, 140, ORANGE)
    resistor(s, 220, 196, 330, 196, PURPLE)
    label(s, 275, 126, 'R1 = 0.5', ORANGE, 12)
    label(s, 275, 218, 'R2 = 1.5', PURPLE, 12)
    s.line(330, 120, 330, 216, INK, 2)
    ground(s, 330, 240, 80)
    s.line(330, 216, 330, 238, INK, 2)
    label(s, 330, 262, 'ambient', GREY, 12, weight='normal')
    label(s, 480, 120, 'Req = 0.5 x 1.5 / 2.0', BLUE, 13)
    label(s, 480, 148, '= 0.375 K/W', BLUE, 13)
    label(s, 480, 182, 'tau = 93.8 s', INK, 12)
    label(s, 480, 206, '200 W: rise 75 K', INK, 12)
    s.save('sweep-w29-08-thermal-parallel.svg', OUT)


def wave29_08_tank():
    A, Rf, qi = 4.0, 5.0, 0.6
    tau = A * Rf
    hss = qi * Rf
    assert tau == 20 and hss == 3
    h = lambda t: hss * (1 - math.exp(-t / tau))
    assert close(h(20), 1.896, 0.001) and close(h(60), 2.851, 0.001)
    s = Svg(700, 340, 'A cylindrical tank of area 4 square metres with inflow 0.6 cubic metres per second and a linear '
                      'outlet resistance of 5 seconds per square metre. The level follows H over Qi equals 5 over '
                      '(20 s plus 1): 1.90 metres at 20 seconds, 2.85 metres at 60 seconds, settling at 3 metres.')
    tx0, tx1, tyT, tyB = 60, 210, 90, 250
    s.line(tx0, tyT, tx0, tyB, INK, 2.5)
    s.line(tx1, tyT, tx1, tyB, INK, 2.5)
    s.line(tx0, tyB, tx1, tyB, INK, 2.5)
    s.rect(tx0 + 2, 150, tx1 - tx0 - 4, tyB - 150, BLUE, opacity=0.30)
    s.line(tx0 + 2, 150, tx1 - 2, 150, BLUE, 2)
    arrow(s, 105, 44, 105, 144, GREEN, 2.5)
    label(s, 99, 38, 'qi = 0.6 in', GREEN, 12, 'end')
    arrow(s, 170, 250, 170, 282, ORANGE, 2.5)
    label(s, 178, 274, 'out h/Rf', ORANGE, 12, 'start')
    label(s, 135, 200, 'A = 4 m²', BLUE, 12)
    label(s, 218, 142, 'h', PURPLE, 13, 'start')
    pl = Plot(s, 300, 248, 360, 210, (0, 80), (0, 3.4))
    pl.axes(xt=(0, 20, 40, 60, 80), yt=(0, 1, 2, 3), xl='time (s)', yl='level h (m)')
    s.line(pl.X(0), pl.Y(3), pl.X(80), pl.Y(3), GREY, 1, '4 3')
    pl.curve(h, BLUE, 0, 80)
    pl.dot(20, h(20), BLUE)
    label(s, pl.X(24), pl.Y(h(20)), '1.90 m at 20 s', BLUE, 12, 'start')
    label(s, pl.X(80), pl.Y(3) - 7, 'settles at 3 m', GREY, 11, 'end', 'normal')
    s.save('sweep-w29-08-tank.svg', OUT)


def wave29_08_orifice():
    A, k, h0 = 2.0, 0.4, 4.0
    q0 = k * math.sqrt(h0)
    rf = 2 * math.sqrt(h0) / k
    assert q0 == 0.8 and rf == 10 and A * rf == 20
    true_ss = ((q0 + 0.2) / k) ** 2
    assert true_ss == 6.25
    def f(t, x):
        return [(q0 + 0.2 - k * math.sqrt(max(x[0], 0))) / A]
    ts, xs = rk4(f, [h0], 0, 160, 3200)
    ys = [x[0] for x in xs]
    assert close(ys[-1], 6.25, 0.05)
    lin = lambda t: h0 + 2 * (1 - math.exp(-t / (A * rf)))
    s = Svg(700, 340, 'A tank of area 2 square metres draining through an orifice, outflow 0.4 times the square root of '
                      'level, operating at 4 metres with outflow 0.8 cubic metres per second. Linearising gives a '
                      'resistance of 10 and a time constant of 20 seconds, predicting a rise of 2 metres for a step inflow '
                      'of 0.2. The true nonlinear tank settles at 6.25 metres, a rise of 2.25 metres.')
    tx0, tx1, tyT, tyB = 60, 210, 90, 250
    s.line(tx0, tyT, tx0, tyB, INK, 2.5)
    s.line(tx1, tyT, tx1, tyB, INK, 2.5)
    s.line(tx0, tyB, tx1, tyB, INK, 2.5)
    s.rect(tx0 + 2, 150, tx1 - tx0 - 4, tyB - 150, BLUE, opacity=0.30)
    s.line(tx0 + 2, 150, tx1 - 2, 150, BLUE, 2)
    label(s, 135, 140, 'h0 = 4 m', BLUE, 12)
    arrow(s, 110, 250, 110, 282, ORANGE, 2.5)
    label(s, 118, 274, 'qo = 0.4 sqrt(h)', ORANGE, 12, 'start')
    label(s, 135, 200, 'A = 2 m²', BLUE, 12)
    pl = Plot(s, 300, 248, 360, 210, (0, 160), (3.5, 6.8))
    pl.axes(xt=(0, 40, 80, 120, 160), yt=(4, 5, 6), xl='time (s)', yl='level h (m)')
    poly(pl, ts, ys, BLUE)
    pl.curve(lin, ORANGE, 0, 160)
    label(s, pl.X(160), pl.Y(6.25) - 6, 'true: settles 6.25 m', BLUE, 12, 'end')
    label(s, pl.X(160), pl.Y(6) + 16, 'linearised: settles 6.0 m', ORANGE, 12, 'end')
    s.save('sweep-w29-08-orifice.svg', OUT)


def wave29_11_motor():
    K = 15.0
    den = [1.0, 3 + 2 * K, 2 * K]
    assert den == [1.0, 33.0, 30.0]
    assert close(2 * K / (2 * K), 1, 1e-12) and close(6 / (2 * K), 0.2, 1e-12)
    # step amplitudes R = 2, D = -1: combined step transfer (2K*2 - 2(s+3))/den = (-2s + 54)/den
    ts, ys = tf_step([-2.0, 54.0], den, 8, 3200)
    assert close(ys[-1], 1.8, 0.005)
    s = Svg(640, 340, 'The motor disturbance loop with K = 15, a reference step of 2 and a disturbance step of minus 1 '
                      'applied together. From the reference alone the output would settle at 2, from the opposing '
                      'disturbance alone at minus 0.2. Superposition adds them: the output settles at 1.8.')
    pl = Plot(s, 76, 248, 520, 210, (0, 8), (0, 2.2))
    pl.axes(xt=(0, 2, 4, 6, 8), yt=(0, 0.5, 1, 1.5, 2), xl='time (s)', yl='output Y')
    s.line(pl.X(0), pl.Y(1.8), pl.X(8), pl.Y(1.8), GREY, 1, '4 3')
    poly(pl, ts, ys, BLUE)
    pl.dot(8, ys[-1], BLUE)
    label(s, pl.X(8), pl.Y(1.8) - 8, 'settles at 2 - 0.2 = 1.8', BLUE, 12, 'end')
    label(s, pl.X(4), 36, 'R step 2 and D step -1 together', INK, 12)
    s.save('sweep-w29-11-motor.svg', OUT)


def wave29_11_mimo_bars():
    T = [[0.8, 0.3], [-0.2, 1.5]]
    R = [4.0, 2.0]
    C = [T[0][0] * R[0] + T[0][1] * R[1], T[1][0] * R[0] + T[1][1] * R[1]]
    assert close(C[0], 3.8, 1e-12) and close(C[1], 2.2, 1e-12)
    s = Svg(640, 340, 'A two-input two-output system at DC with transfer matrix rows (0.8, 0.3) and (-0.2, 1.5), inputs '
                      '4 and 2. Each output is the sum over both inputs: C1 = 3.8 and C2 = 2.2. Ignoring the coupling '
                      'terms (grey) would give 3.2 and 3.0, both wrong.')
    s.line(70, 258, 610, 258, INK, 1.5)
    _w29_bars(s, 90, 258, 130, 200, 4.2, [
        ('C1 full', C[0], BLUE, '3.8'),
        ('C1 no coupling', T[0][0] * R[0], GREY, '3.2'),
        ('C2 full', C[1], BLUE, '2.2'),
        ('C2 no coupling', T[1][1] * R[1], GREY, '3.0')])
    label(s, 70, 30, 'output at DC: grey bars ignore coupling and are wrong', INK, 13, 'start')
    s.save('sweep-w29-11-mimo-bars.svg', OUT)


if __name__ == '__main__':
    for fn in (car_model, analogy, laplace_map,
               rlc_step, mesh_current, opamp_pi, loading,
               two_mass, two_mass_modes,
               two_inertia, gears, reflect, dc_motor, torque_speed,
               one_block, cruise_loop, mimo, mason_parts, delta_touching, wn_speed,
               feedback_moves_poles, routh_free_check, routh_column_K, routh_K_responses,
               routh_special_roots, param_T,
               type0_vs_type1, three_inputs, gain_design,
               nonunity_equiv, negative_error, disturbance_loop, disturbance_response,
               pid_terms, d_noise, d_kick, lambda_vs_zn, setpoint_weighting,
               rl_conditions, rl_rules, rl_test_point, rl_gain_at_point, rl_departure,
               lead_angle, lead_design, lag_pair, lag_ramp,
               sine_through, s_and_t, bandwidth, closed_loop_peak, gain_for_pm,
               nyquist_two_gains, margins_lie, ms_circle,
               ss_block, ss_two_parts, eig_poles, ss_to_tf, car_sampled,
               phase_chain, pv_worked, rlc_states, s_block, phi_entries, full_response, modes_plane,
               push_spread, ctrb_columns, observe_pos, car_unobservable, duality,
               state_feedback, poles_move, integral_action,
               kf_noise_model, kf_sawtooth, oc_cost_parts, oc_lagrange, oc_bilinear_plant, oc_quartic,
               me_effort_spread, runaway_push, me_inputs, me_cost_vs_N,
               plan_vs_feedback, sweep_diagram, cost_to_go, riccati_cobweb, lyap_price,
               sum_to_integral, inductor_leak,
               lqr_areas, lqr_sweep, lqr_car_response, lqr_tradeoff, mpc_receding,
               sample_rate, diff_eq_block, pi_code, pendulum_nonlinear, two_views, near_equilibrium, stable_node,
               jacobian_slopes, pendulum_two_eq, tunnel_load, limit_cycle, fragile_centre, divergence_area,
               bendixson_examples, ct_dt_equilibrium, vdot_along, energy_levels, radially_unbounded, lasalle_flats,
               better_V, region_attraction, dt_lyapunov, lyap_bowl, lyap_integral, lyap_hand_check, dt_lyap_scalar,
               indirect_disc, gd_steps, relay_df, relay_cycle, pendulum_motor, feedback_lin, sliding_mode, cbf_filter,
               wave29_01_boat, wave29_01_wrong_drag, wave29_01_loop_ratio,
               wave29_02_feedforward, wave29_02_requirements, wave29_02_robustness,
               wave29_03_tank, wave29_03_suspension,
               wave29_04_rc_highpass, wave29_04_noninverting, wave29_04_loaded, wave29_04_mesh,
               wave29_05_single, wave29_05_springs, wave29_05_two_mass_values,
               wave29_06_two_inertia, wave29_06_reflect, wave29_06_torque_speed, wave29_06_motor_speeds,
               wave29_07_linearise, wave29_07_identify, wave29_07_standard_form,
               wave29_08_analogy, wave29_08_thermal_circuit, wave29_08_thermal_step, wave29_08_thermal_parallel, wave29_08_tank, wave29_08_orifice,
               wave29_11_motor, wave29_11_mimo_bars):
        fn()
    print('all numbers check out')
