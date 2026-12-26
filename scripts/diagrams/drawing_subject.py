"""Pictures for the drawing subject. Run from the vault root: python3 scripts/diagrams/drawing_subject.py
Add --only su to make only the pictures of one lesson from 12 on (su, co, tr); the earlier pencil strokes are then skipped, which is much quicker."""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mechanics_kit import BLUE, GREEN, GREY, INK, ORANGE, RED, Pic  # noqa: E402

OUT = 'drawing/images'
LIGHT = '#9aa5b1'      # a light guide line
made = []
ONLY = sys.argv[sys.argv.index('--only') + 1] if '--only' in sys.argv else None
NOW = ['']             # the lesson whose pictures are being made, from lesson 12 on


def wanted():
    return ONLY in (None, NOW[0])


def save(s, name):
    if not wanted():
        return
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


PENCIL = [False]       # lesson 11 turns this on: then every flat grey is drawn with pencil strokes


def put(s, sh, ox=0, oy=0, k=1.0, color=INK, w=2.6, fill='#ffffff', round_=False):
    kind, a = sh[0], sh[1:]
    if PENCIL[0] and kind == 'p' and fill in TONE:
        pencil_poly(s, [(ox + x * k, oy + y * k) for x, y in a[0]], fill, round_)
        if w < 1:
            return
        fill = 'none'
    if PENCIL[0]:
        color, w = LEAD if color == INK else color, w * .6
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


# ==== lesson 09: circles in perspective. Every circle is a ring of real points, taken through the same eye
def ring(v, x, y, z, r, n=72):
    """A level circle."""
    return [v.pt(x + r * math.cos(2 * math.pi * i / n), y + r * math.sin(2 * math.pi * i / n), z) for i in range(n)]


def upright(v, x, y, z, r, a, off=0, n=72):
    """An upright circle, such as a wheel. Its face looks along the axle, which is turned by a degrees from us; off moves it along the axle."""
    c, q = math.cos(math.radians(a)), math.sin(math.radians(a))
    return [v.pt(x + off * q + r * math.cos(b) * c, y - off * c + r * math.cos(b) * q, z + r * math.sin(b)) for b in (2 * math.pi * i / n for i in range(n))]


def hull(ps):
    ps, out = sorted(set(ps)), []
    for seq in (ps, ps[::-1]):
        run = []
        for p in seq:
            while len(run) > 1 and (run[-1][0] - run[-2][0]) * (p[1] - run[-2][1]) - (run[-1][1] - run[-2][1]) * (p[0] - run[-2][0]) <= 0:
                run.pop()
            run.append(p)
        out += run[:-1]
    return out


def axes(p):
    """The middle, the long and short half, and the slope of the long way across, for an ellipse given by many points."""
    A = Cx = Cy = 0
    for (x1, y1), (x2, y2) in zip(p, p[1:] + p[:1]):
        k = x1 * y2 - x2 * y1
        A, Cx, Cy = A + k / 2, Cx + (x1 + x2) * k / 6, Cy + (y1 + y2) * k / 6
    cx, cy = Cx / A, Cy / A
    xx = yy = xy = 0
    q = [(x - cx, y - cy) for x, y in p]
    for (x1, y1), (x2, y2) in zip(q, q[1:] + q[:1]):
        k = x1 * y2 - x2 * y1
        xx, yy, xy = xx + k * (x1 * x1 + x1 * x2 + x2 * x2) / 12, yy + k * (y1 * y1 + y1 * y2 + y2 * y2) / 12, xy + k * (x1 * y2 + 2 * x1 * y1 + 2 * x2 * y2 + x2 * y1) / 24
    xx, yy, xy = xx / A, yy / A, xy / A
    d = math.hypot((xx - yy) / 2, xy)
    m = (xx + yy) / 2
    return cx, cy, 2 * math.sqrt(m + d), 2 * math.sqrt(max(m - d, 0)), math.degrees(math.atan2(2 * xy, xx - yy) / 2)


near_t = axes([(50 + 40 * math.cos(b), 20 + 10 * math.sin(b)) for b in (2 * math.pi * i / 400 for i in range(400))])
assert all(abs(p - q) < .02 for p, q in zip(near_t, (50, 20, 40, 10, 0)))                   # the measuring tool, tried on a known ellipse


def halves(p):
    """An ellipse cut at its left and right ends: the upper line and the lower line, both from left to right."""
    i, j, n = min(range(len(p)), key=lambda k: p[k]), max(range(len(p)), key=lambda k: p[k]), len(p)
    a = [p[(i + k) % n] for k in range((j - i) % n + 1)]
    b = [p[(i - k) % n] for k in range((i - j) % n + 1)]
    return (a, b) if sum(q[1] for q in a) / len(a) < sum(q[1] for q in b) / len(b) else (b, a)


def lathe(v, x, y, prof, rows=90):
    """The outline of a thing that is round when you look from above. prof lists (radius, height) from the foot up."""
    fine = [(r1 + (r2 - r1) * i / 6, z1 + (z2 - z1) * i / 6) for (r1, z1), (r2, z2) in zip(prof, prof[1:]) for i in range(6)] + [prof[-1]]
    rs = [ring(v, x, y, z, max(r, .01)) for r, z in fine]
    hs = [hull(a + b) for a, b in zip(rs, rs[1:])]
    lo, hi = min(q[1] for h in hs for q in h), max(q[1] for h in hs for q in h)
    L, R = [], []
    for k in range(rows + 1):
        yy = lo + (hi - lo) * (1 - math.cos(math.pi * min(max(k / rows, .004), .996))) / 2
        xs = [x1 + (x2 - x1) * (yy - y1) / (y2 - y1) for h in hs for (x1, y1), (x2, y2) in zip(h, h[1:] + h[:1]) if (y1 - yy) * (y2 - yy) <= 0 and y1 != y2]
        L.append((min(xs), yy)), R.append((max(xs), yy))
    return ('p', L + R[::-1])


P_ring = lambda *a: ('p', ring(*a))  # noqa: E731


def quad(v, x, y, z, h, a=0):
    """A level square, h from its middle to each side."""
    return ('p', [v.pt(*q) for q in turned([[(-h, -h, z), (h, -h, z), (h, h, z), (-h, h, z)]], a, x, y)[0]])


# the plate from above and from your chair
s = Pic(640, 270, 'Left, a round plate on a square table from above. Right, the same table and plate seen from a chair: the plate is an ellipse')
s.rect(50, 30, 190, 190, '#ffffff', INK, 3), ell(s, 145, 125, 62, 62, ORANGE, 3, '#ffedd5')
v = View(450, -70, 480, 100)
p, sq_ = ring(v, 0, 210, 0, 31), quad(v, 0, 210, 0, 47.5)
put(s, sq_, w=3), put(s, ('p', p), color=ORANGE, w=3, fill='#ffedd5')
s.t(145, 254, 'from above', GREY, 15), s.t(450, 254, 'from your chair', ORANGE, 15)
save(s, 'dr-ci-plate.svg')

# the circle in its square
CV = View(320, -150, 780, 100)
p, sq_ = ring(CV, 0, 220, 0, 50), quad(CV, 0, 220, 0, 50)[1]
mid, c0 = CV.pt(0, 220, 0), axes(p)
same(meet(sq_[0], sq_[2], sq_[1], sq_[3]), mid)
assert mid[1] < c0[1] - 3 and abs(c0[4]) < .01 and abs(c0[0] - mid[0]) < .01                 # the crossing lies behind the middle of the ellipse, and the ellipse lies level
TOUCH = [CV.pt(0, 170, 0), CV.pt(50, 220, 0), CV.pt(0, 270, 0), CV.pt(-50, 220, 0)]
s = Pic(640, 330, 'A square lying on a table, with its two diagonals and its two middle lines. The circle touches the square in the middle of each side, at four red dots')
put(s, ('p', sq_), w=3)
s.line(*sq_[0], *sq_[2], LIGHT, 1.8), s.line(*sq_[1], *sq_[3], LIGHT, 1.8), s.line(*TOUCH[0], *TOUCH[2], BLUE, 1.8, '6 5'), s.line(*TOUCH[1], *TOUCH[3], BLUE, 1.8, '6 5')
put(s, ('p', p), color=ORANGE, w=4, fill='none'), dots(s, *TOUCH)
print('circle in a square: crossing', round(mid[1]), 'middle of the ellipse', round(c0[1]))
save(s, 'dr-ci-square.svg')

v = View(94, -40, 145, 62)
p, q = ring(v, 0, 132, 0, 50), quad(v, 0, 132, 0, 50)
t4 = [v.pt(0, 82, 0), v.pt(50, 132, 0), v.pt(0, 182, 0), v.pt(-50, 132, 0)]
strip('dr-ci-steps.svg', 'A circle in perspective in steps: a square lying down, its diagonals, two lines through the crossing, four dots, the ellipse through the dots, and the finished circle',
      [[('l', q[1] + q[1][:1])], [('l', [q[1][0], q[1][2]]), ('l', [q[1][1], q[1][3]])], [('l', [t4[0], t4[2]]), ('l', [t4[1], t4[3]])], [('e', *k, 4, 4) for k in t4], [('l', p + p[:1])]], 212, 118,
      labels=['1. a square lying down', '2. two diagonals', '3. two middle lines', '4. four dots', '5. round through them', 'rub out the rest'], final=[('p', p)])

# turn the square, the circle stays
s = Pic(660, 260, 'The same circle twice: in a square with a flat front, and in the same square turned to a corner. The ellipse is exactly the same')
for cx, a, lab in ((165, 0, 'square with a flat front'), (495, 38, 'square from its corner')):
    v = View(cx, -115, 460, 100)
    put(s, quad(v, 0, 220, 0, 50, a), w=2.6), put(s, P_ring(v, 0, 220, 0, 50), color=ORANGE, w=4, fill='none')
    e = axes(ring(v, 0, 220, 0, 50))
    assert abs(e[4]) < .01
    s.line(e[0] - e[2], e[1], e[0] + e[2], e[1], BLUE, 1.8, '6 5')
    s.t(cx, 246, lab, GREY, 15)
save(s, 'dr-ci-turned.svg')

# heights
s = Pic(600, 430, 'Six equal plates on one pole. On the eye level a plate is only a line. The further it is from the eye level, the rounder it gets')
v = View(230, 172, 560, 0)
s.line(15, 172, 585, 172, ORANGE, 2), s.t(580, 162, 'eye level', ORANGE, 14, 'end')
rat = []
for z in (60, 30, 0, -30, -60, -90):
    p = ring(v, 0, 260, z, 38)
    e = axes(p) if z else (0, 0, 1, 0, 0)
    rat.append(round(e[3] / e[2], 2))
    if z:
        put(s, ('p', p), w=3, fill='#ffedd5')
    else:
        s.line(min(k[0] for k in p), 172, max(k[0] for k in p), 172, INK, 5)
assert rat[2] == 0 and rat[1] == rat[3] and rat[0] == rat[4] and rat[1] < rat[0] < rat[5]
print('roundness at 60, 30, 0, -30, -60, -90 cm from the eyes', rat)
s.t(350, 48, 'you see it from below', GREY, 14, 'start'), s.t(350, 372, 'you see it from above', GREY, 14, 'start')
save(s, 'dr-ci-heights.svg')

# plates, pot and bowl: seen from a chair, eyes 45 above the table
TV = View(94, -62, 190, 45)
rim, low, well = ring(TV, 0, 88, 4, 34), ring(TV, 0, 88, 0, 24), ring(TV, 0, 88, 3, 22)
body = lathe(TV, 0, 88, [(30, 0), (34, 1), (34, 4)])
up_, dn = halves(rim)
strip('dr-ci-plates.svg', 'A plate in steps: an ellipse, a smaller one inside it, and a thin edge below', [[('p', rim)], [('p', well)]], 212, 104, labels=['1. the rim', '2. the well', '3. a thin edge'], final=[body, ('p', rim), ('p', well)])

PV = View(94, -38, 285, 48)
bend = lambda r0, r1, z0, z1, n=6: [(r0 + (r1 - r0) * math.sin(math.pi / 2 * k / n), z0 + (z1 - z0) * (1 - math.cos(math.pi / 2 * k / n))) for k in range(n + 1)]  # noqa: E731    a quarter turn from flat to upright
PP = bend(17, 23, 0, 7) + [(23, 26)]
rim, foot = ring(PV, 0, 110, 26, 23), ring(PV, 0, 110, 0, 18)
a1, a2 = axes(ring(PV, 0, 110, 26, 23)), axes(ring(PV, 0, 110, 0, 23))
assert a2[3] / a2[2] > a1[3] / a1[2] + .1                                                     # the foot is rounder than the rim
pot = lathe(PV, 0, 110, PP)
LR, RR = min(rim), max(rim)
ears = [('l', [(LR[0], LR[1] + 16), (LR[0] - 14, LR[1] + 16), (LR[0] - 14, LR[1] + 32), (LR[0] + 1, LR[1] + 32)]), ('l', [(RR[0], RR[1] + 16), (RR[0] + 14, RR[1] + 16), (RR[0] + 14, RR[1] + 32), (RR[0] - 1, RR[1] + 32)])]
strip('dr-ci-pot.svg', 'A pot in steps: a middle line, the rim, a rounder ellipse for the foot, the two sides, and the ears',
      [[('l', [(94, 6), (94, 150)])], [('p', rim)], [('l', foot + foot[:1])], [('l', [pot[1][k] for k in range(len(pot[1])) if pot[1][k][1] > LR[1] and pot[1][k][0] < 94])] + [('l', [q for q in pot[1] if q[1] > LR[1] and q[0] > 94])], ears], 212, 158,
      labels=['1. middle line', '2. the rim', '3. the foot is rounder', '4. two sides', '5. two ears', 'finished'], final=ears + [pot, ('p', rim)])

BP = [(9, 0)] + bend(9, 26, 2, 20, 9)
rim, foot = ring(PV, 0, 105, 20, 26), ring(PV, 0, 105, 0, 9)
bowl = lathe(PV, 0, 105, BP)
bl = [q for q in bowl[1] if q[1] > min(rim)[1]]
strip('dr-ci-bowl.svg', 'A bowl in steps: a wide ellipse, a small one below it, and two curves that join them', [[('l', [(94, 6), (94, 128)]), ('l', rim + rim[:1])], [('l', foot + foot[:1])]], 212, 132, labels=['1. a wide rim', '2. a small foot', '3. two curves'], final=[bowl, ('p', rim)])

# right and wrong
s = Pic(660, 262, 'Three wrong glasses and a right one: a foot that is flat, a rim with pointed ends, an ellipse that leans, and the right one')
v = View(0, -76, 480, 60)
rim, foot = ring(v, 0, 130, 32, 15), ring(v, 0, 130, 0, 15)
L_, R__ = min(rim), max(rim)
for i, (lab, c) in enumerate((('flat foot', RED), ('pointed ends', RED), ('it leans', RED), ('right', GREEN))):
    x = 90 + 160 * i
    h = hull(rim + foot)
    side3 = ('p', [L_] + halves(foot)[1] + [R__])
    if i == 0:
        put(s, ('p', [L_, (min(foot)[0], axes(foot)[1]), (max(foot)[0], axes(foot)[1]), R__]), x, 0, w=3), put(s, ('p', rim), x, 0, w=3)
    elif i == 1:
        put(s, side3, x, 0, w=3)
        yy, b = L_[1], axes(rim)[3]
        put(s, ('p', [(L_[0] - 4, yy)] + [(L_[0] + (R__[0] - L_[0]) * k / 20, yy - 1.05 * b * (1 - abs(1 - k / 10) ** 1.3)) for k in range(1, 20)] + [(R__[0] + 4, yy)] + [(R__[0] - (R__[0] - L_[0]) * k / 20, yy + 1.05 * b * (1 - abs(1 - k / 10) ** 1.3)) for k in range(1, 20)]), x, 0, w=3)
    else:
        put(s, side3, x, 0, w=3)
        e = axes(rim)
        put(s, ('p', [turn(*q, e[0], e[1], -11 if i == 2 else 0) for q in rim]), x, 0, w=3)
    s.t(x, 250, lab, c, 15)
save(s, 'dr-ci-wrong.svg')


# wheels
def wheel(v, x, y, z, r, a, t=12):
    """A wheel from its outside: the tyre has a thickness t along the axle."""
    f, b = upright(v, x, y, z, r, a), upright(v, x, y, z, r, a, -t)
    out = [('p', hull(f + b)), ('p', f), ('p', upright(v, x, y, z, r * .72, a)), ('p', upright(v, x, y, z, r * .16, a))]
    return out


s = Pic(660, 250, 'A wheel turned more and more: a full circle, a wide ellipse, and a narrow one. The orange axle crosses the short way of each ellipse')
s.line(15, 24, 645, 24, GREY, 1.4), s.t(640, 16, 'eye level', GREY, 13, 'end')
for i, (a, lab) in enumerate(((2, 'you look along the axle'), (40, 'turned'), (68, 'turned more'))):
    v = View(100 + 215 * i, 24, 800, 75)
    draw(s, wheel(v, 0, 360, 30, 30, a, 12), w=2.8)
    q = math.radians(a)
    if i:
        p0, p1 = v.pt(0, 360, 30), v.pt(46 * math.sin(q), 360 - 46 * math.cos(q), 30)
        s.line(*p0, *p1, ORANGE, 4)
        e = axes(upright(v, 0, 360, 30, 30, a))
        th = math.degrees(math.atan2(p1[1] - p0[1], p1[0] - p0[0]))
        gap_ = abs((e[4] - th) % 180 - 90)
        print('wheel', a, 'short way against axle, degrees off', round(gap_, 1), 'narrow', round(e[3] / e[2], 2))
        assert gap_ < 6
    s.t(100 + 215 * i, 232, lab, GREY, 14)
save(s, 'dr-ci-wheels.svg')

v = View(290, 60, 850, EYES)
DA, DY = 36, 1050
g = lambda u, w_, z: v.pt(*turned([[(u, w_, z)]], DA, 0, DY)[0][0])  # noqa: E731
s = Pic(640, 260, 'A danfo from its corner: a long box, with wheels that are narrow ellipses, all leaning the same way')
W_ = lambda u: turned([[(u, -80, 0)]], DA, 0, DY)[0][0][:2]  # noqa: E731
for q in v.flat(turned(box_faces(430, 160, 165, (0, 0, 32)), DA, 0, DY)):
    put(s, q, w=3)
for a0, a1 in ((-200, -110), (-95, -5), (10, 100), (115, 200)):
    put(s, ('p', [g(a0, -80, 115), g(a1, -80, 115), g(a1, -80, 178), g(a0, -80, 178)]), w=2.2)
put(s, ('p', [g(-215, 70, 112), g(-215, -70, 112), g(-215, -70, 180), g(-215, 70, 180)]), w=2.4)
for z in (72, 84):
    put(s, ('l', [g(-215, -80, z), g(215, -80, z)]), w=1.8), put(s, ('l', [g(-215, 80, z), g(-215, -80, z)]), w=1.8)
for u in (130, -130):
    draw(s, wheel(v, *W_(u), 33, 33, DA, 5), w=2.6)
save(s, 'dr-ci-danfo.svg')


# the round stool and the umbrella
def round_stool(v, x, y, a=20, r=17, h=STOOL, t_=5):
    legs = [turned(box_faces(4, 4, h - t_, (9.5 * i, 9.5 * j, 0)), a, x, y) for i in (-1, 1) for j in (-1, 1)]
    out = []
    for fs in sorted(legs, key=lambda fs: -sum(q[1] for f in fs for q in f)):
        out += v.flat(fs)
    return out + [('p', hull(ring(v, x, y, h, r) + ring(v, x, y, h - t_, r))), ('p', ring(v, x, y, h, r))]


v = View(94, -42, 400, 110)
top_, flo = quad(v, 0, 250, STOOL, 17, 35), quad(v, 0, 250, 0, 17, 35)
cage = [('l', top_[1] + top_[1][:1]), ('l', flo[1] + flo[1][:1])] + [('l', [a, b]) for a, b in zip(top_[1], flo[1])]
rs = [P_ring(v, 0, 250, STOOL, 17), P_ring(v, 0, 250, 0, 14)]
feet = [('p', [v.pt(*q) for q in turned(box_faces(4, 4, 1, (9.5 * i, 9.5 * j, 0)), 35, 0, 250)[5]]) for i in (-1, 1) for j in (-1, 1)]
st_ = round_stool(v, 0, 250, 35)
lines_ = lambda sh: [('l', q[1] + q[1][:1]) for q in sh]  # noqa: E731
strip('dr-ci-stool.svg', 'A round stool in steps: a glass box, a circle in its top and on the floor, four feet, and the finished stool', [cage, lines_(rs), lines_(feet)], 212, 172,
      labels=['1. a glass box', '2. circles top and bottom', '3. feet on the circle', 'finished'], final=st_)


def shade(v, x, y, rim=SHADE_H, r=105, top=48, ribs=8, base=0):
    """An umbrella above the eye level: we look into it from below, and see its near side from outside."""
    e, tip = ring(v, x, y, rim, r), v.pt(x, y, rim + top)
    assert axes(e)[1] < v.hy
    hi = halves(e)[0]
    cut = min(hi, key=lambda q: abs(q[0] - tip[0]))
    out = [('p', hull(e + [tip])), ('p', e)]
    for i in range(ribs):
        b = math.radians(180 + 180 * (i + .5) / ribs)
        out.append(('l', [tip, v.pt(x + r * math.cos(b), y + r * math.sin(b), rim)]))
    foot, w_ = v.pt(x, y, base), 2.2 * v.k(y)
    pole = ('p', [(cut[0] - w_, cut[1]), (cut[0] + w_, cut[1]), (foot[0] + w_, foot[1]), (foot[0] - w_, foot[1])])
    return out, pole


v = View(94, 88, 175, EYES)
um, pole = shade(v, 0, 270, ribs=6)
e, tip, fl = um[1], v.pt(0, 270, 248), v.pt(0, 270, 0)
near_e, far_e = min(q[1] for q in e[1]), max(q[1] for q in e[1])
assert abs(near_e - v.pt(0, 165, 200)[1]) < .1 and abs(far_e - v.pt(0, 375, 200)[1]) < .1      # above the eye level, the near edge is the higher one
strip('dr-ci-umbrella.svg', 'An umbrella in steps: the eye level and a pole, a flat ellipse above the eye level, the tip and two sides, the ribs, and the finished umbrella',
      [[('l', [(0, 88), (188, 88)]), ('l', [tip, fl])], [('l', e[1] + e[1][:1])], [('l', [min(e[1]), tip, max(e[1])])], um[2:]], 212, 200,
      labels=['1. eye level and pole', '2. the rim, above it', '3. tip and sides', '4. the ribs', 'finished'], final=[um[0], ('p', e[1]), ('l', [(94, near_e), fl])] + um[2:])

# the stall with its round things
s = Pic(660, 470, 'The stall with round things: a table with a pot, a bowl and plates under an umbrella, a bench, and round stools')
v = View(320, 170, 960, EYES)
BACK = 330                                                    # we stand further back than in lesson 08, so that the stools at the sides don't look bent
s.line(15, 170, 645, 170, GREY, 1.4)
draw(s, furniture(v, *BENCH_, 14, 225, 690 + BACK), w=2.4)
draw(s, round_stool(v, -230, 520 + BACK, 45), w=2.4)
um, pole = shade(v, 20, 545 + BACK)
put(s, pole, w=2.2)
draw(s, furniture(v, *TABLE_, 35, 20, 480 + BACK), w=2.6)


def on(u, w_):
    return turned([[(u, w_, 0)]], 35, 20, 480 + BACK)[0][0][:2]


def crock(v, x, y, z, prof, inside=True):
    p = [(r, z + h) for r, h in prof]
    return [lathe(v, x, y, p)] + ([('p', ring(v, x, y, p[-1][1], p[-1][0]))] if inside else [])


for (u, w_), prof in sorted((((30, 14), [(14, 0), (17, 3), (17, 20)]), ((-8, -16), [(9, 0), (14, 2)]), ((-42, 8), [(9, 0), (14, 2)]), ((32, -21), [(5, 0), (9, 4), (11, 9)])), key=lambda q: -on(*q[0])[1]):
    draw(s, crock(v, *on(u, w_), TABLE_H, prof), w=2.2)
draw(s, um, w=2.6)
for x, y, a in ((175, 390, 30), (-125, 365, 50)):
    draw(s, round_stool(v, x, y + BACK, a), w=2.6)
for x, y in ((-230, 520), (175, 390), (-125, 365)):
    lean = axes(ring(v, x, y + BACK, STOOL, 17))[4]
    print('stool at the side leans', round(lean, 1))
    assert abs(lean) < 5
save(s, 'dr-ci-stall.svg')

# questions and answers
s = Pic(620, 262, 'Three glasses on a table. The foot of glass A is a straight line, the foot of B is as round as its rim, and the foot of C is rounder than its rim')
v = View(0, -76, 480, 60)
rim, foot = ring(v, 0, 130, 32, 15), ring(v, 0, 130, 0, 14)
e1, e2 = axes(rim), axes(foot)
for i, k in enumerate((.45, None, 1)):
    x = 110 + 200 * i
    q = [(a, e2[1] + (b - e2[1]) * (k if k else (e1[3] / e1[2]) / (e2[3] / e2[2]))) for a, b in foot]
    if i == 0:
        q = [(a, e2[1] + 0) for a, b in foot]
    put(s, ('p', hull(rim + q)), x, 0, w=3), put(s, ('p', rim), x, 0, w=3), s.t(x, 250, 'ABC'[i], ORANGE, 20)
save(s, 'dr-ci-q.svg')

s = Pic(460, 330, 'Answer: a pole with three plates: a line on the eye level, a flat ellipse a little below it, and a rounder one far below')
v = View(200, 60, 560, 0)
s.line(15, 60, 445, 60, ORANGE, 2), s.t(440, 48, 'eye level', ORANGE, 14, 'end')
for z in (0, -40, -95):
    p = ring(v, 0, 240, z, 42)
    put(s, ('p', p), w=3 if z else 5)
save(s, 'dr-ans-ci-plates.svg')

s = Pic(460, 270, 'Answer: a drum: a full ellipse for the top, a rounder half ellipse for the bottom, and two upright sides')
v = View(230, -40, 420, 90)
draw(s, [lathe(v, 0, 210, [(42, 0), (42, 55)]), P_ring(v, 0, 210, 55, 42)], w=3)
save(s, 'dr-ans-ci-drum.svg')


# ==== lesson 10: light and shadow. Flat greys only: 1 faces the light, 2 leans away from it, 3 is turned away, 4 is the shadow on the floor
T1, T2, T3, T4 = '#ffffff', '#dbe2ea', '#a3b0c0', '#66758a'
sub = lambda a, b: tuple(p - q for p, q in zip(a, b))  # noqa: E731
dotp = lambda a, b: sum(p * q for p, q in zip(a, b))  # noqa: E731
size = lambda a: math.sqrt(dotp(a, a))  # noqa: E731
cross = lambda a, b: (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])  # noqa: E731
unit = lambda a: tuple(p / size(a) for p in a)  # noqa: E731


class Sun:
    """Light that comes from very far away: every ray goes the same way, d."""

    def __init__(self, *d):
        self.d = unit(d)

    def to(self, p):
        return tuple(-q for q in self.d)

    def cast(self, p, h=0):
        """Where the ray over p lands on the level h."""
        t_ = (p[2] - h) / -self.d[2]
        return tuple(p[i] + t_ * self.d[i] for i in range(3))


class Lamp:
    """Light that comes from one point near by."""

    def __init__(self, *p):
        self.p = p

    def to(self, p):
        return unit(sub(self.p, p))

    def cast(self, p, h=0):
        t_ = (self.p[2] - h) / (self.p[2] - p[2])
        return tuple(self.p[i] + t_ * (p[i] - self.p[i]) for i in range(3))


assert all(abs(a - b) < 1e-9 for a, b in zip(Sun(1, 0, -1).cast((0, 0, 100)), (100, 0, 0))) and all(abs(a - b) < 1e-9 for a, b in zip(Lamp(0, 0, 200).cast((50, 0, 100)), (100, 0, 0)))


def cast_shape(v, li, pts, h=0):
    """The shadow of a solid without hollows: the shadows of its corners, and the line round them."""
    return hull([v.pt(*li.cast(p, h)) for p in pts])


def lay(s, poly, c=T4, x=0, y=0):
    put(s, ('p', poly), x, y, color=c, w=.8, fill=c)


def lit_solid(s, v, faces, li, w=2.8, x=0, y=0, dark=False, only=None):
    """The visible faces of a solid with flat sides, each in its grey. Returns the tones."""
    mid_ = tuple(sum(q[i] for f in faces for q in f) / sum(len(f) for f in faces) for i in range(3))
    out = []
    for f in faces:
        fm = tuple(sum(q[i] for q in f) / len(f) for i in range(3))
        n = unit(cross(sub(f[1], f[0]), sub(f[2], f[0])))
        n = n if dotp(n, sub(fm, mid_)) > 0 else tuple(-q for q in n)
        if dotp(n, sub((0, 0, v.eye), fm)) <= 0:
            continue
        out.append((-1 if dark else dotp(n, li.to(fm)), [v.pt(*q) for q in f]))
    best = max(c for c, _ in out)                                                  # of the sides that the light reaches, the one that faces it most is white
    out = [(T3 if c <= 0 else T1 if c == best else T2, p) for c, p in out]
    for c, p in out:
        put(s, ('p', p), x, y, w=w, fill=c)
    return out


def ring3(x, y, z, r, n=72):
    return [(x + r * math.cos(2 * math.pi * i / n), y + r * math.sin(2 * math.pi * i / n), z) for i in range(n)]


def lit_tube(s, v, x, y, z, r, h, li, w=2.8, ox=0, oy=0, open_=False, dark=False):
    """A standing tube: the part of its side that is turned away from the light is dark."""
    top, side = ring(v, x, y, z + h, r), hull(ring(v, x, y, z, r) + ring(v, x, y, z + h, r))
    put(s, ('p', side), ox, oy, color='none', w=0, fill=T3 if dark else T1)
    if not dark:
        run = []
        for i in range(0, 721):
            b = math.radians(-270 + i / 2)
            n, p = (math.cos(b), math.sin(b), 0), (x + r * math.cos(b), y + r * math.sin(b), z + h / 2)
            ok = dotp(n, sub((0, 0, v.eye), p)) > 0 and dotp(n, li.to(p)) <= 0
            if ok:
                run.append(b)
            elif run:
                break
        # the search starts behind the tube, so the run is one piece
        lay_ = [v.pt(x + r * math.cos(b), y + r * math.sin(b), z) for b in run] + [v.pt(x + r * math.cos(b), y + r * math.sin(b), z + h) for b in run[::-1]]
        put(s, ('p', lay_), ox, oy, color='none', w=0, fill=T3)
    put(s, ('p', side), ox, oy, w=w, fill='none'), put(s, ('p', top), ox, oy, w=w, fill=T3 if dark else T1)
    return None if dark else run


def around(c, r, n, k=180):
    """A circle in space round the direction n."""
    n = unit(n)
    a = unit(cross(n, (0, 0, 1) if abs(n[2]) < .9 else (1, 0, 0)))
    b = cross(n, a)
    return [tuple(c[i] + r * (math.cos(t_) * a[i] + math.sin(t_) * b[i]) for i in range(3)) for t_ in (2 * math.pi * j / k for j in range(k))]


def touch(c, r, p):
    """The circle where straight lines from the point p just touch a ball."""
    d = sub(p, c)
    D = size(d)
    return around(tuple(c[i] + d[i] * r * r / D / D for i in range(3)), r * math.sqrt(1 - r * r / D / D), d)


def ball_parts(v, c, r, li):
    """The outline of a ball, its dark part, and its shadow on the floor."""
    rim_ = touch(c, r, (0, 0, v.eye))
    edge = touch(c, r, li.p) if isinstance(li, Lamp) else around(c, r, li.d)
    n = len(edge)
    see_ = [dotp(sub((0, 0, v.eye), p), sub(p, c)) > 0 for p in edge]
    i0 = next(i for i in range(n) if see_[i] and not see_[i - 1])
    arc_ = [edge[(i0 + k) % n] for k in range(n) if see_[(i0 + k) % n]]
    lit = [dotp(sub(p, c), li.to(c)) > (r * r / size(sub(li.p, c)) if isinstance(li, Lamp) else 0) for p in rim_]
    j0 = next(i for i in range(n) if not lit[i] and lit[i - 1])
    back = [rim_[(j0 + k) % n] for k in range(n) if not lit[(j0 + k) % n]]
    A, B = [v.pt(*p) for p in arc_], [v.pt(*p) for p in back]
    if math.dist(A[-1], B[0]) > math.dist(A[-1], B[-1]):
        B = B[::-1]
    return [v.pt(*p) for p in rim_], A + B, hull([v.pt(*li.cast(p)) for p in edge]), A


def lit_ball(s, v, c, r, li, w=2.8, ox=0, oy=0):
    out, dk, _, _ = ball_parts(v, c, r, li)
    put(s, ('p', out), ox, oy, color='none', w=0, fill=T1), put(s, ('p', dk), ox, oy, color='none', w=0, fill=T3), put(s, ('p', out), ox, oy, w=w, fill='none')


def rays(s, x, y, r=20):
    s.circle(x, y, r, '#fbbf24')
    for k in range(10):
        a = 2 * math.pi * k / 10
        s.line(x + (r + 5) * math.cos(a), y + (r + 5) * math.sin(a), x + (r + 13) * math.cos(a), y + (r + 13) * math.sin(a), '#f59e0b', 2.6)


def corners(w, d, h, a, x, y, z=0):
    return [q for f in turned(box_faces(w, d, h), a, x, y, z) for q in f]


SUN = Sun(.9, .12, -1)
# one box with its four numbers
s = Pic(640, 320, 'A box in the sun. Its top is white and has the number 1, the left side is light grey, number 2, the right side is darker, number 3, and the shadow on the floor is the darkest, number 4')
v = View(270, -70, 560, 170)
F = turned(box_faces(100, 100, 85), 40, 0, 400)
LB = Sun(.95, .55, -1.15)
lay(s, cast_shape(v, LB, [q for f in F for q in f]))
tn = lit_solid(s, v, F, LB, 3)
assert sorted(c for c, _ in tn) == sorted((T1, T2, T3))
rays(s, 60, 52)
for a0 in (0, 1, 2):
    s.arr(100 + 4 * a0, 62 + 18 * a0 - 6, -34, 46, None, '#f59e0b')
for c, p in tn:
    e = axes(p)
    s.t(e[0], e[1] + 8, {T1: '1', T2: '2', T3: '3'}[c], INK, 24)
sh = cast_shape(v, LB, [q for f in F for q in f])
q = v.pt(*LB.cast((40, 420, 85)))
s.t(q[0] - 4, q[1] + 20, '4', '#ffffff', 20)
save(s, 'dr-li-numbers.svg')

# the three solids
s = Pic(660, 250, 'A box, a tube and a ball in the same sun from the left. Each has a bright side, a dark side and a shadow that falls to the right')
v = View(312, -140, 780, 210)
F = turned(box_faces(62, 62, 62), 38, -145, 520)
lay(s, cast_shape(v, SUN, [q for f in F for q in f])), lay(s, cast_shape(v, SUN, ring3(-10, 520, 0, 32) + ring3(-10, 520, 75, 32)))
bc = (125, 520, 38)
lay(s, ball_parts(v, bc, 38, SUN)[2])
lit_solid(s, v, F, SUN), lit_tube(s, v, -10, 520, 0, 32, 75, SUN), lit_ball(s, v, bc, 38, SUN)
save(s, 'dr-li-three.svg')

# height of the light: a stick of 60 from the side
s = Pic(660, 250, 'The same stick three times. With a high sun the shadow is half as long as the stick, with a sun half way up it is just as long, and with a low sun it is twice as long')
for i, (k, lab) in enumerate(((.5, 'high: a short shadow'), (1, 'half way: as long'), (2, 'low: a long shadow'))):
    x0, g, h = 50 + 205 * i, 205, 70
    li = Sun(k, 0, -1)
    L_x = li.cast((0, 0, h))[0]
    assert abs(L_x - k * h) < 1e-9
    s.line(x0 - 35, g, x0 + 160, g, GREY, 2), s.line(x0, g, x0 + L_x, g, T4, 8), s.line(x0, g, x0, g - h, INK, 6)
    q = 88 / math.hypot(k, 1)
    s.line(x0 - k * q * .7, g - h - q * .7, x0 + L_x, g, '#f59e0b', 2.2, '6 5')
    if k < 2:
        rays(s, x0 - k * q * .95, g - h - q * .95, 13)
    else:
        rays(s, x0 - k * q * .7, g - h - q * .7, 13)
    s.t(x0 + 60, 238, lab, GREY, 14)
save(s, 'dr-li-height.svg')

# a stick and a lamp: two lines
v = View(100, -2, 250, 150)
LA, st0, st1 = Lamp(-95, 420, 120), (-20, 400, 0), (-20, 400, 62)
f0, tip_ = (LA.p[0], LA.p[1], 0), LA.cast(st1)
a, b, c, d, e = v.pt(*LA.p), v.pt(*f0), v.pt(*st0), v.pt(*st1), v.pt(*tip_)
same(meet(a, d, b, c), e, .05)                                                       # the two lines cross exactly where the shadow ends
far1, far2 = tuple(c[i] + 1.25 * (e[i] - c[i]) for i in (0, 1)), tuple(d[i] + 1.12 * (e[i] - d[i]) for i in (0, 1))
strip('dr-li-stick.svg', 'The shadow of a stick in steps: a lamp with its foot on the floor, a stick, a line on the floor from the foot of the lamp through the foot of the stick, a line from the lamp over the tip of the stick, and the shadow up to the crossing',
      [[('l', [a, b]), ('e', *a, 7, 7), ('e', *b, 4, 2.5)], [('l', [c, d])], [('l', [b, far1])], [('l', [a, far2])], [('l', [c, e])]], 212, 140,
      labels=['1. lamp and its foot', '2. a stick', '3. line on the floor', '4. line over the tip', '5. shadow to the crossing', 'finished'],
      final=[('l', [a, b]), ('e', *a, 7, 7), ('e', *b, 4, 2.5), ('l', [c, d]), ('p', [(c[0], c[1] - 1.5), (e[0], e[1] - 1), (e[0], e[1] + 1), (c[0], c[1] + 1.5)])])

# a box and a lamp
s = Pic(660, 580, 'The shadow of a box in steps. Each top corner is the tip of a stick. Its shadow is where the line on the floor meets the line from the lamp. Then the shadow points are joined')
LA = Lamp(-105, 455, 150)
bx = (60, 60, 60, 38, 0, 400)
F = turned(box_faces(60, 60, 60), 38, 0, 400)
low4 = [q for q in F[5]]
hi4 = [(q[0], q[1], 60) for q in low4]
for i, lab in enumerate(('1. lamp, its foot, a box', '2. lines on the floor', '3. lines over the top corners', '4. join and fill')):
    v = View(135 + 330 * (i % 2), 14 + 290 * (i // 2), 420, 165)
    foot_, lp = v.pt(LA.p[0], LA.p[1], 0), v.pt(*LA.p)
    if i == 3:
        lay(s, cast_shape(v, LA, low4 + hi4)), lit_solid(s, v, F, LA, 3)
    else:
        for k, (p, q) in enumerate(zip(low4, hi4)):
            e = v.pt(*LA.cast(q))
            same(meet(foot_, v.pt(*p), lp, v.pt(*q)), e, .05)
            if i >= 1:
                s.line(*foot_, *e, ORANGE if i == 1 else LIGHT, 1.8 if i == 1 else 1.4)
            if i >= 2:
                s.line(*lp, *e, ORANGE, 1.8), s.circle(*e, 5, RED)
        draw(s, v.flat(F), w=3)
    s.line(*lp, *foot_, GREY, 2), ell(s, *foot_, 6, 3.5, INK, 1.6, '#ffffff'), rays(s, *lp, 9)
    s.t(160 + 330 * (i % 2), 280 + 290 * (i // 2), lab, INK if i == 3 else GREY, 14)
save(s, 'dr-li-box.svg')

# the sun from the side
s = Pic(660, 300, 'A box in the sun from the left. The lines on the floor are level, and the lines over the top corners all have the same slant')
v = View(230, -95, 620, 200)
LS = Sun(1.3, 0, -1)
F = turned(box_faces(80, 80, 80), 38, 0, 420)
lay(s, cast_shape(v, LS, [q for f in F for q in f]))
lit_solid(s, v, F, LS, 3)
sl = []
for q in F[5]:
    p, h_, e = v.pt(*q), v.pt(q[0], q[1], 80), v.pt(*LS.cast((q[0], q[1], 80)))
    assert abs(p[1] - e[1]) < 1e-9
    sl.append((e[1] - h_[1]) / (e[0] - h_[0]))
    s.line(*p, e[0] + 14, e[1], BLUE, 1.5, '6 5'), s.line(h_[0] - 80, h_[1] - 80 * sl[-1], *e, '#f59e0b', 1.8)
assert max(sl) - min(sl) < 1e-9
s.t(500, 285, 'blue: level lines on the floor', BLUE, 14), s.t(500, 30, 'orange: all with one slant', '#b45309', 14)
save(s, 'dr-li-sun.svg')


# tube and ball in steps
def three(name, title, labels, fn, h=230):
    s = Pic(660, h, title)
    for i, lab in enumerate(labels):
        fn(s, i, 110 + 215 * i), s.t(110 + 215 * i, h - 12, lab, INK if i == len(labels) - 1 else GREY, 14)
    save(s, name)


def tube_step(s, i, cx):
    v = View(cx - 28, -80, 480, 190)
    li, y = Sun(.85, 0, -1), 420
    sh = ring3(0, y, 80, 30)
    if i == 2:
        lay(s, cast_shape(v, li, ring3(0, y, 0, 30) + sh)), lit_tube(s, v, 0, y, 0, 30, 80, li, 3)
        return
    tp = [v.pt(*li.cast(q)) for q in sh]
    put(s, ('p', hull(ring(v, 0, y, 0, 30) + ring(v, 0, y, 80, 30))), w=2.8), put(s, P_ring(v, 0, y, 80, 30), w=2.8)
    if i == 0:
        run = lit_tube(Pic(10, 10, 'x'), v, 0, y, 0, 30, 80, li)
        b = max(run, key=lambda b: -math.cos(b))
        assert abs(math.cos(b)) < .01                                               # light from the side: the edge is where the side looks straight at us
        s.line(*v.pt(30 * math.cos(b), y + 30 * math.sin(b), 0), *v.pt(30 * math.cos(b), y + 30 * math.sin(b), 80), ORANGE, 4)
    if i == 1:
        put(s, ('p', tp), color=ORANGE, w=3, fill='none')
        for q in (min(sh, key=lambda q: q[1]), max(sh, key=lambda q: q[1])):
            p, e = v.pt(q[0], q[1], 0), v.pt(*li.cast(q))
            assert abs(p[1] - e[1]) < 1e-9
            if q[1] < y:
                s.line(*p, *e, ORANGE, 2.4)
            else:
                xr = max(k[0] for k in ring(v, 0, y, 0, 30))
                s.line(max(p[0], xr - 1), p[1], *e, ORANGE, 2.4)


three('dr-li-tube.svg', 'A tube in the sun in three steps: the edge between light and dark, a second ellipse on the floor joined to the foot, and the finished tube with its greys', ['1. where dark begins', '2. the top lands here', '3. fill'], tube_step)


def ball_step(s, i, cx):
    v = View(cx - 22, -70, 470, 190)
    li, c, r = Sun(.8, 0, -1), (0, 420, 38), 38
    out, dk, sh, line_ = ball_parts(v, c, r, li)
    if i == 0:
        put(s, ('p', out), w=2.8, fill='none'), put(s, ('l', line_), color=ORANGE, w=4)
    elif i == 1:
        put(s, ('p', sh), color=ORANGE, w=3, fill='none'), put(s, ('p', out), w=2.8), put(s, ('l', line_), color=GREY, w=1.8)
        s.circle(*v.pt(0, 420, 0), 5, RED)
    else:
        lay(s, sh), lit_ball(s, v, c, r, li, 3)
    g0 = v.pt(0, 420, 0)
    assert min(q[0] for q in sh) < g0[0] < max(q[0] for q in sh) and min(q[1] for q in sh) < g0[1] < max(q[1] for q in sh)      # the shadow lies under the point where the ball stands


three('dr-li-ball.svg', 'A ball in the sun in three steps: a curved edge between light and dark, an ellipse on the floor, and the finished ball with its greys', ['1. a curved edge', '2. an ellipse on the floor', '3. fill'], ball_step)


# a cup: inside, the dark side is the one near the light
def cup_inside(s, v, x, y, z, r, h, li, w=2.8, cid='c1'):
    lit_tube(s, v, x, y, z, r, h, li, w)
    rim_ = ring(v, x, y, z + h, r)
    k = -li.d[2] / li.d[0]
    curve = [v.pt(x + r * math.cos(b), y + r * math.sin(b), z + h - k * 2 * r * math.cos(b)) for b in (math.pi / 2 * i / 30 for i in range(31))]
    top_ = [v.pt(x + r * math.cos(b), y + r * math.sin(b), z + h) for b in (math.pi / 2 * i / 30 for i in range(31))]
    s.add(f'<clipPath id="{cid}"><path d="M ' + ' L '.join(f'{a:.1f} {b:.1f}' for a, b in rim_) + ' Z"/></clipPath>')
    put(s, ('p', rim_), w=0, color='none', fill=T3)
    s.add(f'<path clip-path="url(#{cid})" d="M ' + ' L '.join(f'{a:.1f} {b:.1f}' for a, b in top_ + curve[::-1]) + f' Z" fill="{T1}"/>')
    put(s, ('p', rim_), w=w, fill='none')


s = Pic(560, 300, 'An open cup in the sun from the left. Outside, the right side is dark. Inside, the left side is dark and the right side is bright')
v = View(215, -150, 620, 250)
LC = Sun(1.1, 0, -1)
lay(s, cast_shape(v, LC, ring3(0, 420, 0, 45) + ring3(0, 420, 95, 45)))
cup_inside(s, v, 0, 420, 0, 45, 95, LC, 3)
rays(s, 50, 50, 16), s.arr(82, 62, -34, 48, None, '#f59e0b')
s.t(330, 60, 'inside: dark on the left', INK, 14, 'start'), s.t(330, 82, 'outside: dark on the right', INK, 14, 'start')
save(s, 'dr-li-cup.svg')


# the stall
def in_poly(p, poly):
    c = False
    for (x1, y1), (x2, y2) in zip(poly, poly[1:] + poly[:1]):
        if (y1 > p[1]) != (y2 > p[1]) and p[0] < (x2 - x1) * (p[1] - y1) / (y2 - y1) + x1:
            c = not c
    return c


NOON, UX, UY = Sun(.4, -.1, -1), 20, 545 + BACK
CAN = ring3(UX, UY, SHADE_H, 105) + [(UX, UY, SHADE_H + 48)]
shade_at = lambda h: hull([NOON.cast(p, h)[:2] for p in CAN])  # noqa: E731    the shade of the umbrella on the level h, in cm
clips = [0]


def shaded_top(s, v, poly, z, w):
    """A level surface: white, with the shade of the umbrella on the part it reaches."""
    clips[0] += 1
    put(s, ('p', poly), color='none', w=0, fill=T1)
    if PENCIL[0]:
        sh = [v.pt(*q, z) for q in shade_at(z)]
        pencil(s, lambda x, y: TONE[T3] if in_poly((x, y), poly) and in_poly((x, y), sh) else 0, box_of(poly))
        put(s, ('p', poly), w=w, fill='none')
        return
    s.add(f'<clipPath id="t{clips[0]}"><path d="M ' + ' L '.join(f'{a:.1f} {b:.1f}' for a, b in poly) + ' Z"/></clipPath>')
    s.add(f'<path clip-path="url(#t{clips[0]})" d="M ' + ' L '.join('{:.1f} {:.1f}'.format(*v.pt(*q, z)) for q in shade_at(z)) + f' Z" fill="{T3}"/>')
    put(s, ('p', poly), w=w, fill='none')


def lit_furniture(s, v, top, legs, a, x, y, w=2.4):
    solids = sorted((turned(box_faces(*q), a, x, y) for q in legs), key=lambda fs: -sum(q[1] for f in fs for q in f))
    for fs in solids + [turned(box_faces(*top), a, x, y)]:
        m_ = [sum(q[i] for f in fs for q in f) / 24 for i in range(3)]
        lit_solid(s, v, fs, NOON, w, dark=in_poly(m_[:2], shade_at(m_[2])))
    z = top[2] + top[3][2]
    shaded_top(s, v, [v.pt(*q) for q in turned([[(i * top[0] / 2, j * top[1] / 2, z) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]], a, x, y)[0]], z, w)


def lit_stool(s, v, x, y, a, w=2.4):
    legs = sorted((turned(box_faces(4, 4, STOOL - 5, (9.5 * i, 9.5 * j, 0)), a, x, y) for i in (-1, 1) for j in (-1, 1)), key=lambda fs: -sum(q[1] for f in fs for q in f))
    for fs in legs:
        lit_solid(s, v, fs, NOON, w * .8)
    lit_tube(s, v, x, y, STOOL - 5, 17, 5, NOON, w)


def stall(s, v, flat):
    """flat = False draws the outlines of the shadows only."""
    fl = [[v.pt(*q, 0) for q in shade_at(0)]]
    for kind, a, x, y in ((TABLE_, 35, 20, 480 + BACK), (BENCH_, 14, 225, 690 + BACK)):
        fl += [cast_shape(v, NOON, [q for f in turned(box_faces(*b_), a, x, y) for q in f]) for b_ in (kind[0], *kind[1])]
    ST = ((-230, 520 + BACK, 45), (-125, 365 + BACK, 50), (175, 390 + BACK, 30))
    for x, y, a in ST:
        assert not in_poly((x, y), shade_at(0))
        fl += [cast_shape(v, NOON, ring3(x, y, STOOL, 17) + ring3(x, y, STOOL - 5, 17))] + [cast_shape(v, NOON, [q for f in turned(box_faces(4, 4, STOOL - 5, (9.5 * i, 9.5 * j, 0)), a, x, y) for q in f]) for i in (-1, 1) for j in (-1, 1)]
    if flat:
        if PENCIL[0]:                                  # one layer of strokes for all the shadows together
            bs = [(box_of(p), p) for p in fl]
            pencil(s, lambda x, y: TONE[T4] if any(b[0] <= x <= b[2] and b[1] <= y <= b[3] and in_poly((x, y), p) for b, p in bs) else 0, box_of([q for p in fl for q in p]))
        for p in fl if not PENCIL[0] else ():
            lay(s, p)
    else:
        for p in (fl[0], fl[1], fl[6], *fl[11::5]):
            put(s, ('p', p), color=ORANGE, w=2.4, fill='#ffedd5')
    um, pole = shade(v, UX, UY)
    if not flat:
        draw(s, furniture(v, *BENCH_, 14, 225, 690 + BACK), w=2.2), draw(s, round_stool(v, *ST[0]), w=2.2), put(s, pole, w=2), draw(s, furniture(v, *TABLE_, 35, 20, 480 + BACK), w=2.4)
    else:
        lit_furniture(s, v, *BENCH_, 14, 225, 690 + BACK), lit_stool(s, v, *ST[0]), put(s, pole, w=2, fill=T2), lit_furniture(s, v, *TABLE_, 35, 20, 480 + BACK)
    for (u, w_), prof in sorted((((30, 14), [(14, 0), (17, 3), (17, 20)]), ((-8, -16), [(9, 0), (14, 2)]), ((-42, 8), [(9, 0), (14, 2)]), ((32, -21), [(5, 0), (9, 4), (11, 9)])), key=lambda q: -on(*q[0])[1]):
        x, y = on(u, w_)
        body, mouth = crock(v, x, y, TABLE_H, prof)
        z = TABLE_H + prof[-1][1]
        inside = in_poly((x, y), shade_at(z))
        shadows.append(inside)
        if flat:
            put(s, body, w=2, fill=T3 if inside else T1, round_=True), shaded_top(s, v, mouth[1], z, 2)
        else:
            put(s, body, w=2), put(s, mouth, w=2)
    draw(s, um[:1], w=2.6), put(s, um[1], w=2.6, fill=T3 if flat else '#ffffff'), draw(s, um[2:], w=2.2)
    for q in ST[1:]:
        lit_stool(s, v, *q) if flat else draw(s, round_stool(v, *q), w=2.2)


for flat, name, ttl in ((False, 'dr-li-stall-map.svg', 'The stall with the outlines of its shadows: a big ellipse under the umbrella, moved to the right, and small shadows right of the stools and the bench'),
                        (True, 'dr-li-stall.svg', 'The stall in flat greys: the umbrella throws a big shadow on the floor and over most of the table, and the stools stand in the sun with short shadows')):
    shadows = []
    s = Pic(660, 470, ttl)
    v = View(320, 170, 960, EYES)
    if not flat:
        s.line(15, 170, 645, 170, GREY, 1.4)
    stall(s, v, flat)
    rays(s, 60, 55, 18)
    save(s, name)
print('pot, bowl and plates in the shade of the umbrella:', shadows)

# right and wrong
s = Pic(660, 250, 'Three mistakes: a shadow that does not touch the box, two shadows that point different ways, and a shadow on the side of the light')
li, li2 = Sun(.8, 0, -1), Sun(-.8, 0, -1)
for i, lab in enumerate(('it floats', 'two suns', 'towards the light')):
    v = View(95 + 215 * i, -90, 480, 200)
    if i == 1:
        for x, l_ in ((-38, li2), (22, li)):
            F = turned(box_faces(34, 34, 40), 38, x, 430)
            lay(s, cast_shape(v, l_, [q for f in F for q in f]))
        for x in (-38, 22):
            lit_solid(s, v, turned(box_faces(34, 34, 40), 38, x, 430), li, 2.6)
    else:
        F = turned(box_faces(52, 52, 52), 38, 0, 430)
        lay(s, cast_shape(v, li2 if i == 2 else li, [q for f in F for q in f]), x=22 if i == 0 else 0, y=34 if i == 0 else 0)
        lit_solid(s, v, F, li, 2.8)
    s.t(105 + 215 * i, 236, lab, RED, 15)
save(s, 'dr-li-wrong.svg')

# questions and answers
s = Pic(560, 360, 'A box whose shadow falls to the left and towards us. Three places for the lamp are marked A, B and C')
v = View(290, 2, 560, 190)
LQ = Lamp(95, 480, 150)
F = turned(box_faces(62, 62, 62), 38, 0, 420)
lay(s, cast_shape(v, LQ, [q for f in F for q in f])), lit_solid(s, v, F, LQ, 3)
for k, p in (('A', (-95, 420, 150)), ('B', (0, 430, 172)), ('C', LQ.p)):
    x, y = v.pt(*p)
    s.circle(x, y, 15, '#fbbf24'), s.t(x, y + 6, k, INK, 16)
save(s, 'dr-li-q.svg')

s = Pic(520, 270, 'Answer: a tube with the light from the right: its left side is dark, and the shadow falls to the left')
v = View(300, -100, 600, 210)
LT = Sun(-.9, 0, -1)
lay(s, cast_shape(v, LT, ring3(0, 420, 0, 38) + ring3(0, 420, 90, 38))), lit_tube(s, v, 0, 420, 0, 38, 90, LT, 3)
rays(s, 470, 45, 16)
save(s, 'dr-ans-li-tube.svg')

s = Pic(620, 250, 'Answer: a box in the light of a low sun from the left, with a long shadow to the right')
v = View(170, -90, 560, 200)
LL = Sun(2.4, 0, -1)
F = turned(box_faces(62, 62, 62), 40, 0, 430)
lay(s, cast_shape(v, LL, [q for f in F for q in f])), lit_solid(s, v, F, LL, 3)
rays(s, 40, 80, 15)
save(s, 'dr-ans-li-low.svg')


# ==== lesson 11: shading. A grey is many thin strokes: where it is darker, more of them are drawn
TONE = {T2: .3, T3: .58, T4: .86}
RANK = [(int(f'{k:03b}'[::-1], 2) + .5) / 8 for k in range(8)]          # 1/16, 9/16, 5/16 ...: at a grey of 0.5 every second stroke is left
assert sum(q < .5 for q in RANK) == 4 and sorted(RANK) == [(k + .5) / 8 for k in range(8)]
LEAD = '#3f4a57'


def box_of(poly):
    return min(p[0] for p in poly), min(p[1] for p in poly), max(p[0] for p in poly), max(p[1] for p in poly)


def one_stroke(pts):
    x, y = pts[0]
    out = f'M{x:.1f} {y:.1f}'
    for a, b in pts[1:]:
        out += f'l{a - x:.1f} {b - y:.1f}'
        x, y = x + round(a - x, 1), y + round(b - y, 1)
    return out


def layer(dark, box, ang, pitch, w=1.0, op=.62, color=LEAD, ds=2.5, shake=.45):
    """Parallel strokes at one angle. dark(x, y) from 0 to 1 decides at every place how many of them are drawn."""
    if not wanted():
        return ''
    ux, uy = math.cos(math.radians(ang)), -math.sin(math.radians(ang))
    nx, ny = -uy, ux
    cs = [(box[i], box[j]) for i in (0, 2) for j in (1, 3)]
    S_, N_ = [x * ux + y * uy for x, y in cs], [x * nx + y * ny for x, y in cs]
    d = []
    for k in range(math.floor(min(N_) / pitch), math.ceil(max(N_) / pitch) + 1):
        rr = random.Random(k * 7919 + int(ang * 10))
        thr, off, ph = RANK[k % 8] + rr.uniform(-.05, .05), k * pitch + rr.uniform(-.16, .16) * pitch, rr.uniform(0, 6)
        run = []
        for i in range(math.floor(min(S_) / ds), math.ceil(max(S_) / ds) + 2):
            t_ = i * ds
            o = off + shake * math.sin(t_ / 19 + ph)
            x, y = t_ * ux + o * nx, t_ * uy + o * ny
            if dark(x, y) > thr:
                run.append((x, y))
            else:
                if len(run) > 1:
                    d.append(one_stroke(run[:-1][::6] + run[-1:]))
                run = []
    return f'<path d="{"".join(d)}" fill="none" stroke="{color}" stroke-width="{w}" stroke-opacity="{op}" stroke-linecap="round"/>'


def pencil(s, dark, box, angs=(56, 38, 20), pitch=1.9, w=1.1, op=.4):
    for a in angs:
        s.add(layer(dark, box, a, pitch, w, op))


def pencil_poly(s, poly, tone, round_=False):
    """White paper first, and then the strokes. A round thing gets darker away from the light."""
    s.add('<path d="M ' + ' L '.join(f'{x:.1f} {y:.1f}' for x, y in poly) + ' Z" fill="#ffffff"/>')
    b = box_of(poly)
    q = (lambda x: min(1, TONE[tone] - .25 + .5 * (x - b[0]) / (b[2] - b[0]))) if round_ else (lambda x: TONE[tone])
    pencil(s, lambda x, y: q(x) if in_poly((x, y), poly) else 0, b)


def grey_of(nl, best):
    """How dark a place is. nl: how much it faces the light, best: the most that any place of this thing does. Behind the edge the floor throws a little light back."""
    return .78 * (1 - nl / best) ** 1.15 if nl > 0 else .78 + .3 * nl


near_ = lambda a, b: abs(a - b) < 1e-9  # noqa: E731
assert near_(grey_of(.6, .6), 0) and near_(grey_of(0, .6), .78) and grey_of(-.5, .6) < grey_of(0, .6)


def eye_ray(v, x, y):
    return (x - v.cx) / v.f, 1, (v.hy - y) / v.f


def tube_dark(v, x0, y0, z, r, h, li):
    side, top = hull(ring(v, x0, y0, z, r) + ring(v, x0, y0, z + h, r)), ring(v, x0, y0, z + h, r)
    best = math.hypot(li.d[0], li.d[1])

    def dark(x, y):
        if not in_poly((x, y), side) or in_poly((x, y), top):
            return 0
        d = eye_ray(v, x, y)
        a, b, c = d[0] ** 2 + 1, -(d[0] * x0 + y0), x0 ** 2 + y0 ** 2 - r * r
        t_ = (-b - math.sqrt(max(0, b * b - a * c))) / a
        n = ((d[0] * t_ - x0) / r, (t_ - y0) / r, 0)
        return grey_of(dotp(n, li.to(None)), best)
    return dark, side, top


def ball_dark(v, c, r, li):
    out = ball_parts(v, c, r, li)[0]

    def dark(x, y):
        if not in_poly((x, y), out):
            return 0
        d = eye_ray(v, x, y)
        m_ = sub((0, 0, v.eye), c)
        a, b, q = dotp(d, d), dotp(d, m_), dotp(m_, m_) - r * r
        t_ = (-b - math.sqrt(max(0, b * b - a * q))) / a
        n = tuple((d[i] * t_ + m_[i]) / r for i in range(3))
        return grey_of(dotp(n, li.to(None)), 1)
    return dark, out


def shadow_dark(poly, start, reach, hi=.95, lo=.6):
    """The shadow on the floor: darkest where the thing stands, a little lighter further out."""
    return lambda x, y: (hi - (hi - lo) * min(1, math.dist((x, y), start) / reach)) if in_poly((x, y), poly) else 0


def soft_tube(s, v, x, y, r, h, li, cap=1, shadow=True, w=1.4, **kw):
    dark, side, top = tube_dark(v, x, y, 0, r, h, li)
    if shadow:
        sh = cast_shape(v, li, ring3(x, y, 0, r) + ring3(x, y, h, r))
        pencil(s, shadow_dark(sh, v.pt(x, y), 130), box_of(sh))
        s.add('<path d="M ' + ' L '.join(f'{a:.1f} {b:.1f}' for a, b in side) + ' Z" fill="#ffffff"/>')
    pencil(s, lambda a, b: min(cap, dark(a, b)), box_of(side), **kw)
    put(s, ('p', side), w=w, fill='none', color=LEAD), put(s, ('p', top), w=w, fill='#ffffff', color=LEAD)


def soft_ball(s, v, c, r, li, cap=1, shadow=True, w=1.4, **kw):
    dark, out = ball_dark(v, c, r, li)
    if shadow:
        sh = ball_parts(v, c, r, li)[2]
        pencil(s, shadow_dark(sh, v.pt(c[0], c[1]), 110), box_of(sh))
        s.add('<path d="M ' + ' L '.join(f'{a:.1f} {b:.1f}' for a, b in out) + ' Z" fill="#ffffff"/>')
    pencil(s, lambda a, b: min(cap, dark(a, b)), box_of(out), **kw)
    put(s, ('p', out), w=w, fill='none', color=LEAD)


def soft_box(s, v, faces, li, w=1.4):
    pts = [q for f in faces for q in f]
    sh = cast_shape(v, li, pts)
    fl = [v.pt(*q) for q in pts if q[2] == 0]
    pencil(s, shadow_dark(sh, (sum(a for a, _ in fl) / len(fl), sum(b for _, b in fl) / len(fl)), 150), box_of(sh))
    for c, p in lit_solid(Pic(10, 10, 'x'), v, faces, li):
        b = box_of(p)
        s.add('<path d="M ' + ' L '.join(f'{x:.1f} {y:.1f}' for x, y in p) + ' Z" fill="#ffffff"/>')
        g = {T1: 0, T2: .32, T3: .72}[c]
        pencil(s, lambda x, y: g - (.14 * (y - b[1]) / (b[3] - b[1]) if g > .5 else 0) if in_poly((x, y), p) else 0, b)
        put(s, ('p', p), w=w, fill='none', color=LEAD)


inside = lambda x0, y0, x1, y1, g: (lambda x, y: g(x, y) if x0 <= x <= x1 and y0 <= y <= y1 else 0)  # noqa: E731

# five greys
s = Pic(640, 175, 'Five boxes from white to very dark, drawn with pencil strokes and numbered 1 to 5')
GREYS = [0, .25, .5, .75, 1]
for i, g in enumerate(GREYS):
    x = 20 + 122 * i
    pencil(s, inside(x, 20, x + 112, 130, lambda *_: g), (x, 20, x + 112, 130))
    s.rect(x, 20, 112, 110, 'none', LEAD, 1.4), s.t(x + 56, 160, str(i + 1), INK, 20)
save(s, 'dr-sh-greys.svg')

# a fade in three layers
s = Pic(640, 330, 'A fade in three layers. First a light grey that thins out to the right, then a second layer over the darker part, then a third at the dark end')
for i, (cap, lab) in enumerate(((.25, '1. one light layer, thinning out'), (.55, '2. a second one, not so far'), (1, '3. a third one at the dark end'))):
    y = 15 + 105 * i
    pencil(s, inside(20, y, 620, y + 66, lambda x, _: min(cap, 1.02 * (1 - (x - 20) / 600))), (20, y, 620, y + 66))
    s.t(320, y + 88, lab, INK, 15)
save(s, 'dr-sh-fade.svg')

# hatching and cross-hatching
s = Pic(640, 400, 'Hatching: lines far apart, closer and very close. Cross-hatching: one direction, two directions and three directions')
full = lambda *_: 1  # noqa: E731
for j, row in enumerate((((13, (45,), 'far apart'), (7, (45,), 'closer'), (3.6, (45,), 'very close')), ((8, (45,), 'one direction'), (8, (45, -45), 'two'), (8, (45, -45, 0), 'three')))):
    for i, (p_, angs, lab) in enumerate(row):
        x, y = 20 + 207 * i, 15 + 195 * j
        for a in angs:
            s.add(layer(inside(x, y, x + 186, y + 140, full), (x, y, x + 186, y + 140), a, p_, 1.5, .85, shake=.7))
        s.t(x + 93, y + 166, lab, INK, 15)
save(s, 'dr-sh-hatch.svg')

# flat and soft
SL = Sun(.85, .1, -1)
s = Pic(640, 250, 'Two tins. The left one has a hard line between white and grey. On the right one the grey fades')
v = View(125, -110, 560, 200)
lay(s, cast_shape(v, SL, ring3(0, 420, 0, 38) + ring3(0, 420, 90, 38))), lit_tube(s, v, 0, 420, 0, 38, 90, SL, 2.6)
v = View(430, -110, 560, 200)
soft_tube(s, v, 0, 420, 38, 90, SL)
s.t(150, 240, 'flat', GREY, 15), s.t(455, 240, 'soft', INK, 15)
save(s, 'dr-sh-soft.svg')

# the box, the tin and the ball
s = Pic(640, 260, 'A box in pencil greys: the top is white, the left side light, the right side dark, and the shadow on the floor darkest at the foot of the box')
v = View(290, -80, 560, 170)
soft_box(s, v, turned(box_faces(100, 100, 85), 40, 0, 400), LB)
save(s, 'dr-sh-box.svg')


def tin_step(s, i, cx):
    v = View(cx - 28, -80, 480, 190)
    soft_tube(s, v, 0, 420, 33, 84, SL, (.28, .55, 1)[i], i == 2)


def ball_soft_step(s, i, cx):
    v = View(cx - 22, -70, 500, 190)
    soft_ball(s, v, (0, 420, 41), 41, SL, (.28, .55, 1)[i], i == 2)


three('dr-sh-tin.svg', 'A tin in three layers: a light grey that thins out towards the light, a second layer, and the darkest band with the shadow', ['1. light, thinning out', '2. a second layer', '3. darkest band, shadow'], tin_step)
three('dr-sh-ball.svg', 'A ball in three layers: a light grey, a second layer in the shape of a moon, and the darkest band with the shadow', ['1. light, thinning out', '2. a second layer', '3. darkest band, shadow'], ball_soft_step)

# where the darkest place is
s = Pic(640, 290, 'A big ball. The bright spot faces the light, the darkest band is not at the edge, and near the edge it gets a little lighter again')
v = View(270, -70, 640, 190)
c_, r_ = (0, 420, 62), 62
soft_ball(s, v, c_, r_, SL)
dk_, out_ = ball_dark(v, c_, r_, SL)
b_ = box_of(out_)
ym = (b_[1] + b_[3]) / 2 + 22
line_x = [(dk_(x, ym), x) for x in range(int(b_[0]) + 2, int(b_[2]))]
core, last_ = max(line_x), max((q for q in line_x if q[0] > 0), key=lambda q: q[1])
assert core[1] < last_[1] - 8 and core[0] > last_[0] + .03                   # the darkest place lies inside the edge
hot = min((dk_(x, y), x, y) for x in range(int(b_[0]) + 4, int(b_[2]), 3) for y in range(int(b_[1]) + 4, int(b_[3]), 3) if in_poly((x, y), out_))
for (x, y), (tx, ty), lab, an in (((hot[1], hot[2]), (118, 60), 'faces the light: paper', 'middle'), ((core[1], ym), (520, 40), 'the darkest band', 'middle'), ((last_[1] - 3, ym + 8), (540, 120), 'a little lighter again', 'middle')):
    s.line(*((200, ty - 4) if tx < 200 else (tx - 20, ty + 8)), x, y, ORANGE, 2), s.circle(x, y, 4, ORANGE), s.t(tx, ty, lab, INK, 15, an)
save(s, 'dr-sh-band.svg')

# strokes that go round the thing
def curves(s, v, rows_, li, best, w=1.3):
    d = []
    for k, (pts, nrm) in enumerate(rows_):
        thr, run = RANK[k % 8], []
        for p, n in zip(pts + [None], nrm + [None]):
            ok = p is not None and dotp(n, sub((0, 0, v.eye), p)) > 0 and grey_of(dotp(n, li.to(None)), best) * 1.05 > thr
            if ok:
                run.append(v.pt(*p))
            else:
                if len(run) > 2:
                    d.append(one_stroke(run))
                run = []
    s.add(f'<path d="{"".join(d)}" fill="none" stroke="{LEAD}" stroke-width="{w}" stroke-opacity=".8" stroke-linecap="round"/>')


s = Pic(640, 250, 'Two tins and a ball. On the first tin the strokes are straight and slanted. On the second they bend round the tin, and on the ball they bend round the ball')
v = View(85, -90, 520, 200)
dk_, side, top = tube_dark(v, 0, 420, 0, 40, 96, SL)
s.add(layer(dk_, box_of(side), 45, 3.4, 1.3, .8)), put(s, ('p', side), w=1.6, fill='none', color=LEAD), put(s, ('p', top), w=1.6, color=LEAD)
v = View(300, -90, 520, 200)
dk_, side, top = tube_dark(v, 0, 420, 0, 40, 96, SL)
AZ = [math.pi + math.pi * i / 60 for i in range(61)]
curves(s, v, [([(40 * math.cos(b), 420 + 40 * math.sin(b), 96 * k / 40) for b in AZ], [(math.cos(b), math.sin(b), 0) for b in AZ]) for k in range(1, 40)], SL, math.hypot(*SL.d[:2]))
put(s, ('p', side), w=1.6, fill='none', color=LEAD), put(s, ('p', top), w=1.6, color=LEAD)
v = View(525, -80, 520, 200)
c_, r_, L_ = (0, 420, 48), 48, SL.to(None)
rows_ = []
for k in range(1, 46):
    a = math.pi * k / 46
    cc = tuple(c_[i] + r_ * math.cos(a) * L_[i] for i in range(3))
    pts = around(cc, r_ * math.sin(a), L_, 120)
    far_ = next((i for i, p in enumerate(pts) if dotp(sub(p, c_), sub((0, 0, v.eye), p)) <= 0), 0)
    pts = pts[far_:] + pts[:far_]
    rows_.append((pts, [tuple(q / r_ for q in sub(p, c_)) for p in pts]))
curves(s, v, rows_, SL, 1)
put(s, ('p', ball_parts(v, c_, r_, SL)[0]), w=1.6, fill='none', color=LEAD)
for x, lab, c in ((85, 'straight strokes', GREY), (300, 'round the tin', INK), (525, 'round the ball', INK)):
    s.t(x, 238, lab, c, 15)
save(s, 'dr-sh-round.svg')

# the stall in pencil
PENCIL[0], shadows = True, []
s = Pic(660, 470, 'The stall in pencil strokes: a dark floor under the umbrella, a grey underside, the table top half in the shade, and pots that get darker away from the light')
stall(s, View(320, 170, 960, EYES), True)
save(s, 'dr-sh-stall.svg')
PENCIL[0] = False

# mistakes
s = Pic(640, 230, 'Three mistakes: strokes in every direction, one grey all over the ball, and a thick black line round the ball')
rr = random.Random(5)
for i, lab in enumerate(('scribbled', 'one grey all over', 'a black outline')):
    v = View(105 + 215 * i, -84, 560, 190)
    c_, r_ = (0, 420, 44), 44
    dk_, out_ = ball_dark(v, c_, r_, SL)
    if i == 0:
        b_ = box_of(out_)
        d = []
        for _ in range(170):
            x, y, a, n_ = rr.uniform(b_[0], b_[2]), rr.uniform(b_[1], b_[3]), rr.uniform(0, 3.14), rr.uniform(6, 16)
            if dk_(x, y) > .25:
                d.append(one_stroke([(x - n_ * math.cos(a), y - n_ * math.sin(a)), (x + 3, y - 3), (x + n_ * math.cos(a), y + n_ * math.sin(a))]))
        s.add(f'<path d="{"".join(d)}" fill="none" stroke="{LEAD}" stroke-width="1.4" stroke-opacity=".8"/>'), put(s, ('p', out_), w=1.4, fill='none', color=LEAD)
    elif i == 1:
        pencil(s, lambda x, y: .5 if in_poly((x, y), out_) else 0, box_of(out_)), put(s, ('p', out_), w=1.4, fill='none', color=LEAD)
    else:
        soft_ball(s, v, c_, r_, SL, shadow=False, w=6)
    s.t(105 + 215 * i, 215, lab, RED, 15)
save(s, 'dr-sh-wrong.svg')

# questions and answers
SR_ = Sun(-.85, .1, -1)
s = Pic(640, 220, 'Three balls called A, B and C. A is dark on the right, B is grey all over, and C is dark on the left')
for i, lab in enumerate('ABC'):
    v = View(105 + 215 * i, -84, 560, 190)
    c_, r_ = (0, 420, 44), 44
    if i == 1:
        out_ = ball_dark(v, c_, r_, SL)[1]
        pencil(s, lambda x, y: .5 if in_poly((x, y), out_) else 0, box_of(out_)), put(s, ('p', out_), w=1.4, fill='none', color=LEAD)
    else:
        soft_ball(s, v, c_, r_, SL if i == 0 else SR_, shadow=False)
    s.t(105 + 215 * i, 208, lab, INK, 20)
save(s, 'dr-sh-q1.svg')
s = Pic(640, 200, 'Three boxes called A, B and C. A has close lines in one direction, B has wide lines in one direction, C has close lines in two directions')
for i, (p_, angs) in enumerate(((6, (45,)), (12, (45,)), (6, (45, -45)))):
    x = 20 + 207 * i
    for a in angs:
        s.add(layer(inside(x, 15, x + 186, 150, full), (x, 15, x + 186, 150), a, p_, 1.5, .85, shake=.7))
    s.t(x + 93, 184, 'ABC'[i], INK, 20)
save(s, 'dr-sh-q2.svg')
s = Pic(520, 260, 'Answer: a tin with the light from the right. It is darkest left of the middle, a little lighter at the left edge, and its shadow falls to the left')
soft_tube(s, View(310, -100, 600, 210), 0, 420, 38, 90, SR_)
save(s, 'dr-ans-sh-tin.svg')
s = Pic(640, 130, 'Answer: a strip that fades evenly from dark on the left to white on the right')
pencil(s, inside(20, 20, 620, 100, lambda x, _: 1.02 * (1 - (x - 20) / 600)), (20, 20, 620, 100))
s.rect(20, 20, 600, 80, 'none', LEAD, 1.2)
save(s, 'dr-ans-sh-fade.svg')


# ==== lesson 12: surfaces. The same strokes, laid in another way: jumps for metal, grain for wood, folds for cloth, soft fades for skin
NOW[0] = 'su'
METAL = [(0, .62), (.05, .12), (.15, 0), (.3, .95), (.42, .4), (.5, 0), (.67, .1), (.75, 1), (.87, .5), (.95, .14)]      # from left to right: where each band starts, and its grey
assert max(abs(b - a) for (_, a), (_, b) in zip(METAL, METAL[1:])) == .95                         # a jump from white straight to nearly black
VL = unit((-.62, .45, .75))                                                                          # towards the light, for things drawn flat: left, up, and out of the paper


def bands(u, stops=METAL, soft=.012):
    """Hard bands: the grey holds until the next stop, and the change takes hardly any room."""
    g = stops[0][1]
    for (a, _), (b, q) in zip(stops, stops[1:]):
        g += (q - g) * min(1, max(0, (u - b) / soft + .5))
    return g


assert abs(bands(.2)) < .01 and bands(.35) > .9 and abs(bands(.58)) < .01


def white(s, poly):
    s.add('<path d="M ' + ' L '.join(f'{x:.1f} {y:.1f}' for x, y in poly) + ' Z" fill="#ffffff"/>')


def edge(s, poly, w=1.4, closed=True):
    put(s, ('p' if closed else 'l', poly), w=w, fill='none', color=LEAD)


def metal_tube(s, v, x, y, z, r, h, li, cap=1, shadow=True, w=1.4, mouth=False):
    a, b = ring(v, x, y, z, r), ring(v, x, y, z + h, r)
    side = hull(a + b)
    if shadow:
        sh = cast_shape(v, li, ring3(x, y, z, r) + ring3(x, y, z + h, r), z)
        pencil(s, shadow_dark(sh, v.pt(x, y, z), 130), box_of(sh))
    white(s, side)
    q = box_of(side)
    pencil(s, lambda px, py: min(cap, bands((px - q[0]) / (q[2] - q[0]))) if in_poly((px, py), side) and not in_poly((px, py), b) else 0, q)
    if mouth:
        m = box_of(b)
        pencil(s, lambda px, py: min(cap, .95 - .5 * (px - m[0]) / (m[2] - m[0])) if in_poly((px, py), b) else 0, m)
    edge(s, side, w), edge(s, b, w)


s = Pic(640, 250, 'Two tins of the same size in the same light. The left one is dull and fades softly. The right one is shiny: white stripes stand straight beside nearly black ones')
soft_tube(s, View(125, -110, 560, 200), 0, 420, 38, 90, SL)
metal_tube(s, View(430, -110, 560, 200), 0, 420, 0, 38, 90, SL)
s.t(150, 240, 'dull', GREY, 15), s.t(455, 240, 'shiny', INK, 15)
save(s, 'dr-su-tins.svg')

s = Pic(640, 235, 'Two strips. Above, a slow fade from dark to white. Below, bands with hard edges: grey, white, nearly black, grey, white, black')
pencil(s, inside(20, 15, 620, 85, lambda x, _: 1.02 * (1 - (x - 20) / 600)), (20, 15, 620, 85)), s.rect(20, 15, 600, 70, 'none', LEAD, 1.2)
pencil(s, inside(20, 125, 620, 195, lambda x, _: bands((x - 20) / 600)), (20, 125, 620, 195)), s.rect(20, 125, 600, 70, 'none', LEAD, 1.2)
s.t(320, 106, 'dull: the grey fades', INK, 15), s.t(320, 218, 'shiny: the grey jumps', INK, 15)
save(s, 'dr-su-jumps.svg')


def metal_step(s, i, cx):
    v = View(cx - (0 if i < 2 else 22), -80, 480, 190)
    if i == 0:
        a, b = ring(v, 0, 420, 0, 33), ring(v, 0, 420, 84, 33)
        side = hull(a + b)
        q = box_of(side)
        for u, _ in METAL[1:]:
            x = q[0] + u * (q[2] - q[0])
            ys = [y for y in range(int(q[1]), int(q[3]) + 1) if in_poly((x, y), side) and not in_poly((x, y), b)]
            s.line(x, ys[0], x, ys[-1], ORANGE, 1.4)
        edge(s, side), edge(s, b)
    else:
        metal_tube(s, v, 0, 420, 0, 33, 84, SL, (0, .42, 1)[i], i == 2)


three('dr-su-metal.svg', 'A shiny tin in three steps: thin lines for the edges of the bands, then the greys, then the blacks and the shadow', ['1. edges of the bands', '2. the greys', '3. the blacks'], metal_step)


def grain(s, M, L, W, n, knots=(), seed=1, w=1.1, op=.8, fine=True):
    """Wood: n long lines on a board of L by W. They bend round the knots (place along, place across, size). M takes a place on the board to the picture."""
    rr, d, dd = random.Random(seed), [], []
    for k in range(n):
        q0, ph, big = (k + .5 + rr.uniform(-.3, .3)) / n * W, rr.uniform(0, 6), k % 4 == 1
        cuts = [] if big else sorted(rr.uniform(0, L) for _ in range(2 * rr.randint(1, 2)))
        run = []
        for i in range(81):
            u = L * i / 80
            q = q0 + W * .012 * math.sin(u / L * 5 + ph)
            for ku, kq, r in knots:
                e = q0 - kq
                q += (1 if e > 0 else -1) * r * math.exp(-((u - ku) / (2.3 * r)) ** 2) * math.exp(-abs(e) / (2.2 * r))
            gone = any(a < u < a + L * .07 for a in cuts) if fine else False
            if 0 < q < W and not gone:
                run.append(M(u, q))
            elif len(run) > 2:
                (dd if big else d).append(one_stroke(run))
                run = []
        if len(run) > 2:
            (dd if big else d).append(one_stroke(run))
    for ku, kq, r in knots:
        for f in (.85, .55):
            pts = [M(ku + 1.35 * f * r * math.cos(a / 12 * math.pi), kq + f * r * math.sin(a / 12 * math.pi)) for a in range(25)]
            dd.append(one_stroke(pts))
        white_ = [M(ku + .45 * r * math.cos(a / 12 * math.pi), kq + .32 * r * math.sin(a / 12 * math.pi)) for a in range(24)]
        pencil(s, lambda x, y: .95 if in_poly((x, y), white_) else 0, box_of(white_), pitch=1.5)
    s.add(f'<path d="{"".join(d)}" fill="none" stroke="{LEAD}" stroke-width="{w}" stroke-opacity="{op * .75}" stroke-linecap="round"/>')
    s.add(f'<path d="{"".join(dd)}" fill="none" stroke="{LEAD}" stroke-width="{w * 1.7}" stroke-opacity="{op}" stroke-linecap="round"/>')


def wood_step(s, i, cx, y0=30):
    x0 = cx - 92
    s.add(layer(inside(x0, y0, x0 + 184, y0 + 140, lambda x, y: .22), (x0, y0, x0 + 184, y0 + 140), 0, 2.4, 1, .45))
    if i:
        for j, kn in enumerate(([(120, 34, 13)], [(45, 40, 9)])):
            grain(s, lambda u, q: (x0 + u, y0 + 71 * j + q), 184, 69, 13, kn, 3 + j, fine=i == 2)
    if i == 2:
        pencil(s, inside(x0, y0 + 68, x0 + 184, y0 + 72.5, lambda *_: 1), (x0, y0 + 67, x0 + 184, y0 + 74), pitch=1.3)
        s.add(layer(inside(x0, y0 + 72, x0 + 184, y0 + 81, lambda x, y: .8 - (y - y0 - 72) / 12), (x0, y0 + 72, x0 + 184, y0 + 82), 0, 1.6, 1, .5))
    s.rect(x0, y0, 184, 140, 'none', LEAD, 1.4)
    if i == 0:
        s.line(x0, y0 + 70, x0 + 184, y0 + 70, LEAD, 1.4)


three('dr-su-wood.svg', 'Two boards in three steps: a light grey laid along the wood, then long lines that bend round a knot, then broken lines and a dark gap between the boards', ['1. a light grey, lengthwise', '2. lines round a knot', '3. the dark gap'], wood_step)


def slope_grey(sx, sy=0):
    """The grey of cloth that rises sx to the right and sy upwards, with the light from the left and above."""
    n = unit((-sx, -sy, 1))
    return max(0, grey_of(dotp(n, VL), 1) * 1.25 - .1)


assert slope_grey(-.9) > slope_grey(0) > slope_grey(.6)          # falling to the right is away from the light


def cloth(s, kind, cx, y0, i=2, W=86, H=150, seed=0):
    """A piece of cloth. kind: 'nail' (folds spread like a fan), 'two' (they hang like smiles), 'edge' (they fall straight down)."""
    if kind == 'nail':
        hem = lambda t_: y0 + H - 14 * t_ * t_ + 6 * math.sin(11 * t_ + .6)  # noqa: E731
        T = lambda x, y: (x - cx) / (8 + (y - y0) * .55)  # noqa: E731
        f = lambda x, y: 1.25 * math.cos(11 * T(x, y) + .6 + .5 * math.sin(3 * T(x, y))) * min(1, .35 + (y - y0) / 60)  # noqa: E731
        ts = [k / 24 - 1 for k in range(49)]
        out = [(cx - 8, y0)] + [(cx + t_ * (8 + (hem(t_) - y0) * .55), hem(t_)) for t_ in ts] + [(cx + 8, y0)]
        lines_ = [[(cx + t_ * (8 + a * .55), y0 + a) for a in range(14 + 22 * (j % 2), int(hem(t_) - y0) - 3, 6)] for j, t_ in enumerate((-.71, -.36, -.13, .2, .46, .76))]
        dark = lambda x, y: slope_grey(f(x, y))  # noqa: E731
    elif kind == 'two':
        dp = lambda x: max(.02, 1 - ((x - cx) / W) ** 2)  # noqa: E731
        D = lambda x, y: (y - y0) / dp(x)  # noqa: E731
        out = [(cx - W, y0)] + [(cx + W * math.sin(a), y0 + 16 * (1 - math.sin(a) ** 2)) for a in [math.pi * (k / 20 - .5) for k in range(1, 20)]] + [(cx + W, y0)] + [(cx + W * math.sin(a), y0 + H * .92 * (1 - math.sin(a) ** 2)) for a in [math.pi * (.5 - k / 20) for k in range(1, 20)]]
        lines_ = [[(cx + W * u / 10, y0 + q * dp(cx + W * u / 10)) for u in range(-8 + j % 2, 9 - j % 3)] for j, q in enumerate((42, 72, 104))]
        dark = lambda x, y: slope_grey(.25 * (x - cx) / W, 1.2 * math.sin(D(x, y) / 5 + .4))  # noqa: E731
    else:
        f = lambda x, y: 1.35 * math.cos((x - cx) / W * 12.5 + .35 * math.sin(y / 40) + .8) * min(1, (y - y0) / 34)  # noqa: E731
        hem = lambda x: y0 + H - 4 + 5 * math.sin((x - cx) / W * 12.5 + .8)  # noqa: E731
        out = [(cx - W, y0)] + [(cx - W + k * W / 24, hem(cx - W + k * W / 24)) for k in range(49)] + [(cx + W, y0)]
        lines_ = [[(cx + W * u + 2 * math.sin(a / 25), y0 + a) for a in range(20 + 18 * (j % 2), H - 6, 8)] for j, u in enumerate((-.69, -.19, .31, .81))]
        dark = lambda x, y: slope_grey(f(x, y))  # noqa: E731
    white(s, out)
    if i:
        pencil(s, lambda x, y: min((.0, .3, 1)[i], dark(x, y)) if in_poly((x, y), out) else 0, box_of(out))
    for l in lines_:
        put(s, ('l', l), w=1.3 if i < 2 else 1.6, color=ORANGE if i == 0 else LEAD)
    edge(s, out, 1.5)
    for x in (cx,) if kind == 'nail' else (cx - W, cx + W) if kind == 'two' else ():
        s.circle(x, y0, 5, INK)
    if kind == 'edge':
        s.line(cx - W - 10, y0, cx + W + 10, y0, INK, 5)


three('dr-su-cloth.svg', 'A cloth that hangs from a nail in three steps: lines for the folds, a light grey on the side of each fold away from the light, then the dark valleys', ['1. where the folds run', '2. one side of each fold', '3. the deep places'], lambda s, i, cx: cloth(s, 'nail', cx, 30, i))
three('dr-su-folds.svg', 'Three cloths. From one nail the folds spread like a fan. Between two nails they hang like smiles. From an edge they fall straight down', ['from one nail', 'between two nails', 'from an edge'], lambda s, i, cx: cloth(s, ('nail', 'two', 'edge')[i], cx, 32))

# one fold is half a tin
s = Pic(640, 215, 'A tin on its left, and one fold of cloth on the right. Both fade from white to dark in the same way')
soft_tube(s, View(170, -80, 520, 190), 0, 420, 34, 96, SL, shadow=False)
fold = [(400, 60), (500, 60), (500, 182), (400, 182)]
pencil(s, lambda x, y: max(0, grey_of(dotp(((x - 450) / 50, 0, math.sqrt(max(0, 1 - ((x - 450) / 50) ** 2))), unit((-.75, 0, .66))), 1)) if 400 < x < 500 and 60 < y < 182 else (.95 - (x - 500) / 40 if 500 <= x < 536 and 60 < y < 182 else 0), (400, 60, 540, 182))
s.line(330, 60, 570, 60, LEAD, 1.4), s.line(500, 60, 500, 182, LEAD, 2), s.line(400, 60, 400, 182, LEAD, 1)
s.t(170, 207, 'a tin', INK, 15), s.t(450, 207, 'one fold', INK, 15), s.t(560, 125, 'valley', GREY, 14, 'start')
save(s, 'dr-su-fold.svg')


def finger(s, cx, y0, i=2, hard=False, k=1.0):
    """A finger from the back, pointing up. The greys stay light, and no line is hard."""
    half = lambda t_: 25 + 1.6 * math.cos((t_ - 62) / 9) * math.exp(-((t_ - 62) / 22) ** 2) + 2.2 * math.exp(-((t_ - 118) / 16) ** 2) + t_ / 60  # noqa: E731
    R = lambda t_: half(t_) * math.sqrt(max(0, 1 - max(0, 1 - t_ / 26) ** 2))  # noqa: E731
    P = lambda a, t_: (cx + k * a, y0 + k * t_)  # noqa: E731
    ts = [26 * (1 - math.cos(j / 10 * math.pi / 2)) for j in range(11)] + list(range(32, 165, 6))
    out = [P(-R(t_), t_) for t_ in ts[::-1]] + [P(R(t_), t_) for t_ in ts]
    nail = [P(14.5 * math.copysign(abs(math.cos(a)) ** .6, math.cos(a)), 27 + 17 * math.copysign(abs(math.sin(a)) ** .75, math.sin(a))) for a in [2 * math.pi * j / 40 for j in range(40)]]
    white(s, out)

    def dark(x, y):
        a, t_ = (x - cx) / k, (y - y0) / k
        if t_ < 1 or t_ > 162 or abs(a) >= R(t_) or in_poly((x, y), nail):
            return 0
        u = a / R(t_)
        g = .5 * max(0, (u + .25) / 1.25) ** 1.7 + .1 * max(0, -u - .55)
        for c_ in (62, 118):
            g += .13 * math.exp(-((t_ - c_) / 7) ** 2)
        return min(.55, g)
    if i:
        pencil(s, lambda x, y: min((0, .2, 1)[i], dark(x, y)), box_of(out), pitch=1.25, w=.8, op=.34)
    edge(s, out, 5 if hard else 1.1, False)
    edge(s, nail, 4 if hard else .9)
    if i == 2:
        for c_ in (62, 118):
            for d_, w_ in ((-4, 12), (0, 15), (5, 11)):
                put(s, ('l', [P(-w_ + w_ * j / 4, c_ + d_ - 2.4 * math.sin(j / 8 * math.pi)) for j in range(9)]), w=4 if hard else .9, color=INK if hard else LEAD)
    return dark


three('dr-su-skin.svg', 'A finger in three steps: a thin outline with a nail, a very light grey on one side, then a slightly darker one and a few thin creases at the joints', ['1. a thin outline', '2. a very light grey', '3. creases last, and thin'], lambda s, i, cx: finger(s, cx, 26, i))


def swatch(s, kind, x, y, a=140):
    box = (x, y, x + a, y + a)
    if kind == 'metal':
        pencil(s, inside(*box, lambda px, py: bands((px - x) / a)), box)
    elif kind == 'wood':
        s.add(layer(inside(*box, lambda *_: .2), box, 0, 2.4, 1, .45)), grain(s, lambda u, q: (x + u, y + q), a, a, 22, [(90, 62, 12)], 5)
    elif kind == 'cloth':
        pencil(s, inside(*box, lambda px, py: slope_grey(1.3 * math.cos((px - x - .32 * (py - y)) / a * 17 + .5 * math.sin((py - y) / 50)))), box)
    elif kind == 'skin':
        pencil(s, inside(*box, lambda px, py: .5 * max(0, (px - x) / a - .25 + .12 * (py - y) / a) ** 1.3), box, pitch=1.25, w=.8, op=.34)
    s.rect(x, y, a, a, 'none', LEAD, 1.4)


s = Pic(640, 190, 'Four squares: metal with hard stripes, wood with long lines round a knot, cloth with soft bands that lean, and skin with one very light fade')
for i, k_ in enumerate(('metal', 'wood', 'cloth', 'skin')):
    swatch(s, k_, 17 + 155 * i, 12), s.t(87 + 155 * i, 178, k_, INK, 16)
save(s, 'dr-su-four.svg')
s = Pic(640, 190, 'Four squares called A, B, C and D. A has soft bands that lean, B has long lines round a knot, C has one very light fade, and D has hard stripes')
for i, k_ in enumerate(('cloth', 'wood', 'skin', 'metal')):
    swatch(s, k_, 17 + 155 * i, 12), s.t(87 + 155 * i, 180, 'ABCD'[i], INK, 20)
save(s, 'dr-su-q1.svg')


# the pot, the table and the umbrella of the stall
def metal_pot(s, v, x, y, z, r, h, li=SL, shadow=True):
    """A cooking pot: a shiny wall, a rim, two handles, and a dark mouth."""
    for d_ in (-1, 1):
        c_ = v.pt(x + d_ * r, y, z + h * .72)
        k_ = v.k(y)
        for w_ in (9, 5):
            put(s, ('l', [(c_[0] + d_ * k_ * r * .34 * math.sin(a), c_[1] - k_ * h * .13 * math.cos(a)) for a in [math.pi * j / 10 for j in range(11)]]), w=w_ * k_ / 2.6, color=LEAD if w_ == 9 else '#ffffff')
    metal_tube(s, v, x, y, z, r, h, li, 1, shadow, 1.5, True)
    p = ring(v, x, y, z + h, r * 1.06)
    q = ring(v, x, y, z + h, r * .97)
    s.path('M ' + ' L '.join(f'{a:.1f} {b:.1f}' for a, b in p) + ' Z M ' + ' L '.join(f'{a:.1f} {b:.1f}' for a, b in q[::-1]) + ' Z', LEAD, 1.3, '#ffffff')


s = Pic(640, 270, 'A shiny cooking pot: white and nearly black stripes on its wall, a white rim, a dark mouth, two handles and a shadow')
metal_pot(s, View(290, -120, 620, 210), 0, 420, 0, 72, 66)
save(s, 'dr-su-pot.svg')


def wood_table(s, v, a, x, y, top=(120, 76, 7), h=75, boards=3, li=LB, seed=11):
    w_, d_, t_ = top
    legs = sorted((turned(box_faces(7, 7, h - t_, (i * (w_ / 2 - 8), j * (d_ / 2 - 8), 0)), a, x, y) for i in (-1, 1) for j in (-1, 1)), key=lambda fs: -sum(q[1] for f in fs for q in f))
    for fs in legs:
        for c, p in lit_solid(Pic(10, 10, 'x'), v, fs, li):
            white(s, p)
            g, b = {T1: 0, T2: .38, T3: .8}[c], box_of(p)
            s.add(layer(lambda px, py: min(1, g + .5 * max(0, 1 - (py - b[1]) / 26)) if in_poly((px, py), p) else 0, b, 90, 1.7, 1.1, .6)), edge(s, p, 1.3)
    for c, p in lit_solid(Pic(10, 10, 'x'), v, turned(box_faces(w_, d_, t_, (0, 0, h - t_)), a, x, y), li):
        white(s, p)
        if c != T1:
            g = {T2: .35, T3: .75}[c]
            pencil(s, lambda px, py: g if in_poly((px, py), p) else 0, box_of(p), (0, 14))
        edge(s, p, 1.5)
    M = lambda u, q: v.pt(*turned([[(u - w_ / 2, q - d_ / 2, h)]], a, x, y)[0][0])  # noqa: E731
    for j in range(boards):
        q0, wd = d_ / boards * j, d_ / boards
        grain(s, lambda u, q: M(u, q0 + q), w_, wd * .97, 9, [((34, 88, 52)[j % 3], wd * .5, 3.6)], seed + j, 1, .7)
        if j:
            put(s, ('l', [M(0, q0), M(w_, q0)]), w=2.6, color=LEAD)
    return M


s = Pic(640, 330, 'A wooden table from its corner. The boards of the top have long lines that run along them and bend round knots, with dark gaps between them')
wood_table(s, View(320, -180, 860, 158), 28, 0, 330)
save(s, 'dr-su-table.svg')


def cloth_umbrella(s, v, x, y, rim, r, top, n=5):
    """The near side of an umbrella from outside, one soft fade for each strip of cloth, and its grey underside."""
    e, tip = ring(v, x, y, rim, r), v.pt(x, y, rim + top)
    out = hull(e + [tip])
    rimp = lambda b: v.pt(x + r * math.cos(b), y + r * math.sin(b), rim)  # noqa: E731
    turn_ = lambda b: math.atan2(rimp(b)[0] - tip[0], rimp(b)[1] - tip[1])  # noqa: E731
    grid_ = [math.pi * (.9 + 1.2 * j / 400) for j in range(401)]
    b0, b1 = min(grid_, key=turn_), max(grid_, key=turn_)                                             # where the cloth turns out of sight
    ends = [rimp(b0 + (b1 - b0) * j / n) for j in range(n + 1)]
    ang = [math.atan2(p[0] - tip[0], p[1] - tip[1]) for p in ends]
    assert ang == sorted(ang)

    def dark(px, py):
        if not in_poly((px, py), out):
            return 0
        if in_poly((px, py), e):
            return .74
        a = math.atan2(px - tip[0], py - tip[1])
        j = max(0, min(n - 1, sum(a > q for q in ang) - 1))
        f = (a - ang[j]) / (ang[j + 1] - ang[j])
        return min(.8, .06 + .11 * j + .34 * max(0, f) ** 1.6)
    white(s, out)
    pencil(s, dark, box_of(out))
    edge(s, out, 1.6), edge(s, e, 1.3)
    near_rim = halves(e)[0]
    for p in ends[1:-1]:
        q = min(near_rim, key=lambda c: abs(c[0] - p[0]))
        put(s, ('l', [tip, q]), w=1.5, color=LEAD)
    return e, tip


s = Pic(640, 250, 'The umbrella as cloth: each strip between two ribs fades from light to dark, and the underside is dark grey')
v = View(320, 268, 700, 158)
cloth_umbrella(s, v, 0, 330, 200, 125, 58)
save(s, 'dr-su-umbrella.svg')

s = Pic(660, 520, 'The corner of the stall: a cloth umbrella above, a wooden table with its grain, and on it a shiny pot and two tomatoes')
v = View(330, 182, 820, 158)
PU = (0, 330)
cloth_umbrella(s, v, *PU, 182, 112, 46)
e_ = ring(v, *PU, 182, 112)
c_ = v.pt(*PU, 182)[0]
y1, y2 = max(q[1] for q in e_), v.pt(*PU, 80)[1]
lo_ = min(halves(e_)[0], key=lambda q: abs(q[0] - c_))[1]
pole = [(c_ - 5, lo_), (c_ + 5, lo_), (c_ + 5, y2), (c_ - 5, y2)]
white(s, pole), pencil(s, inside(c_ - 5, lo_, c_ + 5, y2, lambda x, _: .35 + .055 * (x - c_ + 5)), (c_ - 5, lo_, c_ + 5, y2)), edge(s, pole, 1.2)
wood_table(s, v, 24, 0, 330, (150, 84, 7))
for x, y, q in ((-25, 317, 22), (33, 321, 7), (46, 311, 7)):                 # under the umbrella the shadows are short and soft
    sh = ring(v, x, y, 75, q)
    pencil(s, lambda a, b: .85 if in_poly((a, b), sh) else 0, box_of(sh))
metal_pot(s, v, -30, 318, 75, 21, 23, SL, False)
for c_ in ((30, 322, 82), (43, 312, 82)):
    white(s, ball_parts(v, c_, 7, SL)[0]), soft_ball(s, v, c_, 7, SL, .7, False)
save(s, 'dr-su-stall.svg')

s = Pic(640, 230, 'Three mistakes: a metal tin that only fades, boards whose lines run as straight as a ruler, and a finger with thick black lines')
soft_tube(s, View(80, -100, 480, 190), 0, 420, 33, 84, SL)
x0 = 228
s.add(layer(inside(x0, 40, x0 + 184, 180, lambda *_: .22), (x0, 40, x0 + 184, 180), 0, 2.4, 1, .45))
for j in range(15):
    s.line(x0, 46 + 9 * j, x0 + 184, 46 + 9 * j, LEAD, 1.6)
s.rect(x0, 40, 184, 140, 'none', LEAD, 1.4)
finger(s, 535, 22, 2, True)
for x, lab in ((105, 'a dull "mirror"'), (320, 'ruled lines'), (535, 'an old finger')):
    s.t(x, 218, lab, RED, 15)
save(s, 'dr-su-wrong.svg')

s = Pic(640, 200, 'Answer: a metal strip with hard edges between white and black, and a wooden board whose lines bend round a knot')
pencil(s, inside(20, 20, 300, 150, lambda x, _: bands((x - 20) / 280)), (20, 20, 300, 150)), s.rect(20, 20, 280, 130, 'none', LEAD, 1.4)
s.add(layer(inside(340, 20, 620, 150, lambda *_: .2), (340, 20, 620, 150), 0, 2.4, 1, .45)), grain(s, lambda u, q: (340 + u, 20 + q), 280, 130, 21, [(165, 62, 15)], 9), s.rect(340, 20, 280, 130, 'none', LEAD, 1.4)
s.t(160, 182, 'metal', INK, 16), s.t(480, 182, 'wood', INK, 16)
save(s, 'dr-ans-su-two.svg')
s = Pic(420, 240, 'Answer: a cloth between two nails, with folds that hang like smiles and are dark on the side away from the light')
cloth(s, 'two', 210, 35, 2, 150, 180)
save(s, 'dr-ans-su-cloth.svg')


# ==== lesson 13: copying. One small still life, a pot and a tomato, that can be drawn at any size, in lines, in three flat greys or in full
NOW[0] = 'co'
W13, H13 = 240, 180
OG = '#d9730d'
POT13, TOM13 = (-18, 420, 48, 50), (74, 385, 20)


def group(s, tr):
    s.add(f'<g transform="{tr}">')


def outlines(k, ox, oy, wide=1.0, low=1.0, tx=0):
    """The lines of the still life: wall, mouth and tomato, and its two shadows."""
    v = View(ox + k * 92, oy + k * -44, k * 420)
    x, y, r, h = POT13
    r, h = r * wide, h * low
    a, b = ring(v, x, y, 0, r), ring(v, x, y, h, r)
    c = (TOM13[0] + tx, TOM13[1], TOM13[2])
    ball_ = ball_parts(v, c, TOM13[2], SL)
    return v, hull(a + b), b, ball_[0], cast_shape(v, SL, ring3(x, y, 0, r) + ring3(x, y, h, r)), ball_[2], (x, y, r, h), c


def still(s, k, ox, oy, lev=lambda g: g, tone=True, lines=True, w=1.4, color=LEAD, **kw):
    v, wall, mouth, tom, sh1, sh2, (x, y, r, h), c = outlines(k, ox, oy, **kw)
    if tone:
        d1, d2 = shadow_dark(sh1, v.pt(x, y), 130 * k), shadow_dark(sh2, v.pt(c[0], c[1]), 60 * k)
        both = hull(sh1 + sh2)
        pencil(s, lambda a, b: lev(max(d1(a, b), d2(a, b))), box_of(both))
        white(s, wall)
        td, _, _ = tube_dark(v, x, y, 0, r, h, SL)
        pencil(s, lambda a, b: lev(td(a, b)), box_of(wall))
        m = box_of(mouth)
        pencil(s, lambda a, b: lev(.95 - .35 * (a - m[0]) / (m[2] - m[0])) if in_poly((a, b), mouth) else 0, m)
        white(s, tom)
        bd = ball_dark(v, c, TOM13[2], SL)[0]
        pencil(s, lambda a, b: lev(bd(a, b)), box_of(tom))
    if lines:
        for q in ((sh1, sh2) if not tone else ()):
            put(s, ('l', q + q[:1]), w=w * .7, color='#94a3b8')
        for q in (wall, mouth, tom):
            if not tone:
                white(s, q)
            put(s, ('p', q), w=w, fill='none', color=color)


three_greys = lambda g: 0 if g < .3 else .5 if g < .66 else 1  # noqa: E731


def squares(s, ox, oy, k, nx=4, ny=3, letters=True, color=OG, kx=None):
    a, b = 60 * (kx or k), 60 * k
    for i in range(nx + 1):
        s.line(ox + a * i, oy, ox + a * i, oy + b * ny, color, 1.3)
    for j in range(ny + 1):
        s.line(ox, oy + b * j, ox + a * nx, oy + b * j, color, 1.3)
    if letters:
        for i in range(nx):
            s.t(ox + a * (i + .5), oy - 6, 'ABCDEF'[i], color, 14)
        for j in range(ny):
            s.t(ox - 10, oy + b * (j + .5) + 5, str(j + 1), color, 14)


def crossings(polys, k, ox, oy, nx=4, ny=3):
    """Where the lines of the picture cross the lines of the grid."""
    out = []
    for q in polys:
        for (x1, y1), (x2, y2) in zip(q, q[1:] + q[:1]):
            for i in range(nx + 1):
                g = ox + 60 * k * i
                if (x1 - g) * (x2 - g) < 0:
                    out.append((g, y1 + (y2 - y1) * (g - x1) / (x2 - x1)))
            for j in range(ny + 1):
                g = oy + 60 * k * j
                if (y1 - g) * (y2 - g) < 0:
                    out.append((x1 + (x2 - x1) * (g - y1) / (y2 - y1), g))
    return out


s = Pic(660, 312, 'On the left the small picture with a grid of four by three squares. On the right a bigger empty paper with the same four by three squares')
s.rect(26, 28, W13, H13, '#ffffff', INK, 1.4), still(s, 1, 26, 28), squares(s, 26, 28, 1), s.rect(300, 28, W13 * 1.4, H13 * 1.4, '#ffffff', INK, 1.4), squares(s, 300, 28, 1.4)
s.t(146, 235, 'the picture', INK, 15), s.t(468, 298, 'your paper', INK, 15)
save(s, 'dr-co-grid.svg')

s = Pic(640, 250, 'Two wrong papers and a right one. The picture has a grid of squares. On a paper with wide boxes the pot gets fat, and on a paper with squares it keeps its shape')
s.rect(26, 28, 160, 120, '#ffffff', INK, 1.3), still(s, 2 / 3, 26, 28, w=1.2), squares(s, 26, 28, 2 / 3, letters=False)
group(s, 'translate(216 28) scale(1.5 1)'), still(s, 2 / 3, 0, 0, w=1), s.add('</g>'), squares(s, 216, 28, 2 / 3, letters=False, kx=1)
s.rect(486, 28, 140, 105, '#ffffff', INK, 1.3), still(s, 7 / 12, 486, 28, w=1.2), squares(s, 486, 28, 7 / 12, letters=False)
s.t(106, 180, 'the picture', INK, 15), s.t(336, 180, 'wide boxes', RED, 15), s.t(336, 202, 'a fat pot', RED, 15), s.t(556, 180, 'squares', GREEN, 15), s.t(556, 202, 'the same pot', GREEN, 15)
save(s, 'dr-co-square.svg')

# one square, big
OV = outlines(1, 0, 0)
CR = crossings([OV[1], OV[2], OV[3]], 1, 0, 0)
q_ = [c for c in CR if 59 < c[0] < 121 and 59 < c[1] < 121]
print('crossings', len(CR), [(round(a), round(b)) for a, b in CR if abs(a - 120) < .1])


def zoom(s, ox, oy, i, j, k, dots_, lines=True):
    """The square in column i and row j, k times as big."""
    clips[0] += 1
    s.add(f'<clipPath id="z{clips[0]}"><rect x="{ox}" y="{oy}" width="{60 * k}" height="{60 * k}"/></clipPath>')
    s.rect(ox, oy, 60 * k, 60 * k, '#ffffff', OG, 2.4)
    if lines:
        s.add(f'<g clip-path="url(#z{clips[0]})">'), still(s, k, ox - 60 * k * i, oy - 60 * k * j, tone=False, w=2.6), s.add('</g>')
        s.rect(ox, oy, 60 * k, 60 * k, 'none', OG, 2.4)
    if dots_:
        for a, b in CR:
            if i - .001 <= a / 60 <= i + 1.001 and j - .001 <= b / 60 <= j + 1.001:
                s.circle(ox + k * (a - 60 * i), oy + k * (b - 60 * j), 5, RED)


s = Pic(640, 250, 'One square in three steps: the square of the picture, then only the red dots where its lines cross the sides, then the dots joined')
for n_, (l_, d_, lab) in enumerate(((True, False, 'the square C2'), (False, True, '1. where do lines cross?'), (True, True, '2. join the dots'))):
    zoom(s, 24 + 210 * n_, 20, 2, 1, 2.9, d_, l_), s.t(24 + 210 * n_ + 87, 226, lab, INK, 15)
assert sum(120 <= a + .01 and a <= 180.01 and 60 <= b + .01 and b <= 120.01 for a, b in CR) >= 4
save(s, 'dr-co-cross.svg')


def stage13(s, i, cx):
    ox, k = cx - 98, .82
    s.rect(ox, 22, W13 * k, H13 * k, '#ffffff', '#cbd5e1', 1.2)
    if i == 0:
        squares(s, ox, 22, k, letters=False, color='#f0c9a0')
        for a, b in CR:
            s.circle(ox + k * a, 22 + k * b, 3, RED)
        still(s, k, ox, 22, tone=False, w=1.2)
        squares(s, ox, 22, k, letters=False, color='#f0c9a0')
        for a, b in CR:
            s.circle(ox + k * a, 22 + k * b, 3, RED)
    elif i == 1:
        still(s, k, ox, 22, lev=lambda g: .3 if g > .3 else 0, w=1)
    else:
        still(s, k, ox, 22, w=1.1)


three('dr-co-steps.svg', 'The copy in three steps: lines from dot to dot on the grid, then one light grey over everything that is not in the light, then all the greys', ['1. places and lines', '2. one light grey', '3. dark, and edges'], stage13)

s = Pic(640, 235, 'The picture as you see it, and beside it the same picture in only three greys: white, middle and dark')
for ox, lv in ((26, lambda g: g), (374, three_greys)):
    s.rect(ox, 14, W13, H13, '#ffffff', '#cbd5e1', 1.2), still(s, 1, ox, 14, lev=lv, lines=ox < 100)
s.t(146, 222, 'eyes open', INK, 15), s.t(494, 222, 'eyes nearly shut', INK, 15)
save(s, 'dr-co-map.svg')

s = Pic(640, 215, 'Three edges. A hard edge jumps from dark to white, a soft edge fades, and at a lost edge two darks meet and you cannot see the line')
for i, (lab, f_) in enumerate((('hard: a jump', lambda u: .85 if u < .5 else 0), ('soft: a fade', lambda u: .85 * min(1, max(0, 1.25 - 1.5 * u))), ('lost: dark meets dark', lambda u: .8 if u < .5 else .86))):
    x = 20 + 210 * i
    pencil(s, inside(x, 18, x + 180, 160, lambda a, _, x=x, f_=f_: f_((a - x) / 180)), (x, 18, x + 180, 160)), s.rect(x, 18, 180, 142, 'none', LEAD, 1.2), s.t(x + 90, 192, lab, INK, 15)
save(s, 'dr-co-edges.svg')

s = Pic(640, 235, 'The picture the right way up, and beside it the same picture standing on its head')
s.rect(26, 14, W13, H13, '#ffffff', '#cbd5e1', 1.2), still(s, 1, 26, 14), s.rect(374, 14, W13, H13, '#ffffff', '#cbd5e1', 1.2)
group(s, f'rotate(180 {374 + W13 / 2} {14 + H13 / 2})'), still(s, 1, 374, 14), s.add('</g>')
s.t(146, 222, '"a pot"', INK, 15), s.t(494, 222, 'only shapes', INK, 15)
save(s, 'dr-co-upside.svg')

# find the mistakes: the pot too wide and too low, the tomato too far left, no light grey on the wall
s = Pic(640, 235, 'The picture, and a copy with three mistakes: the pot is too wide, the pot is too low, and the tomato touches the pot')
for ox, kw, lab in ((26, {}, 'the picture'), (374, dict(wide=1.18, low=.72, tx=-24), 'the copy')):
    s.rect(ox, 14, W13, H13, '#ffffff', '#cbd5e1', 1.2), still(s, 1, ox, 14, **kw), s.t(ox + 120, 222, lab, INK, 15)
save(s, 'dr-co-find.svg')
wr = outlines(1, 0, 0, wide=1.18, low=.72, tx=-24)
right_, tom_l = max(q[0] for q in OV[1]), min(q[0] for q in OV[3])
assert tom_l - right_ > 4 and min(q[0] for q in wr[3]) < max(q[0] for q in wr[1])                   # a gap in the picture, none in the copy

s = Pic(640, 250, 'Checking by measuring: in the picture the pot is a little wider than it is high, and a level line from the foot of the tomato meets the pot above its foot')
s.rect(200, 14, W13, H13, '#ffffff', '#cbd5e1', 1.2), still(s, 1, 200, 14)
O2 = outlines(1, 200, 14)
bx, tb = box_of(O2[1]), box_of(O2[3])
s.dim(bx[0], bx[1] - 8, bx[2], bx[1] - 8, 'width', -12, RED), s.dim(bx[0] - 14, bx[1], bx[0] - 14, bx[3], 'height', 14, RED)
s.line(tb[0] - 90, tb[3], tb[2] + 70, tb[3], BLUE, 1.6, '6 5'), s.line(tb[0], 20, tb[0], 190, GREEN, 1.6, '6 5')
s.t(630, tb[3] + 5, 'level: what is on it?', BLUE, 14, 'end'), s.t(tb[0], 212, 'upright: what is above it?', GREEN, 14)
print('pot, width over height', round((bx[2] - bx[0]) / (bx[3] - bx[1]), 2))
save(s, 'dr-co-check.svg')

s = Pic(640, 270, 'Three mistakes: the head of the pot finished in every detail while the rest is empty, one grey for everything, and a grid pressed so hard that it cannot be rubbed out')
for i, lab in enumerate(('finished too early', 'only one grey', 'a grid for ever')):
    ox, k = 14 + 210 * i, .8
    s.rect(ox, 20, W13 * k, H13 * k, '#ffffff', '#cbd5e1', 1.2)
    if i == 0:
        clips[0] += 1
        s.add(f'<clipPath id="m{clips[0]}"><rect x="{ox}" y="20" width="{60 * k * 1.4}" height="{H13 * k}"/></clipPath><g clip-path="url(#m{clips[0]})">'), still(s, k, ox, 20, w=1.2), s.add('</g>')
    elif i == 1:
        still(s, k, ox, 20, lev=lambda g: .45 if g > .05 else 0, w=1.2)
    else:
        still(s, k, ox, 20, w=1.2), squares(s, ox, 20, k, letters=False, color='#1f2933')
    s.t(ox + 96, 200, lab, RED, 15)
save(s, 'dr-co-wrong.svg')

# questions
FISH = [(18, 62), (50, 34), (96, 30), (128, 52), (166, 26), (158, 62), (168, 98), (128, 72), (94, 92), (48, 88)]
s = Pic(640, 200, 'A fish on a grid of three by two squares, with letters A to C and numbers 1 and 2')
squares(s, 230, 30, 1, 3, 2), put(s, ('p', [(230 + x, 30 + y) for x, y in FISH]), w=3, fill='none'), s.circle(230 + 44, 30 + 56, 4, INK)
save(s, 'dr-co-q-fish.svg')
s = Pic(640, 320, 'Answer: the fish twice as big, on squares that are twice as wide and twice as high')
squares(s, 140, 34, 2, 3, 2), put(s, ('p', [(140 + 2 * x, 34 + 2 * y) for x, y in FISH]), w=4, fill='none'), s.circle(140 + 88, 34 + 112, 7, INK)
save(s, 'dr-ans-co-fish.svg')
s = Pic(420, 210, 'A pot and a tomato with their shadows, in many greys')
s.rect(90, 14, W13, H13, '#ffffff', '#cbd5e1', 1.2), still(s, 1, 90, 14)
save(s, 'dr-co-q-still.svg')
s = Pic(640, 215, 'Three edges called A, B and C. A fades slowly, B is dark on both sides, and C jumps from dark to white')
for i, f_ in enumerate((lambda u: .85 * min(1, max(0, 1.25 - 1.5 * u)), lambda u: .8 if u < .5 else .86, lambda u: .85 if u < .5 else 0)):
    x = 20 + 210 * i
    pencil(s, inside(x, 18, x + 180, 160, lambda a, _, x=x, f_=f_: f_((a - x) / 180)), (x, 18, x + 180, 160)), s.rect(x, 18, 180, 142, 'none', LEAD, 1.2), s.t(x + 90, 195, 'ABC'[i], INK, 20)
save(s, 'dr-co-q-edges.svg')
s = Pic(420, 235, 'Answer: the still life in three greys: white where the light falls, a middle grey, and the darkest grey in the shadows and the mouth of the pot')
s.rect(90, 14, W13, H13, '#ffffff', '#cbd5e1', 1.2), still(s, 1, 90, 14, lev=three_greys, lines=False)
save(s, 'dr-ans-co-map.svg')


# ==== lesson 14: plants and trees. A tree is a trunk with branches, and then a few big clumps. Places are given from the foot of the trunk, with up as minus
NOW[0] = 'tr'


def bent(pts, n=12):
    """A smooth line through three places."""
    (x0, y0), (x1, y1), (x2, y2) = pts
    cx, cy = 2 * x1 - (x0 + x2) / 2, 2 * y1 - (y0 + y2) / 2
    return [((1 - q) ** 2 * x0 + 2 * q * (1 - q) * cx + q * q * x2, (1 - q) ** 2 * y0 + 2 * q * (1 - q) * cy + q * q * y2) for q in [j / n for j in range(n + 1)]]


def limb(pts, w0, w1, flare=0):
    """A branch as a polygon that gets thinner. flare makes the foot of a trunk wider."""
    p = bent(pts)
    L, R = [], []
    for j, (x, y) in enumerate(p):
        a, b = p[max(0, j - 1)], p[min(len(p) - 1, j + 1)]
        d = math.dist(a, b)
        nx, ny = -(b[1] - a[1]) / d, (b[0] - a[0]) / d
        h = (w0 + (w1 - w0) * j / (len(p) - 1)) / 2 + flare * math.exp(-j / 1.5)
        L.append((x + nx * h, y + ny * h)), R.append((x - nx * h, y - ny * h))
    if flare:                                                                    # a trunk stands level on the ground
        L[0], R[0] = (L[0][0], p[0][1]), (R[0][0], p[0][1])
    return L + R[::-1]


MANGO = [((0, 0), (-3, -36), (0, -74), 28, 19, 9), ((0, -64), (-26, -100), (-72, -126), 14, 5, 0), ((-3, -68), (-15, -116), (-30, -166), 13, 4, 0), ((2, -68), (17, -114), (30, -170), 13, 4, 0),
         ((2, -62), (36, -94), (80, -120), 14, 5, 0), ((-34, -106), (-62, -111), (-98, -102), 7, 3, 0), ((44, -100), (72, -102), (104, -94), 7, 3, 0)]
for b_ in MANGO[1:]:
    assert b_[3] < MANGO[0][4] and b_[4] < b_[3]                                   # every branch is thinner than the trunk, and gets thinner on its way
rt = random.Random(4)
TWIGS = []
for *q, w0, w1, _ in MANGO[1:]:
    (x1, y1), (x2, y2) = q[1], q[2]
    a = math.atan2(y2 - y1, x2 - x1)
    for d_ in (-.6, .05, .6):
        b_, n_ = a + d_ + rt.uniform(-.15, .15), rt.uniform(18, 30)
        TWIGS.append((q[2], (x2 + n_ * .5 * math.cos(b_ - .1), y2 + n_ * .5 * math.sin(b_ - .1)), (x2 + n_ * math.cos(b_), y2 + n_ * math.sin(b_)), w1 * .8, 1.2, 0))


def limbs(s, bs, ox, oy, k, w=1.4, color=LEAD, shaded=True, bark=True):
    """Branches that grow together: all the outlines first, and then all the insides, so that no line crosses a fork."""
    ps = [[(ox + k * x, oy + k * y) for x, y in limb(b_[:3], b_[3], b_[4], b_[5])] for b_ in bs]
    d = ''.join('M ' + ' L '.join(f'{x:.1f} {y:.1f}' for x, y in q) + ' Z ' for q in ps)
    s.add(f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{2 * w}" stroke-linejoin="round"/><path d="{d}" fill="#ffffff"/>')
    if shaded:
        for q, b_ in zip(ps, bs):
            if b_[3] * k < 4:
                continue
            n_ = len(q) // 2
            mid = [((a[0] + c[0]) / 2, (a[1] + c[1]) / 2) for a, c in zip(q[:n_], q[:n_ - 1:-1])]
            right = q[:n_] if sum(a[0] for a in q[:n_]) > sum(a[0] for a in q[n_:]) else q[:n_ - 1:-1]
            half_ = mid + right[::-1]
            pencil(s, lambda x, y: .8 if in_poly((x, y), half_) else 0, box_of(half_), (80, 62), 1.8)


def leaf_mark(kind, x, y, r, z):
    """One small scribble that stands for some leaves."""
    if kind == 'round':
        a = r.uniform(0, 6.3)
        pts = [(x + z * (.9 * math.cos(a + q) + .35 * q), y + z * (.7 * math.sin(a + q))) for q in (0, .9, 1.8, 2.7, 3.6)]
        return one_stroke(pts)
    if kind == 'long':
        out = ''
        for d_ in (-.55, 0, .5):
            a = 1.45 + d_ + r.uniform(-.25, .25)
            out += one_stroke([(x, y), (x + z * 1.1 * math.cos(a - .22), y + z * 1.1 * math.sin(a - .22)), (x + 2 * z * math.cos(a), y + 2 * z * math.sin(a))])
        return out
    a = -1.57 + r.uniform(-.5, .5)
    return one_stroke([(x, y), (x + 2.2 * z * math.cos(a), y + 2.2 * z * math.sin(a))])


def clump(s, cx, cy, rx, ry, kind='round', seed=0, z=2.4, cap=1, gap=4.6, w=1, deep=0, li=None):
    """A bunch of leaves: a ball of light and dark, made of small marks. deep makes a clump that lies behind darker."""
    r, li = random.Random(seed), li or VL
    n = 34
    out = [(cx + rx * (1 + .07 * math.sin(5 * a + seed) + .05 * math.sin(9 * a + 2 * seed)) * math.cos(a), cy + ry * (1 + .07 * math.sin(4 * a + seed) + .05 * math.sin(11 * a)) * math.sin(a)) for a in [2 * math.pi * j / n for j in range(n)]]
    white(s, out)
    d = ''
    if not wanted():
        return out
    nx, ny = int(rx * 2.3 / gap) + 1, int(ry * 2.3 / gap) + 1
    for i in range(nx):
        for j in range(ny):
            x, y = cx - rx * 1.15 + (i + r.uniform(0, 1)) * gap, cy - ry * 1.15 + (j + r.uniform(0, 1)) * gap
            u, q = (x - cx) / rx, (y - cy) / ry
            m = u * u + q * q
            if not in_poly((x, y), out):
                continue
            g = grey_of(dotp((u, -q, math.sqrt(max(0, 1 - min(1, m)))), li), 1) * 1.4 + .03 + deep
            if min(cap, g) > r.uniform(.04, .95):
                d += leaf_mark(kind, x, y, r, z * r.uniform(.8, 1.25))
    for x, y in out:                                                             # the edge, made of leaves, with holes on the bright side
        if r.uniform(0, 1) < (.45 if (x - cx) * -li[0] + (y - cy) * li[1] < 0 else .95):
            d += leaf_mark(kind, x, y, r, z * 1.1)
    s.add(f'<path d="{d}" fill="none" stroke="{LEAD}" stroke-width="{w}" stroke-opacity=".85" stroke-linecap="round" stroke-linejoin="round"/>')
    return out


CROWN = [(0, -178, 64, 36, .12), (-58, -152, 50, 34, .1), (58, -152, 52, 34, .1), (-96, -112, 40, 25, .02), (98, -108, 42, 25, .02), (-34, -126, 46, 27, 0), (38, -122, 48, 27, 0)]


def mango_tree(s, ox, oy, k, i=2, kind='long', shadow=True, gap=4.6, z=2.4, li=None):
    if i == 2 and shadow:
        sh = [(ox + k * (34 + 118 * math.cos(a)), oy + k * (3 + 15 * math.sin(a))) for a in [math.pi * j / 24 for j in range(48)]]
        pencil(s, lambda x, y: .8 if in_poly((x, y), sh) else 0, box_of(sh), (4, 16))
    limbs(s, TWIGS + MANGO, ox, oy, k, 1.1 if i else 1.3, shaded=i == 2 or i == 0, color=LEAD if i != 1 else '#94a3b8')
    for j, (x, y, a, b, deep) in enumerate(CROWN):
        if i == 1:
            s.add(f'<ellipse cx="{ox + k * x:.1f}" cy="{oy + k * y:.1f}" rx="{k * a:.1f}" ry="{k * b:.1f}" fill="#ffffff" fill-opacity=".72" stroke="{ORANGE}" stroke-width="1.8"/>')
        elif i == 2:
            clump(s, ox + k * x, oy + k * y, k * a, k * b, kind, j + 1, z, 1, gap, deep=deep, li=li)
            if j == 4:                                                           # some branches are seen in front of the clumps at the back
                limbs(s, [MANGO[1], MANGO[4], MANGO[0]], ox, oy, k, 1.1)


three('dr-tr-steps.svg', 'A tree in three steps: trunk and branches, then seven big ovals for the clumps of leaves, then leaves only where the clumps are dark', ['1. trunk and branches', '2. a few big clumps', '3. leaves in the dark'], lambda s, i, cx: mango_tree(s, cx - 8, 190, .7, i, gap=3.8, z=1.8), 235)
s = Pic(640, 470, 'A mango tree in pencil: a thick trunk, seven clumps of leaves that are bright on the upper left and dark on the lower right, and a shadow on the ground')
mango_tree(s, 305, 430, 1.85, 2, gap=5.4, z=3)
save(s, 'dr-tr-mango.svg')

s = Pic(640, 260, 'Two trees. The left one is a ball on a stick. The right one has branches, and clumps with gaps between them')
s.rect(130, 130, 20, 95, '#ffffff', LEAD, 2.4), s.circle(140, 90, 62, LEAD), s.circle(140, 90, 60, '#ffffff'), s.line(40, 225, 240, 225, LEAD, 2)
mango_tree(s, 460, 225, .92, 2, gap=4.4, z=2.1)
s.t(140, 250, 'a sweet on a stick', GREY, 15), s.t(460, 254, 'a tree', INK, 15)
save(s, 'dr-tr-two.svg')

# branches
s = Pic(640, 265, 'Branches in three steps: a trunk that is wide at the foot, then branches that are thinner than the trunk, then thin twigs at the ends')
for i, (bs, lab) in enumerate(((MANGO[:1], '1. the trunk'), (MANGO, '2. branches, thinner'), (TWIGS + MANGO, '3. twigs, thinner still'))):
    limbs(s, bs, 110 + 210 * i, 225, .8, 1.3), s.t(110 + 212 * i, 254, lab, INK, 15), s.line(40 + 212 * i, 226, 180 + 212 * i, 226, LEAD, 1.2)
save(s, 'dr-tr-branches.svg')

# marks
s = Pic(640, 215, 'Three kinds of leaf marks: small round loops, long leaves that hang in threes, and short upright lines for grass')
for i, (kind, lab) in enumerate((('round', 'small round leaves'), ('long', 'long leaves, hanging'), ('grass', 'grass'))):
    r = random.Random(i)
    x0 = 20 + 210 * i
    d = ''.join(leaf_mark(kind, x0 + 8 + a, 28 + b, r, 5) for a in range(4, 168, 12) for b in range(0, 122, 13) if r.uniform(0, 1) < 1.05 * (a / 168) ** .8 + .06)
    s.add(f'<path d="{d}" fill="none" stroke="{LEAD}" stroke-width="1.3" stroke-opacity=".9" stroke-linecap="round"/>'), s.rect(x0, 14, 180, 150, 'none', LEAD, 1.2), s.t(x0 + 90, 194, lab, INK, 15)
save(s, 'dr-tr-marks.svg')


# one clump is a ball
s = Pic(640, 225, 'A ball in pencil, and beside it a clump of leaves with the same light: bright at the upper left, dark at the lower right')
v = View(150, -148, 640, 210)
LQ = Sun(.62, .75, -.45)
soft_ball(s, v, (0, 420, 52), 52, SL, shadow=False)
clump(s, 460, 100, 96, 78, 'round', 3, 3.4, 1, 5.6, 1.2)
s.t(150, 214, 'a ball', INK, 15), s.t(460, 214, 'a clump of leaves', INK, 15)
save(s, 'dr-tr-clump.svg')


# palms
def frond(x, y, a, L, drop, n=26):
    """The middle line of a palm leaf: it leaves the trunk in direction a and bends down."""
    return [(x + L * q * math.cos(a) * (1 - .12 * q), y - L * q * math.sin(a) + drop * q * q) for q in [j / n for j in range(n + 1)]]


PALM = [(1.2, 78, 26), (1.95, 76, 28), (.75, 88, 46), (2.42, 86, 44), (.32, 88, 58), (2.85, 88, 60), (-.12, 74, 62), (3.3, 72, 62)]


def palm(s, ox, oy, k, i=2, H=170):
    tr = ((0, 0), (9, -H * .5), (2, -H), 15, 9, 6)
    if i == 2:
        sh = [(ox + k * (28 + 62 * math.cos(a)), oy + k * (3 + 8 * math.sin(a))) for a in [math.pi * j / 24 for j in range(48)]]
        pencil(s, lambda x, y: .75 if in_poly((x, y), sh) else 0, box_of(sh), (4, 16))
    limbs(s, [tr], ox, oy, k, 1.3, shaded=i == 2)
    if i:
        q = limb(tr[:3], *tr[3:])
        n_ = len(q) // 2
        for j in range(1, n_ - 1):
            for f in (0, .5):
                a, b = [q[j][c] + f * (q[j + 1][c] - q[j][c]) for c in (0, 1)], [q[-1 - j][c] + f * (q[-2 - j][c] - q[-1 - j][c]) for c in (0, 1)]
                m = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2 + 3)
                put(s, ('l', [(ox + k * u, oy + k * w_) for u, w_ in (a, m, b)]), w=.9, color=LEAD)
    r = random.Random(8)
    for j, (a, L, drop) in enumerate(PALM[::-1]):
        p = [(ox + k * x, oy + k * y) for x, y in frond(2, -H, a, L, drop)]
        if i:
            d = ''
            for m in range(3, len(p), 2 if i == 1 or k < .8 else 1):
                (x1, y1), (x2, y2) = p[m - 1], p[m]
                t_ = m / len(p)
                n_, da = k * 26 * (math.sin(math.pi * min(1, .12 + .88 * t_)) ** .7 + .12), math.atan2(y2 - y1, x2 - x1)
                for side_ in (-1, 1):
                    b = da + side_ * (.85 - .3 * t_)
                    e = (x2 + n_ * math.cos(b), y2 + n_ * math.sin(b) + n_ * .34)
                    if i == 1 or side_ * math.cos(da) > 0 or r.uniform(0, 1) < .75:
                        d += one_stroke([(x2, y2), ((x2 + e[0]) / 2, (y2 + e[1]) / 2 - n_ * .07), e])
                        if i == 2 and side_ * math.cos(da) > 0:                      # the lower side of the leaf is in the shade: twice as many strokes
                            d += one_stroke([((x1 + x2) / 2, (y1 + y2) / 2), (e[0] - (x2 - x1) / 2, e[1] - (y2 - y1) / 2)])
            s.add(f'<path d="{d}" fill="none" stroke="{LEAD}" stroke-width="1" stroke-opacity=".85" stroke-linecap="round"/>')
        put(s, ('l', p), w=2 if i else 1.6, color=LEAD if i else ORANGE)
    if i == 2:
        for x, y in ((-4, 7), (6, 8), (1, 12)):
            s.circle(ox + k * (2 + x), oy + k * (-H + y), 4.6 * k, LEAD)


three('dr-tr-palm.svg', 'A palm in three steps: a trunk and eight bent lines from its top, then thin leaflets along each line, then the shade under the leaves, on the trunk and on the ground', ['1. trunk and bent lines', '2. leaflets that hang', '3. the shade'], lambda s, i, cx: palm(s, cx - 4, 230, .98, i), 272)

BAN = [(1.45, 92, 8, 17), (2.15, 96, 34, 18), (.85, 98, 34, 18), (2.75, 84, 58, 17), (.3, 86, 58, 17), (1.75, 66, 4, 13)]


def banana(s, ox, oy, k, i=2, H=78):
    r = random.Random(12)
    if i == 2:
        sh = [(ox + k * (24 + 66 * math.cos(a)), oy + k * (3 + 8 * math.sin(a))) for a in [math.pi * j / 24 for j in range(48)]]
        pencil(s, lambda x, y: .75 if in_poly((x, y), sh) else 0, box_of(sh), (4, 16))
    for a, L, drop, wd in BAN[::-1]:
        p = frond(0, -H, a, L, drop, 30)
        L_, R_ = [], []
        for m, (x, y) in enumerate(p):
            q0, q1 = p[max(0, m - 1)], p[min(30, m + 1)]
            d_, h = math.dist(q0, q1), wd * math.sin(math.pi * min(1, max(0, (m / 30 - .12) / .88))) ** .55 if m > 3 else 0
            nx, ny = -(q1[1] - q0[1]) / d_, (q1[0] - q0[0]) / d_
            L_.append((x + nx * h, y + ny * h)), R_.append((x - nx * h, y - ny * h))
        S_ = lambda q: [(ox + k * x, oy + k * y) for x, y in q]  # noqa: E731
        L_, R_, p = S_(L_), S_(R_), S_(p)
        if i:
            white(s, L_ + R_[::-1]), put(s, ('p', L_ + R_[::-1]), w=1.3, fill='none', color=LEAD)
            for side_, low_ in ((L_, math.cos(a) > 0), (R_, math.cos(a) <= 0)):
                d = ''
                for m in range(5, 29):
                    e = side_[min(30, m + 2)]
                    for f in (0, .5) if low_ and i == 2 else (0,):
                        g = tuple(p[m][c] + f * (p[m + 1][c] - p[m][c]) for c in (0, 1))
                        h = tuple(e[c] + f * (side_[min(30, m + 3)][c] - e[c]) for c in (0, 1))
                        if low_ and i == 2 or m % 3 == 0:
                            d += one_stroke([g, h])
                    if i == 2 and m % 6 == (2 if low_ else 5):                       # a tear: a thin white gap from the edge towards the middle
                        u, w_ = side_[m], side_[m + 1]
                        mid = tuple(p[m][c] + .25 * (u[c] - p[m][c]) for c in (0, 1))
                        s.add(f'<path d="{d}" fill="none" stroke="{LEAD}" stroke-width=".9" stroke-opacity=".8"/>')
                        d = ''
                        s.poly([mid, u, w_], '#ffffff', LEAD, 1.1)
                s.add(f'<path d="{d}" fill="none" stroke="{LEAD}" stroke-width=".9" stroke-opacity=".8"/>')
        put(s, ('l', p), w=2.2 if i else 1.6, color=LEAD if i else ORANGE)
    limbs(s, [((0, 0), (1, -H * .5), (0, -H - 4), 21, 12, 3)], ox, oy, k, 1.3, shaded=i == 2)


three('dr-tr-banana.svg', 'A banana plant in three steps: a thick stem and six bent lines, then a wide blade round each line, then side veins, tears and shade', ['1. stem and bent lines', '2. a wide blade on each', '3. veins, tears, shade'], lambda s, i, cx: banana(s, cx - 4, 205, 1.02, i), 250)

# sky holes
s = Pic(640, 250, 'Two crowns. The left one is closed like a wall. In the right one there are gaps where the sky and the branches show')
for i, lab in enumerate(('closed like a wall', 'the birds can fly through')):
    ox = 160 + 320 * i
    if i == 0:
        limbs(s, MANGO[:1], ox, 218, .95, 1.2)
        clump(s, ox, 218 - 135, 128, 66, 'round', 5, 2.4, 1, 4.6, 1.1, .1)
    else:
        limbs(s, TWIGS + MANGO, ox, 218, .95, 1.2)
        for j, (x, y, a, b, deep) in enumerate(CROWN):
            clump(s, ox + .95 * x * 1.08, 218 + .95 * (y - 6), .95 * a * .74, .95 * b * .76, 'round', j + 2, 2.3, 1, 4.4, 1.1, deep)
    s.t(ox, 242, lab, GREY if i == 0 else INK, 15)
save(s, 'dr-tr-holes.svg')

s = Pic(640, 250, 'Three mistakes: a crown full of the same leaves with no light, branches like a ladder, and a tree that stands on the ground like a pencil')
ox = 105
limbs(s, MANGO[:1], ox, 205, .8, 1.2), white(s, [(ox + 78 * math.cos(a / 8), 95 + 56 * math.sin(a / 8)) for a in range(50)])
for a in range(-66, 67, 15):
    for b in range(-45, 46, 13):
        if (a / 76) ** 2 + (b / 52) ** 2 < 1:
            s.add(f'<ellipse cx="{ox + a}" cy="{95 + b}" rx="6.5" ry="3.6" fill="none" stroke="{LEAD}" stroke-width="1.2" transform="rotate(30 {ox + a} {95 + b})"/>')
s.circle(ox, 95, 0, INK)
ox = 320
limbs(s, [((ox - 320, 0), (0, -80), (0, -165), 12, 10, 0)] + [((0, -50 - 30 * j), (sd * 30, -50 - 30 * j), (sd * 60, -50 - 30 * j), 6, 6, 0) for j in range(4) for sd in (-1, 1)], ox, 205, .95, 1.2, shaded=False)
ox = 535
s.poly([(ox - 9, 205), (ox + 9, 205), (ox + 9, 130), (ox - 9, 130)], '#ffffff', LEAD, 1.6)
for j, (x, y, a, b, deep) in enumerate(CROWN):
    clump(s, ox + .64 * x, 208 + .64 * y, .64 * a, .64 * b, 'round', j + 1, 1.8, 1, 3.8, 1, deep)
s.line(ox - 80, 205, ox + 80, 205, LEAD, 1.6)
for x, lab in ((105, 'every leaf, no light'), (320, 'a ladder'), (535, 'standing like a pencil')):
    s.t(x, 236, lab, RED, 15)
save(s, 'dr-tr-wrong.svg')

# the stall under the tree
s = Pic(660, 410, 'The stall with a mango tree behind it on the left and a palm far away on the right')
s.line(10, 214, 650, 214, LEAD, 1)
palm(s, 575, 222, .62, 2)
mango_tree(s, 165, 262, 1.12, 2, gap=4.8, z=2.3)
PENCIL[0], shadows = True, []
stall(s, View(380, 214, 760, EYES), True)
PENCIL[0] = False
save(s, 'dr-tr-stall.svg')

# questions and answers
LR = unit((.62, .45, .75))
s = Pic(640, 225, 'Three clumps called A, B and C. A is dark on the lower right, B is grey all over, and C is dark on the lower left')
for i, li_ in enumerate((VL, None, LR)):
    cx = 110 + 210 * i
    if li_:
        clump(s, cx, 95, 84, 66, 'round', 7 + i, 3, 1, 5.2, 1.1, li=li_)
    else:
        out = [(cx + 84 * math.cos(a), 95 + 66 * math.sin(a)) for a in [math.pi * j / 20 for j in range(40)]]
        r = random.Random(3)
        d = ''.join(leaf_mark('round', cx + x, 95 + y, r, 3) for x in range(-80, 81, 7) for y in range(-62, 63, 7) if (x / 84) ** 2 + (y / 66) ** 2 < .97 and r.uniform(0, 1) < .6)
        s.add(f'<path d="{d}" fill="none" stroke="{LEAD}" stroke-width="1.1" stroke-opacity=".85"/>')
    s.t(cx, 204, 'ABC'[i], INK, 20)
save(s, 'dr-tr-q1.svg')
s = Pic(420, 300, 'Answer: a bare tree: a trunk that is wide at the foot, branches that get thinner, and thin twigs')
limbs(s, TWIGS + MANGO, 210, 265, 1.2, 1.5), s.line(90, 266, 330, 266, LEAD, 1.2)
save(s, 'dr-ans-tr-bare.svg')
s = Pic(420, 270, 'Answer: a palm with a ringed trunk and leaves that bend down on all sides')
palm(s, 206, 245, 1.02, 2)
save(s, 'dr-ans-tr-palm.svg')

print(len(made), 'pictures')
