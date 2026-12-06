"""Draw the pictures for the extra worked examples in the classical ML lessons
(Distance Measures, Learning Vector Quantization, Decision Trees 1).

    python3 scripts/diagrams/ml_more_examples.py      # run from the vault root

Each function computes its example's numbers, asserts what the lesson prints,
then draws. If an assert fails, the lesson is wrong: fix the lesson, not the
picture. Output: machine-learning/images/*.svg. The KNN examples live in
ml_knn_examples.py.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from machine_learning import ORANGE, OUT, Plot, arrow_defs, vec  # noqa: E402
from svgkit import INK, PIX, ACCENT, TRUE, Svg  # noqa: E402

GREY = '#6b7280'
FAINT = '#9ca3af'
PURPLE = '#7c3aed'


def r(v, n=2):
    return round(v, n)


def entropy(counts):
    n = sum(counts)
    return -sum(c / n * math.log2(c / n) for c in counts if c)


# ---------- Distance Measures ----------

def minkowski(p, q, k):
    return sum(abs(a - b) ** k for a, b in zip(p, q)) ** (1 / k)


def dist_ex2_three_features():
    p, q = (1, -2, 4), (3, 1, -2)
    diffs = [abs(a - b) for a, b in zip(p, q)]
    assert diffs == [2, 3, 6] and math.dist(p, q) == 7 and sum(diffs) == 11
    s = Svg(460, 250, 'Distance example 2: between (1, −2, 4) and (3, 1, −2) the differences are 2, 3 and 6. Squared they '
                      'are 4, 9 and 36, which add to 49, so the Euclidean distance is 7; added as they are, the Manhattan '
                      'distance is 11')
    x0, y0, bh, gap, scale = 170, 30, 30, 14, 6.5
    for i, (name, d) in enumerate(zip(('feature 1', 'feature 2', 'feature 3'), diffs)):
        y = y0 + i * (bh + gap)
        s.rect(x0, y, d * d * scale, bh, PIX, opacity=0.85)
        s.rect(x0, y + bh - 8, d * scale, 8, ORANGE)
        qs = f'({q[i]})'.replace('-', '−') if q[i] < 0 else str(q[i])
        s.text(x0 - 8, y + 20, f'{name}: |{p[i]} − {qs}| = {d}'.replace('|-', '|−'), 11, INK, 'end', 'bold')
        s.text(x0 + d * d * scale + 6, y + 20, f'{d}² = {d * d}', 11, PIX, 'start', 'bold')
    s.text(230, 190, 'Blue bars: squares, 4 + 9 + 36 = 49, Euclidean = √49 = 7', 12, PIX, 'middle', 'bold')
    s.text(230, 212, 'Orange strips: plain differences, 2 + 3 + 6 = 11 = Manhattan', 12, ORANGE, 'middle', 'bold')
    s.text(230, 238, 'Squaring makes the biggest difference (6) count the most.', 11)
    s.save('dist-ex2-three-features.svg', OUT)


def dist_ex3_minkowski():
    p, q = (0, 0), (3, 4)
    vals = {k: minkowski(p, q, k) for k in (1, 2, 3)}
    assert vals[1] == 7 and vals[2] == 5 and r(vals[3]) == 4.50 and r(91 ** (1 / 3), 3) == 4.498
    s = Svg(470, 330, 'Distance example 3: Minkowski distance from (0, 0) to (3, 4) for r = 1, 2, 3 and very large r: 7, 5, '
                      'about 4.50, and close to 4, the largest single difference')
    p_ = Plot(s, 70, 20, 370, 230, (0.5, 6.5), (0, 8))
    p_.axes('r (the power)', 'Minkowski distance', xticks=(1, 2, 3, 4, 5, 6), yticks=(0, 2, 4, 6, 8))
    ks = [1 + i / 20 for i in range(101)]
    p_.curve([(k, minkowski(p, q, k)) for k in ks], PIX, 2.2)
    s.line(p_.X(0.5), p_.Y(4), p_.X(6.5), p_.Y(4), GREY, 1.2, '6 4')
    s.text(p_.X(6.4), p_.Y(4) + 16, 'largest single difference = 4', 11, GREY, 'end', 'bold')
    for k, label in ((1, 'r = 1, Manhattan: 7'), (2, 'r = 2, Euclidean: 5'), (3, 'r = 3: 4.50')):
        p_.dot(k, vals[k], ORANGE, 6)
        s.text(p_.X(k) + 10, p_.Y(vals[k]) - 6, label, 11, ORANGE, 'start', 'bold')
    s.text(235, 320, 'As r grows, the biggest difference takes over and the distance shrinks towards 4.', 11)
    s.save('dist-ex3-minkowski.svg', OUT)


def dist_ex4_hamming():
    a = ('Lagos', 'female', 'jollof', 'card')
    b = ('Lagos', 'male', 'fried rice', 'card')
    assert sum(x != y for x, y in zip(a, b)) == 2
    s1, s2 = '10110', '11100'
    assert sum(x != y for x, y in zip(s1, s2)) == 2
    s = Svg(470, 250, 'Distance example 4, Hamming distance: two customers (Lagos, female, jollof, card) and (Lagos, male, '
                      'fried rice, card) differ on 2 of 4 features, so the distance is 2; the bit strings 10110 and 11100 '
                      'also differ in 2 places')
    heads = ('city', 'gender', 'order', 'pays by')
    cw, x0 = 95, 45
    for i, (h, x, y) in enumerate(zip(heads, a, b)):
        diff = x != y
        cx = x0 + i * cw
        s.text(cx + cw / 2, 30, h, 11, GREY, 'middle', 'bold')
        for row, val in ((0, x), (1, y)):
            s.rect(cx + 3, 40 + row * 36, cw - 6, 30, '#fee2e2' if diff else '#ecfdf5', TRUE if diff else ACCENT, 1.2)
            s.text(cx + cw / 2, 60 + row * 36, val, 11, INK, 'middle', 'bold')
        s.text(cx + cw / 2, 132, 'differ: 1' if diff else 'same: 0', 11, TRUE if diff else ACCENT, 'middle', 'bold')
    s.text(235, 158, 'Hamming distance = 0 + 1 + 1 + 0 = 2', 12, INK, 'middle', 'bold')
    for i, (x, y) in enumerate(zip(s1, s2)):
        cx = 150 + i * 36
        diff = x != y
        for row, val in ((0, x), (1, y)):
            s.rect(cx, 176 + row * 30, 30, 26, '#fee2e2' if diff else '#f3f4f6', TRUE if diff else FAINT, 1)
            s.text(cx + 15, 194 + row * 30, val, 12, INK, 'middle', 'bold')
    s.text(140, 210, 'bits:', 11, GREY, 'end', 'bold')
    s.text(345, 210, '2 places differ', 11, TRUE, 'start', 'bold')
    s.save('dist-ex4-hamming.svg', OUT)


def dist_ex5_scaling():
    new, A, B = (30, 200), (32, 260), (50, 205)
    raw = {n: math.dist(new, p) for n, p in (('A', A), ('B', B))}
    assert r(raw['A']) == 60.03 and r(raw['B']) == 20.62 and min(raw, key=raw.get) == 'B'
    lo, hi = (20, 100), (60, 500)

    def mm(p):
        return tuple((v - l) / (h - l) for v, l, h in zip(p, lo, hi))
    sc = {n: math.dist(mm(new), mm(p)) for n, p in (('A', A), ('B', B))}
    assert mm(new) == (0.25, 0.25) and mm(A) == (0.3, 0.4) and mm(B) == (0.75, 0.2625)
    assert r(sc['A'], 3) == 0.158 and r(sc['B'], 3) == 0.500 and min(sc, key=sc.get) == 'A'
    s = Svg(520, 330, 'Distance example 5, scaling changes the nearest point: in raw units (age, income in thousands) the new '
                      'customer (30, 200) is nearer B (50, 205) at 20.62 than A (32, 260) at 60.03; after min-max scaling '
                      'A is nearer, 0.158 against 0.500')
    for panel, (title, pts, d, xr, yr, xt, yt) in enumerate((
            ('Raw: income drowns out age', {'new': new, 'A': A, 'B': B}, raw, (10, 110), (170, 270),
             (10, 60, 110), (170, 220, 270)),
            ('Min-max scaled to 0–1', {'new': mm(new), 'A': mm(A), 'B': mm(B)}, sc, (0, 1), (0, 1),
             (0, 0.5, 1), (0, 0.5, 1)))):
        p = Plot(s, 50 + panel * 260, 40, 200, 200, xr, yr)
        p.axes('age' + (' (scaled)' if panel else ''), 'income' + (' (scaled)' if panel else ' (₦k)'), xticks=xt, yticks=yt)
        s.text(50 + panel * 260 + 100, 28, title, 12, INK, 'middle', 'bold')
        win = min(d, key=d.get)
        for n in ('A', 'B'):
            s.line(p.X(pts['new'][0]), p.Y(pts['new'][1]), p.X(pts[n][0]), p.Y(pts[n][1]),
                   ACCENT if n == win else FAINT, 2.2 if n == win else 1.2, None if n == win else '4 4')
            p.dot(*pts[n], ORANGE if n == 'A' else PIX, 6)
            fmt = f'{d[n]:.2f}' if panel == 0 else f'{d[n]:.3f}'
            s.text(p.X(pts[n][0]) + 8, p.Y(pts[n][1]) - 8, f'{n}: {fmt}', 11, ORANGE if n == 'A' else PIX, 'start', 'bold')
        p.dot(*pts['new'], GREY, 6)
        s.text(p.X(pts['new'][0]) - 8, p.Y(pts['new'][1]) + 16, 'new', 11, INK, 'end', 'bold')
    s.text(260, 316, 'Raw: B is nearest (20.62). Scaled: A is nearest (0.158). Same customers, different answer.', 11)
    s.save('dist-ex5-scaling.svg', OUT)


# ---------- Learning Vector Quantization ----------

def proto_plot(s, protos, x, xr, yr, top=20, size=300):
    span = max(xr[1] - xr[0], yr[1] - yr[0])
    p = Plot(s, 50, top, size * (xr[1] - xr[0]) / span, size * (yr[1] - yr[0]) / span, xr, yr)
    p.axes('feature 1', 'feature 2', xticks=range(xr[0], xr[1] + 1), yticks=range(yr[0], yr[1] + 1))
    for n, w, c in protos:
        col = ORANGE if c == 'A' else PIX
        s.add(f'<rect x="{p.X(w[0]) - 7:.1f}" y="{p.Y(w[1]) - 7:.1f}" width="14" height="14" fill="{col}"/>')
    return p


def lvq_ex2_wrong_class():
    protos = [('w1', (1, 1), 'A'), ('w2', (5, 5), 'B'), ('w3', (6, 1), 'A')]
    x, a = (4, 4), 0.2
    d2 = {n: (x[0] - w[0]) ** 2 + (x[1] - w[1]) ** 2 for n, w, _ in protos}
    assert d2 == {'w1': 18, 'w2': 2, 'w3': 13}
    w = (5, 5)
    new = tuple(r(wi - a * (xi - wi), 6) for wi, xi in zip(w, x))
    assert new == (5.2, 5.2)
    s = Svg(440, 440, 'LVQ example 2: training point x = (4, 4), class A, alpha 0.2. Squared distances 18 to w1 (1, 1) A, '
                      '2 to w2 (5, 5) B, 13 to w3 (6, 1) A. The winner w2 is class B, the wrong class, so it moves away '
                      'from x, to (5.2, 5.2)')
    mk = arrow_defs(s)
    p = proto_plot(s, protos, x, (0, 7), (0, 7))
    for n, wp, c in protos:
        win = n == 'w2'
        s.line(p.X(x[0]), p.Y(x[1]), p.X(wp[0]), p.Y(wp[1]), ACCENT if win else FAINT, 2 if win else 1.2, None if win else '4 4')
        s.text(p.X((x[0] + wp[0]) / 2) + (10 if win else -6), p.Y((x[1] + wp[1]) / 2) + (12 if win else 14), f'd² = {d2[n]}', 11,
               ACCENT if win else GREY, 'start' if win else 'end', 'bold')
        s.text(p.X(wp[0]) + 12, p.Y(wp[1]) + 4, f'{n} {wp} {c}', 11, ORANGE if c == 'A' else PIX, 'start', 'bold')
    vec(s, p, w, (5.6, 5.6), TRUE, mk, 2.6)                 # the move, drawn 3x longer so it can be seen
    p.dot(*x, ORANGE, 7)
    s.add(f'<circle cx="{p.X(x[0]):.1f}" cy="{p.Y(x[1]):.1f}" r="7" fill="none" stroke="{INK}" stroke-width="1.6"/>')
    s.text(p.X(x[0]) - 12, p.Y(x[1]) + 4, 'x (4, 4) A', 11, INK, 'end', 'bold')
    s.text(p.X(5.6) + 6, p.Y(5.6) - 6, 'away', 11, TRUE, 'start', 'bold')
    s.text(220, 384, 'w2 wins (d² = 2) but is class B, x is class A.', 12)
    s.text(220, 404, 'So w2 moves away: (5, 5) − 0.2 × (−1, −1) = (5.2, 5.2).', 12)
    s.text(220, 424, '(The arrow is drawn 3 times longer so you can see it.)', 10, GREY)
    s.save('lvq-ex2-wrong-class.svg', OUT)


def lvq_ex3_two_steps():
    w1, w2 = (2, 2), (6, 6)
    x1, c1, a1 = (4, 2), 'A', 0.5
    assert ((x1[0] - w1[0]) ** 2 + (x1[1] - w1[1]) ** 2, (x1[0] - w2[0]) ** 2 + (x1[1] - w2[1]) ** 2) == (4, 20)
    w1b = tuple(wi + a1 * (xi - wi) for wi, xi in zip(w1, x1))
    assert w1b == (3, 2)
    x2, c2, a2 = (4, 5), 'B', 0.25
    d2 = ((x2[0] - w1b[0]) ** 2 + (x2[1] - w1b[1]) ** 2, (x2[0] - w2[0]) ** 2 + (x2[1] - w2[1]) ** 2)
    assert d2 == (10, 5)
    w2b = tuple(wi + a2 * (xi - wi) for wi, xi in zip(w2, x2))
    assert w2b == (5.5, 5.75)
    s = Svg(440, 440, 'LVQ example 3, two steps: w1 (2, 2) class A and w2 (6, 6) class B. Step 1, alpha 0.5: x = (4, 2) class A '
                      'is nearest w1, same class, so w1 moves halfway to (3, 2). Step 2, alpha 0.25: x = (4, 5) class B is '
                      'nearest w2, same class, so w2 moves a quarter of the way to (5.5, 5.75)')
    mk = arrow_defs(s)
    p = proto_plot(s, [('w1', w1, 'A'), ('w2', w2, 'B')], None, (0, 7), (0, 7))
    for wp, col in ((w1b, ORANGE), (w2b, PIX)):
        s.add(f'<rect x="{p.X(wp[0]) - 7:.1f}" y="{p.Y(wp[1]) - 7:.1f}" width="14" height="14" fill="none" '
              f'stroke="{col}" stroke-width="2"/>')
    vec(s, p, w1, w1b, ACCENT, mk, 2.4)
    vec(s, p, w2, w2b, ACCENT, mk, 2.4)
    for xp, c, lab, dx, anchor in ((x1, 'A', 'step 1: x (4, 2) A', 10, 'start'), (x2, 'B', 'step 2: x (4, 5) B', -10, 'end')):
        p.dot(*xp, ORANGE if c == 'A' else PIX, 6)
        s.add(f'<circle cx="{p.X(xp[0]):.1f}" cy="{p.Y(xp[1]):.1f}" r="6" fill="none" stroke="{INK}" stroke-width="1.5"/>')
        s.text(p.X(xp[0]) + dx, p.Y(xp[1]) + 18, lab, 11, INK, anchor, 'bold')
    s.text(p.X(2) - 10, p.Y(2) + 4, 'w1 (2, 2)', 11, ORANGE, 'end', 'bold')
    s.text(p.X(3) + 4, p.Y(2) - 12, '→ (3, 2)', 11, ORANGE, 'start', 'bold')
    s.text(p.X(6) + 10, p.Y(6) - 6, 'w2 (6, 6)', 11, PIX, 'start', 'bold')
    s.text(p.X(5.5) + 10, p.Y(5.75) + 18, '→ (5.5, 5.75)', 11, PIX, 'start', 'bold')
    s.text(220, 384, 'Step 1 (α = 0.5): w1 moves halfway to x: (3, 2).', 12)
    s.text(220, 404, 'Step 2 (α = 0.25): w2 moves a quarter of the way: (5.5, 5.75).', 12)
    s.text(220, 424, 'Hollow squares: where the prototypes end up.', 10, GREY)
    s.save('lvq-ex3-two-steps.svg', OUT)


def lvq_ex4_three_features():
    w1, w2, x, a = (1, 2, 3), (4, 0, 2), (3, 1, 2), 0.1
    d1 = sum((xi - wi) ** 2 for xi, wi in zip(x, w1))
    d2 = sum((xi - wi) ** 2 for xi, wi in zip(x, w2))
    assert (d1, d2) == (6, 2)
    diff = tuple(xi - wi for xi, wi in zip(x, w2))
    assert diff == (-1, 1, 0)
    new = tuple(r(wi - a * di, 6) for wi, di in zip(w2, diff))
    assert new == (4.1, -0.1, 2)
    s = Svg(480, 300, 'LVQ example 4, three features: x = (3, 1, 2) class A; squared distance 6 to w1 (1, 2, 3) class A and '
                      '2 to w2 (4, 0, 2) class B; w2 wins with the wrong class, so it moves away, from (4, 0, 2) to '
                      '(4.1, −0.1, 2)')
    x0 = 170
    for i, (n, d, c) in enumerate((('w2 (4, 0, 2) B', d2, 'B'), ('w1 (1, 2, 3) A', d1, 'A'))):
        y = 36 + i * 42
        s.rect(x0, y, d * 30, 28, ORANGE if c == 'A' else PIX, opacity=1 if i == 0 else 0.4)
        s.text(x0 - 8, y + 19, n, 11, INK, 'end', 'bold')
        s.text(x0 + d * 30 + 8, y + 19, f'd² = {d}' + ('  winner' if i == 0 else ''), 11, ACCENT if i == 0 else GREY, 'start', 'bold')
    s.text(240, 20, 'Squared distances from x = (3, 1, 2), class A', 12, INK, 'middle', 'bold')
    s.text(240, 150, 'Winner w2 is class B, x is class A: move away.', 12, TRUE, 'middle', 'bold')
    rows = (('x − w2', diff), ('0.1 × (x − w2)', tuple(r(a * d, 6) for d in diff)), ('w2 − 0.1 × (x − w2)', new))
    for j, (lab, vals) in enumerate(rows):
        y = 182 + j * 30
        s.text(x0 - 8, y, lab, 11, INK, 'end', 'bold')
        for k, v in enumerate(vals):
            s.rect(x0 + k * 80, y - 17, 72, 24, '#f3f4f6' if j < 2 else '#fee2e2', FAINT, 1)
            s.text(x0 + k * 80 + 36, y, f'{v:g}'.replace('-', '−'), 12, INK, 'middle', 'bold')
    s.text(240, 286, 'Every feature moves the same way: subtract α times its difference.', 11)
    s.save('lvq-ex4-three-features.svg', OUT)


# ---------- Decision Trees 1: entropy and information gain ----------

def class_bar(s, x, y, w, h, counts, cols=(ACCENT, TRUE, PURPLE)):
    n = sum(counts)
    cx = x
    for c, col in zip(counts, cols):
        if c:
            s.rect(cx, y, w * c / n, h, col)
            cx += w * c / n
    s.rect(x, y, w, h, 'none', INK, 1)


def dt_ex1_pure_and_even():
    assert entropy([5, 0]) == 0 and entropy([4, 4]) == 1
    s = Svg(460, 230, 'Entropy examples 1 and 2: a pure set of 5 Yes and 0 No has entropy 0; an even set of 4 Yes and 4 No has '
                      'entropy 1, the most for two classes')
    for i, (counts, lab, ent, work) in enumerate((([5, 0], '5 Yes, 0 No', 0, '−(1 × log₂1) = −(1 × 0) = 0'),
                                                  ([4, 4], '4 Yes, 4 No', 1, '−(½ × −1 + ½ × −1) = 1'))):
        y = 40 + i * 80
        s.text(110, y + 22, lab, 12, INK, 'end', 'bold')
        class_bar(s, 120, y, 200, 34, counts)
        s.text(330, y + 22, f'entropy = {ent}', 13, INK, 'start', 'bold')
        s.text(220, y + 54, work, 11, GREY, 'middle')
    s.text(230, 20, 'green = Yes, red = No', 11, GREY)
    s.text(230, 214, 'One class only: no surprise, entropy 0. Half and half: most mixed, entropy 1.', 11)
    s.save('dt-ex1-pure-even.svg', OUT)


def dt_ex2_curve():
    e = entropy([1, 4])
    assert r(e, 3) == 0.722 and r(-math.log2(0.2), 3) == 2.322 and r(-math.log2(0.8), 3) == 0.322
    assert r(0.2 * -math.log2(0.2), 3) == 0.464 and r(0.8 * -math.log2(0.8), 3) == 0.258
    # "Logs in base 2 on a calculator": ln x / ln 2 with the rounded logs the lesson shows
    assert r(math.log(0.2), 3) == -1.609 and r(math.log(0.8), 3) == -0.223 and r(math.log(2), 3) == 0.693
    assert r(-1.609 / 0.693, 3) == -2.322 and r(-0.223 / 0.693, 3) == -0.322
    s = Svg(470, 330, 'Entropy example 3: 1 Yes and 4 No gives a proportion of 0.2 Yes and an entropy of about 0.722, shown '
                      'on the two-class entropy curve, which is 0 at proportions 0 and 1 and peaks at 1 when the proportion is 0.5')
    p = Plot(s, 70, 20, 370, 230, (0, 1), (0, 1.1))
    p.axes('proportion of Yes', 'entropy', xticks=(0, 0.2, 0.4, 0.5, 0.6, 0.8, 1), yticks=(0, 0.5, 1))
    pts = [(i / 200, entropy([i, 200 - i])) for i in range(201)]
    p.curve(pts, PIX, 2.2)
    for x, y, lab, anchor, dx in ((0, 0, 'pure: 0', 'start', 8), (0.5, 1, 'even: 1', 'middle', 0), (1, 0, 'pure: 0', 'end', -8)):
        p.dot(x, y, GREY, 5)
        s.text(p.X(x) + dx, p.Y(y) - 10, lab, 11, GREY, anchor, 'bold')
    p.dot(0.2, e, ORANGE, 7)
    s.line(p.X(0.2), p.Y(0), p.X(0.2), p.Y(e), ORANGE, 1.2, '4 3')
    s.text(p.X(0.2) + 10, p.Y(e) + 20, '1 Yes, 4 No: 0.722', 12, ORANGE, 'start', 'bold')
    s.text(235, 318, '0.2 × 2.322 + 0.8 × 0.322 = 0.464 + 0.258 = 0.722', 12, INK, 'middle', 'bold')
    s.save('dt-ex2-curve.svg', OUT)


def dt_ex3_three_classes():
    e = entropy([2, 1, 1])
    assert e == 1.5 and r(math.log2(3), 3) == 1.585
    s = Svg(470, 240, 'Entropy example 4, three classes: 2 Yes, 1 No and 1 Maybe out of 4 give proportions one half, one '
                      'quarter and one quarter; their terms are 0.5, 0.5 and 0.5, so the entropy is 1.5, more than 1, which '
                      'is possible with three classes (the most is log2 of 3, about 1.585)')
    class_bar(s, 60, 40, 350, 36, [2, 1, 1])
    for (lab, x0, w, term) in (('Yes: ½', 60, 175, '½ × log₂2 = 0.5'), ('No: ¼', 235, 87.5, '¼ × log₂4 = 0.5'),
                               ('Maybe: ¼', 322.5, 87.5, '¼ × log₂4 = 0.5')):
        s.text(x0 + w / 2, 63, lab, 11, '#ffffff', 'middle', 'bold')
        s.text(x0 + w / 2, 100, term, 10, INK, 'middle', 'bold')
    s.text(235, 140, 'entropy = 0.5 + 0.5 + 0.5 = 1.5', 14, INK, 'middle', 'bold')
    s.text(235, 172, 'With 3 classes the top is log₂3 ≈ 1.585 (all three equal), not 1.', 11, GREY)
    s.text(235, 194, 'green = Yes, red = No, purple = Maybe', 11, GREY)
    s.save('dt-ex3-three-classes.svg', OUT)


def split_box(s, x, y, w, counts, label, ent_txt):
    s.rect(x, y, w, 58, '#ffffff', INK, 1.2)
    s.text(x + w / 2, y + 16, label, 11, INK, 'middle', 'bold')
    class_bar(s, x + 8, y + 22, w - 16, 12, counts)
    s.text(x + w / 2, y + 50, ent_txt, 11, INK, 'middle')


def dt_ex4_compare():
    parent = [4, 4]
    windy = ([3, 1], [1, 3])
    sunny = ([2, 2], [2, 2])
    ew = entropy(windy[0])
    ig_w = 1 - (4 / 8 * entropy(windy[0]) + 4 / 8 * entropy(windy[1]))
    ig_s = 1 - (4 / 8 * entropy(sunny[0]) + 4 / 8 * entropy(sunny[1]))
    assert entropy(parent) == 1 and r(ew, 3) == 0.811 and r(ig_w, 3) == 0.189 and ig_s == 0
    s = Svg(520, 300, 'Information gain examples 1 and 2: 4 Yes and 4 No, entropy 1. Splitting on Windy gives 3 Yes 1 No and 1 Yes '
                      '3 No, entropy 0.811 each, so the gain is 0.189. Splitting on Sunny gives 2 Yes 2 No twice, entropy 1 '
                      'each, so the gain is 0. Windy is the better split')
    for k, (attr, groups, ig) in enumerate((('Windy', windy, ig_w), ('Sunny', sunny, ig_s))):
        ox = 10 + k * 260
        split_box(s, ox + 65, 20, 120, parent, 'all: 4 Yes, 4 No', 'entropy 1')
        for j, (g, v) in enumerate(zip(groups, ('Yes', 'No'))):
            bx = ox + j * 130
            s.line(ox + 125, 78, bx + 60, 130, INK, 1.2)
            s.text((ox + 125 + bx + 60) / 2 + (-8 if j == 0 else 8), 108, f'{attr} = {v}', 10, GREY, 'end' if j == 0 else 'start', 'bold')
            split_box(s, bx, 130, 120, g, f'{g[0]} Yes, {g[1]} No', f'entropy {entropy(g):.3f}'.rstrip('0').rstrip('.'))
        s.text(ox + 125, 220, f'gain = 1 − (½ × {entropy(groups[0]):.3f} + ½ × {entropy(groups[1]):.3f})'.replace('1.000', '1'),
               11, INK, 'middle')
        s.text(ox + 125, 242, f'= {ig:.3f}'.replace('0.000', '0'), 13, ACCENT if k == 0 else TRUE, 'middle', 'bold')
    s.text(260, 284, 'Windy separates Yes from No a little; Sunny not at all. Split on Windy.', 12)
    s.save('dt-ex4-compare.svg', OUT)


def dt_ex5_weighted():
    parent, g1, g2 = [6, 4], [4, 0], [2, 4]
    ep, e2 = entropy(parent), entropy(g2)
    ig = ep - (4 / 10 * 0 + 6 / 10 * e2)
    assert r(ep, 3) == 0.971 and r(e2, 3) == 0.918 and r(6 / 10 * e2, 3) == 0.551 and r(ig, 3) == 0.420
    term = lambda p: r(-p * math.log2(p), 3)                     # the per-class terms the lesson prints
    assert (term(0.6), term(0.4), term(2 / 6), term(4 / 6)) == (0.442, 0.529, 0.528, 0.390)
    assert r(ep - (0 + e2) / 2, 3) == 0.512                      # the wrong, unweighted answer the lesson warns about
    s = Svg(470, 280, 'Information gain example 3, groups of different sizes: 6 Yes and 4 No, entropy 0.971, split into 4 '
                      'Yes 0 No (weight 4/10, entropy 0) and 2 Yes 4 No (weight 6/10, entropy 0.918); the weighted entropy '
                      'after is 0.551, so the gain is 0.420')
    split_box(s, 165, 20, 140, parent, 'all: 6 Yes, 4 No', 'entropy 0.971')
    for j, (g, w, e, x) in enumerate(((g1, '4/10', '0', 40), (g2, '6/10', '0.918', 290))):
        s.line(235, 78, x + 70, 130, INK, 1.2)
        s.text((235 + x + 70) / 2 + (-8 if j == 0 else 8), 108, f'weight {w}', 11, GREY, 'end' if j == 0 else 'start', 'bold')
        split_box(s, x, 130, 140, g, f'{g[0]} Yes, {g[1]} No', f'entropy {e}')
    s.text(235, 222, 'after = 4/10 × 0 + 6/10 × 0.918 = 0.551', 12, INK, 'middle')
    s.text(235, 246, 'gain = 0.971 − 0.551 = 0.420', 13, ACCENT, 'middle', 'bold')
    s.text(235, 270, 'The bigger group counts more, so its entropy is weighted by 6/10.', 11)
    s.save('dt-ex5-weighted.svg', OUT)


def quiz_checks():
    # Distance Measures
    assert math.dist((0, 2, -1), (4, -2, 1)) == 6 and sum(abs(a - b) for a, b in zip((0, 2, -1), (4, -2, 1))) == 10
    sa, sb = ((30 - 20) / 40, (200 - 100) / 400), ((40 - 20) / 40, (300 - 100) / 400)
    assert r(math.dist(sa, sb), 5) == 0.35355
    # Decision Trees 1
    assert r(entropy([3, 3, 3]), 5) == 1.58496 and r(math.log2(1 / 3), 3) == -1.585
    assert r(entropy([3, 1]), 3) == 0.811 and r(math.log2(3 / 4), 3) == -0.415 and r(-3 / 4 * math.log2(3 / 4), 3) == 0.311
    assert r(math.log2(5 / 8), 3) == -0.678 and r(math.log2(3 / 8), 3) == -1.415
    assert r(-5 / 8 * math.log2(5 / 8), 4) == 0.4238 and r(-3 / 8 * math.log2(3 / 8), 4) == 0.5306 and r(entropy([5, 3]), 3) == 0.954
    assert r(1 - 6 / 8 * entropy([2, 4]), 4) == 0.3113
    # Decision Trees 2 worked examples: the logs and terms the lesson writes out
    assert r(math.log2(0.6), 3) == -0.737 and r(math.log2(0.4), 3) == -1.322
    assert r(-0.6 * math.log2(0.6), 3) == 0.442 and r(-0.4 * math.log2(0.4), 3) == 0.529 and r(entropy([6, 4]), 3) == 0.971
    assert r(math.log2(1 / 3), 3) == -1.585 and r(math.log2(2 / 3), 3) == -0.585
    assert r(-1 / 3 * math.log2(1 / 3), 3) == 0.528 and r(-2 / 3 * math.log2(2 / 3), 3) == 0.390 and r(entropy([2, 4]), 3) == 0.918
    assert r(6 / 10 * 0.918, 3) == 0.551 and r(0.971 - 0.551, 3) == 0.420 and r(6 / 8 * 0.918, 3) == 0.689


if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    dist_ex2_three_features()
    dist_ex3_minkowski()
    dist_ex4_hamming()
    dist_ex5_scaling()
    lvq_ex2_wrong_class()
    lvq_ex3_two_steps()
    lvq_ex4_three_features()
    dt_ex1_pure_and_even()
    dt_ex2_curve()
    dt_ex3_three_classes()
    dt_ex4_compare()
    dt_ex5_weighted()
    quiz_checks()
    print('Extra classical-ML example pictures written to', OUT)
