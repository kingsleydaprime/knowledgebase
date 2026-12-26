"""Check the numbers in systems-engineering lesson 02 (the postulates of systems analysis), then draw its pictures.

    python3 scripts/diagrams/postulates_522.py

Run from the vault root. Output: systems-engineering/images/post-*.svg.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lab_100 import near  # noqa: E402
from mock_kit import axes, curve  # noqa: E402
from mechanics_kit import Pic  # noqa: E402
from society_kit import BLUE, GREEN, GREY, INK, ORANGE, PURPLE, RED, arrow, box, chain, words  # noqa: E402

OUT = 'systems-engineering/images'


def loop(up, *R):
    """One pump and parts in one line: the flow and each drop. The drops must use up the whole rise."""
    q = up / sum(R)
    near(sum(r * q for r in R), up)
    return [q] + [r * q for r in R]


near(20 / 5, 4), near(4 * 8, 32), near(8 - 5, 3), near(50 - 18, 32)
assert loop(60, 4, 6) == [6, 24, 36] and loop(45, 2, 7) == [5, 10, 35] and loop(84, 5, 9)[0] == 6
assert 60 / 10 + 60 / 15 == 10
near(50 / (200 + 300), .1), near(200 * .1 + 300 * .1, 50), near(60 / (150 + 250), .15)
rough = lambda q: .5 * q * q  # noqa: E731
assert (rough(2), rough(4), rough(6)) == (2, 8, 18) and rough(2) + rough(4) != rough(6)
near(12 - 4.5 - 3.5, 4), near(12 - 7, 5)


def coil(s, x, y1, y2, color=INK):
    n, w = 8, 13
    h = (y2 - y1 - 24) / n
    d = f'M {x} {y1} L {x} {y1 + 12}' + ''.join(f' L {x + (w if i % 2 else -w)} {y1 + 12 + h * (i + .5):.1f}' for i in range(n)) + f' L {x} {y2 - 12} L {x} {y2}'
    s.path(d, color, 2.6)


def ring(name, title, parts, foot, flow=None):
    """A loop with the pump on the left, the filter on top, the spout on the right and the pool below."""
    s = Pic(700, 300, title)
    s.path('M 110 118 L 110 60 L 268 60 M 432 60 L 590 60 L 590 108 M 590 188 L 590 236 L 432 236 M 268 236 L 110 236 L 110 198', INK, 3)
    arrow(s, 180, 60, 214, 60, INK, 3), arrow(s, 500, 60, 534, 60, INK, 3), arrow(s, 540, 236, 500, 236, INK, 3), arrow(s, 200, 236, 164, 236, INK, 3)
    for (x, y), (h, t, c) in zip(((30, 118), (270, 20), (510, 108), (270, 196)), parts):
        box(s, x, y, 160, 80, t, c, 14, h)
    if flow:
        words(s, 350, 148, flow, 280, 17, BLUE, '700')
    if foot:
        words(s, 350, 290, foot, 660, 14, GREY, '600')
    s.save(name, OUT)


def draw():
    s = Pic(760, 390, 'A fountain as a system')
    s.add(f'<rect x="150" y="16" width="460" height="300" rx="16" fill="#ffffff" stroke="{GREY}" stroke-width="2.4" stroke-dasharray="9 6"/>')
    s.t(380, 340, 'the boundary: we choose it', GREY, 15)
    s.path('M 240 130 L 240 80 L 300 80 M 460 80 L 520 80 L 520 130 M 520 206 L 520 250 L 462 250 M 298 250 L 240 250 L 240 206', INK, 3)
    arrow(s, 262, 80, 297, 80, INK, 3), arrow(s, 520, 100, 520, 127, INK, 3), arrow(s, 500, 250, 464, 250, INK, 3), arrow(s, 240, 230, 240, 209, INK, 3)
    for x, y, h, t, c in ((165, 130, 'Pump', 'lifts the pressure', GREEN), (302, 42, 'Filter', 'cleans the water', ORANGE), (440, 130, 'Spout', 'throws it up', BLUE), (302, 212, 'Pool', 'the water starts and ends here', PURPLE)):
        box(s, x, y, 155, 76, t, c, 14, h)
    for y, t in ((90, 'electricity'), (250, 'the person who cleans it')):
        words(s, 72, y, t, 112, 15, GREY, '700')
    for y, t in ((90, 'wind'), (250, 'visitors')):
        words(s, 690, y, t, 120, 15, GREY, '700')
    arrow(s, 118, 90, 146, 90, GREY, 2.4), arrow(s, 128, 250, 146, 250, GREY, 2.4), arrow(s, 660, 90, 614, 90, GREY, 2.4), arrow(s, 650, 250, 614, 250, GREY, 2.4)
    s.t(380, 372, 'outside it: the environment', GREY, 15)
    s.save('post-fountain.svg', OUT)

    s = Pic(720, 260, 'Through and across')
    s.rect(30, 130, 660, 34, '#dbeafe', INK, 1.8), box(s, 330, 106, 130, 82, '', ORANGE, 16, 'filter', fill='#ffedd5')
    s.circle(130, 147, 36, '#ffffff', INK), s.t(130, 144, '5', RED, 18), s.t(130, 162, 'L/min', INK, 12)
    s.t(130, 212, 'one meter, in the pipe', INK, 14), s.t(130, 236, 'THROUGH', RED, 16)
    for x, v in ((270, 50), (520, 30)):
        s.line(x, 130, x, 92, INK, 2.4), s.circle(x, 62, 32, '#ffffff', INK), s.t(x, 62, v, BLUE, 18), s.t(x, 78, 'kPa', INK, 12)
    s.line(306, 62, 484, 62, BLUE, 2, '5 4'), s.t(395, 50, '50 − 30 = 20 kPa', BLUE, 16)
    s.t(395, 212, 'two gauges, one at each end', INK, 14), s.t(395, 236, 'ACROSS', BLUE, 16), arrow(s, 590, 147, 650, 147, INK, 3)
    s.save('post-variables.svg', OUT)

    s = Pic(620, 360, 'The equation of the filter')
    P = axes(s, 76, 290, 490, 240, (0, 10), (0, 40), range(0, 11, 1), range(0, 41, 10), 'flow q through the filter, litres a minute', 'pressure p across it, kPa')
    curve(s, P, lambda q: 4 * q, 0, 10, ORANGE, 3)
    for q, t in ((5, 'on the table'), (8, 'in the fountain')):
        x, y = P(q, 4 * q)
        s.line(x, y, x, 290, GREY, 1.4, '5 4'), s.line(x, y, 76, y, GREY, 1.4, '5 4'), s.circle(x, y, 6, RED), s.t(x - 10, y - 12, f'({q}, {4 * q}) {t}', RED, 14, 'end')
    s.t(*P(3.2, 7), 'p = 4q', ORANGE, 17)
    s.save('post-component.svg', OUT)

    s = Pic(620, 260, 'Where the pipe splits')
    arrow(s, 60, 130, 268, 130, BLUE, 8), arrow(s, 310, 118, 500, 50, GREEN, 6), arrow(s, 310, 142, 500, 210, ORANGE, 4)
    s.circle(290, 130, 20, '#ffffff', INK), s.t(290, 178, 'joint', INK, 15)
    s.t(150, 112, '8 in', BLUE, 18)
    s.t(400, 58, '5 out', GREEN, 18, 'end'), s.t(400, 212, '3 out', ORANGE, 18, 'end'), s.t(510, 52, 'spout', GREEN, 16, 'start'), s.t(510, 218, 'bird bath', ORANGE, 16, 'start')
    s.t(120, 226, '8 − 5 − 3 = 0', INK, 18)
    s.save('post-joint.svg', OUT)

    s = Pic(720, 340, 'Pressure on a walk around the loop')
    P = axes(s, 70, 270, 610, 220, (0, 6), (0, 60), [], range(0, 61, 10), 'one walk around the loop', 'pressure, kPa')
    pts = [(0, 0), (.8, 0), (1.4, 50), (2.4, 50), (3, 32), (4, 32), (4.8, 0), (6, 0)]
    for (a, b), c in zip(zip(pts, pts[1:]), (INK, GREEN, INK, ORANGE, INK, BLUE, INK)):
        s.line(*P(*a), *P(*b), c, 4)
    s.t(*P(1.0, 28), 'pump: up 50', GREEN, 15, 'end'), s.t(*P(2.85, 44), 'filter: down 18', ORANGE, 15, 'start'), s.t(*P(4.55, 18), 'spout: down 32', BLUE, 15, 'start')
    s.t(*P(.4, 3), 'pool', INK, 14), s.t(*P(5.5, 3), 'pool again', INK, 14)
    s.save('post-loop.svg', OUT)

    chain('post-three', 'The three postulates', [('Component', 'one equation for each part, such as p = Rq'), ('Continuity', 'at each joint, in minus out is zero'), ('Compatibility', 'round each loop, rises minus drops is zero')], h=106, W=760, size=15)
    os.replace('engineers-in-society/images/post-three.svg', OUT + '/post-three.svg')

    ring('post-whole.svg', 'The fountain with its answers', [('Pump', 'up 60 kPa', GREEN), ('Filter, R = 4', 'down 24 kPa', ORANGE), ('Spout, R = 6', 'down 36 kPa', BLUE), ('Pool', '0 kPa', PURPLE)], None, 'q = 6 litres a minute|everywhere in the loop')

    s = Pic(700, 300, 'Two spouts side by side')
    s.path('M 110 100 L 110 50 L 590 50 L 590 100 M 350 50 L 350 100 M 110 190 L 110 250 L 590 250 L 590 190 M 350 190 L 350 250', INK, 3)
    s.circle(350, 50, 6, INK), s.circle(350, 250, 6, INK)
    arrow(s, 200, 50, 250, 50, INK, 3), arrow(s, 440, 50, 490, 50, INK, 3), arrow(s, 260, 250, 210, 250, INK, 3)
    for x, h, t, c in ((30, 'Pump', '60 kPa', GREEN), (270, 'Spout A, R = 10', '60 kPa across', BLUE), (510, 'Spout B, R = 15', '60 kPa across', ORANGE)):
        box(s, x, 100, 160, 90, t, c, 14, h)
    s.t(226, 36, '10', INK, 18), s.t(466, 36, '4', ORANGE, 18), s.t(366, 82, '6', BLUE, 18, 'start'), s.t(236, 278, '10 L/min back', INK, 15)
    s.save('post-parallel.svg', OUT)

    s = Pic(560, 380, 'A load on two springs')
    s.rect(110, 20, 340, 14, '#94a3b8', INK, 1.5)
    coil(s, 190, 34, 210, BLUE), coil(s, 370, 34, 210, ORANGE)
    s.rect(150, 210, 260, 16, '#e2c799', INK, 1.8), s.line(280, 226, 280, 262, INK, 2.4), s.rect(235, 262, 90, 48, '#cbd5e1', INK, 1.8), s.t(280, 291, 'load')
    arrow(s, 280, 312, 280, 356, RED, 3.4), s.t(294, 350, '50 N down', RED, 16, 'start')
    s.t(166, 110, '200 N/m', BLUE, 15, 'end'), s.t(166, 132, 'pulls 20 N', BLUE, 15, 'end'), s.t(394, 110, '300 N/m', ORANGE, 15, 'start'), s.t(394, 132, 'pulls 30 N', ORANGE, 15, 'start')
    s.line(420, 180, 500, 180, GREY, 1.6, '5 4'), s.line(420, 218, 500, 218, GREY, 1.6, '5 4'), arrow(s, 480, 180, 480, 217, GREEN, 2.6), s.t(500, 204, '0.1 m', GREEN, 15, 'start')
    s.save('post-springs.svg', OUT)

    s = Pic(760, 130, 'Four more assumptions')
    for i, (h, t, c) in enumerate((('Lumped', 'one part, one place', BLUE), ('Time-invariant', 'same equation every day', GREEN), ('Causal', 'never knows the future', ORANGE), ('Linear', 'answers can be added', PURPLE))):
        box(s, 14 + 185 * i, 16, 176, 98, t, c, 15, h)
    s.save('post-assume.svg', OUT)

    s = Pic(620, 360, 'A pipe that is not linear')
    P = axes(s, 70, 290, 500, 240, (0, 7), (0, 20), range(0, 8), range(0, 21, 5), 'flow q, litres a minute', 'pressure drop p, kPa')
    curve(s, P, rough, 0, 6.3, BLUE, 3)
    for q in (2, 4, 6):
        x, y = P(q, rough(q))
        s.circle(x, y, 6, BLUE), s.t(x - 10, y - 10, f'{rough(q):g}', BLUE, 16, 'end')
    x, y = P(6, 10)
    s.circle(x, y, 6, RED), s.t(x - 12, y + 24, '2 + 8 = 10', RED, 16)
    s.line(x, y - 8, x, P(6, 18)[1] + 8, RED, 2, '5 4'), s.t(*P(1.6, 9), 'p = 0.5q²', BLUE, 17)
    s.save('post-linear.svg', OUT)


if __name__ == '__main__':
    draw()
    print('postulates: every number checked')
