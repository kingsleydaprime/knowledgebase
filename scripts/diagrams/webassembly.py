"""Draw the pictures for languages/17-webassembly.

    python3 scripts/diagrams/webassembly.py    # run from the vault root (a few seconds; needs node, wabt, clang, lld and wasmtime)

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
    subprocess.run(['sh', 'order.sh'], cwd=lab(4), check=True)
    subprocess.run(['sh', 'race.sh'], cwd=lab(6), check=True)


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


def the_places():
    """Where clang and lld put things, from the module itself."""
    held = node(4, 'order.wasm', 'return [x.__stack_pointer.value, x.thanks.value, x.plates.value, x.memory.buffer.byteLength]')
    assert held == [65536, 65536, 65600, 131072]
    s = Svg(640, 268, 'Memory from the top: the stack from 0, thanks from 65536, plates from 65600, and nothing from 65760 to the end at 131072')
    rows = [(0, 'the stack', 'for C itself; ours is empty', GREY, 60), (65536, 'thanks', '64 bytes', BLUE, 44),
            (65600, 'plates', '20 × 8 = 160 bytes', GREEN, 44), (65760, 'nothing yet', 'the rest of the second page', '#ffffff', 60)]
    y = 14
    for at, name, note, fill, high in rows:
        s.rect(110, y, 510, high, fill, INK)
        s.text(100, y + 18, f'{at:,}'.replace(',', '') , 16, anchor='end')
        s.text(126, y + high / 2 + 6, name, 18, anchor='start', weight='bold')
        s.text(606, y + high / 2 + 6, note, 16, anchor='end')
        y += high
    s.text(110, y + 28, 'the numbers on the left are addresses', 14, '#6b7280', 'start')
    s.save('wasm4-places.svg', OUT)


def the_gap():
    lib = 'file://' + os.path.abspath(os.path.join(lab(4), 'order.mjs'))
    held = node(4, 'order.wasm', f'const {{ makeOrder }} = await import("{lib}"); makeOrder(x).order("Adunni", [[2, 1500]]); return [...new Uint8Array(x.memory.buffer, 65600, 8)];')
    assert held == [2, 0, 0, 0, 0xdc, 5, 0, 0]
    s = Svg(640, 150, 'One struct plate in eight bytes: the count 2 in byte 0, a gap in bytes 1 to 3, and the price 1500 in bytes 4 to 7')
    for i, byte in enumerate(held):
        x = 14 + i * 77
        s.rect(x, 44, 72, 48, YELLOW if i == 0 else GREY if i < 4 else GREEN, INK)
        s.text(x + 36, 75, f'{byte:02x}', 20, weight='bold')
        s.text(x + 36, 116, f'+{i}', 16)
    for x, label in ((50, 'count: 2'), (204, 'the gap'), (473, 'price: 1500')):
        s.text(x, 30, label, 17, weight='bold')
    s.text(14, 142, '+4 means: 4 bytes after the start of the struct', 14, '#6b7280', 'start')
    s.save('wasm4-gap.svg', OUT)


def an_address(name, struct, wanted, start, place, answer):
    """One worked address: jump over whole structs, then step inside one. The sizes come from clang."""
    test = f'#include <stddef.h>\nstruct it {{ {struct} }};\nint size = sizeof(struct it), in = offsetof(struct it, {wanted});\n'
    ir = subprocess.run(['clang', '--target=wasm32', '-S', '-emit-llvm', '-x', 'c', '-', '-o', '-'], input=test, capture_output=True, text=True, check=True).stdout
    size, inside = (int(re.search(rf'@{n} = .*global i32 (\d+)', ir)[1]) for n in ('size', 'in'))
    assert start + place * size + inside == answer
    first = start + place * size
    s = Svg(640, 176, f'Start at {start}, jump over {place} structs of {size} bytes to {first}, then go {inside} bytes further to {answer}')
    for x, w, fill, big, small in ((14, 190, BLUE, start, 'the list starts'), (225, 190, YELLOW, first, f'place {place} starts'), (436, 190, GREEN, answer, f'its {wanted}')):
        s.rect(x, 70, w, 48, fill, INK)
        s.text(x + w / 2, 101, big, 20, weight='bold')
        s.text(x + w / 2, 146, small, 16)
    s.text(215, 28, f'+ {place} × {size}', 18, ACCENT, weight='bold')
    s.text(425, 28, f'+ {inside}', 18, ACCENT, weight='bold')
    for x in (215, 425):
        s.path(f'M {x - 60} 66 C {x - 40} 34, {x + 40} 34, {x + 60} 64', ACCENT, 2.5)
        s.path(f'M {x + 48} 57 L {x + 60} 65 L {x + 62} 50', ACCENT, 2.5)
    s.save(name, OUT)


def the_addresses():
    an_address('wasm4-address-1.svg', 'unsigned char count; int price;', 'price', 65600, 2, 65620)
    an_address('wasm4-address-2.svg', 'unsigned char count; int price;', 'count', 65600, 19, 65752)
    an_address('wasm4-address-3.svg', 'unsigned char count; short price;', 'price', 1024, 5, 1046)


def the_glue():
    flowchart([('your page calls thanks with ẹba', 'data'), ('the glue asks Rust for 5 bytes\\nand writes the name there', 'prog'),
               ('Rust makes the answer\\nand gives back its address and length', 'prog'),
               ('the glue reads the answer\\nand gives its bytes back to Rust', 'prog'), ('your page gets: Thank you, ẸBA', 'data')],
              'wasm5-glue.svg', 'Your page calls thanks. The glue asks Rust for 5 bytes and writes the name there. Rust gives back an address and a length. The glue reads the answer and gives its bytes back. Your page gets the text', OUT)


def text_bytes(name, text, total):
    """Each letter of a text above its own UTF-8 bytes."""
    letters = [(letter, letter.encode()) for letter in text]
    assert sum(len(b) for _, b in letters) == total
    step = min(44, 616 / total)
    s = Svg(max(320, 24 + total * step), 128, f'{text} takes {total} bytes: ' + ', '.join(f'{c if c != " " else "a space"} takes {len(b)}' for c, b in letters))
    x = 12
    for letter, held in letters:
        wide = len(held) * step
        s.rect(x + 1, 12, wide - 2, 40, {1: BLUE, 2: YELLOW, 3: GREEN}[len(held)], INK)
        s.text(x + wide / 2, 39, letter, 19, weight='bold')
        for i, byte in enumerate(held):
            s.rect(x + i * step + 1, 58, step - 2, 34, '#ffffff', INK)
            s.text(x + (i + 0.5) * step, 81, f'{byte:02x}', 15)
        x += wide
    s.text(12, 118, f'{total} bytes', 16, anchor='start', weight='bold')
    s.save(name, OUT)


def the_texts():
    text_bytes('wasm5-text-1.svg', 'Adunni', 6)
    text_bytes('wasm5-text-2.svg', 'ẹba', 5)
    text_bytes('wasm5-text-3.svg', '₦2800 café', 13)


# What Firefox 162 measured on 2026-12-25, as in the screenshot wasm6-page.png: milliseconds, the middle of 11 rounds.
RACES = [('add, 10,000,000 times', [('JavaScript', 30), ('WebAssembly', 141)]),
         ('read an order, 100,000 times', [('JavaScript, split', 168), ('JavaScript, by letter', 18), ('WebAssembly', 58)]),
         ('ways to pay ₦100,000, 100 times', [('JavaScript', 268), ('WebAssembly', 33)])]


def the_race():
    rows = sum(len(times) for _, times in RACES)
    s = Svg(640, 20 + 44 * len(RACES) + 34 * rows, 'Bars for the three races in Firefox. ' + '. '.join(
        f'{name}: ' + ', '.join(f'{who} {ms} ms' for who, ms in times) for name, times in RACES))
    y = 14
    for name, times in RACES:
        s.text(14, y + 22, name, 17, anchor='start', weight='bold')
        y += 34
        best = min(ms for _, ms in times)
        for who, ms in times:
            s.text(190, y + 19, who, 15, anchor='end')
            s.rect(200, y + 2, ms * 1.3, 24, '#a7f3d0' if ms == best else GREY, INK)
            s.text(208 + ms * 1.3, y + 20, f'{ms} ms', 15, anchor='start', weight='bold' if ms == best else 'normal')
            y += 34
        y += 10
    s.save('wasm6-race.svg', OUT)


def the_crossings():
    s = Svg(640, 250, 'Many tiny calls: the border is crossed for every small piece of work. One big call: it is crossed once, for a long piece of work')
    for x, label in ((14, 'many tiny calls'), (334, 'one big call')):
        s.text(x + 146, 24, label, 17, weight='bold')
        s.rect(x, 40, 292, 66, YELLOW, INK)
        s.rect(x, 150, 292, 66, PURPLE, INK)
        s.text(x + 8, 60, 'JavaScript', 14, anchor='start')
        s.text(x + 8, 206, 'WebAssembly', 14, anchor='start')
    for i in range(6):
        x = 42 + i * 45
        arrow(s, x, 96, x, 162, ORANGE)
        arrow(s, x + 16, 162, x + 16, 96, ORANGE)
        s.rect(x - 2, 168, 20, 14, GREEN, INK)
    arrow(s, 356, 96, 356, 162, ORANGE)
    arrow(s, 604, 162, 604, 96, ORANGE)
    s.rect(352, 168, 256, 14, GREEN, INK)
    s.text(320, 240, 'orange: crossing the border, green: the real work', 15)
    s.save('wasm6-crossings.svg', OUT)


def the_ways():
    """found[] for bills of 0 to 5, after each kind of money. The module and the loop here must agree."""
    found, rows = [1] + [0] * 5, []
    for money in (1, 2, 5):
        for b in range(money, 6):
            found[b] += found[b - money]
        rows.append((money, found[:]))
    assert [r for _, r in rows] == [[1, 1, 1, 1, 1, 1], [1, 1, 2, 2, 3, 3], [1, 1, 2, 2, 3, 4]]
    assert node(6, 'race.wasm', 'return [0,1,2,3,4,5].map((b) => x.ways(b))') == found
    s = Svg(640, 236, 'The number of ways to pay bills of 0 to 5 naira. With 1 naira only: 1 1 1 1 1 1. With 2 naira too: 1 1 2 2 3 3. With 5 naira too: 1 1 2 2 3 4')
    s.text(14, 34, 'bill', 17, anchor='start', weight='bold')
    for b in range(6):
        s.text(250 + b * 66, 34, f'₦{b}', 17, weight='bold')
    before = [0] * 6
    for r, (money, row) in enumerate(rows):
        y = 50 + r * 60
        s.text(14, y + 31, ('only ₦1', 'and ₦2', 'and ₦5')[r], 17, anchor='start')
        for b, n in enumerate(row):
            new = r > 0 and n != before[b]
            s.rect(220 + b * 66, y, 60, 48, YELLOW if new else BLUE, ORANGE if new else INK, 2.5 if new else 1)
            s.text(250 + b * 66, y + 31, n, 20, weight='bold')
        before = row
    s.save('wasm6-ways.svg', OUT)


def the_times():
    """The three worked examples."""
    assert 150 * 1_000_000 / 10_000_000 == 15 and 270 / 30 == 9 and 40 + 60 / 3 == 60
    s = Svg(640, 120, '150 ms are 150,000,000 ns. Shared by 10,000,000 calls, each call gets 15 ns')
    s.rect(14, 40, 380, 44, BLUE, INK)
    for i in range(1, 20):
        s.line(14 + i * 19, 40, 14 + i * 19, 84, INK, 0.8)
    s.text(204, 28, '150 ms for 10,000,000 calls', 17, weight='bold')
    s.rect(500, 40, 19, 44, YELLOW, INK)
    arrow(s, 408, 62, 486, 62, ORANGE)
    s.text(510, 28, 'one call', 17, weight='bold')
    s.text(510, 108, '15 ns', 18, ACCENT, weight='bold')
    s.save('wasm6-time-1.svg', OUT)

    s = Svg(640, 130, 'A bar of 270 ms is as long as nine bars of 30 ms')
    s.rect(110, 14, 486, 40, GREY, INK)
    s.text(100, 40, '270 ms', 17, anchor='end', weight='bold')
    for i in range(9):
        s.rect(110 + i * 54, 68, 54, 40, GREEN if i == 0 else '#ffffff', INK)
        s.text(137 + i * 54, 94, i + 1, 16)
    s.text(100, 94, '30 ms', 17, anchor='end', weight='bold')
    s.save('wasm6-time-2.svg', OUT)

    s = Svg(640, 150, 'Before: 40 ms for the rest and 60 ms for the job, 100 ms. After: 40 ms for the rest and 20 ms for the job, 60 ms')
    for y, label, job, total in ((20, 'before', 60, 100), (84, 'after', 20, 60)):
        s.text(14, y + 30, label, 17, anchor='start', weight='bold')
        s.rect(90, y, 180, 46, GREY, INK)
        s.text(180, y + 30, 'the rest: 40 ms', 16)
        s.rect(270, y, job * 4.5, 46, GREEN if job == 20 else YELLOW, INK)
        s.text(270 + job * 2.25, y + 30, f'job: {job} ms', 16)
        s.text(280 + job * 4.5, y + 30, f'{total} ms', 17, ACCENT, 'start', 'bold')
    s.save('wasm6-time-3.svg', OUT)


WASMTIME = os.environ | {'PATH': os.path.expanduser('~/.wasmtime/bin') + os.pathsep + os.environ['PATH']}


def the_doors():
    s = Svg(640, 268, 'The module sits in a closed room. The door to the orders folder is open, because we gave it. The doors to your other files, your settings, other programs and the internet are shut')
    s.rect(14, 70, 210, 130, PURPLE, INK, 2)
    s.text(119, 128, 'shop.wasm', 20, weight='bold')
    s.text(119, 156, 'in its closed room', 15)
    for i, (label, open_) in enumerate((('the folder orders', True), ('your other files', False), ('your settings', False), ('other programs', False), ('the internet', False))):
        y = 14 + i * 50
        s.rect(400, y, 226, 38, GREEN if open_ else RED, INK)
        s.text(513, y + 25, label, 17)
        s.line(224, 90 + i * 22, 330, y + 19, ACCENT if open_ else '#9aa5b1', 2.5 if open_ else 1.5)
        s.text(362, y + 25, 'open' if open_ else 'shut', 16, ACCENT if open_ else TRUE, weight='bold')
    s.save('wasm7-doors.svg', OUT)


def the_hosts():
    s = Svg(640, 190, 'One file, shop.wasm, is made once from main.rs, and then runs in Wasmtime and in Node')
    for x, y, w, label, fill in ((14, 70, 130, 'main.rs', BLUE), (220, 70, 150, 'shop.wasm', YELLOW), (450, 20, 176, 'Wasmtime', GREEN), (450, 120, 176, 'Node', GREEN)):
        s.rect(x, y, w, 48, fill, INK)
        s.text(x + w / 2, y + 31, label, 19, weight='bold')
    arrow(s, 148, 94, 214, 94, ORANGE, 2.5)
    s.text(181, 60, 'build once', 15)
    s.line(374, 88, 446, 50, ORANGE, 2.5)
    s.line(374, 100, 446, 138, ORANGE, 2.5)
    s.text(295, 146, 'the same bytes in both', 15)
    s.save('wasm7-hosts.svg', OUT)


def days_with(fuel, goal):
    done = subprocess.run(['wasmtime', 'run', '-W', f'fuel={fuel}', '--invoke', 'days', 'bill.wasm', str(goal), '100'], cwd=lab(2), capture_output=True, text=True, env=WASMTIME)
    return int(done.stdout) if done.returncode == 0 else None


def some_fuel(name, rounds, goal, total):
    """2 to start and 14 for every round after the first. One less, and Wasmtime must stop it."""
    assert 2 + 14 * (rounds - 1) == total
    assert days_with(total, goal) == rounds and days_with(total - 1, goal) is None
    s = Svg(640, 100, f'{rounds} rounds need 2 to start and {rounds - 1} times 14 more, {total} in all')
    s.rect(14, 34, 30, 44, YELLOW, INK)
    s.text(29, 62, 2, 17, weight='bold')
    wide = min(100, 500 / (rounds - 1))
    for i in range(rounds - 1):
        s.rect(50 + i * wide, 34, wide - 4, 44, GREEN, INK)
        s.text(48 + (i + 0.5) * wide, 62, 14, 17, weight='bold')
        s.text(48 + (i + 0.5) * wide, 24, i + 2, 14, '#6b7280')
    s.text(29, 24, 1, 14, '#6b7280')
    s.text(56 + (rounds - 1) * wide, 63, f'= {total}', 19, ACCENT, 'start', 'bold')
    s.save(name, OUT)


def the_fuel():
    some_fuel('wasm7-fuel-1.svg', 4, 1000, 44)
    some_fuel('wasm7-fuel-2.svg', 5, 1500, 58)
    some_fuel('wasm7-fuel-3.svg', 8, 3600, 100)


def the_map():
    s = Svg(640, 214, 'The page sends a program to the worker, and the worker gives it to the module with Suya inside. Printed lines come back the same way. The page can stop the worker at any time')
    s.rect(222, 14, 404, 150, GREY, INK)
    s.text(424, 188, 'beside the page', 15)
    for x, w, label, small, fill in ((14, 130, 'the page', 'box and buttons', BLUE), (240, 140, 'the worker', 'worker.mjs', YELLOW), (476, 134, 'the module', 'Suya', GREEN)):
        s.rect(x, 44, w, 90, fill, INK, 2)
        s.text(x + w / 2, 84, label, 19, weight='bold')
        s.text(x + w / 2, 110, small, 15)
    for x1, x2, there in ((148, 236, 'program'), (384, 472, 'program')):
        arrow(s, x1, 70, x2, 70, ORANGE, 2.5)
        s.text((x1 + x2) / 2 - 8, 60, there, 15)
        arrow(s, x2, 110, x1, 110, ACCENT, 2.5)
        s.text((x1 + x2) / 2, 130, 'lines', 15)
    s.save('wasm8-map.svg', OUT)


FIRST_CALL, ROOM = 1064, 1024 * 1024


def some_room(name, calls, each, total, alt, past=None):
    assert FIRST_CALL + each * (calls - 1) == total <= ROOM
    s = Svg(640, 112, alt)
    wide = 480 / ROOM
    if past:
        s.rect(14, 40, past * wide, 40, RED, TRUE, 1.5)
        s.text(14 + past * wide, 104, '1,000 calls', 15, TRUE, 'end')
    s.rect(14, 40, 480, 40, '#ffffff', INK, 2)
    s.rect(14, 40, total * wide, 40, GREEN, INK, 2)
    s.text(14, 28, f'{calls} calls: {total:,} bytes', 18, ACCENT, 'start', 'bold')
    s.text(494, 28, 'room: 1,048,576', 15, INK, 'end')
    s.save(name, OUT)


def the_rooms():
    """The bytes come from room.mjs, which paints the stack and looks how much paint is gone."""
    subprocess.run(['sh', 'suya.sh'], cwd=lab(8), check=True, capture_output=True)
    said = subprocess.run(['node', 'room.mjs'], cwd=lab(8), check=True, capture_output=True, text=True).stdout
    assert '101 calls: 44264 bytes, or 130664 ' in said and '500 calls: 216632 bytes, or 647768 ' in said
    assert (ROOM - FIRST_CALL) // 1296 + 1 == 809
    some_room('wasm8-room-1.svg', 101, 432, 44264, '101 small calls fill 44,264 of the 1,048,576 bytes')
    some_room('wasm8-room-2.svg', 500, 1296, 647768, '500 heavy calls fill 647,768 of the 1,048,576 bytes')
    some_room('wasm8-room-3.svg', 809, 1296, FIRST_CALL + 1296 * 808, '809 heavy calls fill the whole room of 1,048,576 bytes, and 1,000 calls would go past its end', FIRST_CALL + 1296 * 999)


if __name__ == '__main__':
    build()
    for draw in (the_bytes, the_journey, the_wrap, the_sums, the_stack, the_total, the_days, the_loops, the_memory, the_four_bytes,
                 the_places, the_gap, the_addresses, the_glue, the_texts, the_race, the_crossings, the_ways, the_times,
                 the_doors, the_hosts, the_fuel, the_map, the_rooms):
        draw()
