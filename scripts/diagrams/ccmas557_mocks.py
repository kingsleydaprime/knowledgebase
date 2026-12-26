"""Check the three LAG-SSG 557 mock exams (Computer Aided Control Systems Design), then draw their pictures.

    python3 scripts/diagrams/ccmas557_mocks.py

Run from the vault root. Papers: unilag-ccmas-systems-engineering/500l/lag-ssg-557-mock-exam-1.md to -3.md. Norms come from
robust_norms.py (swept and added up, not only the formulas). Output: control-theory/images/ssg557-*.svg.
"""
import cmath
import math

from calculus_117 import arrow
from intelligent_control import blend, chances, clip, learn
from mock_kit import BLUE, GREEN, GREY, INK, ORANGE, RED, SKY, Paper, Pic, axes, curve, drawn
from robust_norms import best, box, h2, hinf, room, second, size, summer

OUT = 'control-theory/images'
near = lambda a, b, tol=1e-9: abs(a - b) <= tol  # noqa: E731


def riccati(a, b, q, r):
    """(P, K, closed-loop pole); the positive root."""
    m = b * b / r
    P = (a + math.sqrt(a * a + m * q)) / m
    return P, b * P / r, a - b * b * P / r


def turns(L, R=1e4, n=400000):
    """Clockwise trips of L(jw) round -1, by adding up the turning, for w from -R to R."""
    f, tot, old = lambda w: L(1j * w) + 1, 0, None  # noqa: E731
    for i in range(n + 1):
        w = math.tan((2 * i / n - 1) * math.atan(R))
        z = f(w)
        if old is not None:
            tot += cmath.phase(z / old)
        old = z
    return -tot / (2 * math.pi)


def check():
    m1, m2, m3 = P = [Paper(f'unilag-ccmas-systems-engineering/500l/lag-ssg-557-mock-exam-{n}.md') for n in (1, 2, 3)]
    T = lambda L: L / (1 + L)  # noqa: E731
    # mock 1
    assert near(T(9), .9) and near(T(4.5), .818, 5e-4) and near(100 * (T(4.5) / T(9) - 1), -9.1, .05)
    m1.has('1a', '0.9', '0.818', '-9.1', '50%')
    lag = 4 * .1 / 2 * 180 / math.pi
    assert near(lag, 11.5, .05)
    m1.has('2a', '0.2', '11.5°', '38.5°')
    assert all(near(math.sin(2 * math.pi * 95 * k / 100), -math.sin(2 * math.pi * 5 * k / 100), 1e-9) for k in range(50))
    m1.has('2b', '5 Hz'), m1.has('2c', f'{5.12 / 256:g} V', '2 degrees')
    m1.has('3a', '4', f'{1 / 400:g}')
    assert riccati(2, 1, 5, 1) == (5, 5, -3)
    m1.has('3b', '5', '-3')
    assert near(hinf(([4], [1, 8]))[0], .5, 1e-6) and near(h2(([4], [1, 8]), n=20000), 1, 1e-4)
    m1.has('4a', '0.5', '1')
    assert near(.8 * .7 + .6 * .5, .86) and .8 * .7 + .5 > 1
    m1.has('4c', '0.86', '1.06'), m1.has('5b', '2', '5'), m1.has('5c', '2.5', '5', '-1.6')
    assert -2 * 2 + 4 == 0 and 2 * 2 - 5 + 1 == 0
    s = (clip((30 - 27) / 4), clip((27 - 26) / 4))
    assert s == (.75, .25) and blend(s, (60, 100)) == 70
    m1.has('6a', '0.75', '0.25', '70')
    assert all(near(a, b) for a, b in zip(chances((2, 5, 10)), (.625, .25, .125)))
    m1.has('6c', '0.625', '0.25', '0.125')
    # mock 2
    assert 12 / (1 + 5) == 2 and 12 / (1 + 11) == 1
    m2.has('1a', '2', '11')
    assert near(1 / abs(1 + 6 / (6j + 2)), .632, 5e-4)
    m2.has('1c', '0.632')
    u = 0
    for k, e in enumerate((4, 2, 1, 0)):
        o, u = u, u + .5 * e
        assert f'| {k} | {e} | {o:g} | {.5 * e:g} | {u:g} |' in m2['2a']
    assert riccati(0, .5, 1, 4) == (4, .5, -.25)
    m2.has('3a', '4', '0.5', '-0.25'), m2.has('3b', '36')
    f = second(1, 2, 17)
    assert near(f[0], .125) and near(f[1], .121, 5e-4) and near(hinf(([1], [1, 2, 17]))[0], f[0], 1e-6) and near(f[0] * 17, 2.1, .05) and near(hinf(([1], [1, 2, 17]))[1], 3.87, .03)
    m2.has('4a', '0.125', '0.121', '2.1')
    assert best(-1, 24, 1) == (4, 24)
    m2.has('4b', '4', '24')
    assert near(turns(lambda s: 3 / (s - 1)), -1, 1e-2) and near(turns(lambda s: .8 / (s - 1)), 0, 1e-2)
    m2.has('5a', '-2')
    Ms = 1 / .625
    assert near(Ms / (Ms - 1), 2.67, .005) and near(math.degrees(2 * math.asin(1 / (2 * Ms))), 36.4, .05)
    m2.has('5b', '1.6', '2.67', '36.4°')
    s = [min(a, b) for a in (.5, .5) for b in (.8, .2)]
    assert s == [.5, .2, .5, .2] and near(blend(s, (100, 60, 40, 0)), 58.6, .05)
    m2.has('6a', '1.4', '82', '58.6')
    u, w = learn((4, 2, 10), (3, -1), 24, .05)
    assert u == 20 and near(w[0], 4.6) and near(w[1], 1.8)
    m2.has('6b', '20', '4.6', '1.8')
    # mock 3
    assert (2 * 3 + 1, 3 + 3) == (7, 6) and (2 * 2 + 1, 2 + 3) == (5, 5)
    m3.has('1b', '7', '6', '1', '2')
    assert near(math.radians(45) / 3, .26, .005)
    m3.has('2b', '0.785', '0.26'), m3.has('2c', '5.5', '-1.5')
    for x, us in ((7, (-2, -2, -2, -1)), (5.5, (-2, -2, -1.5))):
        assert x + sum(us) == 0 and all(abs(v) <= 2 for v in us)
    L = -.5 + .5j
    assert near(abs(1 / (1 + L)), 1.41, .005) and near(abs(L / (1 + L)), 1)
    m3.has('3a', '1.41', '1')
    assert all(near(a * b, c) for a, b, c in ((.2, 1, .2), (.5, .6, .3), (4, .3, 1.2)))
    for K, two, top in ((2, 2, 1), (6, 3, .87)):
        r, sys = room(-2, 12, 1, K), (([math.sqrt(12)], [1, K + 2]), ([K], [1, K + 2]))
        assert near(r[1], two) and near(r[0], top, .005) and near(hinf(*sys)[0], r[0], 1e-6) and near(h2(*sys, n=20000) ** 2, r[1], 1e-3)
        m3.has('4a', two, top)
    assert best(-2, 12, 1) == (2, 6)
    lo, hi = 0, 4
    for v in (2, 1, 1.5, 1.25):
        assert v == (lo + hi) / 2
        lo, hi = (lo, v) if v >= 1.3 else (v, hi)
    assert (lo, hi) == (1.25, 1.5)
    m3.has('4c', '4', '0.4', '2.5')
    assert near(math.exp(-1), .37, .005) and near(math.exp(.5), 1.65, .005)
    m3.has('5a', '0.37', '1.65')
    G = lambda K: lambda s: K / (s * (s + 1) * (s + 3))  # noqa: E731
    z = G(6)(1j * 3 ** .5)
    assert near(z.real, -.5) and near(z.imag, 0) and near(G(24)(1j * 3 ** .5).real, -2)
    # closed-loop poles on the right, by Routh: s^3 + 4s^2 + 3s + K is stable for 0 < K < 12
    assert 4 * 3 > 6 and 4 * 3 < 24
    m3.has('5b', '-0.5', '-2', '12')
    low, med = (1, .5, 0, 0, 0), (0, .5, 1, .5, 0)
    mu = [max(min(a, .3), min(b, .7)) for a, b in zip(low, med)]
    assert mu == [.3, .5, .7, .5, 0] and near(sum(mu), 2) and near(blend(mu, (0, 25, 50, 75, 100)), 42.5)
    m3.has('6a', '85', '42.5')
    pictures()
    drawn(P)


def pictures():
    s = Pic(720, 250, 'The loop of the roof tank')
    summer(s, 120, 90), arrow(s, 20, 90, 103, 90, INK, 2.2), arrow(s, 135, 90, 208, 90, INK, 2.2), box(s, 210, 62, 120, 56, 'controller', c='#ffedd5', e=ORANGE)
    arrow(s, 330, 90, 418, 90, INK, 2.2), box(s, 420, 62, 150, 56, 'pump and tank', '(the plant)'), arrow(s, 570, 90, 710, 90, INK, 2.2), arrow(s, 495, 18, 495, 59, RED, 2.4)
    s.line(640, 90, 640, 200, INK, 2.2), arrow(s, 640, 200, 432, 200, INK, 2.2), box(s, 320, 174, 110, 52, 'sensor', c='#dcfce7'), s.line(320, 200, 120, 200, INK, 2.2), arrow(s, 120, 200, 120, 107, INK, 2.2)
    s.t(56, 78, 'wanted level', GREY, 13), s.t(171, 78, 'error', GREY, 13), s.t(374, 78, 'speed', GREY, 13), s.t(675, 78, 'level', GREY, 13), s.t(506, 32, 'open taps (disturbance)', RED, 14, 'start')
    s.save('ssg557-m1-tank.svg', OUT)

    s = Pic(560, 290, 'Warm and hot')
    P = axes(s, 56, 230, 480, 165, (20, 34), (0, 1.1), range(20, 35, 2), [0, .25, .5, .75, 1], 'temperature (°C)', 'membership', fy=lambda v: f'{v:g}')
    for pts, c, lab, at in ((((20, 0), (22, 0), (26, 1), (30, 0), (34, 0)), ORANGE, 'warm', 26), (((20, 0), (26, 0), (30, 1), (34, 1)), RED, 'hot', 32)):
        s.path('M ' + ' L '.join('%.1f %.1f' % P(*p) for p in pts), c, 3), s.t(P(at, 0)[0], P(0, 1)[1] - 10, lab, c, 16)
    s.line(*P(27, 0), *P(27, .75), INK, 1.8, '5 4'), s.circle(*P(27, .75), 6, ORANGE), s.circle(*P(27, .25), 6, RED)
    s.t(P(27, 0)[0] + 12, P(0, .75)[1], '0.75', ORANGE, 15, 'start'), s.t(P(27, 0)[0] - 10, P(0, .25)[1] + 5, '0.25', RED, 15, 'end')
    s.save('ssg557-m1-fan.svg', OUT)

    s = Pic(500, 290, 'What the motor gets')
    P = axes(s, 50, 230, 420, 180, (0, 4), (0, 5), range(5), range(6), 'time (s)', 'u')
    us, pts = (1, 3, 4, 2), []
    for k, v in enumerate(us):
        pts += [P(k, v), P(k + 1, v)]
    s.path('M ' + ' L '.join(f'{x:.1f} {y:.1f}' for x, y in pts), BLUE, 3)
    for k, v in enumerate(us):
        s.circle(*P(k, v), 6, RED)
    s.save('ssg557-m2-hold.svg', OUT)

    s = Pic(580, 310, 'The wind on the footbridge')
    P = axes(s, 70, 250, 480, 195, (0, 10), (0, .14), range(0, 11, 2), [0, .05, .1], 'frequency (rad/s)', 'gain', fy=lambda v: f'{v:g}')
    curve(s, P, lambda w: size([1], [1, 2, 17], w), 0, 10, BLUE, 3), s.circle(*P(3.87, .125), 6, RED), s.t(P(4.3, 0)[0], P(0, .127)[1], 'top 0.125', RED, 15, 'start'), s.t(*P(.25, .045), 'steady 0.059', GREY, 14, 'start')
    s.save('ssg557-m2-bridge.svg', OUT)

    s = Pic(560, 420, 'The Nyquist plot of 3 over s minus 1')
    P = lambda a, b: (424 + 118 * a, 205 - 118 * b)  # noqa: E731
    s.line(*P(-3.4, 0), *P(.9, 0), INK, 1.4), s.line(*P(0, -1.6), *P(0, 1.6), INK, 1.4)
    Z = lambda w: 3 / (1j * w - 1)  # noqa: E731
    ws = [math.tan(i / 200 * math.pi / 2 * .9999) for i in range(201)]
    s.path('M ' + ' L '.join('%.1f %.1f' % P(Z(w).real, Z(w).imag) for w in ws), BLUE, 3)
    s.path('M ' + ' L '.join('%.1f %.1f' % P(Z(w).real, -Z(w).imag) for w in ws), BLUE, 2.4, dash='7 5')
    for w, q in ((.7, 1), (-1.4, 1), (-.7, 1), (1.4, 1)):
        a, b = Z(w), Z(w + .05)
        arrow(s, *P(a.real, a.imag), *P(b.real, b.imag), BLUE, 3)
    s.circle(*P(-1, 0), 7, RED), s.t(P(-1, 0)[0], P(0, 0)[1] - 14, '−1', RED, 16), s.circle(*P(-3, 0), 5, INK), s.t(P(-3, 0)[0] - 10, P(0, 0)[1] - 10, '−3', INK, 15, 'end')
    s.t(*P(-1.5, -1.8 + .55), 'positive frequencies', BLUE, 14)
    s.save('ssg557-m2-nyquist.svg', OUT)

    s = Pic(560, 360, 'Two gains on a Nyquist plot')
    P = lambda a, b: (455 + 150 * a, 110 - 90 * b)  # noqa: E731
    s.line(*P(-2.9, 0), *P(.5, 0), INK, 1.4), s.line(*P(0, -2.6), *P(0, .9), INK, 1.4)
    for K, c, lab, at in ((6, GREEN, 'K = 6', (-1.12, -1.6)), (24, ORANGE, 'K = 24', (-2.35, -1.0))):
        pts = [K / (1j * w * (1j * w + 1) * (1j * w + 3)) for w in [.4 * (400 / .4) ** (i / 500) for i in range(501)]]
        s.path('M ' + ' L '.join('%.1f %.1f' % P(z.real, z.imag) for z in pts if z.imag > -2.6 and z.real > -2.9), c, 3), s.circle(*P(-K / 12, 0), 5, c)
        s.t(*P(*at), lab, c, 15, 'end')
    s.t(P(-.5, 0)[0], P(0, 0)[1] + 22, '−0.5', GREEN, 14, 'start'), s.t(P(-2, 0)[0], P(0, 0)[1] - 12, '−2', ORANGE, 14, 'end')
    s.circle(*P(-1, 0), 7, RED), s.t(P(-1, 0)[0], P(0, 0)[1] + 26, '−1', RED, 16)
    s.save('ssg557-m3-nyquist.svg', OUT)

    s = Pic(560, 290, 'The balance point of two cut sets')
    P = axes(s, 56, 230, 480, 165, (0, 100), (0, 1.1), range(0, 101, 25), [0, .3, .5, .7, 1], 'setting (%)', 'membership', fy=lambda v: f'{v:g}')
    lo, me = (lambda v: clip(1 - v / 50)), (lambda v: clip(1 - abs(v - 50) / 50))
    f = lambda v: max(min(lo(v), .3), min(me(v), .7))  # noqa: E731
    s.poly([P(v, f(v)) for v in range(101)] + [P(0, 0)], '#bbf7d0', GREEN, 2.5, .8)
    curve(s, P, lo, 0, 50, BLUE, 1.8, dash='6 4'), curve(s, P, me, 0, 100, ORANGE, 1.8, dash='6 4')
    s.t(*P(9, .93), 'low', BLUE, 15, 'start'), s.t(*P(57, .93), 'medium', ORANGE, 15, 'start'), s.line(*P(42.5, 0), *P(42.5, .7), RED, 2.4, '7 4'), s.t(*P(44, .25), '42.5%', RED, 15, 'start')
    s.save('ssg557-m3-centroid.svg', OUT)


if __name__ == '__main__':
    check()
