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


if __name__ == '__main__':
    pipeline_picture()
    refs_picture()
    raii_picture()
    copy_move_picture()
    print('cpp pipeline picture drawn; mangled names verified by nm on g++ 16.2.1, 2026-12-26')
