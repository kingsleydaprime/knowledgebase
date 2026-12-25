"""Draw the pictures for the five SSG 415 mock exams, and check every number and mark in them.

    python3 scripts/diagrams/ssg415_mocks.py      # run from the vault root

The papers are old-unilag-systems-engineering/400l/ssg-415-mock-exam-1.md to -5.md: 1 = 2025/26, 2 = 2024/25,
3 = 2023/24, 4 and 5 are ours. The answers are computed here and each one must be printed in its paper.
Output: mechatronics/images/ssg415-m<paper>-*.svg. The other pictures the papers use come from the mechatronics lessons.
"""
import math
import os
import re
import sys
from multiprocessing import Pool

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from control_sweep import (BLUE, GREEN, GREY, INK, ORANGE, PURPLE, RED, Plot, Svg, arrow, blk, ground, label, mass,  # noqa: E402
                           poly, resistor, sumj, wire)
from mechatronics_logic import check, literals, parse  # noqa: E402

Svg.subscripts = True
OUT = os.path.join('mechatronics', 'images')
PAPER = 'old-unilag-systems-engineering/400l/ssg-415-mock-exam-%d.md'
PI = math.pi


def save(s, name):
    s.save(f'ssg415-{name}.svg', OUT)


def near(a, b, tol=1e-6):
    assert abs(a - b) <= tol, (a, b)


def rss(*xs):
    return math.sqrt(sum(x * x for x in xs))


# ================================================================ pictures

def draw_m1():
    s = Svg(780, 400, 'Free-body diagrams of the three masses. On M1, F1 acts down, and K1 x1, f1 x1-dot, K2(x1 - x2) and M1 x1-double-dot act up. '
                      'On M2, F2 and K2(x1 - x2) act down, and K3(x2 - x3), f3(x2-dot - x3-dot) and M2 x2-double-dot act up. '
                      'On M3, K3(x2 - x3) and f3(x2-dot - x3-dot) act down, and M3 x3-double-dot acts up')
    k2, k3, f3 = 'K₂(x₁ − x₂)', 'K₃(x₂ − x₃)', 'f₃(ẋ₂ − ẋ₃)'
    cols = ((140, 'M₁', [('K₁x₁', GREEN), ('f₁ẋ₁', PURPLE), (k2, ORANGE), ('M₁ẍ₁', GREY)], [('F₁', RED)]),
            (400, 'M₂', [(k3, GREEN), (f3, PURPLE), ('M₂ẍ₂', GREY)], [('F₂', RED), (k2, ORANGE)]),
            (650, 'M₃', [('M₃ẍ₃', GREY)], [(k3, GREEN), (f3, PURPLE)]))
    for cx, name, ups, downs in cols:
        mass(s, cx - 95, 175, 190, 55, name)
        for forces, y0, y1, sgn in ((ups, 175, 115, -1), (downs, 230, 290, 1)):
            n = len(forces)
            for i, (t, col) in enumerate(forces):
                x = cx + (i - (n - 1) / 2) * (180 / max(n, 2))
                arrow(s, x, y0, x, y1, col, 2.5)
                # neighbouring labels sit at two heights so they never touch
                label(s, x, y1 + sgn * (12 + 20 * (i % 2)) + (5 if sgn > 0 else 0), t, col, 13)
    label(s, 390, 34, 'Each mass alone. Down is the direction of x', INK, 14)
    label(s, 390, 375, 'The same colour on two masses is the same force, pointing opposite ways', GREY, 13)
    save(s, 'm1-three-fbd')


def draw_m2():
    pass                                                            # every picture comes from the lessons


def draw_m3():
    pass


def draw_m4():
    s = Svg(780, 330, 'Two ways of filling a tank. Open loop: a timer, then the pump, then the tank, with nothing coming back. Closed loop: the wanted level '
                      'meets a summing point, then the controller, the pump and the tank, and a level sensor feeds the level back with a minus sign')
    label(s, 30, 34, 'Open loop: nothing comes back', ORANGE, 14, 'start')
    arrow(s, 40, 80, 178, 80)
    label(s, 105, 68, 'fixed time', INK, 12)
    for x, t in ((180, 'timer'), (360, 'pump'), (540, 'tank')):
        blk(s, x, 58, 100, 44, t, ORANGE)
    for x in (280, 460):
        arrow(s, x, 80, x + 78, 80)
    arrow(s, 640, 80, 740, 80)
    label(s, 692, 68, 'level', INK, 12)
    label(s, 30, 150, 'Closed loop: the level is measured and compared', BLUE, 14, 'start')
    y = 205
    arrow(s, 30, y, 126, y)
    label(s, 72, y - 12, 'wanted level', INK, 12)
    sumj(s, 140, y, left='')
    label(s, 118, y + 18, '+', INK, 13)
    arrow(s, 152, y, 218, y)
    label(s, 186, y - 12, 'error', INK, 12)
    for x, t in ((220, 'controller'), (380, 'pump'), (540, 'tank')):
        blk(s, x, y - 22, 100, 44, t)
    for x in (320, 480):
        arrow(s, x, y, x + 58, y)
    arrow(s, 640, y, 740, y)
    label(s, 705, y - 12, 'level', INK, 12)
    s.circle(675, y, 3.5, INK)
    wire(s, 675, y, 675, 285)
    arrow(s, 675, 285, 482, 285)
    blk(s, 360, 263, 120, 44, 'level sensor', GREEN)
    wire(s, 360, 285, 140, 285)
    arrow(s, 140, 285, 140, y + 14)
    save(s, 'm4-loops')

    def belt(s, y):
        arrow(s, 20, y, 66, y)
        label(s, 26, y - 12, 'R', RED, 14)
        sumj(s, 80, y)
        arrow(s, 92, y, 130, y)
        blk(s, 132, y - 22, 60, 44, '4')
        arrow(s, 192, y, 246, y)
        sumj(s, 260, y)
        arrow(s, 272, y, 318, y)
        blk(s, 320, y - 22, 90, 44, '1/(s + 2)')
        arrow(s, 410, y, 508, y)
        blk(s, 510, y - 22, 90, 44, '1/(s + 1)')
        arrow(s, 600, y, 710, y)
        label(s, 724, y + 5, 'C', PURPLE, 14)
        s.circle(455, y, 3.5, INK)
        wire(s, 455, y, 455, y + 65)
        arrow(s, 455, y + 65, 397, y + 65)
        blk(s, 335, y + 45, 60, 40, '3', ORANGE)
        wire(s, 335, y + 65, 260, y + 65)
        arrow(s, 260, y + 65, 260, y + 14)
        s.circle(650, y, 3.5, INK)
        s.path(f'M 650 {y} L 650 {y + 120} L 80 {y + 120}', INK, 2)
        arrow(s, 80, y + 120, 80, y + 14)
    s = Svg(760, 250, 'Block diagram of the conveyor: R meets a summing point, then a block 4, then a second summing point, then 1/(s + 2), then 1/(s + 1), then C. '
                      'A block 3 feeds the output of 1/(s + 2) back to the second summing point with a minus sign, and C is fed back to the first with a minus sign')
    label(s, 365, 32, 'motor', BLUE, 12)
    label(s, 555, 32, 'belt', BLUE, 12)
    belt(s, 70)
    save(s, 'm4-belt')

    s = Svg(760, 390, 'The reduction in three stages. First the inner loop becomes 1/(s + 5). Then the three blocks in series become 4/((s + 5)(s + 1)). '
                      'Then the outer loop closes to 4/(s squared + 6s + 9)')

    def outer(y, blocks):
        arrow(s, 60, y, 126, y)
        label(s, 48, y + 5, 'R', RED, 14)
        sumj(s, 140, y)
        x = 152
        for w, t in blocks:
            arrow(s, x, y, x + 38, y)
            blk(s, x + 40, y - 22, w, 44, t)
            x += 40 + w
        arrow(s, x, y, 690, y)
        label(s, 706, y + 5, 'C', PURPLE, 14)
        s.circle(650, y, 3.5, INK)
        s.path(f'M 650 {y} L 650 {y + 50} L 140 {y + 50}', INK, 2)
        arrow(s, 140, y + 50, 140, y + 14)
    label(s, 40, 28, '1. The inner loop is now one block', GREY, 13, 'start')
    outer(70, ((60, '4'), (110, '1/(s + 5)'), (110, '1/(s + 1)')))
    label(s, 40, 158, '2. Multiply the blocks in series', GREY, 13, 'start')
    outer(200, ((240, '4/((s + 5)(s + 1))'),))
    label(s, 40, 288, '3. Close the outer loop', GREY, 13, 'start')
    arrow(s, 60, 340, 238, 340)
    label(s, 48, 345, 'R', RED, 14)
    blk(s, 240, 316, 240, 48, '4/(s² + 6s + 9)', GREEN)
    arrow(s, 480, 340, 690, 340)
    label(s, 706, 345, 'C', PURPLE, 14)
    save(s, 'm4-reduced')

    s = Svg(680, 340, 'A non-inverting amplifier. The sensor goes to the plus input. R1 = 1 kilohm joins the minus input to ground. Rf = 99 kilohms joins '
                      'the output back to the minus input. The gain is 100, so 50 millivolts in gives 5 volts out')
    s.path('M 340 110 L 340 210 L 450 160 Z', INK, 2, fill='white')
    label(s, 350, 141, '−', INK, 17, 'start')
    label(s, 350, 191, '+', INK, 16, 'start')
    s.circle(90, 185, 4, INK)
    wire(s, 90, 185, 340, 185)
    label(s, 90, 172, 'sensor: 0 to 50 mV', RED, 13, 'start')
    wire(s, 250, 135, 340, 135)
    s.circle(250, 135, 3.5, INK)
    wire(s, 250, 135, 250, 65)
    wire(s, 250, 65, 330, 65)
    resistor(s, 330, 65, 440, 65, ORANGE)
    label(s, 385, 46, 'R_f = 99 kΩ', ORANGE, 14)
    wire(s, 440, 65, 510, 65)
    wire(s, 510, 65, 510, 160)
    wire(s, 450, 160, 600, 160)
    s.circle(510, 160, 3.5, INK)
    s.circle(600, 160, 4, INK)
    label(s, 600, 147, 'out: 0 to 5 V', BLUE, 13)
    # R1 runs left and then down, clear of the input wire
    wire(s, 250, 135, 60, 135)
    wire(s, 60, 135, 60, 195)
    resistor(s, 60, 195, 60, 275, GREEN)
    label(s, 78, 240, 'R_1 = 1 kΩ', GREEN, 14, 'start')
    ground(s, 60, 275, 40)
    label(s, 420, 300, 'gain = 1 + 99/1 = 100', INK, 14)
    save(s, 'm4-opamp')

    s = Svg(760, 330, 'A 170 hertz wave over 0.1 seconds, sampled 200 times a second. The 21 samples also lie on a slower 30 hertz wave, so the computer sees 30 hertz')
    pl = Plot(s, 60, 270, 670, 210, (0, 100), (-1.15, 1.15))
    pl.axes(xt=range(0, 101, 20), yt=(-1, 0, 1), xl='time (ms)', yl='signal')
    ts = [k / 10 for k in range(1001)]
    poly(pl, ts, [math.cos(2 * PI * 170 * t / 1000) for t in ts], GREY, 1.4)
    poly(pl, ts, [math.cos(2 * PI * 30 * t / 1000) for t in ts], BLUE, 3)
    for k in range(21):
        t = 5 * k
        a, b = (math.cos(2 * PI * f * t / 1000) for f in (170, 30))
        near(a, b, 1e-9)                                            # every sample is on both waves
        s.circle(pl.X(t), pl.Y(a), 5, ORANGE)
    label(s, 180, 34, 'true wave: 170 Hz', GREY, 13)
    label(s, 400, 34, 'samples: every 5 ms', ORANGE, 13)
    label(s, 620, 34, 'what the computer sees: 30 Hz', BLUE, 13)
    save(s, 'm4-alias')


def draw_m5():
    s = Svg(720, 330, 'State diagram of the paint tank. Fill goes to Mix when the level is high. Mix goes to Settle when the mix timer ends. Settle goes to Drain '
                      'when the settle timer ends. Drain goes back to Fill when the level is low')
    for x, y, t, d, col in ((60, 50, 'Fill', '24 s', BLUE), (500, 50, 'Mix', '18 s', ORANGE), (500, 220, 'Settle', '12 s', GREEN), (60, 220, 'Drain', '10 s', PURPLE)):
        s.rect(x, y, 150, 66, col, stroke=col, width=1.8, opacity=0.14)
        label(s, x + 75, y + 30, t, INK, 16)
        label(s, x + 75, y + 52, d, GREY, 13)
    arrow(s, 210, 83, 498, 83)
    label(s, 355, 72, 'level is high', INK, 13)
    arrow(s, 575, 116, 575, 218)
    label(s, 565, 172, 'mix timer ends', INK, 13, 'end')
    arrow(s, 500, 253, 212, 253)
    label(s, 355, 242, 'settle timer ends', INK, 13)
    arrow(s, 135, 220, 135, 118)
    label(s, 147, 172, 'level is low', INK, 13, 'start')
    save(s, 'm5-states')

    rows = (('Fill', 0, 24, BLUE), ('Mix', 18, 36, ORANGE), ('Settle', 36, 48, GREEN), ('Drain', 48, 58, PURPLE))
    assert [b - a for _, a, b, _ in rows] == [24, 18, 12, 10]
    s = Svg(740, 320, 'Timing diagram of the paint tank. Fill runs from 0 to 24 seconds, Mix from 18 to 36, Settle from 36 to 48 and Drain from 48 to 58. '
                      'Fill and Mix overlap from 18 to 24 seconds')

    def X(t):
        return 90 + t * 10.4
    s.rect(X(18), 40, X(24) - X(18), 220, RED, opacity=0.1)
    label(s, X(21), 30, '6 s overlap', RED, 13)
    for i, (t, a, b, col) in enumerate(rows):
        y = 50 + 52 * i
        label(s, 78, y + 24, t, INK, 14, 'end')
        s.rect(X(a), y, X(b) - X(a), 36, col, stroke=col, width=1.6, opacity=0.35)
        label(s, (X(a) + X(b)) / 2, y + 24, f'{b - a} s', INK, 13)
    s.line(X(0), 262, X(60), 262, INK, 1.6)
    for t in (0, 18, 24, 36, 48, 58):
        s.line(X(t), 258, X(t), 267, INK, 1.6)
        label(s, X(t), 283, t, INK, 12)
    label(s, X(30), 308, 'time (s)', INK, 13)
    save(s, 'm5-timing')

    s = Svg(760, 330, 'The same cylinder pushing and pulling at 12 megapascals. Pushing, the oil acts on the whole 50 millimetre piston, 23.6 kilonewtons. '
                      'Pulling, it acts only on the ring around the 30 millimetre rod, 15.1 kilonewtons')
    for x0, push, title, f in ((30, True, 'Push: oil on the whole piston', '23.6 kN'), (410, False, 'Pull: oil on the ring only', '15.1 kN')):
        s.rect(x0 + 100 if not push else x0, 80, 150 if push else 120, 100, BLUE, opacity=0.25)       # the oil under pressure
        s.rect(x0, 80, 220, 100, 'none', stroke=INK, width=2.4)
        px = x0 + 150 if push else x0 + 82
        s.rect(px, 80, 18, 100, GREY, stroke=INK, width=1.6, opacity=0.6)
        s.rect(px + 18, 100, x0 + 290 - px - 18, 60, 'white', stroke=INK, width=1.8)                  # the rod, to scale: 30 of 50
        label(s, x0 + 150, 40, title, INK, 14)
        if push:
            arrow(s, x0 + 298, 130, x0 + 345, 130, RED, 3)
        else:
            arrow(s, x0 + 345, 130, x0 + 298, 130, RED, 3)
        label(s, x0 + 320, 112, f, RED, 13)
        for y in ((95, 130, 165) if push else (90, 170)):
            if push:
                arrow(s, px - 45, y, px - 3, y, BLUE, 2)
            else:
                arrow(s, px + 63, y, px + 21, y, BLUE, 2)
        cx = x0 + 110                                               # the face the oil pushes on, seen end on
        s.circle(cx, 255, 45, BLUE, INK)
        if not push:
            s.circle(cx, 255, 27, 'white', INK)
        label(s, cx + 60, 250, 'the area the oil', GREY, 12, 'start')
        label(s, cx + 60, 266, 'pushes on', GREY, 12, 'start')
    save(s, 'm5-cylinder')

    s = Svg(720, 210, 'The torque chain of the gate. The motor gives 1.2 newton metres at 1500 revolutions per minute. A 20 to 1 gearbox with 75 percent efficiency '
                      'turns that into 18 newton metres at 75 revolutions per minute on the gate')
    for x, w, t, col in ((30, 130, 'motor', BLUE), (290, 140, 'gearbox 20 : 1', ORANGE), (560, 130, 'gate', GREEN)):
        blk(s, x, 70, w, 60, t, col, 14)
    for a, b, t, n in ((160, 288, '1.2 N·m', '1500 rpm'), (430, 558, '18 N·m', '75 rpm')):
        arrow(s, a, 100, b, 100, INK, 3)
        label(s, (a + b) / 2, 88, t, RED, 14)
        label(s, (a + b) / 2, 122, n, INK, 13)
    label(s, 360, 155, '75% efficient', ORANGE, 13)
    label(s, 360, 190, 'speed ÷ 20,  torque × 20 × 0.75', GREY, 13)
    save(s, 'm5-gate')

    s = Svg(680, 250, 'The robot loop: sense, then plan, then act. Acting changes the world, and the robot senses the world again')
    for x, t, d, col in ((40, 'Sense', 'scanner, encoders', BLUE), (260, 'Plan', 'choose a safe path', ORANGE), (480, 'Act', 'wheels, lift', GREEN)):
        s.rect(x, 50, 160, 66, col, stroke=col, width=1.8, opacity=0.14)
        label(s, x + 80, 80, t, INK, 16)
        label(s, x + 80, 102, d, GREY, 12)
    arrow(s, 200, 83, 258, 83)
    arrow(s, 420, 83, 478, 83)
    wire(s, 560, 116, 560, 195)
    arrow(s, 560, 195, 442, 195)
    s.rect(260, 170, 180, 50, PURPLE, stroke=PURPLE, width=1.8, opacity=0.14)
    label(s, 350, 200, 'the world changes', INK, 14)
    wire(s, 260, 195, 120, 195)
    arrow(s, 120, 195, 120, 118)
    save(s, 'm5-robot-loop')


# ================================================================ answers

ARM = ({0, 1, 4, 5, 6, 7, 8, 10, 11, 12, 14}, {2, 3, 9, 13, 15})     # 2024/25 and 2025/26
OLD = ({1, 3, 4, 6, 8, 9, 11, 13, 15}, {0, 2, 14})                   # 2020/21 and 2023/24


def ev(expr, m):
    """The value of a sum of products such as AD' + A'B at minterm m."""
    bit = dict(zip('ABCD', ((m >> 3) & 1, (m >> 2) & 1, (m >> 1) & 1, m & 1)))
    return any(all(bit[v] != bool(p) for v, p in re.findall(r"([ABCD])('?)", t)) for t in expr.split(' + '))


def kmap_facts():
    ones, dcs = ARM
    assert ones | dcs == set(range(16)) and len(ones) == 11 and len(dcs) == 5
    nodc = "AD' + A'B + A'C' + AB'C"
    assert {m for m in range(16) if ev(nodc, m)} == ones
    check('arm, no don\'t-cares', (ones, set()), [nodc])                 # and it is the only minimal answer
    assert sum(literals(parse(x)) for x in nodc.split(' + ')) == 9
    canon = "A'B'C'D' + A'B'C'D + A'BC'D' + A'BC'D + A'BCD' + A'BCD + AB'C'D' + AB'CD' + AB'CD + ABC'D' + ABCD'"
    assert {m for m in range(16) if ev(canon, m)} == ones and canon.count('+') == 10
    assert {m for m in range(16) if ev("A'", m)} == set(range(8)) <= ones | dcs
    ones, dcs = OLD
    for e in ("AD + B'D + B'C' + A'D'", "AD + A'B' + B'C' + A'D'"):
        on = {m for m in range(16) if ev(e, m)}
        assert ones <= on <= ones | dcs, e
    for t, cells in (('AD', {9, 11, 13, 15}), ("B'D", {1, 3, 9, 11}), ("B'C'", {0, 1, 8, 9}), ("A'D'", {0, 2, 4, 6})):
        assert {m for m in range(16) if ev(t, m)} == cells, t
    check('2023/24', OLD, ["AD + B'D + B'C' + A'D'", "AD + A'B' + B'C' + A'D'"])   # exactly these two are minimal


def model_facts():
    """The transfer functions, checked by solving the equations at test points."""
    M1, M2, f1, f2, K1, K2 = 2.0, 3.0, 1.0, 0.7, 4.0, 10.0
    for s in (0.7, 1 + 2j):
        A1, B, A2 = M1 * s * s + f1 * s + K1, f1 * s + K1, M2 * s * s + (f1 + f2) * s + K1 + K2
        y1, y2 = A2 / (A1 * A2 - B * B), B / (A1 * A2 - B * B)
        near(abs(M1 * s * s * y1 + f1 * s * (y1 - y2) + K1 * (y1 - y2) - 1), 0, 1e-12)
        near(abs(M2 * s * s * y2 + f2 * s * y2 + K2 * y2 + f1 * s * (y2 - y1) + K1 * (y2 - y1)), 0, 1e-12)
        J, f, K = 2.0, 0.8, 5.0
        d = s * (J * f * s * s + J * K * s + K * f)
        a, b = (f * s + K) / d, K / d
        near(abs(J * s * s * a + K * (a - b) - 1), 0, 1e-12)
        near(abs(f * s * b + K * (b - a)), 0, 1e-12)
    near((K1 + K2) / (K1 * (K1 + K2) - K1 * K1), (K1 + K2) / (K1 * K2))
    m, a, g, th, tau = 2.0, 0.8, 9.81, 0.4, 3.0
    acc = 3 * tau / (m * a * a) - 3 * g / (2 * a) * math.sin(th)
    near(m * a * a * acc / 3 + m * g * a * math.sin(th) / 2, tau, 1e-12)


def nums_1():
    model_facts()
    kmap_facts()
    w = math.sqrt(500 / (0.2 * 0.025))
    t = [0.5 * 0.001, 0.5 * 0.01 / 200, 0.5 * 0.01 / 25]
    r = rss(*t)
    return [(w, r'\mathbf{316.23\ rad/s}'), (t[0], '$0.0005$'), (t[1], '$0.000025$'), (t[2], '$0.0002$'), (sum(x * x for x in t) * 1e8, '29.0625'),
            (r * 1e4, r'\mathbf{5.39 \times 10^{-4}}'), (100 * r, '**0.054%**'), (w * r, r'\mathbf{0.17\ rad/s}'), (100 * sum(t), r'$0.0725\%$'), (w * sum(t), '0.23$ rad/s'),
            (100 * (math.radians(10) / math.sin(math.radians(10)) - 1), '0.5 percent'), (100 * (math.radians(60) / math.sin(math.radians(60)) - 1), '21 percent')], []


def nums_2():
    A, v = PI * 1.25 ** 2 / 4, math.sqrt(2 * 9.81 * 3.66)
    den = 500 * 1000 * A * v
    C = 200 / den
    t = [2 * 0.11 / 1.25, 0.5 * 0.11 / 9.81, 2 / 500, 0.23 / 200, 0.5 * 0.003 / 3.66]
    r = rss(*t)
    return [(1.25 ** 2, '1.5625'), (A, r'\mathbf{1.2272\ m^2}'), (2 * 9.81 * 3.66, '71.81'), (v, r'\mathbf{8.474\ m/s}'), (den / 1e6, r'5.20 \times 10^6'),
            (C * 1e5, r'\mathbf{3.85 \times 10^{-5}}'), (t[0], '$0.176$ (17.6%)'), (t[1], '$0.00561$ (0.56%)'), (t[2], '$0.004$ (0.40%)'),
            (t[3], '$0.00115$ (0.12%)'), (t[4], '$0.00041$ (0.04%)'), (r * r, '0.031025'), (r, r'\mathbf{0.176}'), (100 * r, '17.6%'), (C * r * 1e5, r'\mathbf{0.68 \times 10^{-5}}')], []


def nums_3():
    w = 2 * PI * 50
    R, L, C = 2000.0, 0.8, 5e-6
    XL, XC = w * L, 1 / (w * C)
    Z = rss(R, XL - XC)
    a, b = R / Z, (XC - XL) / Z
    t = [a * 0.05 * R, b * 0.05 * XL, b * 0.05 * XC]
    d = rss(*t)

    def Zf(r, l, c):
        return rss(r, w * l - 1 / (w * c))
    # the same answer from the formula itself, by small changes in R, L and C
    h = 1e-6
    num = rss(*[(Zf(*[x * (1 + h * (i == k)) for i, x in enumerate((R, L, C))]) - Z) / h * 0.05 for k in range(3)])
    near(num, d, 1e-2)
    return [(w, '314.16'), (XL, r'\mathbf{251.3\ \Omega}'), (w * C, '0.0015708'), (XC, r'\mathbf{636.6\ \Omega}'), (XL - XC, '-385.3'), (2000 ** 2 + 385.3 ** 2, '4148456'),
            (Z, r'\mathbf{2036.8\ \Omega}'), (a, '0.982'), (b, '+0.189'), (0.05 * XL, r'12.57\ \Omega'), (0.05 * XC, r'31.83\ \Omega'), (t[0], r'98.2\ \Omega'), (t[1], r'2.38\ \Omega'),
            (t[2], r'6.02\ \Omega'), (98.2 ** 2 + 2.38 ** 2 + 6.02 ** 2, r'\sqrt{9685}'), (d, r'\mathbf{98.4\ \Omega}'), (100 * d / Z, '**4.8%**')], []


def nums_4():
    P, Q = [25.9, 26.0, 26.1, 26.0, 26.0], [24.2, 25.9, 25.1, 24.4, 25.4]
    for s in (0.7, 1 + 2j):
        # solve the drawn loop: x = 4(R - C) - 3m is the motor's input, m = x/(s + 2), C = m/(s + 1)
        c = 4 / (s * s + 6 * s + 9)
        m = c * (s + 1)
        near(abs(m * (s + 2) - (4 * (1 - c) - 3 * m)), 0, 1e-12)
    fc = 1 / (2 * PI * 8200 * 2.2e-6)
    near(100 * (1 + 0.00385 * 60), 123.1)
    near(5 * 10 / (2.5 + 10), 4)
    return [(sum(P), '130.0/5'), (sum(P) / 5, r'\mathbf{26.0}$ °C'), (max(P) - min(P), r'\mathbf{0.2}$ °C'), (sum(Q), '125.0/5'), (sum(Q) / 5, r'\mathbf{25.0}$ °C'),
            (max(Q) - min(Q), r'\mathbf{1.7}$ °C'), (2.4 / 80, r'\mathbf{0.03\ V/cm}'), (0.03 * 25, r'\mathbf{0.75\ V}'), (4 / 9 * 0.9, r'\mathbf{0.4\ m/s}'), (0.5, r'\mathbf{0.5\ m/s}'),
            (0.5 / 0.2, '2.5 times faster'), (0.231 / 0.00385, r'\mathbf{60\ ^\circ C}'), (4920 / 41, r'\mathbf{120\ ^\circ C}'), (150, r'\mathbf{150\ ^\circ C}'), (2.5, r'\mathbf{2.5\ k\Omega}'),
            (900 / 200, r'\mathbf{4.5\ g}'), (4.5 / math.sqrt(2), r'\mathbf{3.18\ g}'), (25 / 5, r'\mathbf{5\ kHz}'), (30, r'\mathbf{30\ mV}'), (12 / 30 * 20, r'\mathbf{8\ bar}'),
            (0.8 * math.sqrt(36 / 4), r'\mathbf{2.4\ L/s}'), (4 / 8000, '0.0005'), (4 / 8000 * 1e6, r'\mathbf{500\ \mu\varepsilon}'), (5000 / 50, r'\mathbf{100}'), (99, r'\mathbf{99\ k\Omega}'),
            (1 / fc, '0.11335'), (fc, r'\mathbf{8.82\ Hz}'), (5000 / 4095, r'\mathbf{1.22\ mV}'), (5000 / 4095 / 50, r'\mathbf{0.024\ ^\circ C}'), (200 - 170, r'\mathbf{30\ Hz}'),
            (170 * 0.1, '17 cycles'), (30 * 0.1, 'the false one makes 3'), (rss(0.6, 0.3, 0.2), r'\mathbf{0.7\ ^\circ C}'), (rss(0.6, 0.3), '= 0.67$ °C')], []


def nums_5():
    A, Ar = PI * 0.05 ** 2 / 4, PI * (0.05 ** 2 - 0.03 ** 2) / 4
    Q = 12e-3 / 60
    near(1.1 * 200e3 * 100e-6, 22)
    return [(24 + 18 + 12 + 10, r'\mathbf{64\ s}'), (3600 / 64, '56.25'), (3600 // 64, r'\mathbf{56}'), (64 - 6, r'\mathbf{58\ s}'), (3600 / 58, '62.07'), (3600 // 58, '**62**'),
            (3600 // 58 - 3600 // 64, '6 more every hour'), (16, r'\mathbf{16\ ms}'), (400 / 0.2, r'\mathbf{2000\ Hz}'), (2000 / 500, r'\mathbf{4\ rev/s}'), (240, r'\mathbf{240\ rpm}'),
            (3200 / 32, r'\mathbf{100\ kHz}'), (22 / 1.1e-4 / 1000, r'\mathbf{200\ k\Omega}'), (A * 1e3, r'\mathbf{1.963 \times 10^{-3}\ m^2}'), (12e6 * A / 1000, r'\mathbf{23.6\ kN}'),
            (0.05 ** 2 - 0.03 ** 2, '0.0016'), (Ar * 1e3, r'\mathbf{1.257 \times 10^{-3}\ m^2}'), (12e6 * Ar / 1000, r'\mathbf{15.1\ kN}'), (Q * 1e4, r'2 \times 10^{-4}$ m³/s'),
            (Q / A, r'\mathbf{0.102\ m/s}'), (0.4 * A / Q, r'\mathbf{3.9\ s}'), (12e6 * Q / 1000, r'\mathbf{2.4\ kW}'), (0.5 * 12 + 2 + 10, r'\mathbf{18\ N{\cdot}m}'), (1500 / 75, r'\mathbf{20}'),
            (18 / (20 * 0.75), r'\mathbf{1.2\ N{\cdot}m}'), (18 / 20, '18/20 = 0.9'[8:]), (1.2 / 0.12, r'\mathbf{10\ A}'), (24 / 1.5, r'\mathbf{16\ A}'), (9 * 4, r'\mathbf{36\ N}'),
            (12 / 240 * 1000, r'\mathbf{50\ mA}'), (12 * 0.05, r'\mathbf{0.6\ W}'), (48 * 15, '720$ VA'), (250 * 5, '1250$ VA')], []


# ================================================================ the papers

# minutes, questions to answer, total, marks for each question
SHAPE = {1: (120, 4, 70, [20, 20, 15, 15, 15, 15]), 2: (120, 3, 70, [20, 30, 20, 20]), 3: (120, 4, 100, [30, 30, 20, 20, 20]),
         4: (120, 4, 70, [20, 20, 15, 15, 15, 15]), 5: (120, 4, 70, [20, 20, 15, 15, 15, 15])}


def check_paper(n):
    with open(PAPER % n) as f:
        text = f.read()
    minutes, choose, total, each = SHAPE[n]
    for bit in (f'minutes: {minutes}\n', f'out of {total} marks', f'choose: {choose}\n'):
        assert bit in text, (n, bit)
    assert each[0] + each[1] + (choose - 2) * each[2] == total and len(set(each[2:])) == 1, n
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
    with Pool(3) as pool:                                           # the papers' pictures, three at a time
        pool.map(draw, range(1, 6))
    done = [check_paper(k) for k in range(1, 6)]
    problems = [b for *_, bs in done for b in bs]
    for b in problems:
        print(b)
    print(f'SSG 415 mocks: {sum(a for a, *_ in done)} answers, {sum(b for _, b, _ in done)} pictures, {len(problems)} problems')
    sys.exit(bool(problems))
