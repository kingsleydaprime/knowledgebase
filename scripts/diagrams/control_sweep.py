"""Draw the pictures added in the control theory picture sweep (from 2026-12-09), and check their numbers.

    python3 scripts/diagrams/control_sweep.py      # run from the vault root

The sweep (scripts/missing-pictures.py) found control lessons with no pictures and equation blocks
with no picture beside them. This script draws the pictures for them. Every number a picture
shows is computed here and asserted against the value the lesson prints.
Output: control-theory/images/sweep-*.svg.

Batch 1a (2026-12-09): modelling 1-5 (lessons 03-07).
"""
import cmath
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from svgkit import INK, Svg  # noqa: E402
from maths_sweep import BLUE, GREEN, GREY, LIGHT, ORANGE, PURPLE, RED, Plot, arrow, box  # noqa: E402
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


if __name__ == '__main__':
    for fn in (car_model, analogy, laplace_map,
               rlc_step, mesh_current, opamp_pi, loading,
               two_mass, two_mass_modes,
               two_inertia, gears, reflect, dc_motor, torque_speed):
        fn()
    print('all numbers check out')
