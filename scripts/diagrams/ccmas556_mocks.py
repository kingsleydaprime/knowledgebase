"""Check the three LAG-SSG 556 mock exams (Control of Robots and Human Arms, CCMAS), then draw their pictures.

    python3 scripts/diagrams/ccmas556_mocks.py

Run from the vault root. Papers: unilag-ccmas-systems-engineering/500l/lag-ssg-556-mock-exam-1.md to -3.md. The sums come from
human_arm.py, robot_vision.py, human_robot.py, human_operator.py and arm_calibration.py. Output: robotics/images/c556-*.svg.
"""
import math
import random

from arm_calibration import slope
from calculus_117 import arrow
from human_arm import belly, bone, muscle
from human_operator import fitts, margin
from human_robot import apart, blend, joint, knock, reduced, wall_limit
from mock_kit import BLUE, GREEN, GREY, INK, ORANGE, RED, SKY, WOOD, Paper, Pic, axes, drawn
from robot_vision import MANGO, middle, servo, stereo, world
from robust_norms import box

OUT = 'robotics/images'
near = lambda a, b, tol=1e-9: abs(a - b) <= tol  # noqa: E731
G = 9.81
CAP = [(2, 1), (3, 1), (2, 2), (3, 2), (4, 2), (3, 3), (4, 3), (5, 3)]


def polar(m, state, F, tau, dt=1e-5, n=2000):
    """Newton's second law in x and y for the turning and sliding arm: gives r'' and theta'' to compare with Lagrange."""
    r, th, vr, w = state
    fx, fy = F * math.cos(th) - tau / r * math.sin(th), F * math.sin(th) + tau / r * math.cos(th)
    ax, ay = fx / m, fy / m
    return ax * math.cos(th) + ay * math.sin(th) + r * w * w, (-ax * math.sin(th) + ay * math.cos(th) - 2 * vr * w) / r


def check():
    m1, m2, m3 = P = [Paper(f'unilag-ccmas-systems-engineering/500l/lag-ssg-556-mock-exam-{n}.md') for n in (1, 2, 3)]
    # mock 1
    f = muscle([(16, .15), (80, .32)], .04)
    assert near(f, 700) and near(f - 96, 604)
    m1.has('1a', '700', '604')
    assert near(world(820, .4, 900, 640), .08) and near(stereo(512, 498, 700, .12), 6) and near(stereo(13, 0, 700, .12), 6.46, .005)
    m1.has('2a', '0.08', '8 cm'), m1.has('2b', '14', '6m', '6.46')
    assert near(apart(1.6, .2, .25, .6, .09, .15), 1.08) and near(blend(.7, 15, 35), 21)
    m1.has('3a', '1.08', '0.72'), m1.has('3b', '21')
    assert near(2 * .5 ** 2 * 4 + 2 * G * .5 * .5, 6.9, .01)
    m1.has('4b', '6.9')
    assert .5 * 60 * .5 == 15 and 60 / 120 + (90 - 30) / 60 + 60 / 120 == 2
    m1.has('5a', '0.5 s', '15°', '60°', '1 s', '2 s')
    c = (3 * .1 + 2 * .4 + 1 * .7) / 6
    assert near(c, .3) and near(3 * .01 + 2 * .16 + .49, .84) and near(6 * G * c, 17.7, .05) and near(17.7 / 75, .236) and near(.236 / .06, 3.93, .005)
    m1.has('6a', '0.3', '0.84'), m1.has('6b', '0.236', '3.93')
    # mock 2
    assert near(slope((1, .8, .6), (2.1, 1.5, 1.3)), 2.04) and near((20.1 - 14.2) / (G * .4), 1.5, .005)
    m2.has('1a', '4.08', '2.04', '322.04'), m2.has('1c', '1.5')
    assert middle(CAP) == (3.25, 2.125) and near(1.5 * .8 / 600 * -150, -.3)
    path = servo(1.5, 0, .8, 2, 600, .8, .2, -150.)
    assert near(path[1], -105) and near(path[2], -73.5)
    m2.has('2a', '3.25', '2.125'), m2.has('2b', '-0.3', '-73.5')
    mu = reduced(2, 4)
    assert near(knock(.5, 4e4, mu), 115, .5) and near(wall_limit(.8, 1 / 500), 800) and near(2 * .8 / 2000, .0008) and near(1 / .0008, 1250)
    m2.has('3a', '1.333', '115'), m2.has('3b', '800', '0.0008', '1,250'.replace(',', ''))
    w = (30 * 36 * .04 - 14 * .16) / .33
    assert near(w, 124, .2) and near(124 / G, 12.6, .05) and near(1.258 * 1.5, 1.89, .005)
    m2.has('4a', '1080', '124', '12.6'), m2.has('4b', '1.89')
    assert 30 / 15 == 2 and 30 / .5 == 60 and max(80 / 40, 30 / 60, 45 / 30) == 2
    m2.has('5a', '2°', '60'), m2.has('6a', '2 s', '15', '22.5')
    # mock 3
    m, r, vr, w, ar, al = 2, .5, .4, 3, .7, 1.1                                  # any state: Lagrange must agree with Newton
    got = polar(m, (r, .6, vr, w), m * ar - m * r * w * w, m * r * r * al + 2 * m * r * vr * w)
    assert near(got[0], ar, 1e-9) and near(got[1], al, 1e-9)
    assert near(2 * 2 * .5 * .4 * 3, 2.4)
    m3.has('1b', '2.4')
    tau = 50 / (2.2 * 57.3)
    assert near(tau, .397, 5e-4) and near(margin(2.2, tau), 40) and near(tau - .22, .177, 5e-4) and near(fitts(.1, .12, 400, 25), .7)
    m3.has('2a', '126.06', '0.397', '0.177'), m3.has('2b', '32', '25')
    assert near(.11 * .342, .0376, 5e-5) and near(math.sin(math.radians(20)), .342, 5e-5) and near(muscle([(32, .28), (15, .55)], .0376), 458, .5)
    m3.has('3a', '0.0376', '458')
    assert near(joint((10, 150), (10, 125), (30, 110)), 126.9, .05) and near(.48 / .64, .75) and near(.4 * .75, .3) and near(.24 * .75, .18)
    m3.has('4a', '25', '-375', '126.9', '53.1'), m3.has('4b', '0.75', '(0.30, 0.18)')
    assert near(100 * 1.2 / .15, 800) and near(800 * .15 / 250, .48) and near(world(420, .6), .075) and near(world(420, .5), .0625)
    m3.has('5a', '800', '0.48'), m3.has('5b', '0.075', '0.0625', '1.25')
    for K, x, F in ((1000, .02, 20), (16000, .005, 80)):
        assert near(.4 * math.sqrt(2.5 / K), x) and near(knock(.4, K, 2.5), F)
    assert near(18 / 60, .3)
    m3.has('6a', '0.3'), m3.has('6b', '0.02', '20', '0.005', '80')
    return P


def pictures():
    s = Pic(660, 230, 'The forearm that presses on a lid')
    x, y = 160, 110
    s.rect(x - 34, y - 13, 440, 26, '#fef3c7', INK, 2), s.ball(x, y, 9, fill='#ffffff')
    arrow(s, x - 26, y - 14, x - 26, y - 80, RED, 5), s.t(x - 38, 44, 'triceps', RED, 16, 'end'), arrow(s, x, y - 90, x, y - 13, BLUE, 4), s.t(x + 12, 40, 'humerus, at the elbow', BLUE, 15, 'start')
    arrow(s, x + 180, y + 13, x + 180, y + 60, INK, 3), s.t(x + 192, y + 50, 'weight of the forearm', INK, 15, 'start')
    arrow(s, x + 385, y + 88, x + 385, y + 15, GREEN, 4), s.t(x + 373, y + 92, 'lid pushes back', GREEN, 15, 'end')
    s.save('c556-m1-lid.svg', OUT)

    s = Pic(520, 300, 'One link with a mass at its end')
    x, y, a, n = 120, 230, 38, 260
    ex, ey = x + n * math.cos(math.radians(a)), y - n * math.sin(math.radians(a))
    s.line(x, y, 460, y, GREY, 1.6, '6 4'), s.line(x, y, ex, ey, BLUE, 8), s.ball(x, y, 10, fill='#ffffff'), s.ball(ex, ey, 18, 'm')
    s.arc(x, y, 70, 0, a, ORANGE, 2.4), s.t(x + 84, y - 22, 'θ', ORANGE, 18, 'start'), s.t((x + ex) / 2 - 14, (y + ey) / 2 - 12, 'l', BLUE, 18, 'end')
    s.dim(ex, y, ex, ey + 22, ''), s.t(ex + 14, (y + ey) / 2 + 14, 'l sin θ', GREY, 16, 'start'), s.arc(x, y, 34, 100, 200, RED, 3, head=True), s.t(x - 46, y - 24, 'τ', RED, 19)
    s.save('c556-m1-link.svg', OUT)

    s = Pic(560, 300, 'Speed of a joint against time')
    P = axes(s, 60, 240, 460, 180, (0, 2.2), (0, 70), [0, .5, 1, 1.5, 2], [0, 20, 40, 60], 'time (s)', 'speed (degrees a second)', fx=lambda v: f'{v:g}')
    s.poly([P(0, 0), P(.5, 60), P(1.5, 60), P(2, 0)], SKY, BLUE, 3, .8), s.t(*P(1, 28), 'area = 90°', INK, 16)
    s.save('c556-m1-speed.svg', OUT)

    s = Pic(440, 300, 'Lit pixels')
    x0, y0, c = 80, 50, 40
    for u in range(8):
        s.t(x0 + (u + .5) * c, y0 - 10, u, GREY, 13)
        for v in range(5):
            if u == 0:
                s.t(x0 - 14, y0 + (v + .5) * c + 5, v, GREY, 13)
            s.rect(x0 + u * c, y0 + v * c, c, c, MANGO if (u, v) in CAP or (u, v) == (7, 0) else '#ffffff', '#94a3b8', 1)
    s.t(x0 + 4 * c, 22, 'column u', INK, 15), s.t(36, y0 + 5 * c + 26, 'row v', INK, 15, 'start')
    s.save('c556-m2-blob.svg', OUT)

    s = Pic(760, 280, 'Three loops inside each other')
    names = (('position', '100 to 1,000 a second', '#dcfce7', GREEN), ('speed', '1,000 to 5,000', SKY, BLUE), ('current', '10,000 or more', '#fee2e2', RED), ('motor', '', '#fef3c7', ORANGE))
    for i, (n, sub, f, c) in enumerate(names):
        x = 40 + 185 * i
        box(s, x, 40, 130, 54, n, '', f, c), s.t(x + 65, 28, sub, GREY, 12)
        arrow(s, x - (40 if i == 0 else 55), 67, x - 3, 67, INK, 2.2)
    arrow(s, 725, 67, 757, 67, INK, 2.2)
    for i, (lab, y, c) in enumerate((('angle', 230, GREEN), ('speed', 185, BLUE), ('current', 140, RED))):
        x1, x2 = 700 - 38 * (2 - i), 105 + 185 * i
        s.line(x1, 94, x1, y, c, 2.2), s.line(x1, y, x2, y, c, 2.2), arrow(s, x2, y, x2, 97, c, 2.2), s.t((x1 + x2) / 2, y - 8, lab, c, 14)
    s.save('c556-m2-cascade.svg', OUT)

    s, rnd = Pic(560, 340, 'A tree finds the gap'), random.Random(8)
    s.rect(20, 20, 520, 300, '#f8fafc', INK, 2), s.rect(260, 110, 30, 210, '#94a3b8', INK, 1.6)
    free = lambda p: 26 < p[0] < 534 and 26 < p[1] < 314 and not (254 < p[0] < 296 and p[1] > 104)  # noqa: E731
    start, goal = (80, 270), (470, 270)
    T, par = [start], {0: None}
    while True:
        q = goal if rnd.random() < .08 else (rnd.uniform(20, 540), rnd.uniform(20, 320))
        i = min(range(len(T)), key=lambda j: math.dist(T[j], q))
        d = math.dist(T[i], q) or 1
        new = (T[i][0] + 24 * (q[0] - T[i][0]) / d, T[i][1] + 24 * (q[1] - T[i][1]) / d)
        if all(free((T[i][0] + (new[0] - T[i][0]) * k / 8, T[i][1] + (new[1] - T[i][1]) * k / 8)) for k in range(9)):
            T.append(new)
            par[len(T) - 1] = i
            s.line(*T[i], *new, BLUE, 1.6)
            if math.dist(new, goal) < 24:
                break
    k, last = len(T) - 1, goal
    while k is not None:
        s.line(*last, *T[k], RED, 4)
        last, k = T[k], par[k]
    s.ball(*start, 9, fill='#86efac'), s.ball(*goal, 9, fill='#fca5a5'), s.t(start[0], 302, 'start', INK, 15), s.t(goal[0], 302, 'goal', INK, 15), s.t(275, 222, 'wall', INK, 13)
    s.save('c556-m2-rrt.svg', OUT)

    s = Pic(520, 330, 'An arm that turns and slides, from above')
    x, y, a, n = 100, 270, 40, 290
    c_, s_ = math.cos(math.radians(a)), math.sin(math.radians(a))
    at = lambda d, up=0: (x + d * c_ - up * s_, y - d * s_ - up * c_)  # noqa: E731
    s.line(x, y, 470, y, GREY, 1.6, '6 4'), s.line(*at(0), *at(170), BLUE, 16), s.line(*at(150), *at(n), '#93c5fd', 8), s.ball(x, y, 12, fill='#ffffff'), s.ball(*at(n), 17, 'm')
    s.arc(x, y, 80, 0, a, ORANGE, 2.4), s.t(x + 96, y - 24, 'θ', ORANGE, 18, 'start'), s.dim(*at(0, 34), *at(n, 34), 'r', -14), arrow(s, *at(n + 20), *at(n + 70), GREEN, 3.4), s.t(*at(n + 84), 'F', GREEN, 18)
    s.arc(x, y, 36, 110, 200, RED, 3, head=True), s.t(x - 48, y - 26, 'τ', RED, 19)
    s.save('c556-m3-polar.svg', OUT)

    s = Pic(500, 320, 'Both muscles of the elbow pull')
    sh, el, hand = (200, 40), (200, 220), (390, 220)
    belly(s, 216, 52, 252, 212, 34), belly(s, 184, 52, 172, 222, 30), bone(s, *sh, *el, 14), bone(s, 168, 220, *hand, 11), s.ball(200, 220, 9, fill='#ffffff')
    arrow(s, 262, 180, 244, 90, RED, 3.2), arrow(s, 140, 190, 150, 90, RED, 3.2)
    s.t(276, 130, 'biceps', RED, 16, 'start'), s.t(130, 130, 'triceps', RED, 16, 'end'), s.t(250, 280, 'the elbow stays still, but stiffer', INK, 16), s.t(200, 22, 'shoulder', GREY, 14)
    s.save('c556-m3-pair.svg', OUT)


if __name__ == '__main__':
    P = check()
    pictures()
    drawn(P)
