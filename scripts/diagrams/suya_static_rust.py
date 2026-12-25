"""Draw the pictures for the static Rust build of the Suya language (practicals/statically-typed-programming-language-in-rust).

    python3 scripts/diagrams/suya_static_rust.py    # run from the vault root (a few seconds once the labs are built)

Output: practicals/images/suya-static-*.svg. The lessons also reuse the pictures from suya_language.py. Each fact in a
picture is asserted against the lessons' own labs first. The times were measured on 2026-12-24 (Rust 1.96, Linux):
the middle of 25 runs of fib(27) for each version.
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
        f'color="{INK}", penwidth=1.3]; edge [fontname="{FONT}", fontsize=12, color="{INK}", arrowsize=0.8];')


def suya(lesson, source, build='statically-typed-programming-language-in-rust'):
    """Run one stage on some Suya source and return all it prints."""
    lab, = glob.glob(f'practicals/{build}/{lesson:02d}-*/labs/rust')
    with tempfile.NamedTemporaryFile('w', suffix='.suya') as f:
        f.write(source)
        f.flush()
        done = subprocess.run(['cargo', 'run', '--quiet', f.name], cwd=lab, capture_output=True, text=True, timeout=120)
    return (done.stdout + done.stderr).strip()


def dynamic(source):
    return suya(5, source, 'dynamically-typed-programming-language-in-rust')


def gate():
    shop = 'print "open"; if 1 > 2 { print "rice" * 2; }'
    assert dynamic(shop) == 'open' and suya(1, shop) == 'line 1: * needs number, but got text'
    save_dot(f'''digraph {{ rankdir=LR; ranksep=0.5; nodesep=0.35; {HEAD}
subgraph cluster_s {{ label="static Suya"; t2 [label="the tree", fillcolor="{BLUE}"]; c [label="the checker", fillcolor="{YELLOW}", penwidth=2.2]; r2 [label="run it", fillcolor="{GREEN}"]; m [label="a mistake,\\nand nothing ran", fillcolor="{RED}", color="{TRUE}"]; }}
subgraph cluster_d {{ label="dynamic Suya"; t [label="the tree", fillcolor="{BLUE}"]; r [label="run it", fillcolor="{GREEN}"]; }}
t -> r; t2 -> c; c -> r2 [label=" types fit "]; c -> m [label=" they don't "]; }}''', 'suya-static-gate.svg',
             'In the dynamic Suya the tree goes straight to running. In the static Suya it goes to the checker, which lets it run or stops it with a mistake', OUT)


def tree():
    assert suya(1, 'print "₦" + 1500 * 2;') == '₦3000'
    save_dot(f'''digraph {{ rankdir=BT; ranksep=0.5; nodesep=0.7; {HEAD}
p [label="+\\ntext", fillcolor="{GREEN}"]; n [label="\\"₦\\"\\ntext", fillcolor="{GREEN}"]; m [label="*\\nnumber", fillcolor="{BLUE}"];
a [label="1500\\nnumber", fillcolor="{BLUE}"]; b [label="2\\nnumber", fillcolor="{BLUE}"];
n -> p [label="  text"]; m -> p [label="  number"]; a -> m [label="  number"]; b -> m [label="  number"]; }}''',
             'suya-static-tree.svg', '1500 and 2 are numbers, so times gives number. The naira sign is text, and text plus number gives text', OUT)


def scopes():
    s = Svg(640, 206, 'While running, the scope holds price = 1500 and name = rice. While checking, it holds price: number and name: text')
    assert suya(2, 'let price = 1500; let name = "rice"; print name + price;') == 'rice1500'
    assert suya(2, 'let price = 1500; let name = "rice"; price = name;') == 'line 1: price holds number, but got text'
    s.text(320, 26, 'let price = 1500;   let name = "rice";', 15, weight='bold')
    for x, head, rows, fill in ((20, 'while running: values', (('price', '1500'), ('name', '"rice"')), GREEN),
                                (330, 'while checking: types', (('price', 'number'), ('name', 'text')), BLUE)):
        s.text(x + 145, 62, head, 14)
        for i, (name, what) in enumerate(rows):
            y = 78 + i * 54
            s.rect(x, y, 110, 46, '#ffffff', INK)
            s.rect(x + 110, y, 180, 46, fill, INK)
            s.text(x + 55, y + 29, name, 15, weight='bold')
            s.text(x + 200, y + 29, what, 15)
    s.save('suya-static-scopes.svg', OUT)


def paths():
    hole = 'fn delivery(total: number): number {\n    if total < 5000 { return 500; }\n}'
    assert suya(3, hole) == 'line 1: delivery gives back number, but it can end without a return'
    save_dot(f'''digraph {{ rankdir=LR; ranksep=0.6; nodesep=0.45; {HEAD}
s [label="delivery starts", fillcolor="{BLUE}"]; q [label="total < 5000 ?", fillcolor="{YELLOW}"];
r [label="return 500", fillcolor="{GREEN}"]; e [label="the end of the function,\\nand nothing to give back", fillcolor="{RED}", color="{TRUE}"];
s -> q; q -> r [label=" yes "]; q -> e [label=" no ", color="{TRUE}"]; }}''', 'suya-static-paths.svg',
             'delivery asks if total is under 5000. If yes, it returns 500. If no, it reaches the end of the function with nothing to give back', OUT)


def fntype():
    assert suya(4, 'fn bill(plates: number, price: number): number { return plates * price; } let b: text = bill;') \
        == 'line 1: b holds text, but got fn(number, number): number'
    s = Svg(660, 172, 'fn bill(plates: number, price: number): number loses its names and becomes fn(number, number): number')
    x = 24
    for part, keep in (('fn', 1), ('bill', 0), ('(', 1), ('plates:', 0), ('number', 1), (',', 1), ('price:', 0), ('number', 1), (')', 1), (': number', 1)):
        w = 11 * len(part) + 10
        s.rect(x, 30, w, 38, GREEN if keep else GREY, 'none')
        s.text(x + w / 2, 55, part, 17, INK if keep else '#6b7280', weight='bold' if keep else 'normal')
        if not keep:
            s.line(x + 5, 49, x + w - 5, 49, TRUE, 2)
        x += w + 4
    assert x < 650, x
    s.text(330, 98, 'take away the names', 13)
    s.line(330, 104, 330, 122, ACCENT, 1.8)
    s.path('M 325 116 L 330 122 L 335 116', ACCENT, 1.8)
    s.text(330, 150, 'fn(number, number): number', 19, weight='bold')
    s.save('suya-static-fntype.svg', OUT)


def trap():
    source = 'let x = 1;\n{\n    fn double()%s { return x * 2; }\n    print double();\n    let x = "rice";\n    print double();\n}'
    assert dynamic(source % '') == '2\nline 3: * needs numbers, but got rice'
    assert suya(3, source % ': number') == '2\nline 3: * needs numbers, but got rice'
    assert suya(4, source % ': number') == 'line 5: a function here already uses the x from outside'
    s = Svg(660, 268, 'When the checker reads double, only the outer x exists, a number. When double runs on line 6, its own block has a new x that holds rice, and it is found first')
    for x, head, inner in ((16, 'the checker reads line 3', None), (340, 'line 6 runs', 'x = "rice"')):
        s.text(x + 152, 24, head, 15, weight='bold')
        s.rect(x, 36, 304, 218, '#f8fafc', INK)
        s.text(x + 12, 56, 'outside', 12, anchor='start')
        s.rect(x + 160, 48, 130, 34, GREEN if inner is None else GREY, INK)
        s.text(x + 225, 70, 'x: number' if inner is None else 'x = 1', 15, weight='bold')
        s.rect(x + 14, 98, 276, 142, '#ffffff', INK)
        s.text(x + 24, 118, 'the block', 12, anchor='start')
        s.rect(x + 28, 184, 112, 40, BLUE, INK)
        s.text(x + 84, 209, 'double: x * 2', 14)
        if inner:
            s.rect(x + 160, 112, 116, 36, RED, TRUE)
            s.text(x + 218, 135, inner, 15, weight='bold')
        end = (82, 225) if inner is None else (148, 218)
        s.path(f'M {x + 140} 204 L {x + end[1]} 204 L {x + end[1]} {end[0] + 3}', ACCENT if inner is None else TRUE, 2)
        s.path(f'M {x + end[1] - 5} {end[0] + 9} L {x + end[1]} {end[0] + 2} L {x + end[1] + 5} {end[0] + 9}', ACCENT if inner is None else TRUE, 2)
        s.text(x + 180, 224, 'finds this x', 12)
    s.save('suya-static-trap.svg', OUT)


def price():
    for source, printed in (('if false { print "rice" * 2; } print "fine";', 'fine'), ('let price = nil; price = 1500; print price;', '1500')):
        assert dynamic(source) == printed and suya(5, source).startswith('line 1: '), source
    s = Svg(660, 300, 'All programs, inside them those without type mistakes, and inside those the ones the checker accepts. The ring between the last two is the correct programs that are refused')
    for x, y, w, h, fill, label, ty in ((10, 10, 640, 280, RED, 'all programs', 34), (70, 48, 520, 222, YELLOW, 'no type mistake when they run', 72), (165, 112, 330, 134, GREEN, 'accepted by the checker', 142)):
        s.rect(x, y, w, h, fill, INK, 1.4)
        s.text(x + w / 2, ty, label, 15, weight='bold')
    s.text(330, 96, 'refused, though correct:  if false { print "rice" * 2; }', 13)
    s.text(330, 178, 'print "₦" + 1500 * 2;', 14)
    s.text(330, 206, 'print 1 / 0;   (its types fit)', 14)
    s.text(330, 285, 'refused, and rightly:  print "rice" * 2;', 13)
    s.save('suya-static-price.svg', OUT)


def speed():
    rows = (('dynamic', 0.188, YELLOW), ('types, all checks kept', 0.191, BLUE), ('types, checks taken out', 0.183, GREEN))
    s = Svg(640, 152, 'Time for fib(27): dynamic 0.188 seconds, types with all checks kept 0.191, types with the checks taken out 0.183')
    for i, (label, value, fill) in enumerate(rows):
        w = value / 0.191 * 330
        s.text(204, 36 + i * 46, label, 13, anchor='end', weight='bold')
        s.rect(214, 14 + i * 46, w, 32, fill, INK)
        s.text(224 + w, 36 + i * 46, f'{value:.3f} s', 13, anchor='start')
    s.save('suya-static-speed.svg', OUT)


for draw in (gate, tree, scopes, paths, fntype, trap, price, speed):
    draw()
# numbers the lessons and quizzes quote
assert suya(5, 'print 100000; print 3000.0;') == '100000\n3000'
assert suya(5, 'let label = "₦" + 1500; let b: bool = label;') == 'line 1: b holds bool, but got text'
assert suya(5, 'fn fits(name: text, size: number): bool { return size > 1; } let b: nil = fits;') == 'line 1: b holds nil, but got fn(text, number): bool'
assert suya(5, 'fn greet(name: text) {} let answer = greet("Ada"); let n: number = answer;') == 'line 1: n holds number, but got nil'
assert suya(4, 'let x = 1; { let x = 2; fn f() { print x; } f(); } { fn f() { let x = 2; print x; } f(); }') == '2\n2'
assert suya(4, 'fn twice(f: fn(number): number, n: number): number { return f(f(n)); }\nfn add(n: number): number { return n + 5; }\nprint twice(add, 1);') == '11'
