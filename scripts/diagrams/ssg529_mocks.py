"""Check the three SSG 529 mock exams (Systems Animation), then draw their pictures.

    python3 scripts/diagrams/ssg529_mocks.py

Run from the vault root. Papers: old-unilag-systems-engineering/500l/ssg-529-mock-exam-1.md to -3.md. The queues, the
L-systems, the accumulator and the falling ball are run again here. Output: computer-graphics/images/ssg529-*.svg.
"""
from fractions import Fraction as Fr
from math import acos, cos, degrees, isclose, radians, sin

from mock_kit import BLUE, GREEN, GREY, INK, ORANGE, RED, SAND, SKY, WOOD, Paper, Pic, arrow, axes, curve, drawn

OUT = 'computer-graphics/images'


def ease(t):
    return t * t * (3 - 2 * t)


def queue(arrive, serve):
    """One server: (arrives, starts, ends, waits) for each customer."""
    out, free = [], 0
    for a in arrive:
        start = max(a, free)
        free = start + serve
        out.append((a, start, free, start - a))
    return out


def frame(q, t):
    """(who is served, who waits) at time t."""
    return [i for i, (a, s, e, _) in enumerate(q, 1) if s <= t < e], [i for i, (a, s, e, _) in enumerate(q, 1) if a <= t < s]


def table(p, k, q):
    for i, r in enumerate(q, 1):
        assert f'| {i} | ' + ' | '.join(map(str, r)) + ' |' in p[k], (p.path, k, i, r)


def grow(s, rules, n):
    for _ in range(n):
        s = ''.join(rules.get(c, c) for c in s)
    return s


def turtle(s):
    x, y, d, out = 0, 0, (1, 0), [(0, 0)]
    for c in s:
        if c == 'F':
            x, y = x + d[0], y + d[1]
            out.append((x, y))
        else:
            d = (-d[1], d[0]) if c == '+' else (d[1], -d[0])
    return out


RANGES = {'A': (0, 3), 'B': (2, 5), 'E': (4.5, 7), 'C': (6, 9), 'D': (8, 10)}


def check():
    m1, m2, m3 = P = [Paper(f'old-unilag-systems-engineering/500l/ssg-529-mock-exam-{n}.md') for n in (1, 2, 3)]
    near = lambda a, b: isclose(a, b, abs_tol=5e-4)  # noqa: E731
    # mock 1
    sx, sy = ease(.5), ease(.25)
    b, c = .4 + sx * .4, .6 + sx * -.4
    assert near(b + sy * (c - b), .56875)
    m1.has('1a', .5, .15625, .6, .4, .56875)
    assert near(20 + 60 * ease(.25), 29.375)
    m1.has('2a', 29.375, 35)
    m1.has('3a', 5.2, 3.2)
    assert near(.6 * 6 + .4 * 4, 5.2) and near(.6 * 2 + .4 * 5, 3.2)
    acc, h, steps = Fr(0), Fr(2, 100), 0
    for f in ('0.05', '0.01', '0.03', '0.025'):
        acc += Fr(f)
        n, seen = acc // h, acc
        acc -= n * h
        steps += n
        assert f'| {f} | {float(seen):g} | **{n}** | {float(acc):g} |' in m1['4a'], f
    assert steps == 5 and acc / h == Fr(3, 4)
    m1.has('4a', .75)
    q = queue([0, 2, 6], 4)
    table(m1, '5a', q)
    assert [frame(q, t) for t in (3, 7, 10)] == [([1], [2]), ([2], [3]), ([3], [])]
    m1.has('6b', 120, 8)
    # mock 2
    assert ((2 + 6) / 2 + 4, (2 + 8) / 2 - 1, (8 + 6) / 2 + 2) == (8, 4, 9)
    m2.has('1a', 8, 4, 9)
    th = radians(60)
    k = sin(th / 2) / sin(th)
    w, z = k + k * cos(th), k * sin(th)
    assert near(k, .57735) and near(w, .866) and near(z, .5) and near(2 * degrees(acos(w)), 60)
    m2.has('2a', .5774, .866, '0.500')
    y, v, Y, V = 20, 0, 20, 0
    for _ in range(2):
        v -= 9.81 * .2
        y += v * .2
        Y += V * .2
        V -= 9.81 * .2
    assert near(y, 18.8228) and near(Y, 19.6076)
    m2.has('3a', -1.962, 19.6076, -3.924, 18.82, 19.61)
    n = list(RANGES)
    hit = {a + b for i, a in enumerate(n) for b in n[i + 1:] if RANGES[a][1] >= RANGES[b][0] and RANGES[b][1] >= RANGES[a][0]}
    assert hit == {'AB', 'BE', 'EC', 'CD'} and len(n) * (len(n) - 1) / 2 == 10
    m2.has('4a', 10), m2.has('4c', 1.2)
    q = queue([0, 1, 5], 3)
    assert [r[1:3] for r in q] == [(0, 3), (3, 6), (6, 9)] and frame(q, 2) == ([1], [2]) and frame(q, 4) == ([2], []) and frame(q, 5.5) == ([2], [3])
    m2.has('6c', 3, 4)
    # mock 3
    R = {'A': 'ABA', 'B': 'BB'}
    g = [grow('A', R, i) for i in range(4)]
    assert g[1:3] == ['ABA', 'ABABBABA'] and g[2].count('A') == 4 and len(g[3]) == 20
    m3.has('1a', 20)
    K = 'F+F-F-F+F'
    assert turtle(K) == [(0, 0), (1, 0), (1, 1), (2, 1), (2, 0), (3, 0)] and grow('F', {'F': K}, 3).count('F') == 125
    m3.has('1c', 125)
    assert near((.3 + .35 + .225) / 1.75, .5) and near((2.9 - 1.5) / 3.5, .4)
    m3.has('2a', .875, 1.75, .5), m3.has('3b', .4, .6), m3.has('4b', 6, 120)
    q = queue([0, 3, 5, 6], 4)
    table(m3, '5a', q)
    longest = max(len(frame(q, t / 10)[1]) for t in range(160))
    assert frame(q, 7) == ([2], [3, 4]) and longest == 2 and [t / 10 for t in range(160) if len(frame(q, t / 10)[1]) == 2][::19] == [6.0, 7.9]
    assert sum(r[3] for r in q) / 4 == 2.5
    m3.has('5b', 2, 2.5), m3.has('6b', 300, 2, 3.5)
    return P


def person(s, x, y, n, col=SKY):
    s.circle(x, y - 26, 9, col, INK), s.rect(x - 13, y - 15, 26, 28, col, INK, 1.8), s.t(x, y + 5, str(n), INK, 14)


def scene(s, x, y, w, served, waiting, gone=(), at='chair', wait='waiting'):
    """One frame: the server's place at the right, the queue in the middle, people who left outside."""
    s.rect(x, y, w, 110, '#ffffff', INK, 1.6)
    s.rect(x + w - 68, y + 26, 56, 64, SAND, GREY, 1.4), s.t(x + w - 40, y + 104, at, GREY, 12)
    s.t(x + 66, y + 104, wait, GREY, 12)
    for n in served:
        person(s, x + w - 40, y + 70, n, '#d1fae5')
    for i, n in enumerate(waiting):
        person(s, x + w - 100 - 40 * i, y + 70, n, WOOD)


def draw():
    s = Pic(560, 320, 'The sliding door, eased and not eased')
    p = axes(s, 60, 274, 460, 240, (0, 4), (0, 80), (0, 1, 2, 3, 4), (0, 20, 50, 80), 'time (s)', 'position (cm)')
    s.line(*p(0, 20), *p(4, 80), GREY, 2.4, '7 5'), curve(s, p, lambda t: 20 + 60 * ease(t / 4), 0, 4, BLUE, 3)
    for t, v, dx, dy in ((1, 29.375, 14, 20), (2, 50, 14, 20)):
        s.circle(*p(t, v), 5, RED), s.t(p(t, v)[0] + dx, p(t, v)[1] + dy, f'{v:g} cm'.replace('29.375', '29.4'), RED, 14, 'start')
    s.t(p(.9, 45)[0], p(.9, 45)[1], 'constant speed', GREY, 14), s.t(p(2.95, 78)[0], p(2.95, 78)[1], 'eased', BLUE, 14)
    s.save('ssg529-m1-ease.svg', OUT)

    q, s = queue([0, 2, 6], 4), Pic(700, 170, 'Three frames of the shop')
    for i, t in enumerate((3, 7, 10)):
        s.t(125 + 225 * i, 24, f'{t} minutes'), scene(s, 25 + 225 * i, 38, 200, *frame(q, t))
    s.save('ssg529-m1-frames.svg', OUT)

    s = Pic(560, 320, 'The ridge after each round')
    p = axes(s, 60, 274, 460, 240, (0, 16), (0, 10), (0, 4, 8, 12, 16), (0, 2, 4, 6, 8, 10), 'x', 'height')
    for pts, c, d in (([(0, 2), (8, 8), (16, 6)], GREY, '7 5'), ([(0, 2), (4, 4), (8, 8), (12, 9), (16, 6)], RED, None)):
        for a, b in zip(pts, pts[1:]):
            s.line(*p(*a), *p(*b), c, 2.8, d)
    for x, y in ((0, 2), (8, 8), (16, 6), (4, 4), (12, 9)):
        s.circle(*p(x, y), 5, RED if x in (4, 12) else INK)
    for x, y, dx, dy, t, c in ((4, 4, 8, 20, '4', RED), (12, 9, 0, -11, '9', RED), (8, 8, -6, -11, '8', INK)):
        s.t(p(x, y)[0] + dx, p(x, y)[1] + dy, t, c, 14)
    s.t(p(3.2, 6.6)[0], p(3.2, 6.6)[1], 'after round 1', GREY, 14), s.t(p(6.9, 4.6)[0], p(6.9, 4.6)[1], 'after round 2', RED, 14, 'start')
    s.save('ssg529-m2-ridge.svg', OUT)

    s, k = Pic(620, 250, 'Sweep and prune along x'), 54
    for i, (n, (a, b)) in enumerate(RANGES.items()):
        s.rect(40 + a * k, 22 + 34 * i, (b - a) * k, 24, SKY if i % 2 else WOOD, INK, 1.8), s.t(40 + (a + b) / 2 * k, 39 + 34 * i, n)
    r = list(RANGES.values())
    for i in range(4):
        a, b = 40 + r[i + 1][0] * k, 40 + r[i][1] * k
        s.add(f'<rect x="{a}" y="{22 + 34 * i}" width="{b - a}" height="58" fill="{RED}" opacity="0.22"/>')
    s.line(40, 205, 40 + 10 * k, 205, INK, 2)
    for x in range(11):
        s.line(40 + x * k, 205, 40 + x * k, 211, INK, 1.6), s.t(40 + x * k, 228, str(x), GREY, 13)
    s.save('ssg529-m2-sweep.svg', OUT)

    s = Pic(560, 280, 'Customer 2 at each event')
    p = axes(s, 110, 234, 410, 200, (0, 8), (0, 3), range(9), (0, 1, 2, 3), 'time (minutes)', '', fy=lambda v: ('outside', 'queue', 'window', 'gone')[v])
    pts = [(0, 0), (1, 0), (1, 1), (3, 1), (3, 2), (6, 2), (6, 3), (8, 3)]
    for i, (a, b) in enumerate(zip(pts, pts[1:])):
        s.line(*p(*a), *p(*b), GREY if i % 2 else BLUE, 1.8 if i % 2 else 4, '4 4' if i % 2 else None)
    s.save('ssg529-m2-steps.svg', OUT)

    s, k = Pic(480, 230, 'The path of the turtle'), 120
    pts = [(60 + k * x, 170 - k * y) for x, y in turtle('F+F-F-F+F')]
    for i, (a, b) in enumerate(zip(pts, pts[1:])):
        arrow(s, *a, *b, BLUE, 3)
        up = a[0] == b[0]
        s.t((a[0] + b[0]) / 2 + (-16 if up else 0), (a[1] + b[1]) / 2 + (5 if up else -10), str(i + 1), INK)
    s.circle(*pts[0], 6, GREEN), s.t(pts[0][0], 200, 'start', GREEN), s.circle(*pts[-1], 6, RED), s.t(pts[-1][0], 200, 'end', RED)
    s.save('ssg529-m3-koch.svg', OUT)

    s = Pic(620, 260, 'States of a character')
    at = {'stand': (90, 70), 'walk': (310, 70), 'run': (530, 70), 'jump': (420, 205)}
    for n, (x, y) in at.items():
        s.rect(x - 52, y - 24, 104, 48, WOOD if n == 'jump' else SKY, INK, 2), s.t(x, y + 5, n)
    for a, b in ((144, 256), (364, 476)):
        arrow(s, a, 60, b, 60, INK, 2), arrow(s, b, 82, a, 82, INK, 2)
    arrow(s, 335, 96, 385, 179, RED, 2.2), arrow(s, 520, 96, 455, 179, RED, 2.2), arrow(s, 366, 200, 292, 96, GREEN, 2.2)
    s.t(300, 170, 'land', GREEN, 14, 'end'), s.t(508, 150, 'jump', RED, 14, 'start')
    s.save('ssg529-m3-states.svg', OUT)

    q, s = queue([0, 3, 5, 6], 4), Pic(460, 180, 'The clinic at 7 minutes')
    s.t(150, 24, '7 minutes'), scene(s, 25, 38, 260, *frame(q, 7), at='nurse'), person(s, 390, 108, 1, '#e5e7eb'), s.t(390, 142, 'gone', GREY, 12)
    arrow(s, 292, 95, 362, 95, GREY, 2)
    s.save('ssg529-m3-clinic.svg', OUT)


if __name__ == '__main__':
    P = check()
    draw()
    drawn(P)
