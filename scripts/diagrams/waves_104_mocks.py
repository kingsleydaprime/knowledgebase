"""Check every number and mark in the LAG-PHY 104 and PHS 122 mock exams, then draw their pictures.

    python3 scripts/diagrams/waves_104_mocks.py

Run from the vault root. Papers: unilag-ccmas-systems-engineering/100l/lag-phy-104-mock-exam-1.md to -3.md, and
old-unilag-systems-engineering/100l/phs-122-mock-exam-1.md to -3.md. Every answer is worked out here on its own, then looked for
in the solution. Output: physics/images/p104-*.svg and p122-*.svg.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ssg141_mocks as base  # noqa: E402
from light_104 import bend, prism, quickest  # noqa: E402
from physics_102 import BLUE, GREY, INK, ORANGE, RED, S, at, near, out  # noqa: E402
from physics_102_mocks import ok  # noqa: E402
from waves_104 import blocks  # noqa: E402

pi, sqrt, sin, cos, log = math.pi, math.sqrt, math.sin, math.cos, math.log
rad, dg = math.radians, lambda s: math.degrees(math.asin(s))
G, C, H, V = 9.8, 3e8, 6.63e-34, 340
TOPICS = tuple(f'physics/{n}-' for n in range(13, 24))
im = lambda f, u: 1 / (1 / f - 1 / u)  # noqa: E731
gas = lambda T, M: sqrt(1.4 * 8.31 * T / M)  # noqa: E731


def answers():
    ex = lambda a: '\\times 10^{' + str(a) + '}'  # noqa: E731
    yield 'lag-phy-104', 1, {
        '1a': (('0.48', .48), ('0.384 m/s', 4 * sqrt(.12 ** 2 - .072 ** 2))), '1b': (('0.0495', log(2) / 14), ('2.5', 2.5)),
        '2a': (('8.0 rad/s', sqrt(16 / .25)), ('10 rad/s', sqrt(25 / .25)), ('1.57 s', pi / 2)), '2b': (('0.030', .03), ('2.51 m', 2 * pi / 2.5), ('20 m/s', 20)),
        '3a': (('158 Hz', sqrt(36000) / 1.2), ('316', sqrt(36000) / .6)), '3b': (('6.0 m/s', 24 / 4),),
        '4a': (('7.90 m/s', sqrt(G * 40 / 2 / pi)), ('3.95 m/s', sqrt(G * 40 / 2 / pi) / 2), ('4', 4)), '4b': (('330 m/s', gas(300, .032)),),
        '5a': (('42.5°', dg(1 / 1.48)),), '5b': (('36 cm', im(12, 18)), ('2', 2), ('8.33 D', 1 / .12)),
        '6a': (('2.2 mm', 550e-6 * 1.2 / .3e-3), ('11', 11)), '6b': (('446 Hz', 420 * 340 / 320), ('397 Hz', 420 * 340 / 360), ('49', 49))}
    yield 'lag-phy-104', 2, {
        '1a': (('18.0 cm', 24 / 1.33), ('49.7°', dg(1.33 * sin(rad(35))))), '1b': (('3.18 Hz', 20 / 2 / pi), ('0.10 J', 40 * .0025), ('1.0', 1)),
        '2a': (('0.20 m', 8 / 40), ('1.0', 1)), '2b': (('200 Hz', V / 1.7), ('600', 600)),
        '3a': (('10.9°', dg(.633 * .3)), ('5', int(1 / (.633 * .3)))), '3b': (('1.2 m/s', 1.2), ('0.0050', .005)),
        '4a': (('7.85 s', pi / .4), ('0.80 m', G / 3.5 ** 2)), '4b': (('3.5', .7 / (V / 1700)), ('2.5 W/m^2', 2.5)),
        '5a': (('13 rad/m', 13), ('3.0 m/s', 3), ('0.483 m', 2 * pi / 13), ('4', 4)), '5b': (('-80 cm', -80), ('-1.25', -1.25), ('0.267', 1 / 3.75)),
        '6a': (('375 m', 375), ('316', 316)), '6b': (('30', 30), ('124', 124), ('3.5', 3.5))}
    w = 40 * pi
    yield 'lag-phy-104', 3, {
        '1a': (('4.0 m/s', 4), ('1.05', pi / 3)), '1b': (('158 m/s', sqrt(25000)), ('2.0 m', sqrt(25000) / 79), ('90°', 90)),
        '2a': (('608 Hz', 640 * 323 / 340), ('6.0 m/s', 6), ('12 m/s', 12)), '2b': (('126 rad/s', w), ('5.03', w * .04), ('632 m/s^2', w * w * .04)),
        '3a': (('10.5 cm', im(10, 210)), ('20', 20)), '3b': ((f'2.99 {ex(8)} m/s', 2.45e9 * .122),),
        '4a': (('60 dB', 60), ('70', 70), ('1.86', 2 - .136)), '4b': (('32 N/m', 32), ('9.0 N/m', 9)),
        '5a': (('39', 2 * 1500 * .65 / 50),), '5b': (('10 kg/s', 10), ('6.0 rad/s', 6)),
        '6a': ((f'4.42 {ex(-19)} J', H * C / 450e-9), (f'1.24 {ex(8)} m/s', C / 2.42)), '6b': (('1.60', sin(rad(53)) * 2), ('4.0°', 4))}
    yield 'phs-122', 1, {
        '1a': (('5.0 m/s', 5), ('4.71 m/s', 33 / 7), ('3.0 m/s', 3), ('6.8 m', 6.8)), '1b': (('-30 cm', im(15, 10)), ('3', 3)),
        '2a': (('-0.083 m', .2 * cos(2)), ('-0.909 m/s', -sin(2))), '2b': ((f'6.3 {ex(-7)} m', 1.8e-3 * .35e-3),),
        '3a': (('10.4 cm', 12 * cos(rad(30))), ('180', 180)), '3b': (('10 rad/s', 10), ('6000 kg/s', 6000)),
        '4a': (('200 m', 200), ('2.0 m/s', 2), ('15.7 rad/m', 2 * pi / .4)), '4b': (('4.0 cm', 4), ('2.0 cm', 2), ('-3.64 cm', 4 * cos(2) + 2 * cos(3))),
        '5a': (('353 m/s', gas(310, .029)), ('294 Hz', gas(310, .029) / 1.2)), '5b': (('30 cm', im(12, 20)), ('1.5', 1.5)),
        '6a': (('3.0 rad/m', 3), ('340 m/s', 340), ('162 Hz', 1020 / 2 / pi), ('2.09 m', 2 * pi / 3)), '6b': (('6.0 W/m^2', 8 * .75), ('90°', 90))}
    b = sqrt(1e11 / 8500)
    yield 'phs-122', 2, {
        '1a': (('48', im(.8, .9) / .9 * 6),), '1b': (('300 m/s', 300), ('180 N', 180)),
        '2a': (('3.0', 3),), '2b': (('28.6°', quickest(1, 1.6, 50)), ('400 nm', 400)),
        '3a': (('0.41', .8 ** 4), ('0.17', .8 ** 8)), '3b': (('266', 266), ('827 Hz', 900 * 340 / 370)),
        '4a': ((f'5.70 {ex(-7)} m', sin(rad(20)) / 6e5), ('43.2°', dg(2 * sin(rad(20))))), '4b': (('10 rad/s', sqrt(.28 / .0028)), ('0.10 m', sqrt(.0064 + .0036))),
        '5a': (('3.09 rad/s', sqrt(25 * (3 - sqrt(5)) / 2)), ('8.09 rad/s', sqrt(25 * (3 + sqrt(5)) / 2))), '5b': ((f'9.95 {ex(-3)} W/m^2', 2 / 64 / pi), ('8.0', 8)),
        '6a': (('3430 m/s', b), ('6.86 m', b * .002)), '6b': (('40°', 40), ('41.8°', dg(1 / 1.5)))}
    yield 'phs-122', 3, {
        '1a': (('340 m/s', 340), ('0.005 m', .17 - .165)), '1b': (('1.52', 2 * sin(rad(49.45))), ('0.12°', .12)),
        '2a': (('0.10 m', .1), ('0.0133 m', 4 / sqrt(300 ** 2 + 400))), '2b': (('62.5 Hz', 30 * math.hypot(1 / .6, 1 / .8)),),
        '3a': (('20 cm', 20), ('5.0', 5)), '3b': (('10 rad/s', 10), ('12 rad/s', 12), ('3.14', pi)),
        '4a': (('4.0 m/s', 4), ('2.09 m', 2 * pi / 3)), '4b': (('4000 Hz', 50 / C * 2.4e10), ('0.060 m', .06)),
        '5a': (('3.52 Hz', sqrt(490) / 2 / pi),), '5b': (('62.5°', dg(1.33 / 1.5)), (f'6.98 {ex(-7)} m', C / 4.3e14)),
        '6a': (('4.0', 4), ('8.0', 8), ('2.0', 2)), '6b': (('37.5 cm', 37.5), ('2.67', 1 / .375))}


def draw():
    s = S(620, 130, 'Two joined blocks')
    blocks(s, 70, lab=('16 N/m', '4.5 N/m', '16 N/m'), m='¼ kg'), out(s, 'p104-1-blocks')
    s = S(480, 150, 'A closed tube')
    s.line(40, 40, 380, 40, INK, 3), s.line(40, 90, 380, 90, INK, 3), s.line(380, 38, 380, 92, INK, 6), s.dim(40, 112, 380, 112, '0.425 m', 16), out(s, 'p104-2-tube')
    s = S(560, 270, 'A heavy prism')
    prism(s, 250, 30, 200)
    P, q, a, D = bend(s, 250, 30, 200, 53, 1.5973, RED, 2.8, 120, 150)
    near(D, 46, .1)
    c = at(*P, 23, (250 - P[0]) / cos(rad(23)))
    s.line(*P, *at(*c, 23, 150), GREY, 1.6, '6 5'), s.line(*c, *q, GREY, 1.4, '6 5'), s.arc(*c, 92, a, 23, ORANGE), s.t(c[0] + 116, c[1] + 6, '46°', ORANGE, 17), s.t(250, 66, '60°', BLUE, 16), out(s, 'p104-3-prism')
    s = S(660, 200, 'Two polaroids')
    for x, a, t in ((180, 90, 'first'), (400, 60, 'turned by 30°')):
        s.circle(x, 90, 52, '#e2e8f0', INK), s.t(x, 172, t)
        for k in (-30, -15, 0, 15, 30):
            c = sqrt(50 ** 2 - k * k)
            m = at(x, 90, a + 90, k)
            s.line(*at(*m, a, c), *at(*m, a + 180, c), GREY, 1.6)
    s.arr(20, 90, 0, 100, None, ORANGE, w=9), s.t(66, 62, '16 W/m²', ORANGE, 15), s.arr(240, 90, 0, 100, None, ORANGE, w=5), s.arr(460, 90, 0, 90, '?', ORANGE, w=3), out(s, 'p122-1-polaroids')
    s = S(560, 260, 'A grating')
    for i in range(4):
        s.line(30 + 16 * i, 80, 30 + 16 * i, 180, ORANGE, 2)
    for i in range(12):
        s.rect(108, 70 + 10 * i, 6, 7, INK)
    s.arr(120, 130, 0, 250, '0', ORANGE), s.arr(120, 130, 20, 250, '1st order', ORANGE), s.arr(120, 130, -20, 250, '1st order', ORANGE), s.arc(120, 130, 120, 0, 20, INK), s.t(258, 112, '20.0°', INK, 14), s.t(60, 210, '600 lines per mm', GREY, 13), out(s, 'p122-2-grating')
    s = S(460, 320, 'The resonance tube')
    k = 400
    for x, L, t in ((90, .165, '0.165 m'), (300, .505, '0.505 m')):
        s.rect(x - 22, 60 + L * k, 44, 240 - L * k, '#bae6fd'), s.line(x - 22, 60, x - 22, 300, INK, 3), s.line(x + 22, 60, x + 22, 300, INK, 3), s.line(x - 23, 300, x + 23, 300, INK, 3), s.line(x - 7, 14, x - 7, 40, INK, 3), s.line(x + 7, 14, x + 7, 40, INK, 3), s.line(x - 8, 40, x + 8, 40, INK, 3), s.line(x, 40, x, 52, INK, 3), s.dim(x + 38, 60, x + 38, 60 + L * k, t, -8, RED), s.t(x + 18, 30, '500 Hz', GREY, 13, 'start')
    out(s, 'p122-3-tube')


if __name__ == '__main__':
    got = {(c, n): base.paper(n, c, TOPICS, g) for c, g in (('lag-phy-104', 'unilag-ccmas'), ('phs-122', 'old-unilag')) for n in (1, 2, 3)}
    for c, n, want in answers():
        assert sorted(want) == sorted(got[c, n]), (c, n, sorted(want), sorted(got[c, n]))
        for part, items in want.items():
            for it in items:
                ok(got[c, n][part], *it)
    draw()
    print(f'{base.FOUND} answers found in the papers')
