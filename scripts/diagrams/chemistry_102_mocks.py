"""Check every number and mark in the CHM 102 mock exams, then draw their pictures.

    python3 scripts/diagrams/chemistry_102_mocks.py

Run from the vault root. Papers: unilag-ccmas-systems-engineering/100l/chm-102-mock-exam-1.md to -3.md. Every answer is worked out
here on its own, then looked for in the solution, and the names are checked against the formulas. Output: chemistry/images/c102-*.svg.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ssg141_mocks as base  # noqa: E402
from chem_kit import BLUE, GREY, INK, PURPLE, S, out, u  # noqa: E402
from chemistry_101 import M  # noqa: E402
from chemistry_103 import atoms, named  # noqa: E402
from chemistry_104 import Z_, dbl, skeletons  # noqa: E402
from physics_102_mocks import ok  # noqa: E402

ln, lg, sqrt, exp, pi = math.log, math.log10, math.sqrt, math.exp, math.pi
NA, HC = 6.02e23, 6.63e-34 * 3e8
TOPICS = tuple(f'chemistry/{n}-' for n in range(15, 27))
mu = lambda n: sqrt(n * (n + 2))  # noqa: E731


def answers():
    x = lambda a: '\\times 10^{' + str(a) + '}'  # noqa: E731
    yield 'chm-102', 1, {
        '1a': (('137 g/mol', 2.74 / (.448 / 22.4)),), '1b': (('24', 6 * 4), (f'9.6 {x(6)} cm^2', 24 * 2 / 5e-6)), '2a': (), '2b': (('148', 10 ** 2.17),),
        '3a': (('0', 0), ('0.40', .4)), '3b': (('+44.3°', 17.72 / .4),), '4a': (('0.024 dm^3', .024),), '4b': (('3000', 126000 / M('C3H6')),),
        '5a': (('11.2 dm^3', 23 / M('C2H5OH') * 22.4),), '5b': (('75\\%', 1110 / (.2 * M('HCOOC2H5'))),),
        '6a': (('11.7', 14 + lg(sqrt(5.6e-4 * .05))),), '6b': (('+2', 2), ('3.87 BM', mu(3)), (f'3.1 {x(-19)} J', HC / 650e-9))}
    yield 'chm-102', 2, {
        '1a': (('5.92 BM', mu(5)),), '1b': (('1.33 g', .0125 * M('Na2CO3')),), '2a': ((f'1.51 {x(21)}', 1.8 / 720 * NA), ('54', M('C4H6'))), '2b': (('1', 1), ('0.25', .5 ** 2)),
        '3a': (), '3b': (('14', 14),), '4a': (('32', 2 ** 5),), '4b': (('462 s', ln(2) / 1.5e-3), ('0.26', exp(-1.35))),
        '5a': (('6', (4.5 - 3) * 4),), '5b': (), '6a': (), '6b': (('70\\%', 610 / 8.7),)}
    v = 4 / 3 * pi * 2e-7 ** 3
    yield 'chm-102', 3, {
        '1a': (), '1b': (('708', 10 ** 2.85),), '2a': (), '2b': (('3.87 BM', mu(3)),), '3a': (('1980', 19.3 * v / 197 * NA),), '3b': (),
        '4a': (('4', 4),), '4b': (), '5a': (('88 g/mol', .88 / .01),), '5b': (('1120 dm^3', 50 * 22.4),), '6a': (), '6b': (('23 g', 23), ('11.2 dm^3', 11.2))}


def names():
    for f, n in (('CH3-CH2-CH(CH3)-CH(CH3)-CH3', '2,3-dimethylpentane'), ('CH3-CH=CH-CH2-CH3', 'pent-2-ene'), ('CH3-CH(Cl)-CH2-CHO', '3-chlorobutanal'), ('CH3-CO-CH(C2H5)-CH2-CH2-CH3', '3-ethylhexan-2-one'),
                 ('CH3-CH2-CH(CH3)-COOH', '2-methylbutanoicacid'), ('CH3-C#C-CH3', 'but-2-yne'), ('HOCH2-C(CH3)2-CH3', '2,2-dimethylpropan-1-ol'), ('CH2=CH-CH(CH3)-CH3', '3-methylbut-1-ene'),
                 ('CH3-CO-CH2-CH3', 'butan-2-one'), ('CH3-CHCl-CH2-CH2-COOH', '4-chloropentanoicacid'), ('CH3-CH2-CH2-CH(OH)-CH3', 'pentan-2-ol')):
        assert dict(atoms(f)) == named(n), n
    assert Z_['Cl'] > Z_['F'] and Z_['Br'] > Z_['C'] and M('C7H8O') == 108 and M('C4H9CH2NH2') == 87 and M('C3H7COOH') == 88 and skeletons(3) == 1


def draw():
    s = S(420, 270, 'A plate')
    s.rect(60, 20, 110, 230, '#f8fafc', INK, 2), s.line(60, 230, 170, 230, GREY, 1.6), s.line(60, 41, 170, 41, BLUE, 1.6, '5 4'), s.circle(115, 230 - 21 * 3.6, 8, PURPLE, INK)
    s.dim(196, 230, 196, 41, '', 0), s.t(208, 100, '9.0 cm', INK, 15, 'start'), s.dim(280, 230, 280, 230 - 21 * 3.6, '', 0), s.t(292, 198, '3.6 cm', PURPLE, 15, 'start'), s.line(125, 230 - 21 * 3.6, 280, 230 - 21 * 3.6, GREY, 1.2, '4 4'), out(s, 'c102-1-plate')
    s = S(620, 230, 'An NMR spectrum')
    s.line(40, 180, 560, 180, INK, 2.4)
    X = lambda v: 540 - 41 * v  # noqa: E731
    for v in range(0, 13, 2):
        s.line(X(v), 180, X(v), 186, INK, 2), s.t(X(v), 202, str(v), GREY, 13)
    s.t(540, 222, 'ppm', GREY, 13), s.line(X(2.1), 180, X(2.1), 50, BLUE, 3), s.t(X(2.1), 40, '2.1 ppm, 6 H', BLUE), s.t(130, 110, u('C3H6O'), INK, 22), out(s, 'c102-2-nmr')
    s = S(300, 130, 'E or Z?')
    dbl(s, 110, 64, 'F', 'Cl', 'CH3', 'Br', (INK,) * 4), out(s, 'c102-3-double')


if __name__ == '__main__':
    names()
    got = {('chm-102', n): base.paper(n, 'chm-102', TOPICS, 'unilag-ccmas') for n in (1, 2, 3)}
    for c, n, want in answers():
        assert sorted(want) == sorted(got[c, n]), (c, n, sorted(want), sorted(got[c, n]))
        for part, items in want.items():
            for it in items:
                ok(got[c, n][part], *it)
    draw()
    print(f'{base.FOUND} answers found in the papers')
