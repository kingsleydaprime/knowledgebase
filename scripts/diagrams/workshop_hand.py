"""Check the numbers in the MEG 111 workshop lessons, then draw their pictures.

    python3 scripts/diagrams/workshop_hand.py

Run from the vault root. Lessons: engineering-drawing-and-workshop-practice/07 (safety), 08 and 15 (measuring), 09 (fitting
shop) and 10 (wood shop). Output: engineering-drawing-and-workshop-practice/images/safe-*, meas-*, ang-*, fit-*, wood-*.svg.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lab_100 import BLUE, GREEN, GREY, INK, ORANGE, PI, RED, arrow, cos, near, rad, shown, sin  # noqa: E402
from svgkit import Svg  # noqa: E402
from workshop import BRASS, DARK, HOT, OUT, PALE, STEEL, WOOD, dim, gear, label, poly, turning  # noqa: E402

LIGHT, SKIN, GRAIN = '#f1f5f9', '#c68642', '#b45309'


# ------------------------------------------------------------------ helpers
def hand(s, x, y, k=1.0, side=1):
    """A simple hand; the fingers point to +x (side=1) or -x (side=-1)."""
    s.rect(x - 34 * k if side > 0 else x, y - 13 * k, 34 * k, 26 * k, SKIN, INK, 1.2)
    for i in range(4):
        s.rect(x if side > 0 else x - 20 * k, y - 13 * k + i * 6.6 * k, 20 * k, 5.8 * k, SKIN, INK, 1)


def ticks(s, X, y, a, b, step, small, mid, big, up=True, every=10, size=12, names=True):
    n = round((b - a) / step)
    for i in range(n + 1):
        v = a + i * step
        major = abs(v / every - round(v / every)) < 1e-6
        half = abs(2 * v / every - round(2 * v / every)) < 1e-6
        h = big if major else mid if half else small
        s.line(X(v), y, X(v), y - h if up else y + h, INK, 1.3 if major else 1)
        if major and names:
            s.text(X(v), y - big - 4 if up else y + big + 13, f'{v:g}', size=size)


def vernier(name, value, div, span, lo, hi, every, unit='mm', scale=1.0, per=1):
    """A main scale above and a vernier below, both drawn to size. div divisions of the vernier take up `span` main units."""
    s = Svg(720, 190, f'A vernier scale at {value:g}')
    X = lambda v: 30 + 660 * (v - lo) / (hi - lo)  # noqa: E731
    s.rect(20, 34, 680, 52, LIGHT, DARK), ticks(s, X, 86, lo, hi, 1, 12, 18, 26, every=every)
    lc = per * 1.0 - span / div
    k = round((value - math.floor(value)) / lc)
    end = value + span
    s.rect(X(value) - 8, 86, X(min(end, hi)) - X(value) + 16, 46, PALE, DARK)
    for i in range(div + 1):
        v = value + i * span / div
        if v > hi:
            break
        hit = i == k
        s.line(X(v), 86, X(v), 86 + (24 if i % 5 == 0 else 14), RED if hit else INK, 3 if hit else 1)
        if i % 5 == 0 and i != k:
            s.text(X(v), 124, str(i), size=11)
    v = value + k * span / div
    assert abs(v / per - round(v / per)) < 1e-6, (name, v)
    s.line(X(v), 58, X(v), 86, RED, 3), s.text(X(v), 152, f'line {k} is in line', size=14, color=RED, weight='700')
    arrow(s, X(value), 176, X(value), 136, BLUE, 2), s.text(X(value) + 8, 178, 'zero', size=13.5, color=BLUE, anchor='start', weight='700')
    s.save(name, OUT)
    return k


def micro(s, x0, y0, value, tag=None):
    """A micrometer's sleeve and thimble, drawn to size. Returns nothing; the thimble's edge sits at the reading."""
    k = 20 if value < 12 else 14
    lo = max(0, math.floor(value) - 5)
    X = lambda v: x0 + 20 + (v - lo) * k  # noqa: E731
    e = X(value)
    s.rect(x0, y0 - 38, e - x0, 76, LIGHT, DARK, 1.4), s.line(x0, y0, e, y0, INK, 1.6)
    v = lo
    while v <= value + 1e-9:
        s.line(X(v), y0, X(v), y0 - (18 if v % 5 == 0 else 12), INK, 1.4)
        if v % 5 == 0:
            s.text(X(v), y0 - 22, f'{v:g}', size=12)
        if v + .5 <= value + 1e-9:
            s.line(X(v + .5), y0, X(v + .5), y0 + 12, BLUE, 2)
        v += 1
    half = math.floor(value * 2 + 1e-9) / 2
    line = round((value - half) * 100)
    poly(s, [(e, y0 - 46), (e + 26, y0 - 60), (e + 130, y0 - 60), (e + 130, y0 + 60), (e + 26, y0 + 60), (e, y0 + 46)], STEEL)
    for d in range(-4, 5):
        n = (line + d) % 50
        y = y0 - d * 11
        s.line(e, y, e + (22 if n % 5 == 0 else 13), y, RED if d == 0 else INK, 3 if d == 0 else 1.2)
        if n % 5 == 0 or d == 0:
            s.text(e + 28, y + 4, str(n), size=12, anchor='start', color=RED if d == 0 else INK, weight='700' if d == 0 else 'normal')
    s.text(x0 + 100, y0 + 86, tag or f'{half:g} + {line / 100:g} = {value:g} mm', size=15, weight='700', anchor='middle')
    return line


def bars(name, title, rows, unit, note=None, fmt='{:g}'):
    s = Svg(580, 30 + 42 * len(rows) + (30 if note else 6), title)
    top = max(v for _, v, _ in rows)
    for i, (l, v, c) in enumerate(rows):
        y, w = 18 + 42 * i, 290 * v / top
        s.text(170, y + 19, l, size=14, anchor='end', weight='700'), s.rect(180, y, max(w, 2), 28, c, opacity=.85), s.text(188 + w, y + 19, f'{fmt.format(v)} {unit}', size=14, anchor='start', weight='700')
    if note:
        s.text(290, 40 + 42 * len(rows), note, size=13.5)
    s.save(name, OUT)


# ------------------------------------------------------------------ 07 safety
def safety():
    near(4 * 3, 12), near(2 * 2, 4), near(4 * 5, 20), near(4 * 4, 16), near(2 * 4, 8), near(3 * 5, 15), near(2 * 3, 6)
    safe = lambda L: 8 / 2 ** ((L - 85) / 3)  # noqa: E731
    near(safe(97), .5), near(safe(91), 2), near(safe(94), 1)

    s = Svg(640, 256, 'Hazard and risk')
    for x, guard in ((20, False), (340, True)):
        gear(s, x + 130, 120, 58, 22, STEEL), s.circle(x + 130, 120, 8, INK), s.rect(x + 20, 132, 230, 14, WOOD, INK)
        if guard:
            s.path(f'M {x + 58} 128 A 72 72 0 0 1 {x + 202} 128 Z', ORANGE, 3, '#fed7aa'), s.text(x + 130, 100, 'guard', size=15, weight='700'), hand(s, x + 34, 118, .8)
        else:
            hand(s, x + 50, 118, .8)
        s.text(x + 135, 208, 'hazard: the blade', size=14, weight='600'), s.text(x + 135, 234, 'risk: ' + ('low' if guard else 'high'), size=16, color=GREEN if guard else RED, weight='700')
    s.save('safe-hazard.svg', OUT)

    s = Svg(520, 400, 'Risk scores')
    for a in range(1, 6):
        for b in range(1, 6):
            v = a * b
            c = '#bbf7d0' if v < 5 else '#fef08a' if v < 10 else '#fdba74' if v < 17 else '#f87171'
            x, y = 90 + 80 * (b - 1), 280 - 60 * (a - 1)
            s.rect(x, y, 80, 60, c, '#ffffff', 2), s.text(x + 40, y + (24 if (a, b) in ((4, 3), (2, 2), (4, 5)) else 36), v, size=16, weight='700')
    for a, b, t in ((4, 3, 'offcuts'), (2, 2, 'blunt tool'), (4, 5, 'bare wire')):
        s.rect(92 + 80 * (b - 1), 282 - 60 * (a - 1), 76, 56, 'none', INK, 2.4), s.text(130 + 80 * (b - 1), 326 - 60 * (a - 1), t, size=12.5, weight='700')
    for i in range(1, 6):
        s.text(76, 316 - 60 * (i - 1), i, size=14), s.text(130 + 80 * (i - 1), 358, i, size=14)
    s.text(290, 384, 'severity: how bad', size=14, weight='700'), s.text(12, 28, 'likelihood: how likely', size=14, anchor='start', weight='700'), s.save('safe-matrix.svg', OUT)

    s = Svg(640, 290, 'Five controls')
    for i, (t, u, c) in enumerate((('1. Eliminate', 'remove the hazard', '#86efac'), ('2. Substitute', 'swap it for something safer', '#bbf7d0'), ('3. Engineering', 'put a barrier: guard, extractor', '#fef08a'), ('4. Administrative', 'training, signs, rules', '#fed7aa'), ('5. PPE', 'goggles, gloves, boots', '#fecaca'))):
        w = 520 - 56 * i
        s.rect(90 + 28 * i, 16 + 52 * i, w, 44, c, INK, 1.2), s.text(350, 34 + 52 * i, t, size=15, weight='700'), s.text(350, 52 + 52 * i, u, size=13)
    arrow(s, 40, 40, 40, 250, INK, 2.4), s.text(40, 26, 'strongest', size=13, weight='700'), s.text(42, 272, 'weakest', size=13, weight='700'), s.save('safe-ladder.svg', OUT)
    bars('safe-ex2.svg', 'Risk before and after', (('open wheel', 16, RED), ('guard and shield', 8, '#eab308')), '', 'the severity stays at 4; only the likelihood falls')

    s = Svg(520, 440, 'Protective clothing')
    s.path('M 226 70 A 34 34 0 0 1 294 70 Z', INK, 1.4, BRASS), s.rect(218, 68, 84, 7, BRASS, INK), s.circle(260, 92, 28, SKIN, INK)
    s.rect(236, 80, 48, 14, '#bae6fd', INK), s.rect(226, 78, 9, 24, RED, INK), s.rect(285, 78, 9, 24, RED, INK), s.path('M 244 100 L 276 100 L 270 118 L 250 118 Z', INK, 1.2, '#ffffff')
    poly(s, [(222, 130), (298, 130), (306, 270), (296, 380), (266, 380), (260, 290), (254, 380), (224, 380), (214, 270)], '#60a5fa')
    poly(s, [(222, 132), (196, 150), (176, 236), (196, 242), (222, 176)], '#60a5fa'), poly(s, [(298, 132), (324, 150), (344, 236), (324, 242), (298, 176)], '#60a5fa')
    s.circle(184, 250, 13, BRASS, INK), s.circle(336, 250, 13, BRASS, INK), s.line(260, 130, 260, 280, INK, 1.2)
    poly(s, [(214, 380), (256, 380), (256, 408), (200, 408), (200, 396)], '#78350f'), poly(s, [(306, 380), (264, 380), (264, 408), (320, 408), (320, 396)], '#78350f')
    for x, y, t, p, q, a in ((390, 48, 'hard hat', 288, 58, 'start'), (390, 90, 'goggles', 280, 87, 'start'), (130, 90, 'ear defenders', 229, 90, 'end'), (390, 130, 'dust mask', 272, 110, 'start'), (120, 190, 'overall', 218, 200, 'end'), (390, 255, 'gloves', 344, 250, 'start'), (130, 400, 'safety boots', 206, 400, 'end')):
        label(s, x, y, t, p, q, a, 14)
    s.save('safe-ppe.svg', OUT)

    s = Svg(700, 220, 'Safety signs')
    s.circle(90, 86, 52, '#ffffff', RED), s.path('M 90 38 A 48 48 0 0 1 90 134 A 48 48 0 0 1 90 38', RED, 10), s.rect(60, 82, 52, 9, '#ffffff', INK), s.rect(112, 82, 10, 9, HOT, INK), s.line(56, 52, 124, 120, RED, 9)
    s.circle(260, 86, 53, '#1d4ed8'), s.circle(260, 88, 30, '#ffffff'), s.rect(234, 76, 23, 16, '#1d4ed8'), s.rect(263, 76, 23, 16, '#1d4ed8'), s.line(254, 83, 266, 83, '#1d4ed8', 4)
    poly(s, [(430, 34), (492, 138), (368, 138)], '#facc15', INK, 6), poly(s, [(436, 62), (416, 98), (430, 98), (422, 126), (446, 88), (432, 88)], INK)
    s.rect(550, 34, 104, 104, '#15803d'), s.rect(590, 52, 24, 68, '#ffffff'), s.rect(568, 74, 68, 24, '#ffffff')
    for x, a, b in ((90, 'you must not', 'no smoking'), (260, 'you must', 'wear goggles'), (430, 'be careful', 'high voltage'), (602, 'safety is here', 'first aid')):
        s.text(x, 172, a, size=15, weight='700'), s.text(x, 194, b, size=13.5)
    s.save('safe-signs.svg', OUT)

    s = Svg(660, 250, 'What a fire needs')
    poly(s, [(150, 30), (270, 220), (30, 220)], '#fed7aa', RED, 5), s.path('M 150 104 C 176 138 184 158 150 190 C 116 158 126 138 150 104 Z', RED, 1.5, HOT)
    s.text(70, 118, 'heat', size=16, weight='700'), s.text(242, 118, 'oxygen', size=16, weight='700'), s.text(150, 242, 'fuel', size=16, weight='700')
    for i, (a, b) in enumerate((('cool it', 'take away the heat: water'), ('starve it', 'take away the fuel: shut the gas valve'), ('smother it', 'take away the oxygen: foam, blanket'))):
        s.rect(320, 36 + 62 * i, 320, 50, PALE, BLUE), s.text(334, 57 + 62 * i, a, size=15, anchor='start', weight='700'), s.text(334, 76 + 62 * i, b, size=13, anchor='start')
    s.save('safe-triangle.svg', OUT)

    s = Svg(720, 280, 'Five extinguishers')
    for i, (t, c, u) in enumerate((('water', '#dc2626', ('solids',)), ('foam', '#fef3c7', ('solids', 'liquids')), ('powder', '#2563eb', ('solids, liquids', 'gases, electrical')), ('CO₂', '#111827', ('liquids', 'electrical')), ('wet chemical', '#facc15', ('cooking oil', 'solids')))):
        x = 76 + 142 * i
        s.rect(x - 28, 60, 56, 140, '#dc2626', INK, 1.6), s.path(f'M {x - 28} 60 A 28 22 0 0 1 {x + 28} 60', INK, 1.6, '#dc2626'), s.rect(x - 8, 26, 16, 14, INK), s.line(x - 6, 24, x + 24, 18, INK, 4), s.path(f'M {x + 8} 34 C {x + 52} 40 {x + 44} 90 {x + 40} 120', INK, 3.4)
        s.rect(x - 28, 84, 56, 34, c, INK if c != '#dc2626' else '#ffffff', 1.4), s.text(x, 226, t, size=15, weight='700')
        for j, l in enumerate(u):
            s.text(x, 246 + 17 * j, l, size=13)
    s.save('safe-extinguishers.svg', OUT)

    s = Svg(660, 230, 'Three fires')
    fl = lambda x, y, k: s.path(f'M {x} {y} C {x + 26 * k} {y + 34 * k} {x + 34 * k} {y + 54 * k} {x} {y + 70 * k} C {x - 34 * k} {y + 54 * k} {x - 24 * k} {y + 34 * k} {x} {y} Z', RED, 1.4, HOT)  # noqa: E731
    for i in range(12):
        s.path(f'M {46 + 11 * i} {150 - (i % 3) * 5} q 8 -12 14 0', GRAIN, 3)
    fl(112, 62, 1), s.rect(262, 60, 130, 96, STEEL, INK, 1.6), s.circle(290, 90, 9, GREEN), s.circle(320, 90, 9, RED), s.rect(276, 116, 60, 26, '#111827'), fl(366, 42, .9)
    poly(s, [(480, 124), (630, 124), (616, 158), (494, 158)], STEEL), s.rect(486, 124, 138, 9, '#fde68a'), fl(530, 58, .95), fl(578, 64, .85)
    for x, a, b, c in ((112, '(a) wood shavings', 'water', RED), (327, '(b) control panel', 'carbon dioxide', INK), (555, '(c) petrol', 'foam', GRAIN)):
        s.text(x, 184, a, size=14), s.text(x, 210, b, size=17, weight='700', color=c)
    s.save('safe-ex3.svg', OUT)
    bars('safe-noise.svg', 'Safe time and noise', tuple((f'{L} dB', safe(L), c) for L, c in ((85, GREEN), (88, '#84cc16'), (91, '#eab308'), (94, ORANGE), (97, '#ea580c'), (100, RED))), 'h', 'every 3 dB more, half the time')


# ------------------------------------------------------------------ 08 measuring 1
def measure1():
    near(23 + 17 * .02, 23.34), near(8 + 13 * .05, 8.65), near(8 + 13 * .02, 8.26), near(42.18 - .06, 42.12), near(42.08 + .04, 42.12), near(2 + .36, 2.36), near(11.5 + .07, 11.57), near(1.72 - .03, 1.69)
    near(31 + 23 * .02, 31.46), near(7.5 + .44, 7.94), near(15.32 + .03, 15.35), near(1 - 49 / 50, .02), near(1 - 19 / 20, .05), near(.5 / 50, .01), near(47 - 10, 37), near(64 - 10, 54)

    s = Svg(660, 300, 'Reading a steel rule')
    X = lambda v: 40 + 9.6 * v  # noqa: E731
    s.rect(X(0) - 6, 170, 600, 56, STEEL, INK, 1.4), poly(s, [(X(0) - 7, 168), (X(0) + 6, 168), (X(0) - 7, 186)], '#ffffff', '#ffffff')
    for i in range(61):
        h = 24 if i % 10 == 0 else 17 if i % 5 == 0 else 10
        s.line(X(i), 170, X(i), 170 + h, INK, 1.4)
        if i % 10 == 0:
            s.text(X(i), 210, i, size=13)
    s.rect(X(10), 130, X(47) - X(10), 40, HOT, INK, 1.5), dim(s, X(10), 116, X(47), 116, '47 − 10 = 37 mm')
    for x, c, t in ((X(47), GREEN, 'right'), (X(47) + 96, RED, 'wrong')):
        s.path(f'M {x - 16} 44 Q {x} 28 {x + 16} 44 Q {x} 60 {x - 16} 44 Z', c, 2, '#ffffff'), s.circle(x, 44, 6, c), s.text(x + 22, 34, t, size=14, color=c, anchor='start', weight='700')
    s.line(X(47), 54, X(47), 170, GREEN, 1.8, '6 4'), s.line(X(47) + 90, 54, X(47) - 24, 194, RED, 1.8, '6 4')
    label(s, 90, 262, 'worn end: start from 10', X(0) + 2, 184, 'start', 13.5), s.text(X(47) + 20, 262, 'look straight down', size=13.5, color=GREEN, weight='700'), s.save('meas-rule.svg', OUT)
    bars('meas-least.svg', 'Least counts', (('steel rule', .5, GREY), ('a hair', .07, GRAIN), ('vernier caliper', .02, BLUE), ('micrometer', .01, GREEN)), 'mm', 'the smaller the step, the finer the tool')

    s = Svg(700, 320, 'A vernier caliper')
    s.rect(80, 110, 560, 44, STEEL, INK, 1.6), poly(s, [(80, 110), (80, 250), (100, 250), (130, 180), (130, 154), (130, 110)], STEEL), poly(s, [(80, 110), (112, 110), (112, 60), (104, 60)], STEEL)
    poly(s, [(196, 104), (330, 104), (330, 184), (222, 184), (222, 250), (202, 250), (196, 180)], '#dbeafe'), poly(s, [(196, 104), (228, 104), (204, 60), (196, 60)], '#dbeafe')
    s.rect(130, 190, 66, 40, HOT, INK, 1.4), s.text(163, 215, 'job', size=13), s.rect(640, 126, 34, 10, DARK, INK)
    for i in range(48):
        s.line(136 + 10 * i, 154, 136 + 10 * i, 154 - (16 if i % 10 == 0 else 11 if i % 5 == 0 else 7), INK, 1)
    s.rect(210, 122, 104, 34, '#ffffff', INK), [s.line(216 + 4.6 * i, 156, 216 + 4.6 * i, 148 if i % 5 else 142, INK, 1) for i in range(21)]
    s.rect(262, 88, 14, 16, BRASS, INK), s.circle(300, 192, 12, BRASS, INK)
    for x, y, t, p, q, a in ((90, 284, 'outside jaws', 90, 246, 'middle'), (150, 40, 'inside jaws', 108, 66, 'start'), (620, 186, 'depth rod', 660, 134, 'middle'), (500, 70, 'main scale', 470, 142, 'middle'), (480, 214, 'vernier scale', 312, 150, 'start'), (300, 58, 'locking screw', 270, 92, 'start'), (360, 256, 'thumb wheel', 306, 198, 'start')):
        label(s, x, y, t, p, q, a, 14)
    s.save('meas-vernier.svg', OUT)

    s = Svg(660, 200, 'How a vernier works')
    X = lambda v: 50 + 46 * v  # noqa: E731
    s.rect(30, 40, 600, 50, LIGHT, DARK), s.rect(X(.3) - 10, 90, 9 * 46 + 20, 44, PALE, DARK)
    for i in range(13):
        s.line(X(i), 90, X(i), 68, INK, 1.5), s.text(X(i), 60, i, size=12)
    for i in range(11):
        hit = i == 3
        s.line(X(.3 + .9 * i), 90, X(.3 + .9 * i), 110, RED if hit else INK, 3 if hit else 1.4), s.text(X(.3 + .9 * i), 126, i, size=12, color=RED if hit else INK, weight='700' if hit else 'normal')
    near(.3 + .9 * 3, 3), s.line(X(3), 68, X(3), 90, RED, 3), dim(s, X(0), 156, X(.3), 156, ''), s.text(X(.3) + 10, 161, '0.3 mm hidden here', size=14, color=GREEN, anchor='start', weight='700'), s.text(X(3) + 180, 186, 'line 3 meets, so the hidden part is 3 × 0.1 mm', size=14, color=RED, weight='700'), s.save('meas-trick.svg', OUT)
    assert vernier('meas-ex1.svg', 23.34, 50, 49, 21, 75, 10) == 17
    assert vernier('meas-ex2.svg', 8.65, 20, 19, 5, 30, 5) == 13

    s = Svg(700, 190, 'Zero errors')
    for x0, e, t, c in ((30, .3, 'positive: +0.3 mm, so subtract', RED), (380, -.3, 'negative: −0.3 mm, so add', BLUE)):
        X = lambda v: x0 + 40 + 26 * v  # noqa: E731,B023
        s.rect(x0, 40, 290, 44, LIGHT, DARK), s.rect(X(e) - 10, 84, 9 * 26 + 20, 40, PALE, DARK)
        for i in range(10):
            s.line(X(i), 84, X(i), 66, RED if i == 0 else INK, 2.6 if i == 0 else 1.2), s.text(X(i), 60, i, size=11)
        for i in range(11):
            s.line(X(e + .9 * i), 84, X(e + .9 * i), 100, RED if i == 0 else INK, 2.6 if i == 0 else 1.2)
        s.text(X(e), 116, '0', size=12, color=RED, weight='700'), s.text(x0 + 145, 154, t, size=14, color=c, weight='700')
    s.text(350, 180, 'the jaws are closed in both', size=13), s.save('meas-zero.svg', OUT)

    s = Svg(640, 170, 'Correcting two calipers')
    X = lambda v: 70 + (v - 42.06) * 3700  # noqa: E731
    s.line(50, 90, 610, 90, INK, 1.6)
    for i in range(8):
        v = 42.06 + .02 * i
        s.line(X(v), 90, X(v), 98, INK, 1.4), s.text(X(v), 114, f'{v:.2f}', size=12)
    for v, t, c in ((42.18, '− 0.06', RED), (42.08, '+ 0.04', BLUE)):
        s.circle(X(v), 90, 6, c), arrow(s, X(v), 66, X(42.12) + (8 if v > 42.12 else -8), 66, c, 2.4), s.text((X(v) + X(42.12)) / 2, 56, t, size=15, color=c, weight='700')
    s.circle(X(42.12), 90, 8, GREEN), s.text(X(42.12), 146, 'true size 42.12 mm', size=15, color=GREEN, weight='700'), s.text(X(42.18), 32, 'first caliper', size=13.5, color=RED), s.text(X(42.08), 32, 'second caliper', size=13.5, color=BLUE), s.save('meas-ex3.svg', OUT)

    s = Svg(700, 290, 'A micrometer')
    s.path('M 96 96 L 96 150 C 96 240 330 240 330 150 L 330 118', INK, 34), s.path('M 96 96 L 96 150 C 96 240 330 240 330 150 L 330 118', STEEL, 30)
    s.rect(110, 88, 30, 24, DARK, INK), s.rect(206, 88, 120, 24, DARK, INK), s.rect(140, 78, 66, 44, HOT, INK), s.text(173, 105, 'job', size=13), s.rect(312, 78, 130, 44, LIGHT, INK, 1.5), s.line(346, 100, 442, 100, INK, 1.4)
    [s.line(350 + 9 * i, 100, 350 + 9 * i, 92 if i % 5 else 87, INK, 1) for i in range(10)]
    poly(s, [(440, 72), (462, 62), (580, 62), (580, 138), (462, 138), (440, 128)], STEEL), [s.line(440, 78 + 8 * i, 456, 78 + 8 * i, INK, 1) for i in range(6)], s.rect(580, 80, 46, 40, BRASS, INK), [s.line(588 + 8 * i, 80, 588 + 8 * i, 120, INK, 1) for i in range(5)], s.circle(290, 126, 9, BRASS, INK)
    for x, y, t, p, q, a in ((210, 272, 'frame', 210, 226, 'middle'), (70, 44, 'anvil', 122, 92, 'middle'), (250, 40, 'spindle', 250, 92, 'middle'), (372, 40, 'sleeve', 372, 84, 'middle'), (520, 38, 'thimble', 520, 68, 'middle'), (610, 176, 'ratchet', 604, 116, 'middle'), (420, 190, 'lock', 294, 128, 'middle')):
        label(s, x, y, t, p, q, a, 14.5)
    s.save('meas-micrometer.svg', OUT)
    s = Svg(460, 200, 'Reading a micrometer')
    assert micro(s, 80, 80, 5.78, '5.5 + 0.28 = 5.78 mm') == 28
    label(s, 76, 146, 'half mark', 208, 92, 'end', 13.5, BLUE), s.save('meas-micro-read.svg', OUT)
    s = Svg(680, 200, 'Two micrometer readings')
    assert micro(s, 30, 80, 2.36, '(a) 2 + 0.36 = 2.36 mm') == 36 and micro(s, 370, 80, 11.57, '(b) 11.5 + 0.07 = 11.57 mm') == 7
    s.save('meas-ex4.svg', OUT)
    s = Svg(620, 200, 'A micrometer with a zero error')
    assert micro(s, 40, 80, 1.72, 'reading: 1.72 mm') == 22
    arrow(s, 290, 80, 400, 80, RED, 3), s.text(345, 66, '− 0.03', size=16, color=RED, weight='700'), s.rect(414, 54, 170, 52, '#dcfce7', GREEN, 2), s.text(499, 87, '1.69 mm', size=20, color=GREEN, weight='700'), s.save('meas-ex5.svg', OUT)


# ------------------------------------------------------------------ 15 measuring 2
def stack(s, x, y, R, base, others, total):
    """The base wedge, then each other block turned on or back from it, about one corner."""
    a, p = 0, lambda q, m: (x + m * cos(rad(q)), y - m * sin(rad(q)))
    for i, (d, t) in enumerate([base] + others):
        r = R - 44 * i
        poly(s, [(x, y), p(a, r), p(a + d, r)], '#fecaca' if d < 0 else ('#bfdbfe', '#bbf7d0', '#fde68a')[i % 3], INK, 1.2)
        m = p(a + d / 2, r - 22) if abs(d) > 5 else p(a + d / 2 - 5 * (i > 1), R + 44) if d < 0 else p(a + d / 2 + 5, r + 20)
        s.text(m[0], m[1] + 5, t, size=13, weight='700', color=RED if d < 0 else INK)
        a += d
    s.line(x, y, *p(a, R + 24), GREEN, 2.6), s.line(x, y, x + R + 24, y, GREEN, 2.6), s.text(x + R / 2, y + 28, total, size=15, color=GREEN, weight='700')
    return a


def sine(name, L, a, ht, k, note):
    s = Svg(620, 330, 'A sine bar')
    x, y, r = 80, 262, 12
    t = rad(a)
    dx, dy = L * k * cos(t), L * k * sin(t)
    s.rect(40, y + r, 500, 12, DARK), s.rect(x + dx - 34, y + r - dy, 68, dy, '#bfdbfe', INK, 1.4)
    nx, ny = -sin(t), -cos(t)
    a0, b0 = (x + nx * r, y + ny * r), (x + dx + nx * r, y - dy + ny * r)
    poly(s, [(a0[0] - 16 * cos(t), a0[1] + 16 * sin(t)), (b0[0] + 16 * cos(t), b0[1] - 16 * sin(t)), (b0[0] + 16 * cos(t) + 18 * nx, b0[1] - 16 * sin(t) + 18 * ny), (a0[0] - 16 * cos(t) + 18 * nx, a0[1] + 16 * sin(t) + 18 * ny)], STEEL)
    s.circle(x, y, r, BRASS, INK), s.circle(x + dx, y - dy, r, BRASS, INK), s.line(x, y, x + dx, y, GREY, 1.4, '6 4')
    dim(s, x + dx + 48, y + r - dy, x + dx + 48, y + r, ht), s.text(x + dx / 2 - 44, y - dy / 2 - 48, f'L = {L} mm', size=15, color=BLUE, weight='700'), s.text(x + 88, y - 12, f'{a}°', size=16, color=RED, weight='700'), s.text(300, 312, note, size=14), s.save(name, OUT)


def slips(name, blocks, k):
    s = Svg(460, 290, 'A stack of slip gauges')
    y = 250
    for v, c in zip(blocks, ('#cbd5e1', '#bfdbfe', '#bbf7d0', '#fde68a')):
        h = max(k * v, 14)
        y -= h
        s.rect(90, y, 130, h, c, INK, 1.4), s.text(236, y + h / 2 + 5, f'{v:.6g} mm', size=14, anchor='start', weight='700')
    dim(s, 70, y, 70, 250, ''), s.text(350, 150, 'total', size=15), s.text(350, 174, f'{sum(blocks):.6g} mm', size=19, color=GREEN, weight='700'), s.line(40, 250, 330, 250, INK, 2.4), s.text(230, 276, 'the thin blocks are drawn thicker than they are', size=12.5), s.save(name, OUT)


def measure2():
    near(38 + 35 / 60, 38.5833, .0001), near(27 + 9 + 1, 37), near(27 - 4, 23), near(9 + 3, 12), near(1.005 + 1.27 + 9 + 30, 41.275), near(1.38 + 5 + 20, 26.38), near(33.468 - 1.008 - 1.46, 31)
    shown(200 * sin(rad(20)), '68.404'), near(1.004 + 1.4 + 6 + 60, 68.404), shown(1000 * math.tan(rad(1)), '17'), near(38 + 45 / 60, 38.75), near(9 + 49 + 19 + 10, 87), near(41 - 27, 14)

    s = Svg(620, 330, 'Reading a protractor')
    cx, cy, R = 300, 280, 220
    p = lambda a, r: (cx + r * cos(rad(a)), cy - r * sin(rad(a)))  # noqa: E731
    s.path(f'M {cx - R} {cy} A {R} {R} 0 0 1 {cx + R} {cy} Z', DARK, 1.6, LIGHT)
    for a in range(0, 181, 5):
        s.line(*p(a, R), *p(a, R - (16 if a % 10 == 0 else 9)), INK, 1.2)
        if a % 30 == 0:
            q, w = p(a or 3, R - 30) if a < 180 else p(177, R - 30), p(a or 3, R - 54) if a < 180 else p(177, R - 54)
            s.text(q[0], q[1] + 4, a, size=12.5, weight='700', color=BLUE), s.text(w[0], w[1] + 4, 180 - a, size=11.5, color=GREY)
    s.line(cx, cy, cx + R + 40, cy, RED, 3), s.line(cx, cy, *p(35, R + 40), RED, 3), s.circle(cx, cy, 5, RED), s.text(*p(35, R + 60), '35°', size=20, color=RED, weight='700'), s.text(cx, 312, 'centre on the corner, zero line on one side, and use the row that starts at 0', size=13.5), s.save('ang-protractor.svg', OUT)

    s = Svg(620, 330, 'A vernier bevel protractor')
    s.rect(60, 246, 440, 34, STEEL, INK, 1.6)
    c, q = (300, 200), rad(40)
    d, n = (cos(q), -sin(q)), (sin(q), cos(q))
    poly(s, [(c[0] - 150 * d[0] - 11 * n[0], c[1] - 150 * d[1] - 11 * n[1]), (c[0] + 250 * d[0] - 11 * n[0], c[1] + 250 * d[1] - 11 * n[1]), (c[0] + 250 * d[0] + 11 * n[0], c[1] + 250 * d[1] + 11 * n[1]), (c[0] - 150 * d[0] + 11 * n[0], c[1] - 150 * d[1] + 11 * n[1])], '#94a3b8')
    s.circle(300, 200, 74, LIGHT, INK)
    for a in range(0, 360, 10):
        s.line(300 + 74 * cos(rad(a)), 200 + 74 * sin(rad(a)), 300 + (62 if a % 30 else 56) * cos(rad(a)), 200 + (62 if a % 30 else 56) * sin(rad(a)), INK, 1.1)
    s.circle(300, 200, 48, PALE, INK), s.circle(300, 200, 15, BRASS, INK)
    for a in range(-150, -29, 10):
        s.line(300 + 48 * cos(rad(a)), 200 + 48 * sin(rad(a)), 300 + 40 * cos(rad(a)), 200 + 40 * sin(rad(a)), RED, 1.4)
    for x, y, t, u, v, a in ((110, 316, 'stock', 120, 268, 'middle'), (520, 100, 'blade', 440, 84, 'middle'), (120, 110, 'main scale (degrees)', 240, 162, 'middle'), (210, 60, 'vernier scale', 290, 158, 'middle'), (470, 220, 'locking nut', 310, 204, 'start')):
        label(s, x, y, t, u, v, a, 14.5)
    s.save('ang-bevel.svg', OUT)
    assert round((38 + 35 / 60 + 7 * 23 / 12) * 60) == 52 * 60
    s = Svg(720, 190, 'A bevel protractor reading')
    X = lambda v: 40 + 24.5 * (v - 36)  # noqa: E731
    v0 = 38 + 35 / 60
    s.rect(24, 34, 672, 52, LIGHT, DARK), ticks(s, X, 86, 36, 62, 1, 12, 18, 26, every=10), s.rect(X(v0) - 8, 86, 23 * 24.5 + 16, 46, PALE, DARK)
    for i in range(13):
        v = v0 + i * 23 / 12
        s.line(X(v), 86, X(v), 108, RED if i == 7 else INK, 3 if i == 7 else 1.3)
        if i % 3 == 0:
            s.text(X(v), 124, 5 * i, size=12)
    s.line(X(52), 60, X(52), 86, RED, 3), s.text(X(52), 152, 'line 7 is in line: 7 × 5′ = 35′', size=14, color=RED, weight='700'), arrow(s, X(v0), 176, X(v0), 136, BLUE, 2), s.text(X(v0) + 8, 178, 'zero, just past 38°', size=13.5, color=BLUE, anchor='start', weight='700'), s.save('ang-ex1.svg', OUT)

    s = Svg(700, 250, 'Adding and subtracting wedges')
    near(stack(s, 40, 200, 250, (27, '27°'), [(9, '+9°')], '27° + 9° = 36°'), 36), near(stack(s, 380, 200, 250, (27, '27°'), [(-9, '−9°')], '27° − 9° = 18°'), 18), s.save('ang-blocks.svg', OUT)
    s = Svg(720, 260, 'Two built angles')
    near(stack(s, 40, 210, 260, (27, '27°'), [(9, '+9°'), (1, '+1°')], '(a) 27° + 9° + 1° = 37°'), 37), near(stack(s, 390, 210, 260, (27, '27°'), [(-3, '−3°'), (-1, '−1°')], '(b) 27° − 3° − 1° = 23°, then + 9′ + 3′'), 23), s.save('ang-ex2.svg', OUT)

    slips('ang-slips.svg', (30, 9, 1.27, 1.005), 5)
    s = Svg(640, 220, 'Two ways to build 26.38 mm')
    for x, t, rows, end, c in ((30, 'big blocks first', ('20', '6'), 'left: 0.38. No such block!', RED), (340, 'last digit first', ('1.38', '5', '20'), 'left: 0. Done.', GREEN)):
        s.text(x + 135, 28, t, size=15.5, weight='700')
        for i, r in enumerate(rows):
            s.rect(x + 80, 46 + 36 * i, 110, 30, STEEL, INK), s.text(x + 135, 67 + 36 * i, r, size=15)
        s.text(x + 135, 190, end, size=15, color=c, weight='700')
    s.save('ang-ex4.svg', OUT)

    sine('ang-sine.svg', 100, 30, 'h = 50 mm', 3.6, 'sin θ = height of the stack ÷ distance between the rollers')
    sine('ang-ex5.svg', 200, 20, '68.404 mm', 1.9, 'stack: 1.004 + 1.4 + 6 + 60 = 68.404 mm')

    s = Svg(560, 330, 'A dial gauge')
    s.circle(280, 110, 82, '#ffffff', INK), s.circle(280, 110, 4, INK)
    for i in range(-15, 16, 5):
        a = -90 + i * 9
        s.line(280 + 82 * cos(rad(a)), 110 + 82 * sin(rad(a)), 280 + 68 * cos(rad(a)), 110 + 68 * sin(rad(a)), INK, 1.6), s.text(280 + 54 * cos(rad(a)), 115 + 54 * sin(rad(a)), str(i).replace('-', '−'), size=12)
    for v, c in ((-3, BLUE), (5, RED)):
        a = -90 + v * 9
        s.line(280, 110, 280 + 74 * cos(rad(a)), 110 + 74 * sin(rad(a)), c, 3)
    s.text(190, 22, 'lowest −3', size=14, color=BLUE, weight='700'), s.text(386, 34, 'highest +5', size=14, color=RED, weight='700')
    s.rect(273, 192, 14, 34, DARK, INK), s.circle(280, 230, 5, BRASS, INK), s.circle(280, 278, 42, STEEL, INK), turning(s, 280, 278, 26, 200, 340, GREEN)
    s.rect(440, 60, 12, 250, DARK), s.rect(362, 104, 84, 10, DARK), s.rect(400, 300, 100, 20, DARK)
    label(s, 130, 214, 'plunger', 276, 206, 'middle', 14), label(s, 120, 290, 'round bar', 246, 284, 'middle', 14), label(s, 510, 180, 'stand', 446, 190, 'middle', 14), s.save('ang-dial.svg', OUT)


# ------------------------------------------------------------------ 09 fitting shop
def saw_teeth(s, x, y, L, n, h, fill=STEEL, back=26, lean=1):
    p = L / n
    pts = [(x, y - back), (x + L, y - back), (x + L, y)]
    for i in range(n - 1, -1, -1):
        pts += [(x + i * p + (p if lean else p / 2), y + h), (x + i * p, y)]
    poly(s, pts, fill)


def file_tool(s, x, y, L, h, fill=STEEL, wooden=True):
    poly(s, [(x + 80, y - h / 2), (x + 80 + L, y - h / 2 + 2), (x + 80 + L, y + h / 2 - 2), (x + 80, y + h / 2), (x + 62, y + 4), (x + 40, y), (x + 62, y - 4)], fill)
    for i in range(int(L / 9)):
        s.line(x + 86 + 9 * i, y + h / 2 - 3, x + 92 + 9 * i, y - h / 2 + 3, DARK, 1)
    if wooden:
        s.rect(x, y - 11, 56, 22, GRAIN, INK)


def fitting():
    T = lambda t, n: t / 25.4 * n  # noqa: E731
    near((150 - 30) / 3, 40), near(15 + 3 * 40, 135), shown(T(6, 18), '4.3'), shown(3 * 25.4 / 18, '4.2'), shown(3 * 25.4 / 24, '3.2'), shown(3 * 25.4 / 32, '2.4'), shown(T(1.5, 32), '1.9'), shown(T(4, 24), '3.78'), near(180 / 4, 45), shown(T(2.5, 32), '3.1'), shown(T(2.5, 24), '2.4'), shown(T(2.5, 18), '1.8')

    s = Svg(620, 330, 'A bench vice')
    s.rect(30, 270, 560, 24, WOOD, INK), s.rect(190, 236, 200, 34, DARK, INK), poly(s, [(210, 236), (210, 120), (290, 120), (290, 172), (390, 172), (390, 236)], STEEL), poly(s, [(320, 172), (320, 120), (392, 120), (420, 150), (420, 214), (390, 214), (390, 172)], '#94a3b8')
    s.rect(290, 122, 8, 30, INK), s.rect(312, 122, 8, 30, INK), s.rect(298, 74, 14, 78, HOT, INK), s.rect(420, 180, 70, 14, BRASS, INK), s.rect(490, 134, 9, 108, DARK, INK), s.circle(494, 132, 8, DARK, INK), s.circle(494, 244, 8, DARK, INK)
    for x, y, t, p, q, a in ((110, 150, 'fixed jaw', 230, 150, 'middle'), (450, 110, 'moving jaw', 380, 140, 'start'), (440, 60, 'the job, held low', 305, 84, 'middle'), (460, 262, 'screw', 450, 190, 'middle'), (560, 176, 'handle', 498, 170, 'middle'), (120, 230, 'base', 200, 250, 'middle')):
        label(s, x, y, t, p, q, a, 14.5)
    s.save('fit-vice.svg', OUT)

    s = Svg(700, 380, 'Marking-out tools')
    def cap(x, y, t):
        s.text(x, y, t, size=14.5, weight='700')
    s.rect(40, 50, 110, 9, DARK, INK), poly(s, [(150, 50), (196, 54.5), (150, 59)], DARK), s.line(196, 55, 196, 100, RED, 1.6), s.line(60, 100, 210, 100, INK, 2), cap(120, 160, 'scriber')
    s.rect(290, 30, 22, 90, DARK, INK), s.rect(312, 30, 110, 16, STEEL, INK), s.text(330, 68, '90°', size=13, anchor='start', color=RED, weight='700'), cap(350, 160, 'try square')
    poly(s, [(580, 30), (590, 30), (550, 124), (546, 124)], STEEL), poly(s, [(580, 30), (590, 30), (626, 124), (622, 124)], STEEL), s.circle(585, 30, 9, BRASS, INK), s.path('M 562 82 A 60 60 0 0 1 608 82', INK, 3), s.path('M 548 124 A 38 12 0 0 0 624 124', RED, 1.8, dash='5 4'), cap(586, 160, 'dividers')
    poly(s, [(110, 200), (120, 200), (92, 290), (86, 300), (76, 296), (84, 286)], STEEL), poly(s, [(110, 200), (120, 200), (152, 296), (148, 296)], STEEL), s.circle(115, 200, 9, BRASS, INK), s.rect(86, 296, 110, 26, HOT, INK), s.line(150, 296, 150, 322, RED, 2.4), cap(120, 356, 'odd-leg calipers')
    s.rect(336, 200, 24, 64, DARK, INK), poly(s, [(336, 264), (360, 264), (348, 296)], DARK), s.rect(280, 296, 140, 26, HOT, INK), poly(s, [(340, 296), (356, 296), (348, 304)], '#ffffff'), cap(350, 356, 'centre punch')
    s.rect(500, 270, 170, 22, STEEL, INK), s.rect(516, 292, 20, 32, DARK, INK), s.rect(634, 292, 20, 32, DARK, INK), s.rect(550, 222, 70, 48, HOT, INK), s.text(585, 250, 'job', size=13), cap(586, 356, 'surface plate'), s.save('fit-marking.svg', OUT)

    s = Svg(660, 270, 'Measuring from a datum')
    for y, t, c in ((30, 'every hole from the datum: each mistake stays alone', GREEN), (150, 'each hole from the last one: the mistakes add up', RED)):
        s.rect(60, y + 20, 540, 40, STEEL, INK), s.line(60, y + 8, 60, y + 96, RED, 3.4), s.text(330, y + 8, t, size=14.5, color=c, weight='700')
        for i in range(3):
            tx, ax = 60 + 150 * (i + 1), 60 + 150 * (i + 1) + (8 if c == GREEN else 10 * (i + 1))
            s.path(f'M {tx - 11} {y + 40} A 11 11 0 0 1 {tx + 11} {y + 40} A 11 11 0 0 1 {tx - 11} {y + 40}', GREY, 1.6, '#ffffff', '4 3'), s.path(f'M {ax - 11} {y + 40} A 11 11 0 0 1 {ax + 11} {y + 40} A 11 11 0 0 1 {ax - 11} {y + 40}', INK, 2, '#ffffff')
            yy = y + 72 + 10 * i if c == GREEN else y + 76
            arrow(s, 60 if c == GREEN or i == 0 else 60 + 160 * i, yy, ax, yy, c, 1.8)
    s.text(52, 262, 'datum', size=13.5, color=RED, weight='700'), s.text(420, 262, 'dashed circle: where the hole should be', size=13), s.save('fit-datum.svg', OUT)

    s = Svg(700, 180, 'Four equally spaced holes')
    X = lambda v: 50 + 4 * v  # noqa: E731
    s.rect(50, 60, 600, 46, STEEL, INK, 1.6), s.line(50, 46, 50, 160, RED, 3.4)
    for v in (15, 55, 95, 135):
        s.circle(X(v), 83, 11, '#ffffff', INK), s.line(X(v), 60, X(v), 124, GREY, 1.2, '4 3'), s.text(X(v), 142, v, size=15, color=BLUE, weight='700')
    for a, b, t in ((15, 55, '40'), (55, 95, '40'), (95, 135, '40'), (135, 150, '15')):
        dim(s, X(a), 48, X(b), 48, t)
    s.text(350, 168, 'distances from the datum, in mm', size=13.5), s.save('fit-ex1.svg', OUT)

    s = Svg(660, 250, 'A hacksaw')
    s.path('M 150 170 L 150 70 L 560 70 L 560 170', INK, 13), s.path('M 150 170 L 150 70 L 560 70 L 560 170', DARK, 10), s.rect(134, 158, 430, 14, STEEL, INK), [poly(s, [(170 + 12 * i, 172), (180 + 12 * i, 179), (182 + 12 * i, 172)], STEEL, INK, .8) for i in range(31)]
    poly(s, [(134, 150), (134, 180), (110, 236), (76, 230), (92, 150)], GRAIN), s.rect(566, 156, 26, 18, BRASS, INK), poly(s, [(592, 165), (612, 148), (612, 182)], BRASS)
    arrow(s, 300, 208, 460, 208, RED, 3), s.text(380, 234, 'cuts on the push', size=14.5, color=RED, weight='700')
    for x, y, t, p, q, a in ((360, 40, 'frame', 360, 66, 'middle'), (360, 120, 'blade', 360, 162, 'middle'), (50, 120, 'handle', 96, 176, 'middle'), (610, 226, 'wing nut', 604, 172, 'middle')):
        label(s, x, y, t, p, q, a, 14.5)
    s.save('fit-hacksaw.svg', OUT)

    s = Svg(660, 250, 'Teeth on thick and thin metal')
    p = 25.4 / 18 * 20
    for x, w, t, c in ((30, 6 * 20, '6 mm: 4 teeth touch', GREEN), (370, 1 * 20, '1 mm: 1 tooth or none', RED)):
        n = 8
        saw_teeth(s, x + 10, 92, n * p, n, 18), s.rect(x + 10 + 1.5 * p, 111, w, 80, HOT, INK), s.text(x + 130, 226, t, size=15.5, color=c, weight='700')
    s.text(330, 30, 'the same blade, 18 teeth to the inch', size=15, weight='700'), s.save('fit-teeth.svg', OUT)
    bars('fit-ex3.svg', 'Thinnest metal for each blade', tuple((f'{n} TPI', round(3 * 25.4 / n, 1), c) for n, c in ((18, GREY), (24, BLUE), (32, GREEN))), 'mm', 'the thinnest metal that three teeth can touch')
    s = Svg(560, 240, 'Sawing a thin sheet between wood')
    saw_teeth(s, 90, 64, 380, 24, 10), s.rect(170, 96, 100, 110, WOOD, INK), s.rect(270, 74, 9, 132, HOT, INK), s.rect(279, 96, 100, 110, WOOD, INK), s.rect(170, 74, 100, 24, WOOD, INK), s.rect(279, 74, 100, 24, WOOD, INK)
    label(s, 90, 150, 'wood', 190, 156, 'middle', 14.5), label(s, 460, 150, 'wood', 360, 156, 'middle', 14.5), label(s, 440, 222, 'thin sheet', 275, 196, 'middle', 14.5), arrow(s, 240, 22, 330, 22, RED, 2.6), s.save('fit-ex4.svg', OUT)

    s = Svg(700, 270, 'A file and five sections')
    file_tool(s, 60, 80, 500, 36)
    for x, y, t, p, q, a in ((88, 40, 'handle', 90, 72, 'middle'), (118, 134, 'tang', 122, 82, 'middle'), (200, 134, 'heel', 150, 94, 'middle'), (360, 134, 'face', 360, 84, 'middle'), (470, 36, 'edge', 470, 64, 'middle'), (650, 40, 'tip', 636, 76, 'middle')):
        label(s, x, y, t, p, q, a, 14)
    s.rect(50, 190, 70, 16, STEEL, INK), s.path('M 190 206 A 40 26 0 0 1 266 206 Z', INK, 1.6, STEEL), s.circle(366, 196, 16, STEEL, INK), s.rect(482, 182, 28, 28, STEEL, INK), poly(s, [(628, 178), (648, 210), (608, 210)], STEEL)
    for x, t in ((85, 'flat'), (228, 'half-round'), (366, 'round'), (496, 'square'), (628, 'three-square')):
        s.text(x, 242, t, size=14.5, weight='700')
    s.save('fit-file.svg', OUT)

    s = Svg(620, 210, 'Three cuts of file')
    for x, g, t, u in ((30, 17, 'bastard', 'removes metal quickly'), (225, 11, 'second cut', 'in between'), (420, 6, 'smooth', 'for the finish')):
        s.rect(x, 24, 170, 110, STEEL, INK)
        for i in range(-30, 60):
            for sl in (1, -1):
                pts = [(x + i * g + q, 24 + (q if sl > 0 else 110 - q)) for q in range(0, 111, 2)]
                pts = [z for z in pts if x <= z[0] <= x + 170]
                if len(pts) > 1:
                    s.line(*pts[0], *pts[-1], DARK, .9)
        s.text(x + 85, 162, t, size=15.5, weight='700'), s.text(x + 85, 184, u, size=13.5)
    s.save('fit-cuts.svg', OUT)

    s = Svg(660, 290, 'Cross filing and draw filing')
    s.rect(60, 60, 200, 130, HOT, INK), s.rect(400, 60, 200, 130, HOT, INK)
    for i in range(9):
        s.line(66 + 20 * i, 186, 90 + 20 * i, 64, '#9a3412', .9), s.line(66 + 20 * i, 64, 90 + 20 * i, 186, '#9a3412', .9)
    for i in range(12):
        s.line(404, 68 + 10 * i, 596, 68 + 10 * i, '#9a3412', .8)
    q = rad(-60)
    c = (150, 130)
    poly(s, [(c[0] + a * cos(q) - b * sin(q), c[1] + a * sin(q) + b * cos(q)) for a, b in ((-120, -11), (100, -11), (100, 11), (-120, 11))], STEEL), arrow(s, 214, 120, 264, 34, RED, 3)
    s.rect(486, 40, 24, 174, STEEL, INK), arrow(s, 520, 126, 586, 126, RED, 3), arrow(s, 476, 126, 412, 126, RED, 3)
    s.text(160, 244, 'cross filing', size=15.5, weight='700'), s.text(160, 266, 'removes metal', size=13.5), s.text(500, 244, 'draw filing', size=15.5, weight='700'), s.text(500, 266, 'finishes the face', size=13.5), s.save('fit-filing.svg', OUT)

    s = Svg(680, 290, 'A cold chisel and a hammer')
    s.rect(30, 190, 330, 50, HOT, INK), s.rect(30, 178, 150, 13, HOT, INK), s.path('M 186 186 C 170 160 176 140 198 146', INK, 7), s.path('M 186 186 C 170 160 176 140 198 146', HOT, 4.4)
    q = rad(-38)
    P = lambda a, b: (180 + a * cos(q) - b * sin(q), 190 + a * sin(q) + b * cos(q))  # noqa: E731
    e = 11 / math.tan(rad(30))
    poly(s, [P(0, 0), P(e, -11), P(190, -11), P(196, -7), P(196, 7), P(190, 11), P(e, 11)], DARK), s.text(150, 100, 'cutting angle 60°', size=14.5, weight='700', color=RED), s.line(170, 108, 187, 176, RED, 1.4)
    s.rect(566, 76, 16, 180, GRAIN, INK), s.rect(520, 58, 84, 34, DARK, INK), s.rect(506, 54, 16, 42, DARK, INK), s.path('M 604 60 A 20 17 0 0 1 604 90 Z', INK, 1.4, DARK)
    label(s, 470, 34, 'flat face', 510, 60, 'middle', 14.5), label(s, 646, 34, 'pein', 616, 66, 'middle', 14.5), label(s, 480, 200, 'handle', 570, 206, 'middle', 14.5), label(s, 90, 270, 'plate', 100, 226, 'middle', 14.5), s.save('fit-chisel.svg', OUT)

    s = Svg(620, 290, 'A tap and a die')
    s.parts.append('<g transform="translate(0 14) scale(0.95)">')
    s.rect(50, 150, 90, 100, HOT, INK), s.rect(180, 150, 90, 100, HOT, INK), s.rect(140, 150, 40, 100, '#ffffff')
    poly(s, [(144, 90), (176, 90), (176, 190), (168, 230), (152, 230), (144, 190)], STEEL), [s.line(142, 126 + 9 * i, 178, 130 + 9 * i, INK, 1.4) for i in range(9)], s.rect(152, 40, 16, 50, DARK, INK), s.rect(80, 48, 160, 13, DARK, INK), turning(s, 160, 46, 44, 200, 340, GREEN)
    s.text(160, 276, 'tap: a thread inside', size=15, weight='700')
    s.rect(440, 60, 34, 190, HOT, INK), [s.line(438, 66 + 9 * i, 476, 70 + 9 * i, INK, 1.4) for i in range(8)], s.rect(404, 138, 34, 30, STEEL, INK), s.rect(476, 138, 34, 30, STEEL, INK), s.rect(340, 147, 64, 12, DARK, INK), s.rect(510, 147, 64, 12, DARK, INK), turning(s, 457, 128, 72, 205, 335, GREEN)
    s.text(457, 276, 'die: a thread outside', size=15, weight='700'), s.parts.append('</g>'), s.save('fit-tap.svg', OUT)

    s = Svg(620, 220, 'Two spanners')
    hexa = lambda x, y, r: poly(s, [(x + r * cos(rad(60 * i)), y + r * sin(rad(60 * i))) for i in range(6)], BRASS)  # noqa: E731
    s.rect(130, 82, 160, 26, STEEL, INK), s.circle(100, 95, 46, STEEL, INK), s.rect(40, 73, 62, 44, '#ffffff'), s.rect(100, 74, 14, 42, '#ffffff'), hexa(92, 95, 25), s.line(80, 73, 104, 73, RED, 4), s.line(80, 117, 104, 117, RED, 4)
    s.rect(450, 82, 150, 26, STEEL, INK), s.circle(420, 95, 46, STEEL, INK), hexa(420, 95, 27)
    for i in range(6):
        a, b = rad(60 * i), rad(60 * i + 60)
        s.line(420 + 27 * cos(a), 95 + 27 * sin(a), 420 + 27 * cos(b), 95 + 27 * sin(b), RED, 4)
    s.text(150, 180, 'open-ended: holds 2 sides', size=15, weight='700'), s.text(470, 180, 'ring: holds it all round', size=15, weight='700'), s.save('fit-spanner.svg', OUT)

    s = Svg(700, 330, 'The stages of a plate')
    for i, t in enumerate(('rough plate', '1. first edge flat', '2–3. marked out', '4. sawn', '5. filed to size', '6–7. drilled, burrs off')):
        x, y = 30 + 230 * (i % 3), 20 + 160 * (i // 3)
        rough = [(x + 6, y + 8), (x + 80, y), (x + 178, y + 10), (x + 172, y + 60), (x + 180, y + 108), (x + 90, y + 100), (x, y + 110), (x + 8, y + 50)]
        if i == 0:
            poly(s, rough)
        elif i in (1, 2):
            poly(s, rough[:4] + [(x + 180, y + 106), (x, y + 106)] if i == 1 else [(x + 6, y + 106), (x + 6, y + 8)] + rough[1:4] + [(x + 180, y + 106)]), s.line(x, y + 106, x + 180, y + 106, RED, 4)
            if i == 2:
                s.line(x + 6, y + 6, x + 6, y + 106, RED, 4), s.path(f'M {x + 6} {y + 21} L {x + 142} {y + 21} L {x + 142} {y + 106}', BLUE, 2, dash='5 4'), s.circle(x + 74, y + 63, 3, BLUE)
        else:
            w = 4 if i == 3 else 0
            s.rect(x + 10, y + 21 - w, 136 + w, 85 + w, STEEL, INK, 1.6)
            if i == 5:
                s.circle(x + 78, y + 63, 9, '#ffffff', INK)
            if i == 4:
                s.text(x + 78, y + 68, '80 × 50', size=14.5)
        s.text(x + 90, y + 132, t, size=14.5, weight='700')
    s.save('fit-ex5.svg', OUT)


# ------------------------------------------------------------------ 10 wood shop
def grain(s, x, y, w, h, n=6, fill=WOOD):
    s.rect(x, y, w, h, fill, INK, 1.4)
    for i in range(1, n):
        yy = y + h * i / n
        s.path(f'M {x + 3} {yy:.1f} q {w / 4:.0f} {4 if i % 2 else -4} {w / 2:.0f} 0 t {w / 2 - 6:.0f} 0', '#d6a76a', 1.4)


def wood():
    assert int(2400 / 453) == 5 and int(3000 / 483) == 6
    shown(2400 / 453, '5.3'), near(2400 - 5 * 453, 135), near(1800 + 9, 1809), shown(4 / sin(rad(25)), '9.5'), shown(math.degrees(math.asin(4 / 6)), '42'), near(36 / 3, 12), shown(28 / 3, '9.3'), near((28 - 10) / 2, 9), near(45 / 3, 15), shown(math.degrees(math.asin(.5)), '30'), shown(3000 / 483, '6.2')

    s = Svg(660, 230, 'The grain')
    grain(s, 60, 60, 520, 100, 9), s.line(60, 92, 580, 92, RED, 3, '9 5'), s.line(400, 46, 400, 174, BLUE, 3, '9 5'), s.text(150, 40, 'ripping: along the grain', size=14.5, color=RED, weight='700'), s.line(150, 46, 150, 90, RED, 1.2), s.text(400, 200, 'cross-cutting: across the grain', size=14.5, color=BLUE, weight='700'), s.save('wood-grain.svg', OUT)

    s = Svg(720, 340, 'Marking tools for wood')
    cap = lambda x, y, t: s.text(x, y, t, size=14.5, weight='700')  # noqa: E731
    s.rect(30, 90, 170, 22, STEEL, INK), [s.line(36 + 8 * i, 90, 36 + 8 * i, 100 if i % 5 else 105, INK, 1) for i in range(20)], poly(s, [(60, 88), (130, 30), (138, 40), (70, 90)], BRASS), cap(115, 150, 'pencil and rule')
    grain(s, 290, 26, 24, 96, 2, GRAIN), s.rect(314, 26, 116, 18, STEEL, INK), cap(360, 150, 'try square')
    s.rect(500, 66, 180, 14, WOOD, INK), grain(s, 580, 40, 34, 66, 3, GRAIN), s.line(514, 80, 514, 94, RED, 3), s.text(500, 110, 'pin', size=12.5, color=RED), cap(595, 150, 'marking gauge')
    poly(s, [(130, 290), (150, 290), (150, 200), (130, 200)], GRAIN), poly(s, [(132, 208), (142, 198), (240, 270), (234, 280)], STEEL), s.circle(140, 208, 6, BRASS, INK), cap(180, 322, 'sliding bevel')
    s.rect(400, 236, 110, 20, GRAIN, INK), poly(s, [(510, 238), (590, 240), (570, 254), (510, 254)], STEEL), cap(490, 322, 'marking knife'), s.save('wood-marking.svg', OUT)

    s = Svg(700, 330, 'Four saws')
    for x, y, n, h, t in ((30, 30, 13, 11, 'rip saw: big teeth'), (370, 30, 26, 6, 'cross-cut saw')):
        saw = [(x + 80, y + 26), (x + 300, y + 52), (x + 300, y + 82)]
        k = 220 / n
        for i in range(n):
            saw += [(x + 300 - k * i - k, y + 82 + h), (x + 300 - k * (i + 1), y + 82)]
        poly(s, saw, STEEL), poly(s, [(x, y + 20), (x + 84, y + 20), (x + 84, y + 84), (x + 60, y + 96), (x + 10, y + 90)], GRAIN), s.rect(x + 28, y + 42, 28, 30, '#ffffff', INK), cap2(s, x + 160, y + 124, t)
    x, y = 30, 190
    s.rect(x + 80, y + 20, 200, 60, STEEL, INK), [poly(s, [(x + 80 + 6 * i, y + 80), (x + 85 + 6 * i, y + 85), (x + 86 + 6 * i, y + 80)], STEEL, INK, .6) for i in range(33)], s.rect(x + 76, y + 12, 208, 12, BRASS, INK), poly(s, [(x, y + 14), (x + 82, y + 14), (x + 82, y + 78), (x + 60, y + 88), (x + 10, y + 82)], GRAIN), s.rect(x + 28, y + 34, 28, 30, '#ffffff', INK), cap2(s, x + 170, y + 116, 'tenon saw'), label(s, x + 260, y - 6, 'stiff back', x + 240, y + 16, 'middle', 13)
    s.path('M 470 270 L 470 196 L 640 196 L 640 270', DARK, 7), s.line(466, 268, 644, 268, INK, 2.4), s.rect(400, 258, 66, 20, GRAIN, INK), cap2(s, 540, 306, 'coping saw'), s.save('wood-saws.svg', OUT)

    s = Svg(640, 200, 'Rip teeth and cross-cut teeth')
    for i in range(5):
        x = 50 + 46 * i
        poly(s, [(x, 40), (x + 40, 40), (x + 32, 110), (x + 8, 110)], STEEL), s.line(x + 8, 110, x + 32, 110, RED, 4)
        x = 370 + 46 * i
        poly(s, [(x, 40), (x + 40, 40), (x + (6 if i % 2 else 34), 112)], STEEL), s.line(x + (40 if i % 2 else 0), 40, x + (6 if i % 2 else 34), 112, RED, 3)
    s.text(160, 146, 'rip teeth', size=16, weight='700'), s.text(160, 168, 'a row of small chisels', size=14), s.text(480, 146, 'cross-cut teeth', size=16, weight='700'), s.text(480, 168, 'a row of small knives', size=14), s.save('wood-teeth.svg', OUT)

    s = Svg(700, 140, 'Pieces from a board')
    k = 640 / 2400
    for i in range(5):
        grain(s, 30 + 453 * k * i, 40, 450 * k - 1, 46, 3), s.text(30 + 453 * k * i + 60, 69, '450', size=15, weight='700')
    s.rect(30 + 2265 * k, 40, 135 * k, 46, '#e5e7eb', INK), s.text(30 + 2332 * k, 108, '135 left', size=13.5, weight='700'), s.text(300, 108, 'a cut of 3 mm after each piece', size=13.5), dim(s, 30, 28, 670, 28, '2400 mm'), s.save('wood-ex1.svg', OUT)
    s = Svg(700, 170, 'A board that is too short')
    s.rect(40, 44, 560, 40, WOOD, INK), s.text(320, 34, 'the board: 1800 mm', size=14, weight='700')
    for i in range(4):
        s.rect(40 + 148 * i, 94, 140, 40, '#bfdbfe', INK), s.text(110 + 148 * i, 119, '450', size=15, weight='700')
        if i < 3:
            s.rect(180 + 148 * i, 94, 8, 40, RED)
    s.line(600, 36, 600, 144, RED, 2, '5 4'), s.text(640, 74, '9 mm', size=14.5, color=RED, weight='700'), s.text(646, 90, 'too short', size=13.5, color=RED), s.text(330, 158, 'needed: 1809 mm (red: the three cuts, drawn wide)', size=13.5), s.save('wood-ex2.svg', OUT)

    s = Svg(700, 300, 'A bench plane')
    poly(s, [(50, 228), (300, 228), (314, 214), (326, 228), (640, 228), (640, 206), (560, 196), (440, 160), (400, 160), (350, 206), (270, 206), (120, 206), (60, 214)], STEEL)
    poly(s, [(326, 226), (352, 206), (400, 160), (420, 160), (420, 206)], DARK), poly(s, [(308, 230), (316, 230), (440, 106), (432, 100)], BLUE), poly(s, [(316, 214), (322, 218), (424, 108), (416, 102)], '#94a3b8'), poly(s, [(336, 184), (346, 188), (414, 112), (402, 104)], BRASS)
    s.path('M 120 206 C 120 180 96 176 100 154 C 104 134 148 134 152 154 C 156 176 132 180 132 206 Z', INK, 1.4, GRAIN), s.path('M 500 180 C 494 140 470 110 482 90 L 520 90 C 526 120 548 150 552 194 Z', INK, 1.4, GRAIN)
    for x, y, t, p, q, a in ((200, 274, 'sole', 200, 226, 'middle'), (320, 278, 'mouth', 316, 226, 'middle'), (470, 60, 'iron (the blade)', 432, 108, 'middle'), (260, 96, 'cap iron', 396, 134, 'middle'), (240, 140, 'lever cap', 362, 160, 'middle'), (440, 270, 'frog', 400, 190, 'middle'), (120, 110, 'front knob', 126, 148, 'middle'), (600, 90, 'handle', 524, 120, 'middle')):
        label(s, x, y, t, p, q, a, 14)
    s.save('wood-plane.svg', OUT)

    s = Svg(700, 330, 'Three lengths of plane')
    for y, L, t in ((60, 110, 'smoothing plane, 250 mm'), (160, 158, 'jack plane, 350 mm'), (260, 250, 'try plane, 550 mm')):
        pts = [(40 + 6 * i, y + 20 + 9 * sin(2 * PI * i * 6 / 200)) for i in range(101)]
        poly(s, pts + [(640, y + 50), (40, y + 50)], WOOD)
        x = 330
        r = lambda q: y + 20 + 9 * sin(2 * PI * (q - 40) / 200)  # noqa: E731,B023
        if L < 200:
            a, b = (x, r(x)), (x + L, r(x + L))
            m = max(max(((r(a[0] + (b[0] - a[0]) * j / 40) * -1) - (a[1] + (b[1] - a[1]) * j / 40) * -1) for j in range(41)), 0)
            a, b = (a[0], a[1] - m), (b[0], b[1] - m)
        else:
            a, b = (x, y + 11), (x + L, y + 11)
        poly(s, [a, b, (b[0], b[1] - 18), (a[0], a[1] - 18)], STEEL), s.text(44, y - 14, t, size=14.5, anchor='start', weight='700')
    s.save('wood-planes.svg', OUT)

    s = Svg(700, 300, 'Wood chisels and a mallet')
    for i, (t, w, kind) in enumerate((('firmer', 26, 0), ('bevel-edge', 26, 1), ('mortise', 16, 2))):
        y = 50 + 80 * i
        s.rect(30, y - 13, 110, 26, GRAIN, INK), s.rect(140, y - 9, 16, 18, BRASS, INK), poly(s, [(156, y - 6), (180, y - w / 2), (330, y - w / 2), (330, y + w / 2), (180, y + w / 2), (156, y + 6)], STEEL)
        if kind == 1:
            s.line(182, y - 7, 330, y - 7, INK, 1), s.line(182, y + 7, 330, y + 7, INK, 1)
        s.line(312, y - w / 2, 312, y + w / 2, INK, 1.2), s.text(180, y + 34, t, size=14.5, weight='700')
        X = 400
        poly(s, [(X - 24, y + 6), (X + 24, y + 6), (X + 24, y - 6), (X - 24, y - 6)] if kind == 0 else [(X - 24, y + 6), (X + 24, y + 6), (X + 24, y + 2), (X + 12, y - 6), (X - 12, y - 6), (X - 24, y + 2)] if kind == 1 else [(X - 12, y + 16), (X + 12, y + 16), (X + 12, y - 16), (X - 12, y - 16)], DARK)
    s.text(400, 24, 'end view', size=13), grain(s, 540, 50, 110, 66, 4, WOOD), s.rect(586, 116, 18, 130, GRAIN, INK), s.text(595, 274, 'mallet', size=14.5, weight='700'), s.save('wood-chisels.svg', OUT)

    s = Svg(660, 250, 'Two angles on a chisel')
    k = 26
    h = 4 * k
    tip = (40, 190)
    a = rad(25)
    q = 34
    top = (tip[0] + q * cos(rad(30)), tip[1] - q * sin(rad(30)))
    r = (h - q * sin(rad(30))) / math.tan(a)
    poly(s, [tip, top, (top[0] + r, tip[1] - h), (600, tip[1] - h), (600, tip[1])], STEEL), s.line(*tip, *top, RED, 5), s.line(*top, top[0] + r, tip[1] - h, BLUE, 4)
    s.text(150, 60, '1. ground at 25°', size=15.5, color=BLUE, weight='700'), s.line(170, 68, 190, 116, BLUE, 1.2), s.text(40, 226, '2. honed at 30°, only at the tip', size=15.5, color=RED, anchor='start', weight='700'), s.text(460, 145, 'the end of the chisel', size=14), s.save('wood-bevel.svg', OUT)

    s = Svg(680, 210, 'Two slopes on a 4 mm chisel')
    for x, L, t, c in ((30, 4 / sin(rad(25)), '25°: sharp', GREEN), (390, 6, '42°: too blunt', RED)):
        k = 20
        b = math.sqrt(L * L - 16) * k
        poly(s, [(x, 150), (x + b, 70), (x + 250, 70), (x + 250, 150)], STEEL), s.line(x, 150, x + b, 70, c, 4), dim(s, x + 226, 72, x + 226, 148, ''), s.text(x + 216, 115, '4 mm', size=13.5, color=GREEN, anchor='end', weight='700'), s.text(x + b / 2 - 8, 92, f'{L:.1f} mm' if L != 6 else '6 mm', size=14, anchor='end', color=c, weight='700'), s.text(x + 125, 184, t, size=15.5, color=c, weight='700')
    s.save('wood-ex3.svg', OUT)

    s = Svg(700, 300, 'Tools for making holes')
    s.path('M 120 40 L 120 80 L 190 80 L 190 170 L 120 170 L 120 200', DARK, 9), s.rect(96, 20, 48, 18, GRAIN, INK), s.rect(178, 100, 24, 50, GRAIN, INK), s.rect(108, 196, 24, 26, STEEL, INK), s.path('M 120 222 l 8 6 l -16 8 l 16 8 l -16 8 l 8 6', INK, 3.4), s.text(130, 288, 'brace and bit', size=15, weight='700')
    s.rect(334, 20, 22, 46, GRAIN, INK), s.rect(341, 66, 8, 110, DARK, INK), gear(s, 384, 112, 32, 20, STEEL), s.line(384, 112, 424, 140, DARK, 6), s.circle(426, 142, 8, GRAIN, INK), s.rect(334, 176, 22, 28, STEEL, INK), s.rect(342, 204, 6, 44, INK), s.text(370, 288, 'hand drill', size=15, weight='700')
    s.path('M 566 40 C 540 60 556 100 560 120 L 580 120 C 584 100 600 60 574 40 Z', INK, 1.4, GRAIN), s.rect(566, 120, 8, 70, STEEL, INK), poly(s, [(566, 190), (574, 190), (570, 212)], STEEL), s.text(570, 288, 'bradawl', size=15, weight='700'), s.save('wood-boring.svg', OUT)

    s = Svg(720, 270, 'Clamps and a claw hammer')
    s.path('M 60 60 L 150 60 L 150 200 L 60 200', DARK, 14), s.rect(54, 56, 26, 24, DARK, INK), grain(s, 40, 80, 70, 60, 3), s.rect(62, 146, 8, 78, STEEL, INK), s.rect(46, 140, 40, 8, STEEL, INK), s.line(46, 224, 88, 224, INK, 5), s.text(96, 256, 'G-clamp', size=15, weight='700')
    s.rect(220, 170, 240, 14, DARK, INK), s.rect(232, 110, 18, 76, STEEL, INK), s.rect(410, 110, 18, 76, STEEL, INK), s.rect(428, 124, 46, 8, STEEL, INK), s.line(474, 112, 474, 146, INK, 5), grain(s, 250, 106, 160, 54, 4), s.text(340, 256, 'sash clamp', size=15, weight='700')
    grain(s, 520, 200, 180, 30, 2), s.rect(560, 186, 40, 14, GRAIN, INK), s.path('M 616 200 L 616 158', INK, 4), s.line(608, 157, 624, 157, INK, 4), s.path('M 618 162 C 596 162 580 172 578 186 L 566 186 C 566 160 566 140 580 128 L 604 128 L 604 146 C 600 150 604 154 618 156 Z', INK, 1.4, DARK), poly(s, [(582, 130), (600, 130), (640, 24), (624, 18)], GRAIN), s.text(610, 256, 'claw hammer', size=15, weight='700'), s.save('wood-holding.svg', OUT)

    s = Svg(720, 240, 'Four joints')
    L2 = '#e7b98a'
    grain(s, 20, 60, 90, 36, 3), grain(s, 110, 60, 30, 110, 2, L2), s.text(80, 214, 'butt', size=15, weight='700')
    grain(s, 190, 96, 130, 32, 3), grain(s, 240, 40, 32, 140, 2, L2), s.line(240, 96, 272, 96, RED, 2.4), s.line(240, 128, 272, 128, RED, 2.4), s.text(256, 214, 'halving', size=15, weight='700')
    grain(s, 366, 70, 70, 66, 4), s.rect(436, 92, 34, 22, WOOD, INK), s.rect(490, 40, 44, 140, L2, INK), s.rect(490, 92, 34, 22, '#ffffff', INK), arrow(s, 474, 103, 488, 103, RED, 2), s.text(440, 214, 'mortise and tenon', size=15, weight='700')
    grain(s, 630, 50, 66, 120, 5, L2), s.rect(570, 50, 60, 120, WOOD, INK)
    for y in (62, 118):
        poly(s, [(630, y + 8), (662, y), (662, y + 40), (630, y + 32)], WOOD)
    s.text(634, 214, 'dovetail', size=15, weight='700'), s.save('wood-joints.svg', OUT)

    s = Svg(520, 230, 'A tenon one third of the thickness')
    for i, (c, t) in enumerate((('#e5e7eb', 'cut away'), (WOOD, 'tenon'), ('#e5e7eb', 'cut away'))):
        s.rect(120, 24 + 60 * i, 240, 60, c, INK, 1.4), s.text(240, 59 + 60 * i, t, size=15, weight='700'), dim(s, 380, 26 + 60 * i, 380, 82 + 60 * i, '12 mm')
    dim(s, 100, 26, 100, 202, ''), s.text(90, 118, '36 mm', size=14, color=GREEN, anchor='end', weight='700'), s.save('wood-ex4.svg', OUT)

    s = Svg(700, 330, 'The stages of a stool')
    for i, t in enumerate(('rough wood', '1. planed', '2. marked', '3. sawn to length', '4. joints cut', '5–7. glued and finished')):
        x, y = 30 + 230 * (i % 3), 20 + 160 * (i // 3)
        if i == 0:
            poly(s, [(x, y + 42), (x + 60, y + 36), (x + 120, y + 44), (x + 180, y + 38), (x + 178, y + 80), (x + 110, y + 74), (x + 50, y + 82), (x + 2, y + 76)], '#d6a76a')
        elif i < 4:
            grain(s, x, y + 38, 180, 40, 4)
            if i == 1:
                s.line(x, y + 78, x + 180, y + 78, RED, 4)
            if i == 2:
                [s.line(x + 60 * j, y + 34, x + 60 * j, y + 82, BLUE, 2.4, '5 3') for j in (1, 2)]
            if i == 3:
                [s.rect(x + 60 * j - 3, y + 34, 7, 50, '#ffffff') for j in (1, 2)]
        elif i == 4:
            grain(s, x, y + 46, 70, 36, 3), s.rect(x + 70, y + 58, 24, 12, WOOD, INK), s.rect(x + 124, y + 6, 34, 110, L2, INK), s.rect(x + 124, y + 58, 24, 12, '#ffffff', INK)
        else:
            s.rect(x + 20, y + 10, 140, 16, WOOD, INK), s.rect(x + 34, y + 26, 14, 90, L2, INK), s.rect(x + 132, y + 26, 14, 90, L2, INK), s.rect(x + 48, y + 64, 84, 12, WOOD, INK)
        s.text(x + 90, y + 138, t, size=14.5, weight='700')
    s.save('wood-ex5.svg', OUT)


def cap2(s, x, y, t):
    s.text(x, y, t, size=14.5, weight='700')


if __name__ == '__main__':
    safety(), measure1(), measure2(), fitting(), wood()
    print('MEG 111 lessons: every number checked')
