"""Robot vision: the pinhole camera, depth from two cameras, blobs, and a servo loop with a late picture, without numpy.

    python3 scripts/diagrams/robot_vision.py

checks robotics/21 (robot vision and visual servoing), then draws its pictures: robotics/images/rv-*.svg. Run from the vault root.
"""
import re

from calculus_117 import arrow
from mock_kit import BLUE, GREEN, GREY, INK, ORANGE, RED, SKY, Pic, axes
from robust_norms import box

OUT = 'robotics/images'
LESSON = 'robotics/21-robot-vision-and-visual-servoing.md'
MANGO = '#fbbf24'
near = lambda a, b, tol=1e-9: abs(a - b) <= tol  # noqa: E731


def pixel(X, Z, f=800, u0=320):
    return u0 + f * X / Z


def world(u, Z, f=800, u0=320):
    return (u - u0) * Z / f


def stereo(left, right, f=800, B=.06):
    return f * B / (left - right)


def middle(cells):
    return sum(u for u, _ in cells) / len(cells), sum(v for _, v in cells) / len(cells)


def servo(gain, late, guess=.5, steps=30, f=800, Z=.5, T=.1, e=80.):
    seen, path = [e] * (late + 1), [e]
    for _ in range(steps):
        v = gain * guess / f * seen[0]
        e -= f / Z * v * T
        seen = seen[1:] + [e]
        path.append(e)
    return path


BLOB = [(3, 2), (4, 2), (2, 3), (3, 3), (4, 3), (5, 3), (3, 4), (4, 4)]


def output():
    rows = []
    for g, l, z in ((2, 0, .5), (2, 0, .6), (5, 0, .5), (2, 3, .5), (5, 3, .5)):
        p = servo(g, l, z)
        rows.append(f'gain {g}, late {l}, Z guess {z}: after 1 s {p[10]:.0f}, after 3 s {p[30]:.0f} pixels')
    return '\n'.join(rows)


def check():
    t = open(LESSON, encoding='utf-8').read()
    assert near(pixel(.1, .5), 480) and near(pixel(.1, 1) - 320, 80) and near(world(260, .6), -.045)
    assert near(stereo(400, 304), .5) and near(stereo(40, 0), 1.2)
    assert middle(BLOB) == (3.5, 3)
    assert near(2 * .5 / 800 * 80, .1)
    p = servo(2, 0)
    assert near(p[1], 64) and near(p[2], 51.2) and near(p[3], 41, .05) and near(p[10], 9, .5)
    assert servo(5, 0)[9] < 1 and near(servo(5, 0)[1], 40)
    late = [abs(v) for v in servo(5, 3, steps=60)]
    assert max(late[40:]) > max(late[15:30]) > max(late[4:10])                  # each swing is bigger
    assert '```text\n' + output() + '\n```' in t, output()
    assert near(pixel(.2, .8, 600, 300), 450) and near(stereo(420, 370, 750, .1), 1.5) and near(3 * .5 / 500 * 50, .15) and near(1 - 4 * .15, .4)
    used, made = set(re.findall(r'images/(rv-[\w-]+\.svg)', t)), set(re.findall(r"'(rv-[\w-]+\.svg)'", open(__file__, encoding='utf-8').read()))
    assert used == made, used ^ made


def camera(s, x, y, lab='', w=44):
    """A camera that looks down, with its lens at (x, y)."""
    s.rect(x - w / 2, y - 34, w, 24, '#cbd5e1', INK, 2), s.poly([(x - 9, y - 10), (x + 9, y - 10), (x + 5, y), (x - 5, y)], '#64748b')
    if lab:
        s.t(x, y - 44, lab, INK, 14)


def pictures():
    s = Pic(740, 300, 'Seeing, then steering')
    s.ground(20, 330, 270), s.rect(30, 238, 300, 14, '#475569', INK, 1.5)
    s.line(70, 238, 70, 120, BLUE, 12), s.line(70, 120, 190, 70, BLUE, 10), s.line(190, 70, 190, 110, BLUE, 8), s.ball(70, 120, 10, fill='#ffffff'), s.ball(190, 70, 9, fill='#ffffff')
    camera(s, 190, 150), s.line(190, 150, 160, 236, GREY, 1.4, '5 4'), s.line(190, 150, 290, 236, GREY, 1.4, '5 4'), s.ball(262, 222, 15, fill=MANGO)
    s.t(160, 136, 'camera', GREY, 13, 'end'), s.t(290, 212, 'mango', ORANGE, 14, 'start')
    box(s, 400, 50, 140, 62, 'vision', 'find the mango', '#dcfce7', GREEN), box(s, 590, 50, 130, 62, 'servoing', 'steer the hand', SKY, BLUE)
    s.path('M 214 126 L 330 126 L 330 81', INK, 2), arrow(s, 330, 81, 397, 81, INK, 2.2), s.t(352, 72, 'picture', GREY, 13), arrow(s, 540, 81, 587, 81, INK, 2.2), s.t(563, 72, 'place', GREY, 13)
    s.line(655, 112, 655, 170, INK, 2.2), s.t(560, 162, 'hand speed', GREY, 13), arrow(s, 655, 170, 380, 170, INK, 2.2), s.t(372, 175, 'to the arm', INK, 14, 'end')
    s.save('rv-loop.svg', OUT)

    s = Pic(620, 380, 'The pinhole camera seen from above')
    cx, cy = 200, 250
    s.line(cx, 350, cx, 30, GREY, 1.6, '6 4'), s.line(80, 180, 420, 180, GREEN, 4), s.t(430, 185, 'picture', GREEN, 15, 'start')
    s.line(cx, cy, 440, 50, RED, 2.4), s.ball(440, 50, 16, fill=MANGO), s.circle(cx, cy, 7, INK), s.t(cx - 14, cy + 22, 'camera', INK, 15, 'end')
    px = cx + 240 * 70 / 200
    s.circle(px, 180, 6, RED), s.dim(cx, 160, px, 160, 'fX/Z', -13, RED), s.dim(cx, 50, 422, 50, 'X', -10), s.dim(545, cy, 545, 50, 'Z', -12), s.dim(110, cy, 110, 180, 'f', 14), s.line(cx, cy, 552, cy, GREY, 1)
    s.t(cx - 8, 204, 'u₀', GREEN, 15, 'end'), s.t(px + 10, 204, 'u', RED, 16, 'start')
    s.save('rv-pinhole.svg', OUT)

    s = Pic(620, 250, 'The same pixels, two different mangoes')
    s.line(80, 125, 580, 35, GREY, 1.8, '6 4'), s.line(80, 125, 580, 215, GREY, 1.8, '6 4'), s.circle(80, 125, 7, INK), s.t(80, 155, 'camera', INK, 14)
    s.line(160, 95, 160, 155, GREEN, 4), s.t(160, 82, 'picture', GREEN, 14), s.ball(270, 125, 33, fill=MANGO), s.ball(480, 125, 70, fill=MANGO), s.t(270, 130, 'small', INK, 14), s.t(480, 130, 'big', INK, 15)
    s.save('rv-depth.svg', OUT)

    s = Pic(660, 330, 'Two cameras and one mango')
    L, R, M = (150, 60), (310, 60), (270, 220)
    camera(s, *L, 'left'), camera(s, *R, 'right'), s.line(*L, *M, BLUE, 2.2), s.line(*R, *M, RED, 2.2), s.ball(*M, 17, fill=MANGO)
    s.dim(150, 252, 310, 252, 'B = 0.06 m', 15), s.dim(80, 60, 80, 220, 'Z', 14)
    for y, u, c, lab in ((50, 400, BLUE, 'left picture'), (180, 304, RED, 'right picture')):
        s.rect(410, y, 220, 90, '#f8fafc', INK, 2), s.ball(410 + u * 220 / 640, y + 45, 11, fill=MANGO), s.t(520, y - 10, lab, c, 14), s.t(410 + u * 220 / 640 + 18, y + 50, u, c, 15, 'start')
    s.t(520, 306, 'jump: 400 − 304 = 96', INK, 16)
    s.save('rv-stereo.svg', OUT)

    s = Pic(440, 330, 'The middle of a blob')
    x0, y0, c = 80, 50, 40
    for u in range(8):
        s.t(x0 + (u + .5) * c, y0 - 10, u, GREY, 13)
        for v in range(6):
            if u == 0:
                s.t(x0 - 14, y0 + (v + .5) * c + 5, v, GREY, 13)
            s.rect(x0 + u * c, y0 + v * c, c, c, MANGO if (u, v) in BLOB else '#ffffff', '#94a3b8', 1)
    s.t(x0 + 4 * c, 22, 'u', INK, 16), s.t(38, y0 + 3 * c + 5, 'v', INK, 16)
    mu, mv = middle(BLOB)
    mx, my = x0 + (mu + .5) * c, y0 + (mv + .5) * c
    s.line(mx - 11, my, mx + 11, my, RED, 3.4), s.line(mx, my - 11, mx, my + 11, RED, 3.4), s.t(x0 + 6.6 * c, y0 + 5.6 * c, '(3.5, 3)', RED, 16)
    s.save('rv-blob.svg', OUT)

    s = Pic(660, 360, 'The gain and the late picture')
    P = axes(s, 60, 290, 570, 230, (0, 2.5), (-150, 150), [0, .5, 1, 1.5, 2, 2.5], [-100, 0, 100], 'time (s)', 'error (pixels)', fx=lambda v: f'{v:g}')
    s.line(*P(0, 0), *P(2.5, 0), GREY, 1.6)
    for i, (g, l, c, lab) in enumerate(((5, 3, RED, 'gain 5, three pictures late'), (5, 0, GREEN, 'gain 5'), (2, 0, BLUE, 'gain 2'))):
        s.path('M ' + ' L '.join('%.1f %.1f' % P(.1 * j, e) for j, e in enumerate(servo(g, l, steps=25))), c, 3)
        x = (70, 330, 450)[i]
        s.line(x, 20, x + 24, 20, c, 4), s.t(x + 32, 25, lab, c, 14, 'start')
    s.save('rv-gains.svg', OUT)


if __name__ == '__main__':
    check()
    pictures()
    print('all numbers agree; pictures drawn')
