"""Check the numbers in chemistry lessons 08 to 14, then draw their pictures.

    python3 scripts/diagrams/chemistry_102.py

Run from the vault root. Rates and half-lives are checked by stepping through time, equilibria and pH by solving the balance with a
search, not with the short-cut formulas. Output: chemistry/images/c08-*.svg to c14-*.svg.
"""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from chem_kit import (BLUE, COL, GREEN, GREY, INK, ORANGE, PURPLE, RED, WATER, Plot, S, arrow, at, ball, bars, beaker, chain, columns,  # noqa: E402,F401
                      ell, flame, flask, gas, levels, mol, near, out, profile, said, seen, struct, u, words)
from chemistry_101 import CH4M, CO2M, M, O2M, WATERM, balance, count  # noqa: E402,F401

R = 8.31
exp, ln, lg, sqrt = math.exp, math.log, math.log10, math.sqrt


def solve(f, lo, hi):
    """The place between lo and hi where f crosses zero."""
    s = f(lo) > 0
    for _ in range(200):
        m = (lo + hi) / 2
        lo, hi = (m, hi) if (f(m) > 0) == s else (lo, m)
    return lo


def step(k, t, a=1., order=1, n=20000):
    """What is left after time t, in small steps."""
    d = t / n
    for _ in range(n):
        b = a - k * a ** order * d / 2
        a -= k * b ** order * d
    return a


def check810():
    n = 1500 * 12 / R / 300
    near(n, 7.22, .005), near(7.22 * 32, 231, .1), near(R * 273 / 101.3, 22.4, .02), near(25 / M('CaCO3') * 22.4, 5.6), near(1.96 * 22.4, 43.9, .01), near(sqrt(36.5 / 17), 1.47, .005), near(147 / 2.47, 59.5, .05)
    ig, vdw = R * 300 / .5, R * 300 / (.5 - .0427) - 364 / .25
    near(ig, 4990, 5), near(vdw, 4000, 5), near(ig / vdw, 1.25, .005), near(.8 / .0125, 64)
    assert balance(['CaCO3', 'HCl'], ['CaCl2', 'H2O', 'CO2']) == (1, 2, 1, 1, 1)
    said('chemistry/08-', '7.22 mol', '231 g', '5.6 dm^3', '43.9 g/mol', '100 kPa', '300 kPa', '1.47', '59.5', '4990 kPa', '4000 kPa', '11.2 dm^3', '4.0', '60 kPa', '64 g/mol')
    near(-890 * 40 / 16, -2225), near(2225 / (4.18 * 80), 6.65, .05), near(100 * 4.18 * 6.8, 2842, .5), near(-2.842 / .05, -56.8, .05)
    assert -394 + 283 == -111 and 3 * -394 + 4 * -286 + 104 == -2222 and 436 + 242 - 862 == -184 and 2 * -394 - 3 * 286 + 278 == -1368 and 945 + 3 * 436 - 6 * 391 == -93
    assert balance(['C2H5OH', 'O2'], ['CO2', 'H2O']) == (1, 3, 2, 3)
    said('chemistry/09-', '-2225 kJ', '-56.8 kJ/mol', '-111 kJ/mol', '-2222 kJ/mol', '-184 kJ/mol', '-572 kJ', '-1368 kJ/mol', '-93 kJ', '25.1 kJ')
    near(.002 / .001, 2), near(step(.231, 3), .5, .0002), near(step(.231, 6), .25, .0002), near(step(.0231, 30), .5, .0002)
    k = lambda E, T: exp(-E / R / T)  # noqa: E731
    near(solve(lambda E: k(E, 308) / k(E, 298) - 2, 1e3, 2e5), 5.29e4, 40), near(k(75000, 303) / k(75000, 277), 16.4, .05)
    said('chemistry/10-', '0.80 cm^3/s', '0.20 cm^3/s', '2.0', '3.0 h', '0.25', '5.29 \\times 10^4 J/mol', '16.4', '0.0050 mol/dm^3 s', '0.018 mol/dm^3 s', '12.5', '0.0231 1/s')


# ------------------------------------------------------------------ 08
def eight():
    s = S(620, 190, 'Three states')
    for x, t in ((20, 'solid'), (220, 'liquid'), (420, 'gas')):
        s.rect(x, 20, 160, 130, '#f8fafc', INK, 2), s.t(x + 80, 176, t)
    for i in range(6):
        for j in range(4):
            s.circle(36 + 25.5 * i, 137 - 25.5 * j, 12, '#93c5fd', INK)
    r = random.Random(3)
    done = []
    while len(done) < 21:
        q = (r.uniform(232, 368), r.uniform(62, 138))
        if all(math.dist(q, z) > 19.5 for z in done):
            done.append(q)
        elif r.random() < .0003:
            done = done[:-8]
    for q in done:
        s.circle(*q, 10, '#93c5fd', INK)
    for q, a in (((446, 50), 40), ((540, 44), 200), ((480, 120), 330), ((552, 116), 110)):
        s.circle(*q, 12, '#93c5fd', INK), s.arr(*at(*q, a, 14), a, 24, None, RED, w=2)
    out(s, 'c08-states')
    s = S(620, 270, 'Heating ice')
    p = Plot(s, (60, 20, 480, 200), (0, 10), (-30, 130), (), (0, 100), 'heat put in')
    q = [p.P(*v) for v in ((0, -20), (.6, 0), (2.4, 0), (4.2, 100), (8.6, 100), (9.4, 122))]
    s.path('M ' + ' L '.join(f'{a:.1f} {b:.1f}' for a, b in q), RED, 3.4), s.t(p.P(1.6, 0)[0], p.P(0, 0)[1] - 10, 'melting', BLUE), s.t(p.P(6.4, 0)[0], p.P(0, 100)[1] - 10, 'boiling', BLUE), s.t(p.P(3.9, 0)[0], p.P(0, 40)[1], 'water', GREY, 14, 'start'), s.t(20, 14, '°C', GREY, 13, 'start'), out(s, 'c08-curve')
    s = S(520, 210, 'A gas in a cylinder')
    s.line(120, 30, 120, 180, INK, 3), s.line(260, 30, 260, 180, INK, 3), s.line(118, 180, 262, 180, INK, 3), s.rect(122, 66, 136, 16, '#94a3b8', INK, 1.6), s.line(190, 66, 190, 24, INK, 6), gas(s, 124, 86, 132, 90, [('O', 7)], 2, 8, False), s.arr(320, 40, 200, 56, None, RED), s.t(328, 40, 'p: the push', RED, 14, 'start'), s.t(290, 130, 'V: the room', BLUE, 14, 'start'), s.t(100, 130, 'n: how many', INK, 14, 'end'), flame(s, 190, 224, .8), s.t(216, 214, 'T: how hot', ORANGE, 14, 'start'), out(s, 'c08-ideal')
    s = S(460, 210, 'An oxygen cylinder')
    s.path('M 90 180 L 90 70 Q 90 44 116 40 L 144 40 Q 170 44 170 70 L 170 180 Z', INK, 2.4, '#bbf7d0'), s.rect(120, 22, 20, 18, '#94a3b8', INK, 1.6), s.t(130, 120, u('O2'), INK, 22)
    for i, (t, c) in enumerate((('12.0 dm³, 1500 kPa, 300 K', INK), ('n = 7.22 mol', BLUE), ('m = 231 g', RED))):
        s.t(200, 80 + 34 * i, t, c, 16, 'start')
    out(s, 'c08-ex1')
    s = S(620, 190, 'The molar volume')
    for i, (f, m, c) in enumerate((('H2', 2, '#e2e8f0'), ('O2', 32, '#fecaca'), ('CO2', 44, '#cbd5e1'))):
        x = 100 + 200 * i
        s.circle(x, 76, 56, c, INK), s.poly([(x - 6, 138), (x + 6, 138), (x, 131)], c), s.t(x, 72, u(f), INK, 22), s.t(x, 96, '22.4 dm³', INK, 13), s.t(x, 170, f'{m} g', RED, 17)
    out(s, 'c08-molar')
    s = S(560, 200, 'Collecting a gas')
    flask(s, 110, 170, 110, 130, .5, '#bae6fd', '25 g of limestone')
    for i in range(5):
        s.rect(80 + 13 * i, 160 - (i % 2) * 7, 11, 9, '#a8a29e', INK, 1), s.circle(90 + 10 * i, 140 - 9 * (i % 3), 3, '#ffffff', INK)
    s.path('M 110 40 L 110 28 L 260 28 L 260 60 L 290 60', INK, 3), s.rect(290, 44, 170, 32, '#f1f5f9', INK, 2), s.rect(420, 46, 8, 28, INK), s.line(428, 60, 500, 60, INK, 4), s.line(500, 46, 500, 74, INK, 5), s.t(354, 66, u('CO2'), INK, 17), s.t(374, 104, '5.6 dm³', RED, 17), out(s, 'c08-ex2')
    s = S(620, 210, 'Which balloons rise?')
    for i, (f, m) in enumerate((('H2', 2), ('He', 4), ('CO2', 44))):
        x, y, up = 90 + 150 * i, 100, m < 29
        s.circle(x, y, 36, '#bbf7d0' if up else '#fecaca', INK), s.t(x, y + 6, u(f), INK, 19), s.arr(x, y + (-42 if up else 42), 90 if up else 270, 40, None, GREEN if up else RED)
    s.t(480, 90, 'air: 29 g/mol', INK, 15, 'start'), s.t(480, 114, 'lighter: rises', GREEN, 14, 'start'), s.t(480, 136, 'heavier: sinks', RED, 14, 'start'), out(s, 'c08-density')
    s = S(560, 110, 'Which gas')
    X = lambda m: 60 + (m - 28) * 11  # noqa: E731
    s.line(X(28), 60, X(66), 60, INK, 2.4)
    for m, f in ((32, 'O2'), (44, 'CO2'), (64, 'SO2')):
        s.circle(X(m), 60, 5, BLUE), s.t(X(m), 86, f'{u(f)}: {m}')
    s.poly([(X(43.9), 52), (X(43.9) - 8, 36), (X(43.9) + 8, 36)], RED, RED), s.t(X(43.9), 28, '43.9', RED, 16), out(s, 'c08-ex3')
    s = S(620, 170, 'Partial pressures')
    for x, it, t in ((20, [('O', 4)], '100 kPa'), (220, [('N', 8)], '200 kPa'), (440, [('O', 4), ('N', 8)], '300 kPa')):
        gas(s, x, 20, 140, 100, it, 5, 7), s.t(x + 70, 146, t)
    s.t(190, 76, '+', INK, 24), s.t(400, 76, '=', INK, 24), out(s, 'c08-dalton')
    s = S(560, 100, 'Splitting 400 kPa')
    s.rect(40, 24, 110, 44, COL['O'], INK, 1.6), s.rect(150, 24, 330, 44, COL['N'], INK, 1.6), s.t(95, 51, '100', '#ffffff', 16), s.t(315, 51, '300 kPa', '#ffffff', 16), s.t(95, 90, 'oxygen: ¼'), s.t(315, 90, 'nitrogen: ¾'), out(s, 'c08-ex4')
    s = S(520, 170, 'Escaping through a hole')
    s.rect(30, 20, 200, 130, '#f8fafc', INK, 2), s.line(230, 74, 230, 96, '#ffffff', 5)
    r = random.Random(12)
    for i in range(9):
        s.circle(46 + 40 * (i % 5) + r.uniform(-5, 5), 44 + 62 * (i // 5) + r.uniform(-12, 12), 6 if i % 2 else 13, '#fde68a' if i % 2 else '#93c5fd', INK)
    for x, y, k in ((270, 60, 1), (330, 84, 1), (390, 66, 1), (290, 108, 0)):
        s.circle(x, y, 6 if k else 13, '#fde68a' if k else '#93c5fd', INK), s.arr(x + 14, y, 0, 36 if k else 16, None, RED, w=2)
    s.t(350, 146, 'light ones get out faster'), out(s, 'c08-graham')
    s = S(640, 150, 'The race in a tube')
    s.rect(60, 50, 500, 36, '#f8fafc', INK, 2), s.rect(60 + 297.5 - 9, 52, 18, 32, '#cbd5e1', INK, 1.2), s.rect(44, 48, 18, 40, '#93c5fd', INK, 1.6), s.rect(558, 48, 18, 40, '#fca5a5', INK, 1.6), s.t(56, 36, u('NH3'), BLUE, 16), s.t(566, 36, 'HCl', RED, 16), s.t(357, 36, 'white ring'), s.dim(60, 106, 357, 106, '59.5 cm', 16, BLUE), s.dim(357, 106, 560, 106, '40.5 cm', 16, RED), out(s, 'c08-ex5')
    s = S(560, 180, 'Ideal and real')
    gas(s, 30, 20, 180, 120, [('O', 5)], 3, 10), s.t(120, 166, 'hot, few: nearly ideal', GREEN), s.rect(330, 20, 180, 120, '#f8fafc', INK, 2)
    for x, y in ((362, 60), (384, 66), (374, 84), (440, 50), (462, 56), (450, 72), (420, 112), (440, 118), (490, 100), (396, 48), (350, 118)):
        s.circle(x, y, 11, COL['O'], INK)
    s.t(420, 166, 'cold, crowded: they stick', RED), out(s, 'c08-real')
    bars('c08-ex6', 'Two pressures', [('ideal gas', 4990, GREY), ('van der Waals', 4000, RED)], W=600, left=140, unit=' kPa', fmt='{:,.0f}')


# ------------------------------------------------------------------ 09
def updown(n, items, steps, H=250, w=150, k=1.0, lab=None, W=620):
    """Energy levels with arrows between them. items: (x, y, text), steps: (i, j, text, colour)."""
    s = S(W, H, 'Energy levels')
    s.arr(40, H - 24, 90, H - 60, None, INK, w=2), s.t(40, 22, 'H', INK, 16)
    for x, y, t in items:
        s.line(x, y, x + w, y, INK, 3), s.t(x + w / 2, y - 9, u(t), INK, 14)
    for i, j, t, c, dx in steps:
        a, b = items[i], items[j]
        x = dx
        up = b[1] < a[1]
        s.arr(x, a[1] + (-2 if up else 2), 90 if up else 270, abs(a[1] - b[1]) - 4, None, c), s.t(x + 10, (a[1] + b[1]) / 2 + 5, t, c, 15, 'start')
    out(s, n)


def nine():
    s = S(560, 190, 'Heat out and heat in')
    for x, c, d, t in ((130, '#fecaca', 1, 'exothermic: heat out'), (400, '#bfdbfe', -1, 'endothermic: heat in')):
        beaker(s, x - 45, 140, 90, 90, .65, c, t)
        for a in (25, 155, 90):
            p = at(x, 100, a, 58 if a != 90 else 62)
            if d > 0:
                s.arr(*p, a, 36, None, RED)
            else:
                s.arr(*at(*p, a, 36), a + 180, 34, None, BLUE)
    out(s, 'c09-exo')
    s = S(640, 220, 'Two energy pictures')
    for x, a, b, t, c in ((40, 60, 160, 'ΔH < 0', RED), (360, 160, 60, 'ΔH > 0', BLUE)):
        arrow(s, x, 190, x, 20, INK, 2), s.t(x + 8, 18, 'H', INK, 15, 'start'), s.line(x + 14, a, x + 114, a, INK, 3), s.line(x + 134, b, x + 234, b, INK, 3), s.t(x + 64, a - 9, 'reactants'), s.t(x + 184, b - 9, 'products') if b > a else s.t(x + 184, b - 9, 'products'), s.arr(x + 124, a, 270 if b > a else 90, 97, None, c), s.t(x + 134, 116, t, c, 16, 'start')
    out(s, 'c09-levels')
    s = S(460, 150, 'Twice the gas')
    for x, n, t in ((90, 1, '1 mol: 890 kJ'), (310, 2, '2 mol: 1780 kJ')):
        for i in range(n):
            flame(s, x + 40 * i - 20 * (n - 1), 110, 1.9)
        s.t(x, 138, t)
    out(s, 'c09-equation'), chain('c09-ex1', 'Methane burns', [('40 g', 'of methane'), ('2.5 mol', 'divide by 16'), ('−2225 kJ', 'times −890')], W=600)
    columns('c09-names', 'Four enthalpies', [('formation', BLUE, [u('H2 + 1/2O2 -> H2O').replace('1/2', '½')]), ('combustion', RED, [u('C + O2 -> CO2')]), ('neutralisation', GREEN, [u('H^+ + OH^- -> H2O')]), ('solution', PURPLE, [u('NaCl(s) -> NaCl(aq)')])], W=760)

    def cup(s, x, y, t=None, lev=.6):
        s.poly([(x - 50, y - 90), (x + 50, y - 90), (x + 40, y), (x - 40, y)], '#f1f5f9', INK), s.poly([(x - 44, y - 56), (x + 44, y - 56), (x + 38, y - 3), (x - 38, y - 3)], WATER, WATER), s.rect(x - 56, y - 98, 112, 9, '#94a3b8', INK, 1.4), s.rect(x - 16, y - 150, 8, 126, '#ffffff', INK, 1.4), s.rect(x - 14, y - 40 - lev * 90, 4, lev * 90 + 14, RED), s.line(x + 18, y - 126, x + 18, y - 20, INK, 3), s.line(x + 8, y - 20, x + 28, y - 20, INK, 3)
        if t:
            s.t(x, y + 22, t)
    s = S(460, 210, 'A cup calorimeter')
    cup(s, 130, 170), s.t(124, 14, 'thermometer', RED, 14), s.t(210, 60, 'stirrer', INK, 14, 'start'), s.t(210, 90, 'lid', GREY, 14, 'start'), s.t(210, 140, 'the water catches the heat', BLUE, 14, 'start'), out(s, 'c09-cup')
    s = S(460, 200, 'Acid and base in a cup')
    cup(s, 100, 160, 'before', .3), cup(s, 330, 160, 'after: +6.8 °C', .85), s.arr(180, 100, 0, 60, None, INK), out(s, 'c09-ex2')
    s = S(560, 220, 'Two routes')
    s.t(80, 50, 'C', INK, 26), s.t(420, 180, u('CO2'), INK, 26), s.t(420, 50, 'CO', INK, 26), s.arr(110, 42, 0, 270, None, BLUE), s.arr(420, 62, 270, 86, None, BLUE), s.path('M 90 62 Q 150 176 372 174', RED, 2.8), arrow(s, 362, 174, 380, 174, RED, 2.8), s.t(250, 30, 'step 1', BLUE), s.t(434, 110, 'step 2', BLUE, 14, 'start'), s.t(140, 160, 'straight', RED, 14, 'end'), out(s, 'c09-hess')
    updown('c09-ex3', [(80, 40, 'C + O2'), (260, 96, 'CO + ½O2'), (260, 240, 'CO2')], [(0, 2, '−394', RED, 150), (0, 1, '−111', GREEN, 245), (1, 2, '−283', BLUE, 380)], 270, W=520)
    updown('c09-formation', [(60, 90, 'reactants'), (200, 40, 'elements'), (340, 190, 'products')], [(0, 1, 'reactants: −ΔH_f', BLUE, 200), (1, 2, 'products: +ΔH_f', RED, 350)], 220, W=600)
    s = S(640, 150, 'Burning propane')
    for i, (t, v, c) in enumerate((('products', 2326, RED), ('reactants', 104, BLUE), ('difference', 2222, GREEN))):
        s.t(110, 38 + 40 * i, t, INK, 14, 'end'), s.rect(120, 20 + 40 * i, v / 6, 28, c), s.t(130 + v / 6, 40 + 40 * i, f'−{v} kJ', c, 15, 'start')
    out(s, 'c09-ex4')
    updown('c09-bonds', [(60, 150, 'reactants'), (200, 40, 'free atoms'), (340, 200, 'products')], [(0, 1, 'break: costs', BLUE, 200), (1, 2, 'make: gives', RED, 350)], 230, W=560)
    updown('c09-ex5', [(60, 140, 'H2 + Cl2'), (200, 40, '2H + 2Cl'), (340, 180, '2HCl')], [(0, 1, '+678', BLUE, 200), (1, 2, '−862', RED, 350)], 220, W=540)


# ------------------------------------------------------------------ 10
def ten():
    s = S(520, 170, 'Slow and fast')
    s.poly([(60, 60), (170, 60), (190, 66), (170, 72), (60, 72)], '#b45309', INK), s.rect(50, 50, 10, 32, '#92400e', INK, 1.6)
    for i in range(6):
        s.circle(74 + 17 * i, 62 + (i % 3) * 4, 3.4, '#fb923c')
    s.t(120, 130, 'rust: years'), flame(s, 380, 104, 2.2), s.t(380, 130, 'petrol: a blink'), out(s, 'c10-what')
    g = lambda t: 64 * (1 - 4 ** (-t / 60))  # noqa: E731  48 at 60 s, 60 at 120 s
    near(g(60), 48), near(g(120), 60)
    for n in ('c10-graph', 'c10-ex1'):
        s = S(560, 270, 'Volume against time')
        p = Plot(s, (60, 20, 430, 200), (0, 250), (0, 72), (60, 120, 180, 240) if n == 'c10-ex1' else (), (12, 24, 36, 48, 60) if n == 'c10-ex1' else (), 'time in s')
        p.curve(g, color=BLUE, width=3)
        if n == 'c10-graph':
            s.line(*p.P(0, 0), *p.P(46, 46 * 64 * ln(4) / 60), RED, 2.4), s.t(p.P(52, 0)[0], p.P(0, 60)[1], 'steep: fast', RED, 14, 'start'), s.t(p.P(190, 0)[0], p.P(0, 69)[1] + 6, 'flat: finished', GREY)
        else:
            s.line(*p.P(0, 0), *p.P(60, 48), RED, 2.4), s.line(*p.P(60, 48), *p.P(120, 60), GREEN, 2.4), s.circle(*p.P(60, 48), 4, RED), s.circle(*p.P(120, 60), 4, GREEN), s.t(p.P(38, 0)[0], p.P(0, 22)[1], '48 in 60 s', RED, 14, 'start'), s.t(p.P(104, 0)[0], p.P(0, 46)[1], '12 in 60 s', GREEN, 14, 'start')
        s.t(56, 14, 'cm³ of gas', GREY, 13, 'start'), out(s, n)
    s = S(560, 280, 'The hill')
    Y = profile(s, (50, 30, 440, 200), .45, .12, .85)
    s.line(210, Y(.45), 330, Y(.45), GREY, 1.6, '5 4'), s.arr(270, Y(.45), 90, Y(.45) - Y(.78), None, BLUE), s.t(262, Y(.56), 'E_a', BLUE, 17, 'end'), s.arr(478, Y(.45), 270, Y(.12) - Y(.45) - 2, None, GREEN), s.line(330, Y(.45), 486, Y(.45), GREY, 1.6, '5 4'), s.t(488, Y(.27), 'ΔH', GREEN, 16, 'start'), out(s, 'c10-hill')
    s = S(700, 170, 'More hits')
    gas(s, 20, 20, 130, 100, [('O', 3), ('H', 3)], 4, 10), gas(s, 180, 20, 130, 100, [('O', 6), ('H', 6)], 6, 9), s.rect(390, 40, 64, 64, '#a8a29e', INK, 2)
    for i in range(4):
        for j in range(4):
            s.rect(520 + 24 * i, 26 + 24 * j, 16, 16, '#a8a29e', INK, 1.6)
    s.t(85, 146, 'few'), s.t(245, 146, 'crowded'), s.t(422, 146, 'a lump'), s.t(564, 146, 'a powder'), out(s, 'c10-factors')
    s = S(560, 280, 'With a catalyst')
    profile(s, (50, 30, 440, 200), .45, .12, .85, lower=.62), s.t(326, 56, 'without', RED, 14, 'start'), s.t(250, 204, 'with a catalyst', GREEN), out(s, 'c10-catalyst')
    s = S(520, 270, 'Orders')
    p = Plot(s, (60, 20, 380, 200), (0, 2.3), (0, 4.4), (1, 2), (1, 2, 4), 'concentration')
    p.curve(lambda x: 1, color=GREY, width=3), p.curve(lambda x: x, color=BLUE, width=3), p.curve(lambda x: x * x, 0, 2.09, color=RED, width=3), s.t(p.P(1.62, 0)[0], p.P(0, 3.4)[1], 'order 2', RED, 14, 'end'), s.t(p.P(2.05, 0)[0], p.P(0, 1.55)[1], 'order 1', BLUE, 14, 'start'), s.t(p.P(1.8, 0)[0], p.P(0, .62)[1], 'order 0', GREY, 14, 'start'), s.t(56, 14, 'rate', GREY, 13, 'start'), out(s, 'c10-orders')
    bars('c10-ex2', 'Three runs', [('run 1', 2, GREY, '1 ×'), ('run 2: double A', 8, RED, '4 ×: order 2'), ('run 3: double B', 4, BLUE, '2 ×: order 1')], W=600, left=150)
    for n, th, xl, yt in (('c10-half', 1, 'time in half-lives', (.125, .25, .5, 1)), ('c10-ex3', 3, 'hours', (.25, .5, 1))):
        s = S(560, 270, 'Half-lives')
        p = Plot(s, (60, 20, 420, 200), (0, 4.3 * th), (0, 1.1), tuple(th * i for i in (1, 2, 3, 4)), yt, xl)
        p.curve(lambda t: .5 ** (t / th), color=BLUE, width=3)
        for i in (1, 2, 3) if n == 'c10-half' else (1, 2):
            a = p.P(i * th, .5 ** i)
            s.line(p.P(0, 0)[0], a[1], *a, RED, 1.6, '5 4'), s.line(*a, a[0], p.P(0, 0)[1], RED, 1.6, '5 4'), s.circle(*a, 4.5, RED)
        s.t(56, 14, 'share left', GREY, 13, 'start'), out(s, n)
    s = S(600, 270, 'Who can cross the hill')
    p = Plot(s, (50, 20, 470, 200), (0, 8), (0, .5), (), (), 'energy of a molecule')
    f = lambda T: lambda e: 2 / sqrt(pi) * sqrt(e) * T ** -1.5 * exp(-e / T)  # noqa: E731
    pi = math.pi
    for T, c in ((1, BLUE), (1.6, RED)):
        q = [p.P(e / 40, f(T)(e / 40)) for e in range(180, 321)]
        s.poly(q + [p.P(8, 0), p.P(4.5, 0)], c, 'none', 0, .35), p.curve(f(T), color=c, width=3)
    s.line(*p.P(4.5, 0), *p.P(4.5, .4), INK, 2, '6 4'), s.t(p.P(4.6, 0)[0], p.P(0, .37)[1], 'E_a', INK, 17, 'start'), s.t(p.P(1.1, 0)[0], p.P(0, .46)[1], 'cold', BLUE, 14, 'start'), s.t(p.P(2.4, 0)[0], p.P(0, .27)[1], 'hot', RED, 14, 'start'), s.t(p.P(5.6, 0)[0], p.P(0, .12)[1], 'enough energy', INK, 14, 'start'), out(s, 'c10-arrhenius')
    bars('c10-ex4', 'Ten degrees more', [('298 K', 1, BLUE, '1 ×'), ('308 K', 2, RED, '2 ×')], W=460, left=80), bars('c10-ex5', 'Milk', [('fridge, 4 °C', 1, BLUE, '1 ×'), ('table, 30 °C', 16.4, RED, '16.4 ×')], W=600, left=130)
    s = S(620, 150, 'The slow step')
    s.poly([(40, 30), (220, 30), (250, 58), (340, 58), (370, 30), (560, 30), (560, 110), (370, 110), (340, 82), (250, 82), (220, 110), (40, 110)], '#bae6fd', INK), s.arr(80, 70, 0, 90, None, BLUE), s.arr(266, 70, 0, 60, None, RED), s.arr(410, 70, 0, 90, None, BLUE), s.t(130, 136, 'fast'), s.t(295, 136, 'slow: it decides', RED), s.t(466, 136, 'fast'), out(s, 'c10-steps')


# ------------------------------------------------------------------ 11 to 14: checks
def ph(c, Ka=None, b=0.):
    """The pH from the balance of charges, solved exactly: an acid of concentration c (strong when Ka is None) with b of its salt."""
    f = lambda h: h + b - 1e-14 / h - (c if Ka is None else (c + b) * Ka / (Ka + h))  # noqa: E731
    return -lg(solve(f, 1e-14, 1))


def check1114():
    near(.08 ** 2 / (.2 * .4 ** 3), .5)
    x = solve(lambda x: (2 * x) ** 2 - 49 * (1 - x) ** 2, 0, 1)
    near(2 * x, 1.56, .005), near(60 ** 2 / 40, 90), near(.81 / .01, 81), near(solve(lambda x: x - 3 * (1 - x), 0, 1), .75)
    said('chemistry/11-', '0.50', '1.56 mol/dm^3', '90 kPa', '81', '4.0', '0.75 mol/dm^3')
    near(ph(.02), 1.70, .005), near(14 - ph(.005), 11.70, .005), near(10 ** -2.5, 3.2e-3, 5e-5), near(ph(.1, 1.8e-5), 2.87, .006), near(10 ** -ph(.1, 1.8e-5) / .1, .013, .0005)
    near(2 * .05 * 20 / 25, .08), near(ph(.1, 1.8e-5, .2), 5.04, .01), near(sqrt(1.8e-10), 1.3e-5, 5e-7), near(ph(.01), 2, .001), near(ph(.1, 1e-5), 3, .005), near(10 ** (7 - 2.5), 30000, 2000)
    said('chemistry/12-', '1.70', '11.70', '3.2 \\times 10^{-3} mol/dm^3', '2.87', '1.3\\%', '0.080 mol/dm^3', '5.04', '1.3 \\times 10^{-5} mol/dm^3', '2.0', '0.12 mol/dm^3', '3.0', '9.26')
    F = 96500
    near(1.1 - .0592 / 2 * 2, 1.04, .001), near(2 * 1800 * 63.5 / 2 / F, 1.18, .005), near(.05 / 2 * 63.5, 1.59, .003), near(10 * 5760 * 27 / 3 / F, 5.37, .005), near(1.23 - .5 * .0592, 1.2, .001)
    said('chemistry/13-', '+7', '+6', '1.10 V', '3.17 V', '1.04 V', '1.18 g', '1.59 g', '+5', '0.78 V', '5.37 g')
    near(solve(lambda t: .5 ** (t / 5730) - .72, 0, 1e4), 2720, 5)
    dm = 2 * 1.00728 + 2 * 1.00866 - 4.00151
    near(dm, .03037), near(dm * 931 / 4, 7.07, .005)
    assert (232 - 208) / 4 == 6 and 82 - (90 - 12) == 4 and (238 - 206) / 4 == 8 and 82 - (92 - 16) == 6 and 235 + 1 == 141 + 92 + 3 and 92 == 56 + 36
    said('chemistry/14-', '222', '86', '131', '54', '6', '4', '5.0 mg', '2720', '7.07 MeV', '12.5', '11460', '8')


# ------------------------------------------------------------------ 11
BR = '#b45309'


def eleven():
    kf, kb = 1., .5
    for n in ('c11-rates', 'c11-conc'):
        s = S(540, 260, 'Towards equilibrium')
        p = Plot(s, (60, 20, 400, 190), (0, 4), (0, 1.1), (), (), 'time')
        A = lambda t: 1 / 3 + 2 / 3 * exp(-1.5 * t)  # noqa: E731
        if n == 'c11-rates':
            p.curve(lambda t: kf * A(t), color=RED, width=3), p.curve(lambda t: kb * (1 - A(t)), color=BLUE, width=3), s.t(p.P(.5, 0)[0], p.P(0, .8)[1], 'forward', RED, 14, 'start'), s.t(p.P(.5, 0)[0], p.P(0, .1)[1], 'backward', BLUE, 14, 'start'), s.t(p.P(3, 0)[0], p.P(0, .42)[1], 'equal: equilibrium', INK)
        else:
            p.curve(A, color=RED, width=3), p.curve(lambda t: 1 - A(t), color=GREEN, width=3), s.t(p.P(3, 0)[0], p.P(0, .73)[1], 'products', GREEN), s.t(p.P(3, 0)[0], p.P(0, .24)[1], 'reactants', RED), s.line(*p.P(2.3, 0), *p.P(2.3, 1), GREY, 1.6, '5 4'), s.t(p.P(2.4, 0)[0], p.P(0, 1)[1], 'level from here', GREY, 13, 'start')
        s.t(56, 14, 'rate' if n == 'c11-rates' else 'concentration', GREY, 13, 'start'), out(s, n)
    s = S(620, 170, 'What K tells')
    for x, a, b, t in ((20, 11, 1, 'K much less than 1'), (220, 6, 6, 'K about 1'), (420, 1, 11, 'K much more than 1')):
        gas(s, x, 20, 160, 110, [('Cl', a), ('O', b)], x + 3, 7), s.t(x + 80, 156, t)
    out(s, 'c11-k'), bars('c11-ex1', 'Concentrations', [(u('N2'), .2, BLUE), (u('H2'), .4, GREY), (u('NH3'), .08, GREEN)], W=520, left=70, unit=' mol/dm³')
    columns('c11-ice', 'Start, change, end', [('row', GREY, ['start', 'change', 'end']), (u('H2'), BLUE, ['1.00', '− x', '1 − x']), (u('I2'), PURPLE, ['1.00', '− x', '1 − x']), ('HI', GREEN, ['0', '+ 2x', '2x'])], W=520, rh=32)
    s = S(560, 180, 'Before and after')
    for x, v, t in ((60, (1, 1, 0), 'start'), (320, (.222, .222, 1.556), 'end')):
        for i, (a, c) in enumerate(zip(v, (BLUE, PURPLE, GREEN))):
            s.rect(x + 50 * i, 140 - 70 * a, 40, max(70 * a, 1.5), c), s.t(x + 20 + 50 * i, 132 - 70 * a, f'{a:.2f}', c, 13), s.t(x + 20 + 50 * i, 158, u(('H2', 'I2', 'HI')[i]), INK, 13)
        s.t(x + 72, 178, t)
    out(s, 'c11-ex2')
    s = S(560, 150, 'Count the gas molecules')
    mol(s, 50, 60, [('N', -14, 0), ('N', 14, 0)], r=17)
    for i in range(3):
        mol(s, 130, 26 + 34 * i, [('H', -9, 0), ('H', 9, 0)], r=17)
    s.t(200, 68, '⇌', INK, 28)
    for i in range(2):
        mol(s, 280 + 80 * i, 50, [('N', 0, 0), ('H', -22, 10), ('H', 22, 10), ('H', 0, 25)], [(0, 1), (0, 2), (0, 3)], 17)
    s.t(90, 134, '4 molecules', BLUE), s.t(320, 134, '2 molecules', BLUE), s.t(430, 66, 'Δn = 2 − 4 = −2', RED, 16, 'start'), out(s, 'c11-kp')
    s = S(560, 160, 'Brown gas')
    s.rect(30, 20, 220, 120, '#fef3c7', INK, 2)
    r = random.Random(4)
    for i in range(10):
        x, y = 48 + 42 * (i % 5) + r.uniform(-6, 6), 50 + 58 * (i // 5) + r.uniform(-14, 14)
        s.circle(x, y, 8, BR if i % 5 in (0, 2, 3) else '#ffffff', INK), s.circle(x + 11, y, 0, INK)
        if i % 5 in (1, 4):
            s.circle(x + 13, y, 8, '#ffffff', INK)
    s.circle(290, 60, 8, BR, INK), s.t(306, 65, u('NO2') + ': 60 kPa, brown', INK, 14, 'start'), s.circle(284, 100, 8, '#ffffff', INK), s.circle(297, 100, 8, '#ffffff', INK), s.t(314, 105, u('N2O4') + ': 40 kPa, colourless', INK, 14, 'start'), out(s, 'c11-ex3')
    s = S(560, 170, 'Q and K')
    s.path('M 40 30 Q 280 220 520 30', INK, 3), s.circle(100, 58, 14, BLUE, INK), s.arr(120, 76, -34, 60, None, BLUE), s.circle(460, 58, 14, RED, INK), s.arr(440, 76, 214, 60, None, RED), s.circle(280, 111, 12, GREEN, INK), s.t(280, 152, 'Q = K', GREEN, 16), s.t(110, 28, 'Q < K: to the right', BLUE), s.t(450, 28, 'Q > K: to the left', RED), out(s, 'c11-q')
    s = S(560, 100, 'Q is too big')
    s.line(40, 50, 500, 50, INK, 2.6)
    for v, t, c in ((49, 'K = 49', GREEN), (81, 'Q = 81', RED)):
        s.circle(40 + v * 5, 50, 7, c), s.t(40 + v * 5, 80, t, c, 15)
    s.arr(432, 34, 180, 130, None, RED), out(s, 'c11-ex4')
    s = S(520, 190, 'A seesaw')
    s.poly([(260, 110), (236, 160), (284, 160)], '#94a3b8', INK), s.line(100, 142, 420, 78, INK, 6), s.rect(108, 96, 44, 40, BLUE, INK), s.rect(368, 44, 44, 40, GREEN, INK), s.arr(130, 40, 270, 48, None, RED), s.t(130, 30, 'you push', RED), s.path('M 180 178 Q 260 200 340 178', GREEN, 3), arrow(s, 330, 181, 344, 176, GREEN, 3), s.t(430, 178, 'it shifts away', GREEN), out(s, 'c11-chatelier')
    s = S(560, 270, 'Yield of ammonia')
    p = Plot(s, (60, 20, 380, 200), (300, 600), (0, 100), (300, 400, 500, 600), (25, 50, 75), 'temperature in °C')
    Kp = lambda T: exp(92000 / R / T - 198.5 / R)  # noqa: E731  in 1/atm²

    def yld(P, T):
        def f(x):
            n = 4 - 2 * x
            a, b, c = (1 - x) / n * P, (3 - 3 * x) / n * P, 2 * x / n * P
            return c * c - Kp(T) * a * b ** 3
        return 100 * solve(f, 0, 1)
    for P, c, xx in ((400, RED, 470), (200, BLUE, 430), (50, GREY, 385)):
        q = [p.P(t, yld(P, t + 273)) for t in range(300, 601, 10)]
        s.path('M ' + ' L '.join(f'{a:.1f} {b:.1f}' for a, b in q), c, 3), s.t(q[-1][0] + 8, q[-1][1] + (4 if P != 50 else 8), f'{P} atm', c, 14, 'start')
    s.t(56, 14, '% ammonia made', GREY, 13, 'start'), out(s, 'c11-ex5')


# ------------------------------------------------------------------ 12
def scale(s, x, y, w, marks=(), h=26):
    cols = ('#dc2626', '#ef4444', '#f97316', '#fb923c', '#fbbf24', '#fde047', '#bef264', '#4ade80', '#2dd4bf', '#22d3ee', '#38bdf8', '#3b82f6', '#6366f1', '#7c3aed')
    for i, c in enumerate(cols):
        s.rect(x + w * i / 14, y, w / 14 + .5, h, c)
    for i in range(0, 15, 1):
        s.t(x + w * i / 14, y + h + 16, str(i), GREY, 12)
    for v, t, up in marks:
        q = x + w * v / 14
        s.poly([(q, y - 2), (q - 7, y - 15), (q + 7, y - 15)], INK, INK), s.t(q, y - 22 - 18 * up, t)
        if up:
            s.line(q, y - 15, q, y - 36, GREY, 1.4)


def ions(s, x, y, w, h, n, split, seed=1):
    """Acid molecules in water: whole ones as pairs, split ones as single balls."""
    r = random.Random(seed)
    cells = [(i, j) for i in range(5) for j in range(3)]
    r.shuffle(cells)
    k = 0
    for a in range(n):
        for part in ((('H', 0), ('Cl', 1)) if a < split else (('HCl', 0),)):
            i, j = cells[k]
            k += 1
            cx, cy = x + w * (i + .5) / 5, y - h * (j + .5) / 3
            if part[0] == 'HCl':
                s.circle(cx - 6, cy, 6, '#ffffff', INK), s.circle(cx + 5, cy, 9, '#22c55e', INK)
            else:
                s.circle(cx, cy, 6 if part[0] == 'H' else 9, '#fca5a5' if part[0] == 'H' else '#86efac', INK), s.t(cx, cy + 4, '+' if part[0] == 'H' else '−', INK, 11)


def twelve():
    columns('c12-what', 'Sour and slippery', [('acids: sour', RED, ['lemon', 'vinegar', 'battery liquid']), ('bases: slippery', BLUE, ['soap', 'wood ash', 'antacid'])], W=520, rh=32)
    s = S(560, 160, 'Passing a proton')
    mol(s, 90, 50, *WATERM, r=22), mol(s, 330, 50, [('N', 0, 0), ('H', -28, 10), ('H', 28, 10), ('H', 0, 32)], [(0, 1), (0, 2), (0, 3)], 22), s.path('M 122 54 Q 200 -10 300 34', RED, 2.6), arrow(s, 290, 28, 304, 37, RED, 2.6), s.t(212, 56, u('H^+'), RED, 18), s.t(90, 126, 'acid: gives', RED), s.t(330, 126, 'base: takes', BLUE), out(s, 'c12-bronsted')
    s = S(560, 200, 'Strong and weak')
    for x, sp, t in ((60, 6, 'strong: all split'), (330, 1, 'weak: few split')):
        beaker(s, x, 160, 170, 130, .85, '#e0f2fe', t), ions(s, x + 4, 156, 162, 104, 6 if sp == 6 else 8, sp, 3)
    out(s, 'c12-strong')
    s = S(700, 130, 'The pH scale')
    scale(s, 40, 66, 600, ((1, 'stomach', 0), (2.4, 'lemon', 1), (5, 'coffee', 0), (6.6, 'milk', 1), (7.4, 'blood', 0), (10, 'soap', 0), (12.3, 'lime water', 1))), out(s, 'c12-ph')
    for n, m in (('c12-ex1', ((1.7, 'HCl: 1.70', 0), (11.7, 'NaOH: 11.70', 0))), ('c12-ex2', ((2.5, 'cola: 2.5', 0), (7, 'pure water', 0))), ('c12-ex3', ((1, 'strong: 1', 0), (2.87, 'vinegar: 2.87', 1))), ('c12-ex5', ((5.04, 'buffer: 5.04 (a little above pKa = 4.74)', 0),))):
        s = S(620, 130, 'On the pH scale')
        scale(s, 40, 66, 520, m), out(s, n)
    s = S(560, 230, 'Few of a hundred')
    for i in range(100):
        s.circle(40 + 20 * (i % 20), 30 + 28 * (i // 20), 7, RED if i in (27, 58, 91) else '#bbf7d0', INK)
    s.t(230, 190, 'three of 100 are split: a weak acid', RED), out(s, 'c12-weak')

    def bur(s, x, read=None, col='#fecaca', lab=None, top=None):
        s.rect(x - 9, 20, 18, 130, '#ffffff', INK, 2), s.rect(x - 7, 60, 14, 88, col), s.poly([(x - 9, 150), (x + 9, 150), (x + 2, 172), (x - 2, 172)], col, INK, 1.6), s.line(x - 14, 160, x + 14, 160, INK, 4)
        for i in range(8):
            s.line(x + 3, 30 + 15 * i, x + 9, 30 + 15 * i, INK, 1.2)
        flask(s, x, 290, 100, 100, .4, '#fbcfe8', lab)
        s.circle(x, 184, 3, col, INK)
    s = S(460, 320, 'A titration')
    bur(s, 130), s.t(156, 90, 'burette: acid', INK, 14, 'start'), s.t(156, 164, 'tap', GREY, 13, 'start'), s.t(196, 262, 'base with an indicator', INK, 14, 'start'), out(s, 'c12-titration')
    s = S(460, 320, 'The readings')
    bur(s, 130), s.t(156, 80, '20.0 cm³ of 0.050 mol/dm³', RED, 14, 'start'), s.t(156, 102, u('H2SO4'), RED, 16, 'start'), s.t(196, 256, '25.0 cm³ of NaOH', BLUE, 14, 'start'), s.t(196, 278, 'c = 0.080 mol/dm³', GREEN, 14, 'start'), out(s, 'c12-ex4')
    s = S(560, 280, 'The jump')
    p = Plot(s, (60, 20, 420, 210), (0, 50), (0, 14), (10, 20, 25, 30, 40, 50), (2, 7, 12), 'cm³ of base')

    def curve_(Ka):
        q = []
        for i in range(0, 501):
            v = i / 10
            c, b = .1 * 25 / (25 + v), .1 * v / (25 + v)
            h = solve(lambda h: h + b - 1e-14 / h - (c if Ka is None else c * Ka / (Ka + h)), 1e-14, 1)
            q.append(p.P(v, -lg(h)))
        return 'M ' + ' L '.join(f'{a:.1f} {b:.1f}' for a, b in q)
    s.path(curve_(None), RED, 3), s.path(curve_(1.8e-5), BLUE, 3), s.t(p.P(8, 0)[0], p.P(0, 2.2)[1], 'strong acid', RED, 14, 'start'), s.t(p.P(5, 0)[0], p.P(0, 5.4)[1], 'weak acid', BLUE, 14, 'start'), s.t(p.P(27, 0)[0], p.P(0, 7.6)[1], 'the jump', INK, 14, 'start'), s.t(56, 14, 'pH', GREY, 13, 'start'), out(s, 'c12-curve')
    s = S(600, 180, 'A buffer')
    for x, t, c, a, b in ((130, u('A^-'), '#bfdbfe', u('H^+'), 'catches acid'), (410, 'HA', '#fecaca', u('OH^-'), 'catches base')):
        s.poly([(x - 50, 70), (x + 50, 70), (x + 38, 150), (x - 38, 150)], c, INK), s.t(x, 118, t, INK, 26), s.t(x, 22, a, RED if x < 200 else BLUE, 18), s.arr(x, 30, 270, 32, None, RED if x < 200 else BLUE), s.t(x, 174, b)
    out(s, 'c12-buffer')
    columns('c12-salts', 'Making salts', [('acid + base', BLUE, [u('NaCl + H2O')]), ('acid + metal', GREEN, [u('ZnSO4 + H2')]), ('acid + carbonate', ORANGE, [u('CaCl2 + H2O + CO2')]), ('two solutions', PURPLE, ['AgCl falls out'])], W=760, rh=36)
    s = S(620, 180, 'Three salts')
    for x, c, t, k in ((40, '#bbf7d0', 'NaCl', 'neutral'), (240, '#bfdbfe', 'Na2CO3', 'basic'), (440, '#fecaca', 'NH4Cl', 'acidic')):
        beaker(s, x, 130, 110, 100, .7, c, k), s.t(x + 55, 102, u(t), INK, 18)
    out(s, 'c12-hydrolysis')
    s = S(420, 200, 'A saturated solution')
    beaker(s, 60, 160, 170, 130, .85, '#e0f2fe', 'saturated')
    for i in range(6):
        for j in range(2):
            s.rect(74 + 24 * i, 146 - 13 * j, 22, 12, '#cbd5e1', INK, 1)
    for q, t in (((90, 80), '+'), ((190, 100), '−'), ((150, 70), '+'), ((116, 112), '−')):
        s.circle(*q, 9, '#fca5a5' if t == '+' else '#93c5fd', INK), s.t(q[0], q[1] + 5, t, INK, 13)
    s.t(250, 90, 'a few ions', INK, 14, 'start'), s.t(250, 150, 'solid AgCl', GREY, 14, 'start'), out(s, 'c12-ksp')


# ------------------------------------------------------------------ 13
E0 = (('Mg', -2.37), ('Al', -1.66), ('Zn', -.76), ('Fe', -.44), ('H2', 0.), ('Cu', .34), ('Ag', .8))


def thirteen():
    s = S(560, 160, 'Electrons change hands')
    ball(s, 100, 66, 'Zn', 32), s.circle(360, 66, 32, COL['Cu'], INK), s.t(360, 74, u('Cu^2+'), '#ffffff', 20), s.path('M 136 50 Q 230 0 322 46', RED, 2.8), arrow(s, 312, 40, 326, 49, RED, 2.8), s.t(230, 54, u('2e^-'), RED, 18), s.t(100, 126, 'loses: oxidised'), s.t(360, 126, 'gains: reduced'), out(s, 'c13-oil')
    s = S(460, 270, 'The ladder')
    s.line(190, 20, 190, 250, INK, 4), s.line(250, 20, 250, 250, INK, 4)
    for i, v in enumerate(range(7, -3, -1)):
        s.line(190, 30 + 23 * i, 250, 30 + 23 * i, INK, 3), s.t(220, 26 + 23 * i, f'{v:+d}'.replace('-', '−') if v else '0', BLUE, 13)
    s.arr(150, 220, 90, 170, None, RED), s.t(136, 140, 'oxidation', RED, 15, 'end'), s.arr(290, 50, 270, 170, None, GREEN), s.t(304, 140, 'reduction', GREEN, 15, 'start'), out(s, 'c13-ladder')
    s = S(560, 130, 'They add up to zero')
    s.rect(60, 24, 45, 34, BLUE, INK, 1.4), s.rect(105, 24, 315, 34, RED, INK, 1.4), s.rect(60, 66, 360, 34, GREY, INK, 1.4), s.t(82, 47, '+1', '#ffffff'), s.t(262, 47, 'Mn: +7', '#ffffff'), s.t(240, 89, '4 O: −8', '#ffffff'), s.t(436, 68, 'sum: 0', INK, 16, 'start'), out(s, 'c13-ex1')
    chain('c13-half', 'A half-equation', ['atoms', u('O with H2O'), u('H with H^+'), 'charge with electrons'], W=700, h=60)
    s = S(560, 200, 'Five for one')
    for i in range(5):
        y = 24 + 36 * i
        s.circle(70, y, 15, COL['Fe'], INK), s.t(96, y + 5, u('Fe^2+'), INK, 14, 'start'), s.arr(150, y, math.degrees(math.atan2(y - 96, 170)), math.hypot(170, y - 96) - 34, None, RED, w=2)
    s.circle(350, 96, 34, '#a21caf', INK), s.t(350, 102, u('MnO4^-'), '#ffffff', 16), s.t(236, 20, u('5e^-'), RED, 16), s.t(400, 102, 'purple → colourless', INK, 14, 'start'), out(s, 'c13-ex2')
    s = S(620, 300, 'The Daniell cell')
    for x, m, liq, t in ((70, 'Zn', '#e2e8f0', 'Zn^2+'), (390, 'Cu', '#93c5fd', 'Cu^2+')):
        beaker(s, x, 250, 150, 120, .75, liq), s.rect(x + (28 if m == 'Zn' else 100), 96, 22, 130, COL[m], INK, 1.8), s.t(x + (39 if m == 'Zn' else 111), 246, m, INK, 15), s.t(x + (104 if m == 'Zn' else 48), 226, u(t), INK, 16)
    s.path('M 180 210 L 180 130 Q 180 112 198 112 L 412 112 Q 430 112 430 130 L 430 210 L 414 210 L 414 134 Q 414 128 408 128 L 202 128 Q 196 128 196 134 L 196 210 Z', INK, 1.8, '#fde68a'), s.t(305, 150, 'salt bridge'), s.line(109, 96, 109, 44, INK, 2.4), s.line(109, 44, 280, 44, INK, 2.4), s.line(330, 44, 501, 44, INK, 2.4), s.line(501, 44, 501, 96, INK, 2.4), s.circle(305, 44, 25, '#ffffff', INK), s.t(305, 49, '1.10 V', RED, 13), s.arr(150, 30, 0, 90, None, RED), s.t(195, 20, 'electrons', RED, 13), s.t(145, 280, 'anode (−): oxidation'), s.t(465, 280, 'cathode (+): reduction'), out(s, 'c13-cell')
    Y = lambda e: 40 + (e + 2.37) * 72  # noqa: E731

    def ser(n, gaps=(), only=None):
        s = S(480, 300, 'Electrode potentials')
        s.line(200, 26, 200, Y(.8) + 14, INK, 3)
        for m, e in E0:
            if only and m not in only:
                continue
            s.line(192, Y(e), 208, Y(e), INK, 3), s.t(180, Y(e) + 5, u(m), INK, 15, 'end'), s.t(120, Y(e) + 5, f'{e:+.2f} V'.replace('-', '−'), GREY, 13, 'end')
        for a, b, t, x in gaps:
            s.arr(x, Y(a), 270, Y(b) - Y(a), None, RED), s.t(x + 10, (Y(a) + Y(b)) / 2 + 5, t, RED, 16, 'start'), s.line(208, Y(a), x + 6, Y(a), GREY, 1.4, '4 4'), s.line(208, Y(b), x + 6, Y(b), GREY, 1.4, '4 4')
        if not gaps:
            s.t(230, Y(-2.37) + 5, 'gives electrons easily', RED, 14, 'start'), s.t(230, Y(.8) + 5, 'takes electrons easily', BLUE, 14, 'start')
        out(s, n)
    ser('c13-series'), ser('c13-ex3', ((-.76, .34, '1.10 V', 240), (-2.37, .8, '3.17 V', 330)), ('Mg', 'Zn', 'Cu', 'Ag'))
    s = S(540, 250, 'Nernst')
    p = Plot(s, (70, 20, 380, 180), (-4, 38), (0, 1.3), (0, 10, 20, 30), (.5, 1.1), 'log of Q')
    p.curve(lambda q: max(1.1 - .0296 * q, 0), color=RED, width=3), s.circle(*p.P(1.1 / .0296, 0), 6, INK), s.t(p.P(36, 0)[0], p.P(0, .14)[1], 'dead', INK, 14, 'end'), s.t(66, 14, 'volts', GREY, 13, 'start'), out(s, 'c13-nernst'), bars('c13-ex4', 'Old and new', [('new', 1.1, GREEN, '1.10 V'), ('old', 1.04, ORANGE, '1.04 V')], W=460, left=70)

    def bath(n, lw, rw, extra=None, liq='#bae6fd', labs=('anode (+)', 'cathode (−)')):
        s = S(560, 270, 'Electrolysis')
        beaker(s, 120, 230, 260, 130, .8, liq), s.rect(160, 110, 20, 96, lw, INK, 1.8), s.rect(320, 110, 20, 96, rw, INK, 1.8), s.line(170, 110, 170, 50, INK, 2.4), s.line(330, 110, 330, 50, INK, 2.4), s.line(170, 50, 238, 50, INK, 2.4), s.line(262, 50, 330, 50, INK, 2.4), s.line(238, 30, 238, 70, INK, 3), s.line(262, 40, 262, 60, INK, 6), s.t(228, 26, '+', RED, 18), s.t(276, 30, '−', BLUE, 18), s.t(150, 90, labs[0], RED, 14, 'end'), s.t(350, 90, labs[1], BLUE, 14, 'start')
        if extra:
            extra(s)
        out(s, n)

    def mv(s):
        for x, y, a, t, c in ((226, 150, 180, '−', '#fca5a5'), (274, 190, 0, '+', '#93c5fd')):
            s.circle(x, y, 12, c, INK), s.t(x, y + 6, t, INK, 17), s.arr(*at(x, y, a, 14), a, 24, None, INK, w=2)
    bath('c13-electrolysis', '#94a3b8', '#94a3b8', mv)
    s = S(560, 170, 'Electrons and atoms')
    for y, m, k in ((50, 'Ag^+', 1), (120, 'Cu^2+', 2)):
        for i in range(k):
            s.circle(60 + 26 * i, y, 9, RED, INK), s.t(60 + 26 * i, y + 5, '−', '#ffffff', 14)
        s.t(130, y + 7, '+', INK, 20), s.t(190, y + 7, u(m), INK, 20), s.arr(230, y, 0, 60, None, INK), ball(s, 330, y, m[:2], 20, c='#cbd5e1' if m[0] == 'A' else None, lab=False), s.t(366, y + 6, '1 atom of ' + ('silver' if k == 1 else 'copper'), INK, 14, 'start')
    out(s, 'c13-faraday')

    def sp(s):
        s.t(396, 160, '1.18 g of copper', RED, 17, 'start')
    bath('c13-ex5', COL['Cu'], '#fbbf24', sp, '#93c5fd', ('copper', 'the thing to plate'))
    s = S(620, 190, 'Two cells in a row')
    for x, t, c, m in ((60, '5.40 g Ag', '#e2e8f0', '#cbd5e1'), (350, '1.59 g Cu', '#93c5fd', COL['Cu'])):
        beaker(s, x, 150, 160, 90, .75, c, t), s.rect(x + 28, 60, 16, 76, m, INK, 1.6), s.rect(x + 116, 60, 16, 76, m, INK, 1.6)
    s.line(192, 60, 192, 34, INK, 2.4), s.line(192, 34, 386, 34, INK, 2.4), s.line(386, 34, 386, 60, INK, 2.4), s.line(96, 60, 96, 34, INK, 2.4), s.line(96, 34, 40, 34, INK, 2.4), s.line(474, 60, 474, 34, INK, 2.4), s.line(474, 34, 540, 34, INK, 2.4), s.t(289, 24, '0.0500 mol of electrons', RED), out(s, 'c13-ex6')
    s = S(560, 200, 'Rust')
    s.rect(40, 120, 440, 56, COL['Fe'], INK), s.path('M 120 120 Q 260 10 400 120 Z', BLUE, 2, '#bae6fd'), s.t(260, 86, 'water'), s.t(196, 144, u('Fe -> Fe^2+ + 2e^-'), '#ffffff'), s.path('M 210 152 Q 290 176 372 150', '#fde047', 2.6), arrow(s, 362, 153, 376, 148, '#fde047', 2.6), s.arr(430, 40, 230, 72, None, RED), s.t(436, 36, u('O2'), RED, 17, 'start'), s.t(150, 196, 'anode'), s.t(390, 196, 'cathode'), out(s, 'c13-rust')


# ------------------------------------------------------------------ 14
def fourteen():
    from chemistry_101 import nucleus
    s = S(420, 170, 'A nucleus breaks up')
    nucleus(s, 120, 80, 16, 22, 8), nucleus(s, 250, 60, 2, 2, 8), s.arr(170, 72, 9, 56, None, RED), s.t(290, 66, 'a particle', RED, 14, 'start'), s.path('M 166 104 q 10 -12 20 0 q 10 12 20 0 q 10 -12 20 0 q 10 12 20 0', PURPLE, 2.6), s.t(262, 110, 'and rays', PURPLE, 14, 'start'), out(s, 'c14-what')
    s = S(620, 220, 'What stops them')
    s.rect(210, 20, 5, 170, '#f1f5f9', INK, 1.4), s.rect(320, 20, 12, 170, '#cbd5e1', INK, 1.4), s.rect(440, 20, 50, 170, '#64748b', INK, 1.4)
    for y, t, e, c in ((50, 'α', 208, RED), (105, 'β', 318, BLUE), (160, 'γ', 570, PURPLE)):
        s.t(40, y + 7, t, c, 24)
        if t == 'γ':
            s.line(70, y, 440, y, c, 3), s.line(490, y, 560, y, c, 1.4, '6 6')
        else:
            s.arr(70, y, 0, e - 70, None, c)
    s.t(212, 210, 'paper'), s.t(326, 210, 'aluminium'), s.t(465, 210, 'lead'), out(s, 'c14-rays')
    s = S(480, 300, 'The band of stable nuclei')
    p = Plot(s, (60, 20, 340, 230), (0, 90), (0, 135), (20, 40, 60, 83), (20, 50, 82, 126), 'protons Z')
    st = ((1, 1), (2, 2), (6, 6), (8, 8), (12, 12), (16, 16), (20, 20), (22, 26), (26, 30), (28, 31), (32, 42), (38, 50), (42, 56), (47, 61), (50, 69), (56, 81), (62, 90), (68, 98), (74, 110), (79, 118), (82, 125), (83, 126))
    s.line(*p.P(0, 0), *p.P(90, 90), GREY, 1.8, '5 5')
    for z, n in st:
        s.circle(*p.P(z, n), 4.4, BLUE)
    s.t(p.P(72, 0)[0], p.P(0, 60)[1], 'N = Z', GREY, 14, 'start'), s.t(p.P(30, 0)[0], p.P(0, 86)[1], 'stable nuclei', BLUE), s.t(56, 14, 'neutrons N', GREY, 13, 'start'), out(s, 'c14-band')

    def grid(s, x0, y0, k, steps, start, names):
        """Steps on a map of Z (across) and A (up)."""
        q = [start]
        for t in steps:
            z, a = q[-1]
            q.append((z - 2, a - 4) if t == 'a' else (z + 1, a))
        P = lambda z, a: (x0 + (z - start[0]) * k, y0 - (a - start[1]) * k * .3)  # noqa: E731
        for i, t in enumerate(steps):
            a, b = P(*q[i]), P(*q[i + 1])
            L = math.dist(a, b)
            arrow(s, a[0], a[1], b[0] - (b[0] - a[0]) / L * 8, b[1] - (b[1] - a[1]) / L * 8, RED if t == 'a' else BLUE, 2.6)
        for v in q:
            s.circle(*P(*v), 6, '#fde68a', INK)
        for i, t, dx, dy, an in names:
            c = P(*q[i])
            s.t(c[0] + dx, c[1] + dy, t, INK, 14, an)
    s = S(560, 190, 'Two kinds of steps')
    grid(s, 200, 50, 52, 'a', (92, 238), [(0, 'U-238', 12, 0, 'start'), (1, 'Th-234', 0, 26, 'middle')]), grid(s, 380, 80, 60, 'b', (6, 14), [(0, 'C-14', 0, 28, 'middle'), (1, 'N-14', 0, 28, 'middle')]), s.t(130, 60, 'α: Z − 2, A − 4', RED, 14, 'middle'), s.t(410, 56, 'β: Z + 1', BLUE), out(s, 'c14-equations')
    s = S(560, 150, 'Two decays')
    for y, a, t, b, c in ((40, 'radium-226', 'α', 'radon-222', RED), (110, 'iodine-131', 'β', 'xenon-131', BLUE)):
        s.t(150, y + 6, a, INK, 17, 'end'), s.arr(170, y, 0, 90, None, c), s.t(212, y - 10, t, c, 18), s.t(276, y + 6, b, INK, 17, 'start')
    out(s, 'c14-ex1')
    s = S(560, 300, 'From thorium to lead')
    grid(s, 480, 40, 30, 'abbaaaabba', (90, 232), [(0, 'Th-232', 12, -6, 'start'), (10, 'Pb-208', 0, 28, 'middle')]), s.t(120, 60, '6 α', RED, 18), s.t(120, 90, '4 β', BLUE, 18), out(s, 'c14-ex2')
    for n, th, xl, end in (('c14-decay', 1, 'time in half-lives', 5.2), ('c14-ex3', 8, 'days', 4.3), ('c14-ex4', 5730, 'years', 2.7)):
        s = S(560, 270, 'Decay')
        m = 40 if n == 'c14-ex3' else 100
        p = Plot(s, (60, 20, 420, 200), (0, end * th), (0, 1.1 * m), (tuple(th * i for i in range(1, int(end) + 1))), (5, 10, 20, 40) if m == 40 else (25, 50, 72, 100) if th == 5730 else (12.5, 25, 50, 100), xl)
        p.curve(lambda t: m * .5 ** (t / th), color=BLUE, width=3)
        for t in ((2720 / 5730,) if th == 5730 else (1, 2, 3)):
            a = p.P(t * th, m * .5 ** t)
            s.line(p.P(0, 0)[0], a[1], *a, RED, 1.6, '5 4'), s.line(*a, a[0], p.P(0, 0)[1], RED, 1.6, '5 4'), s.circle(*a, 4.5, RED)
            if th == 5730:
                s.t(a[0] + 10, a[1] - 6, '2720 years', RED, 15, 'start')
        s.t(56, 14, 'mg left' if m == 40 else '% left', GREY, 13, 'start'), out(s, n)
    s = S(600, 270, 'Binding energy')
    p = Plot(s, (60, 20, 460, 200), (0, 245), (0, 9.6), (56, 120, 180, 235), (2, 4, 6, 8), 'mass number A')
    be = ((2, 1.11), (3, 2.83), (4, 7.07), (6, 5.33), (7, 5.61), (9, 6.46), (12, 7.68), (16, 7.98), (20, 8.03), (28, 8.45), (40, 8.55), (56, 8.79), (80, 8.71), (100, 8.6), (120, 8.5), (140, 8.38), (160, 8.18), (180, 8.03), (200, 7.91), (220, 7.72), (238, 7.57))
    s.path('M ' + ' L '.join('%.1f %.1f' % p.P(*v) for v in be), BLUE, 3), s.circle(*p.P(56, 8.79), 5, RED), s.t(p.P(56, 0)[0], p.P(0, 7.9)[1], 'iron', RED), s.t(p.P(9, 0)[0], p.P(0, 6.2)[1], 'He', INK, 13, 'start'), s.arr(*p.P(12, 3), 40, 60, None, GREEN), s.t(p.P(42, 0)[0], p.P(0, 4)[1] - 16, 'fusion', GREEN, 14, 'start'), s.arr(*p.P(232, 6.6), 172, 90, None, ORANGE), s.t(p.P(208, 0)[0], p.P(0, 5.6)[1], 'fission', ORANGE), s.t(56, 14, 'MeV for each nucleon', GREY, 13, 'start'), out(s, 'c14-binding')
    s = S(560, 190, 'The missing mass')
    s.line(270, 60, 270, 160, INK, 5), s.line(220, 162, 320, 162, INK, 5), s.line(110, 84, 430, 48, INK, 4)
    for x, y in ((110, 84), (430, 48)):
        s.line(x, y, x - 40, y + 46, GREY, 1.6), s.line(x, y, x + 40, y + 46, GREY, 1.6), s.path(f'M {x - 46} {y + 46} Q {x} {y + 66} {x + 46} {y + 46} Z', INK, 2, '#e2e8f0')
    for i in range(4):
        s.circle(83 + 18 * i, 120, 8, '#ef4444' if i % 2 else '#cbd5e1', INK)
    nucleus(s, 430, 78, 2, 2, 8), s.t(110, 176, '4.03188 u'), s.t(430, 140, '4.00151 u'), out(s, 'c14-ex5')
    s = S(640, 250, 'Fission and fusion')
    s.circle(40, 110, 5, INK), s.arr(50, 110, 0, 30, None, INK, w=2), nucleus(s, 112, 110, 14, 18, 7), nucleus(s, 220, 54, 7, 9, 7), nucleus(s, 220, 170, 6, 8, 7), s.arr(148, 98, 34, 40, None, RED, w=2), s.arr(148, 124, -34, 40, None, RED, w=2)
    for a in (16, 0, -16):
        s.circle(*at(170, 110, a, 80), 5, INK), s.arr(*at(170, 110, a, 90), a, 34, None, INK, w=2)
    s.t(140, 230, 'fission: one splits'), nucleus(s, 400, 70, 1, 1, 9), nucleus(s, 400, 150, 1, 2, 9), s.arr(424, 78, -22, 46, None, RED, w=2), s.arr(424, 142, 22, 46, None, RED, w=2), nucleus(s, 500, 110, 2, 2, 9), s.arr(526, 110, 0, 40, None, INK, w=2), s.circle(578, 110, 8, '#cbd5e1', INK), s.t(480, 230, 'fusion: two join'), out(s, 'c14-fission')
    s = S(620, 170, 'Staying safe')
    s.circle(100, 70, 40, '#ffffff', INK), s.line(100, 70, 100, 44, INK, 3), s.line(100, 70, 116, 76, INK, 3), s.t(100, 140, 'short time'), s.circle(230, 70, 12, '#fde047', INK), s.dim(246, 70, 370, 70, 'far', -12), K_person(s, 390, 110), s.t(310, 140, 'long distance'), s.circle(460, 70, 12, '#fde047', INK), s.rect(500, 26, 20, 90, '#64748b', INK, 1.6), K_person(s, 560, 110), s.t(510, 140, 'a shield'), out(s, 'c14-uses')


def K_person(s, x, y):
    from society_kit import person
    person(s, x, y, .85, BLUE)


if __name__ == '__main__':
    check810(), check1114()
    for f in (eight, nine, ten, eleven, twelve, thirteen, fourteen):
        f()
    seen()
