"""Draw the pictures for the five SSG 532 mock exams, and check every number, mark and link in them.

    python3 scripts/diagrams/ssg532_mocks.py      # run from the vault root

The papers are old-unilag-systems-engineering/500l/ssg-532-mock-exam-1.md to -5.md: 1 = 2025/26, 2 = 2024/25,
3 = 2023/24, 4 and 5 are ours. The answers are computed here and each one must be printed in its paper.
Output: engineering-design-and-prototyping/images/ssg532-m<paper>-*.svg. The other pictures come from the lessons.
"""
import math
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from edp_optimisation_and_cam import FONT, GREEN, GREY, METAL, ORANGE, OUT, dim, front, offset, scatter, spindle, up_text  # noqa: E402
from svgkit import GRID, INK, PIX, Svg, save_dot  # noqa: E402

PAPER = 'old-unilag-systems-engineering/500l/ssg-532-mock-exam-%d.md'
COLOURS = [PIX, ORANGE, '#a7f3d0', '#d8b4fe', '#fecaca']
# marks per question, choose, the most marks
SHAPE = {1: ([16, 15, 15, 15, 15, 15], 4, 61), 2: ([20] * 5, 3, 60), 3: ([5, 5, 5, 50], 3, 60),
         4: ([15] * 6, 4, 60), 5: ([15] * 6, 4, 60)}

# ---------- the data ----------
W2 = [0.35, 0.25, 0.20, 0.20]
S2 = {'A': [9, 4, 3, 8], 'B': [6, 9, 8, 3], 'C': [7, 7, 6, 6], 'D': [4, 4, 10, 9]}
W3 = {1: [5, 4, 4, 3, 3], 2: [5, 5, 4, 3, 3], 3: [5, 5, 4, 4, 3]}
S3 = {1: ([5, 4, 4, 3, 4], [3, 4, 2, 5, 2]), 2: ([4, 5, 3, 4, 5], [4, 4, 5, 3, 3]), 3: ([5, 4, 4, 5, 4], [3, 5, 4, 2, 4])}
PUGH_W = [3, 2, 2, 1, 1]
PUGH = {'X': [1, -1, 0, 1, -1], 'Y': [0, 1, 1, -1, 1], 'Z': [1, 0, -1, 0, 1]}
HOQ_W, HOQ = [5, 3, 4], {'Output power': [9, 1, 0], 'Mass': [0, 9, 0], 'Cell quality': [3, 0, 9]}
PAIRS = [('Panel', 'Board'), ('Battery', 'Board'), ('Lamp', 'Board'), ('Battery', 'Case'), ('Panel', 'Case')]
PUMPS = {'A': (3, 20), 'B': (4, 35), 'C': (5, 30), 'D': (6, 50), 'E': (8, 50), 'F': (9, 60)}


def dot(w, s):
    return sum(a * b for a, b in zip(w, s))


# ---------- the answers: (value, how the paper prints it), rows that must be printed ----------

def nums_1():
    return [], []


def nums_2():
    assert abs(sum(W2) - 1) < 1e-9
    t = {k: dot(W2, s) for k, s in S2.items()}
    assert max(t, key=t.get) == 'C' and min(S2['C']) == 6 and all(min(S2[k]) <= 4 for k in 'ABD')
    # the scores follow the descriptions in the question
    acc, bat, cost, comfort = ({k: s[i] for k, s in S2.items()} for i in range(4))
    assert max(acc, key=acc.get) == 'A' and min(acc, key=acc.get) == 'D' and max(bat, key=bat.get) == 'B'
    assert max(cost, key=cost.get) == 'D' and min(cost, key=cost.get) == 'A' and min(comfort, key=comfort.get) == 'B'
    names = ['Accuracy', 'Battery life', 'Cost-effectiveness', 'Comfort and aesthetics']
    rows = [f'| {n} | {W2[i]:.2f} | ' + ' | '.join(str(S2[k][i]) for k in 'ABCD') + ' |' for i, n in enumerate(names)]
    for k in 'ABCD':
        rows.append(r'\text{Score} &= ' + ' + '.join(f'{w * s:.2f}' for w, s in zip(W2, S2[k])))
    flight = 5000 / 15
    assert 2 * flight < 30 * 60
    return [(v, r'\mathbf{%.2f}' % v) for v in t.values()] + [
        (t['C'] - t['B'], 'only 0.05'), (100 * (W2[0] + W2[1]), '60% of the weight'), (flight, '333$ seconds'),
        (flight / 60, '5.6 minutes')], rows


def nums_3():
    a, b = S3[1]
    names = ['Purifying well and reliably', 'Ease of use', 'Affordability', 'Easy to deploy', 'Durability and maintenance']
    rows = [f'| {n} | {W3[1][i]} | {a[i]} | {b[i]} |' for i, n in enumerate(names)]
    rows += [r'\text{Total} &= ' + ' + '.join(str(w * s) for w, s in zip(W3[1], x)) for x in (a, b)]
    ans = [(dot(W3[1], a), r'\mathbf{78}'), (dot(W3[1], b), r'\mathbf{60}')]
    for case, shown in ((2, ('**84**', '**78**')), (3, ('**93**', '**76**'))):
        ans += [(dot(W3[case], s), t) for s, t in zip(S3[case], shown)]
        rows += [', '.join(map(str, s)) for s in S3[case]]
    return ans, rows


def nums_4():
    t = {k: dot(PUGH_W, s) for k, s in PUGH.items()}
    assert t == {'X': 1, 'Y': 4, 'Z': 2}
    names = ['Stands up to wind', 'Low cost', 'Quick to set up', 'Looks good', 'Easy to store']
    sign = {1: '+1', 0: '0', -1: '−1'}
    rows = [f'| {n} | {PUGH_W[i]} | ' + ' | '.join(sign[PUGH[k][i]] for k in 'XYZ') + ' |' for i, n in enumerate(names)]
    imp = {k: dot(HOQ_W, c) for k, c in HOQ.items()}
    assert imp == {'Output power': 48, 'Mass': 27, 'Cell quality': 51}
    for i, n in enumerate(['Charges quickly', 'Light to carry', 'Lasts for years']):
        rows.append(f'| {n} | {HOQ_W[i]} | ' + ' | '.join(str(c[i]) for c in HOQ.values()) + ' |')
    parts = ['Panel', 'Battery', 'Board', 'Lamp', 'Case']
    grid = {p: [any({p, q} == set(x) for x in PAIRS) for q in parts] for p in parts}
    assert sum(map(sum, grid.values())) == 10 and sum(grid['Board']) == 3 == max(map(sum, grid.values())) and sum(grid['Lamp']) == 1
    rows += [f'| **{p}** |' + ''.join(' X |' if x else ' |' for x in r) for p, r in grid.items()]
    return [(v, r'\mathbf{%d}' % v) for v in list(t.values()) + list(imp.values())], rows


def nums_5():
    assert front(PUMPS, ['low', 'high']) == ['A', 'B', 'D', 'F']
    left = {k: PUMPS[k] for k in 'ABD'}
    c = {k: (p[0] - 3) / (6 - 3) for k, p in left.items()}
    q = {k: (p[1] - 50) / (20 - 50) for k, p in left.items()}
    t = {k: 0.4 * c[k] + 0.6 * q[k] for k in left}
    assert min(t, key=t.get) == 'D'
    n = spindle(150, 8)
    assert abs(n - 150000 / 25.13) < 1 and abs(n - 5968) < 1        # printed as 5969, from pi x 8 rounded to 25.13
    assert offset(100, 70, 4) == [(-4, -4), (-4, 74), (104, 74), (104, -4)] and math.ceil(6.2 / 2) == 4
    feed, length = 0.04 * 2 * 6000, 2 * (108 + 78)
    one, pair = 0.90 * 0.98 * 0.96, 1 - 0.1 * 0.1
    rpn = [6 * 5 * 4, 10 * 3 * 5, 5 * 4 * 2]
    assert rpn[1] > rpn[0] > rpn[2]
    even = 2_400_000 / (3500 - 500)
    rows = [f'| {k} | {p[0]} | {p[1]} |' for k, p in PUMPS.items()]
    for m in (500, 2000):
        a, b = 3500 * m, 2_400_000 + 500 * m
        assert (a < b) == (m < even)
        rows.append(f'| {m:,} | 0 + (3,500 × {m:,}) = ₦{a:,} | 2,400,000 + (500 × {m:,}) = ₦{b:,} | {"Printing" if a < b else "Moulding"} |')
    return [(c['B'], r'\mathbf{0.333}'), (q['B'], r'\mathbf{0.5}'), (t['A'], '**0.600**'), (t['B'], '**0.433**'), (t['D'], '**0.400**'),
            (150000 / 25.13, r'\mathbf{5969\ rev/min}'), (feed, r'\mathbf{480\ mm/min}'), (length, r'\mathbf{372\ mm}'),
            (length * 4 / feed, r'\mathbf{3.1\ minutes}'), (8000 / 100, r'\mathbf{80\ MPa}'), (240 / 80, r'\mathbf{3}'),
            (240 / 2.5, r'\mathbf{96\ MPa}'), (12000 / 96, r'\mathbf{125\ mm^2}'), (0.9 * 0.98, '0.882 '), (one, r'\mathbf{0.847}'),
            (pair, r'\mathbf{0.99}'), (pair * 0.98, '0.9702 '), (pair * 0.98 * 0.96, r'\mathbf{0.931}'),
            (math.exp(-600 / 3000), r'\mathbf{0.819}'), (3000 / 3020, r'\mathbf{0.993}'), (rpn[0], r'\mathbf{120}'),
            (rpn[1], r'\mathbf{150}'), (rpn[2], r'\mathbf{40}'), (10 * 1 * 3, r'\mathbf{30}'), (3 * 4, r'\mathbf{12}'),
            (even, r'\mathbf{800\ parts}')], rows


# ---------- the pictures ----------

def stacked(name, title, bars, weights, labels, step, best):
    """bars: [(name, scores)]. Each bar is weight x score stacked, labelled with its total."""
    W, H, x0, base, h = 600, 380, 55, 300, 240
    top = max(dot(weights, s) for _, s in bars) * 1.08
    s = Svg(W, H, title)
    v = 0
    while v <= top:
        s.line(x0, base - v / top * h, 420, base - v / top * h, GRID, 1)
        s.text(x0 - 8, base - v / top * h + 4, v, size=12, anchor='end')
        v += step
    gap = 360 / len(bars)
    for i, (n, sc) in enumerate(bars):
        x, y, bw = x0 + 10 + i * gap + gap * 0.15, base, gap * 0.65
        for c, w, k in zip(COLOURS, weights, sc):
            y -= w * k / top * h
            s.rect(x, y, bw, w * k / top * h, c, INK)
            s.text(x + bw / 2, y + w * k / top * h / 2 + 4, f'{w * k:.4g}', size=12)
        t = dot(weights, sc)
        s.text(x + bw / 2, y - 8, f'{t:.2f}' if isinstance(weights[0], float) else t, size=15, weight='bold',
               color=GREEN if n == best else INK)
        s.text(x + bw / 2, base + 20, n, size=13, weight='bold' if n == best else 'normal')
    for i, lab in enumerate(labels):
        s.rect(436, 70 + i * 28, 15, 15, COLOURS[i], INK)
        s.text(458, 82 + i * 28, lab, size=12, anchor='start')
    s.text(240, 350, 'each part is weight × score; the tallest bar wins', size=13)
    s.save(name, OUT)


def m4_grid():
    s = Svg(560, 440, 'A power-interest grid: the Ministry of Health is in manage closely, the Standards Organisation in keep '
                      'satisfied, patients and nurses in keep informed, and neighbours of the factory in monitor')
    x0, y0, w, h = 80, 30, 440, 340
    boxes = [('#fef3c7', 'Keep satisfied', ['Standards Organisation']), ('#fee2e2', 'Manage closely', ['Ministry of Health']),
             ('#e5e7eb', 'Monitor', ['Neighbours of the factory']), ('#dbeafe', 'Keep informed', ['Patients', 'Nurses'])]
    for k, (fill, lab, who) in enumerate(boxes):
        cx, cy = x0 + (k % 2) * w / 2, y0 + (k // 2) * h / 2
        s.rect(cx, cy, w / 2, h / 2, fill, INK)
        s.text(cx + w / 4, cy + 32, lab, size=15, weight='bold')
        for i, n in enumerate(who):
            s.circle(cx + 24, cy + 76 + i * 32, 5, PIX)
            s.text(cx + 36, cy + 80 + i * 32, n, size=13, anchor='start')
    s.text(x0 + w / 2, y0 + h + 32, 'interest in the project →', size=13)
    up_text(s, 40, y0 + h / 2, 'power over the project →')
    for x, y, t, a in ((x0, y0 + h + 16, 'low', 'start'), (x0 + w, y0 + h + 16, 'high', 'end'), (x0 - 6, y0 + h, 'low', 'end'),
                       (x0 - 6, y0 + 12, 'high', 'end')):
        s.text(x, y, t, size=12, color=GREY, anchor=a)
    s.save('ssg532-m4-grid.svg', OUT)


def m4_importance():
    s = Svg(560, 210, 'Importance of each engineering requirement: output power 48, mass 27, cell quality 51')
    for i, (n, col) in enumerate(HOQ.items()):
        v, y = dot(HOQ_W, col), 25 + i * 50
        s.text(140, y + 21, n, size=14, anchor='end')
        s.rect(150, y, v * 6.6, 32, GREEN if v == 51 else PIX, INK)
        s.text(150 + v * 6.6 + 10, y + 21, v, size=15, weight='bold', anchor='start')
    s.text(280, 195, 'importance: weight × link, added up', size=13)
    s.save('ssg532-m4-importance.svg', OUT)


def m4_tree():
    kids = [('Collect\\nenergy', 'Solar panel'), ('Store\\nenergy', 'Battery'), ('Control\\nthe light', 'Control board'),
            ('Make\\nlight', 'LED lamp'), ('Protect\\nand carry', 'Case')]
    body = 'r [label="Give light without mains power", fillcolor="#fef3c7"];\n'
    for i, (f, p) in enumerate(kids):
        body += f'f{i} [label="{f}", fillcolor="#dbeafe"]; p{i} [label="{p}", fillcolor="#d1fae5"]; r->f{i}->p{i};\n'
    save_dot(f'digraph {{ bgcolor="white"; pad=0.25; nodesep=0.25; ranksep=0.4;\nnode [fontname="{FONT}", fontsize=14, shape=box, '
             f'style="rounded,filled", color="{INK}"];\nedge [color="{INK}"];\n{body}}}', 'ssg532-m4-tree.svg',
             'Functional decomposition of a solar lantern: its overall function, five subfunctions and the part that does each', OUT)


def m5_path():
    k, x0, y0 = 4, 80, 335
    s = Svg(560, 400, 'A 100 by 70 mm plate with the path of an 8 mm cutter 4 mm outside it, corners X-4 Y-4, X-4 Y74, X104 Y74, X104 Y-4')

    def P(x, y):
        return x0 + x * k, y0 - y * k
    s.rect(*P(0, 70), 100 * k, 70 * k, METAL, INK, 1.8)
    pts = [P(*c) for c in offset(100, 70, 4)]
    s.path('M ' + ' L '.join('%.1f %.1f' % p for p in pts) + ' Z', PIX, 2.5, dash='7 5')
    for (a, b), (x, y) in zip(offset(100, 70, 4), pts):
        s.circle(x, y, 4, PIX)
        s.text(x, y + (20 if b < 0 else -10), f'X{a} Y{b}', size=13, color=PIX, weight='bold')
    dim(s, *P(0, 8), *P(100, 8), '100 mm')
    dim(s, *P(90, 0), *P(90, 70), '70 mm', dx=-30, dy=4)
    s.text(*P(45, 36), 'the plate', size=14, color=GREY)
    s.text(280, 388, 'dashed blue: the path of the cutter\'s centre, 4 mm outside', size=13, color=PIX)
    s.save('ssg532-m5-path.svg', OUT)


def m5_blocks():
    s = Svg(560, 330, 'Top: pump 0.90, controller 0.98 and filter 0.96 in series. Bottom: two pumps in parallel, then the controller and filter')

    def box(x, y, name, r, fill='#dbeafe'):
        s.rect(x, y, 110, 48, fill, INK)
        s.text(x + 55, y + 20, name, size=13)
        s.text(x + 55, y + 38, r, size=13, weight='bold')

    def row(y, spare):
        s.line(20, y, 540, y, INK, 1.8)
        if spare:
            for d in (-34, 34):
                s.path(f'M 50 {y} L 50 {y + d} L 210 {y + d} L 210 {y}', INK, 1.8)
            s.rect(51.5, y - 8, 157, 16, '#ffffff')            # break the straight line between the two branches
            box(75, y - 58, 'Pump', '0.90')
            box(75, y + 10, 'Spare pump', '0.90', '#d1fae5')
        else:
            box(75, y - 24, 'Pump', '0.90')
        box(240, y - 24, 'Controller', '0.98')
        box(390, y - 24, 'Filter', '0.96')
    s.text(20, 24, 'One pump', size=14, weight='bold', anchor='start')
    row(70, False)
    s.text(20, 138, 'With a spare pump', size=14, weight='bold', anchor='start')
    row(230, True)
    s.save('ssg532-m5-blocks.svg', OUT)


def m5_break_even():
    W, H, x0, y0, w, h = 560, 390, 70, 25, 450, 295
    s = Svg(W, H, 'Total cost against number of parts: 3D printing starts at zero and rises steeply, injection moulding starts at 2.4 '
                  'million naira and rises slowly, and they cross at 800 parts')

    def P(n, c):
        return x0 + n / 2000 * w, y0 + h - c / 7e6 * h
    for c in range(0, 8):
        s.line(*P(0, c * 1e6), *P(2000, c * 1e6), GRID, 1)
        s.text(x0 - 8, P(0, c * 1e6)[1] + 4, c, size=12, anchor='end')
    for n in range(0, 2001, 400):
        s.line(*P(n, 0), *P(n, 7e6), GRID, 1)
        s.text(P(n, 0)[0], y0 + h + 18, f'{n:,}', size=12)
    s.line(x0, y0, x0, y0 + h)
    s.line(x0, y0 + h, x0 + w, y0 + h)
    s.line(*P(0, 0), *P(2000, 7e6), PIX, 3)
    s.line(*P(0, 2.4e6), *P(2000, 3.4e6), ORANGE, 3)
    s.line(*P(800, 2.8e6), *P(800, 0), GREEN, 1.8, '5 4')
    s.circle(*P(800, 2.8e6), 6, GREEN, INK)
    s.text(P(800, 0)[0] - 12, P(0, 3.35e6)[1], '800 parts', size=14, weight='bold', color=GREEN, anchor='end')
    s.text(P(1330, 0)[0], P(0, 5.5e6)[1], '3D printing', size=14, color=PIX, weight='bold', anchor='end')
    s.text(P(1980, 0)[0], P(0, 2.7e6)[1], 'injection moulding', size=14, color='#b45309', weight='bold', anchor='end')
    s.text(x0 + w / 2, H - 14, 'number of parts', size=13)
    up_text(s, 26, y0 + h / 2, 'total cost (millions of naira)')
    s.save('ssg532-m5-break-even.svg', OUT)


def draw():
    stacked('ssg532-m2-scores.svg', 'Weighted scores of four wearable concepts: A 6.35, B 6.55, C 6.60 and D 6.20',
            list(S2.items()), W2, ['Accuracy', 'Battery life', 'Cost', 'Comfort and looks'], 1, 'C')
    stacked('ssg532-m3-totals.svg', 'Weighted totals: the pump bucket 78 and the sunlight bottle 60',
            [('A: pump bucket', S3[1][0]), ('B: sunlight bottle', S3[1][1])], W3[1],
            ['Purifying', 'Ease of use', 'Affordability', 'Deployment', 'Maintenance'], 20, 'A: pump bucket')
    m4_grid()
    m4_importance()
    m4_tree()
    scatter('ssg532-m5-pareto.svg', 'Six pumps by cost and flow: A, B, D and F form the front along the top left; C and E are behind it',
            PUMPS, ['low', 'high'], (2, 10), (0, 80), range(2, 11), range(0, 71, 10), 'cost (₦100,000s)', 'flow (litres per minute)',
            labels={k: (10, 20) for k in PUMPS})
    m5_path()
    m5_blocks()
    m5_break_even()


# ---------- the papers ----------

def check_paper(n):
    with open(PAPER % n, encoding='utf-8') as f:
        text = f.read()
    marks, choose, most = SHAPE[n]
    for bit in ('minutes: 120\n', f'choose: {choose}\n', f'out of {most} marks'):
        assert bit in text, (n, bit)
    assert sum(sorted(marks)[-choose:]) == most
    qs = re.split(r'^## (?:Question \d|About.*)\n', text, flags=re.M)[1:-1]
    assert [sum(int(m) for m in re.findall(r'<!-- q: [^\n]*marks="(\d+)"', q)) for q in qs] == marks, n
    bad = []
    ids = re.findall(r'<!-- q: \w+ id="([0-9a-f]{8})"', text)
    parts = re.findall(r'marks="(\d+)" -->\n(.*?)<details><summary>Solution</summary>(.*?)</details>', text, re.S)
    assert len(ids) == len(set(ids)) == len(parts), n
    for m, body, sol in parts:
        if re.findall(r'\((\d+) marks?\)', body) != [m]:
            bad.append((n, 'question marks', body[:70]))
        given = [int(x) for x in re.findall(r'\((\d+) marks?[^)]*\)', sol)]
        if sum(given) != int(m):
            bad.append((n, 'solution marks', body[:70], m, given))
        if '**Revise:**' not in sol:
            bad.append((n, 'no Revise line', body[:70]))
    for block in re.findall(r'\\begin\{aligned\}(.*?)\\end\{aligned\}', text, re.S):
        if '&&' in block.strip().split('\n')[-1]:
            bad.append((n, 'note on the last line', block.strip()[-70:]))
    pics = re.findall(r'\]\(\.\./\.\./([^)]+\.svg)\)', text)
    bad += [(n, 'no picture', i) for i in pics if not os.path.exists(i)]
    bad += [(n, 'no lesson', k) for k in re.findall(r'\[\[([^|\]#]+)', text) if not os.path.exists(k + '.md')]
    answers, rows = globals()[f'nums_{n}']()
    for value, shown in answers:
        num = re.search(r'-?\d+(\.\d+)?', shown.replace('{,}', '').replace(',', '')).group(0)
        places = len(num.split('.')[1]) if '.' in num else 0
        if abs(value - float(num)) > 0.5 * 10 ** -places + 1e-9:
            bad.append((n, 'wrong number', value, shown))
        if shown not in text:
            bad.append((n, 'not printed', shown))
    bad += [(n, 'row not printed', r) for r in rows if r not in text]
    return len(answers) + len(rows), len(pics), bad


if __name__ == '__main__':
    draw()
    done = [check_paper(k) for k in SHAPE]
    problems = [b for *_, bs in done for b in bs]
    for b in problems:
        print(b)
    print(f'SSG 532 mocks: {sum(a for a, *_ in done)} answers, {sum(b for _, b, _ in done)} pictures, {len(problems)} problems')
    sys.exit(bool(problems))
