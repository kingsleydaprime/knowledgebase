"""Draw the pictures for the continuum-mechanics lessons 01, 02 and 20 to 25, and check every number in them.

    python3 scripts/diagrams/continuum_extra.py      # run from the vault root

Output: continuum-mechanics/images/ce-*.svg. Numbers are recomputed here, never copied from the lessons.
"""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from continuum_applied import span  # noqa: E402
from continuum_core import BLUE, GREEN, GREY, INK, ORANGE, OUT, PURPLE, RED, arrow, close, poly  # noqa: E402
from continuum_more import rows_text  # noqa: E402
from svgkit import Svg  # noqa: E402
from systems_simulation import Plot  # noqa: E402

Svg.subscripts = False
PALE, SAND, PINK, MINT = '#dbeafe', '#fde68a', '#fca5a5', '#d1fae5'


def path(s, pts, col, width=2.5, dash=None, fill='none', shut=False):
    s.path('M ' + ' L '.join(f'{x:.1f} {y:.1f}' for x, y in pts) + (' Z' if shut else ''), col, width=width, dash=dash, fill=fill)


# ================= lesson 01 =================
def zoom():
    rnd = random.Random(4)
    s = Svg(760, 300, 'The same sand seen from three distances. From far away it is a smooth yellow sheet. Closer, it looks rough. '
                      'Very close, it is separate grains with gaps between them')
    for cx, lab, sub in ((130, 'from a hill', 'smooth'), (380, 'standing on it', 'a bit rough'), (630, 'under a lens', 'grains and gaps')):
        s.rect(cx - 90, 40, 180, 170, '#fef3c7', stroke=INK)
        s.text(cx, 240, lab, size=14, weight='bold'); s.text(cx, 262, sub, size=13, color=GREY)
    s.rect(41, 41, 178, 168, '#fcd34d')
    for i in range(34):
        for j in range(32):
            s.circle(294 + i * 5.2 + rnd.uniform(-1, 1), 45 + j * 5.2 + rnd.uniform(-1, 1), 2.3, '#fcd34d' if rnd.random() < 0.7 else '#d97706')
    for i in range(4):
        for j in range(4):
            s.circle(566 + i * 43 + rnd.uniform(-3, 3), 62 + j * 42 + rnd.uniform(-3, 3), 18, '#fcd34d', '#92400e')
    s.save('ce-zoom.svg', OUT)


def plateau():
    close(2.5e25 * (1e-6) ** 3, 2.5e7, 1); close(2.5e25 * (1e-8) ** 3, 25, 1e-9)
    close(1 / math.sqrt(25), 0.2, 1e-12); close(1 / math.sqrt(2.5e7), 0.0002, 1e-9)
    rnd = random.Random(11)
    n = 200000                                   # points spread at random on a unit square, mean density 1
    dist = sorted(max(abs(rnd.random() - 0.5), abs(rnd.random() - 0.5)) for _ in range(n))
    import bisect
    pts = []
    for e in span(-2.9, -0.5, 90):
        side = 10 ** e
        pts.append((e, bisect.bisect_left(dist, side / 2) / (n * side * side)))
    assert all(abs(d - 1) < 0.05 for e, d in pts if e > -1.3)
    assert max(abs(d - 1) for e, d in pts if e < -2.3) > 0.4
    s = Svg(760, 350, 'Density measured in boxes of growing size, from a computer experiment with 200 000 scattered points. In tiny '
                      'boxes the answer jumps about wildly. In larger boxes it settles on one steady value: that is the plateau')
    p = Plot(s, 80, 30, 420, 260, -2.9, -0.5, 0, 2.5)
    p.axes([], [0, 0.5, 1, 1.5, 2, 2.5], 'size of the box, small to large', 'measured density ÷ true density')
    p.curve([(e, min(d, 2.5)) for e, d in pts], BLUE)
    p.curve([(-2.9, 1), (-0.5, 1)], GREY, dash='6 4', width=1.5)
    s.text(150, 50, 'a few molecules', size=13, color=RED)
    s.text(400, 160, 'the plateau', size=14, color=GREEN, weight='bold')
    rows_text(s, 525, 90, [('air, box 10 nm wide:', INK), ('about 25 molecules, ± 20 %', RED), ('air, box 1 µm wide:', GREY),
                           ('25 million molecules, ± 0.02 %', GREEN)])
    s.save('ce-plateau.svg', OUT)


def knudsen():
    car, sat = 6.8e-8 / 4, 3 / 2
    close(car, 1.7e-8, 1e-12); close(sat, 1.5, 1e-12)
    s = Svg(760, 250, 'Knudsen numbers on a scale where each step is a hundred times bigger. A car in ordinary air is at 0.000000017, far inside '
                      'the smooth zone. A satellite 120 km up is at 1.5, where air must be treated as separate molecules')
    X = lambda k: 80 + 56 * (math.log10(k) + 9)
    s.rect(X(1e-9), 100, X(1e-2) - X(1e-9), 26, '#a7f3d0'); s.rect(X(1e-2), 100, X(1e-1) - X(1e-2), 26, SAND)
    s.rect(X(1e-1), 100, X(1e2) - X(1e-1), 26, PINK)
    sup = str.maketrans('-0123456789', '⁻⁰¹²³⁴⁵⁶⁷⁸⁹')
    for e in range(-9, 3):
        s.line(X(10 ** e), 96, X(10 ** e), 130, width=1); s.text(X(10 ** e), 148, '10' + str(e).translate(sup), size=12, color=GREY)
    for k, lab in ((car, 'car: 1.7 × 10⁻⁸'), (sat, 'satellite: 1.5')):
        arrow(s, X(k), 62, X(k), 97, RED, 2.4); s.text(X(k), 52, lab, size=13, color=RED)
    s.text(X(3e-6), 185, 'continuum works', size=14, weight='bold', color=GREEN)
    s.text(X(4), 185, 'separate molecules', size=14, weight='bold', color=RED)
    s.text(380, 225, 'Knudsen number = distance between collisions ÷ size of the body', size=13)
    s.save('ce-knudsen.svg', OUT)


def ingredients():
    s = Svg(760, 250, 'Three boxes joined by plus signs. Kinematics is the geometry: how did it move? Balance laws are the physics: what must add '
                      'up? The constitutive model is the material: how does this stuff respond? Together they make a problem you can solve')
    for x, a, b, c, col in ((30, 'kinematics', 'the geometry', 'how did it move?', PALE), (215, 'balance laws', 'the physics', 'what must add up?', MINT),
                            (400, 'constitutive', 'the material', 'how does it respond?', SAND), (585, 'solvable', 'a full set', 'of equations', '#ede9fe')):
        s.rect(x, 70, 145, 100, col, stroke=INK, width=1.5)
        s.text(x + 72, 98, a, size=15, weight='bold'); s.text(x + 72, 122, b, size=13); s.text(x + 72, 148, c, size=13, color=GREY)
    for x, t in ((195, '+'), (380, '+'), (565, '=')):
        s.text(x, 128, t, size=24)
    s.text(290, 205, 'the same for every material', size=13, color=GREEN); s.text(472, 205, 'chosen, so it can be wrong', size=13, color=RED)
    s.save('ce-ingredients.svg', OUT)


def cuts():
    c = math.sqrt(0.5)
    t = (100 * c, 0)
    close(t[0], 70.7, 0.05)
    close(t[0] * c, 50, 1e-9); close(abs(t[0] * c), 50, 1e-9)
    s = Svg(760, 310, 'One bar pulled with 100 MPa and cut in two ways. Straight across, the cut feels a pull of 100 MPa and no sliding. At 45°, the cut '
                      'feels a pull of 50 MPa and a sliding stress of 50 MPa. Same point, different answers')
    s.rect(50, 100, 170, 70, PALE, stroke=BLUE, width=2)
    s.line(220, 85, 220, 185, color=RED, width=3)
    arrow(s, 224, 135, 300, 135, RED, 3); arrow(s, 48, 135, 10, 135, INK, 2.5)
    s.text(160, 215, 'cut straight across', size=14, weight='bold')
    s.text(160, 240, 'pull 100, sliding 0', size=14, color=RED)
    poly(s, [(410, 100), (610, 100), (540, 170), (410, 170)], BLUE, PALE)
    s.line(625, 85, 525, 185, color=RED, width=3)
    arrow(s, 408, 135, 370, 135, INK, 2.5)
    arrow(s, 577, 137, 577 + 50, 137 + 50, GREEN, 3); arrow(s, 577, 137, 577 + 50, 137 - 50, ORANGE, 3)
    s.text(634, 195, 'pull 50', size=13, color=GREEN, anchor='start'); s.text(634, 84, 'sliding 50', size=13, color=ORANGE, anchor='start')
    s.text(530, 215, 'cut at 45°', size=14, weight='bold'); s.text(530, 240, 'pull 50, sliding 50', size=14, color=RED)
    s.text(380, 285, 'stresses in MPa: the answer depends on the cut', size=13, color=GREY)
    s.save('ce-cuts.svg', OUT)


def bridge():
    s = Svg(760, 290, 'A river seen in two ways. A person in a boat follows one bit of water as it moves: the material view. A person on a bridge watches '
                      'one place while different water passes: the spatial view')
    s.rect(30, 130, 700, 90, PALE)
    for y in (150, 175, 200):
        for x in (60, 240, 420, 600):
            arrow(s, x, y, x + 70, y, '#93c5fd', 1.8, 7)
    path(s, [(130, 160), (215, 160), (200, 182), (145, 182)], INK, 2, fill=SAND, shut=True)
    s.circle(172, 143, 8, INK); s.line(172, 150, 172, 162, width=3)
    arrow(s, 225, 172, 300, 172, RED, 3)
    s.rect(520, 100, 26, 150, GREY); s.circle(533, 78, 8, INK); s.line(533, 85, 533, 102, width=3)
    s.line(533, 90, 533, 175, color=RED, width=1.5, dash='4 3'); s.circle(533, 175, 5, RED)
    s.text(180, 60, 'in the boat: one bit of water', size=14, weight='bold'); s.text(180, 82, 'material (Lagrangian)', size=13, color=GREY)
    s.text(533, 35, 'on the bridge: one place', size=14, weight='bold'); s.text(533, 57, 'spatial (Eulerian)', size=13, color=GREY)
    s.save('ce-bridge.svg', OUT)


# ================= lesson 02 =================
def directions():
    s = Svg(760, 320, 'An arrow from home to a shop. Go 3 steps east and 2 steps north. The arrow is 3 times the east step plus 2 times the north step, so '
                      'its components are 3 and 2')
    ox, oy, k = 110, 250, 70
    for i in range(5):
        s.line(ox + i * k, oy, ox + i * k, oy - 3 * k, color='#e5e7eb', width=1)
    for j in range(4):
        s.line(ox, oy - j * k, ox + 4 * k, oy - j * k, color='#e5e7eb', width=1)
    for i in range(3):
        arrow(s, ox + i * k, oy, ox + (i + 1) * k, oy, BLUE, 3)
    for j in range(2):
        arrow(s, ox + 3 * k, oy - j * k, ox + 3 * k, oy - (j + 1) * k, ORANGE, 3)
    arrow(s, ox, oy, ox + 3 * k, oy - 2 * k, RED, 3)
    s.text(ox, oy + 24, 'home', size=13); s.text(ox + 3 * k + 10, oy - 2 * k - 8, 'shop', size=13, anchor='start')
    rows_text(s, 460, 110, [('v = 3e₁ + 2e₂', RED), ('e₁: one step east', BLUE), ('e₂: one step north', ORANGE), ('components: 3 and 2', INK)])
    s.save('ce-directions.svg', OUT)


def independent():
    det = lambda a, b, c: sum(a[i] * (b[(i + 1) % 3] * c[(i + 2) % 3] - b[(i + 2) % 3] * c[(i + 1) % 3]) for i in range(3))
    assert 1 * 4 - 2 * 2 == 0
    assert det((1, 1, 0), (0, 1, 1), (1, 0, 1)) == 2 and det((1, 1, 0), (0, 1, 1), (1, 2, 1)) == 0
    s = Svg(760, 300, 'Left: (1, 0) and (0, 1) point in different directions, so together they reach the whole plane. Right: (1, 2) and (2, 4) lie on one line, '
                      'so they can never leave it')
    for ox, vs, lab, col in ((140, ((1, 0), (0, 1)), 'independent: reach the whole plane', GREEN), (500, ((2, 4), (1, 2)), 'dependent: stuck on one line', RED)):
        oy, k = 225, 42
        s.line(ox - 30, oy, ox + 160, oy, color=GREY, width=1); s.line(ox, oy + 20, ox, oy - 190, color=GREY, width=1)
        if vs[0] == (2, 4):
            path(s, [(ox - 10, oy + 20), (ox + 95, oy - 190)], GREY, 1.5, dash='5 4')
        kk = 90 if vs[0] == (1, 0) else k
        for v, c in zip(vs, (BLUE, ORANGE)):
            arrow(s, ox, oy, ox + v[0] * kk, oy - v[1] * kk, c, 5 if c == BLUE else 3)
            s.text(ox + v[0] * kk + 12, oy - v[1] * kk + 18, f'({v[0]}, {v[1]})', size=13, color=c, anchor='start')
        s.text(ox + 70, 275, lab, size=14, color=col, weight='bold')
    s.save('ce-independent.svg', OUT)


def matrix_row():
    A, b = [[2, 0, 1], [1, 3, 0], [0, 1, 4]], [1, 2, 3]
    c = [sum(A[i][j] * b[j] for j in range(3)) for i in range(3)]
    assert c == [5, 7, 14]
    s = Svg(760, 280, 'The table A with rows (2, 0, 1), (1, 3, 0), (0, 1, 4) times the column (1, 2, 3). Row 2 is marked: 1 × 1 + 3 × 2 + 0 × 3 = 7. The answer is '
                      '(5, 7, 14)')
    s.rect(95, 108, 190, 44, SAND); s.rect(345, 50, 50, 160, SAND); s.rect(465, 108, 60, 44, SAND)
    for i in range(3):
        for j in range(3):
            s.text(130 + 60 * j, 85 + 52 * i, A[i][j], size=20)
        s.text(370, 85 + 52 * i, b[i], size=20); s.text(495, 85 + 52 * i, c[i], size=20, weight='bold', color=RED if i == 1 else INK)
    for x in (88, 288, 340, 398, 460, 530):
        s.line(x, 48, x, 212, width=2)
    s.text(430, 138, '=', size=22)
    rows_text(s, 560, 100, [('i = 2: hold the row', INK), ('j = 1, 2, 3: add up', BLUE), ('1×1 + 3×2 + 0×3 = 7', RED)])
    s.text(188, 245, 'A', size=15); s.text(370, 245, 'b', size=15); s.text(495, 245, 'c', size=15)
    s.save('ce-matrix-row.svg', OUT)


def box_volume():
    a, b, c = (2, 0, 0), (1, 3, 0), (0, 1, 4)
    cr = (b[1] * c[2] - b[2] * c[1], b[2] * c[0] - b[0] * c[2], b[0] * c[1] - b[1] * c[0])
    assert cr == (12, -4, 1) and sum(x * y for x, y in zip(a, cr)) == 24
    s = Svg(760, 330, 'The slanted box with edges a = (2, 0, 0), b = (1, 3, 0) and c = (0, 1, 4). Its volume is the triple product a · (b × c) = 2 × 12 = 24')
    P = lambda v: (170 + 60 * v[0] + 34 * v[1], 280 - 45 * v[2] - 24 * v[1])
    add = lambda *vs: tuple(sum(q) for q in zip(*vs))
    o = (0, 0, 0)
    for f, col in (((o, a, add(a, b), b), '#eff6ff'), ((b, add(a, b), add(a, b, c), add(b, c)), PALE), ((o, b, add(b, c), c), '#eff6ff')):
        path(s, [P(v) for v in f], GREY, 1.2, fill=col, shut=True)
    for u, v in ((a, add(a, c)), (add(a, c), c), (add(a, c), add(a, b, c)), (c, add(b, c))):
        path(s, [P(u), P(v)], INK, 1.5)
    path(s, [P(a), P(add(a, b))], INK, 1.5)
    for v, col, lab in ((a, RED, 'a'), (b, ORANGE, 'b'), (c, BLUE, 'c')):
        arrow(s, *P(o), *P(v), col, 3.2); s.text(P(v)[0] + 10, P(v)[1] + (18 if lab == 'a' else -6), lab, size=16, color=col, weight='bold')
    rows_text(s, 490, 120, [('b × c = (12, −4, 1)', INK), ('a · (b × c) = 2 × 12', INK), ('volume = 24', RED)])
    s.save('ce-box-volume.svg', OUT)


def turned_axes():
    t = math.radians(30)
    v = (2, 1)
    n = (v[0] * math.cos(t) + v[1] * math.sin(t), -v[0] * math.sin(t) + v[1] * math.cos(t))
    close(n[0], 2.232, 0.0005); close(n[1], -0.134, 0.0005); close(math.hypot(*n), math.sqrt(5), 1e-12)
    s = Svg(760, 330, 'One arrow and two sets of axes. In the old axes its components are 2 and 1. In axes turned by 30° they are 2.232 and −0.134. The arrow has '
                      'not moved and its length is 2.236 in both')
    ox, oy, k = 130, 260, 100
    arrow(s, ox, oy, ox + 260, oy, GREY, 1.6); arrow(s, ox, oy, ox, oy - 220, GREY, 1.6)
    s.text(ox + 268, oy + 5, 'x₁', size=13, color=GREY, anchor='start'); s.text(ox, oy - 230, 'x₂', size=13, color=GREY)
    c, d = math.cos(t), math.sin(t)
    arrow(s, ox, oy, ox + 260 * c, oy - 260 * d, BLUE, 1.6); arrow(s, ox, oy, ox - 200 * d, oy - 200 * c, BLUE, 1.6)
    s.text(ox + 268 * c, oy - 268 * d - 6, 'x₁′', size=13, color=BLUE, anchor='start'); s.text(ox - 212 * d, oy - 212 * c, 'x₂′', size=13, color=BLUE)
    arrow(s, ox, oy, ox + 2 * k, oy - k, RED, 3.4)
    s.path(f'M {ox + 60} {oy} A 60 60 0 0 0 {ox + 60 * c:.1f} {oy - 60 * d:.1f}', INK, width=1.2); s.text(ox + 76, oy - 14, '30°', size=12)
    rows_text(s, 470, 100, [('the same arrow', RED), ('old axes: (2, 1)', GREY), ('turned axes: (2.232, −0.134)', BLUE), ('length 2.236 in both', INK)])
    s.save('ce-turned-axes.svg', OUT)


def stress_tables():
    c = math.sqrt(0.5)
    Q, S = [[c, c], [-c, c]], [[100, 0], [0, 0]]
    T = [[sum(Q[i][k] * Q[j][l] * S[k][l] for k in range(2) for l in range(2)) for j in range(2)] for i in range(2)]
    for got, want in zip((T[0][0], T[0][1], T[1][0], T[1][1]), (50, -50, -50, 50)):
        close(got, want, 1e-9)
    s = Svg(760, 330, 'One pull of 100 MPa seen from two sets of axes. Along the pull, the table is 100, 0, 0, 0. In axes turned by 45° it is 50, −50, −50, 50. The '
                      'state of the material is the same; only the table has changed')
    for ox, turn, rows, lab in ((170, 0, ('100', '0', '0', '0'), 'axes along the pull'), (560, 45, ('50', '−50', '−50', '50'), 'axes turned by 45°')):
        cy, t = 105, math.radians(turn)
        s.rect(ox - 45, cy - 45, 90, 90, PALE, stroke=BLUE, width=2)
        arrow(s, ox + 48, cy, ox + 110, cy, RED, 3.5); arrow(s, ox - 48, cy, ox - 110, cy, RED, 3.5)
        for a, name in ((t, 'x₁' + ('′' if turn else '')), (t + math.pi / 2, 'x₂' + ('′' if turn else ''))):
            arrow(s, ox, cy, ox + 80 * math.cos(a), cy - 80 * math.sin(a), INK, 1.8)
            s.text(ox + 92 * math.cos(a) + (8 if a == 0 else 0), cy - 92 * math.sin(a) + (18 if a == 0 else 2), name, size=13)
        for i, v in enumerate(rows):
            s.text(ox - 28 + 56 * (i % 2), 225 + 30 * (i // 2), v, size=18)
        for x in (ox - 60, ox + 60):
            s.line(x, 203, x, 265, width=2)
        s.text(ox, 300, lab, size=14, weight='bold')
    s.text(365, 240, 'same stress', size=14, color=RED)
    s.save('ce-stress-tables.svg', OUT)


def stress_split():
    d = (90, 30, 0)
    m = sum(d) / 3
    assert m == 40 and tuple(x - m for x in d) == (50, -10, -40)
    s = Svg(760, 280, 'Stresses of 90, 30 and 0 MPa split into two parts. The even part is 40 in every direction and changes the volume. The rest is 50, −10 and −40, adds up to '
                      'zero, and changes the shape')
    for cx, vals, lab, sub, col in ((130, ('90', '30', '0'), 'the stress', '', INK), (380, ('40', '40', '40'), 'even part', 'changes the volume', BLUE), (630, ('50', '−10', '−40'), 'the rest', 'changes the shape', RED)):
        for i in range(3):
            for j in range(3):
                s.text(cx - 60 + 60 * j, 80 + 40 * i, vals[i] if i == j else '0', size=18, color=col if i == j else '#9ca3af', weight='bold' if i == j else 'normal')
        for x in (cx - 95, cx + 95):
            s.line(x, 52, x, 178, width=2)
        s.text(cx, 215, lab, size=15, weight='bold'); s.text(cx, 238, sub, size=13, color=col)
    s.text(255, 125, '=', size=24); s.text(505, 125, '+', size=24)
    s.save('ce-stress-split.svg', OUT)


def three_tables():
    a, b, c = (2, 1, 0), (1, 2, 0), (3, 1, 0)
    dot = sum(x * y for x, y in zip(b, c))
    assert dot == 5 and tuple(x * dot for x in a) == (10, 5, 0)
    s = Svg(760, 260, 'A dyad as a machine. The vector c = (3, 1, 0) goes in. The machine measures it against b and gets the number 5. Out comes 5 times a, which is (10, 5, 0)')
    s.rect(230, 60, 300, 120, SAND, stroke=INK, width=2)
    arrow(s, 60, 120, 226, 120, BLUE, 4); arrow(s, 534, 120, 700, 120, RED, 4)
    s.text(140, 100, 'c = (3, 1, 0)', size=15, color=BLUE); s.text(618, 100, '(10, 5, 0)', size=15, color=RED)
    s.text(380, 88, 'a ⊗ b', size=17, weight='bold'); s.text(380, 118, '1. measure: b · c = 5', size=14); s.text(380, 145, '2. give back 5 × a', size=14)
    s.text(380, 220, 'whatever goes in, the answer points along a', size=14, color=GREY)
    s.save('ce-dyad-machine.svg', OUT)


# ================= lesson 20 =================
def doors():
    assert 40 + 12 - 5 == 47
    s = Svg(760, 290, 'A hall with 40 people in it. In one minute 12 walk in through one door and 5 walk out through another. Now 47 are inside. You only had to stand '
                      'at the doors and count')
    s.path('M 250 60 L 250 120 M 250 180 L 250 230 L 510 230 L 510 180 M 510 120 L 510 60 L 250 60', INK, width=4)
    rnd = random.Random(3)
    for i in range(8):
        for j in range(5):
            s.circle(280 + i * 29 + rnd.uniform(-5, 5), 85 + j * 30 + rnd.uniform(-5, 5), 5, BLUE)
    arrow(s, 130, 150, 243, 150, GREEN, 4); arrow(s, 517, 150, 630, 150, RED, 4)
    s.text(180, 132, '12 in', size=15, color=GREEN); s.text(575, 132, '5 out', size=15, color=RED)
    s.text(380, 262, '40 + 12 − 5 = 47 inside', size=16, weight='bold')
    s.save('ce-doors.svg', OUT)


def leibniz():
    I = lambda t: t * (2 * t) ** 2 / 2
    close((I(1.0001) - I(0.9999)) / 0.0002, 6, 1e-6); close(2 ** 2 / 2, 2, 0); close(2 * 1 * 2, 4, 0)
    s = Svg(760, 340, 'The area under f = xt from 0 to a moving end at 2t, at t = 1 and shortly after. The area grows in two ways: the line lifts, at a rate of 2, and '
                      'the end moves out and sweeps in a new strip, at a rate of 4. Total 6')
    p = Plot(s, 80, 30, 380, 250, 0, 3, 0, 4)
    t2 = 1.15
    poly(s, [p.P(0, 0), p.P(2, 0), p.P(2, 2)], BLUE, PALE)
    poly(s, [p.P(0, 0), p.P(2, 2), p.P(2, 2 * t2)], GREEN, '#a7f3d0')
    poly(s, [p.P(2, 0), p.P(2 * t2, 0), p.P(2 * t2, 2 * t2 * t2), p.P(2, 2 * t2)], ORANGE, SAND)
    p.axes([0, 1, 2, 3], [0, 1, 2, 3, 4], 'x', 'f')
    x, y = p.P(2.15, 0.9); arrow(s, x - 8, y, x + 40, y, RED, 2.5)
    rows_text(s, 490, 90, [('area at t = 1', BLUE), ('line lifts: rate 2', GREEN), ('end moves: rate 4', ORANGE), ('total rate = 6', RED)])
    s.save('ce-leibniz.svg', OUT)


def narrowing():
    A1, A2 = math.pi * 0.05 ** 2, math.pi * 0.025 ** 2
    close(1.5 * A1 / A2, 6, 1e-9); close(1000 * A1 * 1.5, 11.78, 0.005)
    s = Svg(760, 280, 'Water going from a pipe 100 mm wide into one 50 mm wide. It enters at 1.5 m/s and leaves at 6 m/s, because the area is four times smaller. 11.8 kg '
                      'crosses each end every second. The dashed box is the control volume')
    path(s, [(60, 70), (330, 70), (420, 105), (700, 105), (700, 165), (420, 165), (330, 200), (60, 200)], INK, 2.5, fill=PALE, shut=True)
    s.path('M 130 60 L 630 60 L 630 210 L 130 210 Z', RED, width=2, dash='7 5')
    for y in (95, 135, 175):
        arrow(s, 80, y, 112, y, ORANGE, 2.6)
    for y in (120, 135, 150):
        arrow(s, 560, y, 670, y, ORANGE, 2.6)
    s.text(215, 140, '100 mm, 1.5 m/s', size=14); s.text(490, 140, '50 mm, 6 m/s', size=14)
    s.text(380, 48, 'control volume', size=13, color=RED); s.text(380, 250, '11.8 kg in and 11.8 kg out, every second', size=15, weight='bold')
    s.save('ce-narrowing.svg', OUT)


def tank():
    r = (0.006 - 0.002) / 2
    close(r, 0.002, 1e-12); close(0.5 / r, 250, 1e-9)
    s = Svg(760, 300, 'A tank with a floor of 2 square metres. 6 litres come in and 2 litres leave every second, so the water rises 2 mm each second and gains half a metre in '
                      '250 seconds')
    s.rect(260, 140, 240, 100, '#bfdbfe'); s.path('M 260 60 L 260 240 L 500 240 L 500 60', INK, width=3)
    s.path('M 250 50 L 510 50 L 510 250 L 250 250 Z', RED, width=1.8, dash='7 5')
    arrow(s, 130, 80, 285, 80, BLUE, 4); s.text(180, 66, 'in: 6 litres/s', size=14, color=BLUE)
    arrow(s, 495, 220, 630, 220, ORANGE, 4); s.text(580, 206, 'out: 2 litres/s', size=14, color=ORANGE)
    arrow(s, 380, 138, 380, 100, RED, 3); s.text(392, 122, 'rises 2 mm/s', size=14, color=RED, anchor='start')
    s.text(380, 200, 'floor 2 m²', size=14); s.text(380, 282, '(6 − 2) litres ÷ 2 m² = 2 mm each second', size=14, weight='bold')
    s.save('ce-tank.svg', OUT)


def jet():
    close(1000 * 0.001 * 20 ** 2, 400, 1e-9); close(1000 * 0.001 * 20 * (20 + 20), 800, 1e-9)
    s = Svg(760, 310, 'A water jet at 20 m/s on two shapes. On a flat plate it spreads sideways and pushes with 400 N. In a cup it is turned right back and pushes with 800 N')
    s.rect(40, 135, 200, 24, '#93c5fd'); s.rect(240, 50, 14, 195, GREY)
    arrow(s, 90, 147, 200, 147, INK, 2.5)
    for d in (-1, 1):
        path(s, [(215, 147 + 12 * d), (228, 147 + 30 * d), (229, 147 + 80 * d)], BLUE, 5)
    arrow(s, 256, 147, 330, 147, RED, 4); s.text(300, 132, '400 N', size=15, color=RED)
    s.text(180, 275, 'flat plate', size=15, weight='bold')
    s.rect(420, 135, 160, 24, '#93c5fd'); arrow(s, 440, 147, 540, 147, INK, 2.5)
    s.path('M 560 80 C 640 80 640 147 600 147 C 640 147 640 214 560 214', GREY, width=8)
    for y in (90, 204):
        arrow(s, 570, y, 470, y, BLUE, 4)
    arrow(s, 632, 147, 712, 147, RED, 4); s.text(680, 132, '800 N', size=15, color=RED)
    s.text(560, 275, 'cup: turned right back', size=15, weight='bold')
    s.save('ce-jet.svg', OUT)


def turbine():
    ke = (50 ** 2 - 150 ** 2) / 2 / 1000
    close(ke, -10, 1e-9); close(5 * (3200 - 2400 + ke) - 100, 3850, 1e-9)
    s = Svg(760, 300, 'A steam turbine inside a control volume. Each second 5 kg of steam enters with 3200 kJ/kg at 50 m/s and leaves with 2400 kJ/kg at 150 m/s. 100 kW leaks out as '
                      'heat and 3850 kW comes out at the shaft')
    poly(s, [(290, 120), (470, 70), (470, 230), (290, 180)], INK, PALE)
    s.path('M 250 45 L 510 45 L 510 250 L 250 250 Z', RED, width=2, dash='7 5')
    arrow(s, 130, 150, 288, 150, BLUE, 4); arrow(s, 472, 210, 630, 210, BLUE, 4); arrow(s, 472, 130, 630, 130, GREEN, 5); arrow(s, 380, 95, 380, 30, ORANGE, 3)
    s.text(140, 110, '5 kg/s of steam', size=13); s.text(140, 130, '3200 kJ/kg, 50 m/s', size=13)
    s.text(640, 205, '2400 kJ/kg', size=13, anchor='start'); s.text(640, 223, '150 m/s', size=13, anchor='start')
    s.text(640, 135, 'shaft: 3850 kW', size=13, color=GREEN, anchor='start', weight='bold'); s.text(392, 34, 'heat lost: 100 kW', size=13, color=ORANGE, anchor='start')
    s.text(380, 155, 'turbine', size=15); s.text(380, 282, '5 × (3200 − 2400 − 10) − 100 = 3850', size=14, weight='bold')
    s.save('ce-turbine.svg', OUT)


# ================= lesson 21 =================
def road():
    T = lambda x, t: 30 - 0.1 * x + 2 * t
    close(T(0, 0), 30, 0); close(2 + 60 * -0.1, -4, 1e-12); close(T(60, 1) - T(0, 0), -4, 1e-9)
    s = Svg(760, 350, 'Air temperature on a morning drive. At home it rises by 2 °C each hour. The road leads to a cooler place, 0.1 °C colder for each kilometre. Driving at 60 km/h '
                      'the thermometer in the car falls by 4 °C each hour')
    p = Plot(s, 80, 30, 400, 260, 0, 3, 14, 40)
    p.axes([0, 1, 2, 3], [15, 20, 25, 30, 35, 40], 'time (hours)', 'temperature (°C)')
    p.curve([(t, T(0, t)) for t in (0, 3)], ORANGE); p.curve([(t, T(60 * t, t)) for t in (0, 3)], BLUE)
    p.dot(0, 30, INK)
    rows_text(s, 505, 90, [('at home: +2 each hour', ORANGE), ('in the car: −4 each hour', BLUE), ('−4 = 2 + 60 × (−0.1)', RED)])
    s.save('ce-road.svg', OUT)


def nozzle():
    v = lambda x: 2 + 3 * x
    close(v(1) * 3, 15, 0)
    s = Svg(760, 310, 'Steady flow in a narrowing pipe, with speed 2 + 3x. At any fixed place the speed never changes, yet each bit of water speeds up as it moves along. At x = 1 it goes '
                      'at 5 m/s and gains 15 m/s every second')
    top = lambda x: 145 - 180 / v(x)
    bot = lambda x: 145 + 180 / v(x)
    X = lambda x: 70 + 260 * x
    path(s, [(X(x), top(x)) for x in span(0, 1.5)] + [(X(x), bot(x)) for x in span(1.5, 0)], INK, 2.5, fill=PALE, shut=True)
    for x in (0.05, 0.4, 0.75, 1.1):
        arrow(s, X(x), 145, X(x) + 11 * v(x), 145, ORANGE, 3)
    s.line(X(1), 90, X(1), 210, color=RED, width=1.8, dash='4 3'); s.text(X(1), 232, 'x = 1: 5 m/s', size=13, color=RED)
    rows_text(s, 500, 80, [('fixed place: ∂v/∂t = 0', INK), ('moving along: v ∂v/∂x', BLUE), ('  = 5 × 3 = 15 m/s²', RED)])
    s.text(265, 280, 'steady does not mean no acceleration', size=14, weight='bold')
    s.save('ce-nozzle.svg', OUT)


def stretching():
    for X in (1, 2, 3):
        for t in (0, 1, 2):
            x = X * (1 + t)
            close(x / (1 + t), X, 1e-12)
            close(-x / (1 + t) ** 2 + (x / (1 + t)) * (1 / (1 + t)), 0, 1e-12)
    s = Svg(760, 320, 'Three particles of a stretching band, starting at 1, 2 and 3. Each moves at its own steady speed: 1, 2 and 3. The paths are straight lines, so no particle '
                      'speeds up, although the speed seen at a fixed place falls with time')
    p = Plot(s, 80, 30, 400, 230, 0, 2, 0, 9)
    p.axes([0, 0.5, 1, 1.5, 2], [0, 3, 6, 9], 'time t', 'position x')
    for X, col in ((1, BLUE), (2, ORANGE), (3, GREEN)):
        p.curve([(0, X), (2, 3 * X)], col)
        x, y = p.P(2, 3 * X); s.text(x + 8, y + 4, f'X = {X}', size=13, color=col, anchor='start')
    p.curve([(0, 3), (2, 3)], RED, dash='5 4', width=1.6)
    for X, t in ((3, 0), (2, 0.5), (1, 2)):
        close(X * (1 + t), 3, 1e-12); p.dot(t, 3, RED)
    rows_text(s, 550, 90, [('straight lines:', INK), ('no particle speeds up', INK), ('at the place x = 3:', RED), ('speed 3, then 2, then 1', RED)])
    s.save('ce-stretching.svg', OUT)


def two_gradients():
    assert (2 * 3, 1 * 1) == (6, 1)
    s = Svg(760, 300, 'A sheet before and after it is stretched to twice its length, with a pattern of stripes on it. Before, the stripes are close together: the pattern climbs by 6 per unit. '
                      'After, they are twice as far apart: 3 per unit')
    for ox, k, lab, g, w in ((60, 24, 'before: measured in X', 'climbs 6 per unit', 144), (330, 48, 'after: measured in x', 'climbs 3 per unit', 288)):
        s.rect(ox, 80, w, 110, PALE, stroke=INK, width=2)
        for i in range(1, 6):
            s.line(ox + k * i, 80, ox + k * i, 190, color=RED, width=2)
        s.text(ox + w / 2, 60, lab, size=14, weight='bold'); s.text(ox + w / 2, 220, g, size=14, color=RED)
    arrow(s, 225, 135, 310, 135, INK, 2.5); s.text(268, 122, '× 2', size=14)
    s.text(380, 270, 'same pattern, same material: the ruler changed', size=14)
    s.save('ce-two-gradients.svg', OUT)


# ================= lesson 22 =================
def butterfly():
    s = Svg(760, 300, 'A folded sheet of paper with half a butterfly cut out of it, and the whole butterfly after unfolding. Half the cutting gives the whole shape')
    half = [(0, -45), (30, -85), (85, -90), (95, -40), (55, -5), (80, 35), (55, 75), (15, 55), (0, 30)]
    path(s, [(170 + x, 145 + y) for x, y in half], BLUE, 2.5, fill=PALE, shut=True)
    s.line(170, 40, 170, 240, color=RED, width=2, dash='7 5'); s.text(170, 262, 'the fold', size=13, color=RED)
    arrow(s, 320, 145, 400, 145, INK, 2.5)
    path(s, [(560 + x, 145 + y) for x, y in half] + [(560 - x, 145 + y) for x, y in reversed(half)], BLUE, 2.5, fill=PALE, shut=True)
    s.line(560, 40, 560, 240, color=RED, width=2, dash='7 5'); s.text(560, 262, 'both sides match', size=13, color=RED)
    s.text(225, 25, 'cut half', size=15, weight='bold'); s.text(560, 25, 'get it all', size=15, weight='bold')
    s.save('ce-butterfly.svg', OUT)


def half_beam():
    E, I, P, L = 200000, 4166666.6667, 6000, 4000
    whole = P * L ** 3 / (48 * E * I); half = (P / 2) * (L / 2) ** 3 / (3 * E * I)
    close(whole, half, 1e-9); close(whole, 9.6, 1e-6)
    s = Svg(760, 340, 'A 4 m beam on two supports with 6 kN in the middle. The mirror line is at the middle. The right half is the same as a 2 m cantilever held at the middle and pushed up by '
                      '3 kN at its end. Both give 9.6 mm')
    y = lambda u: 26 * (3 * u - 4 * u ** 3)
    xs = span(0, 0.5)
    left = [(80 + 600 * u, 70 + y(u)) for u in xs]
    path(s, left + [(760 - a, b) for a, b in reversed(left)], BLUE, 5)
    for x in (80, 680):
        path(s, [(x, 74), (x - 12, 96), (x + 12, 96)], INK, 2, fill=GREY, shut=True)
    arrow(s, 380, 30, 380, 90, RED, 3.5); s.text(392, 42, '6 kN', size=14, color=RED, anchor='start')
    s.line(380, 20, 380, 300, color=RED, width=1.6, dash='7 5')
    s.rect(368, 190, 12, 90, GREY)
    path(s, [(380 + 300 * u, 245 - 26 * (3 * u * u - u ** 3) / 2) for u in span(0, 1)], BLUE, 5)
    arrow(s, 680, 285, 680, 228, GREEN, 3.5); s.text(690, 278, '3 kN', size=14, color=GREEN, anchor='start')
    s.text(200, 150, 'whole beam: 9.6 mm', size=14, weight='bold'); s.text(530, 185, 'half beam: 9.6 mm', size=14, weight='bold')
    s.text(200, 235, 'at the mirror line the beam', size=13); s.text(200, 255, 'stays level: a built-in end', size=13)
    s.save('ce-half-beam.svg', OUT)


def quarter_plate():
    assert 40000 / 4 == 10000
    s = Svg(760, 330, 'A plate with a hole in the middle, pulled at both ends. It has two mirror lines, so a quarter is enough. On each cut edge, small rollers stop the material crossing the line '
                      'but let it slide along it')
    s.rect(70, 80, 300, 150, PALE, stroke=INK, width=2); s.circle(220, 155, 32, '#ffffff', INK)
    s.line(220, 60, 220, 250, color=RED, width=1.6, dash='7 5'); s.line(50, 155, 390, 155, color=RED, width=1.6, dash='7 5')
    for y in (100, 155, 210):
        arrow(s, 372, y, 412, y, INK, 2.2); arrow(s, 68, y, 28, y, INK, 2.2)
    s.path('M 554 90 L 700 90 L 700 220 L 554 220 Z', INK, width=0.1, fill=PALE)
    s.path('M 500 90 L 700 90 L 700 230 L 545 230 A 45 45 0 0 0 500 185 Z', INK, width=2, fill=PALE)
    s.rect(554, 90, 1, 1, PALE)
    for y in (102, 126, 150, 174):
        s.circle(493, y, 6, '#ffffff', RED)
    for x in (558, 588, 618, 648, 678):
        s.circle(x, 237, 6, '#ffffff', RED)
    for y in (110, 160, 210):
        arrow(s, 702, y, 740, y, INK, 2.2)
    s.text(220, 285, 'whole: 40 000 nodes', size=14, weight='bold'); s.text(610, 285, 'a quarter: 10 000 nodes', size=14, weight='bold')
    s.text(610, 65, 'rollers on the two cut edges', size=13, color=RED)
    s.save('ce-quarter-plate.svg', OUT)


def half_ring():
    p_, r, t = 1.5, 300, 6
    close(p_ * r / t, 75, 1e-9)
    s = Svg(760, 310, 'Half of a pipe, cut along its middle. The pressure pushes up on a width of 2r, and the two cut walls pull down, each t thick. Balance gives a stress of 75 MPa')
    cx, cy, R = 240, 210, 130
    s.path(f'M {cx - R} {cy} A {R} {R} 0 0 1 {cx + R} {cy}', INK, width=12)
    for dx in (-90, -45, 0, 45, 90):
        arrow(s, cx + dx, cy - 5, cx + dx, cy - 60, BLUE, 2.4)
    for x in (cx - R, cx + R):
        arrow(s, x, cy + 4, x, cy + 62, RED, 3.5)
    s.text(cx, cy + 20, 'pressure 1.5 MPa', size=13, color=BLUE); s.text(cx, cy + 58, 'the two walls pull equally', size=13, color=RED)
    rows_text(s, 460, 90, [('push: p × 2r', BLUE), ('pull: σ × 2t', RED), ('σ = pr/t', INK), ('  = 1.5 × 300 / 6', INK), ('  = 75 MPa', RED)])
    s.save('ce-half-ring.svg', OUT)


def split_load():
    P = 12
    R = (P * 0.75, P * 0.25)
    sym, anti = (6, 6), (P / 2 * 0.75 - P / 2 * 0.25, P / 2 * 0.25 - P / 2 * 0.75)
    assert R == (9, 3) and anti == (3, -3) and tuple(a + b for a, b in zip(sym, anti)) == R
    s = Svg(760, 390, 'A lopsided load of 12 kN at a quarter of the span, split into two easy cases. Two loads of 6 kN pushing down give supports 6 and 6. One load down and one up give 3 and −3. '
                      'Added together they give 9 and 3')
    for y, loads, r, lab in ((70, ((0.25, 12),), ('9', '3'), 'the real load'), (190, ((0.25, 6), (0.75, 6)), ('6', '6'), 'even part'), (310, ((0.25, 6), (0.75, -6)), ('3', '−3'), 'odd part')):
        s.rect(200, y, 400, 10, PALE, stroke=INK, width=1.5)
        for u, f in loads:
            x, n = 200 + 400 * u, 20 + abs(f) * 2.4
            if f > 0:
                arrow(s, x, y - n, x, y - 2, RED, 3); s.text(x + 10, y - n + 8, f'{f} kN', size=13, color=RED, anchor='start')
            else:
                arrow(s, x, y + 12 + n, x, y + 13, RED, 3); s.text(x + 10, y + n + 10, f'{-f} kN', size=13, color=RED, anchor='start')
        for x, v in zip((200, 600), r):
            path(s, [(x, y + 11), (x - 9, y + 27), (x + 9, y + 27)], INK, 1.5, fill=GREY, shut=True); s.text(x, y + 44, v, size=14, color=GREEN, weight='bold')
        s.text(90, y + 8, lab, size=14, weight='bold')
    s.text(90, 135, '=', size=24); s.text(90, 255, '+', size=24)
    s.save('ce-split-load.svg', OUT)


def buckle_modes():
    s = Svg(760, 310, 'An arch pressed down in the middle can fail in two ways. In the even way both sides sink together. In the lopsided way one side sinks and the other rises, and that '
                      'happens at a lower load. A half model can only show the even way')
    for cx, f, lab, col in ((200, lambda u: 80 * (1 - u * u) - 38 * (1 - u * u) ** 2, 'even: a half model sees it', GREEN),
                            (560, lambda u: 80 * (1 - u * u) + 32 * math.sin(math.pi * u), 'lopsided: a half model misses it', RED)):
        path(s, [(cx + 140 * u, 200 - 80 * (1 - u * u)) for u in span(-1, 1)], GREY, 2, dash='6 4')
        path(s, [(cx + 140 * u, 200 - f(u)) for u in span(-1, 1)], col, 4)
        arrow(s, cx, 55, cx, 200 - f(0) - 6, INK, 3)
        for x in (cx - 140, cx + 140):
            path(s, [(x, 202), (x - 10, 220), (x + 10, 220)], INK, 1.5, fill=GREY, shut=True)
        s.text(cx, 260, lab, size=14, color=col, weight='bold')
    s.save('ce-buckle-modes.svg', OUT)


# ================= lesson 23 =================
ALPHA_S, ALPHA_A = 12e-6, 23e-6


def lid():
    s = Svg(760, 270, 'A tight metal lid on a glass jar. Under hot water the metal grows more than the glass, so the lid gets loose')
    for cx, w, lab, sub in ((200, 104, 'cold', 'tight'), (540, 122, 'under hot water', 'loose')):
        s.rect(cx - 50, 95, 100, 115, '#ecfeff', stroke=INK, width=2)
        s.path(f'M {cx - w / 2} 112 L {cx - w / 2} 78 L {cx + w / 2} 78 L {cx + w / 2} 112', RED if w > 110 else GREY, width=7)
        s.text(cx, 238, lab, size=15, weight='bold'); s.text(cx, 258, sub, size=14, color=GREEN if w > 110 else RED)
    for dx in (-20, 0, 20):
        s.path(f'M {540 + dx} 25 q 6 10 0 20 q -6 10 0 20', BLUE, width=2.5)
    s.text(370, 95, 'metal grows', size=13); s.text(370, 113, 'more than glass', size=13)
    s.save('ce-lid.svg', OUT)


def free_fixed():
    e = ALPHA_S * 30
    close(e * 10000, 3.6, 1e-9); close(-200000 * e, -72, 1e-9)
    gap = 200000 * (3.6 - 2) / 10000
    close(gap, 32, 1e-9)
    s = Svg(760, 350, 'A 10 m steel rail warmed by 30 °C in three cases. Free, it grows 3.6 mm and has no stress. Held at both ends, it cannot grow and is squeezed with 72 MPa. With a gap of 2 mm, it '
                      'grows 2 mm, meets the wall and is squeezed with 32 MPa')
    for y, w, wall, a, b, col in ((50, 340, None, 'free: grows 3.6 mm', 'stress 0', GREEN), (150, 300, 372, 'held: cannot grow', 'stress −72 MPa', RED), (250, 322, 394, 'gap of 2 mm: grows 2 mm', 'stress −32 MPa', ORANGE)):
        s.rect(58, y - 14, 14, 68, GREY); s.rect(72, y, w, 40, PINK, stroke=INK)
        s.path(f'M 72 {y} L 372 {y} L 372 {y + 40} L 72 {y + 40} Z', INK, width=1.5, dash='5 4')
        if wall:
            s.rect(wall, y - 14, 14, 68, GREY)
        s.text(440, y + 16, a, size=14, anchor='start', weight='bold'); s.text(440, y + 38, b, size=14, color=col, anchor='start')
    s.text(222, 330, 'dashed: the cold length', size=13, color=GREY)
    s.save('ce-free-fixed.svg', OUT)


def bolt_tube():
    EA = 200000 * 140
    assert EA == 70000 * 400 == 28000000
    F = (ALPHA_A - ALPHA_S) * 50 / (1 / EA + 1 / EA)
    close(F, 7700, 1e-6); close(F / 140, 55, 1e-6); close(F / 400, 19.25, 1e-6)
    close(ALPHA_S * 50 + F / EA, ALPHA_A * 50 - F / EA, 1e-12)
    s = Svg(760, 310, 'A steel bolt through an aluminium tube, warmed by 50 °C. The aluminium wants to grow more, so it pulls the bolt longer and is squeezed back itself. The bolt is pulled with '
                      '55 MPa and the tube squeezed with 19 MPa')
    s.rect(130, 70, 330, 28, '#e5e7eb', stroke=INK); s.rect(130, 152, 330, 28, '#e5e7eb', stroke=INK)
    s.rect(96, 112, 398, 26, PALE, stroke=BLUE, width=2)
    s.rect(100, 55, 30, 140, GREY); s.rect(460, 55, 30, 140, GREY)
    arrow(s, 280, 125, 200, 125, RED, 3); arrow(s, 310, 125, 390, 125, RED, 3)
    for y in (84, 166):
        arrow(s, 140, y, 210, y, ORANGE, 3); arrow(s, 450, y, 380, y, ORANGE, 3)
    s.text(295, 89, 'aluminium', size=13); s.text(295, 171, 'aluminium', size=13); s.text(295, 220, 'steel bolt inside', size=13, color=BLUE)
    rows_text(s, 520, 90, [('force in each: 7700 N', INK), ('bolt: +55 MPa', RED), ('tube: −19.25 MPa', ORANGE), ('both end up the same length', GREY)])
    s.save('ce-bolt-tube.svg', OUT)


def glass():
    sig = 70000 * 9e-6 * 60 / (1 - 0.22)
    close(70000 * 9e-6 * 60, 37.8, 1e-9); close(sig, 48.5, 0.05)
    s = Svg(760, 310, 'Cold water on a hot glass dish. The thin skin cools and wants to shrink, but the hot glass below will not let it, so the skin is pulled with 48 MPa in both directions. '
                      'A dish taken slowly from hot to cold has almost no stress')
    s.rect(80, 130, 330, 100, PINK, stroke=INK, width=2); s.rect(80, 130, 330, 18, '#93c5fd', stroke=INK)
    for x in (130, 200, 270, 340):
        s.path(f'M {x} 70 q 6 10 0 20 q -6 10 0 20', BLUE, width=2.5)
    arrow(s, 245, 139, 110, 139, RED, 3); arrow(s, 245, 139, 380, 139, RED, 3)
    s.text(245, 50, 'cold water', size=14, color=BLUE); s.text(245, 192, 'hot glass, holds its size', size=14)
    s.path('M 245 130 l 5 10 l -6 8 l 4 10', INK, width=2.5)
    rows_text(s, 440, 110, [('the skin wants to shrink', BLUE), ('one way only: 37.8 MPa', INK), ('both ways: 37.8 / 0.78 = 48.5 MPa', RED), ('ordinary glass breaks', GREY), ('at about 40 MPa', GREY)])
    s.save('ce-glass.svg', OUT)


# ================= lesson 24 =================
def slip():
    s = Svg(760, 310, 'Rows of atoms in a metal in three states. At rest they sit in line. Pushed a little, the rows lean and spring back. Pushed hard, the top rows slip along by one whole place, '
                      'and there they fit just as well, so they stay')
    for cx, sh, lab, sub, col in ((60, 0, 'at rest', '', INK), (310, 0.3, 'pushed a little', 'springs back', GREEN), (560, None, 'pushed hard', 'slipped by one place, stays', RED)):
        for j in range(4):
            for i in range(5):
                off = (34 if j >= 2 else 0) if sh is None else sh * 14 * j
                s.circle(cx + 34 * i + off, 200 - 34 * j, 13, PALE if not (sh is None and j >= 2) else SAND, INK)
        s.text(cx + 68, 245, lab, size=15, weight='bold'); s.text(cx + 68, 267, sub, size=13, color=col)
        if sh != 0:
            arrow(s, cx + 30, 65, cx + 130, 65, RED, 3)
    s.line(540, 149, 745, 149, color=RED, width=2, dash='5 4')
    s.save('ce-slip.svg', OUT)


def true_stress():
    close(40000 / 100, 400, 0); close(100 * 50 / 60, 83.33, 0.005); close(40000 / (100 * 50 / 60), 480, 1e-9); close(math.log(1.2), 0.182, 0.0005)
    K, n = 500, 0.2
    tr = lambda e: K * e ** n
    close(tr(0.1), 315.5, 0.05); close(tr(0.05), 274.6, 0.05)
    eng = lambda e: tr(e) * math.exp(-e)
    best = max(span(0.01, 0.6, 5900), key=eng)
    close(best, 0.2, 0.0002); close(eng(0.2), 296.7, 0.05)
    s = Svg(760, 360, 'True stress and engineering stress for a metal that follows 500 times strain to the power 0.2. The true stress keeps climbing. The engineering stress, load over first area, '
                      'reaches its top of 297 MPa at a true strain of 0.2 and then falls, because the bar thins at a neck')
    p = Plot(s, 80, 30, 400, 270, 0, 0.5, 0, 500)
    p.axes([0, 0.1, 0.2, 0.3, 0.4, 0.5], [0, 100, 200, 300, 400, 500], 'true strain', 'stress (MPa)')
    es = [0.5 * (i / 100) ** 2 for i in range(1, 101)]
    p.curve([(e, tr(e)) for e in es], BLUE); p.curve([(e, eng(e)) for e in es], ORANGE)
    p.dot(0.2, eng(0.2), RED); p.dot(0.1, tr(0.1), BLUE)
    x, y = p.P(0.2, eng(0.2)); s.text(x, y + 24, 'neck starts', size=13, color=RED)
    x, y = p.P(0.1, tr(0.1)); s.text(x - 6, y - 12, '315', size=13, color=BLUE, anchor='end')
    rows_text(s, 510, 100, [('true: 500 ε^0.2', BLUE), ('engineering: load ÷ first area', ORANGE), ('top at ε = n = 0.2', RED)])
    s.save('ce-true-stress.svg', OUT)


def plastic_hinge():
    b, h, sy = 50, 100, 250
    My, Mp = sy * b * h * h / 6 / 1e6, sy * b * h * h / 4 / 1e6
    close(My, 20.83, 0.005); close(Mp, 31.25, 1e-9); close(Mp / My, 1.5, 1e-12)
    s = Svg(760, 330, 'Stress across a steel beam 100 mm deep as the bending grows. At 20.8 kN·m only the two faces reach the yield stress. Then the yielded part spreads inwards. At 31.25 kN·m the whole '
                      'section has yielded and it turns like a hinge')
    top, bot = 60, 220
    m = (top + bot) / 2
    for cx, core, a, c in ((150, 1.0, 'faces just yield', '20.8 kN·m'), (380, 0.5, 'yield spreads', 'in between'), (610, 0.0, 'all yielded: a hinge', '31.25 kN·m')):
        hh = (bot - top) / 2
        c_ = core * hh
        path(s, [(cx, top), (cx + 80, top), (cx + 80, m - c_), (cx, m)], RED, 2, fill=PINK, shut=True)
        path(s, [(cx, bot), (cx - 80, bot), (cx - 80, m + c_), (cx, m)], BLUE, 2, fill=PALE, shut=True)
        s.line(cx, top - 10, cx, bot + 10, width=2)
        s.text(cx, 260, a, size=14, weight='bold'); s.text(cx, 282, c, size=14, color=GREEN)
    s.text(232, 52, '250 MPa', size=12, color=RED, anchor='middle')
    s.text(380, 315, 'the hinge comes at 1.5 times the first yield', size=13, color=GREY)
    s.save('ce-plastic-hinge.svg', OUT)


def toothpaste():
    L, R, ty = 0.1, 0.005, 200
    close(2 * L * ty / R, 8000, 1e-9); close(2 * L * ty / 16000, 0.0025, 1e-12)
    s = Svg(760, 320, 'Toothpaste in a tube 10 mm wide pushed with 16 000 Pa. The shear stress is 0 in the middle and 400 Pa at the wall. Where it is under 200 Pa, within 2.5 mm of the middle, the paste '
                      'moves as one solid plug. Only the outside layer flows')
    s.rect(60, 50, 330, 14, GREY); s.rect(60, 224, 330, 14, GREY)
    s.rect(60, 104, 330, 80, SAND)
    cy, H = 144, 80
    for i in range(-7, 8):
        u = i / 8
        v = 1 if abs(u) <= 0.5 else 1 - ((abs(u) - 0.5) / 0.5) ** 2
        arrow(s, 90, cy + H * u, 90 + 150 * v, cy + H * u, ORANGE if abs(u) > 0.5 else RED, 2, 7)
    s.text(320, 149, 'solid plug', size=14, weight='bold'); s.text(320, 86, 'flows here', size=13); s.text(320, 211, 'flows here', size=13)
    x0 = 480
    s.line(x0, 64, x0, 224, width=1.5); path(s, [(x0 + 160, 64), (x0, 144), (x0 + 160, 224)], BLUE, 2.5)
    s.line(x0 + 80, 64, x0 + 80, 224, color=RED, width=1.5, dash='5 4')
    s.text(x0 + 80, 246, '200 Pa: it yields', size=13, color=RED); s.text(x0 + 160, 52, '400 Pa', size=13, color=BLUE)
    s.text(x0 + 90, 280, 'shear stress across the tube', size=13); s.text(225, 280, 'speed across the tube', size=13)
    s.save('ce-toothpaste.svg', OUT)


def creep():
    s = Svg(760, 350, 'Strain against time for a hot metal under a steady load, an example curve. It stretches at once, then the creep slows down, then goes on at a steady rate for most of its life, and at the '
                      'end speeds up until the part breaks')
    f = lambda t: 1 + 0.8 * (1 - math.exp(-t / 0.7)) + 0.22 * t + 0.0016 * math.exp((t - 4.5) * 1.35) * 9
    p = Plot(s, 80, 30, 420, 260, 0, 10, 0, 6)
    pts = [(t, f(t)) for t in span(0, 10, 200) if f(t) <= 5.8]
    p.axes([], [], 'time', 'strain')
    p.curve(pts, BLUE); p.dot(*pts[-1], RED)
    p.curve([(0, 0), (0, 1)], BLUE, width=4)
    for t in (1.8, 7):
        p.curve([(t, 0), (t, 6)], GREY, width=1.2, dash='5 4')
    for t, lab in ((0.95, 'slows'), (4.4, 'steady'), (8.3, 'speeds up')):
        x, y = p.P(t, 0.35); s.text(x, y, lab, size=13)
    rows_text(s, 530, 90, [('1. primary: slows down', INK), ('2. secondary: steady rate', INK), ('3. tertiary: runs away', RED), ('design for stage 2', GREEN)])
    s.save('ce-creep.svg', OUT)


# ================= lesson 25 =================
E1, E2, G12, NU12 = 140.0, 10.0, 5.0, 0.3


def wood():
    s = Svg(760, 280, 'A piece of wood struck by an axe in two ways. Along the grain it splits at once. Across the grain the axe only makes a mark. The wood is the same; the direction is not')
    for ox, along in ((120, True), (460, False)):
        s.rect(ox, 90, 170, 110, SAND, stroke=INK, width=2)
        if along:
            for i in range(1, 9):
                s.line(ox + 19 * i, 92, ox + 19 * i, 198, color='#b45309', width=1.3)
            path(s, [(ox + 78, 90), (ox + 85, 198), (ox + 92, 90)], INK, 2, fill='#ffffff', shut=True)
        else:
            for i in range(1, 6):
                s.line(ox + 2, 90 + 18 * i, ox + 168, 90 + 18 * i, color='#b45309', width=1.3)
            path(s, [(ox + 78, 90), (ox + 85, 100), (ox + 92, 90)], INK, 2, fill='#ffffff', shut=True)
        path(s, [(ox + 70, 45), (ox + 100, 45), (ox + 85, 88)], INK, 2, fill=GREY, shut=True)
    s.text(205, 235, 'along the grain: splits', size=15, weight='bold', color=RED); s.text(545, 235, 'across the grain: a mark', size=15, weight='bold', color=GREEN)
    s.save('ce-wood.svg', OUT)


def lamina():
    close(NU12 * E2 / E1, 0.0214, 0.00005); close(280 / 140000, 0.002, 0); close(-0.3 * 0.002, -0.0006, 1e-12)
    close(20 / 10000, 0.002, 0); close(-0.3 / 140000 * 20, -4.3e-5, 1e-6)
    s = Svg(760, 320, 'A sheet of carbon fibre pulled in two directions. Along the fibres it takes 280 MPa to stretch it by 0.002. Across them 20 MPa is enough. That is 14 times easier')
    for ox, oy, w, h, along in ((80, 90, 220, 100, True), (470, 90, 180, 100, False)):
        s.rect(ox, oy, w, h, '#e5e7eb', stroke=INK, width=2)
        for i in range(1, 8):
            s.line(ox + 3, oy + h * i / 8, ox + w - 3, oy + h * i / 8, color=INK, width=3)
        if along:
            arrow(s, ox + w + 4, oy + h / 2, ox + w + 55, oy + h / 2, RED, 4); arrow(s, ox - 4, oy + h / 2, ox - 55, oy + h / 2, RED, 4)
        else:
            arrow(s, ox + w / 2, oy - 4, ox + w / 2, oy - 45, RED, 3); arrow(s, ox + w / 2, oy + h + 4, ox + w / 2, oy + h + 45, RED, 3)
    s.text(190, 70, 'along: 280 MPa', size=14, color=RED); s.text(575, 62, 'across: 20 MPa', size=14, color=RED, anchor='start')
    s.text(190, 265, 'stretch 0.002', size=14, weight='bold'); s.text(560, 265, 'stretch 0.002', size=14, weight='bold')
    s.text(380, 300, '140 GPa against 10 GPa: 14 times stiffer along the fibres', size=14)
    s.save('ce-lamina.svg', OUT)


def mixture():
    f, Ef, Em = 0.6, 230, 3.5
    para, ser = f * Ef + (1 - f) * Em, 1 / (f / Ef + (1 - f) / Em)
    close(para, 139.4, 1e-9); close(ser, 8.55, 0.006)
    s = Svg(760, 350, 'Stiffness of a carbon and plastic sheet against how much of it is fibre. Along the fibres it climbs in a straight line and is 139 GPa at 60 % fibre. Across them it stays low, 8.6 GPa '
                      'at 60 %, because the soft plastic does the stretching')
    p = Plot(s, 80, 30, 400, 260, 0, 1, 0, 240)
    p.axes([0, 0.2, 0.4, 0.6, 0.8, 1], [0, 50, 100, 150, 200], 'share of fibre', 'stiffness (GPa)')
    p.curve([(0, Em), (1, Ef)], BLUE); p.curve([(v, 1 / (v / Ef + (1 - v) / Em)) for v in span(0, 1, 300)], ORANGE)
    p.dot(0.6, para, RED); p.dot(0.6, ser, RED)
    x, y = p.P(0.6, para); s.text(x - 10, y - 8, '139', size=13, color=RED, anchor='end'); x, y = p.P(0.6, ser); s.text(x, y - 10, '8.6', size=13, color=RED)
    rows_text(s, 510, 100, [('along: share the load', BLUE), ('across: share the stretch', ORANGE), ('fibre 230 GPa, plastic 3.5 GPa', GREY)])
    s.save('ce-mixture.svg', OUT)


def ex(deg):
    c, d = math.cos(math.radians(deg)), math.sin(math.radians(deg))
    return 1 / (c ** 4 / E1 + d ** 4 / E2 + (1 / G12 - 2 * NU12 / E1) * c * c * d * d)


def off_axis():
    close(ex(0), 140, 1e-9); close(ex(90), 10, 1e-9); close(ex(45), 13.2, 0.05); close(ex(10), 79.8, 0.05)
    s = Svg(760, 350, 'Stiffness of a carbon fibre sheet against the angle between the pull and the fibres. It is 140 GPa at 0°, 80 GPa at only 10°, 13 GPa at 45° and 10 GPa at 90°')
    p = Plot(s, 80, 30, 400, 260, 0, 90, 0, 150)
    p.axes([0, 15, 30, 45, 60, 75, 90], [0, 50, 100, 150], 'angle to the fibres (degrees)', 'stiffness (GPa)')
    p.curve([(a, ex(a)) for a in span(0, 90, 180)], BLUE)
    for a, dx, dy in ((0, 10, 6), (10, 10, 0), (45, 0, -12), (90, -4, -12)):
        p.dot(a, ex(a), RED); x, y = p.P(a, ex(a)); s.text(x + dx, y + dy, f'{ex(a):.0f}', size=13, color=RED, anchor='start' if a < 20 else 'middle')
    rows_text(s, 510, 100, [('0°: 140 GPa', INK), ('10° off: 80, much of it gone', RED), ('45°: 13 GPa', INK), ('90°: 10 GPa', INK)])
    s.save('ce-off-axis.svg', OUT)


def plywood():
    close((140 + 10) / 2, 75, 0)
    s = Svg(760, 290, 'Four thin sheets stacked with the fibres turned by 90° each time, as in plywood. One sheet alone is stiff in one direction only. The stack is about 75 GPa both ways')
    for i, along in enumerate((True, False, True, False)):
        dx, y = 0, 215 - 42 * i
        q = lambda u, v: (110 + 230 * u + 80 * v, y - 34 * v)
        path(s, [q(0, 0), q(1, 0), q(1, 1), q(0, 1)], INK, 1.8, fill='#e5e7eb' if along else SAND, shut=True)
        for k in range(1, 8):
            u = k / 8
            a, b = (q(0, u), q(1, u)) if along else (q(u, 0), q(u, 1))
            s.line(*a, *b, color=INK if along else '#b45309', width=1.8)
        s.text(440, y - 10, '0°: along' if along else '90°: across', size=13, anchor='start')
    rows_text(s, 560, 90, [('about (140 + 10) / 2', INK), ('= 75 GPa both ways', RED), ('weaker than 140,', GREY), ('but no weak direction', GREEN)])
    s.save('ce-plywood.svg', OUT)


ALL = (zoom, plateau, knudsen, ingredients, cuts, bridge, directions, independent, matrix_row, box_volume, turned_axes, stress_tables, stress_split, three_tables, doors, leibniz, narrowing, tank, jet, turbine,
       road, nozzle, stretching, two_gradients, butterfly, half_beam, quarter_plate, half_ring, split_load, buckle_modes, lid, free_fixed, bolt_tube, glass,
       slip, true_stress, plastic_hinge, toothpaste, creep, wood, lamina, mixture, off_axis, plywood)

if __name__ == '__main__':
    for f in ALL:
        f()
    print(f'continuum extra (01, 02, 20-25): {len(ALL)} pictures drawn, all numbers asserted')
