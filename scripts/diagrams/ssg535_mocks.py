"""Draw the new pictures for SSG 535 Mock Exam 2 (the real 2024/25 paper), and check every number and mark in it.

    python3 scripts/diagrams/ssg535_mocks.py      # run from the vault root

The paper is old-unilag-systems-engineering/500l/ssg-535-mock-exam-2.md. Section A must match the question bank.
Mocks 1 (2025/26) and 3 to 5 (ours) are checked by ml_papers.py. Output: machine-learning/images/ssg535-*.svg.
"""
import math
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ml_papers import PLAY, PLAY_NAMES, entropy, gini, split_scores  # noqa: E402
from svgkit import ACCENT, INK, PIX, TRUE, Svg  # noqa: E402
from systems_simulation import GREY, Plot  # noqa: E402

PAPER = 'old-unilag-systems-engineering/500l/ssg-535-mock-exam-2.md'
BANK = 'machine-learning/question-bank.md'
OUT = 'machine-learning/images'
AMBER = '#f59e0b'

ACTUAL = [88, 78, 64, 92, 57, 70, 88, 68, 72, 60]
PREDICTED = [77.95, 75.54, 65.96, 87.35, 57.40, 69.20, 88.11, 65.86, 69.34, 59.41]
MODELS = {'A': (2750, 2250, 100, 4900), 'B': (4500, 500, 900, 4100), 'C': (3600, 1400, 400, 4600)}  # TP, FN, FP, TN
ALL_DAYS = list(range(1, 11))


# ================================================================ pictures

def root_scores():
    s = Svg(640, 330, 'Information gain and Gini after the split for the four attributes: Weather has the largest gain, 0.400, '
                      'and the smallest Gini, 0.283')
    order = ['Weather', 'Wind', 'Temperature', 'Humidity']
    scores = {n: split_scores(ALL_DAYS, PLAY_NAMES.index(n))[2:] for n in order}
    for k, (head, sub) in enumerate((('Information gain', 'tallest wins'), ('Gini after the split', 'shortest wins'))):
        p = Plot(s, 60 + 310 * k, 62, 250, 200, 0, 4, 0, 0.5)
        s.text(p.left + 125, 24, head, size=14, weight='bold')
        s.text(p.left + 125, 42, sub, size=12, color='#374151')
        p.axes([], [0, 0.1, 0.2, 0.3, 0.4, 0.5], '', '')
        for i, n in enumerate(order):
            x, y = p.P(i + 0.18, scores[n][k])
            s.rect(x, y, 40, p.top + p.h - y, ACCENT if n == 'Weather' else PIX)
            s.text(x + 20, y - 6, f'{scores[n][k]:.3f}', size=12, weight='bold')
            s.text(x + 20, p.top + p.h + 18, n, size=11)
    s.text(320, 312, 'Both measures choose Weather', size=13, color=ACCENT, weight='bold')
    s.save('ssg535-root-scores.svg', OUT)


def error_lines():
    s = Svg(620, 370, 'Actual and predicted values for indexes 0 to 9 with a red line for each miss; the longest is at index 0, '
                      'actual 88 against predicted 77.95')
    p = Plot(s, 70, 50, 510, 240, -0.5, 9.5, 50, 100)
    p.axes(range(10), range(50, 101, 10), 'index', 'value')
    for i, (a, b) in enumerate(zip(ACTUAL, PREDICTED)):
        (x, ya), (_, yb) = p.P(i, a), p.P(i, b)
        s.line(x, ya, x, yb, color=TRUE, width=3)
        s.rect(x - 5, yb - 5, 10, 10, AMBER, INK)
        s.circle(x, ya, 5, PIX, INK)
    x, y = p.P(0, 83)
    s.text(x + 10, y + 4, 'miss 10.05', size=12, color=TRUE, anchor='start', weight='bold')
    s.circle(180, 28, 5, PIX, INK)
    s.text(192, 32, 'actual', anchor='start')
    s.rect(270, 23, 10, 10, AMBER, INK)
    s.text(286, 32, 'predicted', anchor='start')
    s.line(380, 28, 404, 28, color=TRUE, width=3)
    s.text(412, 32, 'the miss', anchor='start')
    s.save('ssg535-error-lines.svg', OUT)


def number_or_class():
    s = Svg(640, 310, 'Regression gives a number: a line through house sizes and prices gives a price for a new house. '
                      'Classification gives a class: a boundary puts a new email with spam or with not spam')
    for left, head, sub, xl, yl in ((60, 'Regression', 'the answer is a number', 'size of the house', 'price'),
                                    (370, 'Classification', 'the answer is a class', 'number of links', 'capital letters')):
        s.text(left + 120, 24, head, size=14, weight='bold')
        s.text(left + 120, 42, sub, size=12, color='#374151')
        s.line(left, 250, left + 240, 250)
        s.line(left, 60, left, 250)
        s.text(left + 120, 272, xl, size=12)
        s.add(f'<text x="{left - 14}" y="155" font-size="12" fill="{INK}" text-anchor="middle" '
              f'font-family="system-ui, sans-serif" transform="rotate(-90 {left - 14} 155)">{yl}</text>')
    s.line(70, 235, 290, 80, color=ACCENT, width=2.5)
    for x, dy in ((90, -14), (115, 12), (145, -10), (200, 14), (235, -12), (270, 10)):
        s.circle(x, 235 - (x - 70) * 155 / 220 + dy, 5, PIX, INK)
    y = 235 - (170 - 70) * 155 / 220
    s.line(170, 250, 170, y, color=TRUE, dash='5 4')
    s.line(170, y, 60, y, color=TRUE, dash='5 4')
    s.circle(170, y, 6, TRUE, INK)
    s.text(66, y - 8, '₦85 million', size=12, color=TRUE, anchor='start', weight='bold')
    s.line(400, 70, 590, 245, color=ACCENT, width=2.5)
    for x, y in ((395, 130), (410, 200), (440, 165), (455, 225), (495, 215)):
        s.circle(x, y, 5, PIX, INK)
    for x, y in ((480, 80), (520, 110), (560, 85), (590, 140), (585, 190)):
        s.rect(x - 5, y - 5, 10, 10, AMBER, INK)
    s.circle(545, 150, 7, TRUE, INK)
    s.text(545, 134, 'new: spam', size=12, color=TRUE, weight='bold')
    s.circle(400, 293, 5, PIX, INK)
    s.text(411, 297, 'not spam', size=12, anchor='start')
    s.rect(505, 288, 10, 10, AMBER, INK)
    s.text(521, 297, 'spam', size=12, anchor='start')
    s.save('ssg535-number-or-class.svg', OUT)


def model_costs():
    s = Svg(620, 370, 'Business cost of three models: A 3,250 but it fails on recall, B 9,500, C 5,400, the cheapest that passes')
    s.text(310, 24, 'Business cost, with a false positive costing 10 and a false negative 1', size=14, weight='bold')
    p = Plot(s, 80, 70, 500, 215, 0, 3, 0, 10000)
    p.axes([], range(0, 10001, 2000), '', 'cost', yfmt=lambda v: f'{v:,}')
    says = {'A': ('fails: recall 55%', TRUE), 'B': ('passes', INK), 'C': ('passes, and cheapest', ACCENT)}
    for i, (name, (_, fn, fp, _)) in enumerate(MODELS.items()):
        x, y1 = p.P(i + 0.25, 10 * fp)
        _, y2 = p.P(0, 10 * fp + fn)
        s.rect(x, y1, 83, p.top + p.h - y1, GREY if name == 'A' else TRUE, opacity=0.8)
        s.rect(x, y2, 83, y1 - y2, '#d1d5db' if name == 'A' else AMBER, opacity=0.8)
        s.text(x + 41, y2 - 8, f'{10 * fp + fn:,}', size=13, weight='bold')
        s.text(x + 41, p.top + p.h + 20, f'Model {name}', size=13, weight='bold')
        s.text(x + 41, p.top + p.h + 38, says[name][0], size=12, color=says[name][1])
    s.rect(130, 42, 12, 12, TRUE, opacity=0.8)
    s.text(148, 53, 'from false positives (bottom)', size=12, anchor='start')
    s.rect(345, 42, 12, 12, AMBER, opacity=0.8)
    s.text(363, 53, 'from false negatives (top)', size=12, anchor='start')
    s.save('ssg535-model-costs.svg', OUT)


# ================================================================ checks

def f5(x):
    return f'{abs(x):.5f}'.rstrip('0').rstrip('.')


def check_tree(q):
    def step(n):
        return q[q.index(f'**Step {n}:'):q.index(f'**Step {n + 1}:')]

    labels = [r[-1] for r in PLAY]
    assert entropy(labels) == 1 and gini(labels) == 0.5
    for i, r in enumerate(PLAY, 1):
        assert f'| {i} | ' + ' | '.join(r) + ' |' in q
    for yes, no, g in ((1, 2, '\\frac{4}{9}'), (1, 3, '\\frac{3}{8}'), (2, 3, '\\frac{12}{25}'), (3, 4, '\\frac{24}{49}')):
        mix = ['Yes'] * yes + ['No'] * no
        row = re.search(rf'^\| {yes} and {no} \| (\S+) \| \${re.escape(g)} = (\S+)\$ \|$', q, re.M)
        assert row and abs(float(row.group(1)) - entropy(mix)) < 6e-6 and abs(float(row.group(2)) - gini(mix)) < 6e-6, (yes, no)
    for n, name in enumerate(('Weather', 'Temperature', 'Humidity', 'Wind'), 3):
        text = step(n)
        parts, h, gain, g = split_scores(ALL_DAYS, PLAY_NAMES.index(name))
        for v, (days, hv, gv) in parts.items():
            yes = sum(PLAY[d - 1][-1] == 'Yes' for d in days)
            row = re.search(rf'^\| {v} \| (.+?) \| (\d) / (\d) \| (\S+) \| (\S+) \|$', text, re.M)
            assert row, v
            assert row.group(1) == ', '.join(map(str, days)), v
            assert (int(row.group(2)), int(row.group(3))) == (yes, len(days) - yes), v
            assert abs(float(row.group(4)) - hv) < 6e-6 and abs(float(row.group(5)) - gv) < 6e-6, v
        for left, value in (('H_{after}', h), ('\\text{Gain}', gain), ('G_{after}', g)):
            assert f'{left} &= {f5(value)}\n' in text, (name, left, value)
        assert re.search(rf'^\| \**{name}\** \| \**{f5(gain)}\** \| \**{f5(g)}\** \|$', step(7), re.M), name
    for n, days, col in ((8, [1, 3, 8], 'Wind'), (9, [5, 6, 7, 10], 'Temperature')):
        _, h, gain, g = split_scores(days, PLAY_NAMES.index(col))
        for left, value in (('H_{after}', h), ('\\text{Gain}', gain), ('G_{after}', g)):
            assert f'{left} &= {f5(value)}\n' in step(n), (n, left, value)
    same = [split_scores([5, 6, 7, 10], c)[1:] for c in (1, 2)]
    assert same[0] == same[1]
    assert all(split_scores([1, 3, 8], c)[1] == 0 for c in (1, 2)) and split_scores([5, 6, 7, 10], 3)[1] == 0


def check_errors(q):
    mean = sum(ACTUAL) / 10
    ratios = [round(abs(a - b) / a + 1e-9, 5) for a, b in zip(ACTUAL, PREDICTED)]
    sse = sum((a - b) ** 2 for a, b in zip(ACTUAL, PREDICTED))
    sst = sum((a - mean) ** 2 for a in ACTUAL)
    assert (sum(ACTUAL), mean, round(sum(ratios), 5), round(sse, 4), round(sst, 1)) == (737, 73.7, 0.32485, 145.3336, 1372.1)
    for i, (a, b) in enumerate(zip(ACTUAL, PREDICTED)):
        assert f'| {i} | {a} | {b:.2f} |\n' in q
        row = [c.strip().replace('−', '-') for c in re.search(rf'^\| {i} \| {a} \| {b:.2f} \| (.+) \|$', q, re.M).group(1).split('|')]
        assert [float(c) for c in row] == [round(a - b, 2), ratios[i], round((a - b) ** 2, 4), round((a - mean) ** 2, 2)], i
    exact = sum(abs(a - b) / a for a, b in zip(ACTUAL, PREDICTED)) * 10
    assert (f'{exact:.2f}', f'{1 - sse / sst:.4f}', f'{math.sqrt(sse / 10):.2f}') == ('3.25', '0.8941', '3.81')
    for bit in ('**0.32485** | **145.3336** | **1372.10**', 'approx 3.25\\%', 'R^2 &= 0.8941', 'approx 3.81', 'about 89%'):
        assert bit in q, bit


def check_models(q):
    want = {}
    for name, (tp, fn, fp, tn) in MODELS.items():
        assert f'| {name} | {tp:,} | {fn:,} | {fp:,} | {tn:,} |' in q
        assert tp + fn == fp + tn == 5000
        p, r = tp / (tp + fp), tp / (tp + fn)
        want[name] = (r, fp / (fp + tn), 10 * fp + fn, p, 2 * p * r / (p + r))
    assert [round(v[0], 4) for v in want.values()] == [0.55, 0.9, 0.72]
    assert [round(want[m][1], 4) for m in 'BC'] == [0.18, 0.08]
    assert [v[2] for v in want.values()] == [3250, 9500, 5400] and want['B'][2] - want['C'][2] == 4100
    assert (round(want['C'][3], 6), round(want['C'][4], 6), round(want['B'][4], 2)) == (0.9, 0.8, 0.87)
    passing = [m for m, v in want.items() if v[0] >= 0.6 and v[1] <= 0.2]
    assert min(passing, key=lambda m: want[m][2]) == 'C'
    p, r = 3000 / 4000, 3000 / 5000            # the "no numbers given" assumption
    assert (p, r, round(2 * p * r / (p + r), 3)) == (0.75, 0.6, 0.667)
    for bit in ('= 0.55\n', '= 0.90\n', '= 0.72\n', '= 0.18\n', '= 0.08\n', '= 9500\n', '= 5400\n', 'F_1 &= 0.80\n'):
        assert bit in q, bit


def check_section_a(q, bank):
    """The 30 questions, options, answers and explanations are the bank's, word for word."""
    def clean(s):
        s = re.sub(r'</?details>|<summary>\w+</summary>', '', s)
        return ' '.join(re.split(r'^###? ', s, flags=re.M)[0].split())
    mine = re.split(r'<!-- q: mcq id="\w{8}" marks="1" -->', q)[1:]
    part = bank[bank.index('## SSG 535 past paper, 2024/25'):bank.index('### Section B Question One')]
    theirs = re.split(r'^\d+\. <!-- q: mcq id="\w{8}" -->', part, flags=re.M)[1:]
    assert len(mine) == len(theirs) == 30
    for n, (a, b) in enumerate(zip(mine, theirs), 1):
        assert clean(a) == clean(b), (n, clean(a), clean(b))
        assert a.count('- [x]') == 1 and a.count('- [ ]') == 3, n


def check_paper():
    with open(PAPER) as f:
        text = f.read()
    with open(BANK) as f:
        bank = f.read()
    for bit in ('minutes: 120\n', 'choose: 3\n', 'out of 70 marks', '**2 hours**'):
        assert bit in text, bit
    qs = re.split(r'^## (?:Question \d|About.*)\n', text, flags=re.M)[1:]
    assert [[int(m) for m in re.findall(r'<!-- q: [^\n]*marks="(\d+)"', q)] for q in qs] == [
        [1] * 30, [20], [10, 10], [2, 6, 2, 10], []]
    ids = re.findall(r'<!-- q: \w+ id="([0-9a-f]{8})"', text)
    assert len(ids) == len(set(ids)) == 37, 'question ids'
    assert not set(ids) & set(re.findall(r'<!-- q: \w+ id="([0-9a-f]{8})"', bank)), 'an id is also in the bank'
    opens = re.findall(r'<!-- q: open [^\n]*marks="(\d+)" -->\n(.*?)<details><summary>Solution</summary>(.*?)</details>', text, re.S)
    assert len(opens) == 7
    for m, body, sol in opens:
        assert re.findall(r'\((\d+) marks?\)', body) == [m], body[:80]
        assert sum(int(x) for x in re.findall(r'\((\d+) marks?[):]', sol)) == int(m), body[:80]
    assert text.count('**Revise:**') == 37
    for block in re.findall(r'\\begin\{aligned\}\n(.*?)\n\\end', text, re.S):
        lines = block.split('\n')
        assert '\\text{put the values in}' in lines[0] and '&&' not in lines[-1], lines   # the equation comes first
        assert all('&&' in ln for ln in lines[:-1]), lines      # notes say the next step; the answer has none
    for img in re.findall(r'\]\(\.\./\.\./([^)]+\.svg)\)', text):
        assert os.path.exists(img), img
    for link in re.findall(r'\[\[([^|\]#]+)', text):
        assert os.path.exists(link + '.md'), link
    check_section_a(qs[0], bank)
    check_tree(qs[1])
    check_errors(qs[2])
    check_models(qs[3])


if __name__ == '__main__':
    for draw in (root_scores, error_lines, number_or_class, model_costs):
        draw()
    check_paper()
    print('all SSG 535 Mock 2 numbers check out')
