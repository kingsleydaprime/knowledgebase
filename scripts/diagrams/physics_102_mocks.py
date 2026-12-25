"""Check every number and mark in the PHY 102 and PHS 121 mock exams, then draw their pictures.

    python3 scripts/diagrams/physics_102_mocks.py

Run from the vault root. Papers: unilag-ccmas-systems-engineering/100l/phy-102-mock-exam-1.md to -3.md, and
old-unilag-systems-engineering/100l/phs-121-mock-exam-1.md to -3.md. Every answer is worked out here on its own, then looked for
in the solution. Output: physics/images/p102-*.svg and p121-*.svg.
"""
import math
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ssg141_mocks as base  # noqa: E402
from physics_102 import BLUE, GREEN, GREY, INK, METAL, ORANGE, RED, SKY, WATER, S, arrow, grad, near, out, pvplot  # noqa: E402
from physics_102_fluids import OIL, pipe, tank, utube  # noqa: E402

pi, sqrt = math.pi, math.sqrt
TOPICS = tuple(f'physics/{n}-' for n in ('04', '05', '06', '07', '08', '28', '29', '09', '10', '11', '12', '30'))
R, K, G, P0, GAM = 8.31, 1.38e-23, 9.8, 1.01e5, .072


def ok(sol, text, value):
    """The value, rounded to the digits shown, equals the first number in the text, and the text stands in the solution."""
    m, e = re.match(r'([-+]?[\d.]+)(?: \\times 10\^\{?(-?\d+))?', text).groups()
    v = value / 10 ** int(e or 0)
    places = len(m.partition('.')[2])
    slack = .5 * 10 ** -places if places or not m.endswith('0') else .005 * abs(v)
    assert abs(float(m) - v) <= slack * 1.001 + 1e-9, (text, value)
    base.has(sol, text)


def papers():
    for c, g in (('phy-102', 'unilag-ccmas'), ('phs-121', 'old-unilag')):
        for n in (1, 2, 3):
            yield c, n, base.paper(n, c, TOPICS, g)


def rms(*v):
    return sqrt(sum(x * x for x in v) / len(v))


def answers():
    A = 1e-3 ** 2 * pi / 4
    yield 'phy-102', 1, {
        '1a': (('25 °C', 7.25 / 29 * 100), ('298 K', 298), ('77 °F', 77)), '1b': (('6.43 cm^3', 300 * 2 * 300 / 28000),),
        '2a': (('412 m/s', sqrt(3 * R * 300 / .044)), ('1200', 1200)), '2b': (('320 W', 12 / (.15 / 6 + .02 / 1.6)), ('1.15 \\times 10^6', 320 * 3600)),
        '3a': (('600 J', 1.2e5 * 5e-3), ('1500 J', 1500), ('-900', -900)), '3b': (('0.40', 1 - 300 / 500), ('2400 J', 2400), ('5600 J', 5600)),
        '4a': (('1.2 \\times 10^8 Pa', 60 / 5e-7), ('6.0 \\times 10^{-4}', 60 / 5e-7 / 2e11), ('1.5 \\times 10^{-3} m', 60 * 2.5 / (5e-7 * 2e11)), ('0.045 J', 30 * 1.5e-3)),
        '4b': (('400 N', 12000 / 30), ('60', 60)), '5a': (('2670 kg/m^3', 12 / 4.5 * 1000), ('800 kg/m^3', 3600 / 4.5)), '5b': (('9.0 m/s', 9), ('144000 Pa', 180000 - 500 * 72)),
        '6a': (('0.049 m', 2 * GAM / (9800 * 3e-4)),), '6b': (('3.0 N', .3 * .04 * 250), ('3000', 1000 * .15 * .02 / 1e-3))}
    yield 'phy-102', 2, {
        '1a': (('1.2 kg/m^3', 3e5 / 25e4),), '1b': (('252000 J', .8 * 4200 * 75), ('126', 126), ('0.10 kg', 2000 * 113 / 2.26e6)),
        '2a': (('200 W', 200), ('700', 700)), '2b': (('100 °C', (200 * 120 + 50 * 20) / 250), ('16 W', 200 * 1e-3 * 20 / .25)),
        '3a': (('24.1 mol', 6e4 / (R * 300)), ('14.4 mol', 3.6e4 / (R * 300)), ('0.46 kg', 3.6e4 / (R * 300) * .032)), '3b': (('480 J', 160 * 3),),
        '4a': (('5.6 m/s', sqrt(2 * G * 1.6)), ('1.12 \\times 10^{-3} m^3/s', 2e-4 * 5.6)), '4b': (('1.0 \\times 10^5 Pa', 4000 / .04), ('0.050', .05), ('1.5 mm', 1.5)),
        '5a': (('0.030 m/s', 2e-6 * 6900 * G / 4.5),), '5b': (('0.20', 400 / 2000), ('1600', 1600)),
        '6a': (('3.01 \\times 10^5 Pa', 1025 * G * 30), ('4.02 \\times 10^5', 1025 * G * 30 + P0)), '6b': (('8.0 Pa', .12 / .015), ('1.70 \\times 10^{-4} J', .03 * 8 * pi * .015 ** 2))}
    yield 'phy-102', 3, {
        '1a': (('22.5 W', .025 * 1.2 * 30 / .04), ('1.93 kg', 22.5 * 28800 / 336000)), '1b': (('75.5 °Z', 75.5), ('50 °C', 50)),
        '2a': (('300', 300), ('320 kPa', 320), ('220', 220), ('0.0625', 20 / 320)), '2b': (('1210', 452000 / 373), ('+1', 3 - 2)),
        '3a': (('70 J', 70), ('75', 75)), '3b': (('350', 350), ('367 m/s', rms(200, 300, 400, 500)), ('6.83 \\times 10^{-21} J', 1.5 * K * 330), ('4', 4)),
        '4a': (('150 kg', 2000 * .25 - 350),), '4b': (('0.36 m', .056 / (800 * G * 2e-5)),), '5a': (('1.0 m/s', sqrt(7500 / 7500)), ('0.0080 m^3/s', .008)), '5b': (('0.050 Pa s', .6 * 5e-4 / .006),),
        '6a': (('80 N', 80), ('4.0 J', 4), ('20.4 m', 4 / (.02 * G))), '6b': (('39200 Pa', 39200), ('392000 N', 392000))}
    p2, v2 = P0 + 9800 * 20, 0
    yield 'phs-121', 1, {
        '1a': (('37.5 °C', 37.5), ('310.5', 310.5), ('99.5', 37.5 * 1.8 + 32)), '1b': (('500 J', 500), ('1000 J', 1000)),
        '2a': (('2.97 \\times 10^5 Pa', p2), ('2.04 litres', 6 * P0 / p2)), '2b': (('0.10 m/s', 1.2 * .002 / (.4 * .06)),),
        '3a': (('499 m/s', sqrt(3 * R * 400 / .04)),), '3b': (('7.85 \\times 10^{-7} m^2', A), ('1.15 \\times 10^8 Pa', 90 / A), ('3.8 mm', 90 * 4 / (A * 1.2e11) * 1000)),
        '4a': (('800 kg/m^3', 800), ('1568', 9800 * .16)), '4b': (('160 kW', 160), ('120', 120), ('12.8 kg', 16e4 * 3600 / 4.5e7)),
        '5a': (('4.8 °C', 1500 * .004 / (50 * .025)), ('0.60', .6)), '5b': (('6.0', 6), ('1.55 \\times 10^5 Pa', 25e4 + 500 * (2.25 - 36) - 78400)),
        '6a': (('3000 kg', 3000), ('0.35 m', 4200 / 12000)), '6b': (('2.4 \\times 10^{-4} m', 2 * GAM / (9800 * .06)), ('720 Pa', 2 * GAM / 2e-4))}
    v = 2 * 4e-10 * 9800 / (9 * 1.8e-5)
    yield 'phs-121', 2, {
        '1a': (('100 °C/m', 100), ('12 W', 400 * 3e-4 * 100), ('70', 70)), '1b': (('1360 m/s', sqrt(3 * P0 / .164)),),
        '2a': (('0.35', .35), ('0.50', .5), ('+0.375', 650 / 400 - 1000 / 800)), '2b': (('0.020', .02), ('10 cm^3', 10)),
        '3a': (('62 °C', (27 + 4) / .5), ('143.6', 62 * 1.8 + 32)), '3b': (('8.0 \\times 10^4 Pa', 13600 * G * .6), ('10.3 m', P0 / 9800)),
        '4a': (('20 cm^3', 20), ('16 cm^3', 16), ('8.0', 8)), '4b': (('130 kPa', 130), ('177 °C', 450 - 273)),
        '5a': (('780 Pa', .6 * (4900 - 3600)), ('11700', 11700)), '5b': (('3.0 \\times 10^{-3} N', .025 * .12), ('1.2 \\times 10^{-4}', .003 * .04)),
        '6a': (('0.048 m/s', v), ('207', 10 / v)), '6b': (('400 J', 400), ('180', 180))}
    near(200 * math.log(3), 220, 1), near(.025 * 2 * .06 * .04, .003 * .04)
    q = pi * 5e-4 ** 4 * 2000 / 8e-4
    yield 'phs-121', 3, {
        '1a': (('2410 mol', 6e6 / (R * 300)), ('69.8', 6e6 / (R * 300) * .029), ('3.2\\%', 100 * (1 - 300 / 310))), '1b': (('2000 W', 2000), ('9000', 9000)),
        '2a': (('40 °C', 38 / .95), ('59 °C', 59)), '2b': (('5.02 \\times 10^5 Pa', 1025 * G * 50), ('2.51 \\times 10^5 N', 1025 * G * 25)),
        '3a': (('40 W', 9.8 / (.24 + .005)), ('3920', 9.8 / .0025)), '3b': (('4.91 \\times 10^{-7} m^3/s', q), ('204 s', 1e-4 / q)),
        '4a': (('300', 300), ('324 m/s', rms(200, 200, 300, 500)), ('3', 3)), '4b': (('350', 350), ('0.70', .7), ('150', 150)),
        '5a': (('250', 250), ('-300', -300), ('180', 180), ('90', 90)), '5b': (('4.0 \\times 10^7 Pa', 2e4 / 5e-4), ('10 mm', 4e7 * 50 / 2e11 * 1000), ('100 J', 100), ('50000', 50000)),
        '6a': (('4.9 m/s', sqrt(2 * G * 1.225)), ('0.50 s', sqrt(2.45 / G)), ('2.45', 2.45)), '6b': (('0.026 m', .05 / (800 * G * 2.5e-4)),)}


def draw():
    s = S(420, 280, 'A bubble rises')
    tank(s, 40, 20, 260, 230, .92), s.circle(170, 222, 11, '#ffffff', BLUE), s.circle(170, 64, 11 * (6.43 / 2) ** (1 / 3), '#ffffff', BLUE), s.arr(170, 200, 90, 100, None, GREY), s.t(320, 70, '27 °C, 100 kPa: V = ?', RED, 15, 'start'), s.t(320, 228, '7 °C, 300 kPa: 2.0 cm³', BLUE, 15, 'start'), out(s, 'p102-1-bubble')
    s = S(620, 130, 'Two bars')
    s.rect(80, 14, 400, 74, '#fef3c7', GREY, 1.6), s.rect(80, 32, 200, 38, SKY, INK, 2), s.rect(280, 32, 200, 38, METAL, INK, 2), s.t(180, 56, 'aluminium'), s.t(380, 56, 'steel'), s.t(68, 56, '120 °C', RED, 15, 'end'), s.t(492, 56, '20 °C', BLUE, 15, 'start'), s.t(280, 112, 'joint: θ = ?', ORANGE), out(s, 'p102-2-bars')
    s, p = pvplot('x', 'A rectangular loop', (80, 30, 380, 210), (0, 5), (0, 340), (1, 4), (120, 280))
    a, b = p.P(1, 280), p.P(4, 120)
    s.rect(*a, b[0] - a[0], b[1] - a[1], '#e0f2fe', BLUE, 3), arrow(s, p.P(2.2, 0)[0], a[1], p.P(2.8, 0)[0], a[1], BLUE, 3), arrow(s, p.P(2.8, 0)[0], b[1], p.P(2.2, 0)[0], b[1], BLUE, 3), s.t(80, 276, 'p in kPa, V in litres', GREY, 13, 'start'), out(s, 'p102-2-loop')
    s = S(660, 230, 'A Venturi meter')
    pipe(s, 30, 100, 480, 110, 56, .28, .42, True), s.arr(60, 100, 0, 40, None, RED), s.arr(256, 100, 0, 90, None, RED), s.t(110, 180, '80 cm²'), s.t(300, 180, '20 cm²'), out(s, 'p102-3-venturi')
    s = S(420, 280, 'Oil and water in a U-tube')
    utube(s, 110, 4, 100, 206, 40, 40 + 128, WATER), s.rect(102, 10, 16, 160, OIL), s.line(102, 170, 118, 170, INK, 1.6), s.line(90, 170, 236, 170, GREY, 1.2, '5 4'), s.dim(86, 10, 86, 170, '20.0 cm of oil', 10), s.dim(236, 42, 236, 170, '16.0 cm of water', -10), out(s, 'p121-1-utube')
    s = S(560, 200, 'A wing')
    s.path('M 130 100 Q 170 40 280 62 Q 370 80 430 112 Q 280 118 170 116 Q 134 116 130 100 Z', INK, 2.4, METAL)
    s.path('M 40 74 Q 120 66 170 36 Q 230 8 330 40 Q 420 68 490 80', BLUE, 2.4), arrow(s, 470, 77, 492, 80, BLUE, 2.4), s.line(40, 140, 480, 140, BLUE, 2.4), arrow(s, 470, 140, 492, 140, BLUE, 2.4), s.t(504, 85, '70 m/s', BLUE, 15, 'start'), s.t(504, 145, '60 m/s', BLUE, 15, 'start'), s.arr(280, 60, 90, 54, None, RED, w=5), s.t(294, 14, 'lift', RED, 15, 'start'), out(s, 'p121-2-wing')
    s, p = pvplot('x', 'A cycle with three corners', (80, 30, 380, 210), (0, 4), (0, 2.6), (1, 3), (1, 2))
    p.seg(1, 2, 3, 2, BLUE, None, 3), p.seg(3, 2, 3, 2 / 3, GREEN, None, 3), p.curve(lambda v: 2 / v, 1, 3, RED, 3), arrow(s, *p.P(1.8, 2), *p.P(2.1, 2), BLUE, 3), arrow(s, *p.P(3, 1.5), *p.P(3, 1.25), GREEN, 3), arrow(s, *p.P(1.9, 2 / 1.9), *p.P(1.78, 2 / 1.78), RED, 3)
    for v, q, t, dx, dy in ((1, 2, 'A', -12, -8), (3, 2, 'B', 12, -8), (3, 2 / 3, 'C', 14, 10)):
        x, y = p.P(v, q)
        s.circle(x, y, 5, INK), s.t(x + dx, y + dy, t, INK, 16)
    s.t(80, 276, 'p in 10⁵ Pa, V in litres', GREY, 13, 'start'), out(s, 'p121-2-cycle')
    s = S(480, 240, 'A double window')
    for x in (170, 262):
        s.rect(x, 20, 24, 150, '#bae6fd', INK, 2)
    s.rect(194, 20, 68, 150, '#f8fafc', GREY, 1), s.t(228, 100, 'air'), s.arr(70, 60, 0, 90, None, RED, w=5), s.arr(292, 60, 0, 60, None, RED, w=3), s.dim(194, 186, 262, 186, '12 mm', 15), s.dim(170, 186, 194, 186, '', 15), s.t(150, 192, '4.0 mm', GREY, 13.5, 'end'), out(s, 'p121-3-window')
    s = S(560, 300, 'A jet from a tank')
    k = 100
    s.rect(40, 25, 120, 245, WATER), s.rope((40, 10), (40, 270), (160, 270), (160, 10), w=3.4), s.line(20, 270, 480, 270, INK, 2.4), s.rect(156, 142, 10, 10, WATER)
    s.path('M ' + ' L '.join(f'{162 + 4.9 * t * k:.1f} {147.5 + 4.9 * t * t * k:.1f}' for t in [i / 40 for i in range(21)]), '#60a5fa', 6), s.dim(26, 25, 26, 147, '1.225 m', 10), s.dim(26, 147, 26, 270, '1.225 m', 10), s.dim(162, 286, 162 + 245, 286, '?', 14, RED), s.arr(170, 130, 0, 60, 'v', RED), out(s, 'p121-3-jet')


if __name__ == '__main__':
    got = {(c, n): p for c, n, p in papers()}
    for c, n, want in answers():
        assert sorted(want) == sorted(got[c, n]), (c, n, sorted(want), sorted(got[c, n]))
        for part, items in want.items():
            for it in items:
                ok(got[c, n][part], *it)
    draw()
    print(f'{base.FOUND} answers found in the papers')
