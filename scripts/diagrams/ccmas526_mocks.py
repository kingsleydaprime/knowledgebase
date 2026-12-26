"""Check the three LAG-EEG 526 mock exams (Synthesis and Analysis of Control Systems), then draw their pictures.

    python3 scripts/diagrams/ccmas526_mocks.py

Run from the vault root. Papers: unilag-ccmas-systems-engineering/500l/lag-eeg-526-mock-exam-1.md to -3.md. Matrices are 2 by 2 lists,
and paths are followed in small steps, so nothing here uses numpy. Output: control-theory/images/eeg526-*.svg.
"""
import cmath
import math

from calculus_117 import arrow
from compensators import bode, gain, phase
from mock_kit import BLUE, GREEN, GREY, GRID, INK, ORANGE, RED, SKY, Paper, Pic, axes, curve, drawn

OUT = 'control-theory/images'
near = lambda a, b, tol=1e-9: abs(a - b) <= tol  # noqa: E731


def mul(A, B):
    return [[sum(a * b for a, b in zip(r, c)) for c in zip(*B)] for r in A]


def add(A, B, k=1):
    return [[a + k * b for a, b in zip(p, q)] for p, q in zip(A, B)]


def det(A):
    return A[0][0] * A[1][1] - A[0][1] * A[1][0]


def eig(A):
    t, d = A[0][0] + A[1][1], det(A)
    r = cmath.sqrt(t * t - 4 * d)
    return sorted(((t - r) / 2, (t + r) / 2), key=lambda z: z.real)


def are(A, *want):
    assert all(near(a, b) for a, b in zip(eig(A), sorted(want))), (A, eig(A))


def join(B, AB):
    return [[B[0][0], AB[0][0]], [B[1][0], AB[1][0]]]


def follow(f, x, T, n=4000):
    h, out = T / n, [tuple(x)]
    for _ in range(n):
        k1 = f(x)
        k2 = f([p + h / 2 * q for p, q in zip(x, k1)])
        x = [p + h * q for p, q in zip(x, k2)]
        out.append(tuple(x))
    return out


def check():
    m1, m2, m3 = P = [Paper(f'unilag-ccmas-systems-engineering/500l/lag-eeg-526-mock-exam-{n}.md') for n in (1, 2, 3)]
    # mock 1
    assert near(1 / (1 + 2 * 4.5), .1) and near(1 / (1 + 2 * 12), .04)
    m1.has('1a', '0.1', '12')
    G = (1, [3], [27], 0)
    assert near(phase(G, 9), 53.1, .05) and near(gain(G, 9), 3) and phase(G, 9) > max(phase(G, 8.9), phase(G, 9.1))
    m1.has('2a', '9 rad/s', '53.1°', '3')
    z, p = 12 / 3 ** .5, 12 * 3 ** .5
    assert near(phase((1, [z], [p], 0), 12), 30)
    m1.has('2b', '30°', '3', f'{z:.2f} rad/s', f'{p:.1f} rad/s')
    A = [[0, 1], [-6, -5]]
    are(A, -2, -3)
    x = follow(lambda v: (v[1], -6 * v[0] - 5 * v[1]), (1, 0), .5)[-1][0]
    assert near(x, 3 * math.exp(-1) - 2 * math.exp(-1.5), 1e-5)
    m1.has('3a', '3e^{-2t}-2e^{-3t}'), m1.has('3b', f'{x:.2f}')
    A, B = [[0, 1], [2, -1]], [[0], [1]]
    are(A, -2, 1), are(add(A, mul(B, [[14, 6]]), -1), -3, -4)
    assert det(join(B, mul(A, B))) == -1
    m1.has('4a', '-1'), m1.has('4b', '6', '14')
    for a, b in ((1, 2), (-3, .5), (.1, -4)):
        assert near(a * (-a - 2 * b) + 2 * b * (a - b), -a * a - 2 * b * b)
    y = [0]
    for _ in range(4):
        y.append(.5 * y[-1] + 1)
    m1.has('6a', *(f'{v:g}' for v in y[1:]), '2')
    # mock 2
    L = (1, [.05], [.005], 0)
    assert near(gain(L, .5), .1, .001) and near(180 - 125 + phase(L, .5), 50, .2)
    m2.has('1a', '0.05 rad/s', '0.005 rad/s', '50°')
    assert near(4 * .05 / .2, 1) and near(gain((4, [.2], [.05], 0), 1e6), 1, 1e-6)
    s = complex(-2, 4 * .75 ** .5)
    ang = lambda q: math.degrees(cmath.phase(s - q))  # noqa: E731
    assert near(ang(0), 120) and near(ang(-2), 90) and near(ang(-4), 60) and near(ang(-8), 30)
    K = abs(s) * abs(s + 2) * abs(s + 8) / abs(s + 4)
    assert near(s * (s + 2) * (s + 8) + K * (s + 4), 0, 1e-9)        # it is a closed-loop pole
    m2.has('2a', '-2+j3.46'), m2.has('2b', '30°'), m2.has('2c', '60°', '-8')
    A = [[0, 1], [-2, -3]]
    are(add(A, mul([[8], [4]], [[1, 0]]), -1), -5, -6)
    m2.has('3b', '8', '4')
    p = 0.0
    for _ in range(20000):
        p += (1 - p * p) * 2 / 20000
    assert near(p, math.tanh(2), 1e-4)
    m2.has('4a', f'{math.tanh(2):.3f}')
    assert 2 * -1 * 2 - 4 + 8 == 0
    m2.has('4b', '2', '−3')
    s = 1j * 6 ** .5
    g = 10 / (s * (s + 2) * (s + 3))
    assert near(g, -1 / 3)
    m2.has('5a', '2.45 rad/s', f'{4 * 1.5 / math.pi / 3:.2f}')
    m2.has('6a', '10'), m2.has('6b', f'{math.exp(-.5):.3f}'), m2.has('6c', '60', '120', f'{1 / 120:.4f} s')
    # mock 3
    m3.has('1a', '36', '6'), m3.has('1c', f'{2 * 100 * .01:g}')
    LL = (1, [1, 4], [.1, 40], 0)
    assert near(20 * math.log10(gain(LL, 1e5)), 0, .01) and near(20 * math.log10(gain(LL, 2)), -20, 2)
    m3.has('2c', '0.1 rad/s', '0.025')
    m3.has('3a', '14', '3'), m3.has('3b', '0')
    assert det(join([[1], [0]], mul([[-1, 0], [0, 2]], [[1], [0]]))) == 0
    s = 1.7
    M = [[s, -1], [4, s + 5]]
    v = [M[1][1] * 0 - M[0][1] * 1, -M[1][0] * 0 + M[0][0] * 1]
    assert near((2 * v[0] + v[1]) / det(M), (s + 2) / (s * s + 5 * s + 4))
    m3.has('4b', '5', '13'), m3.has('4c', '2')
    A, Pm = [[0, 1], [-2, -3]], [[1.25, .25], [.25, .25]]
    assert add(mul(Pm, A), mul([list(r) for r in zip(*A)], Pm)) == [[-1, 0], [0, -1]]
    m3.has('5a', '0.25', '1.25'), m3.has('5b', f'{det(Pm):g}')
    m3.has('6a', '1.5', '421')
    u = e = 0
    for en in (1, .3, -2, 5):
        un = .5 * u + .6 * en - .5 * e
        assert near((un - u) / .1 + 10 * un, (en - e) / .1 + 2 * en, 1e-9)
        u, e = un, en
    m3.has('6b', '0.5u[k-1]+0.6e[k]-0.5e[k-1]')
    return P


def pictures():
    bode('eeg526-m1-lead.svg', 'The lead with a zero at 3 and a pole at 27', [((1, [3], [27], 0), GREEN, '', 1)], .1, 1000, (0, 20), (0, 90), [(9, ORANGE)], gs=5, ps=30, out=OUT)
    s = Pic(560, 330, 'The tilt of the drone')
    P = axes(s, 56, 270, 480, 215, (0, 3), (0, 1), [0, .5, 1, 1.5, 2, 2.5, 3], [0, .25, .5, .75, 1], 'time (s)', 'tilt')
    f = lambda t: 3 * math.exp(-2 * t) - 2 * math.exp(-3 * t)  # noqa: E731
    curve(s, P, f, 0, 3), s.circle(*P(.5, f(.5)), 6, ORANGE), s.t(P(.5, 0)[0] + 14, P(0, f(.5))[1] - 4, '0.66 at 0.5 s', ORANGE, 15, 'start')
    s.save('eeg526-m1-tilt.svg', OUT)

    s = Pic(480, 420, 'Ovals of constant V, and a path that crosses them inwards')
    P = axes(s, 50, 370, 400, 320, (-2.5, 2.5), (-2, 2), [-2, -1, 0, 1, 2], [-2, -1, 0, 1, 2], 'x1', 'x2')
    for V in (.25, 1, 2.25):
        a, b = (2 * V) ** .5, V ** .5
        s.path('M ' + ' L '.join('%.1f %.1f' % P(a * math.cos(i / 50 * math.pi), b * math.sin(i / 50 * math.pi)) for i in range(101)), GREY, 1.6, dash='5 4')
    way = follow(lambda v: (-v[0] - 2 * v[1], v[0] - v[1]), (2.2, .8), 6)
    Vs = [a * a / 2 + b * b for a, b in way]
    assert all(q <= p + 1e-12 for p, q in zip(Vs, Vs[1:]))
    s.path('M ' + ' L '.join('%.1f %.1f' % P(*p) for p in way[::10]), RED, 3), s.circle(*P(*way[0]), 6, RED), s.circle(*P(0, 0), 5, GREEN)
    s.save('eeg526-m1-ovals.svg', OUT)

    def dots(name, title, sets, n, top, yt, dash=None, out=OUT):
        s = Pic(520, 320, title)
        P = axes(s, 50, 260, 440, 205, (0, n), (0, top), range(n + 1), yt, 'step k', 'value')
        if dash:
            s.line(*P(0, dash), *P(n, dash), GREY, 1.8, '6 4')
        for ys, c, lab, (i, v) in sets:
            for k, y in enumerate(ys):
                if y <= top:
                    s.line(*P(k, 0), *P(k, y), c, 1.8), s.circle(*P(k, y), 6, c)
            s.t(*P(i, v), lab, c, 15, 'start')
        s.save(name, out)
    y = [1, 1.5, 1.75, 1.875, 1.9375, 1.96875]
    dots('eeg526-m1-filter.svg', 'The digital filter climbs to 2', [(y, BLUE, '', (0, 0))], 6, 2.5, [0, .5, 1, 1.5, 2, 2.5], 2)
    dots('eeg526-m3-halve.svg', 'The plant with and without control', [([8, 4, 2, 1, .5], GREEN, 'with control', (2.2, 3)), ([8, 16], RED, 'without control', (1.15, 15))], 4, 18, [0, 4, 8, 12, 16])

    s = Pic(760, 230, 'Four nonlinearities')
    for i, n in enumerate(('saturation', 'dead zone', 'relay', 'backlash')):
        x, y = 95 + 190 * i, 105
        s.line(x - 80, y, x + 80, y, GREY, 1.4), s.line(x, y + 75, x, y - 75, GREY, 1.4), s.t(x, 215, n, size=16)
        if i == 0:
            s.path(f'M {x - 75} {y + 45} L {x - 35} {y + 45} L {x + 35} {y - 45} L {x + 75} {y - 45}', BLUE, 3.4)
        elif i == 1:
            s.path(f'M {x - 75} {y + 55} L {x - 25} {y} L {x + 25} {y} L {x + 75} {y - 55}', BLUE, 3.4)
        elif i == 2:
            s.path(f'M {x - 75} {y + 45} L {x} {y + 45} L {x} {y - 45} L {x + 75} {y - 45}', BLUE, 3.4)
        else:
            s.poly([(x - 65, y + 50), (x - 25, y + 50), (x + 65, y - 50), (x + 25, y - 50)], '#dbeafe', BLUE, 3)
            arrow(s, x + 10, y + 11, x + 28, y - 9, RED, 2.6), arrow(s, x - 10, y - 11, x - 28, y + 9, RED, 2.6)
    s.save('eeg526-m1-nonlinear.svg', OUT)

    s = Pic(620, 340, 'The angles at the pole we want')
    P = lambda a, b: (520 + 52 * a, 270 - 60 * b)  # noqa: E731
    s.line(40, 270, 600, 270, INK, 1.6), s.line(520, 310, 520, 20, INK, 1.6)
    for v in range(-9, 1):
        s.text(P(v, 0)[0], 290, v, size=12)
    d = (-2, 3.46)
    for q, c in ((-4, GREEN), (-8, RED)):
        s.line(*P(q, 0), *P(*d), c, 2.6)
    s.line(*P(-2, 0), *P(*d), GREY, 1.6, '5 4'), s.line(*P(0, 0), *P(*d), GREY, 1.6, '5 4')
    s.circle(*P(*d), 7, ORANGE), s.t(P(*d)[0] - 14, P(*d)[1] - 8, 'the pole we want', ORANGE, 15, 'end')
    for q, c in ((0, INK), (-2, INK), (-8, RED)):
        a, b = P(q, 0)
        s.line(a - 7, b - 7, a + 7, b + 7, c, 3), s.line(a - 7, b + 7, a + 7, b - 7, c, 3)
    s.add(f'<circle cx="{P(-4, 0)[0]}" cy="270" r="8" fill="#ffffff" stroke="{GREEN}" stroke-width="3"/>')
    s.t(P(-4, 0)[0] + 38, 258, '60°', GREEN, 15), s.t(P(-8, 0)[0] + 62, 260, '30°', RED, 15), s.t(P(-4, 0)[0], 316, 'zero', GREEN, 14), s.t(P(-8, 0)[0], 316, 'pole', RED, 14)
    s.save('eeg526-m2-angles.svg', OUT)

    s = Pic(680, 300, 'A plant and its observer')
    s.rect(220, 30, 150, 54, SKY, INK, 2), s.t(295, 62, 'plant', size=16), s.rect(220, 200, 150, 54, '#ffedd5', ORANGE, 2.6), s.t(295, 232, 'model', size=16)
    s.rect(400, 118, 60, 44, '#dcfce7', GREEN, 2.4), s.t(430, 146, 'L', size=17)
    s.line(30, 57, 120, 57, INK, 2.2), arrow(s, 120, 57, 218, 57, INK, 2.2), s.line(120, 57, 120, 227, INK, 2.2), arrow(s, 120, 227, 218, 227, INK, 2.2), s.t(48, 46, 'u', size=17)
    arrow(s, 370, 57, 640, 57, INK, 2.2), s.t(610, 46, 'y', size=17), s.line(370, 227, 560, 227, INK, 2.2), s.t(480, 247, 'ŷ', size=17)
    s.add(f'<circle cx="560" cy="140" r="16" fill="#ffffff" stroke="{INK}" stroke-width="2"/>')
    arrow(s, 560, 57, 560, 122, INK, 2.2), arrow(s, 560, 227, 560, 158, INK, 2.2), s.t(578, 116, '+', size=16), s.t(578, 178, '−', RED, 18)
    arrow(s, 544, 140, 462, 140, INK, 2.2), s.line(400, 140, 295, 140, INK, 2.2), arrow(s, 295, 140, 295, 198, INK, 2.2)
    s.save('eeg526-m2-observer.svg', OUT)

    s = Pic(560, 310, 'The gain of the regulator falls to 0 at the end')
    P = axes(s, 56, 250, 480, 195, (0, 2), (0, 1), [0, .5, 1, 1.5, 2], [0, .25, .5, .75, 1], 'time (s)', 'gain K')
    curve(s, P, lambda t: math.tanh(2 - t), 0, 2), s.circle(*P(0, math.tanh(2)), 6, ORANGE), s.t(P(0, 0)[0] + 14, P(0, .8)[1], '0.964 at the start', ORANGE, 15, 'start')
    s.save('eeg526-m2-riccati.svg', OUT)

    s = Pic(620, 300, 'The lag-lead in straight lines')
    lo, X = -2, lambda w: 60 + 530 * (math.log10(w) + 2) / 5  # noqa: E731
    Y = lambda g: 50 - 7.5 * g  # noqa: E731
    for g in (0, -10, -20):
        s.line(60, Y(g), 590, Y(g), GRID, 1), s.text(52, Y(g) + 4, g, size=12, anchor='end')
    for d in range(lo, 4):
        s.line(X(10 ** d), 30, X(10 ** d), Y(-28), GRID, 1), s.text(X(10 ** d), Y(-28) + 18, f'{10 ** d:g}', size=12)
    s.path('M ' + ' L '.join(f'{X(w):.1f} {Y(g):.1f}' for w, g in ((.01, 0), (.1, 0), (1, -20), (4, -20), (40, 0), (1000, 0))), BLUE, 3.4)
    for w, g, t in ((.1, 0, '0.1'), (1, -20, '1'), (4, -20, '4'), (40, 0, '40')):
        s.circle(X(w), Y(g), 5, ORANGE), s.t(X(w), Y(g) + (-12 if g == 0 else 24), t, ORANGE, 15)
    s.t(60, 22, 'gain (dB)', GREY, 13, 'start'), s.t(325, 292, 'frequency (rad/s)', GREY, 13)
    s.save('eeg526-m3-laglead.svg', OUT)


if __name__ == '__main__':
    papers = check()
    pictures()
    drawn(papers)
