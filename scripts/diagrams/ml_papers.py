"""Solve and build the machine-learning (SSG 535) papers.

    python3 scripts/diagrams/ml_papers.py      # run from the vault root

Mock Exam 1 is the real 2025/2026 SSG 535 paper. Its worked solutions already live in
machine-learning/ssg-535-question-bank.md; this script recomputes every number in them
(entropy and gains for Question 1, the error metrics for Question 2, the confusion-matrix
metrics for Question 3), asserts that the bank shows those numbers, and then writes
machine-learning/mock-exam-1.md from the bank, so the paper and the bank can never
disagree. Edit the bank, not the mock; then rerun this.
"""
import math
import os
import re
import sys
from collections import Counter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from svgkit import INK, FONT, save_dot  # noqa: E402

BANK = 'machine-learning/ssg-535-question-bank.md'
MOCK1 = 'machine-learning/mock-exam-1.md'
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
    past = text[text.index('## Past questions'):]
    for num in expected_numbers:
        assert num in past, f'{num} is not in the bank solutions'
    blocks = re.split(r'^### Question (\d): (.+)$', past, flags=re.M)[1:]
    qs = [(int(blocks[i]), blocks[i + 1].strip(), blocks[i + 2]) for i in range(0, len(blocks), 3)]
    assert [q[0] for q in qs] == [1, 2, 3, 4, 5, 6]
    out = ['---', f'id: {MOCK1_ID}', 'kind: exam', 'minutes: 120', 'choose: 4', '---', '',
           '# Machine Learning Mock Exam 1: SSG 535, 2025/2026', '',
           'The real SSG 535 (Introduction to Machine Learning) first-semester exam for 2025/2026, solved. '
           'Take it when you have finished the classic models and model evaluation (sections 03 and 04), '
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
        if '(2 marks)' not in question and '(13 marks)' not in question:
            question += ' *(15 marks)*'
        question += INTRO.get(n, '')
        out += [f'## Question {n}', f'<!-- q: open id="{IDS[n - 1]}" marks="15" -->', '',
                f'**{title}.** ' + question, '',
                '<details><summary>Solution</summary>', '', solution, '', f'**Revise:** {links}.', '', '</details>', '']
    out += ['## About this paper', '',
            'This is the real 2025/2026 first-semester SSG 535 paper. The questions and worked solutions come from '
            '[[machine-learning/ssg-535-question-bank|the SSG 535 question bank]], where some question wording and '
            'the Question 1 table were rebuilt from the worked solutions; check them against the original paper if '
            'you have it. The paper shows marks only for Question 1 (2 + 13), so every question is taken as 15 marks. '
            'Every number in the solutions is recomputed and asserted by `scripts/diagrams/ml_papers.py`, which also '
            'builds this page from the bank: edit the bank, then rerun the script.', '']
    with open(MOCK1, 'w') as f:
        f.write('\n'.join(out))
    print(f'{MOCK1}: {len(qs)} questions')


def main():
    laptop_tree()
    nums = list(q1()) + q2() + q3()
    build_mock1(nums)


if __name__ == '__main__':
    main()
