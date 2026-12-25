"""Build and compare the sets in the Sets lesson and the axiomatic set theory lesson, then draw their pictures.

    python3 scripts/diagrams/axioms_132.py

Run from the vault root. A set is a Python frozenset, which is equal to another exactly when the elements are the same, as the
axiom of extensionality says. Output: mathematics/images/axs-*.svg.
"""
import itertools
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mechanics_kit import BLUE, GREEN, GREY, INK, ORANGE, RED, SAND, SKY, WOOD, Pic, arrow  # noqa: E402

E = frozenset()
S = lambda *a: frozenset(a)  # noqa: E731


def power(A):
    return frozenset(frozenset(c) for r in range(len(A) + 1) for c in itertools.combinations(A, r))


def check():
    assert S(1, 2) == S(2, 1, 1) != S(S(1), 2) and S(1, 2) != S(1, 2, E)
    n = [E]
    for _ in range(4):
        n.append(n[-1] | S(n[-1]))
    assert n[1] == S(E) and n[2] == S(E, S(E)) and n[3] == S(n[0], n[1], n[2]) and n[4] == S(*n[:4])
    assert [len(x) for x in n] == [0, 1, 2, 3, 4] and all((n[i] in n[j]) == (i < j) for i in range(5) for j in range(5))
    A = S(E, S(E))
    assert power(A) == S(E, S(E), S(S(E)), A) and len(power(A)) == 4 and len(power(power(A))) == 16
    assert E in S(E) and E <= S(1, 2) and E not in S(1, 2) and S(1) not in S(1, 2)
    assert power(E) == S(E) and power(S(E)) == S(E, S(E)) and len(power(S(1, 2, 3))) == 8
    for r in range(5):  # Russell: from any set, picking the x that are not in themselves never gives an element of it
        for c in itertools.combinations(n, r):
            V = frozenset(c)
            assert frozenset(x for x in V if x not in x) not in V


def check_sets():
    U = set(range(1, 13))
    A, B = {v for v in U if v % 2 == 0}, {v for v in U if v % 3 == 0}
    assert sorted(A | B) == [2, 3, 4, 6, 8, 9, 10, 12] and A & B == {6, 12} and A - B == {2, 4, 8, 10} and U - A == {1, 3, 5, 7, 9, 11}
    assert U - (A | B) == (U - A) & (U - B) == {1, 5, 7, 11}
    assert 18 + 14 - (30 - 5) == 7 and 11 + 7 + 7 + 5 == 30 and 26 + 21 - 9 == 38
    parts = {'R': 11, 'B': 9, 'G': 6, 'RB': 7, 'RG': 5, 'BG': 4, 'RBG': 5}
    n = lambda *k: sum(v for p, v in parts.items() if all(c in p for c in k))  # noqa: E731
    assert (n('R'), n('B'), n('G'), n('R', 'B'), n('R', 'G'), n('B', 'G')) == (28, 25, 20, 12, 10, 9) and 50 - sum(parts.values()) == 3


def ring(s, x, y, r):
    s.add(f'<circle cx="{x}" cy="{y}" r="{r}" fill="none" stroke="{INK}" stroke-width="2"/>')


def draw_sets():
    s = Pic(680, 190, 'The four operations')
    for i, (n, name) in enumerate((('A ∪ B', 'union'), ('A ∩ B', 'intersection'), ('A \\ B', 'difference'), ("A′", 'complement'))):
        x = 10 + 168 * i
        a, b, y, r = x + 60, x + 98, 70, 38
        s.rect(x, 15, 156, 110, ORANGE if i == 3 else '#ffffff', INK, 1.6)
        s.add(f'<defs><clipPath id="o{i}"><circle cx="{a}" cy="{y}" r="{r}"/></clipPath></defs>')
        if i in (0, 2):
            s.circle(a, y, r, ORANGE)
        if i == 0:
            s.circle(b, y, r, ORANGE)
        if i in (1, 2):
            s.add(f'<circle cx="{b}" cy="{y}" r="{r}" fill="{ORANGE if i == 1 else "#ffffff"}" clip-path="url(#o{i})"/>')
        if i == 3:
            s.circle(a, y, r, '#ffffff')
        ring(s, a, y, r), ring(s, b, y, r), s.t(x + 78, 152, n, size=17), s.t(x + 78, 174, name, GREY, 13)
    save(s, 'ops')
    s = Pic(460, 270, 'The numbers 1 to 12')
    s.rect(15, 15, 430, 240, '#ffffff', INK, 1.6), s.circle(175, 130, 95, SKY), s.add(f'<circle cx="290" cy="130" r="95" fill="{WOOD}" fill-opacity=".6"/>'), ring(s, 175, 130, 95), ring(s, 290, 130, 95)
    for v, x, y in ((2, 125, 90), (4, 160, 115), (8, 115, 140), (10, 160, 175), (6, 232, 115), (12, 232, 155), (3, 325, 110), (9, 325, 160), (1, 45, 45), (5, 45, 235), (7, 415, 45), (11, 415, 235)):
        s.t(x, y, str(v))
    s.t(90, 60, 'A', BLUE, 18), s.t(380, 60, 'B', '#b45309', 18), s.t(232, 38, 'U', GREY)
    save(s, 'twelve')
    s = Pic(460, 240, 'Football and draughts')
    s.rect(15, 15, 430, 210, '#ffffff', INK, 1.6), s.circle(175, 125, 78, SKY), s.add(f'<circle cx="275" cy="125" r="78" fill="{WOOD}" fill-opacity=".6"/>'), ring(s, 175, 125, 78), ring(s, 275, 125, 78)
    s.t(140, 132, '11', size=20), s.t(225, 132, '7', RED, 20), s.t(312, 132, '7', size=20), s.t(410, 205, '5', size=20), s.t(120, 38, 'football, 18', BLUE, 13), s.t(330, 38, 'draughts, 14', '#b45309', 13)
    save(s, 'class')
    s = Pic(480, 380, 'Three goods')
    s.rect(15, 15, 450, 350, '#ffffff', INK, 1.6)
    for x, y, c in ((185, 145, SKY), (295, 145, WOOD), (240, 235, '#bbf7d0')):
        s.add(f'<circle cx="{x}" cy="{y}" r="98" fill="{c}" fill-opacity=".55" stroke="{INK}" stroke-width="2"/>')
    for v, x, y in ((11, 140, 125), (9, 340, 125), (6, 240, 300), (7, 240, 110), (5, 172, 215), (4, 308, 215), (3, 430, 340)):
        s.t(x, y, str(v), size=19)
    s.t(240, 185, '5', RED, 21), s.t(80, 50, 'rice, 28', BLUE, 13.5), s.t(400, 50, 'beans, 25', '#b45309', 13.5), s.t(105, 335, 'garri, 20', GREEN, 13.5)
    save(s, 'traders')


def save(s, n):
    s.save('axs-' + n + '.svg', 'mathematics/images')


def bag(s, x, y, w, h, fill=WOOD):
    s.add(f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="{min(w, h) * .28:.1f}" fill="{fill}" fill-opacity=".55" stroke="{INK}" stroke-width="2"/>')


def num(s, n, x, y, u):
    """The number n as nested bags, with its middle at (x, y). u is the size of an empty bag."""
    W = width(n, u)
    H = u * (1 + .5 * n)
    bag(s, x - W / 2, y - H / 2, W, H, (WOOD, SKY, '#bbf7d0', '#fecaca')[n])
    q = x - W / 2 + u * .35
    for i in range(n):
        w = width(i, u)
        num(s, i, q + w / 2, y, u)
        q += w + u * .3


def width(n, u):
    return u if n == 0 else u * .7 + sum(width(i, u) for i in range(n)) + u * .3 * (n - 1)


def two(s, x, y, a, b, c):
    s.add(f'<ellipse cx="{x}" cy="{y}" rx="95" ry="62" fill="{c}" fill-opacity=".45" stroke="{INK}" stroke-width="2"/>'), s.t(x, y - 6, a, size=13.5), s.t(x, y + 16, b, size=13.5)


def draw():
    s = Pic(560, 230, 'The barber')
    two(s, 125, 115, 'he shaves', 'himself', SKY), two(s, 435, 115, "he doesn't", 'shave himself', '#fecaca')
    s.path('M 190 62 Q 280 12 366 58', RED, 2.6), arrow(s, 350, 48, 367, 59, RED), s.t(280, 26, "so the barber doesn't", RED, 13)
    s.path('M 366 172 Q 280 218 194 172', RED, 2.6), arrow(s, 210, 182, 193, 171, RED), s.t(280, 218, 'so the barber does', RED, 13)
    save(s, 'barber')
    s = Pic(560, 170, 'Building sets')
    for x, n, lab in ((80, 0, 'empty'), (240, 1, 'holds the empty set'), (440, 2, 'holds both')):
        num(s, n, x, 75, 42), s.t(x, 150, lab, GREY, 13)
    arrow(s, 112, 75, 190, 75, INK), arrow(s, 290, 75, 350, 75, INK)
    save(s, 'build')
    s = Pic(460, 300, 'The axiom of separation')
    s.add(f'<ellipse cx="230" cy="80" rx="190" ry="60" fill="{SKY}" stroke="{INK}" stroke-width="2"/>'), s.t(56, 32, 'A', size=17)
    for i, (x, y) in enumerate(((100, 80), (150, 55), (160, 105), (215, 78), (265, 50), (280, 105), (330, 70), (370, 95))):
        s.ball(x, y, 12, fill=ORANGE if i % 2 else '#d1d5db')
    s.line(110, 170, 350, 170, INK, 3, '12 8'), s.t(362, 175, 'the property', INK, 13, 'start')
    for x in (170, 210, 250, 290):
        arrow(s, x, 148, x, 200, ORANGE, 2), s.ball(x, 240, 12, fill=ORANGE)
    bag(s, 145, 215, 170, 50, '#ffedd5'), [s.ball(x, 240, 12, fill=ORANGE) for x in (170, 210, 250, 290)], s.t(230, 288, 'the new set', GREY, 13)
    save(s, 'sieve')
    s = Pic(600, 180, 'Which are the same?')
    for i, (n, items) in enumerate((('A', '12'), ('B', '21'), ('C', '[2'), ('D', '12_'))):
        x = 85 + 145 * i
        bag(s, x - 58, 30, 116, 85, SKY if i < 2 else WOOD), s.t(x, 145, n, size=17)
        for j, c in enumerate(items):
            X = x + 36 * (j - (len(items) - 1) / 2)
            if c == '[':
                bag(s, X - 17, 54, 34, 36, '#ffffff'), s.t(X, 78, '1', size=17)
            elif c == '_':
                bag(s, X - 12, 60, 24, 24, '#ffffff')
            else:
                s.t(X, 79, c, size=20)
    s.t(157, 78, '=', GREEN, 24)
    save(s, 'ex1')
    s = Pic(620, 180, 'Numbers made of nothing')
    for x, n in ((40, 0), (125, 1), (262, 2), (478, 3)):
        num(s, n, x, 78, 30), s.t(x, 168, str(n), size=18)
    save(s, 'ex2')
    s = Pic(600, 290, 'Four subsets')
    a, b = '∅', '{∅}'
    s.t(300, 28, f'A has {a} and {b}'), s.t(172, 82, f'take {a}', GREEN, 13), s.t(430, 82, f'leave {a}', RED, 13)
    for x, d, c in ((160, 1, GREEN), (440, 0, RED)):
        arrow(s, 300, 42, x, 120, c, 2), s.circle(x, 128, 6, INK)
        for x2, e, c2 in ((x - 75, 1, GREEN), (x + 75, 0, RED)):
            arrow(s, x, 134, x2, 215, c2, 2), s.t(x + (x2 - x) * .5 + (-12 if e else 12), 168, ('take ' if e else 'leave ') + b, c2, 13, 'end' if e else 'start')
            s.t(x2, 242, {(1, 1): '{∅, {∅}}', (1, 0): '{∅}', (0, 1): '{{∅}}', (0, 0): '∅'}[d, e], size=17)
    s.t(300, 278, 'four subsets', GREY, 13)
    save(s, 'ex3')
    s = Pic(420, 270, 'No set of all sets')
    s.circle(210, 135, 120, SKY, INK), s.t(120, 80, 'V', size=18), s.circle(235, 150, 62, '#fecaca', INK), s.t(235, 135, 'R', size=18), s.t(235, 165, 'is R in R?', RED, 13)
    save(s, 'ex4')
    s = Pic(440, 260, 'An intersection')
    s.add('<defs><clipPath id="c"><circle cx="170" cy="125" r="100"/></clipPath></defs>'), s.circle(170, 125, 100, SKY, INK), s.circle(280, 125, 100, '#ffffff', 'none'), s.add(f'<circle cx="280" cy="125" r="100" fill="{ORANGE}" fill-opacity=".6" clip-path="url(#c)"/>')
    for x in (170, 280):
        s.add(f'<circle cx="{x}" cy="125" r="100" fill="none" stroke="{INK}" stroke-width="2"/>')
    s.t(110, 130, 'A', size=18), s.t(340, 130, 'B', size=18), s.t(225, 130, 'kept', size=14), s.t(225, 250, 'start in A, keep what is also in B', GREY, 13)
    save(s, 'ex5')


if __name__ == '__main__':
    check(), check_sets(), draw(), draw_sets()
    print('axioms: every set holds')
