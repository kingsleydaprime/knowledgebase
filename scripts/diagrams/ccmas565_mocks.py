"""Check the three LAG-SSG 565 mock exams (Techniques of Planning and Scheduling), then draw their pictures.

    python3 scripts/diagrams/ccmas565_mocks.py

Run from the vault root. Papers: unilag-ccmas-systems-engineering/500l/lag-ssg-565-mock-exam-1.md to -3.md. Each answer is worked
out again here and then looked for in the solution. Output: planning-and-scheduling/images/lag565-*.svg.
"""
import math

from calculus_117 import arrow
from critical_resource import busy, bursts, chart, clash, crd, merges, rows, times
from mock_kit import BLUE, GREEN, INK, ORANGE, RED, SKY, Paper, Pic, axes, bars, cpm, curve, drawn, earned, gantt, network, pert, phi, table, tree

OUT = 'planning-and-scheduling/images'
WIFI = {'A': (2, ''), 'B': (5, 'A'), 'C': (4, 'A'), 'D': (3, 'A'), 'E': (2, 'BC'), 'F': (3, 'D'), 'G': (2, 'EF')}
JETTY = {'A': (3, ''), 'B': (4, 'A'), 'C': (6, 'A'), 'D': (5, 'B'), 'E': (2, 'C'), 'F': (3, 'DE')}
HALL = {'S': ('Kemi', 'Sweep hall', 1, []), 'C': ('Uche', 'Carry chairs', 3, ['S']), 'L': ('Kemi', 'Hang lights', 2, ['S']),
        'D': ('Uche', 'Set sound', 2, ['L', 'C']), 'T': ('Tola', 'Test sound', 1, ['D'])}
SHOP = {'B': ('Musa', 'Lay blocks', 4, []), 'M': ('Ife', 'Make doors', 3, []), 'P': ('Musa', 'Plaster', 3, ['B']),
        'F': ('Ife', 'Fit doors', 1, ['B', 'M']), 'Z': ('Zara', 'Paint', 2, ['P', 'F']), 'W': ('Musa', 'Build fence', 2, ['P'])}
SIGN = {'A': (4, 2, 3000, ''), 'B': (6, 3, 2000, 'A'), 'C': (5, 4, 2500, 'A'), 'D': (3, 3, None, 'BC')}


def scan(first):
    d = {'RP': ('Nurse P', 'Register', 1, []), 'RQ': ('Nurse Q', 'Register', 2, [])}
    p, q = ('SP', ('Machine', 'Scan P', 4, ['RP'] + ['SQ'] * (first == 'Q'))), ('SQ', ('Machine', 'Scan Q', 2, ['RQ'] + ['SP'] * (first == 'P')))
    d.update([p, q] if first == 'P' else [q, p])
    return {**d, 'AP': ('Nurse P', 'Advise', 2, ['SP']), 'AQ': ('Nurse Q', 'Advise', 5, ['SQ'])}


def cheapest(acts, normal, site):
    """Least total cost for each duration, by trying every mix of crashed days."""
    from itertools import product
    best = {}
    for cut in product(*(range(n - c + 1) for n, c, _, _ in acts.values())):
        T = cpm({k: (v[0] - x, v[3]) for (k, v), x in zip(acts.items(), cut)})[1]
        cost = normal + T * site + sum(x * (v[2] or 0) for v, x in zip(acts.values(), cut))
        best[T] = min(best.get(T, 1e9), cost)
    return best


def check():
    m1, m2, m3 = P = [Paper(f'unilag-ccmas-systems-engineering/500l/lag-ssg-565-mock-exam-{n}.md') for n in (1, 2, 3)]
    # mock 1
    for lag, T in ((2, 13), (0, 11)):
        b = 3 + lag
        c = b + 1
        d = max(b + 4, c + 5)
        assert d + 2 == T
    m1.has('2a', '13 days'), m1.has('2c', '11 days')
    table(m1, '3a', WIFI)
    assert cpm(WIFI)[1] == 11 and cpm({**WIFI, 'D': (6, 'A')})[1] == 13
    m1.has('3a', '11 days'), m1.has('3b', '13 days')
    clash(HALL), clash(SHOP), clash(scan('P')), clash(scan('Q'))
    assert times(HALL)[1] == 7 and merges(HALL) == ['D'] and bursts(HALL) == ['S']
    for d, p, k in ((HALL, m1, '4b'), (SHOP, m3, '3a')):
        for r in rows(d):
            assert r in p[k], r
    m1.has('4b', '7 hours')
    J = pert([('a', 1, 4, 13), ('b', 2, 5, 14), ('c', 3, 6, 9)])
    te, v = (sum(x[i] for x in J.values()) for i in (0, 1))
    assert (te, v) == (17, 9) and round(phi((20 - te) / v ** .5), 4) == .8413
    m1.has('5a', '17', '9', '84%'), m1.has('5b', f'₦{8000 / 2:,.0f}', '₦3,000', f'₦{2000 / 2:,.0f}', f'₦{3500 - 3000}')
    s = next(x / 100 for x in range(1000) if all(x / 100 + n / 3 >= n / 2 + 1 - 1e-9 for n in range(1, 13)))
    assert s == 3
    m1.has('6a', '6 days', '3'), m1.has('6b', '₦40,000', '1.1')
    assert earned(400, 440, 400) == ['40', '40', '1.1', '1.1']
    # mock 2
    parts = (60 + 15, 180 + 25, 120 + 40)
    m2.has('1a', *(f'₦{x},000' for x in parts), f'₦{sum(parts)},000')
    best = cheapest(SIGN, 36000, 4000)
    assert [best[t] for t in (13, 12, 11, 10, 9)] == [88000, 86000, 85000, 84000, 84500] and min(best.values()) == 84000
    m2.has('2a', '13 days', '₦88,000'), m2.has('2b', *(f'{best[t]:,}' for t in (12, 11, 10, 9)), '10 days')
    m2.has('3a', *(f"{times(scan(x))[1]} hours" for x in 'PQ'))
    assert busy(scan('Q'))['Machine'] == 6
    acts = {'A': (3, ''), 'B': (4, ''), 'C': (5, 'A'), 'D': (2, 'AB'), 'E': (1, 'CD')}
    E, T = cpm(acts)
    m2.has('4c', f'{T} days', f'{E["B"][2]} days')
    day = lambda s: [2 * (d < 5) + 3 * (s <= d < s + 3) + (d >= 5) for d in range(8)]  # noqa: E731
    assert day(0) == [5, 5, 5, 2, 2, 1, 1, 1] and sum(day(0)) == 22 and min(range(6), key=lambda s: max(day(s))) == 5 and day(5) == [2] * 5 + [4] * 3
    m2.has('5a', '5 painters', '22'), m2.has('5b', '4 painters', '2, 2, 2, 2, 2, 4, 4, 4')
    assert cpm({'1': (1, ''), '2': (3, '1'), '3': (2, '1'), '4': (1, '23')})[1] == 5
    m2.has('6c', f'₦{.8 * 250000:,.0f}', f'₦{.8 * 250000 / 1.25:,.0f}')
    # mock 3
    assert (6 + 4 * 8.5 + 20) / 6 == 10
    m3.has('1a', '8.5 days'), m3.has('1b', f'{14 / 6:.2f} days', f'{(14 / 6) ** 2:.2f}')
    X = pert([('X', 8, 10, 12), ('Y', 4, 9, 20)])
    assert X['X'][0] == X['Y'][0] == 10
    m3.has('1c', *(f'{X[k][1] ** .5:.2f}' for k in 'XY'))
    b = max(0 + 2, 6 + 2 - 5)
    assert (b, b + 5, b + 5 + 1, b + 5 + 1 + 2) == (3, 8, 9, 11)
    assert times(SHOP)[1] == 9 and busy(SHOP)['Musa'] == 9
    first = {'W': ('Musa', 'Build fence', 2, []), **{k: v for k, v in SHOP.items() if k != 'W'}, 'B': ('Musa', 'Lay blocks', 4, ['W'])}
    assert times(first)[1] == 11
    m3.has('3b', '11 days', '2'), table(m3, '4b', JETTY)
    assert cpm(JETTY)[1] == 15 and cpm({**JETTY, 'C': (8, 'A')})[1] == 16
    use = [3 * (d < 2) + 2 * (2 <= d < 5) + 2 * (2 <= d < 4) + 4 * (d == 5) for d in range(6)]
    assert use == [3, 3, 4, 4, 2, 4] and sum(use) == 20 and cpm({'A': (2, ''), 'B': (3, ''), 'C': (2, 'A'), 'D': (1, 'BC')})[1] == 5
    m3.has('5a', '6 days', '5 days'), m3.has('5c', '4 worker-days', f'{4 / 24:.0%}')
    m3.has('6a', f'{30 / 6:g} stalls'), m3.has('6b', '₦500', '₦8,000')
    return P


def pictures():
    tree('lag565-m1-wbs.svg', OUT, 'Work breakdown structure for 40 gowns', '40 gowns', [('Materials', ['Buy cloth', 'Buy zips']), ('Gowns', ['Cut cloth', 'Sew gowns']), ('Handover', ['Pack gowns', 'Deliver gowns'])])
    gantt('lag565-m1-floor.svg', OUT, 'The shop floor', [('A', 0, 3), ('B', 5, 9), ('C', 6, 11), ('D', 11, 13)], 13)
    network('lag565-m1-wifi.svg', OUT, 'The Wi-Fi network', {'A': (70, 120, 'A: 2'), 'B': (225, 45, 'B: 5'), 'C': (225, 120, 'C: 4'), 'D': (225, 195, 'D: 3'), 'E': (390, 80, 'E: 2'), 'F': (390, 195, 'F: 3'), 'G': (550, 120, 'G: 2')},
            [(a, b) for b, (_, v) in WIFI.items() for a in v], 'ABEG', h=236)
    crd('lag565-m1-hall.svg', 'The hall as a critical resource diagram', HALL, {'S': (90, 130), 'C': (270, 60), 'L': (270, 200), 'D': (460, 130), 'T': (650, 130)}, [('C', 'D')], show=False, w=740, h=280, out=OUT, unit='hours')
    s = Pic(560, 350, 'Painters and electricians in 12 classrooms')
    P = axes(s, 60, 290, 460, 240, (0, 8), (0, 12), range(9), range(0, 13, 2), 'day', 'rooms finished')
    s.line(*P(0, 0), *P(6, 12), BLUE, 3), s.line(*P(3, 0), *P(7, 12), ORANGE, 3)
    s.t(P(2.3, 7)[0], P(0, 7)[1], 'painters', BLUE, 15), s.t(P(5.6, 5)[0], P(0, 5)[1], 'electricians', ORANGE, 15, 'start')
    s.save('lag565-m1-lob.svg', OUT)

    s = Pic(560, 350, 'Total cost against duration')
    pts = [(13, 88), (12, 86), (11, 85), (10, 84), (9, 84.5)]
    P = axes(s, 70, 290, 450, 240, (8, 14), (82, 90), range(8, 15), range(82, 91, 2), 'project days', 'total cost (thousand ₦)')
    s.path('M ' + ' L '.join('%.1f %.1f' % P(*p) for p in pts), ORANGE, 3)
    for p in pts:
        s.circle(*P(*p), 5, GREEN if p[0] == 10 else ORANGE)
    s.t(P(10, 0)[0], P(0, 84)[1] + 26, 'best: 10 days', GREEN, 15)
    s.save('lag565-m2-cost.svg', OUT)
    chart('lag565-m2-scan.svg', 'One machine for two villages', [('Village Q first: 10 hours', scan('Q'))], 10, 'hour', out=OUT)

    s = Pic(620, 280, 'The studio as an arrow diagram')
    at = {1: (50, 130), 2: (220, 55), 3: (220, 215), 4: (400, 130), 5: (560, 130)}

    def go(a, b, lab, lx, ly, c=INK, w=2):
        (x1, y1), (x2, y2) = at[a], at[b]
        n = math.hypot(x2 - x1, y2 - y1)
        ux, uy = (x2 - x1) / n, (y2 - y1) / n
        p, q = (x1 + 20 * ux, y1 + 20 * uy), (x2 - 22 * ux, y2 - 22 * uy)
        if lab == 'dummy':
            s.line(*p, q[0], q[1] - 14, c, w, '6 5'), arrow(s, q[0], q[1] - 14, *q, c, w)
        else:
            arrow(s, *p, *q, c, w)
        s.t(lx, ly, lab, c, 15)
    go(1, 2, 'A: 3', 120, 78, RED, 3), go(1, 3, 'B: 4', 118, 196), go(2, 3, 'dummy', 256, 140), go(2, 4, 'C: 5', 322, 78, RED, 3), go(3, 4, 'D: 2', 326, 196), go(4, 5, 'E: 1', 480, 118, RED, 3)
    for k, (x, y) in at.items():
        s.circle(x, y, 20, SKY, INK), s.t(x, y + 5, k)
    s.save('lag565-m2-aoa.svg', OUT)
    s = Pic(560, 290, 'Painters each day, with the side panel at the end')
    bars(s, 50, 235, 480, 175, [2] * 5 + [4] * 3, 5, head='painters each day')
    s.save('lag565-m2-mural.svg', OUT)

    s = Pic(560, 330, 'Two suppliers with the same expected time')
    P = axes(s, 40, 270, 490, 215, (0, 20), (0, .65), range(0, 21, 2), [], 'days')

    def pert_curve(a, m, b):
        p, q, n = 1 + 4 * (m - a) / (b - a), 1 + 4 * (b - m) / (b - a), b - a
        k = math.gamma(p + q) / math.gamma(p) / math.gamma(q) / n
        return lambda x: k * max(0, (x - a) / n) ** (p - 1) * max(0, (b - x) / n) ** (q - 1)
    curve(s, P, pert_curve(8, 10, 12), 8, 12, GREEN), curve(s, P, pert_curve(4, 9, 20), 4, 20, RED)
    s.line(*P(10, 0), *P(10, .6), INK, 1.8, '6 4')
    s.t(P(11.6, 0)[0], P(0, .45)[1], 'X: 8 to 12 days', GREEN, 15, 'start'), s.t(P(14.4, 0)[0], P(0, .1)[1], 'Y: 4 to 20 days', RED, 15, 'start')
    s.save('lag565-m3-spread.svg', OUT)
    gantt('lag565-m3-drain.svg', OUT, 'The drain', [('Dig', 0, 6), ('Pipes', 3, 8), ('Cover', 9, 11)], 11)
    crd('lag565-m3-shop.svg', 'The small shop as a critical resource diagram', SHOP, {'B': (90, 70), 'M': (90, 210), 'P': (290, 70), 'F': (290, 210), 'Z': (500, 210), 'W': (500, 70)}, [('P', 'W')], w=600, out=OUT)
    network('lag565-m3-jetty.svg', OUT, 'The jetty network', {'A': (70, 115, 'A: 3'), 'B': (220, 50, 'B: 4'), 'C': (220, 180, 'C: 6'), 'D': (385, 50, 'D: 5'), 'E': (385, 180, 'E: 2'), 'F': (550, 115, 'F: 3')},
            [(a, b) for b, (_, v) in JETTY.items() for a in v], 'ABDF')
    s = Pic(560, 290, 'Workers busy on each day')
    bars(s, 50, 235, 480, 175, [3, 3, 4, 4, 2, 4], 5, limit=4, head='workers each day (limit 4)')
    s.save('lag565-m3-crew.svg', OUT)


if __name__ == '__main__':
    papers = check()
    pictures()
    drawn(papers)
