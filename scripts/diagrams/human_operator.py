"""A person in the loop: the crossover model with a delay, the arm as a spring, and Fitts's law, without numpy.

    python3 scripts/diagrams/human_operator.py

checks robotics/12 (human operator dynamics), then draws its pictures: robotics/images/ho-*.svg. Run from the vault root.
"""
import math
import re

from calculus_117 import arrow
from mock_kit import BLUE, GREEN, GREY, INK, ORANGE, RED, SKY, WOOD, Pic, axes, curve
from robust_norms import box

OUT = 'robotics/images'
LESSON = 'robotics/12-human-operator-dynamics.md'
near = lambda a, b, tol=1e-9: abs(a - b) <= tol  # noqa: E731


def margin(wc, tau):
    return 90 - wc * tau * 57.3


def drive(wc, delay, dt=.01, n=1001):
    past = [0.] * (round(delay / dt) + 1)
    y, path = 0., []
    for _ in range(n):
        path.append(y)
        seen = past.pop(0)
        y += wc * (1 - seen) * dt
        past.append(y)
    return path


def fitts(a, b, D, W):
    return a + b * math.log2(2 * D / W)


def settle(path, dt=.01, band=.05):
    return max(i for i, y in enumerate(path) if abs(y - 1) > band) * dt


def output():
    return '\n'.join(f'wc {w}, delay {d}: passes by {100 * (max(drive(w, d)) - 1):.0f}%' for w, d in ((3, .2), (3, .5), (1.57, .5)))


def check():
    t = open(LESSON, encoding='utf-8').read()
    for w, d, m in ((3, .2, 55.6), (3, .5, 4), (1.57, .5, 45), (2, .35, 49.9), (2, .3, 55.6)):
        assert near(margin(w, d), m, .06), (w, d, margin(w, d))
    assert near(45 / 28.65, 1.57, .005) and margin(3, .55) < 0
    assert '```text\n' + output() + '\n```' in t, output()
    assert settle(drive(3, .2)) < 1 and near(settle(drive(1.57, .5)), 3, .15) and near(100 * (max(drive(3, .2)) - 1), 13, .5)
    late = drive(3, .55)
    assert max(late[500:]) > max(late[:300])                     # grows
    assert near(math.sqrt(100 / 1), 10) and near(12 / (2 * math.sqrt(100)), .6) and 9 / 100 == .09 and 9 / 900 == .01
    assert near(fitts(.1, .15, 160, 20), .7) and near(fitts(.1, .15, 160, 10), .85) and near(fitts(0, .2, 100, 25), .6)
    used, made = set(re.findall(r'images/(ho-[\w-]+\.svg)', t)), set(re.findall(r"'(ho-[\w-]+\.svg)'", open(__file__, encoding='utf-8').read()))
    assert used == made, used ^ made


def spring(s, x1, x2, y, color=INK, n=7, r=10):
    k = (x2 - x1 - 30) / (2 * n)
    pts = [(x1, y), (x1 + 15, y)] + [(x1 + 15 + k * (2 * i + 1), y + (-r if i % 2 else r)) for i in range(n)] + [(x2 - 15, y), (x2, y)]
    s.path('M ' + ' L '.join(f'{a:.1f} {b:.1f}' for a, b in pts), color, 2.4)


def damper(s, x1, x2, y, color=INK):
    m = (x1 + x2) / 2
    s.line(x1, y, m - 18, y, color, 2.4), s.path(f'M {m + 18} {y - 13} L {m - 18} {y - 13} L {m - 18} {y + 13} L {m + 18} {y + 13}', color, 2.4)
    s.line(m + 6, y - 9, m + 6, y + 9, color, 3), s.line(m + 6, y, x2, y, color, 2.4)




def pictures():
    s = Pic(720, 240, 'A loop with a person in it')
    box(s, 30, 50, 110, 60, 'screen', 'target, robot', '#dcfce7'), box(s, 220, 50, 140, 60, 'operator', 'eyes, brain, hand', '#fef3c7', ORANGE), box(s, 460, 50, 120, 60, 'robot', 'follows the stick')
    arrow(s, 140, 80, 217, 80, INK, 2.2), arrow(s, 360, 80, 457, 80, INK, 2.2), arrow(s, 580, 80, 705, 80, INK, 2.2)
    s.line(640, 80, 640, 190, INK, 2.2), arrow(s, 640, 190, 422, 190, INK, 2.2), box(s, 300, 162, 120, 56, 'camera'), s.line(300, 190, 85, 190, INK, 2.2), arrow(s, 85, 190, 85, 113, INK, 2.2)
    s.t(178, 68, 'error', GREY, 13), s.t(408, 68, 'stick', GREY, 13), s.t(668, 68, 'place', GREY, 13), s.t(530, 212, 'late', RED, 14), s.t(290, 34, 'late', RED, 14)
    s.save('ho-loop.svg', OUT)

    s = Pic(720, 240, 'The stick held to one side, on three machines')
    for i, (lab, f, c) in enumerate((('place', lambda t: 1, GREEN), ('speed', lambda t: .7 * t, BLUE), ('push', lambda t: .35 * t * t, RED))):
        P = axes(s, 40 + 235 * i, 180, 180, 130, (0, 3), (0, 3.3), range(4), (), 'time (s)', '')
        s.t(130 + 235 * i, 30, f'stick sets the {lab}', c, 15)
        if lab == 'place':
            s.line(*P(0, 0), *P(0, 1), c, 3)
        curve(s, P, f, 0, 3, c, 3)
    s.save('ho-machines.svg', OUT)

    s = Pic(660, 350, 'Three drives to the same target')
    P = axes(s, 50, 290, 580, 235, (0, 6), (0, 2.4), range(7), [0, .5, 1, 1.5, 2], 'time (s)', 'place of the robot', fy=lambda v: f'{v:g}')
    s.line(*P(0, 1), *P(6, 1), GREY, 1.6, '6 4')
    for w, d, c in ((3, .5, RED), (1.57, .5, BLUE), (3, .2, GREEN)):
        s.path('M ' + ' L '.join('%.1f %.1f' % P(.01 * i, y) for i, y in enumerate(drive(w, d)[:601]) if i % 2 == 0), c, 3)
    for i, (lab, c) in enumerate((('0.5 s late, quick steering', RED), ('0.5 s late, gentle steering', BLUE), ('0.2 s late', GREEN))):
        s.line(70 + 215 * i, 22, 92 + 215 * i, 22, c, 4), s.t(98 + 215 * i, 27, lab, c, 13, 'start')
    s.save('ho-steps.svg', OUT)

    s = Pic(560, 220, 'The arm as a mass, a spring and a damper')
    s.wall(60, 30, 190), spring(s, 60, 260, 75), damper(s, 60, 260, 145)
    s.rect(260, 50, 110, 120, WOOD, INK, 2.4), s.t(315, 106, 'M'), s.t(315, 126, 'hand', GREY, 13)
    arrow(s, 460, 110, 375, 110, RED, 3), s.t(470, 115, 'F', RED, 17, 'start')
    s.t(160, 54, 'K', BLUE, 16), s.t(160, 124, 'B', BLUE, 16), arrow(s, 315, 200, 255, 200, GREY, 2), s.t(326, 205, 'x', GREY, 15, 'start')
    s.save('ho-arm.svg', OUT)

    s = Pic(640, 380, 'Distance, width and time')
    s.ball(70, 70, 14, fill=WOOD), s.rect(480, 40, 60, 60, '#dcfce7', GREEN, 2.4), arrow(s, 90, 70, 474, 70, BLUE, 2.4)
    s.dim(70, 118, 510, 118, 'D', 14), s.dim(480, 24, 540, 24, 'W', -10), s.t(70, 46, 'hand', GREY, 13)
    P = axes(s, 70, 325, 520, 130, (0, 6), (0, 1.2), range(7), [0, .5, 1], 'difficulty (bits)', 'time (s)', fy=lambda v: f'{v:g}')
    curve(s, P, lambda b: .1 + .15 * b, 0, 6, BLUE, 3)
    for b, lab in ((4, 'valve 0.7'), (5, 'switch 0.85')):
        x, y = P(b, .1 + .15 * b)
        s.circle(x, y, 6, RED), s.t(x + 4, y + 24, lab, RED, 14)
    s.save('ho-fitts.svg', OUT)


if __name__ == '__main__':
    check()
    pictures()
    print('all numbers agree; pictures drawn')
