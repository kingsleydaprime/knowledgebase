"""Check the numbers in chemistry lessons 01 to 07, then draw their pictures.

    python3 scripts/diagrams/chemistry_101.py

Run from the vault root. Formulas are counted by a small parser, electron configurations are filled by rule, equations are balanced by
solving for the numbers, and crystals are measured on a real lattice. Output: chemistry/images/c01-*.svg to c07-*.svg.
"""
import itertools
import math
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from chem_kit import (BLUE, COL, GREEN, GREY, INK, ORANGE, PURPLE, RED, SYMS, WATER, K, Plot, S, arrow, at, atom, ball, bars, beaker,  # noqa: E402,F401
                      bond, chain, columns, dots, ell, flame, flask, gas, levels, mol, near, orb, out, place, ptable, said, seen, struct, u, words)

AR = dict(H=1, He=4, Li=7, Be=9, B=11, C=12, N=14, O=16, F=19, Ne=20, Na=23, Mg=24, Al=27, Si=28, P=31, S=32, Cl=35.5, Ar=40, K=39, Ca=40, Cr=52, Mn=55, Fe=56, Ni=59, Cu=63.5, Zn=65, Br=80, Ag=108, I=127, Ba=137, Pb=207)


def count(f):
    """Al2(SO4)3 -> {'Al': 2, 'S': 3, 'O': 12}; a number in front multiplies everything, and a dot adds."""
    tot = {}
    for part in re.split(r'[·.]', f):
        m = re.match(r'\d+', part)
        k, part = (int(m[0]), part[m.end():]) if m else (1, part)
        st = [{}]
        for e, n, op, cl in re.findall(r'([A-Z][a-z]?)(\d*)|(\()|\)(\d*)', part):
            if op:
                st.append({})
            elif e:
                st[-1][e] = st[-1].get(e, 0) + int(n or 1)
            else:
                top = st.pop()
                for a, b in top.items():
                    st[-1][a] = st[-1].get(a, 0) + b * int(cl or 1)
        for a, b in st[0].items():
            tot[a] = tot.get(a, 0) + b * k
    return tot


def M(f):
    return sum(AR[e] * n for e, n in count(f).items())


def balance(left, right, top=40):
    """The smallest whole numbers that balance an equation, found by trying every sum of numbers in turn."""
    fs = [count(f) for f in left + right]
    els = sorted({e for f in fs for e in f})
    rows_ = [[(1 if i < len(left) else -1) * f.get(e, 0) for e in els] for i, f in enumerate(fs)]

    def split(tot, k):
        if k == 1:
            yield (tot,)
            return
        for a in range(1, tot - k + 2):
            for r in split(tot - a, k - 1):
                yield (a,) + r
    for tot in range(len(fs), top):
        for c in split(tot, len(fs)):
            if all(sum(a * r[e] for a, r in zip(c, rows_)) == 0 for e in range(len(els))):
                return c


ORDER = [(1, 's'), (2, 's'), (2, 'p'), (3, 's'), (3, 'p'), (4, 's'), (3, 'd'), (4, 'p'), (5, 's')]
CAP = dict(s=2, p=6, d=10)


def config(z, q=0):
    c, left = {}, z
    for o in ORDER:
        n = min(left, CAP[o[1]])
        if n:
            c[o] = n
        left -= n
    if z in (24, 29):
        c[4, 's'] -= 1
        c[3, 'd'] += 1
    for _ in range(q):
        o = max(c, key=lambda o: (o[0], 'spdf'.index(o[1])))
        c[o] -= 1
        c = {k: v for k, v in c.items() if v}
    return c


def group(z):
    return place(z)[1]


def unpaired(c):
    return sum(min(n, CAP[o[1]] - n) for o, n in c.items())


def check13():
    assert count('2Al2(SO4)3') == {'Al': 4, 'S': 6, 'O': 24} and sum(count('2Al2(SO4)3').values()) == 34 and sum(count('Al2(SO4)3').values()) == 17
    near(3.2 / .8, 4.8 / 1.2)
    said('chemistry/01-', '4.4 g', '4.0', '2', '4 Al', '6 S', '24 O', '17', '4.0 g')
    near((75 * 35 + 25 * 37) / 100, 35.5), near((75 * 63 + 25 * 65) / 100, 63.5), near(.2 * 10 + .8 * 11, 10.8)
    lam = lambda a, b: 6.63e-34 * 3e8 / (13.6 * (1 / a ** 2 - 1 / b ** 2) * 1.6e-19) * 1e9  # noqa: E731
    near(lam(2, 3), 658, .5), near(lam(2, 4), 488, .6), near(6.63e-34 / 9.11e-31 / 2e6 * 1e9, .364, .0005), near(13.6 * 5 / 36, 1.889, .001)
    for n, want in ((3, 18), (4, 32)):
        assert sum(2 * (2 * l + 1) for l in range(n)) == want
    said('chemistry/02-', '12', '14', '8', '10', '35.5', '75\\%', '6.58 \\times 10^{-7} m', '3.64 \\times 10^{-10} m', '18', '10.8', '488 nm', '32')
    assert config(8) == {(1, 's'): 2, (2, 's'): 2, (2, 'p'): 4} and config(26)[3, 'd'] == 6 and config(26, 2) == {**config(18), (3, 'd'): 6} and unpaired(config(26, 3)) == 5
    assert config(24)[3, 'd'] == 5 and config(29)[3, 'd'] == 10 and config(29)[4, 's'] == 1 and config(20, 2) == config(18)
    assert place(16) == (3, 16) and place(35) == (4, 17) and SYMS[34] == 'Br' and SYMS[12] == 'Al' and SYMS[25] == 'Fe'
    near(1451 / 738, 1.97, .005), near(7733 / 1451, 5.33, .005), near(11577 / 2745, 4.2, .03)
    said('chemistry/03-', '5.33', '16', '26', '5', '17', '13')


# ------------------------------------------------------------------ 01
WATERM = ([('O', 0, 0), ('H', -22, 16), ('H', 22, 16)], [(0, 1), (0, 2)])
CO2M = ([('C', 0, 0), ('O', -32, 0), ('O', 32, 0)], [(0, 1, 2), (0, 2, 2)])
CH4M = ([('C', 0, 0), ('H', -24, -18), ('H', 24, -18), ('H', -24, 18), ('H', 24, 18)], [(0, i) for i in (1, 2, 3, 4)])
O2M = ([('O', -14, 0), ('O', 14, 0)], [])
NH3M = ([('N', 0, 0), ('H', -26, 10), ('H', 26, 10), ('H', 0, 28)], [(0, 1), (0, 2), (0, 3)])


def one():
    s = S(700, 130, 'Cutting foil')
    x = 20
    for i, w in enumerate((150, 75, 38, 19)):
        s.rect(x, 40, w, 44, '#cbd5e1', INK, 1.6), s.arr(x + w + 8, 62, 0, 28, None, GREY, w=2)
        x += w + 46
    s.t(x + 20, 68, '…', INK, 24), s.arr(x + 40, 62, 0, 28, None, GREY, w=2), s.circle(x + 92, 62, 11, '#cbd5e1', INK), s.t(x + 92, 104, 'one atom'), s.t(95, 108, 'foil'), out(s, 'c01-cut')
    s = S(640, 150, 'Four elements')
    for i, (a, n) in enumerate((('H', 'hydrogen'), ('C', 'carbon'), ('Cu', 'copper'), ('Fe', 'iron'))):
        for j, (dx, dy) in enumerate(((0, 0), (34, 0), (17, 29))):
            ball(s, 50 + 150 * i + dx, 40 + dy, a, 17, j == 0 or True)
        s.t(67 + 150 * i, 120, n)
    out(s, 'c01-elements')
    s = S(640, 140, 'Molecules')
    for i, (m, n) in enumerate(((O2M, 'O2'), (WATERM, 'H2O'), (CO2M, 'CO2'), (NH3M, 'NH3'))):
        mol(s, 80 + 150 * i, 46, *m), s.t(80 + 150 * i, 116, u(n), INK, 17)
    out(s, 'c01-molecules')
    s = S(660, 150, 'Salt')
    ball(s, 70, 56, 'Na', 26), s.t(70, 116, 'a metal that explodes', GREY, 13), s.t(150, 64, '+', INK, 24), mol(s, 232, 56, [('Cl', -20, 0), ('Cl', 20, 0)], r=22), s.t(232, 116, 'a poisonous gas', GREY, 13), s.arr(300, 56, 0, 60, None, INK)
    for i in range(3):
        for j in range(4):
            ball(s, 410 + 32 * j, 26 + 32 * i, 'Na' if (i + j) % 2 else 'Cl', 15 if (i + j) % 2 else 14, False)
    s.t(458, 130, 'table salt', GREEN), out(s, 'c01-salt')
    s = S(660, 200, 'Mixture and compound')
    s.rect(20, 20, 220, 130, '#f8fafc', INK, 1.6), s.rect(340, 20, 220, 130, '#f8fafc', INK, 1.6)
    import random
    r = random.Random(4)
    for i in range(5):
        for j in range(3):
            ball(s, 48 + 41 * i, 48 + 38 * j, r.choice(['Fe', 'S']), 14, False)
    for i in range(6):
        for j in range(4):
            ball(s, 364 + 34 * i, 38 + 31 * j, 'Fe' if (i + j) % 2 else 'S', 14, False)
    s.t(130, 174, 'mixture: a magnet works'), s.t(450, 174, 'compound: FeS'), s.arr(254, 85, 0, 66, 'heat', ORANGE, 14), out(s, 'c01-mix')
    s = S(560, 170, 'Reading a formula')
    s.t(200, 92, '3', BLUE, 46), s.t(236, 92, 'H', INK, 46), s.t(262, 104, '2', RED, 28), s.t(292, 92, 'O', INK, 46), s.arr(130, 56, -30, 40, None, BLUE), s.t(126, 50, 'three molecules', BLUE, 14, 'end'), s.arr(262, 150, 90, 34, None, RED), s.t(262, 166, 'two H in each', RED), s.arr(376, 56, 210, 46, None, GREY), s.t(382, 52, 'no number: one O', GREY, 14, 'start'), out(s, 'c01-formula')
    bars('c01-ex1', 'Atoms counted', [('aluminium', 4, '#64748b'), ('sulfur', 6, '#ca8a04'), ('oxygen', 24, RED)], W=560, left=120)
    s = S(660, 190, 'Hands')
    for i, (a, n) in enumerate((('H', 1), ('O', 2), ('N', 3), ('C', 4))):
        x = 80 + 150 * i
        for d in {1: (0,), 2: (0, 180), 3: (0, 180, 270), 4: (0, 90, 180, 270)}[n]:
            s.line(x, 80, *at(x, 80, d, 50), INK, 4), s.circle(*at(x, 80, d, 52), 5, '#fcd34d', INK)
        ball(s, x, 80, a, 26 if a != 'H' else 32), s.t(x, 172, f'{n} hand' + 's' * (n > 1))
    out(s, 'c01-valency')
    s = S(420, 170, 'Swapping valencies')
    s.t(120, 60, 'Al', INK, 36), s.t(268, 60, 'O', INK, 36), s.t(156, 34, '3', RED, 20), s.t(306, 34, '2', BLUE, 20), s.line(160, 44, 304, 108, RED, 2, '5 4'), s.line(306, 40, 152, 108, BLUE, 2, '5 4'), s.t(148, 126, '2', BLUE, 20), s.t(308, 126, '3', RED, 20), s.t(214, 160, u('Al2O3'), GREEN, 26), out(s, 'c01-ex2')
    columns('c01-names', 'Names', [(u('NaCl'), BLUE, ['sodium chloride']), (u('CaCO3'), GREEN, ['calcium carbonate']), (u('Na2SO3'), ORANGE, ['sodium sulfite']), (u('N2O4'), PURPLE, ['dinitrogen tetroxide'])], W=700)
    s = S(760, 160, 'Methane burns')
    mol(s, 50, 60, *CH4M, r=15), s.t(100, 66, '+', INK, 22), mol(s, 145, 40, *O2M, r=16), mol(s, 145, 84, *O2M, r=16), s.arr(196, 60, 0, 60, None, INK), mol(s, 320, 60, *CO2M, r=16), s.t(384, 66, '+', INK, 22), mol(s, 440, 36, *WATERM, r=16), mol(s, 440, 92, *WATERM, r=16), s.t(100, 140, '1 C, 4 H, 4 O', BLUE), s.t(380, 140, '1 C, 4 H, 4 O', BLUE), out(s, 'c01-reaction')

    def balance_pic(n, l, r, tl, tr):
        s = S(560, 230, 'A balance')
        s.line(280, 70, 280, 190, INK, 5), s.line(220, 192, 340, 192, INK, 5), s.line(120, 70, 440, 70, INK, 4)
        for x, items, t in ((120, l, tl), (440, r, tr)):
            s.line(x, 70, x - 60, 140, GREY, 1.6), s.line(x, 70, x + 60, 140, GREY, 1.6), s.path(f'M {x - 66} 140 Q {x} 170 {x + 66} 140 Z', INK, 2, '#e2e8f0')
            for i, (w, c, lab) in enumerate(items):
                x0 = x - sum(q[0] for q in items) / 2 + sum(q[0] for q in items[:i])
                s.rect(x0, 138 - 34, w, 34, c, INK, 1.4), s.t(x0 + w / 2, 126, lab, INK, 13)
            s.t(x, 214, t)
        out(s, n)
    balance_pic('c01-laws', [(80, '#bfdbfe', 'A and B')], [(80, '#bbf7d0', 'AB')], 'reactants', 'products'), balance_pic('c01-ex3', [(84, '#e7e5e4', '10.0 g')], [(48, '#f5f5f4', '5.6 g'), (40, '#fecaca', '4.4 g')], 'limestone', 'quicklime and gas')
    s = S(600, 150, 'The same ratio')
    for y, a, b, t in ((20, 3.2, .8, 'sample 1'), (80, 4.8, 1.2, 'sample 2')):
        s.t(100, y + 26, t, INK, 14, 'end'), s.rect(116, y, a * 64, 40, COL['Cu'], INK, 1.4), s.rect(116 + a * 64, y, b * 64, 40, COL['O'], INK, 1.4), s.t(116 + a * 32, y + 26, f'{a} g Cu', '#ffffff'), s.t(126 + (a + b) * 64, y + 26, f'{b:.2g} g O' if b > 1 else '0.80 g O', RED, 14, 'start')
    out(s, 'c01-ex4')
    s = S(600, 160, 'Two oxides')
    for y, f, o in ((20, 'CO', 4), (86, 'CO2', 8)):
        s.t(70, y + 28, u(f), INK, 20), s.rect(116, y, 3 * 34, 42, COL['C'], INK, 1.4), s.rect(116 + 102, y, o * 34, 42, COL['O'], INK, 1.4), s.t(167, y + 27, '3.0 g C', '#ffffff'), s.t(218 + o * 17, y + 27, f'{o}.0 g O', '#ffffff')
    out(s, 'c01-ex5')


# ------------------------------------------------------------------ 02
def nucleus(s, x, y, p, n, r=9):
    import random
    rnd = random.Random(p * 7 + n)
    k = ['p'] * p + ['n'] * n
    rnd.shuffle(k)
    for i, a in enumerate(k):
        d = r * 1.05 * math.sqrt(i + .3)
        q = i * 2.39996
        s.circle(x + d * math.cos(q), y + d * math.sin(q), r, '#ef4444' if a == 'p' else '#cbd5e1', INK)


def two():
    s = S(520, 230, 'Inside an atom')
    s.circle(140, 110, 90, 'none', GREY), s.circle(140, 110, 54, 'none', GREY), nucleus(s, 140, 110, 3, 4)
    for r, a in ((54, 40), (54, 220), (90, 150)):
        s.circle(*at(140, 110, a, r), 6, BLUE)
    s.circle(290, 60, 9, '#ef4444', INK), s.t(310, 65, 'proton, +1', INK, 14, 'start'), s.circle(290, 105, 9, '#cbd5e1', INK), s.t(310, 110, 'neutron, 0', INK, 14, 'start'), s.circle(290, 150, 6, BLUE), s.t(310, 155, 'electron, −1', INK, 14, 'start'), out(s, 'c02-atom')
    s = S(560, 230, 'Gold foil')
    for i in range(3):
        for j in range(5):
            s.circle(280 + 44 * i, 28 + 42 * j, 19, '#fef3c7', '#d97706'), s.circle(280 + 44 * i, 28 + 42 * j, 3.4, INK)
    for y in (49, 91, 133, 175):
        s.arr(40, y, 0, 440, None, RED, w=2)
    s.line(40, 112, 270, 112, BLUE, 2.4), s.arr(272, 111, 152, 180, 'bounces back', BLUE, w=2.4), s.t(324, 234, 'gold foil', GREY), out(s, 'c02-rutherford')
    s = S(560, 150, 'The numbers of an element')
    s.t(250, 100, 'Na', INK, 60), s.t(200, 62, '23', RED, 26), s.t(200, 112, '11', BLUE, 26), s.t(170, 60, 'protons + neutrons', RED, 14, 'end'), s.t(170, 110, 'protons', BLUE, 14, 'end'), out(s, 'c02-symbol')
    s = S(620, 210, 'Counting particles')
    for i, (t, p, n, e) in enumerate((('Na', 11, 12, 11), ('Al^3+', 13, 14, 10), ('O^2-', 8, 8, 10))):
        x = 50 + 190 * i
        for j, (v, c) in enumerate(((p, RED), (n, GREY), (e, BLUE))):
            s.rect(x + 44 * j, 160 - 9 * v, 36, 9 * v, c), s.t(x + 44 * j + 18, 152 - 9 * v, str(v), c)
        s.t(x + 62, 184, u(t), INK, 17)
    s.t(310, 208, 'red: protons, grey: neutrons, blue: electrons', GREY, 13), out(s, 'c02-ex1')
    s = S(460, 170, 'Isotopes of carbon')
    nucleus(s, 110, 66, 6, 6), nucleus(s, 320, 66, 6, 8), s.t(110, 140, 'carbon-12: 6 + 6'), s.t(320, 140, 'carbon-14: 6 + 8'), out(s, 'c02-isotopes')
    s = S(560, 200, 'The average mass')
    X = lambda m: 100 + (m - 35) * 170  # noqa: E731
    s.line(X(35) - 20, 110, X(37) + 20, 110, INK, 4), s.rect(X(35) - 30, 32, 60, 76, '#22c55e', INK, 1.6), s.rect(X(37) - 15, 82, 30, 26, '#86efac', INK, 1.6), s.t(X(35), 76, '75%'), s.t(X(37), 74, '25%'), s.poly([(X(35.5), 112), (X(35.5) - 14, 140), (X(35.5) + 14, 140)], RED, RED), s.t(X(35.5), 162, '35.5', RED, 17), s.t(X(35), 134, '35', INK, 15), s.t(X(37), 134, '37', INK, 15), out(s, 'c02-ex2')
    s = S(560, 110, 'The shares of copper')
    s.rect(40, 24, 330, 46, COL['Cu'], INK, 1.6), s.rect(370, 24, 110, 46, '#fcd34d', INK, 1.6), s.t(205, 53, 'copper-63: 75%', '#ffffff', 15), s.t(425, 53, '25%', INK, 15), s.t(425, 92, 'copper-65'), out(s, 'c02-ex3')
    s = S(560, 300, 'Energy levels of hydrogen')
    Y = lambda e: 40 - e * 17  # noqa: E731
    for n in (1, 2, 3, 4):
        e = -13.6 / n ** 2
        s.line(60, Y(e), 340, Y(e), INK, 2.6), s.t(48, Y(e) + (5 if n != 4 else 1), f'n = {n}', INK, 14, 'end'), s.t(352, Y(e) + (6 if n != 4 else 0), f'{e:.2f} eV'.replace('-', '−'), GREY, 13, 'start')
    s.arr(200, Y(-13.6 / 9), 270, Y(-3.4) - Y(-13.6 / 9) - 2, None, RED), s.t(210, Y(-2.3), 'red light', RED, 13, 'start'), s.line(60, Y(0) - 8, 340, Y(0) - 8, GREY, 1.6, '5 4'), s.t(352, Y(0) - 10, 'free', GREY, 13, 'start'), out(s, 'c02-levels')
    s = S(640, 130, 'The lines of hydrogen')
    s.rect(40, 20, 540, 60, '#111827')
    for n, c in ((3, '#ef4444'), (4, '#22d3ee'), (5, '#6366f1'), (6, '#8b5cf6')):
        lam = 6.63e-34 * 3e8 / (13.6 * (.25 - 1 / n ** 2) * 1.6e-19) * 1e9
        x = 40 + (lam - 390) / 300 * 540
        s.line(x, 20, x, 80, c, 4), s.t(x, 102, f'{lam:.0f}', INK, 13)
    s.t(600, 102, 'nm', GREY, 13), out(s, 'c02-ex4')
    s = S(520, 210, 'Orbit and orbital')
    s.circle(120, 90, 70, 'none', BLUE), s.circle(120, 90, 6, RED), s.circle(190, 90, 6, BLUE), s.t(120, 194, 'an orbit: wrong')
    import random
    r = random.Random(2)
    for _ in range(500):
        d, a = min(r.gammavariate(3, 15), 84), r.uniform(0, 360)
        s.circle(*at(360, 90, a, d), 1.7, BLUE)
    s.circle(360, 90, 6, RED), s.t(360, 194, 'an orbital: a cloud'), out(s, 'c02-cloud')
    s = S(520, 150, 'A wave as big as an atom')
    p = [(40 + i, 64 - 26 * math.sin(i / 120 * 2 * math.pi)) for i in range(0, 241, 4)]
    s.path('M ' + ' L '.join(f'{a:.1f} {b:.1f}' for a, b in p), RED, 3), s.dim(40, 110, 160, 110, '0.364 nm', 16), s.circle(380, 64, 42, '#dbeafe', INK), s.circle(380, 64, 3, RED), s.dim(338, 116, 422, 116, 'an atom', 16), out(s, 'c02-ex5')
    s = S(620, 190, 'Shapes of orbitals')
    s.circle(80, 80, 44, '#93c5fd', INK), s.t(80, 170, 's: a ball')
    for i, a in enumerate((0, 90, 45)):
        x = 230 + 140 * i
        for d in (a, a + 180):
            p, q, e = at(x, 80, d + 38, 44), at(x, 80, d - 38, 44), at(x, 80, d, 74)
            s.path(f'M {x} 80 Q {p[0]:.1f} {p[1]:.1f} {e[0]:.1f} {e[1]:.1f} Q {q[0]:.1f} {q[1]:.1f} {x} 80 Z', INK, 1.6, '#fca5a5')
        s.t(x, 170, ('along x', 'along y', 'along z')[i])
    out(s, 'c02-orbitals')
    s = S(560, 90, 'The third shell')
    orb(s, 40, 20, [('3s', [2]), ('3p', [2] * 3), ('3d', [2] * 5)]), s.t(430, 40, '18 electrons', GREEN, 16, 'start'), out(s, 'c02-ex6')


# ------------------------------------------------------------------ 03
IE = dict(zip(SYMS[:20], (1312, 2372, 520, 899, 801, 1086, 1402, 1314, 1681, 2081, 496, 738, 578, 786, 1012, 1000, 1251, 1521, 419, 590)))
PM = dict(Li=152, Be=112, B=85, C=77, N=75, O=73, F=72, Na=186, K=231, Mg=160, Cl=99)


def blockcol(z):
    g = group(z)
    return '#fde68a' if z == 2 else '#fca5a5' if g < 3 else '#93c5fd' if g > 12 else '#bbf7d0'


def three():
    s = S(480, 150, 'Reading a configuration')
    s.t(200, 90, '2', BLUE, 52), s.t(234, 90, 'p', INK, 52), s.t(264, 62, '6', RED, 30), s.t(170, 84, 'shell', BLUE, 15, 'end'), s.t(284, 58, 'electrons', RED, 15, 'start'), s.t(234, 132, 'kind of orbital', INK, 15), out(s, 'c03-read')
    s = S(560, 100, 'Three rules')
    orb(s, 60, 20, [('1s', [2]), ('2s', [2]), ('2p', [1, 1, 1])]), s.t(330, 40, 'nitrogen: one in each p box', INK, 14, 'start'), out(s, 'c03-rules')
    s = S(420, 330, 'The order of filling')
    g = {}
    for i, r in enumerate((('1s',), ('2s', '2p'), ('3s', '3p', '3d'), ('4s', '4p', '4d'), ('5s', '5p'))):
        for j, o in enumerate(r):
            x, y = 90 + 90 * j, 40 + 58 * i
            g[i, j] = (x, y)
            s.circle(x, y, 20, {'s': '#fca5a5', 'p': '#93c5fd', 'd': '#bbf7d0'}[o[1]], INK), s.t(x, y + 5, o, INK, 15)
    for k in ((0,), (1,), (2, 1), (3, 1), (4, 2), (5, 2)):
        d = k[0]
        cells = [(i, d - i) for i in range(5) if (i, d - i) in g and i >= d - i]
        if cells:
            a, b = g[max(cells, key=lambda c: c[1])], g[min(cells, key=lambda c: c[1])]
            s.arr(a[0] + 40, a[1] - 26, 180 + 32.8, math.dist(a, b) + 96, None, GREY, w=1.8)
    out(s, 'c03-order')
    s = S(420, 100, 'Oxygen')
    orb(s, 40, 20, [('1s', [2]), ('2s', [2]), ('2p', [2, 1, 1])]), s.t(290, 40, 'oxygen: 8', INK, 15, 'start'), out(s, 'c03-ex1')
    s = S(460, 190, 'Chromium and copper')
    for y, t, a, b in ((20, 'Cr', [1], [1] * 5), (110, 'Cu', [1], [2] * 5)):
        s.t(60, y + 22, t, INK, 20), orb(s, 100, y, [('4s', a), ('3d', b)]), s.t(350, y + 20, 'half full' if t == 'Cr' else 'full', GREEN, 14, 'start')
    out(s, 'c03-odd')
    s = S(460, 190, 'Iron makes an ion')
    for y, t, a, b in ((20, 'Fe', [2], [2, 1, 1, 1, 1]), (110, u('Fe^2+'), [0], [2, 1, 1, 1, 1])):
        s.t(56, y + 22, t, INK, 20), orb(s, 100, y, [('4s', a), ('3d', b)])
    s.t(350, 130, '4s left first', RED, 14, 'start'), out(s, 'c03-ex2')
    s = S(620, 220, 'The periodic table')
    ptable(s, 20, 30, 31, lambda z: '#fde68a' if place(z)[0] == 3 and group(z) != 1 else '#93c5fd' if group(z) == 1 and place(z)[0] != 3 else '#86efac' if z == 11 else None), s.t(36, 22, 'group 1', BLUE, 13), s.t(300, 112, 'period 3: a row', '#a16207', 14), out(s, 'c03-table')
    s = S(620, 240, 'Four blocks')
    ptable(s, 20, 20, 31, blockcol), s.t(51, 204, 's', RED, 18), s.t(238, 204, 'd', GREEN, 18), s.t(485, 204, 'p', BLUE, 18), out(s, 'c03-blocks')
    s = S(620, 200, 'Sulfur')
    ptable(s, 20, 20, 31, lambda z: '#facc15' if z == 16 else '#f1f5f9' if place(z)[0] == 3 or group(z) == 16 else None), out(s, 'c03-ex3')
    s = S(700, 230, 'Sizes of atoms')
    x = 40
    for a in ('Li', 'Be', 'B', 'C', 'N', 'O', 'F'):
        r = PM[a] * .24
        s.circle(x + r, 60, round(r, 1), '#bfdbfe', INK), s.t(x + r, 65, a), s.t(x + r, 114, PM[a], GREY, 12)
        x += 2 * r + 12
    s.t(200, 146, 'across a period: smaller', BLUE)
    x = 440
    for a in ('Li', 'Na', 'K'):
        r = PM[a] * .24
        s.circle(x + r, 60, round(r, 1), '#fecaca', INK), s.t(x + r, 65, a), s.t(x + r, 134, PM[a], GREY, 12)
        x += 2 * r + 12
    s.t(570, 160, 'down a group: bigger', RED), out(s, 'c03-size')
    s = S(680, 270, 'First ionisation energies')
    p = Plot(s, (50, 20, 580, 200), (0, 20.8), (0, 2500), (), (500, 1000, 1500, 2000), 'atomic number')
    q = [p.P(z, IE[SYMS[z - 1]]) for z in range(1, 21)]
    s.path('M ' + ' L '.join(f'{a:.1f} {b:.1f}' for a, b in q), BLUE, 2.4)
    for z, (a, b) in enumerate(q, 1):
        peak = SYMS[z - 1] in ('He', 'Ne', 'Ar', 'Be', 'N', 'H', 'Mg', 'P', 'F', 'Cl', 'C', 'Si', 'Ca')
        s.circle(a, b, 4, RED), s.t(a, b + (-9 if peak else 18), SYMS[z - 1], INK, 12)
    s.t(120, 28, 'kJ/mol', GREY, 13, 'start'), out(s, 'c03-ie')
    bars('c03-ex4', 'Four ionisation energies', [('first', 738, BLUE), ('second', 1451, BLUE), ('third', 7733, RED), ('fourth', 10540, RED)], W=600, left=90, unit=' kJ/mol', fmt='{:,.0f}')
    s = S(560, 260, 'Trends')
    ptable(s, 60, 40, 24, lambda z: '#f1f5f9', num=False, size=10), s.arr(500, 200, 180, 440, None, RED), s.t(270, 224, 'atoms get bigger', RED), s.arr(60, 24, 0, 430, None, BLUE), s.t(270, 14, 'electronegativity and ionisation energy rise', BLUE), out(s, 'c03-trends')
    s = S(520, 170, 'Four atoms in order')
    x = 20
    for a in ('Cl', 'Mg', 'Na', 'K'):
        r = PM[a] * .27
        s.circle(x + r, 72, round(r, 1), '#bbf7d0', INK), s.t(x + r, 78, a, INK, 16), s.t(x + r, 154, f'{PM[a]} pm', GREY, 13)
        x += 2 * r + 20
    out(s, 'c03-ex5')


# ------------------------------------------------------------------ 04 to 07: checks
UM = 1.66e-27


def cell(kind):
    """The atoms of a cubic cell and how much of each belongs to it, measured on a real lattice."""
    pts = {'sc': [(0, 0, 0)], 'bcc': [(0, 0, 0), (.5, .5, .5)], 'fcc': [(0, 0, 0), (.5, .5, 0), (.5, 0, .5), (0, .5, .5)]}[kind]
    lat = [(a + i, b + j, c + k) for a, b, c in pts for i, j, k in itertools.product(range(-2, 3), repeat=3)]
    n = sum(math.prod(.5 if q in (0, 1) else 1 for q in p) for p in lat if all(0 <= q <= 1 for q in p))
    d = sorted(math.dist(p, (0, 0, 0)) for p in lat)[1]
    return n, sum(abs(math.dist(p, (0, 0, 0)) - d) < 1e-9 for p in lat), d / 2


def check47():
    val = dict(H=1, C=4, N=5, O=6, S=6, Cl=7)
    assert sum(val[e] * n for e, n in count('CO2').items()) == 16 and sum(val[e] * n for e, n in count('SO4').items()) + 2 == 32
    said('chemistry/04-', '16', '+1', '0', '0.4', '1.4', '2.1', '32', '-1')
    assert (5 + 4 - 1) / 2 == (6 + 3 - 1) / 2 == (6 + 2) / 2 == 4
    said('chemistry/05-', '8', '4', '3', '109.5°')
    near(math.degrees(math.acos(-1 / 3)), 109.5, .03)
    assert cell('sc')[:2] == (1, 6) and cell('bcc')[:2] == (2, 8) and cell('fcc')[:2] == (4, 12)
    near(4 * 63.5 * UM / 3.61e-10 ** 3, 8960, 5), near(4 * 27 * UM / 4.05e-10 ** 3, 2700, 5), near(cell('bcc')[2] * 2.87, 1.24, .005), near(cell('fcc')[2] * 361, 128, .5)
    said('chemistry/06-', '2', '4', '8960 kg/m^3', '1.24 \\times 10^{-10} m', '12', '2700 kg/m^3', '128 pm')
    assert balance(['C3H8', 'O2'], ['CO2', 'H2O']) == (1, 5, 3, 4) and balance(['C2H6', 'O2'], ['CO2', 'H2O']) == (2, 7, 4, 6) and balance(['N2', 'H2'], ['NH3']) == (1, 3, 2) and balance(['Al', 'O2'], ['Al2O3']) == (4, 3, 2) and balance(['Mg', 'O2'], ['MgO']) == (2, 1, 2)
    near(90 / M('H2O'), 5), near(5 * 6.02, 30.1), near(250 / M('CaCO3') * M('CaO'), 140), near(2 * M('NH3'), 34), near(1.5 * M('H2'), 3), near(M('C2H4O2'), 60), near(.05 * M('NaOH'), 2), near(5.4 / 27 / 2 * M('Al2O3'), 10.2), near(56 * 2 / M('Fe2O3'), .7), near(M('NaCl'), 58.5), near(24 / 60, .4), near(4 / 60, .067, .001)
    said('chemistry/07-', '5.0 mol', '3.01 \\times 10^{24}', '140 g', '34 g', '3.0 g', '2', '2.0 g', '6', '0.25 mol', '10.2 g', '0.50 mol/dm^3')


# ------------------------------------------------------------------ 04
def pair(s, x, y, a, c=RED, c2=None):
    """Two dots across the direction a."""
    for d, k in ((-5, c), (5, c2 or c)):
        s.circle(*at(x, y, a + 90, d), 3.4, k)


def four():
    s = S(560, 90, 'Dot symbols')
    for i, (a, n) in enumerate((('Na', 1), ('C', 4), ('O', 6), ('Cl', 7), ('Ne', 8))):
        dots(s, 50 + 100 * i, 40, a, n, size=26)
    out(s, 'c04-dots')
    s = S(700, 210, 'Sodium gives to chlorine')
    atom(s, 95, 96, 'Na', [2, 8, 1]), atom(s, 265, 96, 'Cl', [2, 8, 7]), s.path('M 102 22 Q 180 -8 246 24', RED, 2.4), arrow(s, 236, 18, 248, 26, RED, 2.4), s.arr(350, 96, 0, 40, None, INK), atom(s, 455, 96, 'Na', [2, 8], val=BLUE, q='+'), atom(s, 600, 96, 'Cl', [2, 8, 8], q='−'), out(s, 'c04-ionic')
    s = S(560, 190, 'Magnesium chloride')
    dots(s, 90, 40, 'Cl', 7, GREEN, order='lbtr'), dots(s, 90, 90 + 5, 'Mg', 0), dots(s, 90, 150, 'Cl', 7, GREEN, order='lbtr')
    s.circle(116, 90, 3.4, RED), s.circle(116, 100, 3.4, RED), s.path('M 122 88 Q 150 70 118 44', RED, 2), arrow(s, 126, 50, 116, 42, RED, 2), s.path('M 122 102 Q 150 122 118 146', RED, 2), arrow(s, 126, 140, 116, 148, RED, 2), s.arr(190, 95, 0, 60, None, INK)
    s.t(330, 104, u('Mg^2+'), INK, 28)
    for y in (46, 150):
        s.t(446, y + 8, u('Cl^-'), INK, 28)
    out(s, 'c04-ex1')
    bars('c04-lattice', 'Melting points', [(u('NaCl'), 801, BLUE), (u('MgO'), 2852, RED)], W=560, left=80, unit=' °C')
    s = S(560, 200, 'A shared pair')
    for x, d in ((160, 1), (268, -1)):
        s.circle(x, 90, 62, 'none', '#94a3b8'), s.t(x - 8 * d, 98, 'Cl', INK, 24)
        c = RED if d == 1 else GREEN
        for a in (90, 180 if d == 1 else 0, 270):
            pair(s, *at(x, 90, a, 62), a, c)
    s.circle(214, 82, 4, RED), s.circle(214, 98, 4, GREEN), s.arr(214, 178, 90, 60, None, INK, w=2), s.t(214, 194, 'the shared pair'), s.t(400, 98, 'Cl–Cl', INK, 24), out(s, 'c04-covalent')

    def lewis(s, x, y, ctr, outs, lone, size=26, L=52):
        """Letters with lines for bonds and dots for lone pairs. outs: [(symbol, angle, order, [angles of its lone pairs])]."""
        s.t(x, y + size * .35, ctr, INK, size)
        for a in lone:
            pair(s, *at(x, y, a, 21), a)
        for e, a, o, lp in outs:
            bond(s, *at(x, y, a, 17), *at(x, y, a, L - 16), o)
            p = at(x, y, a, L)
            s.t(p[0], p[1] + size * .35, e, INK, size)
            for q in lp:
                pair(s, *at(*p, q, 21), q)
    s = S(700, 150, 'Steps for water')
    s.t(70, 56, '6 + 1 + 1', BLUE, 18), s.t(70, 82, '= 8', BLUE, 18), s.arr(130, 62, 0, 40, None, GREY), s.t(240, 71, 'H   O   H', INK, 24), s.arr(300, 62, 0, 34, None, GREY), lewis(s, 420, 62, 'O', [('H', 180, 1, []), ('H', 0, 1, [])], []), s.arr(492, 62, 0, 40, None, GREY), lewis(s, 610, 62, 'O', [('H', 180, 1, []), ('H', 0, 1, [])], [90, 270])
    for x, t in ((70, 'count'), (240, 'place'), (420, 'join: 4 used'), (610, 'lone pairs: 4 more')):
        s.t(x, 128, t, GREY, 13)
    out(s, 'c04-lewis')
    s = S(420, 110, 'Carbon dioxide')
    lewis(s, 190, 50, 'C', [('O', 180, 2, [120, 240]), ('O', 0, 2, [60, 300])], [], 30, 74), out(s, 'c04-ex2')
    s = S(600, 190, 'A dative bond')
    lewis(s, 90, 100, 'N', [('H', 180, 1, []), ('H', 0, 1, []), ('H', 270, 1, [])], [90]), s.t(180, 108, '+', INK, 24), s.t(226, 108, u('H^+'), INK, 26), s.arr(266, 100, 0, 50, None, INK), lewis(s, 430, 100, 'N', [('H', 180, 1, []), ('H', 0, 1, []), ('H', 270, 1, [])], []), s.arr(430, 82, 90, 30, None, RED), s.t(430, 44, 'H', INK, 26), s.path('M 358 26 L 348 26 L 348 178 L 358 178', INK, 2.4), s.path('M 502 26 L 512 26 L 512 178 L 502 178', INK, 2.4), s.t(524, 34, '+', INK, 20), out(s, 'c04-dative')
    s = S(620, 130, 'Formal charge')
    lewis(s, 130, 56, 'C', [('O', 180, 2, [120, 240]), ('O', 0, 2, [60, 300])], [], 30, 74), s.circle(204, 56, 34, 'none', BLUE), s.t(280, 40, 'V = 6 for a free oxygen', INK, 14, 'start'), s.t(280, 64, 'L = 4 in its lone pairs', RED, 14, 'start'), s.t(280, 88, 'B = 4 in its bonds: 6 − 4 − 2 = 0', BLUE, 14, 'start'), out(s, 'c04-formal')
    s = S(300, 200, 'Ammonium')
    lewis(s, 140, 96, 'N', [('H', a, 1, []) for a in (0, 90, 180, 270)], []), s.t(168, 78, '+1', RED, 17), s.t(224, 90, '0', BLUE, 15), out(s, 'c04-ex3')
    s = S(700, 190, 'From sharing to giving')
    for x, d, a, b, t in ((100, 0, 'Cl', 'Cl', 'equal'), (320, 14, 'H', 'Cl', 'polar'), (540, 40, 'Na', 'Cl', 'ionic')):
        ell(s, x + d, 70, 70 - d * .75, 36, '#bfdbfe')
        s.t(x - 36, 78, a, INK, 24), s.t(x + 38, 78, b, INK, 24), s.t(x, 130, t)
    s.t(284, 40, 'δ+', RED, 17), s.t(362, 32, 'δ−', BLUE, 17), s.t(510, 48, '+', RED, 20), s.t(590, 38, '−', BLUE, 22), s.arr(60, 156, 0, 540, None, GREY), s.t(330, 178, 'bigger difference of electronegativity', GREY, 13), out(s, 'c04-polar')
    s = S(620, 130, 'Three bonds on the scale')
    X = lambda v: 60 + v * 190  # noqa: E731
    for a, b, c in ((0, .4, '#bbf7d0'), (.4, 1.8, '#fde68a'), (1.8, 2.6, '#fecaca')):
        s.rect(X(a), 50, X(b) - X(a), 26, c)
    for v, t in ((.4, 'C–H 0.4'), (1.4, 'O–H 1.4'), (2.1, 'Na–Cl 2.1')):
        s.poly([(X(v), 50), (X(v) - 7, 36), (X(v) + 7, 36)], RED, RED), s.t(X(v), 28, t)
    s.t(X(.2), 98, 'non-polar', GREY, 13), s.t(X(1.1), 98, 'polar', GREY, 13), s.t(X(2.2), 98, 'ionic', GREY, 13), out(s, 'c04-ex4')
    s = S(480, 210, 'A sea of electrons')
    s.rect(30, 20, 400, 170, '#dbeafe', INK, 1.6)
    import random
    r = random.Random(5)
    for i in range(6):
        for j in range(3):
            s.circle(70 + 64 * i, 50 + 54 * j, 17, '#fca5a5', INK), s.t(70 + 64 * i, 56 + 54 * j, '+', INK, 18)
    for i in range(5):
        for j in range(3):
            s.circle(102 + 64 * i + r.uniform(-7, 7), 62 + 48 * j + r.uniform(-14, 14), 4, BLUE)
    out(s, 'c04-metal')
    s = S(620, 200, 'A crystal shatters')
    for x, sh, t in ((40, 0, 'before'), (320, 1, 'hit: + meets +')):
        for i in range(5):
            for j in range(4):
                p = (i + j) % 2
                xx = x + 40 * i + (40 if sh and j < 2 else 0)
                s.circle(xx + 18, 32 + 34 * j + (-8 if sh and j < 2 else 0), 15, '#fca5a5' if p else '#93c5fd', INK), s.t(xx + 18, 38 + 34 * j + (-8 if sh and j < 2 else 0), '+' if p else '−', INK, 16)
        s.t(x + 110, 180, t)
    s.arr(256, 48, 0, 50, None, RED), out(s, 'c04-shatter')
    s = S(560, 200, 'Two lamps')
    for x, t, on in ((130, 'X, melted', True), (390, 'Y, melted', False)):
        beaker(s, x - 50, 160, 100, 70, .7, '#fdba74' if on else '#e2e8f0', t)
        s.line(x - 24, 150, x - 24, 40, INK, 3), s.line(x + 24, 150, x + 24, 40, INK, 3), s.line(x - 24, 40, x - 14, 40, INK, 3), s.line(x + 24, 40, x + 14, 40, INK, 3), s.circle(x, 40, 14, '#fde047' if on else '#cbd5e1', INK)
        if on:
            for a in (30, 90, 150):
                s.line(*at(x, 40, a, 19), *at(x, 40, a, 29), ORANGE, 3)
    out(s, 'c04-ex5')
    s = S(260, 160, 'Ammonia')
    lewis(s, 120, 66, 'N', [('H', 180, 1, []), ('H', 0, 1, []), ('H', 270, 1, [])], [90]), out(s, 'c04-sketch')


# ------------------------------------------------------------------ 05
def shape(s, x, y, ctr, outs, lone=(), r=22, L=62, ang=None):
    """A molecule in space. outs: [(symbol, angle, order or 'w' or 'd')]."""
    for a in lone:
        e, f, g = at(x, y, a, 52), at(x, y, a + 32, 34), at(x, y, a - 32, 34)
        s.path(f'M {x} {y} Q {f[0]:.1f} {f[1]:.1f} {e[0]:.1f} {e[1]:.1f} Q {g[0]:.1f} {g[1]:.1f} {x} {y} Z', PURPLE, 1.6, '#e9d5ff')
        pair(s, *at(x, y, a, 38), a, PURPLE)
    for e, a, o in outs:
        bond(s, x, y, *at(x, y, a, L), o)
    for e, a, o in outs:
        ball(s, *at(x, y, a, L), e, r * .85)
    ball(s, x, y, ctr, r)
    if ang:
        a, b, t = ang
        s.arc(x, y, 40, a, b, RED), s.t(*[q + (5 if i else 0) for i, q in enumerate(at(x, y, (a + b) / 2, 60))], t, RED, 14)


TET = lambda e, o=1: [(e, 90, 1), (e, 200, 1), (e, 300, 'w'), (e, 340, 'd')]  # noqa: E731
PYR = lambda e: [(e, 205, 1), (e, 275, 'w'), (e, 335, 'd')]  # noqa: E731


def five():
    s = S(560, 160, 'Two shapes')
    shape(s, 120, 50, 'O', [('H', 218, 1), ('H', 322, 1)], ang=(218, 322, '')), shape(s, 380, 60, 'C', [('O', 180, 2), ('O', 0, 2)]), s.t(120, 146, 'water: bent'), s.t(380, 146, 'carbon dioxide: straight'), out(s, 'c05-why')
    s = S(620, 210, 'Balloons')
    for x, an, t in ((100, (0, 180), 'two'), (300, (90, 210, 330), 'three'), (500, (90, 200, 270, 340), 'four')):
        for i, a in enumerate(an):
            e, f, g = at(x, 92, a, 80), at(x, 92, a + 34, 74), at(x, 92, a - 34, 74)
            s.path(f'M {x} 92 Q {f[0]:.1f} {f[1]:.1f} {e[0]:.1f} {e[1]:.1f} Q {g[0]:.1f} {g[1]:.1f} {x} 92 Z', INK, 1.6, ('#fca5a5', '#93c5fd', '#bbf7d0', '#fde68a')[i])
        s.t(x, 200, t)
    out(s, 'c05-balloons')
    s = S(660, 200, 'Three arrangements')
    shape(s, 100, 90, 'Be', [('Cl', 0, 1), ('Cl', 180, 1)], ang=(0, 180, '180°')), shape(s, 320, 90, 'B', [('F', a, 1) for a in (90, 210, 330)], ang=(330, 450, '120°')), shape(s, 540, 90, 'C', TET('H'), ang=(90, 200, '109.5°'))
    for x, t in ((100, 'linear'), (320, 'trigonal planar'), (540, 'tetrahedral')):
        s.t(x, 194, t)
    out(s, 'c05-basic')
    s = S(660, 200, 'Lone pairs push')
    shape(s, 100, 90, 'C', TET('H'), ang=(90, 200, '109.5°')), shape(s, 320, 80, 'N', PYR('H'), (90,), ang=(205, 275, '107°')), shape(s, 540, 80, 'O', [('H', 218, 1), ('H', 322, 1)], (60, 120), ang=(218, 322, '104.5°'))
    for x, t in ((100, 'CH4'), (320, 'NH3'), (540, 'H2O')):
        s.t(x, 194, u(t), INK, 17)
    out(s, 'c05-lone')
    s = S(660, 200, 'Three shapes to predict')
    shape(s, 100, 90, 'B', [('F', a, 1) for a in (90, 210, 330)]), shape(s, 320, 80, 'P', PYR('Cl'), (90,)), shape(s, 540, 80, 'C', [('O', 180, 2), ('O', 0, 2)])
    for x, t in ((100, 'trigonal planar'), (320, 'trigonal pyramidal'), (540, 'linear')):
        s.t(x, 194, t)
    out(s, 'c05-ex1')
    chain('c05-count', 'Counting groups', [('V', 'valence electrons of the middle atom'), ('+ X', 'outer atoms that need one electron'), ('− q', 'the charge'), ('÷ 2', 'two electrons in each group')], W=720)
    s = S(520, 210, 'Two ions')
    shape(s, 110, 96, 'N', TET('H')), shape(s, 360, 86, 'O', PYR('H'), (90,)), s.t(178, 34, '+', INK, 20), s.t(424, 34, '+', INK, 20), s.t(110, 200, 'tetrahedral'), s.t(360, 200, 'trigonal pyramidal'), out(s, 'c05-ex2')
    s = S(560, 260, 'Carbon mixes its orbitals')
    for y, g, t in ((14, [('2s', [2]), ('2p', [1, 1, 0])], 'carbon at rest'), (94, [('2s', [1]), ('2p', [1, 1, 1])], 'one electron jumps')):
        orb(s, 60, y, g), s.t(240, y + 20, t, INK, 14, 'start')
    orb(s, 60, 180, [('', [1, 1, 1, 1])]), s.t(120, 232, u('four equal sp^3')), s.t(240, 200, 'mixed: four bonds', GREEN, 14, 'start'), out(s, 'c05-hybrid')
    s = S(660, 210, 'Three kinds of hybrids')
    for x, an, t in ((100, (90, 200, 290, 340), 'sp^3'), (320, (90, 210, 330), 'sp^2'), (540, (0, 180), 'sp')):
        for a in an:
            e, f, g = at(x, 90, a, 76), at(x, 90, a + 26, 56), at(x, 90, a - 26, 56)
            s.path(f'M {x} 90 Q {f[0]:.1f} {f[1]:.1f} {e[0]:.1f} {e[1]:.1f} Q {g[0]:.1f} {g[1]:.1f} {x} 90 Z', INK, 1.6, '#c4b5fd')
        ball(s, x, 90, 'C', 13), s.t(x, 200, u(t), INK, 18)
    out(s, 'c05-three')
    s = S(560, 220, 'Sigma and pi')

    def lobe(x, y, a, L, c):
        e, f, g = at(x, y, a, L), at(x, y, a + 38, L * .7), at(x, y, a - 38, L * .7)
        s.path(f'M {x} {y} Q {f[0]:.1f} {f[1]:.1f} {e[0]:.1f} {e[1]:.1f} Q {g[0]:.1f} {g[1]:.1f} {x} {y} Z', INK, 1.6, c)
    lobe(60, 90, 0, 78, '#93c5fd'), lobe(180, 90, 180, 78, '#93c5fd'), s.circle(60, 90, 5, INK), s.circle(180, 90, 5, INK), s.t(120, 180, 'head-on: σ', BLUE, 16)
    for x in (360, 430):
        for a in (90, 270):
            lobe(x, 90, a, 66, '#fca5a5')
        s.circle(x, 90, 5, INK)
    for y in (42, 138):
        s.line(372, y, 418, y, RED, 2.4, '4 4')
    s.line(366, 90, 424, 90, BLUE, 3), s.t(395, 180, 'side by side: π', RED, 16), out(s, 'c05-sigma')
    s = S(620, 190, 'Ethene and ethyne')
    A, B = (110, 80), (200, 80)
    bond(s, *A, *B, 2)
    for p, an in ((A, (120, 240)), (B, (60, 300))):
        for a in an:
            q = at(*p, a, 56)
            bond(s, *p, *q), ball(s, *q, 'H', 19)
        ball(s, *p, 'C', 19)
    s.arc(110, 80, 34, 120, 240, RED), s.t(66, 85, '120°', RED, 13, 'end')
    for a, b in ((370, 430), (520, 580)):
        bond(s, a, 80, b, 80)
    bond(s, 430, 80, 520, 80, 3), ball(s, 370, 80, 'H', 19), ball(s, 430, 80, 'C', 19), ball(s, 520, 80, 'C', 19), ball(s, 580, 80, 'H', 19), s.t(155, 172, 'ethene: flat'), s.t(475, 172, 'ethyne: straight'), out(s, 'c05-ethene')
    s = S(520, 200, 'Propene')
    struct(s, 60, 80, [('<H3C', 30, 40), ('CH', 130, 0), ('CH2', 230, 40)], [(0, 1), (1, 2, 2)], 24), s.t(84, 160, u('sp^3'), RED, 17), s.t(190, 50, u('sp^2'), BLUE, 17), s.t(296, 160, u('sp^2'), BLUE, 17), out(s, 'c05-ex3')
    s = S(560, 190, 'Polar or not')
    shape(s, 120, 76, 'C', [('O', 180, 2), ('O', 0, 2)]), s.arr(100, 40, 180, 50, None, RED), s.arr(140, 40, 0, 50, None, RED), s.t(120, 160, 'cancel: non-polar'), shape(s, 400, 60, 'O', [('H', 218, 1), ('H', 322, 1)]), s.arr(334, 88, 38, 40, None, RED), s.arr(466, 88, 142, 40, None, RED), s.arr(400, 36, 90, 32, None, BLUE, w=4), s.t(400, 160, 'add up: polar'), out(s, 'c05-polar')
    s = S(720, 210, 'Four molecules')
    shape(s, 90, 90, 'C', TET('Cl')), shape(s, 270, 80, 'N', PYR('H'), (90,)), shape(s, 440, 90, 'B', [('F', a, 1) for a in (90, 210, 330)]), shape(s, 620, 90, 'C', [('H', 90, 1), ('Cl', 200, 1), ('Cl', 300, 'w'), ('Cl', 340, 'd')])
    for x, t, k in ((90, 'non-polar', GREY), (270, 'polar', RED), (440, 'non-polar', GREY), (620, 'polar', RED)):
        s.t(x, 200, t, k)
    out(s, 'c05-ex4')


# ------------------------------------------------------------------ 06
def water(s, x, y, a=0, r=17, lab=False):
    """A water molecule whose hydrogens point towards a − 52 and a + 52. Gives back the places of the hydrogens."""
    h = [at(x, y, a + d, r * 1.35) for d in (-52, 52)]
    for p in h:
        ball(s, *p, 'H', r * .9, lab)
    ball(s, x, y, 'O', r, lab)
    return h


def cube(s, x, y, a, kind, r=9, d=.38, c='#fdba74'):
    """A cubic cell in a slanted view."""
    P = lambda i, j, k: (x + a * i + a * d * k, y - a * j - a * d * .7 * k)  # noqa: E731
    for i, j, k in itertools.product((0, 1), repeat=3):
        for q in ((1, j, k), (i, 1, k), (i, j, 1)):
            if (i, j, k) != q:
                s.line(*P(i, j, k), *P(*q), GREY, 1.6)
    for i, j, k in sorted(itertools.product((0, 1), repeat=3), key=lambda v: -v[2]):
        s.circle(*P(i, j, k), r, c, INK)
    if kind == 'bcc':
        s.circle(*P(.5, .5, .5), r, RED, INK)
    if kind == 'fcc':
        for f in ((.5, .5, 1), (.5, 1, .5), (.5, 0, .5), (0, .5, .5), (1, .5, .5), (.5, .5, 0)):
            s.circle(*P(*f), r, BLUE, INK)
    return P


def six():
    s = S(520, 170, 'Inside and between')
    water(s, 110, 80, 0, 26, True)
    water(s, 290, 80, 0, 26, True), s.line(140, 80, 262, 80, BLUE, 2.4, '4 6'), s.t(202, 66, 'weak', BLUE), s.t(330, 146, 'inside: strong', RED), out(s, 'c06-inside')
    s = S(520, 140, 'A dipole for a moment')
    for x in (120, 300):
        ell(s, x, 60, 70, 42, '#dbeafe', INK)
        ell(s, x + 24, 60, 40, 34, '#93c5fd'), s.circle(x, 60, 5, RED), s.t(x - 50, 66, 'δ+', RED, 17), s.t(x + 46, 66, 'δ−', BLUE, 17)
    s.line(194, 60, 226, 60, INK, 2.4, '4 5'), s.t(210, 128, 'δ− pulls δ+'), out(s, 'c06-london')
    s = S(620, 110, 'Polar molecules line up')
    for i in range(3):
        x = 70 + 180 * i
        mol(s, x, 44, [('H', 0, 0), ('Cl', 40, 0)], [(0, 1)], 21), s.t(x, 92, 'δ+', RED, 15), s.t(x + 42, 92, 'δ−', BLUE, 15)
        if i < 2:
            s.line(x + 68, 44, x + 162, 44, BLUE, 2.4, '4 6')
    out(s, 'c06-dipole')
    s = S(520, 180, 'A hydrogen bond')
    h = water(s, 110, 70, -52, 26, True)
    water(s, 310, 70, 0, 26, True), s.line(h[1][0] + 18, h[1][1], 282, 70, BLUE, 3, '4 6'), s.t(214, 54, 'hydrogen bond', BLUE), s.t(150, 104, 'δ+', RED, 16), s.t(296, 110, 'δ−', BLUE, 16), out(s, 'c06-hbond')
    s = S(560, 270, 'Boiling points of group 16')
    p = Plot(s, (70, 20, 400, 200), (1.7, 5.3), (-100, 130), (), (-100, -50, 0, 50, 100), ' ')
    v = ((2, 100, 'H2O'), (3, -60, 'H2S'), (4, -41, 'H2Se'), (5, -2, 'H2Te'))
    s.path('M ' + ' L '.join('%.1f %.1f' % p.P(a, b) for a, b, _ in v), BLUE, 2.4), s.line(*p.P(2, -75), *p.P(3, -60), GREY, 2, '5 5')
    for a, b, t in v:
        s.circle(*p.P(a, b), 5, RED), s.t(p.P(a, b)[0] + (12 if t == 'H2O' else 30 if t == 'H2S' else 0), p.P(a, b)[1] + (4 if t == 'H2O' else 10 if t == 'H2S' else -12), u(t), INK, 15, 'start' if t == 'H2O' else 'middle')
    s.t(p.P(2, 0)[0] + 6, p.P(2, -86)[1], '', GREY, 13, 'start'), s.t(p.P(3.05, 0)[0], p.P(2, -92)[1], 'dashed: without hydrogen bonds', GREY, 13, 'start'), s.t(20, 14, '°C', GREY, 13, 'start'), out(s, 'c06-water')
    s = S(640, 110, 'Three boiling points')
    X = lambda t: 60 + (t + 170) * 3.4  # noqa: E731
    s.line(X(-170), 60, X(-10), 60, INK, 2.4)
    for t, n, dy in ((-162, 'CH4', -16), (-33, 'NH3', 30), (-24, 'CH3Cl', -16)):
        s.circle(X(t), 60, 6, RED), s.t(X(t), 60 + dy, f'{u(n)}: −{-t} °C')
    out(s, 'c06-ex1')
    s = S(520, 190, 'Order and disorder')
    import random
    r = random.Random(8)
    for i in range(6):
        for j in range(5):
            s.circle(40 + 32 * i, 24 + 28 * j, 11, '#93c5fd', INK)
    done = []
    while len(done) < 24:
        q = (r.uniform(300, 470), r.uniform(20, 142))
        if all(math.dist(q, z) > 23.5 for z in done):
            done.append(q)
        elif r.random() < .0005:
            done = done[:-6]
    for q in done:
        s.circle(*q, 11, '#fdba74', INK)
    s.t(120, 176, 'a crystal'), s.t(385, 176, 'a glass'), out(s, 'c06-crystal')
    s = S(620, 230, 'Diamond and graphite')
    c = (120, 100)
    for a in (90, 200, 290, 340):
        q = at(*c, a, 58)
        s.line(*c, *q, INK, 3)
        for b in {90: (30, 150), 200: (160, 250), 290: (250, 330), 340: (20, 300)}[a]:
            z = at(*q, b, 34)
            s.line(*q, *z, GREY, 2), s.circle(*z, 7, '#94a3b8', INK)
        s.circle(*q, 11, COL['C'], INK)
    s.circle(*c, 13, RED, INK), s.t(120, 222, 'diamond: 4 bonds each')
    for k in range(3):
        y = 40 + 58 * k
        for i in range(5):
            x = 340 + 44 * i + 16 * (k % 2)
            pts = [(x, y), (x + 15, y - 9), (x + 30, y - 9), (x + 44, y), (x + 30, y + 9), (x + 15, y + 9)]
            s.poly(pts, 'none', INK, 2)
            for q in pts:
                s.circle(*q, 4, COL['C'], INK)
        if k < 2:
            s.line(440, y + 14, 440, y + 44, BLUE, 2, '4 5')
    s.t(460, 222, 'graphite: sheets that slide'), out(s, 'c06-kinds')
    columns('c06-ex2', 'Three solids', [('A: network', PURPLE, ['1710 °C', 'very hard', 'never conducts']), ('B: molecular', GREEN, ['114 °C', 'soft', 'never conducts']), ('C: metallic', ORANGE, ['1083 °C', 'bends', 'conducts as a solid'])], W=640, rh=34)
    s = S(660, 210, 'Three cells')
    for x, k in ((40, 'sc'), (250, 'bcc'), (460, 'fcc')):
        cube(s, x, 160, 100, k), s.t(x + 66, 196, {'sc': 'simple cubic', 'bcc': 'body-centred', 'fcc': 'face-centred'}[k])
    out(s, 'c06-cells')
    s = S(560, 190, 'Sharing atoms')
    for i in range(2):
        for j in range(2):
            s.rect(50 + 70 * i, 20 + 60 * j, 70, 60, '#f8fafc', INK, 1.6), s.rect(320 + 90 * i, 20, 90, 120, '#f8fafc', INK, 1.6) if j == 0 else None
    s.circle(120, 80, 18, '#fdba74', INK), s.circle(410, 80, 22, '#93c5fd', INK), s.line(410, 58, 410, 102, INK, 1.6), s.t(120, 166, 'corner: 4 here + 4 above = 8 cells'), s.t(410, 166, 'face: 2 cells'), out(s, 'c06-share')
    bars('c06-ex3', 'Atoms in a cell', [('simple cubic', cell('sc')[0], GREY), ('body-centred', cell('bcc')[0], RED), ('face-centred', cell('fcc')[0], BLUE)], W=560, left=130)
    s = S(420, 230, 'A copper cell')
    cube(s, 60, 180, 120, 'fcc', 13), s.dim(60, 206, 180, 206, '361 pm', 16), s.t(260, 120, '4 atoms of 63.5 u', INK, 14, 'start'), out(s, 'c06-ex4')
    s = S(460, 230, 'Along the diagonal')
    a = 120
    w, h = a * math.sqrt(2), a
    r = math.sqrt(3) * a / 4
    s.add(f'<clipPath id="k1"><rect x="60" y="40" width="{w:.1f}" height="{h}"/></clipPath><g clip-path="url(#k1)">')
    for p in ((60, 40), (60 + w, 40), (60, 40 + h), (60 + w, 40 + h)):
        s.circle(*p, round(r, 1), '#fdba74', INK)
    s.circle(60 + w / 2, 40 + h / 2, round(r, 1), '#fca5a5', INK), s.add('</g>'), s.rect(60, 40, w, h, 'none', INK, 2), s.line(60, 40 + h, 60 + w, 40, BLUE, 3), s.t(250, 84, '4r = √3 a', BLUE, 17, 'start'), s.t(46, 105, 'a', INK, 16), s.t(60 + w / 2, 184, '√2 a', INK, 16), out(s, 'c06-ex5')


# ------------------------------------------------------------------ 07
H2M = ([('H', -9, 0), ('H', 9, 0)], [])


def seven():
    s = S(560, 140, 'Water forms')
    mol(s, 60, 36, *H2M, r=18), mol(s, 60, 84, *H2M, r=18), s.t(110, 66, '+', INK, 22), mol(s, 166, 60, *O2M, r=18), s.arr(220, 60, 0, 60, None, INK), mol(s, 350, 52, *WATERM, r=18), mol(s, 440, 52, *WATERM, r=18), s.t(110, 128, '4 H, 2 O', BLUE), s.t(395, 128, '4 H, 2 O', BLUE), out(s, 'c07-equation')
    chain('c07-steps', 'Balancing', ['write the formulas', 'count each element', 'numbers in front', 'no halves', 'count again'], W=720, h=64)

    def tally(n, rows_):
        columns(n, 'Counting atoms', [('element', GREY, [r[0] for r in rows_]), ('left', BLUE, [r[1] for r in rows_]), ('right', GREEN, [r[2] for r in rows_])], W=560, rh=32)
    tally('c07-ex1', [('C', '3', '3'), ('H', '8', '4 × 2 = 8'), ('O', '5 × 2 = 10', '3 × 2 + 4 = 10')])
    s = S(620, 180, 'One mole of three things')
    for x, t, g, c, h in ((90, 'carbon', '12 g', '#475569', 26), (300, 'water', '18 g', WATER, 40), (510, 'salt', '58.5 g', '#f1f5f9', 56)):
        beaker(s, x - 45, 130, 90, 86, h / 86, c, t), s.t(x, 34, g, RED, 18)
    out(s, 'c07-mole')
    s = S(520, 150, 'A cup of water')
    beaker(s, 50, 120, 90, 90, .7, WATER, '90 g'), s.arr(160, 80, 0, 50, '÷ 18', GREY), s.t(300, 86, '5.0 mol', BLUE, 18), s.arr(350, 80, 0, 40, None, GREY), s.t(410, 86, '3.01 × 10²⁴', RED, 18, 'start'), out(s, 'c07-ex2')
    chain('c07-bridge', 'The bridge', [('grams of A', 'divide by M'), ('moles of A', 'use the equation'), ('moles of B', 'multiply by M'), ('grams of B', 'the answer')], W=720), chain('c07-ex3', 'Limestone to quicklime', [('250 g', 'limestone'), ('2.5 mol', 'limestone'), ('2.5 mol', 'quicklime'), ('140 g', 'quicklime')], W=720)
    s = S(640, 160, 'Sandwiches')
    for i in range(10):
        s.rect(30 + 26 * (i % 5), 26 + 40 * (i // 5), 22, 30, '#fcd34d' if i < 6 else '#fef3c7', '#92400e', 1.6)
    for i in range(3):
        s.add(f'<ellipse cx="{200 + 40 * i}" cy="62" rx="16" ry="12" fill="#ffffff" stroke="{INK}"/>'), s.circle(200 + 40 * i, 62, 6, '#f59e0b')
    s.arr(320, 62, 0, 50, None, INK)
    for i in range(3):
        x = 400 + 60 * i
        s.rect(x, 40, 44, 12, '#fcd34d', '#92400e', 1.4), s.rect(x, 52, 44, 8, '#ffffff', INK, 1), s.rect(x, 60, 44, 12, '#fcd34d', '#92400e', 1.4)
    s.t(92, 128, '10 slices, 4 left'), s.t(240, 128, '3 eggs: the limit', RED), s.t(484, 128, '3 sandwiches', GREEN), out(s, 'c07-limit')
    s = S(620, 170, 'Making ammonia')
    for x, a, b, t in ((40, 1, 0, 'nitrogen'), (230, 4.5, 1.5, 'hydrogen')):
        s.rect(x, 130 - 24 * a, 60, 24 * a, '#bfdbfe', INK, 1.6)
        if b:
            s.rect(x, 130 - 24 * a, 60, 24 * b, '#fecaca', RED, 1.6), s.t(x + 70, 130 - 24 * 3.7, '1.5 mol left', RED, 14, 'start')
        s.t(x + 30, 152, t), s.t(x + 70, 122, f'{a - b:.1f} mol used', BLUE, 14, 'start')
    s.arr(400, 90, 0, 36, None, INK), s.rect(470, 130 - 48, 60, 48, '#bbf7d0', INK, 1.6), s.t(500, 152, 'ammonia'), s.t(540, 110, '2.0 mol', GREEN, 14, 'start'), out(s, 'c07-ex4')
    bars('c07-yield', 'Yield', [('promised', 34, GREY), ('what you got', 27.2, GREEN, '27.2 g: 80%')], W=600, left=130, unit=' g')
    chain('c07-empirical', 'Glucose', [('molecular formula', u('C6H12O6')), ('divide by 6', '6 : 12 : 6 = 1 : 2 : 1'), ('empirical formula', u('CH2O'))], W=640)
    columns('c07-ex5', 'Three steps', [('C', GREY, ['40.0 g', '3.33 mol', '1']), ('H', BLUE, ['6.7 g', '6.7 mol', '2']), ('O', RED, ['53.3 g', '3.33 mol', '1'])], W=520, rh=32)
    s = S(560, 190, 'Diluting')
    import random
    r = random.Random(3)
    for x, w, h, t in ((60, 80, 60, 'c = 2, V = 1'), (300, 120, 80, 'c = 1, V = 2')):
        beaker(s, x, 150, w, 120, h / 120, '#dbeafe', t)
        n = 0
        while n < 12:
            n += 1
            s.circle(r.uniform(x + 8, x + w - 8), r.uniform(150 - h + 8, 142), 4.4, RED)
    s.arr(180, 110, 0, 80, 'add water', BLUE, 14), out(s, 'c07-conc')
    s = S(460, 190, 'Making a solution')
    s.t(90, 90, '2.0 g NaOH', RED, 17), s.arr(140, 84, 0, 50, None, GREY), flask(s, 280, 150, 120, 130, .72, WATER, '0.20 mol/dm³'), s.t(346, 90, 'up to 250 cm³', INK, 14, 'start'), out(s, 'c07-ex6')


if __name__ == '__main__':
    check13(), check47()
    for f in (one, two, three, four, five, six, seven):
        f()
    seen()
