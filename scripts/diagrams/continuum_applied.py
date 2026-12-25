"""Draw the pictures for the continuum-mechanics lessons 13 to 19, and check every number in them.

    python3 scripts/diagrams/continuum_applied.py      # run from the vault root

Output: continuum-mechanics/images/ca-*.svg. Numbers are recomputed here, never copied from the lessons.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from continuum_core import BLUE, GREEN, GREY, INK, ORANGE, OUT, PURPLE, RED, arrow, close, poly  # noqa: E402
from continuum_more import rows_text  # noqa: E402
from svgkit import Svg  # noqa: E402
from systems_simulation import Plot  # noqa: E402

Svg.subscripts = False


def span(a, b, n=60):
    return [a + (b - a) * i / n for i in range(n + 1)]


def spring(s, x1, x2, y, col=INK, n=6, amp=9):
    lead = 10
    step = (x2 - x1 - 2 * lead) / (2 * n)
    pts = [(x1, y), (x1 + lead, y)]
    pts += [(x1 + lead + step * (i + 0.5), y + (amp if i % 2 else -amp)) for i in range(2 * n)]
    pts += [(x2 - lead, y), (x2, y)]
    s.path('M ' + ' L '.join(f'{x:.1f} {y:.1f}' for x, y in pts), col, width=2.2)


def dashpot(s, x1, x2, y, col=INK):
    m = (x1 + x2) / 2
    s.line(x1, y, m - 14, y, color=col, width=2.2)
    s.path(f'M {m + 18} {y - 12} L {m - 14} {y - 12} L {m - 14} {y + 12} L {m + 18} {y + 12}', col, width=2.2)
    s.line(m + 6, y - 9, m + 6, y + 9, color=col, width=3)
    s.line(m + 6, y, x2, y, color=col, width=2.2)


# ================= lesson 13 =================
def same_push():
    s = Svg(760, 300, 'The same 100 N pull on a steel rod and on a rubber rod of the same size. The steel rod stretches by '
                      '0.005 mm, too little to see. The rubber rod stretches by 100 mm. The balance laws are the same for '
                      'both; the material is not')
    F, A, L = 100.0, 100.0, 1000.0          # N, mm2, mm
    close(F / A / 200000 * L, 0.005, 1e-9)
    close(F / A / 10 * L, 100, 1e-9)
    for y, name, col, grow, lab in ((70, 'steel', '#cbd5e1', 0, '0.005 mm longer'), (180, 'rubber', '#fde68a', 40, '100 mm longer')):
        s.rect(60, y - 22, 14, 74, GREY)
        s.rect(74, y, 400, 30, col, stroke=INK)
        if grow:
            s.rect(474, y, grow, 30, '#fca5a5', stroke=INK)
        x = 474 + grow
        arrow(s, x, y + 15, x + 70, y + 15, RED, 3)
        s.text(x + 78, y + 10, '100 N', size=13, color=RED, anchor='start')
        s.text(x + 78, y + 28, lab, size=13, color=BLUE, anchor='start')
        s.text(270, y + 20, f'{name}, 1 m long', size=14)
    s.text(380, 275, 'same laws, same force, different material', size=14, weight='bold')
    s.save('ca-same-push.svg', OUT)


def objectivity():
    s = Svg(760, 330, 'A bar stretched and then turned by 40° carries the same pull along its own length. The stress turns '
                      'with the bar. No new stress appears because of the turning')
    c, sn = math.cos(math.radians(40)), math.sin(math.radians(40))
    # Q diag(100, 0) Q^T keeps its principal values
    a, b, d = 100 * c * c, 100 * c * sn, 100 * sn * sn
    close((a + d) / 2 + math.hypot((a - d) / 2, b), 100, 1e-9)
    for cx, ang, lab in ((190, 0, 'stretched'), (540, 40, 'stretched, then turned 40°')):
        t = math.radians(ang)
        cc, ss = math.cos(t), math.sin(t)
        R = lambda x, y: (cx + x * cc - y * ss, 150 - (x * ss + y * cc))
        poly(s, [R(-70, -18), R(70, -18), R(70, 18), R(-70, 18)], BLUE, '#dbeafe')
        arrow(s, *R(72, 0), *R(125, 0), RED, 3)
        arrow(s, *R(-72, 0), *R(-125, 0), RED, 3)
        s.text(cx, 290, lab, size=14, weight='bold')
    s.text(190, 105, '100 MPa along the bar', size=13, color=RED)
    s.text(655, 195, 'still 100 MPa', size=13, color=RED)
    s.text(655, 213, 'along the bar', size=13, color=RED)
    arrow(s, 330, 150, 395, 150, GREY, 2)
    s.save('ca-objectivity.svg', OUT)


def power_law():
    K, n = 10.0, 0.5
    mu = lambda g: K * g ** (n - 1)
    close(mu(1), 10, 1e-9); close(mu(100), 1, 1e-9)
    close(mu(1) * 1, 10, 1e-9); close(mu(100) * 100, 100, 1e-9)
    s = Svg(760, 360, 'Viscosity of a paint with K = 10 and n = 0.5 against shear rate. It falls from 10 Pa·s at a rate of 1 '
                      'per second, dripping slowly, to 1 Pa·s at 100 per second, under the brush. A Newtonian liquid would '
                      'be a flat line')
    p = Plot(s, 80, 30, 400, 270, 0, 120, 0, 12)
    p.axes([0, 20, 40, 60, 80, 100, 120], [0, 2, 4, 6, 8, 10, 12], 'shear rate (per second)', 'viscosity (Pa·s)')
    p.curve([(g, mu(g)) for g in [0.75 + 119.25 * (i / 200) ** 2 for i in range(201)]], BLUE)
    p.curve([(0, 10), (120, 10)], GREY, dash='6 4')
    p.dot(1, mu(1), RED); p.dot(100, mu(100), RED)
    s.text(*[v + d for v, d in zip(p.P(100, 1), (0, -14))], '1 Pa·s', size=13, color=RED)
    rows_text(s, 510, 80, [('paint: thinner when sheared fast', BLUE), ('Newtonian: same at every rate', GREY),
                           ('standing: 10 Pa·s, thick', RED), ('under the brush: 1 Pa·s, thin', RED)])
    s.save('ca-power-law.svg', OUT)


def unload():
    E, sy, e = 200000.0, 250.0, 0.005
    el = sy / E
    close(el, 0.00125, 1e-12); close(e - el, 0.00375, 1e-12)
    s = Svg(760, 360, 'Stress against strain for steel stretched to 0.5 %. It rises straight to 250 MPa at 0.125 %, then stays '
                      'level. When the load is removed it comes down along a line as steep as the first one, and ends at '
                      '0.375 %, not at 0. That strain is permanent')
    p = Plot(s, 80, 30, 420, 270, 0, 0.6, 0, 300)
    p.axes([0, 0.1, 0.2, 0.3, 0.4, 0.5, 0.6], [0, 50, 100, 150, 200, 250, 300], 'strain (%)', 'stress (MPa)')
    p.curve([(0, 0), (el * 100, sy), (e * 100, sy)], BLUE)
    p.curve([(e * 100, sy), ((e - el) * 100, 0)], ORANGE)
    p.dot(0.5, 250, INK); p.dot(0.375, 0, RED)
    rows_text(s, 525, 80, [('loading', BLUE), ('unloading: same slope E', ORANGE), ('springs back: 0.125 %', INK),
                           ('stays for good: 0.375 %', RED)])
    s.save('ca-unload.svg', OUT)


def hardening():
    s = Svg(760, 330, 'Two ways a yield limit can move after steel is pulled from 250 to 300 MPa. Isotropic: the safe range '
                      'grows both ways, −300 to 300. Kinematic: the range keeps its width of 500 and slides, −200 to 300, '
                      'so the steel now yields early in compression, at −200')
    X = lambda v: 400 + v * 0.8
    for y, lo, hi, name, col in ((70, -250, 250, 'at first', GREY), (145, -300, 300, 'isotropic: grows', BLUE),
                                 (220, -200, 300, 'kinematic: slides', ORANGE)):
        s.rect(X(lo), y, X(hi) - X(lo), 30, col, opacity=0.35, stroke=col, width=2)
        s.text(X(lo) + 8, y + 20, f'{lo}'.replace('-', '−'), size=13, anchor='start')
        s.text(X(hi) - 8, y + 20, str(hi), size=13, anchor='end')
        s.text(140, y + 20, name, size=14, anchor='end', weight='bold')
    assert 300 - (-200) == 500 == 250 - (-250)
    s.line(X(0), 50, X(0), 265, color=INK, width=1.2, dash='4 4')
    s.text(X(0), 40, '0', size=13)
    s.text(X(0), 290, 'stress (MPa): inside a bar the steel stays elastic', size=13, color=GREY)
    s.text(X(-200), 267, 'yields early here', size=12, color=RED)
    s.save('ca-hardening.svg', OUT)


def maxwell():
    E, eps, tau = 1000.0, 0.01, 100.0
    f = lambda t: E * eps * math.exp(-t / tau)
    close(f(0), 10, 1e-9); close(f(100), 3.68); close(f(200), 1.35)
    s = Svg(760, 380, 'A Maxwell material, a spring and a dashpot in a line, held at a strain of 1 %. The stress starts at 10 '
                      'MPa, falls to 3.68 MPa after 100 s and to 1.35 MPa after 200 s')
    p = Plot(s, 80, 60, 400, 250, 0, 400, 0, 11)
    p.axes([0, 100, 200, 300, 400], [0, 2, 4, 6, 8, 10], 'time (s)', 'stress (MPa)')
    p.curve([(t, f(t)) for t in span(0, 400)], BLUE)
    for t in (0, 100, 200):
        p.dot(t, f(t), RED)
        if t:
            x, y = p.P(t, f(t))
            s.text(x + 10, y - 8, f'{f(t):.2f}', size=13, color=RED, anchor='start')
    s.rect(516, 90, 8, 50, GREY)
    spring(s, 524, 600, 115, BLUE)
    dashpot(s, 600, 680, 115, ORANGE)
    s.circle(684, 115, 4, INK)
    s.text(562, 155, 'spring E', size=13, color=BLUE)
    s.text(645, 155, 'dashpot η', size=13, color=ORANGE)
    rows_text(s, 510, 200, [('held at 1 % strain', INK), ('τ = η/E = 100 s', INK), ('the dashpot creeps out,', GREY),
                            ('so the spring relaxes', GREY)])
    s.save('ca-maxwell.svg', OUT)


# ================= lesson 14 =================
LAM, MU = 200 * 0.3 / (1.3 * 0.4), 200 / 2.6            # steel, GPa


def twice_the_pull():
    s = Svg(760, 300, 'A spring with no load, with 1 kg and with 2 kg. The first weight stretches it by 2 cm and two weights '
                      'stretch it by 4 cm. Take the weights off and it goes back to where it began')
    for x, w in ((170, 0), (380, 1), (590, 2)):
        s.rect(x - 60, 30, 120, 10, GREY)
        top, length, n = 40, 90 + 40 * w, 7
        pts = [(x, top)] + [(x + (12 if i % 2 else -12), top + 10 + (length - 20) * (i + 0.5) / (2 * n)) for i in range(2 * n)] + [(x, top + length)]
        s.path('M ' + ' L '.join(f'{a:.1f} {b:.1f}' for a, b in pts), BLUE, width=2.2)
        for i in range(w):
            s.rect(x - 22, top + length + 24 * i, 44, 22, '#fca5a5', stroke=INK)
            s.text(x, top + length + 16 + 24 * i, '1 kg', size=12)
        s.text(x + 45, top + length + (4 if w else -8), f'{2 * w} cm' if w else 'start', size=13, color=RED, anchor='start')
    s.line(110, 130, 680, 130, color=GREY, width=1, dash='5 4')
    s.text(380, 285, 'twice the pull, twice the stretch', size=14, weight='bold')
    s.save('ca-twice-the-pull.svg', OUT)


def rod():
    E, nu, sig = 200000.0, 0.3, 100.0
    e, lat = sig / E, -nu * sig / E
    close(e * 2000, 1.0, 1e-9); close(lat * 20, -0.003, 1e-9)
    s = Svg(760, 280, 'A steel rod 2 m long and 20 mm thick under 100 MPa. It gets 1 mm longer, a strain of 0.0005, and 0.003 '
                      'mm thinner, a strain of −0.00015. The dashed outline is the rod before, and the change is drawn far '
                      'too big')
    s.path('M 120 90 L 520 90 L 520 160 L 120 160 Z', GREY, width=2, dash='6 4')
    s.rect(120, 98, 440, 54, '#dbeafe', stroke=BLUE, width=2)
    arrow(s, 118, 125, 50, 125, RED, 3); arrow(s, 562, 125, 630, 125, RED, 3)
    s.text(675, 130, '100 MPa', size=14, color=RED)
    s.text(340, 130, 'ε₁₁ = 0.0005, along', size=14)
    s.text(340, 75, 'ε₂₂ = −0.00015, across: 0.003 mm thinner', size=13, color=ORANGE)
    s.text(540, 190, '1 mm longer', size=13, color=BLUE)
    s.text(340, 245, '−ε₂₂ / ε₁₁ = 0.00015 / 0.0005 = 0.3 = ν', size=14, weight='bold')
    s.save('ca-rod.svg', OUT)


def held_plate():
    lam, mu, e = 115.4, 76.9, 0.001
    close(LAM, lam, 0.05); close(MU, mu, 0.05)
    s11, s22 = (LAM + 2 * MU) * e * 1000, LAM * e * 1000
    close(s11, 269.2, 0.05); close(s22, 115.4, 0.05)
    s = Svg(760, 320, 'The same strain ε₁₁ = 0.001 in steel in two cases. Free sides: the stress is 200 MPa along the pull and 0 '
                      'across. Sides held so they cannot shrink: 269.2 MPa along the pull and 115.4 MPa across')
    base = 250
    for x0, vals, name in ((130, (200, 0, 0), 'sides free'), (470, (s11, s22, s22), 'sides held')):
        s.text(x0 + 90, 30, name, size=15, weight='bold')
        for i, v in enumerate(vals):
            x = x0 + 65 * i
            s.rect(x, base - v * 0.7, 46, v * 0.7, (RED, BLUE, BLUE)[i])
            s.text(x + 23, base - v * 0.7 - 8, f'{v:.1f}' if v % 1 else f'{v:.0f}', size=13)
            s.text(x + 23, base + 18, ('σ₁₁', 'σ₂₂', 'σ₃₃')[i], size=13)
        s.line(x0 - 10, base, x0 + 190, base, color=GREY, width=1.5)
    s.text(380, 300, 'ε₁₁ = 0.001 in both, stresses in MPa', size=13, color=GREY)
    s.save('ca-held-plate.svg', OUT)


def plane_cases():
    nu, E, s11, s22 = 0.3, 200000.0, 100.0, 50.0
    close(-nu / E * (s11 + s22), -0.000225, 1e-12); close(nu * (s11 + s22), 45, 1e-9)
    s = Svg(760, 330, 'Left, a thin plate: its faces are free, so σ₃₃ = 0 and it gets thinner, ε₃₃ = −0.000225. Right, a long '
                      'dam: a slice in the middle cannot move along the length, so ε₃₃ = 0 and a stress σ₃₃ = 45 MPa appears')
    poly(s, [(90, 90), (250, 90), (250, 210), (90, 210)], BLUE, '#dbeafe')
    poly(s, [(90, 90), (100, 80), (260, 80), (250, 90)], BLUE, '#bfdbfe')
    poly(s, [(250, 90), (260, 80), (260, 200), (250, 210)], BLUE, '#93c5fd')
    s.text(170, 145, 'thin plate', size=14, weight='bold')
    s.text(170, 168, 'plane stress', size=13)
    d = 150
    poly(s, [(430, 210), (470, 110), (490, 110), (550, 210)], BLUE, '#dbeafe')
    poly(s, [(490, 110), (490 + d, 110 - 50), (550 + d, 210 - 50), (550, 210)], BLUE, '#bfdbfe')
    poly(s, [(470, 110), (470 + d, 60), (490 + d, 60), (490, 110)], BLUE, '#93c5fd')
    s.text(487, 175, 'dam', size=14, weight='bold')
    s.text(600, 140, 'plane strain', size=13)
    rows_text(s, 90, 250, [('σ₃₃ = 0', INK), ('ε₃₃ = −0.000225', RED)])
    rows_text(s, 470, 250, [('ε₃₃ = 0', INK), ('σ₃₃ = 0.3 × 150 = 45 MPa', RED)])
    s.save('ca-plane-cases.svg', OUT)


def hole():
    k = lambda x: 0.5 * (2 + x ** -2 + 3 * x ** -4)             # Kirsch, across the plate, x = distance/radius
    close(k(1), 3, 1e-12); close(k(2), 1.22, 0.005); close(k(4), 1.04, 0.005)
    close(60 * (1 + 2), 180, 1e-9); close(60 * (1 + 2 * 10 / 2), 660, 1e-9); close(60 * (1 + 2 * 2 / 10), 84, 1e-9)
    s = Svg(760, 360, 'Stress beside a round hole in a wide plate pulled with 60 MPa. At the edge of the hole it is 180 MPa, '
                      'three times as much. One radius further out it is 73 MPa, and soon it is back to 60 MPa')
    p = Plot(s, 80, 30, 400, 270, 0, 5, 0, 200)
    s.rect(80, 30, 80, 270, '#e5e7eb')
    p.axes([0, 1, 2, 3, 4, 5], [0, 60, 120, 180], 'distance from the centre of the hole ÷ its radius', 'stress (MPa)')
    p.curve([(x, 60 * k(x)) for x in span(1, 5)], BLUE)
    p.curve([(0, 60), (5, 60)], GREY, dash='6 4')
    p.dot(1, 180, RED); p.dot(2, 60 * k(2), RED)
    close(60 * k(2), 73.1, 0.05)
    s.text(120, 170, 'hole', size=14)
    x, y = p.P(1, 180); s.text(x + 14, y + 18, '180 at the edge', size=13, color=RED, anchor='start')
    x, y = p.P(2, 73); s.text(x + 8, y - 10, '73', size=13, color=RED, anchor='start')
    rows_text(s, 510, 80, [('far away: 60 MPa', GREY), ('round hole: × 3 = 180', INK), ('slot across the pull', INK),
                           ('  (a = 10, b = 2): × 11 = 660', RED), ('slot along the pull', INK),
                           ('  (a = 2, b = 10): × 1.4 = 84', GREEN)])
    s.save('ca-hole.svg', OUT)


def energy():
    u = 0.5 * 100e6 * 0.0005
    close(u, 25000, 1e-6)
    s = Svg(760, 330, 'Stress against strain for steel up to 100 MPa and a strain of 0.0005. The shaded triangle under the line is '
                      'the stored energy: half × 100 MPa × 0.0005 = 25 000 joules in each cubic metre')
    p = Plot(s, 90, 30, 380, 240, 0, 0.6, 0, 120)
    poly(s, [p.P(0, 0), p.P(0.5, 0), p.P(0.5, 100)], BLUE, '#bfdbfe')
    p.axes([0, 0.1, 0.2, 0.3, 0.4, 0.5, 0.6], [0, 20, 40, 60, 80, 100, 120], 'strain (thousandths)', 'stress (MPa)')
    p.curve([(0, 0), (0.5, 100)], BLUE)
    p.dot(0.5, 100, RED)
    s.text(*p.P(0.34, 25), 'stored energy', size=14)
    rows_text(s, 500, 90, [('area = ½ × base × height', INK), ('= ½ × 0.0005 × 100 000 000', INK), ('= 25 000 J/m³', RED)])
    s.save('ca-energy.svg', OUT)


# ================= lesson 15 =================
def bent_beam():
    s = Svg(760, 330, 'A bent beam. The top fibres are stretched and the bottom fibres are squashed. The middle line, the neutral '
                      'axis, keeps its length. The stress grows in a straight line from 0 at the middle to its largest at the '
                      'two outside faces')
    cx, cy = 250, 560
    r0, r1, rm = 330, 420, 375
    arc = lambda r, a: (cx + r * math.sin(a), cy - r * math.cos(a))
    A = 0.48
    outer = [arc(r1, a) for a in span(-A, A)]
    inner = [arc(r0, a) for a in span(A, -A)]
    poly(s, outer + inner, INK, '#e0e7ff')
    mid = [arc(rm, a) for a in span(-A, A)]
    s.path('M ' + ' L '.join(f'{x:.1f} {y:.1f}' for x, y in mid), GREY, width=2, dash='7 4')
    s.path('M ' + ' L '.join(f'{x:.1f} {y:.1f}' for x, y in outer), RED, width=4)
    s.path('M ' + ' L '.join(f'{x:.1f} {y:.1f}' for x, y in inner), BLUE, width=4)
    s.text(250, 125, 'stretched', size=13, color=RED)
    s.text(250, 262, 'squashed', size=13, color=BLUE)
    s.text(250, 180, 'neutral axis: same length', size=12, color=GREY)
    x0, t, b = 610, 90, 250
    s.line(x0, t, x0, b, width=2)
    m = (t + b) / 2
    for i in range(-4, 5):
        if i:
            y = m - i * (b - t) / 8
            arrow(s, x0, y, x0 + 22 * i, y, RED if i > 0 else BLUE, 2, 7)
    s.path(f'M {x0 + 88} {t} L {x0 - 88} {b}', GREY, width=1.5)
    s.text(x0, 60, 'stress across the depth', size=14, weight='bold')
    s.text(x0 + 12, m + 5, '0', size=13, anchor='start')
    s.text(x0, 285, 'largest at the two faces', size=13)
    s.save('ca-bent-beam.svg', OUT)


def cantilever():
    b, h, L, P, E = 50.0, 100.0, 1000.0, 1000.0, 200000.0
    I = b * h ** 3 / 12
    close(I, 4166666.7, 0.1); close(P * L * 50 / I, 12, 1e-9); close(P * L ** 3 / (3 * E * I), 0.4, 1e-9)
    s = Svg(760, 330, 'A steel cantilever 1 m long, 50 mm wide and 100 mm deep, with 1 kN at the free end. The bending moment is '
                      'largest at the wall, 1000 N·m, and 0 at the tip. The stress at the wall is 12 MPa and the tip goes down '
                      'by 0.4 mm, drawn far too big')
    s.rect(60, 40, 16, 130, GREY)
    w = lambda x: 30 * (x ** 2 * (3 - x)) / 2
    xs = span(0, 1)
    top = [(76 + 400 * x, 80 + w(x)) for x in xs]
    bot = [(76 + 400 * x, 112 + w(x)) for x in reversed(xs)]
    poly(s, top + bot, BLUE, '#dbeafe')
    s.path('M 76 80 L 476 80 L 476 112 L 76 112', GREY, width=1.5, dash='5 4')
    arrow(s, 476, 58, 476, 106, RED, 3)
    s.text(490, 66, '1 kN', size=14, color=RED, anchor='start')
    s.text(490, 130, '0.4 mm down', size=13, color=BLUE, anchor='start')
    poly(s, [(76, 210), (476, 280), (76, 280)], ORANGE, '#fef3c7')
    s.text(90, 262, 'bending moment: 1000 N·m at the wall', size=13, anchor='start')
    s.text(476, 300, '0 at the tip', size=13)
    rows_text(s, 510, 190, [('I = 50 × 100³ / 12', INK), ('  = 4 166 667 mm⁴', INK), ('stress at the wall: 12 MPa', RED),
                            ('tip deflection: 0.4 mm', BLUE)])
    s.save('ca-cantilever.svg', OUT)


def plank():
    I1, I2 = 200 * 50 ** 3 / 12, 50 * 200 ** 3 / 12
    close(I2 / I1, 16, 1e-9)
    d = lambda I: 1000 * 2000 ** 3 / (48 * 10000 * I)
    close(d(I1), 8, 1e-6); close(d(I2), 0.5, 1e-6)
    s = Svg(760, 300, 'The same 200 mm by 50 mm plank laid flat and stood on edge, over a 2 m gap with 1 kN in the middle. Flat, it '
                      'sags 8 mm. On edge, it sags 0.5 mm, which is 16 times less, with the same wood')
    s.rect(110, 150, 160, 40, '#fde68a', stroke=INK, width=2)
    s.rect(500, 40, 40, 160, '#fde68a', stroke=INK, width=2)
    s.text(190, 140, '200 mm', size=13); s.text(280, 175, '50 mm', size=13, anchor='start')
    s.text(550, 125, '200 mm', size=13, anchor='start'); s.text(520, 30, '50 mm', size=13)
    s.text(190, 225, 'flat: sags 8 mm', size=15, color=RED, weight='bold')
    s.text(520, 225, 'on edge: sags 0.5 mm', size=15, color=GREEN, weight='bold')
    s.text(355, 275, '4 times deeper but 4 times narrower: 4³ ÷ 4 = 16 times stiffer', size=14)
    s.save('ca-plank.svg', OUT)


def strut():
    d, E, sy = 20.0, 200000.0, 250.0
    I, A = math.pi * d ** 4 / 64, math.pi * d * d / 4
    P = lambda L: math.pi ** 2 * E * I / L ** 2 / 1000
    close(I, 7854, 0.1); close(P(1000), 15.5, 0.05); close(sy * A / 1000, 78.5, 0.05)
    close(P(1000) * 1000 / A, 49.3, 0.05); close(P(500), 62.0, 0.05)
    Lc = math.sqrt(math.pi ** 2 * E * I / (sy * A))
    close(Lc, 444, 1)
    s = Svg(760, 360, 'The load a 20 mm steel rod can carry in compression against its length. Short rods, under 0.44 m, squash at '
                      '78.5 kN. Longer ones buckle first: at 1 m the limit is 15.5 kN')
    p = Plot(s, 80, 30, 400, 270, 0, 2, 0, 100)
    p.axes([0, 0.5, 1, 1.5, 2], [0, 20, 40, 60, 80, 100], 'length of the rod (m)', 'load (kN)')
    p.curve([(L / 1000, P(L)) for L in span(396, 2000)], BLUE)
    p.curve([(0, 78.5), (2, 78.5)], ORANGE, dash='6 4')
    p.dot(1, P(1000), RED)
    x, y = p.P(1, P(1000)); s.text(x + 8, y - 10, '15.5 kN at 1 m', size=13, color=RED, anchor='start')
    rows_text(s, 510, 80, [('buckling limit, 1/L²', BLUE), ('squashing: 78.5 kN', ORANGE), ('they cross at 0.44 m', INK)])
    s.path('M 560 200 Q 610 250 560 300', BLUE, width=6)
    arrow(s, 560, 170, 560, 196, RED, 3); arrow(s, 560, 330, 560, 304, RED, 3)
    s.text(620, 255, 'it bows sideways', size=13, anchor='start')
    s.save('ca-strut.svg', OUT)


def slit_tube():
    r, t, G, T, L = 25.0, 2.0, 77000.0, 10000.0, 1000.0
    Jc, Jo = 2 * math.pi * r ** 3 * t, 2 * math.pi * r * t ** 3 / 3
    close(Jc, 196350, 1); close(Jo, 418.9, 0.05); close(Jc / Jo, 468.75, 1e-6)
    close(math.degrees(T * L / G / Jc), 0.038, 0.0005); close(math.degrees(T * L / G / Jo), 17.8, 0.05)
    s = Svg(760, 300, 'A steel tube, 25 mm in radius with a wall of 2 mm, and the same tube slit along its length. Under a twist of '
                      '10 N·m each metre of the whole tube turns by 0.038°, and each metre of the slit tube by 17.8°, '
                      'about 469 times more')
    for cx, slit, lab, col in ((200, False, 'whole: turns 0.038°', GREEN), (540, True, 'slit: turns 17.8°', RED)):
        R = 75
        if slit:
            a = math.radians(5)
            s.path(f'M {cx + R * math.cos(a):.1f} {130 + R * math.sin(a):.1f} A {R} {R} 0 1 1 {cx + R * math.cos(a):.1f} {130 - R * math.sin(a):.1f}', INK, width=10)
            s.text(cx + R + 16, 135, 'slit', size=13, color=RED, anchor='start')
        else:
            s.path(f'M {cx + R} 130 A {R} {R} 0 1 1 {cx - R} 130 A {R} {R} 0 1 1 {cx + R} 130', INK, width=10)
        s.text(cx, 245, lab, size=15, color=col, weight='bold')
    s.text(200, 135, 'r = 25, t = 2 mm', size=13)
    s.text(370, 280, '3(r/t)² = 3 × 12.5² = 469 times easier to twist', size=14)
    s.save('ca-slit-tube.svg', OUT)


def vessel():
    p_, r, t = 2.0, 500.0, 10.0
    close(p_ * r / t, 100, 1e-9); close(p_ * r / (2 * t), 50, 1e-9)
    s = Svg(760, 300, 'A gas cylinder 500 mm in radius with a 10 mm wall, holding 2 MPa. A small square of the wall is pulled round '
                      'the cylinder with 100 MPa and along it with only 50 MPa, so it splits along its length')
    s.rect(110, 70, 320, 140, '#dbeafe')
    s.path('M 110 70 L 430 70 A 70 70 0 0 1 430 210 L 110 210 A 70 70 0 0 1 110 70 Z', BLUE, width=3, fill='#dbeafe')
    s.rect(245, 115, 50, 50, '#ffffff', stroke=INK, width=2)
    arrow(s, 270, 113, 270, 78, RED, 3); arrow(s, 270, 167, 270, 202, RED, 3)
    arrow(s, 297, 140, 325, 140, ORANGE, 3); arrow(s, 243, 140, 215, 140, ORANGE, 3)
    s.text(270, 245, 'pressure inside: 2 MPa', size=13)
    rows_text(s, 540, 90, [('r = 500 mm, t = 10 mm', INK), ('hoop: 2 × 500 / 10 = 100', RED), ('axial: half of it = 50', ORANGE),
                           ('stresses in MPa', GREY)])
    s.save('ca-vessel.svg', OUT)


# ================= lesson 16 =================
def spurious():
    f = lambda d: (math.cos(math.radians(d)) - 1) * 100
    close(f(10), -1.519, 0.0005); close(f(3), -0.137, 0.0005); close((math.cos(0.3) - 1) * 100, -4.466, 0.001)
    s = Svg(760, 360, 'The false strain that small-strain theory reports when a body only turns. At 3° it is −0.14 %, at 10° it is '
                      '−1.52 % and at 20° about −6 %. Steel yields at about 0.2 %. The true strain is 0 all along')
    p = Plot(s, 80, 30, 400, 270, 0, 20, -7, 1)
    p.axes([0, 5, 10, 15, 20], [-6, -4, -2, 0], 'rotation (degrees)', 'reported strain (%)')
    p.curve([(d, f(d)) for d in span(0, 20)], RED)
    p.curve([(0, 0), (20, 0)], GREEN)
    p.curve([(0, -0.2), (20, -0.2)], GREY, width=1.5, dash='4 3')
    p.dot(10, f(10), RED)
    x, y = p.P(10, f(10)); s.text(x - 8, y + 20, '−1.52 % at 10°', size=13, color=RED, anchor='end')
    rows_text(s, 510, 90, [('Green–Lagrange: 0, correct', GREEN), ('small strain: cos θ − 1', RED), ('steel yields here, 0.2 %', GREY)])
    s.save('ca-spurious.svg', OUT)


def rubber():
    C1 = 0.2
    P = lambda l: 2 * C1 * (l - l ** -2)
    close(P(2), 0.7, 1e-9); close(P(2) * 2, 1.4, 1e-9); close(P(1.1), 0.109, 0.0005)
    close((P(1.0001) - P(0.9999)) / 0.0002, 1.2, 1e-4)          # E = 6 C1
    s = Svg(760, 360, 'Pulling force per original area for a neo-Hookean rubber with C₁ = 0.2 MPa. At small stretch it follows the '
                      'straight line of Hooke’s law. At twice the length it is 0.70 MPa, while Hooke’s law says 1.20 MPa')
    p = Plot(s, 80, 30, 400, 270, 1, 3, 0, 2.5)
    p.axes([1, 1.5, 2, 2.5, 3], [0, 0.5, 1, 1.5, 2, 2.5], 'stretch λ = new length ÷ old length', 'stress P (MPa)')
    p.curve([(l, P(l)) for l in span(1, 3)], BLUE)
    p.curve([(1, 0), (3, 2.4)], GREY, dash='6 4')
    p.dot(2, 0.7, RED); p.dot(2, 1.2, GREY)
    x, y = p.P(2, 0.7); s.text(x + 6, y + 20, '0.70', size=13, color=RED, anchor='start')
    x, y = p.P(2, 1.2); s.text(x - 8, y - 8, '1.20', size=13, color=GREY, anchor='end')
    rows_text(s, 510, 90, [('neo-Hookean: 2C₁(λ − 1/λ²)', BLUE), ('Hooke: E(λ − 1), E = 1.2 MPa', GREY),
                           ('at λ = 1.1: 0.109 and 0.120', INK), ('at λ = 2: 0.70 and 1.20', RED)])
    s.save('ca-rubber.svg', OUT)


def jaumann():
    # integrate the Jaumann rate law for simple shear: s' = 2G D + W s − s W
    G, n = 1.0, 40000
    s11 = s12 = 0.0
    dg, out = 8.0 / n, {}
    for i in range(n):
        a11, a12 = s12, G - s11
        m11, m12 = s11 + a11 * dg / 2, s12 + a12 * dg / 2
        s11, s12 = s11 + m12 * dg, s12 + (G - m11) * dg
        g = (i + 1) * dg
        close(s12, math.sin(g), 1e-3); close(s11, 1 - math.cos(g), 1e-3)
    close(math.sin(0.5), 0.479, 0.0005); close(math.sin(4), -0.757, 0.0005)
    s = Svg(760, 360, 'Shear stress in a block sheared further and further, divided by G. With the Jaumann rate it follows sin γ: up '
                      'to 1, back to 0 at γ = 3.14, then negative. With the Truesdell rate it is a straight line. '
                      'They agree only for small shear')
    p = Plot(s, 80, 30, 400, 270, 0, 8, -2, 4)
    p.axes([0, 2, 4, 6, 8], [-2, -1, 0, 1, 2, 3, 4], 'shear γ', 'shear stress ÷ G')
    p.curve([(g, math.sin(g)) for g in span(0, 8, 120)], RED)
    p.curve([(0, 0), (4, 4)], GREEN)
    p.curve([(0, 0), (8, 0)], GREY, width=1.2)
    p.dot(4, math.sin(4), RED)
    x, y = p.P(4, math.sin(4)); s.text(x - 10, y + 18, '−0.757 at γ = 4', size=13, color=RED, anchor='end')
    rows_text(s, 510, 90, [('Jaumann: sin γ', RED), ('Truesdell: γ', GREEN), ('at γ = 0.5: 0.479 and 0.5', INK),
                           ('pushing further cannot', GREY), ('reverse the stress', GREY)])
    s.save('ca-jaumann.svg', OUT)


def newton():
    f, k = (lambda u: u + u ** 3), (lambda u: 1 + 3 * u * u)
    us = [1.0]
    for _ in range(4):
        us.append(us[-1] + (10 - f(us[-1])) / k(us[-1]))
    for got, want in zip(us, (1, 3, 2.286, 2.032, 2.001)):
        close(got, want, 0.0006)
    close(f(us[2]), 14.227, 0.001); close(k(us[2]), 16.673, 0.001); close(f(us[3]), 10.42, 0.01); close(k(us[3]), 13.39, 0.01)
    s = Svg(760, 380, 'Newton’s method on a stiffening spring with force u + u³ and a load of 10. From u = 1 the slope there leads to '
                      'u = 3, then the slope at 3 leads back to 2.286, then 2.032, then 2.001. The answer is u = 2')
    p = Plot(s, 80, 30, 400, 290, 0, 3.4, 0, 35)
    p.axes([0, 1, 2, 3], [0, 10, 20, 30], 'displacement u', 'force')
    p.curve([(u, f(u)) for u in span(0, 3.2)], BLUE)
    p.curve([(0, 10), (3.4, 10)], GREY, dash='6 4')
    for a, b in zip(us[:3], us[1:4]):
        p.curve([(a, f(a)), (b, 10)], ORANGE, width=2)
        p.curve([(b, 10), (b, f(b))], ORANGE, width=1.2, dash='3 3')
    for i, u in enumerate(us[:3]):
        p.dot(u, f(u), RED)
        x, y = p.P(u, f(u)); s.text(x - 9, y - 6, str(i + 1), size=13, color=RED, anchor='end', weight='bold')
    p.dot(2, 10, GREEN)
    rows_text(s, 510, 80, [('force in the spring: u + u³', BLUE), ('load: 10', GREY), ('slope at each guess', ORANGE),
                           ('1 → 3 → 2.286 → 2.032 → 2.001', RED), ('answer: u = 2', GREEN)])
    s.save('ca-newton.svg', OUT)


def ruler():
    s = Svg(760, 280, 'Two shapes that small-change rules get wrong. Left, a rubber band stretched to twice its length, a big stretch. '
                      'Right, a thin ruler bent far over: every bit of it is hardly stretched, but its end has turned a long way')
    s.rect(60, 90, 110, 20, '#fde68a', stroke=INK)
    s.rect(60, 150, 220, 14, '#fde68a', stroke=INK)
    s.text(115, 80, 'before', size=13); s.text(170, 190, 'twice as long', size=13)
    s.text(170, 240, 'big stretch', size=15, weight='bold')
    s.rect(420, 110, 12, 70, GREY)
    s.path('M 432 145 L 640 145', GREY, width=3, dash='6 4')
    R = 208 / 1.0
    s.path('M ' + ' L '.join(f'{432 + R * math.sin(a):.1f} {145 - R * (1 - math.cos(a)):.1f}' for a in span(0, 1.0)), BLUE, width=6)
    s.text(622, 75, 'end turned by 57°', size=13, color=RED, anchor='start')
    close(math.degrees(1.0), 57.3, 0.05)
    s.text(560, 240, 'big turn, tiny stretch', size=15, weight='bold')
    s.save('ca-ruler.svg', OUT)


# ================= lesson 17 =================
def pack():
    s = Svg(760, 280, 'A pack of cards pushed from the top. Each card slides a little over the one below, and the bottom card stays on '
                      'the table. Layers of a fluid slide over each other the same way, and rubbing between layers is viscosity')
    for i in range(9):
        s.rect(200 + 16 * i, 200 - 14 * i, 230, 12, '#dbeafe', stroke=BLUE)
    s.line(140, 214, 660, 214, width=3)
    arrow(s, 565, 94, 650, 94, RED, 3)
    s.text(610, 80, 'push', size=14, color=RED)
    s.text(180, 206, 'stays still', size=13, anchor='end')
    s.text(180, 98, 'moves fastest', size=13, anchor='end')
    s.text(400, 255, 'the harder the layers rub, the thicker the fluid', size=14, weight='bold')
    s.save('ca-pack.svg', OUT)


def reynolds():
    w, h = 1000 * 0.5 * 0.02 / 0.001, 1400 * 0.5 * 0.02 / 10
    close(w, 10000, 1e-6); close(h, 1.4, 1e-9)
    s = Svg(760, 270, 'Reynolds numbers on a scale where each step is ten times bigger. Honey in a pipe is at 1.4, the change to '
                      'turbulence in a pipe is at 2300, water in the same pipe is at 10 000, a car at 10⁷ and an airliner at 10⁸')
    X = lambda re: 170 + 48 * math.log10(re)
    s.line(X(1e-2) - 20, 140, X(1e9) + 20, 140, width=2)
    sup = str.maketrans('-0123456789', '⁻⁰¹²³⁴⁵⁶⁷⁸⁹')
    for e in range(-2, 10):
        s.line(X(10 ** e), 135, X(10 ** e), 145)
        s.text(X(10 ** e), 164, '10' + str(e).translate(sup), size=12, color=GREY)
    for re, lab, col, y in ((h, 'honey: 1.4', ORANGE, 90), (2300, 'change-over: 2300', RED, 60), (w, 'water: 10 000', BLUE, 100),
                            (1e7, 'car', GREEN, 90), (1e8, 'airliner', GREEN, 60)):
        s.line(X(re), y + 6, X(re), 134, color=col, width=1.5)
        s.circle(X(re), 140, 5, col)
        s.text(X(re) - (6 if re == w else 0), y, lab, size=13, color=col, anchor='start' if re == w else 'middle')
    s.text(X(1), 205, 'smooth, layers slide', size=14, weight='bold')
    s.text(X(1e6), 205, 'turbulent, eddies everywhere', size=14, weight='bold')
    s.text(380, 245, 'Reynolds number', size=13)
    s.save('ca-reynolds.svg', OUT)


def boundary_layer():
    Re = 1.2 * 10 * 1 / 1.8e-5
    close(Re, 6.67e5, 1e3); close(5 / math.sqrt(Re) * 1000, 6.12, 0.01)
    s = Svg(760, 320, 'Air at 10 m/s over a flat plate. At the plate the air does not move. The speed climbs to 10 m/s inside a thin '
                      'layer that gets thicker along the plate and is only 6 mm thick after 1 m. The height is drawn far too big')
    base = 250
    s.rect(120, base, 520, 14, GREY)
    s.path('M ' + ' L '.join(f'{120 + 520 * x:.1f} {base - 110 * math.sqrt(x):.1f}' for x in span(0, 1)), BLUE, width=2.5, dash='7 4')
    for x in (0.2, 0.55, 0.9):
        px, d = 120 + 520 * x, 110 * math.sqrt(x)
        s.line(px, base, px, base - d - 34, color=INK, width=1)
        for i in range(1, 7):
            hh = d * i / 5
            eta = min(i / 5, 1)
            arrow(s, px, base - hh, px + 60 * (2 * eta - eta ** 2), base - hh, ORANGE, 1.8, 6)
    for y in (70, 100):
        arrow(s, 40, y, 105, y, ORANGE, 2)
    s.text(72, 55, '10 m/s', size=13, color=ORANGE)
    s.text(380, 100, 'outside the layer: viscosity hardly matters', size=13)
    s.text(664, 135, '6 mm', size=13, color=BLUE, anchor='start')
    s.text(664, 152, 'after 1 m', size=13, color=BLUE, anchor='start')
    s.text(380, 290, 'at the plate the speed is 0', size=13, color=RED)
    s.save('ca-boundary-layer.svg', OUT)


def pipe_flow():
    q = lambda R: math.pi * R ** 4 * 1000 / (8 * 0.001 * 1)
    close(q(1e-3) * 1e6, 0.393, 0.0005); close(q(5e-4) * 1e6, 0.0245, 0.0001); close(q(1e-3) / q(5e-4), 16, 1e-9)
    V = q(1e-3) / (math.pi * 1e-6)
    close(V, 0.125, 1e-9); close(1000 * V * 0.002 / 0.001, 250, 1e-6)
    s = Svg(760, 330, 'Speed across two pipes under the same pressure. Both profiles are parabolas, fastest in the middle and 0 at the '
                      'wall. The pipe with half the radius has a quarter of the top speed and a quarter of the area, so it '
                      'carries 16 times less')
    for x0, R, k, lab, col in ((110, 100, 1.0, 'R = 1 mm: 0.393 mL each second', BLUE), (460, 50, 0.25, 'R = 0.5 mm: 0.0245 mL each second', RED)):
        cy = 145
        s.rect(x0 - 40, cy - R - 10, 250, 10, GREY); s.rect(x0 - 40, cy + R, 250, 10, GREY)
        for i in range(-4, 5):
            y = cy + R * i / 5
            v = 160 * k * (1 - (i / 5) ** 2)
            arrow(s, x0, y, x0 + v, y, ORANGE, 2, 7)
        s.path('M ' + ' L '.join(f'{x0 + 160 * k * (1 - u * u):.1f} {cy + R * u:.1f}' for u in span(-1, 1)), col, width=2)
        s.text(x0 + 85, 285, lab, size=13, color=col, weight='bold')
    s.text(380, 315, 'half the radius: ½ × ½ × ½ × ½ = 1/16 of the flow', size=14)
    s.save('ca-pipe-flow.svg', OUT)


def droplet():
    R, mu = 1e-5, 1.8e-5
    V = 2 * 1000 * 9.81 * R * R / (9 * mu)
    close(V * 1000, 12.1, 0.02); close(1.2 * V * 2 * R / mu, 0.016, 0.0005)
    close(6 * math.pi * mu * R * V, 4 / 3 * math.pi * R ** 3 * 1000 * 9.81, 1e-16)
    s = Svg(760, 330, 'Falling speed of a water droplet in air against its radius. It grows with the square of the radius: 3 mm/s for 5 '
                      'micrometres, 12 mm/s for 10 and 48 mm/s for 20. Beside it, a droplet with its weight down and an equal '
                      'drag up')
    v = lambda r: V * 1000 * (r / 10) ** 2
    p = Plot(s, 80, 30, 380, 240, 0, 22, 0, 60)
    p.axes([0, 5, 10, 15, 20], [0, 20, 40, 60], 'radius (millionths of a metre)', 'falling speed (mm/s)')
    p.curve([(r, v(r)) for r in span(0, 22)], BLUE)
    for r in (5, 10, 20):
        p.dot(r, v(r), RED)
        x, y = p.P(r, v(r)); s.text(x - 8, y - 9, f'{v(r):.0f}', size=13, color=RED, anchor='end')
    s.circle(610, 150, 32, '#bfdbfe', BLUE)
    arrow(s, 610, 184, 610, 245, RED, 3); arrow(s, 610, 116, 610, 55, GREEN, 3)
    s.text(625, 235, 'weight', size=13, color=RED, anchor='start'); s.text(625, 75, 'drag 6πμRV', size=13, color=GREEN, anchor='start')
    s.text(610, 285, 'equal, so the speed is steady', size=13)
    s.save('ca-droplet.svg', OUT)


# ================= lesson 18 =================
def vm(a, b, c):
    return math.sqrt(((a - b) ** 2 + (b - c) ** 2 + (c - a) ** 2) / 2)


def clip():
    s = Svg(760, 270, 'A paper clip in three states. Bent a little, it springs back. Bent a lot, it stays bent: that is yield. Bent back and '
                      'forth many times, it snaps: that is fatigue')
    for x, a, lab, sub, col in ((130, 0.0, 'bent a little', 'springs back', GREEN), (380, 0.9, 'bent a lot', 'stays bent: yield', ORANGE),
                                (630, 0.0, 'bent many times', 'snaps: fatigue', RED)):
        s.line(x - 80, 130, x, 130, color=INK, width=5)
        if lab == 'bent many times':
            s.line(x + 14, 124, x + 90, 112, color=INK, width=5)
            s.text(x + 6, 100, '✕', size=16, color=RED)
        else:
            s.line(x, 130, x + 80 * math.cos(a), 130 - 80 * math.sin(a), color=INK, width=5)
            if a == 0:
                s.path(f'M {x} 130 L {x + 78} 108', GREY, width=2.5, dash='6 4')
        s.text(x, 185, lab, size=14, weight='bold'); s.text(x, 207, sub, size=14, color=col)
    s.save('ca-clip.svg', OUT)


def yield_surface():
    a, c, sy = 200.0, -100.0, 280.0
    close(vm(a, 0, c), 264.6, 0.05); close(sy / vm(a, 0, c), 1.06, 0.005); close((a - c) / sy, 1.071, 0.001)
    s = Svg(760, 440, 'Yield limits for a steel with σ_y = 280 MPa and the third stress 0. Von Mises is the blue ellipse and Tresca is the '
                      'orange six-sided shape inside it. The point (200, −100) lies between the two: von Mises says safe, '
                      'Tresca says it yields')
    p = Plot(s, 80, 30, 360, 360, -360, 360, -360, 360)
    p.axes([-280, 0, 280], [-280, 0, 280], 'first stress (MPa)', 'second stress (MPa)', lambda v: str(v).replace('-', '−'), lambda v: str(v).replace('-', '−'))
    pts = []
    for t in span(0, 2 * math.pi, 160):
        u, w = math.cos(t), math.sin(t)
        k = sy / vm(u, w, 0)
        pts.append((k * u, k * w))
    hexa = [(sy, 0), (sy, sy), (0, sy), (-sy, 0), (-sy, -sy), (0, -sy), (sy, 0)]
    p.curve([(-360, 0), (360, 0)], GREY, width=1); p.curve([(0, -360), (0, 360)], GREY, width=1)
    p.curve(pts, BLUE); p.curve(hexa, ORANGE)
    p.dot(a, c, RED, r=6)
    x, y = p.P(a, c); s.text(x + 10, y + 16, '(200, −100)', size=13, color=RED, anchor='start')
    rows_text(s, 480, 100, [('von Mises', BLUE), ('Tresca', ORANGE), ('von Mises stress: 264.6 MPa', INK), ('  less than 280: safe', GREEN),
                            ('Tresca: 200 − (−100) = 300', INK), ('  more than 280: yields', RED)])
    s.save('ca-yield-surface.svg', OUT)


def sn_curve():
    st = lambda N: max(450 * (N / 1e3) ** (math.log10(250 / 450) / 3), 250)
    al = lambda N: 300 * (N / 1e3) ** (math.log10(100 / 300) / 5)
    close(st(1e3), 450, 1e-6); close(st(1e6), 250, 1e-6); close(al(1e8), 100, 1e-6)
    s = Svg(760, 360, 'Stress against number of cycles to failure, example curves. The steel line falls from 450 MPa at a thousand cycles to '
                      '250 MPa at a million, then stays level: that is the endurance limit. The aluminium line keeps falling')
    p = Plot(s, 80, 30, 400, 270, 3, 8, 0, 500)
    sup = {3: '10³', 4: '10⁴', 5: '10⁵', 6: '10⁶', 7: '10⁷', 8: '10⁸'}
    p.axes([3, 4, 5, 6, 7, 8], [0, 100, 200, 300, 400, 500], 'cycles until it breaks', 'stress swing (MPa)', xfmt=lambda e: sup[e])
    p.curve([(e, st(10 ** e)) for e in span(3, 8, 100)], BLUE)
    p.curve([(e, al(10 ** e)) for e in span(3, 8, 100)], ORANGE)
    rows_text(s, 510, 90, [('steel: levels off at 250', BLUE), ('aluminium: never levels off', ORANGE), ('below the level part, steel', GREY),
                           ('can last for ever', GREY)])
    s.save('ca-sn-curve.svg', OUT)


def miner():
    a, b = 10000 / 100000, 300000 / 1000000
    close(a + b, 0.4, 1e-12); close(1 / (a + b), 2.5, 1e-12)
    s = Svg(760, 230, 'Fatigue life used up by a crane, as a bar that is full at 1. Each year heavy lifts use 0.1 and light lifts use 0.3, '
                      'so 0.4 a year. The bar is full after 2.5 years')
    x0, w, y = 70, 600, 80
    x = x0
    for i in range(3):
        for v, col in ((a, RED), (b, BLUE)):
            v = min(v, 1 - (x - x0) / w)
            if v > 1e-9:
                s.rect(x, y, v * w, 44, col, opacity=0.6, stroke='#ffffff')
                x += v * w
    for i, t in ((1, 'year 1'), (2, 'year 2')):
        s.line(x0 + 0.4 * i * w, y - 12, x0 + 0.4 * i * w, y + 56, color=INK, width=1.5)
        s.text(x0 + (0.4 * i - 0.2) * w, y - 14, t, size=13)
    s.text(x0 + 0.9 * w, y - 14, 'half of year 3', size=13)
    s.rect(x0, y, w, 44, 'none', stroke=INK, width=2)
    s.text(x0, y + 66, '0', size=13); s.text(x0 + w, y + 66, '1: breaks', size=13, color=RED)
    s.text(260, 190, 'heavy lifts: 0.1 a year', size=14, color=RED); s.text(500, 190, 'light lifts: 0.3 a year', size=14, color=BLUE)
    s.save('ca-miner.svg', OUT)


def crack():
    ac = lambda K, sig: (K / sig) ** 2 / math.pi * 1000
    close(ac(50, 200), 19.9, 0.05); close(ac(25, 200), 4.97, 0.005)
    s = Svg(760, 360, 'Stress that breaks a plate against crack size a. For a steel with toughness 50 the limit at 200 MPa is a crack of a = '
                      '19.9 mm. For a stronger steel with toughness 25 it is 5.0 mm, four times smaller')
    f = lambda K, a: K / math.sqrt(math.pi * a / 1000)
    p = Plot(s, 80, 30, 400, 270, 0, 40, 0, 600)
    p.axes([0, 10, 20, 30, 40], [0, 200, 400, 600], 'crack size a (mm)', 'stress that breaks it (MPa)')
    p.curve([(a, f(50, a)) for a in span(2.3, 40, 100)], BLUE)
    p.curve([(a, f(25, a)) for a in span(0.6, 40, 200)], ORANGE)
    p.curve([(0, 200), (40, 200)], GREY, dash='6 4')
    for K, col in ((50, BLUE), (25, ORANGE)):
        p.dot(ac(K, 200), 200, RED)
    x, y = p.P(19.9, 200); s.text(x + 8, y - 10, '19.9 mm', size=13, color=RED, anchor='start')
    x, y = p.P(4.97, 200); s.text(x + 8, y - 10, '5.0 mm', size=13, color=RED, anchor='start')
    rows_text(s, 510, 90, [('tough steel, 50 MPa√m', BLUE), ('stronger steel, 25 MPa√m', ORANGE), ('working stress: 200 MPa', GREY),
                           ('half the toughness,', INK), ('a quarter of the crack', INK)])
    s.save('ca-crack.svg', OUT)


# ================= lesson 19 =================
def polygons():
    s = Svg(760, 300, 'A circle covered by straight pieces. Six pieces give 3.000 for pi, twelve give 3.106 and twenty-four give 3.133. More, smaller '
                      'pieces get closer to the true 3.142')
    for cx, n, want in ((140, 6, 3.0), (380, 12, 3.106), (620, 24, 3.133)):
        v = n * math.sin(math.pi / n)
        close(v, want, 0.0005)
        s.circle(cx, 125, 85, '#fef3c7', ORANGE)
        poly(s, [(cx + 85 * math.sin(2 * math.pi * i / n), 125 - 85 * math.cos(2 * math.pi * i / n)) for i in range(n)], BLUE, '#dbeafe')
        s.text(cx, 130, f'{n} pieces', size=14)
        s.text(cx, 240, f'{v:.3f}', size=16, weight='bold')
    s.text(380, 280, 'true value: 3.142', size=14, color=RED)
    s.save('ca-polygons.svg', OUT)


def two_bars():
    k1, k2, F = 200000 * 100 / 500, 200000 * 50 / 500, 8000.0
    assert k1 == 40000 and k2 == 20000
    u1 = F / k1; u2 = u1 + F / k2
    close((k1 + k2) * u1 - k2 * u2, 0, 1e-6); close(-k2 * u1 + k2 * u2, F, 1e-6)
    close(u1, 0.2, 1e-12); close(u2, 0.6, 1e-12); close(F / 100, 80, 1e-9); close(F / 50, 160, 1e-9)
    s = Svg(760, 300, 'A stepped steel rod as two finite elements. Node 0 is fixed. Element 1, 100 mm² in area, has stiffness 40 000 N/mm and element 2, '
                      '50 mm², has 20 000 N/mm. A pull of 8 kN moves node 1 by 0.2 mm and node 2 by 0.6 mm')
    s.rect(60, 50, 14, 110, GREY)
    s.rect(74, 75, 240, 60, '#dbeafe', stroke=BLUE, width=2); s.rect(314, 90, 240, 30, '#fde68a', stroke=ORANGE, width=2)
    s.text(194, 110, 'element 1: 40 000 N/mm', size=13); s.text(434, 110, 'element 2: 20 000 N/mm', size=13)
    arrow(s, 556, 105, 630, 105, RED, 3); s.text(640, 110, '8000 N', size=14, color=RED, anchor='start')
    for x, lab, u in ((74, 'node 0', 'u₀ = 0'), (314, 'node 1', 'u₁ = 0.2 mm'), (554, 'node 2', 'u₂ = 0.6 mm')):
        s.circle(x, 105, 6, INK)
        s.text(x, 175, lab, size=13, weight='bold'); s.text(x, 195, u, size=13, color=GREEN)
    s.text(194, 235, 'stress 80 MPa', size=14, color=BLUE); s.text(434, 235, 'stress 160 MPa', size=14, color=ORANGE)
    s.save('ca-two-bars.svg', OUT)


def convergence():
    # rod under its own weight, linear elements: nodes are exact, stress in an element is its mid-value
    def errs(n):
        ex_u = lambda x: x - x * x / 2
        us = [ex_u(i / n) for i in range(n + 1)]
        stress = (us[1] - us[0]) * n
        worst = max(abs(ex_u((i + f / 20) / n) - (us[i] + (us[i + 1] - us[i]) * f / 20)) for i in range(n) for f in range(21))
        return (1 - stress) * 100, worst / 0.5 * 100
    want = {1: (50, 25), 2: (25, 6.25), 4: (12.5, 1.5625), 8: (6.25, 0.390625)}
    for n, (a, b) in want.items():
        close(errs(n)[0], a, 1e-9); close(errs(n)[1], b, 1e-9)
    s = Svg(760, 360, 'Error of the finite element answer for a hanging rod with 1, 2, 4 and 8 elements. The error in the largest stress is 50, 25, 12.5 '
                      'and 6.25 %. The error in displacement is 25, 6.25, 1.56 and 0.39 %, so it falls much faster')
    base, k = 280, 4.4
    s.line(70, base, 500, base, color=GREY, width=1.5)
    for i, n in enumerate((1, 2, 4, 8)):
        x = 90 + 105 * i
        for j, (v, col) in enumerate(zip(want[n], (RED, BLUE))):
            s.rect(x + 40 * j, base - k * v, 36, k * v, col)
            s.text(x + 40 * j + 18, base - k * v - 7, f'{v:.2f}'.rstrip('0').rstrip('.'), size=12)
        s.text(x + 38, base + 20, f'{n}', size=14)
    s.text(285, base + 45, 'number of elements', size=13)
    rows_text(s, 530, 90, [('error in %, hanging rod', INK), ('largest stress: halves', RED), ('displacement: a quarter', BLUE), ('each time you double', GREY),
                           ('the elements', GREY)])
    s.save('ca-convergence.svg', OUT)


def time_step():
    big, small = 5e-3 / 5000, 0.5e-3 / 5000
    close(big, 1e-6, 1e-15); close(small, 1e-7, 1e-15); close(0.01 / big, 10000, 1e-6); close(0.01 / small, 100000, 1e-5)
    s = Svg(760, 270, 'Two meshes of the same strip of steel. All elements 5 mm wide: a time step of 1 microsecond and 10 000 steps for a crash of 10 ms. '
                      'With a single element 0.5 mm wide: 0.1 microseconds and 100 000 steps')
    for y, widths, lab, col in ((50, [50] * 8, '1 µs a step, 10 000 steps', GREEN), (150, [50] * 4 + [5, 45] + [50] * 3, '0.1 µs a step, 100 000 steps', RED)):
        x = 50
        assert sum(widths) == 400
        for w in widths:
            s.rect(x, y, w, 50, '#fca5a5' if w == 5 else '#dbeafe', stroke=INK)
            x += w
        s.text(470, y + 31, lab, size=14, color=col, anchor='start', weight='bold')
    s.text(75, 40, '5 mm', size=12)
    s.text(252, 222, 'one element of 0.5 mm', size=13, color=RED)
    s.text(380, 256, 'the smallest element sets the step for all of them', size=14)
    s.save('ca-time-step.svg', OUT)


ALL = (same_push, objectivity, power_law, unload, hardening, maxwell, twice_the_pull, rod, held_plate, plane_cases, hole, energy,
       bent_beam, cantilever, plank, strut, slit_tube, vessel, ruler, spurious, rubber, jaumann, newton, pack, reynolds, boundary_layer,
       pipe_flow, droplet, clip, yield_surface, sn_curve, miner, crack, polygons, two_bars, convergence, time_step)

if __name__ == '__main__':
    for f in ALL:
        f()
    print('continuum applied (13-19): all numbers asserted, pictures drawn')
