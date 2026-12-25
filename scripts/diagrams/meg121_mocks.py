"""Check every number and mark in the three MEG 121 mock exams, then draw their pictures.

    python3 scripts/diagrams/meg121_mocks.py

Run from the vault root. Papers: old-unilag-systems-engineering/100l/meg-121-mock-exam-1.md to -3.md. Every answer is
worked out here on its own, then looked for in the solution. Output: meg121-*.svg in the workshop subject's images folder;
the other pictures in the papers come from workshop.py.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ssg141_mocks as base  # noqa: E402
from lab_100 import BLUE, GREEN, GREY, INK, PI, RED, near, rad, shown  # noqa: E402
from ssg141_mocks import has  # noqa: E402
from svgkit import Svg  # noqa: E402
from workshop import BA, HOT, OUT, dim, poly, rpm  # noqa: E402

W = 'workshop-practice/'
TOPICS = tuple(W + n for n in ('11-', '12-', '13-', '14-', '06-'))
paper = lambda n: base.paper(n, 'meg-121', TOPICS)  # noqa: E731
edge = lambda D, N: PI * D * N / 60000  # noqa: E731


def strip(name, parts, total):
    """A flat strip: straight parts in blue, bends in orange."""
    s = Svg(560, 140, 'A flat strip')
    k, x = 480 / sum(parts), 40
    for w in parts:
        bend = w < 10
        s.rect(x, 50, w * k, 30, HOT if bend else '#bfdbfe', INK, 1.4), s.text(x + w * k / 2, 42 if bend else 70, f'{w:g}', size=14, weight='700')
        x += w * k
    dim(s, 40, 100, 520, 100, f'{total} mm', off=26), s.save(name, OUT)


def m1():
    p = paper(1)
    near(50 * 120, 6000), near(6000 / 400, 15), near(6300 / 7, 900), has(p['1b'], '6000 litres', '15 hours', '900 litres', 'safe')
    h = 5 * math.tan(rad(30))
    shown(h, '2.89'), shown(2 * h, '5.77'), shown(5 * h, '14.43'), shown(PI * 9 / 4, '7.07'), shown(5 * h * 400 / (PI * 9 / 4), '817'), has(p['2a'], '817 mm', 'second')
    has(p['2b'], 'Lack of penetration', 'Undercut', 'Porosity', 'oxygen first')
    shown(rpm(25, 40), '199'), near((40 - 34) / 2 / 1.5, 2), near(150 / (.25 * 200), 3), has(p['3b'], '199 rev/min', '2 cuts', '6 minutes')
    near(.1 * 10 * 120, 120), near(360 / 120, 3), near(40 / 16, 2.5), has(p['4b'], '120 mm/min', '3 minutes', '2.5', '2 full turns and 9 holes')
    b = BA(90, 2, .4, 2)
    shown(b, '4.40'), shown(92 + b, '96.4'), has(p['5a'], '96.4 mm'), strip('meg121-m1-strip.svg', (56, 4.4, 36), '96.4')
    shown(PI * 10 * 3 * 350, '32987'), near(10 + 2 * .05 * 3, 10.3), has(p['5b'], '33 kN', '10.3 mm')
    s, k = Svg(480, 270, 'A V groove'), 30
    w = h * k
    poly(s, [(40, 70), (240 - w, 70), (240, 70 + 5 * k), (40, 70 + 5 * k)]), poly(s, [(440, 70), (240 + w, 70), (240, 70 + 5 * k), (440, 70 + 5 * k)])
    poly(s, [(240 - w, 70), (240 + w, 70), (240, 70 + 5 * k)], HOT), s.line(240, 70, 240, 220, INK, 1.4, '5 4')
    dim(s, 240 - w, 52, 240 + w, 52, '5.77 mm'), dim(s, 60, 72, 60, 218, '5 mm'), s.text(228, 150, '30°', size=13, anchor='end', weight='700'), s.text(252, 150, '30°', size=13, anchor='start', weight='700')
    s.text(240, 250, 'area = 14.4 mm²', size=14, weight='700'), s.save('meg121-m1-v.svg', OUT)


def m2():
    p = paper(2)
    has(p['1a'], 'oxidising'), has(p['1b'], 'dissolved in acetone', 'left-handed')
    near(900 / 75, 12), near(350 * 12 / 60, 70), shown(PI * 2.5 ** 2 / 4, '4.91'), shown(3600 / (PI * 2.5 ** 2 / 4), '733'), has(p['2b'], '12 minutes', '70 litres', '733 mm')
    near(12 - 1.75, 10.25), shown(rpm(75, 12), '1989'), near(34 / (.2 * 1700) * 60, 6), has(p['3b'], '10.25 mm', '1989 rev/min', '1700', '6 seconds')
    shown(edge(250, 2800), '36.7'), shown(60000 * 35 / (PI * 250), '2674'), has(p['4b'], '36.7 m/s', 'not safe', '2674 rev/min')
    b = BA(90, 1, .4, 1)
    shown(b, '2.20'), shown(102 + 2 * b, '106.4'), has(p['5a'], '106.4 mm'), strip('meg121-m2-strip.svg', (28, 2.2, 46, 2.2, 28), '106.4')
    has(p['5b'], 'Springback', 'inside')
    near(320 * 240 - 4 * 1600, 70400), shown(35.2 * 7.85, '276'), has(p['6b'], r'320 \times 240', '276 g', 'hem')
    s = Svg(460, 320, 'The blank of a tray')
    x, y, c, a, d = 40, 40, 40, 320, 240
    for i, j in ((0, 0), (a - c, 0), (0, d - c), (a - c, d - c)):
        s.rect(x + i, y + j, c, c, '#fee2e2', RED), s.text(x + i + c / 2, y + j + 24, 'cut', size=12, color=RED)
    poly(s, [(x + i, y + j) for i, j in ((c, 0), (a - c, 0), (a - c, c), (a, c), (a, d - c), (a - c, d - c), (a - c, d), (c, d), (c, d - c), (0, d - c), (0, c), (c, c))])
    s.path(f'M {x + c} {y + c} L {x + a - c} {y + c} L {x + a - c} {y + d - c} L {x + c} {y + d - c} Z', INK, 1.4, dash='5 4'), s.text(x + a / 2, y + d / 2 + 5, '240 × 160', size=15, weight='700')
    dim(s, x, 26, x + a, 26, '320 mm'), dim(s, x + a + 14, y, x + a + 14, y + d, '240 mm'), s.save('meg121-m2-tray.svg', OUT)


def m3():
    p = paper(3)
    near(2.5 * 240, 600), near(600 - 240, 360), near(40 * 30 / 240, 5), has(p['1b'], '240 litres', '360 litres', '5 hours')
    has(p['2a'], 'Leftward', 'Rightward'), near(800 * 12e-6 * 300, 2.88), has(p['2b'], '2.88 mm', 'filler')
    shown(math.degrees(math.atan(12 / 300)), '2.29'), has(p['3a'], '2.29', 'together', 'alone')
    shown(rpm(25, 80), '99'), shown(PI * 80 * 155 / 1000, '39'), assert_ratio(39 / 25), has(p['3b'], '99 rev/min', '39 m/min', 'hot')
    has(p['4b'], 'lathe', 'milling machine', 'surface grinder', 'jigsaw', 'drilling machine', 'CNC machine', 'angle grinder')
    near(80 * 1.5 * 300, 36000), near(30000 / (80 * 300), 1.25), has(p['5b'], '36 kN', '1.25 mm')
    b = BA(60, 4, .4, 2)
    shown(b, '5.03'), shown(75 + b, '80.0'), assert_strips(250 / (75 + b)), has(p['6a'], '5.03 mm', '80.0 mm', '3'), strip('meg121-m3-strip.svg', (40, 5.03, 35), '80.0')
    shown(edge(125, 10000), '65'), shown(60000 * 80 / (PI * 10000), '153'), has(p['6b'], '65 m/s', '153 mm')
    s = Svg(560, 260, 'A taper')
    poly(s, [(90, 45), (450, 68), (450, 182), (90, 205)]), s.line(60, 125, 480, 125, GREY, 1.2, '10 4 2 4'), s.line(90, 68, 450, 68, INK, 1.4, '5 4'), s.line(90, 45, 90, 68, RED, 3)
    s.text(97, 64, '6', size=14, color=RED, anchor='start', weight='700'), s.text(270, 86, '150 mm', size=13.5, color=GREEN, weight='700'), s.text(390, 50, 'α = 2.29°', size=13.5, color=BLUE, weight='700')
    dim(s, 74, 47, 74, 203, ''), s.text(66, 144, '60 mm', size=13, color=GREEN, anchor='end', weight='700'), dim(s, 470, 70, 470, 180, '48 mm'), s.text(270, 238, 'one side drops 6 mm in 150 mm', size=13.5, weight='600'), s.save('meg121-m3-taper.svg', OUT)


def assert_ratio(r):
    assert 1.5 < r < 1.6, r


def assert_strips(n):
    assert int(n) == 3, n


if __name__ == '__main__':
    for f in (m1, m2, m3):
        f()
    print(f'MEG 121 mocks: marks add up, {base.FOUND} answers found, every topic in every paper')
