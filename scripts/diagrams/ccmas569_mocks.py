"""Check the three LAG-SSG 569 mock exams (Computational Thermo-fluid Mechanics, CCMAS), then draw their pictures.

    python3 scripts/diagrams/ccmas569_mocks.py

Run from the vault root. Papers: unilag-ccmas-systems-engineering/500l/lag-ssg-569-mock-exam-1.md to -3.md. The sums come from
ideal_flow.py, pumps_turbines.py and seeing_flow.py. Output: fluid-mechanics/images/c569-*.svg.
"""
import math

from calculus_117 import arrow
from ideal_flow import cylinder, div, from_psi, vort, well
from mock_kit import BLUE, GREEN, GREY, INK, ORANGE, RED, SKY, Paper, Pic, axes, curve, drawn
from pumps_turbines import cross, euler, pelton, water_power, whirl
from seeing_flow import euler as step
from seeing_flow import mix, piv, puff
from seeing_flow import whirl as wheel

OUT = 'fluid-mechanics/images'
near = lambda a, b, tol=1e-9: abs(a - b) <= tol  # noqa: E731


def two_springs(k1, k2, F):
    """Solve [[k1 + k2, -k2], [-k2, k2]] u = [0, F]."""
    d = (k1 + k2) * k2 - k2 * k2
    return k2 * F / d, (k1 + k2) * F / d


def check():
    m1, m2, m3 = P = [Paper(f'unilag-ccmas-systems-engineering/500l/lag-ssg-569-mock-exam-{n}.md') for n in (1, 2, 3)]
    # mock 1
    assert near((.2 / .1) ** 2 * 1.2, 4.8) and near(1000 * math.pi * .04 / 4 * 1.2, 37.7, .05) and near(1000 * .0012 * 25 * 25, 750)
    m1.has('1a', '4.8', '37.7'), m1.has('1b', '30', '750')
    assert near(900 * 2 * .1 / .3, 600) and near(1000 * 2 * .1 / .001, 200000) and near(12 * 16 ** -.5, 3)
    m1.has('2a', '600', '200000'), m1.has('2b', '12', '3')
    f = lambda x, y: (2 * x + y, 3 * x - 2 * y)  # noqa: E731
    assert near(div(f), 0, 1e-6) and near(vort(f), 2, 1e-6)
    r, w = well(48 / 12, .04)
    assert near(r, 15.9, .05) and near(w, 100) and w / 2 < 60
    m1.has('3a', '2 rad/s'), m1.has('3b', '15.9', '100')
    assert near(water_power(.03, 30), 8829) and near(8829 / .75, 11772)
    m1.has('4a', '8829', '11772')
    u = two_springs(2e5 * 90 / 300, 2e5 * 45 / 300, 6000)
    assert near(u[0], .1) and near(u[1], .3) and (197 - 196) / 196 < .01
    m1.has('5a', '60000', '30000', '0.1', '0.3')
    assert [puff(b, 4, 2, 3, 2) for b in range(5)] == [(6, 4), (3, 4), (0, 4), (0, 2), (0, 0)] and near(piv(12, 5e-5, 5e-3), .12)
    m1.has('6a', '(6, 4)', '(3, 4)'), m1.has('6b', '0.12')
    # mock 2
    assert -60 - 4 * (2500 - 3000) == 1940 and near((.01 - .002) / 4, .002) and near(1.5 / .002, 750)
    m2.has('1a', '1940'), m2.has('1b', '0.002', '750')
    assert near(.5 ** 4 * 16, 1) and near(250 / 347, .72, .005) and near(25 / 347, .072, .0005)
    m2.has('2a', '1 mL/s', '16 times'), m2.has('2c', '0.72', '0.072')
    a, b = from_psi(lambda x, y: 4 * x * y)(2, 1)
    assert near(a, 8, 1e-6) and near(b, -4, 1e-6) and near(math.hypot(a, b), 8.94, .005)
    m2.has('3a', '8 m/s', '-4', '8.94')
    V = math.sqrt(2 * 9.81 * 45)
    assert near(V, 29.7, .05) and near(pelton(.1, 29.7, 14.85), 44105, 1) and near(water_power(.1, 45), 44145) and near(.343 * 6, 2.06, .005)
    m2.has('4a', '29.7', '14.85', '44105'), m2.has('4c', '2.06', '0.657')
    assert 8 / 2 == 2 / .5 == 4 and .5 / 4 == .125 and 8 * 200000 == 1600000 and 8 * 2 * 2 == 32
    m2.has('5a', '4', '0.125'), m2.has('5b', '1600000', '32')
    assert near(mix(6, 10, 2, 4, .5, .25), 6.75) and step(wheel, 1, 0, 1) == (1, 1) and step(wheel, 1, 1, 1) == (0, 2)
    m2.has('6a', '6.75'), m2.has('6b', '(1, 1)', '(0, 2)')
    # mock 3
    assert near(1000 * .004 * 5 * 5, 100) and near(100 * math.sqrt(2), 141, .5) and near((.05 - .02) / .01, 3)
    m3.has('1a', '20', '100', '141'), m3.has('1b', '0.03', '3')
    v = 2 * 4e-10 * 9810 / (9 * 1.8e-5)
    assert near(v, .0484, 5e-5) and near(1.5 / v, 31, .5)
    m3.has('2a', '0.0484', '31')
    assert near(.6 * (225 - 900), -405) and 405 * 3 == 1215 and near(div(lambda x, y: (5 * x, -5 * y)), 0, 1e-6)
    a, b = from_psi(lambda x, y: 5 * x * y)(.6, .4)
    assert near(a, 3, 1e-6) and near(b, -2, 1e-6)
    m3.has('3a', '30', '-405', '1215'), m3.has('3b', '-5')
    vt = whirl(18, 4, 45)
    assert near(200 * .09, 18) and near(vt, 14) and near(euler(18, vt), 25.7, .05) and near(9.9 - 3 - 1.2, 5.7)
    m3.has('4a', '18', '14', '25.7'), m3.has('4c', '5.7')
    u = two_springs(300, 600, 180)
    assert near(u[0], .6) and near(u[1], .9) and near(.004 / 5000, 8e-7) and near(.02 / 8e-7, 25000, 1e-6)
    m3.has('5a', '0.6', '0.9'), m3.has('5b', '0.0000008', '25000', '100000')
    assert .4 * 10 * 25 == 100 and near(.02 / 10, .002) and near(.004 / .002, 2) and near(.06 / 1.2, .05)
    m3.has('6a', '100', '0.004', '0.002', '2'), m3.has('6c', '5')
    return P


def pictures():
    s = Pic(620, 370, 'Closing a valve moves the operating point')
    P = axes(s, 70, 310, 500, 265, (0, 4), (0, 40), range(5), range(0, 41, 10), 'flow', 'head', grid=False, fx=lambda v: '', fy=lambda v: '')
    curve(s, P, lambda q: 34 - 1.5 * q * q, 0, 4, BLUE, 3), curve(s, P, lambda q: 15 + 1.4 * q * q, 0, 4, GREEN, 3), curve(s, P, lambda q: 15 + 5 * q * q, 0, 2.2, ORANGE, 3)
    for (H0, a, Hz, b), n, dx, dy, side in (((34, 1.5, 15, 1.4), 'valve open', 14, 6, 'start'), ((34, 1.5, 15, 5), 'half closed', -12, 190, 'end')):
        q = P(*cross(H0, a, Hz, b))
        s.circle(*q, 7, RED), s.t(q[0] + dx, q[1] + dy, n, RED, 15, side), s.line(q[0], q[1], q[0], 310, RED, 1.3, '5 4')
    s.t(*P(.55, 35.5), 'pump', BLUE, 16), s.t(*P(3.72, 37), 'pipe', GREEN, 16), s.t(*P(2.3, 37.5), 'pipe, valve half closed', ORANGE, 15, 'start'), s.t(60, P(0, 15)[1] + 5, 'tank', GREY, 14, 'end')
    s.save('c569-m1-valve.svg', OUT)

    s = Pic(600, 390, 'Pathline and streakline')
    P = axes(s, 70, 325, 480, 265, (-1, 7), (0, 5), range(0, 8), range(0, 6), 'east (m)', 'north (m)')
    for x in (1.5, 4.5):
        arrow(s, *P(x, 1.2), *P(x, 2.3), '#60a5fa', 3)
    s.t(*P(3, 1.65), 'wind now', '#60a5fa', 15)
    a, b, c, d = P(0, 0), P(6, 0), P(6, 4), P(0, 4)
    s.line(*a, *b, RED, 3.4, '8 6'), s.line(*b, *c, RED, 3.4, '8 6'), s.line(*a, *d, GREEN, 5), s.line(*d, *c, GREEN, 5)
    for i in range(5):
        s.circle(*P(*puff(i, 4, 2, 3, 2)), 8, INK)
    s.t(*P(3, .25), 'pathline of the first puff', RED, 15), s.t(*P(3, 3.5), 'streakline', GREEN, 15)
    s.save('c569-m1-puffs.svg', OUT)

    s = Pic(560, 310, 'Ideal wind round a chimney')
    cylinder(s, 270, 155, 72)
    s.add(f'<circle cx="270" cy="155" r="72" fill="#e2e8f0" stroke="{INK}" stroke-width="2.4"/>')
    for x, y, n, dx, dy, side in ((198, 155, 'still', 12, 5, 'start'), (342, 155, 'still', -12, 5, 'end')):
        s.circle(x, y, 7, RED), s.t(x + dx, y + dy, n, RED, 15, side)
    s.t(270, 108, '2U', ORANGE, 17), s.t(270, 214, '2U', ORANGE, 17), s.circle(270, 83, 6, ORANGE), s.circle(270, 227, 6, ORANGE), s.t(48, 160, 'U', BLUE, 17)
    s.save('c569-m2-chimney.svg', OUT)

    s = Pic(500, 380, 'Two steps of Euler')
    P = axes(s, 70, 320, 360, 270, (-1, 2), (0, 2.25), [-1, 0, 1, 2], [0, 1, 2], 'x (m)', 'y (m)', fx=lambda v: str(v).replace('-', '−'))
    s.arc(*P(0, 0), 120, 0, 180, BLUE, 3), arrow(s, *P(1, 0), *P(1, 1), RED, 3.6), arrow(s, *P(1, 1), *P(0, 2), RED, 3.6)
    for p, n, dx, dy in (((1, 0), 'start (1, 0)', 10, -10), ((1, 1), '(1, 1)', 12, 0), ((0, 2), '(0, 2)', 14, -4)):
        s.circle(*P(*p), 7, INK), s.t(P(*p)[0] + dx, P(*p)[1] + dy, n, INK, 15, 'start')
    s.t(*P(0, .72), 'should stay here', BLUE, 15)
    s.save('c569-m2-euler.svg', OUT)

    s = Pic(580, 350, 'Laminar and turbulent flow in a pipe')
    for y0, n, f in ((90, 'laminar', lambda t: 1 - t * t), (255, 'turbulent', lambda t: .82 * (1 - abs(t) ** 8))):
        s.line(60, y0 - 55, 540, y0 - 55, INK, 4), s.line(60, y0 + 55, 540, y0 + 55, INK, 4), s.t(70, y0 - 64, n, INK, 16, 'start')
        for i in range(-5, 6):
            t = i / 5.5
            arrow(s, 150, y0 + 55 * t, 150 + 260 * f(t), y0 + 55 * t, BLUE, 2.4)
        s.path('M ' + ' L '.join(f'{150 + 260 * f(k / 60):.1f} {y0 + 55 * k / 60:.1f}' for k in range(-60, 61)), RED, 2.6), s.line(150, y0 - 55, 150, y0 + 55, GREY, 1.4, '4 4')
    s.t(440, 95, 'a parabola', RED, 15, 'start'), s.t(400, 260, 'flat in the middle', RED, 15, 'start'), s.t(290, 338, 'at the wall the speed is zero', GREY, 14)
    s.save('c569-m3-profiles.svg', OUT)

    s = Pic(620, 260, 'A velocity triangle')
    k, x0, y0 = 28, 60, 190
    t = (x0 + 14 * k, y0 - 4 * k)
    arrow(s, x0, y0, x0 + 18 * k, y0, ORANGE, 3.6), arrow(s, x0 + 18 * k, y0, *t, GREEN, 3.6), arrow(s, x0, y0, *t, BLUE, 3.6), s.line(*t, t[0], y0, RED, 2, '5 4')
    s.t(x0 + 9 * k, y0 + 26, 'U = 18', ORANGE, 16), s.t(x0 + 16.6 * k, y0 - 68, 'W', GREEN, 17, 'start'), s.t(x0 + 6 * k, y0 - 62, 'V', BLUE, 17), s.t(t[0] - 10, y0 - 40, '4', RED, 16, 'end'), s.arc(x0 + 18 * k, y0, 46, 180, 135, INK, 2), s.t(x0 + 18 * k - 62, y0 - 14, '45°', INK, 14)
    s.dim(x0, 50, t[0], 50, '14', -12, RED)
    s.save('c569-m3-triangle.svg', OUT)


if __name__ == '__main__':
    P = check()
    pictures()
    drawn(P)
