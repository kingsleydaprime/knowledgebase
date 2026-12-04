"""Draw the pictures for the extra worked examples in Decision Trees 3-6 and
Naive Bayes 1-2 (batch 2 of the ML worked-examples pass).

    python3 scripts/diagrams/ml_more_examples_2.py      # run from the vault root

Each function computes its example's numbers, asserts what the lesson prints,
then draws. If an assert fails, the lesson is wrong: fix the lesson, not the
picture. Output: machine-learning/images/*.svg.
"""
import math
import os
import sys
from collections import Counter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from machine_learning import ORANGE, OUT, Plot, MNB_EMAILS, mnb_fit  # noqa: E402
from ml_more_examples import GREY, FAINT, PURPLE, r, entropy, class_bar, split_box  # noqa: E402
from svgkit import INK, PIX, ACCENT, TRUE, Svg  # noqa: E402


def gini(counts):
    n = sum(counts)
    return 1 - sum((c / n) ** 2 for c in counts)


def weighted(f, groups):
    n = sum(sum(g) for g in groups)
    return sum(sum(g) / n * f(g) for g in groups)


# ---------- Decision Trees 4: Gini impurity of one node ----------

def dt4_ex1_pure_even():
    assert gini([5, 0]) == 0 and gini([3, 3]) == 0.5
    s = Svg(460, 230, 'Gini example 1: a pure node of 5 Yes and 0 No has Gini impurity 0; an even node of 3 Yes and 3 No '
                      'has Gini 0.5, the most for two classes')
    for i, (counts, lab, g, work) in enumerate((([5, 0], '5 Yes, 0 No', '0', '1 − (1² + 0²) = 1 − 1 = 0'),
                                                ([3, 3], '3 Yes, 3 No', '0.5', '1 − (½² + ½²) = 1 − ½ = 0.5'))):
        y = 40 + i * 80
        s.text(110, y + 22, lab, 12, INK, 'end', 'bold')
        class_bar(s, 120, y, 200, 34, counts)
        s.text(330, y + 22, f'Gini = {g}', 13, INK, 'start', 'bold')
        s.text(220, y + 54, work, 11, GREY, 'middle')
    s.text(230, 20, 'green = Yes, red = No', 11, GREY)
    s.text(230, 214, 'Same ends as entropy (0 when pure), but the top for two classes is 0.5, not 1.', 11)
    s.save('dt4-ex1-gini-pure-even.svg', OUT)


def dt4_ex2_curve():
    g = gini([1, 5])
    assert r(g, 3) == 0.278 and g * 36 == 10 or round(g * 36, 9) == 10
    s = Svg(470, 330, 'Gini example 2: 1 Yes and 5 No gives a proportion of one sixth Yes and a Gini impurity of 10/36, '
                      'about 0.278, shown on the two-class Gini curve, which is 0 at the ends and peaks at 0.5 in the middle')
    p = Plot(s, 70, 20, 370, 230, (0, 1), (0, 0.6))
    p.axes('proportion of Yes', 'Gini impurity', xticks=(0, 0.25, 0.5, 0.75, 1), yticks=(0, 0.1, 0.2, 0.3, 0.4, 0.5))
    p.curve([(i / 200, gini([i, 200 - i])) for i in range(201)], PIX, 2.2)
    p.dot(0.5, 0.5, GREY, 5)
    s.text(p.X(0.5), p.Y(0.5) - 10, 'even: 0.5', 11, GREY, 'middle', 'bold')
    p.dot(1 / 6, g, ORANGE, 7)
    s.line(p.X(1 / 6), p.Y(0), p.X(1 / 6), p.Y(g), ORANGE, 1.2, '4 3')
    s.text(p.X(1 / 6) + 10, p.Y(g) + 22, '1 Yes, 5 No: 0.278', 12, ORANGE, 'start', 'bold')
    s.text(235, 318, '1 − (1/36 + 25/36) = 10/36 ≈ 0.278', 12, INK, 'middle', 'bold')
    s.save('dt4-ex2-gini-curve.svg', OUT)


def dt4_ex3_three_classes():
    g = gini([3, 2, 1])
    assert round(g * 36) == 22 and r(g, 3) == 0.611 and r(1 - 1 / 3, 3) == 0.667
    s = Svg(470, 230, 'Gini example 3, three classes: 3 Cinema, 2 Tennis and 1 Shopping out of 6; the squared proportions '
                      'are 9/36, 4/36 and 1/36, adding to 14/36, so the Gini impurity is 22/36, about 0.611; the most '
                      'for three classes is 2/3')
    class_bar(s, 60, 40, 350, 36, [3, 2, 1])
    for lab, x0, w, sq in (('Cinema: 3/6', 60, 175, '(3/6)² = 9/36'), ('Tennis: 2/6', 235, 116.7, '(2/6)² = 4/36'),
                           ('Shop: 1/6', 351.7, 58.3, '(1/6)² = 1/36')):
        s.text(x0 + w / 2, 63, lab, 10, '#ffffff', 'middle', 'bold')
        s.text(x0 + w / 2, 100, sq, 10, INK, 'middle', 'bold')
    s.text(235, 140, 'Gini = 1 − 14/36 = 22/36 ≈ 0.611', 14, INK, 'middle', 'bold')
    s.text(235, 170, 'With 3 classes the top is 1 − 1/3 ≈ 0.667 (all three equal).', 11, GREY)
    s.text(235, 192, 'green = Cinema, red = Tennis, purple = Shopping', 11, GREY)
    s.save('dt4-ex3-gini-three-classes.svg', OUT)


# ---------- Decision Trees 5: entropy against Gini on the same splits ----------

def hg(counts):
    """'H … · G …' for a node, with clean zeros and ones."""
    def f(v):
        v = round(v, 3) + 0.0
        return '0' if v == 0 else '1' if v == 1 else '0.5' if v == 0.5 else f'{v:.3f}'
    return f'H {f(entropy(counts))} · G {f(gini(counts))}'


def both_split(s, ox, parent, groups, names, top=20, w=110, gap=10):
    """A parent box with child boxes underneath, each child showing entropy and Gini."""
    span = len(groups) * w + (len(groups) - 1) * gap
    px = ox + span / 2
    split_box(s, px - 70, top, 140, parent, f'all: {parent[0]} +, {parent[1]} −', hg(parent))
    for j, (g, n) in enumerate(zip(groups, names)):
        bx = ox + j * (w + gap)
        s.line(px, top + 58, bx + w / 2, top + 110, INK, 1.2)
        s.text(bx + w / 2, top + 104, n, 10, GREY, 'middle', 'bold')
        split_box(s, bx, top + 110, w, g, f'{g[0]} +, {g[1]} −', hg(g))


def dt5_ex2_three_way():
    parent, colour, size = [5, 5], ([3, 0], [1, 3], [1, 2]), ([4, 1], [1, 4])
    ig_c, gi_c = 1 - weighted(entropy, colour), weighted(gini, colour)
    ig_s, gi_s = 1 - weighted(entropy, size), weighted(gini, size)
    assert (r(entropy([1, 3]), 3), r(entropy([1, 2]), 3)) == (0.811, 0.918)
    assert r(weighted(entropy, colour), 3) == 0.600 and r(ig_c, 3) == 0.400
    assert (gini([1, 3]), r(gini([1, 2]), 3)) == (0.375, 0.444) and r(gi_c, 3) == 0.283
    assert r(entropy([4, 1]), 3) == 0.722 and r(ig_s, 3) == 0.278 and r(gi_s, 2) == 0.32
    s = Svg(600, 300, 'Entropy and Gini example 2: 5 plus and 5 minus. Colour splits three ways into 3+0−, 1+3− and 1+2−: '
                      'information gain 0.400 and Gini Index 0.283. Size splits into 4+1− and 1+4−: gain 0.278 and Gini Index '
                      '0.32. Both measures pick Colour')
    both_split(s, 15, parent, colour, ('red', 'green', 'blue'), w=105, gap=8)
    s.text(175, 214, 'Colour: gain 0.400, Gini Index 0.283', 12, ACCENT, 'middle', 'bold')
    both_split(s, 372, parent, size, ('small', 'large'), w=105, gap=8)
    s.text(481, 214, 'Size: gain 0.278', 12, TRUE, 'middle', 'bold')
    s.text(481, 232, 'Gini Index 0.32', 12, TRUE, 'middle', 'bold')
    s.text(300, 266, 'H = entropy, G = Gini. Higher gain and lower Gini Index both point to Colour.', 11)
    s.text(300, 286, 'A three-way split works the same: one weighted term per branch.', 11, GREY)
    s.save('dt5-ex2-three-way.svg', OUT)


def dt5_ex3_disagree():
    parent, A, B = [8, 2], ([6, 0], [2, 2]), ([8, 1], [0, 1])
    hA, hB, gA, gB = weighted(entropy, A), weighted(entropy, B), weighted(gini, A), weighted(gini, B)
    assert r(entropy(parent), 3) == 0.722 and r(gini(parent), 2) == 0.32
    assert r(hA, 3) == 0.400 and r(hB, 3) == 0.453 and r(entropy([8, 1]), 3) == 0.503
    assert r(gA, 3) == 0.200 and r(gB, 3) == 0.178 and r(gini([8, 1]), 3) == 0.198
    assert r(entropy(parent) - hA, 3) == 0.322 and r(entropy(parent) - hB, 3) == 0.269
    assert hA < hB and gB < gA                                    # entropy picks A, Gini picks B
    s = Svg(520, 300, 'Entropy and Gini example 3, they disagree: 8 plus and 2 minus. Split A gives 6+0− and 2+2−: weighted '
                      'entropy 0.400 (gain 0.322) and Gini Index 0.200. Split B gives 8+1− and 0+1−: weighted entropy 0.453 '
                      '(gain 0.269) and Gini Index 0.178. Entropy picks A, Gini picks B')
    both_split(s, 20, parent, A, ('A: left', 'A: right'), w=105, gap=10)
    s.text(130, 214, 'A: gain 0.322 ✓ entropy', 12, ACCENT, 'middle', 'bold')
    s.text(130, 232, 'Gini Index 0.200', 12, GREY, 'middle', 'bold')
    both_split(s, 280, parent, B, ('B: left', 'B: right'), w=105, gap=10)
    s.text(390, 214, 'B: gain 0.269', 12, GREY, 'middle', 'bold')
    s.text(390, 232, 'Gini Index 0.178 ✓ Gini', 12, PIX, 'middle', 'bold')
    s.text(260, 266, 'Entropy wants the big pure group (A). Gini is gentler on 8+ 1− and picks B.', 11)
    s.text(260, 286, 'Rare, and the gaps are small, but the two measures are not the same.', 11, GREY)
    s.save('dt5-ex3-disagree.svg', OUT)


# ---------- Decision Trees 6: forests and boosting ----------

def tree_icon(s, x, y, col, label):
    s.add(f'<polygon points="{x},{y} {x - 22},{y + 40} {x + 22},{y + 40}" fill="{col}" fill-opacity="0.25" '
          f'stroke="{col}" stroke-width="1.5"/>')
    s.rect(x - 4, y + 40, 8, 12, '#a16207')
    s.text(x, y + 72, label, 12, col, 'middle', 'bold')


def dt6_ex1_vote():
    votes = ['Yes', 'No', 'Yes', 'Yes', 'No']
    c = Counter(votes)
    assert c == Counter({'Yes': 3, 'No': 2}) and c.most_common(1)[0][0] == 'Yes'
    s = Svg(470, 200, 'Random forest example 1: five trees vote on a loan: Yes, No, Yes, Yes, No; Yes wins 3 to 2, so the '
                      'forest says approve')
    for i, v in enumerate(votes):
        tree_icon(s, 60 + i * 88, 20, ACCENT if v == 'Yes' else TRUE, f'tree {i + 1}: {v}')
    s.text(235, 130, 'Count the votes: Yes 3, No 2', 13, INK, 'middle', 'bold')
    s.text(235, 156, 'The forest predicts Yes (approve).', 13, ACCENT, 'middle', 'bold')
    s.text(235, 184, 'Each tree saw different rows and features, so they make different mistakes.', 11, GREY)
    s.save('dt6-ex1-vote.svg', OUT)


def dt6_ex2_average():
    preds = [118, 125, 96, 130, 121]
    avg = sum(preds) / len(preds)
    assert sum(preds) == 590 and avg == 118
    s = Svg(480, 250, 'Random forest example 2: five regression trees predict a house price of 118, 125, 96, 130 and 121 '
                      'thousand; their average is 590 / 5 = 118; the low tree at 96 is pulled back by the others')
    p = Plot(s, 40, 30, 400, 120, (90, 135), (0, 1))
    for t in (90, 100, 110, 120, 130):
        s.line(p.X(t), p.Y(0), p.X(t), p.Y(1), '#eef2f6', 1)
        s.text(p.X(t), p.Y(0) + 16, str(t), 11)
    s.line(p.X(90), p.Y(0), p.X(135), p.Y(0), INK, 1.2)
    for i, v in enumerate(preds):
        y = 0.2 + 0.15 * i
        p.dot(v, y, ORANGE if v == 96 else PIX, 6)
        s.text(p.X(v) + 9, p.Y(y) + 4, f'tree {i + 1}: {v}', 10, ORANGE if v == 96 else PIX, 'start', 'bold')
    s.line(p.X(avg), p.Y(0), p.X(avg), p.Y(1), ACCENT, 2.2, '6 4')
    s.text(p.X(avg), p.Y(1) - 6, 'average = 118', 12, ACCENT, 'middle', 'bold')
    s.text(240, 196, '(118 + 125 + 96 + 130 + 121) / 5 = 590 / 5 = 118', 13, INK, 'middle', 'bold')
    s.text(240, 222, 'Tree 3 overfit and guessed low; averaging pulls its error back towards the others.', 11)
    s.text(240, 242, 'price, thousands', 10, GREY)
    s.save('dt6-ex2-average.svg', OUT)


def dt6_ex3_bootstrap():
    rows, draw = [1, 2, 3, 4, 5], [2, 5, 2, 1, 5]
    inside, oob = sorted(set(draw)), [x for x in [1, 2, 3, 4, 5] if x not in draw]
    assert inside == [1, 2, 5] and oob == [3, 4]
    assert r((4 / 5) ** 5, 3) == 0.328 and r(0.99 ** 100, 3) == 0.366 and r(math.exp(-1), 3) == 0.368
    s = Svg(480, 250, 'Random forest example 3, a bootstrap sample: from rows 1 to 5, five draws with replacement give 2, 5, '
                      '2, 1, 5; rows 1, 2 and 5 are in the sample and rows 3 and 4 are left out (out of bag); each row has '
                      'a (4/5) to the power 5 = 0.328 chance of being left out')
    s.text(60, 40, 'rows', 12, GREY, 'end', 'bold')
    for i, row in enumerate(rows):
        x = 80 + i * 60
        out = row in oob
        s.rect(x, 20, 46, 30, '#f3f4f6' if out else '#dbeafe', FAINT if out else PIX, 1.4)
        s.text(x + 23, 40, str(row), 13, GREY if out else PIX, 'middle', 'bold')
        if out:
            s.text(x + 23, 66, 'out of bag', 10, TRUE, 'middle', 'bold')
    s.text(60, 110, 'draws', 12, GREY, 'end', 'bold')
    for i, d in enumerate(draw):
        x = 80 + i * 60
        s.rect(x, 90, 46, 30, '#dbeafe', PIX, 1.4)
        s.text(x + 23, 110, str(d), 13, PIX, 'middle', 'bold')
        s.text(x + 23, 136, f'draw {i + 1}', 9, GREY, 'middle')
    s.text(240, 172, 'Rows 2 and 5 were drawn twice; rows 3 and 4 never.', 12, INK, 'middle', 'bold')
    s.text(240, 198, 'Chance a row is never drawn in 5 draws: (4/5)⁵ ≈ 0.328', 12, INK, 'middle')
    s.text(240, 222, 'With many rows it settles near 0.368, so each tree sees about 63% of the rows.', 11, GREY)
    s.save('dt6-ex3-bootstrap.svg', OUT)


def dt6_ex4_boosting():
    y = [100, 120, 140, 160]
    lr = 0.5
    f0 = sum(y) / 4
    assert f0 == 130
    res0 = [v - f0 for v in y]
    assert res0 == [-30, -10, 10, 30]
    leaf = lambda res: [(res[0] + res[1]) / 2] * 2 + [(res[2] + res[3]) / 2] * 2   # small houses | big houses
    t1 = leaf(res0)
    assert t1 == [-20, -20, 20, 20]
    f1 = [f0 + lr * t for t in t1]
    assert f1 == [120, 120, 140, 140]
    res1 = [v - p for v, p in zip(y, f1)]
    assert res1 == [-20, 0, 0, 20]
    t2 = leaf(res1)
    assert t2 == [-10, -10, 10, 10]
    f2 = [p + lr * t for p, t in zip(f1, t2)]
    assert f2 == [115, 115, 145, 145]
    sse = [sum((v - p) ** 2 for v, p in zip(y, f)) for f in ([f0] * 4, f1, f2)]
    assert sse == [2000, 800, 500]
    s = Svg(480, 380, 'Gradient boosting example 4: four houses priced 100, 120, 140, 160. Round 0 predicts the mean, 130, '
                      'for all (squared error 2000). Round 1 adds half of a small tree fitted to the errors: 120, 120, 140, '
                      '140 (error 800). Round 2 adds half of another: 115, 115, 145, 145 (error 500)')
    p = Plot(s, 70, 20, 380, 220, (0.5, 4.5), (90, 170))
    p.axes('house', 'price (thousands)', xticks=(1, 2, 3, 4), yticks=(100, 120, 140, 160))
    for i, v in enumerate(y, start=1):
        p.dot(i, v, INK, 6)
        s.text(p.X(i), p.Y(v) - 12, str(v), 11, INK, 'middle', 'bold')
    for f, col, dash in (([f0] * 4, GREY, '2 3'), (f1, ORANGE, '6 4'), (f2, ACCENT, None)):
        for i, v in enumerate(f, start=1):                      # one short line per house: its prediction
            p.curve([(i - 0.3, v), (i + 0.3, v)], col, 2.4, dash)
    for k, (lab, col) in enumerate((('round 0: 130 everywhere, error 2000', GREY),
                                    ('round 1: 120, 120, 140, 140, error 800', ORANGE),
                                    ('round 2: 115, 115, 145, 145, error 500', ACCENT))):
        s.text(75, 300 + k * 18, lab, 11, col, 'start', 'bold')
    s.text(240, 370, 'Each round fits a small tree to what is still wrong, and adds half of it (learning rate 0.5).', 10, GREY)
    s.save('dt6-ex4-boosting.svg', OUT)


# ---------- Naive Bayes ----------

def score_chain(name, title, rows, caption, note=None):
    """rows: (class, colour, [factor strings], score). Draws the product chain and a bar per class."""
    total = sum(sc for *_, sc in rows)
    h = 70 + len(rows) * 70 + (20 if note else 0)
    s = Svg(500, h, title)
    top = max(sc for *_, sc in rows)
    for i, (cls, col, factors, sc) in enumerate(rows):
        y = 20 + i * 70
        s.text(16, y + 16, cls, 13, col, 'start', 'bold')
        s.text(110, y + 16, ' × '.join(factors) + f' = {sc:.4g}'.replace('= 0.03333', '≈ 0.033').replace('= 0.1667', '≈ 0.167')
               .replace('= 0.3333', '≈ 0.333'), 12, INK, 'start')
        s.rect(110, y + 26, 300 * sc / top if top else 0, 18, col, opacity=0.85)
        s.text(110 + 300 * sc / top + 8 if top else 118, y + 40,
               f'{sc / total:.3f}' if total else 'score 0', 11, col, 'start', 'bold')
    s.text(250, h - 28 - (20 if note else 0), caption, 12, INK, 'middle', 'bold')
    if note:
        s.text(250, h - 22, note, 11, GREY)
    s.text(250, h - 6, 'Numbers after each bar: the score divided by the total, the probability.', 10, GREY)
    s.save(name, OUT)


# Naive Bayes 1's emails: 4 spam, 6 normal. Of the spam, 3 have a link and 2 say "win";
# of the normal, 2 have a link and 1 says "win". 2 spam and 0 normal have a .exe attachment.
NB_PRIOR = {'Spam': 4 / 10, 'Normal': 6 / 10}
NB_P = {'Spam': {'link': 3 / 4, 'win': 2 / 4, 'exe': 2 / 4}, 'Normal': {'link': 2 / 6, 'win': 1 / 6, 'exe': 0 / 6}}


def nb_score(cls, present, absent=()):
    sc = NB_PRIOR[cls]
    for f in present:
        sc *= NB_P[cls][f]
    for f in absent:
        sc *= 1 - NB_P[cls][f]
    return sc


def nb1_examples():
    s1, n1 = nb_score('Spam', ['link', 'win']), nb_score('Normal', ['link', 'win'])
    assert r(s1, 4) == 0.15 and r(n1, 4) == 0.0333 and r(s1 / (s1 + n1), 3) == 0.818
    score_chain('nb1-ex1-both-clues.svg', 'Naive Bayes example 1: an email with a link that says win. Spam scores 0.4 × 3/4 × '
                '2/4 = 0.15, Normal scores 0.6 × 2/6 × 1/6 = 0.033; spam wins with probability 0.818',
                [('Spam', TRUE, ['0.4', '3/4', '2/4'], s1), ('Normal', ACCENT, ['0.6', '2/6', '1/6'], n1)],
                'Spam wins: 0.15 / (0.15 + 0.033) ≈ 0.818')
    s2, n2 = nb_score('Spam', ['link'], ['win']), nb_score('Normal', ['link'], ['win'])
    assert r(s2, 4) == 0.15 and r(n2, 4) == 0.1667 and r(n2 / (s2 + n2), 3) == 0.526
    score_chain('nb1-ex2-missing-clue.svg', 'Naive Bayes example 2: an email with a link that does not say win. Spam scores '
                '0.4 × 3/4 × 2/4 = 0.15, Normal scores 0.6 × 2/6 × 5/6 = 0.167; normal wins with probability 0.526',
                [('Spam', TRUE, ['0.4', '3/4', '(1 − 2/4)'], s2), ('Normal', ACCENT, ['0.6', '2/6', '(1 − 1/6)'], n2)],
                'Normal wins, just: 0.167 / (0.15 + 0.167) ≈ 0.526', 'A missing word is a clue too: use 1 − P.')
    s3, n3 = nb_score('Spam', [], ['link', 'win']), nb_score('Normal', [], ['link', 'win'])
    assert r(s3, 4) == 0.05 and r(n3, 4) == 0.3333 and r(n3 / (s3 + n3), 3) == 0.870
    score_chain('nb1-ex3-no-clues.svg', 'Naive Bayes example 3: an email with no link and no win. Spam scores 0.4 × 1/4 × 2/4 '
                '= 0.05, Normal scores 0.6 × 4/6 × 5/6 = 0.333; normal wins with probability 0.870',
                [('Spam', TRUE, ['0.4', '1/4', '2/4'], s3), ('Normal', ACCENT, ['0.6', '4/6', '5/6'], n3)],
                'Normal wins: 0.333 / (0.05 + 0.333) ≈ 0.870', 'The prior and the absences both lean Normal.')
    s4, n4 = nb_score('Spam', ['link', 'exe'], ['win']), nb_score('Normal', ['link', 'exe'], ['win'])
    assert r(s4, 4) == 0.075 and n4 == 0 and s4 / (s4 + n4) == 1
    score_chain('nb1-ex4-zero.svg', 'Naive Bayes example 4, the zero problem: an email with a link and a .exe file but no win. '
                'Normal has never seen a .exe, so its factor is 0/6 and the whole Normal score is 0, whatever the other '
                'clues say; spam gets probability 1',
                [('Spam', TRUE, ['0.4', '3/4', '2/4', '2/4'], s4), ('Normal', ACCENT, ['0.6', '2/6', '5/6', '0/6'], n4)],
                'One zero wipes out Normal: spam gets probability 1', 'Too sure. Naive Bayes 3 fixes this by adding one.')


def nb2_examples():
    v, total, counts, like = mnb_fit(MNB_EMAILS)
    assert v == 27 and total == {'Spam': 15, 'Normal': 15}
    parts = lambda words, c: math.prod(round(like(w, c) * 42) for w in words)
    sp, no = parts(['free', 'free', 'meeting'], 'Spam'), parts(['free', 'free', 'meeting'], 'Normal')
    assert (sp, no) == (16, 2) and r(sp / (sp + no), 3) == 0.889
    score_chain('nb2-ex3-repeated-word.svg', 'Multinomial naive Bayes example 3, a repeated word: Free free meeting. In 42nds, '
                'Spam is 4 × 4 × 1 = 16 and Normal is 1 × 1 × 2 = 2, so spam wins with probability 16/18 = 0.889',
                [('Spam', TRUE, ['4', '4', '1'], sp), ('Normal', ACCENT, ['1', '1', '2'], no)],
                'In 42nds: 16 against 2, so spam ≈ 0.889', '"free" twice counts twice. The 0.5s and 42s cancel.')
    assert 'hello' not in {w for words, _ in MNB_EMAILS for w in words.lower().split()}
    sp, no = parts(['free', 'lunch'], 'Spam'), parts(['free', 'lunch'], 'Normal')
    assert (sp, no) == (4, 2) and r(sp / (sp + no), 3) == 0.667
    score_chain('nb2-ex4-unknown-word.svg', 'Multinomial naive Bayes example 4: Hello free lunch. Hello is not in the vocabulary, '
                'so it is skipped. In 42nds, Spam is 4 × 1 = 4 and Normal is 1 × 2 = 2, so spam wins with probability 2/3',
                [('Spam', TRUE, ['free 4', 'lunch 1'], sp), ('Normal', ACCENT, ['free 1', 'lunch 2'], no)],
                'In 42nds: 4 against 2, so spam ≈ 0.667', '"hello" was never seen in training, so it is left out.')


def quiz_checks():
    # Decision Trees 3
    assert r(entropy([2, 4]), 3) == 0.918
    assert r(entropy([2, 4]) - weighted(entropy, ([1, 3], [1, 1])), 3) == 0.044
    assert r(entropy([3, 2]) - weighted(entropy, ([0, 1], [2, 1], [1, 0])), 3) == 0.420
    # Decision Trees 4
    assert r(gini([3, 1, 1, 1]), 4) == 0.6667 and r(weighted(gini, ([3, 0], [1, 4])), 4) == 0.2
    # Decision Trees 5
    assert r(1 - weighted(entropy, ([2, 0], [1, 3], [1, 1])), 4) == 0.3444
    assert weighted(gini, ([2, 0], [1, 3], [1, 1])) == 0.3125
    # Decision Trees 6
    assert Counter(['No'] * 4 + ['Yes'] * 3).most_common(1)[0][0] == 'No'
    assert sum([20, 24, 22, 26]) / 4 == 23
    assert sorted({1, 2, 3, 4, 5, 6} - {3, 1, 4, 6}) == [2, 5]
    assert r((3 / 4) ** 4, 4) == 0.3164
    assert 20 + 0.1 * (10 - 20) == 19
    # Naive Bayes 1
    assert r(0.5 * 0.8 / (0.5 * 0.8 + 0.5 * 0.2), 4) == 0.8
    s, n = 0.3 * 0.6 * 0.5, 0.7 * 0.2 * 0.1
    assert r(s / (s + n), 3) == 0.865
    s, n = 0.3 * 0.6 * 0.5, 0.7 * 0.2 * 0.9
    assert n > s and r(s / (s + n), 3) == 0.417
    assert 0.02 / (0.02 + 0.06) == 0.25
    # Naive Bayes 2
    assert (3 * 3 * 2, 1 * 1 * 2) == (18, 2) and 18 / 20 == 0.9
    assert 0.25 * 6 == 0.75 * 2


if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    dt4_ex1_pure_even()
    dt4_ex2_curve()
    dt4_ex3_three_classes()
    dt5_ex2_three_way()
    dt5_ex3_disagree()
    dt6_ex1_vote()
    dt6_ex2_average()
    dt6_ex3_bootstrap()
    dt6_ex4_boosting()
    nb1_examples()
    nb2_examples()
    quiz_checks()
    print('Batch 2 example pictures written to', OUT)
