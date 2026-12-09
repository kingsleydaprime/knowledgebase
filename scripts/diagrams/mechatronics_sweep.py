"""Draw the pictures added in the mechatronics picture sweep (2026-12-08), and check their numbers.

    python3 scripts/diagrams/mechatronics_sweep.py      # run from the vault root

The sweep (scripts/missing-pictures.py) found three lessons with no pictures and equation
blocks with no picture beside them. Where an existing picture already showed the system, the
lesson reuses it; this script draws the rest. Every number a picture shows is computed and
asserted against the lesson text first. Output: mechatronics/images/sweep-*.svg.
"""
import cmath
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from svgkit import INK, Svg  # noqa: E402

OUT = os.path.join('mechatronics', 'images')
BLUE, ORANGE, GREEN, PURPLE, RED, GREY = '#2563eb', '#f59e0b', '#059669', '#7c3aed', '#dc2626', '#6b7280'
LIGHT, FILL = '#e5e7eb', '#dbeafe'


def arrow(s, x1, y1, x2, y2, col=INK, w=2):
    s.line(x1, y1, x2, y2, color=col, width=w)
    a = math.atan2(y2 - y1, x2 - x1)
    for d in (2.6, -2.6):
        s.line(x2, y2, x2 - 10 * math.cos(a + d / 6), y2 - 10 * math.sin(a + d / 6), color=col, width=w)


def box(s, x, y, w, h, text, col=BLUE, size=13, sub=None):
    s.rect(x, y, w, h, col, opacity=0.13, stroke=col, width=1.5)
    s.text(x + w / 2, y + (h / 2 + 5 if not sub else h / 2 - 3), text, size=size, weight='bold')
    if sub:
        s.text(x + w / 2, y + h / 2 + 15, sub, size=11, color=GREY)


# ---------------------------------------------------------------- lesson 02
ELEMENTS = ['physical systems modelling', 'sensors and actuators', 'signals and systems',
            'computers and logic systems', 'software and data acquisition']


def five_elements():
    assert len(ELEMENTS) == 5
    s = Svg(720, 400, 'The five elements of mechatronics arranged around one mechatronic system: physical systems '
                      'modelling, sensors and actuators, signals and systems, computers and logic systems, and software and '
                      'data acquisition. Each feeds the system in the centre, and the system needs all five')
    cx, cy = 360, 210
    box(s, cx - 110, cy - 32, 220, 64, 'a mechatronic system', GREEN, 14)
    for i, e in enumerate(ELEMENTS):
        a = -math.pi / 2 + i * 2 * math.pi / 5
        x, y = cx + 250 * math.cos(a), cy + 150 * math.sin(a)
        box(s, x - 105, y - 24, 210, 48, f'{i + 1}. {e}', BLUE, 12)
        arrow(s, x - 30 * math.cos(a) * 1.0, y - 0.6 * 30 * math.sin(a) - (24 if math.sin(a) > 0.5 else 0) + (24 if math.sin(a) < -0.5 else 0),
              cx + 115 * math.cos(a), cy + 36 * math.sin(a), GREY, 1.5)
    s.text(360, 395, 'remove any one, and the product stops working as a whole', size=12.5, color=GREY, weight='bold')
    s.save('sweep-five-elements.svg', OUT)


# ---------------------------------------------------------------- lesson 04
ABS = [('wheel-speed sensors', 'measure each wheel'), ('ECU', 'spots a wheel about to lock'),
       ('valve modulator', 'cuts brake pressure'), ('brake and wheel', 'wheel speeds up again')]


def abs_loop():
    assert len(ABS) == 4
    s = Svg(720, 300, 'Anti-lock braking as a closed loop: wheel-speed sensors measure each wheel; the engine control unit '
                      'spots a wheel about to lock; the valve modulator cuts that brake\'s pressure; the brake eases and the '
                      'wheel speeds up again, which the sensors measure, many times a second')
    pos = [(40, 60), (400, 60), (400, 190), (40, 190)]
    for (name, what), (x, y) in zip(ABS, pos):
        box(s, x, y, 280, 60, name, BLUE, 14, what)
    arrow(s, 320, 90, 398, 90, INK)
    arrow(s, 540, 120, 540, 188, INK)
    arrow(s, 398, 220, 322, 220, INK)
    arrow(s, 180, 188, 180, 122, INK)
    s.text(360, 40, 'closed loop: the system measures the result of its own action', size=13.5, weight='bold')
    s.text(360, 285, 'about 15 times a second on each wheel', size=12, color=GREY)
    s.save('sweep-abs-loop.svg', OUT)


# ---------------------------------------------------------------- lesson 05
def spring_transducer():
    K, y = 400, 0.05
    F = K * y
    assert F == 20
    s = Svg(620, 330, 'A spring as a transducer: a spring of stiffness K = 400 N/m hangs from a support; a force F pulls its '
                      'end down and it stretches by y = 0.05 m. Force in, displacement out: F = K y = 400 times 0.05 = 20 N')
    s.rect(60, 30, 200, 14, GREY, opacity=0.5)
    zig = 'M 160 44 L 160 60 ' + ' '.join(f'L {145 if i % 2 else 175} {70 + i * 14}' for i in range(10)) + ' L 160 210 L 160 220'
    s.path(zig, INK, width=2)
    s.rect(130, 220, 60, 30, BLUE, opacity=0.25, stroke=BLUE)
    arrow(s, 160, 250, 160, 305, RED, 2.5)
    s.text(176, 300, 'F = 20 N', size=14, weight='bold', color=RED, anchor='start')
    s.line(215, 160, 245, 160, color=GREY, width=1, dash='4 3')
    s.line(215, 220, 245, 220, color=GREY, width=1, dash='4 3')
    arrow(s, 235, 165, 235, 216, GREEN, 2)
    s.text(250, 195, 'y = 0.05 m', size=14, weight='bold', color=GREEN, anchor='start')
    s.text(110, 140, 'K = 400 N/m', size=13, weight='bold', anchor='end')
    s.text(470, 120, 'force in', size=15, weight='bold', color=RED)
    s.text(470, 150, '→ spring →', size=15, weight='bold')
    s.text(470, 180, 'displacement out', size=15, weight='bold', color=GREEN)
    s.text(470, 230, 'F = K y = 400 × 0.05 = 20 N', size=13.5, weight='bold')
    s.save('sweep-spring-transducer.svg', OUT)


# ---------------------------------------------------------------- lesson 08
F, M, R = 500.0, 0.200, 0.025
REL = {'F': 0.001, 'm': 0.01 / 200, 'r': 0.01 / 25}
POW = {'F': 0.5, 'm': 0.5, 'r': 0.5}


def omega_numbers():
    w = math.sqrt(F / (M * R))
    terms = {k: POW[k] * REL[k] for k in REL}
    rel = math.sqrt(sum(t * t for t in terms.values()))
    assert round(w, 2) == 316.23
    assert terms == {'F': 0.0005, 'm': 0.000025, 'r': 0.0002}
    assert round(rel, 6) == 0.000539 and round(w * rel, 2) == 0.17
    return w, terms, rel


def error_flow():
    w, terms, rel = omega_numbers()
    s = Svg(720, 330, 'Error propagation for the robot\'s speed, omega = square root of F over m r. Three measured inputs '
                      'flow into one result: the force F = 500 N plus or minus 0.1 percent, the mass m = 200 g plus or minus '
                      '0.005 percent and the radius r = 25 mm plus or minus 0.04 percent. Each one\'s uncertainty, multiplied '
                      'by its power of one half, flows into omega = 316.23 rad/s, whose combined uncertainty is 0.054 percent, '
                      'plus or minus 0.17 rad/s')
    ins = [('F = 500 N', '± 0.1 %', 50), ('m = 200 g', '± 0.005 %', 135), ('r = 25 mm', '± 0.04 %', 220)]
    for (a, b, y) in ins:
        box(s, 30, y, 190, 60, a, BLUE, 14, b)
        arrow(s, 222, y + 30, 448, 165, GREY, 1.5)
        s.text(330, (y + 30 + 165) / 2 - 6, '× ½', size=12, color=ORANGE, weight='bold')
    box(s, 450, 125, 240, 80, 'ω = 316.23 rad/s', GREEN, 15, '± 0.054 %  (± 0.17 rad/s)')
    s.text(360, 30, 'each input\'s uncertainty flows into the result', size=14, weight='bold')
    s.text(360, 315, 'ω = √(F / (m r)): every power is ½, so each relative error is halved before combining', size=12.5, color=GREY)
    s.save('sweep-error-flow.svg', OUT)


def rss_triangle():
    _, terms, rel = omega_numbers()
    a, b, c = terms['F'] * 1e4, terms['r'] * 1e4, terms['m'] * 1e4
    assert (a, b, round(c, 2)) == (5.0, 2.0, 0.25) and round(math.sqrt(a * a + b * b + c * c), 2) == 5.39
    s = Svg(660, 360, 'Root-sum-square as a right-angled triangle. The force term, 5 parts in ten thousand, is drawn along '
                      'the bottom; the radius term, 2 parts in ten thousand, is drawn at right angles to it; the mass term, '
                      '0.25, is too small to see. The combined uncertainty is the long side, 5.39 parts in ten thousand, which '
                      'is less than the 7.25 you would get by simply adding them, because independent errors partly cancel')
    sc = 70
    x0, y0 = 90, 290
    arrow(s, x0, y0, x0 + a * sc, y0, BLUE, 3)
    arrow(s, x0 + a * sc, y0, x0 + a * sc, y0 - b * sc, ORANGE, 3)
    arrow(s, x0, y0, x0 + a * sc, y0 - b * sc, GREEN, 3)
    s.text(x0 + a * sc / 2, y0 + 24, 'force term: 5.0', size=13, weight='bold', color=BLUE)
    s.text(x0 + a * sc + 12, y0 - b * sc / 2, 'radius term: 2.0', size=13, weight='bold', color=ORANGE, anchor='start')
    s.text(x0 + a * sc / 2 - 20, y0 - b * sc / 2 - 18, 'combined: √(5² + 2² + 0.25²) = 5.39', size=13, weight='bold', color=GREEN, anchor='middle')
    s.text(330, 30, 'independent errors add like the sides of a right-angled triangle', size=14, weight='bold')
    s.text(330, 52, 'units: parts in 10,000 (relative uncertainty × 10⁴); the mass term, 0.25, is too small to draw', size=12, color=GREY)
    s.text(330, 340, 'simply adding gives 5 + 2 + 0.25 = 7.25: the worst case, when every error pushes the same way', size=12, color=GREY)
    s.save('sweep-rss-triangle.svg', OUT)


def omega_contributions():
    _, terms, rel = omega_numbers()
    rows = [('force F', terms['F'], BLUE), ('radius r', terms['r'], ORANGE), ('mass m', terms['m'], GREY),
            ('combined', rel, GREEN)]
    s = Svg(680, 260, 'Each measurement\'s contribution to the uncertainty in omega, as a percentage: the force 0.05 percent, '
                      'the radius 0.02 percent, the mass 0.0025 percent, and combined by root-sum-square 0.054 percent. The '
                      'force dominates; the mass hardly matters')
    top = max(v for _, v, _ in rows)
    for i, (k, v, col) in enumerate(rows):
        y = 50 + i * 48
        s.text(150, y + 22, k, size=13, anchor='end', weight='bold' if k == 'combined' else 'normal')
        w = 420 * v / top
        s.rect(165, y, w, 32, col, opacity=0.85)
        s.text(172 + w, y + 22, f'{100 * v:.2g} %', size=13, weight='bold', anchor='start')
    s.text(340, 28, 'which measurement matters for ω?', size=14, weight='bold')
    s.save('sweep-omega-contributions.svg', OUT)


def dosing_setup():
    A = math.pi * 1.25 ** 2 / 4
    v = math.sqrt(2 * 9.81 * 3.66)
    cq = 200 / (500 * 1000 * A * v)
    assert round(A, 4) == 1.2272 and round(v, 3) == 8.474 and round(cq * 1e5, 2) == 3.85
    s = Svg(680, 340, 'The dosing-valve experiment: a tank holds water at a head h = 3.66 m above an orifice of diameter '
                      'd = 1.25 m; water leaves through the orifice at about the square root of 2 g h, 8.47 m/s, and a mass '
                      'W = 200 kg is collected in a time t = 500 s. The discharge coefficient compares the flow measured with '
                      'the ideal flow, rho A times root 2 g h')
    s.rect(90, 50, 190, 230, FILL, stroke=BLUE, width=2)
    s.rect(92, 90, 186, 188, BLUE, opacity=0.25)
    s.line(60, 90, 88, 90, color=GREY, width=1, dash='4 3')
    s.line(60, 262, 88, 262, color=GREY, width=1, dash='4 3')
    arrow(s, 70, 95, 70, 258, PURPLE, 2)
    s.text(58, 180, 'h', size=15, weight='bold', color=PURPLE, anchor='end')
    s.text(58, 198, '3.66 m', size=11, color=PURPLE, anchor='end')
    s.rect(280, 250, 40, 24, GREY, opacity=0.6)
    s.text(300, 244, 'd = 1.25 m', size=12, weight='bold')
    s.path('M 320 262 C 380 262, 420 280, 440 300', BLUE, width=6)
    s.text(395, 252, '√(2gh) ≈ 8.47 m/s', size=12, color=BLUE, weight='bold')
    s.rect(420, 290, 140, 40, ORANGE, opacity=0.2, stroke=ORANGE)
    s.text(490, 315, 'W = 200 kg in t = 500 s', size=12, weight='bold')
    s.text(470, 90, 'C_q = W / (t ρ A √(2gh))', size=14, weight='bold')
    s.text(470, 120, 'measured flow ÷ ideal flow', size=12.5, color=GREY)
    s.text(470, 150, 'A = π d² / 4 = 1.2272 m²', size=12.5)
    s.text(470, 178, 'C_q = 3.85 × 10⁻⁵', size=13, weight='bold', color=GREEN)
    s.save('sweep-dosing-setup.svg', OUT)


def impedance_triangle():
    w = 2 * math.pi * 50
    Rr, L, C = 2000, 0.8, 5e-6
    XL, XC = w * L, 1 / (w * C)
    D = XL - XC
    Z = math.hypot(Rr, D)
    assert round(XL, 1) == 251.3 and round(XC, 1) == 636.6 and round(D, 1) == -385.3 and round(Z, 1) == 2036.8
    assert round(Rr / Z, 3) == 0.982 and round(abs(D) / Z, 3) == 0.189
    s = Svg(660, 300, 'The RLC impedance as a right-angled triangle at 50 hertz: the resistance R = 2000 ohms along the '
                      'bottom, the net reactance X_L minus X_C = minus 385.3 ohms at right angles, and the impedance Z = 2036.8 '
                      'ohms as the long side. Because R is so much longer than the reactance, Z is nearly equal to R, which is '
                      'why the resistance dominates the uncertainty')
    sc = 0.2
    x0, y0 = 60, 90
    arrow(s, x0, y0, x0 + Rr * sc, y0, BLUE, 3)
    arrow(s, x0 + Rr * sc, y0, x0 + Rr * sc, y0 - D * sc, ORANGE, 3)
    arrow(s, x0, y0, x0 + Rr * sc, y0 - D * sc, GREEN, 3)
    s.text(x0 + Rr * sc / 2, y0 - 10, 'R = 2000 Ω', size=13, weight='bold', color=BLUE)
    s.text(x0 + Rr * sc + 10, y0 - D * sc / 2, 'X_L − X_C = −385.3 Ω', size=13, weight='bold', color=ORANGE, anchor='start')
    s.text(x0 + Rr * sc / 2 - 30, y0 - D * sc / 2 + 34, 'Z = 2036.8 Ω', size=13, weight='bold', color=GREEN)
    s.text(330, 260, 'Z = √(R² + (X_L − X_C)²): R/Z = 0.982, |X_L − X_C|/Z = 0.189', size=12.5, color=GREY)
    s.text(330, 282, 'R is the long side, so its uncertainty matters most', size=12.5, weight='bold')
    s.text(330, 30, 'the impedance triangle at 50 Hz', size=14, weight='bold')
    s.save('sweep-impedance-triangle.svg', OUT)


# ---------------------------------------------------------------- lesson 15
POLE_CASES = [('M=1, f=4, K=3', 1, 4, 3, BLUE), ('M=1, f=2, K=5', 1, 2, 5, ORANGE), ('M=1, f=0, K=4', 1, 0, 4, PURPLE)]


def roots(M, f, K):
    d = cmath.sqrt(f * f - 4 * M * K)
    return [(-f + d) / (2 * M), (-f - d) / (2 * M)]


def poles():
    r = {name: roots(M, f, K) for name, M, f, K, _ in POLE_CASES}
    assert sorted(z.real for z in r['M=1, f=4, K=3']) == [-3, -1]
    assert {(z.real, abs(z.imag)) for z in r['M=1, f=2, K=5']} == {(-1, 2)}
    assert {(z.real, abs(z.imag)) for z in r['M=1, f=0, K=4']} == {(0, 2)}
    s = Svg(680, 390, 'Poles of the mass-spring-damper characteristic equation M s squared plus f s plus K = 0, on the '
                      's-plane, for three example values. With M = 1, f = 4, K = 3 the poles are -1 and -3 on the real axis: '
                      'the mass settles without oscillating. With M = 1, f = 2, K = 5 they are -1 plus and minus 2j: it '
                      'oscillates while settling. With no damper, f = 0 and K = 4, they are plus and minus 2j on the imaginary '
                      'axis: it oscillates for ever, like the tapped mass')
    cx, cy, sc = 420, 165, 45
    s.line(cx - 4 * sc - 20, cy, cx + 1.5 * sc, cy, color=INK, width=1.5)
    s.line(cx, cy - 3 * sc, cx, cy + 3 * sc, color=INK, width=1.5)
    s.text(cx + 1.5 * sc + 4, cy + 4, 'real', size=12, anchor='start')
    s.text(cx + 6, cy - 3 * sc + 4, 'imaginary', size=12, anchor='start')
    for v in (-3, -2, -1):
        s.line(cx + v * sc, cy - 4, cx + v * sc, cy + 4)
        s.text(cx + v * sc, cy + 20, str(v), size=11, color=GREY)
    for v in (-2, 2):
        s.line(cx - 4, cy - v * sc, cx + 4, cy - v * sc)
        s.text(cx - 10, cy - v * sc + 4, f'{v}j', size=11, color=GREY, anchor='end')
    s.rect(cx - 4 * sc - 20, cy - 3 * sc, 4 * sc + 20, 6 * sc, GREEN, opacity=0.06)
    s.text(cx - 2 * sc, cy - 3 * sc + 16, 'left half: stable', size=12, color=GREEN, weight='bold')
    for name, M, f, K, col in POLE_CASES:
        for z in r[name]:
            x, y = cx + z.real * sc, cy - z.imag * sc
            s.line(x - 7, y - 7, x + 7, y + 7, color=col, width=3)
            s.line(x - 7, y + 7, x + 7, y - 7, color=col, width=3)
    legend = [('M=1, f=4, K=3: −1, −3 (settles, no swing)', BLUE), ('M=1, f=2, K=5: −1 ± 2j (swings, then settles)', ORANGE),
              ('M=1, f=0, K=4: ± 2j (swings for ever)', PURPLE)]
    for i, (t, col) in enumerate(legend):
        s.text(20, 318 + i * 22, '× ' + t, size=12.5, weight='bold', color=col, anchor='start')
    s.text(340, 28, 'the roots of M s² + f s + K = 0 decide how the mass moves', size=14, weight='bold')
    s.save('sweep-poles.svg', OUT)


# ---------------------------------------------------------------- lesson 33
LINKS = [0.5, 0.7, 0.8, 0.6, 0.9, 0.7]
Q = [45, 60, 90, 120, 150, 180]


def t4_pose():
    pts = [(0.0, 0.0)]
    for l, q in zip(LINKS, Q):
        x, y = pts[-1]
        pts.append((x + l * math.cos(math.radians(q)), y + l * math.sin(math.radians(q))))
    xe, ye = pts[-1]
    assert round(xe, 3) == -1.076 and round(ye, 3) == 2.729
    return pts


def absolute_angles():
    s = Svg(620, 300, 'The tutorial\'s absolute angles: each link\'s angle q is measured from the horizontal x direction, '
                      'not from the link before. Link 1 points at q1 = 45 degrees; link 2, starting where link 1 ends, points '
                      'at q2 = 60 degrees, measured from its own dashed horizontal line. So link i\'s tip moves by l_i cos q_i '
                      'across and l_i sin q_i up')
    sc = 260
    pts = t4_pose()[:3]
    for i in range(2):
        (x1, y1), (x2, y2) = pts[i], pts[i + 1]
        X1, Y1, X2, Y2 = 80 + x1 * sc, 260 - y1 * sc, 80 + x2 * sc, 260 - y2 * sc
        s.line(X1, Y1, X1 + 150, Y1, color=GREY, width=1, dash='4 3')
        s.line(X1, Y1, X2, Y2, color=BLUE, width=8)
        s.circle(X1, Y1, 7, '#ffffff', stroke=INK)
        a0, a1 = 0, math.radians(Q[i])
        r = 48
        s.path(f'M {X1 + r:.1f} {Y1:.1f} A {r} {r} 0 0 0 {X1 + r * math.cos(a1):.1f} {Y1 - r * math.sin(a1):.1f}', ORANGE, width=2.5)
        s.text(X1 + r + 14, Y1 - 14, f'q{i + 1} = {Q[i]}°', size=13, weight='bold', color=ORANGE, anchor='start')
        s.text((X1 + X2) / 2 - 14, (Y1 + Y2) / 2, f'l{i + 1} = {LINKS[i]} m', size=12.5, weight='bold', color=BLUE, anchor='end')
    s.text(430, 80, 'each angle from the horizontal,', size=13.5, weight='bold', anchor='start')
    s.text(430, 102, 'not from the previous link', size=13.5, weight='bold', anchor='start')
    s.text(430, 140, 'x = Σ lᵢ cos qᵢ', size=13.5, anchor='start')
    s.text(430, 164, 'y = Σ lᵢ sin qᵢ', size=13.5, anchor='start')
    s.save('sweep-absolute-angles.svg', OUT)


def pose_picture():
    pts = t4_pose()
    s = Svg(640, 400, 'The six-link arm of tutorial T_4 at q = 45, 60, 90, 120, 150 and 180 degrees, with links 0.5, 0.7, '
                      '0.8, 0.6, 0.9 and 0.7 m. The links climb up and curl back to the left, and the hand ends at x = -1.076 m, '
                      'y = 2.729 m: one point, not an area')
    sc = 110
    ox, oy = 360, 360
    s.line(40, oy, 620, oy, color=LIGHT, width=1)
    s.line(ox, 20, ox, oy, color=LIGHT, width=1)
    for i in range(len(pts) - 1):
        (x1, y1), (x2, y2) = pts[i], pts[i + 1]
        s.line(ox + x1 * sc, oy - y1 * sc, ox + x2 * sc, oy - y2 * sc, color=BLUE, width=7)
        s.circle(ox + x1 * sc, oy - y1 * sc, 6, '#ffffff', stroke=INK)
        s.text(ox + (x1 + x2) / 2 * sc + 10, oy - (y1 + y2) / 2 * sc, f'{Q[i]}°', size=11.5, color=ORANGE, weight='bold', anchor='start')
    xe, ye = pts[-1]
    s.circle(ox + xe * sc, oy - ye * sc, 8, RED)
    s.text(ox + xe * sc - 12, oy - ye * sc - 14, f'hand ({xe:.3f}, {ye:.3f}) m', size=13, weight='bold', color=RED, anchor='end')
    s.text(ox + 8, oy - 6, 'base', size=11, color=GREY, anchor='start')
    s.text(320, 390, 'one set of joint angles gives one hand position: a point, not a volume', size=12.5, weight='bold', color=GREY)
    s.save('sweep-t4-pose.svg', OUT)


# ---------------------------------------------------------------- lesson 36
def two_finger_friction():
    W = 0.5 * 9.81
    N = W / (2 * 0.4)
    assert round(W, 3) == 4.905 and round(N, 2) == 6.13
    s = Svg(620, 330, 'Two fingers holding a 0.5 kg block from opposite sides: each presses inward with a normal force N, '
                      'and friction at each contact can push up by at most mu N with mu = 0.4. The two friction forces must '
                      'hold up the weight W = 4.905 N, so 2 times 0.4 times N must be at least 4.905, giving N at least 6.13 N')
    s.rect(250, 110, 120, 120, ORANGE, opacity=0.25, stroke=ORANGE, width=2)
    s.text(310, 175, '0.5 kg', size=14, weight='bold')
    for x, d in ((150, 1), (470, -1)):
        s.rect(x - 40 if d > 0 else x, 140, 40 + 60 * 0, 60, GREY, opacity=0.5)
    arrow(s, 150, 170, 246, 170, BLUE, 3)
    arrow(s, 470, 170, 374, 170, BLUE, 3)
    s.text(195, 160, 'N', size=15, weight='bold', color=BLUE)
    s.text(425, 160, 'N', size=15, weight='bold', color=BLUE)
    arrow(s, 262, 200, 262, 128, GREEN, 3)
    arrow(s, 358, 200, 358, 128, GREEN, 3)
    s.text(240, 120, 'μN', size=14, weight='bold', color=GREEN, anchor='end')
    s.text(380, 120, 'μN', size=14, weight='bold', color=GREEN, anchor='start')
    arrow(s, 310, 230, 310, 300, RED, 3)
    s.text(322, 290, 'W = 4.905 N', size=14, weight='bold', color=RED, anchor='start')
    s.text(310, 30, 'friction holds it up: 2 μ N ≥ W', size=15, weight='bold')
    s.text(310, 54, 'N ≥ 4.905 / (2 × 0.4) = 6.13 N per finger', size=13.5, color=GREY)
    s.save('sweep-two-finger-friction.svg', OUT)


# ---------------------------------------------------------------- lesson 37
def t6_reach():
    Rmax = 1.0 + 1.5 + 1.0
    d = math.hypot(3, 2)
    th = math.degrees(math.atan2(2, 3))
    assert Rmax == 3.5 and round(d, 2) == 3.61 and round(th, 1) == 33.7 and d > Rmax
    s = Svg(560, 400, 'Reach check for tutorial T_6 Q2: a three-link arm with links 1.0, 1.5 and 1.0 m can reach at most '
                      '3.5 m from its base, shown as a circle. The target (3.0, 2.0) is 3.61 m away, just outside the circle, so '
                      'it cannot be reached; the best the arm can do is stretch straight towards it at 33.7 degrees')
    sc = 85
    ox, oy = 60, 340
    s.path(f'M {ox + Rmax * sc:.1f} {oy} A {Rmax * sc:.1f} {Rmax * sc:.1f} 0 0 0 {ox:.1f} {oy - Rmax * sc:.1f}', GREEN, width=2.5, dash='6 4')
    s.line(ox, oy, ox + 3.6 * sc, oy, color=LIGHT, width=1)
    s.line(ox, oy, ox, oy - 3.6 * sc, color=LIGHT, width=1)
    a = math.radians(th)
    s.line(ox, oy, ox + Rmax * math.cos(a) * sc, oy - Rmax * math.sin(a) * sc, color=BLUE, width=7)
    s.circle(ox, oy, 7, '#ffffff', stroke=INK)
    tx, ty = ox + 3 * sc, oy - 2 * sc
    s.circle(tx, ty, 7, RED)
    s.text(tx + 10, ty - 10, 'target (3.0, 2.0): d = 3.61 m', size=13, weight='bold', color=RED, anchor='start')
    s.text(ox + 1.2 * sc, oy - 2.95 * sc, 'reach limit: 3.5 m', size=13, weight='bold', color=GREEN, anchor='start')
    s.text(ox + 1.6 * sc, oy - 0.55 * sc, 'stretched at 33.7°', size=12.5, color=BLUE, weight='bold', anchor='start')
    s.text(280, 28, 'd = 3.61 m > 3.5 m: out of reach', size=15, weight='bold')
    s.save('sweep-t6-reach.svg', OUT)


def compliance():
    s = Svg(660, 320, 'Compliant control: the robot hand is joined to its desired position x_d by a virtual spring K and '
                      'damper B, programmed into the controller. When the hand meets a table that is higher than expected, the '
                      'spring is compressed and pushes with a limited force F = K (x_d minus x) plus B times the velocity '
                      'difference, instead of driving harder and harder. Small K is soft, large K is stiff')
    s.rect(60, 250, 540, 24, GREY, opacity=0.4)
    s.text(330, 300, 'the table: 1 mm higher than the model says', size=12.5, color=GREY)
    s.rect(270, 200, 120, 50, BLUE, opacity=0.25, stroke=BLUE, width=2)
    s.text(330, 230, 'hand at x', size=13, weight='bold')
    s.line(160, 60, 500, 60, color=PURPLE, width=1.5, dash='5 4')
    s.text(505, 64, 'desired x_d (inside the table)', size=12, color=PURPLE, anchor='start')
    zig = 'M 300 70 ' + ' '.join(f'L {290 if i % 2 else 310} {82 + i * 11}' for i in range(10)) + ' L 300 200'
    s.path(zig, ORANGE, width=2.5)
    s.text(280, 140, 'K', size=15, weight='bold', color=ORANGE, anchor='end')
    s.rect(352, 110, 16, 50, GREEN, opacity=0.3, stroke=GREEN)
    s.line(360, 70, 360, 110, color=GREEN, width=2)
    s.line(360, 160, 360, 200, color=GREEN, width=2)
    s.text(378, 140, 'B', size=15, weight='bold', color=GREEN, anchor='start')
    s.text(330, 30, 'F = K (x_d − x) + B (ẋ_d − ẋ): the hand behaves like a spring and damper', size=14, weight='bold')
    s.save('sweep-compliance.svg', OUT)


# ---------------------------------------------------------------- lesson 07
CLASSES = [('1. signal character', ('analogue', 'thermistor: any voltage in range'), ('digital', 'encoder: counted pulses')),
           ('2. power supply', ('active', 'strain gauge: needs a supply'), ('passive', 'thermocouple: makes its own voltage')),
           ('3. mode of operation', ('deflection', 'spring pressure gauge: read the needle'), ('null', 'beam balance: adjust until level')),
           ('4. subject measured', ('e.g. optical', 'heart-rate sensor: light'), ('e.g. thermal', 'skin-temperature sensor'))]


def sensor_classes():
    assert len(CLASSES) == 4 and all(len(c) == 3 for c in CLASSES)
    s = Svg(760, 330, 'Four ways to classify a sensor, each with the lesson\'s examples. Signal character: analogue, like a '
                      'thermistor, or digital, like an encoder. Power supply: active, like a strain gauge that needs a supply, '
                      'or passive, like a thermocouple that makes its own voltage. Mode of operation: deflection, like a spring '
                      'pressure gauge, or null, like a beam balance. Subject measured: for example optical, like a heart-rate '
                      'sensor, or thermal, like a skin-temperature sensor')
    s.text(380, 28, 'one sensor, four questions: every sensor gets one answer on each row', size=14, weight='bold')
    for i, (q, a, b) in enumerate(CLASSES):
        y = 50 + i * 68
        s.text(20, y + 34, q, size=13, weight='bold', anchor='start')
        for j, (name, ex) in enumerate((a, b)):
            x = 210 + j * 270
            box(s, x, y, 250, 56, name, [BLUE, ORANGE][j], 13.5, ex)
    s.save('sweep-sensor-classes.svg', OUT)


if __name__ == '__main__':
    for fn in (five_elements, abs_loop, spring_transducer, error_flow, rss_triangle, omega_contributions, dosing_setup,
               impedance_triangle, poles, absolute_angles, pose_picture, two_finger_friction, t6_reach, compliance, sensor_classes):
        fn()
    print('mechatronics sweep diagrams: done')
