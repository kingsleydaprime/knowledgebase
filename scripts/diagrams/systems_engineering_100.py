"""Check the numbers in three 100-level systems engineering lessons, then draw their pictures.

    python3 scripts/diagrams/systems_engineering_100.py

Run from the vault root. Lessons: software systems engineering, specialty engineering, and systems of systems and agile
systems engineering (systems-engineering/13 to 15). Output: systems-engineering/images/se-*.svg.
"""
import glob
import math
import os
import sys
from itertools import combinations, product

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from svgkit import Svg  # noqa: E402

OUT = 'systems-engineering/images'
INK, BLUE, GREEN, RED, ORANGE, GREY = '#1f2933', '#2563eb', '#059669', '#dc2626', '#d97706', '#6b7280'
PALE = {BLUE: '#dbeafe', GREEN: '#d1fae5', RED: '#fee2e2', ORANGE: '#ffedd5', GREY: '#f3f4f6'}


# ------------------------------------------------------------------ sums
def series(*r):
    return math.prod(r)


def parallel(*r):
    return 1 - math.prod(1 - x for x in r)


def ready(mtbf, mttr):
    return mtbf / (mtbf + mttr)


def links(n):
    return len(list(combinations(range(n), 2)))


def says(lesson, *texts):
    t = open(glob.glob(f'systems-engineering/{lesson}-*.md')[0]).read()
    for x in texts:
        assert x in t, (lesson, x)


def check():
    steps = (100, 20, 180, 50)
    assert (sum(steps), 500 - sum(steps), 150 / 500, 500 - sum(steps) - 400) == (350, 150, .3, -250)
    avg = 90000 / (1.5 * 3600)
    assert f'{avg:.1f}' == '16.7' and round(3 * avg, 6) == 50 and math.ceil(50 / 20) == 3
    assert len(list(product((0, 1), repeat=3))) == 8 and (2 ** 10, 2 ** 20) == (1024, 1048576) and f'{2 ** 20 / 86400:.0f}' == '12'
    assert 800 - (350 + 250 + 80) == 120 and math.ceil(5 * 72000 / 3600 / 18) == 6 and 2 ** 6 == 64
    says('13', r'\mathbf{150 \text{ ms}}', r'\mathbf{-250 \text{ ms}}', r'1\,048\,576', 'answer="120"', 'answer="6"', 'answer="64"')

    one, two = series(.9, .95, .98), series(parallel(.9, .9), .95, .98)
    assert (f'{one:.3f}', f'{parallel(.9, .9):.2f}', f'{two:.3f}', f'{series(.9, .95, parallel(.98, .98)):.3f}') == ('0.838', '0.99', '0.922', '0.855')
    assert f'{.9 * .95:.3f}' == '0.855' and f'{.99 * .95:.4f}' == '0.9405'
    a = [ready(190, 10), ready(380, 10), ready(190, 2)]
    assert [f'{x:.3f}' for x in a] == ['0.950', '0.974', '0.990'] and [round(1000 * (1 - x)) for x in a] == [50, 26, 10]
    assert f'{series(.95, .9, .9):.4f}' == '0.7695' and f'{parallel(.8, .8):.2f}' == '0.96' and ready(120, 5) == .96
    says('14', r'\mathbf{0.838}', r'\mathbf{0.99}', r'\mathbf{0.922}', r'\mathbf{0.95}', r'\mathbf{0.974}', r'\mathbf{0.990}', 'answer="0.7695"')

    assert [links(n) for n in (4, 5, 6, 10, 11, 12)] == [6, 10, 15, 45, 55, 66] and links(11) - links(10) == 10
    assert (10 / 4, links(10) / links(4), links(12) - 12) == (2.5, 7.5, 54)
    left, n = 60, 0
    while left > 0:
        left, n = left - 9, n + 1
    assert (60 / 12, n, n * 2, math.ceil(42 / 9), math.ceil(50 / 14) * 3) == (5, 7, 14, 5, 12)
    says('15', r'\mathbf{6}', r'\mathbf{45}', r'\mathbf{10}', 'answer="15"', 'answer="54"', 'answer="12"', '**14 weeks**')


# ------------------------------------------------------------------ drawing
def box(s, x, y, w, h, text, col=BLUE, size=14):
    rows = text.split('\n')
    s.rect(x, y, w, h, PALE[col], stroke=col, width=2)
    for k, r in enumerate(rows):
        s.text(x + w / 2, y + h / 2 + 5 + (k - (len(rows) - 1) / 2) * 18, r, size=size if k == 0 else size - 1.5, weight='700' if k == 0 else 'normal')


def arrow(s, x1, y1, x2, y2, col=INK, both=False, width=2):
    s.line(x1, y1, x2, y2, color=col, width=width)
    for (ax, ay, bx, by) in ((x1, y1, x2, y2),) + (((x2, y2, x1, y1),) if both else ()):
        t = math.atan2(by - ay, bx - ax)
        p = [(bx - 11 * math.cos(t + d), by - 11 * math.sin(t + d)) for d in (.42, -.42)]
        s.add(f'<path d="M {bx:.1f} {by:.1f} L {p[0][0]:.1f} {p[0][1]:.1f} L {p[1][0]:.1f} {p[1][1]:.1f} Z" fill="{col}"/>')


def bars(name, title, rows, top, unit='', width=560, left=150):
    """rows: (label, value, shown, colour)"""
    s = Svg(width, 30 + 46 * len(rows), title)
    for k, (lab, v, shown, col) in enumerate(rows):
        y, w = 18 + 46 * k, v / top * (width - left - 110)
        s.text(left - 10, y + 19, lab, anchor='end', weight='600')
        s.rect(left, y, w, 28, col, opacity=.8)
        s.text(left + w + 9, y + 19, shown + unit, anchor='start', weight='700')
    s.save(name + '.svg', OUT)


def ring(s, cx, cy, r, n, start=-90):
    return [(cx + r * math.cos(math.radians(start + 360 * k / n)), cy + r * math.sin(math.radians(start + 360 * k / n))) for k in range(n)]


def network(s, cx, cy, r, n, hub, head):
    pts = ring(s, cx, cy, r, n)
    if hub:
        for x, y in pts:
            s.line(x, y, cx, cy, color=GREEN, width=2)
        s.rect(cx - 13, cy - 13, 26, 26, GREEN)
    else:
        for a, b in combinations(pts, 2):
            s.line(*a, *b, color=ORANGE, width=2)
    for x, y in pts:
        s.circle(x, y, 10, BLUE, '#ffffff')
    s.text(cx, cy + r + 38, head, size=14, weight='700')


def budget(name, title, steps, limit, total):
    s = Svg(600, 170, title)
    k = 440 / 750
    x = 40
    for lab, ms, col in steps:
        s.rect(x, 60, ms * k, 46, PALE[col], stroke=col, width=2)
        if ms > 60:
            s.text(x + ms * k / 2, 88, str(ms), weight='700')
            s.text(x + ms * k / 2, 126, lab, size=12.5)
        else:
            s.text(x + ms * k / 2, 88, str(ms), size=11 if ms < 40 else 13, weight='700')
            s.text(x + ms * k / 2, 143, lab, size=12.5)
            s.line(x + ms * k / 2, 108, x + ms * k / 2, 130, color=GREY, width=1)
        x += ms * k
    L = 40 + limit * k
    s.line(L, 30, L, 116, color=RED, width=3)
    s.text(L, 22, f'limit: {limit} ms', color=RED, weight='700')
    if total < limit:
        s.rect(x, 60, L - x, 46, '#ffffff', stroke=GREY, width=1.2)
        s.text((x + L) / 2, 88, f'{limit - total} free', color=GREEN, weight='700')
    else:
        s.text(x + 10, 88, f'{total - limit} over', color=RED, anchor='start', weight='700')
    s.save(name + '.svg', OUT)


def draw13():
    s = Svg(660, 250, 'The bus card system')
    s.rect(20, 40, 340, 180, '#ffffff', stroke=GREY, width=1.5)
    s.text(35, 62, 'on the bus', color=GREY, anchor='start', weight='600')
    box(s, 40, 100, 100, 70, 'Card\nyour money'), box(s, 235, 100, 105, 70, 'Reader\ntakes the fare')
    box(s, 480, 30, 150, 70, 'Main computer\nkeeps the record', GREEN), box(s, 480, 160, 150, 70, "Agent's phone\nloads money", ORANGE)
    arrow(s, 140, 135, 235, 135, both=True), s.text(188, 125, 'tap', weight='600')
    arrow(s, 340, 120, 480, 70), s.text(405, 80, 'taps', weight='600')
    arrow(s, 555, 160, 555, 100, both=True)
    s.save('se-bus-card.svg', OUT)

    s = Svg(660, 260, 'Hardware wears out, software is changed')
    for left, name in ((40, 'Hardware'), (370, 'Software')):
        s.line(left, 215, left + 260, 215), s.line(left, 215, left, 45)
        s.text(left + 130, 28, name, size=15, weight='700'), s.text(left + 130, 240, 'time'), s.text(left + 6, 58, 'failures', anchor='start', size=12)
    f = lambda t: 24 + 110 * math.exp(-t * 14) + 118 * math.exp((t - 1) * 9)  # noqa: E731
    s.path('M ' + ' L '.join(f'{40 + 255 * k / 100:.1f} {215 - f(k / 100):.1f}' for k in range(101)), BLUE, 3)
    s.text(282, 105, 'wears out', color=BLUE, anchor='end', weight='700')
    pts, v = [], 135
    for c in range(4):
        pts += [(370 + 64 * (c + k / 20), 215 - 22 - (v - 22) * math.exp(-k / 7)) for k in range(20)]
        if c < 3:
            x = 370 + 64 * (c + 1)
            arrow(s, x, 108, x, 135, RED)
        v = 75
    s.path('M ' + ' L '.join('%.1f %.1f' % p for p in pts), ORANGE, 3)
    s.text(498, 98, 'each change', color=RED, weight='700')
    s.save('se-wear.svg', OUT)

    A = [('read card', 100, BLUE), ('check', 20, ORANGE), ('write balance', 180, GREEN), ('beep', 50, GREY)]
    budget('se-budget-1', 'A tap that fits in 500 ms', A, 500, 350)
    budget('se-budget-2', 'A tap that does not fit', A[:1] + [('ask the main computer', 400, RED)] + A[1:], 500, 750)
    bars('se-load', 'Taps each second', [('average', 16.7, '16.7', GREY), ('worst minute', 50, '50', RED), ('3 computers', 60, '60', GREEN)], 60, ' taps a second', 600)

    s = Svg(560, 300, 'Every question doubles the cases')
    xs = [280]
    for lev in range(4):
        y = 40 + 75 * lev
        nxt = [x + d * 256 / 2 ** (lev + 1) for x in xs for d in (-1, 1)]
        if lev < 3:
            for i, x in enumerate(nxt):
                s.line(xs[i // 2], y, x, y + 75, color=GREY)
                if lev == 0:
                    s.text((xs[0] + x) / 2 + (-14 if i == 0 else 14), y + 28, ('yes', 'no')[i], size=12.5, color=GREY)
        for x in xs:
            s.circle(x, y, 9, BLUE if lev < 3 else GREEN)
        s.text(8, y + 5, f'{len(xs)}', size=16, anchor='start', weight='700', color=GREEN if lev == 3 else INK)
        xs = nxt
    s.save('se-cases.svg', OUT)

    s = Svg(560, 250, 'Four layers of testing')
    for k, (t, col) in enumerate((('4. In the real place', GREEN), ('3. With the real hardware', ORANGE), ('2. Pieces together', BLUE), ('1. One piece alone', GREY))):
        box(s, 150 - 40 * k + 10, 20 + 54 * k, 260 + 80 * k - 40, 44, t, col)
    arrow(s, 510, 228, 510, 25), s.text(520, 130, 'go up', anchor='start', size=12.5, weight='600')
    s.save('se-layers.svg', OUT)


def chain(name, title, items, size=(620, 120), end=None):
    s = Svg(*size, title)
    y = size[1] / 2
    s.line(15, y, size[0] - (110 if end else 15), y, width=2.5)
    gap = (size[0] - 60 - (100 if end else 0)) / len(items)
    for k, (t, col) in enumerate(items):
        box(s, 30 + gap * k + 10, y - 30, gap - 30, 60, t, col)
    if end:
        s.text(size[0] - 100, y + 6, end, size=18, anchor='start', color=GREEN, weight='700')
    s.save(name + '.svg', OUT)


def pair(s, x1, x2, y, texts, w=130, gap=42, h=50, col=BLUE):
    """Boxes side by side electrically: the line splits at x1 and joins again at x2."""
    ys = [y + (k - (len(texts) - 1) / 2) * 2 * gap for k in range(len(texts))]
    s.line(x1, ys[0], x1, ys[-1], width=2.5), s.line(x2, ys[0], x2, ys[-1], width=2.5)
    for t, yy in zip(texts, ys):
        s.line(x1, yy, x2, yy, width=2.5)
        box(s, (x1 + x2 - w) / 2, yy - h / 2, w, h, t, col)


def draw14():
    chain('se-series', 'Three parts in series', [('Battery\n0.90', ORANGE), ('Radio\n0.95', BLUE), ('Screen\n0.98', BLUE)])
    bars('se-bars', 'The whole is weaker than each part', [('battery', .9, '0.90', BLUE), ('radio', .95, '0.95', BLUE), ('screen', .98, '0.98', BLUE), ('whole reader', .838, '0.838', RED)], 1)
    chain('se-mixed', 'The reader with two batteries', [('Pair of batteries\n0.99', GREEN), ('Radio\n0.95', BLUE), ('Screen\n0.98', BLUE)], (660, 120), '= 0.922')
    s = Svg(460, 190, 'Two batteries in parallel')
    s.line(20, 95, 110, 95, width=2.5), s.line(350, 95, 440, 95, width=2.5)
    pair(s, 110, 350, 95, ['Battery 1\n0.90', 'Battery 2\n0.90'])
    s.save('se-parallel.svg', OUT)

    s = Svg(520, 270, 'Chances of failing, out of 100')
    for left, bad, head in ((30, 10, 'one battery: 10 fail'), (290, 1, 'two batteries: 1 fails')):
        for k in range(100):
            s.rect(left + 20 * (k % 10), 20 + 20 * (k // 10), 17, 17, RED if k < bad else '#a7f3d0')
        s.text(left + 99, 245, head, weight='700')
    s.save('se-squares.svg', OUT)

    s = Svg(640, 110, 'Running and being repaired')
    x = 20
    for k in range(3):
        s.rect(x, 30, 165, 36, GREEN, opacity=.75), s.rect(x + 165, 30, 30, 36, RED, opacity=.85)
        if k == 0:
            s.text(x + 82, 53, 'running', color='#ffffff', weight='700')
            s.text(x + 82, 90, 'MTBF', color=GREEN, weight='700'), s.text(x + 180, 90, 'MTTR', color=RED, weight='700')
        x += 195
    s.text(618, 53, '…', size=18)
    s.save('se-availability.svg', OUT)
    bars('se-plans', 'Hours lost in every 1,000', [('now', 50, '50', RED), ('Plan A', 26, '26', ORANGE), ('Plan B', 10, '10', GREEN)], 50, ' hours lost')

    s = Svg(600, 210, 'Which safety measure first?')
    for k, (t, col) in enumerate((('1. Remove the danger\na soft edge', GREEN), ('2. Guard against it\na sensor', ORANGE), ('3. Warn people\na notice', RED))):
        box(s, 20 + 190 * k, 20 + 40 * k, 180, 170 - 40 * k, t, col)
    s.save('se-safety.svg', OUT)

    s = Svg(600, 190, 'Two pumps and a filter')
    s.text(48, 80, 'water in', weight='600'), s.line(15, 95, 110, 95, width=2.5), s.line(310, 95, 585, 95, width=2.5)
    pair(s, 110, 310, 95, ['Pump 1', 'Pump 2'], w=110), box(s, 360, 68, 110, 54, 'Filter', GREEN), s.text(535, 80, 'water out', weight='600')
    s.save('se-quiz-pumps.svg', OUT)


def draw15():
    s = Svg(620, 320, 'Four systems share one card')
    for (x, y, t, col) in ((20, 20, 'Buses\nown boss, own money', BLUE), (420, 20, 'Trains\nown boss, own money', ORANGE), (20, 230, 'Ferries\nown boss, own money', RED), (420, 230, 'Bank\nown boss, own money', GREY)):
        s.line(x + 90, y + 35, 310, 160, color=GREEN, width=3)
    for (x, y, t, col) in ((20, 20, 'Buses\nown boss, own money', BLUE), (420, 20, 'Trains\nown boss, own money', ORANGE), (20, 230, 'Ferries\nown boss, own money', RED), (420, 230, 'Bank\nown boss, own money', GREY)):
        box(s, x, y, 180, 70, t, col)
    box(s, 210, 125, 200, 70, 'Shared card\nthe agreement', GREEN)
    s.save('se-sos.svg', OUT)

    for name, n in (('se-links', 5), ('se-links-4', 4)):
        s = Svg(540, 290, f'{n} systems, two ways to connect them')
        network(s, 140, 130, 95, n, False, f'every pair: {links(n)}'), network(s, 400, 130, 95, n, True, f'shared standard: {n}')
        s.save(name + '.svg', OUT)

    s = Svg(560, 300, 'Connections against the number of systems')
    X, Y = lambda n: 60 + 40 * n, lambda c: 250 - 4.6 * c  # noqa: E731
    for c in (10, 20, 30, 40):
        s.line(60, Y(c), 470, Y(c), color='#e5e7eb'), s.text(50, Y(c) + 5, c, anchor='end', size=12)
    for n in (2, 4, 6, 8, 10):
        s.text(X(n), 268, n, size=12)
    s.line(60, 250, 470, 250), s.line(60, 250, 60, 30), s.text(260, 290, 'number of systems')
    for f, col, lab in ((links, ORANGE, 'every pair: 45'), (lambda n: n, GREEN, 'shared: 10')):
        s.path('M ' + ' L '.join(f'{X(n)} {Y(f(n)):.1f}' for n in range(2, 11)), col, 3)
        for n in range(2, 11):
            s.circle(X(n), Y(f(n)), 4, col)
        s.text(X(10) + 8, Y(f(10)) + (5 if f is not links else -8), lab, color=col, anchor='start' if f is not links else 'end', weight='700')
    s.save('se-links-graph.svg', OUT)

    s = Svg(600, 290, 'One more member')
    for cx, hub, lab in ((150, False, '10 new connections'), (450, True, '1 new connection')):
        pts = ring(s, cx, 130, 95, 10)
        new = (cx, 130) if not hub else (cx + 125, 215)
        if hub:
            for p in pts:
                s.line(*p, cx, 130, color='#cbd5e1', width=1.5)
            s.line(*new, cx, 130, color=RED, width=3), s.rect(cx - 13, 117, 26, 26, GREEN)
        else:
            for p in pts:
                s.line(*p, *new, color=RED, width=2.4)
        for p in pts:
            s.circle(*p, 9, BLUE, '#ffffff')
        s.circle(*new, 12, RED, '#ffffff'), s.text(cx, 270, lab, size=14, weight='700')
    s.save('se-newcomer.svg', OUT)

    s = Svg(560, 330, 'The four parts of an enterprise')
    B = ((190, 15, 'People\nwho does it', BLUE), (375, 130, 'Process\nthe agreed steps', ORANGE), (190, 245, 'Information\nwhat is known', GREY), (5, 130, 'Technology\nthe tools', RED))
    C = [(x + 90, y + 35) for x, y, *_ in B]
    for a, b in combinations(C, 2):
        s.line(*a, *b, color='#cbd5e1', width=2.5)
    for x, y, t, col in B:
        box(s, x, y, 180, 70, t, col)
    s.add(f'<ellipse cx="280" cy="165" rx="62" ry="30" fill="{PALE[GREEN]}" stroke="{GREEN}" stroke-width="2"/>'), s.text(280, 170, 'the mission', weight='700')
    s.save('se-enterprise.svg', OUT)

    s = Svg(560, 300, 'One agile cycle')
    box(s, 200, 15, 160, 60, 'Choose\nfrom the backlog', BLUE), box(s, 390, 120, 160, 60, 'Build\nand test it', ORANGE)
    box(s, 200, 225, 160, 60, 'Show\nto real users', GREEN), box(s, 10, 120, 160, 60, 'Learn\nchange the list', RED)
    arrow(s, 362, 50, 460, 116), arrow(s, 460, 184, 364, 250), arrow(s, 198, 250, 95, 184), arrow(s, 95, 116, 196, 50)
    s.text(280, 145, 'one cycle:', weight='700'), s.text(280, 165, '2 weeks')
    s.save('se-cycle.svg', OUT)

    s = Svg(580, 300, 'Points left after each cycle')
    X, Y = lambda c: 60 + 60 * c, lambda p: 250 - 3.5 * p  # noqa: E731
    for p in (20, 40, 60):
        s.line(60, Y(p), 490, Y(p), color='#e5e7eb'), s.text(50, Y(p) + 5, p, anchor='end', size=12)
    for c in range(8):
        s.text(X(c), 268, c, size=12)
    s.line(60, 250, 490, 250), s.line(60, 250, 60, 25), s.text(270, 290, 'cycles finished'), s.text(66, 22, 'points left', anchor='start', size=12)
    for v, col, lab, at in ((12, BLUE, 'plan: 12 each', (2.2, 13)), (9, RED, 'real: 9 each', (4.5, 29))):
        pts = [(c, max(0, 60 - v * c)) for c in range(8) if 60 - v * (c - 1) > 0]
        s.path('M ' + ' L '.join(f'{X(c)} {Y(p):.1f}' for c, p in pts), col, 3)
        for c, p in pts:
            s.circle(X(c), Y(p), 4.5, col)
        s.text(X(at[0]), Y(at[1]), lab, color=col, weight='700')
    s.save('se-burndown.svg', OUT)


if __name__ == '__main__':
    check()
    draw13(), draw14(), draw15()
    print('Systems engineering 13-15: every number checked, pictures drawn')
