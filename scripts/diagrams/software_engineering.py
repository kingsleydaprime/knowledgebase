"""Draw the pictures for software-engineering lesson 05 (why companies change languages).

    python3 scripts/diagrams/software_engineering.py      # run from the vault root

Output: software-engineering/images/se-*.svg. Every time in the worked examples is
computed here by the lesson's own formula, new = unchanged + changed / times_faster,
and asserted before the bars are drawn.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from svgkit import ACCENT, GRID, INK, TRUE, Svg, FONT, save_dot  # noqa: E402

OUT = os.path.join('software-engineering', 'images')
WAIT, CODE = '#93c5fd', '#fbbf24'


def new_time(unchanged, changed, times_faster):
    return unchanged + changed / times_faster


def bars(name, title, before, after):
    """before and after are (waiting, code) in milliseconds."""
    s = Svg(640, 190, title)
    scale = 440 / 100
    for y, label, (wait, code) in ((40, 'Before', before), (100, 'After', after)):
        s.text(60, y + 24, label, 14, weight='bold')
        s.rect(110, y, wait * scale, 36, WAIT, INK)
        s.rect(110 + wait * scale, y, code * scale, 36, CODE, INK)
        s.text(110 + (wait + code) * scale + 8, y + 24, f'{wait + code:g} ms', 14, anchor='start', weight='bold')
    s.rect(110, 156, 14, 14, WAIT, INK)
    s.text(130, 168, 'waiting for the database or disk', 12, anchor='start')
    s.rect(350, 156, 14, 14, CODE, INK)
    s.text(370, 168, 'running our own code', 12, anchor='start')
    s.save(f'se-{name}.svg', OUT)


def examples():
    assert new_time(90, 10, 10) == 91
    bars('faster-code-menu', 'The menu request before and after its code is made ten times faster: 90 ms waiting plus 10 ms code '
         'becomes 90 ms waiting plus 1 ms code, so 100 ms becomes 91 ms', (90, 10), (90, 1))
    assert new_time(10, 90, 10) == 19
    bars('faster-code-photo', 'The photo request before and after its code is made ten times faster: 10 ms waiting plus 90 ms code '
         'becomes 10 ms waiting plus 9 ms code, so 100 ms becomes 19 ms', (10, 90), (10, 9))
    assert new_time(10, 90, 10) == 19
    bars('faster-waiting-menu', 'The menu request before and after its waiting is made ten times faster: 90 ms waiting plus 10 ms code '
         'becomes 9 ms waiting plus 10 ms code, so 100 ms becomes 19 ms', (90, 10), (9, 10))
    # the lesson's exercise and quiz numbers
    assert new_time(150, 50, 5) == 160
    assert new_time(20, 60, 6) == 30
    assert round(80 / 30, 4) == 2.6667
    assert new_time(40, 160, 4) == 80


def pauses():
    s = Svg(640, 230, 'A made-up graph of response time: with a garbage collector the line is low with a tall spike every so often, '
            'and without one it stays low all the time')
    for top, label, spikes, colour in ((30, 'With a garbage collector', (190, 340, 490), TRUE), (130, 'Without one', (), ACCENT)):
        base = top + 70
        s.text(60, top + 4, label, 13, anchor='start', weight='bold')
        s.line(60, base, 600, base, GRID)
        d = f'M 60 {base - 12}'
        for x in spikes:
            d += f' L {x - 10} {base - 12} L {x} {base - 56} L {x + 10} {base - 12}'
        s.path(d + f' L 600 {base - 12}', colour, 2.5)
    s.text(330, 222, 'time', 12)
    s.save('se-gc-pauses.svg', OUT)


def one_at_a_time():
    save_dot(f'''digraph {{ bgcolor="white"; pad=0.25; rankdir=LR; nodesep=0.35; ranksep=1.1;
node [fontname="{FONT}", fontsize=13, shape=box, style="rounded,filled", color="{INK}", penwidth=1.3, margin="0.15,0.08"];
edge [fontname="{FONT}", fontsize=11, color="{INK}", fontcolor="#374151"];
u [label="Users", fillcolor="#f3f4f6"]; p [label="Proxy\\nreads the address\\nand picks a service", fillcolor="#e0e7ff"];
n [label="New photo service\\nRust", fillcolor="#d1fae5"]; o [label="Old app, everything else\\nPHP", fillcolor="#dbeafe"];
u -> p; p -> n [label="/photos"]; p -> o [label="all other addresses"];
}}''', 'se-one-service-at-a-time.svg', 'Users send requests to a proxy, which sends the photos address to a new Rust service and every '
             'other address to the old PHP app.', OUT)


examples()
pauses()
one_at_a_time()
