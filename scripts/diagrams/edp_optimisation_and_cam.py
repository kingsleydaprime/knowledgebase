"""Draw and check the pictures for two engineering design lessons:
22 Multi-Objective Design Optimisation (mo-*.svg) and 29 CAM Programming (cam-*.svg).

    python3 scripts/diagrams/edp_optimisation_and_cam.py      # run from the vault root

Every number in the two lessons is worked out here with asserts before anything is drawn.
The G-code is read out of lesson 29 itself and followed move by move, so the printed
program, its picture and its cutting time can't disagree.
Output: engineering-design-and-prototyping/images/*.svg.
"""
import math
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from svgkit import INK, GRID, PIX, FONT, Svg, save_dot  # noqa: E402

SUBJECT = 'engineering-design-and-prototyping'
OUT = os.path.join(SUBJECT, 'images')
ORANGE, GREEN, RED, GREY, METAL = '#f59e0b', '#059669', '#dc2626', '#6b7280', '#cbd5e1'


def close(a, b, tol=1e-3):
    return abs(a - b) <= tol


# ---------- lesson 22: numbers ----------

def shelf(t, density=700, stiffness=10e9):
    """Mass (kg) and sag (mm) of a 600 x 300 mm shelf t mm thick, on its two ends, under 60 N spread evenly."""
    length, width, load, t = 0.6, 0.3, 60, t / 1000
    inertia = width * t ** 3 / 12
    return density * length * width * t, 5 * load * length ** 3 / (384 * stiffness * inertia) * 1000


def front(points, better):
    """Names that no other point dominates. better: one of 'low'/'high' per goal."""
    sign = [1 if b == 'low' else -1 for b in better]
    pts = {k: [s * v for s, v in zip(sign, p)] for k, p in points.items()}

    def dominates(a, b):
        return all(x <= y for x, y in zip(a, b)) and any(x < y for x, y in zip(a, b))
    return [k for k in pts if not any(dominates(pts[o], pts[k]) for o in pts if o != k)]


MDF = dict(density=750, stiffness=3e9)
SHELVES = {k: tuple(round(v, 1) for v in shelf(t, **m)) for k, t, m in
           [('A', 6, {}), ('B', 8, {}), ('C', 10, {}), ('D', 12, {}), ('E', 12, MDF), ('F', 9, MDF)]}
LAMPS = {'P': (6000, 4), 'Q': (8000, 7), 'R': (9000, 6), 'S': (12000, 10), 'T': (14000, 10)}
STANDS = {'J': (12000, 14, 2.9), 'K': (14500, 11, 2.2), 'L': (19000, 13, 1.6), 'M': (9000, 7, 2.0)}
PUMPS = {'V': (2, 9), 'W': (4, 5), 'X': (5, 6), 'Y': (7, 3), 'Z': (8, 3)}


def totals(w_mass, w_sag):
    left = {k: SHELVES[k] for k in 'BCD'}
    lo = [min(p[i] for p in left.values()) for i in (0, 1)]
    hi = [max(p[i] for p in left.values()) for i in (0, 1)]
    return {k: (w_mass * (p[0] - lo[0]) / (hi[0] - lo[0]), w_sag * (p[1] - lo[1]) / (hi[1] - lo[1]))
            for k, p in left.items()}


def stands_left():
    return [k for k, (cost, holds, _) in STANDS.items() if cost <= 15000 and holds >= 10]


def check_optimisation():
    for t in range(5, 15):                                 # the two formulas the lesson prints
        m, d = shelf(t)
        assert close(m, 0.126 * t) and close(d, 675 / t ** 3)
    assert close(shelf(10)[0], 1.26) and close(shelf(10)[1], 0.675)
    assert SHELVES == {'A': (0.8, 3.1), 'B': (1.0, 1.3), 'C': (1.3, 0.7), 'D': (1.5, 0.4),
                       'E': (1.6, 1.3), 'F': (1.2, 3.1)}, SHELVES
    assert front(SHELVES, ['low', 'low']) == ['A', 'B', 'C', 'D']
    assert [k for k, p in SHELVES.items() if p[1] <= 2 and k in 'ABCD'] == ['B', 'C', 'D']
    even, light = totals(0.5, 0.5), totals(0.8, 0.2)
    assert close(even['C'][0], 0.3) and close(even['C'][1], 0.1667)
    assert [round(sum(even[k]), 3) for k in 'BCD'] == [0.5, 0.467, 0.5]
    assert [round(sum(light[k]), 3) for k in 'BCD'] == [0.2, 0.547, 0.8]
    assert front(LAMPS, ['low', 'high']) == ['P', 'Q', 'S']
    assert stands_left() == ['J', 'K'] and min(stands_left(), key=lambda k: STANDS[k][2]) == 'K'
    # quizzes
    assert 1000 / 5 ** 3 == 8
    assert front({1: (2000, 300), 2: (3000, 200), 3: (3500, 250), 4: (5000, 120)}, ['low', 'low']) == [1, 2, 4]
    assert close((6000 - 4000) / (9000 - 4000), 0.4) and close(0.7 * 0.2 + 0.3 * 0.9, 0.41)
    fans = {'A': (28000, 55, 12), 'B': (25000, 48, 8), 'C': (36000, 40, 14), 'D': (22000, 45, 6)}
    ok = [k for k, f in fans.items() if f[0] <= 30000 and f[1] <= 50]
    assert ok == ['B', 'D'] and max(ok, key=lambda k: fans[k][2]) == 'B'
    assert front(PUMPS, ['low', 'low']) == ['V', 'W', 'Y']


# ---------- lesson 29: numbers and the G-code ----------

PLATE = (60, 40, 5)
HOLE = (30, 20)
R = 3                                                      # cutter radius


def spindle(v, d):
    return 1000 * v / (math.pi * d)


def offset(w, h, r):
    """Corners of the path round the outside, clockwise from bottom left."""
    return [(-r, -r), (-r, h + r), (w + r, h + r), (w + r, -r)]


def lesson_programs():
    text = open(os.path.join(SUBJECT, '29-cam-programming.md'), encoding='utf-8').read()
    return re.findall(r'```gcode\n(.*?)```', text, re.S)


def follow(program):
    """Run a program: returns [(code, from, to, feed)] and the settings it used."""
    pos, feed, code, moves, seen = {'X': 0.0, 'Y': 0.0, 'Z': 50.0}, None, None, [], {}
    for line in program.splitlines():
        words = re.findall(r'([GMXYZFSR])(-?[\d.]+)', re.sub(r'\(.*?\)', '', line))
        target = dict(pos)
        for letter, num in words:
            if letter == 'G' and num in ('0', '1', '2', '3'):
                code = 'G' + num
            elif letter in 'GM':
                seen[letter + num] = True
            elif letter == 'F':
                feed = float(num)
            elif letter == 'S':
                seen['S'] = float(num)
            elif letter in 'XYZ':
                target[letter] = float(num)
        if target != pos:
            moves.append((code, tuple(pos.values()), tuple(target.values()), feed))
            pos = target
    return moves, seen


def check_cam():
    assert round(spindle(200, 6), -1) == 10610 and round(200000 / 18.85) == 10610
    assert round(spindle(25, 12)) == 663 and round(25000 / 37.70) == 663
    assert close(0.05 * 2 * 10600, 1060)
    assert offset(60, 40, R) == [(-3, -3), (-3, 43), (63, 43), (63, -3)]
    program, arc = lesson_programs()
    moves, seen = follow(program)
    assert seen == {'G21': True, 'G90': True, 'S': 10600.0, 'M3': True, 'M5': True, 'M30': True}, seen
    cuts = [m for m in moves if m[0] == 'G1']
    for code, a, b, _ in moves:                            # no fast sideways move below the top of the metal
        if code == 'G0' and a[:2] != b[:2]:
            assert a[2] > 0 and b[2] > 0, (a, b)
    # the fast move to the corner ends in the air; the cutter then goes down outside the plate
    side = [m for m in cuts if m[1][:2] != m[2][:2]]
    down = [m for m in cuts if m[1][:2] == m[2][:2]]
    assert all(m[3] == 1060 for m in side) and all(m[3] == 100 for m in down)
    depths = sorted({m[1][2] for m in side}, reverse=True)
    assert depths == [-2, -4, -5.2] and len(depths) == math.ceil(5.2 / 2) == 3
    corners = offset(60, 40, R)
    for i, depth in enumerate(depths):
        ring = side[4 * i:4 * i + 4]
        assert [m[1][:2] for m in ring] == corners and ring[-1][2][:2] == corners[0]
    length = sum(math.dist(m[1], m[2]) for m in side)
    assert length == 672 and 2 * (66 + 46) == 224
    assert close(length / 1060, 0.634) and round(length / 1060 * 60) == 38
    assert down[0][2] == (30, 20, -5.2)                     # the hole, first
    # the rounded corner: both ends are 13 mm from the centre (10, 30)
    assert 'G2 X10 Y43 R13' in arc and math.dist((-3, 30), (10, 30)) == math.dist((10, 43), (10, 30)) == 13
    # quizzes and practice
    assert close(spindle(100, 10), 3183.0989) and close(0.1 * 4 * 1500, 600) and close(0.03 * 2 * 24000, 1440)
    assert spindle(500, 3) > 53000 and offset(8, 5, 1) == [(-1, -1), (-1, 6), (9, 6), (9, -1)]
    assert math.ceil(7 / 2) == 4 and 300 * 4 / 800 == 1.5
    assert offset(80, 50, R)[2] == (83, 53) and math.ceil(3.2 / 2) == 2 and 2 * (86 + 56) == 284
    assert close(284 * 2 / 1060, 0.536) and round(284 * 2 / 1060 * 60) == 32
    return moves


# ---------- drawing helpers ----------

def arrow(s, x1, y1, x2, y2, color=INK, width=1.5, dash=None, head=8):
    s.line(x1, y1, x2, y2, color, width, dash)
    a = math.atan2(y2 - y1, x2 - x1)
    pts = [(x2 - head * math.cos(a + k), y2 - head * math.sin(a + k)) for k in (0.45, -0.45)]
    s.path(f'M {x2:.1f} {y2:.1f} L {pts[0][0]:.1f} {pts[0][1]:.1f} L {pts[1][0]:.1f} {pts[1][1]:.1f} Z',
           color, 1, fill=color)


def dim(s, x1, y1, x2, y2, label, dx=0, dy=-7, color=GREY):
    arrow(s, (x1 + x2) / 2, (y1 + y2) / 2, x2, y2, color, 1.2, head=7)
    arrow(s, (x1 + x2) / 2, (y1 + y2) / 2, x1, y1, color, 1.2, head=7)
    s.text((x1 + x2) / 2 + dx, (y1 + y2) / 2 + dy, label, size=13, color=INK)


def up_text(s, x, y, text, size=13):
    s.add(f'<text x="{x}" y="{y}" font-size="{size}" fill="{INK}" text-anchor="middle" '
          f'font-family="system-ui, sans-serif" transform="rotate(-90 {x} {y})">{text}</text>')


def scatter(name, title, pts, goals, xr, yr, xt, yt, xl, yl, fx=str, fy=str, labels=None):
    W, H, x0, y0, w, h = 560, 400, 70, 25, 460, 310
    s = Svg(W, H, title)

    def P(x, y):
        return x0 + (x - xr[0]) / (xr[1] - xr[0]) * w, y0 + h - (y - yr[0]) / (yr[1] - yr[0]) * h
    for x in xt:
        s.line(*P(x, yr[0]), *P(x, yr[1]), GRID, 1)
        s.text(P(x, 0)[0], y0 + h + 18, fx(x), size=12)
    for y in yt:
        s.line(*P(xr[0], y), *P(xr[1], y), GRID, 1)
        s.text(x0 - 8, P(0, y)[1] + 4, fy(y), size=12, anchor='end')
    s.line(x0, y0, x0, y0 + h)
    s.line(x0, y0 + h, x0 + w, y0 + h)
    s.text(x0 + w / 2, H - 14, xl, size=13)
    up_text(s, 20, y0 + h / 2, yl)
    cy = y0 + h - 14 if goals[1] == 'low' else y0 + 20
    s.rect(x0 + 6, cy - 14, 92, 20, '#d1fae5', GREEN)
    s.text(x0 + 52, cy, 'good corner', size=12, color=GREEN, weight='bold')
    keep = sorted(front(pts, goals), key=lambda k: pts[k][0])
    s.path('M ' + ' L '.join('%.1f %.1f' % P(*pts[k]) for k in keep), PIX, 2.5)
    for k, p in pts.items():
        on = k in keep
        s.circle(*P(*p), 7, PIX if on else '#9ca3af', INK)
        dx, dy = (labels or {}).get(k, (13, -9))
        s.text(P(*p)[0] + dx, P(*p)[1] + dy, k, size=15, weight='bold', color=INK if on else GREY)
    s.text(x0 + w - 4, y0 + 14, 'blue: on the front', size=12, color=PIX, anchor='end')
    s.text(x0 + w - 4, y0 + 31, 'grey: dominated', size=12, color=GREY, anchor='end')
    s.save(name, OUT)


# ---------- lesson 22: pictures ----------

def trade_off():
    W, H, x0, y0, w, h = 560, 370, 60, 30, 440, 270
    s = Svg(W, H, 'Shelf thickness from 5 to 14 mm across: the mass rises in a straight line from 0.63 to 1.76 kg '
                  'while the sag falls in a curve from 5.4 to 0.25 mm')

    def P(t, share):
        return x0 + (t - 5) / 9 * w, y0 + h - share * h
    s.line(x0, y0, x0, y0 + h)
    s.line(x0, y0 + h, x0 + w, y0 + h)
    for t in range(5, 15):
        s.line(P(t, 0)[0], y0 + h, P(t, 0)[0], y0 + h + 5)
        s.text(P(t, 0)[0], y0 + h + 20, t, size=12)
    for i, top, color in ((0, 2.0, PIX), (1, 6.0, ORANGE)):
        pts = [P(5 + k / 20, shelf(5 + k / 20)[i] / top) for k in range(181)]
        s.path('M ' + ' L '.join(f'{x:.1f} {y:.1f}' for x, y in pts), color, 3)
    s.text(P(12.6, 0)[0], P(0, 0.9)[1], 'mass goes up', size=14, color=PIX, weight='bold')
    s.text(P(6.1, 0)[0], P(0, 0.72)[1], 'sag comes down', size=14, color='#b45309', weight='bold', anchor='start')
    s.text(x0 + w / 2, H - 14, 'thickness of the shelf (mm)', size=13)
    up_text(s, 30, y0 + h / 2, 'more →')
    s.save('mo-trade-off.svg', OUT)


def shelf_picture():
    s = Svg(560, 260, 'A shelf resting on two supports with four books on top; t is its thickness and d is how far its '
                      'middle bends down; it is 600 mm long')
    L, Rr, y, t, d = 90, 470, 120, 22, 26
    for x in (L, Rr - 24):
        s.rect(x, y + t, 24, 70, '#e5e7eb', INK)
    for i, c in enumerate(['#93c5fd', '#fca5a5', '#86efac', '#fcd34d']):
        s.rect(200 + i * 40, y - 52 + d * 0.7, 36, 56, c, INK)
    mid = (L + Rr) / 2
    s.path(f'M {L} {y} Q {mid} {y + 2 * d} {Rr} {y} L {Rr} {y + t} Q {mid} {y + t + 2 * d} {L} {y + t} Z',
           INK, 1.5, fill='#fde68a')
    s.line(L, y + t, Rr, y + t, GREY, 1.2, '5 4')
    arrow(s, mid, y + t + d + 26, mid, y + t + d + 1, RED, 2)
    arrow(s, mid, y + t - 0, mid, y + t + d, RED, 2)
    s.text(mid + 12, y + t + d + 22, 'd: how far it bends (sag)', size=13, color=RED, anchor='start')
    arrow(s, 52, y - 16, 52, y, INK)
    arrow(s, 52, y + t + 16, 52, y + t, INK)
    s.line(44, y, L, y, GREY, 1)
    s.line(44, y + t, L, y + t, GREY, 1)
    s.text(38, y + 16, 't', size=16, weight='bold')
    dim(s, L, 232, Rr, 232, '600 mm')
    s.text(280, 36, '6 kg of books', size=13)
    s.save('mo-shelf.svg', OUT)


def weighted_bars():
    s = Svg(560, 330, 'Weighted totals with equal weights: B 0.5, all from sag; C 0.467, from 0.3 mass and 0.167 sag; '
                      'D 0.5, all from mass')
    data = totals(0.5, 0.5)
    x0, base, scale = 60, 270, 400
    for v in (0, 0.1, 0.2, 0.3, 0.4, 0.5):
        s.line(x0, base - v * scale, 530, base - v * scale, GRID, 1)
        s.text(x0 - 8, base - v * scale + 4, v, size=12, anchor='end')
    for i, k in enumerate('BCD'):
        x, (m, d) = 105 + i * 145, data[k]
        s.rect(x, base - m * scale, 90, m * scale, PIX, INK)
        s.rect(x, base - (m + d) * scale, 90, d * scale, ORANGE, INK)
        for v, y in ((m, base - m * scale / 2), (d, base - (m + d / 2) * scale)):
            if v:
                s.text(x + 45, y + 5, f'{v:.3g}', size=13, color='#ffffff' if v == m else INK, weight='bold')
        s.text(x + 45, base - (m + d) * scale - 8, f'total {m + d:.3g}', size=14, weight='bold',
               color=GREEN if k == 'C' else INK)
        s.text(x + 45, base + 20, f'Shelf {k}' + (' (lowest)' if k == 'C' else ''), size=13)
    for x, c, label in ((170, PIX, 'from mass'), (310, ORANGE, 'from sag')):
        s.rect(x, 304, 14, 14, c, INK)
        s.text(x + 20, 316, label, size=12, anchor='start')
    s.save('mo-weighted-totals.svg', OUT)


def limits():
    s = Svg(560, 260, 'Masses of four stands: J 2.9 kg and K 2.2 kg keep both limits; L 1.6 kg is over the cost limit and '
                      'M 2.0 kg cannot hold 10 kg; K is the lightest one left')
    left = stands_left()
    why = {'L': 'out: costs ₦19,000', 'M': 'out: holds only 7 kg'}
    for i, (k, (_, _, m)) in enumerate(STANDS.items()):
        y, ok = 30 + i * 50, k in left
        s.text(30, y + 22, k, size=16, weight='bold', color=INK if ok else GREY)
        s.rect(55, y, m * 100, 32, (GREEN if k == 'K' else PIX) if ok else '#e5e7eb', INK if ok else '#9ca3af')
        s.text(55 + m * 50, y + 21, f'{m} kg', size=13, color='#ffffff' if ok else GREY, weight='bold')
        note = why.get(k, 'lightest one left' if k == 'K' else 'keeps both limits')
        s.text(55 + m * 100 + 10, y + 21, note, size=13, anchor='start', color=INK if ok else RED)
    s.text(280, 246, 'mass of each stand (shorter is better)', size=13)
    s.save('mo-limits.svg', OUT)


def boxes(name, title, items, extra, rankdir):
    body = '\n'.join(f'n{i} [label="{t}", fillcolor="{c}"];' for i, (t, c) in enumerate(items))
    save_dot(f'digraph {{ bgcolor="white"; pad=0.25; rankdir={rankdir}; nodesep=0.35; ranksep=0.4;\n'
             f'node [fontname="{FONT}", fontsize=14, shape=box, style="rounded,filled", color="{INK}"];\n'
             f'edge [fontname="{FONT}", fontsize=12, color="{INK}"];\n{body}\n{extra}\n}}', name, title, OUT)


def loop():
    boxes('mo-loop.svg', 'A loop: pick the values, rebuild the CAD model, simulate, compare and keep the best, then back to '
          'picking values; when finished it gives the Pareto front',
          [('1. Pick the values', '#fef3c7'), ('2. Rebuild the\\nCAD model', '#dbeafe'), ('3. Simulate', '#dbeafe'),
           ('4. Compare, and\\nkeep the best', '#fef3c7'), ('Pareto front', '#d1fae5')],
          'n0->n1->n2->n3; n3->n0 [label="  try new values", color="#f59e0b", constraint=false]; '
          'n3->n4 [label="  finished"];', 'TB')


# ---------- lesson 29: pictures ----------

class Plan:
    """A view from above in mm, drawn with y going up."""
    def __init__(self, title, W=560, H=420, k=6.2, x0=95, y0=335):
        self.s, self.k, self.x0, self.y0 = Svg(W, H, title), k, x0, y0

    def P(self, x, y):
        return self.x0 + x * self.k, self.y0 - y * self.k

    def plate(self, hole=True, name=True):
        x, y = self.P(0, 40)
        self.s.rect(x, y, 60 * self.k, 40 * self.k, METAL, INK, 1.8)
        if hole:
            self.s.circle(*self.P(*HOLE), 3 * self.k, '#ffffff', INK)
        if name:
            self.s.text(*self.P(49, 8), 'the plate', size=13, color=GREY)

    def dot(self, x, y, label, dx, dy, anchor='start', color=INK):
        self.s.circle(*self.P(x, y), 4, color)
        px, py = self.P(x, y)
        self.s.text(px + dx, py + dy, label, size=13, color=color, anchor=anchor, weight='bold')


def plate_picture():
    p = Plan('The hinge plate from above: 60 mm by 40 mm, zero at the bottom left corner, and a 6 mm hole at X30 Y20')
    p.plate(name=False)
    p.dot(0, 0, 'zero: X0 Y0', -4, 22, 'middle', RED)
    p.dot(30, 20, 'X30 Y20', 26, 5)
    dim(p.s, *p.P(0, 44), *p.P(60, 44), '60 mm')
    dim(p.s, *p.P(64, 0), *p.P(64, 40), '40 mm', dx=30, dy=4)
    p.s.text(*p.P(30, 12), 'hole 6 mm wide', size=13)
    arrow(p.s, *p.P(14, -7), *p.P(28, -7), PIX, 2.5)
    p.s.text(*p.P(33, -7.7), 'X', size=15, color=PIX, weight='bold')
    arrow(p.s, *p.P(-7, 10), *p.P(-7, 24), GREEN, 2.5)
    p.s.text(*p.P(-7, 27), 'Y', size=15, color=GREEN, weight='bold')
    p.s.save('cam-plate.svg', OUT)


def steps():
    c = ['#d1fae5'] + ['#dbeafe'] * 5 + ['#fef3c7']
    names = ['1. CAD model', '2. Set up the job', '3. Choose the tool', '4. Choose the operations', '5. Simulate',
             '6. Post-process to G-code', '7. Cut and measure']
    boxes('cam-steps.svg', 'The seven steps from CAD model to finished part, with an arrow from simulate back to choosing '
          'the operations', list(zip(names, c)),
          'n0->n1->n2->n3->n4->n5->n6; n4->n3 [label="  a crash? fix it", color="#f59e0b", constraint=false];', 'TB')


def spindle_picture():
    s = Svg(560, 270, 'A 6 mm cutter from above and its edge unrolled into a line 18.85 mm long, the distance a tooth '
                      'travels in one turn')
    k = 17
    s.circle(95, 110, 3 * k, METAL, INK)
    dim(s, 95 - 3 * k, 110, 95 + 3 * k, 110, 'D = 6 mm')
    s.path('M 60 42 A 76 76 0 0 1 130 42', PIX, 2.5)
    arrow(s, 126, 40, 134, 45, PIX, 2)
    s.text(95, 22, 'spins', size=13, color=PIX)
    s.text(95, 190, 'the cutter from above', size=13)
    length = math.pi * 6 * k
    s.line(200, 110, 200 + length, 110, PIX, 5)
    s.line(200, 100, 200, 120)
    s.line(200 + length, 100, 200 + length, 120)
    s.text(200 + length / 2, 92, 'one turn, rolled out straight', size=13)
    s.text(200 + length / 2, 138, 'π × D = 3.1416 × 6 = 18.85 mm', size=14, weight='bold')
    s.text(280, 235, '200 metres = 200,000 mm, so it needs 200,000 ÷ 18.85 ≈ 10,610 turns every minute', size=13)
    s.save('cam-spindle.svg', OUT)


def feed_picture():
    s = Svg(560, 270, 'A two-tooth cutter moving right; each tooth takes a slice 0.05 mm thick, so one turn moves the '
                      'cutter 0.1 mm')
    s.rect(230, 60, 290, 130, METAL, INK)
    cx, cy, r = 190, 125, 62
    for i, c in ((2, '#fde68a'), (1, '#fdba74')):          # the next two slices, widened so they can be seen
        x = cx + i * 24
        s.add(f'<path d="M {x} {cy - r} A {r} {r} 0 0 1 {x} {cy + r} L {x - 24} {cy + r} A {r} {r} 0 0 0 {x - 24} {cy - r} Z" '
              f'fill="{c}" stroke="{INK}"/>')
    s.circle(cx, cy, r, '#ffffff', INK)
    s.line(cx, cy - r, cx, cy + r, INK, 3)
    for y in (cy - r, cy + r):
        s.circle(cx, y, 6, RED, INK)
    s.text(cx - 12, cy + 5, '2 teeth', size=13, anchor='end')
    arrow(s, 60, 30, 170, 30, PIX, 3)
    s.text(180, 35, 'the cutter moves this way', size=13, color=PIX, anchor='start')
    s.line(cx + r + 12, cy, 330, cy - 18, INK, 1)
    s.text(335, cy - 16, 'tooth 1 takes 0.05 mm', size=13, anchor='start')
    s.line(cx + r + 36, cy + 14, 330, cy + 22, INK, 1)
    s.text(335, cy + 27, 'tooth 2 takes 0.05 mm', size=13, anchor='start')
    s.text(280, 228, 'one turn = 2 bites = 0.1 mm forward', size=14, weight='bold')
    s.text(280, 250, '(the slices are drawn much thicker than they are)', size=12, color=GREY)
    s.save('cam-feed.svg', OUT)


def ring(p, color=PIX, dash=None, width=2.5):
    c = [p.P(*q) for q in offset(60, 40, R)]
    p.s.path('M ' + ' L '.join(f'{x:.1f} {y:.1f}' for x, y in c) + ' Z', color, width, dash=dash)


def offset_picture():
    p = Plan('The plate with a dashed path 3 mm outside it on every side, from X-3 to X63 and from Y-3 to Y43, and the '
             'cutter sitting on the path')
    p.plate(hole=False)
    ring(p, dash='7 5')
    x, y = p.P(-3, 22)
    p.s.circle(x, y, 3 * p.k, '#fde68a', INK)
    p.s.circle(x, y, 3, INK)
    p.s.text(*p.P(1.5, 21.3), 'the cutter, 6 mm wide', size=13, anchor='start')
    for q, dx, dy, a in (((-3, -3), 0, 20, 'middle'), ((-3, 43), 0, -10, 'middle'), ((63, 43), 0, -10, 'middle'),
                         ((63, -3), 0, 20, 'middle')):
        p.dot(*q, f'X{q[0]} Y{q[1]}', dx, dy, a, PIX)
    p.s.line(*p.P(40, 40), *p.P(40, 43), RED, 3)
    p.s.text(*p.P(41, 45), '3 mm', size=13, color=RED, weight='bold', anchor='start')
    p.s.text(*p.P(30, -8.5), 'dashed blue: the path of the cutter\'s centre', size=13, color=PIX)
    p.s.save('cam-offset.svg', OUT)


def program_picture(moves):
    p = Plan('The program\'s path from above: a dashed fast move from the hole at X30 Y20 to X-3 Y-3, then cutting up the '
             'left side, across the top, down the right side and back along the bottom')
    p.plate()
    for code, a, b, _ in moves:
        if a[:2] == b[:2]:
            continue
        if code == 'G0' and a[:2] != (0, 0):
            arrow(p.s, *p.P(*a[:2]), *p.P(*b[:2]), ORANGE, 2, '7 5')
        elif code == 'G1' and a[2] == -2:
            arrow(p.s, *p.P(*a[:2]), *p.P(*b[:2]), PIX, 3, head=11)
    p.dot(30, 20, '1. the hole', 24, 5)
    p.dot(-3, -3, '2. start here', 0, 22, 'middle')
    p.s.text(*p.P(22, 9), 'G0', size=14, color='#b45309', weight='bold')
    for q, t in (((-6.5, 20), 'Y43'), ((30, 44.5), 'X63'), ((67, 20), 'Y-3'), ((30, -7), 'X-3')):
        p.s.text(*p.P(*q), t, size=14, color=PIX, weight='bold')
    p.s.text(280, 408, 'dashed: G0, fast in the air;  solid: G1, cutting (three times round)', size=13)
    p.s.save('cam-program.svg', OUT)


def arc_picture():
    p = Plan('The top left corner of the plate rounded with a 10 mm radius and the cutter path round it with a 13 mm '
             'radius, from X-3 Y30 to X10 Y43', H=380, k=11, x0=110, y0=530)
    s, P, k = p.s, p.P, p.k
    x0, y0 = P(0, 22)
    s.add('<path d="M %.1f %.1f L %.1f %.1f A %d %d 0 0 1 %.1f %.1f L %.1f %.1f L %.1f %.1f Z" fill="%s" stroke="%s" '
          'stroke-width="1.8"/>' % (x0, y0, *P(0, 30), 10 * k, 10 * k, *P(10, 40), *P(30, 40), *P(30, 22), METAL, INK))
    s.path('M %.1f %.1f L %.1f %.1f A %d %d 0 0 1 %.1f %.1f L %.1f %.1f' % (
        *P(-3, 22), *P(-3, 30), 13 * k, 13 * k, *P(10, 43), *P(30, 43)), PIX, 3)
    arrow(s, *P(28, 43), *P(30, 43), PIX, 3, head=11)
    a = math.radians(135)
    arrow(s, *P(10, 30), *P(10 + 13 * math.cos(a), 30 + 13 * math.sin(a)), RED, 1.8)
    s.text(*P(4.6, 32), '13 mm', size=13, color=RED, weight='bold', anchor='end')
    b = math.radians(105)
    arrow(s, *P(10, 30), *P(10 + 10 * math.cos(b), 30 + 10 * math.sin(b)), INK, 1.8)
    s.text(*P(9.3, 35), '10 mm', size=13, weight='bold', anchor='start')
    s.circle(*P(10, 30), 4, INK)
    s.text(*P(11, 29.4), 'centre of the curve', size=13, anchor='start')
    p.dot(-3, 30, 'X-3 Y30', -8, 5, 'end', PIX)
    p.dot(10, 43, 'X10 Y43', 0, -12, 'middle', PIX)
    s.text(*P(20, 24), 'the plate', size=13, color=GREY)
    s.text(*P(21, 44), 'path of the cutter', size=13, color=PIX)
    s.save('cam-arc.svg', OUT)


def passes_picture():
    s = Svg(560, 330, 'Side view of the cut at the edge of the plate: three passes, 2 mm, 4 mm and 5.2 mm deep, with the last '
                      'one going 0.2 mm into the scrap board under the 5 mm plate')
    k, top, xl, xr = 34, 60, 190, 292                      # the slot is 6 mm wide, drawn 102 px
    s.rect(xr, top, 170, 5 * k, METAL, INK)
    s.rect(40, top, xl - 40, 5 * k, '#e2e8f0', INK)
    s.rect(40, top + 5 * k, 422, 50, '#fcd9a5', INK)
    prev = 0
    for depth, c, n in ((2, '#dbeafe', 1), (4, '#93c5fd', 2), (5.2, '#60a5fa', 3)):
        s.rect(xl, top + prev * k, xr - xl, (depth - prev) * k, c, INK)
        s.text((xl + xr) / 2, top + (prev + depth) / 2 * k + 5, f'pass {n}', size=13, weight='bold')
        s.line(xr, top + depth * k, 478, top + depth * k, RED, 1, '4 3')
        s.text(482, top + depth * k + (14 if depth == 5.2 else 4), f'Z-{depth}', size=13, color=RED, anchor='start')
        prev = depth
    s.line(xr, top, 478, top, RED, 1, '4 3')
    s.text(482, top + 4, 'Z0', size=13, color=RED, anchor='start')
    s.text(377, top + 45, 'the plate, 5 mm', size=13)
    s.text(115, top + 45, 'waste metal', size=13)
    s.text(377, top + 5 * k + 34, 'scrap board', size=13)
    s.text((xl + xr) / 2, 38, 'slot, 6 mm wide', size=13)
    s.text(280, 312, 'the cutter goes round three times, a little deeper each time', size=13)
    s.save('cam-passes.svg', OUT)


if __name__ == '__main__':
    check_optimisation()
    program_moves = check_cam()
    trade_off()
    shelf_picture()
    scatter('mo-pareto-shelves.svg', 'Six shelves by mass and sag: A, B, C and D form the Pareto front along the bottom left; '
            'E and F are behind it', SHELVES, ['low', 'low'], (0.6, 1.8), (0, 3.5), [0.6, 0.8, 1, 1.2, 1.4, 1.6, 1.8],
            [0, 1, 2, 3], 'mass (kg)', 'sag (mm)')
    weighted_bars()
    scatter('mo-pareto-lamps.svg', 'Five solar lamps by cost and hours of light: P, Q and S form the Pareto front along the '
            'top left; R and T are behind it', LAMPS, ['low', 'high'], (4000, 16000), (0, 14),
            range(4000, 16001, 2000), range(0, 13, 2), 'cost (₦)', 'hours of light', fx=lambda v: f'{v:,}',
            labels={k: (12, 20) for k in 'PQRST'})
    limits()
    loop()
    scatter('mo-sketch-pumps.svg', 'Five pumps by cost and noise: V, W and Y form the Pareto front; X is behind W and Z is '
            'behind Y', PUMPS, ['low', 'low'], (0, 10), (0, 11), range(0, 11, 2), range(0, 11, 2),
            'cost (₦10,000s)', 'noise level')
    plate_picture()
    steps()
    spindle_picture()
    feed_picture()
    offset_picture()
    program_picture(program_moves)
    arc_picture()
    passes_picture()
