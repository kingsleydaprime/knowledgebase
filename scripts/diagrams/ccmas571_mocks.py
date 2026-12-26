"""Check the three LAG-SSG 571 mock exams (Geometric Modelling with APIs), then draw their pictures.

    python3 scripts/diagrams/ccmas571_mocks.py

Run from the vault root. Papers: unilag-ccmas-systems-engineering/500l/lag-ssg-571-mock-exam-1.md to -3.md. Each answer is worked
out again here and then looked for in the solution. Output: computer-graphics/images/ssg571-*.svg.
"""
import math
import re

from calculus_117 import arrow
from mock_kit import BLUE, GREEN, GREY, GRID, INK, ORANGE, RED, SAND, SKY, Paper, Pic, axes, curve, drawn
from object_graphics import changes, up

OUT = 'computer-graphics/images'


def dda(x1, y1, x2, y2):
    n = max(abs(x2 - x1), abs(y2 - y1))
    pts = [(x1 + (x2 - x1) * i / n, y1 + (y2 - y1) * i / n) for i in range(n + 1)]
    return pts, [(math.floor(x + .5 + 1e-9), math.floor(y + .5 + 1e-9)) for x, y in pts]


def mix(a, b, t):
    return tuple(p + t * (q - p) for p, q in zip(a, b))


def bez(P, t):
    q, r = mix(P[0], P[1], t), mix(P[1], P[2], t)
    return q, r, mix(q, r, t)


def f(*p):
    return '(' + ', '.join(f'{round(x, 9):g}' for x in p) + ')'


def n(x):
    return f'{x:,.0f}'.replace(',', '{,}')


def plain(p):
    """Take the thin LaTeX spaces out, so that (7,\\ 9) is found as (7, 9)."""
    p.parts = {k: x.replace('\\ ', ' ') for k, x in p.parts.items()}


def grow(s, rules, k):
    for _ in range(k):
        s = ''.join(rules[c] for c in s)
    return s


def one():
    p = Paper('unilag-ccmas-systems-engineering/500l/lag-ssg-571-mock-exam-1.md')
    plain(p)
    assert min((6, 'yellow'), (2.5, 'green'), (4, 'red'))[1] == 'green'
    p.has('1b', 'ends green'), p.has('1c', round(100 * (.08 / .02) ** 2), f'{round((.08 / .02) ** 2) * 3} minutes')
    pts, px = dda(1, 2, 6, 4)
    p.has('2a', *(f(*q) for q in px), *(f'{y:g}' for _, y in pts))
    p.has('2b', f(1, 2), f(1 + 5 / 2, 3), f(6, 4)), p.has('2c', '8 steps', 2 / 8)
    p.has('3b', f(2 * 2 + 3, 2 * 5 - 1), f(2 * (2 + 3), 2 * (5 - 1)), 'TS'), p.has('3c', f(6 / 3, 9 / 3))
    assert (8 / 4, 12 / 4) == (2, 3)
    P = [(0, 0), (4, 8), (8, 0)]
    p.has('4a', *(f(*q) for q in bez(P, .25)))
    p.has('5b', n(1200 * 32), n(1200 * 32 + 500 * 64), n(500 * 1200 * 32)), p.has('5c', f(*up((3, 2), (4, 1, 90))))
    p.has('6a', f(*(a * .6 for a in (.5, .9, .2)))), p.has('6b', f'{2.3 - math.floor(2.3):.1f}', f'{-.4 - math.floor(-.4):.1f}'), p.has('6c', '10 mm', '50 mm')
    return p


def two():
    p = Paper('unilag-ccmas-systems-engineering/500l/lag-ssg-571-mock-exam-2.md')
    plain(p)
    tri = [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4), (0, 2, 1), (0, 3, 2)]
    euler = lambda T: len({v for t in T for v in t}) - len({frozenset(e) for a, b, c in T for e in ((a, b), (b, c), (c, a))}) + len(T)  # noqa: E731
    assert (euler(tri), euler(tri[:4])) == (2, 1)
    p.has('1a', 5 * 12 + 18 * 2, 18 * 12), p.has('1b', 2, 1)
    h4 = (10 + 6) / 2 + 4
    p.has('2a', f'{h4:g}', f'{(10 + h4) / 2 - 2:g}', f'{(h4 + 6) / 2 + 1:g}')
    R = {'X': 'XY', 'Y': 'XX'}
    p.has('2b', *('`' + grow('X', R, k) + '`' for k in (1, 2, 3)), len(grow('X', R, 4)))
    code = re.search(r'```python\n(class Diamond.*?)```', p['3b'], re.S)[1]
    env = {'Shape': object}
    exec(code, env)      # our own five lines, taken from the answer
    assert env['Diamond'](6, 4).corners() == [(3, 0), (0, 2), (-3, 0), (0, -2)]
    q = 'road tree road house tree house road'.split()
    p.has('3c', f'{changes(q) * .04:.2f}', f'{changes(sorted(q)) * .04:.2f}')
    p.has('4b', f(2 * (5 - 3) + 3, 2 * (4 - 1) + 1))
    p.has('4c', *(f(x / (.5 * y + 1), y / (.5 * y + 1)) for x, y in ((4, 2), (4, 6))))
    b, t = 40 + .5 * 40, 120 + .5 * 80
    p.has('5b', f'{b:g}', f'{t:g}', f'{b + .25 * (t - b):g}'), p.has('5c', round(math.log2(8)), 256 // 8)
    p.has('6b', 6 / 16), p.has('6c', round(math.pi * (100 - 64) * 50, 1), n(math.pi * 100 * 50))
    assert '15,708' in p['6c']
    return p


def three():
    p = Paper('unilag-ccmas-systems-engineering/500l/lag-ssg-571-mock-exam-3.md')
    plain(p)
    P = [(2, 1), (2, 5), (6, 5)]
    p.has('1a', *(f(*q) for q in bez(P, .5))), p.has('1b', f(*bez(P, .75)[2]))
    assert all(abs(y - x + 1) < 1e-9 for t in range(11) for x, y in [bez([(2, 1), (4, 3), (6, 5)], t / 10)[2]])
    env = {}
    exec(re.search(r'```python\n(.*?)```', p['2a'], re.S)[1], env)      # the model answer against our own DDA
    for q in ((1, 1, 8, 5), (0, 1, 5, 5), (2, 1, 4, 9), (8, 6, 2, 2), (1, 6, 6, 4)):
        assert env['dda'](*q) == dda(*q)[1], q
    assert env['dda'](3, 3, 3, 3) == [(3, 3)]
    pts, px = dda(1, 6, 6, 4)
    p.has('2b', *(f(*q) for q in px), *(f'{y:g}' for _, y in pts)), p.has('2c', '12 steps', '7 steps')
    s = .25 ** 2 * (3 - .5)
    p.has('3a', s, .4 + s * .5), p.has('3b', round((.5 + .5 * .3 + .25 * .9) / 1.75, 9))
    p.has('4a', f(*(round(.4 * .5 + .4 * .9 * c, 9) for c in (1, .5, 0)))), p.has('4b', '(0, 0, 1.2)', '(0, 0, 1)', .5 * 1 ** 20)
    p.has('5a', f(5 + 6, 1 + 1), f(6 - 5, 1 - 1))
    chain = sum((128 >> k) ** 2 * 3 for k in range(8))
    assert chain == 65535
    p.has('6a', n(128 * 128 * 3), n(128 * 128 * 4), '65,535'), p.has('6b', 300 / 120, '15 MPa')
    return p


def pixels(name, title, line, yr):
    pts, px = dda(*line)
    k, y0 = 50, yr[1]
    X, Y = (lambda x: 60 + (x + .5) * k), (lambda y: 20 + (y0 - y + .5) * k)
    s = Pic(int(X(7.2)), int(Y(yr[0]) + 66), title)
    for x in range(0, 8):
        for y in range(yr[0], yr[1] + 1):
            if x < 7:
                s.rect(X(x) - k / 2, Y(y) - k / 2, k, k, '#fdba74' if (x, y) in px else '#ffffff', GRID, 1.2)
    s.line(X(line[0]), Y(line[1]), X(line[2]), Y(line[3]), BLUE, 3)
    for q in pts:
        s.circle(X(q[0]), Y(q[1]), 4.5, INK)
    for x in range(7):
        s.text(X(x), Y(yr[0]) + 46, str(x), size=14)
    for y in range(yr[0], yr[1] + 1):
        s.text(46, Y(y) + 5, str(y), size=14)
    s.save(name, OUT)


def bezier(name, title, P, xr, yr, marks, helpers=None):
    s = Pic(560, 400, title)
    Q = axes(s, 60, 340, 460, 300, xr, yr, range(xr[0], xr[1] + 1), range(yr[0], yr[1] + 1), 'x', 'y')
    line = lambda a, b, c, w, d=None: s.line(*Q(*a), *Q(*b), c, w, dash=d)  # noqa: E731
    line(P[0], P[1], GREY, 2, '6 5'), line(P[1], P[2], GREY, 2, '6 5')
    if helpers:
        line(helpers[0], helpers[1], GREEN, 2.4)
    s.path('M ' + ' L '.join('%.1f %.1f' % Q(*bez(P, i / 60)[2]) for i in range(61)), BLUE, 3.4)
    for (x, y), l, dx, dy, c in marks:
        a, b = Q(x, y)
        s.circle(a, b, 6, c), s.t(a + dx, b + dy, l, c, 15, 'start' if dx > 0 else 'end' if dx < 0 else 'middle')
    s.save(name, OUT)


def digger():
    s = Pic(520, 330, 'The arm of a digger turned by 90 degrees')
    P = axes(s, 50, 280, 430, 230, (0, 8), (0, 5), range(9), range(6), 'x', 'y')
    a = (4, 1)
    for ang, c, d in ((0, GREY, '6 5'), (90, BLUE, None)):
        s.line(*P(*a), *P(*up((3, 0), (*a, ang))), c, 4, dash=d), s.line(*P(*up((3, 0), (*a, ang))), *P(*up((3, 2), (*a, ang))), c, 4, dash=d)
    for q, l, dx, c in ((a, 'arm (4, 1)', 0, INK), ((7, 3), 'before (7, 3)', 0, GREY), ((2, 4), 'after (2, 4)', 0, RED)):
        x, y = P(*q)
        s.circle(x, y, 7, c), s.t(x + dx, y + (26 if q == a else -14), l, c, 15)
    s.save('ssg571-m1-digger.svg', OUT)


def pyramid():
    s = Pic(420, 290, 'A pyramid with five corners')
    V = {1: (60, 220), 2: (250, 250), 3: (360, 170), 4: (170, 145), 5: (210, 34)}
    s.poly([V[1], V[2], V[5]], SKY, INK, 2.4), s.poly([V[2], V[3], V[5]], '#bfdbfe', INK, 2.4)
    for a, b in ((1, 4), (4, 3), (4, 5)):
        s.line(*V[a], *V[b], GREY, 2)
    s.line(*V[1], *V[3], ORANGE, 2.6, dash='7 5')
    for k, (x, y) in V.items():
        dx, dy = {1: (-18, 6), 2: (4, 26), 3: (18, 6), 4: (-12, -10), 5: (0, -12)}[k]
        s.circle(x, y, 5.5, RED), s.t(x + dx, y + dy, str(k), INK, 17)
    s.save('ssg571-m2-pyramid.svg', OUT)


def hills():
    s = Pic(620, 330, 'Midpoint displacement in two rounds')
    P = axes(s, 60, 270, 520, 220, (0, 8), (0, 14), range(0, 9, 2), range(0, 15, 2), 'x', 'height')
    for ps, c, w, d in (([(0, 10), (8, 6)], GREY, 2, '6 5'), ([(0, 10), (4, 12), (8, 6)], ORANGE, 2.4, '8 4'), ([(0, 10), (2, 9), (4, 12), (6, 10), (8, 6)], BLUE, 3.4, None)):
        s.path('M ' + ' L '.join('%.1f %.1f' % P(*q) for q in ps), c, w, dash=d)
    for q, dy in (((0, 10), -14), ((2, 9), 26), ((4, 12), -13), ((6, 10), -14), ((8, 6), -14)):
        x, y = P(*q)
        s.circle(x, y, 5.5, BLUE), s.t(x + (14 if q[0] == 0 else 0), y + dy, str(q[1]), INK, 15)
    for i, (l, c) in enumerate((('start', GREY), ('round 1', ORANGE), ('round 2', BLUE))):
        s.line(90 + 130 * i, 246, 118 + 130 * i, 246, c, 3), s.t(126 + 130 * i, 251, l, c, 14, 'start')
    s.save('ssg571-m2-hills.svg', OUT)


def window():
    s = Pic(500, 400, 'A window made twice as big about its bottom left corner')
    P = axes(s, 50, 345, 400, 305, (0, 9), (0, 8), range(10), range(9), 'x', 'y')
    for a, c, e in (((7, 7), '#dbeafe', BLUE), ((5, 4), '#fdba74', ORANGE)):
        x, y = P(3, a[1])
        x2, y2 = P(a[0], 1)
        s.rect(x, y, x2 - x, y2 - y, c, e, 2.6), s.circle(x2, y, 6, e), s.t(x2 + 10, y - 8, f(*a), e, 15, 'start')
    x, y = P(3, 1)
    s.circle(x, y, 6.5, RED), s.t(x - 10, y + 5, '(3, 1)', RED, 15, 'end')
    s.save('ssg571-m2-window.svg', OUT)


def tube():
    s = Pic(560, 270, 'The end of the tube and the end of the solid rod')
    for cx, head, foot in ((150, 'the tube we want', '5,654.9 mm³'), (410, 'what the program made', '15,708 mm³')):
        s.circle(cx, 135, 85, '#94a3b8'), s.t(cx, 30, head, INK, 15), s.t(cx, 252, foot, INK, 15)
        if cx == 150:
            s.circle(cx, 135, 68, '#ffffff'), arrow(s, cx, 135, cx + 68, 135, BLUE, 2.2), s.t(cx + 30, 126, 'r = 8', BLUE, 14)
            s.line(cx, 135, cx - 60, 75, RED, 2.2), s.circle(cx - 60, 75, 3.5, RED), s.t(cx - 12, 92, 'R = 10', RED, 14)
        else:
            arrow(s, cx, 135, cx + 85, 135, RED, 2.2), s.t(cx + 40, 126, 'R = 10', RED, 14)
        s.circle(cx, 135, 3.5, INK)
    s.save('ssg571-m2-tube.svg', OUT)


def tree():
    s = Pic(640, 340, 'The scene graph of the market')
    N = {'market': (330, 34, '#e5e7eb'), 'stall': (210, 116, SKY), 'post': (490, 116, SKY), 'table': (130, 206, '#fdba74'), 'umbrella': (300, 206, SAND), 'lamp': (490, 206, SAND), 'basket 1': (70, 296, '#fdba74'), 'basket 2': (196, 296, '#fdba74')}
    for a, b in (('market', 'stall'), ('market', 'post'), ('stall', 'table'), ('stall', 'umbrella'), ('post', 'lamp'), ('table', 'basket 1'), ('table', 'basket 2')):
        s.line(N[a][0], N[a][1] + 20, N[b][0], N[b][1] - 20, INK, 2)
    for k, (x, y, c) in N.items():
        s.rect(x - 54, y - 20, 108, 40, c, INK, 2), s.t(x, y + 6, k, INK, 15)
    s.t(400, 302, 'orange: moves with the table', ORANGE, 14)
    s.save('ssg571-m3-tree.svg', OUT)


if __name__ == '__main__':
    papers = [one(), two(), three()]
    pixels('ssg571-m1-dda.svg', 'DDA from (1, 2) to (6, 4)', (1, 2, 6, 4), (1, 5))
    bezier('ssg571-m1-curve.svg', 'A curve and its helper points', [(0, 0), (4, 8), (8, 0)], (0, 8), (0, 8),
           [((0, 0), 'P₀', 26, -7, INK), ((4, 8), 'P₁', 14, 8, INK), ((8, 0), 'P₂', -26, -7, INK), ((1, 2), 'Q (1, 2)', -10, -6, GREEN), ((5, 6), 'R (5, 6)', 12, 2, GREEN), ((2, 3), 'C (2, 3)', 12, 18, RED)], [(1, 2), (5, 6)])
    digger(), pyramid(), hills(), window(), tube()
    bezier('ssg571-m3-chair.svg', 'The edge of a chair', [(2, 1), (2, 5), (6, 5)], (0, 8), (0, 6),
           [((2, 1), 'P₀ (2, 1)', 12, 14, INK), ((2, 5), 'P₁ (2, 5)', 0, -14, INK), ((6, 5), 'P₂ (6, 5)', 0, -14, INK), ((3, 4), 't = 0.5: (3, 4)', 14, 12, RED), ((4.25, 4.75), 't = 0.75: (4.25, 4.75)', 6, 24, RED)])
    pixels('ssg571-m3-dda.svg', 'DDA from (1, 6) to (6, 4)', (1, 6, 6, 4), (3, 7))
    tree()
    drawn(papers)
