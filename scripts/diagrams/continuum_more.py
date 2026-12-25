"""Draw the pictures for the continuum-mechanics lessons 06 to 12, and check every number in them.

    python3 scripts/diagrams/continuum_more.py      # run from the vault root

Output: continuum-mechanics/images/cn-*.svg. Numbers are recomputed here, never copied from the lessons.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from continuum_core import BLUE, GREEN, GREY, INK, ORANGE, OUT, PURPLE, RED, arrow, close, poly  # noqa: E402
from svgkit import Svg  # noqa: E402
from systems_simulation import Plot  # noqa: E402

Svg.subscripts = False


def rows_text(s, x, y, rows, size=13, gap=24):
    for i, (t, col) in enumerate(rows):
        s.text(x, y + gap * i, t, size=size, color=col, anchor='start', weight='bold' if i == 0 and col == INK else 'normal')


# ---------- lesson 06: d(det S) for S = diag(2, 3), H = I
def det_deriv():
    f = lambda a: (2 + a) * (3 + a)
    close(f(0), 6)
    close((f(0.001) - f(-0.001)) / 0.002, 5.0, 0.01)
    close(3 + 2, 5)          # cofactor entries (3, 2) dotted with H = I
    s = Svg(760, 360, 'The determinant of S + αH for S = diag(2, 3) and H = I: f(α) = (2 + α)(3 + α) = 6 + 5α + α². '
                      'The slope at α = 0 is 5, and that slope is the Gateaux differential D det(S)[H] = 5. '
                      'The cofactor matrix of S is diag(3, 2), and 3×1 + 2×1 = 5')
    p = Plot(s, 80, 30, 430, 270, -1.2, 2.2, 0, 20)
    p.axes([-1, 0, 1, 2], [0, 5, 10, 15, 20], 'step α along H', 'det(S + αH)')
    p.curve([(a / 20 - 1.2, f(a / 20 - 1.2)) for a in range(69)], BLUE)
    p.curve([(-0.4, 4), (1.6, 14)], ORANGE, dash='6 4')
    p.dot(0, 6, RED)
    rows_text(s, 540, 70, [('slope at 0 = 5', RED), ('f(α) = 6 + 5α + α²', INK),
                           ('cofactor(S) = diag(3, 2)', INK), ('D det[H] = 3 + 2 = 5', INK),
                           ('for H = I', GREY)])
    s.save('cn-det-deriv.svg', OUT)


# ---------- lesson 07: φ = x1x2 + x3², v = (x3, x1x2, x2²) at (1, 2, -1) (worked example 4)
def curl_check():
    phi = lambda x: x[0] * x[1] + x[2] ** 2
    v = lambda x: (x[2], x[0] * x[1], x[1] ** 2)
    pt = (1.0, 2.0, -1.0)
    grad = (pt[1], pt[0], 2 * pt[2])
    # partials ∂v_j/∂x_k at pt, rows j = 1,2,3: dv1=(0,0,1), dv2=(x2,x1,0), dv3=(0,2x2,0)
    dv = [(0, 0, 1), (pt[1], pt[0], 0), (0, 2 * pt[1], 0)]
    curlv = (dv[2][1] - dv[1][2], dv[0][2] - dv[2][0], dv[1][0] - dv[0][1])
    assert grad == (2.0, 1.0, -2.0) and curlv == (4.0, 1.0, 2.0) and v(pt) == (-1.0, 2.0, 4.0), (grad, curlv)
    cross = (grad[1] * v(pt)[2] - grad[2] * v(pt)[1], grad[2] * v(pt)[0] - grad[0] * v(pt)[2],
             grad[0] * v(pt)[1] - grad[1] * v(pt)[0])
    assert cross == (8.0, -6.0, 5.0) and phi(pt) == 3.0
    total = tuple(phi(pt) * curlv[i] + cross[i] for i in range(3))
    assert total == (20.0, -3.0, 11.0)
    s = Svg(760, 380, 'Contours of φ = x₁x₂ + x₃² in the plane x₂ = 2, where φ = 2x₁ + x₃², with gradient arrows crossing '
                      'them at right angles. At the point (1, 2, −1), φ = 3 and grad φ = (2, 1, −2); the arrow shows its '
                      'x₁ and x₃ parts. There curl v = (4, 1, 2) and curl(φv) = (12, 3, 6) + (8, −6, 5) = (20, −3, 11)')
    p = Plot(s, 70, 30, 400, 300, -2, 3, -2, 2)
    p.axes([-2, -1, 0, 1, 2, 3], [-2, -1, 0, 1, 2], 'x₁', 'x₃')
    for c in (0, 1, 2, 3, 4, 5, 6):
        p.curve([((c - z * z) / 2, z) for z in (i / 20 for i in range(-40, 41))], GREY, width=1.2)

    def grad_arrow(x1, x3, col, k):
        px, py = p.P(x1, x3)
        arrow(s, px, py, px + k * 2 * 80, py - k * 2 * x3 * 75, col, 2 if col == BLUE else 3, 8)

    for gx in (-1.5, -0.5, 0.5, 1.5):
        for gz in (-1.5, -0.5, 0.5, 1.5):
            grad_arrow(gx, gz, BLUE, 0.12)
    grad_arrow(1, -1, RED, 0.25)
    px, py = p.P(1, -1)
    s.circle(px, py, 6, RED)
    rows_text(s, 500, 70, [('red point: (1, 2, −1), φ = 3', RED), ('grad φ = (2, 1, −2)', BLUE),
                           ('curl v = (4, 1, 2)', INK), ('φ curl v = (12, 3, 6)', INK),
                           ('grad φ × v = (8, −6, 5)', INK), ('curl(φv) = (20, −3, 11)', RED)])
    s.save('cn-curl-check.svg', OUT)


# ---------- lesson 08: θ(x1, t) = 20 + 2x1 − t, particle x1 = X1 + t
def material_deriv():
    X1 = 5.0
    th_mat = lambda t: 20 + 2 * (X1 + t) - t
    th_fix = lambda t: 20 + 2 * X1 - t
    close(th_mat(0), 30); close(th_mat(3), 33); close(th_fix(3), 27)
    close((th_mat(3) - th_mat(0)) / 3, 1.0)     # Dθ/Dt = 1
    close((th_fix(3) - th_fix(0)) / 3, -1.0)    # ∂θ/∂t = −1, and v·grad θ = 2
    s = Svg(760, 360, 'Temperature θ = 20 + 2x₁ − t. Following one particle, X₁ = 5, whose position is x₁ = 5 + t, the '
                      'temperature goes 30, 31, 32, 33: it rises at rate 1. Watching the same point in space, x₁ = 5, '
                      'θ falls at rate 1, while the particle moving into hotter space adds v·grad θ = 2. Total: −1 + 2 = 1')
    p = Plot(s, 80, 30, 430, 270, 0, 5, 24, 36)
    p.axes([0, 1, 2, 3, 4, 5], [25, 30, 35], 'time t', 'θ')
    p.curve([(t / 2, th_mat(t / 2)) for t in range(11)], BLUE)
    p.curve([(t / 2, th_fix(t / 2)) for t in range(11)], ORANGE)
    p.dot(0, 30, BLUE); p.dot(5, 35, BLUE); p.dot(0, 30, ORANGE); p.dot(5, 25, ORANGE)
    rows_text(s, 540, 70, [('following the particle: +1 a step', BLUE), ('fixed in space: −1 a step', ORANGE),
                            ('∂θ/∂t = −1, v·grad θ = 2', INK), ('Dθ/Dt = −1 + 2 = 1', RED)])
    s.save('cn-material-deriv.svg', OUT)


# ---------- lesson 10: worked example 1 motion, projected on the X1-X3 plane at t = 0.5
def inverting_motion():
    t = 0.5
    e = math.exp(t)
    close(e, 1.6487, 0.001)
    # x1 = X1 e^t + X3 (e^t − 1), x3 = X3 (X2 held at 0 for the drawing)
    fwd = lambda X: (X[0] * e + X[1] * (e - 1), X[1])
    inv = lambda x: ((x[0] - x[1] * (e - 1)) / e, x[1])
    for X in [(0, 0), (1, 0), (0, 1), (1, 1), (0.5, 0.5)]:
        xi = inv(fwd(X))
        close(xi[0], X[0], 1e-9); close(xi[1], X[1], 1e-9)
    s = Svg(760, 360, 'Worked example 1 of lesson 10 at t = 0.5, drawn in the X₁–X₃ plane: x₁ = X₁eᵗ + X₃(eᵗ − 1), '
                      'x₃ = X₃, with e^0.5 = 1.649. Left, particles on a grid in the reference configuration. Right, the '
                      'same particles: each x₁ has stretched by 1.649 and shifted right by 0.649 per unit X₃. '
                      'Reading the picture backwards is the inverse motion')
    ox, oy, k = 70, 290, 70
    for gx in range(3):
        for gy in range(3):
            s.circle(ox + gx * k, oy - gy * k, 4, BLUE)
    s.text(ox + k, 40, 'reference X', size=14, weight='bold')
    arrow(s, 255, 190, 315, 190, INK, 2.2)
    s.text(285, 178, 't = 0.5', size=13, weight='bold')
    px, py = 340, 290
    for gx in range(3):
        for gy in range(3):
            x, y = fwd((gx, gy))
            s.circle(px + x * k * 0.7, py - y * k * 0.7, 4, RED)
    s.text(px + 60, 40, 'current x', size=14, weight='bold')
    rows_text(s, 570, 90, [('e^0.5 = 1.649', INK), ('shift per X₃: 0.649', INK), ('x₃ unchanged', INK)])
    s.save('cn-inverting-motion.svg', OUT)


# ---------- lesson 10: shear flow v1 = 2 x2
def shear_flow():
    L = [[0, 2], [0, 0]]
    D = [[(L[i][j] + L[j][i]) / 2 for j in range(2)] for i in range(2)]
    W = [[(L[i][j] - L[j][i]) / 2 for j in range(2)] for i in range(2)]
    assert D == [[0, 1], [1, 0]] and W == [[0, 1], [-1, 0]]
    s = Svg(760, 340, 'The shear flow v₁ = 2x₂. Arrows show the speed at six heights, from 0 at the bottom, x₂ = 0, to 2 at '
                      'x₂ = 1. Each layer slides over the one below it. The rate of deformation is D₁₂ = 1 and the '
                      'spin is W₁₂ = 1')
    ox, oy = 90, 290
    s.line(ox, oy, ox + 400, oy, color=INK, width=2)
    s.line(ox, oy, ox, oy - 220, color=INK, width=1.5)
    for i in range(6):
        h = i / 5
        y = oy - 220 * h
        s.text(ox - 10, y + 4, f'{h:.1f}', size=12, color=GREY, anchor='end')
        if i:
            arrow(s, ox, y, ox + 180 * 2 * h, y, ORANGE, 2.4)
    s.text(ox - 10, oy - 240, 'height x₂', size=13, anchor='middle')
    s.text(ox + 180, oy + 26, 'arrow length = speed v₁ = 2x₂', size=13)
    rows_text(s, 530, 100, [('top layer: v₁ = 2', INK), ('D₁₂ = ½(2 + 0) = 1', BLUE), ('W₁₂ = ½(2 − 0) = 1', ORANGE)])
    s.save('cn-shear-flow.svg', OUT)


# ---------- lesson 09: u1 = 0.002 x1, u2 = 0.001 x1
def small_strain():
    G = [[0.002, 0.0], [0.001, 0.0]]
    eps = [[(G[i][j] + G[j][i]) / 2 for j in range(2)] for i in range(2)]
    E = [[eps[i][j] + sum(G[k][i] * G[k][j] for k in range(2)) / 2 for j in range(2)] for i in range(2)]
    close(eps[0][0], 0.002, 1e-12)
    close(eps[0][1], 0.0005, 1e-12)
    close(eps[1][1], 0, 1e-12)
    close(E[0][0], 0.0020025, 1e-12)
    s = Svg(760, 340, 'A unit square before (grey) and after (blue) the displacement u₁ = 0.002x₁, u₂ = 0.001x₁, drawn 100 '
                      'times too big. The left edge stays put. The right edge moves right by 0.002 and up by 0.001, so the '
                      'bottom edge gets longer and tilts. ε₁₁ = 0.002, ε₂₂ = 0 and ε₁₂ = 0.0005, half the tilt')
    ox, oy, k, m = 80, 290, 190, 100
    P = lambda x, y: (ox + k * (x + m * G[0][0] * x), oy - k * (y + m * G[1][0] * x))
    poly(s, [P(0, 0), P(1, 0), P(1, 1), P(0, 1)], BLUE, '#dbeafe')
    s.path(f'M {ox} {oy} L {ox + k} {oy} L {ox + k} {oy - k} L {ox} {oy - k} Z', GREY, width=2, dash='6 4')
    arrow(s, ox + k, oy, *P(1, 0), RED, 2.6)
    s.text(P(1, 0)[0] + 10, P(1, 0)[1] + 6, '(0.002, 0.001)', size=13, color=RED, anchor='start')
    s.text(ox + k / 2, oy + 24, 'drawn 100 times too big', size=12, color=GREY)
    rows_text(s, 460, 90, [('ε₁₁ = 0.002: longer in x₁', INK), ('ε₂₂ = 0: same height', INK),
                           ('tilt of the bottom edge = 0.001', RED), ('ε₁₂ = 0.001/2 = 0.0005', BLUE)])
    s.save('cn-small-strain.svg', OUT)


# ---------- lesson 11: σ = diag(120, 60, 30) MPa
def stress_split():
    sig = [120, 60, 30]
    mean = sum(sig) / 3
    dev = [v - mean for v in sig]
    assert mean == 70 and dev == [50, -10, -40] and sum(dev) == 0
    s = Svg(760, 340, 'The stress diag(120, 60, 30) MPa split in two. The mean part is 70 MPa in all three directions and '
                      'changes the volume. The deviator is what is left, 50, −10 and −40 MPa. It adds up to 0 and changes '
                      'the shape')
    base = 220
    for x0, vals, col, name in ((60, sig, INK, 'stress'), (310, [mean] * 3, BLUE, 'mean part'), (560, dev, ORANGE, 'deviator')):
        s.text(x0 + 75, 40, name, size=15, weight='bold')
        for i, v in enumerate(vals):
            x = x0 + 55 * i
            s.rect(x, base - max(v, 0) * 1.2, 40, abs(v) * 1.2, col)
            s.text(x + 20, base - v * 1.2 - 8 if v >= 0 else base - v * 1.2 + 18, f'{v:.0f}'.replace('-', '−'), size=13)
        s.line(x0 - 10, base, x0 + 160, base, color=GREY, width=1.5)
    s.text(265, 160, '=', size=26)
    s.text(515, 160, '+', size=26)
    s.text(380, 315, 'bars: directions 1, 2 and 3, in MPa', size=13, color=GREY)
    s.save('cn-stress-split.svg', OUT)


# ---------- lesson 11: σ11 = 100 x1 kPa, slice from x1 = 1.0 to 1.1 m
def equilibrium():
    left, right = 100 * 1.0, 100 * 1.1
    close(right - left, 10, 1e-9)
    close((right - left) / 0.1, 100, 1e-6)
    s = Svg(760, 320, 'A slice 0.1 m wide in a stress field σ₁₁ = 100x₁ kPa. The left face is pulled left with 100 kPa and '
                      'the right face is pulled right with 110 kPa. That leaves 10 kPa to the right, which is 100 kN for '
                      'each cubic metre. A body force of 100 kN/m³ to the left balances it')
    bx, by, w, h = 280, 90, 200, 130
    s.rect(bx, by, w, h, '#dbeafe', stroke=INK, width=2)
    arrow(s, bx, by + h / 2, bx - 100, by + h / 2, BLUE, 3)
    s.text(bx - 110, by + h / 2 + 5, '100 kPa', size=14, color=BLUE, anchor='end')
    arrow(s, bx + w, by + h / 2, bx + w + 110, by + h / 2, RED, 3)
    s.text(bx + w + 120, by + h / 2 + 5, '110 kPa', size=14, color=RED, anchor='start')
    arrow(s, bx + w - 40, by + 75, bx + 40, by + 75, GREEN, 3)
    s.text(bx + w / 2, by + 50, 'body force', size=13, color=GREEN)
    s.text(bx + w / 2, by + 102, '100 kN/m³', size=13, color=GREEN)
    s.text(bx, by - 14, 'x₁ = 1.0 m', size=13)
    s.text(bx + w, by - 14, 'x₁ = 1.1 m', size=13)
    s.text(380, 275, '(110 − 100)/0.1 − 100 = 0: balanced', size=15, weight='bold')
    s.save('cn-equilibrium.svg', OUT)


# ---------- lesson 12: the balance pattern, on a tank
def balance():
    flow_in, flow_out, made = 5, 3, 0
    assert flow_in - flow_out + made == 2
    s = Svg(760, 330, 'A tank with water coming in at 5 kg/s and going out at 3 kg/s. No water is made inside, so the amount '
                      'in the tank grows by 5 − 3 + 0 = 2 kg/s. Every balance law has this shape')
    bx, by, w, h = 270, 50, 220, 190
    s.rect(bx, by + 60, w, h - 60, '#bfdbfe')
    s.path(f'M {bx} {by} L {bx} {by + h} L {bx + w} {by + h} L {bx + w} {by}', INK, width=3)
    arrow(s, bx - 130, by + 90, bx - 8, by + 90, BLUE, 3)
    s.text(bx - 70, by + 76, 'in: 5 kg/s', size=14, color=BLUE, weight='bold')
    arrow(s, bx + w + 8, by + 150, bx + w + 130, by + 150, ORANGE, 3)
    s.text(bx + w + 75, by + 136, 'out: 3 kg/s', size=14, color=ORANGE, weight='bold')
    s.text(bx + w / 2, by + 110, 'made inside: 0', size=14, color=GREEN)
    arrow(s, bx + w / 2, by + 56, bx + w / 2, by + 18, RED, 2.4)
    s.text(bx + w / 2, by - 6 + 14, 'level rises', size=13, color=RED)
    s.text(380, 285, 'rate of change = in − out + made inside', size=15, weight='bold')
    s.text(380, 310, '5 − 3 + 0 = 2 kg/s', size=15, color=RED)
    s.save('cn-balance.svg', OUT)


# ---------- lesson 12: v = (2x1, −2x2, 0)
def no_volume_change():
    v = lambda x, y: (2 * x, -2 * y)
    a, b, dt = 1.0, 1.0, 1e-6
    close((v(a, 0)[0] - v(0, 0)[0]) + (v(0, b)[1] - v(0, 0)[1]), 0, 1e-12)
    gx, gy = math.exp(2 * 0.2), math.exp(-2 * 0.2)       # stretch of a material square after 0.2 s
    close(gx, 1.492)
    close(gy, 0.670)
    close(gx * gy, 1, 1e-12)
    s = Svg(760, 380, 'The flow v = (2x₁, −2x₂, 0). Arrows point away along x₁ and inwards along x₂. A grey unit square of '
                      'fluid becomes, 0.2 s later, the blue rectangle 1.492 wide and 0.670 high. Its area is still 1, '
                      'because div v = 2 − 2 = 0')
    p = Plot(s, 70, 30, 400, 280, 0, 2, 0, 1.4)
    p.axes([0, 0.5, 1, 1.5, 2], [0, 0.5, 1], 'x₁', 'x₂')
    poly(s, [p.P(0, 0), p.P(gx, 0), p.P(gx, gy), p.P(0, gy)], BLUE, '#dbeafe')
    s.path('M ' + ' L '.join(f'{x:.1f} {y:.1f}' for x, y in (p.P(0, 0), p.P(1, 0), p.P(1, 1), p.P(0, 1))) + ' Z', GREY, width=2, dash='6 4')
    for x in (0.25, 0.75, 1.25, 1.75):
        for y in (0.2, 0.55, 0.9, 1.25):
            vx, vy = v(x, y)
            x0, y0 = p.P(x, y)
            arrow(s, x0, y0, x0 + 11 * vx, y0 - 11 * vy, ORANGE, 1.8, 7)
    rows_text(s, 500, 90, [('stretch along x₁: +2 each second', INK), ('squash along x₂: −2 each second', INK),
                           ('div v = 2 − 2 = 0', RED), ('after 0.2 s:', GREY), ('1.492 × 0.670 = 1.000', BLUE)])
    s.save('cn-no-volume-change.svg', OUT)


# ---------- lesson 12: pressure in still water
def water_pressure():
    rho, g = 1000, 9.81
    P = lambda h: rho * g * h / 1000
    close(P(3), 29.43, 1e-9)
    s = Svg(760, 360, 'Extra pressure in still water against depth: 0 at the surface, 9.8 kPa at 1 m, 19.6 kPa at 2 m and '
                      '29.4 kPa at 3 m. The line is straight because each metre of water adds the same weight')
    p = Plot(s, 90, 50, 380, 260, 0, 35, 3.5, 0)
    s.rect(90, 50, 380, 260, '#eff6ff')
    p.axes([0, 10, 20, 30], [0, 1, 2, 3], '', 'depth h (m)')
    s.text(280, 24, 'pressure above the air pressure (kPa)', size=13)
    p.curve([(0, 0), (P(3.5), 3.5)], BLUE)
    for h in (1, 2, 3):
        p.dot(P(h), h, RED)
        x, y = p.P(P(h), h)
        s.text(x - 12, y + 18, f'{P(h):.1f}', size=13, color=RED, anchor='end')
    rows_text(s, 500, 110, [('p = ρgh', INK), ('ρg = 1000 × 9.81', INK), ('   = 9810 Pa for each metre', INK), ('at 3 m: 29.4 kPa', RED)])
    s.save('cn-water-pressure.svg', OUT)


# ---------- lesson 12: heating of sheared oil
def shear_heating():
    mu, U, h, rho, c = 0.1, 1.0, 0.001, 900, 2000
    rate = U / h
    tau, D12 = mu * rate, rate / 2
    power = 2 * tau * D12
    close(rate, 1000, 1e-9)
    close(tau, 100, 1e-9)
    close(power, 1e5, 1e-6)
    close(power / (rho * c), 0.0556, 1e-4)
    s = Svg(760, 320, 'Oil 1 mm thick between a fixed plate and a plate moving at 1 m/s. The speed grows from 0 to 1 m/s across '
                      'the gap, the shear stress is 100 Pa, and the work done on the oil heats it by 0.056 °C each second')
    x0, w, top, bot = 70, 380, 90, 230
    s.rect(x0, top, w, bot - top, '#fef3c7')
    s.rect(x0, top - 22, w, 22, GREY)
    s.rect(x0, bot, w, 22, GREY)
    arrow(s, x0 + 130, top - 38, x0 + 250, top - 38, RED, 3)
    s.text(x0 + 190, top - 48, 'moving plate: 1 m/s', size=13, color=RED)
    s.text(x0 + w / 2, bot + 42, 'fixed plate', size=13)
    for i in range(1, 6):
        y = bot - (bot - top) * i / 5 + 6
        arrow(s, x0 + 60, y, x0 + 60 + 36 * i, y, ORANGE, 2.2, 8)
    s.text(x0 + 320, (top + bot) / 2 + 5, 'oil, 1 mm', size=13)
    rows_text(s, 490, 90, [('shear rate = 1/0.001 = 1000 per s', INK), ('σ₁₂ = 0.1 × 1000 = 100 Pa', INK),
                           ('D₁₂ = 1000/2 = 500 per s', INK), ('work = 2 × 100 × 500', INK), ('   = 100 000 W/m³', RED)])
    s.save('cn-shear-heating.svg', OUT)


if __name__ == '__main__':
    for f in (det_deriv, curl_check, material_deriv, inverting_motion, shear_flow, small_strain, stress_split, equilibrium,
              balance, no_volume_change, water_pressure, shear_heating):
        f()
    print('continuum more (06-12): all numbers asserted, pictures drawn')
