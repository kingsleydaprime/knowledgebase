"""Draw the pictures for the dynamic-language builds (practicals/dynamically-typed-programming-language-in-go and -rust).

    python3 scripts/diagrams/suya_language.py      # run from the vault root; needs Go

Output: practicals/images/suya-*.svg, shared by every language's version. The trees are not typed in by hand: the lesson's own Go
parser is run on each expression, its answer is asserted, and that answer is what gets drawn. The Rust
lessons reuse those pictures and add suya-rust-*. The stack sizes were measured on 2026-12-24 (rustc 1.96, Linux,
debug build): 1,000 nested Suya calls overflowed 2 and 4 MB and fitted in 8 and 16 MB.
"""
import os
import re
import subprocess
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from svgkit import ACCENT, FONT, INK, PIX2, TRUE, Svg, flowchart, save_dot  # noqa: E402

GO = os.path.join('practicals', 'dynamically-typed-programming-language-in-go')
OUT = os.path.join('practicals', 'images')
LAB = {2: '02-building-the-tree', 3: '03-running-programs', 4: '04-functions-that-remember'}
HEAD = (f'bgcolor="white"; pad=0.25; node [fontname="{FONT}", fontsize=14, style="rounded,filled", shape=box, '
        f'color="{INK}", penwidth=1.3]; edge [fontname="{FONT}", fontsize=11, color="{INK}", arrowsize=0.8];')


def suya(lesson, source):
    """Run a lesson's own Go lab on some Suya source and return what it prints."""
    with tempfile.NamedTemporaryFile('w', suffix='.suya') as f:
        f.write(source)
        f.flush()
        lab = os.path.join(GO, LAB[lesson], 'labs', 'go')
        return subprocess.run(['go', 'run', '.', f.name], cwd=lab, capture_output=True, text=True, check=True).stdout.strip()


def tree(name, source, expected, title):
    got = suya(2, source)
    assert got == expected, got
    words = re.findall(r'[()]|[^\s()]+', got)
    lines, count = [], 0

    def draw():
        nonlocal count
        me, count = f'n{count}', count + 1
        w = words.pop(0)
        if w != '(':
            lines.append(f'{me} [label="{w}", fillcolor="#d1fae5"];')
            return me
        lines.append(f'{me} [label="{words.pop(0)}", fillcolor="#dbeafe", shape=circle];')
        while words[0] != ')':
            child = draw()
            lines.append(f'{me} -> {child} [dir=none];')
        words.pop(0)
        return me

    draw()
    assert not words
    save_dot(f'digraph {{ ordering=out; nodesep=0.4; ranksep=0.35; {HEAD}\n' + '\n'.join(lines) + '\n}',
             f'suya-{name}.svg', title, OUT)


def cursor():
    chars = '1500;'
    end = next(i for i, c in enumerate(chars) if not c.isdigit())
    assert (end, chars[:end]) == (4, '1500')
    s = Svg(420, 170, 'The characters 1, 5, 0, 0 and a semicolon in boxes, with start under the first box and i under the semicolon')
    for i, c in enumerate(chars):
        s.rect(50 + i * 62, 30, 56, 50, PIX2 if i < end else '#e5e7eb', INK)
        s.text(78 + i * 62, 63, c, 22, weight='bold')
    for i, label, colour in ((0, 'start', ACCENT), (end, 'i', TRUE)):
        x = 78 + i * 62
        s.path(f'M {x} 104 L {x} 88 M {x - 5} 94 L {x} 88 L {x + 5} 94', colour, 2)
        s.text(x, 120, label, 14, colour, weight='bold')
    s.text(200, 152, 'the token is everything from start up to i: 1500', 13)
    s.save('suya-lexer-cursor.svg', OUT)


def scopes():
    assert suya(3, 'let a = 1; let price = 1500; { let a = 2; print a; print price; } print a;') == '2\n1500\n1'
    save_dot(f'''digraph {{ rankdir=LR; ranksep=1; {HEAD}
inner [label="inner scope\\n\\na = 2", fillcolor="#fef3c7"]; outer [label="outer scope\\n\\na = 1\\nprice = 1500", fillcolor="#dbeafe"];
inner -> outer [label="not here? look outside"]; }}''', 'suya-scopes.svg',
             'The inner scope holds a = 2 and points to the outer scope, which holds a = 1 and price = 1500', OUT)


def closures():
    lab = os.path.join(GO, LAB[4], 'labs', 'go', 'orders.suya')
    with open(lab) as f:
        assert suya(4, f.read()) == 'Table 1: 1\nTable 1: 2\nTable 2: 1\n6765'
    save_dot(f'''digraph {{ rankdir=LR; ranksep=0.9; {HEAD}
one [label="table_one\\nfunction add", fillcolor="#d1fae5"]; two [label="table_two\\nfunction add", fillcolor="#d1fae5"];
s1 [label="scope\\n\\ntable = Table 1\\norders = 2", fillcolor="#fef3c7"]; s2 [label="scope\\n\\ntable = Table 2\\norders = 1", fillcolor="#fef3c7"];
out [label="outermost scope\\n\\nmake_counter\\ntable_one, table_two\\nfib", fillcolor="#dbeafe"];
one -> s1 [label="made in"]; two -> s2 [label="made in"]; s1 -> out; s2 -> out; }}''', 'suya-closures.svg',
             'table_one points to a scope with Table 1 and orders = 2, table_two points to a scope with Table 2 and orders = 1, '
             'and both scopes point to the outermost scope', OUT)


flowchart([('Source code\\nprint 1 + 2;', 'data'), ('Lexer: cut it into words', 'prog'), ('Tokens\\nprint  1  +  2  ;', 'data'),
           ('Parser: see what belongs together', 'prog'), ('Tree\\n(print (+ 1 2))', 'data'),
           ('Evaluator: do what the tree says', 'prog'), ('Output\\n3', 'data')], 'suya-pipeline.svg',
          'Source code goes to the lexer, which makes tokens, then to the parser, which makes a tree, then to the evaluator, '
          'which gives the output', OUT)
assert suya(2, 'print 1 + 2;') == '(print (+ 1 2))' and suya(3, 'print 1 + 2;') == '3'
cursor()
tree('tree-precedence', '1 + 2 * 3;', '(+ 1 (* 2 3))', 'The tree for 1 + 2 * 3')
tree('tree-left', '10 - 3 - 2;', '(- (- 10 3) 2)', 'The tree for 10 - 3 - 2')
tree('tree-or', 'n < 2 or ok;', '(or (< n 2) ok)', 'The tree for n less than 2 or ok')
# quiz answers in lesson 02
for src, want in (('8 * 2 - 5;', '(- (* 8 2) 5)'), ('20 / 5 / 2;', '(/ (/ 20 5) 2)'), ('2 * 3 + 4;', '(+ (* 2 3) 4)'),
                  ('(1 + 2) * 3;', '(* (+ 1 2) 3)'), ('4 + 6 / 2 - 1;', '(- (+ 4 (/ 6 2)) 1)')):
    assert suya(2, src) == want
assert suya(3, 'print 2 + (7 - 3) * 3;') == '14'
assert suya(3, 'let n = 1; { n = 3; } print n;') == '3' and suya(3, 'let n = 1; { let n = 3; } print n;') == '1'
assert suya(4, 'fn make() { let n = 0; fn up() { n = n + 1; return n; } return up; } let a = make(); let b = make(); a(); b(); print a();') == '2'
assert suya(4, 'fn double(n) { return n * 2; } let price = 1500; print "Two plates: " + double(price);') == 'Two plates: 3000'
scopes()
closures()


# ---------------------------------------------------------------- Rust

def rust_tokens():
    s = Svg(560, 130, 'Four tokens drawn as trays: Number with 1500 inside, Name with price inside, Word with a semicolon inside, '
            'and End with nothing inside')
    for i, (kind, inside) in enumerate((('Number', '1500'), ('Name', 'price'), ('Word', ';'), ('End', ''))):
        x = 20 + i * 134
        s.rect(x, 24, 118, 80, '#dbeafe', INK)
        s.text(x + 59, 46, kind, 14, weight='bold')
        if inside:
            s.rect(x + 20, 60, 78, 32, '#d1fae5', INK)
            s.text(x + 59, 81, inside, 14)
    s.save('suya-rust-token.svg', OUT)


def rust_rest():
    text = 'let x = 5'
    s = Svg(520, 190, 'The text let x = 5 shown three times, with rest covering all of it, then all after let, then all after the space')
    for row, (start, note) in enumerate(((0, 'at the start'), (3, 'after let'), (4, 'after the space'))):
        assert text[start:] in ('let x = 5', ' x = 5', 'x = 5')
        y = 20 + row * 54
        for i, c in enumerate(text):
            s.rect(20 + i * 36, y, 34, 34, PIX2 if i >= start else '#e5e7eb', INK)
            s.text(37 + i * 36, y + 23, c, 16, weight='bold')
        s.text(360, y + 23, note, 13, anchor='start')
    s.text(20, 184, 'blue: rest, the part not read yet', 12, anchor='start')
    s.save('suya-rust-rest.svg', OUT)


def rust_stack():
    results = {2: False, 4: False, 8: True, 16: True}
    s = Svg(520, 210, 'Four stack sizes for 1,000 nested calls: 2 MB and 4 MB crashed, 8 MB and 16 MB gave our message')
    for i, (mb, fits) in enumerate(results.items()):
        y = 20 + i * 44
        s.text(66, y + 21, f'{mb} MB', 14, anchor='end', weight='bold')
        s.rect(80, y, mb * 16, 30, '#d1fae5' if fits else '#fee2e2', INK)
        s.text(90 + mb * 16, y + 20, 'reached our limit' if fits else 'crashed', 13, ACCENT if fits else TRUE, anchor='start')
    s.save('suya-rust-stack.svg', OUT)


rust_tokens()
rust_rest()
rust_stack()
save_dot(f'''digraph {{ rankdir=LR; ranksep=0.8; {HEAD}
run [label="the running code", fillcolor="#d1fae5"]; inner [label="an inner scope", fillcolor="#fef3c7"];
rc [label="Rc, count = 2\\n\\nRefCell: one writer at a time\\n\\na = 1\\nprice = 1500", fillcolor="#dbeafe"];
run -> rc; inner -> rc; }}''', 'suya-rust-rc.svg', 'The running code and an inner scope both point to one Rc with a count of 2, which holds '
         'a RefCell around the names a = 1 and price = 1500', OUT)
save_dot(f'''digraph {{ rankdir=LR; ranksep=1.3; {HEAD}
scope [label="scope, count = 1\\n\\na = 1\\nf", fillcolor="#fef3c7"]; f [label="function f, count = 1\\n\\ncode\\nscope it was made in", fillcolor="#d1fae5"];
scope -> f [label="holds"]; f -> scope [label="points back"]; }}''', 'suya-rust-cycle.svg',
         'A scope holds the function f, and f points back to the scope, so each count stays at 1', OUT)
