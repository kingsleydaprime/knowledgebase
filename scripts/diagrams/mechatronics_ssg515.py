"""Check every number in the SSG 515 mock exams 1 to 3 and draw their answer pictures.

    python3 scripts/diagrams/mechatronics_ssg515.py      # run from the vault root

Output: mechatronics/images/ssg515-mN-*.svg. The arm maths comes from mechatronics_robotics.py.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from svgkit import INK, Svg  # noqa: E402
from mechatronics_robotics import (BLUE, GREEN, GREY, LIGHT, LINKFILL, ORANGE, OUT, PURPLE, RED, T, arrow,  # noqa: E402
                                   base_mark, det2, draw_arm, fk, frame, inv, jac, mul, mv, polyline, step, target, urep)

G = 9.81
BASE = [(0.0, 0.0), (1.0, 0.0), (0.5, 0.866)]
rad, deg = math.radians, math.degrees


def eq(got, want, tol=6e-4):
    """Compare numbers or nested lists; tol is absolute, about half the last quoted digit."""
    if isinstance(want, (list, tuple)):
        assert len(got) == len(want), (got, want)
        for a, b in zip(got, want):
            eq(a, b, tol)
    else:
        assert abs(got - want) <= tol, (got, want)


def jabs(l, q):
    """Jacobian for independent (absolute) angles in degrees: one column per link or leg."""
    return [[-a * math.sin(rad(t)) for a, t in zip(l, q)], [a * math.cos(rad(t)) for a, t in zip(l, q)]]


def gram(J):
    return mul(J, T(J))


def legs(l, q):
    tips = [(b[0] + a * math.cos(rad(t)), b[1] + a * math.sin(rad(t))) for a, t, b in zip(l, q, BASE)]
    return tips, [sum(p[k] for p in tips) / 3 for k in (0, 1)]


def min_norm(J, xd):
    v = mv(inv(gram(J)), xd)
    return v, mv(T(J), v)


def null_part(J, z):
    _, along = min_norm(J, mv(J, z))
    return [a - b for a, b in zip(z, along)]


def rss_worst(J, dq=0.01):
    return [dq * math.sqrt(sum(a * a for a in r)) for r in J], [dq * sum(abs(a) for a in r) for r in J]


def checks_mock1():
    # Q1: transpose step
    l, xd = (1.6, 1.2, 0.8), (2.4, 1.8)
    q, e, dq, J = step('JT', l, (0, 0, 0), xd, alpha=0.05)
    eq(sum(l), 3.6), eq(math.hypot(*xd), 3.0), eq(e, (-1.2, 1.8)), eq(math.hypot(*e), 2.163)
    eq(J, [[0, 0, 0], [3.6, 2.0, 0.8]]), eq(mv(T(J), e), (6.48, 3.6, 1.44)), eq(dq, (0.324, 0.18, 0.072))
    (x, y), _ = fk(l, q)
    err = math.hypot(xd[0] - x, xd[1] - y)
    eq((x, y), (3.238, 1.525)), eq(err, 0.883), eq(100 * (1 - err / 2.163333), 59, 0.5)
    # Q2: manipulability, null space
    eq(1.8 * math.sin(rad(60)), 1.559), eq(1.8 * math.sin(rad(10)), 0.313)
    J = [[-1, -1, 0], [1, 0, 1]]
    eq(gram(J), [[2, -1], [-1, 2]]), eq(mv(J, (0, 3, 0)), (-3, 0))
    v, along = min_norm(J, (-3, 0))
    eq(v, (-2, -1)), eq(along, (1, 2, -1)), eq(null_part(J, (0, 3, 0)), (-1, 1, 1)), eq(mv(J, (-1, 1, 1)), (0, 0))
    # Q3: performance
    l, q = (1.0, 0.8, 0.5), (90, 60, 0)
    eq(sum(l), 2.3), eq(0.5 * math.pi * 2.3 ** 2, 8.31, 0.005)
    J = jabs(l, q)
    eq(sum(a * math.cos(rad(t)) for a, t in zip(l, q)), 0.9), eq(sum(a * math.sin(rad(t)) for a, t in zip(l, q)), 1.693)
    eq(J, [[-1, -0.693, 0], [0, 0.4, 0.5]]), eq(gram(J), [[1.48, -0.277], [-0.277, 0.41]])
    eq(det2(gram(J)), 0.530), eq(math.sqrt(det2(gram(J))), 0.728)
    rss, worst = rss_worst(J)
    eq(rss, (0.0122, 0.0064), 6e-5), eq(worst, (0.0169, 0.0090), 6e-5)
    # Q4: three legs
    l, q, xd = (1.0, 0.8, 1.2), (60, 120, 30), (0.6, 0.9)
    tips, c = legs(l, q)
    eq(tips, [(0.5, 0.866), (0.6, 0.693), (1.539, 1.466)]), eq(c, (0.880, 1.008))
    J = jabs(l, q)
    eq(J, [[-0.866, -0.693, -0.6], [0.5, -0.4, 1.039]]), eq(gram(J), [[1.59, -0.779], [-0.779, 1.49]])
    eq(det2(gram(J)), 1.762), eq(math.sqrt(det2(gram(J))), 1.327)
    v, qd = min_norm(J, xd)
    eq(v, (0.906, 1.078)), eq(qd, (-0.245, -1.059, 0.577)), eq(mv(J, qd), xd)
    # Q5: dynamics
    m, a = 1.5, 0.8
    eq(-3 * G / (2 * a), -18.39, 0.005), eq(3 / (m * a * a), 3.125), eq(math.sqrt(3 * G / (2 * a)), 4.29, 0.005)
    J = jac((1, 1), (rad(90), rad(-90)))
    eq(J, [[-1, 0], [1, 1]]), eq(mv(T(J), (5, -12)), (-17, -12))
    # Q6: grasp, field, limits, compliance
    P, F = [(0.1, 0), (-0.06, 0.08), (0, -0.12)], (9, 11, 12)
    eq([math.hypot(*p) for p in P], (0.10, 0.10, 0.12)), eq(sum(f * math.hypot(*p) for p, f in zip(P, F)), 3.44)
    eq(math.hypot(4, 3) / 0.5, 10), eq(abs(4 * 0.5 - 3 * 2) / 5, 0.8)
    eq(math.hypot(3 - 2.2, 0), 0.8), eq(urep(0.8, 4, 1.2), 0.347), eq(0.5 * 2 * ((5 - 2.2) ** 2 + (4 - 1.5) ** 2), 14.09)
    h1, h2 = fk((1, 1), (rad(25), rad(70)))[0], fk((1, 1), (rad(95), rad(-70)))[0]
    eq(h1, h2, 1e-9)
    eq(400 * 0.015 + 25 * 0.04, 7.0)


def checks_mock2():
    # Q1: Newton-Raphson and DLS on a two-link arm
    l, q0, xd = (1.5, 1.0), (0, math.pi / 2), (1.3, 1.2)
    q, e, dq, J = step('NR', l, q0, xd)
    eq(fk(l, q0)[0], (1.5, 1.0)), eq(e, (-0.2, 0.2)), eq(math.hypot(*e), 0.283), eq(J, [[-1, -1], [1.5, 0]])
    eq(det2(J), 1.5), eq(dq, (0.133, 0.067))
    (x, y), _ = fk(l, q)
    eq((x, y), (1.288, 1.179)), eq(math.hypot(xd[0] - x, xd[1] - y), 0.024)
    A = gram(J)
    eq(A, [[2, -1.5], [-1.5, 2.25]])
    A = [[2.25, -1.5], [-1.5, 2.5]]
    eq(det2(A), 3.375), eq(mv(inv(A), e), (-0.0593, 0.0444), 6e-5)
    eq(step('DLS', l, q0, xd, lam=0.5)[2], (0.126, 0.059))
    # Q2: limits and potential field
    d2 = 1.5 ** 2 + 2.0 ** 2
    eq((d2 - 2 ** 2 - 1.5 ** 2) / (2 * 2 * 1.5), 0)
    eq(deg(math.atan2(2, 1.5)), 53.13, 0.005), eq(deg(math.atan2(1.5, 2)), 36.87, 0.005)
    for a, b in ((53.1301 - 36.8699, 90), (53.1301 + 36.8699, -90)):
        eq(fk((2, 1.5), (rad(a), rad(b)))[0], (1.5, 2.0))
    eq(urep(1.0, 4, 2.0), 0.5), eq(0.5 * 4 ** 2, 8)
    rep = lambda r: 4 * (1 / r - 0.5) / r ** 2  # noqa: E731
    eq(rep(1.0), 2.0), eq(rep(0.8), 4.69, 0.005)
    assert rep(1.0) < 4.0 and rep(0.8) > 3.8
    eq(250 * 0.02 + 30 * 0.05, 6.5)
    # Q3: grasping
    W = 1.2 * G
    eq(W, 11.77, 0.005), eq(W / (2 * 0.5), 11.77, 0.005), eq(1.5 * W, 17.66, 0.005)
    P, F = [(0.12, 0.05), (-0.08, 0.06), (0, -0.1)], (10, 14, 12)
    eq([math.hypot(*p) for p in P], (0.13, 0.10, 0.10)), eq(sum(f * math.hypot(*p) for p, f in zip(P, F)), 3.9)
    eq(5 / 3.9, 1.28, 0.005)
    # form-closure picture: four frictionless contacts must balance in force and torque and span all three
    con = FORM
    w = [(n[0], n[1], p[0] * n[1] - p[1] * n[0]) for p, n in con]
    eq([sum(c) for c in zip(*w)], (0, 0, 0), 1e-9)
    (a, b, c), (d, e_, f), (g, h, i) = w[0], w[1], w[2]
    assert abs(a * (e_ * i - f * h) - b * (d * i - f * g) + c * (d * h - e_ * g)) > 0.1
    # Q4: three legs
    tgt, l, q = (1.4, 1.6), (1.1, 0.9, 0.8), (45, 90, 20)
    eq([deg(math.atan2(tgt[1] - b[1], tgt[0] - b[0])) for b in BASE], (48.8, 76.0, 39.2), 0.06)
    dist = [math.hypot(tgt[1] - b[1], tgt[0] - b[0]) for b in BASE]
    eq(dist, (2.126, 1.649, 1.161)), eq([a - b for a, b in zip(dist, l)], (1.03, 0.75, 0.36), 0.006)
    J = jabs(l, q)
    eq(J, [[-0.778, -0.9, -0.274], [0.778, 0, 0.752]]), eq(gram(J), [[1.490, -0.811], [-0.811, 1.170]])
    eq(det2(gram(J)), 1.086)
    v, qd = min_norm(J, (1, 0.5))
    eq(v, (1.451, 1.432)), eq(qd, (-0.014, -1.306, 0.680))
    # Q5: two-link equations, one-link linear model
    def tau(q1, q2, d1, d2, a1, a2):
        c2, s2 = math.cos(q2), math.sin(q2)
        return ((1.7 + c2) * a1 + (0.35 + 0.5 * c2) * a2 - 0.5 * s2 * (2 * d1 * d2 + d2 ** 2)
                + 1.5 * G * math.cos(q1) + 0.5 * G * math.cos(q1 + q2),
                (0.35 + 0.5 * c2) * a1 + 0.35 * a2 + 0.5 * s2 * d1 ** 2 + 0.5 * G * math.cos(q1 + q2))
    eq(tau(0, math.pi / 2, 0, 0, 0, 0), (14.715, 0)), eq(tau(0, math.pi / 2, 1, 2, 0, 0), (10.715, 0.5))
    eq(3 * G / 3, 9.81), eq(3 / (2 * 1.5 ** 2), 0.667), eq(0.66667 / 9.81, 0.0680, 6e-5), eq(deg(0.0680), 3.9, 0.05)
    # Q6: manipulability curve and joint index
    eq([2 * math.sin(rad(t)) for t in (30, 90, 150)], (1, 2, 1)), eq([160 / 0.8, 90 / 0.5, 150 / 0.6], (200, 180, 250))


def checks_mock3():
    # Q1: pseudoinverse step
    l, q0, xd = (1, 1, 1), (0, math.pi / 2, 0), (0.8, 2.2)
    q, e, dq, J = step('JPI', l, q0, xd)
    eq(fk(l, q0)[0], (1, 2)), eq(e, (-0.2, 0.2)), eq(J, [[-2, -2, -1], [1, 0, 0]])
    eq(gram(J), [[9, -2], [-2, 1]]), eq(det2(gram(J)), 5), eq(mv(inv(gram(J)), e), (0.04, 0.28))
    eq(dq, (0.2, -0.08, -0.04)), eq(mv(J, dq), e)
    (x, y), _ = fk(l, q)
    eq((x, y), (0.780, 2.188)), eq(math.hypot(0.8 - x, 2.2 - y), 0.023)
    # Q2: performance
    eq(0.5 * math.pi * 2.8 ** 2, 12.3, 0.05), eq([180 / 1.2, 170 / 1.0, 120 / 0.6], (150, 170, 200))
    J = jabs((1.2, 1.0, 0.6), (120, 45, 0))
    eq(J, [[-1.039, -0.707, 0], [-0.6, 0.707, 0.6]]), eq(gram(J), [[1.58, 0.124], [0.124, 1.22]])
    eq(det2(gram(J)), 1.912), eq(math.sqrt(det2(gram(J))), 1.383)
    rss, worst = rss_worst(J)
    eq(rss, (0.0126, 0.0110), 6e-5), eq(worst, (0.0175, 0.0191), 6e-5)
    # Q3: stretched arm, null-space step
    J = jac((1.0, 0.6, 0.4), (math.pi / 2, 0, 0))
    eq(J, [[-2, -1, -0.4], [0, 0, 0]]), eq(det2(gram(J)), 0)
    grad = [2 * (a - b) for a, b in zip((0.9, 0.1, 0.6), (0.6, 0.4, 0.6))]
    eq(grad, (0.6, -0.6, 0))
    J, z = [[-1, -1, 0], [0, 1, 1]], [-0.5 * g for g in grad]
    eq(z, (-0.3, 0.3, 0)), eq(gram(J), [[2, -1], [-1, 2]]), eq(mv(J, z), (0, 0.3))
    v, along = min_norm(J, (0, 0.3))
    eq(v, (0.1, 0.2)), eq(along, (-0.1, 0.1, 0.2)), eq(null_part(J, z), (-0.2, 0.2, -0.2)), eq(mv(J, (-0.2, 0.2, -0.2)), (0, 0))
    # Q4: three legs
    tips, c = legs(M3L, M3Q)
    eq(tips, [(0.579, 0.689), (0.658, 0.940), (1.252, 0.592)]), eq(c, (0.829, 0.741))
    J = jabs(M3L, M3Q)
    eq(J, [[-0.689, -0.940, 0.274], [0.579, -0.342, 0.752]]), eq(gram(J), [[1.433, 0.128], [0.128, 1.017]])
    eq(det2(gram(J)), 1.441)
    v, qd = min_norm(J, (0.5, 1))
    eq(v, (0.264, 0.950)), eq(qd, (0.368, -0.573, 0.787))
    # Q5: dynamics
    eq(2.5 * 1.2 ** 2 / 3 * 2, 2.4), eq(0.5 * 2.5 * G * 1.2 * math.sin(rad(40)), 9.46, 0.005)
    eq(2.4 + 0.5 * 2.5 * G * 1.2 * math.sin(rad(40)), 11.9, 0.05)
    J = jac((1.0, 0.8), (rad(30), rad(-30)))
    eq(J, [[-0.5, 0], [1.666, 0.8]]), eq(mv(T(J), (0, 20)), (33.3, 16.0), 0.05)
    w = math.sqrt(3 * G / (2 * 0.6))
    eq(w, 4.95, 0.005), eq(2 * math.pi / w, 1.27, 0.005)
    # Q6: grasp, field, compliance, reach
    F, r = (9, 12, 10), (0.04, 0.05, 0.03)
    eq([a * b for a, b in zip(F, r)], (0.36, 0.60, 0.30)), eq(1.5 / 1.26, 1.19, 0.005)
    eq(2.4 * G * 0.05, 1.18, 0.005)
    eq(math.hypot(0.6, 0.8), 1), eq(urep(1.0, 50, 2.0), 6.25), eq(-3.6 * 0.8 + 4.8 * 0.6, 0)
    eq(300 * 0.02 + 15 * 0.1, 7.5), eq(3000 * 0.02 + 15 * 0.1, 61.5)
    eq(math.hypot(1.5, 1.6), 2.193), eq(deg(math.atan2(1.6, 1.5)), 46.8, 0.06)


M3L, M3Q = (0.9, 1.0, 0.8), (50, 110, -20)
# contact point and inward push on a 2 x 2 square: they block sliding and turning both ways
FORM = [((0.5, -1), (0, 1)), ((-0.5, 1), (0, -1)), ((-1, 0.5), (1, 0)), ((1, -0.5), (-1, 0))]


def m1_step():
    l, xd = (1.6, 1.2, 0.8), (2.4, 1.8)
    s = Svg(560, 330, 'The arm before and after one Jacobian-transpose step. Grey: straight along the x-axis with its hand at '
                      '(3.6, 0). Blue: bent upwards with its hand at (3.24, 1.52). The red target is at (2.4, 1.8)')
    P = frame(s, 50, 285, 115, (0, 4), (0, 2))
    draw_arm(s, P, fk(l, (0, 0, 0))[1], color=GREY, opacity=0.5)
    draw_arm(s, P, fk(l, (0.324, 0.18, 0.072))[1])
    base_mark(s, P)
    target(s, P, *xd)
    a, b = P(*xd), P(3.238, 1.525)
    s.line(b[0], b[1], a[0], a[1], color=ORANGE, width=2, dash='5 4')
    s.text(a[0] - 14, a[1] - 12, 'target (2.4, 1.8)', size=12, color=RED, anchor='end', weight='bold')
    s.text(b[0] + 8, b[1] - 10, '(3.24, 1.52)', size=12, color=BLUE, anchor='start', weight='bold')
    s.text(P(3.6, 0)[0], P(3.6, 0)[1] - 14, 'start (3.6, 0)', size=12, color=GREY, weight='bold')
    s.text(a[0] + 62, a[1] - 2, 'error left 0.883 m', size=11.5, color=ORANGE, anchor='start')
    s.save('ssg515-m1-step.svg', OUT)


def m2_two_poses():
    s = Svg(480, 380, 'Two poses of the same arm reaching (1.5, 2.0). Blue: shoulder at 16.3 degrees, elbow bent +90 degrees. '
                      'Grey dashed: shoulder at 90 degrees, elbow bent -90 degrees, which breaks the shoulder limit of 60 degrees')
    P = frame(s, 80, 330, 125, (0, 3), (0, 2))
    good, bad = fk((2, 1.5), (rad(16.26), rad(90)))[1], fk((2, 1.5), (rad(90), rad(-90)))[1]
    polyline(s, [P(*p) for p in bad], GREY, 5, dash='9 6')
    draw_arm(s, P, good)
    base_mark(s, P)
    # the shoulder limit
    x, y = P(0, 0)
    s.line(x, y, x + 235 * math.cos(rad(60)), y - 235 * math.sin(rad(60)), color=RED, width=1.4, dash='4 4')
    s.text(x + 245 * math.cos(rad(60)) + 6, y - 232 * math.sin(rad(60)), 'limit 60°', size=11.5, color=RED, anchor='start')
    target(s, P, 1.5, 2.0)
    s.text(P(1.5, 2)[0] + 14, P(1.5, 2)[1] - 12, '(1.5, 2.0)', size=12, color=RED, anchor='start', weight='bold')
    s.text(P(2.05, 0.5)[0], P(2.05, 0.5)[1], 'allowed: (16.3°, 90°)', size=12, color=BLUE, anchor='start', weight='bold')
    s.text(P(0.05, 2.17)[0], P(0.05, 2.17)[1], 'rejected: (90°, −90°)', size=12, color=GREY, anchor='start', weight='bold')
    s.save('ssg515-m2-limits.svg', OUT)


def m2_stall():
    s = Svg(600, 220, 'A robot on a straight line to its goal with an obstacle on that line. At the stall point the green pull '
                      'to the goal and the red push from the obstacle are equal and opposite')
    y = 110
    s.line(50, y, 545, y, color=GREY, width=1.4, dash='5 5')
    s.add(f'<circle cx="330" cy="{y}" r="95" fill="{RED}" fill-opacity="0.07" stroke="{RED}" stroke-width="1.2" stroke-dasharray="5 4"/>')
    s.circle(330, y, 24, INK)
    s.text(330, y + 45, 'obstacle', size=12, weight='bold')
    s.text(330, y + 78, 'push acts inside r₀', size=11.5, color=RED)
    s.circle(265, y, 9, BLUE)
    arrow(s, 277, y - 16, 303, y - 16, color=GREEN)
    arrow(s, 253, y - 16, 227, y - 16, color=RED)
    s.text(290, y - 28, 'pull', size=11.5, color=GREEN, weight='bold')
    s.text(240, y - 28, 'push', size=11.5, color=RED, weight='bold')
    s.text(170, y + 32, 'robot stalls here', size=12, color=BLUE, weight='bold')
    s.circle(60, y, 5, GREY)
    s.text(60, y - 14, 'start', size=12, color=GREY)
    s.circle(545, y, 8, GREEN)
    s.text(545, y - 16, 'goal', size=12, color=GREEN, weight='bold')
    s.save('ssg515-m2-stall.svg', OUT)


def m2_closure():
    s = Svg(620, 300, 'Left, force closure: two fingers press a block from exactly opposite sides, and the line joining the contacts '
                      'lies inside both friction cones. Right, form closure: four frictionless contacts trap a square so it can '
                      'neither slide nor turn')
    # force closure
    s.rect(105, 90, 110, 90, LINKFILL, stroke=INK, width=1.5)
    for x, d in ((105, 1), (215, -1)):
        s.add(f'<polygon points="{x},{135} {x + d * 45},{135 - 20} {x + d * 45},{135 + 20}" fill="{ORANGE}" fill-opacity="0.45" stroke="{ORANGE}"/>')
        arrow(s, x - d * 60, 135, x - d * 3, 135, color=BLUE, width=3)
        s.text(x - d * 40, 122, 'N', size=13, color=BLUE, weight='bold')
    s.line(105, 135, 215, 135, color=INK, width=1.2, dash='4 3')
    s.text(160, 215, 'Force closure', size=14, weight='bold')
    s.text(160, 235, '2 contacts, needs friction', size=12)
    s.text(160, 72, 'friction cones', size=11.5, color=ORANGE, weight='bold')
    # form closure
    cx, cy, k = 460, 135, 45
    s.rect(cx - k, cy - k, 2 * k, 2 * k, LINKFILL, stroke=INK, width=1.5)
    for (px, py), (nx, ny) in FORM:
        x, y = cx + px * k, cy - py * k
        arrow(s, x - nx * 40, y + ny * 40, x - nx * 2, y - ny * -2, color=GREEN, width=3)
    s.text(cx, 215 + 20, 'Form closure', size=14, weight='bold')
    s.text(cx, 235 + 20, '4 contacts, no friction needed', size=12)
    s.save('ssg515-m2-closure.svg', OUT)


def m2_curve():
    s = Svg(560, 330, 'Manipulability w against elbow angle from 0 to 180 degrees: a half sine wave, zero at 0 and 180 degrees, '
                      '1.0 at 30 and 150 degrees, and its highest value 2.0 at 90 degrees')
    X, Y = (lambda t: 70 + t * 2.5), (lambda w: 270 - w * 100)
    for w in (0, 1, 2):
        s.line(X(0), Y(w), X(180), Y(w), color=LIGHT, width=1)
        s.text(X(0) - 10, Y(w) + 4, w, size=11, color=GREY, anchor='end')
    for t in (0, 30, 90, 150, 180):
        s.line(X(t), Y(0), X(t), Y(0) + 5, width=1)
        s.text(X(t), Y(0) + 20, f'{t}°', size=11, color=GREY)
    s.line(X(0), Y(0), X(180), Y(0)), s.line(X(0), Y(0), X(0), Y(2.25))
    polyline(s, [(X(t), Y(2 * math.sin(rad(t)))) for t in range(181)], BLUE, 3)
    for t, w, lab in ((30, 1, '1.0'), (90, 2, 'best: 2.0'), (150, 1, '1.0')):
        s.circle(X(t), Y(w), 5, ORANGE)
        s.text(X(t), Y(w) - 12, lab, size=12, color=ORANGE, weight='bold')
    s.text(X(8), Y(0) - 8, 'stretched', size=11.5, color=RED, anchor='start')
    s.text(X(172), Y(0) - 8, 'folded', size=11.5, color=RED, anchor='end')
    s.text(X(90), 315, 'elbow angle θ₂', size=12), s.text(30, Y(2.25), 'w (m²)', size=12)
    s.save('ssg515-m2-curve.svg', OUT)


def m3_legs():
    s = Svg(520, 370, 'Three legs from anchors (0, 0), (1, 0) and (0.5, 0.866). Leg 1 points up right to (0.579, 0.689), leg 2 up left '
                      'to (0.658, 0.940), leg 3 down right to (1.252, 0.592). The centroid of the tips is (0.829, 0.741)')
    P = frame(s, 60, 320, 260, (0, 1.5), (0, 1), grid=0.5)
    tips, c = legs(M3L, M3Q)
    cx, cy = P(*c)
    for t in tips:
        x, y = P(*t)
        s.line(x, y, cx, cy, color=ORANGE, width=1.4, dash='4 3')
    for i, (b, t, col) in enumerate(zip(BASE, tips, (BLUE, GREEN, PURPLE)), 1):
        base_mark(s, P, *b)
        draw_arm(s, P, [b, t], color=col, width=5)
    for (x, y), lab, col, an in (((0.17, 0.33), 'leg 1, 50°', BLUE, 'end'), ((0.93, 0.33), 'leg 2, 110°', GREEN, 'start'),
                                 ((0.98, 0.75), 'leg 3, −20°', PURPLE, 'start')):
        a, b = P(x, y)
        s.text(a, b, lab, size=12, color=col, anchor=an, weight='bold')
    s.circle(cx, cy, 7, ORANGE, stroke=INK)
    s.text(cx + 8, cy + 50, '(0.829, 0.741)', size=12, color=ORANGE, anchor='start', weight='bold')
    s.save('ssg515-m3-legs.svg', OUT)


def m3_lever():
    s = Svg(560, 330, 'An arm with its upper link at 30 degrees and its forearm level, pushing up at the hand. The upward force is '
                      '1.666 m sideways from the shoulder and 0.8 m sideways from the elbow')
    P = frame(s, 60, 220, 220, (0, 2), (0, 0.5), grid=0.5, labels=False)
    pts = fk((1.0, 0.8), (rad(30), rad(-30)))[1]
    draw_arm(s, P, pts)
    base_mark(s, P)
    (sx, sy), (ex, ey), (hx, hy) = [P(*p) for p in pts]
    arrow(s, hx, hy, hx, hy - 75, color=RED, width=3)
    s.text(hx + 10, hy - 55, 'F = 20 N', size=12.5, color=RED, anchor='start', weight='bold')
    s.line(hx, hy, hx, sy + 85, color=GREY, width=1, dash='4 4')
    s.line(ex, ey, ex, sy + 40, color=GREY, width=1, dash='4 4'), s.line(sx, sy + 14, sx, sy + 85, color=GREY, width=1, dash='4 4')
    for x0, yy, lab, col in ((ex, sy + 38, '0.8 m from the elbow', GREEN), (sx, sy + 80, '1.666 m from the shoulder', ORANGE)):
        m = (x0 + hx) / 2
        arrow(s, m, yy, hx - 1, yy, color=col, width=2), arrow(s, m, yy, x0 + 1, yy, color=col, width=2)
        s.text(m, yy - 7, lab, size=12, color=col, weight='bold')
    s.text(sx - 6, sy - 14, 'shoulder', size=12, anchor='middle'), s.text(ex, ey - 14, 'elbow', size=12)
    s.save('ssg515-m3-lever.svg', OUT)


def m3_compliance():
    s = Svg(560, 270, 'A robot hand joined to its desired position by a spring K and a damper B side by side. A raised table holds the '
                      'hand above the desired position, so the spring is squeezed')
    s.rect(60, 175, 440, 14, GREY, opacity=0.5)
    s.text(490, 207, 'table, higher than the model says', size=11.5, color=GREY, anchor='end')
    s.rect(200, 145, 160, 30, LINKFILL, stroke=INK, width=1.5)
    s.text(280, 165, 'hand (actual x)', size=12, weight='bold')
    zig = [(235, 50), (235, 62)] + [(225 if i % 2 else 245, 70 + i * 9) for i in range(6)] + [(235, 128), (235, 145)]
    polyline(s, zig, BLUE, 2.4)
    s.text(212, 98, 'K', size=15, color=BLUE, weight='bold', anchor='end')
    s.line(325, 50, 325, 88, color=GREEN, width=2.4), s.line(313, 88, 337, 88, color=GREEN, width=3)
    polyline(s, [(309, 74), (309, 110), (341, 110), (341, 74)], GREEN, 2.4)
    s.line(325, 110, 325, 145, color=GREEN, width=2.4)
    s.text(352, 98, 'B', size=15, color=GREEN, weight='bold', anchor='start')
    s.rect(200, 40, 160, 10, ORANGE)
    s.text(280, 28, 'commanded by the controller', size=12, color=ORANGE, weight='bold')
    s.line(100, 235, 460, 235, color=ORANGE, width=1.6, dash='6 4')
    s.text(280, 254, 'desired position, below the table top', size=12, color=ORANGE)
    arrow(s, 150, 160, 150, 130, color=RED, width=3)
    s.text(140, 142, 'contact force F', size=12, color=RED, anchor='end', weight='bold')
    s.save('ssg515-m3-compliance.svg', OUT)


def main():
    checks_mock1(), checks_mock2(), checks_mock3()
    print('SSG 515 mocks 1-3: every number checked')
    m1_step(), m2_two_poses(), m2_stall(), m2_closure(), m2_curve(), m3_legs(), m3_lever(), m3_compliance()


if __name__ == '__main__':
    main()
