"""Draw the pictures for the three SSG 435 mock exams, and check every number and mark in them.

    python3 scripts/diagrams/ssg435_mocks.py      # run from the vault root

The papers are old-unilag-systems-engineering/400l/ssg-435-mock-exam-1.md to -3.md: 1 = 2024/25, 2 and 3 are ours.
The answers are computed here and each one must be printed in its paper.
Output: control-theory/images/ssg435-m<paper>-*.svg.
"""
import cmath
import math
import os
import re
import sys
from multiprocessing import Pool

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from control_sweep import (BLUE, GREEN, GREY, INK, ORANGE, OUT, PURPLE, RED, Plot, Svg, arrow, back_branch, blk, branch,  # noqa: E402
                           capacitor, damper, deg, frame, ground, inductor, kgrid, label, locus_points, logcurve, logplot,
                           logx_ticks, mass, node, peval, poly, resistor, rk4, roots, source, splane, spring, sumj, tf_step,
                           vec, wall, wire, xmark)

Svg.subscripts = True
PAPER = 'old-unilag-systems-engineering/400l/ssg-435-mock-exam-%d.md'


def save(s, name):
    s.save(f'ssg435-{name}.svg', OUT)


def near(a, b, tol=1e-6):
    assert abs(a - b) <= tol, (a, b)


def overshoot(z):
    return 100 * math.exp(-math.pi * z / math.sqrt(1 - z * z))


def zeta_for(os_):
    return -math.log(os_) / math.sqrt(math.pi ** 2 + math.log(os_) ** 2)


# ================================================================ Mock 1: sums

def Kof(s, a):
    """The gain that puts a root of s^2(s + a) + K(s + 1) = 0 at s."""
    return -s * s * (s + a) / (s + 1)


AUTO = [1, 3, 12, -16, 0]                                          # s(s - 1)(s^2 + 4s + 16)
FOUR = [1, 12, 64, 128, 0]                                         # s(s + 4)(s^2 + 8s + 32)
WN, ZT = 0.18, round(zeta_for(0.16), 3)
PC, KT = 2 * ZT * WN, WN ** 2                                      # lead pole and total gain of the lead design


def auto_breaks():
    """Real solutions of dK/ds = 0 for the autopilot, with their gains."""
    # K = -D/(s + 1): D'(s + 1) - D = 0
    c = [4 - 1, 9 + 4 - 3, 24 + 9 - 12, -16 + 24 + 16, -16]
    out = sorted((r.real for r in roots(c) if abs(r.imag) < 1e-9))
    return [(s, -peval(AUTO, s) / (s + 1)) for s in out]


# ================================================================ pictures

def clip_locus(s, pl, num, den, Ks, col=BLUE):
    """Draw every branch as a line: each root is joined to the nearest root at the next gain."""
    sets = [locus_points(num, den, [K]) for K in sorted(Ks)]
    paths = [[z] for z in sets[0]]
    for zs in sets[1:]:
        left = list(zs)
        for p in paths:
            z = min(left, key=lambda r: abs(r - p[-1]))
            left.remove(z)
            p.append(z)
    for p in paths:
        run = []
        for z in p + [None]:
            if z is not None and pl.xr[0] <= z.real <= pl.xr[1] and pl.yr[0] <= z.imag <= pl.yr[1]:
                q = (pl.X(z.real), pl.Y(z.imag))
                if not run or math.hypot(q[0] - run[-1][0], q[1] - run[-1][1]) > 1.5:
                    run.append(q)
            elif run:
                if len(run) > 1:
                    s.path('M ' + ' L '.join(f'{x:.1f} {y:.1f}' for x, y in run), col, 3)
                run = []


def marks(s, pl, poles, zeros):
    for p in poles:
        p = complex(p)
        xmark(s, pl.X(p.real), pl.Y(p.imag), RED)
    for z in zeros:
        s.circle(pl.X(z), pl.Y(0), 6, 'white', GREEN)


def step(num, den, t1):
    return tf_step(num, den, t1)


def draw_m1():
    s = Svg(760, 230, 'Block diagram for Question 1(b). The input R meets a summing point, then a block 4, then a second summing point, then '
                      'the block 1/(s + 1), then the block 5/(s + 2), then the output C. A block 2 feeds the output of 1/(s + 1) back to the '
                      'second summing point with a minus sign. C is fed back to the first summing point with a minus sign')
    y = 80
    arrow(s, 20, y, 68, y)
    label(s, 26, y - 12, 'R', RED, 14)
    sumj(s, 80, y)
    arrow(s, 92, y, 130, y)
    blk(s, 132, y - 22, 60, 44, '4')
    arrow(s, 192, y, 248, y)
    sumj(s, 260, y)
    arrow(s, 272, y, 318, y)
    blk(s, 320, y - 22, 90, 44, '1/(s + 1)')
    arrow(s, 410, y, 508, y)
    blk(s, 510, y - 22, 90, 44, '5/(s + 2)')
    arrow(s, 600, y, 710, y)
    label(s, 724, y + 5, 'C', PURPLE, 14)
    s.circle(455, y, 3.5, INK)
    s.line(455, y, 455, 145, INK, 2)
    arrow(s, 455, 145, 397, 145)
    blk(s, 335, 125, 60, 40, '2', ORANGE)
    s.line(335, 145, 260, 145, INK, 2)
    arrow(s, 260, 145, 260, y + 14)
    s.circle(650, y, 3.5, INK)
    s.path(f'M 650 {y} L 650 200 L 80 200', INK, 2)
    arrow(s, 80, 200, 80, y + 14)
    save(s, 'm1-blocks')

    s = Svg(760, 330, 'The reduction in three stages. First the inner loop becomes 1/(s + 3). Then the three blocks in series become '
                      '20/((s + 2)(s + 3)). Then the unity loop closes to 20/(s squared + 5s + 26)')
    for i, (t, bl) in enumerate((('1. Close the inner loop', [('4', 60), ('1/(s + 3)', 100), ('5/(s + 2)', 100)]),
                                 ('2. Multiply the blocks in series', [('20/((s + 2)(s + 3))', 200)]))):
        y = 55 + i * 115
        label(s, 20, y - 28, t, INK, 13, 'start')
        arrow(s, 60, y, 108, y)
        label(s, 48, y + 5, 'R', RED, 14)
        sumj(s, 120, y)
        x = 132
        for k, (txt, w) in enumerate(bl):
            arrow(s, x, y, x + 38, y)
            blk(s, x + 40, y - 20, w, 40, txt, GREEN if i == 0 and k == 1 or i == 1 else BLUE)
            x += 40 + w
        arrow(s, x, y, x + 80, y)
        label(s, x + 94, y + 5, 'C', PURPLE, 14)
        s.circle(x + 40, y, 3.5, INK)
        s.path(f'M {x + 40} {y} L {x + 40} {y + 45} L 120 {y + 45}', INK, 2)
        arrow(s, 120, y + 45, 120, y + 14)
    y = 290
    label(s, 20, y - 28, '3. Close the outer loop', INK, 13, 'start')
    label(s, 48, y + 5, 'R', RED, 14)
    arrow(s, 60, y, 170, y)
    blk(s, 172, y - 20, 200, 40, '20/(s² + 5s + 26)', GREEN)
    arrow(s, 372, y, 480, y)
    label(s, 494, y + 5, 'C', PURPLE, 14)
    save(s, 'm1-reduced')

    s = Svg(780, 350, 'Three root loci of s squared (s + a) + K(s + 1) = 0. For a = 10 the loop from the origin meets the real axis at -2.5 and '
                      'the branches leave it again at -4. For a = 9 all three branches meet at -3. For a = 8 the curved branches never touch '
                      'the real axis between the pole at -8 and the zero at -1')
    for i, a in enumerate((10, 9, 8)):
        pl = splane(s, 20 + i * 255, 310, 230, 250, (-11, 1.5), (-6.8, 6.8), xt=(-10, -5), yt=(-5, 5), title=f'a = {a}')
        c = (1 - a) / 2
        s.line(pl.X(c), 310, pl.X(c), 60, GREY, 1.2, '5 4')
        clip_locus(s, pl, [1, 1], [1, a, 0, 0], kgrid(1e-3, 500, 260) + [16 + 0.08 * k for k in range(220)] + [27 + g * 10 ** (-j / 4) for j in range(17) for g in (1, -1)])
        marks(s, pl, [0, -a], [-1])
        for b in {10: (-2.5, -4), 9: (-3,), 8: ()}[a]:
            s.circle(pl.X(b), pl.Y(0), 4.5, ORANGE)
            s.line(pl.X(b), pl.Y(0) + 5, pl.X(b + (0.9 if b == -2.5 else -1.7)), pl.Y(-2.4), GREY, 1)
            label(s, pl.X(b + (0.9 if b == -2.5 else -1.7)), pl.Y(-3.3), f'{b:g}'.replace('-', '−'), ORANGE, 12)
        label(s, pl.X(c) - 4, 74, f'{c:g}'.replace('-', '−'), GREY, 12, 'end')
    s.text(390, 342, 'Red crosses: open-loop poles (two at 0). Green ring: the zero at −1. Dashed: the asymptotes, at the centroid.', 12, GREY)
    save(s, 'm1-locus-a')

    s = Svg(700, 400, 'Root locus of the autopilot. Poles at 0, 1 and -2 plus or minus 3.46j, zero at -1. The branches from 0 and 1 meet at '
                      '0.45, go into the right half-plane, come back across the imaginary axis at 1.56j and meet the real axis at -2.26. The '
                      'complex branches cross into the right half-plane at 2.56j')
    pl = splane(s, 40, 370, 600, 340, (-6, 4), (-5.6, 5.6), xt=(-5, -4, -3, -1, 1, 2, 3), yt=(-4, 4))
    clip_locus(s, pl, [1, 1], AUTO, kgrid(1e-2, 400, 350) + [65 + 0.05 * k for k in range(140)])
    marks(s, pl, [0, 1, complex(-2, 12 ** .5), complex(-2, -12 ** .5)], [-1])
    for w, t in ((1.56, 'K = 23.3, ω = 1.56'), (2.56, 'K = 35.7, ω = 2.56')):
        for sg in (1, -1):
            s.circle(pl.X(0), pl.Y(sg * w), 5, ORANGE)
        s.line(pl.X(0) + 6, pl.Y(w), pl.X(2.1), pl.Y(w + 0.5), GREY, 1)
        label(s, pl.X(2.15), pl.Y(w + 0.5) + 4, t, ORANGE, 12, 'start')
    for (b, _), dx, an in zip(auto_breaks(), (-12, 16), ('end', 'start')):
        s.circle(pl.X(b), pl.Y(0), 5, PURPLE)
        label(s, pl.X(b) + dx, pl.Y(0) - 12, f'{b:.2f}'.replace('-', '−'), PURPLE, 12, an)
    save(s, 'm1-autopilot')

    s = Svg(700, 400, 'Root locus of s to the 4 + 12 s cubed + 64 s squared + 128 s + K = 0. Four branches start at 0, -4 and -4 plus or minus 4j. '
                      'The real ones meet at -1.577 and turn right, crossing the imaginary axis at 3.27j. The asymptotes leave -3 at 45 and 135 degrees')
    pl = splane(s, 40, 370, 600, 340, (-10, 4), (-7, 7), xt=(-8, -6, -2, 2), yt=(-6, 6))
    for d in ((1, 1), (1, -1), (-1, 1), (-1, -1)):
        s.line(pl.X(-3), pl.Y(0), pl.X(-3 + 6.8 * d[0]), pl.Y(6.8 * d[1]), GREY, 1.2, '5 4')
    clip_locus(s, pl, [1], FOUR, kgrid(1e-1, 12000, 400) + [83 + 0.02 * k for k in range(60)])
    marks(s, pl, [0, -4, complex(-4, 4), complex(-4, -4)], [])
    for sg in (1, -1):
        s.circle(pl.X(0), pl.Y(sg * math.sqrt(128 / 12)), 5, ORANGE)
    label(s, pl.X(0.35), pl.Y(3.0), 'K = 568.9, ω = 3.27', ORANGE, 12, 'start')
    s.circle(pl.X(-1.577), pl.Y(0), 5, PURPLE)
    s.line(pl.X(-1.577), pl.Y(0) + 6, pl.X(-1.9), pl.Y(-2.6), GREY, 1)
    label(s, pl.X(-1.9), pl.Y(-3.1), '−1.577, K = 83.6', PURPLE, 12)
    label(s, pl.X(-3), pl.Y(0) - 18, '−3', GREY, 12)
    save(s, 'm1-fourth')

    # P, PD, PID on 1/(s^2 + 2s + 4)
    s = Svg(700, 340, 'Step responses of one plant. P alone swings to 1.08 and settles at 0.75. Adding D removes most of the swing but still settles at 0.75. '
                      'Adding I as well settles at 1, with no error')
    pl = Plot(s, 70, 280, 580, 230, (0, 6), (0, 1.25))
    pl.axes(xt=range(7), yt=(0, 0.25, 0.5, 0.75, 1), xl='time (s)', yl='output (the command is 1)')
    s.line(pl.X(0), pl.Y(1), pl.X(6), pl.Y(1), GREY, 1.2, '5 4')
    runs = (([12], [1, 2, 16], ORANGE), ([4, 12], [1, 6, 16], GREEN), ([4, 12, 20], [1, 6, 16, 20], BLUE))
    ends = []
    for num, den, col in runs:
        ts, ys = step(num, den, 6)
        poly(pl, ts, ys, col)
        ends.append((max(ys), ys[-1]))
    near(ends[0][0], 0.75 * (1 + overshoot(0.25) / 100), 2e-3)
    near(ends[1][1], 0.75, 2e-3)
    near(ends[2][1], 1, 2e-2)
    assert round(ends[0][0], 2) == 1.08
    label(s, pl.X(0.95), pl.Y(1.14), 'P only', ORANGE, 13, 'start')
    label(s, pl.X(4.2), pl.Y(0.64), 'P and D: stops at 0.75', GREEN, 13, 'start')
    label(s, pl.X(4.2), pl.Y(1.08), 'P, I and D: reaches 1', BLUE, 13, 'start')
    save(s, 'm1-pid')

    s = Svg(760, 350, 'Left: the lead zero sits on the plant pole at -0.1, the lead pole is at -0.1814, and the new locus goes straight up through the target '
                      '-0.0907 + 0.1555j. Right: the step response overshoots by 30.5 percent before the lead and by 16 percent after it')
    pl = splane(s, 30, 310, 300, 250, (-0.24, 0.04), (-0.23, 0.23), xt=(), yt=(), title='The locus with the lead')
    clip_locus(s, pl, [1], [1, PC, 0], kgrid(1e-5, 0.09, 200) + [0.0082 + 1e-6 * k for k in range(60)])
    marks(s, pl, [0, -0.1, -PC], [])
    s.circle(pl.X(-0.1), pl.Y(0), 9, 'none', GREEN)
    label(s, pl.X(-0.1) - 2, pl.Y(0) + 26, '−0.1', GREEN, 12, 'end')
    label(s, pl.X(-PC), pl.Y(0) + 26, '−0.1814', RED, 12)
    t = complex(-ZT * WN, WN * math.sqrt(1 - ZT ** 2))
    for sg in (1, -1):
        s.circle(pl.X(t.real), pl.Y(sg * t.imag), 5.5, ORANGE)
    label(s, pl.X(t.real) - 10, pl.Y(t.imag) + 4, '−0.0907 + 0.1555j', ORANGE, 12, 'end')
    pl = Plot(s, 420, 290, 310, 220, (0, 80), (0, 1.4))
    pl.axes(xt=(0, 20, 40, 60, 80), yt=(0, 0.5, 1), xl='time (s)', yl='output')
    s.line(pl.X(0), pl.Y(1), pl.X(80), pl.Y(1), GREY, 1.2, '5 4')
    ts, before = step([0.02], [1, 0.1, 0.02], 80)
    poly(pl, ts, before, GREY)
    ts, after = step([KT], [1, PC, KT], 80)
    poly(pl, ts, after, BLUE)
    assert round(100 * max(before) - 100, 1) == 30.5 and round(100 * max(after) - 100) == 16
    cross = lambda lv: next(t for t, y in zip(ts, after) if y >= lv)  # noqa: E731
    assert round(cross(0.9) - cross(0.1), 1) == 9.2, cross(0.9) - cross(0.1)
    label(s, pl.X(31), pl.Y(1.27), 'before: 30.5% over', GREY, 12, 'start')
    label(s, pl.X(40), pl.Y(0.8), 'with the lead: 16% over', BLUE, 12, 'start')
    save(s, 'm1-lead')

    s = Svg(780, 310, 'An op-amp lead compensator. The input goes through R1 in parallel with C1 to the minus input of the first op-amp. R2 in parallel with C2 '
                      'joins its output back to the minus input. Both plus inputs are grounded. A second op-amp with input resistor R3 and feedback '
                      'resistor R4 turns the sign back')

    def amp(x, y):
        s.path(f'M {x} {y - 40} L {x} {y + 40} L {x + 80} {y} Z', INK, 2, fill='white')
        label(s, x + 8, y - 14, '−', INK, 16, 'start')
        label(s, x + 8, y + 26, '+', INK, 15, 'start')
        wire(s, x, y + 20, x - 20, y + 20)
        wire(s, x - 20, y + 20, x - 20, y + 60)
        ground(s, x - 20, y + 60, 30)

    def par(x1, x2, y, r, c, rl, cl):
        wire(s, x1, y - 22, x1, y + 22)
        wire(s, x2, y - 22, x2, y + 22)
        resistor(s, x1, y - 22, x2, y - 22, r)
        capacitor(s, x1, y + 22, x2, y + 22, c)
        label(s, (x1 + x2) / 2, y - 36, rl, r, 13)
        label(s, (x1 + x2) / 2, y + 50, cl, c, 13)
    s.circle(30, 170, 4, INK)
    label(s, 30, 156, 'V_i', RED, 14)
    wire(s, 30, 170, 60, 170)
    par(60, 160, 170, ORANGE, GREEN, 'R₁', 'C₁')
    wire(s, 160, 170, 240, 170)
    amp(240, 190)
    wire(s, 200, 170, 200, 75)
    wire(s, 200, 75, 225, 75)
    par(225, 325, 75, ORANGE, GREEN, 'R₂', 'C₂')
    wire(s, 325, 75, 350, 75)
    wire(s, 350, 75, 350, 190)
    wire(s, 320, 190, 400, 190)
    resistor(s, 400, 190, 490, 190, ORANGE)
    label(s, 445, 174, 'R₃', ORANGE, 13)
    wire(s, 490, 190, 560, 190)
    amp(560, 210)
    wire(s, 520, 190, 520, 110)
    resistor(s, 520, 110, 670, 110, ORANGE)
    label(s, 595, 94, 'R₄', ORANGE, 13)
    wire(s, 670, 110, 670, 210)
    wire(s, 640, 210, 710, 210)
    for x, y in ((200, 170), (350, 190), (520, 190), (670, 210)):
        s.circle(x, y, 3.5, INK)
    s.circle(710, 210, 4, INK)
    label(s, 732, 215, 'V_o', BLUE, 14)
    label(s, 270, 300, 'lead stage (turns the sign over)', GREY, 12)
    label(s, 595, 300, 'inverter (turns it back)', GREY, 12)
    save(s, 'm1-opamp-lead')


def draw_m2():
    s = Svg(760, 280, 'Left: a 2 kg mass between a wall and an applied force f, held by a spring of 50 N/m and a damper of 8 N s/m side by side. Right: the '
                      'matching series circuit with a source v, an inductor of 2 H, a resistor of 8 ohms and a capacitor of 0.02 F')
    wall(s, 40, 60, 200)
    spring(s, 40, 95, 170, 95, ORANGE)
    damper(s, 40, 165, 170, 165, GREEN)
    mass(s, 170, 75, 90, 110, '2 kg')
    label(s, 105, 72, 'k = 50 N/m', ORANGE, 12)
    label(s, 105, 198, 'b = 8 N s/m', GREEN, 12)
    arrow(s, 260, 130, 325, 130, RED)
    label(s, 332, 135, 'f', RED, 14, 'start')
    s.line(215, 60, 215, 40, GREY, 1.2)
    arrow(s, 215, 46, 265, 46, BLUE)
    label(s, 272, 51, 'x', BLUE, 14, 'start')
    source(s, 440, 60, 210, 'v')
    inductor(s, 440, 60, 570, 60, BLUE)
    resistor(s, 570, 60, 690, 60, GREEN)
    wire(s, 690, 60, 690, 90)
    capacitor(s, 690, 90, 690, 180, ORANGE)
    wire(s, 690, 180, 690, 210)
    wire(s, 690, 210, 440, 210)
    label(s, 505, 40, 'L = 2 H', BLUE, 12)
    label(s, 630, 40, 'R = 8 Ω', GREEN, 12)
    label(s, 672, 140, 'C = 0.02 F', ORANGE, 12, 'end')
    label(s, 180, 262, 'mass, spring and damper', GREY, 12)
    label(s, 565, 262, 'its force–voltage twin', GREY, 12)
    save(s, 'm2-analogy')

    s = Svg(640, 330, 'Step response of the 2 kg mass to a 10 N push: it peaks at 0.251 m at 0.69 s, 25.4 percent past its final 0.2 m, and settles by about 2 s')
    pl = Plot(s, 70, 270, 530, 220, (0, 3), (0, 0.28))
    pl.axes(xt=(0, 0.5, 1, 1.5, 2, 2.5, 3), yt=(0, 0.1, 0.2), xl='time (s)', yl='position (m)')
    s.line(pl.X(0), pl.Y(0.2), pl.X(3), pl.Y(0.2), GREY, 1.2, '5 4')
    ts, ys = step([5], [1, 4, 25], 3)
    poly(pl, ts, ys, BLUE)
    i = max(range(len(ys)), key=ys.__getitem__)
    near(ys[i], 0.2 * (1 + overshoot(0.4) / 100), 1e-4)
    assert round(ys[i], 3) == 0.251 and round(ts[i], 2) == 0.69
    pl.dot(ts[i], ys[i], ORANGE)
    label(s, pl.X(ts[i]) + 10, pl.Y(ys[i]) + 2, '0.251 m, 25.4% over', ORANGE, 12, 'start')
    s.line(pl.X(2), pl.Y(0), pl.X(2), pl.Y(0.23), GREEN, 1.4, '4 3')
    label(s, pl.X(2) + 6, pl.Y(0.03), 'settled: 2 s', GREEN, 12, 'start')
    save(s, 'm2-mass-step')

    s = Svg(720, 290, 'Signal flow graph with nodes x1 to x5 in a row. Branches: x1 to x2 gain 1, x2 to x3 gain 3, x3 to x4 gain 2, x4 to x5 gain 4, x3 back to '
                      'x2 gain -2, x5 back to x4 gain -1, and a long branch from x1 to x4 gain 5')
    X, y = [60, 210, 360, 510, 660], 150
    for i, g in enumerate(('1', '3', '2', '4')):
        branch(s, X[i], y, X[i + 1], y, g)
    s.path(f'M {X[0]} {y} Q {(X[0] + X[3]) / 2} {y + 200} {X[3]} {y}', PURPLE, 2)
    mx = (X[0] + X[3]) / 2
    for d in (0.5, -0.5):
        s.line(mx + 5, y + 100, mx + 5 - 9 * math.cos(d), y + 100 - 9 * math.sin(d), PURPLE, 2)
    label(s, mx, y + 122, '5', PURPLE, 13)
    back_branch(s, X[2], X[1], y, '−2')
    back_branch(s, X[4], X[3], y, '−1')
    for i, x in enumerate(X):
        s.circle(x, y, 5, INK)
        label(s, x, y + 24, f'x{"₁₂₃₄₅"[i]}', INK, 14)
    label(s, 285, 60, 'loop L₁', ORANGE, 12)
    label(s, 585, 60, 'loop L₂', ORANGE, 12)
    save(s, 'm2-sfg')

    s = Svg(700, 320, 'Closed-loop step responses for three gains. K = 54 settles, K = 162 keeps swinging by the same amount, K = 200 swings wider and wider')
    pl = Plot(s, 60, 260, 600, 210, (0, 8), (-1, 3))
    pl.axes(xt=range(0, 9, 2), yt=(-1, 0, 1, 2, 3), xl='time (s)', yl='output')
    for K, col in ((200, RED), (162, ORANGE), (54, BLUE)):
        ts, ys = step([K], [1, 9, 18, K], 8)
        k = next((i for i, v in enumerate(ys) if not -1 <= v <= 3), len(ys))
        poly(pl, ts[:k], ys[:k], col)
    for i, (t, col) in enumerate((('K = 54: settles', BLUE), ('K = 162: swings for ever', ORANGE), ('K = 200: grows', RED))):
        label(s, 90 + i * 200, 24, t, col, 13, 'start')
    save(s, 'm2-gains')

    s = Svg(640, 330, 'Following the ramp 2t with K = 54. The output runs beside the ramp and stays 0.667 behind it')
    pl = Plot(s, 60, 270, 530, 220, (0, 4), (0, 8))
    pl.axes(xt=range(5), yt=(0, 2, 4, 6, 8), xl='time (s)', yl='position')
    ts, ys = tf_step([54], [1, 9, 18, 54], 4, u=lambda t: 2 * t)
    s.line(pl.X(0), pl.Y(0), pl.X(4), pl.Y(8), GREY, 2, '6 4')
    poly(pl, ts, ys, BLUE)
    long = tf_step([54], [1, 9, 18, 54], 12, u=lambda t: 2 * t)
    near(24 - long[1][-1], 2 / 3, 2e-3)
    label(s, pl.X(2.3), pl.Y(6.2), 'ramp 2t', GREY, 13, 'end')
    label(s, pl.X(2.6), pl.Y(3.4), 'output: 0.667 behind', BLUE, 13, 'start')
    save(s, 'm2-ramp')

    s = Svg(640, 330, 'Step responses. Proportional control alone with Kp = 1.25 stops at 0.714. The PI controller with Ki = 6.25 reaches 1')
    pl = Plot(s, 60, 270, 530, 220, (0, 2.5), (0, 1.3))
    pl.axes(xt=(0, 0.5, 1, 1.5, 2, 2.5), yt=(0, 0.5, 1), xl='time (s)', yl='output')
    s.line(pl.X(0), pl.Y(1), pl.X(2.5), pl.Y(1), GREY, 1.2, '5 4')
    ts, ys = step([5], [1, 7], 2.5)
    poly(pl, ts, ys, ORANGE)
    near(ys[-1], 5 / 7, 1e-3)
    ts, ys = step([5, 25], [1, 7, 25], 2.5)
    poly(pl, ts, ys, BLUE)
    near(ys[-1], 1, 2e-2)
    label(s, pl.X(1.3), pl.Y(0.6), 'P only: stops at 0.714', ORANGE, 13, 'start')
    label(s, pl.X(1.3), pl.Y(1.1), 'PI: reaches 1', BLUE, 13, 'start')
    save(s, 'm2-pi')

    s = Svg(720, 320, 'The best input and the state it makes. The input rises from 1.654 to 12.22 while the state climbs from 0 to 3 in one second')
    c = 6 / math.sinh(2)
    for i, (f, hi, yl, col, a, b) in enumerate(((lambda t: c * math.exp(2 * t), 14, 'input u', ORANGE, '1.654', '12.22'),
                                                (lambda t: c / 2 * math.sinh(2 * t), 3.5, 'state x', BLUE, '0', '3'))):
        pl = Plot(s, 60 + i * 350, 260, 280, 200, (0, 1), (0, hi))
        pl.axes(xt=(0, 0.5, 1), yt=(0, 5, 10) if i == 0 else (0, 1, 2, 3), xl='time (s)', yl=yl)
        pl.curve(f, col, 0, 1)
        pl.dot(0, f(0), col)
        pl.dot(1, f(1), col)
        near(f(0), float(a), 1e-3)
        near(f(1), float(b), 5e-3)
        label(s, pl.X(0) + 10, pl.Y(f(0)) - 10, a, col, 12, 'start')
        label(s, pl.X(1) - 12, pl.Y(f(1)) - 2, b, col, 12, 'end')
    save(s, 'm2-optimal')

    s = Svg(760, 300, 'Model-reference adaptive control. The command uc goes to the reference model, giving ym, and to the controller theta, whose output u drives the '
                      'plant, giving y. A summing point forms e = y - ym. The error e enters the adjustment block, which changes theta')
    label(s, 24, 165, 'u_c', RED, 14)
    s.line(44, 160, 90, 160, INK, 2)
    s.circle(90, 160, 3.5, INK)
    s.line(90, 160, 90, 60, INK, 2)
    arrow(s, 90, 60, 268, 60)
    blk(s, 270, 38, 180, 44, 'reference model', GREEN)
    s.line(450, 60, 620, 60, INK, 2)
    arrow(s, 620, 60, 620, 146)
    label(s, 530, 50, 'y_m', GREEN, 13)
    arrow(s, 90, 160, 148, 160)
    blk(s, 150, 138, 130, 44, 'controller θ', ORANGE)
    arrow(s, 280, 160, 368, 160)
    label(s, 324, 150, 'u', INK, 13)
    blk(s, 370, 138, 110, 44, 'plant', BLUE)
    arrow(s, 480, 160, 606, 160)
    label(s, 540, 150, 'y', BLUE, 13)
    sumj(s, 620, 160, top='−', left='+', bottom='')
    s.path('M 620 172 L 620 250', INK, 2)
    arrow(s, 620, 250, 452, 250)
    label(s, 640, 215, 'e = y − y_m', RED, 13, 'start')
    blk(s, 270, 228, 180, 44, 'adjustment rule', PURPLE)
    s.line(270, 250, 215, 250, PURPLE, 2)
    arrow(s, 215, 250, 215, 184, PURPLE)
    save(s, 'm2-mrac')


L3 = lambda w: 40 / (1j * w * (1j * w + 2) * (1j * w + 10))  # noqa: E731
T0 = lambda w: 12 / ((1j * w + 1) * (1j * w + 2) * (1j * w + 3))  # noqa: E731


def bisect(f, a, b):
    for _ in range(80):
        m = (a + b) / 2
        a, b = (m, b) if (f(a) > 0) == (f(m) > 0) else (a, m)
    return a


def pcurve(s, pl, pts, col, w=2.5, dash=None):
    s.path('M ' + ' L '.join(f'{pl.X(z.real):.1f} {pl.Y(z.imag):.1f}' for z in pts), col, w, dash=dash)


def draw_m3():
    s = Svg(720, 500, 'Bode plot of 40/(s(s + 2)(s + 10)). Top: straight lines fall at 20, then 40 after 2 rad/s, then 60 dB per decade after 10 rad/s, passing 6 dB at 1, '
                      '0 dB at 2 and -28 dB at 10. Bottom: the phase falls from -90 towards -270 degrees and passes -180 at 4.47 rad/s')
    pl = logplot(s, 70, 230, 600, 190, (0.1, 100), (-90, 40))
    frame(pl, yt=(-80, -60, -40, -20, 0, 20, 40), yl='gain (dB)')
    logx_ticks(pl, (0.1, 1, 2, 10, 100))
    s.line(pl.x0, pl.Y(0), pl.x0 + pl.w, pl.Y(0), GREY, 1, '4 4')
    a = lambda w: 20 * math.log10(2 / w) - (20 * math.log10(w / 2) if w > 2 else 0) - (20 * math.log10(w / 10) if w > 10 else 0)  # noqa: E731
    logcurve(pl, a, 0.1, 100, ORANGE)
    logcurve(pl, lambda w: 20 * math.log10(abs(L3(w))), 0.1, 100, BLUE, width=1.8, dash='6 4')
    for w, t, dx, dy in ((1, '6 dB', 8, -8), (2, '0 dB', 10, -8), (10, '−28 dB', 10, -6)):
        pl.dot(math.log10(w), a(w), ORANGE)
        label(s, pl.X(math.log10(w)) + dx, pl.Y(a(w)) + dy, t, ORANGE, 12, 'start')
    label(s, pl.X(-0.6), pl.Y(26), '−20', INK, 12, 'start')
    label(s, pl.X(0.72), pl.Y(-10), '−40', INK, 12, 'start')
    label(s, pl.X(1.5), pl.Y(-50), '−60 dB per decade', INK, 12, 'start')
    label(s, 90, 210, 'orange: straight lines, blue dashes: true curve', GREY, 12, 'start')
    pl = logplot(s, 70, 455, 600, 160, (0.1, 100), (-280, -80))
    frame(pl, yt=(-270, -180, -90), xl='', yl='phase (degrees)')
    logx_ticks(pl, (0.1, 1, 10, 100))
    s.line(pl.x0, pl.Y(-180), pl.x0 + pl.w, pl.Y(-180), GREY, 1, '4 4')
    logcurve(pl, lambda w: -90 - math.degrees(math.atan(w / 2) + math.atan(w / 10)), 0.1, 100, BLUE)
    pl.dot(math.log10(20) / 2, -180, RED)
    label(s, pl.X(math.log10(20) / 2) + 10, pl.Y(-180) - 8, '−180° at 4.47 rad/s', RED, 12, 'start')
    save(s, 'm3-bode')

    s = Svg(700, 400, 'Polar plot of 12/((s + 1)(s + 2)(s + 3)). It starts at 2 on the positive real axis, curves down through -1.2j at 1 rad/s, crosses the '
                      'negative real axis at -0.2 at 3.32 rad/s and ends at the origin. The point -1 is outside the curve')
    pl = Plot(s, 40, 370, 620, 340, (-1.4, 2.4), (-1.7, 0.38))
    s.line(40, pl.Y(0), 660, pl.Y(0), INK, 1.3)
    s.line(pl.X(0), 30, pl.X(0), 370, INK, 1.3)
    label(s, 655, pl.Y(0) - 8, 'Re', GREY, 12, 'end')
    label(s, pl.X(0) + 8, 42, 'Im', GREY, 12, 'start')
    pcurve(s, pl, [T0(0.001 * 1.02 ** k) for k in range(600)], BLUE)
    for w, t, dx, dy, an in ((0, '2 (ω = 0)', 0, -12, 'middle'), (1, '−1.2j (ω = 1)', -12, 6, 'end'), (math.sqrt(11), '−0.2 (ω = 3.32)', -4, -12, 'end')):
        z = T0(w)
        pl.dot(z.real, z.imag, ORANGE)
        label(s, pl.X(z.real) + dx, pl.Y(z.imag) + dy, t, ORANGE, 13, an)
    xmark(s, pl.X(-1), pl.Y(0), RED)
    label(s, pl.X(-1), pl.Y(0) + 26, '−1', RED, 14)
    z1, z2 = T0(0.55), T0(0.62)
    vec(s, pl, z1, z2, BLUE, 2.5)
    save(s, 'm3-polar')

    s = Svg(640, 420, 'Inverse polar plot of the same loop. It starts at 0.5, rises through 0.833j at 1 rad/s, crosses the negative real axis at -5 at 3.32 rad/s '
                      'and goes off to infinity. The point -1 lies between the origin and the crossing')
    pl = Plot(s, 40, 390, 560, 350, (-6.5, 1.5), (-2.2, 2.8))
    s.line(40, pl.Y(0), 600, pl.Y(0), INK, 1.3)
    s.line(pl.X(0), 40, pl.X(0), 390, INK, 1.3)
    label(s, 595, pl.Y(0) - 8, 'Re', GREY, 12, 'end')
    label(s, pl.X(0) + 8, 52, 'Im', GREY, 12, 'start')
    pts = [1 / T0(0.005 * k) for k in range(730)]
    pcurve(s, pl, [z for z in pts if z.real > -6.4 and z.imag > -2.1], PURPLE)
    for w, t, dx, dy, an in ((0, '0.5', 4, 22, 'middle'), (1, '0.833j (ω = 1)', 10, -8, 'start'), (math.sqrt(11), '−5 (ω = 3.32)', 8, 22, 'start')):
        z = 1 / T0(w)
        pl.dot(z.real, z.imag, ORANGE)
        label(s, pl.X(z.real) + dx, pl.Y(z.imag) + dy, t, ORANGE, 13, an)
    xmark(s, pl.X(-1), pl.Y(0), RED)
    label(s, pl.X(-1), pl.Y(0) + 26, '−1', RED, 14)
    save(s, 'm3-inverse')

    s = Svg(640, 320, 'The two poles of the system at -1 and -3 in the s-plane, both in the left half')
    pl = splane(s, 60, 280, 520, 230, (-4.5, 1.5), (-1.5, 1.5), xt=(-4, -2, 1), title='Eigenvalues of A = poles of the transfer function')
    for p in (-1, -3):
        xmark(s, pl.X(p), pl.Y(0), RED, 8, 3)
        label(s, pl.X(p), pl.Y(0) - 18, f'−{-p}', RED, 14)
    label(s, pl.X(-2), 262, 'left half: stable', GREEN, 13)
    label(s, pl.X(0.75), 262, 'unstable', RED, 13)
    save(s, 'm3-eigen')

    s = Svg(760, 330, 'Patch diagram for x double dot = 10u - 2 x dot - 5x. The input u goes through a gain of 10 into a summer, then integrator 1 gives x dot, then integrator 2 '
                      'gives x. A coefficient of 2 feeds x dot back and a coefficient of 5 feeds x back, both into the summer with minus signs')
    y = 90
    label(s, 24, y + 5, 'u', RED, 14)
    arrow(s, 36, y, 78, y)
    blk(s, 80, y - 20, 50, 40, '10', ORANGE)
    arrow(s, 130, y, 188, y)
    sumj(s, 200, y, bottom='')
    arrow(s, 212, y, 318, y)
    label(s, 264, y - 12, 'x″', INK, 13)
    blk(s, 320, y - 26, 90, 52, '∫  (1)', BLUE)
    arrow(s, 410, y, 528, y)
    label(s, 450, y - 12, 'x′', INK, 13)
    blk(s, 530, y - 26, 90, 52, '∫  (2)', BLUE)
    arrow(s, 620, y, 725, y)
    label(s, 738, y + 5, 'x', PURPLE, 14)
    s.circle(480, y, 3.5, INK)
    s.line(480, y, 480, 180, INK, 2)
    arrow(s, 480, 180, 392, 180)
    blk(s, 340, 160, 50, 40, '2', ORANGE)
    s.line(340, 180, 208, 180, INK, 2)
    arrow(s, 208, 180, 208, y + 13)
    label(s, 214, y + 32, '−', INK, 16, 'start')
    s.circle(670, y, 3.5, INK)
    s.line(670, y, 670, 270, INK, 2)
    arrow(s, 670, 270, 392, 270)
    blk(s, 340, 250, 50, 40, '5', ORANGE)
    s.line(340, 270, 192, 270, INK, 2)
    arrow(s, 192, 270, 192, y + 13)
    label(s, 186, y + 32, '−', INK, 16, 'end')
    save(s, 'm3-patch')

    s = Svg(640, 330, 'The gap between a unit ramp and the output. Without the lag it settles at 0.5. With the lag it falls slowly to 0.1')
    pl = Plot(s, 60, 270, 530, 220, (0, 60), (0, 0.75))
    pl.axes(xt=(0, 10, 20, 30, 40, 50, 60), yt=(0, 0.1, 0.5), xl='time (s)', yl='ramp minus output')
    ramp = lambda t: t  # noqa: E731
    for num, den, col, end in (([4], [1, 2, 4], GREY, 0.5), ([4, 0.4], [1, 2.02, 4.04, 0.4], BLUE, 0.1)):
        ts, ys = tf_step(num, den, 60, n=3000, u=ramp)
        err = [t - y for t, y in zip(ts, ys)]
        near(err[-1], end, 6e-3)
        poly(pl, ts, err, col)
    label(s, pl.X(30), pl.Y(0.53), 'without the lag: 0.5', GREY, 13, 'start')
    label(s, pl.X(30), pl.Y(0.17), 'with the lag: down to 0.1', BLUE, 13, 'start')
    save(s, 'm3-lag')

    s = Svg(640, 320, 'The state from 2. Without control it grows as 2 e to the t. With u = -3x it decays as 2 e to the -2t')
    pl = Plot(s, 60, 260, 530, 210, (0, 3), (0, 6))
    pl.axes(xt=(0, 1, 2, 3), yt=(0, 2, 4, 6), xl='time (s)', yl='state x')
    pl.curve(lambda t: 2 * math.exp(t), RED, 0, math.log(3))
    pl.curve(lambda t: 2 * math.exp(-2 * t), BLUE, 0, 3)
    pl.dot(0, 2, INK)
    label(s, pl.X(1.15), pl.Y(5.3), 'no control: pole at +1', RED, 13, 'start')
    label(s, pl.X(0.8), pl.Y(0.9), 'u = −3x: pole at −2', BLUE, 13, 'start')
    save(s, 'm3-lqr')

    s = Svg(720, 250, 'The two-stage problem. The Riccati numbers are worked backwards: S2 = 1, S1 = 3, S0 = 4. Then the state is run forwards: 4, 2, 2, with inputs -6 and -2')
    for i, (S, x) in enumerate(((4, 4), (3, 2), (1, 2))):
        cx = 110 + i * 250
        s.circle(cx, 125, 34, '#eff6ff', BLUE)
        label(s, cx, 131, f'x{"₀₁₂"[i]} = {x}', INK, 14)
        label(s, cx, 50, f'S{"₀₁₂"[i]} = {S}', ORANGE, 14)
    for i, (u, K) in enumerate(((-6, 1.5), (-2, 1))):
        a = 110 + i * 250
        arrow(s, a + 36, 125, a + 212, 125, BLUE)
        label(s, a + 125, 150, f'u{"₀₁"[i]} = −{-u}', BLUE, 13)
        arrow(s, a + 205, 45, a + 45, 45, ORANGE)
        label(s, a + 125, 34, f'K{"₀₁"[i]} = {K}', ORANGE, 13)
    label(s, 190, 210, 'first: backwards from the end', ORANGE, 12)
    label(s, 530, 210, 'then: forwards from the start', BLUE, 12)
    save(s, 'm3-stages')


# ================================================================ answers

def nums_1():
    G = lambda s: 20 / ((s + 2) * (s + 3))  # noqa: E731
    # reduce the drawn diagram by solving its equations at a test point
    for s in (0.7, 2 + 1j):
        a, b = 1 / (s + 1), 5 / (s + 2)
        inner = a / (1 + 2 * a)
        T = 4 * inner * b / (1 + 4 * inner * b)
        near(abs(T - 20 / (s * s + 5 * s + 26)), 0, 1e-12)
        near(abs(inner - 1 / (s + 3)), 0, 1e-12)
    for a in (10, 9, 8):                                            # dK/ds = 0 gives 2s^2 + (a + 3)s + 2a = 0
        for r in roots([2, a + 3, 2 * a]):
            h = 1e-5
            near(abs((Kof(r + h, a) - Kof(r - h, a)) / (2 * h)), 0, 1e-3)
    d = [math.sqrt(153), (59 - math.sqrt(153)) / 2, (59 + math.sqrt(153)) / 2]
    w = [math.sqrt((K - 16) / 3) for K in d[1:]]
    for K, x in zip(d[1:], w):
        near(abs(peval([1, 3, 12, K - 16, K], 1j * x)), 0, 1e-6)
    (b1, K1), (b2, K2) = auto_breaks()
    p = complex(-2, math.sqrt(12))
    dep = 180 + deg(p + 1) - deg(p) - deg(p - 1) - 90
    row2 = (12 * 64 - 128) / 12
    Kc = 128 * row2 / 12
    near(abs(peval([1, 12, 64, 128, Kc], 1j * math.sqrt(128 / 12))), 0, 1e-6)
    f = lambda s: s ** 3 + 9 * s * s + 32 * s + 32  # noqa: E731
    sb = bisect(f, -1.6, -1.5)
    Kb = -peval(FOUR, sb)
    ln = math.log(0.16)
    Kcomp = KT / 0.02
    # lead check: closed loop of Kc(s + .1)/(s + p) x 0.02/(s(s + .1))
    near(PC, 0.18144, 1e-9)
    t = complex(-ZT * WN, WN * math.sqrt(1 - ZT ** 2))
    near(abs(peval([1, PC, KT], t)), 0, 1e-9)
    near(0.03 / 0.01, 3)
    return [(G(0), '3.333'), (1 / (1 + G(0)), r'\mathbf{0.231}'), (Kof(-2.5, 10), '31.25'), (Kof(-4, 10), r'\mathbf{32}'), (Kof(-3, 9), r'\mathbf{27}'),
            (-4.5, '-4.5'), (-3.5, '-3.5'), (d[0], '12.37'), (d[1], r'\mathbf{23.3}'), (d[2], r'\mathbf{35.7}'), (w[0], r'\mathbf{1.56}'), (w[1], r'\mathbf{2.56}'),
            (b1, '-2.26'), (b2, '0.45'), (dep, '-54.8'), (-2 / 3, '-0.67'), (row2, '53.33'), (Kc, r'\mathbf{568.9}'), (math.sqrt(128 / 12), r'\mathbf{3.27}'),
            (f(-1.5), '0.875'), (f(-1.6), '-0.256'), (sb, r'\mathbf{-1.577}'), (Kb, r'\mathbf{83.6}'), (ln, '-1.833'), (zeta_for(0.16), r'\mathbf{0.504}'),
            (1.8 / 10, r'\mathbf{0.18}'), (PC, r'\mathbf{0.1814}'), (KT, r'\mathbf{0.0324}'), (Kcomp, r'\mathbf{1.62}'),
            (0.1 / (2 * math.sqrt(0.02)), '0.354'), (1 / (2 * 1e-6), '500{,}000'), (1 / (8 * 1e-6), '125{,}000')], []


def nums_2():
    from control_sweep import sfg_solve
    x = sfg_solve(5, [(0, 1, 1), (2, 1, -2), (1, 2, 3), (2, 3, 2), (0, 3, 5), (4, 3, -1), (3, 4, 4)], 0)
    near(float(x[4]), 164 / 35)
    near(float(x[3]), 41 / 35)
    z, wn = 0.4, 5
    near(4 / (2 * wn), z)
    near(abs(peval([1, 9, 18, 162], 1j * math.sqrt(18))), 0, 1e-9)
    c = 6 / math.sinh(2)
    J = c * c * (math.exp(4) - 1) / 8
    # check the optimum by simulating it, and that a straight-line path costs more
    ts, xs = rk4(lambda t, v: [-2 * v[0] + c * math.exp(2 * t), 0.5 * (c * math.exp(2 * t)) ** 2], [0, 0], 0, 1, 2000)
    near(xs[-1][0], 3, 1e-6)
    near(xs[-1][1], J, 1e-5)
    line = sum(0.5 * (3 + 6 * (k + .5) / 1000) ** 2 / 1000 for k in range(1000))
    assert line > J
    return [(overshoot(z), r'\mathbf{25.4\%}'), (4 / 2, r'\mathbf{2}'), (0.2, r'\mathbf{0.2}'), (1 / 50, r'\mathbf{0.02}'), (float(x[4]), r'\mathbf{4.686}'), (24 + 140, '164'),
            (1 + 6 + 4 + 24, r'\mathbf{35}'), (float(x[3]), '1.171'), (9 * 18, r'\mathbf{162}'), (math.sqrt(18), r'\mathbf{4.24}'), (54 / 18, r'\mathbf{3}'), (2 / 3, r'\mathbf{0.667}'),
            (18 / 0.2, r'\mathbf{90}'), (162 / 90, r'\mathbf{1.8}'), (5 / 4, r'\mathbf{1.25}'), (25 / 4, r'\mathbf{6.25}'), (5 / 7, '0.714'), (math.sinh(2), '3.627'),
            (c, r'\mathbf{1.654}'), (J, r'\mathbf{18.3}'), (3 / 1.5, r'\mathbf{2}'), (0.2 * 0.4 * 2.5 * 0.1, r'\mathbf{+0.02}')], []


def nums_3():
    wp = math.sqrt(20)
    near(L3(wp).real, -1 / 6)
    near(L3(wp).imag, 0)
    wg = bisect(lambda w: abs(L3(w)) - 1, 1, 3)
    wr = round(wg, 2)
    assert abs(abs(L3(wr)) - 1) < 0.01
    pm = 180 - 90 - math.degrees(math.atan(wr / 2)) - math.degrees(math.atan(wr / 10))
    near(T0(1).imag, -1.2)
    near(T0(1).real, 0)
    near(T0(math.sqrt(11)).real, -0.2)
    near(1 / T0(1).imag, -1 / 1.2)
    near(max(r.real for r in roots([1, 6, 11, 66])), 0, 1e-6)
    sd = complex(-1, math.sqrt(3))
    az, ap = deg(sd + 0.1), deg(sd + 0.02)
    cl = min(roots([1, 2.02, 4.04, 0.4]), key=lambda r: abs(r - sd))
    # Riccati numbers
    P = 3
    assert 2 * P - P * P + 3 == 0
    S1, K1 = 1 + 4 * 1 / (1 + 1), 2 * 1 / (1 + 1)
    S0, K0 = 1 + 4 * S1 / (1 + S1), 2 * S1 / (1 + S1)
    assert (S1, K1, S0, K0) == (3, 1, 4, 1.5)
    xs, us = [4], []
    for K in (K0, K1):
        us.append(-K * xs[-1])
        xs.append(2 * xs[-1] + us[-1])
    assert xs == [4, 2, 2] and us == [-6, -2]
    J = 0.5 * xs[2] ** 2 + 0.5 * sum(a * a + b * b for a, b in zip(xs, us))
    assert J == 0.5 * S0 * 16 == 32
    best = min(0.5 * (2 * (8 + u) + v) ** 2 + 0.5 * (16 + u * u + (8 + u) ** 2 + v * v)
               for u in [k / 10 for k in range(-100, 1)] for v in [k / 10 for k in range(-60, 1)])
    near(best, 32, 1e-9)
    return [(20 * math.log10(2), '6.02'), (-40 * math.log10(5), r'\mathbf{-28}'), (wp, r'\mathbf{4.47}'), (1 / abs(L3(wp)), r'\mathbf{6}'), (20 * math.log10(6), r'\mathbf{15.6}'),
            (wg, '1.56'), (math.degrees(math.atan(wr / 2)), '38.0'), (math.degrees(math.atan(wr / 10)), '8.9'), (pm, r'\mathbf{43'), (12 / 6, r'\mathbf{2}'),
            (-1.2, r'\mathbf{-1.2j}'), (-0.2, r'\mathbf{-0.2}'), (math.sqrt(11), '3.32'), (5, r'\mathbf{5}'), (60, r'\mathbf{60}'),
            (1 / 1.2, r'\mathbf{0.833j}'), (0.5, r'\mathbf{0.5}'), (-5, r'\mathbf{-5}'), (25 / 10, r'\mathbf{2.5}'), (40 / 10, r'\mathbf{4}'), (4 / 2, r'\mathbf{2}'), (10 / 2, r'\mathbf{5}'),
            (az, '117.5'), (ap, '119.5'), (az - ap, r'\mathbf{-2'), (abs(cl), '1.96'), (-cl.real / abs(cl), '0.49'), (J, r'\mathbf{32}'), (0.5 * 3 * 4, r'\mathbf{6}')], []


# ================================================================ the papers

# minutes, questions to answer (None = all), total, marks for each question
SHAPE = {1: (120, None, 60, [20] * 3), 2: (120, 3, 60, [20] * 5), 3: (120, 3, 60, [20] * 5)}


def check_paper(n):
    with open(PAPER % n) as f:
        text = f.read()
    minutes, choose, total, each = SHAPE[n]
    for bit in (f'minutes: {minutes}\n', f'out of {total} marks') + ((f'choose: {choose}\n',) if choose else ()):
        assert bit in text, (n, bit)
    assert choose or 'choose:' not in text
    qs = re.split(r'^## (?:Question \d|About.*)\n', text, flags=re.M)[1:-1]
    assert [sum(int(m) for m in re.findall(r'<!-- q: [^\n]*marks="(\d+)"', q)) for q in qs] == each, n
    bad = []
    ids = re.findall(r'<!-- q: \w+ id="([0-9a-f]{8})"', text)
    parts = re.findall(r'marks="(\d+)" -->\n(.*?)<details><summary>Solution</summary>(.*?)</details>', text, re.S)
    assert len(ids) == len(set(ids)) == len(parts)
    for m, body, sol in parts:
        if re.findall(r'\((\d+) marks?\)', body) != [m]:
            bad.append((n, 'question marks', body[:70]))
        given = [int(x) for x in re.findall(r'\((\d+) marks?[^)]*\)', sol)]
        if sum(given) != int(m):
            bad.append((n, 'solution marks', body[:70], m, given))
        if '**Revise:**' not in sol:
            bad.append((n, 'no Revise line', body[:70]))
    for block in re.findall(r'\\begin\{aligned\}(.*?)\\end\{aligned\}', text, re.S):
        if '&&' in block.strip().split('\n')[-1]:
            bad.append((n, 'note on the last line', block.strip()[-70:]))
    pics = re.findall(r'\]\(\.\./\.\./([^)]+\.svg)\)', text)
    bad += [(n, 'no picture', i) for i in pics if not os.path.exists(i)]
    bad += [(n, 'no lesson', k) for k in re.findall(r'\[\[([^|\]#]+)', text) if not os.path.exists(k + '.md')]
    answers, rows = globals()[f'nums_{n}']()
    for value, shown in answers:
        num = re.search(r'-?\d+(\.\d+)?', shown.replace('{,}', '').replace(',', '')).group(0)
        places = len(num.split('.')[1]) if '.' in num else 0
        if abs(value - float(num)) > 0.5 * 10 ** -places + 1e-9:
            bad.append((n, 'wrong number', value, shown))
        if shown not in text:
            bad.append((n, 'not printed', shown))
    bad += [(n, 'row not printed', r) for r in rows if r not in text]
    return len(answers) + len(rows), len(pics), bad


def draw(k):
    globals()[f'draw_m{k}']()


if __name__ == '__main__':
    with Pool(3) as pool:                                           # one process for each paper's pictures
        pool.map(draw, range(1, 4))
    done = [check_paper(k) for k in range(1, 4)]
    problems = [b for *_, bs in done for b in bs]
    for b in problems:
        print(b)
    print(f'SSG 435 mocks: {sum(a for a, *_ in done)} answers, {sum(b for _, b, _ in done)} pictures, {len(problems)} problems')
    sys.exit(bool(problems))
