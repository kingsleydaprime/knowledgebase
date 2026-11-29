"""Draw the pictures for machine-learning section 01 (the types of learning, the
workspace, the toolkit and scikit-learn) as small SVG files.

    python3 scripts/diagrams/ml_foundations.py      # run from the vault root

Every worked example in those lessons is computed here first and asserted, so a
picture can never disagree with the lesson's numbers: the six-day rain example
(what LinearRegression.fit learns, and the three algorithms on the same days), the scaler example, the self-training rounds,
the corridor values, the next-word pairs and the customer groups. Graphviz (`dot`)
must be installed. Output: machine-learning/images/ml-*.svg.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from svgkit import INK, PIX, PIX2, TRUE, ACCENT, FONT, Svg, save_dot  # noqa: E402

OUT = os.path.join('machine-learning', 'images')
ORANGE = '#f59e0b'
SOFT = '#374151'


def graph(name, title, body, rankdir='LR', extra=''):
    src = (f'digraph {{ bgcolor="white"; pad=0.25; rankdir={rankdir}; nodesep=0.35; ranksep=0.4; {extra}\n'
           f'node [fontname="{FONT}", fontsize=13, shape=box, style="rounded,filled", fillcolor="#dbeafe", '
           f'color="{INK}", penwidth=1.3];\nedge [fontname="{FONT}", fontsize=11, color="{INK}", fontcolor="{SOFT}"];\n'
           f'{body}\n}}')
    save_dot(src, name, title, OUT)


def arrows(s):
    s.add('<defs>' + ''.join(
        f'<marker id="m{i}" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" '
        f'orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" fill="{c}"/></marker>'
        for i, c in enumerate((INK, ACCENT, ORANGE, TRUE))) + '</defs>')
    return {INK: 'url(#m0)', ACCENT: 'url(#m1)', ORANGE: 'url(#m2)', TRUE: 'url(#m3)'}


def arrow(s, mk, x1, y1, x2, y2, color=INK, width=1.8):
    s.add(f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{color}" '
          f'stroke-width="{width}" marker-end="{mk[color]}"/>')


def box(s, x, y, w, h, fill, label, sub=None, size=13):
    s.add(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="10" fill="{fill}" stroke="{INK}" stroke-width="1.3"/>')
    if sub:
        s.text(x + w / 2, y + h / 2 - 3, label, size, weight='bold')
        s.text(x + w / 2, y + h / 2 + 14, sub, 10.5, SOFT)
    else:
        s.text(x + w / 2, y + h / 2 + 5, label, size, weight='bold')


# ---------- Types of Learning 1: the four types, and supervised learning ----------

def four_types():
    graph('ml-four-types.svg',
          'Which type of learning you have depends on what your data comes with: every example has its answer '
          '(supervised), no answers (unsupervised), a few answers and many without (semi-supervised), answers hidden '
          'inside the data itself (self-supervised), or only a reward after each try (reinforcement)',
          'q [label="What does your data\\ncome with?", fillcolor="#f3f4f6"];'
          'a [label="Supervised\\nlearn from the answers"]; b [label="Unsupervised\\nfind the structure", fillcolor="#d1fae5"];'
          'c [label="Semi-supervised\\na few answers go far", fillcolor="#fef3c7"];'
          'd [label="Self-supervised\\nhide part, predict it", fillcolor="#ede9fe"];'
          'e [label="Reinforcement\\nlearn from reward", fillcolor="#fee2e2"];'
          'q -> a [label=" every example\\n has its answer"]; q -> b [label=" no answers\\n at all"];'
          'q -> c [label=" a few answers,\\n many without"]; q -> d [label=" the answer is\\n inside the data"];'
          'q -> e [label=" only a score\\n after each try"];', rankdir='TB')


def supervised_flow():
    s = Svg(640, 230, 'Supervised learning: past days with their answers go into training, which makes a model; '
            'the model then takes a new day without an answer and predicts it')
    mk = arrows(s)
    s.text(110, 26, 'Training data: inputs AND answers', 12, weight='bold')
    rows = [('Sat, rain', '57'), ('Mon, dry', '70'), ('Fri, dry', '74')]
    for i, (inp, out) in enumerate(rows):
        y = 40 + i * 34
        s.rect(20, y, 120, 26, '#dbeafe', INK)
        s.text(80, y + 18, inp, 12)
        s.rect(146, y, 60, 26, '#d1fae5', INK)
        s.text(176, y + 18, out + ' plates', 11)
    s.text(80, 160, 'input', 11, SOFT)
    s.text(176, 160, 'answer (label)', 11, SOFT)
    arrow(s, mk, 214, 90, 268, 90)
    box(s, 272, 64, 110, 52, '#fef3c7', 'training', 'find the pattern')
    arrow(s, mk, 386, 90, 436, 90)
    box(s, 440, 64, 90, 52, '#ede9fe', 'model', 'the pattern')
    s.rect(400, 170, 120, 26, '#dbeafe', INK)
    s.text(460, 188, 'Sun, rain', 12)
    s.text(460, 214, 'new day: no answer yet', 11, SOFT)
    arrow(s, mk, 485, 166, 485, 120, ACCENT)
    arrow(s, mk, 534, 90, 580, 90, ACCENT)
    s.text(606, 86, '56', 15, ACCENT, weight='bold')
    s.text(606, 104, 'plates', 11, ACCENT)
    s.text(600, 130, 'prediction', 11, SOFT)
    s.save('ml-supervised-flow.svg', OUT)


def class_vs_reg():
    s = Svg(620, 200, 'Classification picks one answer from a fixed list, like spam or not spam; regression predicts '
            'a number on a scale, like 56.4 plates')
    s.text(150, 28, 'Classification: pick from a list', 13, weight='bold')
    for i, (lab, on) in enumerate((('spam', True), ('not spam', False))):
        x = 50 + i * 110
        s.rect(x, 60, 95, 40, '#d1fae5' if on else '#f3f4f6', ACCENT if on else INK, 2 if on else 1)
        s.text(x + 47, 85, lab, 13, weight='bold' if on else 'normal')
    s.text(150, 135, 'the answer is one box', 12, SOFT)
    s.text(460, 28, 'Regression: a number on a scale', 13, weight='bold')
    s.line(330, 90, 590, 90, INK, 2)
    for v in range(0, 121, 20):
        x = 330 + v / 120 * 260
        s.line(x, 85, x, 95, INK, 1.5)
        s.text(x, 112, v, 11)
    xv = 330 + 56.4 / 120 * 260
    s.circle(xv, 90, 7, TRUE)
    s.text(xv, 70, '56.4 plates', 12, TRUE, weight='bold')
    s.text(460, 140, 'the answer can be anywhere on the line', 12, SOFT)
    s.save('ml-class-vs-reg.svg', OUT)


def samples_features():
    s = Svg(640, 220, 'A dataset is a table: each row is one sample (one day), each column is one feature '
            '(weekday, rained, payday week), and the last column is the label the model learns to predict')
    head = ['date', 'weekday', 'rained', 'payday_week', 'plates_sold']
    rows = [['2024-01-01', 'Monday', '0', '0', '61'], ['2024-01-02', 'Tuesday', '0', '0', '51'],
            ['2024-01-03', 'Wednesday', '0', '0', '63']]
    ws = [100, 100, 80, 110, 100]
    x0, y0 = 40, 40
    xs = [x0]
    for w in ws:
        xs.append(xs[-1] + w)
    for j, h in enumerate(head):
        fill = '#d1fae5' if j == 4 else ('#dbeafe' if j in (1, 2, 3) else '#f3f4f6')
        s.rect(xs[j], y0, ws[j], 30, fill, INK)
        s.text(xs[j] + ws[j] / 2, y0 + 20, h, 12, weight='bold')
    for i, r in enumerate(rows):
        y = y0 + 30 + i * 28
        s.rect(xs[0], y, sum(ws), 28, ORANGE if i == 1 else '#ffffff', INK, 1, 0.18 if i == 1 else 1)
        for j, v in enumerate(r):
            s.text(xs[j] + ws[j] / 2, y + 19, v, 12)
    s.text(xs[1] + 145, 186, 'features (the inputs)', 12, PIX, weight='bold')
    s.line(xs[1] + 5, 172, xs[4] - 5, 172, PIX, 2)
    s.text(xs[4] + 50, 186, 'label (the answer)', 12, ACCENT, weight='bold')
    s.line(xs[4] + 5, 172, xs[5] - 5, 172, ACCENT, 2)
    s.text(xs[5] + 8, y0 + 30 + 28 + 19, '← one sample', 12, '#b45309', anchor='start', weight='bold')
    s.save('ml-samples-features.svg', OUT)


# ---------- Types of Learning 2: unsupervised learning ----------

CUSTOMERS = [(5, 1), (6, 1), (5, 2), (6, 1), (1, 6), (2, 5), (1, 5), (2, 6)]


def kmeans2(points):
    cs = [points[0], points[4]]
    for _ in range(20):
        groups = [[], []]
        for p in points:
            d = [(p[0] - c[0]) ** 2 + (p[1] - c[1]) ** 2 for c in cs]
            groups[d.index(min(d))].append(p)
        cs = [(sum(x for x, _ in g) / len(g), sum(y for _, y in g) / len(g)) for g in groups]
    return cs, groups


def customer_groups():
    cs, groups = kmeans2(CUSTOMERS)
    assert cs == [(5.5, 1.25), (1.5, 5.5)], cs
    assert len(groups[0]) == len(groups[1]) == 4
    s = Svg(560, 330, 'Eight customers plotted by orders per week and plates per order, with no labels: '
            'clustering finds two groups, office workers (about 5.5 orders a week, 1.25 plates each) '
            'and families (about 1.5 orders a week, 5.5 plates each)')
    X = lambda v: 70 + v * 60
    Y = lambda v: 290 - v * 38
    for v in range(0, 8):
        s.line(X(v), Y(0), X(v), Y(7), '#eef2f6', 1)
        s.text(X(v), Y(0) + 18, v, 11)
    for v in range(0, 8):
        s.line(X(0), Y(v), X(7), Y(v), '#eef2f6', 1)
        s.text(X(0) - 12, Y(v) + 4, v, 11)
    s.line(X(0), Y(0), X(7), Y(0), INK, 1.5)
    s.line(X(0), Y(0), X(0), Y(7), INK, 1.5)
    s.text(X(3.5), 325, 'orders per week', 12, weight='bold')
    s.add(f'<text x="22" y="{Y(3.5)}" font-size="12" font-weight="bold" fill="{INK}" text-anchor="middle" '
          f'font-family="system-ui, sans-serif" transform="rotate(-90 22 {Y(3.5)})">plates per order</text>')
    names = ['office workers', 'families']
    colors = [PIX, ACCENT]
    for g, c, col, nm in zip(groups, cs, colors, names):
        s.add(f'<ellipse cx="{X(c[0]):.1f}" cy="{Y(c[1]):.1f}" rx="58" ry="40" fill="{col}" fill-opacity="0.10" '
              f'stroke="{col}" stroke-dasharray="5 4"/>')
        for p in g:
            s.circle(X(p[0]), Y(p[1]), 7, col)
        s.add(f'<path d="M{X(c[0]) - 6:.1f},{Y(c[1]):.1f} h12 M{X(c[0]):.1f},{Y(c[1]) - 6:.1f} v12" '
              f'stroke="{ORANGE}" stroke-width="3"/>')
    s.text(X(5.5), Y(1.25) - 62, 'office workers', 13, PIX, weight='bold')
    s.text(X(5.5), Y(1.25) - 46, 'centre (5.5, 1.25)', 11, PIX)
    s.text(X(1.5) + 95, Y(5.5) - 8, 'families', 13, ACCENT, weight='bold', anchor='start')
    s.text(X(1.5) + 95, Y(5.5) + 8, 'centre (1.5, 5.5)', 11, ACCENT, anchor='start')
    s.save('ml-customer-groups.svg', OUT)


ORDERS = [3, 2, 4, 3, 2, 3, 40, 3, 2, 4]


def anomaly_orders():
    mean = sum(ORDERS) / len(ORDERS)
    sd = math.sqrt(sum((v - mean) ** 2 for v in ORDERS) / len(ORDERS))
    normal = [v for v in ORDERS if v != 40]
    nm = sum(normal) / len(normal)
    assert nm == 26 / 9 and round(nm, 1) == 2.9
    s = Svg(560, 240, 'Ten orders by number of plates: nine are 2 to 4 plates, and one is 40 plates, far above '
            'the rest; anomaly detection flags the 40-plate order as unusual')
    base = 200
    for i, v in enumerate(ORDERS):
        x = 50 + i * 48
        h = v * 4
        col = TRUE if v == 40 else PIX
        s.rect(x, base - h, 32, h, col)
        s.text(x + 16, base - h - 6, v, 12, col, weight='bold')
        s.text(x + 16, base + 18, f'#{i + 1}', 11, SOFT)
    s.line(40, base, 540, base, INK, 1.5)
    s.text(290, 28, 'Plates in each order', 13, weight='bold')
    s.text(392, 52, 'unusual: check it!', 12, TRUE, anchor='start', weight='bold')
    s.save('ml-anomaly-orders.svg', OUT)


# ---------- Types of Learning 3: semi-supervised and self-supervised ----------

LABELLED = [(0, 'complaint'), (1, 'complaint'), (4, 'praise'), (5, 'praise')]
UNLABELLED = [0, 1, 2, 3, 4, 5, 5]
SURE = 1.5


def threshold(lab):
    c = [v for v, l in lab if l == 'complaint']
    p = [v for v, l in lab if l == 'praise']
    return (sum(c) / len(c) + sum(p) / len(p)) / 2


def self_training():
    t1 = threshold(LABELLED)
    assert t1 == 2.5
    sure = [(v, 'complaint' if v < t1 else 'praise') for v in UNLABELLED if abs(v - t1) >= SURE]
    unsure = [v for v in UNLABELLED if abs(v - t1) < SURE]
    assert sure == [(0, 'complaint'), (1, 'complaint'), (4, 'praise'), (5, 'praise'), (5, 'praise')]
    assert unsure == [2, 3]
    t2 = threshold(LABELLED + sure)
    assert round(t2, 2) == 2.55            # complaints mean 0.5, praise mean 4.6
    final = {v: ('complaint' if v < t2 else 'praise') for v in unsure}
    assert final == {2: 'complaint', 3: 'praise'}
    return t1, t2


def number_line(s, y, title, items, thr, note):
    X = lambda v: 70 + v * 80
    s.text(30, y - 62, title, 13, anchor='start', weight='bold')
    s.line(X(-0.3), y, X(5.4), y, INK, 1.5)
    for v in range(6):
        s.line(X(v), y - 4, X(v), y + 4, INK, 1.2)
        s.text(X(v), y + 20, v, 11)
    s.line(X(thr), y - 22, X(thr), y + 10, ORANGE, 2.4, '5 3')
    s.text(X(thr) + 4, y - 24, note, 11, '#b45309', anchor='start', weight='bold')
    seen = {}
    for v, kind in items:
        k = seen.get(v, 0)
        seen[v] = k + 1
        cy = y - 10 - k * 15
        col = {'complaint': TRUE, 'praise': ACCENT, 'unknown': '#9ca3af'}[kind[0]]
        if kind[1] == 'given':
            s.rect(X(v) - 6, cy - 6, 12, 12, col)
        else:
            s.circle(X(v), cy, 6, col if kind[1] == 'guessed' else '#ffffff', col)


def self_training_picture():
    t1, t2 = self_training()
    s = Svg(560, 370, 'Self-training on reviews scored by number of happy words: round 1 learns a dividing line '
            'at 2.5 from four labelled reviews and labels the unlabelled ones it is sure of (0, 1, 4, 5, 5); '
            'round 2 relearns the line at 2.55 and labels 2 as a complaint and 3 as praise')
    r1 = [(v, (l, 'given')) for v, l in LABELLED] + [(v, ('unknown', 'open')) for v in UNLABELLED]
    number_line(s, 100, 'Round 1: learn from the 4 labelled reviews', r1, t1, 'line at 2.5')
    r2 = ([(v, (l, 'given')) for v, l in LABELLED] +
          [(v, ('complaint' if v < t1 else 'praise', 'guessed')) for v in UNLABELLED if abs(v - t1) >= SURE] +
          [(v, ('unknown', 'open')) for v in UNLABELLED if abs(v - t1) < SURE])
    number_line(s, 270, 'Round 2: add the sure guesses, learn again', r2, t2, 'line at 2.55')
    s.rect(40, 326, 10, 10, INK)
    s.text(56, 335, 'labelled by a person', 11, anchor='start')
    s.circle(220, 331, 5, INK)
    s.text(232, 335, 'pseudo-label (model guess)', 11, anchor='start')
    s.circle(420, 331, 5, '#ffffff', '#9ca3af')
    s.text(432, 335, 'still unlabelled', 11, anchor='start')
    s.text(280, 360, 'red = complaint, green = praise; x axis = happy words in the review', 11, SOFT)
    s.save('ml-self-training.svg', OUT)


SENTENCE = 'Mama Put sells the best jollof in Yaba'.split()


def next_word_pairs():
    pairs = [(' '.join(SENTENCE[:i]), SENTENCE[i]) for i in range(1, len(SENTENCE))]
    assert len(SENTENCE) == 8 and len(pairs) == 7
    assert pairs[0] == ('Mama', 'Put') and pairs[-1] == ('Mama Put sells the best jollof in', 'Yaba')
    return pairs


def next_word_picture():
    pairs = next_word_pairs()
    s = Svg(600, 300, 'One sentence with no labels, Mama Put sells the best jollof in Yaba, becomes seven '
            'training examples: each start of the sentence is an input, and the word after it is its answer')
    s.text(300, 26, 'One sentence, 7 free training examples', 13, weight='bold')
    for i, (inp, out) in enumerate(pairs):
        y = 46 + i * 34
        s.rect(20, y, 400, 26, '#dbeafe', INK)
        s.text(30, y + 18, inp, 12, anchor='start')
        s.text(440, y + 18, '→', 14)
        s.rect(460, y, 110, 26, '#d1fae5', INK)
        s.text(515, y + 18, out, 12, weight='bold')
    s.save('ml-next-word.svg', OUT)


# ---------- Types of Learning 4: reinforcement learning ----------

STEP, FOOD = -1, 10                 # every move costs 1; arriving at the customer earns 10


def corridor_values():
    # Values under the best policy (always move right), with no discount.
    v = {3: 0}
    for cell in (2, 1, 0):
        v[cell] = (FOOD if cell + 1 == 3 else STEP) + v[cell + 1]
    assert v == {3: 0, 2: 10, 1: 9, 0: 8}
    straight = STEP + STEP + FOOD                       # 0 -> 1 -> 2 -> 3
    wander = STEP + STEP + STEP + STEP + FOOD           # 0 -> 1 -> 0 -> 1 -> 2 -> 3
    assert (straight, wander) == (8, 6)
    return v


def rl_loop_mama():
    graph('ml-rl-loop.svg',
          'The reinforcement learning loop for a delivery rider: the rider (agent) sees where he is (state), '
          'chooses a move (action), and the street (environment) answers with his new position and a reward',
          'A [label="Agent\\nthe rider: chooses a move"]; E [label="Environment\\nthe street", fillcolor="#d1fae5"];'
          'A -> E [label="  action: left or right  "]; E -> A [label="  new state: which square\\n  reward: -1 a move, +10 at the customer  "];')


def corridor_picture():
    v = corridor_values()
    s = Svg(600, 250, 'A street of four squares: the rider starts on square 0 and the customer is on square 3; '
            'each move costs 1 and arriving earns 10, so the values learned for squares 0, 1 and 2 are 8, 9 and 10, '
            'and the best move from every square is right')
    mk = arrows(s)
    for c in range(4):
        x = 40 + c * 135
        s.rect(x, 70, 115, 80, '#d1fae5' if c == 3 else '#f3f4f6', INK, 1.4)
        s.text(x + 57, 62, f'square {c}', 12, SOFT)
        if c == 0:
            s.text(x + 57, 100, 'rider starts', 12, weight='bold')
        if c == 3:
            s.text(x + 57, 100, 'customer', 12, weight='bold')
            s.text(x + 57, 120, '+10 on arrival', 11, ACCENT)
        else:
            s.text(x + 57, 132, f'value {v[c]}', 14, PIX, weight='bold')
        if c < 3:
            arrow(s, mk, x + 92, 175, x + 160, 175, ACCENT, 2.4)
            s.text(x + 126, 195, '-1' if c < 2 else '+10', 12, ACCENT if c == 2 else TRUE, weight='bold')
    s.text(300, 228, 'value = the total reward you can still collect from that square if you play well', 12, SOFT)
    s.save('ml-corridor-values.svg', OUT)


def explore_exploit():
    s = Svg(600, 220, 'Exploration versus exploitation: Mama Put can cook jollof, which she knows sells about 70 plates, '
            'or try a new dish, ofada rice, which might sell more or less; mostly she cooks jollof and some days she tries ofada')
    box(s, 210, 20, 180, 50, '#f3f4f6', 'What should I cook today?')
    box(s, 40, 130, 220, 62, '#dbeafe', 'Exploit: cook jollof', 'known: about 70 plates')
    box(s, 340, 130, 220, 62, '#fef3c7', 'Explore: try ofada rice', 'unknown: maybe 40, maybe 100?')
    mk = arrows(s)
    arrow(s, mk, 270, 72, 160, 126)
    arrow(s, mk, 330, 72, 440, 126)
    s.text(170, 104, 'most days', 12, SOFT, anchor='end')
    s.text(430, 104, 'some days', 12, SOFT, anchor='start')
    s.save('ml-explore-exploit.svg', OUT)


# ---------- Setting up your workspace ----------

def workspace_layers():
    graph('ml-workspace-layers.svg',
          'How the workspace fits together: your computer has Python; inside your project folder a virtual '
          'environment (.venv) holds the project\'s own packages, which pip downloads from PyPI; Jupyter and '
          'your .py scripts both run with that environment\'s Python',
          'pc [label="Your computer\\nPython 3.12 installed once", fillcolor="#f3f4f6"];'
          'proj [label="mama-put-ml/\\nyour project folder"];'
          'venv [label=".venv/\\nthis project\'s own Python + packages", fillcolor="#fef3c7"];'
          'pypi [label="PyPI\\nthe online shop of packages", fillcolor="#d1fae5"];'
          'nb [label="Jupyter notebook\\ntry things, see plots", fillcolor="#ede9fe"];'
          'py [label=".py script\\nthe finished version", fillcolor="#ede9fe"];'
          'pc -> proj [label=" make the folder"]; proj -> venv [label=" python -m venv .venv"];'
          'pypi -> venv [label=" pip install ..."]; venv -> nb; venv -> py;', rankdir='TB')


def notebook_picture():
    s = Svg(600, 300, 'A Jupyter notebook: a page of cells, each cell holds code and shows its result just under it; '
            'the kernel behind the page remembers every variable, so cell 2 can use the df made in cell 1')
    s.rect(20, 20, 400, 260, '#ffffff', INK, 1.4)
    s.text(220, 42, 'explore.ipynb', 13, weight='bold')
    cells = [('[1]', 'df = pd.read_csv("../data/mama_put_sales.csv")', None),
             ('[2]', 'df.shape', '(731, 7)'),
             ('[3]', 'print(df["plates_sold"].mean().round(1))', '75.1')]
    for i, (n, code, out) in enumerate(cells):
        y = 60 + i * 72
        s.text(36, y + 20, n, 12, PIX, anchor='start', weight='bold')
        s.rect(70, y, 335, 30, '#f3f4f6', INK)
        s.text(78, y + 20, code, 11, anchor='start')
        if out:
            s.text(78, y + 50, out, 12, ACCENT, anchor='start', weight='bold')
    s.rect(450, 90, 130, 120, '#fef3c7', INK, 1.4)
    s.text(515, 115, 'kernel', 14, weight='bold')
    s.text(515, 140, 'remembers:', 11, SOFT)
    s.text(515, 160, 'df', 12)
    s.text(515, 178, 'pd', 12)
    mk = arrows(s)
    arrow(s, mk, 420, 150, 446, 150)
    s.text(515, 230, 'the Python running', 11, SOFT)
    s.text(515, 246, 'behind the page', 11, SOFT)
    s.save('ml-notebook-kernel.svg', OUT)


# ---------- The ML toolkit ----------

def toolkit_stack():
    s = Svg(600, 300, 'The toolkit as layers: your code at the top uses scikit-learn for classic models and PyTorch '
            'for deep learning; both stand on pandas (tables) and NumPy (arrays of numbers), which run fast compiled '
            'C code underneath; Matplotlib draws the charts')
    layers = [(20, 'your code: make_data.py, notebooks, train.py', '#f3f4f6'),
              (80, None, None),
              (140, 'pandas: tables (DataFrames)', '#d1fae5'),
              (200, 'NumPy: arrays of numbers', '#dbeafe'),
              (250, 'fast compiled C code (and the GPU for PyTorch)', '#e5e7eb')]
    for y, lab, fill in layers:
        if lab:
            h = 40 if y < 250 else 34
            s.add(f'<rect x="30" y="{y}" width="420" height="{h}" rx="8" fill="{fill}" stroke="{INK}" stroke-width="1.2"/>')
            s.text(240, y + h / 2 + 5, lab, 13, weight='bold')
    s.add(f'<rect x="30" y="80" width="205" height="40" rx="8" fill="#fef3c7" stroke="{INK}" stroke-width="1.2"/>')
    s.text(132, 105, 'scikit-learn: classic ML', 13, weight='bold')
    s.add(f'<rect x="245" y="80" width="205" height="40" rx="8" fill="#ede9fe" stroke="{INK}" stroke-width="1.2"/>')
    s.text(347, 105, 'PyTorch: deep learning', 13, weight='bold')
    s.add(f'<rect x="470" y="80" width="110" height="160" rx="8" fill="#fee2e2" stroke="{INK}" stroke-width="1.2"/>')
    s.text(525, 150, 'Matplotlib', 13, weight='bold')
    s.text(525, 170, 'draws charts', 11, SOFT)
    s.text(525, 186, 'of any layer', 11, SOFT)
    s.save('ml-toolkit-stack.svg', OUT)


# ---------- scikit-learn 1 and 2 ----------

RAINED = [0, 0, 1, 0, 1, 0]
PLATES = [70, 74, 57, 72, 55, 68]


def least_squares_1d(xs, ys):
    n = len(xs)
    mx, my = sum(xs) / n, sum(ys) / n
    slope = sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / sum((x - mx) ** 2 for x in xs)
    return my - slope * mx, slope


def rain_fit():
    b, w = least_squares_1d(RAINED, PLATES)
    b, w = round(b, 9), round(w, 9)
    assert (b, w) == (71.0, -15.0), (b, w)
    assert b + w * 1 == 56.0 and b + w * 0 == 71.0
    return b, w


# ---------- What Is a Model, and Models and Algorithms ----------

def knn_predict(xs, ys, x, k):
    """Average the answers of the k stored examples nearest to x (no ties allowed)."""
    d = sorted((abs(xi - x), yi) for xi, yi in zip(xs, ys))
    assert k == len(d) or d[k - 1][0] < d[k][0], 'tie at the K-th neighbour'
    return sum(y for _, y in d[:k]) / k


def model_box():
    b, w = rain_fit()
    s = Svg(640, 150, 'The model as a box: the input rained = 1 goes in, the rule plates = 71 - 15 x rained '
            'with its learned numbers works on it, and the answer 56 plates comes out')
    mk = arrows(s)
    box(s, 20, 45, 140, 60, '#dbeafe', 'input', 'rained = 1')
    arrow(s, mk, 164, 75, 214, 75)
    box(s, 218, 30, 220, 90, '#ede9fe', 'model', f'plates = {b:.0f} - {-w:.0f} x rained')
    s.text(328, 108, f'learned numbers: {b:.0f} and {w:.0f}', 10.5, SOFT)
    arrow(s, mk, 442, 75, 492, 75, ACCENT)
    box(s, 496, 45, 124, 60, '#d1fae5', 'answer', f'{b + w:.0f} plates')
    s.save('ml-model-box.svg', OUT)


def train_vs_infer():
    b, w = rain_fit()
    s = Svg(660, 290, 'Training, done once: the six past days go in and the model ends up holding 71 and -15. '
            'Inference, every morning: rained = 1 goes into the same model and 56 plates comes out, no numbers changed')
    mk = arrows(s)
    s.text(20, 28, 'Training: once, or now and then (slow)', 13.5, anchor='start', weight='bold')
    box(s, 20, 44, 190, 70, '#d1fae5', 'six past days', 'plates 70 74 57 72 55 68')
    arrow(s, mk, 214, 79, 264, 79)
    box(s, 268, 49, 150, 60, '#fef3c7', 'learn the numbers')
    arrow(s, mk, 422, 79, 472, 79)
    box(s, 476, 44, 164, 70, '#ede9fe', 'model', f'holds {b:.0f} and {w:.0f}')
    s.line(20, 140, 640, 140, '#cbd2d9', 1.2)
    s.text(20, 170, 'Inference: every morning (fast)', 13.5, anchor='start', weight='bold')
    box(s, 20, 190, 190, 60, '#dbeafe', 'tomorrow', 'rained = 1')
    arrow(s, mk, 214, 220, 264, 220, ACCENT)
    box(s, 268, 190, 150, 60, '#ede9fe', 'the same model', f'still {b:.0f} and {w:.0f}')
    arrow(s, mk, 422, 220, 472, 220, ACCENT)
    box(s, 476, 190, 164, 60, '#d1fae5', 'answer', f'{b + w:.0f} plates')
    s.save('ml-train-vs-infer.svg', OUT)


def algorithm_to_model():
    b, w = rain_fit()
    dry = [y for x, y in zip(RAINED, PLATES) if x == 0]
    wet = [y for x, y in zip(RAINED, PLATES) if x == 1]
    assert sum(dry) / len(dry) == b and sum(wet) / len(wet) - b == w   # the four steps in the lesson
    s = Svg(680, 250, 'Six past days go into the learning algorithm, least squares, which outputs the model '
            'plates = 71 - 15 x rained; tomorrow, rained = 1 goes into the model, which answers 56 plates')
    mk = arrows(s)
    box(s, 20, 40, 150, 64, '#d1fae5', 'data', 'six past days')
    arrow(s, mk, 174, 72, 222, 72)
    box(s, 226, 36, 190, 72, '#fef3c7', 'learning algorithm', 'least squares (the recipe)')
    arrow(s, mk, 420, 72, 468, 72)
    box(s, 472, 36, 188, 72, '#ede9fe', 'model (the cake)', f'plates = {b:.0f} - {-w:.0f} x rained')
    s.text(318, 128, 'runs once; not used again until retraining', 11, SOFT)
    box(s, 226, 160, 190, 60, '#dbeafe', 'new input', 'tomorrow: rained = 1')
    arrow(s, mk, 420, 186, 500, 112, ACCENT)
    arrow(s, mk, 590, 110, 590, 168, ACCENT)
    box(s, 520, 172, 140, 56, '#d1fae5', 'answer', f'{b + w:.0f} plates')
    s.save('ml-algorithm-to-model.svg', OUT)


def three_algorithms():
    b, w = rain_fit()
    mean = sum(PLATES) / len(PLATES)
    assert sum(PLATES) == 396 and mean == 66
    knn = knn_predict(RAINED, PLATES, 1, 2)
    assert knn == 56
    assert sum([40, 50, 42, 48]) / 4 == 45        # quiz: the suya average
    rows = [('take the average of every day', 'always say 66', mean),
            ('least squares', f'plates = {b:.0f} - {-w:.0f} x rained', b + w),
            ('KNN, K = 2', 'the six stored days', knn)]
    s = Svg(700, 300, 'The same six days into three learning algorithms: the average makes "always 66" (66 for a '
            'rainy day); least squares makes 71 - 15 x rained (56); KNN with K = 2 keeps the six days (56)')
    mk = arrows(s)
    box(s, 14, 116, 120, 64, '#d1fae5', 'same data', 'six past days')
    s.text(240, 26, 'algorithm', 12, SOFT, weight='bold')
    s.text(452, 26, 'model it makes', 12, SOFT, weight='bold')
    s.text(626, 26, 'rainy day', 12, SOFT, weight='bold')
    for i, (alg, model, pred) in enumerate(rows):
        y = 40 + i * 86
        arrow(s, mk, 138, 148, 158, y + 32)
        box(s, 162, y, 160, 64, '#fef3c7', alg if len(alg) < 20 else 'average', None if len(alg) < 20 else 'of every day')
        arrow(s, mk, 326, y + 32, 350, y + 32)
        box(s, 354, y, 196, 64, '#ede9fe', model, size=12)
        arrow(s, mk, 554, y + 32, 578, y + 32, ACCENT)
        box(s, 582, y, 100, 64, '#d1fae5', f'{pred:.0f} plates')
    s.save('ml-three-algorithms.svg', OUT)


def fit_predict_flow():
    s = Svg(640, 250, 'What fit and predict do: fit takes X (the inputs) and y (the answers) and works out the '
            'model\'s numbers, here 71 and -15; predict takes new inputs and uses those numbers to give answers')
    mk = arrows(s)
    box(s, 20, 30, 140, 50, '#dbeafe', 'X: rained', '0, 0, 1, 0, 1, 0')
    box(s, 20, 100, 140, 50, '#d1fae5', 'y: plates', '70, 74, 57, 72, 55, 68')
    arrow(s, mk, 164, 55, 228, 82)
    arrow(s, mk, 164, 125, 228, 98)
    box(s, 232, 64, 140, 52, '#fef3c7', 'model.fit(X, y)', 'learn the numbers')
    arrow(s, mk, 376, 90, 420, 90)
    box(s, 424, 52, 200, 76, '#ede9fe', 'learned: 71 and -15', 'plates = 71 - 15 x rained')
    box(s, 232, 170, 140, 50, '#dbeafe', 'new X: rained = 1', 'tomorrow')
    arrow(s, mk, 376, 195, 420, 195, ACCENT)
    box(s, 424, 170, 200, 50, '#d1fae5', 'model.predict(...)', 'answer: 56 plates')
    arrow(s, mk, 524, 132, 524, 166, ACCENT)
    s.save('ml-fit-predict.svg', OUT)


def rain_fit_plot():
    b, w = rain_fit()
    s = Svg(520, 320, 'Six days of sales against whether it rained: four dry days at 70, 74, 72 and 68 plates, '
            'two rainy days at 57 and 55; the line fit learns passes through 71 at rained = 0 and 56 at rained = 1')
    X = lambda v: 130 + v * 260
    Y = lambda v: 290 - (v - 50) * 10
    for v in range(50, 76, 5):
        s.line(X(-0.25), Y(v), X(1.25), Y(v), '#eef2f6', 1)
        s.text(X(-0.25) - 8, Y(v) + 4, v, 11, anchor='end')
    s.line(X(-0.25), Y(50), X(1.25), Y(50), INK, 1.5)
    s.line(X(-0.25), Y(50), X(-0.25), Y(76), INK, 1.5)
    s.text(X(0), Y(50) + 18, 'dry (0)', 12)
    s.text(X(1), Y(50) + 18, 'rained (1)', 12)
    s.text(X(0.5), 20, 'plates sold', 12, weight='bold')
    s.line(X(-0.1), Y(b + w * -0.1), X(1.1), Y(b + w * 1.1), ORANGE, 2.4)
    for x, y in zip(RAINED, PLATES):
        s.circle(X(x) + (8 if y in (74, 55) else -8 if y in (68, 57) else 0), Y(y), 6, PIX)
    s.circle(X(0), Y(b), 5, TRUE)
    s.text(X(0) + 30, Y(b) + 4, f'{b:.0f} = average dry day', 12, TRUE, anchor='start', weight='bold')
    s.circle(X(1), Y(b + w), 5, TRUE)
    s.text(X(1) - 14, Y(b + w) + 4, f'{b + w:.0f} = average rainy day', 12, TRUE, anchor='end', weight='bold')
    s.text(X(0.5), Y(63.5) - 2, 'slope -15: rain takes 15 plates off', 12, '#b45309', weight='bold')
    s.save('ml-rain-fit.svg', OUT)


TEMPS = [28, 30, 32]


def scaler():
    n = len(TEMPS)
    mean = sum(TEMPS) / n
    sd = math.sqrt(sum((t - mean) ** 2 for t in TEMPS) / n)       # StandardScaler uses the population sd
    scaled = [(t - mean) / sd for t in TEMPS]
    assert mean == 30 and round(sd, 3) == 1.633
    assert [round(v, 3) for v in scaled] == [-1.225, 0.0, 1.225]
    return mean, sd, scaled


def scaler_picture():
    mean, sd, scaled = scaler()
    s = Svg(600, 250, 'StandardScaler: fit learns the mean (30) and the spread (1.633) of the temperatures 28, 30 '
            'and 32; transform then rewrites each one as how many spreads it is from the mean: -1.225, 0 and 1.225')
    mk = arrows(s)

    def line(y, lo, hi, vals, labels, title, col):
        X = lambda v: 60 + (v - lo) / (hi - lo) * 480
        s.text(30, y - 30, title, 13, anchor='start', weight='bold')
        s.line(X(lo), y, X(hi), y, INK, 1.5)
        step = 1 if hi - lo <= 6 else 2
        v = lo
        while v <= hi + 1e-9:
            s.line(X(v), y - 4, X(v), y + 4, INK, 1)
            s.text(X(v), y + 20, f'{v:g}', 11)
            v += step
        for val, lab in zip(vals, labels):
            s.circle(X(val), y, 7, col)
            s.text(X(val), y - 14, lab, 12, col, weight='bold')
        return X
    Xa = line(80, 26, 34, TEMPS, [f'{t}°C' for t in TEMPS], 'Before: temperature in °C', PIX)
    s.text(Xa(30), 112, 'fit learns: mean 30, spread 1.633', 12, '#b45309', weight='bold')
    arrow(s, mk, 300, 120, 300, 150, ORANGE)
    line(200, -2, 2, scaled, [('0' if abs(v) < 1e-9 else f'{v:.3f}') for v in scaled], 'After transform: spreads from the mean', ACCENT)
    s.save('ml-scaler.svg', OUT)


def pipeline_picture():
    graph('ml-pipeline.svg',
          'A pipeline joins steps into one model: the raw X goes into StandardScaler, which scales it, then into '
          'the KNN model, which predicts; calling fit on the pipeline fits each step in order, and predict runs '
          'new data through the same steps',
          'X [label="raw X\\nweekend, rained,\\npayday_week, temp_c", fillcolor="#f3f4f6"];'
          's [label="StandardScaler\\nfit + transform", fillcolor="#fef3c7"];'
          'm [label="KNeighborsRegressor\\nfit / predict", fillcolor="#ede9fe"];'
          'y [label="predicted\\nplates", fillcolor="#d1fae5"];'
          'X -> s [label=" "]; s -> m [label=" scaled X"]; m -> y;')


def knn_scale_problem():
    # Two days compared with a new day: distance without scaling is ruled by temperature.
    new = (1, 31.0)       # rained, temp
    a = (1, 27.0)         # a rainy day, 4 degrees cooler
    b = (0, 31.0)         # a dry day, same temperature
    d = lambda p, q: math.sqrt((p[0] - q[0]) ** 2 + (p[1] - q[1]) ** 2)
    assert (d(new, a), d(new, b)) == (4.0, 1.0)     # unscaled: the dry day looks "nearer"
    return d(new, a), d(new, b)


# ---------- the Mama Put dataset, as published in machine-learning/data ----------

DATA = os.path.join('machine-learning', 'data', 'mama_put_sales.csv')


def load_sales():
    import csv
    with open(DATA) as f:
        rows = list(csv.DictReader(f))
    plates = [int(r['plates_sold']) for r in rows]
    assert len(rows) == 731 and len(rows[0]) == 7
    assert round(sum(plates) / len(plates), 1) == 75.1
    assert sum(plates) * 1500 == 82380000
    for v, m in (('0', 79.1), ('1', 62.8)):
        g = [int(r['plates_sold']) for r in rows if r['rained'] == v]
        assert round(sum(g) / len(g), 1) == m
    assert [r['plates_sold'] for r in rows[:5]] == ['61', '51', '63', '52', '53']
    return rows, plates


def sales_chart():
    rows, plates = load_sales()
    s = Svg(720, 300, 'Mama Put plates sold each day for two years, January 2024 to December 2025, as faint dots, with '
            'the 7-day average as a line: weekdays mostly 50 to 80, weekends and paydays higher, dips in the rainy '
            'months, and a slow climb over the two years')
    X = lambda i: 60 + i / 730 * 640
    Y = lambda v: 260 - (v - 30) * 2
    for v in range(40, 141, 20):
        s.line(X(0), Y(v), X(730), Y(v), '#eef2f6', 1)
        s.text(X(0) - 8, Y(v) + 4, v, 11, anchor='end')
    for i, r in enumerate(rows):
        if r['date'].endswith('-01') and r['date'][5:7] in ('01', '04', '07', '10'):
            s.line(X(i), Y(30), X(i), Y(140), '#e5e7eb', 1)
            s.text(X(i), Y(30) + 16, r['date'][:7], 10, SOFT)
    for i, v in enumerate(plates):
        s.add(f'<circle cx="{X(i):.1f}" cy="{Y(v):.1f}" r="1.6" fill="{PIX}" fill-opacity="0.35"/>')
    pts = [(X(i), Y(sum(plates[i - 6:i + 1]) / 7)) for i in range(6, len(plates))]
    s.path('M' + ' L'.join(f'{x:.1f},{y:.1f}' for x, y in pts), ORANGE, 2)
    s.text(380, 22, 'plates sold: each day (dots) and 7-day average (line)', 13, weight='bold')
    s.save('ml-sales-over-time.svg', OUT)


def main():
    four_types()
    supervised_flow()
    class_vs_reg()
    samples_features()
    customer_groups()
    anomaly_orders()
    self_training_picture()
    next_word_picture()
    rl_loop_mama()
    corridor_picture()
    explore_exploit()
    workspace_layers()
    notebook_picture()
    toolkit_stack()
    fit_predict_flow()
    rain_fit_plot()
    scaler_picture()
    pipeline_picture()
    knn_scale_problem()
    sales_chart()
    model_box()
    train_vs_infer()
    algorithm_to_model()
    three_algorithms()


if __name__ == '__main__':
    main()
