"""Check every answer in the two inequalities lessons, then draw their pictures.

    python3 scripts/diagrams/inequalities.py      # run from the vault root

Lessons: mathematics/01-core/02-algebra/06-inequalities/. Output: mathematics/images/ineq-*.svg, ineq2-*.svg.
"""
import os
import sys
from fractions import Fraction as F

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from svgkit import ACCENT, GRID, INK, TRUE, Svg  # noqa: E402

OUT = 'mathematics/images'
BLUE, GREEN, ORANGE, SHADE = '#2563eb', ACCENT, '#d97706', '#93c5fd'
INF = float('inf')


# ------------------------------------------------------------------ one unknown: check by trying numbers
def same(cond, answer, lo=-20, hi=20):
    """cond and answer must agree at every quarter step (cond may divide by 0: then it isn't true)."""
    for k in range(lo * 4, hi * 4 + 1):
        x = F(k, 4)
        try:
            c = cond(x)
        except ZeroDivisionError:
            c = False
        assert c == answer(x), x


def check_one():
    same(lambda x: 3 * x + 4 <= 19, lambda x: x <= 5)
    same(lambda x: 7 - 2 * x > 15, lambda x: x < -4)
    same(lambda x: 5 * (x - 1) >= 2 * x + 7, lambda x: x >= 4)
    same(lambda x: -3 < 2 * x + 1 <= 9, lambda x: -2 < x <= 4)
    same(lambda x: 2 * x + 3 > 7 and 3 * x - 1 <= 14, lambda x: 2 < x <= 5)
    same(lambda x: abs(2 * x - 1) < 7, lambda x: -3 < x < 4)
    same(lambda x: abs(2 * x - 1) > 7, lambda x: x < -3 or x > 4)
    same(lambda x: x * x - x - 6 < 0, lambda x: -2 < x < 3)
    same(lambda x: (x + 3) / (x - 2) >= 2, lambda x: 2 < x <= 7)
    same(lambda x: 4 - 5 * x >= 19, lambda x: x <= -3)
    same(lambda x: 3 * x + 2 > 8 and 2 * x - 5 <= 7, lambda x: 2 < x <= 6)
    same(lambda x: abs(2 * x - 3) < 5, lambda x: -1 < x < 4)
    same(lambda x: x * x - 7 * x + 10 > 0, lambda x: x < 2 or x > 5)
    same(lambda x: (x + 7) / (x - 1) >= 3, lambda x: 1 < x <= 5)


# ------------------------------------------------------------------ two unknowns: a <= form (a, b, c) means ax + by <= c
def vertices(cons):
    """Every crossing of two boundary lines that satisfies all the inequalities."""
    out = set()
    for i in range(len(cons)):
        for j in range(i):
            a, b, c = cons[i]
            d, e, f = cons[j]
            det = a * e - b * d
            if det:
                x, y = F(c * e - b * f, det), F(a * f - c * d, det)
                if all(p * x + q * y <= r for p, q, r in cons):
                    out.add((x, y))
    return out


def clip(poly, a, b, c):
    """Cut a polygon with the half-plane ax + by <= c (used only to draw the shading)."""
    out = []
    for i, p in enumerate(poly):
        q = poly[(i + 1) % len(poly)]
        u, v = c - a * p[0] - b * p[1], c - a * q[0] - b * q[1]
        if u >= 0:
            out.append(p)
        if u * v < 0:
            t = u / (u - v)
            out.append((p[0] + t * (q[0] - p[0]), p[1] + t * (q[1] - p[1])))
    return out


TRI = [(1, 1, 6), (-2, 1, 0), (0, -1, 0)]
OPEN = [(-1, 0, -1), (0, -1, -2), (-1, -1, -5)]
READ = [(-1, 0, 0), (0, -1, 0), (1, 0, 4), (1, 2, 8)]
MAMA = [(-1, 0, 0), (0, -1, 0), (2, 1, 10), (1, 1, 7)]
QUIZ = [(1, 3, 9), (1, -1, 1), (-1, 0, 0)]


def check_two():
    assert vertices(TRI) == {(0, 0), (6, 0), (2, 4)}
    assert vertices(OPEN) == {(1, 4), (3, 2)}
    assert vertices([(1, 1, 2), (-1, -1, -5)]) == set()
    assert vertices(READ) == {(0, 0), (4, 0), (4, 2), (0, 4)}
    assert vertices(MAMA) == {(0, 0), (5, 0), (3, 4), (0, 7)}
    assert vertices(QUIZ) == {(0, -1), (3, 2), (0, 3)}
    assert vertices([(1, 1, 6), (2, 1, 8), (-1, 0, 0), (0, -1, 0)]) == {(0, 0), (4, 0), (2, 4), (0, 6)}
    ok = lambda cons, x, y: all(a * x + b * y <= c for a, b, c in cons)  # noqa: E731
    assert ok(TRI, 3, 1) and ok(MAMA, 2, 3) and not ok(MAMA, 4, 3)
    pts = [(1, 3), (3, 1), (3, 4), (0, 5)]
    assert [x + y <= 5 and y >= x for x, y in pts] == [True, False, False, True]


# ------------------------------------------------------------------ drawing
def number_line(s, y, lo, hi, spans, label=None, left=150, right=590, color=BLUE):
    """spans: (from, from filled, to, to filled); an infinite end becomes an arrow."""
    X = lambda v: left + (v - lo) / (hi - lo) * (right - left)  # noqa: E731
    s.line(left - 14, y, right + 14, y, color='#6b7280', width=1.3)
    for v in range(lo, hi + 1):
        s.line(X(v), y - 5, X(v), y + 5, color='#6b7280', width=1.2)
        s.text(X(v), y + 22, str(v).replace('-', '−'), size=12, color='#374151')
    for a, fa, b, fb in spans:
        xa = left - 14 if a == -INF else X(a)
        xb = right + 14 if b == INF else X(b)
        s.line(xa, y, xb, y, color=color, width=5)
        for v, x, sg in ((a, xa, -1), (b, xb, 1)):
            if abs(v) == INF:
                s.path(f'M {x + sg * 12} {y} L {x} {y - 8} L {x} {y + 8} Z', color, width=1, fill=color)
        for v, fill, x in ((a, fa, xa), (b, fb, xb)):
            if abs(v) != INF:
                s.add(f'<circle cx="{x:.1f}" cy="{y}" r="7" fill="{color if fill else "#ffffff"}" stroke="{color}" stroke-width="2.5"/>')
    if label:
        s.text(12, y + 5, label, size=14, anchor='start', weight='600')


def lines(name, title, rows, lo, hi):
    s = Svg(630, 58 * len(rows) + 14, title)
    for i, (label, spans, col) in enumerate(rows):
        number_line(s, 32 + 58 * i, lo, hi, spans, label, color=col)
    s.save(name, OUT)


class Graph:
    """Square-scaled axes; regions are drawn by clipping the visible box."""

    def __init__(self, s, left, top, w, h, x0, x1, y0, y1):
        self.s, self.box = s, (left, top, w, h)
        self.x0, self.x1, self.y0, self.y1 = x0, x1, y0, y1

    def P(self, x, y):
        left, top, w, h = self.box
        return left + (x - self.x0) / (self.x1 - self.x0) * w, top + h - (y - self.y0) / (self.y1 - self.y0) * h

    def corners(self):
        return [(self.x0, self.y0), (self.x1, self.y0), (self.x1, self.y1), (self.x0, self.y1)]

    def grid(self):
        for v in range(self.x0, self.x1 + 1):
            self.s.line(*self.P(v, self.y0), *self.P(v, self.y1), color=GRID, width=0.7)
            if v:
                x, y = self.P(v, 0)
                self.s.text(x, y + 15, str(v).replace('-', '−'), size=11, color='#374151')
        for v in range(self.y0, self.y1 + 1):
            self.s.line(*self.P(self.x0, v), *self.P(self.x1, v), color=GRID, width=0.7)
            if v:
                x, y = self.P(0, v)
                self.s.text(x - 6, y + 4, str(v).replace('-', '−'), size=11, color='#374151', anchor='end')
        self.s.line(*self.P(self.x0, 0), *self.P(self.x1, 0), width=1.6)
        self.s.line(*self.P(0, self.y0), *self.P(0, self.y1), width=1.6)
        x, y = self.P(self.x1, 0)
        self.s.text(x + 10, y + 4, 'x', size=13, weight='600')
        x, y = self.P(0, self.y1)
        self.s.text(x, y - 7, 'y', size=13, weight='600')

    def shade(self, cons, color=SHADE, opacity=0.6):
        poly = self.corners()
        for c in cons:
            poly = clip(poly, *c)
        if len(poly) > 2:
            d = 'M ' + ' L '.join('%.1f %.1f' % self.P(*p) for p in poly) + ' Z'
            self.s.add(f'<path d="{d}" fill="{color}" fill-opacity="{opacity}"/>')

    def boundary(self, a, b, c, color, dash=None):
        ends = []
        for p, q in zip(self.corners(), self.corners()[1:] + self.corners()[:1]):
            u, v = c - a * p[0] - b * p[1], c - a * q[0] - b * q[1]
            if u == 0:
                ends.append(p)
            elif u * v < 0:
                t = u / (u - v)
                ends.append((p[0] + t * (q[0] - p[0]), p[1] + t * (q[1] - p[1])))
        self.s.line(*self.P(*ends[0]), *self.P(*ends[1]), color=color, width=2.6, dash=dash)

    def dot(self, x, y, label=None, color=INK, dx=9, dy=-8, anchor='start', r=5):
        px, py = self.P(x, y)
        self.s.circle(px, py, r, color, '#ffffff')
        if label:
            self.s.text(px + dx, py + dy, label, size=12.5, color=color, anchor=anchor, weight='600')

    def label(self, x, y, t, color, anchor='start'):
        self.s.text(*self.P(x, y), t, size=13, color=color, anchor=anchor, weight='600')


def draw_one():
    lines('ineq-number-lines.svg', 'Open and filled circles on a number line', [
        ('x > 2', [(2, 0, INF, 0)], BLUE), ('x ≥ 2', [(2, 1, INF, 0)], BLUE),
        ('x < 2', [(-INF, 0, 2, 0)], BLUE), ('−1 < x ≤ 3', [(-1, 0, 3, 1)], GREEN)], -4, 5)
    s = Svg(630, 170, 'Multiplying by −1 swaps the order')
    for y, pts, lab in ((48, (2, 5), '2 < 5'), (128, (-2, -5), '−2 > −5')):
        number_line(s, y, -6, 6, [], lab)
        for v, c in zip(pts, (ORANGE, BLUE)):
            x = 150 + (v + 6) / 12 * 440
            s.circle(x, y, 7, c)
            s.text(x, y - 14, str(v).replace('-', '−'), size=14, color=c, weight='700')
    s.text(12, 92, 'times −1', size=12, color='#6b7280', anchor='start')
    s.save('ineq-flip.svg', OUT)
    lines('ineq-ex1.svg', 'x ≤ 5', [('x ≤ 5', [(-INF, 0, 5, 1)], BLUE)], -1, 8)
    lines('ineq-ex2.svg', 'x < −4', [('x < −4', [(-INF, 0, -4, 0)], BLUE)], -8, 1)
    lines('ineq-ex3.svg', 'x ≥ 4', [('x ≥ 4', [(4, 1, INF, 0)], BLUE)], -1, 8)
    lines('ineq-ex4.svg', '−2 < x ≤ 4', [('−2 < x ≤ 4', [(-2, 0, 4, 1)], GREEN)], -4, 6)
    lines('ineq-ex5.svg', 'x > 2 and x ≤ 5 overlap in 2 < x ≤ 5', [
        ('x > 2', [(2, 0, INF, 0)], BLUE), ('x ≤ 5', [(-INF, 0, 5, 1)], ORANGE),
        ('both: 2 < x ≤ 5', [(2, 0, 5, 1)], GREEN)], -1, 8)
    lines('ineq-ex6.svg', 'The modulus: inside and outside', [
        ('|2x − 1| < 7', [(-3, 0, 4, 0)], BLUE),
        ('|2x − 1| > 7', [(-INF, 0, -3, 0), (4, 0, INF, 0)], ORANGE)], -6, 7)
    lines('ineq-ex8.svg', '2 < x ≤ 7', [('2 < x ≤ 7', [(2, 0, 7, 1)], GREEN)], 0, 9)

    s = Svg(560, 400, 'y = x² − x − 6 is below the axis between −2 and 3')
    X = lambda x: 40 + (x + 4) / 9 * 480  # noqa: E731
    Y = lambda y: 370 - (y + 8) / 20 * 340  # noqa: E731
    f = lambda x: x * x - x - 6  # noqa: E731
    for v in range(-4, 6):
        s.line(X(v), 30, X(v), 370, color=GRID, width=0.7)
    pts = [(-2 + 5 * k / 80) for k in range(81)]
    s.add(f'<path d="M {X(-2):.1f} {Y(0):.1f} ' + ' '.join(f'L {X(x):.1f} {Y(f(x)):.1f}' for x in pts)
          + f' Z" fill="{SHADE}" fill-opacity="0.6"/>')
    s.line(30, Y(0), 535, Y(0), width=1.5)
    s.line(X(0), 24, X(0), 375, width=1.5)
    pts = [-3.7 + 8.4 * k / 160 for k in range(161)]
    s.path('M ' + ' L '.join(f'{X(x):.1f} {Y(f(x)):.1f}' for x in pts), BLUE, width=2.6)
    for v in range(-4, 6):
        if v not in (0, -2, 3):
            s.text(X(v), Y(0) + 17, str(v).replace('-', '−'), size=12, color='#374151')
    s.circle(X(-2), Y(0), 5.5, TRUE)
    s.circle(X(3), Y(0), 5.5, TRUE)
    s.text(X(-2) - 8, Y(0) + 19, '−2', size=14, color=TRUE, anchor='end', weight='700')
    s.text(X(3) + 9, Y(0) + 19, '3', size=14, color=TRUE, anchor='start', weight='700')
    s.text(X(0.5), Y(-2.6), 'below the axis:', size=13, weight='600')
    s.text(X(0.5), Y(-3.7), 'negative', size=13, weight='600')
    s.text(X(-4), Y(3), 'positive', size=13, color='#374151', anchor='start')
    s.text(X(4.95), Y(3), 'positive', size=13, color='#374151', anchor='end')
    s.save('ineq-ex7.svg', OUT)


def draw_two():
    s = Svg(480, 330, 'x + 2y ≤ 6')
    g = Graph(s, 40, 30, 400, 250, -1, 7, -1, 4)
    g.shade([(1, 2, 6)])
    g.grid()
    g.boundary(1, 2, 6, BLUE)
    g.dot(0, 3, '(0, 3)')
    g.dot(6, 0, '(6, 0)')
    g.dot(0, 0, 'test (0, 0): true', GREEN)
    g.label(3.6, 1.7, 'x + 2y = 6', BLUE)
    s.save('ineq2-ex1.svg', OUT)

    s = Svg(400, 400, 'y > 2x')
    g = Graph(s, 30, 30, 340, 340, -3, 5, -2, 6)
    g.shade([(2, -1, 0)])
    g.grid()
    g.boundary(2, -1, 0, BLUE, '8 6')
    g.dot(0, 0, '(0, 0)', dx=10, dy=-8)
    g.dot(2, 4, '(2, 4)', dx=10, dy=4)
    g.dot(0, 3, 'test (0, 3): true', GREEN, dx=-22, dy=-8, anchor='end')
    g.label(2.9, 5.3, 'y = 2x', BLUE)
    s.save('ineq2-ex2.svg', OUT)

    s = Svg(900, 330, 'Building a feasible region one inequality at a time')
    for i, head in enumerate(('x + y ≤ 6', 'and y ≤ 2x', 'and y ≥ 0')):
        g = Graph(s, 30 + 295 * i, 50, 250, 250, -1, 7, -1, 7)
        g.shade(TRI[:i + 1])
        g.grid()
        for k, col in zip(range(i + 1), (BLUE, ORANGE, GREEN)):
            g.boundary(*TRI[k], col)
        s.text(155 + 295 * i, 20, f'{i + 1}. {head}', size=14, weight='700')
        if i == 2:
            g.dot(0, 0, '(0, 0)', dx=-4, dy=-10, anchor='end')
            g.dot(6, 0, '(6, 0)', dx=-2, dy=-12)
            g.dot(2, 4, '(2, 4)', dx=9, dy=0)
    s.save('ineq2-ex3.svg', OUT)

    s = Svg(720, 380, 'No solution, and an unbounded region')
    g = Graph(s, 30, 50, 300, 300, -1, 7, -1, 7)
    g.shade([(1, 1, 2)])
    g.shade([(-1, -1, -5)], '#fdba74')
    g.grid()
    g.boundary(1, 1, 2, BLUE)
    g.boundary(1, 1, 5, ORANGE)
    g.label(3.1, 5.4, 'x + y ≥ 5', '#9a3412')
    g.label(0.15, 2.35, 'x + y ≤ 2', BLUE)
    s.text(180, 22, 'No overlap: no solution', size=14, weight='700')
    g = Graph(s, 390, 50, 300, 300, -1, 7, -1, 7)
    g.shade(OPEN)
    g.grid()
    g.boundary(1, 0, 1, BLUE)
    g.boundary(0, 1, 2, GREEN)
    g.boundary(1, 1, 5, ORANGE)
    g.dot(1, 4, '(1, 4)', dx=10, dy=-4)
    g.dot(3, 2, '(3, 2)', dx=6, dy=-10)
    g.label(3.6, 5, 'goes on forever', INK)
    s.text(540, 22, 'Unbounded region', size=14, weight='700')
    s.save('ineq2-ex4.svg', OUT)

    s = Svg(500, 340, 'Read the inequalities from the region')
    g = Graph(s, 40, 30, 420, 270, -1, 9, -1, 5)
    g.shade(READ)
    g.grid()
    g.boundary(1, 0, 4, ORANGE)
    g.boundary(1, 2, 8, BLUE)
    g.dot(0, 0, '(0, 0)')
    g.dot(4, 0, '(4, 0)')
    g.dot(4, 2, '(4, 2)')
    g.dot(0, 4, '(0, 4)')
    g.dot(8, 0, '(8, 0)', BLUE, dx=4, dy=-10)
    s.save('ineq2-ex5.svg', OUT)

    s = Svg(470, 520, "Mama Nkechi's feasible region")
    g = Graph(s, 40, 30, 390, 455, -1, 8, -1, 10)
    g.shade(MAMA)
    g.grid()
    g.boundary(2, 1, 10, ORANGE)
    g.boundary(1, 1, 7, BLUE)
    g.dot(0, 0, '(0, 0)')
    g.dot(5, 0, '(5, 0)', dx=8)
    g.dot(3, 4, '(3, 4)', dx=10, dy=-2)
    g.dot(0, 7, '(0, 7)', dx=10, dy=-4)
    g.dot(2, 3, '(2, 3): yes', GREEN, dx=-4, dy=-10, anchor='middle')
    g.dot(4, 3, '(4, 3): no', TRUE, dx=10, dy=-4)
    g.label(1.0, 8.6, 'time: 2x + y = 10', ORANGE)
    g.label(5.3, 1.9, 'flour: x + y = 7', BLUE)
    s.save('ineq2-ex6.svg', OUT)

    s = Svg(480, 360, 'x + 3y ≤ 9, y ≥ x − 1, x ≥ 0')
    g = Graph(s, 30, 30, 420, 294, -1, 9, -2, 5)
    g.shade(QUIZ)
    g.grid()
    g.boundary(1, 3, 9, BLUE)
    g.boundary(1, -1, 1, ORANGE)
    g.dot(0, 3, '(0, 3)')
    g.dot(3, 2, '(3, 2)', dx=12, dy=4)
    g.dot(0, -1, '(0, −1)', dx=12, dy=8)
    g.dot(9, 0, '(9, 0)', BLUE, dx=4, dy=-22, anchor='end')
    s.save('ineq2-quiz.svg', OUT)


if __name__ == '__main__':
    check_one()
    check_two()
    draw_one()
    draw_two()
    print('all inequality answers check')
