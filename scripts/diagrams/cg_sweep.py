"""Draw the pictures added in the computer graphics picture sweep (2026-12-09), and check their numbers.

    python3 scripts/diagrams/cg_sweep.py      # run from the vault root

The sweep (scripts/missing-pictures.py) found lessons with no pictures and equation blocks with
no picture beside them. Where an existing picture already showed the idea, the lesson reuses
it; this script draws the rest. Every number a picture shows is computed and asserted first.
Output: computer-graphics/images/sweep-*.svg.
"""
import math
import os
import random
import sys
from fractions import Fraction

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from svgkit import INK, Svg  # noqa: E402
Svg.subscripts = True   # x_k is drawn as x with a lowered k, never with the underscore
from computer_graphics import Axes  # noqa: E402

OUT = os.path.join('computer-graphics', 'images')
BLUE, ORANGE, GREEN, PURPLE, RED, GREY = '#2563eb', '#f59e0b', '#059669', '#7c3aed', '#dc2626', '#6b7280'
LIGHT, FILL = '#e5e7eb', '#dbeafe'


def close(a, b, eps=1e-6):
    if isinstance(a, (tuple, list)):
        return all(abs(x - y) < eps for x, y in zip(a, b))
    return abs(a - b) < eps


def arrow(s, x1, y1, x2, y2, col=INK, w=2, dash=None):
    s.line(x1, y1, x2, y2, color=col, width=w, dash=dash)
    a = math.atan2(y2 - y1, x2 - x1)
    for d in (0.45, -0.45):
        s.line(x2, y2, x2 - 10 * math.cos(a + d), y2 - 10 * math.sin(a + d), color=col, width=w)


def aarrow(A, p, q, col=INK, w=2, dash=None):
    arrow(A.s, A.X(p[0]), A.Y(p[1]), A.X(q[0]), A.Y(q[1]), col, w, dash)


def box(s, x, y, w, h, text, col=BLUE, size=13, sub=None):
    s.rect(x, y, w, h, col, opacity=0.13, stroke=col, width=1.5)
    s.text(x + w / 2, y + (h / 2 + 5 if not sub else h / 2 - 3), text, size=size, weight='bold')
    if sub:
        s.text(x + w / 2, y + h / 2 + 15, sub, size=11, color=GREY)


def pixel(A, x, y, col, op=0.55):
    A.s.rect(A.X(x - 0.5), A.Y(y + 0.5), A.sc, A.sc, col, opacity=op, stroke=col)


def lerp(a, b, t):
    return tuple((1 - t) * x + t * y for x, y in zip(a, b))


def casteljau(ps, t):
    levels = [list(ps)]
    while len(levels[-1]) > 1:
        prev = levels[-1]
        levels.append([lerp(prev[i], prev[i + 1], t) for i in range(len(prev) - 1)])
    return levels


def bez(ps, t):
    return casteljau(ps, t)[-1][0]


def curve_path(A, f, n=120, t0=0.0, t1=1.0):
    pts = [f(t0 + (t1 - t0) * i / n) for i in range(n + 1)]
    return 'M ' + ' L '.join(f'{A.X(x):.1f} {A.Y(y):.1f}' for x, y in pts)


def plot_path(X, Y, xs, ys):
    return 'M ' + ' L '.join(f'{X(x):.1f} {Y(y):.1f}' for x, y in zip(xs, ys))


def fmt(v):
    return f'{v:g}'


# ---------------------------------------------------------------- lesson 09: circles
def midpoint_circle(r):
    """[(x, y, p)] where p is the decision value used to choose the NEXT pixel."""
    x, y, p, out = 0, r, 1 - r, []
    while x < y:
        out.append((x, y, p))
        if p < 0:
            x += 1
            p += 2 * x + 1
        else:
            x += 1
            y -= 1
            p += 2 * x + 1 - 2 * y
    return out


def bresenham_circle(r):
    x, y, d, out = 0, r, 3 - 2 * r, []
    while x < y:
        out.append((x, y, d))
        if d < 0:
            d += 4 * x + 6
            x += 1
        else:
            d += 4 * (x - y) + 10
            x += 1
            y -= 1
    return out


def f_circ(x, y, r=10):
    return x * x + y * y - r * r


def circle_zoom(title, name, note_fn):
    s = Svg(720, 400, title)
    A = Axes(s, 70, 350, 60, (0, 6), (6, 11))
    A.s.path(curve_path(A, lambda t: (10 * math.sin(t), 10 * math.cos(t)), 80, 0, math.asin(6 / 10)), '#dc2626', 2.5)
    return s, A


def circle_midpoint():
    steps = midpoint_circle(10)
    assert [(x, y) for x, y, _ in steps[:5]] == [(0, 10), (1, 10), (2, 10), (3, 10), (4, 9)]
    x, y, p = steps[3]
    assert (x, y, p) == (3, 10, 6)
    exact = f_circ(4, 9.5)
    assert close(exact, 6.25) and close(exact - 0.25, p)
    s, A = circle_zoom('Midpoint circle algorithm for radius 10, after plotting (3, 10). The two candidates are E (4, 10) and '
                       'SE (4, 9); the midpoint between them is (4, 9.5). The circle function there is 16 + 90.25 - 100 = 6.25, '
                       'which is not negative, so the midpoint is outside the circle and SE is plotted. The integer version '
                       'of the same decision value is p = 6', 'x', None)
    for (px, py, _) in steps[:4]:
        pixel(A, px, py, BLUE)
    pixel(A, 4, 10, GREY, 0.18)
    pixel(A, 4, 9, GREEN, 0.55)
    A.label((4, 10), 'E (4, 10)', 38, 5, GREY, size=12, weight='bold')
    A.label((4, 9), 'SE (4, 9): plotted', 38, 5, GREEN, size=12, weight='bold')
    A.dot((4, 9.5), ORANGE, 6)
    A.label((4, 9.5), 'midpoint M (4, 9.5)', 38, 5, ORANGE, size=12, weight='bold')
    s.text(490, 40, 'f(M) = 4² + 9.5² − 10² = 16 + 90.25 − 100 = 6.25', 13, weight='bold', anchor='middle')
    s.text(490, 62, 'f(M) ≥ 0: M is outside the red circle, so SE is closer', 12.5, GREEN, 'middle', 'bold')
    s.text(490, 84, 'the integer decision value is p = 6 (it starts at 1 − r = −9)', 12, GREY, 'middle')
    s.text(240, 395, 'blue: pixels already plotted from the start (0, 10)', 11.5, BLUE, 'middle')
    s.save('sweep-circle-midpoint.svg', OUT)


def circle_bresenham():
    steps = bresenham_circle(10)
    assert [(x, y) for x, y, _ in steps] == [(x, y) for x, y, _ in midpoint_circle(10)]
    x, y, d = steps[3]
    e_term, se_term = f_circ(x + 1, y), f_circ(x + 1, y - 1)
    assert (x, y, d) == (3, 10, 13) and (e_term, se_term) == (16, -3) and e_term + se_term == d
    assert steps[4][2] == d + 4 * (x - y) + 10 == -5
    s, A = circle_zoom('Bresenham\'s circle algorithm for radius 10, after plotting (3, 10). For E (4, 10), x squared plus '
                       'y squared minus r squared is +16: E is outside the circle. For SE (4, 9) it is -3: SE is just inside. '
                       'Their sum d = 13 is not negative, so SE is nearer and is plotted, and d becomes 13 + 4(3 - 10) + 10 = -5',
                       'x', None)
    for (px, py, _) in steps[:4]:
        pixel(A, px, py, BLUE)
    pixel(A, 4, 10, GREY, 0.18)
    pixel(A, 4, 9, GREEN, 0.55)
    A.label((4, 10), 'E: 4² + 10² − 100 = +16', 38, 5, RED, size=12, weight='bold')
    A.label((4, 9), 'SE: 4² + 9² − 100 = −3', 38, 5, GREEN, size=12, weight='bold')
    s.text(490, 40, 'd = (+16) + (−3) = 13', 13.5, weight='bold')
    s.text(490, 62, 'd ≥ 0: E is further out than SE is in, so plot SE', 12.5, GREEN, 'middle', 'bold')
    s.text(490, 84, 'next d = 13 + 4(3 − 10) + 10 = −5', 12, GREY, 'middle')
    s.text(240, 395, 'same pixels as the midpoint algorithm, all with integer additions', 11.5, BLUE, 'middle')
    s.save('sweep-circle-bresenham.svg', OUT)


# ---------------------------------------------------------------- lesson 14: rotation columns
def rotation_columns():
    th = math.radians(30)
    R = ((math.cos(th), -math.sin(th)), (math.sin(th), math.cos(th)))
    e1 = (R[0][0] * 1 + R[0][1] * 0, R[1][0] * 1 + R[1][1] * 0)
    e2 = (R[0][0] * 0 + R[0][1] * 1, R[1][0] * 0 + R[1][1] * 1)
    assert close(e1, (0.866025, 0.5)) and close(e2, (-0.5, 0.866025))
    p = (2, 1)
    pr = (2 * e1[0] + 1 * e2[0], 2 * e1[1] + 1 * e2[1])
    assert close(pr, (2 * math.cos(th) - math.sin(th), 2 * math.sin(th) + math.cos(th)))
    assert close(pr, (1.232051, 1.866025))
    s = Svg(720, 400, 'Where the rotation matrix comes from, for 30 degrees. The x direction (1, 0) turns to (cos 30, sin 30) '
                      '= (0.87, 0.5), the first column. The y direction (0, 1) turns to (-sin 30, cos 30) = (-0.5, 0.87), the '
                      'second column. The point (2, 1) is 2 of the first plus 1 of the second, so it lands at (1.23, 1.87)')
    A = Axes(s, 120, 350, 110, (-1, 2), (0, 2), ticks=False)
    A.s.line(A.X(-1), A.Y(0), A.X(2.3), A.Y(0), GREY, 1.2)
    A.s.line(A.X(0), A.Y(0), A.X(0), A.Y(2.4), GREY, 1.2)
    aarrow(A, (0, 0), (1, 0), GREY, 2, '5 4')
    aarrow(A, (0, 0), (0, 1), GREY, 2, '5 4')
    aarrow(A, (0, 0), e1, BLUE, 3)
    aarrow(A, (0, 0), e2, ORANGE, 3)
    A.label((1, 0), '(1, 0)', 0, 20, GREY, 'middle', 12)
    A.label((0, 1), '(0, 1)', 6, 0, GREY, size=12)
    A.label(e1, '(0.87, 0.5)', 4, 20, BLUE, size=12.5, weight='bold')
    A.label(e2, '(−0.5, 0.87)', -6, -8, ORANGE, 'end', 12.5, 'bold')
    A.dot(p, GREY, 5)
    A.label(p, '(2, 1)', 8, 4, GREY, size=12)
    A.dot(pr, GREEN, 6)
    A.label(pr, '(1.23, 1.87)', 8, -6, GREEN, size=12.5, weight='bold')
    A.seg((0, 0), (2 * e1[0], 2 * e1[1]), BLUE, 1.5, '3 3')
    A.seg((2 * e1[0], 2 * e1[1]), pr, ORANGE, 1.5, '3 3')
    s.text(500, 71, 'R(30°) =', 14, weight='bold', anchor='end')
    for r_, row in enumerate((('0.87', '−0.5'), ('0.5', '0.87'))):
        for c_, v_ in enumerate(row):
            s.text(540 + c_ * 60, 60 + r_ * 22, v_, 14, (BLUE, ORANGE)[c_], 'middle', 'bold')
    s.path('M 515 44 Q 507 71 515 98', INK, 1.5)
    s.path('M 625 44 Q 633 71 625 98', INK, 1.5)
    s.text(560, 120, 'column 1 = where (1, 0) goes', 12.5, BLUE, weight='bold')
    s.text(560, 142, 'column 2 = where (0, 1) goes', 12.5, ORANGE, weight='bold')
    s.text(560, 190, '(2, 1) → 2 × column 1 + 1 × column 2', 12.5, GREEN, weight='bold')
    s.text(560, 212, '= (1.73 − 0.5, 1 + 0.87) = (1.23, 1.87)', 12.5, GREEN)
    s.save('sweep-rotation-columns.svg', OUT)


# ---------------------------------------------------------------- lesson 15: point clipping
WIN = (10, 50, 10, 40)
CLIP_POINTS = [('A', (20, 30)), ('B', (60, 20)), ('C', (30, 5)), ('D', (50, 40)), ('E', (5, 45))]


def inside(p, w=WIN):
    return w[0] <= p[0] <= w[1] and w[2] <= p[1] <= w[3]


def point_clip():
    kept = [n for n, p in CLIP_POINTS if inside(p)]
    assert kept == ['A', 'D']
    s = Svg(780, 380, 'Point clipping against the window x from 10 to 50, y from 10 to 40. A (20, 30) is inside and kept. '
                      'D (50, 40) is on the corner and kept, because the tests use less-than-or-equal. B (60, 20) fails x ≤ 50, '
                      'C (30, 5) fails y ≥ 10, and E (5, 45) fails both, so all three are removed')
    A = Axes(s, 60, 340, 6, (0, 70), (0, 50), ticks=False)
    for v in (0, 10, 20, 30, 40, 50, 60, 70):
        s.text(A.X(v), A.Y(0) + 16, str(v), 10)
    for v in (0, 10, 20, 30, 40, 50):
        s.text(A.X(0) - 8, A.Y(v) + 4, str(v), 10, anchor='end')
    s.rect(A.X(10), A.Y(40), 40 * 6, 30 * 6, FILL, stroke=BLUE, width=2)
    s.text(A.X(30), A.Y(40) - 8, 'window', 12, BLUE, weight='bold')
    why = {'B': 'x = 60 > 50', 'C': 'y = 5 < 10', 'E': 'x < 10 and y > 40'}
    for n, p in CLIP_POINTS:
        col = GREEN if n in kept else RED
        A.dot(p, col, 6)
        A.label(p, f'{n} {p}', 9, -8, col, size=12, weight='bold')
    s.text(630, 70, 'keep only if both hold:', 13, weight='bold')
    s.text(630, 94, '10 ≤ x ≤ 50   and   10 ≤ y ≤ 40', 13)
    y = 140
    for n, p in CLIP_POINTS:
        ok = n in kept
        s.text(510, y, f'{n} {p}: ' + ('kept' if ok else 'removed, ' + why[n]), 12.5, GREEN if ok else RED, 'start', 'bold')
        y += 26
    s.text(630, y + 10, 'on the edge counts as inside', 12, GREY)
    s.save('sweep-point-clipping.svg', OUT)


# ---------------------------------------------------------------- lesson 15: Cohen-Sutherland
def cs_code(p, w):
    """4-bit TBRL region code of p against window w = (xmin, ymin, xmax, ymax)."""
    x, y = p
    xmin, ymin, xmax, ymax = w
    c = 0
    if y > ymax:
        c |= 8          # Top
    if y < ymin:
        c |= 4          # Bottom
    if x > xmax:
        c |= 2          # Right
    if x < xmin:
        c |= 1          # Left
    return c


def cs_clip(p0, p1, w):
    """Cohen-Sutherland by the slope formulas. Returns (kept_or_None, steps);
    each step is ((x0, y0), code0, (x1, y1), code1) before that round's test."""
    xmin, ymin, xmax, ymax = w
    (x0, y0), (x1, y1) = p0, p1
    steps = []
    for _ in range(20):
        c0, c1 = cs_code((x0, y0), w), cs_code((x1, y1), w)
        steps.append(((x0, y0), c0, (x1, y1), c1))
        if c0 | c1 == 0:
            return ((x0, y0), (x1, y1)), steps
        if c0 & c1:
            return None, steps
        if c0:
            c, x, y, first = c0, x0, y0, True
        else:
            c, x, y, first = c1, x1, y1, False
        m = (y1 - y0) / (x1 - x0)
        if c & 8:
            nx, ny = x + (ymax - y) / m, ymax
        elif c & 4:
            nx, ny = x + (ymin - y) / m, ymin
        elif c & 2:
            nx, ny = xmax, y + m * (xmax - x)
        else:
            nx, ny = xmin, y + m * (xmin - x)
        if first:
            x0, y0 = nx, ny
        else:
            x1, y1 = nx, ny
    raise AssertionError('Cohen-Sutherland did not finish')


def clip_classes():
    # Worked examples 1-2: coding points, and the accept / reject tests, window [2, 8] x [2, 6].
    w = (2, 2, 8, 6)
    assert cs_code((5, 4), w) == 0 and cs_code((8, 6), w) == 0       # inside, and on the corner
    assert cs_code((0, 8), w) == 0b1001                              # past Top and Left: a corner region
    kept, _ = cs_clip((3, 3), (6, 5), w)
    assert kept == ((3, 3), (6, 5))                                  # OR = 0000: trivial accept
    kept, steps = cs_clip((0, 0), (1, 5), w)
    assert kept is None and len(steps) == 1                          # AND = 0001: trivial reject, no cut made
    assert cs_code((0, 0), w) == 0b0101 and cs_code((1, 5), w) == 0b0001
    kept, _ = cs_clip((0, 4), (6, 8), w)
    assert abs(kept[0][1] - 16 / 3) < 1e-9 and abs(kept[1][0] - 3) < 1e-9 and kept[0][0] == 2 and kept[1][1] == 6, kept  # AND = 0000 but not accepted: clip
    s = Svg(760, 500, 'The three classes of line against the window x from 2 to 8, y from 2 to 6. The line from (3, 3) to '
                      '(6, 5) has both ends inside, code 0000, so it is drawn as is. The line from (0, 0) to (1, 5) has '
                      'both ends beyond the left edge, so it is rejected at once. The line from (0, 4) to (6, 8) has its '
                      'ends out on different sides, so it needs clipping')
    A = Axes(s, 60, 430, 46, (-1, 9), (0, 9))
    win = [(2, 2), (8, 2), (8, 6), (2, 6)]
    A.poly(win, BLUE, 2, fill=FILL)
    A.label((5, 2), 'window', 0, 22, BLUE, 'middle', 12, 'bold')
    A.seg((3, 3), (6, 5), GREEN, 3)
    A.dot((3, 3), GREEN)
    A.dot((6, 5), GREEN)
    A.label((3, 3), '(3, 3) 0000', 8, 18, GREEN, size=11.5, weight='bold')
    A.label((6, 5), '(6, 5) 0000', 8, -10, GREEN, size=11.5, weight='bold')
    A.seg((0, 0), (1, 5), RED, 2.5, '6 4')
    A.dot((0, 0), RED)
    A.dot((1, 5), RED)
    A.label((0, 0), '(0, 0) 0101', -8, 16, RED, 'end', 11.5, 'bold')
    A.label((1, 5), '(1, 5) 0001', -10, -8, RED, 'end', 11.5, 'bold')
    A.seg((0, 4), (6, 8), GREY, 2.5, '6 4')
    A.seg((2, 16 / 3), (3, 6), ORANGE, 3.5)
    A.dot((0, 4), GREY)
    A.dot((6, 8), GREY)
    A.label((0, 4), '(0, 4) 0001', -8, 18, GREY, 'end', 11.5, 'bold')
    A.label((6, 8), '(6, 8) 1000', 8, -8, GREY, size=11.5, weight='bold')
    s.text(380, 470, 'Green: both ends inside, draw as is. Red dashed: both ends past the same edge, reject at once.', 11.5, weight='bold')
    s.text(380, 490, 'Grey dashed: ends out on different sides, so clip. Orange: the part that is kept.', 11.5, weight='bold')
    s.save('sweep-clip-classes.svg', OUT)


def clip_corner_reject():
    # Worked example 4: (1, 5) to (4, 1) against [4, 10] x [4, 8] clips once, then both codes have the Bottom bit.
    w = (4, 4, 10, 8)
    kept, steps = cs_clip((1, 5), (4, 1), w)
    assert kept is None and len(steps) == 2, (kept, steps)
    a, c0, b, c1 = steps[1]
    assert a == (4, 1) and c0 == 0b0100 and c1 == 0b0100 and c0 & c1 == 0b0100, steps[1]
    s = Svg(720, 470, 'A line that passes near the corner of the window x from 4 to 10, y from 4 to 8, without entering it. '
                      'Clipping the left end gives (4, 1), still outside; now both end points have the Bottom bit set, so '
                      'the line is rejected')
    A = Axes(s, 70, 420, 44, (0, 11), (0, 9))
    A.poly([(4, 4), (10, 4), (10, 8), (4, 8)], BLUE, 2, fill=FILL)
    A.label((7, 4), 'window', 0, 22, BLUE, 'middle', 12, 'bold')
    A.seg((1, 5), (4, 1), GREY, 2.5, '6 4')
    A.dot((1, 5), GREY)
    A.dot((4, 1), ORANGE, 5.5)
    A.label((1, 5), '(1, 5) 0001', -10, -8, GREY, 'end', 11.5, 'bold')
    A.label((4, 1), '(4, 1) after the Left clip, code 0100', 10, 18, ORANGE, size=11.5, weight='bold')
    A.label((4, 5), 'the line misses the corner (4, 4)', 8, -10, GREY, size=11.5)
    s.text(360, 455, 'Grey dashed: the whole line. Orange: the one cut made before the reject. The kept part is empty.', 12, weight='bold')
    s.save('sweep-clip-corner-reject.svg', OUT)


def clip_several():
    # Worked example 5: (-1, 5) to (15, 11) against [2, 12] x [2, 8] needs a cut at each end (and the right
    # end sits past two edges, Top and Right, so the loop must come round again between cuts).
    w = (2, 2, 12, 8)
    kept, steps = cs_clip((-1, 5), (15, 11), w)
    assert kept == ((2, 6.125), (7.0, 8)), kept
    assert steps[1] == ((2, 6.125), 0, (15, 11), 0b1010), steps[1]
    s = Svg(760, 470, 'Clipping the line from (-1, 5) to (15, 11) against the window x from 2 to 12, y from 2 to 8. '
                      'Cut at the left edge gives (2, 6.125); the other end is still past Top and Right, so cut again at '
                      'the top edge, giving (7, 8). The kept part runs from (2, 6.125) to (7, 8)')
    A = Axes(s, 60, 420, 36, (-2, 16), (1, 12))
    A.poly([(2, 2), (12, 2), (12, 8), (2, 8)], BLUE, 2, fill=FILL)
    A.label((7, 2), 'window', 0, 22, BLUE, 'middle', 12, 'bold')
    A.seg((-1, 5), (15, 11), GREY, 2.5, '6 4')
    A.seg((2, 6.125), (7, 8), GREEN, 3.5)
    A.dot((-1, 5), GREY)
    A.dot((15, 11), GREY)
    A.dot((2, 6.125), ORANGE, 5.5)
    A.dot((7, 8), ORANGE, 5.5)
    A.label((-1, 5), '(-1, 5) 0001', -8, 18, GREY, 'end', 11.5, 'bold')
    A.label((15, 11), '(15, 11) 1010', 8, -8, GREY, size=11.5, weight='bold')
    A.label((2, 6.125), '(2, 6.125) first cut', 8, 20, ORANGE, size=11.5, weight='bold')
    A.label((7, 8), '(7, 8) second cut', 8, 20, ORANGE, size=11.5, weight='bold')
    s.text(380, 455, 'Grey dashed: the whole line. Orange dots: the two cuts. Green: the part that is kept.', 12, weight='bold')
    s.save('sweep-clip-several.svg', OUT)


def clip_midpoint():
    # Worked example 6: midpoint subdivision on (0, 4) to (6, 8), window [2, 8] x [2, 6].
    w = (2, 2, 8, 6)
    p0, p1 = (0, 4), (6, 8)
    mid1 = ((p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2)
    assert mid1 == (3, 6) and cs_code(mid1, w) == 0                 # first midpoint lands exactly on the top edge
    q1 = ((p0[0] + mid1[0]) / 2, (p0[1] + mid1[1]) / 2)
    q2 = ((mid1[0] + p1[0]) / 2, (mid1[1] + p1[1]) / 2)
    assert q1 == (1.5, 5) and q2 == (4.5, 7)
    assert cs_code(p0, w) & cs_code(q1, w) == 0b0001               # (0,4)-(1.5,5): both Left, rejected whole
    assert cs_code(q2, w) & cs_code(p1, w) == 0b1000               # (4.5,7)-(6,8): both Top, rejected whole
    r1 = ((q1[0] + mid1[0]) / 2, (q1[1] + mid1[1]) / 2)
    assert r1 == (2.25, 5.5) and cs_code(r1, w) == 0 and cs_code(mid1, w) == 0   # first fully-inside piece
    s = Svg(720, 470, 'Midpoint subdivision of the line from (0, 4) to (6, 8) against the window x from 2 to 8, y from 2 to 6. '
                      'Halving once gives the midpoint (3, 6) on the top edge. Halving again gives (1.5, 5) and (4.5, 7); the '
                      'end pieces are rejected whole. The piece from (2.25, 5.5) to (3, 6) is the first with both ends inside. '
                      'Keep halving and the kept pieces close in on (2, 5.33) to (3, 6), the Cohen-Sutherland answer')
    A = Axes(s, 70, 420, 44, (-1, 10), (0, 9))
    A.poly([(2, 2), (8, 2), (8, 6), (2, 6)], BLUE, 2, fill=FILL)
    A.label((5.5, 2), 'window', 0, 22, BLUE, 'middle', 12, 'bold')
    A.seg(p0, p1, GREY, 2.5, '6 4')
    A.seg(r1, mid1, GREEN, 3.5)
    for p, txt, dx, dy, anc in ((p0, '(0, 4)', -8, 16, 'end'), (q1, '(1.5, 5)', -8, -14, 'end'),
                                (mid1, '(3, 6) on the top edge', 10, 20, 'start'), (q2, '(4.5, 7)', 8, 18, 'start'),
                                (p1, '(6, 8)', 8, -8, 'start')):
        A.dot(p, ORANGE if p == mid1 else GREY, 5 if p == mid1 else 4)
        A.label(p, txt, dx, dy, ORANGE if p == mid1 else GREY, anc, 11.5, 'bold')
    A.label(r1, '(2.25, 5.5)', 26, 36, GREEN, 'start', 11.5, 'bold')
    s.text(360, 455, 'Orange: first midpoint. Green: the first piece with both ends inside. Halving again closes in on the same answer.', 12, weight='bold')
    s.save('sweep-clip-midpoint.svg', OUT)


# ---------------------------------------------------------------- lesson 16: Cyrus-Beck
DIAMOND = [(4, 0), (8, 4), (4, 8), (0, 4)]
CB_P0, CB_P1 = (1, 1), (7, 6)


def cyrus_beck(poly, p0, p1):
    D = (p1[0] - p0[0], p1[1] - p0[1])
    tE, tL, rows = 0.0, 1.0, []
    n = len(poly)
    for i in range(n):
        a, b = poly[i], poly[(i + 1) % n]
        e = (b[0] - a[0], b[1] - a[1])
        N = (e[1], -e[0])          # outward for an anticlockwise polygon
        num = N[0] * (a[0] - p0[0]) + N[1] * (a[1] - p0[1])
        den = N[0] * D[0] + N[1] * D[1]
        if den == 0:
            rows.append((a, b, N, None, 'parallel'))
            continue
        t = num / den
        kind = 'entering' if den < 0 else 'leaving'
        rows.append((a, b, N, t, kind))
        if den < 0:
            tE = max(tE, t)
        else:
            tL = min(tL, t)
    return tE, tL, rows


def cyrus_beck_picture():
    tE, tL, rows = cyrus_beck(DIAMOND, CB_P0, CB_P1)
    ts = [round(r[3], 4) for r in rows]
    assert ts == [4.0, 0.9091, -4.0, 0.1818], ts
    assert close(tE, 2 / 11, 1e-4) and close(tL, 10 / 11, 1e-4)
    pin, pout = lerp(CB_P0, CB_P1, tE), lerp(CB_P0, CB_P1, tL)
    assert close(pin, (2.091, 1.909), 1e-3) and close(pout, (6.455, 5.545), 1e-3)
    s = Svg(720, 420, 'Cyrus-Beck on a diamond-shaped window with corners (4, 0), (8, 4), (4, 8) and (0, 4). The line runs from '
                      '(1, 1) to (7, 6). Each edge has an outward normal; the line enters across the lower-left edge at t = 2/11, '
                      'the point (2.09, 1.91), and leaves across the upper-right edge at t = 10/11, the point (6.45, 5.55). The kept '
                      'part is between them')
    A = Axes(s, 60, 380, 40, (0, 9), (0, 8))
    A.poly(DIAMOND, BLUE, 2, fill=FILL)
    A.seg(CB_P0, CB_P1, GREY, 2, '6 4')
    A.seg(pin, pout, GREEN, 4)
    A.dot(CB_P0, INK)
    A.label(CB_P0, 'P₀ (1, 1)', 8, 14, size=12)
    A.dot(CB_P1, INK)
    A.label(CB_P1, 'P₁ (7, 6)', 8, -4, size=12)
    A.dot(pin, GREEN, 5.5)
    A.label(pin, 'enter t = 2/11', 12, 18, GREEN, 'start', 12, 'bold')
    A.dot(pout, GREEN, 5.5)
    A.label(pout, 'leave t = 10/11', -12, -10, GREEN, 'end', 12, 'bold')
    for a, b, N, t, kind in rows:
        m = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
        L = math.hypot(*N)
        tip = (m[0] + 1.1 * N[0] / L, m[1] + 1.1 * N[1] / L)
        aarrow(A, m, tip, ORANGE, 2)
    A.label((6.6, 1.2), 'Nᵢ: outward normals', 12, 10, ORANGE, size=12, weight='bold')
    x = 470
    s.text(x, 50, 'each edge gives one t:', 13, weight='bold', anchor='start')
    s.text(x, 72, 'tᵢ = Nᵢ·(P_Eᵢ − P₀) / Nᵢ·D', 13, anchor='start')
    y = 104
    names = ['lower right', 'upper right', 'upper left', 'lower left']
    for nm, (a, b, N, t, kind) in zip(names, rows):
        s.text(x, y, f'{nm}: t = {t:.2f}, {kind}', 12.5, GREEN if (kind == 'entering' and close(t, tE)) or
               (kind == 'leaving' and close(t, tL)) else GREY, 'start', 'bold')
        y += 24
    s.text(x, y + 14, 'N·D < 0: entering;  N·D > 0: leaving', 12, anchor='start')
    s.text(x, y + 38, 't_enter = largest entering, with 0', 12, anchor='start')
    s.text(x, y + 60, 't_leave = smallest leaving, with 1', 12, anchor='start')
    s.text(x, y + 88, 'kept: t from 2/11 to 10/11', 13, GREEN, 'start', 'bold')
    s.save('sweep-cyrus-beck.svg', OUT)


# ---------------------------------------------------------------- lesson 16: Liang-Barsky
def lb_clip(p0, p1, w):
    """Liang-Barsky in exact fractions. Returns (kept_or_None, rows, tE, tL, parallel_outside);
    each row is (edge name, p, q, q/p_or_None, kind)."""
    xmin, ymin, xmax, ymax = w
    x0, y0 = p0
    dx, dy = p1[0] - x0, p1[1] - y0
    specs = [('Left', -dx, x0 - xmin), ('Right', dx, xmax - x0),
             ('Bottom', -dy, y0 - ymin), ('Top', dy, ymax - y0)]
    tE, tL, rows, parallel_outside = Fraction(0), Fraction(1), [], False
    for name, p, q in specs:
        if p == 0:
            kind = 'parallel outside' if q < 0 else 'parallel, no limit'
            parallel_outside = parallel_outside or q < 0
            rows.append((name, p, q, None, kind))
        elif p < 0:
            r = Fraction(q, p)
            rows.append((name, p, q, r, 'entering'))
            tE = max(tE, r)
        else:
            r = Fraction(q, p)
            rows.append((name, p, q, r, 'leaving'))
            tL = min(tL, r)
    if parallel_outside or tE > tL:
        return None, rows, tE, tL, parallel_outside
    kept = ((x0 + tE * dx, y0 + tE * dy), (x0 + tL * dx, y0 + tL * dy))
    return kept, rows, tE, tL, parallel_outside


def cyrus_beck_triangle():
    # Worked example 2: (-1, 2) to (7, 2) against the triangle (0,0), (6,0), (0,6).
    tri = [(0, 0), (6, 0), (0, 6)]
    p0, p1 = (-1, 2), (7, 2)
    tE, tL, rows = cyrus_beck(tri, p0, p1)
    assert rows[0][4] == 'parallel', rows          # bottom edge: N = (0, -6), D = (8, 0), N.D = 0
    a, b, N, _, _ = rows[0]
    assert N[0] * (p0[0] - a[0]) + N[1] * (p0[1] - a[1]) < 0   # inside that half-plane: no limit, no reject
    assert close(tE, 1 / 8, 1e-9) and close(tL, 5 / 8, 1e-9), (tE, tL)
    pin, pout = lerp(p0, p1, tE), lerp(p0, p1, tL)
    assert close(pin, (0, 2), 1e-9) and close(pout, (4, 2), 1e-9), (pin, pout)
    s = Svg(720, 430, 'Cyrus-Beck against a triangular window with corners (0, 0), (6, 0) and (0, 6). The line runs from '
                      '(-1, 2) to (7, 2). It is parallel to the bottom edge and inside that edge\'s half-plane, so that edge '
                      'gives no limit. It enters through the left edge at t = 1/8, the point (0, 2), and leaves through the '
                      'hypotenuse at t = 5/8, the point (4, 2). The kept part runs from (0, 2) to (4, 2)')
    A = Axes(s, 70, 370, 42, (-2, 8), (-1, 7))
    A.poly(tri, BLUE, 2, fill=FILL)
    A.seg(p0, p1, GREY, 2.5, '6 4')
    A.seg(pin, pout, GREEN, 3.5)
    A.dot(pin, GREEN, 5.5)
    A.label(pin, 'enter t = 1/8', -12, 20, GREEN, 'end', 12, 'bold')
    A.dot(pout, GREEN, 5.5)
    A.label(pout, 'leave t = 5/8', 12, 20, GREEN, 'start', 12, 'bold')
    A.label(p0, '(-1, 2)', -8, -14, GREY, 'end', 11.5, 'bold')
    A.label(p1, '(7, 2)', 8, -14, GREY, 'start', 11.5, 'bold')
    for m, tip in (((3, 0), (3, -0.9)), ((3, 3), (3.8, 3.8)), ((0, 3), (-0.9, 3))):
        aarrow(A, m, tip, ORANGE, 2)
    s.text(360, 412, 'Orange arrows: outward normals. Bottom edge: parallel to the line, so no limit from that edge.', 12, weight='bold')
    s.text(360, 40, 'Grey dashed: the whole line. Green: the part inside the triangle, from (0, 2) to (4, 2).', 12, weight='bold')
    s.save('sweep-cb-triangle.svg', OUT)


def clip_lb_several():
    # Worked example 3 (the (0,4)-(6,8) line) and worked example 4 (several clips, one pass),
    # each checked against the Cohen-Sutherland answer from lesson 15.
    kept, _, tE, tL, par = lb_clip((0, 4), (6, 8), (2, 2, 8, 6))
    assert not par and tE == Fraction(1, 3) and tL == Fraction(1, 2), (tE, tL)
    assert kept == ((2, Fraction(16, 3)), (3, 6)), kept
    cs_kept, _ = cs_clip((0, 4), (6, 8), (2, 2, 8, 6))
    assert all(abs(float(x) - float(y)) < 1e-9 for pa, pb in zip(kept, cs_kept) for x, y in zip(pa, pb)), (kept, cs_kept)
    w = (2, 2, 12, 8)
    kept, rows, tE, tL, par = lb_clip((-1, 5), (15, 11), w)
    assert not par and tE == Fraction(3, 16) and tL == Fraction(1, 2), (tE, tL)
    assert kept == ((2, Fraction(49, 8)), (7, 8)), kept
    cs_kept, _ = cs_clip((-1, 5), (15, 11), w)
    assert all(abs(float(x) - float(y)) < 1e-9 for pa, pb in zip(kept, cs_kept) for x, y in zip(pa, pb)), (kept, cs_kept)
    s = Svg(760, 470, 'Liang-Barsky clips the line from (-1, 5) to (15, 11) against the window x from 2 to 12, y from 2 to 8. '
                      'The left edge gives tE = 3/16, the point (2, 6.125); the top edge gives tL = 1/2, the point (7, 8). '
                      'Both ends are found in one pass, with no recoding between cuts. The kept part runs from (2, 6.125) to (7, 8)')
    A = Axes(s, 60, 420, 36, (-2, 16), (1, 12))
    A.poly([(2, 2), (12, 2), (12, 8), (2, 8)], BLUE, 2, fill=FILL)
    A.label((7, 2), 'window', 0, 22, BLUE, 'middle', 12, 'bold')
    A.seg((-1, 5), (15, 11), GREY, 2.5, '6 4')
    A.seg((2, 6.125), (7, 8), GREEN, 3.5)
    A.dot((-1, 5), GREY)
    A.dot((15, 11), GREY)
    A.dot((2, 6.125), ORANGE, 5.5)
    A.label((2, 6.125), '(2, 6.125)  tE = 3/16', 8, 20, ORANGE, size=11.5, weight='bold')
    A.dot((7, 8), ORANGE, 5.5)
    A.label((7, 8), '(7, 8)  tL = 1/2', 8, 20, ORANGE, size=11.5, weight='bold')
    s.text(380, 455, 'Grey dashed: the whole line. Orange dots: the two ends. Green: the kept part, found in one pass.', 12, weight='bold')
    s.save('sweep-lb-several.svg', OUT)


def clip_lb_rejects():
    # Worked example 5: two rejections against [2, 8] x [2, 6], for two different reasons.
    w = (2, 2, 8, 6)
    kept, rows, tE, tL, par = lb_clip((0, 0), (1, 5), w)
    assert kept is None and not par and tE == 2 and tL == 1, (kept, tE, tL)
    assert rows[0][3] == 2 and rows[2][3] == Fraction(2, 5), rows
    kept, rows, tE, tL, par = lb_clip((3, 1), (7, 1), w)
    assert kept is None and par and rows[2][1] == 0 and rows[2][2] == -1, rows
    s = Svg(740, 470, 'Two lines rejected by Liang-Barsky against the window x from 2 to 8, y from 2 to 6. The line from '
                      '(0, 0) to (1, 5) never reaches the window: the left edge gives tE = 2 but tL starts at 1, so tE is past '
                      'tL. The horizontal line from (3, 1) to (7, 1) is parallel to the bottom edge and below it: p = 0 and '
                      'q = -1, so it is rejected. Nothing of either line is kept')
    A = Axes(s, 70, 420, 44, (-1, 10), (0, 9))
    A.poly([(2, 2), (8, 2), (8, 6), (2, 6)], BLUE, 2, fill=FILL)
    A.label((5, 2), 'window', 0, 22, BLUE, 'middle', 12, 'bold')
    A.seg((0, 0), (1, 5), GREY, 2.5, '6 4')
    A.dot((0, 0), GREY)
    A.dot((1, 5), GREY)
    A.label((0, 0), '(0, 0)', -8, 16, GREY, 'end', 11.5, 'bold')
    A.label((1, 5), '(1, 5)', 8, 18, GREY, 'start', 11.5, 'bold')
    A.label((0.5, 2.5), 'tE = 2 > tL = 1', 14, 0, RED, 'start', 11.5, 'bold')
    A.seg((3, 1), (7, 1), GREY, 2.5, '6 4')
    A.dot((3, 1), GREY)
    A.dot((7, 1), GREY)
    A.label((3, 1), '(3, 1)', -8, -14, GREY, 'end', 11.5, 'bold')
    A.label((7, 1), '(7, 1)', 8, -14, GREY, 'start', 11.5, 'bold')
    A.label((5, 1), 'p = 0, q = -1: parallel and outside', 0, 30, RED, 'middle', 11.5, 'bold')
    s.text(370, 455, 'Grey dashed: the two lines. Each is rejected for a different reason, so nothing is kept.', 12, weight='bold')
    s.save('sweep-lb-rejects.svg', OUT)


def clip_lb_corner():
    # Worked example 6: (-2, 4) to (6, 8) touches only the window corner (2, 6): tE = tL = 1/2.
    w = (2, 2, 8, 6)
    kept, rows, tE, tL, par = lb_clip((-2, 4), (6, 8), w)
    assert not par and tE == Fraction(1, 2) == tL, (tE, tL)
    assert kept == ((2, 6), (2, 6)), kept
    cs_kept, _ = cs_clip((-2, 4), (6, 8), w)
    assert all(abs(float(x) - float(y)) < 1e-9 for pa, pb in zip(kept, cs_kept) for x, y in zip(pa, pb)), (kept, cs_kept)
    s = Svg(740, 470, 'Liang-Barsky on the line from (-2, 4) to (6, 8) against the window x from 2 to 8, y from 2 to 6. The '
                      'line touches only the top-left corner (2, 6): the left edge gives tE = 1/2 and the top edge gives '
                      'tL = 1/2, so the visible part is that single point')
    A = Axes(s, 70, 420, 44, (-3, 9), (0, 9))
    A.poly([(2, 2), (8, 2), (8, 6), (2, 6)], BLUE, 2, fill=FILL)
    A.label((5, 2), 'window', 0, 22, BLUE, 'middle', 12, 'bold')
    A.seg((-2, 4), (6, 8), GREY, 2.5, '6 4')
    A.dot((-2, 4), GREY)
    A.label((-2, 4), '(-2, 4)', -8, 16, GREY, 'end', 11.5, 'bold')
    A.dot((6, 8), GREY)
    A.label((6, 8), '(6, 8)', 8, -8, GREY, 'start', 11.5, 'bold')
    A.dot((2, 6), ORANGE, 6)
    A.label((2, 6), '(2, 6): tE = tL = 1/2', 12, 22, ORANGE, 'start', 11.5, 'bold')
    s.text(370, 455, 'Grey dashed: the whole line. Orange dot: the one visible point, the window corner itself.', 12, weight='bold')
    s.save('sweep-lb-corner.svg', OUT)


# ---------------------------------------------------------------- lesson 17: 3D
def matvec(M, v):
    return tuple(sum(M[i][j] * v[j] for j in range(len(v))) for i in range(len(M)))


def rot(axis, deg):
    c, s_ = round(math.cos(math.radians(deg)), 12), round(math.sin(math.radians(deg)), 12)
    return {'x': ((1, 0, 0, 0), (0, c, -s_, 0), (0, s_, c, 0), (0, 0, 0, 1)),
            'y': ((c, 0, s_, 0), (0, 1, 0, 0), (-s_, 0, c, 0), (0, 0, 0, 1)),
            'z': ((c, -s_, 0, 0), (s_, c, 0, 0), (0, 0, 1, 0), (0, 0, 0, 1))}[axis]


AXIS_TURNS = [('z', (1, 0, 0), (0, 1, 0), 'x → y'), ('x', (0, 1, 0), (0, 0, 1), 'y → z'), ('y', (0, 0, 1), (1, 0, 0), 'z → x')]


def rotations_3d():
    for ax, a, b, _ in AXIS_TURNS:
        assert close(matvec(rot(ax, 90), a + (1,)), b + (1,))
    s = Svg(760, 330, 'The three 3D rotations, each by 90 degrees. Rotating about z turns the x direction into y. Rotating '
                      'about x turns y into z. Rotating about y turns z into x. The positive direction always follows the cycle '
                      'x, y, z, x, which is why the y-rotation matrix has its sine signs swapped compared with the other two')

    def P(cx, cy, v, k=70):  # oblique projection: x right, y up, z towards the viewer (down-left)
        return cx + k * (v[0] - 0.55 * v[2]), cy - k * (v[1] - 0.45 * v[2])
    cols = {'x': RED, 'y': GREEN, 'z': BLUE}
    for i, (ax, a, b, lab) in enumerate(AXIS_TURNS):
        cx, cy = 130 + i * 250, 200
        for name, v in (('x', (1, 0, 0)), ('y', (0, 1, 0)), ('z', (0, 0, 1))):
            x, y = P(cx, cy, v, 95)
            arrow(s, cx, cy, x, y, cols[name], 4 if name == ax else 1.6)
            s.text(x + (10 if name != 'z' else -8), y + (4 if name != 'y' else -6), name, 14, cols[name], 'middle', 'bold')
        pa, pb = P(cx, cy, a), P(cx, cy, b)
        pts = [P(cx, cy, tuple(math.cos(t) * ai + math.sin(t) * bi for ai, bi in zip(a, b))) for t in
               [k * math.pi / 2 / 20 for k in range(21)]]
        s.path('M ' + ' L '.join(f'{x:.1f} {y:.1f}' for x, y in pts), ORANGE, 3)
        arrow(s, pts[-2][0], pts[-2][1], pts[-1][0], pts[-1][1], ORANGE, 3)
        s.circle(*pa, 4, INK)
        s.text(cx, 40, f'R_{ax}(90°): {lab}', 15, weight='bold')
        s.text(cx, 62, f'{a} → {b}', 12.5, GREY)
    s.text(380, 312, 'the positive turn always goes round the cycle x → y → z → x;  for R_y that is z → x, so its signs look swapped',
           12.5, ORANGE, 'middle', 'bold')
    s.save('sweep-3d-rotations.svg', OUT)


def homogeneous_blocks():
    pt = (4, 6, 8, 2)
    back = tuple(c / pt[3] for c in pt[:3])
    assert back == (2.0, 3.0, 4.0)
    s = Svg(720, 360, 'The four blocks of a 4 by 4 transformation matrix: the top-left 3 by 3 does rotation, scaling, shear and '
                      'reflection; the right-hand column is translation; the bottom row is perspective; the bottom-right number is '
                      'overall scale. To return from homogeneous coordinates, divide by the last one: (4, 6, 8, 2) is the point '
                      '(2, 3, 4). With a last coordinate of 0, (1, 0, 0, 0) is a direction, not a point')
    x0, y0, c = 60, 60, 56
    colours = {}
    for i in range(4):
        for j in range(4):
            col = BLUE if i < 3 and j < 3 else ORANGE if j == 3 and i < 3 else PURPLE if i == 3 and j < 3 else GREEN
            colours[(i, j)] = col
            s.rect(x0 + j * c, y0 + i * c, c - 4, c - 4, col, opacity=0.18, stroke=col, width=1.5)
            lab = f'a{i + 1}{j + 1}' if col == BLUE else f'b{i + 1}' if col == ORANGE else f'c{j + 1}' if col == PURPLE else 'd'
            s.text(x0 + j * c + c / 2 - 2, y0 + i * c + c / 2 + 3, lab, 13, col, 'middle', 'bold')
    lx = x0 + 4 * c + 20
    for k, (col, txt) in enumerate(((BLUE, 'top-left 3 × 3: rotate, scale, shear, reflect'),
                                    (ORANGE, 'right column: translate'),
                                    (PURPLE, 'bottom row: perspective (0, 0, 0 if none)'),
                                    (GREEN, 'bottom-right: overall scale (1 if none)'))):
        s.rect(lx, 70 + k * 30, 14, 14, col, opacity=0.5)
        s.text(lx + 22, 82 + k * 30, txt, 12.5, anchor='start')
    s.text(lx, 230, 'back to ordinary coordinates: divide by the last number', 13, weight='bold', anchor='start')
    s.text(lx, 256, '(4, 6, 8, 2) → (4/2, 6/2, 8/2) = (2, 3, 4)', 13, GREEN, 'start', 'bold')
    s.text(lx, 282, '(1, 0, 0, 0): last number 0, so a direction (the x axis)', 12.5, GREY, 'start')
    s.text(lx, 308, 'a point is (x, y, z, 1); a direction is (x, y, z, 0)', 12.5, GREY, 'start')
    s.save('sweep-homogeneous-blocks.svg', OUT)


def matmul4(A, B):
    return tuple(tuple(sum(A[i][k] * B[k][j] for k in range(4)) for j in range(4)) for i in range(4))


def t4(tx, ty, tz):
    return ((1, 0, 0, tx), (0, 1, 0, ty), (0, 0, 1, tz), (0, 0, 0, 1))


def s4(sx, sy, sz):
    return ((sx, 0, 0, 0), (0, sy, 0, 0), (0, 0, sz, 0), (0, 0, 0, 1))


def oblique(cx, cy, k):
    # x right, y up, z towards the viewer (down-left), as in rotations_3d
    return lambda v: (cx + k * (v[0] - 0.55 * v[2]), cy - k * (v[1] - 0.45 * v[2]))


def axes_at(s, P, origin, names=('x', 'y', 'z')):
    cols = {'x': RED, 'y': GREEN, 'z': BLUE}
    ends = {'x': (origin[0] + 2.2, origin[1], origin[2]), 'y': (origin[0], origin[1] + 2.2, origin[2]),
            'z': (origin[0], origin[1], origin[2] + 2.2)}
    o = P(origin)
    for name in names:
        e = P(ends[name])
        arrow(s, o[0], o[1], e[0], e[1], cols[name], 2)
        s.text(e[0], e[1] - 8, name, 13, cols[name], 'middle', 'bold')


def translate_scale_3d():
    P0 = (1, 3, 1, 1)
    after_t, after_s = matvec(t4(2, -1, 2), P0), matvec(s4(3, 1, 2), P0)
    assert after_t == (3, 2, 3, 1) and after_s == (3, 3, 2, 1), (after_t, after_s)
    s = Svg(680, 430, 'A point (1, 3, 1) in 3D. Translation by (2, -1, 2) slides it to (3, 2, 3), the same point moved. '
                      'Scaling by (3, 1, 2) about the origin stretches it away from the origin to (3, 3, 2)')
    P = oblique(340, 240, 52)
    axes_at(s, P, (0, 0, 0))
    o = P((0, 0, 0))
    for pt, col in (((1, 3, 1), GREY), ((3, 2, 3), BLUE), ((3, 3, 2), ORANGE)):
        x, y = P(pt)
        s.line(o[0], o[1], x, y, col, 1.2, '4 3')
    a, b, c = P((1, 3, 1)), P((3, 2, 3)), P((3, 3, 2))
    arrow(s, a[0], a[1], b[0], b[1], BLUE, 2)
    arrow(s, a[0], a[1], c[0], c[1], ORANGE, 2)
    for pt, col, lab, dx, dy, anc in (((1, 3, 1), GREY, '(1, 3, 1) start', -12, -12, 'end'),
                                      ((3, 2, 3), BLUE, '(3, 2, 3) after T(2, -1, 2)', 12, 20, 'start'),
                                      ((3, 3, 2), ORANGE, '(3, 3, 2) after S(3, 1, 2)', 12, -14, 'start')):
        x, y = P(pt)
        s.circle(x, y, 5.5, col)
        s.text(x + dx, y + dy, lab, 12.5, col, anc, 'bold')
    s.circle(*o, 3.5, INK)
    s.text(o[0] - 8, o[1] + 20, 'origin', 11, INK, 'end', 'bold')
    s.text(340, 414, 'Blue arrow: a slide — every coordinate only gains its shift. Orange: a stretch away from the origin.', 12, weight='bold')
    s.save('sweep-3d-translate-scale.svg', OUT)


def rotz_point():
    start = matvec(rot('z', 90), (2, 3, 4, 1))[:3]
    assert close(start, (-3.0, 2.0, 4.0)), start
    s = Svg(720, 430, 'The point (2, 3, 4) rotated 90 degrees about the z axis to (-3, 2, 4). The z coordinate stays 4 '
                      'all the way round; the turn happens in the plane z = 4, about its centre (0, 0, 4)')
    P = oblique(360, 225, 38)
    axes_at(s, P, (0, 0, 0))
    z0, z1 = P((0, 0, -1)), P((0, 0, 6.5))
    s.line(z0[0], z0[1], z1[0], z1[1], GREY, 1.5, '6 4')
    arc = []
    for i in range(21):
        t = math.radians(90 * i / 20)
        arc.append(P((2 * math.cos(t) - 3 * math.sin(t), 2 * math.sin(t) + 3 * math.cos(t), 4)))
    s.path('M ' + ' L '.join(f'{x:.1f} {y:.1f}' for x, y in arc), ORANGE, 2.5)
    arrow(s, arc[-2][0], arc[-2][1], arc[-1][0], arc[-1][1], ORANGE, 2.5)
    ctr = P((0, 0, 4))
    for pt, col, lab, dx, dy, anc in (((2, 3, 4), GREY, 'start (2, 3, 4)', 12, -12, 'start'),
                                      ((-3, 2, 4), BLUE, 'after Rz(90°): (-3, 2, 4)', -12, -14, 'end')):
        x, y = P(pt)
        s.circle(x, y, 5.5, col)
        s.text(x + dx, y + dy, lab, 12.5, col, anc, 'bold')
    s.circle(*ctr, 5, RED)
    s.text(ctr[0] + 10, ctr[1] + 22, 'centre of the turn: (0, 0, 4) on the z-axis', 12, RED, 'start', 'bold')
    s.text(360, 414, 'Orange arc: the path in the plane z = 4. The z-axis itself (dashed) never moves.', 12, weight='bold')
    s.save('sweep-3d-rotz-point.svg', OUT)


def rotxy_point():
    rx = matvec(rot('x', 90), (2, 3, 4, 1))[:3]
    ry = matvec(rot('y', 90), (2, 3, 4, 1))[:3]
    assert close(rx, (2.0, -4.0, 3.0)) and close(ry, (4.0, 3.0, -2.0)), (rx, ry)
    s = Svg(720, 465, 'The point (2, 3, 4) rotated 90 degrees about x to (2, -4, 3) and about y to (4, 3, -2). '
                      'About x the x coordinate stays 2; about y the y coordinate stays 3')
    P = oblique(360, 215, 36)
    axes_at(s, P, (0, 0, 0))
    arcx = [P((2, 3 * math.cos(t) - 4 * math.sin(t), 3 * math.sin(t) + 4 * math.cos(t)))
            for t in (math.radians(90 * i / 20) for i in range(21))]
    arcy = [P((2 * math.cos(t) + 4 * math.sin(t), 3, -2 * math.sin(t) + 4 * math.cos(t)))
            for t in (math.radians(90 * i / 20) for i in range(21))]
    s.path('M ' + ' L '.join(f'{x:.1f} {y:.1f}' for x, y in arcx), ORANGE, 2.5)
    arrow(s, arcx[-2][0], arcx[-2][1], arcx[-1][0], arcx[-1][1], ORANGE, 2.5)
    s.path('M ' + ' L '.join(f'{x:.1f} {y:.1f}' for x, y in arcy), BLUE, 2.5)
    arrow(s, arcy[-2][0], arcy[-2][1], arcy[-1][0], arcy[-1][1], BLUE, 2.5)
    for pt, col, lab, dx, dy, anc in (((2, 3, 4), GREY, 'start (2, 3, 4)', -12, -14, 'end'),
                                      ((2, -4, 3), ORANGE, 'after Rx(90°): (2, -4, 3)', -14, -6, 'end'),
                                      ((4, 3, -2), BLUE, 'after Ry(90°): (4, 3, -2)', 14, 4, 'start')):
        x, y = P(pt)
        s.circle(x, y, 5.5, col)
        s.text(x + dx, y + dy, lab, 12.5, col, anc, 'bold')
    o = P((0, 0, 0))
    s.circle(*o, 3.5, INK)
    s.text(360, 450, 'Orange: about x, x stays 2. Blue: about y, y stays 3 — and the signs are swapped, z → x.', 12, weight='bold')
    s.save('sweep-3d-rotxy-point.svg', OUT)


def homogeneous_point():
    assert tuple(c / 4 for c in (8, -12, 16)) == (2.0, -3.0, 4.0)
    assert matvec(t4(5, 5, 5), (3, 0, 1, 0)) == (3, 0, 1, 0)
    s = Svg(720, 410, 'Three homogeneous spellings of one point: (2, -3, 4, 1), (4, -6, 8, 2) and (8, -12, 16, 4) all '
                      'divide by their last number to the same point (2, -3, 4). The arrow is the direction (3, 0, 1, 0): '
                      'last number 0, so it is never divided and translation leaves it alone')
    P = oblique(430, 145, 34)
    axes_at(s, P, (0, 0, 0))
    pt = P((2, -3, 4))
    o = P((0, 0, 0))
    s.line(o[0], o[1], pt[0], pt[1], GREY, 1.2, '4 3')
    s.circle(*pt, 6, BLUE)
    s.text(pt[0], pt[1] + 24, 'the point (2, -3, 4)', 12.5, BLUE, 'middle', 'bold')
    s.text(45, 105, 'all of these are that one point:', 13, weight='bold', anchor='start')
    for k, lab in enumerate(('(2, -3, 4, 1)', '(4, -6, 8, 2)', '(8, -12, 16, 4)')):
        y = 140 + k * 55
        s.text(45, y, lab, 14, BLUE, 'start', 'bold')
        s.text(45, y + 20, 'divide by the last number: ' + ('1' if k == 0 else str(2 ** k)), 11.5, GREY, 'start')
        s.line(215, y - 6, pt[0] - 55, pt[1] - 70 + k * 34, GREY, 1.4)
    d = P((3, 0, 1))
    arrow(s, o[0], o[1], d[0], d[1], PURPLE, 2.5)
    s.text(d[0] + 10, d[1] - 10, '(3, 0, 1, 0): a direction', 12.5, PURPLE, 'start', 'bold')
    s.text(d[0] + 10, d[1] + 8, 'W = 0: never divide', 11.5, PURPLE, 'start')
    s.text(360, 396, 'A point is drawn as a dot. A direction (last number 0) is drawn as an arrow from the origin.', 12, weight='bold')
    s.save('sweep-homogeneous-point.svg', OUT)


def axis_offset():
    rel = (3 - 2, 1 - 1, 2)
    rot_pt = (0 * rel[0] - 1 * rel[1], 1 * rel[0] + 0 * rel[1], rel[2])
    assert rel == (1, 0, 2) and rot_pt == (0, 1, 2)
    final = tuple(2 * v for v in (rot_pt[0] + 2, rot_pt[1] + 1, rot_pt[2]))
    assert final == (4, 4, 4), final
    s = Svg(560, 415, 'Top view (the x, y plane at z = 2) of rotating (3, 1, 2) by 90 degrees about the line through '
                      '(2, 1, 0) parallel to z, then scaling by 2. The axis is the red point (2, 1); the point swings '
                      'a quarter circle to (2, 2), then scaling by 2 sends that to (4, 4) — and z from 2 to 4')
    A = Axes(s, 55, 340, 58, (0, 5), (0, 5))
    arc = [(2 + math.cos(t), 1 + math.sin(t)) for t in (math.pi / 2 * i / 20 for i in range(21))]
    A.s.path('M ' + ' L '.join(f'{A.X(x):.1f} {A.Y(y):.1f}' for x, y in arc), ORANGE, 2.5)
    A.seg((2, 1), (3, 1), GREY, 1.5, '5 4')
    A.seg((2, 1), (2, 2), GREY, 1.5, '5 4')
    for p, col, lab, dx, dy, anc in (((3, 1), GREY, 'start (3, 1)', 10, -14, 'start'),
                                     ((2, 2), BLUE, 'after rotate + move back: (2, 2)', 10, -12, 'start'),
                                     ((4, 4), ORANGE, 'after scaling by 2: (4, 4)', 10, -8, 'start')):
        A.dot(p, col, 5.5)
        A.label(p, lab, dx, dy, col, anc, 12, 'bold')
    A.dot((2, 1), RED, 6)
    A.label((2, 1), 'axis point (2, 1)', -10, 24, RED, 'end', 12, 'bold')
    s.text(280, 400, 'Top view: z stays 2 during the turn, then scaling doubles it to 4. The red point never moves.', 11.5, weight='bold')
    s.save('sweep-axis-offset.svg', OUT)


def draw_cone(s, P, apex, base, rim, col, apex_lab, base_lab, aanc, ldx=10, ldy=-10, banc='start', bdx=10, bdy=16):
    rim_xy = [P(p) for p in rim]
    n = len(rim_xy)
    i_min = min(range(n), key=lambda i: rim_xy[i][0])
    i_max = max(range(n), key=lambda i: rim_xy[i][0])
    i_top = min(range(n), key=lambda i: rim_xy[i][1])

    def arc(i, j, step):
        out, k = [], i
        while True:
            out.append(rim_xy[k])
            if k == j:
                return out
            k = (k + step) % n

    def idx_arc(i, j, step):
        out, k = [], i
        while True:
            out.append(k)
            if k == j:
                return out
            k = (k + step) % n

    side = idx_arc(i_min, i_max, 1) if i_top in idx_arc(i_min, i_max, 1) else idx_arc(i_min, i_max, -1)
    arc_pts = [rim_xy[i] for i in side]
    ax, ay = P(apex)
    s.path(f'M {ax:.1f} {ay:.1f} L ' + ' L '.join(f'{x:.1f} {y:.1f}' for x, y in arc_pts) + ' Z', col, 1.8, fill=col + '2e')
    s.path('M ' + ' L '.join(f'{x:.1f} {y:.1f}' for x, y in rim_xy) + ' Z', col, 1.8, fill='none')
    for p, lab, dx, dy, anc in ((apex, apex_lab, ldx, ldy, aanc), (base, base_lab, bdx, bdy, banc)):
        x, y = P(p)
        s.circle(x, y, 5, col)
        s.text(x + dx, y + dy, lab, 12, col, anc, 'bold')


def rim_points(base, u, v, r, n=48):
    return [tuple(base[i] + r * (math.cos(t) * u[i] + math.sin(t) * v[i]) for i in range(3))
            for t in (2 * math.pi * i / n for i in range(n))]


def cone_q4():
    M = matmul4(t4(1, 4, -3), matmul4(rot('z', 135), s4(2, 2 * math.sqrt(2), 2)))
    assert close(matvec(M, (0, 1, 0, 1))[:3], (-1.0, 2.0, -3.0)), matvec(M, (0, 1, 0, 1))
    assert close(matvec(M, (0, 0, 0, 1))[:3], (1.0, 4.0, -3.0))
    assert round(math.dist(matvec(M, (0.5, 0, 0, 1))[:3], (1, 4, -3)), 6) == 1.0
    assert abs(math.dist((-1, 2, -3), (1, 4, -3)) - 2 * math.sqrt(2)) < 1e-9
    s = Svg(700, 475, 'The SSG 511 cone before and after: grey, apex (0, 1, 0), base centred at the origin, radius 0.5. '
                      'Blue: apex (-1, 2, -3), base centred at (1, 4, -3), radius 1. The height grows from 1 to 2 '
                      'square roots of 2, and the axis turns from pointing along y to pointing along (-1, -1, 0)')
    P = oblique(350, 345, 44)
    axes_at(s, P, (0, 0, 0))
    draw_cone(s, P, (0, 1, 0), (0, 0, 0), rim_points((0, 0, 0), (1, 0, 0), (0, 0, 1), 0.5), GREY,
              'apex (0, 1, 0)', 'base centre: origin, radius 0.5', 'start', 10, -14, 'start', 12, 26)
    rt2 = 1 / math.sqrt(2)
    rim1 = rim_points((1, 4, -3), (-rt2, rt2, 0), (0, 0, 1), 1.0)
    draw_cone(s, P, (-1, 2, -3), (1, 4, -3), rim1, BLUE,
              'apex (-1, 2, -3)', 'base centre (1, 4, -3), radius 1', 'end', -12, -14, 'middle', 0, -56)
    s.text(350, 460, 'Grey: before. Blue: after scale (2, 2√2, 2), rotate about z by 135°, then translate (1, 4, -3).', 12, weight='bold')
    s.save('sweep-3d-cone.svg', OUT)


def cone_practice():
    M = matmul4(t4(2, 0, 0), matmul4(rot('z', -90), s4(2, 2, 2)))
    assert close(matvec(M, (0, 1, 0, 1))[:3], (4.0, 0.0, 0.0)), matvec(M, (0, 1, 0, 1))
    assert close(matvec(M, (0, 0, 0, 1))[:3], (2.0, 0.0, 0.0))
    assert close(matvec(M, (0.5, 0, 0, 1))[:3], (2.0, -1.0, 0.0))
    s = Svg(700, 475, 'A second cone before and after: grey, apex (0, 1, 0), base centred at the origin, radius 0.5. '
                      'Blue: apex (4, 0, 0), base centred at (2, 0, 0), radius 1, axis along x. Reached by scaling '
                      'by 2, rotating about z by -90 degrees, then translating by (2, 0, 0)')
    P = oblique(320, 345, 44)
    axes_at(s, P, (0, 0, 0))
    draw_cone(s, P, (0, 1, 0), (0, 0, 0), rim_points((0, 0, 0), (1, 0, 0), (0, 0, 1), 0.5), GREY,
              'apex (0, 1, 0)', 'base centre: origin, radius 0.5', 'end', -12, -14, 'end', -12, 58)
    rim1 = rim_points((2, 0, 0), (0, 1, 0), (0, 0, 1), 1.0)
    draw_cone(s, P, (4, 0, 0), (2, 0, 0), rim1, BLUE,
              'apex (4, 0, 0)', 'base centre (2, 0, 0), radius 1', 'start', 12, -14, 'middle', 0, 78)
    s.text(350, 460, 'Grey: before. Blue: after scale by 2, rotate about z by -90°, then translate (2, 0, 0).', 12, weight='bold')
    s.save('sweep-3d-cone-practice.svg', OUT)


# ---------------------------------------------------------------- lesson 18: Chaikin
def chaikin_corner():
    P = [(0, 0), (4, 4), (8, 0)]
    Q0, R0 = lerp(P[0], P[1], 0.25), lerp(P[0], P[1], 0.75)
    Q1, R1 = lerp(P[1], P[2], 0.25), lerp(P[1], P[2], 0.75)
    assert (Q0, R0, Q1, R1) == ((1, 1), (3, 3), (5, 3), (7, 1))
    s = Svg(720, 340, 'One round of Chaikin\'s algorithm on the corner P0 (0, 0), P1 (4, 4), P2 (8, 0). On each edge, Q sits a '
                      'quarter of the way along and R three quarters: Q0 (1, 1), R0 (3, 3), Q1 (5, 3), R1 (7, 1). Joining Q0, R0, '
                      'Q1, R1 cuts the sharp corner at P1 off with the short edge from (3, 3) to (5, 3)')
    A = Axes(s, 70, 300, 60, (0, 8), (0, 4), ticks=False)
    A.poly(P, GREY, 2, close=False, dash='6 4')
    A.s.path(f'M {A.X(3)} {A.Y(3)} L {A.X(4)} {A.Y(4)} L {A.X(5)} {A.Y(3)} Z', RED, 1, fill=RED + '33')
    A.poly([Q0, R0, Q1, R1], BLUE, 3.5, close=False)
    for p, n in zip(P, ('P0', 'P1', 'P2')):
        A.dot(p, GREY)
        A.label(p, f'{n} {p}', 0, 20 if n != 'P1' else -10, GREY, 'middle', 12)
    for p, n, dx, dy, anc in ((Q0, 'Q0', 10, 14, 'start'), (R0, 'R0', -10, -8, 'end'), (Q1, 'Q1', 10, -8, 'start'),
                              (R1, 'R1', 10, -8, 'start')):
        A.dot(p, BLUE, 5.5)
        A.label(p, f'{n} ({fmt(p[0])}, {fmt(p[1])})', dx, dy, BLUE, anc, 12, 'bold')
    A.label((4, 3.4), 'corner cut off', 0, 34, RED, 'middle', 12, 'bold')
    s.text(360, 30, 'Q = ¾P_i + ¼P_i+1 (a quarter along);   R = ¼P_i + ¾P_i+1 (three quarters along)', 13, weight='bold')
    s.save('sweep-chaikin-corner.svg', OUT)


def chaikin_step(pts, closed=True):
    idx = [(pts[i], pts[(i + 1) % len(pts)]) for i in range(len(pts))] if closed else \
        [(pts[i], pts[i + 1]) for i in range(len(pts) - 1)]
    out = []
    for a, b in idx:
        out += [lerp(a, b, 0.25), lerp(a, b, 0.75)]
    return out


def chaikin_square():
    SQ = [(0, 0), (4, 0), (4, 4), (0, 4)]
    R1 = chaikin_step(SQ)
    assert R1 == [(1, 0), (3, 0), (4, 1), (4, 3), (3, 4), (1, 4), (0, 3), (0, 1)], R1
    s = Svg(600, 430, 'One round of Chaikin\'s algorithm on the closed square (0, 0), (4, 0), (4, 4), (0, 4). '
                      'The eight new points (1, 0), (3, 0), (4, 1), (4, 3), (3, 4), (1, 4), (0, 3), (0, 1) lie on '
                      'the square\'s edges and join into an octagon. The left edge, drawn red dashed, is the wrap '
                      'edge from P3 (0, 4) back to P0 (0, 0): a closed square has 4 edges, not 3')
    A = Axes(s, 100, 350, 65, (0, 4), (0, 4), ticks=False)
    A.poly(SQ, GREY, 2, dash='6 4')
    A.seg((0, 4), (0, 0), RED, 2.5, dash='7 5')
    A.poly(R1, BLUE, 3.5, fill=BLUE + '17')
    for p, n in zip(SQ, ('P0', 'P1', 'P2', 'P3')):
        A.dot(p, GREY, 3.5)
    for p, dx, dy, anc in ((R1[0], 0, 20, 'middle'), (R1[1], 0, 20, 'middle'), (R1[2], 12, 4, 'start'),
                           (R1[3], 12, 4, 'start'), (R1[4], 0, -10, 'middle'), (R1[5], 0, -10, 'middle'),
                           (R1[6], -12, 4, 'end'), (R1[7], -12, 4, 'end')):
        A.dot(p, BLUE, 5.5)
        A.label(p, f'({fmt(p[0])}, {fmt(p[1])})', dx, dy, BLUE, anc, 12, 'bold')
    A.label(SQ[0], 'P0 (0, 0)', 0, 20, GREY, 'middle', 11)
    A.label(SQ[1], 'P1 (4, 0)', 0, 20, GREY, 'middle', 11)
    A.label(SQ[2], 'P2 (4, 4)', 0, -10, GREY, 'middle', 11)
    A.label(SQ[3], 'P3 (0, 4)', 0, -10, GREY, 'middle', 11)
    s.text(300, 28, 'One Chaikin round on the closed square: 4 points become 8', 13, weight='bold')
    s.text(300, 48, 'red dashed on the left is the wrap edge P3 to P0', 12, RED, 'middle', 'bold')
    s.save('sweep-chaikin-square.svg', OUT)


def chaikin_round2():
    SQ = [(0, 0), (4, 0), (4, 4), (0, 4)]
    R1 = chaikin_step(SQ)
    R2 = chaikin_step(R1)
    assert len(R2) == 16 and R2[0] == (1.5, 0) and R2[1] == (2.5, 0), R2[:2]
    assert R2[2] == (3.25, 0.25) and R2[3] == (3.75, 0.75), R2[2:4]
    s = Svg(600, 430, 'A second round of Chaikin\'s algorithm on the square from the first round\'s octagon: 8 points '
                      'become 16. The bottom edge (1, 0) to (3, 0) stays on the square\'s side, giving (1.5, 0) and '
                      '(2.5, 0). The diagonal edge (3, 0) to (4, 1), drawn orange dashed, gives (3.25, 0.25) and '
                      '(3.75, 0.75), which lie inside the square, off its boundary. The old point (3, 0) is thrown away')
    A = Axes(s, 100, 350, 65, (0, 4), (0, 4), ticks=False)
    A.poly(R1, GREY, 2, dash='6 4')
    A.seg((3, 0), (4, 1), ORANGE, 3, dash='7 5')
    A.poly(R2, BLUE, 3.5, fill=BLUE + '17')
    for p in R2:
        A.dot(p, BLUE, 3.5)
    for p, dx, dy, anc in ((R2[0], 0, 20, 'middle'), (R2[1], 0, 20, 'middle'),
                           (R2[2], 10, 18, 'start'), (R2[3], 18, -8, 'start')):
        A.dot(p, BLUE, 5.5)
        A.label(p, f'({fmt(p[0])}, {fmt(p[1])})', dx, dy, BLUE, anc, 12, 'bold')
    A.label((3, 0), 'old (3, 0) thrown away', -10, -14, GREY, 'end', 11.5, 'bold')
    s.text(300, 28, 'Round 2 on the square: 8 points become 16', 13, weight='bold')
    s.text(300, 48, 'orange dashed: one round-1 edge, (3, 0) to (4, 1)', 12, ORANGE, 'middle', 'bold')
    s.save('sweep-chaikin-round2.svg', OUT)


def chaikin_open():
    P = [(0, 0), (4, 4), (8, 0)]
    dropped = chaikin_step(P, closed=False)
    assert dropped == [(1, 1), (3, 3), (5, 3), (7, 1)], dropped
    kept = [P[0]] + dropped + [P[-1]]
    assert kept == [(0, 0), (1, 1), (3, 3), (5, 3), (7, 1), (8, 0)]
    s = Svg(760, 380, 'Chaikin\'s algorithm on the open corner P0 (0, 0), P1 (4, 4), P2 (8, 0). Applying the rule to '
                      'both edges and dropping the endpoints gives (1, 1), (3, 3), (5, 3), (7, 1): the curve shrinks '
                      'in from both ends, shown by the red dashed segments. Keeping the original endpoints gives '
                      '(0, 0), (1, 1), (3, 3), (5, 3), (7, 1), (8, 0), the blue polyline, which still starts and ends '
                      'where the corner did')
    A = Axes(s, 70, 310, 60, (0, 8), (0, 4), ticks=False)
    A.poly(P, GREY, 2, dash='6 4', close=False)
    A.poly(kept, BLUE, 4, close=False)
    A.seg(P[0], dropped[0], RED, 2.5, dash='7 5')
    A.seg(dropped[-1], P[-1], RED, 2.5, dash='7 5')
    for p, n in ((P[0], 'P0 (0, 0)'), (P[1], 'P1 (4, 4)'), (P[-1], 'P2 (8, 0)')):
        A.dot(p, GREY, 4)
        A.label(p, n, 0, 20 if p != P[1] else -10, GREY, 'middle', 12)
    for p in kept:
        A.dot(p, BLUE, 5)
    A.label(dropped[0], '(1, 1) new start', -10, -10, BLUE, 'end', 12, 'bold')
    A.label(dropped[-1], '(7, 1) new end', 10, -10, BLUE, 'start', 12, 'bold')
    s.text(380, 30, 'Open corner: keep the endpoints (blue), or the curve shrinks in (red dashed)', 13, weight='bold')
    s.save('sweep-chaikin-open.svg', OUT)


def chaikin_triangle():
    T = [(-4, 0), (4, 0), (0, 6)]
    R1 = chaikin_step(T)
    assert R1 == [(-2, 0), (2, 0), (3, 1.5), (1, 4.5), (-1, 4.5), (-3, 1.5)], R1
    s = Svg(640, 460, 'One round of Chaikin\'s algorithm on the closed triangle (-4, 0), (4, 0), (0, 6). The six new '
                      'points are (-2, 0), (2, 0), (3, 1.5), (1, 4.5), (-1, 4.5), (-3, 1.5): the sloping edges give '
                      'exact halves like (3, 1.5), which are the true quarter and three-quarter points, not roundings')
    A = Axes(s, 110, 380, 55, (-4, 4), (0, 6))
    A.poly(T, GREY, 2, dash='6 4')
    A.poly(R1, BLUE, 3.5, fill=BLUE + '17')
    for p, n, (dx, dy, anc) in zip(T, ('P0 (-4, 0)', 'P1 (4, 0)', 'P2 (0, 6)'),
                                   ((0, 36, 'middle'), (0, 36, 'middle'), (0, -12, 'middle'))):
        A.dot(p, GREY, 3.5)
        A.label(p, n, dx, dy, GREY, anc, 11)
    for p, dx, dy, anc in ((R1[0], 0, 36, 'middle'), (R1[1], 0, 36, 'middle'), (R1[2], 12, 4, 'start'),
                           (R1[3], 12, -8, 'start'), (R1[4], -12, -8, 'end'), (R1[5], -12, 4, 'end')):
        A.dot(p, BLUE, 5.5)
        A.label(p, f'({fmt(p[0])}, {fmt(p[1])})', dx, dy, BLUE, anc, 12, 'bold')
    s.text(320, 448, 'Closed triangle, one round: exact halves are exact', 12.5, weight='bold')
    s.save('sweep-chaikin-triangle.svg', OUT)


# ---------------------------------------------------------------- lesson 20: quadratic Bezier
QP = [(0, 0), (2, 4), (4, 0)]


def two_p1_pieces():
    t = 0.25
    terms = [(1 - t) ** 2, (1 - t) * t, t * (1 - t), t ** 2]
    assert terms == [0.5625, 0.1875, 0.1875, 0.0625] and sum(terms) == 1
    w = [terms[0], terms[1] + terms[2], terms[3]]
    assert w == [0.5625, 0.375, 0.0625]
    C = tuple(sum(wi * p[k] for wi, p in zip(w, QP)) for k in range(2))
    Q, R = lerp(QP[0], QP[1], t), lerp(QP[1], QP[2], t)
    assert close(C, (1.0, 1.5)) and close(lerp(Q, R, t), C)
    s = Svg(760, 360, 'At t = 0.25, step 4 has four weights: (1 - t) squared = 0.5625 on P0, (1 - t)t = 0.1875 on P1, t(1 - t) '
                      '= 0.1875 on P1 again, and t squared = 0.0625 on P2. Step 5 joins the two P1 pieces into 2(1 - t)t = 0.375. '
                      'The weights add up to 1, and for P0 (0, 0), P1 (2, 4), P2 (4, 0) they give the curve point (1, 1.5), the '
                      'same point the three lerp steps give')
    cols = [BLUE, ORANGE, ORANGE, GREEN]
    labs = ['(1−t)² P0', '(1−t)t P1', 't(1−t) P1', 't² P2']
    for row, (ws, ls, cs, title) in enumerate(((terms, labs, cols, 'step 4: four pieces'),
                                              (w, ['(1−t)² P0', '2(1−t)t P1', 't² P2'], [BLUE, ORANGE, GREEN],
                                               'step 5: the two P1 pieces combined'))):
        y = 80 + row * 110
        s.text(30, y - 14, title, 13.5, weight='bold', anchor='start')
        x = 30
        for v, l, c in zip(ws, ls, cs):
            wpx = v * 400
            s.rect(x, y, wpx - 2, 44, c, opacity=0.35, stroke=c)
            if wpx > 60:
                s.text(x + wpx / 2, y + 20, l, 11.5, weight='bold')
                s.text(x + wpx / 2, y + 36, fmt(v), 11.5)
            else:
                s.text(x + wpx / 2, y + 60, f'{l} = {fmt(v)}', 11, c, 'middle', 'bold')
            x += wpx
    s.text(230, 300, 'at t = 0.25: 0.5625 + 0.375 + 0.0625 = 1', 13, weight='bold')
    A = Axes(s, 480, 300, 60, (0, 4), (0, 4))
    A.poly(QP, GREY, 1.5, close=False, dash='5 4')
    A.s.path(curve_path(A, lambda u: bez(QP, u)), RED, 2.5)
    for p, n in zip(QP, ('P0', 'P1', 'P2')):
        A.dot(p, GREY)
        A.label(p, n, 8, -6, GREY, size=12)
    A.dot(C, GREEN, 6)
    A.label(C, 'C(0.25) = (1, 1.5)', 10, 4, GREEN, size=12.5, weight='bold')
    s.save('sweep-bezier-two-p1-pieces.svg', OUT)


def bernstein(n, i, t):
    return math.comb(n, i) * t ** i * (1 - t) ** (n - i)


def bernstein_cubic():
    half = [bernstein(3, i, 0.5) for i in range(4)]
    assert half == [0.125, 0.375, 0.375, 0.125]
    for i in range(4):  # each weight peaks at t = i/n
        peak = max(range(101), key=lambda k: bernstein(3, i, k / 100)) / 100
        assert close(peak, i / 3, 0.006)
    s = Svg(720, 380, 'The four cubic Bernstein weights B03 to B33 plotted for t from 0 to 1. B03 = (1 - t) cubed starts at 1; '
                      'B33 = t cubed ends at 1; B13 and B23 peak at t = 1/3 and 2/3. At t = 0.5 they are 1/8, 3/8, 3/8 and 1/8, '
                      'and at every t the four add up to 1')
    X = lambda t: 70 + t * 440
    Y = lambda v: 330 - v * 270
    s.line(X(0), Y(0), X(1), Y(0), INK, 1.4)
    s.line(X(0), Y(0), X(0), Y(1.05), INK, 1.4)
    for v in (0, 0.25, 0.5, 0.75, 1):
        s.text(X(0) - 8, Y(v) + 4, fmt(v), 10.5, anchor='end')
        s.text(X(v), Y(0) + 17, fmt(v), 10.5)
    s.text(X(0.5), Y(0) + 38, 't', 12, weight='bold')
    cols = [BLUE, ORANGE, PURPLE, GREEN]
    ts = [k / 100 for k in range(101)]
    for i in range(4):
        s.path(plot_path(X, Y, ts, [bernstein(3, i, t) for t in ts]), cols[i], 3)
    s.line(X(0.5), Y(0), X(0.5), Y(1), GREY, 1, '4 4')
    for i, v in enumerate(half):
        s.circle(X(0.5), Y(v), 4.5, cols[i])
    s.text(X(0.5) + 8, Y(0.375) - 8, '3/8', 12, ORANGE, 'start', 'bold')
    s.text(X(0.5) + 8, Y(0.125) - 8, '1/8', 12, BLUE, 'start', 'bold')
    for i, txt in enumerate(('B₀³ = (1−t)³  on P0', 'B₁³ = 3t(1−t)²  on P1', 'B₂³ = 3t²(1−t)  on P2', 'B₃³ = t³  on P3')):
        s.rect(540, 80 + i * 30, 14, 14, cols[i])
        s.text(562, 92 + i * 30, txt, 12.5, anchor='start')
    s.text(620, 230, 'at t = 0.5:', 12.5, weight='bold')
    s.text(620, 252, '1/8, 3/8, 3/8, 1/8', 12.5)
    s.text(620, 290, 'at every t: they add to 1', 12.5, GREEN, 'middle', 'bold')
    s.save('sweep-bernstein-cubic.svg', OUT)


# ---------------------------------------------------------------- lesson 21: cubic velocity
CP = [(0, 0), (1, 3), (4, 3), (5, 0)]


def bez_cubic_velocity(P, t):
    d = [(P[i + 1][0] - P[i][0], P[i + 1][1] - P[i][1]) for i in range(3)]
    w = [(1 - t) ** 2, 2 * (1 - t) * t, t ** 2]
    return tuple(3 * sum(wi * di[k] for wi, di in zip(w, d)) for k in range(2))


def cubic_velocity():
    v0, vh, v1 = (bez_cubic_velocity(CP, t) for t in (0, 0.5, 1))
    assert v0 == (3, 9) and v1 == (3, -9) and close(vh, (6, 0))
    mid = bez(CP, 0.5)
    assert close(mid, (2.5, 2.25))
    assert close(mid, tuple((CP[0][k] + 3 * CP[1][k] + 3 * CP[2][k] + CP[3][k]) / 8 for k in range(2)))
    h = 1e-6  # the formula matches the slope of the position
    num = tuple((a - b) / (2 * h) for a, b in zip(bez(CP, 0.3 + h), bez(CP, 0.3 - h)))
    assert close(num, bez_cubic_velocity(CP, 0.3), 1e-4)
    s = Svg(720, 440, 'A cubic Bezier from P0 (0, 0) through control points P1 (1, 3) and P2 (4, 3) to P3 (5, 0), with velocity '
                      'arrows drawn at a third of their length. At t = 0 the velocity is 3(P1 - P0) = (3, 9), so the third-length '
                      'arrow ends exactly on P1. At t = 1 it is 3(P3 - P2) = (3, -9), pointing away from P2. At t = 0.5 the point '
                      'is (2.5, 2.25) and the velocity is (6, 0), straight across')
    A = Axes(s, 70, 410, 60, (0, 6), (-3, 3))
    A.poly(CP, GREY, 1.5, close=False, dash='5 4')
    A.s.path(curve_path(A, lambda u: bez(CP, u)), RED, 2.8)
    for p, n in zip(CP, ('P0', 'P1', 'P2', 'P3')):
        A.dot(p, GREY)
        A.label(p, f'{n} {p}', 8, -8, GREY, size=12)
    for t, v, col in ((0, v0, BLUE), (0.5, vh, GREEN), (1, v1, ORANGE)):
        p = bez(CP, t)
        aarrow(A, p, (p[0] + v[0] / 3, p[1] + v[1] / 3), col, 3)
    A.label((1, 3), "B'(0)/3 lands on P1", -10, 26, BLUE, 'end', 12, 'bold')
    A.label((3.5, 2.25), "B'(0.5) = (6, 0)", 0, -10, GREEN, 'middle', 12, 'bold')
    A.label((5.5, -1.5), "B'(1)/3 points away from P2", 10, 0, ORANGE, size=12, weight='bold')
    A.label(mid, 'B(0.5) = (2.5, 2.25)', 0, 32, INK, 'middle', 12, 'bold')
    s.text(560, 40, "B'(0) = 3(P1 − P0) = (3, 9)", 13, BLUE, weight='bold')
    s.text(560, 64, "B'(1) = 3(P3 − P2) = (3, −9)", 13, ORANGE, weight='bold')
    s.text(560, 88, 'arrows drawn at ⅓ length', 12, GREY)
    s.save('sweep-cubic-velocity.svg', OUT)


# ---------------------------------------------------------------- lesson 22: split, flatness
DP = [(1, 2), (3, 8), (8, 9), (7, 3)]


def bezier_split():
    lv = casteljau(DP, 0.5)
    left = [lv[r][0] for r in range(4)]
    right = [lv[3 - r][r] for r in range(4)]
    assert left == [(1, 2), (2.0, 5.0), (3.75, 6.75), (5.125, 7.0)]
    assert right == [(5.125, 7.0), (6.5, 7.25), (7.5, 6.0), (7, 3)]
    for u in (0.1, 0.4, 0.9):
        assert close(bez(left, u), bez(DP, u / 2)) and close(bez(right, u), bez(DP, 0.5 + u / 2))
    s = Svg(720, 420, 'Splitting the cubic P0 (1, 2), P1 (3, 8), P2 (8, 9), P3 (7, 3) at t = 1/2 with de Casteljau. The first '
                      'half has control points (1, 2), (2, 5), (3.75, 6.75), (5.125, 7): the left edge of the triangle of points. '
                      'The second half has (5.125, 7), (6.5, 7.25), (7.5, 6), (7, 3): the right edge. Together the two halves are '
                      'exactly the original curve')
    A = Axes(s, 60, 380, 40, (0, 9), (0, 9))
    A.poly(DP, GREY, 1.2, close=False, dash='5 4')
    for p in lv[1]:
        A.dot(p, GREY, 3)
    A.seg(lv[1][0], lv[1][1], GREY, 1, '2 3')
    A.seg(lv[1][1], lv[1][2], GREY, 1, '2 3')
    A.seg(lv[2][0], lv[2][1], GREY, 1, '2 3')
    A.s.path(curve_path(A, lambda u: bez(DP, u / 2)), BLUE, 3.5)
    A.s.path(curve_path(A, lambda u: bez(DP, 0.5 + u / 2)), ORANGE, 3.5)
    A.poly(left, BLUE, 1.8, close=False)
    A.poly(right, ORANGE, 1.8, close=False)
    for p in left:
        A.dot(p, BLUE, 4.5)
    for p in right:
        A.dot(p, ORANGE, 4.5)
    A.dot(lv[3][0], GREEN, 6.5)
    A.label(lv[3][0], 'B(½) = (5.125, 7)', 8, 26, GREEN, 'start', 12, 'bold')
    for p, n in zip(DP, ('P0', 'P1', 'P2', 'P3')):
        A.label(p, n, 8, 14, GREY, size=12)
    x = 430
    s.text(x, 60, 'first half (t from 0 to ½):', 13, BLUE, 'start', 'bold')
    s.text(x, 82, '(1, 2), (2, 5), (3.75, 6.75), (5.125, 7)', 12.5, BLUE, 'start')
    s.text(x, 104, 'the left edge of the triangle', 12, GREY, 'start')
    s.text(x, 140, 'second half (t from ½ to 1):', 13, ORANGE, 'start', 'bold')
    s.text(x, 162, '(5.125, 7), (6.5, 7.25), (7.5, 6), (7, 3)', 12.5, ORANGE, 'start')
    s.text(x, 184, 'the right edge, read bottom up', 12, GREY, 'start')
    s.text(x, 228, 'each half is a cubic of its own;', 12.5, anchor='start')
    s.text(x, 248, 'together they are the original', 12.5, anchor='start')
    s.save('sweep-bezier-split.svg', OUT)


def flatness(P):
    return math.hypot(P[0][0] - 2 * P[1][0] + P[2][0], P[0][1] - 2 * P[1][1] + P[2][1]) / 4


def split_quad(P):
    lv = casteljau(P, 0.5)
    return [lv[0][0], lv[1][0], lv[2][0]], [lv[2][0], lv[1][1], lv[0][2]]


def flatness_picture():
    P = [(0, 0), (4, 8), (8, 0)]
    assert flatness(P) == 4 and bez(P, 0.5) == (4, 4)
    pieces, levels = [P], [4]
    while max(flatness(p) for p in pieces) > 0.25:
        pieces = [h for p in pieces for h in split_quad(p)]
        levels.append(max(flatness(p) for p in pieces))
    assert levels == [4, 1, 0.25] and len(pieces) == 4
    ends = [pieces[0][0]] + [p[2] for p in pieces]
    assert ends == [(0, 0), (2, 3), (4, 4), (6, 3), (8, 0)]
    s = Svg(720, 360, 'Flatness of the curve with P1 (0, 0), P2 (4, 8), P3 (8, 0). The curve\'s middle point (4, 4) is 4 above '
                      'the chord\'s midpoint (4, 0), and the formula |P1 - 2P2 + P3| / 4 = 16 / 4 = 4 agrees. Each split in half '
                      'divides the flatness by 4: 4, then 1, then 0.25. With a tolerance of 0.25 that takes two levels of '
                      'splitting, and the curve is drawn as 4 straight segments through (0, 0), (2, 3), (4, 4), (6, 3), (8, 0)')
    A = Axes(s, 50, 320, 34, (0, 8), (0, 8))
    A.poly(P, GREY, 1.2, close=False, dash='5 4')
    A.s.path(curve_path(A, lambda u: bez(P, u)), RED, 2.5)
    A.seg((0, 0), (8, 0), INK, 2)
    aarrow(A, (4, 0), (4, 4), ORANGE, 2.5)
    A.label((4, 2), 'δ = 4', 8, 0, ORANGE, size=13, weight='bold')
    A.dot((4, 4), RED)
    A.label((4, 4), '(4, 4)', 8, -8, RED, size=12)
    for p, n in zip(P, ('P1', 'P2', 'P3')):
        A.label(p, n, 8, -6, GREY, size=12)
    B = Axes(s, 400, 320, 34, (0, 8), (0, 8), ticks=False)
    B.s.path(curve_path(B, lambda u: bez(P, u)), RED, 1.5)
    B.poly(ends, BLUE, 3, close=False)
    for p in ends:
        B.dot(p, BLUE, 4.5)
        B.label(p, f'({fmt(p[0])}, {fmt(p[1])})', 0, -10 if p[1] else 18, BLUE, 'middle', 11)
    s.text(536, 22, 'flatness after each split: 4 → 1 → 0.25', 13, weight='bold')
    s.text(536, 42, 'tolerance 0.25: 2 levels, 4 segments', 12.5, BLUE, 'middle', 'bold')
    s.text(186, 22, 'δ = |P1 − 2P2 + P3| / 4 = |(0, −16)| / 4 = 4', 12.5, weight='bold')
    s.save('sweep-bezier-flatness.svg', OUT)


# ---------------------------------------------------------------- lesson 23: B-spline basis
def N(i, k, t, knots):
    if k == 1:
        return 1.0 if knots[i] <= t < knots[i + 1] else 0.0
    a = 0.0 if knots[i + k - 1] == knots[i] else (t - knots[i]) / (knots[i + k - 1] - knots[i]) * N(i, k - 1, t, knots)
    b = 0.0 if knots[i + k] == knots[i + 1] else (knots[i + k] - t) / (knots[i + k] - knots[i + 1]) * N(i + 1, k - 1, t, knots)
    return a + b


def bspline_basis():
    knots, k, n = list(range(8)), 3, 4          # 5 control points, order 3 (quadratic), knots 0..7
    assert len(knots) == n + k + 1
    for t in [2 + j * 0.05 for j in range(60)]:  # the valid range t_{k-1} = 2 to t_{n+1} = 5
        assert close(sum(N(i, k, t, knots) for i in range(n + 1)), 1)
    assert N(2, 1, 2.5, knots) == 1 and close(N(2, 2, 3, knots), 1) and close(N(2, 3, 3.5, knots), 0.75)
    s = Svg(760, 440, 'B-spline basis functions on the knots 0, 1, 2, ..., 7. Top: one function at each order, built by the '
                      'Cox-de Boor recursion: order 1 is a box, 1 on its own interval; order 2 is a tent that peaks at 1; order 3 is '
                      'a smooth bump that peaks at 0.75. Bottom: the five order-3 functions for five control points; between t = 2 '
                      'and t = 5 they always add up to 1, and each is non-zero over only three intervals, which is why moving one '
                      'control point changes only part of the curve')
    cols = [BLUE, ORANGE, PURPLE, GREEN, RED]
    ts = [j / 100 for j in range(701)]

    def panel(y0, h, funcs, title):
        X = lambda t: 60 + t * 90
        Y = lambda v: y0 - v * h
        s.line(X(0), Y(0), X(7), Y(0), INK, 1.2)
        for kk in range(8):
            s.text(X(kk), Y(0) + 15, str(kk), 10.5)
        s.text(X(0) - 6, Y(1) + 4, '1', 10.5, anchor='end')
        s.line(X(0), Y(1), X(7), Y(1), LIGHT, 1, '3 3')
        s.text(30, y0 - h - 16, title, 13, weight='bold', anchor='start')
        for (f, col, lab, at) in funcs:
            s.path(plot_path(X, Y, ts, [f(t) for t in ts]), col, 2.8)
            if lab and at is None:
                pass
            elif lab and isinstance(at, tuple):
                s.text(X(at[0]), Y(at[1]), lab, 12.5, col, 'start', 'bold')
            elif lab:
                s.text(X(at), Y(max(f(at - 0.01), 0.1)) - 8, lab, 12, col, 'middle', 'bold')
        return X, Y
    panel(170, 110, [(lambda t: N(2, 1, t, knots), BLUE, 'N₂,₁: a box (order 1)', (5.3, 0.85)),
                     (lambda t: N(2, 2, t, knots), ORANGE, 'N₂,₂: a tent (order 2)', (5.3, 0.55)),
                     (lambda t: N(2, 3, t, knots), PURPLE, 'N₂,₃: a bump (order 3)', (5.3, 0.25))],
          'one function at orders 1, 2, 3: each order blends two of the order below')
    X, Y = panel(400, 140, [(lambda t, i=i: N(i, 3, t, knots), cols[i], f'N{"₀₁₂₃₄"[i]},₃', i + 1.5) for i in range(5)],
                 'all five order-3 functions: they add to 1 from t = 2 to t = 5')
    s.rect(X(2), Y(1.1), X(5) - X(2), Y(0) - Y(1.1), GREEN, opacity=0.07)
    s.save('sweep-bspline-basis.svg', OUT)


# ---------------------------------------------------------------- lesson 24: plane depth
PLANE = (1, 2, 4, -40)


def zplane(x, y, p=PLANE):
    A_, B_, C_, D_ = p
    return (-A_ * x - B_ * y - D_) / C_


def plane_depth():
    A_, B_, C_, _ = PLANE
    assert zplane(0, 0) == 10
    for y in range(4):
        for x in range(5):
            assert close(zplane(x + 1, y) - zplane(x, y), -A_ / C_)
            if y > 0:
                assert close(zplane(x, y - 1) - zplane(x, y), B_ / C_)
    s = Svg(720, 360, 'Depth across a polygon on the plane x + 2y + 4z - 40 = 0, so z = (40 - x - 2y) / 4. Each pixel to the '
                      'right subtracts A/C = 0.25 from z; each scan line down adds B/C = 0.5. The grid shows z at x from 0 to 4 and '
                      'y from 3 down to 0, every value one addition from its neighbour: from 8.5 at (0, 3) to 9 at (4, 0)')
    c = 76
    x0, y0 = 80, 50
    for row, y in enumerate((3, 2, 1, 0)):
        s.text(x0 - 12, y0 + row * c + c / 2 + 5, f'y = {y}', 12, anchor='end')
        for x in range(5):
            z = zplane(x, y)
            shade = int(255 - (z - 7.4) / 2.6 * 120)
            s.rect(x0 + x * c, y0 + row * c, c - 3, c - 3, f'#{shade:02x}{shade:02x}ff', stroke=BLUE)
            s.text(x0 + x * c + c / 2, y0 + row * c + c / 2 + 5, fmt(z), 14, weight='bold')
    for x in range(5):
        s.text(x0 + x * c + c / 2, y0 + 4 * c + 18, f'x = {x}', 12)
    arrow(s, x0 + 30, y0 - 14, x0 + c + 40, y0 - 14, ORANGE, 2.5)
    s.text(x0 + c + 50, y0 - 10, '→ one pixel right: z − 0.25', 12.5, ORANGE, 'start', 'bold')
    lx = x0 + 5 * c + 24
    arrow(s, lx, y0 + 30, lx, y0 + c + 30, GREEN, 2.5)
    s.text(lx + 10, y0 + 60, '↓ one line down:', 12.5, GREEN, 'start', 'bold')
    s.text(lx + 10, y0 + 80, '   z + 0.5', 12.5, GREEN, 'start', 'bold')
    s.text(lx + 10, y0 + 140, 'plane x + 2y + 4z − 40 = 0', 12.5, anchor='start')
    s.text(lx + 10, y0 + 162, 'z = (40 − x − 2y) / 4', 12.5, anchor='start')
    s.text(lx + 10, y0 + 194, 'A/C = 1/4,  B/C = 2/4', 12.5, anchor='start')
    s.text(lx + 10, y0 + 226, 'one addition per pixel', 12.5, BLUE, 'start', 'bold')
    s.save('sweep-plane-depth.svg', OUT)


# ---------------------------------------------------------------- lesson 25: rendering equation
def rendering_eq():
    angles = (0, 45, 75)
    w = [round(math.cos(math.radians(a)), 2) for a in angles]
    assert w == [1.0, 0.71, 0.26]
    s = Svg(760, 380, 'The rendering equation at one point x on a surface. Light leaving x towards the eye, L_o, is the light '
                      'x emits, L_e, plus the light arriving from every direction over the hemisphere above it, L_i, each weighted '
                      'by the material\'s BRDF and by the cosine of its angle to the normal n. Light straight down the normal counts '
                      'fully (cos 0 = 1); light 45 degrees off counts 0.71; light 75 degrees off, almost grazing, counts 0.26')
    cx, cy, R = 300, 310, 210
    s.line(60, cy, 560, cy, INK, 2.5)
    s.path(f'M {cx - R} {cy} A {R} {R} 0 0 1 {cx + R} {cy}', LIGHT, 2, fill=FILL, dash='6 4')
    s.text(cx, cy - R - 26, 'Ω: every direction above the surface', 12.5, BLUE, weight='bold')
    arrow(s, cx, cy, cx, cy - 120, INK, 2.5)
    s.text(cx + 8, cy - 124, 'n', 15, weight='bold', anchor='start')
    for a, wi, col in zip(angles, w, (GREEN, ORANGE, RED)):
        r = math.radians(-a)
        sx, sy = cx + (R - 15) * math.sin(r), cy - (R - 15) * math.cos(r)
        arrow(s, sx, sy, cx + 0.15 * (sx - cx), cy + 0.15 * (sy - cy), col, 2.5)
        s.text(sx - 8, sy - 4, f'L_i at {a}°: × {fmt(wi)}', 12, col, 'end', 'bold')
    ex, ey = cx + 150, cy - 120
    arrow(s, cx, cy, ex, ey, BLUE, 3)
    s.text(ex + 6, ey - 6, 'L_o towards the eye', 13, BLUE, 'start', 'bold')
    s.circle(cx, cy, 6, INK)
    s.text(cx + 10, cy + 22, 'x', 14, weight='bold', anchor='start')
    s.text(660, 60, 'L_o = L_e + Σ over Ω of', 12.5, weight='bold')
    s.text(660, 80, 'f_r × L_i × cos θ', 12.5, weight='bold')
    s.text(660, 120, 'cos 0° = 1', 12, GREEN, 'middle', 'bold')
    s.text(660, 140, 'cos 45° = 0.71', 12, ORANGE, 'middle', 'bold')
    s.text(660, 160, 'cos 75° = 0.26', 12, RED, 'middle', 'bold')
    s.text(660, 260, 'glancing light counts less', 12, GREY)
    s.save('sweep-rendering-equation.svg', OUT)


# ---------------------------------------------------------------- lesson 28: pipeline
CLIP_PTS = [('A', 4, 2), ('B', 4, 5), ('C', -2, 1)]


def clip_space():
    status = {n: (w > 0 and -w <= x <= w) for n, w, x in CLIP_PTS}
    assert status == {'A': True, 'B': False, 'C': False}
    ndc = {n: x / w for n, w, x in CLIP_PTS}
    assert ndc == {'A': 0.5, 'B': 1.25, 'C': -0.5}
    s = Svg(740, 380, 'Clip space for the x coordinate. A vertex is visible when -w ≤ x ≤ w, the green wedge. A (w = 4, x = 2) '
                      'is inside, and dividing gives x = 0.5 in normalised device coordinates. B (w = 4, x = 5) is outside, '
                      'and gives 1.25, past the edge at 1. C (w = -2, x = 1) is behind the camera; dividing gives -0.5, which '
                      'looks inside, so clipping must happen before the divide')
    X = lambda w: 200 + w * 45
    Y = lambda x: 200 - x * 27
    s.path(f'M {X(0)} {Y(0)} L {X(6)} {Y(6)} L {X(6)} {Y(-6)} Z', GREEN, 1, fill=GREEN + '22')
    s.line(X(-4), Y(0), X(6.4), Y(0), INK, 1.4)
    s.line(X(0), Y(-6), X(0), Y(6), INK, 1.4)
    s.text(X(6.4) + 6, Y(0) + 4, 'w', 14, weight='bold', anchor='start')
    s.text(X(0) + 8, Y(6) + 4, 'x', 14, weight='bold', anchor='start')
    s.line(X(0), Y(0), X(6), Y(6), GREEN, 2)
    s.line(X(0), Y(0), X(6), Y(-6), GREEN, 2)
    s.text(X(6) - 4, Y(6) - 6, 'x = w', 12, GREEN, 'end', 'bold')
    s.text(X(6) - 4, Y(-6) + 16, 'x = −w', 12, GREEN, 'end', 'bold')
    for w in range(-3, 7):
        if w:
            s.text(X(w), Y(0) + 16, str(w), 10)
    s.rect(X(-4), Y(6), X(0) - X(-4), Y(-6) - Y(6), RED, opacity=0.06)
    s.text(X(-2), Y(5), 'w ≤ 0: behind the camera', 12, RED, 'middle', 'bold')
    for n, w, x in CLIP_PTS:
        col = GREEN if status[n] else RED
        s.circle(X(w), Y(x), 6, col)
        s.text(X(w) + 9, Y(x) - 8, f'{n} (w {w}, x {x})', 12, col, 'start', 'bold')
    x0 = 615
    s.text(x0, 60, 'divide by w:', 13, weight='bold')
    s.text(x0, 90, 'A: 2 / 4 = 0.5   inside', 12.5, GREEN, 'middle', 'bold')
    s.text(x0, 116, 'B: 5 / 4 = 1.25  outside', 12.5, RED, 'middle', 'bold')
    s.text(x0, 142, 'C: 1 / −2 = −0.5', 12.5, RED, 'middle', 'bold')
    s.text(x0, 162, 'looks inside, but is behind you', 12, RED)
    s.text(x0, 200, 'so clip while w is still there,', 12.5, weight='bold')
    s.text(x0, 220, 'then divide', 12.5, weight='bold')
    s.save('sweep-clip-space.svg', OUT)


def depth(z, n, f=1000):
    return (1 / n - 1 / z) / (1 / n - 1 / f)


def depth_precision():
    assert close(depth(1, 0.01), 0.99, 1e-4) and close(depth(1, 0.1), 0.9, 1e-4)
    last01, last1 = depth(1000, 0.01) - depth(900, 0.01), depth(1000, 0.1) - depth(900, 0.1)
    assert close(last1 / last01, 10, 0.01)
    levels = [round(v * 2 ** 24) for v in (last01, last1)]
    assert levels == [19, 186], levels
    s = Svg(740, 380, 'Stored depth against distance, with the far plane at 1000. With the near plane at 0.01 (orange), 99 '
                      'percent of the depth range is used up by the first metre, and the last 100 metres, from 900 to 1000, get '
                      'about 19 of the 16.7 million levels of a 24-bit depth buffer. Moving the near plane out to 0.1 (blue) '
                      'leaves 90 percent for the first metre and gives the last 100 metres 186 levels, ten times as many')
    X = lambda z: 70 + (math.log10(z) + 2) / 5 * 430
    Y = lambda d: 320 - d * 260
    s.line(X(0.01), Y(0), X(1000), Y(0), INK, 1.4)
    s.line(X(0.01), Y(0), X(0.01), Y(1), INK, 1.4)
    for z in (0.01, 0.1, 1, 10, 100, 1000):
        s.text(X(z), Y(0) + 17, fmt(z), 10.5)
    s.text(X(1), Y(0) + 38, 'distance z (log scale)', 12, weight='bold')
    for d in (0, 0.5, 0.9, 1):
        s.text(X(0.01) - 8, Y(d) + 4, fmt(d), 10.5, anchor='end')
    s.text(30, Y(1) - 14, 'stored depth', 12, weight='bold', anchor='start')
    for n, col in ((0.01, ORANGE), (0.1, BLUE)):
        zs = [n * 10 ** (k / 60) for k in range(int(60 * math.log10(1000 / n)) + 1)]
        s.path(plot_path(X, lambda d: Y(d), zs, [depth(z, n) for z in zs]), col, 3)
    s.line(X(1), Y(0), X(1), Y(1), GREY, 1, '4 4')
    s.circle(X(1), Y(0.99), 5, ORANGE)
    s.circle(X(1), Y(0.9), 5, BLUE)
    s.text(X(1) - 8, Y(0.99) - 8, 'n = 0.01: 0.99 at 1 m', 12, ORANGE, 'end', 'bold')
    s.text(X(1) + 8, Y(0.9) + 18, 'n = 0.1: 0.90 at 1 m', 12, BLUE, 'start', 'bold')
    x0 = 520
    s.text(x0, 70, 'levels left for the last 100 m', 13, weight='bold', anchor='start')
    s.text(x0, 92, '(900 to 1000, 24-bit buffer):', 12, GREY, 'start')
    s.text(x0, 124, 'near 0.01:  19 levels', 13, ORANGE, 'start', 'bold')
    s.text(x0, 150, 'near 0.1:   186 levels', 13, BLUE, 'start', 'bold')
    s.text(x0, 190, 'push the near plane out 10×,', 12.5, anchor='start')
    s.text(x0, 210, 'get 10× the far precision', 12.5, anchor='start')
    s.save('sweep-depth-precision.svg', OUT)


def normal_matrix():
    tang, n = (1, -1), (1, 1)
    M = ((2, 0), (0, 1))
    t2 = matvec(M, tang)
    wrong = matvec(M, n)
    right = matvec(((0.5, 0), (0, 1)), n)  # (M^-1)^T for a diagonal M is M^-1
    dot = lambda a, b: a[0] * b[0] + a[1] * b[1]
    assert t2 == (2, -1) and wrong == (2, 1) and right == (0.5, 1)
    assert dot(t2, wrong) == 3 and dot(t2, right) == 0
    s = Svg(740, 360, 'Why normals need the inverse transpose. Left: a surface along (1, -1) with normal (1, 1), at right angles. '
                      'Right: after stretching x by 2 the surface runs along (2, -1). Multiplying the normal by the same matrix '
                      'gives (2, 1), which is no longer at right angles (their dot product is 3). The inverse transpose gives '
                      '(0.5, 1), whose dot product with the surface is 0: still a true normal')
    L = Axes(s, 60, 300, 60, (0, 4), (0, 4), ticks=False)
    L.seg((0, 3), (3, 0), INK, 3)
    aarrow(L, (1.5, 1.5), (2.5, 2.5), GREEN, 3)
    L.label((2.5, 2.5), 'n = (1, 1)', 6, -4, GREEN, size=12.5, weight='bold')
    s.text(180, 40, 'before: surface along (1, −1)', 14, weight='bold')
    R = Axes(s, 360, 300, 50, (0, 7), (0, 5), ticks=False)
    R.seg((0, 3), (6, 0), INK, 3)
    p = (3, 1.5)
    aarrow(R, p, (p[0] + wrong[0] * 0.9, p[1] + wrong[1] * 0.9), RED, 3)
    aarrow(R, p, (p[0] + right[0] * 1.6, p[1] + right[1] * 1.6), GREEN, 3)
    R.label((p[0] + wrong[0] * 0.9, p[1] + wrong[1] * 0.9), 'M n = (2, 1): wrong', 6, 4, RED, size=12.5, weight='bold')
    R.label((p[0] + right[0] * 1.6, p[1] + right[1] * 1.6), '(M⁻¹)ᵀ n = (0.5, 1)', -6, -6, GREEN, 'end', 12.5, 'bold')
    s.text(545, 40, 'stretch x by 2: surface along (2, −1)', 14, weight='bold')
    s.text(200, 336, '(2, −1)·(2, 1) = 3: not at right angles', 12.5, RED, weight='bold')
    s.text(540, 336, '(2, −1)·(0.5, 1) = 0: at right angles', 12.5, GREEN, weight='bold')
    s.save('sweep-normal-matrix.svg', OUT)


def translate(tx, ty):
    return ((1, 0, tx), (0, 1, ty), (0, 0, 1))


def matmul(A_, B_):
    return tuple(tuple(sum(A_[i][k] * B_[k][j] for k in range(3)) for j in range(3)) for i in range(3))


WHEELS = [('front wheel', (1.5, -1)), ('back wheel', (-1.5, -1))]


def scene_graph():
    out = {}
    for car in ((10, 2), (14, 2)):
        for name, rel in WHEELS:
            M = matmul(translate(*car), translate(*rel))
            out[(car, name)] = matvec(M, (0, 0, 1))[:2]
    assert out[((10, 2), 'front wheel')] == (11.5, 1) and out[((14, 2), 'front wheel')] == (15.5, 1)
    assert out[((14, 2), 'back wheel')] == (12.5, 1)
    s = Svg(740, 360, 'A scene graph. The world holds the car; the car holds two wheels. Each wheel\'s position is stored '
                      'relative to the car: the front wheel at (1.5, -1). Its world position is the car\'s matrix times the '
                      'wheel\'s: with the car at (10, 2), the front wheel is at (11.5, 1). Move the car to (14, 2) and, without '
                      'touching the wheels, the front wheel is at (15.5, 1) and the back wheel at (12.5, 1)')
    box(s, 120, 30, 140, 40, 'world', GREY)
    box(s, 120, 120, 140, 46, 'car', BLUE, 13, 'at (10, 2) in the world')
    box(s, 20, 230, 160, 46, 'front wheel', ORANGE, 13, '(1.5, −1) from the car')
    box(s, 200, 230, 160, 46, 'back wheel', ORANGE, 13, '(−1.5, −1) from the car')
    s.line(190, 70, 190, 120, GREY, 2)
    s.line(160, 166, 100, 230, GREY, 2)
    s.line(220, 166, 280, 230, GREY, 2)
    s.text(190, 320, 'wheel → world = car → world × wheel → car', 12.5, weight='bold')
    A = Axes(s, 440, 300, 30, (8, 17), (0, 5), ticks=False)
    for (car, col, tag) in (((10, 2), GREY, 'before'), ((14, 2), BLUE, 'after moving the car')):
        A.s.rect(A.X(car[0] - 2), A.Y(car[1] + 1), 4 * 30, 2 * 30, col, opacity=0.2, stroke=col, width=2)
        for name, rel in WHEELS:
            w = out[(car, name)]
            A.s.circle(A.X(w[0]), A.Y(w[1]), 9, col)
        A.label((car[0], car[1] + 1), tag, 0, -10, col, 'middle', 12, 'bold')
    A.label((15.5, 1), '(15.5, 1)', 0, 28, BLUE, 'middle', 11.5, 'bold')
    A.label((12.5, 1), '(12.5, 1)', 0, 28, BLUE, 'middle', 11.5, 'bold')
    A.label((11.5, 1), 'front wheel before: (11.5, 1)', 0, 48, GREY, 'middle', 11.5)
    s.save('sweep-scene-graph.svg', OUT)


# ---------------------------------------------------------------- lesson 29: rasterisation
TRI = [(1, 1), (9, 3), (4, 8)]


def edge(a, b, p):
    return (b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0])


def edge_functions():
    covered = [(x, y) for y in range(10) for x in range(10)
               if all(edge(TRI[i], TRI[(i + 1) % 3], (x + 0.5, y + 0.5)) >= 0 for i in range(3))]
    area = edge(TRI[0], TRI[1], TRI[2]) / 2
    assert area == 25 and len(covered) == 28, len(covered)
    pin, pout = (4.5, 4.5), (7.5, 6.5)
    ein = [edge(TRI[i], TRI[(i + 1) % 3], pin) for i in range(3)]
    eout = [edge(TRI[i], TRI[(i + 1) % 3], pout) for i in range(3)]
    assert ein == [21.0, 15.0, 14.0] and eout == [31.0, -10.0, 29.0], (ein, eout)
    s = Svg(740, 420, 'Rasterising the triangle (1, 1), (9, 3), (4, 8) with edge functions. A pixel is covered when its centre '
                      'gives a positive or zero value for all three edges. The pixel centred at (4.5, 4.5) gives 21, 15 and 14, '
                      'all positive, so it is inside. The centre (7.5, 6.5) gives 31, -10 and 29: the second edge is negative, '
                      'so it is outside. 28 pixel centres are inside, close to the triangle\'s area of 25')
    A = Axes(s, 50, 390, 36, (0, 10), (0, 10))
    for (x, y) in covered:
        A.s.rect(A.X(x), A.Y(y + 1), 36, 36, BLUE, opacity=0.35, stroke=BLUE)
    A.poly(TRI, RED, 2.5)
    for p in TRI:
        A.dot(p, RED, 4)
        A.label(p, f'{p}', -8 if p == (1, 1) else 6, 16 if p == (1, 1) else -6, RED, 'end' if p == (1, 1) else 'start', 11.5, 'bold')
    A.dot(pin, GREEN, 6)
    A.dot(pout, ORANGE, 6)
    x0 = 450
    s.text(x0, 60, 'E(p) = (b_x − a_x)(p_y − a_y) − (b_y − a_y)(p_x − a_x)', 12.5, anchor='start', weight='bold')
    s.text(x0, 100, 'centre (4.5, 4.5):', 13, GREEN, 'start', 'bold')
    s.text(x0, 122, 'E = 21, 15, 14: all ≥ 0, inside', 12.5, GREEN, 'start')
    s.text(x0, 160, 'centre (7.5, 6.5):', 13, ORANGE, 'start', 'bold')
    s.text(x0, 182, 'E = 31, −10, 29: one < 0, outside', 12.5, ORANGE, 'start')
    s.text(x0, 230, '28 pixels covered;', 12.5, BLUE, 'start', 'bold')
    s.text(x0, 250, 'close to the triangle\'s area, 25', 12.5, BLUE, 'start')
    s.text(x0, 290, 'one step right adds a constant to each E,', 12, GREY, 'start')
    s.text(x0, 308, 'so the inner loop is 3 additions, 3 sign tests', 12, GREY, 'start')
    s.save('sweep-edge-functions.svg', OUT)


def blend(src, a, dst):
    return tuple(round(a * s_ + (1 - a) * d, 4) for s_, d in zip(src, dst))


def hexc(c):
    return '#' + ''.join(f'{round(v * 255):02x}' for v in c)


def blend_order():
    white, red, blue = (1, 1, 1), (1, 0, 0), (0, 0, 1)
    rb = blend(blue, 0.5, blend(red, 0.5, white))
    br = blend(red, 0.5, blend(blue, 0.5, white))
    assert blend(red, 0.5, white) == (1, 0.5, 0.5) and rb == (0.5, 0.25, 0.75)
    assert br == (0.75, 0.25, 0.5) and rb != br
    s = Svg(720, 320, 'Blending two half-transparent layers over white, in both orders. Red first, then blue on top: white '
                      'becomes (1, 0.5, 0.5), then (0.5, 0.25, 0.75), a blue-purple. Blue first, then red on top: (0.5, 0.5, 1), '
                      'then (0.75, 0.25, 0.5), a red-purple. Same two layers, different colour, so transparent surfaces must be '
                      'drawn in order, back to front')
    for row, (first, second, mid, res, lab) in enumerate(((red, blue, blend(red, 0.5, white), rb, 'red, then blue on top'),
                                                         (blue, red, blend(blue, 0.5, white), br, 'blue, then red on top'))):
        y = 60 + row * 130
        s.text(30, y - 14, lab, 13.5, weight='bold', anchor='start')
        for k, (c, t) in enumerate(((white, 'white (1, 1, 1)'), (mid, f'{mid}'), (res, f'{res}'))):
            x = 30 + k * 200
            s.rect(x, y, 120, 70, hexc(c), stroke=INK)
            s.text(x + 60, y + 90, t, 12)
            if k < 2:
                arrow(s, x + 128, y + 35, x + 192, y + 35, INK, 2)
                s.text(x + 160, y + 26, f'+ {"red" if (first if k == 0 else second) == red else "blue"} α 0.5', 11, GREY)
    s.text(640, 140, 'C = α·C_src', 13, weight='bold')
    s.text(640, 160, '+ (1 − α)·C_dst', 13, weight='bold')
    s.text(640, 200, 'order changes', 12.5, RED, 'middle', 'bold')
    s.text(640, 218, 'the answer', 12.5, RED, 'middle', 'bold')
    s.save('sweep-blend-order.svg', OUT)


# ---------------------------------------------------------------- lesson 30: microfacets
def microfacets():
    l, v = (-1, 1), (1, 1)
    h = ((l[0] + v[0]) / 2, (l[1] + v[1]) / 2)
    h = (h[0] / math.hypot(*h), h[1] / math.hypot(*h))
    assert close(h, (0, 1))
    smooth = [0, 2, -3, 1, 0, -2, 4, -1]
    rough = [25, -18, 3, -30, 14, -8, 35, -22]
    count = lambda fs: sum(abs(a) <= 5 for a in fs)
    assert count(smooth) == 8 and count(rough) == 1
    s = Svg(740, 360, 'The microfacet idea behind Cook-Torrance. Light comes in at 45 degrees from the left and the viewer is at '
                      '45 degrees on the right, so the half vector h points straight up. Only tiny facets whose normal lies near h '
                      'reflect light to the viewer. On a smooth surface all 8 facets do, giving a small bright highlight; on a '
                      'rough surface only 1 of 8 does, and the rest send light elsewhere, giving a wide dim highlight')
    for k, (fs, lab) in enumerate(((smooth, 'smooth: 8 of 8 facets face h'), (rough, 'rough: 1 of 8 facets faces h'))):
        x0, y0 = 40 + k * 360, 250
        s.text(x0 + 160, 40, lab, 14, weight='bold')
        arrow(s, x0 + 40, 90, x0 + 140, 190, ORANGE, 2.5)
        s.text(x0 + 30, 84, 'light l', 12, ORANGE, 'start', 'bold')
        arrow(s, x0 + 180, 190, x0 + 280, 90, BLUE, 2.5)
        s.text(x0 + 285, 84, 'viewer v', 12, BLUE, 'start', 'bold')
        arrow(s, x0 + 160, 190, x0 + 160, 110, GREEN, 2.5)
        s.text(x0 + 168, 112, 'h', 13, GREEN, 'start', 'bold')
        w = 40
        for i, a in enumerate(fs):
            cx = x0 + w / 2 + i * w
            dx, dy = (w / 2) * math.cos(math.radians(a)), (w / 2) * math.sin(math.radians(a))
            ok = abs(a) <= 5
            col = GREEN if ok else GREY
            s.line(cx - dx, y0 + dy, cx + dx, y0 - dy, col, 3)
            r = math.radians(a)  # the facet's normal, tilted by the same angle
            arrow(s, cx, y0, cx - 22 * math.sin(r), y0 - 22 * math.cos(r), col, 1.4)
        s.line(x0, y0 + 30, x0 + 8 * w, y0 + 30, INK, 1)
    s.text(370, 320, 'D in Cook–Torrance counts the facets that face h; roughness spreads them out', 13, weight='bold')
    s.save('sweep-microfacets.svg', OUT)


# ---------------------------------------------------------------- lesson 31: fBm
def value_noise(seed, n=64):
    rnd = random.Random(seed)
    vals = [rnd.uniform(-1, 1) for _ in range(n + 1)]

    def f(x):
        i = int(math.floor(x)) % n
        u = x - math.floor(x)
        u = u * u * (3 - 2 * u)
        return vals[i] * (1 - u) + vals[i + 1] * u
    return f


def fbm_picture():
    noise = value_noise(7)
    octs = 4
    amps = [1 / 2 ** i for i in range(octs)]
    assert amps == [1, 0.5, 0.25, 0.125] and sum(amps) == 1.875
    xs = [k / 40 for k in range(321)]
    layers = [[amps[i] * noise(2 ** i * x) for x in xs] for i in range(octs)]
    total = [sum(col) for col in zip(*layers)]
    assert max(abs(v) for v in total) <= 1.875
    s = Svg(760, 480, 'Fractal Brownian motion from four octaves of one noise function. Octave 0 has amplitude 1 and slow '
                      'wiggles; each next octave doubles the frequency and halves the amplitude: 0.5, 0.25, 0.125. Added together '
                      'they make a rough, natural-looking profile, like a hillside: big shapes from the first octave, fine detail '
                      'from the last. The sum can never exceed 1 + 0.5 + 0.25 + 0.125 = 1.875')
    cols = [BLUE, ORANGE, PURPLE, GREEN]
    X = lambda x: 190 + x * 68
    for i in range(octs):
        yc = 50 + i * 64
        Y = lambda v, yc=yc: yc - v * 26
        s.line(X(0), yc, X(8), yc, LIGHT, 1)
        s.path(plot_path(X, Y, xs, layers[i]), cols[i], 2.2)
        s.text(20, yc - 2, f'octave {i}', 12.5, cols[i], 'start', 'bold')
        s.text(20, yc + 14, f'× {fmt(amps[i])}, freq {2 ** i}', 11.5, GREY, 'start')
    yc = 390
    Y = lambda v: yc - v * 40
    s.rect(X(0), yc - 70, X(8) - X(0), 140, GREEN, opacity=0.05)
    s.path(plot_path(X, Y, xs, total) + f' L {X(8)} {yc + 70} L {X(0)} {yc + 70} Z', INK, 1.5, fill='#a7c4a0')
    s.text(20, yc - 4, 'sum: fBm', 13.5, weight='bold', anchor='start')
    s.text(20, yc + 14, 'never beyond ±1.875', 11.5, GREY, 'start')
    s.save('sweep-fbm-octaves.svg', OUT)


# ---------------------------------------------------------------- lesson 33: rays
def ray_cast():
    o, d, c, r = (0, 1), (1, 0), (6, 2), 2
    # |o + t d - c|^2 = r^2  ->  t^2 + b t + k = 0 with |d| = 1
    b = 2 * ((o[0] - c[0]) * d[0] + (o[1] - c[1]) * d[1])
    k = (o[0] - c[0]) ** 2 + (o[1] - c[1]) ** 2 - r * r
    disc = b * b - 4 * k
    t1, t2 = (-b - math.sqrt(disc)) / 2, (-b + math.sqrt(disc)) / 2
    assert (b, k, disc) == (-12, 33, 12) and close(t1, 6 - math.sqrt(3)) and close(t2, 6 + math.sqrt(3))
    assert round(t1, 2) == 4.27 and round(t2, 2) == 7.73
    s = Svg(740, 320, 'A ray p(t) = o + t d from o (0, 1) in direction d (1, 0), with marks at t = 1, 2, 3 and so on. It meets a '
                      'circle of radius 2 centred at (6, 2) where (t - 6) squared + 1 = 4, a quadratic with two roots: t = 6 - √3 = '
                      '4.27, where it enters, and t = 6 + √3 = 7.73, where it leaves. The nearer positive root is the hit. Points '
                      'with t below 0 are behind the ray\'s origin and never count')
    A = Axes(s, 80, 290, 50, (-1, 10), (0, 4), ticks=False)
    A.s.circle(A.X(6), A.Y(2), 2 * 50, FILL, BLUE)
    A.seg((-1, 1), (0, 1), GREY, 2, '4 4')
    aarrow(A, (0, 1), (10, 1), INK, 2.5)
    for t in range(1, 10):
        A.s.line(A.X(t), A.Y(1) - 5, A.X(t), A.Y(1) + 5, INK, 1.5)
        A.label((t, 1), f't={t}', 0, 22, GREY, 'middle', 10.5)
    A.dot((0, 1), INK, 5)
    A.label((0, 1), 'o', -4, -10, INK, 'end', 14, 'bold')
    A.label((-0.5, 1), 't < 0: behind', 0, 22, GREY, 'middle', 10.5)
    for t, lab, col, dx, anc in ((t1, 'hit: t = 4.27', GREEN, -8, 'end'), (t2, 'exit: t = 7.73', ORANGE, 8, 'start')):
        A.dot((t, 1), col, 6.5)
        A.label((t, 1), lab, dx, -12, col, anc, 12, 'bold')
    A.label((6, 2), 'centre (6, 2), r = 2', 0, 0, BLUE, 'middle', 12, 'bold')
    s.text(370, 26, 'p(t) = o + t d;   (t − 6)² + 1 = 4   →   t = 6 ± √3', 13.5, weight='bold')
    s.save('sweep-ray-cast.svg', OUT)


def mc_noise():
    rnd = random.Random(2026)
    truth = math.pi / 4  # fraction of a pixel covered by a quarter disc
    Ns = [1, 4, 16, 64, 256, 1024]
    rms = []
    for n in Ns:
        errs = []
        for _ in range(400):
            hits = sum(rnd.random() ** 2 + rnd.random() ** 2 <= 1 for _ in range(n))
            errs.append((hits / n - truth) ** 2)
        rms.append(math.sqrt(sum(errs) / len(errs)))
    for a, b in zip(rms, rms[1:]):
        assert 1.6 < a / b < 2.5, (a, b)
    s = Svg(720, 380, 'Measured noise of a Monte Carlo estimate against the number of samples per pixel, on log scales. Each '
                      'dot is the root-mean-square error over 400 runs of estimating how much of a pixel a quarter disc covers. '
                      'Every 4 times more samples roughly halves the error, following the 1 over √N line: from about 0.42 at 1 '
                      'sample to about 0.013 at 1024')
    X = lambda n: 90 + math.log(n, 4) * 80
    Y = lambda e: 60 + (math.log10(0.5) - math.log10(e)) / 2 * 260
    s.line(X(1), Y(0.005), X(1024), Y(0.005), INK, 1.4)
    s.line(X(1), Y(0.005), X(1), Y(0.5), INK, 1.4)
    for n in Ns:
        s.text(X(n), Y(0.005) + 17, str(n), 10.5)
    s.text(X(32), Y(0.005) + 38, 'samples per pixel, N', 12, weight='bold')
    for e in (0.5, 0.1, 0.05, 0.01, 0.005):
        s.text(X(1) - 8, Y(e) + 4, fmt(e), 10.5, anchor='end')
    s.text(30, 44, 'error (RMS)', 12, weight='bold', anchor='start')
    ref = [rms[0] / math.sqrt(n) for n in Ns]
    s.path(plot_path(X, Y, Ns, ref), GREY, 2, dash='6 4')
    s.text(X(1024) + 6, Y(ref[-1]) + 18, '1/√N', 12, GREY, 'start', 'bold')
    for n, e in zip(Ns, rms):
        s.circle(X(n), Y(e), 6, BLUE)
        s.text(X(n) + 8, Y(e) - 8, f'{e:.3f}', 11, BLUE, 'start', 'bold')
    s.text(560, 330 - 240, '4× the samples', 13, weight='bold')
    s.text(560, 330 - 220, '→ half the noise', 13, weight='bold')
    s.text(560, 330 - 186, 'measured, 400 runs each', 11.5, GREY)
    s.save('sweep-mc-noise.svg', OUT)
    return rms


# ---------------------------------------------------------------- lesson 34: animation
def slerp_picture():
    ts = [0, 0.25, 0.5, 0.75, 1]
    lerp_pts = [(1 - t, t) for t in ts]
    lerp_ang = [round(math.degrees(math.atan2(y, x)), 1) for x, y in lerp_pts]
    slerp_ang = [90 * t for t in ts]
    assert lerp_ang == [0, 18.4, 45, 71.6, 90] and slerp_ang == [0, 22.5, 45, 67.5, 90]
    assert close(math.hypot(*lerp_pts[2]), 0.7071, 1e-4)
    s = Svg(720, 380, 'Interpolating between two unit directions 90 degrees apart, a flat analogue of rotations. Straight-line '
                      'interpolation (orange) cuts across the inside: its halfway point has length 0.71, not 1, and after '
                      'renormalising its angles are 0, 18.4, 45, 71.6 and 90 degrees: uneven, so the turn speeds up and slows '
                      'down. SLERP (blue) moves along the arc in even steps of 22.5 degrees')
    A = Axes(s, 80, 330, 260, (0, 1), (0, 1), ticks=False)
    A.s.path(curve_path(A, lambda u: (math.cos(u * math.pi / 2), math.sin(u * math.pi / 2))), LIGHT, 2)
    A.seg((1, 0), (0, 1), ORANGE, 2, '6 4')
    for t, (x, y), a in zip(ts, lerp_pts, lerp_ang):
        A.dot((x, y), ORANGE, 5)
        A.seg((0, 0), (math.cos(math.radians(a)), math.sin(math.radians(a))), ORANGE, 1, '2 3')
    for a in slerp_ang:
        p = (math.cos(math.radians(a)), math.sin(math.radians(a)))
        A.dot(p, BLUE, 6)
        A.label(p, f'{a:g}°', 8, -4, BLUE, size=11.5, weight='bold')
    A.dot((0, 0), INK)
    A.label((0.5, 0.5), 'lerp halfway: length 0.71', -10, 4, ORANGE, 'end', 12, 'bold')
    A.label((1, 0), 'q₀', 8, 16, size=13, weight='bold')
    A.label((0, 1), 'q₁', -10, 4, INK, 'end', 13, 'bold')
    x0 = 470
    s.text(x0, 70, 'SLERP angles: 0, 22.5, 45, 67.5, 90', 12.5, BLUE, 'start', 'bold')
    s.text(x0, 92, 'even steps: constant turning speed', 12, BLUE, 'start')
    s.text(x0, 132, 'lerp angles: 0, 18.4, 45, 71.6, 90', 12.5, ORANGE, 'start', 'bold')
    s.text(x0, 154, 'uneven, and shorter than 1 in the middle', 12, ORANGE, 'start')
    s.text(x0, 200, 'for real quaternions: check q₀·q₁ first;', 12, GREY, 'start')
    s.text(x0, 218, 'if negative, negate one, or it goes', 12, GREY, 'start')
    s.text(x0, 236, 'the long way round', 12, GREY, 'start')
    s.save('sweep-slerp.svg', OUT)


def rotate_about(p, c, deg):
    a = math.radians(deg)
    x, y = p[0] - c[0], p[1] - c[1]
    return (round(c[0] + x * math.cos(a) - y * math.sin(a), 9), round(c[1] + x * math.sin(a) + y * math.cos(a), 9))


SKIN = [((3, 1), 1.0), ((4, 1), 0.5), ((6, 1), 0.0), ((3, -1), 1.0), ((4, -1), 0.5), ((6, -1), 0.0)]


def skinning():
    elbow = (4, 0)
    posed = []
    for v, w1 in SKIN:
        by1 = v                       # bone 1 stays put
        by2 = rotate_about(v, elbow, 90)
        posed.append(tuple(round(w1 * a + (1 - w1) * b, 9) for a, b in zip(by1, by2)))
    assert posed == [(3, 1), (3.5, 0.5), (3, 2), (3, -1), (4.5, -0.5), (5, 2)], posed
    s = Svg(740, 360, 'Linear blend skinning at an elbow. Bone 1 runs from (0, 0) to the elbow at (4, 0); bone 2 from the elbow '
                      'to (8, 0), then bends up 90 degrees. Vertices near bone 1 follow it fully, vertices on bone 2 follow bone 2, '
                      'and the vertices right at the elbow have weights 0.5 and 0.5: (4, 1) goes to the average of (4, 1) and (3, 0), '
                      'which is (3.5, 0.5), pulled inside the bend. That averaging is why joints thin out when they bend')
    for k, (title, pts, bend) in enumerate((('rest pose', [v for v, _ in SKIN], False), ('bone 2 bent 90°', posed, True))):
        A = Axes(s, 60 + k * 360, 300, 40, (0, 8), (-2, 4), ticks=False)
        s.text(60 + k * 360 + 160, 40, title, 14, weight='bold')
        A.seg((0, 0), (4, 0), BLUE, 6)
        A.seg((4, 0), (4, 4) if bend else (8, 0), ORANGE, 6)
        A.dot((4, 0), INK, 6)
        for (v, w1), p in zip(SKIN, pts):
            col = BLUE if w1 == 1 else ORANGE if w1 == 0 else GREEN
            A.dot(p, col, 5.5)
            if w1 == 0.5 and not bend:
                A.label(p, f'({fmt(p[0])}, {fmt(p[1])})', 0, -10 if p[1] > 0 else 20, GREEN, 'middle', 11, 'bold')
            elif w1 == 0.5:
                A.label(p, f'({fmt(p[0])}, {fmt(p[1])})', -10 if p[1] > 0 else 10, 4, GREEN, 'end' if p[1] > 0 else 'start',
                        11, 'bold')
        if not bend:
            A.label((2, 0), 'bone 1', 0, 24, BLUE, 'middle', 12, 'bold')
            A.label((6, 0), 'bone 2', 0, 24, ORANGE, 'middle', 12, 'bold')
    s.text(370, 340, 'v\' = 0.5 × (bone 1 moves it) + 0.5 × (bone 2 moves it):  (4, 1) → 0.5(4, 1) + 0.5(3, 0) = (3.5, 0.5)',
           12.5, weight='bold')
    s.save('sweep-skinning.svg', OUT)


def rigid_body():
    g, dt = -9.81, 0.2
    x, v, track = (0.0, 0.0), (4.0, 6.0), []
    for _ in range(6):
        track.append((x, v))
        v = (v[0], v[1] + g * dt)              # v' = F/m
        x = (x[0] + v[0] * dt, x[1] + v[1] * dt)  # x' = v (semi-implicit: new v)
    assert close(track[1][1], (4, 4.038)) and close(track[1][0], (0.8, 0.8076))
    assert close(track[3][1], (4, 0.114)) and close(track[3][0], (2.4, 1.2456), 1e-6)
    s = Svg(740, 330, 'A thrown ball integrated in steps of 0.2 seconds, using x\' = v and v\' = F/m with gravity 9.81 m/s². It '
                      'starts at (0, 0) with velocity (4, 6). Each step first changes the velocity by gravity times the step, '
                      '-1.962 in y, then moves the position by the new velocity times the step. After one step the velocity is '
                      '(4, 4.04) and the position (0.8, 0.81); after three steps the ball is near the top at (2.4, 1.25), moving '
                      'almost flat at (4, 0.11)')
    A = Axes(s, 60, 290, 70, (0, 6), (-1, 2), ticks=False)
    A.seg((0, 0), (6, 0), GREY, 1)
    pts = [p for p, _ in track]
    A.poly(pts, GREY, 1.4, close=False, dash='4 4')
    for i, (p, vv) in enumerate(track):
        A.dot(p, BLUE, 5.5)
        aarrow(A, p, (p[0] + vv[0] * 0.12, p[1] + vv[1] * 0.12), ORANGE, 2)
        A.label(p, f'step {i}', 0, 22, BLUE if i in (1, 3) else GREY, 'middle', 10.5, 'bold' if i in (1, 3) else 'normal')
    s.text(600, 180, 'step 1: x (0.8, 0.81)', 12, BLUE, 'middle', 'bold')
    s.text(600, 198, 'v (4, 4.04)', 12, BLUE, 'middle', 'bold')
    s.text(600, 228, 'step 3: x (2.4, 1.25)', 12, BLUE, 'middle', 'bold')
    s.text(600, 246, 'v (4, 0.11): near the top', 12, BLUE, 'middle', 'bold')
    s.text(600, 60, 'each step, dt = 0.2:', 13, weight='bold')
    s.text(600, 84, 'v ← v + (F/m)·dt', 12.5)
    s.text(600, 106, 'x ← x + v·dt', 12.5)
    s.text(600, 140, 'orange: velocity', 12, ORANGE, 'middle', 'bold')
    s.save('sweep-rigid-body-steps.svg', OUT)


# ---------------------------------------------------------------- lesson 35: exercise map
STAGES = [('transforms', [2]), ('rasterise', [3, 4]), ('shade', [1, 5, 6]), ('textures', [7]), ('output', [8])]
RAY = [('ray trace', [9, 10]), ('speed up', [11]), ('meshes', [12])]


def exercise_map():
    nums = sorted(n for _, ns in STAGES + RAY for n in ns)
    assert nums == list(range(1, 13))
    s = Svg(740, 300, 'Where the twelve practice exercises sit. Along the real-time pipeline: exercise 2 builds the transforms, '
                      '3 and 4 rasterise, 1, 5 and 6 shade, 7 handles textures and aliasing, and 8 fixes gamma on the output. '
                      'Along the ray-tracing route: 9 and 10 trace rays and bounces, 11 speeds them up with a BVH, and 12 builds '
                      'mesh normals. Part D points to the classical raster question bank')
    for row, (stages, title, col) in enumerate(((STAGES, 'Parts A and B: the real-time pipeline', BLUE),
                                               (RAY, 'Part C: ray tracing and geometry', ORANGE))):
        y = 70 + row * 110
        s.text(30, y - 16, title, 13.5, col, 'start', 'bold')
        x = 30
        for i, (name, ns) in enumerate(stages):
            box(s, x, y, 120, 54, name, col, 13, 'exercise ' + ', '.join(map(str, ns)))
            if i < len(stages) - 1:
                arrow(s, x + 122, y + 27, x + 140, y + 27, GREY, 1.8)
            x += 142
    s.text(30, 280, 'Part D: classical raster graphics (Bresenham, clipping, transforms, curves) is the SSG 511 question bank',
           12.5, GREY, 'start', 'bold')
    s.save('sweep-exercise-map.svg', OUT)


# ---------------------------------------------------------------- lesson 38: level set
def level_set():
    eps = 2.0  # µm
    phi = lambda d: 1 / (1 + math.exp(d / eps))   # d: distance from the interface, positive into the air
    assert phi(0) == 0.5 and close(phi(-10), 0.9933, 1e-4) and close(phi(10), 0.0067, 1e-4)
    rho_ink, rho_air = 1000, 1.2  # illustrative values
    rho = lambda p: rho_air + (rho_ink - rho_air) * p
    assert close(rho(0.5), 500.6) and close(rho(1), 1000) and close(rho(0), 1.2)
    s = Svg(760, 380, 'The level-set picture of the ink jet. Left: a sketch of the jet leaving the nozzle at about 20 m/s and '
                      'pinching into drops; phi is 1 in the ink, 0 in the air, and the surface is the contour phi = 0.5. Right: '
                      'phi across the surface changes smoothly over a few micrometres, set by epsilon = 2 micrometres, from 0.99 '
                      'at 10 micrometres inside the ink to 0.01 at 10 micrometres out. The density follows phi: with water-like '
                      'ink at 1000 and air at 1.2 kilograms per cubic metre, it is 500.6 on the surface')
    s.rect(20, 120, 60, 120, LIGHT, stroke=GREY)
    s.text(50, 110, 'nozzle', 12, GREY)
    s.rect(80, 160, 120, 40, BLUE, opacity=0.35, stroke=BLUE)
    s.path('M 200 160 Q 225 172 250 166 Q 270 162 280 172 L 280 188 Q 270 198 250 194 Q 225 188 200 200 Z', BLUE, 1.5, fill='#93c5fd')
    s.circle(310, 180, 18, '#93c5fd', BLUE)
    s.circle(360, 180, 18, '#93c5fd', BLUE)
    s.text(140, 185, 'φ = 1: ink', 12, weight='bold')
    s.text(200, 250, 'φ = 0: air', 12, GREY, 'middle', 'bold')
    s.text(200, 140, 'surface: φ = 0.5', 12, BLUE, 'middle', 'bold')
    arrow(s, 90, 290, 200, 290, ORANGE, 2.5)
    s.text(145, 310, 'jet about 20 m/s', 12, ORANGE, 'middle', 'bold')
    s.text(300, 290, 'surface tension pinches', 11.5, GREY)
    s.text(300, 306, 'the necks into drops', 11.5, GREY)
    X = lambda d: 450 + (d + 10) * 13
    Y = lambda p: 320 - p * 220
    s.line(X(-10), Y(0), X(10), Y(0), INK, 1.4)
    s.line(X(-10), Y(0), X(-10), Y(1.05), INK, 1.4)
    for d in (-10, -5, 0, 5, 10):
        s.text(X(d), Y(0) + 17, str(d), 10.5)
    s.text(X(0), Y(0) + 38, 'distance from the surface (µm): ink ←  → air', 12, weight='bold')
    for p in (0, 0.5, 1):
        s.text(X(-10) - 8, Y(p) + 4, fmt(p), 10.5, anchor='end')
    ds = [k / 10 for k in range(-100, 101)]
    s.path(plot_path(X, Y, ds, [phi(d) for d in ds]), BLUE, 3)
    s.line(X(0), Y(0), X(0), Y(1), GREY, 1, '4 4')
    s.circle(X(0), Y(0.5), 5, ORANGE)
    s.text(X(0) + 8, Y(0.5) - 6, 'φ = 0.5, ρ = 500.6', 12, ORANGE, 'start', 'bold')
    s.text(X(-10) + 4, Y(1) - 12, 'φ (ink fraction)', 12.5, BLUE, 'start', 'bold')
    s.text(X(0), 40, 'ρ = ρ_air + (ρ_ink − ρ_air) φ', 13, weight='bold')
    s.text(X(0), 60, 'ink 1000, air 1.2 kg/m³ (for illustration)', 11.5, GREY)
    s.save('sweep-level-set.svg', OUT)


# ---------------------------------------------------------------- lesson 14: T, S, and composing
SQ = [(1, 1), (2, 1), (2, 2), (1, 2)]


def translate_scale():
    T = [(x + 3, y + 1) for x, y in SQ]
    S = [(2 * x, 0.5 * y) for x, y in SQ]
    assert T == [(4, 2), (5, 2), (5, 3), (4, 3)] and S == [(2, 0.5), (4, 0.5), (4, 1), (2, 1)]
    for (x, y), t in zip(SQ, T):
        assert matvec(((1, 0, 3), (0, 1, 1), (0, 0, 1)), (x, y, 1))[:2] == t
    s = Svg(740, 330, 'Translation and scaling on the square (1, 1), (2, 1), (2, 2), (1, 2). Left: T(3, 1) adds 3 to every x and '
                      '1 to every y, so the square moves to (4, 2) to (5, 3) without changing shape. Right: S(2, 0.5) multiplies '
                      'every x by 2 and every y by 0.5. The square becomes a 2 by 0.5 rectangle from (2, 0.5) to (4, 1), and because '
                      'scaling is about the origin, it also moves')
    for k, (pts, title, col) in enumerate(((T, 'T(3, 1): every point + (3, 1)', BLUE), (S, 'S(2, 0.5): x × 2, y × 0.5', ORANGE))):
        A = Axes(s, 50 + k * 370, 290, 50, (0, 6), (0, 4))
        s.text(50 + k * 370 + 150, 30, title, 14, col, 'middle', 'bold')
        A.poly(SQ, GREY, 2, fill=LIGHT)
        A.poly(pts, col, 2.5, fill=col + '33')
        A.dot((0, 0), INK, 4)
        for a, b in zip(SQ, pts):
            A.seg(a, b, col, 1, '3 3')
        lo, hi = pts[0], pts[2]
        A.label(lo, f'({fmt(lo[0])}, {fmt(lo[1])})', 0, 18, col, 'middle', 11.5, 'bold')
        A.label(hi, f'({fmt(hi[0])}, {fmt(hi[1])})', 6, -6, col, 'start', 11.5, 'bold')
        A.label((1, 2), 'before', 0, -8, GREY, 'start', 11.5)
    s.save('sweep-translate-scale.svg', OUT)


TRI14 = [(3, 2), (5, 2), (3, 5)]


def compose_steps():
    px, py, th = 3, 2, 60
    s1 = [(x - px, y - py) for x, y in TRI14]
    s2 = [rotate_about(p, (0, 0), th) for p in s1]
    s3 = [(round(x + px, 9), round(y + py, 9)) for x, y in s2]
    assert s1 == [(0, 0), (2, 0), (0, 3)]
    assert close(s2[1], (1, 1.732051)) and close(s2[2], (-2.598076, 1.5))
    assert close(s3[1], (4, 3.732051)) and close(s3[2], (0.401924, 3.5)) and s3[0] == (3, 2)
    assert all(close(a, rotate_about(p, (px, py), th)) for a, p in zip(s3, TRI14))
    s = Svg(760, 330, 'Rotating the triangle (3, 2), (5, 2), (3, 5) by 60 degrees about the pivot (3, 2), one matrix at a time, '
                      'reading M = T(3, 2) R(60) T(-3, -2) from right to left. Step 1, T(-3, -2): the pivot moves to the origin, '
                      'giving (0, 0), (2, 0), (0, 3). Step 2, R(60): rotate about the origin, giving (0, 0), (1, 1.73), (-2.6, 1.5). '
                      'Step 3, T(3, 2): move back, giving (3, 2), (4, 3.73), (0.4, 3.5). The pivot never moves')
    steps = ((TRI14, s1, '1. T(−3, −2): pivot to origin'), (s1, s2, '2. R(60°) about the origin'), (s2, s3, '3. T(3, 2): move back'))
    for k, (before, after, title) in enumerate(steps):
        A = Axes(s, 30 + k * 250, 290, 28, (-3, 5), (-1, 6), ticks=False)
        s.line(A.X(A.xr[0]), A.Y(0), A.X(A.xr[1]), A.Y(0), GREY, 1.2)
        s.line(A.X(0), A.Y(-1), A.X(0), A.Y(6), GREY, 1.2)
        s.text(30 + k * 250 + 105, 30, title, 13, weight='bold')
        A.poly(before, GREY, 1.5, fill=LIGHT, dash='4 3')
        A.poly(after, BLUE, 2.5, fill=BLUE + '33')
        A.dot(after[0], RED, 5)
        for p in after[1:]:
            A.dot(p, BLUE, 3.5)
        A.label(after[1], f'({fmt(round(after[1][0], 2))}, {fmt(round(after[1][1], 2))})', 0, -10, BLUE, 'middle', 11, 'bold')
        A.label(after[2], f'({fmt(round(after[2][0], 2))}, {fmt(round(after[2][1], 2))})', -4, -8, BLUE, 'middle', 11, 'bold')
    s.text(380, 318, 'M = T(3, 2) · R(60°) · T(−3, −2): applied right to left', 13, weight='bold')
    s.save('sweep-compose-steps.svg', OUT)


def compose_final():
    # Worked example 5 (row vectors): rotate 60 about (3, 2), scale (2, 0.5) about (3, 2), translate (4, -1).
    def mm(A, B):
        return [[sum(A[i][k] * B[k][j] for k in range(3)) for j in range(3)] for i in range(3)]

    def vm(p, M):
        return [sum(p[k] * M[k][j] for k in range(3)) for j in range(3)]

    def Tr(tx, ty):
        return [[1, 0, 0], [0, 1, 0], [tx, ty, 1]]

    th = math.radians(60)
    Rr = [[math.cos(th), math.sin(th), 0], [-math.sin(th), math.cos(th), 0], [0, 0, 1]]
    M = mm(mm(mm(mm(Tr(-3, -2), Rr), [[2, 0, 0], [0, 0.5, 0], [0, 0, 1]]), Tr(3, 2)), Tr(4, -1))
    assert [[round(v, 3) for v in row] for row in M] == [[1.0, 0.433, 0.0], [-1.732, 0.25, 0.0], [7.464, -0.799, 1.0]], M
    fin = [tuple(round(v, 3) for v in vm([x, y, 1], M)[:2]) for x, y in TRI14]
    assert fin == [(7.0, 1.0), (9.0, 1.866), (1.804, 1.75)], fin
    s = Svg(700, 400, 'Triangle (3, 2), (5, 2), (3, 5) after the full composite in worked example 5, row vectors: rotate 60 degrees '
                      'about (3, 2), scale by (2, 0.5) about (3, 2), then translate by (4, -1). The pivot (3, 2) lands at (7, 1): '
                      'it only took the last translation')
    A = Axes(s, 40, 350, 52, (-1, 10), (0, 6), ticks=False)
    s.line(A.X(-1), A.Y(0), A.X(10), A.Y(0), GREY, 1.2)
    s.line(A.X(0), A.Y(0), A.X(0), A.Y(6), GREY, 1.2)
    A.poly(TRI14, GREY, 2, fill=LIGHT, dash='4 3')
    A.poly(fin, BLUE, 2.5, fill=BLUE + '33')
    for p in fin:
        A.dot(p, BLUE, 4)
    A.label(fin[0], "(3, 2) → (7, 1)  the pivot check", 8, 16, BLUE, 'start', 12, 'bold')
    A.label(fin[1], "(9, 1.87)", 6, -8, BLUE, 'start', 12, 'bold')
    A.label(fin[2], "(1.8, 1.75)", 6, 14, BLUE, 'start', 12, 'bold')
    A.label((3, 5), "before", 6, -8, GREY, 'start', 12)
    s.text(350, 382, 'Rotate 60° about (3, 2), scale (2, 0.5) about (3, 2), translate (4, −1). Grey: before. Blue: after.', 12, weight='bold')
    s.save('sweep-compose-final.svg', OUT)


# ---------------------------------------------------------------- lesson 23: B-spline pieces
BP = [(0, 0), (2, 4), (5, 5), (7, 1), (10, 3)]


def bspline_point(t, P=BP, knots=tuple(range(8)), k=3):
    return tuple(sum(N(i, k, t, list(knots)) * P[i][c] for i in range(len(P))) for c in range(2))


def bspline_pieces():
    j3, j4 = bspline_point(3), bspline_point(4)
    assert close(j3, ((BP[1][0] + BP[2][0]) / 2, (BP[1][1] + BP[2][1]) / 2)) and close(j3, (3.5, 4.5))
    assert close(j4, (6, 3)) and close(bspline_point(2), (1, 2)) and close(bspline_point(4.999999), (8.5, 2), 1e-4)
    s = Svg(740, 360, 'A quadratic B-spline (order 3) with five control points (0, 0), (2, 4), (5, 5), (7, 1), (10, 3) and knots '
                      '0 to 7. The curve is three separate quadratic pieces, for t from 2 to 3, 3 to 4 and 4 to 5, joined smoothly at '
                      't = 3, the point (3.5, 4.5), and t = 4, the point (6, 3). Adding a sixth control point would add a fourth '
                      'piece, still quadratic: the degree does not grow with the number of points')
    A = Axes(s, 50, 320, 44, (0, 10), (0, 6))
    A.poly(BP, GREY, 1.5, close=False, dash='5 4')
    for p, n, dx, dy, anc in zip(BP, ('P0', 'P1', 'P2', 'P3', 'P4'), (8, -8, 8, 0, 8), (-6, 4, -6, 20, -6),
                                 ('start', 'end', 'start', 'middle', 'start')):
        A.dot(p, GREY, 4.5)
        A.label(p, f'{n} {p}', dx, dy, GREY, anc, 11.5)
    for (a, b), col in zip(((2, 3), (3, 4), (4, 4.9999)), (BLUE, ORANGE, GREEN)):
        A.s.path(curve_path(A, bspline_point, 60, a, b), col, 4)
    for t, p in ((3, j3), (4, j4)):
        A.dot(p, INK, 5.5)
        A.label(p, f't = {t}', -10 if t == 3 else 12, -10 if t == 3 else 4, INK, 'end' if t == 3 else 'start', 11.5, 'bold')
    s.text(600, 150, 'joins: t = 3 at (3.5, 4.5)', 12.5, weight='bold')
    s.text(600, 172, 't = 4 at (6, 3)', 12.5, weight='bold')
    s.text(600, 204, 'each join is the midpoint', 12, GREY)
    s.text(600, 222, 'of a control-polygon leg', 12, GREY)
    s.text(600, 40, 'three quadratic pieces:', 13, weight='bold')
    for i, (txt, col) in enumerate((('t from 2 to 3', BLUE), ('t from 3 to 4', ORANGE), ('t from 4 to 5', GREEN))):
        s.text(600, 64 + i * 22, txt, 12.5, col, 'middle', 'bold')
    s.save('sweep-bspline-pieces.svg', OUT)


if __name__ == '__main__':
    for fn in (circle_midpoint, circle_bresenham, rotation_columns, point_clip, cyrus_beck_picture, rotations_3d,
               homogeneous_blocks, chaikin_corner, chaikin_square, chaikin_round2, chaikin_open, chaikin_triangle,
               two_p1_pieces, bernstein_cubic, cubic_velocity, bezier_split,
               flatness_picture, bspline_basis, plane_depth, rendering_eq, clip_space, depth_precision, normal_matrix,
               scene_graph, edge_functions, blend_order, microfacets, fbm_picture, ray_cast, mc_noise, slerp_picture,
               skinning, rigid_body, exercise_map, level_set, translate_scale, compose_steps, compose_final, bspline_pieces,
               clip_classes, clip_corner_reject, clip_several, clip_midpoint,
               cyrus_beck_triangle, clip_lb_several, clip_lb_rejects, clip_lb_corner,
               translate_scale_3d, rotz_point, rotxy_point, homogeneous_point, axis_offset,
               cone_q4, cone_practice):
        fn()
    print('computer graphics sweep diagrams: done')
