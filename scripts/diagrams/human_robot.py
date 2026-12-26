"""People and robots together: protective distance, the force of a knock, blending, virtual walls and marker angles, without numpy.

    python3 scripts/diagrams/human_robot.py

checks robotics/25 (human-robot interaction), then draws its pictures: robotics/images/hri-*.svg. Run from the vault root.
"""
import math
import re

from calculus_117 import arrow
from human_operator import spring
from mock_kit import BLUE, GREEN, GREY, INK, ORANGE, RED, SKY, WOOD, Pic, axes
from robust_norms import box, summer

OUT = 'robotics/images'
LESSON = 'robotics/25-human-robot-interaction.md'
near = lambda a, b, tol=1e-9: abs(a - b) <= tol  # noqa: E731


def apart(vh, tr, ts, vr, B, C):
    return vh * (tr + ts) + vr * tr + B + C


def reduced(a, b):
    return a * b / (a + b)


def knock(v, k, mu):
    return v * math.sqrt(k * mu)


def blend(a, uh, ur):
    return a * uh + (1 - a) * ur


def wall_limit(b, T):
    return 2 * b / T


def joint(s, e, w):
    """The angle at e between the arrows to s and to w, in degrees."""
    a, b = (s[0] - e[0], s[1] - e[1]), (w[0] - e[0], w[1] - e[1])
    return math.degrees(math.acos((a[0] * b[0] + a[1] * b[1]) / math.hypot(*a) / math.hypot(*b)))


def check():
    t = open(LESSON, encoding='utf-8').read()
    assert near(apart(1.6, .1, .3, .5, .08, .1), .87) and near(apart(1.6, .1, .15, .25, .02, .1), .545) and near(apart(1.6, .1, .4, 1, .1, .05), 1.05)
    mu = reduced(.6, 3)
    assert near(mu, .5) and near(knock(1, 75e3, mu), 193.6, .05) and near(140 / knock(1, 75e3, mu), .72, .005) and near(knock(.5, 4e4, 1), 100)
    assert near(.5 * mu * 1, knock(1, 75e3, mu) ** 2 / (2 * 75e3))              # the energy goes into the spring
    assert near(blend(.6, 10, 40), 22) and near(blend(.5, 30, -30), 0) and near(blend(.8, 20, 5), 17)
    assert 1500 * .002 == 3 and near(wall_limit(1, .001), 2000) and near(wall_limit(1, .01), 200) and near(wall_limit(.4, .0005), 1600)
    assert near(joint((20, 140), (20, 110), (44, 128)), 53.1, .05) and near(180 - 53.1, 126.9) and near(joint((0, 2), (0, 0), (1.732, 1)), 60, .01)
    assert 90 / 60 == 1.5
    used, made = set(re.findall(r'images/(hri-[\w-]+\.svg)', t)), set(re.findall(r"'(hri-[\w-]+\.svg)'", open(__file__, encoding='utf-8').read()))
    assert used == made, used ^ made


def person(s, x, g, h=150, color=GREEN):
    """A standing person with the feet at (x, g)."""
    s.ball(x, g - h + 14, 14, fill=WOOD), s.line(x, g - h + 28, x, g - h * .42, color, 9)
    s.line(x, g - h * .42, x - 14, g, color, 7), s.line(x, g - h * .42, x + 14, g, color, 7)


def robot(s, x, g, pts, color=BLUE):
    """An arm on a base at (x, g). pts: the elbow and the hand."""
    s.rect(x - 24, g - 30, 48, 30, '#475569', INK, 1.6)
    p = (x, g - 30)
    for q in pts:
        s.line(*p, *q, color, 10), s.ball(*p, 8, fill='#ffffff')
        p = q
    s.circle(*p, 8, RED)


def pictures():
    s = Pic(700, 300, 'What a person and a robot share')
    s.ground(20, 680, 270), person(s, 90, 270, 170), robot(s, 610, 270, [(570, 130), (420, 175)])
    s.line(90, 140, 160, 175, GREEN, 7), s.line(160, 175, 270, 178, GREEN, 7)
    s.rect(230, 205, 240, 12, WOOD, INK, 1.8), s.line(250, 217, 250, 270, INK, 4), s.line(450, 217, 450, 270, INK, 4)
    s.path('M 290 205 L 290 172 L 318 172 L 330 188 L 392 194 L 398 205 Z', '#7c2d12', 4)
    for i, (lab, c) in enumerate((('space', ORANGE), ('control', RED), ('information', BLUE))):
        y = 34 + 30 * i
        arrow(s, 300, y, 180, y, c, 2.4), arrow(s, 420, y, 540, y, c, 2.4), s.t(360, y + 5, lab, c, 16)
    s.save('hri-three.svg', OUT)

    s = Pic(720, 290, 'The protective distance')
    x0, k = 90, 560 / .87
    s.ground(30, 700, 200), person(s, x0, 200, 130), robot(s, 676, 200, [(690, 90), (x0 + 560, 125)])
    x = x0
    for v, c, lab, lab2 in ((.64, GREEN, '0.64', 'her walk'), (.05, BLUE, '0.05', 'notice'), (.08, '#60a5fa', '0.08', 'brake'), (.10, ORANGE, '0.10', 'extra')):
        s.rect(x, 224, v * k, 20, c, '#ffffff', 1.5), s.t(x + v * k / 2, 262, lab, INK, 13), s.t(x + v * k / 2, 280, lab2, GREY, 12.5)
        x += v * k
    s.dim(x0, 30, x0 + 560, 30, 'S = 0.87 m', -12, RED), s.line(x0 + 560, 36, x0 + 560, 118, GREY, 1.2, '5 4'), arrow(s, x0 + 24, 130, x0 + 100, 130, GREEN, 3), s.t(x0 + 110, 135, '1.6 m/s', GREEN, 14, 'start')
    s.save('hri-distance.svg', OUT)

    s = Pic(640, 210, 'An arm knocks a hand')
    s.rect(50, 70, 170, 70, SKY, BLUE, 2.4), s.t(135, 102, 'robot arm'), s.t(135, 124, '3 kg', GREY, 14), arrow(s, 90, 48, 200, 48, RED, 3.4), s.t(76, 53, 'v', RED, 17)
    spring(s, 225, 420, 105, ORANGE), s.t(322, 78, 'flesh: k = 75,000 N/m', ORANGE, 15)
    s.rect(425, 75, 120, 60, WOOD, INK, 2.4), s.t(485, 102, 'hand'), s.t(485, 124, '0.6 kg', GREY, 14), s.t(320, 185, 'together: μ = 0.5 kg', INK, 16)
    s.save('hri-knock.svg', OUT)

    s = Pic(700, 250, 'Blending two commands')
    box(s, 20, 30, 130, 54, 'person', 'joystick', '#dcfce7', GREEN), box(s, 20, 160, 130, 54, 'robot', 'scanner', SKY, BLUE), box(s, 230, 30, 90, 54, 'α'), box(s, 230, 160, 90, 54, '1 − α')
    arrow(s, 150, 57, 227, 57, GREEN, 2.4), arrow(s, 150, 187, 227, 187, BLUE, 2.4), s.t(188, 48, 'uₕ', GREEN, 15), s.t(188, 178, 'uᵣ', BLUE, 15)
    summer(s, 420, 122, ''), s.line(320, 57, 420, 57, INK, 2.2), arrow(s, 420, 57, 420, 104, INK, 2.2), s.line(320, 187, 420, 187, INK, 2.2), arrow(s, 420, 187, 420, 140, INK, 2.2)
    arrow(s, 435, 122, 527, 122, INK, 2.2), s.t(480, 113, 'u', INK, 16), box(s, 530, 92, 150, 60, 'wheelchair', '', '#fef3c7', ORANGE)
    s.t(275, 127, 'distance sets α', GREY, 13.5), arrow(s, 275, 112, 275, 87, GREY, 1.6), arrow(s, 275, 134, 275, 157, GREY, 1.6)
    s.save('hri-blend.svg', OUT)

    s = Pic(520, 350, 'Two good paths and a bad average')
    s.rect(225, 90, 70, 70, '#94a3b8', INK, 2.4), s.t(260, 130, 'pillar', INK, 14)
    s.path('M 240 290 C 180 240 150 170 175 60', GREEN, 3.4), arrow(s, 172, 75, 176, 48, GREEN, 3.4), s.path('M 280 290 C 340 240 370 170 345 60', BLUE, 3.4), arrow(s, 348, 75, 344, 48, BLUE, 3.4)
    arrow(s, 260, 290, 260, 166, RED, 3.4), s.rect(235, 292, 50, 40, '#fef3c7', ORANGE, 2.4), s.t(145, 150, 'she: +30°', GREEN, 15, 'end'), s.t(375, 150, 'robot: −30°', BLUE, 15, 'start'), s.t(268, 210, '0°', RED, 16, 'start')
    s.t(296, 318, 'chair', GREY, 14, 'start')
    s.save('hri-pillar.svg', OUT)

    s = Pic(700, 270, 'A virtual wall')
    s.rect(150, 40, 130, 190, '#fee2e2', RED, 1.8), s.line(150, 40, 150, 230, RED, 3), s.t(225, 215, 'virtual', RED, 14), s.t(100, 70, 'free air', GREY, 14)
    s.line(60, 60 + 115, 195, 120, INK, 7), s.circle(195, 120, 6, BLUE), s.dim(150, 150, 195, 150, 'x', 15), arrow(s, 195, 96, 118, 96, RED, 3.4), s.t(108, 101, 'F', RED, 17, 'end')
    P = axes(s, 400, 220, 260, 160, (-2, 4), (0, 6.5), [-2, 0, 2, 4], [0, 3, 6], 'depth of the tip (mm)', 'force (N)')
    s.line(*P(-2, 0), *P(0, 0), RED, 3.4), s.line(*P(0, 0), *P(4, 6), RED, 3.4), s.circle(*P(2, 3), 6, BLUE), s.t(P(2, 3)[0] + 12, P(2, 3)[1] + 18, '2 mm, 3 N', BLUE, 14, 'start')
    s.save('hri-wall.svg', OUT)

    s = Pic(480, 330, 'The angle of an elbow from three dots')
    P = axes(s, 60, 280, 380, 240, (0, 76), (100, 148), [0, 20, 40, 60], [100, 110, 120, 130, 140], 'cm', 'height (cm)')
    S, E, W = P(20, 140), P(20, 110), P(44, 128)
    arrow(s, *E, *S, GREEN, 4), arrow(s, *E, *W, BLUE, 4)
    for q, lab, dx, dy, side in ((S, 'shoulder (20, 140)', 14, 5, 'start'), (E, 'elbow (20, 110)', 14, 20, 'start'), (W, 'wrist (44, 128)', 12, 20, 'start')):
        s.circle(*q, 8, RED), s.t(q[0] + dx, q[1] + dy, lab, INK, 14, side)
    s.arc(*E, 40, 36.9, 90, ORANGE, 2.6), s.t(E[0] + 26, E[1] - 52, '53.1°', ORANGE, 16, 'start'), s.t(E[0] - 12, (E[1] + S[1]) / 2, 'a', GREEN, 17, 'end'), s.t((E[0] + W[0]) / 2 + 12, (E[1] + W[1]) / 2 + 18, 'b', BLUE, 17, 'start')
    s.save('hri-elbow.svg', OUT)


if __name__ == '__main__':
    check()
    pictures()
    print('all numbers agree; pictures drawn')
