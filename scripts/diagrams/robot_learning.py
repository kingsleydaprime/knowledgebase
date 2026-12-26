"""Robots that learn: a sagging arm, demonstrations, rewards, running averages, simulation and one step downhill. No numpy.

    python3 scripts/diagrams/robot_learning.py

checks robotics/26 (machine learning in robotics) and runs its grips.py, then draws its pictures: robotics/images/ml-*.svg. Run from the vault root.
"""
import contextlib
import io
import re
from math import pi, sin, sqrt

from calculus_117 import arrow
from mock_kit import BLUE, GREEN, GREY, INK, ORANGE, RED, SKY, Pic, axes, curve
from robust_norms import box

OUT = 'robotics/images'
LESSON = 'robotics/26-machine-learning-in-robotics.md'
YAM = '#d6a86a'
near = lambda a, b, tol=1e-9: abs(a - b) <= tol  # noqa: E731


def slope0(pts):
    """The least squares line through zero."""
    return sum(x * y for x, y in pts) / sum(x * x for x, _ in pts)


average = lambda Q, r, n: Q + (r - Q) / n  # noqa: E731
q_step = lambda Q, r, nxt, g, a: Q + a * (r + g * nxt - Q)  # noqa: E731
cost = lambda v: 4 / v + v  # noqa: E731
pay = lambda g, t, b, bruise=5: 10 * g - t - bruise * b  # noqa: E731


def downhill(v, h, J0, J1, eta):
    return v - eta * (J1 - J0) / h


SAG = [(1, 2), (2, 6), (3, 7)]
WAY, CRATE = (30, 48, 42), (12, 11, 13)


def check():
    t = open(LESSON, encoding='utf-8').read()
    a = slope0(SAG)
    err = lambda k: sum((y - k * x) ** 2 for x, y in SAG)  # noqa: E731
    assert a == 2.5 and near(a * 2.4, 6) and sum(x * y for x, y in SAG) == 35 and all(err(a) <= err(i / 100) for i in range(600))
    assert sum(WAY) / 3 == 40 and max(WAY) - min(WAY) == 18 and sum(CRATE) / 3 == 12 and max(CRATE) - min(CRATE) == 2
    assert pay(1, 4, 1) == 1 and pay(1, 7, 0) == 3 and pay(1, 4, 1, 1) == 5 and pay(1, 7, 0, 1) == 3
    assert near(average(.5, 1, 5), 3 / 5) and near(q_step(2, 0, 10, .9, .5), 5.5) and near(.9 * 10, 9)
    assert 60000 * 12 == 720000 and 720000 / 3600 == 200 and 200 / 24 > 8 and 720000 / 2000 == 360
    assert cost(1) == 5 and near(cost(1.25), 4.45) and near(downhill(1, .25, 5, 4.45, .3), 1.66) and min(cost(i / 100) for i in range(10, 600)) == cost(2) == 4 and cost(1.66) < 4.45
    m = 2 * sqrt(.9 * .1 / 20)
    assert near(m, .134, 5e-4) and near(.9 - m, .77, .005) and .9 + m > 1 and near(sqrt(.0045), .0671, 5e-5)
    ans = [float(q) for q in re.findall(r'q: exact id="\w+" answer="([\d.]+)"', t)]
    mine = [2 * slope0([(1, 1), (3, 4)]), 20 - 2 * 6 - 6, average(.75, 0, 5), q_step(4, 1, 5, .8, .4), downhill(3, .5, 8, 8.5, .3)]
    assert len(ans) == 5 and all(near(p, q) for p, q in zip(ans, mine)), (ans, mine)
    code, printed = re.search(r'```python\n(.*?)```', t, re.S)[1], re.search(r'```text\n(.*?)```', t, re.S)[1]
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        exec(code, {})
    assert out.getvalue() == printed, out.getvalue()
    assert 'held 569 of 1000' in printed and "'thick end': 942" in printed          # the text says 57%, and that it found the thick end
    used, made = set(re.findall(r'images/(ml-[\w-]+\.svg)', t)), set(re.findall(r"'(ml-[\w-]+\.svg)'", open(__file__, encoding='utf-8').read()))
    assert used == made, used ^ made


def yam(s, x, y, w=44, h=22, tilt=0):
    s.add(f'<ellipse cx="{x}" cy="{y}" rx="{w / 2}" ry="{h / 2}" transform="rotate({tilt} {x} {y})" fill="{YAM}" stroke="{INK}" stroke-width="1.8"/>')


def person(s, x, y):
    s.ball(x, y - 62, 14, fill='#a16207'), s.poly([(x - 18, y), (x + 18, y), (x + 13, y - 46), (x - 13, y - 46)], '#fca5a5')


def arm(s, x, y, tip, c=BLUE):
    e = ((x + tip[0]) / 2 - 4, min(y, tip[1]) - 34)
    s.rect(x - 18, y - 12, 36, 12, '#94a3b8', INK, 1.6), s.line(x, y - 12, *e, c, 8), s.line(*e, *tip, c, 7), s.ball(*e, 6, fill='#ffffff'), s.ball(x, y - 12, 6, fill='#ffffff')
    s.line(tip[0] - 8, tip[1], tip[0] + 8, tip[1], INK, 4)


def pictures():
    Pic.subscripts = True
    s = Pic(720, 260, 'Three ways to a skill')
    for i, (a, b) in enumerate((('be shown', 'copy a person'), ('try', 'more of what worked'), ('tune', 'find the best setting'))):
        x = 20 + 235 * i
        s.rect(x, 14, 215, 180, '#f8fafc', GREY, 1.4), s.t(x + 107, 220, a, INK, 17), s.t(x + 107, 242, b, GREY, 14)
    person(s, 62, 170), s.line(76, 128, 128, 120, '#a16207', 7), arm(s, 190, 170, (134, 122)), yam(s, 130, 160)
    arm(s, 300, 170, (366, 128)), yam(s, 366, 142), s.path('M 372 100 Q 412 52 440 100', GREEN, 2.4), arrow(s, 438, 96, 441, 104, GREEN, 2.4), s.t(420, 60, '+1', GREEN, 17), s.t(424, 150, '0', RED, 17)
    s.path('M ' + ' L '.join(f'{515 + 1.7 * q:.1f} {60 + 96 * (1 - ((q - 55) / 55) ** 2):.1f}' for q in range(4, 107, 3)), BLUE, 3), s.circle(515 + 1.7 * 55, 156, 7, RED)
    s.t(515 + 1.7 * 55, 182, 'best', RED, 14)
    s.save('ml-three.svg', OUT)

    s = Pic(720, 230, 'What is learned, and what is not')
    for i, (a, b, c, e) in enumerate((('see', 'learned', '#ede9fe', '#7c3aed'), ('choose', 'learned', '#ede9fe', '#7c3aed'), ('plan', 'formula', SKY, BLUE), ('move', 'formula', SKY, BLUE))):
        x = 30 + 172 * i
        box(s, x, 60, 124, 62, a, b, c, e)
        if i < 3:
            arrow(s, x + 124, 91, x + 169, 91, INK, 2.4)
    s.add(f'<rect x="528" y="30" width="180" height="122" rx="10" fill="none" stroke="{RED}" stroke-width="3" stroke-dasharray="8 5"/>'), s.t(618, 22, 'fixed limits', RED, 15)
    s.path('M 608 152 L 608 195 L 92 195 L 92 128', GREY, 2), arrow(s, 92, 140, 92, 124, GREY, 2), s.t(350, 188, 'what happened', GREY, 14)
    s.save('ml-parts.svg', OUT)

    s = Pic(580, 340, 'The sag of the arm')
    P = axes(s, 60, 285, 480, 235, (0, 4), (0, 10), range(0, 5), range(0, 11, 2), 'mass (kg)', 'sag (mm)')
    curve(s, P, lambda q: 2.5 * q, 0, 4, BLUE, 3)
    for x, y in SAG:
        s.line(*P(x, y), *P(x, 2.5 * x), GREY, 2), s.circle(*P(x, y), 6, INK)
    p = P(2.4, 6)
    s.line(p[0], p[1], p[0], 285, RED, 1.8, '5 4'), s.line(p[0], p[1], 60, p[1], RED, 1.8, '5 4'), s.circle(*p, 6, RED), s.t(p[0] + 12, p[1] + 20, '2.4 kg gives 6 mm', RED, 15, 'start'), s.t(P(3.3, 0)[0], P(0, 9.3)[1], 'y = 2.5 x', BLUE, 15, 'end')
    s.save('ml-ex1.svg', OUT)

    s = Pic(640, 320, 'Five demonstrations')
    s.ground(20, 620, 280), yam(s, 80, 266, 60, 26), s.rect(500, 226, 100, 54, '#fde68a', INK, 2), s.t(550, 260, 'crate', INK, 15), s.t(80, 306, 'yam', INK, 15)
    for up, c in ((90, BLUE), (125, '#7c3aed'), (150, GREEN), (185, ORANGE), (205, '#0891b2')):
        q = [(80 + 470 * k / 40, 246 - (246 - 206) * k / 40 - up * sin(pi * k / 40)) for k in range(41)]
        s.path('M ' + ' L '.join(f'{a:.1f} {b:.1f}' for a, b in q), c, 2.4)
    s.t(140, 240, 'all the same', RED, 14, 'start'), s.t(315, 190, 'anything will do here', GREY, 15), s.t(600, 196, 'all the same', RED, 14)
    s.save('ml-demos.svg', OUT)

    s = Pic(520, 340, 'Average and spread')
    P = axes(s, 70, 290, 420, 240, (0, 2), (0, 60), (), range(0, 61, 10), '', 'height of the hand (cm)')
    for i, (v, l) in enumerate(((WAY, 'on the way'), (CRATE, 'above the crate'))):
        x, m = .5 + i, sum(v) / 3
        a, b = P(x, max(v)), P(x, min(v))
        s.rect(a[0] - 26, a[1], 52, b[1] - a[1], '#bfdbfe', BLUE, 1.6), s.line(a[0] - 38, P(x, m)[1], a[0] + 38, P(x, m)[1], RED, 3)
        for q in v:
            s.circle(*P(x, q), 4.5, INK)
        s.t(a[0], 312, l, INK, 15), s.t(a[0] + 46, P(x, m)[1] + 5, f'average {m:g}', RED, 14, 'start'), s.t(a[0], a[1] - 12, f'spread {max(v) - min(v)}', BLUE, 14)
    s.save('ml-ex2.svg', OUT)

    s = Pic(620, 210, 'One number changes the character')
    k = 62
    for i, (b, h) in enumerate(((5, 'a bruise costs 5'), (1, 'a bruise costs 1'))):
        y = 24 + 92 * i
        s.t(150, y + 42, h, INK, 15, 'end')
        for j, (l, r) in enumerate((('quick', pay(1, 4, 1, b)), ('careful', pay(1, 7, 0, b)))):
            win = r == max(pay(1, 4, 1, b), pay(1, 7, 0, b))
            s.rect(240, y + 36 * j, r * k, 30, '#86efac' if win else '#e2e8f0', INK, 1.5), s.t(230, y + 36 * j + 21, l, INK, 14, 'end'), s.t(240 + r * k + 10, y + 36 * j + 21, r, INK, 15, 'start')
    s.save('ml-ex3.svg', OUT)

    s = Pic(620, 240, 'Two small steps')
    for y, top, a, b, c, l, fmt in ((60, 1, .5, .6, 1, 'the average of a grip', '{:g}'), (170, 10, 2, 5.5, 9, 'the value of "go down"', '{:g}')):
        X = lambda v: 60 + 500 * v / top  # noqa: E731
        s.line(60, y, 560, y, INK, 2), s.t(60, y - 34, l, INK, 15, 'start')
        for i in range(11):
            s.line(X(top * i / 10), y - 4, X(top * i / 10), y + 4, INK, 1.4)
        s.t(X(0), y + 24, '0', GREY, 13)
        arrow(s, X(a), y - 14, X(b), y - 14, RED, 3), s.circle(X(a), y, 7, GREY), s.circle(X(b), y, 7, RED), s.circle(X(c), y, 7, GREEN)
        s.t(X(a), y + 26, f'{a:g}', GREY, 15), s.t(X(b), y + 26, f'{b:g}', RED, 15), s.t(X(c), y + 26, f'target {c:g}', GREEN, 14)
    s.save('ml-ex4.svg', OUT)

    s = Pic(660, 270, 'Many dreams, one market')
    for i in range(8):
        x, y = 16 + 96 * (i % 4), 40 + 98 * (i // 4)
        s.rect(x, y, 88, 86, ('#fef9c3', '#e0f2fe', '#1e293b', '#fee2e2', '#dcfce7', '#fef3c7', '#475569', '#f1f5f9')[i], INK, 1.5), s.line(x + 8, y + 70 - 2 * (i % 3), x + 80, y + 68 + 3 * (i % 2), '#94a3b8', 2.5), yam(s, x + 44, y + 52, 30 + 7 * (i % 4), 15 + 4 * (i % 3), (i * 37) % 50 - 25)
    s.t(204, 26, 'simulation: each one is different', INK, 15), arrow(s, 412, 132, 482, 132, INK, 3.4)
    s.rect(492, 62, 150, 140, '#fff7ed', INK, 2.6), s.line(502, 176, 632, 176, '#92400e', 5), yam(s, 567, 154, 76, 34, -8), s.t(567, 50, 'the real one', INK, 15)
    s.save('ml-sim.svg', OUT)

    s = Pic(620, 150, 'Practice time')
    s.rect(170, 24, 400, 38, '#fca5a5', INK, 1.6), s.rect(170, 84, .1 * 2, 38, '#86efac', GREEN, 3), s.t(158, 49, 'one real arm', INK, 15, 'end'), s.t(158, 109, '500 fast copies', INK, 15, 'end'), s.t(370, 49, '200 hours', INK, 15), s.t(184, 109, '0.1 hours, 6 minutes', INK, 15, 'start')
    s.save('ml-ex5.svg', OUT)

    s = Pic(600, 350, 'One step downhill')
    P = axes(s, 60, 295, 500, 245, (0, 5), (3, 8), range(0, 6), range(3, 9), 'speed v (m/s)', 'cost J')
    curve(s, P, cost, .56, 5, BLUE, 3)
    A, B, C = P(1, 5), P(1.25, 4.45), P(1.66, cost(1.66))
    s.line(*P(.6, 5 + .4 * 2.2), *P(1.75, 5 - .75 * 2.2), GREY, 2, '6 4'), arrow(s, A[0], 270, C[0], 270, RED, 3), s.line(A[0], A[1], A[0], 295, GREY, 1.2, '4 4'), s.line(C[0], C[1], C[0], 295, GREY, 1.2, '4 4')
    s.circle(*A, 6, INK), s.circle(*B, 6, INK), s.circle(*C, 7, RED), s.circle(*P(2, 4), 6, GREEN)
    s.t(A[0] + 12, A[1] - 8, 'slope −2.2', GREY, 15, 'start'), s.t(C[0] + 8, 274, 'to 1.66', RED, 15, 'start'), s.t(P(2, 4)[0] + 4, P(2, 4)[1] - 14, 'lowest, at 2', GREEN, 15, 'start')
    s.save('ml-ex6.svg', OUT)


if __name__ == '__main__':
    check()
    pictures()
    print('all numbers agree; pictures drawn')
