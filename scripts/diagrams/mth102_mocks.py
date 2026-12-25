"""Check every number and mark in the three MTH 102 mock exams, then draw their pictures.

    python3 scripts/diagrams/mth102_mocks.py

Run from the vault root. Papers: unilag-ccmas-systems-engineering/100l/mth-102-mock-exam-1.md to -3.md. Limits, slopes
and areas are worked out numerically here, then the printed answer is looked for in the solution.
Output: mathematics/images/mth102-*.svg.
"""
import math
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from calculus_100 import (BLUE, E, GREEN, GREY, INK, ORANGE, OUT, PI, RED, Plot, antiderivative, area, cos, d1, exp,  # noqa: E402
                          inflection, ln, near, sin, sqrt, tan, turning)
from svgkit import Svg  # noqa: E402

FOUND = 0
TOPICS = ('02-limit-of-function', '04-continuity', '06-defining-derivative', '07-derivative-rules', '08-applications',
          '10-curve-sketching', '01-integration-by-parts', '04-change-of-variables', '06-reduction-formulae',
          '03-calculus-2/03-applications', '01-riemann-sums', '02-quadrature-rules-1')


def paper(n):
    t = open(f'unilag-ccmas-systems-engineering/100l/mth-102-mock-exam-{n}.md').read()
    out, totals = {}, {}
    for q, body in re.findall(r'^## Question (\d)\n(.*?)(?=^## )', t, re.M | re.S):
        for p in re.split(r'^### ', body, flags=re.M)[1:]:
            out[q + p[1]] = p
            m = int(re.search(r'marks="(\d+)"', p).group(1))
            asked, solved = p.split('<details>')
            assert f'({m} marks)' in asked, (n, q, p[:30])
            got = sum(int(v) for v in re.findall(r'\((\d+) marks?\)', solved))
            assert got == m, (n, q, p[:30], 'adds to', got, 'not', m)
            totals[q] = totals.get(q, 0) + m
    assert totals == {str(q): 15 for q in range(1, 7)}, (n, totals)
    for topic in TOPICS:
        assert topic in t, (n, topic)
    return out


def has(p, *texts):
    """Each answer must be printed in bold in the solution."""
    global FOUND
    clean = lambda x: re.sub(r'\\(?:mathbf|boldsymbol|text|d?frac)|[{}*$\s]', '', x.replace('}{', '/'))  # noqa: E731
    bold = '|'.join(clean(l) for l in p.split('<details>')[1].split('\n') if 'mathbf' in l or 'boldsymbol' in l or '**' in l)
    for x in texts:
        assert clean(x) in bold, (p[:40], x)
        FOUND += 1


def lim(f, a, v):
    """a = None means x going to infinity."""
    for x in ((1e7, 1e8) if a is None else (a - 1e-5, a + 1e-5)):
        near(f(x), v, 1e-3)


def slope(f, g, xs=(0.4, 0.9, 1.4)):
    for x in xs:
        near(d1(f, x), g(x), 1e-4)


def rules(ys, h):
    t = h / 2 * (ys[0] + ys[-1] + 2 * sum(ys[1:-1]))
    return t, h / 3 * (ys[0] + ys[-1] + 4 * sum(ys[1:-1:2]) + 2 * sum(ys[2:-1:2]))


def mock1():
    p = paper(1)
    lim(lambda x: (x * x - 9) / (x - 3), 3, 6), lim(lambda x: (sqrt(x + 9) - 3) / x, 0, 1 / 6)
    lim(lambda x: (3 * x * x + 1) / (x * x - 2 * x), None, 3)
    has(p['1a'], '6', r'\frac16', '3'), has(p['1b'], '3'), has(p['1c'], '2x + 3')
    assert 2 * 3 + 1 == 2 ** 2 + 3 == 7
    slope(lambda x: x * x + 3 * x, lambda x: 2 * x + 3)
    slope(lambda x: x ** 3 * sin(x), lambda x: 3 * x * x * sin(x) + x ** 3 * cos(x))
    slope(lambda x: 2 * x / (x * x + 1), lambda x: (2 - 2 * x * x) / (x * x + 1) ** 2)
    slope(lambda x: ln(3 * x * x + 1), lambda x: 6 * x / (3 * x * x + 1))
    f = lambda x: x ** 3 - 2 * x  # noqa: E731
    near(d1(f, 2), 10), near(f(2), 10 * 2 - 16)
    has(p['2b'], '10x - 16')
    v = lambda t: 3 * t * t - 12 * t + 9  # noqa: E731
    slope(lambda t: t ** 3 - 6 * t * t + 9 * t, v)
    assert v(1) == v(3) == 0
    near(d1(v, 1), -6), near(d1(v, 3), 6)
    has(p['2c'], '1', '3', '-6', '6')
    turning(lambda x: x * (12 - 2 * x) ** 2, 2, 128, 'max'), has(p['3a'], '2', '128')
    near(2 * PI * 4 * .5, 12.57, 1e-3), has(p['3b'], '12.57')
    c = lambda x: x ** 3 - 6 * x * x + 9 * x  # noqa: E731
    turning(c, 1, 4, 'max'), turning(c, 3, 0, 'min'), inflection(c, 2, 2)
    has(p['4a'], '(1, 4)', '(3, 0)', '(2, 2)')
    r = lambda x: (2 * x + 1) / (x - 3)  # noqa: E731
    lim(r, None, 2), near(r(-.5), 0), near(r(0), -1 / 3), has(p['4b'], 'x = 3', 'y = 2')
    near(area(lambda x: 3 * x * x - 4 * x + 5, 0, 2), 10), has(p['5a'], '10')
    near(area(lambda x: x * (x * x + 1) ** 3, 0, 1), 15 / 8), has(p['5b'], r'\frac{15}{8}')
    antiderivative(lambda x: x * exp(2 * x) / 2 - exp(2 * x) / 4, lambda x: x * exp(2 * x))
    antiderivative(lambda x: ln(abs(x - 1)) - ln(abs(x + 4)), lambda x: 5 / ((x - 1) * (x + 4)), (.3, 2, 3))
    near(area(lambda x: x * x * exp(x), 0, 1), E - 2), has(p['6a'], 'e - 2')
    near(area(lambda x: 2 * x - x * x, 0, 2), 4 / 3), near(PI * area(lambda x: x, 0, 4), 8 * PI)
    has(p['6b'], r'\frac43', r'8\pi')
    t, s = rules([1 / (1 + x) for x in range(5)], 1)
    has(p['6c'], f'{t:.4f}', f'{s:.4f}')
    assert (f'{ln(5):.4f}', round(s - ln(5), 3), round(t - ln(5), 3)) == ('1.6094', 0.013, 0.074)


def mock2():
    p = paper(2)
    lim(lambda x: (x * x + x - 6) / (x - 2), 2, 5), lim(lambda x: (1 / (x + 2) - .5) / x, 0, -.25)
    has(p['1a'], '5', r'-\dfrac14'), lim(lambda x: (x * x - 16) / (x - 4), 4, 8), has(p['1b'], '8')
    slope(lambda x: 1 / x, lambda x: -1 / x ** 2), has(p['2a'], r'-\frac{1}{x^2}')
    slope(lambda x: (x * x + 5) ** 6, lambda x: 12 * x * (x * x + 5) ** 5)
    slope(lambda x: exp(2 * x) * cos(x), lambda x: exp(2 * x) * (2 * cos(x) - sin(x)))
    slope(lambda x: ln(x) / x, lambda x: (1 - ln(x)) / x ** 2)
    near(d1(lambda x: x * x - 6 * x + 1, 5), 4), has(p['2c'], '(5, -4)')
    f = lambda x: 2 * x ** 3 - 3 * x * x - 12 * x + 5  # noqa: E731
    turning(f, 2, -15, 'min'), turning(f, -1, 12, 'max'), has(p['3a'], '(2, -15)', '(-1, 12)')
    assert (f(-2), f(4)) == (1, 37)
    has(p['3b'], '37', '-15')
    turning(lambda x: x * (100 - x), 50, 2500, 'max'), has(p['3c'], '50', '2500')
    q = lambda x: x ** 4 - 2 * x * x  # noqa: E731
    turning(q, 0, 0, 'max'), turning(q, 1, -1, 'min'), turning(q, -1, -1, 'min'), near(q(sqrt(2)) + 1, 1)
    r = lambda x: (x - 1) / (x + 2)  # noqa: E731
    lim(r, None, 1), slope(r, lambda x: 3 / (x + 2) ** 2), near(r(0), -.5), has(p['4b'], 'x = -2', 'y = 1')
    near(area(lambda x: ln(x) / x, 1, E), .5), has(p['5a'], r'\frac12')
    near(area(lambda x: x * sin(x), 0, PI), PI), has(p['5b'], r'\pi')
    near(area(lambda x: sin(x) ** 4, 0, PI / 2), 3 * PI / 16), near(area(lambda x: sin(x) ** 7, 0, PI / 2), 16 / 35)
    has(p['5c'], r'\frac{3\pi}{16}', r'\frac{16}{35}')
    antiderivative(lambda x: 2 * ln(abs(x - 3)) - ln(abs(x + 2)), lambda x: (x + 7) / (x * x - x - 6), (.3, 1, 4))
    near(area(lambda x: 4 - x * x, -2, 2), 32 / 3), has(p['6a'], r'\frac{32}{3}')
    near(PI * area(lambda x: (.75 * x) ** 2, 0, 4), 12 * PI), has(p['6b'], r'12\pi')
    t, s = rules([0, 8, 14, 16, 10], 10)
    has(p['6c'], f'{t:.0f}', f'{s:.1f}')


def mock3():
    p = paper(3)
    lim(lambda x: (x ** 3 - 8) / (x - 2), 2, 12), lim(lambda x: (sqrt(x) - 2) / (x - 4), 4, .25)
    lim(lambda x: (5 * x - 1) / (2 * x + 3), None, 2.5), has(p['1a'], '12', r'\frac14', r'\frac52'), has(p['1b'], '3')
    slope(lambda x: x ** 3, lambda x: 3 * x * x), has(p['1c'], '3x^2')
    slope(lambda x: x * x * exp(3 * x), lambda x: x * exp(3 * x) * (2 + 3 * x))
    slope(lambda x: sqrt(x * x + 9), lambda x: x / sqrt(x * x + 9))
    slope(lambda x: (3 * x + 1) / (x - 2), lambda x: -7 / (x - 2) ** 2)
    V = lambda t: 2 * t * t - 40 * t + 200  # noqa: E731
    assert ((V(5) - V(0)) / 5, V(10)) == (-30, 0)
    near(d1(V, 5), -20), has(p['2b'], '-30', '-20', '10')
    turning(lambda r: 2 * PI * r * r + 108 * PI / r, 3, 54 * PI, 'min')
    assert f'{54 * PI:.1f}' == '169.6'
    has(p['3a'], '3', '6', r'54\pi')
    near(d1(lambda t: sqrt(169 - (5 + 1.2 * t) ** 2), 0), -.5), has(p['3b'], '-0.5')
    s = lambda x: x + 9 / x  # noqa: E731
    turning(s, 3, 6, 'min'), turning(s, -3, -6, 'max'), has(p['4a'], '(3, 6)', '(-3, -6)', 'x = 0', 'y = x')
    inflection(lambda x: x ** 3 - 3 * x * x, 1, -2), has(p['4b'], '(1, -2)')
    near(area(lambda x: x * sqrt(x * x + 9), 0, 4), 98 / 3), has(p['5a'], r'\frac{98}{3}')
    near(area(ln, 1, E), 1), has(p['5b'], '1')
    near(area(lambda x: sqrt(9 - x * x), 0, 3), 9 * PI / 4), has(p['5c'], r'\frac{9\pi}{4}')
    near(area(tan, 0, PI / 4), ln(2) / 2), near(area(lambda x: tan(x) ** 3, 0, PI / 4), .5 - ln(2) / 2)
    has(p['6a'], f'{.5 - ln(2) / 2:.4f}')
    g = lambda x: x * x - 2 * x  # noqa: E731
    near(1 + area(g, 0, 3), 1), near(area(lambda x: abs(g(x)), 0, 3), 8 / 3), has(p['6b'], r'\dfrac83', '0')
    exact = [exp(-(k / 4) ** 2) for k in range(5)]
    ys = [1, .9394, .7788, .5698, .3679]
    assert [round(y, 4) for y in exact] == ys
    t, s = rules(ys, .25)
    assert [f'{v:.4f}' for v in rules(exact, .25)] == [f'{t:.4f}', f'{s:.4f}']
    has(p['6c'], f'{t:.4f}', f'{s:.4f}')
    assert f'{area(lambda x: exp(-x * x), 0, 1):.4f}' == '0.7468'


# ------------------------------------------------------------------ pictures
def draw():
    s = Svg(420, 300, 'The two pieces meet at (2, 7)')
    p = Plot(s, (35, 20, 345, 250), (0, 3.4), (0, 13), (1, 2, 3), (4, 8, 12))
    p.curve(lambda x: 3 * x + 1, 0, 2), p.curve(lambda x: x * x + 3, 2, 3.2, GREEN)
    p.dot(2, 7, '(2, 7)', dx=12, dy=8), p.text(.75, 5, 'y = 3x + 1', BLUE), p.text(2.45, 11, 'y = x² + 3', GREEN)
    s.save('mth102-m1-join.svg', OUT)

    s = Svg(330, 300, 'Cutting x by x squares from a 12 cm sheet')
    s.rect(50, 40, 220, 220, '#dbeafe', stroke=INK, width=1.8)
    for x in (50, 230):
        for y in (40, 220):
            s.rect(x, y, 40, 40, '#fecaca', stroke=RED, width=1.4)
            s.text(x + 20, y + 25, 'x', size=14, color=RED, weight='700')
    s.rect(90, 80, 140, 140, 'none', stroke=GREY, width=1.3)
    s.text(160, 145, 'base', size=15, weight='700')
    s.text(160, 210, '12 − 2x', size=14, weight='700', color=BLUE)
    s.text(160, 285, '12 cm', size=14, weight='700')
    s.save('mth102-m1-box.svg', OUT)

    s = Svg(460, 330, 'y = x³ − 6x² + 9x')
    p = Plot(s, (30, 20, 390, 285), (-.8, 4.6), (-2.5, 6.5), (1, 2, 3, 4), (2, 4, 6))
    p.curve(lambda x: x ** 3 - 6 * x * x + 9 * x)
    p.dot(0, 0, '(0, 0)', GREEN, dx=9, dy=20), p.dot(1, 4, 'maximum (1, 4)', dx=0, dy=-13, anchor='middle')
    p.dot(2, 2, 'inflection (2, 2)', RED), p.dot(3, 0, 'minimum (3, 0)', dx=0, dy=34, anchor='middle')
    s.save('mth102-m1-cubic.svg', OUT)

    s = Svg(360, 300, 'Between y = 2x and y = x²')
    p = Plot(s, (35, 20, 285, 250), (0, 2.6), (0, 5), (1, 2), (2, 4))
    pts = [(2 * k / 100, (2 * k / 100) ** 2) for k in range(101)]
    s.add('<path d="M ' + ' L '.join('%.1f %.1f' % p.P(*q) for q in pts) + f' Z" fill="{BLUE}" fill-opacity="0.3"/>')
    p.curve(lambda x: 2 * x, color=GREEN), p.curve(lambda x: x * x)
    p.dot(2, 4, '(2, 4)', dx=10, dy=14), p.dot(0, 0), p.text(1.0, 2.7, 'y = 2x', GREEN), p.text(1.72, 1.7, 'y = x²', BLUE)
    s.save('mth102-m1-area.svg', OUT)

    s = Svg(640, 260, 'A hole, and a curve that shoots up')
    p = Plot(s, (30, 35, 260, 195), (0, 6.5), (0, 11), (2, 4, 6), (4, 8), name='(x² − 16)/(x − 4)')
    p.curve(lambda x: x + 4)
    s.circle(*p.P(4, 8), 5.5, '#ffffff', RED)
    p.text(4.3, 6.4, 'hole at (4, 8)', RED, anchor='start')
    p = Plot(s, (355, 35, 250, 195), (0, 4.4), (0, 11), (1, 2, 3, 4), (4, 8), name='1/(x − 2)²')
    p.seg(2, 0, 2, 11, RED), p.curve(lambda x: 1 / (x - 2) ** 2 if abs(x - 2) > .01 else 99)
    s.save('mth102-m2-breaks.svg', OUT)

    s = Svg(460, 310, 'y = x⁴ − 2x²')
    p = Plot(s, (25, 20, 400, 265), (-2, 2), (-1.8, 3), (-1, 1), (1, 2))
    p.curve(lambda x: x ** 4 - 2 * x * x)
    p.dot(0, 0, 'maximum (0, 0)', dx=0, dy=-13, anchor='middle')
    for x, l in ((-1, '(−1, −1)'), (1, '(1, −1)')):
        p.dot(x, -1, 'minimum ' + l, dx=0, dy=22, anchor='middle')
    p.dot(-sqrt(2), 0, '−1.41', GREEN, dx=-9, anchor='end'), p.dot(sqrt(2), 0, '1.41', GREEN)
    s.save('mth102-m2-quartic.svg', OUT)

    s = Svg(500, 370, 'y = (x − 1)/(x + 2)')
    p = Plot(s, (25, 20, 440, 330), (-9, 6), (-6, 8), (-8, -6, -4, 4), (-4, 4, 6))
    p.seg(-2, -6, -2, 8, RED), p.seg(-9, 1, 6, 1, RED)
    p.curve(lambda x: (x - 1) / (x + 2) if abs(x + 2) > .01 else 99)
    p.dot(1, 0, '(1, 0)', GREEN, dx=6, dy=20), p.dot(0, -.5, '(0, −½)', GREEN, dx=9, dy=26)
    p.text(-1.8, 7.2, 'x = −2', RED, anchor='start'), p.text(5.8, 1.35, 'y = 1', RED, anchor='end')
    s.save('mth102-m2-fraction.svg', OUT)

    s = Svg(440, 290, 'A line spun into a cone')
    p = Plot(s, (30, 20, 360, 250), (0, 5), (-3.6, 3.6), (1, 2, 3, 4), (3,))
    a, b, c = p.P(0, 0), p.P(4, 3), p.P(4, -3)
    s.path(f'M {a[0]} {a[1]} L {b[0]} {b[1]} L {c[0]} {c[1]} Z', 'none', fill='#dbeafe')
    s.add(f'<ellipse cx="{b[0]}" cy="{a[1]}" rx="22" ry="{a[1] - b[1]}" fill="#bfdbfe" stroke="{BLUE}" stroke-width="1.8"/>')
    p.curve(lambda x: .75 * x, 0, 4), p.seg(0, 0, 4, -3, BLUE)
    p.seg(0, 0, 4, 0, INK, None), p.seg(4, 0, 4, 3, ORANGE, None, 2.6)
    p.text(4.08, 1.4, '3', ORANGE, 15, 'start'), p.text(1.7, 2.0, 'y = ¾x', BLUE)
    s.save('mth102-m2-cone.svg', OUT)

    s = Svg(400, 270, 'Two lines that meet at (1, 3)')
    p = Plot(s, (35, 20, 325, 220), (-1.5, 4.4), (0, 4), (-1, 1, 2, 3, 4), (1, 2, 3))
    p.curve(lambda x: x + 2, None, 1), p.curve(lambda x: 4 - x, 1, 4, GREEN)
    p.dot(1, 3, '(1, 3)', dx=10, dy=-6), p.text(-.95, 2, 'y = x + 2', BLUE), p.text(3.3, 1.8, 'y = 4 − x', GREEN)
    s.save('mth102-m3-roof.svg', OUT)

    s = Svg(560, 270, 'A tin, and the metal it is made from')
    s.path('M 40 60 L 40 200 A 60 18 0 0 0 160 200 L 160 60', BLUE, width=2, fill='#dbeafe')
    s.add(f'<ellipse cx="100" cy="60" rx="60" ry="18" fill="#bfdbfe" stroke="{BLUE}" stroke-width="2"/>')
    s.line(100, 60, 160, 60, color=ORANGE, width=2.4)
    s.text(130, 54, 'r', size=15, color=ORANGE, weight='700')
    s.text(172, 136, 'h', size=15, weight='700', anchor='start')
    s.text(215, 140, '→', size=24)
    s.circle(330, 45, 34, '#bfdbfe', BLUE)
    s.circle(330, 225, 34, '#bfdbfe', BLUE)
    s.rect(262, 82, 214, 106, '#dbeafe', stroke=BLUE, width=2)
    s.text(369, 140, '2πr × h', size=15, weight='700')
    s.text(330, 50, 'πr²', size=14, weight='700')
    s.text(330, 230, 'πr²', size=14, weight='700')
    s.text(486, 140, 'h', size=15, weight='700', anchor='start')
    s.text(440, 206, '2πr', size=14, weight='700')
    s.save('mth102-m3-tin.svg', OUT)

    s = Svg(480, 420, 'y = x + 9/x')
    p = Plot(s, (25, 25, 420, 375), (-11, 11), (-15, 15), (-9, -6, -3, 3, 6, 9), (-12, -6, 6, 12))
    p.seg(-11, -11, 11, 11, RED), p.curve(lambda x: x + 9 / x if abs(x) > .01 else 99)
    p.dot(3, 6, 'minimum (3, 6)', dx=16, dy=-54, anchor='middle'), p.dot(-3, -6, 'maximum (−3, −6)', dx=-16, dy=62, anchor='middle')
    p.text(8.4, 6.2, 'y = x', RED, anchor='start')
    s.save('mth102-m3-slant.svg', OUT)

    s = Svg(400, 290, 'Area below and above the axis')
    g = lambda x: x * x - 2 * x  # noqa: E731
    p = Plot(s, (30, 20, 330, 245), (-.5, 3.5), (-1.6, 4), (1, 2, 3), (2,))
    p.shade(g, 0, 2, RED), p.shade(g, 2, 3, GREEN), p.curve(g)
    p.text(1, -.5, '4/3 below', RED), p.text(2.15, 1.2, '4/3 above', GREEN, anchor='end')
    s.save('mth102-m3-updown.svg', OUT)


if __name__ == '__main__':
    mock1()
    mock2()
    mock3()
    draw()
    print(f'MTH 102 mocks: marks add up, {FOUND} answers found, every topic in every paper')
