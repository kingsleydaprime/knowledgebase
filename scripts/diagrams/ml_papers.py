"""Solve and build the machine-learning (SSG 535) papers.

    python3 scripts/diagrams/ml_papers.py      # run from the vault root

Mock Exam 1 is the real 2025/2026 SSG 535 paper. Its worked solutions already live in
machine-learning/question-bank.md; this script recomputes every number in them
(entropy and gains for Question 1, the error metrics for Question 2, the confusion-matrix
metrics for Question 3), asserts that the bank shows those numbers, and then writes
old-unilag-systems-engineering/500l/ssg-535-mock-exam-1.md from the bank, so the paper and the bank can never
disagree. Edit the bank, not the mock; then rerun this. Mock Exam 2 is the real 2024/25 paper: ssg535_mocks.py
checks it. Mocks 3 to 5 are ours and are checked here; their pictures keep the names paper-ml-m2- to paper-ml-m4-.
"""
import math
import os
import re
import sys
from collections import Counter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from svgkit import INK, FONT, save_dot  # noqa: E402

BANK = 'machine-learning/question-bank.md'
MOCK1 = 'old-unilag-systems-engineering/500l/ssg-535-mock-exam-1.md'
MOCK1_ID = 'da7567a1-7336-4352-88c5-7eff51d95aaa'   # never change: attempts are stored against it


# ---------- Question 1: decision tree (ID3) ----------

LAPTOP = [  # Age, Income, Student, Credit, Buy
    ('Youth', 'High', 'No', 'Fair', 'No'), ('Youth', 'High', 'No', 'Excellent', 'No'),
    ('Middle', 'High', 'No', 'Fair', 'Yes'), ('Senior', 'Medium', 'No', 'Fair', 'Yes'),
    ('Senior', 'Low', 'Yes', 'Fair', 'Yes'), ('Senior', 'Low', 'Yes', 'Excellent', 'No'),
    ('Middle', 'Low', 'Yes', 'Excellent', 'Yes'), ('Youth', 'Medium', 'No', 'Fair', 'No'),
    ('Youth', 'Low', 'Yes', 'Fair', 'Yes'), ('Senior', 'Medium', 'Yes', 'Fair', 'Yes'),
]


def entropy(labels):
    n = len(labels)
    return -sum(c / n * math.log2(c / n) for c in Counter(labels).values())


def gain(rows, col):
    total = entropy([r[-1] for r in rows])
    rest = 0
    for v in {r[col] for r in rows}:
        sub = [r[-1] for r in rows if r[col] == v]
        rest += len(sub) / len(rows) * entropy(sub)
    return total - rest


def q1():
    h = entropy([r[-1] for r in LAPTOP])
    gains = {name: gain(LAPTOP, i) for i, name in enumerate(['Age', 'Income', 'Student', 'Credit Rating'])}
    assert f'{h:.5f}' == '0.97095'
    want = {'Age': '0.32193', 'Income': '0.09546', 'Student': '0.12451', 'Credit Rating': '0.09128'}
    for k, v in want.items():
        assert f'{gains[k]:.5f}' == v, (k, gains[k])
    assert max(gains, key=gains.get) == 'Age'
    return want.values()


NAMES = ['Age', 'Income', 'Student', 'Credit Rating']


def grow(rows, cols):
    labels = {r[-1] for r in rows}
    if len(labels) == 1:
        return labels.pop()
    g = {c: gain(rows, c) for c in cols}
    best = max(g.values())
    # ties go to the attribute with fewer values (Student over Income for Youth: a simpler tree)
    col = min((c for c in cols if abs(g[c] - best) < 1e-12), key=lambda c: len({r[c] for r in rows}))
    return (NAMES[col], {v: grow([r for r in rows if r[col] == v], [c for c in cols if c != col])
                         for v in sorted({r[col] for r in rows})})


def draw_tree(tree, name, title):
    lines, k = [], [0]

    def node(t):
        i = k[0]
        k[0] += 1
        if isinstance(t, str):
            fill = '#d1fae5' if t == 'Yes' else '#fee2e2'
            lines.append(f'n{i} [label="{t}", shape=box, style="rounded,filled", fillcolor="{fill}"];')
        else:
            lines.append(f'n{i} [label="{t[0]}?", shape=ellipse, style=filled, fillcolor="#dbeafe"];')
            for v, sub in t[1].items():
                j = node(sub)
                lines.append(f'n{i} -> n{j} [label="  {v}  "];')
        return i
    node(tree)
    src = (f'digraph {{ bgcolor="white"; pad=0.25; nodesep=0.35; ranksep=0.45;\n'
           f'node [fontname="{FONT}", fontsize=13, color="{INK}", penwidth=1.3];\n'
           f'edge [fontname="{FONT}", fontsize=12, color="{INK}"];\n' + '\n'.join(lines) + '\n}')
    save_dot(src, name, title, 'machine-learning/images')


def laptop_tree():
    tree = grow(LAPTOP, [0, 1, 2, 3])
    assert tree == ('Age', {'Middle': 'Yes', 'Senior': ('Credit Rating', {'Excellent': 'No', 'Fair': 'Yes'}),
                            'Youth': ('Student', {'No': 'No', 'Yes': 'Yes'})}), tree
    lines, k = [], [0]

    def node(t):
        i = k[0]
        k[0] += 1
        if isinstance(t, str):
            fill = '#d1fae5' if t == 'Yes' else '#fee2e2'
            lines.append(f'n{i} [label="{t}", shape=box, style="rounded,filled", fillcolor="{fill}"];')
        else:
            lines.append(f'n{i} [label="{t[0]}?", shape=ellipse, style=filled, fillcolor="#dbeafe"];')
            for v, sub in t[1].items():
                j = node(sub)
                lines.append(f'n{i} -> n{j} [label="  {v}  "];')
        return i
    node(tree)
    src = (f'digraph {{ bgcolor="white"; pad=0.25; nodesep=0.35; ranksep=0.45;\n'
           f'node [fontname="{FONT}", fontsize=13, color="{INK}", penwidth=1.3];\n'
           f'edge [fontname="{FONT}", fontsize=12, color="{INK}"];\n' + '\n'.join(lines) + '\n}')
    save_dot(src, 'paper-ml-laptop-tree.svg', 'The Buy Laptop decision tree: Age at the root; Youth goes to Student '
             '(No gives No, Yes gives Yes); Middle gives Yes; Senior goes to Credit Rating (Excellent gives No, '
             'Fair gives Yes)', 'machine-learning/images')


# ---------- Question 2: regression error metrics ----------

ACTUAL = [120, 135, 150, 160, 170, 165, 180, 175, 190, 200]
FORECAST = [115, 140, 148, 155, 172, 160, 178, 180, 185, 205]


def q2():
    n = len(ACTUAL)
    err = [a - f for a, f in zip(ACTUAL, FORECAST)]
    sse = sum(e * e for e in err)
    mse = sse / n
    rmse = math.sqrt(mse)
    mae = sum(abs(e) for e in err) / n
    mean = sum(ACTUAL) / n
    sst = sum((a - mean) ** 2 for a in ACTUAL)
    r2 = 1 - sse / sst
    assert (sse, mse, sum(abs(e) for e in err), mae, mean, sst) == (187, 18.7, 41, 4.1, 164.5, 5372.5)
    assert f'{rmse:.2f}' == '4.32' and f'{r2:.3f}' == '0.965'
    return ['18.7', '4.32', '4.1', '0.965', '5372.5']


# ---------- Question 3: confusion matrix, with TP = 25 as the bank assumes ----------

def q3(tp=25):
    fp, fn = 40 - tp, 30 - tp
    tn = 70 - fp
    acc = (tp + tn) / 100
    prec = tp / (tp + fp)
    rec = tp / (tp + fn)
    f1 = 2 * prec * rec / (prec + rec)
    spec = tn / (tn + fp)
    assert (fp, fn, tn) == (15, 5, 55)
    assert (acc, prec) == (0.80, 0.625)
    assert f'{rec:.3f}' == '0.833' and f'{f1:.3f}' == '0.714' and f'{spec:.3f}' == '0.786'
    return ['0.625', '0.833', '0.714', '0.786']


# ---------- build Mock 1 from the bank ----------

IDS = ['a7c31e05', '5be94d72', 'e0f6182c', '93d2a4b8', '4f8e0c61', 'c26b7d39']
INTRO = {
    3: '\n\n*The paper gives only the totals, not how many of the 40 predicted cases are real. Take **TP = 25** (true positives: patients who have the condition and were predicted to have it).*',
}


def build_mock1(expected_numbers):
    text = open(BANK).read()
    heads = list(re.finditer(r'^### Question (\d): (.+?) \(SSG 535, 2025/26\)$', text, re.M))
    qs = []
    for m in heads:
        nxt = re.compile(r'^##', re.M).search(text, m.end())
        qs.append((int(m.group(1)), m.group(2).strip(), text[m.end():nxt.start() if nxt else len(text)]))
    qs.sort()
    past = ''.join(body for _, _, body in qs)
    for num in expected_numbers:
        assert num in past, f'{num} is not in the bank solutions'
    assert [q[0] for q in qs] == [1, 2, 3, 4, 5, 6]
    out = ['---', f'id: {MOCK1_ID}', 'kind: exam', 'minutes: 120', 'choose: 4', '---', '',
           '# SSG 535 Mock Exam 1: The 2025/26 Paper', '',
           '**Mock exam 1 is the real SSG 535 (Introduction to Machine Learning) first-semester exam for 2025/2026, solved.**', '',
           'Take it when you have finished the classic models and model evaluation (sections 05 and 06), '
           'or as a final rehearsal before the exam.', '',
           '**Instructions:** there are **6 questions**. Answer **any 4**. Each question carries 15 marks, so the paper '
           'is out of **60 marks**. Time allowed: **2 hours**; a mock exam can\'t be paused. Have paper, a pen and a '
           'calculator ready. Write your answers on paper, then mark yourself against the worked answers after you '
           'hand in; each worked answer shows where the marks go.', '']
    for n, title, body in qs:
        links = re.search(r'^→ (.+)$', body, re.M).group(1)
        question = body[body.index('\n', body.index('→')):body.index('<details>')].strip()
        solution = body[body.index('<details><summary>Solution</summary>') + len('<details><summary>Solution</summary>'):
                        body.rindex('</details>')].strip()
        solution = solution.replace('](images/', '](../../machine-learning/images/')   # the bank sits beside its images
        if '(2 marks)' not in question and '(13 marks)' not in question:
            question += ' *(15 marks)*'
        question += INTRO.get(n, '')
        out += [f'## Question {n}', f'<!-- q: open id="{IDS[n - 1]}" marks="15" -->', '',
                f'**{title}.** ' + question, '',
                '<details><summary>Solution</summary>', '', solution, '', f'**Revise:** {links}.', '', '</details>', '']
    out += ['## About this paper', '',
            'This is the real 2025/2026 first-semester SSG 535 paper. The questions and worked solutions come from '
            '[[machine-learning/question-bank|the question bank]], where some question wording and '
            'the Question 1 table were rebuilt from the worked solutions; check them against the original paper if '
            'you have it. The paper shows marks only for Question 1 (2 + 13), so every question is taken as 15 marks. '
            'Every number in the solutions is recomputed and asserted by `scripts/diagrams/ml_papers.py`, which also '
            'builds this page from the bank: edit the bank, then rerun the script.', '']
    with open(MOCK1, 'w') as f:
        f.write('\n'.join(out))
    print(f'{MOCK1}: {len(qs)} questions')


# ======================================================================
# MOCK EXAM 3 (new questions, SSG 535 format). Every number in
# old-unilag-systems-engineering/500l/ssg-535-mock-exam-3.md is asserted here.
# ======================================================================

def mock3():
    from fractions import Fraction as F
    import statistics

    # Q1: Gini, "Will the customer order jollof delivery?"
    D = [('Sunny', 'Weekend', 'Yes', 'Yes'), ('Rainy', 'Weekend', 'Yes', 'Yes'), ('Sunny', 'Weekday', 'Yes', 'No'),
         ('Rainy', 'Weekday', 'Yes', 'No'), ('Sunny', 'Weekend', 'No', 'No'), ('Rainy', 'Weekend', 'No', 'No'),
         ('Sunny', 'Weekday', 'No', 'No'), ('Rainy', 'Weekday', 'Yes', 'No'), ('Sunny', 'Weekend', 'Yes', 'Yes'),
         ('Rainy', 'Weekday', 'No', 'No')]

    def gini(labels):
        n = len(labels)
        return 1 - sum(F(c, n) ** 2 for c in Counter(labels).values())

    def gidx(rows, a):
        n = len(rows)
        return sum(F(sum(1 for r in rows if r[a] == v), n) * gini([r[-1] for r in rows if r[a] == v])
                   for v in {r[a] for r in rows})

    assert gini([r[-1] for r in D]) == F(21, 50)                           # 0.42
    assert gini(['Yes'] + ['No'] * 4) == F(8, 25) and gini(['Yes'] * 2 + ['No'] * 3) == F(12, 25)
    assert [gidx(D, a) for a in range(3)] == [F(2, 5), F(6, 25), F(3, 10)]   # Weather .40, Day .24, Payday .30
    wk = [r for r in D if r[1] == 'Weekend']
    assert [r[-1] for r in wk] == ['Yes', 'Yes', 'No', 'No', 'Yes'] and gini([r[-1] for r in wk]) == F(12, 25)
    assert gidx(wk, 2) == 0 and gidx(wk, 0) == F(7, 15)                    # Payday 0, Weather 0.467
    assert all(r[-1] == 'No' for r in D if r[1] == 'Weekday')

    draw_tree(('Day', {'Weekday': 'No', 'Weekend': ('Payday', {'Yes': 'Yes', 'No': 'No'})}),
              'paper-ml-m2-jollof-tree.svg',
              'The jollof delivery tree built with the Gini Index: Day at the root; Weekday gives No; Weekend goes '
              'to Payday (Yes gives Yes, No gives No). Weather is never used.')

    # Q2: multinomial naive Bayes with add-one smoothing
    train = [('Scam', 'win cash now'), ('Scam', 'claim cash prize now'), ('Scam', 'win prize'),
             ('Normal', 'see you now'), ('Normal', 'send the cash'), ('Normal', 'see you at church'),
             ('Normal', 'call me now')]
    vocab = {w for _, m in train for w in m.split()}
    cnt = {c: Counter() for c in ('Scam', 'Normal')}
    for c, m in train:
        cnt[c].update(m.split())
    assert len(vocab) == 13 and {c: sum(v.values()) for c, v in cnt.items()} == {'Scam': 9, 'Normal': 13}
    score = {}
    for c in cnt:
        s = F(sum(1 for k, _ in train if k == c), len(train))
        for w in ('win', 'cash', 'now'):
            s *= F(cnt[c][w] + 1, sum(cnt[c].values()) + 13)
        score[c] = s
    assert score == {'Scam': F(3, 7) * F(3, 22) ** 3, 'Normal': F(4, 7) * F(1, 26) * F(2, 26) * F(3, 26)}
    assert abs(float(score['Scam']) - 0.0010867) < 1e-7 and abs(float(score['Normal']) - 0.00019507) < 1e-8
    assert round(float(score['Scam'] / score['Normal']), 2) == 5.57
    assert abs(float(score['Scam'] / sum(score.values())) - 0.848) < 5e-4

    # Q3: KNN, query (30, 4)
    pts = {'A': ((24, 3), 'No'), 'B': ((28, 6), 'Yes'), 'C': ((35, 5), 'Yes'), 'D': ((32, 1), 'No'),
           'E': ((22, 5), 'No'), 'F': ((38, 2), 'Yes')}
    eu = {k: round(math.dist(p, (30, 4)), 2) for k, (p, _) in pts.items()}
    mh = {k: abs(p[0] - 30) + abs(p[1] - 4) for k, (p, _) in pts.items()}
    assert eu == {'A': 6.08, 'B': 2.83, 'C': 5.1, 'D': 3.61, 'E': 8.06, 'F': 8.25}, eu
    assert mh == {'A': 7, 'B': 4, 'C': 6, 'D': 5, 'E': 9, 'F': 10}, mh
    assert sorted(eu, key=eu.get)[:3] == ['B', 'D', 'C'] == sorted(mh, key=mh.get)[:3]
    # scaled: age / 10 makes the visits count; then the order changes
    sc = {k: round(math.dist((p[0] / 10, p[1]), (3.0, 4)), 3) for k, (p, _) in pts.items()}
    assert sc == {'A': 1.166, 'B': 2.01, 'C': 1.118, 'D': 3.007, 'E': 1.281, 'F': 2.154}, sc
    assert sorted(sc, key=sc.get)[:3] == ['C', 'A', 'E']          # Yes, No, No: the vote flips to No

    # Q4: three-class confusion matrix (plantain ripeness) and ROC points
    M = [[18, 2, 0], [3, 20, 2], [0, 4, 11]]
    assert sum(map(sum, M)) == 60 and sum(M[i][i] for i in range(3)) == 49
    P = [F(M[i][i], sum(M[r][i] for r in range(3))) for i in range(3)]
    R = [F(M[i][i], sum(M[i])) for i in range(3)]
    f1 = [2 * p * r / (p + r) for p, r in zip(P, R)]
    assert P == [F(6, 7), F(10, 13), F(11, 13)] and R == [F(9, 10), F(4, 5), F(11, 15)]
    assert [round(float(x), 3) for x in f1] == [0.878, 0.784, 0.786]
    assert round(float(sum(P) / 3), 3) == 0.824 and round(float(sum(R) / 3), 3) == 0.811
    assert round(float(sum(f1) / 3), 3) == 0.816 and round(49 / 60, 3) == 0.817
    scores = [(0.95, 1), (0.85, 1), (0.75, 0), (0.70, 1), (0.60, 1), (0.55, 0), (0.40, 1), (0.30, 0), (0.20, 0), (0.10, 0)]
    def rates(th):
        tp = sum(1 for s_, y in scores if s_ >= th and y)
        fp = sum(1 for s_, y in scores if s_ >= th and not y)
        return F(tp, 5), F(fp, 5)
    assert rates(0.5) == (F(4, 5), F(2, 5)) and rates(0.8) == (F(2, 5), 0)
    pos = [s_ for s_, y in scores if y]
    neg = [s_ for s_, y in scores if not y]
    assert F(sum(1 for a in pos for b in neg if a > b), 25) == F(21, 25)      # AUC 0.84

    # Q5: K-means, k = 2, starting centroids P1 and P3
    X = {'P1': (1, 1), 'P2': (2, 1), 'P3': (1, 3), 'P4': (5, 4), 'P5': (6, 5), 'P6': (7, 4)}
    c, history = [(1, 1), (1, 3)], []
    while True:
        lab = {k: min((0, 1), key=lambda j: math.dist(p, c[j])) for k, p in X.items()}
        new = [tuple(F(sum(X[k][d] for k in X if lab[k] == j), sum(1 for k in X if lab[k] == j)) for d in (0, 1))
               for j in (0, 1)]
        history.append((lab, new))
        if new == c:
            break
        c = new
    assert history[0][0] == {'P1': 0, 'P2': 0, 'P3': 1, 'P4': 1, 'P5': 1, 'P6': 1}
    assert history[0][1] == [(F(3, 2), 1), (F(19, 4), 4)]
    assert history[1][0] == {'P1': 0, 'P2': 0, 'P3': 0, 'P4': 1, 'P5': 1, 'P6': 1}
    assert history[1][1] == [(F(4, 3), F(5, 3)), (6, F(13, 3))] and len(history) == 3
    assert abs(sum(math.dist(X[k], c[lab[k]]) ** 2 for k in X) - 6) < 1e-9
    d1 = {k: (round(math.dist(p, (1, 1)), 2), round(math.dist(p, (1, 3)), 2)) for k, p in X.items()}
    assert d1 == {'P1': (0.0, 2.0), 'P2': (1.0, 2.24), 'P3': (2.0, 0.0), 'P4': (5.0, 4.12), 'P5': (6.4, 5.39),
                  'P6': (6.71, 6.08)}, d1
    assert round(math.dist((5, 4), (1.5, 1)), 2) == 4.61 and math.dist((5, 4), (4.75, 4)) == 0.25
    sse = {j: sum((X[k][0] - c[j][0]) ** 2 + (X[k][1] - c[j][1]) ** 2 for k in X if lab[k] == j) for j in (0, 1)}
    assert sse == {0: F(10, 3), 1: F(8, 3)}
    # assignment step 1, P3's distances to (1.5, 1) and (4.75, 4)
    assert round(math.dist((1, 3), (1.5, 1)), 2) == 2.06 and round(math.dist((1, 3), (4.75, 4)), 2) == 3.88
    a = statistics.mean([math.dist((1, 3), (1, 1)), math.dist((1, 3), (2, 1))])
    b = statistics.mean([math.dist((1, 3), X[k]) for k in ('P4', 'P5', 'P6')])
    assert (round(a, 3), round(b, 3), round((b - a) / b, 2)) == (2.118, 5.197, 0.59), (a, b)
    assert [round(math.dist((1, 3), X[k]), 3) for k in ('P4', 'P5', 'P6')] == [4.123, 5.385, 6.083]

    from svgkit import Svg
    sv = Svg(420, 330, 'K-means with k = 2 on P1(1,1), P2(2,1), P3(1,3), P4(5,4), P5(6,5), P6(7,4): cluster 1 '
                       '(P1, P2, P3) in blue with its final centroid (1.33, 1.67) as a cross; cluster 2 (P4, P5, P6) '
                       'in orange with centroid (6, 4.33). The hollow rings are the starting centroids P1 and P3.')
    ox, oy, u = 45, 290, 45
    X_ = lambda x: ox + u * x  # noqa: E731
    Y_ = lambda y: oy - u * y  # noqa: E731
    for g in range(9):
        sv.line(X_(g), Y_(0), X_(g), Y_(6), '#e5e7eb', 1)
        sv.text(X_(g), Y_(0) + 18, g, 11)
    for g in range(7):
        sv.line(X_(0), Y_(g), X_(8), Y_(g), '#e5e7eb', 1)
        sv.text(X_(0) - 12, Y_(g) + 4, g, 11)
    sv.line(X_(0), Y_(0), X_(8), Y_(0)); sv.line(X_(0), Y_(0), X_(0), Y_(6))  # noqa: E702
    col = {0: '#2563eb', 1: '#ea580c'}
    for k_, pnt in X.items():
        sv.circle(X_(pnt[0]), Y_(pnt[1]), 7, col[lab[k_]])
        sv.text(X_(pnt[0]) + 14, Y_(pnt[1]) - 9, k_, 12, anchor='start')
    for pnt in ((1, 1), (1, 3)):
        sv.circle(X_(pnt[0]), Y_(pnt[1]), 12, 'none', INK)
    for j, cc in enumerate(c):
        x0, y0 = X_(float(cc[0])), Y_(float(cc[1]))
        sv.line(x0 - 8, y0 - 8, x0 + 8, y0 + 8, col[j], 3); sv.line(x0 - 8, y0 + 8, x0 + 8, y0 - 8, col[j], 3)  # noqa: E702
    sv.save('paper-ml-m2-kmeans.svg', 'machine-learning/images')

    # Q6: five-fold cross-validation
    folds = [0.81, 0.78, 0.84, 0.80, 0.77]
    assert round(statistics.mean(folds), 2) == 0.80 and round(statistics.pstdev(folds), 3) == 0.024
    print('mock 3 ok')


# ======================================================================
# MOCK EXAM 4. Every number in old-unilag-systems-engineering/500l/ssg-535-mock-exam-4.md is asserted here.
# ======================================================================

def mock4():
    from itertools import product

    def near(a, b, eps=5e-4):
        return abs(a - b) <= eps

    # Q1: Bayesian network. Rain R, Outage O -> Late L -> Complains C, Misses breakfast M
    pR, pO = 0.3, 0.4
    pL = {(1, 1): 0.9, (1, 0): 0.6, (0, 1): 0.5, (0, 0): 0.1}
    pC, pM = {1: 0.8, 0: 0.1}, {1: 0.7, 0: 0.2}
    pr = lambda r: pR if r else 1 - pR  # noqa: E731
    po = lambda o: pO if o else 1 - pO  # noqa: E731
    assert near(pC[1] * pM[1] * pL[(1, 0)] * pR * (1 - pO), 0.06048, 1e-9)
    assert 1 + 1 + len(pL) + len(pC) + len(pM) == 10 and 2 ** 5 - 1 == 31
    assert near(1.8 ** 2 + 2.2 ** 2, 8.08, 1e-9)
    terms = {k: pL[k] * pr(k[0]) * po(k[1]) for k in product((1, 0), repeat=2)}
    assert [round(terms[k], 3) for k in ((1, 1), (1, 0), (0, 1), (0, 0))] == [0.108, 0.108, 0.14, 0.042]
    PL = sum(terms.values())
    assert near(PL, 0.398, 1e-9) and near(pC[1] * PL + pC[0] * (1 - PL), 0.3786, 1e-9)
    assert near(0.8 * 0.398, 0.3184, 1e-9) and near(0.1 * 0.602, 0.0602, 1e-9)
    assert near((terms[(1, 1)] + terms[(1, 0)]) / PL, 0.5427)                # P(R | L)

    src = (f'digraph {{ bgcolor="white"; pad=0.25; nodesep=0.5; ranksep=0.5;\n'
           f'node [fontname="{FONT}", fontsize=13, color="{INK}", penwidth=1.3, shape=ellipse, style=filled, '
           f'fillcolor="#dbeafe"];\nedge [color="{INK}"];\n'
           'R [label="Rain (R)\\nP(R) = 0.3"]; O [label="Outage (O)\\nP(O) = 0.4"]; L [label="Late (L)"];\n'
           'C [label="Boss complains (C)"]; M [label="Misses breakfast (M)"];\n'
           'R -> L; O -> L; L -> C; L -> M;\n}')
    save_dot(src, 'paper-ml-m3-late-network.svg',
             'The Bayesian network for Question 1: Rain and Outage both point to Late; Late points to Boss '
             'complains and to Misses breakfast. Rain and Outage have no parents.', 'machine-learning/images')

    # Q2: nearest mean and Cohen's kappa
    fresh, spoilt = [(7, 8), (8, 9), (9, 7)], [(3, 2), (2, 4), (4, 3)]
    mean = lambda pts: tuple(sum(c) / len(pts) for c in zip(*pts))  # noqa: E731
    assert mean(fresh) == (8, 8) and mean(spoilt) == (3, 3)
    assert round(math.dist((5, 7), (8, 8)), 2) == 3.16 and round(math.dist((5, 7), (3, 3)), 2) == 4.47
    TP, FN, FP, TN = 50, 10, 8, 32
    p_o = (TP + TN) / 100
    p_e = ((TP + FN) * (TP + FP) + (FP + TN) * (FN + TN)) / 100 ** 2
    assert (p_o, round(p_e, 3), round((p_o - p_e) / (1 - p_e), 2)) == (0.82, 0.516, 0.63)
    assert (TP + FN, TP + FP, FP + TN, FN + TN) == (60, 58, 40, 42)

    # Q3: Gaussian versus Parzen window at x = 8.8
    A, B, x = [1, 3, 3, 11, 12], [6, 7, 7, 8, 7], 8.8
    def gauss(c):
        m = sum(c) / len(c)
        v = sum((t - m) ** 2 for t in c) / len(c)
        return m, v, math.exp(-(x - m) ** 2 / (2 * v)) / math.sqrt(2 * math.pi * v)
    mA, vA, gA = gauss(A)
    mB, vB, gB = gauss(B)
    assert (mA, round(vA, 2), mB, round(vB, 2)) == (6, 20.8, 7, 0.4)
    assert sum((t - 6) ** 2 for t in A) == 104 and round(sum((t - 7) ** 2 for t in B), 6) == 2
    assert (round(gA, 3), round(gB, 3)) == (0.072, 0.011) and gA > gB
    assert (round(math.exp(-2.8 ** 2 / 41.6), 3), round(math.exp(-1.8 ** 2 / 0.8), 4)) == (0.828, 0.0174)
    assert [sum(1 for t in c if x - 1 <= t <= x + 1) / (5 * 2) for c in (A, B)] == [0, 0.1]
    nn = sorted([(round(abs(t - x), 1), 'A') for t in A] + [(round(abs(t - x), 1), 'B') for t in B])[:3]
    assert nn == [(0.8, 'B'), (1.8, 'B'), (1.8, 'B')], nn
    assert round(abs(11 - x), 1) == 2.2

    # Q4: polynomial kernel K(x, y) = (x . y)^2 with phi(v) = (v1^2, sqrt2 v1 v2, v2^2)
    xv, yv = (2, 1), (3, 2)
    phi = lambda v: (v[0] ** 2, math.sqrt(2) * v[0] * v[1], v[1] ** 2)  # noqa: E731
    assert (xv[0] * yv[0] + xv[1] * yv[1]) ** 2 == 64
    assert near(sum(a * b for a, b in zip(phi(xv), phi(yv))), 64, 1e-9)
    assert [round(c, 3) for c in phi(xv)] == [4, 2.828, 1] and [round(c, 3) for c in phi(yv)] == [9, 8.485, 4]
    assert near(math.sqrt(2) * 2 * math.sqrt(2) * 6, 24, 1e-9)
    # linear SVM boundary x1 + x2 - 6 = 0
    assert [1 * a + 1 * b - 6 for a, b in ((2, 3), (5, 4), (3, 3))] == [-1, 3, 0]

    # Q5: LVQ, alpha = 0.2, then PCA variance
    w1, w2, al = (2, 2), (6, 5), 0.2
    assert round(math.dist((3, 1), w1), 2) == 1.41 and math.dist((3, 1), w2) == 5
    w1 = tuple(round(a + al * (b - a), 6) for a, b in zip(w1, (3, 1)))
    assert w1 == (2.2, 1.8)
    assert round(math.dist((4, 4), w1), 2) == 2.84 and round(math.dist((4, 4), w2), 2) == 2.24
    w2 = tuple(round(a - al * (b - a), 6) for a, b in zip(w2, (4, 4)))
    assert w2 == (6.4, 5.2)
    ev = [4.2, 1.5, 0.2, 0.1]
    share = [round(100 * e / sum(ev), 2) for e in ev]
    assert round(sum(ev), 6) == 6 and share == [70, 25, 3.33, 1.67] and share[0] + share[1] == 95

    # Q6: ILP grandparent rule, then logistic regression
    parent = {('ada', 'bola'), ('bola', 'chidi'), ('bola', 'dayo'), ('emeka', 'ada')}
    people = {p_ for pair in parent for p_ in pair}
    gp = {(a, c) for a, b in parent for b2, c in parent if b == b2}
    assert gp == {('ada', 'chidi'), ('ada', 'dayo'), ('emeka', 'bola')}
    pos, neg = {('ada', 'chidi'), ('ada', 'dayo')}, {('bola', 'chidi'), ('ada', 'bola')}
    assert pos <= gp and not (neg & gp)
    too_general = {(a, z) for a, _ in parent for z in people}
    assert ('ada', 'bola') in too_general                                   # covers a negative
    sig = lambda z: 1 / (1 + math.exp(-z))  # noqa: E731
    z1, z2 = 0.8 * 3 + 0.5 * 2 - 4, 0.8 * 4 + 0.5 * 3 - 4
    assert (round(z1, 6), round(z2, 6)) == (-0.6, 0.7)
    assert (round(sig(z1), 3), round(sig(z2), 3)) == (0.354, 0.668)
    assert (round(math.exp(0.6), 4), round(math.exp(-0.7), 4)) == (1.8221, 0.4966)
    assert 0.8 * 5 + 0.5 * 0 == 4                                           # (5, 0) lies on the boundary
    print('mock 4 ok')


# ======================================================================
# MOCK EXAM 5. Every number in old-unilag-systems-engineering/500l/ssg-535-mock-exam-5.md is asserted here.
# ======================================================================

def mock5():
    def near(a, b, eps=5e-4):
        return abs(a - b) <= eps

    # Q1: ID3 on "Will the student attend the Saturday class?"  (Distance, Exam soon, Weather)
    D = [('Near', 'Yes', 'Sunny', 'Yes'), ('Near', 'No', 'Sunny', 'Yes'), ('Far', 'Yes', 'Sunny', 'Yes'),
         ('Far', 'No', 'Rainy', 'No'), ('Near', 'Yes', 'Rainy', 'Yes'), ('Far', 'No', 'Sunny', 'No'),
         ('Far', 'Yes', 'Rainy', 'Yes'), ('Far', 'No', 'Rainy', 'No'), ('Far', 'Yes', 'Sunny', 'Yes'),
         ('Near', 'Yes', 'Sunny', 'Yes')]
    assert near(entropy([r[-1] for r in D]), 0.8813)
    assert [round(gain(D, c), 4) for c in range(3)] == [0.2813, 0.5568, 0.0913]
    assert near(entropy(['Yes'] * 5 + ['No']), 0.6500) and near(entropy(['Yes'] + ['No'] * 3), 0.8113)
    sub = [r for r in D if r[1] == 'No']
    assert [r[-1] for r in sub] == ['Yes', 'No', 'No', 'No'] and all(r[-1] == 'Yes' for r in D if r[1] == 'Yes')
    assert [round(gain(sub, c), 4) for c in (0, 2)] == [0.8113, 0.3113]
    names, NAMES[:] = NAMES[:], ['Distance', 'Exam soon', 'Weather', 'x']
    tree = grow(D, [0, 1, 2])
    NAMES[:] = names
    assert tree == ('Exam soon', {'No': ('Distance', {'Far': 'No', 'Near': 'Yes'}), 'Yes': 'Yes'}), tree
    draw_tree(tree, 'paper-ml-m4-saturday-tree.svg',
              'The Saturday class tree built with information gain: Exam soon at the root; Yes gives Yes; No goes '
              'to Distance (Near gives Yes, Far gives No). Weather is never used.')

    # Q2: regression metrics
    A, P = [50, 40, 60, 80, 70, 100], [45, 44, 63, 72, 70, 106]
    e = [a - p for a, p in zip(A, P)]
    assert e == [5, -4, -3, 8, 0, -6]
    mean_a = sum(A) / 6
    sst, sse = sum((a - mean_a) ** 2 for a in A), sum(x * x for x in e)
    assert (round(sum(map(abs, e)) / 6, 2), sse / 6, math.sqrt(sse / 6)) == (4.33, 25, 5)
    assert (round(mean_a, 2), round(sst, 2), sse, round(1 - sse / sst, 3)) == (66.67, 2333.33, 150, 0.936)
    assert [abs(x) / a * 100 for x, a in zip(e, A)] == [10, 10, 5, 10, 0, 6]
    assert round(sum(abs(x) / a for x, a in zip(e, A)) / 6 * 100, 2) == 6.83

    # Q3: log loss (natural log) for two models on y = 1, 0, 1, 1
    y = [1, 0, 1, 1]
    def ll(pr):
        t = [-math.log(p if yy else 1 - p) for p, yy in zip(pr, y)]
        return [round(v, 3) for v in t], sum(t) / 4
    tx, lx = ll([0.9, 0.2, 0.7, 0.6])
    ty, ly = ll([0.6, 0.4, 0.95, 0.1])
    assert tx == [0.105, 0.223, 0.357, 0.511] and round(lx, 3) == 0.299
    assert ty == [0.511, 0.511, 0.051, 2.303] and round(ly, 3) == 0.844

    # Q4: one SOM step, chain (2,6) - (4,4) - (6,2), x = (5,5), winner rate 0.4, neighbours 0.2
    nodes, xx = [(2, 6), (4, 4), (6, 2)], (5, 5)
    assert [(xx[0] - a) ** 2 + (xx[1] - b) ** 2 for a, b in nodes] == [10, 2, 10]
    move = lambda w, r: tuple(round(a + r * (b - a), 6) for a, b in zip(w, xx))  # noqa: E731
    assert (move(nodes[1], 0.4), move(nodes[0], 0.2), move(nodes[2], 0.2)) == ((4.4, 4.4), (2.6, 5.8), (5.8, 2.6))

    # Q5: weighted criteria (rank 1 best, lowest total wins) and marginal analysis
    comp = {('B', 'P'): -1, ('B', 'Pe'): -1, ('P', 'B'): 1, ('P', 'Pe'): -1, ('Pe', 'B'): 1, ('Pe', 'P'): 1}
    totals = {c: sum(v for (r, col), v in comp.items() if col == c) for c in ('B', 'P', 'Pe')}
    assert totals == {'B': 2, 'P': 0, 'Pe': -2}
    w = (0.5, 0.3, 0.2)
    ranks = {'A': (1, 3, 2), 'B': (3, 1, 1), 'C': (2, 2, 3)}
    tot = {k: round(sum(a * b for a, b in zip(r, w)), 2) for k, r in ranks.items()}
    assert tot == {'A': 1.8, 'B': 2.0, 'C': 2.2} and min(tot, key=tot.get) == 'A'
    mb = [30, 22, 15, 9]
    assert [b - 12 for b in mb] == [18, 10, 3, -3] and sum(1 for b in mb if b > 12) == 3
    assert sum(b - 12 for b in mb[:3]) == 31
    print('mock 5 ok')


# ======================================================================
# QUESTION BANK: the new questions in machine-learning/question-bank.md
# (the SSG 535 ones are checked by q1(), q2(), q3() above).
# ======================================================================

def bank():
    import statistics

    def near(a, b, eps=5e-4):
        return abs(a - b) <= eps

    # 00: dot product, matrix times vector
    assert 2 * 1 + (-1) * 4 + 3 * 2 == 4
    assert (1 * 5 + 2 * 6, 3 * 5 + 4 * 6) == (17, 39)
    # 00: gradient descent on L = (w - 3)^2 from w = 0
    def gd(lr, n):
        w, out = 0.0, []
        for _ in range(n):
            w -= lr * 2 * (w - 3)
            out.append(round(w, 4))
        return out
    assert gd(0.25, 3) == [1.5, 2.25, 2.625] and gd(1.0, 4) == [6, 0, 6, 0]
    # 00: mean, variance, standard deviation; Bayes
    xs = [4, 8, 6, 2, 10]
    assert statistics.mean(xs) == 6 and statistics.pvariance(xs) == 8 and near(statistics.pstdev(xs), 2.828)
    pd_, sens, fpr = 0.02, 0.9, 0.05
    assert near(sens * pd_, 0.018, 1e-12) and near(fpr * (1 - pd_), 0.049, 1e-12)
    assert near(sens * pd_ / (sens * pd_ + fpr * (1 - pd_)), 0.2687)
    # 00: pandas groupby mean
    rows = [('Weekday', 62), ('Weekend', 90), ('Weekday', 58), ('Weekend', 84), ('Weekday', 65)]
    assert {k: statistics.mean(v for d, v in rows if d == k) for k in ('Weekday', 'Weekend')} == {'Weekday': 61.666666666666664, 'Weekend': 87}

    # 01: least squares line and a baseline
    x, y = [1, 2, 3, 4], [3, 5, 7, 10]
    mx, my = statistics.mean(x), statistics.mean(y)
    sxy = sum((a - mx) * (b - my) for a, b in zip(x, y))
    sxx = sum((a - mx) ** 2 for a in x)
    slope = sxy / sxx
    assert (mx, my, sxy, sxx, slope, my - slope * mx) == (2.5, 6.25, 11.5, 5, 2.3, 0.5)
    pred = [round(0.5 + 2.3 * a, 2) for a in x]
    assert pred == [2.8, 5.1, 7.4, 9.7] and round(0.5 + 2.3 * 5, 2) == 12
    assert near(statistics.mean(abs(b - my) for b in y), 2.25, 1e-12)
    assert near(statistics.mean(abs(b - p_) for b, p_ in zip(y, pred)), 0.25, 1e-9)

    # 02: imputation, scaling, splits
    ages = [22, 25, 27, 30, 90]
    assert statistics.mean(ages) == 38.8 and statistics.median(ages) == 27
    v = [10, 20, 30, 40, 50]
    assert statistics.mean(v) == 30 and statistics.pvariance(v) == 200 and near((50 - 30) / math.sqrt(200), 1.414)
    assert (20 - 10) / (50 - 10) == 0.25
    assert (2000 * 70 // 100, 2000 * 15 // 100, 2000 * 15 // 100) == (1400, 300, 300)

    # 03: KNN regression, Bayes on one word, information gain of one split, a linear prediction
    assert statistics.mean([120, 150, 135]) == 135
    assert near(0.4 * 0.5 / (0.4 * 0.5 + 0.6 * 0.05), 0.8696)
    assert near(entropy(['Y'] * 8 + ['N'] * 4), 0.9183) and near(entropy(['Y'] * 2 + ['N'] * 4), 0.9183)
    assert near(entropy(['Y'] * 8 + ['N'] * 4) - 0.5 * entropy(['Y'] * 2 + ['N'] * 4), 0.4591)
    assert 10 + 3 * 4 - 2 * 5 == 12

    # 04: metrics from counts, the imbalanced trap, k-fold sizes
    TP, FP, FN, TN = 40, 10, 20, 130
    P_, R_ = TP / (TP + FP), TP / (TP + FN)
    assert (P_, round(R_, 3), round(2 * P_ * R_ / (P_ + R_), 3), (TP + TN) / 200) == (0.8, 0.667, 0.727, 0.85)
    assert 990 / 1000 == 0.99
    assert (1000 // 5, 1000 - 1000 // 5) == (200, 800)

    # 05: one neuron, parameter count
    z = 0.5 * 2 + 1 * (-1) + (-0.5) * 3 + 1
    assert z == -0.5 and max(0, z) == 0 and near(1 / (1 + math.exp(0.5)), 0.3775)
    assert (4 * 8 + 8, 8 * 3 + 3, 4 * 8 + 8 + 8 * 3 + 3) == (40, 27, 67)

    # 06: parameters of a conv layer
    assert 3 * 3 * 3 * 16 + 16 == 448
    # 07: cosine similarity, softmax of attention scores
    a, b = (1, 2, 2), (2, 1, 2)
    assert sum(p * q for p, q in zip(a, b)) == 8 and near(8 / 9, 0.8889)
    e = [math.exp(t) for t in (2, 1, 0)]
    assert [round(t / sum(e), 3) for t in e] == [0.665, 0.245, 0.09]
    assert (round(e[0], 3), round(e[1], 3), round(sum(e), 3)) == (7.389, 2.718, 11.107)
    # 08: one Q-learning update
    assert near(0.5 + 0.1 * (1 + 0.9 * 0.8 - 0.5), 0.622, 1e-9)
    # 09: a new head on a frozen backbone
    assert 512 * 5 + 5 == 2565
    print('bank ok')


# ======================================================================
# 2024/25 PAPER: Section B Question One, the Play table, worked with
# entropy AND Gini for every split. Every number shown in the bank is asserted here.
# ======================================================================

PLAY = [  # Weather, Temperature, Humidity, Wind, Play?
    ('Sunny', 'Hot', 'High', 'Weak', 'No'), ('Cloudy', 'Hot', 'High', 'Weak', 'Yes'),
    ('Sunny', 'Mild', 'Normal', 'Strong', 'Yes'), ('Cloudy', 'Mild', 'High', 'Strong', 'Yes'),
    ('Rainy', 'Mild', 'High', 'Strong', 'No'), ('Rainy', 'Cool', 'Normal', 'Strong', 'No'),
    ('Rainy', 'Mild', 'High', 'Weak', 'Yes'), ('Sunny', 'Hot', 'High', 'Strong', 'No'),
    ('Cloudy', 'Hot', 'Normal', 'Weak', 'Yes'), ('Rainy', 'Mild', 'High', 'Strong', 'No'),
]
PLAY_NAMES = ['Weather', 'Temperature', 'Humidity', 'Wind']


def gini(labels):
    n = len(labels)
    return 1 - sum((c / n) ** 2 for c in Counter(labels).values())


def split_scores(days, col):
    """For one attribute on the given day numbers: per value (days, entropy, gini), then the
    weighted entropy, the information gain and the Gini Index (weighted Gini)."""
    rows = [PLAY[d - 1] for d in days]
    parts, w_h, w_g = {}, 0, 0
    for v in sorted({r[col] for r in rows}):
        sub = [d for d in days if PLAY[d - 1][col] == v]
        lab = [PLAY[d - 1][-1] for d in sub]
        parts[v] = (sub, entropy(lab), gini(lab))
        w_h += len(sub) / len(days) * entropy(lab)
        w_g += len(sub) / len(days) * gini(lab)
    return parts, w_h, entropy([r[-1] for r in rows]) - w_h, w_g


def past_paper_q1():
    f = lambda x: f'{abs(x) if abs(x) < 1e-12 else x:.5f}'  # noqa: E731
    days = list(range(1, 11))
    lab = [r[-1] for r in PLAY]
    assert (f(entropy(lab)), f(gini(lab))) == ('1.00000', '0.50000')
    want = {  # attribute: ({value: (days, H, G)}, weighted H, gain, Gini Index)
        'Weather': ({'Cloudy': ([2, 4, 9], '0.00000', '0.00000'), 'Rainy': ([5, 6, 7, 10], '0.81128', '0.37500'),
                     'Sunny': ([1, 3, 8], '0.91830', '0.44444')}, '0.60000', '0.40000', '0.28333'),
        'Temperature': ({'Cool': ([6], '0.00000', '0.00000'), 'Hot': ([1, 2, 8, 9], '1.00000', '0.50000'),
                         'Mild': ([3, 4, 5, 7, 10], '0.97095', '0.48000')}, '0.88548', '0.11452', '0.44000'),
        'Humidity': ({'High': ([1, 2, 4, 5, 7, 8, 10], '0.98523', '0.48980'),
                      'Normal': ([3, 6, 9], '0.91830', '0.44444')}, '0.96515', '0.03485', '0.47619'),
        'Wind': ({'Strong': ([3, 4, 5, 6, 8, 10], '0.91830', '0.44444'), 'Weak': ([1, 2, 7, 9], '0.81128', '0.37500')},
                 '0.87549', '0.12451', '0.41667'),
    }
    for c, name in enumerate(PLAY_NAMES):
        parts, wh, g, wg = split_scores(days, c)
        got = ({v: (s, f(h), f(gi)) for v, (s, h, gi) in parts.items()}, f(wh), f(g), f(wg))
        assert got == want[name], (name, got)
    # Both criteria choose Weather: the largest gain and the smallest Gini Index.
    # Sunny branch (days 1, 3, 8): Temperature and Humidity both split it perfectly; Wind does not.
    sunny = {name: split_scores([1, 3, 8], c)[1:] for c, name in enumerate(PLAY_NAMES) if c}
    assert {k: tuple(f(x) for x in v) for k, v in sunny.items()} == {
        'Temperature': ('0.00000', '0.91830', '0.00000'), 'Humidity': ('0.00000', '0.91830', '0.00000'),
        'Wind': ('0.66667', '0.25163', '0.33333')}
    # Rainy branch (days 5, 6, 7, 10): Wind splits it perfectly.
    rainy = {name: split_scores([5, 6, 7, 10], c)[1:] for c, name in enumerate(PLAY_NAMES) if c}
    assert {k: tuple(f(x) for x in v) for k, v in rainy.items()} == {
        'Temperature': ('0.68872', '0.12256', '0.33333'), 'Humidity': ('0.68872', '0.12256', '0.33333'),
        'Wind': ('0.00000', '0.81128', '0.00000')}
    tree = ('Weather', {'Cloudy': 'Yes', 'Rainy': ('Wind', {'Strong': 'No', 'Weak': 'Yes'}),
                        'Sunny': ('Humidity', {'High': 'No', 'Normal': 'Yes'})})

    def predict(t, r):
        while not isinstance(t, str):
            t = t[1][r[PLAY_NAMES.index(t[0])]]
        return t
    assert all(predict(tree, r) == r[-1] for r in PLAY)
    draw_tree(tree, 'paper-ml-play-tree.svg', 'The Play decision tree: Weather at the root; Cloudy gives Yes; '
              'Sunny goes to Humidity (High gives No, Normal gives Yes); Rainy goes to Wind (Strong gives No, '
              'Weak gives Yes)')
    # every number above appears in the bank
    text = open(BANK).read()
    sec = text[text.index('## SSG 535 past paper, 2024/25'):text.index('## About this question bank')]
    for v in want.values():
        for s in [*[x for p in v[0].values() for x in p[1:]], *v[1:]]:
            if s not in ('0.00000', '1.00000', '0.50000'):
                assert s.rstrip('0') in sec, s
    for s in ['0.25163', '0.66667', '0.33333', '0.68872', '0.12256', '0.91830', '0.81128']:
        assert s.rstrip('0') in sec, s
    print('past paper q1 ok')


def main():
    laptop_tree()
    past_paper_q1()
    nums = list(q1()) + q2() + q3()
    build_mock1(nums)
    mock3()
    mock4()
    mock5()
    bank()


if __name__ == '__main__':
    main()
