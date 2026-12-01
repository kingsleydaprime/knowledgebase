"""Draw the pictures for mathematics Vectors 1-4 as small SVG files.

    python3 scripts/diagrams/maths_vectors.py      # run from the vault root

Every picture is computed from the formula the lesson teaches (B - A, the line
P(t) = A + t(B - A), the dot and cross products, projection, Cauchy-Schwarz,
cosine similarity), and each one asserts the lesson's worked numbers before it
draws, so a picture can't disagree with the text.
Output: mathematics/images/*.svg. vec-ray-wall.svg and vec-cross-normal.svg
are also written to computer-graphics/images/, because the graphics lessons
use them too; barycentric-weights.svg is drawn by computer_graphics.py and
copied here for Vectors 2.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from svgkit import INK, PIX, TRUE, ACCENT  # noqa: E402
import computer_graphics  # noqa: E402
from computer_graphics import Axes, ORANGE, OUT as CG_OUT  # noqa: E402
from cg_vectors_curves import (sub, add, scale, length, dot, cross, line_point, close,  # noqa: E402
                               varrow, new_svg, sarrow, GREY, PURPLE)

OUT = os.path.join('mathematics', 'images')
SHARED_WITH_CG = {'vec-ray-wall.svg', 'vec-cross-normal.svg'}

A0, B0 = (1, 2), (4, 6)


def save(s, name):
    s.save(name, OUT)
    if name in SHARED_WITH_CG:
        s.save(name, CG_OUT)


# ---------- Vectors 1-3: moved from the computer-graphics vectors lessons ----------

def vec_a_to_b():
    ab = sub(B0, A0)
    assert ab == (3, 4) and length(ab) == 5
    ang = math.degrees(math.atan2(ab[1], ab[0]))
    assert round(ang, 1) == 53.1
    s = new_svg(470, 360, 'The vector from A (1, 2) to B (4, 6) is B minus A = (3, 4): 3 across and 4 up. '
                          'Its length is 5 by Pythagoras and it makes about 53.1 degrees with the x-axis')
    A = Axes(s, 50, 315, 42, (0, 9), (0, 7))
    A.seg(A0, (4, 2), ORANGE, 2, '6 4')
    A.seg((4, 2), B0, ACCENT, 2, '6 4')
    varrow(A, A0, B0, TRUE, 2.8)
    A.dot(A0, INK)
    A.dot(B0, INK)
    A.label(A0, 'A (1, 2)  tail', -10, -6, anchor='end', weight='bold')
    A.label(B0, 'B (4, 6)  head', 10, 4, weight='bold')
    A.label((2.5, 2), 'x₂ − x₁ = 3', 0, 20, ORANGE, 'middle', 12, 'bold')
    A.label((4, 4), 'y₂ − y₁ = 4', 8, 4, ACCENT, 'start', 12, 'bold')
    A.label((2.5, 4), '|AB| = 5', -14, -4, TRUE, 'end', 12, 'bold')
    A.label(A0, 'θ ≈ 53.1°', 34, -6, INK, 'start', 11)
    s.text(235, 350, 'AB = B − A = (4 − 1, 6 − 2) = (3, 4). Head minus tail.', 12)
    save(s, 'vec-a-to-b.svg')


def vec_point_vs_vector():
    v = (3, 4)
    starts = [(1, 2), (6, 0), (0, 0)]
    ends = [add(p, v) for p in starts]
    assert ends == [(4, 6), (9, 4), (3, 4)]
    s = new_svg(560, 380, 'The same vector (3, 4), meaning 3 right and 4 up, drawn from three starting points: '
                          'from (1, 2) it lands on (4, 6), from (6, 0) on (9, 4), and from the origin on (3, 4), '
                          'which is why a vector from the origin looks like a point')
    A = Axes(s, 50, 330, 38, (-1, 10), (-1, 7))
    cols = (TRUE, PIX, ACCENT)
    for p, q, c in zip(starts, ends, cols):
        varrow(A, p, q, c, 2.6)
        A.dot(p, INK, 4)
        A.label(p, f'start {p}', 8, 4, c, 'start', 11, 'bold')
        A.label(q, f'lands on {q}', 6, -6, c, 'start', 11, 'bold')
    s.text(280, 22, 'One journey, (3, 4) = "3 right, 4 up", from three different starts', 12, weight='bold')
    s.text(280, 370, 'From the origin (green) the vector and the point it lands on have the same numbers.', 11)
    save(s, 'vec-point-vs-vector.svg')


def vec_ab_vs_ba():
    ab, ba = sub(B0, A0), sub(A0, B0)
    assert ba == (-3, -4) and ba == scale(-1, ab)
    s = new_svg(560, 330, 'AB = B minus A = (3, 4) points from A to B; BA = A minus B = (minus 3, minus 4) points '
                          'from B back to A. Same length 5, opposite direction')
    for k, (p, q, name, val, c) in enumerate(((A0, B0, 'AB = B − A', '(3, 4)', TRUE),
                                             (B0, A0, 'BA = A − B', '(−3, −4)', PIX))):
        A = Axes(s, 35 + k * 280, 285, 36, (0, 6), (0, 7), ticks=False)
        varrow(A, p, q, c, 2.8)
        A.dot(A0, INK)
        A.dot(B0, INK)
        A.label(A0, 'A', -8, 16, anchor='end', weight='bold', size=13)
        A.label(B0, 'B', 8, 4, weight='bold', size=13)
        s.text(A.X(3), 30, f'{name} = {val}', 13, c, weight='bold')
        s.text(A.X(3), 312, 'length 5', 12)
    save(s, 'vec-ab-vs-ba.svg')


def vec_unit_vector():
    v = (3, 4)
    u = scale(1 / length(v), v)
    assert close(u, (0.6, 0.8)) and abs(length(u) - 1) < 1e-12
    s = new_svg(470, 360, 'The vector (3, 4) has length 5. Dividing it by 5 gives the unit vector (0.6, 0.8), '
                          'which points the same way but has length exactly 1, so it ends on the circle of radius 1')
    A = Axes(s, 60, 320, 56, (0, 6), (0, 5))
    A.poly([(math.cos(a / 60 * math.pi / 2), math.sin(a / 60 * math.pi / 2)) for a in range(61)],
           GREY, 1.4, close=False, dash='4 3')
    A.label((0.92, 0.38), 'radius 1', 6, 4, GREY, 'start', 10)
    varrow(A, (0, 0), v, TRUE, 2.4)
    varrow(A, (0, 0), u, ACCENT, 3.4)
    A.label(v, 'v = (3, 4), |v| = 5', 8, 4, TRUE, 'start', 12, 'bold')
    A.label(u, 'v / |v| = (0.6, 0.8), length 1', 26, 30, ACCENT, 'start', 12, 'bold')
    s.text(235, 352, 'Same direction, length thrown away. That is all a unit vector is.', 12)
    save(s, 'vec-unit-vector.svg')


def vec_add_and_scale():
    u, v = (3, 1), (1, 2)
    assert add(u, v) == (4, 3) and scale(2, v) == (2, 4) and scale(-1, v) == (-1, -2)
    s = new_svg(600, 340, 'Left: adding vectors tip to tail, u = (3, 1) then v = (1, 2) gives u + v = (4, 3). '
                          'Right: scaling v = (1, 2) by 2 gives (2, 4), twice as long; by minus 1 gives (minus 1, '
                          'minus 2), turned round')
    L = Axes(s, 40, 280, 44, (0, 5), (0, 5), ticks=False)
    varrow(L, (0, 0), u, PIX, 2.6)
    varrow(L, u, add(u, v), ORANGE, 2.6)
    varrow(L, (0, 0), add(u, v), TRUE, 2.6)
    L.label((1.5, 0.5), 'u = (3, 1)', 0, 18, PIX, 'middle', 12, 'bold')
    L.label((3.5, 2), 'v = (1, 2)', 8, 4, ORANGE, 'start', 12, 'bold')
    L.label((2, 1.5), 'u + v = (4, 3)', -8, -8, TRUE, 'end', 12, 'bold')
    s.text(L.X(2.5), 26, 'Add: follow u, then v', 13, weight='bold')
    R = Axes(s, 340, 300, 42, (-2, 3), (-2, 4), ticks=False)
    R.s = s
    varrow(R, (0, 0), scale(2, v), ACCENT, 2.4)
    varrow(R, (0, 0), v, PIX, 3.4)
    varrow(R, (0, 0), scale(-1, v), TRUE, 2.4)
    R.label(scale(2, v), '2v = (2, 4)', 8, 4, ACCENT, 'start', 12, 'bold')
    R.label(v, 'v = (1, 2)', 8, 6, PIX, 'start', 12, 'bold')
    R.label(scale(-1, v), '−v = (−1, −2)', 8, 10, TRUE, 'start', 12, 'bold')
    s.text(R.X(0.5), 26, 'Scale: multiply every part', 13, weight='bold')
    save(s, 'vec-add-and-scale.svg')


def vec_line_t():
    pts = {t: line_point(A0, B0, t) for t in (-0.5, 0, 0.25, 0.5, 1, 1.5)}
    assert pts[0] == A0 and pts[1] == B0 and pts[0.5] == (2.5, 4.0) and pts[0.25] == (1.75, 3.0)
    assert pts[1.5] == (5.5, 8.0) and pts[-0.5] == (-0.5, 0.0)
    s = new_svg(470, 420, 'The line P(t) = A + t(B minus A) through A (1, 2) and B (4, 6). t = 0 is A, t = 0.25 is '
                          '(1.75, 3), t = 0.5 is the midpoint (2.5, 4), t = 1 is B, t = 1.5 is past B at (5.5, 8) and '
                          't = minus 0.5 is behind A at (minus 0.5, 0)')
    A = Axes(s, 60, 380, 40, (-1, 7), (0, 8))
    A.seg(pts[-0.5], A0, GREY, 2, '6 4')
    A.seg(B0, pts[1.5], GREY, 2, '6 4')
    A.seg(A0, B0, TRUE, 3)
    for t, p in pts.items():
        col = INK if t in (0, 1) else (TRUE if 0 < t < 1 else GREY)
        A.dot(p, col, 5)
        name = {0: 'A', 1: 'B'}.get(t, '')
        A.label(p, f't = {t:g}' + (f'  ({name})' if name else f'  ({p[0]:g}, {p[1]:g})'), 10, 4, col, 'start', 12,
                'bold')
    s.text(235, 412, 'Red: 0 ≤ t ≤ 1, the segment. Grey dashes: t < 0 behind A, t > 1 past B.', 11)
    save(s, 'vec-line-t.svg')


def vec_journey_not_point():
    ab = sub(B0, A0)
    # is (3, 4) on the line through A and B?  x = 1 + 3t = 3 gives t = 2/3, then y = 2 + 4t = 14/3, not 4
    t = (ab[0] - A0[0]) / ab[0]
    assert abs(A0[1] + 4 * t - 14 / 3) < 1e-12 and A0[1] + 4 * t != 4
    s = new_svg(470, 340, 'B minus A = (3, 4) is a journey, not a place. Drawn from A it reaches B. The point (3, 4) '
                          'itself is off the line from A to B')
    A = Axes(s, 50, 300, 40, (0, 9), (0, 7))
    A.seg((0.25, 1), (5, 7.33), GREY, 1.4, '6 4')
    varrow(A, A0, B0, TRUE, 2.8)
    A.dot(A0, INK)
    A.dot(B0, INK)
    A.label(A0, 'A (1, 2)', 8, 14, weight='bold')
    A.label(B0, 'B (4, 6)', 8, 4, weight='bold')
    A.label((2.5, 4), 'B − A = (3, 4)', -12, -6, TRUE, 'end', 12, 'bold')
    A.dot(ab, PIX, 6)
    A.label(ab, 'the point (3, 4): not on the line', 10, 4, PIX, 'start', 12, 'bold')
    s.text(235, 334, 'Start + journey = destination. The journey alone says how far and which way, not where.', 11)
    save(s, 'vec-journey-not-point.svg')


def vec_one_third():
    a, b = (2, 1), (8, 7)
    trip = sub(b, a)
    part = scale(1 / 3, trip)
    p = add(a, part)
    assert trip == (6, 6) and close(part, (2, 2)) and close(p, (4, 3))
    s = new_svg(470, 380, 'One-third of the way from A (2, 1) to B (8, 7). Step 1: the full trip B minus A = (6, 6). '
                          'Step 2: one-third of it is (2, 2). Step 3: add it to A to land on P = (4, 3)')
    A = Axes(s, 50, 340, 36, (0, 10), (0, 8))
    A.seg(a, b, GREY, 1.6, '6 4')
    varrow(A, a, (round(p[0]), round(p[1])), ACCENT, 3.4)
    A.dot(a, INK)
    A.dot(b, INK)
    A.dot((4, 3), TRUE, 6)
    A.label(a, 'A (2, 1)', 8, 14, weight='bold')
    A.label(b, 'B (8, 7)', 8, 4, weight='bold')
    A.label((4, 3), 'P = A + ⅓(B − A) = (4, 3)', 10, 8, TRUE, 'start', 12, 'bold')
    A.label((5, 4), 'full trip (6, 6)', 10, 2, GREY, 'start', 11, 'bold')
    A.label((3, 2), '⅓ of it: (2, 2)', -10, -6, ACCENT, 'end', 12, 'bold')
    s.text(235, 374, 'Find the trip, take the fraction, add to the start.', 12)
    save(s, 'vec-one-third.svg')


def vec_t_ranges():
    rows = (((0, 1), 't from 0 to 1: the whole segment'),
            ((0, 0.5), 't from 0 to 0.5: half drawn (a stroke drawing itself)'),
            ((0.2, 0.8), 't from 0.2 to 0.8: trimmed, gaps at both ends'))
    assert line_point(A0, B0, 0.5) == (2.5, 4.0)
    assert close(line_point(A0, B0, 0.2), (1.6, 2.8)) and close(line_point(A0, B0, 0.8), (3.4, 5.2))
    s = new_svg(660, 290, 'The same line from A (1, 2) to B (4, 6) drawn for three ranges of t: 0 to 1 is the whole '
                          'segment, 0 to 0.5 is the first half up to (2.5, 4), and 0.2 to 0.8 trims both ends, '
                          'from (1.6, 2.8) to (3.4, 5.2)')
    for k, ((t0, t1), title) in enumerate(rows):
        A = Axes(s, 25 + k * 215, 220, 30, (0, 5), (1, 7), ticks=False)
        A.seg(A0, B0, '#e5e7eb', 6)
        A.seg(line_point(A0, B0, t0), line_point(A0, B0, t1), TRUE, 3.5)
        A.dot(A0, INK, 4)
        A.dot(B0, INK, 4)
        A.label(A0, 'A', -8, 14, anchor='end', weight='bold')
        A.label(B0, 'B', 8, 4, weight='bold')
        words = title.split(': ')
        s.text(A.X(2.5), 248, words[0], 12, weight='bold')
        s.text(A.X(2.5), 266, words[1], 10)
    s.text(330, 24, 'Same formula, smaller range of t = only part of the line', 13, weight='bold')
    save(s, 'vec-t-ranges.svg')


def vec_ray_wall():
    o, d = (0, 1), (1, 0.5)
    t = (4 - o[0]) / d[0]
    hit = add(o, scale(t, d))
    assert t == 4 and hit == (4, 3)
    s = new_svg(470, 300, 'A ray P(t) = O + tD from O (0, 1) in direction D (1, 0.5) hits the wall x = 4 when '
                          '0 + t times 1 = 4, so t = 4 and the hit point is (4, 3)')
    A = Axes(s, 50, 260, 50, (0, 7), (0, 4))
    s.rect(A.X(4), A.Y(4), 10, A.Y(0) - A.Y(4), '#e5e7eb', INK, 1.5)
    A.seg(o, add(o, scale(6, d)), GREY, 1.4, '6 4')
    varrow(A, o, add(o, d), ORANGE, 3)
    A.seg(add(o, d), hit, TRUE, 2.6)
    A.dot(o, INK)
    A.dot(hit, TRUE, 6)
    A.label(o, 'O (0, 1)', -6, 18, weight='bold')
    A.label(add(o, d), 'D = (1, 0.5)', -16, -22, ORANGE, 'start', 12, 'bold')
    A.label(hit, 'hit at t = 4: (4, 3)', -10, -12, TRUE, 'end', 12, 'bold')
    A.label((4, 0.4), 'wall x = 4', 14, 0, INK, 'start', 11, 'bold')
    s.text(235, 292, 'Same line formula; the intersection test solves for t.', 12)
    save(s, 'vec-ray-wall.svg')


def vec_dot_signs():
    cases = (((3, 1), (1, 2), 'positive: roughly the same way'),
             ((2, 1), (-1, 2), 'zero: a right angle'),
             ((3, 1), (-2, 1), 'negative: roughly opposite'))
    vals = [dot(a, b) for a, b, _ in cases]
    assert vals == [5, 0, -5]
    s = new_svg(690, 270, 'Three pairs of vectors. (3, 1) and (1, 2): dot product 5, positive, pointing roughly the '
                          'same way. (2, 1) and (minus 1, 2): dot product 0, at a right angle. (3, 1) and '
                          '(minus 2, 1): dot product minus 5, pointing roughly opposite ways')
    for k, ((a, b, title), v) in enumerate(zip(cases, vals)):
        A = Axes(s, 50 + k * 215, 190, 34, (-2, 3), (-1, 3), ticks=False)
        varrow(A, (0, 0), a, PIX, 2.6)
        varrow(A, (0, 0), b, ORANGE, 2.6)
        A.label(a, f'a = {a}'.replace('-', '−'), 0, 22, PIX, 'middle', 11, 'bold')
        A.label(b, f'b = {b}'.replace('-', '−'), 0, -8, ORANGE, 'middle', 11, 'bold')
        s.text(A.X(0.5), 222, f'a · b = {v}'.replace('-', '−'), 13, TRUE, weight='bold')
        s.text(A.X(0.5), 242, title, 11)
    save(s, 'vec-dot-signs.svg')


def vec_dot_angle():
    a, b = (3, 4), (2, 1)
    ab = dot(a, b)
    cos = ab / (length(a) * length(b))
    theta = math.degrees(math.acos(cos))
    shadow = ab / length(b)
    foot = scale(ab / dot(b, b), b)
    assert ab == 10 and round(cos, 3) == 0.894 and round(theta, 1) == 26.6 and round(shadow, 2) == 4.47
    assert close(foot, (4, 2))
    s = new_svg(520, 386, 'a = (3, 4) and b = (2, 1). Their dot product is 10. The angle between them is about '
                          '26.6 degrees. The shadow of a on the line of b has length 10 over root 5, about 4.47, '
                          'and its foot is (4, 2)')
    A = Axes(s, 50, 320, 56, (0, 6), (0, 5))
    A.seg((0, 0), (5.6, 2.8), GREY, 1.2, '5 4')
    A.seg(a, foot, GREY, 1.4, '4 3')
    A.seg((0, 0), foot, ACCENT, 6)
    varrow(A, (0, 0), a, PIX, 2.6)
    varrow(A, (0, 0), b, ORANGE, 2.8)
    A.label(a, 'a = (3, 4), |a| = 5', 8, 4, PIX, 'start', 12, 'bold')
    A.label(b, 'b = (2, 1), |b| = √5', 10, 22, ORANGE, 'start', 12, 'bold')
    A.label(foot, "a's shadow on b: 10 / √5 ≈ 4.47", 10, 20, ACCENT, 'start', 12, 'bold')
    s.text(260, 356, 'a · b = 3×2 + 4×1 = 10 = |a| |b| cos θ = shadow length × |b|', 12)
    s.text(260, 374, 'cos θ = 10 / (5 × √5) ≈ 0.894, so the angle θ between a and b ≈ 26.6°', 12)
    save(s, 'vec-dot-angle.svg')


def vec_cross_normal():
    a, b, c = (1, 0, 0), (0, 2, 0), (0, 0, 2)
    e1, e2 = sub(b, a), sub(c, a)
    nrm = cross(e1, e2)
    assert e1 == (-1, 2, 0) and e2 == (-1, 0, 2) and nrm == (4, 2, 2)
    assert dot(nrm, e1) == 0 and dot(nrm, e2) == 0
    assert cross(e2, e1) == (-4, -2, -2)
    unit = scale(1 / length(nrm), nrm)
    assert round(length(nrm), 3) == 4.899 and close(tuple(round(x, 3) for x in unit), (0.816, 0.408, 0.408))
    s = new_svg(470, 360, 'Triangle A (1, 0, 0), B (0, 2, 0), C (0, 0, 2) drawn in 3D. Edge e1 = B minus A = '
                          '(minus 1, 2, 0) and edge e2 = C minus A = (minus 1, 0, 2). Their cross product e1 cross e2 = '
                          '(4, 2, 2) is perpendicular to both edges: it is the triangle\'s normal')
    sc = 70

    def P(p):          # simple oblique projection: x to the lower left, y right, z up
        x, y, z = p
        return 210 + sc * (y - 0.55 * x), 250 - sc * (z - 0.35 * x)
    for q, name in (((1.6, 0, 0), 'x'), ((0, 3, 0), 'y'), ((0, 0, 2.8), 'z')):
        x1, y1 = P((0, 0, 0))
        x2, y2 = P(q)
        sarrow(s, x1, y1, x2, y2, GREY, 1.4)
        s.text(x2 + 8, y2 + 4, name, 12, GREY, 'start', 'bold')
    pts = [P(a), P(b), P(c)]
    s.add('<polygon points="' + ' '.join(f'{x:.1f},{y:.1f}' for x, y in pts) +
          f'" fill="rgba(59,130,246,0.18)" stroke="{INK}" stroke-width="1.8"/>')
    sarrow(s, *P(a), *P(b), PIX, 2.6)
    sarrow(s, *P(a), *P(c), ORANGE, 2.6)
    cen = tuple(sum(v) / 3 for v in zip(a, b, c))
    tip = add(cen, scale(0.55, unit))
    sarrow(s, *P(cen), *P(tip), TRUE, 3)
    for p, name, dx, dy in ((a, 'A (1, 0, 0)', -16, 2), (b, 'B (0, 2, 0)', 8, 16), (c, 'C (0, 0, 2)', 10, -4)):
        x, y = P(p)
        s.circle(x, y, 4, INK)
        s.text(x + dx, y + dy, name, 12, INK, 'end' if dx < 0 else 'start', 'bold')
    xm, ym = P(((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, 0))
    s.text(xm + 6, ym + 18, 'e1 = (−1, 2, 0)', 12, PIX, 'start', 'bold')
    xm, ym = P(((a[0] + c[0]) / 2, 0, (a[2] + c[2]) / 2))
    s.text(xm - 10, ym + 4, 'e2 = (−1, 0, 2)', 12, ORANGE, 'end', 'bold')
    xt, yt = P(tip)
    s.text(xt + 8, yt - 4, 'normal e1 × e2 = (4, 2, 2)', 12, TRUE, 'start', 'bold')
    s.text(235, 346, 'Check: (4, 2, 2)·e1 = −4 + 4 + 0 = 0 and (4, 2, 2)·e2 = −4 + 0 + 4 = 0.', 12)
    save(s, 'vec-cross-normal.svg')

def barycentric_weights():
    """The same picture computer graphics uses for rasterisation, drawn into mathematics/images."""
    computer_graphics.OUT = OUT
    try:
        computer_graphics.barycentric_picture()
    finally:
        computer_graphics.OUT = CG_OUT


# ---------- Vectors 4: vectors with any number of parts ----------

def proj(a, b):
    """proj_b a = (a.b / b.b) b."""
    return scale(dot(a, b) / dot(b, b), b)


def right_angle(A, corner, u, v, size=0.25):
    """Small square at corner between unit directions u and v."""
    p1 = add(corner, scale(size, u))
    p2 = add(p1, scale(size, v))
    p3 = add(corner, scale(size, v))
    A.poly([p1, p2, p3], INK, 1.2, close=False)


def vec_projection_split():
    a, b = (2, 4), (3, 1)
    par = proj(a, b)
    perp = sub(a, par)
    assert dot(a, b) == 10 and dot(b, b) == 10
    assert close(par, (3, 1)) and close(perp, (-1, 3)) and abs(dot(perp, b)) < 1e-12
    assert close(add(par, perp), a)
    s = new_svg(470, 372, 'Projecting a = (2, 4) onto b = (3, 1). a dot b = 10 and b dot b = 10, so the projection '
                          'is 1 times b = (3, 1). What is left, a minus the projection = (minus 1, 3), is at right '
                          'angles to b. The two parts add back to a')
    A = Axes(s, 60, 315, 52, (-1, 6), (0, 5))
    A.seg((0, 0), (5.4, 1.8), GREY, 1.2, '5 4')
    varrow(A, (0, 0), a, PIX, 2.6)
    varrow(A, (0, 0), par, ACCENT, 4)
    varrow(A, par, a, PURPLE, 2.6)
    ub = scale(1 / length(b), b)
    right_angle(A, par, scale(-1, ub), scale(1 / length(perp), perp))
    A.label(a, 'a = (2, 4)', -8, -6, PIX, 'end', 12, 'bold')
    A.label((5.4, 1.8), 'line of b = (3, 1)', 0, -10, GREY, 'end', 11, 'bold')
    A.label(par, 'parallel part (3, 1)', 10, 18, ACCENT, 'start', 12, 'bold')
    A.label((2.5, 2.5), 'perpendicular part (−1, 3)', 14, 0, PURPLE, 'start', 12, 'bold')
    s.text(235, 360, 'proj = (a·b / b·b) b = (10 / 10)(3, 1) = (3, 1).   (−1, 3)·(3, 1) = −3 + 3 = 0', 11)
    save(s, 'vec-projection-split.svg')


def vec_cauchy_schwarz():
    a = (2, 4)
    cases = (((3, 1), 'b = (3, 1): not parallel'), ((1, 2), 'b = (1, 2): parallel to a'))
    vals = []
    for b, _ in cases:
        vals.append((abs(dot(a, b)), length(a) * length(b), abs(dot(a, b)) / length(b)))
    assert vals[0][0] == 10 and round(vals[0][1], 3) == 14.142 and round(vals[0][2], 3) == 3.162
    assert vals[1][0] == 10 and abs(vals[1][1] - 10) < 1e-9 and abs(vals[1][2] - length(a)) < 1e-9
    assert round(length(a), 3) == 4.472
    s = new_svg(640, 340, 'Cauchy-Schwarz as a shadow. Left: a = (2, 4) and b = (3, 1); the shadow of a on b has '
                          'length 3.16, shorter than a, which is 4.47; a dot b = 10 is less than |a| |b| = 14.14. '
                          'Right: b = (1, 2) is parallel to a, so the shadow is all of a, and a dot b = 10 equals '
                          '|a| |b| = 10')
    for k, ((b, title), (lhs, rhs, shadow)) in enumerate(zip(cases, vals)):
        A = Axes(s, 40 + k * 320, 270, 48, (0, 5), (0, 4), ticks=False)
        far = scale(5.2 / length(b), b)
        A.seg((0, 0), far, GREY, 1.2, '5 4')
        foot = proj(a, b)
        A.seg(a, foot, GREY, 1.2, '4 3')
        A.seg((0, 0), foot, ACCENT, 6)
        varrow(A, (0, 0), a, PIX, 2.6)
        varrow(A, (0, 0), b, ORANGE, 2.6)
        A.label(a, 'a = (2, 4)', 8, 0, PIX, 'start', 12, 'bold')
        A.label(b, f'b = {b}', 8, 16, ORANGE, 'start', 12, 'bold')
        s.text(A.X(2.5), 26, title, 13, weight='bold')
        s.text(A.X(2.5), 296, f'shadow {shadow:.2f}  vs  |a| = {length(a):.2f}', 12, ACCENT, weight='bold')
        rel = '<' if rhs - lhs > 1e-9 else '='
        s.text(A.X(2.5), 318, f'|a·b| = {lhs:g}  {rel}  |a||b| = {rhs:.2f}'.replace('.00', ''), 12)
    save(s, 'vec-cauchy-schwarz.svg')


def vec_triangle_inequality():
    cases = (((3, 1), (1, 3), 'a turn: the detour is longer'), ((2, 1), (4, 2), 'no turn: exactly equal'))
    rows = []
    for a, b, _ in cases:
        rows.append((length(add(a, b)), length(a) + length(b)))
    assert round(rows[0][0], 3) == 5.657 and round(rows[0][1], 3) == 6.325
    assert abs(rows[1][0] - rows[1][1]) < 1e-9 and round(rows[1][0], 3) == 6.708
    s = new_svg(640, 330, 'The triangle inequality. Left: a = (3, 1) then b = (1, 3); going straight, a plus b = '
                          '(4, 4) has length 5.66, shorter than 3.16 plus 3.16 = 6.32. Right: a = (2, 1) then '
                          'b = (4, 2) point the same way, so the straight route and the detour are both 6.71')
    for k, ((a, b, title), (direct, detour)) in enumerate(zip(cases, rows)):
        A = Axes(s, 40 + k * 320, 270, 40, (0, 6), (0, 5), ticks=False)
        varrow(A, (0, 0), a, PIX, 2.6)
        varrow(A, a, add(a, b), ORANGE, 2.6)
        varrow(A, (0, 0), add(a, b), TRUE, 2.2, '6 4' if k else None)
        A.label(a, f'a = {a}', 8, 16, PIX, 'start', 12, 'bold')
        A.label(add(a, scale(0.5, b)), f'b = {b}', 10, 14, ORANGE, 'start', 12, 'bold')
        A.label(add(a, b), f'a + b = {add(a, b)}', -8, -8, TRUE, 'end', 12, 'bold')
        s.text(A.X(3), 26, title, 13, weight='bold')
        rel = '<' if detour - direct > 1e-9 else '='
        s.text(A.X(3), 300, f'|a + b| = {direct:.2f}  {rel}  |a| + |b| = {detour:.2f}', 12)
    save(s, 'vec-triangle-inequality.svg')


def vec_cosine_similarity():
    note, longer, baking = (4, 1), (8, 2), (1, 5)

    def cos(u, v):
        return dot(u, v) / (length(u) * length(v))
    assert abs(cos(note, longer) - 1) < 1e-12
    assert round(length(sub(longer, note)), 3) == 4.123
    c = cos(note, baking)
    assert round(c, 3) == 0.428 and round(math.degrees(math.acos(c)), 1) == 64.7
    s = new_svg(520, 380, 'Documents as word counts with two words, cache and recipe. A note (4, 1) and the same '
                          'note twice as long (8, 2) point the same way: cosine similarity 1, even though they are '
                          '4.12 apart. A baking post (1, 5) points another way: cosine similarity 0.43, an angle '
                          'of about 64.7 degrees')
    A = Axes(s, 60, 320, 32, (0, 9), (0, 6))
    varrow(A, (0, 0), longer, GREY, 5)
    varrow(A, (0, 0), note, PIX, 2.8)
    varrow(A, (0, 0), baking, ORANGE, 2.8)
    A.seg(note, longer, TRUE, 1.6, '4 3')
    A.label(note, 'note (4, 1)', 0, 22, PIX, 'middle', 12, 'bold')
    A.label(longer, 'same note, twice as long (8, 2)', -4, -28, GREY, 'end', 12, 'bold')
    A.label((6, 1.5), 'distance 4.12', 6, 22, TRUE, 'middle', 11, 'bold')
    A.label(baking, 'baking post (1, 5)', 8, 4, ORANGE, 'start', 12, 'bold')
    s.text(275, 346, 'x = how often "cache" appears, y = how often "recipe" appears', 11)
    s.text(275, 366, 'cos(note, longer) = 1: same topic.   cos(note, baking) = 9 / (√17 × √26) ≈ 0.43', 12)
    save(s, 'vec-cosine-similarity.svg')


if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    vec_a_to_b()
    vec_point_vs_vector()
    vec_ab_vs_ba()
    vec_unit_vector()
    vec_add_and_scale()
    vec_line_t()
    vec_journey_not_point()
    vec_one_third()
    vec_t_ranges()
    vec_ray_wall()
    barycentric_weights()
    vec_dot_signs()
    vec_dot_angle()
    vec_cross_normal()
    vec_projection_split()
    vec_cauchy_schwarz()
    vec_triangle_inequality()
    vec_cosine_similarity()
