"""Draw the pictures added in the control theory picture sweep (from 2026-12-09), and check their numbers.

    python3 scripts/diagrams/control_sweep.py      # run from the vault root

The sweep (scripts/missing-pictures.py) found control lessons with no pictures and equation blocks
with no picture beside them. This script draws the pictures for them. Every number a picture
shows is computed here and asserted against the value the lesson prints.
Output: control-theory/images/sweep-*.svg.

Batch 1a (2026-12-09): modelling 1-5 (lessons 03-07).
Batch 1b (2026-12-09): block diagrams to steady-state error (lessons 09-19).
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


if __name__ == '__main__':
    for fn in (car_model, analogy, laplace_map,
               rlc_step, mesh_current, opamp_pi, loading,
               two_mass, two_mass_modes,
               two_inertia, gears, reflect, dc_motor, torque_speed,
               one_block, cruise_loop, mimo, mason_parts, delta_touching, wn_speed,
               feedback_moves_poles, routh_free_check, routh_column_K, routh_K_responses,
               routh_special_roots, param_T,
               type0_vs_type1, three_inputs, gain_design,
               nonunity_equiv, negative_error, disturbance_loop, disturbance_response):
        fn()
    print('all numbers check out')
