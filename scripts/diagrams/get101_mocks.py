"""Check every number and mark in the three GET 101 mock exams, then draw their pictures.

    python3 scripts/diagrams/get101_mocks.py

Run from the vault root. Papers: unilag-ccmas-systems-engineering/100l/get-101-mock-exam-1.md to -3.md. Output: get101-*.svg
in engineers-in-society/images; the other pictures in the papers come from engineers_society.py.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ssg141_mocks as base  # noqa: E402
from lab_100 import near  # noqa: E402
from society_kit import BLUE, GREEN, GREY, INK, ORANGE, OUT, PURPLE, RED, TINT, Svg, arrow, bars, box, chain, person, tick, words  # noqa: E402
from ssg141_mocks import has  # noqa: E402

E, P = 'engineers-in-society/', 'engineering-design-and-prototyping/'
TOPICS = (E + '01-', E + '17-', E + '02-', E + '03-', E + '04-', P + '32-', P + '35-')
STONE, WATER = '#cbd5e1', '#60a5fa'
paper = lambda n: base.paper(n, 'get-101', TOPICS, 'unilag-ccmas')  # noqa: E731


def risk(p, *rows):
    for a, b in rows:
        has(p, a * b)


def slab(name, dims, bad, good):
    s = Svg(620, 230, 'Checking a mass')
    s.path('M 40 130 L 110 70 L 340 70 L 270 130 Z', INK, 1.6, STONE), s.path('M 40 130 L 270 130 L 270 164 L 40 164 Z', INK, 1.6, '#94a3b8'), s.path('M 270 130 L 340 70 L 340 104 L 270 164 Z', INK, 1.6, '#64748b')
    s.text(155, 188, dims[0], size=15, weight='700'), s.text(322, 146, dims[1], size=15, weight='700', anchor='start'), s.text(155, 152, dims[2] + ' thick', size=14.5, color='#ffffff', weight='700')
    box(s, 410, 30, 196, 66, 'the program said', RED, 14, bad), box(s, 410, 124, 196, 66, 'the check says', GREEN, 14, good), tick(s, 388, 62, False), tick(s, 388, 156), s.save(name, OUT)


def m1():
    p = paper(1)
    has(p['1b'], 'steam engine', 'clay furnace'), has(p['2b'], 'Decree 55 of 1970'), near(24 / 60, .4), near(15000 * .4, 6000), near(6000 * 800 * 300, 1.44e9)
    has(p['4a'], '6000 hours', r'1\,440\,000\,000', 'multiplier effect'), risk(p['5a'], (4, 5), (3, 3), (5, 2)), has(p['5a'], 'fumes, noise, burn', 'very high')
    has(p['6b'], (4 - 2) * 5, (4 - 1) * 3, (3 - 2) * 4, 'Laboratory testing')
    chain('get101-m1-steps', 'What to do about the weak cement', [('1. Refuse', 'the money'), ('2. Stop', 'the work, and test the concrete'), ('3. Write', 'what you found, with dates'), ('4. Report', 'to building control and COREN')], h=88)
    s = Svg(700, 250, 'Four kinds of protection for one peeler')
    s.rect(270, 90, 160, 76, STONE, INK, 2), s.circle(320, 128, 24, '#94a3b8', INK), s.rect(430, 116, 84, 16, '#a16207', INK, 1.6), s.rect(364, 104, 54, 22, ORANGE, INK), s.text(391, 120, 'LOGO', size=13, color='#ffffff', weight='700'), s.rect(300, 184, 60, 46, '#ffffff', INK, 1.4), s.text(330, 212, 'manual', size=13)
    for x, y, h, t, c, a, b in ((10, 60, 'Patent', 'how it works', BLUE, 296, 126), (10, 170, 'Copyright', 'the manual', GREEN, 300, 206), (510, 14, 'Trademark', 'the name and logo', ORANGE, 410, 104), (510, 170, 'Registered design', 'the shape', PURPLE, 490, 132)):
        s.line(x + 180 if x < 99 else x, y + 32, a, b, c, 2), s.circle(a, b, 4, c), box(s, x, y, 180, 64, t, c, 14, h)
    s.save('get101-m1-ip.svg', OUT)
    s = Svg(700, 150, 'Hours saved')
    for x, h, t, c in ((10, '24 minutes', '0.4 hours each', ORANGE), (255, '15 000 people', 'every day', BLUE), (500, '6000 hours', 'saved each day', GREEN)):
        box(s, x, 34, 190, 80, t, c, 14.5, h)
    s.text(227, 84, '×', size=32, weight='700'), s.text(472, 84, '=', size=32, weight='700'), s.save('get101-m1-bridge.svg', OUT)
    bars('get101-m1-risk', 'Three risk scores', [('fumes', 20, RED), ('noise', 10, ORANGE), ('burn', 9, GREEN)], left=90)
    bars('get101-m1-skills', 'Three priorities', [('lab testing', 10, RED), ('spreadsheets', 9, ORANGE), ('reports', 4, BLUE)], left=120)
    s = Svg(700, 250, 'The hierarchy of controls')
    for i, (h, t, c) in enumerate([('1. Eliminate', 'take the danger away', GREEN), ('2. Substitute', 'use something safer', GREEN), ('3. Engineering', 'a guard, a cover', BLUE), ('4. Administrative', 'training, signs', ORANGE), ('5. PPE', 'gloves, goggles', RED)]):
        w = 480 - 70 * i
        s.rect(110, 10 + 46 * i, w, 40, TINT[c], c, 2), words(s, 110 + w / 2, 30 + 46 * i, h if w < 260 else f'{h}: {t}', w - 8, 14.5, INK, '700')
    arrow(s, 60, 20, 60, 230, GREY, 3), s.text(60, 14, 'best', size=14, weight='700', color=GREEN), s.text(60, 247, 'weakest', size=14, weight='700', color=RED), s.save('get101-m1-controls.svg', OUT)


def m2():
    p = paper(2)
    has(p['1b'], f'{2250 // 75} people', 'steam', 'electricity', 'computers'), near(2250 / 75, 30), has(p['2a'], 2028 + 4), has(p['2b'], 'London, in 1958', 'NATE', 'ACEN'), near(300 * 1200, 360000), has(p['3b'], r'360\,000', 'Revision control')
    near(4 * 1000 * 300, 1.2e6), near((3.4e6 - 4e5) / 1.2e6, 2.5), has(p['4a'], r'1\,200\,000', '2.5 years'), has(p['4b'], 'Goal 9'), has(p['5a'], 4 * 4, 1 * 4, 'high', 'low'), has(p['5b'], 'As low as reasonably practicable')
    near(2 * 1 * .2 * 2400, 960), near(2 * 1 * 2 * 2400, 9600), has(p['6b'], '960 kg', '10 times too big')
    s = Svg(560, 200, 'Revision B is old and revision C is current')
    for x, r, c, d in ((40, 'B', RED, 14), (310, 'C', GREEN, 22)):
        s.rect(x, 30, 210, 130, '#ffffff', INK, 2), s.rect(x + 30, 60, 110, 60, STONE, INK, 1.6), s.circle(x + 85, 90, d, '#ffffff', INK), s.text(x + 178, 146, 'Rev ' + r, size=16, color=c, weight='700'), tick(s, x + 178, 56, r == 'C', 1.4)
    s.text(145, 186, 'old hole size', size=14.5, weight='600'), s.text(415, 186, 'current: make this one', size=14.5, weight='600'), s.save('get101-m2-rev.svg', OUT)
    s = Svg(620, 320, 'Total cost of the generator and of solar')
    X, Y = lambda v: 80 + 100 * v, lambda m: 270 - 38 * m  # noqa: E731
    for i in range(6):
        s.line(X(i), 270, X(i), 30, '#e2e8f0'), s.text(X(i), 290, str(i), size=14)
    for i in range(7):
        s.line(80, Y(i), 580, Y(i), '#e2e8f0'), s.text(70, Y(i) + 5, str(i), size=14, anchor='end')
    s.line(80, 270, 580, 270, INK, 2), s.line(80, 270, 80, 30, INK, 2), s.line(X(0), Y(.4), X(4.6), Y(.4 + 1.2 * 4.6), RED, 3.4), s.line(X(0), Y(3.4), X(5), Y(3.4), GREEN, 3.4)
    near(.4 + 1.2 * 2.5, 3.4), s.circle(X(2.5), Y(3.4), 7, INK), s.line(X(2.5), Y(3.4), X(2.5), 270, INK, 1.6, '5 4'), s.text(X(2.5) + 10, 240, '2.5 years', size=15, weight='700', anchor='start'), s.text(X(3.4), Y(5.2), 'generator', size=15, color=RED, weight='700', anchor='end'), s.text(X(4.4), Y(3.0), 'solar', size=15, color=GREEN, weight='700'), s.text(330, 312, 'years', size=14, weight='600'), s.text(90, 22, 'total cost, in millions of naira', size=14, weight='600', anchor='start'), s.save('get101-m2-solar.svg', OUT)
    bars('get101-m2-residual', 'Risk before and after the guard', [('open blade', 16, RED), ('with a guard', 4, GREEN)], left=120)
    s = Svg(560, 210, 'A fail-safe signal')
    for x, red, t in ((140, 0, 'wire is good: green is possible'), (420, 1, 'wire is broken: red, so trains stop')):
        s.rect(x - 24, 20, 48, 96, '#1f2933', INK), s.circle(x, 44, 16, '#ef4444' if red else '#450a0a'), s.circle(x, 90, 16, '#052e16' if red else '#22c55e')
        s.line(x, 116, x, 160, ORANGE, 4) if not red else (s.line(x, 116, x, 130, ORANGE, 4), s.line(x, 148, x, 160, ORANGE, 4), tick(s, x + 26, 139, False))
        words(s, x, 184, t, 260, 14.5, RED if red else GREEN, '700')
    s.save('get101-m2-signal.svg', OUT), slab('get101-m2-slab.svg', ('2 m', '1 m', '0.2 m'), '9600 kg', '960 kg')


def m3():
    p = paper(3)
    has(p['1b'], 'Igbo-Ukwu', 'Oloibiri 1956, Kainji 1968, Third Mainland Bridge 1990, NigeriaSat-1 2003'), has(p['2a'], 'technologist', 'craftsman'), has(p['3a'], 'conflict of interest'), has(p['3b'], 'Competence', 'Confidentiality')
    near(12e6 / 2400, 5000), near(5.4e6 / 900, 6000), near(150000 * 10, 1.5e6), has(p['4a'], '₦5000', '₦6000', r'1\,500\,000', 'Agbado'), risk(p['5a'], (3, 5), (4, 4), (4, 1)), has(p['5a'], 'falling tool'), has(p['6a'], 'crack'), has(p['6b'], 'Situation, task, action, result')
    s = Svg(700, 170, 'Three hundred days of food and then day 301')
    for i, d in enumerate(['1', '2', '3', '4', '...', '299', '300', '301']):
        x, last = 16 + 85 * i, d == '301'
        if d == '...':
            s.text(x + 38, 80, '...', size=26, weight='700')
            continue
        s.rect(x, 24, 76, 92, TINT[RED if last else GREEN], RED if last else GREEN, 2), s.text(x + 38, 50, 'day ' + d, size=14, weight='700'), tick(s, x + 38, 86, not last, 1.3)
    s.text(300, 148, 'food comes: 300 cases that agree', size=15, color=GREEN, weight='700'), s.text(640, 148, 'dinner', size=15, color=RED, weight='700'), s.save('get101-m3-chicken.svg', OUT)
    s = Svg(640, 190, 'A conflict of interest')
    person(s, 320, 150, 1.2, BLUE, 1, face='sad'), arrow(s, 290, 92, 214, 92, GREEN, 4), arrow(s, 350, 92, 426, 92, RED, 4), box(s, 14, 56, 190, 76, 'choose fairly for the public', GREEN, 14.5, 'Duty to the state'), box(s, 436, 56, 190, 76, 'my uncle would gain', RED, 14.5, 'Family'), s.save('get101-m3-conflict.svg', OUT)
    s = Svg(700, 130, 'Three honest answers')
    for i, (h, t, c) in enumerate([('Say no', 'and name someone who can do it', BLUE), ('Work under an expert', 'and learn from them', GREEN), ('Take a part', 'only the one that you know well', ORANGE)]):
        box(s, 10 + 232 * i, 20, 216, 90, t, c, 14.5, h)
    s.save('get101-m3-answers.svg', OUT)
    bars('get101-m3-bore', 'Cost for each person', [('Agbado', 5000, GREEN, '₦5000 a person'), ('Budo', 6000, ORANGE, '₦6000 a person')], left=90)
    bars('get101-m3-roof', 'Three risk scores', [('falling tool', 16, RED), ('falling person', 15, RED), ('sunburn', 4, GREEN)], left=130)
    s = Svg(600, 220, 'A lid that locks under pressure')
    for x, on in ((160, 1), (440, 0)):
        c = RED if on else GREEN
        lift = 0 if on else 26
        s.rect(x - 80, 90, 160, 84, STONE, INK, 2), s.rect(x - 90, 72 - lift, 180, 18, '#94a3b8', INK, 2), s.rect(x - 14, 56 - lift, 28, 16, INK), s.rect(x + 66, 68, 34, 44, c, INK, 1.6) if on else None
        [arrow(s, x - 44 + 44 * i, 156, x - 44 + 44 * i, 108, RED, 2.6) for i in range(3)] if on else None
        words(s, x, 200, 'pressure inside: the lid is locked' if on else 'no pressure: the lid opens', 280, 14.5, c, '700')
    s.save('get101-m3-cooker.svg', OUT)
    s = Svg(660, 330, 'Four tasks in the four squares')
    for i, (h, t, c) in enumerate([('Do it now', '(d) the crack, first|(a) the drawing, next', RED), ('Plan a time', '(b) the Python course', GREEN), ('Keep it short', '(c) the call about the cake', ORANGE), ('Drop it', 'nothing here today', GREY)]):
        box(s, 110 + 272 * (i % 2), 40 + 142 * (i // 2), 262, 132, t, c, 14.5, h)
    s.text(241, 28, 'Urgent', size=16, weight='700'), s.text(513, 28, 'Not urgent', size=16, weight='700'), words(s, 56, 106, 'Important', 100, 15.5, INK, '700'), words(s, 56, 248, 'Not important', 100, 15.5, INK, '700'), s.save('get101-m3-friday.svg', OUT)


if __name__ == '__main__':
    m1(), m2(), m3()
    print(f'GET 101 mocks: marks add up, {base.FOUND} answers found, every topic in every paper')
