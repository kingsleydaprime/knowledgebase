"""Draw the game-development pictures (Rooftop Runner, lessons 01-20), and check their numbers.

    python3 scripts/diagrams/gamedev.py      # run from the vault root

Each rule the lessons teach (the fixed-timestep loop, running, the jump arc, tile collisions,
coyote time, the camera, the goat) is ported here from workspace/rooftop-runner/src and run,
and every number a lesson prints is asserted before anything is drawn.
Output: game-development/images/gd-*.svg, plus game-development/data/ada-sheet.svg and level1.txt.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from svgkit import INK, Svg, save_dot  # noqa: E402

OUT = os.path.join('game-development', 'images')
DATA = os.path.join('game-development', 'data')
BLUE, ORANGE, GREEN, PURPLE, RED, GREY = '#2563eb', '#f59e0b', '#059669', '#7c3aed', '#dc2626', '#6b7280'
LIGHT, FILL, SKY, ROOF, PUFF = '#e5e7eb', '#dbeafe', '#e0f2fe', '#b45309', '#facc15'


def arrow(s, x1, y1, x2, y2, col=INK, w=2):
    s.line(x1, y1, x2, y2, color=col, width=w)
    a = math.atan2(y2 - y1, x2 - x1)
    for d in (2.6, -2.6):
        s.line(x2, y2, x2 - 10 * math.cos(a + d / 6), y2 - 10 * math.sin(a + d / 6), color=col, width=w)


def box(s, x, y, w, h, text, col=BLUE, size=13, sub=None):
    s.rect(x, y, w, h, col, opacity=0.13, stroke=col, width=1.5)
    s.text(x + w / 2, y + (h / 2 + 5 if not sub else h / 2 - 3), text, size=size, weight='bold')
    if sub:
        s.text(x + w / 2, y + h / 2 + 15, sub, size=11, color=GREY)


def close(a, b, tol=1e-6):
    return abs(a - b) <= tol


# ------------------------------------------------------------------ the rules, ported from src/
DT = 1 / 60
TILE = 32
VIEW_W, VIEW_H = 640, 352
GRAVITY, RUN_SPEED, RUN_ACCEL, STOP_DECEL = 1800, 220, 2000, 2400
JUMP_SPEED, MAX_FALL, COYOTE_STEPS, BUFFER_STEPS, JUMP_CUT = 620, 900, 6, 6, 0.5
EPS = 0.001

LEVEL = """
........................................
........................................
................*.*.....................
...............#####.........*..........
........*.............###...###.......F.
.......###.......................######.
..*...........................*.........
.P...####...G..##.........#####.........
########..##########...########...######
########..##########...########...######
########..##########...########...######
""".strip().split('\n')
assert all(len(r) == 40 for r in LEVEL) and len(LEVEL) == 11


def to_tile(px):
    return math.floor(px / TILE)


def solid(tx, ty, level=LEVEL):
    if tx < 0 or tx >= len(level[0]):
        return True
    if ty < 0 or ty >= len(level):
        return False
    return level[ty][tx] == '#'


def advance(acc, frame_time):
    acc += min(frame_time, 0.25)
    steps = 0
    while acc >= DT:
        acc -= DT
        steps += 1
    return acc, steps, acc / DT


def approach(v, target, d):
    return min(v + d, target) if v < target else max(v - d, target)


def move_x(b, dx, level=LEVEL):
    b['x'] += dx
    top, bottom = to_tile(b['y']), to_tile(b['y'] + b['h'] - EPS)
    if dx > 0:
        tx = to_tile(b['x'] + b['w'] - EPS)
        for ty in range(top, bottom + 1):
            if solid(tx, ty, level):
                b['x'] = tx * TILE - b['w']; b['vx'] = 0; return True
    elif dx < 0:
        tx = to_tile(b['x'])
        for ty in range(top, bottom + 1):
            if solid(tx, ty, level):
                b['x'] = (tx + 1) * TILE; b['vx'] = 0; return True
    return False


def move_y(b, dy, level=LEVEL):
    b['y'] += dy
    left, right = to_tile(b['x']), to_tile(b['x'] + b['w'] - EPS)
    if dy > 0:
        ty = to_tile(b['y'] + b['h'] - EPS)
        for tx in range(left, right + 1):
            if solid(tx, ty, level):
                b['y'] = ty * TILE - b['h']; b['vy'] = 0; b['on'] = True; return True
    elif dy < 0:
        ty = to_tile(b['y'])
        for tx in range(left, right + 1):
            if solid(tx, ty, level):
                b['y'] = (ty + 1) * TILE; b['vy'] = 0; return True
    return False


def overlaps(a, b):
    return a[0] < b[0] + b[2] and b[0] < a[0] + a[2] and a[1] < b[1] + b[3] and b[1] < a[1] + a[3]


def overlap_amount(a, b):
    dx = min(a[0] + a[2], b[0] + b[2]) - max(a[0], b[0])
    dy = min(a[1] + a[3], b[1] + b[3]) - max(a[1], b[1])
    return max(0, dx), max(0, dy)


# ------------------------------------------------------------------ lesson 01: the frame budget
def lesson01():
    budget = 1000 / 60
    assert close(round(budget, 2), 16.67) and close(round(1000 / 144, 1), 6.9)
    parts = [('input + game logic', 3.5, BLUE), ('physics', 2.5, PURPLE), ('AI', 1.5, GREEN),
             ('drawing', 6.0, ORANGE)]
    used = sum(p[1] for p in parts)
    assert close(used, 13.5) and close(round(budget - used, 2), 3.17)
    s = Svg(720, 230, 'One frame at 60 frames a second is 16.67 ms; an example split leaves 3.17 ms spare')
    s.text(360, 28, 'One frame at 60 fps: 16.67 ms for everything', size=16, weight='bold')
    x0, scale = 40, 640 / budget
    x = x0
    for name, ms, col in parts:
        w = ms * scale
        s.rect(x, 60, w, 56, col, opacity=0.25, stroke=col, width=1.5)
        s.text(x + w / 2, 84, name, size=12, weight='bold')
        s.text(x + w / 2, 102, f'{ms} ms', size=11, color=GREY)
        x += w
    s.rect(x, 60, x0 + 640 - x, 56, LIGHT, stroke=GREY)
    s.text((x + x0 + 640) / 2, 92, '3.17 ms spare', size=12, color=GREY)
    s.line(x0 + 640, 50, x0 + 640, 140, color=RED, width=2.5)
    s.text(x0 + 640, 156, '16.67 ms: the next frame is due', size=12, color=RED, anchor='end')
    s.text(360, 196, 'Go past the red line and this frame is late: the player sees a stutter.', size=13)
    s.text(360, 216, 'At 144 Hz the line moves in to 6.9 ms.', size=12, color=GREY)
    s.save('gd-frame-budget.svg', OUT)


# ------------------------------------------------------------------ lesson 02: the loop
def lesson02():
    s = Svg(560, 300, 'The game loop: read input, update the world, draw, then go round again, about 60 times a second')
    s.text(280, 28, 'The game loop, about 60 times a second', size=16, weight='bold')
    cx, cy, r = 280, 165, 95
    stops = [('read input', -90, GREY), ('update the world', 30, BLUE), ('draw the picture', 150, ORANGE)]
    pts = []
    for name, ang, col in stops:
        a = math.radians(ang)
        x, y = cx + r * math.cos(a), cy + r * math.sin(a)
        pts.append((x, y))
        box(s, x - 75, y - 20, 150, 40, name, col)
    for i in range(3):
        a1, a2 = math.radians(stops[i][1] + 40), math.radians(stops[(i + 1) % 3][1] - 40)
        x1, y1 = cx + r * math.cos(a1), cy + r * math.sin(a1)
        x2, y2 = cx + r * math.cos(a2), cy + r * math.sin(a2)
        arrow(s, x1, y1, x2, y2)
    s.text(cx, cy + 5, 'one frame', size=13, color=GREY)
    s.save('gd-game-loop.svg', OUT)


# ------------------------------------------------------------------ lesson 03: canvas coordinates
def lesson03():
    s = Svg(700, 400, 'The 640 by 352 canvas: x grows to the right, y grows downwards, and Ada is a 20 by 28 box at (100, 200)')
    ox, oy, k = 30, 30, 1.0
    s.rect(ox, oy, 640, 352, SKY, stroke=INK, width=1.5)
    for x in range(0, 641, 64):
        s.line(ox + x, oy, ox + x, oy + 352, color=LIGHT, width=1)
    for y in range(0, 353, 64):
        s.line(ox, oy + y, ox + 640, oy + y, color=LIGHT, width=1)
    arrow(s, ox, oy, ox + 120, oy, col=RED, w=2.5)
    arrow(s, ox, oy, ox, oy + 120, col=RED, w=2.5)
    s.text(ox + 128, oy + 18, 'x grows right', size=12, color=RED, anchor='start')
    s.text(ox + 8, oy + 140, 'y grows DOWN', size=12, color=RED, anchor='start')
    s.text(ox + 6, oy - 8, '(0, 0)', size=12, anchor='start')
    s.rect(ox + 100, oy + 200, 20, 28, BLUE, stroke=INK)
    s.line(ox, oy + 200, ox + 100, oy + 200, color=BLUE, dash='4 3')
    s.line(ox + 100, oy, ox + 100, oy + 200, color=BLUE, dash='4 3')
    s.text(ox + 126, oy + 198, 'fillRect(100, 200, 20, 28)', size=12, color=BLUE, anchor='start')
    s.text(ox + 640, oy + 370, '(640, 352)', size=12, anchor='end')
    s.save('gd-canvas-coords.svg', OUT)


# ------------------------------------------------------------------ lesson 04: per-frame vs per-second
def lesson04():
    per_frame = 3
    at60, at144 = per_frame * 60, per_frame * 144
    assert (at60, at144) == (180, 432)
    with_dt = RUN_SPEED * 1.0
    steps144 = sum(RUN_SPEED * (1 / 144) for _ in range(144))
    assert close(with_dt, 220) and close(steps144, 220, 1e-9)
    s = Svg(760, 260, 'After one second, x += 3 each frame moves 180 px at 60 Hz but 432 px at 144 Hz; x += 220 * dt moves 220 px on both')
    s.text(380, 26, 'Distance after 1 second', size=16, weight='bold')
    rows = [('x += 3 per frame, 60 Hz', at60, RED), ('x += 3 per frame, 144 Hz', at144, RED),
            ('x += 220 × dt, 60 Hz', 220, GREEN), ('x += 220 × dt, 144 Hz', 220, GREEN)]
    for i, (name, d, col) in enumerate(rows):
        y = 50 + i * 48
        s.text(220, y + 22, name, size=13, anchor='end')
        s.rect(232, y + 6, d, 26, col, opacity=0.3, stroke=col)
        s.text(240 + d, y + 24, f'{d:g} px', size=12, anchor='start')
    s.save('gd-frame-rate-movement.svg', OUT)


# ------------------------------------------------------------------ lesson 05: the accumulator
ACC_FRAMES = [0.010, 0.010, 0.010, 0.050]


def acc_trace():
    acc, out = 0.0, []
    for ft in ACC_FRAMES:
        before = acc + ft
        acc, steps, alpha = advance(acc, ft)
        out.append((ft, before, steps, acc, alpha))
    return out


def lesson05():
    tr = acc_trace()
    assert [t[2] for t in tr] == [0, 1, 0, 3]
    assert [round(t[3] * 1000, 2) for t in tr] == [10.0, 3.33, 13.33, 13.33]
    assert [round(t[4], 1) for t in tr] == [0.6, 0.2, 0.8, 0.8]
    acc, steps, _ = advance(0.0, 2.0)
    assert 14 <= steps <= 15                     # a 2 s stall is clamped to 0.25 s, not 120 steps
    s = Svg(720, 300, 'The accumulator over four frames of 10, 10, 10 and 50 ms: it runs 0, 1, 0 and 3 steps of 16.67 ms')
    s.text(360, 26, 'Frame times go in, fixed 16.67 ms steps come out', size=16, weight='bold')
    x = 60
    for i, (ft, before, st, left, alpha) in enumerate(tr):
        cx = 60 + i * 165
        s.text(cx + 60, 48, f'frame {i + 1}: +{ft * 1000:g} ms', size=13, weight='bold')
        # bucket
        h = before * 1000 * 2.0
        s.rect(cx + 30, 230 - h, 60, h, BLUE, opacity=0.2, stroke=BLUE)
        s.line(cx + 20, 230 - DT * 1000 * 2.0, cx + 100, 230 - DT * 1000 * 2.0, color=RED, dash='4 3')
        s.text(cx + 60, 230 - h - 6, f'{before * 1000:.2f} ms', size=11)
        s.text(cx + 60, 250, f'{st} step{"s" if st != 1 else ""}', size=13, color=GREEN, weight='bold')
        s.text(cx + 60, 268, f'left: {left * 1000:.2f} ms', size=11, color=GREY)
        s.text(cx + 60, 284, f'alpha {alpha:.1f}', size=11, color=GREY)
    s.text(700, 230 - DT * 1000 * 2.0 - 4, '16.67 ms', size=11, color=RED, anchor='end')
    s.save('gd-accumulator.svg', OUT)


# ------------------------------------------------------------------ lesson 06: held, pressed, released
def lesson06():
    down_at, up_at, n = 2, 7, 9
    held = [down_at <= k < up_at for k in range(n)]
    pressed = [k == down_at for k in range(n)]
    released = [k == up_at for k in range(n)]
    assert sum(held) == 5 and sum(pressed) == 1 and sum(released) == 1
    s = Svg(700, 230, 'Jump goes down on step 2 and up on step 7: held is true for 5 steps, pressed only on step 2, released only on step 7')
    s.text(350, 24, 'One press of the jump key, step by step', size=16, weight='bold')
    rows = [('isHeld("jump")', held, BLUE), ('wasPressed("jump")', pressed, GREEN), ('wasReleased("jump")', released, ORANGE)]
    for k in range(n):
        s.text(200 + k * 52 + 22, 52, f'step {k}', size=11, color=GREY)
    for r, (name, vals, col) in enumerate(rows):
        y = 64 + r * 50
        s.text(190, y + 26, name, size=13, anchor='end')
        for k, v in enumerate(vals):
            s.rect(200 + k * 52, y + 6, 44, 32, col if v else LIGHT, opacity=0.55 if v else 0.6, stroke=GREY)
            s.text(200 + k * 52 + 22, y + 27, 'true' if v else '', size=11)
    s.text(350, 222, 'endStep() clears "pressed" and "released" after every step; "held" lasts until the key comes up.', size=12, color=GREY)
    s.save('gd-input-edges.svg', OUT)


# ------------------------------------------------------------------ lesson 07: running and the jump arc
def run_trace():
    v, out = 0.0, []
    for _ in range(8):
        v = approach(v, RUN_SPEED, RUN_ACCEL * DT)
        out.append(v)
    return out


def jump_trace(cut_after=None):
    """Semi-implicit Euler from the ground; returns heights (px above take-off) per step until landing."""
    vy, y, hs = -JUMP_SPEED, 0.0, []
    for k in range(1, 200):
        if cut_after is not None and k == cut_after + 1 and vy < 0:
            vy *= JUMP_CUT
        vy = min(vy + GRAVITY * DT, MAX_FALL)
        y += vy * DT
        if y >= 0:
            hs.append(0.0)
            break
        hs.append(-y)
    return hs


def lesson07():
    rt = run_trace()
    assert close(rt[0], 33.333333, 1e-5) and close(rt[0] * DT, 0.555556, 1e-5)
    assert rt.index(220) == 6                 # top speed on the 7th step, 0.117 s
    assert close(round(7 / 60, 3), 0.117)
    hs = jump_trace()
    apex = max(hs)
    formula = JUMP_SPEED ** 2 / (2 * GRAVITY)
    assert close(round(formula, 1), 106.8) and close(round(apex, 1), 101.7)
    assert close(round(JUMP_SPEED / GRAVITY, 3), 0.344)
    assert hs.index(apex) == 19               # highest after 20 steps
    # run picture
    s = Svg(640, 260, 'Holding right from a stand: speed grows by 33.3 px/s each step and reaches 220 px/s on the 7th step')
    s.text(320, 24, 'Speeding up: +33.3 px/s per step, capped at 220', size=16, weight='bold')
    x0, y0 = 70, 220
    s.line(x0, y0, 610, y0); s.line(x0, y0, x0, 40)
    for k, v in enumerate(rt):
        x = x0 + 20 + k * 64
        h = v * 0.72
        col = GREEN if v == RUN_SPEED else BLUE
        s.rect(x, y0 - h, 40, h, col, opacity=0.35, stroke=col)
        s.text(x + 20, y0 - h - 6, f'{v:.1f}', size=11)
        s.text(x + 20, y0 + 16, f'step {k + 1}', size=11, color=GREY)
    s.line(x0, y0 - 220 * 0.72, 610, y0 - 220 * 0.72, color=RED, dash='4 3')
    s.text(x0 + 6, y0 - 220 * 0.72 - 6, 'RUN_SPEED 220', size=11, color=RED, anchor='start')
    s.save('gd-run-speed.svg', OUT)
    # jump picture
    s = Svg(700, 330, 'The jump arc step by step: the formula says 106.8 px, the game reaches 101.7 px after 20 steps')
    s.text(350, 24, 'Jumping at 620 px/s with gravity 1800 px/s²', size=16, weight='bold')
    gx, gy, sx, sy = 60, 290, 14, 2.2
    s.line(gx - 20, gy, gx + 42 * sx + 20, gy, color=ROOF, width=3)
    s.line(gx - 20, gy - formula * sy, gx + 42 * sx + 20, gy - formula * sy, color=RED, dash='5 4')
    s.text(gx + 42 * sx + 20, gy - formula * sy - 6, 'formula v²/2g = 106.8 px', size=12, color=RED, anchor='end')
    s.line(gx - 20, gy - apex * sy, gx + 42 * sx + 20, gy - apex * sy, color=GREEN, dash='2 3')
    s.text(gx + 42 * sx + 20, gy - apex * sy + 16, 'the game: 101.7 px', size=12, color=GREEN, anchor='end')
    prev = (gx, gy)
    for k, h in enumerate(hs):
        p = (gx + (k + 1) * sx, gy - h * sy)
        s.line(*prev, *p, color=BLUE, width=1.5)
        s.circle(*p, 3, BLUE if k != 19 else GREEN)
        prev = p
    s.text(gx + 20 * sx, gy - apex * sy + 34, 'step 20', size=11, color=GREEN)
    s.save('gd-jump-arc.svg', OUT)


# ------------------------------------------------------------------ lesson 08: the level as a grid
def lesson08():
    assert (to_tile(100), to_tile(200)) == (3, 6)
    assert LEVEL[7][1] == 'P' and solid(0, 8) and not solid(8, 8) and solid(-1, 3) and not solid(5, 11)
    start_x = 1 * TILE + (TILE - 20) / 2
    start_y = (7 + 1) * TILE - 28
    assert (start_x, start_y) == (38, 228)
    s = Svg(760, 330, 'Level 1 as a 40 by 11 grid of 32 px tiles; pixel (100, 200) falls in tile (3, 6), and Ada starts in tile (1, 7)')
    k = 18 / TILE
    ox, oy = 20, 40
    s.text(380, 24, 'Level 1: 40 × 11 tiles, each 32 px', size=16, weight='bold')
    colours = {'#': ROOF, '*': PUFF, 'G': GREY, 'F': GREEN, 'P': BLUE}
    for ty, row in enumerate(LEVEL):
        for tx, ch in enumerate(row):
            x, y = ox + tx * 18, oy + ty * 18
            s.rect(x, y, 18, 18, colours.get(ch, SKY), stroke='#ffffff', width=0.5,
                   opacity=1 if ch == '#' else 0.85)
    for tx in range(0, 40, 5):
        s.text(ox + tx * 18 + 9, oy + 11 * 18 + 14, str(tx), size=10, color=GREY)
    for ty in range(11):
        s.text(ox - 6, oy + ty * 18 + 13, str(ty), size=10, color=GREY, anchor='end')
    px, py = ox + 100 * k, oy + 200 * k
    s.rect(ox + 3 * 18, oy + 6 * 18, 18, 18, 'none', stroke=RED, width=2.5)
    s.circle(px, py, 3.5, RED)
    s.line(px, py, ox + 4 * 18, oy + 1 * 18, color=RED)
    s.text(ox + 4 * 18 + 4, oy + 1 * 18 - 2, 'pixel (100, 200) → tile (3, 6)', size=12, color=RED, anchor='start')
    legend = [('# rooftop', ROOF), ('* puff-puff', PUFF), ('G goat', GREY), ('F flag', GREEN), ('P Ada starts', BLUE)]
    for i, (name, col) in enumerate(legend):
        s.rect(40 + i * 140, 280, 14, 14, col)
        s.text(60 + i * 140, 292, name, size=12, anchor='start')
    s.save('gd-level-grid.svg', OUT)


# ------------------------------------------------------------------ lesson 09: AABB cases
AABB_CASES = [
    ('overlapping', (40, 40, 60, 50), (80, 70, 60, 50)),
    ('touching edges only', (40, 40, 60, 50), (100, 60, 60, 50)),
    ('overlap on x, not on y', (40, 40, 60, 50), (70, 110, 60, 40)),
]


def lesson09():
    res = [(overlaps(a, b), overlap_amount(a, b)) for _, a, b in AABB_CASES]
    assert res[0] == (True, (20, 20)) and res[1] == (False, (0, 30)) and res[2] == (False, (30, 0))
    s = Svg(720, 250, 'Three pairs of boxes: overlapping by 20 by 20, touching at an edge (not overlapping), and overlapping on x but not on y')
    for i, (name, a, b) in enumerate(AABB_CASES):
        ox = 20 + i * 235
        s.text(ox + 100, 26, name, size=14, weight='bold')
        s.rect(ox + a[0], a[1] + 10, a[2], a[3], BLUE, opacity=0.3, stroke=BLUE)
        s.rect(ox + b[0], b[1] + 10, b[2], b[3], ORANGE, opacity=0.3, stroke=ORANGE)
        hit, (dx, dy) = res[i]
        s.text(ox + 100, 210, f'overlaps: {"yes" if hit else "no"}', size=13, color=GREEN if hit else RED, weight='bold')
        s.text(ox + 100, 230, f'dx = {dx}, dy = {dy}', size=12, color=GREY)
    s.save('gd-aabb-cases.svg', OUT)


# ------------------------------------------------------------------ lesson 10: resolving against tiles
WALL_LEVEL = ['.....#....', '.....#....', '##########']


def lesson10():
    b = {'x': 138.0, 'y': 36.0, 'w': 20, 'h': 28, 'vx': 220.0, 'vy': 0.0, 'on': False}
    assert b['x'] + b['w'] == 158
    dx = b['vx'] * DT
    assert close(round(dx, 3), 3.667) and close(round(b['x'] + b['w'] + dx, 2), 161.67)
    hit = move_x(b, dx, WALL_LEVEL)
    assert hit and b['x'] == 140 and b['vx'] == 0
    # landing: feet at 62, falling 15 px this step -> inside the floor at row 2 (y 64), snapped to 36
    f = {'x': 40.0, 'y': 34.0, 'w': 20, 'h': 28, 'vx': 0.0, 'vy': 900.0, 'on': False}
    assert move_y(f, f['vy'] * DT, WALL_LEVEL) and f['y'] == 36 and f['on']
    # max step stays below a tile, so nothing tunnels
    assert MAX_FALL * DT == 15 and RUN_SPEED * DT < TILE
    s = Svg(720, 270, 'Moving right into a wall: the box moves 3.67 px to a right edge of 161.67, which is inside tile column 5, so it is pushed back to x = 140')
    s.text(360, 24, 'Move, check, push back to the edge', size=16, weight='bold')
    k = 1.6
    for col, (title, x) in enumerate([('before: x = 138', 138), ('after the move: right edge 161.67', 138 + dx),
                                     ('pushed back: x = 140', 140)]):
        ox = 15 + col * 235
        s.text(ox + 105, 50, title, size=12, weight='bold')
        for tx in range(4, 6):
            s.rect(ox + (tx * 32 - 112) * k, 70, 32 * k, 64 * k, ROOF if tx == 5 else SKY, stroke='#ffffff')
        s.text(ox + (5 * 32 - 112) * k + 16 * k, 250, 'column 5', size=11, color=GREY)
        s.rect(ox + (x - 112) * k, 70 + 4 * k, 20 * k, 28 * k, BLUE if col != 1 else RED, opacity=0.6, stroke=INK)
        s.line(ox + (160 - 112) * k, 64, ox + (160 - 112) * k, 70 + 64 * k + 4, color=INK, dash='3 3')
        s.text(ox + (160 - 112) * k, 236, 'x = 160', size=11)
    s.save('gd-resolve-x.svg', OUT)
    # why one axis at a time: a box sliding along the floor
    s = Svg(720, 250, 'Moving x then y: a box resting on the floor slides along it, because checking x first never finds the floor beside it')
    s.text(360, 24, 'One axis at a time', size=16, weight='bold')
    s.rect(60, 170, 600, 40, ROOF)
    s.rect(140, 124, 40, 46, BLUE, opacity=0.25, stroke=BLUE, width=1.5)
    s.rect(200, 128, 40, 46, RED, opacity=0.25, stroke=RED, width=1.5)
    arrow(s, 182, 150, 228, 150, col=INK)
    s.text(220, 110, 'step 1: move x only, feet still on the floor line', size=12, anchor='start')
    s.rect(300, 124, 40, 46, GREEN, opacity=0.35, stroke=GREEN, width=1.5)
    s.text(360, 145, 'step 2: move y, sink 4 px into the floor, push back up to it', size=12, anchor='start')
    s.text(360, 236, 'Both at once, the corner overlap can\'t say if it hit a wall or the floor, and the box sticks.', size=12, color=GREY)
    s.save('gd-why-axis.svg', OUT)


# ------------------------------------------------------------------ lesson 11: coyote time and jump cut
def coyote_allowed():
    """Steps 1..9 after the last step on the ground: can a press on that step jump?"""
    allowed = []
    for press in range(1, 10):
        coyote = COYOTE_STEPS                        # end of the last grounded step
        ok = False
        for step in range(1, press + 1):
            if step == press and coyote > 0:
                ok = True
            coyote = max(0, coyote - 1)            # airborne at the end of every later step
        allowed.append(ok)
    return allowed


def lesson11():
    allowed = coyote_allowed()
    assert allowed == [True] * 6 + [False] * 3
    assert close(COYOTE_STEPS * DT, 0.1)
    full, tap = jump_trace(), jump_trace(cut_after=5)
    assert close(round(max(full), 1), 101.7)
    assert close(round(max(tap), 1), 57.6) and tap.index(max(tap)) == 11
    s = Svg(720, 220, 'Coyote time: a jump pressed 1 to 6 steps after the last step on the ledge still works; from step 7 it does not')
    s.text(360, 24, 'Coyote time: 6 steps (0.1 s) of grace after the ledge', size=16, weight='bold')
    s.rect(30, 120, 140, 70, ROOF)
    s.text(100, 160, 'ledge', size=12, color='#ffffff')
    for i, ok in enumerate(allowed):
        x = 180 + i * 58
        s.rect(x, 70, 50, 40, GREEN if ok else RED, opacity=0.3, stroke=GREEN if ok else RED)
        s.text(x + 25, 95, f'+{i + 1}', size=13, weight='bold')
        s.text(x + 25, 132, 'jumps' if ok else 'falls', size=11, color=GREEN if ok else RED)
    s.text(450, 200, 'steps after the last step on the ground', size=12, color=GREY)
    s.save('gd-coyote.svg', OUT)
    s = Svg(700, 300, 'Holding jump reaches 101.7 px; letting go after 5 steps halves the upward speed and the hop peaks at 57.6 px')
    s.text(350, 24, 'Hold for a full jump, tap for a hop', size=16, weight='bold')
    gx, gy, sx, sy = 60, 270, 14, 2.1
    s.line(gx - 20, gy, gx + 42 * sx + 20, gy, color=ROOF, width=3)
    for hs, col, label in [(full, BLUE, 'held: 101.7 px'), (tap, ORANGE, 'released after 5 steps: 57.6 px')]:
        prev = (gx, gy)
        for k, h in enumerate(hs):
            p = (gx + (k + 1) * sx, gy - h * sy)
            s.line(*prev, *p, color=col, width=2)
            prev = p
        top = max(hs)
        s.text(gx + (hs.index(top) + 1) * sx + 40, gy - top * sy - 10, label, size=12, color=col, anchor='start')
    s.save('gd-jump-cut.svg', OUT)


# ------------------------------------------------------------------ lesson 12: the camera
def follow(camx, centre, level_w, dead=64):
    left, right = camx + VIEW_W / 2 - dead, camx + VIEW_W / 2 + dead
    if centre < left:
        camx -= left - centre
    elif centre > right:
        camx += centre - right
    return max(0, min(camx, level_w - VIEW_W))


def lesson12():
    lw = 40 * TILE
    assert lw == 1280 and follow(0, 400, lw) == 16 and follow(0, 100, lw) == 0
    assert follow(500, 1260, lw) == 640 and follow(100, 380, lw) == 100
    s = Svg(720, 250, 'The camera with a dead zone: Ada at x = 400 is 16 px past the dead zone edge at 384, so the camera moves 16 px')
    s.text(360, 24, 'The dead zone: the camera only moves when Ada leaves it', size=16, weight='bold')
    ox, oy, k = 40, 50, 1.0
    s.rect(ox, oy, 640, 160, SKY, stroke=INK)
    s.rect(ox + 256, oy, 128, 160, GREEN, opacity=0.15, stroke=GREEN, width=1.5)
    s.text(ox + 320, oy + 20, 'dead zone 256 to 384', size=12, color=GREEN)
    s.line(ox + 320, oy, ox + 320, oy + 160, color=GREY, dash='3 3')
    s.text(ox + 320, oy + 176, 'middle 320', size=11, color=GREY)
    s.rect(ox + 390, oy + 110, 20, 28, BLUE, stroke=INK)
    s.text(ox + 400, oy + 104, 'Ada, centre 400', size=12, color=BLUE)
    arrow(s, ox + 384, oy + 150, ox + 400, oy + 150, col=RED)
    s.text(ox + 470, oy + 156, '16 px past → camera.x += 16', size=12, color=RED, anchor='start')
    s.text(360, 238, 'Then clamp: camera.x stays between 0 and 1280 − 640 = 640, so no sky past the level\'s ends.', size=12, color=GREY)
    s.save('gd-dead-zone.svg', OUT)


# ------------------------------------------------------------------ lesson 13: the sprite sheet
ANIMS = {'idle': (0, 2, 2), 'run': (1, 6, 12), 'jump': (2, 1, 1), 'fall': (3, 1, 1)}


def source_rect(name, t):
    row, frames, fps = ANIMS[name]
    return (math.floor(t * fps) % frames) * 32, row * 32


def ada_pose(s, x, y, row, frame, scale=1.0):
    """Draw a simple Ada figure in a 32 x 32 cell at (x, y)."""
    k = scale
    cx = x + 16 * k
    s.circle(cx, y + 8 * k, 5 * k, '#7c2d12')                  # head
    s.rect(cx - 5 * k, y + 13 * k, 10 * k, 9 * k, '#db2777')    # top
    if row == 0:
        lift = 1 * k if frame == 1 else 0
        s.line(cx - 3 * k, y + 22 * k, cx - 3 * k, y + 31 * k - lift, color='#1f2933', width=2.5 * k)
        s.line(cx + 3 * k, y + 22 * k, cx + 3 * k, y + 31 * k - lift, color='#1f2933', width=2.5 * k)
    elif row == 1:
        sw = [-6, -3, 0, 6, 3, 0][frame] * k
        s.line(cx, y + 22 * k, cx + sw, y + 31 * k, color='#1f2933', width=2.5 * k)
        s.line(cx, y + 22 * k, cx - sw, y + 31 * k, color='#1f2933', width=2.5 * k)
    elif row == 2:
        s.line(cx, y + 22 * k, cx - 5 * k, y + 27 * k, color='#1f2933', width=2.5 * k)
        s.line(cx, y + 22 * k, cx + 5 * k, y + 29 * k, color='#1f2933', width=2.5 * k)
    else:
        s.line(cx - 3 * k, y + 22 * k, cx - 6 * k, y + 31 * k, color='#1f2933', width=2.5 * k)
        s.line(cx + 3 * k, y + 22 * k, cx + 6 * k, y + 31 * k, color='#1f2933', width=2.5 * k)


def lesson13():
    assert source_rect('run', 0.30) == (96, 32)
    assert source_rect('idle', 0.75) == (32, 0) and source_rect('run', 0.5) == (0, 32)
    # the sprite sheet itself (data file): 6 x 4 cells of 32 px, no background
    os.makedirs(DATA, exist_ok=True)
    sheet = Svg(192, 128, 'Ada sprite sheet: idle, run, jump and fall rows of 32 by 32 frames')
    sheet.parts = []
    for name, (row, frames, _) in ANIMS.items():
        for f in range(frames):
            ada_pose(sheet, f * 32, row * 32, row, f)
    svg = ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 192 128" width="192" height="128">\n'
           + '\n'.join(sheet.parts) + '\n</svg>\n')
    with open(os.path.join(DATA, 'ada-sheet.svg'), 'w') as fh:
        fh.write(svg)
    with open(os.path.join(DATA, 'level1.txt'), 'w') as fh:
        fh.write('\n'.join(LEVEL) + '\n')
    # the teaching picture
    s = Svg(720, 360, 'The sprite sheet as a grid of 32 px cells: rows are idle, run, jump and fall; run at 0.30 s is frame 3, copied from sx = 96, sy = 32')
    s.text(360, 24, 'The sprite sheet: one row per animation, one 32 px cell per frame', size=16, weight='bold')
    ox, oy, k = 140, 50, 2.0
    for name, (row, frames, fps) in ANIMS.items():
        s.text(ox - 10, oy + row * 64 + 38, f'{name} ({frames} @ {fps} fps)', size=12, anchor='end')
        for f in range(6):
            s.rect(ox + f * 64, oy + row * 64, 64, 64, '#ffffff' if f < frames else LIGHT, stroke=GRID_C)
            if f < frames:
                ada_pose(s, ox + f * 64, oy + row * 64, row, f, scale=k)
    s.rect(ox + 3 * 64, oy + 64, 64, 64, 'none', stroke=ORANGE, width=3)
    s.text(ox + 6 * 64 + 12, oy + 92, 'run, t = 0.30 s', size=12, color=ORANGE, anchor='start')
    s.text(ox + 6 * 64 + 12, oy + 110, 'floor(0.30 × 12) % 6 = 3', size=12, color=ORANGE, anchor='start')
    s.text(ox + 6 * 64 + 12, oy + 128, 'sx = 3 × 32 = 96, sy = 32', size=12, color=ORANGE, anchor='start')
    for f in range(6):
        s.text(ox + f * 64 + 32, oy + 4 * 64 + 18, f'sx {f * 32}', size=11, color=GREY)
    s.save('gd-sprite-sheet.svg', OUT)


GRID_C = '#cbd2d9'


# ------------------------------------------------------------------ lesson 14-15: the goat
def lesson14():
    goat_x = 12 * TILE + (TILE - 24) / 2
    goat_y = (7 + 1) * TILE - 20
    assert (goat_x, goat_y) == (388, 236)
    # patrol: ground from column 10 to 19, platform blocks at columns 15-16 on row 7
    assert not solid(9, 8) and solid(10, 8) and solid(15, 7)
    s = Svg(720, 250, 'The goat patrols between the gap at column 9 and the wall at column 15, turning round at each')
    s.text(360, 24, 'Patrol: walk until a wall or a drop is ahead, then turn round', size=16, weight='bold')
    ox, oy, c = 40, 60, 40
    for tx in range(8, 18):
        x = ox + (tx - 8) * c
        if solid(tx, 8):
            s.rect(x, oy + 2 * c, c, c, ROOF, stroke='#ffffff')
        if solid(tx, 7):
            s.rect(x, oy + c, c, c, ROOF, stroke='#ffffff')
        s.text(x + c / 2, oy + 3 * c + 16, str(tx), size=11, color=GREY)
    s.text(ox + 1.5 * c, oy + 1.6 * c, 'drop', size=12, color=RED)
    s.text(ox + 7.5 * c, oy + 0.7 * c, 'wall', size=12, color=RED)
    s.rect(ox + 4.2 * c, oy + 1.4 * c, 0.75 * c, 0.6 * c, GREY, stroke=INK)
    arrow(s, ox + 2.2 * c, oy + 1.2 * c, ox + 6.8 * c, oy + 1.2 * c, col=GREEN)
    arrow(s, ox + 6.8 * c, oy + 1.05 * c, ox + 2.2 * c, oy + 1.05 * c, col=GREEN)
    s.text(ox + 12 * c, oy + 1.2 * c, 'Looks one pixel ahead:', size=12, anchor='middle')
    s.text(ox + 12 * c, oy + 1.2 * c + 18, 'solid at its feet? → wall', size=12)
    s.text(ox + 12 * c, oy + 1.2 * c + 36, 'nothing under that? → drop', size=12)
    s.save('gd-goat-patrol.svg', OUT)


def think(state, dx, dy, notice=160, give_up=240, same=48):
    sees = abs(dy) <= same
    if state == 'patrol' and sees and abs(dx) <= notice:
        return 'chase'
    if state == 'chase' and (not sees or abs(dx) > give_up):
        return 'patrol'
    return state


def touch(ada, prev_bottom, vy, goat):
    if not overlaps(ada, goat):
        return 'none'
    return 'stomp' if vy > 0 and prev_bottom <= goat[1] + 4 else 'hurt'


def lesson15():
    assert think('patrol', 150, 0) == 'chase' and think('patrol', 200, 0) == 'patrol'
    assert think('chase', 200, 0) == 'chase' and think('chase', 250, 0) == 'patrol'
    assert think('patrol', 100, 96) == 'patrol'
    goat = (388, 236, 24, 20)
    assert touch((390, 210, 20, 28), 234, 300, goat) == 'stomp'
    assert touch((370, 228, 20, 28), 256, 0, goat) == 'hurt'
    assert touch((390, 214, 20, 28), 248, 300, goat) == 'hurt'
    s = Svg(720, 270, 'The goat state machine: patrol becomes chase when Ada is within 160 px on its level; chase goes back to patrol past 240 px')
    s.text(360, 24, 'Two states, two rules, and a gap between them', size=16, weight='bold')
    box(s, 80, 100, 170, 60, 'patrol', GREEN, sub='walk, turn at edges')
    box(s, 470, 100, 170, 60, 'chase', RED, sub='run at Ada, stop at edges')
    arrow(s, 250, 115, 470, 115, col=RED)
    s.text(360, 105, 'Ada within 160 px and on its level', size=12, color=RED)
    arrow(s, 470, 148, 250, 148, col=GREEN)
    s.text(360, 172, 'Ada more than 240 px away, or off its level', size=12, color=GREEN)
    s.text(360, 222, 'Between 160 and 240 px the goat keeps doing what it was doing,', size=12, color=GREY)
    s.text(360, 240, 'so it doesn\'t flick between states when Ada stands right at one distance.', size=12, color=GREY)
    s.save('gd-goat-states.svg', OUT)
    s = Svg(720, 260, 'Stomp or hurt: falling with feet at 234 last step, above the goat top at 236 plus 4, is a stomp; walking in from the side is hurt')
    s.text(360, 24, 'Same overlap, different story: where were her feet last step?', size=16, weight='bold')
    for i, (title, ada_now, prev_b, col, res) in enumerate([
            ('falling onto it', (390, 210), 234, GREEN, 'stomp'), ('walking into it', (370, 228), 256, RED, 'hurt')]):
        ox = 60 + i * 340
        s.text(ox + 120, 56, title, size=14, weight='bold')
        gx, gy = ox + 100, 170
        s.rect(gx, gy, 48, 40, GREY, stroke=INK)
        s.line(gx - 60, gy + 8, gx + 110, gy + 8, color=ORANGE, dash='4 3')
        s.text(gx + 112, gy + 12, 'goat top + 4 = 240', size=11, color=ORANGE, anchor='start')
        ax = gx + (ada_now[0] - 388) * 2
        ay = gy + (ada_now[1] - 236) * 2
        s.rect(ax, ay, 40, 56, BLUE, opacity=0.35, stroke=BLUE)
        pb = gy + (prev_b - 236) * 2
        s.line(ax - 8, pb, ax + 48, pb, color=col, width=2)
        s.text(ax - 12, pb + 4, f'feet last step {prev_b}', size=11, color=col, anchor='end')
        s.text(ox + 120, 250, f'→ {res}', size=14, color=col, weight='bold')
    s.save('gd-stomp-vs-hurt.svg', OUT)


# ------------------------------------------------------------------ lesson 16: decibels
def lesson16():
    g = lambda db: 10 ** (db / 20)
    assert round(g(-6), 3) == 0.501 and round(g(-12), 3) == 0.251 and round(g(-20), 1) == 0.1
    assert round(g(-6 + -12), 3) == 0.126
    assert round(20 * math.log10(0.5), 2) == -6.02
    s = Svg(700, 300, 'Decibels against gain: 0 dB is 1, -6 dB is 0.501, -12 dB is 0.251, -20 dB is 0.1')
    s.text(350, 24, 'Gain = 10^(dB / 20): each −6 dB roughly halves it', size=16, weight='bold')
    x0, y0, w, h = 80, 260, 560, 200
    s.line(x0, y0, x0 + w, y0); s.line(x0, y0, x0, y0 - h)
    pts = []
    for i in range(0, 101):
        db = -40 + 0.4 * i
        pts.append(f'{x0 + (db + 40) / 40 * w:.1f},{y0 - g(db) * h:.1f}')
    s.path('M' + ' L'.join(pts), BLUE, width=2.5)
    for db in (0, -6, -12, -20, -40):
        x = x0 + (db + 40) / 40 * w
        s.text(x, y0 + 18, f'{db} dB', size=11, color=GREY)
        if db > -40:
            s.circle(x, y0 - g(db) * h, 4, ORANGE)
            s.text(x - 6, y0 - g(db) * h - 8, f'{g(db):.3g}', size=11, anchor='end')
    s.text(x0 - 8, y0 - h + 4, '1', size=11, anchor='end')
    s.save('gd-decibels.svg', OUT)
    src = '''digraph { rankdir=LR; bgcolor="white"; node [fontname="Helvetica", shape=box, style="rounded,filled", fillcolor="#dbeafe"];
      jump [label="jump beep"]; coin [label="puff-puff beep"]; song [label="music"];
      sfx [label="sfx bus\\n0 dB", fillcolor="#fef3c7"]; mus [label="music bus\\n−12 dB (gain 0.251)", fillcolor="#fef3c7"];
      master [label="master\\n0 dB", fillcolor="#d1fae5"]; out [label="speakers", shape=ellipse, fillcolor="#e5e7eb"];
      jump -> sfx; coin -> sfx; song -> mus; sfx -> master; mus -> master; master -> out; }'''
    save_dot(src, 'gd-audio-buses.svg', 'Sounds go into an sfx bus at 0 dB or a music bus at -12 dB, both into a master gain, then the speakers', OUT)


# ------------------------------------------------------------------ lesson 17: modes
def lesson17():
    nxt = {'title': {'start': 'playing'}, 'playing': {'pause': 'paused', 'reachFlag': 'won', 'loseLastLife': 'over'},
           'paused': {'resume': 'playing', 'backToTitle': 'title'}, 'won': {'backToTitle': 'title'},
           'over': {'start': 'playing', 'backToTitle': 'title'}}
    assert nxt['paused'].get('pause', 'paused') == 'paused' and nxt['title'].get('pause', 'title') == 'title'
    edges = [(m, e, t) for m, d in nxt.items() for e, t in d.items()]
    assert len(edges) == 9
    lines = ['digraph { rankdir=LR; bgcolor="white"; node [fontname="Helvetica", shape=box, style="rounded,filled", fillcolor="#dbeafe"]; edge [fontname="Helvetica", fontsize=11];',
             'playing [fillcolor="#d1fae5"];']
    for m, e, t in edges:
        lines.append(f'{m} -> {t} [label="{e}"];')
    lines.append('}')
    save_dot('\n'.join(lines), 'gd-modes.svg',
             'The five game modes and the nine events that move between them; only playing moves the world', OUT)


# ------------------------------------------------------------------ lesson 18: saving
def lesson18():
    src = '''digraph { rankdir=TB; bgcolor="white"; node [fontname="Helvetica", shape=box, style="rounded,filled", fillcolor="#dbeafe"]; edge [fontname="Helvetica", fontsize=11];
      read [label="getItem(save key)"]; none [label="fresh save", fillcolor="#d1fae5"]; parse [label="JSON.parse"];
      v [label="which version?", shape=diamond, fillcolor="#fef3c7"]; v2 [label="use it", fillcolor="#d1fae5"];
      up [label="upgrade v1 → v2\\nbestTime → bestTimes.level1"]; bad [label="fresh save\\n(don't crash)", fillcolor="#fee2e2"];
      read -> none [label="nothing saved"]; read -> parse [label="text"]; parse -> bad [label="broken JSON"];
      parse -> v; v -> v2 [label="2"]; v -> up [label="1"]; up -> v2; v -> bad [label="anything else"]; }'''
    save_dot(src, 'gd-save-flow.svg', 'Loading a save: nothing saved gives a fresh save, version 2 is used, version 1 is upgraded, anything broken gives a fresh save', OUT)


# ------------------------------------------------------------------ lesson 19: frame times and culling
FRAME_MS = [9.8, 10.1, 9.9, 10.4, 31.5, 10.0, 9.7, 18.2, 10.2, 9.9, 10.3, 10.0]


def visible_cols(camx, cols):
    return max(0, math.floor(camx / TILE)), min(cols - 1, math.floor((camx + VIEW_W - 1) / TILE))


def lesson19():
    budget = 1000 / 60
    assert max(FRAME_MS) == 31.5 and sum(1 for t in FRAME_MS if t > budget) == 2
    assert round(sum(FRAME_MS) / len(FRAME_MS), 1) == 12.5
    assert visible_cols(0, 40) == (0, 19) and visible_cols(16, 40) == (0, 20) and visible_cols(640, 40) == (20, 39)
    f, l = visible_cols(3000, 200)
    assert (f, l) == (93, 113) and (l - f + 1) * 11 == 231 and 200 * 11 == 2200
    s = Svg(700, 280, 'Twelve frame times: average 12.5 ms looks fine, but frames 5 (31.5 ms) and 8 (18.2 ms) go over the 16.67 ms budget')
    s.text(350, 24, 'The average hides the stutters: look at the worst frames', size=16, weight='bold')
    x0, y0, k = 60, 240, 5.5
    s.line(x0, y0, 660, y0)
    for i, t in enumerate(FRAME_MS):
        col = RED if t > budget else BLUE
        s.rect(x0 + 10 + i * 49, y0 - t * k, 34, t * k, col, opacity=0.4, stroke=col)
        s.text(x0 + 27 + i * 49, y0 - t * k - 5, f'{t}', size=11)
    s.line(x0, y0 - budget * k, 660, y0 - budget * k, color=RED, dash='5 4')
    s.text(656, y0 - budget * k - 6, '16.67 ms budget', size=11, color=RED, anchor='end')
    s.line(x0, y0 - 12.5 * k, 660, y0 - 12.5 * k, color=GREEN, dash='2 3')
    s.text(x0 + 4, y0 - 12.5 * k - 4, 'average 12.5 ms', size=11, color=GREEN, anchor='start')
    s.save('gd-frame-times.svg', OUT)
    s = Svg(720, 200, 'Culling: with the camera at x = 3000 on a 200-column level, only columns 93 to 113 are on screen, 231 tiles instead of 2200')
    s.text(360, 24, 'Draw only the columns the camera can see', size=16, weight='bold')
    for c in range(200):
        x = 20 + c * 3.4
        on = f <= c <= l
        s.rect(x, 60, 3.4, 80, BLUE if on else LIGHT, opacity=0.8 if on else 0.6)
    s.text(20 + 103 * 3.4, 160, 'columns 93 to 113: 21 × 11 = 231 tiles drawn', size=12, color=BLUE)
    s.text(360, 186, 'the other 179 columns are skipped: 2200 tiles would have been drawn', size=12, color=GREY)
    s.save('gd-culling.svg', OUT)


# ------------------------------------------------------------------ lesson 20: shipping
def lesson20():
    src = '''digraph { rankdir=LR; bgcolor="white"; node [fontname="Helvetica", shape=box, style="rounded,filled", fillcolor="#dbeafe"]; edge [fontname="Helvetica", fontsize=11];
      code [label="src/ + public/"]; build [label="npm run build\\n(base: \\"./\\")"]; dist [label="dist/\\nindex.html + assets/"];
      zip [label="rooftop-runner.zip"]; itch [label="itch.io page\\nKind: HTML, 640 × 352", fillcolor="#d1fae5"];
      code -> build -> dist -> zip -> itch; }'''
    save_dot(src, 'gd-ship-pipeline.svg', 'Shipping: the source is built by Vite into dist, zipped, and uploaded to an itch.io HTML page', OUT)



# ------------------------------------------------------------------ core 04: the two falls
def fall(dt, seconds=0.5):
    v = y = 0.0
    for _ in range(round(seconds / dt)):
        v += GRAVITY * dt
        y += v * dt
    return y


def lesson04_falls():
    a, b, exact = fall(1 / 60), fall(1 / 30), 0.5 * GRAVITY * 0.5 ** 2
    assert close(a, 232.5, 1e-9) and close(b, 240, 1e-9) and close(exact, 225)
    s = Svg(700, 300, 'A ball dropped for 0.5 s: exact physics says 225 px, steps of 1/60 s give 232.5 px and steps of 1/30 s give 240 px')
    s.text(350, 24, 'Same drop, different step sizes, different answers', size=16, weight='bold')
    x0, y0, k = 80, 50, 0.95
    for i, (label, dt, col) in enumerate([('exact', None, GREY), ('steps of 1/60 s', 1 / 60, BLUE), ('steps of 1/30 s', 1 / 30, ORANGE)]):
        x = x0 + i * 200
        s.text(x + 40, y0, label, size=13, weight='bold')
        if dt is None:
            pts = [(t / 100, 0.5 * GRAVITY * (t / 100) ** 2) for t in range(0, 51)]
            for (_, ya), (_, yb) in zip(pts, pts[1:]):
                s.line(x + 40, y0 + 15 + ya * k * 0.98, x + 40, y0 + 15 + yb * k * 0.98, color=col, width=3)
            end = 225
        else:
            v = yy = 0.0
            for _ in range(round(0.5 / dt)):
                v += GRAVITY * dt
                yy += v * dt
                s.circle(x + 40, y0 + 15 + yy * k * 0.98, 3, col)
            end = yy
        s.text(x + 52, y0 + 20 + end * k * 0.98, f'{end:g} px', size=12, color=col, anchor='start')
    s.save('gd-fall-steps.svg', OUT)


# ------------------------------------------------------------------ every quiz and worked number in the new lessons
def quiz_numbers():
    g = lambda db: 10 ** (db / 20)
    # core 03
    assert close(round(220 / 60, 3), 3.667) and close(round(220 / 144, 3), 1.528) and close(220 * 0.1, 22) and 160 / 2 == 80
    assert 3 * 144 == 432 and 150 / 60 == 2.5 and close(300 * 0.15, 45) and 250 / 2 / 100 == 1.25 and 270 / 3 == 90
    # core 04
    acc, st, _ = advance(0.005, 0.030); assert st == 2 and close(round(acc * 1000, 2), 1.67)
    assert 8 / 20 == 0.4 and 200 + 0.6 * 10 == 206
    acc, total = 0.0, 0
    for _ in range(3):
        acc, st, _ = advance(acc, 0.020); total += st
    assert total == 3
    assert close(100 + 0.6 * (220 / 60), 102.2, 0.01)
    # core 06
    assert 1500 / 60 == 25 and 400 ** 2 / 2000 == 80 and close(math.sqrt(2 * 1800 * 100), 600) and close(720 / 1800, 0.4)
    assert close(math.sqrt(2 * 1800 * 96), 587.9, 0.05) and 900 / 60 == 15 and 2400 / 60 == 40 and math.ceil(220 / 40) == 6
    v, n = 0.0, 0
    while v < 300:
        v = approach(v, 300, 1800 / 60); n += 1
    assert n == 10
    # core 07
    assert (to_tile(150), to_tile(70)) == (4, 2) and (7 * 32, 3 * 32) == (224, 96) and math.floor(15.99 / 16) == 0
    assert 1 * 32 + (32 - 24) / 2 == 36 and 6 * 32 - 32 == 160 and 1 * 32 + (32 - 20) / 2 == 38
    # core 08
    A, B = (10, 10, 40, 40), (35, 0, 40, 30)
    assert overlap_amount(A, B) == (15, 20) and not overlaps((0, 0, 50, 50), (50, 10, 20, 20))
    C, D = (100, 200, 20, 28), (110, 226, 32, 32)
    assert overlaps(C, D) and overlap_amount(C, D) == (10, 2)
    # core 09
    assert 4 * 32 - 24 == 104 and 3 * 32 == 96 and 1200 / 60 == 20 and 5 * 32 - 28 == 132
    b = {'x': 40.0, 'y': 30.0, 'w': 20, 'h': 28, 'vx': 360.0, 'vy': 0.0, 'on': False}
    lvl = ['..#.', '..#.', '####']
    assert move_x(b, 6, lvl) and b['x'] == 44
    # core 10
    assert round(8 * 1000 / 60) == 133 and 120 / 20 == 6 and -600 * 0.5 == -300 and (-700 + 5 * 30) * 0.5 == -275
    assert round(80 / (1000 / 60)) == 5 and 100 / (1000 / 120) == 12 and -400 * 0.5 == -200
    # core 11
    assert follow(0, 424, 2000) == 40 and 1600 - 640 == 960 and follow(200, 500, 2000) == 200 and 1200 - 900 == 300
    # core 12
    assert 4 * 32 == 128 and math.floor(1.2 * 10) % 5 == 2 and (2 * 32, 3 * 32) == (64, 96) and math.floor(2.6 * 2) % 2 == 1
    # core 13
    assert 4 * 32 + (32 - 28) / 2 == 130 and think('chase', 220, 0) == 'chase'
    assert think('patrol', 140, 0, notice=100, give_up=180) == 'patrol'
    # core 14
    assert touch((510, 180, 20, 28), 203, 200, (500, 200, 24, 20)) == 'stomp'
    assert 302 <= 304 and not 310 <= 304
    # core 15
    assert g(-40) == 0.01 and round(g(-3), 3) == 0.708 and round(20 * math.log10(0.25), 2) == -12.04 and close(g(-14 - 6), 0.1)
    # core 18
    assert round(1000 / 120, 2) == 8.33 and visible_cols(1000, 1000) == (31, 51) and 21 * 15 == 315
    assert sum(1 for t in (12, 15, 17, 9, 25, 16, 18) if t > 1000 / 60) == 3
    # core 01
    assert round(1000 / 144, 2) == 6.94
    # canvas lessons
    assert (1025 - 1000) / 1000 == 0.025 and 220 * 0.025 == 5.5                                    # 02
    acc, st, _ = advance(0.0, 0.04); assert st == 2                                                 # 03
    assert 2400 / 60 == 40                                                                          # 05
    assert overlap_amount((60, 190, 20, 28), (72, 200, 16, 16)) == (8, 16)                          # 07
    assert 6 * 32 - 24 == 168 and (3 + 1) * 32 == 128                                               # 08
    assert 9 * 1000 / 60 == 150 and -500 * 0.5 == -250                                              # 09
    assert follow(0, 450, 1280) == 66 and 2000 - 640 == 1360 and round(512.4 - 300) == 212        # 10
    assert source_rect('run', 0.9) == (128, 32) and source_rect('idle', 1.2) == (0, 0)             # 11
    assert 5 * 32 + (32 - 24) / 2 == 164 and 60 / 60 * 135 == 135                                 # 12
    assert think('patrol', 170, 0) == 'patrol' and close(400 ** 2 / 3600, 44.44, 0.01)            # 13
    assert round(g(-18), 3) == 0.126 and round(g(-6), 3) == 0.501                                   # 14
    assert visible_cols(500, 40) == (15, 35) and 640 * 1.5 == 960                                  # 17, 18

if __name__ == '__main__':
    for fn in (lesson01, lesson02, lesson03, lesson04, lesson05, lesson06, lesson07, lesson08, lesson09,
               lesson10, lesson11, lesson12, lesson13, lesson14, lesson15, lesson16, lesson17, lesson18,
               lesson19, lesson20, lesson04_falls, quiz_numbers):
        fn()
