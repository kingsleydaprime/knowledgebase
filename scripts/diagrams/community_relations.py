"""Check the numbers in engineers-in-society lesson 05 (community relations), then draw its pictures.

    python3 scripts/diagrams/community_relations.py

Run from the vault root. Output: engineers-in-society/images/comm-*.svg.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lab_100 import near  # noqa: E402
from society_kit import BLUE, GREEN, GREY, INK, ORANGE, OUT, PURPLE, RED, TINT, Svg, arrow, bars, box, chain, columns, person, tick, words  # noqa: E402

lines = lambda n: n * (n - 1) // 2  # noqa: E731

near(850000 * 6, 5.1e6), near(5.1e6 - 1.8e6, 3.3e6)
near(.03 * 40, 1.2), near(.75 * 1.2, .9), near(.2 * 1200, 240), near(.05 * 1200, 60), near(900 + 240 + 60, 1200)
near(2.4e6 + 3 * 850000, 4.95e6), near(6e6 - 4.95e6, 1.05e6), near(3 * 850000, 2.55e6)
assert (lines(5), lines(12), lines(8)) == (10, 66, 28)
near(.03 * 25000, 750), near(900000 * 4 - 1.1e6, 2.5e6), near(700000 + 2 * 600000, 1.9e6)


def split(name, title, parts, k, note, W=760):
    """One bar cut into parts. parts: (value, colour, heading, text); k = pixels for one unit."""
    s, x = Svg(W, 176, title), 20
    for v, c, h, t in parts:
        s.rect(x, 20, v * k, 56, c, '#ffffff', 2)
        words(s, max(x + v * k / 2, 60), 102, h, max(v * k, 110), 15, c, '700')
        words(s, max(x + v * k / 2, 60), 126, t, max(v * k + 10, 118), 14)
        x += v * k
    words(s, W / 2, 158, note, W - 30, 14, GREY, '600')
    s.save(name + '.svg', OUT)


def lesson():
    s = Svg(760, 380, 'The host community of a road')
    s.path('M 0 214 L 760 190 L 760 240 L 0 264 Z', INK, 1.5, '#94a3b8')
    for x in range(20, 560, 60):
        s.line(x, 239 - x * .032, x + 30, 238 - x * .032, '#ffffff', 3)
    s.text(670, 224, 'the new road', size=15, weight='700', color='#ffffff')
    G = [(16, 14, 'Leaders', 'chiefs, councillor', PURPLE), (268, 14, 'Market traders', 'their stalls are on the road', RED), (520, 14, 'Farmers', 'some lose land', GREEN), (16, 276, 'Young people', '"Are there jobs?"', BLUE), (268, 276, 'School and clinic', 'dust, noise, crossing', ORANGE), (520, 276, 'The quiet ones', 'tenants, widows, herders', GREY)]
    for i, (x, y, h, t, c) in enumerate(G):
        box(s, x + 58, y, 168, 88, t, c, 14, h, dash='6 4' if c == GREY else None)
        person(s, x + 26, y + 86, .85, c, i, face='sad' if c in (RED, GREY) else 'smile')
    s.save('comm-town.svg', OUT)

    columns('comm-trade', 'What a town can get and lose', [('The town can get', GREEN, ['jobs during the work', 'a faster trip to the hospital', 'better prices for the farms', 'a drain that stops the flood']), ('The town can lose', RED, ['market stalls and customers', 'farmland and trees', 'quiet and clean air', 'a safe place to cross'])], note='Count who gains and who loses, not only how much')
    bars('comm-blockade', 'Blockade against talking', [('Blockade, 6 days', 5.1e6, RED, '₦5,100,000'), ('Talking first', 1.8e6, GREEN, '₦1,800,000')], left=150, W=700)
    chain('comm-steps', 'Five steps with a community', [('1. Find out', 'who lives and leads here'), ('2. Meet', 'before the design is final'), ('3. Listen', 'write it, read it back'), ('4. Agree', 'in writing, with dates'), ('5. Report', 'do it, and tell them')], h=100, W=780)

    s = Svg(760, 330, 'Five levels of say')
    for i, (h, t, c) in enumerate([('Inform', 'we will tell you', GREY), ('Consult', 'tell us what you think', BLUE), ('Involve', 'work on it with us', GREEN), ('Collaborate', 'we choose together', ORANGE), ('Empower', 'you decide', RED)]):
        x, top = 16 + 146 * i, 222 - 44 * i
        s.rect(x, top, 146, 310 - top, TINT[c], c, 1.8), words(s, x + 73, top + 22, h, 138, 16, c, '700'), words(s, x + 73, top + 54, t, 128, 14)
    arrow(s, 60, 170, 470, 46, INK, 2.6), words(s, 190, 74, "the people's power grows", 250, 15, INK, '700')
    s.save('comm-ladder.svg', OUT)

    chain('comm-grievance', 'Five steps for a complaint', [('1. Receive', 'write it in the book'), ('2. Reply', 'within 2 days'), ('3. Look', 'go to the place'), ('4. Fix', 'wet the road, slow down'), ('5. Close', 'when they say it is better')], h=96, W=780)
    split('comm-trust', 'How the trust is shared', [(900, GREEN, '₦900m', '75%: build'), (240, BLUE, '₦240m', '20%: save'), (60, ORANGE, '₦60m', '5%: run it')], .575, 'the whole trust: ₦1,200 million, which is 3% of ₦40 billion')

    s = Svg(760, 230, 'How a message travels')
    person(s, 60, 150, 1.1, BLUE), person(s, 700, 150, 1.1, GREEN, 1)
    s.text(60, 176, 'sender', size=15, weight='700'), s.text(700, 176, 'receiver', size=15, weight='700')
    arrow(s, 96, 90, 262, 90, INK, 3), box(s, 268, 58, 224, 64, 'letter, meeting, radio, phone', BLUE, 14, 'channel'), arrow(s, 498, 90, 664, 90, INK, 3)
    s.text(178, 78, 'message', size=15, weight='700'), s.text(582, 78, 'message', size=15, weight='700')
    s.path('M 330 6 L 350 22 L 338 26 L 360 48', RED, 3.5), s.text(380, 32, 'noise: a hard word, a loud engine', size=14.5, color=RED, weight='600', anchor='start')
    s.path('M 664 140 Q 380 236 104 146', GREEN, 2.6, dash='7 5'), arrow(s, 116, 151, 98, 143, GREEN, 2.6), s.text(380, 212, 'feedback: "So you mean that…"', size=15, color=GREEN, weight='700')
    s.save('comm-message.svg', OUT)

    s = Svg(700, 320, 'Lines of communication in two teams')
    for cx, n, c in ((175, 5, BLUE), (525, 12, RED)):
        P = [(cx + 112 * math.sin(2 * math.pi * i / n), 134 - 112 * math.cos(2 * math.pi * i / n)) for i in range(n)]
        k = 0
        for i in range(n):
            for j in range(i):
                s.line(*P[i], *P[j], c, 1.4)
                k += 1
        [s.circle(x, y, 11, '#ffffff', INK) for x, y in P]
        assert k == lines(n)
        s.text(cx, 282, f'{n} people', size=16, weight='700'), s.text(cx, 304, f'{k} lines', size=16, color=c, weight='700')
    s.save('comm-lines.svg', OUT)

    s = Svg(780, 170, 'Where the foremen are stuck')
    for i, (h, t, ok) in enumerate([('Awareness', 'they know why', 1), ('Desire', 'they hate wet paper', 1), ('Knowledge', 'they had the lesson', 1), ('Ability', 'not yet on site', 0), ('Reinforcement', 'not reached', None)]):
        x, c = 10 + 154 * i, {1: GREEN, 0: RED, None: GREY}[ok]
        box(s, x, 16, 136, 88, t, c, 14, h, dash='6 4' if ok is None else None)
        if i < 4:
            arrow(s, x + 137, 60, x + 152, 60, INK, 2)
        if ok is not None:
            tick(s, x + 68, 128, bool(ok), 1.1)
    s.text(10 + 154 * 3 + 68, 160, 'start the repair here', size=14.5, color=RED, weight='700')
    s.save('comm-adkar.svg', OUT)

    chain('comm-change', 'The gate for every change', [('1. Write', 'a change request'), ('2. Effect', 'cost, time, quality, safety'), ('3. Decide', 'yes or no, by the right person'), ('4. Update', 'budget, dates, drawings'), ('5. Tell', 'everybody it touches')], h=100, W=780)
    split('comm-bridge', 'Where the money for surprises goes', [(2.4, BLUE, '₦2,400,000', 'the bridge'), (2.55, RED, '₦2,550,000', '3 more days'), (1.05, GREEN, '₦1,050,000', 'left')], 120, 'money for surprises: ₦6,000,000')


if __name__ == '__main__':
    lesson()
    print('community relations: every number checked')
