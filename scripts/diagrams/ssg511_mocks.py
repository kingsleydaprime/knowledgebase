"""Draw the pictures for SSG 511 Mock Exams 2 and 3 (real papers), and check every number and mark in them.

    python3 scripts/diagrams/ssg511_mocks.py      # run from the vault root

The papers are old-unilag-systems-engineering/500l/ssg-511-mock-exam-2.md (2024/25) and -3.md (2023/24). Mock 1
(2025/26) and our own Mocks 4 and 5 are checked by cg_papers.py. Output: computer-graphics/images/ssg511-*.svg.
"""
import math
import os
import re
import sys
from fractions import Fraction as F

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cg_papers import (GREY, S3, T3, Rz3, clip_pic, close, code, cohen_sutherland, col_apply, cubic,  # noqa: E402
                       end_conditions, grid_pic, matmul, quad, split)
from computer_graphics import ORANGE, OUT, Axes, PixelGrid, arrow, arrow_defs, bresenham_trace, bresenham_with_p, outline  # noqa: E402
from svgkit import ACCENT, INK, PIX, TRUE, Svg  # noqa: E402

FOLDER = 'old-unilag-systems-engineering/500l'
LIGHT = '#dbeafe'


# ================================================================ helpers

def paper(n):
    with open(f'{FOLDER}/ssg-511-mock-exam-{n}.md') as f:
        return f.read()


def has(text, *bits):
    for b in bits:
        assert b in text, b


def g(x):
    """A number the way the papers print it: up to 3 decimal places, no trailing zeros."""
    s = f'{float(x):.3f}'.rstrip('0').rstrip('.')
    return '0' if s == '-0' else s


def pt(p):
    return '(' + ', '.join(g(v) for v in p) + ')'


def check_shape(n, marks, total):
    text = paper(n)
    has(text, 'minutes: 120\n', 'choose: 3\n', f'out of {total} marks', '**2 hours**')
    questions = re.split(r'^## Question \d\n', text, flags=re.M)[1:]
    assert [sum(int(m) for m in re.findall(r'marks="(\d+)"', q)) for q in questions] == marks, n
    assert sum(sorted(marks)[-3:]) == total
    for m, body in re.findall(r'marks="(\d+)"[^\n]*-->\n(.*?)<details>', text, re.S):
        assert [int(x) for x in re.findall(r'\((\d+) marks?\)', body)] == [int(m)], (n, m, body[:80])
    for m, sol in re.findall(r'marks="(\d+)"[^\n]*-->.*?<summary>Solution</summary>(.*?)</details>', text, re.S):
        given = sum(int(x) for x in re.findall(r'\((\d+) marks?\)', sol))
        assert given == int(m), (n, m, given, sol[:80])
        assert '**Revise:**' in sol
    for block in re.findall(r'\\begin\{aligned\}\n(.*?)\n\\end', text, re.S):
        lines = block.split('\n')
        assert '\\text{' in lines[0] and '&&' not in lines[-1], lines     # notes say the next step; the answer has none
        assert all('&&' in x for x in lines[:-1]), lines
    for img in re.findall(r'\]\(\.\./\.\./(computer-graphics/images/[^)]+)\)', text):
        assert os.path.exists(img), img


def bres_rows(x0, y0, x1, y1):
    """| k | p | moves? | next pixel | p next |, worked out from the algorithm."""
    pts, ps, moved = bresenham_trace(x0, y0, x1, y1)
    dx, dy = abs(x1 - x0), abs(y1 - y0)
    small, big = 2 * min(dx, dy), 2 * max(dx, dy)
    rows = []
    for k, (p, mv) in enumerate(zip(ps, moved)):
        q = p + small - (big if mv else 0)
        rows.append(f'| {k} | ${p}$ | {"yes" if mv else "no"} | $({pts[k + 1][0]}, {pts[k + 1][1]})$ | '
                    f'${p} {f"- {big - small}" if mv else f"+ {small}"} = {q}$ |')
    return rows


# ================================================================ the checks

CLIP2 = ((2, 2, 4, 4), [('P1P2', (3, 3), (5, 2)), ('P3P4', (1, 3), (5, 2))])
CLIP3 = ((-3, 1, 2, 6), [('AB', (-2, 3), (1, 2)), ('CD', (-4, 2), (-1, 7)), ('EF', (0, 7), (3, 2)),
                         ('HG', (-4, 5), (-6, 1)), ('IJ', (4, 5), (5, 2))])
SLOPE = [(1, 3), (2, 1), (4, 4), (5, 3)]
ARC = [(0, 1), (1, 1), (1, 0)]
USES = [(2, 3, 12, 8), (3, 2, 6, 12), (2, 9, 10, 5)]            # Mock 2, Question 5
USES3 = [(1, 1, 2, 8), (1, 2, 11, 6), (9, 3, 9, 8)]             # Mock 3, Question 5


def Ry(deg):
    c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg))
    return [[c, 0, s, 0], [0, 1, 0, 0], [-s, 0, c, 0], [0, 0, 0, 1]]


def check_particle(text, p0, v0, p3, v1):
    P = end_conditions(p0, v0, p3, v1)
    first, _ = split(P, F(1, 2))
    mid = cubic(P, F(1, 2))
    assert first[3] == mid
    has(text, f'P_1 &= \\mathbf{{{pt(P[1])}}}', f'P_2 &= \\mathbf{{{pt(P[2])}}}', f'\\mathbf{{{pt(mid)}}}',
        *[f'Q_{i} = {pt(q)}' for i, q in enumerate(first)])
    return P, first


def check_mock2():
    check_shape(2, [30, 15, 15, 15, 15], 60)
    text = paper(2)
    # Q1(b): the same p on a rising line and on its mirror image
    assert bresenham_trace(0, 0, 5, 2)[1] == bresenham_trace(0, 0, 5, -2)[1] == [-1, 3, -3, 1, -5]
    check_particle(text, (0, 0, 0), (6, 0, 0), (4, 0, 2), (0, 0, 3))
    # Q2(b): the sphere. Both turns are 90 degrees after 90 minutes
    assert 90 * 1 == 90 and F(360, 6 * 60) * 90 == 90
    M = matmul(Ry(90), matmul(T3(0, 0, 5), matmul(Ry(90), T3(0, 0, -5))))
    assert close(M, [[-1, 0, 0, 5], [0, 1, 0, 0], [0, 0, -1, 5], [0, 0, 0, 1]])
    spot, centre = col_apply(M, (0, 0, 6)), col_apply(M, (0, 0, 5))
    assert close(spot, (5, 0, -1)) and close(centre, (5, 0, 0))
    eye = (3, 0, 7)

    def facing(s, c):
        return sum((e - a) * (a - b) for e, a, b in zip(eye, s, c))
    assert close(facing(spot, centre), -8) and facing((0, 0, 6), (0, 0, 5)) == 1 and facing((6, 0, 0), (5, 0, 0)) == -3
    has(text, '(5, 0, -1)', '&= \\mathbf{-8}')
    # Q3: the chimney
    M = matmul(T3(5, 5, 0), S3(.5, 1, 1))
    got = [col_apply(M, (x, y, 0))[:2] for x, y in ((2, 0), (2, 1), (0, 1), (0, 0))]
    assert got == [(6, 5), (6, 6), (5, 6), (5, 5)]
    wrong = matmul(S3(.5, 1, 1), T3(5, 5, 0))
    assert col_apply(wrong, (0, 0, 0))[:2] == (2.5, 5)
    # Q4(b)
    win, lines = CLIP2
    res = {k: cohen_sutherland(p, q, win) for k, p, q in lines}
    assert res['P1P2'] == (('0000', '0010'), ((3, 3), (4, F(5, 2))))
    assert res['P3P4'] == (('0001', '0010'), ((2, F(11, 4)), (4, F(9, 4))))
    has(text, '(3, 3)$ to $(4, 2.5)', '(2, 2.75)$ to $(4, 2.25)')
    # Q4(c): x = 1 + 3t + 3t^2 - 2t^3, y = 3 - 6t + 15t^2 - 9t^3
    for t in (F(0), F(1, 3), F(1, 2), F(1)):
        assert cubic(SLOPE, t) == (1 + 3 * t + 3 * t**2 - 2 * t**3, 3 - 6 * t + 15 * t**2 - 9 * t**3)
    assert cubic(SLOPE, F(1, 2)) == (3, F(21, 8))
    has(text, '(3, 2.625)')
    check_uses(text, USES)


def check_uses(text, uses):
    for u in uses:
        pts = bresenham_trace(*u)[0]
        has(text, ', '.join(f'({x}, {y})' for x, y in pts))


def check_mock3():
    check_shape(3, [40, 20, 20, 20, 20], 80)
    text = paper(3)
    has(text, *bres_rows(1, 1, 2, 8))
    check_particle(text, (1, 0, 1), (6, 0, 0), (5, 2, 4), (0, 0, 3))
    # Q2(b): the cone
    k = 2 * math.sqrt(2)
    M = matmul(T3(1, 4, -3), matmul(Rz3(135), S3(2, k, 2)))
    assert close(M, [[-1.414, -2, 0, 1], [1.414, -2, 0, 4], [0, 0, 2, -3], [0, 0, 0, 1]])
    assert close(col_apply(M, (0, 1, 0)), (-1, 2, -3)) and close(col_apply(M, (0, 0, 0)), (1, 4, -3))
    assert close(math.dist(col_apply(M, (.5, 0, 0)), (1, 4, -3)), 1)
    # Q3: the square
    img = square_image()
    assert close([img[k] for k in 'ABCD'], [(4.732, 3), (3, 2), (4, .268), (5.732, 1.268)])
    has(text, *[f'{k}\'{pt(img[k])}' for k in 'ACD'])
    c = tuple((a + b) / 2 for a, b in zip(img['B'], img['D']))
    assert close(c, (4.366, 1.634))
    has(text, pt(c), *[f"{k}''{pt([a - b for a, b in zip(img[k], c)])}" for k in 'ABCD'])
    # Q4(b)
    win, lines = CLIP3
    res = {k: cohen_sutherland(p, q, win) for k, p, q in lines}
    assert [res[k][0] for k in ('AB', 'CD', 'EF', 'HG', 'IJ')] == [
        ('0000', '0000'), ('0001', '1000'), ('1000', '0010'), ('0001', '0001'), ('0010', '0010')]
    assert res['HG'][1] is None and res['IJ'][1] is None
    assert close(res['CD'][1], ((-3, 3.667), (-1.6, 6))) and close(res['EF'][1], ((.6, 6), (2, 3.667)))
    # Q4(c): the arc
    for t in (F(0), F(1, 3), F(1, 2), F(1)):
        assert quad(ARC, t) == (2 * t - t**2, 1 - t**2)
    assert quad(ARC, F(1, 2)) == (F(3, 4), F(3, 4)) and close(.75 * 1.414, 1.0605, 1e-9)
    has(text, '1.0605', '0.0605')
    check_uses(text, USES3)


def square_image():
    c, s = .5, math.sqrt(3) / 2
    return {k: (2 * (c * x + s * y) + 3, 2 * (-s * x + c * y) + 2)
            for k, (x, y) in {'A': (0, 1), 'B': (0, 0), 'C': (1, 0), 'D': (1, 1)}.items()}


# ================================================================ the pictures

def draw_two_slopes():
    s = Svg(640, 235, 'Bresenham on a line rising with slope 0.4 and on its mirror image falling with slope -0.4: '
                      'x steps by 1 on both, the p values are the same on both, -1, 3, -3, 1, -5, and y moves by one '
                      'pixel, up on the first and down on the second, after p = 3 and p = 1')
    for i, (y1, head) in enumerate(((2, 'slope 0.4: y goes up'), (-2, 'slope -0.4: y goes down'))):
        pts, ps, moved = bresenham_trace(0, 0, 5, y1)
        oy = min(0, y1)
        gr = PixelGrid(s, 6, 3, 38, left=55 + i * 320, top=40)
        s.text(gr.left + 114, 24, head, 14, weight='bold')
        for a in range(7):
            s.line(gr.left + a * 38, 40, gr.left + a * 38, 154, '#cbd2d9', 1)
        for b in range(4):
            s.line(gr.left, 40 + b * 38, gr.left + 228, 40 + b * 38, '#cbd2d9', 1)
            if b < 3:
                s.text(gr.left - 8, gr.py(b) + 4, str(b + oy), 11, anchor='end')
        for k, (x, y) in enumerate(pts):
            gr.pixel(x, y - oy)
            if k and moved[k - 1]:
                outline(gr, x, y - oy)
            s.text(gr.px(x), 170, str(x), 11)
            if k < len(ps):
                s.text(gr.px(x), 194, str(ps[k]), 12, ORANGE if moved[k] else INK, weight='bold')
        s.text(gr.left - 8, 194, 'p', 12, anchor='end', weight='bold')
        gr.true_line(0, -oy, 5, y1 - oy)
    s.text(320, 222, 'Orange: p was 0 or more, so y moved.', 12)
    s.save('ssg511-bresenham-two-slopes.svg', OUT)


def draw_particle(name, P, first, xr, zr, what):
    """The path seen from the side (x across, z up), with the first half's own control points."""
    sc = 78
    s = Svg((xr[1] - xr[0]) * sc + 90, (zr[1] - zr[0]) * sc + 70, what)
    A = Axes(s, 45, 25 + (zr[1] - zr[0]) * sc, sc, xr, zr)
    side = [(float(p[0]), float(p[2])) for p in P]
    half = [(float(p[0]), float(p[2])) for p in first]
    A.poly(side, GREY, 1.5, close=False, dash='5 4')
    A.poly([cubic(side, i / 80) for i in range(81)], TRUE, 2.5, close=False)
    A.poly([cubic(half, i / 80) for i in range(81)], ACCENT, 5, close=False)
    A.poly(half, ORANGE, 1.5, close=False, dash='3 3')
    for i, p in enumerate(side):
        A.dot(p, INK, 4)
        A.label(p, f'P{i}', 8, 16 if i in (0, 1) else -6, INK, size=12, weight='bold')
    for i, q in enumerate(half[1:], 1):
        A.dot(q, ORANGE, 4)
        A.label(q, f'Q{i}', 7, 17, ORANGE, 'start', 12, 'bold')
    s.text(s.w / 2, s.h - 6, 'x across, z up. Green: the first half, with its own control points in orange.', 12)
    s.save(name, OUT)


def draw_sphere():
    """Seen from above, from the tip of the Y axis: x to the right, z down the page."""
    s = Svg(600, 560, 'The track seen from above, x to the right and z down the page: a circle of radius 4 about the '
                      'origin. The sphere starts centred at (0, 0, 5) with its spot at (0, 0, 6); after 90 minutes it is '
                      'centred at (5, 0, 0) with the spot at (5, 0, -1), on the far side from the observer at (3, 0, 7)')
    arrow_defs(s)
    u, ox, oy = 36, 235, 215

    def at(x, z):
        return ox + x * u, oy + z * u
    arrow(s, *at(-5, 0), *at(7.6, 0))
    arrow(s, *at(0, -5), *at(0, 8.4))
    s.text(*at(7.9, .12), 'x', 14, weight='bold')
    s.text(*at(.4, 8.4), 'z', 14, weight='bold')
    s.add(f'<circle cx="{ox}" cy="{oy}" r="{4 * u}" fill="none" stroke="{INK}" stroke-width="2.5"/>')
    s.text(*at(-3.2, -3.7), 'track, radius 4', 12.5)
    for c, spot, col, lab, pos in (((0, 5), (0, 6), GREY, 'start', (-1.9, 5.1)), ((5, 0), (5, -1), PIX, 'after 90 min', (6.35, 1.3))):
        s.add(f'<circle cx="{at(*c)[0]}" cy="{at(*c)[1]}" r="{u}" fill="{LIGHT}" fill-opacity="0.8" stroke="{col}" stroke-width="2.5"/>')
        s.circle(*at(*c), 2.5, INK)
        s.circle(*at(*spot), 6, INK)
        s.text(*at(*pos), lab, 13, weight='bold')
    s.text(*at(.25, 6.55), 'spot (0, 0, 6)', 12.5, anchor='start')
    s.text(*at(5.3, -1.25), 'spot (5, 0, -1)', 12.5, anchor='start')
    a = [at(2.9 * math.sin(math.radians(d)), 2.9 * math.cos(math.radians(d))) for d in range(8, 82, 2)]
    s.path('M ' + ' L '.join(f'{x:.1f} {y:.1f}' for x, y in a), ACCENT, 2, dash='5 4')
    arrow(s, *a[-2], *a[-1], ACCENT)
    s.text(*at(1.3, 1.4), '90°', 14, ACCENT, weight='bold')
    s.circle(*at(3, 7), 6, ORANGE)
    s.text(*at(3.3, 7.15), 'observer (3, 0, 7)', 13, ORANGE, 'start', 'bold')
    s.line(*at(3, 7), *at(5, -1), ORANGE, 1.6, '6 4')
    s.text(*at(4.15, 4.1), 'the line of sight goes', 12, ORANGE, 'start')
    s.text(*at(4.05, 4.55), 'through the sphere first', 12, ORANGE, 'start')
    s.save('ssg511-sphere.svg', OUT)


def rect_labels(A, pts, names, col, inside=False):
    for p, n, (dx, dy, an) in zip(pts, names, ((5, 14, 'start'), (5, -6, 'start'), (-5, -6, 'end'), (-5, 14, 'end'))):
        A.dot(p, col, 3.5)
        A.label(p, n, dx, dy, col, an, 12, 'bold')


def house(A):
    A.poly([(1.5, 0), (6.3, 0), (6.3, 3.7), (1.5, 3.7)], INK, 1.5)
    A.poly([(.8, 3), (3.9, 6.1), (7, 3)], INK, 1.5, close=False)


def draw_chimney():
    before = [(2, 0), (2, 1), (0, 1), (0, 0)]
    after = [(6, 5), (6, 6), (5, 6), (5, 5)]
    s = Svg(610, 335, 'Left, (a): the rectangle A(2,0), B(2,1), C(0,1), D(0,0), 2 long and 1 high. Right, (b): a house '
                      "whose chimney is the square A'B'C'D' of side 1, with D' at (5, 5) on the roof")
    A = Axes(s, 40, 270, 38, (0, 4), (0, 3))
    A.poly(before, PIX, 2.4, LIGHT)
    for p, n, dx in zip(before, 'ABCD', (7, 7, 7, 7)):
        A.dot(p, INK, 3.5)
        A.label(p, n, dx, -6, INK, size=12, weight='bold')
    B = Axes(s, 285, 270, 38, (0, 8), (0, 6))
    house(B)
    B.poly(after, PIX, 2.4, LIGHT)
    B.seg((0, 5), (5, 5), GREY, 1.3, '5 4')
    B.seg((5, 0), (5, 5), GREY, 1.3, '5 4')
    rect_labels(B, after, ["A'", "B'", "C'", "D'"], INK)
    s.text(116, 315, '(a) local coordinates', 13, weight='bold')
    s.text(437, 315, '(b) world coordinates', 13, weight='bold')
    s.save('ssg511-chimney-question.svg', OUT)

    s = Svg(420, 330, 'The rectangle, 2 by 1 at the origin in grey, is first scaled to a 1 by 1 square at the origin in '
                      "orange, then translated by (5, 5) to the chimney A'(6,5), B'(6,6), C'(5,6), D'(5,5) in blue")
    A = Axes(s, 45, 285, 38, (0, 8), (0, 7))
    A.poly(before, GREY, 2, dash='5 4')
    A.poly([(1, 0), (1, 1), (0, 1), (0, 0)], ORANGE, 2.4, '#ffedd5')
    A.poly(after, PIX, 2.4, LIGHT)
    arrow_defs(s)
    arrow(s, A.X(1.05), A.Y(1.05), A.X(4.6), A.Y(4.6))
    A.label((1.1, 1.2), '1. scale: half as long', 40, 6, ORANGE, weight='bold', size=12)
    A.label((3, 3), '2. translate by (5, 5)', 12, 8, PIX, weight='bold', size=12)
    rect_labels(A, after, ["A'", "B'", "C'", "D'"], INK)
    s.save('ssg511-chimney.svg', OUT)


def draw_slope_curve():
    s = Svg(400, 320, 'The cubic Bezier with control points P0(1,3), P1(2,1), P2(4,4), P3(5,3): it leaves P0 going down '
                      'towards P1 with slope -2, passes (3, 2.625), and comes down into P3 from P2 with slope -1')
    A = Axes(s, 40, 275, 52, (0, 6), (0, 5))
    A.poly(SLOPE, GREY, 1.5, close=False, dash='5 4')
    A.poly([cubic(SLOPE, i / 80) for i in range(81)], TRUE, 2.6, close=False)
    for i, (p, dx, dy) in enumerate(zip(SLOPE, (-24, 8, 8, 10), (-8, 14, -6, 2))):
        A.dot(p, INK, 4)
        A.label(p, f'P{i}', dx, dy, INK, size=12, weight='bold')
    A.label((1.5, 2), 'slope -2', -10, 14, GREY, 'end', 12)
    A.label((4.5, 3.5), 'slope -1', 10, -4, GREY, 'start', 12)
    A.dot((3, 2.625), ACCENT)
    A.label((3, 2.625), 'B(1/2)', 6, 18, ACCENT, size=12, weight='bold')
    s.save('ssg511-slope-curve.svg', OUT)


def draw_square():
    unit = {'A': (0, 1), 'B': (0, 0), 'C': (1, 0), 'D': (1, 1)}
    img = square_image()
    for name, answer in (('ssg511-square-question.svg', False), ('ssg511-square.svg', True)):
        s = Svg(550, 330, "The unit square A(0,1), B(0,0), C(1,0), D(1,1) and its image A'B'C'D', a square of side 2 with B' at "
                          "(3, 2) and the side B'A' turned 60 degrees clockwise from the vertical"
                          + ("; A' is (4.732, 3), C' is (4, 0.268) and D' is (5.732, 1.268)" if answer else ''))
        A = Axes(s, 45, 285, 60, (0, 7), (0, 4))
        A.poly([unit[k] for k in 'ABCD'], INK, 2, '#e5e7eb')
        A.poly([img[k] for k in 'ABCD'], PIX, 2.4, LIGHT)
        A.seg((3, 2), (3, 3.6), GREY, 1.5, '5 4')
        arc = [(3 + .55 * math.sin(math.radians(d)), 2 + .55 * math.cos(math.radians(d))) for d in range(0, 61, 4)]
        A.poly(arc, ORANGE, 1.8, close=False)
        A.label((3.35, 2.7), '60°', 0, 0, ORANGE, size=13, weight='bold')
        for k, (dx, dy, an) in {'A': (6, -6, 'start'), 'B': (6, -6, 'start'), 'C': (6, -6, 'start'), 'D': (5, -6, 'start')}.items():
            A.dot(unit[k], INK, 3.5)
            A.label(unit[k], k, dx, dy, INK, an, 12, 'bold')
        for k, (dx, dy, an) in {'A': (0, -10, 'middle'), 'B': (-8, 4, 'end'), 'C': (-10, 4, 'end'), 'D': (8, 4, 'start')}.items():
            A.dot(img[k], PIX, 4)
            A.label(img[k], f"{k}'" + (f' {pt(img[k])}' if answer or k == 'B' else ''), dx, dy, INK, an, 12, 'bold')
        s.save(name, OUT)

    c = tuple((a + b) / 2 for a, b in zip(img['B'], img['D']))
    s = Svg(560, 370, "The square A'B'C'D' in grey, with its centre at (4.366, 1.634), and the same square in blue after moving "
                      'by (-4.366, -1.634): its centre is now the origin and it has not turned or changed size')
    A = Axes(s, 40, 325, 58, (-2, 6), (-2, 3))
    A.seg((-2, 0), (6, 0), GREY, 1)
    A.seg((0, -2), (0, 3), GREY, 1)
    A.poly([img[k] for k in 'ABCD'], GREY, 2, dash='5 4')
    A.poly([(img[k][0] - c[0], img[k][1] - c[1]) for k in 'ABCD'], PIX, 2.4, LIGHT)
    arrow_defs(s)
    arrow(s, A.X(c[0]), A.Y(c[1]), A.X(.08), A.Y(.03))
    A.dot(c, GREY)
    A.label(c, 'centre (4.366, 1.634)', -40, 74, INK, 'end', 12)
    for k, (dx, dy, an) in {'A': (6, -6, 'start'), 'B': (-7, -4, 'end'), 'C': (-7, 12, 'end'), 'D': (7, 14, 'start')}.items():
        p = (img[k][0] - c[0], img[k][1] - c[1])
        A.dot(p, PIX, 4)
        A.label(p, f"{k}''", dx, dy, INK, an, 12, 'bold')
    s.save('ssg511-square-centred.svg', OUT)


def draw_arc():
    s = Svg(420, 420, 'The quarter circle of radius 1 from (0, 1) to (1, 0), green dashes, and the quadratic Bezier with '
                      'control points (0,1), (1,1), (1,0), red. At its middle the Bezier is at (0.75, 0.75), about 0.06 '
                      'outside the circle')
    A = Axes(s, 45, 370, 300, (0, 1), (0, 1))
    A.poly(ARC, GREY, 1.5, close=False, dash='5 4')
    A.poly([(math.sin(math.pi * i / 160), math.cos(math.pi * i / 160)) for i in range(81)], ACCENT, 2.4, close=False, dash='8 5')
    A.poly([quad(ARC, i / 80) for i in range(81)], TRUE, 2.6, close=False)
    A.seg((0, 0), (.75, .75), INK, 1.3, '3 3')
    A.dot((.75, .75), TRUE)
    A.label((.75, .75), 'B(1/2)', 10, -8, TRUE, 'start', 12, 'bold')
    A.label((.36, .36), 'distance 1.0605', 12, 10, INK, size=12)
    for i, p in enumerate(ARC):
        A.dot(p, INK, 4)
        A.label(p, f'P{i}', 8, -8, INK, size=12, weight='bold')
    s.save('ssg511-arc.svg', OUT)


def main():
    draw_two_slopes()
    P = end_conditions((0, 0, 0), (6, 0, 0), (4, 0, 2), (0, 0, 3))
    draw_particle('ssg511-particle-2425.svg', P, split(P, F(1, 2))[0], (0, 5), (0, 3),
                  'The particle from the side, x across and z up: control points P0(0,0), P1(2,0), P2(4,1), P3(4,2); the '
                  'first half, in green, has its own control points (0,0), Q1(1,0), Q2(2,0.25), Q3(2.75,0.625)')
    P = end_conditions((1, 0, 1), (6, 0, 0), (5, 2, 4), (0, 0, 3))
    draw_particle('ssg511-particle-2324.svg', P, split(P, F(1, 2))[0], (0, 6), (0, 5),
                  'The particle from the side, x across and z up: control points P0(1,1), P1(3,1), P2(5,3), P3(5,4); the '
                  'first half, in green, has its own control points (1,1), Q1(2,1), Q2(3,1.5), Q3(3.75,2.125)')
    draw_sphere()
    draw_chimney()
    win, lines = CLIP2
    clip_pic(win, [(k, p, q, cohen_sutherland(p, q, win)[1]) for k, p, q in lines], 'ssg511-clip-2425.svg',
             'The window from (2,2) to (4,4) with two dashed lines; the kept parts in green: P1P2 from (3,3) to (4,2.5), '
             'and P3P4 from (2,2.75) to (4,2.25)', (0, 6), (0, 5), sc=56)
    draw_slope_curve()
    pts, ps, _ = bresenham_trace(1, 1, 2, 8)
    bresenham_with_p(1, 1, 2, 8, 6, 9, 30, 'ssg511-bresenham-1-1-to-2-8.svg',
                     'Bresenham from (1,1) to (2,8), slope 7: y steps every time; p is written beside each row and x moves '
                     'only once, to the pixel outlined in orange, where p was 1', pts, ps, left=40)
    draw_square()
    win, lines = CLIP3
    clip_pic(win, [(k, p, q, cohen_sutherland(p, q, win)[1]) for k, p, q in lines], 'ssg511-clip-2324.svg',
             'The window from (-3,1) to (2,6) with five dashed lines; the kept parts in green: all of AB, CD from (-3, 3.67) '
             'to (-1.6, 6) and EF from (0.6, 6) to (2, 3.67); HG and IJ are rejected', (-7, 6), (0, 8), sc=36)
    draw_arc()
    for name, u in (('ssg511-opengl-2425.svg', USES[0]), ('ssg511-opengl-2324.svg', USES3[1])):
        grid_pic(bresenham_trace(*u)[0], 14, 10, name, f'The window the program should show for the line from ({u[0]},{u[1]}) '
                 f'to ({u[2]},{u[3]}): one square pixel in each column from x = {u[0]} to {u[2]}, rising to the end point',
                 line=((u[0], u[1]), (u[2], u[3])))
    check_mock2()
    check_mock3()
    print('all SSG 511 real-paper mock numbers check out')


if __name__ == '__main__':
    main()
