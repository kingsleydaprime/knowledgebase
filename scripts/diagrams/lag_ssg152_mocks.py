"""Check every number and mark in the three LAG-SSG 152 mock exams, then draw their pictures.

    python3 scripts/diagrams/lag_ssg152_mocks.py

Run from the vault root. Papers: unilag-ccmas-systems-engineering/100l/lag-ssg-152-mock-exam-1.md to -3.md. Every sum is
worked out here on its own, then looked for in the solution. Output: systems-engineering/images/ssg152-*.svg.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ssg141_mocks as base  # noqa: E402
from ssg141_mocks import has  # noqa: E402
from svgkit import Svg  # noqa: E402
from systems_engineering_100 import BLUE, GREEN, GREY, INK, ORANGE, OUT, PALE, RED, arrow, box, links, pair, parallel, ready, series  # noqa: E402

TOPICS = ('01-what-systems', '06-the-lifecycle', '04-problem-definition', '05-requirements', '07-architecture', '10-mbse', '08-trade',
          '11-risk', '13-software', '09-verification', '14-specialty', '15-systems-of-systems')


def paper(n):
    return base.paper(n, 'lag-ssg-152', TOPICS, 'unilag-ccmas')


def total(weights, scores):
    assert abs(sum(weights) - 1) < 1e-9
    return sum(w * s for w, s in zip(weights, scores))


def mock1():
    p = paper(1)
    A, B, C = (8, 5, 6), (6, 9, 5), (9, 8, 9)
    one, two = (.4, .35, .25), (.5, .25, .25)
    a, b, a2, b2 = total(one, A), total(one, B), total(two, A), total(two, B)
    assert b > a and a2 > b2 and total(one, C) > b                       # C would have won without the filter
    has(p['4a'], *[f'{v:.2f}' for v in (a, b, a2, b2)], 'B wins', 'A wins')
    r = [8 * 3 * 7, 5 * 6 * 2, 7 * 4 * 3]
    assert max(r) == r[0]
    has(p['4b'], *r)
    assert 60 - (20 + 1 + 30) == 9 and 60 - (30 + 1 + 30) == -1 and round((40 - 32) * 5 / 9) == 4
    has(p['5a'], '9 s', '1 s too long')
    has(p['6a'], f'{series(.96, .9, .95):.3f}', f'{parallel(.9, .9):.2f}', f'{series(.96, parallel(.9, .9), .95):.3f}')
    has(p['6c'], links(7), '7')


def mock2():
    p = paper(2)
    has(p['1b'], links(8), '8')
    g, s = (lambda w: total((w, 1 - w), (8, 5))), (lambda w: total((w, 1 - w), (4, 9)))
    has(p['5b'], f'{g(.3):.1f}', f'{s(.3):.1f}', '0.5')
    assert abs(g(.5) - s(.5)) < 1e-9 and s(.49) > g(.49) and g(.51) > s(.51)
    gen = 1 - series(.9, .95)
    has(p['6a'], f'{gen:.3f}', f'{.2 * gen:.3f}')
    avg = 54000 / (30 * 60)
    need = math.ceil(4 * avg / 25)
    assert (4 * avg / 25, need, math.ceil(avg / 25)) == (4.8, 5, 2)
    has(p['6b'], f'{avg:.0f}', f'{4 * avg:.0f}', f'{need + 1} computers')
    has(p['6c'], f'{ready(290, 10):.3f}', f'{ready(290, 3):.3f}')


def mock3():
    p = paper(3)
    gen, sun = 400000 + 5 * 360000 - 50000, 1500000 + 5 * 40000 + 30000 - 200000
    assert gen - sun == 620000
    has(p['1c'], gen, sun, 'Solar')
    done = 10 + 12 + 14
    speed = done / 3
    left = (84 - done) / speed
    has(p['6b'], f'{speed:.0f}', 84 - done, f'{left:.0f}', f'{(3 + left) * 3:.0f}')


# ------------------------------------------------------------------ pictures
def tree(s, x, y, kids, col=GREY, down=26):
    """Lines from (x, y) to the top of each kid, with square corners."""
    ky = kids[0][1]
    s.line(x, y, x, ky - down, color=col, width=2), s.line(min(k[0] for k in kids), ky - down, max(k[0] for k in kids), ky - down, color=col, width=2)
    for kx, _ in kids:
        s.line(kx, ky - down, kx, ky, color=col, width=2)


def draw():
    s = Svg(700, 360, 'The V-model')
    left, right = ('Needs', 'System requirements', 'Architecture', 'Parts'), ('Use it for real', 'Test the whole system', 'Join and test', 'Test each part')
    w = 170
    for k, (a, b) in enumerate(zip(left, right)):
        x, y = 15 + 42 * k, 20 + 68 * k
        s.line(x + w, y + 22, 700 - x - w, y + 22, color=GREY, dash='6 5')
        box(s, x, y, w, 44, a, BLUE), box(s, 700 - x - w, y, w, 44, b, GREEN)
        if k < 3:
            arrow(s, x + 85, y + 44, x + 105, y + 67, BLUE), arrow(s, 700 - x - 105, y + 67, 700 - x - 85, y + 44, GREEN)
    box(s, 275, 300, 150, 44, 'Build', ORANGE)
    arrow(s, 226, 268, 272, 315, BLUE), arrow(s, 428, 315, 474, 268, GREEN)
    s.save('ssg152-m1-v.svg', OUT)

    s = Svg(680, 270, 'What a vaccine fridge does')
    F = (('Collect energy', 'solar panel'), ('Store energy', 'battery'), ('Take heat out', 'cooler'), ('Warn the nurse', 'alarm'))
    X = [90 + 167 * k for k in range(4)]
    tree(s, 340, 62, [(x, 115) for x in X])
    box(s, 235, 15, 210, 47, 'Keep vaccines cold', GREEN)
    for x, (f, part) in zip(X, F):
        s.line(x, 162, x, 205, color=GREY, width=2, dash='5 4')
        box(s, x - 75, 115, 150, 47, f, BLUE), box(s, x - 60, 205, 120, 42, part, ORANGE)
    s.save('ssg152-m1-functions.svg', OUT)

    s = Svg(700, 190, 'The fridge with two batteries')
    s.line(15, 95, 235, 95, width=2.5), s.line(420, 95, 600, 95, width=2.5)
    box(s, 50, 65, 130, 60, 'Solar panel\n0.96', ORANGE), pair(s, 235, 420, 95, ['Battery\n0.90', 'Battery\n0.90'], w=115)
    box(s, 455, 65, 115, 60, 'Cooler\n0.95', BLUE), s.text(610, 101, '= 0.903', size=18, color=GREEN, anchor='start', weight='700')
    s.save('ssg152-m1-fridge.svg', OUT)

    s = Svg(640, 340, 'The N-squared diagram of a tank that fills itself')
    names = ('Sensor', 'Controller', 'Pump', 'Phone app')
    cells = {(0, 1): 'water level', (1, 2): 'start or stop', (1, 3): 'water level', (2, 1): 'running or not', (3, 1): 'start by hand'}
    assert (sum(r == 1 for r, _ in cells), sum(c == 1 for _, c in cells)) == (2, 3)
    for r in range(4):
        for c in range(4):
            x, y = 95 + 132 * c, 45 + 70 * r
            col = GREEN if r == c else BLUE
            s.rect(x, y, 128, 66, PALE[col] if r == c or (r, c) in cells else '#ffffff', stroke=col if r == c or (r, c) in cells else '#cbd5e1', width=1.8)
            s.text(x + 64, y + 38, names[r] if r == c else cells.get((r, c), ''), weight='700' if r == c else 'normal')
    s.text(48, 185, 'row', weight='600'), s.text(48, 203, 'sends', weight='600'), s.text(359, 28, 'column receives', weight='600')
    s.save('ssg152-m2-n2.svg', OUT)

    s = Svg(560, 300, 'Where the winner changes')
    X, Y = lambda w: 60 + 400 * w, lambda v: 290 - 27 * v  # noqa: E731
    for v in (4, 5, 6, 7, 8, 9):
        s.line(60, Y(v), 460, Y(v), color='#e5e7eb'), s.text(50, Y(v) + 5, v, anchor='end', size=12)
    for w in (0, .25, .5, .75, 1):
        s.text(X(w), 226, f'{w:g}', size=12)
    s.line(60, 208, 460, 208), s.line(60, 208, 60, 30), s.text(260, 252, 'weight of low cost, w'), s.text(60, 20, 'score', size=12)
    s.line(X(0), Y(5), X(1), Y(8), color=ORANGE, width=3), s.line(X(0), Y(9), X(1), Y(4), color=BLUE, width=3)
    s.line(X(.5), Y(6.5), X(.5), 208, color=RED, dash='6 5', width=2), s.circle(X(.5), Y(6.5), 6, RED)
    s.text(X(1) + 8, Y(8) + 5, 'generator', color=ORANGE, anchor='start', weight='700'), s.text(X(1) + 8, Y(4) + 5, 'solar', color=BLUE, anchor='start', weight='700')
    s.text(X(.2), 285, 'solar wins', color=BLUE, weight='700'), s.text(X(.8), 285, 'generator wins', color=ORANGE, weight='700')
    s.save('ssg152-m2-flip.svg', OUT)

    s = Svg(620, 390, 'A fault tree for a clinic')
    tree(s, 300, 100, [(150, 165), (430, 165)], INK), tree(s, 430, 255, [(320, 320), (520, 320)], INK)
    box(s, 200, 10, 200, 46, 'The clinic goes dark', RED), box(s, 60, 165, 180, 60, 'Public supply fails\n0.20', GREY), box(s, 340, 165, 180, 60, 'Generator fails\n0.145', ORANGE)
    box(s, 250, 320, 140, 56, 'No fuel\n0.10', GREY), box(s, 450, 320, 140, 56, "Won't start\n0.05", GREY)
    for x, y1, y2, t in ((300, 56, 88, 'AND'), (430, 225, 249, 'OR')):
        s.line(x, y1, x, y2 + 10, width=2), s.rect(x - 28, y2 - 14, 56, 28, INK), s.text(x, y2 + 5, t, color='#ffffff', weight='700')
    s.save('ssg152-m2-fault.svg', OUT)

    s = Svg(660, 190, 'The whole cost over 5 years')
    k = 410 / 2.2e6
    for y, lab, parts in ((35, 'Generator', ((400000, BLUE), (1800000, ORANGE), (0, RED))), (100, 'Solar', ((1500000, BLUE), (200000, ORANGE), (30000, RED)))):
        x = 110
        s.text(100, y + 25, lab, anchor='end', weight='700')
        for v, col in parts:
            s.rect(x, y, v * k, 38, col, opacity=.8)
            x += v * k
        s.text(x + 9, y + 25, f'₦{sum(v for v, _ in parts):,}', anchor='start', weight='700')
    for x, t, col in ((130, 'buying', BLUE), (250, 'running', ORANGE), (380, 'disposal', RED)):
        s.rect(x, 160, 15, 15, col, opacity=.8), s.text(x + 22, 172, t, anchor='start')
    s.text(480, 172, '(before selling it at the end)', size=12, anchor='start', color=GREY)
    s.save('ssg152-m3-cost.svg', OUT)

    s = Svg(580, 300, 'Points left after each cycle')
    X, Y = lambda c: 60 + 60 * c, lambda v: 250 - 2.4 * v  # noqa: E731
    for v in (20, 40, 60, 80):
        s.line(60, Y(v), 490, Y(v), color='#e5e7eb'), s.text(50, Y(v) + 5, v, anchor='end', size=12)
    for c in range(8):
        s.text(X(c), 268, c, size=12)
    s.line(60, 250, 490, 250), s.line(60, 250, 60, 30), s.text(270, 290, 'cycles finished'), s.text(60, 20, 'points left', size=12)
    pts = [84, 74, 62, 48, 36, 24, 12, 0]
    for c in range(7):
        s.line(X(c), Y(pts[c]), X(c + 1), Y(pts[c + 1]), color=BLUE if c < 3 else GREY, width=3, dash=None if c < 3 else '7 6')
    for c, v in enumerate(pts):
        s.circle(X(c), Y(v), 5, BLUE if c < 3.5 else GREY)
        if c < 4:
            s.text(X(c) + 9, Y(v) - 9, v, anchor='start', weight='700', color=BLUE)
    s.text(X(5.3), Y(35), '12 each cycle', color=GREY, weight='700', anchor='start')
    s.save('ssg152-m3-cycles.svg', OUT)


if __name__ == '__main__':
    mock1(), mock2(), mock3()
    draw()
    print(f'LAG-SSG 152 mocks: marks add up, {base.FOUND} answers found, every topic in every paper')
