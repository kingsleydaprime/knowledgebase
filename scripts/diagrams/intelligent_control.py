"""Fuzzy control, one neuron and a genetic algorithm's wheel, without numpy.

    python3 scripts/diagrams/intelligent_control.py

checks control-theory/119 (intelligent controllers), then draws its pictures: control-theory/images/ic-*.svg. Run from the vault root.
"""
import math
import re

from calculus_117 import arrow
from mock_kit import BLUE, GREEN, GREY, INK, ORANGE, RED, SKY, Pic, axes, curve

OUT = 'control-theory/images'
LESSON = 'control-theory/119-intelligent-controllers.md'
near = lambda a, b, tol=1e-9: abs(a - b) <= tol  # noqa: E731


def clip(v):
    return max(0., min(1., v))


def oil(T):
    cold, hot = clip((180 - T) / 20), clip((T - 180) / 20)
    return cold, 1 - cold - hot, hot


def blend(ss, us):
    """Weighted average: the Sugeno output, and the centroid of a sampled shape."""
    return sum(s * u for s, u in zip(ss, us)) / sum(ss)


def gas(T):
    return blend(oil(T), (90, 50, 10))


def bent(T):
    cold, hot = clip((180 - T) / 20), clip((T - 180) / 10)
    return blend((cold, 1 - cold - hot, hot), (90, 50, 10))


def two(T, balls):
    (c, r, _), much = oil(T), balls / 20
    ss = [min(c, much), min(c, 1 - much), min(r, much), min(r, 1 - much)]
    return ss, blend(ss, (90, 50, 50, 10))


medium = lambda u: clip(1 - abs(u - 50) / 40)  # noqa: E731
high = lambda u: clip((u - 50) / 40)  # noqa: E731


def fry():
    T, dt, out, path = 30., .1, [], []
    for k in range(401):
        m = k * dt
        path.append((m, T))
        if k % 50 == 0:
            out.append(f'{m:4.0f} min  {T:6.1f} C  gas {gas(T):4.0f}%')
        T += (.6 * gas(T) - .2 * (T - 30) - (10 if m >= 20 else 0)) * dt
    return out, path


def learn(w, x, want, eta):
    """One step for one neuron; the last weight is b, with input 1. Gives (output, new weights)."""
    u = sum(a * b for a, b in zip(w, (*x, 1)))
    return u, [a + eta * (want - u) * b for a, b in zip(w, (*x, 1))]


def chances(costs):
    f = [1 / j for j in costs]
    return [x / sum(f) for x in f]


def check():
    t = open(LESSON, encoding='utf-8').read()
    c, r, h = oil(168)
    assert near(c, .6) and near(r, .4) and h == 0 and near(gas(168), 74)
    assert near(oil(195)[1], .25) and near(oil(195)[2], .75) and near(gas(195), 20)
    ss, u = two(172, 15)
    assert all(near(a, b) for a, b in zip(ss, (.4, .25, .6, .25))) and near(sum(ss), 1.5) and near(u, 54)
    us = (10, 30, 50, 70, 90)
    mu = [max(min(medium(v), .4), min(high(v), .6)) for v in us]
    assert all(near(a, b) for a, b in zip(mu, (0, .4, .4, .5, .6))) and near(sum(mu), 1.9) and near(blend(mu, us), 63.7, .05)
    assert all(near(gas(T), 50 + 2 * (180 - T)) for T in (161, 175, 190, 199))
    u, w = learn((10, 5, 40), (2, 1), 75, .1)
    assert u == 65 and all(near(a, b) for a, b in zip(w, (12, 6, 41))) and near(learn(w, (2, 1), 75, .1)[0], 71)
    assert all(near(a, b) for a, b in zip(chances((1, 2, 4, 4)), (.5, .25, .125, .125))) and near(chances((5, 20))[0], .8)
    out, path = fry()
    assert '```text\n' + '\n'.join(out) + '\n```' in t, '\n'.join(out)
    assert near(path[199][1], 180, .1) and near(path[-1][1], 172.9, .05)
    used, made = set(re.findall(r'images/(ic-[\w-]+\.svg)', t)), set(re.findall(r"'(ic-[\w-]+\.svg)'", open(__file__, encoding='utf-8').read()))
    assert used == made, used ^ made


# ------------------------------------------------------------------ drawings
def flow(name, title, steps, w=700, h=130):
    s, n = Pic(w, h, title), len(steps)
    bw = (w - 40 - 40 * (n - 1)) / n
    for i, (a, b, c) in enumerate(steps):
        x = 20 + i * (bw + 40)
        s.rect(x, 35, bw, 60, c, INK, 2), s.t(x + bw / 2, 61, a), s.t(x + bw / 2, 81, b, GREY, 13)
        if i:
            arrow(s, x - 39, 65, x - 3, 65, INK, 2.2)
    s.save(name, OUT)


def pictures():
    s = Pic(640, 310, 'Three fuzzy sets for the oil')
    P = axes(s, 56, 246, 560, 180, (140, 220), (0, 1.1), range(140, 221, 20), [0, .2, .4, .6, .8, 1], 'temperature of the oil (°C)', 'membership', fy=lambda v: f'{v:g}')
    for i, (c, lab, at) in enumerate(((BLUE, 'cold', 148), (GREEN, 'right', 180), (RED, 'hot', 212))):
        s.path('M ' + ' L '.join('%.1f %.1f' % P(T, oil(T)[i]) for T in (140, 160, 180, 200, 220)), c, 3), s.t(P(at, 0)[0], P(0, 1)[1] - 10, lab, c, 16)
    s.line(*P(168, 0), *P(168, .6), INK, 1.8, '5 4'), s.circle(*P(168, .6), 6, BLUE), s.circle(*P(168, .4), 6, GREEN)
    s.t(P(168, 0)[0] - 12, P(0, .6)[1] + 8, '0.6', BLUE, 15, 'end'), s.t(P(168, 0)[0] - 12, P(0, .4)[1] + 2, '0.4', GREEN, 15, 'end'), s.t(P(168, 0)[0] + 6, P(0, 0)[1] - 8, '168', INK, 13, 'start')
    s.save('ic-sets.svg', OUT)

    flow('ic-flow.svg', 'The three steps of a fuzzy controller', (('168 °C', 'a number', '#ffffff'), ('fuzzify', 'cold 0.6, right 0.4', SKY), ('fire the rules', 'high 0.6, medium 0.4', '#ffedd5'), ('defuzzify', 'one average', '#dcfce7'), ('74% gas', 'a number', '#ffffff')), 960)

    s = Pic(620, 330, 'The gas against the temperature of the oil')
    P = axes(s, 60, 268, 530, 210, (140, 220), (0, 100), range(140, 221, 10), range(0, 101, 20), 'temperature of the oil (°C)', 'gas (%)')
    curve(s, P, bent, 180, 220, ORANGE, 3), curve(s, P, gas, 140, 220, BLUE, 3)
    s.circle(*P(180, 50), 5, INK), s.t(*P(171, 82), 'the three rules', BLUE, 15, 'start'), s.t(*P(178, 22), 'quicker to close', ORANGE, 15, 'end')
    s.save('ic-surface.svg', OUT)

    s, (ss, _) = Pic(600, 290, 'The four rules with two inputs'), two(172, 15)
    for i, (a, b) in enumerate((('high, 90%', '#fecaca'), ('medium, 50%', '#fef3c7'), ('medium, 50%', '#fef3c7'), ('low, 10%', '#dbeafe'))):
        x, y = 150 + 210 * (i % 2), 50 + 105 * (i // 2)
        s.rect(x, y, 200, 95, b, INK, 2 if i != 2 else 4), s.t(x + 100, y + 38, a, size=15), s.t(x + 100, y + 68, f'fires at {ss[i]:g}', GREY if i != 2 else INK)
    s.t(250, 36, 'much batter (0.75)'), s.t(460, 36, 'little batter (0.25)')
    s.t(140, 102, 'cold (0.4)', anchor='end'), s.t(140, 207, 'right (0.6)', anchor='end'), s.t(355, 278, 'average, weighted: 54%', RED, 16)
    s.save('ic-rules.svg', OUT)

    s = Pic(600, 310, 'The centroid of two cut sets')
    P = axes(s, 56, 246, 520, 180, (0, 100), (0, 1.1), range(0, 101, 10), [0, .2, .4, .6, .8, 1], 'gas (%)', 'membership', fy=lambda v: f'{v:g}')
    f = lambda v: max(min(medium(v), .4), min(high(v), .6))  # noqa: E731
    s.poly([P(v, f(v)) for v in range(0, 101)] + [P(100, 0), P(0, 0)], '#bbf7d0', GREEN, 2.5, .8)
    curve(s, P, medium, 10, 90, ORANGE, 1.8, dash='6 4'), curve(s, P, high, 50, 100, RED, 1.8, dash='6 4')
    s.t(*P(38, .86), 'medium', ORANGE, 15, 'end'), s.t(*P(83, .95), 'high', RED, 15, 'end')
    s.line(*P(63.7, 0), *P(63.7, .75), BLUE, 2.4, '7 4'), s.t(*P(63.7, .79), '63.7%', BLUE, 15)
    s.save('ic-centroid.svg', OUT)

    s = Pic(640, 320, 'The oil against time')
    P = axes(s, 60, 258, 550, 205, (0, 40), (0, 220), range(0, 41, 5), range(0, 221, 40), 'time (minutes)', 'oil (°C)')
    s.line(*P(0, 180), *P(40, 180), GREY, 1.8, '6 4'), s.line(*P(20, 0), *P(20, 205), ORANGE, 1.8, '5 4')
    s.path('M ' + ' L '.join('%.1f %.1f' % P(*p) for p in fry()[1][::2]), BLUE, 3)
    s.t(*P(20.6, 60), 'a big batch goes in', ORANGE, 15, 'start'), s.t(*P(31, 148), 'settles at 173', BLUE, 15, 'start'), s.t(*P(11, 188), 'target 180', GREY, 14)
    s.save('ic-fry.svg', OUT)

    s = Pic(700, 260, 'One neuron learning from an expert')
    for y, a, b, w in ((60, 'x1', 'how cold', 'w1'), (160, 'x2', 'how full', 'w2')):
        s.ball(80, y, 26, a, SKY), s.t(80, y + 44, b, GREY, 13), arrow(s, 106, y, 262, 110 + (y - 110) * .28, INK, 2.2), s.t(178, y + (12 if y < 100 else -20) - (18 if y < 100 else -36), w, BLUE, 15)
    s.ball(300, 110, 36, 'Σ + b', '#ffedd5'), arrow(s, 336, 110, 478, 110, INK, 2.2), s.t(406, 100, 'output u')
    s.add(f'<circle cx="495" cy="110" r="16" fill="#ffffff" stroke="{INK}" stroke-width="2"/>'), s.t(495, 115, '−', size=17)
    s.rect(570, 82, 110, 56, '#dcfce7', INK, 2), s.t(625, 106, 'the expert'), s.t(625, 126, '75%', GREY, 13), arrow(s, 570, 110, 513, 110, INK, 2.2)
    s.line(495, 126, 495, 225, RED, 2.2, '6 4'), s.line(495, 225, 300, 225, RED, 2.2, '6 4'), arrow(s, 300, 225, 300, 149, RED, 2.2), s.t(398, 247, 'the error changes w1, w2 and b', RED)
    s.save('ic-neuron.svg', OUT)

    s = Pic(700, 250, 'The loop of a genetic algorithm')
    B = [(20, 40, 'start', 'random gains', '#ffffff'), (190, 40, 'test', 'cost, fitness', SKY), (500, 40, 'select', 'the fitter ones', '#dcfce7'), (500, 160, 'cross over', 'mix two parents', '#ffedd5'), (190, 160, 'mutate', 'a small change', '#fef3c7')]
    for x, y, a, b, c in B:
        s.rect(x, y, 140 if x > 20 else 120, 58, c, INK, 2), s.t(x + (70 if x > 20 else 60), y + 25, a), s.t(x + (70 if x > 20 else 60), y + 45, b, GREY, 13)
    arrow(s, 140, 69, 187, 69, INK, 2.2), arrow(s, 330, 69, 497, 69, INK, 2.2), arrow(s, 570, 98, 570, 157, INK, 2.2), arrow(s, 500, 189, 333, 189, INK, 2.2), arrow(s, 260, 160, 260, 101, INK, 2.2)
    s.t(414, 134, 'again and again', GREY)
    s.save('ic-ga.svg', OUT)

    s, a = Pic(420, 290, 'The wheel that picks the parents'), 90
    for p, lab, c in zip(chances((1, 2, 4, 4)), 'ABCD', ('#93c5fd', '#86efac', '#fdba74', '#fca5a5')):
        b = a - 360 * p
        pt = [(210 + 115 * math.cos(math.radians(a + (b - a) * i / 60)), 145 - 115 * math.sin(math.radians(a + (b - a) * i / 60))) for i in range(61)]
        m = math.radians((a + b) / 2)
        s.poly([(210, 145), *pt], c), s.t(210 + 74 * math.cos(m), 142 - 74 * math.sin(m), lab, size=16), s.t(210 + 74 * math.cos(m), 160 - 74 * math.sin(m), f'{p:g}', size=13)
        a = b
    s.save('ic-wheel.svg', OUT)


if __name__ == '__main__':
    check()
    pictures()
    print('all numbers agree; pictures drawn')
