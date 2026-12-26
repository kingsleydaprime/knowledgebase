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

print(len(made), 'pictures')
