"""Draw the 3D game-development pictures (core 20-31, Market Maze), and check their numbers.

    python3 scripts/diagrams/gamedev3d.py      # run from the vault root

Market Maze's rules (turning about y, a parent's transform, the perspective divide, Lambert
lighting, the follow camera, camera-relative movement, a circle pushed out of a box, A* on
the market grid, the shopping-list round) are ported here from the lessons' TypeScript labs
and run, and every number a lesson or quiz prints is asserted before anything is drawn.
Output: game-development/images/gd3-*.svg, plus game-development/data/market.txt.
"""
import heapq
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from svgkit import INK, Svg, save_dot  # noqa: E402

OUT = os.path.join('game-development', 'images')
DATA = os.path.join('game-development', 'data')
BLUE, ORANGE, GREEN, PURPLE, RED, GREY = '#2563eb', '#f59e0b', '#059669', '#7c3aed', '#dc2626', '#6b7280'
LIGHT, FILL, STALL, ITEM = '#e5e7eb', '#dbeafe', '#b45309', '#facc15'


def arrow(s, x1, y1, x2, y2, col=INK, w=2):
    s.line(x1, y1, x2, y2, color=col, width=w)
    a = math.atan2(y2 - y1, x2 - x1)
    for d in (2.6, -2.6):
        s.line(x2, y2, x2 - 10 * math.cos(a + d / 6), y2 - 10 * math.sin(a + d / 6), color=col, width=w)


def close(a, b, tol=1e-6):
    return abs(a - b) <= tol


def r(v, n=3):
    return tuple(round(c, n) + 0.0 for c in v)


# ------------------------------------------------------------------ space.ts
def rotate_y(v, deg):
    t = math.radians(deg)
    x, y, z = v
    return (x * math.cos(t) + z * math.sin(t), y, -x * math.sin(t) + z * math.cos(t))


def to_world(local, pos, yaw=0.0, scale=1.0):
    x, y, z = rotate_y(tuple(c * scale for c in local), yaw)
    return (x + pos[0], y + pos[1], z + pos[2])


def length(v):
    return math.sqrt(sum(c * c for c in v))


def normalize(v):
    n = length(v)
    return tuple(c / n for c in v) if n > 0 else (0.0, 0.0, 0.0)


def forward(yaw):
    t = math.radians(yaw)
    return (-math.sin(t), 0.0, -math.cos(t))


def right(yaw):
    t = math.radians(yaw)
    return (math.cos(t), 0.0, -math.sin(t))


# ------------------------------------------------------------------ market.ts
CELL = 2.0
MARKET = """
############
#P.....#..T#
#.##.#.#.#.#
#.##.#...#.#
#....###.#.#
#Y#.......O#
#.#.##.##..#
#...#R..#G.#
#F#...#....#
#####E######
""".strip().split('\n')
assert all(len(row) == 12 for row in MARKET) and len(MARKET) == 10
ITEMS = {'T': 'tomatoes', 'Y': 'yam', 'O': 'onions', 'R': 'rice', 'F': 'fish'}


def cell_to_world(c, row):
    return (c * CELL + CELL / 2, 0.0, row * CELL + CELL / 2)


def world_to_cell(x, z):
    return (math.floor(x / CELL), math.floor(z / CELL))


def blocked(c, row, m=MARKET):
    if row < 0 or row >= len(m) or c < 0 or c >= len(m[0]):
        return True
    return m[row][c] == '#'


def find(ch, m=MARKET):
    return [(c, row) for row, line in enumerate(m) for c, x in enumerate(line) if x == ch]


# ------------------------------------------------------------------ projection and light
def project(p, fov=60, w=1280, h=720):
    x, y, z = p
    f = 1 / math.tan(math.radians(fov) / 2)
    ndc_x = f / (w / h) * x / -z
    ndc_y = f * y / -z
    return ((ndc_x + 1) / 2 * w, (1 - ndc_y) / 2 * h)


def lambert(n, l):
    return max(0.0, sum(a * b for a, b in zip(normalize(n), normalize(l))))


# ------------------------------------------------------------------ followcam.ts, controller.ts
CAM_DIST, CAM_PITCH, LOOK_H, CAM_K = 6.0, 30.0, 1.0, 10.0
SPEED, RADIUS, DT = 4.0, 0.4, 1 / 60


def camera_position(ada, yaw, dist=CAM_DIST, pitch=CAM_PITCH):
    t, p = math.radians(yaw), math.radians(pitch)
    return (ada[0] + dist * math.cos(p) * math.sin(t), ada[1] + LOOK_H + dist * math.sin(p),
            ada[2] + dist * math.cos(p) * math.cos(t))


def damp_factor(k, dt):
    return 1 - math.exp(-k * dt)


def move_vector(ix, iz, yaw):
    """ix: +1 right, -1 left; iz: +1 forward, -1 back. Returns a unit (or zero) direction."""
    f, rt = forward(yaw), right(yaw)
    v = tuple(rt[i] * ix + f[i] * iz for i in range(3))
    return normalize(v)


def facing_yaw(d):
    return math.degrees(math.atan2(-d[0], -d[2]))


# ------------------------------------------------------------------ collide3d.ts
def push_out(px, pz, box, radius=RADIUS):
    """box = (minx, minz, maxx, maxz). Returns the circle's new centre."""
    cx = min(max(px, box[0]), box[2])
    cz = min(max(pz, box[1]), box[3])
    dx, dz = px - cx, pz - cz
    d = math.hypot(dx, dz)
    if d >= radius or d == 0:
        return (px, pz)
    k = (radius - d) / d
    return (px + dx * k, pz + dz * k)


def cell_box(c, row):
    return (c * CELL, row * CELL, c * CELL + CELL, row * CELL + CELL)


# ------------------------------------------------------------------ astar.ts
def astar(start, goal, m=MARKET, closed=None):
    h = lambda a: abs(a[0] - goal[0]) + abs(a[1] - goal[1])
    openq = [(h(start), 0, start)]
    came, g = {start: None}, {start: 0}
    expanded = 0
    while openq:
        _, gc, cur = heapq.heappop(openq)
        if gc > g[cur]:
            continue
        expanded += 1
        if closed is not None:
            closed.append(cur)
        if cur == goal:
            path, n = [], cur
            while n is not None:
                path.append(n)
                n = came[n]
            return path[::-1], expanded
        for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            n = (cur[0] + dx, cur[1] + dz)
            if blocked(n[0], n[1], m):
                continue
            if gc + 1 < g.get(n, 1e9):
                g[n] = gc + 1
                came[n] = cur
                heapq.heappush(openq, (gc + 1 + h(n), gc + 1, n))
    return None, expanded


def bfs_count(start, goal, m):
    from collections import deque
    seen, q, n = {start}, deque([start]), 0
    while q:
        cur = q.popleft()
        n += 1
        if cur == goal:
            return n
        for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            nb = (cur[0] + dx, cur[1] + dz)
            if not blocked(nb[0], nb[1], m) and nb not in seen:
                seen.add(nb)
                q.append(nb)
    return n


# ------------------------------------------------------------------ round.ts
ROUND_TIME, HIT_PENALTY = 120.0, 10.0


def market_svg(s, x0, y0, k, path=None):
    for row, line in enumerate(MARKET):
        for c, ch in enumerate(line):
            x, y = x0 + c * k, y0 + row * k
            if ch == '#':
                s.rect(x, y, k, k, STALL, opacity=0.75, stroke='#ffffff')
            else:
                s.rect(x, y, k, k, '#f8fafc', stroke=LIGHT)
            if ch in ITEMS:
                s.circle(x + k / 2, y + k / 2, k * 0.22, ITEM, stroke=INK)
                s.text(x + k / 2, y + k / 2 + 4, ch, size=11, weight='bold')
            elif ch == 'P':
                s.circle(x + k / 2, y + k / 2, k * 0.25, BLUE)
            elif ch == 'G':
                s.rect(x + k * 0.25, y + k * 0.3, k * 0.5, k * 0.4, '#f5f5f4', stroke=INK)
            elif ch == 'E':
                s.rect(x + 2, y + 2, k - 4, k - 4, GREEN, opacity=0.5)
    if path:
        pts = ' L'.join(f'{x0 + c * k + k / 2:.1f},{y0 + row * k + k / 2:.1f}' for c, row in path)
        s.path('M' + pts, RED, width=3, dash='6 4')


# ================================================================== core 20: space and transforms
def core20():
    stall = cell_to_world(3, 2)
    assert stall == (7, 0, 5)
    sign = (0, 1.8, 1)
    assert r(to_world(sign, stall)) == (7, 1.8, 6)
    assert r(to_world(sign, stall, 90)) == (8, 1.8, 5)
    assert r(to_world(sign, stall, 180)) == (7, 1.8, 4)
    assert r(to_world(sign, stall, 0, 1.5)) == (7, 2.7, 6.5)
    assert r(to_world(sign, stall, 30)) == (7.5, 1.8, 5.866)
    assert r(rotate_y((7, 1.8, 6), 90)) == (6, 1.8, -7)          # translate first, then rotate: wrong
    assert length((4, 0, 3)) == 5 and r(normalize((4, 0, 3)), 1) == (0.8, 0, 0.6)
    assert round(math.radians(90), 4) == 1.5708
    # quiz
    assert r(to_world((0, 1, 2), (10, 0, 4))) == (10, 1, 6) and r(rotate_y((0, 0, 2), 90)) == (2, 0, 0)
    assert length((6, 0, 8)) == 10 and r(to_world((1, 0, 0), (5, 0, 5), 90)) == (5, 0, 4)
    assert r(to_world((0, 2, 1), (3, 0, 3), 0, 2)) == (3, 4, 5) and round(math.radians(45), 4) == 0.7854
    assert r(normalize((0, 0, -5))) == (0, 0, -1)

    s = Svg(760, 330, 'Three.js axes: x to the right, y up, z towards you; a stall at (7, 0, 5) with its sign at local (0, 1.8, 1) ends up at world (7, 1.8, 6)')
    s.text(380, 24, 'Local position + the parent\'s position = world position', size=16, weight='bold')
    ox, oy = 170, 240
    arrow(s, ox, oy, ox + 110, oy, RED); s.text(ox + 125, oy + 5, 'x', size=14, color=RED, weight='bold')
    arrow(s, ox, oy, ox, oy - 110, GREEN); s.text(ox, oy - 120, 'y (up)', size=14, color=GREEN, weight='bold')
    arrow(s, ox, oy, ox - 60, oy + 50, BLUE); s.text(ox - 75, oy + 66, 'z (towards you)', size=13, color=BLUE, weight='bold')
    s.text(ox, oy + 20, '(0, 0, 0)', size=11, color=GREY, anchor='start')
    bx, by = 430, 190
    s.rect(bx, by, 150, 80, STALL, opacity=0.35, stroke=STALL, width=2)
    s.text(bx + 75, by + 50, 'stall at (7, 0, 5)', size=13, weight='bold')
    s.rect(bx + 45, by - 60, 60, 26, ORANGE, opacity=0.4, stroke=ORANGE, width=2)
    s.text(bx + 75, by - 42, 'sign', size=12, weight='bold')
    s.text(bx + 190, by - 60, 'local (0, 1.8, 1)', size=12, color=PURPLE, anchor='start')
    s.text(bx + 190, by - 40, '+ stall (7, 0, 5)', size=12, color=PURPLE, anchor='start')
    s.text(bx + 190, by - 20, '= world (7, 1.8, 6)', size=12, color=GREEN, anchor='start', weight='bold')
    s.circle(bx + 75, by + 80, 4, INK); s.text(bx + 75, by + 98, 'stall\'s origin', size=11, color=GREY)
    s.save('gd3-axes-and-parent.svg', OUT)

    s = Svg(760, 320, 'Seen from above: turning the stall by 0, 90 and 180 degrees about y carries its sign from (7, 6) to (8, 5) to (7, 4)')
    s.text(380, 24, 'Turning about y, seen from above (x right, z down the page)', size=16, weight='bold')
    for i, yaw in enumerate((0, 90, 180)):
        cx, cz = 130 + i * 250, 165
        k = 55
        s.rect(cx - k, cz - k, 2 * k, 2 * k, STALL, opacity=0.25, stroke=STALL, width=2)
        wx, _, wz = to_world(sign, stall, yaw)
        px, pz = cx + (wx - 7) * k, cz + (wz - 5) * k
        arrow(s, cx, cz, px, pz, PURPLE)
        s.circle(px, pz, 6, ORANGE, stroke=INK)
        s.circle(cx, cz, 3, INK)
        s.text(cx, 270, f'yaw {yaw}°', size=14, weight='bold')
        s.text(cx, 292, f'sign at ({wx:g}, {wz:g})', size=12, color=GREEN)
    s.save('gd3-turning.svg', OUT)

    s = Svg(720, 300, 'Order matters: scale, then turn, then move gives (8, 1.8, 5); moving first and then turning about the world origin gives (6, 1.8, -7)')
    s.text(360, 24, 'Scale, then rotate, then translate', size=16, weight='bold')
    rows = [('right order', ['sign (0, 1.8, 1)', 'turn 90°: (1, 1.8, 0)', 'move by (7, 0, 5): (8, 1.8, 5)'], GREEN),
            ('wrong order', ['sign (0, 1.8, 1)', 'move by (7, 0, 5): (7, 1.8, 6)', 'turn 90°: (6, 1.8, −7)'], RED)]
    for j, (name, steps, col) in enumerate(rows):
        y = 80 + j * 110
        s.text(70, y + 30, name, size=13, color=col, weight='bold')
        for i, t in enumerate(steps):
            x = 140 + i * 195
            s.rect(x, y + 8, 180, 40, col, opacity=0.1, stroke=col)
            s.text(x + 90, y + 33, t, size=12)
            if i < 2:
                arrow(s, x + 180, y + 28, x + 195, y + 28, col)
    s.save('gd3-order.svg', OUT)


# ================================================================== core 21: the pipeline
def core21():
    assert r(project((0, 0, -5)), 1) == (640, 360)
    assert r(project((1, 0, -5)), 1) == (764.7, 360)
    assert r(project((2, 0, -10)), 1) == (764.7, 360)
    assert r(project((1, 0, -2.5)), 1) == (889.4, 360)
    assert r(project((0, 1, -5)), 1) == (640, 235.3)
    assert round(1 / math.tan(math.radians(30)), 4) == 1.7321
    assert close(lambert((0, 1, 0), (math.sin(math.radians(60)), math.cos(math.radians(60)), 0)), 0.5)
    assert lambert((0, 1, 0), (0, 1, 0)) == 1 and lambert((0, 1, 0), (0, -1, 0)) == 0
    assert close(lambert((1, 0, 0), (0.6, 0.8, 0)), 0.6) and close(lambert((0, 1, 0), (0.6, 0.8, 0)), 0.8)
    assert 6 * 2 == 12 and 6 * 4 == 24 and 12 * 3 == 36
    # quiz
    assert r(project((3, 0, -15)), 1) == (764.7, 360) and r(project((0, -1, -5)), 1) == (640, 484.7)
    assert close(lambert((0, 0, 1), (0, 0.6, 0.8)), 0.8) and lambert((1, 0, 0), (-1, 0, 0)) == 0
    assert 1280 * 720 == 921600

    stages = [('vertices: corners of triangles, in the model\'s own space', 'data'),
              ('vertex shader: model → world → camera → clip', 'prog'),
              ('perspective divide: x / −z, y / −z', 'fixed'),
              ('rasterise: which pixels each triangle covers', 'fixed'),
              ('fragment shader: the colour of each pixel (lighting)', 'prog'),
              ('depth test: keep the nearest; write to the screen', 'fixed')]
    from svgkit import flowchart
    flowchart(stages, 'gd3-pipeline.svg', 'The 3D pipeline: vertices go through the vertex shader, the perspective divide, rasterising, the fragment shader and the depth test to become pixels', OUT)

    s = Svg(760, 330, 'Seen from the side: points (1, 0, -5) and (2, 0, -10) lie on the same line through the camera, so both land at screen x 764.7')
    s.text(380, 24, 'Perspective: divide by distance, so far things shrink', size=16, weight='bold')
    cx, cy, k = 60, 250, 60
    s.circle(cx, cy, 6, INK); s.text(cx, cy + 22, 'camera', size=12)
    s.line(cx, cy, cx + 11 * k, cy, color=GREY, dash='4 4'); s.text(cx + 11 * k, cy + 18, '−z (where the camera looks)', size=11, color=GREY, anchor='end')
    for (x, z, col) in ((1, -5, BLUE), (2, -10, ORANGE)):
        px, py = cx + -z * k, cy - x * k
        s.line(cx, cy, px, py, color=col, width=2)
        s.circle(px, py, 6, col)
        s.text(px, py - 12, f'({x}, 0, {z})', size=12, color=col, weight='bold')
    s.line(cx + k, cy - 60, cx + k, cy + 20, color=PURPLE, width=3)
    s.text(cx + k + 8, cy - 64, 'screen: x / −z = 0.2 for both', size=12, color=PURPLE, anchor='start')
    s.save('gd3-perspective.svg', OUT)

    s = Svg(720, 300, 'Lambert lighting: a floor facing up, lit from 60 degrees off vertical, gets cos 60 = 0.5 of the full light')
    s.text(360, 24, 'Brightness = cos(angle between the surface\'s normal and the light)', size=15, weight='bold')
    for i, (deg, b) in enumerate(((0, 1.0), (60, 0.5), (120, 0.0))):
        x0, y0 = 120 + i * 240, 230
        s.line(x0 - 80, y0, x0 + 80, y0, color=INK, width=4)
        arrow(s, x0, y0, x0, y0 - 100, GREEN); s.text(x0 + 6, y0 - 104, 'n', size=13, color=GREEN, anchor='start')
        t = math.radians(deg)
        arrow(s, x0, y0, x0 + 100 * math.sin(t), y0 - 100 * math.cos(t), ORANGE)
        s.text(x0 + 110 * math.sin(t), y0 - 110 * math.cos(t) - 6, 'light', size=12, color=ORANGE)
        s.rect(x0 - 70, y0 + 10, 140, 26, '#facc15', opacity=b * 0.9 + 0.05, stroke=GREY)
        s.text(x0, y0 + 54, f'{deg}° → {b:g}' + (' (clamped)' if deg > 90 else ''), size=13, weight='bold')
    s.save('gd3-lambert.svg', OUT)


# ================================================================== core 22: cameras and controllers
def core22():
    ada = (3, 0, 3)
    assert r(camera_position(ada, 0)) == (3, 4, 8.196)
    assert r(camera_position(ada, 90)) == (8.196, 4, 3)
    assert round(6 * math.cos(math.radians(30)), 3) == 5.196 and round(6 * math.sin(math.radians(30)), 3) == 3
    mv = move_vector(1, 1, 0)
    assert r(mv, 4) == (0.7071, 0, -0.7071) and round(0.7071 * SPEED * DT, 4) == 0.0471
    assert r(move_vector(0, 1, 90)) == (-1, 0, 0) and r(move_vector(1, 0, 90)) == (0, 0, -1)
    assert round(facing_yaw((1, 0, 0))) == -90 and round(facing_yaw((0, 0, -1))) == 0
    t = damp_factor(10, DT)
    assert round(t, 4) == 0.1535 and round(2 * (1 - t), 3) == 1.693
    assert close(2 * (1 - damp_factor(10, 1 / 144)) ** 144, 2 * (1 - t) ** 60)  # same after 1 s, any rate
    assert round(2 * math.exp(-10), 5) == 0.00009
    stall = cell_box(2, 1)
    assert stall == (4, 2, 6, 4)
    assert r(push_out(3.7, 3.0, stall), 4) == (3.6, 3.0)
    assert r(push_out(3.8, 1.8, stall), 4) == (3.7172, 1.7172)
    assert push_out(3.5, 3.0, stall) == (3.5, 3.0)
    # quiz
    assert r(camera_position((10, 0, 4), 0)) == (10, 4, 9.196) and r(camera_position((0, 0, 0), 180)) == (0, 4, -5.196)
    assert r(move_vector(-1, 0, 0)) == (-1, 0, 0) and r(move_vector(0, -1, 90)) == (1, 0, 0)
    assert round(damp_factor(5, DT), 3) == 0.080 and r(push_out(6.2, 3.0, stall), 4) == (6.4, 3.0)
    assert round(SPEED * DT, 4) == 0.0667

    s = Svg(760, 320, 'The follow camera seen from the side: 6 m from Ada at a 30 degree pitch, so 5.196 m back and 3 m up from a point 1 m above her feet')
    s.text(380, 24, 'The follow camera: distance 6 m, pitch 30°', size=16, weight='bold')
    gx, gy, k = 520, 260, 40
    s.line(60, gy, 720, gy, color=GREY)
    s.rect(gx - 10, gy - 70, 20, 70, BLUE, opacity=0.6); s.text(gx, gy + 20, 'Ada (3, 0, 3)', size=12, color=BLUE)
    lx, ly = gx, gy - 1 * k
    s.circle(lx, ly, 4, INK); s.text(lx + 18, ly + 4, 'look point, 1 m up', size=11, anchor='start', color=GREY)
    cx, cy = lx + 5.196 * k * -1, ly - 3 * k
    s.line(cx, cy, lx, ly, color=PURPLE, width=2.5)
    s.rect(cx - 16, cy - 10, 32, 20, INK, opacity=0.85); s.text(cx, cy - 18, 'camera (3, 4, 8.196)', size=12, weight='bold')
    s.line(cx, ly, lx, ly, color=ORANGE, dash='4 3'); s.text((cx + lx) / 2, ly + 16, '6 cos 30° = 5.196 m back (+z)', size=12, color=ORANGE)
    s.line(cx, cy, cx, ly, color=GREEN, dash='4 3'); s.text(cx - 8, (cy + ly) / 2, '6 sin 30° = 3 m', size=12, color=GREEN, anchor='end')
    s.text((cx + lx) / 2 + 10, (cy + ly) / 2 - 12, '6 m', size=13, color=PURPLE, weight='bold')
    s.save('gd3-follow-camera.svg', OUT)

    s = Svg(760, 330, 'Seen from above: at camera yaw 0, forward is -z and right is +x, so W and D together move along (0.7071, 0, -0.7071); at yaw 90, W moves along -x')
    s.text(380, 24, 'Keys move Ada relative to the camera, seen from above', size=16, weight='bold')
    for i, yaw in enumerate((0, 90)):
        cx, cz = 200 + i * 360, 180
        f, rt = forward(yaw), right(yaw)
        k = 100
        for vec, label, col in ((f, 'W (forward)', GREEN), (rt, 'D (right)', RED)):
            arrow(s, cx, cz, cx + vec[0] * k, cz + vec[2] * k, col)
            side = abs(vec[0]) > 0.5
            s.text(cx + vec[0] * k, cz + vec[2] * k + (-12 if side else (-10 if vec[2] < 0 else 22)), label, size=12, color=col)
        mv = move_vector(1, 1, yaw)
        arrow(s, cx, cz, cx + mv[0] * k, cz + mv[2] * k, PURPLE, 3)
        s.circle(cx, cz, 9, BLUE)
        s.text(cx, 300, f'camera yaw {yaw}°: W + D = ({mv[0]:.4f}, 0, {mv[2]:.4f})'.replace('-0.0000', '0').replace('0.0000', '0'), size=12, weight='bold')
    s.save('gd3-camera-relative.svg', OUT)

    s = Svg(720, 330, 'A circle of radius 0.4 against a stall box from x 4 to 6: at (3.7, 3) it overlaps by 0.1 and is pushed to (3.6, 3); at the corner it is pushed out diagonally')
    s.text(360, 24, 'Pushing Ada (a circle) out of a stall (a box)', size=16, weight='bold')
    k, x0, y0 = 90, 300, 20
    X = lambda x: x0 + (x - 2.5) * k
    Y = lambda z: y0 + (z - 1.0) * k
    s.rect(X(4), Y(2), 2 * k, 2 * k, STALL, opacity=0.35, stroke=STALL, width=2); s.text(X(5), Y(3), 'stall (4..6, 2..4)', size=12, weight='bold')
    for (px, pz), col in (((3.7, 3.0), BLUE), ((3.8, 1.8), PURPLE)):
        nx, nz = push_out(px, pz, stall)
        s.add(f'<circle cx="{X(px):.1f}" cy="{Y(pz):.1f}" r="{0.4 * k:.1f}" fill="none" stroke="{col}" stroke-dasharray="4 3" stroke-width="1.5"/>')
        s.add(f'<circle cx="{X(nx):.1f}" cy="{Y(nz):.1f}" r="{0.4 * k:.1f}" fill="{col}" fill-opacity="0.15" stroke="{col}" stroke-width="2"/>')
        cx_, cz_ = min(max(px, 4), 6), min(max(pz, 2), 4)
        s.circle(X(cx_), Y(cz_), 4, RED)
        s.text(X(nx) - 0.4 * k - 6, Y(nz) + 4, f'({px}, {pz}) → ({nx:.4g}, {nz:.4g})', size=12, color=col, anchor='end')
    s.text(X(4) + 8, Y(4) + 22, 'red dot: the nearest point of the box', size=11, color=RED, anchor='start')
    s.save('gd3-push-out.svg', OUT)


# ================================================================== core 23: the 3D frame budget
def frustum_visible(cam, yaw, fov, far, pts):
    f = forward(yaw)
    half = math.radians(fov / 2)
    seen = []
    for p in pts:
        d = (p[0] - cam[0], 0, p[2] - cam[2])
        dist = length(d)
        if dist == 0 or dist > far:
            continue
        ang = math.acos(max(-1, min(1, (d[0] * f[0] + d[2] * f[2]) / dist)))
        if ang <= half:
            seen.append(p)
    return seen


def lod(dist):
    return 'high' if dist < 10 else 'medium' if dist < 25 else 'low'


def core23():
    stalls = find('#')
    assert len(stalls) == 63
    assert 63 * 2 == 126
    assert round(1000 / 60, 2) == 16.67 and round(1000 / 30, 2) == 33.33
    assert 1920 * 1080 == 2073600 and 1280 * 720 == 921600 and round(921600 / 2073600, 2) == 0.44
    assert 300 * 2 == 600 and close(600 * 0.02, 12)
    assert lod(6) == 'high' and lod(18) == 'medium' and lod(40) == 'low'
    assert round(2073600 * 2.5) == 5184000
    # a frustum over a grid of 400 trees, from the middle looking -z, 90 degree view, 30 m far
    trees = [(x * 4 - 38, 0, z * 4 - 38) for x in range(20) for z in range(20)]
    seen = frustum_visible((0, 0, 0), 0, 90, 30, trees)
    assert len(trees) == 400 and len(seen) == 44
    # quiz
    assert 50 * 3 == 150 and lod(9.9) == 'high' and lod(25) == 'low' and round(1000 / 144, 2) == 6.94
    assert 3840 * 2160 == 8294400 and 8294400 // 2073600 == 4

    s = Svg(720, 300, 'Draw calls: 63 stalls drawn one by one cost 63 draw calls; drawn as one instanced mesh they cost 1')
    s.text(360, 24, 'Separate meshes against one instanced mesh', size=16, weight='bold')
    for i, (label, calls, col) in enumerate((('63 separate stall meshes', 63, RED), ('1 InstancedMesh, 63 copies', 1, GREEN))):
        y = 80 + i * 100
        s.text(30, y + 24, label, size=13, anchor='start', weight='bold')
        s.rect(260, y + 6, calls * 6, 30, col, opacity=0.5, stroke=col)
        s.text(270 + calls * 6, y + 27, f'{calls} draw call' + ('s' if calls > 1 else ''), size=13, anchor='start', color=col, weight='bold')
    s.text(360, 290, 'each draw call is CPU work to set up, whatever it draws', size=12, color=GREY)
    s.save('gd3-instancing.svg', OUT)

    s = Svg(720, 380, 'Frustum culling seen from above: of 400 trees in a grid, 44 are inside a 90 degree, 30 m view and get drawn')
    s.text(360, 22, 'Frustum culling: draw only what is inside the view', size=16, weight='bold')
    k, cx, cy = 4.2, 360, 200
    for t in trees:
        on = t in seen
        s.circle(cx + t[0] * k, cy + t[2] * k, 3.2 if on else 2.2, GREEN if on else LIGHT)
    for a in (-45, 45):
        ang = math.radians(a)
        s.line(cx, cy, cx - 30 * k * math.sin(ang), cy - 30 * k * math.cos(ang), color=PURPLE, width=1.5, dash='5 4')
    s.circle(cx, cy, 6, INK)
    s.text(cx, cy + 22, 'camera, looking −z', size=12)
    s.text(cx, 370, '44 of 400 trees drawn; the other 356 are skipped before the GPU sees them', size=12, color=GREY)
    s.save('gd3-frustum.svg', OUT)


# ================================================================== core 24: shaders
def core24():
    assert 200 * 200 == 40000 and 40000 // 24 == 1666
    assert 4096 * 4096 * 4 == 67108864
    # shader: baseColour * (ambient + 0.75 * light), ambient 0.25
    shade = lambda light: 0.25 + 0.75 * max(0.0, light)  # noqa: E731
    assert close(lambert((0, 1, 0), (0.6, 0.8, 0)), 0.8) and close(shade(0.8), 0.85) and close(shade(-0.5), 0.25)
    s = Svg(720, 260, 'One cube 200 by 200 pixels on screen: the vertex shader runs 24 times, the fragment shader about 40,000 times')
    s.text(360, 24, 'Why the fragment shader is where the cost is', size=16, weight='bold')
    for i, (label, n, col) in enumerate((('vertex shader runs', 24, BLUE), ('fragment shader runs', 40000, ORANGE))):
        y = 80 + i * 80
        s.text(30, y + 22, label, size=13, anchor='start', weight='bold')
        w = max(3, 440 * math.log10(n) / math.log10(40000))
        s.rect(220, y + 4, w, 28, col, opacity=0.5, stroke=col)
        s.text(228 + w, y + 24, f'{n:,}', size=13, anchor='start', color=col, weight='bold')
    s.text(360, 250, 'bars on a log scale: one run per corner against one run per pixel', size=12, color=GREY)
    s.save('gd3-shader-counts.svg', OUT)
    stages = [('render depth from the light\'s view: the shadow map', 'prog'),
              ('render the scene from the camera', 'prog'),
              ('for each pixel: how far is it from the light?', 'fixed'),
              ('farther than the shadow map says? then it is in shadow', 'data')]
    from svgkit import flowchart
    flowchart(stages, 'gd3-shadow-map.svg', 'Shadow mapping: draw depth from the light, then each pixel compares its distance to the light with the stored depth', OUT)


# ================================================================== core 25: physics
def spring(method, k=10.0, dt=0.1, steps=100):
    x, v = 1.0, 0.0
    for _ in range(steps):
        a = -k * x
        if method == 'explicit':
            x, v = x + v * dt, v + a * dt
        else:
            v = v + a * dt
            x = x + v * dt
    return 0.5 * v * v + 0.5 * k * x * x


def core25():
    e0 = 0.5 * 10 * 1
    ex, si = spring('explicit'), spring('semi')
    assert e0 == 5 and ex > 1000 * e0 and 2.5 < si < 7.5
    assert round(ex) == 68903 and round(si, 2) == 4.52
    v1 = 9.81 / 60
    assert round(v1, 4) == 0.1635 and round(v1 / 60, 6) == 0.002725
    assert round(500 / 60, 2) == 8.33 and round(2.5 / 60, 4) == 0.0417 and 30 / 60 == 0.5 and 0.2 * 60 == 12
    q = (0, math.sin(math.radians(45)), 0, math.cos(math.radians(45)))
    assert r(q, 4) == (0, 0.7071, 0, 0.7071)
    # quiz
    assert round(9.81 / 30, 3) == 0.327 and 0.1 * 60 == 6 and round(900 / 120, 1) == 7.5
    assert r((0, math.sin(math.radians(90)), 0, math.cos(math.radians(90))), 4) == (0, 1, 0, 0)

    s = Svg(720, 300, 'A spring stepped 100 times with dt = 0.1: explicit Euler lets its energy grow from 5 to about 68,900; semi-implicit Euler keeps it near 5')
    s.text(360, 24, 'The same spring, two orderings: energy over 100 steps', size=16, weight='bold')
    x0, y0, w, h = 80, 260, 580, 200
    s.line(x0, y0, x0 + w, y0); s.line(x0, y0, x0, y0 - h)
    for method, col in (('explicit', RED), ('semi', GREEN)):
        pts = []
        for n in range(0, 101, 2):
            e = spring(method, steps=n)
            pts.append(f'{x0 + n / 100 * w:.1f},{y0 - math.log10(e) / 5 * h:.1f}')
        s.path('M' + ' L'.join(pts), col, width=2.5)
    for p in range(0, 6):
        s.text(x0 - 6, y0 - p / 5 * h + 4, f'{10 ** p:,}', size=10, anchor='end', color=GREY)
    s.text(x0 + w, y0 - math.log10(ex) / 5 * h - 8, 'explicit: 68,903', size=12, color=RED, anchor='end', weight='bold')
    s.text(x0 + w, y0 - math.log10(si) / 5 * h - 8, 'semi-implicit: 4.52', size=12, color=GREEN, anchor='end', weight='bold')
    s.text(x0 + w / 2, y0 + 20, 'step (energy on a log scale; it starts at 5)', size=11, color=GREY)
    s.save('gd3-euler-energy.svg', OUT)

    s = Svg(720, 220, 'Tunnelling: a ball at 30 m/s moves 0.5 m per 1/60 s step, so a 0.2 m wall can fall between two steps and never be touched')
    s.text(360, 24, 'Tunnelling: the wall is never touched on any step', size=16, weight='bold')
    k, x0, y0 = 180, 90, 130
    s.rect(x0 + 1.15 * k, y0 - 60, 0.2 * k, 120, STALL, opacity=0.6); s.text(x0 + 1.25 * k, y0 + 80, 'wall 0.2 m', size=12)
    for i, x in enumerate((0, 0.5, 1.0, 1.5, 2.0)):
        s.circle(x0 + x * k, y0, 10, BLUE if x < 1.2 else RED)
        s.text(x0 + x * k, y0 - 18, f'step {i}', size=11, color=GREY)
    s.text(360, 205, '30 m/s × 1/60 s = 0.5 m per step: step 2 is before the wall, step 3 is past it', size=12, color=GREY)
    s.save('gd3-tunnelling.svg', OUT)


# ================================================================== core 26: physics engines
def core26():
    pairs = lambda n: n * (n - 1) // 2
    assert pairs(10) == 45 and pairs(100) == 4950 and pairs(1000) == 499500 and pairs(10) * 100 == 4500
    assert pairs(1000) // (pairs(10) * 100) == 111  # broad phase: 111 times fewer pairs
    assert 1.5 - 0 == 1.5 and 2 - 1.5 == 0.5
    v = math.sqrt(2 * 9.81 * 2)
    assert round(v, 3) == 6.264 and round(v * 0.5, 3) == 3.132 and round((v * 0.5) ** 2 / (2 * 9.81), 3) == 0.5
    # quiz
    assert pairs(50) == 1225 and pairs(20) == 190 and round(0.8 ** 2 * 3, 2) == 1.92 and 3 - 1.2 == 1.8
    src = '''digraph { rankdir=LR; bgcolor="white"; node [fontname="Helvetica", shape=box, style="rounded,filled", fillcolor="#dbeafe"]; edge [fontname="Helvetica", fontsize=11];
      all [label="1,000 bodies\\n499,500 possible pairs"]; broad [label="broad phase\\nboxes in a grid or tree\\n(cheap)", fillcolor="#fef3c7"];
      few [label="a few hundred pairs\\nthat might touch"]; narrow [label="narrow phase\\nexact shape tests", fillcolor="#fef3c7"];
      contacts [label="contacts\\n(point, normal, depth)"]; solver [label="solver\\npush apart, a few iterations", fillcolor="#d1fae5"];
      all -> broad -> few -> narrow -> contacts -> solver; }'''
    save_dot(src, 'gd3-physics-step.svg', 'One physics step: 499,500 possible pairs are cut by the broad phase, tested exactly in the narrow phase, and the contacts go to the solver', OUT)
    s = Svg(720, 260, 'Three kinds of body: static stalls never move, a kinematic goat is moved by code, a dynamic crate of oranges is moved by the engine')
    s.text(360, 24, 'Static, kinematic and dynamic bodies', size=16, weight='bold')
    for i, (name, who, col) in enumerate((('static', 'a stall: never moves', GREY), ('kinematic', 'a goat: your code moves it', PURPLE), ('dynamic', 'a crate: gravity and hits move it', ORANGE))):
        x = 40 + i * 230
        s.rect(x, 70, 200, 120, col, opacity=0.15, stroke=col, width=2)
        s.text(x + 100, 115, name, size=16, weight='bold', color=col)
        s.text(x + 100, 145, who, size=12)
    s.save('gd3-body-types.svg', OUT)


# ================================================================== core 27: A*
SMALL = ['......', '..#...', '..#...', '......']


def core27():
    closed = []
    path, exp = astar((0, 1), (5, 1), SMALL, closed)
    assert len(path) - 1 == 7 and exp == 13 and bfs_count((0, 1), (5, 1), SMALL) == 21
    g = {(0, 0): 0}
    h = lambda a: abs(a[0] - 5) + abs(a[1] - 1)
    assert h((0, 1)) == 5 and h((1, 1)) == 4 and h((0, 0)) == 6 and h((1, 0)) == 5 and h((2, 0)) == 4
    ada, goat = find('P')[0], find('G')[0]
    assert ada == (1, 1) and goat == (9, 7)
    gp, gexp = astar(goat, ada)
    assert len(gp) - 1 == 14 and gexp == 30 and bfs_count(goat, ada, MARKET) == 57
    assert abs(9 - 1) + abs(7 - 1) == 14
    assert round(14 * CELL / 2.5, 1) == 11.2
    # quiz
    assert abs(3 - 0) + abs(4 - 1) == 6 and 4 + 7 == 11

    s = Svg(620, 400, 'A* on a 6 by 4 grid: from S to G round a wall in 7 steps; it opens 13 cells where breadth-first search opens 21')
    s.text(310, 24, 'A* on a 6 × 4 grid: g + h = f in every cell', size=16, weight='bold')
    k, x0, y0 = 80, 70, 50
    gs = {}
    import collections
    q = collections.deque([(0, 1)]); gs[(0, 1)] = 0
    while q:
        c = q.popleft()
        for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            n = (c[0] + dx, c[1] + dz)
            if not blocked(n[0], n[1], SMALL) and n not in gs:
                gs[n] = gs[c] + 1; q.append(n)
    on_path = set(path)
    for row, line in enumerate(SMALL):
        for c, ch in enumerate(line):
            x, y = x0 + c * k, y0 + row * k
            if ch == '#':
                s.rect(x, y, k, k, STALL, opacity=0.7, stroke='#ffffff')
                continue
            fill = GREEN if (c, row) in on_path else (BLUE if (c, row) in closed else '#f8fafc')
            s.rect(x, y, k, k, fill, opacity=0.25 if fill != '#f8fafc' else 1, stroke=LIGHT)
            gv, hv = gs[(c, row)], h((c, row))
            s.text(x + k / 2, y + 34, f'{gv} + {hv} = {gv + hv}', size=12, weight='bold')
    s.text(x0 + k / 2, y0 + k + 62, 'S', size=14, color=BLUE, weight='bold')
    s.text(x0 + 5 * k + k / 2, y0 + k + 62, 'G', size=14, color=RED, weight='bold')
    s.text(310, 390, 'green: the path (7 steps) · blue: opened but not on the path · white: never opened', size=12, color=GREY)
    s.save('gd3-astar-small.svg', OUT)

    s = Svg(560, 470, 'The market from above: a goat at cell (9, 7) finds a 14-step path to Ada at cell (1, 1) with A*')
    s.text(280, 24, 'Market Maze: the goat\'s A* path to Ada (14 steps)', size=16, weight='bold')
    market_svg(s, 40, 50, 40, gp)
    s.text(280, 460, 'brown: stalls · yellow: the shopping list · green: the exit', size=12, color=GREY)
    s.save('gd3-market-path.svg', OUT)


# ================================================================== core 28: behaviour trees and utility
def core28():
    scores = {'eat': 0.8 * 0.5, 'chase': 0.9 * 0.6, 'rest': (1 - 0.6) * 1.0}
    assert max(scores, key=scores.get) == 'chase' and round(scores['chase'], 2) == 0.54 and close(scores['eat'], 0.4)
    q2 = {'eat': 0.8 * 0.9, 'chase': 0.3 * 0.6, 'rest': 0.4}
    assert max(q2, key=q2.get) == 'eat' and close(q2['eat'], 0.72)
    assert 10 * 9 == 90
    q3 = {'attack': 0.7 * 0.3, 'flee': 0.4 * 0.6, 'guard': 0.2}
    assert max(q3, key=q3.get) == 'flee' and close(q3['attack'], 0.21) and close(q3['flee'], 0.24)
    src = '''digraph { rankdir=TB; bgcolor="white"; node [fontname="Helvetica", shape=box, style="rounded,filled", fillcolor="#dbeafe"]; edge [fontname="Helvetica", fontsize=11];
      root [label="Selector ?\\n(first child that succeeds)", fillcolor="#fef3c7"];
      flee [label="Sequence →\\nrun home"]; chase [label="Sequence →\\nchase Ada"]; wander [label="wander\\n(fallback)", fillcolor="#d1fae5"];
      c1 [label="hit in the last 3 s?", shape=ellipse, fillcolor="#e5e7eb"]; a1 [label="go to start cell", fillcolor="#d1fae5"];
      c2 [label="Ada within 10 m?", shape=ellipse, fillcolor="#e5e7eb"]; a2 [label="follow A* path", fillcolor="#d1fae5"];
      root -> flee; root -> chase; root -> wander; flee -> c1; flee -> a1; chase -> c2; chase -> a2; }'''
    save_dot(src, 'gd3-behaviour-tree.svg', 'A goat\'s behaviour tree: a selector tries run home (if just hit), then chase Ada (if within 10 m), then wander', OUT)
    s = Svg(680, 250, 'Utility scores for a goat: eat 0.4, chase 0.54, rest 0.4, so it chases')
    s.text(340, 24, 'Utility: score every action, do the highest', size=16, weight='bold')
    for i, (name, v) in enumerate(scores.items()):
        y = 60 + i * 55
        s.text(100, y + 22, name, size=14, anchor='end', weight='bold')
        col = GREEN if name == 'chase' else BLUE
        s.rect(115, y + 4, v * 600, 28, col, opacity=0.45, stroke=col)
        s.text(122 + v * 600, y + 24, f'{v:.2g}', size=13, anchor='start')
    s.text(340, 240, 'eat = hunger 0.8 × food nearby 0.5 · chase = Ada near 0.9 × energy 0.6 · rest = 1 − energy 0.6', size=11, color=GREY)
    s.save('gd3-utility.svg', OUT)


# ================================================================== core 29: multiplayer
def core29():
    assert 2 * 50 == 100 and 1000 / 20 == 50 and 100 / 50 == 2
    step = 4 / 60
    assert round(2 * step, 4) == 0.1333 and round(5 * step, 4) == 0.3333
    assert 10 * 20 * 3 * 4 == 2400 and 10 * 20 * 3 * 2 == 1200
    # quiz
    assert 2 * 80 == 160 and 1000 / 10 == 100 and round(3 * step, 1) == 0.2 and 8 * 30 * 3 * 4 == 2880
    s = Svg(760, 300, 'Three clocks: your own character is drawn now (predicted), the server is 50 ms behind, and other players are drawn 100 ms in the past')
    s.text(380, 24, 'Everyone sees a different moment', size=16, weight='bold')
    x0, w = 80, 600
    T = lambda ms: x0 + w - (-ms) / 200 * w if ms <= 0 else x0 + w
    s.line(x0, 230, x0 + w, 230)
    for ms in (-200, -150, -100, -50, 0):
        s.line(T(ms), 225, T(ms), 235); s.text(T(ms), 252, f'{ms} ms' if ms else 'now', size=11, color=GREY)
    for y, ms, label, col in ((80, 0, 'you (client-side prediction)', BLUE), (130, -50, 'the server\'s latest state reaching you', ORANGE), (180, -100, 'other players (interpolated)', PURPLE)):
        s.circle(T(ms), y, 9, col)
        s.text(T(ms) - 14, y + 4, label, size=12, color=col, anchor='end', weight='bold')
    s.save('gd3-netcode-times.svg', OUT)


# ================================================================== core 30: tools
def core30():
    assert 8 * 60 // 4 == 120 and 8 * 3600 // 4 == 7200
    assert 8 * 60 // 2 == 240 and round(4 * 4 / 3, 2) == 5.33 and round(4 * 4 / 3, 1) == 5.3
    assert 4096 * 4096 * 4 / 2 ** 20 == 64 and 4096 * 4096 / 2 ** 20 == 16 and round(16 * 4 / 3, 1) == 21.3
    assert 2048 * 2048 * 4 / 2 ** 20 == 16
    stages = [('author files: .blend, .psd, .wav', 'data'), ('import', 'fixed'),
              ('process: compress textures, make LODs, bake light, build colliders', 'prog'),
              ('platform files: BC7 / ASTC textures, packed meshes', 'data'), ('package: the build players download', 'fixed')]
    from svgkit import flowchart
    flowchart(stages, 'gd3-content-pipeline.svg', 'The content pipeline: author files are imported, processed and packed for each platform before they ship', OUT)
    s = Svg(680, 220, 'In an 8-hour day, a 4-minute wait allows 120 tries; a 4-second wait allows 7,200')
    s.text(340, 24, 'Iteration time: how many tries fit in a day', size=16, weight='bold')
    for i, (label, n, col) in enumerate((('4 min to see a change', 120, RED), ('4 s to see a change', 7200, GREEN))):
        y = 70 + i * 60
        s.text(190, y + 22, label, size=13, anchor='end', weight='bold')
        w = 400 * math.log10(n) / math.log10(7200)
        s.rect(200, y + 4, w, 28, col, opacity=0.45, stroke=col)
        s.text(208 + w, y + 24, f'{n:,} tries', size=13, anchor='start')
    s.text(340, 205, 'log scale; real tries are fewer, because thinking takes time too', size=11, color=GREY)
    s.save('gd3-iteration.svg', OUT)


# ================================================================== core 31: the ladder
def core31():
    stages = [('Pong: input, collision, score', 'prog'), ('Breakout: many objects, juice', 'prog'),
              ('a one-level platformer (Rooftop Runner)', 'data'), ('a top-down game with AI', 'prog'),
              ('a small 3D game (Market Maze)', 'data'), ('pick a direction', 'fixed')]
    from svgkit import flowchart
    flowchart(stages, 'gd3-ladder.svg', 'The ladder of first games: Pong, Breakout, a one-level platformer, a top-down game with AI, a small 3D game, then a direction', OUT)


# ================================================================== the Three.js lessons' own numbers
def threejs():
    # market.ts
    assert cell_to_world(1, 1) == (3, 0, 3) and world_to_cell(3.0, 3.0) == (1, 1) and world_to_cell(7.9, 4.1) == (3, 2)
    assert len(find('#')) == 63 and len([c for c in ''.join(MARKET) if c in ITEMS]) == 5
    assert cell_to_world(*find('E')[0]) == (11, 0, 19) and cell_to_world(*find('T')[0]) == (21, 0, 3)
    assert 12 * CELL == 24 and 10 * CELL == 20
    # controller: one step of W at yaw 0 from (3, 0, 3)
    mv = move_vector(0, 1, 0)
    assert r(tuple(p + c * SPEED * DT for p, c in zip((3, 0, 3), mv)), 4) == (3, 0, 2.9333)
    # collide3d: walking into the stall at cell (2, 2) from the left
    assert r(push_out(3.75, 5.0, cell_box(2, 2)), 4) == (3.6, 5.0)
    # astar
    for ch, n in (('T', 13), ('Y', 4), ('O', 13), ('R', 12), ('F', 7), ('E', 12)):
        p, _ = astar(find('P')[0], find(ch)[0])
        assert len(p) - 1 == n, (ch, len(p) - 1)
    # round.ts
    left = ROUND_TIME - 37.5 - HIT_PENALTY
    assert left == 72.5 and max(0, 5.0 - HIT_PENALTY) == 0
    # quiz numbers
    assert cell_to_world(4, 6) == (9, 0, 13) and world_to_cell(12.5, 0.4) == (6, 0) and round(0.5 * 1.8, 1) == 0.9
    assert round(damp_factor(10, 1 / 30), 4) == 0.2835 and 120 - 3 * 10 == 90
    # Three.js lesson quizzes, 19-22
    assert round(1600 / 900, 2) == 1.78 and (1280 * min(3, 2)) * (720 * min(3, 2)) == 3686400 and close(36 / 60 * 1.5, 0.9)
    assert length((6, 0, 8)) == 10 and r(to_world((0, 1.8, 1), (3, 0, 9), 90), 3) == (4, 1.8, 9)
    assert world_to_cell(15.2, 7.9) == (7, 3) and (15 * CELL) * (8 * CELL) == 480
    shade = lambda n, l: 0.25 + 0.75 * lambert(n, l)  # noqa: E731
    assert close(shade((0, 1, 0), (0, 0.6, 0.8)), 0.7) and close(shade((0, 0, -1), (0, 0.6, 0.8)), 0.25)
    assert close(shade((0, 1, 0), (0.6, 0.8, 0)), 0.85) and close(shade((1, 0, 0), (0.6, 0.8, 0)), 0.7)
    assert 1024 * 1024 * 4 / 2 ** 20 == 4
    # Three.js lesson quizzes, 23-26
    assert r(camera_position((5, 0, 7), 0), 3) == (5, 4, 12.196) and round(4 * (1 - damp_factor(10, 1 / 60)), 3) == 3.386
    assert r(forward(180), 4) == (0, 0, 1) and round(5 + 4 / 60, 4) == 5.0667 and round(facing_yaw((-1, 0, 0)), 6) == 90
    assert r(push_out(5.8, 3.0, cell_box(3, 1)), 4) == (5.6, 3.0) and round(0.4 * 60) == 24 and round(4 / 60, 3) == 0.067
    v = math.sqrt(2 * 9.81 * 1.25)
    assert round(v, 3) == 4.952 and round((0.2 * v) ** 2 / (2 * 9.81), 3) == 0.05 and round(0.2 * v, 3) == 0.99
    # Three.js lesson quizzes, 27-30
    manh = lambda a, b: abs(a[0] - b[0]) + abs(a[1] - b[1])  # noqa: E731
    assert manh((2, 3), (7, 1)) == 7 and 4 + manh((3, 5), (6, 1)) == 11 and 0.5 * 60 == 30 and 14 * CELL / 2.5 == 11.2
    choice = lambda since, gap: 'home' if since < 3 else 'chase' if gap <= 10 else 'wander'  # noqa: E731
    assert 120 - 50.5 - 2 * 10 == 49.5 and choice(4, 12) == 'wander' and choice(2, 5) == 'home'
    assert 1 + 15 == 16 and 63 + 15 == 78 and round(1000 / 21, 1) == 47.6 and round(1000 / 144, 2) == 6.94
    assert 120 * 60 == 7200 and 1280 * min(2.75, 2) == 2560

    with open(os.path.join(DATA, 'market.txt'), 'w') as f:
        f.write('\n'.join(MARKET) + '\n')
    s = Svg(560, 470, 'The Market Maze map from above: 12 by 10 cells of 2 m, stalls in brown, five shopping-list items, Ada top-left, a goat, and the exit at the bottom')
    s.text(280, 24, 'market.txt: 12 × 10 cells, each 2 m square', size=16, weight='bold')
    market_svg(s, 40, 50, 40)
    s.text(280, 460, 'T tomatoes · Y yam · O onions · R rice · F fish · blue: Ada · white: goat', size=12, color=GREY)
    s.save('gd3-market-map.svg', OUT)


if __name__ == '__main__':
    for fn in (core20, core21, core22, core23, core24, core25, core26, core27, core28, core29, core30, core31, threejs):
        fn()
