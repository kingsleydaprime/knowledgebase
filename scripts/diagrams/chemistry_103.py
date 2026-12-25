"""Check the numbers and names in chemistry lessons 15 to 20, then draw their pictures.

    python3 scripts/diagrams/chemistry_103.py

Run from the vault root. A name is checked by building the molecular formula from the name's own parts and comparing it with the
atoms counted in the drawn formula. Output: chemistry/images/c15-*.svg to c20-*.svg.
"""
import itertools
import math
import os
import random
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from chem_kit import (BLUE, COL, GREEN, GREY, INK, ORANGE, PURPLE, RED, WATER, Plot, S, arrow, at, ball, bars, beaker, bond, chain,  # noqa: E402
                      columns, ell, flame, flask, gas, levels, mol, near, orb, out, place, ptable, ring, row, said, seen, struct, u)
from chemistry_101 import CO2M, M, config, count  # noqa: E402,F401

lg, sqrt, exp, pi = math.log10, math.sqrt, math.exp, math.pi
NA = 6.02e23


def atoms(f):
    """Atoms in a condensed formula with bonds, e.g. CH3-CH(CH3)-CHO."""
    return count(re.sub(r'[-=#]', '', f))


STEM = dict(meth=1, eth=2, prop=3, but=4, pent=5, hex=6, hept=7, oct=8, non=9, dec=10)


def named(name):
    """The molecular formula that a name asks for."""
    n = re.sub(r'[\d,]+', '', name).replace('-', '')
    c = h = o = x = 0
    for p, k in (('di', 2), ('tri', 3), ('', 1)):
        for g, a in (('methyl', 1), ('ethyl', 2)):
            if p + g in n:
                n, c = n.replace(p + g, ''), c + a * k
        if p + 'chloro' in n:
            n, x = n.replace(p + 'chloro', ''), x + k
    s = next(t for t in sorted(STEM, key=len, reverse=True) if n.startswith(t))
    c, end = c + STEM[s], n[len(s):]
    du = end.startswith('en') + 2 * end.startswith('yn')
    if end.endswith('oicacid'):
        o, du = 2, du + 1
    elif end.endswith(('one', 'al')):
        o, du = 1, du + 1
    elif end.endswith('ol'):
        o = 1
    return {k: v for k, v in dict(C=c, H=2 * c + 2 - 2 * du - x, O=o, Cl=x).items() if v}


def buck():
    """The 60 corners of a truncated icosahedron and its edges."""
    f = (1 + sqrt(5)) / 2
    p = set()
    for a in ((0, 1, 3 * f), (1, 2 + f, 2 * f), (f, 2, 2 * f + 1)):
        for sg in itertools.product((1, -1), repeat=3):
            v = [q * z for q, z in zip(a, sg)]
            for i in range(3):
                p.add(tuple(round(v[(i + j) % 3], 6) + 0. for j in range(3)))
    p = sorted(p)
    return p, [(i, j) for i, j in itertools.combinations(range(len(p)), 2) if abs(math.dist(p[i], p[j]) - 2) < 1e-3]


def checks():
    near(4.6 / 23 / 2 * 22.4, 2.24), near(3.9 / (2 * 1.12 / 22.4), 39), near(25 * 56 / 100, 14), near(.7 / .1, 7)
    said('chemistry/15-', '2.24 dm^3', '39 g/mol', '14 t', '+4', '+2', '1.12 dm^3', '7.0 g/mol', '4.4')
    mu = lambda n: sqrt(n * (n + 2))  # noqa: E731
    d = 6.63e-34 * 3e8 / 510e-9
    near(d, 3.9e-19, 1e-21), near(d * NA / 1000, 235, 1), near(mu(5), 5.92, .005), near(mu(1), 1.73, .003), near(mu(3), 3.87, .005), near(mu(4), 4.9, .002), near(mu(2), 2.83, .002)
    said('chemistry/16-', '+2', '+3', '3.9 \\times 10^{-19} J', '235 kJ/mol', '5.92 BM', '1.73 BM', '4.90 BM', '2')
    p, e = buck()
    assert len(p) == 60 and len(e) == 90 and len(e) - 60 + 2 == 32
    near(7.2e-3 / 720 * NA, 6.02e18, 1e15), near(6 * 1e6, 6e6)
    v = 4 / 3 * pi * 2.5e-7 ** 3
    near(v, 6.54e-20, 1e-22), near(19.3 * v / 197 * NA, 3860, 5), near(70 * 3 / 2, 105)
    said('chemistry/17-', '60 g/mol', '14', '90', '6.02 \\times 10^{18}', '6.0 \\times 10^{6} cm^2', '3860', '70', '105', '0.60 m^2')
    for f, n in (('CH3-CH(CH3)-CH2-CH2-CH3', '2-methylpentane'), ('CH3-CH(CH3)-CH(C2H5)-CH2-CH3', '3-ethyl-2-methylpentane'), ('CH3-CH=CH-CH(CH3)-CH3', '4-methylpent-2-ene'),
                 ('CH3-CH(CH3)-CH(OH)-CH3', '3-methylbutan-2-ol'), ('CH3-CH2-CO-CH3', 'butan-2-one'), ('CH2Cl-CH2-COOH', '3-chloropropanoicacid'), ('HOCH2-CH(CH3)-CH(CH3)-CH3', '2,3-dimethylbutan-1-ol'),
                 ('CH3-CH2-CH(CH3)-CH2-CH2-OH', '3-methylpentan-1-ol'), ('CH3-C(CH3)2-CH2-CH3', '2,2-dimethylbutane'), ('CH3-CH(CH3)-CH2-COOH', '3-methylbutanoicacid'), ('CH3-CH2-CH2-CHO', 'butanal'), ('CH3-CH2-CO-CH2-CH3', 'pentan-3-one')):
        assert dict(atoms(f)) == named(n), (n, dict(atoms(f)), named(n))
    near(10 ** (4.76 - 2.87), 78, .5), near(10 ** (4.76 - 3.75), 10, .3)
    said('chemistry/19-', '78', '10^6', '10')
    near(100 / 300, .33, .004), near((100 / 200) ** 2, .25), near(5.6 / 8, .7)
    n = dict(C=.88 / 44, H=2 * .54 / 18)
    near((.46 - 12 * n['C'] - n['H']) / 16, .01)
    said('chemistry/20-', '0.33', '0.25', '0.70', '4', '1', '0.60', '5')


# ------------------------------------------------------------------ 15
def fifteen():
    s = S(640, 150, 'The alkali metals')
    x = 40
    for e, r, z in (('Li', 152, 3), ('Na', 186, 11), ('K', 227, 19), ('Rb', 248, 37), ('Cs', 265, 55)):
        k = r * .2
        x += k
        s.circle(x, 66, k, '#d8b4fe', INK), s.circle(x + k * .78, 66 - k * .4, 4.5, RED), s.t(x, 72, e, INK, 18), s.t(x, 138, f'{r} pm', GREY, 13)
        x += k + 24
    out(s, 'c15-ia')
    s = S(560, 260, 'Falling down the group')
    p = Plot(s, (60, 20, 380, 190), (-.3, 4.3), (0, 600), (), (200, 400), ' ')
    for v, c, t in (((520, 496, 419, 403, 376), RED, 'kJ/mol'), ((181, 98, 63, 39, 28), BLUE, 'melts at, °C')):
        q = [p.P(i, a) for i, a in enumerate(v)]
        s.path('M ' + ' L '.join(f'{a:.1f} {b:.1f}' for a, b in q), c, 3), [s.circle(*a, 4.5, c) for a in q], s.t(q[-1][0] + 12, q[-1][1] + 5, t, c, 14, 'start')
    for i, e in enumerate(('Li', 'Na', 'K', 'Rb', 'Cs')):
        s.t(p.P(i, 0)[0], p.P(0, 0)[1] + 20, e)
    out(s, 'c15-trend')
    s = S(520, 170, 'Flame colours')
    for x, c, t in ((90, '#dc2626', 'lithium'), (250, '#facc15', 'sodium'), (410, '#c084fc', 'potassium')):
        s.path(f'M {x} 130 Q {x - 40} 90 {x} 20 Q {x + 40} 90 {x} 130 Z', INK, 1.6, c), s.rect(x - 9, 130, 18, 10, GREY), s.t(x, 162, t)
    out(s, 'c15-flames')
    s = S(560, 130, 'Two for one')
    ball(s, 60, 56, 'Na', 24), ball(s, 120, 56, 'Na', 24), s.arr(164, 56, 0, 80, None, INK), mol(s, 300, 56, [('H', -11, 0), ('H', 11, 0)], r=22), s.t(90, 112, '0.20 mol'), s.t(300, 112, '0.10 mol'), s.t(360, 62, '2.24 dm³', RED, 17, 'start'), out(s, 'c15-ex1')
    chain('c15-ex2', 'Back to the metal', [('gas', '1.12 dm³'), (u('H2'), '0.050 mol'), ('metal', '0.10 mol'), ('molar mass', '39 g/mol: K')], W=700)
    s = S(600, 200, 'Group IIA in water')
    for x, e, n, t in ((50, 'Mg', 0, 'cold: nothing'), (230, 'Ca', 7, 'bubbles'), (410, 'Ba', 16, 'many bubbles')):
        beaker(s, x, 160, 120, 110, .8, WATER, t), s.rect(x + 38, 128, 44, 26, COL.get(e, '#a8a29e'), INK, 1.4), s.t(x + 60, 147, e, INK, 15)
        r = random.Random(n)
        for _ in range(n):
            s.circle(x + 14 + r.random() * 92, 80 + r.random() * 40, 4, '#ffffff', BLUE)
    out(s, 'c15-iia')
    bars('c15-carbonates', 'Where the carbonates break up', [(u('MgCO3'), 540, BLUE), (u('CaCO3'), 900, GREEN), (u('SrCO3'), 1290, ORANGE), (u('BaCO3'), 1360, RED)], W=560, left=80, unit=' °C')
    s = S(520, 120, 'The kiln')
    s.rect(30, 30, 400, 34, '#d6d3d1', INK, 1.6), s.t(230, 53, u('CaCO3') + ': 25 t'), s.rect(30, 72, 224, 34, '#ffffff', INK, 1.6), s.t(142, 95, 'CaO: 14 t'), s.rect(254, 72, 176, 34, '#fecaca', INK, 1.6), s.t(342, 95, u('CO2') + ': 11 t'), out(s, 'c15-ex3')
    s = S(520, 200, 'Soft and hard')
    for x, t, n in ((60, 'soft: foam', 26), (300, 'hard: scum', 0)):
        beaker(s, x, 170, 140, 90, .8, WATER, t)
        r = random.Random(3)
        for i in range(n):
            s.circle(x + 14 + r.random() * 112, 94 - r.random() * 34, 6 + r.random() * 6, '#ffffff', BLUE)
        if not n:
            s.path(f'M {x + 2} 98 Q {x + 35} 90 {x + 70} 98 T {x + 138} 98 L {x + 138} 106 L {x + 2} 106 Z', '#78716c', 1.4, '#a8a29e')
    out(s, 'c15-hard')
    columns('c15-iva', 'From non-metal to metal', [('C', GREY, ['non-metal', u('CO2') + ': acidic']), ('Si', BLUE, ['metalloid', u('SiO2') + ': acidic']), ('Ge', BLUE, ['metalloid', u('GeO2') + ': between']), ('Sn', ORANGE, ['metal', u('SnO2') + ': both']), ('Pb', ORANGE, ['metal', 'PbO: both'])], W=720, rh=32)
    s = S(560, 160, 'Which number is best')
    for i, (e, a) in enumerate((('C', 1.), ('Si', 1.), ('Ge', .85), ('Sn', .6), ('Pb', .15))):
        x = 50 + 90 * i
        s.rect(x, 20, 50, 90 * a, BLUE), s.rect(x, 20 + 90 * a, 50, 90 * (1 - a), ORANGE), s.rect(x, 20, 50, 90, 'none', INK, 1.4), s.t(x + 25, 134, e)
    s.t(500, 44, '+4', BLUE, 18, 'start'), s.t(500, 100, '+2', ORANGE, 18, 'start'), out(s, 'c15-inert')
    s = S(560, 230, 'A molecule and a network')
    mol(s, 90, 100, *CO2M, r=20), s.t(90, 214, u('CO2') + ': a small molecule')
    for i, j in itertools.product(range(4), range(3)):
        x, y = 280 + 64 * i, 40 + 64 * j
        if i < 3:
            bond(s, x, y, x + 64, y), ball(s, x + 32, y, 'O', 11, lab=False)
        if j < 2:
            bond(s, x, y, x, y + 64), ball(s, x, y + 32, 'O', 11, lab=False)
        s.circle(x, y, 13, '#fde68a', INK), s.t(x, y + 5, 'Si', INK, 12)
    s.t(376, 214, u('SiO2') + ': a network'), out(s, 'c15-oxides')
    s = S(460, 170, 'Lead down, tin up')
    s.line(40, 40, 420, 40, GREY, 1.6, '5 5'), s.line(40, 130, 420, 130, GREY, 1.6, '5 5'), s.t(26, 46, '+4', INK, 17), s.t(26, 136, '+2', INK, 17), s.arr(140, 48, 270, 74, None, RED), s.t(156, 92, 'lead takes electrons', RED, 14, 'start'), s.arr(330, 124, 90, 74, None, BLUE), s.t(344, 74, 'tin gives', BLUE, 14, 'start'), out(s, 'c15-ex4')


# ------------------------------------------------------------------ 16
DS = (('Sc', 21), ('Ti', 22), ('V', 23), ('Cr', 24), ('Mn', 25), ('Fe', 26), ('Co', 27), ('Ni', 28), ('Cu', 29), ('Zn', 30))


def octa(s, x, y, lab, m, r=76, c='#fde68a', size=17):
    """A metal with six ligands."""
    for a, o in ((90, 1), (270, 1), (200, 'w'), (340, 'w'), (25, 'd'), (155, 'd')):
        q = at(x, y, a, r)
        bond(s, *at(x, y, a, 17), *at(x, y, a, r - 24), o), s.t(q[0], q[1] + 6, lab, BLUE, size)
    s.circle(x, y, 18, c, INK), s.t(x, y + 5, m, INK, 14)


def boxes(s, x, y, ns, d=30, gap=6, c=INK):
    for i, n in enumerate(ns):
        a = x + i * (d + gap)
        s.rect(a, y, d, d, '#ffffff', INK, 1.8)
        if n:
            arrow(s, a + d * .35, y + d - 5, a + d * .35, y + 5, BLUE, 2.2)
        if n > 1:
            arrow(s, a + d * .68, y + 5, a + d * .68, y + d - 5, RED, 2.2)


def sixteen():
    s = S(640, 110, 'The d block')
    for i, (e, z) in enumerate(DS):
        s.rect(20 + 58 * i, 24, 54, 50, '#e2e8f0' if e in ('Sc', 'Zn') else '#fed7aa', INK, 1.6), s.t(47 + 58 * i, 56, e, INK, 18), s.t(29 + 58 * i, 37, str(z), GREY, 10)
    s.t(47, 98, 'd is empty', GREY, 13), s.t(569, 98, 'd is full', GREY, 13), s.t(308, 98, 'transition metals', ORANGE), out(s, 'c16-block')
    columns('c16-habits', 'Six habits', [('looks', BLUE, ['hard and dense', 'coloured compounds']), ('electrons', RED, ['many charges', 'some are magnetic']), ('company', GREEN, ['make complexes', 'good catalysts'])], W=620, rh=34)
    s = S(460, 170, 'd electrons')
    for j, (t, v) in enumerate((('Cr^3+', (1, 1, 1, 0, 0)), ('Mn^2+', (1, 1, 1, 1, 1)), ('Cu^2+', (2, 2, 2, 2, 1)))):
        s.t(80, 42 + 46 * j, u(t), INK, 18, 'end'), boxes(s, 110, 20 + 46 * j, v), s.t(310, 42 + 46 * j, u(f'3d^{sum(v)}'), RED, 18, 'start')
    out(s, 'c16-ex1')
    s = S(640, 250, 'Oxidation numbers')
    st = dict(Sc=(3,), Ti=(2, 3, 4), V=(2, 3, 4, 5), Cr=(2, 3, 6), Mn=(2, 3, 4, 6, 7), Fe=(2, 3), Co=(2, 3), Ni=(2,), Cu=(1, 2), Zn=(2,))
    for v in range(1, 8):
        s.t(30, 215 - 27 * v, f'+{v}', GREY, 13), s.line(46, 210 - 27 * v, 620, 210 - 27 * v, '#e2e8f0', 1)
    for i, (e, z) in enumerate(DS):
        s.t(76 + 57 * i, 232, e)
        for v in st[e]:
            s.circle(76 + 57 * i, 210 - 27 * v, 8, RED if (e, v) in (('Mn', 7), ('Cr', 6)) else BLUE)
    out(s, 'c16-states')
    s = S(560, 220, 'Two shapes')
    octa(s, 120, 94, u('H2O'), 'Fe'), s.t(120, 208, 'octahedron: 6 bonds')
    for a, o in ((90, 1), (200, 1), (300, 'w'), (345, 'd')):
        q = at(400, 88, a, 62)
        bond(s, *at(400, 88, a, 17), *at(400, 88, a, 48), o), s.t(q[0], q[1] + 6, 'Cl', GREEN, 17)
    s.circle(400, 88, 18, '#c4b5fd', INK), s.t(400, 93, 'Co', INK, 14), s.t(400, 208, 'tetrahedron: 4 bonds'), out(s, 'c16-complex')
    s = S(560, 150, 'Adding up')
    for y, a, b, t in ((40, 'Fe: +2', '6 cyanide: −6', '= −4'), (100, 'Co: +3', '2 chloride: −2', '= +1')):
        s.rect(30, y - 22, 110, 38, '#fed7aa', INK, 1.4), s.t(85, y + 4, a), s.t(160, y + 5, '+', INK, 20), s.rect(180, y - 22, 170, 38, '#bbf7d0', INK, 1.4), s.t(265, y + 4, b), s.t(372, y + 5, t, RED, 18, 'start')
    out(s, 'c16-ex2')
    s = S(600, 110, 'The parts of a name')
    x = 30
    for t, w, c, n in (('hexa', 70, '#fde68a', 'how many'), ('cyanido', 110, '#bbf7d0', 'the ligand'), ('ferrate', 100, '#fed7aa', 'the metal, −'), ('(II)', 60, '#fecaca', '+2')):
        s.rect(x, 20, w, 40, c, INK, 1.4), s.t(x + w / 2, 46, t, INK, 18), s.t(x + w / 2, 84, n, GREY, 13)
        x += w + 10
    out(s, 'c16-name')
    columns('c16-ex3', 'Three names', [(u('[Cu(H2O)6]^2+'), BLUE, ['hexaaquacopper(II)']), (u('[Co(NH3)4Cl2]^+'), GREEN, ['tetraamminedichloridocobalt(III)']), (u('[Fe(CN)6]^4-'), ORANGE, ['hexacyanidoferrate(II)'])], W=780, rh=36)

    def split(s, x, y, gap, lo, hi, w=34):
        for i in range(3):
            s.line(x + i * w, y + gap / 2, x + i * w + w - 8, y + gap / 2, INK, 3)
        for i in range(2):
            s.line(x + w * .5 + i * w, y - gap / 2, x + w * .5 + i * w + w - 8, y - gap / 2, INK, 3)
        for n, (v, yy, xx) in enumerate(((lo, y + gap / 2, x), (hi, y - gap / 2, x + w * .5))):
            for i, k in enumerate(v):
                if k:
                    arrow(s, xx + i * w + 8, yy + 13, xx + i * w + 8, yy - 13, BLUE, 2.2)
                if k > 1:
                    arrow(s, xx + i * w + 18, yy - 13, xx + i * w + 18, yy + 13, RED, 2.2)
    s = S(600, 220, 'The d orbitals split')
    for i in range(5):
        s.line(30 + 34 * i, 110, 56 + 34 * i, 110, INK, 3)
    s.t(112, 146, 'free ion'), s.arr(215, 110, 0, 50, None, GREY), split(s, 300, 110, 100, (0, 0, 0), (0, 0)), s.dim(430, 160, 430, 60, 'Δ', 14), arrow(s, 340, 154, 340, 66, RED, 2.6), s.path('M 214 190 q 8 -10 16 0 q 8 10 16 0 q 8 -10 16 0 q 8 10 16 0 q 8 -10 16 0', GREEN, 2.6), arrow(s, 290, 186, 318, 170, GREEN, 2.4), s.t(214, 214, 'light', GREEN, 14), s.t(362, 200, 'with six ligands'), out(s, 'c16-split')
    s = S(560, 210, 'High spin and low spin')
    split(s, 60, 90, 44, (2, 1, 1), (1, 1)), split(s, 340, 90, 120, (2, 2, 2), (0, 0)), s.t(110, 196, u('H2O') + ': 4 single'), s.t(390, 196, u('CN^-') + ': none'), out(s, 'c16-spin')
    s = S(600, 120, 'What is taken and what is left')
    cs = ('#7c3aed', '#4f46e5', '#0ea5e9', '#10b981', '#84cc16', '#facc15', '#f97316', '#dc2626')
    for i, c in enumerate(cs):
        s.rect(30 + 40 * i, 30, 40, 40, c if i not in (3, 4) else '#ffffff', INK, 1)
    s.t(190, 24, '510 nm is gone', GREEN, 14), s.arr(364, 50, 0, 60, None, INK), s.circle(470, 50, 28, '#a855f7', INK), s.t(470, 104, 'you see purple'), out(s, 'c16-ex4')
    bars('c16-magnet', 'Moments', [(f'{n} single', sqrt(n * (n + 2)), c, f'{sqrt(n * (n + 2)):.2f} BM') for n, c in zip(range(1, 6), (GREY, BLUE, GREEN, ORANGE, RED))], W=520, left=80)
    s = S(460, 130, 'Five and one')
    s.t(80, 42, u('Mn^2+'), INK, 18, 'end'), boxes(s, 110, 20, (1,) * 5), s.t(310, 42, '5.92 BM', RED, 17, 'start'), s.t(80, 92, u('Cu^2+'), INK, 18, 'end'), boxes(s, 110, 70, (2, 2, 2, 2, 1)), s.t(310, 92, '1.73 BM', RED, 17, 'start'), out(s, 'c16-ex5')
    s = S(560, 190, 'On the surface')
    for i, j in itertools.product(range(13), range(2)):
        s.circle(40 + 36 * i + 18 * j, 130 + 30 * j, 18, '#cbd5e1', INK)
    mol(s, 90, 60, [('N', -14, 0), ('N', 14, 0)], r=18), s.arr(110, 78, -40, 34, None, RED, w=2)
    for x in (190, 230):
        ball(s, x, 96, 'N', 16)
    for x in (282, 318):
        ball(s, x, 98, 'H', 16)
    mol(s, 430, 40, [('N', 0, 0), ('H', -22, 10), ('H', 22, 10), ('H', 0, 25)], [(0, 1), (0, 2), (0, 3)], 17), s.arr(350, 90, 35, 46, None, RED, w=2), out(s, 'c16-catalyst')


# ------------------------------------------------------------------ 17
def seventeen():
    columns('c17-what', 'Carbon everywhere', [('you eat', GREEN, ['garri: starch', 'palm oil: fat', 'beans: protein']), ('you wear', BLUE, ['cotton', 'nylon', 'leather']), ('you use', ORANGE, ['petrol', 'plastic', 'paracetamol'])], W=600, rh=32)
    s = S(560, 160, 'Urea')
    s.t(100, 80, u('NH4OCN'), INK, 24), s.arr(180, 72, 0, 90, None, INK), s.t(225, 58, 'heat', RED, 14), struct(s, 390, 100, [('C', 0, 0), ('O', 0, -56, RED), ('<H2N', -58, 30, BLUE), ('NH2', 58, 30, BLUE)], [(0, 1, 2), (0, 2), (0, 3)], 20), s.t(100, 146, 'a salt'), s.t(390, 156, 'urea'), out(s, 'c17-urea')
    s = S(620, 170, 'Chains and rings')
    for i in range(5):
        x, y = 30 + 38 * i, 70 + 22 * (i % 2)
        if i:
            s.line(x - 38, 70 + 22 * ((i - 1) % 2), x, y, INK, 3)
    for i in range(5):
        s.circle(30 + 38 * i, 70 + 22 * (i % 2), 8, COL['C'], INK)
    q = [(260, 92), (298, 70), (336, 92), (374, 70), (298, 30), (336, 132)]
    for a, b in ((0, 1), (1, 2), (2, 3), (1, 4), (2, 5)):
        s.line(*q[a], *q[b], INK, 3)
    for a in q:
        s.circle(*a, 8, COL['C'], INK)
    r = ring(s, 510, 80, 42, 'none')
    for a in r:
        s.circle(*a, 8, COL['C'], INK)
    s.t(106, 160, 'straight'), s.t(316, 160, 'branched'), s.t(510, 160, 'ring'), out(s, 'c17-chains')
    s = S(560, 270, 'Boiling points')
    p = Plot(s, (60, 20, 420, 200), (.5, 8.5), (-180, 150), (1, 2, 3, 4, 5, 6, 7, 8), (-100, 0, 100), 'carbons')
    v = [p.P(i + 1, b) for i, b in enumerate((-161.5, -88.6, -42.1, -.5, 36.1, 68.7, 98.4, 125.7))]
    s.line(p.P(.5, 0)[0], p.P(0, 25)[1], p.P(8.5, 0)[0], p.P(0, 25)[1], GREY, 1.6, '5 5'), s.t(p.P(.7, 0)[0], p.P(0, 25)[1] - 8, 'a warm room', GREY, 13, 'start'), s.path('M ' + ' L '.join(f'{a:.1f} {b:.1f}' for a, b in v), BLUE, 3), [s.circle(*a, 5, RED) for a in v], s.t(56, 14, 'boils at, °C', GREY, 13, 'start'), out(s, 'c17-series')
    s = S(560, 170, 'One more each time')
    for i, f in enumerate(('CH3-OH', 'CH3-CH2-OH', 'CH3-CH2-CH2-OH')):
        row(s, 30, 40 + 50 * i, f), s.t(400, 40 + 50 * i, f'{32 + 14 * i} g/mol', BLUE, 16, 'start')
    out(s, 'c17-ex1')
    s = S(600, 230, 'Diamond and graphite')
    for i, j in itertools.product(range(3), range(3)):
        x, y = 60 + 70 * i + 35 * (j % 2), 40 + 58 * j
        if j < 2:
            for d in (-35, 35):
                if 40 <= x + d <= 260:
                    s.line(x, y, x + d, y + 58, INK, 2.6)
        s.circle(x, y, 9, COL['C'], INK), s.line(x, y - 9, x, y - 26, INK, 2.6) if j else None
    for k in range(3):
        for i in range(5):
            x, y = 350 + 44 * i, 50 + 60 * k + (12 if i % 2 else -4)
            if i:
                s.line(x - 44, 50 + 60 * k + (12 if (i - 1) % 2 else -4), x, y, INK, 2.6)
        for i in range(5):
            s.circle(350 + 44 * i, 50 + 60 * k + (12 if i % 2 else -4), 8, COL['C'], INK)
        if k < 2:
            s.line(438, 66 + 60 * k, 438, 90 + 60 * k, GREY, 1.6, '3 4')
    s.t(140, 216, 'diamond: a network'), s.t(438, 216, 'graphite: sheets that slide'), out(s, 'c17-allotropes')
    p, e = buck()
    ca, sa = math.cos(.35), math.sin(.35)
    pr = lambda v: (v[0] * ca + v[2] * sa, v[1] * math.cos(.3) - (v[2] * ca - v[0] * sa) * math.sin(.3), (v[2] * ca - v[0] * sa) * math.cos(.3) + v[1] * math.sin(.3))  # noqa: E731
    s = S(600, 230, 'Fullerenes')
    q = [pr(v) for v in p]
    for i, j in sorted(e, key=lambda a: q[a[0]][2] + q[a[1]][2]):
        f = (q[i][2] + q[j][2]) > 0
        s.line(120 + q[i][0] * 17, 105 + q[i][1] * 17, 120 + q[j][0] * 17, 105 + q[j][1] * 17, INK if f else '#cbd5e1', 2.8 if f else 1.6)
    for v in q:
        if v[2] > 0:
            s.circle(120 + v[0] * 17, 105 + v[1] * 17, 4.5, COL['C'])
    n = 12
    T = lambda a, z: (290 + z * 15, 105 + 58 * math.sin(a), math.cos(a))  # noqa: E731
    for k in range(6):
        for i in range(n):
            a = 2 * pi * (i + .5 * (k % 2)) / n
            z = 3 * k
            for x, y in (((a, z), (a, z + 1.9)), ((a, z + 1.9), (a + pi / n, z + 3)), ((a, z + 1.9), (a - pi / n, z + 3))):
                if k == 5 and y[1] > z + 2:
                    continue
                c, d = T(*x), T(*y)
                if c[2] + d[2] > -.2:
                    s.line(c[0], c[1], d[0], d[1], INK, 2)
    s.t(120, 214, u('C60')), s.t(425, 214, 'a carbon nanotube'), out(s, 'c17-fullerenes')
    s = S(420, 170, 'Three neighbours')
    for a in (90, 210, 330):
        b = at(120, 90, a, 58)
        s.line(120, 90, *b, INK, 3), s.circle(*b, 11, '#94a3b8', INK)
    s.circle(120, 90, 13, RED, INK), s.t(220, 74, '3 bonds at each carbon', INK, 14, 'start'), s.t(220, 104, 'each bond has 2 ends', INK, 14, 'start'), out(s, 'c17-ex2')
    s = S(520, 190, 'More surface')

    def cub(x, y, a, c='#bfdbfe'):
        d = a * .4
        s.poly([(x, y), (x + a, y), (x + a, y + a), (x, y + a)], c, INK, 1.4), s.poly([(x, y), (x + d, y - d * .7), (x + a + d, y - d * .7), (x + a, y)], '#dbeafe', INK, 1.4), s.poly([(x + a, y), (x + a + d, y - d * .7), (x + a + d, y + a - d * .7), (x + a, y + a)], '#93c5fd', INK, 1.4)
    cub(40, 60, 90)
    for i, j in itertools.product(range(4), range(3)):
        cub(260 + 54 * i, 34 + 46 * j, 26)
    s.t(100, 180, 'one big cube'), s.t(360, 180, 'the same stuff, cut up'), out(s, 'c17-nano')
    bars('c17-ex3', 'Surface', [('1 cm cube', 6, BLUE, '6 cm² = 0.0006 m²'), ('10 nm cubes', 600, RED, '600 m²')], W=620, left=110)
    s = S(420, 180, 'A gold ball')
    r = random.Random(2)
    pts = [(r.uniform(-60, 60), r.uniform(-60, 60)) for _ in range(500)]
    for x, y in sorted((a for a in pts if math.hypot(*a) < 55), key=lambda a: a[1]):
        s.circle(110 + x, 80 + y, 6, '#facc15', '#a16207')
    s.dim(49, 156, 171, 156, '5.0 nm', 14), s.t(210, 74, 'about 3860 atoms', INK, 15, 'start'), s.t(210, 100, 'many on the surface', ORANGE, 14, 'start'), out(s, 'c17-ex4')
    columns('c17-uses', 'Small and useful', [('medicine', RED, ['carries a drug']), ('water', BLUE, ['kills germs']), ('sun cream', ORANGE, ['invisible shield']), ('catalyst', GREEN, ['more surface'])], W=660, rh=34)


# ------------------------------------------------------------------ 18
def eighteen():
    s = S(620, 110, 'Four parts')
    x = 20
    for t, w, c, n in (('3-methyl', 120, '#fecaca', 'a branch'), ('but', 70, '#fde68a', '4 carbons'), ('an', 56, '#bbf7d0', 'single bonds'), ('-2-ol', 80, '#bfdbfe', 'an alcohol')):
        w = max(w, len(n) * 9)
        s.rect(x, 20, w, 40, c, INK, 1.4), s.t(x + w / 2, 46, t, INK, 18), s.t(x + w / 2, 84, n, GREY, 13)
        x += w + 10
    out(s, 'c18-parts')
    s = S(520, 170, 'Three kinds of but')
    for i, (f, t) in enumerate((('CH3-CH2-CH2-CH3', 'butane'), ('CH2=CH-CH2-CH3', 'but-1-ene'), ('CH#C-CH2-CH3', 'but-1-yne'))):
        row(s, 30, 40 + 50 * i, f), s.t(370, 40 + 50 * i, t, BLUE, 17, 'start')
    out(s, 'c18-length')
    s = S(700, 330, 'The groups')
    for i, (f, t) in enumerate((('CH3-C(=O)-OH', 'acid'), ('CH3-C(=O)-O-CH3', 'ester'), ('CH3-C(=O)-NH2', 'amide'), ('CH3-C#N', 'nitrile'), ('CH3-C(=O)-H', 'aldehyde'), ('CH3-C(=O)-CH3', 'ketone'), ('CH3-OH', 'alcohol'), ('CH3-NH2', 'amine'), ('CH3-O-CH3', 'ether'))):
        x, y = 30 + 230 * (i % 3), 64 + 104 * (i // 3)
        row(s, x, y, f), s.t(x, y + 26, t, BLUE, 15, 'start')
    out(s, 'c18-groups')
    s = S(460, 210, 'Round the corner')
    q = [(60, 70), (120, 70), (180, 70), (240, 70), (240, 125), (240, 180)]
    b = (300, 70)
    for a, c in zip(q, q[1:]):
        s.line(*a, *c, RED, 5)
    s.line(240, 70, *b, INK, 3)
    for i, a in enumerate(q):
        s.circle(*a, 14, '#fecaca', INK), s.t(a[0], a[1] + 5, str(6 - i), INK, 14)
    s.circle(*b, 11, '#e2e8f0', INK), s.t(300, 46, 'a branch', GREY, 14), s.t(274, 150, 'longest chain: 6', RED, 14, 'start'), out(s, 'c18-steps')
    for n, f, nums, t, h in (('c18-ex1', 'CH3-CH(CH3)-CH2-CH2-CH3', (1, 2, 3, 4, 5), '2-methylpentane', 150), ('c18-ex2', 'CH3-CH(CH3)-CH(C2H5)-CH2-CH3', (1, 2, 3, 4, 5), '3-ethyl-2-methylpentane', 150), ('c18-ex3', 'CH3-CH=CH-CH(CH3)-CH3', (1, 2, 3, 4, 5), '4-methylpent-2-ene', 150)):
        s = S(480, h, 'With its numbers')
        row(s, 30, 84, f, 22, nums=nums), s.t(30, 136, t, BLUE, 17, 'start'), out(s, n)
    s = S(760, 150, 'Three with groups')
    for x, f, nums, t in ((20, 'CH3-CH(CH3)-CH(OH)-CH3', (4, 3, 2, 1), '3-methylbutan-2-ol'), (290, 'CH3-CH2-C(=O)-CH3', (4, 3, 2, 1), 'butan-2-one'), (530, 'CH2(Cl)-CH2-COOH', (3, 2, 1), '3-chloropropanoic acid')):
        row(s, x, 84, f, 18, 20, nums), s.t(x, 134, t, BLUE, 15, 'start')
    out(s, 'c18-ex4')
    s = S(560, 220, 'From the name')
    row(s, 30, 34, 'C-C-C-C', 20, nums=(1, 2, 3, 4)), s.t(330, 34, 'butan', BLUE, 16, 'start'), row(s, 30, 100, 'HO-C-C-C-C', 20), s.t(330, 100, '1-ol', BLUE, 16, 'start'), row(s, 30, 200, 'HO-CH2-CH(CH3)-CH(CH3)-CH3', 20), s.t(330, 200, '2,3-dimethyl', BLUE, 16, 'start'), out(s, 'c18-ex5')
    s = S(560, 210, 'Three places')
    for x, k, t in ((90, 1, '1,2: ortho'), (270, 2, '1,3: meta'), (450, 3, '1,4: para')):
        p = ring(s, x, 95, 38)
        for i in (0, k):
            q = at(x, 95, 90 - 60 * i, 60)
            s.line(*p[i], *at(x, 95, 90 - 60 * i, 48), INK, 2.6), s.t(q[0], q[1] + 6, 'Cl', GREEN, 17)
        s.t(x, 196, t)
    out(s, 'c18-ring')


# ------------------------------------------------------------------ 19
def cat(s, x, y, n, k=1.):
    """A carbocation with n methyl groups."""
    for i, a in enumerate((90, 210, 330)):
        q = at(x, y, a, 46 * k)
        m = i < n
        s.line(*at(x, y, a, 13), *at(x, y, a, 34 * k), INK, 2.6), s.t(q[0], q[1] + 6, u('CH3') if m else 'H', BLUE if m else INK, 15)
    s.circle(x, y, 13, '#fecaca', RED), s.t(x, y + 5, u('C^+'), RED, 15)


def nineteen():
    s = S(560, 170, 'Two ways to break')
    for y, a, b, l, r, t in ((46, 'Cl', 'Cl', 'Cl•', '•Cl', 'homolytic: one each'), (126, 'C', 'Br', 'C^+', 'Br^-', 'heterolytic: one takes both')):
        s.t(50, y + 7, a, INK, 22), s.t(130, y + 7, b, INK, 22), s.circle(86, y - 5, 4, RED), s.circle(86, y + 7, 4, RED), s.arr(164, y, 0, 60, None, INK), s.t(270, y + 7, u(l), INK, 22), s.t(340, y + 7, u(r), INK, 22), s.t(390, y + 6, t, BLUE, 14, 'start')
    out(s, 'c19-fission')
    s = S(420, 140, 'A curly arrow')
    s.t(70, 96, u('H3N'), BLUE, 24), s.circle(108, 82, 3.5, RED), s.circle(108, 92, 3.5, RED), s.path('M 116 78 Q 190 14 268 72', RED, 2.6), arrow(s, 260, 65, 272, 76, RED, 2.6), s.circle(290, 88, 18, '#fecaca', INK), s.t(290, 95, u('C^+'), INK, 18), s.t(108, 126, 'starts at the pair', GREY, 13), s.t(290, 126, 'ends at the gap', GREY, 13), out(s, 'c19-arrow')
    s = S(460, 140, 'The attack')
    s.t(70, 86, u('HO^-'), BLUE, 24), s.arr(108, 78, 0, 100, None, RED), s.t(232, 66, 'δ+', RED, 14), s.t(240, 86, 'C', INK, 24), bond(s, 256, 78, 296, 78), s.t(316, 86, 'Br', GREEN, 24), s.t(330, 62, 'δ−', BLUE, 14), s.t(70, 126, 'nucleophile'), s.t(270, 126, 'electrophile'), out(s, 'c19-who')
    columns('c19-ex1', 'Two teams', [('nucleophiles: a pair to give', BLUE, [u('CN^-'), u('NH3'), u('CH3O^-')]), ('electrophiles: a gap to fill', RED, [u('NO2^+'), u('BF3'), u('CH3^+')])], W=560, rh=34)
    s = S(520, 120, 'The pull fades')
    q = row(s, 30, 70, 'Cl-CH2-CH2-CH2-CH3', 24, 34)
    for i in range(3):
        s.arr(q[i + 1] + 2, 36, 180, 48 - 13 * i, None, RED, w=4 - 1.2 * i)
    s.t(30, 108, 'strong near chlorine, almost nothing at the end', GREY, 14, 'start'), out(s, 'c19-inductive')
    bars('c19-ex2', 'Strength', [(u('CH3COOH'), 5 - 4.76, GREY, 'pKa 4.76'), (u('CH2ClCOOH'), 5 - 2.87, BLUE, 'pKa 2.87'), (u('CCl3COOH'), 5 - .66, RED, 'pKa 0.66')], W=560, left=110)
    s = S(680, 180, 'Four carbocations')
    for i, t in enumerate(('methyl', 'primary', 'secondary', 'tertiary')):
        cat(s, 80 + 165 * i, 74, i), s.t(80 + 165 * i, 150, t)
    s.arr(60, 168, 0, 540, None, GREEN), out(s, 'c19-cations')
    s = S(560, 250, 'The podium')
    for x, h, n, t in ((280, 90, 3, '1'), (120, 56, 2, '2'), (440, 30, 1, '3')):
        s.rect(x - 60, 230 - h, 120, h, '#e2e8f0', INK, 1.6), s.t(x, 230 - h / 2 + 8, t, INK, 22), cat(s, x, 230 - h - 48, n, .85)
    out(s, 'c19-ex3')
    s = S(640, 190, 'One ion, two drawings')
    for x, a, b, la, lb in ((40, 2, 1, 'O', 'O^-'), (250, 1, 2, 'O^-', 'O'), (460, 1.5, 1.5, 'O', 'O')):
        struct(s, x + 60, 90, [('<H3C', -44, 0), ('C', 0, 0), (la, 34, -40, RED), (lb, 34, 40, RED)], [(0, 1), (1, 2, a), (1, 3, b)], 20)
    s.t(198, 96, '↔', INK, 26), s.t(150, 182, 'two drawings of one thing', GREY, 14), s.t(540, 182, 'the real ion', BLUE), s.t(566, 60, '½−', RED, 15, 'start'), s.t(566, 134, '½−', RED, 15, 'start'), out(s, 'c19-resonance')
    s = S(460, 190, 'Phenoxide')
    p = ring(s, 130, 116, 40)
    s.line(*p[0], 130, 52, INK, 2.6), s.t(130, 44, u('O^-'), RED, 20)
    for i in (1, 3, 5):
        q = at(130, 116, 90 - 60 * i, 56)
        s.t(q[0], q[1] + 6, '−', RED, 22)
    s.t(230, 80, 'phenol: the charge spreads', RED, 14, 'start'), s.t(230, 120, 'ethanol: it stays on O', GREY, 14, 'start'), out(s, 'c19-ex4')
    s = S(560, 170, 'Benzene')
    ring(s, 90, 80, 48)
    for i, (t, v, c) in enumerate((('C–C', 154, GREY), ('benzene', 139, RED), ('C=C', 134, BLUE))):
        s.t(270, 45 + 40 * i, t, INK, 15, 'end'), s.rect(284, 32 + 40 * i, v, 16, c), s.t(292 + v, 45 + 40 * i, f'{v} pm', c, 14, 'start')
    out(s, 'c19-benzene')
    s = S(560, 180, 'Count the pi electrons')
    ring(s, 80, 74, 36), s.poly([(220, 44), (280, 44), (280, 104), (220, 104)], 'none', INK, 2.6), s.line(227, 51, 273, 51, INK, 2.2), s.line(227, 97, 273, 97, INK, 2.2)
    a = 36 * sqrt(3)
    ring(s, 400, 74, 36), ring(s, 400 + a, 74, 36), s.t(80, 146, '6: yes', GREEN), s.t(250, 146, '4: no', RED), s.t(400 + a / 2, 146, '10: yes', GREEN), out(s, 'c19-ex5')
    s = S(560, 200, 'Room and no room')
    for x, rr, t in ((160, 11, 'free way'), (430, 32, 'bodyguards')):
        s.circle(x, 90, 16, COL['C'], INK)
        for a in (60, 180, 300):
            q = at(x, 90, a, 20 + rr)
            s.circle(*q, rr, '#e2e8f0', INK)
        s.arr(x - 130, 90, 0, 130 - 24 - 2 * rr, None, RED), s.t(x, 188, t)
    out(s, 'c19-steric')


# ------------------------------------------------------------------ 20
def twenty():
    chain('c20-steps', 'From the leaf to the structure', [('leaf', 'a mixture'), ('isolate', 'one pure substance'), ('formula', 'which atoms'), ('structure', 'how they are joined')], W=760)
    s = S(660, 180, 'Crystals')
    for x, t, l, c in ((30, 'hot: all dissolved', .75, '#fde68a'), (240, 'cool: crystals', .75, '#fef9c3')):
        beaker(s, x, 140, 120, 100, l, c, t)
    r = random.Random(1)
    for _ in range(16):
        x, y = 252 + r.random() * 88, 116 + r.random() * 16
        s.poly([(x, y - 6), (x + 6, y), (x, y + 6), (x - 6, y)], '#ffffff', INK, 1.4)
    s.poly([(450, 40), (570, 40), (518, 104), (518, 140), (502, 140), (502, 104)], '#ffffff', INK, 2)
    for _ in range(12):
        x, y = 480 + r.random() * 60, 56 + r.random() * 14
        s.poly([(x, y - 6), (x + 6, y), (x, y + 6), (x - 6, y)], '#ffffff', INK, 1.4)
    s.t(510, 164, 'filter: pure crystals'), s.arr(166, 90, 0, 56, None, INK), s.arr(378, 90, 0, 56, None, INK), out(s, 'c20-crystals')
    s = S(640, 300, 'Distillation')
    s.circle(120, 190, 48, '#fde68a', INK), s.rect(108, 66, 24, 80, '#ffffff', INK, 2), s.rect(109.5, 130, 21, 20, '#ffffff'), s.line(120, 30, 120, 96, RED, 3), s.t(134, 36, 'thermometer', RED, 13, 'start'), flame(s, 120, 286), s.poly([(132, 88), (430, 188), (426, 200), (132, 102)], '#ffffff', INK, 1.8), s.poly([(200, 92), (380, 152), (368, 198), (188, 138)], 'none', BLUE, 2.4), s.t(330, 110, 'condenser: cold water', BLUE, 13, 'start'), flask(s, 450, 286, 90, 80, .3, '#bfdbfe'), s.path('M 426 194 Q 448 196 450 214', INK, 3), s.t(510, 260, 'the lower boiler', INK, 13, 'start'), s.t(60, 150, 'mixture', INK, 13, 'end'), out(s, 'c20-distil')
    s = S(420, 260, 'A separating funnel')
    s.path('M 120 40 L 120 56 Q 50 80 60 120 Q 80 180 122 200 L 122 236 L 138 236 L 138 200 Q 180 180 200 120 Q 210 80 140 56 L 140 40 Z', INK, 2.4, '#fef3c7'), s.path('M 62 128 Q 82 180 122 200 L 138 200 Q 178 180 198 128 Z', INK, 1.4, '#bfdbfe'), s.line(112, 212, 148, 212, INK, 5), s.t(230, 100, 'ether, lighter, on top', ORANGE, 14, 'start'), s.t(230, 160, 'water below', BLUE, 14, 'start'), s.t(160, 218, 'tap', GREY, 13, 'start'), out(s, 'c20-funnel')
    bars('c20-ex1', 'What stays in the water', [('start', 100, GREY, '100%'), ('1 × 50 cm³', 33.3, ORANGE, '33%'), ('2 × 25 cm³', 25, GREEN, '25%')], W=560, left=110)
    for n, sp, h in (('c20-tlc', ((.35, RED), (.75, BLUE)), 0), ('c20-ex2', ((.7, PURPLE),), 1)):
        s = S(440, 270, 'A plate')
        s.rect(60, 20, 110, 230, '#f8fafc', INK, 2), s.line(60, 226, 170, 226, GREY, 1.6), s.line(60, 46, 170, 46, BLUE, 1.6, '5 4')
        for k, (f, c) in enumerate(sp):
            s.circle(90 + 40 * k if not h else 115, 226 - 180 * f, 8, c, INK)
        if h:
            s.dim(196, 226, 196, 46, '', 0), s.t(208, 140, '8.0 cm', INK, 15, 'start'), s.dim(290, 226, 290, 226 - 126, '', 0), s.t(302, 168, '5.6 cm', PURPLE, 15, 'start'), s.line(125, 100, 290, 100, GREY, 1.2, '4 4')
        else:
            s.t(184, 50, 'front of the liquid', BLUE, 14, 'start'), s.t(184, 96, 'likes the liquid', BLUE, 14, 'start'), s.t(184, 168, 'sticks to the plate', RED, 14, 'start'), s.t(184, 230, 'start line', GREY, 14, 'start')
        out(s, n)
    s = S(560, 240, 'Sharp or slow')
    p = Plot(s, (60, 20, 400, 170), (0, 10), (80, 160), (), (122,), 'time')
    pt = lambda v, c: s.path('M ' + ' L '.join('%.1f %.1f' % p.P(*a) for a in v), c, 3)  # noqa: E731
    pt(((0, 90), (3.2, 122), (6.2, 122), (9, 150)), GREEN), pt(((0, 86), (2.6, 104), (7.4, 117), (9.6, 146)), RED), s.t(p.P(3.3, 0)[0], p.P(0, 128)[1], 'pure: flat at 122 °C', GREEN, 14, 'start'), s.t(p.P(4.2, 0)[0], p.P(0, 98)[1], 'impure: lower and slow', RED, 14, 'start'), out(s, 'c20-pure')
    s = S(620, 170, 'Test colours')
    for i, (t, c, k) in enumerate((('N', '#1e3a8a', 'blue'), ('S', '#1c1917', 'black'), ('Cl', '#ffffff', 'white'), ('Br', '#fef3c7', 'cream'), ('I', '#fde047', 'yellow'))):
        x = 60 + 118 * i
        s.path(f'M {x - 16} 20 L {x - 16} 98 Q {x} 126 {x + 16} 98 L {x + 16} 20', INK, 2.2, '#f1f5f9'), s.path(f'M {x - 14} 76 L {x - 14} 97 Q {x} 122 {x + 14} 97 L {x + 14} 76 Z', INK, 1, c), s.t(x, 148, t, INK, 17), s.t(x, 166, k, GREY, 13)
    out(s, 'c20-tests')
    s = S(560, 110, 'Where the mass goes')
    x = 30
    for t, m, c in (('C: 0.24 g', .24, '#94a3b8'), ('H: 0.06 g', .06, '#bfdbfe'), ('O: 0.16 g', .16, '#fecaca')):
        s.rect(x, 24, m * 1000, 40, c, INK, 1.4), s.t(x + m * 500, 88, t, INK, 14)
        x += m * 1000
    out(s, 'c20-ex3')
    s = S(420, 150, 'Four in benzene')
    p = ring(s, 90, 74, 48, 'none')
    for i in (0, 2, 4):
        a, b = p[i], p[(i + 1) % 6]
        k = lambda q: (90 + (q[0] - 90) * .8, 74 + (q[1] - 74) * .8)  # noqa: E731
        s.line(*k(a), *k(b), RED, 3)
    s.t(180, 66, '1 ring', INK, 16, 'start'), s.t(180, 94, '3 pi bonds', RED, 16, 'start'), s.t(290, 80, '= 4', INK, 22, 'start'), out(s, 'c20-ex4')
    columns('c20-machines', 'What each one tells', [('mass', RED, ['molar mass', 'pieces']), ('infrared', ORANGE, ['functional', 'groups']), ('NMR', BLUE, ['the skeleton', 'of C and H']), ('UV', PURPLE, ['double bonds', 'in a row'])], W=640, rh=32)
    s = S(620, 270, 'An infrared spectrum')
    p = Plot(s, (60, 20, 500, 200), (4000, 600), (0, 100), (3000, 2000, 1000), (), 'cm⁻¹')
    f = lambda w: 94 - 55 * exp(-((w - 3000) / 330) ** 2) - 82 * exp(-((w - 1715) / 32) ** 2) - 45 * exp(-((w - 1290) / 40) ** 2) - 25 * exp(-((w - 1410) / 30) ** 2) - 30 * exp(-((w - 940) / 45) ** 2)  # noqa: E731
    s.path('M ' + ' L '.join('%.1f %.1f' % p.P(w, f(w)) for w in range(4000, 590, -10)), INK, 2.4), s.t(p.P(3000, 0)[0], p.P(0, 28)[1], 'O–H, broad', BLUE), s.t(p.P(1760, 0)[0], p.P(0, 14)[1], 'C=O: 1715', RED, 15, 'end'), s.t(56, 14, '% of light that passes', GREY, 13, 'start'), out(s, 'c20-ir')
    s = S(620, 240, 'An NMR spectrum')
    s.line(40, 180, 560, 180, INK, 2.4)
    X = lambda v: 540 - 41 * v  # noqa: E731
    for v in range(0, 13, 2):
        s.line(X(v), 180, X(v), 186, INK, 2), s.t(X(v), 202, str(v), GREY, 13)
    s.t(540, 224, 'ppm', GREY, 13), s.line(X(2.1), 180, X(2.1), 50, BLUE, 3), s.t(X(2.1), 40, u('CH3') + ': 3 H', BLUE), s.line(X(11.4), 180, X(11.4), 137, RED, 3), s.t(X(11.4) - 10, 126, 'COOH: 1 H', RED, 15, 'start'), row(s, 220, 110, 'CH3-C(=O)-OH', 24), out(s, 'c20-ex5')


if __name__ == '__main__':
    checks()
    for f in (fifteen, sixteen, seventeen, eighteen, nineteen, twenty):
        f()
    seen()
