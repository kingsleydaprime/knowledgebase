"""Check the three SSG 532 mock exams (Design Simulation, Analysis and Optimization), then draw their pictures.

    python3 scripts/diagrams/ccmas532_mocks.py

Run from the vault root. Papers: unilag-ccmas-systems-engineering/500l/ssg-532-mock-exam-1.md to -3.md. Each answer is worked out
again here and then looked for in the solution. Output: computer-graphics/images/ssg532-*.svg.
"""
import math

from calculus_117 import arrow
from finite_element import coil, node, springs
from graphics_api import FLOAT, heat, pixel, rgb
from mock_kit import BLUE, GREEN, GREY, INK, ORANGE, RED, SAND, SKY, Paper, Pic, axes, curve, drawn

OUT = 'computer-graphics/images'
STANDS = {'P': (200, 18), 'Q': (240, 12), 'R': (260, 14), 'S': (300, 8), 'T': (340, 8)}
LAMPS = {'V': (5, 5), 'W': (7, 9), 'X': (8, 8), 'Y': (10, 11), 'Z': (13, 11)}


def beats(a, b, up):
    a, b = ((x[0], -x[1] if up else x[1]) for x in (a, b))
    return a[0] <= b[0] and a[1] <= b[1] and a != b


def front(d, up=False):
    return [k for k in d if not any(beats(v, d[k], up) for v in d.values())]


def totals(d, keep, w):
    """Weighted totals, with each goal scaled from 0 (best) to 1 (worst). Low is good for both goals."""
    cols = [[d[k][i] for k in keep] for i in (0, 1)]
    return {k: sum(w[i] * (d[k][i] - min(cols[i])) / (max(cols[i]) - min(cols[i])) for i in (0, 1)) for k in keep}


def near(a, b):
    assert all(abs(x - y) < 1e-6 for x, y in zip(a, b)), (a, b)


def bar(text, u):
    """Solve the one bar in a NASTRAN deck: stress and end movement."""
    c = [ln.split(',') for ln in text.splitlines() if ',' in ln]
    g = {r[1]: tuple(map(float, r[3:6])) for r in c if r[0] == 'GRID'}
    f = next(r for r in c if r[0] == 'FORCE')
    A, E = float(next(r for r in c if r[0] == 'PROD')[3]), float(next(r for r in c if r[0] == 'MAT1')[2])
    L = math.dist(g['1'], g['2'])
    s = float(f[4]) / A
    free = next(r for r in c if r[0] == 'SPC1' and r[3] == '2')[2]
    assert set('123456') - set(free) == {str(u)}, free
    return s, s * L / E


def check():
    m1, m2, m3 = P = [Paper(f'unilag-ccmas-systems-engineering/500l/ssg-532-mock-exam-{n}.md') for n in (1, 2, 3)]
    deck = lambda t: t.split('```text\n')[1].split('```')[0]  # noqa: E731
    # mock 1
    m1.has('1c', f'{pixel(-.25, 1200):g}', f'{pixel(.6, 800):g}')
    u, r = springs([400, 100], {2: 400}, {0})
    near(u, (0, 1, 5))
    m1.has('2a', '1 mm', '5 mm'), m1.has('2b', f'{100 * (u[2] - u[1]):g} N')
    m1.has('3b', f'{4500 / 25:g} mm', f'{2400 / 25:g} mm')
    e, n = 12, 4
    while e >= 2:
        e, n = e / 2, n * 2
    m1.has('4b', f'{n} elements', f'{e}%')
    dt = .002 / 5000
    assert abs(dt - 4e-7) < 1e-15 and round(.02 / dt) == 50000
    m1.has('4c', '0.0000004 s', '50,000')
    s, d = bar(deck(m1.t), 1)
    assert (s, round(d, 9)) == (40, .16)
    m1.has('5b', '40 MPa', '0.16 mm')
    assert front(STANDS) == ['P', 'Q', 'S'] and beats(STANDS['Q'], STANDS['R'], 0) and beats(STANDS['S'], STANDS['T'], 0)
    t = totals(STANDS, 'PQS', (.7, .3))
    near(t.values(), (.3, .4, .7))
    m1.has('6b', '**0.3**', '**0.4**', '**0.7**', 'stand P')
    # mock 2
    m2.has('1a', f'{6 * FLOAT} bytes', f'{3 * FLOAT} bytes', f'{4 * 6 * FLOAT} bytes'), m2.has('1c', f'{180 / 60:g}°', f'{180 / 60 * 45:g}°')
    u, r = springs([250, 150], {1: 800}, {0, 2})
    near(u, (0, 2, 0)), near([r[0], r[2]] if isinstance(r, dict) else [r[0], r[-1]], (-500, -300))
    m2.has('2a', '2 mm', '-500 N', '-300 N')
    K = [[0] * 4 for _ in range(4)]
    for i, k in enumerate((100, 200, 300)):
        for a, b, v in ((i, i, k), (i + 1, i + 1, k), (i, i + 1, -k), (i + 1, i, -k)):
            K[a][b] += v
    assert ' \\\\ '.join(' & '.join(map(str, q)) for q in K) in m2['2b']
    m2.has('2c', '500'), m2.has('4b', f'{200000 * .0016:g} MPa'), m2.has('6c', f'{2.5 * 40:g} mm')
    gates = {'A': (350, 14, 48), 'B': (380, 11, 62), 'C': (390, 12, 57), 'D': (450, 9, 50)}
    assert min((v[2], k) for k, v in gates.items() if v[0] <= 400 and v[1] <= 12)[1] == 'C'
    # mock 3
    near(heat(45, 25, 75), (.4, 0, .6)), m3.has('1c', '0.4', r'(0.4,\ 0,\ 0.6)')
    u, r = springs([100, 100, 200], {2: 500}, {0, 3})
    near(u, (0, 1, 2, 0)), near([r[0], r[3]] if isinstance(r, dict) else [r[0], r[-1]], (-100, -400))
    m3.has('2a', '1 mm', '2 mm', '-100 N', '-400 N')
    s, d = bar(deck(m3['3a']), 2)
    assert (s, d) == (200, 1)
    m3.has('3b', '200 MPa', '1 mm')
    u, r = springs([200000 * 200 / 400, 200000 * 100 / 400], {2: 20000}, {0})
    near(u, (0, .2, .6))
    m3.has('4a', '100000 N/mm', '50000', '0.2 mm', '0.6 mm', '100 MPa', '200 MPa')
    m3.has('5a', '9 vertices', '24', f'{9 * 20 + 24 * 2} bytes', f'{24 * 20} bytes')
    assert front(LAMPS, True) == ['V', 'W', 'Y'] and beats(LAMPS['W'], LAMPS['X'], 1) and beats(LAMPS['Y'], LAMPS['Z'], 1)
    t = totals({k: (a, -b) for k, (a, b) in LAMPS.items()}, 'VWY', (.5, .5))
    assert min(t, key=t.get) == 'W' and round(t['W'], 3) == .367 and t['V'] == t['Y'] == .5
    m3.has('6b', '0.4', '0.333', '**0.367**', 'lamp W')
    return P


def rowpic(name, title, ks, xs, fixed, push, load):
    s = Pic(620, 160, title)
    for i, k in enumerate(ks):
        coil(s, xs[i], 80, xs[i + 1], 80, BLUE if i % 2 == 0 else GREEN), s.t((xs[i] + xs[i + 1]) / 2, 122, f'{k} N/mm', BLUE if i % 2 == 0 else GREEN)
    for i in fixed:
        s.wall(xs[i], 40, 120, left=i == 0)
    for i, x in enumerate(xs):
        node(s, x, 80, i + 1, dx=0 if i not in fixed else (14 if i == 0 else -14))
    s.arr(xs[push], 80 if push == len(xs) - 1 else 36, 0, 56, load)
    s.save(name, OUT)


def dots(name, title, d, on, xr, yr, xt, yt, xl, yl, good, off):
    s = Pic(600, 350, title)
    P = axes(s, 80, 285, 480, 235, xr, yr, xt, yt, xl, yl)
    for a, b in zip(on, on[1:]):
        s.line(*P(*d[a]), *P(*d[b]), GREEN, 2.4)
    for k, v in d.items():
        x, y = P(*v)
        s.circle(x, y, 7, GREEN if k in on else RED), s.t(x + off[k][0], y + off[k][1], k, INK, 16)
    x, y = P(*good)
    s.t(x, y, 'good corner', ORANGE, 14)
    s.save(name, OUT)


def flow():
    s = Pic(720, 150, 'Pre-processor, solver, post-processor')
    for i, (a, b, c) in enumerate((('Pre-processor', 'draw the part, make the mesh', SKY), ('Solver', 'NASTRAN', '#fde68a'), ('Post-processor', 'coloured pictures', '#dcfce7'))):
        x = 12 + 254 * i
        s.rect(x, 44, 188, 66, c, INK, 2), s.t(x + 94, 72, a, size=16), s.text(x + 94, 94, b, size=12.5)
        if i:
            arrow(s, x - 64, 77, x - 3, 77, INK, 2.4), s.t(x - 33, 34, ('deck', 'results')[i - 1], ORANGE, 14)
            s.line(x - 33, 40, x - 33, 70, ORANGE, 1.2, '3 3')
    s.save('ssg532-m2-flow.svg', OUT)


def trade():
    s = Pic(560, 330, 'Mass goes up and sag comes down with thickness')
    P = axes(s, 60, 270, 440, 220, (4, 14), (0, 10), (), (), 'thickness', '')
    curve(s, P, lambda t: .62 * t, 4, 14, BLUE), curve(s, P, lambda t: 600 / t ** 3, 4, 14, RED)
    s.t(*P(12.6, 8.6), 'mass', BLUE, 16), s.t(*P(5.6, 7), 'sag', RED, 16)
    s.save('ssg532-m2-trade.svg', OUT)


def screen():
    s = Pic(700, 370, 'The six parts of a CAD screen')
    s.rect(20, 14, 660, 338, '#ffffff', INK, 2)
    for x, y, w, h, c, t in ((20, 14, 660, 50, SAND, 'ribbon'), (20, 64, 150, 258, SKY, 'browser'), (530, 150, 150, 172, '#dcfce7', 'property panel'), (20, 322, 660, 30, '#e5e7eb', 'status bar')):
        s.rect(x, y, w, h, c, INK, 1.6), s.t(x + w / 2, y + h / 2 + 5, t, size=15)
    s.poly([(585, 84), (615, 74), (640, 84), (610, 95)], '#fde68a'), s.poly([(585, 84), (610, 95), (610, 122), (585, 110)], '#fbbf24'), s.poly([(610, 95), (640, 84), (640, 110), (610, 122)], '#f59e0b')
    s.t(613, 142, 'view cube', size=14)
    s.poly([(260, 250), (260, 150), (300, 150), (300, 215), (410, 215), (410, 250)], '#cbd5e1'), s.t(350, 290, 'graphics window', size=15)
    s.save('ssg532-m2-screen.svg', OUT)


def scale():
    s = Pic(600, 130, 'A colour scale from 25 to 75 degrees')
    n = 60
    for i in range(n):
        s.rect(50 + 500 * i / n, 50, 500 / n + .5, 30, rgb(heat(i + .5, 0, n)))
    s.rect(50, 50, 500, 30, 'none', INK, 1.6)
    for v in (25, 35, 45, 55, 65, 75):
        x = 50 + (v - 25) * 10
        s.line(x, 80, x, 86, INK, 1.5), s.text(x, 104, f'{v} °C', size=13)
    arrow(s, 250, 24, 250, 48, INK, 2.4), s.t(262, 30, 't = 0.4', INK, 15, 'start')
    s.save('ssg532-m3-scale.svg', OUT)


def stop():
    s = Pic(340, 300, 'A stop sign as eight triangles')
    c = (170, 150)
    p = [(c[0] + 112 * math.cos(math.radians(22.5 + 45 * i)), c[1] - 112 * math.sin(math.radians(22.5 + 45 * i))) for i in range(8)]
    s.poly(p, '#ef4444', INK, 2.4)
    for i, q in enumerate(p):
        s.line(*c, *q, '#ffffff', 2)
        s.t(c[0] + 130 * math.cos(math.radians(22.5 + 45 * i)), c[1] - 130 * math.sin(math.radians(22.5 + 45 * i)) + 5, i + 1)
    s.circle(*c, 13, '#ffffff', INK), s.t(c[0], c[1] + 5, 0)
    s.save('ssg532-m3-stop.svg', OUT)


if __name__ == '__main__':
    P = check()
    rowpic('ssg532-m1-springs.svg', 'Two springs pulled at the end', (400, 100), (70, 270, 470), {0}, 2, '400 N')
    dots('ssg532-m1-front.svg', 'Five stands by cost and sway', STANDS, 'PQS', (180, 360), (0, 20), range(180, 361, 20), range(0, 21, 5), 'cost (₦1,000s)', 'sway (mm)', (206, 1.3),
         {k: (14, -8) for k in STANDS})
    rowpic('ssg532-m2-walls.svg', 'A load between two walls', (250, 150), (90, 310, 530), {0, 2}, 1, '800 N')
    flow(), trade(), screen(), scale(), stop()
    rowpic('ssg532-m3-springs.svg', 'Three springs between two walls', (100, 100, 200), (60, 225, 390, 555), {0, 3}, 2, '500 N')
    dots('ssg532-m3-lamps.svg', 'Five lamps by price and hours', LAMPS, 'VWY', (4, 14), (0, 14), range(4, 15, 2), range(0, 15, 2), 'price (₦1,000s)', 'hours of light', (5.2, 13),
         {k: (14, 20) for k in LAMPS})
    drawn(P)
