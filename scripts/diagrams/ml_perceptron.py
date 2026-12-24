"""Draw the pictures for the three perceptron lessons and check every number in them.

    python3 scripts/diagrams/ml_perceptron.py      # run from the vault root

Lessons: machine-learning/08-deep-learning/01-the-perceptron-1.md to 03-the-perceptron-3.md.
Output: machine-learning/images/pc-*.svg.
"""
import contextlib
import io
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from machine_learning import OUT  # noqa: E402
from svgkit import ACCENT, INK, PIX, TRUE, Svg  # noqa: E402
from systems_simulation import Plot  # noqa: E402

DIR = 'machine-learning/08-deep-learning/'
ORANGE, SUN, GREY = '#ea580c', '#fde68a', '#374151'


def score(w, p):
    return w[0] + w[1] * p[0] + w[2] * p[1]


def train(data, w=(0, 0, 0), eta=1, rounds=20):
    """Returns the rows (round, x, class, score, answer, error, new weights), stopping after a round with no mistake."""
    w, rows = list(w), []
    for k in range(1, rounds + 1):
        wrong = 0
        for x, y in data:
            s = score(w, x)
            out = int(s > 0)
            e = y - out
            w = [w[0] + eta * e, w[1] + eta * e * x[0], w[2] + eta * e * x[1]]
            wrong += e != 0
            rows.append((k, x, y, s, out, e, tuple(w)))
        if not wrong:
            break
    return rows


def cross(s, x, y, r=6):
    s.line(x - r, y - r, x + r, y + r, color=ORANGE, width=3)
    s.line(x - r, y + r, x + r, y - r, color=ORANGE, width=3)


def mark(s, p, q, cls):
    if cls:
        cross(s, *p.P(*q))
    else:
        p.dot(*q, PIX, 6)


def boundary(p, w):
    """The line where the score is 0, cut to the plot's box."""
    ends = []
    if w[2]:
        ends += [(x, -(w[0] + w[1] * x) / w[2]) for x in (p.x0, p.x1)]
    if w[1]:
        ends += [(-(w[0] + w[2] * y) / w[1], y) for y in (p.y0, p.y1)]
    ends = sorted({(round(x, 6), round(y, 6)) for x, y in ends if p.x0 <= x <= p.x1 and p.y0 <= y <= p.y1})
    return [ends[0], ends[-1]] if len(ends) > 1 else []


def shade(s, p, w):
    """Colour the side where the score is above 0."""
    n = 60
    dx, dy = (p.x1 - p.x0) / n, (p.y1 - p.y0) / n
    for j in range(n):
        run = [i for i in range(n) if score(w, (p.x0 + (i + .5) * dx, p.y0 + (j + .5) * dy)) > 0]
        if run:
            a, b = p.P(p.x0 + run[0] * dx, p.y0 + (j + 1) * dy)
            s.rect(a, b, (run[-1] - run[0] + 1) * p.w / n, p.h / n + .4, '#ffedd5')


def scene(name, title, w, box, xl, yl, pts, notes=(), rise=None):
    s = Svg(600, 390, title)
    p = Plot(s, 70, 40, 470, 270, *box)
    shade(s, p, w)
    p.axes(range(box[0], box[1] + 1), range(box[2], box[3] + 1), xl, yl)
    p.curve(boundary(p, w), ACCENT, width=3)
    if rise:
        a, b, c = rise
        p.curve([a, b, c], GREY, width=2, dash='5 4')
    for q, cls, lab in pts:
        mark(s, p, q, cls)
        x, y = p.P(*q)
        s.text(x + 12, y + 4, lab, size=13, anchor='start', weight='bold', color=ORANGE if cls else PIX)
    for x, y, t in notes:
        a, b = p.P(x, y)
        s.text(a, b, t, size=13, anchor='start', weight='bold', color=ACCENT)
    s.text(300, 380, 'shaded = score above 0, class 1', size=12, color=GREY)
    s.save(name, OUT)


def neuron():
    w, x = (-10, 1, 2), (6, 4)
    assert score(w, x) == 4
    s = Svg(700, 260, 'A perceptron: sweetness 6 times weight 1, softness 4 times weight 2 and the bias minus 10 add up to 4, '
                      'which is above 0, so the answer is ripe')
    for y, top, val, wt in ((60, 'sweetness', 6, '× 1'), (130, 'softness', 4, '× 2'), (200, 'bias', '−10', '')):
        s.circle(90, y, 24, '#dbeafe', INK)
        s.text(90, y + 5, val, size=16, weight='bold')
        s.text(90, y + 40, top, size=12, color=GREY)
        s.line(114, y, 286, 130, width=2)
        if wt:
            s.rect(180, (y + 130) / 2 - 13, 40, 22, '#ffffff')
            s.text(200, (y + 130) / 2 + 4, wt, size=15, weight='bold', color=TRUE)
    s.circle(320, 130, 34, SUN, INK)
    s.text(320, 126, 'add up', size=13)
    s.text(320, 144, '4', size=16, weight='bold')
    s.line(354, 130, 440, 130, width=2)
    s.rect(440, 100, 110, 60, '#ffffff', INK, 2)
    s.text(495, 135, 'above 0?', size=15, weight='bold')
    s.line(550, 130, 600, 130, width=2)
    s.text(610, 126, 'yes: 1', size=15, anchor='start', weight='bold', color=ORANGE)
    s.text(610, 146, '(ripe)', size=14, anchor='start', color=ORANGE)
    s.text(350, 250, 'red = weights', size=12, color=GREY)
    s.save('pc-neuron.svg', OUT)


def loop():
    s = Svg(700, 210, 'The learning loop: take one example, work out the answer, compare it with the correct class, and if it is '
                      'wrong move the weights; then take the next example')
    boxes = ((20, 'Take one', 'example'), (190, 'Work out', 'its answer'), (360, 'Right', 'answer?'), (530, 'Move the', 'weights'))
    for x, a, b in boxes:
        s.rect(x, 50, 130, 60, SUN if a == 'Right' else '#dbeafe', INK, 1.5)
        s.text(x + 65, 76, a, size=15, weight='bold')
        s.text(x + 65, 96, b, size=15, weight='bold')

    def head(x, y, up=False):
        s.path(f'M {x} {y} l -6 10 l 12 0 Z' if up else f'M {x} {y} l -10 -6 l 0 12 Z', INK, 1, fill=INK)
    for x in (150, 320, 490):
        s.line(x, 80, x + 38, 80, width=2)
        head(x + 40, 80)
    s.text(508, 70, 'no', size=14, color=TRUE, weight='bold')
    s.path('M 595 110 L 595 170 L 85 170 L 85 120', INK, 2)
    s.line(425, 110, 425, 170, width=2)
    head(85, 111, True)
    s.text(440, 140, 'yes', size=14, color=ACCENT, weight='bold', anchor='start')
    s.text(255, 190, 'next example, until a whole round has no mistake', size=13, color=GREY)
    s.save('pc-loop.svg', OUT)


def moved(name, title, old, new, q, cls, box):
    s = Svg(700, 320, title)
    for x0, w, head in ((65, old, 'Before'), (410, new, 'After')):
        p = Plot(s, x0, 40, 270, 210, *box)
        shade(s, p, w)
        p.axes(range(box[0], box[1] + 1), range(box[2], box[3] + 1), 'x₁', 'x₂')
        p.curve(boundary(p, w), ACCENT, width=3)
        mark(s, p, q, cls)
        v = score(w, q)
        x, y = p.P(*q)
        s.text(x + 11, y - 9, f'score {v:g}'.replace('-', '−'), size=13, anchor='start', weight='bold')
        s.text(x0 + 135, 26, head + (': wrong side' if (v > 0) != bool(cls) else ': right side'), size=14, weight='bold')
    s.text(350, 310, f"shaded = score above 0, {'cross = class 1' if cls else 'dot = class 0'}", size=12, color=GREY)
    s.save(name, OUT)


MANGOES = [((2, 2), 1), ((1, 0), 0), ((1, 2), 1), ((0, 1), 0)]


def run_picture():
    rows = train(MANGOES)
    ws = [r[6] for r in rows if r[5]]
    assert ws == [(1, 2, 2), (0, 1, 2), (-1, 1, 1)] and rows[-1][0] == 2 and len(rows) == 8
    s = Svg(720, 300, 'The line after each of the three corrections. Only after the third are both ripe mangoes on the shaded side '
                      'and both unripe ones off it')
    for i, w in enumerate(ws):
        p = Plot(s, 65 + 230 * i, 45, 170, 185, -1, 3, -1, 3)
        shade(s, p, w)
        p.axes(range(-1, 4), range(-1, 4), 'sweetness', 'softness')
        p.curve(boundary(p, w), ACCENT, width=3)
        for q, c in MANGOES:
            mark(s, p, q, c)
        s.text(150 + 230 * i, 20, f'After correction {i + 1}', size=14, weight='bold')
        s.text(150 + 230 * i, 38, f'weights {w[0]}, {w[1]}, {w[2]}'.replace('-', '−'), size=12, color=GREY)
    s.text(360, 290, 'cross = ripe, dot = not ripe, shaded = the perceptron says ripe', size=12, color=GREY)
    s.save('pc-run.svg', OUT)


AND, OR, XOR = (lambda a, b: a & b), (lambda a, b: a | b), (lambda a, b: a ^ b)
CORNERS = [(0, 0), (0, 1), (1, 0), (1, 1)]


def gates():
    s = Svg(720, 290, 'AND and OR can each be split by one straight line. XOR cannot: its crosses sit at opposite corners')
    for i, (name, f, w) in enumerate((('AND: one line works', AND, (-1.5, 1, 1)), ('OR: one line works', OR, (-.5, 1, 1)),
                                      ('XOR: no line works', XOR, None))):
        p = Plot(s, 65 + 230 * i, 40, 170, 185, -.5, 1.5, -.5, 1.5)
        if w:
            shade(s, p, w)
        p.axes([0, 1], [0, 1], 'x₁', 'x₂')
        if w:
            p.curve(boundary(p, w), ACCENT, width=3)
        for q in CORNERS:
            if w:
                assert int(score(w, q) > 0) == f(*q)
            mark(s, p, q, f(*q))
        s.text(150 + 230 * i, 24, name, size=14, weight='bold')
    s.text(360, 280, 'cross = class 1, dot = class 0', size=12, color=GREY)
    s.save('pc-gates.svg', OUT)


def xor_loop():
    rows = train([(q, XOR(*q)) for q in CORNERS], rounds=50)
    ends = [r[6] for r in rows if r[1] == (1, 1)]
    assert len(ends) == 50 and ends[0] == (0, -1, 0) and set(ends[1:]) == {(1, -1, 0)}
    cyc = [r[6] for r in rows if r[0] == 3]
    assert cyc == [r[6] for r in rows if r[0] == 50] == [(0, -1, 0), (1, -1, 1), (2, 0, 1), (1, -1, 0)]
    s = Svg(720, 250, 'One round of learning XOR. The line jumps to four different places, each one gets some corner wrong, and '
                      'the next round is the same again')
    for i, (w, q) in enumerate(zip(cyc, CORNERS)):
        p = Plot(s, 30 + 176 * i, 45, 135, 135, -.5, 1.5, -.5, 1.5)
        shade(s, p, w)
        p.axes([0, 1], [0, 1], '', '')
        p.curve(boundary(p, w), ACCENT, width=3)
        for c in CORNERS:
            mark(s, p, c, XOR(*c))
        assert any(int(score(w, c) > 0) != XOR(*c) for c in CORNERS)
        s.text(97 + 176 * i, 18, f'after ({q[0]}, {q[1]})', size=13, weight='bold')
        s.text(97 + 176 * i, 36, f'{w[0]}, {w[1]}, {w[2]}'.replace('-', '−'), size=12, color=GREY)
    s.text(360, 238, 'across = x₁, up = x₂; on top: the bias and the two weights', size=12, color=GREY)
    s.save('pc-xor-loop.svg', OUT)


def xor_feature():
    s = Svg(560, 360, 'XOR with the new feature x3, the product of the inputs. Across is x1 plus x2 and up is x3: now one straight '
                      'line has the crosses on one side and the dots on the other')
    p = Plot(s, 70, 40, 430, 240, -.5, 2.5, -.5, 1.5)
    p.axes([0, 1, 2], [0, 1], 'x₁ + x₂', 'x₃ = x₁ × x₂')
    p.curve([(-.5, -.5), (2.5, 1)], ACCENT, width=3)
    for a, b in CORNERS:
        v = a + b - 2 * a * b - .5
        assert (v > 0) == bool(XOR(a, b)) and abs(v) == .5
    for a, b, lab in ((0, 0, '(0, 0)'), (1, 0, '(0, 1) and (1, 0)'), (1, 1, '(1, 1)')):
        mark(s, p, (a + b, a * b), XOR(a, b))
        x, y = p.P(a + b, a * b)
        s.text(x + (10 if a + b else -30), y + (22 if a + b == 1 else -14), lab, size=13, weight='bold')
    s.text(280, 348, 'cross = class 1, dot = class 0', size=12, color=GREY)
    s.save('pc-xor-feature.svg', OUT)


def xor_net():
    for a, b in CORNERS:
        h1, h2 = int(a + b - .5 > 0), int(a + b - 1.5 > 0)
        assert (h1, h2) == (OR(a, b), AND(a, b)) and int(h1 - h2 - .5 > 0) == XOR(a, b)
    s = Svg(640, 270, 'Two inputs feed two neurons, one that does OR and one that does AND. A third neuron takes OR minus AND and '
                      'gives XOR')
    ins, hid = {'x₁': (80, 70), 'x₂': (80, 190)}, {'OR': (300, 70), 'AND': (300, 190)}
    for a in ins.values():
        for h in hid.values():
            s.line(*a, *h, width=2)
    for h, wt in (('OR', '× 1'), ('AND', '× (−1)')):
        s.line(*hid[h], 510, 130, width=2)
        mx, my = (hid[h][0] + 510) / 2, (hid[h][1] + 130) / 2
        s.rect(mx - 26, my - 12, 52, 22, '#ffffff')
        s.text(mx, my + 5, wt, size=14, color=TRUE, weight='bold')
    for n, (x, y) in {**ins, **hid, 'XOR': (510, 130)}.items():
        s.circle(x, y, 28, '#dbeafe' if n in ins else SUN, INK)
        s.text(x, y + 5, n, size=15, weight='bold')
    s.text(300, 28, 'bias −0.5', size=12, color=GREY)
    s.text(300, 238, 'bias −1.5', size=12, color=GREY)
    s.text(510, 178, 'bias −0.5', size=12, color=GREY)
    s.text(320, 262, 'every line with no number has the weight 1', size=12, color=GREY)
    s.save('pc-xor-net.svg', OUT)


def num(v):
    return f'{v:g}'


def check():
    one, two, three = (open(DIR + f'0{i}-the-perceptron-{i}.md').read() for i in (1, 2, 3))
    assert [score((-10, 1, 2), q) for q in ((6, 4), (2, 3))] == [4, -2]
    assert [score((-2, 1, -1), q) for q in ((5, 1), (3, 4))] == [2, -3]
    assert score((-6, 2, 0), (3, 1)) == 0 and score((-6, 2, 0), (4, 1)) == 2
    assert score((-5, 2, 1), (1, 4)) == 1 and -4 / 2 == -2 and 8 / 2 == 4 and 12 / 3 == 4
    assert score((-6, 2, 3), (0, 2)) == score((-6, 2, 3), (3, 0)) == 0 and score((-6, 2, 3), (3, 3)) == 9

    def step(w, q, y, eta):
        return train([(q, y)], w, eta, 1)[0]
    r = step((-4, 1, 1), (2, 1), 1, 1)
    assert (r[3], r[5], r[6], score(r[6], (2, 1))) == (-1, 1, (-3, 3, 2), 5)
    r = step((1, 2, -1), (3, 2), 0, .5)
    assert (r[3], r[5], r[6], score(r[6], (3, 2))) == (5, -1, (.5, .5, -2), -2)
    assert step((0, 1, -2), (2, 3), 1, 1)[3:] == (-4, 0, 1, (1, 3, 1))
    assert step((2, 1, 1), (1, 2), 0, .5)[3:] == (5, 1, -1, (1.5, .5, 0))
    for k, q, y, v, out, e, w in train(MANGOES):
        row = f'| ({q[0]}, {q[1]}) | {y} | {num(v)} | {out} | {num(e)} | {w[0]}, {w[1]}, {w[2]} |'
        assert row in two.replace('**', '').replace('−', '-'), row
    for i, (q, c) in enumerate(zip(CORNERS, train([(q, XOR(*q)) for q in CORNERS], rounds=3)[8:])):
        row = f'| ({q[0]}, {q[1]}) | {c[2]} | {num(c[3])} | {c[4]} | {num(c[5])} | {c[6][0]}, {c[6][1]}, {c[6][2]} |'
        assert row in three.replace('−', '-'), row
    for a, b in CORNERS:
        x3 = a * b
        assert f'| {a} | {b} | {a ^ b} | {x3} | {a + b - 2 * x3 - .5:g} |' in three.replace('−', '-')
        h1, h2 = a | b, a & b
        assert f'| {a} | {b} | {h1} | {h2} | {h1 - h2 - .5:g} | {a ^ b} |' in three.replace('−', '-')
        assert f'| ({a}, {b}) | {a & b} | {a + b - 1.5:g} | {int(a + b - 1.5 > 0)} |' in three.replace('−', '-')
    # run the program printed in lesson 2, and compare with the output printed under it
    code, shown = re.search(r'```python\n(.*?)```.*?```text\n(.*?)```', two, re.S).groups()
    for src, last in ((code, None), (code.replace('[((0, 0), 0), ((0, 1), 1), ((1, 0), 1), ((1, 1), 1)]',
                                                 '[((0, 0), 0), ((0, 1), 0), ((1, 0), 0), ((1, 1), 1)]'), 'round 6: 0 mistakes, weights -2 2 1')):
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            exec(src, {})
        out = buf.getvalue().strip()
        assert out == shown.strip() if last is None else out.split('\n')[-1] == last, out
    for t in (one, two, three):
        ids = re.findall(r'<!-- q: \w+ id="([0-9a-f]{8})"', t)
        assert len(ids) == t.count('<!-- q:') == len(set(ids))
        for img in re.findall(r'\]\(\.\./([^)]+\.svg)\)', t):
            assert os.path.exists('machine-learning/' + img), img
        for link in re.findall(r'\[\[([^|\]#]+)', t):
            assert os.path.exists(link + '.md'), link


if __name__ == '__main__':
    neuron()
    scene('pc-ex1-score.svg', 'Mango A at sweetness 6, softness 4 is on the ripe side with score 4. Mango B at (2, 3) is on the '
          'other side with score minus 2', (-10, 1, 2), (0, 10, 0, 6), 'sweetness', 'softness',
          [((6, 4), 1, 'A: score 4'), ((2, 3), 0, 'B: score −2')])
    scene('pc-ex2-line.svg', 'The line softness = 5 minus half of sweetness: it starts at 5 and falls 1 for every 2 across',
          (-10, 1, 2), (0, 10, 0, 6), 'sweetness', 'softness', [], [(.2, 5.3, 'intercept 5'), (3.2, 4.2, '2 across, 1 down')],
          [(2, 4), (4, 4), (4, 3)])
    scene('pc-ex3-negative.svg', 'The line debt = income minus 2. Below it the score is above 0: (5, 1) scores 2 and gets the loan, '
          'and (3, 4) scores minus 3 and does not', (-2, 1, -1), (0, 8, 0, 6), 'income', 'debt',
          [((5, 1), 1, 'score 2: lend'), ((3, 4), 0, 'score −3: refuse')])
    scene('pc-ex4-vertical.svg', 'With the second weight 0 the line is vertical at x1 = 3', (-6, 2, 0), (0, 6, 0, 5), 'x₁', 'x₂', [],
          [(3.1, 4.4, 'x₁ = 3')])
    scene('pc-quiz-line.svg', 'The line through (0, 2) and (3, 0), with the point (3, 3) on the class 1 side', (-6, 2, 3),
          (0, 5, 0, 4), 'x₁', 'x₂', [((3, 3), 1, 'score 9')])
    loop()
    moved('pc-ex1-update.svg', 'The line before and after the correction: the ripe mango at (2, 1) moves from score minus 1 to score 5',
          (-4, 1, 1), (-3, 3, 2), (2, 1), 1, (0, 5, 0, 4))
    moved('pc-ex2-update.svg', 'The line before and after the correction: the class 0 object at (3, 2) moves from score 5 to score minus 2',
          (1, 2, -1), (.5, .5, -2), (3, 2), 0, (0, 5, 0, 4))
    run_picture()
    gates()
    xor_loop()
    xor_feature()
    xor_net()
    check()
    print('all perceptron numbers check out')
