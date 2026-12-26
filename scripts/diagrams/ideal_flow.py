"""Ideal and two-dimensional flow: divergence, vorticity, stream functions, a well in a stream, a cylinder and lift, without numpy.

    python3 scripts/diagrams/ideal_flow.py

checks fluid-mechanics/11 (ideal and two-dimensional flow), then draws its pictures: fluid-mechanics/images/idf-*.svg.
Run from the vault root.
"""
import math
import re

from calculus_117 import arrow
from mock_kit import BLUE, GREEN, GREY, INK, ORANGE, RED, SKY, Pic, axes, curve

OUT = 'fluid-mechanics/images'
LESSON = 'fluid-mechanics/11-ideal-and-two-dimensional-flow.md'
near = lambda a, b, tol=1e-9: abs(a - b) <= tol  # noqa: E731


def div(f, x=.7, y=1.3, h=1e-4):
    """Divergence of f(x, y) -> (u, v), from small steps."""
    return (f(x + h, y)[0] - f(x - h, y)[0] + f(x, y + h)[1] - f(x, y - h)[1]) / 2 / h


def vort(f, x=.7, y=1.3, h=1e-4):
    return (f(x + h, y)[1] - f(x - h, y)[1] - f(x, y + h)[0] + f(x, y - h)[0]) / 2 / h


def from_psi(psi):
    h = 1e-5
    return lambda x, y: ((psi(x, y + h) - psi(x, y - h)) / 2 / h, -(psi(x + h, y) - psi(x - h, y)) / 2 / h)


def well(m, U):
    """Still point behind the well, and the width of the strip far upstream."""
    return m / (2 * math.pi * U), m / U


def cp(deg):
    return 1 - 4 * math.sin(math.radians(deg)) ** 2


def trace(f, x, y, ds, n, stop=lambda x, y: False):
    """Follow the arrows of f from (x, y) in n steps of length ds (midpoint steps)."""
    pts = [(x, y)]
    for _ in range(n):
        u, v = f(x, y)
        s = math.hypot(u, v) or 1e-12
        u, v = f(x + ds / 2 * u / s, y + ds / 2 * v / s)
        s = math.hypot(u, v) or 1e-12
        x, y = x + ds * u / s, y + ds * v / s
        if stop(x, y):
            break
        pts.append((x, y))
    return pts


def round_body(x, y, a=1.):
    r2 = x * x + y * y
    return 1 - a * a * (x * x - y * y) / r2 ** 2, -2 * a * a * x * y / r2 ** 2


def check():
    t = open(LESSON, encoding='utf-8').read()
    assert near(div(lambda x, y: (3 * x, -3 * y)), 0, 1e-6) and near(div(lambda x, y: (2 * x, y)), 3, 1e-6) and near(div(lambda x, y: (4 * x + y, -4 * y)), 0, 1e-6)
    assert near(vort(lambda x, y: (-2 * y, 2 * x)), 4, 1e-6) and near(vort(lambda x, y: (5 * y, 0)), -5, 1e-6) and near(vort(lambda x, y: (-4 * y, 6 * x)), 10, 1e-6)
    u, v = from_psi(lambda x, y: 3 * x * y)(1, 2)
    assert near(u, 3, 1e-6) and near(v, -6, 1e-6) and near(math.hypot(u, v), 6.71, .005)
    assert near(math.hypot(*from_psi(lambda x, y: 3 * y - 4 * x)(1, 2)), 5, 1e-6)
    r, w = well(3.14, .05)
    assert near(r, 10, .02) and near(w, 62.8) and near(w / 2, 31.4) and near(well(60 / 15, .1)[1], 40)
    stream = lambda x, y: (.05 - 3.14 / 2 / math.pi * x / (x * x + y * y), -3.14 / 2 / math.pi * y / (x * x + y * y))  # noqa: E731
    assert near(math.hypot(*stream(r, 0)), 0, 1e-9)                              # the water really stands still there
    end = trace(stream, -2000, 20, 1, 2100, lambda x, y: math.hypot(x, y) < 1.5)
    assert len(end) < 2100 and trace(stream, -2000, 34, 1, 2100)[-1][0] > 50     # 20 m to the side ends in the well, 34 m passes
    for d in (0, 30, 90, 180):                                                   # surface speed 2U sin(angle), against the flow itself
        a = math.radians(180 - d)
        assert near(math.hypot(*round_body(math.cos(a), math.sin(a))), 2 * math.sin(math.radians(d)), 1e-9)
    assert near(cp(0), 1) and near(cp(90), -3) and near(cp(30), 0) and near(.6 * (100 - 400), -180) and near(.6 * 100, 60) and 180 * 2 == 360
    assert near(1.2 * 50 * 20, 1200) and near(1100 * 9.81, 10791)
    push = sum(cp(d) * math.cos(math.radians(d)) for d in range(360))
    assert near(push, 0, 1e-9)                                                   # no drag
    used, made = set(re.findall(r'images/(idf-[\w-]+\.svg)', t)), set(re.findall(r"'(idf-[\w-]+\.svg)'", open(__file__, encoding='utf-8').read()))
    assert used == made, used ^ made


def flow(s, P, pts, color=BLUE, w=2.2, head=.5):
    """A streamline through data points, with one arrow head part of the way along."""
    q = [P(*p) for p in pts]
    s.path('M ' + ' L '.join('%.1f %.1f' % p for p in q), color, w)
    i = max(1, min(len(q) - 1, int(len(q) * head)))
    j = max(0, i - 3)
    arrow(s, *q[j], *q[i], color, w)


def place(x0, y0, k):
    return lambda x, y: (x0 + k * x, y0 - k * y)


def cylinder(s, x0, y0, k, xr=(-2.6, 2.6), ys=(.12, .45, .85, 1.3), color=BLUE):
    P = place(x0, y0, k)
    for y in ys:
        for sg in (1, -1):
            flow(s, P, trace(round_body, xr[0], sg * y, .05, 400, lambda x, y: x > xr[1]), color, 2, .22)
    return P


def pictures():
    s = Pic(700, 300, 'The same flow at every height')
    for y, lab in ((95, 'cut at head height'), (225, 'cut at knee height')):
        s.poly([(150, y + 45), (560, y + 45), (640, y - 45), (230, y - 45)], '#f0f9ff', BLUE, 1.4)
    s.poly([(365, 30), (425, 30), (425, 262), (365, 262)], '#e2e8f0', INK, 2)
    for y in (30, 95, 225, 262):
        s.add(f'<ellipse cx="395" cy="{y}" rx="30" ry="10" fill="#cbd5e1" stroke="{INK}" stroke-width="2"/>')
    for y in (95, 225):
        for d in (-28, 28):
            top = y + d * 1.36
            s.path(f'M {200 - d * .8:.0f} {y + d} C 310 {y + d} 330 {top:.0f} 395 {top:.0f} C 460 {top:.0f} 480 {y + d} {590 - d * .8:.0f} {y + d}', BLUE, 2.4)
            arrow(s, 255, y + d, 285, y + d, BLUE, 2.4)
        s.t(135, y + 5, 'wind', BLUE, 15, 'end'), arrow(s, 140, y, 190, y, BLUE, 3)
    s.t(650, 60, 'cut at', GREY, 14, 'start'), s.t(650, 78, 'head', GREY, 14, 'start'), s.t(650, 190, 'cut at', GREY, 14, 'start'), s.t(650, 208, 'knee', GREY, 14, 'start')
    s.save('idf-planes.svg', OUT)

    s = Pic(640, 260, 'A square of fluid keeps its area')
    s.rect(60, 75, 120, 120, SKY, BLUE, 2.4), s.t(120, 140, '1 × 1 = 1'), s.t(120, 222, 'before', GREY, 14)
    arrow(s, 215, 135, 290, 135, INK, 2.8), s.t(252, 122, 'later', GREY, 14)
    s.rect(330, 97.5, 160, 90, SKY, BLUE, 2.4), s.t(410, 147, '1.33 × 0.75 = 1'), s.t(410, 222, 'after', GREY, 14)
    arrow(s, 494, 142, 550, 142, RED, 3), s.t(556, 137, 'longer', RED, 14, 'start'), s.t(556, 155, 'along x', RED, 14, 'start'), arrow(s, 410, 50, 410, 92, GREEN, 3), s.t(420, 62, 'shorter along y', GREEN, 14, 'start')
    s.save('idf-square.svg', OUT)

    s = Pic(680, 300, 'Two flows')
    P = place(170, 250, 90)
    s.ground(30, 310, 250)
    for c in (.25, .7, 1.3):
        for sg in (1, -1):
            flow(s, P, trace(lambda x, y: (3 * x, -3 * y), sg * c / 2.2, 2.2, .03, 220, lambda x, y: abs(x) > 1.5), BLUE, 2.4, .55)
    s.t(170, 28, 'flow A: divergence 0', GREEN, 16)
    s.circle(510, 150, 5, INK)
    for i in range(8):
        a = math.radians(45 * i + 20)
        u, v = 2 * math.cos(a), math.sin(a)
        n = math.hypot(u, v) * 48
        arrow(s, 510 + 14 * math.cos(a), 150 - 14 * math.sin(a), 510 + n * u / math.hypot(u, v) + 10 * math.cos(a), 150 - n * v / math.hypot(u, v) - 10 * math.sin(a), RED, 2.6)
    s.t(510, 28, 'flow B: divergence 3', RED, 16), s.t(510, 282, 'every piece swells', GREY, 14)
    s.save('idf-ex1.svg', OUT)

    s = Pic(680, 320, 'Matches in a bucket and round a drain')
    for x0, head, turn in ((170, 'turning bucket: they spin', True), (510, 'round a drain: they do not', False)):
        s.add(f'<circle cx="{x0}" cy="170" r="125" fill="#f0f9ff" stroke="{INK if turn else GREY}" stroke-width="2.4"/>'), s.t(x0, 28, head, RED if turn else GREEN, 16)
        s.arc(x0, 170, 85, 0, 340, BLUE, 1.8, head=True)
        if not turn:
            s.circle(x0, 170, 9, INK)
        for a in (90, 210, 330):
            x, y, b = x0 + 85 * math.cos(math.radians(a)), 170 - 85 * math.sin(math.radians(a)), math.radians(a if turn else 90)
            s.line(x - 22 * math.cos(b), y + 22 * math.sin(b), x + 22 * math.cos(b), y - 22 * math.sin(b), '#b45309', 6), s.circle(x + 22 * math.cos(b), y - 22 * math.sin(b), 6, RED)
    s.save('idf-spin.svg', OUT)

    s = Pic(620, 260, 'Straight layers can spin a match')
    s.ground(60, 560, 220)
    for i in range(1, 6):
        arrow(s, 90, 220 - 34 * i, 90 + 34 * i, 220 - 34 * i, BLUE, 2.8)
    s.line(90, 220, 90 + 34 * 5.4, 220 - 34 * 5.4, GREY, 1.5, '5 4'), s.t(200, 24, 'u = 5y', BLUE, 16)
    s.line(410, 190, 410, 90, '#b45309', 7), s.circle(410, 90, 7, RED), arrow(s, 420, 95, 500, 95, BLUE, 3.4), arrow(s, 420, 185, 445, 185, BLUE, 2.4)
    s.arc(410, 140, 78, 75, 15, RED, 2.8, head=True), s.t(505, 146, 'tips over', RED, 15, 'start')
    s.save('idf-ex2.svg', OUT)

    s = Pic(560, 380, 'Streamlines in a corner')
    P = axes(s, 60, 325, 460, 285, (0, 5), (0, 3.1), range(6), range(4), 'x (m)', 'y (m)')
    a, b = 6 / 3, 12 / 3
    s.add('<path d="M ' + ' L '.join('%.1f %.1f' % P(x / 50, a / (x / 50)) for x in range(int(a / 3.1 * 50) + 1, 251)) + ' L ' + ' L '.join('%.1f %.1f' % P(x / 50, b / (x / 50)) for x in range(250, int(b / 3.1 * 50), -1)) + ' Z" fill="#dbeafe"/>')
    for psi in (3, 6, 9, 12):
        c = psi / 3
        flow(s, P, [(x / 50, c / (x / 50)) for x in range(int(c / 3.1 * 50) + 1, 251)], RED if psi in (6, 12) else BLUE, 2.6, .7)
        q = P(c / 2.75, 2.75)
        s.rect(q[0] - 12, q[1] - 12, 25, 19, '#ffffff'), s.t(q[0], q[1] + 4, psi, INK, 14)
    s.t(*P(3.85, 1.62), '6 m²/s between the red lines', RED, 14), s.t(*P(3.9, 2.42), 'numbers on the', GREY, 13.5), s.t(*P(3.9, 2.24), 'lines are ψ', GREY, 13.5)
    s.save('idf-psi.svg', OUT)

    s = Pic(520, 400, 'The speed at one point')
    P = axes(s, 60, 345, 420, 310, (0, 4), (0, 3), range(5), range(4), 'x (m)', 'y (m)')
    for c in (.5, 1, 3):
        flow(s, P, [(x / 50, c / (x / 50)) for x in range(int(c / 3 * 50) + 1, 201)], '#93c5fd', 2, .8)
    flow(s, P, [(x / 50, 2 / (x / 50)) for x in range(34, 201)], BLUE, 2.8, .8)
    q = P(1, 2)
    k = 24
    arrow(s, *q, q[0] + 3 * k, q[1], GREEN, 3), arrow(s, *q, q[0], q[1] + 6 * k, ORANGE, 3), arrow(s, *q, q[0] + 3 * k, q[1] + 6 * k, RED, 3.6), s.circle(*q, 6, INK)
    s.t(q[0] + 40, q[1] - 10, 'u = 3', GREEN, 15), s.t(q[0] - 8, q[1] + 90, 'v = −6', ORANGE, 15, 'end'), s.t(q[0] + 80, q[1] + 140, 'V = 6.71', RED, 15, 'start'), s.t(q[0] - 10, q[1] - 8, '(1, 2)', INK, 14, 'end')
    s.save('idf-ex3.svg', OUT)

    s = Pic(520, 400, 'A flow net')
    P = axes(s, 60, 345, 420, 310, (0, 4), (0, 3), range(5), range(4), 'x (m)', 'y (m)', grid=False)
    for i in range(1, 9):
        c = i * .75
        pts = [(x / 50, c / (x / 50)) for x in range(int(c / 3 * 50) + 1, 201)]
        if len(pts) > 6:
            flow(s, P, pts, BLUE, 2, .6)
    for i in range(-10, 21):
        c = i * 1.5 / 2
        pts = []
        for j in range(0, 301):                           # x² − y² = 2c, so the cells are squares
            y = j / 100
            if y * y + 2 * c >= 0 and math.sqrt(y * y + 2 * c) <= 4:
                pts.append(P(math.sqrt(y * y + 2 * c), y))
        if len(pts) > 6:
            s.path('M ' + ' L '.join('%.1f %.1f' % p for p in pts), ORANGE, 1.6)
    s.t(330, 30, 'streamlines', BLUE, 15), s.t(440, 30, 'equal φ', ORANGE, 15)
    s.save('idf-net.svg', OUT)

    s = Pic(720, 230, 'Four blocks')
    for i, n in enumerate(('uniform stream', 'source', 'vortex', 'doublet')):
        x0 = 92 + 179 * i
        s.rect(x0 - 80, 14, 160, 160, '#f8fafc', GREY, 1.4), s.t(x0, 204, n, INK, 15)
    for y in (40, 67, 94, 121, 148):
        arrow(s, 28, y, 152, y, BLUE, 2.4)
    for i in range(8):
        a = math.radians(45 * i)
        arrow(s, 271 + 12 * math.cos(a), 94 - 12 * math.sin(a), 271 + 64 * math.cos(a), 94 - 64 * math.sin(a), GREEN, 2.4)
    s.circle(271, 94, 6, INK), s.circle(450, 94, 6, INK), s.circle(629, 94, 6, INK)
    for r in (24, 44, 64):
        s.arc(450, 94, r, 20, 355, ORANGE, 2.4, head=True)
    for r in (15, 24, 36):
        for sg in (1, -1):
            s.add(f'<circle cx="629" cy="{94 + sg * r}" r="{r}" fill="none" stroke="{RED}" stroke-width="2.2"/>'), arrow(s, 632, 94 + sg * 2 * r, 622, 94 + sg * 2 * r, RED, 2.2)
    s.save('idf-blocks.svg', OUT)

    s = Pic(700, 380, 'A borehole in moving groundwater')
    P = place(420, 190, 3.6)
    f = lambda x, y: (.05 - 3.14 / 2 / math.pi * x / (x * x + y * y), -3.14 / 2 / math.pi * y / (x * x + y * y))  # noqa: E731
    edge = trace(lambda x, y: tuple(-c for c in f(x, y)), 10.02, .4, 1, 160, lambda x, y: x < -112)
    s.poly([P(*p) for p in edge] + [P(x, -y) for x, y in reversed(edge)], '#dcfce7', '#dcfce7', 1)
    for sg in (1, -1):
        s.path('M ' + ' L '.join('%.1f %.1f' % P(x, sg * y) for x, y in edge), GREEN, 2.6, dash='7 5')
        for y0 in (5, 13, 21, 34, 44):
            pts = trace(f, -112, sg * y0, .8, 400, lambda x, y: x > 74 or math.hypot(x, y) < 2)
            flow(s, P, pts, BLUE, 2, .3)
    s.circle(*P(0, 0), 9, INK), s.rect(P(0, 0)[0] - 74, P(0, 0)[1] - 11, 60, 22, '#dcfce7'), s.t(P(0, 0)[0] - 44, P(0, 0)[1] + 5, 'borehole', INK, 14), s.circle(*P(10, 0), 6, RED), s.t(P(10, 0)[0] + 12, P(10, 0)[1] + 5, 'still, 10 m behind it', RED, 14, 'start')
    q = P(-92, -20)
    s.rect(q[0] - 9, q[1] - 9, 18, 18, '#b45309', INK, 1.6), s.t(q[0] + 16, q[1] + 24, 'soakaway', '#b45309', 14, 'start')
    s.t(20, 24, '62.8 m far upstream', GREEN, 15, 'start'), s.t(690, 24, 'groundwater, 0.05 m a day', BLUE, 15, 'end')
    s.save('idf-ex4.svg', OUT)

    s = Pic(760, 310, 'Ideal flow round a tank, and its pressure')
    cylinder(s, 180, 150, 66)
    s.add(f'<circle cx="180" cy="150" r="66" fill="#e2e8f0" stroke="{INK}" stroke-width="2.4"/>')
    s.circle(114, 150, 6, RED), s.line(180, 150, 114, 150, GREY, 1.5, '4 4'), s.line(180, 150, 180 - 66 * math.cos(math.radians(50)), 150 - 66 * math.sin(math.radians(50)), GREY, 1.8)
    s.arc(180, 150, 28, 180, 130, RED, 2), s.t(143, 139, 'θ', RED, 15), s.t(122, 171, 'still', RED, 13.5, 'start'), s.t(182, 101, '2U', RED, 16)
    P = axes(s, 440, 255, 290, 215, (0, 180), (-3, 1), [0, 45, 90, 135, 180], [-3, -2, -1, 0, 1], 'angle from the front (degrees)', 'pressure coefficient', fy=lambda v: str(v).replace('-', '−'))
    s.line(*P(0, 0), *P(180, 0), GREY, 1.6), curve(s, P, cp, 0, 180, RED, 3)
    s.save('idf-cylinder.svg', OUT)

    s = Pic(620, 330, 'Pressure on the tank in a storm')
    s.add(f'<circle cx="330" cy="165" r="80" fill="#e2e8f0" stroke="{INK}" stroke-width="2.6"/>'), s.t(330, 170, 'tank', INK, 16)
    for y in (90, 165, 240):
        arrow(s, 40, y, 110, y, BLUE, 3)
    s.t(75, 70, '10 m/s', BLUE, 15)
    arrow(s, 190, 165, 245, 165, GREEN, 4), s.t(215, 150, '+60 Pa', GREEN, 15)
    arrow(s, 330, 82, 330, 28, RED, 4), arrow(s, 330, 248, 330, 302, RED, 4), s.t(344, 50, '−180 Pa: pulls out', RED, 15, 'start'), s.t(344, 292, '−180 Pa: pulls out', RED, 15, 'start')
    s.arc(330, 165, 83, 75, 105, ORANGE, 8), s.t(395, 84, 'the sheet: 360 N', ORANGE, 15, 'start')
    s.save('idf-ex5.svg', OUT)

    s = Pic(740, 290, 'Ideal and real flow behind a tank')
    cylinder(s, 175, 150, 58)
    s.add(f'<circle cx="175" cy="150" r="58" fill="#e2e8f0" stroke="{INK}" stroke-width="2.4"/>'), s.t(175, 26, 'ideal: no wake, no drag', GREEN, 16)
    s.path('M 470 97 C 560 80 640 84 725 84 L 725 216 C 640 216 560 220 470 203 Z', '#fee2e2', 1, '#fee2e2')
    for sg in (1, -1):
        for y0, y1 in ((8, 66), (26, 78), (50, 92), (76, 108)):
            s.path(f'M 385 {150 - sg * y0} C 430 {150 - sg * (y0 + 2)} 440 {150 - sg * y1} 490 {150 - sg * y1} C 560 {150 - sg * (y1 + 4)} 640 {150 - sg * (y1 + 2)} 722 {150 - sg * (y1 + 2)}', BLUE, 2), arrow(s, 640, 150 - sg * (y1 + 3), 668, 150 - sg * (y1 + 3), BLUE, 2)
    s.add(f'<circle cx="485" cy="150" r="58" fill="#e2e8f0" stroke="{INK}" stroke-width="2.4"/>'), s.t(560, 26, 'real: a wide wake', RED, 16)
    for x, y, a, b in ((585, 122, 200, -120), (585, 178, 160, 480), (655, 130, 200, -120), (655, 172, 160, 480)):
        s.arc(x, y, 17, a, b, RED, 2.2, head=True)
    s.save('idf-wake.svg', OUT)

    s = Pic(620, 280, 'Stream and circulation make lift')
    s.path('M 170 150 C 175 105 260 95 330 112 C 390 126 430 146 470 166 C 390 160 230 178 170 150 Z', INK, 2.4, '#e2e8f0')
    for x in (200, 340):
        arrow(s, x, 78, x + 70, 78, BLUE, 3), arrow(s, x + 75, 78, x + 115, 78, ORANGE, 3), arrow(s, x, 214, x + 70, 214, BLUE, 3), arrow(s, x + 70, 230, x + 30, 230, ORANGE, 3)
    s.t(150, 74, 'fast,', INK, 15, 'end'), s.t(150, 92, 'low pressure', INK, 15, 'end'), s.t(150, 214, 'slow,', INK, 15, 'end'), s.t(150, 232, 'high pressure', INK, 15, 'end')
    arrow(s, 300, 140, 300, 24, RED, 4.5), s.t(314, 40, 'lift', RED, 17, 'start'), s.t(490, 74, 'stream', BLUE, 15, 'start'), s.t(490, 92, 'circulation', ORANGE, 15, 'start')
    s.save('idf-lift.svg', OUT)

    s = Pic(560, 170, 'Lift against weight')
    for y, n, v, c in ((40, 'lift', 12000, GREEN), (100, 'weight', 10791, ORANGE)):
        s.t(80, y + 24, n, INK, 16, 'end'), s.rect(95, y, v / 12000 * 330, 36, c, INK, 1.4, .8), s.t(105 + v / 12000 * 330, y + 24, f'{v:,} N', INK, 15, 'start')
    s.save('idf-ex6.svg', OUT)


if __name__ == '__main__':
    check()
    pictures()
    print('all numbers agree; pictures drawn')
