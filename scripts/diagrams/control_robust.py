"""Draw the pictures for control-theory lessons 25a (robust design with the root locus) and 65a
(adaptive control: MRAC and self-tuning regulators), asserting every number the lessons print first.

    python3 scripts/diagrams/control_robust.py      # run from the vault root

Output: control-theory/images/ct-25a-*.svg and ct-65a-*.svg. Closed-loop poles come from control_theory.roots
(Durand-Kerner) or the quadratic formula; root sensitivity is S = (K/s)(ds/dK), with ds/dK found
by differentiating the characteristic equation. Nothing is hand-placed except the labels.
"""
import cmath
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from svgkit import INK  # noqa: E402
from control_theory import ACCENT, BLUE, GREY, ORANGE, PURPLE, TRUE, Blocks, Plot, roots  # noqa: E402

PINK = '#db2777'
GREEN = '#16a34a'


def close(a, b, tol=0.005):
    return abs(a - b) <= tol * max(1.0, abs(b))


def quad(b, c):
    """Upper root of s^2 + b s + c = 0 (the one with Im >= 0, or the slower real root)."""
    d = cmath.sqrt(b * b - 4 * c)
    r1, r2 = (-b + d) / 2, (-b - d) / 2
    if abs(r1.imag) < 1e-12:
        return complex(max(r1.real, r2.real), 0)
    return r1 if r1.imag > 0 else r2


def zeta(s):
    return -s.real / abs(s)


def cubic_poles(K):
    """Closed-loop poles of K/(s(s+2)(s+6)) with unity feedback: s^3 + 8s^2 + 12s + K."""
    return roots([1, 8, 12, K])


def pair(rs):
    return [r for r in rs if r.imag > 1e-6][0]


# ---------- the allowed region ----------

def fig_region():
    zmin, smin = 0.5, 4.0
    th = math.acos(zmin)
    assert close(math.degrees(th), 60.0)
    pl = Plot(640, 420, (-9, 1.5), (-6, 6), 'The allowed region for zeta at least 0.5 and sigma at least 4: '
              'left of the line Re(s) = -4 and inside the 60-degree wedge; every pole must stay in it '
              'for every value the plant can take')
    pl.axes([-8, -6, -4, -2, 0], [-6, -4, -2, 0, 2, 4, 6], 'Re(s)', 'Im(s)', cross=True)
    # wedge edges: Im = +-|Re| tan(60)
    xs = [-9 + 0.05 * i for i in range(181)]
    xs = [x for x in xs if x <= 0]
    pl.curve(xs, [-x * math.tan(th) for x in xs], GREEN, 2.2, dash='6,4')
    pl.curve(xs, [x * math.tan(th) for x in xs], GREEN, 2.2, dash='6,4')
    pl.vline(-smin, GREEN, '6,4', 2.2)
    pl.label(-7.6, 0.6, 'allowed', GREEN, 14, 'start', weight='bold')
    pl.dot(-5, 2, BLUE, 6)
    pl.dot(-6.2, 3.1, BLUE, 6)
    pl.label(-5, 2, 'poles over the plant range', BLUE, 12, 'start', dx=10, dy=4)
    pl.dot(-1.5, 3.8, PINK, 6)
    pl.label(-1.5, 3.8, 'a pole outside: spec lost', PINK, 12, 'start', dx=10, dy=-6)
    pl.label(-smin, -5.4, 'Re(s) = -4', GREEN, 12, 'start', dx=6)
    pl.save('ct-25a-region.svg')


# ---------- worked example 1: gain margin from the locus ----------

def fig_we1():
    Ku = 8 * 12
    assert Ku == 96
    assert close(math.sqrt(12), 3.464)
    gm = Ku / 24
    assert gm == 4 and close(20 * math.log10(gm), 12.04)
    p24, p48 = pair(cubic_poles(24)), pair(cubic_poles(48))
    assert close(p24.real, -0.626) and close(p24.imag, 1.779)
    assert close(p48.real, -0.371) and close(p48.imag, 2.545)
    assert close(zeta(p24), 0.332) and close(zeta(p48), 0.144)
    real24 = [r.real for r in cubic_poles(24) if abs(r.imag) < 1e-6][0]
    assert close(real24, -6.749)
    assert close(20 * math.log10(96 / 48), 6.02)
    pl = Plot(700, 440, (-9, 4.5), (-5, 5), 'K/(s(s+2)(s+6)): the locus crosses the imaginary axis at K = 96, '
              '+-3.46j. At the nominal K = 24 the pair is -0.63+-1.78j; doubled to 48 it is -0.37+-2.54j, '
              'still stable but with zeta 0.14')
    pl.axes([-8, -6, -4, -2, 0], [-4, -2, 0, 2, 4], 'Re(s)', 'Im(s)', cross=True)
    Ks = [10 ** (-1 + 3.3 * i / 159) for i in range(160)]
    for K in Ks:
        for r in cubic_poles(K):
            if -9 <= r.real <= 1.5 and -5 <= r.imag <= 5:
                pl.dot(r.real, r.imag, GREY, 2.4)
    for p in (0, -2, -6):
        pl.cross(p, 0, TRUE, 6)
    pl.dot(p24.real, p24.imag, BLUE, 7)
    pl.label(p24.real, p24.imag, 'K = 24 (nominal)', BLUE, 12, 'end', dx=-10, dy=4, weight='bold')
    pl.dot(p48.real, p48.imag, ORANGE, 7)
    pl.label(p48.real, p48.imag, 'K = 48', ORANGE, 12, 'end', dx=-10, dy=-4, weight='bold')
    pl.dot(0, math.sqrt(12), PINK, 7)
    pl.label(0, math.sqrt(12), 'K = 96: unstable from here', PINK, 12, 'start', dx=10, dy=-6)
    pl.save('ct-25a-we1-margin.svg')


# ---------- worked example 2: a root contour for an uncertain parameter ----------

def fig_we2():
    w = math.sqrt(10)
    a_lo, a_hi = 1.0, 5.0
    s1, s5 = quad(a_lo, 10), quad(a_hi, 10)
    assert close(s1.real, -0.5) and close(s1.imag, 3.122)
    assert close(s5.real, -2.5) and close(s5.imag, 1.936)
    assert close(zeta(s1), 0.158) and close(zeta(s5), 0.791)
    a_need = 2 * 0.4 * w
    assert close(a_need, 2.53)
    assert close(abs(s1), w) and close(abs(s5), w)
    pl = Plot(640, 440, (-4.5, 1.5), (-4, 4), 's^2 + a s + 10 = 0 as a varies: the poles ride a circle of radius '
              '3.16. a = 1 gives -0.5+-3.12j (zeta 0.16), a = 5 gives -2.5+-1.94j (zeta 0.79); zeta 0.4 needs a at '
              'least 2.53')
    pl.axes([-4, -3, -2, -1, 0, 1], [-3, -2, -1, 0, 1, 2, 3], 'Re(s)', 'Im(s)', cross=True)
    a_all = [0.02 * i for i in range(0, 321)]
    for a in a_all:
        s = quad(a, 10)
        col = BLUE if a_lo <= a <= a_hi else GREY
        pl.dot(s.real, s.imag, col, 2.4)
        pl.dot(s.real, -s.imag, col, 2.4)
    pl.cross(0, w, TRUE, 6)
    pl.cross(0, -w, TRUE, 6)
    pl.ring(0, 0, TRUE, 6)
    pl.dot(s1.real, s1.imag, ORANGE, 7)
    pl.label(s1.real, s1.imag, 'a = 1', ORANGE, 12, 'start', dx=10, dy=-6, weight='bold')
    pl.dot(s5.real, s5.imag, ORANGE, 7)
    pl.label(s5.real, s5.imag, 'a = 5', ORANGE, 12, 'end', dx=-10, dy=-6, weight='bold')
    sn = quad(a_need, 10)
    pl.dot(sn.real, sn.imag, PINK, 6)
    pl.label(sn.real, sn.imag, 'a = 2.53, zeta 0.4', PINK, 12, 'start', dx=10, dy=4)
    pl.legend([('the plant range a = 1 to 5', BLUE, None), ('outside the range', GREY, None)], 70, 40)
    pl.save('ct-25a-we2-contour.svg')
    # lesson exercise: 20/(s(s+a)), a from 2 to 6
    assert close(2 / (2 * math.sqrt(20)), 0.224) and close(6 / (2 * math.sqrt(20)), 0.671)
    assert close(math.sqrt(20), 4.472)


# ---------- worked examples 3 and 4: root sensitivity ----------

def sens(K, b=10.0):
    """Root sensitivity of s^2 + b s + K = 0 at gain K (upper pole)."""
    s = quad(b, K)
    dsdK = -1 / (2 * s + b)
    return s, (K / s) * dsdK


def fig_we3_4():
    s50, S50 = sens(50)
    assert close(s50.real, -5) and close(s50.imag, 5)
    assert close(S50.real, 0.5) and close(S50.imag, -0.5) and close(abs(S50), 0.707)
    d50 = S50 * s50 * 0.1
    assert close(d50.real, 0, 1e-6) and close(d50.imag, 0.5)
    e55 = quad(10, 55)
    assert close(e55.imag, 5.477)
    s26, S26 = sens(26)
    assert close(s26.imag, 1.0)
    assert close(S26.real, 0.5) and close(S26.imag, -2.5) and close(abs(S26), 2.550)
    d26 = S26 * s26 * 0.1
    assert close(d26.imag, 1.3)
    e286 = quad(10, 28.6)
    assert close(e286.imag, 1.897)
    assert close(abs(S26) / abs(S50), 3.606)
    # quiz: s^2 + 6s + 18
    s18, S18 = sens(18, 6)
    assert close(abs(S18), 0.707)

    for name, K0, s0, ds, ex, title in (
        ('ct-25a-we3-sensitivity.svg', 50, s50, d50, e55,
         'K/(s(s+10)) at K = 50: the pole -5+5j moves straight up. A 10% rise in K is predicted to move it by '
         '0.5j (to -5+5.5j); the exact pole at K = 55 is -5+5.48j'),
        ('ct-25a-we4-breakaway.svg', 26, s26, d26, e286,
         'The same loop at K = 26, just past the breakaway point at -5: the pole -5+1j is 3.6 times as '
         'sensitive. A 10% rise is predicted to move it by 1.3j; the exact pole at K = 28.6 is -5+1.90j')):
        pl = Plot(620, 420, (-10.5, 1), (-0.5, 7), title)
        pl.axes([-10, -8, -6, -4, -2, 0], [0, 2, 4, 6], 'Re(s)', 'Im(s)', cross=True)
        for i in range(0, 200):
            K = 0.5 * i
            s = quad(10, K)
            pl.dot(s.real, s.imag, GREY, 2.2)
            if abs(s.imag) > 1e-9:
                pl.dot(s.real, -s.imag, GREY, 2.2)
            else:
                lo = (-10 - cmath.sqrt(100 - 4 * K).real) / 2
                pl.dot(lo, 0, GREY, 2.2)
        pl.cross(0, 0, TRUE, 6)
        pl.cross(-10, 0, TRUE, 6)
        pl.dot(s0.real, s0.imag, BLUE, 7)
        pl.label(s0.real, s0.imag, f'K = {K0}', BLUE, 12, 'end', dx=-12, dy=14, weight='bold')
        tip = s0 + ds
        pl.curve([s0.real, tip.real], [s0.imag, tip.imag], ORANGE, 2.6)
        pl.arrow(tip.real, tip.imag, ds.real, ds.imag, ORANGE, 8)
        pl.dot(ex.real, ex.imag, PINK, 5)
        pl.label(ex.real, ex.imag, f'exact -5+{ex.imag:.2f}j', PINK, 12, 'start', dx=12, dy=8)
        pl.label(tip.real, tip.imag, f'predicted -5+{tip.imag:.2f}j', ORANGE, 12, 'end', dx=-12, dy=-4)
        pl.save(name)


# ---------- worked example 5: a nominal gain that keeps the spec over the range ----------

def fig_we5():
    # spec: zeta >= 0.5 and sigma >= 4 for K in [0.5 K0, 1.5 K0] on K/(s(s+10))
    K_hi = (10 / (2 * 0.5)) ** 2
    assert close(K_hi, 100)
    K_lo = 25 - (5 - 4) ** 2
    assert close(K_lo, 24)
    assert close(quad(10, 24).real, -4)
    K0_min, K0_max = K_lo / 0.5, K_hi / 1.5
    assert close(K0_min, 48) and close(K0_max, 66.67)
    K0 = 56
    for K, z in ((28, 0.945), (56, 0.668), (84, 0.546)):
        s = quad(10, K)
        assert close(s.real, -5) and close(zeta(s), z)
    assert close(quad(10, 84).imag, 7.681) and close(quad(10, 28).imag, 1.732)
    # lesson exercise: K/(s(s+8)), zeta >= 0.6, sigma >= 3, plant gain 0.6 to 1.4
    k_hi2 = (8 / (2 * 0.6)) ** 2
    k_lo2 = 16 - (4 - 3) ** 2
    assert close(k_hi2, 44.44) and close(k_lo2, 15)
    assert close(k_lo2 / 0.6, 25) and close(k_hi2 / 1.4, 31.75)
    # quiz: 6/sqrt(K) >= 0.6
    assert close((12 / (2 * 0.6)) ** 2, 100)

    th = math.acos(0.5)
    pl = Plot(640, 440, (-11, 1.5), (-9, 9), 'Nominal gain K0 = 56 on K/(s(s+10)), plant gain 0.5 to 1.5 times: '
              'the poles run from -5+-1.73j (K = 28) to -5+-7.68j (K = 84), all inside zeta >= 0.5 and left '
              'of Re(s) = -4')
    pl.axes([-10, -8, -6, -4, -2, 0], [-8, -4, 0, 4, 8], 'Re(s)', 'Im(s)', cross=True)
    xs = [-11 + 0.05 * i for i in range(221)]
    xs = [x for x in xs if x <= 0]
    pl.curve(xs, [-x * math.tan(th) for x in xs], GREEN, 2.0, dash='6,4')
    pl.curve(xs, [x * math.tan(th) for x in xs], GREEN, 2.0, dash='6,4')
    pl.vline(-4, GREEN, '6,4', 2.0)
    for i in range(0, 300):
        K = 0.5 * i
        s = quad(10, K)
        inside = 0.5 * K0 <= K <= 1.5 * K0
        col = BLUE if inside else GREY
        r = 3.2 if inside else 2.0
        pl.dot(s.real, s.imag, col, r)
        pl.dot(s.real, -s.imag, col, r)
    for K, txt in ((28, 'K = 28'), (56, 'K0 = 56'), (84, 'K = 84')):
        s = quad(10, K)
        pl.dot(s.real, s.imag, ORANGE, 6)
        pl.label(s.real, s.imag, txt, ORANGE, 12, 'start', dx=10, dy=4, weight='bold')
    pl.dot(-5, math.sqrt(75), PINK, 6)
    pl.label(-5, math.sqrt(75), 'K = 100: zeta = 0.5, the edge', PINK, 12, 'end', dx=-10, dy=-4)
    pl.cross(0, 0, TRUE, 6)
    pl.cross(-10, 0, TRUE, 6)
    pl.save('ct-25a-we5-range.svg')


# ================= lesson 65a: adaptive control =================

def fig65_mrac():
    b = Blocks(760, 330, 'MRAC: the reference model and the plant get the same command; the error e = y - ym '
               'drives the adjustment law, which retunes the controller gain theta')
    y = 210
    b.text(28, y + 5, 'uc')
    b.wire([(42, y), (150, y)])
    b.box(205, y, 110, 44, 'controller\ntheta')
    b.wire([(260, y), (330, y)], label='u')
    b.box(400, y, 140, 44, 'plant k G(s)\n(k unknown)')
    b.wire([(470, y), (560, y)], label='y')
    b.sum(573, y, signs={'w': '+', 'n': '−'})
    b.wire([(586, y), (650, y)], label='e')
    b.box(700, y, 92, 44, 'adjust\ntheta', fill='#fef3c7')
    b.wire([(700, y + 22), (700, 300), (205, 300), (205, y + 22)], label='new theta', at=1, dy=-6)
    b.dot(95, y)
    b.wire([(95, y), (95, 80), (330, 80)])
    b.box(400, 80, 140, 44, 'reference model\nk0 G(s)', fill='#dcfce7')
    b.wire([(470, 80), (573, 80), (573, y - 13)], label='ym', at=0)
    b.dot(520, 80)
    b.wire([(520, 80), (520, 40), (700, 40), (700, y - 22)], label='ym (for the MIT rule)', at=1)
    b.save('ct-65a-mrac.svg')


def fig65_we1():
    k0 = 2.0
    assert close(k0 / 4, 0.5) and close(k0 / 0.5, 4)
    ks = [0.25 + 0.02 * i for i in range(290)]
    pl = Plot(600, 380, (0, 6), (0, 6), 'The ideal controller gain theta* = k0/k for k0 = 2: a plant twice as strong '
              'needs half the gain (k = 4, theta* = 0.5); a plant a quarter as strong needs four times it '
              '(k = 0.5, theta* = 4)')
    pl.axes([0, 1, 2, 3, 4, 5, 6], [0, 1, 2, 3, 4, 5, 6], 'plant gain k', 'theta*')
    pl.curve(ks, [k0 / k for k in ks], BLUE, 2.4)
    for k in (4.0, 0.5, 2.0):
        pl.dot(k, k0 / k, ORANGE, 6)
        pl.label(k, k0 / k, f'k = {k:g}, theta* = {k0 / k:g}', ORANGE, 12, 'start', dx=10, dy=-6, weight='bold')
    pl.save('ct-65a-we1-ideal.svg')


def fig65_we2():
    g, e, ym, dt = 0.5, 0.3, 1.2, 0.1
    d = -g * e * ym * dt
    assert close(d, -0.018)
    assert close(-0.4 * (-0.5) * 2 * 0.05, 0.02)
    assert close(-1 * 0.2 * 1 * 0.1, -0.02)
    es = [-1 + 0.01 * i for i in range(201)]
    pl = Plot(600, 380, (-1, 1), (-0.8, 0.8), 'The MIT rule dtheta/dt = -gamma e ym with gamma = 0.5, ym = 1.2: '
              'a positive error (output too big) lowers theta. At e = 0.3 the rate is -0.18, so a 0.1 s step '
              'changes theta by -0.018')
    pl.axes([-1, -0.5, 0, 0.5, 1], [-0.6, -0.3, 0, 0.3, 0.6], 'error e = y - ym', 'dtheta/dt', cross=True)
    pl.curve(es, [-g * x * ym for x in es], BLUE, 2.4)
    pl.dot(e, -g * e * ym, ORANGE, 7)
    pl.label(e, -g * e * ym, 'e = 0.3: rate -0.18', ORANGE, 12, 'start', dx=10, dy=4, weight='bold')
    pl.label(-0.95, 0.65, 'output too small: raise theta', INK, 12, 'start')
    pl.label(0.95, -0.7, 'output too big: lower theta', INK, 12, 'end')
    pl.save('ct-65a-we2-mit.svg')


def fig65_we3():
    gamma, k, k0, th0 = 0.25, 4.0, 2.0, 1.0
    a = gamma * k * k0
    assert close(a, 2)
    ths = k0 / k
    th = lambda t: ths + (th0 - ths) * math.exp(-a * t)
    assert close(th(1), 0.5677) and close(4 * th(1) - 2, 0.2707)
    assert close(1 / a, 0.5)
    # check the closed form against Euler steps of the MIT rule
    t, x, h = 0.0, th0, 1e-4
    while t < 1 - 1e-12:
        e = k * x - k0
        x += -gamma * e * k0 * h
        t += h
    assert close(x, th(1), 1e-3)
    assert close(0.1 * 5 * 2, 1)
    ts = [0.01 * i for i in range(301)]
    pl = Plot(620, 380, (0, 3), (0, 2.2), 'MRAC with gamma = 0.25, plant gain 4, model gain 2: theta falls from 1 to '
              'its ideal 0.5 with time constant 0.5 s, and the error e = 2 exp(-2t) dies away with it')
    pl.axes([0, 0.5, 1, 1.5, 2, 2.5, 3], [0, 0.5, 1, 1.5, 2], 'time t (s)', 'value')
    pl.curve(ts, [th(t) for t in ts], BLUE, 2.4)
    pl.curve(ts, [k * th(t) - k0 for t in ts], ORANGE, 2.4)
    pl.hline(ths, GREY)
    pl.dot(1, th(1), BLUE, 6)
    pl.label(1, th(1), 'theta(1) = 0.568', BLUE, 12, 'start', dx=10, dy=-8, weight='bold')
    pl.dot(1, k * th(1) - k0, ORANGE, 6)
    pl.label(1, k * th(1) - k0, 'e(1) = 0.271', ORANGE, 12, 'start', dx=10, dy=-6, weight='bold')
    pl.legend([('controller gain theta', BLUE, None), ('error e = y - ym', ORANGE, None),
               ('ideal theta* = 0.5', GREY, '5,4')], 380, 40)
    pl.save('ct-65a-we3-converge.svg')


def fig65_we4():
    us, ys = [1, 2, 3], [2.1, 3.9, 6.2]
    suy = sum(u * y for u, y in zip(us, ys))
    suu = sum(u * u for u in us)
    assert close(suy, 28.5) and suu == 14
    b3 = suy / suu
    assert close(b3, 2.0357, 1e-4)
    P = 1 / suu
    u, y = 4, 8.1
    K = P * u / (1 + u * P * u)
    assert close(K, 0.13333, 1e-4)
    err = y - u * b3
    assert close(err, -0.0429, 0.01)
    b4 = b3 + K * err
    assert close(b4, 2.03, 1e-4) and close(b4, (suy + u * y) / (suu + u * u), 1e-9)
    P4 = P / (1 + u * P * u)
    assert close(P4, 1 / 30, 1e-9)
    assert close(2 / b4, 0.985, 1e-3)
    # exercise and quiz
    assert close((3.2 + 11.6) / 5, 2.96) and close(3 / 2.96, 1.0135, 1e-3)
    assert close((10 + 36) / 20, 2.3)
    pl = Plot(600, 380, (0, 4.6), (0, 9.5), 'Least squares on three samples gives b = 28.5/14 = 2.036; the fourth '
              'sample (4, 8.1) updates it recursively to 2.030, the same as refitting all four')
    pl.axes([0, 1, 2, 3, 4], [0, 2, 4, 6, 8], 'input u', 'output y')
    xs = [0, 4.6]
    pl.curve(xs, [b3 * x for x in xs], GREY, 2.0, dash='6,4')
    pl.curve(xs, [b4 * x for x in xs], BLUE, 2.4)
    for uu, yy in zip(us, ys):
        pl.dot(uu, yy, INK, 5)
    pl.dot(u, y, ORANGE, 7)
    pl.label(u, y, 'new sample (4, 8.1)', ORANGE, 12, 'end', dx=-10, dy=-8, weight='bold')
    pl.legend([('fit on 3 samples: b = 2.036', GREY, '6,4'), ('after the update: b = 2.030', BLUE, None)], 80, 40)
    pl.save('ct-65a-we4-rls.svg')


def routh_stable(c):
    """True when every root of the polynomial with coefficients c (highest first) is in the left half-plane."""
    return all(r.real < 0 for r in roots(c))


def bank_435():
    """Asserts every figure in the Check blocks of control-theory/ssg-435-question-bank.md."""
    # s^2(s+a) + K(s+1): break points solve 2s^2 + (3+a)s + 2a = 0, K = -s^2(s+a)/(s+1)
    Kat = lambda s, a: -s * s * (s + a) / (s + 1)
    assert (1 - 10) / 2 == -4.5 and (1 - 9) / 2 == -4 and (1 - 8) / 2 == -3.5
    assert 2 * 2.5 ** 2 - 13 * 2.5 + 20 == 0 and 2 * 16 - 13 * 4 + 20 == 0
    assert abs(Kat(-2.5, 10) - 31.25) < 1e-9 and abs(Kat(-4, 10) - 32) < 1e-9
    assert 12 ** 2 - 4 * 2 * 18 == 0 and abs(Kat(-3, 9) - 27) < 1e-9
    assert 11 ** 2 - 4 * 2 * 16 < 0
    # autopilot: s^4 + 3s^3 + 12s^2 + (K-16)s + K
    lo, hi = (59 - 3 * math.sqrt(17)) / 2, (59 + 3 * math.sqrt(17)) / 2
    assert round(lo, 1) == 23.3 and round(hi, 1) == 35.7
    for K, w in ((lo, 1.56), (hi, 2.56)):
        assert round(math.sqrt(3 * K / (52 - K)), 2) == w
    assert routh_stable([1, 3, 12, 30 - 16, 30]) and not routh_stable([1, 3, 12, 20 - 16, 20])
    assert not routh_stable([1, 3, 12, 40 - 16, 40])
    # s^4 + 12s^3 + 64s^2 + 128s + K
    Kc = 128 * (768 - 128) / 12 / 12
    assert round(Kc, 1) == 568.9 and round(math.sqrt(Kc / (640 / 12)), 2) == 3.27
    sb = [r.real for r in roots([1, 9, 32, 32]) if abs(r.imag) < 1e-9][0]
    assert round(sb, 3) == -1.577 and round(-(sb ** 4 + 12 * sb ** 3 + 64 * sb ** 2 + 128 * sb), 1) == 83.6
    # lead design numbers
    z = lambda os: -math.log(os) / math.sqrt(math.pi ** 2 + math.log(os) ** 2)
    assert round(z(0.16), 3) == 0.504 and round(1.8 / 10, 2) == 0.18
    assert 4 / (0.5 * 2) == 4 and 4 / (0.5 * 4) == 2 and round(4 * math.sqrt(0.75), 2) == 3.46
    # mass, spring, damper
    wn, zt = math.sqrt(40), 10 / (2 * math.sqrt(40))
    assert round(wn, 2) == 6.32 and round(zt, 2) == 0.79
    assert round(100 * math.exp(-zt * math.pi / math.sqrt(1 - zt ** 2)), 1) == 1.7
    assert 1 / (1 + 160 / 40) == 0.2 and routh_stable([1, 10 + 60, 40 + 200, 180])
    # Routh with two gains: boundary k2 = (k1^2 + 25)/(5 k1)
    for k1 in (0.5, 1, 3):
        b = (k1 ** 2 + 25) / (5 * k1)
        assert routh_stable([1, k1, b * 1.05, 5, 1]) and not routh_stable([1, k1, b * 0.95, 5, 1])
    # HIV loop
    Kh = (2.6817 * 0.11 - 0.0126) / (2.6817 * 520 - 10.3844)
    assert round(Kh * 1e4, 2) == 2.04
    hiv = lambda K: [1, 2.6817, 0.11 - 520 * K, 0.0126 - 10.3844 * K]
    assert routh_stable(hiv(0.95 * Kh)) and not routh_stable(hiv(1.05 * Kh)) and routh_stable(hiv(-1e-3))


def main():
    fig_region()
    fig_we1()
    fig_we2()
    fig_we3_4()
    fig_we5()
    fig65_mrac()
    fig65_we1()
    fig65_we2()
    fig65_we3()
    fig65_we4()
    bank_435()
    print('control_robust: all numbers asserted, pictures drawn')


if __name__ == '__main__':
    main()
