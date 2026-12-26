"""Check the three SSG 521 mock exams (Engineering Project Handling), then draw their pictures.

    python3 scripts/diagrams/ssg521_mocks.py

Run from the vault root. Papers: old-unilag-systems-engineering/500l/ssg-521-mock-exam-1.md to -3.md. Each answer is worked
out here on its own, then looked for in the solution. Output: planning-and-scheduling/images/ssg521-*.svg.
"""
import math
from itertools import product

from mock_kit import BLUE, GREEN, GREY, INK, ORANGE, RED, SKY, Paper, Pic, arrow, axes, bars, drawn, gantt, network

OUT = 'planning-and-scheduling/images'
phi = lambda z: (1 + math.erf(z / math.sqrt(2))) / 2  # noqa: E731


def cpm(acts):
    """{id: (days, [before])} in building order. Gives {id: (ES, EF, LS, LF)} and the duration."""
    E, L = {}, {}
    for k, (d, b) in acts.items():
        s = max((E[x][1] for x in b), default=0)
        E[k] = (s, s + d)
    T = max(f for _, f in E.values())
    for k in reversed(acts):
        f = min((L[j][0] for j, (_, b) in acts.items() if k in b), default=T)
        L[k] = (f - acts[k][0], f)
    return {k: E[k] + L[k] for k in acts}, T


def cheapest(acts, site=0):
    """Try every mix of crash days. acts {id: (normal, crash, slope, [before])}. Gives {duration: least crash cost}."""
    best = {}
    for cut in product(*[range(n - c + 1) for n, c, *_ in acts.values()]):
        T = cpm({k: (v[0] - x, v[3]) for (k, v), x in zip(acts.items(), cut)})[1]
        cost = sum(v[2] * x for v, x in zip(acts.values(), cut))
        best[T] = min(best.get(T, 1e18), cost)
    return best


def brooks(acts, crew):
    """acts in priority order {id: (days, workers, [before])}. Gives {id: (start, finish)}."""
    run, now = {}, 0
    while len(run) < len(acts):
        free = crew - sum(acts[k][1] for k, (a, b) in run.items() if a <= now < b)
        for k, (d, w, b) in acts.items():
            if k not in run and w <= free and all(x in run and run[x][1] <= now for x in b):
                run[k] = (now, now + d)
                free -= w
        now = min([b for _, b in run.values() if b > now], default=now)
    return run


TANK = {'A': (4, 2, 3000, []), 'B': (6, 4, 2000, ['A']), 'C': (5, 3, 1500, ['A']), 'D': (3, 2, 5000, ['B', 'C'])}
LIGHTS = {'A': (2, []), 'B': (5, ['A']), 'C': (8, ['A']), 'D': (4, ['B']), 'E': (3, ['C', 'D']), 'F': (2, ['D'])}
BRIDGE = {'A': (5, 3, 2000, []), 'B': (7, 5, 3000, ['A']), 'C': (4, 3, 1000, ['A']), 'D': (4, 2, 2500, ['B', 'C'])}
HENS = {'A': (3, 3, []), 'B': (2, 2, []), 'C': (4, 3, []), 'D': (2, 2, ['B']), 'E': (3, 4, ['A'])}


def load(runs, need, days):
    return [sum(need[k] for k, (a, b) in runs.items() if a <= d < b) for d in range(days)]


NEED = {'A': 4, 'B': 3, 'C': 2, 'D': 2, 'E': 3}
EARLY = {'A': (0, 3), 'B': (3, 7), 'C': (7, 9), 'D': (0, 2), 'E': (0, 2)}
SMOOTH = {**EARLY, 'D': (3, 5), 'E': (7, 9)}


def check():
    m1, m2, m3 = P = [Paper(f'old-unilag-systems-engineering/500l/ssg-521-mock-exam-{n}.md') for n in (1, 2, 3)]
    # mock 1
    te = {k: ((a + 4 * m + b) / 6, ((b - a) / 6) ** 2) for k, a, m, b in (('A', 1, 2, 3), ('B', 4, 6, 14), ('C', 2, 3, 4), ('D', 1, 2, 3))}
    assert [te[k][0] for k in 'ABCD'] == [2, 7, 3, 2]
    r, T = cpm({'A': (2, []), 'B': (7, ['A']), 'C': (3, ['A']), 'D': (2, ['B', 'C'])})
    var = sum(te[k][1] for k in 'ABD')
    assert T == 11 and abs(var - 3) < 1e-12 and round(3 / math.sqrt(3), 2) == 1.73 and round(phi(1.73), 4) == 0.9582
    m1.has('2a', 7, 11), m1.has('2b', '1.73', '0.9582')
    assert [(16000 - 10000) / 2, (24000 - 20000) / 2, (15000 - 12000) / 2, 5000] == [v[2] for v in TANK.values()]
    c = cheapest(TANK)
    total = {d: 50000 + c[d] + 4000 * d for d in c}
    assert [total[d] for d in range(13, 7, -1)] == [102000, 100000, 99000, 98000, 97500, 98500] and min(total, key=total.get) == 9, total
    m1.has('3a', 102000, 3000, 2000, 1500, 5000), m1.has('3b', *[total[d] for d in range(8, 14)])
    m1.has('4a', f'{80 * 1.6 ** .6:.1f}'), m1.has('4b', 106 * 150 / 120), m1.has('4c', f'{200 * .8 ** 3:.1f}')
    e, z = load(EARLY, NEED, 9), load(SMOOTH, NEED, 9)
    assert e == [9, 9, 4, 3, 3, 3, 3, 2, 2] and z == [4, 4, 4, 5, 5, 3, 3, 5, 5] and sum(e) == sum(z) == 38
    lows = min(max(load({**EARLY, 'D': (d, d + 2), 'E': (k, k + 2)}, NEED, 9)) for d in range(6) for k in range(8))
    assert lows == 5
    m1.has('5a', 38, 9), m1.has('5b', 5)
    m1.has('6a', '-300000', '-150000', '0.8', f'{1200 / 1350:.2f}')
    # mock 2
    r, T = cpm(LIGHTS)
    assert T == 14 and r == {'A': (0, 2, 0, 2), 'B': (2, 7, 2, 7), 'C': (2, 10, 3, 11), 'D': (7, 11, 7, 11), 'E': (11, 14, 11, 14), 'F': (11, 13, 12, 14)}
    for k, v in r.items():
        assert f'| {k} | {LIGHTS[k][0]} | ' + ' | '.join(map(str, v)) in m2['2a'], k
    m2.has('3a', 280, 54, 36)
    sc = [round((p + 2 * a) / c, 2) for p, a, c in ((.7, 9, 5), (.9, 6, 3), (.4, 20, 10), (.8, 7, 4))]
    assert sc == [3.74, 4.3, 4.04, 3.7]
    m2.has('4a', *sc)
    e3 = [(a + 4 * m + b) / 6 for a, m, b in ((200, 260, 380), (90, 120, 150), (40, 50, 60))]
    assert e3 == [270, 120, 50]
    sd = math.sqrt(30 ** 2 + 10 ** 2 + (20 / 6) ** 2)
    assert round(sd, 1) == 31.8 and round(40 / sd, 2) == 1.26 and round(phi(1.26), 4) == .8962
    m2.has('5a', 440, *map(int, e3)), m2.has('5b', '31.8', '1.26', '0.8962')
    # mock 3
    assert round(1 - phi(1), 4) == .1587 and round(phi(1.64), 2) == .95 and round(phi(2), 4) == .9772 and round(phi(1.5), 4) == .9332
    m3.has('2a', '0.1587'), m3.has('2b', '34.92', 35), m3.has('2c', f'{.9772 ** 2:.4f}')
    b = brooks(HENS, 5)
    assert b == {'A': (0, 3), 'B': (0, 2), 'C': (3, 7), 'D': (2, 4), 'E': (7, 10)}, b
    assert load(b, {k: v[1] for k, v in HENS.items()}, 10) == [5] * 4 + [3] * 3 + [4] * 3
    assert cpm({k: (v[0], v[2]) for k, v in HENS.items()})[1] == 6
    m3.has('3a', 10), m3.has('3c', 4)
    assert cpm({k: (v[0], v[3]) for k, v in BRIDGE.items()})[1] == 16 and cheapest(BRIDGE)[13] == 6500
    m3.has('4a', 16, 6500), m3.has('4b', 2500), m3.has('4c', '0.75', '33.75')
    assert 1200 + 450 + 600 + 150 == 2400
    m3.has('5a', 2400000, 2640000), m3.has('5b', 15)
    assert cpm({'A': (3, []), 'B': (4, ['A']), 'C': (5, ['A']), 'D': (3, ['B', 'C'])})[1] == 11
    m3.has('6b', 10, 11, 1)
    return P, total, e, z


def box(s, x, y, t, fill=SKY, w=150, h=36):
    s.rect(x - w / 2, y - h / 2, w, h, fill, INK, 1.6)
    s.t(x, y + 5, t, size=13.5)


def draw(total, early, smooth):
    network('ssg521-m1-network.svg', OUT, 'The borehole network', {'A': (90, 115, 'A: 2'), 'B': (300, 60, 'B: 7'), 'C': (300, 170, 'C: 3'), 'D': (510, 115, 'D: 2')},
            [('A', 'B'), ('A', 'C'), ('B', 'D'), ('C', 'D')], 'ABD')
    s = Pic(620, 330, 'Total cost against duration')
    p = axes(s, 90, 265, 480, 205, (7.5, 13.5), (97, 103), range(8, 14), range(97, 104), 'duration (days)', 'total cost (thousand naira)')
    pts = [p(d, total[d] / 1000) for d in range(8, 14)]
    s.path('M ' + ' L '.join('%.1f %.1f' % q for q in pts), BLUE, 2.6)
    for q in pts:
        s.circle(*q, 5, BLUE)
    s.circle(*pts[1], 7, RED), s.t(pts[1][0], pts[1][1] - 60, 'best: 9 days, 97,500', RED), arrow(s, pts[1][0], pts[1][1] - 52, pts[1][0], pts[1][1] - 10, RED, 1.8)
    s.save('ssg521-m1-crash.svg', OUT)
    s = Pic(680, 290, 'Workers each day before and after smoothing')
    bars(s, 45, 235, 270, 180, early, 9, ORANGE, head='before: peak 9'), bars(s, 385, 235, 270, 180, smooth, 9, GREEN, head='after: peak 5')
    s.save('ssg521-m1-smooth.svg', OUT)
    s = Pic(520, 330, 'The triple constraint')
    s.poly([(260, 45), (90, 275), (430, 275)], SKY)
    s.t(145, 150, 'scope', RED, 17), s.t(375, 150, 'time', RED, 17), s.t(260, 302, 'cost', RED, 17), s.t(260, 205, 'quality', GREEN, 17)
    s.save('ssg521-m2-triangle.svg', OUT)
    r, T = cpm(LIGHTS)
    gantt('ssg521-m2-gantt.svg', OUT, 'The street-light plan', [(k, v[0], v[1]) for k, v in r.items()], T, 'ABDE', {k: v[3] for k, v in r.items()})
    s = Pic(640, 350, 'Fault tree for a clinic power cut')
    for a, b in (((300, 48), (300, 80)), ((300, 110), (150, 152)), ((300, 110), (450, 152)), ((450, 188), (450, 225)), ((450, 255), (350, 297)), ((450, 255), (540, 297))):
        s.line(*a, *b, INK, 1.8)
    box(s, 300, 30, 'No power at all', '#fee2e2'), box(s, 150, 170, 'Solar fails'), box(s, 450, 170, 'Generator fails')
    box(s, 345, 315, 'No fuel'), box(s, 540, 315, 'Does not start')
    for y, x, t in ((95, 300, 'AND'), (240, 450, 'OR')):
        s.rect(x - 32, y - 15, 64, 30, '#fde68a', INK, 1.8), s.t(x, y + 5, t)
    s.save('ssg521-m2-fault-tree.svg', OUT)
    s = Pic(660, 300, 'Level of activity of the five process groups')
    x0, y0 = 50, 250
    s.line(x0, y0, 620, y0, INK, 1.8), s.line(x0, y0, x0, 30, INK, 1.8), s.t(335, 282, 'time, from start to end', GREY, 13), s.t(x0 + 4, 22, 'level of activity', GREY, 13, 'start')
    for mu, sd, h, c, t, lx, ly in ((.05, .035, 60, GREY, 'Initiating', 66, 178), (.24, .11, 115, BLUE, 'Planning', 165, 122), (.55, .16, 190, RED, 'Executing', 365, 50), (.5, .3, 45, GREEN, 'Monitoring and controlling', 372, 232), (.95, .035, 60, ORANGE, 'Closing', 590, 178)):
        s.path('M ' + ' L '.join(f'{x0 + 560 * i / 150:.1f} {y0 - h * math.exp(-((i / 150 - mu) / sd) ** 2 / 2):.1f}' for i in range(151)), c, 2.6)
        s.t(lx + (18 if t == 'Initiating' else 0), ly, t, c)
    s.save('ssg521-m3-groups.svg', OUT)
    s = Pic(560, 290, 'Workers busy each day with a crew of five')
    bars(s, 60, 235, 440, 180, [5] * 4 + [3] * 3 + [4] * 3, 6, BLUE, 5, 'workers busy (5 at most)')
    s.save('ssg521-m3-brooks.svg', OUT)


if __name__ == '__main__':
    P, total, early, smooth = check()
    draw(total, early, smooth)
    drawn(P)
