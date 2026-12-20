"""Draw the pictures for statistical-quality-control 01 to 09, and check every number in their worked examples.

    python3 scripts/diagrams/sqc_ssg432.py      # run from the vault root

Each worked example's data are set out once here, the figures the lessons quote are asserted, and
then the control charts, distributions, OC curves and quality-tool pictures are drawn from the same
numbers. No libraries needed. Output: statistical-quality-control/images/sqc-*.svg.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from svgkit import INK, PIX, TRUE, ACCENT, Svg  # noqa: E402
from systems_simulation import Plot  # noqa: E402

OUT = os.path.join('statistical-quality-control', 'images')
ORANGE = '#f59e0b'
PURPLE = '#7c3aed'
GREY = '#9ca3af'
SHADE = '#fecaca'

# control chart factors
A2 = {2: 1.880, 4: 0.729, 5: 0.577, 6: 0.483}
D3 = {2: 0, 4: 0, 5: 0, 6: 0}
D4 = {2: 3.267, 4: 2.282, 5: 2.114, 6: 2.004}
d2 = {2: 1.128, 4: 2.059, 5: 2.326, 6: 2.534}


def Phi(z):
    return 0.5 * (1 + math.erf(z / math.sqrt(2)))


def zinv(p):
    lo, hi = -10.0, 10.0
    for _ in range(200):
        m = (lo + hi) / 2
        lo, hi = (m, hi) if Phi(m) < p else (lo, m)
    return (lo + hi) / 2


def binom(k, n, p):
    return math.comb(n, k) * p ** k * (1 - p) ** (n - k)


def pois(k, m):
    return math.exp(-m) * m ** k / math.factorial(k)


def r(x, d):
    return round(x + 0.0, d)


# ---------------------------------------------------------------- data

# lesson 04
BAGS = [[498, 502, 500, 500], [499, 504, 501, 501], [498, 501, 499, 500], [497, 503, 501, 502],
        [497, 501, 499, 500], [498, 503, 500, 501], [500, 503, 500, 501], [496, 502, 500, 501]]
RODS_MEANS = [12.02, 11.97, 12.05, 12.10, 11.99]
DELIVERY = [42, 45, 40, 47, 44, 39, 43, 48, 41, 46]
PHASE1_MEANS = [20.1, 19.9, 20.2, 21.8, 20.0, 19.8]
PHASE1_RANGES = [1.2, 1.0, 1.5, 1.3, 0.9, 1.1]
# lesson 05
P_DEF = [9, 12, 8, 14, 10, 7, 11, 25, 9, 15]                       # n = 200 each
PV_N, PV_D = [80, 120, 100, 150, 50], [4, 9, 5, 6, 6]
NP_DEF = [3, 1, 4, 2, 5, 0, 3, 2]                                   # n = 50 each
C_DEF = [4, 6, 3, 5, 8, 2, 4, 5, 13, 4]
U_N, U_D = [1.0, 1.5, 0.8, 1.2, 1.0], [6, 10, 3, 9, 7]
# lesson 03a
RUN_DATA = [50.4, 49.1, 51.2, 50.8, 48.7, 49.5, 52.0, 50.9, 51.4, 49.8,
            48.9, 49.2, 50.6, 51.8, 49.4, 50.2, 51.1, 48.8, 49.6, 50.7]
RULE_Z = [0.3, -0.5, 1.2, 2.3, 1.1, 2.4, 0.4]
RUN_Z = [-0.8, -0.3, 0.2, 0.6, 0.4, 1.1, 0.3, 0.9, 0.5, 0.7]
# lesson 08
PARETO = [('misaligned labels', 48), ('scratches', 30), ('dents', 12), ('wrong colour', 6), ('missing parts', 4)]
COQ = [('prevention', 3), ('appraisal', 5), ('internal failure', 9), ('external failure', 13)]


def xbar_r(groups):
    n = len(groups[0])
    means = [sum(g) / n for g in groups]
    ranges = [max(g) - min(g) for g in groups]
    xbb, rbar = sum(means) / len(means), sum(ranges) / len(ranges)
    return means, ranges, xbb, rbar, xbb + A2[n] * rbar, xbb - A2[n] * rbar, D4[n] * rbar, D3[n] * rbar


def runs(seq):
    return 1 + sum(1 for a, b in zip(seq, seq[1:]) if a != b)


def pa_single(p, n, c):
    return sum(binom(k, n, p) for k in range(c + 1))


def pa_double(p):
    a1 = binom(0, 30, p)
    a2 = binom(1, 30, p) * pa_single(p, 30, 1) + binom(2, 30, p) * binom(0, 30, p)
    return a1 + a2


# ---------------------------------------------------------------- checks

def check_02():
    assert r(2 * Phi(-2.5), 4) == 0.0124
    lo, hi = Phi((495 - 501.5) / 2), 1 - Phi((505 - 501.5) / 2)
    assert r(lo, 4) == 0.0006 and r(hi, 4) == 0.0401 and r(lo + hi, 4) == 0.0406
    assert r(0.98 ** 50, 4) == 0.3642 and r(binom(1, 50, 0.02), 4) == 0.3716
    assert r(1 - 0.98 ** 50 - binom(1, 50, 0.02), 4) == 0.2642
    assert r(pois(0, 3), 4) == 0.0498 and r(sum(pois(k, 3) for k in range(6)), 4) == 0.9161
    assert r(pois(2, 3), 4) == 0.2240
    # your turn: mean 80, sd 4, USL 88
    assert r(1 - Phi(2), 4) == 0.0228
    # quiz
    assert r(2 * Phi(-2), 4) == 0.0455 and r(0.98 ** 10, 4) == 0.8171
    assert r(math.exp(-3) * (1 + 3 + 4.5 + 4.5 + 3.375 + 2.025), 4) == 0.9161


def check_03():
    a3 = 2 * Phi(-3)
    assert r(a3, 4) == 0.0027 and round(1 / a3) == 370
    a2 = 2 * Phi(-2)
    assert r(a2, 4) == 0.0455 and round(1 / a2) == 22
    beta = Phi(3 - 2) - Phi(-3 - 2)
    assert r(beta, 4) == 0.8413 and r(1 / (1 - beta), 1) == 6.3
    beta2 = Phi(3 - 3) - Phi(-3 - 3)
    assert r(beta2, 4) == 0.5 and r(1 / (1 - beta2), 1) == 2.0
    # your turn: n = 9, shift 1 sigma -> 3 standard errors
    # warning limits quiz
    assert r(1 / (2 * Phi(-2.5)), 0) == 81
    beta3 = Phi(3 - 4) - Phi(-3 - 4)
    assert r(beta3, 4) == 0.1587 and r(1 / (1 - beta3), 2) == 1.19


def check_03a():
    med = sorted(RUN_DATA)[9:11]
    m = sum(med) / 2
    assert m == 50.3
    ab = ['A' if x > m else 'B' for x in RUN_DATA]
    assert ''.join(ab) == 'ABAABBAAABBBAABBABBA'
    rr = runs(ab)
    assert rr == 11
    N = 20
    e, s = N / 2 + 1, math.sqrt((N - 1) / 4)
    assert e == 11 and r(s, 2) == 2.18 and r((rr - e) / s, 2) == 0.0
    ud = ['U' if b > a else 'D' for a, b in zip(RUN_DATA, RUN_DATA[1:])]
    assert ''.join(ud) == 'DUDDUUDUDDUUUDUUDUU'
    ru = runs(ud)
    assert ru == 12
    e2, s2 = (2 * N - 1) / 3, math.sqrt((16 * N - 29) / 90)
    assert e2 == 13 and r(s2, 2) == 1.80 and r((ru - e2) / s2, 2) == -0.56
    # exam data (bank) checked too
    ex = [10.0, 10.4, 10.2, 11.5, 10.8, 11.6, 11.1, 11.2, 10.6, 10.9, 10.7, 11.3, 10.8, 11.8, 11.2, 11.6, 11.2,
          10.6, 10.7, 10.6]
    assert runs(['A' if x > 11 else 'B' for x in ex]) == 9
    assert runs(['U' if b > a else 'D' for a, b in zip(ex, ex[1:])]) == 18
    assert r((18 - 13) / s2, 2) == 2.78 and r((9 - 11) / s, 2) == -0.92
    # rule 2: 2 of 3 beyond 2 sigma, same side: points 4 and 6
    assert [i + 1 for i, z in enumerate(RULE_Z) if z > 2] == [4, 6]
    # rule 4: 8 in a row above the centre line ends at point 10
    assert all(z > 0 for z in RUN_Z[2:10]) and RUN_Z[1] < 0
    assert r((6 - 13) / s2, 2) == -3.89 and 30 / 2 + 1 == 16


def check_04():
    means, ranges, xbb, rbar, ucl, lcl, rucl, rlcl = xbar_r(BAGS)
    assert means == [500.0, 501.25, 499.5, 500.75, 499.25, 500.5, 501.0, 499.75]
    assert ranges == [4, 5, 3, 6, 4, 5, 3, 6]
    assert xbb == 500.25 and rbar == 4.5
    assert r(ucl, 2) == 503.53 and r(lcl, 2) == 496.97 and r(rucl, 2) == 10.27 and rlcl == 0
    assert r(rbar / d2[4], 3) == 2.186
    # known sigma
    se = 0.06 / 2
    assert r(12 + 3 * se, 2) == 12.09 and r(12 - 3 * se, 2) == 11.91
    assert [i + 1 for i, x in enumerate(RODS_MEANS) if x > 12.09 or x < 11.91] == [4]
    # I-MR
    xbar = sum(DELIVERY) / len(DELIVERY)
    mr = [abs(b - a) for a, b in zip(DELIVERY, DELIVERY[1:])]
    assert xbar == 43.5 and mr == [3, 5, 7, 3, 5, 4, 5, 7, 5] and sum(mr) == 44
    mrbar = 44 / 9
    assert r(mrbar, 3) == 4.889 and r(mrbar / 1.128, 3) == 4.334
    assert r(xbar + 3 * mrbar / 1.128, 2) == 56.50 and r(xbar - 3 * mrbar / 1.128, 2) == 30.50
    assert r(3.267 * mrbar, 2) == 15.97
    # phase I revision
    xbb1 = sum(PHASE1_MEANS) / 6
    rb1 = sum(PHASE1_RANGES) / 6
    assert r(xbb1, 2) == 20.3 and r(rb1, 4) == 1.1667
    assert r(xbb1 + A2[5] * rb1, 2) == 20.97 and r(xbb1 - A2[5] * rb1, 2) == 19.63
    assert r(D4[5] * rb1, 2) == 2.47
    keep = [i for i in range(6) if i != 3]
    xbb2 = sum(PHASE1_MEANS[i] for i in keep) / 5
    rb2 = sum(PHASE1_RANGES[i] for i in keep) / 5
    assert r(xbb2, 2) == 20.0 and r(rb2, 2) == 1.14
    assert r(xbb2 + A2[5] * rb2, 2) == 20.66 and r(xbb2 - A2[5] * rb2, 2) == 19.34
    assert r(D4[5] * rb2, 2) == 2.41
    # your turn: n = 5, xbb 80, rbar 2.5
    assert r(80 + 0.577 * 2.5, 2) == 81.44 and r(80 - 0.577 * 2.5, 2) == 78.56 and r(2.114 * 2.5, 2) == 5.29
    # quiz: A2 = 3/(d2 sqrt n)
    assert 25 + 3 * 0.4 / 2 == 25.6 and sum(DELIVERY) == 435
    assert r(3 / (d2[4] * 2), 3) == 0.729 and r(3 / (d2[5] * math.sqrt(5)), 3) == 0.577


def check_05():
    pbar = sum(P_DEF) / 2000
    s = math.sqrt(pbar * (1 - pbar) / 200)
    assert pbar == 0.06 and r(s, 4) == 0.0168
    assert r(pbar + 3 * s, 4) == 0.1104 and r(pbar - 3 * s, 4) == 0.0096
    assert [i + 1 for i, d in enumerate(P_DEF) if d / 200 > pbar + 3 * s] == [8]
    p2 = (sum(P_DEF) - 25) / 1800
    s2 = math.sqrt(p2 * (1 - p2) / 200)
    assert r(p2, 4) == 0.0528 and r(p2 + 3 * s2, 4) == 0.1002 and r(p2 - 3 * s2, 4) == 0.0053
    # varying n
    pv = sum(PV_D) / sum(PV_N)
    assert pv == 0.06
    ucls = [pv + 3 * math.sqrt(pv * (1 - pv) / n) for n in PV_N]
    assert [r(u, 3) for u in ucls] == [0.140, 0.125, 0.131, 0.118, 0.161]
    assert [r(d / n, 3) for d, n in zip(PV_D, PV_N)] == [0.05, 0.075, 0.05, 0.04, 0.12]
    assert all(d / n < u for d, n, u in zip(PV_D, PV_N, ucls))
    assert [r(max(0, pv - 3 * math.sqrt(pv * (1 - pv) / n)), 4) for n in PV_N] == [0, 0, 0, 0.0018, 0]
    # np
    npbar = sum(NP_DEF) / len(NP_DEF)
    assert npbar == 2.5 and r(math.sqrt(npbar * 0.95), 3) == 1.541
    assert r(npbar + 3 * math.sqrt(npbar * 0.95), 2) == 7.12 and npbar - 3 * math.sqrt(npbar * 0.95) < 0
    # c
    cbar = sum(C_DEF) / len(C_DEF)
    assert cbar == 5.4 and r(cbar + 3 * math.sqrt(cbar), 2) == 12.37 and cbar - 3 * math.sqrt(cbar) < 0
    c2 = (sum(C_DEF) - 13) / 9
    assert r(c2, 2) == 4.56 and r(c2 + 3 * math.sqrt(c2), 2) == 10.96
    # u
    ubar = sum(U_D) / sum(U_N)
    assert r(ubar, 3) == 6.364
    uu = [ubar + 3 * math.sqrt(ubar / n) for n in U_N]
    ul = [ubar - 3 * math.sqrt(ubar / n) for n in U_N]
    assert [r(x, 2) for x in uu] == [13.93, 12.54, 14.82, 13.27, 13.93]
    assert [r(max(0, x), 2) for x in ul] == [0, 0.18, 0, 0, 0]
    assert [r(d / n, 2) for d, n in zip(U_D, U_N)] == [6.0, 6.67, 3.75, 7.5, 7.0]
    # exam (bank) billing p chart
    assert r(0.11 + 3 * math.sqrt(0.11 * 0.89 / 100), 3) == 0.204 and r(0.11 - 3 * math.sqrt(0.11 * 0.89 / 100), 3) == 0.016
    # your turn: c chart cbar 9
    assert 9 + 3 * 3 == 18 and 9 - 3 * 3 == 0
    # quiz: p chart n=100, pbar .04
    assert r(0.04 + 3 * math.sqrt(0.04 * 0.96 / 100), 4) == 0.0988


def check_06():
    cp = 0.20 / (6 * 0.025)
    assert r(cp, 2) == 1.33 and r(2 * Phi(-4) * 1e6, 0) == 63
    cpk = min(10.10 - 10.04, 10.04 - 9.90) / (3 * 0.025)
    assert r(cpk, 2) == 0.80
    out = Phi((9.90 - 10.04) / 0.025) + 1 - Phi((10.10 - 10.04) / 0.025)
    assert r(out * 1e6, -1) == 8200
    assert [r(1.0 / (6 * s), 2) for s in (0.20, 0.15, 0.12)] == [0.83, 1.11, 1.39]
    assert r(1.0 / (6 * 1.33), 4) == 0.1253
    # out of spec for machine A (centred)
    assert r(2 * Phi(-0.5 / 0.20) * 100, 2) == 1.24
    cpm = 0.20 / (6 * math.sqrt(0.025 ** 2 + 0.04 ** 2))
    assert r(cpm, 2) == 0.71
    # your turn: LSL 18, USL 22, mean 20.5, sd 0.5
    assert r(4 / 3, 2) == 1.33 and r(1.5 / 1.5, 2) == 1.0
    assert r(0.80 / 0.48, 2) == 1.67 and r(8200 / 63, -1) == 130 and r(1.0 / 0.72, 2) == 1.39
    # exam machines
    assert [r(0.8 / (6 * s), 2) for s in (0.13, 0.08, 0.16)] == [1.03, 1.67, 0.83]
    # quiz: Cpk 1 given Cp 0.83: impossible
    assert 10 / 12 < 1


def check_07():
    pa = {p: pa_single(p, 50, 1) for p in (0.01, 0.02, 0.05, 0.08)}
    assert [r(pa[p], 4) for p in (0.01, 0.02, 0.05, 0.08)] == [0.9106, 0.7358, 0.2794, 0.0827]
    assert r(1 - pa[0.01], 4) == 0.0894
    aoq = lambda p: pa_single(p, 50, 1) * p * (1000 - 50) / 1000
    assert r(aoq(0.02), 4) == 0.0140
    best = max((aoq(k / 10000), k / 10000) for k in range(1, 1500))
    assert r(best[0], 4) == 0.0159 and r(best[1], 3) == 0.032
    pd = pa_double(0.03)
    assert r(binom(0, 30, 0.03), 4) == 0.4010 and r(binom(1, 30, 0.03), 4) == 0.3721
    assert r(binom(2, 30, 0.03), 4) == 0.1669 and r(pa_single(0.03, 30, 1), 4) == 0.7731
    assert r(pd, 4) == 0.7556
    asn = 30 + 30 * (binom(1, 30, 0.03) + binom(2, 30, 0.03))
    assert r(asn, 1) == 46.2
    # your turn: n = 20, c = 0, p = 0.05
    assert r(0.95 ** 20, 4) == 0.3585 and r(0.99 ** 10, 4) == 0.9044 and r(0.3721 + 0.1669, 3) == 0.539


def check_08():
    tot = sum(v for _, v in PARETO)
    cum = [sum(v for _, v in PARETO[:k + 1]) for k in range(len(PARETO))]
    assert tot == 100 and cum == [48, 78, 90, 96, 100]
    c = sum(v for _, v in COQ)
    assert c == 30 and r(22 / 30 * 100, 1) == 73.3
    new_total = 3 + 2 + 5 + 22 * 0.6
    assert r(new_total, 1) == 23.2 and r(30 - new_total, 1) == 6.8
    assert 900 / 75 == 12 and 75 * 12 == 900
    assert 1500 / 100 == 15 and r(9 * 0.6, 1) == 5.4 and r(13 * 0.6, 1) == 7.8
    # your turn: Little's law
    assert 240 / 40 == 6


def check_09():
    dpo = 120 / (2000 * 5)
    assert dpo == 0.012 and r(dpo * 1e6, 0) == 12000
    assert r(zinv(1 - dpo), 2) == 2.26 and r(zinv(1 - dpo) + 1.5, 2) == 3.76
    assert r(1 - Phi(4.5), 7) == 0.0000034
    rty = 0.97 * 0.94 * 0.99 * 0.92
    assert r(rty, 4) == 0.8305
    assert r(120 / 2000, 2) == 0.06
    assert r(4 * 0.05, 2) == 0.20 and r(math.sqrt(4 * 0.05 ** 2), 2) == 0.10
    assert r(0.10 / math.sqrt(4), 3) == 0.05 and r(0.10 / 4, 3) == 0.025
    assert r((0.97 + 0.94 + 0.99 + 0.92) / 4, 3) == 0.955 and math.floor(25 / 3200 * 1e6 + 0.5) == 7813
    assert r(zinv(0.99), 2) == 2.33
    k = 800 / 0.5 ** 2
    assert k == 3200 and r(k * 0.2 ** 2, 0) == 128 and r(k * (0.15 ** 2 + 0.1 ** 2), 0) == 104
    assert r(k * 0.15 ** 2, 0) == 72
    # your turn DPMO
    assert r(45 / (1500 * 3) * 1e6, 0) == 10000
    # bank: 2023/24 RTY
    assert r(0.98 * 0.95 * 0.90 * 0.80, 3) == 0.670


def check_bank():
    # 2021/22 Q2a: solidification times, known sigma
    groups = [[12.11, 12.10, 12.11, 12.08], [12.15, 12.12, 12.10, 12.11], [12.09, 12.09, 12.11, 12.15],
              [12.12, 12.10, 12.08, 12.10], [12.09, 12.14, 12.13, 12.12]]
    means = [sum(g) / 4 for g in groups]
    assert [r(m, 2) for m in means] == [12.10, 12.12, 12.11, 12.10, 12.12]
    gm = sum(means) / 5
    assert r(gm, 2) == 12.11 and r(gm + 3 * 0.01, 2) == 12.14 and r(gm - 3 * 0.01, 2) == 12.08
    # 2021/22 Q2c: billing statements
    bills = [4, 10, 12, 3, 9, 11, 10, 22, 13, 10, 8, 12, 9, 10, 21, 10, 8, 12, 10, 16]
    assert sum(bills) == 220
    ucl = 0.11 + 3 * math.sqrt(0.11 * 0.89 / 100)
    assert [i + 1 for i, b in enumerate(bills) if b / 100 > ucl] == [8, 15]
    # 2023/24 summaries
    a2 = 3 / (2.326 * math.sqrt(5))
    assert r(5.363 + a2 * 3.729, 2) == 7.51 and r(5.363 - a2 * 3.729, 2) == 3.21 and r(2.114 * 3.729, 2) == 7.88
    assert r(12 / (6 * 10.85), 2) == 0.18 and r((26.30 - 20.5) / (3 * 10.85), 2) == 0.18
    s = 7.603 / 1.128
    assert r(s, 2) == 6.74 and r(21.68 + 3 * s, 2) == 41.90 and r(21.68 - 3 * s, 2) == 1.46
    assert r(3.267 * 7.603, 2) == 24.84
    # practice set (fresh numbers)
    assert r(40 + 3 * 0.6 / 3, 1) == 40.6 and r(40 - 3 * 0.6 / 3, 1) == 39.4
    cs = [3, 5, 2, 6, 4, 4]
    assert sum(cs) / 6 == 4 and 4 + 3 * 2 == 10
    assert r(90 / 6000 * 1e6, 0) == 15000 and r(zinv(1 - 0.015) + 1.5, 2) == 3.67
    assert r(6 / 4.8, 2) == 1.25 and r(2 / 2.4, 2) == 0.83
    assert r(0.95 * 0.90 * 0.97, 3) == 0.829
    assert 1 + 4 + 6 + 9 == 20 and 15 / 20 == 0.75
    assert 630 / 45 == 14 and 450 / 150 == 3
    rho = 20 / 25
    assert rho == 0.8 and r(rho / (1 - rho), 1) == 4.0 and r(60 / (25 - 20), 1) == 12.0
    assert r(60 * rho / (25 - 20), 1) == 9.6 and r(rho ** 2 / (1 - rho), 1) == 3.2


# ---------------------------------------------------------------- pictures

def control_chart(s, left, top, w, h, values, cl, ucl, lcl, ylabel, ylo, yhi, yticks, fmt, flag=(),
                  xlabel='sample', marks=None, step_limits=None):
    n = len(values)
    p = Plot(s, left, top, w, h, 0.5, n + 0.5, ylo, yhi)
    p.axes(list(range(1, n + 1)), yticks, xlabel, ylabel, yfmt=lambda v: f'{v:g}')
    if step_limits:
        for k, (u, l) in enumerate(step_limits):
            p.curve([(k + 0.6, u), (k + 1.4, u)], TRUE, width=1.8, dash='5 4')
            if l > ylo:
                p.curve([(k + 0.6, l), (k + 1.4, l)], TRUE, width=1.8, dash='5 4')
    else:
        p.curve([(0.5, ucl), (n + 0.5, ucl)], TRUE, width=1.8, dash='5 4')
        if lcl is not None and lcl > ylo:
            p.curve([(0.5, lcl), (n + 0.5, lcl)], TRUE, width=1.8, dash='5 4')
        s.text(*p.P(n + 0.5, ucl), f' UCL {fmt(ucl)}', size=11, anchor='start', color=TRUE, weight='bold')
        if lcl is not None and lcl > ylo:
            s.text(*p.P(n + 0.5, lcl), f' LCL {fmt(lcl)}', size=11, anchor='start', color=TRUE, weight='bold')
    p.curve([(0.5, cl), (n + 0.5, cl)], ACCENT, width=1.5)
    s.text(*p.P(n + 0.5, cl), f' CL {fmt(cl)}', size=11, anchor='start', color=ACCENT, weight='bold')
    p.curve([(k + 1, v) for k, v in enumerate(values)], PIX, width=2)
    for k, v in enumerate(values):
        p.dot(k + 1, v, TRUE if (k + 1) in flag else PIX, r=5 if (k + 1) in flag else 4)
    return p


def fmt_d(d):
    return lambda v: f'{v:.{d}f}'


def normal_pic(name, title, mu, sigma, lsl, usl, x0, x1, xticks, label, fmt, extra=None):
    s = Svg(600, 300, title)
    pk = 1 / (sigma * math.sqrt(2 * math.pi))
    p = Plot(s, 60, 30, 480, 210, x0, x1, 0, pk * 1.2)
    p.axes(xticks, [], label, '', xfmt=fmt)
    xs = [x0 + (x1 - x0) * k / 400 for k in range(401)]
    f = lambda x: math.exp(-0.5 * ((x - mu) / sigma) ** 2) * pk
    for lo, hi in ((x0, lsl), (usl, x1)):
        pts = [(x, f(x)) for x in xs if lo <= x <= hi]
        if len(pts) > 1:
            d = 'M ' + ' L '.join(f'{p.P(x, y)[0]:.1f} {p.P(x, y)[1]:.1f}' for x, y in pts)
            d += f' L {p.P(pts[-1][0], 0)[0]:.1f} {p.P(0, 0)[1]:.1f} L {p.P(pts[0][0], 0)[0]:.1f} {p.P(0, 0)[1]:.1f} Z'
            s.path(d, TRUE, width=0, fill=SHADE)
    p.curve([(x, f(x)) for x in xs], PIX, width=2.5)
    for v, t in ((lsl, 'LSL'), (usl, 'USL')):
        p.curve([(v, 0), (v, pk * 1.12)], TRUE, width=2, dash='6 4')
        s.text(*p.P(v, pk * 1.15), f'{t} {fmt(v)}', size=11, color=TRUE, weight='bold')
    p.curve([(mu, 0), (mu, pk)], ACCENT, width=1.5, dash='3 3')
    if extra:
        extra(s, p)
    s.save(name, OUT)


def bars_pic(name, title, ks, ps, xlabel, highlight, note, ymax):
    s = Svg(560, 290, title)
    p = Plot(s, 60, 25, 460, 200, -0.7, len(ks) - 0.3, 0, ymax)
    yt = [round(ymax * k / 4, 2) for k in range(5)]
    p.axes([], yt, xlabel, 'probability', yfmt=lambda v: f'{v:.2f}')
    for k, (x, pr) in enumerate(zip(ks, ps)):
        (a, b), (c, d) = p.P(k - 0.35, pr), p.P(k + 0.35, 0)
        s.rect(a, b, c - a, d - b, ORANGE if highlight(x) else PIX, opacity=0.85)
        s.text(*p.P(k, -ymax * 0.06), str(x), size=11)
        s.text(*p.P(k, pr + ymax * 0.025), f'{pr:.3f}', size=9)
    s.text(300, 280, note, size=12, weight='bold', color='#b45309')
    s.save(name, OUT)


def box(s, x, y, w, h, text, fill='#dbeafe', size=12):
    s.rect(x, y, w, h, fill, stroke=INK, width=1.5)
    lines = text.split('\n')
    for k, t in enumerate(lines):
        s.text(x + w / 2, y + h / 2 + 5 + 15 * (k - (len(lines) - 1) / 2), t, size=size, weight='bold')


def arrow(s, x1, y1, x2, y2, color=INK, width=2):
    s.line(x1, y1, x2, y2, color=color, width=width)
    L = math.hypot(x2 - x1, y2 - y1)
    ux, uy = (x2 - x1) / L, (y2 - y1) / L
    s.path(f'M {x2 - 10 * ux - 5 * uy:.1f} {y2 - 10 * uy + 5 * ux:.1f} L {x2:.1f} {y2:.1f} '
           f'L {x2 - 10 * ux + 5 * uy:.1f} {y2 - 10 * uy - 5 * ux:.1f} Z', color, width=1, fill=color)


def pictures_01():
    s = Svg(640, 280, 'Specification limits come from the customer and sit outside the process; control limits come '
                      'from the process data, at the mean plus or minus three standard errors of the plotted statistic. '
                      'A process can be in control yet still make parts outside the specification')
    p = Plot(s, 60, 30, 440, 200, 0.5, 12.5, 94, 106)
    p.axes(list(range(1, 13)), [94, 97, 100, 103, 106], 'sample', 'diameter (mm)')
    vals = [100.4, 99.2, 100.9, 99.8, 100.1, 98.9, 100.6, 101.2, 99.5, 100.2, 99.7, 100.8]
    p.curve([(k + 1, v) for k, v in enumerate(vals)], PIX)
    for k, v in enumerate(vals):
        p.dot(k + 1, v, PIX)
    for v, t, c, dsh in ((102.5, 'UCL (process)', TRUE, '5 4'), (97.5, 'LCL (process)', TRUE, '5 4'),
                         (100, 'CL = target', ACCENT, None), (104.5, 'USL (customer)', PURPLE, '10 4'),
                         (95.5, 'LSL (customer)', PURPLE, '10 4')):
        p.curve([(0.5, v), (12.5, v)], c, width=2, dash=dsh)
        s.text(*p.P(12.6, v), t, size=11, anchor='start', color=c, weight='bold')
    s.save('sqc-01-limits.svg', OUT)
    s = Svg(620, 220, 'The history of quality control as a timeline: Shewhart invents the control chart at Bell Labs in '
                      '1924; Dodge and Romig develop acceptance sampling in the 1920s and 30s; military standards in '
                      'the Second World War; Deming and Juran teach Japan from 1950; TQM and ISO 9000 in the 1980s; '
                      'Motorola launches Six Sigma in 1987')
    s.line(30, 100, 590, 100, width=2)
    ev = [(1924, 'Shewhart', 'control chart'), (1930, 'Dodge and', 'Romig: sampling'), (1942, 'wartime', 'standards'),
          (1950, 'Deming, Juran', 'in Japan'), (1980, 'TQM,', 'ISO 9000 (1987)'), (1987, 'Motorola', 'Six Sigma')]
    for k, (yr, a, b) in enumerate(ev):
        x = 70 + 95 * k
        s.circle(x, 100, 7, [PIX, PIX, GREY, ACCENT, ORANGE, PURPLE][k])
        s.text(x, 80, str(yr), size=12, weight='bold')
        s.text(x, 128, a, size=11)
        s.text(x, 143, b, size=11)
    s.text(310, 190, 'from inspecting the product to controlling, then improving, the process', size=12,
           color='#374151', weight='bold')
    s.save('sqc-01-history.svg', OUT)


def pictures_02():
    normal_pic('sqc-02-centred.svg', 'Worked example 1: fill volumes normal with mean 500 ml and standard deviation '
               '2 ml against a specification of 495 to 505 ml. Each tail beyond z = 2.5 holds 0.62 percent, so 1.24 '
               'percent of bottles are out of specification', 500, 2, 495, 505, 492, 508,
               [492, 495, 500, 505, 508], 'fill volume (ml)', fmt_d(0),
               extra=lambda s, p: s.text(*p.P(500, 0.215), '1.24% outside (0.62% each tail)', size=12,
                                         color=TRUE, weight='bold'))
    normal_pic('sqc-02-offcentre.svg', 'Worked example 2: the same spread with the mean drifted to 501.5 ml. The low '
               'tail shrinks to 0.06 percent but the high tail grows to 4.01 percent: 4.06 percent out of '
               'specification, more than three times as much', 501.5, 2, 495, 505, 492, 510,
               [492, 495, 500, 505, 510], 'fill volume (ml)', fmt_d(0),
               extra=lambda s, p: s.text(*p.P(507.2, 0.11), '4.01% above', size=12, color=TRUE, weight='bold'))
    bars_pic('sqc-02-binomial.svg', 'Worked example 3: the binomial distribution for 50 items with a 2 percent '
             'defect rate. No defectives has probability 0.364, one has 0.372, and two or more 0.264',
             list(range(7)), [binom(k, 50, 0.02) for k in range(7)], 'defectives in a sample of 50',
             lambda x: x >= 2, 'P(2 or more) = 1 - 0.364 - 0.372 = 0.264', 0.40)
    bars_pic('sqc-02-poisson.svg', 'Worked example 4: the Poisson distribution with a mean of 3 scratches per panel. '
             'No scratches has probability 0.050; five or fewer 0.916', list(range(10)),
             [pois(k, 3) for k in range(10)], 'scratches on a panel', lambda x: x > 5,
             'P(more than 5) = 1 - 0.916 = 0.084', 0.25)
    s = Svg(620, 290, 'Two run charts. Top: only common causes, so the points wander randomly about one level. '
                      'Bottom: a special cause (a new batch of material at sample 11) shifts the level upwards')
    import random
    rnd = random.Random(7)
    a = [10 + rnd.gauss(0, 0.6) for _ in range(20)]
    b = [10 + rnd.gauss(0, 0.6) + (2.2 if k >= 10 else 0) for k in range(20)]
    for row, (vals, lab) in enumerate(((a, 'common causes only: stable'), (b, 'special cause at sample 11: shift'))):
        p = Plot(s, 60, 20 + 135 * row, 500, 95, 0.5, 20.5, 7, 14)
        p.axes([1, 5, 10, 15, 20], [8, 10, 12], 'sample' if row else '', '')
        p.curve([(k + 1, v) for k, v in enumerate(vals)], PIX)
        for k, v in enumerate(vals):
            p.dot(k + 1, v, TRUE if row and k >= 10 else PIX, r=3.5)
        s.text(*p.P(1, 13.4), lab, size=12, anchor='start', weight='bold', color=TRUE if row else ACCENT)
    s.save('sqc-02-causes.svg', OUT)


def pictures_03():
    s = Svg(620, 300, 'A Shewhart control chart: a centre line at the mean of the plotted statistic, control limits '
                      'three standard errors above and below it, and zones A, B and C at one, two and three sigma that '
                      'the run rules use. One point beyond the upper limit signals a special cause')
    vals = [0.4, -0.8, 1.2, 0.3, -1.5, 0.7, -0.2, 3.4, 0.5, -0.6, 1.0, -0.3]
    p = Plot(s, 60, 25, 450, 230, 0.5, 12.5, -4, 4)
    p.axes(list(range(1, 13)), [-3, -2, -1, 0, 1, 2, 3], 'sample', 'standard errors from CL',
           yfmt=lambda v: f'{v:+d}' if v else '0')
    for z, c in ((3, TRUE), (-3, TRUE), (2, ORANGE), (-2, ORANGE), (1, GREY), (-1, GREY)):
        p.curve([(0.5, z), (12.5, z)], c, width=1.5 if abs(z) == 3 else 1, dash='5 4')
    p.curve([(0.5, 0), (12.5, 0)], ACCENT, width=1.5)
    for z, t in ((2.5, 'A'), (1.5, 'B'), (0.5, 'C'), (-0.5, 'C'), (-1.5, 'B'), (-2.5, 'A')):
        s.text(*p.P(12.8, z - 0.15), f'zone {t}', size=10, anchor='start', color='#6b7280')
    s.text(*p.P(12.8, 3 - 0.1), 'UCL', size=11, anchor='start', color=TRUE, weight='bold')
    s.text(*p.P(12.8, -3 - 0.1), 'LCL', size=11, anchor='start', color=TRUE, weight='bold')
    p.curve([(k + 1, v) for k, v in enumerate(vals)], PIX)
    for k, v in enumerate(vals):
        p.dot(k + 1, v, TRUE if abs(v) > 3 else PIX)
    s.save('sqc-03-shewhart.svg', OUT)
    s = Svg(600, 300, 'Worked examples 1 and 2: the normal curve of the plotted statistic. Three-sigma limits leave '
                      '0.27 percent in the tails, one false alarm every 370 samples; two-sigma limits leave 4.55 '
                      'percent, one every 22')
    p = Plot(s, 60, 30, 480, 210, -4, 4, 0, 0.45)
    p.axes([-4, -3, -2, -1, 0, 1, 2, 3, 4], [], 'standard errors from the centre line', '')
    xs = [-4 + 8 * k / 400 for k in range(401)]
    f = lambda x: math.exp(-x * x / 2) / math.sqrt(2 * math.pi)
    for lo, hi, col in ((-4, -3, TRUE), (3, 4, TRUE), (-3, -2, ORANGE), (2, 3, ORANGE)):
        pts = [(x, f(x)) for x in xs if lo <= x <= hi]
        d = 'M ' + ' L '.join(f'{p.P(x, y)[0]:.1f} {p.P(x, y)[1]:.1f}' for x, y in pts)
        d += f' L {p.P(hi, 0)[0]:.1f} {p.P(0, 0)[1]:.1f} L {p.P(lo, 0)[0]:.1f} {p.P(0, 0)[1]:.1f} Z'
        s.path(d, col, width=0, fill=col)
    p.curve([(x, f(x)) for x in xs], PIX, width=2.5)
    s.text(*p.P(2.6, 0.12), 'beyond 2\u03c3: 4.55%', size=12, color='#b45309', weight='bold')
    s.text(*p.P(3.2, 0.05), 'beyond 3\u03c3: 0.27%', size=12, color=TRUE, weight='bold')
    s.text(*p.P(-2.6, 0.12), 'ARL\u2080 = 22', size=12, color='#b45309', weight='bold')
    s.text(*p.P(-3.2, 0.05), 'ARL\u2080 = 370', size=12, color=TRUE, weight='bold')
    s.save('sqc-03-alpha.svg', OUT)
    s = Svg(600, 310, 'Worked examples 3 and 4: the chance of catching a shift on each sample, 1 minus beta, against '
                      'the size of the shift in process standard deviations, for samples of 4 and of 9. A 1 sigma shift '
                      'is caught with probability 0.16 per sample (ARL 6.3) when n is 4, and 0.5 (ARL 2) when n is 9')
    p = Plot(s, 70, 25, 470, 220, 0, 3, 0, 1)
    p.axes([0, 0.5, 1, 1.5, 2, 2.5, 3], [0, 0.25, 0.5, 0.75, 1], 'shift in the mean (process \u03c3)',
           'P(signal on one sample)', xfmt=lambda v: f'{v:g}', yfmt=lambda v: f'{v:g}')
    for n, col in ((4, PIX), (9, ORANGE)):
        pts = []
        for k in range(301):
            dlt = 3 * k / 300 * math.sqrt(n)
            pts.append((3 * k / 300, 1 - (Phi(3 - dlt) - Phi(-3 - dlt))))
        p.curve(pts, col)
        s.text(*p.P(1.65 if n == 4 else 0.62, 0.62 if n == 4 else 0.9), f'n = {n}', size=12, color=col,
               weight='bold', anchor='start')
    p.dot(1, 1 - 0.8413, TRUE)
    s.text(*p.P(1.05, 0.1), '0.159, ARL 6.3', size=11, color=TRUE, anchor='start', weight='bold')
    p.dot(1, 0.5, TRUE)
    s.text(*p.P(1.05, 0.46), '0.5, ARL 2', size=11, color=TRUE, anchor='start', weight='bold')
    s.save('sqc-03-power.svg', OUT)


def pictures_03a():
    s = Svg(640, 360, 'Six patterns that signal special causes even inside the limits: a trend (tool wear), a sudden '
                      'shift (new material), cycles (shifts or temperature), a run of eight on one side, hugging the '
                      'centre line (mixed or mis-calculated data) and erratic jumps (over-adjustment)')
    import random
    rnd = random.Random(11)
    pats = [('trend', [-1.6 + 0.3 * k + rnd.gauss(0, 0.2) for k in range(12)]),
            ('sudden shift', [rnd.gauss(-0.8, 0.3) if k < 6 else rnd.gauss(1.4, 0.3) for k in range(12)]),
            ('cycles', [1.8 * math.sin(k * 2 * math.pi / 6) for k in range(12)]),
            ('run of 8 above', [rnd.gauss(-0.6, 0.3) for _ in range(4)] + [0.3 + abs(rnd.gauss(0.6, 0.4)) for _ in range(8)]),
            ('hugging the CL', [rnd.gauss(0, 0.15) for _ in range(12)]),
            ('erratic', [(2.6 if k % 2 else -2.5) + rnd.gauss(0, 0.2) for k in range(12)])]
    for k, (name, vals) in enumerate(pats):
        cx, cy = 20 + 210 * (k % 3), 20 + 170 * (k // 3)
        p = Plot(s, cx + 10, cy + 20, 180, 110, 0.5, 12.5, -3.4, 3.4)
        s.rect(cx + 10, cy + 20, 180, 110, '#f9fafb', stroke=GREY)
        for z in (3, -3):
            p.curve([(0.5, z), (12.5, z)], TRUE, width=1.2, dash='4 3')
        p.curve([(0.5, 0), (12.5, 0)], ACCENT, width=1.2)
        p.curve([(i + 1, v) for i, v in enumerate(vals)], PIX, width=1.8)
        for i, v in enumerate(vals):
            p.dot(i + 1, v, PIX, r=2.8)
        s.text(cx + 100, cy + 150, name, size=12, weight='bold')
    s.save('sqc-03a-patterns.svg', OUT)
    med = 50.3
    s = Svg(700, 300, 'Worked examples 1 and 2: twenty sample means about their median of 50.3. Points above are '
                      'marked A and below B, giving 11 runs above and below; the up and down steps between points '
                      'also form 12 runs. Neither count is far from what chance gives')
    p = Plot(s, 60, 25, 520, 200, 0.5, 20.5, 48, 53.4)
    p.axes(list(range(1, 21)), [48, 49, 50, 51, 52], 'sample', 'mean')
    p.curve([(0.5, med), (20.5, med)], ACCENT, width=1.5, dash='5 4')
    s.text(*p.P(20.6, med), ' median 50.3', size=11, anchor='start', color=ACCENT, weight='bold')
    p.curve([(k + 1, v) for k, v in enumerate(RUN_DATA)], PIX)
    for k, v in enumerate(RUN_DATA):
        p.dot(k + 1, v, ORANGE if v > med else PIX)
        s.text(*p.P(k + 1, 52.6), 'A' if v > med else 'B', size=11, weight='bold',
               color='#b45309' if v > med else PIX)
    ud = ['U' if b > a else 'D' for a, b in zip(RUN_DATA, RUN_DATA[1:])]
    for k, c in enumerate(ud):
        s.text(*p.P(k + 1.5, 53.05), c, size=10, color=PURPLE, weight='bold')
    s.text(350, 288, 'above/below: 11 runs (expected 11)    up/down: 12 runs (expected 13)', size=12,
           weight='bold', color='#374151')
    s.save('sqc-03a-runs.svg', OUT)
    s = Svg(620, 300, 'Worked examples 3 and 4: run rules. Left: points 4 and 6 are beyond plus 2 sigma within three '
                      'points, so rule 2 signals at point 6. Right: points 3 to 10 all lie above the centre line, a '
                      'run of eight, so rule 4 signals at point 10')
    for col, (vals, lim, title, flag) in enumerate(((RULE_Z, 2, 'rule 2: 2 of 3 beyond 2\u03c3', [4, 6]),
                                                     (RUN_Z, 0, 'rule 4: 8 in a row above CL', list(range(3, 11))))):
        p = Plot(s, 70 + 300 * col, 40, 230, 200, 0.5, len(vals) + 0.5, -3.4, 3.4)
        p.axes(list(range(1, len(vals) + 1)), [-3, -2, -1, 0, 1, 2, 3], 'sample', '\u03c3 from CL' if col == 0 else '',
               yfmt=lambda v: f'{v:+d}' if v else '0')
        for z, c in ((3, TRUE), (-3, TRUE), (2, ORANGE), (-2, ORANGE), (1, GREY), (-1, GREY)):
            p.curve([(0.5, z), (len(vals) + 0.5, z)], c, width=1.2, dash='4 3')
        p.curve([(0.5, 0), (len(vals) + 0.5, 0)], ACCENT, width=1.4)
        p.curve([(k + 1, v) for k, v in enumerate(vals)], PIX)
        for k, v in enumerate(vals):
            p.dot(k + 1, v, TRUE if (k + 1) in flag else PIX)
        s.text(50 + 300 * col + 120, 28, title, size=12, weight='bold', color=TRUE)
    s.save('sqc-03a-rules.svg', OUT)


def pictures_04():
    means, ranges, xbb, rbar, ucl, lcl, rucl, _ = xbar_r(BAGS)
    s = Svg(640, 440, 'Worked example 1: x-bar and R charts for eight samples of four bag weights. The x-bar chart has '
                      'centre 500.25 g and limits 496.97 and 503.53 g; the R chart has centre 4.5 g and upper limit '
                      '10.27 g. Every point is inside its limits')
    control_chart(s, 70, 20, 450, 160, means, xbb, ucl, lcl, 'mean (g)', 496, 504.5, [496, 498, 500, 502, 504],
                  fmt_d(2), xlabel='')
    control_chart(s, 70, 240, 450, 150, ranges, rbar, rucl, None, 'range (g)', 0, 11.5, [0, 2, 4, 6, 8, 10],
                  fmt_d(2))
    s.save('sqc-04-xbar-r.svg', OUT)
    s = Svg(640, 260, 'Worked example 2: an x-bar chart with known sigma. Limits 11.91 and 12.09 mm around 12.00 mm; '
                      'sample 4, with mean 12.10 mm, is above the upper limit')
    control_chart(s, 70, 20, 450, 180, RODS_MEANS, 12.0, 12.09, 11.91, 'mean (mm)', 11.88, 12.12,
                  [11.9, 11.95, 12.0, 12.05, 12.1], fmt_d(2), flag=(4,))
    s.save('sqc-04-known-sigma.svg', OUT)
    mr = [abs(b - a) for a, b in zip(DELIVERY, DELIVERY[1:])]
    mrbar = sum(mr) / len(mr)
    s = Svg(640, 440, 'Worked example 3: individuals and moving range charts for ten daily delivery times. The I chart '
                      'has centre 43.5 minutes and limits 30.50 and 56.50; the MR chart has centre 4.89 and upper limit '
                      '15.97. All points are in control')
    control_chart(s, 70, 20, 450, 160, DELIVERY, 43.5, 43.5 + 3 * mrbar / 1.128, 43.5 - 3 * mrbar / 1.128,
                  'minutes', 28, 59, [30, 35, 40, 45, 50, 55], fmt_d(2), xlabel='')
    p = control_chart(s, 70, 240, 450, 150, [None] + mr, mrbar, 3.267 * mrbar, None, 'moving range', 0, 17.5,
                      [0, 4, 8, 12, 16], fmt_d(2), xlabel='day') if False else None
    p = Plot(s, 70, 240, 450, 150, 0.5, 10.5, 0, 17.5)
    p.axes(list(range(1, 11)), [0, 4, 8, 12, 16], 'day', 'moving range')
    p.curve([(0.5, 3.267 * mrbar), (10.5, 3.267 * mrbar)], TRUE, width=1.8, dash='5 4')
    p.curve([(0.5, mrbar), (10.5, mrbar)], ACCENT, width=1.5)
    s.text(*p.P(10.5, 3.267 * mrbar), f' UCL {3.267 * mrbar:.2f}', size=11, anchor='start', color=TRUE, weight='bold')
    s.text(*p.P(10.5, mrbar), f' CL {mrbar:.2f}', size=11, anchor='start', color=ACCENT, weight='bold')
    p.curve([(k + 2, v) for k, v in enumerate(mr)], PIX)
    for k, v in enumerate(mr):
        p.dot(k + 2, v, PIX)
    s.save('sqc-04-imr.svg', OUT)
    s = Svg(640, 440, 'Worked example 4: Phase I. Top: with all six samples the x-bar limits are 19.63 and 20.97, and '
                      'sample 4 (21.8) is above. Bottom: after removing sample 4, whose cause was found, the revised '
                      'limits are 19.34 and 20.66, and the other five samples are inside')
    control_chart(s, 70, 20, 450, 160, PHASE1_MEANS, 20.3, 20.3 + 0.577 * 7 / 6, 20.3 - 0.577 * 7 / 6, 'mean',
                  19, 22.2, [19, 19.5, 20, 20.5, 21, 21.5, 22], fmt_d(2), flag=(4,), xlabel='')
    kept = [m for i, m in enumerate(PHASE1_MEANS) if i != 3]
    control_chart(s, 70, 240, 450, 150, kept, 20.0, 20.0 + 0.577 * 1.14, 20.0 - 0.577 * 1.14, 'mean', 19, 21,
                  [19, 19.5, 20, 20.5, 21], fmt_d(2), xlabel='sample (4 removed)')
    s.save('sqc-04-phase1.svg', OUT)


def pictures_05():
    pbar, sp = 0.06, math.sqrt(0.06 * 0.94 / 200)
    s = Svg(640, 270, 'Worked example 1: a p chart for ten days of 200 units. Centre 0.06, limits 0.0096 and 0.1104; '
                      'day 8, at 0.125, is above the upper limit')
    control_chart(s, 70, 20, 450, 190, [d / 200 for d in P_DEF], pbar, pbar + 3 * sp, pbar - 3 * sp,
                  'fraction defective', 0, 0.14, [0, 0.03, 0.06, 0.09, 0.12], fmt_d(3), flag=(8,), xlabel='day')
    s.save('sqc-05-p.svg', OUT)
    pv = 0.06
    lims = [(pv + 3 * math.sqrt(pv * 0.94 / n), pv - 3 * math.sqrt(pv * 0.94 / n)) for n in PV_N]
    s = Svg(640, 270, 'Worked example 2: a p chart with varying sample sizes. The limits step in and out with n: '
                      'widest for the 50-unit day (0.161), narrowest for the 150-unit day (0.118). Every point is '
                      'inside its own limit')
    control_chart(s, 70, 20, 450, 190, [d / n for d, n in zip(PV_D, PV_N)], pv, None, None, 'fraction defective',
                  0, 0.18, [0, 0.04, 0.08, 0.12, 0.16], fmt_d(3), step_limits=lims, xlabel='day')
    s.save('sqc-05-p-varying.svg', OUT)
    s = Svg(640, 270, 'Worked example 3: an np chart for eight samples of 50. Centre 2.5 defectives, upper limit 7.12, '
                      'lower limit 0. All points are inside')
    control_chart(s, 70, 20, 450, 190, NP_DEF, 2.5, 2.5 + 3 * math.sqrt(2.5 * 0.95), 0, 'defectives', 0, 8,
                  [0, 2, 4, 6, 8], fmt_d(2))
    s.save('sqc-05-np.svg', OUT)
    s = Svg(640, 270, 'Worked example 4: a c chart for scratches on ten panels. Centre 5.4, upper limit 12.37; panel 9, '
                      'with 13 scratches, is above it')
    control_chart(s, 70, 20, 450, 190, C_DEF, 5.4, 5.4 + 3 * math.sqrt(5.4), 0, 'scratches', 0, 14,
                  [0, 3, 6, 9, 12], fmt_d(2), flag=(9,), xlabel='panel')
    s.save('sqc-05-c.svg', OUT)
    ub = sum(U_D) / sum(U_N)
    lims = [(ub + 3 * math.sqrt(ub / n), ub - 3 * math.sqrt(ub / n)) for n in U_N]
    s = Svg(640, 270, 'Worked example 5: a u chart for five rolls of cloth of different sizes. Centre 6.36 defects '
                      'per 100 square metres; the upper limits range from 12.54 to 14.82. All points are inside')
    control_chart(s, 70, 20, 450, 190, [d / n for d, n in zip(U_D, U_N)], ub, None, None, 'defects per 100 m\u00b2',
                  0, 16, [0, 4, 8, 12, 16], fmt_d(2), step_limits=lims, xlabel='roll')
    s.save('sqc-05-u.svg', OUT)


def pictures_06():
    normal_pic('sqc-06-centred.svg', 'Worked example 1: a centred process, mean 10.00 mm and standard deviation '
               '0.025 mm, against limits 9.90 and 10.10 mm. The specification is 8 sigma wide: Cp = Cpk = 1.33, '
               'about 63 parts per million out', 10.0, 0.025, 9.90, 10.10, 9.86, 10.14,
               [9.9, 9.95, 10.0, 10.05, 10.1], 'diameter (mm)', fmt_d(2))
    normal_pic('sqc-06-offcentre.svg', 'Worked example 2: the same spread with the mean at 10.04 mm. Cp is still 1.33 '
               'but Cpk falls to 0.80, and about 8,200 parts per million fall above the upper limit', 10.04, 0.025,
               9.90, 10.10, 9.86, 10.16, [9.9, 9.95, 10.0, 10.05, 10.1, 10.15], 'diameter (mm)', fmt_d(2))
    s = Svg(620, 300, 'Worked example 3: three machines against the same 1.0 mm tolerance. Machine A (sigma 0.20) spreads '
                      'wider than the tolerance, Cp 0.83; B (0.15) gives Cp 1.11; C (0.12) gives Cp 1.39 and is the '
                      'only one above 1.33')
    p = Plot(s, 60, 30, 480, 210, 48.9, 51.1, 0, 3.6)
    p.axes([49, 49.5, 50, 50.5, 51], [], 'diameter (mm)', '', xfmt=fmt_d(1))
    xs = [48.9 + 2.2 * k / 400 for k in range(401)]
    for sd, col, name in ((0.20, TRUE, 'A: Cp 0.83'), (0.15, ORANGE, 'B: Cp 1.11'), (0.12, ACCENT, 'C: Cp 1.39')):
        f = lambda x: math.exp(-0.5 * ((x - 50) / sd) ** 2) / (sd * math.sqrt(2 * math.pi))
        p.curve([(x, f(x)) for x in xs], col)
        s.text(*p.P(50.62, f(50) * 0.92), name, size=12, color=col, weight='bold', anchor='start')
    for v, t in ((49.5, 'LSL'), (50.5, 'USL')):
        p.curve([(v, 0), (v, 3.45)], PURPLE, width=2, dash='6 4')
        s.text(*p.P(v, 3.5), t, size=11, color=PURPLE, weight='bold')
    s.save('sqc-06-machines.svg', OUT)


def pictures_07():
    s = Svg(620, 310, 'Worked examples 1 and 2: the OC curve of the plan n = 50, c = 1. A lot with 1 percent defective '
                      'is accepted 91 percent of the time (producer\u2019s risk 0.089); 2 percent, 74 percent; 8 percent, '
                      'only 8.3 percent (consumer\u2019s risk)')
    p = Plot(s, 70, 25, 470, 220, 0, 0.12, 0, 1)
    p.axes([0, 0.02, 0.04, 0.06, 0.08, 0.10, 0.12], [0, 0.25, 0.5, 0.75, 1], 'lot fraction defective p',
           'probability of acceptance', xfmt=lambda v: f'{v:.2f}', yfmt=lambda v: f'{v:g}')
    p.curve([(k / 1000, pa_single(k / 1000, 50, 1)) for k in range(121)], PIX)
    for pp, lab, dx in ((0.01, 'AQL 0.01: 0.911', 0.004), (0.02, '0.02: 0.736', 0.004), (0.08, 'LTPD 0.08: 0.083', 0.003)):
        v = pa_single(pp, 50, 1)
        p.dot(pp, v, TRUE)
        s.text(*p.P(pp + dx, v + 0.04), lab, size=11, anchor='start', color=TRUE, weight='bold')
    s.save('sqc-07-oc.svg', OUT)
    s = Svg(620, 300, 'Worked example 3: average outgoing quality for the plan n = 50, c = 1 with lots of 1000 and '
                      'rejected lots screened. AOQ rises with incoming quality, peaks at about 1.59 percent (the AOQL) '
                      'near p = 0.032, then falls as more lots are rejected and screened')
    p = Plot(s, 70, 25, 470, 210, 0, 0.12, 0, 0.018)
    p.axes([0, 0.02, 0.04, 0.06, 0.08, 0.10, 0.12], [0, 0.005, 0.010, 0.015], 'incoming fraction defective p',
           'AOQ', xfmt=lambda v: f'{v:.2f}', yfmt=lambda v: f'{v:.3f}')
    aoq = lambda q: pa_single(q, 50, 1) * q * 0.95
    p.curve([(k / 1000, aoq(k / 1000)) for k in range(121)], PIX)
    p.curve([(0, 0.0159), (0.12, 0.0159)], TRUE, width=1.5, dash='5 4')
    s.text(*p.P(0.07, 0.0165), 'AOQL \u2248 0.0159', size=12, color=TRUE, weight='bold')
    p.dot(0.02, aoq(0.02), ORANGE)
    s.text(*p.P(0.0215, aoq(0.02) - 0.0012), 'p = 0.02: AOQ 0.0140', size=11, anchor='start', color='#b45309',
           weight='bold')
    s.save('sqc-07-aoq.svg', OUT)
    s = Svg(640, 260, 'Worked example 4: a double sampling plan. Take 30; accept on 0 defectives, reject on 3 or more; '
                      'on 1 or 2, take 30 more and accept if the total is 2 or fewer')
    box(s, 20, 95, 130, 50, 'sample 30\ncount d\u2081', '#dbeafe')
    box(s, 230, 20, 110, 40, 'accept', '#d1fae5')
    box(s, 230, 190, 110, 40, 'reject', '#fee2e2')
    box(s, 230, 95, 130, 50, 'sample 30 more\ncount d\u2082', '#fef3c7')
    box(s, 470, 40, 130, 40, 'accept', '#d1fae5')
    box(s, 470, 160, 130, 40, 'reject', '#fee2e2')
    arrow(s, 150, 105, 228, 45)
    s.text(175, 62, 'd\u2081 = 0', size=11, weight='bold')
    arrow(s, 150, 135, 228, 205)
    s.text(170, 192, 'd\u2081 \u2265 3', size=11, weight='bold')
    arrow(s, 150, 120, 228, 120)
    s.text(190, 113, '1 or 2', size=11, weight='bold')
    arrow(s, 360, 110, 468, 62)
    s.text(395, 72, 'd\u2081 + d\u2082 \u2264 2', size=11, weight='bold', anchor='end')
    arrow(s, 360, 130, 468, 178)
    s.text(395, 175, 'd\u2081 + d\u2082 \u2265 3', size=11, weight='bold', anchor='end')
    s.save('sqc-07-double.svg', OUT)


def pictures_08():
    s = Svg(620, 320, 'Worked example 1: a Pareto chart of 100 defects. Misaligned labels (48) and scratches (30) are '
                      '78 percent of the total; the cumulative line passes 78 percent after two causes')
    p = Plot(s, 70, 25, 460, 210, -0.6, 4.6, 0, 100)
    p.axes([], [0, 25, 50, 75, 100], '', 'defects (and cumulative %)')
    cum = 0
    pts = []
    for k, (name, v) in enumerate(PARETO):
        (a, b), (c, d) = p.P(k - 0.38, v), p.P(k + 0.38, 0)
        s.rect(a, b, c - a, d - b, ORANGE if k < 2 else PIX, opacity=0.85)
        s.text(*p.P(k, v + 3), str(v), size=11, weight='bold')
        for j, w in enumerate(name.split(' ')):
            s.text(*p.P(k, -9 - 8 * j), w, size=11)
        cum += v
        pts.append((k, cum))
    p.curve(pts, TRUE)
    for k, c in pts:
        p.dot(k, c, TRUE)
        s.text(*p.P(k - 0.1, c + 3), f'{c}%', size=10, color=TRUE, weight='bold', anchor='end')
    s.save('sqc-08-pareto.svg', OUT)
    s = Svg(640, 300, 'A cause-and-effect (fishbone) diagram for the effect "misaligned labels", with the six M '
                      'bones: man, machine, material, method, measurement and mother nature, each with an example cause')
    s.line(40, 150, 520, 150, width=3)
    box(s, 520, 125, 110, 50, 'misaligned\nlabels', '#fee2e2')
    bones = [('man', 'untrained operator'), ('machine', 'worn guide roller'), ('material', 'curled label stock'),
             ('method', 'no set-up check'), ('measurement', 'gauge not calibrated'), ('mother nature', 'humid store')]
    for k, (b, ex) in enumerate(bones):
        x = 130 + 140 * (k % 3)
        top = k < 3
        y0 = 50 if top else 250
        s.line(x, y0, x + 60, 150, width=2)
        s.text(x, y0 - 10 if top else y0 + 18, b, size=12, weight='bold', color=PIX)
        s.text(x + 34, (y0 + 150) / 2 + (0 if top else 10), ex, size=10, anchor='end' if False else 'start',
               color='#374151')
    s.save('sqc-08-fishbone.svg', OUT)
    s = Svg(600, 300, 'The PDCA cycle as four quarters of a wheel: Plan the change, Do it on a small scale, Check the '
                      'results, Act to standardise it or go round again')
    cx, cy, R = 300, 150, 110
    cols = ['#dbeafe', '#d1fae5', '#fef3c7', '#fee2e2']
    words = [('Plan', 'find the problem,\nplan a change'), ('Do', 'try it small'), ('Check', 'measure the\nresult'),
             ('Act', 'standardise,\nor repeat')]
    for k in range(4):
        a0, a1 = math.radians(-90 + 90 * k), math.radians(90 * k)
        x0, y0 = cx + R * math.cos(a0), cy + R * math.sin(a0)
        x1, y1 = cx + R * math.cos(a1), cy + R * math.sin(a1)
        s.path(f'M {cx} {cy} L {x0:.1f} {y0:.1f} A {R} {R} 0 0 1 {x1:.1f} {y1:.1f} Z', INK, width=1.5, fill=cols[k])
        am = math.radians(-45 + 90 * k)
        tx, ty = cx + 0.55 * R * math.cos(am), cy + 0.55 * R * math.sin(am)
        s.text(tx, ty - 4, words[k][0], size=15, weight='bold')
        for j, w in enumerate(words[k][1].split('\n')):
            s.text(cx + 1.62 * R * math.cos(am), cy + 1.2 * R * math.sin(am) + 14 * j, w, size=11, color='#374151')
    s.save('sqc-08-pdca.svg', OUT)
    s = Svg(600, 300, 'Worked example 2: cost of quality before and after spending 2 million naira more on prevention. '
                      'Failure costs fall from 22 to 13.2 million, and the total from 30 to 23.2 million')
    p = Plot(s, 70, 25, 440, 210, -0.6, 1.6, 0, 32)
    p.axes([], [0, 8, 16, 24, 32], '', 'million naira')
    stacks = [[3, 5, 9, 13], [5, 5, 9 * 0.6, 13 * 0.6]]
    cols = [ACCENT, PIX, ORANGE, TRUE]
    for k, st in enumerate(stacks):
        base = 0
        for v, c in zip(st, cols):
            (a, b), (cc, d) = p.P(k - 0.3, base + v), p.P(k + 0.3, base)
            s.rect(a, b, cc - a, d - b, c, opacity=0.85)
            base += v
        s.text(*p.P(k, base + 1), f'total {base:.1f}', size=12, weight='bold')
        s.text(*p.P(k, -2.5), ['before', 'after'][k], size=12, weight='bold')
    for j, (lab, c) in enumerate(zip(['prevention', 'appraisal', 'internal failure', 'external failure'], cols)):
        s.rect(450, 60 + 24 * j, 14, 14, c)
        s.text(470, 72 + 24 * j, lab, size=11, anchor='start')
    s.save('sqc-08-coq.svg', OUT)
    s = Svg(600, 290, 'The ISO 9001 documentation pyramid: the quality manual (policy) at the top, then procedures (who and '
                      'when), then work instructions (how), with records and forms (evidence) as the wide base')
    levels = [('Level 1: quality manual', 'policy and scope', '#dbeafe'), ('Level 2: procedures', 'who does what, when',
              '#d1fae5'), ('Level 3: work instructions', 'how a task is done', '#fef3c7'),
              ('Level 4: records and forms', 'evidence it was done', '#ede9fe')]
    for k, (a, b, c) in enumerate(levels):
        y0, y1 = 20 + 62 * k, 20 + 62 * (k + 1)
        hw0, hw1 = 60 + 60 * k, 60 + 60 * (k + 1)
        s.path(f'M {300 - hw0} {y0} L {300 + hw0} {y0} L {300 + hw1} {y1} L {300 - hw1} {y1} Z', INK, width=1.5, fill=c)
        s.text(300, y0 + 28, a, size=12, weight='bold')
        s.text(300, y0 + 45, b, size=11, color='#374151')
    s.save('sqc-08a-pyramid.svg', OUT)


def pictures_09():
    s = Svg(620, 300, 'Six Sigma: specification limits six standard deviations from the target. Allowing the mean to '
                      'drift 1.5 sigma over the long term leaves 4.5 sigma to the nearer limit, which is 3.4 defects '
                      'per million opportunities')
    p = Plot(s, 60, 30, 480, 210, -7, 7, 0, 0.47)
    p.axes([-6, -4.5, -3, 0, 1.5, 3, 6], [], 'standard deviations from target', '', xfmt=lambda v: f'{v:g}')
    xs = [-7 + 14 * k / 400 for k in range(401)]
    f0 = lambda x: math.exp(-x * x / 2) / math.sqrt(2 * math.pi)
    p.curve([(x, f0(x)) for x in xs], GREY, width=1.8, dash='5 4')
    p.curve([(x, f0(x - 1.5)) for x in xs], PIX)
    for v, t in ((-6, 'LSL'), (6, 'USL')):
        p.curve([(v, 0), (v, 0.43)], TRUE, width=2, dash='6 4')
        s.text(*p.P(v, 0.445), t, size=11, color=TRUE, weight='bold')
    arrow(s, *p.P(0, 0.42), *p.P(1.5, 0.42), color=ORANGE)
    s.text(*p.P(0.75, 0.445), '1.5\u03c3 drift', size=11, color='#b45309', weight='bold')
    s.text(*p.P(3.0, 0.32), '4.5\u03c3 to USL:', size=12, color=TRUE, weight='bold', anchor='start')
    s.text(*p.P(3.0, 0.28), '3.4 DPMO', size=12, color=TRUE, weight='bold', anchor='start')
    s.save('sqc-09-six-sigma.svg', OUT)
    ys = [0.97, 0.94, 0.99, 0.92]
    s = Svg(620, 280, 'Worked example 2: rolled throughput yield. Four steps with first-time yields 0.97, 0.94, 0.99 '
                      'and 0.92; the share passing every step first time falls 0.97, 0.912, 0.903, 0.830')
    p = Plot(s, 70, 25, 460, 190, -0.6, 3.6, 0.7, 1.0)
    p.axes([], [0.7, 0.8, 0.9, 1.0], '', 'yield', yfmt=lambda v: f'{v:.1f}')
    cum = 1
    pts = []
    for k, y in enumerate(ys):
        (a, b), (c, d) = p.P(k - 0.3, y), p.P(k + 0.3, 0.7)
        s.rect(a, b, c - a, d - b, PIX, opacity=0.6)
        s.text(*p.P(k, y + 0.008), f'{y:.2f}', size=11, weight='bold')
        s.text(*p.P(k, 0.68), f'step {k + 1}', size=11)
        cum *= y
        pts.append((k, cum))
    p.curve(pts, TRUE)
    for k, c in pts:
        p.dot(k, c, TRUE)
        s.text(*p.P(k + 0.33, c - 0.004), f'{c:.3f}', size=11, color=TRUE, weight='bold', anchor='start')
    s.save('sqc-09-rty.svg', OUT)
    s = Svg(620, 260, 'Worked example 3: four parts of tolerance plus or minus 0.05 mm stacked end to end. The worst '
                      'case adds to plus or minus 0.20 mm; the root-sum-square estimate is plus or minus 0.10 mm')
    for k in range(4):
        box(s, 60 + 120 * k, 60, 120, 50, f'part {k + 1}\n\u00b10.05', ['#dbeafe', '#d1fae5', '#fef3c7', '#ede9fe'][k])
    arrow(s, 60, 140, 540, 140)
    arrow(s, 540, 140, 60, 140)
    s.text(300, 165, 'worst case: 4 \u00d7 0.05 = \u00b10.20 mm', size=12, weight='bold', color=TRUE)
    s.text(300, 195, 'root sum square: \u221a(4 \u00d7 0.05\u00b2) = \u00b10.10 mm', size=12, weight='bold',
           color=ACCENT)
    s.save('sqc-09-stack.svg', OUT)
    s = Svg(600, 300, 'Worked example 4: the Taguchi loss L = k times (y minus T) squared with k = 3200 naira per square '
                      'millimetre: zero at the target, 128 naira at 0.2 mm off, 800 naira at the specification limit of '
                      '0.5 mm. The goalpost view counts no loss at all until the limit')
    p = Plot(s, 70, 25, 460, 210, -0.6, 0.6, 0, 1000)
    p.axes([-0.6, -0.4, -0.2, 0, 0.2, 0.4, 0.6], [0, 200, 400, 600, 800, 1000], 'deviation from target y \u2212 T (mm)',
           'loss (naira)', xfmt=lambda v: f'{v:+.1f}' if v else '0')
    p.curve([(x / 100, 3200 * (x / 100) ** 2) for x in range(-50, 51)], PIX)
    p.curve([(-0.6, 800), (-0.5, 800), (-0.5, 0), (0.5, 0), (0.5, 800), (0.6, 800)], ORANGE, width=2, dash='6 4')
    p.dot(0.2, 128, TRUE)
    s.text(*p.P(0.17, 140), '0.2 mm off: \u20a6128', size=11, color=TRUE, weight='bold', anchor='end')
    s.text(*p.P(-0.45, 880), 'goalpost view', size=11, color='#b45309', weight='bold', anchor='start')
    s.text(*p.P(0.0, 600), 'Taguchi loss', size=12, color=PIX, weight='bold')
    s.save('sqc-09-taguchi.svg', OUT)
    s = Svg(640, 150, 'DMAIC: five phases in a row: Define, Measure, Analyse, Improve, Control, each with two example '
                      'tools')
    phases = [('Define', 'charter, SIPOC'), ('Measure', 'gauge R&R, Cp'), ('Analyse', 'fishbone, tests'),
              ('Improve', 'DOE, FMEA'), ('Control', 'charts, SOPs')]
    for k, (a, b) in enumerate(phases):
        box(s, 15 + 125 * k, 30, 105, 60, f'{a}\n{b}', ['#dbeafe', '#d1fae5', '#fef3c7', '#ede9fe', '#fee2e2'][k], size=11)
        if k < 4:
            arrow(s, 122 + 125 * k, 60, 138 + 125 * k, 60)
    s.text(320, 125, 'reactive: fixes an existing process', size=12, weight='bold', color='#374151')
    s.save('sqc-09-dmaic.svg', OUT)


def main():
    for f in (check_bank, check_02, check_03, check_03a, check_04, check_05, check_06, check_07, check_08, check_09):
        f()
    pictures_01()
    pictures_02()
    pictures_03()
    pictures_03a()
    pictures_04()
    pictures_05()
    pictures_06()
    pictures_07()
    pictures_08()
    pictures_09()
    print('sqc_ssg432: all numbers asserted, pictures drawn')


if __name__ == '__main__':
    main()
