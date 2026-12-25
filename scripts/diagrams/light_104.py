"""Check the numbers in the three light lessons of physics, then draw their pictures.

    python3 scripts/diagrams/light_104.py

Run from the vault root. Lessons: physics/21 to 23. Snell's law is checked by finding the quickest way for the light, lenses by
following real rays through two round faces, and fringes by adding waves, so nothing here trusts the formulas in the lessons.
Output: physics/images/lig-*, len-* and wop-*.svg.
"""
import cmath
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import physics_101 as P1  # noqa: E402
from physics_101 import said  # noqa: E402
from physics_102 import BLUE, GREEN, GREY, INK, METAL, ORANGE, PURPLE, RED, WATER, Plot, S, arrow, at, cos, near, out, pi, rad, sin, sqrt  # noqa: E402
from society_kit import person  # noqa: E402
from svgkit import Svg  # noqa: E402
from waves_104 import car, curve  # noqa: E402

Svg.subscripts = True
asin, deg, tan = math.asin, math.degrees, math.tan
GLASS = '#dbeafe'
ROY = ('#dc2626', '#f97316', '#eab308', '#16a34a', '#2563eb', '#4f46e5', '#7c3aed')


# ------------------------------------------------------------------ checks
def quickest(n1, n2, a):
    """Send light from 1 above a flat boundary to 1 below it: the angle below, for the angle a above, on the quickest way."""
    X = tan(rad(a)) + tan(asin(n1 * sin(rad(a)) / n2))
    f = lambda x: n1 * math.hypot(1, x) + n2 * math.hypot(1, X - x)  # noqa: E731
    lo, hi = 0, X
    for _ in range(200):
        p, q = lo + (hi - lo) / 3, hi - (hi - lo) / 3
        lo, hi = (lo, q) if f(p) < f(q) else (p, hi)
    near(math.degrees(math.atan(lo)), a, .001)
    return math.degrees(math.atan(X - lo))


def through(n, r1, r2, h=1e-4):
    """Where a ray that comes in parallel, h from the axis, crosses the axis after two round faces (a very thin lens)."""
    a = h / r1                                   # slope of the normal at the first face
    t = a - a / n                                # turned towards the axis inside the glass
    b = h / r2
    out_ = n * (t + b) - b                       # angle after the second face
    return h / out_


def slits(y, lam, D, d, N=2):
    """The brightness at y on the screen from N thin slits, d apart: just add the waves."""
    z = sum(cmath.exp(2j * pi / lam * math.dist((0, d * (i - (N - 1) / 2)), (D, y))) for i in range(N))
    return abs(z) ** 2


def check():
    near(3e8 / 600e-9, 5e14), near(6.63e-34 * 5e14, 3.3e-19, 2e-21), near(quickest(1, 1.5, 40), 25.4, .03), near(2 / 1.33, 1.5, .005), near(deg(asin(1 / 1.5)), 41.8, .05), near(deg(asin(1 / 2.42)), 24.4, .05), near(deg(asin(1 / 1.33)), 48.8, .05), near(quickest(1, 1.33, 30), 22.1, .02)
    near(quickest(1, 1.33, .01) * 1.33, .01, 1e-5)
    said('physics/21-', '5.0 \\times 10^{14} Hz', '3.3 \\times 10^{-19} J', '30°', '15 cm', '0.50', '25.4°', '2.0 \\times 10^8 m/s', '1.50 m', '41.8°', '24.4°', '48.8°', '22.1°', '4.0 cm', '-30 cm', '1.25')
    img = lambda f, u: 1 / (1 / f - 1 / u)  # noqa: E731
    near(img(20, 30), 60), near(img(10, 6), -15), near(img(-15, 30), -10), near(through(1.5, 20, 30), 24, .01), near(1 / (1 / .24 - 2), .46, .003), near(1 / (1 / 25 - 1 / 100), 33.3, .05), near(img(1, 1.1), 11), near(img(6, 12), 12), near(img(-20, 20), -10), near(through(1.5, 25, 1e12), 50, .01), near(img(10, 30), 15)
    said('physics/22-', '60 cm', '2.0', '-15 cm', '2.5', '-10 cm', '0.33', '24 cm', '4.17 D', '0.46 m', '-50 cm', '-2.0', '33.3 cm', '+3.0', '60', '20', '105', '12 cm', '5.0 D', '0.50', '50 cm', '30')
    near(sin(rad(50)) / sin(rad(30)), 1.53, .003), near(sin(rad(48.6)) / .5, 1.5, .001)
    # the first bright line beside the middle, found by looking for the top
    ys = [2e-3 + i * 1e-6 for i in range(800)]
    near(max(ys, key=lambda y: slits(y, 600e-9, 2, .5e-3)), 2.4e-3, 3e-6), near(max(ys, key=lambda y: slits(y - .3e-3, 589e-9, 1.5, .4e-3)) - .3e-3, 2.21e-3, 4e-6), near(max((1.4e-3 + i * 1e-6 for i in range(800)), key=lambda y: slits(y, 450e-9, 1, .25e-3)), 1.8e-3, 3e-6)
    ys = [8e-3 + i * 1e-5 for i in range(400)]        # one slit is many thin ones side by side
    near(min(ys, key=lambda y: slits(y, 500e-9, 2, 1e-6, 100)), .01, 1.1e-4)
    near(deg(asin(.3)), 17.5, .05), near(deg(asin(.6)), 36.9, .05), near(deg(asin(.9)), 64.2, .05), near(deg(asin(.512)), 30.8, .05), near(.2e-3 * 3e-3, 6e-7), near(1.6 / .7, 2.29, .005)
    said('physics/23-', '1.53', '0.18°', '2.4 mm', '589 nm', '20 mm', '17.5°', '36.9°', '3', '1.50', '1.8 \\times 10^{-3} m', '30.8°', '6.0 \\times 10^{-7} m', '2')


# ------------------------------------------------------------------ small parts
def ray(s, *pts, c=RED, w=2.4, mid=True, dash=None):
    """A ray along the points, with an arrow in the middle of each part."""
    for p, q in zip(pts, pts[1:]):
        s.line(*p, *q, c, w, dash)
        if mid and not dash:
            m = ((p[0] + q[0]) / 2, (p[1] + q[1]) / 2)
            L = math.dist(p, q)
            arrow(s, m[0] - (q[0] - p[0]) / L * 6, m[1] - (q[1] - p[1]) / L * 6, m[0] + (q[0] - p[0]) / L * 3, m[1] + (q[1] - p[1]) / L * 3, c, w)


def lens(s, x, y, h, kind=1, w=13, c=GLASS):
    if kind > 0:
        s.path(f'M {x} {y - h} Q {x + 2 * w} {y} {x} {y + h} Q {x - 2 * w} {y} {x} {y - h} Z', BLUE, 2, c)
    else:
        s.path(f'M {x - w} {y - h} L {x + w} {y - h} Q {x - w * .6} {y} {x + w} {y + h} L {x - w} {y + h} Q {x + w * .6} {y} {x - w} {y - h} Z', BLUE, 2, c)


def obj(s, x, y, h, c=GREEN, w=4, lab=None, dash=False):
    """An upright arrow of height h (down when h is negative)."""
    if dash:
        s.line(x, y, x, y - h, c, w, '6 4')
        e = 1 if h > 0 else -1
        s.poly([(x - 6, y - h + 10 * e), (x + 6, y - h + 10 * e), (x, y - h)], c, c)
    else:
        arrow(s, x, y, x, y - h, c, w)
    if lab:
        s.t(x, y + (18 if h > 0 else -8), lab, c, 13)


def optic(s, x0, y, f, u, h, k, hl=80, kind=1, labels=True, left=None, right=None, rays=(1, 2), tick=True):
    """A lens at x0 with the object at u: draws the rays and the image to scale, k pixels to 1 cm."""
    v = 1 / (1 / f - 1 / u)
    m = -v / u
    X = lambda d: x0 + d * k  # noqa: E731
    L, R = X(-(left or u + 4)), X(right or (max(v, 0) + 6))
    s.line(L, y, R, y, GREY, 1.4)
    lens(s, x0, y, hl, kind)
    for d in (-abs(f), abs(f)):
        s.circle(X(d), y, 4, INK), s.t(X(d), y + 20, 'F', INK, 13)
    tip, itip = (X(-u), y - h), (X(v), y - h * m)
    for i in rays:
        a = (x0, y - h) if i == 1 else (x0, y) if i == 2 else (x0, itip[1])
        ray(s, tip, a, c=RED if i == 1 else BLUE if i == 2 else ORANGE)
        if v > 0:
            ray(s, a, itip, c=RED if i == 1 else BLUE if i == 2 else ORANGE)
        else:
            e = (R, a[1] + (a[1] - itip[1]) / (x0 - itip[0]) * (R - x0))
            ray(s, a, e, c=RED if i == 1 else BLUE), s.line(*a, *itip, RED if i == 1 else BLUE, 1.6, '6 5')
    obj(s, X(-u), y, h), obj(s, X(v), y, h * m, ORANGE, dash=v < 0)
    return v, m, X


def spec(s, x, y, w, h):
    for i, c in enumerate(ROY):
        s.rect(x + w * i / 7, y, w / 7 + .5, h, c)


# ------------------------------------------------------------------ 21 light
def light():
    s = S(700, 230, 'Wave and particle')
    for i in range(5):
        s.line(30 + 18 * i, 30, 30 + 18 * i, 170, BLUE, 2)
    for a, b in ((20, 76), (84, 116), (124, 180)):
        s.rect(116, a, 8, b - a, INK)
    for y0 in (80, 120):
        for i in range(1, 7):
            p = [q for q in (at(124, y0, a, 18 * i) for a in range(-70, 71, 5)) if 14 < q[1] < 186]
            s.path('M ' + ' L '.join(f'{x:.1f} {y:.1f}' for x, y in p), BLUE if y0 == 80 else GREEN, 1.6)
    s.t(140, 214, 'on the way: a wave'), s.poly([(560, 40), (640, 70), (640, 170), (560, 140)], '#1e3a8a')
    for i in range(1, 4):
        s.line(560, 40 + 25 * i, 640, 70 + 25 * i, '#93c5fd', 1.4)
    s.line(600, 55, 600, 155, '#93c5fd', 1.4)
    for x, y in ((400, 50), (440, 90), (390, 120), (470, 60)):
        s.circle(x, y, 8, '#fbbf24', INK), s.arr(x + 12, y, 0, 40, None, ORANGE)
    s.t(520, 214, 'when it hits: packets'), out(s, 'lig-what')
    s = S(740, 220, 'The spectrum')
    for i, (t, c) in enumerate((('radio', '#e2e8f0'), ('micro', '#e2e8f0'), ('infrared', '#fecaca'), ('', '#ffffff'), ('ultraviolet', '#ddd6fe'), ('X-rays', '#e2e8f0'), ('gamma', '#e2e8f0'))):
        x = 20 + 102 * i - (62 if i > 3 else 0)
        w = 40 if i == 3 else 102
        s.rect(x, 30, w, 44, c, INK, 1.6), s.t(x + w / 2, 57, t, size=13)
        if i == 3:
            spec(s, x, 30, w, 44), s.line(x, 74, 160, 130, GREY, 1.4), s.line(x + w, 74, 520, 130, GREY, 1.4)
    spec(s, 160, 130, 360, 40), s.t(160, 192, '700 nm: red', RED), s.t(520, 192, '400 nm: violet', PURPLE), s.t(20, 22, 'long waves', GREY, 13, 'start'), s.t(692, 22, 'short waves', GREY, 13, 'end'), out(s, 'lig-spectrum')
    s = S(520, 180, 'One photon')
    curve(s, lambda x: 80 - 40 * math.exp(-((x - 230) / 70) ** 2) * cos((x - 230) / 40 * 2 * pi), 60, 400, ORANGE, 3.4), s.dim(230, 26, 270, 26, '600 nm', -14), s.arr(406, 80, 0, 50, None, ORANGE), s.t(150, 160, '5.0 × 10¹⁴ Hz', BLUE), s.t(330, 160, '3.3 × 10⁻¹⁹ J', RED), out(s, 'lig-ex1')

    def mirror(s, x, y, L, a=0):
        p, q = at(x, y, a, L), at(x, y, a + 180, L)
        s.line(*p, *q, INK, 4)
        for i in range(int(L // 8)):
            u = at(x, y, a, L - 16 * i)
            s.line(*u, *at(*u, a - 120, 10), GREY, 1.2)
    s = S(480, 240, 'Reflection')
    mirror(s, 230, 190, 180), s.line(230, 190, 230, 30, GREY, 1.6, '6 5'), ray(s, at(230, 190, 130, 180), (230, 190), at(230, 190, 50, 180)), s.arc(230, 190, 52, 90, 130, INK, lab='i'), s.arc(230, 190, 52, 50, 90, INK, lab='r'), s.t(230, 24, 'normal', GREY, 13), out(s, 'lig-reflect')
    s = S(560, 230, 'A flat mirror')
    s.line(270, 20, 270, 190, INK, 4)
    for i in range(11):
        s.line(270, 24 + 16 * i, 280, 16 + 16 * i, GREY, 1.2)
    person(s, 130, 180, 1.2, GREEN), s.add('<g opacity="0.45">'), person(s, 410, 180, 1.2, GREEN), s.add('</g>'), s.line(150, 118, 166, 96, INK, 5), s.line(390, 118, 374, 96, GREY, 5), s.dim(130, 204, 270, 204, 'the same', 16), s.dim(270, 204, 410, 204, 'the same', 16), out(s, 'lig-mirror')
    s = S(640, 240, 'Turning a mirror')
    for x, a, i in ((150, 0, 30), (460, -15, 45)):
        mirror(s, x, 190, 110, a)
        n = 90 + a
        inc = 120
        ray(s, at(x, 190, inc, 160), (x, 190), at(x, 190, 2 * n - inc, 160)), s.line(x, 190, *at(x, 190, n, 140), GREY, 1.6, '6 5'), s.arc(x, 190, 46, min(n, inc), max(n, inc), INK), s.arc(x, 190, 46, 2 * n - inc, n, INK), s.t(*at(x, 190, (n + inc) / 2, 66), f'{i}°', INK, 14)
    s.arr(278, 100, 0, 60, '', ORANGE), s.t(310, 86, 'turn 15°', ORANGE, 13), s.t(610, 150, '30° farther', RED, 13), out(s, 'lig-ex2')
    s = S(700, 240, 'Curved mirrors')
    for x0, sg, t in ((250, 1, 'concave'), (470, -1, 'convex')):
        p = [(x0 + sg * (-(160 - sqrt(160 ** 2 - v * v))) * 1.0, 110 + v) for v in range(-86, 87, 4)]
        s.path('M ' + ' L '.join(f'{a:.1f} {b:.1f}' for a, b in p), INK, 4)
        s.line(x0 - 230 if sg > 0 else x0 - 170, 110, x0 + (20 if sg > 0 else 120), 110, GREY, 1.4)
        F = x0 - 80 * sg
        for v in (-60, -30, 30, 60):
            m = (x0 - sg * (160 - sqrt(160 ** 2 - v * v)), 110 + v)
            ray(s, (m[0] - (200 if sg > 0 else 140), 110 + v), m)
            d = math.dist(m, (F, 110))
            if sg > 0:
                e = (m[0] + (F - m[0]) * 1.35, m[1] + (110 - m[1]) * 1.35)
                ray(s, m, e)
            else:
                ray(s, m, (m[0] + (m[0] - F) / d * 80, m[1] + (m[1] - 110) / d * 80)), s.line(*m, F, 110, RED, 1.3, '5 4')
        s.circle(F, 110, 5, BLUE), s.t(F + (0 if sg > 0 else 0), 134, 'F', BLUE, 15), s.t(x0 - (90 if sg > 0 else 0), 228, t)
    out(s, 'lig-curved')
    s = S(560, 270, 'A candle and a concave mirror')
    k, x0, y = 13, 460, 120
    X = lambda d: x0 - d * k  # noqa: E731
    p = [(x0 - (260 - sqrt(260 ** 2 - v * v)), y + v) for v in range(-90, 91, 4)]
    s.path('M ' + ' L '.join(f'{a:.1f} {b:.1f}' for a, b in p), INK, 4), s.line(30, y, x0 + 10, y, GREY, 1.4), s.circle(X(10), y, 4.5, INK), s.t(X(10), y - 10, 'F', INK, 13), obj(s, X(30), y, 60), obj(s, X(15), y, -30, ORANGE), ray(s, (X(30), y - 60), (x0 - 7, y - 60), (X(15), y + 30)), ray(s, (X(30), y - 60), (x0, y), (X(15), y + 30), c=BLUE)
    s.dim(X(30), y + 100, x0, y + 100, '30 cm', 16), s.dim(X(15), y + 66, x0, y + 66, '15 cm', 16, ORANGE), out(s, 'lig-ex3')

    def surface(n, a1, n1, n2, labs, up=None, dn=None, extra=None, H=280):
        s = S(480, H, 'Refraction')
        s.rect(40, 140, 380, 120, labs[1], 'none'), s.line(40, 140, 420, 140, INK, 2.2), s.line(230, 20, 230, 260, GREY, 1.6, '6 5')
        a2 = deg(asin(n1 / n2 * sin(rad(a1))))
        ray(s, at(230, 140, 90 + a1, 140), (230, 140), at(230, 140, 270 + a2, 130)), s.arc(230, 140, 50, 90, 90 + a1, INK), s.arc(230, 140, 50, 270, 270 + a2, INK)
        s.t(*at(230, 140, 90 + a1 / 2, 72), labs[2], INK, 14), s.t(222, 206, labs[3], INK, 14, 'end'), s.t(400, 126, labs[0], INK, 14, 'end'), s.t(400, 250, labs[4], INK, 14, 'end')
        out(s, n)
    surface('lig-snell', 45, 1, 1.5, ('n₁', GLASS, 'θ₁', 'θ₂', 'n₂')), surface('lig-ex4', 40, 1, 1.5, ('air: 1.00', GLASS, '40°', '25.4°', 'glass: 1.50'))
    s = S(680, 260, 'Into a slower medium')
    s.rect(30, 130, 270, 110, GLASS), s.line(30, 130, 300, 130, INK, 2)
    a = deg(asin(sin(rad(45)) / 1.5))
    ray(s, at(165, 130, 135, 140), (165, 130), at(165, 130, 270 + a, 120)), s.line(165, 20, 165, 240, GREY, 1.4, '6 5')
    for i in range(-3, 3):
        c = at(165, 130, 135, 24 * -i + 12) if i < 0 else at(165, 130, 270 + a, 16 * i + 14)
        d = 45 if i < 0 else a
        s.line(*at(*c, d, 20), *at(*c, d + 180, 20), BLUE, 2)
    s.t(286, 40, 'fast', GREEN, 14, 'end'), s.t(286, 230, 'slow', RED, 14, 'end')
    s.rect(370, 20, 280, 110, '#d1d5db'), s.rect(370, 130, 280, 110, '#fde68a'), s.t(640, 44, 'road', INK, 14, 'end'), s.t(640, 228, 'sand', INK, 14, 'end')
    for (x, y), d in (((455, 70), -45), ((515, 128), -56), ((548, 190), -a - 62 + 0)):
        q = rad(d)
        s.poly([(x + u * cos(q) + v * sin(q), y - u * sin(q) + v * cos(q)) for u, v in ((-22, -12), (22, -12), (22, 12), (-22, 12))], '#ef4444')
    out(s, 'lig-refract')
    s = S(520, 290, 'A pool looks shallow')
    s.rect(40, 100, 400, 160, WATER), s.line(40, 100, 440, 100, BLUE, 2.2), s.line(40, 260, 440, 260, INK, 3)
    x = 180
    for d in (14, 26):
        t = math.atan(d / 160)
        o = asin(1.33 * sin(t))
        ray(s, (x, 260), (x + d, 100), (x + d + 80 * tan(o), 20)), s.line(x + d, 100, x, 100 + d / tan(o), RED, 1.4, '5 4')
    s.circle(x, 260, 7, ORANGE, INK), s.circle(x, 100 + 160 / 1.33, 7, '#fed7aa', ORANGE), s.circle(236, 16, 10, '#ffffff', INK), s.circle(236, 18, 4, INK), s.dim(320, 100, 320, 260, '2.0 m: real', -12), s.dim(150, 100, 150, 220, '1.50 m: seen', 12, ORANGE), out(s, 'lig-ex5')
    s = S(680, 320, 'Total internal reflection')
    for x, a1, t in ((110, 25, 'gets out'), (330, 41.81, 'lies flat'), (550, 55, 'all reflected')):
        s.rect(x - 95, 90, 190, 90, GLASS), s.line(x - 95, 90, x + 95, 90, INK, 2), s.line(x, 20, x, 170, GREY, 1.4, '6 5')
        ray(s, at(x, 90, 270 - a1, 86), (x, 90))
        if a1 < 42:
            o = min(1.5 * sin(rad(a1)), 1)
            ray(s, (x, 90), at(x, 90, 90 - deg(asin(o)), 80))
        else:
            ray(s, (x, 90), at(x, 90, 270 + a1, 86))
        s.t(x, 204, t)
    s.rect(60, 250, 540, 34, GLASS, BLUE, 2.4), ray(s, (20, 252), (60, 262), (130, 284), (240, 250), (350, 284), (460, 250), (560, 284), mid=False), arrow(s, 560, 284, 636, 258, RED, 2.4), s.t(330, 308, 'a glass fibre', GREY), out(s, 'lig-tir')
    s = S(560, 200, 'Two critical angles')
    for x, a1, t, n in ((140, 41.8, 'glass: 41.8°', 1.5), (410, 24.4, 'diamond: 24.4°', 2.42)):
        s.rect(x - 110, 50, 220, 100, GLASS), s.line(x - 110, 50, x + 110, 50, INK, 2), s.line(x, 20, x, 145, GREY, 1.4, '6 5'), ray(s, at(x, 50, 270 - a1, 94), (x, 50), (x + 100, 50)), s.arc(x, 50, 46, 270 - a1, 270, INK), s.t(x, 176, t)
    out(s, 'lig-ex6')


# ------------------------------------------------------------------ 22 lenses
def lenses():
    s = S(700, 230, 'Two kinds of lens')
    for x, kind, t in ((140, 1, 'converging: thick in the middle'), (490, -1, 'diverging: thin in the middle')):
        s.line(x - 120, 100, x + 190, 100, GREY, 1.4), lens(s, x, 100, 78, kind)
        F = x + 110 * kind
        for v in (-54, -27, 0, 27, 54):
            ray(s, (x - 120, 100 + v), (x, 100 + v))
            if kind > 0:
                ray(s, (x, 100 + v), (F, 100)), s.line(F, 100, F + 60, 100 - v * .54, RED, 2.4)
            else:
                ray(s, (x, 100 + v), (x + 150, 100 + v + v * 150 / 110))
                if v:
                    s.line(x, 100 + v, F, 100, RED, 1.2, '5 4')
        s.circle(F, 100, 5, BLUE), s.t(F, 128, 'F', BLUE, 15), s.t(x + 30, 250, t)
    out(s, 'len-kinds')
    s = S(560, 210, 'The words of a lens')
    s.line(30, 90, 500, 90, GREY, 1.6), lens(s, 260, 90, 70), s.circle(260, 90, 5, RED), s.t(272, 82, 'O', RED, 14, 'start')
    for x in (120, 400):
        s.circle(x, 90, 5, BLUE), s.t(x, 76, 'F', BLUE, 15)
    s.dim(260, 178, 400, 178, 'f', 16), s.t(500, 112, 'principal axis', GREY, 13, 'end'), s.t(260, 14, 'lens', GREY, 13), out(s, 'len-words')
    s = S(660, 260, 'Three rays')
    v, m, X = optic(s, 280, 110, 10, 18, 46, 12, 84, rays=(1, 2, 3), right=27)
    for q, t, c in (((222, 64), '1', RED), ((222, 97), '2', BLUE), ((222, 140), '3', ORANGE)):
        s.circle(*q, 10, '#ffffff', c), s.t(q[0], q[1] + 5, t, c, 14)
    out(s, 'len-rays')
    s = S(640, 430, 'Two places for the object')
    optic(s, 280, 90, 10, 25, 46, 9.6, 74, right=24), s.t(300, 190, 'beyond 2f: real, upside down, smaller'), optic(s, 280, 330, 10, 6, 34, 13, 74, left=18, right=16), s.t(300, 424, 'closer than f: virtual, upright, bigger'), out(s, 'len-cases')
    s = S(640, 270, 'The three distances')
    v, m, X = optic(s, 260, 100, 10, 17, 44, 12, 74, right=28)
    s.dim(X(-17), 190, 260, 190, 'u', 16), s.dim(260, 190, X(v), 190, 'v', 16), s.dim(260, 224, X(10), 224, 'f', 16, RED), out(s, 'len-formula')
    s = S(700, 280, 'Object at 30, image at 60')
    v, m, X = optic(s, 230, 90, 20, 30, 40, 6.4, 74, right=66)
    s.dim(X(-30), 200, 230, 200, '30 cm', 16), s.dim(230, 200, X(60), 200, '60 cm', 16), out(s, 'len-ex1')
    s = S(560, 260, 'An ant under the glass')
    v, m, X = optic(s, 330, 170, 10, 6, 36, 15, 74, left=18, right=12)
    s.dim(X(-15), 206, 330, 206, '15 cm', 16, ORANGE), s.dim(X(-6), 186, 330, 186, '6 cm', 12), out(s, 'len-ex2')
    s = S(620, 250, 'A diverging lens')
    v, m, X = optic(s, 330, 120, -15, 30, 60, 9, 80, -1, right=20)
    s.dim(X(-30), 176, 330, 176, '30 cm', 16), s.dim(X(-10), 152, 330, 152, '10 cm', 14, ORANGE), out(s, 'len-ex3')
    s = S(520, 240, 'Two balls make a lens')
    s.add(f'<circle cx="330" cy="110" r="100" fill="none" stroke="{GREY}" stroke-width="1.6" stroke-dasharray="6 5"/>'), s.add(f'<circle cx="180" cy="110" r="90" fill="none" stroke="{GREY}" stroke-width="1.6" stroke-dasharray="6 5"/>')
    d = 150
    xx = 180 + (90 ** 2 - 100 ** 2 + d * d) / (2 * d)
    hh = sqrt(90 ** 2 - (xx - 180) ** 2)
    A, B = deg(math.atan2(hh, xx - 180)), deg(math.atan2(hh, xx - 330))
    pts = [at(180, 110, a, 90) for a in [A - 2 * A * i / 30 for i in range(31)]] + [at(330, 110, a, 100) for a in [-B - (360 - 2 * B) * i / 30 for i in range(31)]]
    s.poly(pts, GLASS, BLUE), s.line(180, 110, 270, 110, RED, 2.2), s.t(212, 102, 'r₂', RED, 15), s.line(330, 110, 230, 110, GREEN, 2.2), s.t(304, 130, 'r₁', GREEN, 15), s.circle(180, 110, 4, RED), s.circle(330, 110, 4, GREEN), out(s, 'len-power')
    s = S(640, 230, 'One lens, then two')
    for y, k, f, t in ((60, 0, 24, '24 cm'), (170, 1, 46, '46 cm')):
        s.line(60, y, 560, y, GREY, 1.4), lens(s, 160, y, 44)
        if k:
            lens(s, 180, y, 44, -1, 8, '#fef3c7')
        x = 160 + 20 * k
        for v in (-28, 28):
            ray(s, (70, y + v), (x, y + v), (x + f * 7.6, y))
        s.circle(x + f * 7.6, y, 5, BLUE), s.t(x + f * 7.6 + 12, y - 8, t, BLUE, 14, 'start')
    out(s, 'len-ex4')
    s = S(720, 230, 'Three eyes')
    for x, d, t in ((120, 0, 'normal'), (360, -26, 'short-sighted'), (600, 26, 'long-sighted')):
        s.circle(x, 95, 62, '#f8fafc', INK), lens(s, x - 46, 95, 26, 1, 8), s.path(f'M {x + 44} 52 Q {x + 80} 95 {x + 44} 138', RED, 4)
        m = x + 62 + d
        for v in (-16, 16):
            ray(s, (x - 106, 95 + v), (x - 46, 95 + v), mid=False), s.line(x - 46, 95 + v, min(m, x + 61), 95 + v * (1 - (min(m, x + 61) - x + 46) / (m - x + 46)), RED, 2.4)
            if d < 0:
                s.line(m, 95, x + 60, 95 - v * (x + 60 - m) / (m - x + 46), RED, 2.4)
            if d > 0:
                s.line(x + 61, 95 + v * (1 - 107 / (m - x + 46)), m, 95, RED, 1.4, '4 4')
        s.t(x, 188, t), s.t(x, 208, ('sharp on the retina', 'in front of the retina', 'behind the retina')[(d < 0) + 2 * (d > 0)], GREY, 13)
    out(s, 'len-eye')
    s = S(700, 260, 'Glasses for two')
    for y, k, a, b, t, u in ((60, -1, 'far away', 50, 'image at 50 cm: Ada can see it', '−2.0 D'), (180, 1, 'book at 25 cm', 100, 'image at 100 cm: Papa can see it', '+3.0 D')):
        s.line(40, y, 560, y, GREY, 1.4), lens(s, 520, y, 40, k), s.circle(566, y, 13, '#ffffff', INK), s.circle(570, y, 5, INK), s.t(520, y - 48, u, BLUE)
        obj(s, 520 - b * 4, y, 34, ORANGE, dash=True), s.t(530 - b * 4, y + 24, t, ORANGE, 13, 'start')
        if k > 0:
            obj(s, 420, y, 14), s.t(420, y - 22, a, GREEN, 13)
        else:
            s.arr(110, y - 20, 180, 60, None, GREEN), s.t(120, y - 15, a, GREEN, 13, 'start')
    out(s, 'len-ex5')
    s = S(640, 260, 'A bigger angle')
    for y, h, d, t in ((70, 26, 300, 'bare eye, 25 cm'), (200, 26, 60, 'with a lens')):
        s.line(40, y, 480, y, GREY, 1.2), s.circle(460, y, 14, '#ffffff', INK), s.circle(464, y, 6, INK)
        if d == 300:
            obj(s, 140, y, h), s.line(140, y - h, 450, y, RED, 1.8), s.line(140, y, 450, y, RED, 1.8)
        else:
            lens(s, 420, y, 40), obj(s, 366, y, h), obj(s, 120, y, h * 330 / 84, ORANGE, dash=True), s.line(120, y - h * 330 / 84, 450, y, RED, 1.8)
        s.t(490, y + 5, t, INK, 14, 'start')
    out(s, 'len-magnifier')
    s = S(760, 270, 'The rays of a microscope')
    # objective f = 24, object at 36 -> image at 72; eyepiece f = 60, 45 behind that image -> virtual at 180 in front of the eyepiece
    y, xo = 110, 200
    xi, xe = xo + 144, xo + 144 + 45
    s.line(20, y, 640, y, GREY, 1.4)
    fo, uo = 24, 24 * 144 / 120
    h = 11
    H = h * 144 / uo
    lens(s, xo, y, 34, 1, 8), lens(s, xe, y, 62, 1, 11), obj(s, xo - uo, y, h, w=3), obj(s, xi, y, -H, BLUE, 3)
    ve = 1 / (1 / 60 - 1 / 45)
    Y2 = H * -ve / 45
    ray(s, (xo - uo, y - h), (xo, y), (xi, y + H), mid=False), s.line(xi, y + H, xe, y + H + (H / 144) * 45, RED, 2.4)
    a = y + H + H / 144 * 45
    sl = (a - (y + Y2)) / (-ve)
    s.line(xe, a, xe + 130, a + sl * 130, RED, 2.4), s.line(xe, a, xe + ve, y + Y2, RED, 1.4, '5 4')
    s.line(xi, y + H, xe, y + H, BLUE, 2.2)
    s.line(xe, y + H, xe + 130, y + H - H / 60 * 130, BLUE, 2.2), s.line(xe, y + H, xe + ve, y + Y2, BLUE, 1.4, '5 4')
    obj(s, xe + ve, y, -Y2, ORANGE, dash=True), s.t(xo, y - 44, 'objective'), s.t(xe, y - 72, 'eyepiece'), s.t(xe + ve - 10, y + 110, 'what you see', ORANGE, 14, 'end'), s.t(xi + 2, y - 10, 'first image', BLUE, 13, 'middle'), out(s, 'len-micro')
    s = S(720, 230, 'The rays of a telescope')
    y, xo, fo, fe = 110, 120, 380, 90
    xf, xe, H = xo + fo, xo + fo + fe, 34
    s.line(40, y, 700, y, GREY, 1.4), lens(s, xo, y, 74), lens(s, xe, y, 52, 1, 11)
    t = H / fo
    for v in (-46, 0, 46):
        s.line(xo - 76, y + v - 76 * t, xo, y + v, RED, 2.2), s.line(xo, y + v, xf, y + H, RED, 2.2)
        e = y + H + (H - v) / fo * fe
        s.line(xf, y + H, xe, e, RED, 2.2), s.line(xe, e, xe + 90, e - H / fe * 90, RED, 2.2)
    obj(s, xf, y, -H, BLUE, 3), s.circle(xf, y, 4, INK), s.t(xo, y - 84, 'objective'), s.t(xe, y - 62, 'eyepiece'), s.dim(xo, 204, xf, 204, 'f_o', 14), s.dim(xf, 204, xe, 204, 'f_e', 14), out(s, 'len-tele')
    s = S(640, 200, 'Two instruments')
    for y, L, t in ((50, (('objective', '10 ×', BLUE), ('eyepiece', '6 ×', GREEN), ('together', '60 ×', RED)), 'microscope'), (140, (('f_o', '100 cm', BLUE), ('f_e', '5.0 cm', GREEN), ('M', '20 ×', RED)), 'telescope')):
        s.t(110, y + 6, t, INK, 15, 'end')
        for i, (a, b, c) in enumerate(L):
            s.rect(140 + 165 * i, y - 30, 130, 60, '#ffffff', c, 2.2), s.t(205 + 165 * i, y - 8, a, GREY, 13), s.t(205 + 165 * i, y + 16, b, c, 17)
            if i < 2:
                s.t(288 + 165 * i, y + 6, ('×' if y < 100 else '÷') if i == 0 else '=', INK, 20)
    out(s, 'len-ex6')
    s = S(620, 240, 'The answer drawing')
    v, m, X = optic(s, 360, 100, 10, 30, 50, 10.5, 74, right=20)
    s.dim(X(-30), 190, 360, 190, '30 cm', 16), s.dim(360, 190, X(15), 190, '15 cm', 16, ORANGE), out(s, 'len-sketch')


# ------------------------------------------------------------------ 23 wave optics
def prism(s, x, y, L):
    h = L * sqrt(3) / 2
    s.poly([(x, y), (x - L / 2, y + h), (x + L / 2, y + h)], GLASS, BLUE)
    return h


def fringes(s, x, y, w, h, gap, n=5, c=ORANGE):
    s.rect(x, y, w, h, '#111827')
    N = 160
    r, g, b = (int(c[i:i + 2], 16) for i in (1, 3, 5))
    for i in range(N):
        d = (i + .5) / N * h - h / 2
        v = cos(pi * d / gap) ** 2
        s.rect(x, y + h * i / N, w, h / N + .4, '#%02x%02x%02x' % tuple(int(17 + (q - 17) * v) for q in (r, g, b)))


def bend(s, x, y, L, i1, n, c, w=2.2, inn=90, outl=130, draw_in=True):
    """Follow one ray through a prism of 60 degrees: in at the middle of the left face. Gives back the way it leaves."""
    h = L * sqrt(3) / 2
    P = (x - L / 4, y + h / 2)
    n1 = 150                                       # direction of the outward normal of the left face
    r1 = deg(asin(sin(rad(i1)) / n))
    d1 = n1 + 180 + r1 - 360                       # inside
    if draw_in:
        s.line(*at(*P, n1 + i1, inn), *P, INK if draw_in is True else c, 3)
    r2 = 60 - r1
    # meet the right face
    lo, hi = 0, 2 * L
    for _ in range(60):
        m = (lo + hi) / 2
        q = at(*P, d1, m)
        lo, hi = (m, hi) if (q[0] - x) * sqrt(3) < (q[1] - y) else (lo, m)
    q = at(*P, d1, lo)
    s.line(*P, *q, c, w)
    e = deg(asin(n * sin(rad(r2))))
    a = 30 - e
    s.line(*q, *at(*q, a, outl), c, w)
    return P, q, a, i1 + e - 60


def waveoptics():
    s = S(640, 210, 'Rays or waves?')
    s.rect(30, 30, 240, 120, '#f8fafc', INK, 1.6), s.rect(130, 30, 10, 36, INK), s.rect(130, 114, 10, 36, INK)
    for v in (-18, 0, 18):
        ray(s, (40, 90 + v), (262, 90 + v))
    s.rect(340, 30, 240, 120, '#f8fafc', INK, 1.6), s.rect(440, 30, 10, 56, INK), s.rect(440, 94, 10, 56, INK)
    for i in range(6):
        s.line(350 + 15 * i, 40, 350 + 15 * i, 140, BLUE, 1.8)
    for i in range(1, 8):
        p = [q for q in (at(450, 90, a, 16 * i) for a in range(-84, 85, 4)) if 34 < q[1] < 146]
        s.path('M ' + ' L '.join(f'{a:.1f} {b:.1f}' for a, b in p), BLUE, 1.8)
    s.t(150, 180, 'a big gap: rays'), s.t(460, 180, 'a tiny gap: waves'), out(s, 'wop-what')
    s = S(640, 280, 'A prism')
    prism(s, 250, 30, 220)
    for i, c in enumerate(ROY):
        P, q, a, D = bend(s, 250, 30, 220, 50, 1.46 + .022 * i, c, 3, outl=210, draw_in=i == 0)
    s.t(130, 210, 'white', GREY, 14, 'end'), s.t(530, 180, 'red', RED, 14, 'start'), s.t(500, 268, 'violet', PURPLE, 14, 'start'), out(s, 'wop-prism')
    for n, i1, nn, la, ld in (('wop-deviation', 50, 1.532, 'A', 'D'), ('wop-ex1', 50, 1.532, '60°', '40°')):
        s = S(560, 270, 'Deviation')
        prism(s, 250, 30, 200)
        P, q, a, D = bend(s, 250, 30, 200, i1, nn, RED, 2.8, 120, 150)
        near(D, 40, .1)
        d0 = 150 + i1 - 180
        x = 250.
        c = at(*P, d0, (x - P[0]) / cos(rad(d0)))
        s.line(*P, *at(*c, d0, 150), GREY, 1.6, '6 5'), s.line(*c, *q, GREY, 1.4, '6 5'), s.arc(*c, 92, a, d0, ORANGE), s.t(c[0] + 116, c[1] + 6, ld, ORANGE, 17), s.t(250, 66, la, BLUE, 16), out(s, n)
    s = S(560, 190, 'Red and blue in a thin prism')
    s.poly([(200, 20), (182, 150), (218, 150)], GLASS, BLUE), s.line(60, 84, 200, 84, INK, 3), s.line(200, 84, 480, 84, GREY, 1.4, '6 5'), s.line(200, 84, 480, 84 + 280 * tan(rad(12)), RED, 2.6), s.line(200, 84, 480, 84 + 280 * tan(rad(18)), BLUE, 2.6), s.t(490, 146, '5.14°', RED, 14, 'start'), s.t(490, 180, '5.32°', BLUE, 14, 'start'), s.t(60, 170, 'angles drawn bigger', GREY, 13, 'start'), out(s, 'wop-ex2')
    s = S(660, 250, "Huygens' small waves")
    s.line(70, 20, 70, 200, BLUE, 3.4), s.line(120, 20, 120, 200, RED, 3.4)
    for i in range(8):
        y = 32 + 22 * i
        s.circle(70, y, 4, INK), s.path('M ' + ' L '.join('%.1f %.1f' % at(70, y, a, 50) for a in range(-80, 81, 8)), GREY, 1.3)
    s.t(66, 226, 'now', BLUE), s.t(124, 226, 'next', RED), s.t(96, 246, '', RED)
    for i in range(4):
        s.line(330 + 22 * i, 20, 330 + 22 * i, 200, BLUE, 2)
    s.rect(414, 14, 8, 86, INK), s.rect(414, 120, 8, 86, INK), s.circle(418, 110, 5, RED)
    for i in range(1, 6):
        s.path('M ' + ' L '.join('%.1f %.1f' % p for p in (at(420, 110, a, 22 * i) for a in range(-84, 85, 4)) if 14 < p[1] < 206), BLUE, 2)
    s.t(430, 236, 'a narrow gap: round waves'), out(s, 'wop-huygens')
    for n, L in (('wop-young', ('d', 'D', 'y')), ('wop-ex3', ('0.50 mm', '2.0 m', '2.4 mm'))):
        s = S(660, 270, 'Two slits')
        for i in range(5):
            s.line(-20 + 14 * i, 60, -20 + 14 * i, 180, ORANGE, 2)
        for a, b in ((30, 95), (101, 139), (145, 210)):
            s.rect(130, a, 8, b - a, INK)
        s.line(138, 98, 470, 92, ORANGE, 1.8), s.line(138, 142, 470, 92, ORANGE, 1.8), fringes(s, 472, 20, 34, 200, 28), s.dim(116, 98, 116, 142, L[0], 10), s.dim(138, 236, 472, 236, L[1], 16), s.dim(522, 92, 522, 120, L[2], -10, RED), out(s, n)
    s = S(620, 240, 'Two like triangles')
    s.line(60, 80, 60, 160, INK, 4), s.line(60, 120, 520, 120, GREY, 1.6, '6 5'), s.line(60, 120, 520, 40, RED, 2.2), s.line(520, 20, 520, 210, INK, 4), s.dim(540, 40, 540, 120, 'y', -10, RED), s.dim(60, 206, 520, 206, 'D', 16), s.dim(42, 80, 42, 160, 'd', 10)
    a = math.atan(80 / 460)
    f = (60 + 80 * sin(a) * cos(a), 160 - 80 * sin(a) * sin(a))
    s.line(60, 80, *at(60, 80, deg(a), 180), ORANGE, 1.8), s.line(60, 160, *at(60, 160, deg(a), 180), ORANGE, 1.8), s.line(60, 80, *f, BLUE, 2), s.line(60, 160, *f, GREEN, 4), s.t(86, 184, 'd sin θ', GREEN, 14, 'start'), s.t(260, 110, 'θ', INK, 15), out(s, 'wop-derive')
    s = S(640, 130, 'Eleven fringes')
    for i in range(11):
        s.rect(40 + 50 * i, 20, 22, 50, '#eab308', INK, .8), s.t(51 + 50 * i, 50, str(i + 1), INK, 12)
    s.dim(51, 88, 551, 88, '10 gaps: 22.1 mm', 16, RED), out(s, 'wop-ex4')
    s = S(520, 230, 'Two reflections')
    s.rect(40, 100, 400, 56, WATER, BLUE, 1.8), ray(s, (100, 20), (180, 100), (260, 20)), ray(s, (180, 100), (216, 156), c=RED), ray(s, (216, 156), (252, 100), (332, 20), c=BLUE), s.t(272, 24, '1', RED, 15, 'start'), s.t(342, 24, '2', BLUE, 15, 'start'), s.t(420, 134, 'thin film', INK, 13, 'end'), s.t(240, 190, '2 has gone farther than 1', GREY), out(s, 'wop-film')
    f = lambda x: (sin(pi * x) / (pi * x)) ** 2 if abs(x) > 1e-6 else 1.  # noqa: E731
    for n, k, xl in (('wop-slit', 1, 'place on the screen'), ('wop-ex5', 10, 'mm from the middle')):
        s = S(560, 250, 'One slit')
        p = Plot(s, (40, 20, 460, 170), (-3.2 * k, 3.2 * k), (0, 1.08), (-10, 10) if k > 1 else (), (), xl)
        p.curve(lambda x: f(x / k), color=ORANGE, width=3)
        if k > 1:
            s.dim(*p.P(-10, .1), *p.P(10, .1), '', -12, RED), s.t(*p.P(11, .17), '20 mm wide', RED, 14, 'start')
        else:
            for v in (-1, 1):
                s.circle(*p.P(v, 0), 6, INK)
            s.t(p.P(1.05, 0)[0], p.P(0, .22)[1], 'dark: a sin θ = λ', INK, 13, 'start')
        out(s, n)
    for n, A in (('wop-grating', (14, 29)), ('wop-ex6', (17.46, 36.87, 64.16))):
        s = S(560, 330, 'A grating')
        for i in range(4):
            s.line(30 + 16 * i, 110, 30 + 16 * i, 210, RED, 2)
        for i in range(12):
            s.rect(108, 100 + 10 * i, 6, 7, INK)
        s.arr(120, 160, 0, 250, '0', RED)
        for i, a in enumerate(A):
            for sg in (1, -1):
                r = min(250, 146 / sin(rad(a)))
                s.arr(120, 160, a * sg, r, (f'{i + 1}' if n == 'wop-grating' else f'{a:.1f}°'), RED)
        out(s, n)


if __name__ == '__main__':
    check()
    for f in (light, lenses, waveoptics):
        f()
    print(f'{P1.SEEN} answers found in the lessons')
