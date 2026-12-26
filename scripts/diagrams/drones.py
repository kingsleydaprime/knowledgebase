"""Drones: thrust in a hover and a climb, leaning, motor mixing, holding a height, and range with wind. No numpy.

    python3 scripts/diagrams/drones.py

checks robotics/23 (unmanned aerial vehicles), then draws its pictures: robotics/images/uav-*.svg. Run from the vault root.
"""
import re
from math import acos, cos, degrees, radians, sin, sqrt, tan

from calculus_117 import arrow
from mock_kit import BLUE, GREEN, GREY, INK, ORANGE, RED, SKY, Pic, axes, curve
from robust_norms import box

OUT = 'robotics/images'
LESSON = 'robotics/23-unmanned-aerial-vehicles.md'
G = 9.81
near = lambda a, b, tol=1e-9: abs(a - b) <= tol  # noqa: E731


def hover(m, n=4):
    return m * G / n


def climb(F, m):
    return (F - m * G) / m


def mix(F, tp, tr, ty, arm, c):
    """front, back, left, right"""
    p, r, y = tp / (2 * arm), tr / (2 * arm), ty / (4 * c)
    return F / 4 + p + y, F / 4 - p + y, F / 4 + r - y, F / 4 - r - y


def lift(m, e, v, kp=2, kd=2.5):
    return m * (G + kp * e - kd * v)


def height(kd, m=2, target=10, dt=.002, end=12):
    """Climb from the ground, 10 m to go."""
    y, v, path = 0., 0., [(0., 0.)]
    for i in range(int(end / dt)):
        v += (lift(m, target - y, v, 2, kd) / m - G) * dt
        y += v * dt
        path.append(((i + 1) * dt, y))
    return path


def there_and_back(t, s, w):
    return t / (1 / (s + w) + 1 / (s - w))


def check():
    t = open(LESSON, encoding='utf-8').read()
    T = hover(2)
    assert near(T, 4.905) and near(T / .000012, 408750, 1e-6) and near(sqrt(T / .000012), 639, .5) and near(639 / 6.2832, 100, 2)
    assert near(climb(36, 2), 8.19) and near(climb(36, 2.8), 3.05, .005) and near(2.8 * G, 27.468) and near(36 / 27.468, 1.31, .005) and climb(36, 2.8) < climb(36, 2) / 2
    assert near(cos(radians(20)), .940, 5e-4) and near(tan(radians(20)), .364, 5e-4) and near(19.62 / .94, 20.9, .05) and near(G * .364, 3.57, .005)
    assert near(19.62 / .707, 27.8, .06) and near(degrees(acos(19.62 / 36)), 57, .1)
    f = mix(20, .5, 0, .04, .25, .02)
    assert [round(v, 9) for v in f] == [6.5, 4.5, 4.5, 4.5] and near(sum(f), 20)
    # the mixing really gives back the four commands
    F, a, c, tp, tr, ty = 20, .25, .02, .5, .3, .04
    fr, ba, le, ri = mix(F, tp, tr, ty, a, c)
    assert near((fr - ba) * a, tp) and near((le - ri) * a, tr) and near((fr + ba - le - ri) * c, ty)
    assert near(lift(2, 2, 1), 22.62) and near(2 * 11.31, 22.62)
    damp, free = height(2.5), height(0)
    assert near(damp[-1][1], 10, .01) and max(y for _, y in damp) < 10.6 and max(y for q, y in free if q > 9) > 19
    E = 22.2 * 5 * .8
    assert near(E, 88.8) and near(E / 333 * 3600, 960) and near(there_and_back(960, 12, 4), 5120) and near(there_and_back(960, 12, 0), 5760)
    assert near(5120 / 16, 320) and near(5120 / 8, 640)
    ans = [float(v) for v in re.findall(r'q: exact id="\w+" answer="([\d.]+)"', t)]
    mine = [hover(1.2), climb(70, 5), G * .176, mix(32, 0, .9, 0, .3, 1)[2], there_and_back(500, 18, 6)]
    assert len(ans) == 5 and all(near(a, b, .005) for a, b in zip(ans, mine)), (ans, mine)
    used, made = set(re.findall(r'images/(uav-[\w-]+\.svg)', t)), set(re.findall(r"'(uav-[\w-]+\.svg)'", open(__file__, encoding='utf-8').read()))
    assert used == made, used ^ made


def side(s, x, y, a=0, k=1., load=False):
    """A drone from the side, leaning a degrees to the right. Gives a function from its own frame to the page."""
    c, n = cos(radians(a)), sin(radians(a))
    q = lambda u, v: (x + k * (u * c + v * n), y + k * (u * n - v * c))  # noqa: E731
    s.line(*q(-80, 0), *q(80, 0), INK, 5 * k), s.poly([q(-26, -13), q(26, -13), q(26, 13), q(-26, 13)], SKY)
    for u in (-80, 80):
        s.line(*q(u, 0), *q(u, 15), INK, 4 * k), s.line(*q(u - 34, 16), *q(u + 34, 16), BLUE, 4 * k)
    if load:
        s.poly([q(-17, -16), q(17, -16), q(17, -42), q(-17, -42)], '#fecaca'), s.line(*q(-7, -29), *q(7, -29), RED, 3), s.line(*q(0, -22), *q(0, -36), RED, 3)
    return q


def above(s, x, y, L, names, r=36):
    """A quadrotor from above, front at the top. names: front, back, left, right as lists of text lines."""
    s.line(x, y - L, x, y + L, INK, 6), s.line(x - L, y, x + L, y, INK, 6), s.rect(x - 20, y - 20, 40, 40, SKY, INK, 2)
    s.poly([(x - 9, y - 6), (x + 9, y - 6), (x, y - 17)], INK)
    out = []
    for (dx, dy), text, turn in zip(((0, -1), (0, 1), (-1, 0), (1, 0)), names, (1, 1, -1, -1)):
        cx, cy, col = x + dx * L, y + dy * L, BLUE if turn > 0 else ORANGE
        s.add(f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{"#dbeafe" if turn > 0 else "#ffedd5"}" stroke="{col}" stroke-width="2.5"/>')
        for i, w in enumerate(text):
            s.t(cx, cy + 5 + 18 * (i - (len(text) - 1) / 2), w, INK, 15)
        out.append((cx, cy, col, turn))
    return out


def pictures():
    Pic.subscripts = True
    s = Pic(660, 300, 'Blood over a flooded road')
    s.rect(0, 250, 660, 50, '#dcfce7'), s.path('M 210 250 Q 330 262 450 250 L 480 300 L 180 300 Z', '#60a5fa', 1.5, '#93c5fd')
    s.rect(30, 160, 100, 90, '#e2e8f0', INK, 2), s.t(80, 215, 'hospital', INK, 14), s.rect(540, 190, 90, 60, '#fef3c7', INK, 2), s.poly([(530, 190), (640, 190), (585, 155)], '#fca5a5'), s.t(585, 226, 'clinic', INK, 14)
    side(s, 330, 90, 8, .8, True), s.path('M 80 150 Q 130 90 240 88', GREY, 2, dash='6 5'), s.path('M 425 95 Q 545 90 583 140', GREY, 2, dash='6 5'), arrow(s, 582, 138, 585, 148, GREY, 2)
    s.t(330, 284, 'the road is under water', INK, 14)
    s.save('uav-story.svg', OUT)

    s = Pic(700, 200, 'Three kinds of drone')
    side(s, 120, 90, 0, .9)
    s.poly([(270, 96), (430, 84), (446, 92), (430, 100), (285, 104)], SKY), s.poly([(335, 92), (375, 89), (350, 60), (330, 60)], '#93c5fd'), s.poly([(270, 96), (292, 95), (276, 68), (264, 68)], '#93c5fd'), s.line(450, 74, 450, 110, BLUE, 4)
    s.poly([(500, 96), (660, 84), (676, 92), (660, 100), (515, 104)], SKY), s.poly([(565, 92), (605, 89), (585, 118), (565, 118)], '#93c5fd'), s.line(680, 74, 680, 110, BLUE, 4)
    for x in (540, 632):
        s.line(x, 92, x, 64, INK, 4), s.line(x - 30, 62, x + 30, 62, BLUE, 4)
    for x, a, b in ((120, 'multirotor', 'hovers, short flights'), (360, 'fixed wing', 'goes far, cannot stop'), (590, 'hybrid', 'rises like the first, then flies like the second')):
        s.t(x, 158, a, INK, 16)
        s.t(x if x < 590 else 575, 180, b if x < 590 else 'up like one, on like the other', GREY, 13)
    s.save('uav-kinds.svg', OUT)

    s = Pic(560, 400, 'Neighbours turn in opposite directions')
    for cx, cy, col, turn in above(s, 280, 205, 125, (['front'], ['back'], ['left'], ['right'])):
        s.arc(cx, cy, 48, 150 if turn > 0 else 30, 30 if turn > 0 else 150, col, 3, head=True)
    s.t(20, 40, 'one way', BLUE, 15, 'start'), s.t(20, 62, 'the other way', ORANGE, 15, 'start')
    s.save('uav-top.svg', OUT)

    s = Pic(520, 300, 'A hover: up equals down')
    side(s, 260, 150, 0, 1.4)
    for x in (148, 190, 330, 372):
        arrow(s, x, 122, x, 66, RED, 3.4), s.t(x, 54, 'T', RED, 17)
    arrow(s, 260, 168, 260, 270, INK, 4), s.t(276, 250, 'm g', INK, 17, 'start'), s.t(260, 28, 'four thrusts', GREY, 14)
    s.save('uav-hover.svg', OUT)

    s = Pic(600, 340, 'Thrust grows with the square of the speed')
    P = axes(s, 70, 280, 490, 230, (0, 1400), (0, 24), range(0, 1401, 200), range(0, 25, 4), 'speed ω (rad/s)', 'thrust of one rotor (N)')
    curve(s, P, lambda w: .000012 * w * w, 0, 1400, BLUE, 3)
    for w, l in ((639, '639, 4.9 N'), (1278, '1278, 19.6 N')):
        p = P(w, .000012 * w * w)
        s.line(p[0], p[1], p[0], 280, GREY, 1.4, '5 4'), s.circle(*p, 6, RED), s.t(p[0] - 12, p[1] - 8, l, RED, 15, 'end')
    s.save('uav-ex1.svg', OUT)

    s = Pic(620, 190, 'What is left for climbing')
    k = 12
    for i, (m, lab) in enumerate(((2, 'empty, 2 kg'), (2.8, 'with the box, 2.8 kg'))):
        y, w = 30 + 66 * i, m * G
        s.rect(170, y, w * k, 40, '#cbd5e1', INK, 1.6), s.rect(170 + w * k, y, (36 - w) * k, 40, '#86efac', INK, 1.6)
        s.t(160, y + 26, lab, INK, 14, 'end'), s.t(170 + w * k / 2, y + 26, f'{w:.1f} N', INK, 15), s.t(170 + (w + 36) * k / 2, y + 26, f'{36 - w:.1f} N', INK, 15)
    s.t(170 + 118, 176, 'holds the weight', GREY, 14), s.t(170 + 33 * k, 176, 'is left to climb', GREEN, 14)
    s.save('uav-ex2.svg', OUT)

    s = Pic(560, 380, 'A lean splits the thrust')
    a, L, o = 25, 190, (230, 250)
    side(s, *o, a, 1.3)
    tip = (o[0] + L * sin(radians(a)), o[1] - L * cos(radians(a)))
    arrow(s, *o, *tip, RED, 4), arrow(s, *o, o[0], tip[1], GREEN, 3.4), arrow(s, o[0], tip[1], *tip, ORANGE, 3.4), arrow(s, *o, o[0], o[1] + 105, INK, 4)
    s.arc(*o, 92, 90 - a, 90, INK), s.t(o[0] + 24, o[1] - 104, 'φ', INK, 18), s.t(tip[0] + 10, tip[1] + 50, 'F', RED, 19), s.t(o[0] - 10, tip[1] + 70, 'F cos φ', GREEN, 16, 'end'), s.t((o[0] + tip[0]) / 2, tip[1] - 12, 'F sin φ', ORANGE, 16), s.t(o[0] + 14, o[1] + 100, 'm g', INK, 17, 'start')
    arrow(s, 400, 140, 500, 140, ORANGE, 3), s.t(450, 126, 'it moves this way', ORANGE, 14)
    s.save('uav-lean.svg', OUT)

    s = Pic(600, 340, 'The price of a lean')
    P = axes(s, 70, 280, 490, 230, (0, 60), (0, 40), range(0, 61, 10), range(0, 41, 10), 'lean (degrees)', 'thrust needed (N)')
    curve(s, P, lambda d: 19.62 / cos(radians(d)), 0, 60, BLUE, 3), s.line(*P(0, 36), *P(60, 36), RED, 2.4, '7 5'), s.t(*[v - d for v, d in zip(P(2, 36), (0, 8))], 'full power, 36 N', RED, 14, 'start')
    for d, f in ((0, 19.6), (20, 20.9), (45, 27.8)):
        p = P(d, 19.62 / cos(radians(d)))
        s.circle(*p, 6, INK), s.t(p[0] + 8, p[1] + 22, f, INK, 15, 'start')
    s.save('uav-ex3.svg', OUT)

    s = Pic(620, 430, 'Everybody shares the lift')
    above(s, 310, 215, 130, (['front'], ['back'], ['left'], ['right']))
    lab = lambda x, y, p, q, an: (s.t(x, y, 'lift', INK, 15, an), s.t(x, y + 19, p, GREEN if p[0] == '+' else RED, 15, an), s.t(x, y + 38, q, GREEN if q[0] == '+' else RED, 15, an))  # noqa: E731
    lab(362, 60, '+ pitch part', '+ yaw part', 'start'), lab(362, 340, '− pitch part', '+ yaw part', 'start'), lab(132, 190, '+ roll part', '− yaw part', 'end'), lab(488, 190, '− roll part', '− yaw part', 'start')
    s.dim(318, 238, 432, 238, 'l', 15)
    s.save('uav-mix.svg', OUT)

    s = Pic(560, 380, 'The answer, on the drone')
    above(s, 280, 190, 125, (['6.5 N'], ['4.5 N'], ['4.5 N'], ['4.5 N']))
    s.t(20, 40, 'sum: 20 N', INK, 16, 'start'), s.t(332, 70, 'front', GREY, 14, 'start')
    s.save('uav-ex4.svg', OUT)

    s = Pic(740, 240, 'Loops inside loops')
    names = (('position', '10–50 a second'), ('attitude', '250 a second'), ('rate', '1,000 a second'), ('mixing', ''), ('motors', ''))
    for i, (n, r) in enumerate(names):
        x = 14 + 146 * i
        box(s, x, 40, 122, 56, n, '', '#dcfce7' if i < 3 else SKY, GREEN if i < 3 else BLUE), s.t(x + 61, 28, r, GREY, 13)
        if i < 4:
            arrow(s, x + 122, 68, x + 144, 68, INK, 2.4)
    for x, l in ((75, 'GPS, camera'), (221, 'accelerometer'), (367, 'gyroscope')):
        box(s, x - 61, 160, 122, 44, l, '', '#fef3c7', ORANGE), arrow(s, x, 160, x, 99, ORANGE, 2.4)
    s.t(560, 187, 'the fastest loop keeps it from falling', GREY, 14)
    s.save('uav-loops.svg', OUT)

    s = Pic(620, 350, 'With and without damping')
    P = axes(s, 60, 285, 530, 220, (0, 12), (0, 20), range(0, 13, 2), range(0, 21, 5), 'time (s)', 'height (m)')
    s.line(*P(0, 10), *P(12, 10), GREEN, 2, '7 5')
    for kd, c, x, l in ((0, RED, 170, 'no damping part'), (2.5, BLUE, 400, 'with it')):
        s.path('M ' + ' L '.join('%.1f %.1f' % P(*p) for p in height(kd)[::40]), c, 3), s.line(x, 32, x + 26, 32, c, 4), s.t(x + 34, 37, l, c, 14, 'start')
    s.save('uav-ex5.svg', OUT)

    s = Pic(640, 200, 'The slow way home')
    k = .5
    s.t(20, 62, 'out, 16 m/s', INK, 14, 'start'), s.rect(140, 40, 320 * k, 36, '#86efac', INK, 1.6), s.t(140 + 160 * k, 63, '320 s', INK, 15)
    s.t(20, 122, 'back, 8 m/s', INK, 14, 'start'), s.rect(140 + 320 * k, 100, 640 * k, 36, '#fca5a5', INK, 1.6), s.t(140 + 640 * k, 123, '640 s', INK, 15)
    s.line(140 + 480 * k, 30, 140 + 480 * k, 150, GREY, 1.8, '5 4'), s.t(140 + 480 * k + 8, 40, 'half of the battery', GREY, 13, 'start'), s.t(140 + 480 * k, 180, '5,120 m each way, 960 s in all', INK, 14)
    s.save('uav-ex6.svg', OUT)


if __name__ == '__main__':
    check()
    pictures()
    print('all numbers agree; pictures drawn')
