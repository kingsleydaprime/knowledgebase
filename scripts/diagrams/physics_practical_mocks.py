"""Check every number and mark in the PHS 123 and PHY 107 mock exams, then draw their pictures.

    python3 scripts/diagrams/physics_practical_mocks.py

Run from the vault root. Papers: old-unilag-systems-engineering/100l/phs-123-mock-exam-1.md to -3.md and
unilag-ccmas-systems-engineering/100l/phy-107-mock-exam-1.md to -3.md. Every answer is worked out here on its own, then
looked for in the solution. Output: physics/images/phs123-*.svg and phy107-*.svg.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ssg141_mocks as base  # noqa: E402
from calculus_100 import BLUE, GREEN, GREY, INK, ORANGE, RED, Plot  # noqa: E402
from lab_100 import PHYS, circuit, dial, flat, graph, mean, near, rad, resonance, screen, sd, shown, sin, sqrt, squares  # noqa: E402
from ssg141_mocks import has  # noqa: E402
from svgkit import Svg  # noqa: E402

PI, G = math.pi, 9.8
TOPICS = ('11-the-theory-of-errors', '12-the-theory-of-errors-2', 'physics/03-', 'physics/24-', 'physics/25-', 'physics/26-', 'physics/27-')


def old(n):
    return base.paper(n, 'phs-123', TOPICS)


def new(n):
    return base.paper(n, 'phy-107', TOPICS, 'unilag-ccmas')


def eta(r, ds, dl, v):
    """Viscosity from Stokes' law; r in mm."""
    return 2 * (r / 1000) ** 2 * G * (ds - dl) / (9 * v)


def sines(deg):
    return [round(sin(rad(a)), 3) for a in deg]


def curve(name, title, pts, xr, yr, xt, yt, xlab, ylab, extra=None):
    """A smooth curve through measured points."""
    from lab_100 import curve_through
    s = Svg(520, 330, title)
    p = Plot(s, (62, 40, 425, 230), xr, yr, xt, yt, xlab=' ')
    curve_through(s, p, *zip(*pts))
    for x, y in pts:
        p.dot(x, y)
    if extra:
        extra(p)
    s.text(260, 316, xlab, size=14, weight='600'), s.text(14, 24, ylab, size=14, anchor='start', weight='600')
    s.save(name, PHYS)


def phs1():
    p = old(1)
    rho = 4 * 176 / (PI * 2 ** 2 * 8)
    shown(rho, '7.00'), shown(100 / 176, '0.57'), near(.57 + 2 * 1 + .5, 3.07), shown(.0307 * 7, '0.215'), has(p['1a'], r'7.0 \pm 0.2', 'diameter')
    t = [12.3, 12.6, 12.4, 12.5, 12.2, 12.4]
    near(mean(t), 12.4), shown(sd(t), '0.141'), shown(sd(t) / sqrt(6), '0.058'), has(p['1b'], '12.4 s', '0.14', r'12.40 \pm 0.06')
    m, _ = graph('phs123-m1-boyle.svg', 'Pressure against 1/volume', [.1, .08, .0625, .05, .04], [200, 160, 126, 99, 80], (0, 0), (.1, 200), (0, .115), (0, 230), (0, .02, .04, .06, .08, .1), (50, 100, 150, 200), '1/V (per cm³)', 'pressure (kPa)', '0.100', '200 kPa')
    near(m, 2000), near(m / 40, 50), has(p['2a'], '2000', '50 kPa')
    near((4.10 - 3.94) / 2, .08), shown(4 * PI ** 2 / 4.02, '9.82'), shown(100 * .08 / 4.02, '2.0'), shown(.02 * 9.82, '0.2'), has(p['2b'], r'9.8 \pm 0.2')
    m, _ = graph('phs123-m1-ohm.svg', 'Voltage against current', [.05, .1, .15, .2, .25], [1.1, 1.9, 3.0, 4.1, 4.9], (0, 0), (.25, 5), (0, .29), (0, 5.8), (0, .05, .1, .15, .2, .25), range(1, 6), 'current (A)', 'voltage (V)', '0.25 A', '5.0 V')
    near(m, 20), has(p['3a'], '20')
    screen('phs123-m1-scope.svg', 'A wave to read', [(lambda x: 3.5 * sin(2 * PI * x / 5), '#4ade80')], '0.2 V/div and 0.4 ms/div')
    near(3.5 * .2, .7), near(5 * .4, 2), shown(.7 / sqrt(2), '0.49'), has(p['3b'], '0.7 V', '2 ms', '500 Hz', '0.49 V')
    l, t2 = [.25, .36, .49, .64, .81], squares([20.1, 24.1, 28.1, 32.1, 36.1])
    assert t2 == [1.01, 1.45, 1.97, 2.58, 3.26], t2
    m, _ = graph('phs123-m1-pend.svg', 'T² against length', l, t2, (0, 0), (.81, 3.26), (0, .92), (0, 3.7), (0, .2, .4, .6, .8), (1, 2, 3), 'length (m)', 'T² (s²)', '0.81 m', '3.26 s²')
    shown(m, '4.02'), shown(4 * PI ** 2 / 4.02, '9.82'), has(p['4a'], '9.82')
    near(150 * (75 - 49) / (49 - 10), 100), has(p['4b'], '100 g')
    near(2 * (.665 - .215), .9), shown(384 * .9, '346'), near(90 / 4 - 21.5, 1), has(p['5a'], '0.90 m', '346 m/s', '1.0 cm')
    near(.2 * 4200 + .12 * 400, 888), near(888 * 10, 8880), near(.3 * 66, 19.8), shown(8880 / 19.8, '448'), has(p['5b'], '448')
    near(1 / (1 / 20 + 1 / 30), 12), near(1 / (1 / 12 - 1 / 36), 18), near(30 / 20, 1.5), has(p['6a'], '12 cm', '1.5', '18 cm')
    near(.3 / 8, .0375), shown(eta(1.5, 7800, 900, .0375), '0.90'), has(p['6b'], '0.90')


def phs2():
    p = old(2)
    near((5 - 4.6) / 2, .2), near((.02 + .02) / 2, .02), near(100 * .02 / .2, 10), has(p['1a'], r'0.20 \pm 0.02', r'10\%')
    near(.68 * 400, 272), near(.025 * 400, 10), near(.2 / .05, 4), has(p['1b'], 272, 10, r'4\sigma')
    h, q = [4, 9, 16, 25], [10, 15, 20, 25]
    x, y = [round(math.log10(v), 3) for v in h], [round(math.log10(v), 3) for v in q]
    assert x == [.602, .954, 1.204, 1.398] and y == [1.0, 1.176, 1.301, 1.398]
    m, c = graph('phs123-m2-log.svg', 'log Q against log h', x, y, (.602, 1.0), (1.398, 1.398), (0, 1.55), (0, 1.6), (0, .4, .8, 1.2), (.4, .8, 1.2, 1.6), 'log h', 'log Q', None, None, extra=lambda s, p: p.dot(0, .699, 'intercept 0.699', RED, dy=26))
    near(m, .5), near(c, .699, 1e-3), shown(10 ** c, '5.0'), has(p['2a'], '0.5', 5)
    m, c = graph('phs123-m2-cell.svg', 'Voltage against current for a battery', [.5, 1, 1.5, 2, 2.5], [5.6, 5.2, 4.79, 4.42, 4.0], (0, 6), (2.5, 4), (0, 2.9), (0, 7), (0, .5, 1, 1.5, 2, 2.5), range(1, 7), 'current (A)', 'voltage (V)', None, None,
                 extra=lambda s, p: (p.dot(0, 6, '6.0 V', RED), p.text(1.3, 6.25, '2.5 A', GREEN), p.text(2.72, 5, '−2 V', GREEN)))
    near(m, -.8), near(c, 6), has(p['2b'], '6.0 V', '0.8')
    dial('phs123-m2-meter.svg', 'An ammeter to read', 5, 10, 2.6, ('0', '1', '2', '3', '4', '5'), 'A')
    near(1 * 2.6 / 5, .52), near(100 * 2.6 / 5, 52), shown(100 * .05 / 2.6, '1.9'), has(p['3a'], '0.52 A', '2.6 A', '52 mA', r'1.9\%')
    screen('phs123-m2-scope.svg', 'Two waves to compare', [(lambda x: 2.5 * sin(2 * PI * x / 6), '#4ade80'), (lambda x: 1.5 * sin(2 * PI * (x - 1) / 6), '#f87171')], '10 V/div and 2 ms/div. Green: X. Red: Y.')
    near(6 * 2, 12), shown(1 / .012, '83'), near(2.5 * 10, 25), shown(25 / sqrt(2), '17.7'), near(360 / 6, 60), has(p['3b'], '25 V', '17.7 V', '83 Hz', '60')
    ms, t2 = [.2, .4, .6, .8, 1.0], squares([9.5, 13.0, 15.8, 18.1, 20.2])
    assert t2 == [.23, .42, .62, .82, 1.02], t2
    m, c = graph('phs123-m2-spring.svg', 'T² against mass', ms, t2, (0, .03), (1.0, 1.02), (0, 1.12), (0, 1.2), (0, .2, .4, .6, .8, 1.0), (.2, .4, .6, .8, 1.0), 'mass (kg)', 'T² (s²)', None, '0.99 s²', extra=lambda s, p: p.text(.5, .1, '1.0 kg', GREEN))
    near(m, .99), shown(4 * PI ** 2 / .99, '39.9'), shown(.03 / .99, '0.030'), has(p['4a'], '39.9 N/m', '0.03 kg')
    m, _ = graph('phs123-m2-friction.svg', 'Friction against normal force', [5, 10, 15, 20], [1.3, 2.4, 3.8, 5.0], (0, 0), (20, 5), (0, 23), (0, 5.8), (0, 5, 10, 15, 20), range(1, 6), 'normal force (N)', 'friction (N)', '20 N', '5.0 N')
    near(m, .25), has(p['4b'], '0.25')
    fs = [44, 46, 48, 49, 50, 51, 52, 54, 56]
    a = [round(8 / sqrt(1 + (25 * (f - 50) / 50) ** 2), 1) for f in fs]
    assert a == [2.5, 3.6, 5.7, 7.2, 8.0, 7.2, 5.7, 3.6, 2.5], a
    resonance('phs123-m2-resonance.svg', 'A resonance curve', fs, a, 50, 48, 52, 5.66, (43, 57), (0, 9), (44, 46, 48, 50, 52, 54, 56), (2, 4, 6, 8), 'frequency (Hz)', 'amplitude (mm)')
    shown(.707 * 8, '5.66'), near(50 / 4, 12.5), has(p['5a'], '50 Hz', '12.5')
    m, _ = graph('phs123-m2-oil.svg', 'Temperature against time', [0, 100, 200, 300, 400], [20.0, 26.1, 31.9, 38.0, 44.0], (0, 20), (400, 44), (0, 450), (15, 48), (0, 100, 200, 300, 400), (20, 30, 40), 'time (s)', 'temperature (°C)', '400 s', '24 °C')
    near(m, .06), near(24 * 2.5 / (.5 * .06), 2000), has(p['5b'], '2000', 'too big')
    si, sr = sines([20, 30, 40, 50, 60]), sines([15, 22, 29, 35, 40.5])
    assert sr == [.259, .375, .485, .574, .649], sr
    m, _ = graph('phs123-m2-snell.svg', 'sin i against sin r', sr, si, (0, 0), (.6, .8), (0, .75), (0, 1.02), (0, .2, .4, .6), (.2, .4, .6, .8, 1.0), 'sin r', 'sin i', '0.60', '0.80')
    shown(m, '1.33'), has(p['6a'], '1.33')
    near(.25 / 12.5, .02), shown(eta(2, 2500, 1260, .02), '0.54'), has(p['6b'], '0.02 m/s', '0.54')


def phs3():
    p = old(3)
    T = 89.8 / 50
    near(T, 1.796), shown(4 * PI ** 2 * .8 / T ** 2, '9.79'), near(100 * .002 / .8, .25), shown(100 * .3 / 89.8, '0.33'), near(.25 + 2 * .33, .91), shown(.0091 * 9.79, '0.09'), shown(100 * .3 / 1.796, '17'), has(p['1a'], r'9.79 \pm 0.09', r'17\%')
    near(sqrt(4 ** 2 + 3 ** 2), 5), near(2 ** 2 * 10, 40), near(.05 * 40, 2), near(sqrt(.04 ** 2 + .03 ** 2), .05), near(.06 / .05, 1.2), has(p['1b'], r'40 \pm 2', 'they agree')
    has(p['2a'], r'\frac{4\pi^2}{k}', r'\frac1f', r'\frac{VI}{mc}', r'\log k')
    m, c = graph('phs123-m3-length.svg', 'Length of a spring against load', [1, 2, 3, 4, 5], [12.4, 14.9, 17.6, 20.0, 22.4], (0, 10), (4, 20), (0, 5.8), (0, 26), range(0, 6), (5, 10, 15, 20, 25), 'load (N)', 'length (cm)', None, '10 cm', extra=lambda s, p: (p.dot(0, 10, None, RED), p.text(2, 8.2, '4 N', GREEN), p.text(.85, 6.2, 'intercept 10 cm', RED)))
    near(m, 2.5), near(c, 10), near(100 / m, 40), near((16 - 10) / m, 2.4), has(p['2b'], '10 cm', '40 N/m', '2.4 N')
    V, I = [1, 2, 4, 8, 12], [.5, .8, 1.25, 1.6, 2.0]
    assert [round(v / i, 1) for v, i in zip(V, I)] == [2, 2.5, 3.2, 5, 6]
    curve('phs123-m3-lamp.svg', 'Current against voltage for a car lamp', [(0, 0)] + list(zip(V, I)), (0, 13), (0, 2.3), range(0, 13, 2), (.5, 1, 1.5, 2), 'voltage (V)', 'current (A)')
    has(p['3a'], '2.0', '6.0', 'does not')
    screen('phs123-m3-scope.svg', 'A click and its echo', [(lambda x: 3 * math.exp(-((x - 1) / .12) ** 2) + 1.4 * math.exp(-((x - 7) / .12) ** 2), '#4ade80')], '1 ms/div. The first spike is the click, the second is its echo.')
    near(340 * .006 / 2, 1.02), near(-3 * .5, -1.5), has(p['3b'], '1.5 V', '6 ms', '1.02 m')
    m, _ = graph('phs123-m3-moments.svg', 'Balancing distance against distance', [5, 10, 15, 20], [8.0, 16.1, 23.9, 32.0], (0, 0), (20, 32), (0, 23), (0, 37), (0, 5, 10, 15, 20), (10, 20, 30), 'distance of X (cm)', 'distance of 50 g (cm)', '20 cm', '32 cm')
    near(m, 1.6), near(m * 50, 80), has(p['4a'], '80 g')
    f = [288, 320, 384, 480, 512]
    inv, ls = [round(1000 / v, 2) for v in f], [.288, .258, .212, .168, .156]
    assert inv == [3.47, 3.12, 2.6, 2.08, 1.95]
    m, c = graph('phs123-m3-tube.svg', 'Tube length against 1/f', inv, ls, (0, -.012), (4, .334), (0, 4.4), (-.04, .38), (1, 2, 3, 4), (.1, .2, .3), '1/f (thousandths of a second)', 'length (m)', None, None, extra=lambda s, p: (p.dot(0, -.012, 'intercept −0.012 m', RED, dx=8, dy=-16), p.text(3.55, .14, '0.346 m', GREEN)))
    near(m, .0865), near(4 * 86.5, 346), has(p['5a'], '346 m/s', '1.2 cm')
    ex = [88.0 - 28, 76.0 - 28, 66.4 - 28, 58.7 - 28, 52.6 - 28]
    assert all(abs(b / a - .8) < .002 for a, b in zip(ex, ex[1:]))
    shown(.8 * 24.6, '19.7'), near(28 + 19.7, 47.7)
    curve('phs123-m3-cool.svg', 'A cooling curve', list(zip((0, 4, 8, 12, 16, 20), (88, 76, 66.4, 58.7, 52.6, 47.7))), (0, 22), (0, 95), range(0, 21, 4), (20, 40, 60, 80), 'time (minutes)', 'temperature (°C)', lambda p: (p.seg(0, 28, 22, 28, GREEN), p.text(17, 18, 'room: 28 °C', GREEN)))
    has(p['5b'], '0.80', '47.7')
    u, v = [20, 25, 30, 45, 60], [60, 37.5, 30, 22.5, 20]
    a, b = [round(1 / x, 3) for x in u], [round(1 / x, 3) for x in v]
    assert a == [.05, .04, .033, .022, .017] and b == [.017, .027, .033, .044, .05], (a, b)
    m, c = graph('phs123-m3-lens.svg', '1/v against 1/u', a, b, (0, .067), (.067, 0), (0, .078), (0, .08), (0, .02, .04, .06), (.02, .04, .06, .08), '1/u (per cm)', '1/v (per cm)', None, None, end=.067, extra=lambda s, p: (p.dot(0, .067, '0.067', RED), p.dot(.067, 0, None, RED), p.text(.069, .008, '0.067', RED)))
    shown(1 / c, '15'), has(p['6a'], '15 cm')
    m, _ = graph('phs123-m3-stokes.svg', 'Terminal speed against radius squared', [1, 2.25, 4, 9], [.0252, .0560, .1005, .2245], (0, 0), (8, .2), (0, 10), (0, .26), range(0, 11, 2), (.05, .1, .15, .2, .25), 'r² (mm²)', 'terminal speed (m/s)', '8 mm²', '0.200 m/s')
    near(m * 1e6, 25000), shown(2 * G * 6900 / (9 * 25000), '0.60'), has(p['6b'], '0.60')


def phy1():
    p = new(1)
    near(6 / .5, 12), shown(100 * .1 / 6, '1.7'), near(100 * .01 / .5, 2), shown(.037 * 12, '0.44'), near(6 * .5, 3), shown(.037 * 3, '0.11'), has(p['1a'], r'12.0 \pm 0.4', r'3.0 \pm 0.1')
    d = [3.46, 3.48, 3.47, 3.49, 3.45]
    near(mean(d), 3.47), shown(sd(d), '0.016'), shown(sd(d) / sqrt(5), '0.007'), near(3.47 + .02, 3.49), has(p['1b'], r'3.490 \pm 0.007')
    m, _ = graph('phy107-m1-trolley.svg', 'Distance against time squared', [1, 2.25, 4, 6.25, 9], [.41, .89, 1.60, 2.52, 3.60], (0, 0), (9, 3.6), (0, 10.2), (0, 4.1), range(0, 11, 2), (1, 2, 3, 4), 'time² (s²)', 'distance (m)', '9 s²', '3.6 m')
    near(m, .4), has(p['2a'], '0.8')
    m, _ = graph('phy107-m1-ohm.svg', 'Voltage against current', [0, .0102, .0198, .030, .0401], [0, 1.5, 3, 4.5, 6], (0, 0), (.04, 6), (0, .046), (0, 6.9), (0, .01, .02, .03, .04), range(1, 7), 'current (A)', 'voltage (V)', '0.040 A', '6.0 V')
    near(m, 150), has(p['3a'], '150')
    w = lambda n: (lambda x: 2 * sin(2 * PI * x / n))  # noqa: E731
    screen('phy107-m1-scope.svg', 'A wave to read', [(w(2.5), '#4ade80')], '5 V/div and 4 ms/div'), screen('phy107-m1-scope2.svg', 'The same wave, spread out', [(w(5), '#4ade80')], '5 V/div and 2 ms/div', [(1.25, 2.6, 6.25, 2.6, '5 div')])
    near(2.5 * 4, 10), near(1 / .01, 100), shown(10 / sqrt(2), '7.1'), near(10 / 2, 5), has(p['3b'], '10 V', '100 Hz', '7.1 V', '5 divisions')
    m, _ = graph('phy107-m1-hooke.svg', 'Extension against load', [1, 2, 3, 4, 5], [4.1, 7.9, 12.0, 16.1, 20.0], (0, 0), (5, 20), (0, 5.8), (0, 23), range(0, 6), (5, 10, 15, 20), 'load (N)', 'extension (cm)', '5 N', '20 cm')
    near(100 / m, 25), near(2 * PI * sqrt(.4 / 25), .795, 1e-3), shown(20 * 2 * PI * sqrt(.4 / 25), '15.9'), has(p['4a'], '25 N/m', '15.9 s')
    near((50 * 40 + 100 * 20) / 40, 100), has(p['4b'], '100 g')
    near(4 * (.19 + .01), .8), near(340 / .8, 425), has(p['5a'], '425 Hz')
    near(.5 * 400 * 50, 10000), near((500 - 40) / .25, 1840), near(.1 * 400, 40), has(p['5b'], '1840')
    si, sr = sines([20, 30, 40, 50, 60]), sines([12.5, 18, 23.5, 28.5, 33])
    assert sr == [.216, .309, .399, .477, .545], sr
    m, _ = graph('phy107-m1-snell.svg', 'sin i against sin r', sr, si, (0, 0), (.5, .8), (0, .62), (0, 1.0), (0, .1, .2, .3, .4, .5), (.2, .4, .6, .8), 'sin r', 'sin i', '0.50', '0.80')
    near(m, 1.6), has(p['6a'], '1.6')
    v = 2 * .001 ** 2 * G * 6900 / (9 * .8)
    shown(v, '0.0188'), shown(.25 / .0188, '13.3'), near(v, .01878, 1e-5), has(p['6b'], '0.0188 m/s', '13.3 s', '4 times')


def phy2():
    p = new(2)
    near(12 * 8, 96), shown(100 / 120, '0.83'), near(100 * .1 / 8, 1.25), near(.83 + 1.25, 2.08), shown(.0208 * 96, '2.0'), near(2 * 20, 40), near(2 * .2, .4), has(p['1a'], r'96 \pm 2', r'40.0 \pm 0.4')
    near(.6 / 3, .2), near((.6 / .1) ** 2, 36), near(50 - 1.2, 48.8), near(50 + 1.2, 51.2), has(p['1b'], '0.2 g', 36, '48.8', '51.2')
    m, _ = graph('phy107-m2-light.svg', 'Brightness against 1/d²', [25, 16, 6.25, 4], [498, 322, 124, 81], (0, 0), (25, 500), (0, 28.5), (0, 570), range(0, 26, 5), (100, 200, 300, 400, 500), '1/d² (per m²)', 'brightness (lux)', '25 per m²', '500 lux')
    near(m, 20), near(m / 1 ** 2, 20), has(p['2a'], '20')
    near((11 - 2) / 6, 1.5), near(2 + 1.5 * 5, 9.5), has(p['2b'], '1.5', '2 m/s', '9.5 m/s')
    near(50 * 4.5 / 5, 45), near(9 / .045, 200), has(p['3a'], '45 mA', '200')
    screen('phy107-m2-scope.svg', 'Two waves to compare', [(lambda x: 3 * sin(2 * PI * x / 4), '#4ade80'), (lambda x: 1.5 * sin(2 * PI * (x - 1) / 4), '#f87171')], '1 V/div and 1 ms/div. Green: P. Red: Q.')
    near(1 / .004, 250), near(360 / 4, 90), has(p['3b'], '250 Hz', '6 V', '3 V', '90')
    m, c = graph('phy107-m2-friction.svg', 'Friction against added load', [2, 4, 6, 8, 10], [2.8, 3.6, 4.4, 5.2, 6.0], (0, 2), (10, 6), (0, 11.5), (0, 7), range(0, 11, 2), range(1, 7), 'added load (N)', 'friction (N)', '10 N', '4 N', extra=lambda s, p: p.dot(0, 2, 'intercept 2 N', RED, dy=30))
    near(m, .4), near(c / m, 5), has(p['4a'], '0.4', '5 N')
    near(36 / 20, 1.8), shown(4 * PI ** 2 * .8 / 1.8 ** 2, '9.75'), shown(4 * PI ** 2 * .79 / 1.8 ** 2, '9.63'), has(p['4b'], '9.75', '9.63')
    near(2 * (.525 - .17), .71), shown(480 * .71, '341'), near(71 / 4 - 17, .75), near(52.5 + 35.5, 88), has(p['5a'], '341 m/s', '0.75 cm', '88.0 cm')
    near(40 * 300, 12000), shown(12000 / (.8 * 39), '385'), shown(.9 * 12000 / (.8 * 39), '346'), has(p['5b'], '385', '346')
    near(6 / 2, 3), near(3 * 16, 48), near(1 / (1 / 16 + 1 / 48), 12), has(p['6a'], '48 cm', '12 cm')
    m, _ = graph('phy107-m2-stokes.svg', 'Terminal speed against radius squared', [4, 9, 16, 25], [.0081, .0179, .0322, .0499], (0, 0), (25, .05), (0, 28), (0, .057), range(0, 26, 5), (.01, .02, .03, .04, .05), 'r² (mm²)', 'terminal speed (m/s)', '25 mm²', '0.050 m/s')
    near(m * 1e6, 2000), shown(2 * G * 1240 / (9 * 2000), '1.35'), has(p['6b'], '1.35')


def phy3():
    p = new(3)
    shown(2 * 2 / .64 ** 2, '9.77'), near(100 * .01 / 2, .5), shown(100 * .01 / .64, '1.6'), near(.5 + 2 * 1.6, 3.7), shown(.037 * 9.77, '0.36'), has(p['1a'], r'9.8 \pm 0.4')
    d = [4.8, 5.0, 5.2, 5.0, 4.9, 5.1]
    near(mean(d), 5), shown(sd(d), '0.141'), shown(sd(d) / sqrt(6), '0.058'), shown(.6745 * .141, '0.095'), has(p['1b'], r'5.00 \pm 0.06', '0.095')
    x, y = [round(math.log10(v), 3) for v in (2, 4, 6, 8)], [round(math.log10(v), 3) for v in (.8, 3.2, 7.2, 12.8)]
    assert x == [.301, .602, .778, .903] and y == [-.097, .505, .857, 1.107], (x, y)
    m, c = graph('phy107-m3-log.svg', 'log P against log V', x, y, (.301, -.097), (.903, 1.107), (0, 1.05), (-.9, 1.4), (0, .2, .4, .6, .8, 1.0), (-.5, .5, 1.0), 'log V', 'log P', None, '1.204', extra=lambda s, p: p.dot(0, -.699, 'intercept −0.699', RED, dy=4))
    near(m, 2), near(c, -.699, 1e-9), shown(10 ** c, '0.20'), has(p['2a'], 2, '0.2')
    near((49.5 - 45.5) / 2, 2), shown(100 * 2 / 47, '4.3'), near(3 / 2, 1.5), has(p['2b'], r'47 \pm 2', r'4.3\%', 'agree')
    m, c = graph('phy107-m3-cell.svg', 'Voltage against current for two cells', [.1, .3, .5, .7, .9], [2.9, 2.71, 2.5, 2.3, 2.09], (0, 3), (1, 2), (0, 1.15), (0, 3.5), (0, .2, .4, .6, .8, 1.0), range(1, 4), 'current (A)', 'voltage (V)', None, None, extra=lambda s, p: (p.dot(0, 3, '3.0 V', RED), p.text(.5, 3.12, '1.0 A', GREEN), p.text(1.08, 2.5, '−1 V', GREEN)))
    near(m, -1), near(c, 3), has(p['3a'], '3.0 V', '1.0')
    screen('phy107-m3-scope.svg', 'The output of a transformer', [(lambda x: 3.4 * sin(2 * PI * x / 4), '#4ade80')], '5 V/div and 5 ms/div')
    near(3.4 * 5, 17), shown(17 / sqrt(2), '12.0'), near(1 / .02, 50), has(p['3b'], '17 V', '12.0 V', '50 Hz')
    near(.2 * (27 / 18) ** 2, .45), shown(4 * PI ** 2 * .2 / .9 ** 2, '9.7'), has(p['4a'], '0.45 kg', '9.7 N/m')
    near(4.5 / 15, .3), near(.3 * 20, 6), has(p['4b'], '0.30', '6 N')
    fs = [160, 180, 190, 195, 200, 205, 210, 220, 240]
    a = [round(12 / sqrt(1 + (20 * (f - 200) / 200) ** 2), 1) for f in fs]
    assert a == [2.9, 5.4, 8.5, 10.7, 12.0, 10.7, 8.5, 5.4, 2.9], a
    resonance('phy107-m3-resonance.svg', 'A resonance curve', fs, a, 200, 190, 210, 8.48, (155, 245), (0, 13.5), range(160, 241, 20), (3, 6, 9, 12), 'frequency (Hz)', 'response (V)')
    shown(.707 * 12, '8.5'), near(200 / 20, 10), has(p['5a'], '200 Hz', 10)
    curve('phy107-m3-cool.svg', 'Soup cooling', [(0, 90), (6, 60), (12, 45), (18, 37.5)], (0, 20), (0, 98), range(0, 19, 6), (30, 60, 90), 'time (minutes)', 'temperature (°C)', lambda p: (p.seg(0, 30, 20, 30, GREEN), p.text(4, 21, 'room: 30 °C', GREEN)))
    near(30 + 60 / 4, 45), near(30 + 60 / 8, 37.5), has(p['5b'], '45', '18 minutes')
    shown(sin(rad(35)) / sin(rad(22.5)), '1.50'), shown(math.degrees(math.asin(sin(rad(50)) / 1.5)), '30.7'), has(p['6a'], '1.50', '30.7')
    near(.4 / 10, .04), shown(eta(1.5, 7800, 1260, .04), '0.80'), near(2 * 2 + 3, 7), shown(.07 * .8, '0.06'), has(p['6b'], r'0.80 \pm 0.06')


if __name__ == '__main__':
    circuit('mock-circuit.svg', 'The circuit for a voltage and current experiment', 'R', 'ammeter in series, voltmeter in parallel')
    s = Svg(460, 250, 'The forces on a ball at terminal velocity')
    from lab_100 import arrow
    s.rect(130, 20, 200, 215, '#fef9c3', INK, 1.6), s.circle(230, 125, 24, '#94a3b8', INK)
    arrow(s, 230, 149, 230, 222, INK, 3), s.text(244, 215, 'weight', size=14, anchor='start', weight='700'), arrow(s, 218, 103, 218, 62, BLUE, 3), s.text(208, 70, 'upthrust', size=14, color=BLUE, anchor='end', weight='700')
    arrow(s, 242, 103, 242, 48, GREEN, 3), s.text(254, 56, 'drag', size=14, color=GREEN, anchor='start', weight='700'), s.save('mock-ball.svg', PHYS)
    for f in (phs1, phs2, phs3, phy1, phy2, phy3):
        f()
    print(f'PHS 123 and PHY 107 mocks: marks add up, {base.FOUND} answers found, every topic in every paper')
