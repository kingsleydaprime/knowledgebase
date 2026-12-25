"""Check the numbers in the twelve heat, solids and fluids lessons of physics, then draw their pictures.

    python3 scripts/diagrams/physics_102.py

Run from the vault root. Lessons: physics/04 to 12, 28, 29 and 30. Each answer is worked out here on its own (a stretched wire,
a falling droplet and Carnot's loop are also followed step by step), then looked for in the lesson.
Output: physics/images/heat-*, gas-*, kin-*, con-*, law-*, eng-*, ela-*.svg, and from physics_102_fluids.py pre-*, buo-*, ber-*, ten-*, vis-*.svg.
"""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import physics_101 as P1  # noqa: E402
import society_kit as K  # noqa: E402
import calculus_100  # noqa: E402
from drawing_kit import C30, fit  # noqa: E402
from mechanics_kit import BLUE, GREEN, GREY, INK, ORANGE, RED, SAND, SKY, WOOD, Pic, at, rad, sqrt  # noqa: E402
from physics_101 import said  # noqa: E402
from society_kit import PURPLE, arrow, box, person, tick, words  # noqa: E402

IMG = 'physics/images'
HOT, COLD, METAL, WATER = '#fca5a5', '#93c5fd', '#cbd5e1', '#bae6fd'
pi, cos, sin = math.pi, math.cos, math.sin


def near(a, b, tol=None):
    """a equals b: within one part in 100 000, or within tol when it is given."""
    assert abs(a - b) <= (tol or 1e-5 * abs(b) or 1e-12), (a, b)


class Plot(calculus_100.Plot):
    """The same axes, with a long name of the x-axis written below its end."""

    def __init__(self, s, box, xr, yr, xt=(), yt=(), xlab=None):
        super().__init__(s, box, xr, yr, xt, yt, xlab if len(xlab or '') < 3 else ' ')
        if len(xlab or '') > 2:
            s.t(box[0] + box[2], box[1] + box[3] + (34 if xt else 20), xlab, GREY, 13, 'end')


def S(w, h, t):
    return Pic(w, h, t)


def out(s, n):
    fit(s)
    s.save(n + '.svg', IMG)


def rows(n, title, data, **k):
    K.OUT = IMG
    K.bars(n, title, data, W=k.pop('W', 640), left=k.pop('left', 200), **k)


# ------------------------------------------------------------------ checks
def check():
    near(1.8 * 37 + 32, 98.6), near(5 / 9 * 68.4, 38), near(7 / 20 * 100, 35), near(.9 / 2 * 100, 45), near(.5 * 4200 * 75, 157500), near(.1 * 2.26e6, 226000)
    near(5 / 9 * 45, 25), near(2 + .6 * 25, 17), near(.2 * 336000 + .2 * 4200 * 20, 84000), near(1.8 * -40 + 32, -40)
    said('physics/04-', '310 K', '98.6', '38 °C', '35 °C', '45 °C', '157500 J', '226000 J', '25 °C', '-23 °C', '17 cm', '84000 J', '-40°')
    near(6000 / 24, 250), near(3 * 320 / 300, 3.2), near(300 * 330 / 300, 330), near(100 * 2 * 600 / (300 * .5), 800), near(2e6 * .0125 / (8.31 * 300), 10, .05), near(10.03 * .032, .32, .002)
    near(150 * 4 / 1.5, 400), near(500 * 300 / 250, 600), near(300 * 260 / 200 - 273, 117), near(100 * 6 * 250 / (300 * 50), 10), near(.5 * 8.31 * 300 / .01, 1.25e5, 500)
    said('physics/05-', '250 kPa', '3.2 litres', '330 kPa', '800 kPa', '10.0 mol', '0.32 kg', '400 kPa', '600 cm^3', '117 °C', '10 litres', '1.25 \\times 10^5 Pa')
    near(4.65e-26 * 25e4 / .2, 5.81e-20, 1e-22), near(sqrt((9 + 16 + 25) * 1e4 / 3), 408, .5), near(sqrt(3.03e5 / 1.2), 502, .6), near(sqrt(3 * 8.31 * 300 / .032), 483, .6), near(1.5 * 1.38e-23 * 300, 6.21e-21, 1e-25)
    near(sqrt(44e4 / 3), 383, .1), near(sqrt(3 * 8.31 * 300 / .004), 1370, 3), near(.09 * 1840 ** 2 / 3, 1.02e5, 500), near(sqrt(3 * 8.31 * 300 / .028), 517, .5)
    said('physics/06-', '5.81 \\times 10^{-20} N', '400 m/s', '408 m/s', '502 m/s', '483 m/s', '6.21 \\times 10^{-21} J', '1200 K', '383 m/s', '1370 m/s', '1.02 \\times 10^5 Pa', '900 K', '517')
    near(.8 * 1.5 * 8 / .004, 2400), near(25.6 * .5 / (4e-4 * 80), 400), near(.5e-3 * 2.26e6, 1130), near(1130 * .003 / 6, .565), near(30 / (.1 / 12 + .05 / .3), 171, .5), near(30 / (.1 / 12), 3600), near(400 * 10, 50 * 80)
    near(50 * .002 * 60 / .4, 15), near(.6 * 150 / 450, .2), near(25 / .1, 250)
    said('physics/07-', '2400 W', '400', '1130 W', '0.565', '171 W', '3600', '90 °C', '15 W', '0.20 m', '250 W', '54000 J')
    assert (500 - 200, -15 + 60, 3500 - 1000, 800 - 350, 250 - 400) == (300, 45, 2500, 450, -150)
    near(2e5 * .005, 1000), near(200e3 * 3e-3, 600), near(1.5e5 * .004, 600), near(150e3 * 2e-3, 300)
    said('physics/08-', '300 J', '45 J', '1000 J', '2500 J', '-120 J', '80 J', '600 J', '450 J', '-150 J')
    near(3600 * 1e4 / 4.5e7, .8), near(168000 / 273, 615, .5), near(-1200 / 400 + 4, 1), near(-2 + 3, 1), near(1 - 27 / 327, .92, .003)
    said('physics/28-', '600 J', '0.30', '3.6 \\times 10^7 J', '0.80 kg', '0.50', '400 J', '168000 J', '615', '+1', '30\\%', '40\\%', '1000 J', '92%')
    a, b = loop()
    near(a / b, .5, 2e-3)
    e, F = 0, 0             # stretch the wire of example 2 a little at a time
    while F < 100:
        F += .01
        e += .01 * 2 / (1e-6 * 2e11)
    near(e, 1e-3, 1e-6)
    A = pi * .4e-3 ** 2
    near(A, 5.03e-7, 5e-10), near(50 * 3 / (A * 2.5e-3), 1.19e11, 5e8), near(500 / .01 / .05, 1e6), near(4.4e7 / 2.2e9, .02), near(.5 * 500 * .04, 10), near(sqrt(20 / .05), 20), near(5e7 * 1.5 / 1e11, 7.5e-4), near(6e4 / .02, 3e6), near(1e6 / 5e-4, 2e9), near(.5 * 500 * .0016, .4)
    said('physics/29-', '200', '10 N', '1.0 \\times 10^8 Pa', '5.0 \\times 10^{-4}', '5.03 \\times 10^{-7} m^2', '1.19 \\times 10^{11} Pa', '1.0 \\times 10^6 Pa', '0.020', '10 J', '20 m/s', '20 N', '0.75 mm', '3.0 \\times 10^6 Pa', '2.0 \\times 10^9 Pa', '0.40 J')
    near(4e4 / .4, 1e5), near(9800 * 5, 49000), near(800 * 19.6 + 29400, 45080), near(1.01e5 / (13600 * 9.8), .758, .0005), near(13600 * 9.8 * .15, 2e4, 10), near(15000 / 30, 500), near(500 * 9.8 * 3 * 12, 1.76e5, 500), near(1.764e5 / 9.8, 18000), near(800 * 14.7, 11760)
    said('physics/09-', '6.0 \\times 10^6 Pa', '1.0 \\times 10^5 Pa', '49000 Pa', '1.50 \\times 10^5 Pa', '45080 Pa', '0.758 m', '2.0 \\times 10^4 Pa', '500 N', '30 cm', '1.76 \\times 10^5 N', '78400 Pa', '20 m', '5000 N', '2450 Pa', '11760 Pa')
    near(2600 * .003 * 9.8, 76.4, .05), near(9.8 * 3, 29.4), near(290 / 3200, .091, .0005), near(1.6 / 2 * 1000, 800), near(4.8 - .72 - .9, 3.18), near(8.1 / 3 * 1000, 2700), near(920 / 1025, .898, .0005), near(150 / 3000, .05)
    said('physics/10-', '76.4 N', '29.4 N', '47.0 N', '0.05 N', '10000 kg/m^3', '0.12 m', '0.091 m', '800 kg/m^3', '3.18 kg', '19.6 N', '2700 kg/m^3', '90\\%', '0.050 m')
    near(150000 + 500 * (4 - 36), 134000), near(200000 - 6000 - 49000, 145000), near(sqrt(2 * 9.8 * 2.5), 7), near(.5 * 1.2 * 900, 540), near(sqrt(19.6 * .9), 4.2), near(.6 * 1600, 960), near(54000 / 9.8, 5510, 1)
    said('physics/11-', '6.0 m/s', '5.0 \\times 10^{-4} m^3/s', '2.0 m/s', '134000 Pa', '145000 Pa', '7.0 m/s', '7.0 \\times 10^{-4} m^3/s', '0.020 m^3/s', '540 Pa', '54000 N', '4.2 m/s', '8000 Pa', '960 Pa')
    near(.072 * .08, 5.76e-3), near(5.76e-3 / 9.8, 5.9e-4, 3e-6), near(.144 / 4.9, .029, .0005), near(2 * .465 * cos(rad(140)) / (13600 * 9.8 * 5e-4), -.0107, 5e-5), near(8 * pi * .03 * .0025, 1.9e-3, 2e-5), near(.144 / (9800 * .048), 3.1e-4, 5e-6)
    said('physics/12-', '0.030 N/m', '5.76 \\times 10^{-3} N', '5.9 \\times 10^{-4} kg', '0.029 m', '-0.011 m', '144 Pa', '6.0 Pa', '1.9 \\times 10^{-3} J', '4.0 \\times 10^{-3} N', '0.31 mm', '288 Pa', '1.2 \\times 10^{-4} J')
    v, m, r, eta = 0, 4 / 3 * pi * 1e-15 * 1000, 1e-5, 1.8e-5     # let the droplet fall until its speed stays the same
    for _ in range(20000):
        v += (m * 9.8 - 6 * pi * eta * r * v) / m * 1e-6
    near(v, .0121, 5e-5), near(pi * 1.6e-15 * 8000 / 3.2e-4, 1.26e-7, 5e-10), near(5e-4 / 1.257e-7 / 3600, 1.1, .02), near(6 * pi * 1.5 * 1e-4, 2.83e-3, 5e-6)
    said('physics/30-', '5.0 N', '0.20 Pa s', '0.012 m/s', '1.26 \\times 10^{-7} m^3/s', '10000', '0.28', '1.6 N', '200', '2.83 \\times 10^{-3} N', '1000')


def loop(n=4000):
    """Carnot's loop for one mole of a gas with three kinds of motion, between 600 K and 300 K: its work and the heat it takes in."""
    R, Th, Tc, V1, V2, g = 8.31, 600, 300, 1, 2, 5 / 3
    k = (Th / Tc) ** (1 / (g - 1))
    V3, V4 = V2 * k, V1 * k
    W = 0
    for a, b, p in ((V1, V2, lambda V: R * Th / V), (V2, V3, lambda V: R * Th / V2 * (V2 / V) ** g), (V3, V4, lambda V: R * Tc / V), (V4, V1, lambda V: R * Th / V1 * (V1 / V) ** g)):
        d = (b - a) / n
        W += sum(p(a + (i + .5) * d) for i in range(n)) * d
        if a == V1:
            Q = W
    return W, Q


# ------------------------------------------------------------------ small parts
def thermo(s, x, y, h, f, lab=None, c=RED, w=12):
    """A thermometer with its bulb at the bottom, filled to the fraction f."""
    s.rect(x - w / 2, y, w, h, '#ffffff', INK, 1.8), s.rect(x - w / 4, y + h * (1 - f), w / 2, h * f + 6, c), s.circle(x, y + h + 8, w * .85, c, INK)
    if lab:
        s.t(x, y - 8, lab, c)


def flame(s, x, y, k=1.0):
    for a, c in ((1, '#f97316'), (.55, '#fde047')):
        q = k * a
        s.path(f'M {x - 12 * q:.1f} {y} Q {x - 16 * q:.1f} {y - 22 * q:.1f} {x} {y - 40 * q:.1f} Q {x + 16 * q:.1f} {y - 22 * q:.1f} {x + 12 * q:.1f} {y} Z', c, 1, c)


def gas(s, x, y, w, h, n, v=14, seed=3, c=BLUE, fill='#f8fafc', r=4):
    """A box of molecules with arrows as long as their speed."""
    s.rect(x, y, w, h, fill, INK, 2)
    q = random.Random(seed)
    for _ in range(n):
        a, u = q.uniform(0, 360), v * q.uniform(.7, 1.3)
        px, py = q.uniform(x + v + 6, x + w - v - 6) if w > 2 * v + 20 else x + w / 2, q.uniform(y + v + 6, y + h - v - 6) if h > 2 * v + 20 else y + h / 2
        s.circle(px, py, r, c)
        if v:
            arrow(s, px, py, px + u * cos(rad(a)), py - u * sin(rad(a)), c, 1.6)


def cylinder(s, x, y, w, h, f, lab=None, c=SKY, n=0, push=None):
    """An upright cylinder, its gas filling the fraction f under a piston."""
    top = y + h * (1 - f)
    s.rect(x, top, w, h * f, c, 'none'), s.rope((x, y), (x, y + h), (x + w, y + h), (x + w, y), w=3), s.rect(x + 1.5, top - 12, w - 3, 12, '#64748b', INK, 1.4), s.rect(x + w / 2 - 4, y - 24, 8, top - 12 - y + 24, '#94a3b8', INK, 1.2)
    q = random.Random(5)
    for _ in range(n):
        s.circle(q.uniform(x + 8, x + w - 8), q.uniform(top + 8, y + h - 8), 3.4, BLUE)
    if push:
        s.arr(x + w / 2, y - 64, -90, 34, None, RED)
    if lab:
        for i, t in enumerate(lab):
            s.t(x + w / 2, y + h + 22 + 20 * i, t, INK if i == 0 else GREY)


def spring(s, x, y1, y2, n=9, c=INK, w=11):
    d = (y2 - y1 - 16) / (2 * n)
    s.rope((x, y1), (x, y1 + 8), *[(x + (w if i % 2 else -w), y1 + 8 + d * (i + .5)) for i in range(2 * n)], (x, y2 - 8), (x, y2), color=c, w=2)


def ladder(s, x, y, h, lo, hi, marks, lab, c):
    """An upright scale from lo to hi with labelled marks."""
    s.line(x, y, x, y + h, c, 3)
    for v, t in marks:
        q = y + h * (hi - v) / (hi - lo)
        s.rect(x + 12, q - 9, 9 * len(t) + 4, 18, '#ffffff', 'none')
        s.line(x - 7, q, x + 7, q, c, 2.4), s.t(x + 14, q + 5, t, c, 14, 'start')
    s.t(x, y - 12, lab, c, 15)


def split(n, title, a, parts, unit='J', mid='gas'):
    """What comes in on the left, and where it goes. parts: (label, value, colour, 'out' or 'keep')."""
    s = S(620, 220, title)
    tot = sum(p[1] for p in parts)
    k = 120 / tot
    s.poly([(20, 40), (210, 40), (210, 160), (20, 160)], '#fee2e2', 'none'), s.t(110, 96, a[0], RED, 15), s.t(110, 118, f'{a[1]:,g} {unit}', RED, 17)
    s.rect(210, 30, 130, 140, '#ffffff', INK, 2.4), s.t(275, 104, mid, size=16)
    y = 40
    for lab, v, c, how in parts:
        w = max(v * k, 3)
        s.poly([(340, y), (430, y), (430, y + w), (340, y + w)], c, 'none', op=.35), s.poly([(430, y - 9), (452, y + w / 2), (430, y + w + 9)], c, 'none', op=.6), s.t(462, y + w / 2 + 5, f'{lab}: {v:,g} {unit}', c, 15, 'start')
        y += w + (0 if how != 'out' else 0)
    out(s, n)


def tyre(s, x, y, r, c, t):
    s.circle(x, y, r, '#1f2937', INK), s.circle(x, y, r * .62, c, INK), s.circle(x, y, r * .3, METAL, INK), s.t(x, y + r + 24, t)


# ------------------------------------------------------------------ 04 heat and temperature
def heat():
    s = S(620, 230, 'A spark and a cup of tea')
    for a in range(0, 360, 45):
        s.line(*at(120, 90, a, 10), *at(120, 90, a, 24), ORANGE, 2.4)
    s.circle(120, 90, 5, '#fde047', ORANGE), s.t(120, 160, 'spark: 1000 °C', RED), s.t(120, 184, 'very little heat', GREY)
    s.path('M 370 60 L 384 130 Q 430 142 476 130 L 490 60 Z', INK, 2.2, '#fef3c7'), s.path('M 374 74 Q 430 84 486 74 L 476 126 Q 430 138 384 126 Z', '#92400e', 1, '#b45309'), s.path('M 488 74 Q 522 78 514 100 Q 506 116 480 112', INK, 3)
    for x in (410, 432, 454):
        s.path(f'M {x} 52 Q {x - 8} 40 {x} 30 Q {x + 8} 20 {x} 10', GREY, 2)
    s.t(430, 160, 'tea: 80 °C', BLUE), s.t(430, 184, 'much more heat', GREY), out(s, 'heat-spark')
    s = S(640, 200, 'Thermal equilibrium')
    s.rect(20, 40, 100, 80, HOT, INK, 2), s.rect(120, 40, 100, 80, COLD, INK, 2), s.t(70, 86, '80 °C'), s.t(170, 86, '20 °C'), s.arr(90, 106, 0, 60, None, RED, w=4), s.t(120, 146, 'heat flows', RED), s.arr(260, 80, 0, 70, None, GREY), s.t(295, 66, 'later', GREY)
    s.rect(370, 40, 100, 80, '#d8b4fe', INK, 2), s.rect(470, 40, 100, 80, '#d8b4fe', INK, 2), s.t(420, 86, '50 °C'), s.t(520, 86, '50 °C'), s.t(470, 146, 'equilibrium: no flow', PURPLE), out(s, 'heat-balance')
    s = S(720, 220, 'Four thermometers')
    thermo(s, 80, 20, 100, .6)
    s.circle(250, 100, 34, SKY, INK), s.rope((250, 66), (250, 34), (296, 34), w=3), s.circle(308, 34, 14, '#ffffff', INK), s.line(308, 34, 316, 26, RED, 2)
    s.path('M 400 100 ' + ' '.join(f'L {406 + 8 * i} {84 if i % 2 else 116}' for i in range(10)) + ' L 486 100', BLUE, 2.4), s.t(443, 66, 'Ω', BLUE, 18)
    s.path('M 580 130 L 620 70 L 660 130', RED, 3), s.line(580, 130, 560, 60, BLUE, 3), s.line(660, 130, 680, 60, BLUE, 3), s.circle(620, 44, 16, '#ffffff', INK), s.t(620, 50, 'V')
    for x, a, b in ((80, 'liquid', 'length'), (260, 'gas', 'pressure'), (443, 'platinum wire', 'resistance'), (620, 'thermocouple', 'voltage')):
        s.t(x, 176, a), s.t(x, 198, b, BLUE)
    out(s, 'heat-meters')
    s = S(560, 270, 'Fixed points')
    s.rect(40, 120, 130, 100, WATER, INK, 2)
    for x, y in ((56, 130), (126, 136), (64, 176), (124, 184), (134, 156)):
        s.rect(x, y, 24, 20, '#ffffff', BLUE, 1.6)
    thermo(s, 105, 20, 160, .2, None, BLUE), s.t(105, 246, 'melting ice: 0 °C', BLUE)
    s.rect(370, 120, 130, 100, '#e5e7eb', INK, 2), thermo(s, 435, 20, 160, .85)
    for x in (390, 410, 462, 484):
        s.path(f'M {x} 210 Q {x - 9} 190 {x} 170 Q {x + 9} 150 {x} 132', GREY, 2)
    s.t(435, 246, 'steam: 100 °C', RED), s.line(118, 148, 270, 148, GREY, 1.2, '5 4'), s.line(270, 44, 428, 44, GREY, 1.2, '5 4'), s.dim(270, 148, 270, 44, '100 equal parts', 12), out(s, 'heat-fixed')
    s = S(640, 330, 'Three scales')
    near(-273 * 1.8 + 32, -459, .5)
    for v, t in ((100, 'steam point'), (0, 'ice point'), (-273, 'absolute zero')):
        q = 40 + 260 * (120 - v) / 393
        s.line(80, q, 500, q, GREY, 1, '4 5'), s.t(566, q + 5, t, INK, 14, 'start')
    for x, m, l, c in ((90, ((-273, '−273'), (0, '0'), (100, '100')), '°C', BLUE), (290, ((-273, '0'), (0, '273'), (100, '373')), 'K', GREEN), (490, ((-273, '−459'), (0, '32'), (100, '212')), '°F', ORANGE)):
        ladder(s, x, 40, 260, -273, 120, m, l, c)
    out(s, 'heat-scales')
    s = S(560, 250, 'Body temperature on three scales')
    s.line(80, 40 + 180 * .63, 420, 40 + 180 * .63, RED, 2, '6 4')
    for x, l, c, a, b, t in ((90, '°C', BLUE, '0', '100', '37'), (250, 'K', GREEN, '273', '373', '310'), (410, '°F', ORANGE, '32', '212', '98.6')):
        ladder(s, x, 40, 180, 0, 100, ((0, a), (100, b)), l, c), s.rect(x + 12, 142, 46, 22, '#ffffff', 'none'), s.t(x + 14, 40 + 180 * .63 + 5, t, RED, 17, 'start')
    out(s, 'heat-ex1')
    s = S(640, 100, 'From Fahrenheit to Celsius')
    for x, a, c in ((10, '100.4 °F', ORANGE), (260, '68.4', GREY), (510, '38 °C', BLUE)):
        box(s, x, 20, 120, 56, '', c, 17, a)
    s.arr(138, 48, 0, 112, None, INK), s.t(194, 36, '− 32'), s.arr(388, 48, 0, 112, None, INK), s.t(444, 36, '× 5/9'), out(s, 'heat-ex2')
    s = S(520, 270, 'Any thermometer')
    p = Plot(s, (90, 20, 360, 200), (0, 100), (0, 10), ((0, '0'), (100, '100')), (), 'θ')
    p.seg(0, 2, 100, 8, BLUE, None, 3), p.seg(40, 0, 40, 4.4, RED), p.seg(0, 4.4, 40, 4.4, RED), p.dot(40, 4.4), p.text(40, -.9, 'θ', RED, 15)
    for y, t, c in ((2, 'X₀', INK), (8, 'X₁₀₀', INK), (4.4, 'X at θ', RED)):
        s.t(82, p.P(0, y)[1] + 5, t, c, 14, 'end')
    out(s, 'heat-any')
    s = S(520, 240, 'An unmarked thermometer')
    for x, v, t, c in ((90, 4, 'ice: 0 °C', BLUE), (240, 11, 'room: 35 °C', GREEN), (390, 24, 'steam: 100 °C', RED)):
        s.rect(x - 7, 14, 14, 168, '#ffffff', INK, 1.8), s.rect(x - 4, 182 - 6.5 * v, 8, 6.5 * v, c), s.circle(x, 190, 12, c, INK), s.dim(x + 22, 182 - 6.5 * v, x + 22, 182, f'{v} cm', -8, c), s.t(x, 226, t, c)
    out(s, 'heat-ex3')
    s = S(520, 270, 'A resistance thermometer')
    p = Plot(s, (80, 20, 360, 200), (0, 100), (4.5, 7.5), (0, 20, 40, 60, 80, 100), (5, 6, 7), '°C')
    p.curve(lambda x: 5 + .02 * x), p.seg(45, 4.5, 45, 5.9, RED), p.seg(0, 5.9, 45, 5.9, RED), p.dot(45, 5.9, '5.9 Ω at 45 °C', dy=18), s.t(80, 12, 'Ω'), out(s, 'heat-ex4')
    s = S(600, 290, 'The heating curve of water')
    p = Plot(s, (70, 20, 470, 220), (0, 100), (-40, 140), (), (0, 100), 'heat')
    pts = [(0, -30), (6, 0), (24, 0), (46, 100), (90, 100), (96, 130)]
    s.path('M ' + ' L '.join('%.1f %.1f' % p.P(*q) for q in pts), RED, 3.2)
    for x, y, t, c in ((15, 12, 'melting', BLUE), (68, 112, 'boiling', BLUE), (8, -30, 'ice', GREY), (43, 44, 'water', GREY), (90, 134, 'steam', GREY)):
        p.text(x, y, t, c, 14)
    s.t(70, 12, '°C'), out(s, 'heat-latent')
    rows('heat-ex5', 'Warming and boiling', [('warm 0.5 kg to 100 °C', 157500, BLUE, '157,500 J'), ('boil 0.1 kg away', 226000, RED, '226,000 J')])


# ------------------------------------------------------------------ 05 gas laws
def gases():
    s = S(560, 210, 'Air trapped in a pump')
    s.rect(130, 60, 300, 70, '#f8fafc', INK, 2.6), s.rect(290, 61, 140, 68, SKY), s.rect(276, 62, 14, 66, '#64748b', INK), s.rect(60, 88, 216, 14, '#94a3b8', INK), s.rect(44, 66, 16, 58, '#64748b', INK), s.arr(4, 95, 0, 34, None, RED), s.poly([(430, 80), (470, 74), (482, 95), (470, 116), (430, 110)], '#c68642', INK), s.t(478, 60, 'thumb', GREY, 13)
    q = random.Random(2)
    for _ in range(26):
        s.circle(q.uniform(298, 422), q.uniform(68, 122), 3.4, BLUE)
    s.t(220, 170, 'pressure p', RED), s.t(355, 170, 'volume V', BLUE), s.t(490, 170, 'temperature T', ORANGE), out(s, 'gas-pump')
    s = S(740, 300, "Boyle's law")
    for i, (f, v, p_) in enumerate(((1, '4 L', '100 kPa'), (.5, '2 L', '200 kPa'), (.25, '1 L', '400 kPa'))):
        cylinder(s, 20 + 120 * i, 80, 74, 130, f, (v, p_), n=16)
    p = Plot(s, (450, 40, 240, 190), (0, 5), (0, 450), (1, 2, 4), (100, 200, 400), 'V (L)')
    p.curve(lambda x: 400 / x, .89, 5), [p.dot(v, 400 / v) for v in (1, 2, 4)], s.t(450, 28, 'p (kPa)'), out(s, 'gas-boyle')
    s = S(560, 220, 'The syringe')
    for y, v, t in ((40, 60, '60 cm³, 100 kPa'), (140, 24, '24 cm³, 250 kPa')):
        s.rect(200, y, 240, 40, '#ffffff', INK, 2.2), s.rect(440 - 3.6 * v, y + 1, 3.6 * v, 38, SKY), s.rect(432 - 3.6 * v, y + 2, 8, 36, '#64748b', INK), s.rect(330 - 3.6 * v, y + 14, 102, 12, '#94a3b8', INK), s.rect(440, y + 12, 24, 16, RED, INK), s.t(320, y + 64, t)
    out(s, 'gas-ex1')
    s = S(580, 260, "Charles's law")
    p = Plot(s, (40, 20, 480, 190), (-300, 200), (0, 5), (-273, -100, 0, 100, 200), (), '°C')
    p.seg(-273, 0, 0, 2.73, BLUE, '7 5', 2.4), p.seg(0, 2.73, 200, 4.73, BLUE, None, 3), p.dot(-273, 0, 'absolute zero', RED, -4, -64), p.text(-26, 4.6, 'V', INK, 15), out(s, 'gas-charles')
    s = S(520, 240, 'A balloon in the sun')
    for x, r, a, b in ((110, 58, '300 K', '3.0 litres'), (380, 58 * (3.2 / 3) ** (1 / 3), '320 K', '3.2 litres')):
        s.circle(x, 80, r, HOT if x > 200 else COLD, INK), s.poly([(x - 6, 80 + r + 8), (x + 6, 80 + r + 8), (x, 80 + r)], GREY), s.t(x, 84, a), s.t(x, 176, b)
    s.arr(200, 80, 0, 80, None, ORANGE), s.t(240, 64, 'sun', ORANGE), out(s, 'gas-ex2')
    s = S(420, 250, 'The pressure law')
    s.rect(60, 40, 110, 130, SKY, INK, 3), flame(s, 90, 220), flame(s, 115, 224, 1.2), flame(s, 140, 220)
    for x, y, a in ((60, 80, 180), (60, 130, 180), (170, 80, 0), (170, 130, 0), (115, 40, 90)):
        s.arr(x, y, a, 26, None, RED)
    s.t(230, 90, 'V: the same', GREY, 15, 'start'), s.t(230, 118, 'T: up', ORANGE, 15, 'start'), s.t(230, 146, 'p: up', RED, 15, 'start'), out(s, 'gas-pressure')
    s = S(460, 210, 'A tyre, cold and hot')
    tyre(s, 100, 80, 66, COLD, '27 °C: 300 kPa'), tyre(s, 330, 80, 66, HOT, '57 °C: 330 kPa'), s.arr(186, 80, 0, 56, None, INK), out(s, 'gas-ex3')
    s = S(640, 260, 'One equation, three laws')
    box(s, 190, 10, 260, 66, 'pV ÷ T stays the same', RED, 16, 'general gas equation')
    for x, h, t, c, l in ((10, 'Boyle', 'pV the same', BLUE, 'same T'), (225, 'Charles', 'V ÷ T the same', GREEN, 'same p'), (440, 'pressure law', 'p ÷ T the same', ORANGE, 'same V')):
        box(s, x, 180, 190, 66, t, c, 15, h), arrow(s, 320 + (x - 225) * .4, 80, x + 95, 174, c, 2.2), s.t(320 + (x - 225) * .7 + (-34 if x < 225 else 34), 122, l, c, 13)
    out(s, 'gas-one')
    s = S(420, 300, 'A diesel cylinder')
    cylinder(s, 50, 80, 90, 140, 1, ('2.0 L, 300 K', '100 kPa'), COLD, 22), cylinder(s, 270, 80, 90, 140, .25, ('0.5 L, 600 K', '800 kPa'), HOT, 22, push=True), s.arr(166, 150, 0, 74, None, INK), out(s, 'gas-ex4')
    s = S(560, 250, 'The ideal gas equation')
    gas(s, 190, 50, 180, 130, 16), s.t(280, 30, 'p V = n R T', RED, 22)
    for x, y, t, c, a in ((170, 80, 'p in Pa', RED, 'end'), (170, 130, 'V in m³', BLUE, 'end'), (390, 80, 'n in mol', GREEN, 'start'), (390, 130, 'T in K', ORANGE, 'start')):
        s.t(x, y, t, c, 15, a)
    s.t(280, 212, 'R = 8.31 J/mol K, for every gas', GREY), out(s, 'gas-ideal')
    s = S(480, 260, 'An oxygen cylinder')
    s.path('M 60 80 Q 60 44 96 40 L 96 24 L 114 24 L 114 40 Q 150 44 150 80 L 150 240 L 60 240 Z', INK, 2.4, '#e2e8f0'), s.t(105, 150, 'O₂', BLUE, 22)
    for i, (t, c) in enumerate((('2.0 × 10⁶ Pa', RED), ('0.0125 m³', BLUE), ('300 K', ORANGE), ('10.0 mol', GREEN), ('0.32 kg', INK))):
        s.t(200, 70 + 36 * i, t, c, 17, 'start')
    out(s, 'gas-ex5')


# ------------------------------------------------------------------ 06 kinetic theory
def kinetic():
    s = S(600, 230, 'Molecules at random')
    gas(s, 20, 20, 250, 170, 18, 22), s.t(145, 214, 'in all directions'), s.rect(320, 20, 250, 170, '#f8fafc', INK, 2)
    q, x, y, pts = random.Random(11), 445, 105, []
    for _ in range(26):
        pts.append((x, y))
        x, y = min(555, max(335, x + q.uniform(-44, 44))), min(178, max(34, y + q.uniform(-38, 38)))
    s.rope(*pts, color=ORANGE), s.circle(*pts[-1], 8, '#475569', INK), s.t(445, 214, 'one smoke grain'), out(s, 'kin-what')
    s = S(740, 190, 'Five assumptions')
    for i, t in enumerate(('many, at random', 'almost no volume', 'no pull or push', 'elastic bounce', 'short hits')):
        x = 8 + 146 * i
        s.rect(x, 10, 134, 120, '#f8fafc', INK, 1.8), s.t(x + 67, 156, f'{i + 1}. {t}', size=13)
        c = x + 67
        if i == 0:
            s.parts.pop(-2), gas(s, x, 10, 134, 120, 14, 13)
        if i == 1:
            s.dim(x + 10, 118, x + 124, 118, '', 8), s.circle(c, 64, 2.5, BLUE), s.t(c, 48, 'tiny', BLUE, 12.5)
        if i == 2:
            s.circle(c - 34, 70, 7, BLUE), s.circle(c + 34, 70, 7, BLUE), s.line(c - 22, 70, c + 22, 70, GREY, 1.6, '4 4'), tick(s, c, 70, False, .8)
        if i == 3:
            s.line(x + 116, 24, x + 116, 116, INK, 4), arrow(s, x + 24, 36, x + 108, 66, BLUE, 2.2), arrow(s, x + 108, 74, x + 24, 104, BLUE, 2.2), s.t(x + 40, 74, 'same v', BLUE, 12.5)
        if i == 4:
            s.circle(c, 68, 34, '#ffffff', INK), s.line(c, 68, c, 42, INK, 2.4), s.line(c, 68, c + 12, 46, RED, 2.4)
    out(s, 'kin-five')
    s = S(480, 210, 'A molecule hits a wall')
    s.wall(360, 20, 180, False), arrow(s, 90, 60, 342, 60, BLUE, 3), arrow(s, 342, 140, 90, 140, ORANGE, 3), s.circle(80, 60, 9, BLUE), s.circle(350, 100, 9, GREY), s.circle(80, 140, 9, ORANGE), s.t(210, 48, 'before: + mu', BLUE), s.t(210, 166, 'after: − mu', ORANGE), s.arr(374, 100, 0, 50, 'push', RED), out(s, 'kin-hit')
    s = S(520, 230, "Boyle's law with molecules")
    gas(s, 20, 30, 260, 140, 14, 18, 4), gas(s, 350, 30, 130, 140, 14, 18, 4), s.t(150, 198, 'V, p'), s.t(415, 198, 'V ÷ 2, 2p', RED), out(s, 'kin-boyle')
    s = S(420, 230, 'One molecule in a box')
    s.rect(60, 30, 260, 130, '#f8fafc', INK, 2.4), arrow(s, 76, 80, 312, 80, BLUE, 2.6), arrow(s, 312, 110, 76, 110, ORANGE, 2.6), s.circle(70, 80, 7, BLUE), s.t(190, 70, 'mu', BLUE), s.t(190, 134, '− mu', ORANGE), s.dim(60, 178, 320, 178, 'L', 14), s.t(190, 220, 'a round trip is 2L', GREY), out(s, 'kin-box')
    s = S(420, 220, 'A nitrogen molecule')
    s.rect(60, 30, 260, 130, '#f8fafc', INK, 2.4), s.circle(110, 92, 9, BLUE), s.circle(122, 92, 9, BLUE), arrow(s, 136, 92, 230, 92, BLUE, 2.8), s.t(186, 78, '500 m/s', BLUE), s.arr(322, 92, 0, 40, None, RED), s.t(350, 74, '5.81 × 10⁻²⁰ N', RED, 14, 'start'), s.dim(60, 178, 320, 178, '0.20 m', 14), out(s, 'kin-ex1')
    s = S(420, 270, 'A speed in three directions')
    o, X, Y, Z = (120, 180), (90, 0), (52, -42), (0, -120)
    add = lambda *v: (o[0] + sum(q[0] for q in v), o[1] + sum(q[1] for q in v))  # noqa: E731
    for a, b in (((), X), ((), Y), ((), Z), (X, Y), (Y, X), (X, Z), (Z, X), (Y, Z), (Z, Y)):
        s.line(*add(*([a] if a else [])), *add(*([a] if a else []), b), GREY, 1.1, '4 4')
    for a, b, c in ((add(X, Y), Z, 0), (add(X, Z), Y, 0), (add(Y, Z), X, 0)):
        s.line(*a, a[0] + b[0], a[1] + b[1], GREY, 1.1, '4 4')
    for v, t, c, d in ((X, 'u', BLUE, (4, 20)), (Y, 'v', GREEN, (18, 6)), (Z, 'w', ORANGE, (-14, 6))):
        arrow(s, *o, *add(v), c, 3), s.t(add(v)[0] + d[0], add(v)[1] + d[1], t, c, 16)
    arrow(s, *o, *add(X, Y, Z), RED, 3.4), s.t(add(X, Y, Z)[0] + 14, add(X, Y, Z)[1], 'c', RED, 17), s.t(210, 236, 'c² = u² + v² + w², and on average each is a third', INK, 14), out(s, 'kin-third')
    s = S(640, 110, 'Square, mean, root')
    for i, (h, t, c) in enumerate((('S: square', 'square each speed', BLUE), ('M: mean', 'add, divide by N', GREEN), ('R: root', 'take the root', ORANGE))):
        box(s, 10 + 215 * i, 16, 176, 66, t, c, 14.5, h)
        if i:
            s.arr(-26 + 215 * i, 49, 0, 32, None, INK)
    out(s, 'kin-rms')
    s = S(460, 260, 'Mean and rms')
    p = Plot(s, (60, 20, 300, 200), (0, 4), (0, 560), (), (100, 200, 300, 400, 500), ' ')
    s.t(60, 10, 'm/s', size=13)
    for i, v in enumerate((300, 400, 500)):
        a, b = p.P(i + .6, v), p.P(i + 1.2, 0)
        s.rect(a[0], a[1], b[0] - a[0], b[1] - a[1], BLUE)
    p.seg(0, 400, 3.9, 400, GREEN, None, 2.4), p.seg(0, 408, 3.9, 408, RED, None, 2.4), s.t(368, p.P(0, 400)[1] + 18, 'mean 400', GREEN, 14, 'start'), s.t(368, p.P(0, 408)[1] - 5, 'rms 408', RED, 14, 'start'), out(s, 'kin-ex2')
    rows('kin-ex3', 'How fast air molecules are', [('air molecules', 502, BLUE, '502 m/s'), ('sound', 340, GREEN, '340 m/s'), ('a jet liner', 250, ORANGE, '250 m/s')])
    s = S(520, 220, 'Cold gas and hot gas')
    gas(s, 20, 20, 210, 150, 12, 9, 4, BLUE), gas(s, 280, 20, 210, 150, 12, 26, 4, RED), s.t(125, 200, 'cold: slow', BLUE), s.t(385, 200, 'hot: fast', RED), out(s, 'kin-temp')
    v = [sqrt(3 * 8.31 * 300 / M) for M in (.002, .004, .028, .032)]
    rows('kin-ex4', 'Four gases at 27 °C', [(n, round(a), c, f'{a:,.0f} m/s') for n, a, c in zip(('hydrogen (0.002)', 'helium (0.004)', 'nitrogen (0.028)', 'oxygen (0.032)'), v, (ORANGE, GREEN, PURPLE, BLUE))])
    s = S(500, 260, 'Speed and temperature')
    p = Plot(s, (60, 20, 360, 190), (0, 1400), (0, 2.4), (300, 600, 900, 1200), (1, 2), 'K')
    p.curve(lambda t: sqrt(t / 300)), p.seg(300, 0, 300, 1, RED), p.seg(1200, 0, 1200, 2, RED), p.dot(300, 1, 'c', dy=-14), p.dot(1200, 2, '2c', dy=-14), out(s, 'kin-ex5')


# ------------------------------------------------------------------ 07 conduction
def slab(s, x, y, w, h, a='#cbd5e1', d=34):
    """A slab seen a little from the side; the front face is the thickness."""
    s.poly([(x, y), (x + d, y - d * .7), (x + w + d, y - d * .7), (x + w, y)], '#f1f5f9'), s.poly([(x + w, y), (x + w + d, y - d * .7), (x + w + d, y + h - d * .7), (x + w, y + h)], COLD), s.rect(x, y, w, h, a, INK, 2)


def grad(s, x, y, w, h, c1=(239, 68, 68), c2=(59, 130, 246), n=40):
    for i in range(n):
        q = [int(a + (b - a) * i / (n - 1)) for a, b in zip(c1, c2)]
        s.rect(x + w * i / n, y, w / n + .6, h, '#%02x%02x%02x' % tuple(q))
    s.rect(x, y, w, h, 'none', INK, 2)


def conduct():
    s = S(560, 290, 'Three ways of travelling')
    s.rope((120, 60), (120, 180), (340, 180), (340, 60), w=5), s.rect(123, 80, 214, 98, WATER), [flame(s, x, 236) for x in (180, 230, 280)]
    for x, d in ((180, 1), (280, -1)):
        s.path(f'M {230 - d * 8} 160 L {230 - d * 8} 104 Q {230 - d * 10} 94 {x} 98 Q {x - d * 30} 100 {x - d * 30} 130 Q {x - d * 30} 160 {x} 162', RED, 2.4)
        arrow(s, x, 162, 230 - d * 14, 162, RED, 2.4)
    s.t(358, 118, 'convection', RED, 15, 'start'), s.arr(230, 196, 90, 24, None, ORANGE, w=4), s.t(358, 186, 'conduction', ORANGE, 15, 'start')
    for a in (-20, 0, 20):
        s.path('M ' + ' L '.join('%.1f %.1f' % (306 + t * cos(rad(a)) + 4 * sin(t / 3) * sin(rad(a)), 222 - t * sin(rad(a)) + 4 * sin(t / 3) * cos(rad(a))) for t in range(14, 66)), PURPLE, 2)
    s.t(382, 228, 'radiation', PURPLE, 15, 'start'), out(s, 'con-three')
    s = S(600, 300, 'Temperature along a bar')
    grad(s, 90, 30, 400, 50), s.t(76, 60, 'hot', RED, 15, 'end'), s.t(504, 60, 'cold', BLUE, 15, 'start'), s.arr(240, 55, 0, 100, None, '#ffffff', w=4)
    p = Plot(s, (90, 110, 400, 150), (0, 1), (0, 110), (), (), 'distance')
    p.seg(0, 100, 1, 20, RED, None, 3), p.seg(.3, 76, .7, 76), p.seg(.7, 76, .7, 44), p.text(.5, 82, 'length', GREY), s.t(p.P(.71, 0)[0] + 4, p.P(0, 58)[1], 'drop', GREY, 13, 'start'), s.t(90, 102, 'θ', RED, 15), out(s, 'con-bar')
    s = S(460, 240, 'A slab')
    slab(s, 150, 60, 110, 130, '#fecaca'), s.arr(70, 125, 0, 70, None, RED, w=5), s.t(100, 108, 'Q ÷ t', RED), s.arr(300, 112, 0, 70, None, RED, w=5), s.t(134, 60, 'θ₁', RED, 16, 'end'), s.t(306, 60, 'θ₂', BLUE, 16, 'start'), s.t(277, 128, 'A', INK, 17), s.dim(150, 206, 260, 206, 'L', 14), out(s, 'con-slab')
    s = S(640, 270, 'Conductivities on a scale of tens')
    data = (('copper', 400), ('aluminium', 200), ('steel', 50), ('concrete', 1), ('glass', .8), ('wood', .15), ('foam, still air', .025))
    X = lambda v: 160 + 90 * (math.log10(v) + 2)  # noqa: E731
    for e in range(-2, 4):
        s.line(X(10 ** e), 10, X(10 ** e), 236, '#e5e7eb', 1), s.t(X(10 ** e), 254, f'{10 ** e:g}', GREY, 12.5)
    for i, (n, v) in enumerate(data):
        s.t(150, 32 + 32 * i, n, anchor='end'), s.rect(160, 16 + 32 * i, X(v) - 160, 22, (ORANGE, BLUE)[i > 2]), s.t(X(v) + 8, 32 + 32 * i, f'{v:g}', GREY, 13, 'start')
    out(s, 'con-k')
    s = S(480, 220, 'A window')
    s.rect(200, 20, 26, 150, '#bae6fd', INK, 2), s.t(110, 60, 'outside', GREY), s.t(110, 90, '30 °C', RED, 18), s.t(320, 60, 'inside', GREY), s.t(320, 90, '22 °C', BLUE, 18), s.arr(130, 130, 0, 160, None, RED, w=5), s.t(350, 135, '2400 W', RED, 16), s.dim(200, 186, 226, 186, '4 mm', 15), out(s, 'con-ex1')
    s = S(560, 160, 'A lagged bar')
    s.rect(80, 24, 380, 74, '#fef3c7', GREY, 1.6), grad(s, 80, 42, 380, 38), s.t(68, 66, '100 °C', RED, 15, 'end'), s.t(472, 66, '20 °C', BLUE, 15, 'start'), s.arr(200, 61, 0, 90, None, '#ffffff', w=4), s.t(330, 66, '25.6 W', '#ffffff', 15), s.dim(80, 116, 460, 116, '0.50 m', 14), out(s, 'con-ex2')
    s = S(520, 260, 'The base of a pot')
    s.rect(80, 20, 260, 110, WATER), s.rope((80, 20), (80, 130)), s.rope((340, 20), (340, 130)), s.rect(80, 130, 260, 26, METAL, INK, 2), [flame(s, x, 214) for x in (130, 210, 290)], s.t(210, 80, 'water at 100 °C', BLUE), s.dim(356, 130, 356, 156, '3.0 mm', -10)
    for x in (130, 210, 290):
        s.arr(x, 166, 90, 46, None, RED, w=4)
    s.t(420, 200, '1130 W', RED, 17), s.t(210, 238, 'the outside is only 0.565 °C hotter', GREY), out(s, 'con-ex3')
    s = S(560, 260, 'Two layers')
    s.rect(160, 20, 90, 180, '#d1d5db', INK, 2), s.rect(250, 20, 90, 180, '#fef3c7', INK, 2), s.t(205, 224, 'concrete'), s.t(295, 224, 'foam'), s.rope((80, 46), (160, 46), (250, 56), (340, 170), (430, 170), color=RED, w=3.4), s.t(100, 36, 'θ₁', RED, 16), s.t(420, 160, 'θ₂', BLUE, 16), s.arr(60, 120, 0, 90, None, ORANGE, w=5), s.arr(350, 80, 0, 90, None, ORANGE, w=5), s.t(100, 146, 'same', ORANGE, 13), s.t(394, 106, 'same', ORANGE, 13), out(s, 'con-two')
    rows('con-ex4', 'The heat that gets in', [('concrete only', 3600, RED, '3600 W'), ('concrete and foam', 171, GREEN, '171 W')])
    s = S(600, 300, 'Two bars joined')
    s.rect(80, 20, 200, 44, '#fdba74', INK, 2), s.rect(280, 20, 200, 44, METAL, INK, 2), s.t(180, 47, 'copper'), s.t(380, 47, 'steel')
    p = Plot(s, (80, 90, 400, 170), (0, 2), (0, 115), (), (10, 90, 100), 'distance')
    p.seg(0, 100, 1, 90, RED, None, 3.2), p.seg(1, 90, 2, 10, RED, None, 3.2), p.seg(1, 0, 1, 90), p.dot(1, 90, 'joint: 90 °C'), out(s, 'con-ex5')
    s = S(700, 230, 'Two ways of measuring k')
    s.rect(20, 40, 50, 90, '#e5e7eb', INK, 2), s.t(45, 90, 'steam', size=12.5), s.rect(70, 60, 210, 50, '#fdba74', INK, 2), s.rect(280, 40, 50, 90, WATER, INK, 2), s.t(305, 90, 'water', size=12.5), thermo(s, 130, 6, 46, .8), thermo(s, 220, 6, 46, .4, None, BLUE), s.t(175, 166, "Searle's bar: long"), s.t(175, 188, 'for good conductors', GREY)
    s.rect(440, 30, 200, 44, '#e5e7eb', INK, 2), s.t(540, 57, 'steam chest', size=13), s.rect(440, 74, 200, 12, '#fef3c7', INK, 2), s.rect(440, 86, 200, 26, METAL, INK, 2), s.t(540, 104, 'metal plate', size=13), s.t(434, 84, 'disc', ORANGE, 13, 'end'), s.t(540, 166, "Lees' disc: thin and wide"), s.t(540, 188, 'for bad conductors', GREY), out(s, 'con-lab')


# ------------------------------------------------------------------ 08 first law
def pvplot(n, title, box_, xr, yr, xt=(), yt=()):
    s = S(560, 290, title)
    p = Plot(s, box_, xr, yr, xt, yt, 'V')
    s.t(box_[0], box_[1] - 10, 'p', size=15)
    return s, p


def first():
    s = S(460, 280, 'A jumping lid')
    s.rope((110, 90), (110, 190), (290, 190), (290, 90), w=5), s.rect(113, 120, 174, 68, WATER), s.poly([(100, 66), (300, 46), (302, 54), (102, 74)], METAL), s.circle(200, 48, 9, '#64748b', INK), [flame(s, x, 246) for x in (160, 200, 240)]
    for x in (140, 170, 230, 260):
        s.path(f'M {x} 116 Q {x - 8} 104 {x} 94 Q {x + 8} 86 {x} 78', GREY, 2)
    s.arr(200, 34, 90, 26, None, GREEN), s.t(330, 40, 'work out', GREEN, 15, 'start'), s.t(330, 226, 'heat in', RED, 15, 'start'), out(s, 'law-lid')
    s = S(520, 250, 'The zeroth law')
    s.rect(30, 130, 130, 80, HOT, INK, 2), s.rect(330, 130, 130, 80, HOT, INK, 2), s.t(95, 176, 'soup (A)'), s.t(395, 176, 'tea (B)'), thermo(s, 245, 20, 80, .7, 'C'), arrow(s, 226, 100, 150, 126, BLUE, 2.4), arrow(s, 264, 100, 340, 126, BLUE, 2.4), s.t(168, 96, 'same', BLUE, 13), s.t(322, 96, 'same', BLUE, 13), s.line(164, 170, 326, 170, RED, 2.4, '7 5'), s.t(245, 160, 'so: same', RED), out(s, 'law-zero')
    s = S(520, 220, 'Internal energy')
    gas(s, 20, 20, 210, 150, 12, 9, 4, BLUE), gas(s, 280, 20, 210, 150, 12, 24, 4, RED), s.t(125, 200, 'low T, small U', BLUE), s.t(385, 200, 'high T, big U', RED), out(s, 'law-u')
    s = S(560, 220, 'The first law')
    s.rect(200, 40, 150, 110, SKY, INK, 2.4), s.t(275, 90, 'ΔU', BLUE, 22), s.t(275, 116, 'what stays', GREY, 13), s.arr(70, 95, 0, 120, None, RED, w=6), s.t(120, 78, 'heat Q in', RED), s.arr(360, 95, 0, 120, None, GREEN, w=6), s.t(424, 78, 'work W out', GREEN), s.t(275, 186, 'ΔU = Q − W', INK, 19), out(s, 'law-first')
    split('law-ex1', 'Heat in, work out', ('heat in', 500), [('work out', 200, GREEN, 'out'), ('kept, ΔU', 300, BLUE, 'keep')])
    split('law-ex2', 'A hot pump', ('work in', 60), [('heat out', 15, RED, 'out'), ('kept, ΔU', 45, BLUE, 'keep')], mid='air')
    s = S(640, 280, 'Work and the area under the graph')
    cylinder(s, 40, 90, 110, 140, .7, None, n=18), s.line(40, 194 - 26, 150, 194 - 26, GREY, 1.4, '5 4'), s.dim(170, 132, 170, 168, 'd', -10), s.arr(95, 200, 90, 48, None, RED), s.t(28, 188, 'pA', RED), s.line(38, 188, 90, 188, RED, 1.2)
    p = Plot(s, (320, 40, 260, 190), (0, 6), (0, 5), (), (), 'V')
    p.shade(lambda v: 3, 2, 5, GREEN), p.seg(2, 3, 5, 3, BLUE, None, 3.2), p.seg(2, 0, 2, 3), p.seg(5, 0, 5, 3), p.text(3.5, 1.3, 'W = p ΔV', GREEN, 15), s.t(320, 30, 'p', size=15), out(s, 'law-work')
    s, p = pvplot('x', 'A rising piston', (80, 30, 380, 200), (0, .02), (0, 3), ((.01, '0.010'), (.015, '0.015')), (1, 2))
    p.shade(lambda v: 2, .01, .015, GREEN), p.seg(.01, 2, .015, 2, BLUE, None, 3.4), p.seg(.01, 0, .01, 2), p.seg(.015, 0, .015, 2), p.text(.0125, .9, '1000 J', GREEN, 16), s.t(80, 264, 'p in 10⁵ Pa, V in m³', GREY, 13, 'start'), out(s, 'law-ex3')
    s, p = pvplot('x', 'Four changes from one state', (60, 30, 400, 220), (0, 6), (0, 5))
    p.seg(2, 3, 5, 3, ORANGE, None, 3), p.seg(2, 3, 2, 4.8, PURPLE, None, 3), p.curve(lambda v: 6 / v, 2, 5.4, RED, 3), p.curve(lambda v: 3 * (2 / v) ** (5 / 3), 2, 5.4, BLUE, 3), p.dot(2, 3, None, INK)
    for x, y, t, c in ((4, 3.2, 'isobaric', ORANGE), (1.2, 4.4, 'isochoric', PURPLE), (4.5, 1.62, 'isothermal', RED), (3.2, .75, 'adiabatic', BLUE)):
        p.text(x, y, t, c, 14.5)
    out(s, 'law-four')
    s = S(620, 240, 'Adiabatic and isothermal')
    for x, a, b, c, d in ((40, None, 'W = 120 J', 'ΔU = −120 J', 'no heat: it cools'), (360, 'Q = 80 J', 'W = 80 J', 'ΔU = 0', 'same temperature')):
        s.rect(x + 50, 40, 110, 90, SKY, INK, 2.4), s.t(x + 105, 90, c, BLUE, 14), s.arr(x + 178, 85, 0, 44, None, GREEN, w=5), s.t(x + 214, 66, b, GREEN, 13.5), s.t(x + 105, 160, d, GREY)
        if a:
            s.arr(x - 2, 85, 0, 46, None, RED, w=5), s.t(x + 14, 66, a, RED, 13.5)
        else:
            s.rect(x + 40, 30, 130, 110, 'none', ORANGE, 5)
    s.t(145, 186, 'wrapped', ORANGE, 13), out(s, 'law-ex4')
    s, p = pvplot('x', 'A cycle', (60, 30, 400, 220), (0, 6), (0, 5))
    pts = [p.P(3 + 1.7 * cos(rad(a)) - .5 * sin(rad(a)), 2.6 + 1.4 * sin(rad(a)) - .5 * cos(rad(a))) for a in range(0, 361, 6)]
    s.poly(pts, '#bbf7d0', BLUE, 3), arrow(s, *pts[17], *pts[14], BLUE, 3), arrow(s, *pts[47], *pts[44], BLUE, 3), p.text(3, 2.5, 'net work', GREEN, 16), out(s, 'law-cycle')
    s, p = pvplot('x', 'A rectangular loop', (80, 30, 380, 210), (0, 6), (0, 400), (2, 5), (100, 300))
    a, b = p.P(2, 300), p.P(5, 100)
    s.rect(*a, b[0] - a[0], b[1] - a[1], '#bbf7d0', BLUE, 3), p.text(3.5, 190, '600 J', GREEN, 18), arrow(s, p.P(3.2, 300)[0], a[1], p.P(3.8, 0)[0], a[1], BLUE, 3), arrow(s, p.P(3.8, 0)[0], b[1], p.P(3.2, 0)[0], b[1], BLUE, 3), s.t(80, 276, 'p in kPa, V in litres', GREY, 13, 'start'), out(s, 'law-ex5')


# ------------------------------------------------------------------ 28 engines
def cup(s, x, y, c='#b45309', steam=True):
    s.path(f'M {x - 40} {y} L {x - 30} {y + 50} Q {x} {y + 60} {x + 30} {y + 50} L {x + 40} {y} Z', INK, 2, c), s.path(f'M {x + 38} {y + 10} Q {x + 62} {y + 14} {x + 56} {y + 30} Q {x + 48} {y + 42} {x + 32} {y + 38}', INK, 2.6)
    if steam:
        for d in (-14, 6):
            s.path(f'M {x + d} {y - 6} Q {x + d - 7} {y - 16} {x + d} {y - 24} Q {x + d + 7} {y - 32} {x + d} {y - 40}', GREY, 2)


def machine(n, title, top, mid, right, bottom, back=False):
    """The energy flow of an engine, or of a fridge when back is set."""
    s = S(480, 330, title)
    s.rect(100, 10, 220, 46, HOT, INK, 2), s.rect(100, 260, 220, 46, COLD, INK, 2), s.circle(210, 158, 44, '#f8fafc', INK), s.t(210, 163, mid, size=15), s.t(210, 39, top[0]), s.t(210, 289, bottom[0])
    if back:
        s.arr(210, 256, 90, 50, None, BLUE, w=9), s.arr(210, 112, 90, 50, None, RED, w=12), s.arr(346, 158, 180, 84, None, GREEN, w=5), s.t(354, 163, right, GREEN, 15, 'start')
    else:
        s.arr(210, 60, -90, 50, None, RED, w=12), s.arr(210, 204, -90, 50, None, BLUE, w=8), s.arr(258, 158, 0, 84, None, GREEN, w=5), s.t(350, 163, right, GREEN, 15, 'start')
    s.t(230, 92, top[1], RED, 15, 'start'), s.t(230, 236, bottom[1], BLUE, 15, 'start'), out(s, n)


def engines():
    s = S(600, 200, 'Tea cools by itself')
    cup(s, 80, 60), cup(s, 230, 60, '#d6b48a', False), s.arr(134, 90, 0, 44, None, GREEN), s.t(155, 146, 'always', GREEN, 15), cup(s, 390, 60, '#d6b48a', False), cup(s, 540, 60), s.arr(446, 90, 0, 40, None, RED), s.t(465, 146, 'never', RED, 15), tick(s, 155, 172, True, .8), tick(s, 465, 172, False, .8), out(s, 'eng-tea')
    machine('eng-flow', 'A heat engine', ('source: hot', 'heat in'), 'engine', 'work', ('sink: cold', 'heat thrown away'))
    machine('eng-ex1', 'A small engine', ('source', '2000 J'), '30%', '600 J', ('sink', '1400 J'))
    split('eng-ex2', 'A generator', ('petrol', 10), [('electricity', 2.5, GREEN, 'out'), ('noise and hot air', 7.5, RED, 'out')], 'kW', '25%')
    s, p = pvplot('x', "Carnot's loop", (60, 30, 420, 220), (0, 6.2), (0, 1.05))
    k, g = 2 ** 1.5, 5 / 3
    f = [(1, 1.8, lambda v: 1 / v, RED), (1.8, 1.8 * k, lambda v: 1 / 1.8 * (1.8 / v) ** g, GREEN), (1.8 * k, k, lambda v: .5 / v, BLUE), (k, 1, lambda v: (1 / v) ** g, ORANGE)]
    loop_ = [p.P(a + (b - a) * i / 40, q(a + (b - a) * i / 40)) for a, b, q, _ in f for i in range(41)]
    s.poly(loop_, '#f0fdf4', 'none')
    for a, b, q, c in f:
        p.curve(q, min(a, b), max(a, b), c, 3.2)
        m = (a + b) / 2
        h = -.02 * (b - a)
        arrow(s, *p.P(m + h, q(m + h)), *p.P(m, q(m)), c, 3.2)
    for x, y, t, c in ((2.0, .86, '1. hot, expands', RED), (3.9, .36, '2. wrapped, expands', GREEN), (3.1, .05, '3. cold, squeezed', BLUE), (.95, .36, '4. wrapped,', ORANGE), (.95, .29, 'squeezed', ORANGE)):
        p.text(x, y, t, c, 13)
    out(s, 'eng-carnot')
    s = S(560, 130, 'The limit')
    s.t(150, 40, 'best possible', anchor='end'), s.rect(160, 20, 250, 30, GREEN), s.t(420, 41, '50%', GREEN, 16, 'start'), s.t(150, 94, 'promised', anchor='end'), s.rect(160, 74, 300, 30, '#fecaca', RED, 1.6), s.t(470, 95, '60%', RED, 16, 'start'), s.line(160, 74, 460, 104, RED, 2.4), s.line(410, 10, 410, 114, INK, 2, '6 4'), out(s, 'eng-ex3')
    machine('eng-fridge', 'A fridge', ('warm kitchen', 'heat out'), 'fridge', 'work', ('cold food', 'heat taken'), True)
    machine('eng-ex4', 'Cold drinks', ('kitchen', '400 J'), 'COP 3', '100 J', ('drinks', '300 J'), True)
    s = S(560, 210, 'Order and disorder')
    q = random.Random(4)
    for x in (20, 310):
        s.rect(x, 20, 220, 140, '#f8fafc', INK, 2)
    for i in range(30):
        s.circle(32 + 11 * (i % 6), 32 + 11 * (i // 6), 4.4, BLUE), s.circle(q.uniform(320, 520), q.uniform(30, 150), 4.4, BLUE)
    s.arr(252, 90, 0, 46, None, INK), s.t(130, 188, 'low entropy', BLUE), s.t(420, 188, 'high entropy', RED), out(s, 'eng-spread')
    s = S(560, 210, 'Ice melts')
    s.rect(20, 20, 200, 130, '#eff6ff', INK, 2), s.rect(330, 20, 200, 130, WATER, INK, 2)
    for i in range(8):
        for j in range(5):
            s.circle(36 + 24 * i, 36 + 24 * j, 6, BLUE), s.circle(q.uniform(342, 518), q.uniform(32, 138), 6, BLUE)
    s.arr(234, 84, 0, 80, None, RED), s.t(274, 70, '168,000 J', RED, 13), s.t(274, 110, '+615 J/K', GREEN, 15), s.t(120, 180, 'ice at 273 K'), s.t(430, 180, 'water at 273 K'), out(s, 'eng-ex5')
    s = S(520, 190, 'Heat runs downhill')
    s.rect(20, 30, 140, 90, HOT, INK, 2), s.rect(340, 30, 140, 90, COLD, INK, 2), s.t(90, 80, '400 K', size=17), s.t(410, 80, '300 K', size=17), s.arr(170, 75, 0, 160, None, RED, w=5), s.t(250, 60, '1200 J', RED, 15), s.t(90, 150, '−3 J/K', RED, 16), s.t(410, 150, '+4 J/K', GREEN, 16), s.t(250, 150, 'total: +1 J/K', INK, 16), out(s, 'eng-ex6')


# ------------------------------------------------------------------ 29 elasticity
def hang(s, x, L, w, lab, k=1.0):
    s.line(x - 34, 20, x + 34, 20, INK, 4), spring(s, x, 20, 20 + L), s.block(x, 20 + L + 18 * k, 46 * k + 10, 36 * k, lab, size=13)


def elastic():
    s = S(640, 200, 'Elastic and plastic')
    for y, c, n, L in ((50, '#fca5a5', 'rubber: goes back', 70), (140, '#f9a8d4', 'chewing gum: stays', 170)):
        s.rect(20, y, 70, 22, c, INK, 2), s.arr(104, y + 11, 0, 36, None, GREY), s.rect(160, y + 5, 170, 12, c, INK, 2), s.arr(346, y + 11, 0, 36, None, GREY), s.rect(400, y if L == 70 else y + 5, L, 22 if L == 70 else 12, c, INK, 2), s.t(485, y - 12, n)
    s.t(245, 28, 'pulled', GREY, 13), out(s, 'ela-gum')
    s = S(720, 290, "Hooke's law")
    for i, (L, t) in enumerate(((80, None), (120, 'W'), (160, '2W'))):
        x = 60 + 110 * i
        if t:
            hang(s, x, L, 0, t)
        else:
            s.line(x - 34, 20, x + 34, 20, INK, 4), spring(s, x, 20, 100)
    s.line(20, 100, 330, 100, GREY, 1.2, '5 4'), s.dim(212, 100, 212, 140, 'e', -8), s.dim(326, 100, 326, 180, '2e', -8)
    p = Plot(s, (430, 40, 220, 190), (0, 5), (0, 5), (), (), 'e')
    p.seg(0, 0, 4.4, 4.4, BLUE, None, 3), p.dot(2, 2), p.dot(4, 4), s.t(430, 28, 'F', size=15), out(s, 'ela-hooke')
    s = S(440, 270, 'A kitchen scale')
    s.line(20, 100, 400, 100, GREY, 1.2, '5 4'), s.line(26, 20, 94, 20, INK, 4), spring(s, 60, 20, 100), hang(s, 180, 108, 0, '4 N', .8), hang(s, 310, 150, 0, '10 N'), s.dim(226, 100, 226, 128, '2 cm', -8), s.dim(356, 100, 356, 170, '5 cm', -8), out(s, 'ela-ex1')
    s = S(460, 290, 'A wire under a pull')
    s.line(50, 20, 150, 20, INK, 4), s.rect(88, 20, 24, 160, '#94a3b8', INK, 2), s.rect(88, 180, 24, 34, '#fecaca', RED, 2), s.arr(100, 216, -90, 46, 'F', RED), s.dim(66, 20, 66, 180, 'L', 10), s.dim(66, 180, 66, 214, 'e', 10, RED), s.add(f'<ellipse cx="270" cy="70" rx="34" ry="14" fill="{SKY}" stroke="{INK}" stroke-width="2"/>'), s.t(270, 75, 'A'), s.t(270, 108, 'its cross-section', GREY, 13), s.t(230, 160, 'stress = F ÷ A', BLUE, 16, 'start'), s.t(230, 192, 'strain = e ÷ L', GREEN, 16, 'start'), out(s, 'ela-wire')
    s = S(520, 280, 'Three moduli')
    p = Plot(s, (60, 30, 360, 200), (0, 1), (0, 200), (), (), 'strain')
    for E, n, c in ((200, 'steel', BLUE), (120, 'copper', ORANGE), (70, 'aluminium', GREY)):
        p.seg(0, 0, .95, .95 * E, c, None, 3), s.t(p.P(.97, 0)[0], p.P(0, .95 * E)[1] + 5, n, c, 14, 'start')
    s.t(60, 20, 'stress', size=14), out(s, 'ela-young')
    K.OUT = IMG
    K.chain('ela-ex2', 'From force to extension', [('100 N', 'on 1 mm²'), ('stress', '1.0 × 10⁸ Pa'), ('strain', '5.0 × 10⁻⁴'), ('extension', '1 mm in 2 m')], h=74, W=700)
    s = S(420, 280, 'Measuring a wire')
    s.line(40, 20, 160, 20, INK, 4), s.line(100, 20, 100, 200, '#b45309', 3), s.block(100, 224, 60, 44, '50 N', size=13), s.dim(60, 20, 60, 200, '3.0 m', 10), s.rect(130, 150, 26, 80, '#ffffff', INK, 1.6)
    for i in range(9):
        s.line(130, 156 + 8.5 * i, 140 if i % 4 else 148, 156 + 8.5 * i, INK, 1.2)
    s.line(100, 196, 132, 196, RED, 2), s.t(170, 160, 'longer by 2.5 mm', RED, 14, 'start'), s.t(170, 60, '0.80 mm thick', GREY, 14, 'start'), out(s, 'ela-ex3')
    s = S(640, 320, 'A stress–strain graph')
    p = Plot(s, (60, 30, 500, 240), (0, 10), (0, 10), (), (), 'strain')
    pts = [(0, 0), (1.5, 6), (1.75, 6.6), (2, 6.8), (2.3, 6.4), (2.8, 6.4)] + [(2.8 + .2 * i, 6.4 + 2.6 * sin(pi / 2 * i / 18)) for i in range(1, 19)] + [(6.4 + .2 * i, 9 - 2 * (i / 11) ** 2) for i in range(1, 12)]
    s.path('M ' + ' L '.join('%.1f %.1f' % p.P(*q) for q in pts), BLUE, 3.4)
    for i, (q, t, dx, dy, a) in enumerate((((1.5, 6), 'limit of proportionality', 14, 12, 'start'), ((1.75, 6.6), 'elastic limit', -10, -2, 'end'), ((2, 6.8), 'yield point', 0, -14, 'middle'), ((6.4, 9), 'highest stress', 0, -12, 'middle'), ((8.6, 7), 'breaks', 12, 6, 'start'))):
        x, y = p.P(*q)
        s.circle(x, y, 5, RED, '#ffffff'), s.t(x + dx, y + dy, t, RED, 13, a)
    s.t(p.P(.62, 0)[0], p.P(0, 1.1)[1], 'elastic', GREEN, 14, 'start')
    p.text(5.4, 3, 'plastic: it stays longer', ORANGE, 14), p.seg(1.85, 0, 1.85, 5), s.t(60, 20, 'stress', size=14), out(s, 'ela-curve')
    for n, F, x, h, w in (('ela-shear', 'F', 'x', 'h', None), ('ela-ex4', '500 N', '1.0 mm', '20 mm', None)):
        s = S(460, 220, 'A shear')
        s.poly([(100, 160), (300, 160), (340, 60), (140, 60)], '#fdba74'), s.poly([(100, 160), (300, 160), (300, 60), (100, 60)], 'none', GREY, 1.4), s.arr(170, 46, 0, 90, None, RED), s.t(160, 51, F, RED, 15, 'end'), s.ground(60, 360, 160), s.dim(300, 46, 340, 46, x, -12), s.dim(82, 60, 82, 160, h, 10), out(s, n)
    s = S(500, 240, 'Pressed from all sides')
    s.rect(20, 20, 430, 190, WATER)
    s.circle(140, 115, 50, '#fecaca', INK), s.circle(330, 115, 50, 'none', GREY), s.circle(330, 115, 40, '#fca5a5', INK)
    for a in range(0, 360, 45):
        arrow(s, *at(330, 115, a, 84), *at(330, 115, a, 46), RED, 2.6)
    s.t(140, 120, 'V'), s.t(330, 120, 'V − ΔV', size=13), out(s, 'ela-bulk')
    rows('ela-ex5', 'Water under great pressure', [('at the surface', 1, BLUE, '1.00 m³'), ('at the bottom of the sea', .98, RED, '0.98 m³')])
    s = S(440, 260, 'Energy in a spring')
    p = Plot(s, (60, 30, 300, 180), (0, 5), (0, 5), (), (), 'e')
    p.shade(lambda x: x, 0, 4, GREEN), p.seg(0, 0, 4.6, 4.6, BLUE, None, 3), p.seg(4, 0, 4, 4), p.seg(0, 4, 4, 4), p.text(2.75, 1.1, '½ F e', GREEN, 16), s.t(52, p.P(0, 4)[1] + 5, 'F', INK, 15, 'end'), out(s, 'ela-energy')
    s = S(560, 200, 'A catapult')
    s.path('M 210 180 L 210 120 L 184 60 M 210 120 L 236 60', '#92400e', 9), s.line(184, 62, 70, 96, RED, 3.4), s.line(236, 62, 70, 96, RED, 3.4), s.circle(66, 96, 11, '#94a3b8', INK), s.dim(66, 130, 206, 130, '0.20 m', 14), s.t(60, 66, '10 J', GREEN, 17), s.circle(330, 80, 11, '#94a3b8', INK), s.arr(346, 80, 0, 110, '20 m/s', RED), out(s, 'ela-ex6')


if __name__ == '__main__':
    check()
    import physics_102_fluids as fl
    for f in (heat, gases, kinetic, conduct, first, engines, elastic, fl.pressure, fl.buoyancy, fl.bernoulli, fl.tension, fl.viscosity):
        f()
    print(f'{P1.SEEN} answers found in the lessons')
