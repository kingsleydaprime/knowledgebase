"""Check the logic and the numbers in engineers-in-society lessons 18, 06, 07, 08, 09 and 10 (GST 102), then draw their pictures.

    python3 scripts/diagrams/philosophy_logic.py

Run from the vault root. A syllogism is tested by trying all 256 ways in which the 8 parts of a three-circle diagram can be
empty or not; the five rules are tested against that for all 256 forms. Output: engineers-in-society/images/what-*, arg-*,
syl-*, fal-*, think-*, life-*.svg.
"""
import itertools
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lab_100 import near  # noqa: E402
from society_kit import BLUE, GREEN, GREY, INK, ORANGE, OUT, PURPLE, RED, TINT, Svg, arrow, bars, box, chain, columns, cycle, person, tick, words  # noqa: E402

WOOD, STONE, WATER, GOLD = '#a16207', '#cbd5e1', '#60a5fa', '#eab308'

# ------------------------------------------------------------------ the logic
PARTS = list(itertools.product((0, 1), repeat=3))    # each part of the diagram: in S?, in P?, in M?
WORLDS = [dict(zip(PARTS, w)) for w in itertools.product((0, 1), repeat=8)]


def holds(world, kind, x, y):
    """kind A/E/I/O said of the terms x and y (letters in 'SPM')."""
    i, j = 'SPM'.index(x), 'SPM'.index(y)
    both = any(v for p, v in world.items() if p[i] and p[j])
    out = any(v for p, v in world.items() if p[i] and not p[j])
    return {'A': not out, 'E': not both, 'I': both, 'O': out}[kind]


def valid(p1, p2, c):
    """Each statement is like 'A MP' (All M are P)."""
    f = lambda w, st: holds(w, st[0], st[2], st[3])  # noqa: E731
    return all(f(w, c) for w in WORLDS if f(w, p1) and f(w, p2))


def dist(st, t):
    k, x, y = st[0], st[2], st[3]
    return (t == x and k in 'AE') or (t == y and k in 'EO')


def rules(p1, p2, c):
    """The five rules of the lesson; returns the numbers of the rules that are broken."""
    neg = lambda st: st[0] in 'EO'  # noqa: E731
    bad = []
    if not (dist(p1, 'M') or dist(p2, 'M')):
        bad.append(1)
    if any(dist(c, t) and not (dist(p1, t) or dist(p2, t)) for t in 'SP'):
        bad.append(2)
    if neg(p1) and neg(p2):
        bad.append(3)
    if (neg(p1) or neg(p2)) != neg(c):
        bad.append(4)
    if p1[0] in 'AE' and p2[0] in 'AE' and c[0] in 'IO':
        bad.append(5)
    return bad


def logic():
    n = 0
    for a, b, c in itertools.product('AEIO', repeat=3):
        for x, y in itertools.product(('MP', 'PM'), ('SM', 'MS')):
            t = (f'{a} {x}', f'{b} {y}', f'{c} SP')
            assert valid(*t) == (not rules(*t)), t
            n += valid(*t)
    assert n == 15, n
    V, X = [], []
    V += [('A MP', 'A SM', 'A SP'), ('E MP', 'A SM', 'E SP'), ('A MP', 'I SM', 'I SP')]        # 07: examples 1, 3, 4, 5(c) and the quizzes; 06: buses, copper, fish
    X += [('A PM', 'A SM', 'A SP'), ('I SM', 'I MP', 'I SP'), ('E SM', 'E MP', 'E SP'), ('A MP', 'E SM', 'E SP')]   # thieves, singers, 5(a), 5(b)
    X += [('A SM', 'I MP', 'I SP')]                                                            # soldiers
    for t in V:
        assert valid(*t) and not rules(*t), t
    for t in X:
        assert not valid(*t), t
    assert rules('E SM', 'E MP', 'E SP') == [3] and rules('A MP', 'E SM', 'E SP') == [2] and rules('A PM', 'A SM', 'A SP') == [1]
    # if and or: chain, cross out, and the two broken "if" shapes, by truth table
    T = list(itertools.product((0, 1), repeat=3))
    imp = lambda p, q: (not p) or q  # noqa: E731
    assert all(imp(p, r) for p, q, r in T if imp(p, q) and imp(q, r))
    assert all(q for p, q, r in T if (p or q) and not p)
    assert not all(p for p, q, r in T if imp(p, q) and q) and not all(not q for p, q, r in T if imp(p, q) and not p)


def numbers():
    near(540 / 600 * 100, 90), near(340 / 400 * 100, 85), near(3 / 4 * 100, 75), near(2 / 1, 2), near(4 - 1, 3), near(3 / 4, .75), near(3 / 10000 * 1e6, 300)
    sc = lambda a, b, c: a * 5 + b * 3 + c * 2  # noqa: E731
    assert (sc(2, 3, 5), sc(3, 2, 5), sc(4, 4, 3), sc(4, 3, 2)) == (29, 31, 38, 33)


# ------------------------------------------------------------------ the three circles
C3 = {'S': (150, 105), 'P': (230, 105), 'M': (190, 172)}
R3 = 68


def inside(x, y, t):
    a, b = C3[t]
    return (x - a) ** 2 + (y - b) ** 2 < R3 ** 2


def three(s, dx=0, dy=0, shade=(), cross=(), names=None, tint=None):
    """Three circles. shade: parts like 'S-P-M' given as (S, P, M) bits; cross: points."""
    for t, c in (('S', BLUE), ('P', ORANGE), ('M', GREEN)):
        x, y = C3[t]
        s.add(f'<circle cx="{x + dx}" cy="{y + dy}" r="{R3}" fill="{c}" fill-opacity="0.12"/>')
    if shade:
        step = 5
        for k in range(-60, 100):          # slanting lines, cut to the shaded parts
            run = None
            for i in range(0, 260):
                x, y = 70 + i, 30 + k * step + i * .8 - 0
                on = (int(inside(x, y, 'S')), int(inside(x, y, 'P')), int(inside(x, y, 'M'))) in shade
                if on and run is None:
                    run = (x, y)
                if not on and run is not None:
                    s.line(run[0] + dx, run[1] + dy, x + dx, y + dy, '#475569', 1.6)
                    run = None
    for t, c in (('S', BLUE), ('P', ORANGE), ('M', GREEN)):
        x, y = C3[t]
        s.add(f'<circle cx="{x + dx}" cy="{y + dy}" r="{R3}" fill="none" stroke="{c}" stroke-width="2.6"/>')
    names = names or {'S': 'S', 'P': 'P', 'M': 'M'}
    s.text(C3['S'][0] - 46 + dx, 30 + dy, names['S'], size=14.5, color=BLUE, weight='700'), s.text(C3['P'][0] + 46 + dx, 30 + dy, names['P'], size=14.5, color=ORANGE, weight='700'), s.text(C3['M'][0] + dx, 260 + dy, names['M'], size=14.5, color=GREEN, weight='700')
    for x, y in cross:
        s.path(f'M {x - 7 + dx} {y - 7 + dy} L {x + 7 + dx} {y + 7 + dy} M {x + 7 + dx} {y - 7 + dy} L {x - 7 + dx} {y + 7 + dy}', RED, 3.6)


def parts(f):
    return {p for p in PARTS if any(p) and f(*p)}


def venn(name, p1, p2, c, names, verdict, first, last):
    """One step for each premise, then the look. Shading comes from the statements themselves."""
    s = Svg(780, 330, f'Testing a syllogism: {verdict}')
    empty = lambda st: parts(lambda S, P, M: {'S': S, 'P': P, 'M': M}[st[2]] and (not {'S': S, 'P': P, 'M': M}[st[3]] if st[0] == 'A' else {'S': S, 'P': P, 'M': M}[st[3]])) if st[0] in 'AE' else set()  # noqa: E731
    a, b = empty(p1), empty(p2)
    cr = []
    if 'I' in (p1[0], p2[0]):      # the cross goes where S and M overlap, in the half that the other premise leaves open
        free = [pt for pt, bits in (((190, 128), (1, 1, 1)), ((148, 152), (1, 0, 1))) if bits not in a | b]
        assert len(free) == 1, 'the cross would sit on a line'
        cr = free
    for i, (sh, x, t) in enumerate(((a, [], first), (a | b, cr, last))):
        three(s, -60 + 262 * i, 34, sh, x, names)
        words(s, 130 + 262 * i, 20, f'{i + 1}. {t}', 250, 14.5, INK, '700')
    ok = valid(p1, p2, c)
    assert ok == verdict.startswith('Valid')
    box(s, 540, 90, 226, 150, verdict.split('|', 1)[1], GREEN if ok else RED, 14.5, verdict.split('|')[0])
    s.save(name + '.svg', OUT)


def syl():
    s = Svg(700, 190, 'The three terms of a syllogism')
    for y, a, ca, v, b, cb, n in ((30, 'fruits', GREEN, 'All', 'have seeds', ORANGE, 'major premise'), (80, 'mangoes', BLUE, 'All', 'fruits', GREEN, 'minor premise'), (142, 'mangoes', BLUE, 'So all', 'have seeds', ORANGE, 'conclusion')):
        s.text(60, y + 21, v, size=17, weight='700'), box(s, 100, y, 130, 32, a, ca, 15.5), box(s, 262, y, 140, 32, b, cb, 15.5), s.text(480, y + 21, n, size=15, color=GREY, weight='600')
    s.line(30, 127, 560, 127, INK, 2)
    [words(s, 632, y, t, 120, 15, c, '700') for y, t, c in ((40, 'S = mangoes', BLUE), (96, 'P = have seeds', ORANGE), (152, 'M = fruits', GREEN))]
    s.save('syl-terms.svg', OUT)

    def pair(s, x, y, kind, r=46):
        for dx, c, t in ((-26, BLUE, 'S'), (26, ORANGE, 'P')):
            s.add(f'<circle cx="{x + dx}" cy="{y}" r="{r}" fill="{c}" fill-opacity="0.12"/>')
        A = lambda px, py: (px - x + 26) ** 2 + (py - y) ** 2 < r * r  # noqa: E731
        B = lambda px, py: (px - x - 26) ** 2 + (py - y) ** 2 < r * r  # noqa: E731
        for k in range(-40, 40):
            run = None
            for i in range(0, 170):
                px, py = x - 80 + i, y - 60 + 5 * k + .8 * i
                on = {'A': A(px, py) and not B(px, py), 'E': A(px, py) and B(px, py)}.get(kind, False)
                if on and run is None:
                    run = (px, py)
                if not on and run:
                    s.line(*run, px, py, '#475569', 1.6)
                    run = None
        for dx, c, t in ((-26, BLUE, 'S'), (26, ORANGE, 'P')):
            s.add(f'<circle cx="{x + dx}" cy="{y}" r="{r}" fill="none" stroke="{c}" stroke-width="2.4"/>'), s.text(x + dx * 1.9, y - r - 6, t, size=15, color=c, weight='700')
        if kind in 'IO':
            cx = x if kind == 'I' else x - 48
            s.path(f'M {cx - 7} {y - 7} L {cx + 7} {y + 7} M {cx + 7} {y - 7} L {cx - 7} {y + 7}', RED, 3.6)
    s = Svg(720, 190, 'The four kinds of sentence')
    for i, (k, t) in enumerate((('A', 'All S are P'), ('E', 'No S are P'), ('I', 'Some S are P'), ('O', 'Some S are not P'))):
        pair(s, 92 + 178 * i, 82, k), s.text(92 + 178 * i, 156, k, size=20, weight='700', color=PURPLE), s.text(92 + 178 * i, 178, t, size=14.5, weight='600')
    s.save('syl-four.svg', OUT)

    s = Svg(660, 230, 'Only members may enter')
    s.add(f'<ellipse cx="190" cy="120" rx="160" ry="86" fill="{TINT[BLUE]}" stroke="{BLUE}" stroke-width="2.4"/>'), s.add(f'<ellipse cx="160" cy="138" rx="84" ry="44" fill="{TINT[GREEN]}" stroke="{GREEN}" stroke-width="2.4"/>')
    s.text(190, 66, 'members', size=16, color=BLUE, weight='700'), words(s, 160, 138, 'people who may enter', 130, 15, GREEN, '700'), person(s, 296, 152, .55, ORANGE, 1), box(s, 384, 44, 262, 66, 'All who enter are members', GREEN, 15), box(s, 384, 128, 262, 66, 'All members may enter', RED, 15), tick(s, 632, 60, True, .8), tick(s, 632, 144, False, .8), s.text(296, 226, 'a member who has not paid', size=13.5, color=ORANGE, weight='600')
    s.save('syl-only.svg', OUT)

    s = Svg(700, 290, 'Three overlapping circles')
    three(s, 0, 10, names={'S': 'S: minor', 'P': 'P: major', 'M': 'M: middle'})
    for i, (h, t) in enumerate((('1', 'Draw three circles'), ('2', 'Draw only the premises, all and no first'), ('3', 'Stop, and look for the conclusion'))):
        box(s, 400, 24 + 84 * i, 280, 70, t, BLUE, 15, h)
    s.save('syl-circles.svg', OUT)

    venn('syl-ex1', 'A MP', 'A SM', 'A SP', {'S': 'mangoes', 'P': 'with seeds', 'M': 'fruits'}, 'Valid|What is left of S is all inside P.', 'All fruits have seeds', 'All mangoes are fruits')
    venn('syl-ex2', 'A PM', 'A SM', 'A SP', {'S': 'students', 'P': 'thieves', 'M': 'run at night'}, 'Invalid|S still has an open part outside P.', 'All thieves run at night', 'All night students do')
    venn('syl-ex3', 'E MP', 'A SM', 'E SP', {'S': 'snakes', 'P': 'have fur', 'M': 'reptiles'}, 'Valid|Everything that S and P share is shaded.', 'No reptiles have fur', 'All snakes are reptiles')
    venn('syl-ex4', 'A MP', 'I SM', 'I SP', {'S': 'women', 'P': 'can count', 'M': 'engineers'}, 'Valid|The cross is in S and in P.', 'All engineers can count', 'Some women are engineers')
    # the crosses on the lines: S and M meet P's edge; P and M meet S's edge
    s = Svg(640, 300, 'Two crosses that sit on lines')
    y = 148.0
    x1, x2 = C3['P'][0] - math.sqrt(R3 ** 2 - (y - 105) ** 2), C3['S'][0] + math.sqrt(R3 ** 2 - (y - 105) ** 2)
    assert inside(x1, y, 'S') and inside(x1, y, 'M') and inside(x2, y, 'P') and inside(x2, y, 'M')
    three(s, 0, 10, cross=((x1, y), (x2, y)), names={'S': 'doctors', 'P': 'rich', 'M': 'singers'}), box(s, 380, 66, 246, 130, 'Each cross may be on either side of its line, so nothing is sure.', RED, 15, 'Invalid')
    s.save('syl-line.svg', OUT)

    s = Svg(660, 200, 'Distributed and not distributed')
    for x, allof in ((165, 1), (495, 0)):
        c = GREEN if allof else ORANGE
        s.rect(x - 120, 40, 240, 90, TINT[c] if allof else '#ffffff', c, 2.4)
        if not allof:
            s.rect(x - 120, 40, 80, 90, TINT[c])
        [person(s, x - 100 + 40 * i, 122, .7, c if allof or i < 2 else '#cbd5e1', i) for i in range(6)]
        words(s, x, 20, 'Distributed: about every member' if allof else 'Not distributed: about some of them', 320, 15, c, '700'), s.text(x, 158, '"All goats…" and "No goats…"' if allof else '"Some goats…"', size=15)
    s.save('syl-dist.svg', OUT)
    s = Svg(760, 130, 'The five rules')
    for i, t in enumerate(('M is distributed at least once', 'nothing grows in the conclusion', 'not two negatives', 'negative in, negative out', 'no "some" from two all/no')):
        box(s, 8 + 150 * i, 14, 142, 100, t, (BLUE, GREEN, RED, ORANGE, PURPLE)[i], 14, str(i + 1))
    s.save('syl-rules.svg', OUT)
    s = Svg(660, 270, 'Three syllogisms against the five rules')
    T = [('(a) cats, dogs, birds', ('E SM', 'E MP', 'E SP')), ('(b) lions, goats', ('A MP', 'E SM', 'E SP')), ('(c) pilots, women', ('A MP', 'I SM', 'I SP'))]
    s.rect(230, 14, 330, 34, INK), [s.text(263 + 66 * i, 37, f'rule {i + 1}', size=14, color='#ffffff', weight='700') for i in range(5)]
    for j, (t, a) in enumerate(T):
        yy = 60 + 66 * j
        s.text(220, yy + 32, t, size=15, weight='600', anchor='end')
        for i in range(5):
            s.rect(230 + 66 * i, yy, 66, 56, '#ffffff', '#cbd5e1'), tick(s, 263 + 66 * i, yy + 28, i + 1 not in rules(*a))
        ok = valid(*a)
        s.text(570, yy + 33, 'valid' if ok else 'invalid', size=15.5, color=GREEN if ok else RED, weight='700', anchor='start')
    s.save('syl-ex5.svg', OUT)
    s = Svg(720, 230, 'If-chains and either-or')
    for i, t in enumerate(('it rains', 'the road floods', 'the market closes')):
        box(s, 14 + 122 * i, 60, 98, 62, t, BLUE, 14.5)
        if i < 2:
            arrow(s, 114 + 122 * i, 91, 133 + 122 * i, 91, INK, 2.4)
    s.path('M 63 126 Q 185 200 307 130', GREEN, 3), arrow(s, 300, 134, 308, 129, GREEN, 3), s.text(185, 186, 'so: rain closes the market', size=15, color=GREEN, weight='700'), s.text(185, 34, 'if … then … then', size=16, weight='700')
    s.text(562, 34, 'either … or', size=16, weight='700'), box(s, 440, 60, 110, 62, 'the plug', RED, 15), box(s, 576, 60, 110, 62, 'the wire', GREEN, 15), s.path('M 444 64 L 546 118 M 546 64 L 444 118', RED, 4), s.text(562, 186, 'not the plug, so the wire', size=15, color=GREEN, weight='700'), s.line(405, 20, 405, 210, '#cbd5e1', 2)
    s.save('syl-cousins.svg', OUT)


# ------------------------------------------------------------------ 18 what philosophy is
def what():
    s = Svg(700, 230, 'Three doors for three kinds of question')
    for i, (h, t, c) in enumerate((('Measure it', 'How far is Ibadan?', BLUE), ('Look up the rule', 'How many players in a team?', ORANGE), ('Think it through', 'What is fairness?', PURPLE))):
        x = 30 + 226 * i
        s.rect(x, 14, 188, 160, TINT[c], c, 3), s.circle(x + 170, 98, 6, c, INK), words(s, x + 94, 60, h, 170, 16.5, c, '700'), words(s, x + 86, 116, t, 140, 15)
    s.text(576, 204, 'this one is philosophy', size=15, color=PURPLE, weight='700'), s.save('what-doors.svg', OUT)

    s = Svg(640, 300, 'Sciences that grew out of philosophy')
    s.path('M 300 290 L 308 180 L 332 180 L 340 290 Z', INK, 1.5, WOOD)
    L = ((100, 120, 'Physics'), (210, 46, 'Biology'), (430, 46, 'Psychology'), (540, 120, 'Economics'))
    [s.path(f'M 320 200 Q {(x + 320) / 2} {y + 40} {x} {y}', WOOD, 6) for x, y, t in L]
    [box(s, x - 70, y - 24, 140, 48, t, GREEN, 16) for x, y, t in L]
    box(s, 236, 214, 168, 50, 'Philosophy', PURPLE, 17), s.save('what-tree.svg', OUT)

    s = Svg(760, 190, 'The five branches')
    for i, (h, t, c) in enumerate((('Metaphysics', 'What is real?', PURPLE), ('Epistemology', 'What can we know?', BLUE), ('Ethics', 'How should we act?', GREEN), ('Logic', 'What follows?', ORANGE), ('Aesthetics', 'What is beauty?', RED))):
        x, top = 8 + 150 * i, (46, 20, 10, 20, 46)[i]
        s.add(f'<rect x="{x + 40}" y="{top}" width="62" height="90" rx="31" fill="#a86b3c" stroke="{INK}" stroke-width="1.5"/>'), s.text(x + 71, top + 44, str(i + 1), size=20, color='#ffffff', weight='700'), box(s, x, 100, 142, 78, t, c, 14.5, h)
    s.save('what-branches.svg', OUT)

    def sort(name, title, rows, w1=330, w2=170):
        s = Svg(720, 14 + 50 * len(rows), title)
        for i, (q, k, b, c) in enumerate(rows):
            y = 10 + 50 * i
            box(s, 10, y, w1, 40, q, GREY, 14.5), arrow(s, w1 + 14, y + 20, 720 - w2 - 16, y + 20, c, 2.4), words(s, (w1 + 720 - w2) / 2, y + 8, k, 170, 14, c, '700'), box(s, 710 - w2, y, w2, 40, b, c, 15.5)
        s.save(name + '.svg', OUT)
    sort('what-sort', 'Five questions and their branches', (("(a) Is a robot's feeling real?", 'real', 'Metaphysics', PURPLE), ('(b) May a doctor hide bad news?', 'may, should', 'Ethics', GREEN), ('(c) Can we trust what we remember?', 'trust, know', 'Epistemology', BLUE), ('(d) "Eats grass, so it is a goat"?', 'follows', 'Logic', ORANGE), ('(e) Is graffiti art?', 'art', 'Aesthetics', RED)))
    cycle('what-socratic', 'The Socratic method', [('1. Define', '"Courage is…"'), ('2. Break it', 'find a counterexample'), ('3. Repair it', 'change the definition'), ('4. Test again', 'and go round')], W=620, H=320, bw=180, bh=72, middle='a better answer each time')

    s = Svg(700, 210, 'Two counterexamples about courage')
    s.path('M 60 150 q 14 -30 40 -14 q 26 14 6 22', '#a86b3c', 1, '#fbbf24'), s.circle(112, 128, 13, '#8d5524', INK), s.path('M 170 152 q 12 -16 24 0 t 24 0 t 24 0', GREEN, 6), s.circle(246, 150, 6, GREEN, INK)
    s.rect(420, 60, 110, 96, '#fde68a', INK, 1.6), s.rect(450, 80, 44, 36, WATER, INK, 1.6), person(s, 566, 156, .85, '#1f2933', 1, face='sad'), s.line(300, 14, 300, 196, '#cbd5e1', 2)
    words(s, 150, 34, 'not afraid, but not brave', 270, 15.5, RED, '700'), words(s, 500, 34, 'afraid, and does it, but not brave', 370, 15.5, RED, '700'), s.text(150, 190, 'breaks definition 1', size=14.5), s.text(500, 190, 'breaks definition 2', size=14.5), s.save('what-courage.svg', OUT)

    s = Svg(560, 310, 'Justified true belief')
    for x, y, c, h, tx, ty in ((280, 110, BLUE, 'Belief', 280, 52), (215, 205, GREEN, 'True', 160, 236), (345, 205, ORANGE, 'Good|reason', 396, 236)):
        s.add(f'<circle cx="{x}" cy="{y}" r="96" fill="{c}" fill-opacity="0.22" stroke="{c}" stroke-width="2.4"/>'), words(s, tx, ty, h, 100, 16, INK, '700')
    words(s, 280, 172, 'KNOW', 80, 16, RED, '700'), s.save('what-jtb.svg', OUT)

    s = Svg(640, 250, 'Who knows that it is raining?')
    [s.text(290 + 110 * i, 30, t, size=15, weight='700') for i, t in enumerate(('belief', 'true', 'good reason'))]
    for j, (n, v) in enumerate((('Ada', (1, 1, 1)), ('Bayo', (1, 1, 0)), ('Chika', (1, 0, 1)), ('Dele', (0, 1, 1)))):
        y = 44 + 50 * j
        s.rect(150, y, 480, 44, TINT[GREEN] if all(v) else '#f8fafc'), s.text(130, y + 28, n, size=16, weight='700', anchor='end'), [tick(s, 290 + 110 * i, y + 22, bool(k)) for i, k in enumerate(v)]
        s.text(590, y + 28, 'knows' if all(v) else '', size=15, color=GREEN, weight='700')
    s.save('what-know.svg', OUT)

    s = Svg(740, 190, 'A danfo whose parts are changed one after another')
    for i, (t, k) in enumerate((('2005: all old', 0), ('new engine', 1), ('doors and seats', 2), ('new wheels', 3), ('new body', 4))):
        x, O, N = 14 + 146 * i, '#facc15', '#38bdf8'
        s.rect(x, 50, 124, 62, N if k > 3 else O, INK, 1.8), s.rect(x, 78, 124, 6, INK)
        s.rect(x + 6, 90, 22, 18, N if k > 0 else '#a16207', INK), [s.rect(x + 36 + 28 * j, 56, 22, 18, '#ffffff', INK) for j in range(3)], s.rect(x + 68, 88, 24, 24, N if k > 1 else '#a16207', INK), [s.circle(x + d, 114, 12, N if k > 2 else '#475569', INK) for d in (24, 100)]
        words(s, x + 62, 150, t, 140, 14, INK, '600')
        if i < 4:
            s.text(x + 135, 88, '›', size=24, weight='700')
    s.text(370, 24, 'yellow and brown: old parts; blue: new parts', size=14.5, color=GREY, weight='600'), s.save('what-danfo.svg', OUT)

    s = Svg(700, 210, 'Three hard problems')
    for i, (h, t, c) in enumerate((('Free will', 'Did I choose, or was it fixed?', BLUE), ('Mind and body', 'Is a thought a thing?', PURPLE), ('Good and evil', 'Who says what is wrong?', RED))):
        x = 120 + 230 * i
        box(s, x - 105, 124, 210, 76, t, c, 14.5, h)
        if i == 0:
            person(s, x, 112, .95, c, 1), arrow(s, x - 26, 40, x - 66, 24, INK, 2.6), arrow(s, x + 26, 40, x + 66, 24, INK, 2.6)
        elif i == 1:
            s.path(f'M {x - 66} 86 q -14 -40 24 -46 q 40 -10 46 24 q 6 34 -30 34 q -30 6 -40 -12 Z', INK, 2, '#fda4af'), s.path(f'M {x - 50} 66 q 14 -14 24 2 t 22 0', INK, 1.6), s.text(x + 26, 78, '?', size=26, weight='700'), s.add(f'<ellipse cx="{x + 64}" cy="66" rx="30" ry="20" fill="#ffffff" stroke="{INK}" stroke-width="1.6" stroke-dasharray="4 3"/>'), s.text(x + 64, 71, 'rice', size=14)
        else:
            s.line(x, 24, x, 108, INK, 4), s.line(x - 56, 40, x + 56, 40, INK, 4), s.line(x - 26, 110, x + 26, 110, INK, 4)
            for d in (-56, 56):
                s.path(f'M {x + d} 40 L {x + d - 20} 74 L {x + d + 20} 74 Z', INK, 1.6), s.path(f'M {x + d - 24} 74 Q {x + d} 96 {x + d + 24} 74 Z', INK, 1.6, GOLD)
    s.save('what-problems.svg', OUT)


# ------------------------------------------------------------------ 06 arguments
def arg():
    s = Svg(560, 250, 'An argument is like a table')
    s.rect(90, 60, 380, 44, WOOD, INK, 2), s.text(280, 89, 'Conclusion', size=19, color='#ffffff', weight='700')
    for x, t in ((120, 'premise 1'), (360, 'premise 2')):
        s.rect(x, 104, 80, 110, '#d6a75c', INK, 2), words(s, x + 40, 160, t, 76, 15, INK, '700')
    s.text(280, 38, 'what you want people to accept', size=15, color=GREY, weight='600'), s.text(280, 240, 'the reasons that hold it up', size=15, color=GREY, weight='600'), s.save('arg-table.svg', OUT)

    s = Svg(640, 240, 'Standard form')
    for y, t, n, c in ((16, 'The bridge is closed for repairs.', 'premise 1', BLUE), (66, 'The other road takes two hours.', 'premise 2', BLUE), (116, 'We must arrive at about eight.', 'hidden premise', ORANGE), (184, 'We should leave at six.', 'conclusion', GREEN)):
        box(s, 14, y, 440, 40, t, c, 15.5, dash='6 4' if c == ORANGE else None), s.text(470, y + 26, n, size=15, color=c, weight='700', anchor='start')
    s.line(14, 170, 454, 170, INK, 3), s.save('arg-ex1.svg', OUT)

    s = Svg(720, 220, 'The three laws of thought')

    def lamp(x, y, on):
        s.circle(x, y, 17, '#fde047' if on else '#e5e7eb', INK), s.rect(x - 7, y + 15, 14, 12, GREY, INK)
    for i, (h, t, c) in enumerate((('Identity', 'a cup is a cup', BLUE), ('Non-contradiction', 'never on AND not on', RED), ('Excluded middle', 'on OR not on: no third', GREEN))):
        x = 122 + 238 * i
        s.rect(x - 114, 10, 228, 200, TINT[c], c, 2), s.text(x, 40, h, size=17, color=c, weight='700'), s.text(x, 194, t, size=15)
        if i == 0:
            for d in (-52, 52):
                s.path(f'M {x + d - 20} 86 L {x + d + 20} 86 L {x + d + 14} 134 L {x + d - 14} 134 Z', INK, 2, '#ffffff'), s.path(f'M {x + d + 18} 96 q 18 4 -2 24', INK, 3)
            s.text(x, 120, '=', size=30, weight='700')
        elif i == 1:
            lamp(x - 14, 100, 1), lamp(x + 14, 100, 0), s.path(f'M {x - 50} 66 L {x + 50} 148 M {x + 50} 66 L {x - 50} 148', RED, 5)
        else:
            lamp(x - 60, 100, 1), lamp(x + 60, 100, 0), s.text(x, 110, 'or', size=18, weight='700')
    s.save('arg-laws.svg', OUT)

    def bubbles(name, title, rows, W=720):
        s = Svg(W, 10 + 74 * len(rows), title)
        for i, (q, b, c) in enumerate(rows):
            y = 8 + 74 * i
            person(s, 30, y + 60, .62, (BLUE, GREEN, PURPLE)[i % 3], i), box(s, 64, y, W - 64 - 236, 62, q, GREY, 15), s.path(f'M 66 {y + 24} L 48 {y + 30} L 66 {y + 38}', GREY, 1.6, TINT[GREY]), arrow(s, W - 166 - 62, y + 31, W - 202, y + 31, c, 2.6), box(s, W - 196, y, 186, 62, b, c, 15.5)
        s.save(name + '.svg', OUT)
    bubbles('arg-ex2', 'Three broken laws', (('"Completely new. I used it for only two years."', 'Non-contradiction', RED), ('"It isn\'t on, and it isn\'t off."', 'Excluded middle', GREEN), ('"All men are equal, so women are not."', 'Identity', BLUE)))

    s = Svg(560, 270, 'Circles inside circles')
    s.add(f'<ellipse cx="280" cy="140" rx="250" ry="118" fill="{TINT[BLUE]}" stroke="{BLUE}" stroke-width="2.6"/>'), s.add(f'<ellipse cx="260" cy="160" rx="150" ry="66" fill="{TINT[GREEN]}" stroke="{GREEN}" stroke-width="2.6"/>'), s.text(280, 60, 'buses that go to Yaba', size=17, color=BLUE, weight='700'), s.text(260, 130, 'buses at this stop', size=16, color=GREEN, weight='700'), s.circle(230, 170, 8, RED, INK), s.text(246, 176, 'this bus', size=16, color=RED, weight='700', anchor='start'), s.save('arg-deduct.svg', OUT)

    s = Svg(700, 252, 'Shape and facts of four arguments')
    s.text(470, 28, 'shape', size=16, weight='700'), s.text(580, 28, 'facts', size=16, weight='700')
    F = ((('A MP', 'A SM', 'A SP'), 1, '(a) copper conducts electricity'), (('A MP', 'A SM', 'A SP'), 0, '(b) a penguin can fly'), (('A SM', 'A PM', 'A SP'), 1, '(c) all cats are dogs'), (('A PM', 'A SM', 'A SP'), 1, '(d) this animal is a goat'))
    for j, (f, facts, t) in enumerate(F):
        y, v = 42 + 51 * j, valid(*f)
        assert v == (j < 2)
        s.rect(10, y, 680, 45, TINT[GREEN] if v and facts else '#f8fafc'), s.text(26, y + 29, t, size=16, weight='600', anchor='start'), tick(s, 470, y + 22, v), tick(s, 580, y + 22, bool(facts)), s.text(646, y + 28, 'sound' if v and facts else '', size=15, color=GREEN, weight='700')
    s.save('arg-ex3.svg', OUT)

    s = Svg(720, 200, 'One shape, two fillings')
    for x, c, L in ((10, GREY, ('All A are B.', 'This is B.', 'So this is A.')), (246, ORANGE, ('All goats eat grass.', 'This eats grass.', 'So it is a goat.')), (482, RED, ('All presidents are people.', 'My aunt is a person.', 'So my aunt is a president.'))):
        s.rect(x, 40, 228, 146, TINT[c], c, 2), [s.text(x + 114, (74, 108, 158)[i], t, size=16, weight='700' if i == 2 else 'normal') for i, t in enumerate(L)], s.line(x + 18, 126, x + 210, 126, INK, 2)
    s.text(124, 26, 'the shape', size=15.5, weight='700'), s.text(360, 26, 'sounds good', size=15.5, weight='700', color=ORANGE), s.text(596, 26, 'plainly wrong', size=15.5, weight='700', color=RED), s.save('arg-swap.svg', OUT)

    s = Svg(680, 210, 'From weak to strong')
    for i, (h, t, c) in enumerate((('Weak', '2 cases, both alike', RED), ('Better', '20 cases, all alike', ORANGE), ('Good', '20 cases, all different', BLUE), ('Strong', '500 cases, all kinds', GREEN))):
        hh = 80 + 34 * i
        box(s, 10 + 168 * i, 196 - hh, 156, hh, t, c, 15, h)
    s.save('arg-strength.svg', OUT)

    s = Svg(680, 230, 'Three friends in a corner and six hundred from the whole crowd')
    for x0, few in ((20, 1), (370, 0)):
        s.rect(x0, 34, 290, 160, '#f8fafc', GREY, 1.6)
        for i in range(24):
            for j in range(13):
                on = (i < 3 and j == 0) if few else (i * 7 + j * 11) % 5 == 0
                s.circle(x0 + 12 + 11.6 * i, 46 + 11.4 * j, 3.6, (RED if few else GREEN) if on else '#cbd5e1')
    s.text(165, 22, '(a) 3 friends, one corner', size=15.5, color=RED, weight='700'), s.text(515, 22, '(b) many, from everywhere', size=15.5, color=GREEN, weight='700'), s.text(165, 218, 'says little about the rest', size=14.5), s.text(515, 218, 'looks like the whole crowd', size=14.5), s.save('arg-ex4.svg', OUT)

    s = Svg(720, 220, 'Three directions of reasoning')
    for i, (h, a, b, c) in enumerate((('Deduction', 'the rule', 'this case', BLUE), ('Best explanation', 'the signs', 'the cause', PURPLE), ('Induction', 'many cases', 'the next case', GREEN))):
        x = 122 + 238 * i
        s.text(x, 26, h, size=17, color=c, weight='700'), box(s, x - 90, 42, 180, 54, a, c, 16), arrow(s, x, 100, x, 144, INK, 3), box(s, x - 90, 148, 180, 54, b, c, 16)
        s.text(x + 14, 128, ('must be', 'best fit', 'probably')[i], size=14.5, anchor='start', weight='600')
    s.save('arg-ex5.svg', OUT)
    return bubbles


# ------------------------------------------------------------------ 08 fallacies
def fal(bubbles):
    s = Svg(620, 220, 'Bad shape and bad content')

    def pot(x, bent, food):
        s.path(f'M {x - 70} 70 L {x + 70} 70 L {x + (30 if bent else 58)} 160 L {x - (74 if bent else 58)} {150 if not bent else 128} Z' if bent else f'M {x - 70} 70 L {x + 70} 70 Q {x + 70} 160 {x + 40} 160 L {x - 40} 160 Q {x - 70} 160 {x - 70} 70 Z', INK, 2.4, '#64748b')
        s.add(f'<ellipse cx="{x}" cy="70" rx="70" ry="15" fill="{food}" stroke="{INK}" stroke-width="2"/>')
    pot(160, True, '#f97316'), pot(460, False, '#65a30d'), [s.path(f'M {430 + 30 * i} 48 q 8 -10 0 -18 q -8 -8 0 -18', '#65a30d', 2.4) for i in range(3)]
    words(s, 160, 194, 'Formal: the shape is bad', 290, 15.5, RED, '700'), words(s, 460, 194, 'Informal: the content is bad', 290, 15.5, RED, '700'), s.save('fal-pots.svg', OUT)
    s = Svg(760, 120, 'Four families of fallacies')
    for i, (h, t, c) in enumerate((('1. Off the point', 'the reason is about something else', RED), ('2. Too thin', 'the proof is far too weak', ORANGE), ('3. Smuggled in', 'it assumes what it should prove', PURPLE), ('4. Word tricks', 'a meaning changes on the way', BLUE))):
        box(s, 8 + 188 * i, 12, 180, 96, t, c, 14.5, h)
    s.save('fal-families.svg', OUT)

    s = Svg(660, 230, 'The straw man')
    person(s, 90, 190, 1.15, BLUE, 1), s.text(90, 218, 'the real Tunde', size=15, color=BLUE, weight='700'), box(s, 130, 24, 160, 56, '"Fewer parties on weekdays"', BLUE, 14.5)
    s.line(400, 194, 400, 70, WOOD, 6), s.line(350, 112, 450, 112, WOOD, 6), s.path('M 380 100 L 420 100 L 428 160 L 372 160 Z', INK, 1.4, BLUE), s.circle(400, 78, 17, '#fde68a', INK), [s.line(350 + d, 112, 344 + d * 1.1, 128, GOLD, 2.4) for d in (0, 6, 94, 100)]
    person(s, 540, 190, 1.15, ORANGE, 2, face='flat'), s.line(522, 118, 440, 118, '#a86b3c', 8), s.text(400, 218, 'a straw Tunde', size=15, color=RED, weight='700'), s.text(556, 218, 'Femi', size=15, color=ORANGE, weight='700'), box(s, 440, 14, 200, 50, '"He hates happiness!"', RED, 14.5), s.save('fal-straw.svg', OUT)

    s = Svg(660, 180, 'The red herring')
    box(s, 14, 60, 210, 66, 'Where did the money for the borehole go?', BLUE, 15), arrow(s, 230, 93, 296, 93, INK, 3), s.path('M 300 93 Q 360 93 380 50', RED, 3, dash='7 5'), arrow(s, 376, 62, 384, 42, RED, 3), box(s, 330, 118, 170, 46, 'the answer', GREEN, 15, dash='6 4'), s.path('M 300 100 Q 312 140 324 142', '#cbd5e1', 3)
    s.path('M 420 46 Q 470 10 530 40 L 560 20 L 556 66 L 530 50 Q 470 78 420 46 Z', INK, 2, '#ef4444'), s.circle(442, 42, 4, '#ffffff', INK), s.text(490, 98, '"See how hard our youths work!"', size=15, color=RED, weight='700'), s.save('fal-herring.svg', OUT)
    bubbles('fal-ex1', 'Three fallacies', (('"Ten million people downloaded it."', 'Popularity', ORANGE), ('"He smokes himself, so it is false."', 'Against the person', RED), ('"Vote for me, or your children suffer."', 'Emotion: fear', PURPLE)))

    s = Svg(700, 300, 'Ice cream and drowning go up and down together')
    M = 'JFMAMJJASOND'
    heat = [.72, .9, 1, .92, .7, .42, .25, .2, .3, .45, .6, .68]
    X, Y = lambda i: 50 + 31 * i, lambda v, k: 236 - k * v  # noqa: E731
    s.line(40, 240, 402, 240, INK, 2), s.line(40, 240, 40, 40, INK, 2), [s.text(X(i), 258, M[i], size=13.5) for i in range(12)]
    for k, c, off in ((170, BLUE, 0), (110, RED, -6)):
        s.path('M ' + ' L '.join(f'{X(i):.0f} {Y(v, k) - off:.0f}' for i, v in enumerate(heat)), c, 3.2)
    s.text(190, 56, 'ice cream sold', size=15, color=BLUE, weight='700', anchor='start'), s.text(52, 212, 'people who drown', size=15, color=RED, weight='700', anchor='start'), s.text(220, 284, 'months of the year', size=14, color=GREY)
    box(s, 500, 30, 170, 50, 'hot weather', ORANGE, 16), box(s, 430, 170, 124, 56, 'more ice cream', BLUE, 15), box(s, 566, 170, 124, 56, 'more people swim', RED, 15), arrow(s, 556, 84, 500, 164, INK, 3), arrow(s, 614, 84, 630, 164, INK, 3), s.save('fal-ice.svg', OUT)

    s = Svg(720, 210, 'Circle, fork and falling blocks')
    s.path('M 90 60 A 48 48 0 1 1 84 62', RED, 4), arrow(s, 78, 66, 92, 59, RED, 4), words(s, 104, 108, 'A because A', 80, 15, INK, '700'), words(s, 104, 188, 'Begging the question', 220, 15.5, RED, '700')
    s.path('M 350 166 L 350 116 L 300 50 M 350 116 L 400 50', INK, 7), s.path('M 350 116 L 350 44', GREEN, 6, dash='8 6'), s.text(290, 40, 'this', size=15), s.text(412, 40, 'that', size=15), s.text(350, 34, '?', size=22, color=GREEN, weight='700'), words(s, 350, 188, 'False dilemma', 220, 15.5, RED, '700')
    for i in range(6):
        x = 500 + 34 * i
        s.path(f'M {x} 150 L {x + 4 + 9 * (5 - i)} {82 + 5 * (5 - i)}', PURPLE, 9)
    s.line(486, 156, 700, 156, INK, 2), words(s, 596, 188, 'Slippery slope', 220, 15.5, RED, '700'), s.save('fal-smuggle.svg', OUT)

    s = Svg(700, 230, 'Two roads offered, three left out')
    box(s, 14, 88, 130, 54, 'We lose money', INK, 15)
    for y, t, c in ((8, 'fire half of the workers', RED), (52, 'the company dies', RED), (96, 'fewer hours for some months', GREEN), (140, 'sell the empty building', GREEN), (184, 'make a second product', GREEN)):
        s.line(146, 115, 296, y + 19, c, 3, None if c == RED else '7 5'), box(s, 300, y, 240, 38, t, c, 15)
    words(s, 622, 50, 'what the manager said', 130, 15, RED, '700'), words(s, 622, 160, 'what was left out', 130, 15, GREEN, '700'), s.save('fal-ex3.svg', OUT)

    s = Svg(660, 210, 'Light bricks and a heavy wall')
    s.rect(70, 100, 84, 34, '#c2703d', INK, 2), s.text(112, 168, 'one brick: 3 kg', size=16, weight='700'), arrow(s, 190, 117, 290, 117, INK, 3), s.text(240, 100, '1000 of them', size=14.5, weight='600')
    [s.rect(330 + 42 * i - (21 if j % 2 else 0), 24 + 18 * j, 42, 18, '#c2703d', INK, 1.4) for j in range(7) for i in range(7)], s.text(470, 178, 'the wall: 3000 kg', size=16, weight='700', color=RED), near(3 * 1000, 3000), s.save('fal-parts.svg', OUT)

    s = Svg(680, 230, 'Which of these are fallacies?')
    for i, (t, ok) in enumerate((('(a) He has lied in court before, so be careful', 1), ('(b) My doctor says that I should rest', 1), ('(c) Open tap, empty tank, burnt pump', 1), ('(d) She is from another tribe, so do not trust her', 0))):
        y, c = 8 + 55 * i, GREEN if ok else RED
        box(s, 10, y, 440, 46, t, c, 15), tick(s, 480, y + 23, bool(ok)), s.text(506, y + 28, 'fair reasoning' if ok else 'a fallacy', size=15.5, color=c, weight='700', anchor='start')
    s.save('fal-ex4.svg', OUT)
    bubbles('fal-ex5', 'A speech taken apart', (('"He thinks our engineers are all fools!"', 'Straw man', RED), ('"Nobody has ever found a crack."', 'Ignorance', ORANGE), ('"The whole town loves this bridge."', 'Popularity', PURPLE)))
    chain('fal-answer', 'Four steps for a polite answer', [('1. Repeat', '"You are saying that…"'), ('2. Find', 'the step that does not hold'), ('3. Ask', '"How do we know that?"'), ('4. Return', 'to the matter itself')], h=88)


# ------------------------------------------------------------------ 09 thinking
def think():
    s = Svg(720, 240, 'Open, then close')
    s.path('M 60 120 L 330 26 L 330 214 Z', BLUE, 2.4, TINT[BLUE]), s.path('M 390 26 L 660 120 L 390 214 Z', ORANGE, 2.4, TINT[ORANGE])
    words(s, 236, 120, 'Creative|opens|divergent', 150, 17, BLUE, '700'), words(s, 484, 120, 'Critical|closes|convergent', 150, 17, ORANGE, '700'), words(s, 40, 176, 'one question', 76, 14.5, INK, '700'), words(s, 360, 120, 'many ideas', 56, 14.5, INK, '700'), words(s, 676, 176, 'one choice', 70, 14.5, INK, '700'), s.save('think-diamond.svg', OUT)

    D = [(i, j) for i in range(3) for j in range(3)]
    s = Svg(300, 230, 'Nine dots')
    [s.circle(80 + 70 * i, 45 + 70 * j, 9, INK) for i, j in D], s.save('think-dots.svg', OUT)
    path = [(0, 0), (0, 3), (3, 0), (0, 0), (2, 2)]     # down, up to the right, back left, down to the right (y grows downwards)
    hit = set()
    for (a, b), (c, d) in zip(path, path[1:]):
        hit |= {(i, j) for i, j in D if (c - a) * (j - b) == (d - b) * (i - a) and min(a, c) <= i <= max(a, c) and min(b, d) <= j <= max(b, d)}
    assert len(hit) == 9 and len(path) == 5
    s = Svg(420, 310, 'Nine dots joined with four lines')
    P = lambda p: (100 + 70 * p[0], 45 + 70 * p[1])  # noqa: E731
    s.rect(78, 23, 184, 184, '#f1f5f9', GREY, 1.4), [s.circle(*P(p), 9, INK) for p in D]
    for k, (p, q) in enumerate(zip(path, path[1:])):
        c = (BLUE, GREEN, ORANGE, RED)[k]
        (x1, y1), (x2, y2) = P(p), P(q)
        arrow(s, x1, y1, x2, y2, c, 4)
    for (x, y), t, c in (((80, 236), '1', BLUE), ((282, 112), '2', GREEN), ((276, 34), '3', ORANGE), ((196, 116), '4', RED)):
        s.text(x, y, t, size=19, color=c, weight='700')
    s.text(300, 230, 'the square is not a rule', size=14.5, color=GREY, weight='600'), s.save('think-dots2.svg', OUT)

    s = Svg(720, 230, 'A brainstorm')
    [s.rect(24 + 62 * (i % 6), 20 + 48 * (i // 6), 52, 38, ('#fde68a', '#bbf7d0', '#bfdbfe', '#fecaca')[i % 4], INK) for i in range(12)], [person(s, 70 + 80 * i, 216, .95, (BLUE, GREEN, ORANGE, PURPLE)[i], i) for i in range(4)]
    for i, t in enumerate(('1. No judging yet', '2. Wild ideas are welcome', '3. Go for many', '4. Build: "Yes, and…"')):
        box(s, 440, 14 + 52 * i, 264, 44, t, (RED, ORANGE, BLUE, GREEN)[i], 16)
    s.save('think-storm.svg', OUT)

    s = Svg(740, 220, 'Four buckets')
    B = lambda x, y, c=STONE: s.path(f'M {x - 32} {y} L {x + 32} {y} L {x + 24} {y + 60} L {x - 24} {y + 60} Z', INK, 2, c)  # noqa: E731
    B(92, 80), s.path('M 60 80 Q 92 30 124 80', INK, 2.4), [s.path(f'M {x} {y} q -6 12 0 16 q 6 -4 0 -16', BLUE, 1, WATER) for x, y in ((46, 84), (138, 90), (36, 116), (148, 118))]
    B(277, 80), s.rect(239, 70, 76, 11, ORANGE, INK, 1.6), s.path('M 245 70 Q 277 26 309 70', INK, 2.4)
    B(450, 66), s.line(412, 130, 548, 108, WOOD, 6), s.circle(420, 146, 17, '#475569', INK), s.circle(420, 146, 5, '#ffffff', INK)
    s.circle(630, 116, 42, BLUE, INK), s.circle(630, 116, 9, '#ffffff', INK), s.path('M 630 116 L 710 60', INK, 4), s.path('M 590 72 A 58 58 0 0 1 640 58', GREEN, 3), arrow(s, 632, 58, 644, 58, GREEN, 3)
    for x, t, c in ((92, 'open: it spills', RED), (277, 'Combine: a lid', ORANGE), (470, 'Adapt: a wheel', BLUE), (636, 'Reverse: it rolls', GREEN)):
        s.text(x, 200, t, size=16, color=c, weight='700')
    s.save('think-bucket.svg', OUT)

    s = Svg(720, 320, 'Five whys down to the cause')
    for i, t in enumerate(('The bulb burns out each month', 'The voltage is too high at times', 'The stabiliser does not work', 'It got wet', 'The roof leaks above it', 'Nobody has the job of checking the roof')):
        c = RED if i == 0 else GREEN if i == 5 else BLUE
        box(s, 10 + 76 * i, 8 + 52 * i, 300 if i < 5 else 324, 42, t, c, 15)
        if i < 5:
            s.text(340 + 76 * i, 40 + 52 * i, 'why?', size=15, color=ORANGE, weight='700')
    s.text(160, 290, 'repair this one, and all are repaired', size=15, color=GREEN, weight='700'), arrow(s, 300, 285, 384, 285, GREEN, 3), s.save('think-whys.svg', OUT)
    s = Svg(720, 170, 'Six questions')
    [box(s, 8 + 238 * (i % 3), 10 + 78 * (i // 3), 228, 68, t, (BLUE, GREEN, ORANGE, RED, PURPLE, GREY)[i], 16) for i, t in enumerate(('1. What exactly?', '2. Who says so, and what do they gain?', '3. How do they know?', '4. Compared with what?', '5. What else explains it?', '6. What is missing?'))], s.save('think-six.svg', OUT)

    s = Svg(700, 330, 'One extra case in ten thousand')
    s.rect(18, 10, 310, 310, '#f8fafc'), s.add('<defs><pattern id="d2" width="3.1" height="3.1" patternUnits="userSpaceOnUse" x="18" y="10"><circle cx="1.55" cy="1.55" r=".95" fill="#94a3b8"/></pattern></defs>'), s.rect(18, 10, 310, 310, 'url(#d2)')
    near((310 / 3.1) ** 2, 10000), s.circle(120, 120, 6, ORANGE, INK), s.circle(230, 210, 6, RED, INK)
    box(s, 380, 30, 300, 70, 'ill without the drink', ORANGE, 15, '1 in 10 000'), box(s, 380, 120, 300, 70, 'the one extra case', RED, 15, '1 more in 10 000'), words(s, 530, 246, 'Every dot is a person. There are 10 000 of them.', 290, 15, GREY, '600'), s.save('think-risk.svg', OUT)

    s = Svg(660, 200, 'Glasses that show only what agrees')
    for i, (t, ok) in enumerate((('he said good morning', 0), ('he came home late', 1), ('he helped with the tyre', 0), ('he has a new phone', 1))):
        box(s, 10, 6 + 48 * i, 220, 40, t, RED if ok else GREY, 14.5), s.line(234, 26 + 48 * i, 300, 100, RED if ok else '#cbd5e1', 2.4, None if ok else '5 5')
    s.circle(346, 100, 38, '#e0f2fe', INK), s.circle(438, 100, 38, '#e0f2fe', INK), s.path('M 384 100 q 8 -12 16 0', INK, 4), arrow(s, 482, 100, 516, 100, RED, 3), box(s, 520, 66, 130, 68, '"I knew it! A thief!"', RED, 15.5), s.save('think-bias.svg', OUT)
    bars('think-table', 'Scores from the decision table', [('stall lamps', 38, GREEN), ('generator', 31, ORANGE), ('street lamps', 29, BLUE)], left=120)
    cycle('think-steps', 'The whole way of thinking', [('1. Ask', 'the right question'), ('2. Open', 'make many ideas'), ('3. Close', 'judge them'), ('4. Try', 'small and cheap'), ('5. Learn', 'and go round')], W=640, H=350, bw=164, bh=68, middle='')


# ------------------------------------------------------------------ 10 human existence
def life():
    s = Svg(700, 300, 'Five roads from one question')
    for x, y, t, c in ((14, 20, 'Conduct', BLUE), (14, 216, 'Values and character', GREEN), (506, 20, 'Politics', ORANGE), (506, 216, 'Religion', PURPLE), (260, 6, 'Meaning', RED)):
        s.line(350, 160, x + 90, y + 28, '#cbd5e1', 14)
    s.circle(350, 170, 62, '#ffffff', INK), person(s, 350, 218, 1.05, BLUE, 1, face='flat')
    for x, y, t, c in ((14, 20, 'Conduct', BLUE), (14, 216, 'Values and character', GREEN), (506, 20, 'Politics', ORANGE), (506, 216, 'Religion', PURPLE), (260, 6, 'Meaning', RED)):
        box(s, x, y, 180, 56, t, c, 16.5)
    s.text(350, 262, 'How should I live?', size=17, weight='700'), s.save('life-roads.svg', OUT)

    s = Svg(720, 200, 'Person, action, result')
    person(s, 110, 116, 1.05, GREEN, 0), arrow(s, 160, 66, 256, 66, INK, 3), box(s, 262, 36, 190, 60, 'the action', BLUE, 17), arrow(s, 458, 66, 520, 66, INK, 3), box(s, 526, 36, 180, 60, 'the result', ORANGE, 17)
    for x, h, t, c in ((110, 'Virtue', 'What would a good person do?', GREEN), (357, 'Duty', 'Is it right in itself?', BLUE), (616, 'Consequences', 'Does it do the most good?', ORANGE)):
        words(s, x, 140, h, 200, 17, c, '700'), words(s, x, 170, t, 190, 14.5)
    s.save('life-three.svg', OUT)
    s = Svg(680, 200, 'Three judges and one answer')
    for i, (t, c) in enumerate((('Result', ORANGE), ('Duty', BLUE), ('Character', GREEN))):
        x = 118 + 222 * i
        person(s, x - 46, 156, 1.1, c, i), box(s, x - 14, 30, 126, 54, 'Give it back', GREEN, 15.5), s.line(x - 30, 100, x, 84, INK, 4), s.text(x - 46, 184, t, size=16, color=c, weight='700')
    s.save('life-ex1.svg', OUT)
    chain('life-values', 'From an instrumental value to an intrinsic one', [('a bus ticket', 'instrumental'), ('the town', 'instrumental'), ('a friend', 'both'), ('happiness', 'intrinsic: the end of the road')], h=84, colors=[BLUE, BLUE, ORANGE, GREEN])
    chain('life-money', 'What for?', [('Money', 'What for?'), ('A house', 'What for?'), ('My family is safe', 'the question stops here')], h=78, W=640, colors=[BLUE, BLUE, GREEN])

    def mean(s, y, a, m, b, x0=60, x1=640):
        c = (x0 + x1) / 2
        s.rect(x0, y - 9, x1 - x0, 18, TINT[RED], RED, 1.4), s.rect(c - 70, y - 9, 140, 18, '#86efac', GREEN, 1.6), s.text(x0 + 60, y - 18, a, size=15.5, color=RED, weight='700'), s.text(c, y - 18, m, size=16, color=GREEN, weight='700'), s.text(x1 - 60, y - 18, b, size=15.5, color=RED, weight='700')
    s = Svg(700, 120, 'The golden mean')
    mean(s, 60, 'cowardice', 'courage', 'recklessness'), s.text(100, 96, 'too little', size=14.5), s.text(600, 96, 'too much', size=14.5), s.save('life-mean.svg', OUT)
    s = Svg(700, 220, 'Three middles')
    mean(s, 50, 'meanness', 'generosity', 'wastefulness'), mean(s, 118, 'false modesty', 'honesty', 'boasting'), mean(s, 186, 'hiding', 'taking part', 'taking over'), s.save('life-ex3.svg', OUT)

    s = Svg(660, 270, 'I, and we')
    person(s, 140, 180, 1.3, BLUE, 1, face='flat'), words(s, 140, 226, '"I think, therefore I am"', 280, 16, BLUE, '700'), s.line(300, 20, 300, 250, '#cbd5e1', 2)
    for i in range(8):
        a = 2 * math.pi * i / 8
        person(s, 480 + 120 * math.cos(a), 132 + 72 * math.sin(a), .56, (GREEN, ORANGE, PURPLE)[i % 3], i)
    person(s, 480, 146, .8, BLUE, 1), words(s, 480, 246, '"I am because we are"', 300, 16, GREEN, '700'), s.save('life-ubuntu.svg', OUT)

    s = Svg(660, 200, 'The social contract')
    [person(s, 60 + 42 * i, 150, .95, (BLUE, GREEN, ORANGE)[i], i) for i in range(3)], s.text(102, 184, 'the people', size=16, weight='700')
    s.path('M 500 74 L 570 36 L 640 74 Z', INK, 2, STONE), [s.rect(510 + 34 * i, 74, 18, 66, '#e2e8f0', INK, 1.6) for i in range(4)], s.rect(498, 140, 144, 12, STONE, INK, 1.6), s.text(570, 184, 'the state', size=16, weight='700')
    arrow(s, 200, 78, 484, 78, BLUE, 3), s.text(342, 66, 'some freedom, and taxes', size=15.5, color=BLUE, weight='700'), arrow(s, 484, 126, 200, 126, GREEN, 3), s.text(342, 150, 'safety, roads, courts', size=15.5, color=GREEN, weight='700'), s.save('life-contract.svg', OUT)
    s = Svg(560, 210, 'One cuts, the other chooses')
    person(s, 80, 176, 1.25, BLUE, 0), person(s, 480, 176, 1.25, ORANGE, 1), s.path('M 280 110 L 280 50 A 60 60 0 0 0 280 170 Z', INK, 2, '#fde68a'), s.path('M 288 110 L 288 50 A 60 60 0 0 1 288 170 Z', INK, 2, '#fbcfe8'), s.line(284, 26, 284, 180, GREY, 3), s.text(80, 202, 'cuts', size=16, color=BLUE, weight='700'), s.text(480, 202, 'chooses first', size=16, color=ORANGE, weight='700'), s.text(284, 202, 'equal', size=16, weight='700'), s.save('life-cake.svg', OUT)
    s = Svg(660, 230, 'Reasons and questions')
    s.line(330, 40, 330, 200, INK, 6), s.line(150, 56, 510, 56, INK, 5), s.line(280, 202, 380, 202, INK, 6)
    for x, L, c in ((150, ('first cause', 'design'), BLUE), (510, ('what caused the cause?', 'order without a planner?'), ORANGE)):
        s.path(f'M {x} 56 L {x - 90} 150 M {x} 56 L {x + 90} 150', INK, 1.6), s.path(f'M {x - 110} 150 Q {x} 200 {x + 110} 150 Z', INK, 2, GOLD), [box(s, x - 96, 74 + 38 * i, 192, 34, t, c, 15) for i, t in enumerate(L)]
    s.text(330, 28, 'both sides must be weighed', size=16, weight='700'), s.save('life-scales.svg', OUT)

    s = Svg(700, 230, 'The problem of evil in standard form')
    for y, t, c in ((12, '1. A perfectly good God would want to stop such evil', BLUE), (60, '2. A God who can do everything could stop it', BLUE), (108, '3. Such evil exists', BLUE), (176, 'So there is no God who is both', PURPLE)):
        box(s, 12, y, 430, 40, t, c, 15)
    s.line(12, 162, 442, 162, INK, 3), box(s, 516, 6, 172, 84, 'free will|growth|our limits', ORANGE, 15.5), arrow(s, 512, 32, 448, 32, ORANGE, 3), s.text(602, 114, 'most answers attack here', size=14, color=ORANGE, weight='700'), s.save('life-evil.svg', OUT)

    s = Svg(700, 230, 'A knife and a person')
    s.text(60, 30, 'A knife', size=16.5, weight='700', anchor='start'), box(s, 60, 42, 150, 52, 'the plan', BLUE, 16), arrow(s, 216, 68, 286, 68, INK, 3), s.path('M 296 60 L 400 60 Q 390 80 296 78 Z', INK, 1.8, STONE), s.rect(400, 58, 56, 20, WOOD, INK, 1.6)
    s.text(60, 136, 'A person', size=16.5, weight='700', anchor='start'), person(s, 100, 216, .72, GREEN, 0), arrow(s, 130, 184, 186, 184, INK, 3)
    for i in range(3):
        box(s, 192 + 112 * i, 160, 88, 46, 'a choice', ORANGE, 15), arrow(s, 282 + 112 * i, 184, 302 + 112 * i, 184, INK, 2.6)
    box(s, 530, 154, 156, 58, 'who you are', GREEN, 16.5), s.save('life-essence.svg', OUT)
    s = Svg(660, 210, 'The clerk had other roads')
    person(s, 70, 156, 1.15, BLUE, 1, face='sad'), s.text(70, 184, 'the clerk', size=15.5, weight='700')
    for y, t, c in ((8, 'obey, and steal', RED), (58, 'refuse', GREEN), (108, 'resign', GREEN), (158, 'report it', GREEN)):
        s.line(112, 100, 330, y + 21, c, 12 if c == RED else 3), box(s, 334, y, 200, 42, t, c, 16)
    words(s, 596, 30, 'easy', 90, 15.5, RED, '700'), words(s, 596, 128, 'hard, but there', 90, 15.5, GREEN, '700'), s.save('life-clerk.svg', OUT)


if __name__ == '__main__':
    logic(), numbers(), what(), syl(), think(), life()
    fal(arg())
    print('GST 102 lessons: every argument and number checked')
