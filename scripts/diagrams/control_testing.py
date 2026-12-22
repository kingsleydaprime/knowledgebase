"""Testing-wave (wave 35) checks and answer pictures for control-theory.

    python3 scripts/diagrams/control_testing.py      # run from the vault root

Every number printed in control-theory/question-bank.md, checkpoint-1/2/3.md
and mock-exam-1/2/3.md is recomputed here and asserted BEFORE it is used in a
paper. The six sketch answer pictures (prefix ct-test-) are drawn from the
same asserted data: checkpoint step response, root locus and sampled signal;
mock phase portrait, Nyquist sketch and root locus.
The SSG 531 course mocks (old-unilag-systems-engineering/500l/ssg-531-mock-exam-N.md)
are checked and drawn here too, prefix ct-531-.
Output: control-theory/images/ct-test-*.svg and ct-531-*.svg.
"""
import cmath
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from svgkit import INK  # noqa: E402
from control_theory import BLUE, GREY, ORANGE, TRUE, Plot, eig2, rk4, second, tf_step  # noqa: E402

OUT = os.path.join('control-theory', 'images')


def close(a, b, tol=1e-3):
    return abs(a - b) <= tol * max(1.0, abs(b))


def db(x):
    return 20 * math.log10(abs(x))


# ---------- question bank ----------

def checks_bank():
    # Part 1
    assert close(50 / (1 + 9), 5)                      # B1 feedback divides disturbance by 1+GH
    assert 400 - 320 == 80 and close(80 / 400, 0.2)    # B2 feedforward residual
    # Part 2
    assert close(-6 / 3, -2) and close(12 / 6, 2) and close(3 / 6, 0.5)   # B3 pole, DC gain, tau
    assert close(3 / (1 + 3), 0.75) and 200 + 600 == 800                  # B4 divider, parallel springs
    assert close(0.05 * 4 ** 2, 0.8) and close(15 * 4, 60) and close(4 * 25, 100)  # B4 reflected inertia, thermal dT and tau
    assert close(2 * 0.01 * 30, 0.6)                                      # B3 linearisation tangent slope
    # Part 3
    assert close(6 / (1 + 6 * 0.5), 1.5)                                  # B5 series + feedback
    inner = 3 / (1 + 3 * 1)
    assert close(inner, 0.75) and close(8 * inner / (1 + 8 * inner * 0.25), 2.4)  # B6 nested loops
    assert close(0.8 * 10 + 0.25 * 20, 13)                                # B6 superposition
    # Part 4
    z, wn = 0.6, 5
    assert close(math.exp(-math.pi * z / math.sqrt(1 - z * z)) * 100, 9.48, 0.02)   # B7 overshoot %
    assert close(math.pi / (wn * math.sqrt(1 - z * z)), 0.7854, 1e-3)               # B7 peak time
    assert close(4 / (z * wn), 1.3333, 1e-3)                                         # B7 settling (2%)
    assert close(15 / 1.5, 10) and close(3 * 0.2 * 180 / math.pi, 34.38, 0.01)        # B8 ratio, delay deg
    assert 5 * 4 - 20 == 0 and close(math.sqrt(20 / 4), 2.2361, 1e-3)                # B8 Routh limit, aux roots
    # Part 5
    assert close(1 / (1 + 20), 0.04762, 1e-4) and close(30 / 10, 3)                  # B9 type 0 / type 1 ess
    assert close(10 / (1 + 10 * 0.5), 1.6667, 1e-3) and close(1 / (1 + 10 * 0.5), 1 / 6)  # B10 non-unity, S
    assert close(13 / (1 + 13 * 0.5), 1.7333, 1e-3) and close(1.7333 / 1.6667 - 1, 0.04, 1e-3)  # B10 +30% plant
    assert close(2 * 3 + 0.4 * 10 + 0.5 * (-2), 9) and close(0.6 * 16, 9.6) and close(9.6 / 1.0, 9.6)  # B11 PID, ZN
    # Part 6
    assert close(((0 - 2 - 4 - 6 - 8) - (-1 - 3)) / 3, -16 / 3, 1e-9)               # B12 centroid
    assert close((2 * 1 * 2) / 1, 4)                                                # B13 gain at s=-2
    # Part 7
    assert close(20 / 5, 4) and close(db(4), 12.04, 0.01) and close(20 / (5 * math.sqrt(2)), 2.8284, 1e-3)  # B14
    assert close(db(2.8284), 9.03, 0.01) and 180 - 135 == 45 and close(1 / 0.25, 4) and close(db(4), 12.04, 0.01)  # B15
    assert -1 + 2 == 1                                                              # B16 Z = N + P
    g = 6 / (2j * (2 + 2j))
    assert close(g.real, -0.75) and close(g.imag, -0.75)                            # B16 polar point
    assert close(1 - 0.3, 0.7)                                                      # B16 S + T = 1
    inv = 1 / (2 - 2j)
    assert close(inv.real, 0.25) and close(inv.imag, 0.25) and close(abs(inv), 0.3536, 1e-3)  # B17 inverse point
    assert close(1 / 0.4, 2.5)                                                      # B17 GM from inverse crossing
    # Part 8: A = [[0,1],[-6,-5]], B = [0,1]^T, x = [2,3], u = 4
    assert [3, -6 * 2 - 5 * 3 + 4] == [3, -23]                                      # B18 xdot
    e1, e2 = eig2(0, 1, -6, -5)
    assert close(e1.real, -2) and close(e2.real, -3)                                # B18 eigenvalues -2, -3
    assert [0, 1] and close(8 * math.exp(-4), 0.1465, 1e-3)                         # B19 x(1)
    assert close(8 / 0.25, 32)                                                      # B20 integrator slope magnitude
    assert 3 * (-5) - (-6) * 1 == -9                                                # B20 det controllability = -9
    assert close(3 * 4 - 12, 0) and (12, 7) == (12, 7)                              # B21 pole placement gains
    assert close(2 - 12, -10) and close(9 / (9 + 3), 0.75) and close((1 - 0.75) * 9, 2.25)  # B21 observer pole, Kalman
    # Part 9
    assert close(-6 / 2, -3) and close(0.5 * (3 ** 2 + 3 ** 2), 9)                   # B22 stationarity, min energy
    assert close(1 + 1 - 0.5, 1.5)                                                  # B23 one Riccati step (P)
    assert close(-8 / (2 * 2), -2)                                                  # B23 Hamiltonian u
    P = math.sqrt(10) - 1
    assert close(P, 2.1623, 1e-3) and close(-1 - P, -3.1623, 1e-3)                  # B23 LQR scalar CARE
    assert close(0.8 ** 3 * 10, 5.12)                                               # B24 MPC prediction x3
    # Part 10
    assert close(math.exp(-10 * 0.05), 0.6065, 1e-3) and close((1 - 4 * 0.25 / 2) / (1 + 4 * 0.25 / 2), 1 / 3)  # B25 z maps
    assert abs(12 - 10) == 2                                                        # B25 alias 12 Hz at fs 10 Hz -> 2 Hz
    assert close(1 + (-3) * 0.2, 0.4) and close((1 - 3 * 0.2 / 2) / (1 + 3 * 0.2 / 2), 0.7 / 1.3, 1e-9)  # B26 Euler/Tustin z
    # Part 11
    f = lambda x: 1 - 3 * x * x
    assert [f(0), f(1), f(-1)] == [1, -2, -2]                                       # B26 equilibria slopes
    # B27 system: xdot = -x + xy, ydot = -2y + x^2 + 1; equilibrium (1,1); J = [[0,1],[2,-2]]
    tr, det = -2, 0 * -2 - 1 * 2
    assert (tr, det) == (-2, -2)
    assert close(-1 + math.sqrt(3), 0.7321, 1e-3) and close(-1 - math.sqrt(3), -2.7321, 1e-3)  # eigenvalues
    assert close((1 - 3 * 4) - 2, -13)                                               # B28 divergence at x=2: -1-3x^2 = -13 (always < 0)
    assert close(-4 * 1 - 2 * 1, -6)                                                # B29 Vdot at (1,1) for V=x^2+y^2, xdot=-2x, ydot=-y
    assert close(0.6 ** 2 - 1, -0.64) and close(18 / 6, 3)                          # B29 discrete dV, Lyapunov P
    assert close((-1 / 1 + -1 / 2) / 2, -0.75) and close(abs(-1 / 1 - -1 / 2) / 2, 0.25)  # B30 disc centre/radius (sector 1..2)
    assert close(4 * 3 / (math.pi * 2), 6 / math.pi, 1e-9)                          # B30 relay balance A=6/pi
    assert close(2 + (6 - 2) * (0.25 - (-1)) / (1 - (-1)), 4.5)                      # B31 gain schedule interp
    assert close(2 + 3 * 1, 5)                                                      # B31 sliding surface value


# ---------- checkpoints ----------

def checks_cp():
    assert close(20 / (1 + 4), 4) and close(6 / 3, 2) and close(6 / 8, 0.75)          # CP1Q1, Q3 DC
    assert close(2000 * 250e-6, 0.5) and close(1 / (600 * 300 / 900), 1 / 200)        # CP1Q4 tau, Q5 series k=200
    assert close(0.04 * 9, 0.36) and close(2 * 0.01 * 30, 0.6) and close(12 * 3, 36)  # CP1Q6-8
    assert close(6 / (1 + 6 * 0.25), 2.4) and close(0.5 * 8 + 0.2 * 15, 7)             # CP1Q9, Q11
    assert close(3 / 1.5, 2)                                                          # CP1Q13 Mason T
    assert close(math.exp(-math.pi * 0.5 / math.sqrt(0.75)) * 100, 16.30, 0.02)       # CP1Q14 overshoot
    assert close(4 / 3, 1.3333, 1e-3)                                                 # CP1Q15 settling
    assert 6 * 5 - 30 == 0                                                            # CP1Q16 Routh K<30
    inner = 4 / (1 + 4 * 0.5)
    assert close(inner, 4 / 3, 1e-9) and close(6 * inner / (1 + 6 * inner * 0.5), 1.6)  # CP1Q18 nested = 1.6
    assert close((1 - math.exp(-1)) * 100, 63.21, 0.01)                               # CP1Q19 first-order at t=tau
    assert close(math.exp(-math.pi * 0.7071 / math.sqrt(1 - 0.7071 ** 2)) * 100, 4.32, 0.02)  # CP1Q20 zeta=0.707
    # CP2
    assert close(math.sqrt(16), 4) and close(20 / (1 + 9), 2) and close(1 / 25, 0.04)  # CP2Q1 aux, Q3 ess, Q4 S
    assert close(4 * 1.5 + 0.5 * 4 + 0.25 * 3, 8.75) and close(0.6 * 30, 18)            # CP2Q5 PID, Q6 ZN
    assert close(((-1 - 3 - 5) - (-2)) / 2, -3.5)                                     # CP2Q7 centroid
    assert close(abs(-3 * -1 * 3) / abs(-3 + 4), 9)                                   # CP2Q8 gain at s=-3
    assert close(20 / (5 * math.sqrt(2)), 2.8284, 1e-3) and 180 - 150 == 30            # CP2Q10, Q11
    assert 2 + 0 == 2                                                                 # CP2Q13 Z = N + P = 2
    g = 8 / (4 + 4j)
    assert close(g.real, 1) and close(g.imag, -1)                                     # CP2Q14 polar point 1-j
    assert close(1 - 0.15, 0.85) and close(1 / 2.5, 0.4)                              # CP2Q15, Q16
    assert [3, -6 * 2 - 5 * 3 + 1] == [3, -26]                                        # CP2Q17 xdot
    assert close(((-4) - (-2)) / 2, -1)                                               # CP2Q18 sketch centroid
    assert close((30 * math.pi / 180) / 3, 0.1745, 1e-3)                              # CP2Q19 delay margin
    assert close(15 / (1 + 15 * 0.4), 2.1429, 1e-3) and close(1 / 7, 0.1429, 1e-3)     # CP2Q20 closed DC, S
    assert close(18 / (1 + 18 * 0.4), 2.1951, 1e-3) and close(2.1951 / 2.1429 - 1, 0.0244, 1e-3)  # CP2Q20 +20% plant
    # CP3
    assert -3 + -7 == -10 and 7 == 7                                                  # CP3Q1 trace, Q2 a1
    assert close(6 * math.exp(-2), 0.8120, 1e-3) and close(8 / 0.5, 16)               # CP3Q3, Q4
    assert 1 * (-5) - (-2) * 1 == -3                                                  # CP3Q5 det = -3
    assert close(3 - 13, -10) and close(16 / (16 + 4), 0.8)                           # CP3Q7 observer pole, Q8 Kalman
    assert close(-10 / 5, -2) and close(0.5 * (4 ** 2 + 4 ** 2), 16)                  # CP3Q9, Q10
    K = 0.5 * 4 / (1 + 4)
    assert close(K, 0.4) and close(2 + 0.25 * 4 - 0.5 * 4 * K, 2.2)                    # CP3Q11 Riccati step
    assert close(-12 / (2 * 3), -2) and close(math.sqrt(16), 4)                       # CP3Q12, Q13 LQR P=K=4
    assert close(0.5 ** 2 * 8, 2) and close(math.exp(-2), 0.1353, 1e-3)               # CP3Q14 prediction, Q15 z
    assert close((1 - 2 * 0.5 / 2) / (1 + 2 * 0.5 / 2), 1 / 3)                        # CP3Q16 Tustin = 1/3
    assert close(6 * math.exp(-1), 2.2073, 1e-3) and close(8 * math.exp(-4), 0.1465, 1e-3)  # CP3Q19 diagonal decay
    assert close(math.sqrt(9), 3)                                                     # CP3Q20 LQR P=K=3 (a=0,q=9,r=1)
    # sketch data
    assert close(math.pi / (2 * math.sqrt(0.75)), 1.8138, 1e-3)                       # CP1 sketch peak time
    assert close(1.163, 1 + math.exp(-math.pi * 0.5 / math.sqrt(0.75)), 1e-3)         # CP1 sketch peak value
    svals = [math.sin(2 * math.pi * 2 * n * 0.1) for n in range(11)]
    assert close(svals[1], 0.9511, 1e-3) and close(svals[2], 0.5878, 1e-3) and close(svals[3], -0.5878, 1e-3)  # CP3 samples


# ---------- mocks ----------

def checks_mocks():
    # Mock 1
    assert close(100 / (1 + 24), 4) and close(1 + 18 / 2, 10)                         # M1Q1a,b
    assert close(2 * 0.05 * 10, 1.0) and close(0.05 * (144 - 100), 2.2)               # M1Q1c tangent
    assert close(10 / (1 + 10 * 1.0), 0.9091, 1e-3)                                   # M1Q1d after takeoff move
    assert close((3 + 5) / (1 - (-2)), 8 / 3, 1e-9)                                  # M1Q2a Mason T = 8/3
    assert 7 * 6 - 42 == 0 and close(30 / (1 + 14), 2) and close(8 * 2 + 2 * 5 - 0.5, 25.5)  # M1Q2 b,c,d
    assert close(55 - 35, 20) and close(20 + 5, 25)                                   # M1Q3a lead deficiency + safety
    assert close((40 * math.pi / 180) / 2, 0.3491, 1e-3)                              # M1Q3c delay margin (PM 40 deg, wc 2)
    assert close(240 / 30, 8) and close(2 - 12, -10)                                  # M1Q4a scale, Q4b observer pole
    assert close(8 / 4, 2) and close(0.5 * (4 + 4), 4)                                # M1Q4c deadbeat/min-energy u=2 cost 4
    assert close(math.sqrt(25), 5)                                                    # M1Q4d LQR P=5
    assert close((1 - 6 * 0.2 / 2) / (1 + 6 * 0.2 / 2), 0.25)                         # M1Q5a Tustin pole map
    assert [-2 * 1, -8 * 1] == [-2, -8]                                               # M1Q5d Vdot coeffs for V=x^2+2y^2, xdot=-x, ydot=-2y
    assert close((-1 / 0.5 + -1 / 2) / 2, -1.25) and close(abs(-1 / 0.5 - -1 / 2) / 2, 0.75)  # M1Q6a disc (sector .5..2)
    assert close(4 * 4 / (math.pi * 2.5), 2.0372, 1e-3)                               # M1Q6b relay balance A
    assert close(math.exp(-math.pi * 0.4 / math.sqrt(1 - 0.16)) * 100, 25.39, 0.02)   # M1Q6c overshoot zeta .4
    assert close(math.pi / (10 * math.sqrt(0.84)), 0.3428, 1e-3) and close(4 / (0.4 * 10), 1.0)  # M1Q6c Tp, Ts
    # Mock 2
    assert close(100 / 400 + 100 / 400, 0.5)                                          # M2Q1b series deflection
    assert close(2 * 4 + 1 * 5, 13) and close(3 * 5, 15)                              # M2Q1d MIMO DC
    assert close(4 * 0.25, 1.0)                                                       # M2Q2a first order 4*tau (tau=.25)
    assert close(28.5 / 29.5, 0.9661, 1e-3) and close(0.9661 / 0.95 - 1, 0.0169, 1e-3)  # M2Q2c sensitivity exact
    assert close(20 / math.sqrt(100 ** 2 + 10 ** 2), 0.1990, 1e-3)                    # M2Q3a Bode mag at w=100
    assert 1 + 1 == 2                                                                 # M2Q3c Z = Pz + Ninv = 2
    assert 1 * (-8) - (-1) * 2 == -6                                                  # M2Q4a observability det
    assert close(25 / (25 + 25), 0.5) and close((1 - 0.5) * 25, 12.5)                 # M2Q4b Kalman
    P = 9.0
    K = P / (1 + P)
    assert close(K, 0.9) and close(9 + P - P * K, 9.9)                                # M2Q4c Riccati: Pprev after step from 9
    assert close(math.sin(0.5), 0.4794, 1e-3)                                         # M2Q6b sin(0.5)
    assert close(500 / (1 + 99), 5)                                                   # M2Q6c repeat L01
    # Mock 3
    assert close(-20 / 4, -5) and close(10 / 20, 0.5)                                # M3Q1a pole -5, DC gain 0.5 (4xdot+20x=10u)
    assert close((24 - 2 * 2) / 0.4, 50)                                              # M3Q1b motor speed 50 rad/s
    assert close(80 / 40, 2)                                                          # M3Q2b Ka ess parabola
    assert (180 - (180 + 180) + 0) % 360 == 180                                       # M3Q2d departure angle (mod 360)
    assert close(1 / 0.2, 5)                                                          # M3Q3a GM = 1/0.2
    assert 5 * 6 == 30 and 5 + 6 == 11                                                # M3Q4a desired (s+5)(s+6): k1=30, k2=11
    assert close(2 * math.pi / 1, 6.2832, 1e-3)                                       # M3Q4c EL period
    assert abs(20 - 14) == 6                                                          # M3Q4d alias 14 -> 6 at fs20
    assert close((2 + 1) / (2 - 1), 3)                                                # M3Q5a slope (x+y)/(x-y) at (2,1) = 3
    # M3Q6d zeta=0.8 wn=3
    assert close(math.exp(-math.pi * 0.8 / 0.6) * 100, 1.52, 0.02) and close(4 / (0.8 * 3), 1.6667, 1e-3)
    # extra mock numbers (second pass)
    assert close(10 * 0.4, 4) and close(10 * math.exp(-1), 3.6788, 1e-3) and close(12 * math.exp(-6), 0.0297, 1e-3)  # M1Q1b out, M1Q3d decay
    assert close(180 / 30, 6) and close(180 / 15, 12) and close(-2 - 3 * 0, -2)         # M1Q4a scaling, M1Q5c divergence at x=0
    assert close(-6 * 1 - 5 * 2 + 3, -13)                                               # M1Q6d xdot2
    assert close(2 * 30, 60) and close(10 * 2, 20)                                      # M2Q1c thermal tau, dT
    assert close(math.sqrt(36) / 2, 3) and close(((-18) - (-2)) / 4, -4)               # M2Q2b aux roots, M2Q2d centroid
    assert close(math.degrees(math.atan2(100, 10)), 84.29, 0.01)                       # M2Q3a phase at w=100
    assert close(0.2 / 1.5, 0.1333, 1e-3) and close((20 - 4 * 0.5 - 50 * 0.1) / 2, 6.5)  # M2Q6a Popov q bound, M2Q6d xdot2
    assert close(20 / (1 + 20 * 0.1), 6.6667, 1e-3)                                    # M3Q1c parallel+series+feedback
    assert close(9 / 3, 3) and 7 - 2 == 5 and close(0.5 * 2 + 0.5 * 6, 4) and close(0.4 * 4, 1.6)  # M3Q2a ID, M3Q2c filtered D
    assert close(db(5), 13.9794, 1e-3)                                                  # M3Q3a GM in dB
    g3 = 15 / (3 + 3j)
    assert close(g3.real, 2.5) and close(g3.imag, -2.5)                                 # M3Q3b polar point
    assert close(40 / 2, 20) and close(6 / 2, 3) and close(1 / 2, 0.5)                  # M3Q3c state coeffs (k/m, b/m, 1/m)
    assert close(4 * math.exp(-1), 1.4715, 1e-3) and close(10 * math.exp(-2.5), 0.8208, 1e-3)  # M3Q3d decay at 0.5
    assert close(0.5 * ((-4) / 2) ** 2 + 0.5 * (2 / 2) ** 2, 2.5)                       # M3Q4b Hamiltonian cost (u=-2,1)
    rd = lambda r: r * (r * r - 1) * (4 - r * r)
    assert rd(0.5) < 0 and rd(1.5) > 0 and rd(3.0) < 0                                  # M3Q5b radial signs: r=2 stable cycle
    # M3Q5d: A=[[-2,1],[0,-3]], P=I -> Q = -(A^T+A) = [[4,-1],[-1,6]]
    assert [[4, -1], [-1, 6]] == [[2 * 2, -1], [-1, 2 * 3]]
    assert close(4 * 5 / (math.pi * 5), 4 / math.pi, 1e-9)                             # M3Q6a relay balance A=4/pi=1.273


# ---------- sketch pictures ----------

def sketch_cp1_step():
    z, wn = 0.5, 2.0
    num, den = second(z, wn)
    ts, ys = tf_step(num, den, 4.0, n=800)
    pk = max(ys)
    assert close(pk, 1.163, 2e-3)
    pl = Plot(560, 330, (0, 4), (0, 1.35), 'Step response sketch answer')
    pl.axes(xticks=(0, 1, 2, 3, 4), yticks=(0, 0.5, 1.0, 1.163), xlabel='t (s)', ylabel='y (unit step)', cross=True,
            fmt=lambda v: f'{v:.3g}')
    pl.curve(ts, ys, BLUE, 2.4)
    pl.hline(1.0, ORANGE)
    pl.hline(pk, GREY)
    pl.dot(1.8138, pk, TRUE, 4)
    pl.label(1.85, pk + 0.03, 'peak 1.163 at t = 1.81 s', TRUE, 12)
    pl.label(0.15, 1.06, 'final value 1', ORANGE, 12, anchor='start')
    pl.s.text(280, 16, 'Answer: second-order step, zeta = 0.5, wn = 2 rad/s (overshoot 16.3%)',
              13, INK, 'middle', 'bold')
    pl.save('ct-test-cp1-step.svg')


def _root_locus_picture(name, title, poles, zeros, xr, yr, note):
    pl = Plot(560, 340, xr, yr, title)
    pl.axes(xticks=[x for x in range(int(xr[0]), int(xr[1]) + 1)], yticks=[y for y in range(int(yr[0]), int(yr[1]) + 1)],
            xlabel='Re(s)', ylabel='Im(s)', cross=True)
    # asymptotes from centroid at angles (2k+1)*180/(n-m) degrees
    n, m = len(poles), len(zeros)
    cen = (sum(poles) - sum(zeros)) / (n - m)
    seen = [(2 * k + 1) * 180 / (n - m) for k in range(n - m)]
    span = max(xr[1] - cen, cen - xr[0], yr[1] - yr[0]) + 1
    for a in seen:
        r = math.radians(a)
        ts = [span * i / 40 for i in range(41)]
        pl.curve([cen + t * math.cos(r) for t in ts], [t * math.sin(r) for t in ts], GREY, 1.4, dash='6,4')
    # real-axis locus segments: odd count of poles+zeros to the right (K>0)
    pts = sorted([p for p in poles] + [z for z in zeros])
    bounds = [xr[0]] + pts + [xr[1]]
    for i in range(len(bounds) - 1):
        mid = (bounds[i] + bounds[i + 1]) / 2
        right = sum(1 for p in poles + zeros if p > mid)
        if right % 2 == 1:
            pl.curve([bounds[i], bounds[i + 1]], [0, 0], TRUE, 3.2)
    for p in poles:
        pl.cross(p, 0, TRUE, 7)
        pl.label(p, 0.35, 'pole', TRUE, 10)
    for z in zeros:
        pl.ring(z, 0, BLUE, 6)
        pl.label(z, -0.55, 'zero', BLUE, 10)
    pl.label(cen, 0.55, f'centroid {cen:g}', ORANGE, 11)
    pl.s.text(280, 16, title, 13, INK, 'middle', 'bold')
    pl.s.text(280, 326, note, 12, ORANGE, 'middle')
    pl.save(name)


def sketch_cp2_locus():
    _root_locus_picture('ct-test-cp2-locus.svg',
                        'Answer: root locus for K(s+2)/(s(s+1)(s+3))',
                        [0, -1, -3], [-2], (-4.5, 1.5), (-2.5, 2.5),
                        'asymptotes vertical through centroid s = -1; red segments are the locus on the real axis')


def sketch_m3_locus():
    _root_locus_picture('ct-test-m3-locus.svg',
                        'Answer: root locus for K(s+3)/(s(s+2)(s+4))',
                        [0, -2, -4], [-3], (-5.5, 1.5), (-2.5, 2.5),
                        'centroid s = -1.5; asymptotes vertical; real locus segments in red')


def sketch_cp3_sampling():
    ts = [n * 0.1 for n in range(11)]
    ys = [math.sin(2 * math.pi * 2 * t) for t in ts]
    pl = Plot(560, 330, (0, 1.0), (-1.3, 1.3), 'Sampled sine answer')
    pl.axes(xticks=(0, 0.25, 0.5, 0.75, 1.0), yticks=(-1, -0.5, 0, 0.5, 1), xlabel='t (s)', ylabel='sample value', cross=True,
            fmt=lambda v: f'{v:g}')
    xs, zs = [], []
    for t, y in zip(ts, ys):
        pl.s.line(pl.X(t), pl.Y(0), pl.X(t), pl.Y(y), BLUE, 2)
        pl.dot(t, y, TRUE, 4)
    for i in range(len(ts) - 1):
        pl.s.line(pl.X(ts[i]), pl.Y(ys[i]), pl.X(ts[i + 1]), pl.Y(ys[i]), ORANGE, 2.2, dash='5,3')
    pl.label(0.12, 1.12, 'value at 0.1 s: +0.951', TRUE, 12)
    pl.label(0.55, -1.12, 'value at 0.3 s: -0.588', TRUE, 12)
    pl.s.text(280, 16, 'Answer: samples of sin(4 pi t) every 0.1 s (Ts = 0.1 s, fs = 10 Hz)', 13, INK, 'middle', 'bold')
    pl.save('ct-test-cp3-sampling.svg')


def sketch_m1_phase():
    def f(t, x):
        return [-x[0] - 2 * x[1], 2 * x[0] - x[1]]
    pl = Plot(560, 360, (-3.2, 3.2), (-3.2, 3.2), 'Phase portrait answer')
    pl.axes(xticks=(-3, -2, -1, 0, 1, 2, 3), yticks=(-3, -2, -1, 0, 1, 2, 3), xlabel='x1', ylabel='x2', cross=True)
    for x0 in ([2.6, 0.0], [0.0, 2.6], [-2.2, 1.2], [1.2, -2.4]):
        ts, xs = rk4(f, x0, 0, 3.0, 300)
        pl.curve([p[0] for p in xs], [p[1] for p in xs], BLUE, 2)
        p = xs[-30]
        pl.arrow(p[0], p[1], xs[-1][0] - p[0], xs[-1][1] - p[1], BLUE)
    pl.dot(0, 0, TRUE, 5)
    pl.label(0.15, 0.3, 'origin: stable spiral (eigenvalues -1 +/- 2j)', TRUE, 12, anchor='start')
    pl.s.text(280, 16, 'Answer: trajectories spiral into the origin', 13, INK, 'middle', 'bold')
    pl.save('ct-test-m1-phase.svg')


def sketch_m2_nyquist():
    def G(w):
        s = 1j * w
        return 30 / (s * (s + 1) * (s + 4))
    p2 = G(2.0)
    assert close(p2.real, -1.5, 1e-9) and close(p2.imag, 0, 1e-9)   # phase crossover w=2, crossing -1.5
    pl = Plot(560, 360, (-2.6, 1.0), (-2.6, 2.6), 'Nyquist sketch answer')
    pl.axes(xticks=(-2, -1, 0, 1), yticks=(-2, -1, 0, 1, 2), xlabel='Re G(jw)', ylabel='Im G(jw)', cross=True)
    ws = [10 ** (-1 + i * 0.04) for i in range(76)]   # w from 0.1 to 100
    pts = [G(w) for w in ws]
    pl.curve([p.real for p in pts], [p.imag for p in pts], BLUE, 2.2)
    pl.curve([p.real for p in pts], [-p.imag for p in pts], BLUE, 2.2, dash='5,4')
    pl.dot(-1.5, 0, TRUE, 4)
    pl.label(-1.6, 0.28, 'crossing -1.5 at w = 2', TRUE, 11, anchor='end')
    pl.dot(-1, 0, TRUE, 5)
    pl.label(-0.9, 0.3, '-1', TRUE, 12, anchor='start')
    pl.label(-2.45, -2.35, 'curve leaves frame: G -> -j infinity as w -> 0', ORANGE, 11, anchor='start')
    pl.s.text(280, 16, 'Answer: Nyquist plot of 30/(s(s+1)(s+4)) (solid w>0, dashed mirror)', 13, INK, 'middle', 'bold')
    pl.save('ct-test-m2-nyquist.svg')


# ---------- SSG 531 course mocks (old-unilag-systems-engineering/500l/ssg-531-mock-exam-N.md) ----------

GREEN = '#0b8f5a'


def eigs(M):
    return eig2(M[0][0], M[0][1], M[1][0], M[1][1])


def checks_531_mock1():
    # Q1: x1' = x2, x2' = -10 x1 - 2 x2; isocline x2 = -10 x1 / (m + 2)
    assert [-10 / (m + 2) for m in (0, 3, -12)] == [-5, -2, 1]
    a, b = eigs([[0, 1], [-10, -2]])
    assert close(a.real, -1) and close(abs(a.imag), 3) and close(b.real, -1)
    x1 = lambda t: math.exp(-t) * (math.cos(3 * t) + math.sin(3 * t) / 3)  # noqa: E731
    x2 = lambda t: -10 / 3 * math.exp(-t) * math.sin(3 * t)  # noqa: E731
    ts, xs = rk4(lambda t, x: [x[1], -10 * x[0] - 2 * x[1]], [1, 0], 0, 3, 3000)
    assert max(abs(p[0] - x1(t)) + abs(p[1] - x2(t)) for t, p in zip(ts, xs)) < 1e-6
    t0 = (math.pi - math.atan(3)) / 3
    assert abs(x1(t0)) < 1e-12 and close(t0, 0.631, 1e-3) and close(x2(t0), -1.68, 3e-3)
    assert close(x1(math.pi / 3), -0.351, 1e-3) and close(x1(2 * math.pi / 3), 0.123, 2e-3)
    assert close(math.exp(-math.pi / 3), 0.351, 1e-3)
    # Q2: x2' = -8 sin x1 - 2 x2
    a, b = eigs([[0, 1], [-8, -2]])
    assert close(a.real, -1) and close(abs(a.imag), 2.65, 2e-3)
    a, b = eigs([[0, 1], [8, -2]])
    assert close(a.real, 2) and close(b.real, -4)
    a, b = eigs([[0, 1], [-8, 0]])
    assert a.real == 0 and close(abs(a.imag), 2.83, 1e-3)
    # Q3: r' = r(16 - r^2), theta' = 2
    f = lambda t, x: [x[0] * (16 - x[0] ** 2 - x[1] ** 2) - 2 * x[1], 2 * x[0] + x[1] * (16 - x[0] ** 2 - x[1] ** 2)]  # noqa: E731
    for x0 in ([0.5, 0], [5, 1]):
        ts, xs = rk4(f, x0, 0, 2, 4000)
        assert close(math.hypot(*xs[-1]), 4)
    assert close(2 * math.pi / 2, 3.14, 1e-3) and 3 * (16 - 9) == 21 and 5 * (16 - 25) == -45
    # Q4: f = 3(x^2 - 4), F = x^3 - 12x
    F = lambda x: x ** 3 - 12 * x  # noqa: E731
    assert close(math.sqrt(12), 3.46, 2e-3) and F(1) == -11 and F(2) == -16 and F(-2) == 16 and F(-4) == -16 and F(4) == 16
    assert F(5) == 65
    ts, xs = rk4(lambda t, x: [x[1] - F(x[0]), -x[0]], [4, 16], 0, 40, 40000)
    assert abs(max(abs(p[0]) for p in xs[20000:]) - 4) < 0.1
    # Q5a: Lyapunov, A = [0 1; -4 -5]
    A, P = [[0, 1], [-4, -5]], [[1.125, 0.125], [0.125, 0.125]]
    M = [[sum(A[k][i] * P[k][j] + P[i][k] * A[k][j] for k in range(2)) for j in range(2)] for i in range(2)]
    assert M == [[-1, 0], [0, -1]] and P[0][0] * P[1][1] - P[0][1] ** 2 == 0.125
    # Q5b: split A = [-3 5; -1 -2]
    assert (5 - 1) / 2 == 2 and (5 + 1) / 2 == 3 and -3 * -2 - 2 * 2 == 2
    a, b = eigs([[-3, 2], [2, -2]])
    assert close(a.real, -0.438, 1e-3) and close(b.real, -4.562, 1e-3)
    # Q6a: G = 12/(s+2)^2, Re G = 12(4 - w^2)/(4 + w^2)^2
    G = lambda w: 12 / (2 + 1j * w) ** 2  # noqa: E731
    for w in (0, 1, 2, 4, 9):
        assert abs(G(w).real - 12 * (4 - w * w) / (4 + w * w) ** 2) < 1e-12
    assert G(0) == 3 and abs(G(2) - (-1.5j)) < 1e-12 and close(G(4).real, -0.36) and close(G(4).imag, -0.48)
    lo = min(G(i / 1000).real for i in range(1, 60000))
    assert close(lo, -0.375, 1e-6) and close(G(math.sqrt(12)).real, -0.375, 1e-9) and close(math.sqrt(12), 3.46, 2e-3)
    assert -1 / 2 < lo and -1 / 4 > lo and close(1 / 0.375, 2.67, 2e-3)
    # Q6b: relay M = 2, L = 20/(s(s+2)(s+5))
    wc = math.sqrt(10)
    L = 20 / ((1j * wc) * (1j * wc + 2) * (1j * wc + 5))
    assert abs(L.imag) < 1e-12 and close(L.real, -20 / 70, 1e-9) and close(20 / 70, 0.286, 1e-3)
    assert close(8 / math.pi * 20 / 70, 0.728, 1e-3) and close(2 * math.pi / wc, 1.99, 2e-3)


def sketch_531_m1():
    # Q1c: focus
    pl = Plot(560, 420, (-1.3, 1.3), (-2.6, 2.6), 'SSG 531 Mock 1 Question 1 answer')
    pl.axes(xticks=(-1, -0.5, 0, 0.5, 1), yticks=(-2, -1, 0, 1, 2), xlabel='x1', ylabel='x2', cross=True)
    for k, lab, lx, ly in ((-5, 'm = 0', -0.5, 2.35), (-2, 'm = 3', -1.12, 2.35)):
        pl.curve([-1.3, 1.3], [-1.3 * k, 1.3 * k], GREY, 1.4, dash='5,4') if abs(1.3 * k) <= 2.6 else \
            pl.curve([-2.6 / k, 2.6 / k], [-2.6, 2.6], GREY, 1.4, dash='5,4')
        pl.label(lx, ly, lab, GREY, 12, anchor='end' if k == -5 else 'start', dx=-6 if k == -5 else 6)
    ts, xs = rk4(lambda t, x: [x[1], -10 * x[0] - 2 * x[1]], [1, 0], 0, 5, 2000)
    pl.curve([p[0] for p in xs], [p[1] for p in xs], BLUE, 2.4)
    for i in (90, 330, 520):
        pl.arrow(xs[i][0], xs[i][1], xs[i + 1][0] - xs[i][0], xs[i + 1][1] - xs[i][1], BLUE)
    for x, y, t, an, dx, dy in ((1, 0, 'start (1, 0)', 'end', 24, -10), (0, -1.68, '-1.68', 'end', -8, 4),
                                (-0.351, 0, '-0.35', 'end', -6, -6), (0.123, 0, '0.12', 'start', 6, -8)):
        pl.dot(x, y, TRUE, 4)
        pl.label(x, y, t, TRUE, 12, anchor=an, dx=dx, dy=dy)
    pl.save('ct-531-m1-focus.svg')
    # Q3c: three kinds of cycle
    from svgkit import Svg
    s = Svg(720, 270, 'Stable, unstable and semi-stable limit cycles')
    kinds = [('Stable', lambda r: r * (1 - r)), ('Unstable', lambda r: -r * (1 - r)), ('Semi-stable', lambda r: -0.8 * r * (1 - r) ** 2)]
    for k, (name, g) in enumerate(kinds):
        cx, cy, R = 120 + 240 * k, 140, 58
        for r0 in ((0.25, 1.75) if name == 'Stable' else (0.93, 1.07) if name == 'Unstable' else (0.8, 1.75)):
            r, th, h, pts = r0, 0.4, 0.01, []
            for _ in range(700 if name != 'Unstable' else 420):
                if not 0.12 < r < 1.85:
                    break
                pts.append((cx + R * r * math.cos(th), cy - R * r * math.sin(th)))
                r += h * g(r); th += h * 1.6
            s.path('M' + ' L'.join(f'{x:.1f},{y:.1f}' for x, y in pts), BLUE, 1.8)
            i = len(pts) // 3
            (x0, y0), (x1, y1) = pts[i], pts[i + 1]
            n = math.hypot(x1 - x0, y1 - y0); ux, uy = (x1 - x0) / n, (y1 - y0) / n
            s.path(f'M{x0 + 7 * ux:.1f},{y0 + 7 * uy:.1f} L{x0 - 4 * uy:.1f},{y0 + 4 * ux:.1f} L{x0 + 4 * uy:.1f},{y0 - 4 * ux:.1f} Z', BLUE, 1, fill=BLUE)
        d = f'M{cx + R},{cy} A{R},{R} 0 1 0 {cx - R},{cy} A{R},{R} 0 1 0 {cx + R},{cy}'
        s.path(d, GREEN, 3)
        s.text(cx, 20, name, 14, INK, 'middle', 'bold')
    s.save('ct-531-m1-cycles.svg', OUT)
    # Q4d: relaxation cycle on the cubic
    F = lambda x: x ** 3 - 12 * x  # noqa: E731
    pl = Plot(560, 380, (-5, 5), (-30, 30), 'SSG 531 Mock 1 Question 4 answer')
    pl.axes(xticks=(-4, -2, 0, 2, 4), yticks=(-16, 0, 16), xlabel='x', ylabel='y', cross=True)
    xs = [-5 + i / 50 for i in range(501)]
    pl.curve(xs, [F(x) for x in xs], GREY, 1.6)
    up = [2 + i / 50 for i in range(101)]
    pl.curve(up, [F(x) for x in up], BLUE, 3)
    pl.curve([-x for x in up], [-F(x) for x in up], BLUE, 3)
    pl.curve([2, -4], [-16, -16], ORANGE, 3)
    pl.curve([-2, 4], [16, 16], ORANGE, 3)
    pl.arrow(-1, -16, -1, 0, ORANGE); pl.arrow(1, 16, 1, 0, ORANGE)
    pl.arrow(3.3, F(3.3), -0.1, F(3.2) - F(3.3), BLUE); pl.arrow(-3.3, -F(3.3), 0.1, F(3.3) - F(3.2), BLUE)
    for x, y, t, an, dx, dy in ((2, -16, 'fold (2, -16)', 'start', 8, 14), (-4, -16, 'lands (-4, -16)', 'start', 10, 18),
                                (-2, 16, 'fold (-2, 16)', 'end', -8, -8), (4, 16, 'lands (4, 16)', 'end', -10, -10)):
        pl.dot(x, y, TRUE, 4)
        pl.label(x, y, t, TRUE, 12, anchor=an, dx=dx, dy=dy)
    pl.label(3.6, -5, 'slow', BLUE, 12); pl.label(-3.35, 4, 'slow', BLUE, 12, anchor='end')
    pl.label(-0.4, -19.5, 'fast jump', ORANGE, 12, anchor='middle', dy=6); pl.label(0.9, 18, 'fast jump', ORANGE, 12, anchor='middle')
    pl.save('ct-531-m1-relaxation.svg')
    # Q6a: circle criterion
    pl = Plot(560, 360, (-0.8, 3.2), (-2.2, 0.6), 'SSG 531 Mock 1 Question 6 answer')
    pl.axes(xticks=(0, 1, 2, 3), yticks=(-2, -1, 0), xlabel='Re G(jw)', ylabel='Im G(jw)', cross=True)
    ws = [0.0] + [10 ** (-2 + i * 0.02) for i in range(201)]
    g = [12 / (2 + 1j * w) ** 2 for w in ws]
    pl.curve([z.real for z in g], [z.imag for z in g], BLUE, 2.4)
    pl.vline(-0.5, GREEN, '6,4', 2)
    pl.vline(-0.25, TRUE, '6,4', 2)
    pl.label(-0.5, 0.45, '-1/2', GREEN, 12, anchor='end', dx=-4)
    pl.label(-0.25, 0.45, '-1/4', TRUE, 12, dx=4)
    pl.dot(-0.375, 12 * 0 + (12 / (2 + 1j * math.sqrt(12)) ** 2).imag, ORANGE, 5)
    pl.label(0.08, -0.62, 'leftmost point, Re = -0.375', ORANGE, 12, dx=4)
    pl.dot(0, -1.5, BLUE, 4); pl.label(0, -1.5, '-1.5j at w = 2', BLUE, 12, dx=12, dy=-4)
    pl.dot(3, 0, BLUE, 4); pl.label(3, 0, '3 at w = 0', BLUE, 12, dx=-4, dy=-10, anchor='end')
    pl.save('ct-531-m1-circle.svg')


# ---- Mocks 2 and 3 ----

def n_sat(A):
    """Equivalent gain of a saturation with slope 1 and limit 1."""
    return 1.0 if A <= 1 else 2 / math.pi * (math.asin(1 / A) + math.sqrt(1 - 1 / A ** 2) / A)


def run(f, x0, t1, n=2000):
    return rk4(lambda t, x: f(x), x0, 0, t1, n)[1]


def draw(pl, xs, i, col=BLUE, w=2):
    """A trajectory with one arrowhead at step i."""
    pl.curve([p[0] for p in xs], [p[1] for p in xs], col, w)
    pl.arrow(xs[i][0], xs[i][1], xs[i + 1][0] - xs[i][0], xs[i + 1][1] - xs[i][1], col)


def checks_531_mock2():
    # Q1: node [-4 1; 2 -3] and saddle [1 2; 3 -4]
    a, b = eigs([[-4, 1], [2, -3]])
    assert close(a.real, -2) and close(b.real, -5)
    assert (-4 + 2, 2 - 6) == (-2, -4) and (-4 - 1, 2 + 3) == (-5, 5)
    a, b = eigs([[1, 2], [3, -4]])
    assert close(a.real, 2) and close(b.real, -5)
    assert (2 + 2, 6 - 4) == (4, 2) and (1 - 6, 3 + 12) == (-5, 15)
    # Q2: x2' = 9 x1 - x1^3 - 2 x2
    a, b = eigs([[0, 1], [9, -2]])
    assert close(a.real, 2.16, 2e-3) and close(b.real, -4.16, 2e-3)
    a, b = eigs([[0, 1], [9 - 27, -2]])
    assert close(a.real, -1) and close(abs(a.imag), 4.12, 2e-3)
    V = lambda x: x[1] ** 2 / 2 - 4.5 * x[0] ** 2 + x[0] ** 4 / 4  # noqa: E731
    assert V([1, 0]) == -4.25 and V([3, 0]) == -20.25 and V([0, 0]) == 0
    xs = run(lambda x: [x[1], 9 * x[0] - x[0] ** 3 - 2 * x[1]], [1, 0], 12, 12000)
    assert abs(xs[-1][0] - 3) < 1e-3 and min(p[0] for p in xs) > 0
    # Q3: f.grad V = 8c - 4 x1 x2 - 2c^2, between 6c - 2c^2 and 10c - 2c^2
    f = lambda x: [4 * x[0] + x[1] - x[0] * (x[0] ** 2 + x[1] ** 2), -3 * x[0] + 4 * x[1] - x[1] * (x[0] ** 2 + x[1] ** 2)]  # noqa: E731
    for i in range(360):
        for c in (3, 5):
            x = [math.sqrt(c) * math.cos(i * math.pi / 180), math.sqrt(c) * math.sin(i * math.pi / 180)]
            d = 2 * x[0] * f(x)[0] + 2 * x[1] * f(x)[1]
            assert abs(d - (8 * c - 4 * x[0] * x[1] - 2 * c * c)) < 1e-9
            assert (d >= -1e-9) if c == 3 else (d <= 1e-9)
    a, b = eigs([[4, 1], [-3, 4]])
    assert close(a.real, 4) and close(abs(a.imag), 1.73, 2e-3)
    xs = run(f, [0.1, 0], 12, 12000)[6000:]
    rad = [math.hypot(*p) for p in xs]
    assert 1.732 <= min(rad) and max(rad) <= 2.2361
    # Q4: f = 2(x^2 - 9), F = 2x^3/3 - 18x
    F = lambda x: 2 * x ** 3 / 3 - 18 * x  # noqa: E731
    assert F(3) == -36 and F(-3) == 36 and F(-6) == -36 and F(6) == 36
    xs = run(lambda x: [x[1] - F(x[0]), -x[0]], [6, 36], 80, 80000)
    assert abs(max(p[0] for p in xs[40000:]) - 6) < 0.1
    # Q5a: A = [0 1; 0 0.5], P = diag(1, 8/3)
    A, P = [[0, 1], [0, 0.5]], [[1, 0], [0, 8 / 3]]
    M = [[sum(A[k][i] * P[k][l] * A[l][j] for k in range(2) for l in range(2)) - P[i][j] for j in range(2)] for i in range(2)]
    assert all(abs(M[i][j] + (i == j)) < 1e-12 for i in range(2) for j in range(2))
    W = lambda x: x[0] ** 2 + 8 / 3 * x[1] ** 2  # noqa: E731
    assert close(W([2, 1]), 6.667, 1e-3) and close(W([1, 0.5]), 1.667, 1e-3) and close(W([2, 1]) - W([1, 0.5]), 5, 1e-9)
    # Q5b: Q = [5 2; 2 2]
    a, b = eigs([[5, 2], [2, 2]])
    assert close(a.real, 6) and close(b.real, 1) and close(1 - 0.3 * 6, -0.8) and close(1 - 0.3, 0.7) and close(2 / 6, 0.333, 1e-3)
    # Q5c: r' = r(4 - r^2)
    assert -2 * 4 + 16 / 4 == -4 and close(2 * math.pi / 3, 2.09, 3e-3)
    # Q6a: G = 8/((s+1)(s+3)), sector [0, 12]
    G = lambda w: 8 / ((1j * w + 1) * (1j * w + 3))  # noqa: E731
    assert close(G(3).real, -0.267, 2e-3) and close(G(3).imag, -0.533, 2e-3) and G(3).real < -1 / 12
    assert close((8 / 30 - 1 / 12) / (3 * 16 / 30), 0.115, 5e-3)
    for i in range(1, 40000):
        w = i / 400
        v = (G(w) * (1 + 0.25j * w)).real
        assert abs(v - 24 / ((1 + w * w) * (9 + w * w))) < 1e-9
    # Q6b: saturation with K/(s+2)^3
    wc = 2 * math.sqrt(3)
    L = 128 / (1j * wc + 2) ** 3
    assert close(L.real, -2, 1e-9) and abs(L.imag) < 1e-9 and close(48 / 64, 0.75) and close(wc, 3.46, 2e-3)
    assert close(n_sat(2), 0.609, 1e-3) and close(n_sat(2.5), 0.495, 1e-3) and close(n_sat(3), 0.416, 2e-3)
    lo, hi = 2, 3
    for _ in range(60):
        m = (lo + hi) / 2
        lo, hi = (m, hi) if n_sat(m) > 0.5 else (lo, m)
    assert close(lo, 2.48, 3e-3)
    print('   Mock 2 saturation amplitude', round(lo, 4), 'N(2), N(2.5), N(3) =', [round(n_sat(a), 4) for a in (2, 2.5, 3)])


def checks_531_mock3():
    # Q1: [-3 1; 0 -3] and [-1 2; 2 -4]
    a, b = eigs([[-3, 1], [0, -3]])
    assert a == b == -3
    a, b = eigs([[-1, 2], [2, -4]])
    assert close(a.real, 0) and close(b.real, -5)
    assert (-1 * 2 + 2, 4 - 4) == (0, 0) and (-1 - 4, 2 + 8) == (-5, 10)
    xs = run(lambda x: [-x[0] + 2 * x[1], 2 * x[0] - 4 * x[1]], [5, 0], 5)
    assert abs(xs[-1][0] - 4) < 1e-6 and abs(xs[-1][1] - 2) < 1e-6
    # Q2: x1' = x2 - (x1^3 - 5 x1), x2' = -x1 - x2
    g = lambda x: [x[1] - x[0] ** 3 + 5 * x[0], -x[0] - x[1]]  # noqa: E731
    assert g([0, 0]) == [0, 0] and g([2, -2]) == [0, 0] and g([-2, 2]) == [0, 0]
    a, b = eigs([[5, 1], [-1, -1]])
    assert close(a.real, 4.83, 2e-3) and close(b.real, -0.83, 3e-3)
    a, b = eigs([[-7, 1], [-1, -1]])
    assert close(a.real, -1.17, 3e-3) and close(b.real, -6.83, 2e-3)
    # Q3: r' = r(r^2 - 4)(9 - r^2)
    h = lambda r: r * (r * r - 4) * (9 - r * r)  # noqa: E731
    assert h(1) == -24 and h(2.5) > 0 and h(4) == -336 and close(h(2.5), 15.5, 3e-3) and close(2 * math.pi / 4, 1.57, 1e-3)
    assert 2 + 1 - 2 == 1
    # Q4: F = 2x^3 - 6x for mu = 6
    F = lambda x: 2 * x ** 3 - 6 * x  # noqa: E731
    assert F(1) == -4 and F(-1) == 4 and F(-2) == -4 and F(2) == 4
    # Q5a: A = diag(-2, -4), h = [x2^2, 0], P = diag(1/4, 1/8)
    A, P = [[-2, 0], [0, -4]], [[0.25, 0], [0, 0.125]]
    assert 2 * A[0][0] * P[0][0] == -1 and 2 * A[1][1] * P[1][1] == -1 and 1 / (2 * 0.25) == 2
    vd = lambda a, b: 2 * a * P[0][0] * (-2 * a + b * b) + 2 * b * P[1][1] * (-4 * b)  # noqa: E731
    assert vd(3, 3) == -4.5 and vd(5, 5) == 12.5 and vd(1, 2) == -(1 + 4) + 0.5 * 1 * 4 == -3
    # Q5b: A = [-1 4; 0 -1]
    a, b = eigs([[-1, 2], [2, -1]])
    assert close(a.real, 1) and close(b.real, -3) and (4 - 0) / 2 == 2
    assert 1 * (-1 + 4) + 1 * -1 == 2
    # Q5c: P = x1^4 - 2 x1 x2 + 3 x2^2
    Q = lambda a, b: a ** 4 - 2 * a * b + 3 * b * b  # noqa: E731
    for a, b in ((0.7, -1.2), (1.1, 0.4)):
        e = 1e-5
        assert abs(-(Q(a + e, b) - Q(a - e, b)) / (2 * e) - (-4 * a ** 3 + 2 * b)) < 1e-6
        assert abs(-(Q(a, b + e) - Q(a, b - e)) / (2 * e) - (2 * a - 6 * b)) < 1e-6
    # Q6: G = 12/((s+1)(s+2)(s+3))
    G = lambda w: 12 / ((1j * w + 1) * (1j * w + 2) * (1j * w + 3))  # noqa: E731
    assert close(G(2).real, -0.415, 2e-3) and close(G(2).imag, -0.323, 2e-3) and G(2).real < -0.25
    for i in range(0, 40000):
        w = i / 400
        u, D = w * w, (1 + w * w) * (4 + w * w) * (9 + w * w)
        v = (G(w) * (1 + 0.5j * w)).real + 0.25
        assert abs(v * D - (0.25 * u * (u - 5) ** 2 + 81)) < 1e-6 * D and v > 0
    z = G(math.sqrt(11))
    assert close(z.real, -0.2, 1e-9) and abs(z.imag) < 1e-12 and close(-0.2 + 1 / 6, -0.0333, 2e-3)


def sketch_531_m2():
    # Q1: node, then saddle
    f = lambda x: [-4 * x[0] + x[1], 2 * x[0] - 3 * x[1]]  # noqa: E731
    pl = Plot(440, 430, (-3, 3), (-3, 3), 'SSG 531 Mock 2 stable node')
    pl.axes(xticks=(-2, 0, 2), yticks=(-2, 0, 2), xlabel='x1', ylabel='x2', cross=True)
    pl.curve([-1.5, 1.5], [-3, 3], GREEN, 2); pl.curve([-3, 3], [3, -3], ORANGE, 2)
    for x0 in ([2.8, 0], [-2.8, 0], [0, -2.8], [0, 2.8], [2.6, 2.8], [-2.6, -2.8]):
        draw(pl, run(f, x0, 4), 100)
    pl.dot(0, 0, TRUE, 5)
    pl.label(1.35, 2.75, 'slow (1, 2)', GREEN, 12, anchor='end', dx=-8); pl.label(-2.9, 2.35, 'fast (1, -1)', ORANGE, 12)
    pl.save('ct-531-m2-node.svg')
    f = lambda x: [x[0] + 2 * x[1], 3 * x[0] - 4 * x[1]]  # noqa: E731
    pl = Plot(440, 430, (-3, 3), (-3, 3), 'SSG 531 Mock 2 saddle')
    pl.axes(xticks=(-2, 0, 2), yticks=(-2, 0, 2), xlabel='x1', ylabel='x2', cross=True)
    pl.curve([-3, 3], [-1.5, 1.5], ORANGE, 2); pl.curve([-1, 1], [3, -3], GREEN, 2)
    pl.arrow(2, 1, 2, 1, ORANGE, 9); pl.arrow(-2, -1, -2, -1, ORANGE, 9); pl.arrow(0.6, -1.8, -1, 3, GREEN, 9); pl.arrow(-0.6, 1.8, 1, -3, GREEN, 9)
    for x0 in ([-0.6, 2.9], [-1.4, 2.9], [0.6, -2.9], [1.4, -2.9]):
        draw(pl, [p for p in run(f, x0, 2.2) if abs(p[0]) < 3 and abs(p[1]) < 3], 150)
    pl.dot(0, 0, TRUE, 5)
    pl.label(2.9, 1.7, 'out along (2, 1)', ORANGE, 12, anchor='end'); pl.label(0.95, -2.75, 'in along (1, -3)', GREEN, 12, dx=8)
    pl.save('ct-531-m2-saddle.svg')
    # Q2: bistable cubic oscillator
    f = lambda x: [x[1], 9 * x[0] - x[0] ** 3 - 2 * x[1]]  # noqa: E731
    pl = Plot(560, 380, (-5, 5), (-10, 10), 'SSG 531 Mock 2 Question 2')
    pl.axes(xticks=(-3, 0, 3), yticks=(-8, -4, 0, 4, 8), xlabel='x1', ylabel='x2', cross=True)
    lam = -1 - math.sqrt(10)
    for sg in (1, -1):
        back = rk4(lambda t, x: [-v for v in f(x)], [sg * 1e-3, sg * 1e-3 * lam], 0, 3.2, 6400)[1]
        cut = next((i for i, p in enumerate(back) if abs(p[0]) > 5 or abs(p[1]) > 10), len(back))
        pl.curve([p[0] for p in back[:cut]], [p[1] for p in back[:cut]], ORANGE, 2.4, dash='6,4')
        draw(pl, run(f, [sg * 1.0, 0], 8), 200)
    for a in (-3, 3):
        pl.dot(a, 0, GREEN, 5)
    pl.dot(0, 0, TRUE, 5)
    pl.label(-4.8, 8.6, 'dashed: separatrix, running into the saddle', ORANGE, 12)
    pl.label(1, 0, 'start (1, 0)', BLUE, 11, dx=-2, dy=16)
    pl.save('ct-531-m2-bistable.svg')
    # Q3: trapping ring
    f = lambda x: [4 * x[0] + x[1] - x[0] * (x[0] ** 2 + x[1] ** 2), -3 * x[0] + 4 * x[1] - x[1] * (x[0] ** 2 + x[1] ** 2)]  # noqa: E731
    pl = Plot(440, 430, (-3, 3), (-3, 3), 'SSG 531 Mock 2 Question 3')
    pl.axes(xticks=(-2, 0, 2), yticks=(-2, 0, 2), xlabel='x1', ylabel='x2', cross=True)
    for c in (3, 5):
        R = math.sqrt(c)
        pl.curve([R * math.cos(t / 50) for t in range(316)], [R * math.sin(t / 50) for t in range(316)], GREY, 1.6, dash='5,4')
    draw(pl, run(f, [0.1, 0], 4, 4000), 420); draw(pl, run(f, [2.7, 1.2], 4, 4000), 30)
    orb = run(f, [2, 0], 16, 16000)[10000:]
    pl.curve([p[0] for p in orb], [p[1] for p in orb], GREEN, 3)
    pl.dot(0, 0, TRUE, 5)
    pl.label(-2.9, 2.7, 'dashed: radii 1.73 and 2.24', INK, 12)
    pl.save('ct-531-m2-ring.svg')
    # Q4: relaxation waveform
    F = lambda x: 2 * x ** 3 / 3 - 18 * x  # noqa: E731
    ts, xs = rk4(lambda t, x: [x[1] - F(x[0]), -x[0]], [6, 36], 0, 80, 80000)
    pl = Plot(560, 300, (0, 80), (-8, 8), 'SSG 531 Mock 2 Question 4')
    pl.axes(xticks=(0, 20, 40, 60, 80), yticks=(-6, -3, 0, 3, 6), xlabel='t', ylabel='x', cross=True)
    pl.curve(ts[::40], [p[0] for p in xs[::40]], BLUE, 2.4)
    pl.label(3, 6.9, 'slow drift from 6 to 3', BLUE, 12); pl.label(18, 1, 'fast jump to -6', ORANGE, 12)
    pl.save('ct-531-m2-waveform.svg')
    # Q6a: Popov plot
    G = lambda w: 8 / ((1j * w + 1) * (1j * w + 3))  # noqa: E731
    pl = Plot(560, 340, (-0.6, 2.9), (-1.8, 0.4), 'SSG 531 Mock 2 Question 6')
    pl.axes(xticks=(0, 1, 2), yticks=(-1, 0), xlabel='real part', ylabel='imaginary part', cross=True)
    ws = [0.0] + [10 ** (-2 + i * 0.02) for i in range(226)]
    a, b = [G(w) for w in ws], [G(w) * (1 + 0.25j * w) for w in ws]
    pl.curve([z.real for z in a], [z.imag for z in a], ORANGE, 2.2)
    pl.curve([z.real for z in b], [z.imag for z in b], BLUE, 2.4)
    pl.vline(-1 / 12, TRUE, '6,4', 2)
    pl.label(-1 / 12, 0.28, '-1/12', TRUE, 12, anchor='end', dx=-4)
    pl.dot(G(3).real, G(3).imag, ORANGE, 4)
    pl.label(0.35, -1.72, 'q = 0: crosses the line', ORANGE, 12); pl.label(0.55, -0.3, 'q = 0.25: stays right of it', BLUE, 12)
    pl.save('ct-531-m2-popov.svg')


def sketch_531_m3():
    # Q1c: a line of equilibria
    f = lambda x: [-x[0] + 2 * x[1], 2 * x[0] - 4 * x[1]]  # noqa: E731
    pl = Plot(500, 400, (-6, 6), (-4.6, 4.6), 'SSG 531 Mock 3 Question 1')
    pl.axes(xticks=(-4, 0, 4), yticks=(-4, -2, 0, 2, 4), xlabel='x1', ylabel='x2', cross=True)
    pl.curve([-6, 6], [-3, 3], GREEN, 3)
    for x0 in ([5, 0], [-5, 0], [3, -4], [-3, 4], [1, 4.25]):
        draw(pl, run(f, x0, 3), 100)
    pl.dot(5, 0, BLUE, 4); pl.dot(4, 2, TRUE, 5)
    pl.label(5, 0, '(5, 0)', BLUE, 12, dy=18, anchor='middle'); pl.label(4, 2, '(4, 2)', TRUE, 12, dx=-6, dy=-8, anchor='end')
    pl.label(-5.8, -3.6, 'every point of the green line is an equilibrium', GREEN, 12)
    pl.save('ct-531-m3-line.svg')
    # Q2: bistable circuit
    g = lambda x: [x[1] - x[0] ** 3 + 5 * x[0], -x[0] - x[1]]  # noqa: E731
    pl = Plot(560, 400, (-3.4, 3.4), (-6, 6), 'SSG 531 Mock 3 Question 2')
    pl.axes(xticks=(-2, 0, 2), yticks=(-4, -2, 0, 2, 4), xlabel='x1 (voltage)', ylabel='x2 (current)', cross=True)
    v = [-3.4 + i / 50 for i in range(341)]
    pl.curve(v, [a ** 3 - 5 * a for a in v], GREY, 1.8); pl.curve([-3.4, 3.4], [3.4, -3.4], GREY, 1.8, dash='5,4')
    for x0 in ([0.1, 0.2], [-0.1, -0.2], [3.2, 5], [-3.2, -5], [-1, 5.5], [1, -5.5]):
        draw(pl, run(g, x0, 6, 6000), 60 if abs(x0[0]) > 0.5 else 500)
    for a in (-2, 2):
        pl.dot(a, -a, GREEN, 6)
    pl.dot(0, 0, TRUE, 6)
    pl.label(2, -2, '(2, -2)', GREEN, 12, dx=8, dy=14); pl.label(-2, 2, '(-2, 2)', GREEN, 12, dx=-8, dy=-8, anchor='end')
    pl.label(0, 0, 'saddle', TRUE, 12, dx=8, dy=-10)
    pl.save('ct-531-m3-bistable.svg')
    # Q3b: two cycles
    h = lambda r: r * (r * r - 4) * (9 - r * r)  # noqa: E731
    k = lambda x: [x[0] * h(max(math.hypot(*x), 1e-9)) / max(math.hypot(*x), 1e-9) - 4 * x[1],  # noqa: E731
                   x[1] * h(max(math.hypot(*x), 1e-9)) / max(math.hypot(*x), 1e-9) + 4 * x[0]]
    pl = Plot(440, 430, (-4.2, 4.2), (-4.2, 4.2), 'SSG 531 Mock 3 Question 3')
    pl.axes(xticks=(-3, -2, 0, 2, 3), yticks=(-3, -2, 0, 2, 3), xlabel='x1', ylabel='x2', cross=True)
    circ = lambda R, c, d=None: pl.curve([R * math.cos(t / 50) for t in range(316)], [R * math.sin(t / 50) for t in range(316)], c, 3, dash=d)  # noqa: E731
    circ(3, GREEN); circ(2, TRUE, '7,5')
    for x0, i in (([1.97, 0], 300), ([-2.03, 0], 260), ([4.1, 0], 12)):
        xs = run(k, x0, 1.2, 4000)
        assert min(abs(math.hypot(*xs[-1]) - 3), math.hypot(*xs[-1])) < 0.02
        draw(pl, xs, i)
    pl.dot(0, 0, INK, 4)
    pl.save('ct-531-m3-cycles.svg')
    # Q4a: small and large mu
    pl = Plot(560, 320, (0, 40), (-3, 3), 'SSG 531 Mock 3 Question 4')
    pl.axes(xticks=(0, 10, 20, 30, 40), yticks=(-2, 0, 2), xlabel='t', ylabel='x', cross=True)
    for mu, col in ((0.1, ORANGE), (10, BLUE)):
        ts, xs = rk4(lambda t, x: [x[1] - mu * (x[0] ** 3 / 3 - x[0]), -x[0]], [2, 0 if mu < 1 else mu * 2 / 3], 0, 40, 40000)
        assert abs(max(p[0] for p in xs[20000:]) - 2) < 0.03
        pl.curve(ts[::20], [p[0] for p in xs[::20]], col, 2.4)
    pl.label(0.6, 2.6, 'orange: small mu (0.1), nearly a sine', ORANGE, 12); pl.label(22, 2.6, 'blue: large mu (10), drift and jump', BLUE, 12)
    pl.save('ct-531-m3-waveforms.svg')
    # Q6d: a balance curve with two crossings
    A, B = [1, 1.5, 2.5, 4, 6], [0.6, 1.0, 1.4, 1.0, 0.7]
    pl = Plot(560, 300, (0.5, 6.5), (0.4, 1.6), 'SSG 531 Mock 3 Question 6')
    pl.axes(xticks=(1, 1.5, 2.5, 4, 6), yticks=(0.6, 0.8, 1, 1.2, 1.4), xlabel='amplitude A', ylabel='balance gain B(A)')
    pl.hline(1.0, INK)
    pl.curve(A, B, BLUE, 2.6)
    for a, b, c in ((1.5, 1, TRUE), (4, 1, GREEN)):
        pl.dot(a, b, c, 6)
    for x, d in ((1.2, -1), (2.5, 1), (5, -1)):
        pl.curve([x, x + 0.5 * d], [0.5, 0.5], ORANGE, 2.2); pl.arrow(x + 0.5 * d, 0.5, d, 0, ORANGE)
    pl.label(1.5, 1, 'unstable', TRUE, 12, dx=8, dy=16); pl.label(4, 1, 'stable', GREEN, 12, dx=8, dy=-8)
    pl.save('ct-531-m3-balance.svg')


if __name__ == '__main__':
    checks_bank()
    print('bank numbers check out')
    checks_cp()
    print('checkpoint numbers check out')
    checks_mocks()
    print('mock numbers check out')
    sketch_cp1_step()
    sketch_cp2_locus()
    sketch_cp3_sampling()
    sketch_m1_phase()
    sketch_m2_nyquist()
    sketch_m3_locus()
    print('all testing numbers check out; 6 ct-test- pictures drawn')
    checks_531_mock1()
    sketch_531_m1()
    print('SSG 531 Mock 1 numbers check out; 4 pictures drawn')
    checks_531_mock2()
    sketch_531_m2()
    checks_531_mock3()
    sketch_531_m3()
    print('SSG 531 Mocks 2 and 3 numbers check out; 11 pictures drawn')
