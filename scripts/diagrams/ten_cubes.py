"""Draw the ten concrete cubes of mathematics/05-probability-statistics/01-descriptive-statistics.

    python3 scripts/diagrams/ten_cubes.py

Run from the vault root. Also checks the MATLAB and op-amp numbers added to control-theory/37 and 41. Output: mathematics/images/stats-ten-cubes.svg.
"""
import math

from mock_kit import GREY, INK, RED, Pic

CUBES = (29, 31, 30, 27, 32, 30, 33, 28, 31, 29)

if __name__ == '__main__':
    assert sum(CUBES) == 300 and (min(CUBES), max(CUBES)) == (27, 33)
    s0 = (-14 + math.sqrt(196 - 120)) / 6                                            # breakaway of K/(s(s+2)(s+5))
    assert round(s0, 2) == -.88 and round(-(s0 ** 3 + 7 * s0 ** 2 + 10 * s0), 2) == 4.06
    assert round(1 / (4 * 1e-6)) == 250000 and round(1 / (20 * 1e-6)) == 50000
    for s in (1j, 2 + 3j):                                                          # the circuit really is 5 (s + 4)/(s + 20)
        z = lambda R, C: R / (1 + R * C * s)  # noqa: E731
        assert abs(5 * z(5e4, 1e-6) / z(2.5e5, 1e-6) - 5 * (s + 4) / (s + 20)) < 1e-9
    p, y = Pic(700, 230, 'Ten cubes, ten strengths'), lambda v: 190 - 20 * (v - 25)
    for i, v in enumerate(CUBES):
        x = 60 + 58 * i
        p.rect(x, y(v), 44, 190 - y(v), '#cbd5e1', GREY, 1.6), p.t(x + 22, 176, v, INK, 16)
    p.line(45, y(30), 645, y(30), RED, 2, '8 6'), p.t(652, y(30) + 5, 'mean', RED, 14, 'start'), p.t(350, 214, 'strength of each cube (MPa)', GREY, 14)
    p.save('stats-ten-cubes.svg', 'mathematics/images')
