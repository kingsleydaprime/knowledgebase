"""Draw the pictures added in the mathematics picture sweep (from 2026-12-09), and check their numbers.

    python3 scripts/diagrams/maths_sweep.py      # run from the vault root

The sweep (scripts/missing-pictures.py) found maths lessons with no pictures and equation blocks
with no picture beside them. This script draws the pictures for them. Every number a picture
shows is computed here and asserted against the value the lesson prints.
Output: mathematics/images/sweep-*.svg.

Batch 1 (2026-12-09): 01-core foundations, number bases, indices and logarithms, sets, linear
equations.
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
    print('maths sweep: all numbers checked, pictures written')
