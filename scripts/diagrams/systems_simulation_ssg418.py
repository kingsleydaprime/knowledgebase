"""Draw the pictures for the optional SSG 418 lessons 05a and 06a, and check every number in them.

    python3 scripts/diagrams/systems_simulation_ssg418.py      # run from the vault root

05a (second-order circuits and the pendulum on a moving support) and 06a (system dynamics:
stocks, flows and causal loops). Every worked-example and quiz figure is asserted here before
anything is drawn; the circuit and pendulum responses are simulated with a small-step
Runge-Kutta loop, which is exactly what the lessons say a simulation does.
It also checks the figures in the SSG 418 sections of systems-simulation/ssg-517-question-bank.md.
No libraries needed. Output: systems-simulation/images/ss-05a-*.svg and ss-06a-*.svg.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from svgkit import INK, PIX, TRUE, ACCENT, Svg  # noqa: E402
from systems_simulation import Plot  # noqa: E402

OUT = os.path.join('systems-simulation', 'images')
ORANGE = '#f59e0b'
GREY = '#9ca3af'


def close(a, b, tol=1e-6):
    return abs(a - b) <= tol


def rk4(f, x, t_end, h=1e-4, every=50):
    """Integrate dx/dt = f(x) from x at t = 0; return [(t, x)] every `every` steps."""
    out, t, n = [(0.0, x)], 0.0, 0
    while t < t_end - 1e-12:
        k1 = f(x)
        k2 = f([a + h / 2 * b for a, b in zip(x, k1)])
        k3 = f([a + h / 2 * b for a, b in zip(x, k2)])
        k4 = f([a + h * b for a, b in zip(x, k3)])
        x = [a + h / 6 * (b + 2 * c + 2 * d + e) for a, b, c, d, e in zip(x, k1, k2, k3, k4)]
        t += h
        n += 1
        if n % every == 0:
            out.append((t, x))
    return out


# ---------------------------------------------------------------- 05a: the numbers

def wn_zeta_current(R, L, C):
    """LC u'' + RC u' + u = R i + L di/dt."""
    return 1 / math.sqrt(L * C), R / 2 * math.sqrt(C / L)


def current_source_response(R, L, C, i, t_end):
    # states: capacitor voltage u, inductor current iL.  C u' = i - iL,  L iL' = u - R iL
    return rk4(lambda x: [(i - x[1]) / C, (x[0] - R * x[1]) / L], [0.0, 0.0], t_end, h=1e-5, every=20)


def voltage_source_response(R, L, C, V, t_end):
    # states: voltage v across the L-C pair, inductor current iL.  i = (V - v)/R = C v' + iL,  L iL' = v
    return rk4(lambda x: [((V - x[0]) / R - x[1]) / C, x[0] / L], [0.0, 0.0], t_end, h=1e-6, every=20)


def check_05a():
    # worked example 1: R = 10, L = 0.5, C = 0.002, i = 2 A
    wn, z = wn_zeta_current(10, 0.5, 0.002)
    assert round(wn, 2) == 31.62 and round(z, 3) == 0.316 and 10 * 2 == 20
    r1 = current_source_response(10, 0.5, 0.002, 2, 0.8)
    peak1 = max(x[0] for _, x in r1)
    assert round(peak1, 1) == 36.8 and abs(r1[-1][1][0] - 20) < 0.05
    # worked example 2: R = 40, everything else the same
    wn2, z2 = wn_zeta_current(40, 0.5, 0.002)
    assert round(z2, 3) == 1.265 and 40 * 2 == 80
    r2 = current_source_response(40, 0.5, 0.002, 2, 0.6)
    peak2 = max(x[0] for _, x in r2)
    assert peak2 <= 80 + 1e-6 and abs(r2[-1][1][0] - 80) < 0.5
    # your turn: R = 20, L = 0.5, C = 0.002
    assert round(wn_zeta_current(20, 0.5, 0.002)[1], 3) == 0.632
    # worked example 3: voltage source, R = 100, L = 0.2, C = 20 uF, V = 12
    R, L, C, V = 100, 0.2, 20e-6, 12
    wn3 = 1 / math.sqrt(L * C)
    z3 = (1 / (R * C)) / (2 * wn3)
    assert close(wn3, 500) and close(1 / (R * C), 500) and close(z3, 0.5) and close(V / R, 0.12)
    os3 = math.exp(-z3 * math.pi / math.sqrt(1 - z3 ** 2))
    assert round(100 * os3, 1) == 16.3 and round(0.12 * (1 + os3), 4) == 0.1396
    r3 = voltage_source_response(R, L, C, V, 0.04)
    peak3 = max(x[1] for _, x in r3)
    assert abs(peak3 - 0.12 * (1 + os3)) < 2e-4
    # worked example 4: pendulum, l = 0.5 m, support steps by 0.1 m
    w = math.sqrt(9.81 / 0.5)
    assert round(w, 3) == 4.429 and round(2 * math.pi / w, 3) == 1.419
    assert round(0.1 * (1 - math.cos(w * 0.3)), 4) == 0.0760
    # linearisation error of sin
    assert round(math.sin(0.3), 4) == 0.2955 and round(100 * (0.3 - math.sin(0.3)) / math.sin(0.3), 1) == 1.5
    assert round(math.sin(1.0), 4) == 0.8415 and round(100 * (1 - math.sin(1.0)) / math.sin(1.0), 1) == 18.8
    # worked example 5: tank, A = 2, a = 0.01, g = 9.81, h = 1.8
    q = 0.01 * math.sqrt(2 * 9.81 * 1.8)
    k = 0.01 * math.sqrt(2 * 9.81) / (2 * math.sqrt(1.8))
    assert round(q, 4) == 0.0594 and round(k, 5) == 0.01651 and round(2 / k, 1) == 121.2
    # check near and far: outflow at h = 2.0 exact vs linear
    exact, lin = 0.01 * math.sqrt(2 * 9.81 * 2.0), q + k * 0.2
    assert round(exact, 4) == 0.0626 and round(lin, 4) == 0.0627
    exact2, lin2 = 0.01 * math.sqrt(2 * 9.81 * 0.5), q - k * 1.3
    assert round(exact2, 4) == 0.0313 and round(lin2, 4) == 0.0380
    # quiz
    assert round(wn_zeta_current(5, 0.1, 0.004)[0], 2) == 50 and round(wn_zeta_current(5, 0.1, 0.004)[1], 1) == 0.5
    assert round(math.sqrt(9.81 / 2.0), 2) == 2.21
    return r1, r2, r3


# ---------------------------------------------------------------- 06a: the numbers

def euler(S0, rate, years, dt=1.0):
    out = [S0]
    for _ in range(int(years / dt)):
        out.append(out[-1] + dt * rate(out[-1]))
    return out


def check_06a():
    # worked example 2: admissions 2500 a year, graduation S/4, S0 = 8000
    s = euler(8000, lambda S: 2500 - S / 4, 3)
    assert s == [8000, 8500, 8875, 9156.25]
    assert 2500 * 4 == 10000
    exact3 = 10000 - 2000 * math.exp(-0.75)
    assert round(exact3, 1) == 9055.3
    # worked example 3: admissions 4000 (1 - S/12000), graduation S/4
    Seq = 4000 / (4000 / 12000 + 1 / 4)
    assert round(Seq, 1) == 6857.1 and round(4000 - 7 * 5000 / 12, 1) == 1083.3
    assert close(4000 * (1 - Seq / 12000), Seq / 4)
    # worked example 4: reinforcing growth, 3% a year, P0 = 1000
    p = euler(1000, lambda P: 0.03 * P, 3)
    assert [round(x, 1) for x in p] == [1000, 1030, 1060.9, 1092.7]
    assert round(math.log(2) / 0.03, 1) == 23.1 and round(70 / 3, 1) == 23.3
    # your turn: admissions 3000, average stay 5 years
    assert 3000 * 5 == 15000 and euler(12000, lambda S: 3000 - S / 5, 1) == [12000, 12600]
    # quiz
    assert euler(500, lambda S: 120 - S / 10, 1) == [500, 570] and 120 * 10 == 1200
    return s, Seq, p


# ---------------------------------------------------------------- the SSG 418 paper figures

def check_bank():
    # 2023/24 Q5: drill, interarrival mean 10, drilling mean 13.5
    assert close(13.5 / 10, 1.35) and close(13.5 / (2 * 10), 0.675)


# ---------------------------------------------------------------- 05a: the pictures

def _resp(name, title, data, idx, final, ymax, ylabel, peak_label, tmax, xt, yt, scale=1.0):
    s = Svg(580, 340, title)
    p = Plot(s, 80, 25, 450, 250, 0, tmax, 0, ymax)
    p.axes(xt, yt, 'time (s)', ylabel)
    p.curve([(t, x[idx] * scale) for t, x in data if t <= tmax], PIX)
    p.curve([(0, final), (tmax, final)], GREY, width=1.5, dash='5 4')
    s.text(*p.P(tmax * 0.98, final + ymax * 0.03), f'final value {final:g}', size=11, anchor='end', color='#374151')
    tp, xp = max(((t, x[idx] * scale) for t, x in data), key=lambda q: q[1])
    if peak_label:
        p.dot(tp, xp, TRUE)
        s.text(*p.P(tp + tmax * 0.02, xp + ymax * 0.02), peak_label, size=11, anchor='start', color=TRUE, weight='bold')
    s.save(name, OUT)


def pictures_05a(r1, r2, r3):
    _resp('ss-05a-we1-response.svg',
          'Simulated capacitor voltage of worked example 1 after a 2 amp current is switched on: it rises past '
          'the final 20 volts to a peak of about 36.8 volts, then swings and settles at 20 volts',
          r1, 0, 20, 40, 'capacitor voltage (V)', 'peak 36.8 V', 0.8, [0, 0.2, 0.4, 0.6, 0.8],
          [0, 10, 20, 30, 40])
    _resp('ss-05a-we2-response.svg',
          'Simulated capacitor voltage of worked example 2, with 40 ohms: it climbs to the final 80 volts '
          'without overshooting, because the damping ratio is 1.265',
          r2, 0, 80, 90, 'capacitor voltage (V)', None, 0.6, [0, 0.1, 0.2, 0.3, 0.4, 0.5, 0.6],
          [0, 20, 40, 60, 80])
    _resp('ss-05a-we3-response.svg',
          'Simulated inductor current of worked example 3 after 12 volts is switched on: it peaks at 139.6 '
          'milliamps, 16.3 percent above the final 120 milliamps, and settles',
          r3, 1, 120, 150, 'inductor current (mA)', 'peak 139.6 mA', 0.04, [0, 0.01, 0.02, 0.03, 0.04],
          [0, 30, 60, 90, 120, 150], scale=1000)


def circuit_current_source():
    s = Svg(560, 260, 'The RLC circuit fed by a current source: the source current i splits between the '
                      'capacitor C and a branch of R in series with L; the capacitor voltage u_C is across both')
    s.circle(90, 130, 26, '#fef3c7', INK)
    s.line(90, 145, 90, 115, width=2)
    s.path('M 83 122 L 90 110 L 97 122 Z', INK, width=1, fill=INK)
    s.text(90, 180, 'source i(t)', size=12)
    s.line(90, 104, 90, 50, width=2)
    s.line(90, 50, 450, 50, width=2)
    s.line(90, 156, 90, 210, width=2)
    s.line(90, 210, 450, 210, width=2)
    s.line(270, 50, 270, 120, width=2)
    s.line(248, 120, 292, 120, width=3)
    s.line(248, 132, 292, 132, width=3)
    s.line(270, 132, 270, 210, width=2)
    s.text(300, 130, 'C', size=13, anchor='start', weight='bold')
    s.rect(430, 72, 40, 40, '#dbeafe', stroke=INK, width=1.5)
    s.text(450, 97, 'R', size=13, weight='bold')
    s.rect(430, 138, 40, 40, '#d1fae5', stroke=INK, width=1.5)
    s.text(450, 163, 'L', size=13, weight='bold')
    s.line(450, 50, 450, 72, width=2)
    s.line(450, 112, 450, 138, width=2)
    s.line(450, 178, 450, 210, width=2)
    s.text(340, 80, 'u_C', size=13, color=TRUE, weight='bold')
    s.text(500, 130, 'i_L', size=13, color=ACCENT, weight='bold', anchor='start')
    s.text(280, 245, 'LC u_C\u2033 + RC u_C\u2032 + u_C = R i + L di/dt', size=12)
    s.save('ss-05a-current-source.svg', OUT)


def circuit_voltage_source():
    s = Svg(560, 260, 'The circuit of worked example 3: a 12 volt source feeds a 100 ohm resistor in series with '
                      'an inductor of 0.2 henry and a capacitor of 20 microfarads connected in parallel')
    s.rect(50, 105, 90, 46, '#fef3c7', stroke=INK, width=1.5)
    s.text(95, 133, 'V_a = 12 V', size=12, weight='bold')
    s.line(95, 105, 95, 50, width=2)
    s.line(95, 50, 190, 50, width=2)
    s.rect(190, 34, 90, 32, '#dbeafe', stroke=INK, width=1.5)
    s.text(235, 55, 'R = 100 \u03a9', size=12, weight='bold')
    s.line(280, 50, 470, 50, width=2)
    s.line(95, 151, 95, 210, width=2)
    s.line(95, 210, 470, 210, width=2)
    s.line(350, 50, 350, 120, width=2)
    s.line(328, 120, 372, 120, width=3)
    s.line(328, 132, 372, 132, width=3)
    s.line(350, 132, 350, 210, width=2)
    s.text(380, 130, 'C = 20 \u00b5F', size=12, anchor='start', weight='bold')
    s.rect(450, 105, 40, 50, '#d1fae5', stroke=INK, width=1.5)
    s.text(470, 135, 'L', size=13, weight='bold')
    s.line(470, 50, 470, 105, width=2)
    s.line(470, 155, 470, 210, width=2)
    s.text(500, 135, '0.2 H', size=12, anchor='start', weight='bold')
    s.text(280, 245, 'RLC i_L\u2033 + L i_L\u2032 + R i_L = V_a', size=12)
    s.save('ss-05a-voltage-source.svg', OUT)


def pendulum():
    s = Svg(520, 300, 'A pendulum hanging from a support that moves sideways: the support is at u, the bob at y, '
                      'the rod of length l makes angle theta with the vertical, and the rod tension F and the '
                      'weight mg act on the bob')
    s.line(60, 60, 460, 60, color=GREY, width=1.5, dash='5 4')
    s.rect(180, 46, 60, 16, '#fef3c7', stroke=INK, width=1.5)
    s.text(210, 38, 'support at u', size=12)
    bx, by = 210 + 160 * math.sin(0.5), 60 + 160 * math.cos(0.5)
    s.line(210, 62, bx, by, width=2.5)
    s.line(210, 62, 210, 230, color=GREY, width=1, dash='4 4')
    s.path(f'M 210 112 A 50 50 0 0 0 {210 + 50 * math.sin(0.5):.1f} {62 + 50 * math.cos(0.5):.1f}', ACCENT, width=1.5)
    s.text(226, 128, '\u03b8', size=14, color=ACCENT, weight='bold')
    s.circle(bx, by, 14, PIX, INK)
    s.text(bx + 22, by + 5, 'bob, mass m, at y', size=12, anchor='start')
    s.line(bx, by + 14, bx, by + 70, color=TRUE, width=2)
    s.path(f'M {bx - 6:.1f} {by + 60:.1f} L {bx:.1f} {by + 72:.1f} L {bx + 6:.1f} {by + 60:.1f} Z', TRUE, fill=TRUE)
    s.text(bx + 10, by + 64, 'mg', size=12, color=TRUE, anchor='start', weight='bold')
    s.text(262, 112, 'l', size=13, weight='bold')
    s.text(276, 150, 'tension F along the rod', size=12, color='#374151', anchor='start')
    s.text(260, 285, 'l\u03b8\u2033 + g sin \u03b8 = \u2212u\u2033 cos \u03b8', size=12)
    s.save('ss-05a-pendulum.svg', OUT)


def pendulum_we4():
    w = math.sqrt(9.81 / 0.5)
    s = Svg(580, 320, 'Worked example 4: after the support steps 0.1 metres to the right, the linear model makes the '
                      'bob swing between 0 and 0.2 metres for ever with a period of 1.419 seconds; at 0.3 seconds '
                      'it is at 0.076 metres')
    p = Plot(s, 80, 25, 450, 230, 0, 3, 0, 0.25)
    p.axes([0, 0.5, 1, 1.5, 2, 2.5, 3], [0, 0.05, 0.1, 0.15, 0.2, 0.25], 'time (s)', 'bob position y (m)')
    p.curve([(t / 200, 0.1 * (1 - math.cos(w * t / 200))) for t in range(0, 601)], PIX)
    p.curve([(0, 0.1), (3, 0.1)], ORANGE, width=2, dash='6 4')
    s.text(*p.P(1.42, 0.106), 'support u = 0.1 m', size=11, color='#b45309', weight='bold')
    p.dot(0.3, 0.1 * (1 - math.cos(w * 0.3)), TRUE)
    s.text(*p.P(0.42, 0.03), 't = 0.3 s, y = 0.076 m', size=11, anchor='start', color=TRUE, weight='bold')
    s.text(*p.P(2 * math.pi / w, 0.235), 'one period 1.419 s', size=11, color=ACCENT, weight='bold')
    s.save('ss-05a-we4-pendulum.svg', OUT)


def tank_we5():
    q = 0.01 * math.sqrt(2 * 9.81 * 1.8)
    k = 0.01 * math.sqrt(2 * 9.81) / (2 * math.sqrt(1.8))
    s = Svg(580, 330, 'Worked example 5: the tank outflow, 0.01 times the square root of 2 g h, against the level h, '
                      'with its tangent at h = 1.8 metres; near the point (h = 2) the line is out by 0.0001, far '
                      'away (h = 0.5) by 0.0067 cubic metres per second')
    p = Plot(s, 90, 25, 440, 240, 0, 3, 0, 0.09)
    p.axes([0, 0.5, 1, 1.5, 2, 2.5, 3], [0, 0.02, 0.04, 0.06, 0.08], 'level h (m)', 'outflow (m\u00b3/s)',
           yfmt=lambda y: f'{y:.2f}')
    p.curve([(i / 100, 0.01 * math.sqrt(2 * 9.81 * i / 100)) for i in range(0, 301)], PIX)
    p.curve([(0.2, q + k * (0.2 - 1.8)), (3, q + k * 1.2)], ACCENT)
    p.dot(1.8, q, TRUE)
    s.text(*p.P(1.85, q - 0.008), 'operating point (1.8, 0.0594)', size=11, anchor='start', color=TRUE, weight='bold')
    p.dot(0.5, 0.01 * math.sqrt(2 * 9.81 * 0.5), PIX)
    p.dot(0.5, q - k * 1.3, ACCENT)
    s.text(*p.P(0.56, 0.024), 'exact 0.0313', size=11, anchor='start', color=PIX, weight='bold')
    s.text(*p.P(0.1, 0.047), 'line 0.0380', size=11, anchor='start', color=ACCENT, weight='bold')
    s.text(*p.P(2.2, 0.083), 'tangent: slope 0.01651', size=11, color=ACCENT, weight='bold')
    s.save('ss-05a-we5-tank.svg', OUT)


# ---------------------------------------------------------------- 06a: the pictures

def _node(s, x, y, label, fill='#dbeafe'):
    w = 8 * len(label) + 24
    s.rect(x - w / 2, y - 18, w, 36, fill, stroke=INK, width=1.5)
    s.text(x, y + 5, label, size=12, weight='bold')


def _arc(s, x1, y1, x2, y2, sign, bend=0.0, color=INK):
    mx, my = (x1 + x2) / 2 - bend * (y2 - y1), (y1 + y2) / 2 + bend * (x2 - x1)
    s.path(f'M {x1:.1f} {y1:.1f} Q {mx:.1f} {my:.1f} {x2:.1f} {y2:.1f}', color, width=1.8)
    dx, dy = x2 - mx, y2 - my
    n = math.hypot(dx, dy)
    ux, uy = dx / n, dy / n
    s.path(f'M {x2 - 11 * ux - 5 * uy:.1f} {y2 - 11 * uy + 5 * ux:.1f} L {x2:.1f} {y2:.1f} '
           f'L {x2 - 11 * ux + 5 * uy:.1f} {y2 - 11 * uy - 5 * ux:.1f} Z', color, width=1, fill=color)
    lx, ly = (x1 + 2 * mx + x2) / 4, (y1 + 2 * my + y2) / 4
    s.circle(lx, ly, 10, '#ffffff', color)
    s.text(lx, ly + 5, sign, size=14, color=TRUE if sign == '\u2212' else ACCENT, weight='bold')


def causal_students():
    s = Svg(620, 310, 'Causal loop diagram for a university: admissions raise the student population (+), the '
                      'population raises crowding (+), and crowding lowers admissions (minus), a balancing loop B1; '
                      'the population raises graduations (+), and graduations lower the population (minus), a '
                      'second balancing loop B2')
    _node(s, 120, 180, 'admissions')
    _node(s, 330, 180, 'students', '#fef3c7')
    _node(s, 225, 60, 'crowding')
    _node(s, 520, 180, 'graduations')
    _arc(s, 170, 172, 285, 172, '+', bend=0.0)
    _arc(s, 300, 160, 260, 78, '+', bend=0.25)
    _arc(s, 180, 70, 115, 160, '\u2212', bend=0.25)
    _arc(s, 375, 170, 465, 170, '+', bend=-0.2)
    _arc(s, 465, 192, 375, 192, '\u2212', bend=-0.2)
    s.text(205, 135, 'B1', size=15, color=TRUE, weight='bold')
    s.text(420, 240, 'B2', size=15, color=TRUE, weight='bold')
    s.text(310, 270, 'one minus link in each loop: an odd number, so both loops balance', size=12)
    s.text(310, 293, 'B = balancing loop', size=11, color='#374151')
    s.save('ss-06a-we1-loops.svg', OUT)


def stock_flow():
    s = Svg(620, 230, 'Stock-and-flow diagram: the stock Students is filled by the inflow admissions, 2500 a year, '
                      'and drained by the outflow graduations, students divided by 4 a year')
    s.rect(250, 80, 120, 60, '#fef3c7', stroke=INK, width=2)
    s.text(310, 115, 'Students', size=13, weight='bold')
    for x1, x2, lab in ((60, 245, 'admissions 2500 / yr'), (375, 560, 'graduations S / 4 per yr')):
        s.line(x1, 110, x2, 110, width=6, color=PIX)
        s.path(f'M {x2 - 12} 100 L {x2} 110 L {x2 - 12} 120 Z', PIX, fill=PIX)
        cx = (x1 + x2) / 2
        s.path(f'M {cx - 10} 96 L {cx + 10} 96 L {cx - 10} 124 L {cx + 10} 124 Z', INK, width=1.5, fill='#ffffff')
        s.text(cx, 82, lab, size=12, weight='bold')
    for cx in (38, 582):
        for dx, dy, r in ((-8, 2, 9), (6, 2, 9), (0, -6, 9)):
            s.circle(cx + dx, 110 + dy, r, '#e5e7eb', GREY)
    s.text(310, 190, 'dS/dt = admissions \u2212 graduations = 2500 \u2212 S/4', size=13)
    s.save('ss-06a-stock-flow.svg', OUT)


def euler_we2(steps):
    s = Svg(580, 330, 'Worked example 2: Euler steps of one year take the student stock from 8000 to 8500, 8875 and '
                      '9156; the exact curve rises more slowly towards the equilibrium of 10000')
    p = Plot(s, 90, 25, 440, 240, 0, 12, 7500, 10500)
    p.axes([0, 2, 4, 6, 8, 10, 12], [7500, 8000, 8500, 9000, 9500, 10000, 10500], 'years', 'students')
    p.curve([(t / 10, 10000 - 2000 * math.exp(-t / 40)) for t in range(0, 121)], PIX)
    p.curve([(0, 10000), (12, 10000)], ORANGE, width=2, dash='6 4')
    s.text(*p.P(11.9, 10080), 'equilibrium 10000', size=11, anchor='end', color='#b45309', weight='bold')
    pts = [(i, v) for i, v in enumerate(steps)]
    p.curve(pts, ACCENT, width=2)
    for i, v in pts:
        p.dot(i, v, ACCENT)
    s.text(*p.P(3.2, 9180), 'Euler: 9156', size=11, anchor='start', color=ACCENT, weight='bold')
    s.text(*p.P(3.2, 8930), 'exact: 9055', size=11, anchor='start', color=PIX, weight='bold')
    s.save('ss-06a-we2-euler.svg', OUT)


def equilibrium_we3(Seq):
    s = Svg(580, 330, 'Worked example 3: the admissions line falls as students crowd in, the graduations line rises '
                      'with students; they cross at 6857 students, where the stock stops changing')
    p = Plot(s, 90, 25, 440, 240, 0, 12000, 0, 4000)
    p.axes([0, 2000, 4000, 6000, 8000, 10000, 12000], [0, 1000, 2000, 3000, 4000], 'students S', 'students per year')
    p.curve([(0, 4000), (12000, 0)], PIX)
    p.curve([(0, 0), (12000, 3000)], ORANGE)
    p.dot(Seq, Seq / 4, TRUE)
    s.text(*p.P(Seq + 350, Seq / 4 - 650), 'equilibrium 6857', size=11, anchor='start', color=TRUE, weight='bold')
    s.text(*p.P(2500, 3700), 'admissions 4000(1 \u2212 S/12000)', size=11, anchor='start', color=PIX, weight='bold')
    s.text(*p.P(8600, 2450), 'graduations S/4', size=11, anchor='start', color='#b45309', weight='bold')
    p.dot(5000, 4000 * (1 - 5000 / 12000), PIX)
    p.dot(5000, 1250, ORANGE)
    s.text(*p.P(4850, 1750), 'at 5000: gap 1083 a year', size=11, anchor='end', color='#374151')
    s.save('ss-06a-we3-equilibrium.svg', OUT)


def growth_we4(pop):
    s = Svg(580, 330, 'Worked example 4: a reinforcing loop at 3 percent a year grows 1000 to 1030, 1060.9 and 1092.7 '
                      'in three years, and doubles to 2000 after about 23.1 years')
    p = Plot(s, 90, 25, 440, 240, 0, 30, 0, 2500)
    p.axes([0, 5, 10, 15, 20, 25, 30], [0, 500, 1000, 1500, 2000, 2500], 'years', 'population')
    p.curve([(t / 10, 1000 * math.exp(0.03 * t / 10)) for t in range(0, 301)], PIX)
    for i, v in enumerate(pop):
        p.dot(i, v, ACCENT)
    p.curve([(0, 2000), (23.1, 2000)], GREY, width=1.2, dash='4 4')
    p.curve([(23.1, 0), (23.1, 2000)], GREY, width=1.2, dash='4 4')
    p.dot(23.1, 2000, TRUE)
    s.text(*p.P(22.6, 2150), 'doubled at 23.1 years', size=11, anchor='end', color=TRUE, weight='bold')
    s.text(*p.P(3.5, 1250), 'first three Euler steps', size=11, anchor='start', color=ACCENT, weight='bold')
    s.save('ss-06a-we4-growth.svg', OUT)


def main():
    r1, r2, r3 = check_05a()
    steps, Seq, pop = check_06a()
    check_bank()
    pictures_05a(r1, r2, r3)
    circuit_current_source()
    circuit_voltage_source()
    pendulum()
    pendulum_we4()
    tank_we5()
    causal_students()
    stock_flow()
    euler_we2(steps)
    equilibrium_we3(Seq)
    growth_we4(pop)
    print('systems_simulation_ssg418: all numbers asserted, pictures drawn')


if __name__ == '__main__':
    main()
