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
from svgkit import ACCENT, GRID, INK, PIX, PIX2, TRUE, Svg  # noqa: E402
from computer_graphics import (ORANGE, OUT, PixelGrid, bresenham, bresenham_trace, bresenham_with_p,  # noqa: E402
                               dda_points, half_up, outline, Axes)
from cg_vectors_curves import GREY, new_svg, sarrow, varrow  # noqa: E402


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
    side = 40 if abs(x2 - x1) < abs(y2 - y1) else 130   # room on the right for a vertical gap's label
    W, H = 110 + ncol * cell + side, 40 + nrow * cell + 100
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
    # the line DDA really follows: start + k * stored increments, across the same window
    steps = max(abs(dx), abs(dy))
    if abs(dx) >= abs(dy):
        k_at = lambda x: (x - x1) / xinc
        ka, kb = k_at(c0 - Fraction(1, 2)), k_at(c1 + Fraction(1, 2))
    else:
        k_at = lambda y: (y - y1) / yinc
        ka, kb = k_at(r0 - Fraction(1, 2)), k_at(r1 + Fraction(1, 2))
    walk = lambda k: (x1 + k * xinc - c0, y1 + k * yinc - r0)
    (ax, ay), (bx, by) = walk(ka), walk(kb)
    DDA_LINE = '#b45309'
    s.line(g.px(float(ax)), g.py(float(ay)), g.px(float(bx)), g.py(float(by)), DDA_LINE, 2)
    # the gap at the last step: true end to where DDA's line has got to
    ex, ey = walk(steps)
    tx, ty = x2 - c0, y2 - r0
    assert (half_up(ex + c0), half_up(ey + r0)) == want_end
    s.line(g.px(tx), g.py(ty), g.px(float(ex)), g.py(float(ey)), INK, 2, dash='3 3')
    s.circle(g.px(tx), g.py(ty), 3.5, TRUE)
    s.circle(g.px(float(ex)), g.py(float(ey)), 3.5, DDA_LINE)
    ddx, ddy = want_end[0] - x2, want_end[1] - y2
    gap = (f'error Δx = {ddx}' if ddx else f'error Δy = {ddy}').replace('-', '−')
    mx, my = (g.px(tx) + g.px(float(ex))) / 2, (g.py(ty) + g.py(float(ey))) / 2
    if ddx:   # horizontal gap: label above it
        lx, ly_, anchor = mx, my - 10, 'middle'
    else:     # vertical gap: label just outside the grid, on the right, with a pointer
        lx, ly_, anchor = g.left + ncol * cell + 8, my + 4, 'start'
        s.line(g.px(tx) + 4, my, lx - 2, my, INK, 1)
    tw = 7 * len(gap)
    bx0 = lx - tw / 2 if anchor == 'middle' else lx
    s.rect(bx0 - 3, ly_ - 12, tw + 6, 16, 'white', opacity=0.9)
    s.text(lx, ly_, gap, 12, INK, anchor=anchor, weight='bold')
    ly = g.top + nrow * cell + 38
    s.rect(20, ly - 11, 14, 14, PIX)
    s.text(40, ly, f'correct: ends on ({x2}, {y2})', 11, anchor='start')
    s.rect(20, ly + 9, 14, 14, ORANGE)
    s.text(40, ly + 20, f'DDA, 2 decimals: ends at {want_end}, {off}', 11, anchor='start', weight='bold')
    s.line(18, ly + 36, 36, ly + 36, DDA_LINE, 2)
    s.text(40, ly + 40, "dark orange line: the line DDA really follows; dotted: the gap at the end", 11,
           anchor='start')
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


def shade(cv):
    """A pixel's fill for coverage cv (0 to 1): the ink colour at that strength."""
    return INK if cv >= 1 else f'rgba(31,41,51,{float(cv):.3f})'


def edge_area(a, b, px, py, n=2400):
    """Exact-enough area of pixel (px, py) lying below the edge y = a x + b (midpoint rule, fine steps)."""
    return sum(min(max(a * (px + (i + 0.5) / n) + b - py, 0), 1) for i in range(n)) / n


def area_sampling_edge():
    """Example 1: shape below y = x/4 + 1/4 over pixels x = 0..2 of row 0. Each piece is a trapezoid:
    area = (left height + right height) / 2 x width."""
    a, b = Fraction(1, 4), Fraction(1, 4)
    h = [a * x + b for x in range(4)]                       # edge height at x = 0, 1, 2, 3
    assert h == [Fraction(1, 4), Fraction(1, 2), Fraction(3, 4), Fraction(1)]
    cov = [(h[x] + h[x + 1]) / 2 for x in range(3)]
    assert cov == [Fraction(3, 8), Fraction(5, 8), Fraction(7, 8)]
    assert all(abs(edge_area(float(a), float(b), x, 0) - float(cov[x])) < 1e-6 for x in range(3))
    levels = [half_up(255 * c) for c in cov]
    assert levels == [96, 159, 223], levels
    c = 120
    s = Svg(2 * (3 * c) + 140, 240, 'Area sampling: the shape below the edge y = x/4 + 1/4 covers 3/8, 5/8 and 7/8 '
                                    'of three pixels. Each piece is a trapezoid; its area is the average of its two '
                                    'side heights. On the right, each pixel shaded by its coverage: 96, 159, 223 out of 255')
    ox, oy = 40, 170
    for x in range(3):
        s.rect(ox + x * c, oy - c, c, c, '#ffffff', GRID, 1.5)
        s.path(f'M{ox + x * c},{oy} L{ox + x * c},{oy - float(h[x]) * c} L{ox + (x + 1) * c},{oy - float(h[x + 1]) * c} '
               f'L{ox + (x + 1) * c},{oy} Z', PIX, 1, fill='rgba(59,130,246,0.35)')
        s.text(ox + (x + 0.5) * c, oy + 22, f'({x}, 0)', 11)
        s.text(ox + (x + 0.5) * c, oy - 12, f'{cov[x].numerator}/{cov[x].denominator}', 14, INK, weight='bold')
    s.line(ox, oy - float(h[0]) * c, ox + 3 * c, oy - float(h[3]) * c, TRUE, 2.5)
    for x in range(4):
        s.circle(ox + x * c, oy - float(h[x]) * c, 4, TRUE)
        s.text(ox + x * c + (10 if x < 3 else -10), oy - float(h[x]) * c - 8, fmt(h[x]), 11, TRUE,
               'start' if x < 3 else 'end', 'bold')
    s.text(ox + 1.5 * c, 22, 'Coverage = (left + right height) ÷ 2', 12, weight='bold')
    rx = ox + 3 * c + 60
    for x in range(3):
        s.rect(rx + x * 60, oy - 90, 60, 60, shade(cov[x]), GRID, 1.5)
        s.text(rx + x * 60 + 30, oy - 55, str(levels[x]), 13, '#ffffff' if cov[x] > 0.5 else INK, weight='bold')
    s.text(rx + 90, oy - 110, 'Shade = coverage × 255', 12, weight='bold')
    s.text(s.w / 2, 225, 'Red: the edge, with its height at each pixel boundary. Blue: the part of each pixel inside the shape.', 11)
    s.save('area-sampling-edge-x4-1-4.svg', OUT)


def supersampling_9():
    """Example 2: 9 samples per pixel (3 x 3 at 1/6, 1/2, 5/6) under the edge y = x/2 + 1/5,
    compared with the exact area. A sample counts when it is strictly below the edge (no ties here)."""
    a, b = Fraction(1, 2), Fraction(1, 5)
    offs = (Fraction(1, 6), Fraction(1, 2), Fraction(5, 6))
    for px in range(3):
        for py in range(2):
            for i in offs:
                for j in offs:
                    assert py + j != a * (px + i) + b    # no sample sits exactly on the edge
    counts = {(px, py): sum(py + j < a * (px + i) + b for i in offs for j in offs) for px in range(3) for py in range(2)}
    assert counts == {(0, 0): 4, (1, 0): 8, (2, 0): 9, (0, 1): 0, (1, 1): 0, (2, 1): 4}, counts
    exact = {k: round(edge_area(0.5, 0.2, *k), 2) for k in counts}
    assert exact == {(0, 0): 0.45, (1, 0): 0.91, (2, 0): 1.0, (0, 1): 0.0, (1, 1): 0.04, (2, 1): 0.45}, exact
    c = 96
    s = Svg(2 * (3 * c) + 120, 330, 'Supersampling with 9 samples per pixel under the edge y = x/2 + 1/5. Left: the '
                                    'samples, blue where inside. Right: each pixel shaded by count/9, with the exact '
                                    'area beside it. Pixel (1,1) has a sliver of 0.04 that no sample hits')
    for k, title in enumerate(('9 samples per pixel', 'count/9 (exact area)')):
        ox, oy = 30 + k * (3 * c + 60), 240
        for (px, py), n in counts.items():
            s.rect(ox + px * c, oy - (py + 1) * c, c, c, '#ffffff' if k == 0 else shade(Fraction(n, 9)), GRID, 1)
            if k == 0:
                for i in offs:
                    for j in offs:
                        hit = py + j < a * (px + i) + b
                        s.circle(ox + float(px + i) * c, oy - float(py + j) * c, 5, PIX if hit else '#ffffff', INK)
            else:
                col = '#ffffff' if n >= 5 else INK
                s.text(ox + (px + 0.5) * c, oy - (py + 0.5) * c, f'{n}/9', 14, col, weight='bold')
                s.text(ox + (px + 0.5) * c, oy - (py + 0.5) * c + 18, f'({exact[(px, py)]:g})', 11, col)
        if k == 0:
            s.line(ox, oy - 0.2 * c, ox + 3 * c, oy - 1.7 * c, TRUE, 2.2)
        s.text(ox + 1.5 * c, 30, title, 12, weight='bold')
    s.text(s.w / 2, 280, 'Blue dots: samples below the red edge (inside the shape).', 11)
    s.text(s.w / 2, 300, 'Counts are close to the exact areas, but a sliver thinner than the sample spacing can be missed.', 11)
    s.save('supersampling-9-samples.svg', OUT)


def wu_line(x0, y0, x1, y1):
    """Wu's split for a gentle line: in each column the exact y sits between two pixel rows;
    the lower pixel gets 1 - frac(y), the upper gets frac(y)."""
    m = Fraction(y1 - y0, x1 - x0)
    out = []
    for x in range(x0, x1 + 1):
        y = y0 + m * (x - x0)
        low = math.floor(y)
        f = y - low
        out.append((x, y, [(low, 1 - f)] + ([(low + 1, f)] if f else [])))
    return out


def wu_picture():
    """Example 3: Wu's line from (0, 0) to (5, 2)."""
    cols = wu_line(0, 0, 5, 2)
    table = [(x, y, [(r, int(w * 100)) for r, w in parts]) for x, y, parts in cols]
    assert table == [(0, 0, [(0, 100)]), (1, Fraction(2, 5), [(0, 60), (1, 40)]),
                     (2, Fraction(4, 5), [(0, 20), (1, 80)]), (3, Fraction(6, 5), [(1, 80), (2, 20)]),
                     (4, Fraction(8, 5), [(1, 40), (2, 60)]), (5, 2, [(2, 100)])], table
    assert all(sum(w for _, w in parts) == 1 for _, _, parts in cols)   # every column adds to 100%
    cell = 56
    s = Svg(60 + 6 * cell + 30, 15 + 3 * cell + 70,
            'Wu’s line from (0,0) to (5,2): in each column the exact y lies between two pixels, and they share the '
            'intensity by closeness. Column 1: y = 0.4, so 60% to (1,0) and 40% to (1,1). Every column adds to 100%')
    g = PixelGrid(s, 6, 3, cell, left=50, top=15)
    g.draw()
    for x, y, parts in cols:
        for r, w in parts:
            g.pixel(x, r, shade(w))
            above = r > y                       # the upper pixel: the line passes below its centre
            s.text(g.px(x), g.py(r) + (-12 if above else 21), f'{int(w * 100)}%', 12, '#ffffff' if w > 0.5 else INK, weight='bold')
        s.circle(g.px(x), g.top + (g.rows - float(y) - 0.5) * cell, 4, TRUE)
    g.true_line(0, 0, 5, 2)
    s.text(s.w / 2, s.h - 30, 'Red: the exact line, a dot at each column’s exact y.', 11)
    s.text(s.w / 2, s.h - 10, 'Each pair of pixels splits 100% by how close the line passes to each.', 11)
    s.save('wu-0-0-to-5-2.svg', OUT)


def antialiasing_lesson_08():
    area_sampling_edge()
    supersampling_9()
    wu_picture()


def midpoint_circle_trace(r):
    """The midpoint circle loop exactly as lesson 09 states it, keeping every step:
    [(x, y, p)] where p is the decision value at that pixel (it picks the next one).
    The last step may land past the diagonal (x > y); it is kept so the lesson can show it."""
    x, y, p = 0, r, 1 - r
    out = [(x, y, p)]
    while x < y:
        x += 1
        if p < 0:
            p += 2 * x + 1
        else:
            y -= 1
            p += 2 * (x - y) + 1
        out.append((x, y, p))
    return out


def bresenham_circle_trace(r):
    """Bresenham's circle loop as lesson 09 states it: d0 = 3 - 2r, updates use the pixel just plotted."""
    x, y, d = 0, r, 3 - 2 * r
    out = [(x, y, d)]
    while x < y:
        if d < 0:
            d += 4 * x + 6
        else:
            d += 4 * (x - y) + 10
            y -= 1
        x += 1
        out.append((x, y, d))
    return out


def circle_arc(s, g, xc, yc, r, a0=0, a1=360):
    """The true circle (or an arc of it, angles in degrees) in red, as a fine polyline."""
    n = max(8, int((a1 - a0) / 2))
    pts = [(xc + r * math.cos(math.radians(a0 + (a1 - a0) * i / n)),
            yc + r * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]
    d = 'M ' + ' L '.join(f'{g.px(x):.1f} {g.py(y):.1f}' for x, y in pts)
    s.path(d, TRUE, 1.5)


def circle_octant_picture(r, trace, label, want, name, cell, title, footer):
    """One octant with its decision value under each column. Orange outline: y dropped (SE).
    A last pixel past the diagonal is drawn as a grey outline: it is a mirror, not a new pixel."""
    pts = [(x, y) for x, y, _ in trace]
    vals = [v for *_, v in trace]
    assert list(zip(pts, vals)) == want, list(zip(pts, vals))
    # the octant really is the circle: every pixel is within half a pixel of it
    assert all(abs(math.hypot(x, y) - r) < 0.5 for x, y in pts), pts
    n = r + 2
    left = 60
    s = Svg(left + n * cell + 30, 15 + n * cell + 80, title)
    g = PixelGrid(s, n, n, cell, left=left, top=15)
    g.draw()
    s.line(g.px(0), g.py(0), g.px(n - 1), g.py(n - 1), GRID, 1.5, '5 4')     # the 45 degree line x = y
    for i, (x, y) in enumerate(pts):
        if x > y:
            outline(g, x, y, GRID)
            continue
        g.pixel(x, y)
        if i > 0 and y < pts[i - 1][1]:
            outline(g, x, y)
    circle_arc(s, g, 0, 0, r, 0, 90)
    yy = g.top + n * cell + 36
    s.text(left - 8, yy, label, 11, INK, 'end', 'bold')
    for (x, y), v in zip(pts, vals):
        if x <= y:
            s.text(g.px(x), yy, minus(v), 11, ORANGE if v >= 0 else INK, weight='bold')
    s.text(s.w / 2, s.h - 10, footer, 11)
    s.save(name, OUT)


def circle_off_centre():
    """Example 4: midpoint circle r = 6 about (8, 7). Octant at the origin, then shifted by the centre."""
    xc, yc, r = 8, 7, 6
    trace = midpoint_circle_trace(r)
    assert trace == [(0, 6, -5), (1, 6, -2), (2, 6, 3), (3, 5, 0), (4, 4, 1)], trace
    octant = [(x, y) for x, y, _ in trace]
    mirrors = lambda x, y: [(xc + x, yc + y), (xc - x, yc + y), (xc + x, yc - y), (xc - x, yc - y),
                            (xc + y, yc + x), (xc - y, yc + x), (xc + y, yc - x), (xc - y, yc - x)]
    eight = mirrors(3, 5)
    assert eight == [(11, 12), (5, 12), (11, 2), (5, 2), (13, 10), (3, 10), (13, 4), (3, 4)], eight
    full = {p for x, y in octant for p in mirrors(x, y)}
    assert len(full) == 32, len(full)
    assert all(abs(math.hypot(x - xc, y - yc) - r) < 0.5 for x, y in full)
    cols, rows, cell = 17, 15, 26
    s = Svg(45 + cols * cell + 30, 15 + rows * cell + 75,
            'Midpoint circle of radius 6 centred at (8, 7): 32 pixels. Dark: the octant (0,6) (1,6) (2,6) (3,5) (4,4) '
            'moved to the centre. Orange: the eight copies of (3, 5): (11,12) (5,12) (11,2) (5,2) (13,10) (3,10) '
            '(13,4) (3,4)')
    g = PixelGrid(s, cols, rows, cell, left=45, top=15)
    g.draw(label_every=2)
    for x, y in full:
        g.pixel(x, y, PIX2)
    for x, y in octant:
        g.pixel(xc + x, yc + y, PIX)
    for x, y in eight:
        outline(g, x, y)
    circle_arc(s, g, xc, yc, r)
    s.circle(g.px(xc), g.py(yc), 4, ACCENT)
    s.text(s.w / 2, s.h - 30, 'Dark: the computed octant, shifted by the centre. Light: its mirrors. Green: the centre (8, 7).', 11)
    s.text(s.w / 2, s.h - 10, 'Orange outline: the eight pixels that come from the one octant point (3, 5).', 11)
    s.save('midpoint-circle-r6-centre-8-7.svg', OUT)


def circle_lesson_09():
    # Example 3: Bresenham's circle, r = 7, every d worked
    circle_octant_picture(7, bresenham_circle_trace(7), 'd',
                          [((0, 7), -11), ((1, 7), -5), ((2, 7), 5), ((3, 6), -5), ((4, 6), 13), ((5, 5), 15)],
                          'bresenham-circle-r7.svg', 34,
                          'Bresenham circle, radius 7: the octant (0,7) (1,7) (2,7) (3,6) (4,6) (5,5). Under each pixel '
                          'its d: −11, −5, 5, −5, 13, 15. Negative: stay on the row (E). Zero or more: drop a row (SE)',
                          'Orange: y dropped (d ≥ 0). Dashed: the 45° line.')
    # the two algorithms agree on this circle
    assert [p[:2] for p in bresenham_circle_trace(7)] == [p[:2] for p in midpoint_circle_trace(7)]
    # Example 4: off-centre circle
    circle_off_centre()
    # Example 5: r = 9, two ties (p = 0) and a last step that lands past the diagonal
    circle_octant_picture(9, midpoint_circle_trace(9), 'p',
                          [((0, 9), -8), ((1, 9), -5), ((2, 9), 0), ((3, 8), -9), ((4, 8), 0), ((5, 7), -3),
                           ((6, 7), 10), ((7, 6), 13)],
                          'midpoint-circle-r9.svg', 32,
                          'Midpoint circle, radius 9: the octant (0,9) (1,9) (2,9) (3,8) (4,8) (5,7) (6,7). p = 0 at (2,9) '
                          'and (4,8) counts as zero or more, so y drops. The last step lands on (7,6), past the 45° line: '
                          'it is (6,7) swapped, already a mirror',
                          'Orange: y dropped (p ≥ 0, ties too). Grey: (7, 6), past the 45° line.')


# ---------- lesson 10: polygon filling ----------

def scanline_fill(poly):
    """Scan-line fill exactly as lesson 10 states it: horizontal edges ignored, each edge kept
    for ymin <= y < ymax (lower end in, upper end out), crossings sorted and paired,
    pixels ceil(left) .. floor(right). Returns {y: (crossings, [(lo, hi), ...])}."""
    edges = []
    for (xa, ya), (xb, yb) in zip(poly, poly[1:] + poly[:1]):
        if ya == yb:
            continue
        (x0, y0), (x1, y1) = sorted([(xa, ya), (xb, yb)], key=lambda p: p[1])
        edges.append((y0, Fraction(x0), y1, Fraction(x1 - x0, y1 - y0)))
    ys = [y for _, y in poly]
    rows = {}
    for y in range(min(ys), max(ys) + 1):
        xs = sorted(xb + (y - y0) * inv for y0, xb, y1, inv in edges if y0 <= y < y1)
        assert len(xs) % 2 == 0, (y, xs)
        spans = [(math.ceil(a), math.floor(b)) for a, b in zip(xs[::2], xs[1::2])]
        rows[y] = (xs, [sp for sp in spans if sp[0] <= sp[1]])
    return rows


def inside_or_on(poly, x, y):
    """Point in polygon (even-odd ray cast), counting points on an edge as inside."""
    n, ins = len(poly), False
    for i in range(n):
        (xa, ya), (xb, yb) = poly[i], poly[(i + 1) % n]
        cross = (xb - xa) * (y - ya) - (yb - ya) * (x - xa)
        if cross == 0 and min(xa, xb) <= x <= max(xa, xb) and min(ya, yb) <= y <= max(ya, yb):
            return True
        if (ya > y) != (yb > y) and x < xa + Fraction(y - ya) * (xb - xa) / (yb - ya):
            ins = not ins
    return ins


def poly_outline(s, g, poly, color=TRUE, width=2.2):
    s.path('M ' + ' L '.join(f'{g.px(x):.1f} {g.py(y):.1f}' for x, y in poly) + ' Z', color, width)


def scanline_edge_table():
    """Example 2: the whole triangle A(2,1) B(10,3) C(4,9) with an edge table."""
    poly = [(2, 1), (10, 3), (4, 9)]
    rows = scanline_fill(poly)
    want = {1: [(2, 2)], 2: [(3, 6)], 3: [(3, 10)], 4: [(3, 9)], 5: [(3, 8)], 6: [(4, 7)], 7: [(4, 6)],
            8: [(4, 5)], 9: []}
    assert {y: sp for y, (_, sp) in rows.items()} == want, rows
    want_x = {1: [2, 2], 2: [Fraction(9, 4), 6], 3: [Fraction(5, 2), 10], 4: [Fraction(11, 4), 9], 5: [3, 8],
              6: [Fraction(13, 4), 7], 7: [Fraction(7, 2), 6], 8: [Fraction(15, 4), 5], 9: []}
    assert {y: xs for y, (xs, _) in rows.items()} == want_x, rows
    filled = [(x, y) for y, (_, sp) in rows.items() for lo, hi in sp for x in range(lo, hi + 1)]
    assert len(filled) == 35, len(filled)
    assert all(inside_or_on(poly, x, y) for x, y in filled)
    cols, nrows, cell = 13, 11, 30
    s = Svg(45 + cols * cell + 150, 15 + nrows * cell + 75,
            'Scan-line fill of the triangle A(2,1), B(10,3), C(4,9) with an edge table: 35 pixels. Each row lists '
            'its two crossings. At y = 3 edge AB leaves and edge BC joins; row 9 is the top vertex, left out')
    g = PixelGrid(s, cols, nrows, cell, left=45, top=15)
    g.draw()
    for x, y in filled:
        g.pixel(x, y, PIX if y != 3 else PIX2)
    poly_outline(s, g, poly)
    for y, (xs, _) in rows.items():
        for xx in xs:
            s.circle(g.px(float(xx)), g.py(y), 4, ORANGE)
        if xs:
            s.text(g.left + cols * cell + 10, g.py(y) + 4, ',  '.join(fmt(v) for v in xs), 11, ORANGE, 'start', 'bold')
    s.text(g.left + cols * cell + 10, g.py(9) + 4, 'none (top)', 11, INK, 'start')
    for (x, y), name in zip(poly, 'ABC'):
        s.text(g.px(x) + (12 if name == 'B' else -12), g.py(y) - 8, name, 13, TRUE, 'middle', 'bold')
    s.text(s.w / 2, s.h - 30, 'Orange dots and numbers: where each scan line crosses the edges. Light row y = 3: AB swapped for BC.', 11)
    s.text(s.w / 2, s.h - 10, 'Fill from the crossing rounded up to the crossing rounded down.', 11)
    s.save('scanline-edge-table-triangle.svg', OUT)


def scanline_notch():
    """Example 3: a concave notch with a valley vertex at (6, 4), counted twice."""
    poly = [(1, 1), (11, 1), (11, 8), (6, 4), (1, 8)]
    rows = scanline_fill(poly)
    want = {1: [(1, 11)], 2: [(1, 11)], 3: [(1, 11)], 4: [(1, 6), (6, 11)], 5: [(1, 4), (8, 11)],
            6: [(1, 3), (9, 11)], 7: [(1, 2), (10, 11)], 8: []}
    assert {y: sp for y, (_, sp) in rows.items()} == want, rows
    assert rows[4][0] == [1, 6, 6, 11] and rows[5][0] == [1, Fraction(19, 4), Fraction(29, 4), 11]
    filled = {(x, y) for y, (_, sp) in rows.items() for lo, hi in sp for x in range(lo, hi + 1)}
    assert len(filled) == 62, len(filled)
    assert all(inside_or_on(poly, x, y) for x, y in filled)
    # counted once, the valley leaves 3 crossings: 1..6 is filled and 11 has no partner
    once = [1, 6, 11]
    assert len(once) % 2 == 1
    cols, nrows, cell = 13, 10, 30
    s = Svg(45 + cols * cell + 170, 15 + nrows * cell + 75,
            'Scan-line fill of a concave notch (1,1) (11,1) (11,8) (6,4) (1,8): 62 pixels. At y = 4 the valley vertex '
            '(6, 4) starts two edges, so it is counted twice: crossings 1, 6, 6, 11. Above it each row has four '
            'crossings and two spans')
    g = PixelGrid(s, cols, nrows, cell, left=45, top=15)
    g.draw()
    for x, y in filled:
        g.pixel(x, y)
    poly_outline(s, g, poly)
    for y, (xs, _) in rows.items():
        for xx in xs:
            s.circle(g.px(float(xx)), g.py(y), 4, ORANGE)
        if xs:
            s.text(g.left + cols * cell + 10, g.py(y) + 4, ', '.join(fmt(v) for v in xs), 11, ORANGE, 'start', 'bold')
    s.text(g.left + cols * cell + 10, g.py(8) + 4, 'none (top ends)', 11, INK, 'start')
    outline(g, 6, 4, ACCENT)
    s.text(s.w / 2, s.h - 30, 'Green outline: the valley (6, 4), the lower end of two edges, so it is counted twice.', 11)
    s.text(s.w / 2, s.h - 10, 'Pair the crossings 1st–2nd, 3rd–4th. Upper ends are left out, so row 8 is empty.', 11)
    s.save('scanline-concave-notch.svg', OUT)


def seed_fill(boundary, seed, cols, rows, eight):
    """Boundary fill from a seed on a cols x rows canvas (the canvas edge stops it too)."""
    steps = [(1, 0), (-1, 0), (0, 1), (0, -1)] + ([(1, 1), (1, -1), (-1, 1), (-1, -1)] if eight else [])
    filled, todo = set(), [seed]
    while todo:
        x, y = todo.pop()
        if not (0 <= x < cols and 0 <= y < rows) or (x, y) in boundary or (x, y) in filled:
            continue
        filled.add((x, y))
        todo += [(x + dx, y + dy) for dx, dy in steps]
    return filled


def diamond_fill():
    """Example 4: a diamond outline |x-3| + |y-3| = 3 on a 7 x 7 canvas, seed (3, 3)."""
    n, c = 7, (3, 3)
    dist = lambda x, y: abs(x - c[0]) + abs(y - c[1])
    boundary = {(x, y) for x in range(n) for y in range(n) if dist(x, y) == 3}
    assert len(boundary) == 12
    four = seed_fill(boundary, c, n, n, False)
    eight = seed_fill(boundary, c, n, n, True)
    assert four == {(x, y) for x in range(n) for y in range(n) if dist(x, y) <= 2} and len(four) == 13
    assert len(eight) == 37 and eight - four == {(x, y) for x in range(n) for y in range(n) if dist(x, y) >= 4}
    assert (2, 0) in eight  # the first leak: (3, 1) steps diagonally between (2, 1) and (3, 0)
    cell = 30
    s = Svg(2 * (n * cell) + 140, 50 + n * cell + 70,
            'Boundary fill inside the diamond |x − 3| + |y − 3| = 3 on a 7 by 7 canvas, seed (3, 3). '
            '4-connected fills the 13 pixels inside. 8-connected slips through the corner gaps and fills 37: '
            'the 13 inside plus all 24 outside')
    for k, (title, got) in enumerate((('4-connected: 13 pixels', four), ('8-connected: 37 pixels', eight))):
        g = PixelGrid(s, n, n, cell, left=40 + k * (n * cell + 60), top=40)
        g.draw()
        s.text(g.left + n * cell / 2, 26, title, 12, weight='bold')
        for x, y in boundary:
            g.pixel(x, y, INK)
        for x, y in got:
            g.pixel(x, y, PIX if (x, y) in four else TRUE)
        outline(g, *c, ACCENT)
    s.text(s.w / 2, s.h - 30, 'Dark: the boundary. Green outline: the seed. Blue: inside. Red: leaked outside.', 11)
    s.text(s.w / 2, s.h - 10, 'From (3, 1) the 8-connected fill steps to (2, 0), between boundary pixels (2, 1) and (3, 0).', 11)
    s.save('fill-diamond-4-vs-8.svg', OUT)


def polygon_lesson_10():
    scanline_edge_table()
    scanline_notch()
    diamond_fill()
    # quiz checks
    q = scanline_fill([(3, 2), (9, 5), (0, 5)])
    assert q[3][0] == [2, 5] and q[4][0] == [1, 7], q            # edge (3,2)-(9,5): dx/dy = 2, x = 7 at y = 4
    assert Fraction(11, 2) + Fraction(-3, 4) == Fraction(19, 4)  # 5.5 - 0.75 = 4.75
    xs = [2, 4.5, 7.2, 10]
    assert sum(math.floor(b) - math.ceil(a) + 1 for a, b in zip(xs[::2], xs[1::2])) == 6
    d2 = {(x, y) for x in range(5) for y in range(5) if abs(x - 2) + abs(y - 2) == 2}
    assert len(seed_fill(d2, (2, 2), 5, 5, False)) == 5 and len(seed_fill(d2, (2, 2), 5, 5, True)) == 17


# ---------- lesson 11: points, directions and w ----------

def h_move(v, t):
    """Move a homogeneous (x, y, z, w) by t: the move is added w times, w itself stays."""
    return tuple(a + v[3] * b for a, b in zip(v[:3], t)) + (v[3],)


def h_add(a, b):
    return tuple(x + y for x, y in zip(a, b))


def h_sub(b, a):
    return tuple(x - y for x, y in zip(b, a))



def vec_point_minus_point():
    C, T = (1, 1, 0, 1), (7, 9, 0, 1)
    d = h_sub(T, C)
    assert d == (6, 8, 0, 0)                          # w = 1 - 1 = 0: a direction
    assert h_add(C, d) == T                           # point + direction = point (w = 1 + 0)
    assert h_add(C, T) == (8, 10, 0, 2)               # point + point: w = 2, not a point
    assert math.hypot(d[0], d[1], d[2]) == 10
    s = new_svg(640, 330, 'Camera C (1, 1, 0, 1) looks at target T (7, 9, 0, 1). T minus C is (6, 8, 0, 0): the w '
                          'values subtract to 0, so the result is a direction, length 10. C plus that direction gives '
                          'back T with w = 1')
    A = Axes(s, 40, 300, 28, (0, 9), (0, 10))
    varrow(A, C[:2], T[:2], ORANGE, 3)
    A.dot(C[:2], PIX, 6)
    A.dot(T[:2], PIX, 6)
    A.label(C[:2], 'C (1, 1, 0, w = 1)', 10, 16, PIX, 'start', 12, 'bold')
    A.label(T[:2], 'T (7, 9, 0, w = 1)', -10, -10, PIX, 'end', 12, 'bold')
    A.label((4, 5), 'd = T \u2212 C = (6, 8, 0, w = 0)', 12, 4, ORANGE, 'start', 12, 'bold')
    x = 330
    s.text(x, 40, 'w tells you what you got', 13, INK, 'start', 'bold')
    rows = (('point \u2212 point', '1 \u2212 1 = 0', 'direction'),
            ('point + direction', '1 + 0 = 1', 'point'),
            ('direction + direction', '0 + 0 = 0', 'direction'),
            ('point + point', '1 + 1 = 2', 'not a point'))
    for i, (a, b, c) in enumerate(rows):
        y = 72 + i * 26
        s.text(x, y, a, 12, INK, 'start')
        s.text(x + 150, y, b, 12, INK, 'start')
        s.text(x + 225, y, c, 12, TRUE if c == 'not a point' else ACCENT, 'start', 'bold')
    s.text(x, 200, 'length of d = \u221a(6\u00b2 + 8\u00b2) = 10', 12, INK, 'start')
    s.text(x, 224, 'C + d = (7, 9, 0, 1) = T', 12, INK, 'start')
    s.text(x, 248, 'C + T = (8, 10, 0, 2): w = 2, means nothing', 12, TRUE, 'start')
    s.save('vec-w-point-minus-point.svg', OUT)


def vec_bullet_level_shift():
    P, v, shift = (10, 2, 0, 1), (3, 4, 0, 0), (-5, 2, 0)
    P2, v2 = h_move(P, shift), h_move(v, shift)
    assert P2 == (5, 4, 0, 1) and v2 == (3, 4, 0, 0)
    after1 = h_add(P2, v2)
    after2 = h_add(P2, tuple(2 * c for c in v2))
    assert after1 == (8, 8, 0, 1) and after2 == (11, 12, 0, 1)
    assert math.hypot(*v2[:3]) == 5
    s = new_svg(520, 400, 'A bullet at (10, 2, 0, 1) with velocity (3, 4, 0, 0) per second. The level shifts by '
                          '(\u22125, 2, 0): the bullet moves to (5, 4, 0, 1), the velocity stays (3, 4, 0, 0). After 2 '
                          'seconds the bullet is at (11, 12, 0, 1)')
    A = Axes(s, 40, 370, 25, (0, 14), (0, 13))
    varrow(A, P[:2], h_add(P, v)[:2], GREY, 2, '5 4')
    A.dot(P[:2], GREY, 6)
    A.label(P[:2], 'before (10, 2)', 8, 18, GREY, 'start', 11, 'bold')
    varrow(A, (9.6, 2.1), (5.4, 3.9), GREY, 1.4, '3 3')
    A.label((7.2, 2), 'shift (\u22125, 2, 0)', 0, 14, GREY, 'middle', 11)
    A.label((13, 6), 'v before', -4, -10, GREY, 'middle', 11)
    varrow(A, P2[:2], after1[:2], ORANGE, 3)
    varrow(A, after1[:2], after2[:2], ORANGE, 3)
    for q, t in ((P2, 'after shift (5, 4), w = 1'), (after1, '1 s: (8, 8)'), (after2, '2 s: (11, 12)')):
        A.dot(q[:2], PIX, 6)
        A.label(q[:2], t, -10, -6, PIX, 'end', 11, 'bold')
    A.label((9.5, 10), 'v = (3, 4, 0, w = 0)', 10, 0, ORANGE, 'start', 12, 'bold')
    A.label((9.5, 10), 'same before and after', 10, 16, ORANGE, 'start', 11)
    s.text(260, 20, 'The shift moves the point (w = 1), not the velocity (w = 0)', 13, weight='bold')
    s.save('vec-w-bullet-level-shift.svg', OUT)


def vec_normal_bug():
    n_right, n_wrong, shift = (0, 1, 0, 0), (0, 1, 0, 1), (4, -3, 0)
    good, bad = h_move(n_right, shift), h_move(n_wrong, shift)
    assert good == (0, 1, 0, 0) and bad == (4, -2, 0, 1)
    assert round(math.hypot(*bad[:3]), 2) == 4.47
    base0, base = (1, 0), (5, -3)
    s = new_svg(560, 330, 'A floor normal (0, 1, 0) and a scene move of (4, \u22123, 0). Stored with w = 0 it stays '
                          '(0, 1, 0), still straight up. Stored by mistake with w = 1 it becomes (4, \u22122, 0), length '
                          'about 4.47, pointing down and to the right')
    A = Axes(s, 40, 300, 34, (-1, 10), (-6, 2))
    A.seg((0, 0), (2, 0), GREY, 4)
    varrow(A, base0, (1, 1), GREY, 2.4)
    A.label((1, 1), 'before: floor and normal (0, 1, 0)', -10, -6, GREY, 'start', 11, 'bold')
    A.seg((4, -3), (6, -3), INK, 4)
    varrow(A, base, (base[0] + good[0], base[1] + good[1]), ACCENT, 3)
    A.label((5, -2), 'w = 0: (0, 1, 0), right', 6, -6, ACCENT, 'start', 12, 'bold')
    varrow(A, base, (base[0] + bad[0], base[1] + bad[1]), TRUE, 3)
    A.label((9, -5), 'w = 1: (4, \u22122, 0), wrong', 0, 22, TRUE, 'end', 12, 'bold')
    A.label((9, -5), 'length \u221a20 \u2248 4.47, not 1', 0, 38, TRUE, 'end', 11)
    s.text(280, 20, 'Move the scene by (4, \u22123, 0): the floor moves, its normal must not', 13, weight='bold')
    s.save('vec-w-normal-bug.svg', OUT)


def vectors_lesson_11():
    vec_point_minus_point()
    vec_bullet_level_shift()
    vec_normal_bug()


# ---------- lesson 12: lerp, rays and triangles ----------

def lerp_exact(a, b, t):
    return tuple(Fraction(x) + t * (Fraction(y) - Fraction(x)) for x, y in zip(a, b))


def bary_exact(ws, cs):
    return tuple(sum(w * Fraction(c[i]) for w, c in zip(ws, cs)) for i in range(3))


def vec_trimmed_stroke():
    """Worked example: only t = 0.2 to 0.8 of the segment (2, 2) to (12, 10) is drawn."""
    A, B = (2, 2), (12, 10)
    p_lo = lerp_exact(A, B, Fraction(1, 5))
    p_hi = lerp_exact(A, B, Fraction(4, 5))
    assert p_lo == (4, Fraction(18, 5)) and p_hi == (10, Fraction(42, 5))
    s = new_svg(600, 390, 'Trimming the segment from A (2, 2) to B (12, 10): drawing only t = 0.2 to 0.8 leaves '
                          'the endpoints P(0.2) = (4, 3.6) and P(0.8) = (10, 8.4). The grey dashed parts are cut off')
    A_ax = Axes(s, 50, 340, 28, (0, 13), (0, 11))
    A_ax.seg(A, B, GREY, 2, '6 5')
    A_ax.seg(tuple(float(v) for v in p_lo), tuple(float(v) for v in p_hi), ORANGE, 4)
    A_ax.dot(A, GREY, 5)
    A_ax.dot(B, GREY, 5)
    A_ax.dot(tuple(float(v) for v in p_lo), PIX, 6)
    A_ax.dot(tuple(float(v) for v in p_hi), PIX, 6)
    A_ax.label(A, 'A (2, 2)', -6, 20, GREY, 'start', 11, 'bold')
    A_ax.label(tuple(float(v) for v in p_lo), 'P(0.2) = (4, 3.6)', -6, 20, PIX, 'start', 12, 'bold')
    A_ax.label(tuple(float(v) for v in p_hi), 'P(0.8) = (10, 8.4)', 8, -10, PIX, 'start', 12, 'bold')
    A_ax.label(B, 'B (12, 10)', 8, -8, GREY, 'start', 11, 'bold')
    s.text(300, 24, 'Only t = 0.2 to 0.8 is drawn: the grey dashed ends are trimmed off', 13, weight='bold')
    s.text(300, 372, 'Orange: the drawn part. Grey dashed: the trimmed-off ends.', 11)
    s.save('vec-trimmed-stroke.svg', OUT)


def vec_lerp_halfway_colour():
    """Worked example: halfway from (40, 80, 120) to (200, 40, 0) is (120, 60, 60)."""
    a, b, mid = (40, 80, 120), (200, 40, 0), lerp_exact((40, 80, 120), (200, 40, 0), Fraction(1, 2))
    assert mid == (120, 60, 60)
    s = new_svg(620, 210, 'Lerp from (40, 80, 120) to (200, 40, 0). At t = 0.5 every channel is halfway, '
                          'giving (120, 60, 60)')
    x0, w, n = 40, 540, 48
    for i in range(n):
        t = Fraction(i, n - 1)
        r, g, bl = lerp_exact(a, b, t)
        s.rect(x0 + i * w / n, 55, w / n + 0.6, 56, f'rgb({float(r):.0f},{float(g):.0f},{float(bl):.0f})')
    for t, lab in ((0, 't = 0: (40, 80, 120)'), (Fraction(1, 2), 't = 0.5: (120, 60, 60)'),
                   (1, 't = 1: (200, 40, 0)')):
        x = x0 + float(t) * (w - w / n) + w / n / 2
        s.line(x, 113, x, 125, INK, 1.5)
        s.text(x, 142, lab, 11, INK, 'middle', 'bold' if t == Fraction(1, 2) else 'normal')
    s.text(310, 36, 'Halfway between two colours: every channel is halfway too', 13, weight='bold')
    s.text(310, 186, 'R: (40 + 200)/2 = 120    G: (80 + 40)/2 = 60    B: (120 + 0)/2 = 60', 11)
    s.save('vec-lerp-halfway-colour.svg', OUT)


def vec_ray_negative_direction():
    """Worked example: O = (5, 4), D = (-1, -0.5) reaches the wall x = 1 at t = 4, point (1, 2)."""
    O, D = (5, 4), (Fraction(-1), Fraction(-1, 2))
    t = (Fraction(1) - O[0]) / D[0]
    hit = (O[0] + t * D[0], O[1] + t * D[1])
    assert t == 4 and hit == (1, 2)
    s = new_svg(540, 360, 'A ray from O (5, 4) in direction D = (-1, -0.5) travels down and to the left. It '
                          'reaches the wall x = 1 when 5 - t = 1, so t = 4, at the point (1, 2)')
    A = Axes(s, 60, 300, 48, (0, 6), (0, 5))
    A.seg((1, 0), (1, 5), INK, 5)
    A.label((1, 5), 'wall x = 1', -8, -10, INK, 'end', 12, 'bold')
    varrow(A, O, tuple(float(v) for v in hit), ORANGE, 3)
    A.dot(O, PIX, 6)
    A.dot(tuple(float(v) for v in hit), PIX, 6)
    A.label(O, 'O (5, 4)', 8, -10, PIX, 'start', 12, 'bold')
    A.label(tuple(float(v) for v in hit), 'hit (1, 2) at t = 4', 8, 20, PIX, 'start', 12, 'bold')
    A.label((3, 3.4), 'D = (-1, -0.5)', 0, -10, ORANGE, 'middle', 12, 'bold')
    s.text(270, 24, 'A ray going down and to the left: solve 5 - t = 1 to get t = 4', 13, weight='bold')
    s.text(270, 340, '5 + t(-1) = 1  gives  -t = -4,  so t = 4. Then P(4) = (5 - 4, 4 - 2) = (1, 2).', 11)
    s.save('vec-ray-negative-direction.svg', OUT)


def vec_ray_nearest_hit():
    """Worked example: hits at t = -2, 3 and 5 on one ray; the camera sees the smallest positive, t = 3."""
    hits = (('sphere, far side', Fraction(-2)), ('sphere, near side', Fraction(3)), ('wall', Fraction(5)))
    positives = [t for _, t in hits if t > 0]
    assert min(positives) == 3 and all(t > 0 for t in positives) and len(positives) == 2
    s = new_svg(620, 230, 'One ray meets a sphere at t = -2 and t = 3 and a wall at t = 5. The hit at t = -2 is '
                          'behind the camera, so it is crossed out. Of the forward hits, t = 3 is smallest, so the '
                          'camera sees the sphere there')
    X = lambda t: 80 + (float(t) + 3) * 48
    s.line(X(-3), 120, X(6), 120, INK, 2)
    for t in range(-3, 7):
        s.line(X(t), 114, X(t), 126, INK, 1.2)
        s.text(X(t), 146, str(t), 11)
    s.text(X(-1), 92, 't: behind the camera      in front of the camera', 11, INK, 'middle')
    plan = ((Fraction(-2), 'sphere at t = -2: behind', TRUE, True),
            (Fraction(3), 'sphere at t = 3: nearest forward hit', ACCENT, False),
            (Fraction(5), 'wall at t = 5: hidden behind the sphere', GREY, False))
    for t, lab, col, crossed in plan:
        x = X(t)
        if crossed:
            s.line(x - 9, 108, x + 9, 132, TRUE, 3)
            s.line(x - 9, 132, x + 9, 108, TRUE, 3)
            s.text(x, 62, lab, 12, TRUE, 'middle', 'bold')
        else:
            s.circle(x, 120, 8, col)
            dy = -52 if t == 3 else 52
            anchor = 'middle'
            s.text(x, 120 + dy, lab, 12, col, anchor, 'bold')
            s.line(x, 112 if dy < 0 else 128, x, 120 + dy + (14 if dy < 0 else -14), col, 1.4)
    s.circle(X(3), 120, 12, 'none', ACCENT)
    s.text(310, 24, 'Keep the smallest positive t', 14, weight='bold')
    s.text(310, 205, 't = -2 is thrown away. Between 3 and 5, the camera sees 3.', 11)
    s.save('vec-ray-nearest-hit.svg', OUT)


def vec_barycentric_mixed_colours():
    """Worked example: weights 1/4, 1/2, 1/4 on (200,100,0), (0,100,200), (100,0,100) give (75, 75, 125)."""
    cs = ((200, 100, 0), (0, 100, 200), (100, 0, 100))
    ws = (Fraction(1, 4), Fraction(1, 2), Fraction(1, 4))
    got = bary_exact(ws, cs)
    assert got == (75, 75, 125) and sum(ws) == 1
    A, B, C = (1, 1), (9, 1), (5, 8)
    P = tuple(float(sum(w * Fraction(p[i]) for w, p in zip(ws, (A, B, C)))) for i in range(2))
    assert P == (6.0, 2.75)
    s = new_svg(700, 400, 'Blending a triangle corner colours (200, 100, 0), (0, 100, 200) and (100, 0, 100) with '
                          'barycentric weights 0.25, 0.5 and 0.25. The pixel at those weights, inside the triangle, '
                          'gets the colour (75, 75, 125): a quarter of the first, half of the second, a quarter of the third')
    A_ax = Axes(s, 50, 340, 34, (0, 10), (0, 9))
    A_ax.poly((A, B, C), INK, 2)
    for p, c, lab in ((A, cs[0], 'C1'), (B, cs[1], 'C2'), (C, cs[2], 'C3')):
        A_ax.dot(p, f'rgb({c[0]},{c[1]},{c[2]})', 9)
        A_ax.label(p, lab, 10, -8, INK, 'start', 12, 'bold')
    A_ax.dot(P, 'rgb(75,75,125)', 9)
    A_ax.label(P, 'pixel P', 10, 18, INK, 'start', 12, 'bold')
    s.text(350, 24, 'A pixel blended from three different corner colours', 13, weight='bold')
    x = 440
    rows = (('C1 (200, 100, 0)', 'x 1/4 = (50, 25, 0)'), ('C2 (0, 100, 200)', 'x 1/2 = (0, 50, 100)'),
            ('C3 (100, 0, 100)', 'x 1/4 = (25, 0, 25)'))
    for i, (a, b) in enumerate(rows):
        s.text(x, 90 + i * 34, a, 12, INK, 'start', 'bold')
        s.text(x, 108 + i * 34, b, 11, INK, 'start')
    s.rect(x, 214, 22, 22, 'rgb(75,75,125)')
    s.text(x + 32, 232, '(75, 75, 125)', 13, INK, 'start', 'bold')
    s.text(x, 268, 'Add the three parts channel by channel.', 11, INK, 'start')
    s.text(x, 290, 'Weights 1/4 + 1/2 + 1/4 = 1, so nothing is lost.', 11, INK, 'start')
    s.save('vec-barycentric-mixed-colours.svg', OUT)


def vec_barycentric_edge():
    """Worked example: weights 1/2, 1/2, 0 put the pixel midway along edge C1-C2, colour (127.5, 127.5, 0)."""
    cs = ((255, 0, 0), (0, 255, 0), (0, 0, 255))
    ws = (Fraction(1, 2), Fraction(1, 2), Fraction(0))
    got = bary_exact(ws, cs)
    assert got == (Fraction(255, 2), Fraction(255, 2), 0) and sum(ws) == 1
    A, B, C = (1, 1), (9, 1), (5, 8)
    P = tuple(float(sum(w * Fraction(p[i]) for w, p in zip(ws, (A, B, C)))) for i in range(2))
    assert P == (5.0, 1.0) == ((A[0] + B[0]) / 2, (A[1] + B[1]) / 2)
    s = new_svg(700, 400, 'A pixel on the edge between the red corner C1 and the green corner C2, with barycentric '
                          'weights 0.5, 0.5 and 0. The third corner contributes nothing, so the colour is halfway '
                          'between red and green: (127.5, 127.5, 0)')
    A_ax = Axes(s, 50, 340, 34, (0, 10), (0, 9))
    A_ax.poly((A, B, C), INK, 2)
    A_ax.seg(A, B, ORANGE, 4)
    for p, c, lab in ((A, cs[0], 'C1 red, weight 0.5'), (B, cs[1], 'C2 green, weight 0.5'),
                      (C, cs[2], 'C3 blue, weight 0')):
        A_ax.dot(p, f'rgb({c[0]},{c[1]},{c[2]})', 9)
        A_ax.label(p, lab, 10, -8, INK, 'start', 11, 'bold')
    A_ax.dot(P, 'rgb(128,128,0)', 10)
    A_ax.label(P, 'pixel P, midway along C1-C2', 0, 24, INK, 'middle', 12, 'bold')
    s.text(350, 24, 'On an edge, one weight is 0', 13, weight='bold')
    x = 440
    s.text(x, 100, '0.5 x (255, 0, 0) = (127.5, 0, 0)', 12, INK, 'start')
    s.text(x, 132, '0.5 x (0, 255, 0) = (0, 127.5, 0)', 12, INK, 'start')
    s.text(x, 164, '0 x (0, 0, 255) = (0, 0, 0)', 12, INK, 'start')
    s.rect(x, 196, 22, 22, 'rgb(128,128,0)')
    s.text(x + 32, 214, 'pixel colour (127.5, 127.5, 0)', 12, INK, 'start', 'bold')
    s.text(x, 252, 'Halfway red to green is yellowish.', 11, INK, 'start')
    s.text(x, 274, 'No blue: the blue corner has weight 0.', 11, INK, 'start')
    s.save('vec-barycentric-edge.svg', OUT)


def vectors_lesson_12():
    vec_trimmed_stroke()
    vec_lerp_halfway_colour()
    vec_ray_negative_direction()
    vec_ray_nearest_hit()
    vec_barycentric_mixed_colours()
    vec_barycentric_edge()
    assert bary_exact((Fraction(1, 2), Fraction(3, 10), Fraction(1, 5)),
                      ((255, 0, 0), (0, 255, 0), (0, 0, 255))) == (Fraction(255, 2), Fraction(153, 2), 51)
    assert lerp_exact((255, 0, 0), (0, 0, 255), Fraction(3, 10)) == (Fraction(357, 2), 0, Fraction(153, 2))
    # quiz checks
    assert lerp_exact((0, 100, 200), (200, 100, 0), Fraction(1, 4)) == (50, 100, 150)
    assert (Fraction(-1) - 3) / Fraction(-1) == 4                       # floor y = -1 from O = (2, 3), D = (0.5, -1)
    assert bary_exact((Fraction(1, 4), Fraction(1, 2), Fraction(1, 4)),
                      ((100, 0, 0), (0, 200, 0), (0, 0, 100))) == (25, 100, 25)
    assert Fraction(7, 10) + Fraction(1, 5) + Fraction(1, 5) == Fraction(11, 10)   # the too-bright weights question


# ---------- lesson 13: lighting, normals and the camera ----------

def dot_frac(a, b):
    return sum(Fraction(x) * Fraction(y) for x, y in zip(a, b))


def cross_frac(a, b):
    return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])


def reflect_frac(n, l):
    d = dot_frac(n, l)
    return tuple(2 * d * Fraction(x) - Fraction(y) for x, y in zip(n, l))


def vec_lambert_slant():
    """Worked example: N = (0, 1), L = (0.6, 0.8) gives brightness 0.8; (200, 100, 0) becomes (160, 80, 0)."""
    N, L = (Fraction(0), Fraction(1)), (Fraction(3, 5), Fraction(4, 5))
    assert dot_frac(N, L) == Fraction(4, 5) and max(Fraction(0), dot_frac(N, L)) == Fraction(4, 5)
    assert tuple(Fraction(c) * Fraction(4, 5) for c in (200, 100, 0)) == (160, 80, 0)
    s = new_svg(560, 320, 'Lambert lighting at a slant. The normal N is (0, 1), straight up, and the light direction '
                          'L is (0.6, 0.8). N dot L is 0.8, so the brightness is 0.8, and a material colour of '
                          '(200, 100, 0) times 0.8 is (160, 80, 0)')
    cx, cy = 250, 215
    s.rect(cx - 170, cy, 340, 16, 'rgb(160,80,0)', INK, 1.5)
    sarrow(s, cx, cy, cx, cy - 110, INK, 2.6)
    sarrow(s, cx, cy, cx + 84, cy - 112, ORANGE, 2.6)
    s.text(cx - 14, cy - 102, 'N = (0, 1)', 13, INK, 'end', 'bold')
    s.text(cx + 96, cy - 104, 'L = (0.6, 0.8)', 13, ORANGE, 'start', 'bold')
    s.text(cx, cy + 42, 'surface, lit at a slant', 12)
    s.text(280, 32, 'At a slant: brightness = max(0, N · L) = 0.8', 14, INK, 'middle', 'bold')
    s.text(280, 282, 'N · L = 0 × 0.6 + 1 × 0.8 = 0.8', 12)
    s.text(280, 304, 'Material (200, 100, 0) × 0.8 = (160, 80, 0)', 12, INK, 'middle', 'bold')
    s.save('vec-lambert-slant.svg', OUT)


def vec_lambert_behind():
    """Worked example: N = (0, 1), L = (0.6, -0.8) gives N dot L = -0.8, clamped to brightness 0."""
    N, L = (Fraction(0), Fraction(1)), (Fraction(3, 5), Fraction(-4, 5))
    assert dot_frac(N, L) == Fraction(-4, 5) and max(Fraction(0), dot_frac(N, L)) == 0
    s = new_svg(560, 340, 'Lambert lighting with the light behind the surface. The normal N is (0, 1) and the light '
                          'direction L is (0.6, minus 0.8), pointing down and to the right, under the surface. '
                          'N dot L is minus 0.8, so max with 0 gives brightness 0 and the strip is black')
    cx, cy = 250, 175
    s.rect(cx - 170, cy, 340, 16, 'rgb(0,0,0)', INK, 1.5)
    sarrow(s, cx, cy, cx, cy - 110, INK, 2.6)
    sarrow(s, cx, cy, cx + 84, cy + 112, ORANGE, 2.6)
    s.text(cx - 14, cy - 102, 'N = (0, 1)', 13, INK, 'end', 'bold')
    s.text(cx + 96, cy + 118, 'L = (0.6, −0.8)', 13, ORANGE, 'start', 'bold')
    s.text(cx, cy + 40, 'surface, lit from behind: black', 12)
    s.text(280, 32, 'Facing away: N · L is negative, so the brightness clamps to 0', 13, INK, 'middle', 'bold')
    s.text(280, 312, 'N · L = 0 × 0.6 + 1 × (−0.8) = −0.8,  max(0, −0.8) = 0', 12)
    s.text(280, 334, 'Material (200, 100, 0) × 0 = (0, 0, 0)', 12, INK, 'middle', 'bold')
    s.save('vec-lambert-behind.svg', OUT)


def vec_lambert_long_normal():
    """Worked example: raw N = (0, 2) with L = (0, 1) gives dot 2 (blown out); normalised N = (0, 1) gives 1."""
    raw, unit, L = (Fraction(0), Fraction(2)), (Fraction(0), Fraction(1)), (Fraction(0), Fraction(1))
    assert dot_frac(raw, L) == 2 and dot_frac(unit, L) == 1
    assert raw[1] / 2 == unit[1]  # length of raw is 2, dividing by it gives the unit vector
    s = new_svg(600, 340, 'Why the normal must be normalised before lighting. On the left the normal is (0, 2), twice '
                          'unit length, and with the light overhead L = (0, 1) the dot product is 2: the strip is '
                          'twice as bright as possible, blown out. On the right the normal is normalised to (0, 1) '
                          'and the dot product is 1')
    for cx, nlen, rgb, lab, sub_lab, col in (
            (165, 178, 'rgb(255,200,0)', 'raw N = (0, 2):  N · L = 2', '(200, 100, 0) × 2 = (400, 200, 0), clipped', TRUE),
            (430, 89, 'rgb(200,100,0)', 'normalised N = (0, 1):  N · L = 1', '(200, 100, 0) × 1 = (200, 100, 0)', ACCENT)):
        cy = 232
        s.rect(cx - 125, cy, 250, 16, rgb, INK, 1.5)
        sarrow(s, cx, cy, cx, cy - 89, ORANGE, 2.6)
        sarrow(s, cx, cy, cx, cy - nlen, col, 2.6)
        s.text(cx + 12, cy - 84, 'L', 13, ORANGE, 'start', 'bold')
        s.text(cx - 12, cy - nlen + 6, 'N', 13, col, 'end', 'bold')
        s.text(cx, 284, lab, 12, col, 'middle', 'bold')
        s.text(cx, 306, sub_lab, 11)
    s.text(300, 32, 'The same light, twice the brightness: normalise N first', 14, INK, 'middle', 'bold')
    s.text(300, 330, 'Length of (0, 2) is 2, so (0, 2) ÷ 2 = (0, 1).', 11)
    s.save('vec-lambert-long-normal.svg', OUT)


def vec_reflect_slanted():
    """Worked example: N = (0.6, 0.8), L = (0, 1) gives R = (0.96, 0.28) = (24/25, 7/25)."""
    N, L = (Fraction(3, 5), Fraction(4, 5)), (Fraction(0), Fraction(1))
    d = dot_frac(N, L)
    R = reflect_frac(N, L)
    assert d == Fraction(4, 5) and R == (Fraction(24, 25), Fraction(7, 25))
    proj = (2 * d * N[0], 2 * d * N[1])
    assert proj == (Fraction(24, 25), Fraction(32, 25)) and dot_frac(R, R) == 1
    s = new_svg(620, 385, 'Reflecting L = (0, 1) about a slanted normal N = (0.6, 0.8). The surface is the line '
                          'through the origin at right angles to N. N dot L is 0.8, so 2(N dot L)N is '
                          '(0.96, 1.28), and R = 2(N dot L)N minus L is (0.96, 0.28)')
    A = Axes(s, 70, 330, 105, (-2, 2), (-1, 2))
    perp = (Fraction(-4, 5), Fraction(3, 5))
    A.seg(tuple(float(-perp[i] * Fraction(95, 100)) for i in range(2)),
          tuple(float(perp[i] * Fraction(95, 100)) for i in range(2)), INK, 4)
    varrow(A, (0, 0), tuple(float(v) for v in proj), ACCENT, 2, '6 3')
    A.seg(tuple(float(v) for v in L), tuple(float(v) for v in proj), GREY, 1.2, '4 3')
    A.seg(tuple(float(v) for v in proj), tuple(float(v) for v in R), GREY, 1.2, '4 3')
    varrow(A, (0, 0), tuple(float(v) for v in N), INK, 2.6)
    varrow(A, (0, 0), tuple(float(v) for v in L), ORANGE, 2.8)
    varrow(A, (0, 0), tuple(float(v) for v in R), TRUE, 2.8)
    A.dot(tuple(float(v) for v in proj), ACCENT, 4)
    A.label(N, 'N = (0.6, 0.8)', 10, 2, INK, 'start', 12, 'bold')
    A.label(L, 'L = (0, 1)', 10, -8, ORANGE, 'start', 12, 'bold')
    A.label(R, 'R = (0.96, 0.28)', 10, 18, TRUE, 'start', 12, 'bold')
    A.label(proj, '2(N·L)N = (0.96, 1.28)', 10, -10, ACCENT, 'start', 11, 'bold')
    s.text(310, 26, 'A slanted normal: R is not just L with its x flipped', 13, INK, 'middle', 'bold')
    s.text(310, 370, 'R = 2(0.8)(0.6, 0.8) − (0, 1) = (0.96, 1.28) − (0, 1) = (0.96, 0.28)', 12, INK, 'middle', 'bold')
    s.save('vec-reflect-slanted.svg', OUT)


def vec_reflect_grazing():
    """Worked example: N = (0, 1), L = (1, 0) grazing along the surface gives N dot L = 0 and R = (-1, 0)."""
    N, L = (Fraction(0), Fraction(1)), (Fraction(1), Fraction(0))
    assert dot_frac(N, L) == 0 and reflect_frac(N, L) == (-1, 0)
    s = new_svg(560, 380, 'Reflecting a grazing light. The normal N is (0, 1) and the light direction L is (1, 0), '
                          'along the surface. N dot L is 0, so R = 2(N dot L)N minus L is just minus L: (-1, 0). '
                          'The diffuse brightness max(0, N dot L) is also 0 here')
    A = Axes(s, 110, 275, 85, (-2, 2), (-1, 2), ticks=False)
    A.seg((-1.3, 0), (1.3, 0), INK, 4)
    varrow(A, (0, 0), (1, 0), ORANGE, 2.8)
    varrow(A, (0, 0), (-1, 0), TRUE, 2.8)
    varrow(A, (0, 0), (0, 1), INK, 2.6)
    A.label((1, 0), 'L = (1, 0), grazing', 6, -16, ORANGE, 'start', 12, 'bold')
    A.label((-1, 0), 'R = (−1, 0)', -6, -16, TRUE, 'end', 12, 'bold')
    A.label((0, 1), 'N = (0, 1)', 10, 2, INK, 'start', 12, 'bold')
    A.label((0, 0), 'surface', 0, 22, INK, 'middle', 11)
    s.text(280, 28, 'Grazing light: N · L = 0, so R = −L', 14, INK, 'middle', 'bold')
    s.text(280, 355, 'R = 2(0)N − L = (0, 0) − (1, 0) = (−1, 0). No diffuse light either: max(0, 0) = 0.', 12)
    s.save('vec-reflect-grazing.svg', OUT)


def vec_cull_facing():
    """Worked example: N = (0, 1) with V = (0.6, 0.8) gives dot 0.8 (drawn); the flipped normal gives -0.8 (culled)."""
    V = (Fraction(3, 5), Fraction(4, 5))
    assert dot_frac((0, 1), V) == Fraction(4, 5) and dot_frac((0, -1), V) == Fraction(-4, 5)
    s = new_svg(680, 365, 'Back-face culling seen from the side. In the left panel the triangle plate has normal '
                          'N = (0, 1) and V = (0.6, 0.8) points from the plate to the camera, so N dot V is 0.8, '
                          'positive, and the triangle is drawn. In the right panel the same plate has its normal '
                          'flipped to (0, minus 1), N dot V is minus 0.8, and the triangle is culled')
    A = Axes(s, 40, 292, 48, (-3, 10), (-2, 3), ticks=False)
    for cx, n_tip, lab, col, verdict in ((0, (0, 1.25), 'N = (0, 1)', ACCENT, 'N · V = 0.8 > 0: drawn'),
                                         (5, (5, -1.25), 'N = (0, −1)', TRUE, 'N · V = −0.8 < 0: culled')):
        A.seg((cx - 0.95, 0), (cx + 0.95, 0), INK, 5)
        varrow(A, (cx, 0), n_tip, col, 2.8)
        varrow(A, (cx, 0), (cx + float(V[0]) * 1.35, float(V[1]) * 1.35), ORANGE, 2.8)
        A.dot((cx + float(V[0]) * 1.35, float(V[1]) * 1.35), PIX, 6)
        if col == ACCENT:
            A.label(n_tip, lab, -10, 4, col, 'end', 12, 'bold')
            A.label((cx, 0), 'front face', 0, 26, INK, 'middle', 12, 'bold')
        else:
            A.label(n_tip, lab, 10, 4, col, 'start', 12, 'bold')
            A.label((cx, 0), 'back face', -12, 26, INK, 'end', 12, 'bold')
        A.label((cx + float(V[0]) * 1.35, float(V[1]) * 1.35), 'V to camera', 10, -6, ORANGE, 'start', 11, 'bold')
        s.text(A.X(cx), 42, verdict, 13, col, 'middle', 'bold')
    A.seg((4.35, -0.55), (5.65, 0.55), TRUE, 3)
    A.seg((4.35, 0.55), (5.65, -0.55), TRUE, 3)
    s.text(340, 26, 'Same plate, same camera: the normal decides', 14, INK, 'middle', 'bold')
    s.text(340, 348, 'V points from the triangle to the camera. Point V the other way and both signs flip.', 11)
    s.save('vec-cull-facing.svg', OUT)


def vec_camera_axes():
    """Worked example: f = (1, 0, 0), up = (0, 1, 0) gives right = f cross up = (0, 0, 1), true up = (0, 1, 0)."""
    f, up = (1, 0, 0), (0, 1, 0)
    right = cross_frac(f, up)
    true_up = cross_frac(right, f)
    assert right == (0, 0, 1) and true_up == (0, 1, 0)
    assert dot_frac(right, f) == 0 and dot_frac(right, up) == 0 and dot_frac(f, up) == 0
    s = new_svg(600, 385, 'Camera axes built with cross products, drawn obliquely. The camera looks along f = (1, 0, 0) '
                          'with up (0, 1, 0). right = f cross up = (0, 0, 1), drawn going down and to the left, and '
                          'true up = right cross f = (0, 1, 0). All three axes are at right angles')
    def P(p):
        x, y, z = p
        return (268 + 135 * x - 58 * z, 228 - 125 * y + 42 * z)
    o = P((0, 0, 0))
    s.rect(o[0] - 23, o[1] - 23, 46, 46, 'none', INK, 2)
    for vec, col, lab, dx, dy, anchor in (
            (f, ORANGE, 'forward f = (1, 0, 0)', 12, 4, 'start'),
            (up, INK, 'up = (0, 1, 0)', 0, -12, 'middle'),
            (right, TRUE, 'right = f × up = (0, 0, 1)', -12, 10, 'end')):
        t = P(vec)
        sarrow(s, o[0], o[1], t[0], t[1], col, 2.8)
        s.text(t[0] + dx, t[1] + dy, lab, 12, col, anchor, 'bold')
    s.text(o[0] + 52, o[1] + 52, 'camera', 11, INK, 'middle', 'bold')
    s.text(300, 28, 'Two cross products build the camera', 14, INK, 'middle', 'bold')
    s.text(300, 348, 'right = f × up = (0, 0, 1)     true up = right × f = (0, 1, 0)', 12, INK, 'middle', 'bold')
    s.text(300, 370, 'Here the hint was already perpendicular, so true up = the hint. A slanted hint gets replaced.', 11)
    s.save('vec-camera-axes.svg', OUT)


def vectors_lesson_13():
    vec_lambert_slant()
    vec_lambert_behind()
    vec_lambert_long_normal()
    vec_reflect_slanted()
    vec_reflect_grazing()
    vec_cull_facing()
    vec_camera_axes()
    # the mirror reflection and the winding normal already have pictures
    # (vec_reflection() in cg_vectors_curves.py, vec_cross_normal() in maths_vectors.py); assert their numbers here too
    assert reflect_frac((0, 1), (Fraction(-3, 5), Fraction(4, 5))) == (Fraction(3, 5), Fraction(4, 5))
    assert cross_frac((-1, 2, 0), (-1, 0, 2)) == (4, 2, 2)
    assert cross_frac((-1, 0, 2), (-1, 2, 0)) == (-4, -2, -2)   # swapped edges: the normal flips
    # quiz checks (worked problems)
    assert dot_frac((0, 1), (Fraction(4, 5), Fraction(3, 5))) == Fraction(3, 5)                 # Q1: brightness 0.6
    assert reflect_frac((0, 1), (Fraction(-4, 5), Fraction(3, 5))) == (Fraction(4, 5), Fraction(3, 5))  # Q2
    assert dot_frac((0, 1, 0), (Fraction(3, 5), Fraction(-4, 5), 0)) == Fraction(-4, 5)         # Q3: culled
    assert cross_frac((0, 0, -1), (0, 1, 0)) == (1, 0, 0)                                        # Q4: camera right
    assert dot_frac((0, 0, 4), (0, 0, 1)) == 4                                                   # Q6: before normalising
    assert reflect_frac((1, 0), (Fraction(3, 5), Fraction(4, 5))) == (Fraction(3, 5), Fraction(-4, 5))  # Q7


if __name__ == '__main__':
    dda_lesson_03()
    drift_lesson_04()
    bresenham_lesson_05()
    bresenham_lesson_06()
    midpoint_lesson_07()
    antialiasing_lesson_08()
    circle_lesson_09()
    polygon_lesson_10()
    vectors_lesson_11()
    vectors_lesson_12()
    vectors_lesson_13()
