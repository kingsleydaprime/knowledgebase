"""Check the numbers in the six sequences and series lessons, then draw their pictures.

    python3 scripts/diagrams/series_100.py

Run from the vault root. Lessons: mathematics/06-calculus/08-real-analysis/01 to 06. Limits, sums and coefficients are
worked out here on their own, so no answer is taken on trust. Output: mathematics/images/seq-*.svg, ser-*.svg, pow-*.svg.
"""
import math
import os
import sys
from fractions import Fraction as F

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from calculus_100 import (BLUE, E, GREEN, GREY, INK, ORANGE, OUT, RED, Plot, antiderivative, area, ln, near, sqrt)  # noqa: E402
from svgkit import FONT, Svg, save_dot  # noqa: E402

STEEL = '#dbeafe'
fact = math.factorial


# ------------------------------------------------------------------ helpers the mock exam script uses too
def limit(a, L, n=10 ** 7, tol=1e-5):
    near(a(n), L, tol)


def partial(a, n, start=1):
    return math.fsum(a(k) for k in range(start, n + 1))


def feed(g, a1, n):
    """a1, g(a1), g(g(a1)), … : n terms."""
    out = [a1]
    while len(out) < n:
        out.append(g(out[-1]))
    return out


def rising(seq):
    return all(b > a for a, b in zip(seq, seq[1:]))


def mult(a, b):
    """Coefficients of the product, as far as both lists go."""
    return [sum(a[i] * b[k - i] for i in range(k + 1)) for k in range(min(len(a), len(b)))]


def divide(a, b):
    """Coefficients of a/b."""
    out = []
    for k in range(min(len(a), len(b))):
        out.append(F(a[k] - sum(out[i] * b[k - i] for i in range(k)), b[0]))
    return out


def radius(c, n=4000, step=1):
    """From the ratio of far-off coefficients; c(n) gives ln|c_n|. step: gap between the powers of x."""
    return math.exp((c(n) - c(n + 1)) / step)


def check():
    # lesson 1
    limit(lambda n: (6 * n + 5) / (2 * n + 1), 3)
    assert [f'{(6 * n + 5) / (2 * n + 1):.2f}' for n in (1, 10, 100)] == ['3.67', '3.10', '3.01']
    T = lambda n: 30 + 70 * .8 ** n  # noqa: E731
    assert [f'{T(n):.1f}' for n in (1, 10, 30)] == ['86.0', '37.5', '30.1']
    limit(lambda n: sqrt(n * n + 6 * n) - n, 3), limit(lambda n: sqrt(n * n + 10 * n) - n, 5)
    assert f'{sqrt(7) - 1:.2f}' == '1.65'
    a = lambda n: F(2 * n + 3, n)  # noqa: E731
    assert abs(a(30) - 2) == F(1, 10) and abs(a(31) - 2) < F(1, 10) and abs(a(300) - 2) == F(1, 100)
    a = lambda n: F(3 * n + 1, n + 2)  # noqa: E731
    assert abs(a(98) - 3) == F(1, 20) and abs(a(99) - 3) < F(1, 20)
    for n in range(1, 60):
        assert F(n + 1, n + 3) - F(n, n + 2) == F(2, (n + 3) * (n + 2))
        assert F(3 ** (n + 1), fact(n + 1)) / F(3 ** n, fact(n)) == F(3, n + 1)
        assert F(2 * n + 3, n + 2) - F(2 * n + 1, n + 1) == F(1, (n + 2) * (n + 1))
        assert sum(F(1, k) for k in range(n + 1, 2 * n + 1)) >= F(1, 2)
    s = feed(lambda x: sqrt(6 + x), 1, 5)
    assert rising(s) and [f'{v:.3f}' for v in s[1:]] == ['2.646', '2.940', '2.990', '2.998']
    near(feed(lambda x: sqrt(6 + x), 1, 40)[-1], 3), near(feed(lambda x: sqrt(12 + x), 1, 40)[-1], 4)
    limit(lambda n: (8 * n * n - n) / (4 * n * n + 7), 2)
    assert F(2, 200) == F(1, 100) > F(2, 201)
    # lesson 2
    near(2 + 2 * partial(lambda k: .5 ** k, 60, 0), 6), near(partial(lambda k: 12 / 3 ** k, 60, 0), 18)
    assert F(36, 99) == F(4, 11) and F(45, 99) == F(5, 11)
    near(4 / 11, .363636363636), near(partial(lambda k: 20 / 5 ** k, 60, 0), 25)
    assert all(sum(F(3, k * (k + 1)) for k in range(1, n + 1)) == 3 - F(3, n + 1) for n in range(1, 40))
    assert partial(lambda k: 1 / k, 12366) < 10 < partial(lambda k: 1 / k, 12367)
    assert partial(lambda k: 1 / k ** 2, 10 ** 5) < 1.645 and f'{math.pi ** 2 / 6:.3f}' == '1.645'
    f = lambda x: 2 * x / (x * x + 1) ** 2  # noqa: E731
    antiderivative(lambda x: -1 / (x * x + 1), f, (1, 2, 5))
    assert f(1) == .5 and rising([-f(1 + k / 20) for k in range(200)]) and partial(f, 1000) > .5
    assert all(ln(n) > 1 for n in range(3, 50))
    limit(lambda n: n * n * (3 * n + 2) / (n ** 3 + 4 * n), 3), limit(lambda n: n * (4 * n * n + 1) / (n ** 3 + 6), 4)
    for n in range(1, 40):
        assert F(n + 1, 3 ** (n + 1)) / F(n, 3 ** n) == F(n + 1, 3 * n)
        assert F(fact(n + 1), 10 ** (n + 1)) / F(fact(n), 10 ** n) == F(n + 1, 10)
        assert F(2 ** (n + 1) * (n + 1) ** 2, 5 ** (n + 1)) / F(2 ** n * n * n, 5 ** n) == F(2, 5) * F((n + 1) ** 2, n * n)
    assert [fact(n) / 10 ** n for n in (1, 2, 3)] == [.1, .02, .006] and fact(9) / 10 ** 9 == fact(10) / 10 ** 10
    limit(lambda n: (2 * n + 1) / (3 * n + 4), 2 / 3)
    near(partial(lambda k: (-1) ** (k + 1) / k, 10 ** 5), ln(2), 1e-4)
    assert f'{ln(2):.3f}' == '0.693'
    b9, T = partial(lambda k: (-1) ** (k + 1) / k ** 2, 9), math.pi ** 2 / 12
    near(partial(lambda k: (-1) ** (k + 1) / k ** 2, 10 ** 4), T)
    assert (f'{b9:.4f}', f'{T:.4f}', f'{abs(b9 - T):.4f}') == ('0.8280', '0.8225', '0.0055')
    assert F(5, 100 ** 2) == F(5, 10000) and feed(lambda x: 2 * x - 3, 5, 4) == [5, 7, 11, 19]
    assert F(5 ** 5, fact(5)) == F(5 ** 4, fact(4)) > F(5 ** 6, fact(6)) and F(6, 600) == F(1, 100)
    limit(lambda n: (n + 3) / (4 * n + 1), .25), near(partial(lambda k: 1 / (k + 1) - 1 / (k + 2), 10 ** 6), .5)
    assert mult([1, 1, 1], [1, 4, 9])[2] == 14
    # power series: ln of the coefficients
    near(radius(lambda n: -ln(n)), 1, 1e-3), near(radius(lambda n: -ln(n) - n * ln(3)), 3, 1e-3)
    near(radius(lambda n: -n * ln(9), step=2), 3, 1e-3), near(radius(lambda n: -2 * ln(n) - n * ln(5)), 5, 1e-3)
    near(radius(lambda n: -ln(n) - n * ln(2)), 2, 1e-3)
    assert radius(lambda n: -math.lgamma(n + 1)) > 1000 and radius(lambda n: math.lgamma(n + 1)) < .001
    near(partial(lambda k: 3 ** k / fact(k), 60, 0), E ** 3)
    assert f'{E ** 3:.2f}' == '20.09'
    near(partial(lambda k: 2 * .25 ** k, 60, 0), 2 / .75)
    near(partial(lambda k: (-1) ** k * 1.5 ** k / 4 ** (k + 1), 80, 0), 1 / 5.5)
    assert mult([1] * 4, [1, 2, 4, 8]) == [1, 3, 7, 15]
    assert divide([1, 0, 0, 0, 0, 0], [1, -1, -1, 0, 0, 0]) == [1, 1, 2, 3, 5, 8]
    near(partial(lambda k: k / 2 ** k, 80), 2), near(partial(lambda k: k / 3 ** k, 80), .75)
    v = .2 - .02 + .008 / 3 - .0004
    assert (f'{v:.5f}', f'{ln(1.2):.5f}') == ('0.18227', '0.18232') and abs(v - ln(1.2)) < .2 ** 5 / 5 < .0000641
    v, t = .5 - .5 ** 5 / 5 + .5 ** 9 / 9, area(lambda x: 1 / (1 + x ** 4), 0, .5)
    assert f'{v:.5f}' == '0.49397' and abs(v - t) < .5 ** 13 / 13 < .0000094
    v = .1 - .005 + .001 / 3
    assert (f'{v:.6f}', f'{ln(1.1):.5f}') == ('0.095333', '0.09531')


# ------------------------------------------------------------------ pictures
def dots(p, f, ns, color=BLUE, r=4):
    for n in ns:
        y = f(n)
        if p.yr[0] <= y <= p.yr[1]:
            p.s.circle(*p.P(n, y), r, color, '#ffffff')


def bars(p, f, ns, color=BLUE, w=.7, shift=0, opacity=.45):
    for n in ns:
        x, y = p.P(n + shift - w / 2, f(n))
        x2, y0 = p.P(n + shift + w / 2, 0)
        p.s.rect(x, min(y, y0), x2 - x, abs(y0 - y), color, stroke=color, width=1.2, opacity=opacity)


def band(p, lo, hi, x0=None, x1=None, color=GREEN):
    x, y = p.P(p.xr[0] if x0 is None else x0, hi)
    x2, y2 = p.P(p.xr[1] if x1 is None else x1, lo)
    p.s.rect(x, y, x2 - x, y2 - y, color, opacity=.18)


def level(p, y, lab=None, color=RED, up=True):
    p.seg(p.xr[0], y, p.xr[1], y, color)
    if lab:
        x, py = p.P(p.xr[1], y)
        p.s.text(x - 4, py - 7 if up else py + 17, lab, size=13, color=color, anchor='end', weight='700')


def seqplot(name, title, f, N, yr, yt, L=None, lab=None, up=True, first=1, xt=None, size=(520, 270), color=BLUE):
    s = Svg(*size, title)
    p = Plot(s, (50, 20, size[0] - 85, size[1] - 55), (0, N + .5), yr, xt or range(1, N + 1), yt, xlab='n')
    if L is not None:
        level(p, L, lab, up=up)
    dots(p, f, range(first, N + 1), color)
    s.save(name, OUT)
    return p


def draw_sequences():
    s = Svg(560, 260, 'A swing settling')
    p = Plot(s, (50, 20, 470, 215), (0, 12.5), (-1.15, 1.15), (), (), xlab='n')
    f = lambda n: (-1) ** (n + 1) * .78 ** (n - 1)  # noqa: E731
    for n in range(1, 12):
        p.seg(n, f(n), n + 1, f(n + 1), '#9ca3af', '3 4', 1.4)
    dots(p, f, range(1, 13), r=5), p.text(1.5, 1.0, 'far to one side', BLUE, anchor='start'), p.text(9.6, -.42, 'closing in on 0', RED)
    s.save('seq-swing.svg', OUT)

    seqplot('seq-ex1.svg', 'aₙ = (6n + 5)/(2n + 1)', lambda n: (6 * n + 5) / (2 * n + 1), 12, (2.6, 3.8), (3.2, 3.4, 3.6), 3, 'limit 3', False)
    seqplot('seq-ex2.svg', 'Tea cooling', lambda n: 30 + 70 * .8 ** n, 20, (0, 100), (20, 40, 60, 80, 100), 30, 'room: 30 °C', False, xt=(5, 10, 15, 20))
    seqplot('seq-ex3.svg', 'aₙ = √(n² + 6n) − n', lambda n: sqrt(n * n + 6 * n) - n, 25, (0, 3.5), (1, 2), 3, 'limit 3', xt=(5, 10, 15, 20, 25))

    s = Svg(780, 240, 'n², (−1)ⁿ and (−1)ⁿ/n')
    for left, f, yr, name, col in ((25, lambda n: n * n, (0, 70), 'n²: diverges', RED), (285, lambda n: (-1) ** n, (-1.4, 1.4), '(−1)ⁿ: diverges', RED),
                                   (545, lambda n: (-1) ** n / n, (-1.4, 1.4), '(−1)ⁿ/n: converges to 0', GREEN)):
        p = Plot(s, (left, 40, 195, 180), (0, 10.5), yr, xlab='n', name=name)
        dots(p, f, range(1, 11), col)
    s.save('seq-ex4.svg', OUT)

    s = Svg(600, 290, 'The meaning of ε and N')
    p = Plot(s, (30, 20, 480, 235), (0, 16.5), (0, 2.1), ((6, 'N'),), xlab='n')
    f = lambda n: 1.2 + (-1) ** (n + 1) * .95 * .75 ** (n - 1)  # noqa: E731
    e = .2
    assert abs(f(6) - 1.2) > e > abs(f(7) - 1.2)
    band(p, 1.2 - e, 1.2 + e), p.seg(0, 1.2, 16.5, 1.2, RED), p.seg(6, 0, 6, 2.05, GREY)
    dots(p, f, range(1, 7), GREY, 5), dots(p, f, range(7, 17), GREEN, 5)
    for y, t in ((1.2 + e, 'L + ε'), (1.2, 'L'), (1.2 - e, 'L − ε')):
        p.text(16.8, y - .03, t, RED if t == 'L' else GREEN, 14, 'start')
    p.text(11.3, 1.75, 'after N, every dot is inside', GREEN)
    s.save('seq-epsilon.svg', OUT)

    s = Svg(580, 270, 'aₙ = (2n + 3)/n with ε = 0.1')
    p = Plot(s, (45, 20, 470, 215), (0, 62), (1.8, 2.6), (10, 20, 30, 40, 50, 60), (2, 2.1, 2.2, 2.4), xlab='n')
    band(p, 1.9, 2.1), level(p, 2, 'limit 2', up=False), p.seg(30, 1.8, 30, 2.55, GREY), p.text(31, 2.5, 'N = 30', GREY, anchor='start')
    dots(p, lambda n: 2 + 3 / n, range(1, 31), GREY, 3.5), dots(p, lambda n: 2 + 3 / n, range(31, 62), GREEN, 3.5)
    s.save('seq-ex5.svg', OUT)

    s = Svg(580, 270, 'aₙ = (3n + 1)/(n + 2) with ε = 0.05')
    p = Plot(s, (50, 20, 465, 215), (0, 205), (2.7, 3.08), (50, 98, 150, 200), (2.8, 2.9, 2.95, 3), xlab='n')
    band(p, 2.95, 3.05), level(p, 3, 'limit 3'), p.seg(98, 2.7, 98, 3.07, GREY), p.text(101, 2.77, 'N = 98', GREY, anchor='start')
    f = lambda n: (3 * n + 1) / (n + 2)  # noqa: E731
    dots(p, f, range(2, 99, 4), GREY, 3.5), dots(p, f, range(102, 203, 4), GREEN, 3.5)
    s.save('seq-ex6.svg', OUT)

    s = Svg(640, 240, 'Increasing with a ceiling, decreasing with a floor')
    p = Plot(s, (20, 40, 260, 180), (0, 11), (0, 1.25), xlab='n', name='increasing, with a ceiling')
    level(p, 1.08, 'ceiling M'), dots(p, lambda n: 1 - .8 * .72 ** (n - 1), range(1, 11), r=5)
    p = Plot(s, (340, 40, 260, 180), (0, 11), (0, 1.25), xlab='n', name='decreasing, with a floor')
    level(p, .24, 'floor m', up=False), dots(p, lambda n: .3 + .8 * .72 ** (n - 1), range(1, 11), ORANGE, 5)
    s.save('seq-monotone.svg', OUT)

    seqplot('seq-ex7.svg', 'aₙ = n/(n + 2)', lambda n: n / (n + 2), 14, (0, 1.15), (.2, .4, .6, .8), 1, 'ceiling 1')
    seqplot('seq-ex8.svg', 'aₙ = 3ⁿ/n!', lambda n: 3 ** n / fact(n), 10, (0, 5), (1, 2, 3, 4))

    s = Svg(560, 270, 'The monotone convergence theorem')
    p = Plot(s, (30, 20, 480, 215), (0, 13), (0, 1.3), xlab='n')
    f = lambda n: 1 - .85 * .72 ** (n - 1)  # noqa: E731
    level(p, 1.17, 'a ceiling'), level(p, 1, 'the limit L: the lowest ceiling', GREEN)
    for n in range(1, 12):
        p.seg(n, f(n), n + 1, f(n), BLUE, None, 1.6), p.seg(n + 1, f(n), n + 1, f(n + 1), ORANGE, None, 2.6)
    dots(p, f, range(1, 13), r=5), p.text(4.6, .3, 'the steps up get smaller', ORANGE, anchor='start')
    s.save('seq-mct.svg', OUT)

    v = feed(lambda x: sqrt(6 + x), 1, 7)
    p = seqplot('seq-ex9.svg', 'a₁ = 1, next = √(6 + a)', lambda n: v[n - 1], 7, (0, 3.5), (1, 2), 3, 'limit 3')

    s = Svg(680, 260, 'Cauchy and not Cauchy')
    p = Plot(s, (20, 40, 290, 200), (0, 14.5), (-.1, 2.1), xlab='n', name='Cauchy: all inside a thin band')
    f = lambda n: 1 + (-1) ** (n + 1) * .9 * .72 ** (n - 1)  # noqa: E731
    band(p, .85, 1.15, 5.5), dots(p, f, range(1, 6), GREY, 5), dots(p, f, range(6, 15), GREEN, 5), p.text(10, 1.3, 'after N', GREEN)
    assert all(abs(f(n) - 1) < .15 + 1e-9 or n < 7 for n in range(1, 15)) and abs(f(6) - 1) < .175
    p = Plot(s, (360, 40, 290, 200), (0, 14.5), (-1.5, 1.5), xlab='n', name='(−1)ⁿ: not Cauchy')
    dots(p, lambda n: (-1) ** n, range(1, 15), RED, 5), p.seg(7.5, -1, 7.5, 1, ORANGE, None, 2), p.text(7.9, .4, 'gap 2, always', ORANGE, anchor='start')
    s.save('seq-cauchy.svg', OUT)

    s = Svg(560, 260, 'aₙ = 1 + 4/n')
    p = Plot(s, (45, 20, 465, 205), (0, 20.5), (0, 5.4), (5, 8, 16, 20), (1, 2, 3, 4, 5), xlab='n')
    f = lambda n: 1 + 4 / n  # noqa: E731
    level(p, 1, 'limit 1', up=False), dots(p, f, range(1, 21), r=4.5)
    p.dot(8, f(8), 'n = 8: 1.5', dy=-10), p.dot(16, f(16), 'm = 16: 1.25', dy=-10)
    p.text(11.5, 3.6, 'gap 0.25, less than 4/8 = 0.5', ORANGE)
    s.save('seq-ex10.svg', OUT)

    s = Svg(560, 270, 'aₙ = 5/n² with ε = 0.0005')
    p = Plot(s, (60, 20, 440, 215), (0, 205), (0, .0024), (50, 100, 150, 200), (.0005, .001, .002), xlab='n')
    band(p, 0, .0005), p.seg(100, 0, 100, .0023, GREY), p.text(103, .0021, 'N = 100', GREY, anchor='start')
    f = lambda n: 5 / n ** 2  # noqa: E731
    dots(p, f, range(46, 101, 3), GREY, 3.5), dots(p, f, range(103, 204, 4), GREEN, 3.5)
    s.save('seq-ex12.svg', OUT)

    H = lambda n: partial(lambda k: 1 / k, n)  # noqa: E731
    s = Svg(560, 270, 'The harmonic sums never settle')
    p = Plot(s, (45, 20, 470, 215), (0, 17), (0, 3.9), (1, 2, 4, 8, 16), (1, 2, 3), xlab='n')
    dots(p, H, range(1, 17), '#9ca3af', 3.5)
    for n in (1, 2, 4, 8):
        p.seg(n, H(n), 2 * n, H(n), GREY), p.seg(2 * n, H(n), 2 * n, H(2 * n), ORANGE, None, 2.6)
        p.text(2 * n + .2, H(n) + .1, f'+{H(2 * n) - H(n):.2f}', ORANGE, 12.5, 'start')
    dots(p, H, (1, 2, 4, 8, 16), r=5)
    s.save('seq-ex11.svg', OUT)


def totals(name, title, a, N, yr, yt, L=None, lab=None, start=1, size=(520, 270), up=True):
    s = Svg(*size, title)
    p = Plot(s, (50, 20, size[0] - 85, size[1] - 55), (.4, N + .6), yr, range(1, N + 1), yt, xlab='n')
    bars(p, lambda n: partial(a, n + start - 1, start), range(1, N + 1))
    if L is not None:
        level(p, L, lab, up=up)
    s.save(name, OUT)


def draw_series():
    s = Svg(720, 290, 'A bouncing ball')
    p = Plot(s, (30, 25, 340, 220), (0, 6.6), (0, 2.2), (), (1, 2), xlab=' ')
    x, pts = .3, [(.3, 2)]
    pts += [(.3 + .55 * k / 20, 2 * (1 - (k / 20) ** 2)) for k in range(1, 21)]
    x, h = .85, 1.0
    for _ in range(7):
        w = 1.1 * sqrt(h / 2)
        pts += [(x + 2 * w * k / 30, h * (1 - (k / 15 - 1) ** 2)) for k in range(31)]
        x, h = x + 2 * w, h / 2
    s.path('M ' + ' L '.join('%.1f %.1f' % p.P(*q) for q in pts), BLUE, width=2.4)
    p.dot(.3, 2, '2 m'), p.text(1.62, 1.06, '1 m', ORANGE), p.text(2.95, .56, '½ m', ORANGE)
    q = Plot(s, (430, 25, 240, 220), (.4, 8.6), (0, 6.8), range(1, 9), (2, 4), xlab=' ')
    bars(q, lambda n: 2 + 2 * partial(lambda k: .5 ** k, n - 2, 0) if n > 1 else 2, range(1, 9)), level(q, 6, '6 m')
    s.text(550, 280, 'distance when it hits the floor', size=13), s.text(200, 280, 'height', size=13)
    s.save('ser-ball.svg', OUT)

    s = Svg(330, 330, 'A square filled by halves')
    x, y, w, h, cols = 25, 25, 280, 280, (BLUE, ORANGE, GREEN, RED)
    for k in range(9):
        if k % 2 == 0:
            r, x, w = (x, y, w / 2, h), x + w / 2, w / 2
        else:
            r, y, h = (x, y, w, h / 2), y + h / 2, h / 2
        s.rect(*r, cols[k % 4], stroke='#ffffff', width=2, opacity=.45)
        if k < 5:
            s.text(r[0] + r[2] / 2, r[1] + r[3] / 2 + 5, ('½', '¼', '⅛', '1/16', '1/32')[k], size=(26, 22, 18, 14, 12)[k], weight='700')
    s.rect(25, 25, 280, 280, 'none', stroke=INK, width=2)
    s.save('ser-geometric.svg', OUT)

    totals('ser-ex1.svg', '12 + 4 + 4/3 + …', lambda n: 12 / 3 ** (n - 1), 7, (0, 21), (4, 8, 12, 16), 18, 'total 18')

    s = Svg(460, 300, 'Telescoping: 3/n − 3/(n + 1)')
    p = Plot(s, (40, 20, 370, 235), (0, 9), (0, 3.3), (), (1, 2, 3), xlab=' ')
    for n in range(1, 9):
        a, b = p.P(n - .4, 3 / n), p.P(n + .4, 3 / (n + 1))
        s.rect(*a, b[0] - a[0], b[1] - a[1], (BLUE, ORANGE)[n % 2], stroke=INK, width=1, opacity=.5)
        s.text((a[0] + b[0]) / 2, p.P(0, 0)[1] + 16, f'n = {n}' if n < 2 else n, size=11.5)
        p.seg(n + .4, 3 / (n + 1), n + .6, 3 / (n + 1), GREY, None, 1.2)
    level(p, 3, 'the blocks fill 0 to 3')
    s.save('ser-ex2.svg', OUT)

    s = Svg(600, 290, 'Two series whose terms die')
    p = Plot(s, (40, 20, 510, 235), (0, 62), (0, 5.2), (10, 20, 30, 40, 50, 60), (1, 2, 3, 4, 5), xlab='n')
    dots(p, lambda n: partial(lambda k: 1 / k, n), range(1, 61), RED, 3.5), dots(p, lambda n: partial(lambda k: 1 / k ** 2, n), range(1, 61), GREEN, 3.5)
    p.text(36, 3.0, '1 + 1/2 + 1/3 + …: never stops', RED), p.text(34, 1.95, '1 + 1/4 + 1/9 + …: below 1.645', GREEN)
    s.save('ser-harmonic.svg', OUT)

    s = Svg(780, 240, 'Do the terms die?')
    for left, f, yr, name, col in ((35, lambda n: 2 * n / (5 * n + 1), (0, .6), 'goes to 0.4', RED), (290, lambda n: (-1) ** n, (-1.4, 1.4), 'keeps jumping', RED),
                                   (550, lambda n: 1 / sqrt(n), (0, 1.2), 'goes to 0: no answer yet', ORANGE)):
        p = Plot(s, (left, 40, 190, 175), (0, 12.5), yr, xlab='n', name=name)
        bars(p, f, range(1, 13), col)
    s.save('ser-ex3.svg', OUT)

    s = Svg(560, 270, 'Bars and the curve 1/x')
    p = Plot(s, (40, 20, 480, 215), (0, 8.6), (0, 1.15), range(1, 9), (.5, 1))
    bars(p, lambda n: 1 / n, range(1, 8), w=1, shift=.5, opacity=.3), p.curve(lambda x: 1 / x, 1, 8.5, ORANGE)
    p.text(3.0, .62, 'bars: 1 + 1/2 + 1/3 + …', BLUE, anchor='start'), p.text(6.3, .22, 'y = 1/x', ORANGE, anchor='start')
    s.save('ser-integral.svg', OUT)

    s = Svg(560, 270, 'Bars and the curve 2x/(x² + 1)²')
    p = Plot(s, (45, 20, 475, 215), (0, 6.6), (0, .6), range(1, 7), (.2, .4))
    f = lambda x: 2 * x / (x * x + 1) ** 2  # noqa: E731
    bars(p, f, range(1, 6), w=1, shift=.5, opacity=.2), p.shade(f, 1, 6.5, ORANGE), p.curve(f, 1, 6.5, ORANGE)
    p.text(2.5, .33, 'area under the curve from 1: ½', ORANGE, anchor='start')
    s.save('ser-ex4.svg', OUT)

    s = Svg(560, 260, 'Smaller than something finite')
    p = Plot(s, (45, 20, 475, 205), (.4, 7.6), (0, 1.1), range(1, 8), (.5, 1), xlab='n')
    bars(p, lambda n: 1 / n ** 2, range(1, 8), GREEN, opacity=.25), bars(p, lambda n: 1 / (n * n + 5 * n), range(1, 8), BLUE, w=.45, opacity=.7)
    p.text(2.6, .55, '1/n²: converges', GREEN, anchor='start'), p.text(2.6, .42, '1/(n² + 5n): fits inside', BLUE, anchor='start')
    s.save('ser-compare.svg', OUT)

    s = Svg(720, 260, 'Two direct comparisons')
    p = Plot(s, (35, 40, 285, 190), (0, 31), (0, 1.9), (10, 20, 30), (1,), xlab='n', name='below a finite one')
    dots(p, lambda n: partial(lambda k: 1 / k ** 2, n), range(1, 31), GREY, 3), dots(p, lambda n: partial(lambda k: 1 / (k * k + 5 * k), n), range(1, 31), GREEN, 3)
    p.text(20, 1.7, '1/n²', GREY), p.text(20, .55, '1/(n² + 5n)', GREEN)
    p = Plot(s, (395, 40, 285, 190), (0, 31), (0, 6), (10, 20, 30), (2, 4), xlab='n', name='above an endless one')
    dots(p, lambda n: partial(lambda k: 1 / k, n, 3), range(3, 31), GREY, 3), dots(p, lambda n: partial(lambda k: ln(k) / k, n, 3), range(3, 31), RED, 3)
    p.text(24, 1.4, '1/n', GREY), p.text(13, 4, 'ln n / n', RED)
    s.save('ser-ex5.svg', OUT)

    seqplot('ser-ex6.svg', 'The ratio of the two terms', lambda n: n * n * (3 * n + 2) / (n ** 3 + 4 * n), 20, (0, 3.9), (1, 2), 3, 'goes to 3', False, xt=(5, 10, 15, 20))

    s = Svg(560, 130, 'What L tells you')
    for x, w, c, t in ((30, 250, GREEN, 'converges'), (280, 250, RED, 'diverges')):
        s.rect(x, 40, w, 40, c, opacity=.25), s.text(x + w / 2, 66, t, size=16, color=c, weight='700')
    s.line(280, 30, 280, 90, ORANGE, 3), s.text(280, 22, 'exactly 1: no answer', size=14, color=ORANGE, weight='700')
    for x, t in ((30, '0'), (280, 'L = 1'), (530, 'bigger →')):
        s.text(x, 108, t, size=14, anchor='middle' if x < 500 else 'end', weight='600')
    s.save('ser-ratio.svg', OUT)

    s = Svg(720, 260, 'Terms that die and terms that come back')
    p = Plot(s, (45, 40, 270, 190), (.4, 8.6), (0, .4), range(1, 9), (.1, .2, .3), xlab='n', name='n/3ⁿ')
    bars(p, lambda n: n / 3 ** n, range(1, 9), GREEN)
    p = Plot(s, (410, 40, 270, 190), (.4, 18.6), (0, .0068), (1, 5, 9, 14, 18), (), xlab='n', name='n!/10ⁿ')
    p.s.text(404, 40 + 190 * (1 - .006 / .0068) + 4, '0.006', size=11.5, anchor='end')
    bars(p, lambda n: min(fact(n) / 10 ** n, .0068), range(1, 19), RED)
    s.save('ser-ex7.svg', OUT)

    s = Svg(520, 260, 'The root')
    p = Plot(s, (50, 20, 435, 205), (0, 31), (0, 1.2), (10, 20, 30), (.2, .4), xlab='n')
    level(p, 1, 'the line at 1', GREY), level(p, 2 / 3, '2/3'), dots(p, lambda n: (2 * n + 1) / (3 * n + 4), range(1, 31))
    s.save('ser-ex8.svg', OUT)

    A = lambda n: partial(lambda k: (-1) ** (k + 1) / k, n)  # noqa: E731
    s = Svg(560, 270, '1 − 1/2 + 1/3 − 1/4 + …')
    p = Plot(s, (45, 20, 470, 215), (0, 16.5), (0, 1.15), (1, 4, 8, 12, 16), (.5, 1), xlab='n')
    for n in range(1, 16):
        p.seg(n, A(n), n + 1, A(n + 1), '#9ca3af', '3 4', 1.4)
    level(p, ln(2)), p.s.text(p.P(16.5, 0)[0], p.P(0, .84)[1], '0.693', size=13, color=RED, anchor='end', weight='700'), dots(p, A, range(1, 17), r=5)
    s.save('ser-alternating.svg', OUT)

    s = Svg(780, 240, 'Three alternating series')
    for left, g, L, name, col in ((25, lambda k: 1 / k, ln(2), '1/n: conditional', ORANGE), (285, lambda k: 1 / k ** 2, math.pi ** 2 / 12, '1/n²: absolute', GREEN),
                                  (545, lambda k: k / (k + 1), None, 'n/(n + 1): diverges', RED)):
        p = Plot(s, (left, 40, 195, 180), (0, 14.5), (-.7, 1.2), xlab=' ', name=name)
        t = lambda n: partial(lambda k: (-1) ** (k + 1) * g(k), n)  # noqa: E731
        if L:
            level(p, L, color=GREY)
        for n in range(1, 14):
            p.seg(n, t(n), n + 1, t(n + 1), '#9ca3af', '3 4', 1.2)
        dots(p, t, range(1, 15), col)
    s.save('ser-ex9.svg', OUT)

    B = lambda n: partial(lambda k: (-1) ** (k + 1) / k ** 2, n)  # noqa: E731
    T = math.pi ** 2 / 12
    s = Svg(560, 270, '1 − 1/4 + 1/9 − …')
    p = Plot(s, (50, 20, 455, 215), (0, 11.4), (.72, 1.02), range(1, 12), (.75, .8, .85, .9, 1), xlab='n')
    band(p, T - .01, T + .01)
    for n in range(1, 11):
        p.seg(n, B(n), n + 1, B(n + 1), '#9ca3af', '3 4', 1.4)
    dots(p, B, range(1, 9), GREY, 5), dots(p, B, range(9, 12), GREEN, 5), p.text(8.7, .88, '9 terms: 0.8280', GREEN), p.text(3.5, .97, 'band: 0.01 each side of 0.8225', GREEN, anchor='start')
    s.save('ser-ex10.svg', OUT)

    s = Svg(560, 270, 'With and without the minus signs')
    p = Plot(s, (45, 20, 470, 215), (0, 25), (0, 4.1), (5, 10, 15, 20, 25), (1, 2, 3), xlab='n')
    dots(p, lambda n: partial(lambda k: 1 / k, n), range(1, 26), RED), dots(p, A, range(1, 26), GREEN)
    p.text(12, 3.6, 'all plus: climbs forever', RED), p.text(14, 1.15, 'plus, minus, plus, minus: settles at 0.693', GREEN)
    s.save('ser-signs.svg', OUT)

    qs = [('Do the terms fail\\nto go to 0?', 'It diverges'), ('Geometric, or 1/n^p?', 'Use its rule'), ('An n! or an r^n?', 'Ratio test'),
          ('The whole term\\nto the power n?', 'Root test'), ('Signs +, −, +, −?', 'Alternating series test'), ('A fraction of\\npowers of n?', 'Comparison or\\nlimit comparison'),
          ('Can you integrate it?', 'Integral test')]
    lines = [f'digraph {{ bgcolor="white"; pad=0.25; rankdir=TB; nodesep=0.5; ranksep=0.28; node [fontname="{FONT}", fontsize=13, shape=box, style="rounded,filled"];',
             f'edge [fontname="{FONT}", fontsize=11];']
    for i, (q, a) in enumerate(qs):
        lines.append(f'q{i} [label="{i + 1}. {q}", fillcolor="#dbeafe", width=2.3]; a{i} [label="{a}", fillcolor="#d1fae5", width=2]; {{rank=same; q{i} -> a{i} [label="  yes  "];}}')
        if i:
            lines.append(f'q{i - 1} -> q{i} [label="  no"];')
    save_dot('\n'.join(lines + ['}']), 'ser-choose.svg', 'Choosing a test', OUT)


def interval(name, title, lo, hi, centre, closed, span, labels=True):
    s = Svg(560, 130, title)
    X = lambda v: 30 + (v - span[0]) / (span[1] - span[0]) * 500  # noqa: E731
    s.line(20, 65, 540, 65, width=1.5)
    for v in range(span[0], span[1] + 1):
        s.line(X(v), 60, X(v), 70), s.text(X(v), 92, str(v).replace('-', '−'), size=13)
    s.line(X(lo), 65, X(hi), 65, BLUE, 7)
    for v, full in ((lo, closed[0]), (hi, closed[1])):
        s.add(f'<circle cx="{X(v):.1f}" cy="65" r="8" fill="{BLUE if full else "#ffffff"}" stroke="{BLUE}" stroke-width="3"/>')
        s.text(X(v), 38, 'converges' if full else 'diverges', size=13, color=GREEN if full else RED, weight='700')
    s.circle(X(centre), 65, 5, ORANGE), s.text(X(centre), 118, f'centre {centre}, R = {hi - centre}'.replace('-', '−'), size=13, color=ORANGE, weight='700')
    s.save(name, OUT)


def poly(c):
    return lambda x: sum(v * x ** k for k, v in enumerate(c))


def fits(name, title, f, polys, box, xt, yt, a=None, b=None, size=(560, 320), place=()):
    s = Svg(*size, title)
    p = Plot(s, (45, 20, size[0] - 85, size[1] - 50), *box, xt, yt)
    for c, col in polys:
        p.curve(poly(c), color=col, width=2)
    p.curve(f, a, b, INK, 3.4)
    for x, y, t, col, anc in place:
        p.text(x, y, t, col, anchor=anc)
    s.save(name, OUT)


def draw_power():
    fits('pow-think.svg', '1/(1 − x) and its series', lambda x: 1 / (1 - x), (([1] * 2, GREEN), ([1] * 3, ORANGE), ([1] * 6, RED)), ((-1.8, 1.8), (-1.5, 6)),
         (-1, 1), (1, 2, 3, 4, 5), None, .9, place=((.62, 5.3, '1/(1 − x)', INK, 'end'), (1.35, 1.75, '2 terms', GREEN, 'start'), (1.32, 3.4, '3 terms', ORANGE, 'start'),
                                                 (1.27, 5.5, '6 terms', RED, 'start'), (-1.15, -1.1, '6 terms', RED, 'start')))
    s = Svg(600, 130, 'The radius of convergence')
    s.rect(20, 45, 140, 40, RED, opacity=.2), s.rect(160, 45, 280, 40, GREEN, opacity=.25), s.rect(440, 45, 140, 40, RED, opacity=.2)
    s.line(20, 65, 580, 65)
    for x, t in ((160, 'a − R'), (300, 'a'), (440, 'a + R')):
        s.line(x, 40, x, 90, width=2), s.text(x, 110, t, size=15, weight='700')
    for x, t, c in ((90, 'diverges', RED), (230, 'converges', GREEN), (370, 'converges', GREEN), (510, 'diverges', RED)):
        s.text(x, 60, t, size=14, color=c, weight='700')
    for x in (160, 440):
        s.text(x, 30, '? test it', size=14, color=ORANGE, weight='700')
    s.save('pow-radius.svg', OUT)

    s = Svg(720, 110, 'Four steps')
    for k, (a, b) in enumerate((('1. Ratio', 'next ÷ this, with bars'), ('2. Limit', 'let n → ∞, call it L'), ('3. Solve L < 1', 'this gives R'), ('4. Two ends', 'test each by itself'))):
        x = 10 + 178 * k
        s.rect(x, 25, 160, 60, STEEL, stroke=BLUE, width=1.5), s.text(x + 80, 50, a, size=15, weight='700'), s.text(x + 80, 71, b, size=12)
        if k:
            s.line(x - 17, 55, x - 5, 55, width=2), s.path(f'M {x - 9} 50 L {x - 2} 55 L {x - 9} 60 Z', INK, fill=INK)
    s.save('pow-steps.svg', OUT)

    interval('pow-ex1.svg', '−1 ≤ x < 1', -1, 1, 0, (True, False), (-3, 3))
    totals('pow-ex2.svg', 'The series for x = 3', lambda n: 3 ** n / fact(n), 11, (0, 23), (5, 10, 15), E ** 3, '20.09', start=0)
    s = Svg(520, 260, 'n! × 0.1ⁿ')
    p = Plot(s, (50, 20, 435, 205), (0, 27.6), (0, 1.15), ((1, '0'), (6, '5'), (11, '10'), (16, '15'), (21, '20'), (26, '25')), (.5, 1), xlab='n')
    bars(p, lambda n: min(fact(n - 1) / 10 ** (n - 1), 1.15), range(1, 28), RED), p.text(24.3, .8, 'off the page!', RED, anchor='end')
    s.save('pow-ex3.svg', OUT)
    interval('pow-ex4.svg', '−1 ≤ x < 5', -1, 5, 2, (True, False), (-3, 7))
    interval('pow-ex5.svg', '−3 < x < 3', -3, 3, 0, (False, False), (-5, 5))

    s = Svg(700, 330, 'New series from an old one')
    s.rect(240, 135, 220, 60, '#fef3c7', stroke=ORANGE, width=2), s.text(350, 160, '1/(1 − x)', size=16, weight='700'), s.text(350, 182, '1 + x + x² + x³ + …', size=14)
    for x, y, t, a, b in ((15, 20, 'put −x for x', '1/(1 + x)', '1 − x + x² − x³ + …'), (465, 20, 'differentiate', '1/(1 − x)²', '1 + 2x + 3x² + …'),
                          (15, 250, 'put −x² for x', '1/(1 + x²)', '1 − x² + x⁴ − …'), (465, 250, 'integrate', '−ln(1 − x)', 'x + x²/2 + x³/3 + …')):
        s.rect(x, y, 220, 60, STEEL, stroke=BLUE, width=1.5), s.text(x + 110, y + 25, a, size=15, weight='700'), s.text(x + 110, y + 47, b, size=13.5)
        x1, x2, y1, y2 = (290 if x < 100 else 410), (180 if x < 100 else 520), (135 if y < 100 else 195), (82 if y < 100 else 248)
        s.line(x1, y1, x2, y2, ORANGE, 2.4), s.circle(x2, y2, 4, ORANGE)
        s.text((x1 + x2) / 2 + (-12 if x < 100 else 12), (y1 + y2) / 2 + (12 if y < 100 else -4), t, size=13, color=ORANGE, anchor='end' if x < 100 else 'start', weight='700')
    s.save('pow-ops.svg', OUT)

    s = Svg(760, 230, 'Adding coefficients')
    for left, f, name, col in ((25, lambda n: 1, '1/(1 − x)', BLUE), (280, lambda n: (-1) ** n, '1/(1 + x)', ORANGE), (535, lambda n: 1 + (-1) ** n, 'the sum', GREEN)):
        p = Plot(s, (left, 40, 195, 165), (0, 6.6), (-1.3, 2.3), (), (-1, 1, 2), xlab=' ', name=name)
        bars(p, f, range(6), col, shift=1)
        for n in range(6):
            s.text(p.P(n + 1, 0)[0], 222, ('1', 'x', 'x²', 'x³', 'x⁴', 'x⁵')[n], size=13)
    s.save('pow-ex6.svg', OUT)

    fits('pow-ex7.svg', '1/(4 + x) and four terms', lambda x: 1 / (4 + x), (([1 / 4, -1 / 16, 1 / 64, -1 / 256], ORANGE),), ((-3.9, 5.5), (0, 1)), (-3, -2, -1, 1, 2, 3, 4, 5),
         (.25, .5, .75), -3.05, None, (560, 280), ((-2.55, .85, '1/(4 + x)', INK, 'start'), (-3.85, .35, 'four terms', ORANGE, 'start')))

    s = Svg(430, 330, 'Multiplying two series')
    cols, top, side = ('#dbeafe', '#fef3c7', '#d1fae5', '#fee2e2'), ('1', 'x', 'x²', 'x³'), ('1', '2x', '4x²', '8x³')
    for i in range(4):
        s.text(125 + 80 * i, 30, top[i], size=16, weight='700'), s.text(50, 82 + 68 * i, side[i], size=16, weight='700')
        for j in range(4):
            k, c = i + j, 2 ** j
            t = (str(c) if c > 1 or k == 0 else '') + ('', 'x', 'x²', 'x³', 'x⁴', 'x⁵', 'x⁶')[k]
            s.rect(87 + 80 * i, 45 + 68 * j, 76, 62, cols[k] if k < 4 else '#f3f4f6', stroke='#9ca3af'), s.text(125 + 80 * i, 82 + 68 * j, t, size=16, color=INK if k < 4 else '#9ca3af')
    s.save('pow-ex8.svg', OUT)

    s = Svg(520, 270, 'Fibonacci numbers')
    p = Plot(s, (40, 20, 440, 215), (0, 6.6), (0, 9.4), (), (2, 4, 6, 8), xlab=' ')
    fib = [1, 1, 2, 3, 5, 8]
    bars(p, lambda n: fib[n], range(6), shift=1)
    for n in range(6):
        p.text(n + 1, fib[n] + .25, fib[n], BLUE, 16), s.text(p.P(n + 1, 0)[0], 254, ('1', 'x', 'x²', 'x³', 'x⁴', 'x⁵')[n], size=13)
    for n in range(2, 6):
        x, y = p.P(n + 1, fib[n] + 1)
        s.text(x - 14, y - 4, f'{fib[n - 2]} + {fib[n - 1]} =', size=13, color=ORANGE, weight='700')
    s.save('pow-ex9.svg', OUT)

    totals('pow-ex10.svg', '1/2 + 2/4 + 3/8 + …', lambda n: n / 2 ** n, 10, (0, 2.4), (.5, 1, 1.5), 2, 'total 2')
    fits('pow-ex11.svg', 'ln(1 + x) and its series', lambda x: ln(1 + x), (([0, 1], GREEN), ([0, 1, -.5], ORANGE), ([0, 1, -.5, 1 / 3, -.25], RED)), ((-1, 2), (-2.5, 1.8)),
         (-.5, .5, 1, 1.5), (-2, -1, 1), -.95, None, place=((1.38, 1.6, '1 term', GREEN, 'end'), (1.98, .25, '2 terms', ORANGE, 'end'), (1.5, -1.3, '4 terms', RED, 'end'), (1.98, 1.2, 'ln(1 + x)', INK, 'end')))
    s = Svg(460, 260, 'Area under 1/(1 + x⁴)')
    p = Plot(s, (45, 20, 370, 205), (0, 1.1), (0, 1.2), (.25, .5, .75, 1), (.5, 1))
    f = lambda x: 1 / (1 + x ** 4)  # noqa: E731
    p.shade(f, 0, .5), p.curve(f, 0, 1.1), p.text(.25, .5, 'area 0.494', BLUE, 14)
    s.save('pow-ex12.svg', OUT)


if __name__ == '__main__':
    check()
    draw_sequences()
    draw_series()
    draw_power()
    print('sequences and series: all numbers check')
