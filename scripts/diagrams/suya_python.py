"""Draw the pictures for the Python build of the Suya language (practicals/dynamically-typed-programming-language-in-python).

    python3 scripts/diagrams/suya_python.py    # run from the vault root (about 5 s)

Output: practicals/images/suya-python-*.svg. The lessons also reuse the pictures from suya_language.py. Each fact in a
picture is asserted against the lessons' own labs first. The times and the memory figures were measured on 2026-12-24
(Python 3.14.11, Linux) with /usr/bin/time on fib(27) and cycle.suya; the other languages' times come from their lessons.
"""
import glob
import os
import subprocess
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from svgkit import ACCENT, FONT, INK, TRUE, Svg, save_dot  # noqa: E402

OUT = os.path.join('practicals', 'images')
BLUE, GREEN, YELLOW, RED, GREY = '#dbeafe', '#d1fae5', '#fef3c7', '#fee2e2', '#e5e7eb'
HEAD = (f'bgcolor="white"; pad=0.25; fontname="{FONT}"; fontsize=13; color="{GREY}"; node [fontname="{FONT}", fontsize=14, style="rounded,filled", shape=box, '
        f'color="{INK}", penwidth=1.3]; edge [fontname="{FONT}", fontsize=11, color="{INK}", arrowsize=0.8];')


def lab(lesson):
    path, = glob.glob(f'practicals/dynamically-typed-programming-language-in-python/{lesson:02d}-*/labs/python')
    return path


def suya(lesson, source, *flags, ok=True):
    """Run one stage on some Suya source and return all it prints."""
    with tempfile.NamedTemporaryFile('w', suffix='.suya') as f:
        f.write(source)
        f.flush()
        done = subprocess.run([sys.executable, os.path.join(lab(lesson), 'suya.py'), *flags, f.name],
                              capture_output=True, text=True, timeout=60)
    assert (done.returncode == 0) == ok, done.stderr
    return (done.stdout + done.stderr).strip()


def python(lesson, code):
    """Run some Python beside a stage's own files."""
    return subprocess.run([sys.executable, '-c', code], cwd=lab(lesson), check=True, capture_output=True, text=True,
                          timeout=60).stdout.strip()


def groups():
    source = 'let price = 1500;'
    found = eval(python(1, f'from lexer import WORD; print([(m.lastgroup, m.group()) for m in WORD.finditer({source!r})])'))
    assert [kind for kind, _ in found] == ['name', 'space', 'name', 'space', 'symbol', 'space', 'number', 'symbol'], found
    fills = {'name': GREEN, 'space': '#ffffff', 'symbol': YELLOW, 'number': BLUE}
    s = Svg(660, 132, 'The source let price = 1500; cut into pieces: name, space, name, space, symbol, space, number, symbol')
    x = 14
    for kind, chars in found:
        w = 37 * len(chars)
        s.rect(x, 22, w - 3, 40, fills[kind], INK)
        for i, c in enumerate(chars):
            s.text(x + 17 + i * 37, 48, c, 17, weight='bold')
        if kind != 'space':
            s.text(x + (w - 3) / 2, 86, kind, 13)
        x += w
    s.text(330, 118, 'the white pieces are spaces. We count their new lines, and throw them away', 12)
    s.save('suya-python-groups.svg', OUT)


def match():
    assert python(2, "from parser import parse; from tree import Binary; p = parse('price * 2;')[0]; print(p.op, p.left.name, p.right.value, Binary.__match_args__)") \
        == "* price 2.0 ('op', 'left', 'right', 'line')"
    s = Svg(640, 236, 'A Binary piece with the fields op, left, right and line. The pattern Binary(op, left, right) gives the first three to three names, and leaves the line')
    s.text(20, 28, 'the piece', 13, anchor='start')
    s.text(20, 206, 'the pattern', 13, anchor='start')
    s.text(72, 82, 'Binary', 16, weight='bold')
    s.text(72, 166, 'case Binary(', 15, weight='bold')
    for i, (field, value) in enumerate((('op', '"*"'), ('left', 'Name price'), ('right', 'Literal 2.0'), ('line', '1'))):
        x = 134 + i * 124
        s.rect(x, 40, 116, 66, GREEN if i < 3 else GREY, INK)
        s.text(x + 58, 62, field, 13, weight='bold')
        s.text(x + 58, 90, value, 14)
        if i < 3:
            s.line(x + 58, 106, x + 58, 142, ACCENT, 1.8)
            s.path(f'M {x + 53} 136 L {x + 58} 142 L {x + 63} 136', ACCENT, 1.8)
            s.text(x + 58, 166, field + (',' if i < 2 else ' ):'), 15, ACCENT, weight='bold')
    s.text(564, 136, 'not asked for', 12)
    s.save('suya-python-match.svg', OUT)


def count():
    assert suya(3, 'let plate = "plate " + 8; plate = "plate " + 9; print plate;') == 'plate 9'
    save_dot(f'''digraph {{ rankdir=LR; ranksep=0.9; nodesep=0.3; {HEAD}
subgraph cluster_1 {{ label="after"; p2 [label="the name plate", fillcolor="{BLUE}"]; n [label="\\"plate 9\\"\\ncount: 1", fillcolor="{GREEN}"]; g [label="\\"plate 8\\"\\ncount: 0, freed", fillcolor="{RED}", color="{TRUE}"]; }}
subgraph cluster_2 {{ label="before"; p [label="the name plate", fillcolor="{BLUE}"]; o [label="\\"plate 8\\"\\ncount: 1", fillcolor="{GREEN}"]; }}
p -> o; p2 -> n; p2 -> g [style=invis]; }}''', 'suya-python-count.svg',
             'Before, the name plate points to the text plate 8, with a count of 1. After, it points to plate 9. The count of plate 8 is 0, so it is freed', OUT)


SUM = 'fn sum(n) { if n == 0 { return 0; } return n + sum(n - 1); } print sum(%d);'


def frames():
    works = ("import sys; from interp import run; from parser import parse\n"
             "try: run(parse(%r)); print('fine')\nexcept RecursionError: print('too deep')")
    assert python(4, works % (SUM % 100)) == '5050\nfine' and python(4, works % (SUM % 200)) == 'too deep'
    trace = ("import interp, sys; from parser import parse\nseen = []\nreal = interp.call\n"
             "def spy(*args):\n    f, names = sys._getframe(1), []\n    while f and f.f_code.co_name != 'spy': names.append(f.f_code.co_name); f = f.f_back\n"
             "    seen.append(names); return real(*args)\n"
             f"interp.call = spy; interp.run(parse({SUM % 3!r})); print(seen[1])")
    assert python(4, trace).splitlines()[-1] == str(['evaluate', 'evaluate', 'execute', 'exec_all', 'call'])
    s = Svg(640, 268, 'One Suya call of sum takes five Python calls: call, exec_all, execute, evaluate for the plus, and evaluate for the next call')
    s.rect(14, 24, 190, 200, BLUE, INK)
    s.text(109, 112, 'one Suya call', 15, weight='bold')
    s.text(109, 138, 'sum(3)', 15)
    rows = (('call', 'makes the new scope'), ('exec_all', 'goes through the statements'), ('execute', 'return ...'), ('evaluate', 'n + ...'), ('evaluate', 'sum(n - 1)'))
    for i, (name, job) in enumerate(rows):
        s.rect(236, 24 + i * 40, 390, 36, YELLOW, INK)
        s.text(252, 47 + i * 40, name, 14, anchor='start', weight='bold')
        s.text(350, 47 + i * 40, job, 14, anchor='start')
    s.text(431, 250, 'five Python calls, and then sum(2) needs five more', 13)
    s.save('suya-python-frames.svg', OUT)


def circle():
    assert suya(5, '{ let a = 1; } { let a = 1; fn f() {} }', '--memory') == 'scopes left at the end: 2, after one more look: 0'
    counts = python(5, 'import gc, sys; gc.disable()\nfrom interp import run; from parser import parse; from scope import Scope; from value import Function\n'
                       "run(parse('{ let a = 1; fn f() {} }'))\n"
                       'f, = [o for o in gc.get_objects() if isinstance(o, Function)]\n'
                       'home = [r for r in gc.get_referrers(f) if isinstance(r, dict) and r.get("f") is f and "a" in r]\n'
                       'print(len(home), f.home.names is home[0], [type(r).__name__ for r in gc.get_referrers(f.home) if isinstance(r, Function)])')
    assert counts == "1 True ['Function']", counts
    save_dot(f'''digraph {{ rankdir=LR; ranksep=0.95; nodesep=0.5; {HEAD}
s [label="the scope\\ncount: 1\\nfrom inside: 1\\nleft: 0", fillcolor="{RED}"]; d [label="its names\\ncount: 1\\nfrom inside: 1\\nleft: 0", fillcolor="{RED}"];
f [label="function f\\ncount: 1\\nfrom inside: 1\\nleft: 0", fillcolor="{RED}"]; s -> d [label="names\\n "]; d -> f [label="f\\n "]; f -> s [label="home\\n "]; }}''',
             'suya-python-circle.svg', 'The scope points to its names, the names point to f, and f points to the scope. Each has a count of 1, and that 1 comes from inside the circle, so 0 are left', OUT)


def bars(name, alt, rows, unit, label_x=226, span=270):
    s = Svg(640, 14 + 46 * len(rows), alt)
    top = max(value for _, value, _ in rows)
    for i, (label, value, fill) in enumerate(rows):
        w = value / top * span
        s.text(label_x - 10, 36 + i * 46, label, 13, anchor='end', weight='bold')
        s.rect(label_x, 14 + i * 46, w, 32, fill, INK)
        s.text(label_x + 10 + w, 36 + i * 46, unit(value), 13, anchor='start')
    s.save(name, OUT)


def memory():
    left = suya(5, open(os.path.join(lab(5), 'cycle.suya')).read(), '--memory', '--no-gc')
    assert left == 'scopes left at the end: 100001, after one more look: 0'
    bars('suya-python-memory.svg', 'Memory used by cycle.suya: 17,132 KB without the function, 17,200 KB with 100,000 circles, and 47,728 KB when nobody looks for circles',
         (('no circles', 17132, GREEN), ('100,000 circles', 17200, GREEN), ('the same, collector off', 47728, RED)), lambda kb: f'{kb:,} KB')


def speed():
    bars('suya-python-speed.svg', 'Time for fib(27): C 0.12 seconds, C++ 0.19, Rust 0.20, Go 0.31, Python 4.4',
         (('C', 0.12, GREEN), ('C++', 0.19, GREEN), ('Rust', 0.20, GREEN), ('Go', 0.31, GREEN), ('Python', 4.4, RED)), lambda t: f'{t:g} s' if t > 1 else f'{t:.2f} s', 90, 450)


for draw in (groups, match, count, frames, circle, memory, speed):
    draw()
# numbers the quizzes and lessons quote
assert suya(1, '٣', ok=True).split()[:4] == ['line', '1', 'name', '٣'] and float('٣٤') == 34
assert suya(3, 'print 1 == true; print 100000; print 3000.0; print -7 % 3;').split() == ['false', '100000', '3000', '-1']
assert (1.0 == True) and -7 % 3 == 2
