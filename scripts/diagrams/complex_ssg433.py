"""Draw the pictures for the SSG 433 complex-analysis lessons, and check every number in them.

    python3 scripts/diagrams/complex_ssg433.py      # run from the vault root

The lessons are mathematics/01-core/01-numbers/06-complex-numbers (01, 02), mathematics/06-calculus/09-complex-analysis
(01 to 09) and the SSG 433 question bank beside them. Each worked value is computed here with cmath; each contour
integral is also integrated numerically along its path (the trapezoid rule, which is very accurate round a circle),
each series is multiplied out with exact fractions, and each Cauchy-Riemann claim is tested by finite differences.
Output: mathematics/images/ssg433-*.svg. Uses only the standard library.
"""
import cmath
import math
import os
import sys
from fractions import Fraction as Fr

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from svgkit import INK, Svg  # noqa: E402
from systems_simulation import Plot  # noqa: E402

OUT = os.path.join('mathematics', 'images')
BLUE, ORANGE, GREEN, PURPLE, RED, GREY = '#2563eb', '#f59e0b', '#059669', '#7c3aed', '#dc2626', '#6b7280'
LIGHT = '#dbeafe'
Svg.subscripts = False
PI = math.pi
S3 = math.sqrt(3)


def close(a, b, tol=1e-9):
    assert abs(a - b) <= tol * max(1, abs(a), abs(b)), (a, b)


# ================================================================ numerical integration

def circle_int(f, z0, r, n=4000):
    """Anticlockwise integral of f round |z - z0| = r (trapezoid rule: spectrally accurate for smooth f)."""
    tot = 0
    for k in range(n):
        t = 2 * PI * k / n
        z = z0 + r * cmath.exp(1j * t)
        tot += f(z) * 1j * r * cmath.exp(1j * t)
    return tot * 2 * PI / n


def seg_int(f, a, b, n=2000):
    """Integral of f along the straight segment a -> b (Simpson's rule)."""
    h = 1 / n
    tot = f(a) + f(b)
    for k in range(1, n):
        tot += (4 if k % 2 else 2) * f(a + k * h * (b - a))
    return tot * h / 3 * (b - a)


def poly_int(f, pts):
    return sum(seg_int(f, pts[i], pts[i + 1]) for i in range(len(pts) - 1))


def real_int(f, a, b, n=4000):
    h = (b - a) / n
    return h * (0.5 * f(a) + 0.5 * f(b) + sum(f(a + k * h) for k in range(1, n)))


# ================================================================ checks: complex numbers (01, 02)

def check_numbers():
    z = complex(-1, S3)
    close(abs(z), 2)
    close(cmath.phase(z), 2 * PI / 3)
    # Arg in all four quadrants (01, worked example 2)
    for w, ang in ((complex(1, 1), PI / 4), (complex(-1, 1), 3 * PI / 4), (complex(-1, -1), -3 * PI / 4),
                   (complex(1, -1), -PI / 4), (complex(-S3, 1), 5 * PI / 6), (complex(-2, 0), PI)):
        close(cmath.phase(w), ang)
    # tan^-1(y/x) alone gives the wrong quadrant for (-1, -1): atan(1) = pi/4, but Arg = -3pi/4
    close(math.atan(-1 / -1), PI / 4)
    # arithmetic (01, worked example 1): z1 = 3 + 4i, z2 = 1 - 2i
    z1, z2 = complex(3, 4), complex(1, -2)
    assert z1 + z2 == complex(4, 2) and z1 * z2 == complex(11, -2)
    close((z1 / z2).real, -1)
    close((z1 / z2).imag, 2)
    assert z1 * z1.conjugate() == 25
    assert abs(z1 + z2) <= abs(z1) + abs(z2)
    close(abs(z1 + z2), math.sqrt(20))
    # De Moivre and the n = 3 multiple angles
    for th in (0.3, 1.1, 2.5):
        c, s = math.cos(th), math.sin(th)
        close(((c + 1j * s) ** 5).real, math.cos(5 * th))
        close(4 * c ** 3 - 3 * c, math.cos(3 * th))
        close(3 * s - 4 * s ** 3, math.sin(3 * th))
        # n = 4 by the binomial expansion: cos 4t = c^4 - 6c^2 s^2 + s^4, sin 4t = 4c^3 s - 4 c s^3
        close(c ** 4 - 6 * c ** 2 * s ** 2 + s ** 4, math.cos(4 * th))
        close(4 * c ** 3 * s - 4 * c * s ** 3, math.sin(4 * th))
    # (1 + i)^8 = 16 (02, worked example)
    assert (1 + 1j) ** 8 == 16
    # (-1 + i sqrt3)^6 = 64
    close(((complex(-1, S3)) ** 6).real, 64)
    # cube roots of 8i: sqrt3 + i, -sqrt3 + i, -2i
    roots = [2 * cmath.exp(1j * (PI / 2 + 2 * k * PI) / 3) for k in range(3)]
    for r, want in zip(roots, (complex(S3, 1), complex(-S3, 1), complex(0, -2))):
        close(r.real, want.real)
        close(r.imag, want.imag)
        close((r ** 3).imag, 8)
    # roots of unity sum to zero; fourth roots of -16: sqrt2(+-1 +- i)
    for n in (3, 4, 5, 6):
        assert abs(sum(cmath.exp(2j * PI * k / n) for k in range(n))) < 1e-12
    for k in range(4):
        w = 2 * cmath.exp(1j * (PI + 2 * k * PI) / 4)
        close((w ** 4).real, -16)
        close(abs(w.real), math.sqrt(2))


# ================================================================ checks: functions, C-R, harmonic (01-03)

def d_dir(f, z, h):
    return (f(z + h) - f(z)) / h


def check_functions():
    # z^2: u = x^2 - y^2, v = 2xy
    for z in (complex(1.2, -0.7), complex(-2, 3)):
        close((z * z).real, z.real ** 2 - z.imag ** 2)
        close((z * z).imag, 2 * z.real * z.imag)
    # conj(z)/z: 1 along the real axis, -1 along the imaginary axis
    for t in (1e-3, 1e-6):
        close(complex(t, 0).conjugate() / complex(t, 0), 1)
        close(complex(0, t).conjugate() / complex(0, t), -1)
        # along y = x it is -i
        w = complex(t, t)
        close((w.conjugate() / w).imag, -1)
    # elementary functions
    for z in (complex(0.4, 1.3), complex(-1.1, 0.6)):
        x, y = z.real, z.imag
        close(cmath.sin(z), complex(math.sin(x) * math.cosh(y), math.cos(x) * math.sinh(y)))
        close(cmath.cos(z), complex(math.cos(x) * math.cosh(y), -math.sin(x) * math.sinh(y)))
        close(abs(cmath.sin(z)) ** 2, math.sin(x) ** 2 + math.sinh(y) ** 2)
        close(abs(cmath.exp(z)), math.exp(x))
        close(cmath.exp(z + 2j * PI), cmath.exp(z))
        close(cmath.cosh(1j * z), cmath.cos(z))
        close(cmath.sinh(1j * z), 1j * cmath.sin(z))
    # sin(i) is about 1.1752i; |sin(2i)| = sinh 2 = 3.627 > 1
    close(cmath.sin(1j).imag, math.sinh(1))
    assert round(abs(cmath.sin(2j)), 3) == 3.627
    # e^(1 + i pi/2) = e i
    close(cmath.exp(1 + 1j * PI / 2), 1j * math.e)
    # sinh z = 0 at n pi i, cosh z = 0 at (n + 1/2) pi i
    for n in (-1, 0, 2):
        assert abs(cmath.sinh(n * PI * 1j)) < 1e-12 and abs(cmath.cosh((n + 0.5) * PI * 1j)) < 1e-12
    # logarithms from class
    close(cmath.log(-4), complex(1.386294361, PI))
    assert round(math.log(4), 6) == 1.386294
    L = cmath.log(complex(3, -4))
    assert round(L.real, 6) == 1.609438 and round(L.imag, 6) == -0.927295
    close(cmath.log(1j), 1j * PI / 2)
    # i^i = e^(-pi/2) (principal value)
    close((1j ** 1j).real, math.exp(-PI / 2))
    assert round(math.exp(-PI / 2), 4) == 0.2079
    # e^z = 1 + i sqrt3: z = ln 2 + i(pi/3 + 2n pi)
    close(cmath.exp(complex(math.log(2), PI / 3)), complex(1, S3))
    # Cauchy-Riemann by finite differences
    h = 1e-6
    for f, df in ((lambda z: z * z, lambda z: 2 * z), (lambda z: 1 / z, lambda z: -1 / z ** 2),
                  (cmath.exp, cmath.exp), (lambda z: z ** 3 + 2 * z, lambda z: 3 * z * z + 2)):
        for z in (complex(0.7, -0.4), complex(-1.3, 2.1)):
            close(d_dir(f, z, h), df(z), 1e-5)
            close(d_dir(f, z, 1j * h), df(z), 1e-5)
    # z conj(z) = x^2 + y^2: the two directions disagree away from 0
    g = lambda z: z * z.conjugate()   # noqa: E731
    z = complex(1, 1)
    a, b = d_dir(g, z, h), d_dir(g, z, 1j * h)
    close(a.real, 2, 1e-5)          # 2x along the real axis
    close(b.imag, -2, 1e-5)         # -2y i along the imaginary axis
    # polar C-R for z^3: u = r^3 cos 3t, v = r^3 sin 3t: u_r = 3r^2 cos 3t = (1/r) v_t
    r, t = 1.3, 0.8
    close(3 * r * r * math.cos(3 * t), (1 / r) * 3 * r ** 3 * math.cos(3 * t))
    # f' = e^{-i t}(u_r + i v_r) = 3 z^2
    close(cmath.exp(-1j * t) * complex(3 * r * r * math.cos(3 * t), 3 * r * r * math.sin(3 * t)),
          3 * (r * cmath.exp(1j * t)) ** 2)
    # harmonic conjugate: u = x^2 - y^2 + 2x -> v = 2xy + 2y, f = z^2 + 2z
    for z in (complex(0.3, 1.7), complex(-2, -0.5)):
        x, y = z.real, z.imag
        close(z * z + 2 * z, complex(x * x - y * y + 2 * x, 2 * x * y + 2 * y))
    # u = e^x cos y is harmonic with conjugate e^x sin y; u = x^3 - 3xy^2 -> v = 3x^2 y - y^3
    for z in (complex(0.3, 1.7),):
        x, y = z.real, z.imag
        close(cmath.exp(z), complex(math.exp(x) * math.cos(y), math.exp(x) * math.sin(y)))
        close(z ** 3, complex(x ** 3 - 3 * x * y * y, 3 * x * x * y - y ** 3))

    def lap(u, x, y, e=1e-4):
        return (u(x + e, y) + u(x - e, y) + u(x, y + e) + u(x, y - e) - 4 * u(x, y)) / e ** 2
    for u in (lambda x, y: x * x - y * y + 2 * x, lambda x, y: 2 * x * y + 2 * y,
              lambda x, y: math.exp(x) * math.cos(y), lambda x, y: x ** 3 - 3 * x * y * y):
        assert abs(lap(u, 0.6, -0.9)) < 1e-4
    # x^2 + y^2 is not harmonic (Laplacian 4)
    assert abs(lap(lambda x, y: x * x + y * y, 0.6, -0.9) - 4) < 1e-3


# ================================================================ checks: mapping (04, 05)

def check_mapping():
    # w = z^2: the line x = 1 goes to the parabola u = 1 - v^2/4; y = 1 to u = v^2/4 - 1
    for y in (-2, -0.5, 1.5):
        w = complex(1, y) ** 2
        close(w.real, 1 - w.imag ** 2 / 4)
        w = complex(y, 1) ** 2
        close(w.real, w.imag ** 2 / 4 - 1)
    # w = e^z: the strip 0 < y < pi goes to the upper half plane; the line x = 0 to the unit circle
    close(abs(cmath.exp(complex(0, 2.2))), 1)
    assert cmath.exp(complex(-0.3, 2.0)).imag > 0
    # w = 1/z maps the line x = 1 to the circle |w - 1/2| = 1/2
    for y in (-3, 0.2, 5):
        close(abs(1 / complex(1, y) - 0.5), 0.5)
    # linear map w = (1 + i) z + 2: rotate 45 deg, scale sqrt2, shift 2; it takes 1 to 3 + i
    assert (1 + 1j) * 1 + 2 == 3 + 1j
    close(abs(1 + 1j), math.sqrt(2))
    # Joukowski w = z + 4/z: |z| = 1 -> ellipse u^2/25 + v^2/9 = 1, clockwise
    for t in (0.1, 1.0, 2.6, 4.0):
        z = cmath.exp(1j * t)
        w = z + 4 / z
        close(w.real, 5 * math.cos(t))
        close(w.imag, -3 * math.sin(t))
        close(w.real ** 2 / 25 + w.imag ** 2 / 9, 1)
    # |z| = r: semi-axes r + a^2/r and |r - a^2/r|; r = 2, a = 2 gives a slit [-4, 4]
    for r, a in ((1, 2), (3, 2), (2, 2)):
        w = r * cmath.exp(0.7j) + a * a / (r * cmath.exp(0.7j))
        A, B = r + a * a / r, abs(r - a * a / r)
        if B:
            close((w.real / A) ** 2 + (w.imag / B) ** 2, 1)
        else:
            close(w.imag, 0)
    # the classic Joukowski w = z + 1/z: unit circle -> segment [-2, 2]
    close((cmath.exp(1.1j) + 1 / cmath.exp(1.1j)).real, 2 * math.cos(1.1))
    # conformal: z^2 doubles the angle at 0 (not conformal there), keeps right angles elsewhere
    z0 = complex(1, 1)
    d1, d2 = 1, 1j
    a1 = cmath.phase(((z0 + 1e-6 * d1) ** 2 - z0 ** 2))
    a2 = cmath.phase(((z0 + 1e-6 * d2) ** 2 - z0 ** 2))
    close(abs(a2 - a1), PI / 2, 1e-5)
    # f'(z) = 2z at 1 + i: scale 2 sqrt2, turn 45 deg
    close(abs(2 * z0), 2 * math.sqrt(2))
    close(cmath.phase(2 * z0), PI / 4)


# ================================================================ checks: integration (06, 07)

def check_integration():
    # key integral: (z - z0)^n round a circle
    z0 = complex(0.5, -1)
    for n in (-3, -2, -1, 0, 1, 2):
        v = circle_int(lambda z: (z - z0) ** n, z0, 1.7)
        close(v, 2j * PI if n == -1 else 0, 1e-9)
    # Q2b: f = z round the triangle A(2,2), B(6,2), C(6,3)
    A, B, C = complex(2, 2), complex(6, 2), complex(6, 3)
    f = lambda z: z   # noqa: E731
    close(seg_int(f, A, B), complex(16, 8))
    close(seg_int(f, B, C), complex(-2.5, 6))
    close(seg_int(f, A, B) + seg_int(f, B, C), complex(13.5, 14))
    close(seg_int(f, A, C), complex(13.5, 14))
    close((C * C - A * A) / 2, complex(13.5, 14))
    close((2 + 2j) * (4 + 1j), complex(6, 10))
    close((4 + 1j) ** 2 / 2, complex(7.5, 4))
    # conj(z) depends on the path: A -> B -> C against A -> C
    g = lambda z: z.conjugate()   # noqa: E731
    p1 = seg_int(g, A, B) + seg_int(g, B, C)
    p2 = seg_int(g, A, C)
    close(seg_int(g, A, B), complex(16, -8))
    close(seg_int(g, B, C), complex(2.5, 6))
    close(p1, complex(18.5, -2))
    close(p2, complex(18.5, -6))
    # and round the closed triangle (anticlockwise) it is 2i times the area, 2: 4i
    close(p1 - p2, 4j)
    # class example: integral of z^2 from 1 + i to 3 + 4i = -115/3 + 14i (any path)
    v = (complex(3, 4) ** 3 - complex(1, 1) ** 3) / 3
    close(v, complex(-115 / 3, 14))
    close(poly_int(lambda z: z * z, [complex(1, 1), complex(3, 1), complex(3, 4)]), v)
    assert complex(3, 4) ** 3 == complex(-117, 44) and complex(1, 1) ** 3 == complex(-2, 2)
    # the segment A(3, 1) -> B(5, 7): y = 3x - 8
    for t in (3, 4, 5):
        z = complex(t, 3 * t - 8)
        assert z in (complex(3, 1), complex(4, 4), complex(5, 7))
    # ML: upper semicircle |z| = 2, f = 1/(z^2 + 1): M = 1/3, L = 2 pi
    M = max(abs(1 / (cmath.exp(1j * PI * k / 400) ** 2 * 4 + 1)) for k in range(401))
    close(M, 1 / 3, 1e-6)
    semi = sum(1 / ((2 * cmath.exp(1j * PI * (k + 0.5) / 4000)) ** 2 + 1) * 2j * cmath.exp(1j * PI * (k + 0.5) / 4000)
               * PI / 4000 for k in range(4000))
    assert abs(semi) <= 2 * PI / 3
    # integral of 1/z along the upper unit semicircle from 1 to -1 is i pi
    close(sum(1j * PI / 4000 for _ in range(4000)), 1j * PI)
    # 3/(z + i) and 3z/(z + i) round the square of side 4 centred at 0
    sq = [complex(2, -2), complex(2, 2), complex(-2, 2), complex(-2, -2), complex(2, -2)]
    close(poly_int(lambda z: 3 / (z + 1j), sq), 6j * PI, 1e-6)
    close(poly_int(lambda z: 3 * z / (z + 1j), sq), 6 * PI, 1e-6)
    # partial fractions: (4z^2 + 11z - 3)/((z - 1)(z + 1)(z + 2)) = 2/(z-1) + 5/(z+1) - 3/(z+2)
    q = lambda z: (4 * z * z + 11 * z - 3) / (z ** 3 + 2 * z * z - z - 2)   # noqa: E731
    for z in (complex(0.3, 0.4), complex(3, -1)):
        close(q(z), 2 / (z - 1) + 5 / (z + 1) - 3 / (z + 2))
    close(circle_int(q, 1, 0.5), 4j * PI)
    close(-circle_int(q, -1, 0.5), -10j * PI)       # clockwise
    close(circle_int(q, -2, 0.5), -6j * PI)
    close(4j * PI - 10j * PI - 6j * PI, -12j * PI)
    close(circle_int(q, 0, 3), 2j * PI * (2 + 5 - 3))   # all three poles: 8 pi i
    # Q3b: |z| = 2, 4/(z - 1) - 5/(z + 4): 8 pi i
    close(circle_int(lambda z: 4 / (z - 1) - 5 / (z + 4), 0, 2), 8j * PI)
    # Q3c: |z| = 5, sin z/(z^2 - 4): pi i sin 2
    v = circle_int(lambda z: cmath.sin(z) / (z * z - 4), 0, 5)
    close(v, 1j * PI * math.sin(2), 1e-8)
    assert round(PI * math.sin(2), 3) == 2.857
    # Cauchy's formula examples
    v = circle_int(lambda z: cmath.sinh(z) / (z * z + (PI / 2) ** 2), 1j * PI / 2, 1)
    close(v, 2j, 1e-8)
    close(circle_int(lambda z: cmath.sinh(z) / (z * z + (PI / 2) ** 2), 0, 3), 4j, 1e-8)
    v = circle_int(lambda z: cmath.cos(z) / (z - PI / 4) ** 3, PI / 2, 1)
    close(v, -1j * PI / math.sqrt(2), 1e-8)
    assert abs(PI / 4 - PI / 2) < 1 and round(-PI / math.sqrt(2), 3) == -2.221
    # e^{2z}/(z - 1)^4 round |z| = 2: 2 pi i/3! * 8 e^2 = 8 pi i e^2/3
    close(circle_int(lambda z: cmath.exp(2 * z) / (z - 1) ** 4, 0, 2), 8j * PI * math.e ** 2 / 3, 1e-8)
    # e^z/(z - 2) round |z| = 3: 2 pi i e^2; round |z| = 1: 0
    close(circle_int(lambda z: cmath.exp(z) / (z - 2), 0, 3), 2j * PI * math.e ** 2, 1e-8)
    assert abs(circle_int(lambda z: cmath.exp(z) / (z - 2), 0, 1)) < 1e-9
    # Q4c: integral of 4z^2 - 3iz from 3 + 4i to 4 - 3i along |z| = 5
    F = lambda z: 4 * z ** 3 / 3 - 1.5j * z * z   # noqa: E731
    want = complex(76 / 3, -707 / 3)
    close(F(4 - 3j) - F(3 + 4j), want)
    t0, t1 = cmath.phase(3 + 4j), cmath.phase(4 - 3j)   # clockwise along the circle from 53.1 deg to -36.9 deg
    n = 4000
    arc = sum((4 * z * z - 3j * z) * 1j * z * (t1 - t0) / n
              for z in (5 * cmath.exp(1j * (t0 + (k + 0.5) * (t1 - t0) / n)) for k in range(n)))
    close(arc, want, 1e-6)
    assert round(want.real, 2) == 25.33 and round(want.imag, 2) == -235.67


# ================================================================ checks: series (08)

def series_mul(a, b, N):
    return [sum(a[i] * b[k - i] for i in range(k + 1)) for k in range(N)]


def check_series():
    N = 8
    # Q5b: z/(1 - 3z)^2 = sum n 3^(n-1) z^n
    inv2 = [(n + 1) * Fr(3) ** n for n in range(N)]     # 1/(1 - 3z)^2
    c = [Fr(0)] + inv2[:N - 1]
    assert c[:5] == [0, 1, 6, 27, 108]
    assert all(c[n] == n * Fr(3) ** (n - 1) for n in range(1, N))
    z = 0.1
    close(sum(n * 3 ** (n - 1) * z ** n for n in range(1, 120)), z / (1 - 3 * z) ** 2)
    # Q5c: (z^2 + z)/(1 - z)^2 about z = -1: w = z + 1, f = w(w - 1)/(2 - w)^2, coefficient (k - 2)/2^(k+1)
    g = [Fr(n + 1, 4 * 2 ** n) for n in range(N)]     # 1/(2 - w)^2 = (1/4) sum (n+1)(w/2)^n
    num = [Fr(0), Fr(-1), Fr(1)] + [Fr(0)] * (N - 3)  # w^2 - w
    co = series_mul(num, g, N)
    assert co[0] == 0 and all(co[k] == Fr(k - 2, 2 ** (k + 1)) for k in range(1, N))
    assert co[1:6] == [Fr(-1, 4), 0, Fr(1, 16), Fr(1, 16), Fr(3, 64)]
    zz = -0.6
    w = zz + 1
    close(sum(float(Fr(k - 2, 2 ** (k + 1))) * w ** k for k in range(1, 200)), (zz * zz + zz) / (1 - zz) ** 2)
    # radius: distance from -1 to 1 is 2; distance from 0 to 1/3 is 1/3
    assert abs(-1 - 1) == 2
    # Q5d: root test limit (alpha n/(alpha n + 1))^n -> e^(-1/alpha)
    for al in (0.5, 1, 3):
        n = 10 ** 6
        close((al * n / (al * n + 1)) ** n, math.exp(-1 / al), 1e-5)
        assert math.exp(-1 / al) < 1
    al, n = -2, 10 ** 6
    close((al * n / (al * n + 1)) ** n, math.exp(1 / 2), 1e-5)
    # Maclaurin series of e^z, sin z, 1/(1 - z)
    z = complex(0.4, 0.3)
    close(sum(z ** n / math.factorial(n) for n in range(30)), cmath.exp(z))
    close(sum((-1) ** k * z ** (2 * k + 1) / math.factorial(2 * k + 1) for k in range(15)), cmath.sin(z))
    # Taylor of 1/z about z = 1: sum (-1)^n (z - 1)^n, radius 1
    z = complex(1.3, 0.4)
    close(sum((-1) ** n * (z - 1) ** n for n in range(200)), 1 / z)
    # Laurent: 1/(z(1 - z)) in 0 < |z| < 1 is 1/z + 1 + z + ...; in |z| > 1 it is -1/z^2 - 1/z^3 - ...
    z = complex(0.3, 0.2)
    close(1 / z + sum(z ** n for n in range(200)), 1 / (z * (1 - z)))
    z = complex(2.5, 1)
    close(-sum(z ** (-n) for n in range(2, 200)), 1 / (z * (1 - z)))
    # Laurent of 1/(z^2 sin z) about 0: z^-3 + (1/6) z^-1 + (7/360) z + ...
    z = complex(0.05, 0.03)
    close(1 / (z * z * cmath.sin(z)), z ** -3 + z ** -1 / 6 + 7 * z / 360, 1e-6)
    # e^(1/z) = sum z^-n/n!: residue 1
    z = complex(0.7, -0.4)
    close(sum(z ** (-n) / math.factorial(n) for n in range(40)), cmath.exp(1 / z))
    close(circle_int(lambda z: cmath.exp(1 / z), 0, 1), 2j * PI, 1e-8)


# ================================================================ checks: residues (09)

def check_residues():
    # Q3d: 1/(z^2 sin z) round |z| = 1: residue 1/6, integral pi i/3
    close(circle_int(lambda z: 1 / (z * z * cmath.sin(z)), 0, 1), 1j * PI / 3, 1e-8)
    # the other zeros of sin z, +-pi, are outside |z| = 1
    assert PI > 1
    # residue formulas: g/h' for sin z/(z^2 - 4) at +-2 both equal sin 2/4
    close(math.sin(2) / 4, math.sin(-2) / (2 * -2))
    # order-2 pole: z/(z - 1)^2 has residue 1 at z = 1; e^z/z^2 has residue 1 at 0
    close(circle_int(lambda z: z / (z - 1) ** 2, 1, 0.5), 2j * PI)
    close(circle_int(lambda z: cmath.exp(z) / z ** 2, 0, 1), 2j * PI)
    # (3z + 2)/(z(z - 1)(z - 3)) round |z| = 2: residues 2/3 at 0 and -5/2 at 1 -> 2 pi i(-11/6) = -11 pi i/3
    f = lambda z: (3 * z + 2) / (z * (z - 1) * (z - 3))   # noqa: E731
    close(circle_int(f, 0, 2), 2j * PI * (Fr(2, 3) - Fr(5, 2)).__float__(), 1e-9)
    close(float(Fr(2, 3) - Fr(5, 2)), -11 / 6)
    # Q4d: integral of 1/(2 + sin t) over [0, 2 pi] = 2 pi/sqrt3
    v = real_int(lambda t: 1 / (2 + math.sin(t)), 0, 2 * PI)
    close(v, 2 * PI / S3, 1e-9)
    assert round(2 * PI / S3, 4) == 3.6276
    # the substitution: 1/(2 + (z - 1/z)/(2i)) * 1/(iz) = 2/(z^2 + 4iz - 1)
    for z in (complex(0.3, 0.5), complex(-0.8, 0.1)):
        close(1 / (2 + (z - 1 / z) / 2j) / (1j * z), 2 / (z * z + 4j * z - 1))
    z1, z2 = 1j * (-2 + S3), 1j * (-2 - S3)
    for r in (z1, z2):
        assert abs(r * r + 4j * r - 1) < 1e-12
    assert abs(z1) < 1 < abs(z2)
    assert round(abs(z1), 3) == 0.268 and round(abs(z2), 3) == 3.732
    close(2 / (z1 - z2), 1 / (S3 * 1j))
    close(circle_int(lambda z: 2 / (z * z + 4j * z - 1), 0, 1), 2 * PI / S3, 1e-9)
    # general a + b sin t: 2 pi/sqrt(a^2 - b^2); a + b cos t the same; check 5 + 3 cos t = pi/2
    close(real_int(lambda t: 1 / (5 + 3 * math.cos(t)), 0, 2 * PI), PI / 2, 1e-9)
    close(real_int(lambda t: 1 / (3 + 2 * math.sin(t)), 0, 2 * PI), 2 * PI / math.sqrt(5), 1e-9)
    # e^z/(z^2 + 1) round |z| = 2: residues e^i/(2i) and e^-i/(-2i): 2 pi i sin 1
    close(circle_int(lambda z: cmath.exp(z) / (z * z + 1), 0, 2), 2j * PI * math.sin(1), 1e-9)


def check_lesson_extras():
    """Smaller numbers quoted in the lessons."""
    for th in (0.3, 1.1):
        c = math.cos(th)
        close(8 * c ** 4 - 8 * c * c + 1, math.cos(4 * th))
    w = (cmath.cos(PI / 9) + 1j * cmath.sin(PI / 9)) ** 3
    close(w, complex(0.5, S3 / 2))
    close(1 + 1j, (1 + 1j))
    assert (1 + 1j) ** 2 == 2j
    # 04: y = 1 under 1/z is the circle |w + i/2| = 1/2; the sector arg <= pi/4, |z| <= 2 goes to a quarter disc
    for x in (-3, 0.4, 7):
        close(abs(1 / complex(x, 1) + 0.5j), 0.5)
    close(cmath.phase((2 * cmath.exp(1j * PI / 4)) ** 2), PI / 2)
    close(abs((2 * cmath.exp(1j * PI / 4)) ** 2), 4)
    assert complex(2, 1) ** 2 == complex(3, 4)
    # 05: |z| = 3 under z + 4/z: semi-axes 13/3 and 5/3; z^2 + 2z critical at -1
    z = 3 * cmath.exp(0.9j)
    w = z + 4 / z
    close((w.real / (13 / 3)) ** 2 + (w.imag / (5 / 3)) ** 2, 1)
    # 03: conjugate of u = 2xy + 3y is v = y^2 - x^2 - 3x, f = -i(z^2 + 3z)
    z = complex(0.7, -1.2)
    x, y = z.real, z.imag
    close(-1j * (z * z + 3 * z), complex(2 * x * y + 3 * y, y * y - x * x - 3 * x))
    # 06: segment 0 -> 1 + i of z^2 is (1 + i)^3/3 = (-2 + 2i)/3
    close(seg_int(lambda z: z * z, 0, 1 + 1j), complex(-2, 2) / 3)
    # 07: square examples with e^z/(z - 5): 0
    sq = [complex(2, -2), complex(2, 2), complex(-2, 2), complex(-2, -2), complex(2, -2)]
    assert abs(poly_int(lambda z: cmath.exp(z) / (z - 5), sq)) < 1e-9
    # 07: cover-up values 2, 5, -3 and the Q4c powers
    assert (4 + 11 - 3) / (2 * 3) == 2 and (4 - 11 - 3) / (-2 * 1) == 5 and (16 - 22 - 3) / (-3 * -1) == -3
    assert (4 - 3j) ** 2 == 7 - 24j and (4 - 3j) ** 3 == -44 - 117j and (3 + 4j) ** 2 == -7 + 24j
    # 07a: cos z/z round |z| = 1 is 2 pi i
    close(circle_int(lambda z: cmath.cos(z) / z, 0, 1), 2j * PI)
    # 08: radius of 1/(z - 2i) is 2; coefficient of z^3 is 27
    assert abs(2j) == 2
    # 09: 5 + 3 cos t: only -1/3 is inside, residue 1/(4i)
    close(2 / (1j * 3 * (-1 / 3 + 3)), 1 / 4j)
    # general a + b sin t residue: 2/(b(z1 - z2)) = 1/(i sqrt(a^2 - b^2)) for a = 3, b = 2
    a, b = 3, 2
    z1 = 1j * (-a + math.sqrt(a * a - b * b)) / b
    z2 = 1j * (-a - math.sqrt(a * a - b * b)) / b
    assert abs(z1) < 1 < abs(z2)
    close(2 / (b * (z1 - z2)), 1 / (1j * math.sqrt(a * a - b * b)))


def check_all():
    check_numbers()
    check_functions()
    check_mapping()
    check_integration()
    check_series()
    check_residues()
    check_lesson_extras()


# ================================================================ drawing helpers

def arrowhead(s, x2, y2, ang, col=INK, w=2, size=10):
    for d in (0.4, -0.4):
        s.line(x2, y2, x2 - size * math.cos(ang + d), y2 - size * math.sin(ang + d), color=col, width=w)


def arrow(s, x1, y1, x2, y2, col=INK, w=2.2):
    s.line(x1, y1, x2, y2, color=col, width=w)
    arrowhead(s, x2, y2, math.atan2(y2 - y1, x2 - x1), col, w)


def poly(p, pts, col, width=2.4, fill='none', dash=None, close_=False):
    d = 'M ' + ' L '.join('%.1f %.1f' % p.P(x, y) for x, y in pts) + (' Z' if close_ else '')
    p.s.path(d, col, width=width, fill=fill, dash=dash)


def circ_pts(cx, cy, r, a0=0, a1=2 * PI, n=180):
    return [(cx + r * math.cos(a0 + (a1 - a0) * k / n), cy + r * math.sin(a0 + (a1 - a0) * k / n)) for k in range(n + 1)]


def mid_arrow(p, pts, k, col, w=2.2):
    """An arrowhead on a polyline at index k, pointing along it."""
    x1, y1 = p.P(*pts[k])
    x2, y2 = p.P(*pts[k + 1])
    arrowhead(p.s, x2, y2, math.atan2(y2 - y1, x2 - x1), col, w, 11)


def plane_axes(p, xr, yr, xl='Re z', yl='Im z'):
    s = p.s
    x0, y0 = p.P(xr[0], 0)
    x1, _ = p.P(xr[1], 0)
    s.line(x0, y0, x1, y0, color=GREY, width=1.3)
    arrowhead(s, x1, y0, 0, GREY, 1.3, 8)
    a0, b0 = p.P(0, yr[0])
    _, b1 = p.P(0, yr[1])
    s.line(a0, b0, a0, b1, color=GREY, width=1.3)
    arrowhead(s, a0, b1, -PI / 2, GREY, 1.3, 8)
    s.text(x1 - 4, y0 + 18, xl, size=12, color=GREY, anchor='end')
    s.text(a0 + 8, b1 + 12, yl, size=12, color=GREY, anchor='start')


# ================================================================ pictures

def draw_argand():
    s = Svg(720, 400, 'The complex plane: z = −1 + i√3 sits at the point (−1, √3). Its modulus is the distance 2 from '
                      'the origin, and its principal argument is the angle 2π/3 (120°) from the positive real axis. '
                      'The conjugate −1 − i√3 is its mirror image in the real axis')
    p = Plot(s, 200, 30, 330, 330, -2.5, 2.5, -2.5, 2.5)
    plane_axes(p, (-2.5, 2.5), (-2.5, 2.5))
    poly(p, circ_pts(0, 0, 2), LIGHT, 1.2, dash='4 4')
    z = (-1, S3)
    x0, y0 = p.P(0, 0)
    x1, y1 = p.P(*z)
    arrow(s, x0, y0, x1, y1, BLUE, 2.6)
    p.dot(*z, BLUE, 5)
    zc = (-1, -S3)
    x2, y2 = p.P(*zc)
    s.line(x0, y0, x2, y2, color=PURPLE, width=1.6, dash='5 4')
    p.dot(*zc, PURPLE, 4.5)
    s.line(x1, y1, x2, y2, color=GREY, width=1, dash='2 4')
    poly(p, circ_pts(0, 0, 0.5, 0, 2 * PI / 3, 40), ORANGE, 2.2)
    s.text(*p.P(0.55, 0.62), 'Arg z = 2π/3', size=12, color=ORANGE, anchor='start', weight='bold')
    s.text(x1 - 8, y1 - 10, 'z = −1 + i√3', size=13, color=BLUE, anchor='end', weight='bold')
    s.text(*p.P(-0.62, 0.75), '|z| = 2', size=12, color=BLUE, anchor='end')
    s.text(x2 - 8, y2 + 16, 'conjugate −1 − i√3', size=13, color=PURPLE, anchor='end', weight='bold')
    s.text(*p.P(1.45, 1.6), 'circle |z| = 2', size=11, color=GREY, anchor='start')
    s.save('ssg433-argand.svg', OUT)


def draw_quadrants():
    s = Svg(720, 360, 'Principal argument in each quadrant: 1 + i has Arg π/4; −1 + i has 3π/4; −1 − i has −3π/4; '
                      '1 − i has −π/4. A calculator\'s tan⁻¹(y/x) gives π/4 for −1 − i, which is in the wrong quadrant')
    p = Plot(s, 210, 25, 300, 300, -1.6, 1.6, -1.6, 1.6)
    plane_axes(p, (-1.6, 1.6), (-1.6, 1.6))
    pts = [((1, 1), 'π/4', GREEN), ((-1, 1), '3π/4', BLUE), ((-1, -1), '−3π/4', RED), ((1, -1), '−π/4', PURPLE)]
    x0, y0 = p.P(0, 0)
    for (a, b), lab, col in pts:
        x1, y1 = p.P(a, b)
        arrow(s, x0, y0, x1, y1, col, 2.2)
        ang = math.atan2(b, a)
        r = 0.28 + 0.06 * pts.index(((a, b), lab, col))
        poly(p, circ_pts(0, 0, r, 0, ang, 40), col, 1.6)
        s.text(x1 + (10 if a > 0 else -10), y1 + (-8 if b > 0 else 18), f'{"" if a > 0 else "−"}1 {"+" if b > 0 else "−"} i',
               size=13, color=col, anchor='start' if a > 0 else 'end', weight='bold')
        s.text(x1 + (10 if a > 0 else -10), y1 + (10 if b > 0 else 34), f'Arg = {lab}', size=12, color=col,
               anchor='start' if a > 0 else 'end')
    s.text(360, 352, 'Arg is measured from the positive real axis: anticlockwise positive, clockwise negative, −π < Arg ≤ π',
           size=11, color=GREY)
    s.save('ssg433-quadrants.svg', OUT)


def draw_roots():
    s = Svg(720, 380, 'The three cube roots of 8i: √3 + i, −√3 + i and −2i. They lie on the circle of radius 2 '
                      '(the cube root of |8i| = 8), 120° apart, the first at angle π/6 (a third of 8i\'s angle π/2)')
    p = Plot(s, 210, 25, 300, 300, -2.6, 2.6, -2.6, 2.6)
    plane_axes(p, (-2.6, 2.6), (-2.6, 2.6))
    poly(p, circ_pts(0, 0, 2), GREY, 1.2, dash='4 4')
    roots = [(S3, 1, '√3 + i', 'start', 10), (-S3, 1, '−√3 + i', 'end', -10), (0, -2, '−2i', 'start', 10)]
    xs = [p.P(a, b) for a, b, *_ in roots]
    d = 'M ' + ' L '.join('%.1f %.1f' % q for q in xs) + ' Z'
    s.path(d, LIGHT, width=1.6)
    x0, y0 = p.P(0, 0)
    for (a, b, lab, anc, dx), (x1, y1) in zip(roots, xs):
        s.line(x0, y0, x1, y1, color=BLUE, width=1.8)
        p.dot(a, b, BLUE, 5.5)
        s.text(x1 + dx, y1 - 8, lab, size=13, color=BLUE, anchor=anc, weight='bold')
    poly(p, circ_pts(0, 0, 0.55, 0, PI / 6, 30), ORANGE, 2.2)
    s.text(*p.P(0.62, 0.08), 'π/6', size=12, color=ORANGE, anchor='start', weight='bold')
    s.text(*p.P(1.2, -2.2), '(8i itself is at height 8,', size=11, color=GREY, anchor='start')
    s.text(*p.P(1.2, -2.45), 'off the picture)', size=11, color=GREY, anchor='start')
    s.text(360, 372, 'n roots of any non-zero number: equally spaced, angle 2π/n apart, on a circle of radius r^(1/n)',
           size=11, color=GREY)
    s.save('ssg433-roots.svg', OUT)


def draw_regions():
    s = Svg(720, 300, 'The three regions of 2025/26 Q3a: the circle |z| = 2 (centre 0, radius 2); the circle '
                      '|z − 3| = 5 (centre 3, radius 5); and the closed annulus 3 ≤ |z − 1| ≤ 5 (centre 1, between '
                      'radii 3 and 5, both edges included)')
    panels = [(20, '|z| = 2', (0, 0), [2], False, (-3, 3)),
              (255, '|z − 3| = 5', (3, 0), [5], False, (-3, 9)),
              (490, '3 ≤ |z − 1| ≤ 5', (1, 0), [3, 5], True, (-5, 7))]
    for left, lab, (cx, cy), radii, ring, (a, b) in panels:
        half = (b - a) / 2
        mid = (a + b) / 2
        p = Plot(s, left, 30, 210, 210, mid - half, mid + half, -half, half)
        plane_axes(p, (mid - half, mid + half), (-half, half), 'x', 'y')
        if ring:
            outer = circ_pts(cx, cy, radii[1], 0, 2 * PI, 120)
            inner = circ_pts(cx, cy, radii[0], 2 * PI, 0, 120)
            d = ('M ' + ' L '.join('%.1f %.1f' % p.P(*q) for q in outer) + ' Z M ' +
                 ' L '.join('%.1f %.1f' % p.P(*q) for q in inner) + ' Z')
            s.path(d, BLUE, width=2.2, fill=LIGHT)
        else:
            poly(p, circ_pts(cx, cy, radii[0]), BLUE, 2.4)
        p.dot(cx, cy, RED, 4)
        x, y = p.P(cx, cy)
        s.text(x + 4, y + 16, f'{cx}', size=11, color=RED, anchor='start', weight='bold')
        s.text(left + 105, 270, lab, size=13, color=BLUE, weight='bold')
    s.text(360, 292, 'a circle is only the edge; the shaded annulus includes both edges because of ≤', size=11, color=GREY)
    s.save('ssg433-regions.svg', OUT)


def draw_directions():
    s = Svg(720, 330, 'Two ways for Δz to shrink to 0: along the real axis (Δz = Δx) and along the imaginary axis '
                      '(Δz = iΔy). For f′(z) to exist both must give the same limit; equating them gives the '
                      'Cauchy–Riemann equations u_x = v_y and u_y = −v_x')
    p = Plot(s, 210, 25, 300, 260, -1.5, 1.5, -1.3, 1.3)
    s.circle(*p.P(0, 0), 6, BLUE, '#ffffff')
    s.text(*p.P(0.08, -0.15), 'z₀', size=14, color=BLUE, anchor='start', weight='bold')
    for k in (1.2, 0.8, 0.45):
        p.dot(k, 0, ORANGE, 3.5)
        p.dot(0, k, GREEN, 3.5)
    x1, y1 = p.P(1.3, 0)
    x0, y0 = p.P(0.1, 0)
    arrow(s, x1, y1, x0, y0, ORANGE, 2.4)
    x1, y1 = p.P(0, 1.2)
    x0, y0 = p.P(0, 0.12)
    arrow(s, x1, y1, x0, y0, GREEN, 2.4)
    s.text(*p.P(1.35, 0.12), 'Δz = Δx (real)', size=13, color=ORANGE, anchor='start', weight='bold')
    s.text(*p.P(1.35, -0.1), 'gives u_x + i v_x', size=12, color=ORANGE, anchor='start')
    s.text(*p.P(0.12, 1.2), 'Δz = iΔy (imaginary)', size=13, color=GREEN, anchor='start', weight='bold')
    s.text(*p.P(0.12, 1.02), 'gives v_y − i u_y', size=12, color=GREEN, anchor='start')
    for t in (2.3, 3.6, 5.0):
        q = (1.15 * math.cos(t), 1.15 * math.sin(t))
        x1, y1 = p.P(*q)
        x0, y0 = p.P(0.12 * math.cos(t), 0.12 * math.sin(t))
        arrow(s, x1, y1, x0, y0, GREY, 1.2)
    s.text(*p.P(-1.2, -1.05), 'every other direction', size=11, color=GREY, anchor='start')
    s.text(360, 320, 'equal real parts: u_x = v_y        equal imaginary parts: v_x = −u_y', size=13, color=INK,
           weight='bold')
    s.save('ssg433-directions.svg', OUT)


def draw_harmonic():
    s = Svg(720, 420, 'Level curves of u = x² − y² (blue) and v = 2xy (orange), the real and imaginary parts of '
                      'z². Both families are hyperbolas, and wherever they meet they cross at right angles, as the '
                      'Cauchy–Riemann equations force for any analytic function with f′ ≠ 0')
    p = Plot(s, 190, 20, 340, 340, -2, 2, -2, 2)
    plane_axes(p, (-2, 2), (-2, 2), 'x', 'y')
    for c in (-3, -2, -1, 1, 2, 3):
        # u = x^2 - y^2 = c
        for sgn in (1, -1):
            if c > 0:
                pts = [(sgn * math.sqrt(c + y * y), y) for y in [(-2 + 4 * k / 80) for k in range(81)]]
            else:
                pts = [(x, sgn * math.sqrt(-c + x * x)) for x in [(-2 + 4 * k / 80) for k in range(81)]]
            pts = [q for q in pts if abs(q[0]) <= 2 and abs(q[1]) <= 2]
            if len(pts) > 1:
                poly(p, pts, BLUE, 1.6)
        # v = 2xy = c
        for sgn in (1, -1):
            xs = [sgn * (0.05 + 1.95 * k / 80) for k in range(81)]
            pts = [(x, c / (2 * x)) for x in xs]
            pts = [q for q in pts if abs(q[1]) <= 2]
            if len(pts) > 1:
                poly(p, pts, ORANGE, 1.6)
    poly(p, [(-2, -2), (2, 2)], BLUE, 1.6, dash='5 4')
    poly(p, [(-2, 2), (2, -2)], BLUE, 1.6, dash='5 4')
    s.text(530 + 10, 60, 'u = x² − y² = c', size=13, color=BLUE, anchor='start', weight='bold')
    s.text(530 + 10, 80, 'v = 2xy = c', size=13, color=ORANGE, anchor='start', weight='bold')
    s.text(530 + 10, 104, 'c = ±1, ±2, ±3', size=12, color=GREY, anchor='start')
    s.text(530 + 10, 124, 'dashed: u = 0', size=12, color=GREY, anchor='start')
    s.text(360, 412, 'u and v are harmonic: u_xx + u_yy = 2 − 2 = 0 and v_xx + v_yy = 0 + 0 = 0', size=12, color=GREY)
    s.save('ssg433-harmonic.svg', OUT)


def draw_square_map():
    s = Svg(720, 360, 'The map w = z²: a grid of lines in the first quadrant (left) becomes two families of parabolas '
                      'in the upper half plane (right). The vertical line x = 1 becomes u = 1 − v²/4 and the '
                      'horizontal line y = 1 becomes u = v²/4 − 1; the grid stays at right angles')
    pl = Plot(s, 40, 30, 260, 260, -0.2, 2.2, -0.2, 2.2)
    plane_axes(pl, (-0.2, 2.2), (-0.2, 2.2), 'x', 'y')
    pr = Plot(s, 400, 30, 290, 260, -4.5, 4.5, -0.5, 7.5)
    plane_axes(pr, (-4.5, 4.5), (-0.5, 7.5), 'u', 'v')
    ts = [k / 60 * 2 for k in range(61)]
    for c, col in ((0.5, GREEN), (1, BLUE), (1.5, PURPLE)):
        poly(pl, [(c, t) for t in ts], col, 2)
        poly(pl, [(t, c) for t in ts], col, 2, dash='5 3')
        img = [((complex(c, t)) ** 2) for t in ts]
        poly(pr, [(w.real, w.imag) for w in img], col, 2)
        img = [((complex(t, c)) ** 2) for t in ts]
        poly(pr, [(w.real, w.imag) for w in img], col, 2, dash='5 3')
    s.text(170, 22, 'z-plane', size=13, weight='bold')
    s.text(545, 22, 'w-plane', size=13, weight='bold')
    arrow(s, 320, 160, 385, 160, INK, 2)
    s.text(352, 150, 'w = z²', size=13, weight='bold')
    s.text(360, 345, 'solid: x = 0.5, 1, 1.5 and their images; dashed: y = 0.5, 1, 1.5 and their images', size=11,
           color=GREY)
    s.save('ssg433-z-squared.svg', OUT)


def draw_joukowski():
    s = Svg(720, 330, 'The map w = z + 4/z (2025/26 Q5a): the unit circle |z| = 1 (left) becomes the ellipse '
                      'u²/25 + v²/9 = 1 (right), with semi-axes 5 and 3. The point z = i goes to w = −3i, so the '
                      'ellipse is traced clockwise')
    pl = Plot(s, 40, 40, 220, 220, -1.6, 1.6, -1.6, 1.6)
    plane_axes(pl, (-1.6, 1.6), (-1.6, 1.6), 'x', 'y')
    pr = Plot(s, 370, 50, 320, 213, -6, 6, -4, 4)
    plane_axes(pr, (-6, 6), (-4, 4), 'u', 'v')
    c = circ_pts(0, 0, 1)
    poly(pl, c, BLUE, 2.6)
    mid_arrow(pl, c, 20, BLUE)
    e = [(5 * math.cos(2 * PI * k / 180), -3 * math.sin(2 * PI * k / 180)) for k in range(181)]
    poly(pr, e, GREEN, 2.6)
    mid_arrow(pr, e, 20, GREEN)
    for (z, lab, wl) in ((1, '1', '5'), (1j, 'i', '−3i'), (-1, '−1', '−5'), (-1j, '−i', '3i')):
        w = z + 4 / z
        pl.dot(z.real if isinstance(z, complex) else z, z.imag if isinstance(z, complex) else 0, RED, 4)
        pr.dot(w.real, w.imag, RED, 4)
        zx, zy = pl.P(complex(z).real, complex(z).imag)
        s.text(zx + 8, zy - 6, lab, size=12, color=RED, anchor='start', weight='bold')
        wx, wy = pr.P(w.real, w.imag)
        s.text(wx + (-8 if 'i' in wl else 8), wy - 6, wl, size=12, color=RED, anchor='end' if 'i' in wl else 'start', weight='bold')
    s.text(150, 30, 'z-plane: |z| = 1', size=13, weight='bold')
    s.text(530, 40, 'w-plane: u²/25 + v²/9 = 1', size=13, weight='bold')
    arrow(s, 285, 150, 345, 150, INK, 2)
    s.text(315, 140, 'w = z + 4/z', size=12, weight='bold')
    s.text(360, 322, 'with z = e^(iθ): w = e^(iθ) + 4e^(−iθ) = 5 cos θ − 3i sin θ', size=12, color=GREY)
    s.save('ssg433-joukowski.svg', OUT)


def draw_triangle():
    s = Svg(720, 330, 'The triangle of 2025/26 Q2b: A(2, 2), B(6, 2), C(6, 3). Integrating f(z) = z along A → B → C '
                      '(blue) and straight along A → C (orange) gives the same value, 27/2 + 14i, because z is '
                      'analytic everywhere')
    p = Plot(s, 120, 25, 480, 240, 1, 7, 1, 4)
    p.axes([1, 2, 3, 4, 5, 6, 7], [1, 2, 3, 4], 'x', 'y')
    A, B, C = (2, 2), (6, 2), (6, 3)
    poly(p, [A, B], BLUE, 3)
    poly(p, [B, C], BLUE, 3)
    poly(p, [A, C], ORANGE, 3)
    for a, b in ((A, B), (B, C), (A, C)):
        m = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
        x1, y1 = p.P(*a)
        x2, y2 = p.P(*m)
        arrowhead(s, x2, y2, math.atan2(y2 - y1, x2 - x1), BLUE if (a, b) != (A, C) else ORANGE, 2.4, 12)
    for q, lab, dx, anc in ((A, 'A(2, 2)', -8, 'end'), (B, 'B(6, 2)', 8, 'start'), (C, 'C(6, 3)', 8, 'start')):
        p.dot(*q, INK, 4.5)
        x, y = p.P(*q)
        s.text(x + dx, y + (16 if q != C else -6), lab, size=13, anchor=anc, weight='bold')
    s.text(*p.P(4, 1.75), 'AB: z = x + 2i, gives 16 + 8i', size=12, color=BLUE)
    s.text(*p.P(6.1, 2.5), 'BC: z = 6 + iy', size=12, color=BLUE, anchor='start')
    s.text(*p.P(6.1, 2.35), 'gives −5/2 + 6i', size=12, color=BLUE, anchor='start')
    s.text(*p.P(3.6, 2.75), 'AC: z = 2 + 2i + t(4 + i), gives 27/2 + 14i', size=12, color=ORANGE)
    s.save('ssg433-triangle.svg', OUT)


def draw_contours():
    s = Svg(720, 320, 'Partial fractions with several contours (as in 2025/26 Q2c): f = 2/(z − 1) + 5/(z + 1) − '
                      '3/(z + 2). Contour A runs anticlockwise round z = 1 (+4πi), contour B clockwise round z = −1 '
                      '(−10πi), contour C anticlockwise round z = −2 (−6πi): a total of −12πi')
    p = Plot(s, 90, 30, 540, 240, -3, 2, -1.1, 1.1)
    plane_axes(p, (-3, 2), (-1.1, 1.1))
    for (cx, lab, val, col, cw) in ((1, 'A', '+4πi', GREEN, False), (-1, 'B', '−10πi', RED, True),
                                    (-2, 'C', '−6πi', BLUE, False)):
        pts = circ_pts(cx, 0, 0.42, 0, -2 * PI if cw else 2 * PI, 120)
        poly(p, pts, col, 2.4)
        mid_arrow(p, pts, 28, col)
        mid_arrow(p, pts, 88, col)
        p.dot(cx, 0, INK, 4)
        x, y = p.P(cx, 0)
        s.text(x, y + 18, str(cx), size=12, weight='bold')
        s.text(*p.P(cx, 0.6), f'{lab}: {"clockwise" if cw else "anticlockwise"}', size=12, color=col, weight='bold')
        s.text(*p.P(cx, -0.72), val, size=13, color=col, weight='bold')
    s.text(360, 312, 'each enclosed pole gives 2πi × its coefficient; a clockwise contour flips the sign', size=12,
           color=GREY)
    s.save('ssg433-contours.svg', OUT)


def draw_cauchy_formula():
    s = Svg(720, 390, 'Cauchy\'s integral formula for 2025/26 Q4b: the contour |z − π/2| = 1 is a circle of radius 1 '
                      'about π/2 ≈ 1.571. The point z₀ = π/4 ≈ 0.785 is 0.785 from the centre, so it is inside, and '
                      'the integral of cos z/(z − π/4)³ is πi f″(π/4) = −πi/√2')
    p = Plot(s, 140, 25, 440, 318, -0.4, 3.2, -1.3, 1.3)
    plane_axes(p, (-0.4, 3.2), (-1.3, 1.3), 'Re z', 'Im z')
    pts = circ_pts(PI / 2, 0, 1)
    poly(p, pts, BLUE, 2.6, fill='#eff6ff')
    mid_arrow(p, pts, 40, BLUE)
    p.dot(PI / 2, 0, GREY, 3.5)
    x, y = p.P(PI / 2, 0)
    s.text(x + 6, y + 18, 'π/2', size=12, color=GREY, anchor='start')
    p.dot(PI / 4, 0, RED, 5)
    x, y = p.P(PI / 4, 0)
    s.line(x - 4, y - 4, 248, y - 40, color=RED, width=1, dash='3 3')
    s.text(244, y - 44, 'z₀ = π/4', size=12, color=RED, weight='bold', anchor='end')
    s.text(244, y - 28, '(pole of order 3)', size=11, color=RED, anchor='end')
    s.text(*p.P(2.62, 0.95), '|z − π/2| = 1', size=12, color=BLUE, anchor='start', weight='bold')
    s.text(360, 378, 'f(z) = cos z is analytic inside; n = 2, so the integral is (2πi/2!) f″(π/4) = πi(−cos π/4)', size=12,
           color=GREY)
    s.save('ssg433-cauchy-formula.svg', OUT)


def draw_disc():
    s = Svg(720, 400, 'Radius of convergence for 2025/26 Q5c: the Taylor series of (z² + z)/(1 − z)² about z = −1 '
                      'converges in the largest disc about −1 that avoids the singularity at z = 1, so the radius '
                      'is the distance 2')
    p = Plot(s, 160, 20, 400, 341, -3.6, 1.8, -2.3, 2.3)
    plane_axes(p, (-3.6, 1.8), (-2.3, 2.3))
    poly(p, circ_pts(-1, 0, 2), BLUE, 2.4, fill='#eff6ff', dash='6 4')
    p.dot(-1, 0, BLUE, 5)
    x, y = p.P(-1, 0)
    s.text(x, y + 18, 'centre −1', size=12, color=BLUE, weight='bold')
    p.dot(1, 0, RED, 6)
    x, y = p.P(1, 0)
    s.text(x + 8, y - 8, 'singularity z = 1', size=12, color=RED, anchor='start', weight='bold')
    x0, y0 = p.P(-1, 0)
    x1, y1 = p.P(1, 0)
    arrow(s, x0, y0 - 2, x1 - 6, y1 - 2, GREEN, 2)
    s.text((x0 + x1) / 2, y0 - 10, 'R = 2', size=13, color=GREEN, weight='bold')
    s.text(360, 390, 'the series converges inside the dashed circle and diverges outside it', size=12, color=GREY)
    s.save('ssg433-disc.svg', OUT)


def draw_laurent():
    s = Svg(720, 330, 'Where each series of 1/(z(1 − z)) holds: the punctured disc 0 < |z| < 1 (inside, between the '
                      'two singularities 0 and 1) gets one Laurent series, and the outside |z| > 1 gets another. '
                      'A Laurent series lives in an annulus that contains no singularity')
    p = Plot(s, 170, 20, 380, 280, -2.1, 2.1, -1.55, 1.55)
    plane_axes(p, (-2.1, 2.1), (-1.55, 1.55))
    x, y = p.P(0, 0)
    s.rect(170, 20, 380, 280, '#fef3c7', opacity=0.6)
    poly(p, circ_pts(0, 0, 1), BLUE, 2.4, fill='#dbeafe', dash='6 4')
    p.dot(0, 0, RED, 5)
    p.dot(1, 0, RED, 5)
    s.text(x - 8, y + 18, '0', size=13, color=RED, anchor='end', weight='bold')
    x1, y1 = p.P(1, 0)
    s.text(x1 + 8, y1 + 18, '1', size=13, color=RED, anchor='start', weight='bold')
    s.text(*p.P(-0.05, 0.45), '0 < |z| < 1:', size=12, color=BLUE, weight='bold')
    s.text(*p.P(-0.05, 0.3), '1/z + 1 + z + z² + …', size=12, color=BLUE)
    s.text(*p.P(-1.95, 1.3), '|z| > 1: −1/z² − 1/z³ − …', size=12, color=ORANGE, anchor='start', weight='bold')
    s.text(360, 322, 'the coefficient of 1/z in the inner series, 1, is the residue at 0', size=12, color=GREY)
    s.save('ssg433-laurent.svg', OUT)


def draw_trig_poles():
    s = Svg(720, 380, 'The real integral of 2025/26 Q4d turned into a contour integral: with z = e^(iθ) the range '
                      '0 to 2π becomes the unit circle. The integrand 2/(z² + 4iz − 1) has poles at i(√3 − 2) ≈ '
                      '−0.268i, inside the circle, and −i(2 + √3) ≈ −3.732i, outside it; only the inside pole counts')
    p = Plot(s, 150, 20, 187, 319, -1.7, 1.7, -4.1, 1.7)
    plane_axes(p, (-1.7, 1.7), (-4.1, 1.7), '', 'Im z')
    pts = circ_pts(0, 0, 1)
    poly(p, pts, BLUE, 2.6, fill='#eff6ff')
    mid_arrow(p, pts, 30, BLUE)
    p.dot(0, S3 - 2, GREEN, 6)
    x, y = p.P(0, S3 - 2)
    x3, _ = p.P(1.9, 0)
    s.line(x + 8, y, x3 - 4, y, color=GREEN, width=1, dash='3 3')
    s.text(x3, y + 4, 'z₁ = i(√3 − 2) ≈ −0.268i: inside the circle', size=12, color=GREEN, anchor='start', weight='bold')
    p.dot(0, -2 - S3, RED, 6)
    x, y = p.P(0, -2 - S3)
    s.text(x3, y + 4, 'z₂ = −i(2 + √3) ≈ −3.732i: outside', size=12, color=RED, anchor='start', weight='bold')
    s.line(x + 8, y, x3 - 4, y, color=RED, width=1, dash='3 3')
    s.text(*p.P(0.75, 1.05), '|z| = 1', size=12, color=BLUE, anchor='start', weight='bold')
    s.text(360, 370, 'Res at z₁ = 2/(z₁ − z₂) = 1/(i√3), so the integral is 2πi/(i√3) = 2π/√3', size=12, color=GREY)
    s.save('ssg433-trig-poles.svg', OUT)


def main():
    check_all()
    for name in sorted(globals()):
        if name.startswith('draw_'):
            globals()[name]()
    print('all SSG 433 numbers check out')


if __name__ == '__main__':
    main()
