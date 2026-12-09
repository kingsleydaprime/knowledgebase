"""Draw the pictures for mathematics picture sweep batch 7 (numerical methods), and check their numbers.

    python3 scripts/diagrams/maths_sweep7.py      # run from the vault root

Batch 7 is 07-applied-and-computational/01-numerical-methods. It lives in its own file because
maths_sweep.py (batches 1-6) is already over 5,000 lines; the helpers are imported from there.
Every number a picture shows is computed here (plain Python floats, the same IEEE doubles the
lessons talk about) and asserted against the value the lesson prints.
Output: mathematics/images/sweep-num-*, sweep-root-*, sweep-ls-*, sweep-eig-*, sweep-interp-*.

Batch 7a (2026-12-09): why numerical methods, floating point, root finding, linear systems,
eigenvalues, interpolation.
"""
import math
import os
import sys
from fractions import Fraction as Fr

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from svgkit import INK, Svg  # noqa: E402
from maths_sweep import (BLUE, GREEN, GREY, LIGHT, ORANGE, OUT, PURPLE, RED, Plot, arrow, box,  # noqa: E402
                         sup)

EPS = 2.0 ** -52


def close(a, b, tol):
    return abs(a - b) <= tol


def poly(pl, pts, col, w=2.5, dash=None):
    d = 'M ' + ' L '.join(f'{pl.X(x):.1f} {pl.Y(y):.1f}' for x, y in pts)
    pl.s.path(d, col, w, dash=dash)


def xticks(pl, vals, labels):
    for v, t in zip(vals, labels):
        pl.s.line(pl.X(v), pl.y0, pl.X(v), pl.y0 + 5)
        pl.s.text(pl.X(v), pl.y0 + 18, t, 11, GREY)


def yticks(pl, vals, labels):
    for v, t in zip(vals, labels):
        pl.s.line(pl.x0 - 5, pl.Y(v), pl.x0, pl.Y(v))
        pl.s.text(pl.x0 - 8, pl.Y(v) + 4, t, 11, GREY, 'end')


def grid(s, x, y, M, cell, col, fmt=lambda v: f'{v:g}', size=13, shade=None):
    """Draw matrix M as a grid of cells with top-left (x, y)."""
    for i, row in enumerate(M):
        for j, v in enumerate(row):
            op = 0.06 if v == 0 else (shade(v) if shade else 0.16)
            s.rect(x + j * cell, y + i * cell, cell, cell, col, stroke=col, width=1, opacity=op)
            if fmt:
                s.text(x + j * cell + cell / 2, y + i * cell + cell / 2 + size / 3, fmt(v), size,
                       INK if v != 0 else GREY)


def matmul(A, B):
    return [[sum(A[i][k] * B[k][j] for k in range(len(B))) for j in range(len(B[0]))] for i in range(len(A))]


def bisect(f, a, b, tol=1e-13):
    while b - a > tol:
        c = a + (b - a) / 2
        if (f(c) < 0) == (f(a) < 0):
            a = c
        else:
            b = c
    return a + (b - a) / 2


# ---------------- 01 Why numerical methods ----------------

def num_derivative_u():
    x = 1.0
    errs = {}
    for k in range(1, 17):
        h = 10.0 ** -k
        d = (math.sin(x + h) - math.sin(x)) / h
        errs[k] = abs(d - math.cos(x))
    best = min(errs, key=errs.get)
    assert best == 8 and errs[8] < 1e-8                      # optimal h ≈ √ε ≈ 1e-8
    assert close(errs[1], 0.0429, 1e-4) and close(errs[4], 4.21e-5, 1e-7)
    assert (math.sin(1 + 1e-16) - math.sin(1)) == 0.0         # h = 1e-16: x + h == x, slope comes out 0
    assert close(errs[16], math.cos(1), 1e-15) and close(math.cos(1), 0.540, 1e-3)
    assert errs[16] > errs[1]                                # tiniest h is worse than h = 0.1
    s = Svg(620, 340, 'The error in the slope of sin x at x = 1, worked out as (sin(1 + h) − sin 1)/h, measured '
                      'for h = 10⁻¹ down to 10⁻¹⁶ on log scales. Going right, h shrinks. The error falls along the '
                      'truncation line (h/2)·sin 1 until h is about 10⁻⁸, where it is 3 × 10⁻⁹, then climbs along '
                      'the rounding line ε/h. At h = 10⁻¹⁶, 1 + h rounds to 1, the slope comes out 0 and the error '
                      'is the whole answer, 0.54')
    pl = Plot(s, 80, 280, 500, 230, (0.5, 16.5), (-11, 0.5))
    pl.axes(xl='h  (smaller to the right)', yl='error in the slope')
    xticks(pl, [1, 4, 8, 12, 16], ['10⁻¹', '10⁻⁴', '10⁻⁸', '10⁻¹²', '10⁻¹⁶'])
    yticks(pl, [0, -2, -4, -6, -8, -10], ['1', '10⁻²', '10⁻⁴', '10⁻⁶', '10⁻⁸', '10⁻¹⁰'])
    trunc = [(k, math.log10(10.0 ** -k / 2 * math.sin(1))) for k in (1, 11)]
    rnd = [(k, math.log10(EPS / 10.0 ** -k)) for k in (5, 16)]
    poly(pl, trunc, ORANGE, 2, '6 4')
    poly(pl, rnd, PURPLE, 2, '6 4')
    s.text(pl.X(4.6), pl.Y(-7.6), 'truncation  (h/2)·sin 1', 12, ORANGE, 'end', 'bold')
    s.text(pl.X(12.2), pl.Y(-1.0), 'rounding  ε/h', 12, PURPLE, 'end', 'bold')
    poly(pl, [(k, math.log10(errs[k])) for k in range(1, 17)], BLUE, 2)
    for k in range(1, 17):
        pl.dot(k, math.log10(errs[k]), RED if k == 8 else BLUE, 6 if k == 8 else 4)
    s.text(pl.X(8) + 4, pl.Y(math.log10(errs[8])) + 40, f'best: h = 10⁻⁸, error {errs[8]:.0e}'.replace('e-09', ' × 10⁻⁹'),
           12, RED, 'middle', 'bold')
    s.text(pl.X(16) - 6, pl.Y(math.log10(errs[16])) - 10, 'slope came out 0', 11, BLUE, 'end')
    s.text(310, 22, 'Measured: forward difference for the slope of sin x at x = 1', 13, INK, 'middle', 'bold')
    s.save('sweep-num-derivative-u.svg', OUT)


def num_conditioning_lines():
    # well-conditioned: y = x meets y = -x + 2 at (1, 1); nudge the intercept by 0.1
    p1 = (1.0, 1.0)
    q1 = (2.1 / 2, 2.1 / 2)                                   # x = -x + 2.1
    # ill-conditioned: y = x meets y = 1.05x - 0.05 at (1, 1); nudge the intercept by 0.1
    q2x = -0.05 / 0.05                                       # x = 1.05x + 0.05  ->  x = -1
    q2 = (q2x, q2x)
    m1 = math.dist(p1, q1)
    m2 = math.dist(p1, q2)
    assert close(1.05 * 1 - 0.05, 1, 1e-12) and close(q2x, -1, 1e-12)
    assert close(m1, 0.0707, 1e-4) and close(m2, 2.828, 1e-3)
    assert round(m2 / m1) == 40
    s = Svg(640, 345, 'Conditioning, as two lines meeting. Left: y = x and y = −x + 2 cross at (1, 1); moving the '
                      'second line up by 0.1 moves the crossing to (1.05, 1.05), a shift of 0.07. Right: y = x and '
                      'y = 1.05x − 0.05 also cross at (1, 1), but they are nearly parallel; the same 0.1 nudge moves '
                      'the crossing to (−1, −1), a shift of 2.83, 40 times as far. The problem, not the method, '
                      'decides how far the answer moves')
    panels = [(30, 'well-conditioned: lines cross steeply', GREEN,
               lambda x: -x + 2, lambda x: -x + 2.1, q1, m1),
              (340, 'ill-conditioned: lines nearly parallel', RED,
               lambda x: 1.05 * x - 0.05, lambda x: 1.05 * x + 0.05, q2, m2)]
    for x0, ttl, col, g, g2, q, m in panels:
        pl = Plot(s, x0 + 30, 270, 240, 210, (-1.5, 2), (-1.5, 2))
        s.line(pl.X(-1.5), pl.Y(0), pl.X(2), pl.Y(0), LIGHT, 1)
        s.line(pl.X(0), pl.Y(-1.5), pl.X(0), pl.Y(2), LIGHT, 1)
        pl.curve(lambda x: x, BLUE, -1.5, 2, 2, 2.5)
        for fn, dash in ((g, None), (g2, '5 4')):
            xs_in = [x for x in (-1.5 + 3.5 * i / 700 for i in range(701)) if -1.5 <= fn(x) <= 2]
            poly(pl, [(xs_in[0], fn(xs_in[0])), (xs_in[-1], fn(xs_in[-1]))], ORANGE, 2.5 if dash is None else 1.8, dash)
        pl.dot(1, 1, INK, 5)
        pl.dot(q[0], q[1], col, 6)
        s.text(x0 + 150, 40, ttl, 13, col, 'middle', 'bold')
        s.text(x0 + 150, 300, f'same 0.1 nudge: crossing moves {m:.2f}', 12, col, 'middle', 'bold')
    s.text(320, 330, 'blue: y = x  ·  orange: the other line  ·  dashed orange: that line moved up 0.1', 11, GREY)
    s.save('sweep-num-conditioning-lines.svg', OUT)


def num_convergence_race():
    r = math.sqrt(2)
    f = lambda x: x * x - 2                                  # noqa: E731
    bis = [1 / 2 ** n for n in range(1, 8)]                  # bracket [1, 2] halves each step
    x, newt = 2.0, []
    for _ in range(5):
        x = x - f(x) / (2 * x)
        newt.append(abs(x - r))
    x0, x1, sec = 1.0, 2.0, []
    for _ in range(7):
        f0, f1 = f(x0), f(x1)
        if f1 == f0:
            break
        x0, x1 = x1, x1 - f1 * (x1 - x0) / (f1 - f0)
        sec.append(abs(x1 - r))
    assert close(newt[0], 0.0858, 1e-4) and close(newt[1], 0.00245, 1e-5)
    assert close(newt[2], 2.12e-6, 1e-8) and close(newt[3], 1.59e-12, 1e-14) and newt[4] == 0
    C = 1 / (2 * r)                                          # |f''| / (2|f'|) at the root
    assert close(newt[2] / newt[1] ** 2, C, 0.002)           # digits double: e_(k+1) ≈ C e_k²
    assert len(sec) == 7 and sec[-1] == 0 and close(sec[4], 3.16e-10, 1e-11)
    s = Svg(620, 340, 'Three methods race to √2, the root of x² − 2, measured. Bisection from [1, 2] halves its '
                      'bracket each step: 0.5, 0.25, … 0.008 after 7 steps, a straight line on a log scale. The secant '
                      'method from 1 and 2 bends downward, reaching 3 × 10⁻¹⁰ at step 5. Newton from 2 falls fastest: '
                      'errors 0.086, 0.0025, 2 × 10⁻⁶, 2 × 10⁻¹², then exact in double, the digits doubling each step')
    pl = Plot(s, 80, 285, 480, 235, (0.5, 7.5), (-16.5, 0.3))
    pl.axes(xl='step', yl='error')
    xticks(pl, range(1, 8), [str(k) for k in range(1, 8)])
    yticks(pl, [0, -4, -8, -12, -16], ['1', '10⁻⁴', '10⁻⁸', '10⁻¹²', '10⁻¹⁶'])
    lg = lambda e: math.log10(max(e, 1e-16))                 # noqa: E731
    for data, col, name in [(bis, GREEN, 'bisection (bracket width): linear'),
                            (sec, ORANGE, 'secant: order 1.6'),
                            (newt, RED, 'Newton: quadratic')]:
        pts = [(k + 1, lg(e)) for k, e in enumerate(data)]
        poly(pl, pts, col, 2.5)
        for k, (px, py) in enumerate(pts):
            pl.dot(px, py, col, 5)
        lx, ly = pts[3] if col == GREEN else pts[2]
        s.text(pl.X(lx) + (-30 if col == GREEN else 10), pl.Y(ly) + (-14 if col == GREEN else 22 if col == RED else 4), name, 12, col, 'start', 'bold')
    s.text(pl.X(5) + 10, pl.Y(-16) + 4, 'exact in double', 11, RED, 'start')
    s.text(310, 22, 'Measured: the error after each step, finding √2', 13, INK, 'middle', 'bold')
    s.save('sweep-num-convergence-race.svg', OUT)


# ---------------- 02 Floating point and error ----------------

def num_float_spacing():
    toy = sorted({m / 8 * 2 ** e for e in range(3) for m in range(8, 16)} | {8.0})
    gaps = {1: 1 / 8, 2: 1 / 4, 4: 1 / 2}
    for lo, g in gaps.items():
        assert all(close(b - a, g, 1e-12) for a, b in zip(toy, toy[1:]) if lo <= a < 2 * lo)
    real = [(1.0, '1'), (1e6, '10⁶'), (1e-6, '10⁻⁶')]
    ulps = [math.ulp(v) for v, _ in real]
    assert close(ulps[0], 2.22e-16, 1e-18) and ulps[0] == EPS
    assert close(ulps[1], 1.16e-10, 1e-12) and close(ulps[2], 2.12e-22, 1e-24)
    assert all(1e-16 <= u / v <= 2.3e-16 for u, (v, _) in zip(ulps, real))
    stored = Fr(0.1)
    rel = abs(stored - Fr(1, 10)) / Fr(1, 10)
    assert close(float(rel), 5.55e-17, 1e-19) and rel <= Fr(EPS) / 2
    assert str(float(stored - Fr(1, 10)))[:5] == '5.551'
    s = Svg(640, 330, 'Floating-point numbers are spaced relatively. A toy format with 3 binary digits after the '
                      'point: from 1 to 2 the stored numbers are 1/8 apart, from 2 to 4 they are 1/4 apart, from 4 '
                      'to 8, 1/2 apart; each doubling of size doubles the gap. Real doubles do the same: the gap is '
                      '2.2 × 10⁻¹⁶ near 1, 1.2 × 10⁻¹⁰ near 10⁶ and 2.1 × 10⁻²² near 10⁻⁶, always about 10⁻¹⁶ of '
                      'the number. 0.1 is stored as 0.1000000000000000055511…, a relative error of 5.6 × 10⁻¹⁷, '
                      'under ε/2 = 1.1 × 10⁻¹⁶')
    s.text(320, 26, 'A toy float: 1.xxx × 2ᵉ (three binary digits after the point)', 13, INK, 'middle', 'bold')
    X = lambda v: 40 + (v - 1) / 7 * 560                     # noqa: E731
    s.line(X(1), 90, X(8), 90, INK, 1.5)
    cols = {1: BLUE, 2: GREEN, 4: ORANGE}
    for v in toy:
        lo = 4 if v >= 4 else 2 if v >= 2 else 1
        s.line(X(v), 78, X(v), 102, cols.get(lo, ORANGE) if v < 8 else INK, 2)
    for lo, g in gaps.items():
        col = cols[lo]
        s.text((X(lo) + X(2 * lo)) / 2, 66, f'gap {Fr(g)}', 12, col, 'middle', 'bold')
    for v in (1, 2, 4, 8):
        s.text(X(v), 122, str(v), 12, GREY)
    s.text(320, 150, 'Each time the numbers double, the gap doubles: the spacing is relative', 12, GREY)
    s.text(40, 190, 'Real doubles', 13, INK, 'start', 'bold')
    for i, ((v, lab), u) in enumerate(zip(real, ulps)):
        x = 40 + i * 190
        m, e = f'{u:.1e}'.split('e')
        box(s, x, 202, 170, 52, f'near {lab}: gap {m} × 10{sup(int(e))}', BLUE, 12,
            sub=f'gap ÷ number ≈ {u / v:.1e}'.replace('e-16', ' × 10⁻¹⁶'))
    s.text(40, 290, '0.1 is stored as 0.1000000000000000055511…', 13, PURPLE, 'start', 'bold')
    s.text(40, 312, f'relative error {float(rel):.2e}'.replace('e-17', ' × 10⁻¹⁷') +
           '  ≤  ε/2 = 1.11 × 10⁻¹⁶', 12, PURPLE, 'start')
    s.save('sweep-num-float-spacing.svg', OUT)


def num_cancellation():
    a, b, c = 1.0, 1e8, 1.0
    disc = b * b - 4 * a * c
    root = math.sqrt(disc)
    naive = (-b + root) / (2 * a)
    q = -0.5 * (b + math.copysign(root, b))
    stable = c / q
    # the true small root is -2c / (b + sqrt(b^2 - 4ac)) = -1.0000000000000000e-8 to 16 digits
    true_root = -2 / (1e8 + math.sqrt(1e16 - 4))
    assert disc == 1e16 - 4 == 9999999999999996.0
    assert close(root, 1e8 - 1.49e-8, 1e-9)                  # nearest double to the true 1e8 - 2e-8
    assert close(-b + root, -1.49e-8, 1e-10)
    assert naive == -7.450580596923828e-09
    assert stable == -1e-08 and close(true_root, -1e-8, 1e-23)
    rel = abs(naive - true_root) / abs(true_root)
    assert close(rel, 0.255, 0.001)
    s = Svg(660, 330, 'Catastrophic cancellation in the quadratic formula, measured in double precision, for x² + '
                      '10⁸x + 1 = 0. The small root is −1.0 × 10⁻⁸. The textbook way: √(b² − 4ac) is stored as the '
                      'double nearest 99,999,999.99999998, which is 1.49 × 10⁻⁸ below 10⁸; subtracting it from b leaves '
                      'only that rounding, and the root comes out −7.45 × 10⁻⁹, 25% wrong. The stable way: q = −(b + '
                      '√…)/2 = −10⁸ has no subtraction, and c/q = −1.0 × 10⁻⁸ exactly')
    s.text(330, 26, 'x² + 10⁸x + 1 = 0: the small root, two ways', 14, INK, 'middle', 'bold')
    rows = [('b', '100000000.000000000', BLUE, ''),
            ('√(b² − 4)', ' 99999999.999999985', BLUE, 'nearest double (true …98)'),
            ('−b + √', '        −0.000000015', RED, 'only rounding is left')]
    s.text(30, 62, 'Textbook: (−b + √(b² − 4ac)) / 2a', 13, RED, 'start', 'bold')
    for i, (lab, val, col, note) in enumerate(rows):
        y = 92 + i * 30
        s.text(150, y, lab, 13, INK, 'end')
        s.text(165, y, val, 14, col, 'start', 'bold')
        s.text(410, y, note, 11, GREY, 'start')
    s.line(160, 140, 400, 140, INK, 1)
    box(s, 30, 180, 290, 50, 'root = −7.45 × 10⁻⁹', RED, 15, sub=f'{rel:.1%} wrong: first digit already bad')
    s.text(360, 172, 'Stable: no subtraction', 13, GREEN, 'start', 'bold')
    s.text(360, 198, 'q = −(b + √(b² − 4ac)) / 2 = −10⁸', 13, INK, 'start')
    box(s, 360, 212, 270, 50, 'root = c / q = −1.0 × 10⁻⁸', GREEN, 15, sub='correct to every digit')
    s.text(330, 300, 'Same algebra, different arithmetic: the subtraction of two near-equal numbers lost the digits',
           12, GREY)
    s.save('sweep-num-cancellation.svg', OUT)


def num_log_condition():
    k1, k2 = 1 / math.log(1.01), 1 / math.log(20)
    assert close(k1, 100.5, 0.01) and close(k2, 0.334, 0.001)
    # a 1% input wobble
    lo1, hi1 = math.log(1.01 * 0.99), math.log(1.01 * 1.01)
    lo2, hi2 = math.log(20 * 0.99), math.log(20 * 1.01)
    out1 = (hi1 - lo1) / 2 / math.log(1.01)
    out2 = (hi2 - lo2) / 2 / math.log(20)
    assert close(out1, 1.005, 0.002) and close(out2, 0.00334, 0.00002)
    s = Svg(640, 330, 'Error propagation through ln x. Left, near x = 1.01: an input known to within 1% (0.9999 to '
                      '1.0201) gives ln x from −0.0001 to 0.0199 around 0.00995, a 100% wobble; the condition number '
                      '1/ln x is 100.5. Right, near x = 20: the same 1% input wobble gives ln x from 2.986 to 3.006 '
                      'around 2.996, a 0.33% wobble; the condition number is 0.33')
    panels = [(20, 1.01, (0.94, 1.08), (-0.07, 0.08), k1, out1, RED, 'near x = 1.01: κ = 100.5'),
              (330, 20.0, (17.0, 23.0), (2.83, 3.14), k2, out2, GREEN, 'near x = 20: κ = 0.33')]
    for x0, xc, xr, yr, k, out, col, ttl in panels:
        pl = Plot(s, x0 + 50, 260, 230, 190, xr, yr)
        pl.axes(yl='ln x')
        xticks(pl, [xr[0], xc, xr[1]], [f'{xr[0]:g}', f'{xc:g}', f'{xr[1]:g}'])
        lo, hi = xc * 0.99, xc * 1.01
        s.rect(pl.X(lo), pl.Y(yr[1]), pl.X(hi) - pl.X(lo), 190, BLUE, opacity=0.12)
        s.rect(pl.X(xr[0]), pl.Y(math.log(hi)), 230, pl.Y(math.log(lo)) - pl.Y(math.log(hi)), col, opacity=0.18)
        pl.curve(math.log, INK, xr[0], xr[1], 120, 2.5)
        pl.dot(xc, math.log(xc), col, 5)
        s.text(x0 + 165, 44, ttl, 13, col, 'middle', 'bold')
        s.text(x0 + 165, 296, 'input wobble 1% (blue)', 12, BLUE)
        s.text(x0 + 165, 314, f'output wobble {out:.2%} (shaded)', 12, col, 'middle', 'bold')
    s.save('sweep-num-log-condition.svg', OUT)


def num_forward_backward():
    k = 1 / math.log(1.01)
    back = EPS / 2
    fwd = k * back
    data = 5e-4                                              # a value measured to 3 significant figures
    assert close(fwd, 1.12e-14, 1e-16) and close(k * data, 0.050, 0.001)
    s = Svg(660, 300, 'Forward and backward error for ln x at x = 1.01. The computed answer is exactly ln of a '
                      'slightly different input: the backward error is about 1.1 × 10⁻¹⁶, relative. The condition '
                      'number 100.5 multiplies it, so the forward error, how far the answer is from the true ln '
                      '1.01, is at most about 1.1 × 10⁻¹⁴. If 1.01 was measured to 3 figures, the data is already '
                      'uncertain by 5 × 10⁻⁴, which becomes 5% in the answer: the arithmetic is not the problem')
    box(s, 30, 50, 230, 110, '', BLUE)
    box(s, 400, 50, 230, 110, '', PURPLE)
    s.text(145, 72, 'inputs', 13, BLUE, 'middle', 'bold')
    s.text(515, 72, 'answers', 13, PURPLE, 'middle', 'bold')
    s.circle(100, 120, 6, BLUE)
    s.text(100, 145, 'x = 1.01', 12, INK)
    s.circle(190, 120, 6, ORANGE)
    s.text(190, 145, 'x̂ (nearby)', 12, INK)
    s.circle(470, 120, 6, PURPLE)
    s.text(470, 145, 'ln x (true)', 12, INK)
    s.circle(560, 120, 6, ORANGE)
    s.text(560, 145, 'computed ŷ', 12, INK)
    s.line(100, 104, 190, 104, ORANGE, 2)
    s.text(145, 98, 'backward', 11, ORANGE, 'middle', 'bold')
    s.line(470, 104, 560, 104, RED, 2)
    s.text(515, 98, 'forward', 11, RED, 'middle', 'bold')
    arrow(s, 200, 112, 548, 112, ORANGE, 1.5)
    s.text(375, 104, 'ŷ = ln x̂ exactly', 11, ORANGE)
    s.text(330, 192, f'forward  ≲  κ × backward  =  100.5 × 1.1 × 10⁻¹⁶  ≈  1.1 × 10⁻¹⁴', 14, INK, 'middle', 'bold')
    s.text(330, 232, 'But if 1.01 was measured to 3 figures, the data is already off by up to 5 × 10⁻⁴:', 12, GREY)
    s.text(330, 256, f'100.5 × 5 × 10⁻⁴ ≈ {k * data:.0%} in the answer, from the measurement, not the arithmetic',
           12, RED, 'middle', 'bold')
    s.save('sweep-num-forward-backward.svg', OUT)


# ---------------- 03 Root finding ----------------

def root_problem():
    f = lambda x: x - math.cos(x)                            # noqa: E731
    r = bisect(f, 0.0, 1.0)
    assert close(r, 0.739085, 1e-6)
    s = Svg(640, 300, 'Two views of x = cos x. Left: the line y = x and the curve y = cos x cross at x = 0.739. '
                      'Right: rearranged as f(x) = x − cos x, the same answer is where the curve crosses zero, '
                      'at x = 0.739. Root finding always means the second picture')
    for x0, ttl in [(20, 'y = x  and  y = cos x  cross'), (330, 'f(x) = x − cos x  crosses 0')]:
        pl = Plot(s, x0 + 45, 240, 240, 180, (0, 1.6), (-1.1, 1.6))
        s.line(pl.X(0), pl.Y(0), pl.X(1.6), pl.Y(0), INK, 1.5)
        s.line(pl.X(0), pl.Y(-1.1), pl.X(0), pl.Y(1.6), INK, 1.5)
        for t in (0.5, 1, 1.5):
            s.text(pl.X(t), pl.Y(0) + 16, f'{t:g}', 11, GREY)
        if x0 == 20:
            pl.curve(lambda x: x, BLUE, 0, 1.6, 2)
            pl.curve(math.cos, ORANGE, 0, 1.6)
            pl.dot(r, r, RED, 6)
            s.text(pl.X(1.45), pl.Y(1.45) + 18, 'y = x', 12, BLUE, 'end', 'bold')
            s.text(pl.X(1.5), pl.Y(math.cos(1.5)) - 8, 'cos x', 12, ORANGE, 'end', 'bold')
        else:
            pl.curve(f, PURPLE, 0, 1.6)
            pl.dot(r, 0, RED, 6)
        s.line(pl.X(r), pl.Y(0), pl.X(r), pl.Y(r if x0 == 20 else 0), RED, 1.2, '4 3')
        s.text(pl.X(r) + 8, pl.Y(0) + 32, f'x = {r:.3f}', 12, RED, 'start', 'bold')
        s.text(x0 + 165, 34, ttl, 13, INK, 'middle', 'bold')
    s.save('sweep-root-problem.svg', OUT)


def root_bisection():
    f = lambda x: x - math.cos(x)                            # noqa: E731
    r = bisect(f, 0.0, 1.0)
    a, b, rows = 0.0, 1.0, []
    for n in range(5):
        c = a + (b - a) / 2
        rows.append((a, b, c, f(c)))
        if (f(c) < 0) == (f(a) < 0):
            a = c
        else:
            b = c
    assert [round(x[2], 5) for x in rows] == [0.5, 0.75, 0.625, 0.6875, 0.71875]
    assert [x[3] < 0 for x in rows] == [True, False, True, True, True]
    assert all(close(x[1] - x[0], 1 / 2 ** n, 1e-12) for n, x in enumerate(rows))
    assert rows[-1][0] <= r <= rows[-1][1] and close(b - a, 1 / 32, 1e-12)
    s = Svg(720, 310, 'Bisection on f(x) = x − cos x, starting from the bracket [0, 1], where f(0) = −1 < 0 and '
                      'f(1) = 0.46 > 0. Each step tests the midpoint and keeps the half whose ends still have '
                      'opposite signs: midpoints 0.5, 0.75, 0.625, 0.6875, 0.71875. The bracket width halves: 1, 1/2, '
                      '1/4, 1/8, 1/16, then 1/32, and it always contains the root 0.739')
    X = lambda v: 90 + v * 480                               # noqa: E731
    s.text(360, 24, 'Bisection on x − cos x: keep the half where the sign changes', 13, INK, 'middle', 'bold')
    for n, (lo, hi, c, fc) in enumerate(rows):
        y = 56 + n * 44
        s.rect(X(lo), y, X(hi) - X(lo), 18, BLUE, stroke=BLUE, opacity=0.16)
        s.text(X(lo) - 4, y + 14, '−', 15, BLUE, 'end', 'bold')
        s.text(X(hi) + 4, y + 14, '+', 15, ORANGE, 'start', 'bold')
        s.line(X(c), y - 4, X(c), y + 22, PURPLE, 2)
        s.text(X(1) + 30, y + 14, f'mid {c:g}: f {"<" if fc < 0 else ">"} 0', 12, PURPLE, 'start')
        s.text(30, y + 14, f'width {Fr(1, 2 ** n)}', 11, GREY, 'start')
    s.line(X(r), 44, X(r), 280, RED, 1.5, '5 4')
    s.text(X(r), 298, f'root {r:.3f}', 12, RED, 'middle', 'bold')
    for v in (0, 0.5, 1):
        s.text(X(v), 280, f'{v:g}', 11, GREY)
    s.save('sweep-root-bisection.svg', OUT)


def root_newton():
    f = lambda x: x ** 3 - 2 * x - 5                         # noqa: E731
    df = lambda x: 3 * x * x - 2                             # noqa: E731
    xs = [3.0]
    for _ in range(5):
        xs.append(xs[-1] - f(xs[-1]) / df(xs[-1]))
    r = xs[-1]
    assert close(xs[1], 2.36, 1e-12) and close(xs[2], 2.1272, 1e-4) and close(xs[3], 2.09514, 1e-5)
    assert close(r, 2.0945514815, 1e-10)
    errs = [abs(x - r) for x in xs[:5]]
    assert close(errs[2], 0.0326, 1e-4) and close(errs[3], 5.85e-4, 1e-6) and close(errs[4], 1.92e-7, 1e-9)
    g = lambda x: x ** 3 - 2 * x + 2                         # noqa: E731
    dg = lambda x: 3 * x * x - 2                             # noqa: E731
    cyc = [0.0]
    for _ in range(4):
        cyc.append(cyc[-1] - g(cyc[-1]) / dg(cyc[-1]))
    assert cyc == [0.0, 1.0, 0.0, 1.0, 0.0]
    s = Svg(660, 360, 'Newton\'s method, two cases. Left: f(x) = x³ − 2x − 5 from x₀ = 3. The tangent at 3 meets '
                      'the axis at x₁ = 2.36; the tangent there meets it at x₂ = 2.127; then 2.0951, 2.0945517, with '
                      'errors 0.033, 0.00058, 0.00000019, the correct digits roughly doubling. Right: f(x) = x³ − 2x '
                      '+ 2 from x₀ = 0. The tangent at 0 points to 1, and the tangent at 1 points back to 0, so '
                      'Newton cycles 0, 1, 0, 1 for ever')
    pl = Plot(s, 60, 280, 280, 220, (1.9, 3.15), (-4, 17))
    s.line(pl.X(1.9), pl.Y(0), pl.X(3.15), pl.Y(0), INK, 1.5)
    for t in (2, 2.5, 3):
        s.text(pl.X(t), pl.Y(0) + 16, f'{t:g}', 11, GREY)
    pl.curve(f, BLUE, 1.9, 3.15)
    for i, col in [(0, ORANGE), (1, GREEN)]:
        x0, x1 = xs[i], xs[i + 1]
        poly(pl, [(x0, f(x0)), (x1, 0)], col, 2)
        s.line(pl.X(x0), pl.Y(0), pl.X(x0), pl.Y(f(x0)), GREY, 1, '3 3')
        pl.dot(x0, f(x0), col, 5)
        pl.dot(x1, 0, col, 5)
    s.text(pl.X(3), pl.Y(0) + 32, 'x₀ = 3', 11, ORANGE, 'middle', 'bold')
    s.text(pl.X(2.36) + 4, pl.Y(0) + 32, 'x₁ = 2.36', 11, ORANGE, 'start', 'bold')
    s.text(pl.X(2.127) - 4, pl.Y(0) + 32, 'x₂ = 2.127', 11, GREEN, 'end', 'bold')
    s.text(200, 30, 'converging: x³ − 2x − 5 from 3', 13, INK, 'middle', 'bold')
    tab = [('x₃', xs[3], errs[3]), ('x₄', xs[4], errs[4])]
    for i, (lab, v, e) in enumerate(tab):
        s.text(80, 320 + i * 18, f'{lab} = {v:.7f}   error {e:.1e}', 12, INK, 'start')
    pr = Plot(s, 420, 280, 210, 220, (-0.6, 1.6), (-0.5, 3.5))
    s.line(pr.X(-0.6), pr.Y(0), pr.X(1.6), pr.Y(0), INK, 1.5)
    s.line(pr.X(0), pr.Y(-0.5), pr.X(0), pr.Y(3.5), LIGHT, 1)
    for t in (0, 1):
        s.text(pr.X(t), pr.Y(0) + 16, f'{t:g}', 11, GREY)
    pr.curve(g, BLUE, -0.6, 1.6)
    poly(pr, [(0, g(0)), (1, 0)], ORANGE, 2)
    poly(pr, [(1, g(1)), (0, 0)], RED, 2)
    for x in (0, 1):
        pr.dot(x, g(x), INK, 5)
        s.line(pr.X(x), pr.Y(0), pr.X(x), pr.Y(g(x)), GREY, 1, '3 3')
    s.text(525, 30, 'cycling: x³ − 2x + 2 from 0', 13, INK, 'middle', 'bold')
    s.text(525, 320, '0 → 1 → 0 → 1 → … for ever', 12, RED, 'middle', 'bold')
    s.save('sweep-root-newton.svg', OUT)


def root_secant():
    f = lambda x: x ** 3 - 2 * x - 5                         # noqa: E731
    pts = [2.0, 3.0]
    for _ in range(5):
        a, b = pts[-2], pts[-1]
        pts.append(b - f(b) * (b - a) / (f(b) - f(a)))
    assert close(pts[2], 2.05882, 1e-5) and close(pts[3], 2.08126, 1e-5) and close(pts[4], 2.09482, 1e-5)
    assert close(pts[6], 2.0945514812, 1e-9)
    assert f(2) == -1 and f(3) == 16
    s = Svg(620, 330, 'The secant method on f(x) = x³ − 2x − 5 from x₀ = 2 and x₁ = 3, where f is −1 and 16. The '
                      'line through those two points meets the axis at x₂ = 2.0588. The line through (3, 16) and '
                      '(2.0588, −0.39) meets it at x₃ = 2.0813, then 2.0948, 2.09455, closing in on 2.09455 with no '
                      'derivative needed, only the last two values of f')
    pl = Plot(s, 60, 270, 340, 220, (1.9, 3.1), (-3, 17))
    s.line(pl.X(1.9), pl.Y(0), pl.X(3.1), pl.Y(0), INK, 1.5)
    for t in (2, 2.5, 3):
        s.text(pl.X(t), pl.Y(0) + 16, f'{t:g}', 11, GREY)
    pl.curve(f, BLUE, 1.9, 3.1)
    poly(pl, [(pts[0], f(pts[0])), (pts[1], f(pts[1]))], ORANGE, 2)
    poly(pl, [(pts[1], f(pts[1])), (pts[3], 0)], GREEN, 2)
    for x, col in [(pts[0], ORANGE), (pts[1], ORANGE), (pts[2], GREEN)]:
        pl.dot(x, f(x), col, 5)
    pl.dot(pts[2], 0, ORANGE, 5)
    pl.dot(pts[3], 0, GREEN, 5)
    s.text(pl.X(2) - 6, pl.Y(-1) + 4, '(2, −1)', 11, INK, 'end')
    s.text(pl.X(3) - 6, pl.Y(16) - 6, '(3, 16)', 11, INK, 'end')
    s.text(230, 30, 'each new guess: the line through the last two points', 13, INK, 'middle', 'bold')
    names = ['x₀', 'x₁', 'x₂', 'x₃', 'x₄', 'x₅', 'x₆']
    for i, v in enumerate(pts):
        col = ORANGE if i == 2 else GREEN if i == 3 else INK
        s.text(440, 80 + i * 26, f'{names[i]} = {v:.7f}'.rstrip('0').rstrip('.'), 13, col, 'start',
               'bold' if i in (2, 3) else 'normal')
    s.text(440, 278, 'root 2.0945515', 12, RED, 'start', 'bold')
    s.save('sweep-root-secant.svg', OUT)


def root_newton_2d():
    x, y = 2.0, 1.0
    path = [(x, y)]
    for _ in range(5):
        F1, F2 = x * x + y * y - 4, x * y - 1
        a, b, c, d = 2 * x, 2 * y, y, x
        det = a * d - b * c
        dx = (-F1 * d + F2 * b) / det
        dy = (-a * F2 + c * F1) / det
        x, y = x + dx, y + dy
        path.append((x, y))
    assert path[1] == (2.0, 0.5)
    assert close(path[2][0], 1.93333, 1e-5) and close(path[2][1], 0.51667, 1e-5)
    assert close(x, 1.9318517, 1e-7) and close(y, 0.5176381, 1e-7)
    assert close(x * x + y * y, 4, 1e-12) and close(x * y, 1, 1e-12)
    s = Svg(620, 340, 'Newton\'s method for two equations, x² + y² = 4 (a circle) and xy = 1 (a hyperbola). The '
                      'answers are where the curves cross, at (1.932, 0.518) and (0.518, 1.932). From (2, 1), each '
                      'step solves a 2 × 2 linear system with the Jacobian: (2, 0.5), then (1.9333, 0.5167), then '
                      '(1.93185, 0.51764), on the crossing')
    pl = Plot(s, 60, 300, 260, 260, (0, 2.3), (0, 2.3))
    pl.axes([0, 1, 2], [0, 1, 2], 'x', 'y')
    pl.s.path('M ' + ' L '.join(f'{pl.X(2 * math.cos(t / 100 * math.pi / 2)):.1f} '
                               f'{pl.Y(2 * math.sin(t / 100 * math.pi / 2)):.1f}' for t in range(101)), BLUE, 2.5)
    pl.curve(lambda t: 1 / t, ORANGE, 0.44, 2.3)
    poly(pl, path[:3], RED, 2)
    for i, (px, py) in enumerate(path[:3]):
        pl.dot(px, py, RED, 5)
    pl.dot(x, y, GREEN, 6)
    pl.dot(y, x, GREEN, 6)
    s.text(pl.X(1.4), pl.Y(1.55), 'x² + y² = 4', 12, BLUE, 'start', 'bold')
    s.text(pl.X(0.55), pl.Y(2.2), 'xy = 1', 12, ORANGE, 'start', 'bold')
    s.text(pl.X(2) + 8, pl.Y(1) - 6, 'start (2, 1)', 11, RED, 'start', 'bold')
    rows = [('start', path[0]), ('step 1', path[1]), ('step 2', path[2]), ('step 3', path[3])]
    s.text(360, 70, 'each step: solve  J Δx = −F', 13, INK, 'start', 'bold')
    for i, (lab, (px, py)) in enumerate(rows):
        s.text(360, 104 + i * 26, f'{lab}:  ({px:.5f}, {py:.5f})'.replace('.00000', ''), 12, INK, 'start')
    s.text(360, 230, 'two answers, by symmetry:', 12, GREEN, 'start', 'bold')
    s.text(360, 252, '(1.932, 0.518) and (0.518, 1.932)', 12, GREEN, 'start')
    s.save('sweep-root-newton-2d.svg', OUT)


# ---------------- 04 Linear systems ----------------

def inverse(M):
    n = len(M)
    A = [[Fr(v) for v in r] + [Fr(int(i == j)) for j in range(n)] for i, r in enumerate(M)]
    for c in range(n):
        p = next(r for r in range(c, n) if A[r][c] != 0)
        A[c], A[p] = A[p], A[c]
        pv = A[c][c]
        A[c] = [v / pv for v in A[c]]
        for r in range(n):
            if r != c:
                k = A[r][c]
                A[r] = [x - k * y for x, y in zip(A[r], A[c])]
    return [r[n:] for r in A]


def ls_inverse_fill():
    n = 8
    T = [[2 if i == j else -1 if abs(i - j) == 1 else 0 for j in range(n)] for i in range(n)]
    Ti = inverse(T)
    assert matmul(T, Ti) == [[int(i == j) for j in range(n)] for i in range(n)]
    nz, nzi = sum(v != 0 for r in T for v in r), sum(v != 0 for r in Ti for v in r)
    assert nz == 22 and nzi == 64
    assert Ti[0] == [Fr(8 - k, 9) for k in range(8)]
    s = Svg(640, 330, 'An 8 × 8 tridiagonal matrix, 2 on the diagonal and −1 beside it, has 22 nonzero entries. Its '
                      'inverse has all 64 entries nonzero: the first row is 8/9, 7/9, 2/3, 5/9, 4/9, 1/3, 2/9, 1/9. '
                      'Darker cells are bigger numbers. The matrix is cheap to store and to factor; its inverse is '
                      'full. At a million unknowns the inverse would not fit in memory')
    c = 30
    grid(s, 30, 50, T, c, BLUE, fmt=lambda v: f'{v:g}' if v else '', size=12)
    grid(s, 340, 50, Ti, c, RED, fmt=None, shade=lambda v: 0.1 + 0.8 * float(v) / 1.8)
    for j in range(8):
        s.text(340 + j * c + c / 2, 50 + c / 2 + 4, str(Ti[0][j]), 10, INK)
    s.text(150, 36, f'A: {nz} nonzeros of 64', 13, BLUE, 'middle', 'bold')
    s.text(460, 36, f'A⁻¹: all {nzi} nonzero', 13, RED, 'middle', 'bold')
    s.text(320, 315, 'factor A: stays thin (tridiagonal)    invert A: fills completely', 12, GREY)
    s.save('sweep-ls-inverse-fill.svg', OUT)


def ls_lu():
    A = [[2, 1, 1], [4, 3, 3], [8, 7, 9]]
    L = [[1, 0, 0], [2, 1, 0], [4, 3, 1]]
    U = [[2, 1, 1], [0, 1, 1], [0, 0, 2]]
    b = [4, 10, 24]
    assert matmul(L, U) == A
    y = [b[0]]
    y.append(b[1] - L[1][0] * y[0])
    y.append(b[2] - L[2][0] * y[0] - L[2][1] * y[1])
    assert y == [4, 2, 2]
    x3 = Fr(y[2], U[2][2])
    x2 = (y[1] - U[1][2] * x3) / U[1][1]
    x1 = (y[0] - U[0][1] * x2 - U[0][2] * x3) / U[0][0]
    assert (x1, x2, x3) == (1, 1, 1)
    assert [sum(A[i][j] for j in range(3)) for i in range(3)] == b
    s = Svg(660, 330, 'LU decomposition of A = [2 1 1; 4 3 3; 8 7 9]. Elimination uses the multipliers 2 and 4 '
                      '(rows 2 and 3 minus that many times row 1) and then 3; L records them below its diagonal of '
                      '1s and U is what elimination leaves: [2 1 1; 0 1 1; 0 0 2]. To solve Ax = b with b = (4, 10, '
                      '24): forward substitution in Ly = b gives y = (4, 2, 2), back substitution in Ux = y gives x = '
                      '(1, 1, 1)')
    c = 34
    grid(s, 30, 60, A, c, BLUE)
    s.text(30 + 1.5 * c, 48, 'A', 15, BLUE, 'middle', 'bold')
    s.text(150, 115, '=', 20, INK)
    grid(s, 170, 60, L, c, GREEN)
    for i, j in [(1, 0), (2, 0), (2, 1)]:
        s.rect(170 + j * c, 60 + i * c, c, c, ORANGE, stroke=ORANGE, width=2, opacity=0.3)
    s.text(170 + 1.5 * c, 48, 'L (multipliers)', 13, GREEN, 'middle', 'bold')
    s.text(290, 115, '×', 20, INK)
    grid(s, 310, 60, U, c, PURPLE)
    s.text(310 + 1.5 * c, 48, 'U (after elimination)', 13, PURPLE, 'middle', 'bold')
    s.text(30, 200, 'Solve Ax = b, b = (4, 10, 24): two triangular solves', 13, INK, 'start', 'bold')
    s.text(30, 228, 'Ly = b, top down:', 12, GREEN, 'start', 'bold')
    s.text(30, 250, 'y₁ = 4,  y₂ = 10 − 2·4 = 2,  y₃ = 24 − 4·4 − 3·2 = 2', 12, INK, 'start')
    s.text(30, 280, 'Ux = y, bottom up:', 12, PURPLE, 'start', 'bold')
    s.text(30, 302, 'x₃ = 2/2 = 1,  x₂ = 2 − 1 = 1,  x₁ = (4 − 1 − 1)/2 = 1', 12, INK, 'start')
    s.text(470, 90, 'factor once:  ⅔n³', 12, GREY, 'start')
    s.text(470, 112, 'each solve:  n²', 12, GREY, 'start')
    s.text(470, 134, 'new b? only the', 12, GREY, 'start')
    s.text(470, 152, 'two cheap solves', 12, GREY, 'start')
    s.save('sweep-ls-lu.svg', OUT)


def ls_pivot():
    e = 1e-20
    # no pivoting: eliminate with the tiny pivot e
    m = 1 / e
    a22 = 1 - m * 1
    b2 = 2 - m * 1
    assert a22 == -1e20 and b2 == -1e20                      # the 1 and the 2 are lost to rounding
    x2 = b2 / a22
    x1 = (1 - x2) / e
    assert (x1, x2) == (0.0, 1.0)
    # partial pivoting: swap rows, pivot 1
    m2 = e / 1
    x2p = (1 - m2 * 2) / (1 - m2 * 1)
    x1p = 2 - x2p
    assert (x1p, x2p) == (1.0, 1.0)
    s = Svg(660, 320, 'Why pivoting matters, for 10⁻²⁰x₁ + x₂ = 1 and x₁ + x₂ = 2, whose answer is x₁ ≈ 1, x₂ ≈ 1. '
                      'Without pivoting, the tiny 10⁻²⁰ is the pivot and row 2 loses 10²⁰ times row 1: 1 − 10²⁰ and 2 − '
                      '10²⁰ both round to −10²⁰, so x₂ = 1 and x₁ = (1 − 1)/10⁻²⁰ = 0, 100% wrong. With partial '
                      'pivoting the rows swap, the pivot is 1, the multiplier is 10⁻²⁰, and x₁ = 1, x₂ = 1')
    s.text(330, 26, '10⁻²⁰x₁ + x₂ = 1,   x₁ + x₂ = 2   (true answer ≈ (1, 1))', 14, INK, 'middle', 'bold')
    cols = [(30, 'No pivoting: pivot 10⁻²⁰', RED,
             ['multiplier = 1/10⁻²⁰ = 10²⁰', 'row 2: (1 − 10²⁰) x₂ = 2 − 10²⁰', 'both round to −10²⁰ in double',
              'x₂ = 1', 'x₁ = (1 − 1) / 10⁻²⁰ = 0'], 'x = (0, 1): x₁ 100% wrong'),
            (350, 'Partial pivoting: swap rows', GREEN,
             ['pivot = 1, multiplier = 10⁻²⁰', 'row 2: (1 − 10⁻²⁰) x₂ = 1 − 2·10⁻²⁰', 'both round to 1, harmlessly',
              'x₂ = 1', 'x₁ = 2 − 1 = 1'], 'x = (1, 1): correct')]
    for x0, ttl, col, lines, res in cols:
        s.text(x0, 66, ttl, 13, col, 'start', 'bold')
        for i, t in enumerate(lines):
            s.text(x0, 96 + i * 28, t, 12, INK, 'start')
        box(s, x0, 245, 280, 44, res, col, 14)
    s.save('sweep-ls-pivot.svg', OUT)


def ls_cholesky():
    A = [[4, 2, 2], [2, 5, 3], [2, 3, 6]]
    L = [[0.0] * 3 for _ in range(3)]
    for i in range(3):
        for j in range(i + 1):
            sm = A[i][j] - sum(L[i][k] * L[j][k] for k in range(j))
            L[i][j] = math.sqrt(sm) if i == j else sm / L[j][j]
    assert L == [[2, 0, 0], [1, 2, 0], [1, 1, 2]]
    LT = [list(r) for r in zip(*L)]
    assert matmul(L, LT) == A
    # failure test: [[1, 2], [2, 1]] is not positive definite (eigenvalues 3 and -1)
    l11 = 1.0
    l21 = 2 / l11
    assert 1 - l21 ** 2 == -3
    n = 1000
    costs = [('Cholesky', n ** 3 / 3, GREEN), ('LU', 2 * n ** 3 / 3, BLUE), ('QR', 4 * n ** 3 / 3, PURPLE)]
    assert close(costs[0][1] / 1e9, 0.333, 0.001) and close(costs[2][1] / costs[0][1], 4, 1e-12)
    s = Svg(720, 320, 'Cholesky factorisation of the symmetric positive definite A = [4 2 2; 2 5 3; 2 3 6] as L Lᵀ '
                      'with L = [2 0 0; 1 2 0; 1 1 2]. On [1 2; 2 1], which is not positive definite, the second '
                      'step needs √(1 − 2²) = √(−3) and fails, which is the test. Cost for n = 1000 unknowns: '
                      'Cholesky 0.33 billion operations, LU 0.67, QR 1.33')
    c = 32
    grid(s, 30, 60, A, c, BLUE)
    s.text(30 + 1.5 * c, 48, 'A', 15, BLUE, 'middle', 'bold')
    s.text(143, 113, '=', 20, INK)
    grid(s, 160, 60, L, c, GREEN, fmt=lambda v: f'{v:g}')
    s.text(160 + 1.5 * c, 48, 'L', 15, GREEN, 'middle', 'bold')
    s.text(273, 113, '×', 20, INK)
    grid(s, 290, 60, LT, c, GREEN, fmt=lambda v: f'{v:g}')
    s.text(290 + 1.5 * c, 48, 'Lᵀ', 15, GREEN, 'middle', 'bold')
    s.text(30, 200, 'Not positive definite?  [1 2; 2 1]:', 12, RED, 'start', 'bold')
    s.text(30, 222, 'l₁₁ = √1 = 1,  l₂₁ = 2,  l₂₂ = √(1 − 2²) = √(−3)  ✗', 12, INK, 'start')
    s.text(30, 244, 'the factorisation breaks: that is the test', 12, RED, 'start')
    s.text(570, 48, 'operations, n = 1000', 13, INK, 'middle', 'bold')
    for i, (name, v, col) in enumerate(costs):
        y = 72 + i * 50
        w = v / 1.4e9 * 180
        s.rect(480, y, w, 30, col, stroke=col, opacity=0.25)
        s.text(474, y + 20, name, 12, INK, 'end')
        s.text(486 + w, y + 20, f'{v / 1e9:.2f} bn', 12, col, 'start', 'bold')
    s.text(570, 240, 'Cholesky: half of LU', 12, GREEN, 'middle', 'bold')
    s.save('sweep-ls-cholesky.svg', OUT)


def ls_condition_ellipse():
    A = [[1, 0.9], [0.9, 1]]
    s1, s2 = 1.9, 0.1                                        # along (1, 1) and (1, -1)
    kappa = s1 / s2
    assert close(kappa, 19, 1e-12)
    b = [1.9, 1.9]
    x = [1.0, 1.0]
    assert matmul(A, [[v] for v in x]) == [[1.9], [1.9]]
    db = [0.01, -0.01]
    dx = [0.1, -0.1]                                         # A dx = 0.1 dx along (1, -1)
    Adx = [A[0][0] * dx[0] + A[0][1] * dx[1], A[1][0] * dx[0] + A[1][1] * dx[1]]
    assert close(Adx[0], db[0], 1e-15) and close(Adx[1], db[1], 1e-15)
    rb = math.hypot(*db) / math.hypot(*b)
    rx = math.hypot(*dx) / math.hypot(*x)
    assert close(rb, 0.00526, 1e-5) and close(rx, 0.1, 1e-12) and close(rx / rb, kappa, 1e-9)
    s = Svg(660, 330, 'The condition number of A = [1 0.9; 0.9 1] as a shape. A turns the unit circle into an '
                      'ellipse stretched by 1.9 along (1, 1) and squashed to 0.1 along (1, −1): κ = 1.9/0.1 = 19. '
                      'Solving Ax = b with b = (1.9, 1.9) gives x = (1, 1). Nudge b by (0.01, −0.01), a 0.53% change, '
                      'along the squashed direction, and x moves by (0.1, −0.1), a 10% change: 19 times as large')
    pl = Plot(s, 40, 290, 240, 240, (-2.2, 2.2), (-2.2, 2.2))
    s.line(pl.X(-2.2), pl.Y(0), pl.X(2.2), pl.Y(0), LIGHT, 1)
    s.line(pl.X(0), pl.Y(-2.2), pl.X(0), pl.Y(2.2), LIGHT, 1)
    circ = [(math.cos(t / 60 * math.pi), math.sin(t / 60 * math.pi)) for t in range(121)]
    poly(pl, circ, GREY, 1.5, '4 3')
    ell = [(A[0][0] * u + A[0][1] * v, A[1][0] * u + A[1][1] * v) for u, v in circ]
    poly(pl, ell, BLUE, 2.5)
    r2 = 1 / math.sqrt(2)
    arrow(s, pl.X(0), pl.Y(0), pl.X(s1 * r2), pl.Y(s1 * r2), GREEN, 2.5)
    arrow(s, pl.X(0), pl.Y(0), pl.X(s2 * r2), pl.Y(-s2 * r2), RED, 2.5)
    s.text(pl.X(s1 * r2) + 6, pl.Y(s1 * r2), '1.9', 12, GREEN, 'start', 'bold')
    s.text(pl.X(s2 * r2) + 6, pl.Y(-s2 * r2) + 14, '0.1', 12, RED, 'start', 'bold')
    s.text(160, 36, 'unit circle → ellipse under A', 13, INK, 'middle', 'bold')
    s.text(160, 316, 'κ = 1.9 / 0.1 = 19', 13, INK, 'middle', 'bold')
    s.text(330, 80, 'Ax = b,  b = (1.9, 1.9)  →  x = (1, 1)', 13, INK, 'start')
    s.text(330, 116, 'nudge b by (0.01, −0.01)', 13, RED, 'start', 'bold')
    s.text(330, 138, f'change in b: {rb:.2%}', 12, INK, 'start')
    s.text(330, 174, 'x moves by (0.1, −0.1)', 13, RED, 'start', 'bold')
    s.text(330, 196, f'change in x: {rx:.0%}', 12, INK, 'start')
    s.text(330, 236, f'{rx:.0%} ÷ {rb:.2%} = {rx / rb:.0f} = κ', 14, RED, 'start', 'bold')
    s.text(330, 262, 'the worst nudge points along the', 12, GREY, 'start')
    s.text(330, 280, 'direction A squashes most', 12, GREY, 'start')
    s.save('sweep-ls-condition-ellipse.svg', OUT)


def ls_cg_rate():
    kappa = 100
    r_cg = (math.sqrt(kappa) - 1) / (math.sqrt(kappa) + 1)
    r_sd = (kappa - 1) / (kappa + 1)
    n_cg = math.ceil(math.log(1e-6) / math.log(r_cg))
    n_sd = math.ceil(math.log(1e-6) / math.log(r_sd))
    assert close(r_cg, 0.8182, 1e-4) and close(r_sd, 0.9802, 1e-4)
    assert n_cg == 69 and n_sd == 691
    s = Svg(640, 320, 'Why the square root of κ matters, for κ = 100. Conjugate gradient shrinks the error bound by '
                      '(√κ − 1)/(√κ + 1) = 9/11 = 0.818 per step and reaches 10⁻⁶ in 69 steps. A method whose rate '
                      'used κ itself, (κ − 1)/(κ + 1) = 0.980, as steepest descent does, needs 691 steps for the same '
                      'accuracy, ten times as many')
    pl = Plot(s, 80, 260, 500, 200, (0, 720), (-6.5, 0.3))
    pl.axes(xl='step k', yl='error bound')
    xticks(pl, [0, 100, 200, 300, 400, 500, 600, 700], [str(v) for v in range(0, 701, 100)])
    yticks(pl, [0, -2, -4, -6], ['1', '10⁻²', '10⁻⁴', '10⁻⁶'])
    s.line(pl.X(0), pl.Y(-6), pl.X(720), pl.Y(-6), GREY, 1, '4 3')
    poly(pl, [(k, k * math.log10(r_cg)) for k in range(0, n_cg + 1)], GREEN, 2.5)
    poly(pl, [(k, k * math.log10(r_sd)) for k in range(0, 721, 10)], RED, 2.5)
    pl.dot(n_cg, -6, GREEN, 5)
    pl.dot(n_sd, -6, RED, 5)
    s.text(pl.X(n_cg) + 8, pl.Y(-6) - 10, f'CG: {n_cg} steps  (rate {r_cg:.3f}, uses √κ)', 12, GREEN, 'start', 'bold')
    s.text(pl.X(n_sd) - 6, pl.Y(-6) - 10, f'{n_sd} steps  (rate {r_sd:.3f}, uses κ)', 12, RED, 'end', 'bold')
    s.text(320, 24, 'κ = 100: error bound per step, to reach 10⁻⁶', 13, INK, 'middle', 'bold')
    s.save('sweep-ls-cg-rate.svg', OUT)


# ---------------- 05 Eigenvalues ----------------

def eig_power():
    A = [[2, 1], [1, 3]]
    l1, l2 = (5 + math.sqrt(5)) / 2, (5 - math.sqrt(5)) / 2
    ang_true = math.degrees(math.atan2(l1 - 2, 1))
    v = [1.0, 0.0]
    vs, rqs = [v], []
    for _ in range(5):
        w = [A[0][0] * v[0] + A[0][1] * v[1], A[1][0] * v[0] + A[1][1] * v[1]]
        nm = math.hypot(*w)
        v = [w[0] / nm, w[1] / nm]
        vs.append(v)
        Av = [A[0][0] * v[0] + A[0][1] * v[1], A[1][0] * v[0] + A[1][1] * v[1]]
        rqs.append(v[0] * Av[0] + v[1] * Av[1])
    angs = [math.degrees(math.atan2(b, a)) for a, b in vs]
    assert close(l1, 3.618, 1e-3) and close(l2, 1.382, 1e-3) and close(ang_true, 58.28, 0.01)
    assert [round(a, 1) for a in angs] == [0.0, 26.6, 45.0, 53.1, 56.3, 57.5]
    assert [round(r, 4) for r in rqs] == [3.0, 3.5, 3.6, 3.6154, 3.6176]
    assert close(l2 / l1, 0.382, 1e-3)
    s = Svg(640, 330, 'The power method on A = [2 1; 1 3], starting from v = (1, 0). Each step multiplies by A and '
                      'rescales to length 1. The arrow turns 0°, 26.6°, 45°, 53.1°, 56.3°, 57.5°, closing in on the '
                      'top eigenvector at 58.3°. The Rayleigh quotient gives 3.0, 3.5, 3.6, 3.6154, 3.6176, closing '
                      'in on λ₁ = 3.618. The gap shrinks by about λ₂/λ₁ = 1.382/3.618 = 0.38 each step')
    cx, cy, R = 170, 250, 190
    s.path(f'M {cx + R} {cy} A {R} {R} 0 0 0 {cx} {cy - R}', LIGHT, 1.5)
    t = math.radians(ang_true)
    s.line(cx, cy, cx + (R + 10) * math.cos(t), cy - (R + 10) * math.sin(t), RED, 2, '6 4')
    s.text(cx + (R + 14) * math.cos(t), cy - (R + 14) * math.sin(t), 'eigenvector 58.3°', 12, RED, 'start', 'bold')
    for i, (a, b) in enumerate(vs):
        col = BLUE if i else GREY
        arrow(s, cx, cy, cx + R * a, cy - R * b, col, 2)
        if i in (0, 1, 2, 5):                                # v3 and v4 crowd v5; label the ends
            s.text(cx + (R + 6) * a + 4, cy - (R + 6) * b + (12 if i == 0 else 4), f'v{"₀₁₂₃₄₅"[i]}', 11, col,
                   'start', 'bold')
    s.text(170, 285, 'v₀ = (1, 0); each step: v ← Av / ‖Av‖', 12, GREY)
    s.text(510, 60, 'Rayleigh quotient vᵀAv', 13, INK, 'middle', 'bold')
    for i, r in enumerate(rqs):
        s.text(470, 92 + i * 26, f'step {i + 1}:', 12, GREY, 'end')
        s.text(480, 92 + i * 26, f'{r:.4f}'.rstrip('0').rstrip('.') if i < 3 else f'{r:.4f}', 13, BLUE, 'start')
    s.text(510, 240, f'λ₁ = (5 + √5)/2 = {l1:.4f}', 13, RED, 'middle', 'bold')
    s.text(510, 268, f'gap shrinks × λ₂/λ₁ = {l2 / l1:.2f} per step', 12, GREY)
    s.save('sweep-eig-power.svg', OUT)


def eig_sensitivity():
    d = 1e-6
    # symmetric [[2, 1], [1, 2]] (eigenvalues 1, 3) plus d*[[0, 1], [1, 0]]: eigenvalues 2 ± (1 + d)
    sym = (2 - (1 + d), 2 + (1 + d))
    assert close(sym[0], 1 - d, 1e-15) and close(sym[1], 3 + d, 1e-15)
    # nonsymmetric [[1, 1000], [0, 1]] (eigenvalues 1, 1) plus d in the bottom-left: (1 - λ)² = 1000 d
    split = math.sqrt(1000 * d)
    non = (1 - split, 1 + split)
    assert close(split, 0.0316, 1e-4) and close(split / d, 31623, 1)
    s = Svg(640, 320, 'How far eigenvalues move when one entry changes by 10⁻⁶. Symmetric [2 1; 1 2] has '
                      'eigenvalues 1 and 3; a symmetric change of size 10⁻⁶ moves them to 1 − 10⁻⁶ and 3 + 10⁻⁶, no '
                      'further than the change. Nonsymmetric [1 1000; 0 1] has the eigenvalue 1 twice; putting 10⁻⁶ in '
                      'the bottom-left corner splits it into 0.968 and 1.032, a move of 0.0316, 31,623 times the change')
    s.text(320, 28, 'Change one entry by 10⁻⁶: where do the eigenvalues go?', 14, INK, 'middle', 'bold')
    rows = [(80, 'symmetric [2 1; 1 2]', GREEN, (0.5, 3.5), [1, 3], list(sym),
             'moved 10⁻⁶: exactly the size of the change'),
            (200, 'nonsymmetric [1 1000; 0 1]', RED, (0.9, 1.1), [1, 1], list(non),
             f'moved {split:.4f}: {split / d:,.0f} × the change')]
    for y, ttl, col, xr, before, after, note in rows:
        X = lambda v: 60 + (v - xr[0]) / (xr[1] - xr[0]) * 520  # noqa: E731
        s.text(60, y - 18, ttl, 13, col, 'start', 'bold')
        s.line(60, y + 20, 580, y + 20, INK, 1.5)
        for v in (xr[0], (xr[0] + xr[1]) / 2, xr[1]):
            s.text(X(v), y + 38, f'{v:g}', 11, GREY)
        for v in before:
            s.circle(X(v), y + 20, 7, 'none', GREY)
        for v in after:
            s.circle(X(v), y + 20, 4, col)
        s.text(320, y + 62, note, 12, col, 'middle', 'bold')
    s.text(320, 300, 'grey rings: before   dots: after   (note the zoomed scale in the second row)', 11, GREY)
    s.save('sweep-eig-sensitivity.svg', OUT)


def eig_svd_stages():
    A = [[3, 0], [4, 5]]
    # AᵀA = [[25, 20], [20, 25]]: eigenvalues 45 along (1, 1) and 5 along (1, -1)
    s1, s2 = math.sqrt(45), math.sqrt(5)
    r2 = 1 / math.sqrt(2)
    V = [[r2, r2], [r2, -r2]]                                # columns v1 = (1,1)/√2, v2 = (1,-1)/√2
    Av1 = [A[0][0] * r2 + A[0][1] * r2, A[1][0] * r2 + A[1][1] * r2]
    Av2 = [A[0][0] * r2 - A[0][1] * r2, A[1][0] * r2 - A[1][1] * r2]
    u1 = [Av1[0] / s1, Av1[1] / s1]
    u2 = [Av2[0] / s2, Av2[1] / s2]
    U = [[u1[0], u2[0]], [u1[1], u2[1]]]
    VT = [list(r) for r in zip(*V)]
    S = [[s1, 0], [0, s2]]
    rec = matmul(matmul(U, S), VT)
    assert all(close(rec[i][j], A[i][j], 1e-12) for i in range(2) for j in range(2))
    assert close(s1, 6.708, 1e-3) and close(s2, 2.236, 1e-3) and close(s1 * s2, 15, 1e-12)
    assert close(s1 / s2, 3, 1e-12) and close(u1[0] * u2[0] + u1[1] * u2[1], 0, 1e-12)
    s = Svg(700, 300, 'The SVD of A = [3 0; 4 5] as three moves on the unit circle. Vᵀ rotates the directions v₁ = '
                      '(1, 1)/√2 and v₂ = (1, −1)/√2 onto the axes. Σ stretches by σ₁ = √45 = 6.71 and σ₂ = √5 = '
                      '2.24. U rotates the result into place, giving the ellipse A makes. σ₁σ₂ = 15 = det A and the '
                      'condition number is σ₁/σ₂ = 3')
    circ = [(math.cos(t / 60 * math.pi), math.sin(t / 60 * math.pi)) for t in range(121)]

    def ap(M, p):
        return (M[0][0] * p[0] + M[0][1] * p[1], M[1][0] * p[0] + M[1][1] * p[1])
    stages = [('unit circle', lambda p: p, [(r2, r2), (r2, -r2)]),
              ('Vᵀ: rotate', lambda p: ap(VT, p), [(1, 0), (0, -1)]),
              ('Σ: stretch', lambda p: ap(S, ap(VT, p)), [(s1, 0), (0, -s2)]),
              ('U: rotate = A', lambda p: ap(A, p), [tuple(Av1), tuple(Av2)])]
    for i, (ttl, fn, vecs) in enumerate(stages):
        R = 1.25 if i < 2 else 7.2
        pl = Plot(s, 20 + i * 172, 250, 150, 150, (-R, R), (-R, R))
        s.line(pl.X(-R), pl.Y(0), pl.X(R), pl.Y(0), LIGHT, 1)
        s.line(pl.X(0), pl.Y(-R), pl.X(0), pl.Y(R), LIGHT, 1)
        poly(pl, [fn(p) for p in circ], BLUE, 2)
        for (vx, vy), col in zip(vecs, (GREEN, ORANGE)):
            arrow(s, pl.X(0), pl.Y(0), pl.X(vx), pl.Y(vy), col, 2.5)
        s.text(95 + i * 172, 80, ttl, 13, INK, 'middle', 'bold')
        if i < 3:
            arrow(s, 172 + i * 172, 175, 190 + i * 172, 175, GREY, 1.5)
    s.text(95 + 2 * 172, 270, 'σ₁ = 6.71, σ₂ = 2.24', 12, GREY)
    s.text(95 + 3 * 172, 270, 'κ = σ₁/σ₂ = 3', 12, GREY)
    s.text(350, 40, 'A = U Σ Vᵀ, for A = [3 0; 4 5]', 14, INK, 'middle', 'bold')
    s.save('sweep-eig-svd-stages.svg', OUT)


# ---------------- 08 Interpolation and approximation ----------------

def interp_lagrange():
    xs, ys = [1, 2, 4], [2, 3, 1]

    def basis(i, x):
        p = Fr(1)
        for j, xj in enumerate(xs):
            if j != i:
                p *= (Fr(x) - xj) / (xs[i] - xj)
        return p
    for i in range(3):
        assert [basis(i, x) for x in xs] == [int(i == j) for j in range(3)]
    p = lambda x: sum(ys[i] * basis(i, x) for i in range(3))  # noqa: E731
    assert [p(x) for x in xs] == ys
    assert [basis(i, 3) for i in range(3)] == [Fr(-1, 3), 1, Fr(1, 3)] and p(3) == Fr(8, 3)
    s = Svg(680, 300, 'Lagrange interpolation through (1, 2), (2, 3) and (4, 1), stage by stage. Each basis '
                      'polynomial is 1 at its own point and 0 at the other two: L₀ = (x − 2)(x − 4)/3, L₁ = −(x − 1)(x '
                      '− 4)/2, L₂ = (x − 1)(x − 2)/6. Weight each by its y and add: p = 2L₀ + 3L₁ + 1L₂ passes '
                      'through all three points. At x = 3: 2·(−1/3) + 3·1 + 1·(1/3) = 8/3')
    cols = [BLUE, ORANGE, GREEN]
    pl = Plot(s, 50, 250, 270, 190, (0.5, 4.5), (-1, 1.6))
    pl.axes([1, 2, 3, 4], [0, 1])
    for i in range(3):
        pl.curve(lambda x, i=i: float(basis(i, x)), cols[i], 0.5, 4.5)
        for j, xj in enumerate(xs):
            pl.dot(xj, int(i == j), cols[i], 4)
    s.text(185, 40, 'basis: each is 1 at its own point, 0 at the others', 12, INK, 'middle', 'bold')
    for i, lab in enumerate(['L₀', 'L₁', 'L₂']):
        s.text(70 + i * 70, 300 - 12, lab, 13, cols[i], 'start', 'bold')
    arrow(s, 335, 150, 370, 150, GREY, 1.5)
    pr = Plot(s, 410, 250, 250, 190, (0.5, 4.5), (-1, 4))
    pr.axes([1, 2, 3, 4], [0, 1, 2, 3], 'x')
    pr.curve(lambda x: float(p(x)), PURPLE, 0.5, 4.5)
    for x, y in zip(xs, ys):
        pr.dot(x, y, INK, 6)
    pr.dot(3, float(p(3)), RED, 5)
    s.text(pr.X(3) + 8, pr.Y(float(p(3))) - 8, 'p(3) = 8/3', 12, RED, 'start', 'bold')
    s.text(535, 40, 'p = 2L₀ + 3L₁ + 1L₂', 13, PURPLE, 'middle', 'bold')
    s.save('sweep-interp-lagrange.svg', OUT)


def lag_eval(xs, ys, x):
    t = 0.0
    for i, xi in enumerate(xs):
        p = ys[i]
        for j, xj in enumerate(xs):
            if j != i:
                p *= (x - xj) / (xi - xj)
        t += p
    return t


def interp_runge():
    f = lambda x: 1 / (1 + 25 * x * x)                      # noqa: E731
    xg = [-1 + 2 * i / 2000 for i in range(2001)]

    def nodes(n, cheb):
        return [math.cos(k * math.pi / n) for k in range(n + 1)] if cheb else [-1 + 2 * i / n for i in range(n + 1)]

    def maxerr(n, cheb):
        xs = nodes(n, cheb)
        ys = [f(x) for x in xs]
        return max(abs(lag_eval(xs, ys, x) - f(x)) for x in xg)
    eq = {n: maxerr(n, False) for n in (5, 10, 20)}
    ch = {n: maxerr(n, True) for n in (5, 10, 20)}
    assert close(eq[5], 0.433, 0.001) and close(eq[10], 1.916, 0.001) and eq[20] > 50
    assert close(ch[10], 0.132, 0.001) and ch[20] < 0.02
    assert eq[20] > eq[10] > eq[5] and ch[20] < ch[10]
    s = Svg(660, 340, 'Runge\'s function 1/(1 + 25x²) on [−1, 1] and two degree-10 interpolants through 11 points. '
                      'Through equally spaced points (orange) the curve swings far above and below near the ends; '
                      'the worst error is 1.92. Through Chebyshev points cos(kπ/10), bunched towards the ends (green), '
                      'it hugs the function; the worst error is 0.13. Equally spaced errors grow with the degree: '
                      '0.43 at degree 5, 1.92 at 10, over 50 at 20; Chebyshev errors shrink')
    pl = Plot(s, 60, 270, 400, 220, (-1, 1), (-0.6, 2.1))
    pl.axes([-1, -0.5, 0, 0.5, 1], [0, 1, 2], 'x')
    s.line(pl.X(-1), pl.Y(0), pl.X(1), pl.Y(0), LIGHT, 1)
    for cheb, col in [(False, ORANGE), (True, GREEN)]:
        xs = nodes(10, cheb)
        ys = [f(x) for x in xs]
        pts = [(x, max(-0.6, min(2.1, lag_eval(xs, ys, x)))) for x in xg[::5]]
        poly(pl, pts, col, 2)
        for x, y in zip(xs, ys):
            pl.dot(x, y, col, 4)
    pl.curve(f, INK, -1, 1, 300, 2)
    s.text(260, 30, 'Degree 10 through 11 points', 13, INK, 'middle', 'bold')
    s.text(pl.X(0.15), pl.Y(1.0) - 6, 'f(x) = 1/(1 + 25x²)', 12, INK, 'start', 'bold')
    s.text(490, 70, 'worst error', 13, INK, 'start', 'bold')
    s.text(490, 96, 'equally spaced', 12, ORANGE, 'start', 'bold')
    s.text(490, 152, 'Chebyshev', 12, GREEN, 'start', 'bold')
    s.text(500, 116, f'deg 5: {eq[5]:.2f},  deg 10: {eq[10]:.2f}', 12, ORANGE, 'start')
    s.text(500, 134, f'deg 20: {eq[20]:.0f}', 12, ORANGE, 'start')
    s.text(500, 172, f'deg 5: {ch[5]:.2f},  deg 10: {ch[10]:.2f}', 12, GREEN, 'start')
    s.text(500, 190, f'deg 20: {ch[20]:.3f}', 12, GREEN, 'start')
    s.text(490, 232, 'more points: worse', 12, ORANGE, 'start', 'bold')
    s.text(490, 250, 'when equally spaced', 12, ORANGE, 'start')
    s.save('sweep-interp-runge.svg', OUT)


def interp_least_squares():
    xs = [0, 1, 2, 3, 4, 5]
    ys = [1.2, 2.8, 5.1, 6.9, 9.2, 10.8]

    def fit(xs, ys):
        n = len(xs)
        mx, my = sum(xs) / n, sum(ys) / n
        m = sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / sum((x - mx) ** 2 for x in xs)
        return m, my - m * mx

    def sse(m, c, xs, ys):
        return sum((y - (m * x + c)) ** 2 for x, y in zip(xs, ys))
    m, c = fit(xs, ys)
    e = sse(m, c, xs, ys)
    assert close(m, 1.9714, 1e-4) and close(c, 1.0714, 1e-4) and close(e, 0.1657, 1e-4)
    assert sse(m + 0.05, c, xs, ys) > e and sse(m, c - 0.05, xs, ys) > e   # it really is the minimum
    yo = ys[:4] + [3.0] + ys[5:]                             # one bad reading at x = 4
    mo, co = fit(xs, yo)
    assert close(mo, 1.44, 1e-4) and close(co, 1.3667, 1e-4)
    big = (yo[4] - (mo * 4 + co)) ** 2
    assert close(big, 17.03, 0.01) and close(big / sse(mo, co, xs, yo), 0.70, 0.005)
    s = Svg(660, 320, 'Least squares as squares. Left: six readings and the line that makes the total area of the '
                      'residual squares smallest, y = 1.97x + 1.07, total 0.17. Right: the same readings with one bad '
                      'value at x = 4 (3.0 instead of 9.2). Its square is so big that the line tilts towards it: y = '
                      '1.44x + 1.37, and that one square, 17.0, is 70% of the total of 24.2')
    for x0, ys_, (mm, cc), ttl, col in [(20, ys, (m, c), f'y = {m:.2f}x + {c:.2f}', GREEN),
                                       (340, yo, (mo, co), f'one outlier: y = {mo:.2f}x + {co:.2f}', RED)]:
        pl = Plot(s, x0 + 40, 270, 250, 220, (-0.5, 5.5), (0, 12))
        pl.axes([0, 1, 2, 3, 4, 5], [0, 4, 8, 12])
        for x, y in zip(xs, ys_):
            yh = mm * x + cc
            side = abs(pl.Y(y) - pl.Y(yh))
            s.rect(pl.X(x), min(pl.Y(y), pl.Y(yh)), side, side, ORANGE, stroke=ORANGE, opacity=0.25)
            pl.dot(x, y, BLUE, 5)
        pl.curve(lambda x: mm * x + cc, col, -0.5, 5.5, 2, 2.5)
        s.text(x0 + 165, 32, ttl, 13, col, 'middle', 'bold')
        tot = sse(mm, cc, xs, ys_)
        s.text(x0 + 165, 306, f'total squared residual {tot:.3g}', 12, GREY)
    s.save('sweep-interp-least-squares.svg', OUT)


if __name__ == '__main__':
    num_derivative_u()
    num_conditioning_lines()
    num_convergence_race()
    num_float_spacing()
    num_cancellation()
    num_log_condition()
    num_forward_backward()
    root_problem()
    root_bisection()
    root_newton()
    root_secant()
    root_newton_2d()
    ls_inverse_fill()
    ls_lu()
    ls_pivot()
    ls_cholesky()
    ls_condition_ellipse()
    ls_cg_rate()
    eig_power()
    eig_sensitivity()
    eig_svd_stages()
    interp_lagrange()
    interp_runge()
    interp_least_squares()
