"""Check the numbers in the workshop lessons, then draw their pictures.

    python3 scripts/diagrams/workshop.py

Run from the vault root. Lessons: engineering-drawing-and-workshop-practice/06 (sheet metal), 11 and 12 (gas welding),
13 and 14 (machine shop). Output: engineering-drawing-and-workshop-practice/images/*.svg.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lab_100 import BLUE, GREEN, GREY, INK, ORANGE, PI, RED, arrow, cos, near, rad, shown, sin  # noqa: E402
from svgkit import Svg  # noqa: E402

OUT = 'engineering-drawing-and-workshop-practice/images'
STEEL, DARK, HOT, BRASS, PALE, WOOD = '#cbd5e1', '#64748b', '#fb923c', '#eab308', '#e0f2fe', '#f5deb3'
MAROON = '#7f1d1d'


# ------------------------------------------------------------------ helpers
def poly(s, pts, fill=STEEL, stroke=INK, width=1.6):
    s.path('M ' + ' L '.join(f'{x:.1f} {y:.1f}' for x, y in pts) + ' Z', stroke, width, fill)


def label(s, x, y, t, px=None, py=None, anchor='middle', size=13, color=INK):
    """Text at (x, y), with a thin leader line to (px, py)."""
    if px is not None:
        ly = y - 4 if anchor != 'middle' else (y + 5 if py > y else y - 14)
        lx = x + (-4 if anchor == 'start' else 4 if anchor == 'end' else 0)
        s.line(lx, ly, px, py, GREY, 1.2), s.circle(px, py, 2.4, GREY)
    s.text(x, y, t, size=size, color=color, anchor=anchor, weight='600')


def dim(s, x1, y1, x2, y2, t, color=GREEN, off=0, size=13):
    """A dimension line with an arrow at both ends."""
    arrow(s, x1, y1, x2, y2, color, 1.5), arrow(s, x2, y2, x1, y1, color, 1.5)
    if abs(y1 - y2) < 1:
        s.text((x1 + x2) / 2, y1 - 6 + off, t, size=size, color=color, weight='700')
    else:
        s.text(x1 + 8 + off, (y1 + y2) / 2 + 4, t, size=size, color=color, anchor='start', weight='700')


def compare(name, title, rows, unit, limit=None, note=None):
    """Bars, with a limit line if there is one. rows: (label, value, colour)."""
    s = Svg(560, 52 + 44 * len(rows) + (26 if note else 0) + (16 if limit else 0), title)
    top = max([v for _, v, _ in rows] + [limit[1] if limit else 0])
    X = lambda v: 170 + 290 * v / top  # noqa: E731
    y0 = 40 if limit else 24
    for i, (l, v, c) in enumerate(rows):
        y = y0 + 44 * i
        s.text(160, y + 19, l, size=13.5, anchor='end', weight='700'), s.rect(170, y, X(v) - 170, 28, c, opacity=.85)
        s.text(X(v) - 8 if limit else X(v) + 8, y + 19, f'{v:g} {unit}', size=13.5, color='#ffffff' if limit else INK, anchor='end' if limit else 'start', weight='700')
    if limit:
        s.line(X(limit[1]), 26, X(limit[1]), y0 + 44 * len(rows) - 8, RED, 2, '5 4'), s.text(X(limit[1]), 18, limit[0], size=13, color=RED, weight='700')
    if note:
        s.text(280, y0 + 44 * len(rows) + 18, note, size=13)
    s.save(name, OUT)


def gear(s, x, y, r, n, fill, depth=7, turn=0.0):
    pts = []
    for i in range(n):
        a = 2 * PI * i / n + turn
        for d, q in ((0, r), (.42, r - depth), (.55, r - depth)):
            pts.append((x + q * cos(a + d * 2 * PI / n), y + q * sin(a + d * 2 * PI / n)))
    poly(s, pts, fill)


def turning(s, x, y, r, a0=200, a1=330, color=BLUE):
    """A curved arrow about (x, y). Angles in degrees, clockwise on the screen."""
    p = lambda a: (x + r * cos(rad(a)), y + r * sin(rad(a)))  # noqa: E731
    big = 1 if abs(a1 - a0) > 180 else 0
    s.path(f'M {p(a0)[0]:.1f} {p(a0)[1]:.1f} A {r} {r} 0 {big} {1 if a1 > a0 else 0} {p(a1)[0]:.1f} {p(a1)[1]:.1f}', color, 2.4)
    e = 1 if a1 > a0 else -1
    q = p(a1 - e * 9)
    arrow(s, *q, *p(a1), color, 2.4)


def flame(s, x, y, kind, k=1.0, angle=0, words=False):
    """A flame whose nozzle ends at (x, y), pointing right (angle turns it, in degrees)."""
    def P(u, v):
        a = rad(angle)
        return f'{x + k * (u * cos(a) - v * sin(a)):.1f} {y + k * (u * sin(a) + v * cos(a)):.1f}'

    def cone(L, h, fill, stroke='none'):
        s.path(f'M {P(0, -h)} Q {P(L * .55, -h)} {P(L, 0)} Q {P(L * .55, h)} {P(0, h)} Z', stroke, 1, fill)
    L, feather, inner, h = {'n': (150, 0, 38, 7), 'c': (175, 82, 38, 7), 'o': (112, 0, 24, 5)}[kind]
    cone(L, 17, '#bfdbfe')
    if feather:
        cone(feather, 11, '#f8fafc', '#94a3b8')
    cone(inner, h, '#2563eb')


def cylinder(s, x, y, w, h, color, name, level=None):
    """A gas cylinder with its top at y. level: the part that is still full."""
    s.path(f'M {x} {y + h} L {x} {y + 26} Q {x} {y + 6} {x + w * .32} {y} L {x + w * .68} {y} Q {x + w} {y + 6} {x + w} {y + 26} L {x + w} {y + h} Z', INK, 1.8, '#ffffff' if level is not None else color)
    if level is not None:
        t = y + 26 + (h - 26) * (1 - level)
        s.rect(x + 2, t, w - 4, y + h - t - 1, color)
    s.rect(x + w / 2 - 7, y - 16, 14, 16, BRASS, INK, 1.4)
    if name:
        s.text(x + w / 2, y + h + 18, name, size=13.5, weight='700')


# ------------------------------------------------------------------ gas welding
def weld1():
    near(50 * 80, 4000), near(50 * 200, 10000), near(4000 / 500, 8), near(5600 / 7, 800), near(2.5 * 300, 750), near(750 - 300, 450)
    near(40 * 150, 6000), near(6000 / 400, 15), near(4200 / 7, 600), near(2.5 * 200 - 200, 300)
    compare('weld-temps.svg', 'How hot the flames are', [('steel melts', 1500, DARK), ('propane + oxygen', 2800, BLUE), ('acetylene + oxygen', 3200, RED)], '°C')

    s = Svg(660, 400, 'A gas welding set')
    cylinder(s, 70, 130, 64, 220, '#334155', 'oxygen'), cylinder(s, 190, 165, 80, 185, MAROON, 'acetylene')
    for x, y, c in ((102, 114, BLUE), (230, 149, RED)):
        s.rect(x - 14, y - 34, 28, 18, '#94a3b8', INK, 1.4), s.circle(x - 13, y - 48, 12, '#ffffff', INK), s.circle(x + 13, y - 48, 12, '#ffffff', INK)
        s.line(x - 13, y - 48, x - 7, y - 54, RED, 1.6), s.line(x + 13, y - 48, x + 8, y - 54, RED, 1.6)
        s.rect(x + 14, y - 31, 26, 12, GREEN, INK, 1.2)
    s.path('M 142 89 C 330 40 330 250 452 262', BLUE, 5), s.path('M 270 124 C 370 130 330 290 452 280', RED, 5)
    s.rect(452, 256, 90, 30, BRASS, INK, 1.6), s.circle(470, 250, 7, BLUE, INK), s.circle(470, 292, 7, RED, INK)
    s.path('M 542 271 L 585 271 L 606 292', BRASS, 9), flame(s, 608, 295, 'n', .38, 45)
    label(s, 150, 30, 'regulator, with two gauges', 104, 60, 'start'), label(s, 300, 60, 'flashback arrestor', 141, 88, 'start')
    label(s, 420, 140, 'hoses', 324, 153, 'start'), label(s, 560, 214, 'blowpipe (torch)', 520, 258), label(s, 545, 340, 'nozzle and flame', 600, 286)
    label(s, 400, 330, 'control valves', 468, 296), label(s, 40, 100, 'valve', 95, 121, 'end')
    s.text(330, 386, 'blue: oxygen. Red: acetylene.', size=13)
    s.save('weld-set.svg', OUT)

    s = Svg(540, 270, 'A regulator with two gauges')
    s.rect(215, 150, 110, 60, '#94a3b8', INK, 2), s.rect(255, 210, 30, 34, DARK, INK, 1.6), s.line(240, 244, 300, 244, INK, 5)
    for x, a, t, u, c in ((170, 200 + 140 * .5, '120 bar', 'left in the cylinder', INK), (370, 200 + 140 * .25, '0.3 bar', 'going to the hose', GREEN)):
        s.circle(x, 90, 50, '#ffffff', INK)
        for i in range(8):
            q = rad(200 + 20 * i)
            s.line(x + 44 * cos(q), 90 + 44 * sin(q), x + 36 * cos(q), 90 + 36 * sin(q), INK, 1.4)
        s.line(x, 90, x + 34 * cos(rad(a)), 90 + 34 * sin(rad(a)), RED, 2.6), s.circle(x, 90, 4, INK), s.text(x, 122, t, size=14, weight='700')
        s.text(x, 26, u, size=13.5, color=c, weight='700')
    s.path('M 185 137 L 230 150', INK, 6), s.path('M 355 137 L 310 150', INK, 6)
    arrow(s, 90, 180, 210, 180, INK, 4), s.text(95, 168, 'from the cylinder', size=13), arrow(s, 330, 180, 450, 180, GREEN, 4), s.text(455, 168, 'to the hose', size=13)
    label(s, 350, 249, 'adjusting screw', 302, 244, 'start'), s.save('weld-regulator.svg', OUT)

    s = Svg(600, 330, 'The three flames')
    for i, (k, t, u, c) in enumerate((('n', 'neutral', 'equal gases, one clear cone', GREEN), ('c', 'carburising', 'too much acetylene, a white feather', ORANGE), ('o', 'oxidising', 'too much oxygen, short and pointed', RED))):
        y = 62 + 100 * i
        s.rect(150, y - 9, 62, 18, BRASS, INK, 1.4), flame(s, 212, y, k, 1.25)
        s.text(136, y - 2, t, size=15, color=c, anchor='end', weight='700'), s.text(212, y + 40, u, size=13, anchor='start')
    label(s, 330, 24, 'inner cone', 240, 60), label(s, 480, 34, 'outer envelope', 385, 60), label(s, 460, 138, 'feather', 300, 160)
    s.save('weld-flames.svg', OUT)

    s = Svg(460, 300, 'Oxygen left in a cylinder')
    for x, l, t, u in ((90, 1, '200 bar', '10 000 litres'), (290, .4, '80 bar', '4000 litres')):
        cylinder(s, x, 60, 80, 170, '#60a5fa', None, l), s.text(x + 40, 32, t, size=15, weight='700'), s.text(x + 40, 254, u, size=15, color=BLUE, weight='700')
    s.text(230, 286, 'space inside: 50 litres', size=13.5), s.save('weld-ex1.svg', OUT)

    s = Svg(540, 150, '4000 litres in hours')
    for i in range(8):
        s.rect(30 + 60 * i, 50, 60, 42, '#bfdbfe', INK, 1.4), s.text(60 + 60 * i, 76, 500, size=14, weight='700'), s.text(60 + 60 * i, 112, f'hour {i + 1}', size=12)
    s.text(270, 32, '4000 litres', size=15, color=BLUE, weight='700'), s.save('weld-ex2.svg', OUT)
    compare('weld-ex3.svg', 'The one-seventh rule', [('the nozzle needs', 900, RED), ('safe limit', 800, GREEN)], 'litres an hour', ('limit: 800', 800))

    s = Svg(560, 230, 'Where the oxygen comes from')
    s.rect(40, 100, 90, 24, BRASS, INK, 1.6), flame(s, 130, 112, 'n', 2.2)
    label(s, 150, 34, 'inner cone: 300 litres from the cylinder', 170, 110, 'start', color=BLUE)
    for x in (260, 320, 380):
        arrow(s, x, 185, x - 10, 142, GREEN, 2.4)
    s.text(320, 208, 'envelope: 450 litres from the air', size=13.5, color=GREEN, weight='700'), s.save('weld-ex4.svg', OUT)


def weld2():
    near(600 / 100, 6), near(300 * 6 / 60, 30), near(2 * 2 * 500, 2000), shown(PI * 4 / 4, '3.14'), shown(2000 / (PI * 4 / 4), '637')
    h = 4 * math.tan(rad(30))
    shown(math.tan(rad(30)), '0.577'), shown(h, '2.31'), shown(2 * h, '4.62'), shown(h * 4, '9.24'), shown(PI * 9 / 4, '7.07'), shown(h * 4 * 300 / (PI * 9 / 4), '392')
    near(300 * 12e-6 * 500, 1.8)
    near(720 / 90, 8), near(250 * 12 / 60, 50), shown(PI * 1.5 ** 2 / 4, '1.767'), shown(1.5 * 1.5 * 400 / (PI * 1.5 ** 2 / 4), '509'), near(500 * 12e-6 * 400, 2.4)

    s = Svg(640, 330, 'The five joints')
    for i, t in enumerate(('butt', 'lap', 'tee', 'corner', 'edge')):
        x, y = 30 + 210 * (i % 3) + (105 if i > 2 else 0), 40 + 150 * (i // 3)
        s.text(x + 80, y + 110, t, size=15, weight='700')
        R = lambda a, b, w, h: s.rect(x + a, y + b, w, h, STEEL, INK, 1.6)  # noqa: E731,B023
        if t == 'butt':
            R(0, 45, 76, 18), R(84, 45, 76, 18), s.path(f'M {x + 72} {y + 44} Q {x + 80} {y + 34} {x + 88} {y + 44} L {x + 84} {y + 64} L {x + 76} {y + 64} Z', INK, 1, HOT)
        elif t == 'lap':
            R(0, 55, 110, 18), R(50, 37, 110, 18), poly(s, [(x + 50, y + 37), (x + 50, y + 55), (x + 32, y + 55)], HOT)
        elif t == 'tee':
            R(0, 65, 160, 18), R(71, 0, 18, 65), poly(s, [(x + 71, y + 65), (x + 53, y + 65), (x + 71, y + 47)], HOT), poly(s, [(x + 89, y + 65), (x + 107, y + 65), (x + 89, y + 47)], HOT)
        elif t == 'corner':
            R(20, 65, 100, 18), R(120, 0, 18, 65), poly(s, [(x + 120, y + 65), (x + 138, y + 65), (x + 138, y + 83), (x + 120, y + 83)], HOT)
        else:
            R(20, 30, 110, 18), R(20, 48, 110, 18), s.path(f'M {x + 130} {y + 30} Q {x + 146} {y + 48} {x + 130} {y + 66} Z', INK, 1, HOT)
    s.save('weld-joints.svg', OUT)

    s = Svg(600, 210, 'Edges for thin and thick plate')
    s.rect(40, 90, 95, 16, STEEL, INK, 1.6), s.rect(145, 90, 95, 16, STEEL, INK, 1.6), s.text(140, 140, 'up to about 3 mm:', size=13.5, weight='700'), s.text(140, 160, 'square edges, small gap', size=13.5)
    poly(s, [(330, 70), (412, 70), (440, 118), (330, 118)]), poly(s, [(556, 70), (474, 70), (446, 118), (556, 118)])
    s.text(443, 150, 'thicker: a V', size=13.5, weight='700'), s.path('M 420 84 Q 443 72 466 84', GREEN, 1.8), s.text(443, 58, '60° to 80°', size=13.5, color=GREEN, weight='700')
    s.text(300, 194, 'The V lets the flame reach the bottom.', size=13), s.save('weld-edges.svg', OUT)

    s = Svg(660, 250, 'Leftward and rightward welding')
    for x0, t, d, u in ((20, 'leftward', -1, 'the rod goes first: thin plate'), (345, 'rightward', 1, 'the torch goes first: thick plate')):
        s.rect(x0, 160, 295, 16, STEEL, INK, 1.6)
        p = x0 + 148
        # the finished weld lies behind the direction of travel; the torch is always in the right hand, tilted to the right
        bead = (p, x0 + 285) if d < 0 else (x0 + 10, p)
        s.path(f'M {bead[0]} 160 Q {(bead[0] + bead[1]) / 2} 146 {bead[1]} 160 Z', INK, 1, HOT)
        s.circle(p, 160, 7, RED, INK)
        s.path(f'M {p + 92} 62 L {p + 24} 130', BRASS, 9), flame(s, p + 21, 133, 'n', .26, 135)
        s.line(p - 105, 95, p - 8, 154, DARK, 4)
        s.text(p + 98, 54, 'torch', size=13, weight='600'), s.text(p - 112, 88, 'rod', size=13, weight='600')
        arrow(s, p - 45 * d, 200, p + 45 * d, 200, BLUE, 3), s.text(x0 + 148, 24, t, size=15.5, weight='700'), s.text(x0 + 148, 230, u, size=13.5)
    s.text(118, 204, 'moves', size=13, color=BLUE, anchor='end'), s.text(444, 204, 'moves', size=13, color=BLUE, anchor='end')
    s.save('weld-directions.svg', OUT)

    s = Svg(600, 210, 'A bead seen from above')
    s.rect(30, 40, 540, 62, STEEL, INK, 1.6), s.rect(30, 106, 540, 62, STEEL, INK, 1.6)
    for i in range(19):
        x = 560 - 17 * i
        s.path(f'M {x} 86 Q {x - 22} 104 {x} 122', '#c2410c', 2.4)
    s.path('M 566 86 L 240 86 Q 218 104 240 122 L 566 122', INK, 1.4), s.circle(236, 104, 15, RED, INK), s.line(110, 62, 224, 100, DARK, 5)
    for x in (60, 130):
        s.circle(x, 104, 7, HOT, INK)
    label(s, 260, 28, 'pool', 238, 90), label(s, 110, 28, 'rod', 130, 66), label(s, 440, 28, 'finished bead', 430, 86), label(s, 100, 192, 'tacks', 130, 112)
    arrow(s, 330, 188, 230, 188, BLUE, 3), s.text(345, 192, 'direction of travel', size=13, color=BLUE, anchor='start'), s.save('weld-bead.svg', OUT)

    s = Svg(560, 150, 'A seam of 600 mm')
    for i in range(6):
        s.rect(30 + 83 * i, 50, 83, 36, '#fed7aa', INK, 1.4), s.text(71 + 83 * i, 73, '100 mm', size=13, weight='700'), s.text(71 + 83 * i, 106, f'minute {i + 1}', size=12), s.text(71 + 83 * i, 126, '5 litres', size=12, color=BLUE)
    s.text(280, 32, '600 mm at 100 mm a minute', size=14, weight='700'), s.save('weld-ex5.svg', OUT)

    s = Svg(560, 230, 'A square gap and the rod that fills it')
    s.rect(60, 40, 70, 40, STEEL, INK, 1.6), s.rect(130, 40, 40, 40, HOT, INK, 1.6), s.rect(170, 40, 70, 40, STEEL, INK, 1.6)
    s.text(150, 32, '2 mm', size=13, color=GREEN, weight='700'), s.text(250, 65, '2 mm', size=13, color=GREEN, anchor='start', weight='700')
    s.circle(400, 60, 20, DARK, INK), s.text(430, 65, '2 mm across', size=13, color=GREEN, anchor='start', weight='700')
    s.rect(60, 125, 340, 12, HOT, INK, 1.2), s.text(410, 136, 'gap: 500 mm', size=13.5, anchor='start', weight='700')
    s.rect(60, 165, 340 * 637 / 500 * .999, 10, DARK, INK, 1.2), s.text(60, 200, 'rod: 637 mm (thinner in area, so it is longer)', size=13.5, anchor='start', weight='700'), s.save('weld-ex6.svg', OUT)

    s = Svg(480, 270, 'A V groove')
    k = 36
    w = h * k
    poly(s, [(40, 80), (240 - w, 80), (240, 80 + 4 * k), (40, 80 + 4 * k)]), poly(s, [(440, 80), (240 + w, 80), (240, 80 + 4 * k), (440, 80 + 4 * k)])
    poly(s, [(240 - w, 80), (240 + w, 80), (240, 80 + 4 * k)], HOT), s.line(240, 80, 240, 224, INK, 1.4, '5 4')
    dim(s, 240 - w, 60, 240 + w, 60, '4.62 mm'), dim(s, 60, 82, 60, 222, '4 mm'), s.text(252, 160, '30°', size=13, anchor='start', weight='700'), s.text(228, 160, '30°', size=13, anchor='end', weight='700')
    s.text(240, 252, 'area = ½ × 4.62 × 4 = 9.24 mm²', size=14, weight='700'), s.save('weld-ex7.svg', OUT)

    s = Svg(660, 330, 'Good and bad welds in section')
    for i, t in enumerate(('good weld', 'did not go through', 'undercut', 'gas holes (porosity)', 'burn-through', 'lack of fusion')):
        x, y = 20 + 215 * (i % 3), 40 + 145 * (i // 3)
        s.rect(x, y + 30, 90, 34, STEEL, INK, 1.6), s.rect(x + 100, y + 30, 90, 34, STEEL, INK, 1.6)
        c, top = x + 95, y + 30
        V = f'M {c - 26} {top}'
        if i == 0 or i == 3:
            s.path(f'{V} Q {c} {top - 16} {c + 26} {top} L {c + 7} {top + 34} Q {c} {top + 41} {c - 7} {top + 34} Z', INK, 1.2, HOT)
            if i == 3:
                for a, b in ((-8, 5), (6, 12), (-2, 22), (10, 2), (-13, -2)):
                    s.circle(c + a, top + b, 3, '#ffffff', INK)
        elif i == 1:
            s.path(f'{V} Q {c} {top - 16} {c + 26} {top} L {c + 5} {top + 16} L {c - 5} {top + 16} Z', INK, 1.2, HOT), s.circle(c, top + 26, 15, 'none', RED)
        elif i == 2:
            s.path(f'{V} Q {c} {top - 16} {c + 26} {top} L {c + 7} {top + 34} Q {c} {top + 41} {c - 7} {top + 34} Z', INK, 1.2, HOT)
            for q in (-1, 1):
                poly(s, [(c + q * 26, top - 1), (c + q * 40, top - 1), (c + q * 29, top + 11)], '#ffffff', RED)
        elif i == 4:
            s.path(f'{V} L {c + 26} {top} L {c + 16} {top + 34} Q {c + 14} {top + 62} {c} {top + 58} Q {c - 14} {top + 62} {c - 16} {top + 34} Z', INK, 1.2, HOT), s.path(f'M {c - 18} {top - 1} Q {c} {top + 26} {c + 18} {top - 1} Z', '#ffffff', 1, '#ffffff')
        else:
            s.path(f'M {c - 40} {top} Q {c} {top - 34} {c + 40} {top} Z', INK, 1.2, HOT), s.line(c - 40, top + 1, c + 40, top + 1, RED, 3)
        s.text(x + 95, y + 112, t, size=13.5, color=GREEN if i == 0 else RED, weight='700')
    s.save('weld-faults.svg', OUT)

    s = Svg(600, 190, 'Distortion')
    s.rect(30, 90, 105, 16, STEEL, INK, 1.6), s.rect(145, 90, 105, 16, STEEL, INK, 1.6), s.text(140, 140, 'before', size=14, weight='700')
    arrow(s, 268, 98, 318, 98, INK, 3)
    poly(s, [(340, 72), (450, 90), (450, 106), (340, 88)]), poly(s, [(570, 72), (460, 90), (460, 106), (570, 88)]), s.path('M 440 88 Q 455 76 470 88 L 460 106 L 450 106 Z', INK, 1.2, HOT)
    arrow(s, 425, 66, 447, 76, RED, 2.2), arrow(s, 485, 66, 463, 76, RED, 2.2), s.text(455, 54, 'the top shrinks most', size=13, color=RED), s.text(455, 140, 'after', size=14, weight='700'), s.save('weld-distortion.svg', OUT)

    s = Svg(520, 170, 'Growth of a heated strip')
    s.rect(40, 40, 400, 24, STEEL, INK, 1.6), s.text(240, 57, '300 mm, cold', size=13.5, weight='700'), s.rect(40, 90, 418, 24, HOT, INK, 1.6), s.text(240, 107, '301.8 mm, hot', size=13.5, weight='700')
    s.line(440, 32, 440, 126, GREEN, 1.4, '4 3'), s.line(458, 82, 458, 126, GREEN, 1.4, '4 3'), s.text(449, 142, '1.8 mm', size=13, color=GREEN, weight='700'), s.text(200, 158, '(the growth is drawn bigger than it is)', size=12), s.save('weld-ex8.svg', OUT)

    s = Svg(580, 190, 'Welding and brazing')
    s.rect(40, 70, 90, 36, STEEL, INK, 1.6), s.rect(140, 70, 90, 36, STEEL, INK, 1.6), s.path('M 104 70 Q 135 52 166 70 L 144 106 Q 135 112 126 106 Z', INK, 1.2, HOT)
    s.text(135, 140, 'welding: the edges melt', size=13.5, weight='700')
    s.rect(330, 82, 140, 20, STEEL, INK, 1.6), s.rect(400, 56, 140, 20, '#f0b384', INK, 1.6), s.rect(400, 76, 70, 6, BRASS, INK, .8), poly(s, [(400, 76), (400, 82), (386, 82)], BRASS, INK, .8)
    label(s, 330, 40, 'thin film of brass', 415, 79), s.text(435, 140, 'brazing: only the filler melts', size=13.5, weight='700'), s.text(435, 162, '(steel below, copper above)', size=12.5), s.save('weld-braze.svg', OUT)


# ------------------------------------------------------------------ the machine shop
def rpm(V, D):
    return 1000 * V / (PI * D)


def shop1():
    shown(rpm(25, 50), '159'), shown(PI * 50, '157.1'), shown(rpm(45, 10), '1432'), shown(rpm(45, 20), '716'), near((50 - 44) / 2 / 1.5, 2), near(200 / (.25 * 160), 5)
    shown(math.degrees(math.atan(10 / 200)), '2.86'), near(10 - 1.5, 8.5), shown(rpm(75, 30), '796'), near(180 / (.3 * 200), 3), near((60 - 44) / 2 / 2, 4), near(8 - 1.25, 6.75)

    s = Svg(560, 250, 'How a tool cuts')
    s.path('M 30 95 L 290 95 L 250 130 L 530 130 L 530 200 L 30 200 Z', INK, 1.6, STEEL)
    poly(s, [(250, 130), (292, 60), (390, 40), (390, 105), (275, 124)], DARK)
    s.path('M 250 130 L 290 95 Q 270 40 215 30 Q 175 30 180 62 Q 215 48 235 84 Z', INK, 1.4, HOT)
    label(s, 340, 28, 'tool', 340, 62), label(s, 110, 34, 'chip', 184, 42), s.text(120, 160, 'workpiece', size=14, weight='700')
    arrow(s, 150, 224, 320, 224, BLUE, 3), s.text(335, 229, 'the metal moves this way', size=13, color=BLUE, anchor='start'), dim(s, 500, 96, 500, 130, 'depth', off=-60), s.line(290, 95, 520, 95, GREY, 1, '4 3')
    s.save('shop-chip.svg', OUT)

    s = Svg(580, 270, 'Speed, feed and depth of cut')
    s.rect(40, 80, 230, 100, STEEL, INK, 1.8), s.rect(270, 94, 230, 72, '#e2e8f0', INK, 1.8), s.line(20, 130, 520, 130, GREY, 1.2, '10 4 2 4')
    # the tool cuts the shoulder and moves left
    poly(s, [(270, 166), (300, 176), (300, 236), (268, 236), (268, 182)], DARK), s.text(312, 226, 'tool', size=13.5, anchor='start', weight='700')
    arrow(s, 258, 214, 180, 214, GREEN, 3), s.text(168, 218, 'feed', size=14, color=GREEN, anchor='end', weight='700')
    arrow(s, 150, 100, 150, 160, BLUE, 3), s.text(162, 118, 'cutting speed', size=14, color=BLUE, anchor='start', weight='700')
    s.line(270, 180, 420, 180, GREY, 1, '4 3'), s.line(404, 166, 404, 180, RED, 3), s.text(414, 190, 'depth of cut', size=14, color=RED, anchor='start', weight='700')
    s.text(290, 30, 'The bar turns, so its surface comes down past the tool.', size=13.5), turning(s, 520, 130, 26, 250, 470, BLUE), s.save('shop-three.svg', OUT)

    s = Svg(560, 210, 'One turn of a 50 mm bar')
    s.circle(90, 95, 50, STEEL, INK), s.line(40, 95, 140, 95, GREEN, 1.6), s.text(90, 88, '50 mm', size=13, color=GREEN, weight='700'), turning(s, 90, 95, 62, 200, 330)
    s.line(180, 145, 337, 145, BLUE, 5), s.text(258, 134, 'one turn: 157 mm', size=14, color=BLUE, weight='700')
    s.text(360, 84, '159 turns × 157 mm', size=15, anchor='start', weight='700'), s.text(360, 108, '= 25 000 mm', size=15, anchor='start', weight='700'), s.text(360, 132, '= 25 m every minute', size=15, anchor='start', weight='700'), s.save('shop-ex1.svg', OUT)

    s = Svg(520, 240, 'Two drills with the same cutting speed')
    for x, r, n in ((140, 28, 1432), (370, 56, 716)):
        s.circle(x, 110, r, STEEL, INK), s.line(x - r, 110, x + r, 110, INK, 1.6), turning(s, x, 110, r + 14, 200, 330)
        s.text(x, 200, f'{10 if r == 28 else 20} mm: {n} rev/min', size=14.5, weight='700')
    s.text(255, 228, 'the edge moves at 45 m/min in both', size=13.5, color=BLUE), s.save('shop-ex2.svg', OUT)

    s = Svg(700, 400, 'A centre lathe')
    s.rect(30, 270, 640, 34, '#94a3b8', INK, 1.8), s.rect(50, 304, 80, 66, DARK, INK, 1.6), s.rect(560, 304, 80, 66, DARK, INK, 1.6)
    s.rect(36, 110, 150, 160, '#93c5fd', INK, 1.8), s.rect(52, 210, 60, 46, '#dbeafe', INK, 1.4)
    for i in range(3):
        s.circle(62 + 20 * i, 226, 5, INK)
    s.rect(186, 128, 34, 104, DARK, INK, 1.8), s.rect(214, 140, 16, 20, STEEL, INK, 1.4), s.rect(214, 200, 16, 20, STEEL, INK, 1.4)
    s.rect(222, 164, 270, 32, '#e2e8f0', INK, 1.6)
    s.rect(300, 252, 120, 20, '#fbbf24', INK, 1.6), s.rect(322, 236, 76, 16, '#fcd34d', INK, 1.6), s.rect(344, 208, 32, 28, BRASS, INK, 1.6), poly(s, [(344, 212), (326, 198), (344, 222)], RED)
    s.rect(300, 272, 120, 44, '#fbbf24', INK, 1.6), s.circle(330, 294, 12, '#ffffff', INK)
    poly(s, [(530, 270), (530, 150), (640, 150), (640, 270)], '#93c5fd'), poly(s, [(530, 172), (492, 180), (530, 188)], STEEL), s.circle(654, 180, 14, '#ffffff', INK), s.rect(640, 174, 12, 12, DARK, INK, 1)
    s.line(130, 326, 560, 326, INK, 5), s.line(130, 326, 560, 326, '#ffffff', 2, '5 5')
    label(s, 100, 60, 'headstock', 100, 108), label(s, 206, 86, 'chuck', 203, 126), label(s, 300, 60, 'workpiece', 300, 162), label(s, 420, 86, 'tool post and tool', 366, 206)
    label(s, 585, 60, 'tailstock', 585, 148), label(s, 480, 230, 'carriage', 420, 262), label(s, 240, 388, 'bed', 240, 304), label(s, 420, 388, 'lead screw', 450, 328), label(s, 90, 390, 'gearbox levers', 82, 232)
    s.save('shop-lathe.svg', OUT)

    s = Svg(660, 350, 'What a lathe can do')
    for i, t in enumerate(('turning', 'facing', 'parting off', 'boring', 'taper turning', 'threading')):
        x, y = 20 + 215 * (i % 3), 40 + 160 * (i // 3)
        s.rect(x, y, 16, 90, DARK, INK, 1.4), s.text(x + 95, y + 124, t, size=14.5, weight='700'), s.line(x - 6, y + 45, x + 190, y + 45, GREY, 1, '10 4 2 4')
        B = lambda *p: poly(s, [(x + a, y + b) for a, b in p], STEEL)  # noqa: E731,B023
        T = lambda px, py: poly(s, [(x + px, y + py), (x + px + 12, y + py + 6), (x + px + 12, y + py + 30), (x + px - 1, y + py + 30)], RED)  # noqa: E731,B023
        A = lambda a, b, c, d: arrow(s, x + a, y + b, x + c, y + d, BLUE, 2.6)  # noqa: E731,B023
        if i == 0:
            B((16, 20), (100, 20), (100, 28), (170, 28), (170, 62), (100, 62), (100, 70), (16, 70)), T(100, 62), A(92, 88, 50, 88)
        elif i == 1:
            B((16, 20), (150, 20), (150, 70), (16, 70)), poly(s, [(x + 150, y + 58), (x + 180, y + 66), (x + 180, y + 78), (x + 152, y + 72)], RED), A(168, 54, 168, 20)
        elif i == 2:
            B((16, 20), (110, 20), (110, 38), (118, 38), (118, 20), (165, 20), (165, 70), (118, 70), (118, 52), (110, 52), (110, 70), (16, 70)), s.rect(x + 111, y + 52, 6, 44, RED, INK, 1), A(134, 98, 134, 76)
        elif i == 3:
            B((16, 12), (120, 12), (120, 28), (60, 28), (60, 62), (120, 62), (120, 78), (16, 78)), s.rect(x + 82, y + 42, 100, 8, RED, INK, 1), poly(s, [(x + 82, y + 50), (x + 92, y + 50), (x + 84, y + 62)], RED), A(170, 68, 132, 68)
        elif i == 4:
            B((16, 14), (60, 14), (165, 32), (165, 58), (60, 76), (16, 76)), T(118, 66), A(104, 92, 70, 98)
        else:
            z = [(16, 22), (60, 22)] + [(60 + 9 * j + (4.5 if q else 0), 28 if q else 20) for j in range(12) for q in (0, 1)] + [(168, 24), (168, 66)]
            z += [(60 + 9 * j + (4.5 if q else 0), 62 if q else 70) for j in range(11, -1, -1) for q in (1, 0)] + [(60, 68), (16, 68)]
            B(*z), T(118, 68), A(106, 92, 64, 92)
    s.save('shop-lathe-jobs.svg', OUT)

    s = Svg(560, 240, 'A bar turned down in two cuts')
    k, c = 2.4, 112
    for d, x1, f, t in ((50, 420, STEEL, None), (47, 420, '#fdba74', None), (44, 420, '#e2e8f0', None)):
        s.rect(110 if d < 50 else 40, c - d * k / 2, x1 - (110 if d < 50 else 40), d * k, f, INK, 1.4)
    s.line(20, c, 450, c, GREY, 1.2, '10 4 2 4'), dim(s, 60, c - 60, 60, c + 60, '50'), dim(s, 250, c - 52.8, 250, c + 52.8, '44 mm'), dim(s, 110, 200, 420, 200, '200 mm'), s.text(280, 230, 'first cut: 50 to 47 mm. Second cut: 47 to 44 mm.', size=13.5, weight='600')
    s.save('shop-ex3.svg', OUT)

    s = Svg(560, 260, 'The angle of a taper')
    poly(s, [(80, 50), (440, 80), (440, 170), (80, 200)]), s.line(50, 125, 470, 125, GREY, 1.2, '10 4 2 4'), s.line(80, 80, 440, 80, INK, 1.4, '5 4')
    s.text(260, 98, '100 mm', size=13.5, color=GREEN, weight='700'), s.text(88, 74, '5', size=14, color=RED, anchor='start', weight='700'), s.line(80, 50, 80, 80, RED, 3), s.text(370, 58, 'α = 2.86°', size=13.5, color=BLUE, weight='700')
    dim(s, 62, 52, 62, 198, ''), s.text(54, 142, '40 mm', size=13, color=GREEN, anchor='end', weight='700'), dim(s, 460, 82, 460, 168, '30 mm'), s.text(260, 236, 'one side drops 5 mm in 100 mm', size=13.5, weight='600'), s.save('shop-ex4.svg', OUT)

    s = Svg(520, 440, 'A pillar drilling machine')
    s.rect(120, 395, 230, 26, DARK, INK, 1.8), s.rect(290, 60, 26, 335, '#94a3b8', INK, 1.6), s.rect(150, 40, 200, 90, '#93c5fd', INK, 1.8), s.rect(320, 56, 62, 60, DARK, INK, 1.6)
    s.rect(172, 26, 190, 14, '#fde68a', INK, 1.4), s.rect(196, 130, 22, 50, STEEL, INK, 1.6), poly(s, [(190, 180), (224, 180), (218, 210), (196, 210)], DARK)
    s.rect(203, 210, 8, 58, '#e2e8f0', INK, 1.4), poly(s, [(203, 268), (211, 268), (207, 276)], '#e2e8f0')
    for i in range(4):
        s.line(203, 222 + 12 * i, 211, 216 + 12 * i, INK, 1.2)
    s.rect(140, 318, 176, 16, '#94a3b8', INK, 1.6), s.rect(170, 290, 74, 28, HOT, INK, 1.6), s.circle(160, 100, 8, INK), s.line(160, 100, 104, 140, INK, 4), s.circle(104, 140, 7, RED, INK)
    label(s, 260, 16, 'belt and pulleys', 270, 30), label(s, 440, 60, 'motor', 380, 80, 'start'), label(s, 60, 180, 'feed handle', 102, 146), label(s, 60, 226, 'chuck', 192, 196), label(s, 60, 262, 'drill', 202, 244)
    label(s, 60, 306, 'workpiece', 170, 302), label(s, 60, 346, 'table', 140, 328), label(s, 400, 230, 'column', 316, 226, 'start'), label(s, 400, 412, 'base', 350, 408, 'start'), label(s, 400, 158, 'spindle', 218, 154, 'start')
    s.save('shop-drill.svg', OUT)

    s = Svg(660, 200, 'Five kinds of hole')
    for i, t in enumerate(('drilled', 'reamed', 'counterbored', 'countersunk', 'tapped')):
        x = 20 + 128 * i
        s.rect(x, 40, 108, 100, STEEL, INK, 1.6), s.text(x + 54, 166, t, size=14, weight='700')
        c = x + 54
        W = lambda *p: poly(s, [(c + a, b) for a, b in p], '#ffffff')  # noqa: E731,B023
        if i < 2:
            W((-13, 40), (13, 40), (13, 140), (-13, 140))
            s.text(c, 186, ('rough', 'smooth, exact')[i], size=12)
            if i == 0:
                for j in range(9):
                    s.line(c - 13, 46 + 11 * j, c - 9, 50 + 11 * j, INK, 1), s.line(c + 13, 46 + 11 * j, c + 9, 50 + 11 * j, INK, 1)
        elif i == 2:
            W((-28, 40), (28, 40), (28, 70), (13, 70), (13, 140), (-13, 140), (-13, 70), (-28, 70)), s.text(c, 186, 'for a bolt head', size=12)
        elif i == 3:
            W((-30, 40), (30, 40), (13, 60), (13, 140), (-13, 140), (-13, 60)), s.text(c, 186, 'for a sloping head', size=12)
        else:
            L = [(-13 if q else -18, 40 + 10 * j + 5 * q) for j in range(10) for q in (0, 1)]
            W(*L, (-13, 140), (13, 140), *[(-a, b) for a, b in reversed(L)]), s.text(c, 186, 'with a thread', size=12)
    s.save('shop-holes.svg', OUT)


def shop2():
    near(.1 * 8 * 160, 128), near(320 / 128, 2.5), shown(270 / 128, '2.1'), near(18 * 2 / 3, 12), shown(PI * 200 * 2800 / 6e4, '29.3'), shown(PI * 125 * 11000 / 6e4, '72'), shown(PI * 230 * 11000 / 6e4, '132')
    assert 29.3 * 3.6 > 100
    near(.15 * 6 * 200, 180), near(540 / 180, 3), near(40 / 8, 5), shown(PI * 150 * 3000 / 6e4, '23.6')

    s = Svg(680, 370, 'Horizontal and vertical milling machines')
    for x0, t in ((20, 'horizontal'), (360, 'vertical')):
        s.rect(x0 + 200, 60, 70, 260, '#93c5fd', INK, 1.8), s.rect(x0 + 40, 318, 240, 20, DARK, INK, 1.6), s.rect(x0 + 100, 226, 100, 92, '#bfdbfe', INK, 1.6)
        s.rect(x0 + 30, 206, 190, 20, '#94a3b8', INK, 1.6), s.rect(x0 + 85, 178, 80, 28, HOT, INK, 1.6), s.text(x0 + 150, 362, t, size=15, weight='700')
        if t == 'horizontal':
            s.rect(x0 + 70, 60, 140, 26, '#93c5fd', INK, 1.6), s.rect(x0 + 70, 86, 14, 60, '#93c5fd', INK, 1.4), s.rect(x0 + 74, 136, 130, 8, BRASS, INK, 1.2), gear(s, x0 + 125, 140, 38, 12, STEEL)
            s.circle(x0 + 125, 140, 6, BRASS, INK), label(s, x0 + 24, 40, 'arbor', x0 + 94, 138), label(s, x0 + 140, 40, 'cutter', x0 + 128, 108)
        else:
            s.rect(x0 + 90, 54, 130, 46, '#93c5fd', INK, 1.6), s.rect(x0 + 112, 100, 26, 34, STEEL, INK, 1.6), s.rect(x0 + 118, 134, 14, 44, DARK, INK, 1.4)
            for j in range(3):
                s.line(x0 + 118, 150 + 11 * j, x0 + 132, 142 + 11 * j, '#ffffff', 1.4)
            label(s, x0 + 34, 34, 'spindle', x0 + 114, 116), label(s, x0 + 32, 140, 'end mill', x0 + 116, 158)
        label(s, x0 + 24, 262, 'table', x0 + 50, 224), label(s, x0 + 60, 196, 'job', x0 + 90, 194, 'end')
        s.text(x0 + 235, 200, 'column', size=12.5)
    s.save('shop-mill.svg', OUT)

    s = Svg(660, 270, 'Up milling and down milling')
    for x0, t, d in ((20, 'up milling', 1), (350, 'down milling', -1)):
        c = x0 + 140
        # the job moves left in both; at the bottom, the teeth move right (up milling) or left (down milling)
        s.path(f'M {x0} 172 L {c} 172 Q {c + 36} 170 {c + 52} 144 L {x0 + 290} 144 L {x0 + 290} 212 L {x0} 212 Z', INK, 1.6, STEEL)
        s.path(f'M {c} 172 Q {c + 36} 170 {c + 52} 144 L {c + 62} 144 Q {c + 44} 174 {c} 172 Z', INK, 1, HOT)
        gear(s, c, 112, 60, 10, '#94a3b8', 12), s.circle(c, 112, 9, BRASS, INK)
        turning(s, c, 112, 34, *((330, 210) if d == 1 else (210, 330)))
        arrow(s, *((x0 + 225, 192, x0 + 135, 192)), GREEN, 3), s.text(x0 + 130, 197, 'job moves', size=13, color=GREEN, anchor='end', weight='700')
        s.text(x0 + 145, 238, t, size=15, weight='700'), s.text(x0 + 145, 259, ('teeth against the feed, chip starts thin', 'teeth with the feed, chip starts thick')[d < 0], size=13)
    s.save('shop-updown.svg', OUT)

    s = Svg(560, 220, 'Table feed from the bites of the teeth')
    gear(s, 130, 95, 62, 8, '#94a3b8', 14), s.circle(130, 95, 8, BRASS, INK), turning(s, 130, 95, 36, 200, 330), s.text(130, 190, '8 teeth', size=14, weight='700')
    for i in range(8):
        s.rect(260 + 32 * i, 80, 32, 40, '#fdba74', INK, 1.4), s.text(276 + 32 * i, 105, '0.1', size=13, weight='700')
    dim(s, 260, 140, 516, 140, 'one turn: 0.8 mm', off=26), s.text(388, 196, '160 turns a minute: 128 mm', size=14.5, color=GREEN, weight='700'), s.save('shop-ex5.svg', OUT)

    s = Svg(600, 220, 'The table moves more than the length of the job')
    k = 1.3
    s.rect(115, 110, 270 * k, 40, STEEL, INK, 1.6), s.text(115 + 135 * k, 135, 'job: 270 mm', size=14, weight='700')
    s.circle(115 - 25 * k, 76, 25 * k, '#94a3b8', INK), s.circle(115 + 295 * k, 76, 25 * k, '#e2e8f0', INK), s.text(115 - 25 * k, 80, 'start', size=13, weight='700'), s.text(115 + 295 * k, 80, 'end', size=13, weight='700')
    dim(s, 115 - 25 * k, 186, 115 + 295 * k, 186, '320 mm', off=24), s.line(115 - 25 * k, 110, 115 - 25 * k, 190, GREY, 1, '4 3'), s.line(115 + 295 * k, 110, 115 + 295 * k, 190, GREY, 1, '4 3'), s.save('shop-ex6.svg', OUT)

    s = Svg(600, 260, 'A dividing head')
    s.rect(180, 70, 150, 130, '#93c5fd', INK, 1.8), s.rect(150, 200, 330, 20, DARK, INK, 1.6), s.rect(140, 110, 40, 40, DARK, INK, 1.6), gear(s, 90, 130, 46, 20, HOT, 8)
    s.text(255, 132, '40 turns in,', size=14, weight='700'), s.text(255, 152, '1 turn out', size=14, weight='700'), s.circle(400, 130, 50, '#fde68a', INK)
    for r, n in ((42, 18), (30, 12)):
        for i in range(n):
            s.circle(400 + r * cos(2 * PI * i / n), 130 + r * sin(2 * PI * i / n), 2, INK)
    s.rect(330, 126, 70, 8, STEEL, INK, 1.2), s.line(400, 130, 446, 130, INK, 7), s.circle(446, 130, 9, RED, INK)
    label(s, 90, 40, 'gear being cut', 90, 86), label(s, 400, 40, 'plate with holes', 400, 82), label(s, 520, 92, 'handle', 452, 126), s.save('shop-divide.svg', OUT)

    s = Svg(520, 290, 'One turn and twelve holes')
    X, Y, r = 170, 145, 100
    s.circle(X, Y, r + 22, '#fef9c3', INK)
    for i in range(18):
        a = -PI / 2 + 2 * PI * i / 18
        s.circle(X + r * cos(a), Y + r * sin(a), 7, GREEN if i == 12 else BLUE if i == 0 else '#ffffff', INK)
        if 0 < i <= 12:
            s.text(X + (r - 19) * cos(a), Y + (r - 19) * sin(a) + 4, i, size=11)
    turning(s, X, Y, 60, -90, 150, GREEN), s.text(X, Y + 5, '12 holes', size=14, color=GREEN, weight='700')
    s.text(320, 110, 'blue: start', size=14, color=BLUE, anchor='start', weight='700'), s.text(320, 138, 'one full turn, back to blue', size=14, anchor='start'), s.text(320, 166, 'then on to green', size=14, color=GREEN, anchor='start', weight='700'), s.text(320, 194, '12/18 = 2/3 of a turn', size=14, anchor='start'), s.save('shop-ex7.svg', OUT)

    s = Svg(620, 330, 'A shaping machine')
    s.rect(250, 130, 190, 150, '#93c5fd', INK, 1.8), s.rect(170, 280, 300, 22, DARK, INK, 1.6), s.rect(200, 92, 300, 38, '#94a3b8', INK, 1.8), s.rect(172, 88, 28, 56, BRASS, INK, 1.6), poly(s, [(178, 144), (192, 144), (190, 178), (180, 178)], RED)
    s.rect(110, 214, 140, 24, '#cbd5e1', INK, 1.6), s.rect(130, 238, 100, 42, '#bfdbfe', INK, 1.4), s.rect(140, 180, 84, 22, HOT, INK, 1.6), s.rect(124, 190, 16, 24, DARK, INK, 1.4), s.rect(224, 190, 16, 24, DARK, INK, 1.4)
    arrow(s, 330, 66, 200, 66, BLUE, 3), s.text(190, 70, 'cutting stroke', size=13.5, color=BLUE, anchor='end', weight='700'), arrow(s, 380, 66, 510, 66, GREY, 3), s.text(512, 54, 'quick return', size=13.5, weight='700')
    label(s, 410, 36, 'ram', 440, 92), label(s, 60, 130, 'tool', 178, 160), label(s, 50, 190, 'job', 142, 192), label(s, 50, 262, 'table', 112, 230), label(s, 540, 210, 'column', 440, 206), s.save('shop-shaper.svg', OUT)

    s = Svg(660, 250, 'Three grinding machines')
    s.rect(90, 100, 50, 40, '#93c5fd', INK, 1.6), s.line(50, 120, 180, 120, DARK, 6)
    for x in (52, 178):
        s.circle(x, 120, 32, '#d6d3d1', INK), turning(s, x, 120, 40, 200, 330), s.rect(x - 38 if x < 100 else x + 34, 128, 6, 8, DARK, INK, 1)
    s.rect(98, 140, 34, 60, DARK, INK, 1.4), s.text(115, 226, 'bench', size=15, weight='700')
    s.rect(250, 170, 170, 20, '#94a3b8', INK, 1.6), s.rect(290, 152, 90, 18, HOT, INK, 1.4), s.circle(335, 114, 38, '#d6d3d1', INK), turning(s, 335, 114, 47, 200, 330), arrow(s, 300, 205, 250, 205, GREEN, 2.6), arrow(s, 370, 205, 420, 205, GREEN, 2.6), s.text(335, 234, 'surface', size=15, weight='700')
    s.circle(520, 110, 46, '#d6d3d1', INK), turning(s, 520, 110, 55, 200, 330), s.circle(594, 110, 27, HOT, INK), turning(s, 594, 110, 36, 200, 330, GREEN), s.text(520, 114, 'wheel', size=12.5), s.text(594, 114, 'bar', size=12.5), s.text(555, 226, 'cylindrical', size=15, weight='700'), s.save('shop-grinders.svg', OUT)
    compare('shop-ex8.svg', 'The speed of the wheel', [('edge of the wheel', 29.3, GREEN)], 'm/s', ('limit: 35 m/s', 35))
    compare('shop-ex9.svg', 'Two discs on one grinder', [('125 mm disc', 72, GREEN), ('230 mm disc', 132, RED)], 'm/s', ('limit: 80 m/s', 80))

    s = Svg(700, 250, 'Five power tools')
    for i, t in enumerate(('hand drill', 'angle grinder', 'jigsaw', 'circular saw', 'sander')):
        x = 12 + 138 * i
        s.text(x + 62, 176, t, size=14, weight='700')
        if i == 0:
            s.rect(x + 30, 50, 70, 32, BLUE, INK, 1.6), poly(s, [(x + 74, 82), (x + 98, 82), (x + 108, 140), (x + 82, 140)], BLUE), s.rect(x + 16, 57, 14, 18, DARK, INK, 1.4), s.rect(x - 4, 63, 20, 6, STEEL, INK, 1)
            s.circle(x + 62, 214, 11, '#ffffff', INK)
        elif i == 1:
            s.rect(x + 44, 72, 80, 26, '#0d9488', INK, 1.6), s.rect(x + 20, 66, 28, 40, DARK, INK, 1.4), s.rect(x - 2, 106, 72, 7, '#d6d3d1', INK, 1.4), s.path(f'M {x + 20} 104 Q {x + 34} 86 {x + 70} 104 Z', INK, 1.4, ORANGE)
            s.line(x + 30, 214, x + 94, 214, INK, 3)
        elif i == 2:
            s.rect(x + 20, 62, 84, 40, GREEN, INK, 1.6), s.path(f'M {x + 40} 62 Q {x + 62} 32 {x + 96} 62', GREEN, 9), s.rect(x + 12, 102, 92, 7, DARK, INK, 1.2), s.rect(x + 26, 109, 6, 36, STEEL, INK, 1)
            s.path(f'M {x + 22} 214 Q {x + 44} 194 {x + 62} 214 Q {x + 80} 234 {x + 102} 214', INK, 3)
        elif i == 3:
            s.circle(x + 54, 108, 38, STEEL, INK), s.path(f'M {x + 12} 110 A 42 42 0 0 1 {x + 96} 110 Z', INK, 1.6, RED), s.path(f'M {x + 60} 68 Q {x + 96} 40 {x + 116} 90', RED, 10), s.rect(x + 4, 110, 116, 7, DARK, INK, 1.2)
            s.line(x + 20, 214, x + 108, 214, INK, 3)
        else:
            s.path(f'M {x + 22} 100 Q {x + 24} 56 {x + 62} 56 Q {x + 102} 56 {x + 104} 100 Z', INK, 1.6, '#a78bfa'), s.rect(x + 14, 100, 98, 10, DARK, INK, 1.2), s.rect(x + 14, 110, 98, 5, WOOD, INK, 1)
            s.rect(x + 24, 202, 78, 24, '#fef3c7', INK, 1.4)
    s.text(350, 246, 'below each: a hole, a cut line, a curve, a straight line, a smooth face', size=12.5), s.save('shop-power.svg', OUT)


# ------------------------------------------------------------------ sheet metal
def BA(A, R, K, t):
    return PI * A / 180 * (R + K * t)


def sheet():
    shown(PI * 20 * 2 * 350, '43982'), shown(PI * 20, '62.8'), shown(PI * 40, '126'), shown(BA(90, 3, .4, 2), '5.97'), shown(70 + BA(90, 3, .4, 2), '76.0')
    shown(BA(90, 1.5, .4, 1.5), '3.30'), shown(128 + 2 * BA(90, 1.5, .4, 1.5), '134.6'), near(300 * 250 - 4 * 2500, 65000), shown(65 * 7.85, '510')
    shown(BA(90, 3.2, .4, 1), '5.65'), near(40 + 36 + 10, 86), near(80 * 3 * 100, 24000), near(32 * 22 - 144, 560)

    s = Svg(700, 190, 'From flat sheet to finished part')
    for i, t in enumerate(('1. mark out', '2. cut', '3. make holes', '4. bend', '5. join')):
        x = 14 + 138 * i
        s.text(x + 60, 160, t, size=14, weight='700')
        L = [(30, 40), (90, 40), (90, 60), (110, 60), (110, 110), (90, 110), (90, 130), (30, 130), (30, 110), (10, 110), (10, 60), (30, 60)]
        if i == 0:
            s.rect(x + 2, 32, 116, 106, STEEL, INK, 1.4), s.path('M ' + ' L '.join(f'{x + a} {b}' for a, b in L) + ' Z', RED, 1.6, dash='4 3')
        elif i < 3:
            poly(s, [(x + a, b) for a, b in L]), s.path(f'M {x + 30} 60 L {x + 90} 60 L {x + 90} 110 L {x + 30} 110 Z', GREY, 1.2, dash='4 3')
            if i == 2:
                s.circle(x + 45, 85, 6, '#ffffff', INK), s.circle(x + 75, 85, 6, '#ffffff', INK)
        else:
            poly(s, [(x + 16, 74), (x + 80, 74), (x + 80, 124), (x + 16, 124)], '#e2e8f0'), poly(s, [(x + 16, 74), (x + 42, 48), (x + 106, 48), (x + 80, 74)], '#94a3b8'), poly(s, [(x + 80, 74), (x + 106, 48), (x + 106, 98), (x + 80, 124)], STEEL)
            if i == 3:
                s.line(x + 80, 74, x + 80, 124, '#ffffff', 4), s.line(x + 77, 74, x + 77, 124, INK, 1.2), s.line(x + 83, 74, x + 83, 122, INK, 1.2)
            else:
                for j in range(4):
                    s.circle(x + 80, 80 + 12 * j, 3.4, HOT, INK)
    s.save('sheet-stages.svg', OUT)

    s = Svg(560, 270, 'A punch and a die')
    s.rect(60, 120, 150, 24, STEEL, INK, 1.6), s.rect(290, 120, 150, 24, STEEL, INK, 1.6), s.rect(60, 144, 146, 86, DARK, INK, 1.6), s.rect(294, 144, 146, 86, DARK, INK, 1.6)
    s.rect(212, 30, 76, 100, '#fbbf24', INK, 1.6), s.rect(212, 168, 76, 24, HOT, INK, 1.6), arrow(s, 250, 46, 250, 104, INK, 4)
    s.line(210, 120, 210, 144, RED, 4), s.line(290, 120, 290, 144, RED, 4)
    label(s, 130, 60, 'punch', 212, 70), label(s, 120, 104, 'sheet', 120, 122), s.text(130, 192, 'die', size=14, color='#ffffff', weight='700'), label(s, 400, 60, 'cut surface', 291, 130), label(s, 250, 256, 'piece punched out', 250, 190), label(s, 490, 178, 'clearance', 292, 160)
    s.save('sheet-punch.svg', OUT)

    s = Svg(560, 200, 'The wall of the hole unrolled')
    s.path('M 40 70 A 50 16 0 0 1 140 70 L 140 90 A 50 16 0 0 1 40 90 Z', INK, 1.4, '#fca5a5'), s.path('M 40 70 A 50 16 0 0 0 140 70', INK, 1.4), s.path('M 40 90 A 50 16 0 0 0 140 90', INK, 1.4), s.text(90, 136, 'the hole: 20 mm', size=13.5, weight='700')
    arrow(s, 160, 80, 210, 80, INK, 3), s.rect(230, 70, 290, 20, '#fca5a5', INK, 1.6), dim(s, 230, 56, 520, 56, 'π × 20 = 62.8 mm'), s.text(530, 85, '2', size=13.5, color=GREEN, weight='700'), s.text(375, 122, 'area = 126 mm²', size=14, weight='700'), s.text(375, 146, '126 × 350 N = 44 kN', size=14, color=RED, weight='700'), s.save('sheet-ex1.svg', OUT)

    s = Svg(540, 300, 'Inside a bend')
    X, Y, a, b = 170, 210, 50, 130
    s.path(f'M {X} {Y - b} L 40 {Y - b} L 40 {Y - a} L {X} {Y - a} A {a} {a} 0 0 1 {X + a} {Y} L {X + a} 280 L {X + b} 280 L {X + b} {Y} A {b} {b} 0 0 0 {X} {Y - b} Z', INK, 1.8, STEEL)
    m = a + .4 * (b - a)
    s.path(f'M 40 {Y - m} L {X} {Y - m} A {m} {m} 0 0 1 {X + m} {Y} L {X + m} 280', RED, 2.4, dash='7 5')
    label(s, 330, 90, 'outside: stretched', X + b * cos(rad(50)), Y - b * sin(rad(50)), 'start', color=BLUE), label(s, 330, 150, 'neutral line: same length', X + m * cos(rad(30)), Y - m * sin(rad(30)), 'start', color=RED)
    label(s, 90, 200, 'inside: squeezed', X + a * cos(rad(60)), Y - a * sin(rad(60)), 'middle', color=GREEN), s.circle(X, Y, 3, INK), s.save('sheet-neutral.svg', OUT)

    s = Svg(480, 290, 'The bend allowance')
    X, Y, k = 90, 230, 34
    a, b, m = 3 * k, 5 * k, 3.8 * k
    s.path(f'M {X} {Y - b} A {b} {b} 0 0 1 {X + b} {Y} L {X + a} {Y} A {a} {a} 0 0 0 {X} {Y - a} Z', INK, 1.8, STEEL), s.path(f'M {X} {Y - m} A {m} {m} 0 0 1 {X + m} {Y}', RED, 3)
    s.line(X, Y, X + b, Y, GREY, 1.2), s.line(X, Y, X, Y - b, GREY, 1.2), s.line(X, Y, X + m * cos(rad(45)), Y - m * sin(rad(45)), RED, 1.6, '5 4'), s.text(X + 34, Y - 52, '3.8', size=14, color=RED, weight='700')
    label(s, 290, 70, 'neutral line: 5.97 mm', X + m * cos(rad(60)), Y - m * sin(rad(60)), 'start', color=RED), dim(s, X, Y + 18, X + a, Y + 18, 'R = 3', off=24), dim(s, X + a, Y + 18, X + b, Y + 18, 't = 2', off=24), s.save('sheet-ex2.svg', OUT)

    s = Svg(560, 330, 'An L bracket and its flat strip')
    k = 5
    x0, y0 = 60, 40
    # outside corner bottom left; the 50 arm is level, the 30 arm stands up
    base = y0 + 30 * k
    s.path(f'M {x0} {y0} L {x0} {base - 5 * k} A {5 * k} {5 * k} 0 0 0 {x0 + 5 * k} {base} L {x0 + 50 * k} {base} L {x0 + 50 * k} {base - 2 * k} L {x0 + 5 * k} {base - 2 * k} A {3 * k} {3 * k} 0 0 1 {x0 + 2 * k} {base - 5 * k} L {x0 + 2 * k} {y0} Z', INK, 1.8, STEEL)
    dim(s, x0, base + 22, x0 + 50 * k, base + 22, '50 mm outside', off=24), dim(s, x0 - 16, y0, x0 - 16, base, '', off=0), s.text(x0 - 22, y0 - 10, '30 mm', size=13, color=GREEN, weight='700')
    dim(s, x0 + 5 * k, base - 24, x0 + 50 * k, base - 24, '45', BLUE), dim(s, x0 + 24, y0, x0 + 24, base - 5 * k, '25', BLUE)
    x = x0
    for w, t, c in ((25, '25', '#bfdbfe'), (5.97, '5.97', HOT), (45, '45', '#bfdbfe')):
        s.rect(x, 264, w * k, 22, c, INK, 1.4), s.text(x + w * k / 2, 256 if w < 10 else 280, t, size=13, weight='700')
        x += w * k
    s.text(x0 + 38 * k, 312, 'flat strip: 76.0 mm', size=14.5, weight='700'), s.save('sheet-ex3.svg', OUT)

    s = Svg(660, 320, 'A channel and its flat strip')
    k, x0, base = 4, 200, 200
    W, H, t, R, o = 60 * k, 40 * k, 1.5 * k, 1.5 * k, 3 * k
    s.path(f'M {x0} {base - H} L {x0} {base - o} A {o} {o} 0 0 0 {x0 + o} {base} L {x0 + W - o} {base} A {o} {o} 0 0 0 {x0 + W} {base - o} L {x0 + W} {base - H} L {x0 + W - t} {base - H} L {x0 + W - t} {base - o} A {R} {R} 0 0 1 {x0 + W - o} {base - t} L {x0 + o} {base - t} A {R} {R} 0 0 1 {x0 + t} {base - o} L {x0 + t} {base - H} Z', INK, 1.6, STEEL)
    dim(s, x0, base + 20, x0 + W, base + 20, '60 mm outside', off=24), dim(s, x0 + W + 18, base - H, x0 + W + 18, base, '40 mm outside')
    x = 60
    for w, l, c in ((37, '37', '#bfdbfe'), (3.3, '3.3', HOT), (54, '54', '#bfdbfe'), (3.3, '3.3', HOT), (37, '37', '#bfdbfe')):
        s.rect(x, 266, w * k, 20, c, INK, 1.4), s.text(x + w * k / 2, 259 if w < 10 else 281, l, size=13, weight='700')
        x += w * k
    s.text(330, 310, 'flat width: 134.6 mm', size=14.5, weight='700'), s.save('sheet-ex4.svg', OUT)

    s = Svg(640, 230, 'Springback')
    for i, (t, ang, c) in enumerate((('bent to 92°', 92, RED), ('the punch lifts', None, INK), ('opens to 90°', 90, GREEN))):
        x = 110 + 210 * i
        q = 98 if i == 0 else 84   # drawn wider than life, so the difference can be seen
        d = rad(q / 2)
        P = lambda e, L: (x + e * L * cos(d), 160 - L * sin(d))  # noqa: E731,B023
        l, r = P(-1, 95), P(1, 95)
        s.path(f'M {l[0]:.0f} {l[1]:.0f} L {x} 160 L {r[0]:.0f} {r[1]:.0f}', DARK, 9)
        if i < 2:
            y = 0 if i == 0 else -40
            poly(s, [(x - 16, 40 + y + 10), (x + 16, 40 + y + 10), (x + 16, 105 + y), (x, 150 + y), (x - 16, 105 + y)], '#fbbf24')
            if i:
                arrow(s, x + 34, 78, x + 34, 40, INK, 3)
        s.text(x, 200, t, size=14.5, color=c, weight='700')
    s.text(320, 222, 'the change of angle is drawn bigger than it is', size=12), s.save('sheet-spring.svg', OUT)

    s = Svg(660, 330, 'Ways to finish and join edges')
    for i, t in enumerate(('hem', 'wired edge', 'grooved seam', 'rivet', 'spot weld', 'soldered lap')):
        x, y = 20 + 215 * (i % 3), 40 + 145 * (i // 3)
        s.text(x + 90, y + 104, t, size=14.5, weight='700')
        if i == 0:
            s.path(f'M {x} {y + 60} L {x + 150} {y + 60} Q {x + 164} {y + 53} {x + 150} {y + 46} L {x + 105} {y + 46}', DARK, 8)
        elif i == 1:
            s.path(f'M {x} {y + 64} L {x + 124} {y + 64} A 20 20 0 1 0 {x + 122} {y + 38}', DARK, 8), s.circle(x + 137, y + 47, 11, HOT, INK)
        elif i == 2:
            s.path(f'M {x} {y + 68} L {x + 112} {y + 68} L {x + 112} {y + 46} L {x + 78} {y + 46}', DARK, 7), s.path(f'M {x + 180} {y + 35} L {x + 66} {y + 35} L {x + 66} {y + 57} L {x + 100} {y + 57}', BLUE, 7)
        else:
            s.rect(x, y + 52, 125, 13, STEEL, INK, 1.4), s.rect(x + 55, y + 39, 125, 13, STEEL if i < 5 else '#e2e8f0', INK, 1.4)
            if i == 3:
                s.rect(x + 82, y + 38, 14, 28, HOT, INK, 1.2), s.path(f'M {x + 72} {y + 39} Q {x + 89} {y + 18} {x + 106} {y + 39} Z', INK, 1.2, HOT), s.path(f'M {x + 72} {y + 65} Q {x + 89} {y + 84} {x + 106} {y + 65} Z', INK, 1.2, HOT)
            elif i == 4:
                s.path(f'M {x + 72} {y + 52} Q {x + 89} {y + 42} {x + 106} {y + 52} Q {x + 89} {y + 62} {x + 72} {y + 52} Z', INK, 1, RED)
            else:
                s.rect(x + 55, y + 50, 70, 5, HOT, INK, .8)
    s.save('sheet-joints.svg', OUT)

    s = Svg(660, 320, 'The blank of an open tray')
    k, x0, y0 = 1, 40, 36
    c = 50
    L = [(c, 0), (300 - c, 0), (300 - c, c), (300, c), (300, 250 - c), (300 - c, 250 - c), (300 - c, 250), (c, 250), (c, 250 - c), (0, 250 - c), (0, c), (c, c)]
    for a, b in ((0, 0), (250, 0), (0, 200), (250, 200)):
        s.rect(x0 + a, y0 + b, 50, 50, '#fee2e2', RED, 1, .8), s.text(x0 + a + 25, y0 + b + 30, 'cut', size=12, color=RED)
    poly(s, [(x0 + a, y0 + b) for a, b in L]), s.path(f'M {x0 + 50} {y0 + 50} L {x0 + 250} {y0 + 50} L {x0 + 250} {y0 + 200} L {x0 + 50} {y0 + 200} Z', INK, 1.4, dash='5 4')
    s.text(x0 + 150, y0 + 130, '200 × 150', size=15, weight='700'), dim(s, x0, 22, x0 + 300, 22, '300 mm', off=0), dim(s, 352, y0, 352, y0 + 250, '250 mm')
    X, Y = 440, 150
    poly(s, [(X, Y), (X + 60, Y - 54), (X + 200, Y - 54), (X + 140, Y)], '#94a3b8'), poly(s, [(X, Y), (X + 140, Y), (X + 140, Y + 44), (X, Y + 44)], STEEL), poly(s, [(X + 140, Y), (X + 200, Y - 54), (X + 200, Y - 10), (X + 140, Y + 44)], '#e2e8f0')
    s.line(X + 60, Y - 54, X + 60, Y - 12, INK, 1.2), s.line(X + 60, Y - 12, X + 186, Y - 12, INK, 1.2), s.line(X + 60, Y - 12, X + 47, Y, INK, 1.2)
    s.text(X + 100, Y + 72, 'folded', size=14.5, weight='700'), s.save('sheet-ex5.svg', OUT)

    s = Svg(700, 230, 'Four ways to make a surface')
    x = 20
    wave = [(6 * i, 9 * sin(i * .9)) for i in range(15)]
    poly(s, [(x + a, 130 + b) for a, b in wave] + [(x + a + 50, 70 + b) for a, b in reversed(wave)], '#bfdbfe')
    s.path('M ' + ' L '.join(f'{x + a:.0f} {130 + b:.1f}' for a, b in wave), RED, 3.4), arrow(s, x + 96, 140, x + 140, 86, GREEN, 2.6), s.text(x + 70, 190, 'extrude', size=15, weight='700')
    x = 200
    prof = [(18, 160), (34, 140), (38, 118), (22, 92), (14, 74), (24, 56)]
    s.path('M ' + ' L '.join(f'{x + 60 + a} {b}' for a, b in prof) + ' L ' + ' L '.join(f'{x + 60 - a} {b}' for a, b in reversed(prof)) + ' Z', INK, 1.2, '#bfdbfe'), s.path(f'M {x + 36} 56 A 24 7 0 0 0 {x + 84} 56 A 24 7 0 0 0 {x + 36} 56', INK, 1.2, '#dbeafe')
    s.path('M ' + ' L '.join(f'{x + 60 + a} {b}' for a, b in prof), RED, 3.4), s.line(x + 60, 32, x + 60, 170, GREY, 1.4, '8 4 2 4'), turning(s, x + 60, 38, 20, 20, 160, GREEN), s.text(x + 60, 190, 'revolve', size=15, weight='700')
    x = 370
    s.path(f'M {x + 10} 150 C {x + 60} 150 {x + 50} 70 {x + 120} 70', '#93c5fd', 30), s.path(f'M {x + 10} 150 C {x + 60} 150 {x + 50} 70 {x + 120} 70', GREEN, 2, dash='6 4'), s.path(f'M {x + 10} 135 A 7 15 0 0 0 {x + 10} 165 A 7 15 0 0 0 {x + 10} 135', RED, 3.4, '#dbeafe'), s.text(x + 65, 190, 'sweep', size=15, weight='700')
    x = 550
    poly(s, [(x + 6, 150), (x + 40, 66), (x + 88, 66), (x + 122, 150)], '#bfdbfe'), poly(s, [(x + 6, 150), (x + 92, 150), (x + 122, 132), (x + 36, 132)], 'none', RED, 3.2), s.path(f'M {x + 40} 66 A 24 8 0 0 1 {x + 88} 66 A 24 8 0 0 1 {x + 40} 66', RED, 3.2, '#dbeafe'), s.text(x + 64, 190, 'loft', size=15, weight='700')
    s.text(350, 218, 'red: the shape you draw. Green: how it moves.', size=13), s.save('sheet-surfaces.svg', OUT)


if __name__ == '__main__':
    weld1(), weld2(), shop1(), shop2(), sheet()
    print('workshop lessons: every number checked')
