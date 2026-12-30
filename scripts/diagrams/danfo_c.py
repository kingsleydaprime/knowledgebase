"""Draw the pictures for the shell built in C (practicals/your-own-shell-in-c).

    python3 scripts/diagrams/danfo_c.py      # run from the vault root; needs gcc, make and graphviz

Output: practicals/images/danfo-*.svg. The facts in the pictures are asserted against the lessons' own labs first.
"""
import glob
import os
import shutil
import subprocess
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from svgkit import ACCENT, FONT, INK, Svg, save_dot  # noqa: E402

OUT = os.path.join('practicals', 'images')
BLUE, GREEN, YELLOW, RED, GREY = '#dbeafe', '#d1fae5', '#fef3c7', '#fee2e2', '#e5e7eb'
HEAD = (f'bgcolor="white"; pad=0.25; node [fontname="{FONT}", fontsize=14, style="rounded,filled", shape=box, '
        f'color="{INK}", penwidth=1.3]; edge [fontname="{FONT}", fontsize=12, color="{INK}", arrowsize=0.8];')
TMP = tempfile.mkdtemp()


def danfo(lesson, lines):
    """Give lines to a lesson's own lab and return what it prints."""
    copy = os.path.join(TMP, str(lesson))
    if not os.path.exists(copy):
        lab, = glob.glob(f'practicals/your-own-shell-in-c/{lesson:02d}-*/labs/c')
        shutil.copytree(lab, copy)
        subprocess.run(['make', '-s', 'danfo'], cwd=copy, check=True)
    done = subprocess.run([os.path.join(copy, 'danfo')], input=lines, capture_output=True, text=True, cwd='/tmp')
    return (done.stdout + done.stderr).strip()


def dot(name, title, body, extra='rankdir=LR; ranksep=0.7;'):
    save_dot(f'digraph {{ {extra} {HEAD}\n{body} }}', f'danfo-{name}.svg', title, OUT)


def loop():
    dot('loop', 'A circle: show the prompt, read a line, cut it into words, run it, and back to the prompt', f'''
p [label="show the prompt", fillcolor="{YELLOW}"]; r [label="read a line", fillcolor="{BLUE}"];
w [label="cut it into words", fillcolor="{BLUE}"]; x [label="run it", fillcolor="{GREEN}"];
e [label="the end", fillcolor="{GREY}"]; p -> r -> w -> x; x -> p [label="again"]; r -> e [label="no more lines"];''')


def words():
    items = ['ls', '-l', 'my notes']
    assert danfo(1, 'ls -l "my notes"\n') == ''.join(f'[{i}]' for i in items)
    s = Svg(560, 150, 'items points at four boxes. The first three hold ls, -l and my notes, and the last holds NULL. count is 3')
    s.rect(14, 50, 110, 44, YELLOW, INK)
    s.text(69, 77, 'items', 14, weight='bold')
    s.line(124, 72, 160, 72, ACCENT, 2)
    s.path('M 153 66 L 161 72 L 153 78', ACCENT, 2)
    for i, item in enumerate(items + ['NULL']):
        s.rect(164 + i * 95, 50, 95, 44, GREY if item == 'NULL' else GREEN, INK)
        s.text(211 + i * 95, 77, item, 14, weight='bold')
        s.text(211 + i * 95, 40, str(i), 12, '#6b7280')
    s.text(306, 122, 'count = 3', 13)
    s.text(496, 122, 'the end mark', 13)
    s.save('danfo-words.svg', OUT)


def fork():
    assert danfo(2, 'echo jollof\n') == 'jollof'
    dot('fork', 'danfo calls fork and becomes two. The child calls execvp and becomes echo, then finishes. The parent calls waitpid and gets the exit status', f'''
a [label="danfo", fillcolor="{BLUE}"]; b [label="danfo (parent)\\nchild = 4213", fillcolor="{BLUE}"];
c [label="danfo (child)\\nchild = 0", fillcolor="{YELLOW}"]; d [label="echo\\nin the same process", fillcolor="{GREEN}"];
w [label="danfo\\nready for the next line", fillcolor="{BLUE}"];
a -> b [label="fork"]; a -> c [label="fork"]; c -> d [label="execvp"]; d -> w [label="exit status"]; b -> w [label="waitpid"];''')


def folder():
    assert danfo(2, 'cd /usr\npwd\n').endswith('/tmp')
    assert danfo(3, 'cd /usr\npwd\n') == '/usr'
    s = Svg(620, 214, 'Left: a child changes its own folder to usr and ends, and danfo is still in tmp. Right: danfo changes its own folder, and is in usr')
    for x, title, rows in ((14, 'cd as a program', [('danfo: /tmp', BLUE), ('child: /tmp, then /usr', YELLOW), ('danfo: still /tmp', RED)]),
                           (324, 'cd inside danfo', [('danfo: /tmp', BLUE), ('danfo calls chdir', YELLOW), ('danfo: /usr', GREEN)])):
        s.text(x + 140, 22, title, 14, weight='bold')
        for i, (label, fill) in enumerate(rows):
            y = 36 + i * 60
            s.rect(x + 30, y, 220, 40, fill, INK)
            s.text(x + 140, y + 25, label, 13)
            if i:
                s.line(x + 140, y - 20, x + 140, y - 2, INK, 1.8)
                s.path(f'M {x + 135} {y - 8} L {x + 140} {y - 2} L {x + 145} {y - 8}', INK, 1.8)
    s.save('danfo-folder.svg', OUT)


def plugs():
    assert danfo(4, 'ls /nowhere > /dev/null\n').startswith('ls: ')  # errors don't follow 1
    s = Svg(620, 196, 'Before: numbers 0, 1 and 2 all go to the terminal. After dup2: 0 and 2 go to the terminal, and 1 goes to menu.txt')
    for x, title in ((14, 'before'), (324, 'after dup2(file, 1)')):
        s.text(x + 140, 22, title, 14, weight='bold')
        for i, name in enumerate(('0 input', '1 output', '2 errors')):
            y = 38 + i * 50
            to_file = x > 100 and i == 1
            s.rect(x, y, 100, 36, YELLOW if to_file else GREY, INK)
            s.text(x + 50, y + 23, name, 13)
            s.line(x + 100, y + 18, x + 166, y + 18, ACCENT if to_file else INK, 1.8)
            s.path(f'M {x + 160} {y + 13} L {x + 166} {y + 18} L {x + 160} {y + 23}', ACCENT if to_file else INK, 1.8)
            s.rect(x + 168, y, 108, 36, GREEN if to_file else BLUE, INK)
            s.text(x + 222, y + 23, 'menu.txt' if to_file else 'terminal', 13)
    s.save('danfo-plugs.svg', OUT)


def pipes():
    assert danfo(5, 'echo jollof | tr a-z A-Z\n') == 'JOLLOF'
    dot('pipe', 'echo writes jollof into ends 1 of the pipe, and tr reads it from ends 0 and writes JOLLOF to the terminal', f'''
e [label="echo jollof", fillcolor="{BLUE}"]; p [label="the pipe\\n(kept by the kernel)", fillcolor="{YELLOW}"];
t [label="tr a-z A-Z", fillcolor="{BLUE}"]; o [label="terminal", fillcolor="{GREEN}"];
e -> p [label="ends[1]"]; p -> t [label="ends[0]"]; t -> o [label="JOLLOF"];''', 'rankdir=LR; ranksep=0.9;')


def ends():
    s = Svg(600, 176, 'Two holders of the writing end: echo and danfo. tr sees the end of its input only when both have closed it')
    s.text(300, 22, 'who still holds the writing end?', 14, weight='bold')
    for i, (who, how) in enumerate((('echo', 'closes it when it ends'), ('danfo', 'must close it by hand'))):
        x = 20 + i * 292
        s.rect(x, 38, 268, 62, (GREEN, YELLOW)[i], INK)
        s.text(x + 134, 64, who, 14, weight='bold')
        s.text(x + 134, 86, how, 12)
        s.line(x + 134, 100, x + 134, 124, INK, 1.8)
    s.rect(20, 126, 560, 38, BLUE, INK)
    s.text(300, 150, 'both closed: tr sees the end, and finishes', 13)
    s.save('danfo-ends.svg', OUT)


def ctrl_c():
    dot('ctrl-c', 'Ctrl-C goes to the terminal, which sends SIGINT to danfo, which ignores it, and to sleep 60, which ends', f'''
k [label="Ctrl-C", fillcolor="{YELLOW}"]; t [label="the terminal", fillcolor="{GREY}"];
d [label="danfo\\nignores it", fillcolor="{BLUE}"]; s [label="sleep 60\\nends", fillcolor="{RED}"];
k -> t; t -> d [label="SIGINT"]; t -> s [label="SIGINT"];''')


def groups():
    dot('groups', 'Three process groups: danfo alone, sleep 60 in the background, and yes with head in the foreground. The keyboard is joined only to the foreground group', f'''
subgraph cluster_a {{ label="danfo's group"; fontname="{FONT}"; style=rounded; d [label="danfo", fillcolor="{BLUE}"]; }}
subgraph cluster_b {{ label="job 1, background"; fontname="{FONT}"; style=rounded; s [label="sleep 60", fillcolor="{GREY}"]; }}
subgraph cluster_c {{ label="the foreground group"; fontname="{FONT}"; style=rounded; y [label="cat", fillcolor="{GREEN}"]; h [label="sort", fillcolor="{GREEN}"]; }}
k [label="keyboard: typing,\\nCtrl-C, Ctrl-Z", fillcolor="{YELLOW}"]; k -> y [lhead=cluster_c]; y -> h [label="|"];
d -> s [style=invis]; ''', 'rankdir=LR; compound=true; ranksep=0.7;')


def states():
    dot('states', 'A job moves between foreground, background and stopped. Ctrl-Z stops it, bg and fg carry it on, and it ends from the foreground or the background', f'''
f [label="foreground", fillcolor="{GREEN}"]; b [label="background", fillcolor="{BLUE}"];
s [label="stopped", fillcolor="{YELLOW}"]; e [label="finished", fillcolor="{GREY}"];
f -> s [label="Ctrl-Z"]; s -> f [label="fg"]; s -> b [label="bg"]; b -> f [label="fg"]; f -> e; b -> e;''', 'rankdir=LR; ranksep=1.0; nodesep=0.6;')


for draw in (loop, words, fork, folder, plugs, pipes, ends, ctrl_c, groups, states):
    draw()
shutil.rmtree(TMP)
