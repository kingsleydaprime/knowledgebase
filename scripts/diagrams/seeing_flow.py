"""Seeing flow: pathlines and streaklines, PIV, bilinear interpolation, Euler and midpoint steps, frames and errors, without numpy.

    python3 scripts/diagrams/seeing_flow.py

checks fluid-mechanics/16 (seeing flow), then draws its pictures: fluid-mechanics/images/see-*.svg. Run from the vault root.
"""
import colorsys
import math
import random
import re

from calculus_117 import arrow
from ideal_flow import trace
from mock_kit import BLUE, GREEN, GREY, INK, ORANGE, RED, SKY, Pic, axes
from robust_norms import box

OUT = 'fluid-mechanics/images'
LESSON = 'fluid-mechanics/16-seeing-flow.md'
near = lambda a, b, tol=1e-9: abs(a - b) <= tol  # noqa: E731


def puff(born, now, turn, east, north):
    """Where a puff is that left (0, 0) at `born`: the wind blows east until `turn`, then north."""
    return east * max(0, turn - born), north * (now - max(born, turn))


def piv(n, scale, dt):
    return n * scale / dt


def mix(a, b, c, d, fx, fy):
    """Bottom left a, bottom right b, top left c, top right d."""
    lo, hi = a + fx * (b - a), c + fx * (d - c)
    return lo + fy * (hi - lo)


def euler(f, x, y, dt):
    u, v = f(x, y)
    return x + u * dt, y + v * dt


def midpoint(f, x, y, dt):
    u, v = f(*euler(f, x, y, dt / 2))
    return x + u * dt, y + v * dt


whirl = lambda x, y: (-y, x)  # noqa: E731


def turn(step, n):
    x, y = 1., 0.
    for _ in range(n):
        x, y = step(whirl, x, y, 2 * math.pi / n)
    return math.hypot(x, y)


def check():
    t = open(LESSON, encoding='utf-8').read()
    places = [puff(b, 5, 3, 2, 2) for b in range(6)]
    assert places == [(6, 4), (4, 4), (2, 4), (0, 4), (0, 2), (0, 0)] and '| ' + ' | '.join(str(p) for p in places) + ' |' in t
    assert [puff(b, 5, 2, 2, 1) for b in range(3)] == [(4, 3), (2, 3), (0, 3)]
    assert near(piv(8, 1e-4, 2e-3), .4) and near(piv(1.5, 1e-4, 2e-3), .075) and near(piv(6, 2.5e-4, 1e-3), 1.5)
    assert near(mix(2, 4, 3, 7, .25, .5), 3.25) and near(mix(4, 8, 2, 6, .5, .5), 5)
    assert euler(whirl, 1, 0, .5) == (1, .5) and near(math.hypot(1, .5), 1.118, .0005) and midpoint(whirl, 1, 0, .5) == (.875, .5) and near(math.hypot(.875, .5), 1.008, .0005)
    assert near(euler(whirl, 2, 0, .1)[1], .2)
    for n in (20, 100, 500):
        assert f'{n:5}  {turn(euler, n):6.3f}  {turn(midpoint, n):9.3f}' in t, (n, turn(euler, n), turn(midpoint, n))
    assert near(.25 * 8 * 25, 50) and near(.25 / 50, .005) and near(.01 / 20, .0005) and near(.005 / .0005, 10) and near(.2 * 10 / .5, 1 / .25) and near(.03 / 30, .001)
    assert near((.42 - .4) / .4 * 100, 5) and .4 * 1.03 < .42 < .4 * 1.1
    x, y = .1, 2.
    for _ in range(20):
        x, y = midpoint(lambda a, b: (a, -b), x, y, .1)
        assert near(x * y, .2, .001)                                             # the practice: the product hardly changes
    used, made = set(re.findall(r'images/(see-[\w-]+\.svg)', t)), set(re.findall(r"'(see-[\w-]+\.svg)'", open(__file__, encoding='utf-8').read()))
    assert used == made, used ^ made


VORT = [(1.4, .42, -1), (2.6, -.42, 1), (3.8, .42, -1), (5.0, -.42, 1)]


def street(x, y, g=1.5, core=.3):
    """A stream with a row of whirls behind a post at (0, 0)."""
    u, v = 1., 0.
    for a, b, s in [(-1., .42, -1), (.2, -.42, 1), *VORT, (6.2, .42, -1), (7.4, -.42, 1)]:
        dx, dy = x - a, y - b
        k = s * g / (2 * math.pi * (dx * dx + dy * dy + core ** 2))
        u, v = u - k * dy, v + k * dx
    return u, v


def lerp(cols, f):
    f = min(max(f, 0), 1) * (len(cols) - 1)
    i = min(int(f), len(cols) - 2)
    a, b = cols[i], cols[i + 1]
    return '#' + ''.join('%02x' % round(p + (q - p) * (f - i)) for p, q in zip(a, b))


STEADY = [(68, 1, 84), (59, 82, 139), (33, 145, 140), (94, 201, 98), (253, 231, 37)]


def smoke(s, x0, y0, k, ys, xr, color=GREY, w=2):
    """Smooth lines round a circle of radius 1 (times k) with a flat wake behind it."""
    for y in ys:
        for sg in (1, -1):
            s.path(f'M {x0 - 2.6 * k:.0f} {y0 - sg * y * k:.0f} C {x0 - 1.4 * k:.0f} {y0 - sg * y * k:.0f} {x0 - 1.2 * k:.0f} {y0 - sg * (1.08 + .8 * y) * k:.0f} {x0:.0f} {y0 - sg * (1.08 + .8 * y) * k:.0f} S {x0 + 1.6 * k:.0f} {y0 - sg * (1.05 + .85 * y) * k:.0f} {x0 + xr * k:.0f} {y0 - sg * (1.05 + .85 * y) * k:.0f}', color, w)


def pictures():
    rnd = random.Random(7)
    s = Pic(720, 330, 'Two roads to a picture of a flow')
    box(s, 16, 40, 130, 66, 'real flow', 'smoke, dye', '#dcfce7', GREEN), box(s, 190, 40, 130, 66, 'camera', '', '#dcfce7', GREEN), box(s, 16, 220, 130, 66, 'equations', 'on a grid', SKY, BLUE), box(s, 190, 220, 130, 66, 'numbers', 'u, v, p', SKY, BLUE)
    arrow(s, 146, 73, 187, 73, GREEN, 2.8), arrow(s, 146, 253, 187, 253, BLUE, 2.8), arrow(s, 320, 80, 392, 130, GREEN, 2.8), arrow(s, 320, 246, 392, 200, BLUE, 2.8)
    s.rect(398, 70, 306, 190, '#f8fafc', INK, 2), smoke(s, 500, 165, 34, (.15, .7, 1.3), 5.4), s.add(f'<circle cx="500" cy="165" r="34" fill="#cbd5e1" stroke="{INK}" stroke-width="2"/>'), s.t(550, 290, 'the same picture', INK, 15)
    s.save('see-two.svg', OUT)

    s = Pic(720, 420, 'Streamline, pathline, streakline, timeline')
    for i, (n, sub) in enumerate((('streamline', 'one moment'), ('pathline', 'one particle'), ('streakline', 'one place'), ('timeline', 'let go together'))):
        x0, y0 = 10 + 355 * (i % 2), 10 + 205 * (i // 2)
        s.rect(x0, y0, 345, 195, '#f8fafc', GREY, 1.4), s.t(x0 + 12, y0 + 24, n, INK, 16, 'start'), s.t(x0 + 333, y0 + 24, sub, GREY, 14, 'end')
    f = lambda x, y: (1, .8 * math.sin(x / 48))  # noqa: E731
    for i in range(7):
        for j in range(4):
            x, y = 40 + 45 * i, 60 + 38 * j
            u, v = f(x, y)
            n = math.hypot(u, v)
            arrow(s, x, y, x + 24 * u / n, y + 24 * v / n, '#93c5fd', 1.8)
    p = trace(f, 30, 90, 3, 200, lambda x, y: x > 340)
    s.path('M ' + ' L '.join('%.1f %.1f' % q for q in p), RED, 3.4)
    s.path('M 395 170 C 440 60 500 60 540 120 S 640 180 680 80', RED, 3, dash='7 6'), s.circle(680, 80, 9, ORANGE), s.t(395, 190, 'then', GREY, 13), s.t(670, 60, 'now', GREY, 13)
    s.rect(40, 330, 26, 70, '#b45309', INK, 1.6)
    q = [(53 + 9 * i, 326 - 38 * math.sin(i / 7) - 2.1 * i) for i in range(31)]
    for i, (x, y) in enumerate(q):
        s.circle(x, y, 3 + i * .22, '#94a3b8')
    s.t(80, 390, 'fixed chimney', GREY, 13, 'start')
    for x0, k in ((400, 0), (470, 60), (540, 120)):
        for j in range(9):
            y = 262 + 16 * j
            s.circle(x0 + k * (1 - ((j - 4) / 4.6) ** 2), y, 4.5, RED if k else GREY)
    s.line(385, 250, 700, 250, INK, 2.4), s.line(385, 402, 700, 402, INK, 2.4)
    s.save('see-lines.svg', OUT)

    s = Pic(620, 420, 'Pathline and streakline of a chimney when the wind turns')
    P = axes(s, 70, 350, 480, 290, (-1, 7), (0, 5), range(0, 8), range(0, 6), 'east (m)', 'north (m)')
    for x in (1.5, 3.5, 5.3):
        for y in (1, 2.6):
            a, b = P(x, y), P(x, y + .7)
            arrow(s, *a, *b, '#93c5fd', 2.2)
    a, b, c, d = P(0, 0), P(6, 0), P(6, 4), P(0, 4)
    s.line(*a, *b, RED, 3.4, '8 6'), s.line(*b, *c, RED, 3.4, '8 6'), s.line(*a, *d, GREEN, 5), s.line(*d, *c, GREEN, 5)
    for i in range(6):
        s.circle(*P(*puff(i, 5, 3, 2, 2)), 8, INK), s.t(P(*puff(i, 5, 3, 2, 2))[0] + (0 if i < 4 else 20), P(*puff(i, 5, 3, 2, 2))[1] - (14 if i < 4 else -5), i, INK, 14)
    s.t(*P(3.4, .2), 'pathline of puff 0', RED, 15), s.t(*P(2.6, 3.55), 'streakline: what you see', GREEN, 15)
    s.save('see-ex1.svg', OUT)

    s = Pic(700, 270, 'Smoke and threads on a model car')
    s.line(20, 226, 680, 226, INK, 2.6), s.line(20, 30, 680, 30, INK, 2.6)
    s.path('M 200 206 L 205 170 C 240 160 270 160 285 150 C 310 118 330 112 380 112 C 430 112 440 125 462 150 L 490 158 L 494 206 Z', INK, 2.4, '#fde68a')
    for x in (250, 440):
        s.ball(x, 208, 18, fill='#475569')
    for k in range(5):
        y0 = 150 - 24 * k
        s.path(f'M 20 {y0 + 18} C 150 {y0 + 18} 210 {y0 + 2} 290 {100 - 14 * k} S 420 {92 - 14 * k} 480 {104 - 13 * k} S 600 {110 - 12 * k} 680 {110 - 12 * k}', GREY, 2.2)
    for x, y, a in ((325, 114, 8), (355, 110, 2), (385, 110, -2), (415, 113, -10)):
        s.line(x, y, x + 18 * math.cos(math.radians(a)), y - 18 * math.sin(math.radians(a)), RED, 3)
    for x, y, a in ((464, 150, 70), (476, 156, 200), (488, 158, 110), (492, 176, 30), (494, 192, -60)):
        s.line(x, y, x + 18 * math.cos(math.radians(a)), y - 18 * math.sin(math.radians(a)), RED, 3)
    for x, y, a, b in ((540, 150, 200, -110), (545, 192, 160, 470), (610, 170, 200, -110)):
        s.arc(x, y, 15, a, b, GREY, 2, head=True)
    s.t(60, 48, 'smoke', GREY, 15), s.t(362, 142, 'threads lie flat', RED, 14), s.t(560, 252, 'threads shake: the flow has let go', RED, 14)
    s.save('see-tunnel.svg', OUT)

    s = Pic(640, 300, 'Two photographs 2 milliseconds apart')
    g = [(rnd.uniform(25, 165), rnd.uniform(20, 180)) for _ in range(15)]
    for x0, n in ((40, 'first photograph'), (360, '2 ms later')):
        s.rect(x0, 40, 240, 200, '#0f172a', INK, 2), s.t(x0 + 120, 268, n, INK, 15)
        for x, y in g:
            if x0 == 360:
                s.add(f'<circle cx="{x0 + x:.1f}" cy="{40 + y:.1f}" r="4.5" fill="none" stroke="#64748b" stroke-width="1.5"/>')
            s.circle(x0 + x + (48 if x0 == 360 else 0), 40 + y, 4.5, '#f8fafc')
    x, y = g[0]
    arrow(s, 360 + x, 40 + y, 360 + x + 46, 40 + y, RED, 3.2), s.t(480, 28, 'moved 8 pixels', RED, 16)
    s.save('see-piv.svg', OUT)

    s = Pic(700, 520, 'Three pictures of one flow')
    for i, n in enumerate(('arrows', 'streamlines', 'vorticity')):
        y0, x0, k = 92 + 168 * i, 90, 88
        s.rect(20, y0 - 72, 660, 144, '#f8fafc', GREY, 1.4)
        P = lambda x, y: (x0 + k * x, y0 - k * y)  # noqa: E731
        if i == 0:
            for a in range(14):
                for b in range(5):
                    x, y = .65 + .43 * a, -.64 + .32 * b
                    u, v = street(x, y)
                    arrow(s, *P(x, y), *P(x + .17 * u, y + .17 * v), BLUE, 1.7)
        elif i == 1:
            for b in (-.72, -.5, -.3, -.1, .1, .3, .5, .72):
                pts = trace(street, .6, b, .03, 320, lambda x, y: x > 6.6 or abs(y) > .8)
                s.path('M ' + ' L '.join('%.1f %.1f' % P(*p) for p in pts), BLUE, 2.2)
        else:
            for a, b, sg in VORT:
                for r in (.4, .31, .22, .13):
                    s.add('<circle cx="%.1f" cy="%.1f" r="%.1f" fill="%s" fill-opacity=".32"/>' % (*P(a, b), r * k, RED if sg > 0 else BLUE))
        s.add(f'<circle cx="{x0}" cy="{y0}" r="26" fill="#cbd5e1" stroke="{INK}" stroke-width="2"/>'), s.t(30, y0 - 54, n, INK, 14, 'start')
    s.t(30, 92 + 336 + 62, 'red: left, blue: right', GREY, 13, 'start')
    s.save('see-three.svg', OUT)

    s = Pic(640, 270, 'The same ramp in two colour maps')
    for y0, n, col in ((44, 'rainbow: stripes that are not there', lambda f: '#%02x%02x%02x' % tuple(round(255 * c) for c in colorsys.hsv_to_rgb(.72 * (1 - f), 1, 1))), (152, 'steady: dark to light', lambda f: lerp(STEADY, f))):
        s.t(30, y0 - 8, n, INK, 15, 'start')
        for i in range(145):
            s.rect(30 + 4 * i, y0, 4.4, 62, col(i / 144))
        s.rect(30, y0, 580, 62, 'none', INK, 1.4)
    for f in range(5):
        s.text(30 + 145 * f, 236, 25 * f, size=13)
    s.t(320, 258, 'pressure (Pa)', GREY, 14)
    s.save('see-colour.svg', OUT)

    s = Pic(460, 330, 'Mixing the four corners of a cell')
    s.rect(110, 50, 230, 220, '#f0f9ff', INK, 2.2)
    for x, y, v, dx in ((110, 270, 2, -20), (340, 270, 4, 20), (110, 50, 3, -20), (340, 50, 7, 20)):
        s.circle(x, y, 8, BLUE), s.t(x + dx, y + 6, v, BLUE, 19)
    x = 110 + .25 * 230
    s.line(x, 50, x, 270, GREY, 1.8, '6 5')
    for y, v, c in ((270, '2.5', ORANGE), (50, '4', ORANGE), (160, '3.25', RED)):
        s.circle(x, y, 8, c)
    s.t(x, 296, '2.5', ORANGE, 17), s.t(x, 34, '4', ORANGE, 17), s.t(x + 16, 166, '3.25', RED, 18, 'start'), s.t(230, 320, 'speeds in m/s', GREY, 14)
    s.save('see-ex3.svg', OUT)

    s = Pic(520, 390, 'One step of Euler and one midpoint step')
    k, x0, y0 = 300, 60, 340
    P = lambda x, y: (x0 + k * x, y0 - k * y)  # noqa: E731
    s.arc(x0, y0, k, 0, 62, BLUE, 3), s.line(x0, y0, x0 + 400, y0, GREY, 1.5), s.circle(x0, y0, 5, INK), s.t(x0, y0 + 24, 'middle', GREY, 14)
    arrow(s, *P(1, 0), *P(1, .5), RED, 3.6), arrow(s, *P(1, 0), *P(.875, .5), GREEN, 3.6), s.circle(*P(1, .25), 5, ORANGE), s.circle(*P(1, 0), 7, INK)
    s.t(P(1, 0)[0] + 6, y0 + 24, 'start (1, 0)', INK, 14), s.t(P(1, .5)[0] + 12, P(1, .5)[1] + 2, 'Euler (1, 0.5)', RED, 15, 'start'), s.t(P(1, .25)[0] + 12, P(1, .25)[1] + 5, 'halfway', ORANGE, 14, 'start')
    s.t(P(.875, .5)[0] - 14, P(.875, .5)[1] + 16, 'midpoint (0.875, 0.5)', GREEN, 15, 'end'), s.t(P(.42, .86)[0], P(.42, .86)[1], 'the true road', BLUE, 15, 'end')
    s.save('see-ex4.svg', OUT)

    s = Pic(700, 230, 'Pictures and steps on a time line')
    s.line(40, 60, 660, 60, INK, 2.4)
    for i in range(51):
        s.line(40 + 12.4 * i, 50, 40 + 12.4 * i, 70, BLUE, 2.2)
    s.t(350, 32, '0.25 s of real time: 50 pictures, 2 s on the screen', BLUE, 15)
    s.poly([(288, 72), (300.4, 72), (560, 150), (140, 150)], '#fef3c7', '#fef3c7', 1, .8), s.line(140, 160, 560, 160, INK, 2.4)
    for i in range(11):
        big = i in (0, 10)
        s.line(140 + 42 * i, 148 if big else 153, 140 + 42 * i, 172 if big else 167, BLUE if big else RED, 3.4 if big else 2.2)
    s.t(350, 204, 'between two pictures: ten steps of 0.0005 s', RED, 15)
    s.save('see-frames.svg', OUT)

    s = Pic(700, 340, 'The screen of a virtual laboratory')
    s.rect(14, 14, 672, 312, '#f1f5f9', INK, 2.4), s.rect(30, 30, 420, 210, '#ffffff', GREY, 1.4)
    smoke(s, 170, 135, 36, (.15, .7, 1.35), 7.6), s.add(f'<circle cx="170" cy="135" r="36" fill="#cbd5e1" stroke="{INK}" stroke-width="2"/>')
    for x, y, a, b in ((250, 118, 200, -110), (300, 152, 160, 470), (350, 118, 200, -110), (400, 152, 160, 470)):
        s.arc(x, y, 13, a, b, GREY, 2, head=True)
    s.t(40, 270, 'speed', INK, 15, 'start'), s.line(110, 265, 390, 265, GREY, 5), s.circle(250, 265, 11, BLUE), s.t(402, 270, '10 m/s', BLUE, 15, 'start'), s.t(40, 304, 'size', INK, 15, 'start'), s.line(110, 299, 390, 299, GREY, 5), s.circle(180, 299, 11, BLUE), s.t(402, 304, '0.5 m', BLUE, 15, 'start')
    s.arc(570, 110, 62, 200, -20, INK, 3), arrow(s, 570, 110, 604, 70, RED, 3), s.t(570, 142, 'pressure', GREY, 14)
    for i, r in enumerate((('speed', 'whirls a second'), ('5', '2'), ('10', '4'), ('20', '?'))):
        s.rect(480, 176 + 32 * i, 60, 32, '#ffffff', GREY, 1.2), s.rect(540, 176 + 32 * i, 132, 32, '#ffffff', GREY, 1.2)
        s.t(510, 197 + 32 * i, r[0], INK, 13.5), s.t(606, 197 + 32 * i, r[1], INK, 13.5)
    s.save('see-vlab.svg', OUT)

    s = Pic(620, 220, 'Model against measurement')
    X = lambda v: 60 + (v - .34) / .12 * 500  # noqa: E731
    s.rect(X(.36), 40, X(.44) - X(.36), 110, '#dcfce7'), s.t(X(.36) + 6, 32, 'the class accepts 0.36 to 0.44', GREEN, 14, 'start')
    s.line(60, 150, 560, 150, INK, 2)
    for i in range(7):
        v = .34 + .02 * i
        s.line(X(v), 150, X(v), 156, INK, 1.6), s.text(X(v), 172, f'{v:.2f}', size=12.5)
    s.line(X(.388), 110, X(.412), 110, BLUE, 4), s.line(X(.388), 100, X(.388), 120, BLUE, 3), s.line(X(.412), 100, X(.412), 120, BLUE, 3), s.circle(X(.4), 110, 8, BLUE), s.t(X(.4), 88, 'measured', BLUE, 15), s.circle(X(.42), 110, 8, RED), s.t(X(.42) + 14, 115, 'model', RED, 15, 'start'), s.t(310, 202, 'speed in the middle of the pipe (m/s)', GREY, 14)
    s.save('see-ex6.svg', OUT)


if __name__ == '__main__':
    check()
    pictures()
    print('all numbers agree; pictures drawn')
