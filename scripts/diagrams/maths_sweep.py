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
    print('maths sweep: all numbers checked, pictures written')
