"""Check the three GET 501 mock exams (Engineering Project Management), then draw their pictures.

    python3 scripts/diagrams/get501_mocks.py

Run from the vault root. Papers: unilag-ccmas-systems-engineering/500l/get-501-mock-exam-1.md to -3.md. Each answer is worked out
here on its own, then looked for in the solution. Output: planning-and-scheduling/images/get501-*.svg.
"""
import math

from mock_kit import GREEN, INK, RED, SKY, Paper, Pic, cpm, drawn, earned, gantt, lp, network, pairs, pert, phi, power_grid, region, table, tree  # noqa: E402

OUT = 'planning-and-scheduling/images'

JETTY = {'A': (5, []), 'B': (7, ['A']), 'C': (4, ['A']), 'D': (6, ['B', 'C']), 'E': (8, ['C']), 'F': (3, ['D', 'E'])}


def check():
    m1, m2, m3 = P = [Paper(f'unilag-ccmas-systems-engineering/500l/get-501-mock-exam-{n}.md') for n in (1, 2, 3)]
    # mock 1
    te = pert((('A', 1, 3, 5), ('B', 4, 5, 12), ('C', 6, 8, 16), ('D', 2, 4, 6), ('E', 2, 3, 4)))
    assert [te[k][0] for k in 'ABCDE'] == [3, 6, 9, 4, 3] and [round(te[k][1], 4) for k in 'ABDE'] == [.4444, 1.7778, .4444, .1111]
    r, T = cpm({'A': (3, []), 'B': (6, ['A']), 'C': (9, ['A']), 'D': (4, ['B']), 'E': (3, ['C', 'D'])})
    assert T == 16 and r['C'][2] - r['C'][0] == 1 and round(2 / math.sqrt(sum(te[k][1] for k in 'ABDE')), 2) == 1.2 and round(phi(1.2), 4) == .8849
    m1.has('2a', 16, 15), m1.has('2b', '1.20', '0.8849')
    assert lp([(1, 2, 16), (3, 2, 24)], (5, 4)) == ((4, 6), 44)
    m1.has('3b', 44, 40, 32), m1.has('3c', 5 + 2 * 3, 3 * 5 + 2 * 3, 5, 3)
    m1.has('4b', 620000 * 5, 620000 * 5 - 900000)
    assert (.6 * 20, .45 * 20) == (12, 9)
    m1.has('5a', 12, 9, *earned(12, 9, 10)), m1.has('6b', 72, 72 * 3000)
    assert round(.05 * 2400) - round(.02 * 2400) == 72
    # mock 2
    m2.has('1b', 15, 5, 1, 21)
    assert cpm(JETTY)[1] == 21 and cpm({**JETTY, 'E': (11, ['C'])})[1] == 23
    table(m2, '2a', JETTY), m2.has('2a', 21), m2.has('2c', 23)
    p, q = 3 * 50 + 4 * 10 + 2 * 40, 3 * 10 + 5 * 40 + 4 * 50
    assert min(3 * a + 5 * b + 4 * (60 - a) + 2 * (40 - b) for a in range(51) for b in range(41) if a + b <= 50 and 100 - a - b <= 70) == p
    m2.has('3b', p, q, q - p, (q - p) * 10000), m2.has('3c', 60, 50, 20)
    m2.has('4b', f'{-.2 * 2 + .5 * 6 + .3 * 4:.1f}', f'{.2 * 3 + .5 * 5 + .3 * 3:g}')
    full = 3200000 + 4 * 450000
    m2.has('5a', full, 5500000 - full), m2.has('5c', pairs(9)), m2.has('6b', 194 + 2 + 45 + 9)
    # mock 3
    te = pert((('A', 2, 3, 4), ('B', 3, 6, 9), ('C', 5, 8, 17), ('D', 3, 4, 11)))
    var = sum(te[k][1] for k in 'ACD')
    z = (15 - 17) / math.sqrt(var)
    assert [te[k][0] for k in 'ABCD'] == [3, 6, 9, 5] and round(z, 2) == -.82 and round(phi(.82), 4) == .7939
    m3.has('2a', 14, 17, f'{var:.4f}'), m3.has('2b', '-0.82', '0.2061')
    assert lp([(3, 1, 12), (1, 2, 14)], (4, 6), True) == ((2, 6), 44)
    m3.has('3b', 44, 72, 56)
    m3.has('4b', 4 * 350000, 4 * 350000 - 950000), m3.has('4c', 6, 3)
    m3.has('5a', *earned(10, 9, 9)[2:], *earned(10, 11, 12.5)[2:]), m3.has('5b', 12)
    assert pairs(15) / pairs(7) == 5
    m3.has('6b', pairs(7), pairs(15), 5)
    return P


def draw():
    network('get501-m1-network.svg', OUT, 'The cold-room network', {'A': (70, 115, 'A: 3'), 'B': (230, 60, 'B: 6'), 'C': (310, 170, 'C: 9'), 'D': (390, 60, 'D: 4'), 'E': (550, 115, 'E: 3')}, [('A', 'B'), ('A', 'C'), ('B', 'D'), ('C', 'E'), ('D', 'E')], 'ABDE', size=(90, 44))
    region('get501-m1-lp.svg', OUT, 'The best mix of boxes', [(1, 2, 16), (3, 2, 24)], [('packing time', 13, 3), ('space', 2.4, 10.6)], (4, 6), (18, 13), xl='x, small boxes an hour', yl='y, tall boxes an hour')
    power_grid('get501-m1-grid.svg', OUT, 'Power and interest for the cold room', ('the bank', 'food safety agency', 'the farmers', 'the far school'))
    tree('get501-m2-wbs.svg', OUT, 'Work breakdown structure of the jetty', 'Ferry jetty', [('River works', ['Piles', 'Deck']), ('Waiting hall', ['Roof', 'Seats']), ('Safety', ['Rails', 'Life jackets'])])
    network('get501-m2-network.svg', OUT, 'The jetty network', {'A': (70, 115, 'A: 5'), 'B': (230, 60, 'B: 7'), 'C': (230, 170, 'C: 4'), 'D': (400, 60, 'D: 6'), 'E': (400, 170, 'E: 8'), 'F': (560, 115, 'F: 3')},
            [('A', 'B'), ('A', 'C'), ('B', 'D'), ('C', 'D'), ('C', 'E'), ('D', 'F'), ('E', 'F')], 'ABDF', size=(90, 44))
    r, T = cpm(JETTY)
    gantt('get501-m2-gantt.svg', OUT, 'The jetty as a Gantt chart', [(k, v[0], v[1]) for k, v in r.items()], T, 'ABDF', {k: v[3] for k, v in r.items()})
    network('get501-m3-network.svg', OUT, 'The solar roof network', {'A': (90, 115, 'A: 3'), 'B': (300, 60, 'B: 6'), 'C': (300, 170, 'C: 9'), 'D': (510, 115, 'D: 5')}, [('A', 'B'), ('A', 'C'), ('B', 'D'), ('C', 'D')], 'ACD')
    region('get501-m3-lp.svg', OUT, 'The cheapest trips', [(3, 1, 12), (1, 2, 14)], [('batteries', 1.1, 2.6), ('crates', 9, .8)], (2, 6), (16, 14), atleast=True, xl='x, trips of the van', yl='y, trips of the pickup')
    s = Pic(520, 320, 'The three objectives of a project')
    s.poly([(260, 50), (100, 270), (420, 270)], SKY)
    s.t(260, 34, 'quality', GREEN, 18), s.t(88, 296, 'time', RED, 18), s.t(432, 296, 'cost', INK, 18), s.t(260, 200, 'pull one corner,', size=15), s.t(260, 222, 'and the others move', size=15)
    s.save('get501-m3-triangle.svg', OUT)


if __name__ == '__main__':
    P = check()
    draw()
    drawn(P)
