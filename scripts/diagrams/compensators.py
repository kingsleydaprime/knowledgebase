"""Compensators on a Bode plot, without numpy: crossover, phase margin and step responses for loops written as poles and zeros.

A loop is (K, zeros, poles, n): K * prod(1 + s/z) / (s^n * prod(1 + s/p)), every zero and pole in the left half plane.

    python3 scripts/diagrams/compensators.py

checks control-theory/117 (compensator design), then draws its pictures: control-theory/images/cd-*.svg. Run from the vault root.
"""
import cmath
import math
import re

from mock_kit import BLUE, GREEN, GREY, GRID, INK, ORANGE, RED, SKY, Pic

OUT = 'control-theory/images'
LESSON = 'control-theory/117-compensator-design.md'

PLAIN = (10, [], [1], 1)
LEAD = (10, [2.2], [1, 8.8], 1)
LAG = (10, [.08], [1, .008], 1)
BOTH = (40, [.4, 2.2], [1, .1, 8.8], 1)


def gain(L, w):
    K, zs, ps, n = L
    return K * math.prod(math.hypot(1, w / z) for z in zs) / w ** n / math.prod(math.hypot(1, w / p) for p in ps)


def phase(L, w):
    _, zs, ps, n = L
    return sum(math.degrees(math.atan(w / z)) for z in zs) - 90 * n - sum(math.degrees(math.atan(w / p)) for p in ps)


def crossover(L, lo=1e-4, hi=1e4):
    for _ in range(80):
        m = math.sqrt(lo * hi)
        lo, hi = (m, hi) if gain(L, m) > 1 else (lo, m)
    return lo


def margin(L):
    return 180 + phase(L, crossover(L))


def poly(roots):
    out = [1.0]
    for r in roots:
        out = [a + b for a, b in zip([*out, 0], [0, *(x / r for x in out)])]
    return out                      # lowest power first, prod(1 + s/r)


def step(L, T, n=4000):
    """Unit step response of L / (1 + L) by Runge-Kutta, as [(t, y)]."""
    K, zs, ps, m = L
    num, den = [K * c for c in poly(zs)], [0] * m + poly(ps)
    den = [d + (num[i] if i < len(num) else 0) for i, d in enumerate(den)]
    N, a = len(den) - 1, [d / den[-1] for d in den[:-1]]
    c = [x / den[-1] for x in num] + [0] * (N - len(num))

    def f(x):
        return x[1:] + [1 - sum(p * q for p, q in zip(a, x))]
    x, h, out = [0.0] * N, T / n, [(0, 0)]
    for i in range(1, n + 1):
        k1 = f(x)
        k2 = f([p + h / 2 * q for p, q in zip(x, k1)])
        k3 = f([p + h / 2 * q for p, q in zip(x, k2)])
        k4 = f([p + h * q for p, q in zip(x, k3)])
        x = [p + h / 6 * (q + 2 * r + 2 * s + t) for p, q, r, s, t in zip(x, k1, k2, k3, k4)]
        out.append((i * h, sum(p * q for p, q in zip(c, x))))
    return out


def over(L, T=30):
    return 100 * (max(y for _, y in step(L, T)) - 1)


def settle(L, T=60):
    return next(t for t, y in reversed(step(L, T, 9000)) if abs(y - 1) > .02)


# ------------------------------------------------------------------ drawings
def logx(w, x, wide, lo, hi):
    return x + wide * (math.log10(w) - math.log10(lo)) / (math.log10(hi) - math.log10(lo))


def bode(name, title, loops, lo, hi, gr, pr, marks=(), out=OUT, w=680, h=460, gs=20, ps=45, what='gain (dB)'):
    """Gain in dB above, phase below. loops [(loop, colour, label, w for the label)]; marks [(w, colour)] dashed uprights."""
    s, x, wide = Pic(w, h, title), 66, w - 90
    hh = (h - 112) / 2
    for i, (f, (a, b), st, name_) in enumerate(((lambda L, v: 20 * math.log10(gain(L, v)), gr, gs, what), (phase, pr, ps, 'phase (degrees)'))):
        y0 = 26 + i * (hh + 48)
        Y = lambda v: y0 + hh * (b - v) / (b - a)  # noqa: B023, E731
        for v in range(a, b + 1, st):
            s.line(x, Y(v), x + wide, Y(v), INK if v == 0 else GRID, 1.2 if v == 0 else .9), s.text(x - 8, Y(v) + 4, v, size=12, anchor='end')
        d = math.floor(math.log10(lo))
        while 10 ** d <= hi * 1.001:
            for k in range(1, 10):
                v = k * 10 ** d
                if lo * .999 <= v <= hi * 1.001:
                    s.line(logx(v, x, wide, lo, hi), y0, logx(v, x, wide, lo, hi), y0 + hh, GRID, 1.1 if k == 1 else .4)
                    if k == 1:
                        s.text(logx(v, x, wide, lo, hi), y0 + hh + 16, f'{v:g}', size=12)
            d += 1
        for v, c in marks:
            s.line(logx(v, x, wide, lo, hi), y0, logx(v, x, wide, lo, hi), y0 + hh, c, 1.6, '5 4')
        for L, c, lab, at in loops:
            pts = [(lo * (hi / lo) ** (j / 200)) for j in range(201)]
            pts = [(logx(v, x, wide, lo, hi), Y(f(L, v))) for v in pts if a <= f(L, v) <= b]
            s.path('M ' + ' L '.join(f'{p:.1f} {q:.1f}' for p, q in pts), c, 2.8)
            if i == 0 and lab:
                s.t(logx(abs(at), x, wide, lo, hi), Y(f(L, abs(at))) + (-10 if at > 0 else 24), lab, c, 14, 'start' if at > 0 else 'end')
        s.t(x, y0 - 9, name_, GREY, 13, 'start')
    s.t(x + wide / 2, h - 8, 'frequency (rad/s)', GREY, 13)
    s.save(name, out)


def steps(name, title, loops, T, top=1.7, out=OUT, w=660, h=340, unit='time (s)'):
    """Step responses. loops [(loop, colour, label, t of the label, up)]."""
    from mock_kit import axes
    s = Pic(w, h, title)
    P = axes(s, 56, h - 54, w - 80, h - 96, (0, T), (0, top), [T * i / 6 for i in range(7)], [0, .5, 1, 1.5], unit, 'output', fx=lambda v: f'{v:g}', fy=lambda v: f'{v:g}')
    s.line(*P(0, 1), *P(T, 1), GREY, 1.6, '6 4')
    for L, c, lab, t, up in loops:
        ys = step(L, T)
        s.path('M ' + ' L '.join('%.1f %.1f' % P(*p) for p in ys[::16]), c, 2.8)
        s.t(P(t, 0)[0], P(0, up)[1], lab, c, 14, 'start')
    s.save(name, out)


def blocks(name, title, out=OUT):
    from calculus_117 import arrow
    s = Pic(700, 190, title)
    arrow(s, 20, 70, 78, 70, INK, 2.2), s.add(f'<circle cx="94" cy="70" r="15" fill="#ffffff" stroke="{INK}" stroke-width="2"/>'), s.t(94, 75, '−+'[1], size=15), s.t(82, 104, '−', RED, 18)
    s.rect(180, 42, 160, 56, '#ffedd5', ORANGE, 2.8), s.t(260, 66, 'compensator'), s.t(260, 86, 'Gc(s)', size=15)
    s.rect(410, 42, 150, 56, SKY, INK, 2), s.t(485, 66, 'panel and motor'), s.t(485, 86, 'G(s)', size=15)
    arrow(s, 109, 70, 178, 70, INK, 2.2), arrow(s, 340, 70, 408, 70, INK, 2.2), arrow(s, 560, 70, 680, 70, INK, 2.2)
    s.line(620, 70, 620, 150, INK, 2.2), s.line(620, 150, 94, 150, INK, 2.2), arrow(s, 94, 150, 94, 87, INK, 2.2)
    s.t(46, 58, 'sun', GREY, 13), s.t(144, 58, 'error', GREY, 13), s.t(650, 58, 'angle', GREY, 13)
    s.save(name, out)


def pictures():
    blocks('cd-loop.svg', 'The compensator sits between the error and the plant')
    bode('cd-lead.svg', 'The lead compensator with a zero at 2 and a pole at 18', [((1, [2], [18], 0), GREEN, '', 1)], .1, 1000, (0, 20), (0, 90), [(6, ORANGE)], gs=5, ps=30)
    bode('cd-lag.svg', 'The lag compensator with a zero at 1 and a pole at 0.1', [((1, [1], [.1], 0), RED, '', 1)], .001, 100, (-20, 0), (-90, 0), gs=5, ps=30)
    bode('cd-plain.svg', 'The solar panel with gain alone', [(PLAIN, GREY, '', 1)], .1, 100, (-60, 40), (-180, -90), [(crossover(PLAIN), RED)], ps=30)
    bode('cd-lead-design.svg', 'The solar panel with the lead compensator', [(PLAIN, GREY, 'gain alone', -2.2), (LEAD, GREEN, 'with the lead', 22)], .1, 100, (-60, 40), (-180, -90), [(crossover(LEAD), GREEN)], ps=30)
    bode('cd-lag-design.svg', 'The solar panel with the lag compensator', [(PLAIN, GREY, 'gain alone', 1.5), (LAG, RED, 'with the lag', .003)], .001, 100, (-60, 80), (-180, -90), [(crossover(LAG), RED)], ps=30)
    steps('cd-steps.svg', 'The same step with gain alone, with the lead and with the lag', [(PLAIN, GREY, 'gain alone', 1.25, 1.57), (LEAD, GREEN, 'lead', .1, 1.28), (LAG, RED, 'lag', 5.3, 1.3)], 12)
    bode('cd-both.svg', 'The solar panel with a lag-lead compensator', [(LEAD, GREEN, 'lead only', .7), (BOTH, BLUE, 'lag and lead', .03)], .01, 100, (-60, 80), (-180, -90), [(crossover(BOTH), BLUE)], ps=30)
    s = Pic(560, 250, 'The error while following the sun')
    for i, (lab, v, c) in enumerate((('gain of 1', 1, GREY), ('lead or lag, gain of 10', .1, GREEN), ('lag-lead, gain of 40', .025, BLUE))):
        s.t(210, 60 + 60 * i, lab, anchor='end'), s.rect(224, 38 + 60 * i, 260 * v, 34, c, c, 1, .8), s.t(236 + 260 * v, 60 + 60 * i, f'{v:g}', c, 15, 'start')
    s.t(354, 232, 'steady error, in degrees', GREY, 13)
    s.save('cd-ramp.svg', OUT)


def check():
    t = open(LESSON, encoding='utf-8').read()
    near = lambda a, b, tol: abs(a - b) <= tol  # noqa: E731
    for L, w, m, o, st in ((PLAIN, 3.1, 18, 60, 7.3), (LEAD, 4.4, 50, 23, 1.2), (LAG, .8, 46, 26, 16), (BOTH, 4.4, 46, 29, 1.3)):
        assert near(crossover(L), w, .05) and near(margin(L), m, .55) and near(over(L), o, .7) and near(settle(L), st, .35), (L, crossover(L), margin(L), over(L), settle(L))
    lead = lambda z, p: (math.degrees(math.asin((p - z) / (p + z))), math.sqrt(z * p), math.sqrt(p / z))  # noqa: E731
    for z, p, a, w, g in ((2, 18, 53.1, 6, 3), (5, 20, 36.9, 10, 2), (2.2, 8.8, 36.9, 4.4, 2), (4, 36, 53.1, 12, 3)):
        assert near(lead(z, p)[0], a, .05) and near(lead(z, p)[1], w, 1e-9) and near(lead(z, p)[2], g, 1e-9)
        assert near(phase((1, [z], [p], 0), w), a, .05) and near(gain((1, [z], [p], 0), w), g, 1e-9)
    r = math.sin(math.radians(33))
    assert near((1 + r) / (1 - r), 3.4, .05)
    assert near(gain(PLAIN, .8), 9.8, .05) and near(180 + phase(PLAIN, .8), 51.3, .06) and near(phase((1, [.08], [.008], 0), .8), -5.1, .05)
    assert near(phase((1, [.4], [.1], 0), 4.4), -3.9, .05)
    used = set(re.findall(r'images/(cd-[\w-]+\.svg)', t))
    made = set(re.findall(r"'(cd-[\w-]+\.svg)'", open(__file__, encoding='utf-8').read()))
    assert used == made, used ^ made


if __name__ == '__main__':
    check()
    pictures()
    print('all numbers agree; pictures drawn')
