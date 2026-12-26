"""Check every number in mathematics/06-calculus/04-calculus-3/08-calculus-of-variations.md, then draw its pictures.

    python3 scripts/diagrams/calculus_of_variations.py

Run from the vault root. Integrals are done with Simpson's rule. Output: mathematics/images/cv-*.svg.
"""
import math

from mock_kit import BLUE, GREEN, GREY, INK, ORANGE, RED, Pic, axes, curve

OUT = 'mathematics/images'
LESSON = 'mathematics/06-calculus/04-calculus-3/08-calculus-of-variations.md'
near = lambda a, b, tol=1e-6: abs(a - b) <= tol  # noqa: E731


def total(F, y, a, b, n=2000):
    """J[y]: Simpson's rule on F(x, y, y'), with the slope from a central difference."""
    h, e = (b - a) / n, 1e-5
    f = lambda x: F(x, y(x), (y(x + e) - y(x - e)) / (2 * e))  # noqa: E731
    return h / 3 * (f(a) + f(b) + 4 * sum(f(a + (2 * k + 1) * h) for k in range(n // 2)) + 2 * sum(f(a + 2 * k * h) for k in range(1, n // 2)))


def least(F, y, a, b):
    """A push of any shape, either way, must cost more."""
    J = total(F, y, a, b)
    for k in (1, 2, 3):
        for e in (-.1, .1):
            assert total(F, lambda x: y(x) + e * math.sin(k * math.pi * (x - a) / (b - a)), a, b) > J
    return J


def check():
    text = open(LESSON, encoding='utf-8').read()
    length = lambda x, y, p: math.sqrt(1 + p * p)  # noqa: E731
    assert near(least(length, lambda x: .5 * x + 1, 0, 4), math.sqrt(20)) and round(math.sqrt(20), 2) == 4.47 and round(math.sqrt(45), 2) == 6.71
    F = lambda x, y, p: p * p + 12 * x * y  # noqa: E731
    assert near(least(F, lambda x: x ** 3, 0, 1), 4.2) and near(total(F, lambda x: x, 0, 1), 5) and round(total(F, lambda x: x * x, 0, 1), 2) == 4.33
    G, c = (lambda x, y, p: p * p + y * y), 2 / math.sinh(1)
    assert round(c, 3) == 1.702 and round(least(G, lambda x: c * math.sinh(x), 0, 1), 2) == 5.25 and round(total(G, lambda x: 2 * x, 0, 1), 2) == 5.33
    assert math.sqrt(18 / 2) == 3 and round(2 * math.pi / 3, 2) == 2.09 and round(2 * math.pi, 3) == 6.283 and math.sqrt(8 / .5) == 4
    least(lambda x, y, p: p * p + 24 * x * y, lambda x: 2 * x ** 3, 0, 1), least(lambda x, y, p: p * p + 4 * y, lambda x: x * x - x, 0, 1)
    assert 2 * .5 ** 3 == .25 and .5 ** 2 - .5 == -.25
    for x in ('4.47', '4.2', '4.33', '5.25', '5.33', '1.702', '2.09', '6.71'):
        assert x in text, x


def pictures():
    s = Pic(560, 300, 'A path and its pushes')
    y = lambda x: 1 + .5 * x + .5 * math.sin(math.pi * x / 4)  # noqa: E731
    P = axes(s, 60, 250, 460, 200, (0, 4), (0, 4), [], [], 'x', 'y')
    for e, col, w in ((.6, ORANGE, 2.2), (-.6, GREEN, 2.2), (0, BLUE, 4)):
        curve(s, P, lambda x, e=e: y(x) + e * math.sin(math.pi * x / 4), 0, 4, col, w)
    for x in (0, 4):
        s.ball(*P(x, y(x)), 8, fill=INK)
    s.t(*P(1.2, 3.1), 'pushed up', ORANGE, 15, 'end'), s.t(*P(2.7, 1.15), 'pushed down', GREEN, 15, 'start'), s.t(*P(1.75, 1.95), 'best', BLUE, 16)
    s.save('cv-nudge.svg', OUT)

    s = Pic(560, 360, 'Three paths and their prices')
    P = axes(s, 70, 300, 430, 260, (0, 1), (0, 1), [0, .25, .5, .75, 1], [0, .5, 1], 'x', 'y', fx=lambda v: f'{v:g}')
    for f, col, lab, at in ((lambda x: x, GREY, 'line: 5', (.05, .93)), (lambda x: x * x, ORANGE, 'square: 4.33', (.05, .84)), (lambda x: x ** 3, BLUE, 'cube: 4.2', (.05, .75))):
        curve(s, P, f, 0, 1, col, 3)
        s.t(*P(*at), lab, col, 15, 'start')
    s.save('cv-paths.svg', OUT)

    s = Pic(560, 320, 'The best path sags')
    P, c = axes(s, 70, 260, 430, 220, (0, 1), (0, 2), [0, .25, .5, .75, 1], [0, 1, 2], 'x', 'y', fx=lambda v: f'{v:g}'), 2 / math.sinh(1)
    curve(s, P, lambda x: 2 * x, 0, 1, GREY, 2.6), curve(s, P, lambda x: c * math.sinh(x), 0, 1, BLUE, 3.4)
    s.t(*P(.42, 1.05), 'line: 5.33', GREY, 15, 'end'), s.t(*P(.62, .85), '1.702 sinh x: 5.25', BLUE, 15, 'start')
    s.save('cv-sinh.svg', OUT)


if __name__ == '__main__':
    check()
    pictures()
    print('all numbers agree; pictures drawn')
