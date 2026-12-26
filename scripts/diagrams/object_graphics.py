"""Check the numbers of computer-graphics/49 (object-oriented graphics APIs), then draw its pictures.

    python3 scripts/diagrams/object_graphics.py

Run from the vault root. The Python in the lesson is read and compiled for syntax, never run: the car park is worked out again here
with its own code. Output: computer-graphics/images/oogapi-*.svg.
"""
import ast
import math
import re

from calculus_117 import arrow
from mock_kit import BLUE, GREEN, GREY, GRID, INK, ORANGE, RED, SAND, SKY, Pic

OUT = 'computer-graphics/images'
LESSON = 'computer-graphics/49-object-oriented-graphics-apis.md'
CREAM = '#fde68a'


def up(p, *places):
    """Carry a point through places (x, y, degrees), nearest first."""
    for x, y, a in places:
        c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
        p = (x + p[0] * c - p[1] * s, y + p[0] * s + p[1] * c)
    return p


def same(a, b):
    return all(abs(x - y) < 1e-9 for x, y in zip(a, b))


def box(w, h):
    return [(0, 0), (w, 0), (w, h), (0, h)]


def disc(r, n=24):
    return [(r * math.cos(2 * math.pi * i / n), r * math.sin(2 * math.pi * i / n)) for i in range(n)]


def scene(blue=7, angle=90):
    """(colour, corners in the park) of every shape, parents before children."""
    out = []
    for x, c in ((1, 'crimson'), (blue, 'royalblue')):
        out.append((c, [up(p, (x, .4, 0)) for p in box(4, 1.2)]))
        out += [('black', [up(p, (w, 0, 0), (x, .4, 0)) for p in disc(.4)]) for w in (.8, 3.2)]
    out.append(('dimgrey', [up(p, (13, 0, 0)) for p in box(.3, 1.5)]))
    out.append(('orange', [up(p, (0, 1.2, angle), (13, 0, 0)) for p in box(4, .2)]))
    return out


def changes(xs):
    return sum(i == 0 or xs[i - 1] != x for i, x in enumerate(xs))


def check():
    t = open(LESSON, encoding='utf-8').read()
    code = re.findall(r'```python\n(.*?)```', t, re.S)
    for c in code:
        compile(c, 'lesson 49', 'exec')
    park = next(c for c in code if c.startswith('# park.py'))
    show = lambda s: {n.name: ast.dump(n) for n in ast.parse(s).body if isinstance(n, ast.ClassDef)}  # noqa: E731
    whole = show(park)
    for name, body in show(next(c for c in code if c.startswith('class Shape'))).items():   # shown first, then again in the program
        assert whole[name] == body, name
    for line in ('Box(4, 1.2), Disc(0.4)', 'x, 0.4)', '"black", 0.8, 0)', '"black", 3.2, 0)', 'make_car(1, "crimson")', 'make_car(7, "royalblue")', 'Box(0.3, 1.5), "dimgrey", 13, 0', 'Box(4, 0.2), "orange", 0, 1.2, angle=90', 'SvgRenderer(18, 6)'):
        assert line in park, line
    assert (5000 * 32, 10 * 5000 * 32, 5000 * 32 + 640) == (160000, 1600000, 160640) and 2500 * 32 + 20 * 64 == 81280
    assert same(up((0, 0), (3.2, 0, 0), (7, .4, 0)), (10.2, .4)) and same(up((0, 0), (3.2, 0, 0), (9, .4, 0)), (12.2, .4))
    assert same(up((4, 0), (0, 1.2, 90)), (0, 5.2)) and same(up((4, 0), (0, 1.2, 90), (13, 0, 0)), (13, 5.2)) and same(up((4, 0), (0, 1.2, 0), (13, 0, 0)), (17, 1.2))
    assert same(up((3, 4), (6, 1, 0)), (9, 5)) and same(up((7, 0), (5, 2, 90)), (5, 9))
    q = ['red', 'blue', 'red', 'blue', 'black', 'red']
    assert (changes(q), changes(sorted(q))) == (6, 3) and round(6 * .05, 9) == .3 and round(3 * .05, 9) == .15
    m = 'wood glass wood steel wood cloth steel'.split()
    assert (changes(m), changes(sorted(m))) == (7, 4)
    assert round(60 * 40 * 5 - math.pi * 25 * 5, 1) == 11607.3 and round(math.pi * 125, 1) == 392.7
    s = scene()
    assert len(s) == 8 and [c for c, _ in s].count('black') == 4 and '`8 shapes drawn`' in t
    assert all(-1e-9 <= x <= 18 and -1e-9 <= y <= 6 for a in (90, 0) for _, ps in scene(8, a) for x, y in ps)
    a, b = scene(), scene(8, 0)
    assert sum(not all(same(p, q) for p, q in zip(x[1], y[1])) for x, y in zip(a, b)) == 4
    for v in (r'\mathbf{160{,}640 \text{ bytes}}', r'\mathbf{10.2 \text{ m}}', r'\mathbf{12.2}', r'\mathbf{(13,\ 5.2)}', r'\mathbf{(17,\ 1.2)}', r'\mathbf{0.15 \text{ ms}}', r'\mathbf{11{,}607.3 \text{ mm}^3}'):
        assert v in t, v
    print('lesson 49: numbers agree;', len(code), 'pieces of Python compile')


def card(s, x, y, w, head, lines, fill):
    s.rect(x, y, w, 30, fill, INK, 2), s.t(x + w / 2, y + 21, head, size=15)
    s.rect(x, y + 30, w, 12 + 21 * len(lines), '#ffffff', INK, 2)
    for i, l in enumerate(lines):
        s.text(x + 10, y + 50 + 21 * i, l, size=13, anchor='start')


def heap():
    s = Pic(720, 250, 'Loose numbers against objects')
    s.t(140, 26, 'a heap of loose numbers', GREY)
    for i, (x, y, l) in enumerate(((20, 48, 'car_buffer = 7'), (150, 70, 'wheel_count = 24'), (34, 104, 'arm_angle = 90'), (164, 126, 'car2_x = 7'), (24, 160, 'wheel_buffer = 8'), (160, 182, 'arm_layout = 3'))):
        s.rect(x, y, 122, 30, ('#f1f5f9', '#fef3c7', '#fee2e2')[i % 3], GREY, 1.4), s.text(x + 61, y + 20, l, size=13)
    arrow(s, 304, 130, 346, 130, INK, 2.6)
    s.t(532, 26, 'three objects', GREY)
    card(s, 364, 60, 108, 'Car', ['place', 'colour', 'draw()'], SKY), card(s, 484, 60, 108, 'Wheel', ['place', 'colour', 'draw()'], SAND), card(s, 604, 60, 108, 'Arm', ['place', 'angle', 'draw()'], CREAM)
    s.save('oogapi-heap.svg', OUT)


def classes():
    s = Pic(720, 290, 'Renderer, node, mesh and material')
    card(s, 20, 90, 150, 'Renderer', ['window', 'render(scene)'], '#e5e7eb'), card(s, 280, 70, 170, 'Node', ['place', 'mesh', 'material', 'children', 'draw()'], SKY)
    card(s, 550, 24, 150, 'Mesh', ['buffer, layout', 'draw()'], CREAM), card(s, 550, 170, 150, 'Material', ['shaders, colour', 'use()'], '#dcfce7')
    arrow(s, 170, 130, 276, 130, INK, 2.4), s.t(223, 120, 'draws', GREY, 13)
    arrow(s, 450, 130, 546, 70, INK, 2.4), arrow(s, 450, 156, 546, 210, INK, 2.4), s.t(490, 82, 'points to', GREY, 13), s.t(486, 206, 'points to', GREY, 13)
    s.line(330, 217, 330, 256, INK, 2.4), s.line(330, 256, 400, 256, INK, 2.4), arrow(s, 400, 256, 400, 221, INK, 2.4), s.t(365, 276, 'children are nodes too', GREY, 13)
    s.save('oogapi-classes.svg', OUT)


def shared():
    s = Pic(720, 260, 'Copies against one shared mesh')
    for ox, head in ((10, 'ten copies: 1,600,000 bytes'), (370, 'one shared mesh: 160,640 bytes')):
        s.t(ox + 165, 26, head)
        for i in range(3):
            x = ox + 114 * i
            s.rect(x, 48, 100, 40, SKY, INK, 2), s.t(x + 50, 73, f'car {i + 1}')
    for i in range(3):
        x = 10 + 114 * i
        arrow(s, x + 50, 88, x + 50, 134, INK, 2.2), s.rect(x, 138, 100, 74, CREAM, INK, 2), s.t(x + 50, 180, 'mesh')
        arrow(s, 420 + 114 * i, 88, 510 + 24 * i, 134, INK, 2.2)
    s.rect(484, 138, 100, 74, CREAM, INK, 2), s.t(534, 180, 'mesh')
    s.text(174, 240, '… and seven more', size=13, color=GREY), s.text(534, 240, 'the other seven point here too', size=13, color=GREY)
    s.save('oogapi-shared.svg', OUT)


def poly():
    s = Pic(720, 230, 'Two shapes answer the same call')
    b = [(40 + 34 * x, 110 - 34 * y) for x, y in box(4, 1.2)]
    d = [(108 + 34 * x, 174 - 34 * y) for x, y in disc(1.1)]
    s.poly(b, '#bfdbfe', INK, 2), s.poly(d, '#e5e7eb', INK, 2)
    for p in b:
        s.circle(*p, 5, RED)
    for p in d:
        s.circle(*p, 2.8, RED)
    s.t(196, 95, 'Box', size=15, anchor='start'), s.t(160, 180, 'Disc', size=15, anchor='start')
    for y, n in ((90, '4 points'), (174, '24 points')):
        arrow(s, 236, y, 470, 122 if y < 100 else 144, INK, 2.2), s.t(352, 88 if y < 100 else 186, n, RED, 14)
    s.rect(474, 96, 200, 74, '#dcfce7', INK, 2), s.t(574, 128, 'Renderer', size=16), s.text(574, 150, 'shape.corners()', size=14)
    s.save('oogapi-poly.svg', OUT)


def tree():
    s = Pic(700, 260, 'The scene graph of the car park')
    N = {'park': (350, 34, '#e5e7eb', ''), 'red car': (130, 122, '#fecaca', '(1, 0.4)'), 'blue car': (370, 122, '#bfdbfe', '(7, 0.4)'), 'post': (590, 122, SAND, '(13, 0)'), 'wheel': (70, 212, '#ffffff', '(0.8, 0)'), 'wheel ': (190, 212, '#ffffff', '(3.2, 0)'),
         'wheel  ': (310, 212, '#ffffff', '(0.8, 0)'), 'wheel   ': (430, 212, '#ffffff', '(3.2, 0)'), 'arm': (590, 212, CREAM, '(0, 1.2), 90°')}
    for a, b in (('park', 'red car'), ('park', 'blue car'), ('park', 'post'), ('red car', 'wheel'), ('red car', 'wheel '), ('blue car', 'wheel  '), ('blue car', 'wheel   '), ('post', 'arm')):
        s.line(N[a][0], N[a][1] + 22, N[b][0], N[b][1] - 22, INK, 2)
    for k, (x, y, c, p) in N.items():
        s.rect(x - 53, y - 22, 106, 44, c, INK, 2), s.t(x, y - 1 if p else y + 5, k.strip(), size=14.5)
        if p:
            s.text(x, y + 15, p, size=12.5, color=ORANGE if False else INK)
    s.save('oogapi-tree.svg', OUT)


def wheel():
    s = Pic(680, 270, 'The wheel follows the car')
    k = 44
    for row, x0, n in ((110, 7, 'before'), (232, 9, 'after')):
        X = lambda v: 40 + (v - 6) * k * 1.6  # noqa: E731
        s.line(30, row, 660, row, GREY, 2)
        s.rect(X(x0), row - 60, 4 * k * 1.6, 42, '#93c5fd', INK, 2)
        for w in (.8, 3.2):
            s.circle(X(x0 + w), row - 18, 17, INK), s.circle(X(x0 + w), row - 18, 4, '#ffffff')
        s.line(X(x0), row - 72, X(x0 + 3.2), row - 72, ORANGE, 2.2), s.line(X(x0), row - 78, X(x0), row - 66, ORANGE, 2.2), s.line(X(x0 + 3.2), row - 78, X(x0 + 3.2), row - 66, ORANGE, 2.2)
        s.t(X(x0 + 1.6), row - 80, '3.2 on the car', ORANGE, 13.5)
        s.t(X(x0), row + 18, f'x = {x0}', BLUE, 14), s.t(X(x0 + 3.2), row + 18, f'x = {x0 + 3.2:g}', RED, 14), s.t(36, row - 40, n, GREY, 14, 'start')
    s.save('oogapi-wheel.svg', OUT)


def barrier():
    s = Pic(560, 330, 'The barrier up and down')
    X, Y = (lambda v: 90 + (v - 12) * 66), (lambda v: 290 - v * 48)
    s.line(20, Y(0), 540, Y(0), GREY, 2)
    P = lambda ps: [(X(x), Y(y)) for x, y in ps]  # noqa: E731
    s.poly(P([up(p, (13, 0, 0)) for p in box(.3, 1.5)]), '#94a3b8', INK, 2)
    s.poly(P([up(p, (0, 1.2, 0), (13, 0, 0)) for p in box(4, .2)]), '#fed7aa', ORANGE, 1.6, .7)
    s.poly(P([up(p, (0, 1.2, 90), (13, 0, 0)) for p in box(4, .2)]), '#fb923c', INK, 2)
    s.path('M ' + ' L '.join('%.1f %.1f' % (X(a), Y(b)) for a, b in (up((2.2, 0), (0, 1.2, d), (13, 0, 0)) for d in range(4, 87, 4))), GREY, 2, dash='5 4')
    s.t(X(14.9), Y(3.1), '90°', GREY, 15)
    for p, l, dx, dy, a in (((13, 1.2), 'hinge (13, 1.2)', -14, 5, 'end'), ((13, 5.2), 'tip (13, 5.2)', 12, 3, 'start'), ((17, 1.2), 'tip (17, 1.2)', 0, 28, 'middle')):
        s.circle(X(p[0]), Y(p[1]), 5.5, RED)
        if a == 'end':
            s.t(X(p[0]) - 12, Y(p[1]) - 6, 'hinge', INK, 14, 'end'), s.t(X(p[0]) - 12, Y(p[1]) + 12, '(13, 1.2)', INK, 14, 'end')
        else:
            s.t(X(p[0]) + dx, Y(p[1]) + dy, l, INK, 14, a)
    s.save('oogapi-barrier.svg', OUT)


def park(name, blue, angle):
    s = Pic(720, 252, 'The car park')
    fill = {'crimson': '#dc143c', 'royalblue': '#4169e1', 'black': '#000000', 'dimgrey': '#696969', 'orange': '#ffa500'}
    for c, ps in scene(blue, angle):
        s.poly([(40 * x, 246 - 40 * y) for x, y in ps], fill[c], fill[c], .5)
    s.save(name, OUT)


def sort():
    s = Pic(700, 220, 'Sorting by material')
    q = [('sign', 'red'), ('car', 'blue'), ('sign', 'red'), ('car', 'blue'), ('wheel', 'black'), ('sign', 'red')]
    order = {'red': 0, 'blue': 1, 'black': 2}
    for y, head, items in ((44, 'order of the tree', q), (144, 'sorted by material', sorted(q, key=lambda i: order[i[1]]))):
        cs = [c for _, c in items]
        s.t(14, y - 12, f'{head}: {changes(cs)} changes', INK, 14.5, 'start')
        for i, (n, c) in enumerate(items):
            x = 26 + 112 * i
            s.rect(x, y + 6, 96, 40, {'red': '#ef4444', 'blue': '#3b82f6', 'black': '#1f2937'}[c], INK, 1.6), s.t(x + 48, y + 31, n, '#ffffff')
            if i == 0 or cs[i - 1] != c:
                s.line(x - 8, y, x - 8, y + 52, ORANGE, 4)
    s.t(690, 212, 'an orange bar is a change', ORANGE, 13, 'end')
    s.save('oogapi-sort.svg', OUT)


def plate():
    s = Pic(560, 270, 'A plate with a hole')
    I = lambda x, y, z: (70 + 4.6 * x + 2.6 * y, 210 - 2.6 * y - 4.6 * z)  # noqa: E731
    top = [I(0, 0, 5), I(60, 0, 5), I(60, 40, 5), I(0, 40, 5)]
    s.poly([I(0, 0, 0), I(60, 0, 0), I(60, 0, 5), I(0, 0, 5)], '#94a3b8'), s.poly([I(60, 0, 0), I(60, 40, 0), I(60, 40, 5), I(60, 0, 5)], '#64748b'), s.poly(top, '#cbd5e1')
    ring = lambda z: [I(30 + 5 * math.cos(a / 20 * math.pi), 20 + 5 * math.sin(a / 20 * math.pi), z) for a in range(40)]  # noqa: E731
    s.poly(ring(5), '#ffffff', INK, 2)
    c = I(30, 20, 5)
    s.line(c[0] + 16, c[1] - 8, 330, 62, INK, 1.4), s.t(336, 60, 'hole 10 across', INK, 14, 'start')
    s.t((I(0, 0, 0)[0] + I(60, 0, 0)[0]) / 2, 234, '60 mm', INK, 14), s.t(I(60, 20, 0)[0] + 12, I(60, 20, 0)[1] + 10, '40 mm', INK, 14, 'start'), s.t(60, 204, '5 mm', INK, 14, 'end')
    s.save('oogapi-plate.svg', OUT)


if __name__ == '__main__':
    check()
    for f in (heap, classes, shared, poly, tree, wheel, barrier, sort, plate):
        f()
    park('oogapi-park.svg', 7, 90), park('oogapi-park2.svg', 8, 0)
