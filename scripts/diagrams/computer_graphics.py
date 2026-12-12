"""Draw the computer-graphics lesson diagrams as small SVG files.

    python3 scripts/diagrams/computer_graphics.py      # run from the vault root

Every picture is computed from the same algorithm the lesson teaches (Bresenham,
midpoint circle, Cohen-Sutherland codes, de Casteljau, rotation about a pivot),
so the diagram can't disagree with the worked example. No libraries needed.
Output: computer-graphics/images/*.svg. Each SVG has its own light background,
so it reads the same in light and dark mode.
"""
import math
import os

OUT = os.path.join('computer-graphics', 'images')

import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from svgkit import INK, GRID, PIX, PIX2, TRUE, ACCENT, BG, Svg, flowchart  # noqa: E402
Svg.subscripts = True   # x_k is drawn as x with a lowered k, never with the underscore


class PixelGrid:
    """A grid with the origin at the bottom-left, as in the lessons."""

    def __init__(self, svg, cols, rows, cell, left=40, top=20):
        self.s, self.cols, self.rows, self.c = svg, cols, rows, cell
        self.left, self.top = left, top

    def px(self, x):            # centre of column x
        return self.left + (x + 0.5) * self.c

    def py(self, y):            # centre of row y (y grows upward)
        return self.top + (self.rows - y - 0.5) * self.c

    def draw(self, label_every=1):
        s, c = self.s, self.c
        for i in range(self.cols + 1):
            s.line(self.left + i * c, self.top, self.left + i * c, self.top + self.rows * c, GRID, 1)
        for j in range(self.rows + 1):
            s.line(self.left, self.top + j * c, self.left + self.cols * c, self.top + j * c, GRID, 1)
        for x in range(0, self.cols, label_every):
            s.text(self.px(x), self.top + self.rows * c + 16, str(x), 11)
        for y in range(0, self.rows, label_every):
            s.text(self.left - 10, self.py(y) + 4, str(y), 11, anchor='end')

    def pixel(self, x, y, fill=PIX):
        pad = 1.5
        self.s.rect(self.left + x * self.c + pad, self.top + (self.rows - 1 - y) * self.c + pad,
                    self.c - 2 * pad, self.c - 2 * pad, fill)

    def true_line(self, x0, y0, x1, y1, color=TRUE):
        self.s.line(self.px(x0), self.py(y0), self.px(x1), self.py(y1), color, 2)


# ---------- the algorithms, exactly as the lessons state them ----------

def bresenham(x0, y0, x1, y1):
    dx, dy = abs(x1 - x0), abs(y1 - y0)
    sx, sy = (1 if x1 >= x0 else -1), (1 if y1 >= y0 else -1)
    x, y, pts = x0, y0, [(x0, y0)]
    if dx >= dy:
        p = 2 * dy - dx
        for _ in range(dx):
            x += sx
            if p < 0:
                p += 2 * dy
            else:
                y += sy
                p += 2 * dy - 2 * dx
            pts.append((x, y))
    else:
        p = 2 * dx - dy
        for _ in range(dy):
            y += sy
            if p < 0:
                p += 2 * dx
            else:
                x += sx
                p += 2 * dx - 2 * dy
            pts.append((x, y))
    return pts


def midpoint_circle_octant(r):
    x, y, p = 0, r, 1 - r
    pts = [(x, y)]
    while x < y:
        x += 1
        if p < 0:
            p += 2 * x + 1
        else:
            y -= 1
            p += 2 * (x - y) + 1
        pts.append((x, y))
    return [(a, b) for a, b in pts if a <= b]


def eight_way(pts):
    out = set()
    for x, y in pts:
        for a, b in ((x, y), (y, x), (-x, y), (-y, x), (x, -y), (y, -x), (-x, -y), (-y, -x)):
            out.add((a, b))
    return out


def lerp(a, b, t):
    return (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)


def de_casteljau_levels(ps, t):
    levels = [ps]
    while len(levels[-1]) > 1:
        prev = levels[-1]
        levels.append([lerp(prev[i], prev[i + 1], t) for i in range(len(prev) - 1)])
    return levels


# ---------- the diagrams ----------

def bresenham_shallow():
    pts = bresenham(2, 3, 9, 8)
    assert pts == [(2, 3), (3, 4), (4, 4), (5, 5), (6, 6), (7, 7), (8, 7), (9, 8)]
    s = Svg(470, 380, 'Bresenham line from (2,3) to (9,8): eight lit pixels hug the true red line')
    g = PixelGrid(s, 12, 11, 30, left=45, top=15)
    g.draw()
    for x, y in pts:
        g.pixel(x, y)
    g.true_line(2, 3, 9, 8)
    s.text(g.px(2) - 22, g.py(3) + 4, 'start', 11, TRUE, 'end')
    s.text(g.px(9) + 4, g.py(8) - 18, 'end', 11, TRUE)
    s.text(235, 372, 'Blue: pixels Bresenham lights. Red: the true line. No pixel is more than ½ away.', 11)
    s.save('bresenham-2-3-to-9-8.svg', OUT)


def bresenham_steep_vs_wrong_axis():
    good = bresenham(0, 0, 2, 6)
    wrong = [(x, round(3 * x)) for x in range(3)]          # stepping the short axis
    s = Svg(470, 300, 'Line (0,0) to (2,6): stepping x leaves gaps; stepping y gives a solid line')
    for k, (pts, title) in enumerate(((wrong, 'Stepping x: 3 pixels, gaps'),
                                      (good, 'Stepping y: 7 pixels, solid'))):
        g = PixelGrid(s, 4, 7, 30, left=50 + k * 230, top=20)
        g.draw()
        for x, y in pts:
            g.pixel(x, y, PIX if k else '#f59e0b')
        g.true_line(0, 0, 2, 6)
        s.text(g.left + 60, 270, title, 12, weight='bold')
    s.save('line-stepping-the-right-axis.svg', OUT)


def midpoint_circle():
    r = 10
    octant = midpoint_circle_octant(r)
    assert octant == [(0, 10), (1, 10), (2, 10), (3, 10), (4, 9), (5, 9), (6, 8), (7, 7)]
    allpts = eight_way(octant)
    n = 2 * r + 3
    s = Svg(560, 560, 'Midpoint circle, radius 10: one computed octant (dark) mirrored eight ways (light)')
    g = PixelGrid(s, n, n, 22, left=45, top=15)
    off = r + 1                                         # shift so the centre is at (11, 11)
    g.draw(label_every=n + 1)
    s.parts = [x for x in s.parts if not x.startswith('<text')]   # coordinates aren't the point here
    for x, y in allpts:
        g.pixel(x + off, y + off, PIX2)
    for x, y in octant:
        g.pixel(x + off, y + off, PIX)
    cx, cy = g.px(off), g.py(off)
    rr = r * g.c
    s.add(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{rr:.1f}" fill="none" stroke="{TRUE}" stroke-width="1.5"/>')
    s.line(cx, cy, g.px(off), g.py(off + r), INK, 1, '4 3')
    s.line(cx, cy, g.px(off + 7), g.py(off + 7), INK, 1, '4 3')
    s.circle(cx, cy, 3, INK)
    s.text(cx - 6, cy + 18, 'centre', 11, anchor='end')
    s.text(280, 546, 'Dark: the octant from (0,10) to (7,7) the algorithm computes. Light: its 7 mirror images.', 11)
    s.save('midpoint-circle-r10.svg', OUT)


def cohen_sutherland_regions():
    s = Svg(470, 360, 'Cohen-Sutherland: the window and its 8 neighbours, each with a 4-bit TBRL region code')
    x0, y0, w, h = 150, 110, 170, 130                  # window in screen space
    s.rect(x0, y0, w, h, '#dbeafe', ACCENT, 2)
    for x in (x0, x0 + w):
        s.line(x, 20, x, 330, INK, 1, '6 4')
    for y in (y0, y0 + h):
        s.line(30, y, 440, y, INK, 1, '6 4')
    cols = [(30 + x0) / 2, x0 + w / 2, (x0 + w + 440) / 2]
    rows = [(20 + y0) / 2, y0 + h / 2, (y0 + h + 330) / 2]
    codes = [['1001', '1000', '1010'], ['0001', '0000', '0010'], ['0101', '0100', '0110']]
    for r in range(3):
        for c in range(3):
            s.text(cols[c], rows[r] + 6, codes[r][c], 18, ACCENT if (r, c) == (1, 1) else INK, weight='bold')
    s.text(x0 + w / 2, y0 + h / 2 + 26, 'window', 12, ACCENT)
    s.text(235, 352, 'Bits in order Top, Bottom, Right, Left. 1 = beyond that edge.', 12)
    s.save('cohen-sutherland-region-codes.svg', OUT)


def bezier_de_casteljau():
    P = [(1, 2), (3, 8), (8, 9), (7, 3)]
    levels = de_casteljau_levels(P, 0.5)
    assert levels[-1][0] == (5.125, 7.0)
    s = Svg(470, 430, 'Cubic Bezier P0(1,2) P1(3,8) P2(8,9) P3(7,3) with de Casteljau at t = 1/2, giving B(1/2) = (5.125, 7)')
    sc, ox, oy = 40, 25, 392                        # 1 unit = 40 px, origin bottom-left
    X = lambda p: ox + p[0] * sc
    Y = lambda p: oy - p[1] * sc
    for i in range(0, 11):
        s.line(X((i, 0)), Y((0, 0)), X((i, 0)), Y((0, 9.3)), '#eef2f6', 1)
    for j in range(0, 10):
        s.line(X((0, 0)), Y((0, j)), X((10.5, 0)), Y((0, j)), '#eef2f6', 1)
    # control polygon
    s.path('M ' + ' L '.join(f'{X(p):.1f} {Y(p):.1f}' for p in P), INK, 1.2, dash='5 4')
    # de Casteljau construction lines
    colors = [None, '#f59e0b', ACCENT]
    for k in (1, 2):
        lv = levels[k]
        s.path('M ' + ' L '.join(f'{X(p):.1f} {Y(p):.1f}' for p in lv), colors[k], 1.5)
        for p in lv:
            s.circle(X(p), Y(p), 3.5, colors[k])
    # the curve itself
    pts = []
    for i in range(101):
        t = i / 100
        u = 1 - t
        b = [u ** 3, 3 * u * u * t, 3 * u * t * t, t ** 3]
        pts.append((sum(b[j] * P[j][0] for j in range(4)), sum(b[j] * P[j][1] for j in range(4))))
    s.path('M ' + ' L '.join(f'{X(p):.1f} {Y(p):.1f}' for p in pts), TRUE, 2.5)
    for i, p in enumerate(P):
        s.circle(X(p), Y(p), 5, INK)
        dx, dy = {0: (-14, 4), 1: (-14, -8), 2: (-16, -2), 3: (14, 12)}[i]
        s.text(X(p) + dx, Y(p) + dy, f'P{i}', 13, anchor='middle', weight='bold')
    b = levels[-1][0]
    s.circle(X(b), Y(b), 6, TRUE)
    s.text(X(b), Y(b) + 26, 'B(½)', 13, TRUE, 'middle', 'bold')
    s.text(235, 420, 'Dashed: control polygon. Orange, then green: de Casteljau at t = ½, giving B(½) = (5.125, 7).', 11)
    s.save('bezier-de-casteljau.svg', OUT)


def rotate_about_pivot():
    tri = [(3, 2), (5, 2), (3, 5)]
    pivot, th = (3, 2), math.radians(60)

    def rot(p):
        x, y = p[0] - pivot[0], p[1] - pivot[1]
        return (pivot[0] + x * math.cos(th) - y * math.sin(th), pivot[1] + x * math.sin(th) + y * math.cos(th))

    new = [rot(p) for p in tri]
    assert abs(new[1][0] - 4) < 1e-9 and abs(new[1][1] - (2 + math.sqrt(3))) < 1e-9
    s = Svg(470, 340, 'Triangle (3,2) (5,2) (3,5) rotated 60 degrees anticlockwise about the pivot (3,2)')
    sc, ox, oy = 55, 30, 320
    X = lambda p: ox + p[0] * sc
    Y = lambda p: oy - p[1] * sc
    for i in range(8):
        s.line(X((i, 0)), Y((0, 0)), X((i, 0)), Y((0, 5.5)), '#eef2f6', 1)
        s.text(X((i, 0)), oy + 14, str(i), 10)
    for j in range(6):
        s.line(X((0, 0)), Y((0, j)), X((7.5, 0)), Y((0, j)), '#eef2f6', 1)
        s.text(ox - 8, Y((0, j)) + 4, str(j), 10, anchor='end')
    poly = lambda ps: 'M ' + ' L '.join(f'{X(p):.1f} {Y(p):.1f}' for p in ps) + ' Z'
    s.path(poly(tri), INK, 2, fill='#e5e7eb')
    s.path(poly(new), PIX, 2.5, fill='#dbeafe')
    # the arc swept by (5,2)
    r = 2 * sc
    s.add(f'<path d="M {X((5, 2)):.1f} {Y((5, 2)):.1f} A {r} {r} 0 0 0 {X(new[1]):.1f} {Y(new[1]):.1f}" '
          f'stroke="{ACCENT}" stroke-width="1.5" fill="none" stroke-dasharray="4 3"/>')
    s.circle(X(pivot), Y(pivot), 5, TRUE)
    s.text(X(pivot), Y(pivot) + 20, 'pivot (3,2) stays put', 11, TRUE)
    s.text(X(new[1]) + 8, Y(new[1]) - 6, '(5,2) → (4, 3.73)', 11, PIX, 'start')
    s.text(235, 22, 'Grey: before. Blue: after a 60° anticlockwise rotation about the pivot.', 11)
    s.save('rotate-about-pivot.svg', OUT)


def square_rotated_30():
    sq = {'A': (-1, 1), 'B': (1, 1), 'C': (1, -1), 'D': (-1, -1)}
    c, sn = math.cos(math.radians(30)), math.sin(math.radians(30))
    rot = {k: (x * c - y * sn, x * sn + y * c) for k, (x, y) in sq.items()}
    # every corner the lesson tabulates in worked example 6, to 3 decimals
    assert {k: (round(v[0], 3), round(v[1], 3)) for k, v in rot.items()} == {
        'A': (-1.366, 0.366), 'B': (0.366, 1.366), 'C': (1.366, -0.366), 'D': (-0.366, -1.366)}, rot
    s = Svg(560, 420, 'Square A(-1,1) B(1,1) C(1,-1) D(-1,-1) and its image after a 30 degree anticlockwise rotation about the origin')
    sc, ox, oy = 110, 280, 200
    X = lambda p: ox + p[0] * sc
    Y = lambda p: oy - p[1] * sc
    for v in (-1.5, -1, -0.5, 0.5, 1, 1.5):
        s.line(X((v, 0)), 20, X((v, 0)), 380, '#eef2f6', 1)
        s.line(100, Y((0, v)), 460, Y((0, v)), '#eef2f6', 1)
    s.line(100, oy, 460, oy, INK, 1)
    s.line(ox, 20, ox, 380, INK, 1)
    order = 'ABCD'
    poly = lambda d: 'M ' + ' L '.join(f'{X(d[k]):.1f} {Y(d[k]):.1f}' for k in order) + ' Z'
    s.path(poly(sq), INK, 2, fill='#e5e7eb')
    s.path(poly(rot), PIX, 2.5, fill='#dbeafe')
    for k in order:
        s.circle(X(rot[k]), Y(rot[k]), 4, PIX)
        x, y = rot[k]
        s.text(X(rot[k]) + (16 if x >= 0 else -16), Y(rot[k]) + (-8 if y >= 0 else 18),
               f"{k}' ({x:.2f}, {y:.2f})", 11, PIX, 'start' if x >= 0 else 'end', 'bold')
    s.text(280, 408, "Grey: the square. Blue: after rotating 30° anticlockwise. Labels keep the question's letters.", 11)
    s.save('square-rotated-30.svg', OUT)


def bezier_b9():
    P = [(0, 0), (2, 0), (0, 2), (4, 4)]
    b = de_casteljau_levels(P, 0.5)[-1][0]
    assert b == (1.25, 1.25)
    s = Svg(420, 420, 'Cubic Bezier P0(0,0) P1(2,0) P2(0,2) P3(4,4): it leaves P0 heading right, arrives at P3 from P2, and passes through B(1/2) = (1.25, 1.25)')
    sc, ox, oy = 80, 50, 370
    X = lambda p: ox + p[0] * sc
    Y = lambda p: oy - p[1] * sc
    for i in range(5):
        s.line(X((i, 0)), Y((0, 0)), X((i, 0)), Y((0, 4.3)), '#eef2f6', 1)
        s.line(X((0, 0)), Y((0, i)), X((4.3, 0)), Y((0, i)), '#eef2f6', 1)
        if i:
            s.text(X((i, 0)), oy + 16, str(i), 11)
            s.text(ox - 10, Y((0, i)) + 4, str(i), 11, anchor='end')
    s.path('M ' + ' L '.join(f'{X(p):.1f} {Y(p):.1f}' for p in P), INK, 1.2, dash='5 4')
    pts = []
    for i in range(101):
        t = i / 100
        u = 1 - t
        w = [u ** 3, 3 * u * u * t, 3 * u * t * t, t ** 3]
        pts.append((sum(w[j] * P[j][0] for j in range(4)), sum(w[j] * P[j][1] for j in range(4))))
    s.path('M ' + ' L '.join(f'{X(p):.1f} {Y(p):.1f}' for p in pts), TRUE, 2.5)
    labels = {0: (-18, 18), 1: (14, -10), 2: (-20, -8), 3: (-16, -8)}
    for i, p in enumerate(P):
        s.circle(X(p), Y(p), 5, INK)
        dx, dy = labels[i]
        s.text(X(p) + dx, Y(p) + dy, f'P{i}', 13, weight='bold')
    s.circle(X(b), Y(b), 6, TRUE)
    s.text(X(b) + 12, Y(b) + 18, 'B(½) = (1.25, 1.25)', 12, TRUE, 'start', 'bold')
    s.text(210, 410, 'Dashed: control polygon. Red: the curve, inside the hull of P0 to P3.', 11)
    s.save('bezier-b9.svg', OUT)


# ---------- more diagrams: one per idea the notes describe in words ----------

ORANGE = '#f59e0b'


class Axes:
    """Equal-scale data axes for geometry pictures (origin bottom-left)."""

    def __init__(self, s, x0, y0, sc, xr, yr, ticks=True):
        self.s, self.x0, self.y0, self.sc, self.xr, self.yr = s, x0, y0, sc, xr, yr
        for i in range(xr[0], xr[1] + 1):
            s.line(self.X(i), self.Y(yr[0]), self.X(i), self.Y(yr[1]), '#eef2f6', 1)
            if ticks:
                s.text(self.X(i), self.Y(yr[0]) + 15, str(i), 10)
        for j in range(yr[0], yr[1] + 1):
            s.line(self.X(xr[0]), self.Y(j), self.X(xr[1]), self.Y(j), '#eef2f6', 1)
            if ticks:
                s.text(self.X(xr[0]) - 7, self.Y(j) + 4, str(j), 10, anchor='end')

    def X(self, x):
        return self.x0 + (x - self.xr[0]) * self.sc

    def Y(self, y):
        return self.y0 - (y - self.yr[0]) * self.sc

    def seg(self, a, b, color=INK, width=2, dash=None):
        self.s.line(self.X(a[0]), self.Y(a[1]), self.X(b[0]), self.Y(b[1]), color, width, dash)

    def poly(self, pts, color, width=2, fill='none', close=True, dash=None):
        d = 'M ' + ' L '.join(f'{self.X(x):.1f} {self.Y(y):.1f}' for x, y in pts) + (' Z' if close else '')
        self.s.path(d, color, width, fill=fill, dash=dash)

    def dot(self, p, color, r=4.5):
        self.s.circle(self.X(p[0]), self.Y(p[1]), r, color)

    def label(self, p, text, dx=8, dy=-8, color=INK, anchor='start', size=11, weight='normal'):
        self.s.text(self.X(p[0]) + dx, self.Y(p[1]) + dy, text, size, color, anchor, weight)


def arrow_defs(s):
    s.add(f'<defs><marker id="arr" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" '
          f'orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" fill="{INK}"/></marker></defs>')


def arrow(s, x1, y1, x2, y2, color=INK, width=1.6):
    s.add(f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{color}" '
          f'stroke-width="{width}" marker-end="url(#arr)"/>')


def bresenham_two_distances():
    # x_k = 0, y_k = 0; the true line crosses column x_k + 1 at height 0.35
    s = Svg(470, 330, 'At column x_k + 1 the true line sits at height y between the lower pixel y_k and the upper '
                      'pixel y_k + 1; d_lower is the gap down to y_k and d_upper the gap up to y_k + 1')
    arrow_defs(s)
    c, ox, oy = 110, 90, 215
    X = lambda x: ox + x * c
    Y = lambda y: oy - y * c
    for x in (0, 1):
        for y in (0, 1):
            s.rect(X(x) - 18, Y(y) - 18, 36, 36, PIX if (x, y) == (0, 0) else '#ffffff', INK, 1.4)
    yt = 0.35
    s.line(X(-0.3), Y(-0.3 * 0.35), X(1.6), Y(1.6 * 0.35), TRUE, 2.2)
    s.circle(X(1), Y(yt), 5, TRUE)
    s.line(X(1) + 30, Y(0), X(1) + 30, Y(yt), INK, 1, None)
    for (a, b, lab) in ((0, yt, 'd_lower = y − y_k'), (yt, 1, 'd_upper = (y_k + 1) − y')):
        arrow(s, X(1) + 30, Y((a + b) / 2), X(1) + 30, Y(b) + 3)
        arrow(s, X(1) + 30, Y((a + b) / 2), X(1) + 30, Y(a) - 3)
        s.text(X(1) + 42, Y((a + b) / 2) + 4, lab, 12, INK, 'start')
    s.text(X(0), oy + 66, 'x_k', 13, weight='bold')
    s.text(X(1), oy + 66, 'x_k + 1', 13, weight='bold')
    s.text(ox - 40, Y(0) + 4, 'y_k', 13, anchor='end', weight='bold')
    s.text(ox - 40, Y(1) + 4, 'y_k + 1', 13, anchor='end', weight='bold')
    s.text(X(1) - 26, Y(yt) + 4, 'y', 13, TRUE, 'end', 'bold')
    s.text(X(0), Y(0) - 26, 'plotted', 11, PIX, weight='bold')
    s.text(X(1), Y(1) - 26, 'upper?', 11)
    s.text(X(1), Y(0) + 34, 'lower?', 11)
    s.text(235, 318, 'Pick the candidate the true line is nearer to: lower when d_lower < d_upper.', 11)
    s.save('bresenham-two-distances.svg', OUT)


def dda_example():
    # A(0,1) to B(5,5): x_inc = 1, y_inc = 0.8, y = 1, 1.8, 2.6, 3.4, 4.2, 5
    ys = [1 + 0.8 * i for i in range(6)]
    pts = [(i, math.floor(y + 0.5)) for i, y in enumerate(ys)]
    assert pts == [(0, 1), (1, 2), (2, 3), (3, 3), (4, 4), (5, 5)]
    s = Svg(400, 300, 'DDA from (0,1) to (5,5): the exact y values 1, 1.8, 2.6, 3.4, 4.2, 5 are rounded to pick each pixel')
    g = PixelGrid(s, 7, 7, 34, left=40, top=15)
    g.draw()
    for x, y in pts:
        g.pixel(x, y)
    g.true_line(0, 1, 5, 5)
    for i, y in enumerate(ys):
        s.circle(g.px(i), g.top + (g.rows - y - 0.5) * g.c, 3.5, TRUE)
        s.text(g.px(i) + 9, g.top + (g.rows - y - 0.5) * g.c + 15, f'{y:g}', 10, TRUE, 'start', 'bold')
    s.text(200, 292, 'Red dots: exact y each step. Blue: the rounded pixel DDA lights.', 11)
    s.save('dda-0-1-to-5-5.svg', OUT)


def antialiasing_compare():
    x1, y1 = 13, 5                      # line from (0,0) to (13,5), drawn 1 pixel wide
    cols, rows = 15, 7
    pts = set(bresenham(0, 0, x1, y1))
    L = math.hypot(x1, y1)

    def coverage(px, py):
        n, hit = 6, 0
        for i in range(n):
            for j in range(n):
                x, y = px - 0.5 + (i + 0.5) / n, py - 0.5 + (j + 0.5) / n
                t = max(0, min(1, (x * x1 + y * y1) / (L * L)))
                if math.hypot(x - t * x1, y - t * y1) <= 0.5:
                    hit += 1
        return hit / (n * n)

    s = Svg(560, 215, 'The same line drawn twice: on the left each pixel is fully on or off, giving jagged steps; '
                      'on the right each pixel is shaded by how much of it the line covers, so the edge looks smooth')
    for k, title in enumerate(('Aliased: on or off', 'Antialiased: shaded by coverage')):
        g = PixelGrid(s, cols, rows, 16, left=20 + k * 280, top=40)
        g.draw(label_every=99)
        s.parts = [x for x in s.parts if not x.endswith('>0</text>')]
        for x in range(cols):
            for y in range(rows):
                if k == 0:
                    if (x, y) in pts:
                        g.pixel(x, y, INK)
                else:
                    cv = coverage(x, y)
                    if cv > 0.02:
                        g.pixel(x, y, INK if cv > 0.98 else f'rgba(31,41,51,{cv:.2f})')
        s.text(g.left + cols * 8, 28, title, 13, weight='bold')
    s.text(280, 180, 'Area sampling (as in Wu’s algorithm): a pixel the line covers 30% gets 30% intensity.', 11)
    s.text(280, 200, 'The steps are still there, but the eye blends them into a smooth, slightly softer line.', 11)
    s.save('antialiasing-compare.svg', OUT)


def raster_vs_random_scan():
    s = Svg(560, 300, 'Raster scan sweeps every row of the screen top to bottom with horizontal retraces; '
                      'random scan moves the beam only along the lines of the picture')
    arrow_defs(s)
    for k, title in enumerate(('Raster scan: every row, every frame', 'Random scan: only the picture’s lines')):
        x0, y0, w, h = 30 + k * 270, 40, 230, 200
        s.rect(x0, y0, w, h, '#f8fafc', INK, 1.3)
        s.text(x0 + w / 2, 28, title, 12, weight='bold')
        tri = [(x0 + 50, y0 + 160), (x0 + 180, y0 + 160), (x0 + 115, y0 + 40)]
        if k == 0:
            for i in range(9):
                yy = y0 + 18 + i * 21
                arrow(s, x0 + 12, yy, x0 + w - 12, yy, PIX, 1.4)
                if i < 8:
                    s.line(x0 + w - 12, yy, x0 + 12, yy + 21, '#9ca3af', 1, '3 3')
            s.path('M ' + ' L '.join(f'{x} {y}' for x, y in tri) + ' Z', TRUE, 2.5)
            s.text(x0 + w / 2, y0 + h + 22, 'blue: beam sweeps; grey dashed: retrace (beam off)', 10)
        else:
            for a, b in zip(tri, tri[1:] + tri[:1]):
                arrow(s, a[0], a[1], b[0], b[1], TRUE, 2.5)
            s.text(x0 + w / 2, y0 + h + 22, 'beam traces each line in turn, from the display file', 10)
    s.save('raster-vs-random-scan.svg', OUT)


def double_buffering():
    s = Svg(520, 230, 'Double buffering: the program draws the next frame into the hidden back buffer while the '
                      'display shows the front buffer; at vertical retrace the two are swapped')
    arrow_defs(s)
    boxes = [(30, 'Program', 'draws frame n + 1', '#e5e7eb'), (190, 'Back buffer', 'hidden, being drawn', '#fef3c7'),
             (190, 'Front buffer', 'shown on screen', '#dbeafe'), (370, 'Display', 'reads front buffer', '#e5e7eb')]
    pos = {}
    for i, (x, name, sub, fill) in enumerate(boxes):
        y = 40 if name != 'Front buffer' else 130
        if name in ('Program', 'Display'):
            y = 85
        s.rect(x, y, 130, 56, fill, INK, 1.3)
        s.text(x + 65, y + 24, name, 13, weight='bold')
        s.text(x + 65, y + 42, sub, 10)
        pos[name] = (x, y)
    arrow(s, 160, 105, 188, 75)
    arrow(s, 320, 160, 368, 125)
    arrow(s, 300, 98, 300, 128)
    arrow(s, 210, 128, 210, 98)
    s.text(255, 117, 'swap at V-sync', 10, ACCENT, 'middle', 'bold')
    s.text(260, 218, 'The screen never shows a half-drawn frame, so there is no tearing.', 11)
    s.save('double-buffering.svg', OUT)


def tearing():
    # A post moves right between frames. The display reads the buffer top to bottom; the program
    # overwrites the buffer when the display has read 4 of the 8 rows, so the screen shows
    # the old top and the new bottom.
    rows, cell, w = 8, 18, 150
    old_x, new_x, post_w, tear_row = 30, 90, 30, 4
    s = Svg(580, 262, 'Tearing: frame 1 has a post on the left, frame 2 has it on the right; the program wrote '
                      'frame 2 while the display was halfway down, so the screen shows the top of frame 1 and the '
                      'bottom of frame 2, split at the tear line')
    arrow_defs(s)
    top = 50

    def panel(x0, title, sub, post_rows):
        s.text(x0 + w / 2, top - 22, title, 13, weight='bold')
        s.text(x0 + w / 2, top - 8, sub, 10)
        s.rect(x0, top, w, rows * cell, '#f3f4f6', INK, 1.3)
        for r in range(1, rows):
            s.line(x0, top + r * cell, x0 + w, top + r * cell, GRID, 0.8)
        for r, px in post_rows:
            s.rect(x0 + px, top + r * cell, post_w, cell, PIX, 'none')

    panel(20, 'Frame 1 (old)', 'post on the left', [(r, old_x) for r in range(rows)])
    panel(205, 'Frame 2 (new)', 'post moved right', [(r, new_x) for r in range(rows)])
    sx = 390
    panel(sx, 'What the screen shows', 'program wrote mid-scan',
          [(r, old_x if r < tear_row else new_x) for r in range(rows)])

    ty = top + tear_row * cell
    s.line(sx - 6, ty, sx + w + 6, ty, TRUE, 2.2, dash='6,4')
    s.text(sx + w / 2, top + rows * cell + 18, 'red line = the tear', 11, TRUE, 'middle', 'bold')
    # display read direction
    arrow(s, sx + w + 14, top + 4, sx + w + 14, top + rows * cell - 4)
    s.text(sx + w + 4, top + rows * cell + 34, 'display reads top → bottom', 10, INK, 'end')
    # which frame each half came from
    s.text(sx + w - 6, top + 2 * cell + 5, 'from 1', 10, INK, 'end', 'bold')
    s.text(sx + w - 6, top + 6 * cell + 5, 'from 2', 10, INK, 'end', 'bold')
    s.text(290, 250, 'The top half was read before the new frame arrived; the bottom half after.', 11)
    s.save('tearing.svg', OUT)


def scanline_triangle():
    tri = [(2, 2), (10, 2), (6, 8)]
    xl = 2 + (3 - 2) * (6 - 2) / (8 - 2)
    xr = 10 + (3 - 2) * (6 - 10) / (8 - 2)
    assert round(xl, 2) == 2.67 and round(xr, 2) == 9.33
    s = Svg(470, 362, 'Scan-line fill of the triangle (2,2), (10,2), (6,8): scan line y = 3 crosses the edges at '
                      'x = 2.67 and x = 9.33, so pixels 3 to 9 on that row are filled')
    g = PixelGrid(s, 12, 10, 30, left=45, top=15)
    g.draw()
    for x in range(3, 10):
        g.pixel(x, 3)
    X = lambda x: g.left + (x + 0.5) * g.c
    Y = lambda y: g.top + (g.rows - y - 0.5) * g.c
    s.path('M ' + ' L '.join(f'{X(x):.1f} {Y(y):.1f}' for x, y in tri) + ' Z', TRUE, 2.2)
    s.line(g.left, Y(3), g.left + g.cols * g.c, Y(3), ORANGE, 1.6, '6 4')
    for xx in (xl, xr):
        s.circle(X(xx), Y(3), 5, ORANGE)
    s.text(X(xl) - 8, Y(3) - 10, '2.67', 11, ORANGE, 'end', 'bold')
    s.text(X(xr) + 8, Y(3) - 10, '9.33', 11, ORANGE, 'start', 'bold')
    s.text(235, 354, 'Orange: scan line y = 3 and its two crossings. Blue: the span filled between them.', 11)
    s.save('scanline-triangle.svg', OUT)


def connected_fill():
    s = Svg(560, 260, '4-connected neighbours are up, down, left and right; 8-connected adds the diagonals, '
                      'which lets an 8-connected fill leak through a boundary that only touches at corners')
    titles = ('4-connected', '8-connected', 'Why 8-connected fills leak')
    for k in range(3):
        n = 3 if k < 2 else 6
        c = 34 if k < 2 else 26
        g = PixelGrid(s, n, n, c, left=30 + k * 180, top=50)
        g.draw(label_every=99)
        s.parts = [x for x in s.parts if not x.endswith('>0</text>')]
        s.text(g.left + n * c / 2, 36, titles[k], 12, weight='bold')
        if k < 2:
            g.pixel(1, 1, INK)
            nb = [(1, 0), (1, 2), (0, 1), (2, 1)] + ([(0, 0), (2, 2), (0, 2), (2, 0)] if k else [])
            for x, y in nb:
                g.pixel(x, y, PIX)
        else:
            wall = [(i, i) for i in range(6)]
            for x, y in wall:
                g.pixel(x, y, INK)
            for x in range(6):
                for y in range(6):
                    if y < x:
                        g.pixel(x, y, PIX2)
            g.pixel(1, 2, TRUE)
            g.pixel(2, 3, TRUE)
            s.text(g.left + 3 * c, g.top + 6 * c + 22, 'red: leaked through the corners', 10)
    s.text(280, 250, 'Dark: the seed or the boundary. A 4-connected fill cannot squeeze between corner-touching pixels.', 10)
    s.save('fill-4-vs-8-connected.svg', OUT)


def clip_worked_example():
    # Lesson 15 worked example 3: (0, 4) to (6, 8) against [2, 8] x [2, 6], m = 2/3.
    P0, P1 = (0, 4), (6, 8)
    m = (P1[1] - P0[1]) / (P1[0] - P0[0])
    assert m == 2 / 3
    a = (2, P0[1] + m * (2 - P0[0]))            # cut at Left, x = 2
    b = (P1[0] + (6 - P1[1]) / m, 6)            # cut at Top, y = 6
    assert a == (2, 16 / 3) and b == (3, 6), (a, b)
    s = Svg(430, 360, 'Clipping the line (0,4) to (6,8) against the window [2,8] x [2,6]: the part inside runs from '
                      '(2, 5.33) to (3, 6); the rest is cut away')
    A = Axes(s, 45, 320, 34, (0, 10), (0, 9))
    A.poly([(2, 2), (8, 2), (8, 6), (2, 6)], ACCENT, 2, fill='#ecfdf5')
    A.seg(P0, P1, '#9ca3af', 2, '6 4')
    A.seg(a, b, TRUE, 3.5)
    for p, t, code in ((P0, '(0, 4)', '0001'), (P1, '(6, 8)', '1000')):
        A.dot(p, '#9ca3af')
        A.label(p, f'{t}  code {code}', 8 if p == P1 else 4, -8 if p == P1 else 20, '#4b5563')
    for p, t in ((a, '(2, 5.33)'), (b, '(3, 6)')):
        A.dot(p, TRUE)
    A.label(a, '(2, 5.33)', 8, 18, TRUE, weight='bold')
    A.label(b, '(3, 6)', 8, 16, TRUE, weight='bold')
    A.label((5, 3.5), 'window', 0, 0, ACCENT, 'middle', 12, 'bold')
    s.text(215, 352, 'Grey dashed: the whole line. Red: the part that is kept.', 11)
    s.save('clip-worked-example.svg', OUT)


def square_sheared_scaled():
    # Worked example 4 (row vectors): x' = x + y, y' = 2y on the square A(-1,1) B(1,1) C(1,-1) D(-1,-1).
    sq = {'A': (-1, 1), 'B': (1, 1), 'C': (1, -1), 'D': (-1, -1)}
    img = {k: (x + y, 2 * y) for k, (x, y) in sq.items()}
    assert img == {'A': (0, 2), 'B': (2, 2), 'C': (0, -2), 'D': (-2, -2)}, img
    s = Svg(560, 420, 'Square A(-1,1) B(1,1) C(1,-1) D(-1,-1) and its image under x prime = x + y, y prime = 2y (worked example 4): '
                      'a shear in x combined with a scaling by 2 in y. A prime (0, 2), B prime (2, 2), C prime (0, -2), D prime (-2, -2)')
    sc, ox, oy = 90, 280, 200
    X = lambda p: ox + p[0] * sc
    Y = lambda p: oy - p[1] * sc
    for v in (-3, -2, -1, 1, 2, 3):
        s.line(X((v, 0)), 20, X((v, 0)), 380, '#eef2f6', 1)
        s.line(100, Y((0, v)), 460, Y((0, v)), '#eef2f6', 1)
    s.line(100, oy, 460, oy, INK, 1)
    s.line(ox, 20, ox, 380, INK, 1)
    order = 'ABCD'
    poly = lambda d: 'M ' + ' L '.join(f'{X(d[k]):.1f} {Y(d[k]):.1f}' for k in order) + ' Z'
    s.path(poly(sq), INK, 2, fill='#e5e7eb')
    s.path(poly(img), PIX, 2.5, fill='#dbeafe')
    for k in order:
        s.circle(X(img[k]), Y(img[k]), 4, PIX)
        x, y = img[k]
        dy = -10 if y >= 0 else (20 if k == 'D' else -12)   # C' sits on the caption line; label it from above
        s.text(X(img[k]) + (14 if x >= 0 else -14), Y(img[k]) + dy,
               f"{k}' ({x:g}, {y:g})", 11, PIX, 'start' if x >= 0 else 'end', 'bold')
    s.text(280, 408, "Grey: the square. Blue: after x' = x + y, y' = 2y — sheared in x and stretched in y.", 11)
    s.save('square-sheared-scaled.svg', OUT)


def basic_transforms():
    house = [(0, 0), (2, 0), (2, 1.5), (1, 2.5), (0, 1.5)]
    T = {
        'Translate by (2, 1)': lambda x, y: (x + 2, y + 1),
        'Scale by (1.5, 0.5)': lambda x, y: (1.5 * x, 0.5 * y),
        'Rotate 45° about origin': lambda x, y: (x * math.cos(math.pi / 4) - y * math.sin(math.pi / 4),
                                                 x * math.sin(math.pi / 4) + y * math.cos(math.pi / 4)),
        'Shear in x by 0.5': lambda x, y: (x + 0.5 * y, y),
        'Reflect in the y-axis': lambda x, y: (-x, y),
    }
    # the roof peak and one wall top under each panel, as the lesson's basic-transforms panel reads
    assert T['Translate by (2, 1)'](1, 2.5) == (3, 3.5)
    assert T['Scale by (1.5, 0.5)'](2, 1.5) == (3.0, 0.75)
    assert T['Shear in x by 0.5'](1, 2.5) == (2.25, 2.5)
    assert T['Reflect in the y-axis'](1, 2.5) == (-1, 2.5)
    r45 = T['Rotate 45° about origin'](2, 0)
    assert abs(r45[0] - math.sqrt(2)) < 1e-9 and abs(r45[1] - math.sqrt(2)) < 1e-9
    s = Svg(620, 470, 'Five basic transforms of a small house shape: translate, scale, rotate, shear and reflect; '
                      'grey is the original, blue is the result')
    for k, (name, f) in enumerate(T.items()):
        cx, cy = 20 + (k % 3) * 200, 220 + (k // 3) * 225
        A = Axes(s, cx + 10, cy, 30, (-3, 3), (-1, 4), ticks=False)
        A.seg((-3, 0), (3, 0), '#9ca3af', 1)
        A.seg((0, -1), (0, 4), '#9ca3af', 1)
        A.poly(house, INK, 1.6, fill='#e5e7eb')
        A.poly([f(x, y) for x, y in house], PIX, 2.2, fill='rgba(59,130,246,0.25)')
        s.text(cx + 100, cy - 165, name, 12, weight='bold')
    s.save('basic-transforms.svg', OUT)


def bspline_basis(i, k, t, knots):
    if k == 1:
        return 1.0 if knots[i] <= t < knots[i + 1] or (t == knots[-1] and knots[i] < t <= knots[i + 1]) else 0.0
    a = knots[i + k - 1] - knots[i]
    b = knots[i + k] - knots[i + 1]
    left = (t - knots[i]) / a * bspline_basis(i, k - 1, t, knots) if a else 0
    right = (knots[i + k] - t) / b * bspline_basis(i + 1, k - 1, t, knots) if b else 0
    return left + right


def bspline_curve(P, k=4, n=200):
    m = len(P)
    knots = [0] * k + list(range(1, m - k + 1)) + [m - k + 1] * k
    tmax = knots[-1]
    out = []
    for i in range(n + 1):
        t = tmax * i / n
        w = [bspline_basis(j, k, t, knots) for j in range(m)]
        out.append((sum(w[j] * P[j][0] for j in range(m)), sum(w[j] * P[j][1] for j in range(m))))
    return out


def bezier_curve(P, n=200):
    deg = len(P) - 1
    out = []
    for i in range(n + 1):
        t = i / n
        w = [math.comb(deg, j) * t ** j * (1 - t) ** (deg - j) for j in range(deg + 1)]
        out.append((sum(w[j] * P[j][0] for j in range(deg + 1)), sum(w[j] * P[j][1] for j in range(deg + 1))))
    return out


def local_vs_global_control():
    P = [(0, 0), (1, 2), (2.5, 2.5), (4, 0.5), (5.5, 2.5), (7, 3), (8, 0.5)]
    Q = list(P)
    Q[5] = (7, 5)                                   # move one control point up
    bz, bz2 = bezier_curve(P), bezier_curve(Q)
    bs, bs2 = bspline_curve(P), bspline_curve(Q)
    # local control: the first part of the B-spline does not move at all
    assert all(abs(a[0] - b[0]) + abs(a[1] - b[1]) < 1e-9 for a, b in zip(bs[:90], bs2[:90]))
    assert any(abs(a[1] - b[1]) > 1e-3 for a, b in zip(bz[10:40], bz2[10:40]))
    s = Svg(600, 300, 'Moving one control point (P5) changes the whole Bezier curve but only the nearby part of the '
                      'cubic B-spline; grey is before the move, coloured is after')
    for k, (title, a, b) in enumerate((('Bézier: the whole curve moves', bz, bz2),
                                       ('Cubic B-spline: only the end moves', bs, bs2))):
        A = Axes(s, 25 + k * 300, 250, 32, (0, 8), (0, 5), ticks=False)
        A.poly(Q, '#9ca3af', 1, close=False, dash='4 3')
        A.poly(a, '#9ca3af', 2, close=False)
        A.poly(b, TRUE if k == 0 else PIX, 2.5, close=False)
        for i, p in enumerate(Q):
            A.dot(p, ORANGE if i == 5 else INK, 4)
        A.seg(P[5], Q[5], ORANGE, 1.5, '3 3')
        A.label(Q[5], 'P5 moved up', -10, 4, ORANGE, 'end', 10, 'bold')
        s.text(A.X(4), 30, title, 12, weight='bold')
    s.text(300, 290, 'Grey: the curve before P5 moved. The B-spline’s first half doesn’t change at all: local control.', 10)
    s.save('bezier-vs-bspline-local-control.svg', OUT)


def chaikin_rounds():
    def step(poly):
        out = []
        n = len(poly)
        for i in range(n):
            a, b = poly[i], poly[(i + 1) % n]
            out += [(0.75 * a[0] + 0.25 * b[0], 0.75 * a[1] + 0.25 * b[1]),
                    (0.25 * a[0] + 0.75 * b[0], 0.25 * a[1] + 0.75 * b[1])]
        return out
    sq = [(0, 0), (4, 0), (4, 4), (0, 4)]
    r1 = step(sq)
    assert r1 == [(1, 0), (3, 0), (4, 1), (4, 3), (3, 4), (1, 4), (0, 3), (0, 1)]
    rounds = [sq, r1, step(r1), step(step(r1))]
    s = Svg(600, 200, 'Chaikin corner cutting on the square (0,0) to (4,4): 4 points become 8, then 16, then 32, '
                      'and the shape rounds off towards a smooth curve')
    for k, poly in enumerate(rounds):
        A = Axes(s, 25 + k * 145, 160, 28, (0, 4), (0, 4), ticks=False)
        if k:
            A.poly(rounds[k - 1], '#9ca3af', 1, dash='3 3')
        A.poly(poly, PIX, 2.2)
        for p in poly:
            A.dot(p, PIX, 2.8)
        s.text(A.X(2), 25, f'round {k}: {len(poly)} points', 11, weight='bold')
    s.text(300, 192, 'Each round replaces every edge with points ¼ and ¾ of the way along it.', 11)
    s.save('chaikin-rounds.svg', OUT)


def point_segment_distance():
    A_, B_ = (1, 1), (9, 5)
    cases = [((3, 7), (5, 3)), ((12, 2), (9, 5)), ((0, 0), (1, 1))]
    for p, c in cases:
        ab = (B_[0] - A_[0], B_[1] - A_[1])
        t = ((p[0] - A_[0]) * ab[0] + (p[1] - A_[1]) * ab[1]) / (ab[0] ** 2 + ab[1] ** 2)
        t = max(0, min(1, t))
        assert (A_[0] + t * ab[0], A_[1] + t * ab[1]) == c
    s = Svg(500, 330, 'Distance from a point to the segment A(1,1) to B(9,5): (3,7) is nearest to the middle point '
                      '(5,3); (12,2) is beyond B so its nearest point is B; (0,0) is before A so its nearest point is A')
    A = Axes(s, 40, 290, 30, (-1, 13), (-1, 8))
    A.seg((-1, 0), (13, 6), '#d1d5db', 1, '5 4')
    A.seg(A_, B_, INK, 3)
    A.label(A_, 'A', -10, 16, weight='bold', anchor='end', size=13)
    A.label(B_, 'B', 6, -8, weight='bold', size=13)
    names = ('middle: t = 0.5', 'clamped to B (t = 1.15 → 1)', 'clamped to A (t = −0.15 → 0)')
    for (p, c), name, col in zip(cases, names, (PIX, TRUE, ORANGE)):
        A.seg(p, c, col, 1.8, '4 3')
        A.dot(p, col, 5)
        A.dot(c, col, 3.5)
        dx, dy, anc = {(3, 7): (8, -6, 'start'), (12, 2): (0, 22, 'end'), (0, 0): (10, 4, 'start')}[p]
        A.label(p, f'{p} {name}', dx, dy, col, anc, 10, 'bold')
    s.text(250, 322, 'Grey dashed: the infinite line. Without the clamp you’d measure to it, which is wrong for a segment.', 10)
    s.save('point-segment-distance.svg', OUT)


def zbuffer_picture():
    s = Svg(560, 270, 'Depth buffer: a red square at depth 0.3 and a blue square at depth 0.7 overlap; with larger z '
                      'meaning nearer, every pixel in the overlap keeps blue, whichever square is drawn first')
    cols, rows = 10, 7
    red = {(x, y) for x in range(1, 6) for y in range(1, 6)}
    blue = {(x, y) for x in range(4, 9) for y in range(0, 4)}
    for k, (title, order) in enumerate((('Draw red, then blue', ('r', 'b')), ('Draw blue, then red', ('b', 'r')))):
        g = PixelGrid(s, cols, rows, 22, left=30 + k * 280, top=40)
        g.draw(label_every=99)
        s.parts = [x for x in s.parts if not x.endswith('>0</text>')]
        depth, colour = {}, {}
        for name in order:
            cells, z, col = (red, 0.3, TRUE) if name == 'r' else (blue, 0.7, PIX)
            for c in cells:
                if z > depth.get(c, 0):
                    depth[c], colour[c] = z, col
        for (x, y), col in colour.items():
            g.pixel(x, y, col)
        s.text(g.left + cols * 11, 30, title, 12, weight='bold')
    s.text(280, 232, 'Red z = 0.3, blue z = 0.7 (larger = nearer). The overlap is blue in both: order doesn’t matter.', 11)
    s.text(280, 252, 'Each pixel keeps the nearest depth seen so far, compared one pixel at a time.', 11)
    s.save('zbuffer-two-squares.svg', OUT)


def backface_picture():
    s = Svg(440, 400, 'Top view of a cube with outward normals; the viewer looks along V into the scene; faces with '
                      'V dot N greater than 0 face away and are culled')
    arrow_defs(s)
    cx, cy, h = 220, 175, 70
    V = (0, -1)                                       # viewer below, looking up the page (into the scene)
    faces = [('front', (cx - h, cy + h), (cx + h, cy + h), (0, 1)), ('back', (cx - h, cy - h), (cx + h, cy - h), (0, -1)),
             ('left', (cx - h, cy - h), (cx - h, cy + h), (-1, 0)), ('right', (cx + h, cy - h), (cx + h, cy + h), (1, 0))]
    for name, a, b, n in faces:
        vn = V[0] * n[0] + V[1] * n[1]
        culled = vn > 0
        col = '#9ca3af' if culled else PIX
        s.line(a[0], a[1], b[0], b[1], col, 4, '6 5' if culled else None)
        mx, my = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
        arrow(s, mx, my, mx + n[0] * 45, my + n[1] * 45, col, 1.8)
        lbl = {'front': 'V·N = −1 < 0: drawn', 'back': 'V·N = 1 > 0: culled', 'left': 'V·N = 0: edge-on',
               'right': 'V·N = 0: edge-on'}[name]
        tx, ty = mx + n[0] * 60, my + n[1] * 60 + (4 if n[1] == 0 else (14 if n[1] > 0 else -6))
        s.text(tx, ty, lbl, 11, col, 'middle' if n[0] == 0 else ('start' if n[0] > 0 else 'end'), 'bold')
    arrow(s, cx, 392, cx, 352, INK, 2)
    s.text(cx + 8, 384, 'viewer, looking along V', 11, INK, 'start', 'bold')
    s.text(220, 18, 'Top view of a cube. Arrows are outward normals N.', 11)
    s.save('backface-culling.svg', OUT)


def bresenham_two_distances_steep():
    s = Svg(470, 340, 'For a steep line, at row y_k + 1 the true line sits at x between the left pixel x_k and the '
                      'right pixel x_k + 1; d_left is the gap back to x_k and d_right the gap on to x_k + 1')
    arrow_defs(s)
    c, ox, oy = 150, 110, 250
    X = lambda x: ox + x * c
    Y = lambda y: oy - y * c
    for x, y in ((0, 0), (0, 1), (1, 1)):
        s.rect(X(x) - 18, Y(y) - 18, 36, 36, PIX if (x, y) == (0, 0) else '#ffffff', INK, 1.4)
    xt = 0.4
    s.line(X(-0.06), Y(-0.15), X(0.44), Y(1.1), TRUE, 2.2)
    s.circle(X(xt), Y(1), 5, TRUE)
    yy = Y(1) - 34
    s.line(X(0), yy, X(1), yy, INK, 1)
    for (a, b, lab) in ((0, xt, 'd_left = x − x_k'), (xt, 1, 'd_right = (x_k + 1) − x')):
        arrow(s, X((a + b) / 2), yy, X(a) + 3, yy)
        arrow(s, X((a + b) / 2), yy, X(b) - 3, yy)
        s.text(X(xt) - 6 if a == 0 else X(xt) + 6, yy - 12, lab, 12, INK, 'end' if a == 0 else 'start')
    s.text(X(0), oy + 42, 'x_k', 13, weight='bold')
    s.text(X(1), oy + 42, 'x_k + 1', 13, weight='bold')
    s.text(ox - 40, Y(0) + 4, 'y_k', 13, anchor='end', weight='bold')
    s.text(ox - 40, Y(1) + 4, 'y_k + 1', 13, anchor='end', weight='bold')
    s.text(X(xt) + 10, Y(1) + 26, 'x', 13, TRUE, 'start', 'bold')
    s.text(X(0) + 26, Y(0) + 4, 'plotted', 11, PIX, 'start', 'bold')
    s.text(X(0) - 26, Y(1) + 34, 'left?', 11)
    s.text(X(1), Y(1) + 34, 'right?', 11)
    s.text(235, 332, 'Steep line: step y by 1, and choose left (x stays) or right (x + 1) by which is nearer.', 11)
    s.save('bresenham-two-distances-steep.svg', OUT)


# ---------- line drawing parts 1–5: one picture per step the lessons take ----------

from fractions import Fraction  # noqa: E402

GREY = '#9aa5b1'


def half_up(v):
    """Round to the nearest whole number, halves going up: the lessons' floor(v + 0.5)."""
    return math.floor(v + Fraction(1, 2)) if isinstance(v, Fraction) else math.floor(v + 0.5)


def dda_points(x1, y1, x2, y2, steps=None, yinc=None):
    """DDA exactly as part 1 states it, in exact fractions. steps and yinc can be forced
    to show what goes wrong (stepping the short axis, a y increment kept to 2 decimals)."""
    dx, dy = x2 - x1, y2 - y1
    steps = steps or max(abs(dx), abs(dy))
    xinc = Fraction(dx, steps)
    yinc = Fraction(dy, steps) if yinc is None else yinc
    x, y = Fraction(x1), Fraction(y1)
    pts, exact = [(half_up(x), half_up(y))], [(x, y)]
    for _ in range(steps):
        x, y = x + xinc, y + yinc
        pts.append((half_up(x), half_up(y)))
        exact.append((x, y))
    return pts, exact


def bresenham_trace(x0, y0, x1, y1):
    """Bresenham with the decision parameter p_k recorded at each step (the p used to pick the next pixel)."""
    dx, dy = abs(x1 - x0), abs(y1 - y0)
    sx, sy = (1 if x1 >= x0 else -1), (1 if y1 >= y0 else -1)
    x, y = x0, y0
    pts, ps, moved = [(x, y)], [], []
    if dx >= dy:
        p = 2 * dy - dx
        for _ in range(dx):
            ps.append(p)
            x += sx
            if p >= 0:
                y += sy
                p += 2 * dy - 2 * dx
                moved.append(True)
            else:
                p += 2 * dy
                moved.append(False)
            pts.append((x, y))
    else:
        p = 2 * dx - dy
        for _ in range(dy):
            ps.append(p)
            y += sy
            if p >= 0:
                x += sx
                p += 2 * dx - 2 * dy
                moved.append(True)
            else:
                p += 2 * dx
                moved.append(False)
            pts.append((x, y))
    return pts, ps, moved


def outline(g, x, y, color=ORANGE):
    g.s.rect(g.left + x * g.c + 1, g.top + (g.rows - 1 - y) * g.c + 1, g.c - 2, g.c - 2, 'none', color, 2.5)


def line_dx_dy():
    s = Svg(470, 330, 'The line from (x1, y1) = (1, 1) to (x2, y2) = (8, 5): delta x = 7 across and delta y = 4 up, '
                      'so the slope m = 4/7')
    A = Axes(s, 50, 285, 42, (0, 9), (0, 6))
    A.seg((1, 1), (8, 1), ORANGE, 2, '6 4')
    A.seg((8, 1), (8, 5), ACCENT, 2, '6 4')
    A.seg((1, 1), (8, 5), TRUE, 2.5)
    A.dot((1, 1), INK)
    A.dot((8, 5), INK)
    A.label((1, 1), '(x1, y1) = (1, 1)', -6, -12, anchor='start', weight='bold')
    A.label((8, 5), '(x2, y2) = (8, 5)', -10, -12, anchor='end', weight='bold')
    A.label((4.5, 1), 'Δx = x2 − x1 = 7', 0, 22, ORANGE, 'middle', 12, 'bold')
    A.label((8, 2.4), 'Δy = y2 − y1 = 4', -8, 4, ACCENT, 'end', 12, 'bold')
    s.text(235, 322, 'm = Δy / Δx = 4 / 7 ≈ 0.57: y climbs 0.57 for every 1 step in x.', 12)
    s.save('line-dx-dy-1-1-to-8-5.svg', OUT)


def line_slope_types():
    s = Svg(660, 300, 'Three kinds of slope: gentle (delta x 6 is bigger than delta y 3, m = 0.5), steep (delta y 6 is '
                      'bigger than delta x 3, m = 2) and diagonal (delta x = delta y = 5, m = 1)')
    cases = (((1, 1), (7, 4), 'Gentle: Δx > Δy, m < 1', 'Δx = 6', 'Δy = 3', 'm = 3/6 = 0.5'),
             ((2, 1), (5, 7), 'Steep: Δy > Δx, m > 1', 'Δx = 3', 'Δy = 6', 'm = 6/3 = 2'),
             ((1, 1), (6, 6), 'Diagonal: Δx = Δy, m = 1', 'Δx = 5', 'Δy = 5', 'm = 5/5 = 1'))
    for k, (a, b, title, lx, ly, lm) in enumerate(cases):
        A = Axes(s, 30 + k * 215, 235, 24, (0, 7), (0, 7), ticks=False)
        A.seg(a, (b[0], a[1]), ORANGE, 2, '5 3')
        A.seg((b[0], a[1]), b, ACCENT, 2, '5 3')
        A.seg(a, b, TRUE, 2.5)
        A.dot(a, INK, 4)
        A.dot(b, INK, 4)
        A.label(((a[0] + b[0]) / 2, a[1]), lx, 0, 17, ORANGE, 'middle', 11, 'bold')
        A.label((b[0], (a[1] + b[1]) / 2), ly, 6, 4, ACCENT, 'start', 11, 'bold')
        s.text(A.X(3.5), 30, title, 12, weight='bold')
        s.text(A.X(3.5), 262, lm, 12)
    s.text(330, 290, 'The bigger of Δx and Δy decides how the line is drawn.', 12)
    s.save('line-slope-types.svg', OUT)


def dda_steps_short_vs_long():
    short, short_exact = dda_points(1, 1, 8, 5, steps=4)
    full, full_exact = dda_points(1, 1, 8, 5)
    assert short == [(1, 1), (3, 2), (5, 3), (6, 4), (8, 5)]
    assert full == [(1, 1), (2, 2), (3, 2), (4, 3), (5, 3), (6, 4), (7, 4), (8, 5)]
    assert [float(x) for x, _ in short_exact] == [1, 2.75, 4.5, 6.25, 8]
    assert [round(float(y), 2) for _, y in full_exact] == [1, 1.57, 2.14, 2.71, 3.29, 3.86, 4.43, 5]
    s = Svg(620, 330, 'The line (1,1) to (8,5) drawn with steps = delta y = 4: each step moves x by 7/4 = 1.75 and '
                      'y by 1, so columns 2, 4 and 7 are empty. With steps = delta x = 7: each step moves x by 1 and '
                      'y by 4/7, about 0.57, so every column gets a pixel')
    panels = ((short, short_exact, 'steps = Δy = 4: 5 pixels, gaps', ORANGE,
               'each step: x + 7/4 = 1.75, y + 4/4 = 1', 'x lands on 1, 2.75, 4.5, 6.25, 8'),
              (full, full_exact, 'steps = Δx = 7: 8 pixels, solid', PIX,
               'each step: x + 7/7 = 1, y + 4/7 ≈ 0.57', 'x lands on 1, 2, 3, 4, 5, 6, 7, 8'))
    for k, (pts, exact, title, col, moves, lands) in enumerate(panels):
        g = PixelGrid(s, 10, 7, 26, left=35 + k * 305, top=30)
        g.draw()
        for x, y in pts:
            g.pixel(x, y, col)
        g.true_line(1, 1, 8, 5)
        for x, y in exact:      # where each step lands, before rounding
            s.circle(g.px(float(x)), g.py(float(y)), 3.5, TRUE)
        if k == 0:
            for x in (2, 4, 7):
                s.text(g.px(x), g.top - 6, 'gap', 10, TRUE, weight='bold')
        cx = g.left + 130
        s.text(cx, 250, title, 12, weight='bold')
        s.text(cx, 268, moves, 11)
        s.text(cx, 284, lands, 11)
    s.text(310, 315, 'Red dots: where each step lands, before rounding. Step by the bigger change, so none is skipped.', 11)
    s.save('dda-steps-short-vs-long.svg', OUT)


def dda_running_example():
    pts, exact = dda_points(1, 1, 8, 5)
    ys = [f'{float(y):.2f}'.rstrip('0').rstrip('.') for _, y in exact]
    assert ys == ['1', '1.57', '2.14', '2.71', '3.29', '3.86', '4.43', '5']
    assert [y for _, y in pts] == [1, 2, 2, 3, 3, 4, 4, 5]
    s = Svg(500, 380, 'DDA from (1,1) to (8,5): the exact y values 1, 1.57, 2.14, 2.71, 3.29, 3.86, 4.43 and 5 are '
                      'rounded to rows 1, 2, 2, 3, 3, 4, 4, 5')
    g = PixelGrid(s, 10, 7, 38, left=75, top=15)
    g.draw()
    for x, y in pts:
        g.pixel(x, y)
    g.true_line(1, 1, 8, 5)
    yy = g.top + g.rows * g.c
    s.text(g.left - 8, yy + 15, 'x', 11, INK, 'end', 'bold')
    s.text(g.left - 8, yy + 36, 'exact y', 11, TRUE, 'end', 'bold')
    s.text(g.left - 8, yy + 54, 'rounded', 11, PIX, 'end', 'bold')
    for ((x, y), lab), (_, r) in zip(zip(exact, ys), pts):
        cy = g.top + (g.rows - float(y) - 0.5) * g.c
        s.circle(g.px(float(x)), cy, 4, TRUE)
        s.text(g.px(float(x)), yy + 36, lab, 10, TRUE, weight='bold')
        s.text(g.px(float(x)), yy + 54, str(r), 11, PIX, weight='bold')
    s.text(250, 372, 'Red dots: the exact y at each step. Blue: that y rounded, the pixel DDA lights.', 11)
    s.save('dda-1-1-to-8-5.svg', OUT)


def dda_equal_rises():
    """Every step of 1 across lifts the line by the same m = 4/7, so y can be built by adding."""
    m = Fraction(4, 7)
    ys = [1 + m * i for i in range(8)]
    assert ys[-1] == 5 and all(b - a == m for a, b in zip(ys, ys[1:]))
    s = Svg(560, 380, 'The line from (1,1) to (8,5) as a staircase: every step of 1 across lifts the line by the '
                      'same amount, m = 4/7, about 0.57, seven times')
    a = Axes(s, 60, 320, 52, (0, 9), (0, 5))
    a.seg((1, 1), (8, 5), TRUE, 2.2)
    for i in range(7):
        x, y0, y1 = 1 + i, float(ys[i]), float(ys[i + 1])
        a.seg((x, y0), (x + 1, y0), GREY, 1.6, '4,3')
        a.seg((x + 1, y0), (x + 1, y1), ACCENT, 3)
        a.label((x + 1, (y0 + y1) / 2), '+0.57', 5, 4, ACCENT, 'start', 10, 'bold')
    for x, y in zip(range(1, 9), ys):
        a.dot((x, float(y)), TRUE, 4)
    a.label((1, 1), '1 across', 32, 16, GREY, 'middle', 10, 'bold')
    s.text(60, 26, 'Each grey step is 1 across. Each green step is the rise: 4/7 ≈ 0.57, the same every time.', 11,
           INK, 'start')
    s.text(280, 362, 'A straight line never changes steepness, so every rise is the same m.', 11)
    s.save('dda-equal-rises.svg', OUT)


def dda_multiply_vs_add():
    """The straight way multiplies from the start every time; DDA adds m to the last y. Same answers."""
    m = Fraction(4, 7)
    mult = [m * (x - 1) + 1 for x in range(1, 6)]
    add = [Fraction(1)]
    for _ in range(4):
        add.append(add[-1] + m)
    assert mult == add
    vals = [f'{float(v):.2f}' for v in add]
    assert vals == ['1.00', '1.57', '2.14', '2.71', '3.29']
    s = Svg(620, 330, 'Two ways to get y on the line from (1,1) to (8,5) with m = 4/7. Multiply: y = m times '
                      '(x minus 1) plus 1, worked out from the start for each x. Add: start at 1 and add m each '
                      'step. Both give 1, 1.57, 2.14, 2.71, 3.29')
    arrow_defs(s)
    bw, bh, gap, x0 = 96, 50, 18, 40
    xs = [x0 + i * (bw + gap) for i in range(5)]
    # row 1: multiply
    s.text(20, 40, 'Multiply (the straight way): each y worked out from the start', 13, INK, 'start', 'bold')
    for i, X in enumerate(xs):
        s.rect(X, 55, bw, bh, '#fef3c7', INK, 1.2)
        s.text(X + bw / 2, 75, 'start' if i == 0 else f'm × {i} + 1', 11)
        s.text(X + bw / 2, 95, 'y = 1' if i == 0 else f'y = {vals[i]}', 12, INK, 'middle', 'bold')
        s.text(X + bw / 2, 122, f'x = {i + 1}', 10, GREY)
    s.text(20, 145, 'one multiplication per pixel', 10, TRUE, 'start', 'bold')
    # row 2: add
    s.text(20, 190, 'Add (DDA): each y is the last y plus m', 13, INK, 'start', 'bold')
    for i, X in enumerate(xs):
        s.rect(X, 205, bw, bh, '#dbeafe', INK, 1.2)
        s.text(X + bw / 2, 225, 'start' if i == 0 else f"{vals[i - 1].replace('1.00', '1')} + 0.57", 11)
        s.text(X + bw / 2, 245, f'y = {vals[i]}' if i else 'y = 1', 12, INK, 'middle', 'bold')
        s.text(X + bw / 2, 272, f'x = {i + 1}', 10, GREY)
        if i:
            arrow(s, xs[i - 1] + bw + 1, 230, X - 1, 230, ACCENT, 1.6)
    s.text(20, 295, 'one addition per pixel', 10, ACCENT, 'start', 'bold')
    s.text(310, 320, 'Same y values both ways (m = 4/7 ≈ 0.57, kept exact, shown to 2 decimals). Adding is cheaper.', 11)
    s.save('dda-multiply-vs-add.svg', OUT)


def dda_drift_chart():
    per_step = Fraction(4, 7) - Fraction(57, 100)
    assert per_step * 7 == Fraction(1, 100) and per_step * 350 == Fraction(1, 2) and per_step * 700 == 1
    assert round(float(per_step * 1920), 2) == 2.74 and float(per_step * 3836) == 5.48
    s = Svg(600, 360, 'How far DDA drifts when the y increment 4/7 is kept as 0.57: the error grows by about 0.0014 '
                      'pixel per step, reaching half a pixel after 350 steps, 2.74 pixels across an HD screen and '
                      '5.48 pixels across a 4K screen')
    ox, oy, W, H = 50, 300, 510, 240
    X = lambda n: ox + n / 4000 * W
    Y = lambda e: oy - e / 6 * H
    for e in range(7):
        s.line(ox, Y(e), ox + W, Y(e), '#eef2f6', 1)
        s.text(ox - 8, Y(e) + 4, str(e), 10, anchor='end')
    for n in range(0, 4001, 1000):
        s.line(X(n), oy, X(n), oy - H, '#eef2f6', 1)
        s.text(X(n), oy + 16, str(n), 10)
    s.line(ox, oy, ox + W, oy, INK, 1.2)
    s.line(ox, oy, ox, oy - H, INK, 1.2)
    s.text(ox + W / 2, oy + 34, 'number of steps (pixels along the line)', 11)
    s.text(ox - 8, oy - H - 12, 'error (pixels)', 11, anchor='start', weight='bold')
    s.line(ox, Y(0.5), ox + W, Y(0.5), ORANGE, 1.5, '6 4')
    s.text(ox + W - 4, Y(0.5) - 6, 'half a pixel: from here the error alone pushes pixels into the wrong row',
           10, ORANGE, 'end', 'bold')
    s.line(X(0), Y(0), X(4000), Y(float(per_step * 4000)), TRUE, 2.2)
    for n, lab in ((7, 'our line: 7 steps, 0.01'), (1920, 'HD width: 2.74'), (3836, '4K width: 5.48')):
        e = float(per_step * n)
        s.circle(X(n), Y(e), 4.5, INK)
        if n == 7:
            s.line(X(n), Y(e), X(n) + 30, Y(1.3), INK, 1)
            s.text(X(n) + 33, Y(1.3) - 4, lab, 11, INK, 'start', 'bold')
        else:
            s.text(X(n) + (8 if n < 3000 else -8), Y(e) - 8, lab, 11, INK, 'start' if n < 3000 else 'end', 'bold')
    s.text(300, 20, 'Each step adds 4/7 − 0.57 ≈ 0.0014 pixel of error, and none of it ever goes away.', 12)
    s.save('dda-drift-chart.svg', OUT)


def dda_two_lines_gap():
    """The true line (slope 4/7) and DDA's line (slope 0.57) together. From far out they look like one line;
    zoomed in at 7, 1920 and 3836 steps the gap between them is the error: 0.01, 2.74 and 5.48 pixels."""
    true = lambda n: Fraction(4, 7) * n
    dda = lambda n: Fraction(57, 100) * n
    gaps = {7: '0.01', 1920: '2.74', 3836: '5.48'}
    for n, g in gaps.items():
        assert f'{float(true(n) - dda(n)):.2f}' == g
    assert true(3836) == 2192 and float(dda(3836)) == 2186.52
    s = Svg(640, 560, 'The true line with slope 4/7 and the DDA line with slope 0.57 drawn together. Across the '
                      'whole 4K width they look like one line. Zoomed in, the gap between them is the error: '
                      '0.01 pixel after 7 steps, 2.74 pixels at HD width (1,920 steps) and 5.48 pixels at 4K '
                      'width (3,836 steps)')
    # top: the whole line, both drawn
    ox, oy, W, H = 70, 215, 530, 160
    X = lambda n: ox + n / 4000 * W
    Y = lambda y: oy - y / 2400 * H
    for v in range(0, 2401, 800):
        s.line(ox, Y(v), ox + W, Y(v), '#eef2f6', 1)
        s.text(ox - 8, Y(v) + 4, str(v), 10, anchor='end')
    for n in range(0, 4001, 1000):
        s.line(X(n), oy, X(n), oy - H, '#eef2f6', 1)
        s.text(X(n), oy + 16, str(n), 10)
    s.line(ox, oy, ox + W, oy, INK, 1.2)
    s.line(ox, oy, ox, oy - H, INK, 1.2)
    s.text(ox + W / 2, oy + 32, 'steps along the line (x)', 11)
    s.text(ox - 8, oy - H - 12, 'y (pixels)', 11, anchor='start', weight='bold')
    s.line(X(0), Y(0), X(4000), Y(float(true(4000))), TRUE, 5)
    s.line(X(0), Y(0), X(4000), Y(float(dda(4000))), ORANGE, 2)
    s.text(X(2300), Y(600), 'From this far out the two lines look like one.', 11, INK, 'start', 'bold')
    s.text(320, 22, 'The true line and the DDA line, drawn together', 13, INK, 'middle', 'bold')
    # bottom: three zooms, 1 grid square = 1 pixel
    cell, cols, rows, top = 13, 10, 13, 300
    for k, (n, title) in enumerate(((7, 'our line: 7 steps'), (1920, 'HD width: 1,920 steps'),
                                    (3836, '4K width: 3,836 steps'))):
        px0 = 40 + k * 205
        lo_x = n - cols
        lo_y = (dda(max(lo_x, 0)) + true(n)) / 2 - Fraction(rows, 2)
        ZX = lambda x: px0 + float(x - lo_x) * cell
        ZY = lambda y: top + rows * cell - float(y - lo_y) * cell
        s.rect(px0, top, cols * cell, rows * cell, '#ffffff', INK, 1)
        for i in range(1, cols):
            s.line(px0 + i * cell, top, px0 + i * cell, top + rows * cell, '#eef2f6', 1)
        for j in range(1, rows):
            s.line(px0, top + j * cell, px0 + cols * cell, top + j * cell, '#eef2f6', 1)
        a = max(lo_x, 0)
        for f, col in ((true, TRUE), (dda, ORANGE)):
            assert lo_y <= f(a) and f(n) <= lo_y + rows
            s.line(ZX(a), ZY(f(a)), ZX(n), ZY(f(n)), col, 2.2)
        # the gap, as a bracket at the end
        bx = ZX(n) + 8
        s.line(bx, ZY(true(n)), bx, ZY(dda(n)), INK, 1.4)
        s.line(bx - 4, ZY(true(n)), bx + 4, ZY(true(n)), INK, 1.4)
        s.line(bx - 4, ZY(dda(n)), bx + 4, ZY(dda(n)), INK, 1.4)
        s.text(px0 + cols * cell / 2, top - 10, title, 11, INK, 'middle', 'bold')
        s.text(px0 + cols * cell / 2, top + rows * cell + 20, f'gap = {gaps[n]} pixel' + ('s' if n > 7 else ''),
               12, INK, 'middle', 'bold')
        s.text(px0 + cols * cell / 2, top + rows * cell + 36,
               'too small to see' if n == 7 else ('about 3 rows off' if n < 3000 else 'about 5 rows off'), 10, GREY)
        # leader from the main chart down to the zoom
        s.circle(X(n), Y(float(true(n))), 3.5, INK)
        s.line(X(n), Y(float(true(n))) + 4, px0 + cols * cell / 2, top - 24, GREY, 0.8, '3 3')
    s.text(105, 535, 'Zoomed in (1 square = 1 pixel):', 11, INK, 'start', 'bold')
    s.rect(300, 525, 22, 4, TRUE)
    s.text(328, 531, 'true line (4/7)', 11, anchor='start')
    s.rect(440, 525, 22, 4, ORANGE)
    s.text(468, 531, 'DDA line (0.57)', 11, anchor='start')
    s.text(320, 553, 'The gap between the two lines is the error. It grows the longer the line gets.', 11)
    s.save('dda-two-lines-gap.svg', OUT)


def dda_drift_4k_end():
    x1, y1, x2, y2 = 1, 1, 3837, 2193            # the 4/7 line, 548 times longer
    assert (x2 - x1, y2 - y1) == (7 * 548, 4 * 548)
    good = bresenham(x1, y1, x2, y2)
    drift, _ = dda_points(x1, y1, x2, y2, yinc=Fraction(57, 100))
    assert good[-1] == (3837, 2193) and drift[-1] == (3837, 2188)
    cols0, rows0, ncol, nrow = 3826, 2185, 12, 10
    s = Svg(560, 400, 'The last 12 columns of the line (1,1) to (3837,2193): Bresenham ends exactly on (3837, 2193); '
                      'DDA with the increment kept as 0.57 ends 5 rows lower, at (3837, 2188)')
    g = PixelGrid(s, ncol, nrow, 30, left=70, top=30)
    for i in range(ncol + 1):
        s.line(g.left + i * g.c, g.top, g.left + i * g.c, g.top + nrow * g.c, GRID, 1)
    for j in range(nrow + 1):
        s.line(g.left, g.top + j * g.c, g.left + ncol * g.c, g.top + j * g.c, GRID, 1)
    for x in (0, 5, 11):
        s.text(g.px(x), g.top + nrow * g.c + 16, str(cols0 + x), 10)
    for y in (0, 3, 8, 9):
        s.text(g.left - 8, g.py(y) + 4, str(rows0 + y), 10, anchor='end')
    for pts, col in ((good, PIX), (drift, ORANGE)):
        for x, y in pts:
            if cols0 <= x < cols0 + ncol and rows0 <= y < rows0 + nrow:
                g.pixel(x - cols0, y - rows0, col)
    ty = lambda x: y1 + Fraction(4, 7) * (x - x1) - rows0
    s.line(g.px(-0.5), g.py(float(ty(cols0 - 0.5))), g.px(ncol - 0.5), g.py(float(ty(cols0 + ncol - 0.5))), TRUE, 2)
    s.text(g.px(11) - 18, g.py(8) - 22, 'true end (3837, 2193)', 11, TRUE, 'end', 'bold')
    s.text(g.px(0) - 10, g.py(1) + 4, 'DDA ends at (3837, 2188) →', 11, ORANGE, 'start', 'bold')
    s.rect(70, 372, 14, 14, PIX)
    s.text(90, 383, 'Bresenham: on the line', 11, anchor='start')
    s.rect(260, 372, 14, 14, ORANGE)
    s.text(280, 383, 'DDA with 0.57: 5 rows too low', 11, anchor='start')
    s.save('dda-drift-4k-end.svg', OUT)


def fixed_dda(dx, dy, bits):
    """A fixed-point DDA keeping `bits` binary fraction digits (the increment chopped, as cheap hardware does)."""
    S = 1 << bits
    inc, y, out = (dy * S) // dx, S // 2, [0]
    for _ in range(dx):
        y += inc
        out.append(y // S)
    return out


def float32(v):
    import struct
    return struct.unpack('f', struct.pack('f', float(v)))[0]


def dda_drift_table():
    """The numbers in part 1's 'How much real computers drift' table. Asserts only; nothing is drawn."""
    want = {640: (0, 2, 0, 0), 1920: (4, 7, 0, 0), 3840: (9, 15, 0, 0), 7680: (19, 30, 0, 0)}
    wrong32 = {640: 2, 1920: 6, 3840: 45, 7680: 1032}
    for W, H in ((640, 480), (1920, 1080), (3840, 2160), (7680, 4320)):
        dx, dy = W - 1, H - 1
        exact = [math.floor(Fraction(dy * i, dx) + Fraction(1, 2)) for i in range(dx + 1)]
        dec2, _ = dda_points(0, 0, dx, dy, yinc=Fraction(round(dy / dx, 2)).limit_denominator(100))
        y32, f32 = float32(0), [0]
        inc32 = float32(dy / dx)
        y64, f64 = 0.0, [0]
        for _ in range(dx):
            y32 = float32(y32 + inc32)
            f32.append(math.floor(y32 + 0.5))
            y64 += dy / dx
            f64.append(math.floor(y64 + 0.5))
        ends = (exact[-1] - dec2[-1][1], exact[-1] - fixed_dda(dx, dy, 8)[-1], exact[-1] - f32[-1], exact[-1] - f64[-1])
        assert ends == want[W], (W, ends)
        assert sum(a != b for a, b in zip(f32, exact)) == wrong32[W]
        assert f64 == exact


def bresenham_with_p(x0, y0, x1, y1, cols, rows, cell, name, title, want_pts, want_ps, offset=(0, 0), left=45):
    pts, ps, moved = bresenham_trace(x0, y0, x1, y1)
    assert pts == want_pts, pts
    assert ps == want_ps, ps
    shallow = abs(x1 - x0) >= abs(y1 - y0)
    ox, oy = offset
    extra_w, extra_h = (0, 40) if shallow else (90, 0)
    s = Svg(left + cols * cell + 30 + extra_w, 15 + rows * cell + 60 + extra_h, title)
    g = PixelGrid(s, cols, rows, cell, left=left, top=15)
    for i in range(cols + 1):
        s.line(g.left + i * cell, g.top, g.left + i * cell, g.top + rows * cell, GRID, 1)
    for j in range(rows + 1):
        s.line(g.left, g.top + j * cell, g.left + cols * cell, g.top + j * cell, GRID, 1)
    for x in range(cols):
        s.text(g.px(x), g.top + rows * cell + 15, str(x + ox), 10)
    for y in range(rows):
        s.text(g.left - 8, g.py(y) + 4, str(y + oy), 10, anchor='end')
    for i, (x, y) in enumerate(pts):
        g.pixel(x - ox, y - oy)
        if i > 0 and moved[i - 1]:
            outline(g, x - ox, y - oy)
    g.true_line(x0 - ox, y0 - oy, x1 - ox, y1 - oy)
    if shallow:
        yy = g.top + rows * cell + 34
        s.text(g.left - 8, yy, 'p', 11, INK, 'end', 'bold')
        for (x, _), p in zip(pts, ps):
            s.text(g.px(x - ox), yy, str(p).replace('-', '−'), 11, ORANGE if p >= 0 else INK, weight='bold')
    else:
        xx = g.left + cols * cell + 30
        s.text(xx, g.top - 2 + 0, 'p', 11, INK, 'middle', 'bold')
        for (_, y), p in zip(pts, ps):
            s.text(xx, g.py(y - oy) + 4, str(p).replace('-', '−'), 11, ORANGE if p >= 0 else INK, weight='bold')
    s.text(s.w / 2, s.h - 8, 'Orange outline: the step where the other axis moved (p ≥ 0).', 11)
    s.save(name, OUT)


def bresenham_examples_with_p():
    bresenham_with_p(1, 1, 8, 5, 10, 7, 34, 'bresenham-1-1-to-8-5.svg',
                     'Bresenham from (1,1) to (8,5) with p written under each column: p = 1, −5, 3, −3, 5, −1, 7; '
                     'y moves up after every p of 0 or more',
                     [(1, 1), (2, 2), (3, 2), (4, 3), (5, 3), (6, 4), (7, 4), (8, 5)], [1, -5, 3, -3, 5, -1, 7])
    bresenham_with_p(2, 1, 5, 8, 7, 10, 30, 'bresenham-2-1-to-5-8.svg',
                     'Bresenham for the steep line (2,1) to (5,8), p written beside each row: p = −1, 5, −3, 3, −5, 1, '
                     '−7; x moves right after every p of 0 or more',
                     [(2, 1), (2, 2), (3, 3), (3, 4), (4, 5), (4, 6), (5, 7), (5, 8)], [-1, 5, -3, 3, -5, 1, -7])
    bresenham_with_p(12, 3, 5, 19, 10, 18, 20, 'bresenham-12-3-to-5-19.svg',
                     'Bresenham for the steep line going left, (12,3) to (5,19): 17 pixels, x moves one column left '
                     'after every p of 0 or more',
                     [(12, 3), (12, 4), (11, 5), (11, 6), (10, 7), (10, 8), (9, 9), (9, 10), (8, 11), (8, 12),
                      (8, 13), (7, 14), (7, 15), (6, 16), (6, 17), (5, 18), (5, 19)],
                     [-2, 12, -6, 8, -10, 4, -14, 0, -18, -4, 10, -8, 6, -12, 2, -16], offset=(4, 2))


def line_octants():
    s = Svg(520, 470, 'Lines leaving the centre in eight directions. Between the diagonals around the x axis the line '
                      'is gentle and Bresenham steps x; around the y axis it is steep and steps y. sx and sy are +1 or '
                      '−1 depending on which way the line goes')
    arrow_defs(s)
    cx, cy, R = 260, 230, 190
    s.line(cx - R, cy, cx + R, cy, GRID, 1)
    s.line(cx, cy - R, cx, cy + R, GRID, 1)
    for d in (1, -1):
        s.line(cx - R * 0.72, cy + d * R * 0.72, cx + R * 0.72, cy - d * R * 0.72, GREY, 1.2, '6 4')
    labels = []
    for k in range(8):
        a = math.radians(22.5 + 45 * k)
        ex, ey = math.cos(a), math.sin(a)
        gentle = abs(ex) > abs(ey)
        arrow(s, cx, cy, cx + ex * R * 0.62, cy - ey * R * 0.62, PIX if gentle else ACCENT, 2)
        sx, sy = ('+1' if ex > 0 else '−1'), ('+1' if ey > 0 else '−1')
        lx, ly = cx + ex * R * 0.86, cy - ey * R * 0.86
        col = PIX if gentle else ACCENT
        s.text(lx, ly - 6, 'step x' if gentle else 'step y', 12, col, weight='bold')
        s.text(lx, ly + 9, f'sx = {sx}, sy = {sy}', 10)
        labels.append((gentle, sx, sy))
    assert sum(g for g, _, _ in labels) == 4
    s.circle(cx, cy, 5, INK)
    s.text(260, 455, 'Blue: gentle (|Δx| > |Δy|), step x.  Green: steep (|Δy| > |Δx|), step y.  Dashed: the 45° lines.', 11)
    s.save('line-octants.svg', OUT)


def midpoint_test():
    s = Svg(600, 320, 'The midpoint test. Left: the line passes below the midpoint M, so F(M) is negative and the lower pixel '
                      'is chosen. Right: the line passes above M, so F(M) is zero or more and the upper pixel is chosen')
    for k, (yt, verdict) in enumerate(((0.3, 'F(M) < 0: M is above the line → lower pixel'),
                                       (0.7, 'F(M) ≥ 0: M is below the line → upper pixel'))):
        c, ox, oy = 100, 70 + k * 300, 220
        X = lambda x: ox + x * c
        Y = lambda y: oy - y * c
        chosen = (1, 0) if yt < 0.5 else (1, 1)
        for x, y in ((0, 0), (1, 0), (1, 1)):
            fill = PIX if (x, y) == (0, 0) else ('#dbeafe' if (x, y) == chosen else '#ffffff')
            s.rect(X(x) - 18, Y(y) - 18, 36, 36, fill, ORANGE if (x, y) == chosen else INK, 2.5 if (x, y) == chosen else 1.4)
        s.line(X(-0.3), Y(-0.3 * yt), X(1.6), Y(1.6 * yt), TRUE, 2.2)
        s.circle(X(1), Y(0.5), 5, ACCENT)
        s.text(X(1) + 26, Y(0.5) + 5, 'M', 13, ACCENT, 'start', 'bold')
        s.text(X(0), oy + 40, 'x_k', 12, weight='bold')
        s.text(X(1), oy + 40, 'x_k + 1', 12, weight='bold')
        s.text(ox - 28, Y(0) + 4, 'y_k', 12, anchor='end', weight='bold')
        s.text(ox - 28, Y(1) + 4, 'y_k + 1', 12, anchor='end', weight='bold')
        s.text(ox + 80, 290, verdict, 11, weight='bold')
    s.text(300, 70, 'M = (x_k + 1, y_k + ½), the point halfway between the two candidate pixels', 12, ACCENT, weight='bold')
    s.save('midpoint-test.svg', OUT)


def hexagon_from_lines():
    xc, yc, r = 10, 10, 8
    verts = [(half_up(xc + r * math.cos(math.radians(60 * i))), half_up(yc + r * math.sin(math.radians(60 * i))))
             for i in range(6)]
    assert verts == [(18, 10), (14, 17), (6, 17), (2, 10), (6, 3), (14, 3)]
    s = Svg(400, 400, 'A regular hexagon centred at (10, 10) with radius 8: six vertices 60 degrees apart, rounded to '
                      '(18,10), (14,17), (6,17), (2,10), (6,3), (14,3), joined by six Bresenham lines')
    g = PixelGrid(s, 21, 21, 16, left=40, top=15)
    g.draw(label_every=2)
    lit = set()
    for i in range(6):
        lit |= set(bresenham(*verts[i], *verts[(i + 1) % 6]))
    for x, y in lit:
        g.pixel(x, y)
    for x, y in verts:
        outline(g, x, y)
    s.text(200, 390, 'Orange: the six computed vertices. Blue: the Bresenham line between each pair.', 11)
    s.save('hexagon-from-lines.svg', OUT)


def dashed_line_pattern():
    on, off = 4, 3
    kept = [x for x in range(14) if x % (on + off) < on]
    assert kept == [0, 1, 2, 3, 7, 8, 9, 10]
    s = Svg(520, 170, 'A 14-pixel horizontal line with on = 4, off = 3: pixels 0 to 3 and 7 to 10 are drawn, '
                      '4 to 6 and 11 to 13 are skipped')
    g = PixelGrid(s, 14, 1, 32, left=30, top=55)
    g.draw()
    s.parts = [p for p in s.parts if not p.endswith('>0</text>') or 'end' not in p]
    for x in range(14):
        if x in kept:
            g.pixel(x, 0)
        s.text(g.px(x), 45, str(x % (on + off)), 11, ORANGE, weight='bold')
    s.text(30, 30, 'k mod 7 (position in the pattern):', 11, ORANGE, 'start', 'bold')
    s.text(260, 140, 'Kept when k mod 7 < 4 (on). Skipped when it is 4, 5 or 6 (off).', 12)
    s.save('dashed-line-4-3.svg', OUT)


def supersampling_2x2():
    # the edge y = 0.6x + 0.4 over a 3 x 2 patch of pixels; 4 samples per pixel at the quarter points
    inside = lambda x, y: y <= 0.6 * x + 0.4
    counts = {}
    for px in range(3):
        for py in range(2):
            counts[(px, py)] = sum(inside(px + a, py + b) for a in (0.25, 0.75) for b in (0.25, 0.75))
    assert counts == {(0, 0): 3, (0, 1): 0, (1, 0): 4, (1, 1): 1, (2, 0): 4, (2, 1): 4}
    s = Svg(560, 300, 'Supersampling with 4 samples per pixel: a pixel with 3 of its 4 samples inside the shape gets '
                      '3/4 = 75% intensity, one with 1 sample gets 25%, one with none gets 0%')
    c = 90
    for k, title in enumerate(('4 samples per pixel', 'average → pixel shade')):
        ox, oy = 30 + k * 280, 230
        for (px, py), n in counts.items():
            fill = '#ffffff' if k == 0 else (INK if n == 4 else f'rgba(31,41,51,{n / 4:.2f})')
            s.rect(ox + px * c, oy - (py + 1) * c, c, c, fill, GRID, 1)
            if k == 0:
                for a in (0.25, 0.75):
                    for b in (0.25, 0.75):
                        hit = inside(px + a, py + b)
                        s.circle(ox + (px + a) * c, oy - (py + b) * c, 6, PIX if hit else '#ffffff', INK)
            else:
                s.text(ox + (px + 0.5) * c, oy - (py + 0.5) * c + 5, f'{n}/4', 13,
                       '#ffffff' if n >= 3 else INK, weight='bold')
        if k == 0:
            s.line(ox, oy - 0.4 * c, ox + 3 * c, oy - (0.6 * 3 + 0.4) * c, TRUE, 2.2)
        s.text(ox + 1.5 * c, 30, title, 12, weight='bold')
    s.text(280, 270, 'Blue dots: samples inside the shape (below the red edge).', 11)
    s.text(280, 290, 'Each pixel’s shade is the fraction of its samples inside: 3/4 = 75%.', 11)
    s.save('supersampling-2x2.svg', OUT)


def line_drawing_parts():
    line_dx_dy()
    line_slope_types()
    dda_steps_short_vs_long()
    dda_running_example()
    dda_equal_rises()
    dda_multiply_vs_add()
    dda_two_lines_gap()
    dda_drift_chart()
    dda_drift_4k_end()
    dda_drift_table()
    bresenham_examples_with_p()
    line_octants()
    midpoint_test()
    hexagon_from_lines()
    dashed_line_pattern()
    supersampling_2x2()


# ---------- part 2 lessons ----------

def tri_area(a, b, c):
    return abs((b[0] - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (b[1] - a[1])) / 2


def barycentric_picture():
    A_, B_, C_, P = (1, 1), (9, 2), (4, 7), (4.5, 3.5)
    T = tri_area(A_, B_, C_)
    la, lb, lc = tri_area(P, B_, C_) / T, tri_area(A_, P, C_) / T, tri_area(A_, B_, P) / T
    assert abs(la + lb + lc - 1) < 1e-9
    s = Svg(470, 360, f'Barycentric coordinates: point P splits the triangle ABC into three smaller triangles; '
                      f'each weight is the area of the triangle opposite a corner divided by the whole area, here '
                      f'{la:.2f}, {lb:.2f} and {lc:.2f}')
    A = Axes(s, 40, 320, 40, (0, 10), (0, 7), ticks=False)
    fills = {'a': 'rgba(59,130,246,0.25)', 'b': 'rgba(245,158,11,0.3)', 'c': 'rgba(5,150,105,0.25)'}
    A.poly([P, B_, C_], 'none', 0, fill=fills['a'])
    A.poly([A_, P, C_], 'none', 0, fill=fills['b'])
    A.poly([A_, B_, P], 'none', 0, fill=fills['c'])
    A.poly([A_, B_, C_], INK, 2)
    for q in (A_, B_, C_):
        A.seg(P, q, '#6b7280', 1, '4 3')
    for q, name in ((A_, 'A'), (B_, 'B'), (C_, 'C')):
        A.dot(q, INK, 4.5)
    A.label(A_, 'A', -10, 14, weight='bold', anchor='end', size=13)
    A.label(B_, 'B', 8, 4, weight='bold', size=13)
    A.label(C_, 'C', 0, -10, weight='bold', anchor='middle', size=13)
    A.dot(P, TRUE, 5)
    A.label(P, 'P', 8, -6, TRUE, weight='bold', size=13)
    cen = lambda *ps: (sum(p[0] for p in ps) / 3, sum(p[1] for p in ps) / 3)
    A.label(cen(P, B_, C_), f'λ_A = {la:.2f}', 0, 4, PIX, 'middle', 12, 'bold')
    A.label(cen(A_, P, C_), f'λ_B = {lb:.2f}', 0, 4, '#b45309', 'middle', 12, 'bold')
    A.label(cen(A_, B_, P), f'λ_C = {lc:.2f}', 0, 4, ACCENT, 'middle', 12, 'bold')
    s.text(235, 352, 'Each weight is the area opposite that corner ÷ the whole area. They always add up to 1.', 11)
    s.save('barycentric-weights.svg', OUT)


def phong_vectors():
    s = Svg(470, 300, 'At a surface point: the normal n points straight out, l points to the light, v to the viewer, '
                      'r is l reflected about n, and h is halfway between l and v')
    arrow_defs(s)
    ox, oy, L = 235, 240, 150
    s.line(40, oy, 430, oy, INK, 3)
    s.add(f'<path d="M 40 {oy} L 430 {oy} L 430 {oy + 26} L 40 {oy + 26} Z" fill="#e5e7eb"/>')
    def vec(deg, name, col, k=1.0):
        a = math.radians(deg)
        x, y = ox + L * k * math.cos(a), oy - L * k * math.sin(a)
        s.add(f'<line x1="{ox}" y1="{oy}" x2="{x:.1f}" y2="{y:.1f}" stroke="{col}" stroke-width="2.6" marker-end="url(#arr)"/>')
        s.text(x + 14 * math.cos(a), y - 14 * math.sin(a) + 4, name, 15, col, 'middle', 'bold')
    lt, vt = 140, 60                      # light at 140 degrees, viewer at 60 degrees from the surface
    vec(90, 'n', INK)
    vec(lt, 'l', ORANGE)
    vec(180 - lt, 'r', TRUE)
    vec(vt, 'v', PIX)
    vec((lt + vt) / 2, 'h', ACCENT, 0.8)
    s.circle(ox, oy, 4, INK)
    s.text(235, 290, 'Phong compares r with v; Blinn–Phong compares h with n. Diffuse light depends only on n · l.', 11)
    s.save('phong-vectors.svg', OUT)


def mipmap_pyramid():
    n = 16
    tex = [[1.0 if ((x // 2 + y // 2) % 2 == 0) else 0.0 for x in range(n)] for y in range(n)]
    levels = [tex]
    while len(levels[-1]) > 1:
        t = levels[-1]
        m = len(t) // 2
        levels.append([[(t[2 * y][2 * x] + t[2 * y][2 * x + 1] + t[2 * y + 1][2 * x] + t[2 * y + 1][2 * x + 1]) / 4
                        for x in range(m)] for y in range(m)])
    assert levels[-1][0][0] == 0.5                         # a fine checker averages to mid-grey
    s = Svg(640, 260, 'A mipmap pyramid: the 16 by 16 texture is box-filtered down to 8, 4, 2 and 1 texels; each '
                      'level is half the size of the one before, and the fine checker averages out to grey')
    x = 20
    for k, t in enumerate(levels):
        size = 160 / (2 ** k) if k < 3 else 40 / (2 ** (k - 2))
        m = len(t)
        c = size / m
        s.rect(x, 40, size, size, '#ffffff')
        for yy in range(m):
            for xx in range(m):
                if t[yy][xx] < 1:                          # white texels are just the background
                    g = int(31 + (255 - 31) * t[yy][xx])
                    s.rect(x + xx * c, 40 + yy * c, c, c, f'rgb({g},{g},{g})')
        s.rect(x, 40, size, size, 'none', INK, 1)
        s.text(x + size / 2, 220, f'level {k}', 12, weight='bold')
        s.text(x + size / 2, 236, f'{m} × {m}', 11)
        x += max(size, 40) + 30
    s.text(320, 24, 'Each level averages 2 × 2 texels of the one before. Total memory: 1 + ¼ + 1/16 + … = 4/3.', 11)
    s.save('mipmap-pyramid.svg', OUT)


def ray_hits_box(o, d, box):
    t0, t1 = -1e9, 1e9
    for i in range(2):
        if abs(d[i]) < 1e-12:
            if not box[0][i] <= o[i] <= box[1][i]:
                return False
            continue
        a, b = (box[0][i] - o[i]) / d[i], (box[1][i] - o[i]) / d[i]
        t0, t1 = max(t0, min(a, b)), min(t1, max(a, b))
    return t1 >= max(t0, 0)


def bvh_picture():
    objs = [(2, 6, 0.7), (3.5, 7.2, 0.6), (2.6, 4.4, 0.6), (7, 2, 0.7), (8.6, 3, 0.6), (7.6, 4.4, 0.5)]
    def bbox(group):
        return ((min(x - r for x, y, r in group), min(y - r for x, y, r in group)),
                (max(x + r for x, y, r in group), max(y + r for x, y, r in group)))
    left, right = objs[:3], objs[3:]
    boxes = [('root', bbox(objs)), ('left', bbox(left)), ('right', bbox(right))]
    o, d = (0.3, 0.6), (1, 0.32)
    hits = {name: ray_hits_box(o, d, b) for name, b in boxes}
    assert hits == {'root': True, 'left': False, 'right': True}
    s = Svg(470, 360, 'A bounding volume hierarchy: the ray enters the root box, misses the left child box so its '
                      'three objects are skipped without testing, and only tests the objects in the right child box')
    A = Axes(s, 40, 330, 40, (0, 10), (0, 8), ticks=False)
    for name, ((x0, y0), (x1, y1)) in boxes:
        col = {'root': INK, 'left': '#9ca3af', 'right': PIX}[name]
        A.poly([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], col, 2 if name != 'root' else 1.4,
               dash='6 4' if name == 'left' else None)
    for i, (x, y, r) in enumerate(objs):
        s.add(f'<circle cx="{A.X(x):.1f}" cy="{A.Y(y):.1f}" r="{r * A.sc:.1f}" fill="{"#e5e7eb" if i < 3 else "#dbeafe"}" '
              f'stroke="{"#9ca3af" if i < 3 else PIX}" stroke-width="1.5"/>')
    A.seg(o, (o[0] + 9.6 * d[0], o[1] + 9.6 * d[1]), TRUE, 2.4)
    A.dot(o, TRUE, 5)
    A.label(o, 'ray', 6, 18, TRUE, weight='bold')
    A.label((2.7, 3.2), 'left box: missed, skip all 3', 0, 0, '#6b7280', 'middle', 11, 'bold')
    A.label((7.8, 5.5), 'right box: hit, test these', 0, 0, PIX, 'middle', 11, 'bold')
    s.text(235, 352, 'Two box tests rule out half the scene. With millions of triangles, that is the whole speed-up.', 11)
    s.save('bvh-ray.svg', OUT)


def indexed_mesh():
    V = [(1, 1), (5, 1), (5, 4), (1, 4)]
    tris = [(0, 1, 2), (0, 2, 3)]
    s = Svg(560, 270, 'An indexed mesh: a square made of two triangles shares four vertices; the index buffer lists '
                      'each triangle as three vertex numbers in counter-clockwise order')
    arrow_defs(s)
    A = Axes(s, 20, 230, 50, (0, 6), (0, 4), ticks=False)
    for t, col in zip(tris, ('rgba(59,130,246,0.25)', 'rgba(5,150,105,0.25)')):
        A.poly([V[i] for i in t], INK, 1.8, fill=col)
        cx, cy = sum(V[i][0] for i in t) / 3, sum(V[i][1] for i in t) / 3
        r = 22
        s.add(f'<path d="M {A.X(cx) + r:.1f} {A.Y(cy):.1f} A {r} {r} 0 1 0 {A.X(cx):.1f} {A.Y(cy) + r:.1f}" '
              f'fill="none" stroke="{INK}" stroke-width="1.4" marker-end="url(#arr)"/>')
    for i, v in enumerate(V):
        A.dot(v, INK, 5)
        A.label(v, f'v{i}', -12 if v[0] < 3 else 10, 18 if v[1] < 2 else -8, INK, 'end' if v[0] < 3 else 'start', 13, 'bold')
    x0 = 345
    s.text(x0, 50, 'vertex buffer', 13, INK, 'start', 'bold')
    for i, v in enumerate(V):
        s.text(x0, 72 + 18 * i, f'v{i} = {v}', 12, INK, 'start')
    s.text(x0, 168, 'index buffer', 13, INK, 'start', 'bold')
    s.text(x0, 190, '0, 1, 2    0, 2, 3', 13, PIX, 'start', 'bold')
    s.text(x0, 212, '2 triangles, 4 vertices, not 6', 11, INK, 'start')
    s.text(280, 260, 'Arrows: counter-clockwise winding, so both triangles face the viewer.', 11)
    s.save('indexed-mesh.svg', OUT)


def integrator_orbits():
    def run(semi, steps=400, dt=0.08):
        x, y, vx, vy = 1.0, 0.0, 0.0, 1.0
        pts = [(x, y)]
        for _ in range(steps):
            r3 = (x * x + y * y) ** 1.5
            ax, ay = -x / r3, -y / r3
            if semi:
                vx, vy = vx + dt * ax, vy + dt * ay
                x, y = x + dt * vx, y + dt * vy
            else:
                x, y, vx, vy = x + dt * vx, y + dt * vy, vx + dt * ax, vy + dt * ay
            pts.append((x, y))
        return pts
    ex, se = run(False), run(True)
    assert math.hypot(*ex[-1]) > 2 and abs(math.hypot(*se[-1]) - 1) < 0.15
    s = Svg(560, 300, 'A planet on a circular orbit simulated two ways: explicit Euler gains energy and spirals '
                      'outwards; semi-implicit (symplectic) Euler stays on a closed orbit')
    for k, (pts, title, col) in enumerate(((ex, 'Explicit Euler: spirals out', TRUE),
                                           (se, 'Semi-implicit Euler: stays put', PIX))):
        span = 3.2 if k == 0 else 1.6
        A = Axes(s, 30 + k * 280, 270, 220 / (2 * span), (0, 0), (0, 0), ticks=False)
        A.x0, A.y0 = 30 + k * 280 + 110, 150
        A.X = lambda x, A=A: A.x0 + x * A.sc
        A.Y = lambda y, A=A: A.y0 - y * A.sc
        A.poly([(math.cos(t / 50 * math.pi), math.sin(t / 50 * math.pi)) for t in range(101)], '#9ca3af', 1, dash='4 3')
        A.poly(pts, col, 1.6, close=False)
        A.dot((0, 0), ORANGE, 6)
        s.text(A.x0, 24, title, 12, weight='bold')
    s.text(280, 290, 'Dashed: the true orbit. Same time step, same number of steps; only the update order differs.', 11)
    s.save('integrator-orbits.svg', OUT)


if __name__ == '__main__':
    bresenham_shallow()
    bresenham_steep_vs_wrong_axis()
    midpoint_circle()
    cohen_sutherland_regions()
    bezier_de_casteljau()
    rotate_about_pivot()
    square_rotated_30()
    square_sheared_scaled()
    bezier_b9()
    bresenham_two_distances()
    bresenham_two_distances_steep()
    dda_example()
    line_drawing_parts()
    antialiasing_compare()
    raster_vs_random_scan()
    double_buffering()
    tearing()
    scanline_triangle()
    connected_fill()
    clip_worked_example()
    basic_transforms()
    local_vs_global_control()
    chaikin_rounds()
    point_segment_distance()
    zbuffer_picture()
    backface_picture()
    flowchart([('scene data', 'data'), ('Vertex processing\ntransform to clip space', 'prog'),
               ('Clipping and culling\ndiscard what is invisible', 'fixed'),
               ('Rasterisation\ntriangles → fragments', 'fixed'),
               ('Fragment shading\ncolour per fragment', 'prog'),
               ('Output merging\ndepth test, blending', 'fixed'), ('framebuffer', 'data')],
              'realtime-pipeline.svg', 'The real-time rendering pipeline from scene data through vertex processing, '
              'clipping and culling, rasterisation, fragment shading and output merging to the framebuffer', OUT)
    flowchart([('MODEL space\nthe object\u2019s own coordinates', 'data'), ('WORLD space\nthe whole scene', 'data'),
               ('VIEW space\ncamera at the origin', 'data'), ('CLIP space', 'data'),
               ('NDC\nthe cube [−1, 1]³', 'data'), ('SCREEN\npixels', 'data')],
              'transform-chain.svg', 'The transform chain: model space to world space by M, world to view by V, view '
              'to clip by P, clip to NDC by dividing by w, and NDC to screen pixels by the viewport transform', OUT,
              notes=['model matrix M', 'view matrix V', 'projection matrix P', 'divide by w', 'viewport'])
    flowchart([('vertex buffer', 'data'), ('VERTEX SHADER\nprogrammable: transform each vertex', 'prog'),
               ('tessellation\noptional, programmable', 'prog'), ('GEOMETRY SHADER\noptional; usually avoid it', 'prog'),
               ('clip / cull / rasterise\nfixed function', 'fixed'),
               ('FRAGMENT SHADER\nprogrammable: colour each fragment', 'prog'),
               ('depth / stencil / blend\nfixed function (mostly)', 'fixed'), ('framebuffer', 'data')],
              'gpu-pipeline-stages.svg', 'GPU pipeline stages: vertex buffer, vertex shader, optional tessellation and '
              'geometry shader, fixed-function clip cull and rasterise, fragment shader, fixed-function depth stencil '
              'and blend, framebuffer. Blue stages are programmable, grey are fixed function', OUT)
    barycentric_picture()
    phong_vectors()
    mipmap_pyramid()
    bvh_picture()
    indexed_mesh()
    integrator_orbits()
