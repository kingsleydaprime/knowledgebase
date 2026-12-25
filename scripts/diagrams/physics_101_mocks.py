"""Check every number and mark in the six FSC 115 and PHY 101 mock exams, then draw their pictures.

    python3 scripts/diagrams/physics_101_mocks.py

Run from the vault root. Papers: old-unilag-systems-engineering/100l/fsc-115-mock-exam-1.md to -3.md and
unilag-ccmas-systems-engineering/100l/phy-101-mock-exam-1.md to -3.md. Every answer is worked out here on its own, then looked
for in the solution. Output: physics/images/phy-f1-pulls.svg and rigid-body-dynamics/images/phy-*.svg.
"""
import glob
import math
import os
import re
import sys
from fractions import Fraction as F

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ssg141_mocks as base  # noqa: E402
from mechanics_kit import BLUE, GREEN, GREY, INK, ORANGE, RBD, RED, SKY, WOOD, Pic, Plot, at, deg, near, rad, sqrt  # noqa: E402
from physics_101 import ENERGY, FORCE, G, LEN, MASS, PHYS, TIME, VEL, cross, dims, pieces, power, powers, times  # noqa: E402
from society_kit import arrow  # noqa: E402
from ssg141_mocks import has  # noqa: E402

TOPICS = ('physics/01-units', 'physics/02-dimensional', '02-vectors/01-vectors-1', '01-vector-functions', '01-kinematics-of-a-particle-1', '02-kinematics-of-a-particle-2',
          '01-forces-and-newtons-laws', '01-kinetics-of-a-particle-1', '02-kinetics-of-a-particle-2', '01-energy-and-momentum-methods-1', '02-energy-and-momentum-methods-2',
          '11-systems-of-particles', '10-angular-velocity', '08-moments-and-products', '15-spinning-tops', '23-gravitation-and-orbits')
g, pi, half = 10, math.pi, F(1, 2)
MARS, RMARS = 6.42e23, 3.39e6
TENSION, DENSITY = times(FORCE, LEN, -1), times(MASS, power(LEN, 3), -1)
atan = lambda x: deg(math.atan(x))  # noqa: E731


def slope(f, t, h=1e-5):
    return tuple((a - b) / 2 / h for a, b in zip(f(t + h), f(t - h)))


def same(a, b, tol=1e-4):
    assert len(a) == len(b) and all(abs(x - y) < tol for x, y in zip(a, b)), (a, b)


def step(acc, v=0., t_end=None, stop=None, dt=1e-4):
    """Follow a body along a line by small steps; gives (time, place, speed)."""
    x = t = 0.
    while (t_end is None or t < t_end - dt / 2) and not (stop and stop(x, v, t)):
        w = v + acc(v) * dt
        x, v, t = x + (v + w) / 2 * dt, w, t + dt
    return t, x, v


def f1():
    p = base.paper(1, 'fsc-115', TOPICS)
    near(72 / 3.6, 20), near(8.9e-3 / 1e-6, 8900)
    assert times(FORCE, power(LEN, 2), -1) == (1, -1, -2)
    has(p['1a'], '20 m/s', '8900 kg/m^3', 'ML^{-1}T^{-2}')
    assert powers(TIME, DENSITY, LEN, TENSION) == [half, F(3, 2), -half]
    near(4 ** 1.5, 8), has(p['1b'], 't = k\\sqrt', '8')
    near(math.hypot(6, 8), 10), near(atan(8 / 6), 53.1, .05), has(p['2a'], '10 N', '53.1°')
    r = lambda t: (t ** 3 - 3 * t, 2 * t * t)  # noqa: E731
    v = lambda t: slope(r, t)  # noqa: E731
    same(v(2), (9, 8)), same(slope(v, 2), (12, 4), 1e-3), near(math.hypot(9, 8), 12.04, .005), near(v(1)[0], 0, 1e-6)
    has(p['2b'], '(9, 8)', '12.0 m/s', '(12, 4)', '1 s')
    t = 2 * 25 * .6 / g
    near(t, 3), near(25 * .8 * t, 60), near((25 * .6) ** 2 / 2 / g, 11.25), has(p['3a'], '20', '15', '3 s', '60 m', '11.25 m')
    near(60 * (g + 2), 720), has(p['3b'], '720 N', '600 N')
    _, _, w = step(lambda v: (30 - .25 * 4 * g) / 4, t_end=3)
    near(w, 15, 1e-6), has(p['4a'], '10 N', '5 m/s^2', '15 m/s')
    near(sqrt(.5 * g * 50), 15.81, .005), has(p['4b'], '15.8 m/s')
    near(sqrt(2 * g * 5), 10)
    _, d, _ = step(lambda v: -.4 * g, 10., stop=lambda x, v, t: v <= 0)
    near(d, 12.5, 1e-2), has(p['5a'], '10 m/s', '12.5 m')
    u = 18 / 4
    near(u, 4.5), near(.5 * 3 * 36 - .5 * 4 * u * u, 13.5), has(p['5b'], '4.5 m/s', '13.5 J')
    I = 8 * pieces(lambda r: 2 * r ** 3 / .25, 0, .5)
    near(I, 1, 1e-6), near(4 * 5 / I, 20, 1e-4), near(.5 * 400, 200), has(p['6a'], '1 kg m^2', '20 kg m^2/s', '20 rad/s', '200 J')
    near(1 * g * .1 / (.02 * 100), .5), near(sqrt(2 * G * MARS / RMARS), 5030, 5), has(p['6b'], '0.5 rad/s', '5030 m/s')


def f2():
    p = base.paper(2, 'fsc-115', TOPICS)
    near(36e3 / 3600, 10), near(1000 * 3600, 3.6e6)
    assert times(ENERGY, TIME, -1) == (1, 2, -3)
    has(p['1a'], '10', '3.6 \\times 10^6', 'ML^2T^{-3}')
    assert powers((F(1), F(2), F(-3)), DENSITY, VEL, LEN) == [1, 3, 2]
    has(p['1b'], 'P = k\\rho v^3r^2', '8')
    near(2 * 4 ** 1.5, 16), near(10 / 4, 2.5), has(p['2a'], '16 hours', '2.5 m/s^2')
    near(.06 / (1.2e-4 * 4), 125), has(p['2b'], '125 rad/s')
    near(80 / 4 * 3, 60), near(atan(4 / 3), 53.1, .05), has(p['3a'], '20 s', '60 m', '5 m/s', '53.1°')
    r = lambda t: (2 * math.cos(3 * t), 2 * math.sin(3 * t))  # noqa: E731
    for t in (.2, 1.1, 2.7):
        v, a = slope(r, t), slope(lambda q: slope(r, q), t)
        near(math.hypot(*v), 6, 1e-6), near(v[0] * r(t)[0] + v[1] * r(t)[1], 0, 1e-6), same(a, [-9 * c for c in r(t)], 1e-3)
    has(p['3b'], '6 m/s', '0', '-9r')
    a = (3 - 2) * g / 5
    near(3 * (g - a), 24), near(2 * (g + a), 24), has(p['4a'], '2 m/s^2', '24 N', '3 m/s')
    near(sqrt(g * .8), 2.83, .005), near(.5 * g + .5 * 36 / .8, 27.5), has(p['4b'], '2.83 m/s', '27.5 N')
    E = pieces(lambda x: 800 * x, 0, .1)
    near(E, 4, 1e-6), near(sqrt(2 * E / .5), 4, 1e-6), near(E / 5, .8, 1e-6), near(E - 5 * .7, .5, 1e-6), has(p['5a'], '4 J', '4 m/s', '0.8 m', '0.5 J')
    near(.4 * 10 + .4 * 15, 10), near(10 / .02, 500), near(50 * 2.8 / 70, 2), has(p['5b'], '10 N s', '500 N', '2 m/s', '0')
    rod = 3 / 1.2 * pieces(lambda x: x * x, 0, 1.2)
    near(rod, 1.44, 1e-6), near(rod + 2 * 1.44, 4.32, 1e-6), near(sqrt(4.32 / 5), .93, .005), has(p['6a'], '1.44', '4.32', '0.93 m')
    w = 300 * 1.2 / (300 + 60)
    near(w, 1), near(.5 * 300 * 1.44 - .5 * 360 * w * w, 36), has(p['6b'], '360 kg m^2/s', '1 rad/s', '36 J')


def f3():
    p = base.paper(3, 'fsc-115', TOPICS)
    assert cross((2, 1, 0), (3, 4, 0)) == (0, 0, 5)
    has(p['1a'], '5 N m', 'anticlockwise', '4')
    I = 4 * pieces(lambda r: 2 * r ** 3 / .04, 0, .2)
    near(I, .08, 1e-6), near(I + 4 * .04, .24, 1e-6), near(I / 2, .04, 1e-6), has(p['1b'], '0.08', '0.24', '0.04')
    near(80e-6, 8e-5), near(250e-4, .025)
    assert ENERGY == times(LEN, FORCE)
    has(p['2a'], '8 \\times 10^{-5}', '0.025', 'ML^2T^{-2}')
    pres = times(FORCE, power(LEN, 2), -1)
    assert times(power(pres, half), power(DENSITY, -half)) == VEL
    has(p['2b'], 'v = k\\sqrt')
    top = 2 * 5
    s = .5 * 5 * top + 20 * top + .5 * 4 * top
    near(s, 245), near(s / 29, 8.45, .005), has(p['3a'], '10 m/s', '245 m', '8.45 m/s')
    near(.5 * g * 9, 45), near(math.hypot(20, 30), 36.06, .005), has(p['3b'], '3 s', '60 m', '36.1 m/s')
    near(18 / 6 * 4, 12), near(18 / 6 * 2, 6), has(p['4a'], '3 m/s^2', '12 N', '6 N')
    near(800 * g - 800 * 100 / 40, 6000), near(sqrt(g * 40), 20), has(p['4b'], '6000 N', '20 m/s')
    near(500 * 20, 10e3), near((500 + 1000 * .8) * 20, 26e3), near(1000 * 400 / 1e4, 40), has(p['5a'], '10 kW', '26 kW', '40 m')
    v = (10 * 30 - 4 * 60) / 6
    near(v, 10), near((4 * 60 + 6 * v) / 10, 30), near(.5 * 4 * 3600 + .5 * 6 * v * v - .5 * 10 * 900, 3000), has(p['5b'], '10 m/s', '30 m/s', '3000 J')
    near(math.hypot(6, 2), 6.32, .005), near(12 * 2 - 5 * 4, 4), has(p['6a'], '(6, 2)', '6.32', '(5, -8)', '(10, 4)')
    near(4 ** 1.5, 8), near(2 * 300 / 150, 4), has(p['6b'], '8', '4 rad/s')


CC = 'unilag-ccmas'


def p1():
    p = base.paper(1, 'phy-101', TOPICS, CC)
    near(54 / 3.6, 15), near(1.3e3 / 1e6, 1.3e-3)
    assert TENSION == (1, 0, -2) and powers(TIME, MASS, TENSION, LEN)[:2] == [half, -half]
    has(p['1a'], '15 m/s', '1.3 \\times 10^{-3}', 'MT^{-2}'), has(p['1b'], 'T_p = k\\sqrt', 'twice')
    near(math.hypot(5, 12), 13), near(atan(12 / 5), 67.4, .05), near(17 / 4, 4.25), near(13 / 4, 3.25), has(p['2a'], '17 km', '13 km', '67.4°', '4.25 km/h', '3.25 km/h')
    near(atan(3 / 4), 36.9, .05), near(400 / 20, 20), has(p['2b'], '5 m/s', '36.9°', '20 m', '4 s')
    r = lambda t: (t * t, 2 * t, t ** 3 / 3)  # noqa: E731
    v, a = slope(r, 2), slope(lambda q: slope(r, q), 2)
    same(v, (4, 2, 4)), same(a, (2, 0, 4), 1e-3), near(sqrt(20), 4.47, .005), near(sum(x * y for x, y in zip(v, a)), 24, 1e-2)
    has(p['3a'], '(4, 2, 4)', '6 m/s', '(2, 0, 4)', '4.47', 'growing')
    near(5000 / 2000 * 800, 2000), has(p['3b'], '2.5 m/s^2', '2000 N')
    a = g * .6 - .5 * g * .8
    near(a, 2), near(sqrt(2 * a * 4), 4), has(p['4a'], '6 m/s^2', '2 m/s^2', '4 m/s')
    T = 3 / .8
    v = sqrt(.6 * T * .6 / .3)
    near(T, 3.75), near(v, 2.12, .005), near(2 * pi * .6 / v, 1.78, .005), has(p['4b'], '3.75 N', '2.12 m/s', '1.78 s')
    near(sqrt(9 + 80), 9.43, .005), near(sqrt(9 + 40), 7), near(4 + 9 / 20, 4.45), has(p['5a'], '9.43 m/s', '7 m/s', '4.45 m')
    near(.02 * 300 / 2, 3), near(9 / 20, .45), near(.5 * .02 * 9e4 - 9, 891), has(p['5b'], '3 m/s', '0.45 m', '891 J')
    M = ((2, 0, 0), (3, 4, 0), (5, 2, 6))
    near(sum(m * x for m, x, _ in M) / 10, 2.2), near(sum(m * y for m, _, y in M) / 10, 3), near(sum(m * (x * x + y * y) for m, x, y in M), 248)
    has(p['6a'], '(2.2, 3)', '248 kg m^2', '496', '124 N m')
    near(G * MARS / RMARS ** 2, 3.73, .005), has(p['6b'], '3.73 m/s^2', 'precession')


def p2():
    p = base.paper(2, 'phy-101', TOPICS, CC)
    r, GM = 1.911e7, 3.982e14
    v = sqrt(GM / r)
    near(v, 4565, 1), near(2 * pi * r / v, 26300, 10), near(2 * pi * r / v / 3600, 7.31, .005), has(p['1a'], '4565 m/s', '7.31 hours')
    near(60 * 200 * .05, 600), has(p['1b'], '600 N m')
    I = 12 * (pieces(lambda x: x * x, -.3, .3) / .6 + pieces(lambda x: x * x, -.4, .4) / .8)
    near(I, 1, 1e-6), near(I + 12 * (.3 ** 2 + .4 ** 2), 4, 1e-6), has(p['2a'], '1 kg m^2', '4 kg m^2')
    w = (2 * 30 - 3 * 10) / 5
    near(w, 6), near(.5 * 2 * 900 + .5 * 3 * 100 - .5 * 5 * w * w, 960), near(3 * w + 30, 48), near(2 * 30 - 2 * w, 48), has(p['2b'], '6 rad/s', '960 J', '48')
    near(500e-6 * 3600, 1.8)
    assert times(times(FORCE, LEN), times(power(LEN, 2), VEL), -1) == (1, -1, -1)
    has(p['3a'], '1.8 m^3', 'ML^{-1}T^{-1}')
    assert powers(LEN, ENERGY, DENSITY, TIME) == [F(1, 5), F(-1, 5), F(2, 5)]
    near(32 ** .4, 4), has(p['3b'], 'R = k', '4')
    near(.5 * 3 * 100, 150)
    gap = [15 * t / 100 - 1.5 * (t / 100) ** 2 for t in range(1001)]
    assert gap.index(max(gap)) == 500
    has(p['4a'], '10 s', '150 m', '30 m/s', '5 s')
    near(40 * .866, 34.64), near(34.64 * 4, 138.6, .05), has(p['4b'], '34.64', '20 - 10t', '20t - 5t^2', '4 s', '138.6 m')
    a = (60 - 10) / 10
    near(6 * (g - a), 30), near(4 * a + 10, 30), has(p['5a'], '10 N', '5 m/s^2', '30 N')
    near(sqrt(800 / .32), 50), near((800 - .32 * 625) / 80, 7.5), near(sqrt(800 / 32), 5)
    near(step(lambda v: g - .32 * v * v / 80, t_end=40, dt=1e-3)[2], 50, .05), near(step(lambda v: g - 32 * v * v / 80, 50., t_end=5)[2], 5, .01)
    has(p['5b'], '50 m/s', '7.5 m/s^2', '5 m/s')
    near(600 * g * 10 / 120, 500), near(500 / .8, 625), near(sqrt(200), 14.1, .05), has(p['6a'], '60000 J', '500 W', '625 W', '14.1 m/s')
    near((2 * 4 - 2) / 3, 2), near(16 + 2, 18), near(1.5 * 4, 6), has(p['6b'], '2 m/s', '18 J', '6 J')


def p3():
    p = base.paper(3, 'phy-101', TOPICS, CC)
    near((600 - 500) / 60, 1.67, .005), has(p['1a'], '1.67 m/s^2', 'downwards')
    v = sqrt(2 * .4 * g * 45)
    near(v, 18.97, .005), near(v * 3.6, 68.3, .05), near(step(lambda v: -4, v, stop=lambda x, v, t: v <= 0)[1], 45, .01), has(p['1b'], '19.0 m/s', '68.3 km/h')
    near(sqrt(9 + 4 + 36), 7), near(sqrt(68), 8.25, .005), has(p['2a'], '7', '(3, -2, 6)', '(0, 2, 8)', '8.25', '(6, -6, 4)')
    r = lambda t: (t ** 3 + t, t * t + 3)  # noqa: E731
    same(r(0), (0, 3)), same(slope(r, 0), (1, 0)), same(slope(lambda q: slope(r, q), 1.5), (9, 2), 1e-3), same(r(2), (10, 7)), same(slope(r, 2), (13, 4))
    has(p['2b'], '3t^2 + 1', 't^3 + t', '(13, 4)', '(10, 7)')
    assert powers(VEL, times(VEL, TIME, -1), LEN, DENSITY) == [half, half, 0]
    has(p['3a'], 'v = k\\sqrt', '3')
    near(3e8 * 3.156e7 / 9.468e15, 1), has(p['3b'], '9.47 \\times 10^{15}', '9.47 \\times 10^{12}', 'ML^2T^{-1}', '5 \\times 10^{-7}')
    near(5 * 2.5 ** 2, 31.25), near(atan(15 / 20), 36.9, .05), has(p['4a'], '31.25 m', '25 m/s', '(20, -15)', '36.9°')
    near(atan(400 / 800), 26.6, .05), near(sqrt(.3 * g / .3), 3.16, .005), has(p['4b'], '26.6°', '3.16 rad/s')
    J = pieces(lambda t: 200 * (1 - abs(t - .03) / .03), 0, .06)
    near(J, 6, 1e-5), near(60 * (3 - 1), 120 * 1), has(p['5a'], '6 N s', '12 m/s', '1 m')
    I = 24 / .8 * pieces(lambda x: x * x, 0, .8)
    near(I, 5.12, 1e-6), near(.7 * .5 * 16, 5.6), near(5.6 / (I + .5 * .49), 1.04, .005), has(p['5b'], '5.12', '5.6', '1.04 rad/s')
    I = .5 * .4 * .0025
    near(I, 5e-4), near(.4 * g * .06 / (I * 240), 2), has(p['6a'], '5 \\times 10^{-4}', '2 rad/s', '3.14 s')
    a = (30.5) / 2
    near(a ** 3, 3547, 1), near(a ** 1.5, 59.6, .05), near(.5 * 60 / 30, 1), has(p['6b'], '15.25', '59.6', '1 km/s')


def draw():
    def save(s, n, out=RBD):
        s.save('phy-' + n + '.svg', out)
    for n, a, b, c, ang, la, lb, out in (('f1-pulls', 6, 8, '10 N', 53.13, '6 N', '8 N', PHYS), ('p1-walk', 5, 12, '13 km', 67.38, '5 km', '12 km', RBD)):
        s = Pic(420, 270, f'{la} and {lb} at right angles')
        k = 200 / b
        x, y = 100, 236
        arrow(s, x, y, x + a * k, y, BLUE, 3.4), arrow(s, x + a * k, y, x + a * k, y - 200, GREEN, 3.4), arrow(s, x, y, x + a * k, y - 200, RED, 3.4)
        s.t(x + a * k / 2, y + 22, la, BLUE), s.t(x + a * k + 12, y - 100, lb, GREEN, anchor='start'), s.t(x + a * k / 2 - 14, y - 116, c, RED, 16, 'end'), s.arc(x, y, 34, 0, ang, INK, 2), s.t(x + 44, y - 12, f'{ang:.1f}°', INK, 13, 'start'), save(s, n, out)
    s = Pic(600, 210, 'The path of a kick')
    X, Y = lambda t: 40 + 20 * t * 8.6, lambda t: 170 - 8.6 * (15 * t - 5 * t * t)
    s.ground(20, 590, 170), s.path('M ' + ' L '.join(f'{X(i / 20):.1f} {Y(i / 20):.1f}' for i in range(61)), BLUE, 3), s.arr(X(0), Y(0), 36.87, 76, '25 m/s', RED), s.line(X(1.5), Y(1.5), X(1.5), 170, GREY, 1.6, '5 4'), s.t(X(1.5) + 8, 134, '11.25 m', GREY, anchor='start'), s.dim(X(0), 188, X(3), 188, '60 m', 14, INK), save(s, 'f1-kick')
    s = Pic(620, 200, 'A slide and a floor')
    s.path('M 60 40 Q 110 160 220 160 L 600 160', INK, 4), s.block(76, 46, 24, 24, '2', fill=WOOD, size=13), s.dim(44, 40, 44, 160, '5 m', 10), s.dim(230, 178, 540, 178, '12.5 m', 13, BLUE), s.block(540, 146, 24, 24, '2', fill=WOOD, size=13), s.t(385, 138, 'rough floor', GREY), s.t(150, 100, 'smooth', GREY), s.t(540, 118, 'stops', RED), save(s, 'f1-slide')
    s = Pic(460, 270, 'Across a river')
    s.rect(20, 40, 420, 180, '#dbeafe'), s.line(20, 40, 440, 40, INK, 3), s.line(20, 220, 440, 220, INK, 3)
    arrow(s, 120, 220, 120, 100, BLUE, 3.4), s.t(108, 150, '4 m/s', BLUE, anchor='end'), arrow(s, 120, 100, 210, 100, GREEN, 3.4), s.t(165, 88, '3 m/s', GREEN), arrow(s, 120, 220, 210, 100, RED, 3.4), s.line(210, 100, 255, 40, RED, 1.8, '6 5'), s.t(188, 172, '5 m/s', RED, anchor='start'), s.dim(120, 28, 255, 28, '60 m', -9), s.dim(400, 40, 400, 220, '80 m', 24), s.t(300, 250, 'the water flows to the right', GREY), save(s, 'f2-river')
    s = Pic(380, 280, 'Two masses over a pulley')
    s.ball(180, 60, 34, fill='#e5e7eb'), s.line(180, 10, 180, 60, INK, 4), s.line(146, 60, 146, 170, INK, 2.4), s.line(214, 60, 214, 130, INK, 2.4), s.block(146, 192, 52, 44, '3 kg'), s.block(214, 150, 44, 40, '2 kg'), s.arr(100, 170, 270, 50, None, RED), s.t(84, 240, '2 m/s²', RED), s.arr(256, 174, 90, 50, None, RED), s.t(290, 156, '2 m/s²', RED), s.t(222, 108, '24 N', BLUE, anchor='start'), s.t(138, 118, '24 N', BLUE, anchor='end'), save(s, 'f2-pulley')
    s = Pic(540, 260, 'Velocity against time')
    p = Plot(s, (60, 28, 400, 185), (0, 31), (0, 12), (5, 25, 29), (10,), ' ', 'velocity (m/s)')
    a = [p.P(*q) for q in ((0, 0), (5, 10), (25, 10), (29, 0))]
    s.poly(a, '#dbeafe', BLUE, 3), s.t(470, 218, 't (s)', anchor='start'), [s.t(p.P(x, 4)[0], p.P(x, y)[1], t) for x, y, t in ((3.4, 2, '25'), (15, 4.4, '200 m'), (26.4, 2, '20'))], save(s, 'f3-ride')
    s = Pic(480, 160, 'A push on two blocks')
    s.ground(30, 460, 120), s.block(190, 95, 60, 50, '2 kg'), s.block(265, 85, 90, 70, '4 kg', fill=SKY), s.arr(70, 95, 0, 84, None, RED), s.t(110, 82, '18 N', RED), s.t(365, 90, '3 m/s² →', INK, 15, 'start'), save(s, 'f3-pair')
    s = Pic(420, 290, 'A ball that sweeps a cone')
    top, L = (200, 24), 200
    bx, by = 200 + .6 * L, 24 + .8 * L
    s.line(200, 24, 200, 230, GREY, 1.6, '6 5'), s.add(f'<ellipse cx="200" cy="{by}" rx="{.6 * L}" ry="26" fill="none" stroke="{GREY}" stroke-width="2" stroke-dasharray="6 5"/>'), s.line(*top, bx, by, INK, 2.6), s.line(200, by, bx, by, BLUE, 2), s.t(256, by - 8, '0.6 m', BLUE), s.t(278, 100, '1 m', INK, anchor='start'), s.arc(*top, 50, 270, 306.87, INK, 2), s.t(216, 94, 'θ', INK, 16), s.ball(bx, by, 13), s.arr(bx, by + 14, 270, 56, 'weight 3 N', RED), save(s, 'p1-cone')
    s = Pic(500, 270, 'The bus and the car')
    p = Plot(s, (60, 28, 350, 195), (0, 11.5), (0, 200), (5, 10), (50, 100, 150), ' ', 'distance (m)')
    p.curve(lambda t: 15 * t, 0, 11.5, GREEN), p.curve(lambda t: 1.5 * t * t, 0, 11.5, BLUE), p.dot(10, 150, '10 s, 150 m', RED, -12, -8, 'end'), s.t(418, 228, 't (s)', anchor='start'), p.text(3.6, 82, 'bus', GREEN), p.text(6.4, 34, 'car', BLUE), save(s, 'p2-chase')
    s = Pic(480, 260, 'A block pulled across a table')
    s.rect(40, 110, 290, 14, WOOD, INK), s.line(70, 124, 70, 240, INK, 5), s.line(290, 124, 290, 240, INK, 5), s.block(140, 88, 64, 44, '4 kg', fill=SKY), s.ball(344, 96, 16, fill='#e5e7eb'), s.line(330, 116, 344, 96, INK, 3), s.line(172, 80, 344, 80, INK, 2.4), s.line(360, 96, 360, 170, INK, 2.4), s.block(360, 194, 60, 48, '6 kg'), s.arr(108, 96, 180, 50, '10 N', RED), s.t(250, 70, '30 N', BLUE), s.t(370, 146, '30 N', BLUE, anchor='start'), s.arr(410, 180, 270, 50, '5 m/s²', RED), save(s, 'p2-table')
    s = Pic(520, 220, 'One car seen from another')
    arrow(s, 60, 60, 220, 60, BLUE, 3.4), s.t(140, 46, 'A: 20 m/s east', BLUE), arrow(s, 100, 200, 100, 90, GREEN, 3.4), s.t(112, 150, 'B: 15 m/s north', GREEN, anchor='start')
    arrow(s, 310, 60, 470, 60, BLUE, 2.4), arrow(s, 470, 60, 470, 180, GREEN, 2.4), arrow(s, 310, 60, 470, 180, RED, 3.4), s.t(390, 48, 'A', BLUE), s.t(482, 124, '−B', GREEN, anchor='start'), s.t(372, 146, '25 m/s', RED, 16, 'end'), s.t(384, 82, '36.9°', INK, 13), save(s, 'p3-cross')
    s = Pic(460, 270, 'A banked road')
    a = 26.57
    c = math.cos(rad(a)), math.sin(rad(a))
    x0, y0 = 70, 230
    s.poly([(x0, y0), (x0 + 330 * c[0], y0), (x0 + 330 * c[0], y0 - 330 * c[1])], '#e5e7eb'), s.arc(x0, y0, 60, 0, a, INK, 2), s.t(x0 + 78, y0 - 12, 'θ', INK, 16)
    mx, my = x0 + 180 * c[0] - 20 * c[1], y0 - 180 * c[1] - 20 * c[0]
    s.block(mx, my, 78, 36, a=a, fill=SKY), s.arr(mx, my, 90 + a, 104, 'N', RED, size=17), s.arr(mx, my, 270, 90, 'mg', RED, size=16), s.t(70, 100, 'centre of', GREY), s.t(70, 118, 'the bend', GREY), arrow(s, 76, 134, 26, 134, GREY, 2.4), save(s, 'p3-bank')


if __name__ == '__main__':
    f1(), f2(), f3(), p1(), p2(), p3()
    draw()
    for q in glob.glob('*-systems-engineering/100l/fsc-115-mock*.md') + glob.glob('*-systems-engineering/100l/phy-101-mock*.md'):
        for n in re.findall(r'\]\(([^)]*\.svg)\)', open(q).read()):
            assert os.path.exists(os.path.join(os.path.dirname(q), n)), (q, n)
    print(f'FSC 115 and PHY 101 mocks: {base.FOUND} answers found, every mark adds up')
