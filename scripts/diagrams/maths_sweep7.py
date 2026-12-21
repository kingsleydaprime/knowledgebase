"""Draw the pictures for mathematics picture sweep batch 7 (numerical methods), and check their numbers.

    python3 scripts/diagrams/maths_sweep7.py      # run from the vault root

Batch 7 is 07-applied-and-computational/01-numerical-methods. It lives in its own file because
maths_sweep.py (batches 1-6) is already over 5,000 lines; the helpers are imported from there.
Every number a picture shows is computed here (plain Python floats, the same IEEE doubles the
lessons talk about) and asserted against the value the lesson prints.
Output: mathematics/images/sweep-num-*, sweep-root-*, sweep-ls-*, sweep-eig-*, sweep-interp-*.

Batch 7a (2026-12-09): why numerical methods, floating point, root finding, linear systems,
eigenvalues, interpolation.
Batch 7b (2026-12-09): Riemann sums, quadrature, ODEs, PDEs, optimisation, practice exercises.
"""
import math
import os
import random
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


def num_secant_tangent(h=0.5, name='sweep-num-secant-tangent.svg'):
    # 01 part 1, worked examples 1-3: the forward difference is the slope of a chord, not the tangent
    x = 1.0
    r7 = lambda v: round(v, 7)                               # noqa: E731  the lesson works to 7 decimals
    fd = (r7(math.sin(x + h)) - r7(math.sin(x))) / h
    true = r7(math.cos(x))
    err = true - fd
    pred = h / 2 * r7(math.sin(x))                           # (h/2)|f''(x)|, f'' = -sin x
    assert r7(math.sin(1)) == 0.841471 and true == 0.5403023
    if h == 0.5:
        assert r7(math.sin(1.5)) == 0.997495 and close(fd, 0.312048, 1e-7)
        assert close(err, 0.2282543, 1e-7) and close(pred, 0.2103678, 1e-7)
        xr, yr, xt, yt = (0.4, 1.8), (0.3, 1.2), (0.5, 1, 1.5), (0.4, 0.6, 0.8, 1.0, 1.2)
    else:
        assert h == 0.1 and r7(math.sin(1.1)) == 0.8912074 and close(fd, 0.497364, 1e-7)
        assert close(err, 0.0429383, 1e-7) and close(pred, 0.0420736, 1e-7)
        xr, yr, xt, yt = (0.85, 1.25), (0.74, 0.96), (0.9, 1, 1.1, 1.2), (0.75, 0.8, 0.85, 0.9, 0.95)
    s = Svg(620, 340, f'The curve y = sin x near x = 1. At x = 1 the tangent (green) has the true slope '
                      f'cos 1 = 0.540. The chord (orange) from (1, 0.841) to ({1 + h:g}, {math.sin(1 + h):.3f}), a step '
                      f'h = {h:g}, has slope {fd:.3f}. The forward difference gives the chord slope, so it is short by '
                      f'{err:.3f}: that gap is the truncation error')
    pl = Plot(s, 70, 290, 500, 240, xr, yr)
    pl.axes(xt=xt, yt=yt, xl='x', yl='y')
    pl.curve(math.sin, BLUE, xr[0], xr[1], 200, 2.5)
    lo, hi = xr[0] + 0.03 * (xr[1] - xr[0]), xr[1] - 0.03 * (xr[1] - xr[0])
    pl.curve(lambda t: math.sin(1) + true * (t - 1), GREEN, lo, hi, 2, 2)
    pl.curve(lambda t: math.sin(1) + fd * (t - 1), ORANGE, lo, hi, 2, 2)
    pl.dot(1, math.sin(1), INK, 5)
    pl.dot(1 + h, math.sin(1 + h), ORANGE, 5)
    yb = yr[0] + 0.03 * (yr[1] - yr[0])
    s.line(pl.X(1), pl.Y(yb), pl.X(1 + h), pl.Y(yb), INK, 1.2)
    s.text(pl.X(1 + h / 2), pl.Y(yb) - 6, f'h = {h:g}', 12, INK)
    s.text(pl.X(hi), pl.Y(yr[0] + 0.36 * (yr[1] - yr[0])), f'tangent: slope {true:.3f} (true)', 12, GREEN, 'end', 'bold')
    s.text(pl.X(hi), pl.Y(yr[0] + 0.28 * (yr[1] - yr[0])), f'chord: slope {fd:.3f} (forward difference)', 12, ORANGE, 'end', 'bold')
    s.text(pl.X(lo), pl.Y(yr[0] + 0.85 * (yr[1] - yr[0])), 'y = sin x', 12, BLUE, 'start', 'bold')
    s.text(310, 22, f'h = {h:g}: the chord slope misses the tangent slope by {err:.3f}', 13, INK, 'middle', 'bold')
    s.save(name, OUT)


def num_error_bound():
    # 01 worked example 2: total error bound E(h) = (M/2)h + eps|f|/h, minimised at h* = sqrt(2 eps |f| / M)
    M = f = math.sin(1)
    hs = math.sqrt(2 * EPS * f / M)
    E = lambda h: M / 2 * h + EPS * f / h                    # noqa: E731
    assert close(hs, 2.107e-8, 1e-11) and close(math.sqrt(2 * EPS), hs, 1e-15)
    assert close(E(hs), 1.773e-8, 1e-11) and close(E(hs), M * hs, 1e-20)
    assert E(hs) < E(hs * 1.5) and E(hs) < E(hs / 1.5)
    t1, t2 = 0.8414710 / 2 * 2.107e-8, 2.22e-16 * 0.8414710 / 2.107e-8   # the lesson's rounded working
    assert close(t1, 8.865e-9, 1e-12) and close(t2, 8.866e-9, 1e-12) and close(t1 + t2, 1.773e-8, 1e-11)
    assert close(math.sqrt(4.44e-16), 2.107e-8, 1e-11)
    s = Svg(620, 340, 'The error bound for the forward-difference slope of sin x at x = 1, on log scales, with h '
                      'shrinking to the right. The truncation part (M/2)h falls as h shrinks; the rounding part ε|f|/h '
                      'rises. Their sum is a V with its lowest point at h* = 2.1 × 10⁻⁸, where the bound is '
                      '1.8 × 10⁻⁸')
    pl = Plot(s, 80, 280, 500, 230, (0.5, 14.5), (-17, 0.5))
    pl.axes(xl='h  (smaller to the right)', yl='error bound')
    xticks(pl, [1, 4, 8, 12], ['10⁻¹', '10⁻⁴', '10⁻⁸', '10⁻¹²'])
    yticks(pl, [0, -4, -8, -12, -16], ['1', '10⁻⁴', '10⁻⁸', '10⁻¹²', '10⁻¹⁶'])
    ks = [1 + 13 * i / 260 for i in range(261)]
    poly(pl, [(k, math.log10(M / 2 * 10 ** -k)) for k in ks], ORANGE, 2, '6 4')
    poly(pl, [(k, math.log10(EPS * f / 10 ** -k)) for k in ks], PURPLE, 2, '6 4')
    poly(pl, [(k, math.log10(E(10 ** -k))) for k in ks], BLUE, 2.5)
    kx = -math.log10(hs)
    pl.dot(kx, math.log10(E(hs)), RED, 6)
    s.text(pl.X(kx), pl.Y(-3.5), 'lowest: h* = 2.1 × 10⁻⁸, bound 1.8 × 10⁻⁸', 12, RED, 'middle', 'bold')
    s.text(pl.X(13.8), pl.Y(-8.5), 'truncation (M/2)·h', 12, ORANGE, 'end', 'bold')
    s.text(pl.X(1.2), pl.Y(-10.5), 'rounding ε|f|/h', 12, PURPLE, 'start', 'bold')
    s.text(pl.X(1.4), pl.Y(-1.0), 'sum', 12, BLUE, 'start', 'bold')
    s.text(310, 22, 'The error bound E(h) = (M/2)h + ε|f|/h for the slope of sin x at x = 1', 13, INK, 'middle', 'bold')
    s.save('sweep-num-error-bound.svg', OUT)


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
    data = 0.0005 / 1.01                                     # read as 1.010, good to ±0.0005
    assert close(fwd, 1.12e-14, 1e-16) and close(k * data, 0.050, 0.001)
    s = Svg(660, 300, 'Forward and backward error for ln x at x = 1.01. The computed answer is exactly ln of a '
                      'slightly different input: the backward error is about 1.1 × 10⁻¹⁶, relative. The condition '
                      'number 100.5 multiplies it, so the forward error, how far the answer is from the true ln '
                      '1.01, is at most about 1.1 × 10⁻¹⁴. If 1.01 was measured as 1.010, good to ±0.0005, the data is '
                      'already uncertain by 5 × 10⁻⁴, which becomes 5% in the answer: the arithmetic is not the problem')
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
    s.text(330, 232, 'But if x was measured as 1.010 ± 0.0005, the data is already off by up to 5 × 10⁻⁴:', 12, GREY)
    s.text(330, 256, f'100.5 × 5 × 10⁻⁴ ≈ {k * data:.0%} in the answer, from the measurement, not the arithmetic',
           12, RED, 'middle', 'bold')
    s.save('sweep-num-forward-backward.svg', OUT)


def r4(x):
    """Round to 4 significant figures: the toy calculator of Floating Point and Error 1."""
    from decimal import Context, Decimal
    return float(Context(prec=4).plus(Decimal(repr(x))))


def num_four_digit_cancellation():
    # worked example 2: x^2 - 1000x + 1 = 0 on a 4-figure calculator
    disc = r4(r4(1000 ** 2) - 4)
    root = r4(math.sqrt(disc))
    naive = r4(r4(1000 - root) / 2)
    big = r4(r4(1000 + root) / 2)
    small = r4(1 / big)
    true_small = 500 - math.sqrt(249999)
    assert disc == 1e6 and root == 1000.0 and naive == 0.0 and big == 1000.0 and small == 0.001
    assert close(true_small, 0.001000001, 1e-12)
    # worked example 3: sqrt(10001) - sqrt(10000) on the same calculator
    a, b = r4(math.sqrt(10001)), r4(math.sqrt(10000))
    assert close(math.sqrt(10001), 100.005, 1e-5) and a == 100.0 and b == 100.0 and r4(a - b) == 0.0
    better = r4(1 / r4(a + b))
    true_diff = math.sqrt(10001) - 100
    assert better == 0.005 and close(true_diff, 0.0049999, 1e-7)
    assert close((better - true_diff) / true_diff, 2.5e-5, 1e-7)
    s = Svg(680, 360, 'Cancellation on a calculator that keeps 4 significant figures. Top, the small root of x² − '
                      '1000x + 1 = 0: b² − 4ac = 999,996 rounds to 1,000,000, its square root is 1000, and the '
                      'textbook (1000 − 1000)/2 gives 0, 100% wrong; the stable way adds instead, big root (1000 + '
                      '1000)/2 = 1000, small root 1/1000 = 0.001000, against the true 0.001000001. Bottom, √10001 − '
                      '√10000: both roots round to 100.0 and the difference is 0; rewritten as 1/(100.0 + 100.0) it '
                      'is 0.005000, against the true 0.0049999')
    s.text(340, 26, 'A calculator that keeps 4 significant figures', 14, INK, 'middle', 'bold')
    rows = [(60, 'Small root of x² − 1000x + 1 = 0',
             ['b² − 4ac = 999,996 → 1,000,000', '√ = 1000', '(1000 − 1000) / 2 = 0'],
             ['big root (1000 + 1000) / 2 = 1000', 'small root 1 / 1000 = 0.001000'],
             'true 0.001000001'),
            (215, '√10001 − √10000',
             ['√10001 = 100.005 → 100.0', '√10000 = 100.0', '100.0 − 100.0 = 0'],
             ['1 / (100.0 + 100.0)', '= 1 / 200.0 = 0.005000'],
             'true 0.0049999')]
    for y, ttl, bad, good, truth in rows:
        s.text(30, y, ttl, 13, INK, 'start', 'bold')
        s.text(30, y + 22, 'Subtract (textbook)', 12, RED, 'start', 'bold')
        s.text(360, y + 22, 'Rewrite so nothing is subtracted', 12, GREEN, 'start', 'bold')
        for i, t in enumerate(bad):
            s.text(30, y + 44 + i * 20, t, 12, INK, 'start')
        for i, t in enumerate(good):
            s.text(360, y + 44 + i * 20, t, 12, INK, 'start')
        box(s, 30, y + 100, 250, 34, 'answer 0: every digit lost', RED, 12)
        box(s, 360, y + 100, 290, 34, f'good to 4 figures ({truth})', GREEN, 12)
    s.save('sweep-num-four-digit-cancellation.svg', OUT)


def num_swallowed_sum():
    naive, small = [1000.0], [0.0]
    for _ in range(10):
        naive.append(r4(naive[-1] + 0.4))
        small.append(r4(small[-1] + 0.4))
    last = r4(1000 + small[-1])
    assert naive == [1000.0] * 11 and close(small[-1], 4.0, 1e-12) and last == 1004.0
    assert r4(1000.4) == 1000.0
    s = Svg(640, 330, 'Adding 0.4 to 1000 ten times on a 4-figure calculator. Added one at a time to the 1000, '
                      'each 1000.4 rounds back to 1000, so the total stays 1000 after all ten additions: 4 is lost. '
                      'Added to each other first, the ten 0.4s make 4.0, and 1000 + 4.0 = 1004, the true total')
    pl = Plot(s, 80, 260, 380, 190, (0, 10), (995, 1006))
    pl.axes(xt=range(0, 11, 2), yt=(1000, 1004), xl='number of 0.4s added', yl='running total')
    poly(pl, [(i, 1000 + 0.4 * i) for i in range(11)], GREEN, 2, dash='6 4')
    poly(pl, [(i, v) for i, v in enumerate(naive)], RED, 3)
    for i, v in enumerate(naive):
        pl.dot(i, v, RED, 4)
    pl.dot(10, 1004, GREEN, 6)
    s.text(pl.X(10) - 6, pl.Y(1004) - 12, 'true 1004', 12, GREEN, 'end', 'bold')
    s.text(pl.X(5), pl.Y(1000) + 22, 'one at a time: 1000.4 → 1000, every time', 12, RED, 'middle', 'bold')
    box(s, 485, 70, 135, 60, '1000 + 0.4', RED, 13, sub='= 1000.4 → 1000')
    box(s, 485, 150, 135, 60, 'ten 0.4s first', GREEN, 13, sub='= 4.0')
    box(s, 485, 220, 135, 50, '1000 + 4.0 = 1004', GREEN, 13)
    s.text(320, 312, 'Small numbers added to a big one are swallowed; added to each other first, they survive', 12,
           GREY)
    s.save('sweep-num-swallowed-sum.svg', OUT)


def num_amplification():
    # worked examples 1 and 2 of Floating Point and Error 2: the same 10^-6 input error, two condition numbers
    rel_in = 1e-6
    out_exp = math.exp(10 * (1 + rel_in)) / math.exp(10) - 1
    x, xt = 1.001, 1.001 * (1 + rel_in)
    out_sub = ((xt - 1) - (x - 1)) / (x - 1)
    assert close(out_exp, 1.0e-5, 1e-9) and close(out_sub, 1.001e-3, 1e-7)
    assert close(10 * rel_in, out_exp, 1e-9) and close(x / (x - 1), 1001, 1e-6)
    s = Svg(640, 320, 'The same relative input error of 10⁻⁶ through two calculations, on a log scale. Through '
                      'e to the x at x = 10 the condition number is 10, so the output error is 10⁻⁵, ten times '
                      'bigger. Through x − 1 at x = 1.001 the condition number is 1001, so the output error is about '
                      '10⁻³, a thousand times bigger')
    s.text(320, 26, 'Output error = κ × input error', 14, INK, 'middle', 'bold')
    pl = Plot(s, 90, 270, 500, 200, (0, 3), (-7, -2))
    pl.axes()
    yticks(pl, range(-7, -1), [f'10{sup(e)}' for e in range(-7, -1)])
    bars = [(0.5, rel_in, BLUE, 'input', 'error 10⁻⁶'),
            (1.5, out_exp, ORANGE, 'eˣ at x = 10', 'κ = 10 → 10⁻⁵'),
            (2.5, out_sub, RED, 'x − 1 at x = 1.001', 'κ = 1001 → 10⁻³')]
    for cx, v, col, lab, note in bars:
        top = pl.Y(math.log10(v))
        s.rect(pl.X(cx) - 45, top, 90, pl.y0 - top, col, opacity=0.75)
        s.text(pl.X(cx), pl.y0 + 20, lab, 12, INK)
        s.text(pl.X(cx), top - 8, note, 12, col, 'middle', 'bold')
    s.text(30, 60, 'relative error', 12, INK, 'start')
    s.save('sweep-num-amplification.svg', OUT)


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

def root_double_root():
    f = lambda x: x ** 3 - 3 * x + 2                         # noqa: E731  (x − 1)²(x + 2)
    df = lambda x: 3 * x * x - 3                             # noqa: E731
    assert f(2) == 4 and df(2) == 9 and f(1) == 0 and df(1) == 0
    runs = {}
    for m in (1, 2):
        x, errs = 2.0, [1.0]
        for _ in range(6):
            x = x - m * f(x) / df(x)
            errs.append(abs(x - 1))
        runs[m] = errs
    plain, fixed = runs[1], runs[2]
    assert close(plain[1], 0.5556, 1e-4) and close(plain[2], 0.2979, 1e-4) and close(plain[3], 0.1554, 1e-4)
    assert close(plain[6], 0.0203, 1e-4)
    assert all(0.49 < plain[k + 1] / plain[k] < 0.56 for k in range(6))   # error about halves: linear
    assert close(fixed[1], 0.1111, 1e-4) and close(fixed[2], 0.00195, 1e-5) and close(fixed[3], 6.3e-7, 1e-8)
    assert close(fixed[4], 1.6e-10, 1e-11) and close(fixed[5], 4.8e-7, 1e-8)  # stalls near √ε, then jumps back
    assert close(fixed[6], 6.6e-12, 1e-13)
    s = Svg(620, 340, 'Newton on the double root of f(x) = x³ − 3x + 2 = (x − 1)²(x + 2), from x₀ = 2, measured. '
                      'Plain Newton: errors 1, 0.56, 0.30, 0.16, 0.080, 0.040, 0.020, halving every step, a straight '
                      'line on a log scale like bisection. Newton with the step doubled (m = 2): errors 1, 0.11, '
                      '0.0019, 6.3 × 10⁻⁷, 1.6 × 10⁻¹⁰, then back up to 4.8 × 10⁻⁷ and down to 6.6 × 10⁻¹²: near a double root rounding '
                      'makes the error jump about instead of settling, around √ε = 1.5 × 10⁻⁸')
    pl = Plot(s, 80, 285, 480, 235, (-0.3, 6.3), (-12, 0.3))
    pl.axes(xl='step', yl='error')
    xticks(pl, range(0, 7), [str(k) for k in range(0, 7)])
    yticks(pl, [0, -2, -4, -6, -8, -10], ['1', '10⁻²', '10⁻⁴', '10⁻⁶', '10⁻⁸', '10⁻¹⁰'])
    for data, col, name, k, dy in [(plain, ORANGE, 'plain Newton: error halves', 4, -14),
                                   (fixed, GREEN, 'step × 2: digits double, then rounding', 2, 4)]:
        pts = [(k2, math.log10(e)) for k2, e in enumerate(data)]
        poly(pl, pts, col, 2.5)
        for px, py in pts:
            pl.dot(px, py, col, 5)
        s.text(pl.X(pts[k][0]) + 10, pl.Y(pts[k][1]) + dy, name, 12, col, 'start', 'bold')
    sq = math.log10(math.sqrt(EPS))
    s.line(pl.X(-0.3), pl.Y(sq), pl.X(6.3), pl.Y(sq), GREY, 1, '4 4')
    s.text(pl.X(6.3), pl.Y(sq) - 6, '√ε ≈ 1.5 × 10⁻⁸', 11, GREY, 'end')
    s.text(310, 22, 'Measured: Newton on (x − 1)²(x + 2) from 2', 13, INK, 'middle', 'bold')
    s.save('sweep-root-double-root.svg', OUT)


def root_cost_race():
    f = lambda x: x ** 3 - 2 * x - 5                         # noqa: E731
    df = lambda x: 3 * x * x - 2                             # noqa: E731
    r = bisect(f, 2.0, 3.0, 1e-15)
    tol = 1e-12
    x, ev, newt = 3.0, 0, []                                 # each Newton step: f and f′, 2 evaluations
    while True:
        x = x - f(x) / df(x)
        ev += 2
        newt.append((ev, abs(x - r)))
        if abs(x - r) < tol:
            break
    a, b, ev = 2.0, 3.0, 2                                   # secant: f(2), f(3), then 1 per step
    fa, fb, sec = f(a), f(b), []
    while True:
        c = b - fb * (b - a) / (fb - fa)
        a, fa, b, fb = b, fb, c, f(c)
        ev += 1
        sec.append((ev, abs(b - r)))
        if abs(b - r) < tol:
            break
    a, b, ev, bis = 2.0, 3.0, 2, []                          # bisection: f(2), f(3), then 1 per midpoint
    fa = f(a)
    while True:
        c = a + (b - a) / 2
        fc = f(c)
        ev += 1
        if (fc > 0) == (fa > 0):
            a, fa = c, fc
        else:
            b = c
        bis.append((ev, abs(c - r)))
        if b - a < tol:
            break
    assert newt[-1][0] == 10 and sec[-1][0] == 8 and bis[-1][0] == 42, (newt[-1], sec[-1], bis[-1])
    assert close(newt[3][1], 1.92e-7, 1e-9) and close(sec[4][1], 3.15e-10, 1e-12)
    s = Svg(620, 340, 'Cost to find the root of x³ − 2x − 5 to an error below 10⁻¹², counted in evaluations of f '
                      'or f′, measured. Newton from 3 costs two per step (f and f′) and gets there after 10. The '
                      'secant method from 2 and 3 costs one per step plus the two starting values and gets there '
                      'after 8. Bisection on [2, 3] needs 42, its error falling by about half per evaluation')
    pl = Plot(s, 80, 285, 480, 235, (0, 44), (-16, 0.3))
    pl.axes(xl='evaluations of f or f′', yl='error')
    xticks(pl, [0, 10, 20, 30, 40], ['0', '10', '20', '30', '40'])
    yticks(pl, [0, -4, -8, -12, -16], ['1', '10⁻⁴', '10⁻⁸', '10⁻¹²', '10⁻¹⁶'])
    s.line(pl.X(0), pl.Y(-12), pl.X(44), pl.Y(-12), GREY, 1, '4 4')
    lg = lambda e: math.log10(max(e, 1e-16))                 # noqa: E731
    for data, col, name in [(bis, GREEN, 'bisection: 42'), (sec, ORANGE, 'secant: 8'), (newt, RED, 'Newton: 10')]:
        pts = [(e, lg(v)) for e, v in data]
        poly(pl, pts, col, 2.5)
        for px, py in pts:
            pl.dot(px, py, col, 4 if col == GREEN else 5)
        ex, ey = pts[-1]
        dx = {GREEN: -10, ORANGE: 10, RED: 10}[col]
        s.text(pl.X(ex) + dx, pl.Y(ey) + (18 if col == GREEN else 4), name, 12, col, 'end' if dx < 0 else 'start',
               'bold')
    s.text(310, 22, 'Measured: evaluations to reach an error below 10⁻¹²', 13, INK, 'middle', 'bold')
    s.save('sweep-root-cost-race.svg', OUT)


def root_scaled_residual():
    f = lambda x: 1e-9 * (x - 3)                             # noqa: E731
    tol = 1e-6
    lo, hi = 3 - tol / 1e-9, 3 + tol / 1e-9
    assert close(lo, -997, 1e-6) and close(hi, 1003, 1e-6)
    assert close(f(100), 9.7e-8, 1e-15) and abs(f(100)) < tol
    s = Svg(620, 300, 'A badly scaled function fools the test |f(x)| < 10⁻⁶. f(x) = 10⁻⁹(x − 3) has its root at '
                      '3, but it is so flat that every x from −997 to 1003 passes the test (shaded band). A solver '
                      'that stops at x = 100, where f = 9.7 × 10⁻⁸, reports success while 97 away from the root. '
                      'Multiplying f by 10⁹ gives x − 3, and the same test then pins x to within 10⁻⁶ of 3')
    pl = Plot(s, 70, 220, 500, 160, (-1300, 1300), (-1.6, 1.6))      # y in units of 10⁻⁶
    s.rect(pl.X(lo), pl.Y(1), pl.X(hi) - pl.X(lo), pl.Y(-1) - pl.Y(1), GREEN, opacity=0.15)
    s.line(pl.X(-1300), pl.Y(0), pl.X(1300), pl.Y(0), INK, 1.5)
    for v in (1, -1):
        s.line(pl.X(-1300), pl.Y(v), pl.X(1300), pl.Y(v), GREY, 1, '4 4')
    s.text(pl.X(-1300) - 6, pl.Y(1) + 4, '10⁻⁶', 11, GREY, 'end')
    s.text(pl.X(-1300) - 6, pl.Y(-1) + 4, '−10⁻⁶', 11, GREY, 'end')
    pl.curve(lambda x: f(x) * 1e6, BLUE, -1300, 1300)
    for t in (-997, 3, 1003):
        s.line(pl.X(t), pl.Y(0), pl.X(t), pl.Y(0) + 5)
        s.text(pl.X(t), pl.Y(0) + 32 if t == 3 else pl.Y(0) + 18, f'{t:g}', 11, GREY)
    pl.dot(3, 0, RED, 5)
    pl.dot(100, f(100) * 1e6, ORANGE, 6)
    s.text(pl.X(100) - 12, pl.Y(f(100) * 1e6) - 12, 'x = 100 passes: f = 9.7 × 10⁻⁸', 12, ORANGE, 'end', 'bold')
    s.text(pl.X(0), pl.Y(-1) + 40, 'every x in the band passes |f(x)| < 10⁻⁶', 12, GREEN, 'middle', 'bold')
    s.text(310, 22, 'f(x) = 10⁻⁹(x − 3): the residual test accepts x = 100', 13, INK, 'middle', 'bold')
    s.text(310, 285, 'rescaled to x − 3, the same test accepts only |x − 3| < 10⁻⁶', 12, INK, 'middle')
    s.save('sweep-root-scaled-residual.svg', OUT)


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


def ls_factor_once():
    """Linear Systems 1, worked example 3: 100 right-hand sides, n = 1000."""
    n, k = 1000, 100
    factor, solve = Fr(2, 3) * n ** 3, 2 * n ** 2
    once = factor + k * solve
    each = k * (factor + solve)
    assert solve == 2_000_000 and close(float(factor), 6.667e8, 1e5)
    assert close(float(once), 8.667e8, 1e5) and close(float(each), 6.687e10, 1e7)
    assert close(float(each / once), 77.15, 0.01)
    s = Svg(640, 300, 'Factor once, solve many, for n = 1000 unknowns and 100 right-hand sides. Solving each one '
                      'from scratch costs 100 × (⅔n³ + 2n²) = 6.69 × 10¹⁰ operations. Factoring once and doing two '
                      'triangular solves per right-hand side costs ⅔n³ + 100 × 2n² = 8.67 × 10⁸, about 77 times less. '
                      'The bar lengths are drawn to scale')
    s.text(320, 26, 'n = 1000, 100 right-hand sides: operation count', 13, INK, 'middle', 'bold')
    w = 480 / float(each)
    rows = [(70, 'solve each from scratch', RED, float(each), '6.69 × 10¹⁰'),
            (170, 'factor once, then 100 × 2 solves', GREEN, float(once), '8.67 × 10⁸')]
    for y, lab, col, v, txt in rows:
        s.text(60, y, lab, 12, col, 'start', 'bold')
        s.rect(60, y + 10, max(v * w, 2), 34, col, opacity=0.5)
        s.text(60 + max(v * w, 2) + 8, y + 32, txt, 12, INK, 'start')
    s.text(320, 262, f'{float(each / once):.0f} times fewer operations: the factorisation is the expensive part,',
           12, INK, 'middle')
    s.text(320, 282, 'and it depends only on A, not on b', 12, INK, 'middle')
    s.save('sweep-ls-factor-once.svg', OUT)


def householder_ls(A, b):
    """Least squares by Householder QR, plain floats."""
    m, n = len(A), len(A[0])
    R, c = [r[:] for r in A], b[:]
    for j in range(n):
        x = [R[i][j] for i in range(j, m)]
        nx = math.sqrt(sum(v * v for v in x))
        v = x[:]
        v[0] -= -nx if x[0] >= 0 else nx
        nv = sum(t * t for t in v)
        for col in range(j, n):
            d = sum(v[i - j] * R[i][col] for i in range(j, m))
            for i in range(j, m):
                R[i][col] -= 2 * d / nv * v[i - j]
        d = sum(v[i - j] * c[i] for i in range(j, m))
        for i in range(j, m):
            c[i] -= 2 * d / nv * v[i - j]
    x = [0.0] * n
    for i in reversed(range(n)):
        x[i] = (c[i] - sum(R[i][q] * x[q] for q in range(i + 1, n))) / R[i][i]
    return x


def normal_eq_2(A, b):
    """Form AᵀA and Aᵀb in floats and solve the 2 × 2 by Cramer; None if AᵀA is singular."""
    M = [[sum(r[i] * r[j] for r in A) for j in range(2)] for i in range(2)]
    v = [sum(r[i] * bb for r, bb in zip(A, b)) for i in range(2)]
    det = M[0][0] * M[1][1] - M[0][1] * M[1][0]
    if det == 0:
        return None, M
    return [(v[0] * M[1][1] - M[0][1] * v[1]) / det, (M[0][0] * v[1] - M[1][0] * v[0]) / det], M


def ls_normal_equations():
    """Linear Systems 2, worked example 3: the normal equations lose what QR keeps."""
    res = {}
    for e in (1e-7, 1e-8):
        A, b = [[1.0, 1.0], [e, 0.0], [0.0, e]], [3.0, e, 2 * e]       # exact answer x = (1, 2)
        xq = householder_ls(A, b)
        xn, M = normal_eq_2(A, b)
        res[e] = (xq, xn, M)
        assert max(abs(xq[0] - 1), abs(xq[1] - 2)) < 1e-14
    xq7, xn7, _ = res[1e-7]
    assert close(xn7[0], 1.0222, 1e-4) and xn7[1] == 2.0                # 2.2% wrong
    xq8, xn8, M8 = res[1e-8]
    assert xn8 is None and M8 == [[1.0, 1.0], [1.0, 1.0]]               # 1 + 10⁻¹⁶ rounded to 1
    assert 1.0 + 1e-16 == 1.0 and 1.0 + 1e-14 != 1.0
    assert close(math.sqrt(2) / 1e-8, 1.414e8, 1e5)                       # κ(A) = √(2 + ε²)/ε
    s = Svg(660, 320, 'Least squares on A = [1 1; ε 0; 0 ε] with b chosen so the answer is x = (1, 2), solved in '
                      'double precision two ways. At ε = 10⁻⁷ QR gives (1, 2) to 15 digits while the normal '
                      'equations give x₁ = 1.0222, 2.2% wrong. At ε = 10⁻⁸ the diagonal of AᵀA is 1 + 10⁻¹⁶, which '
                      'rounds to 1, so AᵀA becomes [1 1; 1 1], a singular matrix, and the normal equations have no '
                      'answer at all; QR still gives (1, 2)')
    s.text(330, 26, 'A = [1 1; ε 0; 0 ε], true answer x = (1, 2), run in double', 13, INK, 'middle', 'bold')
    s.text(200, 62, 'QR', 14, GREEN, 'middle', 'bold')
    s.text(480, 62, 'normal equations AᵀA x = Aᵀb', 14, RED, 'middle', 'bold')
    for y, e, q, nrm in [(90, '10⁻⁷', 'x = (1, 2), error < 10⁻¹⁴', f'x = ({xn7[0]:.4f}, 2): 2.2% wrong'),
                         (190, '10⁻⁸', 'x = (1, 2), error < 10⁻¹⁴', 'AᵀA = [1 1; 1 1]: singular, no answer')]:
        s.text(20, y + 30, f'ε = {e}', 14, INK, 'start', 'bold')
        box(s, 90, y, 220, 50, q, GREEN, 12)
        box(s, 340, y, 300, 50, nrm, RED, 12)
    s.text(330, 280, 'κ(A) = 1.4 × 10⁸ at ε = 10⁻⁸; forming AᵀA squares it to 2 × 10¹⁶, past what double holds',
           12, INK, 'middle')
    s.text(330, 302, 'the diagonal 1 + ε² = 1 + 10⁻¹⁶ rounds to 1', 12, GREY, 'middle')
    s.save('sweep-ls-normal-equations.svg', OUT)


def ls_residual_error():
    """Linear Systems 2, worked example 4: a tiny residual and a 100% error."""
    A, b, xt, xg = [[1, 1], [1, Fr('1.0001')]], [2, Fr('2.0001')], [1, 1], [2, 0]
    assert [A[i][0] * xt[0] + A[i][1] * xt[1] for i in range(2)] == b
    r = [A[i][0] * xg[0] + A[i][1] * xg[1] - b[i] for i in range(2)]
    assert r == [0, Fr('-0.0001')]
    rel_r = 1e-4 / math.hypot(2, 2.0001)
    assert close(rel_r, 3.535e-5, 1e-8)
    rel_e = math.hypot(1, 1) / math.hypot(1, 1)
    assert rel_e == 1.0
    tr, det = 2.0001, 0.0001
    l1 = (tr + math.sqrt(tr * tr - 4 * det)) / 2
    l2 = (tr - math.sqrt(tr * tr - 4 * det)) / 2
    kappa = l1 / l2
    assert close(kappa, 40002, 1) and close(kappa * rel_r, 1.414, 1e-3)
    gap = lambda x: abs((2.0001 - x) / 1.0001 - (2 - x))                 # noqa: E731
    assert max(gap(x / 100) for x in range(-50, 301)) < 0.0002 + 1e-12
    s = Svg(640, 330, 'The system x₁ + x₂ = 2 and x₁ + 1.0001x₂ = 2.0001 is two lines that are almost the same '
                      'line. They cross at the true answer (1, 1). The wrong guess (2, 0) sits on the first line and '
                      'misses the second by only 0.0001, so its residual is (0, −0.0001), tiny, while its error is '
                      '100%. The condition number is about 40,000, so a small residual promises nothing')
    pl = Plot(s, 70, 260, 500, 200, (-0.5, 3), (-1, 2.5))
    pl.axes([0, 1, 2, 3], [-1, 0, 1, 2], 'x₁', 'x₂')
    pl.curve(lambda x: 2 - x, BLUE, -0.5, 3, 50, 3)
    pl.curve(lambda x: (2.0001 - x) / 1.0001, ORANGE, -0.5, 3, 50, 1.5)
    pl.dot(1, 1, GREEN, 6)
    pl.dot(2, 0, RED, 6)
    s.text(pl.X(1) + 10, pl.Y(1) - 10, 'true answer (1, 1)', 12, GREEN, 'start', 'bold')
    s.text(pl.X(2) + 10, pl.Y(0) - 26, 'guess (2, 0)', 12, RED, 'start', 'bold')
    s.text(pl.X(2) + 10, pl.Y(0) - 10, 'residual (0, −0.0001), error 100%', 12, RED, 'start', 'bold')
    s.text(pl.X(-0.4), pl.Y(-0.45), 'blue: x₁ + x₂ = 2', 12, BLUE, 'start', 'bold')
    s.text(pl.X(-0.4), pl.Y(-0.75), 'orange: x₁ + 1.0001x₂ = 2.0001', 12, ORANGE, 'start', 'bold')
    s.text(320, 24, 'Two almost-identical lines: κ ≈ 40,000', 13, INK, 'middle', 'bold')
    s.text(320, 312, 'the lines differ by at most 0.0002 here, too little to see', 12, GREY, 'middle')
    s.save('sweep-ls-residual-error.svg', OUT)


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


def eig_charpoly():
    """Eigenvalues 1, worked example 1: the characteristic polynomial of [2 1; 1 3]."""
    p = lambda t: t * t - 5 * t + 5                                     # noqa: E731
    l1, l2 = (5 + math.sqrt(5)) / 2, (5 - math.sqrt(5)) / 2
    assert close(l1, 3.618, 1e-3) and close(l2, 1.382, 1e-3)
    assert abs(p(l1)) < 1e-12 and abs(p(l2)) < 1e-12
    assert close(l1 + l2, 5, 1e-12) and close(l1 * l2, 5, 1e-12)      # trace and determinant
    assert p(0) == 5 and p(2.5) == -1.25
    s = Svg(600, 330, 'The characteristic polynomial of A = [2 1; 1 3] is p(λ) = λ² − 5λ + 5, a parabola that '
                      'crosses zero at λ = 1.382 and λ = 3.618, the two eigenvalues. It starts at p(0) = 5 and its '
                      'lowest point is p(2.5) = −1.25. The two eigenvalues add up to 5, the trace, and multiply to 5, '
                      'the determinant')
    pl = Plot(s, 70, 260, 460, 200, (0, 5), (-3, 6))
    pl.axes([0, 1, 2, 3, 4, 5], [-2, 0, 2, 4, 6], 'λ', 'p(λ)')
    s.line(pl.X(0), pl.Y(0), pl.X(5), pl.Y(0), GREY, 1)
    pl.curve(p, BLUE, 0, 5, 100, 2.5)
    for v in (l2, l1):
        pl.dot(v, 0, RED, 6)
        s.text(pl.X(v), pl.Y(0) + 22, f'λ = {v:.3f}', 12, RED, 'middle', 'bold')
    pl.dot(2.5, -1.25, GREY, 4)
    s.text(pl.X(2.5), pl.Y(-1.25) + 18, 'lowest: −1.25 at λ = 2.5', 11, GREY)
    s.text(300, 26, 'p(λ) = det(A − λI) = λ² − 5λ + 5 for A = [2 1; 1 3]', 13, INK, 'middle', 'bold')
    s.text(300, 318, 'sum 1.382 + 3.618 = 5 = trace;  product 1.382 × 3.618 = 5 = det A', 12, GREY)
    s.save('sweep-eig-charpoly.svg', OUT)


def eig_rate():
    """Eigenvalues 1, worked example 3: steps the power method needs, by ratio λ₂/λ₁."""
    l1, l2 = (5 + math.sqrt(5)) / 2, (5 - math.sqrt(5)) / 2
    steps = {}
    for r in (l2 / l1, 0.9, 0.99):
        k = math.log(1e-6) / math.log(r)
        steps[round(r, 3)] = math.ceil(k)
        assert r ** math.ceil(k) <= 1e-6 < r ** (math.ceil(k) - 1)
    assert steps == {0.382: 15, 0.9: 132, 0.99: 1375}
    assert close(math.log(1e-6), -13.816, 1e-3) and close(math.log(l2 / l1), -0.9624, 1e-4)
    s = Svg(640, 345, 'How fast the power method closes in, on a log scale. The error in the direction shrinks by '
                      'the ratio λ₂/λ₁ each step. With ratio 0.382, the matrix [2 1; 1 3], it falls below 10⁻⁶ after '
                      '15 steps. With ratio 0.9 it needs 132 steps, and with ratio 0.99 it needs 1,375 steps')
    pl = Plot(s, 80, 270, 500, 220, (0, 150), (-7, 0))
    pl.axes([0, 50, 100, 150], [], 'step k', 'error')
    yticks(pl, [-6, -4, -2, 0], ['10⁻⁶', '10⁻⁴', '10⁻²', '1'])
    s.line(pl.X(0), pl.Y(-6), pl.X(150), pl.Y(-6), GREY, 1, '4 4')
    for r, col, lab in ((l2 / l1, GREEN, 'ratio 0.382: 15 steps'), (0.9, ORANGE, 'ratio 0.9: 132 steps'),
                        (0.99, RED, 'ratio 0.99: 1,375 steps')):
        kmax = min(150, -7 / math.log10(r))
        poly(pl, [(k, k * math.log10(r)) for k in [kmax * i / 60 for i in range(61)]], col, 2.5)
        k6 = steps[round(r, 3)]
        if k6 <= 150:
            pl.dot(k6, math.log10(r ** k6), col, 5)
        s.text(600, {GREEN: 150, ORANGE: 170, RED: 190}[col], lab, 12, col, 'end', 'bold')
    s.text(320, 26, 'Error after k steps = (λ₂/λ₁)ᵏ', 13, INK, 'middle', 'bold')
    s.text(pl.X(150), pl.Y(-6) - 6, 'target 10⁻⁶', 11, GREY, 'end')
    assert close(0.99 ** 150, 0.2215, 1e-4)
    s.text(320, 330, 'ratio 0.99 has only reached 0.22 by step 150; it needs 1,375', 12, GREY)
    s.save('sweep-eig-rate.svg', OUT)


def qr_gs(A):
    """QR by Gram–Schmidt, enough for the small matrices drawn here."""
    n = len(A)
    qs, R = [], [[0.0] * n for _ in range(n)]
    for j in range(n):
        col = [A[i][j] for i in range(n)]
        v = col[:]
        for k, q in enumerate(qs):
            R[k][j] = sum(q[i] * col[i] for i in range(n))
            v = [v[i] - R[k][j] * q[i] for i in range(n)]
        R[j][j] = math.sqrt(sum(x * x for x in v))
        qs.append([x / R[j][j] for x in v])
    Q = [[qs[j][i] for j in range(n)] for i in range(n)]
    return Q, R


def qr_run(A, steps, shift):
    A, out = [r[:] for r in A], []
    n = len(A)
    for _ in range(steps):
        mu = A[n - 1][n - 1] if shift else 0.0
        Q, R = qr_gs([[A[i][j] - (mu if i == j else 0) for j in range(n)] for i in range(n)])
        A = matmul(R, Q)
        for i in range(n):
            A[i][i] += mu
        out.append([r[:] for r in A])
    return out


def eig_qr_steps():
    """Eigenvalues 1, worked example 4: QR steps on [2 1; 1 3], then shifts on a 3 × 3."""
    two = qr_run([[2.0, 1.0], [1.0, 3.0]], 6, False)
    assert all(close(two[0][i][j], [[3, 1], [1, 2]][i][j], 1e-12) for i in range(2) for j in range(2))
    diag = [round(M[0][0], 4) for M in two]
    off = [round(M[1][0], 4) for M in two]
    assert diag == [3.0, 3.5, 3.6, 3.6154, 3.6176, 3.618]                # same as the power method's quotients
    assert off == [1.0, 0.5, 0.2, 0.0769, 0.0294, 0.0112]
    B = [[2.0, 1.0, 0.0], [1.0, 3.0, 1.0], [0.0, 1.0, 4.0]]              # eigenvalues 3 − √3, 3, 3 + √3
    un = [abs(M[2][1]) for M in qr_run(B, 5, False)]
    sh = qr_run(B, 5, True)
    shv = [abs(M[2][1]) for M in sh]
    assert [f'{x:.2g}' for x in un] == ['1.3', '0.97', '0.42', '0.16', '0.066']
    assert [f'{x:.2g}' for x in shv] == ['0.75', '0.27', '0.0072', '1.2e-07', '6.3e-22']
    assert close(sh[3][2][2], 3 + math.sqrt(3), 1e-12)
    s = Svg(700, 330, 'Left: unshifted QR on A = [2 1; 1 3]. Step 1 gives [3 1; 1 2]; the top-left entry then goes '
                      '3.5, 3.6, 3.6154, 3.6176, 3.618, the same numbers as the power method, while the off-diagonal '
                      'goes 1, 0.5, 0.2, 0.077, 0.029, 0.011, shrinking by about 0.38 a step. Right: the bottom '
                      'off-diagonal of the 3 × 3 matrix [2 1 0; 1 3 1; 0 1 4] on a log scale. Without a shift it '
                      'reaches 0.066 after 5 steps; with the shift σ = bottom-right entry it goes 0.75, 0.27, 0.0072, '
                      '1.2 × 10⁻⁷, 6.3 × 10⁻²², each roughly the cube of the one before')
    pl = Plot(s, 60, 260, 260, 190, (0, 6), (0, 4))
    pl.axes([0, 2, 4, 6], [0, 1, 2, 3, 4], 'QR step', '')
    poly(pl, [(0, 2)] + [(k + 1, M[0][0]) for k, M in enumerate(two)], BLUE, 2.5)
    poly(pl, [(0, 3)] + [(k + 1, M[1][1]) for k, M in enumerate(two)], GREEN, 2.5)
    poly(pl, [(0, 1)] + [(k + 1, abs(M[1][0])) for k, M in enumerate(two)], RED, 2.5)
    s.line(pl.X(0), pl.Y(3.618), pl.X(6), pl.Y(3.618), GREY, 1, '4 4')
    s.line(pl.X(0), pl.Y(1.382), pl.X(6), pl.Y(1.382), GREY, 1, '4 4')
    s.text(pl.X(6), pl.Y(3.618) - 8, 'top-left → 3.618', 11, BLUE, 'end', 'bold')
    s.text(pl.X(6), pl.Y(1.382) - 8, 'bottom-right → 1.382', 11, GREEN, 'end', 'bold')
    s.text(pl.X(2.2), pl.Y(0.5) - 6, 'off-diagonal → 0', 11, RED, 'start', 'bold')
    s.text(190, 50, '2 × 2, no shift', 13, INK, 'middle', 'bold')
    q = Plot(s, 420, 260, 240, 190, (0, 5), (-22, 0))
    q.axes([0, 1, 2, 3, 4, 5], [], 'QR step', '')
    yticks(q, [-20, -15, -10, -5, 0], ['10⁻²⁰', '10⁻¹⁵', '10⁻¹⁰', '10⁻⁵', '1'])
    poly(q, [(0, 0)] + [(k + 1, math.log10(v)) for k, v in enumerate(un)], ORANGE, 2.5)
    poly(q, [(0, 0)] + [(k + 1, math.log10(v)) for k, v in enumerate(shv)], PURPLE, 2.5)
    for k, v in enumerate(shv):
        q.dot(k + 1, math.log10(v), PURPLE, 4)
    s.text(q.X(5), q.Y(-1.3) + 16, 'no shift: 0.066', 11, ORANGE, 'end', 'bold')
    s.text(q.X(4.2), q.Y(-21), 'shifted: 6.3 × 10⁻²²', 11, PURPLE, 'end', 'bold')
    s.text(540, 50, '3 × 3, bottom off-diagonal', 13, INK, 'middle', 'bold')
    s.text(350, 312, 'the shift σ is the bottom-right entry, taken fresh each step', 12, GREY)
    s.save('sweep-eig-qr-steps.svg', OUT)


def eig_inverse_shift():
    """Eigenvalues 2, worked example 1: inverse iteration with shift σ = 1 on [2 1; 1 3]."""
    l1, l2 = (5 + math.sqrt(5)) / 2, (5 - math.sqrt(5)) / 2
    sigma = 1.0
    m1, m2 = 1 / (l1 - sigma), 1 / (l2 - sigma)
    assert close(m2, 2.618, 1e-3) and close(m1, 0.382, 1e-3) and close(m1 / m2, 0.146, 1e-3)
    w = [2.0, -1.0]                                                     # solves [1 1; 1 2] w = (1, 0)
    assert [1 * w[0] + 1 * w[1], 1 * w[0] + 2 * w[1]] == [1.0, 0.0]
    Aw = [2 * w[0] + 1 * w[1], 1 * w[0] + 3 * w[1]]
    rq = (w[0] * Aw[0] + w[1] * Aw[1]) / (w[0] ** 2 + w[1] ** 2)
    assert Aw == [3.0, -1.0] and rq == 1.4 and close(rq - l2, 0.018, 1e-3)
    w2 = [5.0, -3.0]                                                    # solves [1 1; 1 2] w = (2, -1)
    assert [w2[0] + w2[1], w2[0] + 2 * w2[1]] == w
    Aw2 = [2 * w2[0] + w2[1], w2[0] + 3 * w2[1]]
    assert Aw2 == [7.0, -4.0] and close((w2[0] * Aw2[0] + w2[1] * Aw2[1]) / 34, 47 / 34, 1e-15)
    assert close(47 / 34, 1.3824, 1e-4) and close(l2, 1.3820, 1e-4)
    assert close((l2 / l1), 0.382, 1e-3)
    s = Svg(640, 300, 'Inverse iteration with shift σ = 1 on A = [2 1; 1 3]. A has eigenvalues 1.382 and 3.618. '
                      'The matrix (A − σI)⁻¹ has eigenvalues 1/(λ − σ): 1/0.382 = 2.618 and 1/2.618 = 0.382. The '
                      'eigenvalue nearest the shift becomes the biggest, so the power method on (A − σI)⁻¹ finds '
                      '1.382, and the ratio that sets the speed drops from 0.382 to 0.146')
    s.text(320, 26, 'Shift σ = 1, then invert: the nearest eigenvalue becomes the biggest', 13, INK, 'middle', 'bold')
    rows = [(90, 'eigenvalues of A', [(l2, '1.382', GREEN), (l1, '3.618', BLUE)], True),
            (210, 'eigenvalues of (A − I)⁻¹ = 1/(λ − 1)', [(m1, '0.382', BLUE), (m2, '2.618', GREEN)], False)]
    X = lambda v: 60 + v / 4 * 520                                        # noqa: E731
    for y, ttl, pts, mark in rows:
        s.text(60, y - 22, ttl, 13, INK, 'start', 'bold')
        s.line(X(0), y, X(4), y, INK, 1.5)
        for v in range(5):
            s.line(X(v), y, X(v), y + 5)
            s.text(X(v), y + 20, str(v), 11, GREY)
        for v, lab, col in pts:
            s.circle(X(v), y, 6, col)
            s.text(X(v), y - 10, lab, 12, col, 'middle', 'bold')
        if mark:
            s.line(X(sigma), y - 14, X(sigma), y + 8, RED, 2)
            s.text(X(sigma), y + 36, 'shift σ = 1', 11, RED, 'middle', 'bold')
    s.text(320, 260, 'green: the eigenvalue nearest σ, now the dominant one', 12, GREEN)
    s.text(320, 282, 'speed ratio 1.382/3.618 = 0.382 becomes 0.382/2.618 = 0.146', 12, GREY)
    s.save('sweep-eig-inverse-shift.svg', OUT)


def eig_rank_one():
    """Eigenvalues 2, worked example 4: the best rank-1 copy of [3 0; 4 5]."""
    A = [[3.0, 0.0], [4.0, 5.0]]
    s1, s2 = math.sqrt(45), math.sqrt(5)
    v1 = [1 / math.sqrt(2)] * 2
    u1 = [(A[0][0] * v1[0] + A[0][1] * v1[1]) / s1, (A[1][0] * v1[0] + A[1][1] * v1[1]) / s1]
    assert close(u1[0], 1 / math.sqrt(10), 1e-12) and close(u1[1], 3 / math.sqrt(10), 1e-12)
    A1 = [[s1 * u1[i] * v1[j] for j in range(2)] for i in range(2)]
    assert all(close(A1[i][j], [[1.5, 1.5], [4.5, 4.5]][i][j], 1e-12) for i in range(2) for j in range(2))
    E = [[A[i][j] - A1[i][j] for j in range(2)] for i in range(2)]
    EtE = matmul([list(r) for r in zip(*E)], E)
    nE = math.sqrt((EtE[0][0] + EtE[1][1] + math.sqrt((EtE[0][0] - EtE[1][1]) ** 2 + 4 * EtE[0][1] ** 2)) / 2)
    assert close(nE, s2, 1e-12) and close(s2, 2.236, 1e-3)
    fro = lambda M: math.sqrt(sum(x * x for r in M for x in r))           # noqa: E731
    assert close(fro(A), 7.071, 1e-3) and close(fro(E), math.sqrt(5), 1e-12)
    s = Svg(660, 260, 'The best rank-1 copy of A = [3 0; 4 5]. Keeping only the biggest singular value, σ₁u₁v₁ᵀ = '
                      '√45 × (1, 3)/√10 × (1, 1)/√2 = [1.5 1.5; 4.5 4.5]. What is left over, A − A₁ = [1.5 −1.5; '
                      '−0.5 0.5], has size 2.236, exactly the dropped singular value σ₂ = √5. No other rank-1 '
                      'matrix comes closer')
    fmt = lambda v: f'{v:g}'                                              # noqa: E731
    cell = 52
    for x, M, ttl, col in ((40, A, 'A', BLUE), (250, A1, 'A₁ = σ₁u₁v₁ᵀ', GREEN), (460, E, 'A − A₁', RED)):
        s.text(x + cell, 62, ttl, 13, col, 'middle', 'bold')
        grid(s, x, 80, [[round(v, 6) for v in r] for r in M], cell, col, fmt)
    s.text(200, 135, '≈', 22, INK)
    s.text(410, 135, '+', 22, INK)
    s.text(146, 210, 'σ₁ = 6.71, σ₂ = 2.24', 12, GREY)
    s.text(356, 210, 'rank 1: both rows ∝ (1, 1)', 12, GREEN)
    s.text(566, 210, 'size ‖A − A₁‖ = 2.236 = σ₂', 12, RED, 'middle', 'bold')
    s.text(330, 30, 'Keep σ₁, drop σ₂: the error is exactly σ₂', 14, INK, 'middle', 'bold')
    s.save('sweep-eig-rank-one.svg', OUT)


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



# ---------------- 10 Numerical integration ----------------

def riemann_general():
    f = lambda x: 0.5 * x * x + 1                            # noqa: E731
    a, b, n = 0.0, 3.0, 6
    dx = (b - a) / n
    xs = [a + i * dx for i in range(1, n + 1)]
    total = sum(f(x) * dx for x in xs)
    exact = 0.5 * b ** 3 / 3 + b
    assert dx == 0.5 and xs == [0.5, 1.0, 1.5, 2.0, 2.5, 3.0]
    assert close(total, 8.6875, 1e-12) and close(exact, 7.5, 1e-12)
    more = {m: sum(f(a + i * (b - a) / m) * (b - a) / m for i in range(1, m + 1)) for m in (6, 60, 600)}
    assert close(more[60], 7.6131, 1e-4) and close(more[600], 7.5113, 1e-4)
    s = Svg(660, 320, 'The general discrete form on f(x) = 0.5x² + 1 from 0 to 3, with n = 6. Δx = (3 − 0)/6 = 0.5 and '
                      'the sample points are xᵢ = 0 + 0.5i: 0.5, 1, 1.5, 2, 2.5, 3. Each strip has height f(xᵢ) and '
                      'width Δx; the six areas add to 8.6875, against the true 7.5. With 60 strips the sum is 7.6131, '
                      'with 600 it is 7.5113: closing in on 7.5 as n grows')
    pl = Plot(s, 60, 270, 360, 220, (0, 3.3), (0, 6))
    pl.axes([0, 1, 2, 3], [0, 2, 4, 6])
    for x in xs:
        s.rect(pl.X(x - dx), pl.Y(f(x)), pl.X(x) - pl.X(x - dx), pl.Y(0) - pl.Y(f(x)), BLUE, stroke=BLUE, opacity=0.18)
        pl.dot(x, f(x), RED, 4)
    pl.curve(f, INK, 0, 3.2)
    for i, x in enumerate(xs):
        s.text(pl.X(x), pl.Y(0) + 32, f'x{"₁₂₃₄₅₆"[i]}', 11, RED, 'middle', 'bold')
    y = pl.Y(0) - 8
    s.line(pl.X(1.0), y, pl.X(1.5), y, ORANGE, 2)
    s.text(pl.X(1.25), y - 6, 'Δx', 12, ORANGE, 'middle', 'bold')
    s.text(240, 30, 'height f(xᵢ) × width Δx, added up', 13, INK, 'middle', 'bold')
    s.text(460, 90, 'Δx = (3 − 0)/6 = 0.5', 13, ORANGE, 'start', 'bold')
    s.text(460, 115, 'xᵢ = 0 + 0.5i', 13, RED, 'start', 'bold')
    s.text(460, 160, 'sum of the strips', 13, INK, 'start', 'bold')
    for i, (m, v) in enumerate(more.items()):
        s.text(470, 186 + i * 22, f'n = {m}:  {v:.4f}', 12, BLUE, 'start')
    s.text(460, 262, 'true area 7.5', 13, GREEN, 'start', 'bold')
    s.save('sweep-riemann-general.svg', OUT)


def riemann_three_rules():
    f = lambda x: x                                          # noqa: E731
    left = sum(f(x) for x in range(1, 10))
    right = sum(f(x) for x in range(2, 11))
    trap = sum((f(x) + f(x + 1)) / 2 for x in range(1, 10))
    assert (left, right, trap) == (45, 54, 49.5)
    s = Svg(680, 290, 'Three rules on f(x) = x from 1 to 10 with nine strips of width 1. Left: each strip takes the '
                      'height at its start, every strip sits under the line, total 45. Right: the height at its end, '
                      'every strip pokes above, total 54. Trapezoid: the slanted top joins both ends and matches the '
                      'line exactly, total 49.5, the true area')
    rules = [('left: 45 (under)', BLUE, lambda x: [(x, f(x)), (x + 1, f(x))]),
             ('right: 54 (over)', ORANGE, lambda x: [(x, f(x + 1)), (x + 1, f(x + 1))]),
             ('trapezoid: 49.5 (exact)', GREEN, lambda x: [(x, f(x)), (x + 1, f(x + 1))])]
    for k, (ttl, col, top) in enumerate(rules):
        pl = Plot(s, 30 + k * 220, 240, 190, 180, (0.5, 10.5), (0, 11))
        pl.axes([1, 10], [0, 10])
        for x in range(1, 10):
            (x0, y0), (x1, y1) = top(x)
            d = (f'M {pl.X(x0):.1f} {pl.Y(0):.1f} L {pl.X(x0):.1f} {pl.Y(y0):.1f} '
                 f'L {pl.X(x1):.1f} {pl.Y(y1):.1f} L {pl.X(x1):.1f} {pl.Y(0):.1f} Z')
            s.add(f'<path d="{d}" fill="{col}" fill-opacity="0.22" stroke="{col}" stroke-width="1"/>')
        pl.curve(f, INK, 1, 10, 2, 2)
        s.text(125 + k * 220, 40, ttl, 13, col, 'middle', 'bold')
    s.text(340, 280, 'true area 49.5: f(x) = x is increasing, so left is under and right is over', 12, GREY)
    s.save('sweep-riemann-three-rules.svg', OUT)


def quad_gauss():
    f = lambda x: x ** 3 + x * x + 1                         # noqa: E731
    exact = Fr(8, 3)                                         # 0 + 2/3 + 2
    g = 1 / math.sqrt(3)
    gauss = f(-g) + f(g)
    trap = (f(-1) + f(1)) * 2 / 2
    assert close(gauss, float(exact), 1e-12) and trap == 4
    # 2 points are exact up to degree 3, not degree 4
    assert close(2 * (1 / 9), 2 / 9, 1e-15) and abs(2 * g ** 4 - 2 / 5) > 0.1
    s = Svg(640, 300, 'Two-point Gaussian quadrature on f(x) = x³ + x² + 1 from −1 to 1, true area 8/3 = 2.667. '
                      'Gauss samples at x = ±1/√3 = ±0.577 with weights 1 and 1, giving f(−0.577) + f(0.577) = 2.667, '
                      'exact. The trapezoid rule with the same two evaluations, at the ends −1 and 1, gives 4')
    pl = Plot(s, 60, 250, 300, 200, (-1.2, 1.2), (0, 3.4))
    pl.axes([-1, -0.577, 0, 0.577, 1], [0, 1, 2, 3], 'x')
    for xi in (-g, g):
        x0 = -1 if xi < 0 else 0
        s.rect(pl.X(x0), pl.Y(f(xi)), pl.X(x0 + 1) - pl.X(x0), pl.Y(0) - pl.Y(f(xi)), GREEN, stroke=GREEN, opacity=0.2)
        pl.dot(xi, f(xi), GREEN, 6)
    poly(pl, [(-1, f(-1)), (1, f(1))], ORANGE, 2, '6 4')
    pl.dot(-1, f(-1), ORANGE, 5)
    pl.dot(1, f(1), ORANGE, 5)
    pl.curve(f, INK, -1.1, 1.1)
    s.text(210, 34, 'two evaluations each', 13, INK, 'middle', 'bold')
    s.text(400, 90, 'true area: 8/3 = 2.667', 13, INK, 'start', 'bold')
    s.text(400, 130, 'Gauss, x = ±1/√3, weights 1:', 12, GREEN, 'start', 'bold')
    s.text(400, 150, f'{f(-g):.3f} + {f(g):.3f} = {gauss:.3f}  exact', 12, GREEN, 'start')
    s.text(400, 190, 'Trapezoid, x = ±1:', 12, ORANGE, 'start', 'bold')
    s.text(400, 210, f'(2/2)·({f(-1):g} + {f(1):g}) = {trap:g}', 12, ORANGE, 'start')
    s.text(400, 250, 'n = 2 points: exact to degree 3', 12, GREY, 'start')
    s.save('sweep-quad-gauss.svg', OUT)


def quad_monte_carlo():
    rng = random.Random(7)
    pts = [(rng.random(), rng.random()) for _ in range(400)]
    inside = sum(1 for x, y in pts if x * x + y * y < 1)
    est = 4 * inside / len(pts)
    rng = random.Random(7)
    rms = {}
    for N in (10, 100, 1000, 10000, 100000):
        errs = []
        for _ in range(20):
            hit = sum(1 for _ in range(N) if rng.random() ** 2 + rng.random() ** 2 < 1)
            errs.append((4 * hit / N - math.pi) ** 2)
        rms[N] = math.sqrt(sum(errs) / 20)
    slope = (math.log10(rms[100000]) - math.log10(rms[10])) / 4
    assert close(slope, -0.5, 0.06) and close(rms[100000], 0.0032, 0.0002)
    assert close(est, 3.14, 0.12)
    s = Svg(660, 310, f'Monte Carlo estimate of π: drop random points in the unit square and count the share inside the '
                      f'quarter circle; 4 × that share estimates π. With these 400 points it gives {est:.2f}. Right: the '
                      f'typical error, measured over 20 runs, against the number of points on log scales: 0.55 at 10 '
                      f'points, 0.0032 at 100,000. The line falls by 10× for every 100× more points, a slope of −1/2')
    pl = Plot(s, 40, 270, 220, 220, (0, 1), (0, 1))
    s.rect(pl.X(0), pl.Y(1), 220, 220, 'none', stroke=INK, width=1.5)
    s.path(f'M {pl.X(0)} {pl.Y(1)} A 220 220 0 0 1 {pl.X(1)} {pl.Y(0)}', PURPLE, 2)
    for x, y in pts:
        s.circle(pl.X(x), pl.Y(y), 2.2, GREEN if x * x + y * y < 1 else ORANGE)
    s.text(150, 36, f'{inside} of 400 inside: π ≈ 4 × {inside}/400 = {est:.2f}', 12, INK, 'middle', 'bold')
    pr = Plot(s, 380, 260, 250, 200, (0.7, 5.3), (-3, 0))
    pr.axes()
    s.text(pr.x0 - 10, pr.y0 - pr.h - 14, 'typical error', 12, INK, 'start')
    xticks(pr, [1, 2, 3, 4, 5], ['10', '10²', '10³', '10⁴', '10⁵'])
    yticks(pr, [0, -1, -2, -3], ['1', '0.1', '0.01', '0.001'])
    pts2 = [(math.log10(N), math.log10(e)) for N, e in rms.items()]
    poly(pr, pts2, BLUE, 2.5)
    for px, py in pts2:
        pr.dot(px, py, BLUE, 5)
    s.text(505, 300, 'points N', 12, INK)
    s.text(505, 30, 'error ∝ N^(−1/2): 100× points, 10× better', 12, BLUE, 'middle', 'bold')
    s.save('sweep-quad-monte-carlo.svg', OUT)


def quad_central_diff():
    x = 1.0
    fe, ce = {}, {}
    for k in range(1, 17):
        h = 10.0 ** -k
        fe[k] = abs((math.sin(x + h) - math.sin(x)) / h - math.cos(x))
        ce[k] = abs((math.sin(x + h) - math.sin(x - h)) / (2 * h) - math.cos(x))
    bf, bc = min(fe, key=fe.get), min(ce, key=ce.get)
    assert bf == 8 and bc == 5 and close(ce[5], 1.1e-11, 0.1e-11)
    assert close(EPS ** (1 / 3), 6.1e-6, 0.1e-6)
    s = Svg(620, 330, 'Central against forward difference for the slope of sin x at x = 1, measured for h = 10⁻¹ to '
                      '10⁻¹⁶. The central difference (f(x + h) − f(x − h))/2h falls twice as steeply, as O(h²), and '
                      'is best at h = 10⁻⁵ with error 1.1 × 10⁻¹¹, near the cube root of ε. The forward difference is '
                      'best at h = 10⁻⁸ with error 3 × 10⁻⁹. Below their best, rounding takes over for both')
    pl = Plot(s, 80, 275, 500, 225, (0.5, 16.5), (-12, 0.5))
    pl.axes(xl='h  (smaller to the right)', yl='error in the slope')
    xticks(pl, [1, 4, 8, 12, 16], ['10⁻¹', '10⁻⁴', '10⁻⁸', '10⁻¹²', '10⁻¹⁶'])
    yticks(pl, [0, -3, -6, -9, -12], ['1', '10⁻³', '10⁻⁶', '10⁻⁹', '10⁻¹²'])
    for d, col, best, name in [(fe, GREY, bf, 'forward, O(h)'), (ce, GREEN, bc, 'central, O(h²)')]:
        poly(pl, [(k, math.log10(d[k])) for k in range(1, 17)], col, 2)
        for k in range(1, 17):
            pl.dot(k, math.log10(d[k]), col, 6 if k == best else 3.5)
    s.text(pl.X(5) + 12, pl.Y(math.log10(ce[5])) + 4, 'central best: h = 10⁻⁵, error 1.1 × 10⁻¹¹', 12, GREEN, 'start', 'bold')
    s.text(pl.X(8) - 4, pl.Y(math.log10(fe[8])) - 16, 'forward best: h = 10⁻⁸', 12, GREY, 'end', 'bold')
    s.text(310, 22, 'Measured: slope of sin x at x = 1', 13, INK, 'middle', 'bold')
    s.save('sweep-quad-central-diff.svg', OUT)


# ---------------- 11 Ordinary differential equations ----------------

def rk4_step(f, t, y, h):
    k1 = f(t, y)
    k2 = f(t + h / 2, [a + h * b / 2 for a, b in zip(y, k1)])
    k3 = f(t + h / 2, [a + h * b / 2 for a, b in zip(y, k2)])
    k4 = f(t + h, [a + h * b for a, b in zip(y, k3)])
    return [a + h / 6 * (p + 2 * q + 2 * r + w) for a, p, q, r, w in zip(y, k1, k2, k3, k4)]


def ode_system():
    c, k = 0.5, 4.0
    f = lambda t, y: [y[1], -c * y[1] - k * y[0]]            # noqa: E731
    h, y, traj = 0.01, [1.0, 0.0], [(0.0, 1.0, 0.0)]
    for i in range(1000):
        y = rk4_step(f, i * h, y, h)
        traj.append(((i + 1) * h, y[0], y[1]))
    wd = math.sqrt(k - c * c / 4)
    exact = lambda t: math.exp(-c * t / 2) * (math.cos(wd * t) + c / 2 / wd * math.sin(wd * t))  # noqa: E731
    assert close(wd, 1.9843, 1e-4) and close(traj[500][1], exact(5), 1e-8)
    s = Svg(660, 300, 'The spring-damper x″ + 0.5x′ + 4x = 0 from x = 1 at rest, rewritten as two first-order '
                      'equations: y₁ = x (position) and y₂ = x′ (velocity), with y₁′ = y₂ and y₂′ = −0.5y₂ − 4y₁. Left: '
                      'both against time, a decaying wobble. Right: the same solution as one point (y₁, y₂) moving in '
                      'the plane, spiralling in to rest at (0, 0). Every ODE solver steps a state like this')
    pl = Plot(s, 50, 240, 300, 180, (0, 10), (-2.2, 1.2))
    pl.axes([0, 5, 10], [-2, -1, 0, 1])
    s.line(pl.X(0), pl.Y(0), pl.X(10), pl.Y(0), LIGHT, 1)
    poly(pl, [(t, x) for t, x, _ in traj], BLUE, 2.2)
    poly(pl, [(t, v) for t, _, v in traj], ORANGE, 2.2)
    s.text(200, 36, 'y₁ = x (blue), y₂ = x′ (orange)', 13, INK, 'middle', 'bold')
    pr = Plot(s, 420, 250, 200, 200, (-1.2, 1.2), (-2.2, 1.6))
    s.line(pr.X(-1.2), pr.Y(0), pr.X(1.2), pr.Y(0), LIGHT, 1)
    s.line(pr.X(0), pr.Y(-2.2), pr.X(0), pr.Y(1.6), LIGHT, 1)
    poly(pr, [(x, v) for _, x, v in traj], PURPLE, 2)
    pr.dot(1, 0, RED, 5)
    s.text(pr.X(1) - 4, pr.Y(0) - 10, 'start (1, 0)', 11, RED, 'end', 'bold')
    s.text(520, 36, 'the state (y₁, y₂) spirals in', 13, INK, 'middle', 'bold')
    s.text(520, 280, 'y₁ across, y₂ up', 12, GREY)
    s.text(200, 284, 'time t →     y₁′ = y₂,  y₂′ = −0.5y₂ − 4y₁', 12, GREY)
    s.save('sweep-ode-system.svg', OUT)


def ode_euler():
    h, n = 0.25, 4
    fwd = [(1 + h) ** i for i in range(n + 1)]
    back = [(1 / (1 - h)) ** i for i in range(n + 1)]
    assert fwd[1] == 1.25 and close(fwd[4], 2.4414, 1e-4) and close(back[4], 3.1605, 1e-4)
    e1 = math.e - fwd[4]
    e2 = math.e - (1 + 0.125) ** 8
    assert close(e1, 0.2769, 1e-4) and close(e2, 0.1525, 1e-4) and close(e1 / e2, 1.82, 0.01)
    s = Svg(640, 310, 'Euler\'s method on y′ = y, y(0) = 1, with step h = 0.25, against the true curve eᵗ. Forward Euler '
                      'follows the slope at the start of each step: 1, 1.25, 1.5625, 1.953, 2.441, under the true '
                      'e = 2.718 at t = 1. Backward Euler uses the slope at the end, y(n+1) = y(n)/(1 − h): 1.333, '
                      '1.778, 2.370, 3.160, over it. Halving h cuts forward Euler\'s error from 0.277 to 0.152: first order')
    pl = Plot(s, 60, 260, 330, 220, (0, 1.05), (0.8, 3.3))
    pl.axes([0, 0.25, 0.5, 0.75, 1], [1, 2, 3], 't')
    pl.curve(math.exp, INK, 0, 1.03)
    ts = [i * h for i in range(n + 1)]
    poly(pl, list(zip(ts, fwd)), BLUE, 2.2)
    poly(pl, list(zip(ts, back)), ORANGE, 2.2)
    for tt, a, b in zip(ts, fwd, back):
        pl.dot(tt, a, BLUE, 4)
        pl.dot(tt, b, ORANGE, 4)
    s.text(pl.X(1) + 6, pl.Y(math.e) + 4, 'e = 2.718', 11, INK, 'start', 'bold')
    s.text(pl.X(1) + 6, pl.Y(fwd[4]) + 8, '2.441', 11, BLUE, 'start', 'bold')
    s.text(pl.X(1) + 6, pl.Y(back[4]) + 4, '3.160', 11, ORANGE, 'start', 'bold')
    s.text(225, 30, 'y′ = y, h = 0.25', 13, INK, 'middle', 'bold')
    s.text(440, 80, 'forward: slope at the start', 12, BLUE, 'start', 'bold')
    s.text(440, 100, 'yₙ₊₁ = yₙ + h·yₙ  (under)', 12, BLUE, 'start')
    s.text(440, 140, 'backward: slope at the end', 12, ORANGE, 'start', 'bold')
    s.text(440, 160, 'yₙ₊₁ = yₙ/(1 − h)  (over)', 12, ORANGE, 'start')
    s.text(440, 210, 'forward error at t = 1:', 12, INK, 'start', 'bold')
    s.text(440, 230, f'h = 0.25: {e1:.3f}', 12, INK, 'start')
    s.text(440, 250, f'h = 0.125: {e2:.3f}  (÷{e1 / e2:.1f})', 12, INK, 'start')
    s.save('sweep-ode-euler.svg', OUT)


def ode_rk4():
    f = lambda t, y: [y[0]]                                  # noqa: E731
    h = 0.5
    k1, k2, k3, k4 = 1.0, 1 + h * 1.0 / 2, 1 + h * 1.25 / 2, 1 + h * 1.3125
    assert (k1, k2, k3, k4) == (1.0, 1.25, 1.3125, 1.65625)
    y1 = 1 + h / 6 * (k1 + 2 * k2 + 2 * k3 + k4)
    assert close(y1, 1.6484375, 1e-12) and rk4_step(f, 0, [1.0], h)[0] == y1
    assert close(math.exp(0.5) - y1, 0.00028, 0.00001)
    errs = {}
    for hh in (0.1, 0.05):
        y = [1.0]
        for i in range(round(1 / hh)):
            y = rk4_step(f, i * hh, y, hh)
        errs[hh] = math.e - y[0]
    assert close(errs[0.1], 2.08e-6, 0.01e-6) and close(errs[0.1] / errs[0.05], 15.3, 0.1)
    s = Svg(660, 320, 'One RK4 step on y′ = y from y = 1 with h = 0.5. It samples four slopes: k₁ = 1 at the start, '
                      'k₂ = 1.25 and k₃ = 1.3125 at the middle, k₄ = 1.65625 at the end, and averages them with '
                      'weights 1, 2, 2, 1. The step lands at 1.6484, against the true e^0.5 = 1.6487. Over t = 0 to 1 '
                      'with h = 0.1, RK4\'s error is 2.1 × 10⁻⁶ where Euler\'s is 0.12; halving h divides it by about 16')
    pl = Plot(s, 60, 270, 330, 220, (-0.05, 0.6), (0.9, 1.75))
    pl.axes([0, 0.25, 0.5], [1, 1.25, 1.5], 't')
    pl.curve(math.exp, INK, 0, 0.58)
    probes = [(0, 1.0, k1, 'k₁ = 1'), (0.25, 1 + 0.25 * k1, k2, 'k₂ = 1.25'), (0.25, 1 + 0.25 * k2, k3, 'k₃ = 1.3125'),
              (0.5, 1 + 0.5 * k3, k4, 'k₄ = 1.65625')]
    cols = [BLUE, ORANGE, ORANGE, PURPLE]
    for (tt, yy, kk, lab), col in zip(probes, cols):
        poly(pl, [(tt - 0.06, yy - 0.06 * kk), (tt + 0.06, yy + 0.06 * kk)], col, 3)
        pl.dot(tt, yy, col, 4)
    s.text(pl.X(0) + 8, pl.Y(1.0) + 18, 'k₁ = 1', 11, BLUE, 'start', 'bold')
    s.text(pl.X(0.25) + 10, pl.Y(1.125) + 16, 'k₂ = 1.25', 11, ORANGE, 'start', 'bold')
    s.text(pl.X(0.25) - 10, pl.Y(1.3125) - 12, 'k₃ = 1.3125', 11, ORANGE, 'end', 'bold')
    s.text(pl.X(0.5) - 10, pl.Y(1.65625) - 4, 'k₄ = 1.656', 11, PURPLE, 'end', 'bold')
    pl.dot(0.5, y1, GREEN, 6)
    s.text(pl.X(0.5) + 10, pl.Y(y1) + 18, 'lands at 1.6484', 11, GREEN, 'start', 'bold')
    s.text(225, 30, 'four slopes, weights 1, 2, 2, 1', 13, INK, 'middle', 'bold')
    s.text(440, 80, 'yₙ₊₁ = 1 + 0.5/6 × (1 + 2·1.25', 12, INK, 'start')
    s.text(440, 100, '          + 2·1.3125 + 1.65625)', 12, INK, 'start')
    s.text(440, 120, '     = 1.6484   (true 1.6487)', 12, GREEN, 'start', 'bold')
    s.text(440, 170, 'error at t = 1, h = 0.1:', 12, INK, 'start', 'bold')
    s.text(440, 192, 'Euler  0.12', 12, BLUE, 'start')
    s.text(440, 212, f'RK4    {errs[0.1]:.1e}'.replace('e-06', ' × 10⁻⁶'), 12, GREEN, 'start')
    s.text(440, 252, f'h = 0.05: RK4 error ÷ {errs[0.1] / errs[0.05]:.0f}', 12, GREY, 'start')
    s.save('sweep-ode-rk4.svg', OUT)


def ode_adaptive():
    g = lambda t: 50 * math.exp(-200 * (t - 1) ** 2)         # noqa: E731
    exact = lambda t: 25 * math.sqrt(math.pi / 200) * (math.erf(math.sqrt(200) * (t - 1)) + math.erf(math.sqrt(200)))  # noqa: E731,E501
    t, y, h, tol = 0.0, 0.0, 0.1, 1e-4
    st = [(0.0, 0.0, None)]
    while t < 2 - 1e-12:
        h = min(h, 2 - t)
        k1, k2 = g(t), g(t + h)
        err = abs(h / 2 * (k2 - k1))
        if err <= tol:
            t += h
            y += h / 2 * (k1 + k2)
            st.append((t, y, h))
        h = min(0.5, h * min(4, max(0.2, 0.9 * (tol / max(err, 1e-16)) ** 0.5)))
    steps = st[1:]
    hmin, hmax = min(x[2] for x in steps), max(x[2] for x in steps)
    near = sum(1 for x in steps if 0.8 < x[0] < 1.2)
    assert len(steps) == 444 and near == 429
    assert close(hmin, 0.00052, 0.00001) and close(hmax, 0.4, 1e-9)
    assert math.ceil(2 / hmin) == 3870 and abs(y - exact(2)) < 2e-4
    s = Svg(660, 330, 'Adaptive step size on y′ = 50e^(−200(t − 1)²), which is flat except for a sharp pulse at t = 1. '
                      'The solver compares a first- and second-order step and resizes h to keep the difference under '
                      '10⁻⁴. Of its 444 steps, 429 fall between t = 0.8 and 1.2; steps there are as small as 0.0005, '
                      'and out on the flat parts they grow to 0.4. A fixed step of 0.0005 would need 3,870 steps')
    pl = Plot(s, 70, 160, 540, 110, (0, 2), (0, 6.6))
    pl.axes([0, 0.5, 1, 1.5, 2], [0, 3, 6], yl='y')
    pl.curve(exact, INK, 0, 2, 400, 2)
    for tt, yy, _ in st:
        pl.dot(tt, yy, BLUE, 2.2)
    s.text(340, 30, 'Steps bunch up where the solution changes fast', 13, INK, 'middle', 'bold')
    pb = Plot(s, 70, 300, 540, 90, (0, 2), (-3.5, 0))
    pb.axes(yl='step size h')
    xticks(pb, [0, 0.5, 1, 1.5, 2], ['0', '0.5', '1', '1.5', 't = 2'])
    yticks(pb, [0, -1, -2, -3], ['1', '0.1', '0.01', '0.001'])
    poly(pb, [(tt, math.log10(hh)) for tt, _, hh in steps], ORANGE, 1.8)
    s.text(pb.X(0.25), pb.Y(math.log10(0.4)) + 22, 'h = 0.4', 11, ORANGE, 'middle', 'bold')
    s.text(pb.X(1.12), pb.Y(-2.9), 'h ≈ 0.0005', 11, ORANGE, 'start', 'bold')
    s.save('sweep-ode-adaptive.svg', OUT)


def ode_shooting():
    f = lambda x, y: [y[1], 6 * x]                           # noqa: E731

    def shoot(slope):
        y, h, pts = [0.0, slope], 0.01, [(0.0, 0.0)]
        for i in range(100):
            y = rk4_step(f, i * h, y, h)
            pts.append(((i + 1) * h, y[0]))
        return pts
    ends = {s_: shoot(s_)[-1][1] for s_ in (0.0, 2.0)}
    assert close(ends[0.0], 1, 1e-12) and close(ends[2.0], 3, 1e-12)
    s_new = 2.0 - (ends[2.0] - 2) * (2.0 - 0.0) / (ends[2.0] - ends[0.0])
    assert close(s_new, 1.0, 1e-12)
    hit = shoot(s_new)
    assert close(hit[-1][1], 2, 1e-12) and all(close(yy, xx ** 3 + xx, 1e-12) for xx, yy in hit)
    s = Svg(640, 310, 'The shooting method on y″ = 6x with y(0) = 0 and y(1) = 2. Guess the starting slope and '
                      'integrate: slope 0 ends at y(1) = 1, too low; slope 2 ends at 3, too high. A secant step on the '
                      'miss gives slope 2 − (3 − 2) × 2/(3 − 1) = 1, which ends exactly at 2. That path is y = x³ + x')
    pl = Plot(s, 60, 260, 340, 220, (0, 1.1), (0, 3.3))
    pl.axes([0, 0.5, 1], [0, 1, 2, 3], 'x', 'y')
    for sl, col in [(0.0, ORANGE), (2.0, PURPLE), (1.0, GREEN)]:
        pts = shoot(sl)
        poly(pl, pts, col, 2.5 if sl == 1.0 else 2, None if sl == 1.0 else '6 4')
        s.text(pl.X(1) + 8, pl.Y(pts[-1][1]) + 4, f'slope {sl:g} → {pts[-1][1]:g}', 12, col, 'start', 'bold')
    pl.dot(1, 2, RED, 7)
    pl.dot(0, 0, INK, 5)
    s.text(pl.X(1) - 10, pl.Y(2) - 12, 'target y(1) = 2', 11, RED, 'end', 'bold')
    s.text(230, 30, 'guess the slope, fire, correct', 13, INK, 'middle', 'bold')
    s.text(470, 230, 'secant on the miss:', 12, INK, 'start', 'bold')
    s.text(470, 250, '2 − 1 × 2/2 = 1', 12, GREEN, 'start')
    s.text(470, 270, 'exact path y = x³ + x', 12, GREY, 'start')
    s.save('sweep-ode-shooting.svg', OUT)


# ---------------- 12 Partial differential equations ----------------

def pde_stencil():
    dx = 0.5
    est = (math.sin(1.5) - 2 * math.sin(1) + math.sin(0.5)) / dx ** 2
    assert close(est, -0.8241, 1e-4) and close(-math.sin(1), -0.8415, 1e-4)
    r = 0.25
    u = [0, 0.2, 1.0, 0.4, 0]
    new = u[2] + r * (u[3] - 2 * u[2] + u[1])
    assert close(new, 0.65, 1e-12)
    s = Svg(660, 310, 'Finite differences. Left: the second derivative of sin x at x = 1 from three grid points 0.5 '
                      'apart: (sin 1.5 − 2 sin 1 + sin 0.5)/0.5² = −0.824, against the true −sin 1 = −0.841. Right: one '
                      'explicit heat-equation update on a space–time grid. The new value at i comes from three old '
                      'values with weights r, 1 − 2r, r. With r = 0.25 and old values 0.2, 1.0, 0.4 it is 1.0 + 0.25 × '
                      '(0.4 − 2 + 0.2) = 0.65')
    pl = Plot(s, 50, 250, 260, 190, (0, 2), (0, 1.1))
    pl.axes([0.5, 1, 1.5], [0, 0.5, 1])
    pl.curve(math.sin, INK, 0, 2)
    for x, w in [(0.5, '+1'), (1.0, '−2'), (1.5, '+1')]:
        pl.dot(x, math.sin(x), BLUE, 6)
        s.text(pl.X(x), pl.Y(math.sin(x)) - 12, w, 13, BLUE, 'middle', 'bold')
    s.text(180, 36, 'weights 1, −2, 1, divided by Δx²', 13, INK, 'middle', 'bold')
    s.text(180, 295, 'gives −0.824 (true −0.841)', 12, BLUE, 'middle', 'bold')
    X = lambda i: 380 + i * 60                               # noqa: E731
    for j, lab in [(0, 'time n'), (1, 'time n + 1')]:
        yy = 210 - j * 100
        s.line(X(0), yy, X(4), yy, GREY, 1)
        s.text(X(4) + 14, yy + 4, lab, 12, GREY, 'start')
        for i in range(5):
            s.circle(X(i), yy, 4, LIGHT, GREY)
    for i, w in [(1, 'r'), (2, '1 − 2r'), (3, 'r')]:
        s.circle(X(i), 210, 7, ORANGE)
        s.text(X(i), 236, f'{u[i]:g}', 12, ORANGE, 'middle', 'bold')
        s.text(X(i), 254, w, 11, GREY)
        arrow(s, X(i), 202, X(2), 120, ORANGE, 1.5)
    s.circle(X(2), 110, 8, GREEN)
    s.text(X(2), 92, f'{new:g}', 13, GREEN, 'middle', 'bold')
    s.text(X(2), 36, 'one explicit heat step, r = 0.25', 13, INK, 'middle', 'bold')
    s.text(X(2), 290, 'x →', 12, GREY)
    s.save('sweep-pde-stencil.svg', OUT)


def pde_cfl():
    N = 21

    def heat(r, steps):
        u = [min(i, N - 1 - i) / ((N - 1) / 2) for i in range(N)]
        out = {0: u}
        for st in range(1, steps + 1):
            u = [0] + [u[i] + r * (u[i + 1] - 2 * u[i] + u[i - 1]) for i in range(1, N - 1)] + [0]
            out[st] = u
        return out
    ok, bad = heat(0.4, 50), heat(0.6, 50)
    mx = lambda u: max(abs(v) for v in u)                    # noqa: E731
    assert close(mx(ok[50]), 0.496, 0.001) and all(mx(ok[i + 1]) <= mx(ok[i]) + 1e-12 for i in range(50))
    assert close(mx(bad[25]), 19.5, 0.1) and close(mx(bad[50]), 60730, 1)
    s = Svg(660, 310, 'The explicit heat equation on a rod with 21 grid points, starting from a tent shape, at two '
                      'values of r = αΔt/Δx². At r = 0.4, inside the limit of 1/2, the tent smooths and sinks: its '
                      'peak is 0.77 after 10 steps and 0.50 after 50. At r = 0.6, just over the limit, a saw-tooth '
                      'grows from the corner: the largest value is 19.5 after 25 steps and 60,730 after 50')
    for k, (data, r, col, ttl) in enumerate([(ok, 0.4, GREEN, 'r = 0.4 ≤ 1/2: smooths'),
                                              (bad, 0.6, RED, 'r = 0.6 > 1/2: blows up')]):
        pl = Plot(s, 40 + k * 320, 230, 270, 160, (0, N - 1), (-1.2, 1.2))
        s.line(pl.X(0), pl.Y(0), pl.X(N - 1), pl.Y(0), LIGHT, 1)
        for st, op in [(0, GREY), (10, BLUE), (25 if k else 50, col)]:
            u = data[st]
            pts = [(i, max(-1.2, min(1.2, v))) for i, v in enumerate(u)]
            poly(pl, pts, op, 2)
        s.text(175 + k * 320, 40, ttl, 13, col, 'middle', 'bold')
        if k == 0:
            s.text(175, 270, 'grey: start · blue: 10 steps · green: 50 steps', 11, GREY)
            s.text(175, 290, f'peak 1 → {mx(ok[10]):.2f} → {mx(ok[50]):.2f}', 12, GREEN, 'middle', 'bold')
        else:
            s.text(495, 270, 'grey: start · blue: 10 steps · red: 25 steps (clipped)', 11, GREY)
            s.text(495, 290, f'largest |u|: 1 → {mx(bad[25]):.1f} (25) → {mx(bad[50]):,.0f} (50)', 12, RED, 'middle',
                   'bold')
    s.save('sweep-pde-cfl.svg', OUT)


def pde_finite_volume():
    n = 10
    u = [0.0] * n
    u[2], u[3] = 4.0, 6.0                                    # total 10
    D = 0.3
    snaps = {0: u[:]}
    for st in range(1, 201):
        flux = [D * (u[i] - u[i + 1]) for i in range(n - 1)]  # flow across inner face i | i+1
        new = u[:]
        for i, F in enumerate(flux):
            new[i] -= F
            new[i + 1] += F
        u = new
        if st in (5, 200):
            snaps[st] = u[:]
    assert all(abs(sum(v) - 10) < 1e-12 for v in snaps.values())
    assert close(max(snaps[200]), 1.0, 0.05) and close(min(snaps[200]), 1.0, 0.05)
    first = [D * (snaps[0][i] - snaps[0][i + 1]) for i in range(n - 1)]
    assert close(first[1], -1.2, 1e-12) and close(first[3], 1.8, 1e-12)
    s = Svg(680, 320, 'Finite volume on a row of 10 cells with closed ends. Each step, the flux across a face is taken '
                      'from one cell and added to its neighbour, so what leaves one cell enters the next. Starting '
                      'with 4 and 6 in cells 3 and 4, the first fluxes are 1.2 and 1.8 out across the outer faces. '
                      'After 5 steps the lump has spread; after 200 it is flat at 1 per cell. The total is 10 at every '
                      'step, to the last digit')
    for k, (st, ttl) in enumerate([(0, 'start'), (5, 'after 5 steps'), (200, 'after 200 steps')]):
        y0 = 90 + k * 80
        s.text(30, y0 - 20, ttl, 12, INK, 'start', 'bold')
        for i, v in enumerate(snaps[st]):
            x = 190 + i * 48
            hgt = v / 6 * 50
            s.rect(x, y0 + 10 - hgt, 40, hgt, BLUE, stroke=BLUE, opacity=0.3)
            s.rect(x, y0 - 40, 40, 50, 'none', stroke=GREY, width=1)
        s.text(30, y0 + 2, f'total {sum(snaps[st]):.12f}', 10, GREEN, 'start', 'bold')
    for i, F in [(1, first[1]), (3, first[3])]:
        x = 190 + (i + 1) * 48 - 4
        if F < 0:
            arrow(s, x + 14, 30, x - 14, 30, ORANGE, 2)
        else:
            arrow(s, x - 14, 30, x + 14, 30, ORANGE, 2)
        s.text(x, 22, f'{abs(F):g}', 11, ORANGE, 'middle', 'bold')
    s.text(410, 306, 'each face: what one cell loses, its neighbour gains', 12, GREY)
    s.save('sweep-pde-finite-volume.svg', OUT)


# ---------------- 13 Numerical optimisation ----------------

QF = lambda x: x ** 4 - 4 * x * x + x                        # noqa: E731
QD = lambda x: 4 * x ** 3 - 8 * x + 1                        # noqa: E731
QDD = lambda x: 12 * x * x - 8                               # noqa: E731


def opt_problem():
    roots = [bisect(QD, -2, -1), bisect(QD, 0, 0.5), bisect(QD, 1, 2)]
    assert [round(r, 3) for r in roots] == [-1.473, 0.126, 1.347]
    assert QDD(roots[0]) > 0 and QDD(roots[1]) < 0 and QDD(roots[2]) > 0
    assert close(QF(roots[0]), -5.444, 0.001) and close(QF(roots[2]), -2.619, 0.001)
    s = Svg(620, 340, 'Optimisation as root finding. Top: f(x) = x⁴ − 4x² + x has a low minimum at x = −1.473 (f = '
                      '−5.44), a local maximum at 0.126 and a higher minimum at 1.347 (f = −2.62). Bottom: its '
                      'derivative f′(x) = 4x³ − 8x + 1 crosses zero at exactly those three x. The second derivative '
                      'sorts them: f″ is positive at the two minima and negative at the maximum')
    top = Plot(s, 70, 150, 500, 120, (-2.2, 2.2), (-6, 3))
    top.axes(yl='f(x)')
    s.line(top.X(-2.2), top.Y(0), top.X(2.2), top.Y(0), LIGHT, 1)
    top.curve(QF, INK, -2.1, 2.1)
    bot = Plot(s, 70, 310, 500, 120, (-2.2, 2.2), (-12, 12))
    bot.axes(yl="f′(x)")
    s.line(bot.X(-2.2), bot.Y(0), bot.X(2.2), bot.Y(0), GREY, 1.2)
    bot.curve(QD, PURPLE, -1.9, 1.9)
    labs = ['min, f″ > 0', 'max, f″ < 0', 'min, f″ > 0']
    cols = [GREEN, RED, GREEN]
    for r, lab, col in zip(roots, labs, cols):
        s.line(top.X(r), top.Y(QF(r)), bot.X(r), bot.Y(0), col, 1.2, '4 3')
        top.dot(r, QF(r), col, 5)
        bot.dot(r, 0, col, 5)
        s.text(top.X(r), top.Y(QF(r)) + (20 if col == GREEN else -12), f'{r:.3f}: {lab}'.replace('-', '−'), 11, col, 'middle', 'bold')
    s.text(310, 22, 'stationary points of f = roots of f′', 13, INK, 'middle', 'bold')
    s.save('sweep-opt-problem.svg', OUT)


def gd_path(k, p, alpha, beta=0.0, tol=1e-6):
    x, y = p
    vx = vy = 0.0
    path = [(x, y)]
    for i in range(1, 5000):
        vx = beta * vx - alpha * x
        vy = beta * vy - alpha * k * y
        x, y = x + vx, y + vy
        path.append((x, y))
        if math.hypot(x, y) < tol * math.hypot(*p):
            return i, path
    raise AssertionError('no convergence')


def opt_zigzag():
    k = 10
    n1, _ = gd_path(1, (10, 1), 1.0)
    n10, p10 = gd_path(k, (10, 1), 2 / (k + 1))
    beta = ((math.sqrt(k) - 1) / (math.sqrt(k) + 1)) ** 2
    am = 4 / (math.sqrt(k) + 1) ** 2
    nm, pm = gd_path(k, (10, 1), am, beta)
    assert (n1, n10, nm) == (1, 69, 26)
    assert close((k - 1) / (k + 1), 0.818, 0.001) and close(beta, 0.270, 0.001)
    s = Svg(660, 330, 'Gradient descent on f = ½(x² + 10y²), a valley with κ = 10, from (10, 1), using the best fixed '
                      'step α = 2/11. The path zigzags across the narrow direction while creeping along the long one, '
                      'and takes 69 steps to shrink the distance to the minimum a millionfold. Momentum with β = 0.27 '
                      'cuts that to 26 steps. On a round bowl, κ = 1, plain descent gets there in 1 step')
    pl = Plot(s, 40, 300, 580, 240, (-3, 11), (-2.9, 2.9))
    from maths_sweep import contour
    for lev in (2, 8, 18, 32, 50):
        contour(pl, lambda x, y: 0.5 * (x * x + k * y * y), lev, LIGHT, 1.2, 140, 80)
    poly(pl, p10[:25], RED, 1.8)
    for px, py in p10[:12]:
        pl.dot(px, py, RED, 3)
    poly(pl, pm[:20], GREEN, 2.2)
    for px, py in pm[:10]:
        pl.dot(px, py, GREEN, 3)
    pl.dot(10, 1, INK, 5)
    pl.dot(0, 0, INK, 5)
    s.text(pl.X(10), pl.Y(1) - 10, 'start (10, 1)', 11, INK, 'middle', 'bold')
    s.text(330, 30, 'κ = 10:  plain descent 69 steps (red)  ·  momentum 26 steps (green)', 13, INK, 'middle', 'bold')
    s.text(330, 320, 'red: each step overshoots across the valley and barely moves along it', 11, GREY)
    s.save('sweep-opt-zigzag.svg', OUT)


def opt_newton():
    k = 10
    x0 = (10.0, 1.0)
    newton = (x0[0] - x0[0] / 1, x0[1] - k * x0[1] / k)      # H = diag(1, 10), grad = (x, 10y)
    assert newton == (0.0, 0.0)
    xs = [0.3]
    for _ in range(4):
        xs.append(xs[-1] - QD(xs[-1]) / QDD(xs[-1]))
    assert QDD(0.3) < 0 and close(xs[-1], 0.126, 0.001) and QDD(xs[-1]) < 0
    _, p10 = gd_path(k, x0, 2 / (k + 1))
    s = Svg(660, 300, 'Newton\'s method uses curvature. Left: on the κ = 10 valley ½(x² + 10y²), the Newton step '
                      'H⁻¹∇f from (10, 1) lands exactly on the minimum in one step, where gradient descent zigzags. '
                      'Right: on f(x) = x⁴ − 4x² + x, starting at x = 0.3 where f″ < 0, Newton heads uphill to the local '
                      'maximum at 0.126, not a minimum. Without a positive-definite Hessian, a stationary point is all '
                      'Newton promises')
    pl = Plot(s, 30, 250, 330, 190, (-3, 11), (-2.9, 2.9))
    from maths_sweep import contour
    for lev in (2, 8, 18, 32, 50):
        contour(pl, lambda x, y: 0.5 * (x * x + k * y * y), lev, LIGHT, 1.2, 120, 70)
    poly(pl, p10[:10], RED, 1.5, '4 3')
    poly(pl, [x0, newton], GREEN, 2.5)
    pl.dot(*x0, INK, 5)
    pl.dot(0, 0, GREEN, 6)
    s.text(195, 40, 'one Newton step to the minimum', 13, GREEN, 'middle', 'bold')
    s.text(195, 280, 'dashed red: gradient descent', 11, GREY)
    pr = Plot(s, 420, 250, 220, 190, (-0.4, 0.8), (-0.45, 0.25))
    pr.axes([-0.4, 0, 0.4, 0.8], [], 'x')
    pr.curve(QF, INK, -0.4, 0.8)
    pr.dot(0.3, QF(0.3), RED, 5)
    pr.dot(xs[-1], QF(xs[-1]), RED, 6)
    arrow(s, pr.X(0.3), pr.Y(QF(0.3)) - 8, pr.X(xs[-1]) + 6, pr.Y(QF(xs[-1])) + 8, RED, 2)
    s.text(pr.X(0.3) + 6, pr.Y(QF(0.3)) + 18, 'start 0.3 (f″ < 0)', 11, RED, 'start', 'bold')
    s.text(pr.X(xs[-1]), pr.Y(QF(xs[-1])) - 12, 'lands on the max, 0.126', 11, RED, 'middle', 'bold')
    s.text(530, 40, 'f″ < 0: Newton climbs', 13, RED, 'middle', 'bold')
    s.save('sweep-opt-newton.svg', OUT)


def opt_sgd():
    rng = random.Random(3)
    X = [rng.random() * 2 - 1 for _ in range(1000)]
    Y = [2 * x + 1 + rng.gauss(0, 0.3) for x in X]
    n = len(X)
    mx, my = sum(X) / n, sum(Y) / n
    w0 = sum((x - mx) * (y - my) for x, y in zip(X, Y)) / sum((x - mx) ** 2 for x in X)
    b0 = my - w0 * mx
    L = lambda w, b: sum((w * x + b - y) ** 2 for x, y in zip(X, Y)) / n  # noqa: E731
    Lmin = L(w0, b0)
    checks = [100, 300, 1000, 3000, 10000, 20000]

    def run(batch, lr):
        W = B = 0.0
        used, r, out = 0, random.Random(5), {}
        while used < checks[-1]:
            idx = range(n) if batch == n else [r.randrange(n) for _ in range(batch)]
            gw = sum(2 * (W * X[i] + B - Y[i]) * X[i] for i in idx) / len(idx)
            gb = sum(2 * (W * X[i] + B - Y[i]) for i in idx) / len(idx)
            W, B = W - lr * gw, B - lr * gb
            used += len(idx)
            if used in checks:
                out[used] = L(W, B) - Lmin
        return out
    full, sgd = run(n, 0.5), run(10, 0.1)
    assert close(full[1000], 0.602, 0.001) and sgd[1000] < 0.001
    assert full[20000] < 1e-6 < sgd[20000] < 2e-4
    s = Svg(640, 320, 'Fitting a line to 1,000 points two ways, with progress measured per gradient worked out for '
                      'one point. Full-batch descent spends 1,000 of them on every step; after 1,000 its extra loss is '
                      'still 0.60. Minibatch SGD with 10 points a step has taken 100 noisy steps by then and its extra '
                      'loss is 0.0007. Later SGD stalls at its noise floor, about 10⁻⁴, while full-batch descent keeps '
                      'going and passes it')
    pl = Plot(s, 90, 260, 480, 200, (2, 4.4), (-7.5, 0.5))
    pl.axes(xl='single-point gradients worked out', yl='extra loss')
    xticks(pl, [2, 3, 4], ['100', '1,000', '10,000'])
    yticks(pl, [0, -2, -4, -6], ['1', '10⁻²', '10⁻⁴', '10⁻⁶'])
    for data, col, name in [(full, BLUE, 'full batch'), (sgd, ORANGE, 'SGD, batches of 10')]:
        pts = [(math.log10(c), math.log10(data[c])) for c in checks if c in data]
        poly(pl, pts, col, 2.5)
        for px, py in pts:
            pl.dot(px, py, col, 4)
        lx, ly = pts[0]
        s.text(pl.X(lx) + 8, pl.Y(ly) + (-8 if col == BLUE else 18), name, 12, col, 'start', 'bold')
    s.text(330, 26, 'SGD wins early, full batch wins late', 13, INK, 'middle', 'bold')
    s.save('sweep-opt-sgd.svg', OUT)


# ---------------- 14 Practice exercises ----------------

def practice_rosenbrock():
    f = lambda x, y: (1 - x) ** 2 + 100 * (y - x * x) ** 2   # noqa: E731
    assert f(1, 1) == 0 and close(f(-1.2, 1), 24.2, 1e-9)
    s = Svg(600, 320, 'The Rosenbrock function f = (1 − x)² + 100(y − x²)² for exercise 12, as a contour map. Its '
                      'lowest point, f = 0, is at (1, 1), at the end of a long curved valley that follows y = x². The '
                      'start (−1.2, 1), where f = 24.2, sits on the valley\'s far side. No paths are drawn: that is the '
                      'exercise')
    pl = Plot(s, 60, 280, 480, 240, (-2, 2), (-0.5, 2))
    pl.axes([-2, -1, 0, 1, 2], [0, 1, 2], 'x', 'y')
    from maths_sweep import contour
    for lev in (0.5, 2, 8, 30, 100, 300):
        contour(pl, f, lev, BLUE, 1.2, 160, 100)
    pl.curve(lambda x: x * x, GREY, -1.4, 1.4, 100, 1.2)
    pl.dot(1, 1, GREEN, 6)
    pl.dot(-1.2, 1, RED, 6)
    s.text(pl.X(1) + 8, pl.Y(1) + 18, 'minimum (1, 1), f = 0', 12, GREEN, 'start', 'bold')
    s.text(pl.X(-1.2) - 8, pl.Y(1) - 10, 'start (−1.2, 1), f = 24.2', 12, RED, 'end', 'bold')
    s.text(300, 26, 'Exercise 12: the curved valley (grey: y = x²)', 13, INK, 'middle', 'bold')
    s.save('sweep-practice-rosenbrock.svg', OUT)


if __name__ == '__main__':
    num_derivative_u()
    num_conditioning_lines()
    num_secant_tangent()
    num_secant_tangent(0.1, 'sweep-num-secant-tangent-h01.svg')
    num_error_bound()
    num_convergence_race()
    num_float_spacing()
    num_cancellation()
    num_log_condition()
    num_forward_backward()
    num_four_digit_cancellation()
    num_swallowed_sum()
    num_amplification()
    root_problem()
    root_bisection()
    root_newton()
    root_secant()
    root_newton_2d()
    root_double_root()
    root_cost_race()
    root_scaled_residual()
    ls_inverse_fill()
    ls_lu()
    ls_pivot()
    ls_cholesky()
    ls_condition_ellipse()
    ls_cg_rate()
    ls_factor_once()
    ls_normal_equations()
    ls_residual_error()
    eig_power()
    eig_sensitivity()
    eig_svd_stages()
    eig_charpoly()
    eig_rate()
    eig_qr_steps()
    eig_inverse_shift()
    eig_rank_one()
    interp_lagrange()
    interp_runge()
    interp_least_squares()
    riemann_general()
    riemann_three_rules()
    quad_gauss()
    quad_monte_carlo()
    quad_central_diff()
    ode_system()
    ode_euler()
    ode_rk4()
    ode_adaptive()
    ode_shooting()
    pde_stencil()
    pde_cfl()
    pde_finite_volume()
    opt_problem()
    opt_zigzag()
    opt_newton()
    opt_sgd()
    practice_rosenbrock()
