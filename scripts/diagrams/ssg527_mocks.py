"""Check the three SSG 527 mock exams (Control of Robots and Human Arms), then draw their pictures.

    python3 scripts/diagrams/ssg527_mocks.py

Run from the vault root. Papers: old-unilag-systems-engineering/500l/ssg-527-mock-exam-1.md to -3.md. The least squares come
from arm_calibration.py and the steering from human_operator.py. Output: robotics/images/ssg527-*.svg.
"""
import math

from arm_calibration import arm, hand, lengths, slope
from calculus_117 import arrow
from human_operator import drive, fitts, margin, spring
from mock_kit import BLUE, GREEN, GREY, INK, ORANGE, RED, SAND, SKY, WOOD, Paper, Pic, axes, curve, drawn
from robust_norms import box

OUT = 'robotics/images'
near = lambda a, b, tol=1e-9: abs(a - b) <= tol  # noqa: E731
G = 9.81


def check():
    m1, m2, m3 = P = [Paper(f'old-unilag-systems-engineering/500l/ssg-527-mock-exam-{n}.md') for n in (1, 2, 3)]
    # mock 1
    r = (797, 798, 796, 797, 797)
    assert sum(r) / 5 == 797 and max(abs(v - 797) for v in r) == 1
    m1.has('1a', '797mm', '-3mm', '1mm')
    x, y = hand(348, 252, 90, -90)
    assert near(x, 252) and near(y, 348)
    m1.has('1b', '252', '348', '−2 mm', '+2 mm')
    assert near(margin(2.5, .2), 61.3, .06) and near(margin(2.5, .5), 18.4, .06) and near(45 / (2.5 * 57.3), .314, 5e-4)
    assert max(drive(2.5, .5)) > 1.5                                     # it does swing past
    m1.has('2a', '61.3', '18.4'), m1.has('2b', '143.25', '0.314', '0.114')
    assert near(.3 * 100 * .8, 24) and 3000 / 100 == 30 and near((.0003 + 2 / 1e4) * 5 * 100, .25)
    m1.has('3a', '24', '30'), m1.has('3b', '0.0005', '0.25')
    t = 4 * G * .25 + 2 * G * .5
    assert near(t, 19.62) and near(t / 200, .0981) and near(t / 200 * 57.3, 5.6, .05)
    m1.has('4a', '9.81', '19.62'), m1.has('4b', '0.0981', '5.6'), m1.has('4c', '100', '20')
    b = (7 - 5) / (4 - 2)
    assert (b, 5 - 2 * b, (11 - 5) / 3) == (1, 3, 2)
    m1.has('5a', '1', '3'), m1.has('5b', '2'), m1.has('6a', f'{20000 * .004:g} ', f'{500 * .004:g} ')
    # mock 2
    m2.has('1a', '1.8', '0.8', '2.6')
    assert near(900 * .002, 1.8) and near(400 * .002, .8)
    assert near(fitts(.2, .1, 240, 30), .6) and near(fitts(.2, .1, 240, 60), .5)
    m2.has('2a', '0.6', '0.5', '0.1')
    assert math.sqrt(200 / 2) == 10 and 16 / (2 * math.sqrt(400)) == .4
    m2.has('2b', '10', '0.4'), m2.has('2c', '3', '0.1')
    assert 60 / 12 == 5 and near(1 - math.exp(-1), .63, .003) and 10 ** 2 - 4 * 50 * .5 == 0
    m2.has('3a', '5', '0.1'), m2.has('3b', '0.5')
    d = slope((.2, .4, .6), (1.1, 1.9, 3.1))
    assert near(d, 5.07, .005) and near(d * .0573, .29, .005)
    m2.has('4a', '2.84', '0.56', '5.07', '0.29'), m2.has('4b', '59.71')
    assert near(2 * (1 + 20 * .1 + 100 * .05) + 10, 26) and near(3 * G * .6, 17.66, .005) and near(3 * G * .6 / 200, .088, 5e-4)
    m2.has('5b', '26'), m2.has('5c', '17.66', '0.088')
    assert 40 + 2 * 60 + 20 + 200 == 380 and near(margin(2, .38), 46.5, .06) and near(12 * .88, 10.6, .05)
    m2.has('6a', '380', '46.5'), m2.has('6c', '10.6')
    # mock 3
    p = slope((1, .5), (12.2, 5.8))
    assert near(p, 12.08) and near(p / (4 * G), .308, 5e-4)
    m3.has('1a', '15.1', '1.25', '12.08'), m3.has('1b', '0.308')
    assert near((1.5 * 4 + 30) / (.5 * .9), 80) and 4000 / 80 * 6 == 300
    m3.has('2a', '36', '80'), m3.has('2b', '300')
    assert near(.4 * 6, 2.4) and near(.8 * 3, 2.4)
    m3.has('3b', '0.4', '0.8')
    a, b = lengths(500, 400, [(0, 0, 901.0, 0), (0, 90, 501.8, 399.5)])
    assert near(a, 501.7) and near(b, 399.4) and near(a + b, 901.1)
    m3.has('4a', '1.7', '-0.6'), m3.has('4b', '501.7', '399.4', '901.1', '0.1 mm')
    assert 15 / 1500 == .01 and math.sqrt(1500 / 15) == 10 and 2 * math.sqrt(1500 * 15) == 300
    m3.has('5a', '0.01', '10 mm'), m3.has('5b', '10', '300')
    assert near(60 / 34.38, 1.75, .005) and near(margin(1.745, .6), 30, .05)
    m3.has('6b', '1.75')
    for w, d, m in ((2.6, .2, 60), (3, .5, 5), (3, .55, -5)):
        assert near(margin(w, d), m, 1)
    return P


def pictures():
    s = Pic(560, 330, 'The pose with the shoulder at 90 and the elbow at minus 90 degrees')
    arrow(s, 90, 290, 480, 290, GREY, 1.6), arrow(s, 90, 290, 90, 24, GREY, 1.6), s.t(492, 295, 'x', GREY), s.t(90, 18, 'y', GREY)
    e, h = arm(s, 90, 290, .62, 348, 252, 90, -90)
    s.dim(e[0], e[1] - 22, h[0], e[1] - 22, '252 mm', -10), s.dim(60, e[1], 60, 290, ''), s.t(52, (e[1] + 290) / 2, '348', GREY, 13, 'end'), s.t(h[0] + 14, h[1] + 5, 'hand (252, 348)', RED, 15, 'start')
    s.save('ssg527-m1-pose.svg', OUT)

    s = Pic(600, 245, 'The two weights on a level arm')
    s.wall(80, 30, 150), s.line(80, 90, 480, 90, BLUE, 10), s.ball(80, 90, 11, fill='#ffffff'), s.rect(440, 62, 80, 22, WOOD, INK, 2)
    arrow(s, 280, 96, 280, 158, RED, 3), arrow(s, 480, 96, 480, 158, RED, 3), s.t(292, 150, '4 kg', RED, 15, 'start'), s.t(492, 150, '2 kg tray', RED, 15, 'start')
    s.dim(80, 180, 280, 180, '0.25 m', 14), s.dim(80, 212, 480, 212, '0.5 m', 12)
    s.save('ssg527-m1-tray.svg', OUT)

    s = Pic(560, 310, 'Friction torque against speed')
    P = axes(s, 60, 250, 470, 200, (0, 5), (0, 8), range(6), range(0, 9, 2), 'steady speed (rad/s)', 'torque (N·m)')
    s.line(*P(0, 3), *P(5, 8), GREEN, 3)
    for w, t in ((2, 5), (4, 7)):
        s.circle(*P(w, t), 6, RED), s.t(P(w, t)[0] + 12, P(w, t)[1] + 18, f'({w}, {t})', RED, 14, 'start')
    s.t(P(0, 3)[0] + 14, P(0, 3)[1] + 20, '3: friction even when very slow', GREEN, 14, 'start')
    s.save('ssg527-m1-friction.svg', OUT)

    s = Pic(560, 300, 'A sponge on a window, from the side')
    s.rect(330, 30, 16, 240, SKY, INK, 2), s.t(360, 50, 'glass', GREY, 14, 'start'), s.rect(290, 120, 40, 60, WOOD, INK, 2), s.t(240, 185, 'sponge', GREY, 13)
    s.line(60, 230, 160, 150, BLUE, 9), s.line(160, 150, 290, 150, BLUE, 9), s.ball(160, 150, 9, fill='#ffffff'), s.ball(60, 230, 9, fill='#ffffff')
    arrow(s, 360, 150, 440, 150, RED, 3.4), s.t(450, 155, 'force', RED, 16, 'start')
    arrow(s, 310, 112, 310, 40, GREEN, 3.4), s.t(298, 64, 'position', GREEN, 16, 'end'), arrow(s, 310, 216, 310, 268, GREEN, 3.4)
    s.t(298, 262, '(and in and out of the page)', GREEN, 13, 'end')
    s.save('ssg527-m1-window.svg', OUT)

    s = Pic(560, 310, 'The speed of the motor after 12 volts')
    P = axes(s, 60, 250, 470, 200, (0, .5), (0, 70), [0, .1, .2, .3, .4, .5], [0, 20, 40, 60], 'time (s)', 'speed (rad/s)', fx=lambda v: f'{v:g}')
    s.line(*P(0, 60), *P(.5, 60), GREY, 1.6, '6 4'), curve(s, P, lambda t: 60 * (1 - math.exp(-t / .1)), 0, .5, BLUE, 3)
    s.line(*P(.1, 0), *P(.1, 37.9), RED, 1.6, '5 4'), s.circle(*P(.1, 37.9), 6, RED), s.t(P(.1, 37.9)[0] + 12, P(.1, 37.9)[1] + 14, '63% at 0.1 s', RED, 15, 'start')
    s.save('ssg527-m2-step.svg', OUT)

    s = Pic(560, 310, 'Error in height against reach')
    P = axes(s, 60, 250, 470, 200, (0, .7), (0, 4), [0, .1, .2, .3, .4, .5, .6, .7], range(5), 'reach (m)', 'error (mm)', fx=lambda v: f'{v:g}')
    k = 2.84 / .56
    s.line(*P(0, 0), *P(.7, .7 * k), GREEN, 3), s.t(*P(.36, 2.7), '5.07 mm for each metre', GREEN, 15, 'end')
    for a, e in ((.2, 1.1), (.4, 1.9), (.6, 3.1)):
        s.circle(*P(a, e), 6, RED), s.t(P(a, e)[0] + 12, P(a, e)[1] + 17, e, RED, 14, 'start')
    s.save('ssg527-m2-fit.svg', OUT)

    s = Pic(800, 200, 'A leader and a follower')
    names = (('operator', '#fef3c7', ORANGE), ('leader', SKY, BLUE), ('network', '#ffffff', GREY), ('follower', SKY, BLUE), ('environment', '#dcfce7', GREEN))
    for i, (n, f, c) in enumerate(names):
        box(s, 12 + 162 * i, 70, 116, 60, n, '', f, c)
        if i:
            arrow(s, 162 * i - 32, 86, 162 * i + 9, 86, GREEN, 2.6), arrow(s, 162 * i + 10, 114, 162 * i - 31, 114, RED, 2.6)
    s.t(400, 44, 'motion goes out', GREEN, 16), s.t(400, 166, 'force and pictures come back', RED, 16)
    s.save('ssg527-m2-leader.svg', OUT)

    s = Pic(560, 260, 'The target is below the surface')
    s.rect(60, 150, 440, 80, SAND, INK, 2), s.t(110, 215, 'table', GREY, 14)
    s.rect(230, 110, 100, 40, WOOD, INK, 2), s.t(280, 136, 'pad', size=15), arrow(s, 280, 40, 280, 106, RED, 3.4), s.t(294, 66, '15 N', RED, 16, 'start')
    s.line(210, 200, 350, 200, GREEN, 2.4, '6 4'), s.t(360, 205, 'target', GREEN, 15, 'start'), s.dim(196, 150, 196, 200, ''), s.t(186, 180, '10 mm', GREY, 13, 'end')
    s.path('M 280 150 L 280 156 L 270 160 L 290 168 L 270 176 L 290 184 L 280 190 L 280 200', BLUE, 2.4)
    s.save('ssg527-m3-pad.svg', OUT)

    s = Pic(660, 350, 'Three margins')
    P = axes(s, 50, 290, 580, 235, (0, 6), (-.6, 2.8), range(7), [0, 1, 2], 'time (s)', 'place of the robot')
    s.line(*P(0, 1), *P(8, 1), GREY, 1.6, '6 4')
    for i, (w, d, c, lab) in enumerate(((3, .55, RED, '−5°'), (3, .5, BLUE, '5°'), (2.6, .2, GREEN, '60°'))):
        s.path('M ' + ' L '.join('%.1f %.1f' % P(.01 * j, y) for j, y in enumerate(drive(w, d)[:601]) if j % 2 == 0), c, 3)
        s.line(180 + 130 * i, 22, 206 + 130 * i, 22, c, 4), s.t(214 + 130 * i, 27, lab, c, 15, 'start')
    s.save('ssg527-m3-margins.svg', OUT)


if __name__ == '__main__':
    P = check()
    pictures()
    drawn(P)
