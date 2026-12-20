"""Draw the pictures for emerging-concepts-and-technologies 01 to 04 and 06, and check their numbers.

    python3 scripts/diagrams/emerging_ssg437.py      # run from the vault root

Lean (takt time, bottleneck, lead time, stations, kanban cards), space (orbital period, the rocket
equation, the equator's boost) and nanotechnology (surface-to-volume ratio, atoms on the surface)
are asserted here before anything is drawn. No libraries needed.
Output: emerging-concepts-and-technologies/images/ec-*.svg.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from svgkit import INK, PIX, TRUE, ACCENT, Svg  # noqa: E402
from systems_simulation import Plot  # noqa: E402

OUT = os.path.join('emerging-concepts-and-technologies', 'images')
ORANGE = '#f59e0b'
GREY = '#9ca3af'
PURPLE = '#7c3aed'
MU = 398600.0      # km^3/s^2
RE = 6371.0        # km


def close(a, b, tol=1e-9):
    return abs(a - b) <= tol


# ---------------------------------------------------------------- numbers

def check_01():
    # loop polarity: count the minus links
    assert sum(1 for s in '+++' if s == '-') % 2 == 0          # performance, adoption, R&D: reinforcing
    assert sum(1 for s in '++-' if s == '-') % 2 == 1          # demand, load, outages: balancing
    assert sum(1 for s in '+-+-' if s == '-') % 2 == 0         # quiz: two minus links, reinforcing
    assert sum(1 for s in '++++' if s == '-') % 2 == 0          # steam power, output, profit, investment: R
    assert sum(1 for s in '+-+' if s == '-') % 2 == 1           # steam power, pollution and coal cost, profit: B
    assert sum(1 for s in '+-' if s == '-') % 2 == 1            # your turn: price war loop, balancing


def check_02():
    avail = 8 * 3600 - 30 * 60
    assert avail == 27000 and avail / 450 == 60
    cycles = [42, 55, 38, 30]
    assert max(cycles) == 55 and int(avail / 55) == 490 and max(cycles) < 60 and sum(cycles) == 165
    inv = [300, 200, 150]
    wait_days = sum(inv) / 450
    assert round(wait_days, 3) == 1.444 and round(wait_days * avail) == 39000
    assert round(100 * 165 / (wait_days * avail + 165), 2) == 0.42
    assert math.ceil(165 / 60) == 3 and round(165 / 60, 2) == 2.75
    n = 60 * 2 * 1.1 / 20
    assert round(n, 1) == 6.6 and math.ceil(n) == 7
    # your turn
    assert (7.5 * 3600) / 300 == 90 and 7.5 * 3600 == 27000
    # quiz
    assert 28800 / 480 == 60 and math.ceil(50 * 1 * 1.2 / 10) == 6
    return avail, cycles


def period(alt):
    a = RE + alt
    return 2 * math.pi * math.sqrt(a ** 3 / MU)


def check_03():
    T = period(700)
    assert round(T) == 5917 and round(T / 60, 1) == 98.6
    a_geo = (MU * (86164 / (2 * math.pi)) ** 2) ** (1 / 3)
    assert round(a_geo) == 42164 and round(a_geo - 6378) == 35786   # GEO sits over the equator: equatorial radius
    assert round(period(35786 + 7) / 3600, 2) == 23.93
    assert round(3.0 * math.log(5), 2) == 4.83
    assert round(math.exp(9.4 / 3.0), 1) == 23.0
    v_eq = 2 * math.pi * 6378 / 86164
    assert round(v_eq, 3) == 0.465 and round(v_eq * math.cos(math.radians(28.5)), 3) == 0.409
    assert round(v_eq * math.cos(math.radians(6.5)), 3) == 0.462
    # your turn: 400 km
    assert round(period(400) / 60, 1) == 92.4 and round(period(400)) == 5545 and round(86400 / period(400), 1) == 15.6
    assert round(86400 / period(700), 1) == 14.6 and round(100 * (1 - 1 / math.exp(9.4 / 3)), 0) == 96
    # quiz
    assert round(4.5 * math.log(3), 2) == 4.94


def check_04():
    sa_v = lambda L: 6 / L
    assert sa_v(1e-2) == 600 and round(sa_v(10e-9) / sa_v(1e-2)) == 1_000_000
    surf = lambda n: n ** 3 - (n - 2) ** 3
    assert surf(10) == 488 and round(100 * surf(10) / 1000, 1) == 48.8
    assert surf(100) == 58808 and round(100 * surf(100) / 100 ** 3, 1) == 5.9
    assert 80_000 / 100 == 800 and round(0.1e-3 / 1e-9) == 100_000 and 20 * 450 / 3600 == 2.5
    # your turn: n = 4
    assert surf(4) == 56 and round(100 * 56 / 64, 1) == 87.5
    # quiz
    assert round(sa_v(2) / sa_v(4), 1) == 2.0


# ---------------------------------------------------------------- pictures

def arrow(s, x1, y1, x2, y2, color=INK, width=2):
    s.line(x1, y1, x2, y2, color=color, width=width)
    L = math.hypot(x2 - x1, y2 - y1)
    ux, uy = (x2 - x1) / L, (y2 - y1) / L
    s.path(f'M {x2 - 10 * ux - 5 * uy:.1f} {y2 - 10 * uy + 5 * ux:.1f} L {x2:.1f} {y2:.1f} '
           f'L {x2 - 10 * ux + 5 * uy:.1f} {y2 - 10 * uy - 5 * ux:.1f} Z', color, width=1, fill=color)


def box(s, x, y, w, h, text, fill='#dbeafe', size=12, weight='bold'):
    s.rect(x, y, w, h, fill, stroke=INK, width=1.5)
    lines = text.split('\n')
    for k, t in enumerate(lines):
        s.text(x + w / 2, y + h / 2 + 5 + 15 * (k - (len(lines) - 1) / 2), t, size=size, weight=weight)


def pictures_01():
    s = Svg(640, 230, 'The four industrial revolutions as a timeline: steam and mechanisation from 1760, electricity '
                      'and mass production from 1870, electronics and automation from the 1960s, and cyber-physical '
                      'systems, IoT and AI from the 2000s')
    s.line(40, 120, 610, 120, width=2)
    rows = [(1760, 'Industry 1.0', 'steam, mechanised\ntextiles, iron'), (1870, 'Industry 2.0', 'electricity, mass\nproduction'),
            (1965, 'Industry 3.0', 'computers, PLCs,\nautomation'), (2010, 'Industry 4.0', 'IoT, AI, cyber-\nphysical systems')]
    for k, (yr, name, tech) in enumerate(rows):
        x = 80 + 150 * k
        s.circle(x, 120, 8, [ORANGE, PIX, ACCENT, PURPLE][k], '#ffffff')
        s.text(x, 100, str(yr), size=12, weight='bold')
        s.text(x, 75, name, size=13, weight='bold', color=[ORANGE, PIX, ACCENT, PURPLE][k])
        for j, t in enumerate(tech.split('\n')):
            s.text(x, 150 + 16 * j, t, size=11)
    s.text(320, 215, 'continuity: the goal of productivity; discontinuity: energy, scale, data and intelligence', size=11,
           color='#374151')
    s.save('ec-01-revolutions.svg', OUT)
    s = Svg(740, 260, 'Two causal loops. Reinforcing: better performance raises adoption, which raises R&D spending, '
                      'which raises performance (all links +). Balancing: more energy demand raises grid load, which '
                      'raises outages and prices, which lowers demand (one minus link)')
    for cx, names, signs, tag in ((190, ['performance', 'adoption', 'R&D spending'], '+++', 'R'),
                                  (550, ['energy demand', 'grid load', 'outages, prices'], '++\u2212', 'B')):
        pts = [(cx, 50), (cx + 110, 190), (cx - 110, 190)]
        for (x, y), n in zip(pts, names):
            box(s, x - 60, y - 16, 120, 32, n, fill='#fef3c7' if tag == 'R' else '#dbeafe', size=11)
        for k in range(3):
            (x1, y1), (x2, y2) = pts[k], pts[(k + 1) % 3]
            dx, dy = x2 - x1, y2 - y1
            L = math.hypot(dx, dy)
            arrow(s, x1 + dx / L * 45, y1 + dy / L * 24, x2 - dx / L * 45, y2 - dy / L * 24)
            mx, my = (x1 + x2) / 2, (y1 + y2) / 2
            s.circle(mx, my, 10, '#ffffff', INK)
            s.text(mx, my + 5, signs[k], size=13, weight='bold', color=TRUE if signs[k] == '\u2212' else ACCENT)
        s.text(cx, 135, tag, size=22, weight='bold', color=TRUE)
    s.save('ec-01-loops.svg', OUT)
    s = Svg(660, 300, 'Worked example 3: the steam-power loops. Reinforcing: more steam power raises factory output, '
                      'which raises profits, which raises investment in engines, which raises steam power (four plus '
                      'links). Balancing: more steam power raises pollution and coal costs, which lower profits (one '
                      'minus link)')
    nodes = {'steam': (330, 40, 'steam power'), 'out': (100, 150, 'factory output'), 'prof': (330, 260, 'profits'),
             'inv': (330, 150, 'investment in engines'), 'cost': (560, 150, 'pollution, coal cost')}
    for key, (x, y, n) in nodes.items():
        box(s, x - 80, y - 18, 160, 36, n, fill='#fee2e2' if key == 'cost' else '#fef3c7', size=11)
    links = [('steam', 'out', '+'), ('out', 'prof', '+'), ('prof', 'inv', '+'), ('inv', 'steam', '+'),
             ('steam', 'cost', '+'), ('cost', 'prof', '\u2212')]
    for a, b, sign in links:
        (x1, y1, _), (x2, y2, _) = nodes[a], nodes[b]
        dx, dy = x2 - x1, y2 - y1
        L = math.hypot(dx, dy)
        fx = min(82 / abs(dx) if dx else 1e9, 20 / abs(dy) if dy else 1e9)
        tx = min(84 / abs(dx) if dx else 1e9, 22 / abs(dy) if dy else 1e9)
        arrow(s, x1 + dx * fx, y1 + dy * fx, x2 - dx * tx, y2 - dy * tx, color=TRUE if sign != '+' else INK)
        mx, my = x1 + dx * 0.45, y1 + dy * 0.45
        s.circle(mx, my, 10, '#ffffff', INK)
        s.text(mx, my + 5, sign, size=13, weight='bold', color=TRUE if sign != '+' else ACCENT)
    s.text(212, 158, 'R', size=22, weight='bold', color=TRUE)
    s.text(448, 158, 'B', size=22, weight='bold', color=TRUE)
    s.save('ec-01-steam.svg', OUT)


def pictures_02(avail, cycles):
    s = Svg(580, 330, 'Worked examples 1 and 2: cycle times of 42, 55, 38 and 30 seconds against a takt time of 60 '
                      'seconds; drilling, at 55 seconds, is the bottleneck but still under takt')
    p = Plot(s, 80, 20, 450, 240, 0, 4, 0, 70)
    p.axes([], [0, 10, 20, 30, 40, 50, 60, 70], '', 'cycle time (s)')
    names = ['cutting', 'drilling', 'bending', 'packing']
    for k, c in enumerate(cycles):
        (x0, y0), (x1, y1) = p.P(k + 0.2, c), p.P(k + 0.8, 0)
        s.rect(x0, y0, x1 - x0, y1 - y0, TRUE if c == 55 else PIX, opacity=0.85)
        s.text(*p.P(k + 0.5, c + 2), f'{c} s', size=12, weight='bold')
        s.text(*p.P(k + 0.5, -6), names[k], size=11)
    p.curve([(0, 60), (4, 60)], ORANGE, width=2.5, dash='6 4')
    s.text(*p.P(3.98, 63), 'takt time 60 s', size=12, anchor='end', color='#b45309', weight='bold')
    s.text(*p.P(1.5, 66), 'bottleneck', size=11, color=TRUE, weight='bold')
    s.save('ec-02-takt.svg', OUT)
    s = Svg(640, 230, 'Worked example 3: a value stream map: four steps with 165 seconds of work in total, separated by '
                      'stocks of 300, 200 and 150 parts that each wait 0.67, 0.44 and 0.33 days; lead time about 1.44 '
                      'days, of which 0.42 percent adds value')
    xs = [20, 190, 360, 530]
    for k, (x, c) in enumerate(zip(xs, cycles)):
        box(s, x, 60, 90, 50, f'{names[k]}\n{c} s')
    for k, (inv, d) in enumerate(((300, 0.67), (200, 0.44), (150, 0.33))):
        x = xs[k] + 115
        s.path(f'M {x} 70 L {x + 30} 70 L {x + 15} 98 Z', ORANGE, width=1.5, fill='#fde68a')
        s.text(x + 15, 88, 'I', size=11, weight='bold')
        s.text(x + 15, 130, f'{inv} parts', size=11)
        arrow(s, xs[k] + 90, 85, x - 2, 85)
        arrow(s, x + 32, 85, xs[k + 1] - 2, 85)
    s.path('M 30 170 L 160 170 L 160 200 L 320 200 L 320 170 L 480 170 L 480 200 L 610 200', INK, width=1.5)
    s.text(320, 160, 'waiting: 0.67 + 0.44 + 0.33 = 1.44 days', size=11, color='#b45309', weight='bold')
    s.text(320, 222, 'work: 42 + 55 + 38 + 30 = 165 s, so value-added share = 165 / 39,165 = 0.42%', size=11,
           color=ACCENT, weight='bold')
    s.save('ec-02-vsm.svg', OUT)
    s = Svg(600, 230, 'Worked example 5: a kanban loop: the downstream station takes a container and sends its card back '
                      'upstream, which is the signal to make one more container of 20 parts; 7 cards cover demand of 60 '
                      'an hour over a 2-hour lead time with 10 percent safety')
    box(s, 40, 70, 150, 60, 'upstream\nsupplier', fill='#d1fae5')
    box(s, 410, 70, 150, 60, 'downstream\nstation', fill='#fef3c7')
    arrow(s, 195, 90, 405, 90, color=PIX, width=3)
    s.text(300, 80, 'full containers (20 parts)', size=11, color=PIX, weight='bold')
    arrow(s, 405, 118, 195, 118, color=TRUE, width=2)
    s.text(300, 140, 'kanban card = "make one more"', size=11, color=TRUE, weight='bold')
    s.text(300, 190, 'N = D L (1 + safety) / C = 60 \u00d7 2 \u00d7 1.1 / 20 = 6.6, round up to 7 cards', size=12)
    s.save('ec-02-kanban.svg', OUT)


def pictures_03():
    s = Svg(600, 340, 'Orbits to scale, from above the North Pole: a low Earth orbit at 700 km takes 98.6 minutes; a '
                      'geostationary orbit at 35,786 km takes one sidereal day, 23.93 hours, so it stays above one spot')
    cx, cy, k = 300, 170, 150 / 42164
    s.circle(cx, cy, RE * k, '#bfdbfe', INK)
    s.text(cx, cy + 4, 'Earth', size=10, weight='bold')
    s.add(f'<circle cx="{cx}" cy="{cy}" r="{(RE + 700) * k:.1f}" fill="none" stroke="{ACCENT}" stroke-width="2"/>')
    s.add(f'<circle cx="{cx}" cy="{cy}" r="{(RE + 20200) * k:.1f}" fill="none" stroke="{ORANGE}" stroke-width="1.5" '
          f'stroke-dasharray="5 4"/>')
    s.add(f'<circle cx="{cx}" cy="{cy}" r="{42164 * k:.1f}" fill="none" stroke="{PURPLE}" stroke-width="2"/>')
    s.text(cx, cy - (RE + 700) * k - 6, 'LEO 700 km: 98.6 min', size=11, color=ACCENT, weight='bold')
    s.text(cx, cy - (RE + 20200) * k - 6, 'MEO (GPS) 20,200 km: 12 h', size=11, color='#b45309', weight='bold')
    s.text(cx, cy - 42164 * k - 6, 'GEO 35,786 km: 23.93 h', size=11, color=PURPLE, weight='bold')
    s.circle(cx + 42164 * k, cy, 5, PURPLE)
    s.save('ec-03-orbits.svg', OUT)
    s = Svg(580, 320, 'The rocket equation: the speed change grows with the logarithm of the mass ratio; with an exhaust '
                      'speed of 3 km/s, a mass ratio of 5 gives 4.83 km/s, while reaching orbit (about 9.4 km/s) would '
                      'need a ratio of 23, which is why rockets use stages')
    p = Plot(s, 80, 20, 440, 240, 1, 25, 0, 10)
    p.axes([1, 5, 10, 15, 20, 25], [0, 2, 4, 6, 8, 10], 'mass ratio (start mass / end mass)', '\u0394v (km/s)')
    p.curve([(r / 10, 3 * math.log(r / 10)) for r in range(10, 251)], PIX)
    p.dot(5, 3 * math.log(5), TRUE)
    s.text(*p.P(5.6, 4.4), 'ratio 5: 4.83 km/s', size=11, anchor='start', color=TRUE, weight='bold')
    p.dot(23.0, 9.4, ORANGE)
    s.text(*p.P(22.5, 9.6), 'orbit, 9.4 km/s: ratio 23', size=11, anchor='end', color='#b45309', weight='bold')
    s.save('ec-03-rocket.svg', OUT)


def pictures_04():
    s = Svg(600, 300, 'Worked example 2: in a cube of 10 atoms a side, 488 of the 1000 atoms are on the surface (48.8 '
                      'percent); at 100 atoms a side only 5.9 percent are. Small particles are mostly surface')
    for k, (n, pct) in enumerate(((10, 48.8), (100, 5.9))):
        x0 = 90 + 280 * k
        size = 150
        s.rect(x0, 50, size, size, '#fde68a', stroke=INK, width=1.5)
        inner = size * (n - 2) / n if n == 10 else size * 0.96
        off = (size - inner) / 2
        s.rect(x0 + off, 50 + off, inner, inner, '#dbeafe', stroke=INK, width=1)
        s.text(x0 + size / 2, 235, f'{n} atoms a side', size=12, weight='bold')
        s.text(x0 + size / 2, 255, f'{pct}% on the surface', size=12, color=TRUE, weight='bold')
    s.text(300, 285, 'surface atoms = n\u00b3 \u2212 (n \u2212 2)\u00b3', size=12)
    s.save('ec-04-surface.svg', OUT)
    s = Svg(620, 180, 'The nanoscale on a ruler of powers of ten: an atom is about 0.1 nm, DNA is 2 nm wide, a virus about '
                      '100 nm, a red blood cell 7,000 nm and a human hair 80,000 nm; nanotechnology works from 1 to 100 nm')
    sx = lambda e: 40 + (e + 1) * 90
    s.line(sx(-1), 90, sx(5), 90, width=2)
    for e in range(-1, 6):
        s.line(sx(e), 85, sx(e), 95, width=1)
        s.text(sx(e), 112, ['0.1 nm', '1 nm', '10 nm', '100 nm', '1 \u00b5m', '10 \u00b5m', '100 \u00b5m'][e + 1], size=10, color='#374151')
    s.rect(sx(0), 70, sx(2) - sx(0), 40, ACCENT, opacity=0.25)
    s.text((sx(0) + sx(2)) / 2, 64, 'nanotechnology: 1 to 100 nm', size=11, color=ACCENT, weight='bold')
    for v, lab, y in ((0.1, 'atom', 140), (2, 'DNA', 155), (100, 'virus', 140), (7000, 'red cell', 155),
                      (80000, 'hair', 140)):
        x = sx(math.log10(v))
        s.circle(x, 90, 4, TRUE)
        s.text(x, y, lab, size=11, weight='bold')
    s.save('ec-04-scale.svg', OUT)


def pictures_06():
    s = Svg(620, 280, 'A cyber-physical system: sensors measure a physical process, embedded computers and a network '
                      'decide, actuators act back on the process, and a digital twin in the cloud mirrors it with live '
                      'data to predict failures')
    box(s, 40, 110, 140, 56, 'physical\nprocess', fill='#fef3c7')
    box(s, 240, 40, 140, 50, 'sensors', fill='#d1fae5')
    box(s, 240, 190, 140, 50, 'actuators', fill='#d1fae5')
    box(s, 440, 110, 140, 56, 'embedded computing\n+ network', fill='#dbeafe', size=11)
    box(s, 440, 10, 140, 44, 'digital twin', fill='#ede9fe', size=12)
    arrow(s, 180, 125, 238, 70)
    arrow(s, 382, 65, 438, 125)
    arrow(s, 438, 155, 382, 215)
    arrow(s, 238, 215, 180, 155)
    arrow(s, 510, 108, 510, 56, color=PURPLE)
    s.text(530, 85, 'live data', size=10, color=PURPLE, anchor='start')
    s.text(310, 270, 'measure \u2192 decide \u2192 act, continuously', size=12, weight='bold')
    s.save('ec-06-cps.svg', OUT)
    s = Svg(620, 260, 'Convergence: pairs of technologies combine into new capabilities: AI and IoT give intelligent '
                      'monitoring, nanotechnology and energy give dense storage, space and IoT give global '
                      'connectivity, and AI and robotics give autonomy')
    pairs = [('AI', 'IoT', 'intelligent monitoring'), ('nano', 'energy', 'dense storage'),
             ('space', 'IoT', 'global connectivity'), ('AI', 'robotics', 'autonomy')]
    for k, (a, b, c) in enumerate(pairs):
        y = 30 + 55 * k
        box(s, 40, y, 90, 36, a, fill='#dbeafe')
        s.text(150, y + 23, '+', size=18, weight='bold')
        box(s, 170, y, 90, 36, b, fill='#dbeafe')
        arrow(s, 270, y + 18, 340, y + 18)
        box(s, 350, y, 220, 36, c, fill='#d1fae5')
    s.save('ec-06-convergence.svg', OUT)


def main():
    check_01()
    avail, cycles = check_02()
    check_03()
    check_04()
    pictures_01()
    pictures_02(avail, cycles)
    pictures_03()
    pictures_04()
    pictures_06()
    print('emerging_ssg437: all numbers asserted, pictures drawn')


names = ['cutting', 'drilling', 'bending', 'packing']

if __name__ == '__main__':
    main()
