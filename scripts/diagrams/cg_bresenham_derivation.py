"""Check Bresenham's derivation for both slopes, and draw the pictures for its steps.

    python3 scripts/diagrams/cg_bresenham_derivation.py      # run from the vault root

Lessons 05 (gentle, 0 < m < 1) and 06 (steep, m > 1) derive p_k, its update and p_0
line by line. This script checks every line of that algebra with exact fractions:

1. p_k written as the closed form (2dy x_k - 2dx y_k + c) equals dx (d_lower - d_upper)
   worked out from the true line, at every step of many lines (and the steep twin).
2. The update is +2dy or +2dy - 2dx (steep: +2dx or +2dx - 2dy), matching the
   running p of the algorithm itself.
3. p_0 = 2dy - dx (steep: 2dx - dy), and the constant c for the lessons' examples.

If an assert fails, the lesson is wrong: fix the lesson, then the number here.
Output: computer-graphics/images/bresenham-update-*.svg, bresenham-start-point.svg.
"""
import os
import random
import sys
from fractions import Fraction as F

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from svgkit import INK, PIX, TRUE, ACCENT, Svg  # noqa: E402
Svg.subscripts = True   # x_k is drawn as x with a lowered k, never with the underscore
from computer_graphics import arrow, arrow_defs, bresenham_trace  # noqa: E402

OUT = os.path.join('computer-graphics', 'images')
ORANGE = '#f59e0b'
MUTED = '#4b5563'


# ---------------------------------------------------------------- the algebra, checked

def gentle_c(dx, dy, b):
    return 2 * dy + dx * (2 * b - 1)


def steep_c(dx, dy, b):
    return 2 * dx * (1 - b) - dy


def check_gentle(x0, y0, x1, y1):
    dx, dy = x1 - x0, y1 - y0
    assert 0 < dy < dx
    m = F(dy, dx)
    b = y0 - m * x0                                    # the start point is on the line
    pts, ps, _ = bresenham_trace(x0, y0, x1, y1)
    for (xk, yk), p in zip(pts, ps):
        y = m * (xk + 1) + b                           # true height at column x_k + 1
        d_lower, d_upper = y - yk, (yk + 1) - y
        assert d_lower - d_upper == 2 * m * (xk + 1) - 2 * yk + 2 * b - 1      # step 3
        assert dx * (d_lower - d_upper) == 2 * dy * xk - 2 * dx * yk + gentle_c(dx, dy, b) == p   # step 4
    assert ps[0] == 2 * dy - dx                         # step 6
    for (a, b2), p, q in zip(zip(pts, pts[1:]), ps, ps[1:]):                  # step 5
        assert q - p == 2 * dy - 2 * dx * (b2[1] - a[1])


def check_steep(x0, y0, x1, y1):
    dx, dy = x1 - x0, y1 - y0
    assert 0 < dx < dy
    m = F(dy, dx)
    b = y0 - m * x0
    pts, ps, _ = bresenham_trace(x0, y0, x1, y1)
    for (xk, yk), p in zip(pts, ps):
        x = (yk + 1 - b) / m                           # true x at row y_k + 1
        d_left, d_right = x - xk, (xk + 1) - x
        assert d_left - d_right == 2 * (yk + 1 - b) * F(dx, dy) - 2 * xk - 1
        assert dy * (d_left - d_right) == 2 * dx * yk - 2 * dy * xk + steep_c(dx, dy, b) == p
    assert ps[0] == 2 * dx - dy
    for (a, b2), p, q in zip(zip(pts, pts[1:]), ps, ps[1:]):
        assert q - p == 2 * dx - 2 * dy * (b2[0] - a[0])


def check_all():
    rnd = random.Random(511)
    for _ in range(400):
        x0, y0 = rnd.randint(-20, 20), rnd.randint(-20, 20)
        a, c = sorted(rnd.sample(range(1, 30), 2))     # 0 < small < big
        check_gentle(x0, y0, x0 + c, y0 + a)
        check_steep(x0, y0, x0 + a, y0 + c)
    # The lessons' examples.
    check_gentle(1, 1, 8, 5); check_gentle(2, 3, 9, 8)
    check_steep(2, 1, 5, 8); check_steep(1, 1, 3, 11)
    # Lesson 05, "Check it with numbers": (1, 1) to (8, 5).
    b = 1 - F(4, 7)
    assert b == F(3, 7) and gentle_c(7, 4, b) == 7
    assert 2 * 4 * 1 - 2 * 7 * 1 + 7 == 1 == 2 * 4 - 7
    assert 2 * 4 * 2 - 2 * 7 * 2 + 7 == -5             # p_1 at (2, 2), as in the table
    # Lesson 06, "Check it with numbers": (2, 1) to (5, 8).
    b = 1 - F(7, 3) * 2
    assert b == F(-11, 3) and steep_c(3, 7, b) == 21
    assert 2 * 3 * 1 - 2 * 7 * 2 + 21 == -1 == 2 * 3 - 7
    assert 2 * 3 * 2 - 2 * 7 * 2 + 21 == 5             # p_1 at (2, 2), as in the table


# ---------------------------------------------------------------- pictures

def update_panels(name, title, steep):
    """Two panels: the step where the second coordinate stays, and the step where it moves."""
    s = Svg(860, 300, title)
    arrow_defs(s)
    c = 70
    cases = [('stays', 0), ('moves', 1)]
    for i, (word, moved) in enumerate(cases):
        ox, oy = 90 + i * 420, 200
        X = lambda u: ox + u * c          # noqa: E731
        Y = lambda v: oy - v * c          # noqa: E731
        start = (0, 0)
        end = (moved, 1) if steep else (1, moved)
        for (u, v) in ((0, 0), (1, 0), (0, 1), (1, 1)):
            fill = PIX if (u, v) == start else (ACCENT if (u, v) == end else '#ffffff')
            s.rect(X(u) - 20, Y(v) - 20, 40, 40, fill, INK, 1.3)
        arrow(s, X(0), Y(0), X(end[0]) - (14 if end[0] else 0), Y(end[1]) + (14 if end[1] else 0), INK, 2)
        s.text(X(0), oy + 42, 'x_k', 12, weight='bold')
        s.text(X(1), oy + 42, 'x_k + 1', 12, weight='bold')
        s.text(X(0) - 30, Y(0) + 4, 'y_k', 12, anchor='end', weight='bold')
        s.text(X(0) - 30, Y(1) + 4, 'y_k + 1', 12, anchor='end', weight='bold')
        tx = ox + 150
        if steep:
            head = f'p_k {"≥ 0" if moved else "< 0"}: x {word}'
            lines = [f'y goes up 1, x goes up {moved}',
                     f'p_k+1 − p_k = 2dx·1 − 2dy·{moved}',
                     '= 2dx − 2dy' if moved else '= 2dx']
        else:
            head = f'p_k {"≥ 0" if moved else "< 0"}: y {word}'
            lines = [f'x goes up 1, y goes up {moved}',
                     f'p_k+1 − p_k = 2dy·1 − 2dx·{moved}',
                     '= 2dy − 2dx' if moved else '= 2dy']
        s.text(ox + 140, 34, head, 13.5, ORANGE if moved else PIX, weight='bold')
        for j, t in enumerate(lines):
            s.text(tx, 110 + j * 24, t, 12.5 if j < 2 else 13.5, INK, 'start', 'bold' if j == 2 else 'normal')
    s.text(430, 288, 'Blue: the pixel just plotted. Green: the next pixel. The change in p depends only on whether the second coordinate moved.',
           11, MUTED)
    s.save(name, OUT)


def start_point():
    """The start point lies on the line, which is how b is found and why p_0 loses its b."""
    x0, y0, x1, y1 = 1, 1, 8, 5
    m = F(y1 - y0, x1 - x0)
    b = y0 - m * x0
    assert b == F(3, 7)
    s = Svg(560, 330, 'The start point (x_0, y_0) is on the line y = mx + b, so b = y_0 − m x_0; for (1, 1) to (8, 5) that is 3/7')
    arrow_defs(s)
    c, ox, oy = 58, 60, 290
    X = lambda u: ox + u * c          # noqa: E731
    Y = lambda v: oy - v * c          # noqa: E731
    arrow(s, X(0), Y(0), X(8.6), Y(0), INK, 1.4)
    arrow(s, X(0), Y(0), X(0), Y(4.6), INK, 1.4)
    for u in range(1, 9):
        s.text(X(u), Y(0) + 18, str(u), 11)
    for v in range(1, 5):
        s.text(X(0) - 10, Y(v) + 4, str(v), 11, anchor='end')
    s.line(X(0), Y(float(b)), X(8.4), Y(float(m * F(84, 10) + b)), TRUE, 2.2)
    s.circle(X(0), Y(float(b)), 5, ORANGE)
    s.text(X(0) + 10, Y(float(b)) + 18, 'b = 3/7, where the line meets the y axis', 11.5, ORANGE, 'start', 'bold')
    s.rect(X(1) - 12, Y(1) - 12, 24, 24, PIX, INK, 1.2)
    s.text(X(1) + 18, Y(1) + 8, '(x_0, y_0) = (1, 1)', 12, PIX, 'start', 'bold')
    s.text(X(4.5), Y(4.3), 'y = mx + b,  m = dy/dx = 4/7', 12.5, TRUE, 'middle', 'bold')
    s.text(X(4.2), Y(1.6), 'on the line: y_0 = m x_0 + b', 12.5, INK, 'start')
    s.text(X(4.2), Y(1.6) + 22, 'so b = y_0 − m x_0 = 1 − 4/7 = 3/7', 12.5, INK, 'start')
    s.save('bresenham-start-point.svg', OUT)


if __name__ == '__main__':
    check_all()
    update_panels('bresenham-update-gentle.svg', 'Gentle line: x always goes up 1; if y stays p grows by 2dy, if y goes up p grows by 2dy − 2dx', steep=False)
    update_panels('bresenham-update-steep.svg', 'Steep line: y always goes up 1; if x stays p grows by 2dx, if x goes up p grows by 2dx − 2dy', steep=True)
    start_point()
    print('derivation checked on 800 random lines and the 4 lesson lines; 3 pictures drawn')
