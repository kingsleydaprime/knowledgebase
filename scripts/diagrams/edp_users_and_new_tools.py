"""Draw and check the pictures for the engineering design lessons the SSG 532 papers asked for:
43 User-Centred Design (ucd-*), 44 Emerging Technologies in Design (et-*), the bad list of
requirements in 06 (req-tank) and the TRIZ contradiction in 08 (triz-*).

    python3 scripts/diagrams/edp_users_and_new_tools.py      # run from the vault root

Every number in those lessons is worked out here with asserts before anything is drawn, and the
tables are read out of the lessons, so a picture can't disagree with its table.
Output: engineering-design-and-prototyping/images/*.svg.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from svgkit import INK, GRID, PIX, FONT, Svg, save_dot  # noqa: E402

SUBJECT = 'engineering-design-and-prototyping'
OUT = os.path.join(SUBJECT, 'images')
ORANGE, GREEN, RED, GREY = '#f59e0b', '#059669', '#dc2626', '#6b7280'


def rows(lesson, header):
    """Body rows of the lesson table whose header line starts with `header`."""
    lines = open(os.path.join(SUBJECT, lesson + '.md'), encoding='utf-8').read().splitlines()
    i = next(k for k, line in enumerate(lines) if line.strip().startswith(header)) + 2
    out = []
    while lines[i].strip().startswith('|'):
        out.append([c.strip() for c in lines[i].strip().strip('|').split('|')])
        i += 1
    return out


ROUNDS = [tuple(int(w) for w in r[2].split(' of ')) for r in rows('43-user-centred-design', '| Round |')]
BRACKETS = {r[0]: (int(r[1]), int(r[2]), r[3]) for r in rows('44-emerging-technologies-in-design', '| Bracket |')}
BLENDERS = [(r[0], int(r[1]), int(r[2]), r[3]) for r in rows('08-concept-generation-1', '| Design | Time')]


def check():
    # 43: rounds, the pupils who failed, the costs, the quiz
    assert ROUNDS == [(8, 20), (14, 20), (19, 20)]
    assert [n - k for k, n in ROUNDS] == [7 + 3 + 2, 4 + 2, 1]
    assert [round(k / n * 100) for k, n in ROUNDS] == [40, 70, 95] and 18 / 20 == 0.9
    assert 3 * 5000 == 15000 and 50 * 8000 == 400000 and 15 / 25 * 100 == 60
    # 44: potholes, the stress limit, the choice, the saving, the quiz
    limit = 240 / 2
    assert 24 / 30 * 100 == 80 and limit == 120
    ok = [k for k, (_, s, _) in BRACKETS.items() if s <= limit]
    assert ok == [k for k, b in BRACKETS.items() if b[2] == 'Yes'] == ['P', 'Q', 'S']
    assert min(ok, key=lambda k: BRACKETS[k][0]) == 'Q' and min(BRACKETS, key=lambda k: BRACKETS[k][0]) == 'R'
    assert round((600 - 310) / 600, 4) == 0.4833
    pedals = {1: (260, 80), 2: (190, 125), 3: (215, 98), 4: (240, 90)}
    assert min((k for k in pedals if pedals[k][1] <= 100), key=lambda k: pedals[k][0]) == 3
    assert math.isclose((80 - 52) / 80 * 100, 35)
    # 06: the tank
    assert 60 * 0.25 * 4 == 60 > 40 and math.isclose(0.06 / (0.5 * 0.5), 0.24) and 3 * 12 == 36
    # 08: the blenders
    assert [b[1:3] for b in BLENDERS] == [(40, 88), (75, 78), (40, 76)]
    assert [t <= 45 and n <= 80 for _, t, n, _ in BLENDERS] == [b[3] == 'Yes' for b in BLENDERS] == [False, False, True]


def arrow(s, x1, y1, x2, y2, color=INK, width=1.5, head=8):
    s.line(x1, y1, x2, y2, color, width)
    a = math.atan2(y2 - y1, x2 - x1)
    p = [(x2 - head * math.cos(a + k), y2 - head * math.sin(a + k)) for k in (0.45, -0.45)]
    s.path(f'M {x2:.1f} {y2:.1f} L {p[0][0]:.1f} {p[0][1]:.1f} L {p[1][0]:.1f} {p[1][1]:.1f} Z', color, 1, fill=color)


def dot(name, title, body, rankdir='TB'):
    save_dot(f'digraph {{ bgcolor="white"; pad=0.25; rankdir={rankdir}; nodesep=0.6; ranksep=0.5;\n'
             f'node [fontname="{FONT}", fontsize=14, shape=box, style="rounded,filled", color="{INK}", fillcolor="#dbeafe"];\n'
             f'edge [fontname="{FONT}", fontsize=12, color="{INK}"];\n{body}\n}}', name, title, OUT)


# ---------- lesson 43 ----------

def ucd_loop():
    dot('ucd-loop.svg', 'Four steps, understand, say what they need, make, try, with an arrow back when it is not good enough '
        'and one on to finishing the design when it is',
        'a [label="1. Understand the users\\nand where they use it"]; b [label="2. Say what they need"];\n'
        'c [label="3. Make something\\nthey can try"]; d [label="4. Let them try it,\\nand watch"];\n'
        'e [label="Finish the design", fillcolor="#d1fae5"];\n'
        f'a->b->c->d; d->e [label="  good enough"]; '
        f'd->a [label="  not yet: go back", color="{ORANGE}", constraint=false];')


def station():
    s = Svg(560, 320, 'A 108 cm child beside a tap 90 cm high in round 1, and beside a tap 60 cm high with a lever and bright '
                      'soap in round 3')
    base, k = 270, 1.9

    def one(x, tap, title, color, last):
        s.text(x + 115, 28, title, size=15, weight='bold')
        s.line(x, base, x + 230, base, INK, 2)
        # child, 108 cm: the shoulder is at about 86 cm
        head, shoulder, hip = 9, 86, 48
        cx = x + 60
        s.circle(cx, base - (108 - head) * k, head * k, '#fde68a', INK)
        s.line(cx, base - 90 * k, cx, base - hip * k, INK, 4)
        for d in (-11, 11):
            s.line(cx, base - hip * k, cx + d, base, INK, 4)
        # the arm goes towards the tap
        s.line(cx, base - shoulder * k, cx + 58, base - (min(tap, 78) - 2) * k, INK, 4)
        # the station
        px = x + 175
        s.rect(px, base - (tap + 14) * k, 36, (tap + 14) * k, '#e5e7eb', INK)
        s.rect(px - 30, base - tap * k, 30, 9, GREY, INK)
        s.rect(px - 30, base - tap * k + 9, 8, 9, GREY, INK)
        if last:
            s.line(px - 14, base - tap * k, px - 26, base - (tap + 9) * k, RED, 5)
            s.rect(px - 5, base - (tap - 10) * k, 16, 22, ORANGE, INK)
            s.text(px + 18, base - (tap + 34) * k, 'lever', size=12, color=RED)
            s.text(px + 18, base - (tap + 24) * k, 'and soap', size=12, color='#b45309')
        else:
            s.rect(px + 8, base - (tap + 14) * k - 9, 20, 9, ORANGE, INK)
            s.text(px + 18, base - (tap + 14) * k - 17, 'soap on top', size=12, color='#b45309')
        s.text(x + 115, base + 22, f'tap at {tap} cm', size=14, weight='bold', color=color)
        s.text(cx, base + 40, 'child: 108 cm', size=12, color=GREY)

    one(25, 90, 'Round 1', RED, False)
    one(305, 60, 'Round 3', GREEN, True)
    s.save('ucd-station.svg', OUT)


def rounds():
    s = Svg(560, 330, 'Success rates of 40%, 70% and 95% in three rounds, with a dashed line at 90%')
    x0, base, k = 60, 270, 2.3
    for v in range(0, 101, 20):
        s.line(x0, base - v * k, 530, base - v * k, GRID, 1)
        s.text(x0 - 8, base - v * k + 4, f'{v}%', size=12, anchor='end')
    for i, (a, n) in enumerate(ROUNDS):
        v, x = a / n * 100, 95 + i * 125
        s.rect(x, base - v * k, 80, v * k, GREEN if v >= 90 else PIX, INK)
        s.text(x + 40, base - v * k + 45, f'{v:.0f}%', size=15, color='#ffffff', weight='bold')
        s.text(x + 40, base + 20, f'Round {i + 1}', size=13)
        s.text(x + 40, base + 37, f'{a} of {n} pupils', size=12, color=GREY)
    s.line(x0, base - 90 * k, 530, base - 90 * k, RED, 2, '6 4')
    s.text(528, base - 90 * k + 18, 'needed: 90%', size=13, color=RED, anchor='end', weight='bold')
    s.save('ucd-rounds.svg', OUT)


# ---------- lesson 44 ----------

def brackets():
    s = Svg(560, 330, 'Predicted stress of brackets P 95, Q 118, R 160 and S 105 MPa, with the limit at 120 MPa')
    x0, base, k = 60, 265, 1.3
    for v in range(0, 161, 40):
        s.line(x0, base - v * k, 530, base - v * k, GRID, 1)
        s.text(x0 - 8, base - v * k + 4, v, size=12, anchor='end')
    for i, (name, (mass, stress, _)) in enumerate(BRACKETS.items()):
        x = 80 + i * 112
        color = RED if stress > 120 else GREEN if name == 'Q' else PIX
        s.rect(x, base - stress * k, 76, stress * k, color, INK)
        s.text(x + 38, base - stress * k + 40, f'{stress} MPa', size=14, color='#ffffff', weight='bold')
        s.text(x + 38, base + 20, f'{name}: {mass} g', size=14, weight='bold')
        note = 'too much stress' if stress > 120 else 'lightest that passes' if name == 'Q' else 'passes'
        s.text(x + 38, base + 38, note, size=11, color=color)
    s.line(x0, base - 120 * k, 530, base - 120 * k, INK, 2, '6 4')
    s.text(x0 + 4, base - 120 * k - 8, 'limit: 120 MPa', size=13, anchor='start', weight='bold')
    s.text(295, 322, 'mass of each bracket, and its predicted stress in a bump', size=12, color=GREY)
    s.save('et-brackets.svg', OUT)


def tools_loop():
    dot('et-loop.svg', 'Big data, then AI, then the engineer and a 3D printer, then a test on motorcycles, which sends new data '
        'back to the start',
        'a [label="Big data\\nshows what goes wrong"]; b [label="AI\\nsuggests designs"];\n'
        'c [label="The engineer chooses,\\nand 3D printing makes it", fillcolor="#fef3c7"]; d [label="Test\\non real motorcycles", fillcolor="#d1fae5"];\n'
        f'a->b->c->d; d->a [label="  new data", color="{ORANGE}", constraint=false];')


# ---------- lesson 06 ----------

def tank():
    s = Svg(560, 300, 'Water needed is 60 litres; a 40 litre tank runs dry, a 60 litre tank is enough and its water stands 0.24 m '
                      'high on a 0.5 m wide floor space')
    base, k, w = 215, 2.4, 120                 # 2.4 px per litre; same floor space, so height goes with litres
    for x, litres, title, note, color in ((40, 60, 'Needed in 4 hours', '60 people × 0.25 × 4', PIX),
                                          (220, 40, 'Tank in the first list', 'runs dry', RED),
                                          (400, 60, 'Tank after the check', 'enough', GREEN)):
        s.rect(x, base - litres * k, w, litres * k, '#bfdbfe', color, 3)
        s.text(x + w / 2, base - litres * k / 2 + 6, f'{litres} litres', size=17, weight='bold')
        s.text(x + w / 2, 40, title, size=13, weight='bold')
        s.text(x + w / 2, base + 62, note, size=13, color=color, weight='bold')
        arrow(s, x + w / 2, base + 16, x + w, base + 16, GREY, 1.2, 7)
        arrow(s, x + w / 2, base + 16, x, base + 16, GREY, 1.2, 7)
        s.text(x + w / 2, base + 36, '0.5 m', size=12)
    top, x = base - 60 * k, 532
    arrow(s, x, base - 30 * k, x, top, GREY, 1.2, 7)
    arrow(s, x, base - 30 * k, x, base, GREY, 1.2, 7)
    s.add(f'<text x="548" y="{base - 30 * k}" font-size="12" fill="{INK}" text-anchor="middle" '
          f'font-family="system-ui, sans-serif" transform="rotate(-90 548 {base - 30 * k})">0.24 m</text>')
    s.save('req-tank.svg', OUT)


# ---------- lesson 08 ----------

def triz_steps():
    dot('triz-steps.svg', 'Your problem, a general problem, general answers, your answer, joined in that order',
        'a [label="Your problem\\na loud blender"]; b [label="General problem\\npower against harmful noise", fillcolor="#fef3c7"];\n'
        'c [label="General answers\\nTRIZ principles", fillcolor="#fef3c7"]; '
        'd [label="Your answer\\na cover and rubber feet", fillcolor="#d1fae5"];\n'
        '{rank=same; b; c;} {rank=same; a; d;}\n'
        'b->a [dir=back, label="  1 and 2"]; b->c [label="3"]; c->d [label="  4"]; a->d [style=invis];')


def blender():
    W, H, x0, y0, w, h = 560, 380, 70, 25, 460, 290
    s = Svg(W, H, 'Old blender 40 s and 88 decibels, slower motor 75 s and 78 decibels, cover and rubber feet 40 s and 76 '
                  'decibels; only the last is inside the box of 45 s and 80 decibels')

    def P(t, n):
        return x0 + (t - 20) / 70 * w, y0 + h - (n - 70) / 24 * h
    left, top = P(20, 80)
    right, bottom = P(45, 70)
    s.rect(left, top, right - left, bottom - top, '#d1fae5', GREEN, 1.5)
    s.text(left + 8, bottom - 10, 'fast and quiet', size=13, color=GREEN, anchor='start', weight='bold')
    for t in range(20, 91, 10):
        s.text(P(t, 70)[0], y0 + h + 18, t, size=12)
    for n in range(70, 95, 5):
        s.text(x0 - 8, P(20, n)[1] + 4, n, size=12, anchor='end')
    s.line(x0, y0, x0, y0 + h)
    s.line(x0, y0 + h, x0 + w, y0 + h)
    pts = [P(t, n) for _, t, n, _ in BLENDERS]
    s.line(*pts[0], *pts[1], GREY, 2, '6 4')
    s.text((pts[0][0] + pts[1][0]) / 2 + 12, (pts[0][1] + pts[1][1]) / 2 - 8, 'compromise', size=13, color=GREY, anchor='start')
    arrow(s, pts[0][0], pts[0][1] + 10, pts[2][0], pts[2][1] - 11, GREEN, 2.5)
    s.text(pts[0][0] - 10, (pts[0][1] + top) / 2, 'TRIZ', size=14, color=GREEN, anchor='end', weight='bold')
    for (x, y), color, label, dy in zip(pts, (RED, ORANGE, GREEN), ('old blender', 'slower motor', 'cover and feet'), (-14, 26, 24)):
        s.circle(x, y, 8, color, INK)
        s.text(x - (18 if label == 'cover and feet' else 0), y + dy, label, size=13, weight='bold')
    s.text(x0 + w / 2, H - 16, 'time for one cup of pepper (seconds)', size=13)
    s.add(f'<text x="22" y="{y0 + h / 2}" font-size="13" fill="{INK}" text-anchor="middle" '
          f'font-family="system-ui, sans-serif" transform="rotate(-90 22 {y0 + h / 2})">noise (decibels)</text>')
    s.save('triz-blender.svg', OUT)


if __name__ == '__main__':
    check()
    for draw in (ucd_loop, station, rounds, brackets, tools_loop, tank, triz_steps, blender):
        draw()
    print('all checks passed')
