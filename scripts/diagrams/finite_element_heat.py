"""Check every number in the heat transfer lesson, then draw its pictures.

    python3 scripts/diagrams/finite_element_heat.py

Run from the vault root. The assembler of finite_element.py solves each wall, and small triangles solve the flat plate.
Output: finite-element-method/images/heat-*.svg.
"""
import os
import re

from finite_element import DIR, OUT, coil, near, solve
from mechanics_kit import BLUE, GREEN, GREY, INK, ORANGE, RED, SAND, SKY, WOOD, Pic
from mock_kit import axes

L8 = open(f'{DIR}/08-fea-of-heat-transfer.md').read()
FOAM = '#fef3c7'


def line(ks, known, heat=None):
    """Conductances in a row. known {node: temperature}, heat {node: watts}. Gives (temperatures, heat in each element)."""
    n, heat = len(ks) + 1, heat or {}
    K = [[0.] * n for _ in range(n)]
    for i, k in enumerate(ks):
        K[i][i] += k
        K[i + 1][i + 1] += k
        K[i][i + 1] -= k
        K[i + 1][i] -= k
    free = [i for i in range(n) if i not in known]
    x = solve([[K[i][j] for j in free] for i in free], [heat.get(i, 0) - sum(K[i][j] * t for j, t in known.items()) for i in free])
    T = [known[i] if i in known else x[free.index(i)] for i in range(n)]
    return T, [k * (T[i] - T[i + 1]) for i, k in enumerate(ks)]


layer = lambda lam, a, l: lam * a / l  # noqa: E731


def march(T, Q, C, k, air, dt, n):
    out = [T]
    for _ in range(n):
        T += dt / C * (Q - k * (T - air))
        out.append(T)
    return out


def plate(nx, ny, hot, cold):
    """Linear triangles on a grid of squares, left edge hot, the other three cold. Gives {(i, j): T} and the triangles."""
    tri = [t for i in range(nx) for j in range(ny) for t in (((i, j), (i + 1, j), (i + 1, j + 1)), ((i, j), (i + 1, j + 1), (i, j + 1)))]
    K = {}
    for t in tri:
        (x1, y1), (x2, y2), (x3, y3) = t
        b, c = (y2 - y3, y3 - y1, y1 - y2), (x3 - x2, x1 - x3, x2 - x1)
        A = abs((x2 - x1) * (y3 - y1) - (x3 - x1) * (y2 - y1)) / 2
        for p in range(3):
            for q in range(3):
                K[t[p], t[q]] = K.get((t[p], t[q]), 0) + (b[p] * b[q] + c[p] * c[q]) / (4 * A)
    edge = {(i, j): (hot if i == 0 and 0 < j < ny else cold) for i in range(nx + 1) for j in range(ny + 1) if i in (0, nx) or j in (0, ny)}
    free = [(i, j) for i in range(1, nx) for j in range(1, ny)]
    x = solve([[K.get((a, b), 0) for b in free] for a in free], [-sum(K.get((a, e), 0) * v for e, v in edge.items()) for a in free])
    return {**edge, **dict(zip(free, x))}, tri, len(free)


def check():
    near(layer(1, 10, .2), 50), near(layer(.04, 10, .05), 8)
    T, Q = line([50, 8], {0: 34, 2: 5})
    near(T[1], 30), near(Q[0], 200), near(Q[1], 200)
    near(layer(.5, 2, .1), 10), near(layer(.05, 2, .05), 2)
    T, Q = line([10, 2], {0: 200, 2: 32})
    near(T[1], 172), near(Q[0], 280), near(Q[1], 280)
    near(layer(.04, 2, .04), 2)
    T, Q = line([2, 20], {0: 80, 2: 25})
    near(T[1], 30), near(Q[0], 100), near(Q[1], 100)
    T, Q = line([3, .5], {2: 30}, {0: 12})
    near(T[0], 58), near(T[1], 54), near(Q[1], 12)
    I = (30, 1000, 800, 5, 30)
    M = march(*I, 8, 2)
    near(M[1], 40), near(M[2], 49.5), near(march(*I, 8, 5000)[-1], 230)
    M = march(*I, 400, 2)
    near(M[1], 530), near(M[2], -220)
    assert abs(march(*I, 319, 9000)[-1] - 230) < 1e-3 and abs(march(*I, 321, 9000)[-1]) > 1e6   # 2C/k = 320
    near(layer(.8, 2, .005), 320), near(line([12, 4], {0: 60, 2: 20})[0][1], 50), near(8 * 3 * 15, 360), near(28 + 6 / .4, 43)
    near(march(60, 500, 2000, 5, 30, 10, 1)[1], 61.75)
    for v in ('320', '50', '360', '43', '61.75'):
        assert f'answer="{v}"' in L8, v
    # the practice task: a sensible answer exists (12 m², 0.15 m of block)
    a, b = line([20 * 12, layer(1, 12, .15), 8 * 12], {0: 35, 3: 26}), line([20 * 12, layer(1, 12, .15), layer(.04, 12, .02), 8 * 12], {0: 35, 4: 26})
    assert b[1][0] < a[1][0] and all(26 < t < 35 for t in a[0][1:-1] + b[0][1:-1])
    P, _, n = plate(11, 9, 100, 20)
    assert n == 80 and '80 free nodes' in L8 and all(20 < P[i, j] < 100 for i in range(1, 11) for j in range(1, 9))
    print('all numbers agree')


# ------------------------------------------------------------------ pictures
def profile(name, title, layers, temps, labels, q, lo, hi, air=False, w=640):
    """Layers side by side, with the temperature drawn across them. layers [(width, colour, name)]; the last may be air."""
    s = Pic(w, 330, title)
    x, y0, h = 110, 250, 200
    Y = lambda t: y0 - 18 - (t - lo) / (hi - lo) * (h - 40)  # noqa: E731
    xs = [x]
    for i, (wd, col, lab) in enumerate(layers):
        last = air and i == len(layers) - 1
        s.rect(x, y0 - h, wd, h, col, 'none' if last else INK, 1.6)
        s.t(x + wd / 2, y0 + 24, lab, GREY if last else INK)
        x += wd
        xs.append(x)
    if air:
        for k in range(3):
            yy = y0 - 60 - 55 * k
            s.path(f'M {xs[-2] + 25} {yy} q 15 -12 30 0 t 30 0 t 30 0', BLUE, 2)
    s.path('M ' + ' L '.join(f'{a} {Y(t) if t is not None else 0:.1f}' for a, t in zip(xs, temps)), RED, 3.4)
    for i, (a, t, l) in enumerate(zip(xs, temps, labels)):
        s.circle(a, Y(t), 6, INK)
        side = 'end' if i == 0 else 'start'
        s.t(a + (-12 if i == 0 else 12), Y(t) + (5 if i in (0, len(xs) - 1) else -8), l, RED, 16, side)
    s.arr(w / 2 - 70, 305, 0, 110, None, ORANGE), s.t(w / 2 + 52, 310, q, ORANGE, 16, 'start')
    s.save(name, OUT)


def pictures():
    s = Pic(640, 300, 'The parts of a heat problem')
    s.rect(180, 50, 170, 180, SAND, INK, 1.8), s.rect(350, 50, 70, 180, FOAM, INK, 1.8)
    for x, n in ((180, 1), (350, 2), (420, 3)):
        s.circle(x, 140, 7, INK), s.t(x + 14, 128, n, size=16)
    s.t(265, 80, 'element 1', BLUE), s.t(385, 80, 'el. 2', BLUE), s.t(85, 90, 'hot side', RED, 16), s.t(530, 90, 'cold side', BLUE, 16)
    s.arr(80, 170, 0, 90, None, ORANGE), s.t(66, 175, 'Q', ORANGE), s.arr(450, 170, 0, 90, 'Q', ORANGE), s.t(300, 262, 'nodes 1, 2 and 3 each have a temperature T', GREY)
    s.save('heat-terms.svg', OUT)

    s = Pic(600, 290, 'Heat through one slab')
    s.poly([(230, 80), (290, 40), (400, 40), (340, 80)], '#f1f5f9'), s.poly([(340, 80), (400, 40), (400, 180), (340, 220)], '#cbd5e1'), s.rect(230, 80, 110, 140, SAND, INK, 2)
    s.t(285, 156, 'λ', size=22), s.t(372, 136, 'A', size=18), s.t(205, 110, 'T₁', RED, 19), s.t(425, 78, 'T₂', BLUE, 19)
    s.arr(110, 160, 0, 105, None, ORANGE, w=4), s.t(100, 166, 'Q', ORANGE, 19, 'end'), s.arr(412, 160, 0, 95, 'Q', ORANGE, w=4, size=19), s.dim(230, 245, 340, 245, 'L', 20)
    s.save('heat-slab.svg', OUT)

    s = Pic(680, 300, 'A spring and a slab have the same matrix')
    coil(s, 60, 70, 270, 70, BLUE), s.circle(60, 70, 7, INK), s.circle(270, 70, 7, INK), s.t(60, 46, '1'), s.t(270, 46, '2')
    s.rect(420, 35, 190, 70, SAND, INK, 2), s.circle(420, 70, 7, INK), s.circle(610, 70, 7, INK), s.t(402, 60, '1'), s.t(628, 60, '2')
    s.t(165, 24, 'spring', BLUE, 16), s.t(515, 24, 'slab', ORANGE, 16)
    s.rect(290, 34, 100, 74, SKY, INK, 1.8), s.t(318, 64, 'k', size=17), s.t(362, 64, '−k', size=17), s.t(318, 94, '−k', size=17), s.t(362, 94, 'k', size=17)
    for i, (a, b, c) in enumerate((('movement u', 'is like', 'temperature T'), ('force F', 'is like', 'heat flow Q'), ('stiffness EA / L', 'is like', 'conductance λA / L'), ('fixed to the wall', 'is like', 'known temperature'))):
        y = 150 + 38 * i
        s.t(165, y, a, BLUE, 16), s.t(340, y, b, GREY, 14), s.t(515, y, c, ORANGE, 16)
    s.save('heat-same.svg', OUT)

    s = Pic(620, 270, 'Convection is one more element')
    s.rect(60, 40, 150, 180, SAND, INK, 2), s.t(120, 66, 'wall')
    for y in (70, 190):
        s.path(f'M 250 {y} q 20 -16 40 0 t 40 0 t 40 0 t 40 0 t 40 0', BLUE, 2.4)
        s.arr(446, y - 4, 0, 26, None, BLUE, w=2.4)
    s.line(210, 130, 480, 130, GREEN, 5), s.circle(210, 130, 8, INK), s.circle(480, 130, 8, INK)
    s.t(345, 118, 'k = h A', GREEN, 18), s.t(196, 116, 'T surface', RED, 15, 'end'), s.t(494, 136, 'T air', BLUE, 16, 'start'), s.t(345, 250, 'moving air', BLUE)
    s.save('heat-air.svg', OUT)

    s = Pic(660, 250, 'What happens to the row of the middle node')
    for x, a, b, c, col in ((90, '−k₁', 'T₁', 'known', RED), (240, 'k₁ + k₂', 'T₂', 'we want this', GREEN), (390, '−k₂', 'T₃', 'known', RED)):
        s.rect(x - 65, 30, 130, 54, SKY if col == GREEN else '#fee2e2', INK, 1.8), s.t(x, 64, a, size=18), s.t(x, 112, b, col, 18), s.t(x, 134, c, col, 14)
    s.t(482, 64, '=', size=20), s.rect(510, 30, 120, 54, WOOD, INK, 1.8), s.t(570, 64, 'Q₂', size=18)
    s.path('M 90 145 Q 90 215 330 215 Q 570 215 570 100', ORANGE, 2.6), s.path('M 390 145 Q 400 190 480 190 Q 550 185 552 100', ORANGE, 2.6)
    s.arr(570, 112, 90, 22, None, ORANGE), s.arr(552, 112, 90, 22, None, ORANGE), s.t(300, 238, 'put the number in, and move it to the right', ORANGE)
    s.save('heat-known.svg', OUT)

    profile('heat-ex1.svg', 'Temperature across the cold room wall', [(270, SAND, 'block, 50 W/K'), (90, FOAM, 'foam, 8 W/K')], [34, 30, 5], ['34 °C', '30 °C', '5 °C'], '200 W', 5, 34)
    profile('heat-turn.svg', 'The oven wall', [(220, '#fecaca', 'brick, 0.1 m'), (120, FOAM, 'wool, 0.05 m')], [200, 172, 32], ['200 °C', '?', '32 °C'], 'Q = ?', 32, 200)
    profile('heat-ex2.svg', 'Temperature from the tank to the air', [(150, FOAM, 'foam, 2 W/K'), (190, '#eff6ff', 'air, 20 W/K')], [80, 30, 25], ['water 80 °C', '30 °C', '25 °C'], '100 W', 25, 80, True)

    s = Pic(660, 330, 'The chip, its block and the air')
    s.rect(250, 50, 120, 24, INK, INK), s.t(310, 40, 'chip, 12 W', RED, 16), s.rect(190, 74, 240, 60, '#cbd5e1', INK, 2)
    for k in range(8):
        s.rect(192 + 32.2 * k, 134, 10, 70, '#cbd5e1', INK, 1.6)
    s.t(310, 110, 'aluminium block, 3 W/K')
    for y in (225, 245):
        s.path(f'M 190 {y} q 20 -14 40 0 t 40 0 t 40 0 t 40 0 t 40 0 t 40 0', BLUE, 2)
    for y, t, c, l in ((62, '58 °C', RED, 'node 1'), (170, '54 °C', ORANGE, 'node 2, the fins'), (236, '30 °C', BLUE, 'node 3, the air')):
        s.circle(470, y, 7, INK), s.t(486, y + 5, t, c, 17, 'start'), s.t(548, y + 5, l, GREY, 13, 'start')
    s.line(470, 62, 470, 170, GREEN, 4), s.line(470, 170, 470, 236, GREEN, 4), s.arr(120, 60, 270, 190, None, ORANGE, w=4), s.t(106, 160, '12 W', ORANGE, 17, 'end')
    s.t(310, 290, '0.5 W/K from the fins to the air', BLUE)
    s.save('heat-ex3.svg', OUT)

    s = Pic(600, 320, 'The temperature inside an element is a straight line')
    x0, x1, ya, yb = 130, 470, 70, 210
    s.rect(x0, 250, x1 - x0, 26, SAND, INK, 1.8), s.line(x0, ya, x1, yb, RED, 3.4)
    for x, y, t in ((x0, ya, 'T₁'), (x1, yb, 'T₂')):
        s.line(x, y, x, 250, GREY, 1.3, '4 4'), s.circle(x, 263, 6, INK), s.circle(x, y, 6, RED), s.t(x + (-14 if x == x0 else 14), y + 5, t, RED, 18, 'end' if x == x0 else 'start')
    q = x0 + (x1 - x0) / 4
    s.line(q, ya + 35, q, 250, GREY, 1.3, '4 4'), s.circle(q, ya + 35, 6, ORANGE), s.t(q + 14, ya + 30, 'a quarter of the change', ORANGE, 15, 'start'), s.t((x0 + q) / 2, 300, 'x = L/4', ORANGE)
    s.save('heat-inside.svg', OUT)

    nx, ny = 11, 9
    T, tri, _ = plate(nx, ny, 100, 20)
    s, c = Pic(640, 430, 'A plate of triangles coloured by temperature'), 38
    stops = [(20, (37, 99, 235)), (40, (56, 189, 248)), (60, (250, 204, 21)), (80, (249, 115, 22)), (100, (220, 38, 38))]

    def colour(t):
        for (a, p), (b, q) in zip(stops, stops[1:]):
            if t <= b + 1e-9:
                f = (t - a) / (b - a)
                return '#%02x%02x%02x' % tuple(round(u + f * (v - u)) for u, v in zip(p, q))
    for t in tri:
        s.poly([(100 + i * c, 390 - j * c) for i, j in t], colour(sum(T[n] for n in t) / 3), '#ffffff', .7)
    s.t(88, 215, '100 °C', RED, 15, 'end'), s.t(309, 34, '20 °C', BLUE, 15), s.t(309, 414, '20 °C', BLUE, 15), s.t(526, 215, '20 °C', BLUE, 15, 'start')
    for k in range(40):
        s.rect(590, 330 - 6 * k, 18, 6.4, colour(20 + 2 * (k + .5)))
    s.t(599, 356, '20'), s.t(599, 84, '100')
    s.save('heat-plate.svg', OUT)

    s = Pic(600, 310, 'Heat in, heat out, and what stays')
    s.rect(220, 140, 170, 120, '#fdba74'), s.path('M 220 50 L 220 260 L 390 260 L 390 50', INK, 3), s.line(220, 140, 390, 140, RED, 3)
    s.arr(260, 20, 270, 105, None, RED, w=5), s.t(246, 36, 'heat in, Q', RED, 16, 'end'), s.arr(392, 235, 0, 90, None, BLUE, w=4), s.t(400, 222, 'heat out, k(T − T air)', BLUE, 15, 'start')
    s.arr(190, 258, 90, 110, None, INK, w=2.4), s.t(178, 205, 'T', size=20, anchor='end'), s.t(305, 205, 'what stays'), s.t(305, 290, 'heat capacity C: how wide the tank is', GREY)
    s.save('heat-balance.svg', OUT)

    s = Pic(640, 360, 'The iron warms up')
    P = axes(s, 70, 295, 530, 240, (0, 800), (0, 250), range(0, 801, 100), range(0, 251, 50), 'time, seconds', 'temperature, °C')
    M = march(30, 1000, 800, 5, 30, 8, 100)
    s.path('M ' + ' L '.join('%.1f %.1f' % P(8 * i, t) for i, t in enumerate(M)), RED, 3.2), s.line(*P(0, 230), *P(800, 230), GREY, 1.6, '6 4')
    for i in (1, 2):
        s.circle(*P(8 * i, M[i]), 5, BLUE)
    x, y = P(16, 49.5)
    s.t(x + 16, y + 14, '40 °C at 8 s, then 49.5 °C at 16 s', BLUE, 15, 'start'), s.t(P(600, 0)[0], P(0, 230)[1] - 8, 'steady: 230 °C', GREY, 15)
    s.save('heat-iron.svg', OUT)


if __name__ == '__main__':
    check()
    pictures()
    used = set(re.findall(r'images/(heat-[\w-]+\.svg)', L8))
    made = {f for f in os.listdir(OUT) if f.startswith('heat-')}
    assert used == made, used ^ made
