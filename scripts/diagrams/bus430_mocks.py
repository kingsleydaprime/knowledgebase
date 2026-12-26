"""Check the three BUS 430 mock exams (Management for Engineers), then draw their pictures.

    python3 scripts/diagrams/bus430_mocks.py

Run from the vault root. Papers: old-unilag-systems-engineering/500l/bus-430-mock-exam-1.md to -3.md. Each answer is worked out
here on its own, then looked for in the solution. Output: planning-and-scheduling/images/bus430-*.svg.
"""
import math

from mock_kit import BLUE, GREEN, GREY, INK, RED, SKY, Paper, Pic, arrow, cpm, drawn, earned, gantt, lp, network, pairs, pert, phi, power_grid, region, table, tree  # noqa: E402

OUT = 'planning-and-scheduling/images'

CLINIC = {'A': (3, []), 'B': (5, ['A']), 'C': (10, ['A']), 'D': (8, ['B']), 'E': (4, ['C', 'D']), 'F': (2, ['E'])}
LIBRARY = {'A': (4, []), 'B': (6, ['A']), 'C': (3, ['A']), 'D': (5, ['B']), 'E': (7, ['C']), 'F': (3, ['D', 'E']), 'G': (2, ['E'])}


def check():
    m1, m2, m3 = P = [Paper(f'old-unilag-systems-engineering/500l/bus-430-mock-exam-{n}.md') for n in (1, 2, 3)]
    # mock 1
    assert cpm(CLINIC)[1] == 22 and cpm({**CLINIC, 'C': (15, ['A'])})[1] == 24
    table(m1, '2a', CLINIC), m1.has('2a', 22), m1.has('2c', 24)
    m1.has('3b', f'{.6 * 5 - .4:.1f}', f'{.9 * 2.5 + .1:.2f}', '0.25')
    assert lp([(2, 3, 24), (1, 1, 10)], (3, 4)) == ((6, 4), 34)
    m1.has('4b', 34, 30, 32)
    m1.has('5a', *earned(8, 7.2, 7.5))
    assert pairs(10) - pairs(6) == 30
    m1.has('6a', 15, 45, 30), m1.has('6b', 95 + 24)
    # mock 2
    assert 1200 + 3600 + 5400 + 800 + 300 + 200 == 11500
    m2.has('1b', 4800, 6200, 500, 11500)
    te = pert((('A', 2, 4, 6), ('B', 6, 9, 18), ('C', 3, 5, 7), ('D', 4, 7, 10)))
    assert [te[k][0] for k in 'ABCD'] == [4, 10, 5, 7]
    var = sum(te[k][1] for k in 'ABD')
    z = 3 / math.sqrt(var)
    assert round(z, 2) == 1.29 and round(phi(1.29), 4) == .9015
    m2.has('2a', 21, 16), m2.has('2b', f'{var:.4f}', '1.29', '0.9015')
    cost = {(1, 1): 2, (1, 2): 4, (1, 3): 5, (2, 1): 3, (2, 2): 1, (2, 3): 6}
    p, q = {(1, 1): 30, (1, 2): 30, (2, 2): 15, (2, 3): 25}, {(1, 1): 30, (1, 2): 5, (1, 3): 25, (2, 2): 40}
    for plan in (p, q):
        assert [sum(v for k, v in plan.items() if k[0] == i) for i in (1, 2)] == [60, 40] and [sum(v for k, v in plan.items() if k[1] == j) for j in (1, 2, 3)] == [30, 45, 25]
    cp, cq = (sum(cost[k] * v for k, v in x.items()) for x in (p, q))
    least = min(2 * a + 4 * b + 5 * (60 - a - b) + 3 * (30 - a) + (45 - b) + 6 * (a + b - 35) for a in range(31) for b in range(46) if 35 <= a + b <= 60)
    assert least == cq
    m2.has('3b', cp, cq, cp - cq)
    m2.has('4b', 5 * 4 * 10000 + 40000, f'{600000 / 240000:g}'), m2.has('5b', 3 * 400000, 3 * 400000 - 900000)
    m2.has('6b', *earned(4, 4.8, 5))
    # mock 3
    r, T = cpm(LIBRARY)
    assert T == 18 and r['F'][0] == 15 and min(r['F'][0], r['G'][0]) - r['E'][1] == 0 and r['E'][3] - r['E'][1] == 1
    table(m3, '2a', LIBRARY), m3.has('2a', 18), m3.has('2b', 1, 0)
    assert lp([(4, 2, 24), (2, 4, 24)], (20, 25), True) == ((4, 4), 180)
    m3.has('3b', 180, 300, 240)
    m3.has('4c', *earned(5, 5, 6.25)), m3.has('5a', f'{6 / 24:g}', f'{18 / 24:g}')
    m3.has('5b', 12000 * 1500, 12000 * 1650, 12000 * 150), m3.has('5c', f'{.02 * 40:g}', f'{1.1 - .8:.1f}')
    m3.has('6b', '1.8', '1.35', '0.36')
    assert abs(.03 * 60 * .75 - 1.35) < 1e-9 and abs(.03 * 60 * .2 - .36) < 1e-9
    return P


def draw():
    power_grid('bus430-m1-grid.svg', OUT, 'Power and interest for the clinic', ('health ministry', 'electricity company', 'mothers', 'the far shop'))
    network('bus430-m1-network.svg', OUT, 'The clinic network', {'A': (60, 115, 'A: 3'), 'B': (190, 60, 'B: 5'), 'C': (260, 170, 'C: 10'), 'D': (330, 60, 'D: 8'), 'E': (470, 115, 'E: 4'), 'F': (600, 115, 'F: 2')},
            [('A', 'B'), ('A', 'C'), ('B', 'D'), ('C', 'E'), ('D', 'E'), ('E', 'F')], 'ABDEF', w=660, size=(84, 44))
    r, T = cpm(CLINIC)
    gantt('bus430-m1-gantt.svg', OUT, 'The clinic as a Gantt chart', [(k, v[0], v[1]) for k, v in r.items()], T, 'ABDEF', {k: v[3] for k, v in r.items()})
    region('bus430-m1-lp.svg', OUT, 'The best mix of blocks', [(2, 3, 24), (1, 1, 10)], [('cement', 11, 1.6), ('work', 1.6, 9.4)], (6, 4), (14, 12), xl='x, lots of small blocks', yl='y, lots of big blocks')
    tree('bus430-m1-wbs.svg', OUT, 'Work breakdown structure of the clinic', 'Clinic', [('Site', ['Cleared land', 'Foundation']), ('Building', ['Walls', 'Roof']), ('Equipment', ['Beds', 'Lamps']), ('Handover', ['Final check', 'Keys and papers'])])
    network('bus430-m2-network.svg', OUT, 'The street-light network', {'A': (90, 115, 'A: 4'), 'B': (300, 60, 'B: 10'), 'C': (300, 170, 'C: 5'), 'D': (510, 115, 'D: 7')}, [('A', 'B'), ('A', 'C'), ('B', 'D'), ('C', 'D')], 'ABD')
    network('bus430-m3-network.svg', OUT, 'The library network', {'A': (60, 115, 'A: 4'), 'B': (200, 60, 'B: 6'), 'C': (200, 170, 'C: 3'), 'D': (350, 60, 'D: 5'), 'E': (350, 170, 'E: 7'), 'F': (510, 60, 'F: 3'), 'G': (510, 170, 'G: 2')},
            [('A', 'B'), ('A', 'C'), ('B', 'D'), ('C', 'E'), ('D', 'F'), ('E', 'F'), ('E', 'G')], 'ABDF', size=(84, 44))
    region('bus430-m3-lp.svg', OUT, 'The cheapest lorry trips', [(4, 2, 24), (2, 4, 24)], [('sand', 1.2, 7), ('gravel', 9.2, .6)], (4, 4), (14, 14), atleast=True, xl='x, trips of lorry X', yl='y, trips of lorry Y')
    s = Pic(620, 250, 'Four tasks and the end of day 6')
    x, k = 60, 53
    for d in range(11):
        s.line(x + d * k, 14, x + d * k, 180, '#cbd2d9', 1), s.text(x + d * k, 200, d, size=13)
    for i, (n, a, b, done) in enumerate((('A', 0, 3, 1), ('B', 2, 6, .5), ('C', 5, 9, .25), ('D', 8, 10, 0))):
        y = 22 + 40 * i
        s.t(36, y + 19, n), s.rect(x + a * k, y, (b - a) * k, 26, '#ffffff', RED if n == 'B' else BLUE, 2)
        if done:
            s.rect(x + a * k, y, (b - a) * k * done, 26, RED if n == 'B' else BLUE)
    s.line(x + 6 * k, 8, x + 6 * k, 186, INK, 2.4, '6 4'), s.t(330, 236, 'day (filled = work done)', GREY, 13), s.t(x + 6 * k + 8, 176, 'end of day 6', INK, 13, 'start')
    s.save('bus430-m3-gantt.svg', OUT)
    s = Pic(700, 220, 'The communication process')
    for cx, t in ((90, 'sender'), (350, 'channel'), (610, 'receiver')):
        s.rect(cx - 72, 74, 144, 50, SKY, INK, 2), s.t(cx, 105, t, size=16)
    arrow(s, 164, 99, 274, 99, INK, 2.6), arrow(s, 424, 99, 534, 99, INK, 2.6), s.t(219, 90, 'message', size=14), s.t(479, 90, 'message', size=14)
    arrow(s, 350, 32, 350, 70, RED, 2.8), s.t(350, 24, 'noise', RED, 16)
    s.path('M 610 126 L 610 178 L 90 178 L 90 134', GREEN, 2.6), arrow(s, 90, 146, 90, 128, GREEN, 2.6), s.t(350, 202, 'feedback', GREEN, 16)
    s.save('bus430-m3-message.svg', OUT)


if __name__ == '__main__':
    P = check()
    draw()
    drawn(P)
