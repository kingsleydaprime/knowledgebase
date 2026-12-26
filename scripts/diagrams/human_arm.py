"""The human arm: muscle and joint forces, muscle strength and body proportions, without numpy.

    python3 scripts/diagrams/human_arm.py

checks biomechanics/08 (the human arm), then draws its pictures: biomechanics/images/ha-*.svg. Run from the vault root.
"""
import math
import os
import re

from calculus_117 import arrow
from mock_kit import BLUE, GREEN, GREY, INK, ORANGE, RED, SKY, WOOD, Pic, axes, curve

OUT = 'biomechanics/images'
LESSON = 'biomechanics/08-the-human-arm.md'
G = 9.81
BONE, FLESH = '#fef3c7', '#fca5a5'
near = lambda a, b, tol=1e-9: abs(a - b) <= tol  # noqa: E731


def muscle(loads, d):
    """The pull that balances loads [(force, lever arm)], for a muscle with a lever arm d."""
    return sum(w * a for w, a in loads) / d


def check():
    t = open(LESSON, encoding='utf-8').read()
    f = muscle([(1.5 * G, .17), (5 * G, .35)], .04)
    assert near(f, 492.5, 1) and near(f - 6.5 * G, 428.7, 1) and near(f / (5 * G), 10, .1) and near(428.7 / G, 44, .5)
    assert near(muscle([(1.5 * G, .17), (2 * G, .35)], .04), 235, 1)
    assert near(muscle([(60, .35), (-1.5 * G, .17)], .025), 740, 1)
    d = .12 * math.sin(math.radians(15))
    assert near(d, .0311, 5e-5) and near(muscle([(3.5 * G, .3), (G, .6)], d), 521, 2)
    w = (30 * 40 * .04 - 2.5) / .35
    assert near(w, 130, .01) and near(w / G, 13, .3)
    assert near((.818 + .44) * 1.75, 2.20, .005) and near((.818 + .44) * 1.55, 1.95, .005)
    assert near(.186 + .146 + .108, .44) and near(2.8 + 1.6 + .6, 5) and near(.35 / .04, 8.75)
    assert near(muscle([(20, .3)], .04), 150) and 300 - 15 - 25 == 260 and 12 * 30 == 360 and near(.44 * 1.6, .704)
    used, made = set(re.findall(r'images/(ha-[\w-]+\.svg)', t)), set(re.findall(r"'(ha-[\w-]+\.svg)'", open(__file__, encoding='utf-8').read()))
    assert used == made, used ^ made


def bone(s, x1, y1, x2, y2, w=16):
    """A bone: a thick line with two knobs."""
    s.line(x1, y1, x2, y2, INK, w + 4), s.circle(x1, y1, w * .75 + 2, INK), s.circle(x2, y2, w * .75 + 2, INK)
    s.line(x1, y1, x2, y2, BONE, w), s.circle(x1, y1, w * .75, BONE), s.circle(x2, y2, w * .75, BONE)


def belly(s, x1, y1, x2, y2, fat, color=RED):
    """A muscle from one point to another, fatter when it works."""
    a = math.atan2(y2 - y1, x2 - x1)
    nx, ny, mx, my = -math.sin(a) * fat, math.cos(a) * fat, (x1 + x2) / 2, (y1 + y2) / 2
    s.add(f'<path d="M {x1:.1f} {y1:.1f} Q {mx + nx:.1f} {my + ny:.1f} {x2:.1f} {y2:.1f} Q {mx - nx:.1f} {my - ny:.1f} {x1:.1f} {y1:.1f} Z" fill="{FLESH if color == RED else SKY}" stroke="{color}" stroke-width="2"/>')


def pictures():
    os.makedirs(OUT, exist_ok=True)
    s = Pic(720, 230, 'The bones of the arm')
    s.poly([(30, 60), (95, 80), (85, 170), (45, 190)], BONE)
    bone(s, 105, 100, 340, 110, 18), bone(s, 368, 96, 560, 96, 9), bone(s, 366, 124, 560, 122, 9)
    s.rect(575, 88, 34, 42, BONE, INK, 2)
    for i in range(4):
        s.line(612, 93 + 11 * i, 690, 86 + 15 * i, INK, 7), s.line(612, 93 + 11 * i, 690, 86 + 15 * i, BONE, 4)
    s.line(590, 86, 630, 58, INK, 8), s.line(590, 86, 630, 58, BONE, 5)
    for x, y, lab, c in ((60, 215, 'scapula', INK), (222, 80, 'humerus', INK), (465, 78, 'radius', INK), (465, 152, 'ulna', INK), (650, 165, 'hand: 27 bones', INK), (140, 145, 'shoulder', BLUE), (352, 170, 'elbow', BLUE), (560, 190, 'wrist', BLUE)):
        s.t(x, y, lab, c, 15)
    s.save('ha-bones.svg', OUT)

    s = Pic(640, 330, 'Seven freedoms')
    S, E, W, E2 = (110, 80), (260, 230), (450, 170), (300, 60)
    s.line(*S, *E2, GREY, 3, '7 5'), s.line(*E2, *W, GREY, 3, '7 5'), s.t(330, 48, 'elbow moved, hand still', GREY, 14, 'start')
    s.line(*S, *E, BLUE, 9), s.line(*E, *W, BLUE, 9), s.line(*W, 520, 150, GREEN, 9)
    for (x, y), n, lab, dx, dy, side in ((S, 3, 'shoulder', -6, -34, 'middle'), (E, 1, 'elbow', 0, 44, 'middle'), ((355, 200), 1, 'forearm', 0, 42, 'middle'), (W, 2, 'wrist', 22, 40, 'middle')):
        s.ball(x, y, 17, n, '#ffffff'), s.t(x + dx, y + dy, lab, INK, 15, side)
    s.arc(*S, 34, 200, 330, ORANGE, 2.6, head=True), s.arc(*E, 32, 40, 130, ORANGE, 2.6, head=True), s.arc(355, 200, 28, 60, 150, ORANGE, 2.6, head=True), s.arc(*W, 30, 40, 140, ORANGE, 2.6, head=True)
    s.t(545, 148, 'hand', GREEN, 15, 'start'), s.t(320, 316, '3 + 1 + 1 + 2 = 7', INK, 17)
    s.save('ha-freedoms.svg', OUT)

    s = Pic(700, 300, 'The two muscles of the elbow')
    for ox, bend, lab in ((40, True, 'bending: the biceps pulls'), (380, False, 'straightening: the triceps pulls')):
        sh, el = (ox + 90, 50), (ox + 90, 200)
        hand = (ox + 230, 150) if bend else (ox + 190, 262)
        k = .24
        fx, fy = el[0] + k * (hand[0] - el[0]), el[1] + k * (hand[1] - el[1])
        bx, by = el[0] - (18 if bend else 20), el[1] + (8 if bend else -8)
        belly(s, sh[0] + 14, sh[1] + 8, fx, fy - 6, 40 if bend else 16, RED if bend else GREY)
        belly(s, sh[0] - 14, sh[1] + 8, bx, by, 14 if bend else 38, GREY if bend else RED)
        bone(s, *sh, *el, 13), bone(s, *el, *hand, 11), s.ball(*hand, 13, fill=WOOD)
        s.t(ox + 145, 290, lab, INK, 15), s.t(ox + (152 if bend else 128), 110, 'biceps', RED if bend else GREY, 14, 'start'), s.t(ox + (62 if bend else 48), 130, 'triceps', GREY if bend else RED, 14, 'end')
    s.save('ha-pair.svg', OUT)

    s = Pic(700, 290, 'What reduces the pull of a muscle')
    P = axes(s, 60, 230, 260, 170, (.5, 1.6), (0, 1.1), [.6, .8, 1, 1.2, 1.4], (), 'length (1 = middle)', 'pull', fx=lambda v: f'{v:g}')
    curve(s, P, lambda x: math.exp(-((x - 1) / .28) ** 2), .5, 1.55, BLUE, 3)
    s.circle(*P(1, 1), 6, RED), s.t(*P(1.07, 1.02), 'strongest here', RED, 13, 'start')
    P = axes(s, 400, 230, 260, 170, (0, 1.05), (0, 1.1), [0, .5, 1], (), 'speed of shortening (1 = fastest)', 'pull', fx=lambda v: f'{v:g}')
    curve(s, P, lambda v: (1 - v) / (1 + 4 * v), 0, 1, BLUE, 3)
    s.circle(*P(0, 1), 6, RED), s.t(P(0, 1)[0] + 14, P(0, 1)[1] + 6, 'holding still', RED, 13, 'start')
    s.save('ha-muscle.svg', OUT)

    def beam(s, x, y, k, length, w=26):
        s.rect(x, y - w / 2, k * length, w, BONE, INK, 2), s.ball(x, y, 9, fill='#ffffff')

    s = Pic(700, 330, 'The forces on the forearm that holds a keg')
    x0, y0, k = 130, 160, 1350
    beam(s, x0, y0, k, .37)
    arrow(s, x0 + .04 * k, y0 - 14, x0 + .04 * k, y0 - 125, RED, 5), s.t(x0 + .04 * k + 12, 48, 'muscle 492.5 N', RED, 16, 'start')
    arrow(s, x0, y0 - 105, x0, y0 - 13, BLUE, 5), s.t(x0 - 12, 80, 'joint 428.7 N', BLUE, 16, 'end')
    arrow(s, x0 + .17 * k, y0 + 13, x0 + .17 * k, y0 + 50, INK, 3), s.t(x0 + .17 * k + 10, y0 + 46, 'forearm 14.7 N', INK, 15, 'start')
    arrow(s, x0 + .35 * k, y0 + 13, x0 + .35 * k, y0 + 70, INK, 3.6), s.t(x0 + .35 * k + 10, y0 + 46, 'keg', INK, 15, 'start'), s.t(x0 + .35 * k + 10, y0 + 64, '49.1 N', INK, 15, 'start')
    s.dim(x0, 252, x0 + .04 * k, 252, ''), s.t(x0 - 10, 257, '4 cm', GREY, 13.5, 'end'), s.dim(x0, 280, x0 + .17 * k, 280, '17 cm', -10), s.dim(x0, 312, x0 + .35 * k, 312, '35 cm', -10)
    s.save('ha-keg.svg', OUT)

    s = Pic(700, 290, 'The forces when the hand presses on a table')
    x0, y0, k = 190, 130, 1150
    s.rect(x0 + .29 * k, y0 + 16, 150, 16, WOOD, INK, 2), s.t(x0 + .29 * k + 120, y0 + 54, 'table', GREY, 14)
    s.rect(x0 - .025 * k, y0 - 13, .395 * k, 26, BONE, INK, 2), s.ball(x0, y0, 9, fill='#ffffff')
    arrow(s, x0 - .025 * k, y0 - 14, x0 - .025 * k, y0 - 105, RED, 5), s.t(x0 - .025 * k - 12, 44, 'triceps 740 N', RED, 16, 'end')
    arrow(s, x0 + .17 * k, y0 + 13, x0 + .17 * k, y0 + 50, INK, 3), s.t(x0 + .17 * k - 10, y0 + 46, '14.7 N', INK, 15, 'end')
    arrow(s, x0 + .35 * k, y0 + 90, x0 + .35 * k, y0 + 36, GREEN, 4), s.t(x0 + .35 * k - 12, y0 + 84, 'table pushes 60 N', GREEN, 15, 'end')
    s.dim(x0 - .025 * k, 232, x0, 232, ''), s.t(x0 - .025 * k - 10, 237, '2.5 cm', GREY, 13.5, 'end'), s.dim(x0, 262, x0 + .35 * k, 262, '35 cm', 14), s.t(x0, y0 - 20, 'elbow', BLUE, 14, 'start')
    s.save('ha-push.svg', OUT)

    s = Pic(700, 270, 'The forces on an arm held out level')
    x0, y0, k = 80, 140, 830
    beam(s, x0, y0, k, .62, 22), s.wall(x0 - 14, 60, 210)
    a = (x0 + .12 * k, y0 - 11)
    arrow(s, *a, a[0] - 125 * math.cos(math.radians(15)), a[1] - 125 * math.sin(math.radians(15)), RED, 5)
    s.t(a[0] + 10, a[1] - 34, 'deltoid 521 N, at 15° to the bone', RED, 16, 'start')
    for d, w, lab in ((.3, 40, 'arm 34.3 N'), (.6, 28, 'bottle 9.81 N')):
        arrow(s, x0 + d * k, y0 + 11, x0 + d * k, y0 + 11 + w, INK, 3), s.t(x0 + d * k - 10, y0 + 40, lab, INK, 15, 'end')
    s.dim(x0, 215, x0 + .3 * k, 215, '30 cm', -10), s.dim(x0, 248, x0 + .6 * k, 248, '60 cm', -10)
    s.save('ha-shoulder.svg', OUT)

    s = Pic(640, 130, 'What the elbow muscles can turn')
    k = 540 / 48
    s.rect(50, 40, 2.5 * k, 44, ORANGE, INK, 1.6), s.rect(50 + 2.5 * k, 40, 45.5 * k, 44, '#bbf7d0', INK, 1.6)
    s.t(50 + 25 * k, 68, 'left for the load: 45.5 N·m', INK, 16), s.t(50, 108, 'the forearm: 2.5', ORANGE, 15, 'start'), s.t(590, 28, '48 N·m in all', GREY, 15, 'end')
    s.save('ha-limit.svg', OUT)

    s = Pic(520, 420, 'How high a person reaches')
    g, k, x = 390, 160, 210
    Y = lambda m: g - m * k  # noqa: E731
    s.ground(60, 460, g), s.ball(x, Y(1.62), 20, fill=WOOD)
    for x2 in (x - 22, x + 22):
        s.line(x, Y(.9), x2, g, BLUE, 9)
    s.line(x, Y(1.5), x, Y(.9), BLUE, 13), s.line(x, Y(1.43), x + 34, Y(1.43), BLUE, 9), s.line(x + 34, Y(1.43), x + 34, Y(2.2), RED, 9), s.line(x, Y(1.43), x - 34, Y(.75), BLUE, 9)
    s.line(100, Y(2.2), 420, Y(2.2), GREY, 1.4, '5 4'), s.line(100, Y(1.43), 420, Y(1.43), GREY, 1.4, '5 4'), s.line(100, Y(1.75), x, Y(1.75), GREY, 1.4, '5 4')
    s.dim(330, g, 330, Y(1.43), ''), s.t(342, Y(.7), 'shoulder 1.43 m', GREY, 15, 'start'), s.dim(330, Y(1.43), 330, Y(2.2), ''), s.t(342, Y(1.78), 'arm 0.77 m', RED, 15, 'start')
    s.t(430, Y(2.2) + 5, '2.20 m', INK, 16, 'start'), s.t(94, Y(1.75) + 5, '1.75 m', INK, 15, 'end')
    s.save('ha-reach.svg', OUT)


if __name__ == '__main__':
    check()
    pictures()
    print('all numbers agree; pictures drawn')
