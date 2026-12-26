"""Check the numbers of planning-and-scheduling/44 (critical resource diagramming), then draw its pictures.

    python3 scripts/diagrams/critical_resource.py

Run from the vault root. A diagram is {node: (who, job, time, [nodes before it])} in building order. Arrows that exist only because
one person can't do two jobs at once are listed apart. Output: planning-and-scheduling/images/cr-*.svg.
"""
import re

from calculus_117 import arrow
from mock_kit import BLUE, GREEN, GREY, GRID, INK, ORANGE, RED, SKY, Pic, cpm

OUT = 'planning-and-scheduling/images'
LESSON = 'planning-and-scheduling/44-critical-resource-diagramming.md'

STALL = {'W': ('Bayo', 'Weld frame', 2, []), 'C': ('Ada', 'Make counter', 3, []), 'R': ('Ada', 'Fix roof', 2, ['W', 'C']),
         'L': ('Chidi', 'Wire lights', 1, ['R']), 'P': ('Dele', 'Paint', 2, ['C', 'L'])}
OTHER = {'W': ('Bayo', 'Weld frame', 2, []), 'R': ('Ada', 'Fix roof', 2, ['W']), 'C': ('Ada', 'Make counter', 3, ['R']),
         'L': ('Chidi', 'Wire lights', 1, ['R']), 'P': ('Dele', 'Paint', 2, ['C', 'L'])}
TWO = {**STALL, 'R': ('Emeka', 'Fix roof', 2, ['W'])}
FOOD = {'B': ('Sade', 'Buy food', 2, []), 'W': ('Funke', 'Wash pots', 1, []), 'R': ('Funke', 'Cook rice', 3, ['B', 'W']),
        'M': ('Bola', 'Fry meat', 2, ['B']), 'P': ('Sade', 'Pack', 1, ['R', 'M'])}


def houses(first):
    x = ['XD'] + (['YP'] if first == 'Y' else [])
    y = ['YD'] + (['XP'] if first == 'X' else [])
    d = {'XD': ('Crew X', 'Dig X', 2, []), 'YD': ('Crew Y', 'Dig Y', 3, [])}
    pour = {'XP': ('Mixer', 'Pour X', 3, x), 'YP': ('Mixer', 'Pour Y', 2, y)}
    for k in (('XP', 'YP') if first == 'X' else ('YP', 'XP')):
        d[k] = pour[k]
    return {**d, 'XW': ('Crew X', 'Walls X', 4, ['XP']), 'YW': ('Crew Y', 'Walls Y', 6, ['YP'])}


def times(d):
    return cpm({k: (t, b) for k, (_, _, t, b) in d.items()})


def merges(d):
    return [k for k in d if len(d[k][3]) > 1]


def bursts(d):
    return [k for k in d if sum(k in v[3] for v in d.values()) > 1]


def busy(d):
    """Hours or days worked by each resource."""
    out = {}
    for w, _, t, _ in d.values():
        out[w] = out.get(w, 0) + t
    return out


def clash(d):
    """Nobody may be in two places at once."""
    E = times(d)[0]
    for a in d:
        for b in d:
            if a < b and d[a][0] == d[b][0]:
                assert E[a][1] <= E[b][0] or E[b][1] <= E[a][0], (a, b)


def rows(d):
    """The rows of the times table, as the lesson and the mocks print them."""
    E = times(d)[0]
    for k, (w, j, t, _) in d.items():
        es, ef, ls, lf = E[k]
        yield f'| {w} | {j} | {t} | {es} | {ef} | {ls} | {lf} | ' + (f'**{ls - es}**' if ls == es else str(ls - es)) + ' |'


# ------------------------------------------------------------------ drawings
def crd(name, title, d, at, person=(), show=True, w=760, h=300, out=OUT, unit='days', legend=True):
    """The diagram. at {node: (x, y)}; person = the arrows drawn dashed because one resource does both jobs."""
    s, (E, _) = Pic(w, h, title), times(d)
    bw, bh = 122, 88 if show else 58
    for b, v in d.items():
        for a in v[3]:
            (x1, y1), (x2, y2) = at[a], at[b]
            red = show and E[a][1] == E[b][0] and all(E[k][0] == E[k][2] for k in (a, b))
            c = RED if red else ORANGE if (a, b) in person else INK
            if x1 == x2:
                p, q = (x1, y1 + bh / 2 * (1 if y2 > y1 else -1)), (x2, y2 - (bh / 2 + 2) * (1 if y2 > y1 else -1))
            else:
                p, q = (x1 + bw / 2, y1), (x2 - bw / 2 - 2, y2)
            if (a, b) in person:
                s.line(*p, p[0] + (q[0] - p[0]) * .8, p[1] + (q[1] - p[1]) * .8, c, 2.6, '7 5')
                arrow(s, p[0] + (q[0] - p[0]) * .8, p[1] + (q[1] - p[1]) * .8, *q, c, 2.6)
            else:
                arrow(s, *p, *q, c, 2.8 if red else 1.8)
    for k, (x, y) in at.items():
        who, job, t, _ = d[k]
        crit = show and E[k][0] == E[k][2]
        s.rect(x - bw / 2, y - bh / 2, bw, bh, '#fee2e2' if crit else SKY, RED if crit else INK, 2)
        s.t(x, y - bh / 2 + 22, who, size=16)
        s.text(x, y - bh / 2 + 43, f'{job}: {t}', size=14)
        if show:
            s.text(x, y - bh / 2 + 62, f'ES {E[k][0]}   EF {E[k][1]}', size=13)
            s.text(x, y - bh / 2 + 79, f'LS {E[k][2]}   LF {E[k][3]}', size=13)
    if person and legend:
        s.line(20, h - 16, 62, h - 16, ORANGE, 2.6, '7 5'), s.t(70, h - 11, f'same worker: one job at a time (numbers are {unit})', GREY, 13, 'start')
    s.save(name, out)


def chart(name, title, plans, end, unit='day', w=700, out=OUT, first=96):
    """Resource schedule charts, one row for each resource. plans [(heading, diagram)]."""
    n = sum(len(busy(d)) for _, d in plans)
    s = Pic(w, 30 + 36 * n + 58 * len(plans), title)
    k, y = (w - first - 24) / end, 8
    for head, d in plans:
        E, T = times(d)
        who = list(busy(d))
        s.t(first, y + 16, head, INK, 15, 'start')
        y += 26
        y1 = y + 36 * len(who)
        for i in range(end + 1):
            s.line(first + i * k, y, first + i * k, y1, GRID, 1), s.text(first + i * k, y1 + 16, i, size=12)
        for r, p in enumerate(who):
            s.t(first - 10, y + 36 * r + 23, p, anchor='end')
            for a, (q, job, t, _) in d.items():
                if q == p:
                    c = RED if E[a][0] == E[a][2] else BLUE
                    s.rect(first + E[a][0] * k, y + 36 * r + 5, t * k, 26, c, '#ffffff', 1.5, .8)
                    s.t(first + (E[a][0] + t / 2) * k, y + 36 * r + 23, job if t * k > 8 * len(job) else job.split()[0], '#ffffff', 13)
        s.line(first + T * k, y - 6, first + T * k, y1, GREEN, 2.4, '6 4')
        y = y1 + 32
    s.t(first + end * k / 2, y + 4, unit, GREY, 13)
    s.save(name, out)


def two_ways(name, title, out=OUT):
    s = Pic(700, 236, title)
    for x, head, a, b in ((20, 'Activity on node: the box is a job', ('Make counter', '3 days'), ('Fix roof', '2 days')),
                          (370, 'Resource diagram: the box is a worker', ('Ada', 'Make counter: 3'), ('Ada', 'Fix roof: 2'))):
        s.t(x + 155, 28, head, size=15)
        for i, (p, q) in enumerate((a, b)):
            s.rect(x + 185 * i, 70, 125, 62, SKY, INK, 2), s.t(x + 185 * i + 62, 96, p, size=15), s.text(x + 185 * i + 62, 118, q, size=13)
    s.t(175, 172, 'no arrow: they look free', GREY, 14), s.t(175, 192, 'to happen together', GREY, 14)
    s.line(497, 101, 536, 101, ORANGE, 2.8, '7 5'), arrow(s, 536, 101, 553, 101, ORANGE, 2.8)
    s.t(525, 172, 'the arrow says it: one Ada,', ORANGE, 14), s.t(525, 192, 'one job at a time', ORANGE, 14)
    s.save(name, out)


def kinds(name, title, out=OUT):
    s = Pic(680, 230, title)
    for x, head in ((20, 'Bottleneck node: arrows meet'), (360, 'Burst node: arrows spread')):
        s.t(x + 150, 26, head, size=15)
    for y in (70, 130, 190):
        s.rect(40, y - 18, 80, 36, SKY, INK, 1.8), arrow(s, 120, y, 208, 130 + (y - 130) * .25, INK, 2)
        s.rect(560, y - 18, 80, 36, SKY, INK, 1.8), arrow(s, 470, 130 + (y - 130) * .25, 558, y, INK, 2)
    for x in (210, 380):
        s.rect(x, 105, 90, 50, '#ffedd5', ORANGE, 2.8), s.t(x + 45, 135, 'Ada', size=16)
    s.save(name, out)


def pictures():
    A = {'W': (90, 70), 'C': (90, 210), 'R': (280, 70), 'L': (470, 70), 'P': (660, 210)}
    two_ways('cr-two-ways.svg', 'The same two jobs as an activity diagram and as a critical resource diagram')
    crd('cr-stall.svg', 'The critical resource diagram of the food stall', STALL, A, [('C', 'R')], show=False, h=290)
    kinds('cr-kinds.svg', 'A bottleneck node and a burst node')
    crd('cr-stall-times.svg', 'The food stall with its times and its critical resources', STALL, A, [('C', 'R')])
    chart('cr-stall-chart.svg', 'The resource schedule chart of the food stall', [('Counter first: 8 days', STALL)], 9)
    chart('cr-order.svg', 'Two orders for Ada', [('Counter first: 8 days', STALL), ('Roof first: 9 days', OTHER)], 9)
    H = {'XD': (90, 70), 'YD': (90, 210), 'XP': (330, 70), 'YP': (330, 210), 'XW': (590, 70), 'YW': (590, 210)}
    crd('cr-mixer.svg', 'Two houses and one mixer, with house Y poured first', houses('Y'), H, [('YP', 'XP')], w=700)
    chart('cr-mixer-chart.svg', 'The two orders for the mixer', [('Pour house X first: 13 days', houses('X')), ('Pour house Y first: 12 days', houses('Y'))], 13)
    crd('cr-second.svg', 'The food stall with a second carpenter', TWO, A, (), h=280)
    crd('cr-food.svg', 'Food packs for a party', FOOD, {'B': (90, 70), 'W': (90, 210), 'R': (300, 210), 'M': (300, 70), 'P': (520, 140)}, [('W', 'R')], w=620, unit='hours')


def check():
    t = open(LESSON, encoding='utf-8').read()
    for d in (STALL, OTHER, TWO, FOOD, houses('X'), houses('Y')):
        clash(d)
    for d, T in ((STALL, 8), (OTHER, 9), (TWO, 7), (FOOD, 6), (houses('X'), 13), (houses('Y'), 12)):
        assert times(d)[1] == T, (d, T)
    for d in (STALL, FOOD, houses('Y')):
        for r in rows(d):
            assert r in t, r
    assert merges(STALL) == ['R', 'P'] and bursts(STALL) == ['C']
    assert merges(FOOD) == ['R', 'P'] and bursts(FOOD) == ['B']
    assert times(TWO)[0]['C'] == (0, 3, 2, 5)
    b = busy(STALL)
    assert b['Ada'] / 8 == .625 and b['Bayo'] / 8 == .25 and busy(houses('Y'))['Mixer'] == 5
    used = set(re.findall(r'images/(cr-[\w-]+\.svg)', t))
    made = set(re.findall(r"'(cr-[\w-]+\.svg)'", open(__file__, encoding='utf-8').read()))
    assert used == made, used ^ made


if __name__ == '__main__':
    check()
    pictures()
    print('all numbers agree; pictures drawn')
