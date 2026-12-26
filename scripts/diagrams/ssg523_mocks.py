"""Check the three SSG 523 mock exams (Computational Methods II), then draw their pictures.

    python3 scripts/diagrams/ssg523_mocks.py

Run from the vault root. Papers: old-unilag-systems-engineering/500l/ssg-523-mock-exam-1.md to -3.md. The solvers of the finite
element lessons work each answer out, and it is then looked for in the solution. Output: finite-element-method/images/ssg523-*.svg.
"""
from finite_element import near, springs
from finite_element_heat import FOAM, line, march
from mock_kit import BLUE, GREEN, GREY, INK, ORANGE, RED, SAND, SKY, WOOD, Paper, Pic, axes, drawn

OUT = 'finite-element-method/images'
kN = lambda v: f'{v:,.0f}' if abs(v) >= 9999.5 else f'{v:.0f}'  # noqa: E731
rod = lambda E, A, L: E * A / L  # noqa: E731
reynolds = lambda rho, v, l, mu: rho * v * l / mu  # noqa: E731


def check():
    m1, m2, m3 = P = [Paper(f'old-unilag-systems-engineering/500l/ssg-523-mock-exam-{n}.md') for n in (1, 2, 3)]
    # mock 1
    m1.has('1b', f'{140 / 2:g} mm', f'{140 / 2 - 50:g} mm')
    ks = [rod(7e4, 300, 300), rod(7e4, 150, 300)]
    u, r = springs(ks, {2: 10500}, {0})
    m1.has('2a', *(str(round(v)) + 'N/mm' for v in ks), f'{sum(ks):.0f}')
    m1.has('2b', f'{u[1]:g} mm', f'{u[2]:g} mm'), near(r[0], -10500)
    s1, s2 = 7e4 * u[1] / 300, 7e4 * (u[2] - u[1]) / 300
    near(s1, 10500 / 300), near(s2, 10500 / 150), m1.has('2c', f'{s1:g} MPa', f'{s2:g} MPa')
    T, Q = line([15, 5], {0: 120, 2: 40})
    near(Q[0], Q[1]), m1.has('3a', f'{T[1]:g} °C', f'{Q[0]:g} W')
    a, b = reynolds(900, 1, .04, .045), reynolds(1000, 1, .04, .001)
    assert a < 2300 < b
    m1.has('4a', f'{a:.0f}', f'{b:.0f}'), m1.has('4b', f'{32 / 16:g} mL/s')
    m1.has('6a', f'{(100 - 80) / 80 * 100:g}\\%', f'{(105 - 104) / 104 * 100:.2f}\\%')
    # mock 2
    m2.has('1c', f'{270 / 90:g}', f'{270 / 180:g}')
    ks = [rod(2e5, 150, 500), rod(2e5, 100, 500)]
    u, r = springs(ks, {1: 20000}, {0, 2})
    m2.has('2a', *(f'{v:.0f} N/mm' for v in ks), f'{u[1]:g} mm', f'{r[0]:.0f} N', f'{r[2]:.0f} N')
    T, Q = line([4, .8], {2: 26}, {0: 16})
    m2.has('3a', f'{4 + .8:g}'), m2.has('3b', f'{.8 * 26:g}', f'{T[1]:g} °C', f'{T[0]:g} °C')
    near(T[0] - line([8, .8], {2: 26}, {0: 16})[0][0], 2), near(T[0] - line([4, 1.6], {2: 26}, {0: 16})[0][0], 10)
    v = 2 * (2e-5) ** 2 * 1000 * 9.81 / (9 * 1.8e-5)
    m2.has('4b', f'{v:.4f} m/s', f'{1.5 / v:.0f} s')
    assert reynolds(1.2, v, 4e-5, 1.8e-5) < .2   # slow enough for Stokes' formula
    m2.has('5a', f'{1.2 + 998.8 * .25:g}')
    near(.004 / 5000, 8e-7), m2.has('6a', f'{.02 / (.004 / 5000):.0f}', f'{.02 / (.001 / 5000):.0f}')
    # mock 3
    u, r = springs([1e5, 4e4], {1: 6000, 2: 4000}, {0})
    m3.has('2a', f'{u[1]:g} mm', f'{u[2]:g} mm'), m3.has('2b', f'{r[0]:.0f} N')
    M = march(50, 600, 3000, 4, 30, 30, 2)
    m3.has('3a', f'{M[1]:g} °C', f'{M[2]:.1f} °C'), m3.has('3b', f'{march(50, 600, 3000, 4, 30, 30, 9000)[-1]:.0f} °C'), m3.has('3c', f'{2 * 3000 / 4:.0f} s')
    assert abs(march(50, 600, 3000, 4, 30, 2000, 60)[-1]) > 1e6 and abs(march(50, 600, 3000, 4, 30, 1490, 9000)[-1] - 180) < 1
    m3.has('4a', f'{25 * 20} m/s', f'{25 * 20 / 340:.2f}')
    d = 270 * 1000 ** 3 / (3 * 2e5 * 45000)
    m3.has('6b', f'{d:g} mm')
    assert 8.5 < d / 1.1 < 9.5
    return P


# ------------------------------------------------------------------ pictures
def rods(name, title, parts, moves, loads, walls, reacts=()):
    """Bars in a row. parts [(length in px, height, label)]; moves and loads are texts at the nodes."""
    s = Pic(680, 230, title)
    x, y, xs = 100, 100, [100]
    for w, h, t in parts:
        s.rect(x, y - h / 2, w, h, SKY if len(xs) == 1 else SAND, INK, 2), s.t(x + w / 2, y + 5, t)
        x += w
        xs.append(x)
    for i in walls:
        s.wall(xs[i], 45, 155, left=i == 0)
    for i, t in moves.items():
        s.circle(xs[i], y, 7, INK), s.t(xs[i], 190, t, ORANGE, 16)
    for i, t in loads.items():
        end = i == len(parts)
        s.arr(xs[i] + (8 if end else 0), y if end else 48, 0, 62, None, RED, w=4), s.t(xs[i] + (14 if end else 4), y - 16 if end else 34, t, RED, 15, 'start')
    for i, t in reacts:
        s.t(xs[i], 215 if i == 0 else 190, t, GREEN, 15)
    s.save(name, OUT)


def two_bars(name, title, rows, unit):
    s, top = Pic(700, 190, title), max(v for _, v, _ in rows)
    for i, (t, v, c) in enumerate(rows):
        y, w = 40 + 70 * i, 330 * v / top
        s.t(210, y + 25, t, size=15, anchor='end'), s.rect(224, y, w, 38, c, c, 1, .8), s.t(234 + w, y + 25, f'{v:,}' + unit, c, 16, 'start')
    s.save(name, OUT)


def pictures():
    s = Pic(620, 262, 'The hole that did not follow')
    for y, w, c, t in ((30, 100, 50, '100 mm wide: in the middle'), (140, 140, 50, '140 mm wide: 20 mm off')):
        s.rect(60, y, w * 2, 76, SAND, INK, 2), s.line(60 + w, y - 8, 60 + w, y + 84, GREY, 1.6, '5 4'), s.circle(60 + c * 2, y + 38, 13, '#ffffff', INK)
        s.t(370, y + 43, t, GREEN if w == 100 else RED, 16, 'start')
    s.dim(60, 226, 160, 226, '50 mm', 16), s.line(160, 178, 200, 178, RED, 3)
    s.save('ssg523-m1-plate.svg', OUT)

    rods('ssg523-m1-rod.svg', 'The stepped rod', [(210, 70, '300 mm², 70,000 N/mm'), (210, 38, '150 mm², 35,000 N/mm')], {1: '0.15 mm', 2: '0.45 mm'}, {2: '10,500 N'}, {0})

    s = Pic(620, 330, 'Temperature across the oven wall')
    s.rect(130, 40, 170, 210, '#fecaca', INK, 1.6), s.rect(300, 40, 170, 210, FOAM, INK, 1.6)
    Y = lambda t: 235 - (t - 40) / 80 * 170  # noqa: E731
    s.path(f'M 130 {Y(120)} L 300 {Y(100)} L 470 {Y(40)}', RED, 3.4)
    for x, t, dx, a in ((130, 120, -12, 'end'), (300, 100, 12, 'start'), (470, 40, 12, 'start')):
        s.circle(x, Y(t), 6, INK), s.t(x + dx, Y(t) + (-8 if x == 300 else 5), f'{t} °C', RED, 16, a)
    s.t(215, 274, 'brick, 15 W/K'), s.t(385, 274, 'clay, 5 W/K'), s.arr(245, 304, 0, 110, None, ORANGE), s.t(366, 309, '300 W', ORANGE, 16, 'start')
    s.save('ssg523-m1-oven.svg', OUT)

    two_bars('ssg523-m1-tube.svg', 'Half the radius, a sixteenth of the flow', [('full radius', 32, BLUE), ('half the radius', 2, RED)], ' mL/s')

    s = Pic(620, 340, 'One stress settles and the other does not')
    P = axes(s, 70, 275, 470, 225, (1, 4), (0, 450), (1, 2, 3, 4), range(0, 451, 100), 'mesh number, coarse to fine', 'largest stress, MPa')
    for v, c, t in (((80, 100, 104, 105), GREEN, 'round hole'), ((150, 210, 300, 430), RED, 'sharp corner')):
        s.path('M ' + ' L '.join('%.1f %.1f' % P(i + 1, q) for i, q in enumerate(v)), c, 3)
        for i, q in enumerate(v):
            s.circle(*P(i + 1, q), 5, c)
        s.t(*P(3.2 if c == GREEN else 2.35, 125 if c == GREEN else 275), t, c, 16, 'start' if c == GREEN else 'end')
    s.save('ssg523-m1-mesh.svg', OUT)

    rods('ssg523-m2-walls.svg', 'A rod between two walls', [(210, 60, '60,000 N/mm'), (210, 42, '40,000 N/mm')], {1: '0.2 mm'}, {1: '20,000 N'}, {0, 2}, [(0, '−12,000 N'), (2, '−8000 N')])

    s = Pic(680, 180, 'The path of the heat')
    s.line(100, 80, 560, 80, GREEN, 5)
    for x, t, c, l in ((100, '50 °C', RED, 'chip'), (300, '46 °C', ORANGE, 'fins'), (560, '26 °C', BLUE, 'air')):
        s.circle(x, 80, 9, INK), s.t(x, 116, t, c, 18), s.t(x, 138, l, GREY)
    s.t(200, 66, '4 W/K', GREEN, 16), s.t(430, 66, '0.8 W/K', GREEN, 16), s.arr(24, 80, 0, 62, None, RED, w=4), s.t(50, 60, '16 W', RED, 16)
    s.save('ssg523-m2-chip.svg', OUT)

    s = Pic(620, 470, 'The half-plane of the ink-jet model')
    s.rect(200, 50, 130, 90, BLUE, 'none', 1, .3), s.rect(200, 140, 36, 50, BLUE, 'none', 1, .3)
    s.path('M 200 50 L 330 50 L 330 140 L 236 140 L 236 190 L 400 190 L 400 440 L 200 440', INK, 2.4)
    s.path('M 200 190 L 236 190 Q 240 220 222 240 Q 236 262 214 285 Q 206 296 200 300 Z', BLUE, 1.5, '#93c5fd')
    for y in (335, 385):
        s.path(f'M 200 {y - 22} A 22 22 0 0 1 200 {y + 22} Z', BLUE, 1.5, '#93c5fd')
    s.line(200, 24, 200, 456, RED, 2.4, '10 5 3 5'), s.t(188, 250, 'axis', RED, 16, 'end')
    for x in (225, 265, 305):
        s.arr(x, 20, 270, 26, None, ORANGE)
    s.t(345, 34, 'inlet pressure, up and down with time', ORANGE, 14, 'start'), s.t(345, 100, 'chamber, full of ink', size=15, anchor='start'), s.t(250, 172, 'nozzle', size=15, anchor='start'), s.t(320, 320, 'jet region,'), s.t(320, 338, 'full of air'), s.t(414, 320, 'fixed pressure', GREEN, 15, 'start'), s.t(414, 340, 'on the outside', GREEN, 15, 'start')
    s.save('ssg523-m2-jet.svg', OUT)

    two_bars('ssg523-m2-steps.svg', 'The cost of one small element', [('smallest: 4 mm', 25000, GREEN), ('one of 1 mm', 100000, RED)], ' steps')

    s = Pic(720, 230, 'From geometry to a checked result')
    for i, (t, u) in enumerate((('geometry', ''), ('material', ''), ('mesh', ''), ('supports', 'and loads'), ('solve', ''), ('check', ''))):
        x = 15 + 117 * i
        s.rect(x, 50, 96, 54, WOOD if t == 'mesh' else '#dcfce7' if t == 'check' else SKY, INK, 1.8), s.t(x + 48, 76 if u else 82, t), u and s.t(x + 48, 94, u)
        i < 5 and s.arr(x + 97, 77, 0, 18, None, INK)
    s.path('M 638 106 L 638 160 L 297 160 L 297 120', RED, 2.6), s.arr(297, 126, 90, 19, None, RED), s.t(468, 150, 'the stress still changes: finer mesh', RED, 15)
    s.arr(664, 106, 270, 74, None, GREEN), s.t(655, 206, 'it has settled: use it', GREEN, 15, 'end')
    s.save('ssg523-m3-flow.svg', OUT)

    rods('ssg523-m3-loads.svg', 'A rod with two loads', [(210, 60, '100,000 N/mm'), (210, 38, '40,000 N/mm')], {1: '0.1 mm', 2: '0.2 mm'}, {1: '6000 N', 2: '4000 N'}, {0}, [(0, '−10,000 N')])

    s = Pic(640, 350, 'The hot plate warms up')
    P = axes(s, 70, 285, 530, 230, (0, 3600), (0, 200), range(0, 3601, 600), range(0, 201, 50), 'time, seconds', 'temperature, °C')
    M = march(50, 600, 3000, 4, 30, 30, 120)
    s.path('M ' + ' L '.join('%.1f %.1f' % P(30 * i, t) for i, t in enumerate(M)), RED, 3.2), s.line(*P(0, 180), *P(3600, 180), GREY, 1.6, '6 4'), s.t(P(600, 0)[0], P(0, 180)[1] - 8, 'steady: 180 °C', GREY, 15)
    for i in (1, 2):
        s.circle(*P(30 * i, M[i]), 5, BLUE)
    x, y = P(60, M[2])
    s.t(x + 18, y + 20, '55.2 °C at 30 s, 60.2 °C at 60 s', BLUE, 15, 'start')
    s.save('ssg523-m3-plate.svg', OUT)

    s = Pic(640, 270, 'The same cantilever by hand and by a poor mesh')
    s.wall(80, 30, 170)
    bend = lambda d: 'M ' + ' L '.join(f'{80 + 4.4 * i} {80 + d * (3 * (i / 100) ** 2 - (i / 100) ** 3) / 2:.1f}' for i in range(101))  # noqa: E731
    s.line(80, 80, 520, 80, GREY, 1.5, '6 5'), s.path(bend(110), GREEN, 7), s.path(bend(12.1), RED, 5)
    s.t(530, 97, 'program: 1.1 mm', RED, 14, 'start'), s.t(410, 215, 'by hand: 10 mm', GREEN, 16, 'end'), s.arr(520, 200, 270, 50, None, INK), s.t(534, 236, '270 N', size=16, anchor='start')
    s.save('ssg523-m3-beam.svg', OUT)


if __name__ == '__main__':
    papers = check()
    pictures()
    drawn(papers)
