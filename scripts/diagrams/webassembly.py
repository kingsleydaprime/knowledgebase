"""Draw the pictures for languages/17-webassembly.

    python3 scripts/diagrams/webassembly.py    # run from the vault root (a few seconds; needs node and wabt)

Output: languages/17-webassembly/images/wasm*.svg. The numbers in each picture are asserted against the lessons' own
labs first. The screenshots (wasm*.png) in the same folder come from scripts/screenshots/webassembly.mjs instead.
"""
import glob
import json
import os
import re
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from svgkit import ACCENT, INK, TRUE, Svg, flowchart  # noqa: E402

SUBJECT = os.path.join('languages', '17-webassembly')
OUT = os.path.join(SUBJECT, 'images')
BLUE, GREEN, YELLOW, RED, GREY, PURPLE, ORANGE = '#dbeafe', '#d1fae5', '#fef3c7', '#fee2e2', '#e5e7eb', '#ede9fe', '#ea580c'
MONO = 'ui-monospace, monospace'


def lab(lesson):
    path, = glob.glob(f'{SUBJECT}/{lesson:02d}-*/labs/webassembly')
    return path


def node(lesson, wasm, code):
    """Run some JavaScript with a lab's module in `x`, and return what it gives back."""
    script = (f'const {{ instance }} = await WebAssembly.instantiate((await import("node:fs")).readFileSync("{wasm}"));'
              f'const x = instance.exports; console.log(JSON.stringify(await (async () => {{ {code} }})()));')
    done = subprocess.run(['node', '--input-type=module', '-e', script], cwd=lab(lesson), check=True, capture_output=True, text=True)
    return json.loads(done.stdout)


def build():
    subprocess.run(['node', 'make.mjs'], cwd=lab(1), check=True, capture_output=True)
    subprocess.run(['wat2wasm', 'bill.wat'], cwd=lab(2), check=True)
    subprocess.run(['wat2wasm', 'receipt.wat'], cwd=lab(3), check=True)


def arrow(s, x1, y1, x2, y2, color=INK, width=1.8):
    """A straight arrow, across or up and down."""
    s.line(x1, y1, x2, y2, color, width)
    if x1 == x2:
        d = 7 if y2 > y1 else -7
        s.path(f'M {x2 - 5} {y2 - d} L {x2} {y2} L {x2 + 5} {y2 - d}', color, width)
    else:
        d = 7 if x2 > x1 else -7
        s.path(f'M {x2 - d} {y2 - 5} L {x2} {y2} L {x2 - d} {y2 + 5}', color, width)


def the_bytes():
    rows = [('00 61 73 6d', 'this is WebAssembly', GREY), ('01 00 00 00', 'version 1', GREY),
            ('01 07 01 60 02 7f 7f 01 7f', 'types: two i32 in, one out', BLUE), ('03 02 01 00', 'functions: one', GREEN),
            ('07 07 01 03 61 64 64 00 00', 'exports: it is called add', YELLOW), ('0a 09 01 07 00', 'code: one function', PURPLE),
            ('20 00 20 01 6a 0b', 'take, take, add, end', RED)]
    real = open(os.path.join(lab(1), 'add.wasm'), 'rb').read()
    assert bytes.fromhex(''.join(r[0] for r in rows)) == real and len(real) == 41
    s = Svg(640, 16 + 46 * len(rows), 'The 41 bytes of add.wasm in seven groups: the mark, the version, types, functions, exports, code, and the four instructions')
    for i, (chars, meaning, fill) in enumerate(rows):
        for j, pair in enumerate(chars.split()):
            s.rect(12 + j * 40, 14 + i * 46, 37, 34, fill, INK)
            s.text(30.5 + j * 40, 37 + i * 46, pair, 16, weight='bold')
        s.text(384, 37 + i * 46, meaning, 17, anchor='start')
    s.save('wasm1-bytes.svg', OUT)


def the_journey():
    flowchart([('the bytes in add.wasm', 'data'), ('Node or the browser\\nchecks every byte', 'prog'),
               ('it turns them into instructions\\nfor this computer', 'prog'), ('add(1500, 800) gives 2300', 'data')],
              'wasm1-journey.svg', 'The bytes in add.wasm are checked by Node or the browser, turned into instructions for this computer, and then add(1500, 800) gives 2300', OUT)


def the_wrap():
    top, bottom = 2147483647, -2147483648
    assert node(1, 'add.wasm', f'return [x.add({top}, 1), x.add({bottom}, -1), x.add(1500, 800)]') == [bottom, top, 2300]
    s = Svg(640, 170, 'The i32 numbers on a line from -2147483648 to 2147483647. One step past the right end leads back to the left end')
    s.line(50, 104, 590, 104, INK, 3)
    for x, label in ((50, f'{bottom:,}'.replace('-', '−')), (320, '0'), (590, f'{top:,}')):
        s.line(x, 94, x, 114, INK, 3)
        s.text(min(max(x, 82), 558), 142, label, 16, weight='bold')
    s.path('M 590 90 C 560 10, 80 10, 50 88', TRUE, 2.5)
    s.path('M 43 78 L 50 90 L 60 80', TRUE, 2.5)
    s.text(320, 56, 'one more than the biggest is the smallest', 16, TRUE)
    s.save('wasm1-wrap.svg', OUT)


def a_sum(name, a, b, answer):
    """One worked sum on the i32 line: where it should land, and where it does."""
    assert node(1, 'add.wasm', f'return x.add({a}, {b})') == answer
    true, top = a + b, 2 ** 31
    show = lambda n: f'{n:,}'.replace('-', '−')
    at = lambda n: 320 + n / top * 200
    s = Svg(640, 150, f'{show(a)} plus {show(b)} should land on {show(true)}, and add gives {show(answer)}')
    s.line(at(-top), 80, at(top), 80, INK, 3)
    for n in (-top, 0, top):
        s.line(at(n), 71, at(n), 89, INK, 3)
    s.text(320, 114, '0', 15)
    if true != answer:
        s.line(at(top if true > 0 else -top), 80, at(true), 80, TRUE, 2, '6 5')
        s.circle(at(true), 80, 7, '#ffffff', TRUE)
        s.text(at(true), 50, show(true), 16, TRUE, 'end' if true > 0 else 'start')
        s.text(at(true), 28, 'should be', 15, TRUE, 'end' if true > 0 else 'start')
    s.circle(at(answer), 80, 8, ACCENT)
    s.text(at(answer), 138, f'add gives {show(answer)}', 16, ACCENT, weight='bold')
    s.save(name, OUT)


def the_sums():
    a_sum('wasm1-sum-1.svg', 1_000_000_000, 500_000_000, 1_500_000_000)
    a_sum('wasm1-sum-2.svg', 2_000_000_000, 500_000_000, -1_794_967_296)
    a_sum('wasm1-sum-3.svg', -2_000_000_000, -500_000_000, 1_794_967_296)


def stacks(name, alt, steps):
    """One column per instruction, each with the stack as it is afterwards. steps: (instruction, note, stack bottom first)."""
    wide = 640 / len(steps)
    tall = max(len(stack) for _, _, stack in steps)
    s = Svg(640, 96 + 42 * tall, alt)
    floor = 48 + 42 * tall
    for i, (code, note, stack) in enumerate(steps):
        x = i * wide
        s.text(x + wide / 2, 26, code, 15, weight='bold')
        s.line(x + 14, floor, x + wide - 14, floor, INK, 3)
        for j, value in enumerate(stack):
            fresh = j == len(stack) - 1
            s.rect(x + 24, floor - 40 * (j + 1), wide - 48, 37, YELLOW if fresh else BLUE, ORANGE if fresh else INK, 2)
            s.text(x + wide / 2, floor - 40 * (j + 1) + 25, value, 17, weight='bold')
        if not stack:
            s.text(x + wide / 2, floor - 14, 'empty', 14, '#6b7280')
        s.text(x + wide / 2, floor + 28, note, 14)
    s.save(name, OUT)


def the_stack():
    assert node(1, 'add.wasm', 'return x.add(1500, 800)') == 2300
    stacks('wasm2-stack.svg', 'After local.get $a the stack holds 1500. After local.get $b it holds 1500 with 800 on top. After i32.add it holds only 2300',
           [('local.get $a', 'put on 1500', [1500]), ('local.get $b', 'put on 800', [1500, 800]), ('i32.add', 'take two, put on one', [2300])])


def the_total():
    assert node(2, 'bill.wasm', 'return [x.total(1550, 10), x.total(1550, 3)]') == [15000, 4650]
    stacks('wasm2-total.svg', 'Inside the if: local.get $sum puts 15500 on the stack, i32.const 500 puts 500 on top, i32.sub leaves 15000, and local.set $sum takes it off',
           [('local.get $sum', 'put on 15500', [15500]), ('i32.const 500', 'put on 500', [15500, 500]), ('i32.sub', '15500 − 500', [15000]), ('local.set $sum', 'take it off', [])])
    stacks('wasm2-if.svg', 'The question 3 is 10 or more: 3 goes on the stack, then 10, i32.ge_s leaves 0 for no, and if takes the 0 and skips its lines',
           [('local.get $plates', 'put on 3', [3]), ('i32.const 10', 'put on 10', [3, 10]), ('i32.ge_s', '3 ≥ 10? no: 0', [0]), ('if', 'takes 0, skips', [])])


def the_days():
    assert node(2, 'bill.wasm', 'return [x.days(1000, 100), x.days(1001, 100), x.days(600, 100), x.days(300, 100)]') == [4, 5, 3, 2]
    s = Svg(640, 230, 'Savings after each day: 100, 300, 600 and 1000. The bar of day 4 reaches the goal of 1000')
    saved = 0
    for day in range(1, 5):
        saved += day * 100
        x, h = 40 + (day - 1) * 145, saved * 0.14
        s.rect(x, 190 - h, 105, h, GREEN if saved >= 1000 else BLUE, INK)
        s.text(x + 52, 190 - h - 8 if saved < 1000 else 190 - h + 24, saved, 17, weight='bold')
        s.text(x + 52, 214, f'day {day}', 16)
    s.line(20, 50, 625, 50, TRUE, 2, '7 5')
    s.text(24, 40, 'goal: 1000', 16, TRUE, 'start')
    s.save('wasm2-days.svg', OUT)


def code_lines(s, lines, x, y, step=30):
    for i, (indent, line) in enumerate(lines):
        s.text(x + indent * 22, y + i * step, line, 17, anchor='start', weight='bold')


def the_loops():
    source = open(os.path.join(lab(2), 'bill.wat')).read()
    assert re.search(r'loop \$again.*br_if \$again\n\s+end', source, re.S)
    s = Svg(640, 190, 'br_if $again jumps up to the word loop when it takes a 1. With a 0 the program carries on after end')
    code_lines(s, [(0, 'loop $again'), (1, '. . .'), (1, 'is it less than the goal?'), (1, 'br_if $again'), (0, 'end')], 40, 40)
    s.path('M 185 124 C 400 124, 400 34, 162 34', ACCENT, 2.5)
    s.path('M 172 27 L 160 34 L 172 41', ACCENT, 2.5)
    s.text(372, 84, 'yes (1): jump up and go again', 16, ACCENT, 'start')
    s.text(372, 164, 'no (0): carry on down here', 16, INK, 'start')
    arrow(s, 362, 159, 92, 159)
    s.save('wasm2-loop.svg', OUT)

    source = open(os.path.join(lab(3), 'receipt.wat')).read()
    assert len(re.findall(r'block \$done\n\s+loop \$again.*?br_if \$done.*?br \$again\n\s+end\n\s+end', source, re.S)) == 2
    s = Svg(640, 250, 'br_if $done jumps down past the end of the block. br $again jumps up to the word loop')
    code_lines(s, [(0, 'block $done'), (1, 'loop $again'), (2, 'nothing left?'), (2, 'br_if $done'), (2, '. . .'), (2, 'br $again'), (1, 'end'), (0, 'end')], 40, 34, 28)
    s.path('M 192 168 C 370 168, 370 56, 184 56', ACCENT, 2.5)
    s.path('M 194 49 L 182 56 L 194 63', ACCENT, 2.5)
    s.text(334, 92, 'to a loop: jump up to its top', 16, ACCENT, 'start')
    s.path('M 206 112 C 500 116, 480 242, 88 242', TRUE, 2.5)
    s.path('M 98 235 L 86 242 L 98 249', TRUE, 2.5)
    s.text(410, 200, 'to a block: jump past its end', 16, TRUE, 'start')
    s.save('wasm3-loop.svg', OUT)


def the_memory():
    code = 'const { makeReceipt } = await import("./receipt.mjs"); makeReceipt(x).receipt("Adunni", [1500, 800, 500]); return [...new Uint8Array(x.memory.buffer, 0, 300)];'
    # -e has no folder of its own, so the import is made from the lab's folder by its full address
    code = code.replace('"./receipt.mjs"', json.dumps('file://' + os.path.abspath(os.path.join(lab(3), 'receipt.mjs'))))
    held = node(3, 'receipt.wasm', code)
    assert bytes(held[:17]) == b'Thank you, ADUNNI' and held[256:268] == [0xdc, 5, 0, 0, 0x20, 3, 0, 0, 0xf4, 1, 0, 0]
    s = Svg(640, 262, 'Memory: Thank you, in bytes 0 to 10, ADUNNI in bytes 11 to 16, then empty bytes, and from 256 the numbers 1500, 800 and 500 with four bytes each')
    for i in range(17):
        s.rect(14 + i * 36, 46, 34, 36, BLUE if i < 11 else YELLOW, INK)
        s.text(31 + i * 36, 70, chr(held[i]) if held[i] != 32 else '', 17, weight='bold')
        if i in (0, 10, 11, 16):
            s.text(31 + i * 36, 102, i, 14)
    s.text(14, 32, 'the greeting', 16, anchor='start')
    s.text(410, 32, 'the name', 16, anchor='start')
    for i in range(12):
        x = 14 + i * 40 + i // 4 * 18
        s.rect(x, 166, 37, 36, GREEN, INK)
        s.text(x + 18.5, 190, f'{held[256 + i]:02x}', 17, weight='bold')
        if i % 4 == 0:
            s.text(x + 18.5, 222, 256 + i, 14)
            s.text(x + 77, 154, (1500, 800, 500)[i // 4], 16)
    s.text(14, 250, 'the numbers under the boxes are addresses', 14, '#6b7280', 'start')
    s.save('wasm3-memory.svg', OUT)


def four_bytes(name, number):
    held = node(3, 'receipt.wasm', f'new Int32Array(x.memory.buffer, 256, 1)[0] = {number}; return [...new Uint8Array(x.memory.buffer, 256, 4)];')
    parts = [byte * 256 ** i for i, byte in enumerate(held)]
    assert sum(parts) == number
    sum_text = ' + '.join(f'{p:,}' for p in parts if p) + f' = {number:,}'
    s = Svg(640, 190, f'The four bytes {" ".join(f"{b:02x}" for b in held)} make a number: {sum_text}')
    for i, (byte, part) in enumerate(zip(held, parts)):
        x = 14 + i * 156
        s.rect(x, 20, 144, 50, GREEN if byte else GREY, INK)
        s.text(x + 72, 53, f'{byte:02x}', 22, weight='bold')
        s.text(x + 72, 100, f'{byte} × {256 ** i:,}', 16)
        s.text(x + 72, 130, f'= {part:,}', 16)
    s.text(320, 172, sum_text, 18, weight='bold')
    s.save(name, OUT)


def the_four_bytes():
    four_bytes('wasm3-1500.svg', 1500)
    four_bytes('wasm3-800.svg', 800)
    four_bytes('wasm3-70000.svg', 70000)


if __name__ == '__main__':
    build()
    for draw in (the_bytes, the_journey, the_wrap, the_sums, the_stack, the_total, the_days, the_loops, the_memory, the_four_bytes):
        draw()
