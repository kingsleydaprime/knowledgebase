"""Check every number and mark in the three MEG 111 mock exams, then draw their pictures.

    python3 scripts/diagrams/meg111_mocks.py

Run from the vault root. Papers: old-unilag-systems-engineering/100l/meg-111-mock-exam-1.md to -3.md. Every answer is
worked out here on its own, then looked for in the solution. Output: meg111-*.svg in the workshop subject's images folder;
the other pictures in the papers come from workshop_hand.py.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ssg141_mocks as base  # noqa: E402
from lab_100 import GREEN, GREY, INK, ORANGE, RED, near, rad, shown, sin  # noqa: E402
from ssg141_mocks import has  # noqa: E402
from svgkit import Svg  # noqa: E402
from workshop import OUT, STEEL, dim, poly  # noqa: E402
from workshop_hand import bars, grain, micro, sine, slips, stack, vernier  # noqa: E402

W = 'workshop-practice/'
TOPICS = tuple(W + n for n in ('07-', '08-', '15-', '09-', '10-'))
paper = lambda n: base.paper(n, 'meg-111', TOPICS)  # noqa: E731


def holes(name, length, end, n):
    step = (length - 2 * end) / (n - 1)
    at = [end + step * i for i in range(n)]
    s = Svg(700, 180, f'{n} equally spaced holes')
    X = lambda v: 50 + 600 * v / length  # noqa: E731
    s.rect(50, 60, 600, 46, STEEL, INK, 1.6), s.line(50, 46, 50, 160, RED, 3.4)
    for v in at:
        s.circle(X(v), 83, 10, '#ffffff', INK), s.line(X(v), 60, X(v), 124, GREY, 1.2, '4 3'), s.text(X(v), 142, f'{v:g}', size=15, weight='700')
    for a, b in zip(at, at[1:] + [length]):
        dim(s, X(a), 48, X(b), 48, f'{b - a:g}')
    s.text(350, 168, 'distances from the datum, in mm', size=13.5), s.save(name, OUT)
    return at


def m1():
    p = paper(1)
    near(4 * 3, 12), near(3 * 5, 15), has(p['1a'], '12', '15', '2', 'guard, oil, bin'), has(p['1b'], 'carbon dioxide')
    near(47 + 31 * .02, 47.62), near(47.62 - .04, 47.58), assert_(47.58 < 47.60), has(p['2b'], '0.02 mm', '47.62 mm', '47.58 mm', 'Yes')
    near(6.5 + .41, 6.91), has(p['3a'], '0.01 mm', '6.91 mm', '6.41 mm', 'ratchet'), near(1.005 + 1.38 + 5 + 50, 57.385), has(p['3b'], '57.385 mm')
    shown(5 / 25.4 * 18, '3.5'), has(p['4a'], '3.5', 'yes', 'forward')
    assert_(holes('meg111-m1-holes.svg', 250, 25, 5) == [25, 75, 125, 175, 225]), has(p['4b'], '50 mm', '25, 75, 125, 175 and 225 mm', 'centre punch')
    has(p['5a'], 'three-square', 'safe edge'), shown(3600 / 704, '5.1'), near(3600 - 5 * 704, 80), has(p['6b'], '5 shelves', '80 mm', 'cross-cut saw', 'Across')
    bars('meg111-m1-risk.svg', 'Three risk scores', (('loose guard', 15, RED), ('oil on the floor', 12, ORANGE), ('bin lid', 2, GREEN)), '')
    assert_(vernier('meg111-m1-vernier.svg', 47.62, 50, 49, 45, 99, 10) == 31)
    s = Svg(460, 200, 'A micrometer at 6.91 mm')
    assert_(micro(s, 80, 80, 6.91, '6.5 + 0.41 = 6.91 mm') == 41), s.save('meg111-m1-micro.svg', OUT)
    slips('meg111-m1-stack.svg', (50, 5, 1.38, 1.005), 3)
    s, k = Svg(700, 140, 'Shelves from a board'), 640 / 3600
    for i in range(5):
        grain(s, 30 + 704 * k * i, 40, 700 * k - 1, 46, 3), s.text(30 + 704 * k * i + 62, 69, '700', size=15, weight='700')
    s.rect(30 + 3520 * k, 40, 80 * k, 46, '#e5e7eb', INK), s.text(650, 108, '80 left', size=13.5, weight='700'), s.text(300, 108, 'a cut of 4 mm after each shelf', size=13.5), dim(s, 30, 28, 670, 28, '3600 mm'), s.save('meg111-m1-board.svg', OUT)


def m2():
    p = paper(2)
    near(8 / 2 ** 5 * 60, 15), has(p['1b'], '15 minutes', 'twice', 'mains')
    near(3 + .48, 3.48), near(.5 + .39, .89), near(3.48 + .02, 3.5), near(.89 + .02, .91), has(p['2b'], '3.48 mm', '0.89 mm', '3.50 mm', '0.91 mm')
    near(27 + 9 - 3, 33), near(41 + 9 + 3 - 1, 52), shown(64 + 20 / 60, '64.33'), has(p['3a'], '33°', '52°', '64.33')
    shown(250 * sin(rad(12)), '51.978'), near(1.008 + 1.47 + 9.5 + 40, 51.978), has(p['3b'], '51.978 mm', '1.008', '1.47', '9.5')
    near(3 * .5, 1.5), has(p['4a'], 'try square', 'dividers', 'odd-leg calipers', 'centre punch', '1.5 mm')
    shown(3 / 25.4 * 24, '2.8'), shown(3 / 25.4 * 32, '3.8'), shown(3 * 25.4 / 18, '4.2'), has(p['4b'], '2.8', '3.8', '32 TPI', '4.2 mm')
    has(p['5a'], 'Taper, second, plug', '60°'), shown(44 / 3, '14.7'), near((44 - 16) / 2, 14), assert_(min((10, 12, 16, 20), key=lambda c: abs(c - 44 / 3)) == 16), has(p['6b'], '14.7 mm', '16 mm', '14 mm')
    s = Svg(680, 200, 'Two micrometer readings')
    assert_(micro(s, 30, 80, 3.48, 'wire: 3 + 0.48 = 3.48 mm') == 48 and micro(s, 370, 80, .89, 'sheet: 0.5 + 0.39 = 0.89 mm') == 39), s.save('meg111-m2-micro.svg', OUT)
    s = Svg(720, 320, 'Two built angles')
    near(stack(s, 30, 270, 260, (27, '27°'), [(9, '+9°'), (-3, '−3°')], '27° + 9° − 3° = 33°'), 33), near(stack(s, 390, 270, 260, (41, '41°'), [(9, '+9°'), (3, '+3°'), (-1, '−1°')], '41° + 9° + 3° − 1° = 52°'), 52), s.save('meg111-m2-wedges.svg', OUT)
    sine('meg111-m2-sine.svg', 250, 12, 'h = 51.978 mm', 1.5, 'θ = 12°. Stack: 1.008 + 1.47 + 9.5 + 40')


def m3():
    p = paper(3)
    has(p['1a'], 'Heat, fuel and oxygen'), near(4 * 5, 20), near(2 * 5, 10), has(p['1b'], '20', '10', 'engineering control', 'administrative control')
    near(1 - 24 / 25, .04), near(15 + 19 * .04, 15.76), near(15.76 + .04, 15.8), has(p['2a'], '0.04 mm', '15.76 mm', '−0.04 mm', '15.80 mm')
    has(p['2b'], 'steel tape', 'vernier caliper', 'micrometer', 'vernier bevel protractor'), near(1.006 + 1.49 + 2 + 70, 74.496), has(p['3a'], '74.496 mm')
    near(11 * .01, .11), has(p['3b'], '0.11 mm', 'No', '55°'), has(p['4b'], 'file card')
    assert_(holes('meg111-m3-holes.svg', 320, 35, 6) == [35, 85, 135, 185, 235, 285]), near(5 * .4, 2), has(p['5b'], '50 mm', '35, 85, 135, 185, 235 and 285 mm', '2.0 mm')
    shown(5 / sin(rad(25)), '11.8'), shown(math.degrees(math.asin(5 / 8)), '38.7'), has(p['6b'], '11.8 mm', '38.7', 'needs grinding')
    bars('meg111-m3-risk.svg', 'A saw before and after', (('open saw', 20, RED), ('guard, push stick', 10, ORANGE)), '')
    assert_(vernier('meg111-m3-vernier.svg', 15.76, 25, 24, 12, 42, 5) == 19), slips('meg111-m3-stack.svg', (70, 2, 1.49, 1.006), 2.4)
    s = Svg(680, 230, 'Two slopes on a 5 mm chisel')
    for x, L, t, c in ((30, 5 / sin(rad(25)), '25°: good', GREEN), (390, 8, '38.7°: too blunt', RED)):
        b = math.sqrt(L * L - 25) * 20
        poly(s, [(x, 170), (x + b, 70), (x + 270, 70), (x + 270, 170)], STEEL), s.line(x, 170, x + b, 70, c, 4), dim(s, x + 250, 72, x + 250, 168, ''), s.text(x + 242, 128, '5 mm', size=13.5, color=GREEN, anchor='end', weight='700'), s.text(x + b / 2 - 8, 104, f'{L:.3g} mm', size=14, anchor='end', color=c, weight='700'), s.text(x + 130, 206, t, size=15.5, color=c, weight='700')
    s.save('meg111-m3-chisel.svg', OUT)


def assert_(ok):
    assert ok


if __name__ == '__main__':
    for f in (m1, m2, m3):
        f()
    print(f'MEG 111 mocks: marks add up, {base.FOUND} answers found, every topic in every paper')
