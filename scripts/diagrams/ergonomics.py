"""Check the numbers in human-factors-and-ergonomics lesson 01, then draw its pictures.

    python3 scripts/diagrams/ergonomics.py

Run from the vault root. Output: human-factors-and-ergonomics/images/ergo-*.svg.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import society_kit  # noqa: E402
from lab_100 import near  # noqa: E402
from society_kit import BLUE, GREEN, GREY, INK, ORANGE, PURPLE, RED, SKINS, TINT, Svg, arrow, bars, box, chain, columns, person, timeline, words  # noqa: E402

OUT = society_kit.OUT = 'human-factors-and-ergonomics/images'
METAL, WOOD, WATER = '#94a3b8', '#d6a878', '#bfdbfe'

near(192 + 3 + 5 + 10, 210), near(188 + 3 + 6 + 10, 207)
near(8 * 5 * 12000, 480000), near(12 * 3 * 15000, 540000)
near(.75 * 480000 + 240000, 600000), near(900000 / 600000, 1.5), near(2e6 / 8e5, 2.5)
near((.03 - .01) * 5000, 100), near(.03 * 5000, 150), near(.01 * 5000, 50), near(100 * 2500, 250000), near((.04 - .01) * 8000 * 1000, 240000)


def bent(s, x, y, shirt):
    """Somebody bending to the right over a low sink; feet at (x, y)."""
    s.path(f'M {x - 8} {y} L {x - 4} {y - 56} M {x + 8} {y} L {x + 4} {y - 56}', INK, 9)
    s.path(f'M {x} {y - 58} Q {x + 14} {y - 106} {x + 58} {y - 108}', shirt, 26)
    s.path(f'M {x + 52} {y - 100} L {x + 74} {y - 62}', SKINS[0], 7)
    s.line(x + 56, y - 108, x + 72, y - 111, SKINS[0], 11)
    s.circle(x + 82, y - 112, 17, SKINS[0], INK)


def lesson():
    s = Svg(720, 270, 'A low sink and a raised sink')
    s.line(20, 226, 700, 226, INK, 2.5)
    bent(s, 90, 224, RED), s.rect(156, 160, 100, 66, METAL, INK, 1.6), s.rect(164, 152, 84, 14, WATER, INK, 1.4)
    person(s, 470, 224, 1.7, GREEN), s.rect(520, 128, 100, 66, METAL, INK, 1.6), s.rect(528, 120, 84, 14, WATER, INK, 1.4), s.rect(526, 194, 26, 32, WOOD, INK, 1.4), s.rect(588, 194, 26, 32, WOOD, INK, 1.4)
    s.path('M 488 166 L 534 126', SKINS[0], 7), arrow(s, 646, 222, 646, 198, GREEN, 2.4), s.text(654, 215, 'blocks', size=14.5, anchor='start', color=GREEN, weight='700')
    words(s, 160, 252, 'six hours like this, every day', 300, 15.5, RED, '700'), words(s, 540, 252, 'the same washer, the same plates', 300, 15.5, GREEN, '700')
    s.save('ergo-sink.svg', OUT)

    s = Svg(760, 240, 'Three kinds of ergonomics')
    for i, (h, t, u, c) in enumerate([('Physical', 'the body', 'lift, bend, reach, sit', BLUE), ('Cognitive', 'the mind', 'see, understand, remember, decide', ORANGE), ('Organisational', 'the arrangement', 'shifts, breaks, teams', PURPLE)]):
        x = 128 + 252 * i
        s.circle(x, 120, 112, TINT[c], c), words(s, x, 76, h, 180, 19, c, '700'), words(s, x, 108, t, 190, 16, INK, '700'), words(s, x, 150, u, 160, 15)
    s.save('ergo-three.svg', OUT)

    columns('ergo-sort', 'Five complaints in three groups', [('Body', BLUE, ['(a) hard gear lever', '(d) 50 kg bags']), ('Mind', ORANGE, ['(b) two boxes alike', '(e) "Error 47"']), ('Arrangement', PURPLE, ['(c) twelve nights'])], note='No complaint says "a careless worker"')
    timeline('ergo-timeline', 'The story of ergonomics', [('1857', 'Jastrzębowski makes the word in Poland', BLUE), ('1900 to 1915', 'Taylor and the Gilbreths study work', ORANGE), ('1940s', 'war planes that good pilots crash', RED), ('1949', 'Murrell and others start a society', GREEN), ('1959', 'the international association begins', PURPLE), ('Today', 'screens, robots, call centres', BLUE)], H=250)

    s = Svg(720, 250, 'Shape coding in the cockpit')
    for x0, h, c in ((20, 'Before: they feel the same', RED), (380, 'After: the hand can tell', GREEN)):
        s.rect(x0, 40, 320, 150, '#334155', INK, 1.6), words(s, x0 + 160, 20, h, 310, 16, c, '700')
        for dx in (95, 225):
            s.rect(x0 + dx - 5, 100, 10, 70, METAL, INK, 1.2)
        s.text(x0 + 95, 212, 'wheels', size=15, weight='700'), s.text(x0 + 225, 212, 'flaps', size=15, weight='700')
    for x in (115, 245):
        s.circle(x, 90, 19, '#e2e8f0', INK)
    s.circle(475, 86, 27, '#111827', '#e2e8f0'), s.circle(475, 86, 11, METAL, INK), s.path('M 566 102 L 650 102 L 650 70 Z', INK, 1.6, '#e2e8f0')
    words(s, 360, 238, 'only the ends changed', 400, 14.5, GREY, '600')
    s.save('ergo-controls.svg', OUT)

    s = Svg(760, 290, 'Whom to design for')
    for x in (250, 505):
        s.line(x, 14, x, 280, '#cbd5e1', 1.5)
    s.rect(60, 26, 12, 190, WOOD, INK, 1.4), s.rect(176, 26, 12, 190, WOOD, INK, 1.4), s.rect(60, 18, 128, 12, WOOD, INK, 1.4), person(s, 124, 215, 1.75, BLUE)
    person(s, 340, 215, 1.25, ORANGE, 1), s.path('M 354 138 L 392 98', SKINS[1], 7), s.rect(376, 92, 100, 9, WOOD, INK, 1.4), s.rect(402, 64, 28, 28, TINT[RED], INK, 1.3), s.rect(436, 70, 24, 22, TINT[BLUE], INK, 1.3)
    s.rect(590, 120, 80, 12, GREEN, INK, 1.4), s.rect(590, 58, 12, 62, GREEN, INK, 1.4), s.rect(624, 132, 10, 66, METAL, INK, 1.3), s.line(596, 214, 662, 214, INK, 5), s.line(629, 198, 629, 212, INK, 5)
    arrow(s, 706, 150, 706, 104, INK, 2.6), arrow(s, 706, 150, 706, 196, INK, 2.6)
    for x, h, t, c in ((124, 'Fit through', 'use the biggest', BLUE), (378, 'Reach', 'use the smallest', ORANGE), (632, "One size can't do it", 'make it move', GREEN)):
        words(s, x, 240, h, 236, 16.5, c, '700'), words(s, x, 264, t, 230, 15.5)
    s.save('ergo-rules.svg', OUT)

    k, base = 1.15, 270
    s = Svg(620, 304, 'The door and the shelf of the site store')
    s.line(20, base, 600, base, INK, 2.5)
    s.rect(120, base - 210 * k, 10, 210 * k, WOOD, INK, 1.4), s.rect(230, base - 210 * k, 10, 210 * k, WOOD, INK, 1.4), s.rect(120, base - 210 * k - 10, 120, 10, WOOD, INK, 1.4)
    person(s, 180, base, 200 * k / 99, BLUE, 0, ORANGE)
    arrow(s, 90, base - 100, 90, base - 210 * k, RED, 2.4), arrow(s, 90, base - 100, 90, base - 2, RED, 2.4), words(s, 48, base - 120, '210 cm', 80, 16, RED, '700')
    s.rect(400, base - 185 * k, 110, 9, WOOD, INK, 1.4), s.rect(440, base - 185 * k - 34, 34, 34, TINT[GREEN], INK, 1.3), person(s, 365, base, 1.72, GREEN, 1), s.path(f'M 384 {base - 104} L 416 {base - 183 * k}', SKINS[1], 8)
    arrow(s, 540, base - 90, 540, base - 185 * k, RED, 2.4), arrow(s, 540, base - 90, 540, base - 2, RED, 2.4), words(s, 580, base - 110, '185 cm', 76, 16, RED, '700')
    s.text(180, 294, 'the tallest, with boots and helmet', size=14.5), s.text(440, 294, 'the shortest', size=14.5)
    s.save('ergo-store.svg', OUT)

    s = Svg(760, 130, 'Four benefits')
    for i, (h, t, c) in enumerate([('Fewer injuries', 'backs, wrists, eyes', RED), ('Fewer mistakes', 'clear labels and controls', ORANGE), ('More good work', 'less bending and searching', GREEN), ('People stay', 'no need to train again', BLUE)]):
        box(s, 10 + 188 * i, 16, 176, 98, t, c, 14.5, h)
    s.save('ergo-benefits.svg', OUT)

    s = Svg(700, 236, 'Forty missed days')
    for i in range(8):
        x = 48 + 74 * i
        person(s, x, 100, .95, BLUE, i, face='sad')
        [s.rect(x - 27 + 11 * j, 112, 9, 18, RED, INK, 1) for j in range(5)]
    words(s, 350, 156, '8 packers × 5 days = 40 days', 600, 16, INK, '700'), box(s, 200, 178, 300, 44, '', RED, 16.5, '40 × ₦12,000 = ₦480,000')
    s.save('ergo-days.svg', OUT)

    s = Svg(640, 330, 'When the tables pay for themselves')
    X, Y = (lambda t: 90 + 170 * t), (lambda v: 270 - v / 1.8e6 * 230)
    for v in (0, 6e5, 9e5, 12e5, 18e5):
        s.line(90, Y(v), 600, Y(v), '#e2e8f0', 1.2), s.text(82, Y(v) + 5, f'{v / 1000:,.0f}', size=13.5, anchor='end')
    for t in range(4):
        s.text(X(t), 290, t, size=13.5)
    s.line(90, 270, 600, 270, INK, 2), s.line(90, 270, 90, 30, INK, 2)
    s.line(X(0), Y(9e5), X(3), Y(9e5), RED, 2.6, '8 5'), s.line(X(0), Y(0), X(3), Y(18e5), GREEN, 3.2)
    s.line(X(1.5), Y(9e5), X(1.5), 270, INK, 1.6, '4 4'), s.circle(X(1.5), Y(9e5), 7, INK, INK), s.text(X(1.5), 290, '1.5', size=15, weight='700')
    s.text(480, Y(9e5) + 22, 'cost of the tables', size=15, color=RED, weight='700'), s.text(414, 78, 'money saved', size=15, color=GREEN, weight='700', anchor='end')
    s.text(345, 316, 'years', size=14.5, color=GREY), s.text(20, 18, 'thousands of naira', size=14, color=GREY, anchor='start')
    s.save('ergo-payback.svg', OUT)

    bars('ergo-parcels', 'Wrong parcels in a month', [('Old form, 3%', 150, RED), ('New form, 1%', 50, GREEN)], left=130, W=640, note='100 fewer × ₦2,500 = ₦250,000 a month')
    chain('ergo-project', 'People at every stage', [('Need', 'Who uses, cleans and repairs it?'), ('Design', 'Can they reach, see and understand it?'), ('Build', 'Are the builders safe?'), ('Use', 'Where did they add tape and notes?')], h=104)

    s = Svg(720, 300, 'Four answers to a bad impact')
    for i, (h, t, c) in enumerate([('1. Avoid', 'choose another place or way', GREEN), ('2. Reduce', 'make it smaller', BLUE), ('3. Repair', 'put things back', ORANGE), ('4. Compensate', 'make up for what is left', RED)]):
        x, y = 14 + 176 * i, 12 + 68 * i
        box(s, x, y, 164, 68, t, c, 14, h)
        if i < 3:
            s.line(x + 166, y + 34, x + 258, y + 34, INK, 2.2), arrow(s, x + 258, y + 34, x + 258, y + 65, INK, 2.2)
    words(s, 580, 40, 'best: the harm never happens', 260, 15, GREEN, '700'), words(s, 170, 262, 'last: the harm has happened', 260, 15, RED, '700')
    s.save('ergo-impact.svg', OUT)

    s = Svg(760, 280, 'The mill and the school')
    s.rect(0, 0, 760, 280, '#f0fdf4'), s.path('M 0 236 Q 190 214 380 240 T 760 232 L 760 280 L 0 280 Z', '#60a5fa', 1.5, WATER), s.text(690, 264, 'stream', size=14.5, color=BLUE, weight='700')
    s.rect(40, 84, 128, 74, WOOD, INK, 1.6), s.path('M 30 84 L 104 44 L 178 84 Z', INK, 1.6, '#c2703d'), s.text(104, 128, 'school', size=16, weight='700')
    for i in range(5):
        s.rect(212 + 34 * i, 126, 7, 26, '#78350f'), s.circle(215.5 + 34 * i, 112, 16, '#4ade80', GREEN)
    s.rect(560, 70, 130, 84, METAL, INK, 1.6), s.text(625, 118, 'mill', size=16, weight='700'), s.rect(530, 56, 10, 108, '#64748b', INK, 1.4), s.rect(540, 36, 60, 24, TINT[ORANGE], INK, 1.3)
    s.path('M 625 154 L 625 176', BLUE, 5), s.path('M 570 190 Q 625 168 680 190 Q 625 216 570 190 Z', BLUE, 1.6, WATER), s.path('M 625 206 L 625 230', BLUE, 5)
    arrow(s, 350, 66, 182, 66, GREEN, 2.4), arrow(s, 350, 66, 522, 66, GREEN, 2.4), s.text(350, 52, '1. far apart', size=15, color=GREEN, weight='700')
    s.text(520, 112, '2. wall', size=15, color=BLUE, weight='700', anchor='end'), s.text(570, 28, '2. dust bag', size=15, color=BLUE, weight='700'), s.text(556, 196, '3. pond', size=15, color='#c2410c', weight='700', anchor='end'), s.text(284, 176, '4. ten new trees', size=15, color=RED, weight='700')
    s.save('ergo-mill.svg', OUT)


if __name__ == '__main__':
    lesson()
    print('ergonomics: every number checked')
