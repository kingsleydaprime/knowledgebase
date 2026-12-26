"""Pictures for the drawing subject, lessons 00 and 01. Run from the vault root: python3 scripts/diagrams/drawing_subject.py"""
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
print(len(made), 'pictures')
