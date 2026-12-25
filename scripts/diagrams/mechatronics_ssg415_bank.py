"""Check every figure in the Check blocks of mechatronics/ssg-415-question-bank.md.

    python3 scripts/diagrams/mechatronics_ssg415_bank.py      # run from the vault root

Transfer functions are checked by solving the Laplace-domain equations at several complex
values of s; uncertainty figures by direct calculation; Karnaugh-map answers by checking the
expression against every row of the truth table. No pictures are drawn and no libraries needed.
"""
import itertools
import math

TEST_S = [0.3 + 0.7j, -0.2 + 1.9j, 1.1 - 0.4j, 2.5 + 0.1j]


def close(a, b, tol=1e-9):
    return abs(a - b) <= tol * max(1.0, abs(a), abs(b))


def solve2(a11, a12, a21, a22, b1, b2):
    det = a11 * a22 - a12 * a21
    return (b1 * a22 - a12 * b2) / det, (a11 * b2 - a21 * b1) / det


def rotational():
    """Torque T on inertia J, shaft K to a damper f on the wall side."""
    J, K, f = 1.7, 3.2, 0.9
    for s in TEST_S:
        # T = J s^2 th1 + K(th1 - th2);  0 = f s th2 + K(th2 - th1)
        th1, th2 = solve2(J * s * s + K, -K, -K, f * s + K, 1, 0)
        den = s * (J * f * s * s + J * K * s + K * f)
        assert close(th2, K / den) and close(th1, (f * s + K) / den)


def two_cars():
    """Wall, K2 and f2, car M2, K1 and f1, car M1, force F."""
    M1, M2, f1, f2, K1, K2 = 2.0, 1.3, 0.6, 0.9, 4.1, 7.3
    for s in TEST_S:
        A1, B, A2 = M1 * s * s + f1 * s + K1, f1 * s + K1, M2 * s * s + (f1 + f2) * s + K1 + K2
        y1, y2 = solve2(A1, -B, -B, A2, 1, 0)
        den = A1 * A2 - B * B
        assert close(y1, A2 / den) and close(y2, B / den)


def robot_arm():
    m, a, g = 1.5, 0.8, 9.81
    for s in TEST_S:
        # linearised: tau = (1/3) m a^2 th'' + (1/2) m g a th
        tf = 1 / (m * a * a / 3 * s * s + m * g * a / 2)
        assert close(tf, (3 / (m * a * a)) / (s * s + 3 * g / (2 * a)))


def uncertainty():
    # 2020/21: omega = sqrt(F/(m r))
    w = math.sqrt(500 / (0.2 * 0.025))
    rel = 0.5 * math.sqrt(0.001 ** 2 + (0.01 / 200) ** 2 + (0.01 / 25) ** 2)
    assert round(w, 1) == 316.2 and round(rel * 1e4, 2) == 5.39 and round(w * rel, 2) == 0.17
    assert round(100 * 0.5 * (0.001 + 0.00005 + 0.0004), 4) == 0.0725 and round(w * 0.5 * 0.00145, 2) == 0.23
    # 2023/24: Z = sqrt(R^2 + (XL - XC)^2) at an assumed 50 Hz, 5% on R, L, C
    R, L, C = 2000, 0.8, 5e-6
    XL, XC = 2 * math.pi * 50 * L, 1 / (2 * math.pi * 50 * C)
    X = XL - XC
    Z = math.hypot(R, X)
    dZ = math.sqrt((R / Z * 0.05 * R) ** 2 + (X / Z * 0.05 * XL) ** 2 + (X / Z * 0.05 * XC) ** 2)
    assert round(XL, 1) == 251.3 and round(XC, 1) == 636.6 and round(Z, 1) == 2036.8
    assert round(dZ, 1) == 98.4 and round(100 * dZ / Z, 1) == 4.8
    # 2024/25: discharge coefficient Cq = W / (t rho A sqrt(2 g h)), A = pi d^2 / 4
    W, t, rho, d, g, h = 200, 500, 1000, 1.25, 9.81, 3.66
    A = math.pi * d * d / 4
    v = math.sqrt(2 * g * h)
    Cq = W / (t * rho * A * v)
    assert round(A, 4) == 1.2272 and round(v, 3) == 8.474 and round(Cq * 1e5, 2) == 3.85
    parts = [0.23 / W, 2 / t, 2 * 0.11 / d, 0.5 * 0.11 / g, 0.5 * 0.003 / h]
    assert [round(100 * p, 3) for p in parts] == [0.115, 0.4, 17.6, 0.561, 0.041]
    rss, worst = math.sqrt(sum(p * p for p in parts)), sum(parts)
    assert round(100 * rss, 1) == 17.6 and round(Cq * rss * 1e5, 2) == 0.68 and round(100 * worst, 1) == 18.7


def kmap(minterms, dont, expr):
    for n in range(16):
        A, B, C, D = [(n >> k) & 1 for k in (3, 2, 1, 0)]
        if n in dont:
            continue
        assert bool(expr(A, B, C, D)) == (n in minterms), n


def kmaps():
    n_ = lambda x: 1 - x
    kmap({1, 3, 4, 6, 8, 9, 11, 13, 15}, {0, 2, 14},
         lambda A, B, C, D: (n_(A) and n_(B)) or (n_(A) and n_(D)) or (A and D) or (n_(B) and n_(C)))
    kmap({1, 3, 4, 6, 8, 9, 11, 13, 15}, {0, 2, 14},
         lambda A, B, C, D: (A and D) or (n_(B) and D) or (n_(B) and n_(C)) or (n_(A) and n_(D)))
    # no three product terms cover it, so four is the minimum
    terms = []
    for lits in itertools.product((0, 1, None), repeat=4):
        cells = [n for n in range(16) if all(l is None or ((n >> (3 - i)) & 1) == l for i, l in enumerate(lits))]
        if all(c in {1, 3, 4, 6, 8, 9, 11, 13, 15, 0, 2, 14} for c in cells):
            terms.append(set(cells))
    need = {1, 3, 4, 6, 8, 9, 11, 13, 15}
    assert not any(need <= a | b | c for a, b, c in itertools.combinations(terms, 3))
    assert len({0, 1, 4, 5, 6, 7, 8, 10, 11, 12, 14} | {2, 3, 9, 13, 15}) == 16
    kmap({0, 1, 4, 5, 6, 7, 8, 10, 11, 12, 14}, set(),
         lambda A, B, C, D: (A and n_(D)) or (n_(A) and B) or (n_(A) and n_(C)) or (A and n_(B) and C))
    kmap({0, 1, 2, 5, 7, 8, 10, 13, 15}, set(),
         lambda A, B, C, D: (B and D) or (n_(B) and n_(D)) or (n_(A) and n_(B) and n_(C)))
    kmap({0, 1, 2, 5, 7, 8, 10, 13, 15}, set(),
         lambda A, B, C, D: (B and D) or (n_(B) and n_(D)) or (n_(A) and n_(C) and D))


def main():
    rotational()
    two_cars()
    robot_arm()
    uncertainty()
    kmaps()
    print('mechatronics_ssg415_bank: all figures asserted')


if __name__ == '__main__':
    main()
