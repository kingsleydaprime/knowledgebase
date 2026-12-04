"""Draw the pictures for the KNN worked examples (K-Nearest Neighbours 1 and 2).

    python3 scripts/diagrams/ml_knn_examples.py      # run from the vault root

Each function runs KNN on the example's own numbers, asserts the numbers the
lesson prints, then draws. If an assert fails, the lesson is wrong: fix the
lesson, not the picture. Output: machine-learning/images/knn-*.svg.
"""
import math
import os
import sys
from collections import Counter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from machine_learning import ORANGE, OUT, Plot  # noqa: E402
from svgkit import INK, PIX, ACCENT, Svg  # noqa: E402

GREY = '#6b7280'
FAINT = '#9ca3af'


def r2(v):
    return round(v, 2)


def nearest(train, q, k):
    """train: list of (point, label). Returns the k nearest as (distance, point, label)."""
    ranked = sorted((math.dist(p, q), p, c) for p, c in train)
    return ranked[:k]


def class_plot(s, train, q, near, xr, yr, top=20, qlabel=(-10, -10, 'end')):
    """Scatter of classes A (orange) and B (blue), the new point, and lines to its neighbours.
    Both axes use the same scale, so a distance ring is a true circle."""
    h = 360 * (yr[1] - yr[0]) / (xr[1] - xr[0])
    p = Plot(s, 50, top, 360, h, xr, yr)
    p.axes('feature 1', 'feature 2', xticks=range(xr[0], xr[1] + 1), yticks=range(yr[0], yr[1] + 1))
    near_pts = {pt for _, pt, _ in near}
    for (x, y), c in train:
        d = math.dist((x, y), q)
        hit = (x, y) in near_pts
        s.line(p.X(q[0]), p.Y(q[1]), p.X(x), p.Y(y), ACCENT if hit else FAINT, 2 if hit else 1, None if hit else '4 4')
        mx, my = (q[0] + x) / 2, (q[1] + y) / 2
        s.text(p.X(mx) + 4, p.Y(my) - 6, f'{d:.2f}'.rstrip('0').rstrip('.'), 11, ACCENT if hit else GREY, 'start', 'bold')
    for (x, y), c in train:
        p.dot(x, y, ORANGE if c == 'A' else PIX, 6)
        above = y > q[1]
        s.text(p.X(x), p.Y(y) + (-16 if above else 22), f'({x}, {y}) {c}', 10, ORANGE if c == 'A' else PIX, 'middle', 'bold')
        if (x, y) in near_pts:
            s.add(f'<circle cx="{p.X(x):.1f}" cy="{p.Y(y):.1f}" r="11" fill="none" stroke="{INK}" stroke-width="1.5"/>')
    p.dot(q[0], q[1], GREY, 7)
    dx, dy, anchor = qlabel
    s.text(p.X(q[0]) + dx, p.Y(q[1]) + dy, f'new {q}', 11, INK, anchor, 'bold')
    return p


# ---------- KNN 1: classification ----------

EX1_TRAIN = [((1, 1), 'A'), ((2, 4), 'A'), ((5, 3), 'B'), ((6, 5), 'B')]
EX1_Q = (3, 3)


def ex1_k1():
    d2 = {p: (p[0] - EX1_Q[0]) ** 2 + (p[1] - EX1_Q[1]) ** 2 for p, _ in EX1_TRAIN}
    assert d2 == {(1, 1): 8, (2, 4): 2, (5, 3): 4, (6, 5): 13}
    near = nearest(EX1_TRAIN, EX1_Q, 1)
    assert [r2(d) for d, _, _ in nearest(EX1_TRAIN, EX1_Q, 4)] == [1.41, 2.0, 2.83, 3.61]
    assert near[0][1:] == ((2, 4), 'A')
    s = Svg(440, 400, 'Example 1, K = 1: the new point (3, 3) and its distance to four training points: 1.41 to (2, 4) '
                      'class A, 2 to (5, 3) class B, 2.83 to (1, 1) class A and 3.61 to (6, 5) class B; the nearest is '
                      '(2, 4), so the prediction is A')
    class_plot(s, EX1_TRAIN, EX1_Q, near, (0, 7), (0, 6))
    s.text(220, 392, 'K = 1: the single nearest point is (2, 4), class A. Prediction: A.', 12)
    s.save('knn-ex1-k1.svg', OUT)


EX2_TRAIN = [((4, 2), 'A'), ((1, 1), 'A'), ((5, 4), 'B'), ((3, 5), 'B'), ((6, 1), 'B')]
EX2_Q = (4, 3)


def ex2_k_changes():
    ranked = nearest(EX2_TRAIN, EX2_Q, 5)
    assert [(r2(d), c) for d, _, c in ranked] == [(1.0, 'A'), (1.41, 'B'), (2.24, 'B'), (2.83, 'B'), (3.61, 'A')]
    assert ranked[0][2] == 'A'
    votes = Counter(c for _, _, c in ranked[:3])
    assert votes == Counter({'B': 2, 'A': 1})
    s = Svg(440, 412, 'Example 2, K changes the answer: the new point (4, 3); with K = 1 the nearest point (4, 2) is class A, '
                      'so it predicts A; with K = 3 the three nearest are A at 1, B at 1.41 and B at 2.24, so the vote '
                      'is 2 B to 1 A and it predicts B')
    p = class_plot(s, EX2_TRAIN, EX2_Q, ranked[:3], (0, 7), (0, 6))
    for k, (d, _, _), dash in ((1, ranked[0], '2 3'), (3, ranked[2], '6 4')):
        rad = d / 7 * 360 + 7
        s.add(f'<circle cx="{p.X(EX2_Q[0]):.1f}" cy="{p.Y(EX2_Q[1]):.1f}" r="{rad:.1f}" fill="none" stroke="{GREY}" '
              f'stroke-width="1.2" stroke-dasharray="{dash}"/>')
    s.text(220, 382, 'K = 1 (small ring): only (4, 2), class A. Prediction: A.', 12)
    s.text(220, 402, 'K = 3 (big ring): A, B, B. Vote 2 to 1. Prediction: B.', 12)
    s.save('knn-ex2-k-changes.svg', OUT)


EX3_TRAIN = [('P1', (1, 0, 5), 'setosa'), ('P2', (2, 1, 5), 'setosa'), ('P3', (4, 1, 6), 'versicolor'),
             ('P4', (5, 2, 6), 'versicolor'), ('P5', (6, 2, 6), 'virginica'), ('P6', (7, 3, 7), 'virginica')]
EX3_Q = (5, 2, 4)
EX3_COL = {'setosa': ORANGE, 'versicolor': PIX, 'virginica': '#7c3aed'}


def ex3_squared():
    d2 = {n: sum((a - b) ** 2 for a, b in zip(p, EX3_Q)) for n, p, _ in EX3_TRAIN}
    assert d2 == {'P1': 21, 'P2': 11, 'P3': 6, 'P4': 4, 'P5': 5, 'P6': 14}
    order = sorted(EX3_TRAIN, key=lambda t: d2[t[0]])
    # ranking by squared distance gives the same order as ranking by distance
    assert [n for n, _, _ in order] == [n for n, _, _ in sorted(EX3_TRAIN, key=lambda t: math.dist(t[1], EX3_Q))]
    top3 = order[:3]
    assert [n for n, _, _ in top3] == ['P4', 'P5', 'P3']
    assert [r2(math.sqrt(d2[n])) for n, _, _ in top3] == [2.0, 2.24, 2.45]
    votes = Counter(c for _, _, c in top3)
    assert votes == Counter({'versicolor': 2, 'virginica': 1})
    s = Svg(460, 330, 'Example 3, three features: squared distances from the new flower (5, 2, 4) to six flowers, smallest '
                      'first: P4 4 versicolor, P5 5 virginica, P3 6 versicolor, P2 11 setosa, P6 14 virginica, P1 21 setosa; '
                      'the three smallest vote 2 versicolor to 1 virginica, so the prediction is versicolor')
    x0, y0, bh, gap, scale = 150, 30, 26, 12, 12
    for i, (n, pt, c) in enumerate(order):
        y = y0 + i * (bh + gap)
        w = d2[n] * scale
        s.rect(x0, y, w, bh, EX3_COL[c], opacity=1 if i < 3 else 0.35)
        s.text(x0 - 8, y + 17, f'{n} {pt}', 11, INK, 'end', 'bold')
        s.text(x0 + w + 6, y + 17, f'{d2[n]}  {c}', 11, EX3_COL[c], 'start', 'bold')
    ycut = y0 + 3 * (bh + gap) - gap / 2
    s.line(20, ycut, 440, ycut, INK, 1.4, '6 4')
    s.text(440, ycut - 4, 'K = 3 stops here', 11, INK, 'end', 'bold')
    s.text(230, 280, 'Bars are squared distances. No square root needed to rank them.', 11)
    s.text(230, 300, 'Top 3: versicolor, virginica, versicolor. Prediction: versicolor.', 12)
    s.save('knn-ex3-squared.svg', OUT)


EX4_TRAIN = [((2, 3), 'A'), ((3, 5), 'B'), ((1, 1), 'A'), ((6, 3), 'B')]
EX4_Q = (3, 3)


def ex4_tie():
    ranked = nearest(EX4_TRAIN, EX4_Q, 4)
    assert [(r2(d), c) for d, _, c in ranked] == [(1.0, 'A'), (2.0, 'B'), (2.83, 'A'), (3.0, 'B')]
    assert Counter(c for _, _, c in ranked[:2]) == Counter({'A': 1, 'B': 1})
    assert Counter(c for _, _, c in ranked[:3]) == Counter({'A': 2, 'B': 1})
    s = Svg(440, 412, 'Example 4, a tie: the new point (3, 3); with K = 2 the two nearest are A at 1 and B at 2, a 1 to 1 tie; '
                      'with K = 3 the next nearest, A at 2.83, breaks it, so the prediction is A')
    p = class_plot(s, EX4_TRAIN, EX4_Q, ranked[:3], (0, 7), (0, 6), qlabel=(10, 22, 'start'))
    for d, dash in ((ranked[1][0], '2 3'), (ranked[2][0], '6 4')):
        s.add(f'<circle cx="{p.X(EX4_Q[0]):.1f}" cy="{p.Y(EX4_Q[1]):.1f}" r="{d / 7 * 360 + 7:.1f}" fill="none" '
              f'stroke="{GREY}" stroke-width="1.2" stroke-dasharray="{dash}"/>')
    s.text(220, 382, 'K = 2 (small ring): one A, one B. A tie, no answer.', 12)
    s.text(220, 402, 'K = 3 (big ring): A, B, A. Vote 2 to 1. Prediction: A.', 12)
    s.save('knn-ex4-tie.svg', OUT)


# ---------- KNN 2: regression ----------

HOUSES = [(40, 70), (55, 90), (62, 100), (70, 120), (78, 140), (90, 150), (105, 175), (120, 190)]


def reg_ex1_table():
    q = 70.5
    dist = {x: abs(x - q) for x, _ in HOUSES}
    assert dist == {40: 30.5, 55: 15.5, 62: 8.5, 70: 0.5, 78: 7.5, 90: 19.5, 105: 34.5, 120: 49.5}
    near = sorted(HOUSES, key=lambda h: dist[h[0]])[:3]
    assert near == [(70, 120), (78, 140), (62, 100)]
    assert sum(y for _, y in near) / 3 == 120


DELIVERY = [(1, 10), (2, 14), (3, 15), (5, 25), (6, 30), (8, 41)]
DQ = 4.2


def reg_ex2_k():
    dist = {x: r2(abs(x - DQ)) for x, _ in DELIVERY}
    assert dist == {1: 3.2, 2: 2.2, 3: 1.2, 5: 0.8, 6: 1.8, 8: 3.8}
    order = sorted(DELIVERY, key=lambda d: abs(d[0] - DQ))
    assert [x for x, _ in order] == [5, 3, 6, 2, 1, 8]
    preds = {k: sum(y for _, y in order[:k]) / k for k in (1, 3, 6)}
    assert preds[1] == 25 and r2(preds[3]) == 23.33 and preds[6] == 22.5
    s = Svg(480, 340, 'Example 2, KNN regression for delivery time at 4.2 km: K = 1 predicts 25 minutes, K = 3 predicts '
                      '23.33, and K = 6, every point, predicts 22.5, the average of all six')
    p = Plot(s, 70, 20, 380, 230, (0, 9), (0, 45))
    p.axes('distance (km)', 'delivery time (min)', xticks=range(10), yticks=(0, 10, 20, 30, 40))
    near3 = order[:3]
    for x, y in DELIVERY:
        p.dot(x, y, PIX, 5.5)
        s.text(p.X(x) + (14 if (x, y) in near3 else 8), p.Y(y) + 4, str(y), 10, PIX, 'start', 'bold')
        if (x, y) in near3:
            s.add(f'<circle cx="{p.X(x):.1f}" cy="{p.Y(y):.1f}" r="10" fill="none" stroke="{INK}" stroke-width="1.4"/>')
    s.line(p.X(DQ), p.Y(0), p.X(DQ), p.Y(44), FAINT, 1.2, '4 4')
    s.text(p.X(DQ), p.Y(44) - 4, 'new order, 4.2 km', 11, INK, 'middle', 'bold')
    for k, col, dash in ((1, GREY, '2 3'), (3, ORANGE, None), (6, ACCENT, '6 4')):
        s.line(p.X(0.3), p.Y(preds[k]), p.X(8.7), p.Y(preds[k]), col, 1.6, dash)
    for i, (k, col, dash, label) in enumerate(((1, GREY, '2 3', 'K = 1: 25'), (3, ORANGE, None, 'K = 3: 23.33'),
                                               (6, ACCENT, '6 4', 'K = 6: 22.5, the average of all six'))):
        ly = p.Y(43) + i * 18
        s.line(p.X(0.4), ly, p.X(1.1), ly, col, 1.6, dash)
        s.text(p.X(1.2), ly + 4, label, 11, col, 'start', 'bold')
    s.text(240, 330, 'Circled: the 3 nearest (5 km, 3 km, 6 km). Bigger K flattens towards the overall average.', 11)
    s.save('knn-reg-ex2-k.svg', OUT)


ORDERS = [((1, 1), 12), ((2, 3), 18), ((4, 2), 22), ((3, 4), 20), ((5, 5), 30), ((6, 1), 26)]
OQ = (3, 2)


def reg_ex3_two_features():
    d2 = {p: (p[0] - OQ[0]) ** 2 + (p[1] - OQ[1]) ** 2 for p, _ in ORDERS}
    assert d2 == {(1, 1): 5, (2, 3): 2, (4, 2): 1, (3, 4): 4, (5, 5): 13, (6, 1): 10}
    order = sorted(ORDERS, key=lambda o: d2[o[0]])
    top3 = order[:3]
    assert [p for p, _ in top3] == [(4, 2), (2, 3), (3, 4)]
    assert sum(y for _, y in top3) / 3 == 20
    s = Svg(440, 412, 'Example 3, two features: a new order 3 km away with 2 plates; its three nearest past orders are '
                      '(4, 2) at distance 1 taking 22 minutes, (2, 3) at 1.41 taking 18, and (3, 4) at 2 taking 20; '
                      'the prediction is their average, 20 minutes')
    p = Plot(s, 50, 20, 360, 360 * 6 / 7, (0, 7), (0, 6))   # equal scales
    p.axes('distance (km)', 'plates in the order', xticks=range(8), yticks=range(7))
    hits = {pt for pt, _ in top3}
    for pt, y in ORDERS:
        hit = pt in hits
        s.line(p.X(OQ[0]), p.Y(OQ[1]), p.X(pt[0]), p.Y(pt[1]), ACCENT if hit else FAINT, 2 if hit else 1, None if hit else '4 4')
        p.dot(*pt, PIX, 6)
        s.text(p.X(pt[0]) + 10, p.Y(pt[1]) - 8, f'{y} min', 11, PIX, 'start', 'bold')
        if hit:
            s.add(f'<circle cx="{p.X(pt[0]):.1f}" cy="{p.Y(pt[1]):.1f}" r="11" fill="none" stroke="{INK}" stroke-width="1.5"/>')
    p.dot(*OQ, GREY, 7)
    s.text(p.X(OQ[0]) - 10, p.Y(OQ[1]) + 20, 'new (3, 2)', 11, INK, 'end', 'bold')
    s.text(220, 402, 'Nearest 3 took 22, 18 and 20 min. Prediction: 60 / 3 = 20 min.', 12)
    s.save('knn-reg-ex3-2d.svg', OUT)


ACTUAL = [20, 30, 40]
PRED = [22, 27, 41]


def reg_ex4_r2():
    mean = sum(ACTUAL) / len(ACTUAL)
    ss_res = sum((a - p) ** 2 for a, p in zip(ACTUAL, PRED))
    ss_tot = sum((a - mean) ** 2 for a in ACTUAL)
    assert mean == 30 and ss_res == 14 and ss_tot == 200
    assert r2(1 - ss_res / ss_tot) == 0.93
    s = Svg(480, 340, 'Example 4, R squared by hand: actual times 20, 30, 40 and KNN predictions 22, 27, 41; the model '
                      'misses by 2, 3 and 1 (squared total 14) while always guessing the mean 30 misses by 10, 0 and 10 '
                      '(squared total 200), so R squared = 1 minus 14 over 200 = 0.93')
    p = Plot(s, 70, 20, 380, 230, (0.4, 3.6), (10, 45))
    p.axes('test order', 'delivery time (min)', xticks=(1, 2, 3), yticks=(10, 20, 30, 40))
    s.line(p.X(0.5), p.Y(mean), p.X(3.5), p.Y(mean), GREY, 1.4, '6 4')
    s.text(p.X(3.5), p.Y(mean) - 6, 'mean = 30', 11, GREY, 'end', 'bold')
    for i, (a, pr) in enumerate(zip(ACTUAL, PRED), start=1):
        s.line(p.X(i - 0.08), p.Y(a), p.X(i - 0.08), p.Y(mean), FAINT, 3)
        s.line(p.X(i + 0.08), p.Y(a), p.X(i + 0.08), p.Y(pr), ORANGE, 3)
        p.dot(i, a, INK, 5.5)
        s.add(f'<rect x="{p.X(i + 0.08) - 5:.1f}" y="{p.Y(pr) - 5:.1f}" width="10" height="10" fill="{PIX}"/>')
        s.text(p.X(i) - 26, p.Y(a) + 4, f'{a}', 11, INK, 'end', 'bold')
        s.text(p.X(i + 0.08) + 10, p.Y(pr) + 4, f'{pr}', 11, PIX, 'start', 'bold')
    s.text(240, 300, 'Dots: actual. Squares: KNN prediction. Orange: model miss. Grey: miss of the mean.', 11)
    s.text(240, 322, 'R² = 1 − (2² + 3² + 1²) / (10² + 0² + 10²) = 1 − 14/200 = 0.93', 12, INK, 'middle', 'bold')
    s.save('knn-reg-ex4-r2.svg', OUT)


def quiz_checks():
    """The worked-problem quiz answers in both lessons (no pictures, only asserts)."""
    # KNN 1
    assert math.dist((1, 3), (7, 11)) == 10
    q2 = [((1, 2), 'A'), ((2, 5), 'A'), ((4, 3), 'B'), ((6, 1), 'B')]
    assert nearest(q2, (3, 2), 1)[0][2] == 'B' and r2(nearest(q2, (3, 2), 1)[0][0]) == 1.41
    q3 = [((4, 4), 'A'), ((7, 6), 'A'), ((5, 7), 'B'), ((2, 5), 'B'), ((8, 8), 'B')]
    assert [(r2(d), c) for d, _, c in nearest(q3, (5, 5), 5)] == [(1.41, 'A'), (2.0, 'B'), (2.24, 'A'), (3.0, 'B'), (4.24, 'B')]
    assert math.dist((2, 4, 1), (5, 0, 1)) == 5
    labels = ['A', 'B', 'A', 'B', 'A']                      # sorted by distance 1.0, 1.4, 2.0, 2.2, 3.1
    assert Counter(labels[:4]) == Counter({'A': 2, 'B': 2}) and Counter(labels).most_common(1)[0] == ('A', 3)
    # KNN 2
    rent = [(30, 100), (45, 150), (50, 160), (70, 220)]
    near = sorted(rent, key=lambda r: abs(r[0] - 48))[:2]
    assert near == [(50, 160), (45, 150)] and sum(y for _, y in near) / 2 == 155
    pts = [((1, 2), 10), ((2, 4), 16), ((3, 3), 14), ((5, 1), 20), ((0, 0), 6)]
    d2 = [(p[0] - 2) ** 2 + (p[1] - 2) ** 2 for p, _ in pts]
    assert d2 == [1, 4, 2, 10, 8]
    top = sorted(pts, key=lambda t: math.dist(t[0], (2, 2)))[:3]
    assert round(sum(y for _, y in top) / 3, 4) == 13.3333
    assert sum(y for _, y in pts) / 5 == 13.2
    for actual, pred, want in (([10, 20, 30], [12, 18, 30], 0.96), ([4, 6, 8], [8, 6, 4], -3)):
        m = sum(actual) / 3
        got = 1 - sum((a - p) ** 2 for a, p in zip(actual, pred)) / sum((a - m) ** 2 for a in actual)
        assert round(got, 6) == want


if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    ex1_k1()
    ex2_k_changes()
    ex3_squared()
    ex4_tie()
    reg_ex1_table()
    reg_ex2_k()
    reg_ex3_two_features()
    reg_ex4_r2()
    quiz_checks()
    print('KNN example pictures written to', OUT)
