"""Pumps and turbines: power, velocity triangles, Euler's equation, a Pelton wheel, operating points, affinity laws and NPSH, without numpy.

    python3 scripts/diagrams/pumps_turbines.py

checks fluid-mechanics/14 (pumps and turbines), then draws its pictures: fluid-mechanics/images/pat-*.svg. Run from the vault root.
"""
import math
import re

from calculus_117 import arrow
from mock_kit import BLUE, GREEN, GREY, INK, ORANGE, RED, SKY, Pic, axes, bars, curve  # noqa: F401
from robust_norms import box

OUT = 'fluid-mechanics/images'
LESSON = 'fluid-mechanics/14-pumps-and-turbines.md'
G, RG = 9.81, 9810.
near = lambda a, b, tol=1e-9: abs(a - b) <= tol  # noqa: E731


def water_power(Q, H):
    return RG * Q * H


def euler(U2, Vt2, U1=0, Vt1=0):
    return (U2 * Vt2 - U1 * Vt1) / G


def whirl(U, Vr, beta):
    return U - Vr / math.tan(math.radians(beta))


def pelton(Q, V, U):
    return 2 * 1000 * Q * (V - U) * U


def cross(H0, a, Hz, b):
    """Where H0 - a Q^2 meets Hz + b Q^2."""
    Q = math.sqrt((H0 - Hz) / (a + b))
    return Q, H0 - a * Q * Q


def npsh(patm, pv, z, hf):
    return (patm - pv) / RG - z - hf


def shape(N, Q, H):
    return N * math.sqrt(Q) / H ** .75


def check():
    t = open(LESSON, encoding='utf-8').read()
    assert near(water_power(.02, 25), 4905) and near(4905 / .7, 7007, .5) and near(water_power(3, 40), 1177200) and near(.9 * 1177200, 1059480)
    assert near(150 * 60 / 2 / math.pi, 1430, 5)
    vt = whirl(15, 3, 30)
    assert near(vt, 9.80, .005) and near(euler(15, vt), 15.0, .05) and near(euler(15, 15), 22.9, .05) and near(whirl(15, 3, 90), 15)
    V = math.sqrt(2 * G * 80)
    assert near(V, 39.6, .05) and near(pelton(.05, 39.6, 19.8), 39204, 1e-6) and near(pelton(.05, V, V / 2), water_power(.05, 80), 1e-6)
    assert max(range(0, 397), key=lambda k: pelton(.05, 39.6, k / 10)) == 198
    assert near(cross(32, 1e4, 20, 2e4)[0], .02) and near(cross(32, 1e4, 20, 2e4)[1], 28) and near(cross(50, 2e4, 14, 2e4)[0], .03)
    k = 1160 / 1450
    assert near(k, .8) and near(k * .02, .016) and near(k * k * 28, 17.9, .05) and near(k ** 3 * 8, 4.10, .005) and near(.5 ** 3 * 10, 1.25)
    assert near(npsh(101300, 4240, 4, 1), 4.89, .005) and near(npsh(101300, 4240, 5.89, 1), 3, .005) and near(9.9 - 5 - .5, 4.4)
    assert near(water_power(.04, 20) / .8, 9810) and near(euler(20, 15), 30.581, .001)
    U = (3 / math.tan(math.radians(30)) + math.sqrt(27 + 4 * 26 * G)) / 2     # the practice: a block of flats
    r = U / (2 * math.pi * 1450 / 60)
    assert near(shape(1450, .015, 20), 19, .5) and near(U, 18.8, .05) and near(r, .12, .005) and near(.015 / (2 * math.pi * r * 3), .006, .0005) and near(npsh(101300, 4240, 3, .8), 6.1, .05)
    used, made = set(re.findall(r'images/(pat-[\w-]+\.svg)', t)), set(re.findall(r"'(pat-[\w-]+\.svg)'", open(__file__, encoding='utf-8').read()))
    assert used == made, used ^ made


def wheel(s, x, y, r, n=7, color=BLUE, eye=.32, back=1, w=3):
    """An impeller from the front, with blades that bend back (it turns anticlockwise when back = 1)."""
    s.add(f'<circle cx="{x}" cy="{y}" r="{r}" fill="#f0f9ff" stroke="{INK}" stroke-width="2"/>')
    for i in range(n):
        a0 = 2 * math.pi * i / n
        pts = [(x + r * f * math.cos(a0 - back * 1.1 * (f - eye)), y - r * f * math.sin(a0 - back * 1.1 * (f - eye))) for f in (eye + (1 - eye) * j / 12 for j in range(13))]
        s.path('M ' + ' L '.join('%.1f %.1f' % p for p in pts), color, w)
    s.add(f'<circle cx="{x}" cy="{y}" r="{r * eye:.1f}" fill="#ffffff" stroke="{INK}" stroke-width="2"/>')


def pictures():
    s = Pic(720, 260, 'A pump gives energy, a turbine takes it')
    for x0, head, m, c in ((180, 'pump: energy into the water', 'motor', RED), (540, 'turbine: energy out of the water', 'generator', GREEN)):
        s.t(x0, 28, head, c, 16), wheel(s, x0 + 40, 140, 52)
        box(s, x0 - 160, 112, 110, 56, m, '', '#fef3c7', ORANGE)
        a, b = (x0 - 50, x0 - 14) if c == RED else (x0 - 14, x0 - 47)
        arrow(s, a, 140, b, 140, c, 5)
        arrow(s, x0 + 40, 240, x0 + 40, 196, BLUE, 2.4 if c == RED else 6), arrow(s, x0 + 94, 110, x0 + 146, 76, BLUE, 6 if c == RED else 2.4)
    s.t(240, 250, 'little energy', BLUE, 14, 'start'), s.t(320, 60, 'much', BLUE, 14), s.t(600, 250, 'much energy', BLUE, 14, 'start'), s.t(690, 62, 'little', BLUE, 14)
    s.save('pat-two.svg', OUT)

    s = Pic(620, 360, 'The parts of a centrifugal pump')
    pts = []
    for i in range(61):
        a = 2 * math.pi * i / 60
        r = 112 + 52 * i / 60
        pts.append((270 + r * math.cos(a), 190 - r * math.sin(a)))
    s.path('M ' + ' L '.join('%.1f %.1f' % p for p in pts) + ' L 434 40', INK, 3, '#dbeafe'), s.line(382, 190, 382, 40, INK, 3), s.rect(383, 38, 50, 152, '#dbeafe')
    wheel(s, 270, 190, 96)
    s.t(270, 195, 'eye', RED, 15), arrow(s, 408, 90, 408, 34, BLUE, 4), s.t(446, 60, 'out, with high pressure', BLUE, 15, 'start')
    s.line(330, 130, 470, 130, GREY, 1.4), s.t(476, 135, 'impeller blade', GREEN, 15, 'start'), s.line(425, 235, 470, 235, GREY, 1.4), s.t(476, 240, 'volute, wider here', ORANGE, 15, 'start')
    s.arc(270, 190, 72, 200, 250, RED, 3, head=True), s.t(90, 330, 'it turns this way', RED, 14, 'start'), s.line(205, 318, 232, 262, GREY, 1.2)
    s.save('pat-parts.svg', OUT)

    s = Pic(620, 260, 'What you pay and what you get')
    for y, head, a, b in ((44, 'pump', ('shaft: 100', 1, ORANGE), ('water: 70', .7, BLUE)), (158, 'turbine', ('water: 100', 1, BLUE), ('shaft: 90', .9, ORANGE))):
        s.t(24, y + 42, head, INK, 17, 'start')
        for i, (lab, v, c) in enumerate((a, b)):
            s.rect(120, y + 40 * i, 340 * v, 32, c, INK, 1.2, .8), s.t(130 + 340 * v, y + 22 + 40 * i, lab, INK, 15, 'start')
    s.t(290, 28, 'you pay the upper bar, you get the lower one', GREY, 14)
    s.save('pat-power.svg', OUT)

    s = Pic(720, 330, 'A hostel pump and a river turbine')
    s.ground(20, 330, 290), s.rect(60, 255, 90, 34, '#93c5fd', INK, 2), s.rect(210, 60, 80, 50, '#93c5fd', INK, 2), s.line(220, 110, 220, 290, INK, 4), s.line(280, 110, 280, 290, INK, 4)
    s.path('M 150 275 L 180 275 L 180 48 L 240 48 L 240 60', BLUE, 6), s.circle(180, 272, 15, '#fef3c7', ORANGE), s.t(180, 277, 'P', ORANGE, 14)
    s.line(302, 85, 330, 85, GREY, 1.2), s.line(302, 272, 330, 272, GREY, 1.2), s.dim(320, 85, 320, 272, '', 0), s.t(328, 182, '25 m', INK, 15, 'start'), s.t(180, 24, 'motor: 7,007 W', RED, 16)
    s.poly([(390, 90), (480, 90), (640, 262), (640, 290), (390, 290)], '#e7e5e4', GREY, 1.4), s.rect(390, 66, 88, 24, '#93c5fd', INK, 1.6), s.path('M 470 84 L 622 250', BLUE, 9)
    s.circle(630, 258, 19, '#dcfce7', GREEN), s.t(630, 263, 'T', GREEN, 15), s.line(480, 78, 700, 78, GREY, 1.2, '5 4'), s.dim(690, 78, 690, 258, '', 0), s.t(682, 170, '40 m', INK, 15, 'end'), s.t(560, 24, 'turbine: 1.06 MW', GREEN, 16), s.rect(645, 272, 70, 18, '#93c5fd', INK, 1.4)
    s.save('pat-ex1.svg', OUT)

    s = Pic(640, 330, 'The velocity triangle at the outlet')
    k, x0, y0 = 32, 80, 260
    vt = whirl(15, 3, 30)
    s.path(f'M {x0 + 15 * k} {y0} L {x0 + 15 * k + 60} {y0 + 35}', '#cbd5e1', 14)
    arrow(s, x0, y0, x0 + 15 * k, y0, ORANGE, 3.6), s.t(x0 + 7 * k, y0 + 24, 'U = 15 (the blade)', ORANGE, 15)
    tip = (x0 + vt * k, y0 - 3 * k)
    arrow(s, x0 + 15 * k, y0, *tip, GREEN, 3.6), arrow(s, x0, y0, *tip, BLUE, 3.6), s.line(*tip, tip[0], y0, RED, 2, '5 4')
    s.t(x0 + 13.6 * k, y0 - 70, 'W (along the blade)', GREEN, 15), s.t(x0 + 3.6 * k, y0 - 56, 'V (from outside)', BLUE, 15, 'end'), s.t(tip[0] + 8, y0 - 38, 'Vᵣ = 3', RED, 15, 'start')
    s.dim(x0, 130, tip[0], 130, 'V along the turning = 9.80', -12, RED), s.arc(x0 + 15 * k, y0, 62, 180, 150, INK, 2), s.t(x0 + 15 * k - 84, y0 - 10, '30°', INK, 14.5)
    s.save('pat-triangle.svg', OUT)

    s = Pic(620, 330, 'Water comes in without turning and leaves turning')
    wheel(s, 250, 170, 125, eye=.4)
    s.line(250, 170, 250 + 50 * math.cos(2.5), 170 - 50 * math.sin(2.5), RED, 2), s.t(224, 176, 'r₁', RED, 15), s.line(250, 170, 250 + 125 * math.cos(-1.2), 170 + 125 * math.sin(1.2), RED, 2), s.t(290, 236, 'r₂', RED, 15, 'start')
    x, y = 250 + 125 * math.cos(.55), 170 - 125 * math.sin(.55)
    d = .55 + math.pi / 2
    arrow(s, x, y, x + 95 * math.cos(d), y - 95 * math.sin(d), RED, 4), s.t(x + 95 * math.cos(d) + 14, y - 95 * math.sin(d) + 4, 'Vₜ: the energy', RED, 15, 'start')
    arrow(s, x, y, x + 60 * math.cos(.55), y - 60 * math.sin(.55), BLUE, 4), s.t(x + 60 * math.cos(.55) + 8, y - 60 * math.sin(.55) + 5, 'Vᵣ: the flow', BLUE, 15, 'start')
    for a in (0, 90, 180, 270):
        c, e = math.cos(math.radians(a + 45)), math.sin(math.radians(a + 45))
        arrow(s, 250 + 22 * c, 170 - 22 * e, 250 + 46 * c, 170 - 46 * e, BLUE, 2.4)
    s.arc(250, 170, 145, 200, 240, ORANGE, 3, head=True), s.t(92, 268, 'ω', ORANGE, 18)
    s.save('pat-euler.svg', OUT)

    s = Pic(740, 320, 'A Pelton wheel')
    s.add(f'<circle cx="185" cy="185" r="78" fill="#e2e8f0" stroke="{INK}" stroke-width="2.4"/>'), s.circle(185, 185, 8, INK)
    for i in range(12):
        a = math.radians(30 * i + 0)
        s.add(f'<circle cx="{185 + 90 * math.cos(a):.1f}" cy="{185 - 90 * math.sin(a):.1f}" r="12" fill="#ffffff" stroke="{INK}" stroke-width="2"/>')
    s.poly([(10, 72), (70, 86), (70, 100), (10, 114)], '#94a3b8', INK, 2), s.line(70, 93, 172, 93, BLUE, 8), s.t(108, 78, 'jet, V', BLUE, 15)
    s.path('M 172 90 C 200 84 200 62 160 58', BLUE, 3), arrow(s, 172, 59, 156, 58, BLUE, 3), s.arc(185, 185, 50, 130, 50, RED, 3, head=True), s.t(185, 162, 'U', RED, 16), s.t(185, 305, 'the cup sends the water back', GREY, 14)
    P = axes(s, 420, 258, 290, 195, (0, 40), (0, 40), [0, 10, 20, 30, 40], [0, 10, 20, 30, 40], 'speed of the cup (m/s)', 'power (kW)')
    curve(s, P, lambda u: pelton(.05, 39.6, u) / 1000, 0, 39.6, GREEN, 3), s.circle(*P(19.8, 39.2), 6, RED), s.t(P(19.8, 39.2)[0], P(19.8, 39.2)[1] + 26, '19.8 m/s', RED, 15)
    s.save('pat-pelton.svg', OUT)

    s = Pic(600, 340, 'Which turbine for which water')
    s.line(70, 290, 570, 290, INK, 2), s.line(70, 290, 70, 20, INK, 2), arrow(s, 540, 290, 575, 290, INK, 2), arrow(s, 70, 50, 70, 18, INK, 2)
    for x, y, rx, ry, n, sub, c, f in ((165, 80, 88, 48, 'Pelton', 'a mountain stream', BLUE, SKY), (305, 160, 100, 50, 'Francis', 'a dam', GREEN, '#dcfce7'), (450, 240, 100, 42, 'Kaplan', 'a wide river', ORANGE, '#ffedd5')):
        s.add(f'<ellipse cx="{x}" cy="{y}" rx="{rx}" ry="{ry}" fill="{f}" stroke="{c}" stroke-width="2.4"/>'), s.t(x, y - 2, n, c, 17), s.t(x, y + 18, sub, GREY, 13.5)
    s.t(320, 320, 'flow', INK, 16), s.t(58, 40, 'head', INK, 16, 'end')
    s.save('pat-family.svg', OUT)

    s = Pic(620, 380, 'Pump curve and pipe curve')
    P = axes(s, 70, 320, 500, 270, (0, .035), (0, 40), [0, .01, .02, .03], [0, 10, 20, 30, 40], 'flow (m³/s)', 'head (m)', fx=lambda v: f'{v:g}')
    curve(s, P, lambda q: 32 - 1e4 * q * q, 0, .035, BLUE, 3), curve(s, P, lambda q: 20 + 2e4 * q * q, 0, .0316, ORANGE, 3)
    q = P(.02, 28)
    s.circle(*q, 7, RED), s.t(q[0] + 12, q[1] + 62, '0.02 m³/s, 28 m', RED, 15, 'start'), s.line(q[0], q[1], q[0], 320, RED, 1.4, '5 4'), s.t(*P(.005, 33.5), 'pump: 32 at no flow', BLUE, 15), s.t(*P(.005, 16.5), 'pipe: 20 at no flow', ORANGE, 15)
    s.save('pat-curves.svg', OUT)

    s = Pic(620, 320, 'The pump at 0.8 of its speed')
    for i, (n, v, a, b) in enumerate((('flow', .8, '0.020', '0.016 m³/s'), ('head', .64, '28', '17.9 m'), ('power', .512, '8', '4.10 kW'))):
        x = 50 + 190 * i
        s.rect(x, 60, 60, 200, '#cbd5e1', INK, 1.4), s.rect(x + 70, 260 - 200 * v, 60, 200 * v, (BLUE, GREEN, RED)[i], INK, 1.4, .8)
        s.t(x + 30, 50, a, GREY, 14), s.t(x + 100, 252 - 200 * v, f'{round(100 * v)}%', INK, 16), s.t(x + 65, 306, n, INK, 16), s.t(x + 100, 280, b, INK, 13)
    s.line(30, 260, 590, 260, INK, 1.8), s.t(310, 24, 'grey: 1,450 rpm. colour: 1,160 rpm', GREY, 14)
    s.save('pat-affinity.svg', OUT)

    s = Pic(660, 340, 'Suction head: what the place gives')
    s.rect(60, 270, 190, 50, '#93c5fd', INK, 1.6), s.line(60, 230, 60, 320, INK, 2.4), s.line(250, 230, 250, 320, INK, 2.4), s.ground(255, 330, 118), s.path('M 180 300 L 180 88 L 226 88', BLUE, 9)
    s.circle(250, 88, 25, '#fef3c7', ORANGE), s.t(250, 93, 'pump', INK, 12.5), s.dim(120, 88, 120, 270, '4 m', 16), s.line(110, 88, 172, 88, GREY, 1.2, '4 4'), s.t(155, 312, 'well', INK, 14, 'end')
    y = 300
    for v, n, c, tx in ((4, '4 m: height', BLUE, INK), (1, '1 m: friction', ORANGE, INK), (4.89, '4.89 m: left over (NPSH)', GREEN, INK)):
        h = v * 27
        s.rect(390, y - h, 70, h, c, INK, 1.4, .75), s.t(472, y - h / 2 + 5, n, tx, 15, 'start')
        y -= h
    s.t(425, 22, '9.89 m to use', INK, 15), s.line(376, 300 - 8 * 27, 466, 300 - 8 * 27, RED, 3, '6 4'), s.t(370, 300 - 8 * 27 + 5, 'needs 3 m', RED, 15, 'end')
    s.save('pat-npsh.svg', OUT)

    s = Pic(720, 230, 'The steps of a design')
    for i, (a, b) in enumerate((('1. speed', 'and shape'), ('2. edge', 'Euler'), ('3. opening', 'width'), ('4. NPSH', 'no bubbles'), ('5. computer', 'test'), ('6. real', 'test'))):
        box(s, 12 + 118 * i, 50, 104, 66, a, b, SKY if i < 4 else '#dcfce7', BLUE if i < 4 else GREEN)
        if i:
            arrow(s, 12 + 118 * i - 14, 83, 12 + 118 * i - 2, 83, INK, 2.4)
    s.path('M 654 116 L 654 175 L 182 175', RED, 2.6), arrow(s, 182, 175, 182, 120, RED, 2.6), s.path('M 536 116 L 536 175', RED, 2.6), s.t(400, 198, 'not good enough: change the blades', RED, 15)
    s.t(240, 30, 'minutes, on paper', BLUE, 15), s.t(595, 30, 'days', GREEN, 15)
    s.save('pat-design.svg', OUT)


if __name__ == '__main__':
    check()
    pictures()
    print('all numbers agree; pictures drawn')
