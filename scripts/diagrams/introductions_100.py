"""Check the numbers in the introductions to physics and chemistry (lesson 00 of each), then draw their pictures.

    python3 scripts/diagrams/introductions_100.py

Run from the vault root. Output: physics/images/int-*.svg and chemistry/images/c00-*.svg.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import society_kit as K  # noqa: E402
from chem_kit import BLUE, GREEN, GREY, INK, ORANGE, PURPLE, RED, S, WATER, ball, beaker, bond, fit, flame, mol, u  # noqa: E402
from society_kit import person  # noqa: E402
from waves_104 import car, curve, speaker  # noqa: E402

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')
PHY, CHE = (os.path.join(ROOT, d, 'images') for d in ('physics', 'chemistry'))


def save(s, where, name):
    fit(s)
    s.save(name + '.svg', where)


def kit(f, where, *a, **k):
    K.OUT = where
    f(*a, **k)


def check():
    t = open(os.path.join(ROOT, 'physics/00-introduction-to-physics.md')).read()
    for want, got in (('1020', 340 * 3), ('1700', 340 * 5), ('20', 600 / 30), ('8 m/s', 100 / 12.5)):
        assert want in t and abs(float(want.split()[0]) - got) < 1e-9, want


def pot(s, x, y):
    """A pot whose bottom middle is at (x, y), on two flames, with a lid that steam pushes up."""
    s.rect(x - 70, y - 80, 140, 80, '#94a3b8', INK, 2.4), s.rect(x - 64, y - 60, 128, 54, WATER)
    s.line(x - 92, y - 62, x - 70, y - 62, INK, 7), s.line(x + 70, y - 62, x + 92, y - 62, INK, 7)
    s.poly([(x - 76, y - 98), (x + 76, y - 110), (x + 76, y - 102), (x - 76, y - 90)], '#64748b', INK), s.circle(x - 1, y - 112, 7, '#1f2937', INK)
    for d in (-36, 0, 36):
        flame(s, x + d, y + 46)
    s.line(x - 90, y + 48, x + 90, y + 48, INK, 5)


def physics():
    s = S(660, 300, 'A pot on the fire')
    pot(s, 320, 210), s.line(362, 190, 432, 70, '#cbd5e1', 7)
    s.t(446, 66, 'hot spoon', RED, 15, 'start')
    for x0 in (222, 206):
        s.path(f'M {x0} 116 q -10 -12 0 -24 q 10 -12 0 -24', GREY, 2.6)
    s.t(196, 58, 'steam pushes', GREY, 15, 'end')
    for r in (18, 30, 42):
        s.path(f'M {424 + r} {118 - r * .6} q {r * .35} {r * .6} 0 {r * 1.2}', PURPLE, 2.6)
    s.t(486, 124, 'sound', PURPLE, 15, 'start')
    s.arr(150, 236, 0, 90, None, ORANGE), s.t(140, 241, 'heat goes in', ORANGE, 15, 'end')
    s.arr(410, 236, 0, 80, None, BLUE), s.t(500, 241, 'light', BLUE, 15, 'start'), save(s, PHY, 'int-pot')

    s = S(640, 220, 'Matter and energy')
    s.rect(20, 20, 220, 170, '#dbeafe', BLUE, 2), s.t(130, 46, 'matter', BLUE, 18), s.rect(400, 20, 220, 170, '#fef3c7', ORANGE, 2), s.t(510, 46, 'energy', ORANGE, 18)
    s.circle(66, 120, 22, '#94a3b8', INK), s.t(66, 168, 'stone', INK, 14), beaker(s, 108, 142, 44, 50), s.t(130, 168, 'water', INK, 14), person(s, 198, 146, .75), s.t(198, 168, 'you', INK, 14)
    flame(s, 446, 142, 1.5), s.t(446, 168, 'heat', INK, 14), s.circle(510, 112, 16, '#fde047', ORANGE), s.t(510, 168, 'light', INK, 14), car(s, 574, 136, k=.55), s.t(574, 168, 'motion', INK, 14)
    s.arr(392, 88, 180, 140, None, INK), s.arr(248, 128, 0, 140, None, INK), s.t(320, 76, 'heats, moves', INK, 14), s.t(320, 152, 'stores, carries', INK, 14), save(s, PHY, 'int-what')

    kit(K.cycle, PHY, 'int-method', 'How a rule is found', [('1. Look', 'something odd'), ('2. Guess', 'a hypothesis'), ('3. Measure', 'change one thing'), ('4. Write the rule', 'a formula'), ('5. Test again', 'does it hold?')])

    s = S(640, 170, 'Distance, time and speed')
    person(s, 60, 116, .9), s.line(30, 118, 430, 118, INK, 3), person(s, 390, 116, .9, shirt='#93c5fd'), s.arr(100, 70, 0, 240, None, RED), s.t(220, 58, '12.5 s', RED, 16)
    s.dim(60, 140, 390, 140, '', 0), s.t(225, 162, '100 m', BLUE, 16), s.t(540, 70, '100 ÷ 12.5', INK, 18), s.t(540, 104, '= 8 m/s', GREEN, 22), save(s, PHY, 'int-formula')

    s = S(700, 230, 'How far is the storm?')
    s.line(20, 180, 680, 180, INK, 3), person(s, 80, 178, 1)
    for a, b, r in ((560, 48, 26), (592, 40, 32), (626, 50, 26)):
        s.circle(a, b, r, '#64748b')
    s.poly([(596, 72), (576, 122), (592, 122), (578, 178), (616, 108), (598, 108), (612, 72)], '#fde047', ORANGE)
    for r in (40, 70, 100):
        s.path(f'M {560 - r} {150 - r * .4} q {-r * .22} {r * .4} 0 {r * .8}', PURPLE, 2.6)
    s.arr(440, 130, 180, 300, None, PURPLE), s.t(290, 118, 'sound: 340 m each second, for 3 s', PURPLE, 15), s.dim(80, 200, 596, 200, '', 0), s.t(338, 222, '340 × 3 = 1020 m', INK, 16), save(s, PHY, 'int-storm')

    s = S(720, 210, 'Three ideas')
    for i, (h, c) in enumerate((('energy changes form', ORANGE), ('particles move', RED), ('waves carry energy', BLUE))):
        s.rect(12 + 236 * i, 12, 224, 180, '#f8fafc', c, 2), s.t(124 + 236 * i, 38, h, c, 16)
    s.rect(32, 84, 40, 50, '#fca5a5', INK, 2), s.t(52, 158, 'petrol', INK, 14), s.arr(80, 108, 0, 34, None, INK), car(s, 166, 124, k=.7), s.t(166, 158, 'motion + heat', INK, 14)
    s.rect(288, 60, 144, 92, '#eff6ff', INK, 2)
    for x, y, a in ((312, 84, 40), (352, 128, 160), (396, 90, 250), (330, 136, 300), (410, 134, 100), (366, 80, 330)):
        s.arr(x, y, a, 18, None, GREY, w=1.8), s.circle(x, y, 6, RED, INK)
    s.t(360, 176, 'hotter = faster', INK, 14)
    curve(s, lambda x: 100 - 20 * math.sin((x - 505) / 12), 505, 670), s.arr(530, 142, 0, 110, None, BLUE), s.t(588, 172, 'energy goes on', INK, 14), save(s, PHY, 'int-ideas')

    road(PHY, 'int-road', [('measuring', GREY), ('heat', RED), ('solids and fluids', BLUE), ('oscillations', PURPLE), ('waves and sound', GREEN), ('light', ORANGE), ('the lab', INK)])
    kit(K.columns, PHY, 'int-uses', 'What is built with it', [('heat', RED, ['engine']), ('flow', BLUE, ['water pipe']), ('oscillation', PURPLE, ['car spring']), ('waves', GREEN, ['radio']), ('light', ORANGE, ['camera'])])
    kit(K.chain, PHY, 'int-study', 'How to solve a problem', [('sketch', 'draw it'), ('known', 't = 3.0 s, d = ?'), ('formula', 'v = d/t'), ('answer', '1020 m'), ('check', 'makes sense?')], W=800)


def road(where, name, steps):
    """Steps that go up from left to right."""
    n = len(steps)
    w, k = 690 / n, 150 / n
    s = S(720, 230, 'The road ahead')
    for i, (t, c) in enumerate(steps):
        h = 46 + k * i
        s.rect(15 + w * i, 214 - h, w, h, c, '#ffffff', 2), s.t(15 + w * (i + .5), 236 - h, str(i + 1), '#ffffff', 16)
        ws = t.split() if len(t) * 7.6 > w - 6 else [t]
        for j, q in enumerate(ws):
            s.t(15 + w * (i + .5), 206 - h - 16 * (len(ws) - 1 - j), q, c, 14)
    save(s, where, name)


def chemistry():
    s = S(680, 200, 'Puff-puff')
    for x, h, t in ((110, 14, 'mixed'), (330, 44, 'risen: full of gas')):
        s.path(f'M {x - 62} 112 Q {x} {112 - 2 * h} {x + 62} 112 Z', INK, 2, '#fef3c7')
        s.path(f'M {x - 72} 112 L {x + 72} 112 Q {x + 60} 164 {x} 166 Q {x - 60} 164 {x - 72} 112 Z', INK, 2.4, '#93c5fd'), s.t(x, 190, t, INK, 15)
    for a, b in ((300, 100), (322, 88), (346, 96), (334, 104), (364, 104)):
        s.circle(a, b, 4, '#ffffff', GREY)
    s.arr(200, 130, 0, 44, None, INK), s.arr(420, 130, 0, 44, None, INK)
    for a, b in ((520, 140), (562, 142), (604, 140), (541, 108), (583, 108)):
        s.circle(a, b, 21, '#b45309', INK)
    s.t(562, 190, 'fried: new brown substances', INK, 15), save(s, CHE, 'c00-puff')

    s = S(720, 190, 'Three questions of chemistry')
    for i, (h, c) in enumerate((('What is in it?', BLUE), ('How is it joined?', PURPLE), ('How does it change?', RED))):
        s.rect(12 + 236 * i, 12, 224, 160, '#f8fafc', c, 2), s.t(124 + 236 * i, 40, h, c, 16)
    ball(s, 70, 106, 'H', 20), ball(s, 114, 106, 'H', 20), ball(s, 174, 106, 'O', 20)
    mol(s, 360, 94, [('O', 0, 0), ('H', -34, 28), ('H', 34, 28)], [(0, 1, 1), (0, 2, 1)])
    s.line(520, 130, 566, 86, '#94a3b8', 9), s.t(540, 158, 'iron', INK, 14), s.arr(580, 108, 0, 34, None, INK), s.line(634, 130, 680, 86, '#b45309', 9), s.t(656, 158, 'rust', INK, 14), save(s, CHE, 'c00-what')

    s = S(680, 250, 'Graphite and diamond')
    for k in range(3):
        y0 = 60 + 52 * k
        for i in range(5):
            x = 40 + 48 * i
            P = [(x, y0), (x + 16, y0 - 10), (x + 40, y0 - 10), (x + 56 - 8, y0), (x + 32, y0 + 10), (x + 8, y0 + 10)]
            s.poly(P, '#e2e8f0', INK, 1.6)
            for a, b in P:
                s.circle(a, b, 3.6, '#1f2937')
    s.arr(292, 60, 0, 44, None, RED), s.t(314, 90, 'slides', RED, 14), s.t(160, 204, 'graphite: flat sheets', INK, 16), s.t(160, 230, 'soft and black', GREY, 14)
    # one carbon with its four partners, and their partners
    c = (520, 104)
    arms = [(0, -46), (-52, 14), (52, 14), (8, 44)]
    for dx, dy in arms:
        p = (c[0] + dx, c[1] + dy)
        bond(s, *c, *p)
        for ex, ey in arms:
            if (ex * dx + ey * dy) > 1500 or (ex * dx + ey * dy) < -300:
                continue
            q = (p[0] + ex * .7, p[1] + ey * .7)
            s.line(*p, *q, GREY, 2), s.circle(*q, 6, '#64748b', INK)
        s.circle(*p, 10, '#1f2937', INK)
    s.circle(*c, 13, RED, INK), s.t(520, 204, 'diamond: held on all sides', INK, 16), s.t(520, 230, 'the hardest stone', GREY, 14), save(s, CHE, 'c00-carbon')

    s = S(700, 200, 'Physical or chemical?')
    s.rect(12, 12, 330, 172, '#eff6ff', BLUE, 2), s.t(177, 38, 'physical: still water', BLUE, 16), s.rect(358, 12, 330, 172, '#fef2f2', RED, 2), s.t(523, 38, 'chemical: new substances', RED, 16)
    s.poly([(50, 90), (66, 74), (116, 74), (116, 122), (100, 138), (50, 138)], '#bfdbfe', INK), s.poly([(50, 90), (100, 90), (100, 138), (50, 138)], '#dbeafe', INK), s.t(83, 164, 'ice', INK, 14), s.arr(140, 108, 0, 50, None, INK), beaker(s, 220, 140, 76, 62), s.t(258, 164, 'water', INK, 14)
    for k in range(3):
        s.rect(388 + 8 * k, 126 - 16 * k, 78 - 16 * k, 14, '#b45309', INK, 1.8)
    s.t(427, 164, 'wood', INK, 14), s.arr(486, 108, 0, 50, None, INK), flame(s, 510, 98, .8), s.path('M 570 140 Q 604 108 638 140 Z', INK, 1.8, '#9ca3af'), s.t(604, 164, 'ash', INK, 14)
    for x in (590, 610):
        s.path(f'M {x} 112 q -8 -10 0 -20 q 8 -10 0 -20', GREY, 2.4)
    s.t(652, 84, 'gas', GREY, 14), save(s, CHE, 'c00-change')

    s = S(700, 210, 'Three ways to see water')
    beaker(s, 66, 146, 90, 104, .7), s.t(111, 184, 'what you see', INK, 15), s.rect(258, 34, 184, 118, '#eff6ff', BLUE, 2)
    for x, y, a in ((292, 68, 0), (350, 62, 1), (408, 74, 2), (306, 122, 3), (366, 118, .6), (418, 128, 1.6)):
        P = [('O', 0, 0)] + [('H', round(17 * math.cos(a + d), 1), round(17 * math.sin(a + d), 1)) for d in (-.91, .91)]
        mol(s, x, y, P, [(0, 1, 1), (0, 2, 1)], r=10, lab=False)
    s.t(350, 184, 'the particles', INK, 15), s.t(582, 106, u('H2O'), RED, 40), s.t(582, 184, 'the symbols', INK, 15), s.arr(182, 94, 0, 54, None, GREY), s.arr(462, 94, 0, 54, None, GREY), save(s, CHE, 'c00-three')

    s = S(720, 210, 'Three ideas of chemistry')
    for i, (h, c) in enumerate((('atoms change partners', BLUE), ('electrons join atoms', RED), ('towards the stable', GREEN))):
        s.rect(12 + 236 * i, 12, 224, 180, '#f8fafc', c, 2), s.t(124 + 236 * i, 38, h, c, 16)
    A, B = '#93c5fd', '#fca5a5'
    for x, y, c in ((40, 88, A), (66, 88, A), (40, 132, B), (66, 132, B), (152, 88, A), (178, 88, B), (152, 132, A), (178, 132, B)):
        s.circle(x, y, 13, c, INK)
    s.arr(90, 110, 0, 40, None, INK), s.t(124, 176, 'four before, four after', INK, 14)
    for x, c in ((330, A), (390, B)):
        s.circle(x, 104, 38, 'none', INK), s.circle(x, 104, 12, c, INK)
    for y in (97, 111):
        s.circle(360, y, 5, RED, INK)
    s.t(360, 176, 'a shared pair', INK, 14)
    s.path('M 506 76 Q 560 76 588 120 Q 606 146 676 146', INK, 3), s.circle(526, 64, 12, GREEN, INK), s.arr(548, 60, 325, 50, None, GREEN), s.circle(650, 133, 12, '#bbf7d0', INK), s.t(596, 176, 'energy comes out', INK, 14), save(s, CHE, 'c00-ideas')

    road(CHE, 'c00-road', [('atoms and bonds', BLUE), ('reactions', RED), ('the elements', PURPLE), ('organic chemistry', GREEN)])
    kit(K.columns, CHE, 'c00-uses', 'What it is for', [('solids', GREY, ['steel, glass']), ('heat', RED, ['fuel']), ('cells', GREEN, ['battery']), ('acids', BLUE, ['clean water']), ('carbon', PURPLE, ['plastic'])])

    s = S(720, 210, 'Three dangers')
    for i, t in enumerate(('water into acid', 'bleach + toilet cleaner', 'generator indoors')):
        x = 12 + 236 * i
        s.rect(x, 12, 224, 180, '#fef2f2', RED, 2), s.t(x + 112, 180, t, INK, 15)
    beaker(s, 90, 154, 74, 70, .5, '#fde68a'), s.t(127, 142, 'acid', INK, 14), s.path('M 176 44 Q 134 46 130 108', BLUE, 5)
    for a in (110, 128, 52, 70):
        s.arr(127 + 40 * math.cos(math.radians(a)), 106, a, 34, None, ORANGE, w=2)
    for x, c, t in ((308, '#dbeafe', 'bleach'), (384, '#bbf7d0', 'cleaner')):
        s.rect(x, 96, 34, 50, c, INK, 2), s.rect(x + 10, 84, 14, 12, c, INK, 2), s.t(x + 17, 162, t, INK, 13)
    s.arr(346, 104, 60, 28, None, INK, w=2), s.arr(380, 104, 120, 28, None, INK, w=2), s.t(363, 62, 'chlorine gas', RED, 15)
    s.poly([(508, 86), (596, 34), (684, 86)], '#fecaca', INK), s.rect(520, 86, 152, 72, '#ffffff', INK, 2), s.rect(536, 118, 58, 32, '#fbbf24', INK, 2), s.t(630, 112, 'CO', RED, 20), s.t(630, 136, 'no smell', RED, 13), save(s, CHE, 'c00-safe')


if __name__ == '__main__':
    check(), physics(), chemistry()
    print('numbers found, pictures drawn')
