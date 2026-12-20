"""Draw the pictures for the SSG 431 tensor lessons, and check every number and identity in them.

    python3 scripts/diagrams/continuum_ssg431.py      # run from the vault root

The lessons are continuum-mechanics/02a (index notation by hand), 02b (dyads and decompositions), 02c (invariants,
eigenvalues and orthogonal tensors), 02d (differentiating tensor functions), 02e (field identities) and 04a
(kinematics and strain by hand), plus continuum-mechanics/ssg-431-question-bank. The checks run the epsilon-delta
identities over every index, multiply out the worked tensors, verify every eigenpair, test each derivative of an
invariant against a finite difference, test each field identity at a point by finite differences, and invert the
motions. Output: continuum-mechanics/images/ssg431-*.svg. Uses only the standard library.
"""
import itertools
import math
import os
import random
import sys
from fractions import Fraction as Fr

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from svgkit import INK, Svg  # noqa: E402
from systems_simulation import Plot  # noqa: E402

OUT = os.path.join('continuum-mechanics', 'images')
BLUE, ORANGE, GREEN, PURPLE, RED, GREY = '#2563eb', '#f59e0b', '#059669', '#7c3aed', '#dc2626', '#6b7280'
Svg.subscripts = False
R3 = range(3)
S3 = math.sqrt(3)


def close(a, b, tol=1e-9):
    return abs(a - b) <= tol * max(1, abs(b))


# ================================================================ small tensor algebra (lists of lists)

def eps(i, j, k):
    return (i - j) * (j - k) * (k - i) // 2


def delta(i, j):
    return 1 if i == j else 0


def mat(f):
    return [[f(i, j) for j in R3] for i in R3]


def mul(A, B):
    return mat(lambda i, j: sum(A[i][k] * B[k][j] for k in R3))


def tr(A):
    return sum(A[i][i] for i in R3)


def T(A):
    return mat(lambda i, j: A[j][i])


def add(A, B, a=1, b=1):
    return mat(lambda i, j: a * A[i][j] + b * B[i][j])


def scal(c, A):
    return mat(lambda i, j: c * A[i][j])


def matvec(A, v):
    return [sum(A[i][k] * v[k] for k in R3) for i in R3]


def det(A):
    return sum(eps(i, j, k) * A[0][i] * A[1][j] * A[2][k] for i in R3 for j in R3 for k in R3)


def dot(a, b):
    return sum(x * y for x, y in zip(a, b))


def cross(a, b):
    return [sum(eps(i, j, k) * a[j] * b[k] for j in R3 for k in R3) for i in R3]


def outer(a, b):
    return mat(lambda i, j: a[i] * b[j])


def cofactor(A):
    return mat(lambda i, j: Fr(1, 2) * sum(eps(i, a, b) * eps(j, m, n) * A[a][m] * A[b][n]
                                          for a in R3 for b in R3 for m in R3 for n in R3))


def invariants(A):
    i1 = tr(A)
    i2 = (tr(A) ** 2 - tr(mul(A, A))) / 2
    return i1, i2, det(A)


I3 = mat(delta)


def mclose(A, B, tol=1e-9):
    return all(close(A[i][j], B[i][j], tol) for i in R3 for j in R3)


def triple(a, b, c):
    return dot(cross(a, b), c)


# ================================================================ 02a index notation

def check_index():
    for j, k, m, n in itertools.product(R3, repeat=4):
        assert sum(eps(i, j, k) * eps(i, m, n) for i in R3) == delta(j, m) * delta(k, n) - delta(j, n) * delta(k, m)
    for k, n in itertools.product(R3, repeat=2):
        assert sum(eps(i, j, k) * eps(i, j, n) for i in R3 for j in R3) == 2 * delta(k, n)
    assert sum(eps(i, j, k) ** 2 for i in R3 for j in R3 for k in R3) == 6
    assert sum(delta(i, i) for i in R3) == 3
    # e_ijk delta_jk = 0 (antisymmetric against symmetric)
    assert all(sum(eps(i, j, k) * delta(j, k) for j in R3 for k in R3) == 0 for i in R3)
    # worked: triple product of a = (1,2,0), b = (0,1,3), c = (2,0,1) is 13
    a, b, c = [1, 2, 0], [0, 1, 3], [2, 0, 1]
    assert sum(eps(i, j, k) * a[i] * b[j] * c[k] for i in R3 for j in R3 for k in R3) == 13 == triple(a, b, c)
    assert triple(b, c, a) == 13 and triple(b, a, c) == -13
    # BAC-CAB: a x (b x c) = b(a.c) - c(a.b)
    rnd = random.Random(431)
    for _ in range(20):
        a, b, c, d = ([rnd.randint(-5, 5) for _ in R3] for _ in range(4))
        assert cross(a, cross(b, c)) == [b[i] * dot(a, c) - c[i] * dot(a, b) for i in R3]
        # (a x b).(c x d) = (a.c)(b.d) - (a.d)(b.c)
        assert dot(cross(a, b), cross(c, d)) == dot(a, c) * dot(b, d) - dot(a, d) * dot(b, c)
    # worked numbers for a x (b x c) with the triple-product vectors
    a, b, c = [1, 2, 0], [0, 1, 3], [2, 0, 1]
    assert dot(a, c) == 2 and dot(a, b) == 2
    assert cross(b, c) == [1, 6, -2] and cross(a, cross(b, c)) == [-4, 2, 4]
    # Your turn: delta_ij delta_jk delta_ki = 3
    assert sum(delta(i, j) * delta(j, k) * delta(k, i) for i in R3 for j in R3 for k in R3) == 3
    # det via epsilon
    A = [[2, 1, 0], [0, 1, 0], [0, 0, 3]]
    assert det(A) == 6


# ================================================================ 02b dyads and decompositions

def check_dyads():
    # (a (x) b)(c (x) d) = (b.c) a (x) d, and the four-dyad chain of 2025/26 Q1b
    rnd = random.Random(7)
    for _ in range(10):
        a, b, c, d = ([rnd.randint(-4, 4) for _ in R3] for _ in range(4))
        assert mul(outer(a, b), outer(c, d)) == scal(dot(b, c), outer(a, d))
    e = [[delta(i, j) for j in R3] for i in R3]
    for al, be, m, n, p, q, i, j in itertools.product(R3, repeat=8):
        lhs = mul(mul(mul(outer(e[al], e[be]), outer(e[m], e[n])), outer(e[p], e[q])), outer(e[i], e[j]))
        rhs = scal(delta(be, m) * delta(n, p) * delta(q, i), outer(e[al], e[j]))
        if lhs != rhs:
            raise AssertionError('dyad chain')
    # (u (x) v) w = (v.w) u
    u, v, w = [2, 1, 0], [1, 1, 0], [1, 2, 0]
    assert matvec(outer(u, v), w) == [dot(v, w) * x for x in u] == [6, 3, 0]
    # Q2c: a (x) b and its trace
    a, b = [3, 1, -2], [1, -3, 4]
    assert outer(a, b) == [[3, -9, 12], [1, -3, 4], [-2, 6, -8]] and tr(outer(a, b)) == dot(a, b) == -8
    # transpose: u . T v = v . T^T u
    Tm = [[1, 2, 0], [4, 3, 1], [2, -1, 5]]
    assert dot(u, matvec(Tm, w)) == dot(w, matvec(T(Tm), u))
    # symmetric and skew parts of T
    sym = scal(Fr(1, 2), add(Tm, T(Tm)))
    skw = scal(Fr(1, 2), add(Tm, T(Tm), 1, -1))
    assert sym == [[1, 3, 1], [3, 3, 0], [1, 0, 5]] and skw == [[0, -1, -1], [1, 0, 1], [1, -1, 0]]
    assert add(sym, skw) == Tm
    # spherical and deviatoric parts of a symmetric tensor
    Sm = [[4, 1, 0], [1, 2, 3], [0, 3, 0]]
    sph = scal(Fr(tr(Sm), 3), I3)
    dev = add(Sm, sph, 1, -1)
    assert tr(Sm) == 6 and sph == scal(2, I3) and dev == [[2, 1, 0], [1, 0, 3], [0, 3, -2]] and tr(dev) == 0
    # vector cross (u x)_ij = eps_i alpha j u_alpha, (u x) v = u x v; Q5a u = (1, 4, -3)
    def vcross(u):
        return mat(lambda i, j: sum(eps(i, al, j) * u[al] for al in R3))
    uq = [1, 4, -3]
    assert vcross(uq) == [[0, 3, 4], [-3, 0, -1], [-4, 1, 0]]
    for _ in range(10):
        vv = [rnd.randint(-5, 5) for _ in R3]
        assert matvec(vcross(uq), vv) == cross(uq, vv)
    assert tr(vcross(uq)) == 0 and T(vcross(uq)) == scal(-1, vcross(uq))
    # axial vector of the skew part above: u_k = -1/2 eps_ijk W_ij -> (-1, -1, 1), and (u x) = W
    ax = [Fr(-1, 2) * sum(eps(i, j, k) * skw[i][j] for i in R3 for j in R3) for k in R3]
    assert ax == [-1, -1, 1] and vcross(ax) == skw
    # Your turn: (2, 0, 1)
    assert vcross([2, 0, 1]) == [[0, -1, 0], [1, 0, -2], [0, 2, 0]]
    # S : T = tr(S^T T)
    assert tr(mul(T(Sm), Tm)) == sum(Sm[i][j] * Tm[i][j] for i in R3 for j in R3)


# ================================================================ 02c invariants, eigenvalues, orthogonal tensors

Q1A = [[3 / 4, S3 / 4, 1 / 2], [S3 / 4, 1 / 4, -S3 / 2], [-1 / 2, S3 / 2, 0]]
SIG = [[57, 0, 24], [0, 50, 0], [24, 0, 43]]


def check_invariants():
    # invariants by triple products agree with the trace formulas, for any non-coplanar a, b, c
    A = SIG
    a, b, c = [1, 0, 2], [0, 1, 1], [1, 1, 0]
    abc = triple(a, b, c)
    Ta, Tb, Tc = matvec(A, a), matvec(A, b), matvec(A, c)
    i1 = (triple(Ta, b, c) + triple(a, Tb, c) + triple(a, b, Tc)) / abc
    i2 = (triple(Ta, Tb, c) + triple(a, Tb, Tc) + triple(Ta, b, Tc)) / abc
    i3 = triple(Ta, Tb, Tc) / abc
    assert (i1, i2, i3) == (150, 6875, 93750) == invariants(A)
    # Q4b eigenpairs
    for lam, n in ((75, [0.8, 0, 0.6]), (50, [0, 1, 0]), (25, [-0.6, 0, 0.8])):
        assert all(close(x, lam * y) for x, y in zip(matvec(SIG, n), n))
        assert close(lam ** 3 - 150 * lam ** 2 + 6875 * lam - 93750, 0)
    assert 75 + 50 + 25 == 150 and 75 * 50 + 50 * 25 + 25 * 75 == 6875 and 75 * 50 * 25 == 93750
    # the 2-D block for sigma_1 and sigma_3: (57 - l)(43 - l) - 24^2 = l^2 - 100 l + 1875 = (l - 75)(l - 25)
    assert 57 + 43 == 100 and 57 * 43 - 24 ** 2 == 1875 == 75 * 25
    # Cayley-Hamilton on SIG, and det from traces
    S2, S3m = mul(SIG, SIG), mul(mul(SIG, SIG), SIG)
    ch = add(add(S3m, S2, 1, -150), add(scal(6875, SIG), I3, 1, -93750))
    assert ch == [[0] * 3 for _ in R3]
    t1, t2, t3 = tr(SIG), tr(S2), tr(S3m)
    assert Fr(t1 ** 3 - 3 * t1 * t2 + 2 * t3, 6) == 93750
    # cofactor and inverse of a small tensor
    A = [[2, 1, 0], [0, 1, 0], [0, 0, 3]]
    cof = cofactor(A)
    assert cof == [[3, 0, 0], [-3, 6, 0], [0, 0, 2]]
    inv = scal(Fr(1, det(A)), T(cof))
    assert inv == [[Fr(1, 2), Fr(-1, 2), 0], [0, 1, 0], [0, 0, Fr(1, 3)]] and mul(A, inv) == I3
    # cofactor maps area: A^c (u x v) = (Au) x (Av)
    u, v = [1, 2, 0], [0, 1, 3]
    assert matvec(cof, cross(u, v)) == cross(matvec(A, u), matvec(A, v))
    assert tr(cof) == invariants(A)[1] == 11
    # Q1a: Q orthogonal and proper; QFQ^T; eigenvectors are the columns of Q
    assert mclose(mul(Q1A, T(Q1A)), I3) and close(det(Q1A), 1.0)
    F = [[1, 0, 0], [0, 2, 0], [0, 0, 3]]
    G = mul(mul(Q1A, F), T(Q1A))
    expect = [[27 / 16, -7 * S3 / 16, 3 / 8], [-7 * S3 / 16, 41 / 16, S3 / 8], [3 / 8, S3 / 8, 7 / 4]]
    assert mclose(G, expect)
    assert round(G[0][1], 4) == -0.7578 and round(G[1][2], 4) == 0.2165
    assert close(tr(G), 6) and close(det(G), 6)
    for k, lam in enumerate((1, 2, 3)):
        col = [Q1A[i][k] for i in R3]
        assert all(close(x, lam * y) for x, y in zip(matvec(G, col), col))
    # rows of Q: unit length, orthogonal
    assert close(9 / 16 + 3 / 16 + 4 / 16, 1) and close(3 * S3 / 16 + S3 / 16 - S3 / 4, 0)
    # a rotation is its own cofactor
    assert mclose(mat(lambda i, j: 0.5 * sum(eps(i, a, b) * eps(j, m, n) * Q1A[a][m] * Q1A[b][n]
                                             for a in R3 for b in R3 for m in R3 for n in R3)), Q1A)
    # Your turn: diag(2, 3, 4) has I = 9, 26, 24
    assert invariants([[2, 0, 0], [0, 3, 0], [0, 0, 4]]) == (9, 26, 24)


# ================================================================ 02d derivatives of tensor functions

def num_grad(f, S, h=1e-6):
    """Finite-difference derivative of a scalar function of a tensor: G_ij = df/dS_ij."""
    G = [[0.0] * 3 for _ in R3]
    for i, j in itertools.product(R3, repeat=2):
        Sp = [row[:] for row in S]
        Sm = [row[:] for row in S]
        Sp[i][j] += h
        Sm[i][j] -= h
        G[i][j] = (f(Sp) - f(Sm)) / (2 * h)
    return G


def inverse(A):
    d = det(A)
    return scal(1 / d, T(mat(lambda i, j: 0.5 * sum(eps(i, a, b) * eps(j, m, n) * A[a][m] * A[b][n]
                                                    for a in R3 for b in R3 for m in R3 for n in R3))))


def check_derivatives():
    rnd = random.Random(2025)
    S = [[rnd.uniform(-1, 1) + (2 if i == j else 0) for j in R3] for i in R3]   # general, not symmetric
    A = [[rnd.uniform(-1, 1) for _ in R3] for _ in R3]
    B = [[rnd.uniform(-1, 1) for _ in R3] for _ in R3]
    St = T(S)
    tol = 1e-6
    assert mclose(num_grad(tr, S), I3, tol)
    assert mclose(num_grad(lambda X: tr(mul(X, X)), S), scal(2, St), tol)
    assert mclose(num_grad(lambda X: tr(mul(mul(X, X), X)), S), scal(3, mul(St, St)), tol)
    i1, i2, i3 = invariants(S)
    assert mclose(num_grad(lambda X: invariants(X)[1], S), add(scal(i1, I3), St, 1, -1), tol)
    cof = inverse(S)
    assert mclose(num_grad(det, S), scal(i3, T(cof)), tol)                      # I3 S^-T
    ch = add(add(scal(i2, I3), scal(-i1, St)), mul(St, St))                     # I2 I - I1 S^T + (S^T)^2
    assert mclose(num_grad(det, S), ch, tol)
    assert mclose(num_grad(lambda X: math.log(det(X)), S), T(inverse(S)), tol)
    assert mclose(num_grad(lambda X: tr(mul(mul(A, X), T(B))), S), mul(T(A), B), tol)          # Ex 3.10
    assert mclose(num_grad(lambda X: tr(mul(mul(A, T(X)), T(B))), S), mul(T(B), A), tol)       # Ex 3.11 / Q3a
    # symmetric S: dI2/dS = I1 I - S, dI3/dS = I3 S^-1
    Ssym = scal(0.5, add(S, St))
    j1, j2, j3 = invariants(Ssym)
    assert mclose(num_grad(lambda X: invariants(X)[1], Ssym), add(scal(j1, I3), Ssym, 1, -1), tol)
    assert mclose(num_grad(det, Ssym), scal(j3, inverse(Ssym)), tol)
    # the Gateaux picture: f(S) = tr S^2 with S = diag(1, 2), h = I: f(alpha) = (1+a)^2 + (2+a)^2, slope 6 at 0
    f = lambda al: (1 + al) ** 2 + (2 + al) ** 2   # noqa: E731
    assert close((f(1e-6) - f(-1e-6)) / 2e-6, 6, 1e-6) and 2 * (1 + 2) == 6 and f(0) == 5
    # Gateaux of phi(x) = x . x is 2 x . h
    x, h = [1.0, 2.0, -1.0], [0.5, 0.0, 2.0]
    g = lambda al: dot([xi + al * hi for xi, hi in zip(x, h)], [xi + al * hi for xi, hi in zip(x, h)])  # noqa: E731
    assert close((g(1e-6) - g(-1e-6)) / 2e-6, 2 * dot(x, h), 1e-6) and 2 * dot(x, h) == -3.0
    # Your turn: d tr(S^3)/dS at S = diag(1, 2, 3) is 3 diag(1, 4, 9)
    D = [[1.0, 0, 0], [0, 2.0, 0], [0, 0, 3.0]]
    assert mclose(num_grad(lambda X: tr(mul(mul(X, X), X)), D), [[3, 0, 0], [0, 12, 0], [0, 0, 27]], tol)


# ================================================================ 02e field identities

def fd(f, x, l, h=1e-5):
    xp, xm = list(x), list(x)
    xp[l] += h
    xm[l] -= h
    return (f(xp) - f(xm)) / (2 * h)


def check_fields():
    phi = lambda x: x[0] * x[1] + x[2] ** 2                      # noqa: E731
    u = lambda x: [x[1] * x[2], x[0] ** 2, x[0] + x[2]]          # noqa: E731
    v = lambda x: [x[2], x[0] * x[1], x[1] ** 2]                 # noqa: E731
    p = [1.0, 2.0, -1.0]

    def grad_s(f, x):
        return [fd(f, x, l) for l in R3]

    def grad_v(f, x):          # (grad f)_ij = f_i,j
        return mat(lambda i, j: fd(lambda y: f(y)[i], x, j))

    def div_v(f, x):
        return tr(grad_v(f, x))

    def curl_v(f, x):          # (curl f)_i = eps_ijk f_k,j
        g = grad_v(f, x)
        return [sum(eps(i, j, k) * g[k][j] for j in R3 for k in R3) for i in R3]

    def vc(w):
        return mat(lambda i, j: sum(eps(i, al, j) * w[al] for al in R3))

    tol = 1e-6
    # div(phi v) = grad phi . v + phi div v
    assert close(div_v(lambda x: [phi(x) * c for c in v(x)], p), dot(grad_s(phi, p), v(p)) + phi(p) * div_v(v, p), tol)
    # grad(u . v) = (grad u)^T v + (grad v)^T u
    lhs = grad_s(lambda x: dot(u(x), v(x)), p)
    rhs = [a + b for a, b in zip(matvec(T(grad_v(u, p)), v(p)), matvec(T(grad_v(v, p)), u(p)))]
    assert all(close(a, b, tol) for a, b in zip(lhs, rhs))
    # grad(u x v) = (u x) grad v - (v x) grad u    (2025/26 Q2a)
    lhs = grad_v(lambda x: cross(u(x), v(x)), p)
    rhs = add(mul(vc(u(p)), grad_v(v, p)), mul(vc(v(p)), grad_v(u, p)), 1, -1)
    assert mclose(lhs, rhs, tol)
    # div(u x v) = v . curl u - u . curl v
    assert close(div_v(lambda x: cross(u(x), v(x)), p), dot(v(p), curl_v(u, p)) - dot(u(p), curl_v(v, p)), tol)
    # curl(phi v) = phi curl v + grad phi x v   (2025/26 Q2b)
    lhs = curl_v(lambda x: [phi(x) * c for c in v(x)], p)
    rhs = [a + b for a, b in zip([phi(p) * c for c in curl_v(v, p)], cross(grad_s(phi, p), v(p)))]
    assert all(close(a, b, tol) for a, b in zip(lhs, rhs))
    # div(u (x) v) = (grad u) v + (div v) u
    lhs = [sum(fd(lambda y: u(y)[i] * v(y)[j], p, j) for j in R3) for i in R3]
    rhs = [a + div_v(v, p) * b for a, b in zip(matvec(grad_v(u, p), v(p)), u(p))]
    assert all(close(a, b, tol) for a, b in zip(lhs, rhs))
    # div curl u = 0
    assert close(sum(fd(lambda y: curl_v(u, y)[i], p, i, 1e-3) for i in R3), 0, 1e-4)
    # worked numbers: phi = x1 x2 + x3^2 at (1, 2, -1): phi = 3, grad phi = (2, 1, -2)
    assert close(phi(p), 3) and all(close(a, b, tol) for a, b in zip(grad_s(phi, p), [2, 1, -2]))
    # v = (x3, x1 x2, x2^2): div v = x1 = 1; curl v = (2 x2 - 0, 1 - 0, x2 - 0) = (4, 1, 2) at p
    assert close(div_v(v, p), 1, tol)
    assert all(close(a, b, tol) for a, b in zip(curl_v(v, p), [4, 1, 2]))
    assert v(p) == [-1.0, 2.0, 4.0]
    assert cross([2, 1, -2], [-1, 2, 4]) == [8, -6, 5]
    assert [3 * a + b for a, b in zip([4, 1, 2], [8, -6, 5])] == [20, -3, 11]
    assert all(close(a, b, tol) for a, b in zip(curl_v(lambda x: [phi(x) * c for c in v(x)], p), [20, -3, 11]))
    assert close(dot([2, 1, -2], [-1, 2, 4]) + 3 * 1, -5)
    assert close(div_v(lambda x: [phi(x) * c for c in v(x)], p), -5, tol)


# ================================================================ 04a kinematics and strain

def check_kinematics():
    t = 0.7
    et, emt = math.exp(t), math.exp(-t)
    rnd = random.Random(6)
    for _ in range(5):
        X = [rnd.uniform(-2, 2) for _ in R3]
        x = [X[0] * et + X[2] * (et - 1), X[1] + X[2] * (et - emt), X[2]]
        Xb = [x[0] * emt - x[2] * (1 - emt), x[1] - x[2] * (et - emt), x[2]]
        assert all(close(a, b) for a, b in zip(X, Xb))
        u_mat = [(X[0] + X[2]) * (et - 1), X[2] * (et - emt), 0]
        u_sp = [(x[0] + x[2]) * (1 - emt), x[2] * (et - emt), 0]
        uu = [a - b for a, b in zip(x, X)]
        assert all(close(a, b) for a, b in zip(uu, u_mat)) and all(close(a, b) for a, b in zip(uu, u_sp))
    # F of Q6a, J = e^t
    F6 = [[et, 0, et - 1], [0, 1, et - emt], [0, 0, 1]]
    assert close(det(F6), et)
    # Q6c: chi = (3.5 + X1 + 0.5 X2, 4 + X2); F = [[1, 0.5], [0, 1]]; corners
    chi = lambda X1, X2: (3.5 + X1 + 0.5 * X2, 4 + X2)   # noqa: E731
    corners = {(1, 1): (5, 5), (-1, 1): (3, 5), (-1, -1): (2, 3), (1, -1): (4, 3)}
    for (X1, X2), xx in corners.items():
        assert chi(X1, X2) == xx
        assert (xx[0] - X1, xx[1] - X2) == (3.5 + 0.5 * X2, 4)
    # Q5b rotation: C = F^T F = I, E = 0
    a = 0.4
    Fr_ = [[math.cos(a), -math.sin(a), 0], [math.sin(a), math.cos(a), 0], [0, 0, 1]]
    assert mclose(mul(T(Fr_), Fr_), I3) and close(det(Fr_), 1)
    # simple shear gamma = 0.5: C = [[1, 0.5, 0], [0.5, 1.25, 0], [0, 0, 1]], E = [[0, 0.25, 0], [0.25, 0.125, 0], 0]
    Fs = [[1, 0.5, 0], [0, 1, 0], [0, 0, 1]]
    C = mul(T(Fs), Fs)
    assert C == [[1, 0.5, 0], [0.5, 1.25, 0], [0, 0, 1]]
    E = scal(0.5, add(C, I3, 1, -1))
    assert E == [[0, 0.25, 0], [0.25, 0.125, 0], [0, 0, 0]]
    # stretch of a fibre along e2: lambda^2 = N.C N = 1.25 -> lambda = 1.118
    assert round(math.sqrt(1.25), 3) == 1.118
    # small-strain version: eps = sym(grad u) = [[0, 0.25], [0.25, 0]]: misses the 0.125
    # polar decomposition: F = [[0, -1, 0], [2, 0, 0], [0, 0, 1]] = R U with R = 90 deg rotation, U = diag(2, 1, 1)
    Fp = [[0, -1, 0], [2, 0, 0], [0, 0, 1]]
    assert mul(T(Fp), Fp) == [[4, 0, 0], [0, 1, 0], [0, 0, 1]]
    U = [[2, 0, 0], [0, 1, 0], [0, 0, 1]]
    R = [[0, -1, 0], [1, 0, 0], [0, 0, 1]]
    assert mul(R, U) == Fp and mul(T(R), R) == I3 and det(R) == 1
    V = mul(mul(R, U), T(R))
    assert V == [[1, 0, 0], [0, 2, 0], [0, 0, 1]] and mul(V, R) == Fp
    # velocity gradient of simple shear v1 = k x2: D and W
    k = 2.0
    L = [[0, k, 0], [0, 0, 0], [0, 0, 0]]
    D = scal(0.5, add(L, T(L)))
    W = scal(0.5, add(L, T(L), 1, -1))
    assert D == [[0, 1, 0], [1, 0, 0], [0, 0, 0]] and W == [[0, 1, 0], [-1, 0, 0], [0, 0, 0]]
    # Your turn: uniform stretch x = (2 X1, X2, X3): C = diag(4, 1, 1), E = diag(1.5, 0, 0), J = 2
    Fy = [[2, 0, 0], [0, 1, 0], [0, 0, 1]]
    assert mul(T(Fy), Fy) == [[4, 0, 0], [0, 1, 0], [0, 0, 1]]
    assert scal(0.5, add(mul(T(Fy), Fy), I3, 1, -1)) == [[1.5, 0, 0], [0, 0, 0], [0, 0, 0]] and det(Fy) == 2


def check_lesson_extras():
    """Numbers quoted in the lessons that the other checks do not cover."""
    # 02a Your turn: eps_1jk eps_1jk = 2
    assert sum(eps(0, j, k) * eps(0, j, k) for j in R3 for k in R3) == 2
    # 02c: I2 of sigma as the sum of principal minors
    m = [SIG[1][1] * SIG[2][2] - SIG[1][2] * SIG[2][1], SIG[0][0] * SIG[2][2] - SIG[0][2] * SIG[2][0],
         SIG[0][0] * SIG[1][1] - SIG[0][1] * SIG[1][0]]
    assert m == [2150, 1875, 2850] and sum(m) == 6875
    # 02c direction equations: (57 - 75) n1 + 24 n3 = -18 n1 + 24 n3; (57 - 25) n1 + 24 n3 = 32 n1 + 24 n3
    assert (57 - 75, 24) == (-18, 24) and (57 - 25, 24) == (32, 24)
    assert close(-18 * 0.8 + 24 * 0.6, 0) and close(32 * -0.6 + 24 * 0.8, 0)
    # the principal axis is turned atan(0.6 / 0.8) = 36.9 degrees from e1
    assert round(math.degrees(math.atan(0.75)), 1) == 36.9
    # 04a: the vertical edge of the sheared block, (-1,-1)-(-1,1) -> (2,3)-(3,5), has stretch sqrt(5)/2 = 1.118
    assert round(math.hypot(3 - 2, 5 - 3) / 2, 3) == 1.118
    # 04a: Q6c read literally (third component X2) gives J = 0
    assert det([[1, 0.5, 0], [0, 1, 0], [0, 1, 0]]) == 0


def check_all():
    check_index()
    check_dyads()
    check_invariants()
    check_derivatives()
    check_fields()
    check_kinematics()
    check_lesson_extras()


# ================================================================ drawing helpers

def arrowhead(s, x2, y2, ang, col=INK, w=2, size=10):
    for d in (0.4, -0.4):
        s.line(x2, y2, x2 - size * math.cos(ang + d), y2 - size * math.sin(ang + d), color=col, width=w)


def arrow(s, x1, y1, x2, y2, col=INK, w=2.2):
    s.line(x1, y1, x2, y2, color=col, width=w)
    arrowhead(s, x2, y2, math.atan2(y2 - y1, x2 - x1), col, w)


# ================================================================ pictures

def draw_epsilon():
    s = Svg(720, 300, 'The alternating symbol: write 1, 2, 3 clockwise round a circle. Reading with the arrows '
                      '(123, 231, 312) gives +1, against them (132, 321, 213) gives −1, and any repeated index gives 0')
    cx, cy, r = 170, 150, 80
    pts = {1: (cx, cy - r), 2: (cx + r * math.sin(2 * math.pi / 3), cy - r * math.cos(2 * math.pi / 3)),
           3: (cx - r * math.sin(2 * math.pi / 3), cy - r * math.cos(2 * math.pi / 3))}
    for k, (x, y) in pts.items():
        s.circle(x, y, 20, '#ffffff', BLUE)
        s.text(x, y + 6, k, size=18, weight='bold', color=BLUE)
    for a, b in ((1, 2), (2, 3), (3, 1)):
        (x1, y1), (x2, y2) = pts[a], pts[b]
        dx, dy = x2 - x1, y2 - y1
        L = math.hypot(dx, dy)
        arrow(s, x1 + dx * 24 / L, y1 + dy * 24 / L, x2 - dx * 26 / L, y2 - dy * 26 / L, GREEN)
    s.text(cx, 275, 'clockwise = cyclic', size=12, color=GREEN, weight='bold')
    rows = [('ε₁₂₃ = ε₂₃₁ = ε₃₁₂ = +1', 'with the arrows', GREEN), ('ε₁₃₂ = ε₃₂₁ = ε₂₁₃ = −1', 'against the arrows', RED),
            ('ε₁₁₂ = ε₃₃₃ = … = 0', 'an index repeats', GREY)]
    for i, (t, sub, c) in enumerate(rows):
        y = 80 + i * 60
        s.text(340, y, t, size=17, anchor='start', weight='bold', color=c)
        s.text(340, y + 20, sub, size=12, anchor='start', color=GREY)
    s.text(500, 275, 'Only 6 of the 27 values are non-zero', size=12, color=GREY)
    s.save('ssg431-epsilon.svg', OUT)


def draw_dyad():
    s = Svg(720, 345, 'A dyad acting on a vector: (u ⊗ v)w = (v · w)u. The result always points along u; its size '
                      'is u scaled by the dot product of v with w. Here u = (2, 1), v = (1, 1), w = (1, 2), so v · w = 3 '
                      'and the result is 3u = (6, 3)')
    p = Plot(s, 70, 30, 560, 240, -0.5, 7, -0.5, 3.5)
    p.axes([0, 1, 2, 3, 4, 5, 6, 7], [0, 1, 2, 3], 'x₁', 'x₂')
    o = p.P(0, 0)
    for vec, col, lab, off in (((2, 1), BLUE, 'u = (2, 1)', (0, -12)), ((1, 1), PURPLE, 'v = (1, 1)', (-40, -8)),
                               ((1, 2), ORANGE, 'w = (1, 2)', (-6, -10)), ((6, 3), GREEN, '(u ⊗ v)w = 3u = (6, 3)',
                                                                         (-70, -14))):
        q = p.P(*vec)
        arrow(s, o[0], o[1], q[0], q[1], col, 2.6 if col == GREEN else 2.2)
        s.text(q[0] + off[0], q[1] + off[1], lab, size=13, color=col, weight='bold')
    s.text(360, 336, 'v · w = 1·1 + 1·2 = 3: v decides how much, u decides which way', size=12, color=GREY)
    s.save('ssg431-dyad.svg', OUT)


def draw_principal():
    s = Svg(720, 340, 'Principal stresses of σ = [[57, 0, 24], [0, 50, 0], [24, 0, 43]] MPa, drawn in the x₁–x₃ plane: '
                      'σ₁ = 75 MPa along (0.8, 0, 0.6) and σ₃ = 25 MPa along (−0.6, 0, 0.8); σ₂ = 50 MPa is along x₂, '
                      'out of the page. On an element turned to these axes there is no shear')
    cx, cy = 200, 170
    s.line(cx - 140, cy, cx + 150, cy, color=GREY, width=1.2)
    s.line(cx, cy + 140, cx, cy - 140, color=GREY, width=1.2)
    s.text(cx + 160, cy + 4, 'x₁', size=13, anchor='start')
    s.text(cx, cy - 148, 'x₃', size=13)
    ang = math.atan2(0.6, 0.8)
    half = 55
    c, sn = math.cos(ang), math.sin(ang)
    corners = [(-half, -half), (half, -half), (half, half), (-half, half)]
    pts = [(cx + a * c - b * sn, cy - (a * sn + b * c)) for a, b in corners]
    s.path('M ' + ' L '.join(f'{x:.1f} {y:.1f}' for x, y in pts) + ' Z', BLUE, width=2, fill='#dbeafe')
    for sign in (1, -1):
        x0, y0 = cx + sign * (half + 4) * c, cy - sign * (half + 4) * sn
        arrow(s, x0, y0, x0 + sign * 70 * c, y0 - sign * 70 * sn, RED, 2.6)
        x0, y0 = cx - sign * (half + 4) * sn, cy - sign * (half + 4) * c
        arrow(s, x0, y0, x0 - sign * 30 * sn, y0 - sign * 30 * c, ORANGE, 2.4)
    s.text(cx + 140 * c + 10, cy - 140 * sn - 4, 'σ₁ = 75 MPa', size=13, color=RED, weight='bold', anchor='start')
    s.text(cx - 100 * sn - 10, cy - 100 * c - 6, 'σ₃ = 25 MPa', size=13, color=ORANGE, weight='bold', anchor='end')
    s.text(cx + 70, cy + 120, 'turned 36.9° from x₁', size=12, color=GREY)
    lines = ['I₁ = 57 + 50 + 43 = 150', 'I₂ = 6875,  I₃ = 93 750', 'λ³ − 150λ² + 6875λ − 93 750 = 0',
             'roots 75, 50, 25 MPa', 'check: 75 + 50 + 25 = 150', 'σ₂ = 50 MPa along x₂ (out of page)']
    for i, t in enumerate(lines):
        s.text(430, 90 + 30 * i, t, size=14 if i < 4 else 13, anchor='start',
               weight='bold' if i == 3 else 'normal', color=INK if i < 5 else GREY)
    s.save('ssg431-principal.svg', OUT)


def draw_rotation_q():
    s = Svg(720, 320, 'The orthogonal tensor Q of 2025/26 Q1a carries the basis e₁, e₂, e₃ to its columns. Because Q '
                      'is a rotation (det Q = +1), QFQᵀ has the same eigenvalues 1, 2, 3 as F = diag(1, 2, 3), with '
                      'eigenvectors Qe₁, Qe₂, Qe₃')
    cols = [[Q1A[i][k] for i in R3] for k in R3]

    def proj(v):        # oblique projection: x2 to the right, x3 up, x1 towards the viewer (down-left)
        return v[1] - 0.5 * v[0], -(v[2] - 0.35 * v[0])

    for (ox, title, vecs, col, labs) in ((150, 'F = diag(1, 2, 3)', [[1, 0, 0], [0, 1, 0], [0, 0, 1]], BLUE,
                                          ['e₁ (λ = 1)', 'e₂ (λ = 2)', 'e₃ (λ = 3)']),
                                         (560, 'Q F Q^T', cols, GREEN, ['Qe₁ (λ = 1)', 'Qe₂ (λ = 2)', 'Qe₃ (λ = 3)'])):
        oy = 180
        s.text(ox, 30, title, size=15, weight='bold')
        for v, lab in zip(vecs, labs):
            dx, dy = proj(v)
            arrow(s, ox, oy, ox + 95 * dx, oy + 95 * dy, col, 2.4)
            lx = ox + 95 * dx + (8 if dx >= 0.05 else -8 if dx <= -0.05 else 0)
            ly = oy + 95 * dy + (18 if dy > 0.3 else -8 if dy < -0.3 else 5)
            s.text(lx, ly, lab, size=12, color=col, weight='bold',
                   anchor='start' if dx >= 0.05 else 'end' if dx <= -0.05 else 'middle')
    arrow(s, 330, 120, 430, 120, PURPLE, 2.4)
    s.text(380, 108, 'rotate by Q', size=12, color=PURPLE, weight='bold')
    s.text(360, 308, 'Same invariants: trace 6, det 6. The eigenvectors turn with the tensor; the eigenvalues do not change.',
           size=12, color=GREY)
    s.save('ssg431-rotation.svg', OUT)


def draw_gateaux():
    s = Svg(720, 345, 'The Gateaux differential as a slope: f(S) = tr S² along the direction H = I from S = diag(1, 2) '
                      'gives the curve f(S + αH) = (1 + α)² + (2 + α)². Its slope at α = 0 is 6, which equals '
                      '2Sᵀ : H = 2 tr S, so df/dS = 2Sᵀ')
    p = Plot(s, 90, 30, 560, 230, -1, 1, 0, 14)
    p.axes([-1, -0.5, 0, 0.5, 1], [0, 2, 4, 6, 8, 10, 12, 14], 'α (distance along H)', 'f(S + αH)')
    f = lambda a: (1 + a) ** 2 + (2 + a) ** 2   # noqa: E731
    p.curve([(a / 50, f(a / 50)) for a in range(-50, 51)], BLUE)
    p.curve([(-0.7, 5 - 6 * 0.7), (0.9, 5 + 6 * 0.9)], RED, width=2, dash='6 4')
    p.dot(0, 5, RED)
    x, y = p.P(0.05, 5)
    s.text(x + 6, y + 18, 'f = 5 at α = 0', size=12, anchor='start', color=RED)
    x, y = p.P(-0.45, 9)
    s.text(x, y, 'tangent at α = 0: slope 6 = DF(S, H)', size=13, color=RED, weight='bold')
    s.text(370, 337, 'One ordinary derivative in α: d/dα[(1+α)² + (2+α)²] at α = 0 is 2 + 4 = 6', size=12, color=GREY)
    s.save('ssg431-gateaux.svg', OUT)


def draw_gradient():
    s = Svg(720, 360, 'Level curves of φ = x₁x₂ (hyperbolas) with arrows of grad φ = (x₂, x₁): the gradient points '
                      'across the level curves, towards larger φ, and is longer where the curves are closer')
    p = Plot(s, 200, 20, 300, 300, -2, 2, -2, 2)
    p.axes([-2, -1, 0, 1, 2], [-2, -1, 0, 1, 2], 'x₁', 'x₂')
    for c in (-3, -2, -1, -0.5, 0.5, 1, 2, 3):
        for sx in (1, -1):
            pts = []
            for k in range(1, 200):
                x1 = sx * (0.05 + k * 0.01)
                x2 = c / x1
                if abs(x1) <= 2 and abs(x2) <= 2:
                    pts.append((x1, x2))
            if len(pts) > 1:
                p.curve(pts, GREEN if c > 0 else ORANGE, width=1.4)
    for x1 in (-1.5, -0.75, 0.75, 1.5):
        for x2 in (-1.5, -0.75, 0.75, 1.5):
            g = (x2, x1)
            a, b = p.P(x1, x2)
            c_, d = p.P(x1 + 0.18 * g[0], x2 + 0.18 * g[1])
            arrow(s, a, b, c_, d, BLUE, 1.8)
    s.text(600, 120, 'φ > 0', size=13, color=GREEN, weight='bold')
    s.text(600, 150, 'φ < 0', size=13, color=ORANGE, weight='bold')
    s.text(600, 180, 'grad φ', size=13, color=BLUE, weight='bold')
    s.save('ssg431-gradient.svg', OUT)


def draw_shear_block():
    s = Svg(720, 470, 'The block of 2025/26 Q6c: a square of side 2 centred at the origin is sheared by 0.5 and moved '
                      'by (3.5, 4). Corners (1, 1), (−1, 1), (−1, −1), (1, −1) go to (5, 5), (3, 5), (2, 3), (4, 3). '
                      'F = [[1, 0.5], [0, 1]] in the plane')
    p = Plot(s, 170, 20, 380, 380, -2, 6, -2, 6)
    p.axes(list(range(-2, 7)), list(range(-2, 7)), 'x₁', 'x₂')
    before = [(1, 1), (-1, 1), (-1, -1), (1, -1)]
    after = [(5, 5), (3, 5), (2, 3), (4, 3)]
    for poly, col, fill in ((before, BLUE, '#dbeafe'), (after, GREEN, '#d1fae5')):
        d = 'M ' + ' L '.join('%.1f %.1f' % p.P(*q) for q in poly) + ' Z'
        s.path(d, col, width=2.2, fill=fill)
    for (a, b), (c, d) in zip(before, after):
        x1, y1 = p.P(a, b)
        x2, y2 = p.P(c, d)
        arrow(s, x1, y1, x2, y2, GREY, 1.4)
        s.text(x2 + (12 if c >= 4 else -12), y2 - 8, f'({c}, {d})', size=11, color=GREEN, weight='bold',
               anchor='start' if c >= 4 else 'end')
    x, y = p.P(0, -1.6)
    s.text(x, y, 'before', size=12, color=BLUE, weight='bold')
    x, y = p.P(5.3, 4)
    s.text(x, y, 'after: sheared', size=12, color=GREEN, weight='bold', anchor='start')
    s.text(x, y + 16, 'and moved', size=12, color=GREEN, weight='bold', anchor='start')
    s.text(360, 462, 'u = x − X = (3.5 + 0.5X₂, 4): the top edge moves 1 further right than the bottom edge', size=12,
           color=GREY)
    s.save('ssg431-shear-block.svg', OUT)


def draw_polar():
    s = Svg(720, 250, 'Polar decomposition F = RU: the unit square is first stretched by U = diag(2, 1), doubling its '
                      'width with no rotation, then turned 90° by R. The stretch carries all the strain; the rotation '
                      'carries none')
    def sq(ox, oy, pts, col, fill):
        d = 'M ' + ' L '.join(f'{ox + 50 * a:.1f} {oy - 50 * b:.1f}' for a, b in pts) + ' Z'
        s.path(d, col, width=2.2, fill=fill)
    sq(60, 150, [(0, 0), (1, 0), (1, 1), (0, 1)], BLUE, '#dbeafe')
    s.text(85, 180, 'reference', size=12, color=BLUE, weight='bold')
    arrow(s, 140, 125, 200, 125, PURPLE)
    s.text(170, 110, 'U', size=14, color=PURPLE, weight='bold')
    sq(220, 150, [(0, 0), (2, 0), (2, 1), (0, 1)], PURPLE, '#ede9fe')
    s.text(270, 180, 'stretched: C = U² = diag(4, 1)', size=12, color=PURPLE, weight='bold')
    arrow(s, 350, 125, 430, 125, GREEN)
    s.text(390, 110, 'R (90°)', size=14, color=GREEN, weight='bold')
    sq(540, 150, [(0, 0), (0, 2), (-1, 2), (-1, 0)], GREEN, '#d1fae5')
    s.text(520, 180, 'current: F = RU', size=12, color=GREEN, weight='bold')
    s.text(360, 235, 'F = [[0, −1], [2, 0]] = R U with R = [[0, −1], [1, 0]], U = diag(2, 1); V = R U R^T = diag(1, 2)',
           size=12, color=GREY)
    s.save('ssg431-polar.svg', OUT)


def main():
    check_all()
    for name in sorted(globals()):
        if name.startswith('draw_'):
            globals()[name]()
    print('all SSG 431 numbers and identities check out')


if __name__ == '__main__':
    main()
