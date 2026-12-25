"""Check every number and mark in the CHM 101 and FSC 112 mock exams, then draw their pictures.

    python3 scripts/diagrams/chemistry_101_mocks.py

Run from the vault root. Papers: unilag-ccmas-systems-engineering/100l/chm-101-mock-exam-1.md to -3.md, and
old-unilag-systems-engineering/100l/fsc-112-mock-exam-1.md to -3.md. Every answer is worked out here on its own, then looked for
in the solution. Output: chemistry/images/c101-*.svg and f112-*.svg.
"""
import itertools
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ssg141_mocks as base  # noqa: E402
from chem_kit import BLUE, GREEN, GREY, INK, ORANGE, RED, S, beaker, flame, out, struct, u  # noqa: E402
from chemistry_101 import M, cell, cube  # noqa: E402
from physics_102_mocks import ok  # noqa: E402

ln, lg, sqrt, exp = math.log, math.log10, math.sqrt, math.exp
R, F, NA = 8.31, 96500, 6.02e23
TOPICS = tuple(f'chemistry/{n:02d}-' for n in range(1, 15))
rho = lambda n, m, pm: n * m / NA / (pm * 1e-10) ** 3  # noqa: E731


def answers():
    x = lambda a: '\\times 10^{' + str(a) + '}'  # noqa: E731
    yield 'chm-101', 1, {
        '1a': (('0.75', 1.5 / 2), ('75', 75), ('25', 25), ('12.5', 100 * .5 ** (38.1 / 12.7))), '1b': (('4', 4),), '2a': (), '2b': (('4', 4), ('3', 3)),
        '3a': (('26.7 g', .3 / 3 * 2 * M('AlCl3')), ('2.7', 8.1 + 21.3 - 26.7)), '3b': (('4', cell('fcc')[0]), ('10.5 g/cm^3', rho(4, 108, 409))),
        '4a': (('0.0602 mol', 150 / R / 300), ('44.0 g/mol', 2.65 / (150 / R / 300))), '4b': (('-1369 kJ/mol', -2 * 394 - 3 * 286 + 277), ('32.6°', 136900 / 4200)),
        '5a': (('2', lg(4) / lg(2)), ('1', 1), ('1.5', 1.5e-3 / .001)), '5b': (('54', .18 ** 2 / .0006), ('1.0', 1)),
        '6a': (('0.800 mol/dm^3', 20 / 25), ('2.42', -lg(sqrt(1.8e-5 * .8)))), '6b': (('0.78 V', .78), ('0.159 g', .5 * 965 * 63.5 / 2 / F))}
    yield 'chm-101', 2, {
        '1a': (('2 : 3', 2),), '1b': (('2.55 eV', 13.6 * (1 / 4 - 1 / 16)), (f'4.88 {x(-7)} m', 6.63e-34 * 3e8 / 2.55 / 1.6e-19)), '2a': (), '2b': (('+1', 6 - 2 - 3), ('0', 0)),
        '3a': (('8', 8), ('1', 1)), '3b': (('2', cell('bcc')[0]), ('137 pm', sqrt(3) / 4 * 316)),
        '4a': (('74800 Pa', .3 * R * 300 / .01), ('24.9 kPa', .1 * R * 300 / 10), ('1.47', sqrt(36.5 / 17))), '4b': (('2350 J', 420 * 5.6), ('+23.5 kJ/mol', 2.352 / (8 / M('NH4NO3')))),
        '5a': (('53600 J/mol', R * ln(2) / (1 / 300 - 1 / 310)),), '5b': (('0.90', 3600 / 4000),),
        '6a': (('2.52', -lg(sqrt(1.8e-4 * .05))), ('4.05', -lg(1.8e-4) + lg(2))), '6b': (('+4', 4), ('1.56 V', 1.56), ('12.5', 100 * .5 ** 3))}
    k = ln(2) / 6
    yield 'chm-101', 3, {
        '1a': (('4220', 5730 * ln(1 / .6) / ln(2)),), '1b': ((f'2.43 {x(-10)} m', 6.63e-34 / 9.11e-31 / 3e6), ('18', 2 * 9)), '2a': (('18', 18),), '2b': (),
        '3a': (('4', 1 + 12 / 4), ('2.17 g/cm^3', rho(4, 58.5, 564))), '3b': ((f'3.42 {x(21)}', NA / M('C6H8O6')),),
        '4a': (('0.050', 4.2 / M('NaHCO3')), ('1.12', .05 * 22.4), ('1.26 dm^3', 50 * R * 303 / 1e5)), '4b': (('-93 kJ/mol', 945 + 3 * 436 - 6 * 391),),
        '5a': (('0.116', k), ('35.4 mg', 200 * exp(-15 * k))), '5b': (('0.67 mol/dm^3', 2 / 3),),
        '6a': (('11.90', 14 + lg(.008)), (f'1.0 {x(-5)} mol/dm^3', sqrt(1.1e-10))), '6b': (('5.92 g', 5 * 3600 * 63.5 / 2 / F),)}
    yield 'fsc-112', 1, {
        '1a': (('8.8 g', 2.9 / M('C4H10') * 4 * 44), ('7.28 dm^3', .05 * 6.5 * 22.4)), '1b': (('24.3', .79 * 24 + 2.5 + .11 * 26), ('14', 14), ('10', 10)), '2a': (('4', 4),), '2b': (),
        '3a': (('3', 3), ('2', 2)), '3b': (('1', cell('sc')[0]), ('168 pm', 168)),
        '4a': (('60.2 mol', 1.5e5 / R / 300), ('1930', 1.5e5 / R / 300 * 32), (f'1.65 {x(7)} Pa', 1.5e7 * 1.1)), '4b': (('-76 kJ/mol', -394 - 572 + 890), ('89', 89)),
        '5a': (('1', 1), ('2', lg(9) / lg(3)), ('2.0', 2e-3 / .1 / .01), ('0.016 mol/dm^3', 2 * .2 ** 3)), '5b': (('0.0040 mol/dm^3', .012 ** 2 / .036),),
        '6a': (('0.0600 mol/dm^3', 3 / 50), ('1.0', 1)), '6b': (('1.24', 1.24), ('1.18 V', 1.24 - .0592 / 2 * lg(100)), ('10', 40 * .5 ** 2))}
    dm = 3 * 1.00728 + 4 * 1.00866 - 7.01436
    yield 'fsc-112', 2, {
        '1a': (('5.60 MeV', dm * 931 / 7),), '1b': (('12.1 eV', 13.6 * 8 / 9), (f'1.03 {x(-7)} m', 6.63e-34 * 3e8 / (13.6 * 8 / 9 * 1.6e-19))), '2a': (), '2b': (('10', 10), ('-1', 4 - 2 - 3), ('+1', 6 - 2 - 3)),
        '3a': (('9', 9), ('1', 1)), '3b': (('2.70 g/cm^3', rho(4, 27, 405)), ('20', 20), (f'1.20 {x(25)}', 20 * NA)),
        '4a': (('2.57 kg/m^3', 6400 / R / 300), ('128 g/mol', 32 * 4)), '4b': (('21000 J', 200 * 4.2 * 25), ('1050', 21 / (.92 / 46)), ('76.7', 105000 / 1369)),
        '5a': (('1.2 cm^3/s', 1.2),), '5b': (('0.060', .06), ('0.027 mol/dm^3', .0016 / .06)),
        '6a': (('7.4', 6.1 + lg(20)), ('2.52', -lg(.003))), '6b': (('+6', 8 - 2), ('1.08 g', 965 * 108 / F))}
    yield 'fsc-112', 3, {
        '1a': (('8.0', 8),), '1b': (('7', 28 / 4), ('4', 82 - (92 - 14)), ('8680', 5730 * ln(1 / .35) / ln(2))), '2a': (('0.20', .2), ('20', 20), ('80', 80), ('6', 6)), '2b': (('3', 3),),
        '3a': (('4', 4),), '3b': (('175 pm', sqrt(2) / 4 * 495),),
        '4a': (('11.2 g', 16 / M('Fe2O3') * 112), ('84.8', 950 / 11.2), ('0.20 mol/dm^3', 5.3 / M('Na2CO3') / .25)), '4b': (('97.7', 97.7), ('0.0196 mol', 97.7 * .5 / R / 300), ('0.0392', 97.7 / R / 300)),
        '5a': (('+178 kJ/mol', -635 - 394 + 1207), ('-103 kJ/mol', 436 + 193 - 732)), '5b': (('44100 J/mol', R * ln(8) / (1 / 300 - 1 / 340)),),
        '6a': (('2.5 dm', .01 / .5 / .008), ('0.40', .4)), '6b': (('12.40', 14 + lg(.025)),)}


def draw():
    s = S(420, 270, 'A face-centred cube')
    cube(s, 90, 210, 140, 'fcc'), s.dim(90, 236, 230, 236, '409 pm', 18), out(s, 'c101-1-cell')
    s = S(420, 170, 'Propene')
    struct(s, 200, 80, [('H3C', -100, 20), ('CH', 0, -20), ('CH2', 100, 20)], [(0, 1), (1, 2, 2)], 22), out(s, 'c101-2-propene')
    s = S(460, 300, 'The cell of salt')
    P = cube(s, 90, 230, 160, 'none', r=0)
    n = {GREEN: 0, ORANGE: 0}
    for k, j, i in itertools.product((1, .5, 0), (0, .5, 1), (0, .5, 1)):
        c = GREEN if (i + j + k) % 1 == 0 else ORANGE
        n[c] += math.prod(.5 if q in (0, 1) else 1 for q in (i, j, k))
        s.circle(*P(i, j, k), 13 if c == GREEN else 7, c, INK)
    assert n[GREEN] == n[ORANGE] == 4
    s.circle(350, 120, 13, GREEN, INK), s.t(372, 126, u('Cl^-'), INK, 16, 'start'), s.circle(350, 160, 7, ORANGE, INK), s.t(372, 166, u('Na^+'), INK, 16, 'start'), s.dim(90, 256, 250, 256, '564 pm', 18), out(s, 'c101-3-salt')
    s = S(520, 230, 'Cold and hot')
    for x, c, liq, t in ((60, '#fde9c8', '#bfdbfe', 'cold'), (300, '#a0522d', '#fecaca', 'hot')):
        beaker(s, x, 190, 150, 110, .8, liq, t), s.path(f'M {x + 58} 40 L {x + 58} 160 Q {x + 75} 184 {x + 92} 160 L {x + 92} 40 Z', INK, 2, c)
    out(s, 'f112-1-tubes')
    s = S(420, 300, 'A spirit lamp')
    beaker(s, 90, 150, 150, 100, .7, '#bae6fd'), s.line(70, 154, 260, 154, INK, 4), s.line(80, 154, 70, 286, INK, 3), s.line(250, 154, 260, 286, INK, 3), flame(s, 165, 222), s.path('M 130 286 L 130 252 L 158 236 L 172 236 L 200 252 L 200 286 Z', INK, 2, '#e9d5ff'), s.line(200, 24, 200, 128, RED, 4), s.circle(200, 130, 6, RED), s.t(270, 100, '200 g of water', BLUE, 15, 'start'), s.t(270, 270, 'ethanol', INK, 15, 'start'), s.t(212, 34, '28.0 °C, then 53.0 °C', RED, 14, 'start'), out(s, 'f112-2-lamp')
    s = S(460, 270, 'Hydrogen over water')
    s.rect(60, 150, 260, 90, '#bae6fd', INK, 2), s.rect(150, 40, 80, 160, '#ffffff', INK, 2.4), s.rect(151.5, 120, 77, 81, '#bae6fd'), s.path('M 400 90 L 360 90 L 360 222 L 190 222 L 190 206', INK, 4)
    for x, y in ((190, 190), (182, 168), (198, 148), (188, 130)):
        s.circle(x, y, 5, '#ffffff', INK)
    s.t(190, 84, u('H2'), INK, 20), s.t(190, 28, 'and water vapour', GREY, 13), s.t(90, 200, 'water', BLUE, 14), out(s, 'f112-3-jar')


if __name__ == '__main__':
    got = {(c, n): base.paper(n, c, TOPICS, g) for c, g in (('chm-101', 'unilag-ccmas'), ('fsc-112', 'old-unilag')) for n in (1, 2, 3)}
    for c, n, want in answers():
        assert sorted(want) == sorted(got[c, n]), (c, n, sorted(want), sorted(got[c, n]))
        for part, items in want.items():
            for it in items:
                ok(got[c, n][part], *it)
    draw()
    print(f'{base.FOUND} answers found in the papers')
