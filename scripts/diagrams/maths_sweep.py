"""Draw the pictures added in the mathematics picture sweep (from 2026-12-09), and check their numbers.

    python3 scripts/diagrams/maths_sweep.py      # run from the vault root

The sweep (scripts/missing-pictures.py) found maths lessons with no pictures and equation blocks
with no picture beside them. This script draws the pictures for them. Every number a picture
shows is computed here and asserted against the value the lesson prints.
Output: mathematics/images/sweep-*.svg.

Batch 1 (2026-12-09): 01-core foundations, number bases, indices and logarithms, sets, linear
equations.
Batch 2 (2026-12-09): 02-discrete-math.
Batch 3a (2026-12-09): 03-geometry-trigonometry, deductive, circle and coordinate geometry.
Batch 3b (2026-12-09): 03-geometry-trigonometry, trigonometry, mensuration, latitude and longitude,
3D analytic geometry.
Batch 4 (2026-12-09): 04-linear-algebra, matrices, vectors 2–4, elimination, vector spaces, linear
transformations, eigenvalues.
Batch 5 (2026-12-09): 05-probability-statistics.
Batch 6a (2026-12-09): 06-calculus, calculus 1.
Batch 6b (2026-12-09): 06-calculus, calculus 2 and 3.
"""
import math
import os
import sys
from fractions import Fraction as Fr

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from svgkit import INK, Svg  # noqa: E402

OUT = os.path.join('mathematics', 'images')
BLUE, ORANGE, GREEN, PURPLE, RED, GREY = '#2563eb', '#f59e0b', '#059669', '#7c3aed', '#dc2626', '#6b7280'
LIGHT = '#e5e7eb'


def sup(n):
    return str(n).translate(str.maketrans('-0123456789', '⁻⁰¹²³⁴⁵⁶⁷⁸⁹'))


def arrow(s, x1, y1, x2, y2, col=INK, w=2):
    s.line(x1, y1, x2, y2, color=col, width=w)
    a = math.atan2(y2 - y1, x2 - x1)
    for d in (0.45, -0.45):
        s.line(x2, y2, x2 - 9 * math.cos(a + d), y2 - 9 * math.sin(a + d), color=col, width=w)


def box(s, x, y, w, h, text, col=BLUE, size=13, sub=None, tcol=INK):
    s.rect(x, y, w, h, col, opacity=0.14, stroke=col, width=1.5)
    s.text(x + w / 2, y + (h / 2 + 5 if not sub else h / 2 - 3), text, size=size, weight='bold', color=tcol)
    if sub:
        s.text(x + w / 2, y + h / 2 + 15, sub, size=11, color=GREY)


class Plot:
    """Data axes: x from xr, y from yr, into the pixel box with bottom-left (x0, y0)."""

    def __init__(self, s, x0, y0, w, h, xr, yr):
        self.s, self.x0, self.y0, self.w, self.h, self.xr, self.yr = s, x0, y0, w, h, xr, yr

    def X(self, x):
        return self.x0 + (x - self.xr[0]) / (self.xr[1] - self.xr[0]) * self.w

    def Y(self, y):
        return self.y0 - (y - self.yr[0]) / (self.yr[1] - self.yr[0]) * self.h

    def axes(self, xt=(), yt=(), xl='', yl=''):
        s = self.s
        s.line(self.x0, self.y0, self.x0 + self.w, self.y0, color=INK, width=1.5)
        s.line(self.x0, self.y0, self.x0, self.y0 - self.h, color=INK, width=1.5)
        for t in xt:
            s.line(self.X(t), self.y0, self.X(t), self.y0 + 5)
            s.text(self.X(t), self.y0 + 18, f'{t:g}', 11, GREY)
        for t in yt:
            s.line(self.x0 - 5, self.Y(t), self.x0, self.Y(t))
            s.text(self.x0 - 8, self.Y(t) + 4, f'{t:g}', 11, GREY, 'end')
        if xl:
            s.text(self.x0 + self.w / 2, self.y0 + 36, xl, 12, INK)
        if yl:
            s.text(self.x0 - 10, self.y0 - self.h - 10, yl, 12, INK, 'start')

    def curve(self, f, col, a, b, n=200, w=2.5):
        pts = [(a + (b - a) * i / n) for i in range(n + 1)]
        d = 'M ' + ' L '.join(f'{self.X(x):.1f} {self.Y(f(x)):.1f}' for x in pts)
        self.s.path(d, col, w)

    def dot(self, x, y, col, r=5):
        self.s.circle(self.X(x), self.Y(y), r, col)


# ---------------- Number systems ----------------

def number_systems():
    # the nest N in Z in Q in R, with each example in the smallest system that holds it
    def smallest(v):
        if isinstance(v, str):
            return 'R'
        if isinstance(v, Fr) and v.denominator != 1:
            return 'Q'
        return 'N' if v >= 0 else 'Z'
    ex = {'3': 3, '0': 0, '−5': -5, '−2': -2, '1/2': Fr(1, 2), '3/4': Fr(3, 4), '−7/2': Fr(-7, 2),
          '√2': 'irr', 'π': 'irr', 'e': 'irr'}
    where = {k: smallest(v) for k, v in ex.items()}
    assert where == {'3': 'N', '0': 'N', '−5': 'Z', '−2': 'Z', '1/2': 'Q', '3/4': 'Q', '−7/2': 'Q',
                     '√2': 'R', 'π': 'R', 'e': 'R'}
    s = Svg(560, 330, 'The number systems nest inside each other: natural numbers N (0, 3) inside the integers Z, '
                      'which add negatives (−5, −2), inside the rationals Q, which add fractions (1/2, 3/4, −7/2), '
                      'inside the reals R, which add the irrationals (√2, π, e). N ⊂ Z ⊂ Q ⊂ R')
    rings = [('R', 'real numbers: fill the gaps', PURPLE, 20, 30, 520, 280),
             ('Q', 'rational numbers p/q: add fractions', GREEN, 50, 70, 340, 225),
             ('Z', 'integers: add negatives', ORANGE, 75, 110, 210, 170),
             ('N', 'natural numbers: counting', BLUE, 100, 150, 130, 90)]
    for name, label, col, x, y, w, h in rings:
        s.rect(x, y, w, h, col, opacity=0.10, stroke=col, width=2)
        s.text(x + 10, y + 20, f'{name}  {label}', 12, col, 'start', 'bold')
    spots = {'N': [(140, 210, '0'), (190, 210, '3')], 'Z': [(140, 266, '−5'), (200, 266, '−2')],
             'Q': [(320, 140, '1/2'), (330, 200, '3/4'), (320, 260, '−7/2')],
             'R': [(430, 120, '√2'), (440, 190, 'π'), (430, 255, 'e')]}
    for sysname, pts in spots.items():
        for x, y, t in pts:
            assert where[t] == sysname
            s.text(x, y, t, 17, INK, 'middle', 'bold')
    s.save('sweep-number-systems-nest.svg', OUT)

    # decimals: long division remainders stop (1/4) or repeat (1/3); irrationals neither
    def digits(p, q, n=6):
        out, rems = [], []
        r = p % q
        for _ in range(n):
            if r == 0:
                break
            rems.append(r)
            r *= 10
            out.append(r // q)
            r %= q
        return out, rems
    d4, r4 = digits(1, 4)
    d3, r3 = digits(1, 3)
    assert d4 == [2, 5] and r4 == [1, 2]
    assert d3 == [3] * 6 and r3 == [1] * 6
    assert abs(math.sqrt(2) - 1.41421356) < 1e-8
    s = Svg(580, 300, 'Why a rational number terminates or repeats. 1/4 by long division: remainders 1, 2, then 0, so it '
                      'stops at 0.25. 1/3: the remainder is 1 every time, so the digit 3 repeats forever, 0.333… '
                      'An irrational number such as √2 = 1.41421356… neither stops nor repeats')
    rows = [('1/4', '0.', d4, r4, 'remainder reaches 0: the decimal stops', GREEN),
            ('1/3', '0.', d3, r3, 'remainder 1 comes back: the digits repeat', ORANGE)]
    for i, (lab, lead, ds, rs, note, col) in enumerate(rows):
        y = 50 + i * 95
        s.text(20, y + 22, lab, 18, INK, 'start', 'bold')
        s.text(70, y + 22, '=  0.', 16, INK, 'start')
        for j, dg in enumerate(ds):
            box(s, 120 + j * 44, y, 38, 34, str(dg), col, 16)
            s.text(139 + j * 44, y + 52, f'r {rs[j]}', 11, GREY)
        if lab == '1/4':
            box(s, 120 + len(ds) * 44, y, 38, 34, '0', LIGHT, 13, tcol=GREY)
            s.text(139 + len(ds) * 44, y + 52, 'r 0', 11, GREEN, 'middle', 'bold')
        else:
            s.text(120 + len(ds) * 44 + 6, y + 23, '…', 18, INK, 'start')
        s.text(20, y + 74, note, 12, col, 'start', 'bold')
    y = 245
    s.text(20, y, '√2  =  1.41421356…', 17, PURPLE, 'start', 'bold')
    s.text(20, y + 24, 'irrational: never stops and never falls into a repeating block', 12, PURPLE, 'start', 'bold')
    s.save('sweep-number-systems-decimals.svg', OUT)


# ---------------- Variables ----------------

def variables():
    f = lambda x: x + 5
    assert f(3) == 8 and f(20) == 25
    s = Svg(560, 210, 'A variable as a slot in a machine: the expression x + 5 takes whatever value x stands for and '
                      'adds 5. Put in x = 3 and out comes 8; put in x = 20 and out comes 25. The rule stays the same; '
                      'only the value in the slot changes')
    for i, x in enumerate((3, 20)):
        y = 40 + i * 85
        box(s, 30, y, 90, 50, f'x = {x}', BLUE, 16)
        arrow(s, 125, y + 25, 205, y + 25)
        box(s, 210, y, 150, 50, 'x + 5', PURPLE, 18, sub='the rule')
        arrow(s, 365, y + 25, 445, y + 25)
        box(s, 450, y, 80, 50, str(f(x)), GREEN, 18)
    s.text(280, 200, 'x is a name for a value; the value can change, the rule does not', 12, GREY)
    s.save('sweep-variables-machine.svg', OUT)


# ---------------- Algebraic manipulation ----------------

def algebraic_manipulation():
    # 2x + 4 = 10 -> 2x = 6 -> x = 3, kept balanced by doing the same to both sides
    steps = [('2x + 4', '10', 'start'), ('2x', '6', 'take 4 from both sides'), ('x', '3', 'halve both sides')]
    assert 10 - 4 == 6 and 6 / 2 == 3 and 2 * 3 + 4 == 10
    s = Svg(600, 300, 'Algebraic manipulation keeps an equation balanced: 2x + 4 = 10. Take 4 from both sides: 2x = 6. '
                      'Halve both sides: x = 3. Check: 2 × 3 + 4 = 10. The same move on both sides never changes the '
                      'answer; the rearranged V = IR gives I = V/R and R = V/I the same way')
    for i, (left, right, note) in enumerate(steps):
        cx = 100 + i * 200
        s.line(cx - 80, 150, cx + 80, 150, color=INK, width=3)
        s.path(f'M {cx} 150 L {cx - 14} 180 L {cx + 14} 180 Z', INK, 1.5, fill=LIGHT)
        box(s, cx - 78, 105, 70, 40, left, BLUE, 15)
        box(s, cx + 8, 105, 70, 40, right, GREEN, 15)
        s.text(cx, 205, note, 12, GREY)
        if i < 2:
            arrow(s, cx + 85, 125, cx + 115, 125, GREY)
    s.text(300, 245, 'Check: 2 × 3 + 4 = 10', 14, GREEN, 'middle', 'bold')
    s.text(300, 275, 'Same idea:  V = IR   →   divide both sides by R   →   I = V / R', 13, INK)
    s.save('sweep-algebra-balance.svg', OUT)


# ---------------- Scientific notation ----------------

def standard_form():
    vals = [('1 nm', 1e-9, '1 × 10⁻⁹ m', BLUE, 95, 'start'), ('0.000004', 4e-6, '4 × 10⁻⁶', BLUE, 95, 'start'),
            ('1 µm', 1e-6, '1 × 10⁻⁶ m', BLUE, 45, 'end'),
            ('3,000,000', 3e6, '3 × 10⁶', ORANGE, 95, 'end'), ('50 billion transistors', 5e10, '5 × 10¹⁰', ORANGE, 45, 'end')]
    for _, v, txt, *_ in vals:
        a, n = v / 10 ** math.floor(math.log10(v)), math.floor(math.log10(v))
        assert 1 <= a < 10
    assert math.floor(math.log10(4e-6)) == -6 and math.floor(math.log10(5e10)) == 10 and math.floor(math.log10(3e6)) == 6
    s = Svg(620, 260, 'Scientific notation on a powers-of-ten line from 10⁻⁹ to 10¹¹: 1 nm = 1 × 10⁻⁹ m, 0.000004 = '
                      '4 × 10⁻⁶, 1 µm = 1 × 10⁻⁶ m, 3,000,000 = 3 × 10⁶, 50,000,000,000 = 5 × 10¹⁰. Each step right is '
                      'ten times bigger; a negative exponent means smaller than 1, a positive one means bigger')
    X = lambda e: 40 + (e + 9) * 27
    s.line(X(-9), 130, X(11), 130, color=INK, width=2)
    for e in range(-9, 12):
        s.line(X(e), 124, X(e), 136, color=INK)
        if e % 3 == 0:
            s.text(X(e), 154, '10' + sup(e), 11, GREY)
    s.rect(X(-9), 120, X(0) - X(-9), 4, BLUE, opacity=0.5)
    s.rect(X(0), 120, X(11) - X(0), 4, ORANGE, opacity=0.5)
    s.text((X(-9) + X(0)) / 2, 205, 'negative exponent: smaller than 1', 12, BLUE, 'middle', 'bold')
    s.text((X(0) + X(11)) / 2, 205, 'positive exponent: bigger than 1', 12, ORANGE, 'middle', 'bold')
    for lab, v, txt, col, y, anc in vals:
        x = X(math.log10(v))
        s.line(x, y + 6, x, 124, color=col, dash='3 3')
        s.circle(x, 130, 5, col)
        dx = 4 if anc == 'start' else -4
        s.text(x + dx, y - 8, txt, 12, col, anc, 'bold')
        s.text(x + dx, y + 4, lab, 10, GREY, anc)
    s.text(X(0), 240, 'each step to the right is ten times bigger', 12, INK)
    s.save('sweep-standard-form-line.svg', OUT)


# ---------------- Number bases ----------------

def to_dec(text, b):
    t = 0
    for ch in text:
        t = t * b + int(ch, 16)
    return t


def bases_intro():
    d = [3, 4, 0, 7]
    w10 = [dg * 10 ** (3 - i) for i, dg in enumerate(d)]
    w8 = [dg * 8 ** (3 - i) for i, dg in enumerate(d)]
    assert w10 == [3000, 400, 0, 7] and sum(w10) == 3407
    assert w8 == [1536, 256, 0, 7] and sum(w8) == 1799 and to_dec('3407', 8) == 1799
    s = Svg(600, 290, 'The same digits 3407 read in two bases. In base 10 the places are worth 1000, 100, 10, 1, so '
                      '3000 + 400 + 0 + 7 = 3407. In base 8 the places are worth 512, 64, 8, 1, so 1536 + 256 + 0 + 7 = '
                      '1799. Same digits, different base, different quantity')
    for r, (base, ws, tot, col) in enumerate(((10, w10, 3407, BLUE), (8, w8, 1799, ORANGE))):
        y = 45 + r * 120
        s.text(20, y + 30, f'base {base}', 15, col, 'start', 'bold')
        for i, dg in enumerate(d):
            x = 110 + i * 95
            s.text(x + 40, y - 6, f'{base}{sup(3 - i)} = {base ** (3 - i)}', 11, GREY)
            box(s, x, y, 80, 44, str(dg), col, 20)
            s.text(x + 40, y + 64, f'{dg} × {base ** (3 - i)} = {ws[i]}', 11, INK)
        s.text(500, y + 30, f'= {tot}', 18, col, 'start', 'bold')
    s.text(300, 282, 'the digits only say how many of each place; the base sets what each place is worth', 12, GREY)
    s.save('sweep-bases-place-value.svg', OUT)

    # repeated division of 156 by 2: remainders, read bottom to top
    n, rows = 156, []
    while n:
        rows.append((n, n // 2, n % 2))
        n //= 2
    bits = ''.join(str(r[2]) for r in reversed(rows))
    assert bits == '10011100' and to_dec(bits, 2) == 156
    s = Svg(520, 330, 'Converting 156 to base 2 by repeated division: 156, 78, 39, 19, 9, 4, 2, 1, each halved with '
                      'remainders 0, 0, 1, 1, 1, 0, 0, 1. Read the remainders from bottom to top: 10011100, which is 156')
    for i, (a, q, r) in enumerate(rows):
        y = 30 + i * 34
        s.text(170, y + 16, f'{a} ÷ 2 = {q}', 14, INK, 'end')
        box(s, 190, y, 50, 26, f'r {r}', GREEN if r else BLUE, 13)
    arrow(s, 270, 30 + 7 * 34 + 20, 270, 40, PURPLE, 2.5)
    s.text(285, 150, 'read upwards', 13, PURPLE, 'start', 'bold')
    s.text(285, 175, f'156 = {bits}₂', 16, PURPLE, 'start', 'bold')
    s.save('sweep-bases-repeated-division.svg', OUT)


def binary_places():
    bits = '10110010'
    places = [2 ** (7 - i) for i in range(8)]
    on = [p for b, p in zip(bits, places) if b == '1']
    assert on == [128, 32, 16, 2] and sum(on) == 178 == to_dec(bits, 2)
    s = Svg(600, 220, 'Reading the byte 10110010 by its place values 128, 64, 32, 16, 8, 4, 2, 1. The 1s sit under '
                      '128, 32, 16 and 2, so the value is 128 + 32 + 16 + 2 = 178')
    for i, (b, p) in enumerate(zip(bits, places)):
        x = 40 + i * 66
        s.text(x + 28, 40, str(p), 13, GREY, 'middle', 'bold')
        s.text(x + 28, 58, '2' + sup(7 - i), 10, GREY)
        box(s, x, 70, 56, 56, b, GREEN if b == '1' else LIGHT, 24, tcol=INK if b == '1' else GREY)
        if b == '1':
            s.text(x + 28, 148, f'+{p}', 14, GREEN, 'middle', 'bold')
    s.text(300, 195, '128 + 32 + 16 + 2 = 178', 18, GREEN, 'middle', 'bold')
    s.save('sweep-binary-place-values.svg', OUT)


def decimal_nines():
    gaps = [Fr(1) - Fr(10 ** k - 1, 10 ** k) for k in range(1, 6)]
    assert gaps == [Fr(1, 10 ** k) for k in range(1, 6)]
    s = Svg(600, 300, 'Why 0.999… = 1. The gap between 0.9 and 1 is 0.1; between 0.99 and 1 it is 0.01; then 0.001, '
                      '0.0001, 0.00001. Every extra 9 makes the gap ten times smaller, so with infinitely many 9s no '
                      'gap is left: 0.999… and 1 are the same number')
    s.text(300, 26, 'how far each number is from 1', 13, INK, 'middle', 'bold')
    for k, g in enumerate(gaps, start=1):
        y = 50 + (k - 1) * 42
        num = '0.' + '9' * k
        s.text(110, y + 18, num, 15, INK, 'end', 'bold')
        w = 420 * float(g) / 0.1
        s.rect(130, y + 4, max(w, 1.5), 20, ORANGE, opacity=0.8)
        s.text(140 + max(w, 1.5) if k > 1 else 300, y + 19, f'gap 0.{"0" * (k - 1)}1', 12, INK if k > 1 else INK, 'start' if k > 1 else 'middle', 'bold')
    s.text(110, 50 + 5 * 42 + 18, '0.999…', 15, PURPLE, 'end', 'bold')
    s.text(140, 50 + 5 * 42 + 18, 'gap 0: it is exactly 1', 13, PURPLE, 'start', 'bold')
    s.save('sweep-decimal-nines.svg', OUT)


def hex_nibbles():
    assert to_dec('A5', 16) == 165 == to_dec('10100101', 2)
    assert to_dec('7F', 16) == 127 and to_dec('FF', 16) == 255
    s = Svg(620, 300, 'One hex digit is exactly four bits because 16 = 2⁴. The byte 1010 0101 splits into two nibbles: '
                      '1010 is A and 0101 is 5, so it is 0xA5 (165). Flip the top bit of 0111 1111: in hex only one '
                      'digit changes (7F to FF), but in decimal every digit changes (127 to 255)')
    bits = '10100101'
    for i, b in enumerate(bits):
        x = 60 + i * 50 + (20 if i >= 4 else 0)
        box(s, x, 40, 42, 42, b, BLUE if i < 4 else ORANGE, 18)
    for k, (h, col) in enumerate((('A', BLUE), ('5', ORANGE))):
        x0 = 60 + k * 220
        s.path(f'M {x0} 92 L {x0 + 92} 120 L {x0 + 192} 92', col, 2)
        box(s, x0 + 72, 122, 42, 42, h, col, 20)
    s.text(530, 150, '= 0xA5 = 165', 15, INK, 'middle', 'bold')
    y = 215
    s.text(20, y, 'flip the top bit:', 13, INK, 'start', 'bold')
    s.text(180, y, '0111 1111 → 1111 1111', 14, INK, 'start')
    s.text(180, y + 30, 'hex:  7F → FF', 14, GREEN, 'start', 'bold')
    s.text(330, y + 30, 'one digit changes', 12, GREEN, 'start')
    s.text(180, y + 58, 'decimal:  127 → 255', 14, RED, 'start', 'bold')
    s.text(360, y + 58, 'every digit changes', 12, RED, 'start')
    s.save('sweep-hex-nibbles.svg', OUT)


# ---------------- Indices and logarithms ----------------

def indices_logs():
    assert 2 ** 3 * 2 ** 4 == 2 ** 7 == 128
    assert 2 ** 5 // 2 ** 2 == 2 ** 3 and (2 ** 2) ** 3 == 2 ** 6
    s = Svg(620, 330, 'The index laws as counting factors of 2. 2³ × 2⁴: three 2s then four 2s make seven 2s, 2⁷ = 128, '
                      'so exponents add. 2⁵ ÷ 2²: two of the five 2s cancel, leaving 2³, so exponents subtract. (2²)³: '
                      'three groups of two 2s make six 2s, 2⁶, so exponents multiply')
    def twos(x, y, n, col, crossed=0):
        for i in range(n):
            box(s, x + i * 34, y, 30, 30, '2', col, 14)
            if i < crossed:
                s.line(x + i * 34 + 2, y + 28, x + i * 34 + 28, y + 2, color=RED, width=2.5)
    s.text(20, 40, 'add:', 13, INK, 'start', 'bold')
    twos(80, 22, 3, BLUE)
    s.text(190, 42, '×', 16, INK)
    twos(205, 22, 4, ORANGE)
    s.text(350, 42, '= seven 2s = 2⁷ = 128', 14, INK, 'start', 'bold')
    s.text(80, 72, '2³ × 2⁴ = 2³⁺⁴', 12, GREY, 'start')
    s.text(20, 135, 'subtract:', 13, INK, 'start', 'bold')
    twos(100, 117, 5, BLUE, crossed=2)
    s.text(275, 137, '÷  two 2s', 14, INK, 'start')
    s.text(370, 137, '= three 2s = 2³', 14, INK, 'start', 'bold')
    s.text(100, 167, '2⁵ ÷ 2² = 2⁵⁻²', 12, GREY, 'start')
    s.text(20, 230, 'multiply:', 13, INK, 'start', 'bold')
    for g in range(3):
        x = 100 + g * 85
        s.rect(x - 4, 208, 76, 38, PURPLE, opacity=0.06, stroke=PURPLE, width=1.2)
        twos(x, 212, 2, PURPLE)
    s.text(360, 232, '= six 2s = 2⁶', 14, INK, 'start', 'bold')
    s.text(100, 266, '(2²)³ = 2²ˣ³', 12, GREY, 'start')
    s.text(310, 310, 'logarithm laws are the same three facts read backwards', 12, GREY)
    s.save('sweep-indices-laws.svg', OUT)

    # log as exponent: y = 2^x, read across from 8 to x = 3
    assert math.log2(8) == 3 and math.log2(0.5) == -1 and math.log2(16) == 4
    s = Svg(560, 340, 'A logarithm is an exponent. The curve y = 2ˣ: go up from x = 3 to y = 8, so 2³ = 8. Go the other '
                      'way, across from 8 to the curve and down to 3, so log₂ 8 = 3. Also marked: log₂ 16 = 4 and log₂ 0.5 = −1')
    p = Plot(s, 60, 290, 440, 250, (-2, 5), (0, 18))
    p.axes(xt=range(-2, 6), yt=(0, 4, 8, 12, 16), xl='x  (the exponent, the log)', yl='y = 2ˣ')
    p.curve(lambda x: 2 ** x, BLUE, -2, 4.15)
    for x, col in ((3, GREEN), (4, ORANGE), (-1, PURPLE)):
        y = 2 ** x
        s.line(p.X(x), p.Y(0), p.X(x), p.Y(y), color=col, dash='4 3')
        s.line(p.X(-2), p.Y(y), p.X(x), p.Y(y), color=col, dash='4 3')
        p.dot(x, y, col)
    s.text(p.X(3) + 8, p.Y(8) + 4, '2³ = 8, so log₂ 8 = 3', 12, GREEN, 'start', 'bold')
    s.text(p.X(4) - 8, p.Y(16) - 2, 'log₂ 16 = 4', 12, ORANGE, 'end', 'bold')
    s.text(p.X(-1) + 4, p.Y(0.5) - 10, 'log₂ 0.5 = −1', 12, PURPLE, 'start', 'bold')
    s.save('sweep-log-is-exponent.svg', OUT)

    # slide rule: lengths log 2 + log 4 = log 8
    L = lambda v: 60 + 480 * math.log10(v)
    assert abs(math.log10(2) + math.log10(4) - math.log10(8)) < 1e-12
    s = Svg(600, 260, 'How logarithms turn multiplying into adding, as a slide rule does. On a log scale the distance '
                      'to 2 is log 2 = 0.301 and the distance to 4 is log 4 = 0.602. Laid end to end they reach '
                      '0.903 = log 8, so 2 × 4 = 8 was found by adding two lengths')
    for y in (80, 160):
        s.line(L(1), y, L(10), y, color=INK, width=2)
        for v in range(1, 11):
            s.line(L(v), y - 8, L(v), y + 8, color=INK)
            s.text(L(v), y + 24, str(v), 12, GREY)
    s.rect(L(1), 60, L(2) - L(1), 14, BLUE, opacity=0.7)
    s.text((L(1) + L(2)) / 2, 54, 'log 2 = 0.301', 11, BLUE, 'middle', 'bold')
    s.rect(L(2), 60, L(8) - L(2), 14, ORANGE, opacity=0.7)
    s.text((L(2) + L(8)) / 2, 54, 'log 4 = 0.602', 11, ORANGE, 'middle', 'bold')
    s.rect(L(1), 140, L(8) - L(1), 14, GREEN, opacity=0.7)
    s.text((L(1) + L(8)) / 2, 134, 'log 8 = 0.903 = 0.301 + 0.602', 11, GREEN, 'middle', 'bold')
    s.text(300, 230, 'add the lengths, read the product: log(2 × 4) = log 2 + log 4', 13, INK, 'middle', 'bold')
    s.save('sweep-log-slide-rule.svg', OUT)

    # change of base: log2 n is always 3.32 times log10 n
    ratio = 1 / math.log10(2)
    assert abs(ratio - 3.3219) < 1e-3 and abs(math.log2(1000) - 9.97) < 0.01
    s = Svg(560, 340, 'Changing the base only multiplies by a constant. log₂ n and log₁₀ n plotted for n from 1 to 1000: '
                      'at n = 1000, log₁₀ n = 3 and log₂ n = 9.97. At every n the ratio is 1 / log₁₀ 2 = 3.32, so the '
                      'two curves have the same shape')
    p = Plot(s, 60, 290, 440, 250, (0, 1000), (0, 11))
    p.axes(xt=(0, 250, 500, 750, 1000), yt=(0, 2, 4, 6, 8, 10), xl='n', yl='log n')
    p.curve(lambda n: math.log2(n), BLUE, 1, 1000, 400)
    p.curve(lambda n: math.log10(n), ORANGE, 1, 1000, 400)
    p.dot(1000, math.log2(1000), BLUE)
    p.dot(1000, 3, ORANGE)
    s.text(p.X(1000) - 6, p.Y(9.97) - 10, 'log₂ 1000 = 9.97', 12, BLUE, 'end', 'bold')
    s.text(p.X(1000) - 6, p.Y(3) - 10, 'log₁₀ 1000 = 3', 12, ORANGE, 'end', 'bold')
    s.text(p.X(500), p.Y(6.5), 'blue ÷ orange = 3.32 at every n', 13, INK, 'middle', 'bold')
    s.save('sweep-log-change-of-base.svg', OUT)


# ---------------- Sets ----------------

def sets():
    A, B, U = {1, 2, 3, 4, 5}, {4, 5, 6, 7}, set(range(1, 11))
    assert A & B == {4, 5} and A | B == set(range(1, 8)) and U - (A | B) == {8, 9, 10}
    s = Svg(560, 320, 'A Venn diagram of A = {1, 2, 3, 4, 5} and B = {4, 5, 6, 7} inside U = {1, …, 10}. 4 and 5 are '
                      'in both, the overlap A ∩ B. 1, 2, 3 are only in A; 6, 7 only in B; 8, 9, 10 are in neither. '
                      '3 ∈ A, but 7 ∉ A')
    s.rect(20, 20, 520, 280, LIGHT, opacity=0.35, stroke=GREY, width=1.5)
    s.text(36, 44, 'U', 16, GREY, 'start', 'bold')
    s.add(f'<circle cx="215" cy="160" r="110" fill="{BLUE}" fill-opacity="0.15" stroke="{BLUE}" stroke-width="2"/>')
    s.add(f'<circle cx="345" cy="160" r="110" fill="{ORANGE}" fill-opacity="0.15" stroke="{ORANGE}" stroke-width="2"/>')
    s.text(150, 70, 'A', 18, BLUE, 'middle', 'bold')
    s.text(410, 70, 'B', 18, ORANGE, 'middle', 'bold')
    for t, (x, y) in zip(('1', '2', '3'), ((160, 130), (190, 190), (140, 220))):
        s.text(x, y, t, 18, INK, 'middle', 'bold')
    for t, (x, y) in zip(('4', '5'), ((280, 140), (280, 190))):
        s.text(x, y, t, 18, GREEN, 'middle', 'bold')
    for t, (x, y) in zip(('6', '7'), ((380, 140), (400, 200))):
        s.text(x, y, t, 18, INK, 'middle', 'bold')
    for t, (x, y) in zip(('8', '9', '10'), ((480, 260), (500, 120), (60, 270))):
        s.text(x, y, t, 16, GREY, 'middle', 'bold')
    s.text(280, 290, 'A ∩ B = {4, 5}', 13, GREEN, 'middle', 'bold')
    s.save('sweep-sets-venn.svg', OUT)


# ---------------- Linear equations ----------------

def linear_equations():
    assert 12 - 5 == 7 and 2 * 10 == 20
    s = Svg(620, 330, 'Two linear equations as graphs. Left: the line y = x + 5 meets the level y = 12 at x = 7, which '
                      'is the solution of x + 5 = 12. Right: Ohm\'s law V = IR with R = 10 Ω is a straight line through '
                      'the origin; at I = 2 A it gives V = 20 V')
    p = Plot(s, 50, 280, 220, 220, (0, 10), (0, 16))
    p.axes(xt=(0, 5, 7, 10), yt=(0, 5, 12, 15), xl='x', yl='y')
    p.curve(lambda x: x + 5, BLUE, 0, 10, 10)
    s.line(p.X(0), p.Y(12), p.X(10), p.Y(12), color=ORANGE, width=2, dash='6 4')
    s.line(p.X(7), p.Y(0), p.X(7), p.Y(12), color=GREEN, dash='3 3')
    p.dot(7, 12, GREEN, 6)
    s.text(p.X(7) - 6, p.Y(12) - 10, 'x = 7', 13, GREEN, 'end', 'bold')
    s.text(p.X(3.5), p.Y(5.5), 'y = x + 5', 12, BLUE, 'start', 'bold')
    s.text(p.X(10), p.Y(12) + 16, 'y = 12', 12, ORANGE, 'end', 'bold')
    q = Plot(s, 360, 280, 220, 220, (0, 3), (0, 30))
    q.axes(xt=(0, 1, 2, 3), yt=(0, 10, 20, 30), xl='I (A)', yl='V (V)')
    q.curve(lambda i: 10 * i, PURPLE, 0, 3, 10)
    s.line(q.X(2), q.Y(0), q.X(2), q.Y(20), color=GREEN, dash='3 3')
    s.line(q.X(0), q.Y(20), q.X(2), q.Y(20), color=GREEN, dash='3 3')
    q.dot(2, 20, GREEN, 6)
    s.text(q.X(2) + 10, q.Y(20) + 22, 'I = 2 A, V = 20 V', 12, GREEN, 'start', 'bold')
    s.text(q.X(0.9), q.Y(14), 'V = 10 I', 12, PURPLE, 'end', 'bold')
    s.save('sweep-linear-equations-graphs.svg', OUT)



# ================= Batch 2 (2026-12-09): 02-discrete-math =================

def graph(s, pos, edges, col=BLUE, r=16, labels=True, directed=False, ecol=INK):
    for a, b in edges:
        (x1, y1), (x2, y2) = pos[a], pos[b]
        if directed:
            d = math.hypot(x2 - x1, y2 - y1)
            ux, uy = (x2 - x1) / d, (y2 - y1) / d
            arrow(s, x1 + ux * r, y1 + uy * r, x2 - ux * (r + 2), y2 - uy * (r + 2), ecol, 1.8)
        else:
            s.line(x1, y1, x2, y2, color=ecol, width=1.8)
    for k, (x, y) in pos.items():
        s.circle(x, y, r, '#ffffff', col)
        s.add(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{col}" fill-opacity="0.15" stroke="{col}" stroke-width="2"/>')
        if labels:
            s.text(x, y + 5, str(k), 13, INK, 'middle', 'bold')


def why_discrete():
    s = Svg(600, 250, 'Continuous against discrete. Left: a smooth curve, where between any two points there is '
                      'always another. Right: separate, countable points at 0, 1, 2, … 8 with nothing in between, the '
                      'way a computer stores values')
    p = Plot(s, 40, 200, 230, 150, (0, 8), (0, 8))
    p.axes(xt=(0, 4, 8), yt=())
    p.curve(lambda x: 4 + 3 * math.sin(x * 0.8), BLUE, 0, 8)
    s.text(155, 230, 'continuous: smooth, no gaps', 12, BLUE, 'middle', 'bold')
    q = Plot(s, 330, 200, 230, 150, (0, 8), (0, 8))
    q.axes(xt=(0, 4, 8), yt=())
    for k in range(9):
        q.dot(k, 4 + 3 * math.sin(k * 0.8), ORANGE, 5)
    s.text(445, 230, 'discrete: separate, countable', 12, ORANGE, 'middle', 'bold')
    s.save('sweep-discrete-vs-continuous.svg', OUT)


def logic():
    imp = {(p, q): (not p) or q for p in (True, False) for q in (True, False)}
    assert [k for k, v in imp.items() if not v] == [(True, False)]
    s = Svg(560, 290, 'Implication p → q drawn as a 2 × 2 grid of the four cases. Only the case p true, q false is '
                      'false (red). The two cases with p false are true however q turns out: vacuous truth. The same '
                      'grid is ¬p ∨ q, which is why p → q ≡ ¬p ∨ q')
    for i, p_ in enumerate((True, False)):
        for j, q_ in enumerate((True, False)):
            x, y = 160 + j * 150, 60 + i * 95
            v = imp[(p_, q_)]
            box(s, x, y, 140, 85, 'T' if v else 'F', GREEN if v else RED, 26,
                sub='vacuously true' if not p_ else ('the only false case' if not v else 'kept the promise'))
    s.text(230, 45, 'q true', 13, INK, 'middle', 'bold')
    s.text(380, 45, 'q false', 13, INK, 'middle', 'bold')
    s.text(150, 108, 'p true', 13, INK, 'end', 'bold')
    s.text(150, 203, 'p false', 13, INK, 'end', 'bold')
    s.text(305, 275, 'p → q only breaks its promise when p is true and q is false', 12, GREY)
    s.save('sweep-logic-implication.svg', OUT)

    for p_ in (True, False):
        for q_ in (True, False):
            assert (not (p_ and q_)) == ((not p_) or (not q_))
            assert (not (p_ or q_)) == ((not p_) and (not q_))
    s = Svg(620, 260, 'De Morgan\'s laws with two circles, p and q. Left: not (p and q) shades everything except the '
                      'overlap, which is the same region as not p or not q. Right: not (p or q) shades only the outside '
                      'of both circles, the same region as not p and not q. Negating flips and to or')
    for k, (title, sub, outside_only) in enumerate((('¬(p ∧ q)  =  ¬p ∨ ¬q', 'everything but the overlap', False),
                                                    ('¬(p ∨ q)  =  ¬p ∧ ¬q', 'only outside both', True))):
        ox = 20 + k * 305
        shade = BLUE if not outside_only else ORANGE
        s.rect(ox, 40, 280, 170, shade, opacity=0.25, stroke=GREY, width=1.2)
        if not outside_only:
            s.add(f'<circle cx="{ox + 110}" cy="125" r="62" fill="{shade}" fill-opacity="0.25" stroke="{INK}" stroke-width="1.5"/>')
            s.add(f'<circle cx="{ox + 170}" cy="125" r="62" fill="{shade}" fill-opacity="0.25" stroke="{INK}" stroke-width="1.5"/>')
            s.add(f'<path d="M {ox + 140} 71 A 62 62 0 0 1 {ox + 140} 179 A 62 62 0 0 1 {ox + 140} 71 Z" fill="#ffffff" stroke="{INK}"/>')
        else:
            for cx in (ox + 110, ox + 170):
                s.add(f'<circle cx="{cx}" cy="125" r="62" fill="#ffffff" stroke="{INK}" stroke-width="1.5"/>')
            s.add(f'<circle cx="{ox + 110}" cy="125" r="62" fill="none" stroke="{INK}" stroke-width="1.5"/>')
        s.text(ox + 80, 125, 'p', 15, INK, 'middle', 'bold')
        s.text(ox + 200, 125, 'q', 15, INK, 'middle', 'bold')
        s.text(ox + 140, 28, title, 14, INK, 'middle', 'bold')
        s.text(ox + 140, 232, f'shaded: {sub}', 12, GREY)
    s.save('sweep-logic-de-morgan.svg', OUT)

    people = ['Ada', 'Bola', 'Chi']
    each = {'Ada': 'Bola', 'Bola': 'Chi', 'Chi': 'Ada'}
    assert all(each[x] in people for x in people) and len(set(each.values())) == 3
    s = Svg(620, 270, 'Quantifier order matters. Left, for every x there is a y: Ada loves Bola, Bola loves Chi, Chi '
                      'loves Ada, so everyone loves someone, but different people. Right, there is a y for every x: '
                      'all three arrows point at one person, Chi, who is loved by everyone')
    for k, (title, target) in enumerate((('∀x ∃y Loves(x, y)', None), ('∃y ∀x Loves(x, y)', 'Chi'))):
        ox = 30 + k * 310
        s.text(ox + 130, 30, title, 14, INK, 'middle', 'bold')
        L = {n: (ox + 50, 75 + i * 70) for i, n in enumerate(people)}
        R = {n: (ox + 220, 75 + i * 70) for i, n in enumerate(people)}
        for n in people:
            t = each[n] if target is None else target
            arrow(s, L[n][0] + 32, L[n][1], R[t][0] - 34, R[t][1], PURPLE if target else BLUE, 1.8)
        for n in people:
            box(s, L[n][0] - 30, L[n][1] - 15, 60, 30, n, BLUE, 12)
            box(s, R[n][0] - 30, R[n][1] - 15, 60, 30, n, ORANGE if (target == n) else LIGHT, 12)
        s.text(ox + 130, 262, 'everyone loves someone' if target is None else 'one person loved by all', 12,
               BLUE if target is None else PURPLE, 'middle', 'bold')
    s.save('sweep-logic-quantifier-order.svg', OUT)


def proof_counterexample():
    def prime(n):
        return n > 1 and all(n % d for d in range(2, int(n ** 0.5) + 1))
    vals = [n * n + n + 41 for n in range(41)]
    assert all(prime(v) for v in vals[:40]) and not prime(vals[40]) and vals[40] == 1681 == 41 * 41
    s = Svg(620, 220, 'Why checking cases proves nothing: n² + n + 41 is prime for every n from 0 to 39 (green), '
                      'and at n = 40 it is 1681 = 41 × 41, not prime (red). One counterexample is enough to disprove '
                      '"prime for all n"')
    for n in range(41):
        x = 20 + n * 14.3
        s.rect(x, 70, 12, 50, GREEN if n < 40 else RED, opacity=0.85)
        if n % 10 == 0:
            s.text(x + 6, 140, str(n), 11, GREY)
    s.text(20, 55, 'n = 0 … 39: prime every time', 13, GREEN, 'start', 'bold')
    s.text(600, 55, 'n = 40', 13, RED, 'end', 'bold')
    s.text(600, 175, '40² + 40 + 41 = 1681 = 41 × 41', 13, RED, 'end', 'bold')
    s.text(20, 205, '40 cases passing still proves nothing; one failure disproves it', 12, GREY, 'start')
    s.save('sweep-proof-counterexample.svg', OUT)


def sets_relations():
    from itertools import product
    subsets = [{x for x, b in zip((1, 2, 3), bits) if b} for bits in product((0, 1), repeat=3)]
    assert len(subsets) == 8 == 2 ** 3
    pairs = [(a, b) for a in (1, 2, 3) for b in ('x', 'y')]
    assert len(pairs) == 6 == 3 * 2
    s = Svg(640, 300, 'Two counting facts about sets. Left: the power set of {1, 2, 3}. Each element is either in or '
                      'out, one yes/no choice each, so there are 2 × 2 × 2 = 2³ = 8 subsets, from {} to {1, 2, 3}. '
                      'Right: A × B for A = {1, 2, 3} and B = {x, y} is a 3 × 2 grid of 6 ordered pairs')
    s.text(170, 28, '|P(A)| = 2³ = 8', 14, INK, 'middle', 'bold')
    for k, bits in enumerate(product((0, 1), repeat=3)):
        y = 45 + k * 30
        for j, b in enumerate(bits):
            box(s, 30 + j * 34, y, 30, 24, str(j + 1) if b else '–', GREEN if b else LIGHT, 12, tcol=INK if b else GREY)
        sub = '{' + ', '.join(str(x) for x, bb in zip((1, 2, 3), bits) if bb) + '}'
        s.text(150, y + 17, sub, 13, INK, 'start')
    s.text(470, 28, '|A × B| = 3 × 2 = 6', 14, INK, 'middle', 'bold')
    for i, a in enumerate((1, 2, 3)):
        s.text(375, 95 + i * 55, str(a), 14, BLUE, 'middle', 'bold')
        for j, b in enumerate(('x', 'y')):
            box(s, 400 + j * 95, 75 + i * 55, 85, 38, f'({a}, {b})', PURPLE, 13)
    for j, b in enumerate(('x', 'y')):
        s.text(442 + j * 95, 65, b, 14, ORANGE, 'middle', 'bold')
    s.save('sweep-sets-power-and-product.svg', OUT)

    s = Svg(660, 260, 'Four mappings from A to B. Not a function: one input has two outputs. Injective: no two '
                      'inputs share an output, but one output is missed. Surjective: every output is hit, but two '
                      'inputs collide. Bijective: one-to-one and onto, so it can be undone')
    cases = [('not a function', [(0, 0), (0, 1), (1, 2), (2, 2)], 3, 3, RED),
             ('injective', [(0, 0), (1, 1), (2, 3)], 3, 4, BLUE),
             ('surjective', [(0, 0), (1, 0), (2, 1)], 3, 2, ORANGE),
             ('bijective', [(0, 1), (1, 2), (2, 0)], 3, 3, GREEN)]
    for k, (name, arrows_, na, nb, col) in enumerate(cases):
        ox = 15 + k * 162
        outs = {}
        for a, b in arrows_:
            outs.setdefault(a, []).append(b)
        func = all(len(outs.get(a, [])) == 1 for a in range(na))
        inj = func and len({b for _, b in arrows_}) == len(arrows_)
        sur = func and {b for _, b in arrows_} == set(range(nb))
        assert (name, func, inj, sur) in {('not a function', False, False, False), ('injective', True, True, False),
                                          ('surjective', True, False, True), ('bijective', True, True, True)}
        A = [(ox + 30, 70 + i * 50) for i in range(na)]
        B = [(ox + 120, 60 + j * 45) for j in range(nb)]
        s.rect(ox + 12, 45, 36, na * 50, LIGHT, opacity=0.6)
        s.rect(ox + 102, 40, 36, nb * 45 + 4, LIGHT, opacity=0.6)
        for a, b in arrows_:
            arrow(s, A[a][0] + 8, A[a][1], B[b][0] - 9, B[b][1], col, 1.8)
        for (x, y) in A:
            s.circle(x, y, 6, INK)
        for (x, y) in B:
            s.circle(x, y, 6, INK)
        s.text(ox + 75, 30, name, 13, col, 'middle', 'bold')
        s.text(ox + 30, 240, 'A', 12, GREY)
        s.text(ox + 120, 240, 'B', 12, GREY)
    s.save('sweep-functions-mappings.svg', OUT)


def induction():
    n = 4
    assert sum(range(1, n + 1)) == n * (n + 1) // 2 == 10
    s = Svg(560, 260, 'Why 1 + 2 + … + n = n(n + 1)/2, for n = 4. The blue staircase has 1 + 2 + 3 + 4 = 10 squares. '
                      'A second, orange copy turned upside down fills a 4 by 5 rectangle of 20 squares, so one '
                      'staircase is half of it: 4 × 5 / 2 = 10')
    c = 34
    for row in range(n):
        for col in range(n + 1):
            blue = col <= row
            s.rect(140 + col * c, 40 + row * c, c - 3, c - 3, BLUE if blue else ORANGE, opacity=0.75 if blue else 0.45)
    s.text(140 + (n + 1) * c / 2, 40 + n * c + 25, f'{n} rows × {n + 1} columns = {n * (n + 1)} squares', 13, INK, 'middle', 'bold')
    s.text(140 + (n + 1) * c / 2, 40 + n * c + 50, f'blue staircase = half = {n * (n + 1) // 2} = 1 + 2 + 3 + 4', 13, BLUE, 'middle', 'bold')
    s.save('sweep-induction-staircase.svg', OUT)

    N = 8
    levels = int(math.log2(N))
    work = [N] * (levels + 1)
    assert levels == 3 and sum(work[:levels]) == N * levels == 24
    s = Svg(620, 300, 'The merge sort recurrence T(n) = 2T(n/2) + n drawn as a tree for n = 8. Each level splits '
                      'every piece in two, and the merging on each level costs 8 in total: 8, 4 + 4, 2 + 2 + 2 + 2. '
                      'There are log₂ 8 = 3 levels of merging, so the work is 8 × 3 = 24, which is n log₂ n')
    for lv in range(levels + 1):
        k = 2 ** lv
        w = 440 / k
        for i in range(k):
            box(s, 30 + i * w + 3, 30 + lv * 62, w - 6, 40, str(N // k), [BLUE, PURPLE, ORANGE, GREEN][lv], 13)
        if lv < levels:
            s.text(600, 56 + lv * 62, f'merge cost {N}', 12, INK, 'end', 'bold')
    s.text(300, 285, f'{levels} levels × {N} per level = {N * levels} = n log₂ n', 14, INK, 'middle', 'bold')
    s.save('sweep-induction-merge-tree.svg', OUT)

    calls = {}
    def fib(n):
        calls[n] = calls.get(n, 0) + 1
        return n if n < 2 else fib(n - 1) + fib(n - 2)
    assert fib(5) == 5 and sum(calls.values()) == 15 and calls[2] == 3 and calls[3] == 2
    s = Svg(700, 300, 'Naive recursion repeats work. The call tree for fib(5) has 15 calls: fib(3) is computed twice '
                      'and fib(2) three times (orange). Memoisation keeps each answer the first time, so only the 6 '
                      'different calls fib(0) to fib(5) are needed')
    pos, edges = {}, []
    def place(n, x, y, span, key):
        pos[key] = (x, y, n)
        if n >= 2:
            for d, dx in ((1, -span), (2, span)):
                k2 = key + str(d)
                edges.append((key, k2))
                place(n - d, x + dx, y + 55, span / 2, k2)
    place(5, 350, 35, 170, 'r')
    for a, b in edges:
        s.line(pos[a][0], pos[a][1], pos[b][0], pos[b][1], color=GREY)
    for key, (x, y, n) in pos.items():
        col = ORANGE if n in (2, 3) and key != 'r' else BLUE
        box(s, x - 16, y - 13, 32, 26, f'f{n}', col, 10)
    s.text(350, 290, '15 calls without memo; 6 with memo (one per value 0 … 5)', 13, INK, 'middle', 'bold')
    s.save('sweep-induction-fib-tree.svg', OUT)


def combinatorics():
    shirts, trousers = ['red', 'blue'], ['black', 'grey', 'brown']
    assert len(shirts) * len(trousers) == 6
    s = Svg(560, 310, 'The product rule as a tree of choices: 2 shirts, then 3 trousers for each, gives 2 × 3 = 6 '
                      'outfits, one per leaf. Independent choices multiply')
    for i, sh in enumerate(shirts):
        sy = 80 + i * 130
        s.line(60, 140, 180, sy, color=GREY)
        box(s, 180, sy - 16, 80, 32, sh + ' shirt', RED if sh == 'red' else BLUE, 11)
        for j, tr in enumerate(trousers):
            ty = sy - 40 + j * 40
            s.line(260, sy, 330, ty, color=GREY)
            box(s, 330, ty - 14, 100, 28, tr, GREY, 11)
            s.text(445, ty + 5, f'outfit {i * 3 + j + 1}', 11, GREEN, 'start', 'bold')
    s.circle(60, 140, 6, INK)
    s.text(280, 300, '2 × 3 = 6 outfits', 14, INK, 'middle', 'bold')
    s.save('sweep-counting-product-rule.svg', OUT)

    from itertools import permutations, combinations
    perms = list(permutations('ABC', 2))
    combs = list(combinations('ABC', 2))
    assert len(perms) == 6 == math.perm(3, 2) and len(combs) == 3 == math.comb(3, 2) == 6 // math.factorial(2)
    s = Svg(560, 250, 'Choosing 2 of A, B, C. When order matters there are P(3, 2) = 6 arrangements: AB, BA, AC, CA, '
                      'BC, CB. When it does not, each pair is counted once: C(3, 2) = 3 choices AB, AC, BC. Dividing '
                      '6 by the 2! orders of each pair gives 3')
    s.text(140, 30, 'order matters: P(3, 2) = 6', 13, BLUE, 'middle', 'bold')
    s.text(420, 30, 'order does not: C(3, 2) = 3', 13, GREEN, 'middle', 'bold')
    for k, c in enumerate(combs):
        y = 55 + k * 62
        for m, pp in enumerate((c, c[::-1])):
            box(s, 60 + m * 90, y, 70, 40, ''.join(pp), BLUE, 15)
        arrow(s, 240, y + 20, 360, y + 20, GREY, 1.5)
        box(s, 380, y, 80, 40, '{' + ', '.join(c) + '}', GREEN, 14)
    s.text(300, 245, 'each pair of orders merges into one choice: 6 ÷ 2! = 3', 12, GREY)
    s.save('sweep-counting-perm-vs-comb.svg', OUT)

    A, B, C, AB, AC, BC, ABC = 12, 10, 8, 5, 4, 3, 2
    U = A + B + C - AB - AC - BC + ABC
    regions = {'A only': A - AB - AC + ABC, 'B only': B - AB - BC + ABC, 'C only': C - AC - BC + ABC,
               'AB only': AB - ABC, 'AC only': AC - ABC, 'BC only': BC - ABC, 'ABC': ABC}
    assert U == 20 == sum(regions.values())
    s = Svg(600, 330, 'Inclusion–exclusion for three sets with |A| = 12, |B| = 10, |C| = 8, pairwise overlaps 5, 4 and '
                      '3, and 2 in all three. Each region holds its count: A only 5, B only 4, C only 3, A and B only 3, '
                      'A and C only 2, B and C only 1, all three 2. They add to 20 = 12 + 10 + 8 − 5 − 4 − 3 + 2')
    for cx, cy, col, lab in ((210, 140, BLUE, 'A = 12'), (330, 140, ORANGE, 'B = 10'), (270, 225, GREEN, 'C = 8')):
        s.add(f'<circle cx="{cx}" cy="{cy}" r="88" fill="{col}" fill-opacity="0.15" stroke="{col}" stroke-width="2"/>')
    s.text(150, 52, 'A = 12', 14, BLUE, 'middle', 'bold')
    s.text(390, 52, 'B = 10', 14, ORANGE, 'middle', 'bold')
    s.text(270, 328, 'C = 8', 14, GREEN, 'middle', 'bold')
    for key, (x, y) in {'A only': (175, 120), 'B only': (365, 120), 'C only': (270, 275), 'AB only': (270, 110),
                        'AC only': (215, 205), 'BC only': (325, 205), 'ABC': (270, 172)}.items():
        s.text(x, y, str(regions[key]), 17, INK, 'middle', 'bold')
    s.text(470, 170, '12 + 10 + 8', 13, INK, 'start')
    s.text(470, 192, '− 5 − 4 − 3', 13, RED, 'start')
    s.text(470, 214, '+ 2  =  20', 13, GREEN, 'start', 'bold')
    s.save('sweep-counting-inclusion-exclusion.svg', OUT)

    def p_coll(k):
        p = 1.0
        for i in range(k):
            p *= (365 - i) / 365
        return 1 - p
    assert p_coll(22) < 0.5 < p_coll(23) and abs(p_coll(23) - 0.507) < 0.001 and math.comb(23, 2) == 253
    s = Svg(560, 330, 'The birthday problem: the chance that at least two of k people share a birthday, for k from 1 '
                      'to 60. It passes one half at k = 23 (50.7%), because 23 people make 253 pairs. By 50 people '
                      'it is 97%')
    p = Plot(s, 60, 280, 440, 230, (0, 60), (0, 1))
    p.axes(xt=(0, 10, 23, 30, 40, 50, 60), yt=(0, 0.5, 1), xl='number of people k', yl='chance of a shared birthday')
    s.add('<path d="' + 'M ' + ' L '.join(f'{p.X(k):.1f} {p.Y(p_coll(k)):.1f}' for k in range(1, 61)) +
          f'" fill="none" stroke="{BLUE}" stroke-width="2.5"/>')
    s.line(p.X(0), p.Y(0.5), p.X(23), p.Y(0.5), color=ORANGE, dash='4 3')
    s.line(p.X(23), p.Y(0), p.X(23), p.Y(0.5), color=ORANGE, dash='4 3')
    p.dot(23, p_coll(23), ORANGE, 6)
    s.text(p.X(23) + 8, p.Y(0.507) + 18, 'k = 23: 50.7%', 13, ORANGE, 'start', 'bold')
    assert abs(p_coll(50) - 0.970) < 0.001
    p.dot(50, p_coll(50), GREEN, 5)
    s.text(p.X(50), p.Y(0.97) + 20, '50 people: 97%', 12, GREEN, 'middle', 'bold')
    s.save('sweep-counting-birthday.svg', OUT)

    fav = [(a, b) for a in range(1, 7) for b in range(1, 7) if a + b == 7]
    assert len(fav) == 6 and Fr(len(fav), 36) == Fr(1, 6)
    s = Svg(460, 330, 'Probability as counting: two dice give 6 × 6 = 36 equally likely outcomes. The 6 that sum to '
                      '7 lie on one diagonal (green), so P(sum is 7) = 6/36 = 1/6')
    for a in range(1, 7):
        s.text(95 + (a - 1) * 42 + 18, 38, str(a), 13, BLUE, 'middle', 'bold')
        s.text(80, 70 + (a - 1) * 42, str(a), 13, ORANGE, 'end', 'bold')
        for b in range(1, 7):
            hit = a + b == 7
            box(s, 95 + (b - 1) * 42, 48 + (a - 1) * 42, 36, 36, str(a + b), GREEN if hit else LIGHT, 12,
                tcol=INK if hit else GREY)
    s.text(230, 320, '6 favourable ÷ 36 outcomes = 1/6', 13, GREEN, 'middle', 'bold')
    s.save('sweep-counting-two-dice.svg', OUT)


def graphs():
    pos = {'A': (90, 70), 'B': (230, 60), 'C': (300, 170), 'D': (160, 200), 'E': (60, 180)}
    edges = [('A', 'B'), ('A', 'D'), ('A', 'E'), ('B', 'C'), ('B', 'D'), ('C', 'D'), ('D', 'E')]
    deg = {v: sum(v in e for e in edges) for v in pos}
    assert deg == {'A': 3, 'B': 3, 'C': 2, 'D': 4, 'E': 2} and sum(deg.values()) == 2 * len(edges) == 14
    assert sum(1 for d in deg.values() if d % 2) == 2
    s = Svg(580, 260, 'The handshake lemma on a graph with 5 vertices and 7 edges. The degrees are A 3, B 3, C 2, '
                      'D 4, E 2, which add to 14 = 2 × 7, because every edge has two ends. The odd-degree vertices, '
                      'A and B, come in an even number')
    graph(s, pos, edges, BLUE, 18)
    for v, (x, y) in pos.items():
        dy = 40 if v == 'D' else -18
        dx = 0 if v == 'D' else (26 if x > 150 else -26)
        s.text(x + dx, y + dy, f'deg {deg[v]}', 12, ORANGE if deg[v] % 2 else GREEN,
               'middle' if v == 'D' else ('start' if x > 150 else 'end'), 'bold')
    s.text(470, 100, '3 + 3 + 2 + 4 + 2', 14, INK, 'middle', 'bold')
    s.text(470, 125, '= 14 = 2 × 7 edges', 14, INK, 'middle', 'bold')
    s.text(470, 165, 'odd degrees: A, B', 12, ORANGE, 'middle', 'bold')
    s.text(470, 185, '(always an even count)', 12, GREY)
    s.save('sweep-graph-handshake.svg', OUT)

    s = Svg(660, 250, 'Four special graph shapes. A tree on 5 vertices has 4 edges and no cycle. A DAG has arrows '
                      'and no directed cycle. A bipartite graph has two sides with edges only across. The complete '
                      'graph K4 joins every pair: C(4, 2) = 6 edges')
    shapes = [
        ('tree: 5 vertices, 4 edges', {1: (80, 60), 2: (40, 130), 3: (120, 130), 4: (90, 200), 5: (150, 200)},
         [(1, 2), (1, 3), (3, 4), (3, 5)], False),
        ('DAG: arrows, no cycle', {1: (200, 60), 2: (260, 60), 3: (200, 140), 4: (260, 140), 5: (230, 210)},
         [(1, 2), (1, 3), (2, 4), (3, 4), (4, 5), (3, 5)], True),
        ('bipartite: edges only across', {1: (360, 60), 2: (360, 130), 3: (360, 200), 4: (450, 90), 5: (450, 170)},
         [(1, 4), (1, 5), (2, 4), (3, 5), (2, 5)], False),
        ('K₄: every pair, 6 edges', {1: (540, 60), 2: (620, 60), 3: (540, 160), 4: (620, 160)},
         [(1, 2), (1, 3), (1, 4), (2, 3), (2, 4), (3, 4)], False)]
    assert len(shapes[0][2]) == len(shapes[0][1]) - 1 and len(shapes[3][2]) == math.comb(4, 2)
    for title, pos_, ed, dr in shapes:
        graph(s, pos_, ed, PURPLE if dr else BLUE, 13, labels=False, directed=dr)
        cx = sum(x for x, _ in pos_.values()) / len(pos_)
        s.text(cx, 240, title, 11, INK, 'middle', 'bold')
    s.save('sweep-graph-shapes.svg', OUT)

    # the four graphs of practice question 15, drawn without answers
    s = Svg(660, 250, 'The four graphs in practice question 15: K4 (four vertices, every pair joined), K5 (five '
                      'vertices, every pair joined), K3,3 (three on each side, every left joined to every right) and '
                      'the Königsberg bridge graph (four land masses A, B, C, D joined by seven bridges)')
    k4 = {i: (70 + 55 * math.cos(math.pi / 2 + i * math.pi / 2), 110 - 55 * math.sin(math.pi / 2 + i * math.pi / 2)) for i in range(4)}
    graph(s, k4, [(a, b) for a in range(4) for b in range(a + 1, 4)], BLUE, 10, labels=False)
    k5 = {i: (225 + 60 * math.cos(math.pi / 2 + i * 2 * math.pi / 5), 115 - 60 * math.sin(math.pi / 2 + i * 2 * math.pi / 5)) for i in range(5)}
    graph(s, k5, [(a, b) for a in range(5) for b in range(a + 1, 5)], BLUE, 10, labels=False)
    k33 = {i: (360 if i < 3 else 440, 55 + (i % 3) * 60) for i in range(6)}
    graph(s, k33, [(a, b) for a in range(3) for b in range(3, 6)], BLUE, 10, labels=False)
    kp = {'A': (560, 50), 'B': (530, 120), 'C': (560, 190), 'D': (630, 120)}
    for a, b, bend in (('A', 'B', -18), ('A', 'B', 18), ('B', 'C', -18), ('B', 'C', 18), ('A', 'D', 0), ('B', 'D', 0), ('C', 'D', 0)):
        (x1, y1), (x2, y2) = kp[a], kp[b]
        mx, my = (x1 + x2) / 2 + bend, (y1 + y2) / 2 - bend * 0.3
        s.path(f'M {x1} {y1} Q {mx} {my} {x2} {y2}', INK, 1.8)
    graph(s, kp, [], ORANGE, 13)
    for x, t in ((70, 'K₄'), (225, 'K₅'), (400, 'K₃,₃'), (580, 'Königsberg')):
        s.text(x, 235, t, 13, INK, 'middle', 'bold')
    s.save('sweep-graph-q15.svg', OUT)


def number_theory():
    a, b, steps = 252, 105, []
    while b:
        steps.append((a, b, a // b, a % b))
        a, b = b, a % b
    assert steps == [(252, 105, 2, 42), (105, 42, 2, 21), (42, 21, 2, 0)] and a == 21 == math.gcd(252, 105)
    s = Svg(600, 260, 'Euclid\'s algorithm for gcd(252, 105). 252 = 2 × 105 + 42, so gcd(252, 105) = gcd(105, 42). '
                      '105 = 2 × 42 + 21, so it equals gcd(42, 21). 42 = 2 × 21 + 0, so the answer is 21. Each bar '
                      'is cut into copies of the next number plus a remainder')
    for i, (x, y, q, r) in enumerate(steps):
        yy = 40 + i * 65
        sc = 1.6
        s.text(20, yy + 20, f'{x}', 13, INK, 'start', 'bold')
        for k in range(q):
            s.rect(70 + k * y * sc / 1, yy, y * sc - 2, 30, BLUE, opacity=0.5)
            s.text(70 + k * y * sc + y * sc / 2, yy + 20, str(y), 11, INK)
        if r:
            s.rect(70 + q * y * sc, yy, r * sc - 2, 30, ORANGE, opacity=0.8)
            s.text(70 + q * y * sc + r * sc / 2, yy + 20, str(r), 11, INK, 'middle', 'bold')
        s.text(590, yy + 20, f'{x} = {q} × {y} + {r}', 12, INK, 'end')
    s.text(300, 245, 'remainder 0 reached: gcd(252, 105) = 21', 14, GREEN, 'middle', 'bold')
    s.save('sweep-nt-euclid.svg', OUT)

    assert 17 % 12 == 5 and (17 - 5) % 12 == 0
    s = Svg(460, 300, 'Modular arithmetic is clock arithmetic. On a 12-hour clock, counting 17 hours from 0 goes '
                      'once round (12) and on to 5, so 17 ≡ 5 (mod 12): 17 and 5 leave the same remainder')
    cx, cy, R = 200, 150, 105
    s.add(f'<circle cx="{cx}" cy="{cy}" r="{R}" fill="none" stroke="{INK}" stroke-width="2"/>')
    for h in range(12):
        ang = math.pi / 2 - h * math.pi / 6
        x, y = cx + (R - 18) * math.cos(ang), cy - (R - 18) * math.sin(ang)
        s.text(x, y + 5, str(h), 14, ORANGE if h == 5 else INK, 'middle', 'bold')
    a5 = math.pi / 2 - 5 * math.pi / 6
    s.line(cx, cy, cx + (R - 35) * math.cos(a5), cy - (R - 35) * math.sin(a5), color=ORANGE, width=3)
    s.circle(cx, cy, 5, INK)
    s.text(330, 120, '17 hours from 0:', 13, INK, 'start', 'bold')
    s.text(330, 145, 'once round = 12', 13, INK, 'start')
    s.text(330, 170, 'then 5 more', 13, INK, 'start')
    s.text(330, 205, '17 ≡ 5 (mod 12)', 15, ORANGE, 'start', 'bold')
    s.save('sweep-nt-clock.svg', OUT)

    pw = [pow(3, k, 7) for k in range(1, 7)]
    assert pw == [3, 2, 6, 4, 5, 1] and pow(3, 6, 7) == 1
    s = Svg(600, 220, 'Fermat\'s little theorem for p = 7 and a = 3. The powers of 3 mod 7 are 3, 2, 6, 4, 5, 1: '
                      'every non-zero remainder once, and 3⁶ ≡ 1 (mod 7), as aᵖ⁻¹ ≡ 1 says. After that the cycle '
                      'repeats')
    for k, v in enumerate(pw, start=1):
        x = 40 + (k - 1) * 90
        s.text(x + 35, 50, f'3{sup(k)} mod 7', 12, GREY)
        box(s, x, 65, 70, 50, str(v), GREEN if v == 1 else BLUE, 22)
        if k < 6:
            arrow(s, x + 72, 90, x + 88, 90, GREY, 1.5)
    s.text(300, 160, '3⁶ ≡ 1 (mod 7): aᵖ⁻¹ ≡ 1 with p = 7', 15, GREEN, 'middle', 'bold')
    s.text(300, 190, 'then 3⁷ ≡ 3 and the cycle starts again', 12, GREY)
    s.save('sweep-nt-fermat.svg', OUT)


# ================= Batch 3a: geometry (deductive, circle, coordinate) =================

def ang(v, p):
    """Direction from v to p in degrees, counter-clockwise from +x."""
    return math.degrees(math.atan2(p[1] - v[1], p[0] - v[0])) % 360


def angle_at(v, p, q):
    u = (p[0] - v[0], p[1] - v[1])
    w = (q[0] - v[0], q[1] - v[1])
    c = (u[0] * w[0] + u[1] * w[1]) / (math.hypot(*u) * math.hypot(*w))
    return math.degrees(math.acos(max(-1.0, min(1.0, c))))


def dist(p, q):
    return math.hypot(q[0] - p[0], q[1] - p[1])


def on_circle(deg, r, c=(0.0, 0.0)):
    t = math.radians(deg)
    return (c[0] + r * math.cos(t), c[1] + r * math.sin(t))


class Frame:
    """Geometry in math coordinates (y up), drawn at scale k pixels per unit around pixel (ox, oy)."""

    def __init__(self, s, ox, oy, k):
        self.s, self.ox, self.oy, self.k = s, ox, oy, k

    def P(self, p):
        return (self.ox + self.k * p[0], self.oy - self.k * p[1])

    def seg(self, p, q, col=INK, w=2, dash=None):
        a, b = self.P(p), self.P(q)
        self.s.line(a[0], a[1], b[0], b[1], color=col, width=w, dash=dash)

    def dot(self, p, col=INK, r=4):
        a = self.P(p)
        self.s.circle(a[0], a[1], r, col)

    def label(self, p, text, dx=0, dy=0, size=13, col=INK, anchor='middle', weight='bold'):
        a = self.P(p)
        self.s.text(a[0] + dx, a[1] + dy, text, size, col, anchor, weight)

    def circ(self, c, r, col=INK, w=2, dash=None):
        a = self.P(c)
        d = f' stroke-dasharray="{dash}"' if dash else ''
        self.s.add(f'<circle cx="{a[0]:.1f}" cy="{a[1]:.1f}" r="{r * self.k:.1f}" fill="none" '
                   f'stroke="{col}" stroke-width="{w}"{d}/>')

    def arc(self, c, r, a1, a2, col=GREY, w=1.5, dash=None):
        """Circle arc of radius r (units) from angle a1 counter-clockwise to a2."""
        span = (a2 - a1) % 360
        p1, p2 = self.P(on_circle(a1, r, c)), self.P(on_circle(a2, r, c))
        d = f'M {p1[0]:.1f} {p1[1]:.1f} A {r * self.k:.1f} {r * self.k:.1f} 0 {1 if span > 180 else 0} 0 {p2[0]:.1f} {p2[1]:.1f}'
        self.s.path(d, col, w, dash=dash)

    def wedge(self, v, a1, a2, rpx=24, col=BLUE, text=None, tr=None, size=12):
        """Shade the angle at v from direction a1 counter-clockwise to a2 (degrees); label it at the middle."""
        span = (a2 - a1) % 360
        c = self.P(v)
        p1 = (c[0] + rpx * math.cos(math.radians(a1)), c[1] - rpx * math.sin(math.radians(a1)))
        p2 = (c[0] + rpx * math.cos(math.radians(a2)), c[1] - rpx * math.sin(math.radians(a2)))
        self.s.add(f'<path d="M {c[0]:.1f} {c[1]:.1f} L {p1[0]:.1f} {p1[1]:.1f} A {rpx} {rpx} 0 '
                   f'{1 if span > 180 else 0} 0 {p2[0]:.1f} {p2[1]:.1f} Z" fill="{col}" fill-opacity="0.25" '
                   f'stroke="{col}" stroke-width="1.5"/>')
        if text:
            m = math.radians(a1 + span / 2)
            tr = tr or rpx + 16
            self.s.text(c[0] + tr * math.cos(m), c[1] - tr * math.sin(m) + 4, text, size, col, 'middle', 'bold')

    def corner(self, v, p, q, size=11, col=INK):
        """Right-angle square at v between the directions to p and q."""
        a, b = math.radians(ang(v, p)), math.radians(ang(v, q))
        c = self.P(v)
        u = (size * math.cos(a), -size * math.sin(a))
        w = (size * math.cos(b), -size * math.sin(b))
        d = (f'M {c[0] + u[0]:.1f} {c[1] + u[1]:.1f} L {c[0] + u[0] + w[0]:.1f} {c[1] + u[1] + w[1]:.1f} '
             f'L {c[0] + w[0]:.1f} {c[1] + w[1]:.1f}')
        self.s.path(d, col, 1.5)

    def poly(self, pts, col, opacity=0.12, w=2):
        d = 'M ' + ' L '.join(f'{self.P(p)[0]:.1f} {self.P(p)[1]:.1f}' for p in pts) + ' Z'
        self.s.add(f'<path d="{d}" fill="{col}" fill-opacity="{opacity}" stroke="{col}" stroke-width="{w}"/>')


def interior(v, p, q):
    """The two directions (a1, a2) whose counter-clockwise sweep is the interior angle p-v-q."""
    a1, a2 = ang(v, p), ang(v, q)
    return (a1, a2) if (a2 - a1) % 360 <= 180 else (a2, a1)


# ---------------- Angles and parallel lines ----------------

def angles_parallel():
    # two lines crossing at 25 and 155 degrees: top/bottom 130, left/right 50
    a, b, c, d = 205 - 155, 155 - 25, 25 - (-25), 335 - 205
    assert (a, b, c, d) == (50, 130, 50, 130) and a + b == 180 and b + c == 180 and a == c
    s = Svg(600, 300, 'Two straight lines cross and make four angles: a = 50° on the left, b = 130° on top, c = 50° on '
                      'the right, d = 130° below. a + b = 180° and b + c = 180° because each pair sits on a straight '
                      'line, so a = c: vertically opposite angles are equal')
    f = Frame(s, 190, 150, 1)
    for t in (25, 155):
        f.seg(on_circle(t, 150), on_circle(t + 180, 150), INK, 2.5)
    f.wedge((0, 0), 155, 205, 40, BLUE, 'a = 50°', 70)
    f.wedge((0, 0), 25, 155, 30, ORANGE, 'b = 130°', 52)
    f.wedge((0, 0), 335, 25, 40, BLUE, 'c = 50°', 70)
    f.wedge((0, 0), 205, 335, 30, ORANGE, 'd = 130°', 52)
    for i, (t, col) in enumerate([('a + b = 180°  (straight line)', INK), ('b + c = 180°  (straight line)', INK),
                                  ('so a + b = b + c', GREY), ('a = c', BLUE)]):
        s.text(380, 100 + 34 * i, t, 15 if i < 3 else 18, col, 'start', 'bold')
    s.save('sweep-geo-vertical-angles.svg', OUT)

    # transversal at 65 degrees across two parallels; a1 = 115
    tilt = 65
    X1, X2 = (0, 70), (-140 / math.tan(math.radians(tilt)), -70)
    vals = []
    for _ in (X1, X2):
        vals += [180 - tilt, tilt, tilt, 180 - tilt]   # upper-left, upper-right, lower-left, lower-right
    assert vals == [115, 65, 65, 115, 115, 65, 65, 115]
    s = Svg(720, 360, 'Angle chase across two parallel lines L1 and L2 cut by a transversal, starting from a1 = 115°. '
                      'At each crossing the four angles are 115°, 65°, 65°, 115°: a1 = a4 = a5 = a8 = 115° (blue) and '
                      'a2 = a3 = a6 = a7 = 65° (orange). Corresponding angles a1 and a5 are equal (F), alternate '
                      'a4 and a5 are equal (Z), co-interior a3 + a5 = 180° (C)')
    f = Frame(s, 250, 175, 1)
    for y, name in ((70, 'L1'), (-70, 'L2')):
        f.seg((-220, y), (220, y), INK, 2.5)
        f.label((-232, y), name, 0, 5, 14, INK, 'end')
    d = (math.cos(math.radians(tilt)), math.sin(math.radians(tilt)))
    f.seg((X1[0] + 110 * d[0], X1[1] + 110 * d[1]), (X2[0] - 110 * d[0], X2[1] - 110 * d[1]), GREY, 2.5)
    k = 0
    for X in (X1, X2):
        spots = [(tilt, 180), (0, tilt), (180, 180 + tilt), (180 + tilt, 360)]
        for a1, a2 in spots:
            v = vals[k]
            col = BLUE if v == 115 else ORANGE
            f.wedge(X, a1, a2, 22, col, f'a{k + 1} {v}°', 50 if v == 65 else 42, 12)
            k += 1
    s.text(500, 120, 'a1 = a5  corresponding (F)', 13, INK, 'start')
    s.text(500, 144, 'a4 = a5  alternate (Z)', 13, INK, 'start')
    s.text(500, 168, 'a3 + a5 = 180°  co-interior (C)', 13, INK, 'start')
    s.text(500, 206, 'only two values:', 12, GREY, 'start')
    s.text(500, 228, '115° and 65°', 15, BLUE, 'start', 'bold')
    s.save('sweep-geo-transversal-chase.svg', OUT)


# ---------------- Triangles and polygons ----------------

def triangles():
    A, B, C = (0, 0), (4, 0), (1, 3)
    x, y, a = angle_at(A, B, C), angle_at(B, A, C), angle_at(C, A, B)
    assert (round(x, 2), round(y, 2), round(a, 2)) == (71.57, 45.0, 63.43) and abs(x + y + a - 180) < 1e-9
    left, right = (ang(C, A) - 180), (360 - ang(C, B))      # the apex copies of x and y
    assert abs(left - x) < 1e-9 and abs(right - y) < 1e-9
    s = Svg(560, 330, 'Why a triangle\'s angles add to 180°. Triangle with angles x = 71.57° and y = 45° at the base and '
                      'a = 63.43° at the top. A line through the top, parallel to the base, makes copies of x and y '
                      'beside a (alternate angles). x, a, y now sit on one straight line, so x + a + y = 180°')
    f = Frame(s, 110, 270, 70)
    f.seg((-1.2, 3), (5.2, 3), GREEN, 2, '6 4')
    f.label((5.2, 3), 'parallel to the base', 0, -10, 11, GREEN, 'end', 'normal')
    f.poly([A, B, C], INK, 0.04)
    f.wedge(A, 0, ang(A, C), 30, BLUE, 'x 71.57°', 62)
    f.wedge(B, ang(B, C), 180, 30, ORANGE, 'y 45°', 54)
    f.wedge(C, ang(C, A), ang(C, B), 30, PURPLE, 'a', 42)
    f.wedge(C, 180, ang(C, A), 30, BLUE, 'x', 44)
    f.wedge(C, ang(C, B), 360, 30, ORANGE, 'y', 44)
    s.text(470, 120, 'x + a + y', 16, INK, 'middle', 'bold')
    s.text(470, 145, '71.57 + 63.43 + 45', 13, GREY)
    s.text(470, 172, '= 180°', 18, GREEN, 'middle', 'bold')
    s.save('sweep-geo-triangle-sum.svg', OUT)

    # exterior angle on (0,0), (5,0), (5,12)
    A, B, C = (0, 0), (5, 0), (5, 12)
    a, b, c = angle_at(A, B, C), angle_at(B, A, C), angle_at(C, A, B)
    e = 180 - c
    assert (round(a, 2), round(b, 2), round(c, 2), round(e, 2)) == (67.38, 90.0, 22.62, 157.38) and abs(e - a - b) < 1e-9
    s = Svg(560, 340, 'The exterior angle theorem on the triangle (0, 0), (5, 0), (5, 12). Its angles are 67.38°, 90° '
                      'and 22.62°. Extend the side through the top corner: the exterior angle there is 180 − 22.62 = '
                      '157.38°, which equals 67.38 + 90, the two angles at the other corners')
    f = Frame(s, 70, 300, 21)
    ext = (5 + 5 * 6 / 13, 12 + 12 * 6 / 13)
    f.seg(C, ext, GREY, 2, '6 4')
    f.poly([A, B, C], INK, 0.04)
    f.wedge(A, 0, ang(A, C), 30, BLUE, '67.38°', 58)
    f.corner(B, A, C, 12)
    f.label(B, '90°', 20, -18, 12, ORANGE)
    f.wedge(C, ang(C, A), ang(C, B), 40, GREY)
    f.label(C, '22.62°', 8, 62, 11, GREY, 'start')
    f.wedge(C, ang(C, B), ang(C, ext), 26, GREEN, 'e = 157.38°', 70)
    s.text(400, 150, 'e = 180 − 22.62 = 157.38°', 14, GREEN, 'middle', 'bold')
    s.text(400, 180, '67.38 + 90 = 157.38°', 14, INK, 'middle', 'bold')
    s.text(400, 210, 'exterior = sum of the two opposite', 12, GREY)
    s.save('sweep-geo-exterior-angle.svg', OUT)

    # SSA: A = 30, b = 8, a = 5 -> two triangles
    A = (0, 0)
    Cp = on_circle(30, 8)
    h = math.sqrt(25 - Cp[1] ** 2)
    B1, B2 = (Cp[0] - h, 0), (Cp[0] + h, 0)
    c1, c2 = dist(A, B1), dist(A, B2)
    assert round(c1, 4) == 3.9282 and round(c2, 4) == 9.9282
    assert round(angle_at(B1, A, Cp), 4) == 126.8699 and round(angle_at(B2, A, Cp), 4) == 53.1301
    assert abs(dist(Cp, B1) - 5) < 1e-9 and abs(dist(Cp, B2) - 5) < 1e-9
    s = Svg(620, 320, 'Why SSA is not a congruence rule. Angle A = 30°, side b = AC = 8, and side a = 5 swung from C. '
                      'The swinging side meets the base twice, at B1 and B2, so the same three facts give two '
                      'triangles: c = 3.93 with B = 126.87°, and c = 9.93 with B = 53.13°')
    f = Frame(s, 60, 260, 50)
    f.seg((0, 0), (11, 0), INK, 2)
    f.arc(Cp, 5, 200, 340, GREY, 1.5, '5 4')
    f.poly([A, B2, Cp], BLUE, 0.10)
    f.poly([A, B1, Cp], ORANGE, 0.18)
    f.wedge(A, 0, 30, 34, INK, '30°', 50)
    f.seg(Cp, B1, ORANGE, 3)
    f.seg(Cp, B2, BLUE, 3)
    for p, t, dx, dy, col in [(A, 'A', -10, 18, INK), (Cp, 'C', 0, -12, INK), (B1, 'B1', 0, 22, ORANGE),
                              (B2, 'B2', 0, 22, BLUE)]:
        f.dot(p, col)
        f.label(p, t, dx, dy, 14, col)
    f.label(on_circle(30, 4), 'b = 8', -14, -10, 13, INK)
    f.label(((Cp[0] + B1[0]) / 2, 2), 'a = 5', -26, 0, 12, ORANGE)
    f.label(((Cp[0] + B2[0]) / 2, 2), 'a = 5', 28, 0, 12, BLUE)
    s.text(20, 34, 'triangle 1: c = 3.93, B = 126.87°', 13, ORANGE, 'start', 'bold')
    s.text(20, 56, 'triangle 2: c = 9.93, B = 53.13°', 13, BLUE, 'start', 'bold')
    s.save('sweep-geo-ssa-two-triangles.svg', OUT)

    # similar triangles: stick 1.5 m casts 2 m; tower casts 40 m -> 30 m
    stick, sshadow, tshadow = 1.5, 2, 40
    tower = tshadow * stick / sshadow
    sun = math.degrees(math.atan2(stick, sshadow))
    assert tower == 30 and round(sun, 2) == 36.87
    s = Svg(620, 300, 'Measuring a tower with its shadow. A 1.5 m stick casts a 2 m shadow at the same moment the '
                      'tower casts a 40 m shadow. The sun\'s rays hit both at the same angle, 36.87°, so the triangles '
                      'are similar: height / shadow = 1.5 / 2 for both, and the tower is 40 × 1.5 / 2 = 30 m tall')
    f = Frame(s, 40, 250, 5.5)
    f.poly([(0, 0), (tshadow, 0), (tshadow, tower)], ORANGE, 0.12)
    f.wedge((0, 0), 0, sun, 40, ORANGE, '36.87°', 62, 11)
    f.label((tshadow / 2, 0), 'shadow 40 m', 0, 20, 12, INK)
    f.label((tshadow, tower / 2), 'tower ? = 30 m', 8, 0, 13, ORANGE, 'start')
    g = Frame(s, 420, 250, 50)
    g.poly([(0, 0), (sshadow, 0), (sshadow, stick)], BLUE, 0.12)
    g.wedge((0, 0), 0, sun, 34, BLUE, '36.87°', 56, 11)
    g.label((sshadow / 2, 0), 'shadow 2 m', 0, 20, 12, INK)
    g.label((sshadow, stick / 2), 'stick 1.5 m', 8, 0, 12, BLUE, 'start')
    s.text(470, 60, 'tower / 40 = 1.5 / 2', 14, INK, 'middle', 'bold')
    s.text(470, 86, 'tower = 30 m', 15, ORANGE, 'middle', 'bold')
    s.text(470, 112, '(stick drawn bigger, same shape)', 11, GREY)
    s.save('sweep-geo-shadow-similar.svg', OUT)

    # pentagon: 3 triangles -> 540, exterior 5 x 72 = 360
    n = 5
    pts = [on_circle(90 + 360 * i / n, 2) for i in range(n)]
    interior_each = angle_at(pts[0], pts[1], pts[-1])
    assert (n - 2) * 180 == 540 and round(interior_each, 6) == 108 and abs(n * (180 - interior_each) - 360) < 1e-9
    s = Svg(640, 320, 'Polygon angle sums on a regular pentagon. Left: lines from one corner cut it into 5 − 2 = 3 '
                      'triangles, so the inside angles add to 3 × 180 = 540°, 108° each. Right: walking round, you turn '
                      'through the exterior angle 72° at each corner, and 5 × 72 = 360°, one full turn')
    f = Frame(s, 160, 150, 50)
    for i, col in enumerate((BLUE, ORANGE, GREEN)):
        f.poly([pts[0], pts[i + 1], pts[i + 2]], col, 0.18, 1.5)
        cx = (pts[0][0] + pts[i + 1][0] + pts[i + 2][0]) / 3
        cy = (pts[0][1] + pts[i + 1][1] + pts[i + 2][1]) / 3
        f.label((cx, cy), f'{i + 1}', 0, 5, 15, col)
    s.text(160, 300, '3 triangles × 180° = 540°', 14, INK, 'middle', 'bold')
    g = Frame(s, 470, 150, 50)
    g.poly(pts, INK, 0.04)
    for i in range(n):
        p, q = pts[i], pts[(i + 1) % n]
        dx, dy = q[0] - p[0], q[1] - p[1]
        ext = (q[0] + 0.5 * dx, q[1] + 0.5 * dy)
        g.seg(q, ext, GREY, 1.5, '4 3')
        nxt = pts[(i + 2) % n]
        g.wedge(q, ang(q, ext), ang(q, nxt), 20, PURPLE, '72°', 34, 11)
    s.text(470, 300, '5 turns × 72° = 360°', 14, PURPLE, 'middle', 'bold')
    s.save('sweep-geo-polygon-angles.svg', OUT)


# ---------------- Constructions ----------------

def constructions():
    A, B, r = (-3, 0), (3, 0), 4
    h = math.sqrt(r * r - 9)
    Pt, Q, M = (0, h), (0, -h), (0, 0)
    assert dist(A, Pt) == dist(B, Pt) == 4 and dist(A, M) == dist(B, M) == 3 and abs(angle_at(M, B, Pt) - 90) < 1e-9
    s = Svg(560, 330, 'Perpendicular bisector of AB, with A and B 6 apart. Arcs of the same radius 4 from A and from B '
                      'cross at P and Q. AP = BP = AQ = BQ = 4, so APBQ is a rhombus, and PQ cuts AB at its midpoint M '
                      '(AM = MB = 3) at 90°')
    f = Frame(s, 280, 165, 34)
    a0 = math.degrees(math.atan2(h, 3))
    f.arc(A, r, -a0 - 15, a0 + 15, BLUE, 2)
    f.arc(B, r, 180 - a0 - 15, 180 + a0 + 15, ORANGE, 2)
    for p, q in ((A, Pt), (Pt, B), (B, Q), (Q, A)):
        f.seg(p, q, GREY, 1.5, '5 4')
    f.seg(A, B, INK, 3)
    f.seg((0, h + 0.8), (0, -h - 0.8), GREEN, 2.5)
    f.corner(M, B, Pt, 12, GREEN)
    for p, t, dx, dy in [(A, 'A', -14, 5), (B, 'B', 14, 5), (Pt, 'P', 14, -6), (Q, 'Q', 14, 14), (M, 'M', -14, 20)]:
        f.dot(p)
        f.label(p, t, dx, dy, 14)
    f.label((-1.5, 0), '3', 0, 18, 12, GREY)
    f.label((1.5, 0), '3', 0, 18, 12, GREY)
    f.label((-1.5, h / 2), '4', -10, -4, 12, BLUE)
    f.label((1.5, h / 2), '4', 10, -4, 12, ORANGE)
    s.save('sweep-geo-perp-bisector.svg', OUT)

    # angle bisector: arms at 0 and 70 degrees
    V, R1, R2 = (0, 0), 3, 2.5
    X, Y = on_circle(0, R1), on_circle(70, R1)
    # Z on the 35-degree line with |ZX| = R2: t^2 - 2 t R1 cos35 + R1^2 - R2^2 = 0, take the far root
    cs = math.cos(math.radians(35))
    t = R1 * cs + math.sqrt((R1 * cs) ** 2 - (R1 * R1 - R2 * R2))
    Z = on_circle(35, t)
    assert abs(dist(X, Z) - R2) < 1e-9 and abs(dist(Y, Z) - R2) < 1e-9
    assert abs(angle_at(V, X, Z) - 35) < 1e-9 and abs(angle_at(V, Y, Z) - 35) < 1e-9
    s = Svg(560, 320, 'Bisecting a 70° angle at V. An arc from V cuts the arms at X and Y (VX = VY). Equal arcs from X '
                      'and Y meet at Z (XZ = YZ). VZ is shared, so triangles VXZ and VYZ are congruent by SSS and VZ '
                      'splits the angle into 35° and 35°')
    f = Frame(s, 90, 270, 52)
    f.seg(V, on_circle(0, 8), INK, 2.5)
    f.seg(V, on_circle(70, 5), INK, 2.5)
    f.arc(V, R1, -8, 78, GREY, 1.5)
    f.arc(X, R2, ang(X, Z) - 18, ang(X, Z) + 18, BLUE, 2)
    f.arc(Y, R2, ang(Y, Z) - 18, ang(Y, Z) + 18, ORANGE, 2)
    f.seg(X, Z, BLUE, 1.5, '5 4')
    f.seg(Y, Z, ORANGE, 1.5, '5 4')
    f.seg(V, on_circle(35, 7.5), GREEN, 2.5)
    f.wedge(V, 0, 35, 44, BLUE, '35°', 64)
    f.wedge(V, 35, 70, 44, ORANGE, '35°', 64)
    for p, tx, dx, dy in [(V, 'V', -12, 16), (X, 'X', 4, 20), (Y, 'Y', -14, -4), (Z, 'Z', 12, -8)]:
        f.dot(p)
        f.label(p, tx, dx, dy, 14)
    s.text(440, 100, 'VX = VY  (same arc)', 13, INK, 'middle', 'bold')
    s.text(440, 126, 'XZ = YZ  (equal arcs)', 13, INK, 'middle', 'bold')
    s.text(440, 152, 'VZ shared → SSS', 13, INK, 'middle', 'bold')
    s.save('sweep-geo-angle-bisector.svg', OUT)

    # 60 degrees from an equilateral triangle, then halving
    A, B = (0, 0), (4, 0)
    C = on_circle(60, 4)
    assert abs(dist(A, C) - 4) < 1e-9 and abs(dist(B, C) - 4) < 1e-9
    assert all(abs(x - 60) < 1e-9 for x in (angle_at(A, B, C), angle_at(B, A, C), angle_at(C, A, B)))
    ladder = [[60 / 2 ** i for i in range(4)], [90 / 2 ** i for i in range(3)]]
    assert ladder == [[60, 30, 15, 7.5], [90, 45, 22.5]] and 60 + 15 == 75 and 60 + 45 == 105
    s = Svg(680, 300, 'The angles a compass and straightedge can make. Left: the arc from A through B and the arc from B '
                      'through A meet at C, so AB = AC = BC and every angle is 60°. Right: bisecting halves an angle, '
                      'giving 60, 30, 15, 7.5 and, from the perpendicular bisector, 90, 45, 22.5; sums such as '
                      '75 = 60 + 15 and 105 = 60 + 45 follow')
    f = Frame(s, 50, 250, 52)
    f.arc(A, 4, -10, 75, BLUE, 2)
    f.arc(B, 4, 105, 190, ORANGE, 2)
    f.poly([A, B, C], GREEN, 0.10)
    for v, p, q in ((A, B, C), (B, C, A), (C, A, B)):
        a1, a2 = interior(v, p, q)
        f.wedge(v, a1, a2, 22, GREEN, '60°', 40, 11)
    for p, t, dx, dy in [(A, 'A', -10, 16), (B, 'B', 10, 16), (C, 'C', 0, -12)]:
        f.dot(p)
        f.label(p, t, dx, dy, 14)
    for row, (vals, col, y) in enumerate([(ladder[0], GREEN, 90), (ladder[1], BLUE, 180)]):
        for i, v in enumerate(vals):
            x = 330 + i * 85
            box(s, x, y, 66, 40, f'{v:g}°', col, 15)
            if i < len(vals) - 1:
                arrow(s, x + 68, y + 20, x + 83, y + 20, GREY, 1.5)
                s.text(x + 75, y + 12, '½', 11, GREY)
    s.text(330, 78, 'from the equilateral triangle', 11, GREY, 'start')
    s.text(330, 168, 'from the perpendicular bisector', 11, GREY, 'start')
    s.text(330, 260, 'sums: 75° = 60° + 15°,  105° = 60° + 45°', 13, INK, 'start', 'bold')
    s.save('sweep-geo-constructible-angles.svg', OUT)


# ---------------- Circle theorems ----------------

def circle_theorems():
    O, r = (0.0, 0.0), 5
    A, B, Pp, Q = on_circle(200, r), on_circle(340, r), on_circle(120, r), on_circle(300, r)
    aob, apb = angle_at(O, A, B), angle_at(Pp, A, B)
    a, b = angle_at(A, O, Pp), angle_at(B, O, Pp)
    assert abs(angle_at(Pp, O, A) - a) < 1e-9 and abs(angle_at(Pp, O, B) - b) < 1e-9     # isosceles
    assert round(aob, 6) == 140 and round(apb, 6) == 70 and abs(a + b - 70) < 1e-9
    assert abs(angle_at(O, A, Q) - 2 * a) < 1e-9 and abs(angle_at(O, B, Q) - 2 * b) < 1e-9
    assert (round(a), round(b)) == (50, 20)
    s = Svg(620, 340, 'The central angle theorem on a circle of radius 5. Chord AB subtends 140° at the centre O and 70° '
                      'at P on the major arc. The proof: PO extended to Q splits it into two isosceles triangles, OAP '
                      'with base angles a = 50° and OBP with b = 20°. The exterior angles at O are 2a = 100° and 2b = '
                      '40°, which add to 140° = 2 × 70°')
    f = Frame(s, 190, 170, 28)
    f.circ(O, r, INK, 2)
    f.poly([O, A, Pp], BLUE, 0.10, 1.5)
    f.poly([O, B, Pp], ORANGE, 0.10, 1.5)
    f.seg(O, Q, GREY, 1.5, '5 4')
    f.wedge(Pp, *interior(Pp, A, O), 34, BLUE, 'a', 46)
    f.wedge(Pp, *interior(Pp, O, B), 34, ORANGE, 'b', 46)
    f.wedge(A, *interior(A, O, Pp), 30, BLUE, 'a', 42)
    f.wedge(B, *interior(B, Pp, O), 30, ORANGE, 'b', 42)
    f.wedge(O, *interior(O, A, Q), 20, BLUE, '2a', 34, 11)
    f.wedge(O, *interior(O, Q, B), 20, ORANGE, '2b', 34, 11)
    for p, t, dx, dy in [(O, 'O', -14, -6), (A, 'A', -14, 10), (B, 'B', 14, 10), (Pp, 'P', -8, -12),
                         (Q, 'Q', 6, 18)]:
        f.dot(p)
        f.label(p, t, dx, dy, 14)
    lines = [('a = 50°,  b = 20°', INK), ('angle APB = a + b = 70°', INK), ('angle AOB = 2a + 2b', INK),
             ('= 100° + 40° = 140°', GREEN), ('= 2 × 70°', GREEN)]
    for i, (t, col) in enumerate(lines):
        s.text(380, 110 + 30 * i, t, 14, col, 'start', 'bold')
    s.save('sweep-circle-central-angle.svg', OUT)

    # three corollaries, one panel each
    D1, D2 = on_circle(0, r), on_circle(180, r)
    semi = [angle_at(on_circle(t, r), D1, D2) for t in (37, 143, 250)]
    same = [angle_at(on_circle(t, r), A, B) for t in (30, 60, 90, 120)]
    quad = [on_circle(t, r) for t in (20, 100, 190, 300)]
    qa = [angle_at(quad[i], quad[i - 1], quad[(i + 1) % 4]) for i in range(4)]
    assert all(abs(x - 90) < 1e-9 for x in semi) and all(abs(x - 70) < 1e-9 for x in same)
    assert [round(x, 6) for x in qa] == [100, 95, 80, 85]
    s = Svg(800, 320, 'The three corollaries of the central angle theorem, each on a circle of radius 5. Left: every point '
                      'on the circle sees the diameter at 90°. Middle: P at 30°, 60°, 90° and 120° round the arc all '
                      'see chord AB at the same 70°. Right: the cyclic quadrilateral has angles 100°, 95°, 80°, 85°, so '
                      'opposite pairs add to 180°')
    for k, (title, sub) in enumerate([('angle in a semicircle', 'always 90°'),
                                      ('angles in the same segment', 'all 70°'),
                                      ('cyclic quadrilateral', '100 + 80 = 95 + 85 = 180')]):
        cx = 135 + 265 * k
        s.text(cx, 30, title, 14, INK, 'middle', 'bold')
        s.text(cx, 300, sub, 13, GREEN, 'middle', 'bold')
        f = Frame(s, cx, 165, 22)
        f.circ(O, r, GREY, 1.5)
        f.dot(O, GREY, 3)
        if k == 0:
            f.seg(D1, D2, INK, 2.5)
            for t, col in zip((37, 143, 250), (BLUE, ORANGE, PURPLE)):
                p = on_circle(t, r)
                f.seg(D1, p, col, 1.5)
                f.seg(D2, p, col, 1.5)
                f.corner(p, D1, D2, 10, col)
        elif k == 1:
            f.seg(A, B, INK, 2.5)
            for t, col in zip((30, 60, 90, 120), (BLUE, ORANGE, GREEN, PURPLE)):
                p = on_circle(t, r)
                f.seg(A, p, col, 1.2)
                f.seg(B, p, col, 1.2)
                f.wedge(p, *interior(p, A, B), 16, col)
            f.label(on_circle(90, r), '70°', 0, -10, 12, GREEN)
        else:
            f.poly(quad, BLUE, 0.08)
            for p, v, col in zip(quad, qa, (BLUE, ORANGE, BLUE, ORANGE)):
                i = quad.index(p)
                f.wedge(p, *interior(p, quad[i - 1], quad[(i + 1) % 4]), 18, col, f'{v:.0f}°', 34, 11)
    s.save('sweep-circle-corollaries.svg', OUT)

    # chords in a circle of radius 13: 10 long sits 12 out, 24 long sits 5 out, 26 long is the diameter
    R = 13
    rows = [(10, 12), (24, -5), (26, 0)]
    for L, d in rows:
        assert R * R == d * d + (L / 2) ** 2
    s = Svg(600, 340, 'Chords and the centre in a circle of radius 13. The perpendicular from O cuts each chord in half, '
                      'and r² = d² + ℓ². A chord of 10 (half 5) sits d = 12 from O; a chord of 24 (half 12) sits d = '
                      '5 from O; the chord of 26 passes through O, d = 0: the diameter. Longer chord, closer to the '
                      'centre')
    f = Frame(s, 190, 170, 11.5)
    f.circ(O, R, INK, 2)
    for (L, d), col in zip(rows, (BLUE, ORANGE, GREEN)):
        hl = L / 2
        f.seg((-hl, d), (hl, d), col, 3)
        if d:
            f.seg(O, (0, d), col, 1.5, '4 3')
            f.corner((0, d), (hl, d), O, 8, col)
    f.seg(O, (12, -5), ORANGE, 1.5)
    f.label((6, -2.5), 'r = 13', 18, -2, 12, ORANGE)
    f.label((0, 6), 'd = 12', -6, 0, 11, BLUE, 'end')
    f.label((0, -2.5), 'd = 5', -6, 0, 11, ORANGE, 'end')
    f.dot(O)
    f.label(O, 'O', -10, -6, 13)
    for i, (t, col) in enumerate([('r² = d² + ℓ²', INK), ('10: 13² = 12² + 5²', BLUE), ('24: 13² = 5² + 12²', ORANGE),
                                  ('26: d = 0, a diameter', GREEN)]):
        s.text(390, 110 + 34 * i, t, 15 if i == 0 else 13, col, 'start', 'bold')
    s.save('sweep-circle-chords.svg', OUT)


# ---------------- Tangents ----------------

def tangent_lines(P, r, c=(0.0, 0.0)):
    d2 = (P[0] - c[0]) ** 2 + (P[1] - c[1]) ** 2
    # contact points for P on the x-axis: x = r^2 / OP, y = ± r * PT / OP
    op = math.sqrt(d2)
    pt = math.sqrt(d2 - r * r)
    return (r * r / op, r * pt / op), (r * r / op, -r * pt / op), pt


def line_circle(p, direction, r, c=(0.0, 0.0)):
    dx, dy = direction
    n = math.hypot(dx, dy)
    dx, dy = dx / n, dy / n
    fx, fy = p[0] - c[0], p[1] - c[1]
    b = 2 * (fx * dx + fy * dy)
    cc = fx * fx + fy * fy - r * r
    disc = b * b - 4 * cc
    sd = math.sqrt(disc)
    return [(p[0] + t * dx, p[1] + t * dy) for t in ((-b - sd) / 2, (-b + sd) / 2)]


def tangents():
    O, r, P = (0.0, 0.0), 6, (10.0, 0.0)
    T1, T2, pt = tangent_lines(P, r)
    assert (round(T1[0], 9), round(T1[1], 9)) == (3.6, 4.8) and pt == 8
    assert abs(dist(P, T1) - 8) < 1e-9 and abs(dist(P, T2) - 8) < 1e-9
    assert abs(angle_at(T1, O, P) - 90) < 1e-9 and abs(angle_at(T2, O, P) - 90) < 1e-9
    half = angle_at(P, T1, O)
    assert round(half, 2) == 36.87 and abs(half - angle_at(P, T2, O)) < 1e-9
    s = Svg(600, 320, 'Two tangents from P, 10 from the centre of a circle of radius 6. Each touches at a right angle to '
                      'the radius (OT ⊥ PT). The right triangles OT1P and OT2P are congruent by RHS, so both tangents '
                      'are √(10² − 6²) = 8 long, and OP bisects the angle at P: 36.87° on each side')
    f = Frame(s, 160, 160, 22)
    f.circ(O, r, INK, 2)
    for T, col in ((T1, BLUE), (T2, ORANGE)):
        f.poly([O, T, P], col, 0.10, 1.5)
        f.seg(P, T, col, 3)
        f.corner(T, O, P, 10, col)
    f.seg(O, P, GREY, 1.5, '5 4')
    f.wedge(P, *interior(P, T1, O), 46, BLUE, '36.87°', 70, 11)
    f.wedge(P, *interior(P, O, T2), 46, ORANGE, '36.87°', 70, 11)
    for p, t, dx, dy in [(O, 'O', -12, 5), (P, 'P', 14, 5), (T1, 'T1', -6, -12), (T2, 'T2', -6, 20)]:
        f.dot(p)
        f.label(p, t, dx, dy, 14)
    f.label(((T1[0] + P[0]) / 2, (T1[1] + P[1]) / 2), 'PT1 = 8', 10, -6, 12, BLUE, 'start')
    f.label(((T2[0] + P[0]) / 2, (T2[1] + P[1]) / 2), 'PT2 = 8', 10, 16, 12, ORANGE, 'start')
    f.label((T1[0] / 2, T1[1] / 2), 'r = 6', -10, 0, 12, INK, 'end')
    f.label((8, 0), 'OP = 10', 0, 18, 12, GREY)
    s.save('sweep-tangent-two-tangents.svg', OUT)

    # alternate segment: r = 5, A at 180 (tangent vertical), B at 100
    r = 5
    A, B = on_circle(180, r), on_circle(100, r)
    up = (A[0], A[1] + 1)
    tc = angle_at(A, up, B)
    Cs = [on_circle(t, r) for t in (250, 300, 350)]
    assert round(tc, 6) == 40 and all(abs(angle_at(C, A, B) - 40) < 1e-9 for C in Cs)
    s = Svg(560, 370, 'The alternate segment theorem. The tangent at A and the chord AB make an angle of 40°. Points C '
                      'in the other (alternate) segment of the circle, at 250°, 300° and 350°, all see chord AB at the '
                      'same 40°')
    f = Frame(s, 250, 190, 26)
    f.circ(O, r, INK, 2)
    f.seg((A[0], -6), (A[0], 6), GREEN, 2.5)
    f.label((A[0], 6), 'tangent at A', 0, -8, 12, GREEN)
    f.seg(A, B, INK, 3)
    for C, col in zip(Cs, (BLUE, ORANGE, PURPLE)):
        f.seg(A, C, col, 1.3)
        f.seg(B, C, col, 1.3)
        f.wedge(C, *interior(C, A, B), 20, col)
        f.dot(C, col)
    f.wedge(A, *interior(A, up, B), 40, GREEN, '40°', 56)
    f.label(Cs[1], '40° at every C', 0, 22, 12, ORANGE)
    for p, t, dx, dy in [(A, 'A', -14, 16), (B, 'B', 0, -10)]:
        f.dot(p)
        f.label(p, t, dx, dy, 14)
    s.text(470, 150, 'tangent–chord angle', 12, GREEN)
    s.text(470, 172, '= angle in the', 12, INK)
    s.text(470, 192, 'alternate segment', 12, INK)
    s.save('sweep-tangent-alternate-segment.svg', OUT)

    # power of a point: OP = 10, r = 6 -> 64 on every line
    r, P = 6, (10.0, 0.0)
    power = 10 ** 2 - r ** 2
    sec = line_circle(P, (-1, 0), r)
    pa, pb = dist(P, sec[0]), dist(P, sec[1])
    other = line_circle(P, (-10, 3), r)
    qa, qb = dist(P, other[0]), dist(P, other[1])
    assert power == 64 and (round(pa, 9), round(pb, 9)) == (4, 16) and abs(qa * qb - 64) < 1e-9
    assert (round(qa, 2), round(qb, 2)) == (4.31, 14.85)
    s = Svg(640, 320, 'Power of a point. P is 10 from the centre of a circle of radius 6, so OP² − r² = 100 − 36 = 64. '
                      'Every line through P gives the same product: the line through the centre meets the circle at 4 '
                      'and 16 (4 × 16 = 64), a slanted line at 4.31 and 14.85 (4.31 × 14.85 ≈ 64, exactly 64 before rounding), and the tangent '
                      'touches once at 8 (8 × 8 = 64)')
    f = Frame(s, 160, 160, 18)
    f.circ(O, r, INK, 2)
    f.seg(P, sec[1], BLUE, 2.5)
    f.seg(P, other[1], ORANGE, 2.5)
    f.seg(P, T1, GREEN, 2.5)
    for p, col in ((sec[0], BLUE), (sec[1], BLUE), (other[0], ORANGE), (other[1], ORANGE), (T1, GREEN), (P, INK)):
        f.dot(p, col)
    f.dot(O, GREY, 3)
    f.label(P, 'P', 12, 5, 14)
    f.label(O, 'O', 0, 16, 12, GREY)
    for i, (t, col) in enumerate([('OP² − r² = 100 − 36 = 64', INK), ('4 × 16 = 64', BLUE),
                                  ('4.31 × 14.85 ≈ 64', ORANGE), ('8 × 8 = 64  (tangent)', GREEN)]):
        s.text(400, 100 + 34 * i, t, 14, col, 'start', 'bold')
    s.save('sweep-tangent-power.svg', OUT)


# ---------------- Coordinate geometry ----------------

def grid(f, xr, yr, step=1, labels=True):
    """Light grid and axes for a Frame over x in xr and y in yr (math units)."""
    for x in range(xr[0], xr[1] + 1, step):
        f.seg((x, yr[0]), (x, yr[1]), LIGHT, 1)
        if labels and x:
            f.label((x, 0), str(x), 0, 15, 10, GREY, 'middle', 'normal')
    for y in range(yr[0], yr[1] + 1, step):
        f.seg((xr[0], y), (xr[1], y), LIGHT, 1)
        if labels and y:
            f.label((0, y), str(y), -6, 4, 10, GREY, 'end', 'normal')
    f.seg((xr[0], 0), (xr[1], 0), GREY, 1.5)
    f.seg((0, yr[0]), (0, yr[1]), GREY, 1.5)


def coordinate_geometry():
    A, B = (1, 2), (7, 10)
    run, rise = B[0] - A[0], B[1] - A[1]
    M = ((A[0] + B[0]) / 2, (A[1] + B[1]) / 2)
    assert (run, rise, dist(A, B), M, Fr(rise, run)) == (6, 8, 10, (4, 6), Fr(4, 3))
    s = Svg(560, 360, 'Distance, midpoint and gradient for A(1, 2) and B(7, 10). The run is 7 − 1 = 6 and the rise is '
                      '10 − 2 = 8, so AB = √(6² + 8²) = 10 by Pythagoras, the midpoint is M(4, 6), the average of the '
                      'coordinates, and the gradient is rise / run = 8 / 6 = 4/3')
    f = Frame(s, 50, 320, 27)
    grid(f, (0, 8), (0, 11))
    f.seg(A, (B[0], A[1]), ORANGE, 2.5, '6 4')
    f.seg((B[0], A[1]), B, GREEN, 2.5, '6 4')
    f.seg(A, B, BLUE, 3)
    f.corner((B[0], A[1]), A, B, 10)
    f.label((4, 2), 'run = 6', 0, -8, 12, ORANGE)
    f.label((7, 6), 'rise = 8', 8, 4, 12, GREEN, 'start')
    f.label((3, 7), 'AB = 10', -4, -4, 13, BLUE, 'end')
    for p, t, dx, dy, col in [(A, 'A(1, 2)', 8, 22, INK), (B, 'B(7, 10)', -8, -8, INK), (M, 'M(4, 6)', 10, 14, PURPLE)]:
        f.dot(p, col, 5)
        f.label(p, t, dx, dy, 13, col, 'end' if t[0] == 'B' else 'start')
    s.text(420, 90, 'AB = √(6² + 8²) = 10', 14, BLUE, 'start', 'bold')
    s.text(420, 120, 'M = ((1+7)/2, (2+10)/2)', 13, PURPLE, 'start', 'bold')
    s.text(420, 140, '   = (4, 6)', 13, PURPLE, 'start', 'bold')
    s.text(420, 170, 'm = 8 / 6 = 4/3', 14, GREEN, 'start', 'bold')
    s.save('sweep-coord-distance-midpoint-gradient.svg', OUT)

    # perpendicular gradients: m1 = 2, m2 = -1/2
    m1, m2 = Fr(2), Fr(-1, 2)
    u, v = (1, m1), (1, m2)
    assert m1 * m2 == -1 and u[0] * v[0] + u[1] * v[1] == 0
    s = Svg(560, 330, 'Perpendicular gradients. The line y = 2x has direction (1, 2): one across, two up. The line '
                      'y = −x/2 has direction (1, −1/2). Their dot product is 1 × 1 + 2 × (−1/2) = 0, so they meet at '
                      '90°, and the gradients multiply to 2 × (−1/2) = −1')
    f = Frame(s, 200, 175, 34)
    grid(f, (-4, 4), (-4, 4))
    f.seg((-2, -4), (2, 4), BLUE, 2.5)
    f.seg((-4, 2), (4, -2), ORANGE, 2.5)
    arrow(s, *f.P((0, 0)), *f.P((1, 2)), BLUE, 3)
    arrow(s, *f.P((0, 0)), *f.P((1, -0.5)), ORANGE, 3)
    f.corner((0, 0), (1, 2), (1, -0.5), 12)
    f.label((2, 4), 'y = 2x', 8, 10, 13, BLUE, 'start')
    f.label((4, -2), 'y = −x/2', 0, 18, 13, ORANGE, 'end')
    f.label((1, 2), '(1, 2)', 8, 0, 12, BLUE, 'start')
    f.label((1, -0.5), '(1, −½)', 4, 24, 12, ORANGE, 'start')
    s.text(410, 120, 'dot product', 12, GREY, 'start')
    s.text(410, 145, '1·1 + 2·(−½) = 0', 14, INK, 'start', 'bold')
    s.text(410, 185, 'm₁ m₂ = 2 × (−½)', 14, INK, 'start', 'bold')
    s.text(410, 210, '= −1', 16, GREEN, 'start', 'bold')
    s.save('sweep-coord-perpendicular.svg', OUT)

    # distance from a point to 3x - 4y = 0
    a, b, c = 3, -4, 0
    pts = [(0, 5), (-3, 4), (8, 6)]
    ds = [abs(a * x + b * y + c) / math.hypot(a, b) for x, y in pts]
    assert ds == [4, 5, 0]
    s = Svg(660, 330, 'Distance from a point to the line 3x − 4y = 0, the line through (0, 0) and (4, 3). For (0, 5): '
                      '|0 − 20| / √(9 + 16) = 20 / 5 = 4. For (−3, 4): |−9 − 16| / 5 = 25 / 5 = 5. For (8, 6): '
                      '|24 − 24| / 5 = 0, it is on the line. The distance is measured along the perpendicular, the '
                      'shortest way')
    f = Frame(s, 170, 230, 24)
    grid(f, (-6, 9), (-2, 7), 1, False)
    for x in (-5, 5):
        f.label((x, 0), str(x), 0, 15, 10, GREY, 'middle', 'normal')
    f.label((0, 5), '5', -6, 4, 10, GREY, 'end', 'normal')
    f.seg((-2.67, -2), (9, 6.75), INK, 2.5)
    f.label((6, 4.5), '3x − 4y = 0', 12, 16, 13, INK, 'start')
    for (x, y), d, col in zip(pts, ds, (BLUE, ORANGE, GREEN)):
        k = (a * x + b * y + c) / (a * a + b * b)
        foot = (x - k * a, y - k * b)
        if d:
            f.seg((x, y), foot, col, 2.5, '5 3')
            f.corner(foot, (x, y), (9, 6.75), 9, col)
            f.label(((x + foot[0]) / 2, (y + foot[1]) / 2), f'd = {d:g}', -14, -6, 13, col, 'end')
        f.dot((x, y), col, 5)
        f.label((x, y), f'({x}, {y})'.replace('-', '−'), -10 if d == 0 else 8, -8, 12, col, 'end' if d == 0 else 'start')
    s.text(410, 90, 'd = |ax₀ + by₀ + c| / √(a² + b²)', 13, INK, 'start', 'bold')
    s.text(410, 120, '(0, 5): 20 / 5 = 4', 13, BLUE, 'start', 'bold')
    s.text(410, 145, '(−3, 4): 25 / 5 = 5', 13, ORANGE, 'start', 'bold')
    s.text(410, 170, '(8, 6): 0 / 5 = 0', 13, GREEN, 'start', 'bold')
    s.save('sweep-coord-point-line-distance.svg', OUT)

    # line meets circle x^2 + y^2 = 10, lines y = 3x + c: disc = 400 - 4c^2
    R2 = 10
    cases = []
    for cc in (2, 10, 12):
        A2, B2, C2 = 1 + 9, 6 * cc, cc * cc - R2
        disc = B2 * B2 - 4 * A2 * C2
        cases.append(disc)
    assert cases == [384, 0, -176]
    tx = -6 * 10 / 20
    assert (tx, 3 * tx + 10) == (-3, 1)
    xs = [(-12 + s_ * math.sqrt(384)) / 20 for s_ in (-1, 1)]
    assert all(abs(x * x + (3 * x + 2) ** 2 - 10) < 1e-9 for x in xs)
    s = Svg(600, 360, 'A line meeting a circle. Put y = 3x + c into x² + y² = 10 to get 10x² + 6cx + c² − 10 = 0, whose '
                      'discriminant is 400 − 4c². For c = 2 it is 384 > 0: two crossing points. For c = 10 it is 0: '
                      'one point, (−3, 1), a tangent. For c = 12 it is −176 < 0: the line misses')
    f = Frame(s, 250, 220, 36)
    grid(f, (-5, 3), (-4, 3), 1, False)
    f.circ((0, 0), math.sqrt(R2), INK, 2.5)
    for cc, col, lab in ((2, BLUE, 'c = 2: disc 384, two points'), (10, GREEN, 'c = 10: disc 0, tangent'),
                         (12, RED, 'c = 12: disc −176, misses')):
        x0, x1 = (-4 - cc) / 3, (3 - cc) / 3
        x0, x1 = max(x0, -5), min(x1, 3)
        f.seg((x0, 3 * x0 + cc), (x1, 3 * x1 + cc), col, 2.5)
    for x in xs:
        f.dot((x, 3 * x + 2), BLUE, 5)
    f.dot((-3, 1), GREEN, 6)
    f.label((-3, 1), '(−3, 1)', 10, 16, 12, GREEN, 'start')
    for i, (t, col) in enumerate([('c = 2: 384 → 2 points', BLUE), ('c = 10: 0 → tangent', GREEN),
                                  ('c = 12: −176 → misses', RED)]):
        s.text(410, 110 + 30 * i, t, 13, col, 'start', 'bold')
    s.text(410, 80, 'disc = 400 − 4c²', 14, INK, 'start', 'bold')
    s.save('sweep-coord-line-circle.svg', OUT)

    # rhombus proof with p = 3, q = 4, s = 5
    p, q, sd = 3, 4, 5
    A, B, C, D = (0, 0), (p, q), (p + sd, q), (sd, 0)
    assert p * p + q * q == sd * sd and all(dist(*e) == 5 for e in ((A, B), (B, C), (C, D), (D, A)))
    mid1, mid2 = ((A[0] + C[0]) / 2, (A[1] + C[1]) / 2), ((B[0] + D[0]) / 2, (B[1] + D[1]) / 2)
    mac, mbd = Fr(C[1] - A[1], C[0] - A[0]), Fr(D[1] - B[1], D[0] - B[0])
    assert mid1 == mid2 == (4, 2) and (mac, mbd, mac * mbd) == (Fr(1, 2), Fr(-2), -1)
    s = Svg(560, 300, 'The coordinate proof on a real rhombus: p = 3, q = 4, s = 5 gives A(0, 0), B(3, 4), C(8, 4), '
                      'D(5, 0), all sides 5. Both diagonals have midpoint (4, 2), so they bisect each other. Their '
                      'gradients are 4/8 = 1/2 and −4/2 = −2, which multiply to −1, so they cross at 90°')
    f = Frame(s, 50, 250, 38)
    grid(f, (0, 9), (0, 5), 1, False)
    f.poly([A, B, C, D], BLUE, 0.10)
    f.seg(A, C, ORANGE, 2.5)
    f.seg(B, D, GREEN, 2.5)
    f.corner((4, 2), C, B, 10)
    for pt, t, dx, dy in [(A, 'A(0, 0)', -4, 18), (B, 'B(3, 4)', -4, -10), (C, 'C(8, 4)', 4, -10), (D, 'D(5, 0)', 6, 18)]:
        f.dot(pt)
        f.label(pt, t, dx, dy, 12, INK, 'start' if t[0] in 'ACD' else 'end')
    f.dot((4, 2), PURPLE, 5)
    f.label((4, 2), '(4, 2)', 10, 18, 12, PURPLE, 'start')
    s.text(430, 110, 'AC: 4/8 = ½', 13, ORANGE, 'start', 'bold')
    s.text(430, 135, 'BD: −4/2 = −2', 13, GREEN, 'start', 'bold')
    s.text(430, 165, '½ × (−2) = −1', 14, INK, 'start', 'bold')
    s.text(430, 195, 'both midpoints (4, 2)', 12, PURPLE, 'start', 'bold')
    s.save('sweep-coord-rhombus.svg', OUT)


# ================= Batch 3b: trigonometry, mensuration, latitude/longitude, 3D =================

def curve_pts(f, fx, fy, a, b, n=200):
    """Path through (fx(t), fy(t)) for t in [a, b], drawn in Frame f."""
    pts = [f.P((fx(a + (b - a) * i / n), fy(a + (b - a) * i / n))) for i in range(n + 1)]
    return 'M ' + ' L '.join(f'{x:.1f} {y:.1f}' for x, y in pts)


def lines_text(s, x, y, rows, size=13, gap=26, anchor='start'):
    for i, (t, col) in enumerate(rows):
        s.text(x, y + gap * i, t, size, col, anchor, 'bold')


# ---------------- Trigonometry 1: ratios ----------------

def trig_ratios():
    th = math.degrees(math.atan2(3, 4))
    for k in (1, 2, 3):
        o, a = 3 * k, 4 * k
        h = math.hypot(o, a)
        assert abs(o / h - 0.6) < 1e-12 and abs(a / h - 0.8) < 1e-12 and abs(o / a - 0.75) < 1e-12
    assert round(th, 2) == 36.87
    s = Svg(600, 300, 'Three right triangles with the same angle θ = 36.87°: legs 4 and 3, then 8 and 6, then 12 and 9 '
                      '(hypotenuses 5, 10, 15). Every one gives sin θ = 0.6, cos θ = 0.8 and tan θ = 0.75, so the ratio '
                      'depends only on the angle, not on the size')
    f = Frame(s, 40, 260, 26)
    for k, col in ((3, GREEN), (2, ORANGE), (1, BLUE)):
        f.poly([(0, 0), (4 * k, 0), (4 * k, 3 * k)], col, 0.10, 2)
        f.label((4 * k, 3 * k), f'{4 * k}, {3 * k}, {5 * k}', 6, 0, 12, col, 'start')
    f.wedge((0, 0), 0, th, 40, INK, 'θ', 54)
    lines_text(s, 400, 90, [('sin θ = 3/5 = 6/10 = 9/15 = 0.6', INK), ('cos θ = 4/5 = 8/10 = 12/15 = 0.8', INK),
                            ('tan θ = 3/4 = 6/8 = 9/12 = 0.75', INK), ('same angle → same ratios', GREEN)], 12, 30)
    s.save('sweep-trig-scale.svg', OUT)

    s = Svg(620, 300, 'Where the exact values come from. Left: half a unit square, legs 1 and 1, hypotenuse √2, angles '
                      '45°: sin 45° = cos 45° = 1/√2, tan 45° = 1. Right: half an equilateral triangle of side 2, sides '
                      '1, √3 and 2, angles 30° and 60°: sin 30° = 1/2, cos 30° = √3/2, sin 60° = √3/2, cos 60° = 1/2')
    f = Frame(s, 60, 230, 150)
    f.poly([(0, 0), (1, 0), (1, 1)], BLUE, 0.12)
    f.seg((0, 0), (0, 1), GREY, 1.2, '4 3')
    f.seg((0, 1), (1, 1), GREY, 1.2, '4 3')
    f.wedge((0, 0), 0, 45, 34, BLUE, '45°', 52)
    f.corner((1, 0), (0, 0), (1, 1), 10)
    f.label((0.5, 0), '1', 0, 18, 13)
    f.label((1, 0.5), '1', 10, 4, 13, INK, 'start')
    f.label((0.5, 0.5), '√2', -10, -6, 13, BLUE, 'end')
    s.text(135, 280, 'sin 45° = cos 45° = 1/√2', 12, BLUE)
    r3 = math.sqrt(3)
    g = Frame(s, 330, 230, 100)
    g.poly([(0, 0), (r3, 0), (r3, 1)], ORANGE, 0.12)
    g.wedge((0, 0), 0, 30, 40, ORANGE, '30°', 58)
    g.wedge((r3, 1), 180 + 30, 270, 26, PURPLE, '60°', 40)
    g.corner((r3, 0), (0, 0), (r3, 1), 10)
    g.label((r3 / 2, 0), '√3', 0, 18, 13)
    g.label((r3, 0.5), '1', 10, 4, 13, INK, 'start')
    g.label((r3 / 2, 0.5), '2', -10, -6, 13, ORANGE, 'end')
    assert abs(math.hypot(r3, 1) - 2) < 1e-12
    s.text(450, 262, 'sin 30° = 1/2,  cos 30° = √3/2', 12, ORANGE)
    s.text(450, 282, 'sin 60° = √3/2, cos 60° = 1/2', 12, PURPLE)
    s.save('sweep-trig-exact-triangles.svg', OUT)

    H, EYE, D, STEP = 18.0, 1.6, 25.0, 15.0
    al = math.atan((H - EYE) / D)
    be = math.atan((H - EYE) / (D + STEP))
    h = STEP * math.tan(al) * math.tan(be) / (math.tan(al) - math.tan(be))
    assert (round(math.degrees(al), 4), round(math.degrees(be), 4)) == (33.2649, 22.2936)
    assert abs(h - 16.4) < 1e-9 and abs(h + EYE - H) < 1e-9
    s = Svg(640, 300, 'Measuring a tree without reaching its base, from the lab: eye height 1.6 m. From the first spot '
                      'the top is at 33.26° elevation; walk 15 m straight back and it is at 22.29°. Then h = 15 tan α '
                      'tan β / (tan α − tan β) = 16.4 m above eye level, so the tree is 16.4 + 1.6 = 18 m, and the '
                      'distance to the base (25 m) was never measured')
    f = Frame(s, 40, 250, 12)
    T = (40, 0)
    f.seg((-1, 0), (44, 0), INK, 2)
    f.seg(T, (40, H), GREEN, 5)
    f.label((40, H), 'tree 18 m', 0, -8, 12, GREEN)
    for x0, ang_, col, lab in ((15, al, BLUE, 'α = 33.26°'), (0, be, ORANGE, 'β = 22.29°')):
        f.seg((x0, 0), (x0, EYE), GREY, 2)
        f.seg((x0, EYE), (40, H), col, 2)
        f.seg((x0, EYE), (40, EYE), GREY, 1, '4 3')
        f.wedge((x0, EYE), 0, math.degrees(ang_), 46 if x0 else 60, col, lab, 84 if x0 else 100, 11)
    f.label((7.5, 0), 'walk back 15 m', 0, 18, 12, ORANGE)
    f.label((27.5, 0), '25 m (unknown)', 0, 18, 12, GREY)
    f.label((40, (H + EYE) / 2), 'h = 16.4', 8, 0, 12, INK, 'start')
    f.label((40, EYE / 2), 'eye 1.6', 8, 4, 11, GREY, 'start')
    s.text(20, 36, 'h = 15 tan α tan β / (tan α − tan β)', 12, INK, 'start', 'bold')
    s.text(20, 58, '= 16.4 m;  16.4 + 1.6 = 18 m', 12, GREEN, 'start', 'bold')
    s.save('sweep-trig-two-observations.svg', OUT)


# ---------------- Trigonometry 2: unit circle, graphs, identities ----------------

def trig_unit_circle():
    O = (0, 0)
    P1, P2 = on_circle(30, 1), on_circle(135, 1)
    assert (round(P1[0], 3), round(P1[1], 3), round(P2[0], 3), round(P2[1], 3)) == (0.866, 0.5, -0.707, 0.707)
    s = Svg(600, 320, 'The unit circle definition. Turn from (1, 0) through θ and read off the point: cos θ is its x and '
                      'sin θ its y. At 30° the point is (0.866, 0.5), the same as the right-triangle ratios with '
                      'hypotenuse 1. At 135° there is no right triangle, but the point (−0.707, 0.707) still gives '
                      'cos 135° = −0.707 and sin 135° = 0.707')
    f = Frame(s, 220, 170, 120)
    f.seg((-1.25, 0), (1.25, 0), GREY, 1.5)
    f.seg((0, -1.25), (0, 1.25), GREY, 1.5)
    f.circ(O, 1, INK, 2)
    f.poly([O, (P1[0], 0), P1], BLUE, 0.15)
    f.seg(O, P2, ORANGE, 2.5)
    f.seg(P2, (P2[0], 0), ORANGE, 1.5, '4 3')
    f.wedge(O, 0, 30, 30, BLUE, '30°', 44, 11)
    f.wedge(O, 0, 135, 16, ORANGE)
    f.label((P2[0] / 2, 0.42), '135°', 18, 4, 11, ORANGE)
    f.dot(P1, BLUE, 5)
    f.dot(P2, ORANGE, 5)
    f.label(P1, '(0.866, 0.5)', 8, -8, 12, BLUE, 'start')
    f.label(P2, '(−0.707, 0.707)', -8, -8, 12, ORANGE, 'end')
    f.label((P1[0] / 2, 0), 'cos 30°', 0, 16, 11, BLUE)
    f.label((P1[0], P1[1] / 2), 'sin 30°', 6, 4, 11, BLUE, 'start')
    lines_text(s, 400, 120, [('cos θ = x', INK), ('sin θ = y', INK), ('radius 1 = hypotenuse', GREY),
                             ('works past 90° too', ORANGE)], 14, 30)
    s.save('sweep-trig-unit-circle.svg', OUT)

    pts = {t: on_circle(t, 1) for t in (30, 150, 210, 330)}
    signs = {t: ('+' if p[0] > 0 else '−', '+' if p[1] > 0 else '−') for t, p in pts.items()}
    assert signs == {30: ('+', '+'), 150: ('−', '+'), 210: ('−', '−'), 330: ('+', '−')}
    s = Svg(560, 340, 'Signs by quadrant. The points at 30°, 150°, 210° and 330° on the unit circle. The sign of cos is '
                      'the sign of x and the sign of sin is the sign of y: quadrant I (+, +) all positive, II (−, +) '
                      'sine positive, III (−, −) tangent positive, IV (+, −) cosine positive. Read from IV round: CAST')
    f = Frame(s, 280, 170, 120)
    f.seg((-1.3, 0), (1.3, 0), GREY, 1.5)
    f.seg((0, -1.3), (0, 1.3), GREY, 1.5)
    f.circ((0, 0), 1, INK, 2)
    for (t, p), (letter, word, col) in zip(pts.items(), [('A', 'all', GREEN), ('S', 'sin', BLUE),
                                                          ('T', 'tan', ORANGE), ('C', 'cos', PURPLE)]):
        f.seg((0, 0), p, col, 2)
        f.dot(p, col, 5)
        cx, cy = signs[t]
        f.label(p, f'{t}°: (cos {cx}, sin {cy})', 10 if p[0] > 0 else -10, -8 if p[1] > 0 else 18, 12, col,
                'start' if p[0] > 0 else 'end')
        f.label((0.55 * (1 if p[0] > 0 else -1), 0.3 * (1 if p[1] > 0 else -1)), letter, 0, 8, 26, col)
        f.label((0.55 * (1 if p[0] > 0 else -1), 0.3 * (1 if p[1] > 0 else -1)), f'{word} +', 0, 26, 11, col)
    s.save('sweep-trig-quadrant-signs.svg', OUT)

    one = math.degrees(1)
    assert round(one, 4) == 57.2958
    s = Svg(560, 300, 'What one radian is. On a circle of radius r, mark off an arc as long as the radius. The angle at the '
                      'centre is 1 radian, about 57.30°. A full turn is an arc of 2πr, so 360° = 2π radians and 180° = π')
    f = Frame(s, 180, 160, 110)
    f.circ((0, 0), 1, GREY, 1.5)
    f.wedge((0, 0), 0, one, 110, BLUE)
    f.arc((0, 0), 1, 0, one, ORANGE, 5)
    f.seg((0, 0), (1, 0), INK, 2.5)
    f.label((0.5, 0), 'r', 0, 18, 15)
    f.label(on_circle(one / 2, 1), 'arc = r', 10, 0, 14, ORANGE, 'start')
    f.label((0, 0), '1 rad', 46, -16, 13, BLUE, 'start')
    lines_text(s, 360, 110, [('1 rad = 180°/π ≈ 57.30°', BLUE), ('full turn: arc 2πr', INK), ('360° = 2π rad', INK),
                             ('180° = π rad', INK)], 14, 32)
    s.save('sweep-trig-radian.svg', OUT)

    s = Svg(680, 300, 'The graphs. Left: sin θ (blue) and cos θ (orange) from 0° to 360°, both between −1 and 1 with '
                      'period 360°; cos is the sine curve shifted left by 90°. Right: tan θ has period 180° and shoots '
                      'off to infinity at 90° and 270°, where cos θ = 0')
    p = Plot(s, 50, 250, 340, 200, (0, 360), (-1.2, 1.2))
    p.axes(xt=(0, 90, 180, 270, 360), yt=(-1, 0, 1), xl='θ (degrees)')
    s.line(p.X(0), p.Y(0), p.X(360), p.Y(0), color=LIGHT)
    p.curve(lambda t: math.sin(math.radians(t)), BLUE, 0, 360)
    p.curve(lambda t: math.cos(math.radians(t)), ORANGE, 0, 360)
    s.text(p.X(90), p.Y(1) - 8, 'sin', 12, BLUE, 'middle', 'bold')
    s.text(p.X(0) + 18, p.Y(1) - 8, 'cos', 12, ORANGE, 'middle', 'bold')
    q = Plot(s, 450, 250, 200, 200, (0, 360), (-4, 4))
    q.axes(xt=(0, 90, 180, 270, 360), yt=(-4, 0, 4), xl='θ')
    for a, b in ((0, 84), (96, 264), (276, 360)):
        q.curve(lambda t: max(-4, min(4, math.tan(math.radians(t)))), GREEN, a, b)
    for x in (90, 270):
        s.line(q.X(x), q.Y(4), q.X(x), q.Y(-4), color=GREY, dash='4 3')
    assert abs(math.cos(math.radians(90))) < 1e-15 and abs(math.sin(math.radians(30)) - math.cos(math.radians(30 - 90))) < 1e-15
    s.text(q.X(180), 40, 'tan: period 180°', 12, GREEN, 'middle', 'bold')
    s.save('sweep-trig-graphs.svg', OUT)

    t = 40
    P, Pm, Ps = on_circle(t, 1), on_circle(-t, 1), on_circle(180 - t, 1)
    assert abs(Pm[1] + P[1]) < 1e-12 and abs(Pm[0] - P[0]) < 1e-12 and abs(Ps[1] - P[1]) < 1e-12 and abs(Ps[0] + P[0]) < 1e-12
    assert (round(P[0], 3), round(P[1], 3)) == (0.766, 0.643)
    s = Svg(680, 320, 'Symmetry of the unit circle with θ = 40°, P = (0.766, 0.643). Reflect in the x-axis to get −40°: '
                      'same x, y flipped, so cos(−θ) = cos θ and sin(−θ) = −sin θ. Reflect in the y-axis to get 140°: '
                      'same y, x flipped, so sin(180° − θ) = sin θ and cos(180° − θ) = −cos θ')
    f = Frame(s, 220, 165, 120)
    f.seg((-1.3, 0), (1.3, 0), GREY, 1.5)
    f.seg((0, -1.3), (0, 1.3), GREY, 1.5)
    f.circ((0, 0), 1, INK, 2)
    f.seg(P, Pm, ORANGE, 1.5, '4 3')
    f.seg(P, Ps, GREEN, 1.5, '4 3')
    for p, lab, col, dx, anc in ((P, '40°: (0.766, 0.643)', BLUE, 8, 'start'), (Pm, '−40°: (0.766, −0.643)', ORANGE, 8, 'start'),
                                 (Ps, '140°: (−0.766, 0.643)', GREEN, -8, 'end')):
        f.seg((0, 0), p, col, 2)
        f.dot(p, col, 5)
        f.label(p, lab, dx, -8 if p[1] > 0 else 18, 12, col, anc)
    lines_text(s, 480, 120, [('sin(−θ) = −sin θ', ORANGE), ('cos(−θ) = cos θ', ORANGE), ('sin(180° − θ) = sin θ', GREEN),
                             ('cos(180° − θ) = −cos θ', GREEN)], 12, 24)
    s.save('sweep-trig-symmetry.svg', OUT)

    A, B = 75, 30
    P, Q = on_circle(A, 1), on_circle(B, 1)
    pq2 = dist(P, Q) ** 2
    rhs = math.cos(math.radians(A)) * math.cos(math.radians(B)) + math.sin(math.radians(A)) * math.sin(math.radians(B))
    assert abs(pq2 - (2 - 2 * math.cos(math.radians(A - B)))) < 1e-12 and abs(rhs - math.cos(math.radians(45))) < 1e-12
    assert round(pq2, 4) == 0.5858 and round(rhs, 4) == 0.7071
    s = Svg(620, 320, 'The addition formula from one chord. P at A = 75° and Q at B = 30° on the unit circle. By '
                      'coordinates PQ² = 2 − 2(cos 75° cos 30° + sin 75° sin 30°); by the cosine rule with the 45° angle at '
                      'O, PQ² = 2 − 2 cos 45° = 0.5858. So cos 45° = cos 75° cos 30° + sin 75° sin 30° = 0.7071')
    f = Frame(s, 170, 170, 130)
    f.seg((-0.3, 0), (1.2, 0), GREY, 1.5)
    f.seg((0, -0.3), (0, 1.2), GREY, 1.5)
    f.arc((0, 0), 1, -10, 100, INK, 2)
    f.poly([(0, 0), P, Q], BLUE, 0.10)
    f.seg(P, Q, ORANGE, 3.5)
    f.wedge((0, 0), B, A, 50, PURPLE, 'A − B = 45°', 82, 11)
    f.dot(P, INK, 5)
    f.dot(Q, INK, 5)
    f.label(P, 'P (cos 75°, sin 75°)', 8, -6, 12, INK, 'start')
    f.label(Q, 'Q (cos 30°, sin 30°)', 8, 4, 12, INK, 'start')
    lines_text(s, 360, 190, [('PQ² = 2 − 2 cos 45° = 0.5858', ORANGE),
                             ('cos 75° cos 30° + sin 75° sin 30°', INK), ('= 0.2241 + 0.4830 = 0.7071 = cos 45°', GREEN)],
               12, 26)
    s.save('sweep-trig-addition.svg', OUT)


# ---------------- Trigonometry 3: sine and cosine rules ----------------

def trig_rules():
    A, B, C = (0, 0), (7, 0), (2, 5)
    a, b, c = dist(B, C), dist(A, C), dist(A, B)
    Aa, Ba, Ca = angle_at(A, B, C), angle_at(B, A, C), angle_at(C, A, B)
    assert (round(a, 4), round(b, 4), c, round(Aa, 2), round(Ba, 2), round(Ca, 2)) == (7.0711, 5.3852, 7, 68.2, 45.0, 66.8)
    h = 5
    assert abs(b * math.sin(math.radians(Aa)) - h) < 1e-9 and abs(a * math.sin(math.radians(Ba)) - h) < 1e-9
    ratio = a / math.sin(math.radians(Aa))
    assert round(ratio, 6) == 7.615773
    for side, ang_ in ((b, Ba), (c, Ca)):
        assert abs(side / math.sin(math.radians(ang_)) - ratio) < 1e-9

    def tri(f, col=BLUE):
        f.poly([A, B, C], col, 0.08)
        for p, t, dx, dy in [(A, 'A', -10, 16), (B, 'B', 10, 16), (C, 'C', 0, -10)]:
            f.dot(p)
            f.label(p, t, dx, dy, 14)
        f.label(((B[0] + C[0]) / 2, (B[1] + C[1]) / 2), 'a = 7.07', 10, -2, 12, INK, 'start')
        f.label(((A[0] + C[0]) / 2, (A[1] + C[1]) / 2), 'b = 5.39', -10, -2, 12, INK, 'end')

    s = Svg(620, 300, 'The sine rule on the lab\'s triangle A(0, 0), B(7, 0), C(2, 5): a = 7.07, b = 5.39, c = 7, A = 68.20°, '
                      'B = 45°. The height from C is h = 5. From the left triangle h = b sin A = 5.39 × sin 68.20° = 5; from '
                      'the right one h = a sin B = 7.07 × sin 45° = 5. Same h, so a / sin A = b / sin B = 7.616')
    f = Frame(s, 50, 250, 40)
    tri(f)
    f.seg(C, (2, 0), ORANGE, 2.5, '5 4')
    f.corner((2, 0), B, C, 9, ORANGE)
    f.label((2, 2.5), 'h = 5', 6, 0, 13, ORANGE, 'start')
    f.label((3.5, 0), 'c = 7', 0, 18, 12)
    f.wedge(A, 0, Aa, 26, GREEN, '68.20°', 48, 11)
    f.wedge(B, ang(B, C), 180, 26, PURPLE, '45°', 42, 11)
    lines_text(s, 380, 100, [('h = b sin A = 5.39 × 0.928 = 5', GREEN), ('h = a sin B = 7.07 × 0.707 = 5', PURPLE),
                             ('a / sin A = b / sin B', INK), ('= 7.616', INK)], 12, 28)
    s.save('sweep-trig-sine-rule.svg', OUT)

    O = (3.5, 1.5)
    R = dist(O, A)
    assert all(abs(dist(O, p) - R) < 1e-12 for p in (A, B, C)) and abs(2 * R - ratio) < 1e-9
    s = Svg(600, 330, 'What the sine rule\'s common value means. The circle through A, B and C has centre (3.5, 1.5) and '
                      'radius R = 3.808, so its diameter is 2R = 7.616: exactly a / sin A = b / sin B = c / sin C for this '
                      'triangle')
    f = Frame(s, 120, 250, 38)
    f.circ(O, R, GREY, 2, '6 4')
    tri(f)
    f.dot(O, ORANGE, 5)
    D1, D2 = (O[0] - R * 0.6, O[1] - R * 0.8), (O[0] + R * 0.6, O[1] + R * 0.8)
    f.seg(D1, D2, ORANGE, 2.5)
    f.label(D2, '2R = 7.616', 8, 0, 13, ORANGE, 'start')
    lines_text(s, 420, 120, [('R = 3.808', ORANGE), ('a / sin A = 7.616', INK), ('b / sin B = 7.616', INK),
                             ('c / sin C = 7.616', INK)], 13, 28)
    s.save('sweep-trig-circumcircle.svg', OUT)

    cases = []
    for Adeg in (60, 90, 120):
        a2 = 5 ** 2 + 6 ** 2 - 2 * 5 * 6 * math.cos(math.radians(Adeg))
        cases.append(round(a2, 9))
    assert cases == [31, 61, 91]
    s = Svg(720, 300, 'The cosine rule as Pythagoras plus a correction. Sides b = 5 and c = 6 meet at angle A. a² = 25 + '
                      '36 − 60 cos A. At A = 60° the correction takes 30 off: a² = 31, a = 5.57. At 90° it vanishes: '
                      'a² = 61, a = 7.81 (Pythagoras). At 120° it adds 30: a² = 91, a = 9.54')
    for k, (Adeg, a2, col) in enumerate(zip((60, 90, 120), cases, (BLUE, GREEN, ORANGE))):
        f = Frame(s, 70 + 230 * k, 230, 24)
        P = (6, 0)
        Q = on_circle(Adeg, 5)
        f.poly([(0, 0), P, Q], col, 0.10)
        f.seg(P, Q, col, 3.5)
        if Adeg == 90:
            f.corner((0, 0), P, Q, 9)
        else:
            f.wedge((0, 0), 0, Adeg, 20, INK, f'{Adeg}°', 34, 11)
        f.label((3, 0), 'c = 6', 0, 18, 11)
        f.label((Q[0] / 2, Q[1] / 2), 'b = 5', -8, 0, 11, INK, 'end')
        corr = -60 * math.cos(math.radians(Adeg))
        s.text(f.P((3, 0))[0], 40, f'A = {Adeg}°', 14, col, 'middle', 'bold')
        s.text(f.P((3, 0))[0], 270, f'a² = 61 {"−" if corr < -1e-9 else "+"} {abs(corr):.0f} = {a2:.0f}', 13, INK)
        s.text(f.P((3, 0))[0], 290, f'a = {math.sqrt(a2):.2f}', 13, col, 'middle', 'bold')
    s.save('sweep-trig-cosine-rule.svg', OUT)

    sp = (a + b + c) / 2
    heron = math.sqrt(sp * (sp - a) * (sp - b) * (sp - c))
    half = 0.5 * b * c * math.sin(math.radians(Aa))
    assert abs(heron - 17.5) < 1e-9 and abs(half - 17.5) < 1e-9 and round(sp, 3) == 9.728
    s = Svg(600, 300, 'Area of the same triangle three ways. Base 7, height 5: ½ × 7 × 5 = 17.5. Two sides and the angle '
                      'between them: ½ × 5.39 × 7 × sin 68.20° = 17.5. Three sides with Heron: s = 9.728 and '
                      '√(s(s − a)(s − b)(s − c)) = 17.5')
    f = Frame(s, 50, 250, 40)
    tri(f, GREEN)
    f.seg(C, (2, 0), GREY, 1.5, '5 4')
    f.label((2, 2.5), 'h = 5', 6, 0, 12, GREY, 'start')
    f.label((3.5, 0), 'c = 7', 0, 18, 12)
    f.wedge(A, 0, Aa, 26, GREEN, '68.20°', 48, 11)
    lines_text(s, 380, 100, [('½ × 7 × 5 = 17.5', INK), ('½ bc sin A = 17.5', GREEN), ('Heron, s = 9.728:', INK),
                             ('√(s(s−a)(s−b)(s−c)) = 17.5', INK)], 12, 28)
    s.save('sweep-trig-area.svg', OUT)

    def ssa(Adeg, a_, b_):
        sB = b_ * math.sin(math.radians(Adeg)) / a_
        if sB > 1 + 1e-12:
            return []
        Bd = math.degrees(math.asin(min(1, sB)))
        out = []
        for Bx in ([Bd] if abs(sB - 1) < 1e-12 else [Bd, 180 - Bd]):
            Cx = 180 - Adeg - Bx
            if Cx > 1e-9:
                out.append(a_ * math.sin(math.radians(Cx)) / math.sin(math.radians(Adeg)))
        return out
    res = {a_: ssa(30, a_, 8) for a_ in (5, 4, 3, 10)}
    assert {k: [round(x, 4) for x in v] for k, v in res.items()} == {5: [9.9282, 3.9282], 4: [6.9282], 3: [], 10: [16.0934]}
    s = Svg(800, 260, 'The ambiguous case, all four outcomes, with A = 30° and b = 8 fixed and side a swung from C. a = 5: '
                      'the arc crosses the base twice, two triangles (c = 9.93 or 3.93). a = 4: it just touches, one right-'
                      'angled triangle (c = 6.93). a = 3: too short, no triangle. a = 10 (a ≥ b): one triangle (c = 16.09)')
    Cp = on_circle(30, 8)
    for k, (a_, title, col) in enumerate([(5, 'a = 5: two', BLUE), (4, 'a = 4: one (right angle)', GREEN),
                                          (3, 'a = 3: none', RED), (10, 'a = 10: one', ORANGE)]):
        f = Frame(s, 20 + 195 * k, 190, 10)
        f.seg((0, 0), (17, 0), INK, 1.5)
        f.seg((0, 0), Cp, INK, 2)
        f.arc(Cp, a_, 200, 340, GREY, 1.2, '4 3')
        for cc in res[a_]:
            f.seg(Cp, (cc, 0), col, 2.5)
            f.dot((cc, 0), col, 4)
            f.label((cc, 0), f'{cc:.2f}', 0, 16, 10, col)
        f.dot(Cp)
        s.text(f.P((8.5, 0))[0], 40, title, 13, col, 'middle', 'bold')
    s.save('sweep-trig-ambiguous-four.svg', OUT)


# ---------------- Trigonometry 4: bearings ----------------

def compass(f, c, size=1.0, col=GREY):
    f.seg(c, (c[0], c[1] + size), col, 1.5)
    f.label((c[0], c[1] + size), 'N', 0, -6, 12, col)


def bearing_vec(beta, d):
    return (d * math.sin(math.radians(beta)), d * math.cos(math.radians(beta)))   # (east, north)


def bearings():
    beta, d = 60, 10
    E, N = bearing_vec(beta, d)
    theta = (90 - beta) % 360
    assert theta == 30 and (round(N, 3), round(E, 3)) == (5, 8.66)
    assert all((90 - ((90 - b) % 360)) % 360 == b for b in (0, 45, 90, 137, 180, 250, 315, 359))
    s = Svg(600, 320, 'A bearing against a maths angle. Bearing 060° is measured clockwise from north; the same direction '
                      'is 30° measured anticlockwise from east (θ = 90° − β). Going 10 km on 060°: northing = 10 cos 60° '
                      '= 5 km, easting = 10 sin 60° = 8.66 km')
    f = Frame(s, 120, 260, 22)
    f.seg((0, 0), (0, 10.5), GREY, 1.5)
    f.label((0, 10.5), 'N', 0, -6, 13, GREY)
    f.seg((0, 0), (11, 0), GREY, 1.5)
    f.label((11, 0), 'E', 10, 5, 13, GREY)
    f.seg((0, 0), (E, N), BLUE, 3.5)
    f.dot((E, N), BLUE, 5)
    f.seg((E, N), (E, 0), ORANGE, 1.5, '4 3')
    f.seg((E, N), (0, N), GREEN, 1.5, '4 3')
    f.wedge((0, 0), 30, 90, 60, PURPLE, 'β = 060°', 86, 12)
    f.wedge((0, 0), 0, 30, 36, ORANGE, 'θ = 30°', 56, 11)
    f.label((E / 2, 0), 'easting 8.66', 0, 18, 12, ORANGE)
    f.label((0, N / 2), 'northing 5', -6, 4, 12, GREEN, 'end')
    f.label((E / 2, N / 2), '10 km', 10, -4, 13, BLUE, 'start')
    lines_text(s, 400, 100, [('θ = 90° − β = 30°', PURPLE), ('northing = 10 cos 60° = 5', GREEN),
                             ('easting = 10 sin 60° = 8.66', ORANGE)], 13, 30)
    s.save('sweep-bearings-convert.svg', OUT)

    b1 = 70
    back = (b1 + 180) % 360
    assert back == 250 and (250 + 180) % 360 == 70
    s = Svg(560, 280, 'Back bearings. From A, B is on bearing 070°. At B, draw a new north line, parallel to A\'s. The way '
                      'back to A points the opposite way: 070° + 180° = 250°. The two north lines are parallel, so the '
                      'angles are co-interior')
    f = Frame(s, 90, 200, 30)
    A_, B_ = (0, 0), bearing_vec(70, 9)
    for p in (A_, B_):
        f.seg(p, (p[0], p[1] + 3.5), GREY, 1.5)
        f.label((p[0], p[1] + 3.5), 'N', 0, -6, 12, GREY)
    f.seg(A_, B_, INK, 2.5)
    f.wedge(A_, 20, 90, 34, BLUE, '070°', 54, 12)
    f.wedge(B_, 200, 90, 30, ORANGE)
    f.label(B_, '250° (clockwise from N)', 24, 44, 12, ORANGE, 'start')
    for p, t in ((A_, 'A'), (B_, 'B')):
        f.dot(p)
        f.label(p, t, 0, 18, 14)
    lines_text(s, 400, 200, [('back = 070° + 180°', INK), ('= 250°', ORANGE)], 14, 26)
    s.save('sweep-bearings-back.svg', OUT)

    l1, l2 = bearing_vec(40, 6), bearing_vec(160, 8)
    end = (l1[0] + l2[0], l1[1] + l2[1])
    dist_ = math.hypot(*end)
    brg = math.degrees(math.atan2(end[0], end[1])) % 360
    inside = 180 - abs(160 - 40)
    cosrule = math.sqrt(36 + 64 - 2 * 6 * 8 * math.cos(math.radians(inside)))
    assert inside == 60 and abs(dist_ - cosrule) < 1e-9 and round(dist_, 3) == 7.211 and round(brg, 1) == 113.9
    assert (round(end[1], 3), round(end[0], 3)) == (-2.921, 6.593)
    s = Svg(620, 330, 'A two-leg journey: 6 km on bearing 040°, then 8 km on bearing 160°. The north lines at the start and '
                      'at the turn are parallel, so the angle inside the triangle at the turn is 180° − (160° − 40°) = 60°. '
                      'Components: northing 4.596 − 7.518 = −2.921, easting 3.857 + 2.736 = 6.593, so the finish is '
                      '√52 = 7.211 km away on bearing 113.9°; the cosine rule with 60° gives the same 7.211')
    f = Frame(s, 110, 190, 26)
    S, T = (0, 0), l1
    for p in (S, T):
        f.seg(p, (p[0], p[1] + 3), GREY, 1.5)
        f.label((p[0], p[1] + 3), 'N', 0, -6, 12, GREY)
    f.seg(S, T, BLUE, 3)
    f.seg(T, end, ORANGE, 3)
    f.seg(S, end, GREEN, 2.5, '6 4')
    f.wedge(S, 50, 90, 30, BLUE, '040°', 48, 11)
    f.wedge(T, *interior(T, S, end), 26, PURPLE, '60°', 42, 12)
    f.label((l1[0] / 2, l1[1] / 2), '6 km', -8, -4, 12, BLUE, 'end')
    f.label(((T[0] + end[0]) / 2, (T[1] + end[1]) / 2), '8 km on 160°', 10, 0, 12, ORANGE, 'start')
    f.label((end[0] / 2, end[1] / 2), '7.211 km on 113.9°', -10, 26, 12, GREEN)
    for p, t in ((S, 'start'), (T, 'turn'), (end, 'finish')):
        f.dot(p)
    lines_text(s, 400, 90, [('inside angle = 180° − 120° = 60°', PURPLE), ('N: 4.596 − 7.518 = −2.921', INK),
                            ('E: 3.857 + 2.736 = 6.593', INK), ('distance √52 = 7.211 km', GREEN),
                            ('bearing 113.9°', GREEN)], 12, 26)
    s.save('sweep-bearings-two-legs.svg', OUT)


# ---------------- Trigonometry 5: hyperbolic functions ----------------

def hyperbolic():
    a = 1
    sag = math.cosh(2) - 1
    assert round(sag, 6) == 2.762196
    s = Svg(560, 300, 'A hanging chain. With a = 1 and posts at x = −2 and x = 2, the chain takes the shape y = cosh x: '
                      'lowest point 1 at the middle, 3.762 at the posts, a sag of 2.762')
    f = Frame(s, 280, 260, 55)
    for x in (-2, 2):
        f.seg((x, 0), (x, math.cosh(2) + 0.2), INK, 4)
    s.path(curve_pts(f, lambda t: t, math.cosh, -2, 2), BLUE, 3)
    f.dot((0, 1), BLUE, 5)
    f.label((0, 1), 'y = 1', 0, 20, 12, BLUE)
    f.label((2, math.cosh(2)), '3.762', 10, 4, 12, INK, 'start')
    f.seg((-1.2, 1), (-1.2, math.cosh(2)), ORANGE, 1.5, '4 3')
    f.label((-1.2, 2.4), 'sag 2.762', 6, 0, 12, ORANGE, 'start')
    s.text(280, 30, 'y = cosh x', 15, BLUE, 'middle', 'bold')
    s.save('sweep-hyp-chain.svg', OUT)

    for x in (-2, -0.5, 0, 1.3):
        assert abs(math.cosh(x) - (math.exp(x) + math.exp(-x)) / 2) < 1e-12 and abs(math.cosh(x) + math.sinh(x) - math.exp(x)) < 1e-12
    s = Svg(720, 300, 'cosh and sinh are the two halves of eˣ. Left: eˣ/2 (grey, rising) and e⁻ˣ/2 (grey, falling) add to '
                      'cosh x (blue, symmetric, never below 1) and subtract to sinh x (orange, odd, through 0). Right: tanh '
                      'x = sinh x / cosh x, an S-shape trapped between −1 and 1')
    p = Plot(s, 50, 260, 340, 220, (-2.5, 2.5), (-4, 4))
    p.axes(xt=(-2, -1, 0, 1, 2), yt=(-4, -2, 0, 2, 4), xl='x')
    s.line(p.X(-2.5), p.Y(0), p.X(2.5), p.Y(0), color=LIGHT)
    p.curve(lambda x: min(4.2, math.exp(x) / 2), GREY, -2.5, 2.08)
    p.curve(lambda x: min(4.2, math.exp(-x) / 2), GREY, -2.08, 2.5)
    p.curve(math.cosh, BLUE, -2.06, 2.06, w=3)
    p.curve(math.sinh, ORANGE, -2.09, 2.09, w=3)
    s.text(p.X(1.6), p.Y(3.5), 'cosh', 12, BLUE, 'end', 'bold')
    s.text(p.X(2.2), p.Y(2.2), 'sinh', 12, ORANGE, 'start', 'bold')
    s.text(p.X(-2.2), p.Y(3.2), 'e⁻ˣ/2', 11, GREY, 'start')
    q = Plot(s, 460, 260, 220, 220, (-3, 3), (-1.3, 1.3))
    q.axes(xt=(-3, 0, 3), yt=(-1, 0, 1), xl='x')
    for y in (-1, 1):
        s.line(q.X(-3), q.Y(y), q.X(3), q.Y(y), color=GREY, dash='4 3')
    q.curve(math.tanh, GREEN, -3, 3, w=3)
    s.text(q.X(0), 30, 'tanh x', 13, GREEN, 'middle', 'bold')
    s.save('sweep-hyp-graphs.svg', OUT)

    t = 1.0
    P = (math.cosh(t), math.sinh(t))
    assert abs(P[0] ** 2 - P[1] ** 2 - 1) < 1e-12 and (round(P[0], 3), round(P[1], 3)) == (1.543, 1.175)
    pts = [(0, 0)] + [(math.cosh(u * t / 200), math.sinh(u * t / 200)) for u in range(201)]
    area = 0.5 * abs(sum(pts[i][0] * pts[(i + 1) % len(pts)][1] - pts[(i + 1) % len(pts)][0] * pts[i][1]
                         for i in range(len(pts))))
    assert abs(area - t / 2) < 1e-4
    s = Svg(600, 320, 'Circle against hyperbola. The point (cos t, sin t) runs round the unit circle x² + y² = 1; the point '
                      '(cosh t, sinh t) runs along the hyperbola x² − y² = 1. At t = 1 the hyperbola point is (1.543, '
                      '1.175). In both pictures the shaded sector has area t/2 = 0.5')
    f = Frame(s, 160, 170, 90)
    f.seg((-1.3, 0), (3.2, 0), GREY, 1.5)
    f.seg((0, -1.6), (0, 1.6), GREY, 1.5)
    f.circ((0, 0), 1, BLUE, 2)
    f.wedge((0, 0), 0, math.degrees(1), 90, BLUE)
    s.path(curve_pts(f, math.cosh, math.sinh, -1.25, 1.25), ORANGE, 3)
    d = 'M ' + ' L '.join(f'{f.P(p)[0]:.1f} {f.P(p)[1]:.1f}' for p in pts) + ' Z'
    s.add(f'<path d="{d}" fill="{ORANGE}" fill-opacity="0.25" stroke="none"/>')
    f.dot(P, ORANGE, 5)
    f.label(P, '(cosh 1, sinh 1) = (1.543, 1.175)', 8, -6, 12, ORANGE, 'start')
    f.dot(on_circle(math.degrees(1), 1), BLUE, 5)
    f.label(on_circle(math.degrees(1), 1), '(cos 1, sin 1)', -8, -8, 12, BLUE, 'end')
    lines_text(s, 400, 220, [('x² + y² = 1: circle', BLUE), ('x² − y² = 1: hyperbola', ORANGE),
                             ('both sectors: area t/2 = 0.5', INK)], 12, 24)
    s.save('sweep-hyp-hyperbola.svg', OUT)

    y = 1.0
    x = math.log(y + math.sqrt(y * y + 1))
    assert round(x, 6) == 0.881374 and abs(math.sinh(x) - y) < 1e-12
    s = Svg(560, 320, 'The inverse of sinh is a logarithm. sinh x (orange) reflected in the line y = x gives arsinh y = '
                      'ln(y + √(y² + 1)) (blue). sinh 0.881 = 1, so arsinh 1 = ln(1 + √2) = 0.881: the point (0.881, 1) '
                      'on one curve is (1, 0.881) on the other')
    p = Plot(s, 60, 290, 260, 260, (-2.5, 2.5), (-2.5, 2.5))
    p.axes(xt=(-2, -1, 0, 1, 2), yt=(-2, -1, 0, 1, 2))
    s.line(p.X(-2.5), p.Y(0), p.X(2.5), p.Y(0), color=LIGHT)
    s.line(p.X(0), p.Y(-2.5), p.X(0), p.Y(2.5), color=LIGHT)
    s.line(p.X(-2.5), p.Y(-2.5), p.X(2.5), p.Y(2.5), color=GREY, dash='4 3')
    p.curve(math.sinh, ORANGE, -1.64, 1.64, w=3)
    p.curve(math.asinh, BLUE, -2.5, 2.5, w=3)
    p.dot(x, y, ORANGE)
    p.dot(y, x, BLUE)
    s.text(p.X(x) - 8, p.Y(y) - 6, '(0.881, 1)', 12, ORANGE, 'end', 'bold')
    s.text(p.X(y) + 8, p.Y(x) + 16, '(1, 0.881)', 12, BLUE, 'start', 'bold')
    lines_text(s, 360, 110, [('sinh', ORANGE), ('arsinh y = ln(y + √(y² + 1))', BLUE), ('arsinh 1 = ln(1 + √2)', INK),
                             ('= 0.881', INK)], 12, 26)
    s.save('sweep-hyp-arsinh.svg', OUT)

    par = lambda x: sag * x * x / 4
    cat = lambda x: math.cosh(x) - 1
    assert (round(cat(0.5), 6), round(par(0.5), 6), round(cat(1), 6), round(par(1), 6)) == (0.127626, 0.172637, 0.543081, 0.690549)
    xs = [i / 1000 for i in range(2001)]
    worst = max(xs, key=lambda x: par(x) - cat(x))
    assert 1.4 <= worst < 1.45   # the lab, on a 0.05 grid, reports x = 1.40
    s = Svg(640, 320, 'Chain against parabola, both hung from posts at x = ±2 and sagging 2.762. They agree at the bottom '
                      'and at the posts. In between the parabola (orange) hangs higher: 0.173 against the chain\'s 0.128 at '
                      'x = 0.5, and 0.691 against 0.543 at x = 1; the gap is largest near x = 1.4')
    p = Plot(s, 60, 270, 360, 220, (-2.2, 2.2), (0, 3))
    p.axes(xt=(-2, -1, 0, 1, 2), yt=(0, 1, 2, 3), xl='x')
    p.curve(cat, BLUE, -2, 2, w=3)
    p.curve(par, ORANGE, -2, 2, w=2.5)
    for xx in (0.5, 1):
        s.line(p.X(xx), p.Y(cat(xx)), p.X(xx), p.Y(par(xx)), color=RED, width=2)
    lines_text(s, 450, 100, [('chain: cosh x − 1', BLUE), ('parabola: 2.762 x² / 4', ORANGE),
                             ('x = 0.5: 0.128 vs 0.173', INK), ('x = 1:   0.543 vs 0.691', INK),
                             ('gap biggest near x ≈ 1.4', RED)], 12, 26)
    s.save('sweep-hyp-catenary-parabola.svg', OUT)


# ---------------- Mensuration: plane shapes ----------------

def plane_shapes():
    b, h, sl = 6, 3, 1.5
    assert b * h == 18 and b * h / 2 == 9 and (3 + 5) * 4 / 2 == 16
    s = Svg(780, 280, 'Areas by rearranging. Left: a parallelogram with base 6 and height 3; cut the end triangle off and '
                      'slide it across to get a 6 by 3 rectangle, area 18. Middle: two copies of a triangle with base 6 '
                      'and height 3 make that parallelogram, so the triangle is 9. Right: two copies of a trapezium with '
                      'parallel sides 3 and 5 and height 4 make a parallelogram with base 8, so the trapezium is ½ × 8 × 4 = 16')
    f = Frame(s, 30, 200, 26)
    f.poly([(0, 0), (b, 0), (b + sl, h), (sl, h)], BLUE, 0.10)
    f.poly([(0, 0), (sl, 0), (sl, h)], ORANGE, 0.35, 1.5)
    f.poly([(b, 0), (b + sl, 0), (b + sl, h)], ORANGE, 0.12, 1.5)
    f.seg((b, 0), (b + sl, 0), ORANGE, 1.5, '4 3')
    arrow(s, *f.P((0.6, 1.3)), *f.P((b + 0.5, 1.3)), ORANGE, 1.5)
    f.label((b / 2, 0), 'b = 6', 0, 18, 12)
    f.label((sl, h / 2), 'h = 3', 4, 4, 11, INK, 'start')
    s.text(f.P((3.7, 0))[0], 40, 'parallelogram = 6 × 3 = 18', 13, BLUE, 'middle', 'bold')
    g = Frame(s, 290, 200, 26)
    g.poly([(0, 0), (b, 0), (sl, h)], GREEN, 0.25)
    g.poly([(b, 0), (b + sl, h), (sl, h)], GREEN, 0.06, 1.5)
    g.label((b / 2, 0), 'b = 6', 0, 18, 12)
    s.text(g.P((3.7, 0))[0], 40, 'triangle = ½ × 18 = 9', 13, GREEN, 'middle', 'bold')
    t = Frame(s, 540, 220, 24)
    tr = [(0, 0), (5, 0), (4, 4), (1, 4)]
    t.poly(tr, PURPLE, 0.25)
    t.poly([(5, 0), (8, 0), (9, 4), (4, 4)], PURPLE, 0.06, 1.5)
    t.label((2.5, 0), '5', 0, 18, 12)
    t.label((6.5, 0), '3', 0, 18, 12, GREY)
    t.label((2.5, 4), '3', 0, -6, 12)
    t.label((6.5, 4), '5', 0, -6, 12, GREY)
    t.label((0.5, 2), 'h = 4', -6, 0, 11, INK, 'end')
    s.text(t.P((4.5, 0))[0], 40, 'trapezium = ½ × 8 × 4 = 16', 13, PURPLE, 'middle', 'bold')
    s.save('sweep-mens-rearrange.svg', OUT)

    ins = lambda n: n * 0.5 * math.sin(2 * math.pi / n)
    circ = lambda n: n * math.tan(math.pi / n)
    assert (round(ins(6), 3), round(ins(12), 3), round(circ(6), 3), round(ins(96), 4)) == (2.598, 3.0, 3.464, 3.1394)
    s = Svg(720, 300, 'The circle by exhaustion, radius 1. An inscribed hexagon is 6 triangles with area 2.598. A '
                      'circumscribed hexagon has area 3.464. π = 3.1416 sits between. With 12 sides the inscribed area is '
                      '3.000, and the gap keeps closing as n grows')
    for k, (n, label, col, outer) in enumerate([(6, 'inscribed 6-gon: 2.598', BLUE, False),
                                                (12, 'inscribed 12-gon: 3.000', GREEN, False),
                                                (6, 'circumscribed 6-gon: 3.464', ORANGE, True)]):
        f = Frame(s, 120 + 240 * k, 160, 85)
        R = 1 / math.cos(math.pi / n) if outer else 1
        pts = [on_circle(90 + 360 * i / n, R) for i in range(n)]
        for i in range(n):
            f.poly([(0, 0), pts[i], pts[(i + 1) % n]], col, 0.12 if i % 2 else 0.22, 1.2)
        f.circ((0, 0), 1, RED, 2)
        s.text(120 + 240 * k, 280, label, 13, col, 'middle', 'bold')
    s.text(360, 30, 'π = 3.1416 (the red circle) is squeezed between', 13, RED, 'middle', 'bold')
    s.save('sweep-mens-exhaustion.svg', OUT)

    r, th = 6, math.pi / 3
    arc_, sec, tri, seg = r * th, 0.5 * r * r * th, 0.5 * r * r * math.sin(th), 0.5 * r * r * (th - math.sin(th))
    assert (round(arc_, 3), round(sec, 3), round(tri, 3), round(seg, 3)) == (6.283, 18.85, 15.588, 3.261)
    s = Svg(600, 300, 'Arc, sector and segment with r = 6 and θ = 60° = π/3. Arc = rθ = 6.283. Sector = ½r²θ = 18.850. '
                      'The triangle inside is ½r² sin θ = 15.588, so the segment between the chord and the arc is '
                      '18.850 − 15.588 = 3.261')
    f = Frame(s, 110, 250, 33)
    f.wedge((0, 0), 30, 90, 6 * 33, BLUE)
    A_, B_ = on_circle(30, r), on_circle(90, r)
    f.poly([(0, 0), A_, B_], BLUE, 0.25)
    f.arc((0, 0), r, 30, 90, ORANGE, 4)
    f.wedge((0, 0), 30, 90, 30, INK, '60°', 46, 12)
    f.label(on_circle(60, r), 'arc 6.283', 12, -6, 12, ORANGE, 'start')
    f.label(on_circle(60, 5.55), 'segment', 0, 4, 10, BLUE)
    f.label(on_circle(60, 3), 'triangle', 0, 4, 11, INK)
    f.label(on_circle(30, 3), 'r = 6', 6, 14, 12, INK, 'start')
    lines_text(s, 360, 100, [('sector = ½ × 36 × π/3 = 18.850', BLUE), ('triangle = ½ × 36 × sin 60° = 15.588', INK),
                             ('segment = 3.261', BLUE), ('arc = 6 × π/3 = 6.283', ORANGE)], 12, 28)
    s.save('sweep-mens-sector-segment.svg', OUT)

    V = [(0, 0), (5, 0), (4, 4), (1, 4)]
    terms = [V[i][0] * V[(i + 1) % 4][1] - V[(i + 1) % 4][0] * V[i][1] for i in range(4)]
    assert terms == [0, 20, 12, 0] and sum(terms) / 2 == 16
    s = Svg(620, 280, 'The shoelace formula on the trapezium (0, 0), (5, 0), (4, 4), (1, 4), listed anticlockwise. The '
                      'cross terms xᵢyᵢ₊₁ − xᵢ₊₁yᵢ are 0, 20, 12 and 0; half their sum is 16, the same as ½(3 + 5) × 4')
    f = Frame(s, 60, 230, 38)
    grid(f, (0, 6), (0, 5))
    f.poly(V, PURPLE, 0.18)
    for i, p in enumerate(V):
        f.dot(p, PURPLE, 5)
        f.label(p, f'{i}: {p}', 6 if p[0] > 2 else -6, -8 if p[1] else 30, 12, PURPLE, 'start' if p[0] > 2 else 'end')
    rows = [(f'{V[i][0]}·{V[(i + 1) % 4][1]} − {V[(i + 1) % 4][0]}·{V[i][1]} = {terms[i]}', INK) for i in range(4)]
    lines_text(s, 360, 80, rows + [('sum 32, area = 32 / 2 = 16', GREEN)], 13, 28)
    s.save('sweep-mens-shoelace.svg', OUT)


# ---------------- Mensuration: solids ----------------

def ellipse(s, cx, cy, rx, ry, col, w=2, dash=None, fill='none', op=0):
    d = f' stroke-dasharray="{dash}"' if dash else ''
    s.add(f'<ellipse cx="{cx:.1f}" cy="{cy:.1f}" rx="{rx:.1f}" ry="{ry:.1f}" fill="{fill}" fill-opacity="{op}" '
          f'stroke="{col}" stroke-width="{w}"{d}/>')


def solids():
    r, h = 3, 5
    curved, vol = 2 * math.pi * r * h, math.pi * r * r * h
    assert (round(2 * math.pi * r, 3), round(curved, 2), round(vol, 2)) == (18.85, 94.25, 141.37)
    s = Svg(640, 300, 'Unrolling a cylinder of radius 3 and height 5. Cut down the side and flatten it: the curved surface '
                      'becomes a rectangle 2π × 3 = 18.85 wide and 5 high, area 94.25. Volume is base × height = π × 3² × 5 '
                      '= 141.37')
    k = 22
    cx, top, bot = 100, 60, 60 + h * k
    ellipse(s, cx, top, r * k, 18, BLUE)
    ellipse(s, cx, bot, r * k, 18, BLUE, 2, '5 4')
    s.line(cx - r * k, top, cx - r * k, bot, color=BLUE, width=2)
    s.line(cx + r * k, top, cx + r * k, bot, color=BLUE, width=2)
    s.line(cx, top, cx + r * k, top, color=INK, width=1.5)
    s.text(cx + r * k / 2, top - 6, 'r = 3', 12, INK)
    s.text(cx + r * k + 8, (top + bot) / 2, 'h = 5', 12, INK, 'start')
    arrow(s, 200, 170, 240, 170, GREY, 2)
    W = 2 * math.pi * r * 18
    s.rect(260, top, W, h * k, BLUE, BLUE, 2, 0.15)
    s.text(260 + W / 2, top + h * k + 22, 'width = 2πr = 18.85', 13, BLUE, 'middle', 'bold')
    s.text(260 + W + 6, (top + bot) / 2, '5', 12, INK, 'start')
    s.text(260 + W / 2, (top + bot) / 2 + 5, '18.85 × 5 = 94.25', 14, INK, 'middle', 'bold')
    s.text(320, 270, 'volume = π × 3² × 5 = 141.37', 13, GREEN, 'middle', 'bold')
    s.save('sweep-mens-cylinder-unroll.svg', OUT)

    r, h = 3, 4
    l = math.hypot(r, h)
    ang_ = 360 * r / l
    assert l == 5 and ang_ == 216 and round(math.pi * r * l, 2) == 47.12 and round(math.pi * r * r * h / 3, 2) == 37.7
    s = Svg(640, 320, 'Unrolling a cone with base radius 3 and height 4, so slant height √(3² + 4²) = 5. Cut along a slant '
                      'line and flatten: a sector of radius 5 whose arc is the base circumference 6π, which is 216° of the '
                      'circle. Its area is ½ × 6π × 5 = 15π = 47.12 = πrl. Volume ⅓π × 3² × 4 = 37.70')
    f = Frame(s, 140, 250, 40)
    f.poly([(-r, 0), (r, 0), (0, h)], ORANGE, 0.10)
    ellipse(s, *f.P((0, 0)), r * 40, 16, ORANGE)
    f.seg((0, 0), (0, h), GREY, 1.5, '4 3')
    f.label((0, h / 2), 'h = 4', 6, 0, 12, INK, 'start')
    f.label((r / 2, 0), 'r = 3', 0, 30, 12)
    f.label((-r / 2, h / 2), 'l = 5', -8, 0, 12, ORANGE, 'end')
    arrow(s, 260, 170, 300, 170, GREY, 2)
    g = Frame(s, 450, 160, 26)
    g.wedge((0, 0), 90 - 108, 90 + 108, 5 * 26, ORANGE)
    g.label((0, 0), '216°', 0, 24, 13, INK)
    g.label(on_circle(-18, 5), 'arc = 6π', 10, 10, 12, ORANGE, 'start')
    g.label(on_circle(198, 2.5), 'l = 5', 0, -6, 12, INK)
    s.text(450, 305, 'area = ½ × 6π × 5 = 15π = 47.12', 13, ORANGE, 'middle', 'bold')
    s.save('sweep-mens-cone-unroll.svg', OUT)

    R, y = 5, 3
    hemi = math.pi * (R * R - y * y)
    ring = math.pi * R * R - math.pi * y * y
    assert abs(hemi - ring) < 1e-12 and round(hemi / math.pi) == 16 and math.sqrt(R * R - y * y) == 4
    s = Svg(720, 330, 'Archimedes\' slice, radius 5, cut at height 3. Left: in the hemisphere the slice is a disc of radius '
                      '√(25 − 9) = 4, area 16π. Right: a cylinder (radius 5, height 5) with a cone taken out; at height 3 '
                      'the cone is 3 wide, so the slice is a ring of area 25π − 9π = 16π. Equal at every height, so equal '
                      'volumes: ⅔πr³')
    f = Frame(s, 150, 230, 26)
    s.path(curve_pts(f, lambda t: R * math.cos(t), lambda t: R * math.sin(t), 0, math.pi), BLUE, 2.5)
    f.seg((-R, 0), (R, 0), BLUE, 2.5)
    f.seg((-4, y), (4, y), RED, 4)
    f.seg((0, 0), (4, y), GREY, 1.5)
    f.label((2, 1.5), '5', 6, 10, 11, GREY)
    f.label((2, y), '4', 0, -8, 12, RED)
    f.label((-6.2, y), 'y = 3', 0, 4, 12, RED, 'end')
    s.text(150, 290, 'disc: π × 4² = 16π', 13, RED, 'middle', 'bold')
    g = Frame(s, 460, 230, 26)
    g.poly([(-R, 0), (R, 0), (R, R), (-R, R)], ORANGE, 0.10)
    g.poly([(0, 0), (R, R), (-R, R)], GREY, 0.25, 1.5)
    g.seg((-R, y), (-y, y), RED, 4)
    g.seg((y, y), (R, y), RED, 4)
    g.seg((-y, y), (y, y), GREY, 2, '3 3')
    g.label((0, y), 'cone: 3', 0, -8, 11, INK)
    g.label((4, y), '5', 0, -8, 11, RED)
    s.text(460, 290, 'ring: 25π − 9π = 16π', 13, RED, 'middle', 'bold')
    s.text(360, 320, 'same slice area at every height → same volume', 12, GREEN, 'middle', 'bold')
    s.save('sweep-mens-archimedes.svg', OUT)


# ---------------- Latitude and longitude ----------------

EARTH = 6371.009


def gc_angle(p1, l1, p2, l2):
    p1, l1, p2, l2 = map(math.radians, (p1, l1, p2, l2))
    a = math.sin((p2 - p1) / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin((l2 - l1) / 2) ** 2
    return 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))


def latitude_longitude():
    rows = [(lat, EARTH * math.cos(math.radians(lat))) for lat in (0, 30, 60, 80)]
    assert all(abs(r - v) < 1e-3 for (_, r), v in zip(rows, [6371.009, 5517.455, 3185.504, 1106.314]))
    assert round(EARTH * math.cos(math.radians(60)) * math.pi / 180, 3) == 55.598
    s = Svg(620, 350, 'The radius of a parallel. Cut the Earth (R = 6371 km) through the poles. A parallel at latitude φ '
                      'is a horizontal circle whose radius is the horizontal leg R cos φ: 6371 km at the equator, 5517 km at '
                      '30°N, 3186 km at 60°N (half), 1106 km at 80°N, and 0 at the pole')
    f = Frame(s, 270, 320, 0.038)
    s.path(curve_pts(f, lambda t: EARTH * math.cos(t), lambda t: EARTH * math.sin(t), -0.15, math.pi + 0.15), INK, 2)
    f.seg((-EARTH * 1.05, 0), (EARTH * 1.05, 0), GREY, 1.5)
    f.seg((0, 0), (0, EARTH * 1.08), GREY, 1.5)
    f.label((0, EARTH * 1.08), 'N pole', 0, -6, 12, GREY)
    for (lat, r), col in zip(rows, (GREY, BLUE, ORANGE, GREEN)):
        yv = EARTH * math.sin(math.radians(lat))
        if lat:
            f.seg((-r, yv), (r, yv), col, 1.2, '4 3')
        f.seg((0, yv), (r, yv), col, 3)
        f.label((r, yv), f'{lat}°N: {r:.0f} km', 8, 4, 12, col, 'start')
    P60 = on_circle(60, EARTH)
    f.seg((0, 0), P60, ORANGE, 1.5)
    f.wedge((0, 0), 0, 60, 34, ORANGE, 'φ = 60°', 54, 11)
    f.label((P60[0] / 2, P60[1] / 2), 'R', -8, 0, 13, ORANGE, 'end')
    s.text(20, 30, 'r = R cos φ', 15, INK, 'start', 'bold')
    s.save('sweep-latlong-parallel-radius.svg', OUT)

    lagos, london = (6.4541, 3.3947), (51.5074, -0.1278)
    c = gc_angle(*lagos, *london)
    p1, l1, p2, l2 = map(math.radians, (*lagos, *london))
    cc = math.acos(math.sin(p1) * math.sin(p2) + math.cos(p1) * math.cos(p2) * math.cos(l2 - l1))
    assert abs(c - cc) < 1e-9 and round(math.degrees(c), 2) == 45.15 and round(EARTH * c) == 5020
    s = Svg(600, 320, 'Great-circle distance, Lagos (6.45°N, 3.39°E) to London (51.51°N, 0.13°W). The plane through both '
                      'cities and the Earth\'s centre cuts out a great circle. The spherical cosine rule (or haversine) '
                      'gives the angle at the centre, c = 45.15°, and the distance is R × c in radians = 6371 × 0.788 = '
                      '5020 km')
    f = Frame(s, 200, 175, 130)
    f.circ((0, 0), 1, INK, 2)
    A_, B_ = on_circle(-10, 1), on_circle(-10 + math.degrees(c), 1)
    f.wedge((0, 0), -10, -10 + math.degrees(c), 130, BLUE)
    f.arc((0, 0), 1, -10, -10 + math.degrees(c), ORANGE, 5)
    f.seg((0, 0), A_, INK, 1.5)
    f.seg((0, 0), B_, INK, 1.5)
    f.wedge((0, 0), -10, -10 + math.degrees(c), 36, INK, 'c = 45.15°', 70, 12)
    f.dot((0, 0))
    f.label((0, 0), 'centre', 0, 18, 11, GREY)
    f.dot(A_, GREEN, 6)
    f.dot(B_, PURPLE, 6)
    f.label(A_, 'Lagos', 10, 4, 13, GREEN, 'start')
    f.label(B_, 'London', 10, -4, 13, PURPLE, 'start')
    lines_text(s, 400, 220, [('c = 45.15° = 0.788 rad', INK), ('d = 6371 × 0.788', INK), ('= 5020 km', ORANGE)], 13, 26)
    s.save('sweep-latlong-great-circle.svg', OUT)

    par, gc = math.pi * EARTH / 2, EARTH * math.pi / 3
    assert (round(par, 3), round(gc, 3), round(100 * (1 - gc / par), 1)) == (10007.558, 6671.705, 33.3)
    s = Svg(720, 320, 'From (60°N, 0°) to (60°N, 180°). Left, from above the North Pole: along the parallel is half a circle '
                      'of radius R cos 60° = R/2, a distance of 10,008 km. Right, side view: over the pole is 30° up plus '
                      '30° down a great circle, 60° of arc, 6,672 km, a third shorter')
    f = Frame(s, 180, 170, 110)
    f.circ((0, 0), 1, GREY, 1.5, '4 3')
    f.circ((0, 0), 0.5, GREY, 1)
    s.path(curve_pts(f, lambda t: 0.5 * math.cos(t), lambda t: 0.5 * math.sin(t), 0, math.pi), ORANGE, 4)
    f.seg((-0.5, 0), (0.5, 0), GREEN, 4)
    f.dot((0, 0), INK, 4)
    f.label((0, 0), 'pole', 0, 18, 11)
    for p, t in (((0.5, 0), '0°'), ((-0.5, 0), '180°')):
        f.dot(p, INK, 5)
        f.label(p, t, 0, 20, 12)
    f.label((0, 0.5), 'parallel 60°N: 10,008 km', 0, -10, 12, ORANGE)
    f.label((0, 1), 'equator', 0, -6, 11, GREY)
    s.text(180, 300, 'seen from above the pole', 12, GREY)
    g = Frame(s, 520, 190, 110)
    g.circ((0, 0), 1, INK, 2)
    P1, P2 = on_circle(60, 1), on_circle(120, 1)
    g.arc((0, 0), 1, 60, 120, GREEN, 5)
    g.seg(P1, P2, ORANGE, 2, '5 4')
    g.seg((0, 0), P1, GREY, 1.2)
    g.seg((0, 0), P2, GREY, 1.2)
    g.wedge((0, 0), 60, 120, 34, GREEN, '60°', 50, 12)
    g.label((0, 1), 'over the pole: 6,672 km', 0, -12, 12, GREEN)
    g.label((0, 0.866), '(the parallel, edge-on)', 0, 18, 10, ORANGE)
    g.seg((-1.1, 0), (1.1, 0), GREY, 1)
    s.text(520, 310, 'side view: 33.3% shorter', 12, GREEN, 'middle', 'bold')
    s.save('sweep-latlong-polar-route.svg', OUT)

    p1, l1, p2, l2 = map(math.radians, (*lagos, *london))
    dl = l2 - l1
    brg = math.degrees(math.atan2(math.sin(dl) * math.cos(p2),
                                  math.cos(p1) * math.sin(p2) - math.sin(p1) * math.cos(p2) * math.cos(dl))) % 360
    assert round(brg, 1) == 356.9
    s = Svg(560, 300, 'Initial bearing on a great circle, Lagos to London. Δλ = −3.52°, φ₁ = 6.45°, φ₂ = 51.51°. The '
                      'formula θ = atan2(sin Δλ cos φ₂, cos φ₁ sin φ₂ − sin φ₁ cos φ₂ cos Δλ) gives 356.9°: set off just '
                      'west of due north')
    f = Frame(s, 200, 250, 1)
    f.seg((0, 0), (0, 200), GREY, 1.5)
    f.label((0, 200), 'N', 0, -6, 13, GREY)
    tip = on_circle(90 + (360 - brg), 190)
    arrow(s, *f.P((0, 0)), *f.P(tip), BLUE, 3)
    f.wedge((0, 0), 90, 90 + (360 - brg), 90, ORANGE)
    f.label((0, 110), '3.1°', -16, 0, 13, ORANGE, 'end')
    f.dot((0, 0), GREEN, 6)
    f.label((0, 0), 'Lagos', 0, 22, 13, GREEN)
    f.label(tip, 'towards London', -8, 0, 12, BLUE, 'end')
    lines_text(s, 300, 110, [('θ = 356.9°', BLUE), ('(360° − 3.1°)', ORANGE), ('the bearing then changes', GREY),
                             ('along the route', GREY)], 14, 28)
    s.save('sweep-latlong-initial-bearing.svg', OUT)


# ---------------- Analytic geometry in 3D ----------------

class Proj3:
    """Cabinet-style projection: x comes towards you (down-left), y goes right, z goes up."""

    def __init__(self, s, ox, oy, k):
        self.s, self.ox, self.oy, self.k = s, ox, oy, k

    def P(self, p):
        x, y, z = p
        return (self.ox + self.k * (y - 0.5 * x), self.oy - self.k * (z - 0.35 * x))

    def seg(self, p, q, col=INK, w=2, dash=None):
        a, b = self.P(p), self.P(q)
        self.s.line(a[0], a[1], b[0], b[1], color=col, width=w, dash=dash)

    def arrow(self, p, q, col=INK, w=2.5):
        arrow(self.s, *self.P(p), *self.P(q), col, w)

    def dot(self, p, col=INK, r=4):
        a = self.P(p)
        self.s.circle(a[0], a[1], r, col)

    def label(self, p, text, dx=0, dy=0, size=12, col=INK, anchor='middle', weight='bold'):
        a = self.P(p)
        self.s.text(a[0] + dx, a[1] + dy, text, size, col, anchor, weight)

    def poly(self, pts, col, op=0.15, w=1.5):
        d = 'M ' + ' L '.join(f'{self.P(p)[0]:.1f} {self.P(p)[1]:.1f}' for p in pts) + ' Z'
        self.s.add(f'<path d="{d}" fill="{col}" fill-opacity="{op}" stroke="{col}" stroke-width="{w}"/>')

    def axes(self, n=4, lab=True):
        for v, t in (((n, 0, 0), 'x'), ((0, n, 0), 'y'), ((0, 0, n), 'z')):
            self.seg((0, 0, 0), v, GREY, 1.2)
            if lab:
                self.label(v, t, 8, 4, 13, GREY, 'start')


def cross(a, b):
    return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])


def dot3(a, b):
    return sum(x * y for x, y in zip(a, b))


def lines_planes():
    a, b = (2, 0, 0), (1, 2, 0)
    axb = cross(a, b)
    ad = dot3(a, b)
    nA, nB = math.sqrt(dot3(a, a)), math.sqrt(dot3(b, b))
    assert axb == (0, 0, 4) and ad == 2 and abs(ad ** 2 + 16 - (nA * nB) ** 2) < 1e-9 and ad ** 2 + 16 == 20
    assert round(math.degrees(math.acos(ad / (nA * nB))), 2) == 63.43
    assert cross(b, a) == (0, 0, -4) and dot3(axb, a) == 0 and dot3(axb, b) == 0
    assert cross((1, 2, 3), (4, 5, 6)) == (-3, 6, -3)
    s = Svg(600, 320, 'The two products for a = (2, 0, 0) and b = (1, 2, 0), both lying flat. The dot product is 2 × 1 + 0 '
                      '+ 0 = 2, so the angle between them is 63.43°. The cross product is (0, 0, 4): it stands straight up, '
                      'perpendicular to both, and its length 4 is the area of the parallelogram they span. Check: 2² + 4² '
                      '= 20 = |a|²|b|² = 4 × 5')
    p = Proj3(s, 200, 220, 45)
    p.axes(4)
    p.poly([(0, 0, 0), a, (3, 2, 0), b], BLUE, 0.18)
    p.arrow((0, 0, 0), a, ORANGE, 3)
    p.arrow((0, 0, 0), b, GREEN, 3)
    p.arrow((0, 0, 0), axb, PURPLE, 3)
    p.label(a, 'a = (2, 0, 0)', -8, 10, 12, ORANGE, 'end')
    p.label(b, 'b = (1, 2, 0)', 8, 14, 12, GREEN, 'start')
    p.label(axb, 'a × b = (0, 0, 4)', 8, 10, 12, PURPLE, 'start')
    p.label((1.5, 1, 0), 'area 4', 0, 4, 12, BLUE)
    lines_text(s, 400, 110, [('a · b = 2', INK), ('angle = 63.43°', INK), ('|a × b| = 4 = area', PURPLE),
                             ('2² + 4² = 20 = 4 × 5', GREEN)], 13, 28)
    s.save('sweep-3d-products.svg', OUT)

    A, D = (2, 0, 0), (1, 3, 2)
    pts = [tuple(A[i] + t * D[i] for i in range(3)) for t in (0, 1, 2)]
    assert pts == [(2, 0, 0), (3, 3, 2), (4, 6, 4)]
    for P_ in pts:
        assert len({(P_[i] - A[i]) / D[i] for i in range(3)}) == 1
    s = Svg(600, 320, 'A line in space: r = (2, 0, 0) + t(1, 3, 2). t = 0 gives the start point (2, 0, 0), t = 1 gives '
                      '(3, 3, 2), t = 2 gives (4, 6, 4). Each step of t moves 1 in x, 3 in y and 2 in z. Grey drop lines '
                      'show where each point sits above the floor')
    p = Proj3(s, 160, 250, 38)
    p.axes(5)
    p.seg((1.6, -1.2, -0.8), (4.6, 7.8, 5.2), BLUE, 2.5)
    for t, P_ in zip((0, 1, 2), pts):
        p.seg(P_, (P_[0], P_[1], 0), GREY, 1.2, '4 3')
        p.dot(P_, BLUE, 5)
        p.label(P_, f't = {t}: {P_}', -10, -4, 12, BLUE, 'end')
    p.arrow(pts[0], pts[1], ORANGE, 3)
    p.label(((pts[0][0] + pts[1][0]) / 2, (pts[0][1] + pts[1][1]) / 2, 0.5), 'd = (1, 3, 2)', 12, 14, 12, ORANGE, 'start')
    s.save('sweep-3d-line.svg', OUT)

    n, dd = (2, -3, 6), 12
    ints = [(6, 0, 0), (0, -4, 0), (0, 0, 2)]
    assert all(dot3(n, q) == dd for q in ints)
    foot = tuple(x * dd / 49 for x in n)
    assert abs(dot3(n, foot) - dd) < 1e-12 and round(math.sqrt(dot3(foot, foot)), 6) == 1.714286
    assert round(abs(dot3(n, (2, 2, 2)) - dd) / 7, 6) == 0.285714
    s = Svg(600, 340, 'The plane 2x − 3y + 6z = 12. It cuts the axes at (6, 0, 0), (0, −4, 0) and (0, 0, 2). Its '
                      'coefficients (2, −3, 6) are the normal, the direction straight out of the plane, of length 7. The '
                      'origin is |0 − 12| / 7 = 1.714 from the plane, along that normal')
    p = Proj3(s, 330, 210, 34)
    p.axes(6)
    p.seg((0, 0, 0), (0, -5, 0), GREY, 1.2)
    p.poly(ints, GREEN, 0.20, 2)
    for q, t, dx in zip(ints, ('(6, 0, 0)', '(0, −4, 0)', '(0, 0, 2)'), (-10, -10, 10)):
        p.dot(q, GREEN, 5)
        p.label(q, t, dx, -6, 12, GREEN, 'end' if dx < 0 else 'start')
    p.seg((0, 0, 0), foot, ORANGE, 2.5, '5 3')
    tipn = tuple(foot[i] + 0.25 * n[i] for i in range(3))
    p.arrow(foot, tipn, PURPLE, 3)
    p.label(tipn, 'n = (2, −3, 6)', 8, 0, 12, PURPLE, 'start')
    p.label((foot[0] / 2, foot[1] / 2, foot[2] / 2), '1.714', 10, 10, 12, ORANGE, 'start')
    p.dot((0, 0, 0), INK, 4)
    s.text(470, 290, 'distance = |0 − 12| / 7 = 1.714', 13, ORANGE, 'middle', 'bold')
    s.save('sweep-3d-plane.svg', OUT)

    a1, d1, a2, d2 = (0, 0, 0), (1, 0, 0), (0, 0, 1), (0, 1, 0)
    c12 = cross(d1, d2)
    trip = dot3(tuple(a2[i] - a1[i] for i in range(3)), c12)
    assert c12 == (0, 0, 1) and trip == 1 and abs(trip) / math.sqrt(dot3(c12, c12)) == 1
    s = Svg(600, 320, 'Skew lines. Line 1 is the x-axis; line 2 runs along y one unit higher, through (0, 0, 1). They are '
                      'not parallel (d₁ × d₂ = (0, 0, 1) is not zero) and they never meet: the triple product (a₂ − a₁) · '
                      '(d₁ × d₂) = 1, not 0. Their shortest distance is 1 / 1 = 1, the vertical gap where line 2 passes '
                      'over line 1, like a bridge over a road')
    p = Proj3(s, 250, 220, 50)
    p.axes(3, False)
    p.seg((-2.5, 0, 0), (3.5, 0, 0), BLUE, 3)
    p.seg((0, -2.5, 1), (0, 3, 1), ORANGE, 3)
    p.seg((0, 0, 0), (0, 0, 1), GREEN, 2.5, '4 3')
    p.dot((0, 0, 0), BLUE, 5)
    p.dot((0, 0, 1), ORANGE, 5)
    p.label((3.5, 0, 0), 'line 1: (0,0,0) + s(1,0,0)', 0, 22, 12, BLUE)
    p.label((0, 3, 1), 'line 2: (0,0,1) + t(0,1,0)', -8, -10, 12, ORANGE, 'end')
    p.label((0, 0, 0.5), 'gap 1', 8, 4, 12, GREEN, 'start')
    lines_text(s, 400, 200, [('d₁ × d₂ = (0, 0, 1)', INK), ('triple product = 1 ≠ 0', INK), ('→ skew, distance 1', GREEN)],
               13, 26)
    s.save('sweep-3d-skew.svg', OUT)


def hyperboloid():
    for th in range(0, 360, 30):
        T = math.radians(th)
        for t in (-1.5, -0.3, 0.8, 1.5):
            for sg in (1, -1):
                x = math.cos(T) - sg * t * math.sin(T)
                y = math.sin(T) + sg * t * math.cos(T)
                assert abs(x * x + y * y - t * t - 1) < 1e-12
    top = math.sqrt(1 + 1.5 ** 2)
    assert round(top, 3) == 1.803
    s = Svg(560, 360, 'The hyperboloid x² + y² − z² = 1 is built from straight lines. Through each point (cos θ, sin θ, 0) '
                      'on the waist circle run two straight lines, directions (−sin θ, cos θ, 1) in blue and (sin θ, −cos θ, '
                      '1) in orange, drawn here every 30°. Every point of every line satisfies the equation. The waist has '
                      'radius 1; at z = ±1.5 the circles have radius √(1 + 1.5²) = 1.803')
    p = Proj3(s, 280, 190, 70)

    def ring(z, col, w, dash=None):
        r = math.sqrt(1 + z * z)
        pts = [p.P((r * math.cos(u), r * math.sin(u), z)) for u in [2 * math.pi * i / 120 for i in range(121)]]
        s.path('M ' + ' L '.join(f'{a:.1f} {b:.1f}' for a, b in pts), col, w, dash=dash)
    for z in (-1.5, 1.5):
        ring(z, INK, 1.5)
    ring(0, GREY, 2, '4 3')
    for th in range(0, 360, 30):
        T = math.radians(th)
        for sg, col in ((1, BLUE), (-1, ORANGE)):
            pts = [(math.cos(T) - sg * t * math.sin(T), math.sin(T) + sg * t * math.cos(T), t) for t in (-1.5, 1.5)]
            p.seg(pts[0], pts[1], col, 1.6)
    s.text(280, 30, 'x² + y² − z² = 1', 15, INK, 'middle', 'bold')
    s.text(280, 345, 'waist radius 1 (dashed);  rims at z = ±1.5, radius 1.803', 12, GREY)
    s.save('sweep-3d-hyperboloid.svg', OUT)


# ================= Batch 4: linear algebra =================

def mm(A, B):
    return [[sum(A[i][k] * B[k][j] for k in range(len(B))) for j in range(len(B[0]))] for i in range(len(A))]


def mv(A, v):
    return tuple(sum(A[i][k] * v[k] for k in range(len(v))) for i in range(len(A)))


def det2(M):
    return M[0][0] * M[1][1] - M[0][1] * M[1][0]


def det3(M):
    return sum((-1) ** j * M[0][j] * det2([r[:j] + r[j + 1:] for r in M[1:]]) for j in range(3))


def area(pts):
    n = len(pts)
    return abs(sum(pts[i][0] * pts[(i + 1) % n][1] - pts[(i + 1) % n][0] * pts[i][1] for i in range(n))) / 2


def fmt(v):
    if isinstance(v, Fr):
        return str(v.numerator) if v.denominator == 1 else f'{v.numerator}/{v.denominator}'
    if isinstance(v, float):
        return f'{v:g}'.replace('-', '−')
    return str(v).replace('-', '−')


def pn(v):
    return f'({fmt(v)})' if v < 0 else fmt(v)


def grid_mat(s, x, y, M, c=30, fill=None, dim=(), bar=None, size=13, col=BLUE):
    """Draw matrix M at (x, y), cell size c. fill: {(i, j): colour}; dim: cells drawn grey; bar: column index
    before which an augmented-matrix bar is drawn."""
    fill = fill or {}
    rows, cols = len(M), len(M[0])
    for i, row in enumerate(M):
        for j, v in enumerate(row):
            f = fill.get((i, j))
            s.rect(x + j * c, y + i * c, c, c, f if f else '#ffffff', stroke=LIGHT, opacity=0.25 if f else 1)
            s.text(x + j * c + c / 2, y + i * c + c / 2 + size * 0.38, fmt(v), size, LIGHT if (i, j) in dim else INK,
                   weight='bold' if f else 'normal')
    for xx, d in ((x - 2, 6), (x + cols * c + 2, -6)):
        s.path(f'M {xx + d:.1f} {y - 2:.1f} L {xx:.1f} {y - 2:.1f} L {xx:.1f} {y + rows * c + 2:.1f} '
               f'L {xx + d:.1f} {y + rows * c + 2:.1f}', INK, 1.5)
    if bar is not None:
        s.line(x + bar * c, y + 2, x + bar * c, y + rows * c - 2, color=INK, width=1.5, dash='4 3')


def farrow(f, p, q, col=INK, w=2.5):
    a, b = f.P(p), f.P(q)
    arrow(f.s, a[0], a[1], b[0], b[1], col, w)


def fpoly(f, pts, col, op=0.2, w=2, dash=None):
    d = 'M ' + ' L '.join(f'{f.P(p)[0]:.1f} {f.P(p)[1]:.1f}' for p in pts) + ' Z'
    da = f' stroke-dasharray="{dash}"' if dash else ''
    f.s.add(f'<path d="{d}" stroke="{col}" stroke-width="{w}" fill="{col}" fill-opacity="{op}"{da}/>')


def axes2(f, xr, yr, labels=False):
    grid(f, xr, yr, 1, labels)


# ---------------- Matrices and determinants ----------------

def la_system():
    A, b = [[2, 3], [1, -1]], (8, -1)
    assert mv(A, (1, 2)) == b
    s = Svg(620, 300, 'The system 2x + 3y = 8 and x − y = −1 drawn as two lines. They cross at (1, 2), so x = 1, y = 2. '
                      'Written as a matrix: the coefficients go in A, the unknowns in x, the right-hand sides in b, and the '
                      'whole system is A x = b')
    f = Frame(s, 70, 250, 40)
    axes2(f, (-1, 5), (-1, 5), True)
    f.seg((-1, 10 / 3), (5, -2 / 3), BLUE, 2.5)
    f.seg((-1, 0), (4, 5), ORANGE, 2.5)
    f.dot((1, 2), GREEN, 6)
    f.label((1, 2), '(1, 2)', 14, 5, 13, GREEN, 'start')
    f.label((-0.9, 3.75), '2x + 3y = 8', 0, 0, 12, BLUE, 'start')
    f.label((3.6, 4.6), 'x − y = −1', -6, 0, 12, ORANGE, 'end')
    s.text(470, 60, 'the same system as a matrix', 13, GREY, 'middle', 'bold')
    grid_mat(s, 350, 90, A, 36, {(0, 0): BLUE, (0, 1): BLUE, (1, 0): ORANGE, (1, 1): ORANGE})
    grid_mat(s, 450, 90, [['x'], ['y']], 36)
    s.text(510, 132, '=', 18)
    grid_mat(s, 530, 90, [[8], [-1]], 36)
    s.text(386, 190, 'A', 15, INK, 'middle', 'bold')
    s.text(468, 190, 'x', 15, INK, 'middle', 'bold')
    s.text(548, 190, 'b', 15, INK, 'middle', 'bold')
    s.text(470, 230, 'row 1 of A · (x, y) = 2x + 3y = 8', 12, BLUE)
    s.text(470, 252, 'row 2 of A · (x, y) = x − y = −1', 12, ORANGE)
    s.save('sweep-la-system.svg', OUT)


def la_rowcol():
    P, Q = [[1, 2, 3], [4, 5, 6]], [[1, 0], [0, 1], [1, 1]]
    PQ = mm(P, Q)
    assert PQ == [[4, 5], [10, 11]] and 4 * 0 + 5 * 1 + 6 * 1 == 11
    s = Svg(640, 260, 'Row times column. P is 2 × 3 and Q is 3 × 2: the inner 3s match, so PQ exists and is 2 × 2. Each entry '
                      'is one row of P dotted with one column of Q. Row 2 of P with column 2 of Q: 4 × 0 + 5 × 1 + 6 × 1 = 11, '
                      'the bottom-right entry of PQ = [[4, 5], [10, 11]]')
    c = 38
    grid_mat(s, 40, 60, P, c, {(1, j): BLUE for j in range(3)})
    s.text(200, 105, '×', 20)
    grid_mat(s, 225, 40, Q, c, {(i, 1): ORANGE for i in range(3)})
    s.text(330, 105, '=', 20)
    grid_mat(s, 355, 60, PQ, c, {(1, 1): GREEN})
    s.text(97, 160, 'P: 2 × 3', 13, BLUE, 'middle', 'bold')
    s.text(263, 180, 'Q: 3 × 2', 13, ORANGE, 'middle', 'bold')
    s.text(393, 160, 'PQ: 2 × 2', 13, GREEN, 'middle', 'bold')
    s.text(470, 80, 'row 2 · column 2', 13, GREY, 'start', 'bold')
    s.text(470, 104, '= 4 × 0 + 5 × 1 + 6 × 1', 13, INK, 'start', 'bold')
    s.text(470, 128, '= 11', 13, GREEN, 'start', 'bold')
    s.text(320, 222, '(2 × 3)(3 × 2) = (2 × 2): the inner 3s must match, and they vanish', 13, INK, 'middle', 'bold')
    s.save('sweep-la-row-col.svg', OUT)


def la_det_area():
    sq = [(0, 0), (1, 0), (1, 1), (0, 1)]
    cases = [([[2, 1], [1, 3]], 'det = 2 × 3 − 1 × 1 = 5', 'area 1 → 5', BLUE, 40, (40, 250)),
             ([[2, 4], [1, 2]], 'det = 2 × 2 − 4 × 1 = 0', 'crushed onto a line', RED, 30, (230, 250)),
             ([[0, 1], [2, 0]], 'det = 0 × 0 − 1 × 2 = −2', 'area 2, flipped', PURPLE, 50, (460, 250))]
    dets = []
    for M, *_ in cases:
        img = [mv(M, p) for p in sq]
        assert area(img) == abs(det2(M))
        dets.append(det2(M))
    assert dets == [5, 0, -2]
    # orientation: e1 then e2 turns anticlockwise for det > 0, clockwise for det < 0
    for M, *_ in cases:
        e1, e2 = mv(M, (1, 0)), mv(M, (0, 1))
        assert (e1[0] * e2[1] - e1[1] * e2[0]) == det2(M)
    s = Svg(660, 320, 'The determinant is the area scale factor. The unit square (dashed, area 1) is sent to a parallelogram. '
                      '[[2, 1], [1, 3]] has det 5 and the parallelogram has area 5. [[2, 4], [1, 2]] has det 0 and squashes the '
                      'square onto a line, area 0. [[0, 1], [2, 0]] has det −2: area 2, and the square is flipped, since the '
                      'image of (1, 0) (orange) now sits anticlockwise of the image of (0, 1) (green)')
    for M, t1, t2, col, k, (ox, oy) in cases:
        f = Frame(s, ox, oy, k)
        img = [mv(M, p) for p in sq]
        fpoly(f, sq, GREY, 0.08, 1.5, '4 3')
        if det2(M):
            fpoly(f, img, col, 0.22, 2)
        else:
            f.seg((0, 0), max(img), col, 4)
        farrow(f, (0, 0), mv(M, (1, 0)), ORANGE, 2.5)
        farrow(f, (0, 0), mv(M, (0, 1)), GREEN, 2.5)
        s.text(ox + 70, 40, f'[[{M[0][0]}, {M[0][1]}], [{M[1][0]}, {M[1][1]}]]', 13, col, 'middle', 'bold')
        s.text(ox + 70, 282, t1, 12, INK)
        s.text(ox + 70, 302, t2, 12, col, 'middle', 'bold')
    s.save('sweep-la-det-area.svg', OUT)


def la_cofactor():
    M = [[2, -1, 3], [1, 4, -2], [3, 0, 1]]
    minors = [[r[:j] + r[j + 1:] for r in M[1:]] for j in range(3)]
    md = [det2(m) for m in minors]
    terms = [(-1) ** j * M[0][j] * md[j] for j in range(3)]
    assert md == [4, 7, -12] and terms == [8, 7, -36] and sum(terms) == -21 == det3(M)
    s = Svg(700, 300, 'Cofactor expansion of a 3 × 3 determinant along the top row, for M = [[2, −1, 3], [1, 4, −2], [3, 0, 1]]. '
                      'For each top-row entry, cover its row and column; the 2 × 2 left over is its minor. Signs go +, −, +. '
                      '+2 × det[[4, −2], [0, 1]] = 2 × 4 = 8; −(−1) × det[[1, −2], [3, 1]] = 1 × 7 = 7; +3 × det[[1, 4], [3, 0]] '
                      '= 3 × (−12) = −36. Total 8 + 7 − 36 = −21')
    cols = [BLUE, ORANGE, GREEN]
    signs = ['+', '−', '+']
    for j in range(3):
        x0 = 30 + j * 225
        fill = {(0, j): cols[j]}
        fill.update({(i, jj): cols[j] for i in (1, 2) for jj in range(3) if jj != j})
        dim = {(0, jj) for jj in range(3) if jj != j} | {(i, j) for i in (1, 2)}
        grid_mat(s, x0 + 40, 50, M, 36, fill, dim)
        s.text(x0 + 20, 110, signs[j], 24, cols[j], 'middle', 'bold')
        m = minors[j]
        s.text(x0 + 94, 180, f'minor det = {pn(m[0][0])}×{pn(m[1][1])} − {pn(m[0][1])}×{pn(m[1][0])} = {fmt(md[j])}',
               12, INK)
        s.text(x0 + 94, 206, f'{signs[j]}({fmt(M[0][j])}) × {pn(md[j])} = {fmt(terms[j])}', 14, cols[j], 'middle', 'bold')
    s.text(350, 262, 'det M = 8 + 7 − 36 = −21', 16, INK, 'middle', 'bold')
    s.save('sweep-la-cofactor.svg', OUT)


def la_inverse():
    A = [[2, 3], [1, -1]]
    d = det2(A)
    sw = [[A[1][1], A[0][1]], [A[1][0], A[0][0]]]
    ng = [[sw[0][0], -sw[0][1]], [-sw[1][0], sw[1][1]]]
    inv = [[Fr(v, d) for v in r] for r in ng]
    assert d == -5 and sw == [[-1, 3], [1, 2]] and ng == [[-1, -3], [-1, 2]]
    assert inv == [[Fr(1, 5), Fr(3, 5)], [Fr(1, 5), Fr(-2, 5)]] and mm(A, inv) == [[1, 0], [0, 1]]
    s = Svg(700, 250, 'Inverting A = [[2, 3], [1, −1]] in three moves. det A = 2 × (−1) − 3 × 1 = −5. Swap the diagonal: '
                      '[[−1, 3], [1, 2]]. Negate the off-diagonal: [[−1, −3], [−1, 2]]. Divide by −5: A⁻¹ = [[0.2, 0.6], '
                      '[0.2, −0.4]]. Check: A A⁻¹ = I')
    stages = [(A, 'A', {}), (sw, 'swap diagonal', {(0, 0): ORANGE, (1, 1): ORANGE}),
              (ng, 'negate off-diagonal', {(0, 1): PURPLE, (1, 0): PURPLE}),
              ([[0.2, 0.6], [0.2, -0.4]], '÷ det (−5) = A⁻¹', {(i, j): GREEN for i in range(2) for j in range(2)})]
    for n, (M, lab, fill) in enumerate(stages):
        x0 = 30 + n * 170
        grid_mat(s, x0 + 20, 70, M, 44, fill)
        s.text(x0 + 64, 180, lab, 13, INK, 'middle', 'bold')
        if n < 3:
            arrow(s, x0 + 118, 114, x0 + 178, 114, GREY, 2)
    s.text(350, 40, 'det A = 2 × (−1) − 3 × 1 = −5', 14, INK, 'middle', 'bold')
    s.text(350, 222, 'check: A × A⁻¹ = [[1, 0], [0, 1]] = I', 13, GREEN, 'middle', 'bold')
    s.save('sweep-la-inverse.svg', OUT)


def la_solve():
    A, b = [[2, 3], [1, -1]], (8, -1)
    inv = [[Fr(1, 5), Fr(3, 5)], [Fr(1, 5), Fr(-2, 5)]]
    assert mv(inv, b) == (1, 2)
    A1, A2 = [[8, 3], [-1, -1]], [[2, 8], [1, -1]]
    assert (det2(A1), det2(A2), det2(A)) == (-5, -10, -5) and (Fr(-5, -5), Fr(-10, -5)) == (1, 2)
    s = Svg(700, 330, 'Two ways to solve 2x + 3y = 8, x − y = −1. Top: multiply b = (8, −1) by the inverse: x = A⁻¹b = '
                      '(0.2 × 8 + 0.6 × (−1), 0.2 × 8 − 0.4 × (−1)) = (1, 2). Bottom: Cramer\'s rule. Put b in place of '
                      'column 1 and the determinant is −5, so x = −5 / −5 = 1; put b in place of column 2 and it is −10, so '
                      'y = −10 / −5 = 2')
    s.text(30, 40, 'route 1:  x = A⁻¹ b', 14, INK, 'start', 'bold')
    grid_mat(s, 60, 60, [[0.2, 0.6], [0.2, -0.4]], 44, {(i, j): GREEN for i in range(2) for j in range(2)})
    grid_mat(s, 175, 60, [[8], [-1]], 44, {(0, 0): ORANGE, (1, 0): ORANGE})
    s.text(240, 110, '=', 18)
    grid_mat(s, 260, 60, [[1], [2]], 44)
    s.text(340, 92, '0.2 × 8 + 0.6 × (−1) = 1', 13, INK, 'start')
    s.text(340, 128, '0.2 × 8 − 0.4 × (−1) = 2', 13, INK, 'start')
    s.text(30, 190, 'route 2:  Cramer\'s rule', 14, INK, 'start', 'bold')
    grid_mat(s, 60, 210, A1, 40, {(0, 0): ORANGE, (1, 0): ORANGE})
    s.text(100, 310, 'det = −5 → x = −5 / −5 = 1', 13, INK)
    grid_mat(s, 330, 210, A2, 40, {(0, 1): ORANGE, (1, 1): ORANGE})
    s.text(370, 310, 'det = −10 → y = −10 / −5 = 2', 13, INK)
    s.text(560, 240, 'det A = −5', 13, GREY, 'middle', 'bold')
    s.text(560, 264, 'b replaces one column', 12, ORANGE)
    s.save('sweep-la-solve.svg', OUT)


# ---------------- Vectors 2–4 ----------------

def vec_lerp_pieces():
    A, B, t = (1, 2), (4, 6), 0.5
    d = (B[0] - A[0], B[1] - A[1])
    td = (t * d[0], t * d[1])
    P = (A[0] + td[0], A[1] + td[1])
    assert d == (3, 4) and td == (1.5, 2.0) and P == (2.5, 4.0)
    s = Svg(760, 320, 'P(t) = A + t(B − A) read piece by piece, with A = (1, 2), B = (4, 6) and t = 0.5. 1: A is where you '
                      'begin. 2: B − A = (3, 4) is the whole journey from A to B. 3: t(B − A) = 0.5 × (3, 4) = (1.5, 2) is half '
                      'of the journey. 4: A + t(B − A) = (2.5, 4) is where you end up, the point P')
    panels = [('1. A', 'where you begin'), ('2. B − A = (3, 4)', 'the whole journey'),
              ('3. t(B − A) = (1.5, 2)', 'half of it, t = 0.5'), ('4. A + t(B − A) = (2.5, 4)', 'where you end up: P')]
    for n, (t1, t2) in enumerate(panels):
        ox = 25 + n * 185
        f = Frame(s, ox, 250, 28)
        axes2(f, (0, 5), (0, 7))
        f.dot(A, BLUE, 5)
        f.label(A, 'A', -8, 4, 12, BLUE, 'end')
        f.dot(B, GREY if n < 1 else INK, 4)
        f.label(B, 'B', 8, 4, 12, GREY, 'start')
        if n == 1:
            farrow(f, A, B, ORANGE, 3)
        if n >= 2:
            f.seg(A, B, LIGHT, 2, '4 3')
            farrow(f, A, P, ORANGE, 3)
        if n == 3:
            f.dot(P, GREEN, 6)
            f.label(P, 'P', -10, 0, 13, GREEN, 'end')
        s.text(ox + 70, 278, t1, 12, INK, 'middle', 'bold')
        s.text(ox + 70, 298, t2, 11, GREY)
    s.save('sweep-vec-lerp-pieces.svg', OUT)


def vec_affine():
    A, B = (1, 2), (4, 6)

    def comb(a, b):
        return (a * A[0] + b * B[0], a * A[1] + b * B[1])

    def on_line(p):
        t = (p[0] - 1) / 3
        return abs(2 + 4 * t - p[1]) < 1e-9
    pts = [((0.7, 0.3), GREEN), ((0.5, 0.5), GREEN), ((-0.5, 1.5), GREEN), ((0.7, 0.7), RED)]
    got = [comb(*w) for w, _ in pts]
    assert [tuple(round(v, 9) for v in g) for g in got] == [(1.9, 3.2), (2.5, 4.0), (5.5, 8.0), (3.5, 5.6)]
    assert [on_line(g) for g in got] == [True, True, True, False]
    s = Svg(680, 360, 'Weights that add to 1 always land on the line through A = (1, 2) and B = (4, 6). 0.7A + 0.3B = (1.9, '
                      '3.2), 0.5A + 0.5B = (2.5, 4) and −0.5A + 1.5B = (5.5, 8) are all on it. 0.7A + 0.7B has weights adding '
                      'to 1.4, not 1, and lands at (3.5, 5.6), off the line')
    f = Frame(s, 60, 320, 32)
    axes2(f, (-1, 7), (-1, 9), True)
    f.seg((-0.5, 0), (6, 26 / 3), BLUE, 2)
    for p, lab in ((A, 'A'), (B, 'B')):
        f.dot(p, BLUE, 5)
        f.label(p, lab, 10, 14, 13, BLUE, 'start')
    for (w, col), g in zip(pts, got):
        f.dot(g, col, 6)
    f.label(got[3], '(3.5, 5.6)', -10, 0, 12, RED, 'end')
    rows = [('weights', 'sum', 'point', GREY), ('0.7, 0.3', '1', '(1.9, 3.2)', GREEN),
            ('0.5, 0.5', '1', '(2.5, 4)', GREEN), ('−0.5, 1.5', '1', '(5.5, 8)', GREEN),
            ('0.7, 0.7', '1.4', '(3.5, 5.6)', RED)]
    for i, (w_, sm, pt, col) in enumerate(rows):
        for xx, t in ((360, w_), (470, sm), (520, pt)):
            s.text(xx, 90 + 30 * i, t, 13, col, 'start', 'bold')
    s.text(360, 260, 'sum 1: on the line (affine)', 13, GREEN, 'start', 'bold')
    s.text(360, 285, 'sum 1.4: off the line', 13, RED, 'start', 'bold')
    s.save('sweep-vec-affine.svg', OUT)


def vec_cross_cover():
    a, b = (1, 2, 3), (4, 5, 6)
    c = cross(a, b)
    assert c == (-3, 6, -3) and dot3(c, a) == 0 and dot3(c, b) == 0
    parts = [('x', 0, (1, 2), '2 × 6 − 3 × 5 = −3'), ('y', 1, (2, 0), '3 × 4 − 1 × 6 = 6'),
             ('z', 2, (0, 1), '1 × 5 − 2 × 4 = −3')]
    for name, j, (p, q), _ in parts:
        assert a[p] * b[q] - a[q] * b[p] == c[j]
    s = Svg(720, 290, 'The cross product of a = (1, 2, 3) and b = (4, 5, 6), one part at a time. For the x part, cover the x '
                      'column and cross-multiply the rest: 2 × 6 − 3 × 5 = −3. For y, cover y and go round from z to x: '
                      '3 × 4 − 1 × 6 = 6. For z, cover z: 1 × 5 − 2 × 4 = −3. So a × b = (−3, 6, −3), and its dot product '
                      'with a and with b is 0')
    cw = 44
    for n, (name, j, (p, q), txt) in enumerate(parts):
        x0, y0 = 40 + n * 230, 70
        s.text(x0 + 66, 50, f'{name} part: cover {name}', 13, INK, 'middle', 'bold')
        for jj, h in enumerate('xyz'):
            s.text(x0 + jj * cw + cw / 2, y0 - 4, h, 11, GREY)
        dim = {(0, j), (1, j)}
        grid_mat(s, x0, y0, [list(a), list(b)], cw, {(0, p): BLUE, (1, q): BLUE, (0, q): ORANGE, (1, p): ORANGE}, dim)
        s.rect(x0 + j * cw, y0, cw, 2 * cw, GREY, opacity=0.35)
        s.line(x0 + p * cw + cw / 2, y0 + cw / 2 + 6, x0 + q * cw + cw / 2, y0 + 1.5 * cw - 12, BLUE, 2)
        s.line(x0 + q * cw + cw / 2, y0 + cw / 2 + 6, x0 + p * cw + cw / 2, y0 + 1.5 * cw - 12, ORANGE, 2)
        s.text(x0 + 66, 190, txt, 13, INK, 'middle', 'bold')
    s.text(18, 92, 'a', 13, INK, 'middle', 'bold')
    s.text(18, 136, 'b', 13, INK, 'middle', 'bold')
    s.text(360, 235, 'a × b = (−3, 6, −3)', 16, PURPLE, 'middle', 'bold')
    s.text(360, 262, 'check: (−3, 6, −3) · a = −3 + 12 − 9 = 0,   (−3, 6, −3) · b = −12 + 30 − 18 = 0', 12, GREY)
    s.save('sweep-vec-cross-cover.svg', OUT)


def vec_bars():
    a, b = (1, 2, 2, 4), (2, 0, 1, 1)
    ab = tuple(x + y for x, y in zip(a, b))
    pr = tuple(x * y for x, y in zip(a, b))
    sq = tuple(x * x for x in a)
    assert ab == (3, 2, 3, 5) and pr == (2, 0, 2, 4) and sum(pr) == 8 and sq == (1, 4, 4, 16) and math.sqrt(sum(sq)) == 5
    s = Svg(760, 310, 'A vector with four parts drawn as four bars. a = (1, 2, 2, 4) and b = (2, 0, 1, 1). Adding goes part by '
                      'part: a + b = (3, 2, 3, 5). The dot product multiplies part by part, (2, 0, 2, 4), and adds: 8. The '
                      'length squares each part, (1, 4, 4, 16), adds to 25, and takes the square root: 5')
    charts = [('a', a, BLUE, ''), ('b', b, ORANGE, ''), ('a + b', ab, GREEN, 'part by part'),
              ('a₁b₁, a₂b₂, …', pr, PURPLE, 'add: a · b = 8'), ('a₁², a₂², …', sq, RED, 'add 25, √25: ‖a‖ = 5')]
    for n, (title, v, col, note) in enumerate(charts):
        x0, base, unit = 25 + n * 148, 230, 9 if max(v) > 5 else 30
        s.text(x0 + 60, 40, title, 13, col, 'middle', 'bold')
        s.line(x0, base, x0 + 120, base, INK, 1.5)
        for i, val in enumerate(v):
            h = val * unit
            s.rect(x0 + 8 + i * 28, base - h, 20, h, col, opacity=0.75)
            s.text(x0 + 18 + i * 28, base - h - 6, fmt(val), 12, INK)
            s.text(x0 + 18 + i * 28, base + 16, str(i + 1), 10, GREY)
        s.text(x0 + 60, 275, note, 12, col, 'middle', 'bold')
    s.text(380, 300, 'part number under each bar', 11, GREY)
    s.save('sweep-vec-bars.svg', OUT)


# ---------------- Gaussian elimination ----------------

def ge_stages():
    R = [[Fr(v) for v in r] for r in [[2, 1, -1, 8], [-3, -1, 2, -11], [-2, 1, 2, -3]]]

    def op(M, i, k):
        m = M[i][k] / M[k][k]
        M = [r[:] for r in M]
        M[i] = [a - m * b for a, b in zip(M[i], M[k])]
        return M, m
    S1, m21 = op(R, 1, 0)
    S1, m31 = op(S1, 2, 0)
    S2, m32 = op(S1, 2, 1)
    assert (m21, m31, m32) == (Fr(-3, 2), -1, 4)
    assert S1 == [[2, 1, -1, 8], [0, Fr(1, 2), Fr(1, 2), 1], [0, 2, 1, 5]]
    assert S2 == [[2, 1, -1, 8], [0, Fr(1, 2), Fr(1, 2), 1], [0, 0, -1, 1]]
    z = S2[2][3] / S2[2][2]
    y = (S2[1][3] - S2[1][2] * z) / S2[1][1]
    x = (S2[0][3] - S2[0][1] * y - S2[0][2] * z) / S2[0][0]
    assert (x, y, z) == (2, 3, -1)
    assert all(sum(r[j] * v for j, v in enumerate((x, y, z))) == r[3] for r in R)
    s = Svg(760, 330, 'Gaussian elimination on 2x + y − z = 8, −3x − y + 2z = −11, −2x + y + 2z = −3, stage by stage. Stage '
                      '1: the first pivot is 2; row 2 minus (−3/2) × row 1 and row 3 minus (−1) × row 1 clear the first '
                      'column. Stage 2: the second pivot is 0.5; row 3 minus 4 × row 2 clears below it. Back substitution '
                      'from the bottom: −z = 1 so z = −1, then 0.5y − 0.5 = 1 so y = 3, then 2x + 3 + 1 = 8 so x = 2')

    def dec(M):
        return [[float(v) if v.denominator != 1 else int(v) for v in r] for r in M]
    c = 36
    stages = [(R, 'start', {(0, 0): ORANGE}), (S1, 'column 1 cleared', {(1, 0): GREEN, (2, 0): GREEN, (1, 1): ORANGE}),
              (S2, 'column 2 cleared', {(2, 1): GREEN, (2, 2): ORANGE})]
    for n, (M, lab, fill) in enumerate(stages):
        x0 = 15 + n * 294
        grid_mat(s, x0, 50, dec(M), c, fill, bar=3)
        s.text(x0 + 72, 175, lab, 13, INK, 'middle', 'bold')
    notes = [['row 2 − (−3/2) × row 1', 'row 3 − (−1) × row 1'], ['row 3 − 4 × row 2']]
    for n, ls in enumerate(notes):
        xa = 15 + n * 294 + 4 * c + 10
        arrow(s, xa, 104, xa + 125, 104, GREY, 2)
        for i, t in enumerate(ls):
            s.text(xa + 62, 128 + 16 * i, t, 11, GREY)
    s.text(25, 205, 'orange = pivot, green = the zero it made', 12, GREY, 'start')
    s.text(25, 240, 'back substitution, bottom row first:', 13, INK, 'start', 'bold')
    lines_text(s, 25, 266, [('row 3:  −z = 1   →   z = −1', PURPLE), ('row 2:  0.5y + 0.5(−1) = 1   →   y = 3', PURPLE),
                            ('row 1:  2x + 3 − (−1) = 8   →   x = 2', PURPLE)], 13, 22)
    s.text(560, 290, '(x, y, z) = (2, 3, −1)', 16, GREEN, 'middle', 'bold')
    s.save('sweep-la-elimination.svg', OUT)


def ge_outcomes():
    # one solution, none, infinitely many: two unknowns, so lines
    def ech(M):
        M = [[Fr(v) for v in r] for r in M]
        m = M[1][0] / M[0][0]
        M[1] = [a - m * b for a, b in zip(M[1], M[0])]
        return M
    E1 = ech([[1, 1, 3], [1, -1, 1]])
    E2 = ech([[1, 1, 3], [1, 1, 1]])
    E3 = ech([[1, 1, 3], [2, 2, 6]])
    assert E1[1] == [0, -2, -2] and E2[1] == [0, 0, -2] and E3[1] == [0, 0, 0]
    s = Svg(720, 330, 'The three outcomes, drawn with two unknowns so each equation is a line. Left: x + y = 3 and x − y = 1 '
                      'cross at (2, 1), one solution; elimination leaves the row [0 −2 | −2]. Middle: x + y = 3 and x + y = 1 '
                      'are parallel and never meet; elimination leaves [0 0 | −2], which reads 0 = −2. Right: x + y = 3 and '
                      '2x + 2y = 6 are the same line, infinitely many solutions; elimination leaves [0 0 | 0]')
    panels = [('one solution', [((-0.5, 3.5), (3.5, -0.5), BLUE), ((0, -1), (4, 3), ORANGE)], 'last row [0 −2 | −2]', GREEN),
              ('no solution', [((-0.5, 3.5), (3.5, -0.5), BLUE), ((-0.5, 1.5), (1.5, -0.5), ORANGE)],
               'last row [0 0 | −2]: 0 = −2', RED),
              ('infinitely many', [((-0.5, 3.5), (3.5, -0.5), BLUE), ((-0.5, 3.5), (3.5, -0.5), ORANGE)],
               'last row [0 0 | 0]', PURPLE)]
    eqs = [('x + y = 3', 'x − y = 1'), ('x + y = 3', 'x + y = 1'), ('x + y = 3', '2x + 2y = 6')]
    for n, (title, ls, note, col) in enumerate(panels):
        ox = 50 + n * 235
        f = Frame(s, ox, 240, 40)
        axes2(f, (-1, 4), (-1, 4))
        for i, (p, q, c) in enumerate(ls):
            f.seg(p, q, c, 5 if (n == 2 and i == 0) else 2.5, '7 5' if (n == 2 and i == 1) else None)
        if n == 0:
            f.dot((2, 1), GREEN, 6)
            f.label((2, 1), '(2, 1)', 12, 18, 12, GREEN, 'start')
        s.text(ox + 70, 30, title, 14, col, 'middle', 'bold')
        s.text(ox + 70, 50, f'{eqs[n][0]},  {eqs[n][1]}', 11, GREY)
        s.text(ox + 70, 300, note, 12, col, 'middle', 'bold')
    s.save('sweep-la-outcomes.svg', OUT)


# ---------------- Vector spaces ----------------

def vs_independence():
    v1, v2, w = (1, 2), (2, 1), (4, 5)
    assert (2 * v1[0] + v2[0], 2 * v1[1] + v2[1]) == w and det2([[1, 2], [2, 1]]) != 0
    u2 = (2, 4)
    assert (2 * v1[0] - u2[0], 2 * v1[1] - u2[1]) == (0, 0) and det2([[1, 2], [2, 4]]) == 0
    s = Svg(700, 340, 'Left: v₁ = (1, 2) and v₂ = (2, 1) point different ways, so they are independent; their combinations '
                      '(the light dots are the whole-number ones) reach the whole plane, and w = (4, 5) is 2v₁ + 1v₂, its only recipe, so its '
                      'coordinates in this basis are (2, 1). Right: v₁ = (1, 2) and v₂ = (2, 4) lie on one line; 2v₁ − v₂ = 0 '
                      'with coefficients not both zero, so they are dependent and only reach that line')
    f = Frame(s, 60, 290, 40)
    axes2(f, (-1, 6), (-1, 6))
    for a_ in range(-4, 7):
        for b_ in range(-4, 7):
            p_ = (a_ + 2 * b_, 2 * a_ + b_)
            if -1 <= p_[0] <= 6 and -1 <= p_[1] <= 6:
                f.dot(p_, '#93c5fd', 3)
    farrow(f, (0, 0), v1, BLUE, 3)
    farrow(f, v1, (3, 4), BLUE, 3)
    farrow(f, (3, 4), w, ORANGE, 3)
    farrow(f, (0, 0), v2, ORANGE, 3)
    f.dot(w, GREEN, 6)
    f.label(v1, 'v₁', -10, 0, 13, BLUE, 'end')
    f.label(v2, 'v₂', 6, 16, 13, ORANGE, 'start')
    f.label(w, 'w = 2v₁ + 1v₂ = (4, 5)', -8, -12, 12, GREEN, 'end')
    s.text(185, 30, 'independent: a basis', 14, GREEN, 'middle', 'bold')
    g = Frame(s, 420, 290, 40)
    axes2(g, (-1, 6), (-1, 6))
    g.seg((-0.5, -1), (3, 6), RED, 1.5, '5 4')
    farrow(g, (0, 0), u2, ORANGE, 5)
    farrow(g, (0, 0), v1, BLUE, 3)
    g.label(v1, 'v₁ = (1, 2)', 10, 6, 12, BLUE, 'start')
    g.label(u2, 'v₂ = (2, 4)', 10, 6, 12, ORANGE, 'start')
    s.text(540, 30, 'dependent: 2v₁ − v₂ = 0', 14, RED, 'middle', 'bold')
    s.text(540, 325, 'their span is only this line', 12, RED)
    s.save('sweep-vs-independence.svg', OUT)


def vs_rank_nullity():
    A = [[1, 2], [2, 4]]
    assert det2(A) == 0 and mv(A, (2, -1)) == (0, 0)
    assert mv(A, (1, 1)) == (3, 6) == mv(A, (3, 0))
    s = Svg(720, 340, 'Rank–nullity for A = [[1, 2], [2, 4]]. Elimination gives [[1, 2], [0, 0]]: column 1 has a pivot, '
                      'column 2 is free. Left, the inputs: the null space is the red line through (2, −1); every point on it '
                      'is sent to 0. Right, the outputs: the column space is the blue line through (1, 2); every output lands '
                      'on it. (1, 1) and (3, 0) differ by (2, −1), so both go to (3, 6). Rank 1 + nullity 1 = 2 columns')
    f = Frame(s, 170, 200, 30)
    axes2(f, (-4, 4), (-3, 4))
    f.seg((-4, 2), (4, -2), RED, 3)
    f.dot((2, -1), RED, 5)
    f.label((2, -1), '(2, −1)', 0, 22, 12, RED)
    for p in ((1, 1), (3, 0)):
        f.dot(p, PURPLE, 5)
    f.label((1, 1), '(1, 1)', -6, -8, 12, PURPLE, 'end')
    f.label((3, 0), '(3, 0)', 6, -8, 12, PURPLE, 'start')
    f.seg((1, 1), (3, 0), PURPLE, 1.5, '4 3')
    s.text(170, 30, 'inputs: null space (nullity 1)', 13, RED, 'middle', 'bold')
    g = Frame(s, 470, 280, 30)
    axes2(g, (-1, 6), (-1, 7))
    g.seg((-0.5, -1), (3.5, 7), BLUE, 3)
    g.dot((3, 6), PURPLE, 6)
    g.label((3, 6), '(3, 6)', 10, 4, 12, PURPLE, 'start')
    g.dot((0, 0), RED, 6)
    g.label((0, 0), 'null space lands here', 8, 16, 11, RED, 'start')
    s.text(560, 30, 'outputs: column space (rank 1)', 13, BLUE, 'middle', 'bold')
    arrow(s, 320, 150, 400, 150, GREY, 2)
    s.text(360, 140, 'A', 14, INK, 'middle', 'bold')
    s.text(360, 330, 'rank 1 + nullity 1 = 2 columns', 14, GREEN, 'middle', 'bold')
    s.save('sweep-vs-rank-nullity.svg', OUT)


# ---------------- Linear transformations ----------------

def lt_function():
    A = [[2, 1], [1, 1]]
    assert mv(A, (1, 2)) == (4, 3) and det2(A) == 1
    s = Svg(700, 330, 'A x = b read as a function. A = [[2, 1], [1, 1]] takes the input x = (1, 2) on the left to the output '
                      'b = (4, 3) on the right. The whole square grid of inputs is carried to a slanted grid; straight lines '
                      'stay straight, the origin stays put, and since det A = 1 each grid square keeps area 1')
    f = Frame(s, 60, 270, 80)
    g = Frame(s, 400, 270, 42)
    for k in range(0, 3):
        f.seg((k, 0), (k, 2), LIGHT, 1.5)
        f.seg((0, k), (2, k), LIGHT, 1.5)
        g.seg(mv(A, (k, 0)), mv(A, (k, 2)), '#bfdbfe', 1.5)
        g.seg(mv(A, (0, k)), mv(A, (2, k)), '#bfdbfe', 1.5)
    farrow(f, (0, 0), (1, 2), ORANGE, 3)
    f.label((1, 2), 'x = (1, 2)', 8, -8, 13, ORANGE, 'start')
    farrow(g, (0, 0), (4, 3), GREEN, 3)
    g.label((4, 3), 'b = A x = (4, 3)', 8, -8, 13, GREEN, 'start')
    fpoly(f, [(0, 0), (1, 0), (1, 1), (0, 1)], GREY, 0.2, 1)
    fpoly(g, [mv(A, p) for p in ((0, 0), (1, 0), (1, 1), (0, 1))], BLUE, 0.25, 1)
    s.text(140, 70, 'inputs x', 14, INK, 'middle', 'bold')
    s.text(520, 70, 'outputs A x', 14, INK, 'middle', 'bold')
    arrow(s, 260, 160, 350, 160, GREY, 2)
    s.text(305, 150, 'A', 15, INK, 'middle', 'bold')
    s.text(350, 315, 'shaded square: area 1 in, area |det A| = 1 out', 12, GREY)
    s.save('sweep-lt-function.svg', OUT)


def lt_linearity():
    A = [[2, 1], [1, 1]]
    u, v = (1, 0), (1, 1)
    uv = (2, 1)
    assert mv(A, uv) == (5, 3) and tuple(p + q for p, q in zip(mv(A, u), mv(A, v))) == (5, 3)
    c = (0, 1)

    def T(p):
        return (p[0] + c[0], p[1] + c[1])
    assert T(uv) == (2, 2) and tuple(p + q for p, q in zip(T(u), T(v))) == (2, 3) and T((0, 0)) == (0, 1)
    assert T(u) == (1, 1) and T(v) == (1, 2)
    s = Svg(720, 340, 'Left: A = [[2, 1], [1, 1]] is linear. Combine first, u + v = (1, 0) + (1, 1) = (2, 1), then transform: '
                      '(5, 3). Transform first, A u = (2, 1) and A v = (3, 2), then combine: (5, 3). Same answer. Right: moving '
                      'everything up by c = (0, 1) is not linear. Combine then move: (2, 2). Move then combine: (1, 1) + (1, 2) = '
                      '(2, 3). Different, and the origin moves to (0, 1)')
    f = Frame(s, 60, 290, 44)
    axes2(f, (0, 6), (0, 5))
    farrow(f, (0, 0), mv(A, u), BLUE, 3)
    farrow(f, mv(A, u), (5, 3), ORANGE, 3)
    farrow(f, (0, 0), (5, 3), GREEN, 3)
    f.label(mv(A, u), 'A u = (2, 1)', 6, 18, 12, BLUE, 'start')
    f.label((3.5, 2), 'A v = (3, 2)', -6, -10, 12, ORANGE, 'end')
    f.label((5, 3), 'A(u + v) = (5, 3)', 0, -12, 12, GREEN, 'end')
    s.text(190, 30, 'linear: both ways give (5, 3)', 14, GREEN, 'middle', 'bold')
    g = Frame(s, 420, 290, 44)
    axes2(g, (0, 6), (0, 5))
    farrow(g, (0, 0), T(u), BLUE, 3)
    farrow(g, T(u), (2, 3), ORANGE, 3)
    g.dot((2, 3), RED, 6)
    g.dot((2, 2), GREEN, 6)
    g.label((2, 3), 'T(u) + T(v) = (2, 3)', 10, -6, 12, RED, 'start')
    g.label((2, 2), 'T(u + v) = (2, 2)', 10, 16, 12, GREEN, 'start')
    g.dot((0, 1), PURPLE, 5)
    g.label((0, 1), 'T(0) = (0, 1)', 8, -16, 11, PURPLE, 'start')
    g.label((1, 1), 'T(u) = (1, 1)', 8, 18, 11, BLUE, 'start')
    s.text(560, 30, 'move up by (0, 1): not linear', 14, RED, 'middle', 'bold')
    s.save('sweep-lt-linearity.svg', OUT)


def lt_columns():
    A = [[2, -1], [1, 1]]
    Te1, Te2 = mv(A, (1, 0)), mv(A, (0, 1))
    x = (3, 2)
    assert (Te1, Te2) == ((2, 1), (-1, 1))
    assert mv(A, x) == (3 * Te1[0] + 2 * Te2[0], 3 * Te1[1] + 2 * Te2[1]) == (4, 5)
    s = Svg(720, 350, 'Where the basis goes decides everything. A = [[2, −1], [1, 1]] sends e₁ = (1, 0) to (2, 1), its first '
                      'column, and e₂ = (0, 1) to (−1, 1), its second column. x = (3, 2) is 3 steps of e₁ and 2 of e₂, so A x '
                      'is 3 steps of (2, 1) and 2 of (−1, 1): (6, 3) + (−2, 2) = (4, 5)')
    f = Frame(s, 60, 290, 50)
    axes2(f, (0, 4), (0, 4))
    for k in range(3):
        farrow(f, (k, 0), (k + 1, 0), BLUE, 3)
    for k in range(2):
        farrow(f, (3, k), (3, k + 1), ORANGE, 3)
    f.dot(x, GREEN, 6)
    f.label(x, 'x = (3, 2)', 8, -8, 13, GREEN, 'start')
    f.label((0.5, 0), 'e₁', 0, 18, 12, BLUE)
    f.label((3, 0.5), 'e₂', 10, 4, 12, ORANGE, 'start')
    s.text(160, 40, 'x = 3e₁ + 2e₂', 14, INK, 'middle', 'bold')
    g = Frame(s, 400, 300, 38)
    axes2(g, (-1, 6), (0, 5))
    p = (0, 0)
    for k in range(3):
        q = (p[0] + Te1[0], p[1] + Te1[1])
        farrow(g, p, q, BLUE, 3)
        p = q
    for k in range(2):
        q = (p[0] + Te2[0], p[1] + Te2[1])
        farrow(g, p, q, ORANGE, 3)
        p = q
    assert p == (4, 5)
    g.dot(p, GREEN, 6)
    g.label(p, 'A x = (4, 5)', 8, 4, 13, GREEN, 'start')
    g.label((2, 1), 'A e₁ = (2, 1)', 8, 16, 12, BLUE, 'start')
    g.label((5, 4), 'A e₂ = (−1, 1)', 10, 10, 12, ORANGE, 'start')
    s.text(530, 40, 'A x = 3(2, 1) + 2(−1, 1)', 14, INK, 'middle', 'bold')
    s.text(360, 335, 'columns of A = [[2, −1], [1, 1]] are A e₁ = (2, 1) and A e₂ = (−1, 1)', 12, GREY)
    s.save('sweep-lt-columns.svg', OUT)


def lt_composition():
    R, F = [[0, -1], [1, 0]], [[1, 0], [0, -1]]
    FR, RF = mm(F, R), mm(R, F)
    assert FR == [[0, -1], [-1, 0]] and RF == [[0, 1], [1, 0]] and FR != RF
    assert [r[0] for r in FR] == list(mv(F, [r[0] for r in R]))
    shape = [(0, 0), (0.5, 0), (0.5, 1), (1.2, 1), (1.2, 1.4), (0.5, 1.4), (0.5, 2), (1.5, 2), (1.5, 2.4), (0, 2.4)]
    for p in shape:
        assert mv(FR, p) == mv(F, mv(R, p)) and mv(RF, p) == mv(R, mv(F, p))
    s = Svg(720, 450, 'Composition depends on order. R turns the plane 90° anticlockwise; F reflects it in the x-axis. Top row: '
                      'turn, then reflect, which is the single matrix F R = [[0, −1], [−1, 0]]. Bottom row: reflect, then turn, '
                      'R F = [[0, 1], [1, 0]]. The F-shape ends up in different places, so F R ≠ R F')
    rows = [('turn, then reflect: F R = [[0, −1], [−1, 0]]', [(None, 'start'), (R, 'turn 90°'), (FR, 'then reflect')]),
            ('reflect, then turn: R F = [[0, 1], [1, 0]]', [(None, 'start'), (F, 'reflect'), (RF, 'then turn 90°')])]
    for r, (title, steps) in enumerate(rows):
        y0 = 30 + r * 210
        s.text(360, y0, title, 13, INK, 'middle', 'bold')
        for n, (M, lab) in enumerate(steps):
            ox = 130 + n * 230
            f = Frame(s, ox, y0 + 100, 24)
            f.seg((-2.8, 0), (2.8, 0), LIGHT, 1.2)
            f.seg((0, -2.8), (0, 2.8), LIGHT, 1.2)
            pts = shape if M is None else [mv(M, p) for p in shape]
            fpoly(f, pts, [BLUE, ORANGE, GREEN if r == 0 else PURPLE][n], 0.35, 1.5)
            s.text(ox, y0 + 185, lab, 12, GREY)
            if n < 2:
                arrow(s, ox + 80, y0 + 100, ox + 145, y0 + 100, GREY, 2)
    s.save('sweep-lt-composition.svg', OUT)


# ---------------- Eigenvalues ----------------

def eig_definition():
    A = [[3, 1], [0, 2]]
    vs = [((1, 0), 3), ((1, 1), None), ((0, 1), None), ((-1, 1), 2)]
    for v, lam in vs:
        Av = mv(A, v)
        par = Av[0] * v[1] - Av[1] * v[0] == 0
        assert par == (lam is not None)
        if lam:
            assert Av == (lam * v[0], lam * v[1])
    assert [mv(A, v) for v, _ in vs] == [(3, 0), (4, 2), (1, 2), (-2, 2)]
    s = Svg(700, 330, 'A = [[3, 1], [0, 2]] applied to four vectors. (1, 1) goes to (4, 2) and (0, 1) goes to (1, 2): both '
                      'turn. (1, 0) goes to (3, 0), the same direction stretched 3 times: an eigenvector with λ = 3. (−1, 1) '
                      'goes to (−2, 2), stretched 2 times: an eigenvector with λ = 2')
    f = Frame(s, 250, 270, 55)
    axes2(f, (-3, 5), (-1, 4))
    for v, lam in vs:
        Av = mv(A, v)
        col = GREEN if lam else GREY
        farrow(f, (0, 0), Av, col if lam else '#9ca3af', 2.5)
        farrow(f, (0, 0), v, ORANGE if lam else INK, 3)
    f.label((3, 0), 'A(1, 0) = (3, 0)', 0, 22, 12, GREEN, 'end')
    f.label((-2, 2), 'A(−1, 1) = (−2, 2)', -8, 4, 12, GREEN, 'end')
    f.label((4, 2), 'A(1, 1) = (4, 2): turned', 6, 18, 12, GREY, 'start')
    f.label((1, 2), 'A(0, 1) = (1, 2): turned', -8, -8, 12, GREY, 'end')
    lines_text(s, 520, 230, [('dark: v', INK), ('grey: A v, turned', GREY), ('orange → green:', GREEN),
                             ('same line, eigenvector', GREEN)], 12, 20)
    s.save('sweep-eig-definition.svg', OUT)


def eig_worked():
    A = [[4, 1], [2, 3]]
    tr, d = A[0][0] + A[1][1], det2(A)
    assert (tr, d) == (7, 10) and mv(A, (1, 1)) == (5, 5) and mv(A, (1, -2)) == (2, -4)
    for lam in (5, 2):
        assert lam * lam - tr * lam + d == 0 and det2([[4 - lam, 1], [2, 3 - lam]]) == 0
    assert 5 + 2 == tr and 5 * 2 == d
    s = Svg(720, 380, 'The worked example A = [[4, 1], [2, 3]]. Left: (1, 1) goes to (5, 5), five times as long on the same '
                      'line, so λ = 5; (1, −2) goes to (2, −4), twice as long, so λ = 2. Right: the characteristic polynomial '
                      'λ² − 7λ + 10 crosses zero at λ = 2 and λ = 5; they add to 7, the trace, and multiply to 10, the '
                      'determinant')
    f = Frame(s, 110, 205, 24)
    axes2(f, (-2, 6), (-5, 5))
    f.seg((-2, -2), (5.5, 5.5), LIGHT, 1.5, '5 4')
    f.seg((-1, 2), (2.5, -5), LIGHT, 1.5, '5 4')
    farrow(f, (0, 0), (5, 5), GREEN, 3)
    farrow(f, (0, 0), (1, 1), ORANGE, 4)
    farrow(f, (0, 0), (2, -4), GREEN, 3)
    farrow(f, (0, 0), (1, -2), ORANGE, 4)
    f.label((5, 5), 'A(1, 1) = (5, 5)', -6, -6, 12, GREEN, 'end')
    f.label((2, -4), 'A(1, −2) = (2, −4)', 8, 4, 12, GREEN, 'start')
    s.text(150, 362, 'λ = 5 along (1, 1),  λ = 2 along (1, −2)', 12, INK, 'middle', 'bold')
    pl = Plot(s, 420, 280, 260, 220, (0, 7), (-3, 10))
    pl.axes((0, 2, 5, 7), (0, 10), 'λ', 'λ² − 7λ + 10')
    pl.s.line(pl.X(0), pl.Y(0), pl.X(7), pl.Y(0), GREY, 1)
    pl.curve(lambda L: L * L - 7 * L + 10, BLUE, 0, 7)
    for L in (2, 5):
        pl.dot(L, 0, RED, 6)
    s.text(550, 45, 'roots 2 and 5', 13, RED, 'middle', 'bold')
    s.text(550, 362, '2 + 5 = 7 = trace,   2 × 5 = 10 = det', 12, INK, 'middle', 'bold')
    s.save('sweep-eig-worked.svg', OUT)


def eig_diagonalise():
    A = [[4, 1], [2, 3]]
    P = [[1, 1], [1, -2]]
    D = [[5, 0], [0, 2]]
    Pinv = [[Fr(2, 3), Fr(1, 3)], [Fr(1, 3), Fr(-1, 3)]]
    assert mm(P, Pinv) == [[1, 0], [0, 1]] and mm(mm(P, D), Pinv) == A
    x = (2, -1)
    co = mv(Pinv, x)
    assert co == (1, 1)
    sc = mv(D, co)
    assert sc == (5, 2) and mv(P, sc) == (7, 1) == mv(A, x)
    A3 = mm(A, mm(A, A))
    assert mv(A3, x) == (133, 109) == (125 + 8, 125 - 16)
    s = Svg(740, 360, 'A = P D P⁻¹ as a recipe, for A = [[4, 1], [2, 3]] and x = (2, −1). Step 1, P⁻¹: write x along the '
                      'eigenvectors, x = 1 × (1, 1) + 1 × (1, −2). Step 2, D: stretch each piece by its eigenvalue, 5 × (1, 1) '
                      'and 2 × (1, −2). Step 3, P: add them back, (5, 5) + (2, −4) = (7, 1), which is A x. Powers are easy: '
                      'A³x = 125 × (1, 1) + 8 × (1, −2) = (133, 109)')
    steps = [('1. P⁻¹: split x', [((0, 0), (1, 1), BLUE), ((1, 1), (2, -1), ORANGE)], (2, -1), 'x = 1(1, 1) + 1(1, −2)'),
             ('2. D: stretch each piece', [((0, 0), (5, 5), BLUE), ((0, 0), (2, -4), ORANGE)], None, '5(1, 1) and 2(1, −2)'),
             ('3. P: add back', [((0, 0), (5, 5), BLUE), ((5, 5), (7, 1), ORANGE)], (7, 1), '(5, 5) + (2, −4) = (7, 1)')]
    for n, (title, arrows, dotp, note) in enumerate(steps):
        ox = 45 + n * 240
        f = Frame(s, ox, 180, 22)
        axes2(f, (-1, 8), (-5, 6))
        f.seg((-1, -1), (6, 6), LIGHT, 1.5, '5 4')
        f.seg((-0.5, 1), (2.5, -5), LIGHT, 1.5, '5 4')
        for p, q, c in arrows:
            farrow(f, p, q, c, 3)
        if dotp:
            f.dot(dotp, GREEN, 6)
            if n == 0:
                farrow(f, (0, 0), dotp, GREEN, 2)
                f.label(dotp, 'x', 8, 4, 13, GREEN, 'start')
            else:
                farrow(f, (0, 0), dotp, GREEN, 2)
                f.label(dotp, 'A x', 8, 4, 13, GREEN, 'start')
        s.text(ox + 80, 30, title, 13, INK, 'middle', 'bold')
        s.text(ox + 80, 315, note, 12, INK)
    s.text(370, 345, 'A³x = 5³(1, 1) + 2³(1, −2) = (133, 109): the λ = 5 piece takes over', 13, PURPLE, 'middle', 'bold')
    s.save('sweep-eig-diagonalise.svg', OUT)


# ================= Batch 5: probability and statistics =================

def dotplot(s, pl, data, col, y0=0.0, r=6, gap=0.5):
    seen = {}
    for v in data:
        k = seen.get(v, 0)
        seen[v] = k + 1
        pl.dot(v, y0 + gap * (k + 0.5), col, r)


def st_averages():
    data = [2, 3, 3, 3, 4, 5, 6, 8, 20]
    n = len(data)
    mean = Fr(sum(data), n)
    med = sorted(data)[n // 2]
    mode = max(set(data), key=data.count)
    assert (mean, med, mode) == (6, 4, 3) and sum(x - mean for x in data) == 0
    s = Svg(680, 300, 'Nine values: 2, 3, 3, 3, 4, 5, 6, 8, 20. The mode is 3, the most common value. The median is 4, the '
                      'middle of the sorted list. The mean is 54 / 9 = 6, the balance point: the one big value, 20, pulls it '
                      'to the right of the median, so the data is right-skewed')
    pl = Plot(s, 50, 200, 590, 140, (0, 21), (0, 2.2))
    s.line(pl.X(0), 200, pl.X(21), 200, INK, 1.5)
    for t in (0, 2, 4, 6, 8, 10, 12, 14, 16, 18, 20):
        s.text(pl.X(t), 218, str(t), 11, GREY)
    dotplot(s, pl, data, BLUE, 0, 8, 0.45)
    for v, lab, col, dy in ((3, 'mode 3', ORANGE, 0), (4, 'median 4', PURPLE, 18), (6, 'mean 6', GREEN, 36)):
        s.line(pl.X(v), 200, pl.X(v), 70 + dy, col, 2, '5 3')
        s.text(pl.X(v) + 4, 66 + dy, lab, 13, col, 'start', 'bold')
    tri = pl.X(6)
    s.path(f'M {tri:.1f} 202 L {tri - 12:.1f} 224 L {tri + 12:.1f} 224 Z', GREEN, 1.5, GREEN)
    s.text(340, 255, 'the mean is the balance point: deviations −4, −3, −3, −3, −2, −1, 0, 2, 14 add to 0', 12, INK)
    s.text(340, 280, 'one large value drags the mean above the median: right skew', 12, GREY)
    s.save('sweep-stat-averages.svg', OUT)


def st_grouped():
    classes = [(0, 10, 4), (10, 20, 6), (20, 40, 8), (40, 60, 2)]
    mids = [(a + b) / 2 for a, b, _ in classes]
    dens = [f / (b - a) for a, b, f in classes]
    est = sum(m * f for m, (_, _, f) in zip(mids, classes)) / sum(f for *_, f in classes)
    assert mids == [5, 15, 30, 50] and dens == [0.4, 0.6, 0.4, 0.1] and est == 22.5
    s = Svg(720, 330, 'Grouped data with unequal classes: 0–10 has 4 values, 10–20 has 6, 20–40 has 8, 40–60 has 2. Left: '
                      'bar height = frequency makes 20–40 look the most common, only because it is twice as wide. Right: '
                      'height = frequency ÷ width (0.4, 0.6, 0.4, 0.1), so area = frequency. Each class is placed at its '
                      'midpoint (5, 15, 30, 50) to estimate the mean: (5×4 + 15×6 + 30×8 + 50×2) / 20 = 22.5')
    for n, (title, hs, yr, col, yl) in enumerate([('wrong: height = frequency', [f for *_, f in classes], 9, RED, 'frequency'),
                                                  ('right: height = frequency density', dens, 0.7, GREEN, 'density')]):
        ox = 50 + n * 355
        pl = Plot(s, ox, 250, 290, 170, (0, 60), (0, yr))
        pl.axes((0, 10, 20, 40, 60), (), '', yl)
        for (a, b, f), h in zip(classes, hs):
            s.rect(pl.X(a), pl.Y(h), pl.X(b) - pl.X(a), pl.Y(0) - pl.Y(h), col, stroke=col, opacity=0.25, width=1.5)
            s.text((pl.X(a) + pl.X(b)) / 2, pl.Y(h) - 6, fmt(h) if isinstance(h, int) else f'{h:g}', 12, INK, 'middle', 'bold')
        s.text(ox + 145, 50, title, 13, col, 'middle', 'bold')
        if n == 1:
            for m in mids:
                pl.dot(m, 0, BLUE, 4)
            s.line(pl.X(22.5), 250, pl.X(22.5), 75, PURPLE, 2, '5 3')
            s.text(pl.X(22.5) + 4, 72, 'mean ≈ 22.5', 12, PURPLE, 'start', 'bold')
    s.text(360, 305, 'blue dots: class midpoints 5, 15, 30, 50;  (5×4 + 15×6 + 30×8 + 50×2) / 20 = 450 / 20 = 22.5', 12, INK)
    s.save('sweep-stat-grouped.svg', OUT)


def st_squares():
    data = [2, 4, 4, 5, 10]
    m = sum(data) / len(data)
    dev = [x - m for x in data]
    sq = [d * d for d in dev]
    assert m == 5 and dev == [-3, -1, -1, 0, 5] and sum(dev) == 0 and sum(sq) == 36 and sum(sq) / 4 == 9
    s = Svg(720, 330, 'Variance as real squares, for 2, 4, 4, 5, 10 with mean 5. The deviations −3, −1, −1, 0, 5 add to 0. '
                      'Squaring them draws a square on each: areas 9, 1, 1, 0 and 25, total 36. Divide by n − 1 = 4: the '
                      'variance is 9, and the standard deviation is √9 = 3')
    k = 34
    ox, oy = 40, 270
    s.line(ox, oy, ox + 11 * k, oy, INK, 1.5)
    for t in range(0, 12, 1):
        s.text(ox + t * k, oy + 18, str(t), 11, GREY)
    s.line(ox + 5 * k, oy + 4, ox + 5 * k, 70, GREEN, 2, '5 3')
    s.text(ox + 5 * k + 4, 66, 'mean 5', 12, GREEN, 'start', 'bold')
    stack = {-1: 0, 1: 0}
    for x, d in zip(data, dev):
        if d == 0:
            continue
        sd_ = -1 if d < 0 else 1
        h = stack[sd_]
        side = abs(d) * k
        x0 = ox + min(x, m) * k
        col = ORANGE if d < 0 else PURPLE
        s.rect(x0, oy - side - h, side, side, col, stroke=col, opacity=0.22, width=1.5)
        s.text(x0 + side / 2, oy - side / 2 - h + 5, f'{d * d:g}', 13, INK, 'middle', 'bold')
        if h:
            s.line(ox + x * k, oy, ox + x * k, oy - h, col, 1.2, '3 3')
        stack[sd_] = h + side
    for x in data:
        s.circle(ox + x * k, oy, 6, BLUE)
    lines_text(s, 460, 80, [('deviations: −3, −1, −1, 0, 5', INK), ('they add to 0', GREY),
                            ('squares: 9 + 1 + 1 + 0 + 25 = 36', ORANGE), ('s² = 36 / (5 − 1) = 9', PURPLE),
                            ('s = √9 = 3', GREEN)], 13, 30)
    s.save('sweep-stat-squares.svg', OUT)


def st_ss_curve():
    data = [2, 4, 4, 5, 10]

    def ss(c):
        return sum((x - c) ** 2 for x in data)
    assert ss(5) == 36 and ss(6) == 41 and ss(4) == 41 and all(ss(c) >= 36 for c in [i / 10 for i in range(0, 101)])
    assert all(abs(ss(c) - (36 + 5 * (c - 5) ** 2)) < 1e-9 for c in (0, 2.5, 7.3))
    s = Svg(640, 320, 'Why dividing by n undershoots. The sum of squared distances from 2, 4, 4, 5, 10 to a centre c is '
                      '36 + 5(c − 5)². It is smallest, 36, exactly at the sample mean 5. Measured from any other centre, '
                      'such as a true mean of 6, it is bigger: 41. So squares taken about the sample mean always come out '
                      'too small')
    pl = Plot(s, 70, 270, 500, 210, (2, 8), (30, 85))
    pl.axes((2, 3, 4, 5, 6, 7, 8), (36, 41, 50, 60, 70, 80), 'centre c', 'sum of (x − c)²')
    pl.curve(lambda c: 36 + 5 * (c - 5) ** 2, BLUE, 2, 8)
    pl.dot(5, 36, GREEN, 6)
    pl.dot(6, 41, RED, 6)
    s.text(pl.X(5), pl.Y(36) + 22, 'sample mean 5: 36', 12, GREEN, 'middle', 'bold')
    s.text(pl.X(6) + 8, pl.Y(41) - 4, 'a true mean of 6: 41', 12, RED, 'start', 'bold')
    s.save('sweep-stat-ss-curve.svg', OUT)


def pr_die(s, x0, y0, sel, col, c=44):
    for i in range(6):
        on = (i + 1) in sel
        s.rect(x0 + i * c, y0, c - 6, c - 6, col if on else '#ffffff', stroke=GREY, opacity=0.3 if on else 1, width=1.5)
        s.text(x0 + i * c + (c - 6) / 2, y0 + (c - 6) / 2 + 6, str(i + 1), 16, INK, 'middle', 'bold' if on else 'normal')


def pr_sample_space():
    S = set(range(1, 7))
    even, big = {2, 4, 6}, {5, 6}
    assert Fr(len(even), len(S)) == Fr(1, 2) and Fr(len(big), len(S)) == Fr(1, 3) and S - even == {1, 3, 5}
    s = Svg(640, 270, 'One die, six equally likely outcomes. The event "even" is {2, 4, 6}: 3 of the 6 outcomes, so P = 3/6 = '
                      '1/2. The event "5 or more" is {5, 6}: P = 2/6 = 1/3. Its complement "4 or less" has 4 of 6, '
                      '1 − 1/3 = 2/3')
    rows = [('sample space S', S, GREY, '6 outcomes'), ('even = {2, 4, 6}', even, BLUE, 'P = 3/6 = 1/2'),
            ('5 or more = {5, 6}', big, ORANGE, 'P = 2/6 = 1/3')]
    for r, (lab, sel, col, p) in enumerate(rows):
        y0 = 30 + r * 75
        s.text(20, y0 + 25, lab, 13, col if r else INK, 'start', 'bold')
        pr_die(s, 190, y0, sel if r else set(), col)
        s.text(470, y0 + 25, p, 14, col if r else GREY, 'start', 'bold')
    s.text(320, 255, 'P(A) = outcomes in A ÷ outcomes in S, when every outcome is equally likely', 12, GREY)
    s.save('sweep-prob-sample-space.svg', OUT)


def pr_addition():
    A, B = {2, 4, 6}, {5, 6}
    assert A | B == {2, 4, 5, 6} and A & B == {6}
    assert Fr(3, 6) + Fr(2, 6) - Fr(1, 6) == Fr(len(A | B), 6) == Fr(2, 3)
    s = Svg(640, 300, 'The addition rule on one die. A = even = {2, 4, 6} and B = 5 or more = {5, 6} overlap in {6}. Adding '
                      'P(A) = 3/6 and P(B) = 2/6 counts 6 twice, so take the overlap off once: 3/6 + 2/6 − 1/6 = 4/6. '
                      'Check by counting A or B = {2, 4, 5, 6}: 4 of 6')
    ellipse(s, 230, 140, 140, 85, BLUE, 2.5, fill=BLUE, op=0.10)
    ellipse(s, 380, 140, 110, 75, ORANGE, 2.5, fill=ORANGE, op=0.10)
    for x, y, t in ((160, 110, '2'), (180, 175, '4'), (315, 145, '6'), (420, 140, '5'), (560, 80, '1'), (585, 150, '3')):
        s.text(x, y, t, 22, INK, 'middle', 'bold')
    s.text(150, 50, 'A: even', 14, BLUE, 'middle', 'bold')
    s.text(430, 55, 'B: 5 or more', 14, ORANGE, 'middle', 'bold')
    s.text(315, 175, 'A ∩ B', 11, PURPLE, 'middle', 'bold')
    s.rect(20, 30, 600, 210, 'none', stroke=GREY, width=1.5)
    s.text(575, 225, 'S', 14, GREY, 'middle', 'bold')
    s.text(320, 272, 'P(A ∪ B) = 3/6 + 2/6 − 1/6 = 4/6:  the 6 was counted twice', 14, INK, 'middle', 'bold')
    s.save('sweep-prob-addition.svg', OUT)


def pr_conditional():
    A, B = {2, 4, 6}, {5, 6}
    pBA, pAB = Fr(len(A & B), len(A)), Fr(len(A & B), len(B))
    assert pBA == Fr(1, 3) and pAB == Fr(1, 2)
    assert Fr(1, 2) * pBA == Fr(1, 6) == Fr(len(A & B), 6)
    assert pBA * Fr(1, 2) / Fr(1, 3) == pAB
    s = Svg(700, 320, 'Conditioning shrinks the world. Given A (even), only 2, 4, 6 are left, and one of them, 6, is in B: '
                      'P(B | A) = 1/3. Given B (5 or more), only 5 and 6 are left, and one of them is even: P(A | B) = 1/2. The '
                      'two are different numbers. Bayes turns one into the other: (1/3 × 1/2) / (1/3) = 1/2')
    s.text(30, 40, 'given A = even: the world is {2, 4, 6}', 13, BLUE, 'start', 'bold')
    pr_die(s, 30, 55, {6}, ORANGE)
    for i in (0, 2, 4):
        s.rect(30 + i * 44, 55, 38, 38, '#ffffff', stroke=LIGHT, opacity=0.75)
        s.text(30 + i * 44 + 19, 80, str(i + 1), 16, LIGHT, 'middle')
    s.text(330, 80, 'P(B | A) = 1 of 3 = 1/3', 14, ORANGE, 'start', 'bold')
    s.text(30, 140, 'given B = 5 or more: the world is {5, 6}', 13, ORANGE, 'start', 'bold')
    pr_die(s, 30, 155, {6}, BLUE)
    for i in (0, 1, 2, 3):
        s.rect(30 + i * 44, 155, 38, 38, '#ffffff', stroke=LIGHT, opacity=0.75)
        s.text(30 + i * 44 + 19, 180, str(i + 1), 16, LIGHT, 'middle')
    s.text(330, 180, 'P(A | B) = 1 of 2 = 1/2', 14, BLUE, 'start', 'bold')
    s.text(30, 240, 'multiplication: P(A ∩ B) = P(A) P(B | A) = 1/2 × 1/3 = 1/6  (just the 6)', 13, INK, 'start', 'bold')
    s.text(30, 270, 'Bayes: P(A | B) = P(B | A) P(A) / P(B) = (1/3 × 1/2) / (1/3) = 1/2', 13, PURPLE, 'start', 'bold')
    s.text(30, 300, 'faded faces: ruled out by what you were told', 11, GREY, 'start')
    s.save('sweep-prob-conditional.svg', OUT)


def pr_screening():
    N, ill = 100_000, 100
    tp, healthy = 99, N - ill
    fp = healthy // 100
    assert healthy == 99_900 and fp == 999 and tp + fp == 1098 and round(100 * tp / (tp + fp), 1) == 9.0
    s = Svg(720, 330, 'Counting 100,000 people for a test that is 99% accurate on a disease 1 in 1,000 people have. 100 are '
                      'ill and the test catches 99. 99,900 are healthy and 1% of them, 999, test positive anyway. Of the 1,098 '
                      'positives only 99 are ill: 9.0%. The bar below is drawn to scale')
    box(s, 280, 20, 160, 44, '100,000 people', GREY)
    box(s, 60, 110, 180, 44, '100 ill', RED, sub='1 in 1,000')
    box(s, 480, 110, 180, 44, '99,900 healthy', BLUE)
    s.line(330, 64, 150, 110, GREY, 1.5)
    s.line(390, 64, 570, 110, GREY, 1.5)
    box(s, 40, 195, 110, 40, '99 positive', RED, 12)
    box(s, 160, 195, 90, 40, '1 negative', GREY, 12)
    box(s, 440, 195, 110, 40, '999 positive', ORANGE, 12)
    box(s, 560, 195, 140, 40, '98,901 negative', GREY, 12)
    for a, b in ((150, 95), (150, 205), (570, 495), (570, 630)):
        s.line(a, 154, b, 195, GREY, 1.5)
    w = 600
    x0 = 60
    s.text(x0, 268, 'all 1,098 positives:', 12, INK, 'start', 'bold')
    s.rect(x0, 278, w * 99 / 1098, 24, RED, opacity=0.8)
    s.rect(x0 + w * 99 / 1098, 278, w * 999 / 1098, 24, ORANGE, opacity=0.5)
    s.text(x0 + 4, 316, '99 ill = 9.0%', 12, RED, 'start', 'bold')
    s.text(x0 + w, 316, '999 healthy = 91.0%', 12, ORANGE, 'end', 'bold')
    s.save('sweep-prob-screening.svg', OUT)


def dist_expectation():
    X = {k: Fr(1, 6) for k in range(1, 7)}
    EX = sum(k * p for k, p in X.items())
    EX2 = sum(k * k * p for k, p in X.items())
    VX = EX2 - EX ** 2
    assert EX == Fr(7, 2) and EX2 == Fr(91, 6) and VX == Fr(35, 12)
    S = {}
    for a in range(1, 7):
        for b in range(1, 7):
            S[a + b] = S.get(a + b, 0) + Fr(1, 36)
    ES = sum(k * p for k, p in S.items())
    VS = sum(k * k * p for k, p in S.items()) - ES ** 2
    assert ES == 7 and VS == 2 * VX == Fr(35, 6)
    D = {2 * k: Fr(1, 6) for k in range(1, 7)}
    ED = sum(k * p for k, p in D.items())
    VD = sum(k * k * p for k, p in D.items()) - ED ** 2
    assert ED == 7 and VD == 4 * VX == Fr(35, 3)
    s = Svg(740, 320, 'Expectation adds, variance adds only when independent. Left: one die X, mean 3.5, variance 91/6 − 3.5² '
                      '= 35/12 ≈ 2.92. Middle: two separate dice X + Y, mean 3.5 + 3.5 = 7 and variance 2.92 + 2.92 = 5.83. '
                      'Right: one die counted twice, X + X: mean still 7, but variance 11.67, four times one die, because the '
                      'two parts are not independent')
    panels = [('one die X', X, (0, 13), 'E = 3.5,  Var = 2.92'), ('two dice X + Y', S, (0, 13), 'E = 7,  Var = 5.83'),
              ('one die doubled X + X', D, (0, 13), 'E = 7,  Var = 11.67')]
    for n, (title, dist, xr, note) in enumerate(panels):
        ox = 30 + n * 240
        pl = Plot(s, ox, 240, 210, 160, xr, (0, 0.2))
        pl.axes((0, 2, 4, 6, 8, 10, 12), ())
        for k, p in dist.items():
            s.rect(pl.X(k) - 5, pl.Y(float(p)), 10, pl.Y(0) - pl.Y(float(p)), [BLUE, GREEN, PURPLE][n], opacity=0.7)
        mu = float(sum(k * p for k, p in dist.items()))
        tx = pl.X(mu)
        s.path(f'M {tx:.1f} 243 L {tx - 9:.1f} 258 L {tx + 9:.1f} 258 Z', RED, 1.5, RED)
        s.text(ox + 105, 40, title, 13, INK, 'middle', 'bold')
        s.text(ox + 105, 290, note, 12, [BLUE, GREEN, PURPLE][n], 'middle', 'bold')
    s.text(370, 312, 'red triangle: the mean, the balance point', 11, GREY)
    s.save('sweep-dist-expectation.svg', OUT)


def norm_cdf(z):
    return 0.5 * (1 + math.erf(z / math.sqrt(2)))


def dist_normal():
    bands = [round(100 * (norm_cdf(k) - norm_cdf(-k)), 1) for k in (1, 2, 3)]
    assert bands == [68.3, 95.4, 99.7]
    mu, sd, x = 170, 10, 185
    z = (x - mu) / sd
    assert z == 1.5 and round(100 * norm_cdf(z), 1) == 93.3
    s = Svg(720, 400, 'The 68–95–99.7 rule and z, for heights with mean 170 cm and standard deviation 10 cm. Within 160–180 '
                      '(1 sd) lies 68.3%, within 150–190 (2 sd) 95.4%, within 140–200 (3 sd) 99.7%. A height of 185 cm has '
                      'z = (185 − 170) / 10 = 1.5: 1.5 standard deviations above the mean, taller than 93.3% of people')
    pl = Plot(s, 50, 250, 620, 190, (-3.6, 3.6), (0, 0.45))

    def phi(t):
        return math.exp(-t * t / 2) / math.sqrt(2 * math.pi)
    for k, col, op in ((3, PURPLE, 0.10), (2, BLUE, 0.14), (1, GREEN, 0.22)):
        pts = [(-k + 2 * k * i / 100) for i in range(101)]
        d = f'M {pl.X(-k):.1f} {pl.Y(0):.1f} ' + ' '.join(f'L {pl.X(t):.1f} {pl.Y(phi(t)):.1f}' for t in pts) + \
            f' L {pl.X(k):.1f} {pl.Y(0):.1f} Z'
        s.add(f'<path d="{d}" fill="{col}" fill-opacity="{op}" stroke="none"/>')
    pl.curve(phi, INK, -3.6, 3.6)
    s.line(pl.X(-3.6), 250, pl.X(3.6), 250, INK, 1.5)
    for t in range(-3, 4):
        s.text(pl.X(t), 268, f'{170 + 10 * t}', 11, INK)
        s.text(pl.X(t), 286, f'z = {t}'.replace('-', '−'), 11, GREY)
    for k, col, y, txt in ((1, GREEN, 305, '±1 sd: 68.3%'), (2, BLUE, 325, '±2 sd: 95.4%'),
                           (3, PURPLE, 345, '±3 sd: 99.7%')):
        s.line(pl.X(-k), y, pl.X(k), y, col, 2.5)
        for e in (-k, k):
            s.line(pl.X(e), y - 5, pl.X(e), y + 5, col, 2.5)
        s.text(pl.X(k) + 8, y + 4, txt, 12, col, 'start', 'bold')
    s.line(pl.X(1.5), 250, pl.X(1.5), pl.Y(phi(1.5)) - 30, RED, 2)
    s.text(pl.X(1.5) + 6, pl.Y(phi(1.5)) - 34, '185 cm: z = 1.5', 12, RED, 'start', 'bold')
    s.text(360, 385, 'z = (x − 170) / 10 counts standard deviations from the mean', 12, INK, 'middle', 'bold')
    s.save('sweep-dist-normal.svg', OUT)


def inf_intervals():
    import random
    rng = random.Random(7)
    mu, sd, n, k = 50, 10, 25, 20
    half = 1.96 * sd / math.sqrt(n)
    assert round(half, 2) == 3.92
    ivs = []
    for _ in range(k):
        xb = sum(rng.gauss(mu, sd) for _ in range(n)) / n
        ivs.append((xb - half, xb + half))
    hits = sum(a <= mu <= b for a, b in ivs)
    assert hits == 19, hits
    s = Svg(720, 380, 'Twenty 95% confidence intervals, each from its own sample of 25 values drawn from a population with '
                      'true mean 50 and standard deviation 10. Each interval is x̄ ± 1.96 × 10 / √25 = x̄ ± 3.92. 19 of the 20 '
                      'cross the true mean (green); 1 misses it (red). The 95% is about how often the method catches the truth, '
                      'not about any single interval')
    pl = Plot(s, 40, 330, 520, 290, (40, 60), (0, k + 1))
    assert all(40 < a and b < 60 for a, b in ivs)
    pl.axes((40, 44, 48, 50, 52, 56, 60), (), 'value')
    s.line(pl.X(mu), 335, pl.X(mu), 30, INK, 2, '6 4')
    s.text(pl.X(mu), 25, 'true mean 50', 12, INK, 'middle', 'bold')
    for i, (a, b) in enumerate(ivs):
        col = GREEN if a <= mu <= b else RED
        y = pl.Y(i + 1)
        s.line(pl.X(a), y, pl.X(b), y, col, 3)
        s.circle((pl.X(a) + pl.X(b)) / 2, y, 4, col)
    s.text(705, 120, '19 of 20', 15, GREEN, 'end', 'bold')
    s.text(705, 142, 'catch 50', 12, GREEN, 'end')
    s.text(705, 180, '1 misses', 15, RED, 'end', 'bold')
    s.text(705, 230, 'each: x̄ ± 3.92', 12, GREY, 'end')
    s.save('sweep-inf-intervals.svg', OUT)


def mk_weather():
    P = [[Fr(9, 10), Fr(1, 2)], [Fr(1, 10), Fr(1, 2)]]
    pi = (Fr(5, 6), Fr(1, 6))
    assert mv(P, pi) == pi
    tr, dt = P[0][0] + P[1][1], det2(P)
    assert (tr, dt) == (Fr(7, 5), Fr(2, 5))      # eigenvalues 1 and 0.4
    runs = []
    for start in ((1, 0), (0, 1)):
        x, seq = start, []
        for _ in range(11):
            seq.append(float(x[0]))
            x = mv(P, x)
        runs.append(seq)
    assert [round(v, 3) for v in runs[0][:3]] == [1, 0.9, 0.86] and [round(v, 3) for v in runs[1][:3]] == [0, 0.5, 0.7]
    assert abs(runs[0][10] - 5 / 6) < 1e-3 and abs(runs[1][10] - 5 / 6) < 1e-3
    s = Svg(720, 320, 'A two-state weather chain. Sunny stays sunny with probability 0.9 and turns rainy with 0.1; rainy turns '
                      'sunny with 0.5 and stays rainy with 0.5. Right: the chance of sunny, day by day, from a sunny start '
                      '(1, 0.9, 0.86, …) and a rainy start (0, 0.5, 0.7, …). Both settle at the steady state 5/6 ≈ 0.833: the '
                      'chain forgets where it started. The gap shrinks by 0.4, the second eigenvalue, each day')
    s.circle(90, 150, 42, ORANGE)
    s.circle(250, 150, 42, BLUE)
    s.text(90, 156, 'sunny', 14, '#ffffff', 'middle', 'bold')
    s.text(250, 156, 'rainy', 14, '#ffffff', 'middle', 'bold')
    s.path('M 125 128 Q 170 95 215 128', INK, 2)
    arrow(s, 205, 121, 216, 129, INK, 2)
    s.text(170, 98, '0.1', 13, INK, 'middle', 'bold')
    s.path('M 215 172 Q 170 205 125 172', INK, 2)
    arrow(s, 135, 179, 124, 171, INK, 2)
    s.text(170, 214, '0.5', 13, INK, 'middle', 'bold')
    s.path('M 70 113 Q 90 55 110 113', INK, 2)
    s.text(90, 66, '0.9', 13, INK, 'middle', 'bold')
    s.path('M 230 113 Q 250 55 270 113', INK, 2)
    s.text(250, 66, '0.5', 13, INK, 'middle', 'bold')
    pl = Plot(s, 360, 260, 320, 200, (0, 10), (0, 1))
    pl.axes((0, 2, 4, 6, 8, 10), (0, 0.5, 1), 'day', 'P(sunny)')
    s.line(pl.X(0), pl.Y(5 / 6), pl.X(10), pl.Y(5 / 6), GREEN, 1.5, '5 4')
    s.text(pl.X(10), pl.Y(5 / 6) - 6, '5/6 ≈ 0.833', 12, GREEN, 'end', 'bold')
    for seq, col in zip(runs, (ORANGE, BLUE)):
        s.path('M ' + ' L '.join(f'{pl.X(i):.1f} {pl.Y(v):.1f}' for i, v in enumerate(seq)), col, 2.5)
        for i, v in enumerate(seq):
            pl.dot(i, v, col, 3.5)
    s.save('sweep-markov-weather.svg', OUT)


def mk_walks():
    import random
    rng = random.Random(3)
    N, M = 100, 4000
    finals = []
    for _ in range(M):
        x = 0
        for _ in range(N):
            x += 1 if rng.random() < 0.5 else -1
        finals.append(x)
    mean_abs = sum(abs(v) for v in finals) / M
    mean = sum(finals) / M
    var = sum(v * v for v in finals) / M
    theory = math.sqrt(2 * N / math.pi)
    assert round(theory, 2) == 7.98 and abs(mean_abs - theory) < 0.25 and abs(mean) < 0.5 and abs(var - N) < 6
    assert (round(mean_abs, 2), round(mean, 2), round(var, 1)) == (7.94, -0.1, 99.5), (mean_abs, mean, var)
    rng = random.Random(11)
    paths = []
    for _ in range(6):
        x, p = 0, [0]
        for _ in range(N):
            x += 1 if rng.random() < 0.5 else -1
            p.append(x)
        paths.append(p)
    s = Svg(700, 340, 'Six random walks of 100 steps, each step +1 or −1 with equal chance. They wander away from 0 even '
                      'though the average position stays 0. The dashed curves are ±√n, one standard deviation. Over 4,000 '
                      'simulated walks, after 100 steps: average position −0.10 (theory 0), variance 99.5 (theory 100), '
                      'average distance from 0 of 7.94 (theory √(200/π) = 7.98)')
    pl = Plot(s, 60, 290, 440, 250, (0, 100), (-25, 25))
    pl.axes((0, 25, 50, 75, 100), (-20, -10, 0, 10, 20), 'step n', 'position')
    s.line(pl.X(0), pl.Y(0), pl.X(100), pl.Y(0), GREY, 1)
    cols = [BLUE, ORANGE, GREEN, PURPLE, RED, '#0891b2']
    for p, c in zip(paths, cols):
        s.path('M ' + ' L '.join(f'{pl.X(i):.1f} {pl.Y(v):.1f}' for i, v in enumerate(p)), c, 1.6)
    for sg in (1, -1):
        s.path('M ' + ' L '.join(f'{pl.X(i):.1f} {pl.Y(sg * math.sqrt(i)):.1f}' for i in range(101)), INK, 2, dash='6 4')
    s.text(pl.X(100) + 4, pl.Y(10) + 4, '+√n', 12, INK, 'start', 'bold')
    s.text(pl.X(100) + 4, pl.Y(-10) + 4, '−√n', 12, INK, 'start', 'bold')
    lines_text(s, 560, 90, [('4,000 walks, n = 100', GREY), ('mean −0.10  (0)', INK), ('variance 99.5  (100)', INK),
                            ('mean |X| 7.94  (7.98)', GREEN)], 12, 26)
    s.text(560, 205, '(theory in brackets)', 11, GREY, 'start')
    s.save('sweep-markov-walks.svg', OUT)


def mk_queue():
    pts = {0.5: 1, 0.8: 4, 0.9: 9, 0.95: 19, 0.99: 99}
    for r, L in pts.items():
        assert abs(r / (1 - r) - L) < 1e-9
    assert abs(1 / (10 - 9) - 1) < 1e-12 and abs(1 / (10 - 9.9) - 10) < 1e-9
    s = Svg(680, 340, 'An M/M/1 queue: average number in the system L = ρ / (1 − ρ) against utilisation ρ. It stays small up '
                      'to about 0.7, then shoots up: 1 at ρ = 0.5, 4 at 0.8, 9 at 0.9, 19 at 0.95 and 99 at 0.99. Going from '
                      '90% to 99% busy multiplies the queue by 11')
    pl = Plot(s, 70, 290, 540, 240, (0, 1), (0, 100))
    pl.axes((0, 0.2, 0.4, 0.6, 0.8, 0.9, 1), (0, 20, 40, 60, 80, 100), 'utilisation ρ', 'L, average number in system')
    pl.curve(lambda r: r / (1 - r), BLUE, 0, 0.99, 400)
    s.rect(pl.X(0.6), pl.Y(100), pl.X(0.7) - pl.X(0.6), pl.Y(0) - pl.Y(100), GREEN, opacity=0.10)
    s.text(pl.X(0.65), pl.Y(92), 'run here', 11, GREEN, 'middle', 'bold')
    for r, L in pts.items():
        pl.dot(r, L, RED, 5)
        s.text(pl.X(r) - 8, pl.Y(L) - 6, f'{L}', 12, RED, 'end', 'bold')
    s.save('sweep-markov-queue.svg', OUT)


# ================= Batch 6a: calculus 1 =================

def hole(pl, x, y, col, r=5):
    pl.s.add(f'<circle cx="{pl.X(x):.1f}" cy="{pl.Y(y):.1f}" r="{r}" fill="#ffffff" stroke="{col}" stroke-width="2"/>')


def segcurve(pl, f, a, b, col, w=2.5, n=200):
    pl.curve(f, col, a, b, n, w)


def frame_axes(pl, xt=(), yt=(), xl='', yl=''):
    """Axes through the origin instead of along the bottom-left edge."""
    s = pl.s
    s.line(pl.X(pl.xr[0]), pl.Y(0), pl.X(pl.xr[1]), pl.Y(0), INK, 1.3)
    s.line(pl.X(0), pl.Y(pl.yr[0]), pl.X(0), pl.Y(pl.yr[1]), INK, 1.3)
    for t in xt:
        s.line(pl.X(t), pl.Y(0) - 3, pl.X(t), pl.Y(0) + 3)
        s.text(pl.X(t), pl.Y(0) + 15, fmt(t), 10, GREY)
    for t in yt:
        s.line(pl.X(0) - 3, pl.Y(t), pl.X(0) + 3, pl.Y(t))
        s.text(pl.X(0) - 6, pl.Y(t) + 4, fmt(t), 10, GREY, 'end')
    if xl:
        s.text(pl.X(pl.xr[1]), pl.Y(0) - 6, xl, 11, GREY, 'end')
    if yl:
        s.text(pl.X(0) + 6, pl.Y(pl.yr[1]) + 10, yl, 11, GREY, 'start')


def calc_ftc():
    def f(t):
        return 1 + 0.3 * t * t

    def A(x):
        return x + 0.1 * x ** 3
    x, h = 2, 0.4
    assert abs((A(x + 1e-6) - A(x)) / 1e-6 - f(x)) < 1e-5
    rates = [(A(x + hh) - A(x)) / hh for hh in (0.4, 0.1, 0.01)]
    assert [round(r, 3) for r in rates] == [2.456, 2.261, 2.206] and f(2) == 2.2
    s = Svg(720, 340, 'The Fundamental Theorem in one picture, for f(t) = 1 + 0.3t². The area from 0 up to x = 2 is shaded '
                      'blue. Moving x on by h = 0.4 adds a thin orange strip about f(2) = 2.2 tall and h wide. So the area '
                      'grows at a rate close to f(2): the strip area divided by h is 2.456 for h = 0.4, 2.261 for h = 0.1, '
                      '2.206 for h = 0.01, closing in on 2.2')
    pl = Plot(s, 60, 280, 400, 230, (0, 3.2), (0, 4.4))
    pl.axes((0, 1, 2, 2.4, 3), (0, 1, 2, 2.2, 3, 4), 't', 'f(t)')

    def region(a, b, col, op):
        pts = [a + (b - a) * i / 60 for i in range(61)]
        d = f'M {pl.X(a):.1f} {pl.Y(0):.1f} ' + ' '.join(f'L {pl.X(t):.1f} {pl.Y(f(t)):.1f}' for t in pts) + \
            f' L {pl.X(b):.1f} {pl.Y(0):.1f} Z'
        s.add(f'<path d="{d}" fill="{col}" fill-opacity="{op}" stroke="none"/>')
    region(0, 2, BLUE, 0.22)
    region(2, 2.4, ORANGE, 0.55)
    pl.curve(f, INK, 0, 3.2)
    s.line(pl.X(2), pl.Y(f(2)), pl.X(0), pl.Y(f(2)), GREY, 1, '4 3')
    s.text(pl.X(1), pl.Y(0.6), 'area A(2)', 13, BLUE, 'middle', 'bold')
    s.text(pl.X(2.2), pl.Y(f(2.4)) - 10, 'strip', 12, ORANGE, 'middle', 'bold')
    lines_text(s, 490, 70, [('strip ≈ f(2) × h', ORANGE), ('so (strip area) ÷ h → f(2)', INK), ('', INK),
                            ('h = 0.4:   2.456', GREY), ('h = 0.1:   2.261', GREY), ('h = 0.01: 2.206', GREY),
                            ('f(2) = 2.2', GREEN)], 13, 26)
    s.save('sweep-calc-ftc.svg', OUT)


def calc_closing_in():
    def f(x):
        return math.sin(x) / x
    assert round(f(0.5), 4) == 0.9589 and round(f(0.1), 5) == 0.99833 and round(f(0.01), 6) == 0.999983
    s = Svg(700, 330, 'Closing in on a limit, for f(x) = sin x / x near x = 0. At x = 0 it is 0/0, undefined: an open '
                      'circle. As x gets close to 0 from either side, f(x) gets close to 1: f(0.5) = 0.9589, f(0.1) = 0.99833, '
                      'f(0.01) = 0.999983. So the limit as x → 0 is 1, though f(0) does not exist')
    pl = Plot(s, 60, 280, 400, 230, (-4, 4), (0, 1.2))
    frame_axes(pl, (-4, -2, 2, 4), (0.5, 1), 'x', 'f(x)')
    pl.curve(f, BLUE, -4, -0.001)
    pl.curve(f, BLUE, 0.001, 4)
    for xx in (-0.5, 0.5):
        pl.dot(xx, f(xx), ORANGE, 4)
    s.line(pl.X(-4), pl.Y(1), pl.X(4), pl.Y(1), GREEN, 1.2, '5 4')
    hole(pl, 0, 1, BLUE)
    s.text(pl.X(0) + 10, pl.Y(1) - 10, 'hole at x = 0', 12, BLUE, 'start', 'bold')
    lines_text(s, 490, 80, [('x', GREY), ('0.5', INK), ('0.1', INK), ('0.01', INK), ('0', RED)], 13, 30)
    lines_text(s, 560, 80, [('sin x / x', GREY), ('0.9589', INK), ('0.99833', INK), ('0.999983', INK),
                            ('undefined', RED)], 13, 30)
    s.text(580, 250, 'limit = 1', 15, GREEN, 'middle', 'bold')
    s.save('sweep-calc-closing-in.svg', OUT)


def calc_hole():
    def f(x):
        return (x * x - 1) / (x - 1)
    vals = [round(f(x), 3) for x in (0.9, 0.99, 0.999, 1.001, 1.01, 1.1)]
    assert vals == [1.9, 1.99, 1.999, 2.001, 2.01, 2.1]
    s = Svg(640, 320, 'f(x) = (x² − 1)/(x − 1) is the line y = x + 1 with a hole at x = 1. The table values sit on the line '
                      'either side: 1.9, 1.99, 1.999 from the left and 2.001, 2.01, 2.1 from the right, all closing in on 2. '
                      'At x = 1 itself the function is 0/0, undefined, so there is an open circle at (1, 2)')
    pl = Plot(s, 60, 280, 480, 240, (-1, 3), (-0.5, 4))
    frame_axes(pl, (-1, 1, 2, 3), (1, 2, 3, 4), 'x', 'f(x)')
    pl.curve(lambda x: x + 1, BLUE, -1, 3, 2)
    for x in (0.5, 0.9, 1.1, 1.5):
        pl.dot(x, x + 1, ORANGE, 4)
    hole(pl, 1, 2, BLUE, 6)
    s.line(pl.X(1), pl.Y(2), pl.X(1), pl.Y(0), GREY, 1, '4 3')
    s.text(pl.X(1) + 10, pl.Y(2) + 22, '(1, 2): hole, f(1) undefined', 12, RED, 'start', 'bold')
    s.text(pl.X(0.5) + 8, pl.Y(1.5) + 20, 'from the left: 1.9, 1.99, 1.999', 11, ORANGE, 'start', 'bold')
    s.text(pl.X(1.5) - 8, pl.Y(2.5) - 12, 'from the right: 2.1, 2.01, 2.001', 11, ORANGE, 'end', 'bold')
    s.save('sweep-calc-hole.svg', OUT)


def calc_three_moves():
    cases = [(lambda x: (x * x - 4) / (x - 2), 2, 4, (0, 4), (0, 7), 'factor: (x² − 4)/(x − 2) → 4', BLUE),
             (lambda x: (math.sqrt(x + 4) - 2) / x, 0, 0.25, (-3, 3), (0, 0.5), 'rationalise: (√(x+4) − 2)/x → 1/4', GREEN),
             (lambda x: (1 / (x + 1) - 1) / x, 0, -1, (-0.6, 2), (-3, 0), 'compound: (1/(x+1) − 1)/x → −1', PURPLE)]
    for f, a, L, *_ in cases:
        assert abs(f(a + 1e-5) - L) < 1e-4 and abs(f(a - 1e-5) - L) < 1e-4
    s = Svg(740, 300, 'The three moves for a 0/0 limit, each as a graph with a hole. Factor: (x² − 4)/(x − 2) is x + 2 with '
                      'a hole at (2, 4). Rationalise: (√(x + 4) − 2)/x has a hole at (0, 1/4). Compound fraction: '
                      '(1/(x + 1) − 1)/x is −1/(x + 1) with a hole at (0, −1). In each, the curve closes in on the hole\'s '
                      'height, which is the limit')
    for n, (f, a, L, xr, yr, title, col) in enumerate(cases):
        ox = 30 + n * 240
        pl = Plot(s, ox, 240, 200, 170, xr, yr)
        frame_axes(pl, (a,) if a else (), (L,), 'x')
        lo, hi = xr
        pl.curve(f, col, lo, a - 1e-4)
        pl.curve(f, col, a + 1e-4, hi)
        hole(pl, a, L, col, 6)
        s.text(ox + 100, 40, title, 12, col, 'middle', 'bold')
        s.text(ox + 100, 280, f'hole at ({fmt(a)}, {"1/4" if L == 0.25 else fmt(L)})', 12, INK)
    s.save('sweep-calc-three-moves.svg', OUT)


def calc_limit_fails():
    assert abs(1 / 0.1 ** 2 - 100) < 1e-9 and abs(1 / 0.01 ** 2 - 10000) < 1e-6
    s = Svg(740, 300, 'Three ways a limit at 0 fails. Jump: |x|/x is −1 for every x below 0 and +1 above, so the one-sided '
                      'limits disagree. Unbounded: 1/x² grows without bound, 100 at x = 0.1 and 10,000 at x = 0.01. '
                      'Oscillation: sin(1/x) swings between −1 and 1 faster and faster near 0 and settles on nothing')
    pl = Plot(s, 30, 240, 200, 170, (-2, 2), (-1.5, 1.5))
    frame_axes(pl, (), (-1, 1), 'x')
    s.line(pl.X(-2), pl.Y(-1), pl.X(0), pl.Y(-1), BLUE, 3)
    s.line(pl.X(0), pl.Y(1), pl.X(2), pl.Y(1), BLUE, 3)
    hole(pl, 0, -1, BLUE)
    hole(pl, 0, 1, BLUE)
    s.text(130, 40, 'jump: |x|/x', 13, BLUE, 'middle', 'bold')
    s.text(130, 280, 'left → −1, right → +1', 12, INK)
    pl = Plot(s, 270, 240, 200, 170, (-2, 2), (0, 12))
    frame_axes(pl, (), (4, 8), 'x')
    pl.curve(lambda x: 1 / (x * x), ORANGE, -2, -0.29)
    pl.curve(lambda x: 1 / (x * x), ORANGE, 0.29, 2)
    s.text(370, 40, 'unbounded: 1/x²', 13, ORANGE, 'middle', 'bold')
    s.text(370, 280, '100 at 0.1, 10,000 at 0.01', 12, INK)
    pl = Plot(s, 510, 240, 200, 170, (-0.5, 0.5), (-1.5, 1.5))
    frame_axes(pl, (), (-1, 1), 'x')
    pl.curve(lambda x: math.sin(1 / x), PURPLE, -0.5, -0.004, 3000, 1.2)
    pl.curve(lambda x: math.sin(1 / x), PURPLE, 0.004, 0.5, 3000, 1.2)
    s.text(610, 40, 'oscillation: sin(1/x)', 13, PURPLE, 'middle', 'bold')
    s.text(610, 280, 'swings faster and faster', 12, INK)
    s.save('sweep-calc-limit-fails.svg', OUT)


def calc_inf_minus_inf():
    s = Svg(640, 300, 'Why the difference law can\'t be used on 1/x − 1/x. 1/x (blue) has no limit at 0: it shoots up on '
                      'the right and down on the left. But 1/x − 1/x is 0 for every x except 0 (green line, with a hole at 0), '
                      'so its limit is 0. The answer comes from simplifying first, not from ∞ − ∞')
    pl = Plot(s, 60, 270, 500, 230, (-3, 3), (-5, 5))
    frame_axes(pl, (-2, -1, 1, 2), (-4, 4), 'x')
    pl.curve(lambda x: 1 / x, BLUE, -3, -0.2)
    pl.curve(lambda x: 1 / x, BLUE, 0.2, 3)
    s.line(pl.X(-3), pl.Y(0) - 1, pl.X(3), pl.Y(0) - 1, GREEN, 4)
    hole(pl, 0, 0, GREEN, 6)
    s.text(pl.X(0.3) + 6, pl.Y(4.5), '1/x: no limit at 0', 12, BLUE, 'start', 'bold')
    s.text(pl.X(1.5), pl.Y(0) + 24, '1/x − 1/x = 0 (hole at 0): limit 0', 12, GREEN, 'middle', 'bold')
    s.save('sweep-calc-inf-minus-inf.svg', OUT)


def calc_indeterminate():
    s = Svg(740, 300, 'Three limits that all start as 0/0 at x = 0 and end differently. x/x is 1 everywhere except 0: limit 1. '
                      'x²/x is x except at 0: limit 0. x/x² is 1/x: no limit, it grows without bound. The form 0/0 alone '
                      'decides nothing')
    cases = [('x / x → 1', lambda x: 1.0, (0, 2), 1, BLUE), ('x² / x → 0', lambda x: x, (-2, 2), 0, GREEN),
             ('x / x² → unbounded', lambda x: 1 / x, (-4, 4), None, RED)]
    for n, (title, f, yr, L, col) in enumerate(cases):
        ox = 30 + n * 240
        pl = Plot(s, ox, 240, 200, 170, (-2, 2), yr)
        frame_axes(pl, (), (), 'x')
        if L is None:
            pl.curve(f, col, -2, -0.25)
            pl.curve(f, col, 0.25, 2)
        else:
            pl.curve(f, col, -2, 2)
            hole(pl, 0, L, col, 6)
        s.text(ox + 100, 40, title, 14, col, 'middle', 'bold')
    s.text(370, 285, 'all three are 0/0 at x = 0', 13, INK, 'middle', 'bold')
    s.save('sweep-calc-indeterminate.svg', OUT)


def calc_squeeze():
    xs = [i / 1000 for i in range(-500, 501) if i]
    assert all(-x * x <= x * x * math.sin(1 / x) <= x * x for x in xs)
    s = Svg(640, 320, 'The Squeeze Theorem on x² sin(1/x). The wiggly curve swings faster and faster near 0, but it is '
                      'always trapped between −x² (below) and x² (above). Both of those go to 0, so the wiggle is squeezed to '
                      '0 too')
    pl = Plot(s, 60, 290, 500, 250, (-0.5, 0.5), (-0.26, 0.26))
    frame_axes(pl, (-0.4, -0.2, 0.2, 0.4), (-0.2, 0.2), 'x')
    pl.curve(lambda x: x * x, ORANGE, -0.5, 0.5)
    pl.curve(lambda x: -x * x, ORANGE, -0.5, 0.5)
    pl.curve(lambda x: x * x * math.sin(1 / x), BLUE, -0.5, -0.003, 4000, 1.3)
    pl.curve(lambda x: x * x * math.sin(1 / x), BLUE, 0.003, 0.5, 4000, 1.3)
    s.text(pl.X(0.42), pl.Y(0.42 ** 2) - 8, 'x²', 13, ORANGE, 'middle', 'bold')
    s.text(pl.X(0.42), pl.Y(-0.42 ** 2) + 18, '−x²', 13, ORANGE, 'middle', 'bold')
    s.text(pl.X(-0.3), pl.Y(0.2), 'x² sin(1/x)', 13, BLUE, 'middle', 'bold')
    pl.dot(0, 0, GREEN, 5)
    s.text(pl.X(0) + 8, pl.Y(0) + 20, 'squeezed to 0', 12, GREEN, 'start', 'bold')
    s.save('sweep-calc-squeeze.svg', OUT)


def calc_discontinuities():
    s = Svg(740, 300, 'Three kinds of discontinuity. Removable: (x² − 1)/(x − 1) is the line x + 1 with one point missing at '
                      '(1, 2); define f(1) = 2 and it is fixed. Jump: |x|/x steps from −1 to +1 at 0; no single value can '
                      'fix it. Infinite: 1/x shoots off to ±∞ at 0')
    pl = Plot(s, 30, 240, 200, 170, (-1, 3), (-0.5, 4))
    frame_axes(pl, (1,), (2,), 'x')
    pl.curve(lambda x: x + 1, BLUE, -1, 3, 2)
    hole(pl, 1, 2, BLUE, 6)
    s.text(130, 40, 'removable', 14, BLUE, 'middle', 'bold')
    s.text(130, 280, 'one point missing: fill it with 2', 12, INK)
    pl = Plot(s, 270, 240, 200, 170, (-2, 2), (-1.5, 1.5))
    frame_axes(pl, (), (-1, 1), 'x')
    s.line(pl.X(-2), pl.Y(-1), pl.X(0), pl.Y(-1), ORANGE, 3)
    s.line(pl.X(0), pl.Y(1), pl.X(2), pl.Y(1), ORANGE, 3)
    hole(pl, 0, -1, ORANGE)
    hole(pl, 0, 1, ORANGE)
    s.text(370, 40, 'jump', 14, ORANGE, 'middle', 'bold')
    s.text(370, 280, 'a real step: no fix', 12, INK)
    pl = Plot(s, 510, 240, 200, 170, (-2, 2), (-6, 6))
    frame_axes(pl, (), (), 'x')
    pl.curve(lambda x: 1 / x, RED, -2, -0.17)
    pl.curve(lambda x: 1 / x, RED, 0.17, 2)
    s.text(610, 40, 'infinite', 14, RED, 'middle', 'bold')
    s.text(610, 280, 'unbounded at 0', 12, INK)
    s.save('sweep-calc-discontinuities.svg', OUT)


def calc_ivt():
    def f(x):
        return x ** 3 - x - 1
    assert (f(1), f(2)) == (-1, 5)
    a, b, steps = 1.0, 2.0, []
    for _ in range(3):
        m = (a + b) / 2
        steps.append((a, b, m, f(m)))
        if f(m) > 0:
            b = m
        else:
            a = m
    assert [(round(m, 3), round(v, 3)) for *_, m, v in steps] == [(1.5, 0.875), (1.25, -0.297), (1.375, 0.225)]
    assert (a, b) == (1.25, 1.375)
    s = Svg(720, 330, 'The Intermediate Value Theorem on f(x) = x³ − x − 1. f(1) = −1 is below 0 and f(2) = 5 is above, and '
                      'the curve is unbroken, so it must cross 0 between 1 and 2. Bisection homes in: f(1.5) = 0.875 is above 0, so '
                      'the root is in [1, 1.5]; f(1.25) = −0.297 is below 0, so [1.25, 1.5]; f(1.375) = 0.225 is above 0, so '
                      '[1.25, 1.375]')
    pl = Plot(s, 60, 280, 380, 240, (0.9, 2.1), (-1.5, 5.5))
    pl.axes((1, 1.25, 1.5, 2), (-1, 0, 5), 'x', 'f(x)')
    s.line(pl.X(0.9), pl.Y(0), pl.X(2.1), pl.Y(0), GREY, 1.2)
    pl.curve(f, BLUE, 0.9, 2.1)
    pl.dot(1, -1, RED, 6)
    pl.dot(2, 5, GREEN, 6)
    s.text(pl.X(1) + 8, pl.Y(-1) + 16, 'f(1) = −1', 12, RED, 'start', 'bold')
    s.text(pl.X(2) - 8, pl.Y(5) + 4, 'f(2) = 5', 12, GREEN, 'end', 'bold')
    for i, (a_, b_, m, v) in enumerate(steps):
        pl.dot(m, v, ORANGE, 4)
    rows = [('interval', 'midpoint', 'f(mid)'), ('[1, 2]', '1.5', '0.875 > 0'), ('[1, 1.5]', '1.25', '−0.297 < 0'),
            ('[1.25, 1.5]', '1.375', '0.225 > 0'), ('[1.25, 1.375]', '', 'root in here')]
    for i, r in enumerate(rows):
        for xx, t in zip((470, 580, 640), r):
            s.text(xx, 80 + 30 * i, t, 12, GREY if i == 0 else (GREEN if i == 4 else INK), 'start', 'bold')
    s.save('sweep-calc-ivt.svg', OUT)


def eps_band(s, pl, a, L, eps, dl, colb=ORANGE, cols=BLUE, labels=True):
    s.rect(pl.X(pl.xr[0]), pl.Y(L + eps), pl.X(pl.xr[1]) - pl.X(pl.xr[0]), pl.Y(L - eps) - pl.Y(L + eps), colb,
           opacity=0.16)
    s.rect(pl.X(a - dl), pl.Y(pl.yr[1]), pl.X(a + dl) - pl.X(a - dl), pl.Y(pl.yr[0]) - pl.Y(pl.yr[1]), cols, opacity=0.14)


def calc_eps_game():
    def f(x):
        return 2 * x + 1
    eps, dl = 1, 0.5
    xs = [3 - dl + 2 * dl * i / 100 for i in range(1, 100)]
    assert all(abs(f(x) - 7) < eps for x in xs) and abs(f(3 + dl) - 7) == eps
    s = Svg(700, 340, 'The ε–δ game for f(x) = 2x + 1 near x = 3, where the limit is 7. Step 1, the challenger picks ε = 1: an '
                      'orange band from 6 to 8. Step 2, you answer δ = 0.5: a blue strip from x = 2.5 to 3.5. Step 3, check: '
                      'throughout the strip the line stays inside the band, so this challenge is won')
    pl = Plot(s, 60, 300, 380, 260, (1.5, 4.5), (3, 10))
    pl.axes((2, 2.5, 3, 3.5, 4), (6, 7, 8), 'x', 'f(x)')
    eps_band(s, pl, 3, 7, eps, dl)
    pl.curve(f, INK, 1.5, 4.5, 2)
    pl.curve(f, GREEN, 2.5, 3.5, 2, 4)
    pl.dot(3, 7, INK, 4)
    lines_text(s, 470, 90, [('1. challenger: ε = 1', ORANGE), ('   band 7 ± 1 = 6 to 8', GREY),
                            ('2. you: δ = 0.5', BLUE), ('   strip 3 ± 0.5 = 2.5 to 3.5', GREY),
                            ('3. inside the strip, the', GREEN), ('   graph stays in the band', GREEN)], 13, 28)
    s.save('sweep-calc-eps-game.svg', OUT)


def calc_eps_strategy():
    def f(x):
        return 2 * x + 1
    for eps in (2, 1, 0.5):
        dl = eps / 2
        assert all(abs(f(3 - dl + 2 * dl * i / 50) - 7) < eps for i in range(1, 50))
    s = Svg(740, 300, 'The proof\'s strategy δ = ε/2 for 2x + 1 near 3, against three challenges. ε = 2: answer δ = 1. '
                      'ε = 1: answer δ = 0.5. ε = 0.5: answer δ = 0.25. Each time the green piece of line stays inside the '
                      'band. A smaller ε gets a smaller δ, and one rule answers them all')
    for n, eps in enumerate((2, 1, 0.5)):
        ox = 40 + n * 235
        dl = eps / 2
        pl = Plot(s, ox, 240, 190, 170, (1, 5), (2, 12))
        pl.axes((3,), (7,))
        eps_band(s, pl, 3, 7, eps, dl)
        pl.curve(f, INK, 1, 5, 2, 1.5)
        pl.curve(f, GREEN, 3 - dl, 3 + dl, 2, 4)
        s.text(ox + 95, 40, f'ε = {fmt(eps) if eps != 0.5 else "0.5"}  →  δ = {dl:g}', 14, INK, 'middle', 'bold')
        s.text(ox + 95, 280, f'band 7 ± {eps:g}, strip 3 ± {dl:g}', 12, GREY)
    s.save('sweep-calc-eps-strategy.svg', OUT)


def calc_secant():
    def f(x):
        return x * x
    slopes = [(f(1 + h) - f(1)) / h for h in (1, 0.5, 0.1)]
    assert [round(v, 9) for v in slopes] == [3, 2.5, 2.1]
    s = Svg(680, 340, 'Secants pivoting into the tangent on y = x² at x = 1. With h = 1 the secant through (1, 1) and (2, 4) '
                      'has gradient 3. With h = 0.5 it has gradient 2.5, with h = 0.1 gradient 2.1. As h shrinks they turn '
                      'towards the tangent, gradient 2')
    pl = Plot(s, 60, 290, 400, 250, (0, 2.3), (0, 5))
    pl.axes((0, 1, 1.5, 2), (0, 1, 2, 3, 4, 5), 'x', 'y')
    pl.curve(f, INK, 0, 2.23)
    for h, col in ((1, ORANGE), (0.5, PURPLE), (0.1, BLUE)):
        m = (f(1 + h) - 1) / h
        pl.curve(lambda x, m=m: 1 + m * (x - 1), col, 1 - 0.9 / m, 2.1, 2, 1.8)
        pl.dot(1 + h, f(1 + h), col, 4)
    pl.curve(lambda x: 1 + 2 * (x - 1), GREEN, 0.55, 2.3, 2, 3)
    pl.dot(1, 1, INK, 5)
    lines_text(s, 490, 90, [('h = 1:     gradient 3', ORANGE), ('h = 0.5:  gradient 2.5', PURPLE),
                            ('h = 0.1:  gradient 2.1', BLUE), ('tangent:  gradient 2', GREEN)], 13, 30)
    s.text(490, 230, 'gradient = (f(1 + h) − f(1)) / h', 12, GREY, 'start')
    s.save('sweep-calc-secant.svg', OUT)


def calc_square():
    x, h = 3, 0.5
    assert (x + h) ** 2 - x ** 2 == 2 * x * h + h * h == 3.25
    s = Svg(660, 340, 'Why the derivative of x² is 2x, as areas. A square of side x = 3 grows by h = 0.5. The new area is the '
                      'old square plus two strips of x × h = 1.5 each plus a small corner h² = 0.25: (x + h)² − x² = 2xh + h². '
                      'Divide by h: 2x + h. As h shrinks the corner vanishes and 2x is left')
    k = 70
    ox, oy = 50, 300
    s.rect(ox, oy - x * k, x * k, x * k, BLUE, stroke=BLUE, opacity=0.18, width=1.5)
    s.rect(ox + x * k, oy - x * k, h * k, x * k, ORANGE, stroke=ORANGE, opacity=0.3, width=1.5)
    s.rect(ox, oy - (x + h) * k, x * k, h * k, ORANGE, stroke=ORANGE, opacity=0.3, width=1.5)
    s.rect(ox + x * k, oy - (x + h) * k, h * k, h * k, RED, stroke=RED, opacity=0.4, width=1.5)
    s.text(ox + x * k / 2, oy - x * k / 2, 'x² = 9', 15, BLUE, 'middle', 'bold')
    s.text(ox + x * k + h * k / 2, oy - x * k / 2, 'xh', 12, ORANGE, 'middle', 'bold')
    s.text(ox + x * k / 2, oy - x * k - h * k / 2 + 5, 'xh = 1.5', 12, ORANGE, 'middle', 'bold')
    s.text(ox + x * k + h * k / 2, oy - x * k - h * k / 2 + 4, 'h²', 10, RED, 'middle', 'bold')
    s.text(ox + x * k / 2, oy + 18, 'x = 3', 12, INK)
    s.text(ox + x * k + h * k / 2, oy + 18, 'h', 12, INK)
    lines_text(s, 340, 80, [('(x + h)² − x² = 2xh + h²', INK), ('= 1.5 + 1.5 + 0.25 = 3.25', GREY),
                            ('÷ h:  2x + h = 6.5', ORANGE), ('h → 0:  2x = 6', GREEN)], 14, 34)
    s.text(340, 240, 'the two strips are the 2x;', 12, ORANGE, 'start', 'bold')
    s.text(340, 260, 'the corner is the h that vanishes', 12, RED, 'start', 'bold')
    s.save('sweep-calc-square.svg', OUT)


def calc_linear_approx():
    def f(x):
        return x * x
    est, true = 1 + 2 * 0.1, f(1.1)
    assert round(est, 9) == 1.2 and round(true, 9) == 1.21 and round(true - est, 9) == 0.01
    s = Svg(640, 320, 'The derivative as the best straight-line stand-in. For f(x) = x² at a = 1, the tangent line is '
                      'y = 1 + 2(x − 1). Near x = 1 it hugs the curve: at x = 1.1 the line gives 1.2 and the true value is '
                      '1.21, an error of only 0.01')
    pl = Plot(s, 60, 280, 380, 230, (0.4, 1.6), (0, 2.5))
    pl.axes((0.5, 1, 1.1, 1.5), (1, 2), 'x', 'y')
    pl.curve(f, INK, 0.4, 1.58)
    pl.curve(lambda x: 1 + 2 * (x - 1), GREEN, 0.5, 1.6, 2)
    pl.dot(1, 1, INK, 5)
    pl.dot(1.1, 1.2, GREEN, 5)
    pl.dot(1.1, 1.21, BLUE, 5)
    lines_text(s, 470, 90, [('f(x) ≈ f(1) + f\'(1)(x − 1)', INK), ('      = 1 + 2(x − 1)', GREEN), ('', INK),
                            ('x = 1.1: line 1.2', GREEN), ('            true 1.21', BLUE), ('            error 0.01', RED)],
               13, 26)
    s.save('sweep-calc-linear-approx.svg', OUT)


def calc_sin_slopes():
    pts = [i * math.pi / 4 for i in range(0, 9)]
    for t in pts:
        assert abs((math.sin(t + 1e-6) - math.sin(t)) / 1e-6 - math.cos(t)) < 1e-5
    assert abs((math.exp(1 + 1e-7) - math.exp(1)) / 1e-7 - math.e) < 1e-5
    s = Svg(720, 360, 'Where d/dx sin x = cos x comes from. Top: sin x with short tangent lines at every quarter turn. Bottom: '
                      'the gradient of each tangent plotted as a dot. The dots trace out cos x: gradient 1 at x = 0, 0 at the '
                      'top (x = π/2), −1 at x = π')
    top = Plot(s, 60, 160, 600, 110, (0, 2 * math.pi), (-1.2, 1.2))
    frame_axes(top, (), (-1, 1), 'x', 'sin x')
    top.curve(math.sin, BLUE, 0, 2 * math.pi)
    for t in pts:
        m, d = math.cos(t), 0.22
        top.curve(lambda x, t=t, m=m: math.sin(t) + m * (x - t), ORANGE, t - d, t + d, 2, 2)
    bot = Plot(s, 60, 320, 600, 110, (0, 2 * math.pi), (-1.2, 1.2))
    frame_axes(bot, (), (-1, 1), 'x', 'gradient of sin')
    bot.curve(math.cos, GREEN, 0, 2 * math.pi, 200, 1.5)
    for t in pts:
        bot.dot(t, math.cos(t), ORANGE, 5)
    for t, lab in ((0, '0'), (math.pi / 2, 'π/2'), (math.pi, 'π'), (3 * math.pi / 2, '3π/2'), (2 * math.pi, '2π')):
        s.text(bot.X(t), 345, lab, 11, GREY)
    s.text(660, 280, 'cos x', 13, GREEN, 'end', 'bold')
    s.save('sweep-calc-sin-slopes.svg', OUT)


def calc_product_rect():
    f, g, df, dg = 3, 2, 0.3, 0.2
    assert abs((f + df) * (g + dg) - (f * g + df * g + f * dg + df * dg)) < 1e-12
    assert abs(df * g - 0.6) < 1e-12 and abs(f * dg - 0.6) < 1e-12 and abs(df * dg - 0.06) < 1e-12
    assert round((f + df) * (g + dg), 2) == 7.26
    s = Svg(680, 320, 'The product rule as a growing rectangle. Width f = 3 grows by 0.3 and height g = 2 grows by 0.2. The '
                      'area goes from 6 to 3.3 × 2.2 = 7.26. The gain is two strips, 0.3 × 2 = 0.6 (change in f times g) and '
                      '3 × 0.2 = 0.6 (f times change in g), plus a corner 0.3 × 0.2 = 0.06 that shrinks much faster')
    k = 80
    ox, oy = 50, 280
    s.rect(ox, oy - g * k, f * k, g * k, BLUE, stroke=BLUE, opacity=0.18, width=1.5)
    s.rect(ox + f * k, oy - g * k, df * k, g * k, ORANGE, stroke=ORANGE, opacity=0.3, width=1.5)
    s.rect(ox, oy - (g + dg) * k, f * k, dg * k, PURPLE, stroke=PURPLE, opacity=0.3, width=1.5)
    s.rect(ox + f * k, oy - (g + dg) * k, df * k, dg * k, RED, stroke=RED, opacity=0.45, width=1.5)
    s.text(ox + f * k / 2, oy - g * k / 2, 'f g = 6', 15, BLUE, 'middle', 'bold')
    s.text(ox + f * k + df * k + 6, oy - g * k / 2, 'Δf · g = 0.6', 12, ORANGE, 'start', 'bold')
    s.text(ox + f * k / 2, oy - g * k - dg * k / 2 + 5, 'f · Δg = 0.6', 12, PURPLE, 'middle', 'bold')
    s.text(ox + f * k + df * k + 6, oy - (g + dg) * k + 8, 'corner 0.06', 11, RED, 'start', 'bold')
    s.text(ox + f * k / 2, oy + 18, 'f = 3', 12, INK)
    s.text(ox - 8, oy - g * k / 2, 'g = 2', 12, INK, 'end')
    lines_text(s, 420, 110, [('3.3 × 2.2 = 7.26', INK), ('= 6 + 0.6 + 0.6 + 0.06', GREY), ('two strips: f′g + fg′', GREEN),
                             ('corner: dies away', RED)], 14, 32)
    s.save('sweep-calc-product-rect.svg', OUT)


def calc_chain_nudge():
    x, dx = 1, 0.001

    def u(x):
        return 3 * x * x + 1

    def y(u):
        return u ** 5
    du = u(x + dx) - u(x)
    dy = y(u(x + dx)) - y(u(x))
    assert (u(1), y(4)) == (4, 1024)
    assert round(du, 6) == 0.006003 and round(dy, 3) == 7.707 and round(dy / dx) == 7707
    assert 6 * 5 * 4 ** 4 == 7680
    assert abs((y(u(1 + 1e-6)) - 1024) / 1e-6 - 7680) < 0.1
    s = Svg(740, 280, 'The chain rule as rates multiplying, for y = (3x² + 1)⁵ at x = 1. Inside: u = 3x² + 1 = 4, and u moves '
                      '6 times as fast as x. Outside: y = u⁵ = 1024, and y moves 5u⁴ = 1280 times as fast as u. So y moves '
                      '6 × 1280 = 7680 times as fast as x. Nudging x by 0.001 moves u by 0.006 and y by 7.707: 7707 times as much, closing in on 7680 as the nudge shrinks')
    stages = [('x', '1', '+0.001', BLUE), ('u = 3x² + 1', '4', '+0.006', ORANGE), ('y = u⁵', '1024', '+7.7', GREEN)]
    for i, (lab, v, nudge, col) in enumerate(stages):
        x0 = 30 + i * 255
        box(s, x0, 70, 170, 70, f'{lab} = {v}' if i else f'x = {v}', col, 14, sub=f'nudge {nudge}')
        if i < 2:
            arrow(s, x0 + 175, 105, x0 + 250, 105, GREY, 2)
            s.text(x0 + 212, 95, ['× 6', '× 1280'][i], 14, INK, 'middle', 'bold')
            s.text(x0 + 212, 128, ['du/dx = 6x', 'dy/du = 5u⁴'][i], 11, GREY)
    s.text(370, 200, 'dy/dx = dy/du × du/dx = 1280 × 6 = 7680', 16, PURPLE, 'middle', 'bold')
    s.text(370, 230, 'measured: 7.707 ÷ 0.001 = 7707; with a nudge of 0.000001 it is 7680.0', 12, GREY)
    s.save('sweep-calc-chain-nudge.svg', OUT)


def calc_ladder():
    x, y, dx = 3, 4, 0.5
    assert x * x + y * y == 25 and -x * dx / y == -0.375
    s = Svg(620, 340, 'The 5 m ladder at the moment its base is 3 m from the wall: the top is √(25 − 9) = 4 m up. The base '
                      'slides out at 0.5 m/s; from 2x dx/dt + 2y dy/dt = 0 the top slides down at 0.375 m/s')
    k = 55
    ox, oy = 90, 290
    s.line(ox, oy, ox, oy - 5 * k, INK, 4)
    s.line(ox, oy, ox + 5.5 * k, oy, INK, 3)
    s.line(ox, oy - y * k, ox + x * k, oy, ORANGE, 6)
    s.text(ox + x * k / 2 + 14, oy - y * k / 2, 'ladder 5 m', 13, ORANGE, 'start', 'bold')
    s.text(ox + x * k / 2, oy + 20, 'x = 3 m', 12, INK)
    s.text(ox - 8, oy - y * k / 2, 'y = 4 m', 12, INK, 'end')
    arrow(s, ox + x * k + 6, oy - 12, ox + x * k + 60, oy - 12, BLUE, 3)
    s.text(ox + x * k + 64, oy - 8, 'dx/dt = 0.5 m/s', 12, BLUE, 'start', 'bold')
    arrow(s, ox - 14, oy - y * k - 20, ox - 14, oy - y * k + 26, RED, 3)
    s.text(ox - 22, oy - y * k - 6, 'dy/dt =', 12, RED, 'end', 'bold')
    s.text(ox - 22, oy - y * k + 10, '−0.375 m/s', 12, RED, 'end', 'bold')
    lines_text(s, 360, 90, [('x² + y² = 25', INK), ('2x dx/dt + 2y dy/dt = 0', GREY),
                            ('2(3)(0.5) + 2(4) dy/dt = 0', GREY), ('dy/dt = −3/8 = −0.375', RED)], 13, 30)
    s.save('sweep-calc-ladder.svg', OUT)


def calc_critical():
    s = Svg(740, 300, 'Three curves with a flat tangent at x = 0, so f′(0) = 0 for each. x² has a minimum there, −x² a maximum. '
                      'x³ flattens and keeps rising: f′(0) = 0 but neither a maximum nor a minimum')
    cases = [('x²: minimum', lambda x: x * x, GREEN), ('−x²: maximum', lambda x: -x * x, BLUE),
             ('x³: neither', lambda x: x ** 3, RED)]
    for n, (title, f, col) in enumerate(cases):
        assert abs((f(1e-6) - f(-1e-6)) / 2e-6) < 1e-9
        ox = 30 + n * 240
        pl = Plot(s, ox, 240, 200, 170, (-1.5, 1.5), (-2.2, 2.2))
        frame_axes(pl, (), (), 'x')
        pl.curve(f, col, -1.3, 1.3)
        s.line(pl.X(-0.6), pl.Y(0), pl.X(0.6), pl.Y(0), ORANGE, 3)
        pl.dot(0, 0, ORANGE, 5)
        s.text(ox + 100, 40, title, 14, col, 'middle', 'bold')
        s.text(ox + 100, 280, 'f′(0) = 0: flat tangent', 12, ORANGE)
    s.save('sweep-calc-critical.svg', OUT)


# ================= Batch 6b: calculus 2 and 3 =================

def contour(pl, f, level, col, w=1.6, nx=120, ny=120, dash=None):
    """Draw the level curve f = level inside Plot pl by marching squares."""
    x0, x1 = pl.xr
    y0, y1 = pl.yr
    dx, dy = (x1 - x0) / nx, (y1 - y0) / ny
    segs = []
    for i in range(nx):
        for j in range(ny):
            xa, ya = x0 + i * dx, y0 + j * dy
            cs = [(xa, ya), (xa + dx, ya), (xa + dx, ya + dy), (xa, ya + dy)]
            vs = [f(*c) - level for c in cs]
            pts = []
            for k in range(4):
                a, b = cs[k], cs[(k + 1) % 4]
                va, vb = vs[k], vs[(k + 1) % 4]
                if (va < 0) != (vb < 0):
                    t = va / (va - vb)
                    pts.append((a[0] + t * (b[0] - a[0]), a[1] + t * (b[1] - a[1])))
            if len(pts) == 2:
                segs.append(pts)
            elif len(pts) == 4:
                segs += [pts[:2], pts[2:]]
    d = ' '.join(f'M {pl.X(p[0]):.1f} {pl.Y(p[1]):.1f} L {pl.X(q[0]):.1f} {pl.Y(q[1]):.1f}' for p, q in segs)
    if d:
        pl.s.path(d, col, w, dash=dash)


def region_fill(pl, top, bot, a, b, col, op=0.25, n=80):
    xs = [a + (b - a) * i / n for i in range(n + 1)]
    d = 'M ' + ' L '.join(f'{pl.X(x):.1f} {pl.Y(top(x)):.1f}' for x in xs) + ' ' + \
        ' '.join(f'L {pl.X(x):.1f} {pl.Y(bot(x)):.1f}' for x in reversed(xs)) + ' Z'
    pl.s.add(f'<path d="{d}" fill="{col}" fill-opacity="{op}" stroke="none"/>')


def simpson(f, a, b, n=1000):
    h = (b - a) / n
    return h / 3 * (f(a) + f(b) + sum((4 if i % 2 else 2) * f(a + i * h) for i in range(1, n)))


def parrow(pl, p, q, col=INK, w=2.5):
    arrow(pl.s, pl.X(p[0]), pl.Y(p[1]), pl.X(q[0]), pl.Y(q[1]), col, w)


# ---------------- Integration ----------------

def int_two_definitions():
    sums = {n: sum((3 * k / n) ** 2 * 3 / n for k in range(1, n + 1)) for n in (6, 24, 96)}
    assert [round(v, 3) for v in sums.values()] == [11.375, 9.57, 9.141]
    s = Svg(740, 320, 'The two definitions side by side. Left, antiderivatives come in a family: x² − 2, x² and x² + 3 all have '
                      'derivative 2x, so at x = 1 all three have the same gradient 2 (parallel tangents). Right, the definite '
                      'integral as thin rectangles under x² from 0 to 3: 6 rectangles give 11.375, 24 give 9.570, 96 give 9.141, '
                      'closing in on 9')
    pl = Plot(s, 50, 270, 260, 220, (-2, 2), (-3, 7))
    frame_axes(pl, (-1, 1), (), 'x')
    for C, col in ((-2, BLUE), (0, GREEN), (3, PURPLE)):
        pl.curve(lambda x, C=C: x * x + C, col, -2, 2)
        pl.curve(lambda x, C=C: 1 + C + 2 * (x - 1), ORANGE, 0.4, 1.6, 2, 2.5)
        pl.dot(1, 1 + C, ORANGE, 4)
        s.text(pl.X(-1.95), pl.Y(4 + C) - 4, f'x² {"+" if C > 0 else "−"} {abs(C)}' if C else 'x²', 12, col, 'start', 'bold')
    s.text(180, 30, 'a family: + C', 14, INK, 'middle', 'bold')
    pl = Plot(s, 390, 270, 320, 220, (0, 3), (0, 9))
    pl.axes((0, 1, 2, 3), (0, 3, 6, 9), 'x')
    for k in range(1, 7):
        x = 3 * k / 6
        s.rect(pl.X(x - 0.5), pl.Y(x * x), pl.X(0.5) - pl.X(0), pl.Y(0) - pl.Y(x * x), BLUE, stroke=BLUE, opacity=0.18)
    pl.curve(lambda x: x * x, INK, 0, 3)
    s.text(550, 30, 'area as rectangles', 14, INK, 'middle', 'bold')
    lines_text(s, 400, 70, [('6 rectangles: 11.375', BLUE), ('24: 9.570', GREY), ('96: 9.141', GREY), ('limit: 9', GREEN)],
               12, 20)
    s.save('sweep-int-two-definitions.svg', OUT)


def int_ftc_heights():
    def F(x):
        return x ** 3 / 3
    assert F(3) - F(0) == 9 and abs(simpson(lambda x: x * x, 0, 3) - 9) < 1e-9
    s = Svg(720, 320, 'The Fundamental Theorem: the area under f(x) = x² from 0 to 3 (left, shaded) equals the rise of its '
                      'antiderivative F(x) = x³/3 between the same points (right): F(3) − F(0) = 9 − 0 = 9. Adding up '
                      'rectangles is replaced by one subtraction')
    pl = Plot(s, 50, 270, 280, 220, (0, 3.2), (0, 10))
    pl.axes((0, 1, 2, 3), (0, 9), 'x', 'f(x) = x²')
    region_fill(pl, lambda x: x * x, lambda x: 0, 0, 3, BLUE, 0.25)
    pl.curve(lambda x: x * x, INK, 0, 3.15)
    s.text(pl.X(2.1), pl.Y(1.5), 'area 9', 15, BLUE, 'middle', 'bold')
    pl = Plot(s, 400, 270, 280, 220, (0, 3.2), (0, 10))
    pl.axes((0, 1, 2, 3), (0, 9), 'x', 'F(x) = x³/3')
    pl.curve(F, PURPLE, 0, 3.15)
    s.line(pl.X(3), pl.Y(0), pl.X(3), pl.Y(9), GREEN, 3)
    pl.dot(3, 9, PURPLE, 5)
    pl.dot(0, 0, PURPLE, 5)
    s.text(pl.X(3) - 8, pl.Y(4.5), 'F(3) − F(0) = 9', 13, GREEN, 'end', 'bold')
    arrow(s, 340, 160, 390, 160, GREY, 2)
    s.text(365, 150, '=', 16)
    s.save('sweep-int-ftc-heights.svg', OUT)


def int_gaussian():
    def f(x):
        return math.exp(-x * x)
    a01 = simpson(f, 0, 1)
    tot = simpson(f, -8, 8, 4000)
    assert round(a01, 4) == 0.7468 and abs(tot - math.sqrt(math.pi)) < 1e-9 and round(math.sqrt(math.pi), 4) == 1.7725
    s = Svg(660, 300, 'The curve e^(−x²) has no formula for its area, but the area can still be measured numerically. From '
                      '0 to 1 it is 0.7468; under the whole curve it is 1.7725, which is √π (shown later with polar '
                      'coordinates)')
    pl = Plot(s, 50, 250, 560, 190, (-3, 3), (0, 1.1))
    pl.axes((-3, -2, -1, 0, 1, 2, 3), (0, 1), 'x')
    region_fill(pl, f, lambda x: 0, 0, 1, ORANGE, 0.45)
    region_fill(pl, f, lambda x: 0, -3, 3, BLUE, 0.10)
    pl.curve(f, INK, -3, 3)
    s.text(pl.X(0.5), pl.Y(0.25), '0.7468', 13, INK, 'middle', 'bold')
    s.text(pl.X(1.8), pl.Y(0.75), 'e^(−x²)', 13, INK, 'start', 'bold')
    s.text(330, 290, 'no formula for the area, but numbers: 0 to 1 = 0.7468,  whole curve = 1.7725 = √π', 12, GREY)
    s.save('sweep-int-gaussian.svg', OUT)


def int_parts_area():
    e = math.e
    v_du = e - 1
    u_dv = simpson(lambda x: x * math.exp(x), 0, 1)
    assert abs(u_dv - 1) < 1e-9 and abs(u_dv + v_du - e) < 1e-9
    s = Svg(680, 340, 'Integration by parts as areas, for u = x and v = eˣ from x = 0 to 1. Plot v against u: the curve runs '
                      'from (0, 1) to (1, e). The whole box up to (1, e) has area uv = 1 × e = 2.718. The part under the curve '
                      'is ∫v du = e − 1 = 1.718; the part left of the curve is ∫u dv = ∫x eˣ dx = 1. Together: uv = ∫u dv + '
                      '∫v du, so ∫u dv = uv − ∫v du')
    pl = Plot(s, 70, 300, 300, 260, (0, 1.2), (0, 3))
    pl.axes((0, 0.5, 1), (0, 1, 2, e), 'u = x', 'v = eˣ')
    region_fill(pl, math.exp, lambda x: 0, 0, 1, BLUE, 0.22)
    vs = [1 + (e - 1) * i / 80 for i in range(81)]
    d = f'M {pl.X(0):.1f} {pl.Y(1):.1f} ' + ' '.join(f'L {pl.X(math.log(v)):.1f} {pl.Y(v):.1f}' for v in vs) + \
        f' L {pl.X(0):.1f} {pl.Y(e):.1f} Z'
    s.add(f'<path d="{d}" fill="{ORANGE}" fill-opacity="0.35" stroke="none"/>')
    pl.curve(math.exp, INK, 0, 1)
    s.rect(pl.X(0), pl.Y(e), pl.X(1) - pl.X(0), pl.Y(0) - pl.Y(e), 'none', stroke=GREY, width=1.5)
    s.text(pl.X(0.62), pl.Y(0.7), '∫ v du = 1.718', 13, BLUE, 'middle', 'bold')
    s.text(pl.X(0.22), pl.Y(2.25), '∫ u dv = 1', 13, ORANGE, 'middle', 'bold')
    lines_text(s, 420, 90, [('box: u v = 1 × e = 2.718', INK), ('= ∫ u dv + ∫ v du', GREY), ('= 1 + 1.718', GREY),
                            ('so ∫ u dv = uv − ∫ v du', GREEN), ('∫ x eˣ dx from 0 to 1 = 1', ORANGE)], 13, 30)
    s.save('sweep-int-parts-area.svg', OUT)


def pf_split():
    def F(x):
        return (5 * x - 4) / (x * x - x - 2)

    def A(x):
        return 2 / (x - 2)

    def B(x):
        return 3 / (x + 1)
    for x in (-3, 0, 0.5, 3, 5):
        assert abs(F(x) - A(x) - B(x)) < 1e-12
    s = Svg(720, 320, 'One fraction is two simple ones. Left: (5x − 4)/(x² − x − 2), which blows up at x = −1 and x = 2. '
                      'Middle: 2/(x − 2), blowing up only at 2. Right: 3/(x + 1), blowing up only at −1. Add the middle and '
                      'right graphs, height by height, and you get the left one exactly')
    panels = [('(5x − 4)/(x² − x − 2)', F, (-1, 2), PURPLE), ('2/(x − 2)', A, (2,), BLUE), ('3/(x + 1)', B, (-1,), ORANGE)]
    for n, (title, f, poles, col) in enumerate(panels):
        ox = 30 + n * 240
        pl = Plot(s, ox, 260, 200, 200, (-4, 5), (-8, 8))
        frame_axes(pl, (-1, 2), (), 'x')
        cuts = [-4] + sorted(poles) + [5]
        for a, b in zip(cuts, cuts[1:]):
            lo, hi = a + (0.12 if a in poles else 0), b - (0.12 if b in poles else 0)
            xs = [lo + (hi - lo) * i / 200 for i in range(201)]
            pts = [(x, f(x)) for x in xs if abs(f(x)) < 8]
            if pts:
                s.path('M ' + ' L '.join(f'{pl.X(x):.1f} {pl.Y(y):.1f}' for x, y in pts), col, 2.5)
        for p in poles:
            s.line(pl.X(p), pl.Y(8), pl.X(p), pl.Y(-8), GREY, 1, '4 3')
        s.text(ox + 100, 40, title, 13, col, 'middle', 'bold')
    s.text(260, 160, '=', 22, INK, 'middle', 'bold')
    s.text(500, 160, '+', 22, INK, 'middle', 'bold')
    s.save('sweep-pf-split.svg', OUT)


def pf_roots():
    A, B = 2, 3
    for x in range(-3, 4):
        assert 5 * x - 4 == A * (x + 1) + B * (x - 2)
    assert (5 * 2 - 4, A * 3) == (6, 6) and (5 * -1 - 4, B * -3) == (-9, -9)
    s = Svg(680, 320, 'Why substituting the roots works. 5x − 4 (black) is built from two straight lines: 2(x + 1) (blue) and '
                      '3(x − 2) (orange). At x = 2 the orange line is 0, so only the blue counts: 6 = 3A, A = 2. At x = −1 the '
                      'blue line is 0, so only the orange counts: −9 = −3B, B = 3')
    pl = Plot(s, 60, 280, 380, 240, (-2.5, 3), (-12, 12))
    frame_axes(pl, (-2, -1, 1, 2, 3), (-9, 6), 'x')
    pl.curve(lambda x: 2 * (x + 1), BLUE, -2.5, 3, 2)
    pl.curve(lambda x: 3 * (x - 2), ORANGE, -2.5, 3, 2)
    pl.curve(lambda x: 5 * x - 4, INK, -1.6, 3, 2, 3)
    pl.dot(2, 6, BLUE, 6)
    pl.dot(2, 0, ORANGE, 5)
    pl.dot(-1, -9, ORANGE, 6)
    pl.dot(-1, 0, BLUE, 5)
    lines_text(s, 470, 90, [('5x − 4 = A(x + 1) + B(x − 2)', INK), ('', INK), ('x = 2: orange term is 0', ORANGE),
                            ('6 = 3A  →  A = 2', BLUE), ('', INK), ('x = −1: blue term is 0', BLUE),
                            ('−9 = −3B  →  B = 3', ORANGE)], 12, 24)
    s.save('sweep-pf-roots.svg', OUT)


def pf_cases():
    checks = [(lambda x: (x + 7) / ((x - 1) * (x + 3)), lambda x: 2 / (x - 1) - 1 / (x + 3)),
              (lambda x: (x + 5) / (x - 1) ** 2, lambda x: 1 / (x - 1) + 6 / (x - 1) ** 2),
              (lambda x: (x * x + x + 2) / ((x + 1) * (x * x + 1)), lambda x: 1 / (x + 1) + 1 / (x * x + 1))]
    for f, g in checks:
        for x in (-2.5, 0, 0.5, 2, 4):
            assert abs(f(x) - g(x)) < 1e-12
    s = Svg(740, 300, 'The three cases, each with a fresh example checked by adding the pieces back. Distinct linear factors: '
                      '(x + 7)/((x − 1)(x + 3)) = 2/(x − 1) − 1/(x + 3). Repeated factor: (x + 5)/(x − 1)² = 1/(x − 1) + '
                      '6/(x − 1)², one term for each power. Irreducible quadratic: (x² + x + 2)/((x + 1)(x² + 1)) = 1/(x + 1) '
                      '+ 1/(x² + 1), the quadratic\'s numerator has the form Bx + C, here 0x + 1')
    rows = [('distinct linear', '(x − 1)(x + 3)', 'A/(x − 1) + B/(x + 3)', '(x + 7)/((x − 1)(x + 3)) = 2/(x − 1) − 1/(x + 3)', BLUE),
            ('repeated', '(x − 1)²', 'A/(x − 1) + B/(x − 1)²', '(x + 5)/(x − 1)² = 1/(x − 1) + 6/(x − 1)²', ORANGE),
            ('irreducible quadratic', '(x + 1)(x² + 1)', 'A/(x + 1) + (Bx + C)/(x² + 1)',
             '(x² + x + 2)/((x + 1)(x² + 1)) = 1/(x + 1) + 1/(x² + 1)', PURPLE)]
    s.text(30, 35, 'case', 12, GREY, 'start', 'bold')
    s.text(200, 35, 'denominator', 12, GREY, 'start', 'bold')
    s.text(370, 35, 'pieces to look for', 12, GREY, 'start', 'bold')
    for i, (c, den, shape, ex, col) in enumerate(rows):
        y = 75 + i * 75
        s.rect(20, y - 25, 700, 64, col, opacity=0.08, stroke=col)
        s.text(30, y, c, 13, col, 'start', 'bold')
        s.text(200, y, den, 13, INK, 'start')
        s.text(370, y, shape, 13, INK, 'start', 'bold')
        s.text(30, y + 26, 'e.g. ' + ex, 12, GREY, 'start')
    s.save('sweep-pf-cases.svg', OUT)


def pf_improper():
    def f(x):
        return x * x / (x - 1)
    for x in (-2, 0, 2, 3.5):
        assert abs(f(x) - (x + 1 + 1 / (x - 1))) < 1e-12
    assert abs(f(11) - 12 - 0.1) < 1e-12
    s = Svg(660, 330, 'Why the division comes first. x²/(x − 1) (blue) is the slanting line x + 1 (orange, dashed) plus a '
                      'small leftover 1/(x − 1). Far from x = 1 the leftover is tiny: at x = 11 the curve is 12.1 and the line '
                      '12, a gap of 1/10. Near x = 1 the leftover takes over and the curve shoots off')
    pl = Plot(s, 60, 290, 540, 250, (-4, 6), (-8, 10))
    frame_axes(pl, (-2, 1, 2, 4), (-4, 4, 8), 'x')
    pl.curve(lambda x: x + 1, ORANGE, -4, 6, 2, 2)
    s.line(pl.X(1), pl.Y(-8), pl.X(1), pl.Y(10), GREY, 1, '4 3')
    for a, b in ((-4, 0.89), (1.13, 6)):
        xs = [a + (b - a) * i / 200 for i in range(201)]
        pts = [(x, f(x)) for x in xs if -8 <= f(x) <= 10]
        s.path('M ' + ' L '.join(f'{pl.X(x):.1f} {pl.Y(y):.1f}' for x, y in pts), BLUE, 2.5)
    s.text(pl.X(4.5), pl.Y(5.5) + 22, 'x + 1', 13, ORANGE, 'start', 'bold')
    s.text(pl.X(2.2), pl.Y(9), 'x²/(x − 1)', 13, BLUE, 'start', 'bold')
    s.text(330, 320, 'x²/(x − 1) = x + 1 + 1/(x − 1): a whole part plus a proper remainder', 12, INK, 'middle', 'bold')
    s.save('sweep-pf-improper.svg', OUT)


# ---------------- Applications of integration ----------------

def app_between():
    assert abs(simpson(lambda x: x - x * x, 0, 1) - 1 / 6) < 1e-12
    s = Svg(620, 320, 'Area between y = x (above) and y = x² (below) from 0 to 1. One slice at x = 0.5 is a thin rectangle of '
                      'height 0.5 − 0.25 = 0.25. Adding all the slices gives 1/2 − 1/3 = 1/6 ≈ 0.167')
    pl = Plot(s, 60, 280, 320, 250, (0, 1.1), (0, 1.1))
    pl.axes((0, 0.5, 1), (0, 0.25, 0.5, 1), 'x', 'y')
    region_fill(pl, lambda x: x, lambda x: x * x, 0, 1, GREEN, 0.25)
    pl.curve(lambda x: x, BLUE, 0, 1.1, 2)
    pl.curve(lambda x: x * x, ORANGE, 0, 1.05)
    s.rect(pl.X(0.48), pl.Y(0.5), pl.X(0.52) - pl.X(0.48), pl.Y(0.25) - pl.Y(0.5), PURPLE, opacity=0.8)
    s.text(pl.X(1.05), pl.Y(1.05) - 6, 'y = x', 12, BLUE, 'end', 'bold')
    s.text(pl.X(1.0) + 4, pl.Y(0.95) + 18, 'y = x²', 12, ORANGE, 'start', 'bold')
    lines_text(s, 410, 100, [('slice at x = 0.5:', PURPLE), ('height 0.5 − 0.25 = 0.25', PURPLE), ('', INK),
                             ('total: 1/2 − 1/3 = 1/6', GREEN)], 13, 28)
    s.save('sweep-app-between.svg', OUT)


def app_revolution():
    vd = math.pi * simpson(lambda x: x ** 4, 0, 2)
    vs = 2 * math.pi * simpson(lambda x: x * x * x, 0, 2)
    assert abs(vd - 32 * math.pi / 5) < 1e-9 and round(vd, 2) == 20.11 and abs(vs - 8 * math.pi) < 1e-9
    s = Svg(740, 340, 'Two ways to slice a solid of revolution, using y = x² from 0 to 2. Left, discs: spin about the x-axis; '
                      'the slice at x = 1.5 is a disc of radius 1.5² = 2.25. Adding discs gives π ∫ x⁴ dx = 32π/5 ≈ 20.11. '
                      'Right, shells: spin about the y-axis; the slice at x = 1.5 is a thin cylinder that unrolls into a '
                      'rectangle 2π × 1.5 long and 2.25 tall. Adding shells gives 2π ∫ x · x² dx = 8π ≈ 25.13')
    pl = Plot(s, 40, 190, 300, 150, (0, 2.2), (-4.4, 4.4))
    frame_axes(pl, (1, 2), (), 'x')
    pl.curve(lambda x: x * x, BLUE, 0, 2)
    pl.curve(lambda x: -x * x, BLUE, 0, 2, 200, 1.2)
    for x in (0.5, 1, 1.5, 2):
        r = x * x
        ellipse(s, pl.X(x), pl.Y(0), 7, pl.Y(0) - pl.Y(r), GREY if x != 1.5 else ORANGE, 1.2 if x != 1.5 else 2.5,
                fill=ORANGE if x == 1.5 else 'none', op=0.3 if x == 1.5 else 0)
    s.text(190, 40, 'discs: about the x-axis', 14, ORANGE, 'middle', 'bold')
    s.text(190, 310, 'disc at x = 1.5: radius 2.25', 12, INK)
    s.text(190, 330, 'V = π ∫₀² x⁴ dx = 32π/5 ≈ 20.11', 12, ORANGE, 'middle', 'bold')
    pl = Plot(s, 420, 270, 280, 200, (-2.2, 2.2), (0, 4.4))
    frame_axes(pl, (-2, -1, 1, 2), (), 'x')
    pl.curve(lambda x: x * x, BLUE, -2, 2)
    s.line(pl.X(-1.5), pl.Y(0), pl.X(-1.5), pl.Y(2.25), PURPLE, 3)
    s.line(pl.X(1.5), pl.Y(0), pl.X(1.5), pl.Y(2.25), PURPLE, 3)
    ellipse(s, pl.X(0), pl.Y(2.25), pl.X(1.5) - pl.X(0), 10, PURPLE, 2)
    ellipse(s, pl.X(0), pl.Y(0), pl.X(1.5) - pl.X(0), 10, PURPLE, 2, '4 3')
    s.text(560, 40, 'shells: about the y-axis', 14, PURPLE, 'middle', 'bold')
    s.text(560, 310, 'shell at x = 1.5 unrolls to 2π(1.5) × 2.25', 12, INK)
    s.text(560, 330, 'V = 2π ∫₀² x · x² dx = 8π ≈ 25.13', 12, PURPLE, 'middle', 'bold')
    s.save('sweep-app-revolution.svg', OUT)


def app_arc():
    def chords(n):
        xs = [i / n for i in range(n + 1)]
        return sum(math.hypot(xs[i + 1] - xs[i], xs[i + 1] ** 2 - xs[i] ** 2) for i in range(n))
    true = math.sqrt(5) / 2 + math.log(2 + math.sqrt(5)) / 4
    assert round(true, 4) == 1.4789 and abs(simpson(lambda x: math.sqrt(1 + 4 * x * x), 0, 1) - true) < 1e-12
    assert [round(chords(n), 4) for n in (2, 4, 16)] == [1.4604, 1.4743, 1.4787]
    s = Svg(700, 320, 'Arc length of y = x² from 0 to 1, by straight pieces. 2 chords total 1.4604, 4 chords 1.4743, 16 chords '
                      '1.4787, closing in on the true length 1.4789 from ∫√(1 + 4x²) dx. Each tiny piece is the long side of '
                      'a right triangle with sides dx and dy: ds = √(dx² + dy²)')
    pl = Plot(s, 60, 280, 300, 240, (0, 1.05), (0, 1.05))
    pl.axes((0, 0.5, 1), (0, 0.5, 1), 'x', 'y')
    pl.curve(lambda x: x * x, INK, 0, 1, 200, 1.2)
    xs = [i / 4 for i in range(5)]
    s.path('M ' + ' L '.join(f'{pl.X(x):.1f} {pl.Y(x * x):.1f}' for x in xs), ORANGE, 2.5)
    for x in xs:
        pl.dot(x, x * x, ORANGE, 4)
    a, b = 0.5, 0.75
    s.line(pl.X(a), pl.Y(a * a), pl.X(b), pl.Y(a * a), BLUE, 2)
    s.line(pl.X(b), pl.Y(a * a), pl.X(b), pl.Y(b * b), GREEN, 2)
    s.text((pl.X(a) + pl.X(b)) / 2, pl.Y(a * a) + 15, 'dx', 12, BLUE, 'middle', 'bold')
    s.text(pl.X(b) + 5, (pl.Y(a * a) + pl.Y(b * b)) / 2, 'dy', 12, GREEN, 'start', 'bold')
    lines_text(s, 400, 80, [('2 chords:   1.4604', GREY), ('4 chords:   1.4743', ORANGE), ('16 chords: 1.4787', GREY),
                            ('true:          1.4789', INK), ('', INK), ('ds = √(dx² + dy²)', PURPLE),
                            ('   = √(1 + (dy/dx)²) dx', PURPLE)], 13, 26)
    s.save('sweep-app-arc.svg', OUT)


def app_average():
    assert abs(simpson(lambda x: x * x, 0, 3) / 3 - 3) < 1e-12 and (0 + 9) / 2 == 4.5
    s = Svg(660, 320, 'Average value of x² on [0, 3]. The area under the curve is 9. A rectangle of the same area over the '
                      'same width 3 has height 9 ÷ 3 = 3: that is the average value. The average of the two endpoints, '
                      '(0 + 9)/2 = 4.5, is too high, because the curve spends most of the interval low down')
    pl = Plot(s, 60, 280, 380, 240, (0, 3.2), (0, 9.5))
    pl.axes((0, 1, 2, 3), (0, 3, 4.5, 9), 'x', 'y')
    s.rect(pl.X(0), pl.Y(3), pl.X(3) - pl.X(0), pl.Y(0) - pl.Y(3), GREEN, opacity=0.2, stroke=GREEN, width=1.5)
    region_fill(pl, lambda x: x * x, lambda x: 0, 0, 3, BLUE, 0.18)
    pl.curve(lambda x: x * x, INK, 0, 3.08)
    s.line(pl.X(0), pl.Y(4.5), pl.X(3), pl.Y(4.5), RED, 1.5, '5 4')
    s.text(pl.X(3) + 6, pl.Y(4.5) + 4, 'endpoint average 4.5', 12, RED, 'start', 'bold')
    s.text(pl.X(3) + 6, pl.Y(3) + 4, 'average value 3', 12, GREEN, 'start', 'bold')
    s.text(330, 312, 'same area: 9 under the curve = 3 × 3 rectangle', 12, INK, 'middle', 'bold')
    s.save('sweep-app-average.svg', OUT)


def app_probability():
    def f(x):
        return math.exp(-x)
    p12 = simpson(f, 1, 2)
    assert abs(p12 - (math.exp(-1) - math.exp(-2))) < 1e-12 and round(p12, 4) == 0.2325
    assert abs(simpson(f, 0, 40, 8000) - 1) < 1e-9
    s = Svg(660, 300, 'Probability as area, for the waiting-time density f(x) = e^(−x). The whole area under the curve is 1. '
                      'The chance the wait is between 1 and 2 is the shaded area, e^(−1) − e^(−2) = 0.2325. The chance of '
                      'exactly 1 is the area of a line with no width: 0')
    pl = Plot(s, 60, 250, 520, 190, (0, 5), (0, 1.05))
    pl.axes((0, 1, 2, 3, 4, 5), (0, 1), 'x', 'f(x)')
    region_fill(pl, f, lambda x: 0, 0, 5, BLUE, 0.08)
    region_fill(pl, f, lambda x: 0, 1, 2, ORANGE, 0.5)
    pl.curve(f, INK, 0, 5)
    s.text(pl.X(1.5), pl.Y(0.1), '0.2325', 13, INK, 'middle', 'bold')
    s.text(pl.X(3.4), pl.Y(0.5), 'total area under the curve = 1', 12, BLUE, 'middle', 'bold')
    s.text(pl.X(1) - 4, pl.Y(0.6), 'P(X = 1) = 0', 11, RED, 'end', 'bold')
    s.line(pl.X(1), pl.Y(0), pl.X(1), pl.Y(math.exp(-1)), RED, 1.5)
    s.save('sweep-app-probability.svg', OUT)


# ---------------- Partial derivatives ----------------

def pd_surface():
    def f(x, y):
        return x * x + 3 * x * y + y * y
    assert f(1, 2) == 11
    s = Svg(620, 360, 'The surface z = x² + 3xy + y² over the square from −2 to 2 in x and y, drawn as a mesh. Each point '
                      '(x, y) on the floor has its own height; above (1, 2) the height is 1 + 6 + 4 = 11. Walking along x '
                      'and walking along y give different slopes')
    p = Proj3(s, 300, 205, 58)
    sc = 0.12
    n = 8
    g = [-2 + 4 * i / n for i in range(n + 1)]
    for x in g:
        pts = [p.P((x, y, sc * f(x, y))) for y in [-2 + 4 * j / 40 for j in range(41)]]
        s.path('M ' + ' L '.join(f'{a:.1f} {b:.1f}' for a, b in pts), BLUE, 1.2)
    for y in g:
        pts = [p.P((x, y, sc * f(x, y))) for x in [-2 + 4 * j / 40 for j in range(41)]]
        s.path('M ' + ' L '.join(f'{a:.1f} {b:.1f}' for a, b in pts), ORANGE, 1.2)
    p.seg((1, 2, 0), (1, 2, sc * 11), GREEN, 2, '4 3')
    p.dot((1, 2, sc * 11), GREEN, 6)
    p.dot((1, 2, 0), GREEN, 4)
    p.label((1, 2, sc * 11), 'height 11 above (1, 2)', 10, -6, 12, GREEN, 'start')
    s.text(310, 340, 'blue lines: x fixed, y varies;  orange lines: y fixed, x varies  (heights scaled by 0.12)', 11, GREY)
    s.save('sweep-pd-surface.svg', OUT)


def pd_slices():
    def f(x, y):
        return x * x + 3 * x * y + y * y
    sx = (f(1 + 1e-6, 2) - f(1, 2)) / 1e-6
    sy = (f(1, 2 + 1e-6) - f(1, 2)) / 1e-6
    assert abs(sx - 8) < 1e-4 and abs(sy - 7) < 1e-4
    s = Svg(720, 320, 'Partial derivatives are slopes of slices. Hold y = 2: the slice is x² + 6x + 4, and at x = 1 its slope '
                      'is 2(1) + 3(2) = 8, which is ∂f/∂x. Hold x = 1: the slice is 1 + 3y + y², and at y = 2 its slope is '
                      '3(1) + 2(2) = 7, which is ∂f/∂y')
    s.h = 340
    for n, (title, g, var, m, col) in enumerate([('hold y = 2: x² + 6x + 4', lambda x: x * x + 6 * x + 4, 'x', 8, ORANGE),
                                                 ('hold x = 1: 1 + 3y + y²', lambda y: 1 + 3 * y + y * y, 'y', 7, BLUE)]):
        ox = 50 + n * 350
        c = 1 if var == 'x' else 2
        pl = Plot(s, ox, 260, 280, 200, (c - 1.5, c + 1.5), (0, 25))
        pl.axes((c - 1, c, c + 1), (0, 11, 20), var, 'f')
        pl.curve(g, col, c - 1.5, c + 1.5)
        pl.curve(lambda t: 11 + m * (t - c), GREEN, c - 0.7, c + 0.7, 2, 2.5)
        pl.dot(c, 11, INK, 5)
        s.text(ox + 140, 40, title, 13, col, 'middle', 'bold')
        s.text(ox + 140, 322, f'slope at {var} = {c}: {m}  =  ∂f/∂{var}', 13, GREEN, 'middle', 'bold')
    s.save('sweep-pd-slices.svg', OUT)


def pd_gradient():
    def f(x, y):
        return x * x + 3 * x * y + y * y
    g = (8, 7)
    assert round(math.hypot(*g), 2) == 10.63
    tangent = (7, -8)
    assert g[0] * tangent[0] + g[1] * tangent[1] == 0
    assert abs((f(1 + 7e-6, 2 - 8e-6) - 11)) < 1e-8
    s = Svg(640, 340, 'Contour map of f = x² + 3xy + y² with level curves 5, 8, 11, 14 and 17. At (1, 2), on the curve f = 11, '
                      'the gradient (8, 7) points straight across the contours, the steepest way uphill, with slope √(64 + 49) '
                      '≈ 10.6. Walking along the contour (direction (7, −8)) the height does not change at first')
    pl = Plot(s, 60, 300, 300, 260, (0, 3), (0, 3))
    pl.axes((0, 1, 2, 3), (0, 1, 2, 3), 'x', 'y')
    for lv, col in ((5, LIGHT), (8, LIGHT), (11, BLUE), (14, LIGHT), (17, LIGHT)):
        contour(pl, f, lv, col if lv == 11 else GREY, 2.5 if lv == 11 else 1.2, 90, 90)
    for lv, (x, y) in ((5, (0.2, 1.9)), (8, (0.25, 2.45)), (14, (1.6, 2.1)), (17, (2.2, 1.85))):
        s.text(pl.X(x), pl.Y(y), str(lv), 10, GREY)
    pl.dot(1, 2, INK, 5)
    parrow(pl, (1, 2), (1 + 0.08 * 8, 2 + 0.08 * 7), RED, 3)
    parrow(pl, (1, 2), (1 + 0.05 * 7, 2 - 0.05 * 8), GREEN, 2)
    lines_text(s, 400, 90, [('∇f(1, 2) = (8, 7)', RED), ('steepest slope √113 ≈ 10.6', RED), ('', INK),
                            ('blue: contour f = 11', BLUE), ('green: along the contour,', GREEN),
                            ('(7, −8) · (8, 7) = 0', GREEN)], 13, 26)
    s.save('sweep-pd-gradient.svg', OUT)


def pd_descent():
    def run(eta, n=6):
        w, path = (4.0, 2.0), [(4.0, 2.0)]
        for _ in range(n):
            w = (w[0] - eta * 2 * w[0], w[1] - eta * 8 * w[1])
            path.append(w)
        return path
    a, b = run(0.1), run(0.3, 4)
    assert [tuple(round(v, 4) for v in p) for p in a[:3]] == [(4, 2), (3.2, 0.4), (2.56, 0.08)]
    assert [tuple(round(v, 4) for v in p) for p in b[:3]] == [(4, 2), (1.6, -2.8), (0.64, 3.92)]
    s = Svg(740, 330, 'Gradient descent on the bowl L = w₁² + 4w₂², starting at (4, 2). Each step moves by −η∇L = −η(2w₁, 8w₂). '
                      'Left, η = 0.1: (4, 2), (3.2, 0.4), (2.56, 0.08), … heading into the bottom. Right, η = 0.3: (4, 2), '
                      '(1.6, −2.8), (0.64, 3.92), … the steep w₂ direction overshoots further every time and the steps fly '
                      'off')

    def L(x, y):
        return x * x + 4 * y * y
    for n, (title, path, col) in enumerate([('η = 0.1: settles', a, GREEN), ('η = 0.3: overshoots', b, RED)]):
        ox = 50 + n * 360
        pl = Plot(s, ox, 290, 290, 240, (-5, 5), (-6, 6))
        frame_axes(pl, (-4, 4), (-4, 4), 'w₁', 'w₂')
        for lv in (4, 16, 36, 64):
            contour(pl, L, lv, LIGHT if lv != 16 else GREY, 1.2, 80, 80)
        for p_, q_ in zip(path, path[1:]):
            if max(abs(q_[0]), abs(q_[1])) < 6:
                parrow(pl, p_, q_, col, 2.2)
        for p_ in path:
            if max(abs(p_[0]), abs(p_[1])) < 6:
                pl.dot(*p_, col, 4)
        s.text(ox + 145, 35, title, 14, col, 'middle', 'bold')
    s.save('sweep-pd-descent.svg', OUT)


def pd_mixed():
    x, y, h = 2.0, 0.5, 1e-4

    def f(x, y):
        return x * math.sin(y)
    fxy = (f(x + h, y + h) - f(x + h, y - h) - f(x - h, y + h) + f(x - h, y - h)) / (4 * h * h)
    assert abs(fxy - math.cos(0.5)) < 1e-6 and round(math.cos(0.5), 4) == 0.8776
    s = Svg(700, 300, 'Order does not matter, shown on f = x sin y. Going x first: ∂f/∂x = sin y, then ∂/∂y gives cos y. Going '
                      'y first: ∂f/∂y = x cos y, then ∂/∂x gives cos y. Both routes arrive at cos y; at (2, 0.5) that is '
                      '0.8776, and a numerical check of the mixed partial gives the same')
    box(s, 270, 20, 160, 48, 'f = x sin y', INK)
    box(s, 60, 120, 180, 48, '∂f/∂x = sin y', BLUE)
    box(s, 460, 120, 180, 48, '∂f/∂y = x cos y', ORANGE)
    box(s, 270, 220, 160, 48, 'cos y', GREEN)
    for (a, b, c, d, col, t, tx, ty) in ((300, 68, 180, 120, BLUE, '∂/∂x', 220, 90), (400, 68, 520, 120, ORANGE, '∂/∂y', 480, 90),
                                         (180, 168, 300, 220, BLUE, 'then ∂/∂y', 200, 205),
                                         (520, 168, 400, 220, ORANGE, 'then ∂/∂x', 500, 205)):
        arrow(s, a, b, c, d, col, 2.2)
        s.text(tx, ty, t, 12, col, 'middle', 'bold')
    s.text(350, 292, 'at (2, 0.5): cos 0.5 = 0.8776 either way', 13, GREEN, 'middle', 'bold')
    s.save('sweep-pd-mixed.svg', OUT)


def pd_chain_paths():
    t = 1.0
    x, y = t, t * t
    fx, fy = 2 * x + 3 * y, 3 * x + 2 * y
    dzdt = fx * 1 + fy * 2 * t
    direct = 2 * t + 9 * t * t + 4 * t ** 3
    assert (fx, fy, dzdt, direct) == (5, 5, 15, 15)
    s = Svg(700, 300, 'The multivariable chain rule as two paths, for z = x² + 3xy + y² with x = t and y = t², at t = 1. Path '
                      'through x: ∂z/∂x × dx/dt = 5 × 1 = 5. Path through y: ∂z/∂y × dy/dt = 5 × 2 = 10. Add the paths: '
                      'dz/dt = 15. Check: z = t² + 3t³ + t⁴ has derivative 2 + 9 + 4 = 15 at t = 1')
    box(s, 40, 120, 110, 50, 't = 1', GREY)
    box(s, 280, 40, 130, 50, 'x = t = 1', BLUE)
    box(s, 280, 200, 130, 50, 'y = t² = 1', ORANGE)
    box(s, 540, 120, 120, 50, 'z', GREEN)
    for (a, b, c, d, col, txt, tx, ty) in ((150, 135, 280, 70, BLUE, 'dx/dt = 1', 200, 90),
                                           (150, 155, 280, 220, ORANGE, 'dy/dt = 2t = 2', 205, 210),
                                           (410, 70, 540, 135, BLUE, '∂z/∂x = 2x + 3y = 5', 480, 85),
                                           (410, 220, 540, 155, ORANGE, '∂z/∂y = 3x + 2y = 5', 480, 215)):
        arrow(s, a, b, c, d, col, 2.2)
        s.text(tx, ty, txt, 11, col, 'middle', 'bold')
    s.text(350, 285, 'dz/dt = 5 × 1 + 5 × 2 = 15   (multiply along a path, add across paths)', 13, GREEN, 'middle', 'bold')
    s.save('sweep-pd-chain-paths.svg', OUT)


# ---------------- Multiple integrals ----------------

def mi_columns():
    nx, ny = 4, 6
    dx, dy = 2 / nx, 3 / ny
    tot = sum((dx * (i + 0.5)) * (dy * (j + 0.5)) * dx * dy for i in range(nx) for j in range(ny))
    assert abs(tot - 9) < 1e-12
    s = Svg(640, 360, 'Volume under the surface z = xy over the rectangle 0 ≤ x ≤ 2, 0 ≤ y ≤ 3, built from 24 columns. Each '
                      'column stands on a small rectangle 0.5 by 0.5 of area dA = 0.25 and is as tall as the surface at its '
                      'centre. The columns add to 9.0, the double integral')
    p = Proj3(s, 170, 270, 80)
    sc = 0.35
    p.axes(3.3, True)
    cells = sorted(((i, j) for i in range(nx) for j in range(ny)), key=lambda c: (c[0], c[1]))
    for i, j in cells:
        x0, y0 = dx * i, dy * j
        x1, y1 = x0 + dx, y0 + dy
        z = sc * (x0 + dx / 2) * (y0 + dy / 2)
        p.poly([(x1, y0, 0), (x1, y1, 0), (x1, y1, z), (x1, y0, z)], BLUE, 0.35, 0.8)
        p.poly([(x0, y1, 0), (x1, y1, 0), (x1, y1, z), (x0, y1, z)], BLUE, 0.22, 0.8)
        p.poly([(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], ORANGE, 0.55, 0.8)
    s.text(500, 80, '24 columns', 14, INK, 'middle', 'bold')
    s.text(500, 104, 'each base dA = 0.25', 12, GREY)
    s.text(500, 128, 'height = xy at its centre', 12, GREY)
    s.text(500, 160, 'total volume = 9', 15, GREEN, 'middle', 'bold')
    s.save('sweep-mi-columns.svg', OUT)


def mi_iterated():
    for y in (1, 2, 3):
        assert abs(simpson(lambda x: x * y, 0, 2) - 2 * y) < 1e-12
    assert abs(simpson(lambda y: 2 * y, 0, 3) - 9) < 1e-12
    s = Svg(720, 320, 'Iterated integration for ∫∫ xy over 0 ≤ x ≤ 2, 0 ≤ y ≤ 3. Left, the inner integral: hold y fixed, say '
                      'y = 2; the slice is the line 2x from x = 0 to 2, with area 4 = 2y. Right, the outer integral: those '
                      'slice areas 2y, added up for y from 0 to 3, give 9')
    pl = Plot(s, 50, 260, 280, 200, (0, 2.2), (0, 6.5))
    pl.axes((0, 1, 2), (0, 2, 4, 6), 'x', 'xy')
    for y, col in ((1, LIGHT), (2, BLUE), (3, LIGHT)):
        if y == 2:
            region_fill(pl, lambda x: 2 * x, lambda x: 0, 0, 2, BLUE, 0.25)
        pl.curve(lambda x, y=y: x * y, BLUE if y == 2 else GREY, 0, 2, 2, 2.5 if y == 2 else 1.2)
        s.text(pl.X(2) + 6, pl.Y(2 * y) + 4, f'y = {y}', 11, BLUE if y == 2 else GREY, 'start')
    s.text(pl.X(1.4), pl.Y(0.8), 'area 4', 13, BLUE, 'middle', 'bold')
    s.text(190, 40, 'inner: ∫₀² xy dx = 2y', 14, BLUE, 'middle', 'bold')
    pl = Plot(s, 420, 260, 260, 200, (0, 3.3), (0, 6.5))
    pl.axes((0, 1, 2, 3), (0, 2, 4, 6), 'y', '2y')
    region_fill(pl, lambda y: 2 * y, lambda y: 0, 0, 3, GREEN, 0.25)
    pl.curve(lambda y: 2 * y, GREEN, 0, 3, 2)
    pl.dot(2, 4, BLUE, 5)
    s.text(pl.X(2.2), pl.Y(1.2), 'area 9', 13, GREEN, 'middle', 'bold')
    s.text(550, 40, 'outer: ∫₀³ 2y dy = 9', 14, GREEN, 'middle', 'bold')
    s.save('sweep-mi-iterated.svg', OUT)


def mi_region():
    s = Svg(560, 320, 'The region under y = x² from x = 0 to 2, sliced vertically. For a fixed x, say x = 1.2, y runs from 0 '
                      'up to x² = 1.44: those are the inner limits. Then x runs from 0 to 2: the outer limits, which are plain '
                      'numbers')
    assert round(1.2 ** 2, 2) == 1.44
    pl = Plot(s, 60, 280, 320, 240, (0, 2.2), (0, 4.4))
    pl.axes((0, 1, 1.2, 2), (0, 1.44, 4), 'x', 'y')
    region_fill(pl, lambda x: x * x, lambda x: 0, 0, 2, BLUE, 0.18)
    pl.curve(lambda x: x * x, INK, 0, 2.1)
    s.line(pl.X(2), pl.Y(0), pl.X(2), pl.Y(4), GREY, 1.2)
    s.rect(pl.X(1.17), pl.Y(1.44), pl.X(1.23) - pl.X(1.17), pl.Y(0) - pl.Y(1.44), ORANGE, opacity=0.85)
    lines_text(s, 400, 90, [('inner, for fixed x:', ORANGE), ('y from 0 to x²', ORANGE), ('', INK),
                            ('outer:', BLUE), ('x from 0 to 2', BLUE)], 13, 26)
    s.save('sweep-mi-region.svg', OUT)


def mi_order():
    n = 400
    h = 1 / n
    tot = sum(math.exp(((j + 0.5) * h) ** 2) * ((j + 0.5) * h) * h for j in range(n))
    assert abs(tot - (math.e - 1) / 2) < 1e-5 and round((math.e - 1) / 2, 4) == 0.8591
    s = Svg(700, 320, 'The same triangle, above the line y = x inside the unit square, sliced two ways. Left, vertical strips: '
                      'for each x, y runs from x up to 1; the inner integral of e^(y²) dy has no formula. Right, horizontal '
                      'strips: for each y, x runs from 0 to y; the inner integral just gives y, leaving ∫ y e^(y²) dy = '
                      '(e − 1)/2 ≈ 0.859')
    for n_, (title, col) in enumerate([('vertical: y from x to 1', RED), ('horizontal: x from 0 to y', GREEN)]):
        ox = 60 + n_ * 340
        pl = Plot(s, ox, 270, 220, 220, (0, 1), (0, 1))
        pl.axes((0, 1), (0, 1), 'x', 'y')
        region_fill(pl, lambda x: 1, lambda x: x, 0, 1, col, 0.15)
        s.line(pl.X(0), pl.Y(0), pl.X(1), pl.Y(1), INK, 1.5)
        for k in range(1, 6):
            t = k / 6
            if n_ == 0:
                s.line(pl.X(t), pl.Y(t), pl.X(t), pl.Y(1), col, 2)
            else:
                s.line(pl.X(0), pl.Y(t), pl.X(t), pl.Y(t), col, 2)
        s.text(ox + 110, 35, title, 13, col, 'middle', 'bold')
    s.text(170, 305, 'stuck: ∫ e^(y²) dy has no formula', 12, RED, 'middle', 'bold')
    s.text(510, 305, '∫ y e^(y²) dy = (e − 1)/2 ≈ 0.859', 12, GREEN, 'middle', 'bold')
    s.save('sweep-mi-order.svg', OUT)


def mi_polar():
    dth = math.pi / 6
    small = (1 ** 2 - 0.5 ** 2) / 2 * dth
    big = (2 ** 2 - 1.5 ** 2) / 2 * dth
    assert abs(small - 0.75 * 0.5 * dth) < 1e-12 and abs(big - 1.75 * 0.5 * dth) < 1e-12
    assert round(small, 3) == 0.196 and round(big, 3) == 0.458
    s = Svg(640, 340, 'Why polar area has an extra r. The disc of radius 2 is cut into rings 0.5 wide and wedges of angle π/6. '
                      'A patch near the middle (r from 0.5 to 1) has area 0.196; a patch further out (r from 1.5 to 2) has area '
                      '0.458, though both span the same dr and dθ. Each patch is about r dr dθ: 0.75 × 0.5 × π/6 and '
                      '1.75 × 0.5 × π/6')
    f = Frame(s, 200, 180, 70)
    for r in (0.5, 1, 1.5, 2):
        f.circ((0, 0), r, GREY, 1.2)
    for k in range(12):
        a = k * 30
        f.seg((0, 0), on_circle(a, 2), GREY, 1.2)

    def patch(r1, r2, a1, a2, col):
        pts = [on_circle(a1 + (a2 - a1) * i / 20, r2) for i in range(21)] + \
              [on_circle(a2 - (a2 - a1) * i / 20, r1) for i in range(21)]
        fpoly(f, pts, col, 0.45, 1.5)
    patch(0.5, 1, 30, 60, BLUE)
    patch(1.5, 2, 30, 60, ORANGE)
    lines_text(s, 400, 90, [('same dr = 0.5, dθ = π/6', INK), ('', INK), ('inner patch: 0.196', BLUE),
                            ('   ≈ 0.75 × 0.5 × π/6', BLUE), ('outer patch: 0.458', ORANGE),
                            ('   ≈ 1.75 × 0.5 × π/6', ORANGE), ('', INK), ('dA = r dr dθ', GREEN)], 13, 26)
    s.save('sweep-mi-polar.svg', OUT)


# ---------------- Optimisation ----------------

def opt_flat():
    def f(x, y):
        return 9 - x * x - 2 * y * y
    s = Svg(640, 330, 'A hill f = 9 − x² − 2y², drawn as contours (heights 1, 3, 5, 7) with gradient arrows (−2x, −4y). The '
                      'arrows point uphill towards the top and get shorter as they get closer; at the top, (0, 0), the gradient '
                      'is (0, 0): level in every direction')
    pl = Plot(s, 60, 300, 300, 260, (-3, 3), (-2.2, 2.2))
    frame_axes(pl, (-2, 2), (-2, 2), 'x', 'y')
    for lv in (1, 3, 5, 7):
        contour(pl, f, lv, GREY, 1.2, 80, 80)
    for x in (-2, -1, 1, 2):
        for y in (-1.5, 0, 1.5):
            gx, gy = -2 * x, -4 * y
            parrow(pl, (x, y), (x + 0.12 * gx, y + 0.12 * gy), RED, 1.8)
    for y in (-1.5, 1.5):
        parrow(pl, (0, y), (0, y - 0.12 * 4 * y), RED, 1.8)
    pl.dot(0, 0, GREEN, 6)
    s.text(pl.X(0) + 8, pl.Y(0) - 8, '∇f = (0, 0)', 12, GREEN, 'start', 'bold')
    lines_text(s, 400, 100, [('∇f = (−2x, −4y)', RED), ('arrows point uphill', RED), ('', INK),
                             ('at the top (0, 0):', GREEN), ('both partials are 0', GREEN)], 13, 26)
    assert (-2 * 0, -4 * 0) == (0, 0)
    s.save('sweep-opt-flat.svg', OUT)


def opt_saddle():
    s = Svg(620, 360, 'The saddle z = x² − y². Along the x-axis (orange) the surface is a valley, curving up: z = x². Along the '
                      'y-axis (blue) it is a ridge, curving down: z = −y². At the origin both slopes are 0, and it is the '
                      'lowest point one way and the highest the other')
    p = Proj3(s, 310, 190, 55)
    sc = 0.45
    g = [-2 + 4 * i / 8 for i in range(9)]
    for x in g:
        pts = [p.P((x, y, sc * (x * x - y * y))) for y in [-2 + 4 * j / 40 for j in range(41)]]
        s.path('M ' + ' L '.join(f'{a:.1f} {b:.1f}' for a, b in pts), LIGHT, 1.2)
    for y in g:
        pts = [p.P((x, y, sc * (x * x - y * y))) for x in [-2 + 4 * j / 40 for j in range(41)]]
        s.path('M ' + ' L '.join(f'{a:.1f} {b:.1f}' for a, b in pts), LIGHT, 1.2)
    pts = [p.P((x, 0, sc * x * x)) for x in [-2 + 4 * j / 40 for j in range(41)]]
    s.path('M ' + ' L '.join(f'{a:.1f} {b:.1f}' for a, b in pts), ORANGE, 3)
    pts = [p.P((0, y, -sc * y * y)) for y in [-2 + 4 * j / 40 for j in range(41)]]
    s.path('M ' + ' L '.join(f'{a:.1f} {b:.1f}' for a, b in pts), BLUE, 3)
    p.dot((0, 0, 0), GREEN, 6)
    p.label((2, 0, sc * 4), 'along x: valley, z = x²', -10, 0, 12, ORANGE, 'end')
    p.label((0, 2, -sc * 4), 'along y: ridge, z = −y²', 10, 4, 12, BLUE, 'start')
    s.text(310, 345, 'both partials are 0 at the origin, yet it is neither a max nor a min', 12, GREEN, 'middle', 'bold')
    s.save('sweep-opt-saddle.svg', OUT)


def opt_discriminant():
    cases = [('x² + y²', lambda x, y: x * x + y * y, (2, 2, 0), 'D = 4 > 0, fₓₓ > 0: minimum', GREEN),
             ('−x² − y²', lambda x, y: -x * x - y * y, (-2, -2, 0), 'D = 4 > 0, fₓₓ < 0: maximum', BLUE),
             ('x² − y²', lambda x, y: x * x - y * y, (2, -2, 0), 'D = −4 < 0: saddle', RED)]
    Ds = [a * b - c * c for _, _, (a, b, c), _, _ in cases]
    assert Ds == [4, 4, -4]
    s = Svg(740, 300, 'The second derivative test on three surfaces at the origin, drawn as contour maps. x² + y²: rings, '
                      'D = 2 × 2 − 0 = 4, positive, and fₓₓ = 2 is positive: a minimum. −x² − y²: rings again, D = 4 is '
                      'positive but fₓₓ = −2 is negative: a maximum. x² − y²: crossing hyperbolas, D = 2 × (−2) − 0 = −4, '
                      'negative: a saddle')
    for n, (name, f, _, note, col) in enumerate(cases):
        ox = 40 + n * 240
        pl = Plot(s, ox, 240, 190, 190, (-2, 2), (-2, 2))
        frame_axes(pl, (), (), 'x', 'y')
        for lv in ((0.5, 1.5, 3) if n < 2 else (-2, -0.75, 0.75, 2)):
            contour(pl, f, lv if n != 1 else -lv, col, 1.4, 80, 80)
        if n == 2:
            pl.curve(lambda x: x, LIGHT, -2, 2, 2, 1)
            pl.curve(lambda x: -x, LIGHT, -2, 2, 2, 1)
        pl.dot(0, 0, INK, 4)
        s.text(ox + 95, 35, name, 15, col, 'middle', 'bold')
        s.text(ox + 95, 275, note, 12, col, 'middle', 'bold')
    s.save('sweep-opt-discriminant.svg', OUT)


def opt_lagrange():
    def f(x, y):
        return x * y
    assert f(5, 5) == 25 and (5, 5) == (5 * 1, 5 * 1)
    for x in (2, 3, 4, 6, 8):
        assert f(x, 10 - x) < 25
    s = Svg(660, 340, 'Lagrange multipliers for maximise xy on the line x + y = 10. The contours xy = 9, 16 and 25 are drawn. '
                      'The line crosses the lower contours, so you can still climb along it; it just touches xy = 25 at (5, 5). '
                      'There the gradients are parallel: ∇f = (y, x) = (5, 5) and ∇g = (1, 1), so ∇f = 5∇g')
    pl = Plot(s, 60, 300, 300, 260, (0, 10.5), (0, 10.5))
    pl.axes((0, 2, 5, 8, 10), (0, 2, 5, 8, 10), 'x', 'y')
    for c, col in ((9, LIGHT), (16, LIGHT), (25, BLUE)):
        pl.curve(lambda x, c=c: c / x, GREY if c != 25 else BLUE, c / 10.5, 10.5, 200, 1.3 if c != 25 else 2.5)
    pl.curve(lambda x: 10 - x, ORANGE, 0, 10, 2, 2.5)
    pl.dot(5, 5, GREEN, 6)
    parrow(pl, (5, 5), (6.5, 6.5), RED, 3)
    parrow(pl, (5, 5), (5.6, 5.6), PURPLE, 3)
    s.text(pl.X(9.8), pl.Y(0.6) - 6, 'x + y = 10', 12, ORANGE, 'end', 'bold')
    s.text(pl.X(2.2), pl.Y(9.5), 'xy = 25', 12, BLUE, 'start', 'bold')
    lines_text(s, 400, 90, [('at (5, 5):', INK), ('∇f = (y, x) = (5, 5)', RED), ('∇g = (1, 1)', PURPLE),
                            ('∇f = 5 ∇g: parallel', GREEN), ('', INK), ('xy = 25, the most', BLUE),
                            ('the line can reach', BLUE)], 13, 26)
    s.save('sweep-opt-lagrange.svg', OUT)


if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    number_systems()
    variables()
    algebraic_manipulation()
    standard_form()
    bases_intro()
    binary_places()
    decimal_nines()
    hex_nibbles()
    indices_logs()
    sets()
    linear_equations()
    why_discrete()
    logic()
    proof_counterexample()
    sets_relations()
    induction()
    combinatorics()
    graphs()
    number_theory()
    angles_parallel()
    triangles()
    constructions()
    circle_theorems()
    tangents()
    coordinate_geometry()
    trig_ratios()
    trig_unit_circle()
    trig_rules()
    bearings()
    hyperbolic()
    plane_shapes()
    solids()
    latitude_longitude()
    lines_planes()
    hyperboloid()
    la_system()
    la_rowcol()
    la_det_area()
    la_cofactor()
    la_inverse()
    la_solve()
    vec_lerp_pieces()
    vec_affine()
    vec_cross_cover()
    vec_bars()
    ge_stages()
    ge_outcomes()
    vs_independence()
    vs_rank_nullity()
    lt_function()
    lt_linearity()
    lt_columns()
    lt_composition()
    eig_definition()
    eig_worked()
    eig_diagonalise()
    st_averages()
    st_grouped()
    st_squares()
    st_ss_curve()
    pr_sample_space()
    pr_addition()
    pr_conditional()
    pr_screening()
    dist_expectation()
    dist_normal()
    inf_intervals()
    mk_weather()
    mk_walks()
    mk_queue()
    calc_ftc()
    calc_closing_in()
    calc_hole()
    calc_three_moves()
    calc_limit_fails()
    calc_inf_minus_inf()
    calc_indeterminate()
    calc_squeeze()
    calc_discontinuities()
    calc_ivt()
    calc_eps_game()
    calc_eps_strategy()
    calc_secant()
    calc_square()
    calc_linear_approx()
    calc_sin_slopes()
    calc_product_rect()
    calc_chain_nudge()
    calc_ladder()
    calc_critical()
    int_two_definitions()
    int_ftc_heights()
    int_gaussian()
    int_parts_area()
    pf_split()
    pf_roots()
    pf_cases()
    pf_improper()
    app_between()
    app_revolution()
    app_arc()
    app_average()
    app_probability()
    pd_surface()
    pd_slices()
    pd_gradient()
    pd_descent()
    pd_mixed()
    pd_chain_paths()
    mi_columns()
    mi_iterated()
    mi_region()
    mi_order()
    mi_polar()
    opt_flat()
    opt_saddle()
    opt_discriminant()
    opt_lagrange()
    print('maths sweep: all numbers checked, pictures written')
