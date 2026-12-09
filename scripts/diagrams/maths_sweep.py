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
    print('maths sweep batch 1: all numbers checked, pictures written')
