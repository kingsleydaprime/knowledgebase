"""Check the three LAG-SSG 561 mock exams (Advanced Robotic Systems, CCMAS), then draw their pictures.

    python3 scripts/diagrams/ccmas561_mocks.py

Run from the vault root. Papers: unilag-ccmas-systems-engineering/500l/lag-ssg-561-mock-exam-1.md to -3.md. The sums come from
the lessons' own scripts where they have one. Output: robotics/images/c561-*.svg.
"""
import math
import random

from calculus_117 import arrow
from drones import G, above, mix, there_and_back
from mobile_manipulation import base, hand, limb, park, share, tip, worst
from mock_kit import BLUE, GREEN, GREY, INK, ORANGE, RED, SKY, Paper, Pic, axes, drawn
from robot_learning import slope0
from robot_vision import stereo
from swarm_robots import agree, bot, flock, sweep, takes, useful

OUT = 'robotics/images'


def near(a, b, tol=1e-6):
    assert abs(a - b) <= tol * max(1, abs(b)), (a, b)


def same(a, b, tol=1e-6):
    assert len(a) == len(b), (a, b)
    for x, y in zip(a, b):
        near(x, y, tol)


def wheels(r, L, right, left):
    return r * (right + left) / 2, r * (right - left) / L


def check():
    m1, m2, m3 = P = [Paper(f'unilag-ccmas-systems-engineering/500l/lag-ssg-561-mock-exam-{n}.md') for n in (1, 2, 3)]
    # mock 1
    near(176.58 / (10 * G), 1.8), near(176.58 / (2 * G) - 6, 3), m1.has('1a', '1.8', '9 kg', '3 kg')
    k = 10 / 400 ** 2
    near(k, .0000625), near(math.sqrt(22.5 / k), 600), near(1.5 ** 2, 2.25), m1.has('1b', '0.0000625', '360000', '600')
    same(hand(5.1, 2.3, 90, .7, .1), (5, 3)), m1.has('2a', '5.1 m', '2.3 m')
    near(worst(.01, .8, .025), .03), near(.025 / .01745, 1.43, .002), m1.has('2b', '0.025', '1.43')
    near(40 * 25 / .05 ** 2, 400000), near(40 * 25 / .025 ** 2, 1600000), m1.has('3b', '400000', '1600000')
    near(.2 * 180, 36), m1.has('3c', '36')
    one = agree([20, 28, 40, 32], [(0, 1), (1, 2), (2, 3), (3, 0)], .25)
    same(one, (25, 29, 35, 31)), near(sum(one) / 4, 30), m1.has('4a', '25 °C', '35 °C', '30 °C')
    near(1.01 / .02, 50.5), near(useful(50, .01), 25.5), near(useful(100, .01), 1)
    assert max(range(1, 101), key=lambda n: useful(n, .01)) in (50, 51)
    m1.has('4b', '50.5', '25.5', '0.51')
    same(wheels(.1, .5, 8, 6), (.7, .4)), m1.has('5a', '0.7', '0.4')
    assert 2 * .3 > .5
    m1.has('5b', '0.6', '0.3')
    near(480 * .8 / .6, 640), near(800 / 640, 1.25), m1.has('6a', '384', '0.6', '1.25')
    margin = lambda p, n: 2 * math.sqrt(p * (1 - p) / n)  # noqa: E731
    near(margin(.8, 100), .08), near(margin(.8, 400), .04), m1.has('6b', '0.08', '72', '88', '400')
    # mock 2
    assert 100 * 80 * 36 == 288000 and 36 ** 6 == 2176782336
    m2.has('1a', '288000', '2176782336')
    t = 3600 / 20 + 3600 / 10
    near(t, 540), near(there_and_back(t, 15, 5), 3600), near(400 * t / 3600, 60), near(20 * 5 * .8, 80), near(180 / 540, 1 / 3)
    m2.has('2a', '540', '0.15', '60 Wh', '80 Wh')
    near(2.943 / G, .3), near(math.degrees(math.atan(.3)), 16.7, .001), m2.has('2b', '0.3', '16.7')
    q6 = .4 + (1 - .4) / 6
    q7 = q6 + (0 - q6) / 7
    near(q6, 3 / 6), near(q7, 3 / 7), near(q7, .429, .001), m2.has('3a', '0.5', '0.429')
    R = lambda g, t, s, p: 12 * g - t - p * s  # noqa: E731
    assert R(1, 9, 0, 3) == R(1, 3, 2, 3) == 3 and R(1, 3, 2, 5) < 3 < R(1, 3, 2, 2)
    m2.has('3b', '3', '9')
    near(30 * .25, 7.5), near(10 * .3 + 8 * .9, 10.2), near(30 * .25 + 6 * .45, 10.2), m2.has('4a', '7.5', '10.2', '2.7', '6 kg')
    assert tip(30, .25, 10, .3, .9) < 8
    near(1 - 3 * .1, .7), near(3 * .4 / 600 * 60, .12), m2.has('4b', '3 per second', '0.12', '0.002')
    near(.98 * (10 + 20 * .01) + .02 * 12, 10.236), m2.has('5a', '10.24', '9.996', '0.24')
    v = flock((0, 0), (1, 0), [((4, 0), (0, 1)), ((2, 6), (1, 1)), ((6, 6), (2, 1))], (0, 0), .1, .5, 0)
    same([sum(c) / 3 for c in zip((4, 0), (2, 6), (6, 6))], (4, 4)), same([sum(c) / 3 for c in zip((0, 1), (1, 1), (2, 1))], (1, 1)), same(v, (1.4, .9))
    m2.has('6a', '1.4', '0.9')
    # mock 3
    near(sweep(540000, 10, 6, 5), 1800), near(12.5 * .8, 10)
    assert math.ceil(12.5) == 13
    m3.has('2a', '54000', '10', '12.5', '13')
    near(takes(4, 8), .2), near(takes(8, 8), .5), m3.has('2b', '80', '64', '8')
    near(park(1.3, 2.1, .9), .5), near(park(1.3, .4, .9), 1.2), near(.8 * .5, .4), m3.has('3a', '0.5 m', '1.2 m', '0.4 m')
    same(share(.6, 5, 1), (.1, .5)), near(.6 - .35, .25), m3.has('3b', '0.1', '0.5', '0.25')
    e = -170 - 175
    assert e == -345 and (e + 180) % 360 - 180 == 15
    m3.has('3c', '-345', '15')
    f = mix(24, -.4, .4, 0, .2, 1)      # front, back, left, right
    same(f, (5, 7, 7, 5)), near(sum(f), 24), m3.has('4a', '6 N', '-1 N', '5 N', '7 N', '24')
    near(G / 3.27, 3), m3.has('4b', '3 m'), near(12 * .08, .96), m3.has('4c', '0.96')
    near(700 * .2 / 4, 35), near(700 * .2 / 2, 70), m3.has('5a', '0.2 m', '70 m')
    near(-600 / .5 * .1, -120), near(-120 * .5, -60), m3.has('5b', '-120', '-60')
    pts = [(1, 3), (2, 8), (4, 11)]
    assert sum(x * y for x, y in pts) == 63 and sum(x * x for x, _ in pts) == 21
    near(slope0(pts), 3), m3.has('6a', '63', '21', '3 cm', '9 cm')
    near(3 + .5 * (-1 + .8 * 10 - 3), 5), m3.has('6b', '5')
    return P


def boxes_free(p, boxes, r=0):
    return all(not (x - r < p[0] < x + w + r and y - r < p[1] < y + h + r) for x, y, w, h in boxes)


def pictures():
    Pic.subscripts = True
    s = Pic(560, 400, 'Which rotors turn which way, and how it leans to the left')
    for i, (cx, cy, col, turn) in enumerate(above(s, 280, 205, 125, (['front'], ['back'], ['left'], ['right']))):
        s.arc(cx, cy, 48, 150 if turn > 0 else 30, 30 if turn > 0 else 150, col, 3, head=True)
    s.t(155, 280, 'slower', RED, 16), s.t(405, 280, 'faster', GREEN, 16)
    arrow(s, 80, 205, 25, 205, RED, 4), s.t(55, 188, 'leans', RED, 15)
    s.save('c561-m1-rotors.svg', OUT)

    s = Pic(520, 400, 'Where the base must stand')
    p = axes(s, 70, 330, 400, 280, (4, 6), (2, 3.4), (4, 4.5, 5, 5.5, 6), (2, 2.5, 3), 'x (m)', 'y (m)')
    b, h, k = p(5.1, 2.3), p(5, 3), p(5.1, 3)
    s.rect(b[0] - 32, b[1] - 32, 64, 64, SKY, INK, 2), s.poly([(b[0] - 11, b[1] - 32), (b[0] + 11, b[1] - 32), (b[0], b[1] - 45)], INK)
    s.line(*b, *k, GREEN, 3.5), s.line(*k, *h, ORANGE, 3.5), s.circle(*b, 6, INK), s.circle(*h, 9, RED)
    s.t(b[0] + 42, b[1] + 5, 'base (5.1, 2.3)', INK, 15, 'start'), s.t(h[0] - 14, h[1] + 5, 'towel (5.0, 3.0)', RED, 15, 'end')
    s.t(b[0] + 12, (b[1] + k[1]) / 2 - 8, '0.7 m', GREEN, 15, 'start'), s.t((h[0] + k[0]) / 2, k[1] - 14, '0.1 m', ORANGE, 15)
    s.save('c561-m1-towels.svg', OUT)

    s = Pic(520, 330, 'Four robots in a ring')
    at = [(150, 80), (370, 80), (370, 240), (150, 240)]
    for a, c in zip(at, at[1:] + at[:1]):
        s.line(*a, *c, GREY, 3)
    for (x, y), n, v in zip(at, 'ABCD', (20, 28, 40, 32)):
        s.ball(x, y, 32, f'{n}: {v}', SKY, size=16)
    s.t(260, 308, 'a line means: these two hear each other', GREY, 14)
    s.save('c561-m1-ring.svg', OUT)

    s, u = Pic(680, 340, 'A room, and the same room in configuration space'), 150     # u pixels for one metre
    for x0, grown in ((40, False), (380, True)):
        y0, r = 280, .3 * u
        px, py = x0 + .5 * u, 130      # left side and top of the post
        s.t(x0 + 125, 26, 'configuration space' if grown else 'the room', INK, 16)
        if grown:
            s.rect(x0, 45, r, y0 - 45, '#fecaca'), s.add(f'<rect x="{px - r}" y="{py - r}" width="{.4 * u + 2 * r}" height="{.4 * u + 2 * r}" rx="{r}" fill="#fecaca"/>')
        s.wall(x0, 45, y0), s.rect(px, py, .4 * u, .4 * u, '#94a3b8', INK, 2), s.t(px + .2 * u, py + 35, 'post', INK, 14)
        if grown:
            s.line(x0 + r, 45, x0 + r, y0, RED, 2, '6 4')
            s.add(f'<rect x="{px - r}" y="{py - r}" width="{.4 * u + 2 * r}" height="{.4 * u + 2 * r}" rx="{r}" fill="none" stroke="{RED}" stroke-width="2" stroke-dasharray="6 4"/>')
            s.circle(x0 + 225, 255, 6, BLUE), s.t(x0 + 225, 280, 'robot', BLUE, 14), s.t(x0 + 125, 318, 'both have grown by 0.3 m: no gap', RED, 14)
        else:
            s.dim(x0, 232, px, 232, '0.5 m', 15), s.line(px, 190, px, 240, GREY, 1), s.ball(x0 + 210, 235, r, None, SKY), s.line(x0 + 210, 235, x0 + 210 + r, 235, BLUE, 2), s.t(x0 + 210, 227, '0.3 m', BLUE, 13), s.t(x0 + 125, 318, 'the robot is 0.6 m wide', INK, 14)
    s.save('c561-m1-cspace.svg', OUT)

    rnd, boxes = random.Random(8), [(150, 30, 70, 170), (340, 130, 80, 180)]
    s = Pic(580, 350, 'A roadmap through a room')
    s.rect(20, 20, 540, 300, '#f8fafc', INK, 2)
    for x, y, w, h in boxes:
        s.rect(x, y, w, h, '#94a3b8', INK, 1.6)
    start, goal, dots = (60, 70), (510, 280), []
    while len(dots) < 42:
        q = (rnd.uniform(38, 542), rnd.uniform(38, 302))
        if boxes_free(q, boxes, 10) and all(math.dist(q, d) > 38 for d in dots + [start, goal]):
            dots.append(q)
    V = [start, goal] + dots
    E = {i: [] for i in range(len(V))}
    for i in range(len(V)):
        for j in range(i):
            a, b = V[i], V[j]
            if math.dist(a, b) < 88 and all(boxes_free((a[0] + (b[0] - a[0]) * k / 40, a[1] + (b[1] - a[1]) * k / 40), boxes, 4) for k in range(41)):
                E[i].append(j), E[j].append(i), s.line(*a, *b, '#93c5fd', 1.6)
    D, came, todo = {0: 0.}, {}, set(range(len(V)))
    while todo:
        i = min(todo, key=lambda k: D.get(k, 1e9))
        todo.discard(i)
        for j in E[i]:
            d = D.get(i, 1e9) + math.dist(V[i], V[j])
            if d < D.get(j, 1e9):
                D[j], came[j] = d, i
    i = 1
    while i:                                    # the shortest way along the lines, from the goal back to the start
        s.line(*V[i], *V[came[i]], RED, 4.5)
        i = came[i]
    for d in dots:
        s.circle(*d, 5, BLUE)
    s.ball(*start, 10, fill='#86efac'), s.ball(*goal, 10, fill='#fca5a5'), s.t(start[0], start[1] - 17, 'start', INK, 15), s.t(goal[0], goal[1] + 28, 'goal', INK, 15)
    s.save('c561-m2-prm.svg', OUT)

    s, u, x, g = Pic(640, 340, 'Will the robot fall forward?'), 300, 265, 250       # x: the front wheel; u pixels for one metre
    s.ground(60, 600, g)
    top = base(s, x - .25 * u + 8, g, 170, 50)
    s.rect(x - .45 * u - 20, top - 30, 40, 30, '#bbf7d0', GREEN, 2), limb(s, (x - 40, top), (x + 60, top - 90), (x + .9 * u, top - 60)), s.rect(x + .9 * u - 26, top - 60, 52, 34, '#fde68a', INK, 2)
    s.poly([(x, g + 2), (x - 9, g + 18), (x + 9, g + 18)], INK), s.t(x, g + 34, 'front wheel', INK, 14)
    for d, lab, col, y in ((-.45, 'battery ?', GREEN, top - 72), (-.25, '30 kg', RED, top - 14), (.3, '10 kg', RED, 100), (.9, '8 kg', RED, top - 20)):
        arrow(s, x + d * u, y, x + d * u, y + 36, col, 3)
        s.t(x + d * u + {-.45: 0, -.25: 0}.get(d, 10), y + (-8 if d == -.45 else 52 if d == -.25 else 22), lab, col, 15, 'middle' if d < 0 else 'start')
    for d, y in ((-.45, g + 62), (-.25, g + 42), (.3, g + 42), (.9, g + 62)):
        s.dim(x, y, x + d * u, y, f'{abs(d):g} m', 13 if d > 0 else -13)
    s.save('c561-m2-tip.svg', OUT)

    s = Pic(520, 440, 'One boat and its three neighbours')
    p = axes(s, 60, 370, 400, 320, (-1, 9), (-1, 7), range(0, 9, 2), range(0, 7, 2), 'x (m)', 'y (m)')
    for (x, y), (a, b), lab, c in (((0, 0), (1, 0), 'our boat', '#fde68a'), ((4, 0), (0, 1), '', SKY), ((2, 6), (1, 1), '', SKY), ((6, 6), (2, 1), '', SKY)):
        q, e = p(x, y), p(x + a, y + b)
        arrow(s, *q, *e, GREEN, 3), bot(s, *q, math.degrees(math.atan2(b, a)), c, 11)
        s.t(q[0], q[1] + 28, f'({x}, {y})', INK, 13)
        if lab:
            s.t(q[0] + 4, q[1] - 18, lab, INK, 14, 'start')
    s.t(300, 40, 'the arrows show one second of movement', GREEN, 14)
    s.save('c561-m2-boats.svg', OUT)

    rnd, doors, fire = random.Random(4), (140, 300, 520), 350
    s = Pic(660, 400, "A robot's guesses in a corridor")
    for i, (lab, spots, sd) in enumerate((('(i) lost', None, 0), ('(ii) "a door!"', doors, 9), ('(iii) "a fire extinguisher!"', (fire,), 9))):
        y = 40 + 120 * i
        s.t(40, y, lab, INK, 15, 'start'), s.rect(40, y + 12, 580, 66, '#f8fafc', INK, 2)
        for d in doors:
            s.rect(d - 18, y + 6, 36, 12, '#a16207', INK, 1.4)
        s.rect(fire - 5, y + 14, 10, 18, RED, INK, 1)
        for k in range(60):
            q = rnd.uniform(52, 608) if spots is None else spots[k % len(spots)] + max(-20, min(20, rnd.gauss(0, sd)))
            s.circle(q, y + rnd.uniform(40, 70), 3.4, BLUE)
    s.t(330, 388, 'brown: doors.  red: the fire extinguisher.  blue: particles', GREY, 13)
    s.save('c561-m2-particles.svg', OUT)

    s = Pic(660, 330, 'A loop before and after it is closed')
    turn, path = 0, [(0., 0.)]
    for side in range(4):                       # the robot believes that it turns 84 degrees each time, not 90
        for _ in range(10):
            a = path[-1]
            path.append((a[0] + 20 * math.cos(math.radians(turn)), a[1] + 20 * math.sin(math.radians(turn))))
        turn += 84
    for x0, pts, head in ((55, path, 'before'), (400, [(0, 0), (200, 0), (200, 200), (0, 200), (0, 0)], 'after')):
        q = [(x0 + a, 270 - b) for a, b in pts]
        s.rect(x0 + 45, 115, 110, 110, '#e2e8f0', GREY, 1.5), s.t(x0 + 100, 175, 'offices', GREY, 14)
        s.path('M ' + ' L '.join(f'{a:.1f} {b:.1f}' for a, b in q), BLUE, 4), s.ball(*q[0], 9, fill='#86efac'), s.t(q[0][0], q[0][1] + 28, 'start', INK, 14), s.t(x0 + 100, 26, head, INK, 17)
        if head == 'before':
            s.ball(*q[-1], 9, fill='#fca5a5'), s.t(q[-1][0] + 16, q[-1][1] - 12, 'end', RED, 14, 'start')
            miss = math.dist(q[0], q[-1])
        else:
            s.t(x0 + 34, 298, '= end', RED, 14)
    assert miss > 25
    s.save('c561-m3-loop.svg', OUT)

    s, u, x, g = Pic(560, 400, 'One robot and two shelves'), 150, 430, 360       # x: the shelf wall
    s.ground(60, 500, g), s.wall(x + 40, 20, g, left=False)
    for h in (2.1, .4):
        s.line(x, g - h * u, x + 40, g - h * u, INK, 6), s.t(x + 58, g - h * u + 5, f'{h} m', INK, 15, 'start')
    y = g - .9 * u
    for d, h, col, lab, dy in ((.5, 2.1, BLUE, '0.5 m', 26), (1.2, .4, ORANGE, '1.2 m', 96)):
        near(math.hypot(d, h - .9), 1.3)
        a = (x - d * u, y)
        s.line(*a, x, g - h * u, col, 7), s.ball(*a, 9, fill='#ffffff'), s.line(a[0], y + 9, a[0], g, col, 1.6, '5 5')
        s.dim(a[0], y + dy, x, y + dy, lab, 14, col)
    s.t(x - .25 * u - 26, g - 1.55 * u, '1.3 m', BLUE, 15, 'end'), s.t(x - .55 * u, g - .45 * u, '1.3 m', ORANGE, 15, 'end')
    s.dim(90, y, 90, g, '0.9 m', 14), s.line(90, y, x - 1.2 * u, y, GREY, 1.2, '4 4')
    s.save('c561-m3-shelves.svg', OUT)

    s = Pic(560, 400, 'Four thrusts that lean the drone forward and to the right')
    above(s, 280, 205, 125, (['front', '5 N'], ['back', '7 N'], ['left', '7 N'], ['right', '5 N']))
    arrow(s, 345, 140, 430, 55, RED, 5), s.t(440, 48, 'it moves this way', RED, 15, 'middle')
    s.save('c561-m3-mix.svg', OUT)

    s = Pic(660, 290, 'The tin in the picture')
    for x0, off, head in ((30, 0, 'at the start'), (350, -60, 'half a second later')):
        c = x0 + 140
        s.rect(x0, 40, 280, 190, '#f8fafc', INK, 2.5), s.line(c, 40, c, 230, GREY, 1.4, '5 5'), s.t(c, 26, head, INK, 16)
        s.ball(c + off, 135, 24, 'tin', '#fde68a'), s.t(c + off, 252, f'{off} pixels'.replace('-', '−'), RED if off else INK, 15)
        if off:
            arrow(s, c, 90, c + off, 90, RED, 3), s.t(c + 10, 95, '60 pixels', RED, 14, 'start')
    s.t(330, 278, 'the hand moves to the right, so the tin moves to the left', GREY, 14)
    s.save('c561-m3-view.svg', OUT)


if __name__ == '__main__':
    P = check()
    pictures()
    drawn(P)
