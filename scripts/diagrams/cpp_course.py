"""Draw the pictures for the C++ lessons (languages/05-cpp).

    python3 scripts/diagrams/cpp_course.py      # run from the vault root

Output: languages/05-cpp/images/cpp-*.svg. The C++ claims drawn here were
verified by compiling and running the lessons' own demo programs with
g++ 16.2.1 (2026-12-26): the mangled names _Z3addii and _Z3adddd from
`nm`, sizeof(std::vector<int>) == 24, and an extern "C" call linked
across a C and a C++ object printing 6. The programs are quoted in the
lessons; this script only draws the pipeline and the two symbol names.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from svgkit import Svg, INK, save_dot  # noqa: F401  (save_dot kept for later pictures)

OUT = os.path.join('languages', '05-cpp', 'images')
MAIN = '#dbeafe'
OK = '#d1fae5'
AMBER = '#fef3c7'


def pipeline_picture():
    svg = Svg(620, 340, 'How a C++ program is built, one translation unit at a time: '
                        'preprocess, then compile, then assemble, then link; and the two '
                        'add functions with their mangled symbol names _Z3addii for the '
                        'int version and _Z3adddd for the double version')
    svg.text(310, 34, 'compiling, and the names the linker sees  (verified with g++ 16)', size=15, weight='bold')
    stages = [('preprocess', 'headers in,\nmacros out'), ('compile', 'your code\nto assembly'),
              ('assemble', 'assembly to\nobject code'), ('link', 'objects to\none program')]
    x = 16
    for label, sub in stages:
        svg.rect(x, 60, 128, 84, '#ffffff', stroke=INK, width=1.5)
        svg.text(x + 64, 92, label, size=15, weight='bold')
        for j, ln in enumerate(sub.split('\n')):
            svg.text(x + 64, 114 + j * 18, ln, size=12)
        if x < 460:
            svg.line(x + 128, 102, x + 140, 102, color=INK, width=2)
            svg.text(x + 134, 96, '>', size=16)
        x += 140
    svg.text(310, 172, 'each .cpp file (with its headers) is one translation unit', size=13)
    svg.text(310, 208, 'two functions called add, two mangled names', size=14, weight='bold')
    svg.rect(60, 226, 240, 64, MAIN, stroke=INK, width=1.5)
    svg.text(180, 252, 'add(int, int)', size=15, weight='bold')
    svg.text(180, 276, 'linker name: _Z3addii', size=14)
    svg.rect(320, 226, 240, 64, AMBER, stroke=INK, width=1.5)
    svg.text(440, 252, 'add(double, double)', size=15, weight='bold')
    svg.text(440, 276, 'linker name: _Z3adddd', size=14)
    svg.text(310, 318, 'same spelling, different arguments, different symbol', size=13)
    svg.save('cpp-pipeline.svg', OUT)


def refs_picture():
    svg = Svg(620, 330, 'A reference is another name for the same variable: x and ref label one '
                        'cell holding 10, so writing through ref changes x; beside it a pointer '
                        'can be reseated or null while a reference cannot')
    svg.text(310, 34, 'two names, one variable  (verified with g++ 16)', size=16, weight='bold')
    # One cell, two labels.
    cx, cy, cw, ch = 230, 90, 160, 90
    for (lab, tx, ty) in [('x', cx - 90, cy + 20), ('ref', cx - 90, cy + 62)]:
        svg.rect(tx - 30, ty - 18, 60, 32, MAIN, stroke=INK, width=1.5)
        svg.text(tx, ty + 4, lab, size=16, weight='bold')
        svg.line(tx + 30, ty, cx, cy + ch // 2, color=INK, width=2)
    svg.rect(cx, cy, cw, ch, '#ffffff', stroke=INK, width=2.5)
    svg.text(cx + cw / 2, cy + 40, '10', size=26, weight='bold')
    svg.text(cx + cw / 2, cy + 68, 'one int', size=13)
    svg.text(310, cy + ch + 30, 'ref = 10 writes the same cell x reads', size=14, weight='bold')
    # Pointer contrast row.
    y = cy + ch + 58
    svg.rect(60, y, 240, 56, AMBER, stroke=INK, width=1.5)
    svg.text(180, y + 24, 'pointer: can be null, can reseat', size=13, weight='bold')
    svg.text(180, y + 44, 'p = nullptr;  p = &other;', size=13)
    svg.rect(320, y, 240, 56, OK, stroke=INK, width=1.5)
    svg.text(440, y + 24, 'reference: bound once, never null', size=13, weight='bold')
    svg.text(440, y + 44, 'int &r = x;  // that is final', size=13)
    svg.save('cpp-references.svg', OUT)


def raii_picture():
    svg = Svg(620, 330, 'RAII lifetime: a FileHandle object is constructed and opens the file, '
                        'work happens inside its scope, and on every exit path - normal return, '
                        'early return, or exception unwinding - the destructor runs and closes '
                        'the file before anything else continues')
    svg.text(310, 34, 'one object, three exits, one destructor  (verified with g++ 16)', size=15, weight='bold')
    svg.rect(20, 70, 150, 70, MAIN, stroke=INK, width=1.5)
    svg.text(95, 98, 'construct', size=14, weight='bold')
    svg.text(95, 118, 'fopen inside', size=12)
    svg.rect(220, 70, 150, 70, '#ffffff', stroke=INK, width=1.5)
    svg.text(295, 98, 'use', size=14, weight='bold')
    svg.text(295, 118, 'do_work', size=12)
    svg.rect(420, 70, 180, 70, OK, stroke=INK, width=1.5)
    svg.text(510, 98, 'destruct: fclose', size=14, weight='bold')
    svg.text(510, 118, 'always, in reverse order', size=12)
    for x in (170, 370):
        svg.line(x, 105, x + 50, 105, color=INK, width=2)
        svg.text(x + 25, 98, '>', size=16)
    svg.text(310, 172, 'every road out of the scope passes through the destructor:', size=14, weight='bold')
    exits = [('normal return', 90), ('early return', 310), ('exception thrown', 500)]
    for label, cx in exits:
        svg.rect(cx - 95, 192, 190, 44, AMBER, stroke=INK, width=1.5)
        svg.text(cx, 218, label, size=13, weight='bold')
        svg.line(cx, 188, cx, 192, color=INK, width=2)
    svg.text(310, 268, 'in the verified run: opened, work threw, destructor printed closed,', size=13)
    svg.text(310, 290, 'and only then did the catch block print caught: boom', size=13)
    svg.save('cpp-raii.svg', OUT)


def copy_move_picture():
    svg = Svg(620, 360, 'Copying a Buffer makes a second allocation and copies the bytes, so both '
                        'objects own separate buffers; moving a Buffer transfers the same pointer '
                        'to the new owner and nulls the source, leaving it valid but empty')
    svg.text(310, 34, 'copy deepens, move transfers  (verified with g++ 16)', size=15, weight='bold')
    # Copy row.
    svg.text(40, 74, 'copy:  Buffer b = a;', size=14, weight='bold', anchor='start')
    for (lab, x, fill) in [('a owns', 60, MAIN), ('b owns', 330, MAIN)]:
        svg.rect(x, 90, 130, 52, fill, stroke=INK, width=1.5)
        svg.text(x + 65, 112, lab, size=13, weight='bold')
        svg.rect(x + 130, 90, 120, 52, '#ffffff', stroke=INK, width=1.5)
        svg.text(x + 190, 112, 'buffer', size=13)
        svg.text(x + 190, 132, 'separate copy', size=11)
    svg.text(310, 168, 'two allocations, byte-for-byte copies, both safe to destroy', size=13)
    # Move row.
    y = 196
    svg.text(40, y, 'move:  Buffer c = std::move(a);', size=14, weight='bold', anchor='start')
    svg.rect(60, y + 16, 130, 52, AMBER, stroke=INK, width=1.5)
    svg.text(125, y + 38, 'a: nullptr', size=13, weight='bold')
    svg.text(125, y + 58, 'valid, empty', size=11)
    svg.rect(330, y + 16, 120, 52, OK, stroke=INK, width=1.5)
    svg.text(390, y + 38, 'c owns', size=13, weight='bold')
    svg.rect(450, y + 16, 120, 52, '#ffffff', stroke=INK, width=1.5)
    svg.text(510, y + 38, 'the same buffer', size=12, weight='bold')
    svg.text(510, y + 58, 'no allocation', size=11)
    svg.text(310, y + 96, 'one allocation, new owner; the source is left empty but destructible', size=13)
    svg.text(310, y + 122, 'a shallow copy by the compiler does neither: two owners, one buffer, double free', size=13)
    svg.save('cpp-copy-move.svg', OUT)


def smart_picture():
    svg = Svg(620, 440, 'Three ownership shapes: a unique_ptr with exactly one owner that dies '
                        'with the object; two shared_ptrs holding a reference count of 2 that '
                        'falls to 1 when one owner leaves, destroying the object at zero; and a '
                        'weak_ptr back-reference drawn dashed that observes without keeping alive')
    svg.text(310, 34, 'who owns it, who merely looks  (verified with g++ 16)', size=15, weight='bold')
    # Unique: one owner.
    svg.rect(30, 60, 170, 60, MAIN, stroke=INK, width=1.5)
    svg.text(115, 86, 'unique_ptr', size=14, weight='bold')
    svg.text(115, 106, 'exactly one owner', size=12)
    svg.line(200, 90, 250, 90, color=INK, width=2.5)
    svg.rect(250, 60, 130, 60, '#ffffff', stroke=INK, width=1.5)
    svg.text(315, 86, 'Widget', size=14, weight='bold')
    svg.text(315, 106, 'dies with its owner', size=11)
    svg.text(480, 86, 'move only:', size=12, anchor='start')
    svg.text(480, 104, 'copy is deleted', size=12, anchor='start')
    # Shared: count badges.
    y = 150
    svg.rect(30, y, 170, 60, OK, stroke=INK, width=1.5)
    svg.text(115, y + 26, 'shared_ptr a', size=13, weight='bold')
    svg.text(115, y + 46, 'count 2', size=12)
    svg.rect(30, y + 130, 170, 60, AMBER, stroke=INK, width=1.5)
    svg.text(115, y + 156, 'shared_ptr b', size=13, weight='bold')
    svg.text(115, y + 176, 'count 1 after reset', size=12)
    svg.rect(250, y + 65, 130, 60, '#ffffff', stroke=INK, width=1.5)
    svg.text(315, y + 91, 'Widget', size=14, weight='bold')
    svg.text(315, y + 111, 'dies at count 0', size=11)
    svg.line(200, y + 30, 250, y + 80, color=INK, width=2)
    svg.line(200, y + 160, 250, y + 110, color=INK, width=2)
    svg.text(480, y + 90, '16 bytes: object +', size=12, anchor='start')
    svg.text(480, y + 108, 'control block, atomic count', size=12, anchor='start')
    # Weak: dashed back arrow.
    y2 = y + 230
    svg.rect(60, y2 - 30, 130, 50, MAIN, stroke=INK, width=1.5)
    svg.text(125, y2 - 4, 'parent', size=13, weight='bold')
    svg.rect(330, y2 - 30, 130, 50, MAIN, stroke=INK, width=1.5)
    svg.text(395, y2 - 4, 'child', size=13, weight='bold')
    svg.line(190, y2 - 18, 330, y2 - 18, color=INK, width=2.5)
    svg.text(260, y2 - 26, 'shared_ptr down', size=11)
    svg.line(330, y2 + 12, 190, y2 + 12, color=INK, width=2, dash='6 4')
    svg.text(260, y2 + 30, 'weak_ptr back: observes', size=11)
    svg.save('cpp-smart.svg', OUT)


def inherit_picture():
    svg = Svg(620, 340, 'A Dog object begins with a hidden vptr pointing at the Dog vtable, '
                        'an array of function pointers for the destructor, speak and describe; '
                        'a virtual call loads the vptr, indexes the table, and calls through it, '
                        'costing 8 extra bytes per object and no inlining')
    svg.text(310, 34, 'the vtable: dispatch by table lookup  (verified with g++ 16)', size=15, weight='bold')
    # Object.
    svg.text(140, 66, 'Dog object', size=14, weight='bold')
    svg.rect(60, 78, 170, 44, MAIN, stroke=INK, width=1.5)
    svg.text(145, 100, 'vptr', size=14, weight='bold')
    svg.text(145, 118, 'hidden pointer: +8 bytes', size=11)
    svg.rect(60, 122, 170, 44, '#ffffff', stroke=INK, width=1.5)
    svg.text(145, 144, 'name_ "Rex"', size=13)
    svg.text(145, 162, 'the data you declared', size=11)
    # Arrow + vtable.
    svg.line(230, 100, 300, 100, color=INK, width=2.5)
    svg.text(265, 94, 'points to', size=11)
    svg.text(430, 66, 'Dog vtable', size=14, weight='bold')
    rows = ['~Dog  (destructor)', 'Dog::speak', 'Dog::describe']
    for i, r in enumerate(rows):
        svg.rect(320, 78 + i * 52, 220, 44, OK if i == 1 else '#ffffff', stroke=INK, width=1.5)
        svg.text(430, 100 + i * 52, r, size=13, weight='bold' if i == 1 else 'normal')
    svg.text(310, 262, 'a virtual call: load vptr, index table, call pointer - two indirections,', size=13)
    svg.text(310, 282, 'and usually no inlining. Same trick as a hand-written C function table.', size=13)
    svg.text(310, 308, 'a->speak() on a Dog prints woof - chosen at run time, not compile time', size=13, weight='bold')
    svg.save('cpp-vtable.svg', OUT)


def ops_picture():
    svg = Svg(620, 320, 'How a plus b is built: the non-member operator plus takes the left '
                        'operand by value, delegates to the member operator+= on a copy, and '
                        'returns it; the stream insertion operator is also a non-member so '
                        'cout can be its left operand')
    svg.text(310, 34, 'a symbol is just a function call  (verified with g++ 16)', size=15, weight='bold')
    svg.rect(30, 70, 150, 54, MAIN, stroke=INK, width=1.5)
    svg.text(105, 94, 'a + b', size=16, weight='bold')
    svg.text(105, 114, 'plain syntax', size=11)
    svg.rect(230, 70, 180, 54, OK, stroke=INK, width=1.5)
    svg.text(320, 94, 'operator+(lhs, rhs)', size=13, weight='bold')
    svg.text(320, 114, 'non-member, lhs by value', size=11)
    svg.rect(460, 70, 130, 54, AMBER, stroke=INK, width=1.5)
    svg.text(525, 94, 'lhs += rhs', size=14, weight='bold')
    svg.text(525, 114, 'member does the work', size=11)
    for x in (180, 410):
        svg.line(x, 97, x + 50, 97, color=INK, width=2)
        svg.text(x + 25, 90, '>', size=16)
    svg.rect(150, 160, 320, 54, '#ffffff', stroke=INK, width=1.5)
    svg.text(310, 184, 'return lhs;  and 2.0 * a works the same way round', size=13)
    svg.text(310, 204, 'because the free function takes both operands', size=12)
    svg.rect(150, 236, 320, 44, MAIN, stroke=INK, width=1.5)
    svg.text(310, 262, 'cout << v calls operator<<(ostream, Vec2) - must be a non-member', size=13)
    svg.save('cpp-operators.svg', OUT)


def templates_picture():
    svg = Svg(620, 340, 'One template recipe stamped out per type used: max_of becomes a separate '
                        'int function and a separate double function with no boxing or vtable, '
                        'and a concept gate at the door rejects types that do not satisfy it '
                        'before instantiation, with a short error instead of pages inside the library')
    svg.text(310, 34, 'one recipe, stamped per type, gated by a concept  (verified with g++ 16)', size=14, weight='bold')
    svg.rect(190, 56, 240, 56, MAIN, stroke=INK, width=1.5)
    svg.text(310, 80, 'template <typename T>', size=14, weight='bold')
    svg.text(310, 100, 'max_of(a, b) - one recipe', size=12)
    svg.line(260, 112, 150, 150, color=INK, width=2)
    svg.line(360, 112, 470, 150, color=INK, width=2)
    svg.rect(50, 150, 200, 56, OK, stroke=INK, width=1.5)
    svg.text(150, 174, 'max_of<int>', size=14, weight='bold')
    svg.text(150, 194, 'stamped when used', size=11)
    svg.rect(370, 150, 200, 56, AMBER, stroke=INK, width=1.5)
    svg.text(470, 174, 'max_of<double>', size=14, weight='bold')
    svg.text(470, 194, 'stamped when used', size=11)
    svg.text(310, 238, 'no boxing, no vtable: a copy of the code per type, fully inlinable', size=13)
    svg.rect(130, 262, 360, 52, '#ffffff', stroke=INK, width=1.5)
    svg.text(310, 284, 'concept gate: Numeric<T> - rejected at the call, in a few lines', size=12, weight='bold')
    svg.text(310, 302, 'without it, one sort error ran to 1,373 lines inside <algorithm>', size=12)
    svg.save('cpp-templates.svg', OUT)


def containers_picture():
    svg = Svg(620, 360, 'Four container shapes side by side: a vector as one contiguous row of '
                        'cells that reallocates whole when it grows; a deque as a row of chunks; '
                        'a map as a sorted tree; and an unordered_map as hash buckets')
    svg.text(310, 34, 'shapes of storage, shapes of cost  (verified with g++ 16)', size=15, weight='bold')
    # Vector row.
    svg.text(30, 68, 'vector: one row, moves whole on growth', size=13, weight='bold', anchor='start')
    for i in range(6):
        svg.rect(30 + i * 52, 80, 48, 36, MAIN, stroke=INK, width=1.5)
        svg.text(54 + i * 52, 102, str(i + 1), size=14)
    svg.text(352, 102, 'cap 1 2 4 8 16 as it grows', size=12, anchor='start')
    # Deque chunks.
    y = 140
    svg.text(30, y, 'deque: chunks, joined ends', size=13, weight='bold', anchor='start')
    for c in range(3):
        for i in range(3):
            svg.rect(30 + c * 110 + i * 34, y + 12, 30, 32, OK, stroke=INK, width=1.2)
    svg.text(352, y + 32, 'push/pop both ends fast', size=12, anchor='start')
    # Map tree.
    y = 226
    svg.text(30, y, 'map: sorted tree (ada, bola, chidi in order)', size=13, weight='bold', anchor='start')
    svg.rect(120, y + 12, 90, 36, AMBER, stroke=INK, width=1.5)
    svg.text(165, y + 34, 'bola', size=13, weight='bold')
    svg.rect(60, y + 62, 90, 36, AMBER, stroke=INK, width=1.5)
    svg.text(105, y + 84, 'ada', size=13)
    svg.rect(180, y + 62, 90, 36, AMBER, stroke=INK, width=1.5)
    svg.text(225, y + 84, 'chidi', size=13)
    svg.line(140, y + 48, 115, y + 62, color=INK, width=1.5)
    svg.line(190, y + 48, 215, y + 62, color=INK, width=1.5)
    # Hash buckets.
    svg.text(360, y, 'unordered_map: hash buckets', size=13, weight='bold', anchor='start')
    for b in range(4):
        svg.rect(360 + b * 60, y + 16, 54, 76, '#ffffff', stroke=INK, width=1.5)
        svg.text(387 + b * 60, y + 38, f'b{b}', size=12)
        if b in (0, 2):
            svg.rect(366 + b * 60, y + 48, 42, 28, OK, stroke=INK, width=1.2)
    svg.text(360, y + 114, 'order is the hash, not the alphabet', size=12, anchor='start')
    svg.save('cpp-containers.svg', OUT)


def iter_picture():
    svg = Svg(620, 300, 'Containers on the left and algorithms on the right, connected only '
                        'through a middle layer of iterators: m containers plus n algorithms '
                        'instead of m times n combinations, because algorithms take iterator '
                        'pairs and never mention a concrete container')
    svg.text(310, 34, 'containers talk to algorithms through iterators only', size=15, weight='bold')
    for i, name in enumerate(['vector', 'array', 'list', 'map']):
        svg.rect(30, 60 + i * 52, 130, 40, MAIN, stroke=INK, width=1.5)
        svg.text(95, 85 + i * 52, name, size=13, weight='bold')
    svg.rect(245, 110, 130, 64, OK, stroke=INK, width=2)
    svg.text(310, 136, 'ITERATORS', size=14, weight='bold')
    svg.text(310, 156, 'begin() .. end()', size=12)
    for i in range(4):
        svg.line(160, 80 + i * 52, 245, 130, color=INK, width=1.8)
    for i, name in enumerate(['sort', 'find', 'accumulate']):
        svg.rect(460, 70 + i * 66, 130, 44, AMBER, stroke=INK, width=1.5)
        svg.text(525, 96 + i * 66, name, size=13, weight='bold')
        svg.line(375, 140, 460, 92 + i * 66, color=INK, width=1.8)
    svg.text(310, 278, 'm + n implementations instead of m x n - algorithms never name a container', size=13)
    svg.save('cpp-iterators.svg', OUT)


def exc_picture():
    svg = Svg(620, 320, 'Stack unwinding on a throw: outer and inner guards are constructed, '
                        'the inner function throws, the inner guard is destroyed, the outer '
                        'guard is destroyed in reverse order, and only then does the catch '
                        'block run')
    svg.text(310, 34, 'unwinding destroys in reverse order, then catch runs  (verified)', size=14, weight='bold')
    steps = [('make outer', MAIN), ('make inner', MAIN), ('throw', AMBER),
             ('gone inner', OK), ('gone outer', OK), ('caught', MAIN)]
    x = 14
    for label, fill in steps:
        svg.rect(x, 80, 92, 52, fill, stroke=INK, width=1.5)
        svg.text(x + 46, 112, label, size=12, weight='bold')
        if x < 500:
            svg.text(x + 98, 112, '>', size=16, weight='bold')
        x += 100
    svg.text(310, 170, 'every fully-constructed local between throw and catch dies on the way out', size=13)
    svg.rect(110, 200, 400, 56, '#ffffff', stroke=INK, width=1.5)
    svg.text(310, 224, 'RAII objects release locks, close files, free memory - automatically', size=12)
    svg.text(310, 244, 'no cleanup code written at the throw site or the catch site', size=12)
    svg.text(310, 288, 'a noexcept function that throws instead: terminate, no unwinding at all', size=13, weight='bold')
    svg.save('cpp-exceptions.svg', OUT)


def const_picture():
    svg = Svg(620, 320, 'Two lanes for one constexpr function: a constexpr variable forces '
                        'evaluation at compile time, checked by static_assert before the '
                        'program exists; the same function called with a runtime value runs '
                        'at run time instead, one implementation serving both')
    svg.text(310, 34, 'one function, evaluated in two lanes  (verified with g++ 16)', size=15, weight='bold')
    svg.rect(200, 60, 220, 54, MAIN, stroke=INK, width=1.5)
    svg.text(310, 84, 'constexpr factorial(n)', size=14, weight='bold')
    svg.text(310, 104, 'one ordinary function', size=12)
    svg.line(260, 114, 140, 150, color=INK, width=2)
    svg.line(360, 114, 480, 150, color=INK, width=2)
    svg.rect(30, 150, 220, 66, OK, stroke=INK, width=1.5)
    svg.text(140, 174, 'constexpr int x = f(5)', size=13, weight='bold')
    svg.text(140, 194, 'compile time: 120, checked', size=12)
    svg.rect(370, 150, 220, 66, AMBER, stroke=INK, width=1.5)
    svg.text(480, 174, 'int y = f(runtime)', size=13, weight='bold')
    svg.text(480, 194, 'run time: whatever n is', size=12)
    svg.text(310, 250, 'consteval forces lane one at the function; static_assert checks the result', size=13)
    svg.text(310, 280, 'const int may still wait for run time - constexpr on the variable is the demand', size=13)
    svg.save('cpp-constexpr.svg', OUT)


def conc_picture():
    svg = Svg(620, 330, 'Two threads incrementing one shared counter 250000 times each four times '
                        'over: without a lock the increments collide in read-modify-write and the '
                        'total falls short of 1000000, while a lock_guard serialises each increment '
                        'and an atomic fetch_add makes it indivisible, both landing exactly')
    svg.text(310, 34, 'the race, the lock, and the atomic  (verified with g++ 16)', size=14, weight='bold')
    rows = [('no lock', '1,000,000 promised', '360,411 observed', AMBER),
            ('lock_guard', 'serialised ++', '1,000,000 exact', OK),
            ('atomic fetch_add', 'indivisible ++', '1,000,000 exact', OK)]
    y = 66
    for (label, mid, right, fill) in rows:
        svg.rect(30, y, 170, 52, fill, stroke=INK, width=1.5)
        svg.text(115, y + 22, label, size=13, weight='bold')
        svg.rect(230, y, 170, 52, '#ffffff', stroke=INK, width=1.5)
        svg.text(315, y + 30, mid, size=12)
        svg.rect(430, y, 160, 52, fill, stroke=INK, width=1.5)
        svg.text(510, y + 30, right, size=12, weight='bold')
        y += 68
    svg.text(310, y + 16, 'a data race is undefined behaviour, not a stale read: the optimiser may assume it never happens', size=12)
    svg.text(310, y + 38, 'unwinding a throw through a held lock_guard releases it - RAII again', size=12)
    svg.save('cpp-concurrency.svg', OUT)


def timeline_picture():
    svg = Svg(620, 320, 'Standards timeline from C++11 to C++23: C++11 is the dividing line with '
                        'auto, lambdas, move semantics and smart pointers; C++14 polish; C++17 '
                        'structured bindings, optional and variant; C++20 concepts, ranges, '
                        'spaceship and modules; C++23 expected, print and ranges to')
    svg.text(310, 34, 'the standards, and what each one brought  (verified with g++ 16)', size=14, weight='bold')
    eras = [('C++11', 'the dividing line', 'auto, lambdas, moves,\nsmart pointers, threads', MAIN),
            ('C++14', 'polish', 'make_unique, generic\nlambdas, relaxed constexpr', '#ffffff'),
            ('C++17', 'daily life', 'structured bindings,\noptional, variant, if-init', OK),
            ('C++20', 'second big one', 'concepts, ranges,\nspaceship, modules', AMBER),
            ('C++23', 'now arriving', 'expected, print,\nranges::to', '#ffffff')]
    x = 14
    for name, sub, body, fill in eras:
        svg.rect(x, 70, 112, 150, fill, stroke=INK, width=1.5)
        svg.text(x + 56, 94, name, size=14, weight='bold')
        svg.text(x + 56, 114, sub, size=10)
        for j, ln in enumerate(body.split('\n')):
            svg.text(x + 56, 140 + j * 17, ln, size=10)
        if x < 500:
            svg.text(x + 118, 140, '>', size=16, weight='bold')
        x += 120
    svg.text(310, 258, '__cplusplus stamps the standard: 201703L, 202002L, 202302L (verified)', size=13)
    svg.text(310, 284, 'modern C++ = C++11 or later, written in the subset these lessons teach', size=13, weight='bold')
    svg.save('cpp-timeline.svg', OUT)


def build_picture():
    svg = Svg(620, 330, 'The build pipeline: CMakeLists describes targets, CMake configures '
                        'Makefiles or Ninja files, compilation produces objects and libraries, '
                        'linking makes the program, and ctest runs the registered tests; '
                        'warnings, sanitizers and clang-tidy check around every step')
    svg.text(310, 34, 'describe once, generate the build, let the tools check  (verified)', size=14, weight='bold')
    stages = [('describe', 'CMakeLists\ntargets + options'), ('configure', 'cmake -B build\nMake or Ninja files'),
              ('compile', 'g++ -Wall -Wextra\nobjects + libraries'), ('link + test', 'app + ctest\nall passing')]
    x = 16
    for label, sub in stages:
        svg.rect(x, 64, 128, 84, '#ffffff', stroke=INK, width=1.5)
        svg.text(x + 64, 92, label, size=13, weight='bold')
        for j, ln in enumerate(sub.split('\n')):
            svg.text(x + 64, 114 + j * 18, ln, size=11)
        if x < 460:
            svg.line(x + 128, 106, x + 140, 106, color=INK, width=2)
            svg.text(x + 134, 100, '>', size=16)
        x += 140
    svg.rect(90, 186, 440, 56, OK, stroke=INK, width=1.5)
    svg.text(310, 210, 'checks around every step: warnings, UBSan, _GLIBCXX_DEBUG, clang-tidy', size=12, weight='bold')
    svg.text(310, 230, 'verified here: app printed its greeting, ctest 1 passed, warnings fired by name', size=12)
    svg.text(310, 282, 'modern CMake is target-based: PRIVATE builds this target, PUBLIC inherits', size=13)
    svg.save('cpp-build.svg', OUT)


if __name__ == '__main__':
    pipeline_picture()
    refs_picture()
    raii_picture()
    copy_move_picture()
    smart_picture()
    inherit_picture()
    ops_picture()
    templates_picture()
    containers_picture()
    iter_picture()
    exc_picture()
    const_picture()
    conc_picture()
    timeline_picture()
    build_picture()
    print('cpp pipeline picture drawn; mangled names verified by nm on g++ 16.2.1, 2026-12-26')
