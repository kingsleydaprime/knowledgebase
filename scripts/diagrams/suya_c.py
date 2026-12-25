"""Draw the pictures for the C build of the Suya language (practicals/dynamically-typed-programming-language-in-c).

    python3 scripts/diagrams/suya_c.py      # run from the vault root; needs gcc and make

Output: practicals/images/suya-c-*.svg. The lessons also reuse the pictures from suya_language.py. Each fact in a
picture is asserted against the lessons' own labs first: tokens, sizes, trees, what gets freed. The two memory
figures were measured on 2026-12-24 (GCC 16.2, Linux, -O2) with /usr/bin/time on busy.suya.
"""
import glob
import os
import shutil
import subprocess
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from svgkit import ACCENT, FONT, INK, PIX2, TRUE, Svg, save_dot  # noqa: E402

OUT = os.path.join('practicals', 'images')
BLUE, GREEN, YELLOW, RED, GREY = '#dbeafe', '#d1fae5', '#fef3c7', '#fee2e2', '#e5e7eb'
HEAD = (f'bgcolor="white"; pad=0.25; node [fontname="{FONT}", fontsize=14, style="rounded,filled", shape=box, '
        f'color="{INK}", penwidth=1.3]; edge [fontname="{FONT}", fontsize=11, color="{INK}", arrowsize=0.8];')
TMP = tempfile.mkdtemp()


def build(lesson):
    lab, = glob.glob(f'practicals/dynamically-typed-programming-language-in-c/{lesson:02d}-*/labs/c')
    copy = os.path.join(TMP, str(lesson))
    if not os.path.exists(copy):
        shutil.copytree(lab, copy)
        subprocess.run(['make', '-s', 'suya'], cwd=copy, check=True)
    return copy


def suya(lesson, source, *flags):
    """Run a lesson's own lab on some Suya source and return what it prints."""
    path = os.path.join(TMP, 'program.suya')
    with open(path, 'w') as f:
        f.write(source)
    done = subprocess.run([os.path.join(build(lesson), 'suya'), *flags, path], capture_output=True, text=True, check=True)
    return (done.stdout + done.stderr).strip()


def c_prints(lesson, code):
    """Compile a few lines of C against a lesson's headers and return what they print."""
    path = os.path.join(TMP, 'sizes')
    subprocess.run(['gcc', '-std=c17', '-I', build(lesson), '-x', 'c', '-', '-o', path], check=True, text=True,
                   input=f'#include <stddef.h>\n#include <stdio.h>\n#include "tree.h"\n#if __has_include("value.h")\n#include "value.h"\n#endif\nint main(void) {{ {code} }}')
    return subprocess.run([path], capture_output=True, text=True, check=True).stdout.split()


def arrow(s, x1, y1, x2, y2, colour=INK):
    """A straight arrow, for vertical or horizontal lines."""
    s.line(x1, y1, x2, y2, colour, 1.8)
    if x1 == x2:
        d = 6 if y2 < y1 else -6
        s.path(f'M {x2 - 5} {y2 + d} L {x2} {y2} L {x2 + 5} {y2 + d}', colour, 1.8)
    else:
        d = 6 if x2 < x1 else -6
        s.path(f'M {x2 + d} {y2 - 5} L {x2} {y2} L {x2 + d} {y2 + 5}', colour, 1.8)


def slices():
    source = 'let price = 1500;'
    words = [line.split() for line in suya(1, source).splitlines()]
    assert [w[3] for w in words if len(w) > 3] == ['let', 'price', '=', '1500', ';']
    s = Svg(640, 170, 'The source let price = 1500 in boxes, with one token pointing at price, length 5, and one at 1500, length 4')
    for i, c in enumerate(source):
        inside = 4 <= i < 9 or 12 <= i < 16
        s.rect(12 + i * 36, 24, 34, 38, PIX2 if inside else GREY, INK)
        s.text(29 + i * 36, 49, c, 17, weight='bold')
    for word in ('price', '1500'):
        at = source.index(word)
        x = 12 + at * 36
        arrow(s, x + 17, 108, x + 17, 66, ACCENT)
        s.rect(x, 110, 150, 42, GREEN, INK)
        s.text(x + 75, 127, 'start: this address', 12)
        s.text(x + 75, 144, f'length: {len(word)}', 12, weight='bold')
    s.save('suya-c-slice.svg', OUT)


def union():
    assert c_prints(2, 'printf("%zu %zu %zu", sizeof(Node), offsetof(Node, as), sizeof(Slice));') == ['40', '16', '16']
    s = Svg(620, 236, 'Three nodes of the same size. Each starts with kind, line and next, and the rest is shared by number, name or binary')
    s.text(204, 20, 'every node has these', 12)
    s.text(468, 20, 'the union: one place, many uses', 12)
    rows = (('NUMBER', [('2.5', 110)]), ('NAME', [('start', 110), ('length', 80)]), ('BINARY', [('op', 80), ('left', 110), ('right', 110)]))
    for i, (kind, parts) in enumerate(rows):
        y = 34 + i * 66
        for x, w, label, fill in ((14, 170, f'kind = {kind}', YELLOW), (184, 60, 'line', GREY), (244, 64, 'next', GREY)):
            s.rect(x, y, w, 44, fill, INK)
            s.text(x + w / 2, y + 27, label, 13, weight='bold' if fill == YELLOW else 'normal')
        x = 308
        for label, w in parts:
            s.rect(x, y, w, 44, GREEN, INK)
            s.text(x + w / 2, y + 27, label, 13)
            x += w
        if x < 608:
            s.rect(x, y, 608 - x, 44, '#ffffff', INK)
            s.text((x + 608) / 2, y + 27, 'not used', 12, '#6b7280')
    s.save('suya-c-union.svg', OUT)


def lists():
    assert suya(2, '{ let a = 1; print a; }') == '(block (let a 1) (print a))'
    save_dot(f'''digraph {{ rankdir=LR; ranksep=0.7; {HEAD}
b [label="block", fillcolor="{BLUE}"]; l [label="let a = 1;", fillcolor="{GREEN}"]; p [label="print a;", fillcolor="{GREEN}"];
n [label="NULL", shape=plaintext, style=""]; b -> l [label="child"]; l -> p [label="next"]; p -> n [label="next"]; }}''',
             'suya-c-list.svg', 'A block points to its first statement, let, whose next is print, whose next is NULL', OUT)


def values():
    assert c_prints(3, 'printf("%zu %zu", sizeof(Value), offsetof(Value, as));') == ['16', '8']
    joined = suya(3, 'print "₦" + 3000;')
    assert joined == '₦3000' and len(joined.encode()) == 7
    s = Svg(600, 170, 'A number value holds 3000 in place. A text value holds an address, and the text lives elsewhere with its length and a 0 at the end')
    for y, kind, inside in ((20, 'NUMBER', '3000'), (100, 'TEXT', 'address')):
        s.rect(16, y, 140, 46, YELLOW, INK)
        s.text(86, y + 28, f'kind = {kind}', 13, weight='bold')
        s.rect(156, y, 100, 46, GREEN, INK)
        s.text(206, y + 28, inside, 13)
    s.text(270, 48, 'the value is right here', 12, anchor='start')
    arrow(s, 256, 123, 326, 123, ACCENT)
    s.rect(330, 100, 96, 46, GREY, INK)
    s.text(378, 128, 'length = 7', 13)
    s.rect(426, 100, 110, 46, BLUE, INK)
    s.text(481, 128, '₦3000', 14, weight='bold')
    s.rect(536, 100, 34, 46, GREY, INK)
    s.text(553, 128, '0', 14)
    s.text(450, 164, 'asked for with malloc', 12)
    s.save('suya-c-value.svg', OUT)


def dangling():
    save_dot(f'''digraph {{ rankdir=LR; ranksep=1.0; {HEAD}
up [label="a: function up", fillcolor="{GREEN}"];
old [label="the memory of make's scope\\n\\nfreed when make ended,\\nthen given to the next scope", fillcolor="{RED}", color="{TRUE}"];
up -> old [label="home"]; old -> old [label="parent", color="{TRUE}", fontcolor="{TRUE}"]; }}''', 'suya-c-dangling.svg',
             'The function up still points to the freed scope of make, and the next scope got the same memory, so its parent is itself', OUT)


def reach():
    # Three rounds of the red pair: every object is freed, although each pair points to itself.
    report = suya(5, 'let i = 0; while i < 30000 { fn f() {} i = i + 1; }', '--memory')
    assert report.startswith('60001 objects made, 60001 freed, 6 collections'), report
    save_dot(f'''digraph {{ rankdir=LR; ranksep=0.8; nodesep=0.45; {HEAD}
root [label="root", shape=ellipse, fillcolor="{BLUE}"];
out [label="outermost scope", fillcolor="{GREEN}"]; f [label="function add", fillcolor="{GREEN}"];
home [label="its home scope", fillcolor="{GREEN}"]; t [label="text: Table 1", fillcolor="{GREEN}"];
s [label="a finished block's scope", fillcolor="{RED}"]; g [label="function f", fillcolor="{RED}"];
root -> out -> f -> home -> t; home -> out [constraint=false]; s -> g [label="holds"]; g -> s [label="home"]; }}''', 'suya-c-reach.svg',
             'The root reaches four objects in green. A scope and a function in red point only to each other and are not reached', OUT)


def sweep():
    s = Svg(620, 220, 'A list of five objects, three of them marked. After the sweep only the three are left')
    marked = [True, False, True, False, True]
    s.text(16, 22, 'before: a tick means marked', 13, anchor='start', weight='bold')
    for i, m in enumerate(marked):
        x = 16 + i * 122
        s.rect(x, 34, 86, 46, GREEN if m else RED, INK)
        s.text(x + 43, 63, f'{"ABCDE"[i]} {"✓" if m else ""}', 16, weight='bold')
        if i < 4:
            arrow(s, x + 86, 57, x + 120, 57)
    s.text(16, 126, 'after: the marks are wiped off too', 13, anchor='start', weight='bold')
    left = [i for i, m in enumerate(marked) if m]
    for i in left:
        x = 16 + i * 122
        s.rect(x, 138, 86, 46, GREY, INK)
        s.text(x + 43, 167, 'ABCDE'[i], 16, weight='bold')
        if i != left[-1]:
            arrow(s, x + 86, 161, x + 242, 161)
    s.save('suya-c-sweep.svg', OUT)


def memory():
    s = Svg(600, 130, 'Memory used by busy.suya: 95,780 KB without a collector and 2,660 KB with one')
    for i, (label, kb, fill) in enumerate((('no collector', 95780, RED), ('with a collector', 2660, GREEN))):
        y = 20 + i * 50
        w = kb / 95780 * 360
        s.text(126, y + 23, label, 13, anchor='end', weight='bold')
        s.rect(138, y, w, 34, fill, INK)
        s.text(148 + w, y + 23, f'{kb:,} KB', 13, anchor='start')
    s.save('suya-c-memory.svg', OUT)


def lost():
    program = 'fn n() { let i = 0; while i < 10000 { let plate = "plate"; i = i + 1; } return i; } print "plates: " + n();'
    assert suya(6, program) == 'plates: 10000'
    save_dot(f'''digraph {{ rankdir=LR; ranksep=0.9; nodesep=0.5; {HEAD}
root [label="roots", shape=ellipse, fillcolor="{BLUE}"]; s [label="the scopes in use", fillcolor="{GREEN}"];
c [label="left, a variable in C", fillcolor="{YELLOW}", style="rounded,filled,dashed"]; t [label="text: plates:", fillcolor="{RED}", color="{TRUE}"];
root -> s; c -> t [label="the collector can't see this", style=dashed]; }}''', 'suya-c-lost.svg',
             'The roots reach the scopes in use. The variable left in C points to the text, but the collector cannot see that arrow', OUT)


for draw in (slices, union, lists, values, dangling, reach, sweep, memory, lost):
    draw()
# numbers the quizzes and lessons quote
assert suya(3, 'let n = 1; { let n = 3; } print n;') == '1'
assert suya(3, 'print 0.1 + 0.2;') == '0.30000000000000004' and suya(3, 'print 1 / 2;') == '0.5'
assert suya(2, '8 * 2 - 5;') == '(- (* 8 2) 5)'
assert suya(4, 'fn make() { let n = 0; fn up() { n = n + 1; return n; } return up; } let a = make(); let b = make(); a(); b(); print a();') == '2'
shutil.rmtree(TMP)
