"""Draw the pictures for the extra worked examples in the computer-graphics maths lessons.

    python3 scripts/diagrams/cg_more_examples.py      # run from the vault root

Each lesson with maths gets 3-5 worked examples. The pictures for the extra ones
live here, prefixed by the lesson topic (dda-, bresenham-, ...). Every picture runs the same
algorithm the lesson teaches (dda_points from computer_graphics.py, in exact
fractions) and asserts the lesson's table before drawing.
Output: computer-graphics/images/*.svg.
"""
import os
import sys
from fractions import Fraction

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import math  # noqa: E402
from svgkit import ACCENT, GRID, INK, PIX, TRUE, Svg  # noqa: E402
from computer_graphics import (ORANGE, OUT, PixelGrid, bresenham, bresenham_trace, bresenham_with_p,  # noqa: E402
                               dda_points, half_up, outline)


def fmt(v):
    """A fraction as the lesson writes it: up to 2 decimals, trailing zeros dropped."""
    if float(v) == 0:
        return '0'
    return f'{float(v):.2f}'.rstrip('0').rstrip('.')


def dda_picture(x1, y1, x2, y2, want_exact, want_pixels, name, cols, rows, cell=32):
    """A DDA worked example: the grid with exact points and lit pixels, and the table beside it."""
    pixels, exact = dda_points(x1, y1, x2, y2)
    got = [(fmt(x), fmt(y)) for x, y in exact]
    assert got == want_exact, got
    assert pixels == want_pixels, pixels
    dx, dy = x2 - x1, y2 - y1
    steps = max(abs(dx), abs(dy))
    gw, gh = cols * cell, rows * cell
    tx = 60 + gw + 40                       # the table starts right of the grid
    W = tx + 250
    H = max(gh + 90, 70 + 22 * (steps + 1) + 60)
    title = (f'DDA from ({x1}, {y1}) to ({x2}, {y2}): steps = {steps}, x increment {fmt(dx / steps)}, '
             f'y increment {fmt(dy / steps)}. Exact points ' + ', '.join(f'({a}, {b})' for a, b in got) +
             ' round to pixels ' + ', '.join(f'({a}, {b})' for a, b in pixels))
    s = Svg(W, H, title)
    g = PixelGrid(s, cols, rows, cell, left=50, top=20)
    g.draw()
    for x, y in pixels:
        g.pixel(x, y)
    g.true_line(x1, y1, x2, y2)
    for x, y in exact:
        s.circle(g.left + (float(x) + 0.5) * cell, g.top + (rows - float(y) - 0.5) * cell, 4, TRUE)
    # start and end markers
    s.text(g.px(x1), g.py(y1) + 4, 'start', 8, '#ffffff', weight='bold')
    # the table
    heads = ('i', 'exact x', 'exact y', 'pixel')
    xs = (tx, tx + 40, tx + 105, tx + 175)
    for h, x in zip(heads, xs):
        s.text(x, 40, h, 12, INK, 'start', 'bold')
    s.line(tx - 4, 46, tx + 240, 46, INK, 1)
    for i, ((ex, ey), (px, py)) in enumerate(zip(got, pixels)):
        y = 64 + 22 * i
        s.text(xs[0], y, i, 12, INK, 'start')
        s.text(xs[1], y, ex, 12, TRUE, 'start')
        s.text(xs[2], y, ey, 12, TRUE, 'start')
        s.text(xs[3], y, f'({px}, {py})', 12, PIX, 'start', 'bold')
    s.text(tx, 64 + 22 * (steps + 1) + 8, f'steps = max(|{dx}|, |{dy}|) = {steps}', 11, INK, 'start')
    s.text(tx, 64 + 22 * (steps + 1) + 26, f'x inc = {dx}/{steps} = {fmt(dx / steps)},  '
                                           f'y inc = {dy}/{steps} = {fmt(dy / steps)}', 11, ORANGE, 'start', 'bold')
    s.text(W / 2, H - 12, 'Red dots: the exact point at each step. Blue: that point rounded, the pixel DDA lights.', 11)
    s.save(name, OUT)


def dda_lesson_03():
    # Example 3: a steep line, so y gets the step of 1 and x creeps by 3/7
    dda_picture(2, 1, 5, 8,
                [('2', '1'), ('2.43', '2'), ('2.86', '3'), ('3.29', '4'), ('3.71', '5'), ('4.14', '6'),
                 ('4.57', '7'), ('5', '8')],
                [(2, 1), (2, 2), (3, 3), (3, 4), (4, 5), (4, 6), (5, 7), (5, 8)],
                'dda-2-1-to-5-8.svg', 7, 10, 28)
    # Example 4: a falling line, so the y increment is negative
    dda_picture(1, 5, 6, 2,
                [('1', '5'), ('2', '4.4'), ('3', '3.8'), ('4', '3.2'), ('5', '2.6'), ('6', '2')],
                [(1, 5), (2, 4), (3, 4), (4, 3), (5, 3), (6, 2)],
                'dda-1-5-to-6-2.svg', 8, 7, 32)
    # Example 5: drawn right to left, so both increments are negative
    dda_picture(8, 6, 2, 2,
                [('8', '6'), ('7', '5.33'), ('6', '4.67'), ('5', '4'), ('4', '3.33'), ('3', '2.67'), ('2', '2')],
                [(8, 6), (7, 5), (6, 5), (5, 4), (4, 3), (3, 3), (2, 2)],
                'dda-8-6-to-2-2.svg', 10, 8, 30)


def dda_stored(x1, y1, x2, y2, xinc, yinc):
    """DDA with the increments as the machine stored them (cut to 2 decimals), in exact fractions."""
    steps = max(abs(x2 - x1), abs(y2 - y1))
    x, y = Fraction(x1), Fraction(y1)
    pts = [(half_up(x), half_up(y))]
    for _ in range(steps):
        x, y = x + xinc, y + yinc
        pts.append((half_up(x), half_up(y)))
    return pts


def drift_end_picture(x1, y1, x2, y2, xinc, yinc, want_end, off, name, last=12):
    """The last `last` steps of a long line: correct pixels (Bresenham) against DDA with stored increments."""
    good = bresenham(x1, y1, x2, y2)
    bad = dda_stored(x1, y1, x2, y2, xinc, yinc)
    assert good[-1] == (x2, y2) and bad[-1] == want_end, (good[-1], bad[-1])
    tail = good[-last:] + bad[-last:]
    c0, c1 = min(p[0] for p in tail) - 1, max(p[0] for p in tail) + 1
    r0, r1 = min(p[1] for p in tail) - 1, max(p[1] for p in tail) + 1
    ncol, nrow, cell = c1 - c0 + 1, r1 - r0 + 1, 26
    W, H = 110 + ncol * cell + 40, 40 + nrow * cell + 80
    s = Svg(W, H, f'The last {last} steps of the line ({x1}, {y1}) to ({x2}, {y2}): the correct pixels end on '
                  f'({x2}, {y2}); DDA with the increments kept to 2 decimals ends at {want_end}, {off}')
    g = PixelGrid(s, ncol, nrow, cell, left=110, top=20)
    for i in range(ncol + 1):
        s.line(g.left + i * cell, g.top, g.left + i * cell, g.top + nrow * cell, GRID, 1)
    for j in range(nrow + 1):
        s.line(g.left, g.top + j * cell, g.left + ncol * cell, g.top + j * cell, GRID, 1)
    for i in range(0, ncol, 3):
        s.text(g.px(i), g.top + nrow * cell + 16, str(c0 + i), 9)
    for j in range(0, nrow, 2):
        s.text(g.left - 8, g.py(j) + 4, str(r0 + j), 9, anchor='end')
    for pts, col in ((good[-last:], PIX), (bad[-last:], ORANGE)):
        for x, y in pts:
            g.pixel(x - c0, y - r0, col)
    # the true line across the window, along the long axis
    dx, dy = x2 - x1, y2 - y1
    if abs(dx) >= abs(dy):
        at = lambda x: (x - c0, y1 + Fraction(dy, dx) * (x - x1) - r0)
        a, b = at(c0 - Fraction(1, 2)), at(c1 + Fraction(1, 2))
    else:
        at = lambda y: (x1 + Fraction(dx, dy) * (y - y1) - c0, y - r0)
        a, b = at(r0 - Fraction(1, 2)), at(r1 + Fraction(1, 2))
    g.true_line(float(a[0]), float(a[1]), float(b[0]), float(b[1]))
    ly = g.top + nrow * cell + 38
    s.rect(20, ly - 11, 14, 14, PIX)
    s.text(40, ly, f'correct: ends on ({x2}, {y2})', 11, anchor='start')
    s.rect(20, ly + 9, 14, 14, ORANGE)
    s.text(40, ly + 20, f'DDA, 2 decimals: ends at {want_end}, {off}', 11, anchor='start', weight='bold')
    s.save(name, OUT)


def decimals_chart():
    """Error across an HD screen (1,920 steps) for 4/7 kept to 2, 3 and 4 decimals."""
    kept = {2: Fraction(57, 100), 3: Fraction(571, 1000), 4: Fraction(5714, 10000)}
    err = {d: 1920 * (Fraction(4, 7) - v) for d, v in kept.items()}
    assert [round(float(e), 2) for e in err.values()] == [2.74, 0.82, 0.05]
    s = Svg(560, 330, 'Error after 1,920 steps when 4/7 is kept as 0.57, 0.571 and 0.5714: 2.74, 0.82 and 0.05 '
                      'pixels. Only 4 decimals stays under half a pixel')
    ox, oy, H, bw = 80, 260, 200, 90
    Y = lambda e: oy - e / 3 * H
    for e in range(4):
        s.line(ox, Y(e), 520, Y(e), '#eef2f6', 1)
        s.text(ox - 8, Y(e) + 4, str(e), 10, anchor='end')
    s.line(ox, oy, 520, oy, INK, 1.2)
    s.line(ox, Y(0.5), 520, Y(0.5), ORANGE, 1.5, '6 4')
    s.text(516, Y(0.5) - 6, 'half a pixel', 10, ORANGE, 'end', 'bold')
    for i, (d, e) in enumerate(err.items()):
        x = ox + 30 + i * 140
        ok = e < Fraction(1, 2)
        s.rect(x, Y(float(e)), bw, oy - Y(float(e)), PIX if ok else ORANGE)
        s.text(x + bw / 2, Y(float(e)) - 8, f'{float(e):.2f}', 12, INK, weight='bold')
        s.text(x + bw / 2, oy + 18, f'{float(kept[d])} ({d} decimals)', 11)
        s.text(x + bw / 2, oy + 34, 'fine' if ok else 'drifts', 11, PIX if ok else ORANGE, weight='bold')
    s.text(280, 22, 'Error across an HD screen (1,920 steps), y increment 4/7', 12, weight='bold')
    s.save('dda-decimals-needed.svg', OUT)


def drift_lesson_04():
    # Example 2: 2/3 rounded UP to 0.67, so the line climbs too fast and ends above
    drift_end_picture(0, 0, 600, 400, 1, Fraction(67, 100), (600, 402), '2 rows too high', 'dda-drift-0-0-to-600-400.svg')
    # Example 3: a falling line, -5/9 kept as -0.56, so it falls too fast and ends below
    drift_end_picture(0, 1000, 900, 500, 1, Fraction(-56, 100), (900, 496), '4 rows too low',
                      'dda-drift-0-1000-to-900-500.svg')
    # Example 4: a steep line, x increment 3/7 kept as 0.43, so it drifts sideways
    drift_end_picture(0, 0, 1500, 3500, Fraction(43, 100), 1, (1505, 3500), '5 columns too far right',
                      'dda-drift-0-0-to-1500-3500.svg')
    # Example 5: how many decimals does 4/7 need across an HD screen?
    decimals_chart()


def bresenham_lesson_05():
    # Example 3: p lands on exactly 0, a tie, and the upper pixel is taken
    bresenham_with_p(0, 0, 6, 3, 8, 5, 34, 'bresenham-0-0-to-6-3.svg',
                     'Bresenham from (0,0) to (6,3): p = 0, −6, 0, −6, 0, −6. Each p of 0 is an exact tie, the true '
                     'line passes halfway between the two candidates, and Bresenham takes the upper one',
                     [(0, 0), (1, 1), (2, 1), (3, 2), (4, 2), (5, 3), (6, 3)], [0, -6, 0, -6, 0, -6])
    # Example 4: a very flat line, y stays for long runs
    bresenham_with_p(3, 2, 12, 4, 11, 4, 32, 'bresenham-3-2-to-12-4.svg',
                     'Bresenham for the flat line (3,2) to (12,4): p = −5, −1, 3, −11, −7, −3, 1, −13, −9. y goes up '
                     'only twice, after the two positive p values',
                     [(3, 2), (4, 2), (5, 2), (6, 3), (7, 3), (8, 3), (9, 3), (10, 4), (11, 4), (12, 4)],
                     [-5, -1, 3, -11, -7, -3, 1, -13, -9], offset=(2, 1))
    # Example 5: nearly diagonal, y goes up every step but one
    bresenham_with_p(1, 2, 9, 9, 10, 9, 30, 'bresenham-1-2-to-9-9.svg',
                     'Bresenham for the nearly diagonal line (1,2) to (9,9): p = 6, 4, 2, 0, −2, 12, 10, 8. y goes up '
                     'at every step except x = 6, after the only negative p',
                     [(1, 2), (2, 3), (3, 4), (4, 5), (5, 6), (6, 6), (7, 7), (8, 8), (9, 9)],
                     [6, 4, 2, 0, -2, 12, 10, 8], offset=(0, 1))


def bresenham_lesson_06():
    # Example 3: steep and going down, sy = -1
    bresenham_with_p(3, 9, 5, 2, 5, 9, 30, 'bresenham-3-9-to-5-2.svg',
                     'Bresenham for the steep line going down, (3,9) to (5,2): p = −3, 1, −9, −5, −1, 3, −7. y goes '
                     'down one row each step, and x moves right only twice, after the two positive p values',
                     [(3, 9), (3, 8), (4, 7), (4, 6), (4, 5), (4, 4), (5, 3), (5, 2)],
                     [-3, 1, -9, -5, -1, 3, -7], offset=(2, 1))
    # Example 4: nearly vertical, x moves once, halfway up
    bresenham_with_p(4, 0, 5, 9, 4, 10, 28, 'bresenham-4-0-to-5-9.svg',
                     'Bresenham for the nearly vertical line (4,0) to (5,9): p = −7, −5, −3, −1, 1, −15, −13, −11, −9. '
                     'x moves right only once, at row 5, where the true line crosses x = 4.5',
                     [(4, 0), (4, 1), (4, 2), (4, 3), (4, 4), (5, 5), (5, 6), (5, 7), (5, 8), (5, 9)],
                     [-7, -5, -3, -1, 1, -15, -13, -11, -9], offset=(3, 0))
    # Example 5: nearly diagonal, going down and left, sx = sy = -1
    bresenham_with_p(8, 9, 2, 2, 9, 10, 30, 'bresenham-8-9-to-2-2.svg',
                     'Bresenham for the line going down and left, (8,9) to (2,2): p = 5, 3, 1, −1, 11, 9, 7. x moves '
                     'left at every row except row 5, after the only negative p',
                     [(8, 9), (7, 8), (6, 7), (5, 6), (5, 5), (4, 4), (3, 3), (2, 2)],
                     [5, 3, 1, -1, 11, 9, 7], offset=(1, 1))


def minus(v):
    """A number as the lesson writes it: a real minus sign, halves as .5."""
    t = str(v) if float(v) == int(v) else f'{float(v):.1f}'
    return t.replace('-', '−')


def midpoint_with_f(x0, y0, x1, y1, want_pts, want_f, name, cols, rows, cell, offset=(0, 0)):
    """The midpoint algorithm for a gentle line, with F(M) worked out at every midpoint.
    Asserts F(M) at each step and that d = 2F(M) is Bresenham's p at every step."""
    dx, dy = x1 - x0, y1 - y0
    c = dx * y0 - dy * x0                       # dx * b, with b = y0 - m x0
    F = lambda x, y: dy * x - dx * y + c
    pts, ps, moved = bresenham_trace(x0, y0, x1, y1)
    mids = [(x + 1, y + Fraction(1, 2)) for x, y in pts[:-1]]
    fs = [F(*m) for m in mids]
    assert pts == want_pts, pts
    assert fs == want_f, fs
    assert [2 * f for f in fs] == ps, (fs, ps)  # d = 2F(M) is exactly Bresenham's p
    ox, oy = offset
    left = 60
    s = Svg(left + cols * cell + 30, 15 + rows * cell + 80,
            f'The midpoint algorithm from ({x0},{y0}) to ({x1},{y1}). Green dots: the midpoint M between the two '
            'candidates at each step. F(M) = ' + ', '.join(minus(f) for f in fs) +
            '. Negative: the line passes below M, so the lower pixel. Zero or more: the upper pixel')
    g = PixelGrid(s, cols, rows, cell, left=left, top=15)
    g.draw()
    for i, (x, y) in enumerate(pts):
        g.pixel(x - ox, y - oy)
        if i > 0 and moved[i - 1]:
            outline(g, x - ox, y - oy)
    g.true_line(x0 - ox, y0 - oy, x1 - ox, y1 - oy)
    for (mx, my), f in zip(mids, fs):
        s.circle(g.px(mx - ox), g.py(float(my) - oy), 4.5, ACCENT)
    yy = g.top + rows * cell + 36
    s.text(left - 8, yy, 'F(M)', 11, INK, 'end', 'bold')
    for (mx, _), f in zip(mids, fs):
        s.text(g.px(mx - ox), yy, minus(f), 11, ORANGE if f >= 0 else INK, weight='bold')
    s.text(s.w / 2, s.h - 10, 'Orange outline: F(M) ≥ 0, so y moved up. Green: the midpoints tested.', 11)
    s.save(name, OUT)


def polygon_picture(n, xc, yc, r, theta0, want, name, size, cell, title):
    """A regular n-gon: vertices on a circle, rounded, joined by Bresenham lines (asserted)."""
    verts = [(half_up(xc + r * math.cos(math.radians(theta0 + i * 360 / n))),
              half_up(yc + r * math.sin(math.radians(theta0 + i * 360 / n)))) for i in range(n)]
    assert verts == want, verts
    s = Svg(60 + size * cell + 20, 15 + size * cell + 50, title)
    g = PixelGrid(s, size, size, cell, left=40, top=15)
    g.draw(label_every=2)
    lit = set()
    for i in range(n):
        lit |= set(bresenham(*verts[i], *verts[(i + 1) % n]))
    for x, y in lit:
        g.pixel(x, y)
    for x, y in verts:
        outline(g, x, y)
    s.circle(g.px(xc), g.py(yc), 4, ACCENT)
    s.text(s.w / 2, s.h - 10, f'Orange: the {n} rounded vertices. Green: the centre. Blue: one Bresenham line per side.', 11)
    s.save(name, OUT)


def dashed_sloped(x0, y0, x1, y1, on, off, want_kept, name, cols, rows, cell):
    """A dashed line that isn't horizontal: count Bresenham's pixels along the line, not x."""
    pts = bresenham(x0, y0, x1, y1)
    kept = [p for k, p in enumerate(pts) if k % (on + off) < on]
    assert kept == want_kept, kept
    s = Svg(45 + cols * cell + 30, 15 + rows * cell + 55,
            f'A dashed line from ({x0},{y0}) to ({x1},{y1}) with on = {on}, off = {off}. Each of Bresenham’s '
            f'{len(pts)} pixels is numbered k mod {on + off}; positions below {on} are drawn, the rest are skipped')
    g = PixelGrid(s, cols, rows, cell, left=45, top=15)
    g.draw()
    for k, (x, y) in enumerate(pts):
        drawn = (x, y) in kept
        if drawn:
            g.pixel(x, y)
        else:
            outline(g, x, y, GRID)
        s.text(g.px(x), g.py(y) + 4, str(k % (on + off)), 11, '#ffffff' if drawn else INK, weight='bold')
    s.text(s.w / 2, s.h - 10, f'Blue: drawn (k mod {on + off} < {on}). Grey outline: skipped. The number is k mod {on + off}.', 11)
    s.save(name, OUT)


def midpoint_lesson_07():
    # Example 1: the midpoint test worked with F(M) itself, on a line that doesn't start at the origin
    midpoint_with_f(2, 1, 9, 4, [(2, 1), (3, 1), (4, 2), (5, 2), (6, 3), (7, 3), (8, 4), (9, 4)],
                    [Fraction(-1, 2), Fraction(5, 2), Fraction(-3, 2), Fraction(3, 2), Fraction(-5, 2),
                     Fraction(1, 2), Fraction(-7, 2)],
                    'midpoint-2-1-to-9-4.svg', 10, 6, 34)
    # Example 2: a regular pentagon pointing up (theta0 = 90 degrees)
    polygon_picture(5, 10, 10, 8, 90, [(10, 18), (2, 12), (5, 4), (15, 4), (18, 12)], 'pentagon-from-lines.svg',
                    21, 16, 'A regular pentagon centred at (10, 10) with radius 8 and the first vertex straight up: '
                            'five vertices 72 degrees apart, rounded to (10,18), (2,12), (5,4), (15,4), (18,12), '
                            'joined by five Bresenham lines')
    # Example 3: dashes along a sloped line follow the pixels, not x
    dashed_sloped(0, 0, 11, 4, 3, 2, [(0, 0), (1, 0), (2, 1), (5, 2), (6, 2), (7, 3), (10, 4), (11, 4)],
                  'dashed-sloped-0-0-to-11-4.svg', 12, 5, 34)


if __name__ == '__main__':
    dda_lesson_03()
    drift_lesson_04()
    bresenham_lesson_05()
    bresenham_lesson_06()
    midpoint_lesson_07()
