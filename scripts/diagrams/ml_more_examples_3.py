"""Draw the pictures for the extra worked examples in Bayesian Networks 1-2,
Linear Models and Kernel Machines (batch 3 of the ML worked-examples pass).

    python3 scripts/diagrams/ml_more_examples_3.py      # run from the vault root

Each function computes its example's numbers, asserts what the lesson prints,
then draws. If an assert fails, the lesson is wrong: fix the lesson, not the
picture. Output: machine-learning/images/*.svg.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from machine_learning import ORANGE, OUT, Plot, arrow_defs  # noqa: E402
from ml_more_examples import GREY, FAINT, r  # noqa: E402
from svgkit import INK, PIX, ACCENT, TRUE, Svg  # noqa: E402

# ---------- Bayesian networks ----------

SPR_C = 0.5
SPR_S = {True: 0.1, False: 0.5}            # P(S = T | C)
SPR_R = {True: 0.8, False: 0.2}            # P(R = T | C)
SPR_W = {(True, True): 0.99, (True, False): 0.9, (False, True): 0.9, (False, False): 0.0}


def p_c(c):
    return SPR_C if c else 1 - SPR_C


def p_s(s, c):
    return SPR_S[c] if s else 1 - SPR_S[c]


def p_r(rr, c):
    return SPR_R[c] if rr else 1 - SPR_R[c]


def p_w(w, s, rr):
    return SPR_W[(s, rr)] if w else 1 - SPR_W[(s, rr)]


NODES = {'Cloudy': (220, 40), 'Sprinkler': (90, 130), 'Rain': (350, 130), 'WetGrass': (220, 220)}
EDGES = [('Cloudy', 'Sprinkler'), ('Cloudy', 'Rain'), ('Sprinkler', 'WetGrass'), ('Rain', 'WetGrass')]


def network(s, nodes, edges, used, labels, mk, w=104, h=34):
    for a, b in edges:
        (x1, y1), (x2, y2) = nodes[a], nodes[b]
        dx, dy = x2 - x1, y2 - y1
        d = math.hypot(dx, dy)
        sx, sy = x1 + dx / d * 30, y1 + dy / d * 22
        ex, ey = x2 - dx / d * 34, y2 - dy / d * 24
        s.add(f'<line x1="{sx:.1f}" y1="{sy:.1f}" x2="{ex:.1f}" y2="{ey:.1f}" stroke="{INK}" stroke-width="1.4" '
              f'marker-end="{mk[INK]}"/>')
    for n, (x, y) in nodes.items():
        on = n in used
        s.add(f'<rect x="{x - w / 2:.1f}" y="{y - h / 2:.1f}" width="{w}" height="{h}" rx="16" '
              f'fill="{"#dbeafe" if on else "#f3f4f6"}" stroke="{PIX if on else FAINT}" stroke-width="{2 if on else 1}"/>')
        s.text(x, y + 5, n, 12, INK if on else GREY, 'middle', 'bold')
        if n in labels:
            above = y < 100
            s.text(x, y + (-24 if above else 34), labels[n], 11, ACCENT, 'middle', 'bold')


def sprinkler_picture(name, title, used, labels, lines):
    s = Svg(440, 300 + 20 * len(lines), title)
    mk = arrow_defs(s)
    network(s, NODES, EDGES, used, labels, mk)
    for i, ln in enumerate(lines):
        s.text(220, 290 + i * 20, ln, 12 if i == len(lines) - 1 else 11, INK, 'middle', 'bold' if i == len(lines) - 1 else 'normal')
    s.save(name, OUT)


def bn1_examples():
    v1 = p_c(False) * p_s(True, False)
    assert v1 == 0.25
    sprinkler_picture('bn1-ex1-two-nodes.svg', 'Bayesian network example 1: P(Cloudy = F and Sprinkler = T) = P(C = F) '
                      'times P(S = T given C = F) = 0.5 × 0.5 = 0.25',
                      {'Cloudy', 'Sprinkler'}, {'Cloudy': 'P(C = F) = 0.5', 'Sprinkler': 'P(S = T | C = F) = 0.5'},
                      ['Follow the arrow: the parent first, then the child given its parent.',
                       'P(C = F, S = T) = 0.5 × 0.5 = 0.25'])
    v2 = p_c(True) * p_s(False, True) * p_r(True, True) * p_w(True, False, True)
    assert r(v2, 6) == 0.324
    sprinkler_picture('bn1-ex2-full-chain.svg', 'Bayesian network example 2: the probability that it is cloudy, the '
                      'sprinkler is off, it rains and the grass is wet is 0.5 × 0.9 × 0.8 × 0.9 = 0.324, one table entry '
                      'per node, each given its parents',
                      set(NODES), {'Cloudy': 'P(C = T) = 0.5', 'Sprinkler': 'P(S = F | C = T) = 0.9',
                                   'Rain': 'P(R = T | C = T) = 0.8', 'WetGrass': 'P(W = T | S = F, R = T) = 0.9'},
                      ['One number from each node’s table, each given its parents.',
                       'P(C = T, S = F, R = T, W = T) = 0.5 × 0.9 × 0.8 × 0.9 = 0.324'])
    cl, cf = p_c(True) * p_s(True, True), p_c(False) * p_s(True, False)
    assert (r(cl, 6), r(cf, 6), r(cl + cf, 6)) == (0.05, 0.25, 0.3)
    sprinkler_picture('bn1-ex3-add-cases.svg', 'Bayesian network example 3: the sprinkler can be on on a cloudy day or a '
                      'clear day, so P(S = T) = 0.5 × 0.1 + 0.5 × 0.5 = 0.05 + 0.25 = 0.30',
                      {'Cloudy', 'Sprinkler'}, {'Cloudy': 'cloudy: 0.5, clear: 0.5',
                                                'Sprinkler': 'on: 0.1 if cloudy, 0.5 if clear'},
                      ['Cloudy day: 0.5 × 0.1 = 0.05.   Clear day: 0.5 × 0.5 = 0.25.',
                       'P(S = T) = 0.05 + 0.25 = 0.30'])
    post = p_s(True, True) * p_c(True) / (cl + cf)
    assert r(post, 4) == 0.1667
    sprinkler_picture('bn1-ex4-bayes-flip.svg', 'Bayesian network example 4, Bayes flip: the sprinkler is on, so how likely '
                      'is it cloudy? P(C = T given S = T) = 0.1 × 0.5 / 0.30 ≈ 0.167, down from 0.5',
                      {'Cloudy', 'Sprinkler'}, {'Cloudy': 'before: 0.5   after: 0.167',
                                                'Sprinkler': 'seen: S = T'},
                      ['The arrow points Cloudy → Sprinkler; Bayes lets us reason back up it.',
                       'P(C = T | S = T) = (0.1 × 0.5) / 0.30 ≈ 0.167'])


def bn1_independence():
    """Rain given its parent Cloudy: a node beside it (Sprinkler) adds nothing, a node below it (WetGrass) does."""
    # Sprinkler beside Rain: P(R = T | C = T, S = T) = P(R = T | C = T)
    joint = lambda c, sp, rr, w: p_c(c) * p_s(sp, c) * p_r(rr, c) * p_w(w, sp, rr)
    tf = (True, False)
    r_given_cs = sum(joint(True, True, True, w) for w in tf) / sum(joint(True, True, rr, w) for rr in tf for w in tf)
    assert r(r_given_cs, 6) == 0.8 == SPR_R[True]
    # WetGrass below Rain: P(R = T | C = T, W = T) is not 0.8
    top = sum(joint(True, sp, True, True) for sp in tf)
    bottom = sum(joint(True, sp, rr, True) for sp in tf for rr in tf)
    assert (r(top / p_c(True), 4), r(bottom / p_c(True), 4)) == (0.7272, 0.7452)
    assert r(top / bottom, 3) == 0.976
    sprinkler_picture('bn1-conditional-independence.svg', 'Conditional independence in the sprinkler network: once Cloudy, '
                      'the parent of Rain, is known, Sprinkler (beside Rain) adds nothing: P(R = T given C = T, S = T) '
                      'stays 0.8. WetGrass (below Rain) still does: P(R = T given C = T, W = T) = 0.976.',
                      {'Cloudy', 'Rain'}, {'Cloudy': 'parent: known, C = T', 'Sprinkler': 'beside: drops out',
                                           'Rain': 'we ask about Rain', 'WetGrass': 'below: still counts'},
                      ['Cloudy known: P(R = T | C = T) = 0.8.',
                       'Add Sprinkler: P(R = T | C = T, S = T) = 0.8, no change.',
                       'Add WetGrass: P(R = T | C = T, W = T) = 0.976, it goes up.',
                       'Above and beside drop out; below does not.'])


ALARM_NODES = {'Burglary': (110, 40), 'Earthquake': (330, 40), 'Alarm': (220, 130)}
ALARM_EDGES = [('Burglary', 'Alarm'), ('Earthquake', 'Alarm')]
PB, PE = 0.001, 0.002
PA = {(True, True): 0.95, (True, False): 0.94, (False, True): 0.29, (False, False): 0.001}


def bn2_examples():
    pa = sum(PA[(b, e)] * (PB if b else 1 - PB) * (PE if e else 1 - PE) for b in (True, False) for e in (True, False))
    assert r(pa, 8) == 0.00251644
    pa_b = PA[(True, True)] * PE + PA[(True, False)] * (1 - PE)
    assert r(pa_b, 5) == 0.94002
    post = pa_b * PB / pa
    assert r(post, 3) == 0.374 and r(post, 4) == 0.3736
    s = Svg(440, 300, 'Bayesian network example 3, diagnosis: the alarm sounded, so how likely is a burglary? P(A given B) '
                      '= 0.95 × 0.002 + 0.94 × 0.998 = 0.94002, and P(A) = 0.00251644, so P(B given A) = 0.94002 × 0.001 '
                      '/ 0.00251644 ≈ 0.374')
    mk = arrow_defs(s)
    network(s, ALARM_NODES, ALARM_EDGES, set(ALARM_NODES), {'Burglary': 'before: 0.001  after: 0.374',
                                                           'Alarm': 'seen: A = T'}, mk, w=110)
    s.text(220, 210, 'P(A | B) = 0.95 × 0.002 + 0.94 × 0.998 = 0.94002', 11, INK, 'middle')
    s.text(220, 232, 'P(A) = 0.00251644 (from example 2)', 11, INK, 'middle')
    s.text(220, 260, 'P(B | A) = 0.94002 × 0.001 / 0.00251644 ≈ 0.374', 13, INK, 'middle', 'bold')
    s.text(220, 286, 'Most alarms are false: earthquakes and faults cause the rest.', 11, GREY)
    s.save('bn2-ex3-diagnosis.svg', OUT)

    cases = []
    for sv in (True, False):
        for rv in (True, False):
            psr = sum(p_c(c) * p_s(sv, c) * p_r(rv, c) for c in (True, False))
            cases.append((sv, rv, psr, SPR_W[(sv, rv)], psr * SPR_W[(sv, rv)]))
    assert [r(c[2], 6) for c in cases] == [0.09, 0.21, 0.41, 0.29]
    assert [r(c[4], 6) for c in cases] == [0.0891, 0.189, 0.369, 0.0]
    assert r(sum(c[4] for c in cases), 6) == 0.6471
    s = Svg(500, 300, 'Bayesian network example 4: P(WetGrass) by summing out. The four sprinkler-and-rain cases have '
                      'probabilities 0.09, 0.21, 0.41 and 0.29; times P(W given S, R) of 0.99, 0.9, 0.9 and 0 they give '
                      '0.0891, 0.189, 0.369 and 0, which add to 0.6471')
    x0 = 190
    s.text(250, 22, 'P(W = T) = sum over S and R of P(S, R) × P(W = T | S, R)', 12, INK, 'middle', 'bold')
    for i, (sv, rv, psr, pw, term) in enumerate(cases):
        y = 44 + i * 46
        lab = f'S = {"T" if sv else "F"}, R = {"T" if rv else "F"}'
        s.text(x0 - 10, y + 15, lab, 11, INK, 'end', 'bold')
        s.rect(x0, y, psr * 500, 20, '#dbeafe', PIX, 1)
        s.rect(x0, y, term * 500, 20, PIX)
        s.text(x0 + psr * 500 + 8, y + 15, f'{psr:.2f} × {pw:g} = {term:.4g}', 11, PIX, 'start', 'bold')
    s.text(250, 238, 'Light bar: P(S, R). Dark part: the share where the grass is wet.', 11, GREY)
    s.text(250, 266, 'P(W = T) = 0.0891 + 0.189 + 0.369 + 0 = 0.6471', 13, INK, 'middle', 'bold')
    s.text(250, 290, 'P(S, R) itself sums out Cloudy: e.g. S = T, R = T is 0.5 × 0.1 × 0.8 + 0.5 × 0.5 × 0.2 = 0.09', 10, GREY)
    s.save('bn2-ex4-sum-out.svg', OUT)


# ---------- Linear models ----------

def least_squares(xs, ys):
    n = len(xs)
    xb, yb = sum(xs) / n, sum(ys) / n
    sxy = sum((x - xb) * (y - yb) for x, y in zip(xs, ys))
    sxx = sum((x - xb) ** 2 for x in xs)
    w1 = sxy / sxx
    return xb, yb, sxy, sxx, w1, yb - w1 * xb


LM_X, LM_Y = [1, 2, 3, 4], [3, 5, 4, 8]


def lm_examples():
    xb, yb, sxy, sxx, w1, w0 = least_squares(LM_X, LM_Y)
    assert (xb, yb, sxy, sxx) == (2.5, 5, 7, 5) and (r(w1, 6), r(w0, 6)) == (1.4, 1.5)
    assert r(w0 + w1 * 5, 6) == 8.5
    s = Svg(440, 330, 'Linear models example 1: four points (1, 3), (2, 5), (3, 4), (4, 8). Their average point is (2.5, 5). '
                      'The least-squares slope is 7 / 5 = 1.4 and the intercept 5 − 1.4 × 2.5 = 1.5, so the line is '
                      'y = 1.5 + 1.4x, passing through the average point')
    p = Plot(s, 60, 20, 340, 230, (0, 5), (0, 10))
    p.axes('x', 'y', xticks=range(6), yticks=(0, 2, 4, 6, 8, 10))
    p.curve([(0, w0), (5, w0 + 5 * w1)], ORANGE, 2.4)
    for x, y in zip(LM_X, LM_Y):
        s.line(p.X(x), p.Y(y), p.X(x), p.Y(w0 + w1 * x), TRUE, 1.6, '3 3')
        p.dot(x, y, PIX, 6)
        s.text(p.X(x) + (8 if x > xb else -10), p.Y(y) - 6, f'({x}, {y})', 10, PIX, 'start' if x > xb else 'end', 'bold')
    p.dot(xb, yb, INK, 5)
    s.text(p.X(xb) + 6, p.Y(yb) - 12, 'average point (2.5, 5)', 10, INK, 'start', 'bold')
    s.text(p.X(4.9), p.Y(w0 + w1 * 4.9) - 10, 'y = 1.5 + 1.4x', 12, ORANGE, 'end', 'bold')
    s.text(220, 300, 'slope = 7 / 5 = 1.4    intercept = 5 − 1.4 × 2.5 = 1.5', 12, INK, 'middle', 'bold')
    s.text(220, 320, 'Red dashes: the misses. This line makes their squares as small as possible.', 10, GREY)
    s.save('lm-ex1-fit.svg', OUT)

    fit = [w0 + w1 * x for x in LM_X]
    other = [2 * x for x in LM_X]
    sse = lambda pred: sum((y - q) ** 2 for y, q in zip(LM_Y, pred))
    assert [r(v, 6) for v in fit] == [2.9, 4.3, 5.7, 7.1] and r(sse(fit), 6) == 4.2 and sse(other) == 6
    s = Svg(520, 320, 'Linear models example 2: the least-squares line y = 1.5 + 1.4x misses by 0.1, 0.7, −1.7 and 0.9, '
                      'squared total 4.2; the line y = 2x misses by 1, 1, −2 and 0, squared total 6; the least-squares '
                      'line has the smaller total, as it must')
    for k, (title, pred, col, tot) in enumerate((('y = 1.5 + 1.4x', fit, ORANGE, '4.2'), ('y = 2x', other, PIX, '6'))):
        p = Plot(s, 40 + k * 260, 30, 200, 180, (0, 5), (0, 10))
        p.axes('x', 'y', xticks=range(6), yticks=(0, 5, 10))
        s.text(40 + k * 260 + 100, 20, title, 12, col, 'middle', 'bold')
        p.curve([(0, pred[0] - (pred[1] - pred[0])), (5, pred[0] + 4 * (pred[1] - pred[0]))], col, 2)
        for x, y, q in zip(LM_X, LM_Y, pred):
            e = y - q
            side = abs(e) / 10 * 180                        # a square with the miss as its side
            top = min(p.Y(y), p.Y(q))
            s.rect(p.X(x), top, side, side, TRUE, opacity=0.25)
            p.dot(x, y, INK, 4.5)
        s.text(40 + k * 260 + 100, 272, f'sum of squared misses = {tot}', 12, col, 'middle', 'bold')
    s.text(260, 304, 'Each pink square has the miss as its side. Least squares makes their total area smallest.', 11)
    s.save('lm-ex2-compare.svg', OUT)

    rained, plates = [0, 0, 1, 0, 1, 0], [70, 74, 57, 72, 55, 68]
    xb, yb, sxy, sxx, w1, w0 = least_squares(rained, plates)
    assert r(xb, 6) == r(1 / 3, 6) and yb == 66 and r(sxy, 6) == -20 and r(sxx, 6) == r(4 / 3, 6)
    assert r(w1, 6) == -15 and r(w0, 6) == 71

    z = 0.5 * 2 + (-1) * 3 + 0.2
    prob = 1 / (1 + math.exp(-z))
    assert r(z, 6) == -1.8 and r(math.exp(1.8), 3) == 6.050 and r(prob, 3) == 0.142
    s = Svg(470, 320, 'Linear models example 4: logistic regression with w1 = 0.5, w2 = −1, b = 0.2 and x = (2, 3) gives '
                      'z = −1.8; the sigmoid of −1.8 is about 0.142, below 0.5, so it predicts class 0')
    p = Plot(s, 60, 20, 380, 220, (-6, 6), (0, 1))
    p.axes('z', 'σ(z)', xticks=(-6, -4, -2, 0, 2, 4, 6), yticks=(0, 0.5, 1))
    p.curve([(t / 10, 1 / (1 + math.exp(-t / 10))) for t in range(-60, 61)], PIX, 2.2)
    s.line(p.X(-6), p.Y(0.5), p.X(6), p.Y(0.5), GREY, 1.2, '6 4')
    s.line(p.X(z), p.Y(0), p.X(z), p.Y(prob), ORANGE, 1.2, '4 3')
    p.dot(z, prob, ORANGE, 7)
    s.text(p.X(z) - 10, p.Y(prob) - 10, 'z = −1.8 → 0.142', 12, ORANGE, 'end', 'bold')
    s.text(p.X(5.8), p.Y(0.5) - 6, 'threshold 0.5', 11, GREY, 'end', 'bold')
    s.text(235, 290, 'z = 0.5 × 2 + (−1) × 3 + 0.2 = −1.8    σ(−1.8) = 1 / (1 + e^1.8) ≈ 0.142', 11, INK, 'middle', 'bold')
    s.text(235, 310, 'Below 0.5, so class 0. A negative z always lands below the line.', 11, GREY)
    s.save('lm-ex4-logistic.svg', OUT)

    alpha = 0.1
    a_sse, a_w, b_sse, b_w = 10, (3, 0.1), 8, (8, -6)
    a_pen, b_pen = alpha * sum(w * w for w in a_w), alpha * sum(w * w for w in b_w)
    assert r(a_pen, 6) == 0.901 and r(b_pen, 6) == 10 and r(a_sse + a_pen, 6) == 10.901 and b_sse + b_pen == 18
    s = Svg(480, 250, 'Linear models example 5, ridge: model A has squared error 10 and weights 3 and 0.1, model B has '
                      'squared error 8 and weights 8 and −6; with alpha 0.1 the penalties are 0.901 and 10, so the ridge '
                      'totals are 10.901 for A and 18 for B, and ridge prefers A')
    for i, (lab, sse_, pen, tot) in enumerate((('A: weights (3, 0.1)', a_sse, a_pen, 10.901),
                                              ('B: weights (8, −6)', b_sse, b_pen, 18))):
        y = 40 + i * 70
        s.text(160, y + 20, lab, 12, INK, 'end', 'bold')
        s.rect(170, y, sse_ * 14, 30, PIX)
        s.rect(170 + sse_ * 14, y, pen * 14, 30, ORANGE)
        s.text(170 + (sse_ + pen) * 14 + 8, y + 20, f'{sse_} + {pen:g} = {tot:g}', 12, INK, 'start', 'bold')
    s.text(240, 196, 'Blue: squared error. Orange: α × sum of squared weights (α = 0.1).', 11, GREY)
    s.text(240, 224, 'Plain least squares picks B (8 < 10). Ridge picks A (10.901 < 18).', 12, INK, 'middle', 'bold')
    s.save('lm-ex5-ridge.svg', OUT)


# ---------- Kernel machines ----------

def km_examples():
    a = [-1.2, -0.6, 0, 0.5, 1.1]
    b = [-3, -2.4, -2, 2.1, 2.6, 3.1]
    assert r(max(x * x for x in a), 6) == 1.44 and r(min(x * x for x in b), 6) == 4
    s = Svg(470, 350, 'Kernel machines example 1: mapping x to (x, x²). Class A points −1.2, −0.6, 0, 0.5 and 1.1 rise to at '
                      'most 1.44; class B points −3, −2.4, −2, 2.1, 2.6 and 3.1 rise to at least 4, so the flat line x² = 2.5 '
                      'separates them')
    p = Plot(s, 60, 20, 380, 240, (-3.5, 3.5), (0, 10))
    p.axes('x', 'x²', xticks=(-3, -2, -1, 0, 1, 2, 3), yticks=(0, 2, 4, 6, 8, 10))
    p.curve([(t / 10, (t / 10) ** 2) for t in range(-32, 33)], '#d1d5db', 1)
    s.line(p.X(-3.5), p.Y(2.5), p.X(3.5), p.Y(2.5), ACCENT, 2, '6 4')
    s.text(p.X(3.4), p.Y(2.5) - 6, 'x² = 2.5 separates them', 11, ACCENT, 'end', 'bold')
    for x in a:
        p.dot(x, x * x, ORANGE, 6)
    for x in b:
        p.dot(x, x * x, PIX, 6)
        s.text(p.X(x), p.Y(x * x) - 9, f'{x * x:.2f}'.rstrip('0').rstrip('.'), 9, PIX, 'middle', 'bold')
    s.text(p.X(0), p.Y(1.44) - 14, 'A: at most 1.44', 10, ORANGE, 'middle', 'bold')
    s.text(235, 318, 'On the line alone, no single cut works: B is on both sides of A.', 11)
    s.text(235, 338, 'Lifted by x², every A is below 1.44 and every B above 4.', 11, INK, 'middle', 'bold')
    s.save('km-ex1-lift.svg', OUT)

    x, y = (1, 2), (3, 1)
    phi = lambda v: (v[0] ** 2, math.sqrt(2) * v[0] * v[1], v[1] ** 2)
    explicit = sum(p_ * q for p_, q in zip(phi(x), phi(y)))
    kern = (x[0] * y[0] + x[1] * y[1]) ** 2
    assert r(explicit, 9) == 25 and kern == 25
    s = Svg(500, 260, 'Kernel machines example 2, the kernel trick checked: for x = (1, 2) and y = (3, 1), mapping to three '
                      'features gives (1, 2√2, 4) and (9, 3√2, 1), whose dot product is 9 + 12 + 4 = 25; the kernel (x · y)² '
                      'gives (3 + 2)² = 25 with no mapping')
    for k, (head, rows, col) in enumerate((('The long way: map, then dot', ['φ(x) = (1, 2√2, 4)', 'φ(y) = (9, 3√2, 1)',
                                                                          '1×9 + 2√2×3√2 + 4×1', '= 9 + 12 + 4 = 25'], PIX),
                                          ('The kernel: dot, then square', ['x · y = 1×3 + 2×1 = 5', '', '(x · y)² = 5²',
                                                                           '= 25'], ACCENT))):
        x0 = 20 + k * 245
        s.rect(x0, 20, 225, 170, '#ffffff', col, 1.6)
        s.text(x0 + 112, 44, head, 12, col, 'middle', 'bold')
        for j, row in enumerate(rows):
            s.text(x0 + 112, 80 + j * 28, row, 12, INK, 'middle', 'bold' if j == 3 else 'normal')
    s.text(250, 222, 'Same answer, 25. The kernel never builds the three new features.', 12, INK, 'middle', 'bold')
    s.text(250, 246, 'With thousands of features, skipping the mapping is what makes it fast.', 11, GREY)
    s.save('km-ex2-trick.svg', OUT)

    gamma, base = 0.5, (1, 1)
    pts = [(1, 1), (2, 1), (3, 3)]
    vals = [math.exp(-gamma * math.dist(base, q) ** 2) for q in pts]
    assert r(vals[0], 6) == 1 and r(vals[1], 3) == 0.607 and r(vals[2], 4) == 0.0183
    s = Svg(470, 320, 'Kernel machines example 3, the RBF kernel with gamma 0.5 measured from (1, 1): to itself it is 1; to '
                      '(2, 1), squared distance 1, it is e to the −0.5, about 0.607; to (3, 3), squared distance 8, it is e '
                      'to the −4, about 0.018')
    p = Plot(s, 60, 20, 380, 220, (0, 9), (0, 1.05))
    p.axes('squared distance ‖x − y‖²', 'K(x, y)', xticks=(0, 1, 2, 4, 6, 8), yticks=(0, 0.5, 1))
    p.curve([(t / 10, math.exp(-gamma * t / 10)) for t in range(0, 91)], PIX, 2.2)
    for d2, v, lab in ((0, vals[0], '(1, 1) itself: 1'), (1, vals[1], '(2, 1): 0.607'), (8, vals[2], '(3, 3): 0.018')):
        p.dot(d2, v, ORANGE, 6)
        s.text(p.X(d2) + 10, p.Y(v) - 8, lab, 11, ORANGE, 'start' if d2 < 8 else 'end', 'bold')
    s.text(235, 290, 'K = e^(−0.5 × squared distance). Near points score close to 1, far points close to 0.', 11)
    s.text(235, 310, 'So the RBF kernel is a similarity score.', 11, GREY)
    s.save('km-ex3-rbf.svg', OUT)

    w, bb = (1, 1), -6
    f = lambda q: w[0] * q[0] + w[1] * q[1] + bb
    tests = [(2, 2), (4, 5), (3, 3.5)]
    assert [f(q) for q in tests] == [-2, 3, 0.5]
    assert r(2 / math.hypot(*w), 3) == 1.414
    s = Svg(440, 410, 'Kernel machines example 4, the SVM decision rule f(x) = x1 + x2 − 6: (2, 2) gives −2, class A; '
                      '(4, 5) gives 3, class B; (3, 3.5) gives 0.5, class B but inside the margin. The margin lines are '
                      'f = −1 and f = 1, and the margin width is 2 / √2 ≈ 1.414')
    p = Plot(s, 50, 20, 340, 340 * 6.5 / 7, (0, 7), (0, 6.5))
    p.axes('feature 1', 'feature 2', xticks=range(8), yticks=range(7))
    for c, col, lab in ((5, FAINT, 'f = −1'), (7, FAINT, 'f = +1'), (6, TRUE, 'f = 0')):
        p.curve([(max(0, c - 6.5), min(6.5, c)), (min(7, c), max(0, c - 7))], col, 2.4 if c == 6 else 1.4,
                dash=None if c == 6 else '6 4')
        s.text(p.X(max(0, c - 6.5)) + 6, p.Y(min(6.5, c)) + 14, lab, 10, GREY if c != 6 else TRUE, 'start', 'bold')
    for q, col in zip(tests, (ORANGE, PIX, PIX)):
        p.dot(*q, col, 7)
        s.text(p.X(q[0]) + 10, p.Y(q[1]) + 4, f'{q}: f = {f(q):g}', 11, col, 'start', 'bold')
    s.text(220, 400, 'f < 0: class A. f > 0: class B. Margin width = 2 / ‖w‖ = 2 / √2 ≈ 1.414.', 11, INK, 'middle', 'bold')
    s.save('km-ex4-svm.svg', OUT)


def quiz_checks():
    # Bayesian Networks 1
    assert r(0.4 * 0.7 + 0.6 * 0.1, 6) == 0.34 and r(0.28 / 0.34, 4) == 0.8235
    # Bayesian Networks 2
    pa = 0.00251644
    pa_e = 0.95 * 0.001 + 0.29 * 0.999
    assert r(pa_e, 5) == 0.29066 and r(pa_e * 0.002 / pa, 3) == 0.231
    assert r(0.09 * 0.99 + 0.41 * 0.9, 4) == 0.4581 and r(0.4581 / 0.6471, 3) == 0.708
    # Linear models
    xb, yb, sxy, sxx, w1, w0 = least_squares([1, 2, 3], [2, 4, 9])
    assert (w1, w0) == (3.5, -2)
    assert 12 + 0.5 * (2 ** 2 + 1 ** 2) == 14.5
    # Kernel machines
    assert 2 * 3 + (-1) * 4 == 2 and (1 * 2 + 2 * 0 + 1) ** 2 == 9
    assert r(math.exp(-1 * 2), 4) == 0.1353
    assert 2 * 1 - 1 * 4 + 1 == -1 and 2 / math.hypot(3, 4) == 0.4


if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    bn1_examples()
    bn1_independence()
    bn2_examples()
    lm_examples()
    km_examples()
    quiz_checks()
    print('Batch 3 example pictures written to', OUT)
