"""Draw the pictures for the core continuum-mechanics lessons 02 to 05, and check every number in them.

    python3 scripts/diagrams/continuum_core.py      # run from the vault root

Lessons: continuum-mechanics/02 (index notation and tensors), 03 (kinematics of deformation), 04 (strain
measures) and 05 (stress). Output: continuum-mechanics/images/cm-*.svg. Uses only the standard library.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from svgkit import INK, Svg  # noqa: E402
from systems_simulation import Plot  # noqa: E402

OUT = os.path.join('continuum-mechanics', 'images')
BLUE, ORANGE, GREEN, PURPLE, RED, GREY = '#2563eb', '#f59e0b', '#059669', '#7c3aed', '#dc2626', '#6b7280'
Svg.subscripts = False


def close(a, b, tol=5e-3):
    assert abs(a - b) <= tol, (a, b)
    return True


def arrow(s, x1, y1, x2, y2, col=INK, w=2.2, size=10):
    s.line(x1, y1, x2, y2, color=col, width=w)
    ang = math.atan2(y2 - y1, x2 - x1)
    pts = [(x2, y2), (x2 - size * math.cos(ang - 0.4), y2 - size * math.sin(ang - 0.4)),
           (x2 - size * math.cos(ang + 0.4), y2 - size * math.sin(ang + 0.4))]
    s.path('M ' + ' L '.join(f'{x:.1f} {y:.1f}' for x, y in pts) + ' Z', col, width=1, fill=col)


def poly(s, pts, col, fill):
    s.path('M ' + ' L '.join(f'{x:.1f} {y:.1f}' for x, y in pts) + ' Z', col, width=2, fill=fill)


# ---------- lesson 02: the three products of a = (2, 1, 0), b = (1, 2, 0)
def products():
    a, b = (2, 1, 0), (1, 2, 0)
    dot = sum(x * y for x, y in zip(a, b))
    cross = (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])
    dyad = [[a[i] * b[j] for j in range(3)] for i in range(3)]
    assert dot == 4 and cross == (0, 0, 3) and dyad[0][:2] == [2, 4] and dyad[1][:2] == [1, 2]
    ang = math.degrees(math.acos(dot / (math.hypot(*a) * math.hypot(*b))))
    close(ang, 36.87)
    s = Svg(760, 330, 'The three products of a = (2, 1, 0) and b = (1, 2, 0). Dot: a · b = 2 + 2 = 4, one number, and the '
                      'angle between them is 36.9°. Cross: a × b = (0, 0, 3), a vector straight out of the page whose length '
                      '3 is the area of the parallelogram they span. Dyad: a ⊗ b is the 3 × 3 table of products a_i b_j, '
                      'with rows (2, 4, 0), (1, 2, 0), (0, 0, 0)')
    ox, oy, k = 60, 250, 55
    s.line(ox, oy, ox + 200, oy, color=GREY, width=1)
    s.line(ox, oy, ox, oy - 180, color=GREY, width=1)
    A, B = (ox + 2 * k, oy - 1 * k), (ox + 1 * k, oy - 2 * k)
    poly(s, [(ox, oy), A, (ox + 3 * k, oy - 3 * k), B], GREY, '#e0e7ff')
    arrow(s, ox, oy, *A, BLUE, 2.6)
    arrow(s, ox, oy, *B, ORANGE, 2.6)
    s.text(A[0] + 8, A[1] + 4, 'a = (2, 1, 0)', size=13, color=BLUE, anchor='start')
    s.text(B[0] - 6, B[1] - 8, 'b = (1, 2, 0)', size=13, color=ORANGE, anchor='end')
    s.text(ox + 95, oy - 85, 'area 3', size=13, color=PURPLE, weight='bold')
    s.circle(ox + 20, oy - 20, 6, 'none', INK)
    s.circle(ox + 20, oy - 20, 2, INK)
    s.text(ox + 30, oy - 6, 'a × b = (0, 0, 3) out of page', size=12, color=PURPLE, anchor='start')
    s.text(150, 30, 'dot and cross', size=14, weight='bold')
    rows = ['a · b = aᵢbᵢ = 2(1) + 1(2) + 0(0) = 4', 'a scalar; cos θ = 4/5, θ = 36.9°', '',
            '(a × b)₃ = a₁b₂ − a₂b₁ = 4 − 1 = 3', 'a vector; |a × b| = parallelogram area', '',
            'dyad a ⊗ b: entry (i, j) is aᵢbⱼ']
    for i, t in enumerate(rows):
        s.text(340, 55 + 22 * i, t, size=13, anchor='start')
    for i in range(3):
        for j in range(3):
            s.rect(400 + 50 * j, 240 + 28 * (i - 1), 50, 28, '#f3f4f6' if dyad[i][j] == 0 else '#dbeafe', GREY)
            s.text(425 + 50 * j, 240 + 28 * (i - 1) + 19, str(dyad[i][j]), size=13)
    s.text(580, 258, 'a tensor: 9 numbers', size=12, color=GREY, anchor='start')
    s.save('cm-three-products.svg', OUT)


# ---------- lesson 03: x1 = 1.5 X1 + 0.5 X2, x2 = X2
def configurations():
    F = [[1.5, 0.5], [0.0, 1.0]]
    J = F[0][0] * F[1][1] - F[0][1] * F[1][0]
    e1 = (F[0][0], F[1][0])
    e2 = (F[0][1], F[1][1])
    assert J == 1.5 and e1 == (1.5, 0.0) and e2 == (0.5, 1.0)
    len2 = math.hypot(*e2)
    close(len2, 1.118)
    ang = math.degrees(math.atan2(e2[1], e2[0]))
    close(90 - ang, 26.57)
    s = Svg(760, 330, 'One motion, x₁ = 1.5X₁ + 0.5X₂, x₂ = X₂, so F = [[1.5, 0.5], [0, 1]]. Left, the reference '
                      'configuration: a unit square with fibres dX = (1, 0) and (0, 1). Right, the current configuration: '
                      'the square becomes a parallelogram. F sends (1, 0) to (1.5, 0), stretched by 1.5, and (0, 1) to '
                      '(0.5, 1), stretched to length 1.118 and tilted 26.6°. The area grows by det F = 1.5')
    k = 120
    ox, oy = 60, 270
    poly(s, [(ox, oy), (ox + k, oy), (ox + k, oy - k), (ox, oy - k)], GREY, '#f3f4f6')
    arrow(s, ox, oy, ox + k, oy, BLUE, 2.8)
    arrow(s, ox, oy, ox, oy - k, ORANGE, 2.8)
    s.text(ox + k / 2, oy + 22, 'dX = (1, 0)', size=13, color=BLUE)
    s.text(ox - 8, oy - k / 2, '(0, 1)', size=13, color=ORANGE, anchor='end')
    s.text(ox + k / 2, 40, 'reference: X', size=14, weight='bold')
    s.text(ox + k / 2, 62, 'area 1', size=12, color=GREY)
    arrow(s, 215, 225, 300, 225, INK, 2)
    s.text(257, 213, 'F', size=16, weight='bold')
    s.text(257, 248, 'dx = F dX', size=12, color=GREY)
    px = 340
    pts = [(px, oy), (px + 1.5 * k, oy), (px + 2.0 * k, oy - k), (px + 0.5 * k, oy - k)]
    poly(s, pts, GREY, '#dbeafe')
    arrow(s, px, oy, px + 1.5 * k, oy, BLUE, 2.8)
    arrow(s, px, oy, px + 0.5 * k, oy - k, ORANGE, 2.8)
    s.text(px + 0.75 * k, oy + 22, 'F(1, 0) = (1.5, 0): stretch 1.5', size=13, color=BLUE)
    s.text(px + 0.5 * k, oy - k - 34, 'F(0, 1) = (0.5, 1)', size=13, color=ORANGE)
    s.text(px + 0.5 * k, oy - k - 16, 'length 1.118, tilt 26.6°', size=12, color=ORANGE)
    s.text(px + k, 40, 'current: x', size=14, weight='bold')
    s.text(px + k, 62, 'area det F = 1.5', size=12, color=GREY)
    s.save('cm-configurations.svg', OUT)


# ---------- lesson 04: rigid rotation and the strain measures
def rigid_rotation():
    th = math.radians(30)
    c, sn = math.cos(th), math.sin(th)
    F = [[c, -sn], [sn, c]]
    C = [[sum(F[k][i] * F[k][j] for k in range(2)) for j in range(2)] for i in range(2)]
    E = [[(C[i][j] - (i == j)) / 2 for j in range(2)] for i in range(2)]
    eps = [[(F[i][j] + F[j][i]) / 2 - (i == j) for j in range(2)] for i in range(2)]
    assert all(abs(E[i][j]) < 1e-12 for i in range(2) for j in range(2))
    close(eps[0][0], -0.134)
    assert abs(eps[0][1]) < 1e-12
    s = Svg(760, 320, 'A unit square turned 30° as a rigid body, with no stretching at all. The Green–Lagrange strain '
                      'E = ½(FᵀF − I) is exactly zero. The small-strain measure ε = ½(F + Fᵀ) − I gives ε₁₁ = ε₂₂ = '
                      'cos 30° − 1 = −0.134, a false 13.4% shortening, because it is only valid for small rotations')
    k = 120
    ox, oy = 150, 260
    poly(s, [(ox, oy), (ox + k, oy), (ox + k, oy - k), (ox, oy - k)], GREY, 'none')
    pts = [(ox + k * (c * a - sn * b), oy - k * (sn * a + c * b)) for a, b in ((0, 0), (1, 0), (1, 1), (0, 1))]
    poly(s, pts, BLUE, '#dbeafe')
    s.path(f'M {ox + 60:.1f} {oy:.1f} A 60 60 0 0 0 {ox + 60 * c:.1f} {oy - 60 * sn:.1f}', RED, width=2)
    s.text(ox + 72, oy - 14, '30°', size=13, color=RED, anchor='start')
    s.text(ox + 40, 40, 'turned 30°, not stretched', size=14, weight='bold')
    lines = [('Green–Lagrange: E = ½(FᵀF − I)', INK, 'bold'), ('FᵀF = I, so E = 0  ✓', GREEN, 'normal'), ('', INK, 'normal'),
             ('small strain: ε = ½(F + Fᵀ) − I', INK, 'bold'), ('ε₁₁ = ε₂₂ = cos 30° − 1 = −0.134  ✗', RED, 'normal'),
             ('a 13.4% shortening that is not there', RED, 'normal'), ('', INK, 'normal'),
             ('a strain measure must be zero', GREY, 'normal'), ('for every rigid-body motion', GREY, 'normal')]
    for i, (t, col, wt) in enumerate(lines):
        s.text(400, 70 + 26 * i, t, size=14, color=col, weight=wt, anchor='start')
    s.save('cm-rigid-rotation.svg', OUT)


def strain_compare():
    eng = lambda l: l - 1
    green = lambda l: (l * l - 1) / 2
    log = math.log
    close(green(1.1), 0.105)
    close(log(1.1), 0.0953)
    close(green(2), 1.5)
    close(log(2), 0.693)
    close(green(0.5), -0.375)
    close(log(0.5), -0.693)
    s = Svg(760, 360, 'Three strain measures for a bar stretched to λ times its length, from λ = 0.5 to 2. Near λ = 1 they '
                      'agree: at λ = 1.1 engineering strain is 0.100, Green–Lagrange 0.105 and log strain 0.095. At λ = 2 '
                      'they are 1, 1.5 and 0.693; at λ = 0.5 they are −0.5, −0.375 and −0.693. Only the log strain treats '
                      'doubling and halving symmetrically')
    p = Plot(s, 80, 30, 470, 270, 0.5, 2.0, -0.8, 1.6)
    p.axes([0.5, 1.0, 1.5, 2.0], [-0.5, 0, 0.5, 1.0, 1.5], 'stretch λ = new length / old length', 'strain',
           xfmt=lambda v: f'{v:.1f}', yfmt=lambda v: f'{v:g}')
    xs = [0.5 + 0.01 * i for i in range(151)]
    for f, col in ((eng, BLUE), (green, ORANGE), (log, GREEN)):
        p.curve([(x, f(x)) for x in xs], col)
        for x in (0.5, 1.1, 2.0):
            p.dot(x, f(x), col)
    for i, (t, col) in enumerate((('engineering: λ − 1', BLUE), ('Green–Lagrange: (λ² − 1)/2', ORANGE),
                                  ('log (true): ln λ', GREEN))):
        s.rect(575, 60 + 28 * i, 16, 5, col)
        s.text(598, 66 + 28 * i, t, size=13, anchor='start')
    rows = ['λ = 1.1: 0.100, 0.105, 0.095', 'λ = 2:   1.000, 1.500, 0.693', 'λ = 0.5: −0.500, −0.375, −0.693']
    for i, t in enumerate(rows):
        s.text(575, 175 + 24 * i, t, size=12, anchor='start', color=GREY)
    s.save('cm-strain-compare.svg', OUT)


# ---------- lesson 05: traction and Mohr's circle for sigma = [[50, 20], [20, -10]] MPa
SIG = [[50.0, 20.0], [20.0, -10.0]]


def traction():
    n = (0.6, 0.8)
    t = (SIG[0][0] * n[0] + SIG[0][1] * n[1], SIG[1][0] * n[0] + SIG[1][1] * n[1])
    close(t[0], 46)
    close(t[1], 4)
    tn = t[0] * n[0] + t[1] * n[1]
    ts = math.sqrt(t[0] ** 2 + t[1] ** 2 - tn ** 2)
    close(tn, 30.8)
    close(ts, 34.4)
    s = Svg(760, 340, 'Cauchy\'s theorem t = σn for σ = [[50, 20], [20, −10]] MPa on a cut whose unit normal is n = (0.6, 0.8). '
                      'The traction on the cut is t = (46, 4) MPa. It splits into a normal part t · n = 30.8 MPa, pulling '
                      'the cut open, and a shear part of 34.4 MPa along the cut')
    cx, cy, sc = 220, 200, 3.0
    tx, ty = -n[1], n[0]
    s.line(cx - 150 * tx, cy + 150 * ty, cx + 150 * tx, cy - 150 * ty, color=INK, width=3)
    s.text(cx - 140 * tx + 10, cy + 140 * ty + 18, 'cut plane', size=12, color=GREY, anchor='start')
    bx, by = cx + 90 * tx, cy - 90 * ty
    arrow(s, bx, by, bx + 55 * n[0], by - 55 * n[1], GREY, 2)
    s.text(bx + 55 * n[0] - 4, by - 55 * n[1] - 8, 'unit normal n = (0.6, 0.8)', size=12, color=GREY, anchor='end')
    arrow(s, cx, cy, cx + sc * t[0], cy - sc * t[1], RED, 3)
    s.text(cx + sc * t[0] + 8, cy - sc * t[1] + 4, 't = (46, 4)', size=13, color=RED, weight='bold', anchor='start')
    arrow(s, cx, cy, cx + sc * tn * n[0], cy - sc * tn * n[1], BLUE, 2.4)
    s.text(cx + sc * tn * n[0] - 8, cy - sc * tn * n[1] - 6, 'normal 30.8', size=12, color=BLUE, anchor='end')
    sh = (t[0] - tn * n[0], t[1] - tn * n[1])
    ox_, oy_ = -10 * n[0], 10 * n[1]
    arrow(s, cx + ox_, cy + oy_, cx + ox_ + sc * sh[0], cy + oy_ - sc * sh[1], ORANGE, 2.4)
    s.text(cx + ox_ + sc * sh[0] - 14, cy + oy_ - sc * sh[1] + 6, 'shear 34.4', size=12, color=ORANGE, anchor='end')
    lines = ['tᵢ = σᵢⱼnⱼ', 't₁ = 50(0.6) + 20(0.8) = 46', 't₂ = 20(0.6) − 10(0.8) = 4', '',
             'normal: t · n = 27.6 + 3.2 = 30.8 MPa', 'shear: √(46² + 4² − 30.8²) = 34.4 MPa']
    for i, t_ in enumerate(lines):
        s.text(450, 80 + 28 * i, t_, size=14, anchor='start', weight='bold' if i == 0 else 'normal')
    s.save('cm-traction.svg', OUT)


def mohr():
    sx, sy, txy = SIG[0][0], SIG[1][1], SIG[0][1]
    c = (sx + sy) / 2
    r = math.hypot((sx - sy) / 2, txy)
    s1, s2 = c + r, c - r
    thp = math.degrees(math.atan2(2 * txy, sx - sy)) / 2
    close(c, 20)
    close(r, 36.06)
    close(s1, 56.06)
    close(s2, -16.06)
    close(thp, 16.85)
    close(s1 + s2, sx + sy)
    close(s1 * s2, sx * sy - txy ** 2)
    s = Svg(760, 440, 'Mohr\'s circle for σ = [[50, 20], [20, −10]] MPa. The points (50, 20) and (−10, −20) lie on a circle '
                      'with centre 20 MPa and radius 36.06 MPa. Where it crosses the axis are the principal stresses, '
                      '56.06 and −16.06 MPa; the principal axes are turned 16.8° from x₁. The top of the circle is the '
                      'largest shear, 36.06 MPa')
    p = Plot(s, 80, 30, 400, 360, -30, 70, -45, 45)
    p.axes([-20, 0, 20, 40, 60], [-40, -20, 0, 20, 40], 'normal stress (MPa)', 'shear (MPa)')
    p.curve([(c + r * math.cos(a / 100), r * math.sin(a / 100)) for a in range(0, 629)], BLUE)
    p.curve([(sx, txy), (sy, -txy)], GREY, width=1.5, dash='5 4')
    for (x, y), col in (((sx, txy), INK), ((sy, -txy), INK), ((s1, 0), RED), ((s2, 0), RED), ((c, 0), GREY), ((c, r), ORANGE)):
        p.dot(x, y, col)
    rows = [('centre = (50 + (−10))/2 = 20', INK), ('radius = √(30² + 20²) = 36.06', INK), ('', INK),
            ('σ₁ = 20 + 36.06 = 56.06 MPa', RED), ('σ₂ = 20 − 36.06 = −16.06 MPa', RED),
            ('tan 2θ = 2(20)/60, θ = 16.8°', INK), ('largest shear = radius = 36.06', ORANGE), ('', INK),
            ('check: σ₁ + σ₂ = 40 = 50 − 10', GREY), ('σ₁σ₂ = −900 = 50(−10) − 20²', GREY)]
    for i, (t, col) in enumerate(rows):
        s.text(510, 50 + 26 * i, t, size=13, color=col, anchor='start')
    s.save('cm-mohr.svg', OUT)


if __name__ == '__main__':
    for f in (products, configurations, rigid_rotation, strain_compare, traction, mohr):
        f()
    print('continuum core: all numbers asserted, pictures drawn')
