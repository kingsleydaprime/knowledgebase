"""Draw the Pygame raycaster pictures (Market Maze lessons 20, 22, 25), checking their numbers.

    python3 scripts/diagrams/gamedev_raycast.py      # run from the vault root

The DDA ray cast from the Pygame lessons is ported here and run on the same small grid the
lessons use; every distance, line height and sprite size a lesson prints is asserted before
anything is drawn. Output: game-development/images/gd-ray-*.svg.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from svgkit import INK, Svg  # noqa: E402

OUT = os.path.join('game-development', 'images')
BLUE, ORANGE, GREEN, PURPLE, RED, GREY = '#2563eb', '#f59e0b', '#059669', '#7c3aed', '#dc2626', '#6b7280'
LIGHT, SKY, FLOOR = '#e5e7eb', '#bae6fd', '#92400e'
WALL_X, WALL_Y = '#b45309', '#78350f'

SMALL = ["#####", "#P..#", "###.#", "#...#", "#####"]


def cast(rows, x, y, rdx, rdy):
    map_x, map_y = int(x), int(y)
    delta_x = abs(1.0 / rdx) if rdx != 0 else math.inf
    delta_y = abs(1.0 / rdy) if rdy != 0 else math.inf
    if rdx < 0:
        step_x, side_x = -1, (x - map_x) * delta_x
    else:
        step_x, side_x = 1, (map_x + 1.0 - x) * delta_x
    if rdy < 0:
        step_y, side_y = -1, (y - map_y) * delta_y
    else:
        step_y, side_y = 1, (map_y + 1.0 - y) * delta_y
    side = 0
    while True:
        if side_x < side_y:
            side_x += delta_x
            map_x += step_x
            side = 0
        else:
            side_y += delta_y
            map_y += step_y
            side = 1
        hit = '#' if not (0 <= map_x < len(rows[0]) and 0 <= map_y < len(rows)) else rows[map_y][map_x]
        if hit == '#':
            break
    dist = ((map_x - x + (1 - step_x) / 2) / rdx if side == 0
            else (map_y - y + (1 - step_y) / 2) / rdy)
    return dist, side


def close(a, b):
    return abs(a - b) <= 1e-9


def arrow(s, x1, y1, x2, y2, col=INK, w=2):
    s.line(x1, y1, x2, y2, color=col, width=w)
    a = math.atan2(y2 - y1, x2 - x1)
    for d in (2.6, -2.6):
        s.line(x2, y2, x2 - 10 * math.cos(a + d / 6), y2 - 10 * math.sin(a + d / 6), color=col, width=w)


def rays_picture():
    assert cast(SMALL, 1.5, 1.5, 1, 0) == (2.5, 0)
    assert cast(SMALL, 1.5, 1.5, 0, -1) == (0.5, 1)
    assert cast(SMALL, 1.5, 1.5, 1, 1) == (0.5, 1)
    assert close(480 / 2.5, 192) and close(480 / 0.5, 960)
    s = Svg(560, 430, 'Casting rays from Ada at (1.5, 1.5) on a 5 by 5 grid: east hits the stall at x = 4 after 2.5 cells, north hits after 0.5')
    s.text(280, 26, 'One ray at a time: step cell to cell until the cell is a stall', size=15, weight='bold')
    k, x0, y0 = 64, 90, 60
    for row, line in enumerate(SMALL):
        for col, ch in enumerate(line):
            fill = '#b45309' if ch == '#' else '#f8fafc'
            s.rect(x0 + col * k, y0 + row * k, k, k, fill, stroke=GREY, width=1)
    px, py = x0 + 1.5 * k, y0 + 1.5 * k
    for (dx, dy), colr, label, lx, ly in (
            ((1, 0), RED, 'east: 2.5', px + 2.5 * k, py - 14),
            ((0, -1), BLUE, 'north: 0.5', px + 52, py - 0.5 * k),
            ((1, 0.66), PURPLE, 'edge ray', px + 95, py + 62)):
        d, _ = cast(SMALL, 1.5, 1.5, dx, dy)
        hx, hy = px + dx * d * k, py + dy * d * k
        s.line(px, py, hx, hy, color=colr, width=2.5)
        s.circle(hx, hy, 5, colr)
        s.text(lx, ly, label, size=13, color=colr, weight='bold')
    s.circle(px, py, 8, BLUE)
    s.text(px, py + 26, 'Ada (1.5, 1.5)', size=13, weight='bold')
    s.text(280, 405, 'distances in cells; the east ray crosses (2,1) (3,1) then stops in the stall at (4,1)', size=12, color=GREY)
    s.save('gd-ray-casting.svg', OUT)


def walls_picture():
    heights = {d: int(480 / d) for d in (0.5, 1, 2, 2.5, 4)}
    assert heights == {0.5: 960, 1: 480, 2: 240, 2.5: 192, 4: 120}
    s = Svg(640, 420, 'Wall strips for the 640 by 480 window: a wall 1 cell away fills the height, 2 cells away is half, 4 cells away a quarter')
    s.text(320, 26, 'One strip per column: height = 480 / distance', size=15, weight='bold')
    horizon = 250
    s.rect(60, 60, 520, horizon - 60, SKY)
    s.rect(60, horizon, 520, 130, FLOOR)
    x = 85
    for d in (4, 2.5, 2, 1, 0.5):
        h = min(heights[d], 380)
        y0 = horizon - h // 2
        colr = WALL_X if d != 2 else WALL_Y
        s.rect(x, y0, 64, h, colr, stroke=INK, width=1)
        s.text(x + 32, horizon + 145, f'{d} cells', size=13, weight='bold')
        s.text(x + 32, y0 - 10 if y0 > 80 else horizon + h // 2 + 20, f'{heights[d]} px', size=13,
               color=INK if y0 > 80 else RED, weight='bold')
        x += 100
    s.text(320, 405, 'half a cell away (960 px) is taller than the window, so the strip is clipped top and bottom', size=12, color=GREY)
    s.save('gd-ray-walls.svg', OUT)


def sprite_picture():
    def project(sx, sy):
        inv_det = 1.0 / (0.0 * 0.0 - 1.0 * 0.66)
        rel_x, rel_y = sx - 1.5, sy - 1.5
        tx = inv_det * (0.0 * rel_x - 1.0 * rel_y)
        ty = inv_det * (-0.66 * rel_x + 0.0 * rel_y)
        return (320 * (1 + tx / ty), ty, 480 / ty)
    assert project(3.5, 1.5) == (320.0, 2.0, 240.0)
    sx, ty, size = project(3.5, 2.5)
    assert close(sx, 562.4242424242424) and (ty, size) == (2.0, 240.0)
    assert project(0.5, 1.5)[1] == -1.0
    assert 480 / 4 == 120
    s = Svg(640, 420, 'A goat 2 cells ahead projects to a 240 px sprite centred on screen; the same goat 4 cells ahead is 120 px; behind Ada there is no sprite')
    s.text(320, 26, 'Sprites size by depth: size = 480 / transformY', size=15, weight='bold')
    for i, (depth, size) in enumerate(((2, 240), (4, 120))):
        x0 = 60 + i * 290
        s.rect(x0, 60, 250, 310, SKY if i == 0 else FLOOR, stroke=GREY, width=1)
        s.line(x0, 215, x0 + 250, 215, color=GREY, width=1.5)
        w = size * 0.8
        bottom = 215 + size / 2
        s.rect(x0 + 125 - w / 2, bottom - size * 0.55, w, size * 0.55, '#e5e7eb', stroke=INK, width=1.5)
        s.rect(x0 + 125 - w * 0.2, bottom - size * 0.8, w * 0.4, size * 0.25, '#e5e7eb', stroke=INK, width=1.5)
        s.text(x0 + 125, 395, f'{depth} cells ahead: {size} px', size=14, weight='bold')
    s.save('gd-ray-sprite.svg', OUT)


if __name__ == '__main__':
    rays_picture()
    walls_picture()
    sprite_picture()
    print('gamedev_raycast: all asserts passed, 3 pictures drawn')
