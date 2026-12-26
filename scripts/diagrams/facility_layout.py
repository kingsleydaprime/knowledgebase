"""Check the numbers of Facility Layout, then draw its pictures.

    python3 scripts/diagrams/facility_layout.py

Run from the vault root. Lesson: facility-planning/02-facility-layout.md. Output: facility-planning/images/lay-*.svg.
Also used by the scripts of the other facility-planning lessons and of the SSG 525 mocks.
"""
import math
import re

from calculus_117 import arrow
from mock_kit import BLUE, GREEN, GREY, INK, ORANGE, RED, SKY, Pic, axes
from robust_norms import box

OUT = 'facility-planning/images'
LESSON = 'facility-planning/02-facility-layout.md'
LILAC, SAND, MINT, ROSE = '#ede9fe', '#fef3c7', '#dcfce7', '#fee2e2'
near = lambda a, b, tol=1e-9: abs(a - b) <= tol  # noqa: E731
up = lambda x: math.ceil(x - 1e-9)  # noqa: E731


def machines(D, t, H, E):
    return D * t / (60 * H * E)


def rect(a, b):
    """Rectilinear distance."""
    return abs(a[0] - b[0]) + abs(a[1] - b[1])


def mark(flow, place):
    """Z = sum of flow x distance. flow {(a, b): trips}; place {a: (x, y)}."""
    return sum(f * rect(place[a], place[b]) for (a, b), f in flow.items())


def balance(tasks, C):
    """Longest task that fits, among those that are ready. tasks {id: (time, [before])}."""
    done, out, left = [], [[]], C
    while len(done) < len(tasks):
        ready = [k for k in tasks if k not in done and all(b in done for b in tasks[k][1])]
        fit = [k for k in ready if tasks[k][0] <= left + 1e-9]
        if not fit:
            out.append([])
            left = C
            continue
        k = max(fit, key=lambda k: tasks[k][0])
        out[-1].append(k), done.append(k)
        left -= tasks[k][0]
    return out


def cross(p, q, r, s):
    side = lambda a, b, c: (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])  # noqa: E731
    return side(p, q, r) * side(p, q, s) < 0 and side(r, s, p) * side(r, s, q) < 0


SKIRT = {'A': (.8, []), 'B': (.6, ['A']), 'C': (.9, ['A']), 'D': (.5, ['B', 'C']), 'E': (.7, ['D']), 'F': (.7, ['E'])}
SHIRT = {('store', 'cutting'): 20, ('cutting', 'sewing'): 30, ('sewing', 'packing'): 30, ('packing', 'store'): 10}
CORNERS = ((0, 0), (10, 0), (0, 10), (10, 10))
PLAN1 = dict(zip(('store', 'sewing', 'packing', 'cutting'), CORNERS))
PLAN2 = dict(zip(('store', 'cutting', 'packing', 'sewing'), CORNERS))
SPOTS = [(70, 70), (250, 70), (270, 190), (160, 250), (50, 190)]
STEPS = ['store', 'cutting', 'sewing', 'ironing', 'packing']


def check():
    assert near(machines(1200, 6, 8, .8), 18.75) and near(machines(1200, 2, 8, .75), 6.67, .005) and near(19 * 4 / .8, 95) and near(76 * 1.2, 91.2)
    assert near(480 / 320, 1.5) and near(sum(t for t, _ in SKIRT.values()), 4.2) and up(4.2 / 1.5) == 3 and near(4.2 / 4.5, .933, .0005)
    assert balance(SKIRT, 1.5) == [['A', 'B'], ['C', 'D'], ['E', 'F']]
    assert mark(SHIRT, PLAN1) == 1400 and mark(SHIRT, PLAN2) == 900
    assert up(machines(500, 6, 8, .7)) == 9 and near(12 * 5 / .75, 80) and 420 / 210 == 2 and 7 / 8 == .875
    assert mark({('A', 'B'): 20, ('B', 'C'): 10, ('A', 'C'): 12}, {'A': (0, 0), 'B': (10, 0), 'C': (10, 15)}) == 650
    bad = [SPOTS[i] for i in (0, 2, 4, 1, 3)]
    legs = lambda p: list(zip(p, p[1:]))  # noqa: E731
    count = lambda p: sum(cross(*a, *b) for i, a in enumerate(legs(p)) for b in legs(p)[i + 1:])  # noqa: E731
    assert count(bad) == 3 and count(SPOTS) == 0


def used(lesson, folder, made):
    """The lesson must show exactly the pictures that were made."""
    want = set(re.findall(r'\]\(images/([\w-]+\.svg)\)', open(lesson, encoding='utf-8').read()))
    assert want == set(made), want ^ set(made)


def person(s, x, y, c=INK, k=1.0):
    s.circle(x, y - 17 * k, 6 * k, c), s.line(x, y - 11 * k, x, y + 6 * k, c, 3 * k), s.line(x - 8 * k, y - 4 * k, x + 8 * k, y - 4 * k, c, 2.4 * k)
    s.line(x, y + 6 * k, x - 6 * k, y + 18 * k, c, 2.4 * k), s.line(x, y + 6 * k, x + 6 * k, y + 18 * k, c, 2.4 * k)


def between(s, a, b, c, w=3, gap=34, dash=None):
    d = math.hypot(b[0] - a[0], b[1] - a[1])
    ux, uy = (b[0] - a[0]) / d, (b[1] - a[1]) / d
    arrow(s, a[0] + gap * ux, a[1] + gap * uy, b[0] - gap * ux, b[1] - gap * uy, c, w)


def rooms(s, x, y, k, place, colors, size=10):
    """Square rooms round their middles; k pixels a metre. Gives the middle of each room on the page."""
    P = {}
    for n, (a, b) in place.items():
        s.rect(x + a * k, y + b * k, size * k, size * k, colors.get(n, SKY), INK, 1.8)
        P[n] = (x + (a + size / 2) * k, y + (b + size / 2) * k)
    return P


def pictures():
    made = []

    def save(s, n):
        s.save(n, OUT), made.append(n)

    s = Pic(700, 330, 'The same hall, two layouts')
    for x, order, c, head in ((10, (0, 2, 4, 1, 3), RED, 'pushed in anywhere'), (360, (0, 1, 2, 3, 4), GREEN, 'planned for an afternoon')):
        s.rect(x, 30, 325, 285, '#f8fafc', INK, 2.6), s.t(x + 162, 20, head, c, 16)
        P = [(SPOTS[i][0] + x, SPOTS[i][1] + 8) for i in order]
        for p, n in zip(P, STEPS):
            s.rect(p[0] - 36, p[1] - 17, 72, 34, SKY, INK, 1.6)
        for a, b in zip(P, P[1:]):
            between(s, a, b, c, 3, 36)
        for i, (p, n) in enumerate(zip(P, STEPS)):
            s.t(p[0], p[1] + 5, f'{i + 1} {n}', INK, 14)
    save(s, 'lay-two.svg')

    s = Pic(680, 340, 'Seven principles in one hall')
    s.rect(20, 20, 640, 270, '#f8fafc', INK, 3)
    s.rect(20, 135, 640, 42, SAND, SAND, 0)
    for x, n in ((40, 'store'), (190, 'cut'), (340, 'sew'), (490, 'pack')):
        s.rect(x, 50, 110, 60, SKY, INK, 1.8), s.t(x + 55, 85, n)
    for x in (152, 302, 452):
        arrow(s, x, 80, x + 36, 80, GREEN, 3.4)
    for y in (206, 226, 246):
        s.line(45, y + 14, 165, y + 14, INK, 3), s.rect(55, y, 26, 13, ORANGE, INK, 1), s.rect(95, y, 26, 13, ORANGE, INK, 1)
    s.rect(500, 200, 140, 74, '#ffffff', GREY, 1.6), s.t(570, 242, 'empty', GREY, 14)
    s.rect(12, 138, 16, 36, GREEN, GREEN, 0), s.rect(652, 138, 16, 36, GREEN, GREEN, 0), person(s, 330, 222)
    for x, y, n in ((95, 38, 1), (170, 62, 2), (320, 62, 3), (185, 236, 4), (60, 156, 5), (570, 212, 6), (355, 205, 7)):
        s.circle(x, y, 11, RED), s.t(x, y + 5, str(n), '#ffffff', 14)
    s.t(340, 316, '1 all together   2 short road   3 one flow   4 height   5 safe path, two exits   6 room to change   7 easy to see', INK, 12.5)
    save(s, 'lay-principles.svg')

    s = Pic(680, 380, 'A line and a shop')
    s.t(20, 24, 'Product layout: a line', BLUE, 16, 'start')
    for i, n in enumerate(('wash', 'fill', 'seal', 'print', 'pack')):
        box(s, 20 + 132 * i, 40, 100, 50, n)
        if i:
            arrow(s, 20 + 132 * i - 30, 65, 20 + 132 * i - 3, 65, BLUE, 3.4)
    s.t(20, 136, 'Process layout: rooms by kind', ORANGE, 16, 'start')
    R = {'cut': (20, 150), 'drill': (250, 150), 'paint': (480, 150), 'weld': (20, 265), 'polish': (250, 265), 'pack': (480, 265)}
    for n, (x, y) in R.items():
        s.rect(x, y, 170, 95, '#f8fafc', INK, 1.8), s.t(x + 10, y + 20, n, GREY, 14, 'start')
        for j in range(3):
            s.rect(x + 12 + 52 * j, y + 66, 40, 20, SKY, INK, 1.2)
    for pts, c in (([(60, 195), (330, 195), (330, 310), (540, 310)], RED), ([(110, 322), (110, 215), (565, 215), (565, 296)], GREEN)):
        for a, b in zip(pts, pts[1:]):
            arrow(s, *a, *b, c, 3)
        s.circle(*pts[0], 5, c)
    s.t(68, 188, 'order 1', RED, 13.5, 'start'), s.t(118, 312, 'order 2', GREEN, 13.5, 'start')
    save(s, 'lay-line-shop.svg')

    s = Pic(680, 290, 'Fixed place and cell')
    s.t(165, 24, 'the product stays', BLUE, 16), s.t(515, 24, 'a cell, bent into a U', GREEN, 16)
    s.poly([(80, 130), (250, 130), (225, 180), (105, 180)], '#93c5fd', INK, 2), s.line(165, 130, 165, 78, INK, 3), s.poly([(168, 80), (168, 120), (205, 120)], '#ffffff', INK, 1.6)
    for x, y, tx, ty, n in ((30, 90, 78, 125, 'welders'), (300, 90, 252, 125, 'painters'), (60, 235, 110, 188, 'steel'), (275, 235, 222, 188, 'engine')):
        s.t(x, y - 6 if y < 150 else y + 18, n, INK, 14), arrow(s, x, y, tx, ty, ORANGE, 3)
    for x, y, n in ((390, 50, 'cut'), (510, 50, 'sew 1'), (510, 200, 'iron'), (390, 200, 'pack')):
        box(s, x, y, 90, 46, n)
    box(s, 585, 125, 85, 46, 'sew 2')
    arrow(s, 482, 73, 507, 73, GREEN, 3), arrow(s, 602, 75, 628, 121, GREEN, 3), arrow(s, 628, 174, 603, 218, GREEN, 3), arrow(s, 507, 223, 483, 223, GREEN, 3), person(s, 495, 148, RED, 1.3)
    save(s, 'lay-fixed-cell.svg')

    s = Pic(640, 340, 'A P-Q chart')
    P = axes(s, 70, 285, 550, 245, (0, 8), (0, 1000), [], range(0, 1001, 200), 'products, the largest first', 'pieces a week')
    for i, v in enumerate((900, 700, 320, 260, 200, 60, 25, 10)):
        c = BLUE if i < 2 else GREEN if i < 5 else ORANGE
        x, y = P(i + .15, v)
        s.rect(x, y, 48, 285 - y, c, INK, 1.2, .8), s.t(x + 24, y - 7, str(v), INK, 14)
    s.t(*P(2.05, 850), 'a line', BLUE, 17, 'start'), s.t(*P(3.5, 440), 'cells', GREEN, 17), s.t(*P(6.5, 180), 'process layout', ORANGE, 17)
    save(s, 'lay-pq.svg')

    s = Pic(640, 130, 'A day of a machine')
    s.rect(20, 45, 480, 46, MINT, INK, 1.8), s.rect(500, 45, 120, 46, ROSE, INK, 1.8)
    s.t(260, 74, '384 useful minutes', GREEN, 16), s.t(560, 74, '96 lost', RED, 16), s.t(20, 32, 'one day = 480 minutes, E = 0.8', INK, 15, 'start'), s.t(620, 114, 'breakdowns, waiting, cleaning', GREY, 14, 'end')
    save(s, 'lay-day.svg')

    s = Pic(680, 300, 'Floor for workplaces and paths')
    s.rect(40, 60, 180, 180, SAND, INK, 2.2), s.rect(80, 70, 100, 68, SKY, INK, 1.8), s.t(130, 100, 'machine'), s.t(130, 120, '1.5 m²', INK, 14)
    s.circle(130, 170, 15, INK), s.t(130, 205, 'worker', INK, 14), s.rect(48, 150, 40, 40, ORANGE, INK, 1.4), s.rect(172, 150, 40, 40, GREEN, INK, 1.4), s.t(68, 206, 'cloth', INK, 13.5), s.t(190, 206, 'done', INK, 13.5)
    s.t(130, 44, 'one workplace: 4 m²', INK, 16), s.dim(40, 262, 220, 262, '2 m', 14)
    k = 360 / 95
    s.rect(290, 60, 76 * k, 180, SKY, INK, 2), s.rect(290 + 76 * k, 60, 19 * k, 180, SAND, INK, 2)
    s.t(290 + 38 * k, 145, '19 workplaces', INK, 16), s.t(290 + 38 * k, 168, '76 m²', INK, 16), s.t(290 + 85.5 * k, 145, 'paths', INK, 15), s.t(290 + 85.5 * k, 168, '19 m²', INK, 15), s.t(470, 44, 'the room: 95 m²', INK, 16)
    save(s, 'lay-space.svg')

    s = Pic(700, 400, 'A line for skirts, balanced')
    at = {'A': (70, 85), 'B': (190, 45), 'C': (290, 125), 'D': (400, 85), 'E': (520, 85), 'F': (635, 85)}
    col = {'A': SKY, 'B': SKY, 'C': MINT, 'D': MINT, 'E': SAND, 'F': SAND}
    for k_, (t, before) in SKIRT.items():
        for b in before:
            between(s, at[b], at[k_], INK, 2.4, 33)
    for k_, (x, y) in at.items():
        s.circle(x, y, 28, col[k_], INK), s.t(x, y, k_, INK, 17), s.t(x, y + 17, f'{SKIRT[k_][0]}', INK, 14)
    k = 110
    for i, st in enumerate(balance(SKIRT, 1.5)):
        x, y = 130 + 180 * i, 360
        for j in st:
            h = SKIRT[j][0] * k
            s.rect(x, y - h, 90, h, col[j], INK, 1.8), s.t(x + 45, y - h / 2 + 5, f'{j}  {SKIRT[j][0]}')
            y -= h
        s.t(x + 45, 382, f'station {i + 1}: 1.4 min', INK, 15)
    s.line(90, 360, 640, 360, INK, 2), s.line(90, 360 - 1.5 * k, 640, 360 - 1.5 * k, RED, 2.6, '7 5'), s.t(645, 360 - 1.5 * k + 5, '1.5', RED, 16, 'start')
    save(s, 'lay-line-balance.svg')

    s = Pic(480, 330, 'Rectilinear distance')
    s.rect(60, 40, 340, 250, '#f8fafc', INK, 2.4), s.rect(135, 80, 130, 125, '#cbd5e1', INK, 1.8), s.t(218, 192, 'machine')
    s.line(100, 240, 300, 40 + 0, GREY, 2.4, '6 5'), arrow(s, 100, 240, 300, 240, BLUE, 4), arrow(s, 300, 240, 300, 46, BLUE, 4)
    s.circle(100, 240, 8, RED), s.circle(300, 40, 8, RED), s.t(200, 264, '10 m', BLUE, 16), s.t(312, 150, '10 m', BLUE, 16, 'start'), s.t(230, 318, 'the road is 10 + 10 = 20 m', BLUE, 16)
    save(s, 'lay-distance.svg')

    s = Pic(700, 340, 'Two plans of four rooms')
    cs = {'store': SAND, 'cutting': SKY, 'sewing': LILAC, 'packing': MINT}
    for x, pl, c, head in ((20, PLAN1, RED, 'plan 1: 1,400 m a day'), (375, PLAN2, GREEN, 'plan 2: 900 m a day')):
        P = rooms(s, x, 40, 14.5, pl, cs)
        s.t(x + 145, 26, head, c, 17)
        for n, (a, b) in P.items():
            s.t(a, b + (-48 if b < 150 else 58), n, INK, 15)
        for (a, b), f in SHIRT.items():
            p, q = P[a], P[b]
            between(s, p, q, c, 1 + f / 8, 26)
            m = .5 if p[0] == q[0] or p[1] == q[1] else .3
            s.circle(p[0] + m * (q[0] - p[0]), p[1] + m * (q[1] - p[1]), 13, '#ffffff', c), s.t(p[0] + m * (q[0] - p[0]), p[1] + m * (q[1] - p[1]) + 5, str(f), INK, 13.5)
    save(s, 'lay-ex5.svg')
    used(LESSON, OUT, made)


if __name__ == '__main__':
    check()
    pictures()
    print('all numbers agree; pictures drawn')
