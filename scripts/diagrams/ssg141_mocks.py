"""Check every number and mark in the three SSG 141 mock exams, then draw their pictures.

    python3 scripts/diagrams/ssg141_mocks.py

Run from the vault root. Papers: old-unilag-systems-engineering/100l/ssg-141-mock-exam-1.md to -3.md. Every answer is
worked out here on its own, then looked for in the solution. Output: mathematics/images/ssg141-*.svg.
"""
import math
import os
import re
import sys
from fractions import Fraction as F

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from calculus_100 import (BLUE, E, GREEN, INK, ORANGE, OUT, PI, RED, Plot, antiderivative, area, cos, d1, exp, ln,  # noqa: E402
                          near, sin, sqrt)
from inequalities import Graph, lines  # noqa: E402
from integrals_100 import STEEL, centroid, dash, dim, disc, mean, second_moment  # noqa: E402
from mth102_mocks import rules  # noqa: E402
from svgkit import Svg  # noqa: E402

FOUND = 0
TOPICS = ('01-inequalities-in-one', '02-systems-of-ineq', '05-induction', '01-matrices-and-det', '01-gaussian', '01-integration-by-parts',
          '02-partial-fractions', '03-calculus-2/03-applications', '04-change-of-variables', '05-improper', '06-reduction',
          '07-mean-value', '01-riemann', '02-quadrature', '03-the-geometry', 'statics/07')


def paper(n, course='ssg-141', topics=TOPICS, guide='old-unilag'):
    t = open(f'{guide}-systems-engineering/100l/{course}-mock-exam-{n}.md').read()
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
    for topic in topics:
        assert topic in t, (n, topic)
    return out


def has(p, *texts):
    """Each answer must be printed in the solution, on a line that has something in bold or ends a matrix working."""
    global FOUND
    clean = lambda x: re.sub(r'\\(?:mathbf|boldsymbol|text|d?frac)|\\,|\\;|[{}*$\s]', '', x.replace('}{', '/').replace(r'{,}', ','))  # noqa: E731
    sol = '|'.join(clean(l) for l in p.split('<details>')[1].split('\n') if re.search(r'mathbf|boldsymbol|\*\*|pmatrix', l))
    for x in texts:
        x = clean(str(x))
        pat = (r'(?<![\d.])' if x[0].isdigit() else '') + re.escape(x) + (r'(?![\d.]\d)' if x[-1].isdigit() else '')
        assert re.search(pat, sol), (p[:40], x)
        FOUND += 1


def solve(A, b):
    """Row reduction in exact fractions; one solution only."""
    M = [[F(v) for v in r] + [F(c)] for r, c in zip(A, b)]
    n = len(M)
    for i in range(n):
        k = next(k for k in range(i, n) if M[k][i])
        M[i], M[k] = M[k], M[i]
        M[i] = [v / M[i][i] for v in M[i]]
        for r in range(n):
            if r != i:
                M[r] = [v - M[r][i] * w for v, w in zip(M[r], M[i])]
    return [r[-1] for r in M]


def mul(A, B):
    return [[sum(x * y for x, y in zip(r, c)) for c in zip(*B)] for r in A]


def det(A):
    return A[0][0] if len(A) == 1 else sum((-1) ** j * A[0][j] * det([r[:j] + r[j + 1:] for r in A[1:]]) for j in range(len(A)))


def corners(cons):
    """cons: (a, b, c) means ax + by <= c."""
    out = set()
    for i, (a, b, c) in enumerate(cons):
        for d, e, f in cons[i + 1:]:
            D = a * e - b * d
            if D:
                x, y = F(c * e - b * f, D), F(a * f - c * d, D)
                if all(p * x + q * y <= r for p, q, r in cons):
                    out.add((x, y))
    return out


LP1 = [(2, 1, 10), (1, 1, 6), (-1, 0, 0), (0, -1, 0)]
LP2 = [(-2, -1, -8), (-1, -3, -9), (-1, 0, 0), (0, -1, 0)]
LP3 = [(1, 0, 4), (0, 1, 5), (1, 2, 12), (-1, 0, 0), (0, -1, 0)]


def mock1():
    p = paper(1)
    assert [x for x in range(-9, 10) if 2 * x + 1 > 5 and 3 * x - 4 <= 11] == [3, 4, 5]
    has(p['1a'], r'2 < x \le 5')
    c = corners(LP1)
    assert c == {(0, 0), (5, 0), (4, 2), (0, 6)}
    assert max((500 * x + 400 * y, x, y) for x, y in c) == (2800, 4, 2)
    has(p['1b'], '2800')
    assert all(sum(2 * k - 1 for k in range(1, n + 1)) == n * n for n in range(1, 60))
    assert solve([[3, 1], [5, 2]], [9, 16]) == [2, 3] and det([[3, 1], [5, 2]]) == 1
    has(p['2b'], 'x = 2', 'y = 3')
    assert mul([[10, 5], [8, 12]], [[1200], [700]]) == [[15500], [18000]]
    has(p['2c'], '15,500', '18,000')
    assert solve([[1, 1, 1], [2, 3, 1], [1, 2, 3]], [6, 11, 14]) == [1, 2, 3]
    has(p['3a'], 'z = 3', 'y = 2', 'x = 1')
    near(area(lambda x: 6 * x * x - 2 * x, 1, 2), 11), has(p['3b'], '11', 'x^3 + 1')
    antiderivative(lambda x: ln(abs(x - 1)) + 2 * ln(x + 3), lambda x: (3 * x + 1) / ((x - 1) * (x + 3)), (.3, 2, 5))
    has(p['4a'], r'\ln|x - 1| + 2\ln|x + 3|')
    near(area(lambda x: 3 * x * x * sqrt(x ** 3 + 1), 0, 2), 52 / 3), has(p['4b'], r'\frac{52}{3}')
    near(area(lambda u: exp(-2 * u), 0, 40, 100000), .5), has(p['4c'], r'\frac12', 'diverges')
    near(area(lambda x: x + 2 - x * x, -1, 2), 4.5), has(p['5a'], r'\frac92')
    near(area(lambda x: sqrt(1 + x), 0, 3), 14 / 3), has(p['5b'], r'\frac{14}{3}')
    near(area(lambda x: cos(x) ** 5, 0, PI / 2), 8 / 15), near(area(lambda x: sin(x) ** 6, 0, PI / 2), 5 * PI / 32)
    has(p['5c'], r'\frac{8}{15}', r'\frac{5\pi}{32}')
    near(mean(lambda x: 3 * x * x, 0, 2), 4), has(p['5d'], '4', f'{sqrt(4 / 3):.3f}')
    ys = [1, 1.0607, 1.4142, 2.0917, 3]
    assert ys == [round(sqrt(1 + (k / 2) ** 3), 4) for k in range(5)]
    has(p['6a'], *[f'{v:.3f}' for v in rules(ys, .5)])
    Ic, Ib, side = second_moment([(60, 0, 120)], 60), second_moment([(60, 0, 120)], 0), second_moment([(120, 0, 60)], 30)
    near(Ic, 8640000), near(Ib, 34560000), near(Ic / side, 4)
    has(p['6b'], '8640000', '34560000', f'{sqrt(Ic / 7200):.1f}', '4 times')


def mock2():
    p = paper(2)
    ok = [x / 10 for x in range(-50, 90) if (x / 10) ** 2 - x / 2 + 4 < -1e-9 and 2 * x / 10 - 1 >= 3]
    assert (min(ok), max(ok)) == (2, 3.9)
    has(p['1a'], r'2 \le x < 4')
    c = corners(LP2)
    assert c == {(0, 8), (3, 2), (9, 0)} and min((200 * x + 300 * y, x, y) for x, y in c) == (1200, 3, 2)
    has(p['1b'], '1200')
    assert all((6 ** n - 1) % 5 == 0 for n in range(1, 50))
    has(p['2b'], det([[2, 1, 3], [0, 4, 1], [5, 2, 1]]))
    assert [k for k in range(-20, 21) if det([[k, 3], [12, k]]) == 0] == [-6, 6]
    has(p['2c'], '6', '-6')
    for t in range(-5, 6):
        x, y, z = -1 + t, 4 - 2 * t, t
        assert (x + y + z, x + 2 * y + 3 * z, 2 * x + 3 * y + 4 * z) == (3, 7, 10)
    has(p['3a'], '10', '(-1 + t, 4 - 2t, t)')
    assert solve([[3, 2], [1, 4]], [8000, 6000]) == [2000, 1000]
    has(p['3b'], '2,000', '1,000')
    near(d1(lambda x: area(exp, 0, x * x, 3000), .8), 1.6 * exp(.64)), has(p['4a'], r'\sqrt{1 + x^2}', '2xe^{x^2}')
    near(area(lambda x: sqrt(x) + 1 / sqrt(x), 1, 4), 20 / 3), has(p['4b'], r'\frac{20}{3}')
    v = (2 * E ** 3 + 1) / 9
    near(area(lambda x: x * x * ln(x), 1, E), v), has(p['4c'], f'{v:.3f}')
    near(area(lambda x: 1 / (4 + x * x), 0, 2), PI / 8), has(p['4d'], r'\frac{\pi}{8}')
    antiderivative(lambda x: 2 * sqrt(x), lambda x: 1 / sqrt(x)), has(p['5a'], '4', 'diverges')
    near(area(lambda x: x ** 4 * exp(-x), 0, 60, 100000), 24), has(p['5b'], '24')
    near(2 * PI * area(lambda x: x ** 3, 0, 2), 8 * PI), has(p['5c'], r'8\pi')
    T = lambda t: 24 + 6 * t - t * t  # noqa: E731
    near(mean(T, 0, 6), 30), near(T(3 - sqrt(3)), 30), near(T(3 + sqrt(3)), 30), has(p['6a'], '30', '1.27', '4.73')
    has(p['6b'], *[f'{v:.0f}' for v in rules([0, 2, 3, 2, 0], 3)])
    a, b = disc(3, 0), disc(3, -3)
    near(b, 405 * PI / 4), has(p['6c'], f'{a:.1f}', f'{b:.1f}', f'{sqrt(b / (9 * PI)):.2f}')


def mock3():
    p = paper(3)
    ok = [x / 2 for x in range(-20, 21) if abs(x / 2 + 1) > 4 and abs(x / 2) <= 6]
    assert ok == [-6, -5.5, 3.5, 4, 4.5, 5, 5.5, 6]
    has(p['1a'], r'-6 \le x < -5', r'3 < x \le 6')
    c = corners(LP3)
    assert c == {(0, 0), (4, 0), (4, 4), (2, 5), (0, 5)} and max((5000 * x + 4000 * y, x, y) for x, y in c) == (36000, 4, 4)
    has(p['1b'], '36,000')
    assert all(sum(k * k for k in range(1, n + 1)) == n * (n + 1) * (2 * n + 1) // 6 for n in range(1, 60))
    assert all(k * (2 * k + 1) + 6 * (k + 1) == (k + 2) * (2 * k + 3) for k in range(30))
    A, B = [[1, 2], [3, 4]], [[2, 0], [1, 3]]
    assert (mul(A, B), mul(B, A)) == ([[4, 6], [10, 12]], [[2, 4], [10, 14]])
    has(p['2b'], r'4&6\\10&12', r'2&4\\10&14')
    assert mul([[2, 1], [1, 1]], [[4], [3]]) == [[11], [7]]
    has(p['2c'], 'D', 'C')
    assert solve([[1, -1, 2], [2, 1, -1], [1, 2, -1]], [5, 1, 2]) == [1, 2, 3]
    has(p['3a'], 'z = 3', 'y = 2', 'x = 1')
    v = lambda t: 3 * t * t - 12 * t + 9  # noqa: E731
    near(1 + area(v, 0, 3), 1), near(area(lambda t: abs(v(t)), 0, 3), 8, 1e-4), has(p['3b'], '0', '8')
    antiderivative(lambda x: 2 * ln(abs(x - 2)) - 5 / (x - 2), lambda x: (2 * x + 1) / (x - 2) ** 2, (.5, 3, 6))
    has(p['4a'], r'2\ln|x - 2| - \frac{5}{x - 2}')
    near(area(lambda x: sin(x) ** 3, 0, PI), 4 / 3), has(p['4b'], r'\frac43')
    antiderivative(lambda x: math.atan(x / 2) / 2, lambda x: 1 / (4 + x * x)), near(math.atan(1e9) / 2, PI / 4)
    has(p['4c'], r'\frac{\pi}{4}', 'converges')
    s = area(lambda x: sqrt(1 + (x / 4 - 1 / x) ** 2), 1, 2)
    near(s, 3 / 8 + ln(2)), has(p['5a'], r'\frac38 + \ln 2', f'{s:.3f}')
    near(PI * area(lambda x: 9 - x * x, -3, 3), 36 * PI), has(p['5b'], r'36\pi')
    near(area(lambda x: cos(x) ** 7, 0, PI / 2), 16 / 35), near(area(lambda x: cos(x) ** 8, 0, PI / 2), 35 * PI / 256)
    has(p['5c'], r'\frac{\pi}{2}', '1', r'\frac{16}{35}', r'\frac{35\pi}{256}')
    near(mean(lambda x: 1 / x, 1, E), 1 / (E - 1)), has(p['6a'], f'{1 / (E - 1):.3f}', f'{E - 1:.3f}')
    ys = [4, 3.7647, 3.2, 2.56, 2]
    assert ys == [round(4 / (1 + (k / 4) ** 2), 4) for k in range(5)]
    has(p['6b'], *[f'{v:.4f}' for v in rules(ys, .25)])
    tee = [(20, 0, 80), (80, 80, 100)]
    y, a = centroid(tee)
    I = second_moment(tee, y)
    has(p['6c'], f'{y:.0f}', f'{I:.0f}', f'{sqrt(I / a):.1f}')


# ------------------------------------------------------------------ pictures
def region(name, title, cons, box, best, labels, size):
    s = Svg(*size, title)
    g = Graph(s, 45, 30, size[0] - 85, size[1] - 65, *box)
    g.shade(cons)
    g.grid()
    for (a, b, c), col, (x, y, t) in labels:
        g.boundary(a, b, c, col)
        g.label(x, y, t, col)
    for x, y in sorted(corners(cons)):
        top = (x, y) == best
        g.dot(float(x), float(y), f'({x}, {y})' + (': best' if top else ''), color=RED if top else INK, dx=-9 if (x, y) == (5, 0) else 9, anchor='end' if (x, y) == (5, 0) else 'start')
    s.save(name + '.svg', OUT)


def draw():
    region('ssg141-m1-region', 'Chin chin and puff-puff', LP1, (0, 8, 0, 11), (4, 2),
           [((2, 1, 10), BLUE, (1.2, 8.4, 'flour: 2x + y = 10')), ((1, 1, 6), GREEN, (4.6, 3.1, 'trays: x + y = 6'))], (460, 420))
    region('ssg141-m2-region', 'The cheapest feed', LP2, (0, 11, 0, 10), (3, 2),
           [((2, 1, 8), BLUE, (.6, 9.3, 'energy: 2x + y = 8')), ((1, 3, 9), GREEN, (6.0, 1.7, 'protein: x + 3y = 9'))], (500, 420))
    region('ssg141-m3-region', 'Tables and chairs', LP3, (0, 8, 0, 7), (4, 4),
           [((1, 0, 4), BLUE, (4.15, .6, 'x = 4')), ((0, 1, 5), ORANGE, (6.9, 5.2, 'y = 5')), ((1, 2, 12), GREEN, (5.6, 3.6, 'x + 2y = 12'))], (480, 400))

    s = Svg(420, 300, 'Between y = x + 2 and y = x²')
    p = Plot(s, (25, 20, 360, 250), (-2, 3), (0, 5.4), (-1, 1, 2), (2, 4))
    pts = [(-1 + 3 * k / 100, (-1 + 3 * k / 100) ** 2) for k in range(101)]
    s.add('<path d="M ' + ' L '.join('%.1f %.1f' % p.P(*q) for q in pts) + f' Z" fill="{BLUE}" fill-opacity="0.3"/>')
    p.curve(lambda x: x + 2, color=GREEN), p.curve(lambda x: x * x)
    p.dot(-1, 1, '(−1, 1)', dx=-10, dy=-4, anchor='end'), p.dot(2, 4, '(2, 4)', dx=12, dy=8)
    p.text(.62, 1.5, 'area 9/2', BLUE, 14)
    s.save('ssg141-m1-area.svg', OUT)

    s = Svg(400, 250, 'A circle and a line at its edge')
    s.circle(150, 115, 88, STEEL, BLUE)
    dash(s, 40, 262, 115, 'centre: 63.6', GREEN), dash(s, 40, 262, 203, 'edge: 318.1')
    dim(s, 150, 115, 203, 'd = 3 cm')
    s.save('ssg141-m2-circle.svg', OUT)

    inf = math.inf
    lines('ssg141-m3-line.svg', 'Two inequalities and their overlap', [
        ('|x + 1| > 4', [(-inf, 0, -5, 0), (3, 0, inf, 0)], BLUE), ('|x| ≤ 6', [(-6, 1, 6, 1)], ORANGE),
        ('both', [(-6, 1, -5, 0), (3, 0, 6, 1)], GREEN)], -8, 8)

    s = Svg(480, 300, 'The centroid of a T-shape')
    Y = lambda y: 270 - 2.4 * y  # noqa: E731
    s.rect(50, Y(100), 192, 48, STEEL, stroke=BLUE, width=2), s.rect(122, Y(80), 48, 192, STEEL, stroke=BLUE, width=2)
    for y, l in ((40, 'leg'), (90, 'plate')):
        s.circle(146, Y(y), 5, INK)
        s.text(180 if l == 'leg' else 156, Y(y) + 5, f'{l}: {y}', size=13, anchor='start', weight='600')
    dash(s, 30, 262, Y(65), 'centroid: 65 mm')
    s.line(30, Y(0), 262, Y(0), width=1.4)
    s.text(270, Y(0) + 5, 'measure from here: 0', size=13, anchor='start')
    s.save('ssg141-m3-tee.svg', OUT)


if __name__ == '__main__':
    mock1()
    mock2()
    mock3()
    draw()
    print(f'SSG 141 mocks: marks add up, {FOUND} answers found, every topic in every paper')
