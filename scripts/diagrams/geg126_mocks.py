"""Check every number and mark in the three GEG 126 mock exams, then draw their pictures.

    python3 scripts/diagrams/geg126_mocks.py      # run from the vault root

Papers: old-unilag-systems-engineering/100l/geg-126-mock-exam-1.md to -3.md. Each answer is worked out here on its
own, then looked for in the solution, so a changed answer fails here. Output: mathematics/images/geg126-m*.svg.
"""
import cmath
import math
import os
import re
import sys
from fractions import Fraction as F

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from inequalities import BLUE, GREEN, INF, ORANGE, Graph, lines, same, vertices  # noqa: E402
from svgkit import GRID, INK, TRUE, Svg  # noqa: E402

OUT = 'mathematics/images'
FOUND = 0
PI = math.pi

# every topic on the course page, and the words that show a paper tests it
TOPICS = {'real numbers': r'irrational', 'complex algebra': r'conjugate|cube root of 1', 'polar form': r'polar form|principal argument',
          'roots': r'cube roots?|fourth roots', 'De Moivre': r'de-moivres', 'inequalities': r'Solve', 'systems of inequalities': r'02-systems',
          'induction': r'by induction', 'determinants': r'\\det', 'matrix algebra': r'inverse', 'row reduction': r'row reduction|row echelon',
          'applications of matrices': r'bookshop|squashes|circuit', 'complex functions': r'01-complex-functions', 'linear programming': r'geometry-of-linear'}


def paper(n):
    return open(f'old-unilag-systems-engineering/100l/geg-126-mock-exam-{n}.md').read()


def part(t, q, letter):
    body = re.search(rf'^## Question {q}\n(.*?)(?=^## )', t, re.M | re.S).group(1)
    return re.search(rf'^### \({letter}\).*?(?=^### |\Z)', body, re.M | re.S).group(0)


def has(p, *texts):
    """Each worked-out answer must be printed in the solution, spelled as given."""
    global FOUND
    sol = re.sub(r'\\mathbf|[{}*$\s]', '', p.split('<details>')[1])
    for x in texts:
        assert re.sub(r'[{}*$\s]', '', x) in sol, (p[:50], x)
        FOUND += 1


def check_shape(n):
    t = paper(n)
    for q in range(1, 7):
        body = re.search(rf'^## Question {q}\n(.*?)(?=^## )', t, re.M | re.S).group(1)
        total = 0
        for p in re.split(r'^### ', body, flags=re.M)[1:]:
            m = int(re.search(r'marks="(\d+)"', p).group(1))
            asked, solved = p.split('<details>')
            assert f'({m} marks)' in asked, p[:60]
            got = sum(int(k) for k in re.findall(r'\((\d+) marks?\)', solved))
            assert got == m, (n, q, p[:40], 'adds to', got, 'not', m)
            total += m
        assert total == 15, (n, q, total)
    for topic, words in TOPICS.items():
        assert re.search(words, t, re.I), (n, topic)


def mul(A, B):
    return [[sum(a * b for a, b in zip(r, c)) for c in zip(*B)] for r in A]


def det(M):
    if len(M) == 1:
        return M[0][0]
    return sum((-1) ** j * M[0][j] * det([r[:j] + r[j + 1:] for r in M[1:]]) for j in range(len(M)))


def tex(M, sep=''):
    return r'\\'.join('&'.join(str(x) for x in r) for r in M)


def cramer(A, b):
    D = det(A)
    return [F(det([r[:j] + [v] + r[j + 1:] for r, v in zip(A, b)]), D) for j in range(len(A))]


def add(M, i, k, j):
    """Row i minus k times row j."""
    M = [r[:] for r in M]
    M[i] = [a - k * b for a, b in zip(M[i], M[j])]
    return M


def roots(z, n):
    r, a = cmath.polar(z)
    return [cmath.rect(r ** (1 / n), (a + 2 * PI * k) / n) for k in range(n)]


def near(xs, ys):
    assert len(xs) == len(ys) and all(min(abs(x - y) for y in ys) < 1e-9 for x in xs), (xs, ys)


def best(cor, a, b, pick):
    v = {c: a * c[0] + b * c[1] for c in cor}
    k = pick(v, key=v.get)
    return k, v[k], sorted(v.values())


def mock1():
    t = paper(1)
    assert F(375, 1000) == F(3, 8) == F('0.375') and math.isqrt(11) ** 2 != 11
    same(lambda x: 8 - 3 * x >= 2 * x - 7 and 2 * x + 5 > -1, lambda x: -3 < x <= 3)
    has(part(t, 1, 'b'), r'-3 < x \le 3')
    same(lambda x: x * x - 2 * x - 8 > 0, lambda x: x < -2 or x > 4)
    has(part(t, 1, 'c'), 'x < -2', 'x > 4', '(x - 4)(x + 2)')
    assert (4 + 3j) * (2 - 1j) == 11 + 2j and (4 + 3j) / (2 - 1j) == 1 + 2j
    has(part(t, 2, 'a'), '11 + 2i', '1 + 2i')
    r, a = cmath.polar(-2 + 2j)
    assert math.isclose(r, 2 * math.sqrt(2)) and math.isclose(a, 3 * PI / 4)
    has(part(t, 2, 'b'), r'2\sqrt2\left(\cos\frac{3\pi}{4}')
    s = math.sqrt(3)
    near(roots(-8, 3), [1 + s * 1j, -2, 1 - s * 1j])
    has(part(t, 2, 'c'), r'1 + i\sqrt3', r'1 - i\sqrt3', '-2')
    for n in range(1, 40):
        assert sum(k * k for k in range(1, n + 1)) == n * (n + 1) * (2 * n + 1) // 6
        assert (4 ** n - 1) % 3 == 0
        assert n * (2 * n + 1) + 6 * (n + 1) == 2 * n * n + 7 * n + 6 == (n + 2) * (2 * n + 3)
    A, B = [[2, 1], [3, 4]], [[1, -2], [0, 3]]
    has(part(t, 4, 'a'), tex(mul(A, B)), tex(mul(B, A)))
    assert mul(A, B) != mul(B, A)
    assert det([[1, 2, 3], [0, 4, 1], [2, -1, 5]]) == 1 and det(A) == 5
    has(part(t, 4, 'b'), '21 + 4 - 24')
    assert mul(A, [[4, -1], [-3, 2]]) == [[5, 0], [0, 5]] and cramer(A, [4, 11]) == [1, 2]
    has(part(t, 4, 'c'), 'x = 1', 'y = 2')
    M = [[1, 1, 1, 6], [2, 3, 1, 11], [1, 2, 3, 14]]
    M1 = add(add(M, 1, 2, 0), 2, 1, 0)
    has(part(t, 5, 'a'), tex(M), tex(M1), tex(add(M1, 2, 1, 1)), '₦100', '₦200', '₦300')
    assert cramer([r[:3] for r in M], [6, 11, 14]) == [1, 2, 3]
    assert det([[1, 2], [3, 6]]) == 0 and 3 * 5 == 15
    has(part(t, 5, 'b'), r'k \ne 6', 'k = 6', r'm \ne 15', 'm = 15')
    cor = vertices(TAILOR)
    assert cor == {(0, 0), (8, 0), (3, 5), (0, 6)}
    assert best(cor, 2, 5, max) == ((3, 5), 31, [0, 16, 30, 31])
    has(part(t, 6, 'c'), '3 shirts and 5 gowns'.replace(' ', ''), '₦31,000')
    w = cmath.log(-1 + 1j)
    has(part(t, 6, 'd'), f'{w.real:.4f} + {w.imag:.4f}i')


def mock2():
    t = paper(2)
    same(lambda x: (2 * x + 1) / (x - 3) < 1, lambda x: -4 < x < 3)
    has(part(t, 1, 'b'), '-4 < x < 3')
    same(lambda x: abs(5 - 2 * x) <= 3, lambda x: 1 <= x <= 4)
    has(part(t, 1, 'c'), r'1 \le x \le 4')
    assert abs((math.sqrt(3) + 1j) ** 6 + 64) < 1e-9
    has(part(t, 2, 'a'), '-64')
    for k in range(20):
        assert math.isclose(math.cos(3 * k / 7), 4 * math.cos(k / 7) ** 3 - 3 * math.cos(k / 7), abs_tol=1e-12)
    w = roots(1, 3)[1]
    assert abs(1 + w + w * w) < 1e-12 and abs((1 + w) ** 3 + 1) < 1e-12
    has(part(t, 2, 'c'), r'(1 + \omega)^3 &= \mathbf{-1}'.replace(r'\mathbf', ''))
    for n in range(1, 40):
        assert sum(range(1, 2 * n, 2)) == n * n and 2 ** n > n
    A = [[1, 2, 0], [3, -1, 4]]
    AT = [list(c) for c in zip(*A)]
    has(part(t, 4, 'a'), tex(AT), tex(mul(A, AT)))
    assert [k for k in range(-20, 21) if det([[k, 2], [8, k]]) == 0] == [-4, 4]
    has(part(t, 4, 'b'), 'or -4'.replace('or ', ''), 'k &= 4')
    assert cramer([[3, -2], [1, 4]], [7, 7]) == [3, 1]
    assert [det(m) for m in ([[3, -2], [1, 4]], [[7, -2], [7, 4]], [[3, 7], [1, 7]])] == [14, 42, 14]
    M = [[1, 2, -1, 2], [2, 3, 1, 9], [3, -1, 2, 9]]
    M1 = add(add(M, 1, 2, 0), 2, 3, 0)
    has(part(t, 5, 'a'), tex(M), tex(M1), tex(add(M1, 2, 7, 1)), 'z = 2', 'y = 1', 'x = 2')
    assert cramer([r[:3] for r in M], [2, 9, 9]) == [2, 1, 2]
    M = [[1, 1, 1, 4], [1, -1, 1, 2], [2, 0, 2, 6]]
    M1 = add(add(M, 1, 1, 0), 2, 2, 0)
    has(part(t, 5, 'b'), tex(M), tex(M1), tex(add(M1, 2, 1, 1)), 'x = 3 - t')
    for k in range(-5, 6):
        assert all(a * (3 - k) + b + c * k == d for a, b, c, d in M)
    cor = vertices(M2REG)
    assert cor == {(0, 0), (5, 0), (4, 3), (0, 5)}
    assert best(cor, 3, 4, max) == ((4, 3), 24, [0, 15, 20, 24])
    has(part(t, 6, 'c'), f'{abs(cmath.exp(2 + 3j)):.3f}')


def mock3():
    t = paper(3)
    same(lambda x: abs(3 * x + 2) > 8, lambda x: x < F(-10, 3) or x > 2)
    has(part(t, 1, 'b'), r'x < -\frac{10}{3}', 'x > 2')
    same(lambda x: x * x + 3 * x <= 10, lambda x: -5 <= x <= 2)
    has(part(t, 1, 'c'), r'-5 \le x \le 2')
    assert (3 + 1j) * (2 + 1j) == 5 + 5j
    has(part(t, 2, 'a'), 'x = 3', 'y = 1')
    r, a = cmath.polar(-math.sqrt(3) - 1j)
    assert math.isclose(r, 2) and math.isclose(a, -5 * PI / 6)
    has(part(t, 2, 'b'), r'-\frac{5\pi}{6}')
    near(roots(-4, 4), [1 + 1j, -1 + 1j, -1 - 1j, 1 - 1j])
    has(part(t, 2, 'c'), '1 + i', '-1 + i', '-1 - i', '1 - i')
    for n in range(1, 40):
        assert sum(k * (k + 1) for k in range(1, n + 1)) == n * (n + 1) * (n + 2) // 3
        assert (7 ** n - 2 ** n) % 5 == 0
    A, B = [[1, 2], [3, 5]], [[2, 0], [1, -1]]
    assert (det(A), det(B), det(mul(A, B))) == (-1, -2, 2)
    has(part(t, 4, 'a'), tex(mul(A, B)))
    inv = [[-5, 2], [3, -1]]
    assert mul(A, inv) == [[1, 0], [0, 1]]
    has(part(t, 4, 'b'), tex(inv))
    assert det([[3, 1], [1, 2]]) * 4 == 20
    has(part(t, 4, 'c'), '20')
    M = [[1, -1, -1, 0], [2, 4, 0, 14], [0, 4, -8, 0]]
    M1 = add(M, 1, 2, 0)
    M2 = [M1[0], [x // 4 for x in M1[2]], M1[1]]
    has(part(t, 5, 'a'), tex(M), tex(M1), tex(M2), tex(add(M2, 2, 6, 1)))
    assert cramer([r[:3] for r in M], [0, 14, 0]) == [3, 2, 1]
    assert F(14) / (2 + F(4 * 8, 4 + 8)) == 3                       # the circuit agrees
    M = [[1, 1, 1, 2], [2, 3, -1, 5], [1, 2, -2, 4]]
    M1 = add(add(M, 1, 2, 0), 2, 1, 0)
    has(part(t, 5, 'b'), tex(M), tex(M1), tex(add(M1, 2, 1, 1)), 'c = 3')
    cor = vertices(FEED)
    assert cor == {(0, 8), (3, 2), (9, 0)}
    assert best(cor, 3, 5, min) == ((3, 2), 19, [19, 27, 40])
    has(part(t, 6, 'b'), '₦1,900')
    assert abs(cmath.exp(complex(math.log(2), PI / 2)) - 2j) < 1e-12
    has(part(t, 6, 'c'), f'{math.log(2):.4f}')


TAILOR = [(-1, 0, 0), (0, -1, 0), (1, 1, 8), (1, 3, 18)]
M2REG = [(-1, 0, 0), (0, -1, 0), (1, 2, 10), (3, 1, 15)]
FEED = [(-1, 0, 0), (0, -1, 0), (-1, -3, -9), (-2, -1, -8)]


# ------------------------------------------------------------------ pictures
def argand(name, title, pts, r, lim):
    """pts: (complex number, label)."""
    s = Svg(420, 420, title)
    P = lambda z: (210 + z.real / lim * 185, 210 - z.imag / lim * 185)  # noqa: E731
    for v in range(-int(lim), int(lim) + 1):
        s.line(*P(complex(v, -lim)), *P(complex(v, lim)), color=GRID, width=0.7)
        s.line(*P(complex(-lim, v)), *P(complex(lim, v)), color=GRID, width=0.7)
    s.line(18, 210, 402, 210, width=1.5)
    s.line(210, 18, 210, 402, width=1.5)
    s.text(404, 202, 'Re', size=12, anchor='end')
    s.text(218, 24, 'Im', size=12, anchor='start')
    s.add(f'<circle cx="210" cy="210" r="{r / lim * 185:.1f}" fill="none" stroke="#6b7280" stroke-width="1.3" stroke-dasharray="6 5"/>')
    for z, lab in pts:
        z = complex(z)
        x, y = P(z)
        s.line(210, 210, x, y, color=BLUE, width=2)
        s.circle(x, y, 6, BLUE, '#ffffff')
        s.text(x + (10 if z.real >= 0 else -10), y + (-10 if z.imag >= 0 else 20), lab, size=14, color=BLUE,
               anchor='start' if z.real >= 0 else 'end', weight='700')
    s.save(name, OUT)


def region(name, title, size, box, cons, bounds, dots, labels):
    s = Svg(*size, title)
    g = Graph(s, 40, 30, size[0] - 80, size[1] - 66, *box)
    g.shade(cons)
    g.grid()
    for c, col in bounds:
        g.boundary(*c, col)
    for (x, y), dx, dy in dots:
        g.dot(x, y, f'({x}, {y})', dx=dx, dy=dy)
    for x, y, t, col in labels:
        g.label(x, y, t, col)
    s.save(name, OUT)


def draw():
    lines('geg126-m1-line.svg', 'x ≤ 3 and x > −3', [
        ('x ≤ 3', [(-INF, 0, 3, 1)], BLUE), ('x > −3', [(-3, 0, INF, 0)], ORANGE),
        ('both: −3 < x ≤ 3', [(-3, 0, 3, 1)], GREEN)], -5, 5)
    s = math.sqrt(3)
    argand('geg126-m1-roots.svg', 'The cube roots of −8', [(1 + s * 1j, '1 + i√3'), (-2, '−2'), (1 - s * 1j, '1 − i√3')], 2, 3)
    region('geg126-m1-region.svg', "The tailor's feasible region", (560, 480), (-1, 10, -1, 9), TAILOR,
           [((1, 1, 8), BLUE), ((1, 3, 18), ORANGE)],
           [((0, 0), 9, -8), ((8, 0), 6, -10), ((3, 5), 4, -12), ((0, 6), 10, -5)],
           [(1.3, 7.3, 'cutting: x + y = 8', BLUE), (6.1, 4.4, 'sewing: x + 3y = 18', ORANGE)])
    lines('geg126-m2-line.svg', '−4 < x < 3', [('−4 < x < 3', [(-4, 0, 3, 0)], GREEN)], -6, 5)
    region('geg126-m2-region.svg', 'x + 2y ≤ 10 and 3x + y ≤ 15', (560, 440), (-1, 11, -1, 8), M2REG,
           [((1, 2, 10), BLUE), ((3, 1, 15), ORANGE)],
           [((0, 0), 9, -8), ((5, 0), 8, -8), ((4, 3), 10, -4), ((0, 5), 10, -8)],
           [(6.6, 2.1, 'x + 2y = 10', BLUE), (3.0, 7, '3x + y = 15', ORANGE)])
    v = Svg(560, 190, 'Odd numbers build squares')
    cols = [BLUE, ORANGE, GREEN, '#9333ea']
    x0 = 30
    for n in range(1, 5):
        for i in range(n):
            for j in range(n):
                v.rect(x0 + 26 * i, 140 - 26 * (j + 1), 24, 24, cols[max(i, j)])
        v.text(x0 + 13 * n, 162, ' + '.join(str(2 * k + 1) for k in range(n)), size=12.5)
        v.text(x0 + 13 * n, 180, f'= {n * n}', size=13, weight='700')
        x0 += 26 * n + 78 - 8 * n
    v.save('geg126-m2-odd.svg', OUT)

    v = Svg(630, 76, 'x < −10/3 or x > 2')
    from inequalities import number_line
    number_line(v, 36, -6, 5, [(-INF, 0, -10 / 3, 0), (2, 0, INF, 0)], '|3x + 2| > 8', color=BLUE)
    v.text(150 + (6 - 10 / 3) / 11 * 440, 20, '−10/3', size=13, color=BLUE, weight='700')
    v.save('geg126-m3-line.svg', OUT)
    argand('geg126-m3-roots.svg', 'The fourth roots of −4',
           [(1 + 1j, '1 + i'), (-1 + 1j, '−1 + i'), (-1 - 1j, '−1 − i'), (1 - 1j, '1 − i')], math.sqrt(2), 2.2)
    region('geg126-m3-region.svg', "The farmer's feasible mixtures", (560, 480), (-1, 11, -1, 10), FEED,
           [((1, 3, 9), BLUE), ((2, 1, 8), ORANGE)],
           [((0, 8), 10, 0), ((3, 2), 8, -12), ((9, 0), 0, -14)],
           [(4.6, 0.55, 'protein', BLUE), (0.4, 3.7, 'energy', ORANGE), (5, 6, 'goes on forever', INK)])

    v = Svg(560, 270, 'A 14 V battery, 2 Ω in series, then 4 Ω beside 8 Ω')
    for a in ((60, 50, 60, 125), (60, 145, 60, 230), (60, 50, 150, 50), (230, 50, 480, 50), (60, 230, 480, 230),
              (340, 50, 340, 100), (340, 180, 340, 230), (480, 50, 480, 100), (480, 180, 480, 230)):
        v.line(*a, width=2)
    v.line(38, 125, 82, 125, width=3)
    v.line(48, 145, 72, 145, width=3)
    v.text(28, 140, '14 V', size=14, anchor='middle', weight='600')
    v.rect(150, 36, 80, 28, '#ffffff', INK, 2)
    v.text(190, 55, '2 Ω', size=14, weight='600')
    for x, lab in ((340, '4 Ω'), (480, '8 Ω')):
        v.rect(x - 16, 100, 32, 80, '#ffffff', INK, 2)
        v.text(x, 145, lab, size=13, weight='600')
        v.circle(x, 50, 3.5, INK) if x == 340 else None
    v.circle(340, 230, 3.5, INK)
    for x, y, lab, d in ((285, 50, 'I₁', 'r'), (340, 84, 'I₂', 'd'), (480, 84, 'I₃', 'd')):
        v.path(f'M {x + 7} {y} L {x - 6} {y - 7} L {x - 6} {y + 7} Z' if d == 'r' else f'M {x} {y + 7} L {x - 7} {y - 6} L {x + 7} {y - 6} Z',
               TRUE, width=1, fill=TRUE)
        v.text(x + (0 if d == 'r' else 22), y - (16 if d == 'r' else -5), lab, size=16, color=TRUE, weight='700')
    v.save('geg126-m3-circuit.svg', OUT)


if __name__ == '__main__':
    for n in (1, 2, 3):
        check_shape(n)
    mock1()
    mock2()
    mock3()
    draw()
    print(f'GEG 126 mocks: marks add up, {FOUND} answers found, all topics in every paper')
