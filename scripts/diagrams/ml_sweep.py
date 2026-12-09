"""Draw the pictures added in the machine learning picture sweep (2026-12-09), and check their numbers.

    python3 scripts/diagrams/ml_sweep.py      # run from the vault root

The sweep (scripts/missing-pictures.py) found lessons with no pictures and equation blocks with
no picture beside them. Where an existing picture already showed the idea, the lesson reuses
it; this script draws the rest. Every number a picture shows is computed here and asserted
against the value the lesson prints. Output: machine-learning/images/sweep-*.svg.

The decision-tree worked examples share one function, split_figure(), which draws a node (or a
node and its split) as stacked bars of class counts with the impurity of each group, so each
example can be drawn stage by stage: the set before, then the groups, then the gain.
"""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from svgkit import INK, Svg  # noqa: E402

OUT = os.path.join('machine-learning', 'images')
BLUE, ORANGE, GREEN, PURPLE, RED, GREY = '#2563eb', '#f59e0b', '#059669', '#7c3aed', '#dc2626', '#6b7280'
LIGHT, FILL = '#e5e7eb', '#dbeafe'
CLASS_COL = [GREEN, RED, BLUE, ORANGE, PURPLE]


def close(a, b, eps=1e-6):
    if isinstance(a, (tuple, list)):
        return all(abs(x - y) < eps for x, y in zip(a, b))
    return abs(a - b) < eps


def fmt(v, nd=3):
    v = round(v, nd)
    return '0' if v == 0 else f'{v:g}'


def arrow(s, x1, y1, x2, y2, col=INK, w=2, dash=None):
    s.line(x1, y1, x2, y2, color=col, width=w, dash=dash)
    a = math.atan2(y2 - y1, x2 - x1)
    for d in (0.45, -0.45):
        s.line(x2, y2, x2 - 10 * math.cos(a + d), y2 - 10 * math.sin(a + d), color=col, width=w)


def box(s, x, y, w, h, text, col=BLUE, size=13, sub=None):
    s.rect(x, y, w, h, col, opacity=0.13, stroke=col, width=1.5)
    s.text(x + w / 2, y + (h / 2 + 5 if not sub else h / 2 - 3), text, size=size, weight='bold')
    if sub:
        s.text(x + w / 2, y + h / 2 + 15, sub, size=11, color=GREY)


def plot_path(X, Y, xs, ys):
    return 'M ' + ' L '.join(f'{X(x):.1f} {Y(y):.1f}' for x, y in zip(xs, ys))


class Plot:
    """Data axes: x from xr, y from yr, into the pixel box (x0, y0) bottom-left, width w, height h."""

    def __init__(self, s, x0, y0, w, h, xr, yr):
        self.s, self.x0, self.y0, self.w, self.h, self.xr, self.yr = s, x0, y0, w, h, xr, yr

    def X(self, x):
        return self.x0 + (x - self.xr[0]) / (self.xr[1] - self.xr[0]) * self.w

    def Y(self, y):
        return self.y0 - (y - self.yr[0]) / (self.yr[1] - self.yr[0]) * self.h

    def axes(self, xt=(), yt=(), xl='', yl='', grid=False):
        s = self.s
        s.line(self.X(self.xr[0]), self.Y(self.yr[0]), self.X(self.xr[1]), self.Y(self.yr[0]), INK, 1.4)
        s.line(self.X(self.xr[0]), self.Y(self.yr[0]), self.X(self.xr[0]), self.Y(self.yr[1]), INK, 1.4)
        for v in xt:
            s.text(self.X(v), self.Y(self.yr[0]) + 16, fmt(v), 10.5)
            if grid:
                s.line(self.X(v), self.Y(self.yr[0]), self.X(v), self.Y(self.yr[1]), '#eef2f6', 1)
        for v in yt:
            s.text(self.X(self.xr[0]) - 7, self.Y(v) + 4, fmt(v), 10.5, anchor='end')
            if grid:
                s.line(self.X(self.xr[0]), self.Y(v), self.X(self.xr[1]), self.Y(v), '#eef2f6', 1)
        if xl:
            s.text(self.x0 + self.w / 2, self.Y(self.yr[0]) + 36, xl, 12, weight='bold')
        if yl:
            s.text(self.x0 - 10, self.Y(self.yr[1]) - 12, yl, 12, weight='bold', anchor='start')

    def dot(self, p, col, r=5):
        self.s.circle(self.X(p[0]), self.Y(p[1]), r, col)

    def label(self, p, t, dx=8, dy=-8, col=INK, anchor='start', size=12, weight='normal'):
        self.s.text(self.X(p[0]) + dx, self.Y(p[1]) + dy, t, size, col, anchor, weight)

    def seg(self, a, b, col=INK, w=2, dash=None):
        self.s.line(self.X(a[0]), self.Y(a[1]), self.X(b[0]), self.Y(b[1]), col, w, dash)

    def arrow(self, a, b, col=INK, w=2):
        arrow(self.s, self.X(a[0]), self.Y(a[1]), self.X(b[0]), self.Y(b[1]), col, w)


# ================================================================ impurity and the split picture
def entropy(counts):
    n = sum(counts)
    return -sum(c / n * math.log2(c / n) for c in counts if c)


def gini(counts):
    n = sum(counts)
    return 1 - sum((c / n) ** 2 for c in counts)


def split_numbers(parent, children, measure):
    f = entropy if measure == 'entropy' else gini
    n = sum(parent)
    before = f(parent)
    after = sum(sum(c) / n * f(c) for _, c in children)
    return before, [f(c) for _, c in children], after, before - after


def split_figure(name, classes, parent, children=(), attr='', measure='entropy', show='all', expect=None, note=''):
    """Draw a node, or a node and its split, as stacked bars of class counts.

    classes: class names; parent: counts per class; children: [(value, counts)].
    show: 'parent' (the set only), 'groups' (groups with their impurity) or 'all' (groups and the result).
    expect: {'before': x, 'groups': [..], 'after': y, 'gain': z} values the lesson prints, asserted to 3 d.p.
    """
    meas = 'entropy' if measure == 'entropy' else 'Gini'
    before, imps, after, gain = split_numbers(parent, children, measure)
    for k, v in (expect or {}).items():
        got = {'before': before, 'after': after, 'gain': gain}.get(k, imps if k == 'groups' else None)
        if k == 'groups':
            assert all(abs(a - b) < 5e-4 for a, b in zip(got, v)), (name, k, got, v)
        else:
            assert abs(got - v) < 5e-4, (name, k, got, v)
    n = sum(parent)

    def counts_text(c):
        return ', '.join(f'{k} {cl}' for k, cl in zip(c, classes) if k)

    # ---- alt text, generated from the same numbers the picture shows
    alt = f'{n} rows ({counts_text(parent)}), {meas} {fmt(before)}'
    if show != 'parent' and children:
        parts = [f'{attr} = {v}: {counts_text(c)}, {meas} {fmt(i)}, weight {sum(c)}/{n}' for (v, c), i in zip(children, imps)]
        alt = f'Splitting {alt} on {attr}. ' + '; '.join(parts) + '.'
        if show == 'all':
            alt += f' Weighted {meas} after the split is {fmt(after)}'
            alt += f', so the information gain is {fmt(before)} - {fmt(after)} = {fmt(gain)}' if measure == 'entropy' else ''
    else:
        alt = 'The whole set: ' + alt + '. ' + note
    W = 760
    H = 150 if show == 'parent' or not children else 360
    s = Svg(W, H, alt.strip())
    BW = 300 / n if n <= 10 else 340 / n

    def bar(cx, y, c, label, imp):
        w = BW * sum(c)
        x = cx - w / 2
        for k, cnt in enumerate(c):
            if cnt:
                s.rect(x, y, BW * cnt - 1, 34, CLASS_COL[k], opacity=0.75)
                if BW * cnt > 22:
                    s.text(x + BW * cnt / 2, y + 22, str(cnt), 13, '#ffffff', 'middle', 'bold')
                x += BW * cnt
        s.text(cx, y - 8, label, 13, weight='bold')
        s.text(cx, y + 54, f'{meas} = {fmt(imp)}', 13, INK, 'middle', 'bold')

    py = 40
    bar(W / 2, py, parent, f'before: {n} rows' if children and show != 'parent' else f'{n} rows', before)
    lx = 20
    for k, cl in enumerate(classes):  # legend
        if parent[k]:
            s.rect(lx, H - 24, 14, 14, CLASS_COL[k], opacity=0.75)
            s.text(lx + 20, H - 12, cl, 12, anchor='start')
            lx += 30 + 8 * len(cl)
    if show == 'parent' or not children:
        if note:
            s.text(W - 20, H - 12, note, 12, GREY, 'end')
        s.save(name, OUT)
        return alt
    m = len(children)
    for j, ((v, c), imp) in enumerate(zip(children, imps)):
        cx = W * (j + 0.5) / m
        cy = 190
        arrow(s, W / 2, py + 62, cx, cy - 46, GREY, 1.5)
        s.text(cx, cy - 28, f'{attr} = {v}', 13, BLUE, 'middle', 'bold')
        bar(cx, cy, c, f'{sum(c)} rows, weight {sum(c)}/{n}', imp)
    if show == 'all':
        terms = ' + '.join(f'{sum(c)}/{n} × {fmt(i)}' for (_, c), i in zip(children, imps))
        line = f'weighted {meas} after = {terms} = {fmt(after)}'
        s.text(W / 2, 296, line, 13, weight='bold')
        if measure == 'entropy':
            s.text(W / 2, 318, f'information gain = {fmt(before)} − {fmt(after)} = {fmt(gain)}', 14, GREEN, 'middle', 'bold')
        elif note:
            s.text(W / 2, 318, note, 13, GREEN, 'middle', 'bold')
    s.save(name, OUT)
    return alt


YN = ['Yes', 'No']


def decision_trees():
    # lesson 09: one node
    split_figure('sweep-dt-pure-set.svg', YN, [5, 0], expect={'before': 0},
                 note='only one class: nothing left to sort, so entropy is 0')
    # lesson 10: worked example 1 (Windy), 2 (Sunny), 3 (Humid)
    w1 = dict(classes=YN, parent=[4, 4], children=[('Yes', [3, 1]), ('No', [1, 3])], attr='Windy')
    split_figure('sweep-dt-windy-groups.svg', show='groups', expect={'groups': [0.811, 0.811]}, **w1)
    split_figure('sweep-dt-windy-gain.svg', expect={'before': 1, 'after': 0.811, 'gain': 0.189}, **w1)
    split_figure('sweep-dt-sunny-groups.svg', YN, [4, 4], [('Yes', [2, 2]), ('No', [2, 2])], 'Sunny', show='groups',
                 expect={'groups': [1, 1]})
    split_figure('sweep-dt-humid-before.svg', YN, [6, 4], expect={'before': 0.971},
                 note='6 of 10 Yes: mixed, but not half and half')
    split_figure('sweep-dt-humid-gain.svg', YN, [6, 4], [('No', [4, 0]), ('Yes', [2, 4])], 'Humid',
                 expect={'before': 0.971, 'groups': [0, 0.918], 'after': 0.551, 'gain': 0.420})
    # lesson 11: Play Tennis root
    PT = [9, 5]
    split_figure('sweep-dt-tennis-whole.svg', YN, PT, expect={'before': 0.940},
                 note='14 days: the entropy every root split is measured against')
    split_figure('sweep-dt-tennis-outlook.svg', YN, PT, [('Sunny', [2, 3]), ('Overcast', [4, 0]), ('Rain', [3, 2])],
                 'Outlook', expect={'groups': [0.971, 0, 0.971], 'after': 0.694, 'gain': 0.247})
    split_figure('sweep-dt-tennis-temp.svg', YN, PT, [('Hot', [2, 2]), ('Mild', [4, 2]), ('Cool', [3, 1])],
                 'Temp', expect={'groups': [1, 0.918, 0.811], 'after': 0.911, 'gain': 0.029})
    split_figure('sweep-dt-tennis-humidity.svg', YN, PT, [('High', [3, 4]), ('Normal', [6, 1])], 'Humidity',
                 expect={'groups': [0.985, 0.592], 'after': 0.788, 'gain': 0.152})
    split_figure('sweep-dt-tennis-wind.svg', YN, PT, [('Weak', [6, 2]), ('Strong', [3, 3])], 'Wind',
                 expect={'groups': [0.811, 1], 'after': 0.892, 'gain': 0.048})
    # lesson 12: the Sunny and Rain branches
    split_figure('sweep-dt-sunny-branch.svg', YN, [2, 3], expect={'before': 0.971},
                 note='the 5 Sunny days: the set the Sunny branch has to sort')
    split_figure('sweep-dt-sunny-temp.svg', YN, [2, 3], [('Hot', [0, 2]), ('Mild', [1, 1]), ('Cool', [1, 0])], 'Temp',
                 expect={'groups': [0, 1, 0], 'after': 0.4, 'gain': 0.571})
    split_figure('sweep-dt-rain-temp.svg', YN, [3, 2], [('Mild', [2, 1]), ('Cool', [1, 1])], 'Temp',
                 expect={'groups': [0.918, 1], 'after': 0.951, 'gain': 0.020})
    # lesson 13: the Weekend data with Gini
    WK = ['Cinema', 'Tennis', 'Stay In', 'Shopping']
    split_figure('sweep-dt-weekend-whole.svg', WK, [6, 2, 1, 1], measure='gini', expect={'before': 0.58},
                 note='four classes, so Gini can go above 0.5')
    split_figure('sweep-dt-weekend-weather.svg', WK, [6, 2, 1, 1],
                 [('Sunny', [1, 2, 0, 0]), ('Windy', [3, 0, 0, 1]), ('Rainy', [2, 0, 1, 0])], 'Weather', measure='gini',
                 expect={'groups': [0.4444, 0.375, 0.4444], 'after': 0.4167}, note='Weather leaves a weighted Gini of 0.417')
    split_figure('sweep-dt-weekend-parent.svg', WK, [6, 2, 1, 1], [('Yes', [5, 0, 0, 0]), ('No', [1, 2, 1, 1])],
                 'Parent', measure='gini', expect={'groups': [0, 0.72], 'after': 0.36},
                 note='0.36 is lower than Weather\'s 0.417: Parent sorts better')
    # lesson 14: the Parent = No branch
    split_figure('sweep-dt-parent-no-weather.svg', WK, [1, 2, 1, 1],
                 [('Sunny', [0, 2, 0, 0]), ('Rainy', [0, 0, 1, 0]), ('Windy', [1, 0, 0, 1])], 'Weather', measure='gini',
                 expect={'before': 0.72, 'groups': [0, 0, 0.5], 'after': 0.2}, note='only the Windy group is still mixed')
    # lesson 15: a1 and a2
    PM = ['+', '−']
    split_figure('sweep-dt-a1-entropy.svg', PM, [4, 5], [('T', [3, 1]), ('F', [1, 4])], 'a1',
                 expect={'before': 0.9911, 'groups': [0.8113, 0.7219], 'gain': 0.2295})
    split_figure('sweep-dt-a2-entropy.svg', PM, [4, 5], [('T', [2, 3]), ('F', [2, 2])], 'a2',
                 expect={'groups': [0.97095, 1], 'gain': 0.00724})
    split_figure('sweep-dt-a1-gini.svg', PM, [4, 5], [('T', [3, 1]), ('F', [1, 4])], 'a1', measure='gini',
                 expect={'groups': [0.375, 0.32], 'after': 0.3444}, note='a1 leaves a weighted Gini of 0.344')


def entropy_curve():
    pts = [(1, 0), (0.75, 0.811), (0.5, 1)]
    for p, e in pts:
        assert abs(entropy([p, 1 - p]) - e) < 5e-4
    s = Svg(720, 360, 'Entropy of a two-class set against the share of Yes. It is 0 when every row is the same class, '
                      'rises to its highest, 1, when the classes are half and half, and is 0.811 for a 3 to 1 split. '
                      'The curve is the same either side: 1 Yes to 3 No is as mixed as 3 Yes to 1 No')
    P = Plot(s, 70, 310, 400, 250, (0, 1), (0, 1.05))
    P.axes([0, 0.25, 0.5, 0.75, 1], [0, 0.5, 1], 'share of Yes', 'entropy', grid=True)
    xs = [k / 200 for k in range(201)]
    s.path(plot_path(P.X, P.Y, xs, [entropy([x, 1 - x]) if 0 < x < 1 else 0 for x in xs]), BLUE, 3)
    for (p, e), lab in zip(pts, ('pure: 0', '3 to 1: 0.811', 'half and half: 1')):
        P.dot((p, e), ORANGE, 6)
        P.label((p, e), lab, -8 if p == 1 else 8, -10, ORANGE, 'end' if p == 1 else 'start', 12.5, 'bold')
    s.text(600, 90, 'Entropy(S) = −Σ P_c log₂ P_c', 13, weight='bold')
    s.text(600, 130, '0: pure, nothing to sort', 12.5, GREEN, 'middle', 'bold')
    s.text(600, 154, '1: as mixed as two classes get', 12.5, RED, 'middle', 'bold')
    s.save('sweep-dt-entropy-curve.svg', OUT)


def ig_schematic():
    s = Svg(720, 300, 'What the information gain formula does. Start with the entropy of the whole set S. Split it on '
                      'attribute a into groups S_v, one for each value v. Work out each group\'s entropy, weight it by the '
                      'group\'s share of the rows, |S_v| / |S|, and add them up. The gain is the entropy before minus that '
                      'weighted entropy after: how much the split reduced the mix')
    box(s, 260, 20, 200, 52, 'S: all the rows', BLUE, 13.5, 'Entropy(S): the mix before')
    for j, (lab, sub) in enumerate((('S₁: rows with a = v₁', 'weight |S₁|/|S|'), ('S₂: rows with a = v₂', 'weight |S₂|/|S|'),
                                   ('…one group per value', ''))):
        x = 40 + j * 230
        box(s, x, 130, 200, 52, lab, ORANGE if j < 2 else GREY, 13, sub or None)
        arrow(s, 360, 72, x + 100, 128, GREY, 1.5)
    s.text(360, 222, 'after = Σ (|S_v|/|S|) × Entropy(S_v): each group\'s mix, weighted by its size', 13, weight='bold')
    s.text(360, 252, 'IG(S, a) = before − after', 15, GREEN, 'middle', 'bold')
    s.text(360, 276, 'big gain: the split left purer groups', 12.5, GREY)
    s.save('sweep-dt-ig-schematic.svg', OUT)


def boosting_round1():
    y = [100, 120, 140, 160]
    f0 = sum(y) / 4
    r0 = [v - f0 for v in y]
    corr = [sum(r0[:2]) / 2] * 2 + [sum(r0[2:]) / 2] * 2
    f1 = [f0 + 0.5 * c for c in corr]
    r1 = [a - b for a, b in zip(y, f1)]
    assert f0 == 130 and r0 == [-30, -10, 10, 30] and corr == [-20, -20, 20, 20]
    assert f1 == [120, 120, 140, 140] and r1 == [-20, 0, 0, 20]
    s = Svg(740, 360, 'Round 1 of boosting on four houses priced 100, 120, 140 and 160 thousand. Round 0 predicts the mean, '
                      '130, for all four, leaving errors of -30, -10, 10 and 30. A tiny tree fitted to those errors predicts -20 '
                      'for the two small houses and +20 for the two big ones. Adding half of that moves the predictions to 120 '
                      'and 140, and the errors shrink to -20, 0, 0 and 20')
    P = Plot(s, 70, 300, 380, 240, (0, 5), (80, 170))
    P.axes([], [100, 120, 130, 140, 160], '', 'price (thousand)', grid=True)
    for i, v in enumerate(y):
        x = i + 1
        P.dot((x, v), INK, 6)
        P.seg((x - 0.3, f0), (x + 0.3, f0), GREY, 2, '5 4')
        P.seg((x - 0.3, f1[i]), (x + 0.3, f1[i]), BLUE, 3)
        if f1[i] != v:
            P.seg((x, f1[i]), (x, v), RED, 1.5, '3 3')
        s.text(P.X(x), P.Y(80) + 18, ['small', 'small', 'big', 'big'][i], 11.5, GREY)
    s.text(560, 60, 'round 0: predict 130 for all', 13, GREY, 'middle', 'bold')
    s.text(560, 82, 'errors −30, −10, 10, 30', 12.5, GREY)
    s.text(560, 122, 'tiny tree on the errors:', 13, weight='bold')
    s.text(560, 144, 'small −20, big +20', 12.5)
    s.text(560, 184, 'round 1: 130 + 0.5 × (∓20)', 13, BLUE, 'middle', 'bold')
    s.text(560, 206, '= 120 (small), 140 (big)', 12.5, BLUE)
    s.text(560, 246, 'errors now −20, 0, 0, 20', 13, RED, 'middle', 'bold')
    s.save('sweep-dt-boosting-round1.svg', OUT)


# ================================================================ lesson 05: model evaluation
TN, FP, FN, TP = 50, 10, 5, 100


def precision_recall():
    prec, rec = TP / (TP + FP), TP / (TP + FN)
    assert round(prec, 3) == 0.909 and round(rec, 3) == 0.952
    s = Svg(760, 350, 'Precision and recall read different parts of the same confusion matrix of 165 predictions (TN 50, '
                      'FP 10, FN 5, TP 100). Precision looks down the predicted-Yes column: of the 110 predicted Yes, 100 '
                      'were right, 0.909. Recall looks along the actual-Yes row: of the 105 real Yes cases, 100 were found, 0.952')
    for k, (title, cells, res, col) in enumerate((('precision: the predicted-Yes column', {(0, 1), (1, 1)},
                                                  '100 / (100 + 10) = 0.909', BLUE),
                                                 ('recall: the actual-Yes row', {(1, 0), (1, 1)},
                                                  '100 / (100 + 5) = 0.952', ORANGE))):
        x0, y0, c = 60 + k * 380, 80, 110
        s.text(x0 + c, 36, title, 14, col, 'middle', 'bold')
        s.text(x0 + c / 2, y0 - 8, 'pred No', 11.5, GREY)
        s.text(x0 + 1.5 * c, y0 - 8, 'pred Yes', 11.5, GREY)
        for r, rl in enumerate(('actual No', 'actual Yes')):
            s.text(x0 - 6, y0 + r * c + c / 2 + 4, rl, 11.5, GREY, 'end')
            for q in range(2):
                val, nm = ((TN, 'TN'), (FP, 'FP'), (FN, 'FN'), (TP, 'TP'))[r * 2 + q]
                on = (r, q) in cells
                s.rect(x0 + q * c, y0 + r * c, c - 4, c - 4, col if on else LIGHT, opacity=0.35 if on else 0.5,
                       stroke=col if on else GREY, width=2 if on else 1)
                s.text(x0 + q * c + c / 2, y0 + r * c + c / 2, nm, 13, weight='bold')
                s.text(x0 + q * c + c / 2, y0 + r * c + c / 2 + 20, str(val), 14)
        s.text(x0 + c, y0 + 2 * c + 30, res, 14, col, 'middle', 'bold')
    s.save('sweep-precision-recall.svg', OUT)


def f1_picture():
    cases = [('the matrix above', 100 / 110, 100 / 105), ('a lopsided model', 1.0, 0.1)]
    out = []
    for name, p, r in cases:
        f1 = 2 * p * r / (p + r)
        out.append((name, p, r, f1, (p + r) / 2))
    assert round(out[0][3], 3) == 0.930 and round(out[1][3], 3) == 0.182 and round(out[1][4], 2) == 0.55
    s = Svg(740, 330, 'F1 is the harmonic mean of precision and recall, so it stays near the smaller of the two. With precision '
                      '0.909 and recall 0.952, F1 is 0.930, close to their plain average. A lopsided model with precision 1.0 '
                      'and recall 0.1 has a plain average of 0.55, but an F1 of only 0.18: one bad number drags F1 down')
    for k, (name, p, r, f1, mean) in enumerate(out):
        x0 = 60 + k * 360
        s.text(x0 + 130, 36, name, 14, weight='bold')
        P = Plot(s, x0, 280, 260, 200, (0, 4), (0, 1))
        P.axes([], [0, 0.5, 1], '', '')
        for j, (lab, v, col) in enumerate((('precision', p, BLUE), ('recall', r, ORANGE), ('plain mean', mean, GREY),
                                           ('F1', f1, GREEN))):
            s.rect(P.X(j + 0.15), P.Y(v), P.X(0.7) - P.X(0), P.Y(0) - P.Y(v), col, opacity=0.75)
            s.text(P.X(j + 0.5), P.Y(v) - 6, fmt(v, 3), 12, col, 'middle', 'bold')
            s.text(P.X(j + 0.5), 298, lab, 11.5)
    s.text(370, 322, 'F1 = 2 × P × R / (P + R)', 13, weight='bold')
    s.save('sweep-f1-harmonic.svg', OUT)


def log_loss():
    pts = [(0.9, 0.105), (0.5, 0.693), (0.1, 2.303)]
    for p, l in pts:
        assert round(-math.log(p), 3) == l
    s = Svg(720, 360, 'The log loss for one sample is minus the log of the probability the model gave the correct class. '
                      'Confident and right, p = 0.9, costs 0.105. Unsure, p = 0.5, costs 0.693. Confident and wrong, giving the '
                      'true class only 0.1, costs 2.303, and the cost grows without limit as p goes to 0')
    P = Plot(s, 70, 310, 420, 250, (0, 1), (0, 4))
    P.axes([0, 0.1, 0.25, 0.5, 0.75, 0.9, 1], [0, 1, 2, 3, 4], 'probability given to the true class, p', 'loss', grid=True)
    xs = [0.02 + k * 0.98 / 200 for k in range(201)]
    s.path(plot_path(P.X, P.Y, xs, [-math.log(x) for x in xs]), RED, 3)
    for p, l in pts:
        P.dot((p, l), BLUE, 6)
        P.label((p, l), f'p = {p}: {l}', 10, -8, BLUE, 'start', 12.5, 'bold')
    s.text(610, 90, 'loss = −log(p)', 14, weight='bold')
    s.text(610, 130, 'right and sure: small', 12.5, GREEN, 'middle', 'bold')
    s.text(610, 154, 'wrong and sure: huge', 12.5, RED, 'middle', 'bold')
    s.text(610, 194, 'log loss = the average', 12, GREY)
    s.text(610, 212, 'over all samples', 12, GREY)
    s.save('sweep-log-loss.svg', OUT)


RENT_Y = [200, 250, 300, 400]
RENT_P = [210, 240, 330, 380]


def reg_numbers():
    e = [y - p for y, p in zip(RENT_Y, RENT_P)]
    n = len(e)
    mae = sum(abs(v) for v in e) / n
    mse = sum(v * v for v in e) / n
    rmse = math.sqrt(mse)
    ybar = sum(RENT_Y) / n
    sst = sum((y - ybar) ** 2 for y in RENT_Y)
    r2 = 1 - sum(v * v for v in e) / sst
    mape = sum(abs(v / y) for v, y in zip(e, RENT_Y)) / n * 100
    assert e == [-10, 10, -30, 20] and mae == 17.5 and mse == 375 and round(rmse, 2) == 19.36
    assert ybar == 287.5 and sst == 21875 and round(r2, 3) == 0.931 and round(mape, 6) == 6
    return e, mae, mse, rmse, ybar, sst, r2, mape


def reg_bars(s, P, preds, col, lab_err=True):
    for i, (y, p) in enumerate(zip(RENT_Y, preds)):
        x = i + 1
        P.dot((x, y), INK, 6)
        P.seg((x - 0.25, p), (x + 0.25, p), col, 3)
        P.seg((x, p), (x, y), RED, 2, '4 3')


def mae_mse():
    e, mae, mse, *_ = reg_numbers()
    s = Svg(760, 360, 'Four flats with yearly rents 200, 250, 300 and 400 thousand naira, predicted as 210, 240, 330 and 380. '
                      'The misses are 10, 10, 30 and 20. MAE averages them as they are: 70 / 4 = 17.5. MSE squares them first, '
                      '100, 100, 900 and 400, and averages those: 1500 / 4 = 375. Squaring makes the one 30 miss count for 60 '
                      'percent of the MSE')
    P = Plot(s, 70, 300, 300, 240, (0, 5), (150, 450))
    P.axes([], [200, 250, 300, 350, 400], '', 'rent (₦ thousand)', grid=True)
    reg_bars(s, P, RENT_P, BLUE)
    for i, v in enumerate(e):
        P.label((i + 1, max(RENT_Y[i], RENT_P[i])), f'miss {abs(v)}', 0, -12, RED, 'middle', 11.5, 'bold')
    s.text(220, 340, 'black: actual   blue: predicted', 11.5, GREY)
    x0 = 430
    s.text(x0, 60, 'the misses as squares (area = miss²):', 13, weight='bold', anchor='start')
    xx = x0
    for v in e:
        a = abs(v) * 3
        s.rect(xx, 190 - a, a, a, RED, opacity=0.25, stroke=RED)
        s.text(xx + a / 2, 210, f'{abs(v)}² = {v * v}', 11.5, RED, 'middle', 'bold')
        xx += a + 22
    s.text(x0, 250, f'MAE = (10 + 10 + 30 + 20) / 4 = {fmt(mae)}', 13, BLUE, 'start', 'bold')
    s.text(x0, 276, f'MSE = (100 + 100 + 900 + 400) / 4 = {fmt(mse)}', 13, ORANGE, 'start', 'bold')
    s.text(x0, 302, 'the 30 miss: 30/70 of the MAE, 900/1500 of the MSE', 12, GREY, 'start')
    s.save('sweep-mae-mse.svg', OUT)


def rmse_r2():
    e, mae, mse, rmse, ybar, sst, r2, _ = reg_numbers()
    s = Svg(760, 360, 'RMSE and R squared for the same four flats. RMSE is the square root of the MSE, √375 = 19.4 thousand '
                      'naira, back in the rent\'s own units. R squared compares the model with always guessing the average rent, '
                      '287.5: the model\'s squared misses add to 1500, the average-guess misses to 21875, so R squared = 1 - 1500 '
                      '/ 21875 = 0.931')
    for k, (title, preds, col, tot) in enumerate((('the model: squared misses add to 1500', RENT_P, BLUE, 1500),
                                                 ('guess the average, 287.5: they add to 21875', [ybar] * 4, GREY, sst))):
        P = Plot(s, 70 + k * 370, 290, 290, 220, (0, 5), (150, 450))
        P.axes([], [200, 300, 400], '', '', grid=True)
        reg_bars(s, P, preds, col)
        s.text(70 + k * 370 + 145, 44, title, 12.5, col, 'middle', 'bold')
        assert tot == sum((y - p) ** 2 for y, p in zip(RENT_Y, preds))
    s.text(220, 326, f'RMSE = √375 = {rmse:.1f}', 14, weight='bold')
    s.text(560, 326, f'R² = 1 − 1500 / 21875 = {r2:.3f}', 14, weight='bold')
    s.save('sweep-rmse-r2.svg', OUT)


def mape_picture():
    e, *_, mape = reg_numbers()
    pct = [abs(v) / y * 100 for v, y in zip(e, RENT_Y)]
    assert [round(v, 6) for v in pct] == [5, 4, 10, 5]
    s = Svg(720, 320, 'MAPE for the same four flats: each miss as a percentage of the actual rent. 10 of 200 is 5 percent, 10 '
                      'of 250 is 4 percent, 30 of 300 is 10 percent and 20 of 400 is 5 percent. Their average, the MAPE, is 6 '
                      'percent. A 10 thousand miss counts for more on a cheap flat than on a dear one')
    P = Plot(s, 70, 270, 400, 200, (0, 4), (0, 12))
    P.axes([], [0, 3, 6, 9, 12], '', 'miss as % of actual', grid=True)
    for i, (v, y) in enumerate(zip(pct, RENT_Y)):
        s.rect(P.X(i + 0.2), P.Y(v), P.X(0.6) - P.X(0), P.Y(0) - P.Y(v), ORANGE, opacity=0.75)
        s.text(P.X(i + 0.5), P.Y(v) - 6, f'{v:g}%', 12.5, ORANGE, 'middle', 'bold')
        s.text(P.X(i + 0.5), 288, f'{abs(e[i])} of {y}', 11.5)
    s.line(P.X(0), P.Y(6), P.X(4), P.Y(6), BLUE, 2, '6 4')
    s.text(P.X(4) + 8, P.Y(6) + 4, 'MAPE = 6%', 13, BLUE, 'start', 'bold')
    s.text(600, 140, '(5 + 4 + 10 + 5) / 4 = 6%', 13, weight='bold')
    s.save('sweep-mape.svg', OUT)


def l2_picture():
    lams = [0, 0.5, 2]
    best = [3 / (1 + l) for l in lams]
    assert best == [3, 2, 1]
    for l, b in zip(lams, best):  # the minimum of (w - 3)^2 + l w^2 is where the slope 2(w - 3) + 2 l w is 0
        assert close(2 * (b - 3) + 2 * l * b, 0)
    s = Svg(720, 360, 'The L2 penalty for one weight w, with a data loss of (w - 3) squared, lowest at w = 3. Adding lambda '
                      'times w squared pulls the lowest point of the total loss towards 0: with lambda 0 it stays at w = 3, with '
                      'lambda 0.5 it moves to w = 2, and with lambda 2 to w = 1. A bigger lambda means a smaller weight')
    P = Plot(s, 70, 310, 420, 260, (-1, 5), (0, 16))
    P.axes([-1, 0, 1, 2, 3, 4, 5], [0, 4, 8, 12, 16], 'weight w', 'total loss', grid=True)
    xs = [-1 + k * 6 / 200 for k in range(201)]
    for l, b, col in zip(lams, best, (GREY, BLUE, ORANGE)):
        f = lambda w: (w - 3) ** 2 + l * w * w
        ws = [w for w in xs if f(w) <= 16]
        s.path(plot_path(P.X, P.Y, ws, [f(w) for w in ws]), col, 3)
        P.dot((b, f(b)), col, 6)
        s.text(520, 200 + 24 * lams.index(l), f'λ = {l}: lowest at w = {fmt(b)}', 12.5, col, 'start', 'bold')
    s.text(600, 90, 'total = (w − 3)² + λw²', 13, weight='bold')
    s.text(600, 120, 'lowest point at w = 3 / (1 + λ)', 12.5)
    s.text(600, 160, 'bigger λ, smaller weight', 12.5, BLUE, 'middle', 'bold')
    s.save('sweep-l2-pull.svg', OUT)


# ================================================================ lesson 06: KNN, distances, LVQ
def euclid_triangle():
    q, p = (3, 3), (6, 5)
    d = math.hypot(p[0] - q[0], p[1] - q[1])
    assert round(d, 2) == 3.61 and (p[0] - q[0]) ** 2 + (p[1] - q[1]) ** 2 == 13
    s = Svg(720, 340, 'The straight-line distance from the new point q (3, 3) to a training point p (6, 5). Across, the '
                      'difference is 3; up, it is 2. Square them, 9 and 4, add, 13, and take the square root: 3.61. It is '
                      'Pythagoras on the two features')
    P = Plot(s, 70, 300, 360, 240, (0, 8), (0, 6))
    P.axes(range(0, 9), range(0, 7), '', '', grid=True)
    P.seg(q, (6, 3), ORANGE, 3)
    P.seg((6, 3), p, BLUE, 3)
    P.seg(q, p, GREEN, 3.5)
    P.dot(q, INK, 6)
    P.label(q, 'q (3, 3), new', -8, 18, INK, 'end', 12, 'bold')
    P.dot(p, RED, 6)
    P.label(p, 'p (6, 5)', 8, -8, RED, 'start', 12, 'bold')
    P.label((4.5, 3), '6 − 3 = 3', 0, 18, ORANGE, 'middle', 12, 'bold')
    P.label((6, 4), '5 − 3 = 2', 8, 4, BLUE, 'start', 12, 'bold')
    P.label((4.5, 4), 'd = 3.61', -10, -6, GREEN, 'end', 13, 'bold')
    s.text(580, 100, 'd = √((6 − 3)² + (5 − 3)²)', 13, weight='bold')
    s.text(580, 126, '= √(9 + 4) = √13 = 3.61', 13, GREEN, 'middle', 'bold')
    s.save('sweep-knn-euclid-triangle.svg', OUT)


def euclid_manhattan():
    p, q = (1, 1), (4, 5)
    e = math.hypot(3, 4)
    m = abs(4 - 1) + abs(5 - 1)
    assert e == 5 and m == 7
    s = Svg(720, 340, 'Euclidean and Manhattan distance between (1, 1) and (4, 5). Euclidean goes straight across: √(3² + 4²) '
                      '= 5. Manhattan walks along the grid, like streets between blocks: 3 across plus 4 up = 7. Every grid '
                      'path that only goes right and up has the same length, 7')
    P = Plot(s, 70, 300, 300, 260, (0, 6), (0, 6))
    P.axes(range(0, 7), range(0, 7), '', '', grid=True)
    for x in range(6):
        for y in range(6):
            s.rect(P.X(x) + 6, P.Y(y + 1) + 6, P.X(1) - P.X(0) - 12, P.Y(0) - P.Y(1) - 12, LIGHT, opacity=0.8)
    P.seg(p, (4, 1), ORANGE, 4)
    P.seg((4, 1), q, ORANGE, 4)
    P.seg(p, (1, 3), PURPLE, 2.5, '6 4')
    P.seg((1, 3), (4, 3), PURPLE, 2.5, '6 4')
    P.seg((4, 3), q, PURPLE, 2.5, '6 4')
    P.seg(p, q, BLUE, 4)
    P.dot(p, INK, 6)
    P.dot(q, INK, 6)
    P.label(p, '(1, 1)', -8, 18, INK, 'end', 12, 'bold')
    P.label(q, '(4, 5)', 8, -8, INK, 'start', 12, 'bold')
    s.text(550, 100, 'Euclidean: √(3² + 4²) = 5', 13.5, BLUE, 'middle', 'bold')
    s.text(550, 140, 'Manhattan: 3 + 4 = 7', 13.5, ORANGE, 'middle', 'bold')
    s.text(550, 164, 'any right-and-up path is 7 (dashed)', 12, PURPLE)
    s.save('sweep-dist-euclid-manhattan.svg', OUT)


def minkowski_balls():
    def mink(x, y, r):
        return max(abs(x), abs(y)) if r == math.inf else (abs(x) ** r + abs(y) ** r) ** (1 / r)
    for x, y, r in ((1, 0, 1), (0.5, 0.5, 1), (math.sqrt(0.5), math.sqrt(0.5), 2), (1, 1, math.inf), (1, 0.3, math.inf)):
        assert close(mink(x, y, r), 1)
    s = Svg(720, 340, 'Every point at Minkowski distance 1 from the centre, for three values of r. With r = 1, Manhattan, they '
                      'form a diamond: (1, 0) and (0.5, 0.5) are both at distance 1. With r = 2, Euclidean, a circle. As r grows '
                      'very large the shape becomes a square, where only the largest single difference counts: (1, 1) is at '
                      'distance 1')
    P = Plot(s, 160, 310, 270, 270, (-1.3, 1.3), (-1.3, 1.3))
    s.line(P.X(-1.3), P.Y(0), P.X(1.3), P.Y(0), GREY, 1)
    s.line(P.X(0), P.Y(-1.3), P.X(0), P.Y(1.3), GREY, 1)
    ts = [k * 2 * math.pi / 240 for k in range(241)]
    for r, col in ((1, ORANGE), (2, BLUE), (math.inf, GREEN)):
        pts = []
        for t in ts:
            c, sn = math.cos(t), math.sin(t)
            k = 1 / mink(c, sn, r)
            pts.append((c * k, sn * k))
        s.path(plot_path(P.X, P.Y, [p[0] for p in pts], [p[1] for p in pts]) + ' Z', col, 3)
    for pt, lab, col in (((1, 0), '(1, 0)', INK), ((0.5, 0.5), '(0.5, 0.5) ', ORANGE), ((1, 1), '(1, 1)', GREEN)):
        P.dot(pt, col, 5)
        P.label(pt, lab.strip(), -8 if lab.endswith(' ') else 8, 16 if lab.endswith(' ') else -6, col,
                'end' if lab.endswith(' ') else 'start', 11.5, 'bold')
    s.text(570, 90, 'distance 1 from the centre:', 13, weight='bold')
    s.text(570, 120, 'r = 1 (Manhattan): diamond', 13, ORANGE, 'middle', 'bold')
    s.text(570, 146, 'r = 2 (Euclidean): circle', 13, BLUE, 'middle', 'bold')
    s.text(570, 172, 'r very large: square', 13, GREEN, 'middle', 'bold')
    s.text(570, 196, '(only the biggest difference counts)', 11.5, GREY)
    s.save('sweep-dist-minkowski-shapes.svg', OUT)


def lvq_alpha():
    w, x = (2, 2), (4, 3)
    moves = {a: (w[0] + a * (x[0] - w[0]), w[1] + a * (x[1] - w[1])) for a in (0.1, 0.5, 1)}
    away = (w[0] - 0.5 * (x[0] - w[0]), w[1] - 0.5 * (x[1] - w[1]))
    assert close(moves[0.1], (2.2, 2.1)) and moves[0.5] == (3, 2.5) and moves[1] == (4, 3) and away == (1, 1.5)
    s = Svg(720, 330, 'How the learning rate alpha sizes an LVQ move. The prototype w (2, 2) and a training point x (4, 3). '
                      'Same class: w moves the fraction alpha of the way towards x: to (2.2, 2.1) with alpha 0.1, to (3, 2.5) '
                      'with alpha 0.5, and all the way to x with alpha 1. Different class: it moves the same fraction away; with '
                      'alpha 0.5, to (1, 1.5)')
    P = Plot(s, 70, 290, 380, 240, (0, 5), (0, 4))
    P.axes(range(0, 6), range(0, 5), '', '', grid=True)
    P.seg(away, x, GREY, 1.5, '5 4')
    P.dot(x, INK, 7)
    P.label(x, 'x (4, 3)', 10, -8, INK, 'start', 12.5, 'bold')
    P.dot(w, BLUE, 7)
    P.label(w, 'w (2, 2)', -10, -10, BLUE, 'end', 12.5, 'bold')
    for a, dx, dy, anc in ((0.1, 8, 20, 'start'), (0.5, 0, -12, 'middle')):
        P.dot(moves[a], GREEN, 5)
        P.label(moves[a], f'α {a}: ({fmt(moves[a][0])}, {fmt(moves[a][1])})', dx, dy, GREEN, anc, 11.5, 'bold')
    P.dot(away, RED, 5)
    P.label(away, 'away, α 0.5: (1, 1.5)', 0, 20, RED, 'middle', 11.5, 'bold')
    s.text(590, 90, 'same class:', 13, GREEN, 'middle', 'bold')
    s.text(590, 112, 'w ← w + α(x − w)', 13, GREEN)
    s.text(590, 152, 'different class:', 13, RED, 'middle', 'bold')
    s.text(590, 174, 'w ← w − α(x − w)', 13, RED)
    s.text(590, 214, 'α = how far along the line', 12, GREY)
    s.save('sweep-lvq-alpha.svg', OUT)


def instance_lazy():
    s = Svg(760, 320, 'Two ways to learn. An eager learner, such as a line fitted to the data, does its work at training time: '
                      'it squeezes the examples into a model, keeps the model and can throw the data away. An instance-based '
                      '(lazy) learner does nothing at training time but store the examples; when a question arrives it finds the '
                      'stored examples most like it and answers from them')
    random.seed(4)
    pts = [(random.uniform(0.5, 4.5), random.uniform(0.5, 3.5)) for _ in range(14)]
    cls = [1 if y > 0.55 * x + 0.6 else 0 for x, y in pts]
    for k, (title, sub) in enumerate((('eager: learn a model, keep the model', 'training: fit the line; prediction: which side?'),
                                     ('lazy: keep every example', 'training: store; prediction: compare with the nearest'))):
        P = Plot(s, 40 + k * 380, 260, 300, 190, (0, 5), (0, 4))
        s.rect(P.X(0), P.Y(4), 300, 190, '#f8fafc', stroke=LIGHT)
        s.text(40 + k * 380 + 150, 40, title, 13.5, BLUE if k == 0 else ORANGE, 'middle', 'bold')
        s.text(40 + k * 380 + 150, 290, sub, 12, GREY)
        for (x, y), c in zip(pts, cls):
            s.circle(P.X(x), P.Y(y), 5, (GREEN if c else RED) if k == 1 else '#d1d5db')
        if k == 0:
            P.seg((0, 0.6), (5, 3.35), BLUE, 3)
        q = (2.6, 2.4)
        P.dot(q, INK, 6)
        P.label(q, '?', 8, -6, INK, 'start', 15, 'bold')
        if k == 1:
            near = sorted(range(len(pts)), key=lambda i: math.dist(pts[i], q))[:3]
            for i in near:
                P.seg(q, pts[i], ORANGE, 1.6, '4 3')
    s.save('sweep-instance-eager-lazy.svg', OUT)


def iris_pipeline():
    n, test = 150, math.ceil(0.25 * 150)
    train = n - test
    assert (train, test) == (112, 38) and round(37 / 38, 2) == 0.97 and round(36 / 38, 2) == 0.95
    s = Svg(760, 260, 'The first KNN model, stage by stage. load_iris gives 150 flowers, each with 4 measurements and one of 3 '
                      'species. train_test_split keeps a quarter aside: 112 flowers to train on and 38 to test with. fit with K = 1 '
                      'only stores the 112. score predicts the 38 test flowers and reports the fraction right: about 0.97, which '
                      'is 37 of the 38')
    stages = [('load_iris()', '150 flowers × 4 features', BLUE), ('train_test_split', '112 train, 38 test', PURPLE),
              ('knn.fit', 'stores the 112', ORANGE), ('knn.score', '37 of 38 right ≈ 0.97', GREEN)]
    for i, (a, b, col) in enumerate(stages):
        x = 20 + i * 185
        box(s, x, 80, 165, 64, a, col, 13.5, b)
        if i < 3:
            arrow(s, x + 167, 112, x + 183, 112, GREY, 1.8)
    s.text(380, 40, 'X: 150 rows × 4 columns;  y: 150 labels, 0, 1 or 2', 13, weight='bold')
    s.text(380, 190, 'the test flowers are never stored, so the score shows how well it does on flowers it has not seen', 12.5, GREY)
    s.save('sweep-knn-iris-pipeline.svg', OUT)


def curse_of_dimensionality():
    rnd = random.Random(11)
    dims = [2, 10, 100, 1000]
    ratios = []
    for d in dims:
        rs = []
        for _ in range(20):
            pts = [[rnd.random() for _ in range(d)] for _ in range(300)]
            q = [rnd.random() for _ in range(d)]
            ds = [math.dist(q, p) for p in pts]
            rs.append(min(ds) / max(ds))
        ratios.append(sum(rs) / len(rs))
    assert all(a < b for a, b in zip(ratios, ratios[1:])) and ratios[0] < 0.1 and ratios[-1] > 0.85, ratios
    s = Svg(720, 340, 'Why too many features hurt KNN, measured. For 300 random points and a random query, the ratio of the '
                      'nearest distance to the farthest, averaged over 20 queries. With 2 features the nearest point is about '
                      f'{ratios[0]:.2f} of the way to the farthest: near really means near. With 1000 features the ratio is about '
                      f'{ratios[-1]:.2f}: every point is almost equally far, so "nearest" stops meaning much')
    P = Plot(s, 80, 280, 400, 220, (0, 4), (0, 1))
    P.axes([], [0, 0.25, 0.5, 0.75, 1], 'number of features', 'nearest ÷ farthest', grid=True)
    for i, (d, r) in enumerate(zip(dims, ratios)):
        s.rect(P.X(i + 0.2), P.Y(r), P.X(0.6) - P.X(0), P.Y(0) - P.Y(r), BLUE, opacity=0.75)
        s.text(P.X(i + 0.5), P.Y(r) - 6, f'{r:.2f}', 12.5, BLUE, 'middle', 'bold')
        s.text(P.X(i + 0.5), 298, str(d), 12)
    s.text(600, 100, 'close to 0: a clear nearest', 12.5, GREEN, 'middle', 'bold')
    s.text(600, 124, 'close to 1: all about equal', 12.5, RED, 'middle', 'bold')
    s.text(600, 164, 'measured: 300 random points,', 11.5, GREY)
    s.text(600, 180, '20 queries per bar', 11.5, GREY)
    s.save('sweep-knn-curse-of-dimensionality.svg', OUT)
    return ratios


if __name__ == '__main__':
    for fn in (decision_trees, entropy_curve, ig_schematic, boosting_round1, precision_recall, f1_picture, log_loss,
               mae_mse, rmse_r2, mape_picture, l2_picture, euclid_triangle, euclid_manhattan, minkowski_balls, lvq_alpha,
               instance_lazy, iris_pipeline, curse_of_dimensionality):
        fn()
    print('machine learning sweep diagrams (batch 1): done')
