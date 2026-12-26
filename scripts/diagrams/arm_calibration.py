"""Kinematic calibration of a flat two-link arm by least squares, without numpy.

    python3 scripts/diagrams/arm_calibration.py

checks robotics/10 (kinematic calibration), then draws its pictures: robotics/images/kc-*.svg. Run from the vault root.
"""
import math
import os
import random
import re

from calculus_117 import arrow
from mock_kit import BLUE, GREEN, GREY, INK, ORANGE, RED, SAND, SKY, Pic, axes

OUT = 'robotics/images'
LESSON = 'robotics/10-kinematic-calibration.md'
near = lambda a, b, tol=1e-9: abs(a - b) <= tol  # noqa: E731
cos, sin = lambda a: math.cos(math.radians(a)), lambda a: math.sin(math.radians(a))


def hand(l1, l2, t1, t2):
    return l1 * cos(t1) + l2 * cos(t1 + t2), l1 * sin(t1) + l2 * sin(t1 + t2)


def slope(a, e):
    """Least squares for one correction: e = a * delta."""
    return sum(x * y for x, y in zip(a, e)) / sum(x * x for x in a)


def lengths(l1, l2, poses):
    """Both lengths from [(shoulder, elbow, x, y)] by least squares: the lesson's program."""
    rows = []
    for t1, t2, x, y in poses:
        X, Y = hand(l1, l2, t1, t2)
        rows += [(cos(t1), cos(t1 + t2), x - X), (sin(t1), sin(t1 + t2), y - Y)]
    p, q, r = (sum(f(a, b) for a, b, _ in rows) for f in (lambda a, b: a * a, lambda a, b: a * b, lambda a, b: b * b))
    u, v = sum(a * e for a, _, e in rows), sum(b * e for _, b, e in rows)
    d = p * r - q * q
    return l1 + (r * u - q * v) / d, l2 + (p * v - q * u) / d


def check():
    t = open(LESSON, encoding='utf-8').read()
    assert sum((503, 504, 503, 502, 503)) / 5 == 503 and sum((252, 253, 251, 252)) / 4 == 252
    x, y = 404 * cos(2), 404 * sin(2)
    assert near(x, 403.75, .005) and near(y, 14.10, .005) and near(403.75 ** 2, 163014, .5) and near(14.1 ** 2, 199, .5)
    assert near(math.hypot(403.75, 14.1), 404, .05) and near(math.degrees(math.atan2(14.1, 403.75)), 2, .005) and near(14.1 / 403.75, .0349, 5e-5)
    d = slope((.3, .4, .5), (3.2, 3.9, 5.1))
    assert near(d, 5.07 / .5) and near(d, 10.1, .05) and near(math.degrees(d / 1000), .58, .005)
    assert near(slope((1, 2), (4.4, 7.8)), 4)
    a, b = lengths(400, 300, [(0, 0, 703.2, 0), (0, 90, 400.9, 302.0)])
    assert near(a, 401) and near(b, 302.1), (a, b)
    assert all(abs(abs(e) - .1) < 1e-9 for e in (703.2 - a - b, 400.9 - a, 302 - b))
    P, Q, M = hand(400, 300, 0, 60), hand(a, b, 0, 60), (552.1, 261.5)
    assert near(P[0], 550) and near(P[1], 259.8, .05) and near(Q[0], 552.05) and near(Q[1], 261.6, .05)
    assert near(math.dist(P, M), 2.7, .05) and near(math.dist(Q, M), .1, .05)
    assert 'l1 = %.1f mm, l2 = %.1f mm' % (a, b) in t
    used, made = set(re.findall(r'images/(kc-[\w-]+\.svg)', t)), set(re.findall(r"'(kc-[\w-]+\.svg)'", open(__file__, encoding='utf-8').read()))
    assert used == made, used ^ made


# ------------------------------------------------------------------ drawings
def arm(s, x, y, k, l1, l2, t1, t2, color=BLUE, w=9, dash=None, joints=True):
    """A two-link arm with its shoulder at (x, y). Gives back the elbow and the hand on the page."""
    e = (x + k * l1 * cos(t1), y - k * l1 * sin(t1))
    hx, hy = hand(l1, l2, t1, t2)
    h = (x + k * hx, y - k * hy)
    s.line(x, y, *e, color, w, dash), s.line(*e, *h, color, w, dash)
    if joints:
        for p in ((x, y), e):
            s.ball(*p, 9, fill='#ffffff')
        s.circle(*h, 7, RED)
    return e, h


def pictures():
    os.makedirs(OUT, exist_ok=True)
    s, r = Pic(690, 260, 'Repeatable, accurate, or both'), random.Random(4)
    for i, (dx, dy, sp, lab, c) in enumerate(((34, -30, 7, 'repeatable only', ORANGE), (0, 0, 42, 'accurate on average', ORANGE), (0, 0, 7, 'both', GREEN))):
        x, y = 120 + 225 * i, 115
        for q, f in ((90, '#ffffff'), (60, SKY), (30, '#ffffff')):
            s.add(f'<circle cx="{x}" cy="{y}" r="{q}" fill="{f}" stroke="{GREY}" stroke-width="1.5"/>')
        s.line(x - 6, y, x + 6, y, INK, 1.6), s.line(x, y - 6, x, y + 6, INK, 1.6)
        pts = [(r.gauss(0, 1), r.gauss(0, 1)) for _ in range(7)]
        mx, my = (sum(p[j] for p in pts) / 7 for j in (0, 1))
        for a, b in pts:
            s.circle(x + dx + sp * (a - mx), y + dy + sp * (b - my), 5, RED)
        s.t(x, 238, lab, c, 15)
    s.save('kc-targets.svg', OUT)

    s = Pic(620, 330, 'The arm on the drawing and the arm on the table')
    s.ground(50, 160, 290)
    _, a = arm(s, 105, 270, .5, 400, 300, 25, 25, GREY, 5, '9 6', False)
    _, b = arm(s, 105, 270, .5, 400, 345, 31, 25)
    s.circle(*a, 7, GREY), s.line(*a, *b, RED, 2, '4 3')
    s.t(a[0] + 14, a[1] + 14, 'where the drawing says', GREY, 14, 'start'), s.t(b[0] + 14, b[1] - 2, 'where the hand is', RED, 14, 'start')
    s.t(150, 312, 'shoulder: starts above zero', INK, 14, 'start'), s.t(300, 108, 'longer forearm', BLUE, 14, 'end')
    s.save('kc-two-arms.svg', OUT)

    s = Pic(700, 300, 'Two ways to measure the hand')
    s.ground(20, 110, 270), s.ground(380, 680, 270)
    _, h = arm(s, 65, 252, .3, 400, 300, 70, -50)
    s.rect(270, 206, 54, 64, SAND, INK, 2), s.t(297, 243, 'laser', size=13), s.line(281, 206, h[0] + 8, h[1] + 4, RED, 2, '7 4')
    s.t(h[0] + 12, h[1] - 12, 'mirror on the hand', RED, 14, 'start'), s.t(170, 24, 'a laser tracker')
    X, Y, bx, by = 590, 216, 430, 140
    s.rect(560, Y, 60, 54, SAND, INK, 2), s.rect(bx - 9, by, 18, 130, SAND, INK, 2)
    d = math.dist((bx, by), (X, Y)) / .3
    base = math.degrees(math.atan2(by - Y, X - bx))
    el = math.degrees(math.acos((d * d - 400 ** 2 - 300 ** 2) / (2 * 400 * 300)))
    k = math.degrees(math.atan2(300 * sin(el), 400 + 300 * cos(el)))
    arm(s, bx, by, .3, 400, 300, base - k, el, GREEN, 6, '9 6'), arm(s, bx, by, .3, 400, 300, base + k, -el, BLUE)
    s.circle(X, Y, 7, RED), s.t(632, 250, 'one hole', RED, 14, 'start'), s.t(530, 24, 'the same hole, from many poses')
    s.save('kc-measure.svg', OUT)

    s = Pic(560, 330, 'Each length has its own direction')
    arrow(s, 60, 280, 500, 280, GREY, 1.6), arrow(s, 60, 280, 60, 30, GREY, 1.6), s.t(512, 285, 'x', GREY), s.t(60, 22, 'y', GREY)
    e, h = arm(s, 60, 280, .68, 400.9, 302, 0, 90)
    s.dim(60, 306, e[0], 306, '400.9 mm', 14), s.dim(e[0] + 26, e[1], e[0] + 26, h[1], '302.0 mm', 12), s.t(h[0] - 14, h[1] + 4, 'hand', RED, 15, 'end')
    s.save('kc-elbow.svg', OUT)

    s = Pic(560, 320, 'Error against reach')
    P = axes(s, 60, 256, 470, 200, (0, .6), (0, 7), [0, .1, .2, .3, .4, .5, .6], range(0, 8), 'reach (m)', 'error in height (mm)', fx=lambda v: f'{v:g}')
    m = 5.07 / .5
    s.line(*P(0, 0), *P(.6, .6 * m), GREEN, 3)
    for a, e in ((.3, 3.2), (.4, 3.9), (.5, 5.1)):
        s.circle(*P(a, e), 6, RED), s.t(P(a, e)[0] + 12, P(a, e)[1] + 16, e, RED, 14, 'start')
    s.t(*P(.33, 4.9), '10.1 mm for each metre', GREEN, 15, 'end')
    s.save('kc-fit.svg', OUT)

    s = Pic(560, 180, 'The error at a new pose')
    for i, (lab, v, c) in enumerate((('with the drawing', 2.7, GREY), ('calibrated', .1, GREEN))):
        s.rect(180, 30 + 56 * i, 110 * v, 36, c, c, 1, .85), s.t(168, 54 + 56 * i, lab, anchor='end'), s.t(192 + 110 * v, 54 + 56 * i, f'{v:g} mm', c, 15, 'start')
    s.t(330, 162, 'distance between the model and the hand', GREY, 13)
    s.save('kc-before-after.svg', OUT)


if __name__ == '__main__':
    check()
    pictures()
    print('all numbers agree; pictures drawn')
