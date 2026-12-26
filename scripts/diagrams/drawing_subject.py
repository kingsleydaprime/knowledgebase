"""Pictures for the drawing subject. Run from the vault root: python3 scripts/diagrams/drawing_subject.py"""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mechanics_kit import BLUE, GREEN, GREY, INK, ORANGE, RED, Pic  # noqa: E402

OUT = 'drawing/images'
LIGHT = '#9aa5b1'      # a light guide line
made = []


def save(s, name):
    s.save(name, OUT)
    made.append(name)


def ell(s, x, y, rx, ry, color=INK, w=2, fill='none', dash=None):
    d = f' stroke-dasharray="{dash}"' if dash else ''
    s.add(f'<ellipse cx="{x:.1f}" cy="{y:.1f}" rx="{rx:.1f}" ry="{ry:.1f}" fill="{fill}" stroke="{color}" stroke-width="{w}"{d}/>')


def front(x, y, rx, ry):
    """The near half of an ellipse, from its left end to its right end."""
    return f'M {x - rx:.1f} {y:.1f} A {rx:.1f} {ry:.1f} 0 0 0 {x + rx:.1f} {y:.1f}'


# The cup of lesson 01: 6 wide and 8 tall. The bottom ellipse is rounder than the rim, because we look down on it more.
CW, CH, RIM, BASE = 6, 8, 1.5, 1.9
assert BASE > RIM and CW / CH == .75


def cup(s, cx, top, k, stage, guides=True):
    """stage 1: box and middle line; 2: ellipses; 3: handle; 4: dark outline; 5: with a little shade."""
    rx, y1, y2 = CW * k / 2, top, top + CH * k
    e1, e2 = RIM * k / 2, BASE * k / 2
    g = LIGHT if stage < 5 else '#d5dbe1'
    if stage < 5 and guides:
        s.rect(cx - rx, y1, 2 * rx, y2 - y1, 'none', ORANGE if stage == 1 else g, 1.6)
        s.line(cx, y1 - 16, cx, y2 + 16, ORANGE if stage == 1 else g, 1.4, '5 4')
    if stage in (2, 3, 4) and guides:
        c = ORANGE if stage == 2 else g
        ell(s, cx, y1, rx, e1, c, 1.8)
        ell(s, cx, y2, rx, e2, c, 1.8)
    hx = cx + rx
    outer = f'M {hx} {y1 + 1.5 * k} C {hx + 3 * k} {y1 + 1.0 * k} {hx + 3 * k} {y1 + 6.4 * k} {hx} {y1 + 6 * k}'
    inner = f'M {hx} {y1 + 2.4 * k} C {hx + 1.9 * k} {y1 + 2.1 * k} {hx + 1.9 * k} {y1 + 5.3 * k} {hx} {y1 + 5.1 * k}'
    if stage == 3:
        s.path(outer, ORANGE, 1.8), s.path(inner, ORANGE, 1.8)
    if stage >= 4:
        body = f'M {cx - rx} {y1} L {cx - rx} {y2} A {rx} {e2} 0 0 0 {cx + rx} {y2} L {cx + rx} {y1}'
        if stage == 5:
            s.path(body + f' A {rx} {e1} 0 0 1 {cx - rx} {y1} Z', 'none', 0, '#f1f5f9')
            n = 15
            for i in range(n):              # hatching on the side away from the light, closer together towards the edge
                t = .15 + .83 * (i / (n - 1)) ** .75
                x = cx + rx * t
                b = math.sqrt(1 - t * t)
                s.line(x, y1 + e1 * b + 4, x, y2 + e2 * b - 3, '#52606d', 1.1)
            s.path(f'M {cx - rx} {y1} A {rx} {e1} 0 0 1 {cx + rx} {y1} A {rx} {e1} 0 0 1 {cx - rx} {y1} Z', 'none', 0, '#cbd5e1')
        s.path(body, INK, 3)
        ell(s, cx, y1, rx, e1, INK, 3)
        s.path(outer, INK, 3), s.path(inner, INK, 3)


# ---- lesson 00
s = Pic(680, 250, 'A cup growing from a box to a shaded drawing')
for i, (st, lab) in enumerate(((1, '1. a light box'), (3, '2. simple shapes'), (4, '3. the real edges'), (5, '4. light and shade'))):
    cup(s, 78 + 168 * i, 52, 16, st)
    s.t(84 + 168 * i, 232, lab)
save(s, 'dr-stages.svg')

s = Pic(560, 270, 'What we know and what we see')
x = 140
s.path(f'M {x - 50} 70 L {x - 50} 190 L {x + 50} 190 L {x + 50} 70 Z', INK, 3)
s.path(f'M {x + 50} 95 C {x + 95} 88 {x + 95} 168 {x + 50} 160', INK, 3)
s.t(150, 245, 'what we know: "a cup is flat below"')
cup(s, 410, 66, 16, 4, False)
s.t(420, 245, 'what we see: curves')
s.line(280, 30, 280, 220, '#cbd2d9', 1.5)
save(s, 'dr-know-see.svg')

s = Pic(660, 360, 'The finished project: a roadside stall')
s.rect(0, 0, 660, 262, '#f8fafc'), s.rect(0, 262, 660, 98, '#eef2f6')
s.line(0, 262, 660, 262, GREY, 1.5)
s.line(300, 60, 300, 300, INK, 5)
s.path('M 110 130 Q 300 -30 490 130 Q 459 112 427 130 Q 395 112 363 130 Q 332 112 300 130 Q 268 112 237 130 Q 205 112 173 130 Q 141 112 110 130 Z', INK, 2.6, '#e2e8f0')
for x in (173, 237, 363, 427):
    s.path(f'M 300 50 Q {(x + 300) / 2 + (x - 300) * .22:.0f} 72 {x} 130', GREY, 1.5)
s.poly([(160, 222), (450, 222), (490, 252), (120, 252)], '#ffffff', INK, 2.6)
s.poly([(120, 252), (490, 252), (490, 264), (120, 264)], '#cbd5e1', INK, 2.2)
for x in (132, 470):
    s.rect(x, 264, 9, 74, '#94a3b8', INK, 1.8)
s.path('M 185 190 C 172 238 268 238 255 190 Z', INK, 2.6, '#94a3b8')
ell(s, 220, 190, 37, 8, INK, 2.6, '#e2e8f0')
for x in (180, 260):
    ell(s, x, 199, 6, 7, INK, 2.2)
s.path('M 330 214 Q 332 240 362 240 Q 392 240 394 214 Z', INK, 2.4, '#e2e8f0')
ell(s, 362, 214, 32, 7, INK, 2.4, '#ffffff')
cup(s, 428, 206, 4.2, 4, False)
s.poly([(520, 290), (630, 290), (645, 304), (508, 304)], '#ffffff', INK, 2.2)
for x in (516, 628):
    s.rect(x, 304, 7, 36, '#94a3b8', INK, 1.5)
save(s, 'dr-stall.svg')

# ---- lesson 01
s = Pic(690, 330, 'The three joints and the curves they draw')
S, EL, W, F = (70, 270), (190, 225), (300, 200), (345, 192)
s.line(*S, *EL, '#a86b3c', 26), s.line(*EL, *W, '#a86b3c', 20), s.line(*W, *F, '#a86b3c', 13)
for p, r in ((S, 15), (EL, 12), (W, 8)):
    s.circle(*p, r, '#fde68a', INK)
s.t(70, 312, 'shoulder'), s.t(190, 266, 'elbow'), s.t(296, 232, 'wrist')
for p, c, a1, a2 in ((W, RED, -28, 48), (EL, ORANGE, -14, 38), (S, GREEN, 0, 38)):
    r = math.hypot(F[0] - p[0], F[1] - p[1])
    s.arc(*p, r, a1, a2, c, 3.5)
R = [math.hypot(F[0] - p[0], F[1] - p[1]) for p in (W, EL, S)]
assert R[0] < R[1] < R[2]
for i, (c, lab) in enumerate(((RED, 'wrist: short, bent line'), (ORANGE, 'elbow: longer line'), (GREEN, 'shoulder: long, nearly straight line'))):
    s.line(385, 40 + 28 * i, 410, 40 + 28 * i, c, 4)
    s.text(418, 45 + 28 * i, lab, size=13, anchor='start', weight='700')
save(s, 'dr-joints.svg')

random.seed(4)
s = Pic(600, 190, 'A nervous line and a confident line')
pts = [(60 + 6 * i, 55 + random.uniform(-5, 5)) for i in range(66)]
s.path('M ' + ' L '.join(f'{x:.1f} {y:.1f}' for x, y in pts), RED, 2.4)
s.path('M 60 130 Q 255 124 450 131', GREEN, 3)
for y in (55, 130):
    s.circle(60, y, 5, INK), s.circle(450, y, 5, INK)
s.t(525, 60, 'slow, nervous', RED), s.t(525, 135, 'one sweep', GREEN)
s.t(300, 172, 'dot to dot: both lines have the same job', GREY, 13)
save(s, 'dr-lines.svg')

s = Pic(560, 150, 'Light lines first, dark lines last')
for i, (c, w, lab) in enumerate((('#b8c2cc', 1.3, 'light: searching'), ('#7b8794', 2.2, 'middle: choosing'), (INK, 4, 'dark: sure'))):
    s.line(40, 35 + 40 * i, 350, 35 + 40 * i, c, w)
    s.text(372, 40 + 40 * i, lab, size=14, anchor='start', weight='700')
save(s, 'dr-pressure.svg')

s = Pic(660, 230, 'The same rim from four heights')
flat = []
for i, (a, lab) in enumerate(((0, 'level with your eye'), (15, 'a little above it'), (40, 'higher'), (90, 'straight above it'))):
    ry = 60 * math.sin(math.radians(a))
    flat.append(ry)
    x = 85 + 163 * i
    if ry < 1:
        s.line(x - 60, 100, x + 60, 100, BLUE, 4)
    else:
        ell(s, x, 100, 60, ry, BLUE, 4, '#dbeafe')
    s.t(x, 195, lab, size=13)
assert flat == sorted(flat) and flat[-1] == 60
save(s, 'dr-ellipses.svg')

s = Pic(560, 180, 'A good ellipse and a pointed one')
ell(s, 130, 75, 90, 30, GREEN, 4)
s.path('M 330 75 Q 420 10 510 75 Q 420 140 330 75 Z', RED, 4)
s.t(130, 150, 'round at both ends', GREEN), s.t(420, 150, 'pointed ends: a leaf, not a rim', RED)
save(s, 'dr-ellipse-ends.svg')

s = Pic(640, 270, 'Three things and the shapes inside them')
# bottle
s.rect(75, 105, 70, 115, '#dbeafe', BLUE, 2), s.rect(97, 35, 26, 40, '#dcfce7', GREEN, 2)
s.poly([(75, 105), (97, 75), (123, 75), (145, 105)], '#ffedd5', ORANGE, 2)
s.t(110, 250, 'bottle')
# orange
ell(s, 320, 145, 62, 70, BLUE, 2, '#dbeafe'), s.rect(316, 58, 8, 20, '#dcfce7', GREEN, 2)
s.t(320, 250, 'orange')
# house
s.rect(475, 125, 120, 95, '#dbeafe', BLUE, 2), s.poly([(460, 125), (535, 55), (610, 125)], '#ffedd5', ORANGE, 2), s.rect(520, 165, 30, 55, '#dcfce7', GREEN, 2)
s.t(535, 250, 'house')
save(s, 'dr-shapes.svg')

for st, t in ((1, 'A light box, 6 wide and 8 tall'), (2, 'Two ellipses'), (3, 'The handle'), (4, 'The dark outline')):
    s = Pic(340, 290, t)
    cup(s, 150, 50, 23, st)
    if st == 1:
        s.t(150, 24, '6', ORANGE, 15), s.t(68, 148, '8', ORANGE, 15)
    save(s, f'dr-cup-{st}.svg')


def bucket(s, cx, top, k, guide=True):
    """A bucket 8 wide at the rim, 6 wide at the base and 8 tall."""
    a, b, y2 = 4 * k, 3 * k, top + 8 * k
    if guide:
        s.rect(cx - a, top, 2 * a, y2 - top, 'none', LIGHT, 1.4), s.line(cx, top - 14, cx, y2 + 22, LIGHT, 1.4, '5 4')
    ell(s, cx, top, a, 1.0 * k, INK, 3)
    s.path(f'M {cx - a} {top} L {cx - b} {y2} A {b} {.95 * k} 0 0 0 {cx + b} {y2} L {cx + a} {top}', INK, 3)
    assert .95 * k / b > 1.0 * k / a      # rounder below


s = Pic(340, 280, 'Answer: a bucket')
bucket(s, 170, 50, 22)
save(s, 'dr-ans-bucket.svg')

s = Pic(300, 330, 'Answer: a bottle')
cx = 150
s.rect(105, 40, 90, 240, 'none', LIGHT, 1.4), s.line(cx, 22, cx, 305, LIGHT, 1.4, '5 4')
ell(s, cx, 44, 17, 4, INK, 3)
s.path(f'M {cx - 17} 44 L {cx - 17} 95 Q {cx - 17} 118 {cx - 45} 140 L {cx - 45} 280 A 45 14 0 0 0 {cx + 45} 280 L {cx + 45} 140 Q {cx + 17} 118 {cx + 17} 95 L {cx + 17} 44', INK, 3)
save(s, 'dr-ans-bottle.svg')


# ==== lesson 02: flat shapes. A shape is ('r', x, y, w, h), ('e', x, y, rx, ry, turn), ('p', points) or ('l', points)
def turn(x, y, cx, cy, a):
    c, q = math.cos(math.radians(a)), math.sin(math.radians(a))
    return cx + (x - cx) * c - (y - cy) * q, cy + (x - cx) * q + (y - cy) * c


def put(s, sh, ox=0, oy=0, k=1.0, color=INK, w=2.6, fill='#ffffff'):
    kind, a = sh[0], sh[1:]
    if kind == 'r':
        s.rect(ox + a[0] * k, oy + a[1] * k, a[2] * k, a[3] * k, fill, color, w)
    elif kind == 'e':
        x, y = ox + a[0] * k, oy + a[1] * k
        r = f' transform="rotate({a[4]} {x:.1f} {y:.1f})"' if len(a) > 4 else ''
        s.add(f'<ellipse cx="{x:.1f}" cy="{y:.1f}" rx="{a[2] * k:.1f}" ry="{a[3] * k:.1f}" fill="{fill}" stroke="{color}" stroke-width="{w}"{r}/>')
    else:
        d = 'M ' + ' L '.join(f'{ox + x * k:.1f} {oy + y * k:.1f}' for x, y in a[0]) + (' Z' if kind == 'p' else '')
        s.path(d, color, w, fill if kind == 'p' else 'none')


def strip(name, title, steps, w=200, h=170, k=1.0, labels=None, final=None):
    """One panel for each step, three in a row so that a phone can show them. The new shapes of a step are orange, and the last panel is the finished picture in ink."""
    n = len(steps) + 1
    s = Pic(w * 3 + 20, (h + 40) * math.ceil(n / 3), title)
    for i in range(n):
        x, y = w * (i % 3) + 12, (h + 40) * (i // 3) + 12
        for j, st in enumerate([final] if final and i == n - 1 else steps[:i + 1]):
            for sh in st:
                new = j == i
                put(s, sh, x, y, k, INK if i == n - 1 else ORANGE if new else GREY, 3 if new or i == n - 1 else 1.8)
        s.t(x + w / 2 - 12, y + h + 14, (labels or [])[i] if labels else ('finished' if i == n - 1 else str(i + 1)), GREY if i < n - 1 else INK)
    save(s, name)


s = Pic(640, 190, 'The four flat shapes: square, triangle, circle and ellipse')
for i, (sh, lab) in enumerate(((('r', 0, 0, 90, 90), 'square'), (('p', [(0, 90), (100, 90), (50, 0)]), 'triangle'), (('e', 45, 45, 46, 46), 'circle'), (('e', 50, 45, 56, 30), 'ellipse'))):
    put(s, sh, 40 + 155 * i, 30, w=3.4), s.t(88 + 155 * i, 165, lab, size=16)
save(s, 'dr-four-shapes.svg')

s = Pic(680, 190, 'A square in three steps, and a check')
for i, lab in enumerate(('1. one side', '2. two equal sides down', '3. close it', 'check: equal slants')):
    x = 45 + 165 * i
    L = [[(0, 0), (90, 0)], [(0, 0), (0, 90)], [(90, 0), (90, 90)], [(0, 90), (90, 90)]]
    for j, l in enumerate(L):
        st = (0, 1, 1, 2)[j]
        if st <= i:
            put(s, ('l', l), x, 30, color=ORANGE if st == i else INK, w=3)
    if i == 3:
        put(s, ('l', [(0, 0), (90, 90)]), x, 30, color=GREEN, w=1.8), put(s, ('l', [(90, 0), (0, 90)]), x, 30, color=GREEN, w=1.8)
    s.t(x + 45, 160, lab, size=13)
save(s, 'dr-square-steps.svg')

rnd = random.Random(7)
s = Pic(640, 330, 'A practice page full of squares and oblongs')
for r in range(3):
    x = 22
    while x < 560:
        w = rnd.choice((44, 58, 74, 92))
        h = w if rnd.random() < .6 else rnd.choice((44, 60, 80))
        a = rnd.choice((0, 0, 0, 12, -14, 25, 45))
        m = max(w, h) if a == 0 else (w + h) * .72
        if x + m > 622:
            break
        cx, cy = x + m / 2, 62 + 104 * r
        k = min(1, 92 / m)
        put(s, ('p', [turn(cx + u * w * k / 2, cy + v * h * k / 2, cx, cy, a) for u, v in ((-1, -1), (1, -1), (1, 1), (-1, 1))]), w=2.4)
        x += m + 14
save(s, 'dr-page-squares.svg')

TRI = [[(10, 80), (90, 80), (50, 5)], [(5, 80), (95, 80), (12, 8)], [(5, 60), (95, 80), (70, 10)], [(35, 90), (65, 90), (50, 0)], [(5, 75), (100, 75), (52, 45)], [(10, 10), (90, 10), (50, 85)]]
s = Pic(660, 290, 'Triangles: three dots, then three lines, and six different ones')
for i in range(2):
    for x, y in TRI[0]:
        s.circle(60 + 150 * i + x, 20 + y, 5, ORANGE)
    if i:
        put(s, ('p', TRI[0]), 60 + 150 * i, 20, fill='none')
s.t(110, 130, '1. three dots'), s.t(260, 130, '2. join them'), s.t(490, 75, 'move one dot, and you have', GREY), s.t(490, 95, 'another triangle', GREY)
for i, tr in enumerate(TRI):
    put(s, ('p', tr), 14 + 107 * i, 170)
save(s, 'dr-triangles.svg')

s = Pic(680, 190, 'A circle inside a square: it touches the middle of each side')
for i, lab in enumerate(('1. a light square', '2. the middle of each side', '3. round the corners', '4. go round again')):
    x = 40 + 165 * i
    put(s, ('r', 0, 0, 100, 100), x, 25, color=ORANGE if i == 0 else LIGHT, w=1.8)
    if i >= 1:
        for u, v in ((50, 0), (100, 50), (50, 100), (0, 50)):
            s.circle(x + u, 25 + v, 5, ORANGE if i < 3 else LIGHT)
    if i >= 2:
        put(s, ('e', 50, 50, 50, 50), x, 25, color=ORANGE if i == 2 else INK, w=2 if i == 2 else 3.4, fill='none')
    s.t(x + 50, 158, lab, size=12.5)
save(s, 'dr-circle-steps.svg')

s = Pic(640, 300, 'Ellipses that fill the space between two lines, from thin to round, and tilted ones')
for y in (30, 130):
    s.line(20, y, 620, y, LIGHT, 1.6)
x = 30
for rx in (9, 16, 24, 33, 42, 50, 62):
    put(s, ('e', x + rx, 80, rx, 50), fill='none'), s.line(x + rx, 22, x + rx, 138, LIGHT, 1, '4 4')
    x += 2 * rx + 15
for i, (a, ry) in enumerate(((0, 10), (0, 22), (20, 16), (-30, 20), (45, 14), (90, 24))):
    put(s, ('e', 62 + 103 * i, 225, 44, ry, a), fill='none')
save(s, 'dr-page-ellipses.svg')

s = Pic(640, 210, 'Shapes that touch, sit inside each other, overlap and stack')
s.t(85, 190, 'touching'), s.t(240, 190, 'inside'), s.t(400, 190, 'one in front'), s.t(560, 190, 'stacked')
put(s, ('e', 45, 100, 32, 32)), put(s, ('r', 77, 68, 64, 64))
put(s, ('r', 185, 40, 110, 110)), put(s, ('e', 240, 95, 55, 55)), put(s, ('p', [turn(240, 40, 240, 95, a) for a in (0, 120, 240)]))
put(s, ('r', 340, 45, 80, 80)), put(s, ('e', 430, 110, 42, 42))
put(s, ('r', 515, 110, 90, 45)), put(s, ('r', 530, 72, 60, 38)), put(s, ('p', [(530, 72), (590, 72), (560, 30)]))
save(s, 'dr-shapes-meet.svg')

HOUSE = [[('r', 25, 70, 130, 85)], [('p', [(12, 70), (168, 70), (90, 10)])], [('r', 75, 105, 30, 50), ('r', 35, 85, 28, 28), ('r', 117, 85, 28, 28)], [('l', [(49, 85), (49, 113)]), ('l', [(35, 99), (63, 99)]), ('l', [(131, 85), (131, 113)]), ('l', [(117, 99), (145, 99)]), ('e', 98, 131, 2.5, 2.5)]]
FISH = [[('e', 80, 80, 62, 36)], [('p', [(136, 80), (174, 48), (174, 112)])], [('p', [(66, 80), (98, 68), (98, 94)]), ('e', 42, 70, 6, 6)], [('l', [(20, 90), (38, 92)]), ('l', [(148, 74), (168, 62)]), ('l', [(148, 86), (168, 98)])]]
DANFO = [[('r', 8, 40, 164, 80)], [('e', 45, 122, 18, 18), ('e', 135, 122, 18, 18)], [('r', 18, 50, 32, 28), ('r', 56, 50, 32, 28), ('r', 94, 50, 32, 28), ('r', 134, 50, 30, 28)], [('l', [(8, 88), (172, 88)]), ('l', [(8, 96), (172, 96)]), ('e', 45, 122, 7, 7), ('e', 135, 122, 7, 7), ('r', 165, 100, 9, 9), ('l', [(92, 78), (92, 120)])]]
HEN = [[('e', 88, 88, 48, 32)], [('e', 142, 46, 18, 18), ('p', [(48, 74), (12, 44), (22, 92)])], [('p', [(159, 40), (178, 47), (159, 54)]), ('p', [(64, 82), (112, 82), (76, 106)]), ('e', 147, 42, 3, 3)], [('l', [(126, 55), (118, 69)]), ('l', [(151, 62), (134, 84)]), ('l', [(78, 120), (78, 146), (92, 146)]), ('l', [(100, 119), (100, 146), (114, 146)]), ('p', [(131, 32), (135, 18), (141, 28), (147, 16), (152, 31)])]]
strip('dr-house.svg', 'A house from a square, a triangle and small squares', HOUSE, 180)
strip('dr-fish.svg', 'A fish from an ellipse, triangles and a circle', FISH, 190)
strip('dr-danfo.svg', 'A danfo bus from oblongs and circles', DANFO, 190)
strip('dr-hen.svg', 'A hen from ellipses, circles and triangles', HEN, 190)


def answer(name, title, shapes, w=320, h=230):
    s = Pic(w, h, title)
    for sh in shapes:
        put(s, sh, 20, 20, w=3)
    save(s, name)


answer('dr-ans-cat.svg', 'Answer: a cat face from a circle and triangles', [('p', [(68, 62), (72, 0), (122, 34)]), ('p', [(212, 62), (208, 0), (158, 34)]), ('e', 140, 105, 82, 78), ('e', 112, 90, 9, 12), ('e', 168, 90, 9, 12), ('p', [(130, 115), (150, 115), (140, 127)]), ('l', [(140, 127), (140, 140), (122, 148)]), ('l', [(140, 140), (158, 148)]), ('l', [(100, 122), (36, 112)]), ('l', [(100, 130), (36, 136)]), ('l', [(180, 122), (244, 112)]), ('l', [(180, 130), (244, 136)])])
answer('dr-ans-lorry.svg', 'Answer: a lorry from oblongs and circles', [('r', 0, 30, 185, 105), ('r', 190, 65, 75, 70), ('r', 220, 75, 38, 28), ('e', 45, 140, 22, 22), ('e', 135, 140, 22, 22), ('e', 230, 140, 22, 22), ('e', 45, 140, 8, 8), ('e', 135, 140, 8, 8), ('e', 230, 140, 8, 8)], 310, 210)

# ==== lesson 03: boxes. A solid is a list of flat faces in space (x to the right, y away from us, z up), seen from far away
def see(pt, yaw, pitch):
    x, y = turn(pt[0], pt[1], 0, 0, yaw)
    q = math.radians(pitch)
    return x, -(pt[2] * math.cos(q) + y * math.sin(q))


def area2(p):
    return sum(p[i][0] * p[i - 1][1] - p[i - 1][0] * p[i][1] for i in range(len(p)))


def box_faces(w, d, h, at=(0, 0, 0)):
    """The six faces of a box, each listed so that we go round it the same way when we look at it from outside."""
    X, Y, Z = at
    v = [(X + a * w / 2, Y + b * d / 2, Z + c * h) for c in (0, 1) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    return [[v[i] for i in f] for f in ((0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (4, 5, 6, 7), (3, 2, 1, 0))]


def seen(faces, yaw, pitch, front=True):
    """The faces turned towards us, or the hidden ones, as flat shapes on the paper."""
    out = []
    for f in faces:
        p = [see(q, yaw, pitch) for q in f]
        if abs(area2(p)) > 1e-6 and (area2(p) > 0) == front:
            out.append(('p', p))
    return out


assert [len(seen(box_faces(2, 2, 2), a, b)) for a, b in ((0, 0), (0, 25), (35, 0), (35, 25))] == [1, 2, 2, 3]       # never more than three


def solid(s, faces, x, y, yaw, pitch, w=3, fill='#ffffff', color=INK, through=False):
    if through:
        for f in seen(faces, yaw, pitch, False):
            put(s, f, x, y, color='#7b8794', w=1.5, fill='none')
    for f in seen(faces, yaw, pitch):
        put(s, f, x, y, color=color, w=w, fill='none' if through else fill)


def slant(sq, dx, dy):
    """A flat shape copied and joined to its copy: the lines from each corner, and the corners of the copy."""
    return [('l', [a, (a[0] + dx, a[1] + dy)]) for a in sq], [(x + dx, y + dy) for x, y in sq]


s = Pic(640, 270, 'A box with its width, height and depth, and a face, an edge and a corner')
x, y, a, dx, dy = 70, 90, 130, 62, -48
put(s, ('p', [(x, y), (x + dx, y + dy), (x + a + dx, y + dy), (x + a, y)]), w=3, fill='#ffedd5'), put(s, ('p', [(x + a, y), (x + a + dx, y + dy), (x + a + dx, y + dy + a), (x + a, y + a)]), w=3, fill='#dcfce7'), put(s, ('r', x, y, a, a), w=3, fill='#dbeafe')
s.t(x + a / 2, y + a + 26, 'width', BLUE), s.t(x - 34, y + a / 2, 'height', BLUE), s.t(x + a + dx - 2, y + a - 6, 'depth', ORANGE, 14, 'start')
x = 400
put(s, ('p', [(x, y), (x + dx, y + dy), (x + a + dx, y + dy), (x + a, y)]), w=3), put(s, ('p', [(x + a, y), (x + a + dx, y + dy), (x + a + dx, y + dy + a), (x + a, y + a)]), w=3), put(s, ('r', x, y, a, a), w=3, fill='#dbeafe')
s.t(x + a / 2, y + a / 2 + 5, 'face', BLUE, 16), s.line(x + a, y, x + a, y + a, ORANGE, 5), s.t(x + a - 24, y + a - 14, 'edge', ORANGE)
s.circle(x, y, 8, GREEN), s.t(x - 36, y + 2, 'corner', GREEN)
save(s, 'dr-box-parts.svg')

SQ = [(20, 60), (110, 60), (110, 150), (20, 150)]
sl, back = slant(SQ, 48, -38)
strip('dr-box-steps.svg', 'A box from a square: slanting lines from three corners, and two lines to close it',
      [[('p', SQ)], [sl[0], sl[1], sl[2]], [('l', back[:3])]], 190, 170)

s = Pic(660, 200, 'The same square with its depth going four ways')
for i, (dx, dy, lab) in enumerate(((36, -30, 'up right'), (-36, -30, 'up left'), (36, 30, 'down right'), (-36, 30, 'down left'))):
    x, y = (30, 215, 355, 540)[i], 52
    sq = [(0, 0), (80, 0), (80, 80), (0, 80)]
    _, bk = slant(sq, dx, dy)
    for a, b in ((0, 1), (1, 2), (2, 3), (3, 0)):
        f = [sq[a], sq[b], bk[b], bk[a]]
        if area2(f) > 0:
            put(s, ('p', f), x, y, w=2.8, fill='#ffedd5')
    put(s, ('p', sq), x, y, w=2.8), s.t(x + 40, 188, lab)
save(s, 'dr-box-ways.svg')

s = Pic(600, 220, 'A solid box and the same box drawn as if it were made of glass')
for i in (0, 1):
    sq = [(60 + 290 * i, 70), (170 + 290 * i, 70), (170 + 290 * i, 180), (60 + 290 * i, 180)]
    ls, bk = slant(sq, 55, -42)
    if i:
        put(s, ('l', [bk[0], bk[3], bk[2]]), color=ORANGE, w=2.2), put(s, ls[3], color=ORANGE, w=2.2)
    put(s, ('p', sq), w=3, fill='none'), put(s, ('l', bk[:3]), w=3)
    for l in ls[:3]:
        put(s, l, w=3)
    s.t(142 + 290 * i, 208, ('what you see', 'a glass box')[i])
save(s, 'dr-box-glass.svg')

# corner first: the nearest edge, then everything runs back from it
V = {k: see(q, 38, 28) for k, q in {'a': (-50, -50, 0), 'b': (50, -50, 0), 'c': (50, 50, 0), 'd': (-50, 50, 0), 'A': (-50, -50, 95), 'B': (50, -50, 95), 'C': (50, 50, 95), 'D': (-50, 50, 95)}.items()}
near_v = max('abcd', key=lambda k: V[k][1])
order = 'abcd'
r_, l_, f_ = order[(order.index(near_v) + 1) % 4], order[order.index(near_v) - 1], order[(order.index(near_v) + 2) % 4]
P_ = {k: (v[0] + 85, v[1] + 128) for k, v in V.items()}
L_ = lambda *k: ('l', [P_[i] for i in k])  # noqa: E731
strip('dr-box-corner.svg', 'A box from its nearest edge', [[L_(near_v, near_v.upper())], [L_(near_v, r_), L_(near_v, l_), L_(near_v.upper(), r_.upper()), L_(near_v.upper(), l_.upper())], [L_(r_, r_.upper()), L_(l_, l_.upper())], [L_(l_.upper(), f_.upper(), r_.upper())]], 190, 170)

s = Pic(660, 370, 'One box turned a little more each time')
for i, a in enumerate((0, 15, 30, 45, 60, 75)):
    x, y = 115 + 215 * (i % 3), 112 + 180 * (i // 3)
    solid(s, box_faces(90, 60, 72), x, y, -a, 25)
    s.t(x, y + 58, ('from the front', 'turned a little', 'more', 'corner first', 'the short side comes', 'nearly side on')[i], GREY, 13)
save(s, 'dr-box-turn.svg')

s = Pic(660, 210, 'The same box from below, level with the eye, and from higher and higher')
for i, (b, lab) in enumerate(((-28, 'from below'), (0, 'level'), (22, 'a bit above'), (50, 'high above'), (90, 'straight down'))):
    n = seen(box_faces(66, 66, 66), 35, b)
    xs, ys = [p[0] for f in n for p in f[1]], [p[1] for f in n for p in f[1]]
    solid(s, box_faces(66, 66, 66), 70 + 130 * i, 95 - (min(ys) + max(ys)) / 2, 35, b), s.t(70 + 130 * i, 190, lab, size=13)
save(s, 'dr-box-heights.svg')

s = Pic(660, 230, 'Four boxes with different sizes: a brick, a book, a fridge and a phone')
for x, y, (w, d, h), a, lab in ((85, 165, (90, 42, 30), 28, 'brick'), (255, 160, (72, 96, 12), 32, 'book'), (420, 178, (58, 54, 140), 35, 'fridge'), (570, 160, (38, 78, 5), -38, 'phone')):
    solid(s, box_faces(w, d, h), x, y, a, 28), s.t(x, 218, lab)
save(s, 'dr-box-sizes.svg')

# a solid house: the flat front of lesson 02, pushed back
FR = [(18, 78), (92, 78), (92, 150), (18, 150)]
AP, D3 = (55, 34), (66, -24)
mv = lambda p: (p[0] + D3[0], p[1] + D3[1])  # noqa: E731
strip('dr-solid-house.svg', 'A solid house: the front, the lines going back, the far side, and the details',
      [[('p', FR), ('p', [FR[0], FR[1], AP])], [('l', [AP, mv(AP)]), ('l', [FR[1], mv(FR[1])]), ('l', [FR[2], mv(FR[2])])], [('l', [mv(AP), mv(FR[1]), mv(FR[2])])],
       [('r', 44, 108, 22, 42), ('p', [(112, 92), (138, 82.5), (138, 105.5), (112, 115)])]], 190, 170)

RAD = [(10, 60), (130, 60), (130, 142), (10, 142)]
rl, rb = slant(RAD, 34, -26)
strip('dr-radio.svg', 'A radio: a wide box, two speakers, a dial, and a handle',
      [[('p', RAD), rl[0], rl[1], rl[2], ('l', rb[:3])], [('e', 38, 108, 21, 21), ('e', 102, 108, 21, 21)], [('r', 52, 68, 36, 14), ('e', 38, 108, 8, 8), ('e', 102, 108, 8, 8), ('e', 70, 100, 4, 4), ('e', 70, 118, 4, 4)], [('l', [(38, 46), (38, 18), (136, 18), (136, 46)])]], 190, 170)


def moved(shapes, x, y):
    return [(k, [(a + x, b + y) for a, b in p]) for k, p in shapes]


legs = sorted(((a, b) for a in (-1, 1) for b in (-1, 1)), key=lambda q: see((q[0] * 58, q[1] * 34, 0), 32, 26)[1])
top = moved(seen(box_faces(132, 84, 8, (0, 0, 62)), 32, 26), 88, 128)
leg = [f for a, b in legs for f in moved(seen(box_faces(9, 9, 62, (a * 58, b * 34, 0)), 32, 26), 88, 128)]


def table(name):
    """Three panels: a flat box in the air, the four legs, and the finished table. The top hides the ends of the legs."""
    s = Pic(590, 210, 'A table: a flat box in the air, and four thin boxes for legs')
    for i, lab in enumerate(('1', '2', 'finished')):
        x = 8 + 192 * i
        if i:
            for f in leg:
                put(s, f, x, 12, color=ORANGE if i == 1 else INK, w=2.4)
        for f in top:
            put(s, f, x, 12, color=(ORANGE, GREY, INK)[i], w=(3, 1.8, 3)[i])
        s.t(x + 90, 196, lab, INK if i == 2 else GREY)
    save(s, name)


table('dr-table.svg')

s = Pic(300, 240, 'Answer: a small box standing on a big box')
solid(s, box_faces(130, 90, 60), 150, 175, 35, 28), solid(s, box_faces(56, 46, 50, (0, 0, 60)), 150, 175, 35, 28)
save(s, 'dr-ans-stack.svg')
s = Pic(300, 210, 'Answer: a box on a high shelf, seen from below')
solid(s, box_faces(120, 80, 84), 150, 130, 32, -28)
save(s, 'dr-ans-below.svg')

# ==== lesson 04: tubes, cones and balls
def arc(cx, cy, rx, ry, a0=0, a1=360, tilt=0, n=48):
    """A piece of an ellipse as a line. 0 to 180 degrees is the near (lower) half."""
    return ('l', [turn(cx + rx * math.cos(math.radians(a0 + (a1 - a0) * i / n)), cy + ry * math.sin(math.radians(a0 + (a1 - a0) * i / n)), cx, cy, tilt) for i in range(n + 1)])


def tangent(cx, cy, rx, ry, h):
    """Where the two sides of a cone touch its ellipse, when the tip is h above the middle."""
    tx, ty = rx * math.sqrt(1 - (ry / h) ** 2), -ry * ry / h
    assert abs((tx / rx) ** 2 + (ty / ry) ** 2 - 1) < 1e-9 and abs(ty * -h / ry ** 2 - 1) < 1e-9          # on the ellipse, and its tangent goes through the tip
    return [(cx - tx, cy + ty), (cx + tx, cy + ty)]


def tube(s, x, y, n, r, a, q, w=3, hidden=False, axis=False):
    """A tube whose near end is at (x, y). Its far end is n away in direction a (degrees, clockwise on the page), and q is how round the ends are."""
    fx, fy = x + n * math.cos(math.radians(a)), y + n * math.sin(math.radians(a))
    far = [turn(fx + r * q * math.cos(math.radians(b)), fy + r * math.sin(math.radians(b)), fx, fy, a) for b in range(-90, 91, 5)]
    side = [turn(x, y - r, x, y, a), turn(x, y + r, x, y, a)]
    put(s, ('p', [side[0]] + far + [side[1]]), color='none', w=0)
    put(s, ('l', [side[0]] + far + [side[1]]), w=w)
    if hidden:
        put(s, ('l', [turn(fx + r * q * math.cos(math.radians(b)), fy + r * math.sin(math.radians(b)), fx, fy, a) for b in range(90, 271, 5)]), color=LIGHT, w=1.6)
    put(s, ('e', x, y, r * q, r, a), w=w)
    if axis:
        c, d = math.cos(math.radians(a)), math.sin(math.radians(a))
        s.line(x - 26 * c, y - 26 * d, fx + 26 * c, fy + 26 * d, ORANGE, 1.8, '6 4')


def cone(s, x, y, rx, ry, h, a=0, w=3, hidden=False):
    """A cone with the middle of its round end at (x, y) and its tip h away. a = 0 points the tip up."""
    t1, t2 = tangent(x, y, rx, ry, h)
    e = math.degrees(math.atan2((t2[1] - y) / ry, (t2[0] - x) / rx))
    rot = lambda ps: [turn(*q, x, y, a) for q in ps]  # noqa: E731
    near_ = arc(x, y, rx, ry, e, 180 - e)[1]
    if hidden:
        put(s, ('l', rot(arc(x, y, rx, ry, 180 - e, 360 + e)[1])), color=LIGHT, w=1.6)
    put(s, ('p', rot([(x, y - h)] + near_)), w=w, fill='none' if hidden else '#ffffff')


def ball(s, x, y, r, yaw, pitch, roll=0, w=3, hidden=False):
    """A ball with a belt round its middle and a line over its top. The front halves are dark."""
    put(s, ('e', x, y, r, r), w=w)
    for f in (lambda b: (math.cos(b), math.sin(b), 0), lambda b: (0, math.cos(b), math.sin(b))):
        run, was = [], None
        for i in range(0, 721, 4):
            q = f(math.radians(i))
            u, v = see(q, yaw, pitch)
            _, yy = turn(q[0], q[1], 0, 0, yaw)
            toward = -yy * math.cos(math.radians(pitch)) + q[2] * math.sin(math.radians(pitch)) >= 0
            if toward != was and run:
                if len(run) > 1 and (was or hidden):
                    put(s, ('l', run), color=INK if was else LIGHT, w=2.2 if was else 1.4)
                run = run[-1:] if len(run) else []
            u, v = turn(u, v, 0, 0, roll)
            run.append((x + r * u, y + r * v))
            was = toward
            if i > 400 and toward is False:
                break


s = Pic(640, 220, 'The three round solids: a tube, a cone and a ball')
tube(s, 110, 45, 115, 48, 90, .28), cone(s, 320, 155, 58, 17, 120), ball(s, 530, 105, 62, 25, 22)
for x, lab in ((110, 'tube'), (320, 'cone'), (530, 'ball')):
    s.t(x, 208, lab, size=16)
save(s, 'dr-round-three.svg')

C = 88
strip('dr-tube-steps.svg', 'A tube in steps: a middle line, two ellipses, and two sides',
      [[('l', [(C, 8), (C, 158)])], [arc(C, 38, 42, 11), arc(C, 126, 42, 14)], [('l', [(C - 42, 38), (C - 42, 126)]), ('l', [(C + 42, 38), (C + 42, 126)])]], 190, 170,
      final=[('l', [(C - 42, 38), (C - 42, 126)]), ('l', [(C + 42, 38), (C + 42, 126)]), arc(C, 38, 42, 11), arc(C, 126, 42, 14, 0, 180)])

s = Pic(660, 380, 'Tubes pointing six ways, each with its middle line')
for i, (a, q, n) in enumerate(((90, .3, 90), (0, .35, 95), (-40, .45, 85), (35, .55, 70), (150, .4, 90), (-90, .75, 45))):
    c, d = math.cos(math.radians(a)), math.sin(math.radians(a))
    tube(s, 110 + 220 * (i % 3) - n / 2 * c, 95 + 190 * (i // 3) - n / 2 * d, n, 34, a, q, axis=True)
save(s, 'dr-tube-tilt.svg')

T1, T2 = tangent(C, 122, 48, 14, 105)
E_ = math.degrees(math.atan2((T2[1] - 122) / 14, (T2[0] - C) / 48))
strip('dr-cone-steps.svg', 'A cone in steps: an ellipse, a middle line with a tip, and two sides that touch the ellipse',
      [[arc(C, 122, 48, 14)], [('l', [(C, 122), (C, 17)]), ('e', C, 17, 3, 3)], [('l', [T1, (C, 17), T2])]], 190, 170, final=[('l', [(C, 17)] + arc(C, 122, 48, 14, E_, 180 - E_)[1] + [(C, 17)])])

s = Pic(660, 200, 'Five cones: a tall one, a flat one, one on its tip, and two that lean')
cone(s, 65, 150, 34, 9, 120), cone(s, 190, 140, 55, 16, 60), cone(s, 330, 45, 36, 10, 115, 180), cone(s, 430, 135, 36, 13, 95, 50), cone(s, 600, 125, 36, 17, 90, -65)
put(s, ('e', 330, 45, 36, 10), w=3), put(s, ('e', 600, 125, 36, 17, -65), w=3)
save(s, 'dr-cones.svg')

BR = 58
strip('dr-ball-steps.svg', 'A ball in steps: a circle, a belt round it, and a line over the top',
      [[('e', C, 82, BR, BR)], [arc(C, 82, BR, 19)], [arc(C, 82, 21, BR)]], 190, 170,
      final=[('e', C, 82, BR, BR), arc(C, 82, BR, 19, 0, 180), arc(C, 82, 21, BR, 90, 270)])

s = Pic(660, 190, 'The same ball turned four ways. Its two lines show where it looks')
for i, (yw, pt, rl) in enumerate(((0, 12, 0), (35, 20, 0), (-35, -20, 0), (30, 25, 25))):
    ball(s, 90 + 160 * i, 80, 56, yw, pt, rl)
    s.t(90 + 160 * i, 170, ('to us', 'to one side, from above', 'the other way, from below', 'tilted')[i], GREY, 12)
save(s, 'dr-ball-turn.svg')

s = Pic(640, 230, 'Solids that join: a tube on a box, a cone on a tube, and a ball on a tube')
solid(s, box_faces(110, 80, 50), 110, 185, 32, 28), tube(s, 110, 55, 58, 24, 90, .47)
tube(s, 325, 100, 85, 36, 90, .28), cone(s, 325, 100, 48, 13, 72)
tube(s, 530, 105, 85, 22, 90, .28), put(s, ('e', 530, 72, 44, 44), w=3)
save(s, 'dr-join.svg')

# things
I1, I2 = [(2 * C - x, 2 * 78 - y) for x, y in tangent(C, 78, 34, 9, 82)]
WAFER = [('l', [(C - 22, 90), (C + 10, 134)]), ('l', [(C - 4, 88), (C + 17, 116)]), ('l', [(C + 22, 90), (C - 10, 134)]), ('l', [(C + 4, 88), (C - 17, 116)])]
strip('dr-ice-cream.svg', 'An ice cream: a cone on its tip, a ball in it, and the lines of the wafer',
      [[('l', [I1, (C, 160), I2]), arc(C, 78, 34, 9)], [('e', C, 52, 37, 37)], [arc(C, 78, 34, 9, 0, 180)] + WAFER], 190, 170,
      final=[('e', C, 78, 34, 9), ('e', C, 52, 37, 37), ('p', [(C, 160)] + arc(C, 78, 34, 9, 0, 180)[1])] + WAFER)

GAS = [('l', [(C - 42, 72), (C - 42, 138)]), ('l', [(C + 42, 72), (C + 42, 138)])]
strip('dr-gas.svg', 'A gas cylinder: a tube, half a ball on top, a small tube for the valve, and a collar',
      [[arc(C, 72, 42, 10)] + GAS + [arc(C, 138, 42, 12)], [arc(C, 72, 42, 32, 180, 360)], [('l', [(C - 8, 42), (C - 8, 26)]), ('l', [(C + 8, 42), (C + 8, 26)]), arc(C, 26, 8, 3)], [('l', [(C - 24, 46), (C - 24, 18)]), ('l', [(C + 24, 46), (C + 24, 18)]), arc(C, 18, 24, 6)]], 190, 170,
      final=GAS + [arc(C, 138, 42, 12, 0, 180), arc(C, 72, 42, 32, 180, 360), arc(C, 72, 42, 10, 0, 180), ('p', [(C - 8, 40), (C - 8, 26), (C + 8, 26), (C + 8, 40)]), ('p', arc(C, 18, 24, 6)[1]), ('p', [(C - 24, 46)] + arc(C, 18, 24, 6, 180, 0)[1] + arc(C, 46, 24, 6, 0, 180)[1])])

U1, U2 = tangent(C, 52, 78, 13, 42)
EU = math.degrees(math.atan2((U2[1] - 52) / 13, (U2[0] - C) / 78))
rim = arc(C, 52, 78, 13, EU, 180 - EU)[1]
UMB = ('p', [(C, 10)] + rim)
POLE = ('p', [(C - 3, 50), (C + 3, 50), (C + 3, 156), (C - 3, 156)])
SEAT = [('p', [(118, 122), (124, 154)]), ('p', [(150, 122), (144, 154)]), ('p', [(134, 126), (134, 160)]), ('p', arc(134, 118, 24, 6, 180, 360)[1] + arc(134, 124, 24, 6, 0, 180)[1]), arc(134, 118, 24, 6)]
strip('dr-umbrella.svg', 'A big umbrella and a stool: a long thin tube, a flat cone, lines from the tip, and a flat tube on three legs',
      [[POLE], [UMB], [('l', [(C, 10), rim[i]]) for i in (12, 24, 36)], SEAT], 190, 170, final=[POLE, UMB] + [('l', [(C, 10), rim[i]]) for i in (12, 24, 36)] + SEAT)

s = Pic(320, 190, 'Answer: a tin lying on its side')
tube(s, 85, 95, 140, 52, 0, .4, hidden=True, axis=True)
save(s, 'dr-ans-tin.svg')
s = Pic(380, 170, 'Answer: a pencil from a tube and a cone')
tx, ty = tangent(0, 0, 26, 9, 62)[1]
tube(s, 330, 85, 210, 26, 180, 9 / 26)
put(s, ('p', [(120 - 62, 85), (120 + ty, 85 - tx), (120 + ty, 85 + tx)]), color='none', w=0)
put(s, ('l', [(120 + ty, 85 - tx), (58, 85), (120 + ty, 85 + tx)]), w=3)
put(s, ('l', [(120 + 9 * math.cos(math.radians(b)), 85 + 26 * math.sin(math.radians(b))) for b in range(-90, 91, 5)]), w=3)
put(s, ('p', [(58, 85), (73, 85 - 6.2), (75, 85), (73, 85 + 6.2)]), w=2, fill=INK)
save(s, 'dr-ans-pencil.svg')

# ==== lesson 05: proportion. Heights in cm: stool 45, table 75, person sitting 130, person standing 170, rim of the umbrella 200
STOOL, TABLE_H, SITTING, STANDING, SHADE_H = 45, 75, 130, 170, 200
assert [round(v / STOOL, 1) for v in (STOOL, TABLE_H, SITTING, STANDING, SHADE_H)] == [1, 1.7, 2.9, 3.8, 4.4]
SKIN = '#e2e8f0'


def stool(s, x, g, k, h=STOOL, w=2.6, fill='#ffffff'):
    r = 17 * k * h / STOOL
    y, q = g - h * k, r * .26
    for a in (-.8, .8, .1):
        put(s, ('p', [(x + r * a - 2.4 * k, y + 3), (x + r * a + 2.4 * k, y + 3), (x + r * a * 1.15 + 2 * k, g + (3 if a == .1 else 0)), (x + r * a * 1.15 - 2 * k, g + (3 if a == .1 else 0))]), w=w * .8, fill=fill)
    put(s, ('p', arc(x, y, r, q, 180, 360)[1] + arc(x, y + 5 * k, r, q, 0, 180)[1]), w=w, fill=fill)
    put(s, arc(x, y, r, q), w=w * .8)


def umbrella(s, x, g, k, rim=SHADE_H, r=105, top=48):
    ry, y = r * k * .14, g - rim * k
    put(s, ('r', x - 2 * k, y, 4 * k, rim * k), w=2.2)
    e = math.degrees(math.atan2((tangent(x, y, r * k, ry, top * k)[1][1] - y) / ry, (tangent(x, y, r * k, ry, top * k)[1][0] - x) / (r * k)))
    edge = arc(x, y, r * k, ry, e, 180 - e)[1]
    put(s, ('p', [(x, y - top * k)] + edge), w=2.8)
    for i in (12, 24, 36):
        put(s, ('l', [(x, y - top * k), edge[i]]), w=1.6)


def person(s, x, g, k, sit=False, side=1):
    """A plain stand-in made of simple shapes, 170 tall, or 130 on a stool of 45."""
    top = (SITTING if sit else STANDING) * k
    if sit:
        put(s, ('p', [(x - 9 * k, g - 50 * k), (x + side * 40 * k, g - 52 * k), (x + side * 40 * k, g - 40 * k), (x - 9 * k, g - 38 * k)]), w=2, fill=SKIN)
        put(s, ('p', [(x + side * 30 * k, g - 46 * k), (x + side * 40 * k, g - 46 * k), (x + side * 40 * k, g), (x + side * 30 * k, g)]), w=2, fill=SKIN)
        put(s, ('p', [(x - 13 * k, g - 104 * k), (x + 13 * k, g - 104 * k), (x + 11 * k, g - 42 * k), (x - 11 * k, g - 42 * k)]), w=2, fill=SKIN)
    else:
        for a in (-1, 1):
            put(s, ('p', [(x + a * 1 * k, g - 84 * k), (x + a * 14 * k, g - 84 * k), (x + a * 12 * k, g), (x + a * 3 * k, g)]), w=2, fill=SKIN)
        put(s, ('p', [(x - 20 * k, g - 143 * k), (x + 20 * k, g - 143 * k), (x + 15 * k, g - 80 * k), (x - 15 * k, g - 80 * k)]), w=2, fill=SKIN)
    put(s, ('e', x, g - top + 12 * k, 9.5 * k, 12 * k), w=2, fill=SKIN)


def bench(s, x, g, k, h=TABLE_H, wd=100):
    """A table from the front, with a little of its top showing."""
    a = wd * k / 2
    for q in (-1, 1):
        put(s, ('r', x + q * (a - 6 * k) - 3 * k, g - h * k + 4 * k, 6 * k, (h - 4) * k), w=2)
    put(s, ('p', [(x - a, g - h * k), (x + a, g - h * k), (x + a - 10 * k, g - (h + 10) * k), (x - a + 10 * k, g - (h + 10) * k)]), w=2.4)
    put(s, ('r', x - a, g - h * k, 2 * a, 6 * k), w=2.4)


s = Pic(660, 270, 'Three stalls with the same shapes. In the first the stool is huge, in the second the umbrella is too low, in the third the sizes fit')
for i, (st, rim, lab, c) in enumerate(((110, SHADE_H, 'a stool for a giant', RED), (STOOL, 95, 'mind your head!', RED), (STOOL, SHADE_H, 'now it works', GREEN))):
    x = 115 + 215 * i
    s.line(x - 95, 230, x + 95, 230, GREY, 2)
    umbrella(s, x, 230, .85, rim, 100), stool(s, x + 45, 230, .85, st), s.t(x, 258, lab, c, 15)
save(s, 'dr-prop-stalls.svg')

s = Pic(640, 250, 'Lines cut into halves, quarters and thirds by eye')
for i, (n, lab) in enumerate(((2, 'halves'), (4, 'quarters'), (3, 'thirds'))):
    y = 45 + 80 * i
    s.line(110, y, 610, y, INK, 3), s.t(55, y + 5, lab, GREY)
    for j in range(n + 1):
        x = 110 + 500 * j / n
        s.line(x, y - 12, x, y + 12, ORANGE if 0 < j < n else INK, 3)
        if j:
            s.t(x - 250 / n, y + 28, f'1/{n}', BLUE, 13)
save(s, 'dr-prop-cut.svg')

s = Pic(660, 250, 'Four oblongs: as tall as wide, twice as tall, one and a half times as tall, and three times as wide as tall')
for x, w, h, u, lab in ((40, 90, 90, (1, 1), '1 wide, 1 tall'), (190, 90, 180, (1, 2), '1 wide, 2 tall'), (340, 80, 120, (2, 3), '2 wide, 3 tall'), (475, 165, 55, (3, 1), '3 wide, 1 tall')):
    s.rect(x, 210 - h, w, h, '#ffffff', INK, 3)
    assert abs(w / u[0] - h / u[1]) < 1e-9
    for j in range(1, u[0]):
        s.line(x + w * j / u[0], 210 - h, x + w * j / u[0], 210, ORANGE, 1.6, '5 4')
    for j in range(1, u[1]):
        s.line(x, 210 - h * j / u[1], x + w, 210 - h * j / u[1], ORANGE, 1.6, '5 4')
    s.t(x + w / 2, 236, lab, GREY, 13)
save(s, 'dr-prop-oblongs.svg')


def bottle(s, cx, top, u, w=3):
    """A bottle 2 units wide and 6 tall: the neck is 2 tall and the body 4."""
    put(s, ('p', [(cx - .45 * u, top), (cx + .45 * u, top), (cx + .45 * u, top + 1.2 * u), (cx + .8 * u, top + 1.7 * u), (cx + u, top + 2.2 * u), (cx + u, top + 6 * u), (cx - u, top + 6 * u), (cx - u, top + 2.2 * u), (cx - .8 * u, top + 1.7 * u), (cx - .45 * u, top + 1.2 * u)]), w=w)
    s.line(cx - .45 * u, top + .5 * u, cx + .45 * u, top + .5 * u, INK, 2)


s = Pic(660, 250, 'From the side: the eye, a straight arm with an upright pencil, and a bottle far away. Two lines of sight touch the ends of the bottle and cross the pencil')
ex, ey, px = 60, 120, 230
bottle(s, 560, 40, 26, 2.6)
top, low = 40, 40 + 6 * 26
f = (px - ex) / (560 - ex)
y1, y2 = ey + (top - ey) * f, ey + (low - ey) * f
s.line(ex, ey, 560, top, ORANGE, 1.8, '6 4'), s.line(ex, ey, 560, low, ORANGE, 1.8, '6 4')
put(s, ('p', [(px - 4, y1 + 14), (px + 4, y1 + 14), (px + 4, y2 + 62), (px - 4, y2 + 62)]), w=2, fill='#fde68a'), put(s, ('p', [(px - 4, y1 + 14), (px + 4, y1 + 14), (px, y1)]), w=2)
s.line(ex + 12, y2 + 34, px - 6, y2 + 14, INK, 9), put(s, ('e', px, y2 + 12, 11, 11), w=2, fill=SKIN), put(s, ('e', px + 3, y2, 5, 5), w=2, fill=SKIN)
put(s, ('e', ex - 6, ey, 13, 8), w=2), s.circle(ex, ey, 4, INK)
s.t(ex, ey - 22, 'one eye open'), s.t(140, y2 + 66, 'arm straight', INK), s.t(px, y1 - 14, 'tip: top of the bottle', ORANGE, 13), s.t(px + 18, y2 + 52, 'thumbnail: bottom of the bottle', ORANGE, 13, 'start')
s.t(560, 226, 'the real bottle', GREY)
save(s, 'dr-prop-pencil.svg')

s = Pic(560, 290, 'A bottle measured with its own width: it is 3 widths tall, and the neck takes one of them')
bottle(s, 170, 30, 38)
s.line(132, 270, 208, 270, ORANGE, 5)
s.t(170, 286, '1 width', ORANGE, 13)
for j in range(3):
    s.line(250, 30 + 76 * j + 3, 250, 30 + 76 * (j + 1) - 3, ORANGE if j % 2 == 0 else BLUE, 5), s.t(266, 30 + 76 * (j + .5) + 5, str(j + 1), ORANGE if j % 2 == 0 else BLUE, 17, 'start')
    s.line(126, 30 + 76 * (j + 1), 246, 30 + 76 * (j + 1), LIGHT, 1.3, '5 4')
s.t(320, 90, 'the neck and shoulders', GREY, 14, 'start'), s.t(320, 110, 'take 1 width', GREY, 14, 'start'), s.t(320, 180, 'the body', GREY, 14, 'start'), s.t(320, 200, 'takes 2 widths', GREY, 14, 'start')
save(s, 'dr-prop-unit.svg')

# a cooking pot, 3 wide and 2 tall without its ears
PX, PY, PU = 25, 40, 44
POT = [arc(PX + 1.5 * PU, PY + 10, 1.5 * PU, 10), ('l', [(PX, PY + 10)] + [(PX + 1.5 * PU - 1.5 * PU * math.cos(math.radians(a)) ** .5, PY + 1.1 * PU + .9 * PU * math.sin(math.radians(a))) for a in range(0, 90, 6)] + [(PX + 1.5 * PU + 1.5 * PU * math.cos(math.radians(a)) ** .5, PY + 1.1 * PU + .9 * PU * math.sin(math.radians(a))) for a in range(90, -1, -6)] + [(PX + 3 * PU, PY + 10)])]
EARS = [('l', [(PX, PY + 22), (PX - 14, PY + 22), (PX - 14, PY + 40), (PX, PY + 40)]), ('l', [(PX + 3 * PU, PY + 22), (PX + 3 * PU + 14, PY + 22), (PX + 3 * PU + 14, PY + 40), (PX + 3 * PU, PY + 40)])]
strip('dr-prop-frame.svg', 'A cooking pot in steps: a light frame 3 wide and 2 tall, its middle lines, and then the pot that touches the frame on every side',
      [[('r', PX, PY, 3 * PU, 2 * PU)], [('l', [(PX + 1.5 * PU, PY - 8), (PX + 1.5 * PU, PY + 2 * PU + 8)]), ('l', [(PX - 8, PY + PU), (PX + 3 * PU + 8, PY + PU)])], POT, EARS], 200, 150,
      labels=['1. frame: 3 by 2', '2. the middle', '3. the big shape', '4. small parts', 'finished'], final=EARS + POT)


def kettle(s, w=3):
    put(s, ('p', [(150, 120), (120, 215), (300, 215), (270, 120)]), w=w), put(s, ('p', arc(210, 120, 60, 14)[1]), w=w)
    put(s, ('p', [(277, 142), (350, 100), (362, 112), (290, 186)]), w=w), put(s, ('e', 210, 104, 9, 7), w=w)
    put(s, ('l', [(153, 116), (160, 60), (260, 60), (267, 116)]), w=w + 3)


s = Pic(660, 260, 'A kettle with a level line from the spout to the lid, and upright lines from the ends of the handle')
kettle(s)
s.line(90, 106, 400, 106, ORANGE, 2, '6 4'), s.line(160, 40, 160, 240, BLUE, 2, '6 4'), s.line(260, 40, 260, 240, BLUE, 2, '6 4')
s.t(412, 102, 'level: the tip of the spout', ORANGE, 14, 'start'), s.t(412, 120, 'is as high as the lid', ORANGE, 14, 'start'), s.t(412, 200, 'upright: the handle is', BLUE, 14, 'start'), s.t(412, 218, 'narrower than the bottom', BLUE, 14, 'start')
save(s, 'dr-prop-line-up.svg')

s = Pic(640, 230, 'A roof edge compared with an upright pencil and a level pencil, and with the hands of a clock')
put(s, ('p', [(60, 110), (240, 110), (240, 205), (60, 205)]), w=3), put(s, ('p', [(40, 110), (150, 40), (260, 110)]), w=3)
a = math.atan2(70, 110)
put(s, ('p', [(150 + math.cos(a) * d + math.sin(a) * q, 40 + math.sin(a) * d - math.cos(a) * q) for d, q in ((-20, 6), (125, 6), (125, 15), (-20, 15))]), w=2, fill='#fde68a')
s.t(262, 60, 'lay the pencil on it', ORANGE, 14, 'start')
put(s, ('e', 500, 115, 74, 74), w=2.4)
for h in range(12):
    q = math.radians(30 * h)
    s.line(500 + 66 * math.sin(q), 115 - 66 * math.cos(q), 500 + 73 * math.sin(q), 115 - 73 * math.cos(q), GREY, 2)
s.line(500, 115, 500 + 60 * math.cos(a), 115 + 60 * math.sin(a), ORANGE, 5), s.circle(500, 115, 5, INK)
s.t(500, 215, 'about "4 o\'clock"', ORANGE, 15)
assert 115 < 90 + math.degrees(a) < 125
save(s, 'dr-prop-slant.svg')

s = Pic(660, 330, 'The stall measured in stools: the table is under 2, a sitting person about 3, a standing person nearly 4, and the rim of the umbrella about 4 and a half')
k, g = 1.15, 300
s.line(30, g, 640, g, GREY, 2)
for j in range(1, 6):
    y = g - STOOL * k * j
    s.line(70, y, 640, y, '#cbd2d9', 1.4, '5 5'), s.t(48, y + 5, str(j), ORANGE, 16), s.line(66, y + 2, 66, y + STOOL * k - 2, ORANGE if j % 2 else BLUE, 5)
umbrella(s, 350, g, k, SHADE_H, 130, 45), bench(s, 420, g, k), stool(s, 250, g, k), person(s, 250, g, k, True, 1), stool(s, 130, g, k), person(s, 575, g, k)
s.t(130, 322, 'stool', GREY, 13), s.t(262, 322, 'sitting', GREY, 13), s.t(420, 322, 'table', GREY, 13), s.t(575, 322, 'standing', GREY, 13)
save(s, 'dr-prop-heights.svg')

s = Pic(560, 260, 'The same cup at three sizes: 3 by 4 small squares, then 6 by 8, then 9 by 12')
for x, m in ((70, 1), (200, 2), (420, 3)):
    u, w_, h_ = 16, 3 * 16 * m, 4 * 16 * m
    s.rect(x - w_ / 2, 215 - h_, w_, h_, 'none', LIGHT, 1.4)
    ry = w_ * .13
    put(s, ('l', arc(x + w_ * .42, 215 - h_ * .52, w_ * .3, h_ * .25, -90, 90)[1]), w=3)
    put(s, ('p', [(x - w_ / 2, 215 - h_ + ry)] + arc(x, 215 - ry, w_ * .4, ry, 180, 0)[1] + [(x + w_ / 2, 215 - h_ + ry)]), w=3), put(s, ('e', x, 215 - h_ + ry, w_ / 2, ry), w=3), s.t(x, 245, f'{3 * m} by {4 * m}', GREY)
save(s, 'dr-prop-sizes.svg')

s = Pic(320, 270, 'Answer: an oblong three times as tall as wide, cut into three squares')
s.rect(125, 20, 72, 216, '#ffffff', INK, 3)
for j in (1, 2):
    s.line(125, 20 + 72 * j, 197, 20 + 72 * j, ORANGE, 1.8, '5 4')
s.t(161, 258, '1 wide, 3 tall', GREY)
save(s, 'dr-ans-three.svg')

s = Pic(420, 300, 'Answer: a door 200 tall, a person 170 tall and a stool 45 tall')
s.line(20, 270, 400, 270, GREY, 2), s.rect(60, 270 - 200 * 1.2, 80 * 1.2, 200 * 1.2, '#ffffff', INK, 3), s.circle(144, 270 - 95 * 1.2, 4, INK)
person(s, 230, 270, 1.2), stool(s, 335, 270, 1.2)
for h, x in ((200, 156), (170, 262), (45, 370)):
    s.line(x, 270 - 1.2 * h, x, 270, ORANGE, 2.4)
save(s, 'dr-ans-door.svg')

# ==== lesson 06: edges and gaps
GAP = '#fdba74'


FINGERS = list(zip((-150, -104, -52, 0, 52, 104, 150), (62, 92, 112, 122, 112, 92, 62)))


def leaf_edge():
    """The edge of a cassava leaf: seven fingers from one middle, listed in order from the stem round to the stem."""
    at_ = lambda a, d: (d * math.sin(math.radians(a)), -d * math.cos(math.radians(a)))  # noqa: E731
    mid = [-176] + [(a + b) / 2 for (a, _), (b, _) in zip(FINGERS, FINGERS[1:])] + [176]
    out = []
    for i, (a, n) in enumerate(FINGERS):
        tip = at_(a, n)
        for p0, side, back in ((at_(mid[i], 16), -1, False), (at_(mid[i + 1], 16), 1, True)):
            w_ = math.degrees(math.atan2(.3 * n, .62 * n))
            c = at_(a + side * w_, .62 * n)
            run = [tuple((1 - u) ** 2 * p0[k] + 2 * u * (1 - u) * c[k] + u * u * tip[k] for k in (0, 1)) for u in (v / 12 for v in range(13))]
            out += run[::-1] if back else run
    return out


LEAF = leaf_edge()
STEM = [(3, 14), (6, 92)]


def leaf(s, x, y, k=1.0, w=3, fill='#ffffff', veins=True, color=INK):
    put(s, ('l', STEM), x, y, k, color, w + 1), put(s, ('p', LEAF), x, y, k, color, w, fill)
    if veins:
        for a, n in FINGERS:
            put(s, ('l', [(0, 0), (n * .8 * math.sin(math.radians(a)), -n * .8 * math.cos(math.radians(a)))]), x, y, k, GREY, 1.2)


s = Pic(640, 290, 'Left, the sign for a leaf that everybody carries in the head. Right, a real cassava leaf with seven fingers')
put(s, ('p', [(160 + 48 * math.sin(math.pi * i / 20), 45 + 160 * i / 20) for i in range(21)] + [(160 - 48 * math.sin(math.pi * i / 20), 205 - 160 * i / 20) for i in range(1, 20)]), w=3), s.line(160, 45, 160, 240, INK, 2.4)
leaf(s, 460, 145), s.t(160, 275, 'what your brain says', RED, 15), s.t(460, 275, 'what is in your hand', GREEN, 15)
save(s, 'dr-edge-know.svg')

s = Pic(520, 270, 'An ant walks round the edge of the leaf. The part behind it is orange')
leaf(s, 260, 135, 1.05, 2, veins=False, color=LIGHT)
walk = LEAF[:96]
put(s, ('l', STEM[::-1] + walk), 260, 135, 1.05, ORANGE, 4)
ax, ay = 260 + walk[-1][0] * 1.05, 135 + walk[-1][1] * 1.05
s.circle(ax, ay, 6, INK), s.t(ax + 14, ay + 5, 'the ant, and your pencil', INK, 14, 'start')
save(s, 'dr-edge-walk.svg')

s = Pic(640, 290, 'The leaf drawn while looking, and the leaf drawn without looking at the paper: bent, and its ends do not meet')
leaf(s, 160, 140, veins=False)
blind = [(x * (1 + .22 * math.sin(i / 23)) + 34 * (i / len(LEAF)) ** 1.5 + 5 * math.sin(i / 7), y * (1 + .2 * math.cos(i / 19)) - 26 * i / len(LEAF) + 5 * math.cos(i / 9)) for i, (x, y) in enumerate(LEAF)]
put(s, ('l', [(-6, 95), (-2, 40)] + blind), 455, 145, w=3)
s.t(160, 275, 'the leaf', GREY, 15), s.t(460, 275, 'drawn blind: perfect!', GREEN, 15)
save(s, 'dr-edge-blind.svg')

s = Pic(560, 270, 'A mug in front of a bottle. The edges of the bottle stop where the mug begins, at two marked places')
bottle(s, 300, 30, 31)
MUG = ('p', [(170, 120)] + arc(225, 232, 48, 10, 180, 0)[1] + [(280, 120)])
put(s, ('l', arc(174, 172, 30, 30, 90, 270)[1]), w=3), put(s, ('l', arc(176, 172, 18, 19, 90, 270)[1]), w=3), put(s, MUG, w=3), put(s, ('e', 225, 120, 55, 11), w=3)
yy = 120 - 11 * math.sqrt(1 - ((269 - 225) / 55) ** 2)
s.add(f'<circle cx="269" cy="{yy:.1f}" r="13" fill="none" stroke="{ORANGE}" stroke-width="3"/>'), s.add(f'<circle cx="272" cy="216" r="13" fill="none" stroke="{ORANGE}" stroke-width="3"/>')
s.t(350, 120, 'the bottle stops here,', ORANGE, 14, 'start'), s.t(350, 140, 'and goes on behind the mug', ORANGE, 14, 'start')
save(s, 'dr-edge-stops.svg')


def chair(s, x, y, w=2.6, color=INK, k=1.0, yaw=32, pitch=16):
    """A plain chair, 45 to the seat and 95 to the top of its back. The parts go from far to near."""
    b = lambda a, c, z, dx, dy, dz: solid(s, [[tuple(k * v for v in q) for q in f] for f in box_faces(dx, dy, dz, (a, c, z))], x, y, yaw, pitch, w, color=color)  # noqa: E731
    for a, c in ((20, 20), (-20, 20), (20, -20), (-20, -20)):
        b(a, c, 0, 5, 5, 42)
    b(0, 0, 42, 46, 46, 5)
    b(20, 20, 47, 5, 5, 50)
    for z in (60, 82):
        b(0, 20, z, 36, 3, 10)
    b(-20, 20, 47, 5, 5, 50)


def mug_gap(s, x, y, k=1.0, w=3, color=INK, gap=GAP):
    """A mug whose handle leaves a coloured gap."""
    put(s, ('p', arc(52, 0, 34, 36, -90, 90)[1] + [(40, 36), (40, -36)]), x, y, k, color, w), put(s, ('p', arc(52, 0, 21, 23, -90, 90)[1] + [(40, 23), (40, -23)]), x, y, k, color, w, gap)
    put(s, ('p', [(-55, -62)] + arc(0, 58, 48, 11, 180, 0)[1] + [(55, -62)]), x, y, k, color, w), put(s, ('e', 0, -62, 55, 12), x, y, k, color, w)


s = Pic(640, 285, 'The gap in the handle of a mug, and the gaps between the parts of a chair, coloured orange')
mug_gap(s, 140, 130)
s.rect(365, 18, 190, 230, GAP, 'none', 0), chair(s, 458, 205, k=1.7)
s.t(140, 272, 'one gap', ORANGE, 15), s.t(460, 272, 'many gaps', ORANGE, 15)
save(s, 'dr-gap-find.svg')

s = Pic(660, 270, 'A chair from its gaps: a frame, then only the gaps in orange, and then the edges between them')
for i, lab in enumerate(('1. a frame', '2. only the gaps', '3. edges at the end')):
    x = 20 + 215 * i
    s.rect(x, 20, 190, 210, GAP if i else '#ffffff', GREY, 1.6)
    if i:
        chair(s, x + 95, 195, 2.4, 'none' if i == 1 else INK, 1.6)
    s.t(x + 95, 256, lab, GREY, 14)
save(s, 'dr-gap-chair.svg')

FACE = [(0, 0), (8, 16), (4, 40), (6, 58), (34, 80), (30, 88), (16, 94), (24, 106), (18, 113), (24, 122), (16, 136), (22, 152), (4, 166), (-14, 176), (-16, 200)]      # forehead, nose, lips, chin and neck, looking right


def smooth(ps, n=8):
    """A smooth line through the points (Catmull-Rom)."""
    q, out = [ps[0]] + ps + [ps[-1]], []
    for a, b, c, d in zip(q, q[1:], q[2:], q[3:]):
        for i in range(n):
            u = i / n
            out.append(tuple(.5 * (2 * b[j] + (c[j] - a[j]) * u + (2 * a[j] - 5 * b[j] + 4 * c[j] - d[j]) * u * u + (3 * b[j] - a[j] - 3 * c[j] + d[j]) * u ** 3) for j in (0, 1)))
    return out + [ps[-1]]


s = Pic(400, 260, 'Two faces that look at each other, or a white vase between them')
s.rect(40, 25, 320, 200, '#ffffff', INK, 2)
lf = [(148 + x, 25 + y) for x, y in smooth(FACE)]
put(s, ('p', [(40, 25)] + lf + [(40, 225)]), w=2, fill='#334155'), put(s, ('p', [(360, 25)] + [(400 - x, y) for x, y in lf] + [(360, 225)]), w=2, fill='#334155')
save(s, 'dr-gap-faces.svg')

s = Pic(640, 260, 'A bottle, a mug and a pot in a frame. All the space around and between them is orange')
s.rect(30, 20, 580, 200, GAP, INK, 2)
bottle(s, 130, 52, 28), mug_gap(s, 275, 170, .72)
for sh in [('p', q[1]) for q in EARS] + [('p', POT[1][1]), ('e', PX + 1.5 * PU, PY + 10, 1.5 * PU, 10)]:
    put(s, sh, 400, 92, 1.0, w=3)
save(s, 'dr-gap-between.svg')

s = Pic(320, 250, 'A line picture standing on its head')
for st in (HEN[0], HEN[1], HEN[2], HEN[3]):
    for sh in st:
        if sh[0] == 'e':
            q = ('e', 180 - sh[1], 160 - sh[2], *sh[3:])
        else:
            q = (sh[0], [(180 - x_, 160 - y_) for x_, y_ in sh[1]])
        put(s, q, 25, 20, 1.4, w=3)
save(s, 'dr-edge-upside.svg')

s = Pic(560, 270, 'Answer: a ladder, first as orange gaps and then with its edges')
for i in (0, 1):
    x = 110 + 260 * i
    ink, w = (INK, 2.6) if i else ('none', 0)
    s.rect(x - 35, 15, 150, 210, GAP, GREY, 1.6)
    for y in (45, 85, 125, 165):
        s.rect(x + 11, y, 58, 10, '#ffffff', ink, w)
    s.rect(x, 25, 11, 190, '#ffffff', ink, w), s.rect(x + 69, 25, 11, 190, '#ffffff', ink, w)
    s.t(x + 40, 254, 'the gaps' if i == 0 else 'the ladder', GREY, 15)
save(s, 'dr-ans-ladder.svg')

s = Pic(460, 240, 'Answer: two balls, one in front of the other')
put(s, ('e', 265, 115, 78, 78), w=3), put(s, ('e', 175, 150, 58, 58), w=3)
save(s, 'dr-ans-overlap.svg')

# ==== lesson 07: perspective. x to the right, y away from us, z up, in cm. The eye looks straight along y
class View:
    def __init__(self, cx, hy, f, eye=160):
        self.cx, self.hy, self.f, self.eye = cx, hy, f, eye

    def pt(self, x, y, z=0):
        assert y > 1, 'behind the eye'
        return self.cx + self.f * x / y, self.hy - self.f * (z - self.eye) / y

    def k(self, y):
        """How many picture units one centimetre gets at the distance y."""
        return self.f / y

    def at_y(self, y):
        """The distance at which the ground reaches this height of the picture."""
        return self.f * self.eye / (y - self.hy)

    def poly(self, *ps):
        return ('p', [self.pt(*p) for p in ps])

    def line(self, *ps):
        return ('l', [self.pt(*p) for p in ps])

    def flat(self, faces, front=True):
        """The faces of a solid that we can see, in the picture."""
        out = [('p', [self.pt(*q) for q in f]) for f in faces]
        return [p for p in out if abs(area2(p[1])) > .5 and (area2(p[1]) > 0) == front]

    @property
    def vp(self):
        return self.cx, self.hy


def meet(a, b, c, d):
    """Where the line through a and b meets the line through c and d."""
    x1, y1, x2, y2, x3, y3, x4, y4 = *a, *b, *c, *d
    q = (x1 - x2) * (y3 - y4) - (y1 - y2) * (x3 - x4)
    u, v = x1 * y2 - y1 * x2, x3 * y4 - y3 * x4
    return (u * (x3 - x4) - (x1 - x2) * v) / q, (u * (y3 - y4) - (y1 - y2) * v) / q


def same(a, b, e=.01):
    assert math.dist(a, b) < e, (a, b)


v = View(0, 0, 100)
same(meet(v.pt(-100, 200), v.pt(-100, 900), v.pt(100, 200), v.pt(100, 900)), v.vp)                   # the two edges of a road meet at the point
assert [len(v.flat(box_faces(80, 80, 80, (x, 400, z)))) for x, z in ((0, 0), (200, 0), (0, 120), (200, 120), (200, 300))] == [2, 3, 1, 2, 3]


def dot(s, v, r=5, c=RED):
    s.circle(v.cx, v.hy, r, c)


def draw(s, shapes, x=0, y=0, **kw):
    for sh in shapes:
        put(s, sh, x, y, **kw)


def road(v, bottom, half=100, dashes=True, n=7):
    """A straight road from the bottom of the picture to the vanishing point."""
    y0 = v.at_y(bottom)
    edges = [('l', [v.pt(-half, y0), v.vp]), ('l', [v.pt(half, y0), v.vp])]
    mid = [v.poly((-5, y0 * 1.12 + 200 * k), (5, y0 * 1.12 + 200 * k), (5, y0 * 1.12 + 200 * k + 90), (-5, y0 * 1.12 + 200 * k + 90)) for k in range(n)]
    return edges, mid if dashes else []


s = Pic(640, 270, 'A road from above has equally wide edges. The same road, seen by somebody who stands on it, closes to a point')
s.rect(90, 20, 100, 210, '#e2e8f0', INK, 0), s.line(90, 20, 90, 230, INK, 3), s.line(190, 20, 190, 230, INK, 3)
for k in range(6):
    s.rect(137, 25 + 35 * k, 6, 20, '#ffffff', GREY, 1)
v = View(450, 70, 260)
e, m = road(v, 230, 100)
put(s, ('p', [e[0][1][0], v.vp, e[1][1][0]]), w=0, fill='#e2e8f0'), draw(s, e, w=3), draw(s, m, color=GREY, w=1)
s.line(290, 70, 620, 70, GREY, 2), dot(s, v)
s.t(140, 256, 'what you know', GREY, 15), s.t(450, 256, 'what you see', ORANGE, 15)
save(s, 'dr-pp-road.svg')

EYES = 158                                                    # the eyes of a person of 170
s = Pic(660, 260, 'The same road and the same two people, seen while sitting, while standing and from the top of a lorry')
for i, (eye, hy, lab) in enumerate(((75, 125, 'you sit'), (EYES, 85, 'you stand'), (300, 40, 'you are on a lorry'))):
    x0 = 15 + 215 * i
    v = View(x0 + 100, hy, 250, eye)
    s.rect(x0, 15, 200, 205, '#ffffff', LIGHT, 1.4)
    e, m = road(v, 219, 60 if i else 60)
    draw(s, e, w=2.2), s.line(x0, hy, x0 + 200, hy, ORANGE, 3)
    for px, py in ((85, 950), (-120, 480)):
        person(s, *v.pt(px, py), v.k(py))
    s.t(x0 + 100, 246, lab, INK, 14)
v = View(0, 0, 250, EYES)
for py in (300, 480, 950):
    assert abs(v.pt(0, py, EYES)[1]) < 1e-9                   # at every distance, the eyes of somebody as tall as you are on the eye level
s.t(60, 34, 'eye level', ORANGE, 13)
save(s, 'dr-pp-eye.svg')

s = Pic(640, 300, 'A box: its level lines stay level, its upright lines stay upright, and the lines that go away run to the vanishing point')
v = View(90, 60, 420)
b = [(x, y, z) for z in (0, 90) for y in (420, 620) for x in (210, 370)]
P = [v.pt(*q) for q in b]
s.line(20, 60, 620, 60, GREY, 2), dot(s, v, 6)
for i in (0, 4, 5):
    s.line(*P[i + 2], *v.vp, ORANGE, 1.4, '6 5')
draw(s, v.flat(box_faces(160, 200, 90, (290, 520, 0))), w=1)
for a_, b_, c in ((0, 1, BLUE), (4, 5, BLUE), (6, 7, BLUE), (0, 4, GREEN), (1, 5, GREEN), (5, 7, ORANGE), (4, 6, ORANGE), (0, 2, ORANGE), (2, 6, GREEN)):
    s.line(*P[a_], *P[b_], c, 5)
s.t(90, 40, 'vanishing point', RED, 14), s.t(540, 48, 'eye level', GREY, 14)
s.t(120, 250, 'level stays level', BLUE, 15), s.t(120, 272, 'upright stays upright', GREEN, 15), s.t(120, 228, 'away: to the point', ORANGE, 15)
save(s, 'dr-pp-lines.svg')

v = View(88, 62, 100)
e, m = road(v, 165, 110)
bush = lambda x, y, r: ('e', *v.pt(x, y, r * .8), r * v.k(y), r * .8 * v.k(y))  # noqa: E731
hills = [('l', [(0, 62), (22, 44), (44, 54), (70, 36), (100, 56), (128, 42), (150, 52), (176, 62)])]
strip('dr-pp-road-steps.svg', 'A road in steps: eye level, vanishing point, two edges, the middle line, then hills and bushes',
      [[('l', [(0, 62), (176, 62)])], [('e', 88, 62, 3, 3)], e, m, hills + [bush(x, y, 45) for x, y in ((190, 900), (-190, 700), (190, 480), (-190, 330))]], 200, 170,
      labels=['1. eye level', '2. the point', '3. two edges', '4. the middle', '5. the sides', 'finished'], final=[('l', [(0, 62), (176, 62)])] + hills + e + m + [bush(x, y, 45) for x, y in ((190, 900), (-190, 700), (190, 480), (-190, 330))])

v = View(60, 98, 90)
e, _ = road(v, 165, 70, False)
YS, PX_, PH = [230 + 170 * k for k in range(5)], 250, 400
poles = [v.line((PX_, y, 0), (PX_, y, PH)) for y in YS]
arms = [v.line((PX_ - 45, y, PH - 45), (PX_ + 45, y, PH - 45)) for y in YS]
guides = [('l', [v.pt(PX_, YS[0], z), v.vp]) for z in (0, PH)]
strip('dr-pp-poles.svg', 'A row of poles in steps: the first pole, two guide lines to the vanishing point, and the other poles between them',
      [[('l', [(0, 98), (176, 98)]), ('e', 60, 98, 3, 3)] + e, poles[:1], guides, poles[1:], arms], 200, 175,
      labels=['1. road and point', '2. the first pole', '3. guide lines', '4. the others', '5. cross arms', 'finished'], final=[('l', [(0, 98), (176, 98)])] + e + poles + arms)

s = Pic(640, 330, 'How to find the next pole: a line from the top of pole 1 through the middle of pole 2 meets the ground line at pole 3')
v = View(60, 150, 600)
Q = [(v.pt(700, y, 0), v.pt(700, y, 300)) for y in (800, 1200, 1600, 2000)]
s.line(20, 150, 620, 150, GREY, 1.6), dot(s, v)
for z in (0, 1):
    s.line(*Q[0][z], *v.vp, LIGHT, 1.8)
mid = lambda q: ((q[0][0] + q[1][0]) / 2, (q[0][1] + q[1][1]) / 2)  # noqa: E731
for i in (0, 1):
    same(meet(Q[i][1], mid(Q[i + 1]), Q[0][0], v.vp), Q[i + 2][0])                                  # the trick gives equal steps
s.line(*Q[0][1], *Q[2][0], ORANGE, 3)
s.circle(*mid(Q[1]), 6, ORANGE)
for i, q in enumerate(Q):
    s.line(*q[0], *q[1], INK if i < 2 else ORANGE if i == 2 else LIGHT, 6 if i < 3 else 4), s.t(q[0][0], q[0][1] + 24, str(i + 1), INK if i < 2 else ORANGE if i == 2 else GREY, 17)
s.t(mid(Q[1])[0] + 14, mid(Q[1])[1] + 24, 'the middle', ORANGE, 14, 'start')
save(s, 'dr-pp-middle.svg')

v = View(28, 26, 150)
bx = [(80, 200), (185, 330)]                                  # left and right side, front and back
f0 = v.poly((80, 200, 0), (185, 200, 0), (185, 200, 90), (80, 200, 90))
c3 = [v.pt(80, 200, 90), v.pt(185, 200, 90), v.pt(185, 200, 0)]
b3 = [v.pt(80, 330, 90), v.pt(185, 330, 90), v.pt(185, 330, 0)]
strip('dr-pp-box-steps.svg', 'A box in steps: eye level and point, the front, lines to the point, and two edges for the back',
      [[('l', [(0, 26), (176, 26)]), ('e', 28, 26, 3, 3)], [f0], [('l', [c, v.vp]) for c in c3], [('l', b3[:2])], [('l', b3[1:])]], 200, 160,
      labels=['1. level and point', '2. the front', '3. to the point', '4. the back edge', '5. straight down', 'rub out the rest'], final=[f0] + [('l', [a, b]) for a, b in zip(c3, b3)] + [('l', b3)])

s = Pic(640, 420, 'Nine boxes round one vanishing point: above it you see their undersides, below it their tops, and the one in the middle shows only its front')
v = View(320, 200, 300, 0)
s.line(20, 200, 620, 200, GREY, 1.6)
n9 = []
for z in (135, 0, -135):
    for x in (-210, 0, 210):
        f = v.flat(box_faces(96, 140, 90, (x, 370, z - 45)))
        n9.append(len(f))
        if x or z:
            for q in [(x + a * 48, 300, z + c * 45) for a in (-1, 1) for c in (-1, 1)]:
                s.line(*v.pt(*q), *v.vp, '#fdba74', 1.1)
        draw(s, f, w=2.8)
assert n9 == [3, 2, 3, 2, 1, 2, 3, 2, 3]
dot(s, v), s.t(3, 192, 'eye level', GREY, 12, 'start')
save(s, 'dr-pp-nine.svg')

v = View(88, 80, 127, 150)
wall = lambda y: v.poly((-160, y, 0), (160, y, 0), (160, y, 270), (-160, y, 270))  # noqa: E731
corners = [v.line((x, 600, z), (x, 240, z)) for x in (-160, 160) for z in (0, 270)]
floor_ = [v.line((x, 600, 0), (x, 240, 0)) for x in (-96, -32, 32, 96)]
door = [v.poly((160, 330, 0), (160, 450, 0), (160, 450, 205), (160, 330, 205)), v.poly((-50, 600, 110), (50, 600, 110), (50, 600, 215), (-50, 600, 215)), v.line((0, 600, 110), (0, 600, 215))]
tab = v.flat(box_faces(100, 130, 70, (-80, 440, 0)))
strip('dr-pp-room.svg', 'A room in steps: the back wall, four lines from its corners, the floor boards, a door and a window, and a big box',
      [[wall(600), ('e', 88, 80, 2.5, 2.5)], corners, floor_, door, tab], 200, 165, labels=['1. the back wall', '2. four corners', '3. floor boards', '4. door, window', '5. a big box', 'finished'], final=[wall(600)] + corners + floor_ + door + tab)


def street(s, v, w=2.4):
    """A road with a fence and poles on the left and two kiosks on the right."""
    e, m = road(v, 338, 170, n=9)
    draw(s, e, w=w), draw(s, m, color=GREY, w=1)
    draw(s, v.flat(box_faces(12, 1700, 150, (-330, 1450, 0))), w=w)
    for y in (2000, 1550, 1100, 650):
        s.line(*v.pt(-240, y, 0), *v.pt(-240, y, 330), INK, max(1.6, 7 * v.k(y))), s.line(*v.pt(-275, y, 300), *v.pt(-205, y, 300), INK, max(1.2, 4 * v.k(y)))
    for y in (1500, 800):
        draw(s, v.flat(box_faces(200, 260, 220, (400, y, 0))), w=w)
        draw(s, [v.poly((300, y - 90, 95), (300, y + 80, 95), (300, y + 80, 180), (300, y - 90, 180))], w=w, fill='#e2e8f0')


s = Pic(660, 360, 'A street with a fence, poles and two kiosks, and orange lines that follow its edges to one point')
v = View(300, 150, 420, EYES)
s.line(10, 150, 650, 150, GREY, 1.6)
street(s, v)
for q in ((-324, 640, 150), (-240, 650, 330), (300, 670, 220), (300, 670, 0), (170, v.at_y(338), 0)):
    s.line(*v.pt(*q), *v.vp, ORANGE, 2.4, '8 5')
dot(s, v, 7), s.t(300, 40, 'five edges, one point', ORANGE, 15)
save(s, 'dr-pp-find.svg')

s = Pic(640, 270, 'Three boxes and the eye level. Box A shows its top, box B shows its underside, and box C shows only its front')
v = View(320, 130, 300, 0)
s.line(20, 130, 620, 130, ORANGE, 2.4), s.t(34, 120, 'eye level', ORANGE, 13, 'start')
for x, z, lab in ((-190, -80, 'A'), (190, 80, 'B'), (0, 0, 'C')):
    draw(s, v.flat(box_faces(90, 150, 70, (x, 375, z - 35))), w=3)
    s.t(320 + x, 130 - z + 8, lab, BLUE, 22)
save(s, 'dr-pp-q.svg')

s = Pic(420, 280, 'Answer: a box that hangs above the eye level, left of the vanishing point')
v = View(300, 210, 300, 0)
s.line(20, 210, 400, 210, GREY, 1.6)
for q in ((-120, 300, 50), (-120, 300, 140), (-230, 300, 50)):
    s.line(*v.pt(*q), *v.vp, ORANGE, 1.4, '6 5')
f = v.flat(box_faces(110, 140, 90, (-175, 370, 50)))
assert len(f) == 3
draw(s, f, w=3), dot(s, v)
save(s, 'dr-ans-pp-box.svg')

s = Pic(420, 270, 'Answer: a railway track with six sleepers that come closer together')
v = View(210, 40, 230)
s.line(20, 40, 400, 40, GREY, 1.6)
SL = [195 + 75 * k for k in range(6)]
draw(s, [v.poly((-115, y, 0), (115, y, 0), (115, y + 22, 0), (-115, y + 22, 0)) for y in SL], w=2, fill='#e2e8f0')
gaps_ = [v.pt(0, a)[1] - v.pt(0, b)[1] for a, b in zip(SL, SL[1:])]
assert gaps_ == sorted(gaps_, reverse=True)
for x in (-75, 75):
    s.line(*v.pt(x, v.at_y(245)), *v.vp, INK, 4)
dot(s, v)
save(s, 'dr-ans-pp-rails.svg')

# ==== lesson 08: two vanishing points. A thing is turned on the floor, and the eye still looks straight along y
def turned(faces, a, x=0, y=0, z=0):
    """A solid turned by a degrees round its own middle, and then put at (x, y, z)."""
    c, q = math.cos(math.radians(a)), math.sin(math.radians(a))
    return [[(x + u * c - w_ * q, y + u * q + w_ * c, z + h) for u, w_, h in f] for f in faces]


def two(v, a):
    """The left and the right vanishing point of a thing turned by a degrees."""
    q = math.tan(math.radians(a))
    return (v.cx - v.f * q, v.hy), (v.cx + v.f / q, v.hy)


class Corner:
    """A box seen corner first: n is the nearest upright edge, l and r the ends of its two sides, b the back one. Capital letters are the top."""

    def __init__(self, v, w, d, h, a, x, y, z=0):
        g = lambda u, t_, h_: v.pt(*turned([[(u * w / 2, t_ * d / 2, h_)]], a, x, y, z)[0][0])  # noqa: E731
        self.n, self.r, self.b, self.l = g(-1, -1, 0), g(1, -1, 0), g(1, 1, 0), g(-1, 1, 0)
        self.N, self.R, self.B, self.L = g(-1, -1, h), g(1, -1, h), g(1, 1, h), g(-1, 1, h)
        self.vl, self.vr = two(v, a)
        same(meet(self.n, self.r, self.N, self.R), self.vr, .05), same(meet(self.n, self.l, self.N, self.L), self.vl, .05)
        same(meet(self.L, self.B, self.N, self.R), self.vr, .05), same(meet(self.R, self.B, self.N, self.L), self.vl, .05)
        assert self.l[0] < self.n[0] < self.r[0]


def dots(s, *ps):
    for p in ps:
        s.circle(*p, 6, RED)


def furniture(v, top, legs, a, x, y):
    """A table or a stool: legs from far to near, and then the top. Boxes are given as (w, d, h, (x, y, z))."""
    out = []
    solids = [turned(box_faces(*q), a, x, y) for q in legs]
    for fs in sorted(solids, key=lambda fs: -sum(q[1] for f in fs for q in f)):
        out += v.flat(fs)
    return out + v.flat(turned(box_faces(*top), a, x, y))


def table_of(w, d, h, t_=5, g=6):
    return (w, d, t_, (0, 0, h - t_)), [(g, g, h - t_, (i * (w / 2 - g), j * (d / 2 - g), 0)) for i in (-1, 1) for j in (-1, 1)]


TABLE_, STOOL_, BENCH_ = table_of(120, 70, TABLE_H), table_of(34, 34, STOOL, 4, 4), table_of(150, 34, STOOL, 5, 6)

s = Pic(660, 260, 'Left, a box that shows its flat front, with one vanishing point. Right, the same box turned, with two vanishing points')
v = View(60, 50, 190)
s.line(15, 50, 235, 50, GREY, 1.6)
for q in ((80, 260, 100), (200, 260, 100), (80, 260, 0)):
    s.line(*v.pt(*q), *v.vp, ORANGE, 1.3, '6 5')
draw(s, v.flat(box_faces(120, 120, 100, (140, 320, 0))), w=3), dots(s, v.vp)
v = View(432, 50, 185)
b = Corner(v, 120, 120, 100, 42, 0, 300)
s.line(260, 50, 650, 50, GREY, 1.6)
for p, q in ((b.L, b.vl), (b.l, b.vl), (b.R, b.vr), (b.r, b.vr)):
    s.line(*p, *q, ORANGE, 1.3, '6 5')
draw(s, v.flat(turned(box_faces(120, 120, 100), 42, 0, 300)), w=3), dots(s, b.vl, b.vr)
s.t(125, 246, 'one point', GREY, 15), s.t(432, 246, 'turned: two points', ORANGE, 15)
save(s, 'dr-p2-turn.svg')

V2 = View(275, 50, 285)
s = Pic(660, 300, 'A box seen corner first. The green edges are upright, the blue ones run to the left vanishing point, and the orange ones to the right one')
b = Corner(V2, 170, 150, 115, 40, 0, 400)
s.line(15, 50, 645, 50, GREY, 1.8), s.t(330, 38, 'eye level', GREY, 14)
for p in (b.L, b.l):
    s.line(*p, *b.vl, BLUE, 1.4, '6 5')
for p in (b.R, b.r):
    s.line(*p, *b.vr, ORANGE, 1.4, '6 5')
for p, q, c in ((b.R, b.B, BLUE), (b.L, b.B, ORANGE), (b.n, b.l, BLUE), (b.N, b.L, BLUE), (b.n, b.r, ORANGE), (b.N, b.R, ORANGE), (b.n, b.N, GREEN), (b.l, b.L, GREEN), (b.r, b.R, GREEN)):
    s.line(*p, *q, c, 5)
dots(s, b.vl, b.vr)
s.t(20, 32, 'left point', RED, 14, 'start'), s.t(645, 32, 'right point', RED, 14, 'end')
save(s, 'dr-p2-rules.svg')

v = View(92, 22, 95)
b = Corner(v, 105, 105, 90, 43, 0, 215)
lev = [('l', [(0, 22), (198, 22)]), ('e', *b.vl, 3, 3), ('e', *b.vr, 3, 3)]
fin = [('l', [b.N, b.n]), ('l', [b.L, b.l, b.n, b.r, b.R]), ('l', [b.L, b.N, b.R, b.B, b.L])]
strip('dr-p2-steps.svg', 'A box from its corner in steps: eye level with two points, the nearest edge, lines to both points, two uprights, the top closed, and the finished box',
      [lev, [('l', [b.N, b.n])], [('l', [b.vl, b.N, b.vr]), ('l', [b.vl, b.n, b.vr])], [('l', [b.L, b.l]), ('l', [b.R, b.r])], [('l', [b.L, b.vr]), ('l', [b.R, b.vl])]], 212, 140,
      labels=['1. two points', '2. nearest edge', '3. to both points', '4. two uprights', '5. close the top', 'rub out the rest'], final=fin)

s = Pic(640, 420, 'Three boxes seen corner first: above the eye level, on it and below it. All use the same two points')
v = View(290, 205, 280, 0)
s.line(15, 205, 625, 205, GREY, 1.6)
n3 = []
for z in (-150, 0, 150):
    b = Corner(v, 110, 110, 90, 42, 0, 370, z - 45)
    for p in (b.L, b.l):
        s.line(*p, *b.vl, '#fdba74', 1.2)
    for p in (b.R, b.r):
        s.line(*p, *b.vr, '#fdba74', 1.2)
    f = v.flat(turned(box_faces(110, 110, 90), 42, 0, 370, z - 45))
    n3.append(len(f)), draw(s, f, w=3)
assert n3 == [3, 2, 3]
dots(s, b.vl, b.vr), s.t(470, 60, 'above: the underside', GREY, 14, 'start'), s.t(470, 380, 'below: the top', GREY, 14, 'start'), s.t(598, 186, 'eye level', GREY, 13)
save(s, 'dr-p2-heights.svg')

s = Pic(660, 300, 'The same box twice. With the points close together its nearest corner is sharp and it looks bent. With the points far apart it looks right')
for cx, f, y, a, lab, c in ((165, 118, 145, 44, 'points too close', RED), (490, 640, 640, 40, 'points far apart', GREEN)):
    v = View(cx, 48, f, 118 if f == 118 else 130)
    b = Corner(v, 100, 100, 80, a, 0, y)
    ang = [math.degrees(math.atan2(q[1] - b.n[1], q[0] - b.n[0])) for q in (b.l, b.r)]
    ang = abs(ang[0] - ang[1]) % 360
    ang = min(ang, 360 - ang)
    print('angle at the nearest corner', lab, round(ang))
    assert (ang < 90) == (f == 118)
    draw(s, v.flat(turned(box_faces(100, 100, 80), a, 0, y)), w=3)
    if f == 118:
        s.line(15, 48, 315, 48, GREY, 1.6), dots(s, b.vl, b.vr)
    else:
        s.line(345, 48, 645, 48, GREY, 1.6), s.arr(380, 66, 180, 34, None, RED), s.arr(610, 66, 0, 34, None, RED), s.t(495, 71, 'the points are off the page', RED, 13)
    s.t(cx, 288, lab, c, 15)
save(s, 'dr-p2-close.svg')

s = Pic(660, 330, 'A sheet of paper on a table. The eye level goes on over the edge of the paper, and the two vanishing points are pencil dots on strips of tape on the table')
s.rect(5, 5, 650, 290, '#fef3c7', '#d6b77a', 2)
s.rect(150, 25, 270, 255, '#ffffff', INK, 1.6)
v = View(275, 70, 285)
b = Corner(v, 150, 130, 105, 40, 0, 400)
for p in (b.vl, b.vr):
    s.rect(p[0] - 22, p[1] - 11, 44, 22, '#e2e8f0', GREY, 1)
s.line(*b.vl, *b.vr, GREY, 1.6)
for p, q in ((b.L, b.vl), (b.l, b.vl), (b.R, b.vr), (b.r, b.vr)):
    s.line(*p, *q, ORANGE, 1.6, '6 5')
draw(s, v.flat(turned(box_faces(150, 130, 105), 40, 0, 400)), w=3), dots(s, b.vl, b.vr)
s.t(285, 48, 'your paper', GREY, 14), s.t(36, 105, 'tape', INK, 14), s.t(600, 105, 'tape', INK, 14), s.t(330, 318, 'a long ruler reaches from the tape to the box', GREY, 14)
save(s, 'dr-p2-tape.svg')

# a house: 9 m long, 6 m wide, walls 2.7 m, ridge 4.2 m. Its gable end is on the left
v = View(100, 88, 170, EYES)
HA, HY = 40, 1150
g = lambda u, w_, z: v.pt(*turned([[(u, w_, z)]], HA, 0, HY)[0][0])  # noqa: E731
b = Corner(v, 900, 600, 270, HA, 0, HY)
m = meet(b.n, b.L, b.N, b.l)
AP2, AB = g(-450, 0, 420), g(450, 0, 420)
same(meet(AP2, AB, b.N, b.R), b.vr, .05), same(meet(AP2, m, (0, 0), (100, 0)), (AP2[0], 0), .05)      # the ridge runs to the right point, and the crossing lies right below the tip
box_ = [('l', [b.N, b.n]), ('l', [b.N, b.L, b.l, b.n, b.r, b.R, b.N])]
roof = [('l', [b.L, AP2, b.N]), ('l', [AP2, AB, b.R])]
det = [('p', [g(-150, -300, 0), g(0, -300, 0), g(0, -300, 210), g(-150, -300, 210)]), ('p', [g(150, -300, 90), g(330, -300, 90), g(330, -300, 200), g(150, -300, 200)]), ('p', [g(-450, 90, 100), g(-450, -90, 100), g(-450, -90, 200), g(-450, 90, 200)])]
strip('dr-p2-house.svg', 'A house from its corner in steps: a box, a cross on the end wall, an upright through the crossing, the roof, and a door and windows',
      [box_ + [('l', [(0, 88), (198, 88)])], [('l', [b.n, b.L]), ('l', [b.N, b.l])], [('l', [m, AP2])], roof, det], 212, 150,
      labels=['1. a box', '2. a cross', '3. up from the cross', '4. the roof', '5. door, windows', 'finished'], final=box_ + roof + det)

v = View(92, -45, 230, EYES)
top_, legs_ = TABLE_
TA, TY = 38, 235
cage = v.flat(turned(box_faces(120, 70, TABLE_H), TA, 0, TY)) + [('l', q[1] + q[1][:1]) for q in v.flat(turned(box_faces(120, 70, TABLE_H), TA, 0, TY), False)]
slab = v.flat(turned(box_faces(*top_), TA, 0, TY))
feet = [('p', [v.pt(*q) for q in turned(box_faces(*q0), TA, 0, TY)[5]]) for q0 in legs_]
lg = [f for f in furniture(v, top_, legs_, TA, 0, TY)[:-len(slab)]]
s = Pic(660, 215, 'A table in steps: a glass box, a flat box at the top and four small feet at the bottom, and the finished table')
for i, lab in enumerate(('1. a glass box', '2. the top, four feet', '3. join them')):
    x = 15 + 218 * i
    if i < 2:
        for q in cage:
            put(s, ('l', q[1] + q[1][:1]), x, 0, color=ORANGE if i == 0 else LIGHT, w=2.4 if i == 0 else 1.5)
    if i == 1:
        draw(s, feet, x, 0, color=ORANGE, w=2.4), draw(s, slab, x, 0, color=ORANGE, w=2.6)
    if i == 2:
        draw(s, lg, x, 0, w=2.2), draw(s, slab, x, 0, w=3)
    s.t(x + 95, 204, lab, INK if i == 2 else GREY, 14)
save(s, 'dr-p2-table.svg')

s = Pic(660, 330, 'Three equal stools and two equal tables at different distances. Each stool reaches a bit more than a quarter of the way from the floor to the eye level, and each table almost half')
v = View(330, 50, 420, EYES)
s.line(15, 50, 645, 50, ORANGE, 2.4), s.t(30, 40, 'eye level', ORANGE, 14, 'start')
for kind, a, x, y in ((TABLE_, 28, 120, 900), (STOOL_, 50, -430, 850), (TABLE_, 40, 175, 440), (STOOL_, 20, -125, 560), (STOOL_, 35, -160, 330)):
    draw(s, furniture(v, *kind, a, x, y), w=2.4)
    h = TABLE_H if kind is TABLE_ else STOOL
    side = x + (95 if kind is TABLE_ else 42)
    p0, p1, ph = v.pt(side, y), v.pt(side, y, EYES), v.pt(side, y, h)
    assert abs(p1[1] - 50) < 1e-9 and abs((p0[1] - ph[1]) / (p0[1] - 50) - h / EYES) < 1e-9
    s.line(*p0, *p1, LIGHT, 2, '5 4'), s.line(*p0, *ph, BLUE if kind is TABLE_ else GREEN, 5)
assert .28 < STOOL / EYES < .29 and .47 < TABLE_H / EYES < .48
s.t(100, 318, 'green: a bit over a quarter', GREEN, 14, 'start'), s.t(380, 318, 'blue: almost half', BLUE, 14, 'start')
save(s, 'dr-p2-tall.svg')

SCENE = [(TABLE_, 35, 20, 480), (STOOL_, 15, -250, 520), (STOOL_, 55, -125, 345), (STOOL_, 30, 175, 380), (BENCH_, 14, 245, 690)]
v = View(320, 45, 560, EYES)
s = Pic(660, 350, 'First the marks on the floor: one big oblong for the table, a long one for the bench, and three small squares for the stools')
s.line(15, 45, 645, 45, GREY, 1.8), s.t(30, 35, 'eye level', GREY, 14, 'start')
for kind, a, x, y in SCENE:
    (w_, d_, _, _), _ = kind
    put(s, ('p', [v.pt(*q) for q in turned([[(-w_ / 2, -d_ / 2, 0), (w_ / 2, -d_ / 2, 0), (w_ / 2, d_ / 2, 0), (-w_ / 2, d_ / 2, 0)]], a, x, y)[0]]), color=ORANGE, w=2.8, fill='#ffedd5')
save(s, 'dr-p2-floor.svg')
s = Pic(660, 350, 'The finished stall: a table, a bench and three stools, each turned its own way, on one floor')
s.line(15, 45, 645, 45, GREY, 1.4)
for kind, a, x, y in sorted(SCENE, key=lambda q: -q[3]):
    draw(s, furniture(v, *kind, a, x, y), w=2.6)
save(s, 'dr-p2-stall.svg')

s = Pic(560, 290, 'A box seen corner first with three marked edges: 1 is upright, 2 runs away to the left, 3 runs away to the right')
v = View(280, 30, 420, EYES)
b = Corner(v, 150, 150, 100, 42, 0, 430)
draw(s, v.flat(turned(box_faces(150, 150, 100), 42, 0, 430)), w=3)
for p, q, lab, dx, dy in ((b.n, b.N, '1', 14, 5), (b.n, b.l, '2', -6, 26), (b.n, b.r, '3', 6, 26)):
    s.line(*p, *q, ORANGE, 5), s.t((p[0] + q[0]) / 2 + dx, (p[1] + q[1]) / 2 + dy, lab, ORANGE, 20)
save(s, 'dr-p2-q.svg')

s = Pic(560, 280, 'Answer: a box above the eye level, corner first, with its underside showing')
v = View(260, 230, 240, 0)
b = Corner(v, 120, 120, 80, 43, 0, 330, 70)
s.line(10, 230, 550, 230, GREY, 1.6)
for p, q in ((b.L, b.vl), (b.l, b.vl), (b.R, b.vr), (b.r, b.vr)):
    s.line(*p, *q, ORANGE, 1.3, '6 5')
f = v.flat(turned(box_faces(120, 120, 80), 43, 0, 330, 70))
assert len(f) == 3
draw(s, f, w=3), dots(s, b.vl, b.vr)
save(s, 'dr-ans-p2-high.svg')

s = Pic(460, 240, 'Answer: a long low bench seen from its corner')
v = View(215, -40, 430, EYES)
draw(s, furniture(v, *BENCH_, 35, 0, 330), w=3)
save(s, 'dr-ans-p2-bench.svg')

print(len(made), 'pictures')
