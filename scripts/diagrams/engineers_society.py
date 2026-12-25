"""Check the numbers in engineers-in-society lessons 00, 01, 17, 02, 03 and 04 (GET 101), then draw their pictures.

    python3 scripts/diagrams/engineers_society.py

Run from the vault root. Output: engineers-in-society/images/intro-*, phil-*, hist-*, nation-*, prof-*, skill-*.svg.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lab_100 import near, shown  # noqa: E402
from society_kit import BLUE, GREEN, GREY, INK, ORANGE, OUT, PURPLE, RED, SKINS, TINT, Svg, arrow, bars, box, chain, columns, cycle, person, tick, timeline, words  # noqa: E402

WOOD, STONE, CLAY, HOT, WATER = '#a16207', '#cbd5e1', '#c2703d', '#fb923c', '#60a5fa'


def poly(s, pts, fill=STONE, stroke=INK, width=1.6):
    s.path('M ' + ' L '.join(f'{x:.1f} {y:.1f}' for x, y in pts) + ' Z', stroke, width, fill)


# ------------------------------------------------------------------ the numbers in the lessons
near(.5 ** 5, 1 / 32), near(.5 ** 3, 1 / 8), shown(100 / 32, '3')
near(60000 / 75, 800), near(3000 / 75, 40), near(20 * 75, 1500)
near(40000 * .5, 20000), near(20000 * 1000 * 300, 6e9), near(9e6 / 1500, 6000), near(4.2e6 / 600, 7000)
near(3 * 900 * 365, 985500), shown((2.4e6 - 3e5) / 985500, '2.1'), shown(3 * 365 * 2.3, '2519')
near(200000 * 15, 3e6), near(9e6 / 3e6, 3), near(20000 * .75, 15000), near((1.7e6 - 5e5) / 3e5, 4), near(20e6 / 8000, 2500)
near(200 * 50 / 1000, 10), near(1000 / 10, 100), near(2 * 1 * .005 * 7850, 78.5), near(3 * 1 * .005 * 7850, 117.75), near(60 * 100 / 1000, 6)
near((4 - 1) * 5, 15), near((4 - 3) * 4, 4), near((3 - 1) * 4, 8), near((3 - 1) * 2, 4), near((5 - 2) * 4, 12)
near(2026 + 4, 2030), near(2026 + 2, 2028), near(2027 + 4, 2031)


# ------------------------------------------------------------------ 00 introduction
def intro():
    s = Svg(700, 250, 'A bridge with four questions around it')
    s.rect(180, 176, 340, 34, WATER), s.rect(170, 120, 360, 14, STONE, INK, 1.6), s.path('M 210 176 Q 350 60 490 176', INK, 5), [s.line(x, 120, x, 176, INK, 2.4) for x in (250, 450)], [person(s, 310 + 40 * i, 120, .6, [BLUE, GREEN, ORANGE][i], i) for i in range(3)]
    for x, y, t, c in ((10, 14, 'Is it true?', BLUE), (530, 14, 'Is it safe?', RED), (10, 190, 'Is it fair?', GREEN), (530, 190, 'Who answers for it?', PURPLE)):
        box(s, x, y, 160, 46, t, c, 15)
    s.save('intro-questions.svg', OUT)
    chain('intro-parts', 'The four parts', [('Knowledge', 'how science works'), ('Profession', 'engineers and their country'), ('Reasoning', 'good and bad arguments'), ('Ethics', 'right and wrong in technology')], h=84)


# ------------------------------------------------------------------ 01 the philosophy of science
def phil():
    s = Svg(560, 210, 'Two lines of the same length that look different')
    for y, d in ((65, 22), (145, -22)):
        s.line(130, y, 430, y, INK, 4)
        for x, e in ((130, 1), (430, -1)):
            s.line(x, y, x + e * d, y - 20, INK, 4), s.line(x, y, x + e * d, y + 20, INK, 4)
    for x in (130, 430):
        s.line(x, 30, x, 180, RED, 1.5, '5 4')
    words(s, 280, 194, 'the red lines show that both are the same length', 520, 14, RED, '600')
    s.save('phil-lines.svg', OUT)

    s = Svg(720, 330, 'A ladder from observation to theory')
    L = [('Observation', 'You notice something and write it down', BLUE), ('Hypothesis', 'A guess that can be tested', ORANGE), ('Experiment', 'A planned, fair test', PURPLE), ('Theory', 'It explains, and it has passed many tests', GREEN)]
    for i, (h, t, c) in enumerate(L):
        box(s, 14 + 176 * i, 226 - 62 * i, 160, 90, t, c, 13.5, h)
        if i < 3:
            s.path(f'M {94 + 176 * i} {224 - 62 * i} L {94 + 176 * i} {200 - 62 * i} L {180 + 176 * i} {200 - 62 * i}', INK, 2)
            arrow(s, 170 + 176 * i, 200 - 62 * i, 188 + 176 * i, 200 - 62 * i, INK, 2)
    s.path('M 446 194 L 446 292 L 270 292 L 270 270', RED, 2.4, dash='6 4'), arrow(s, 270, 272, 270, 258, RED, 2.4)
    words(s, 540, 292, 'failed? change the guess', 200, 14, RED, '600')
    s.save('phil-steps.svg', OUT)

    s = Svg(620, 260, 'A fair test with two phones')
    for x, t, c, lit in ((150, 'charged overnight', ORANGE, 1), (470, 'unplugged when full', BLUE, 0)):
        s.add(f'<rect x="{x - 38}" y="50" width="76" height="130" rx="10" fill="#1f2933"/>'), s.rect(x - 31, 62, 62, 104, '#e0f2fe')
        poly(s, [(x - 10, 96), (x + 14, 114), (x - 10, 132)], GREEN)
        if lit:
            s.line(x, 180, x, 204, ORANGE, 4)
        words(s, x, 28, t, 260, 15.5, c, '700')
    words(s, 310, 112, 'same model|same age|same use|same video', 150, 14.5, GREEN, '600')
    words(s, 310, 236, 'Only the charging is different.', 560, 15, INK, '700')
    s.save('phil-fair.svg', OUT)

    s = Svg(720, 270, 'An unfair field test and a fair one')
    s.path('M 30 50 Q 60 120 34 220 L 74 220 Q 100 120 70 50 Z', BLUE, 1, WATER)
    s.rect(92, 60, 100, 140, '#4d7c0f'), s.rect(230, 60, 100, 140, '#d9c27a')
    words(s, 142, 130, 'fertiliser AND water', 90, 14, '#ffffff', '700'), words(s, 280, 130, 'none, and dry', 90, 14, INK, '600')
    words(s, 180, 28, 'Not fair: two differences', 330, 15.5, RED, '700')
    for i in range(6):
        for j in range(4):
            s.rect(430 + 40 * i, 48 + 40 * j, 40, 40, '#4d7c0f' if (i + j) % 2 else '#d9c27a', '#ffffff')
    words(s, 550, 28, 'Fair: one field, one difference', 320, 15.5, GREEN, '700')
    s.rect(440, 226, 18, 18, '#4d7c0f'), s.text(464, 240, 'fertiliser', size=14, anchor='start'), s.rect(560, 226, 18, 18, '#d9c27a'), s.text(584, 240, 'none', size=14, anchor='start')
    words(s, 180, 236, 'Which one helped the maize?', 330, 14)
    s.save('phil-field.svg', OUT)

    s = Svg(720, 180, 'Many white swans and one black swan')
    for i in range(7):
        x, c = 60 + 98 * i, '#ffffff' if i < 6 else '#1f2933'
        s.path(f'M {x - 28} 84 Q {x - 30} 108 {x} 108 Q {x + 34} 106 {x + 34} 74 Q {x + 14} 88 {x - 8} 80 Q {x - 26} 66 {x - 14} 48 Q {x - 24} 34 {x - 32} 46 Q {x - 38} 62 {x - 28} 84 Z', INK, 2, c)
        poly(s, [(x - 33, 46), (x - 45, 52), (x - 32, 53)], ORANGE, width=1), tick(s, x, 134, i < 6)
    words(s, 330, 164, 'thousands of these don\'t prove the rule', 440, 14, GREY, '600'), words(s, 638, 164, 'one breaks it', 150, 14.5, RED, '700')
    s.save('phil-swans.svg', OUT)

    columns('phil-sort.svg'[:-4], 'Claims sorted by whether a test could catch them', [
        ('A test could catch it: falsifiable', GREEN, ['This cable carries 10 A without melting', 'All metals expand when heated']),
        ('Nothing could ever catch it', RED, ['Something good or bad will happen to you', 'It works only if you really believe'])], W=680)

    s = Svg(620, 280, 'The chance of guessing right halves with each bucket')
    for i in range(1, 6):
        h = 200 * .5 ** (i - 1)
        x = 40 + 112 * (i - 1)
        s.rect(x, 230 - h, 76, h, BLUE if i < 5 else RED), s.text(x + 38, 222 - h, f'1 in {2 ** i}', size=15, weight='700', color=BLUE if i < 5 else RED)
        s.text(x + 38, 250, f'{i} bucket' + ('s' if i > 1 else ''), size=14)
    s.line(28, 230, 600, 230, INK, 2), s.text(310, 272, 'Chance of getting all of them right only by guessing', size=14, color=GREY, weight='600')
    s.save('phil-guess.svg', OUT)

    cycle('phil-kuhn', "Kuhn's cycle of science", [('Normal science', 'solving puzzles inside the paradigm'), ('Anomalies', 'strange results pile up'), ('Crisis', 'too many results do not fit'), ('Revolution', 'a new paradigm takes over')], W=640, H=360, bw=184, bh=82, middle='round and round, over many years')

    s = Svg(720, 320, 'The old picture with the Earth in the middle and the new one with the Sun in the middle')
    for cx, new in ((180, 0), (540, 1)):
        s.add(f'<circle cx="{cx}" cy="165" r="105" fill="none" stroke="{GREY}" stroke-width="1.6" stroke-dasharray="5 4"/>')
        s.add(f'<circle cx="{cx}" cy="165" r="62" fill="none" stroke="{GREY}" stroke-width="1.6" stroke-dasharray="5 4"/>')
        words(s, cx, 26, 'New: the Sun in the middle' if new else 'Old: the Earth in the middle', 330, 15.5, GREEN if new else RED, '700')
    s.circle(180, 165, 20, BLUE, INK), s.text(180, 202, 'Earth', size=14), s.circle(242, 165, 15, '#facc15', INK), s.text(242, 195, 'Sun', size=14)
    s.add(f'<circle cx="106" cy="91" r="24" fill="none" stroke="{RED}" stroke-width="2"/>'), s.circle(106, 67, 8, RED, INK)
    s.text(22, 60, 'planet', size=14, anchor='start'), words(s, 180, 298, 'small extra circles repair the picture', 330, 14, RED)
    s.circle(540, 165, 26, '#facc15', INK), s.text(540, 210, 'Sun', size=14), s.circle(602, 165, 11, BLUE, INK), s.text(602, 194, 'Earth', size=14)
    s.circle(466, 91, 9, RED, INK), s.text(454, 82, 'planet', size=14, anchor='end'), words(s, 540, 298, 'simple circles, no repairs', 330, 14, GREEN)
    s.save('phil-sun.svg', OUT)


# ------------------------------------------------------------------ 17 history
def hist():
    s = Svg(740, 200, 'Science, engineering and technology')
    for i, (h, t, c) in enumerate([('Science', '"Why does this happen?"|It finds out.', BLUE), ('Engineering', '"How can I build it?"|It makes.', ORANGE), ('Technology', '"I use it."|It is what was made.', GREEN)]):
        box(s, 14 + 252 * i, 40, 208, 120, t, c, 14.5, h)
        if i < 2:
            arrow(s, 226 + 252 * i, 84, 262 + 252 * i, 84, INK, 2.4), arrow(s, 262 + 252 * i, 116, 226 + 252 * i, 116, INK, 2.4)
    s.save('hist-three.svg', OUT)
    columns('hist-sort', 'Five things sorted', [('Science', BLUE, ['(a) Light can make electricity', '(d) Why bread rises']), ('Engineering', ORANGE, ['(b) Choosing and fixing panels for a clinic']), ('Technology', GREEN, ['(c) The solar panel', '(e) The pestle and mortar'])], rh=46)
    cycle('hist-wheel', 'Science, engineering and technology feed each other', [('Science', 'finds new facts'), ('Engineering', 'uses facts to design'), ('Technology', 'new tools, and scientists see more')], W=600, H=330, bw=190, bh=80, middle='')
    cycle('hist-phone', "The mobile phone's story", [('Science', 'Hertz finds radio waves, 1880s'), ('Engineering', 'machines are designed to send messages'), ('Technology', 'the radio, then the mobile phone'), ('Back to science', 'phones collect rain and earthquake data')], W=660, H=360, bw=200, bh=86, middle='one turn of the wheel')
    timeline('hist-timeline', 'From stone tools to AI', [('2 million years ago', 'stone tools', GREY), ('10 000 years ago', 'farming', GREEN), ('3500 BC', 'the wheel', ORANGE), ('2560 BC', 'Great Pyramid', ORANGE), ('about 300 BC', 'iron at Taruga', RED), ('9th century', 'Igbo-Ukwu bronze', RED), ('1440', 'printing press', PURPLE), ('1712', 'steam engine', BLUE), ('1870s', 'electricity', BLUE), ('1970s', 'computer chips', BLUE), ('Now', 'AI', BLUE)], W=860, note='The spaces are not to scale: the first two gaps cover almost all of the time.')

    s = Svg(640, 350, 'A clay furnace cut open')
    poly(s, [(230, 300), (260, 80), (290, 80), (278, 290), (362, 290), (350, 80), (380, 80), (410, 300)], CLAY)
    poly(s, [(279, 276), (289, 96), (351, 96), (361, 276)], '#fed7aa', HOT)
    for i in range(16):
        x, y = 296 + (i * 23) % 50, 110 + 10 * i
        s.circle(x, y, 6, '#1f2933' if i % 2 else '#9a3412')
    s.path('M 292 280 Q 320 254 350 280 Z', INK, 1.5, STONE)
    for d in (-1, 1):
        x = 320 + d * 78
        s.line(x, 262, x + d * 60, 270, CLAY, 15), arrow(s, x + d * 118, 277, x + d * 66, 270, BLUE, 3)
    arrow(s, 320, 40, 320, 88, INK, 3), words(s, 320, 24, 'iron ore and charcoal go in', 300, 15, INK, '700')
    s.text(92, 283, 'air', size=15, color=BLUE, weight='700', anchor='start'), s.text(538, 283, 'air', size=15, color=BLUE, weight='700')
    s.line(334, 272, 450, 210, GREY, 1.4), s.text(454, 212, 'a lump of iron', size=14.5, anchor='start', weight='600')
    s.line(240, 180, 190, 150, GREY, 1.4), s.text(186, 150, 'thick clay wall', size=14.5, anchor='end', weight='600'), s.text(320, 336, 'clay pipes carry the air to the fire', size=14, color=GREY, weight='600')
    s.save('hist-furnace.svg', OUT)

    s = Svg(760, 240, 'Four stages of lost-wax casting')
    head = lambda x, f, st=INK: s.path(f'M {x - 24} 160 L {x - 18} 138 Q {x - 38} 96 {x} 80 Q {x + 38} 96 {x + 18} 138 L {x + 24} 160 Z', st, 2, f)  # noqa: E731
    for i, t in enumerate(['1. Make it in wax', '2. Cover it with clay', '3. Heat: the wax runs out', '4. Pour in the bronze']):
        x = 95 + 190 * i
        if i:
            s.add(f'<rect x="{x - 58}" y="52" width="116" height="126" rx="26" fill="{CLAY}" stroke="{INK}" stroke-width="1.6"/>'), s.rect(x - 6, 50, 12, 36, '#fef3c7' if i < 2 else '#ffffff' if i == 2 else '#eab308')
        head(x, ['#fef3c7', '#fef3c7', '#ffffff', '#eab308'][i])
        if i == 2:
            s.rect(x - 5, 158, 10, 24, '#fef3c7'), [s.circle(x, 188 + 9 * j, 4, '#fde68a', INK) for j in range(2)]
        if i == 3:
            arrow(s, x, 22, x, 48, ORANGE, 3)
        words(s, x, 222, t, 184, 14, INK, '700')
        if i < 3:
            arrow(s, x + 72, 116, x + 114, 116, INK, 2.4)
    s.save('hist-lostwax.svg', OUT)

    s = Svg(640, 260, "Newton: one law for the fruit and the Moon")
    s.circle(180, 250, 90, '#93c5fd', INK), s.text(180, 215, 'Earth', size=16, weight='700')
    s.rect(100, 92, 9, 84, WOOD), s.circle(104, 80, 32, '#4d7c0f', INK), s.circle(150, 92, 9, RED, INK), arrow(s, 150, 106, 156, 146, RED, 3)
    s.path('M 380 252 Q 440 130 350 24', GREY, 1.8, dash='6 4'), s.circle(410, 128, 22, STONE, INK), s.text(446, 122, 'Moon', size=15, weight='700', anchor='start')
    arrow(s, 388, 140, 318, 182, RED, 3), words(s, 520, 200, 'The same pull acts on both.', 210, 15, RED, '700'), s.text(166, 90, 'fruit', size=14, anchor='start')
    s.save('hist-newton.svg', OUT)

    s = Svg(740, 260, 'Four industrial revolutions')
    for i, (h, t, c) in enumerate([('1st', 'steam, from about 1760', GREY), ('2nd', 'electricity, from about 1870', ORANGE), ('3rd', 'computers, from about 1970', BLUE), ('4th', 'AI and connected machines, now', PURPLE)]):
        s.rect(14 + 180 * i, 170 - 48 * i + 0, 172, 76 + 48 * i, TINT[c], c, 2), words(s, 100 + 180 * i, 192 - 48 * i, h, 150, 18, c, '700'), words(s, 100 + 180 * i, 222 - 48 * i, t, 156, 14)
    s.save('hist-four.svg', OUT)

    s = Svg(640, 220, 'One small engine does the work of 800 people')
    s.rect(50, 80, 120, 70, STONE, INK, 2), s.rect(70, 58, 80, 22, GREY, INK, 2), s.circle(172, 116, 20, '#94a3b8', INK), words(s, 110, 116, '60 000 W', 110, 16, INK, '700'), s.text(110, 180, 'one small car engine', size=14.5, weight='600')
    s.text(258, 124, '=', size=40, weight='700')
    for i in range(40):
        for j in range(20):
            s.circle(312 + 7.6 * i, 30 + 6.6 * j, 2.4, BLUE)
    s.text(462, 180, '800 people, at 75 W each (one dot is one person)', size=14, weight='600')
    s.save('hist-power.svg', OUT)

    s = Svg(720, 330, 'The branches of engineering grow like a tree')
    s.path('M 340 310 L 348 190 L 372 190 L 380 310 Z', INK, 1.5, WOOD)
    B = [(95, 190, 'Mechanical', 'steam', GREY), (120, 85, 'Electrical', 'electricity', ORANGE), (360, 40, 'Chemical', 'oil, factories', GREEN), (600, 85, 'Computer', 'the computer', BLUE), (625, 190, 'Systems', 'very big projects', PURPLE)]
    for x, y, h, t, c in B:
        s.path(f'M 360 210 Q {(x + 360) / 2} {y + 40} {x} {y + 10}', WOOD, 6)
    for x, y, h, t, c in B:
        box(s, x - 82, y - 26, 164, 58, t, c, 13.5, h)
    box(s, 295, 160, 130, 50, 'Civil', GREEN, 15.5), box(s, 270, 270, 180, 46, 'Military', RED, 15.5)
    s.save('hist-tree.svg', OUT)
    timeline('hist-nigeria', 'Engineering in modern Nigeria', [('1901', 'Lagos railway reaches Ibadan', GREY), ('1956', 'oil at Oloibiri', INK), ('1958', 'NSE founded', BLUE), ('1968', 'Kainji Dam opens', GREEN), ('1990', 'Third Mainland Bridge', ORANGE), ('2003', 'NigeriaSat-1 in space', PURPLE)], W=740, H=200)
    cycle('hist-loop', 'Every answer brings a new question', [('Need', 'a cooling gas that is not poisonous'), ('Answer', 'CFCs, used all over the world'), ('New problem', 'they destroy the ozone, 1974'), ('New answer', 'countries agree to stop, 1987')], W=640, H=350, bw=190, bh=84, middle='never finished')


# ------------------------------------------------------------------ 02 nation building
def nation():
    s = Svg(780, 330, 'A town built by many engineers')
    s.rect(10, 200, 760, 26, '#94a3b8')
    for x in range(20, 760, 40):
        s.line(x, 213, x + 20, 213, '#ffffff', 2)
    s.line(62, 200, 52, 120, INK, 4), s.line(88, 200, 98, 120, INK, 4), s.rect(42, 72, 66, 50, BLUE, INK, 1.5)
    s.path('M 190 200 L 204 60 L 218 200 M 180 84 L 228 84 M 184 108 L 224 108 M 196 150 L 212 150', INK, 2.6), s.path('M 180 84 Q 150 100 108 92 M 228 84 Q 290 120 330 130', ORANGE, 2)
    s.rect(310, 130, 90, 70, '#fde68a', INK, 1.5), poly(s, [(302, 130), (355, 96), (408, 130)], RED), s.rect(345, 160, 20, 40, WOOD, INK), s.text(385, 158, '+', size=26, color=RED, weight='700')
    s.path('M 490 200 L 500 56 L 510 200 M 494 140 L 506 140 M 492 168 L 508 168', INK, 2.6)
    for r in (12, 22, 32):
        s.path(f'M {500 - r} {56 - r * .5} A {r} {r} 0 0 1 {500 + r} {56 - r * .5}', PURPLE, 2.2)
    s.rect(640, 150, 124, 50, '#bbf7d0', INK, 1), [s.path(f'M {652 + 14 * i} 196 L {652 + 14 * i} 164 M {652 + 14 * i} 176 L {646 + 14 * i} 168 M {652 + 14 * i} 176 L {658 + 14 * i} 168', GREEN, 2.4) for i in range(8)]
    for x, h, t, c in ((78, 'Water', 'civil, chemical', BLUE), (208, 'Power', 'electrical, mechanical', ORANGE), (355, 'Clinic', 'biomedical, civil', RED), (500, 'Phones', 'communications, software', PURPLE), (690, 'Food', 'agricultural', GREEN)):
        box(s, x - 64 if x > 80 else 6, 244, 128, 74, t, c, 13.5, h)
    s.save('nation-town.svg', OUT)

    s = Svg(760, 230, 'Four Nigerian projects')
    for i, (h, t, c) in enumerate([('Kainji Dam', '1968|760 MW installed', BLUE), ('Third Mainland Bridge', '1990|11.8 km', ORANGE), ('Second Niger Bridge', '2023|1.6 km', GREEN), ('NigeriaSat-1', '2003|in space', PURPLE)]):
        x = 10 + 188 * i
        box(s, x, 118, 176, 98, t, c, 14, h)
        m = x + 88
        if i == 0:
            poly(s, [(m - 14, 104), (m - 6, 30), (m + 8, 30), (m + 22, 104)], STONE), s.rect(m - 74, 44, 66, 60, WATER), s.path(f'M {m + 10} 46 Q {m + 34} 60 {m + 38} 104', BLUE, 5)
        elif i in (1, 2):
            s.rect(m - 80, 92, 160, 14, WATER), s.rect(m - 80, 60, 160, 9, STONE, INK), [s.rect(m - 70 + d, 69, 7, 30, STONE, INK) for d in range(0, 150, 33 if i == 1 else 66)]
        else:
            s.rect(m - 14, 48, 28, 28, '#eab308', INK), s.rect(m - 60, 54, 42, 16, BLUE, INK), s.rect(m + 18, 54, 42, 16, BLUE, INK), s.path(f'M {m - 80} 108 Q {m} 84 {m + 80} 108', BLUE, 4)
    s.save('nation-projects.svg', OUT)
    chain('nation-chain', 'One road starts a chain of good things', ['a new road', 'yams reach the market', 'less food rots', 'farmers earn more', 'more children in school', 'shops open and pay tax'], h=70, note='Each link pulls the next one: the multiplier effect.')

    s = Svg(700, 190, 'Hours saved by the bridge')
    s.circle(95, 85, 58, '#ffffff', INK), s.path('M 95 85 L 95 27 A 58 58 0 0 1 95 143 Z', ORANGE, 1, TINT[ORANGE]), s.line(95, 85, 95, 40, INK, 3), s.line(95, 85, 95, 130, RED, 3), s.text(95, 172, 'half an hour', size=15, weight='700')
    s.text(196, 96, '×', size=34, weight='700'), [person(s, 240 + 34 * i, 136, .85, [BLUE, GREEN, PURPLE, ORANGE][i], i) for i in range(4)], s.text(292, 172, '40 000 people', size=15, weight='700')
    s.text(394, 96, '=', size=34, weight='700'), box(s, 424, 44, 260, 90, 'saved every day', GREEN, 15, '20 000 hours')
    s.save('nation-ex1.svg', OUT)
    bars('nation-ex2', 'Cost for each person', [('Village A', 6000, GREEN, '₦6000 a person'), ('Village B', 7000, ORANGE, '₦7000 a person')], left=110)

    s = Svg(640, 220, 'An invention and an innovation')

    def bulb(x, y, on):
        s.circle(x, y, 15, '#fde047' if on else '#e5e7eb', INK), s.rect(x - 6, y + 13, 12, 11, GREY, INK)
        if on:
            for i in range(8):
                a = math.pi * i / 4
                s.line(x + 20 * math.cos(a), y + 20 * math.sin(a), x + 29 * math.cos(a), y + 29 * math.sin(a), ORANGE, 2)
    s.rect(60, 80, 180, 92, WOOD, INK, 2), s.rect(72, 96, 156, 60, '#fef3c7', INK), bulb(150, 118, False), words(s, 150, 34, 'Invention: new, but in the drawer', 280, 15.5, ORANGE, '700')
    s.rect(350, 162, 270, 12, '#94a3b8'), [(s.line(x, 162, x, 90, INK, 3), bulb(x, 66, True)) for x in (400, 570)], [person(s, 450 + 34 * i, 162, .72, [BLUE, GREEN, PURPLE][i], i) for i in range(3)]
    words(s, 485, 24, 'Innovation: put to use', 280, 15.5, GREEN, '700'), words(s, 485, 200, 'now it helps people', 280, 14.5, GREY, '600'), words(s, 150, 200, 'nobody uses it yet', 280, 14.5, GREY, '600')
    s.save('nation-innovate.svg', OUT)

    s = Svg(600, 300, 'New or not, used or not')
    for i, (c, f) in enumerate(((ORANGE, 'new, not used:|INVENTION|(a) cassava battery'), (GREEN, 'new and used:|INNOVATION|(b) phone fares'), (GREY, 'not new, not used'), (GREY, 'not new, used:|NEITHER|(c) blue walls'))):
        box(s, 90 + 245 * (i % 2), 20 + 122 * (i // 2), 235, 112, f, c, 15)
    s.text(210, 284, 'not used by people', size=14.5, weight='700'), s.text(455, 284, 'used by people', size=14.5, weight='700'), words(s, 44, 76, 'new idea', 70, 14.5, INK, '700'), words(s, 44, 198, 'not new', 70, 14.5, INK, '700')
    s.save('nation-ex3.svg', OUT)

    s = Svg(600, 340, 'People, planet and money')
    for x, y, c, h, tx, ty in ((300, 118, BLUE, 'People|social', 300, 62), (230, 222, GREEN, 'Planet|environmental', 188, 252), (370, 222, ORANGE, 'Money|economic', 414, 252)):
        s.add(f'<circle cx="{x}" cy="{y}" r="104" fill="{c}" fill-opacity="0.25" stroke="{c}" stroke-width="2.4"/>'), words(s, tx, ty, h, 130, 15.5, INK, '700')
    words(s, 300, 186, 'sustain-|able', 76, 16, RED, '700')
    s.save('nation-pillars.svg', OUT)

    s = Svg(720, 220, 'Six of the Sustainable Development Goals')
    for i, (n, t, c) in enumerate([(6, 'Clean water and sanitation', BLUE), (7, 'Affordable and clean energy', ORANGE), (9, 'Industry, innovation and infrastructure', RED), (11, 'Sustainable cities and communities', PURPLE), (12, 'Responsible consumption and production', ORANGE), (13, 'Climate action', GREEN)]):
        x, y = 10 + 236 * (i % 3), 12 + 102 * (i // 3)
        s.rect(x, y, 228, 94, TINT[c], c, 2), s.rect(x, y, 56, 94, c), s.text(x + 28, y + 57, str(n), size=26, color='#ffffff', weight='700'), words(s, x + 141, y + 47, t, 160, 14.5, INK, '600')
    s.save('nation-goals.svg', OUT)

    s = Svg(640, 330, 'Total cost of a generator and of solar over five years')
    X, Y = lambda v: 80 + 104 * v, lambda m: 280 - 44 * m  # noqa: E731
    for i in range(6):
        s.line(X(i), 280, X(i), 30, '#e2e8f0'), s.text(X(i), 300, str(i), size=14), s.line(80, Y(i), 600, Y(i), '#e2e8f0'), s.text(70, Y(i) + 5, str(i), size=14, anchor='end')
    s.line(80, 280, 600, 280, INK, 2), s.line(80, 280, 80, 30, INK, 2)
    s.line(X(0), Y(.3), X(5), Y(.3 + 5 * .9855), RED, 3.4), s.line(X(0), Y(2.4), X(5), Y(2.4), GREEN, 3.4)
    t = 2.1 / .9855
    s.circle(X(t), Y(2.4), 7, INK), s.line(X(t), Y(2.4), X(t), 280, INK, 1.6, '5 4'), words(s, X(t) + 62, 240, '2.1 years', 110, 15, INK, '700')
    s.text(X(3.2), Y(4.25), 'generator', size=15, color=RED, weight='700', anchor='end'), s.text(X(4.5), Y(2.05), 'solar', size=15, color=GREEN, weight='700'), s.text(340, 322, 'years', size=14, weight='600'), s.text(90, 22, 'total cost, in millions of naira', size=14, weight='600', anchor='start')
    s.save('nation-ex4.svg', OUT)

    s = Svg(680, 260, 'Three stones under each pot')
    for cx, h, c, L in ((175, 'Generator', RED, (('People', 0), ('Planet', 0), ('Money', 1))), (505, 'Solar', GREEN, (('People', 1), ('Planet', 1), ('Money', 0)))):
        s.path(f'M {cx - 74} 62 Q {cx - 84} 146 {cx} 146 Q {cx + 84} 146 {cx + 74} 62 Z', INK, 2, '#475569'), words(s, cx, 100, h, 130, 17, '#ffffff', '700')
        for i, (t, ok) in enumerate(L):
            x = cx - 98 + 98 * i
            s.path(f'M {x - 40} 196 Q {x - 38} 148 {x} 148 Q {x + 38} 148 {x + 40} 196 Z', INK, 1.6, TINT[GREEN] if ok else TINT[RED]), s.text(x, 186, t, size=14, weight='600'), tick(s, x, 216, bool(ok))
    words(s, 175, 246, 'costly to run', 300, 14, GREY, '600'), words(s, 505, 246, 'high price on the first day', 300, 14, GREY, '600')
    s.save('nation-ex5.svg', OUT)

    s = Svg(700, 210, 'With and without maintenance')
    X = lambda v: 150 + 34 * v  # noqa: E731
    for y, yrs, c, t in ((60, 15, GREEN, 'small service every year'), (130, 3, RED, 'no service')):
        words(s, 76, y, t, 126, 14, c, '700'), s.rect(X(0), y - 14, 34 * yrs, 28, c)
    [s.circle(X(i), 60, 5, '#ffffff', INK) for i in range(1, 15)]
    s.text(X(3) + 12, 135, 'dead after 3 years', size=14.5, color=RED, weight='700', anchor='start'), [s.text(X(i), 182, str(i), size=13.5) for i in (0, 3, 6, 9, 12, 15)], s.line(X(0), 164, X(15), 164, INK, 1.6), s.text(X(7.5), 202, 'years after the borehole opened', size=14, color=GREY, weight='600')
    s.save('nation-maintain.svg', OUT)


# ------------------------------------------------------------------ 03 the profession
def prof():
    columns('prof-job', 'A job and a profession', [('A job needs', GREY, ['a skill']), ('A profession also needs', BLUE, ['long special training', 'a code of conduct', 'a register: who may practise', 'a duty to the public'])], W=620, rh=36)
    F = [('Engineer', 'designs, and takes the final responsibility', BLUE, '#ffffff'), ('Technologist', 'turns the design into methods', GREEN, '#22c55e'), ('Technician', 'installs, tests and measures', ORANGE, '#fb923c'), ('Craftsman', 'makes and repairs with skilled hands', PURPLE, '#facc15')]
    s = Svg(760, 240, 'The engineering family')
    for i, (h, t, c, hat) in enumerate(F):
        x = 95 + 190 * i
        person(s, x, 122, 1.0, c, i, hat), box(s, x - 88, 134, 176, 92, t, c, 14, h)
    s.save('prof-family.svg', OUT)

    s = Svg(720, 330, 'Who leads each part of the borehole')
    s.rect(200, 220, 320, 100, '#d6b98c'), s.rect(200, 280, 320, 40, WATER), s.line(200, 220, 520, 220, INK, 2), s.rect(286, 220, 14, 84, STONE, INK), s.rect(282, 284, 22, 20, RED, INK)
    s.path('M 293 220 L 293 196 L 430 196 L 430 60', BLUE, 5), [s.line(x, 220, x2, 118, INK, 4) for x, x2 in ((400, 408), (476, 468))], s.line(404, 170, 472, 170, INK, 3), s.rect(396, 60, 84, 58, BLUE, INK, 2)
    poly(s, [(216, 150), (276, 130), (276, 160), (216, 180)], '#1e3a8a'), s.line(246, 164, 246, 220, INK, 3), s.path('M 262 160 Q 276 190 288 214', RED, 2)
    for x, y, h, t, c, px, py in ((8, 14, '(a) Engineer', 'sizes of the pump and tank', BLUE, 396, 84), (8, 236, '(b) Technologist', 'drilling method and plan', GREEN, 286, 262), (532, 14, '(d) Craftsman', 'welding the stand', PURPLE, 470, 140), (532, 236, '(c) Technician', 'testing water and wiring', ORANGE, 304, 296)):
        s.line(x + (180 if x < 100 else 0), y + 38, px, py, c, 2), s.circle(px, py, 4, c), box(s, x, y, 180, 76, t, c, 13.5, h)
    s.save('prof-borehole.svg', OUT)
    timeline('prof-coren', 'How COREN grew', [('1970', 'Decree 55 creates the Council', BLUE), ('1992', 'Decree 27: the whole engineering family', GREEN), ('2004', 'Engineers Act, Cap. E11', ORANGE), ('2018', 'an amendment gives more power', PURPLE)], W=700, H=200)
    chain('prof-road', 'The road to Engr.', [('1', 'accredited degree'), ('2', 'NYSC'), ('3', 'four years of experience'), ('4', 'report on your work'), ('5', 'examination and interview'), ('6', 'registered: Engr.')], h=88, colors=[BLUE, BLUE, ORANGE, ORANGE, PURPLE, GREEN], note='You must also show 10 points of continued learning.')

    s = Svg(640, 170, 'Earliest year of registration')
    X = lambda y: 110 + 100 * (y - 2026)  # noqa: E731
    for y, n, k, c in ((30, 'Ada', 4, BLUE), (80, 'Bala', 2, GREEN)):
        s.text(96, y + 21, n, size=15, weight='700', anchor='end'), s.rect(X(2026), y, 100 * k, 30, c), s.text(X(2026) + 50 * k, y + 20, f'{k} years', size=14.5, color='#ffffff', weight='700'), s.text(X(2026 + k) + 8, y + 21, str(2026 + k), size=15, color=c, weight='700', anchor='start')
    s.line(X(2026), 126, X(2030) + 20, 126, INK, 1.6), [(s.line(X(v), 126, X(v), 132, INK, 1.4), s.text(X(v), 150, str(v), size=14)) for v in range(2026, 2031)]
    s.save('prof-years.svg', OUT)

    s = Svg(760, 280, 'Six grades of NSE membership')
    for i, (t, c) in enumerate([('Student', GREY), ('Graduate', BLUE), ('Associate', BLUE), ('Corporate|MNSE', GREEN), ('Fellow|FNSE', ORANGE), ('Honorary fellow', PURPLE)]):
        h = 60 + 28 * i
        s.rect(12 + 123 * i, 262 - h, 120, h, TINT[c], c, 2), words(s, 72 + 123 * i, 262 - h + 28, t, 112, 14.5, INK, '700')
    person(s, 72, 200, .9, BLUE, 1), words(s, 180, 30, 'You can start here today', 260, 15, BLUE, '700'), arrow(s, 100, 46, 82, 102, BLUE, 2.4)
    s.save('prof-grades.svg', OUT)

    s = Svg(680, 230, 'COREN is like the referee, and the NSE is like the players union')
    s.rect(8, 10, 326, 210, TINT[RED]), s.rect(346, 10, 326, 210, TINT[GREEN])
    person(s, 90, 160, 1.25, '#1f2933', 0, face='flat'), s.line(108, 86, 128, 50, SKINS[0], 7), s.rect(118, 26, 24, 32, RED, INK), s.rect(48, 96, 26, 34, '#ffffff', INK), s.text(61, 117, 'rules', size=9)
    words(s, 232, 90, 'COREN|the law and the red card', 170, 16, RED, '700'), words(s, 171, 198, 'protects the public', 300, 15, INK, '600')
    [person(s, 390 + 40 * i, 160, .95, GREEN, i) for i in range(4)], words(s, 596, 90, 'NSE|trains and speaks for members', 140, 16, GREEN, '700'), words(s, 509, 198, 'helps engineers', 300, 15, INK, '600')
    s.save('prof-ref.svg', OUT)

    s = Svg(720, 250, 'Which body to go to')
    L = [('(a) approve a new course', 0), ('(b) student meets engineers', 1), ('(c) bad design, wall fell', 0), ('(d) give a talk', 1)]
    for i, (t, b) in enumerate(L):
        y, c = 14 + 58 * i, (RED, GREEN)[b]
        box(s, 12, y, 290, 48, t, c, 14.5), arrow(s, 306, y + 24, 494, (72, 178)[b] + (i // 2) * 14 - 7, c, 2.4)
    box(s, 500, 36, 200, 72, 'the law', RED, 14.5, 'COREN'), box(s, 500, 142, 200, 72, 'the members', GREEN, 14.5, 'NSE')
    s.save('prof-which.svg', OUT)
    chain('prof-check', 'Three questions before you pay an engineer', [('1. The register', 'Is the name in it?'), ('2. The stamp', 'Does its number match the name?'), ('3. The drawing', 'Who signed it, and do they answer for it?')], h=90, colors=[BLUE, ORANGE, GREEN])


# ------------------------------------------------------------------ 04 competency
def skill():
    s = Svg(560, 270, 'A stool with three legs')
    for x1, x2, c, t in ((210, 160, BLUE, 'Knowledge'), (280, 280, GREEN, 'Skill'), (350, 400, ORANGE, 'Attitude')):
        s.line(x1, 80, x2, 216, c, 14), s.text(x2, 246, t, size=16, color=c, weight='700')
    s.add(f'<ellipse cx="280" cy="68" rx="120" ry="26" fill="{WOOD}" stroke="{INK}" stroke-width="2"/>'), s.text(280, 74, 'Competency', size=17, color='#ffffff', weight='700')
    words(s, 78, 120, 'you know it', 120, 14, BLUE), words(s, 326, 160, 'you|can|do it', 60, 14, GREEN), words(s, 474, 120, 'you do it with care', 130, 14, ORANGE)
    s.save('skill-stool.svg', OUT)

    s = Svg(640, 300, 'Three groups of skills')
    for x, c, h, t in ((112, BLUE, 'Technical', 'design|measure|test|materials'), (528, GREEN, 'Soft', 'listen|explain|lead|plan time')):
        s.circle(x, 150, 98, TINT[c], c), words(s, x, 92, h, 150, 17, c, '700'), words(s, x, 164, t, 150, 14.5)
    s.circle(320, 202, 92, TINT[PURPLE], PURPLE), words(s, 320, 180, 'Digital', 150, 17, PURPLE, '700'), words(s, 320, 230, 'spreadsheet|CAD, code, AI|staying safe', 150, 14.5)
    person(s, 320, 104, .98, ORANGE, 2, '#ffffff')
    s.save('skill-three.svg', OUT)

    s = Svg(640, 290, 'A 10 cubic metre tank beside a 1000 cubic metre tank')
    k = 22  # pixels in a metre
    a = 10 ** (1 / 3)
    s.line(20, 262, 620, 262, INK, 2), s.rect(120, 262 - a * k, a * k, a * k, BLUE, INK, 2), s.rect(300, 262 - 10 * k, 10 * k, 10 * k, TINT[BLUE], INK, 2), person(s, 90, 262, 1.7 * k / 92, ORANGE, 1), person(s, 285, 262, 1.7 * k / 92, ORANGE, 1)
    words(s, 144, 178, '10 m³|2.2 m on each side', 180, 15, GREEN, '700'), words(s, 410, 140, '1000 m³', 200, 20, RED, '700'), words(s, 410, 170, '10 m on each side', 200, 15, RED, '600'), s.text(320, 284, 'drawn to scale, with a person 1.7 m tall', size=13.5, color=GREY)
    s.save('skill-tank.svg', OUT)
    shown(a, '2.2')

    s = Svg(740, 300, 'One message, three listeners')
    box(s, 12, 112, 150, 76, 'carries 70% of its load', RED, 14, 'Weak beam')
    for i, (h, t, c) in enumerate([('Foreman: what to do', '"Stop work under B3. Put props now."', ORANGE), ('Head teacher: what it means', '"Keep children out of that block. More news by Friday."', BLUE), ('Senior engineer: the facts', '"B3 took 70% of design load. Testing three more tomorrow."', GREEN)]):
        y = 12 + 96 * i
        arrow(s, 166, 150, 232, y + 42, c, 2.6), person(s, 262, y + 82, .8, c, i, '#ffffff' if i != 1 else None), box(s, 296, y, 432, 84, t, c, 14.5, h)
    s.save('skill-message.svg', OUT)

    s = Svg(700, 230, 'A crowd and a team')
    s.rect(8, 40, 334, 160, '#bbf7d0'), s.rect(358, 40, 334, 160, '#bbf7d0')
    [person(s, 140 + 17 * i, 150 + (i % 3) * 14, .75, RED, i, face='sad') for i in range(7)], s.circle(262, 160, 7, '#ffffff', INK)
    for x, y, t in ((390, 130, 'goal'), (470, 100, 'defend'), (470, 178, 'defend'), (560, 130, 'pass'), (640, 140, 'score')):
        person(s, x, y, .62, BLUE, x), s.text(x, y + 15, t, size=13.5, weight='600')
    s.circle(596, 120, 6, '#ffffff', INK), words(s, 175, 22, 'A crowd: everybody chases the ball', 330, 15, RED, '700'), words(s, 525, 22, 'A team: everybody has a job', 330, 15, GREEN, '700'), s.text(175, 220, 'one job, done seven times', size=14, color=GREY), s.text(525, 220, 'one goal, five jobs', size=14, color=GREY)
    s.save('skill-team.svg', OUT)
    chain('skill-conflict', 'Four steps for a quarrel', [('1. Listen', 'to both sides, together'), ('2. Find the cause', 'nobody wrote down the jobs'), ('3. Agree', 'one sheet: who, what, when'), ('4. Check', 'after three days')], h=88)

    def matrix(name, title, cells, size=14.5):
        s = Svg(660, 330, title)
        for i, (h, t, c) in enumerate(cells):
            box(s, 110 + 272 * (i % 2), 40 + 142 * (i // 2), 262, 132, t, c, size, h)
        s.text(241, 28, 'Urgent', size=16, weight='700'), s.text(513, 28, 'Not urgent', size=16, weight='700'), words(s, 56, 106, 'Important', 100, 15.5, INK, '700'), words(s, 56, 248, 'Not important', 100, 15.5, INK, '700')
        s.save(name + '.svg', OUT)
    matrix('skill-matrix', 'The four squares', [('Do it now', 'a fire, a deadline tonight', RED), ('Plan a time', 'learning, exercise, maintenance', GREEN), ('Hand over, or keep it short', 'many calls and messages', ORANGE), ('Drop it', 'things that only eat time', GREY)])
    matrix('skill-evening', 'Five tasks in the four squares', [('Now', '(e) burning socket, first|(a) lab report, next', RED), ('Plan', '(b) learn the drawing program|Saturdays, 10 to 12', GREEN), ('Keep it short', '(c) the party call', ORANGE), ('Drop', '(d) funny videos', GREY)])

    s = Svg(620, 230, 'Checking the mass of a steel plate')
    poly(s, [(40, 140), (120, 80), (330, 80), (250, 140)], STONE), poly(s, [(40, 140), (250, 140), (250, 150), (40, 150)], '#94a3b8'), poly(s, [(250, 140), (330, 80), (330, 90), (250, 150)], '#64748b')
    s.text(145, 174, '2 m', size=15, weight='700'), s.text(306, 128, '1 m', size=15, weight='700', anchor='start'), s.line(38, 146, 26, 176, GREY, 1.4), s.text(24, 194, '5 mm thick', size=15, weight='700', anchor='start')
    box(s, 400, 30, 200, 66, 'the computer said', RED, 14, '785 kg'), box(s, 400, 124, 200, 66, 'the check says', GREEN, 14, '78.5 kg'), tick(s, 380, 62, False), tick(s, 380, 156)
    s.save('skill-plate.svg', OUT)

    s = Svg(600, 190, 'The gap between need and have')
    for i in range(1, 6):
        s.line(130 + 80 * i, 24, 130 + 80 * i, 138, '#e2e8f0', 1.4), s.text(130 + 80 * i, 158, str(i), size=14)
    s.text(118, 52, 'need', size=15.5, weight='700', anchor='end'), s.rect(130, 32, 320, 32, BLUE), s.text(118, 112, 'have', size=15.5, weight='700', anchor='end'), s.rect(130, 92, 80, 32, ORANGE)
    s.rect(210, 92, 240, 32, TINT[RED], RED, 1.6), s.text(330, 113, 'the gap: 4 − 1 = 3', size=15, color=RED, weight='700'), s.text(330, 180, 'level', size=14, color=GREY)
    s.save('skill-gap.svg', OUT)
    bars('skill-tolu', "Tolu's four priorities", [('CAD', 15, RED), ('Spreadsheets', 8, ORANGE), ('Report writing', 4, BLUE), ('Public speaking', 4, BLUE)], left=150)
    chain('skill-star', 'STAR, with an example', [('Situation', 'The hostel pump stopped in exam week.'), ('Task', 'I had to get water back in one day.'), ('Action', 'I tested the switch, and found and changed a burnt wire.'), ('Result', '200 students had water after 3 hours.')], h=116)


if __name__ == '__main__':
    intro(), phil(), hist(), nation(), prof(), skill()
    print('GET 101 lessons: every number checked')
