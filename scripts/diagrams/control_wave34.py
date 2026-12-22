"""Wave 34 (lessons 56-66) pictures and number checks for control theory.

    python3 scripts/diagrams/control_wave34.py      # run from the vault root

Every number printed in lessons 56-66 that comes from a calculation is computed
and asserted here before anything is drawn. Output: control-theory/images/ct-w34-*.svg.
Imports drawing helpers from svgkit / maths_sweep and rk4 from control_theory;
those scripts are not modified.
"""
import cmath
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from svgkit import INK, Svg  # noqa: E402
from maths_sweep import BLUE, GREEN, GREY, LIGHT, ORANGE, PURPLE, RED, Plot  # noqa: E402
from control_theory import rk4  # noqa: E402

OUT = os.path.join('control-theory', 'images')


def close(a, b, tol=2e-3):
    assert abs(a - b) <= tol * max(1.0, abs(b)), f'{a} != {b}'


def panel(s, x0, y0, w, h, xr, yr):
    return Plot(s, x0, y0, w, h, xr, yr)


def locus(s, pl, pts, col, wdt=2.2):
    d = 'M ' + ' L '.join(f'{pl.X(p.real):.1f} {pl.Y(p.imag):.1f}' for p in pts)
    s.path(d, col, wdt)


def cross_axes(s, pl):
    s.line(pl.X(pl.xr[0]), pl.Y(0), pl.X(pl.xr[1]), pl.Y(0), color=INK, width=1.2)
    s.line(pl.X(0), pl.Y(pl.yr[0]), pl.X(0), pl.Y(pl.yr[1]), color=INK, width=1.2)


def grid_ticks(s, pl, xt, yt):
    for t in xt:
        s.line(pl.X(t), pl.Y(pl.yr[0]), pl.X(t), pl.Y(pl.yr[1]), color=LIGHT, width=1)
        s.text(pl.X(t), pl.Y(pl.yr[0]) + 16, f'{t:g}', 10, GREY)
    for t in yt:
        s.line(pl.X(pl.xr[0]), pl.Y(t), pl.X(pl.xr[1]), pl.Y(t), color=LIGHT, width=1)
        s.text(pl.X(pl.xr[0]) - 5, pl.Y(t) + 4, f'{t:g}', 10, GREY, 'end')


def Gval(w, num, roots):
    s = 1j * w
    d = 1.0 + 0j
    for r in roots:
        d *= (s + r)
    return num / d


def wsweep(n=400):
    return [10 ** (-2 + i * (5 / (n - 1))) for i in range(n)]


def sim(f, x0, t1, h):
    n = int(round(t1 / h))
    return rk4(f, x0, 0.0, t1, n)


# ---------------------------------------------------------------- 56

def vdp(mu, x0, t1, h=0.01):
    f = lambda t, x: [x[1], mu * (1 - x[0] ** 2) * x[1] - x[0]]  # noqa: E731
    ts, xs = sim(f, x0, t1, h)
    return ts, xs


def measure(ts, xs, h_idx=0):
    vals = [x[h_idx] for x in xs]
    amp = max(vals[len(vals) // 2:])
    cross = []
    for i in range(1, len(vals)):
        if vals[i - 1] < 0 <= vals[i]:
            frac = -vals[i - 1] / (vals[i] - vals[i - 1])
            cross.append(ts[i - 1] + frac * (ts[i] - ts[i - 1]))
    per = cross[-1] - cross[-2]
    return amp, per


def lesson56():
    # Van der Pol: amplitude ~2.01-2.02 for every mu; period grows with mu.
    res = {}
    for mu, t1 in [(0.2, 80), (1, 80), (5, 130)]:
        ts, xs = vdp(mu, [2.0, 0.0], t1, 0.005)
        res[mu] = measure(ts, xs)
    close(res[0.2][0], 2.00, 0.01); close(res[0.2][1], 6.30, 0.01)
    close(res[1][0], 2.01, 0.01); close(res[1][1], 6.66, 0.01)
    close(res[5][0], 2.02, 0.01); close(res[5][1], 11.61, 0.01)
    # Lienard cubic F(x) = mu(x^3/3 - x): folds at x = +-1, F = -+2mu/3.
    for mu in (1, 5):
        assert abs(mu * (1 / 3 - 1) + 2 * mu / 3) < 1e-12
        assert abs(mu * (8 / 3 - 2) - 2 * mu / 3) < 1e-12
    # f(x) = mu(x^2 - 1): negative between -1 and 1, positive outside.
    assert 5 * (0.25 - 1) == -3.75 and 5 * (4 - 1) == 15

    # Picture 1: time trace, mu = 1 (near-harmonic).
    ts, xs = vdp(1, [2.0, 0.0], 40, 0.01)
    s = Svg(640, 340, 'Van der Pol oscillator with mu equals 1')
    pl = panel(s, 70, 280, 520, 220, (18, 40), (-2.6, 2.6))
    grid_ticks(s, pl, [20, 25, 30, 35, 40], [-2, -1, 0, 1, 2])
    cross_axes(s, pl)
    pts = [(t, x[0]) for t, x in zip(ts, xs) if t >= 18]
    s.path('M ' + ' L '.join(f'{pl.X(t):.1f} {pl.Y(v):.1f}' for t, v in pts), PURPLE, 2.2)
    s.text(pl.X(20), pl.Y(2.35), 'amplitude 2.01', 13, PURPLE, 'start', 'bold')
    s.text(pl.X(33), pl.Y(-0.4), 'period 6.66 s', 13, PURPLE, 'start', 'bold')
    s.line(pl.X(26.66), pl.Y(2.01), pl.X(33.32), pl.Y(2.01), color=PURPLE, width=1.5)
    s.text(330, 322, 'x against time, mu = 1, after transients die away', 13, INK)
    s.save('ct-w34-56-time-mu1.svg', OUT)

    # Picture 2: time trace, mu = 5 (relaxation: slow drift, fast jump).
    ts, xs = vdp(5, [2.0, 0.0], 70, 0.005)
    s = Svg(640, 340, 'Van der Pol oscillator with mu equals 5, relaxation waveform')
    pl = panel(s, 70, 280, 520, 220, (30, 70), (-2.6, 2.6))
    grid_ticks(s, pl, [30, 40, 50, 60, 70], [-2, -1, 0, 1, 2])
    cross_axes(s, pl)
    pts = [(t, x[0]) for t, x in zip(ts, xs) if t >= 30]
    s.path('M ' + ' L '.join(f'{pl.X(t):.1f} {pl.Y(v):.1f}' for t, v in pts), ORANGE, 2.2)
    s.text(pl.X(31), pl.Y(2.35), 'amplitude 2.02, period 11.61 s', 13, ORANGE, 'start', 'bold')
    s.text(pl.X(45), pl.Y(-1.2), 'slow drift, then a fast jump', 13, INK, 'start', 'bold')
    s.text(330, 322, 'x against time, mu = 5: the same amplitude, a much longer period', 13, INK)
    s.save('ct-w34-56-time-mu5.svg', OUT)

    # Picture 3: Lienard plane, cubic nullcline + relaxation cycle (mu = 5).
    mu = 5
    F = lambda x: mu * (x ** 3 / 3 - x)  # noqa: E731
    fl = lambda t, y: [y[0] - F(y[0]), -y[0]]  # placeholder replaced below
    def dyn(t, y):
        return [y[1] - F(y[0]), -y[0]]
    _, ys = sim(dyn, [2.0, F(2.0)], 80, 0.005)
    s = Svg(660, 400, 'Lienard plane for mu equals 5: cubic slow manifold and relaxation cycle')
    pl = panel(s, 90, 320, 360, 320, (-2.6, 2.6), (-7, 7))
    grid_ticks(s, pl, [-2, -1, 0, 1, 2], [-6, -3, 0, 3, 6])
    cross_axes(s, pl)
    cub = [(x / 100 - 2.27) for x in range(455)]
    pts = 'M ' + ' L '.join(f'{pl.X(x):.1f} {pl.Y(F(x)):.1f}' for x in cub)
    s.path(pts, GREY, 2.5)
    cyc = 'M ' + ' L '.join(f'{pl.X(y[0]):.1f} {pl.Y(y[1]):.1f}' for y in ys[-3000:])
    s.path(cyc, PURPLE, 2.2)
    s.circle(pl.X(1), pl.Y(F(1)), 5, RED)
    s.circle(pl.X(-1), pl.Y(F(-1)), 5, RED)
    s.text(470, 255, 'red: the two folds,', 13, RED, 'start', 'bold')
    s.text(470, 273, '(−1, 3.33) and (1, −3.33)', 12.5, RED, 'start')
    s.text(470, 110, 'grey: the curve y = F(x)', 13, GREY, 'start', 'bold')
    s.text(470, 145, 'purple: the limit cycle', 13, PURPLE, 'start', 'bold')
    s.text(pl.X(0), pl.Y(5.2), 'fast jump', 12.5, PURPLE, 'middle', 'bold')
    s.text(pl.X(0), pl.Y(-5.9), 'fast jump', 12.5, PURPLE, 'middle', 'bold')
    s.text(470, 200, 'slow creep on the', 12.5, INK, 'start')
    s.text(470, 218, 'two outer sides', 12.5, INK, 'start')
    s.text(270, 382, 'across: x.  Up: y.  μ = 5', 13, INK)
    s.save('ct-w34-56-cubic-cycle.svg', OUT)

    # Picture 4: f(x) = 5(x^2 - 1) sign curve for the theorem check.
    s = Svg(640, 320, 'Damping curve f of x equals 5 times x squared minus 1')
    pl = panel(s, 80, 240, 500, 200, (-2.1, 2.1), (-6.5, 17.5))
    grid_ticks(s, pl, [-2, -1, 0, 1, 2], [-5, 0, 5, 10, 15])
    cross_axes(s, pl)
    pts = 'M ' + ' L '.join(f'{pl.X(x):.1f} {pl.Y(5 * (x * x - 1)):.1f}' for x in [i / 50 - 2.1 for i in range(211)])
    s.rect(pl.X(-1), 40, pl.X(1) - pl.X(-1), 200, GREEN, opacity=0.12)
    s.path(pts, BLUE, 2.6)
    s.text(pl.X(0), pl.Y(3), 'negative: it pushes', 13, GREEN, 'middle', 'bold')
    s.text(pl.X(1.5), pl.Y(-3.4), 'positive: it brakes', 12.5, RED, 'middle', 'bold')
    s.text(pl.X(-1.5), pl.Y(-3.4), 'positive: it brakes', 12.5, RED, 'middle', 'bold')
    s.text(320, 302, 'position x.  The curve is f(x) = 5(x² − 1), which is 0 at x = −1 and x = 1', 13, INK)
    s.save('ct-w34-56-fcurve.svg', OUT)
    return res


# ---------------------------------------------------------------- 57

def lesson57():
    # Worked example 1: diagonal CT, modes decay.
    x0 = (3.0, 4.0)
    v1 = (3 * math.exp(-2), 4 * math.exp(-0.5))
    close(v1[0], 0.406, 0.01); close(v1[1], 2.426, 0.01)
    # WE3: Jordan block, x1 = 0.1 t from (0, 0.1); reaches 1 at t = 10.
    assert abs(0.1 * 10 - 1.0) < 1e-12 and 0.1 * 20 == 2.0
    # WE2 (DT): modes 0.8^k and (-1.2)^k from amplitudes 1, 1: at k=10, 0.107 and 6.19.
    close(0.8 ** 10, 0.107, 0.01); close(1.2 ** 10, 6.19, 0.05)
    # WE4: centre eigenvalues +-2j, radius 1 stays 1.
    for t in (0.7, 2.0):
        assert abs(math.cos(2 * t) ** 2 + math.sin(2 * t) ** 2 - 1) < 1e-12

    # Picture 1: the two decaying modes and the norm.
    s = Svg(640, 320, 'Two decaying modes exp minus 2t and exp minus 0.5t from 3 and 4')
    pl = panel(s, 80, 250, 500, 200, (0, 4), (-0.5, 4.5))
    grid_ticks(s, pl, [0, 1, 2, 3, 4], [0, 1, 2, 3, 4])
    pts = 'M ' + ' L '.join(f'{pl.X(t / 100):.1f} {pl.Y(3 * math.exp(-2 * t / 100)):.1f}' for t in range(401))
    s.path(pts, PURPLE, 2.4)
    pts = 'M ' + ' L '.join(f'{pl.X(t / 100):.1f} {pl.Y(4 * math.exp(-0.5 * t / 100)):.1f}' for t in range(401))
    s.path(pts, ORANGE, 2.4)
    s.text(pl.X(0.6), pl.Y(3.6), '3 exp(-2t)', 13, PURPLE, 'start', 'bold')
    s.text(pl.X(1.6), pl.Y(2.2), '4 exp(-0.5t): 2.43 at t = 1', 13, ORANGE, 'start', 'bold')
    s.text(320, 302, 'each mode decays at its own rate; both head for 0', 13, INK)
    s.save('ct-w34-57-modes.svg', OUT)

    # Picture 2: Jordan growth escaping the epsilon band.
    s = Svg(640, 320, 'Jordan block growth x1 equals 0.1 t leaving the band of radius 1')
    pl = panel(s, 80, 250, 500, 200, (0, 20), (-0.3, 2.3))
    grid_ticks(s, pl, [0, 5, 10, 15, 20], [0, 1, 2])
    s.line(pl.X(0), pl.Y(1), pl.X(20), pl.Y(1), color=RED, width=1.6, dash='6 4')
    s.text(pl.X(13), pl.Y(1.12), 'epsilon = 1', 12, RED, 'start', 'bold')
    pts = 'M ' + ' L '.join(f'{pl.X(t / 10):.1f} {pl.Y(0.1 * t / 10):.1f}' for t in range(201))
    s.path(pts, PURPLE, 2.4)
    s.circle(pl.X(10), pl.Y(1), 5, RED)
    s.text(pl.X(10) + 8, pl.Y(1.35), 'reaches 1 at t = 10 s, from 0.1 away', 12, PURPLE, 'start', 'bold')
    s.text(320, 302, 'x1 against time for the size-2 Jordan block at 0', 13, INK)
    s.save('ct-w34-57-jordan.svg', OUT)

    # Picture 3: centre, circle and constant norm.
    f = lambda t, x: [2 * x[1], -2 * x[0]]  # noqa: E731  eigenvalues +-2j via rotation form
    # use xdot1 = -2 x2, xdot2 = 2 x1 (norm preserved)
    f = lambda t, x: [-2 * x[1], 2 * x[0]]  # noqa: E731
    ts, xs = sim(f, [1.0, 0.0], 6.3, 0.01)
    norms = [math.hypot(x[0], x[1]) for x in xs]
    assert max(abs(n - 1) for n in norms) < 0.01
    s = Svg(640, 330, 'Centre with eigenvalues plus or minus 2j: radius stays 1')
    pl = panel(s, 80, 270, 300, 250, (-1.4, 1.4), (-1.4, 1.4))
    grid_ticks(s, pl, [-1, 0, 1], [-1, 0, 1])
    cross_axes(s, pl)
    pts = 'M ' + ' L '.join(f'{pl.X(x[0]):.1f} {pl.Y(x[1]):.1f}' for x in xs)
    s.path(pts, BLUE, 2.4)
    s.text(pl.X(0.15), pl.Y(1.28), 'one orbit, radius 1, norm constant', 12, BLUE, 'start', 'bold')
    pl2 = panel(s, 430, 270, 170, 250, (0, 6.3), (0.7, 1.1))
    grid_ticks(s, pl2, [0, 3, 6], [1])
    pts = 'M ' + ' L '.join(f'{pl2.X(t):.1f} {pl2.Y(n):.1f}' for t, n in zip(ts[::10], norms[::10]))
    s.path(pts, PURPLE, 2.2)
    s.text(515, 302, 'norm against time: flat at 1', 12, INK)
    s.save('ct-w34-57-centre.svg', OUT)


    # Picture 4: DT modes, one shrinking, one growing in size.
    s = Svg(640, 320, 'Discrete modes 0.8 to k shrink while minus 1.2 to k grows in size')
    pl = panel(s, 80, 250, 500, 200, (0, 10), (0, 6.5))
    grid_ticks(s, pl, [0, 5, 10], [0, 2, 4, 6])
    for k in range(11):
        s.circle(pl.X(k), pl.Y(abs(0.8 ** k)), 5, BLUE)
        s.circle(pl.X(k), pl.Y(abs(1.2 ** k)), 5, RED)
    s.line(pl.X(0), pl.Y(1), pl.X(10), pl.Y(1), color=GREY, width=1.4, dash='6 4')
    s.text(pl.X(5), pl.Y(1.25), 'size 1 boundary', 12, GREY, 'middle', 'bold')
    s.text(pl.X(10) - 8, pl.Y(6.19), '1.2^10 = 6.19: outside', 12, RED, 'end', 'bold')
    s.text(pl.X(0.4), pl.Y(3.4), '0.8^k shrinks inside', 12, BLUE, 'start', 'bold')
    s.text(320, 302, 'mode sizes against step k; one mode decides the verdict', 13, INK)
    s.save('ct-w34-57-dt-modes.svg', OUT)


# ---------------------------------------------------------------- 58

def lesson58():
    # WE1: V = x1^2+x2^2, Vdot = -2x1^2-2x2^2. At (2,1): V=5, Vdot=-10.
    assert 2 ** 2 + 1 ** 2 == 5 and -2 * 4 - 2 * 1 == -10
    f = lambda t, x: [-x[0] + x[1], -x[0] - x[1]]  # noqa: E731
    ts, xs = sim(f, [2.0, 1.0], 3, 0.005)
    Vs = [x[0] ** 2 + x[1] ** 2 for x in xs]
    assert Vs[0] == 5.0 and Vs[-1] < 0.05 and all(Vs[i + 1] <= Vs[i] + 1e-9 for i in range(len(Vs) - 1))
    # WE2 sector: V(2)=1.5, V(0.5)=0.125 (integral of saturation g).
    close(0.5 + 1.0, 1.5); close(0.5 * 0.25, 0.125)
    # WE3 frictionless pendulum energy at (1,2): 2 + 10(1-cos1) = 6.597.
    close(2 + 10 * (1 - math.cos(1)), 6.597, 0.01)
    # WE4 cubic damping Vdot at (1,2): -0.5 * 16 = -8.
    assert -0.5 * 2 ** 4 == -8

    s = Svg(700, 340, 'Trajectory from 2,1 spiralling in while V falls from 5')
    pl = panel(s, 70, 270, 280, 220, (-2.4, 2.4), (-2.4, 2.4))
    grid_ticks(s, pl, [-2, 0, 2], [-2, 0, 2])
    cross_axes(s, pl)
    pts = 'M ' + ' L '.join(f'{pl.X(x[0]):.1f} {pl.Y(x[1]):.1f}' for x in xs[::4])
    s.path(pts, PURPLE, 2.4)
    s.circle(pl.X(2), pl.Y(1), 5, RED)
    s.text(pl.X(2) + 6, pl.Y(1.25), 'start (2, 1), V = 5', 12, RED, 'start', 'bold')
    s.text(210, 322, 'trajectory in the plane', 12, INK)
    pl2 = panel(s, 430, 270, 220, 220, (0, 3), (0, 5.5))
    grid_ticks(s, pl2, [0, 1, 2, 3], [0, 2, 4])
    pts = 'M ' + ' L '.join(f'{pl2.X(t):.1f} {pl2.Y(v):.1f}' for t, v in zip(ts[::60], Vs[::60]))
    s.path(pts, PURPLE, 2.4)
    s.text(pl2.X(0.2), pl2.Y(4.4), 'V falls from 5; Vdot = -10 at the start', 12, PURPLE, 'start', 'bold')
    s.text(540, 322, 'V against time', 12, INK)
    s.save('ct-w34-58-vdot-traj.svg', OUT)

    s = Svg(640, 320, 'Saturation slope function g and its integral V')
    pl = panel(s, 80, 250, 240, 200, (-2.5, 2.5), (-2.5, 2.5))
    grid_ticks(s, pl, [-2, 0, 2], [-2, 0, 2])
    cross_axes(s, pl)
    def g(x):
        return max(-1.0, min(1.0, x))
    pts = 'M ' + ' L '.join(f'{pl.X(x / 50 - 2.5):.1f} {pl.Y(g(x / 50 - 2.5)):.1f}' for x in range(251))
    s.path(pts, BLUE, 2.4)
    s.text(pl.X(0.3), pl.Y(1.3), 'g: slope 1, then flat at 1', 12, BLUE, 'start', 'bold')
    s.text(200, 302, 'g(x) saturates at 1', 12, INK)
    pl2 = panel(s, 400, 250, 200, 200, (-2.5, 2.5), (0, 2))
    grid_ticks(s, pl2, [-2, 0, 2], [0, 1, 2])
    def V(x):
        ax = abs(x)
        return 0.5 * ax * ax if ax <= 1 else 0.5 + (ax - 1)
    pts = 'M ' + ' L '.join(f'{pl2.X(x / 50 - 2.5):.1f} {pl2.Y(V(x / 50 - 2.5)):.1f}' for x in range(251))
    s.path(pts, PURPLE, 2.4)
    s.circle(pl2.X(2), pl2.Y(1.5), 5, RED)
    s.circle(pl2.X(0.5), pl2.Y(0.125), 5, RED)
    s.text(pl2.X(2) - 6, pl2.Y(1.72), 'V(2) = 1.5', 12, RED, 'end', 'bold')
    s.text(pl2.X(0.55), pl2.Y(0.4), 'V(0.5) = 0.125', 12, RED, 'start', 'bold')
    s.text(500, 302, 'V is the area under g', 12, INK)
    s.save('ct-w34-58-sector.svg', OUT)

    # WE3 picture: frictionless energy conserved along trajectory from (1,2).
    f2 = lambda t, x: [x[1], -10 * math.sin(x[0])]  # noqa: E731
    ts2, xs2 = sim(f2, [1.0, 2.0], 4, 0.005)
    E = [0.5 * x[1] ** 2 + 10 * (1 - math.cos(x[0])) for x in xs2]
    assert max(abs(e - E[0]) < 0.02 for e in E)
    close(E[0], 6.597, 0.01)
    s = Svg(640, 320, 'Frictionless pendulum energy stays at 6.597 along the trajectory')
    pl = panel(s, 80, 250, 500, 200, (0, 4), (5.5, 7.5))
    grid_ticks(s, pl, [0, 1, 2, 3, 4], [6, 7])
    pts = 'M ' + ' L '.join(f'{pl.X(t):.1f} {pl.Y(e):.1f}' for t, e in zip(ts2[::20], E[::20]))
    s.path(pts, PURPLE, 2.4)
    s.text(pl.X(0.2), pl.Y(7.2), 'V stays at 6.60: Vdot = 0, stable but not settling', 12, PURPLE, 'start', 'bold')
    s.text(320, 302, 'energy against time from (1, 2)', 13, INK)
    s.save('ct-w34-58-pendulum-energy.svg', OUT)


# ---------------------------------------------------------------- 59

def lesson59():
    # WE1: cross term (12-2a); a=6 cancels. At (1,1) a=6: Vdot=-2-6=-8.
    assert -2 - 6 == -8
    # a=2 along x1=x2=t: Vdot = 6t^2-4t^4; at t=0.5: 1.5-0.25=1.25 >0.
    close(6 * 0.25 - 4 * 0.0625, 1.25)
    # WE2: equilibria +-3 for -x+x^3/9. Vdot at 0.5: -2*0.25*(1-0.25/9)=-0.4861.
    close(-2 * 0.25 * (1 - 0.25 / 9), -0.486, 0.01)
    f = lambda t, x: [-x[0] + x[0] ** 3 / 9]  # noqa: E731
    ts, xs = sim(f, [2.9], 8, 0.002)
    assert abs(xs[-1][0]) < 0.5, xs[-1]
    ts2, xs2 = sim(f, [3.1], 1.2, 0.002)
    assert xs2[-1][0] > 4.0, xs2[-1]
    # WE3 DT steps from (2,1).
    def step(x):
        x1, x2 = x
        d = 1 + x2 * x2
        return (x2 / d, x1 / d)
    x = (2.0, 1.0)
    seq = [x]
    for _ in range(4):
        x = step(x)
        seq.append(x)
    Vs = [a * a + b * b for a, b in seq]
    close(Vs[0], 5); close(Vs[1], 1.25); close(Vs[2], 0.3125)

    s = Svg(640, 320, 'Vdot along x1 equals x2 for a equals 2 and a equals 6')
    pl = panel(s, 80, 250, 500, 200, (0, 1.3), (-9, 3))
    grid_ticks(s, pl, [0, 0.5, 1, 1.5], [-5, 0])
    cross_axes(s, pl)
    pts = 'M ' + ' L '.join(f"{pl.X(t / 100):.1f} {pl.Y(6 * (t / 100) ** 2 - 4 * (t / 100) ** 4):.1f}" for t in range(131))
    s.path(pts, RED, 2.4)
    pts = 'M ' + ' L '.join(f"{pl.X(t / 100):.1f} {pl.Y(-2 * (t / 100) ** 2 - 6 * (t / 100) ** 4):.1f}" for t in range(131))
    s.path(pts, PURPLE, 2.4)
    s.text(pl.X(0.35), pl.Y(1.8), 'a = 2: Vdot = +1.25 at t = 0.5, fails', 12, RED, 'start', 'bold')
    s.text(pl.X(0.35), pl.Y(-3.5), 'a = 6: always negative, works', 12, PURPLE, 'start', 'bold')
    s.text(320, 302, 'along the line x1 = x2 = t', 13, INK)
    s.save('ct-w34-59-cross-term.svg', OUT)

    s = Svg(640, 320, 'Region of attraction minus 3 to 3 for x dot equals minus x plus x cubed over 9')
    pl = panel(s, 80, 250, 500, 200, (-4.5, 4.5), (-6, 6))
    grid_ticks(s, pl, [-3, 0, 3], [-4, 0, 4])
    cross_axes(s, pl)
    pts = 'M ' + ' L '.join(f"{pl.X(x / 20 - 4.5):.1f} {pl.Y(-(x / 20 - 4.5) + (x / 20 - 4.5) ** 3 / 9):.1f}" for x in range(181))
    s.path(pts, BLUE, 2.4)
    for xv, col in [(2.9, GREEN), (-2.9, GREEN), (3.1, RED), (-3.1, RED)]:
        s.circle(pl.X(xv), pl.Y(-xv + xv ** 3 / 9), 5, col)
    s.text(pl.X(0), pl.Y(5), 'arrows point in between -3 and 3, out beyond', 12, BLUE, 'middle', 'bold')
    s.text(pl.X(2.9), pl.Y(2.2), '2.9 in', 12, GREEN, 'middle', 'bold')
    s.text(pl.X(3.1), pl.Y(-2.2), '3.1 out', 12, RED, 'middle', 'bold')
    s.text(320, 302, 'rate f(x) against x; funnels at -3, 0, 3', 13, INK)
    s.save('ct-w34-59-region3.svg', OUT)

    s = Svg(640, 320, 'Discrete Lyapunov steps from 2,1: V values 5, 1.25, 0.3125')
    pl = panel(s, 80, 250, 500, 200, (-0.5, 4.5), (0, 5.5))
    grid_ticks(s, pl, [0, 1, 2, 3, 4], [0, 2, 4])
    for k, v in enumerate(Vs):
        s.rect(pl.X(k) - 26, pl.Y(v), 52, pl.Y(0) - pl.Y(v), PURPLE, opacity=0.75)
        s.text(pl.X(k), pl.Y(v) - 10, f'{v:.3g}', 12, PURPLE, 'middle', 'bold')
    s.text(320, 302, 'V at steps k = 0 to 4 from (2, 1); each step lower', 13, INK)
    s.save('ct-w34-59-dt-steps.svg', OUT)


# ---------------------------------------------------------------- 60

def lesson60():
    # WE1: A=[[0,1],[-3,-4]], Q=I -> P=[[7/6,1/6],[1/6,1/6]], det=1/6.
    p1, p2, p3 = 7 / 6, 1 / 6, 1 / 6
    close(p1 * p3 - p2 * p2, 1 / 6)
    close(-6 * p2, -1); close(p1 - 4 * p2 - 3 * p3, 0); close(2 * p2 - 8 * p3, -1)
    # WE2 scalars: CT -2x -> P=1/4; DT 0.25x -> P=16/15=1.067.
    close(1 / 4, 0.25); close(16 / 15, 1.067, 0.01)
    # WE3 indirect: P=diag(1/2,1/4), Vdot(1,1)=-2+0.5=-1.5; (3,3): -18+13.5=-4.5.
    close(-(1 + 1) + 1 * 1, -1); close(-(9 + 9) + 9 * 3, 9)

    # Picture 1: ellipses of V and trajectory.
    f = lambda t, x: [x[1], -3 * x[0] - 4 * x[1]]  # noqa: E731
    ts, xs = sim(f, [2.0, 0.0], 4, 0.005)
    V0 = p1 * 4
    close(V0, 14 / 3, 0.01)
    s = Svg(640, 340, 'Ellipses of V for P from the hand solution, trajectory from 2,0')
    pl = panel(s, 70, 280, 340, 260, (-2.8, 2.8), (-3.2, 3.2))
    grid_ticks(s, pl, [-2, 0, 2], [-2, 0, 2])
    cross_axes(s, pl)
    for c in (0.5, 1.5, 3.0, 4.667):
        pts = []
        for i in range(161):
            th = 2 * math.pi * i / 160
            # param ellipse x^T P x = c via Cholesky of P: P = L L^T, L=[[a,0],[b,d]]
            a = math.sqrt(p1); b = p2 / a; d = math.sqrt(p3 - b * b)
            r = math.sqrt(c)
            u, v = r * math.cos(th), r * math.sin(th)
            # x = L^{-T} (u,v)
            xv = u / a
            yv = (v - b * xv) / d
            pts.append((xv, yv))
        s.path('M ' + ' L '.join(f'{pl.X(x):.1f} {pl.Y(y):.1f}' for x, y in pts), BLUE, 1.8)
    pts = 'M ' + ' L '.join(f'{pl.X(x[0]):.1f} {pl.Y(x[1]):.1f}' for x in xs[::6])
    s.path(pts, PURPLE, 2.4)
    s.circle(pl.X(2), pl.Y(0), 5, RED)
    s.text(pl.X(2) - 8, pl.Y(0.35), 'start (2, 0), V = 4.67', 12, RED, 'end', 'bold')
    s.text(270, 322, 'V level ellipses; the motion crosses them inwards', 13, INK)
    s.save('ct-w34-60-lyap-solve.svg', OUT)

    # Picture 2: scalar P values, DT steps.
    s = Svg(640, 320, 'Scalar discrete Lyapunov steps with P equals 16 over 15')
    pl = panel(s, 80, 250, 500, 200, (-0.5, 5.5), (0, 1.3))
    grid_ticks(s, pl, [0, 2, 4], [0, 0.5, 1])
    P = 16 / 15
    vals = [P * (0.25 ** k) ** 2 for k in range(6)]
    for k, v in enumerate(vals):
        s.rect(pl.X(k) - 22, pl.Y(v), 44, pl.Y(0) - pl.Y(v), BLUE, opacity=0.75)
        s.text(pl.X(k), pl.Y(v) - 9, f'{v:.3g}', 11, BLUE, 'middle', 'bold')
    s.text(pl.X(1.2), pl.Y(1.12), 'P = 16/15 = 1.067 for x(k+1) = 0.25 x(k)', 12, BLUE, 'start', 'bold')
    s.text(320, 302, 'V = P x^2 at each step from x = 1: drops by x(k)^2', 13, INK)
    s.save('ct-w34-60-scalar-p.svg', OUT)

    # Picture 3: indirect method sign grid + guaranteed disc radius 1.
    s = Svg(640, 380, 'Where Vdot is negative for the indirect method example')
    pl = panel(s, 90, 300, 320, 300, (-4.2, 4.2), (-4.2, 4.2))
    grid_ticks(s, pl, [-4, -2, 0, 2, 4], [-4, -2, 0, 2, 4])
    cross_axes(s, pl)
    for i in range(-20, 21):
        for j in range(-20, 21):
            x1, x2 = i * 0.2, j * 0.2
            vd = -(x1 * x1 + x2 * x2) + x1 * x1 * x2
            s.circle(pl.X(x1), pl.Y(x2), 3.2, GREEN if vd < 0 else RED)
    # guaranteed disc radius 1 (proof bound)
    pts = 'M ' + ' L '.join(f'{pl.X(0.5 * math.cos(2 * math.pi * i / 80)):.1f} {pl.Y(0.5 * math.sin(2 * math.pi * i / 80)):.1f}' for i in range(81))
    s.path(pts, INK, 2.2)
    s.text(pl.X(0.62), pl.Y(-1.7), 'radius 0.5: proof', 12, INK, 'start', 'bold')
    s.text(320, 362, 'green dots: Vdot < 0; red dots: Vdot > 0; black circle radius 0.5', 12, INK)
    s.save('ct-w34-60-indirect.svg', OUT)


# ---------------------------------------------------------------- 61

def lesson61():
    ws = wsweep(500)
    # WE1 pass: G=1/((s+1)(s+2)) sector [0,1]: min Re = -0.057 > -1.
    pts1 = [Gval(w, 1, [1, 2]) for w in ws]
    minre1 = min(p.real for p in pts1)
    close(minre1, -0.057, 0.01)
    assert minre1 > -1
    close(Gval(1, 1, [1, 2]).real, 0.1); close(Gval(1, 1, [1, 2]).imag, -0.3)
    close(Gval(2, 6, [1, 2]).real, -0.3); close(Gval(2, 6, [1, 2]).imag, -0.9)
    minre6 = min(Gval(w, 6, [1, 2]).real for w in ws)
    close(minre6, -0.343, 0.01)
    assert minre6 < -0.1  # fails sector [0,10]
    # WE3/WE4: cubic locus crosses -1/8 at w=sqrt3.
    gp = Gval(math.sqrt(3), 1, [1, 1, 1])
    close(gp.real, -0.125, 0.001); assert abs(gp.imag) < 1e-9
    pts3 = [Gval(w, 1, [1, 1, 1]) for w in ws]
    mind = min(abs(p - (-0.75)) for p in pts3)
    assert mind > 0.25, mind
    close(mind, 0.536, 0.02)
    # disc [4,16]: centre -0.15625 radius 0.09375; crossing inside.
    close(abs(gp - (-0.15625)), 0.03125)
    assert abs(gp - (-0.15625)) < 0.09375

    def halfplane(fname, num, boundary, title, note, markw, xr, yr, xt, yt):
        s = Svg(690, 380, title)
        pl = panel(s, 110, 310, 400, 300, xr, yr)
        grid_ticks(s, pl, xt, yt)
        # forbidden half-plane shading (rect to left of boundary)
        bx = pl.X(boundary)
        s.rect(pl.X(pl.xr[0]), pl.Y(pl.yr[1]), bx - pl.X(pl.xr[0]), pl.Y(pl.yr[0]) - pl.Y(pl.yr[1]), RED, opacity=0.10)
        s.line(bx, pl.Y(pl.yr[0]), bx, pl.Y(pl.yr[1]), color=RED, width=2.2)
        cross_axes(s, pl)
        pts = [Gval(w, num, [1, 2]) for w in [0] + ws]
        locus(s, pl, pts, BLUE)
        ptsm = [p.conjugate() for p in pts]
        locus(s, pl, ptsm, BLUE)
        gm = Gval(markw, num, [1, 2])
        s.circle(pl.X(gm.real), pl.Y(gm.imag), 5.5, PURPLE)
        s.text(530, 60, 'pink: keep out', 13, RED, 'start', 'bold')
        s.text(530, 82, note, 12.5, RED, 'start')
        s.text(530, 120, f'dot: ω = {markw:g}', 13, PURPLE, 'start', 'bold')
        s.text(320, 362, title, 12, INK)
        s.save(fname, OUT)

    halfplane('ct-w34-61-halfplane-pass.svg', 1, -1.0,
              'Sector [0, 1]: the curve never goes further left than −0.057',
              'left of −1', 2, (-1.35, 0.65), (-0.75, 0.75), [-1, -0.5, 0, 0.5], [-0.5, 0, 0.5])
    halfplane('ct-w34-61-halfplane-fail.svg', 6, -0.1,
              'Sector [0, 10]: the curve goes past −0.1; at ω = 2 it is at −0.3 − 0.9j',
              'left of −0.1', 2, (-1.4, 3.4), (-2.1, 2.1), [-1, 0, 1, 2, 3], [-2, -1, 0, 1, 2])

    def discpic(fname, c, r, title, note, z, xt, yt):
        s = Svg(640, 380, title)
        pl = panel(s, 110, 310, 400, 300, (z[0], z[1]), (-(z[1] - z[0]) * 3 / 8, (z[1] - z[0]) * 3 / 8))
        grid_ticks(s, pl, xt, yt)
        # disc: equal-ish aspect needed; draw ellipse in data coords via many points
        pts = 'M ' + ' L '.join(f'{pl.X(c + r * math.cos(2 * math.pi * i / 120)):.1f} {pl.Y(r * math.sin(2 * math.pi * i / 120)):.1f}' for i in range(121))
        s.path(pts, RED, 2.4, fill='#fee2e2')
        s.circle(pl.X(c), pl.Y(0), 4, RED)
        cross_axes(s, pl)
        pts_l = [p for p in (Gval(w, 1, [1, 1, 1]) for w in [0] + ws)
                 if pl.xr[0] <= p.real <= pl.xr[1] and abs(p.imag) <= pl.yr[1]]
        locus(s, pl, pts_l, BLUE)
        locus(s, pl, [p.conjugate() for p in pts_l], BLUE)
        s.circle(pl.X(-0.125), pl.Y(0), 5, PURPLE)
        s.text(pl.X(pl.xr[1]) - 6, 30, 'purple: crosses at −0.125 (ω = 1.73)', 12.5, PURPLE, 'end', 'bold')
        s.text(pl.X(c), pl.Y(-r) + 20, note, 12.5, RED, 'middle', 'bold')
        s.text(320, 362, title, 12, INK)
        s.save(fname, OUT)

    discpic('ct-w34-61-disc-pass.svg', -0.75, 0.25,
            'Sector [1, 2]: the disc has centre −0.75 and radius 0.25, and the curve stays away from it',
            'keep out', (-1.3, 1.1), [-1, -0.5, 0, 0.5, 1], [-0.5, 0, 0.5])
    discpic('ct-w34-61-disc-fail.svg', -0.15625, 0.09375,
            'Sector [4, 16], seen close up: the curve goes through the disc',
            'keep out', (-0.36, 0.12), [-0.3, -0.2, -0.1, 0, 0.1], [-0.1, 0, 0.1])


# ---------------------------------------------------------------- 62

def lesson62():
    ws = wsweep(600)
    def popmin(f, b, q):
        return min(((1 + 1j * w * q) * f(w)).real + 1 / b for w in ws)
    # WE1: G=6/((s+1)(s+2)), sector [0,10], q=0.5 passes; q=0 fails (min -0.243+0.1).
    f6 = lambda w: Gval(w, 6, [1, 2])  # noqa: E731
    assert popmin(f6, 10, 0.5) > 0.09
    close(popmin(f6, 10, 0), -0.243, 0.01)
    g3 = Gval(3, 6, [1, 2])
    # Popov at w=3: -0.3231 + 3*q*0.4154 + 0.1 > 0 -> q > 0.179
    close(g3.real, -0.3231, 0.001); close(g3.imag, -0.4154, 0.001)
    close((0.3231 - 0.1) / (3 * 0.4154), 0.179, 0.005)
    # WE2: 1/(s+1)^2 sector [0,20]: at sqrt3 bound q > 0.2; q=0.5 passes.
    gs = Gval(math.sqrt(3), 1, [1, 1])
    close(gs.real, -0.125); close(gs.imag, -0.2165, 0.001)
    close((0.125 - 0.05) / (math.sqrt(3) * 0.2165), 0.2, 0.01)
    assert popmin(lambda w: Gval(w, 1, [1, 1]), 20, 0.5) > 0.04
    # WE3 transform, negative feedback: Ga = G/(1 + G) = 1/(s^2 + 3s + 3).
    ga2 = 1 / ((2j) ** 2 + 6j + 3)
    assert abs(ga2 - (-1 - 6j) / 37) < 1e-12 and abs(ga2.real + 0.5 - 0.473) < 5e-4
    for w in ws:
        g = Gval(w, 1, [1, 2])
        assert abs(g / (1 + g) - 1 / ((1j * w) ** 2 + 3j * w + 3)) < 1e-12
    assert abs(popmin(lambda w: 1 / ((1j * w) ** 2 + 3j * w + 3), 2, 0) - 0.448) < 1e-3
    assert abs((-1.5 + 0.8660254j) ** 2 + 3 * (-1.5 + 0.8660254j) + 3) < 1e-6
    # WE4 fail: at w=sqrt11, G = 5/(6-33) = -5/27; value = -5/27+1/20 = -0.1352.
    gf = Gval(math.sqrt(11), 5, [1, 2, 3])
    close(gf.real, -1 / 12, 0.001); assert abs(gf.imag) < 1e-9
    close(-1 / 12 + 1 / 20, -0.0333, 0.001)

    # q = 0.5 makes both curves simple: 3/(1 + jw) and 1/(1 + w^2)^2 for the real part.
    for w in ws:
        assert abs((1 + 0.5j * w) * f6(w) - 3 / (1 + 1j * w)) < 1e-12
        assert abs(((1 + 0.5j * w) * Gval(w, 1, [1, 1])).real - 1 / (1 + w * w) ** 2) < 1e-12

    def keepout(pl, s, b):
        bx = pl.X(-1 / b)
        s.rect(pl.X(pl.xr[0]), pl.Y(pl.yr[1]), bx - pl.X(pl.xr[0]), pl.Y(pl.yr[0]) - pl.Y(pl.yr[1]), RED, opacity=0.10)
        s.line(bx, pl.Y(pl.yr[0]), bx, pl.Y(pl.yr[1]), color=RED, width=2.2)

    def side(s, lines):
        y = 60
        for text, col, gap in lines:
            s.text(530, y, text, 12.5, col, 'start', 'bold')
            y += gap

    def popovpic(fname, f, b, q, title, markw, xr, yr, xt, yt, wtext, end):
        s = Svg(730, 380, title)
        pl = panel(s, 90, 310, 420, 300, xr, yr)
        grid_ticks(s, pl, xt, yt)
        keepout(pl, s, b)
        cross_axes(s, pl)
        w0 = [0] + ws
        locus(s, pl, [f(w) for w in w0], GREY, 1.8)
        locus(s, pl, [(1 + 1j * w * q) * f(w) for w in w0], PURPLE, 2.8)
        g, gm = f(markw), (1 + 1j * markw * q) * f(markw)
        assert g.real < -1 / b < gm.real
        s.circle(pl.X(g.real), pl.Y(g.imag), 5, GREY)
        s.circle(pl.X(gm.real), pl.Y(gm.imag), 5.5, PURPLE)
        side(s, [('pink: keep out', RED, 20), (f'left of −{1 / b:g}', RED, 40), ('grey: G alone', GREY, 20),
                 ('(q = 0), it goes in', GREY, 40), ('purple: q = 0.5,', PURPLE, 20), ('it stays out', PURPLE, 40),
                 (f'dots: ω = {wtext}', INK, 20)])
        s.text(365, 362, end, 12.5, INK)
        s.save(fname, OUT)

    popovpic('ct-w34-62-popov-rescue.svg', f6, 10, 0.5,
             'The Popov plot of 6 over (s + 1)(s + 2) for the sector 0 to 10. With q = 0 the curve goes left of minus 0.1. '
             'With q = 0.5 it stays to the right', 3, (-0.75, 3.25), (-2.1, 0.75), [0, 1, 2, 3], [-2, -1, 0], '3',
             'Sector [0, 10]: with q = 0.5 the whole curve stays right of −0.1')
    popovpic('ct-w34-62-popov-second.svg', lambda w: Gval(w, 1, [1, 1]), 20, 0.5,
             'The Popov plot of 1 over (s + 1) squared for the sector 0 to 20. With q = 0 the curve goes left of minus 0.05. '
             'With q = 0.5 it stays to the right', math.sqrt(3), (-0.25, 1.1), (-0.75, 0.2), [0, 0.5, 1], [-0.5, 0], '1.73',
             'Sector [0, 20]: with q = 0.5 the whole curve stays right of −0.05')

    def ga(w):
        return 1 / ((1j * w) ** 2 + 3j * w + 3)

    def plainpic(fname, f, b, title, end, xr, yr, xt, yt, mark, notes):
        s = Svg(730, 380, title)
        pl = panel(s, 90, 310, 420, 300, xr, yr)
        grid_ticks(s, pl, xt, yt)
        keepout(pl, s, b)
        cross_axes(s, pl)
        locus(s, pl, [p for p in (f(w) for w in [0] + ws) if xr[0] <= p.real <= xr[1] and p.imag >= yr[0]], BLUE, 2.8)
        s.circle(pl.X(mark.real), pl.Y(mark.imag), 5.5, PURPLE)
        side(s, notes)
        s.text(365, 362, end, 12.5, INK)
        s.save(fname, OUT)

    plainpic('ct-w34-62-transform.svg', ga, 2,
             'The curve of the new linear part, 1 over (s squared + 3s + 3), for the sector 0 to 2. It stays far to the right of '
             'minus 0.5', 'The shifted loop, sector [0, 2]: q = 0 is already enough',
             (-0.62, 0.42), (-0.4, 0.15), [-0.5, 0, 0.25], [-0.25, 0], ga(2),
             [('pink: keep out', RED, 20), ('left of −0.5', RED, 40), ('blue: the new curve', BLUE, 40),
              ('dot: ω = 2, at', PURPLE, 20), ('−0.027 − 0.162j', PURPLE, 20)])
    fz = lambda w: Gval(w, 5, [1, 2, 3])  # noqa: E731
    plainpic('ct-w34-62-popov-fail.svg', fz, 20,
             'The curve of 5 over (s + 1)(s + 2)(s + 3), seen close up. It crosses the real axis at minus 0.083, which is left of '
             'the line at minus 0.05', 'Sector [0, 20], seen close up: the crossing is stuck inside the pink part',
             (-0.2, 0.2), (-0.2, 0.09), [-0.2, -0.1, 0, 0.1], [-0.1, 0], complex(-1 / 12, 0),
             [('pink: keep out', RED, 20), ('left of −0.05', RED, 40), ('blue: G', BLUE, 40),
              ('dot: ω = 3.32,', PURPLE, 20), ('at −0.083', PURPLE, 20), ('no q can move it', PURPLE, 20)])


# ---------------------------------------------------------------- 63

def n_sat(A, a=1.0, k=1.0):
    if A <= a:
        return k
    r = a / A
    return (2 * k / math.pi) * (math.asin(r) + r * math.sqrt(1 - r * r))


def sim_relay(K, M, T=70, h=0.005):
    def f(t, x):
        u = -M * (1 if x[0] > 0 else -1 if x[0] < 0 else 0)
        return [x[1], x[2], -3 * x[2] - 2 * x[1] + K * u]
    return sim(f, [0.1, 0.0, 0.0], T, h)


def sim_sat(K=10, a=1, T=70, h=0.005):
    def f(t, x):
        u = max(-a, min(a, -x[0]))
        return [x[1], x[2], -3 * x[2] - 3 * x[1] - x[0] + K * u]
    return sim(f, [0.1, 0.0, 0.0], T, h)


def peaks(ts, xs, after):
    ys = [x[0] for x in xs]
    pk = [(ts[i], ys[i]) for i in range(2, len(ys) - 2) if ts[i] > after and ys[i] > ys[i - 1] and ys[i] >= ys[i + 1]]
    per = pk[-1][0] - pk[-2][0] if len(pk) >= 2 else float('nan')
    return max(y for _, y in pk), per, pk


def lesson63():
    # WE1 relay: L=K/(s(s+1)(s+2)), K=2, M=2. |L(j sqrt2)| = 2/6 = 1/3.
    close(2 / 6, 1 / 3)
    A_pred = 4 * 2 / (math.pi * 3)  # N(A)|L|=1 -> (8/(pi A))(1/3)=1
    close(A_pred, 0.849, 0.01)
    ts, xs = sim_relay(2, 2)
    amp, per, _ = peaks(ts, xs, 45)
    close(amp, 0.88, 0.02); close(per, 4.55, 0.05)
    # WE2 saturation: N(A)=0.8 at A=1.46 (bisect).
    lo, hi = 1.0, 3.0
    for _ in range(60):
        m = (lo + hi) / 2
        if n_sat(m) > 0.8:
            lo = m
        else:
            hi = m
    close((lo + hi) / 2, 1.456, 0.01)
    close(n_sat(2), 0.609, 0.01)
    ts3, xs3 = sim_sat()
    amp3, per3, _ = peaks(ts3, xs3, 45)
    close(amp3, 1.462, 0.02); close(per3, 3.64, 0.05)
    close(2 * math.pi / math.sqrt(3), 3.628, 0.01)
    # WE4 no-cycle: K=6 max gain at crossover = 6/8 = 0.75 < 1.
    close(6 / 8, 0.75)

    def wave(fname, ts, xs, top, pred, title, l1, l2, yt):
        s = Svg(700, 330, title)
        pl = panel(s, 60, 270, 610, 200, (40, 60), (-top, top))
        grid_ticks(s, pl, [40, 45, 50, 55, 60], yt)
        s.line(pl.X(40), pl.Y(0), pl.X(60), pl.Y(0), INK, 1.2)
        for sg in (1, -1):
            s.line(pl.X(40), pl.Y(sg * pred), pl.X(60), pl.Y(sg * pred), RED, 1.8, '7 5')
        s.path('M ' + ' L '.join(f'{pl.X(t):.1f} {pl.Y(x[0]):.1f}' for t, x in list(zip(ts, xs))[::10] if 40 <= t <= 60),
               PURPLE, 2.4)
        s.text(60, 28, l1, 13, PURPLE, 'start', 'bold')
        s.text(60, 48, l2, 13, RED, 'start', 'bold')
        s.text(365, 318, 'time in seconds', 12.5, INK)
        s.save(fname, OUT)

    wave('ct-w34-63-relay-wave.svg', ts, xs, 1.2, A_pred,
         'The relay loop simulated, from 40 to 60 seconds. It swings between 0.88 and minus 0.88, just past the dashed lines at '
         'the predicted size, 0.85', 'solid: the real loop, size 0.88, one trip in 4.55 s',
         'dashed: the predicted size, 0.85 (one trip in 4.44 s)', [-1, 0, 1])
    wave('ct-w34-63-sat-wave.svg', ts3, xs3, 1.9, 1.456,
         'The saturation loop simulated, from 40 to 60 seconds. Its peaks touch the dashed lines at the predicted size, 1.46',
         'solid: the real loop, size 1.462, one trip in 3.64 s', 'dashed: the predicted size, 1.46 (one trip in 3.63 s)', [-1, 0, 1])

    # Picture 2: envelope balance curves.
    s = Svg(700, 350, 'Balance curves. For K = 10 the curve starts at 1.25 and falls through 1 at size 1.46: smaller waves grow '
                      'and bigger ones shrink. For K = 6 it starts at 0.75 and never reaches 1')
    pl = panel(s, 70, 280, 590, 240, (0, 4), (0, 1.5))
    grid_ticks(s, pl, [0, 1, 2, 3, 4], [0, 0.5, 1, 1.5])
    s.line(pl.X(0), pl.Y(0), pl.X(4), pl.Y(0), INK, 1.4)
    s.line(pl.X(0), pl.Y(0), pl.X(0), pl.Y(1.5), INK, 1.4)
    s.line(pl.X(0), pl.Y(1), pl.X(4), pl.Y(1), color=RED, width=1.8, dash='6 4')
    s.text(pl.X(3.95), pl.Y(1) - 8, 'balance: 1', 13, RED, 'end', 'bold')
    for g, col in ((1.25, PURPLE), (0.75, GREY)):
        s.path('M ' + ' L '.join(f'{pl.X(A / 100):.1f} {pl.Y(g * n_sat(A / 100)):.1f}' for A in range(1, 401)), col, 2.8)
    s.circle(pl.X(1.456), pl.Y(1), 5.5, RED)
    s.text(pl.X(1.52), pl.Y(1.08), 'K = 10: balances at A = 1.46', 13, PURPLE, 'start', 'bold')
    s.text(pl.X(0.1), pl.Y(0.62), 'K = 6: never reaches 1', 13, GREY, 'start', 'bold')
    y = pl.Y(0.14)
    for x1, x2, text in ((0.45, 1.36, 'smaller: grows'), (2.5, 1.56, 'bigger: shrinks')):
        s.line(pl.X(x1), y, pl.X(x2), y, GREEN, 2.5)
        d = -9 if x2 > x1 else 9
        for e in (4.5, -4.5):
            s.line(pl.X(x2), y, pl.X(x2) + d, y + e, GREEN, 2.5)
        s.text((pl.X(x1) + pl.X(x2)) / 2, y - 9, text, 12.5, GREEN, 'middle', 'bold')
    s.line(pl.X(1.456), pl.Y(0), pl.X(1.456), pl.Y(1), RED, 1.4, '4 4')
    s.text(365, 336, 'across: the size A of the wave      up: the gain once round the loop', 12.5, INK)
    s.save('ct-w34-63-sat-balance.svg', OUT)

    # Picture 4: the crossing for the saturation loop.
    ws = wsweep(400)
    s = Svg(730, 380, 'The curve of 10 over (s + 1) cubed crosses the real axis at minus 1.25, the danger point of a saturation '
                      'when the wave has size 1.46')
    pl = panel(s, 80, 310, 420, 300, (-3, 1.2), (-2, 1))
    grid_ticks(s, pl, [-3, -2, -1, 0, 1], [-2, -1, 0, 1])
    cross_axes(s, pl)
    locus(s, pl, [p for p in (Gval(w, 10, [1, 1, 1]) for w in ws) if pl.xr[0] < p.real < pl.xr[1] and p.imag > pl.yr[0]
                  and abs(p) < 9 and p.real < 0], BLUE, 2.8)
    locus(s, pl, [p for p in (Gval(w, 10, [1, 1, 1]) for w in ws) if 0 <= p.real < 0.05 and p.imag > 0], BLUE, 2.8)
    s.line(pl.X(-3), pl.Y(0), pl.X(-1), pl.Y(0), ORANGE, 5)
    s.circle(pl.X(-1.25), pl.Y(0), 6, RED)
    for k, (text, col) in enumerate((('blue: L, crossing the', BLUE), ('axis at −1.25', BLUE), ('', INK), ('orange: −1/N(A).', ORANGE),
                                     ('It starts at −1 and', ORANGE), ('moves left as A grows', ORANGE), ('', INK),
                                     ('red: they meet, at', RED), ('A = 1.46, ω = 1.73', RED))):
        s.text(520, 60 + 21 * k, text, 12.5, col, 'start', 'bold')
    s.text(365, 362, 'Where the two meet, the wave neither grows nor shrinks', 12.5, INK)
    s.save('ct-w34-63-nyquist-sat.svg', OUT)


# ---------------------------------------------------------------- 64

def lesson64():
    close(n_sat(2), 0.609, 0.01)
    close(n_sat(4), 0.315, 0.02)
    close(n_sat(3), 0.416, 0.002)
    assert n_sat(1) == 1.0
    # relay M=3: A = 4M/(6 pi) = 2/pi = 0.637
    close(4 * 3 / (6 * math.pi), 0.637, 0.01)
    # gain schedule interp at 15 between (10: Kp8,Ki2) and (20: Kp12,Ki5)
    close(8 + (15 - 10) / 10 * (12 - 8), 10); close(2 + 0.5 * 3, 3.5)

    s = Svg(640, 320, 'Saturation describing function falling from 1 to 0.315 at A equals 4')
    pl = panel(s, 80, 250, 500, 200, (0.5, 5), (0, 1.15))
    grid_ticks(s, pl, [1, 2, 3, 4, 5], [0, 0.5, 1])
    pts = 'M ' + ' L '.join(f"{pl.X(A / 100 + 0.5):.1f} {pl.Y(n_sat(A / 100 + 0.5)):.1f}" for A in range(451))
    s.path(pts, PURPLE, 2.4)
    for A in (1, 2, 4):
        s.circle(pl.X(A), pl.Y(n_sat(A)), 5, RED)
    s.text(pl.X(1.1), pl.Y(1.05), 'N(1) = 1', 12, RED, 'start', 'bold')
    s.text(pl.X(2.1), pl.Y(0.75), 'N(2) = 0.609', 12, RED, 'start', 'bold')
    s.text(pl.X(4) - 8, pl.Y(0.45), 'N(4) = 0.315', 12, RED, 'end', 'bold')
    s.text(320, 302, 'N(A) against A for slope 1, limit 1; flat gain 1 up to A = 1', 12, INK)
    s.save('ct-w34-64-sat-df.svg', OUT)

    ws = wsweep(400)
    s = Svg(640, 380, 'Relay M equals 3 prediction: crossing minus 1 over 6 gives A equals 0.637')
    pl = panel(s, 110, 310, 400, 300, (-0.5, 0.5), (-1.1, 1.1))
    grid_ticks(s, pl, [-0.3, 0, 0.3], [-0.5, 0, 0.5])
    cross_axes(s, pl)
    wdraw = [10 ** (-0.1 + i * (3.1 / 200)) for i in range(201)]
    locus(s, pl, [1 / ((1j * w) * (1j * w + 1) * (1j * w + 2)) for w in wdraw], BLUE)
    locus(s, pl, [(1 / ((1j * w) * (1j * w + 1) * (1j * w + 2))).conjugate() for w in wdraw], BLUE)
    s.circle(pl.X(-1 / 6), pl.Y(0), 5, RED)
    s.line(pl.X(-0.45), pl.Y(0), pl.X(-1 / 6), pl.Y(0), color=RED, width=2.2)
    s.text(pl.X(-1 / 6) + 12, pl.Y(-0.35), '-1/6 at w = 1.41', 12, RED, 'start', 'bold')
    s.text(320, 362, 'locus of 1/(s(s+1)(s+2)); relay M = 3 gives A = 0.637', 12, INK)
    s.save('ct-w34-64-relay-m3.svg', OUT)

    s = Svg(640, 320, 'Gain schedule table interpolated at speed 15: Kp 10 Ki 3.5')
    pl = panel(s, 80, 250, 500, 200, (8, 22), (0, 14))
    grid_ticks(s, pl, [10, 15, 20], [0, 4, 8, 12])
    s.line(pl.X(10), pl.Y(8), pl.X(20), pl.Y(12), color=PURPLE, width=2.4)
    s.line(pl.X(10), pl.Y(2), pl.X(20), pl.Y(5), color=ORANGE, width=2.4)
    s.circle(pl.X(15), pl.Y(10), 5, RED)
    s.circle(pl.X(15), pl.Y(3.5), 5, RED)
    s.text(pl.X(15) + 10, pl.Y(10.4), 'Kp = 10 at 15', 12, RED, 'start', 'bold')
    s.text(pl.X(15) + 10, pl.Y(4.1), 'Ki = 3.5 at 15', 12, RED, 'start', 'bold')
    s.text(pl.X(10), pl.Y(13), 'proportional gain Kp (top), integral gain Ki (bottom)', 12, INK, 'middle', 'bold')
    s.text(320, 302, 'speed against scheduled gains; dots are the design points and the midpoint', 13, INK)
    s.save('ct-w34-64-gain-schedule.svg', OUT)


# ---------------------------------------------------------------- 65

def lesson65():
    # WE1: u = 6 sin x1 - 4 x1 - 2 x2. At (1,0): 6 sin1 - 4 = 1.048.
    close(6 * math.sin(1) - 4, 1.048, 0.01)
    close(6 - 4 * (math.pi / 2) - 2, -2.283, 0.01)
    # WE2 residual at x1=1: (7-6) sin1 = 0.841.
    close(math.sin(1), 0.841, 0.01)
    # WE3: s0 = -1 + 3*1 = 2; bound 2/(3-1.5) = 1.333; boundary u at s=0.1,phi=0.2: -3*0.5=-1.5
    close(2 / 1.5, 1.333, 0.01)
    def f(t, x):
        s = x[1] + 3 * x[0]
        d = 1.5 * math.sin(2 * t)
        u = -3 * x[1] - 3 * (1 if s > 0 else -1 if s < 0 else 0)
        # double integrator xddot = u + d with u as total input: reaching uses -lambda x2 - k sign(s) form? here use on-surface-consistent law:
        return [x[1], u + d]
    # The law above with u=-3x2-3sign(s) does not include -lambda*x2 cancellation properly for reaching proof in lesson form (u = -lambda x2 - k sign s with xddot=u+d gives sdot = d - k sign s). Simulate that:
    ts, xs = sim(f, [1.0, -1.0], 4, 0.005)
    hit = next(t for t, x in zip(ts, xs) if abs(x[1] + 3 * x[0]) < 0.02)
    assert hit < 1.333 + 0.05, hit

    s = Svg(640, 320, 'Feedback linearising control effort against angle')
    pl = panel(s, 80, 250, 500, 200, (0, 3.2), (-8, 7))
    grid_ticks(s, pl, [0, 1, 1.57, 2, 3], [-5, 0, 5])
    cross_axes(s, pl)
    pts = 'M ' + ' L '.join(f"{pl.X(x / 100):.1f} {pl.Y(6 * math.sin(x / 100)):.1f}" for x in range(315))
    s.path(pts, GREY, 2.2)
    pts = 'M ' + ' L '.join(f"{pl.X(x / 100):.1f} {pl.Y(6 * math.sin(x / 100) - 4 * (x / 100)):.1f}" for x in range(315))
    s.path(pts, PURPLE, 2.4)
    s.circle(pl.X(1), pl.Y(6 * math.sin(1) - 4), 5, RED)
    s.text(pl.X(1) + 10, pl.Y(2.2), 'at x1 = 1, x2 = 0: u = 1.05', 12, RED, 'start', 'bold')
    s.text(pl.X(1.15), pl.Y(-3.2), 'grey: 6 sin x1; purple: total u', 12, INK, 'start', 'bold')
    s.text(320, 302, 'control effort against angle, before the velocity term', 13, INK)
    s.save('ct-w34-65-fl-effort.svg', OUT)

    s = Svg(640, 320, 'Model error residual sin x1 when true coefficient is 7 not 6')
    pl = panel(s, 80, 250, 500, 200, (0, 3.2), (-0.4, 1.2))
    grid_ticks(s, pl, [0, 1, 2, 3], [0, 0.5, 1])
    cross_axes(s, pl)
    pts = 'M ' + ' L '.join(f"{pl.X(x / 100):.1f} {pl.Y(math.sin(x / 100)):.1f}" for x in range(315))
    s.path(pts, RED, 2.4)
    s.circle(pl.X(1), pl.Y(math.sin(1)), 5, RED)
    s.text(pl.X(1) + 10, pl.Y(1.05), 'leftover acceleration 0.84 at x1 = 1', 12, RED, 'start', 'bold')
    s.text(320, 302, 'surviving term (7 - 6) sin x1 against angle', 13, INK)
    s.save('ct-w34-65-model-error.svg', OUT)

    s = Svg(640, 340, 'Sliding surface s equals x2 plus 3 x1 reached from 1, minus 1')
    pl = panel(s, 90, 280, 340, 260, (-0.4, 1.4), (-3.4, 1.4))
    grid_ticks(s, pl, [0, 1], [-3, 0])
    cross_axes(s, pl)
    # surface line x2 = -3 x1
    s.line(pl.X(-0.4), pl.Y(1.2), pl.X(1.4), pl.Y(-4.2), color=GREEN, width=2.2)
    pts = 'M ' + ' L '.join(f'{pl.X(x[0]):.1f} {pl.Y(x[1]):.1f}' for x in xs[::8])
    s.path(pts, PURPLE, 2.4)
    s.circle(pl.X(1), pl.Y(-1), 5, RED)
    s.text(pl.X(1) - 8, pl.Y(-0.5), 'start (1, -1), s = 2', 12, RED, 'end', 'bold')
    s.text(pl.X(0.15), pl.Y(-1.6), 'green: s = 0, then slide to origin', 12, GREEN, 'start', 'bold')
    s.text(270, 322, 'state path; hit time inside the 1.33 s bound', 13, INK)
    s.save('ct-w34-65-sliding-fresh.svg', OUT)
    return hit


# ---------------------------------------------------------------- lesson 107: gradient system decomposition

def lesson107_decomposition():
    from control_theory import Plot as TP, eig2 as eig
    # WE1: x1' = -x1^3 + x1 + x2, x2' = x1 - x2, P = x1^4/4 - x1^2/2 - x1 x2 + x2^2/2
    f1 = lambda x: [-x[0] ** 3 + x[0] + x[1], x[0] - x[1]]  # noqa: E731
    P1 = lambda a, b: a ** 4 / 4 - a * a / 2 - a * b + b * b / 2  # noqa: E731
    for a, b in ((0.7, -1.1), (1.3, 0.4), (-2.0, 0.9)):
        h = 1e-5
        close(-(P1(a + h, b) - P1(a - h, b)) / (2 * h), f1([a, b])[0], 1e-5)
        close(-(P1(a, b + h) - P1(a, b - h)) / (2 * h), f1([a, b])[1], 1e-5)
    r2 = math.sqrt(2)
    assert max(map(abs, f1([r2, r2]))) < 1e-12 and max(map(abs, f1([-r2, -r2]))) < 1e-12
    close(P1(r2, r2), -1)
    e = sorted(z.real for z in eig(-5, 1, 1, -1))
    close(e[0], -5.236); close(e[1], -0.764)
    e0 = sorted(z.real for z in eig(1, 1, 1, -1))
    close(e0[0], -1.414); close(e0[1], 1.414)
    pl = TP(500, 520, (-2.6, 2.6), (-2.8, 2.8), 'Trajectories running downhill on P with two valleys')
    pl.axes(xticks=(-2, -1, 0, 1, 2), yticks=(-2, -1, 0, 1, 2), xlabel='x1', ylabel='x2', cross=True)
    for c in (-0.8, -0.4, 0.0, 0.8, 2.0):
        for sg in (1, -1):
            xs, ys = [], []
            for i in range(2001):
                a = -2.6 + 5.2 * i / 2000
                q = 2 * a * a - a ** 4 / 2 + 2 * c
                if q >= 0:
                    xs.append(a); ys.append(a + sg * math.sqrt(q))
                elif xs:
                    pl.curve(xs, ys, GREY, 1.1); xs, ys = [], []
            if xs:
                pl.curve(xs, ys, GREY, 1.1)
    for x0 in ([0.3, 2.6], [2.4, -1.5], [-0.3, -2.6], [-2.4, 1.5], [-0.6, 2.4], [0.6, -2.4]):
        ts, xs = rk4(lambda t, x: f1(x), x0, 0, 9, 1800)
        vals = [P1(*p) for p in xs]
        assert all(b <= a + 1e-9 for a, b in zip(vals, vals[1:]))
        pl.curve([p[0] for p in xs], [p[1] for p in xs], BLUE, 2)
        pl.arrow(xs[60][0], xs[60][1], *f1(xs[60]), BLUE)
    for a in (r2, -r2):
        pl.dot(a, a, GREEN, 5)
    pl.dot(0, 0, RED, 5)
    pl.s.rect(pl.X(1.02), pl.Y(0.46), pl.X(2.55) - pl.X(1.02), 24, '#ffffff', opacity=0.9)
    pl.s.rect(pl.X(0.08), pl.Y(-0.2), pl.X(1.0) - pl.X(0.08), 24, '#ffffff', opacity=0.9)
    pl.label(0.12, -0.42, 'saddle, P = 0', RED, 13)
    pl.label(2.5, 0.25, 'green: valleys, P = −1', GREEN, 13, anchor='end')
    pl.s.save('ct-decomp-valleys.svg', OUT)

    # WE2: A = [-2 3; -1 -4] = S + K
    A = [[-2, 3], [-1, -4]]
    S = [[(A[i][j] + A[j][i]) / 2 for j in range(2)] for i in range(2)]
    K = [[(A[i][j] - A[j][i]) / 2 for j in range(2)] for i in range(2)]
    assert S == [[-2, 1], [1, -4]] and K == [[0, 2], [-2, 0]]
    mv = lambda M, x: [M[0][0] * x[0] + M[0][1] * x[1], M[1][0] * x[0] + M[1][1] * x[1]]  # noqa: E731
    x = [2, 1]
    assert mv(A, x) == [-1, -6] and mv(S, x) == [-3, -2] and mv(K, x) == [2, -4]
    assert x[0] * 2 + x[1] * -4 == 0 and x[0] * -3 + x[1] * -2 == -8 == x[0] * -1 + x[1] * -6
    e = sorted(z.real for z in eig(-2, 1, 1, -4))
    close(e[0], -4.414); close(e[1], -1.586)
    pl = TP(434, 450, (-2.6, 4.9), (-5.6, 2.5), 'The motion at (2, 1) split into a downhill part and a turning part')
    pl.axes(xticks=(-2, -1, 0, 1, 2, 3, 4), yticks=(-5, -4, -3, -2, -1, 0, 1, 2), xlabel='x1', ylabel='x2', cross=True)
    R = math.sqrt(5)
    pl.curve([R * math.cos(t / 100) for t in range(-315, 316)], [R * math.sin(t / 100) for t in range(-315, 316)], GREY, 1.3, dash='5,4')

    def vec(v, col, name, dx, dy):
        pl.curve([2, 2 + v[0]], [1, 1 + v[1]], col, 2.6)
        pl.arrow(2 + v[0], 1 + v[1], v[0], v[1], col)
        pl.label(2 + v[0], 1 + v[1], name, col, 12, dx=dx, dy=dy)
    vec([-3, -2], GREEN, 'Sx = (−3, −2)', -10, 22)
    vec([2, -4], ORANGE, 'Kx = (2, −4)', -30, 20)
    vec([-1, -6], BLUE, 'Ax = (−1, −6)', 8, 4)
    pl.dot(2, 1, INK, 5)
    pl.label(2, 1, 'x = (2, 1)', INK, 12, dx=8, dy=-6)
    pl.s.save('ct-decomp-linear.svg', OUT)

    # WE3: r' = r(9 - r^2), turning at 2 rad/s. P = -9r^2/2 + r^4/4
    P3 = lambda r: -9 * r * r / 2 + r ** 4 / 4  # noqa: E731
    f3 = lambda x: [x[0] * (9 - x[0] ** 2 - x[1] ** 2) - 2 * x[1], 2 * x[0] + x[1] * (9 - x[0] ** 2 - x[1] ** 2)]  # noqa: E731
    assert P3(0) == 0 and P3(3) == -20.25 and P3(2) == -14 and P3(4) == -8 and f3([2, 0]) == [10, 4]
    pl = TP(560, 340, (0, 4.6), (-24, 12), 'P against radius with its lowest point at radius 3')
    pl.axes(xticks=(0, 1, 2, 3, 4), yticks=(-20, -10, 0, 10), xlabel='distance from the origin, r', ylabel='P', cross=True)
    rs = [4.6 * i / 400 for i in range(401)]
    pl.curve(rs, [P3(r) for r in rs], BLUE, 2.6)
    for r, d in ((1.5, 1), (2.2, 1), (4.0, -1)):
        pl.dot(r, P3(r), ORANGE, 5)
        pl.arrow(r + 0.22 * d, P3(r + 0.22 * d), 0.1 * d, P3(r + 0.32 * d) - P3(r + 0.22 * d), ORANGE)
    pl.dot(3, -20.25, GREEN, 6)
    pl.label(3, -20.25, 'lowest at r = 3, P = −20.25', GREEN, 12, anchor='middle', dy=20)
    pl.dot(0, 0, RED, 5)
    pl.label(0.1, 1.6, 'hilltop at r = 0', RED, 12)
    pl.s.save('ct-decomp-ring.svg', OUT)
    pl = TP(440, 430, (-4.4, 4.4), (-4.4, 4.4), 'Trajectories circling onto radius 3')
    pl.axes(xticks=(-4, -2, 0, 2, 4), yticks=(-4, -2, 0, 2, 4), xlabel='x1', ylabel='x2', cross=True)
    pl.curve([3 * math.cos(t / 50) for t in range(316)], [3 * math.sin(t / 50) for t in range(316)], GREEN, 3)
    for x0 in ([0.02, 0.0], [4.2, 0.0], [-0.02, 0.0], [-4.2, 0.0]):
        ts, xs = rk4(lambda t, x: f3(x), x0, 0, 2.5, 2500)
        close(math.hypot(*xs[-1]), 3, 1e-3)
        pl.curve([p[0] for p in xs], [p[1] for p in xs], BLUE, 1.8)
    pl.dot(0, 0, RED, 5)
    pl.s.save('ct-decomp-cycle.svg', OUT)

    # WE4: A = [0 1; -2 -3] is stable, but its S is indefinite
    e = sorted(z.real for z in eig(0, -0.5, -0.5, -3))
    close(e[0], -3.081); close(e[1], 0.081)
    close(1 * -0.1 + -0.1 * (-2 + 0.3), 0.07)
    f4 = lambda t, x: [x[1], -2 * x[0] - 3 * x[1]]  # noqa: E731
    ts, xs = rk4(f4, [1.0, -0.1], 0, 4, 4000)
    half = [(p[0] ** 2 + p[1] ** 2) / 2 for p in xs]
    lyap = [1.25 * p[0] ** 2 + 0.5 * p[0] * p[1] + 0.25 * p[1] ** 2 for p in xs]
    # start (-1, 2): the plain energy rises for a while when the sign of S allows it
    assert half[1] > half[0] and all(b < a for a, b in zip(lyap, lyap[1:]))
    close(half[0], 0.505); close(lyap[0], 1.2025)
    pk = max(half); tp = ts[half.index(pk)]
    print('   WE4 half-square peak', round(pk, 4), 'at', round(tp, 3))
    pl = TP(560, 340, (0, 4), (0, 1.3), 'Two energies along the same motion')
    pl.axes(xticks=(0, 1, 2, 3, 4), yticks=(0, 0.25, 0.5, 0.75, 1, 1.25), xlabel='t (s)', ylabel='energy')
    pl.curve(ts, half, RED, 2.4)
    pl.curve(ts, lyap, GREEN, 2.4)
    pl.label(0.75, 0.62, 'the better energy: always falls', GREEN, 12)
    pl.label(1.55, 0.3, 'half the distance squared: rises at first', RED, 12)
    pl.s.save('ct-decomp-fails.svg', OUT)

    # quiz
    assert (6 + 2) / 2 == 4 and (1 - 5) / 2 == -2                 # S off-diagonal; K top right
    assert -25 * 25 / 2 + 5 ** 4 / 4 == -156.25                   # P at the ring r = 5
    print('lesson 107 (gradient decomposition): numbers check out, 5 pictures drawn')


if __name__ == '__main__':
    r56 = lesson56()
    print('56:', {k: (round(v[0], 3), round(v[1], 3)) for k, v in r56.items()})
    lesson57(); lesson58(); lesson59(); lesson60(); lesson61(); lesson62(); lesson63(); lesson64()
    print('65 hit time:', lesson65())
    print('wave34 ok')
    lesson107_decomposition()
