"""Draw the pictures for the C++ build of the Suya language (practicals/dynamically-typed-programming-language-in-cpp).

    python3 scripts/diagrams/suya_cpp.py    # run from the vault root; needs g++, make and libasan (about 20 s)

Output: practicals/images/suya-cpp-*.svg. The lessons also reuse the pictures from suya_language.py. Each fact in a
picture is asserted against the lessons' own labs first. Lesson 4 prints a version with a bug in it, which no lab
keeps: NAIVE below turns the finished lab back into it, and this script checks that the lesson shows exactly that
code and that AddressSanitizer still names the bug. The memory figures were measured on 2026-12-24 (GCC 16.2,
Linux, -O2) with /usr/bin/time on busy.suya.
"""
import glob
import os
import shutil
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from svgkit import ACCENT, FONT, INK, PIX2, TRUE, Svg, save_dot  # noqa: E402

OUT = os.path.join('practicals', 'images')
BLUE, GREEN, YELLOW, RED, GREY = '#dbeafe', '#d1fae5', '#fef3c7', '#fee2e2', '#e5e7eb'
HEAD = (f'bgcolor="white"; pad=0.25; fontname="{FONT}"; fontsize=13; color="{GREY}"; node [fontname="{FONT}", fontsize=14, style="rounded,filled", shape=box, '
        f'color="{INK}", penwidth=1.3]; edge [fontname="{FONT}", fontsize=11, color="{INK}", arrowsize=0.8];')
TMP = tempfile.mkdtemp()

# finished code of lesson 4 -> the version with a plain pointer, which the lesson shows first
NAIVE = {
    'value.h': [('    std::shared_ptr<Scope> home; // one of the owners\n', '    Scope* home;\n')],
    'scope.h': [(' : public std::enable_shared_from_this<Scope>', ''), ('#include <memory>\n', ''),
                ('explicit Scope(std::shared_ptr<Scope> parent);', 'explicit Scope(Scope* parent) : parent(parent) {}'),
                ('    std::shared_ptr<Scope> parent;', '    Scope* parent; // only looking: it lives longer than we do')],
    'scope.cpp': [('Scope::Scope(std::shared_ptr<Scope> parent) : parent(std::move(parent)) {}\n\n', ''),
                  ('scope->parent.get()', 'scope->parent')],
    'interp.cpp': [('    auto inner = std::make_shared<Scope>(function.home);', '    Scope inner(function.home);'),
                   ('inner->define', 'inner.define'), ('exec_all(code.body.body, *inner)', 'exec_all(code.body.body, inner)'),
                   ('auto inner = std::make_shared<Scope>(scope.shared_from_this());', 'Scope inner(&scope);'),
                   ('exec_all(block.body, *inner)', 'exec_all(block.body, inner)'),
                   ('std::make_shared<Function>(&fn, scope.shared_from_this())', 'std::make_shared<Function>(&fn, &scope)'),
                   ('auto outermost = std::make_shared<Scope>(nullptr);', 'Scope outermost(nullptr);'),
                   ('exec_all(program, *outermost)', 'exec_all(program, outermost)')],
}


def copy_of(lesson, name):
    lab, = glob.glob(f'practicals/dynamically-typed-programming-language-in-cpp/{lesson:02d}-*/labs/cpp')
    return shutil.copytree(lab, os.path.join(TMP, name), ignore=shutil.ignore_patterns('*.o', 'suya', 'suya-check'))


def make(path, target):
    subprocess.run(['make', '-s', target], cwd=path, check=True, capture_output=True)


def suya(folder, source, *flags, binary='suya', ok=True):
    """Run one of the builds on some Suya source and return all it prints."""
    path = os.path.join(TMP, folder, 'program.suya')
    with open(path, 'w') as f:
        f.write(source)
    done = subprocess.run([os.path.join(TMP, folder, binary), *flags, path], capture_output=True, text=True, timeout=30)
    assert (done.returncode == 0) == ok, done.stderr
    return (done.stdout + done.stderr).strip()


def build_all():
    for lesson in (1, 2, 3, 5):
        copy_of(lesson, str(lesson))
    naive = copy_of(4, 'naive')
    lesson, = glob.glob('practicals/dynamically-typed-programming-language-in-cpp/04-*/index.md')
    with open(lesson) as f:
        lesson = f.read()
    for name, edits in NAIVE.items():
        with open(os.path.join(naive, name)) as f:
            code = f.read()
        for new, old in edits:
            assert code.count(new) == 1, (name, new)
            code = code.replace(new, old)
        with open(os.path.join(naive, name), 'w') as f:
            f.write(code)
        if name in ('value.h', 'interp.cpp'):
            assert code.strip() in lesson, f'lesson 4 no longer shows the first version of {name}'
    jobs = [('1', 'suya'), ('2', 'suya'), ('3', 'suya'), ('5', 'suya'), ('naive', 'suya-check')]
    with ThreadPoolExecutor(2) as pool:
        list(pool.map(lambda job: make(os.path.join(TMP, job[0]), job[1]), jobs))


def arrow(s, x1, y1, x2, y2, colour=INK):
    """A straight arrow, for vertical or horizontal lines."""
    s.line(x1, y1, x2, y2, colour, 1.8)
    if x1 == x2:
        d = 6 if y2 < y1 else -6
        s.path(f'M {x2 - 5} {y2 + d} L {x2} {y2} L {x2 + 5} {y2 + d}', colour, 1.8)
    else:
        d = 6 if x2 < x1 else -6
        s.path(f'M {x2 + d} {y2 - 5} L {x2} {y2} L {x2 + d} {y2 + 5}', colour, 1.8)


def token():
    source = 'let price = 1500;'
    words = [line.split()[2:4] for line in suya('1', source).splitlines()]
    assert ['name', 'price'] in words and ['number', '1500'] in words and words[-1][0] == 'end'
    s = Svg(640, 236, 'The source let price = 1500, and three tokens: a Number holding 1500, a Name viewing price in the source, and an End holding nothing')
    for i, c in enumerate(source):
        s.rect(12 + i * 36, 14, 34, 38, PIX2 if 4 <= i < 9 else GREY, INK)
        s.text(29 + i * 36, 39, c, 17, weight='bold')
    for x, label, inside, fill in ((12, 'Name', 'view: 5 letters', GREEN), (226, 'Number', '1500', GREEN), (440, 'End', 'nothing', '#ffffff')):
        s.rect(x, 126, 188, 34, YELLOW, INK)
        s.text(x + 94, 148, label, 14, weight='bold')
        s.rect(x, 160, 188, 40, fill, INK)
        s.text(x + 94, 185, inside, 14)
    at = 12 + 4 * 36 + 17
    arrow(s, at, 126, at, 56, ACCENT)
    s.text(at + 14, 96, 'only a view', 12, anchor='start')
    s.text(320, 224, 'yellow: the label the variant keeps. Below it: the one thing it holds', 12)
    s.save('suya-cpp-token.svg', OUT)


def dangling():
    save_dot(f'''digraph {{ rankdir=LR; ranksep=0.9; nodesep=0.45; {HEAD}
b [label="lexer: a view", fillcolor="{GREEN}"]; g [label="freed memory", fillcolor="{RED}", color="{TRUE}"];
a [label="lexer: a view", fillcolor="{GREEN}"]; t [label="the text from read_file", fillcolor="{BLUE}"];
b -> g [label="after the ;\\n ", color="{TRUE}", fontcolor="{TRUE}"]; a -> t [label="before the ;\\n "]; }}''', 'suya-cpp-dangling.svg',
             'Before the semicolon the lexer views the text from read_file. After it the text is freed and the lexer still points there', OUT)


def owners():
    assert suya('2', '1 + 2 * 3;') == '(+ 1 (* 2 3))'
    save_dot(f'''digraph {{ ordering=out; ranksep=0.5; nodesep=0.5; {HEAD}
v [label="the program: a vector", fillcolor="{BLUE}"]; p [label="+", fillcolor="{YELLOW}"]; t [label="*", fillcolor="{YELLOW}"];
a [label="1", fillcolor="{GREEN}"]; b [label="2", fillcolor="{GREEN}"]; c [label="3", fillcolor="{GREEN}"];
v -> p [label=" owns"]; p -> a [label="owns "]; p -> t [label=" owns"]; t -> b [label="owns "]; t -> c [label=" owns"]; }}''',
             'suya-cpp-owners.svg', 'The program owns plus. Plus owns 1 and times. Times owns 2 and 3. Every piece has exactly one owner', OUT)


def brace():
    assert suya('3', 'let a = 1; { let a = 2; print a; } print a;').split() == ['2', '1']
    s = Svg(640, 250, 'Five lines of Suya. The outermost scope is alive for all of them, and the scope of the block only from its opening brace to its closing brace')
    for i, line in enumerate(('let a = 1;', '{', '    let a = 2;', '}', 'print a;')):
        s.text(20 + 22 * line.startswith(' '), 52 + i * 40, line.strip(), 16, anchor='start', weight='bold')
    s.rect(200, 26, 190, 196, BLUE, INK)
    s.text(295, 48, 'outermost scope', 13, weight='bold')
    s.text(295, 70, 'a = 1', 14)
    s.rect(410, 72, 210, 106, GREEN, INK)
    s.text(515, 98, "the block's scope", 13, weight='bold')
    s.text(515, 122, 'a = 2', 14)
    s.text(515, 164, 'destroyed here', 13, TRUE, weight='bold')
    s.line(20, 178, 620, 178, TRUE, 1.6)
    s.text(320, 242, 'time goes down the page', 12)
    s.save('suya-cpp-brace.svg', OUT)


def memory():
    s = Svg(640, 180, 'Memory used by busy.suya: 95,780 KB in C with nothing freed, 2,660 KB in C with a collector, 4,100 KB in C++ with destructors')
    for i, (label, kb, fill) in enumerate((('C, nothing freed', 95780, RED), ('C, with a collector', 2660, GREEN), ('C++, destructors', 4100, GREEN))):
        y = 20 + i * 50
        w = kb / 95780 * 360
        s.text(166, y + 23, label, 13, anchor='end', weight='bold')
        s.rect(178, y, w, 34, fill, INK)
        s.text(188 + w, y + 23, f'{kb:,} KB', 13, anchor='start')
    s.save('suya-cpp-memory.svg', OUT)


MAKE = 'fn make() {\n    let n = 0;\n    fn up() { n = n + 1; return n; }\n    return up;\n}\nlet a = make();\nprint a();\n'


def early():
    report = suya('naive', MAKE, binary='suya-check', ok=False)
    assert 'AddressSanitizer: stack-use-after-return' in report and "'inner' (line 110) <== Memory access" in report, report
    save_dot(f'''digraph {{ rankdir=LR; ranksep=1.0; {HEAD}
up [label="a: function up", fillcolor="{GREEN}"];
old [label="one place on the stack\\n\\nit held the scope of make,\\nand now the scope of the next call", fillcolor="{RED}", color="{TRUE}"];
up -> old [label="home\\n "]; old -> old [label="parent\\n ", color="{TRUE}", fontcolor="{TRUE}"]; }}''', 'suya-cpp-early.svg',
             'The function up points to the place where the scope of make was. The next call put its scope there, so its parent is itself', OUT)


def shared():
    assert suya('5', MAKE) == '1'
    save_dot(f'''digraph {{ rankdir=LR; ranksep=0.9; nodesep=0.35; {HEAD}
subgraph cluster_1 {{ label="after make returns"; u2 [label="function up", fillcolor="{GREEN}"]; s2 [label="scope: n = 0\\nowners: 1", fillcolor="{YELLOW}"]; }}
subgraph cluster_2 {{ label="while make runs"; u [label="function up", fillcolor="{GREEN}"]; c [label="the call to make", fillcolor="{BLUE}"]; s [label="scope: n = 0\\nowners: 2", fillcolor="{YELLOW}"]; }}
u2 -> s2 [label="home\\n "]; u -> s; c -> s; }}''', 'suya-cpp-shared.svg',
             'While make runs its scope has two owners, the call and the function up. After make returns only up owns it, and the scope stays', OUT)


def circle():
    assert suya('5', '{ let a = 1; } { let a = 1; fn f() {} }', '--memory') == '3 scopes made, 2 stuck until the end'
    save_dot(f'''digraph {{ rankdir=LR; ranksep=0.9; nodesep=0.5; {HEAD}
subgraph cluster_1 {{ label="after the brace"; g [label="", shape=plaintext, style="", width=1.1]; s2 [label="scope\\nowners: 1", fillcolor="{RED}"]; f2 [label="function f\\nowners: 1", fillcolor="{RED}"]; }}
subgraph cluster_2 {{ label="while the block runs"; b [label="the block", fillcolor="{BLUE}"]; s [label="scope\\nowners: 2", fillcolor="{YELLOW}"]; f [label="function f\\nowners: 1", fillcolor="{GREEN}"]; }}
g -> s2 [style=invis]; s2 -> f2 [label="name f\\n "]; f2 -> s2 [label="home\\n "]; b -> s; s -> f [label="name f\\n "]; f -> s [label="home\\n "]; }}''', 'suya-cpp-circle.svg',
             'While the block runs, the scope is owned by the block and by f. After the brace the scope and f own only each other, with one owner each', OUT)


build_all()
for draw in (token, dangling, owners, brace, memory, early, shared, circle):
    draw()
# numbers the quizzes and lessons quote
assert suya('2', '8 * 2 - 5;') == '(- (* 8 2) 5)' and suya('2', '10 - 3 - 2;') == '(- (- 10 3) 2)'
assert suya('3', 'let n = 1; { let n = 3; } print n;') == '1' and suya('3', 'print 100000;') == '100000'
assert suya('5', 'fn make() { let n = 0; fn up() { n = n + 1; return n; } return up; } let a = make(); let b = make(); a(); b(); print a();') == '2'
shutil.rmtree(TMP)
