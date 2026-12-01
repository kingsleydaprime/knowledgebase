"""Draw the pictures for the extra worked examples in the computer-graphics maths lessons.

    python3 scripts/diagrams/cg_more_examples.py      # run from the vault root

Each lesson with maths gets 3-5 worked examples. The pictures for the extra ones
live here, prefixed by the lesson topic (dda-, ...). Every picture runs the same
algorithm the lesson teaches (dda_points from computer_graphics.py, in exact
fractions) and asserts the lesson's table before drawing.
Output: computer-graphics/images/*.svg.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from svgkit import INK, PIX, TRUE, Svg  # noqa: E402
from computer_graphics import ORANGE, OUT, PixelGrid, dda_points  # noqa: E402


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


if __name__ == '__main__':
    dda_lesson_03()
