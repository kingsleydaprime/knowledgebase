"""Swarm robots: flocking, agreeing without a leader, covering a field, disturbing each other, failures and thresholds. No numpy.

    python3 scripts/diagrams/swarm_robots.py

checks robotics/24 (swarm robotics) and runs its agree.py, then draws its pictures: robotics/images/sw-*.svg. Run from the vault root.
"""
import contextlib
import io
import random
import re
from math import cos, hypot, radians, sin

from calculus_117 import arrow
from mock_kit import BLUE, GREEN, GREY, INK, ORANGE, RED, SKY, Pic, axes, curve

OUT = 'robotics/images'
LESSON = 'robotics/24-swarm-robotics.md'
near = lambda a, b, tol=1e-9: abs(a - b) <= tol  # noqa: E731


def flock(p, v, others, close, wc=.2, wa=.4, ws=.1):
    """others: [(place, velocity)]; close: the place of the one that is too near. All as (x, y)."""
    n, out = len(others), []
    for k in (0, 1):
        c = sum(q[k] for q, _ in others) / n - p[k]
        a = sum(u[k] for _, u in others) / n - v[k]
        out.append(v[k] + wc * c + wa * a + ws * (p[k] - close[k]))
    return out


def agree(x, links, step):
    d = [0.] * len(x)
    for a, b in links:
        d[a] += step * (x[b] - x[a])
        d[b] += step * (x[a] - x[b])
    return [u + w for u, w in zip(x, d)]


def sweep(A, n, w, v):
    return A / (n * w * v)


def useful(n, c):
    return n * (1 - c * (n - 1))


def takes(s, th):
    return s * s / (s * s + th * th)


def check():
    t = open(LESSON, encoding='utf-8').read()
    v = flock((2, 2), (1, 0), [((4, 2), (1, 1)), ((2, 6), (0, 1))], (4, 2))
    assert near(v[0], .8) and near(v[1], .8)
    x = [10., 20., 60.]
    line = [(0, 1), (1, 2)]
    y = agree(x, line, .25)
    assert y == [12.5, 27.5, 50] and sum(y) == sum(x) == 90
    for _ in range(80):
        y = agree(y, line, .25)
    assert all(near(u, 30, .01) for u in y)
    A = 2_000_000
    assert sweep(A, 1, 4, 5) == 100000 and near(A / (20 * 3600), 27.8, .03) and sweep(A, 28, 4, 5) < 3600 < sweep(A, 27, 4, 5) and near(100000 / 3600, 27.8, .03)
    assert near(useful(28, .005), 24.2, .05) and near(useful(100, .005), 50.5) and near(useful(150, .005), 38.3, .06) and near(useful(34, .005), 28.4, .05)
    assert useful(33, .005) < A / 72000 < useful(34, .005) and max(range(1, 200), key=lambda n: useful(n, .005)) in (100, 101)
    assert near(.3 ** 5, .00243) and near(1 / .00243, 400, 15) and near(5 * .7, 3.5)
    assert near(takes(6, 3), .8) and near(takes(6, 12), .2) and takes(12, 12) == .5
    ans = [float(q) for q in re.findall(r'q: exact id="\w+" answer="([\d.]+)"', t)]
    mine = [agree([20., 30., 40.], [(0, 1), (0, 2)], .2)[0], 9000 / (.4 * .5 * 1800), useful(20, .02), .2 ** 4, takes(15, 5)]
    assert len(ans) == 5 and all(near(a, b) for a, b in zip(ans, mine)), (ans, mine)
    code, printed = re.search(r'```python\n(.*?)```', t, re.S)[1], re.search(r'```text\n(.*?)```', t, re.S)[1]
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        exec(code, {})
    assert out.getvalue() == printed, out.getvalue()
    used, made = set(re.findall(r'images/(sw-[\w-]+\.svg)', t)), set(re.findall(r"'(sw-[\w-]+\.svg)'", open(__file__, encoding='utf-8').read()))
    assert used == made, used ^ made


def bot(s, x, y, a=0, c=SKY, r=15, lab=''):
    """A small robot from above, looking in direction a (degrees)."""
    q = lambda d, k: (x + k * cos(radians(a + d)), y - k * sin(radians(a + d)))  # noqa: E731
    s.poly([q(0, r * 1.25), q(135, r), q(180, r * .5), q(225, r)], c, INK, 2)
    if lab:
        s.t(x, y + 34, lab, INK, 14)


def pictures():
    Pic.subscripts = True
    random.seed(4)
    s = Pic(660, 340, 'Each one knows only its neighbours')
    s.rect(0, 0, 660, 340, '#dcfce7')
    for i in range(12):
        s.line(20, 20 + 27.5 * i, 640, 20 + 27.5 * i, '#bbf7d0', 6)
    me, pts = (330, 170), [(330, 170), (262, 128), (398, 120), (372, 236)]
    while len(pts) < 20:
        p = (random.randint(35, 625), random.randint(35, 285))
        if all(hypot(p[0] - q[0], p[1] - q[1]) > 62 for q in pts) and hypot(p[0] - 330, p[1] - 170) > 135:
            pts.append(p)
    s.add(f'<circle cx="330" cy="170" r="105" fill="#ffffff" fill-opacity="0.6" stroke="{BLUE}" stroke-width="2.4" stroke-dasharray="7 5"/>')
    for p in pts[1:4]:
        s.line(*me, *p, BLUE, 2.4)
    for i, p in enumerate(pts):
        bot(s, *p, 20 + 7 * (i % 5), '#fca5a5' if i == 0 else SKY if i < 4 else '#e2e8f0', 14)
    s.rect(222, 296, 216, 28, '#ffffff', 'none', 1), s.t(330, 315, 'all that the red one knows', BLUE, 15)
    s.save('sw-farm.svg', OUT)

    s = Pic(720, 260, 'Three rules')
    for i, (head, rule) in enumerate((('cohesion', 'go to the middle'), ('alignment', 'fly as they fly'), ('separation', 'keep your distance'))):
        x = 20 + 235 * i
        s.rect(x, 14, 215, 180, '#f8fafc', GREY, 1.4), s.t(x + 107, 220, head, INK, 17), s.t(x + 107, 242, rule, GREY, 14)
        me, o = (x + 60, 135), [(x + 150, 50), (x + 172, 110), (x + 150, 165)]
        if i == 2:
            o = [(x + 92, 115), (x + 180, 60), (x + 175, 160)]
        d = (0, 40, 0)[i]
        for p in o:
            bot(s, *p, d, SKY, 13)
            if i == 1:
                arrow(s, p[0] + 10, p[1] - 9, p[0] + 32, p[1] - 27, BLUE, 2)
        bot(s, *me, (12, 0, 0)[i], '#fca5a5', 13)
        if i == 0:
            mx, my = sum(p[0] for p in o) / 3, sum(p[1] for p in o) / 3
            s.circle(mx, my, 5, GREEN), arrow(s, me[0] + 16, me[1] - 4, mx - 8, my + 4, GREEN, 3)
        elif i == 1:
            arrow(s, me[0] + 18, me[1], me[0] + 52, me[1], GREY, 2), arrow(s, me[0] + 10, me[1] - 10, me[0] + 38, me[1] - 34, GREEN, 3)
        else:
            arrow(s, me[0] - 6, me[1] + 6, me[0] - 38, me[1] + 28, GREEN, 3)
    s.save('sw-rules.svg', OUT)

    s = Pic(560, 440, 'One step of the flock')
    P = axes(s, 60, 385, 330 * 1.3, 330, (0, 6.5), (1, 6), range(0, 7), range(1, 7), 'x (m)', 'y (m)')
    k = 66
    for p, l in (((4, 2), 'A'), ((2, 6), 'B')):
        bot(s, *P(*p), 45 if l == 'A' else 90, SKY, 14), s.t(P(*p)[0] + 24, P(*p)[1] + 6, l, BLUE, 16, 'start')
    a = P(3, 4)
    s.circle(*a, 5, GREEN), s.t(a[0] + 12, a[1] + 5, 'their middle (3, 4)', GREEN, 14, 'start')
    m = P(2, 2)
    s.circle(*m, 9, '#fca5a5', INK), arrow(s, *m, m[0] + k, m[1], GREY, 3), arrow(s, *m, m[0] + .8 * k, m[1] - .8 * k, RED, 4)
    s.t(m[0] + 40, m[1] + 24, 'old (1, 0)', GREY, 14), s.t(m[0] + 48, m[1] - 62, 'new (0.8, 0.8)', RED, 15, 'end'), s.t(m[0] - 14, m[1] + 6, 'me', INK, 15, 'end')
    s.save('sw-ex1.svg', OUT)

    s = Pic(560, 150, 'Who hears whom')
    for x in (190, 370):
        s.line(x - 62, 60, x + 62, 60, INK, 2), arrow(s, x + 50, 60, x + 64, 60, INK, 2), arrow(s, x - 50, 60, x - 64, 60, INK, 2)
    for i, v in enumerate((10, 20, 60)):
        s.ball(100 + 180 * i, 60, 26, f'{v}°', SKY), s.t(100 + 180 * i, 112, f'drone {i + 1}', INK, 15), s.t(100 + 180 * i, 134, f'x_{i + 1}', GREY, 15)
    s.save('sw-line.svg', OUT)

    s = Pic(600, 340, 'Three drones agree')
    P = axes(s, 60, 285, 440, 235, (0, 14), (0, 60), range(0, 15, 2), range(0, 61, 10), 'step', 'direction (degrees)')
    x, H = [10., 20., 60.], []
    for _ in range(15):
        H.append(x)
        x = agree(x, [(0, 1), (1, 2)], .25)
    s.line(*P(0, 30), *P(14, 30), GREY, 1.6, '6 4')
    for j, c in enumerate((BLUE, GREEN, RED)):
        s.path('M ' + ' L '.join('%.1f %.1f' % P(i, h[j]) for i, h in enumerate(H)), c, 3)
        for i in (0, 1):
            s.circle(*P(i, H[i][j]), 4.5, c)
    s.t(P(2.4, 0)[0], P(0, 46)[1], 'drone 3', RED, 14, 'start'), s.t(P(3.2, 0)[0], P(0, 13)[1], 'drone 1', BLUE, 14, 'start')
    s.t(P(1.3, 0)[0], P(0, 32.5)[1], 'drone 2', GREEN, 14, 'start'), s.t(P(11, 30)[0], P(0, 30)[1] - 10, 'the average, 30', INK, 14)
    s.save('sw-ex2.svg', OUT)

    s = Pic(600, 270, 'Strips side by side')
    for i in range(4):
        y = 26 + 50 * i
        s.rect(30, y, 390 - 18 * (i % 2), 46, '#bbf7d0', GREEN, 1), bot(s, 430 - 18 * (i % 2), y + 23, 0, SKY, 14), arrow(s, 455 - 18 * (i % 2), y + 23, 510 - 18 * (i % 2), y + 23, RED, 2.6)
    s.t(530, 54, 'v', RED, 18), s.dim(560, 26, 560, 72, 'w', -10), s.t(200, 250, 'already seen', GREEN, 15)
    s.save('sw-sweep.svg', OUT)

    s = Pic(600, 340, 'More drones, less time')
    P = axes(s, 60, 285, 510, 235, (0, 40), (0, 30), range(0, 41, 5), range(0, 31, 5), 'number of drones', 'time (hours)')
    curve(s, P, lambda n: 100000 / 3600 / n, 1, 40, BLUE, 3)
    for n, l, dx, dy in ((1, '1 drone: 27.8 h', 12, 4), (10, '10 drones: 2.8 h', 6, -12), (28, '28 drones: 1 h', 0, -14)):
        p = P(n, 100000 / 3600 / n)
        s.circle(*p, 6, RED), s.t(p[0] + dx, p[1] + dy, l, RED, 14, 'start' if n < 28 else 'middle')
    s.save('sw-ex3.svg', OUT)

    s = Pic(620, 360, 'The top of the curve')
    P = axes(s, 60, 300, 530, 250, (0, 200), (0, 100), range(0, 201, 25), range(0, 101, 20), 'number of drones', 'useful work')
    s.line(*P(0, 0), *P(100, 100), GREY, 2, '7 5'), s.t(P(80, 86)[0], P(0, 86)[1], 'if nobody disturbed anybody', GREY, 14, 'end'), curve(s, P, lambda n: useful(n, .005), 1, 200, BLUE, 3)
    for n in (28, 100, 150):
        p = P(n, useful(n, .005))
        s.circle(*p, 6, RED), s.t(p[0] + (10 if n != 100 else 0), p[1] + (20 if n == 28 else -13), f'{n}: {useful(n, .005) + 1e-9:.1f}', RED, 15, 'start' if n != 100 else 'middle')
    s.save('sw-ex4.svg', OUT)

    s = Pic(620, 170, 'The chance that nothing works')
    for i, (l, p, w, c) in enumerate((('one good robot', .1, '10%', '#fca5a5'), ('five poor robots', .3 ** 5, '0.24%', '#86efac'))):
        y = 24 + 62 * i
        s.rect(170, y, p * 3600, 40, c, INK, 1.6), s.t(158, y + 26, l, INK, 15, 'end'), s.t(170 + p * 3600 + 12, y + 26, w, INK, 16, 'start')
    s.t(350, 158, 'chance that all of them fail on one day', GREY, 13)
    s.save('sw-ex5.svg', OUT)

    s = Pic(600, 340, 'The eager one and the lazy one')
    P = axes(s, 60, 285, 510, 235, (0, 24), (0, 1), range(0, 25, 3), (0, .2, .4, .6, .8, 1), 'how strongly the job calls, s', 'chance of taking the job')
    s.line(*P(6, 0), *P(6, 1), GREY, 1.6, '5 4')
    for th, c, l in ((3, GREEN, 'eager, threshold 3'), (12, ORANGE, 'lazy, threshold 12')):
        curve(s, P, lambda q, th=th: takes(q, th), 0, 24, c, 3)
        p = P(6, takes(6, th))
        s.circle(*p, 6, c), s.t(p[0] + 12, p[1] + 18, f'{takes(6, th):.1f}', c, 16, 'start')
    s.t(P(14, 0)[0], P(0, .87)[1], 'eager, threshold 3', GREEN, 14), s.t(P(17, 0)[0], P(0, .5)[1], 'lazy, threshold 12', ORANGE, 14, 'start')
    s.save('sw-ex6.svg', OUT)


if __name__ == '__main__':
    check()
    pictures()
    print('all numbers agree; pictures drawn')
