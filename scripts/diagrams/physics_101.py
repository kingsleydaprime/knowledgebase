"""Check the numbers in six physics lessons, then draw their pictures.

    python3 scripts/diagrams/physics_101.py

Run from the vault root. Lessons: physics/01 and 02, and rigid-body-dynamics/08, 10, 15 and 23. Powers are solved in exact
fractions, bodies are cut into thousands of pieces, a top is followed with its exact equations, and a planet is followed step
by step round its orbit. Output: physics/images/uni-*, dan-*.svg and rigid-body-dynamics/images/moi-*, ang-*, top-*, grv-*.svg.
"""
import glob
import math
import os
import re
import sys
from fractions import Fraction as F

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import society_kit as K  # noqa: E402
from mechanics_kit import BLUE, GREEN, GREY, INK, ORANGE, RBD, RED, SAND, SKY, WOOD, Pic, Plot, at, near, rad, sqrt  # noqa: E402
from society_kit import PURPLE, arrow, bars, box, chain, person, tick  # noqa: E402
from statics_113 import gauss  # noqa: E402

PHYS = 'physics/images'
C5 = [BLUE, GREEN, ORANGE, PURPLE, RED]
SEEN = 0
pi = math.pi
G, ME, RE_, MM, RM = 6.67e-11, 5.97e24, 6.37e6, 7.35e22, 1.74e6
clean = lambda v: re.sub(r'\\(?:mathbf|boldsymbol|text|dfrac|tfrac|frac)|\\,|[{}\s*$]', '', str(v))  # noqa: E731


def said(path, *texts):
    """Each answer is printed in the lesson."""
    global SEEN
    t = clean(open(glob.glob(path + '*.md')[0]).read())
    for x in texts:
        assert re.search(r'(?<![\d.])' + re.escape(clean(x)), t), (path, x)
        SEEN += 1


def g3(v):
    return f'{float(f"{v:.3g}"):g}'


# ------------------------------------------------------------------ checks
def dims(**k):
    return tuple(F(k.get(c, 0)) for c in 'MLT')


MASS, LEN, TIME = dims(M=1), dims(L=1), dims(T=1)
times = lambda a, b, p=1: tuple(x + p * y for x, y in zip(a, b))  # noqa: E731
power = lambda a, p: tuple(x * F(p) for x in a)  # noqa: E731
VEL = times(LEN, TIME, -1)
ACC = times(VEL, TIME, -1)
FORCE = times(MASS, ACC)
ENERGY = times(FORCE, LEN)


def powers(target, *parts):
    """The powers of the parts whose product has the target's dimensions."""
    p = gauss([[float(q[i]) for q in parts] for i in range(3)], [float(v) for v in target])
    return [F(v).limit_denominator(12) for v in p]


def check_units():
    assert FORCE == (1, 1, -2) and ENERGY == (1, 2, -2) and times(FORCE, power(LEN, 2), -1) == (1, -1, -2) and times(ENERGY, TIME, -1) == (1, 2, -3)
    assert times(times(FORCE, power(LEN, 2)), power(MASS, 2), -1) == (-1, 3, -2) and times(FORCE, LEN, -1) == (1, 0, -2)
    near(90 * 1000 / 3600, 25), near(2.7 / 1e3 * 1e6, 2700), near(15 * 3.6, 54), near(400 / 1e4, .04), near(2.5e6 / 1e3, 2500)
    said('physics/01-', '25 m/s', '2700 kg/m^3', 'M^{-1}L^3T^{-2}', '**54**', '**2500**', '**0.04**', 'ML^2T^{-3}', 'MT^{-2}')
    half = F(1, 2)
    assert times(VEL, TIME) == LEN == times(ACC, power(TIME, 2)) and power(times(ACC, LEN), half) == VEL and times(ACC, LEN) != VEL
    assert times(FORCE, times(LEN, VEL), -1) == (1, -1, -1)
    assert powers(TIME, MASS, LEN, ACC) == [0, half, -half]
    mu, rho = times(MASS, LEN, -1), times(MASS, power(LEN, 3), -1)
    assert times(power(FORCE, half), power(mu, -half)) == VEL
    assert powers(FORCE, MASS, VEL, LEN) == [1, 2, -1] and powers((F(1), F(-1), F(-2)), LEN, rho, ACC) == [1, 1, 1]
    near(2.01 * sqrt(9.8), 6.29, .005), near(2 * sqrt(6), 4.9, .005)
    said('physics/02-', '6.29', '4.9 s', 'ML^{-1}T^{-1}')


def pieces(f, a, b, n=20000):
    d = (b - a) / n
    return sum(f(a + (i + .5) * d) for i in range(n)) * d


def check_inertia():
    near(4 * 2 * .5 ** 2, 2), near(pieces(lambda x: x * x, -.5, .5), 1 / 12), near(pieces(lambda x: x * x, 0, 1), 1 / 3)
    near(pieces(lambda r: 2 * r ** 3, 0, 1), .5), near(pieces(lambda z: .75 * (1 - z * z) ** 2 / 2, -1, 1), .4), near(pieces(lambda c: (1 - c * c) / 2, -1, 1), 2 / 3)
    n, tot, dia, rim = 400, 0, 0, 0
    for i in range(n):          # a disc cut into small squares
        for j in range(n):
            x, y = (2 * i + 1) / n - 1, (2 * j + 1) / n - 1
            if x * x + y * y < 1:
                tot, dia, rim = tot + 1, dia + y * y, rim + (x - 1) ** 2 + y * y
    near(dia / tot, .25, 2e-3), near(rim / tot, 1.5, 2e-3)
    near(pieces(lambda x: x * x, -.2, .2) / .4 + pieces(lambda x: x * x, -.15, .15) / .3, .25 / 12, 1e-6), near(6 * .25 / 12, .125)
    I = 3 * .09 + 6 * .1 * .09 / 3
    near(I, .288), near(sqrt(I / 3.6), .283, 5e-4), near(.018 / .288, .0625), near(4 + 2 + .75, 6.75), near(.4 * 5 * .01 + 5 * .01, .07), near(20 * .81 / 3, 5.4), near(sqrt(5.4 / 20), .52, 5e-3)
    assert 2 * 3 - 2 * 3 == 0 and 2 * 3 + 2 * 3 == 12 and 6 - 4 - 4 == -2
    said('rigid-body-dynamics/08-', '2 kg m^2', '0.288', '0.283', '12 kg m^2', '6.75', '0.07', '5.4', '0.52', '0.125', '-2 kg m^2')


def cross(a, b):
    return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])


def check_spin():
    assert cross((0, 0, 3), (2, 1, 0)) == (-3, 6, 0) and cross((0, 0, 2), (1, -3, 0)) == (6, 2, 0) and cross((3, 4, 0), (10, 0, 0))[2] == -40
    near(cross((.4, .1, 0), (0, 50, 0))[2], 20), near(sqrt(45), 6.71, .005), near(20 * math.sin(rad(60)), 17.3, .05)
    L = .5 * 20 * .09 * 2 * pi * 600 / 60
    near(L, 56.5, .06), near(L / 10, 5.65, .006), near(4.5 * 2 / 1.5, 6), near(.5 * 4.5 * 4, 9), near(.5 * 1.5 * 36, 27), near(.6 * 10, 6), near(.5 * .6 * 100 - .5 * 36, 12)
    r, w, tot = (.3, .4, 0), (0, 5, 0), [0, 0, 0]
    for s in (1, -1):
        q = tuple(s * v for v in r)
        tot = [a + b for a, b in zip(tot, cross(q, cross(w, q)))]
    near(tot[0], -1.2), near(tot[1], .9), near(tot[2], 0)
    near(.012 * 2 * pi * 5, .377, 5e-4), near(300 / 360, .833, 5e-4), near(24 / .8, 30)
    said('rigid-body-dynamics/10-', '(-3, 6, 0)', '6.71', '17.3', '-40', '56.5', '-5.65', '6 rad/s', '0.377', '0.833', '30 rad/s', '(6, 2, 0)')


def follow_top(I, A, mgr, w, th, t_end, dt=2e-5, dphi=None, dth=0.):
    """The exact equations of a top on a fixed point: Runge-Kutta for the lean. Gives (largest lean, mean precession rate)."""
    Lz = I * w
    b = Lz * math.cos(th) + A * math.sin(th) ** 2 * (dphi if dphi is not None else 0)
    rate = lambda q: (b - Lz * math.cos(q)) / (A * math.sin(q) ** 2)  # noqa: E731
    acc = lambda q: rate(q) ** 2 * math.sin(q) * math.cos(q) - Lz * rate(q) * math.sin(q) / A + mgr * math.sin(q) / A  # noqa: E731
    q, v, phi, big = th, dth, 0, th
    for _ in range(int(t_end / dt)):
        k1, l1 = v, acc(q)
        k2, l2 = v + dt / 2 * l1, acc(q + dt / 2 * k1)
        k3, l3 = v + dt / 2 * l2, acc(q + dt / 2 * k2)
        k4, l4 = v + dt * l3, acc(q + dt * k3)
        phi += rate(q) * dt
        q, v = q + dt * (k1 + 2 * k2 + 2 * k3 + k4) / 6, v + dt * (l1 + 2 * l2 + 2 * l3 + l4) / 6
        big = max(big, q)
        if q > 1.4:
            break
    return big, phi / t_end


def check_top():
    near(3 / 7.2, .417, 5e-4), near(2 * pi / (3 / 7.2), 15.1, .05), near(.03 / (5e-5 * 200), 3), near(.03 / (5e-5 * 5), 120)
    lim = 2 * sqrt(1.2e-4 * .03) / 5e-5
    near(lim, 75.9, .05), near(lim * 60 / (2 * pi), 725, 1), near(50 * 300 * .02, 300)
    big, om = follow_top(5e-5, 1.2e-4, .03, 200, rad(30), 2)
    assert abs(om - 3) < .35 and big < rad(40), (om, big)
    # upright with a tiny lean: quiet above the limit, falling below it
    start = lambda w: follow_top(5e-5, 1.2e-4, .03, w, .01, 1.5)[0]  # noqa: E731
    assert start(90) < .05 and start(60) > .5, (start(90), start(60))
    I = .5 * .5 * .04 ** 2
    near(I, 4e-4), near(.25 / (I * 300), 2.08, 5e-3), near(.02 / (4e-5 * pi / 2), 318, .5), near(.6 * 80 * .5, 24), near(2 * sqrt(5e-4 * .08) / 2e-4, 63.2, .06)
    said('rigid-body-dynamics/15-', '0.417', '15.1 s', '3 rad/s', '120 rad/s', '75.9', '300 N m', '2.08', '318', '24 N m', '63.2')


def check_orbits():
    GM = G * ME
    near(GM / 3.982e14, 1, 1e-4), near(G * 4900, 3.27e-7, 1e-9), near(GM / RE_ ** 2, 9.81, .005), near(GM / 6.77e6 ** 2, 8.69, .005)
    v = sqrt(GM / 6.77e6)
    near(v, 7670, 1), near(2 * pi * 6.77e6 / v / 60, 92.4, .05), near(1.52 ** 1.5, 1.87, .005), near(5.2 ** 1.5, 11.9, .05)
    r = (GM * 86164 ** 2 / (4 * pi ** 2)) ** (1 / 3)
    near(r / 4.215e7, 1, 1e-4), near((r - RE_) / 1e3, 35800, 30), near(sqrt(2 * GM / RE_), 11200, 25), near(sqrt(2 * G * MM / RM), 2370, 5), near(G * MM / RM ** 2, 1.62, .005), near(11.2 * sqrt(2), 15.8, .05), near(sqrt(GM / 1e7), 6310, 1)
    # follow one planet (GM = 4 pi^2, so a year at a = 1) and test Kepler's three laws
    x, y, vx, vy, dt, g4 = 1.0, 0., 0., .8 * 2 * pi, 2e-5, 4 * pi ** 2
    a, t, area, far, slices = 1 / (2 - .64), 0, 0, 1, []
    while True:
        k = -g4 / math.hypot(x, y) ** 3
        vx, vy = vx + dt / 2 * k * x, vy + dt / 2 * k * y
        nx, ny = x + dt * vx, y + dt * vy
        area += (x * ny - y * nx) / 2
        k = -g4 / math.hypot(nx, ny) ** 3
        vx, vy, t = vx + dt / 2 * k * nx, vy + dt / 2 * k * ny, t + dt
        if int(t / .05) > len(slices):
            slices.append(area)
            area = 0
        far = min(far, math.hypot(nx, ny))
        if y < 0 <= ny:
            break
        # first law: the distances to the two foci add up to 2a
        assert abs(math.hypot(nx, ny) + math.hypot(nx - 2 * (1 - a), ny) - 2 * a) < 1e-4
        x, y = nx, ny
    near(t, a ** 1.5, 1e-3), near(1 + far, 2 * a, 1e-3)
    assert max(slices) - min(slices) < 2e-3 * slices[0]
    said('rigid-body-dynamics/23-', '3.27', '9.81', '8.69', '7670 m/s', '92.4', '1.87 years', '35\\,800', '11\\,200 m/s', '2370 m/s', '1.62', '11.9 years', '**15.8**', '6310', '1 km/s')


# ------------------------------------------------------------------ pictures
def sv(s, name, out=RBD):
    s.save(name + '.svg', out)


def draw_units():
    K.OUT = PHYS
    P = lambda s, n: sv(s, n, PHYS)  # noqa: E731
    s = Pic(560, 200, 'Five kilograms of rice')
    s.line(80, 60, 480, 60, INK, 5), s.poly([(280, 60), (262, 180), (298, 180)], SAND)
    for x in (130, 430):
        s.line(x, 60, x - 60, 130, GREY), s.line(x, 60, x + 60, 130, GREY), s.line(x - 66, 130, x + 66, 130, INK, 4)
    s.path('M 96 128 Q 84 88 116 80 L 144 80 Q 176 88 164 128 Z', INK, 2, WOOD), s.t(130, 112, 'rice')
    [s.block(378 + 26 * i, 117, 23, 23, '1', size=13, fill=SKY) for i in range(5)], s.t(430, 154, 'five 1 kg blocks', BLUE), s.t(130, 154, 'quantity', INK), P(s, 'uni-scale')
    s = Pic(560, 256, 'Where and when')
    s.arr(120, 180, 0, 210, 'x', BLUE), s.arr(120, 180, 90, 150, 'z', BLUE), s.arr(120, 180, 215, 90, 'y', BLUE)
    s.line(120, 180, 220, 204, GREY, 1.5, '5 4'), s.line(220, 204, 220, 80, GREY, 1.5, '5 4'), s.circle(220, 78, 6, RED), s.t(232, 72, 'mosquito', RED, 14, 'start')
    s.circle(450, 110, 50, '#ffffff', INK), s.line(450, 110, 450, 74, INK, 4), s.line(450, 110, 476, 122, INK, 4), s.t(450, 186, 'and one time'), s.t(236, 240, 'three lengths'), P(s, 'uni-space')
    s = Pic(640, 210, 'From base units to derived units')
    for i, (u, n) in enumerate((('kg', 'mass'), ('m', 'length'), ('s', 'time'))):
        box(s, 14, 12 + 64 * i, 100, 52, n, BLUE, 14, u)
        [arrow(s, 118, 38 + 64 * i, 256, 28 + 48 * j, '#94a3b8', 1.4) for j in range(4)]
    for j, (u, n) in enumerate((('N', 'kg m/s²'), ('J', 'kg m²/s²'), ('W', 'kg m²/s³'), ('Pa', 'kg/(m s²)'))):
        box(s, 262, 8 + 48 * j, 360, 40, f'{("newton", "joule", "watt", "pascal")[j]}, {u} = {n}', C5[j], 15)
    P(s, 'uni-tree')
    s = Pic(700, 170, 'A ladder of lengths')
    s.line(30, 90, 680, 90, INK, 2)
    for i, (p, n) in enumerate((('10⁻¹⁰ m', 'an atom'), ('10⁻⁴ m', 'a hair'), ('10⁻³ m', 'a small ant'), ('10⁰ m', 'a person'), ('10⁴ m', 'a town'), ('10⁷ m', 'the Earth'))):
        x = 60 + 116 * i
        s.circle(x, 90, 5 + 3 * i, C5[i % 5], INK), s.t(x, 60, p, C5[i % 5], 15), s.t(x, 136, n)
    P(s, 'uni-ladder')
    s = Pic(600, 130, 'Multiply by one')
    for x, a, b, c in ((90, '90 km', '1 h', 0), (300, '1000 m', '1 km', 1), (500, '1 h', '3600 s', 2)):
        s.t(x, 44, a, INK, 20), s.line(x - 50, 58, x + 50, 58, INK, 2.5), s.t(x, 84, b, INK, 20)
    s.t(195, 66, '×', INK, 22), s.t(400, 66, '×', INK, 22), s.line(92, 50, 124, 26, RED, 3), s.line(304, 90, 330, 66, RED, 3), s.line(84, 90, 112, 66, BLUE, 3), s.line(486, 50, 516, 26, BLUE, 3)
    s.t(300, 118, 'this is 1', GREY), s.t(500, 118, 'this is 1', GREY), P(s, 'uni-one')
    s = Pic(620, 164, 'Ninety kilometres an hour')
    s.ground(20, 600, 100), s.block(90, 78, 90, 26, fill=SKY), s.poly([(62, 65), (74, 44), (110, 44), (124, 65)], SKY), s.ball(66, 92, 9, fill=INK), s.ball(114, 92, 9, fill=INK), s.arr(140, 74, 0, 90, None, RED), s.dim(66, 126, 340, 126, '25 m in 1 s', 14, BLUE), s.t(470, 60, '90 km in 1 h', RED, 17), P(s, 'uni-ex1')
    s = Pic(520, 230, 'A cubic metre and a cubic centimetre')
    s.poly([(120, 60), (250, 60), (250, 190), (120, 190)], SKY), s.poly([(120, 60), (160, 26), (290, 26), (250, 60)], '#eff6ff'), s.poly([(250, 60), (290, 26), (290, 156), (250, 190)], '#bfdbfe')
    s.dim(120, 200, 250, 200, '100 cm', 14), s.dim(104, 60, 104, 190, '100 cm', 12), s.t(278, 196, '100 cm', GREY, 13.5, 'start'), s.block(400, 180, 8, 8, fill=RED), s.t(400, 162, '1 cm³', RED), s.t(400, 70, '1 m³ = 100 × 100 × 100', INK, 15), s.t(400, 92, '= 1 000 000 cm³', INK, 15), P(s, 'uni-ex2')
    s = Pic(600, 190, 'Three units, one dimension')
    for i, (l, t) in enumerate((('metres', '3 m'), ('feet', '9.8 feet'), ('footsteps', '4 footsteps'))):
        s.dim(40, 40 + 48 * i, 340, 40 + 48 * i, t, 14, C5[i]), arrow(s, 356, 40 + 48 * i, 436, 90, C5[i])
    s.rect(446, 54, 120, 72, INK), s.t(506, 102, 'L', '#ffffff', 34), P(s, 'uni-dim')

    def stack(name, title, items):
        s = Pic(170 * len(items) + 20, 230, title)
        for i, (h, topp, bot) in enumerate(items):
            x = 95 + 170 * i
            n = len(topp)
            [s.block(x - 20 * (n - 1) + 40 * k, 84, 34, 34, c, fill={'M': '#fed7aa', 'L': '#bfdbfe', 'T': '#bbf7d0'}[c], size=17) for k, c in enumerate(topp)]
            s.line(x - 66, 112, x + 66, 112, INK, 2.5)
            m = len(bot)
            [s.block(x - 20 * (m - 1) + 40 * k, 142, 34, 34, c, fill={'M': '#fed7aa', 'L': '#bfdbfe', 'T': '#bbf7d0'}[c], size=17) for k, c in enumerate(bot)]
            s.t(x, 196, h, INK, 16)
        P(s, name)
    stack('uni-ex3', 'Dimensions as blocks', [('force', 'ML', 'TT'), ('energy', 'MLL', 'TT'), ('pressure', 'M', 'LTT')])
    stack('uni-ex4', 'The dimensions of G', [('G', 'LLL', 'MTT')])
    s = Pic(480, 190, 'An angle is a length over a length')
    s.path(f'M 90 160 L 270 160 A 180 180 0 0 0 {90 + 180 * math.cos(rad(50)):.1f} {160 - 180 * math.sin(rad(50)):.1f} Z', INK, 2, SKY), s.arc(90, 160, 34, 0, 50, RED, 2.5), s.t(136, 148, 'θ', RED, 17), s.t(180, 180, 'radius: L', BLUE), s.t(274, 84, 'arc: L', ORANGE, 15, 'start'), s.t(390, 130, 'θ = L ÷ L = 1', INK, 18), P(s, 'uni-angle')
    s = Pic(640, 210, 'Across the force, and along it')
    s.ball(60, 110, 16, fill=GREY), s.block(155, 110, 180, 16, fill=SAND), s.arr(236, 104, 90, 64, 'F', RED), s.dim(60, 142, 236, 142, 'distance across F', -14, BLUE), s.t(150, 186, 'moment: N m', INK, 16)
    s.ground(340, 620, 128), s.block(400, 104, 50, 46, fill=WOOD), s.arr(428, 104, 0, 64, 'F', RED), s.dim(400, 148, 580, 148, 'distance along F', 14, BLUE), s.t(490, 194, 'work: J', INK, 16), P(s, 'uni-same')


def draw_dims():
    K.OUT = PHYS
    P = lambda s, n: sv(s, n, PHYS)  # noqa: E731
    s = Pic(560, 160, 'Terms of the same kind')
    for y, a, b, ok in ((40, 'L', 'L', True), (110, 'L', 'T', False)):
        s.block(120, y, 54, 44, a, fill='#bfdbfe', size=20), s.t(170, y + 7, '+', INK, 22), s.block(220, y, 54, 44, b, fill='#bfdbfe' if ok else '#bbf7d0', size=20), s.t(270, y + 7, '=', INK, 22), s.block(320, y, 54, 44, 'L' if ok else '?', fill='#bfdbfe' if ok else '#fecaca', size=20), tick(s, 410, y, ok), s.t(440, y + 6, 'allowed' if ok else 'nonsense', GREEN if ok else RED, 16, 'start')
    P(s, 'dan-rule')
    chain('dan-steps', 'Checking a formula', [('1. Each term', 'write its dimensions'), ('2. Pure numbers', 'ignore them'), ('3. Compare', 'any odd one out? wrong')], W=620, h=80)
    s = Pic(520, 120, 'All three are lengths')
    for i, t in enumerate(('s', 'ut', '½at²')):
        box(s, 20 + 170 * i, 16, 130, 84, 'L', C5[i], 20, t)
        if i:
            s.t(170 * i + 5, 66, '=' if i == 1 else '+', INK, 22)
    P(s, 'dan-ex1')
    s = Pic(560, 140, 'Two formulas on test')
    for y, f, d, ok in ((36, 'v = 2gh', 'L²T⁻²', False), (100, 'v = √(2gh)', 'LT⁻¹', True)):
        box(s, 16, y - 24, 190, 48, f, INK, 17), arrow(s, 212, y, 262, y), box(s, 270, y - 24, 130, 48, d, GREEN if ok else RED, 17), tick(s, 436, y, ok), s.t(460, y + 6, 'a speed' if ok else 'not a speed', GREEN if ok else RED, 15, 'start')
    P(s, 'dan-ex2')
    s = Pic(360, 240, 'A ball falling through oil')
    s.path('M 90 20 L 90 220 L 270 220 L 270 20', INK, 4), s.rect(92, 44, 176, 174, '#fef3c7'), s.ball(180, 128, 20, fill='#94a3b8'), s.arr(180, 106, 90, 46, None, BLUE), s.t(192, 74, 'drag', BLUE, 14, 'start'), s.arr(180, 150, 270, 46, None, RED), s.t(192, 190, 'weight', RED, 14, 'start'), s.t(290, 134, 'v', INK, 16), s.arr(310, 110, 270, 44, None, INK), P(s, 'dan-ex3')
    chain('dan-find', 'Finding a formula', [('1. Guess', 'what could matter?'), ('2. Powers', 'k times each to a power'), ('3. Dimensions', 'put them in'), ('4. Match', 'M, L and T'), ('5. Solve', 'small equations')], W=780, h=84)
    s = Pic(420, 240, 'A pendulum')
    s.ground(130, 290, 24), s.line(210, 24, 210, 190, GREY, 1.4, '5 4')
    x, y = at(210, 24, -65, 160)
    s.line(210, 24, x, y, INK, 2.5), s.ball(x, y, 15, 'm', size=13), s.t(262, 92, 'l', BLUE, 18), s.arr(x, y + 16, 270, 36, None, RED), s.t(x + 12, y + 50, 'mg', RED, 14, 'start'), s.arc(210, 24, 160, 245, 293, GREY, 1.5), P(s, 'dan-ex4')
    s = Pic(500, 270, 'The slope is k')
    p = Plot(s, (60, 26, 370, 200), (0, .5), (0, 3.2), (.1, .2, .3, .4, .5), (1, 2, 3), ' ', 'time of a swing (s)')
    s.t(438, 230, '√(l/g)', INK, 14, 'start')
    p.curve(lambda x: 2 * pi * x, 0, .5), p.dot(1 / sqrt(9.8), 2.01, '(0.319, 2.01)', ORANGE, 10, 16), p.text(.14, 2.4, 'slope = k = 6.29', BLUE, 15), P(s, 'dan-k')
    s = Pic(520, 150, 'A wave on a string')
    s.path('M 60 80 ' + ' '.join(f'L {60 + i} {80 - 30 * math.exp(-((i - 190) / 40) ** 2):.1f}' for i in range(0, 401, 5)), INK, 3), s.circle(60, 80, 6, INK), s.arr(462, 80, 0, 34, 'F', RED), s.arr(260, 34, 0, 60, 'v', BLUE), s.t(130, 112, 'mass of each metre: μ', GREEN, 15), P(s, 'dan-ex5')
    s = Pic(560, 220, 'What the sieve lets through')
    s.path('M 120 100 L 150 140 L 410 140 L 440 100', INK, 4), [s.line(160 + 25 * i, 140, 168 + 25 * i, 140, '#ffffff', 5) for i in range(10)]
    box(s, 150, 62, 120, 40, 'v = 2gh', RED, 16), box(s, 290, 62, 120, 40, 's = vt²', RED, 16), box(s, 160, 164, 130, 40, 's = ut + at²', ORANGE, 15), box(s, 310, 164, 130, 40, 's = ut + ½at²', GREEN, 15), s.t(280, 32, 'caught: wrong dimensions', RED, 15), s.t(80, 190, 'gets through:', INK, 14), P(s, 'dan-sieve')


def axle(s, x, y1, y2, c=RED):
    s.line(x, y1, x, y2, c, 2.4, '8 5')


def draw_inertia():
    K.OUT = RBD
    s = Pic(620, 200, 'A broom about its middle and about its end')
    for x0, ax, t in ((40, 145, 'about the middle: easy'), (350, 350, 'about the end: hard')):
        s.rect(x0, 90, 210, 10, WOOD, INK), s.poly([(x0 + 180, 80), (x0 + 232, 74), (x0 + 232, 116), (x0 + 180, 110)], '#d6a25a'), axle(s, ax, 36, 152), s.arc(ax, 58, 24, 200, 500, BLUE, 2.6, head=True), s.t(x0 + 110, 184, t, INK, 16)
    sv(s, 'moi-broom')
    bars('moi-square', 'The same kilogram, further out', [('at 1 m', 1, GREEN, '1 kg m²'), ('at 2 m', 4, ORANGE, '4 kg m²'), ('at 3 m', 9, RED, '9 kg m²')], W=600, left=90)
    s = Pic(420, 270, 'Four balls on a frame')
    c = [(90, 40), (330, 40), (330, 220), (90, 220)]
    s.poly(c, 'none'), s.line(210, 130, 330, 40, BLUE, 2, '6 4'), s.t(256, 80, '0.5 m', BLUE), [s.ball(x, y, 17, '2', size=14) for x, y in c], s.circle(210, 130, 6, RED), s.t(210, 156, 'axis', RED), s.dim(90, 250, 330, 250, '0.8 m', -13), s.dim(56, 40, 56, 220, '0.6 m', 10), sv(s, 'moi-ex1')
    s = Pic(560, 150, 'A thin piece of a rod')
    s.rect(60, 60, 440, 18, WOOD, INK), axle(s, 280, 24, 116), s.rect(400, 58, 12, 22, RED, INK), s.t(406, 48, 'dx', RED), s.dim(280, 100, 406, 100, 'x', -14, BLUE), s.t(60, 104, '−l/2'), s.t(500, 104, 'l/2'), sv(s, 'moi-ex2')
    s = Pic(380, 270, 'A disc cut into rings')
    s.circle(190, 134, 112, WOOD, INK), s.add(f'<circle cx="190" cy="134" r="76" fill="none" stroke="{RED}" stroke-width="12"/>'), [s.add(f'<circle cx="190" cy="134" r="{r}" fill="none" stroke="#d6a25a"/>') for r in (24, 46, 96)], s.line(190, 134, 190, 58, BLUE, 2.4), s.t(180, 104, 'r', BLUE, 16), s.t(330, 212, 'dr', RED, 16), s.line(318, 206, 246, 184, RED, 1.4), s.line(190, 134, 302, 134, INK, 2), s.t(232, 128, 'R', INK, 16), sv(s, 'moi-ex3')
    bars('moi-table', 'The number in front of mR²', [('thin ring', 1, RED, '1'), ('hollow ball', 2 / 3, ORANGE, '2/3'), ('disc', .5, BLUE, '1/2'), ('solid ball', .4, GREEN, '2/5')], W=600, left=110)
    s = Pic(440, 240, 'Two parallel axes')
    s.path('M 110 130 Q 90 60 180 60 Q 260 50 300 100 Q 340 170 250 190 Q 140 206 110 130 Z', INK, 2, WOOD), axle(s, 210, 20, 220, BLUE), axle(s, 290, 20, 220), s.circle(210, 126, 5, BLUE), s.t(198, 122, 'G', BLUE, 16, 'end'), s.dim(210, 146, 290, 146, 'd', -14), s.t(206, 236, 'smallest I', BLUE), s.t(300, 34, 'smallest I + md²', RED, 15, 'start'), sv(s, 'moi-par')
    s = Pic(560, 220, 'A rod about its end, and a disc on a nail')
    s.rect(50, 90, 200, 14, WOOD, INK), axle(s, 50, 40, 156), axle(s, 150, 50, 146, BLUE), s.dim(50, 126, 150, 126, 'l/2', -14), s.t(150, 190, 'rod: d = l/2', INK, 16), s.ball(420, 104, 70), s.circle(420, 38, 6, RED), s.circle(420, 104, 4, BLUE), s.line(420, 38, 420, 104, INK, 2), s.t(430, 78, 'R', INK, 15, 'start'), s.t(420, 200, 'disc: d = R', INK, 16), sv(s, 'moi-ex4')
    s = Pic(420, 250, 'A flat plate and three axes')
    s.poly([(110, 170), (270, 170), (330, 110), (170, 110)], SKY), s.arr(220, 140, 0, 160, 'x', BLUE), s.arr(220, 140, 225, 100, 'y', GREEN), s.arr(220, 140, 90, 110, None, RED), s.t(234, 36, 'z = across the plate', RED, 14, 'start'), sv(s, 'moi-perp')
    s = Pic(360, 210, 'A spinning coin')
    s.ground(60, 300, 176), s.add(f'<ellipse cx="180" cy="110" rx="34" ry="64" fill="{WOOD}" stroke="{INK}" stroke-width="2.5"/>'), axle(s, 180, 20, 190), s.arc(180, 36, 26, 200, 500, BLUE, 2.6, head=True), s.t(222, 116, 'a diameter', RED, 14, 'start'), sv(s, 'moi-ex5')

    def wheel(s, x, y, r, w=9, n=6):
        s.add(f'<circle cx="{x}" cy="{y}" r="{r}" fill="none" stroke="{INK}" stroke-width="{w}"/>'), [s.line(x, y, *at(x, y, 90 + 360 / n * i, r), GREY, 2.6) for i in range(n)], s.circle(x, y, 6, RED)
    s = Pic(560, 230, 'Rim and spokes')
    wheel(s, 120, 115, 88), box(s, 260, 40, 270, 60, '3 kg gives 0.27', BLUE, 16, 'rim'), box(s, 260, 122, 270, 60, '0.6 kg gives only 0.018', GREY, 16, 'six spokes'), sv(s, 'moi-ex6')
    s = Pic(560, 230, 'The same I')
    wheel(s, 130, 105, 85), s.t(276, 112, '=', INK, 30), s.add(f'<circle cx="420" cy="105" r="{85 * .283 / .3:.0f}" fill="none" stroke="{RED}" stroke-width="5"/>'), s.line(420, 105, 500, 105, BLUE, 2), s.t(456, 98, 'k', BLUE, 17), s.t(130, 218, '3.6 kg, 0.288 kg m²'), s.t(420, 218, '3.6 kg, all at 0.283 m', RED), sv(s, 'moi-gyr')
    s = Pic(360, 260, 'Plus and minus quarters')
    for x, y, t, c in ((180, 20, '+', '#dcfce7'), (60, 20, '−', '#fee2e2'), (60, 130, '+', '#dcfce7'), (180, 130, '−', '#fee2e2')):
        s.rect(x, y, 120, 110, c), s.t(x + (98 if x > 100 else 22), y + (30 if y < 100 else 92), t, INK, 26)
    s.line(60, 130, 300, 130, INK, 2), s.line(180, 20, 180, 240, INK, 2), s.t(312, 135, 'x'), s.t(180, 14, 'y'), s.ball(130, 80, 13), s.ball(230, 80, 13), s.line(143, 80, 217, 80, BLUE, 2, '5 4'), s.t(180, 256, 'mirror images cancel', BLUE), sv(s, 'moi-quart')
    s = Pic(600, 210, 'Balanced and lopsided')
    for x0, a, b, t in ((150, (3, 1), (-3, 1), '(a) product: 0'), (450, (3, 1), (-3, -1), '(b) product: 12')):
        P = lambda p: (x0 + 36 * p[0], 95 - 36 * p[1])  # noqa: E731,B023
        axle(s, x0, 20, 164), s.line(x0 - 134, 95, x0 + 134, 95, GREY, 1.5), s.line(*P(a), *P(b), INK, 3), [s.ball(*P(p), 14, '2', size=13) for p in (a, b)], s.t(x0, 196, t, INK, 16)
    sv(s, 'moi-ex7')


def draw_spin():
    K.OUT = RBD
    s = Pic(420, 240, 'The right-hand rule')
    s.line(200, 226, 200, 40, INK, 5), s.add(f'<ellipse cx="200" cy="160" rx="90" ry="26" fill="{WOOD}" fill-opacity=".7" stroke="{INK}"/>'), s.arr(200, 120, 90, 90, None, RED, w=4), s.t(214, 40, 'ω: your thumb', RED, 16, 'start')
    s.path('M 112 150 Q 120 192 210 194 Q 280 190 290 166', BLUE, 4), arrow(s, 288, 172, 292, 158, BLUE, 4), s.t(300, 200, 'your fingers', BLUE, 16, 'start'), sv(s, 'ang-hand')

    def table(s, x, y, r, sense=1):
        s.circle(x, y, r, SKY, INK), s.circle(x, y, 5, INK), s.arc(x, y, r + 14, 20, 60, GREY, 2.4, head=True)
    s = Pic(400, 260, 'Velocity points round the circle')
    table(s, 180, 134, 100), s.line(180, 134, 280, 134, BLUE, 2.4), s.t(226, 154, 'r', BLUE, 16), s.arr(230, 134, 90, 44, None, RED), s.arr(280, 134, 90, 88, None, RED), s.t(292, 60, 'v = ωr', RED, 16, 'start'), s.t(300, 236, 'ω points at you', INK, 14), sv(s, 'ang-v')
    s = Pic(420, 300, 'The point (2, 1)')
    p = Plot(s, (50, 30, 300, 240), (-2.5, 3.75), (-1, 4), (-2, -1, 1, 2, 3), (1, 2, 3), 'x', None)
    a, b, c = p.P(0, 0), p.P(2, 1), p.P(2 - 3 * .4, 1 + 6 * .4)
    arrow(s, *a, *b, BLUE, 3), arrow(s, *b, *c, RED, 3), s.t(b[0] + 8, b[1] + 16, 'r = (2, 1)', BLUE, 14, 'start'), s.t(c[0] + 10, c[1] - 2, 'v = (−3, 6)', RED, 14, 'start'), sv(s, 'ang-ex1')
    s = Pic(560, 180, 'Three pushes on a door')
    s.circle(60, 70, 8, INK), s.rect(60, 64, 380, 12, WOOD, INK), s.t(46, 46, 'hinge'), s.arr(420, 140, 90, 62, None, GREEN), s.t(420, 166, 'opens: big r', GREEN, 15), s.arr(66, 140, 90, 60, None, RED), s.t(90, 166, 'nothing: r = 0', RED, 15), s.arr(530, 70, 180, 84, None, RED), s.t(470, 46, 'nothing: along the door', RED, 14), sv(s, 'ang-door')
    s = Pic(480, 210, 'A pull at 60 degrees')
    s.poly([at(70, 140, 60 * i, 26) for i in range(6)], GREY), s.block(210, 140, 260, 18, fill=SAND), s.arr(330, 134, 120, 100, '80 N', RED), s.arc(330, 134, 40, 120, 180, INK, 2), s.t(276, 112, '60°'), s.dim(70, 178, 330, 178, '0.25 m', -14, BLUE), sv(s, 'ang-ex2')
    s = Pic(520, 200, 'A bird that flies past')

    def bird(s, x, y, k=1.0):
        s.path(f'M {x - 26 * k} {y - 12 * k} Q {x - 10 * k} {y - 14 * k} {x} {y} Q {x + 10 * k} {y - 14 * k} {x + 26 * k} {y - 12 * k}', INK, 4)
    person(s, 120, 184, 1.0), s.line(40, 50, 480, 50, GREY, 1.5, '6 5'), bird(s, 330, 50), s.arr(362, 50, 0, 80, 'v', RED), arrow(s, 126, 104, 322, 56, BLUE, 2.6), s.t(232, 100, 'r', BLUE, 17), sv(s, 'ang-bird')
    s = Pic(420, 270, 'Clockwise about you')
    p = Plot(s, (40, 20, 320, 220), (0, 8), (0, 5.5), (3, 6), (4,), 'x', None)
    a, b, c = p.P(0, 0), p.P(3, 4), p.P(5.5, 4)
    arrow(s, *a, *b, BLUE, 2.6), bird(s, *b, .8), arrow(s, b[0] + 24, b[1], *c, RED, 3), s.t(c[0] + 6, c[1] + 5, '5 m/s', RED, 14, 'start'), s.t(b[0], b[1] - 20, '(3, 4)'), s.arc(*a, 90, 62, 22, ORANGE, 2.6, head=True), s.t(150, 176, 'clockwise: −40', ORANGE, 15, 'start'), sv(s, 'ang-ex3')
    s = Pic(440, 250, 'Many pieces add up')
    table(s, 140, 128, 96), [s.block(*at(140, 128, a, r), 12, 12, a=a, fill=RED if (a, r) == (30, 70) else WOOD) for r in (35, 70) for a in range(30, 390, 60)], s.t(350, 90, 'one piece:', RED, 15), s.t(350, 114, 'mr²ω', RED, 18), s.t(350, 156, 'all of them:', INK, 15), s.t(350, 182, 'L = Iω', INK, 20), sv(s, 'ang-body')
    s = Pic(500, 216, 'A flywheel')
    s.line(70, 100, 330, 100, INK, 8), s.add(f'<ellipse cx="180" cy="100" rx="26" ry="82" fill="#94a3b8" stroke="{INK}" stroke-width="2.5"/>'), s.arr(334, 100, 0, 90, None, RED, w=4), s.t(380, 82, 'L = 56.5', RED, 16), s.t(180, 206, '20 kg, 600 rpm'), sv(s, 'ang-ex4')
    s = Pic(460, 250, 'Slowing down')
    p = Plot(s, (60, 26, 330, 180), (0, 11), (0, 65), (2, 4, 6, 8, 10), (20, 40, 60), ' ', 'angular momentum (kg m²/s)')
    s.t(398, 211, 't (s)', INK, 14, 'start')
    p.curve(lambda x: 56.5 - 5.65 * x, 0, 10), p.dot(0, 56.5, '56.5', ORANGE), p.text(7.4, 32, 'slope = τ = −5.65', BLUE, 14), sv(s, 'ang-stop')
    s = Pic(520, 220, 'Arms out and arms in')
    for x, w, t, c, out in ((140, '2 rad/s', 'arms out: big I', BLUE, 1), (380, '6 rad/s', 'arms in: small I', RED, 0)):
        person(s, x, 180, 1.4, c, 1), s.t(x, 212, t, c, 16), s.arc(x, 40, 34 if out else 24, 160, 470 if out else 510, c, 3, head=True), s.t(x + 64, 46, w, c, 15, 'start')
        if out:
            s.line(x - 18, 100, x - 74, 94, '#6b3e1f', 9), s.line(x + 18, 100, x + 74, 94, '#6b3e1f', 9)
        else:
            s.path(f'M {x - 18} 102 L {x + 12} 122 M {x + 18} 102 L {x - 12} 122', '#6b3e1f', 8)
    sv(s, 'ang-skater')
    bars('ang-ex5', 'What stays and what grows', [('L before', 9, BLUE, '9'), ('L after', 9, BLUE, '9'), ('energy before', 9, ORANGE, '9 J'), ('energy after', 27, RED, '27 J')], W=600, left=120)
    s = Pic(640, 180, 'Two discs become one')
    for x, y, c, t in ((110, 60, '#93c5fd', '10 rad/s'), (110, 120, '#fcd34d', 'at rest')):
        s.rect(x - 70, y - 11, 140, 22, c, INK), s.t(x + 84, y + 6, t, INK, 15, 'start')
    s.line(110, 16, 110, 160, INK, 4), arrow(s, 290, 92, 360, 92, INK, 3), s.line(470, 16, 470, 160, INK, 4), s.rect(400, 70, 140, 22, '#93c5fd', INK), s.rect(400, 92, 140, 22, '#fcd34d', INK), s.t(548, 84, '6 rad/s', RED, 15, 'start'), s.t(548, 106, 'together', RED, 15, 'start'), sv(s, 'ang-ex6')
    s = Pic(420, 270, 'L leans away from omega')
    c = (210, 140)
    axle(s, 210, 20, 256, GREY), s.line(210 - 78, 140 + 104, 210 + 78, 140 - 104, INK, 4), s.ball(288, 36, 14, '1', size=13), s.ball(132, 244, 14, '1', size=13), s.arr(*c, 90, 96, None, BLUE, w=3.4), s.t(204, 38, 'ω', BLUE, 18, 'end'), s.arr(*c, math.degrees(math.atan2(.9, -1.2)), 130, 'L', RED, w=3.4, size=18), sv(s, 'ang-tilt')


def topshape(s, x, y, a, k=1.0, fill=WOOD):
    """A top on its point (x, y), its axle leaning a degrees from the vertical, to the right."""
    c, d = math.cos(rad(a)), math.sin(rad(a))
    Q = lambda u, v: (x + k * (u * c + v * d), y + k * (u * d - v * c))  # noqa: E731
    s.poly([Q(0, 0), Q(44, 62), Q(36, 80), Q(8, 86), Q(8, 118), Q(-8, 118), Q(-8, 86), Q(-36, 80), Q(-44, 62)], fill)
    s.line(*Q(-44, 62), *Q(44, 62), RED, 2)
    return Q


def draw_top():
    K.OUT = RBD
    s = Pic(660, 220, 'Top, gyroscope and gyrostat')
    s.ground(30, 190, 180), topshape(s, 110, 180, 12), s.t(110, 212, 'a top')
    s.add(f'<circle cx="330" cy="100" r="78" fill="none" stroke="{GREY}" stroke-width="5"/><ellipse cx="330" cy="100" rx="66" ry="26" fill="none" stroke="{BLUE}" stroke-width="4"/>'), s.line(330, 34, 330, 166, INK, 4), s.add(f'<ellipse cx="330" cy="100" rx="44" ry="14" fill="{WOOD}" stroke="{INK}" stroke-width="2"/>'), s.t(330, 212, 'a gyroscope in rings')
    s.rect(480, 40, 150, 130, SKY, INK, 2.5), s.line(555, 54, 555, 156, GREY, 4), s.add(f'<ellipse cx="555" cy="105" rx="52" ry="16" fill="{WOOD}" stroke="{INK}" stroke-width="2" stroke-dasharray="6 4"/>'), s.t(555, 212, 'a gyrostat'), sv(s, 'top-three')
    s = Pic(520, 310, 'Spin, precession, nutation')
    s.ground(130, 330, 280), axle(s, 230, 20, 280, GREY)
    Q = topshape(s, 230, 280, 24, 1.3)
    tip = Q(0, 118)
    cx, cy, rx = 230, tip[1] - 10, tip[0] - 230
    s.path('M ' + ' L '.join(f'{cx + (rx + 14) * math.cos(u):.1f} {cy + 24 * math.sin(u) + 5 * math.sin(9 * u):.1f}' for u in [2 * pi * i / 240 for i in range(241)]), ORANGE, 2.6)
    s.arr(*tip, 66, 44, None, RED), s.t(tip[0] + 26, tip[1] - 36, 'spin axle', RED, 15, 'start'), s.t(60, cy - 34, 'precession:', ORANGE, 15), s.t(60, cy - 15, 'slowly round', ORANGE, 14), s.t(400, cy + 24, 'the waves are', ORANGE, 14), s.t(400, cy + 43, 'nutation', ORANGE, 15), sv(s, 'top-motions')
    s = Pic(500, 240, 'From above: the arrow turns')
    s.circle(70, 180, 7, INK), arrow(s, 70, 180, 400, 180, BLUE, 4), arrow(s, 400, 180, 400, 100, RED, 3.4), arrow(s, 70, 180, 396, 101, GREEN, 4), s.t(240, 204, 'L before', BLUE, 16), s.t(412, 146, 'τ Δt', RED, 16, 'start'), s.t(210, 124, 'L after', GREEN, 16), s.arc(70, 180, 130, 0, 13.5, INK, 2), s.t(216, 170, 'Δφ'), s.t(250, 40, 'It turns. It hardly gets longer.', INK, 16), s.t(70, 210, 'support'), sv(s, 'top-why')
    rate = lambda w: 600 / w  # noqa: E731

    def curve(name, title, pts):
        s = Pic(520, 270, title)
        p = Plot(s, (60, 26, 370, 200), (0, 320), (0, 11), (100, 200, 300), (2, 4, 6, 8, 10), ' ', 'precession Ω (rad/s)')
        s.t(438, 231, 'spin ω', INK, 14, 'start')
        p.curve(rate, 30, 320), [p.dot(w, rate(w), f'({w}, {rate(w):g})') for w in pts], sv(s, name)
        return p
    curve('top-rate', 'Slower spin, faster walk', ())
    curve('top-ex3', 'Two moments in the life of a top', (200, 120))
    s = Pic(500, 270, 'A wheel on a string')
    s.line(140, 16, 140, 130, INK, 2.4), s.line(140, 130, 330, 130, INK, 6), s.add(f'<ellipse cx="300" cy="130" rx="22" ry="80" fill="none" stroke="{INK}" stroke-width="9"/>'), [s.line(300, 130, 300 + 22 * math.cos(a), 130 + 80 * math.sin(a), GREY, 1.6) for a in [pi * i / 4 for i in range(8)]]
    s.arr(300, 130, 270, 120, None, RED), s.t(310, 254, '20 N', RED, 15, 'start'), s.dim(140, 160, 278, 160, '0.15 m', -14, BLUE), s.arr(334, 130, 0, 80, 'L', BLUE, w=3.6, size=17), s.path('M 90 84 Q 140 108 190 84', ORANGE, 3), arrow(s, 184, 88, 192, 82, ORANGE, 3), s.t(66, 66, 'once in 15.1 s', ORANGE, 15), sv(s, 'top-ex1')
    s = Pic(480, 280, 'Only the level part goes round')
    a = 32
    axle(s, 160, 20, 260, GREY)
    tx, ty = at(160, 250, 90 - a, 210)
    s.arr(160, 250, 90 - a, 210, 'L', BLUE, w=4, size=18), arrow(s, 160, ty, tx, ty, RED, 3), s.t((160 + tx) / 2, ty + 44, 'L sin θ', RED, 16), s.arc(160, 250, 60, 90 - a, 90, INK, 2), s.t(180, 176, 'θ', INK, 17), s.add(f'<ellipse cx="160" cy="{ty:.0f}" rx="{tx - 160:.0f}" ry="26" fill="none" stroke="{ORANGE}" stroke-width="2.4" stroke-dasharray="7 5"/>'), s.t(380, 150, 'torque: mgr sin θ', INK, 15), sv(s, 'top-lean')
    s = Pic(460, 270, 'A wooden top')
    s.ground(100, 300, 244)
    Q = topshape(s, 190, 244, 18, 1.4)
    g = Q(0, 60)
    s.circle(*g, 6, INK), s.arr(*g, 270, 64, None, RED), s.t(g[0] - 12, g[1] + 40, '1 N', RED, 15, 'end'), s.arr(*Q(0, 118), 72, 44, None, BLUE), s.t(Q(0, 118)[0] + 26, 44, 'ω = 200 rad/s', BLUE, 15, 'start'), s.t(364, 150, 'Ω = 3 rad/s', ORANGE, 17), sv(s, 'top-ex2')
    s = Pic(420, 250, 'Both the same way round')
    s.add(f'<circle cx="190" cy="125" r="96" fill="none" stroke="{GREY}" stroke-width="1.6" stroke-dasharray="6 5"/>'), s.circle(190, 125, 5, INK), s.t(190, 148, 'the point'), s.ball(286, 125, 26), s.arc(286, 125, 36, 200, 500, BLUE, 3, head=True), s.arc(190, 125, 96, 30, 100, ORANGE, 3.4, head=True), s.t(332, 82, 'spin', BLUE, 16, 'start'), s.t(92, 26, 'precession', ORANGE, 16), sv(s, 'top-way')

    def scale(name, title, marks):
        s = Pic(620, 130, title)
        X = lambda w: 40 + w * 2.4  # noqa: E731
        s.rect(X(0), 50, X(75.9) - X(0), 26, '#fecaca', INK), s.rect(X(75.9), 50, X(225) - X(75.9), 26, '#bbf7d0', INK), s.line(X(75.9), 36, X(75.9), 88, INK, 3), s.t((X(0) + X(75.9)) / 2, 68, 'wobbles, falls', RED, 14), s.t((X(75.9) + X(225)) / 2, 68, 'can sleep upright', GREEN, 14)
        s.t(X(75.9), 108, '75.9 rad/s' if marks else 'the limit')
        for w, c in marks:
            s.poly([(X(w), 48), (X(w) - 7, 34), (X(w) + 7, 34)], c), s.t(X(w), 26, f'{w}', c, 15)
        s.t(X(225), 108, 'faster →' if not marks else 'ω in rad/s', GREY), sv(s, name)
    scale('top-sleep', 'Fast enough to sleep', ())
    scale('top-ex4', 'The wooden top at two speeds', ((60, RED), (200, GREEN)))
    s = Pic(620, 220, 'A ship that turns')
    s.poly([(40, 80), (500, 80), (590, 120), (500, 160), (40, 160)], SKY), s.line(150, 120, 420, 120, INK, 8), s.rect(230, 92, 110, 56, '#94a3b8', INK), [s.line(230 + 22 * i, 92, 230 + 22 * i, 148, INK, 1.4) for i in range(1, 5)]
    [s.rect(x - 10, 106, 20, 28, WOOD, INK) for x in (150, 420)], s.t(150, 74, 'pushes up', RED, 15), s.t(420, 74, 'pushes down', RED, 15), s.path('M 594 108 Q 600 70 556 44', ORANGE, 3), arrow(s, 566, 49, 552, 42, ORANGE, 3), s.t(500, 30, 'the ship turns left', ORANGE, 15), s.t(285, 190, 'turbine, 300 rad/s', BLUE, 15), sv(s, 'top-ex5')
    s = Pic(640, 210, 'Ship, spacecraft, Earth')
    s.path('M 30 118 L 180 118 L 156 154 L 54 154 Z', INK, 2.5, WOOD), s.rect(84, 84, 46, 34, '#ffffff', INK), s.path('M 14 160 Q 34 148 54 160 T 94 160 T 134 160 T 174 160 T 200 158', BLUE, 3), s.t(105, 200, 'steady ship')
    s.rect(290, 92, 56, 56, GREY, INK), [s.rect(x, 104, 54, 32, '#93c5fd', INK) for x in (230, 352)], s.circle(318, 120, 14, WOOD, INK), s.t(318, 200, 'turns without fuel')
    s.circle(530, 112, 54, '#93c5fd', INK), s.line(*at(530, 112, 66.5, 86), *at(530, 112, 246.5, 86), RED, 3), axle(s, 530, 18, 186, GREY), s.t(530, 206, 'once in 26 000 years'), sv(s, 'top-uses')


def globe(s, x, y, r, lab='Earth', c='#93c5fd'):
    s.circle(x, y, r, c, INK)
    if lab:
        s.t(x, y + 5, lab)


def draw_grav():
    K.OUT = RBD
    s = Pic(620, 230, 'The pull between two masses')
    s.ball(110, 70, 38, 'm₁', size=16), s.ball(420, 70, 22, 'm₂', size=15), s.arr(150, 70, 0, 60, 'F', RED, size=17), s.arr(396, 70, 180, 60, 'F', RED, size=17), s.dim(110, 128, 420, 128, 'r, between the centres', -14, BLUE)
    for i, (n, f) in enumerate((('r', 180), ('2r', 45), ('3r', 20))):
        x = 60 + 190 * i
        s.rect(x, 184, f, 18, RED), s.t(x, 176, f'at {n}: F' + ('' if i == 0 else f'/{(i + 1) ** 2}'), INK, 14, 'start')
    sv(s, 'grv-law')
    s = Pic(460, 200, 'Two friends')
    person(s, 130, 160, 1.4, BLUE), person(s, 330, 160, 1.4, GREEN, 1), s.arr(160, 90, 0, 30, None, RED), s.arr(300, 90, 180, 30, None, RED), s.t(230, 60, '0.000 000 327 N', RED, 15), s.dim(130, 176, 330, 176, '1 m', -13), sv(s, 'grv-ex1')
    s = Pic(560, 230, 'Smaller g higher up')
    globe(s, 40, 115, 100, None), s.t(74, 120, 'Earth')
    for r, g in ((1, 9.81), (2, 2.45), (3, 1.09), (4, .61)):
        x = 40 + 100 * r + (8 if r == 1 else 0)
        s.arr(x + max(g * 7, 14), 115, 180, max(g * 7, 14), None, RED), s.t(x + 16, 146, f'{g:g}', RED, 15), s.t(x + 16, 176, f'{r}R' if r > 1 else 'R', BLUE, 15)
    s.t(330, 40, 'g in m/s², at distances from the centre', INK, 15), sv(s, 'grv-g')
    bars('grv-ex2', 'g on the ground and in the station', [('ground', 9.81, BLUE, '9.81 m/s²'), ('400 km up', 8.69, GREEN, '8.69 m/s²')], W=600, left=100)
    e, A = .6, 170
    B = A * sqrt(1 - e * e)

    def where(t):
        """Where the planet is after a share t of its year (Sun at the right-hand focus)."""
        M, E = 2 * pi * t, pi
        for _ in range(60):
            E -= (E - e * math.sin(E) - M) / (1 - e * math.cos(E))
        return 300 + A * (math.cos(E) - e) + A * e, 160 - B * math.sin(E)
    sun = (300 + A * e, 160)

    def ellipse(s):
        s.add(f'<ellipse cx="300" cy="160" rx="{A}" ry="{B:.1f}" fill="none" stroke="{INK}" stroke-width="2.4"/>'), s.circle(*sun, 13, '#facc15', INK)
    s = Pic(600, 320, 'An ellipse with equal areas')
    for t0, c in ((-.04, '#fdba74'), (.46, '#93c5fd')):
        s.poly([sun] + [where((t0 + .08 * i / 40) % 1) for i in range(41)], c, INK, 1.4)
    ellipse(s), s.circle(300 - A * e, 160, 4, INK), s.t(300 - A * e, 206, 'empty focus', GREY, 13), s.t(sun[0] - 60, 214, 'Sun at a focus', INK, 14), s.t(520, 160, 'same time', ORANGE, 15), s.t(72, 160, 'same time', BLUE, 15), s.t(300, 312, 'equal times, equal areas', INK, 16), sv(s, 'grv-kepler')
    s = Pic(600, 330, 'Fast when near, slow when far')
    ellipse(s)
    fast = sqrt((1 + e) / (1 - e))
    s.ball(300 + A, 160, 9, fill='#93c5fd'), s.ball(300 - A, 160, 9, fill='#93c5fd'), s.arr(300 + A, 160, 90, 50 * fast, None, RED, w=3.4), s.arr(300 - A, 160, 270, 50 / fast, None, RED, w=3.4), s.t(516, 100, 'fast', RED, 17), s.t(94, 190, 'slow', RED, 17), sv(s, 'grv-fast')
    s = Pic(490, 360, 'A cannon on a mountain')
    cx, cy, R = 220, 200, 110
    globe(s, cx, cy, R, 'Earth'), s.poly([(cx - 16, cy - R + 3), (cx, cy - R - 30), (cx + 16, cy - R + 3)], '#a8a29e'), s.rect(cx, cy - R - 40, 24, 9, INK)
    for v, c in ((.55, ORANGE), (.8, ORANGE), (1, GREEN)):     # shots from r0 = R + 34, in units where the round speed is 1
        x, y, vx, vy, pts = 0., 1., v, 0., []
        for _ in range(6400):
            q = math.hypot(x, y) ** 3
            vx, vy = vx - x / q * .001, vy - y / q * .001
            x, y = x + vx * .001, y + vy * .001
            if math.hypot(x, y) < R / (R + 34):
                break
            pts.append((cx + (R + 34) * x, cy - (R + 34) * y))
        s.path('M ' + ' L '.join(f'{a:.1f} {b:.1f}' for a, b in pts[::20]), c, 2.6)
    s.t(384, 110, 'too slow', ORANGE, 15, 'start'), s.t(384, 210, 'fast enough:', GREEN, 15, 'start'), s.t(384, 230, 'an orbit', GREEN, 15, 'start'), sv(s, 'grv-cannon')
    s = Pic(400, 260, 'A very low orbit')
    globe(s, 170, 130, 100), s.add(f'<circle cx="170" cy="130" r="{100 * 6.77 / 6.37:.1f}" fill="none" stroke="{RED}" stroke-width="2.4"/>'), s.circle(*at(170, 130, 40, 106.3), 6, RED), s.t(268, 58, 'station', RED, 15, 'start'), s.t(290, 130, '400 km up', BLUE, 15, 'start'), sv(s, 'grv-ex3')
    s = Pic(560, 280, 'One line for all the planets')
    p = Plot(s, (60, 26, 400, 210), (0, 150), (0, 150), (50, 100, 150), (50, 100, 150), 'a³', 'T² (year²)')
    pl = (('Earth', 1, 1), ('Mars', 1.524, 1.881), ('Jupiter', 5.203, 11.86))
    assert all(abs(a ** 3 / T ** 2 - 1) < .01 for _, a, T in (*pl, ('', .387, .241), ('', .723, .615), ('', 9.54, 29.46)))
    p.curve(lambda x: x, 0, 150), p.dot(1, 1, 'Mercury, Venus, Earth, Mars', ORANGE, 26, -6), p.dot(5.203 ** 3, 11.86 ** 2, 'Jupiter', ORANGE, -10, -8, 'end'), sv(s, 'grv-third')
    s = Pic(480, 300, 'The years of Earth and Mars')
    s.circle(190, 150, 14, '#facc15', INK)
    for r, c, n, t in ((85, BLUE, 'Earth', '1 year'), (85 * 1.52, RED, 'Mars', '1.87 years')):
        s.add(f'<circle cx="190" cy="150" r="{r:.1f}" fill="none" stroke="{c}" stroke-width="2"/>'), s.circle(*at(190, 150, 30, r), 8, c, INK)
    s.t(340, 92, 'Mars: 1.87 years', RED, 15, 'start'), s.t(340, 210, 'Earth: 1 year', BLUE, 15, 'start'), s.line(336, 206, 272, 172, BLUE, 1.4), sv(s, 'grv-ex4')
    s = Pic(440, 150, 'A geostationary satellite, to scale')
    k = 70
    globe(s, 90, 74, k * .6, 'Earth'), s.circle(90 + k * .6 * 42.15 / 6.37, 74, 6, RED), s.t(90 + k * .6 * 42.15 / 6.37, 58, 'satellite', RED, 15), s.dim(132, 74, 90 + k * .6 * 42.15 / 6.37 - 8, 74, '35 800 km', -13, BLUE), sv(s, 'grv-ex5')
    s = Pic(520, 270, 'An energy well')
    p = Plot(s, (60, 40, 380, 190), (0, 8), (-1.1, .12), ((1, 'R'), (2, '2R'), (4, '4R'), (6, '6R')), (), 'r', None)
    p.curve(lambda x: -1 / x, 1, 8), p.dot(1, -1, 'on the ground: −GMm/R', ORANGE, 12, 5), p.text(5.6, -.36, 'climbing towards zero', BLUE, 14), s.t(250, 26, 'potential energy U', INK, 15), sv(s, 'grv-well')
    s = Pic(560, 240, 'Two escapes')
    for x, r, n, v, h, c in ((150, 86, 'Earth', '11.2 km/s', 112, '#93c5fd'), (420, 86 * 1.74 / 6.37, 'Moon', '2.37 km/s', 24, '#e5e7eb')):
        s.circle(x, 226 - r * .6, r, c, INK), s.t(x + (0 if r > 40 else 52), 226 - r * .6 + 5, n)
        s.arr(x, 226 - r * 1.6 - 2, 90, 66 if r > 40 else 14, None, RED, w=4), s.t(x + 14, 226 - r * 1.6 - 30 if r > 40 else 172, v, RED, 16, 'start')
    sv(s, 'grv-ex6')


if __name__ == '__main__':
    for f in (check_units, check_inertia, check_spin, check_top, check_orbits, draw_units, draw_dims, draw_inertia, draw_spin, draw_top, draw_grav):
        f()
    want = {}
    for d, g in ((PHYS, 'physics/0[12]-*.md'), *((RBD, f'rigid-body-dynamics/{n}-*.md') for n in ('08', 10, 15, 23))):
        for q in glob.glob(g):
            want.update({f'{d}/{n}': q for n in re.findall(r'images/([\w-]+\.svg)', open(q).read())})
    miss = [p for p in want if not os.path.exists(p)]
    assert not miss, miss
    print(f'physics 101: every number holds, {SEEN} answers found, {len(want)} pictures in the lessons')
