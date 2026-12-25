"""Check every truth table, syllogism, number and mark in the three GST 102 mock exams, then draw their pictures.

    python3 scripts/diagrams/gst102_mocks.py

Run from the vault root. Papers: old-unilag-systems-engineering/100l/gst-102-mock-exam-1.md to -3.md. Output: gst102-*.svg in
engineers-in-society/images; the other pictures come from philosophy_logic.py and engineers_society.py.
"""
import itertools
import math
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ssg141_mocks as base  # noqa: E402
from lab_100 import near  # noqa: E402
from philosophy_logic import rules, valid, venn  # noqa: E402
from society_kit import BLUE, GREEN, GREY, INK, ORANGE, OUT, PURPLE, RED, TINT, Svg, arrow, bars, box, person, tick, words  # noqa: E402
from ssg141_mocks import has  # noqa: E402

E, D = 'engineers-in-society/', 'mathematics/02-discrete-math/'
TOPICS = tuple(E + n for n in ('18-', '01-', '06-', '07-', '08-', '09-', '10-')) + (D + '02-', D + '03-')
paper = lambda n: base.paper(n, 'gst-102', TOPICS)  # noqa: E731
STONE, WOOD = '#cbd5e1', '#a16207'
imp = lambda p, q: (not p) or q  # noqa: E731


def table(p, *cols):
    """Each row of the printed table must be T/F for p, q and then the columns, worked out here."""
    rows = re.findall(r'^\| ([TF*| ]+) \|$', p.split('<details>')[1], re.M)
    got = [[c.strip(' *') for c in r.split('|')] for r in rows]
    want = [['T' if v else 'F' for v in (a, b, *(f(a, b) for f in cols))] for a, b in itertools.product((True, False), repeat=2)]
    assert got == want, (got, want)
    base.FOUND += 4 * len(cols)


def lamp(s, x, y, on, r=15):
    s.circle(x, y, r, '#fde047' if on else '#e5e7eb', INK), s.rect(x - 6, y + r - 2, 12, 11, GREY, INK)


def m1():
    p = paper(1)
    has(p['1a'], 'Metaphysics', 'Epistemology', 'Ethics'), table(p['2a'], imp), has(p['2a'], 'Modus ponens', 'Affirming the consequent')
    assert all(q for a, q in itertools.product((0, 1), repeat=2) if imp(a, q) and a) and not all(a for a, q in itertools.product((0, 1), repeat=2) if imp(a, q) and q)
    has(p['2b'], 'valid', 'weak'), has(p['3a'], 'Valid'), has(p['3b'], 'Invalid', 'All who wear this badge are soldiers')
    venn('gst102-m1-whales', 'E MP', 'A SM', 'E SP', {'S': 'in this bay', 'P': 'fish', 'M': 'whales'}, 'Valid|All that S and P share is shaded.', 'No whales are fish', 'All in this bay are whales')
    venn('gst102-m1-uniform', 'A PM', 'A SM', 'A SP', {'S': 'soldiers', 'P': 'dictators', 'M': 'like uniforms'}, 'Invalid|S has an open part outside P.', 'All dictators like uniforms', 'All soldiers like uniforms')
    assert rules('A PM', 'A SM', 'A SP') == [1]
    has(p['4a'], 'Against the person', 'False cause', 'False dilemma', 'Hasty generalisation'), has(p['4b'], 'Non-contradiction', 'Excluded middle'), near(6 / 2, 3), near(6 - 2, 4), near(1000 - 6, 994), has(p['5b'], 3, '4 in 1000'), has(p['6b'], 'unjust', 'veil of ignorance')
    s = Svg(660, 210, 'Two ways to wet a pitch')
    s.add(f'<ellipse cx="110" cy="50" rx="66" ry="26" fill="#94a3b8" stroke="{INK}"/>'), [s.line(66 + 22 * i, 80, 58 + 22 * i, 106, BLUE, 3) for i in range(5)], person(s, 470, 128, .9, ORANGE, 1), s.path('M 484 82 Q 520 70 560 112', GREEN, 6), [s.line(562 + 8 * i, 114 + 4 * i, 572 + 10 * i, 128 + 3 * i, BLUE, 2.4) for i in range(4)]
    s.rect(180, 134, 270, 50, '#4ade80', INK, 1.6), s.text(315, 165, 'a wet pitch', size=17, weight='700'), arrow(s, 120, 118, 174, 150, INK, 3), arrow(s, 520, 140, 456, 156, INK, 3), s.text(110, 200, 'rain', size=16, color=BLUE, weight='700'), s.text(540, 200, 'or a hose, with no rain', size=16, color=ORANGE, weight='700'), s.save('gst102-m1-pitch.svg', OUT)
    s = Svg(560, 240, 'Two new umbrellas')
    for x, c in ((140, BLUE), (420, GREEN)):
        s.path(f'M {x - 80} 90 A 80 66 0 0 1 {x + 80} 90 Q {x + 60} 76 {x + 40} 90 Q {x + 20} 76 {x} 90 Q {x - 20} 76 {x - 40} 90 Q {x - 60} 76 {x - 80} 90 Z', INK, 2, c)
    s.path('M 140 84 L 140 168 q 0 18 18 18 q 14 0 14 -14', INK, 5), lamp(s, 140, 122, True, 12), person(s, 420, 186, 1.05, ORANGE, 1), s.text(140, 222, 'Combine: with a lamp', size=16, color=BLUE, weight='700'), s.text(420, 222, 'Eliminate: no handle', size=16, color=GREEN, weight='700'), s.save('gst102-m1-umbrella.svg', OUT)
    bars('gst102-m1-rash', 'Rashes in 1000 people', [('without fish', 2, GREEN, '2 in 1000'), ('with fish', 6, RED, '6 in 1000')], left=120)


def m2():
    p = paper(2)
    near(.5 ** 4, 1 / 16), has(p['1b'], '1/16'), table(p['2a'], lambda a, b: not b, lambda a, b: not a, imp, lambda a, b: imp(not b, not a)), has(p['2a'], 'Modus tollens', 'Invalid')
    assert all(not a for a, b in itertools.product((0, 1), repeat=2) if imp(a, b) and not b) and not all(not b for a, b in itertools.product((0, 1), repeat=2) if imp(a, b) and not a)
    prime = lambda n: n > 1 and all(n % k for k in range(2, int(n ** .5) + 1))  # noqa: E731
    assert all(map(prime, (3, 13, 23, 43, 53, 73))) and not prime(33) and not prime(63) and 3 * 11 == 33
    has(p['2b'], 33, 'Induction'), has(p['3a'], 'Valid')
    venn('gst102-m2-choir', 'A MP', 'I SM', 'I SP', {'S': 'nurses', 'P': 'read music', 'M': 'choir'}, 'Valid|The cross is in S and in P.', 'All in the choir read music', 'Some nurses are in the choir')
    T = [('(a) lazy, poets, rich', ('E MP', 'E SM', 'E SP')), ('(b) snakes, dogs, bite', ('A MP', 'E SM', 'E SP')), ('(c) robots, machines', ('E MP', 'A SM', 'E SP'))]
    assert [rules(*t) for _, t in T] == [[3], [2], []] and [valid(*t) for _, t in T] == [False, False, True]
    s = Svg(660, 270, 'Three arguments against the five rules')
    s.rect(230, 14, 330, 34, INK), [s.text(263 + 66 * i, 37, f'rule {i + 1}', size=14, color='#ffffff', weight='700') for i in range(5)]
    for j, (t, a) in enumerate(T):
        y, ok = 60 + 66 * j, valid(*a)
        s.text(220, y + 32, t, size=15, weight='600', anchor='end'), s.text(570, y + 33, 'valid' if ok else 'invalid', size=15.5, color=GREEN if ok else RED, weight='700', anchor='start')
        for i in range(5):
            s.rect(230 + 66 * i, y, 66, 56, '#ffffff', STONE), tick(s, 263 + 66 * i, y + 28, i + 1 not in rules(*a))
    s.save('gst102-m2-rules.svg', OUT)
    has(p['4a'], 'Straw man', 'Red herring', 'Appeal to ignorance'), has(p['4b'], 'composition', 'division', 'begging the question')
    f = lambda a, b, c: 4 * a + 5 * b + c  # noqa: E731
    assert (f(5, 2, 4), f(4, 4, 3), f(2, 2, 5)) == (34, 39, 23)
    has(p['5b'], 34, 39, 23, 'free lessons', 'Confirmation bias')
    bars('gst102-m2-club', 'Scores of three projects', [('free lessons', 39, GREEN), ('trees', 34, BLUE), ('football cup', 23, ORANGE)], left=120)
    s = Svg(640, 120, 'The same thing said from both ends')
    box(s, 10, 24, 270, 70, 'If I study, I pass', BLUE, 17), s.text(320, 72, '=', size=38, weight='700'), box(s, 360, 24, 270, 70, 'If I do not pass, I did not study', GREEN, 16), s.save('gst102-m2-contra.svg', OUT)
    s = Svg(660, 130, 'Six numbers that agree and one that does not')
    for i, n in enumerate((3, 13, 23, 43, 53, 73, 33)):
        c = GREEN if prime(n) else RED
        s.rect(12 + 92 * i, 14, 80, 96, TINT[c], c, 2), s.text(52 + 92 * i, 52, str(n), size=22, weight='700'), tick(s, 52 + 92 * i, 84, prime(n), 1.2)
    s.save('gst102-m2-primes.svg', OUT)
    s = Svg(700, 270, 'From an empty library to its cause')
    for i, t in enumerate(('The library is empty', 'Students leave at six', 'It is dark, with no light', 'The generator is off', 'No money was planned for fuel')):
        box(s, 10 + 90 * i, 10 + 52 * i, 280, 42, t, RED if i == 0 else GREEN if i == 4 else BLUE, 15.5)
        if i < 4:
            s.text(322 + 90 * i, 42 + 52 * i, 'why?', size=15, color=ORANGE, weight='700')
    s.save('gst102-m2-library.svg', OUT)
    s = Svg(700, 120, 'Patience between two vices')
    s.rect(60, 52, 580, 18, TINT[RED], RED, 1.4), s.rect(280, 52, 140, 18, '#86efac', GREEN, 1.6), s.text(130, 42, 'never angry', size=16, color=RED, weight='700'), s.text(350, 42, 'patience', size=16.5, color=GREEN, weight='700'), s.text(570, 42, 'rage', size=16, color=RED, weight='700'), s.text(130, 96, 'too little', size=15), s.text(570, 96, 'too much', size=15), s.save('gst102-m2-anger.svg', OUT)


def m3():
    p = paper(3)
    has(p['1a'], 'justified true belief'), table(p['2a'], lambda a, b: a and b, lambda a, b: a or b), has(p['2a'], 'Disjunctive syllogism')
    assert all((not (a or b)) == ((not a) and (not b)) for a, b in itertools.product((0, 1), repeat=2))
    has(p['2b'], 'Inference to the best explanation'), has(p['3a'], 'Valid', 'E', 'I', 'O'), has(p['3b'], 'Invalid')
    venn('gst102-m3-battery', 'E MP', 'I SM', 'O SP', {'S': 'in this shop', 'P': 'last long', 'M': 'cheap ones'}, 'Valid|The cross is in S and outside P.', 'No cheap ones last long', 'Some in this shop are cheap')
    assert not valid('I MP', 'I SM', 'I SP') and not valid('I PM', 'I SM', 'I SP')
    has(p['4a'], 'Begging the question', 'Appeal to the wrong authority', 'Appeal to emotion', 'Appeal to popularity'), has(p['4b'], 'false cause'), near((8 - 4) / 8 * 100, 50), has(p['5b'], r'50\%', 'sunk cost', r'4 \text{ in } 1\,000\,000'), has(p['6b'], 'bad faith')
    s = Svg(700, 210, 'Two switches and two lamps')
    for i, (a, b) in enumerate(itertools.product((1, 0), repeat=2)):
        x = 88 + 175 * i
        s.rect(x - 80, 8, 160, 192, '#f8fafc', STONE, 1.6)
        for d, v, n in ((-34, a, 'p'), (34, b, 'q')):
            s.rect(x + d - 13, 22, 26, 44, '#ffffff', INK, 1.6), s.rect(x + d - 9, 26 if v else 46, 18, 16, GREEN if v else GREY), s.text(x + d, 84, f'{n} {"on" if v else "off"}', size=14)
        for d, v, n in ((-34, a and b, 'both'), (34, a or b, 'either')):
            lamp(s, x + d, 122, bool(v), 18), s.text(x + d, 172, n, size=14), s.text(x + d, 190, 'on' if v else 'off', size=14, weight='700')
    s.save('gst102-m3-lamps.svg', OUT)
    s = Svg(660, 180, "Sade's light in standard form")
    for y, t, n, c in ((10, "Sade's light is on", 'premise', BLUE), (58, 'When it is on, she is usually at home', 'hidden premise', ORANGE), (124, 'Sade is at home', 'conclusion', GREEN)):
        box(s, 10, y, 440, 40, t, c, 16, dash='6 4' if c == ORANGE else None), s.text(466, y + 26, n, size=15.5, color=c, weight='700', anchor='start')
    s.line(10, 111, 450, 111, INK, 3), s.save('gst102-m3-sade.svg', OUT)
    s = Svg(660, 210, 'A large village explains both')
    box(s, 220, 8, 220, 52, 'a large village', ORANGE, 17), box(s, 40, 86, 200, 44, 'more roofs', BLUE, 16), box(s, 420, 86, 200, 44, 'more families', GREEN, 16), box(s, 40, 156, 200, 44, 'more storks', BLUE, 16), box(s, 420, 156, 200, 44, 'more babies', GREEN, 16)
    arrow(s, 270, 62, 180, 84, INK, 3), arrow(s, 390, 62, 480, 84, INK, 3), arrow(s, 140, 132, 140, 154, INK, 3), arrow(s, 520, 132, 520, 154, INK, 3), s.line(250, 178, 410, 178, RED, 3, '7 5'), tick(s, 330, 178, False, 1.4), s.save('gst102-m3-storks.svg', OUT)

    def tyre(x, y, r=34):
        s.add(f'<circle cx="{x}" cy="{y}" r="{r}" fill="none" stroke="#1f2933" stroke-width="{r * .42:.0f}"/>'), s.add(f'<circle cx="{x}" cy="{y}" r="{r}" fill="none" stroke="#94a3b8" stroke-width="2" stroke-dasharray="5 5"/>')
    s = Svg(720, 220, 'Four uses for an old tyre')
    s.line(30, 20, 160, 20, WOOD, 8), s.line(95, 20, 95, 76, '#a16207', 3), tyre(95, 116)
    s.rect(215, 134, 110, 36, '#1f2933', INK), s.rect(223, 128, 94, 10, '#78350f'), [(s.line(x, 128, x, 92, GREEN, 4), s.circle(x, 86, 10, c, INK)) for x, c in ((244, RED), (270, '#facc15'), (296, PURPLE))]
    for x in (410, 470):
        s.add(f'<ellipse cx="{x}" cy="122" rx="22" ry="48" fill="#1f2933" stroke="{INK}"/>'), s.path(f'M {x - 20} 104 L {x} 84 L {x + 20} 104', ORANGE, 6)
    s.path('M 700 60 L 700 172 L 640 172 L 640 60 Z', INK, 1, '#a16207'), [s.add(f'<rect x="{570 + 10 * j}" y="{146 - 28 * j}" width="70" height="26" rx="10" fill="#1f2933" stroke="#94a3b8"/>') for j in range(4)]
    [s.text(x, 206, t, size=16, weight='700') for x, t in ((95, 'a swing'), (270, 'a flower pot'), (440, 'sandals'), (630, 'a wall for soil'))], s.save('gst102-m3-tyre.svg', OUT)
    bars('gst102-m3-brakes', 'Accidents in a million trips', [('before', 8, RED, '8 in a million'), ('after', 4, GREEN, '4 in a million')], left=80)


if __name__ == '__main__':
    m1(), m2(), m3()
    print(f'GST 102 mocks: marks add up, {base.FOUND} answers found, every topic in every paper')
