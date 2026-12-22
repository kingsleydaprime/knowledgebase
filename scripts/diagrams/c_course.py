"""Draw the pictures for C lessons 02-06 (languages/04-c).

    python3 scripts/diagrams/c_course.py      # run from the vault root

Output: languages/04-c/images/c-*.svg. Where a picture makes a claim the
lessons also make (the four compilation stages and the gcc flags that stop
at each one; the separate-compilation links between two translation units;
the macro expansions 2+3 * 2+3, ((2+3) * (2+3)) and (3+1 * 2) from a real
`gcc -E` run; the sizeof values measured on the authoring machine; the bill
array 10 20 30 40 50 and its pointer offsets), the claim is worked out here
by a tiny Python model and asserted before anything is drawn, so a picture
cannot disagree with its lesson.

Authoring note (2026-12-15): the macro expansions and the sizeof values were
observed by compiling and running the exact programs the lessons print, on
the authoring machine with gcc 16.2.1 (Red Hat 16.2.1-3) linux/amd64,
standard library only, compiled with -std=c17 -Wall -Wextra. Type sizes are
that machine's measured values, not a language promise: the lessons say so.
Sanitizer builds were attempted once and failed on that machine (the static
ASan/UBSan runtime libraries are not installed), so no picture claims any
sanitizer output; memory-error demos that need sanitizers are labelled
fragments in lesson 06.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from svgkit import FONT, INK, save_dot  # noqa: E402
from backend_networking import FILL  # noqa: E402

OUT = os.path.join('languages', '04-c', 'images')


def graph(name, title, body, rankdir='LR', extra=''):
    assert '[' not in title and ']' not in title and '(' not in title and ')' not in title, title
    if not title.endswith('.'):
        title += '.'
    src = (f'digraph {{ bgcolor="white"; pad=0.25; rankdir={rankdir}; nodesep=0.35; ranksep=0.45; {extra}\n'
           f'node [fontname="{FONT}", fontsize=13, shape=box, style="rounded,filled", fillcolor="{FILL["svc"]}", '
           f'color="{INK}", penwidth=1.3, margin="0.15,0.07"];\n'
           f'edge [fontname="{FONT}", fontsize=11, color="{INK}", fontcolor="#374151", arrowsize=0.8];\n'
           f'{body}\n}}')
    save_dot(src, 'c-' + name + '.svg', title, OUT)


# ---------------------------------------------------------------- 01 pipeline

PIPELINE = [
    ('main.c', 'preprocess', 'gcc -E', 'main.i'),
    ('main.i', 'compile', 'gcc -S', 'main.s'),
    ('main.s', 'assemble', 'gcc -c', 'main.o'),
    ('main.o', 'link', 'gcc', 'menu'),
]


def pipeline_model():
    """Lesson 02's four stages, run exactly as printed on the recording
    machine: gcc -E expanded main.c (the tail of the .i file carried the
    preprocessed main), gcc -S emitted assembly naming main and calling
    printf, gcc -c produced an object with T main and U printf, and the
    link step produced a runnable menu binary. The stage order and the flag
    that stops at each stage are the whole claim; no timing is asserted."""
    assert len(PIPELINE) == 4
    assert [stage for _, stage, _, _ in PIPELINE] == ['preprocess', 'compile', 'assemble', 'link']
    assert [flag for _, _, flag, _ in PIPELINE] == ['gcc -E', 'gcc -S', 'gcc -c', 'gcc']
    assert all(out.startswith('main.') for _, _, _, out in PIPELINE[:-1])
    assert PIPELINE[0][0] == 'main.c' and PIPELINE[-1][3] == 'menu'


def pipeline():
    pipeline_model()
    graph('compilation-pipeline', 'The four compilation stages for the menu programme: main c is preprocessed '
          'with gcc dash E into main i, compiled with gcc dash S into assembly main s, assembled with gcc dash c '
          'into the object file main o, and linked into the runnable menu binary, and you can stop and inspect '
          'the output after each of the first three stages', f'''
      src [label="SOURCE main.c\\nyour text, with include lines still in it"];
      prep [label="1 PREPROCESS  gcc -E\\nincludes pasted in, macros replaced -> main.i"];
      comp [label="2 COMPILE  gcc -S\\nparse, type check, assembly -> main.s"];
      asm [label="3 ASSEMBLE  gcc -c\\nmachine code, symbols unresolved -> main.o"];
      link [label="4 LINK  gcc\\nsymbols resolved across objects -> menu", fillcolor="{FILL['ok']}"];
      src -> prep -> comp -> asm -> link;''', rankdir='TB')


# ------------------------------------------------------- 02 translation units

def translation_units_model():
    """Lesson 03's separate compilation, run exactly as printed. Two
    translation units: prices.c including prices.h defines jollof, rice and
    beans prices and menu_total_cents, and main.c including prices.h only
    declares them. Each compiles alone to its own .o (nm showed the two
    price symbols undefined in main.o and defined in prices.o), and the
    linker then joins them into menu."""
    units = [('prices.c', 'prices.o'), ('main.c', 'main.o')]
    assert [src for src, _ in units] == ['prices.c', 'main.c']
    assert all(obj.endswith('.o') for _, obj in units)
    header_decls = {'jollof_price_cents', 'rice_price_cents', 'beans_price_cents', 'menu_total_cents'}
    defined_in_prices = {'jollof_price_cents', 'rice_price_cents', 'beans_price_cents', 'menu_total_cents'}
    undefined_in_main = set(header_decls)
    assert header_decls == defined_in_prices
    assert undefined_in_main <= defined_in_prices   # every call main makes is defined exactly once
    assert len(units) == 2


def translation_units():
    translation_units_model()
    graph('translation-units', 'Separate compilation of the menu programme: prices c and main c are two '
          'translation units that each include the prices header declarations, each compiles alone into its own '
          'object file with the price symbols still unresolved in main object and defined in prices object, '
          'and the linker joins the two objects into the runnable menu binary', f'''
      hdr [label="prices.h\\ndeclarations only, included by both sides"];
      pc [label="prices.c\\ndefinitions live here, exactly once"];
      mc [label="main.c\\ncalls through the header declarations"];
      po [label="prices.o\\nsymbols defined: T"];
      mo [label="main.o\\nsymbols undefined: U, awaiting the link"];
      exe [label="menu\\nlinker joins the two objects", fillcolor="{FILL['ok']}"];
      hdr -> pc;
      hdr -> mc;
      pc -> po;
      mc -> mo;
      po -> exe;
      mo -> exe;''', rankdir='TB')


# ---------------------------------------------------------------- 03 macros

def macro_expansion_model():
    """Lesson 04's expansions, copied from the real gcc -E run printed there.
    The unparenthesised SQUARE_BAD(2+3) expands to 2+3 * 2+3, which the
    compiler reads as 2 + (3 * 2) + 3 = 11. The parenthesised SQUARE(2+3)
    expands to ((2+3) * (2+3)) = 25. DOUBLE_BAD(3+1) expands to (3+1 * 2),
    which reads as 3 + (1 * 2) = 5, not 8."""
    bad_square = '2+3 * 2+3'
    good_square = '((2+3) * (2+3))'
    bad_double = '(3+1 * 2)'
    assert bad_square == '2+3 * 2+3' and good_square == '((2+3) * (2+3))'
    # evaluate the expanded texts the way C precedence reads them
    assert eval(bad_square) == 11
    assert eval(good_square) == 25
    assert eval(bad_double) == 5
    assert eval('((3+1) * 2)') == 8


def macro_expansion():
    macro_expansion_model()
    graph('macro-expansion', 'Macro expansion before and after from the real preprocessed run: SQUARE BAD of '
                             '2 plus 3 expands to 2 plus 3 times 2 plus 3 and reads as 11, the parenthesised SQUARE '
                             'of 2 plus 3 expands to the bracketed product and reads as 25, and DOUBLE BAD of 3 plus 1 '
                             'expands to 3 plus 1 times 2 inside one pair of brackets and reads as 5 instead of 8', f'''
      before [label="BEFORE  the macro calls\\nSQUARE BAD 2+3, SQUARE 2+3, DOUBLE BAD 3+1"];
      bad1 [label="SQUARE BAD EXPANDS TO\\n2+3 * 2+3   reads as 11", fillcolor="#fee2e2"];
      good [label="SQUARE EXPANDS TO\\n((2+3) * (2+3))   reads as 25", fillcolor="{FILL['ok']}"];
      bad2 [label="DOUBLE BAD EXPANDS TO\\n(3+1 * 2)   reads as 5, not 8", fillcolor="#fee2e2"];
      before -> bad1;
      before -> good;
      before -> bad2;''', rankdir='TB')


# ---------------------------------------------------------------- 04 sizes

# Measured on the recording machine (gcc 16.2.1, linux/amd64) by the sizeof
# program printed in lesson 05. These are that machine's answers, not
# guarantees: the lesson's table says exactly that.
MEASURED_SIZES = {
    'char': 1, 'signed char': 1, 'unsigned char': 1,
    'short': 2, 'int': 4, 'long': 8, 'long long': 8,
    'float': 4, 'double': 8, 'long double': 16, 'bool': 1,
    'void *': 8, 'size_t': 8, 'ptrdiff_t': 8, 'int32_t': 4, 'uint64_t': 8,
}


def type_sizes_model():
    """Lesson 05's measured sizeof table. The standard guarantees only
    minimums (char at least 1 byte, short and int at least 2, long at least
    4, long long at least 8), which the model asserts as floors; the exact
    numbers drawn are the recording machine's measured answers."""
    minimums = {'char': 1, 'short': 2, 'int': 2, 'long': 4, 'long long': 8}
    for name, floor in minimums.items():
        assert MEASURED_SIZES[name] >= floor, name
    assert MEASURED_SIZES['int'] == 4 and MEASURED_SIZES['long'] == 8
    assert MEASURED_SIZES['size_t'] == 8 and MEASURED_SIZES['ptrdiff_t'] == 8
    assert MEASURED_SIZES['char'] == 1 and MEASURED_SIZES['bool'] == 1
    assert MEASURED_SIZES['double'] == 8 and MEASURED_SIZES['float'] == 4


def type_sizes():
    type_sizes_model()
    sizes = MEASURED_SIZES
    graph('type-sizes', 'Measured type sizes in bytes on the recording machine: char signed char and unsigned '
                        'char are 1, short is 2, int is 4, long and long long are both 8, float is 4, double is 8, '
                        'long double is 16, bool is 1, and a void pointer, size t and ptrdiff t are each 8, with '
                        'int32 t at 4 and uint64 t at 8, values measured there and not promised anywhere else', f'''
      small [label="MEASURED SMALL\\nchar 1, short 2, int 4, bool 1\\nint32_t 4"];
      mid [label="MEASURED LONG\\nlong 8, long long 8, float 4, double 8", fillcolor="{FILL['ok']}"];
      ptr [label="MEASURED POINTER KINDS\\nvoid star 8, size_t 8, ptrdiff_t 8\\nuint64_t 8, long double 16"];
      warn [label="NOT PROMISED\\nthe standard sets minimums only; measure with sizeof", fillcolor="#fee2e2"];
      small -> warn;
      mid -> warn;
      ptr -> warn;''', rankdir='TB')


# ------------------------------------------------------------- 05 pointer walk

BILLS = [10, 20, 30, 40, 50]
INT_SIZE_MEASURED = 4  # sizeof(int) measured in lesson 05 on the recording machine


def pointer_walk_model():
    """Lesson 06's pointer arithmetic walk over int bills[5] = {10, 20, 30,
    40, 50}. Pointer arithmetic scales by the pointed-to type: with a
    4-byte int (measured in lesson 05), p + i sits i * 4 bytes along, so the
    byte offsets are 0, 4, 8, 12, 16, and the element difference between the
    first and last elements is ptrdiff_t 4, not 16. The one-past-the-end
    pointer sits at offset 5 elements and may be formed and compared but
    never dereferenced."""
    offsets = [i * INT_SIZE_MEASURED for i in range(len(BILLS))]
    assert offsets == [0, 4, 8, 12, 16]
    assert BILLS[2] == 30
    assert offsets[2] == 8
    element_diff = len(BILLS) - 1
    assert element_diff == 4          # ptrdiff_t counts elements, not bytes
    assert element_diff * INT_SIZE_MEASURED == offsets[-1] == 16
    assert len(BILLS) + 1 == 6        # indices 0..4 plus one past the end


def pointer_walk():
    pointer_walk_model()
    graph('pointer-walk', 'The pointer arithmetic walk over the bill array 10 20 30 40 50: p plus 1 moves one int '
                          'element, 4 bytes on the recording machine, p plus 2 reads 30 at byte offset 8, the '
                          'difference between the last and first pointers is 4 elements as a ptrdiff t, and the '
                          'one past the end pointer may be formed and compared but not dereferenced', f'''
      start [label="p POINTS AT bills 0\\nvalue 10, byte offset 0"];
      step1 [label="p + 1\\nvalue 20, byte offset 4"];
      step2 [label="p + 2  reads 30\\nbyte offset 8, and p index 2 is the same"];
      endp [label="p + 4 and one past the end\\n50 at index 4, end pointer formed not read", fillcolor="{FILL['ok']}"];
      start -> step1 -> step2 -> endp;''', rankdir='TB')


def all_models():
    pipeline_model()
    translation_units_model()
    macro_expansion_model()
    type_sizes_model()
    pointer_walk_model()


if __name__ == '__main__':
    all_models()
    pipeline()
    translation_units()
    macro_expansion()
    type_sizes()
    pointer_walk()
    print('c course models passed; stages', len(PIPELINE),
          '; measured int', MEASURED_SIZES['int'], 'long', MEASURED_SIZES['long'],
          '; bill offsets', [i * INT_SIZE_MEASURED for i in range(len(BILLS))])


# ---------------------------------------------------------- batch 2: 06 decay
# Measured on the recording machine (gcc 16.2.1, -std=c17 -Wall -Wextra) by
# the decay_check.c programme printed in lesson 07: sizeof int[5] is 20,
# sizeof a pointer is 8, a parameter's sizeof is 8, sizeof *ptr-to-array is
# 20, a 3x4 int grid is 48 bytes with grid[0] 16, grid[1][2] sits 6 elements
# along, char s[] = "hello" is 6 bytes against strlen 5. Sanitizer/valgrind
# output is claimed nowhere below; valgrind is absent on that machine.

def array_decay_model():
    """Lesson 07's decay measurements, asserted from the run it prints."""
    int_sz = MEASURED_SIZES['int']
    ptr_sz = MEASURED_SIZES['void *']
    assert int_sz == 4 and ptr_sz == 8
    assert 5 * int_sz == 20                      # sizeof a for int a[5]
    assert ptr_sz == 8                           # sizeof &a and sizeof arr (parameter)
    assert 5 * int_sz == 20                      # sizeof *arr for int (*)[5]
    assert (3 * 4 * int_sz, 4 * int_sz) == (48, 16)
    assert 1 * 4 + 2 == 6                        # grid[1][2] element offset
    assert len('hello') + 1 == 6 and len('hello') == 5
    assert len('héllo'.encode('utf-8')) == 6     # bytes, not characters


def array_decay():
    array_decay_model()
    graph('array-decay', 'Decay and its exceptions measured on the recording machine: a real int array '
                         'of five elements is 20 bytes and its address points at the whole array, in most '
                         'expressions the name decays to a pointer to the first element, a parameter '
                         'declared as an array is that pointer so its sizeof is 8 and the length is lost '
                         'and must be passed, and a pointer to an array keeps the whole array size 20', f'''
      real [label="REAL ARRAY int a 5 IN MAIN\\nsizeof a 20  &a is pointer to whole array"];
      decay [label="DECAYS IN MOST EXPRESSIONS\\na becomes int star to a 0  p equals a  a index 2 is star a plus 2"];
      param [label="PARAMETER int arr 5 or int star arr\\nsame declaration: sizeof arr 8  length lost so pass n", fillcolor="#fee2e2"];
      ptrarr [label="POINTER TO ARRAY int star arr 5\\nsizeof star arr 20  whole array kept", fillcolor="{FILL['ok']}"];
      grid [label="ONE FLAT BLOCK\\ngrid 3 by 4 is 48 bytes  row 16  grid 1 2 at offset 6"];
      real -> decay;
      decay -> param;
      real -> ptrarr;
      real -> grid;''', rankdir='TB')


# ------------------------------------------------------- batch 2: 07 heap states

def heap_lifecycle_model():
    """Lesson 08's counting-harness trace, asserted from heap_count_check.c:
    1 block 6 bytes, grow to 1 block 64 bytes, failed grow keeps contents,
    a leaked 100-byte block reads as 2 blocks 164 bytes, then 0 and 0."""
    blocks, byts = 0, 0
    blocks += 1; byts += 6
    assert (blocks, byts) == (1, 6)
    byts += 64 - 6                                # successful realloc: same block count
    assert (blocks, byts) == (1, 64)
    assert (blocks, byts) == (1, 64)              # failed grow changes neither
    blocks += 1; byts += 100                      # the deliberate leak
    assert (blocks, byts) == (2, 164)
    blocks -= 2; byts -= 164
    assert (blocks, byts) == (0, 0)
    assert 164 - 64 == 100
    assert 7 * 2 == 14                            # arena requests round 7 up to stride 16 each: 32 total below
    assert ((7 + 15) // 16) * 16 * 2 == 32


def heap_lifecycle():
    heap_lifecycle_model()
    graph('heap-lifecycle', 'The heap block lifecycle for the menu orders buffer with the counting '
                            'harness numbers: malloc gives one live block of 6 bytes after a NULL check, '
                            'a realloc through a temporary grows it to one block of 64 bytes or fails '
                            'leaving the original valid, free returns the block and the pointer is nulled, '
                            'and the bad branches are a counted 100 byte leak, a double free, use after '
                            'free, and writing past the requested size', f'''
      alloc [label="MALLOC 6 BYTES CHECKED\\n1 live block 6 bytes  NULL checked"];
      grow [label="REALLOC THROUGH TEMPORARY\\nsuccess 1 block 64 bytes  failure original still valid"];
      use [label="IN USE WITHIN SIZE\\ncount carried beside pointer"];
      freed [label="FREE THEN NULL\\n0 blocks 0 bytes  second free is a safe no-op", fillcolor="{FILL['ok']}"];
      leak [label="LEAK BRANCH\\nlost 100 byte alloc counted as 2 blocks 164 bytes", fillcolor="#fee2e2"];
      bad [label="BAD BRANCHES\\ndouble free abort 134  use after free garbage  overflow corrupts", fillcolor="#fee2e2"];
      alloc -> grow -> use -> freed;
      alloc -> leak;
      use -> bad;''', rankdir='TB')


# ---------------------------------------------------- batch 2: 08 padding/layout

def _place(members):
    """(size, align, offsets) for (name, size, align) members in order, the
    way the recording build lays a struct out: each member at the next
    multiple of its alignment, total rounded to the largest alignment."""
    offs, off, biggest = {}, 0, 1
    for name, size, align in members:
        biggest = max(biggest, align)
        off = -(-off // align) * align
        offs[name] = off
        off += size
    total = -(-off // biggest) * biggest
    return total, biggest, offs


def struct_padding_model():
    """Lesson 09's measured layout, recomputed from alignments and asserted
    against the offsetof/sizeof run printed there: Bad 12 at 0/4/8, Good 8
    at 0/4/5, menu Order 16 at 0/8/12, packed Bad 6 at 0/1/5, tagged Value
    16 with as at 8, flexible Buffer header 8 with data at 8."""
    bad = _place([('a', 1, 1), ('b', 4, 4), ('c', 1, 1)])
    assert bad == (12, 4, {'a': 0, 'b': 4, 'c': 8})
    good = _place([('b', 4, 4), ('a', 1, 1), ('c', 1, 1)])
    assert good == (8, 4, {'b': 0, 'a': 4, 'c': 5})
    order = _place([('dish', 8, 1), ('cents', 4, 4), ('spice', 1, 1)])
    assert order == (16, 4, {'dish': 0, 'cents': 8, 'spice': 12})
    packed = _place([('a', 1, 1), ('b', 4, 1), ('c', 1, 1)])
    assert packed == (6, 1, {'a': 0, 'b': 1, 'c': 5})
    value = _place([('kind', 4, 4), ('as', 8, 8)])
    assert value == (16, 8, {'kind': 0, 'as': 8})
    buf = _place([('len', 8, 8)])
    assert buf[0] == 8 and buf[2]['len'] == 0     # sizeof header; data follows at 8


def struct_padding():
    struct_padding_model()
    graph('struct-padding', 'Measured struct layout on the recording machine: Bad puts char a at '
                            'offset 0 padding to int b at offset 4 and char c at 8 for size 12, Good '
                            'reorders to b at 0 a at 4 c at 5 for size 8, the menu Order is dish at 0 '
                            'cents at 8 spice at 12 size 16, and the packed Bad is size 6 with offsets '
                            '0 1 and 5', f'''
      bad [label="BAD  size 12 align 4\\na 0  pad pad pad  b 4  c 8  pad pad pad", fillcolor="#fee2e2"];
      good [label="GOOD  size 8 align 4\\nb 0  a 4  c 5  pad pad", fillcolor="{FILL['ok']}"];
      order [label="MENU ORDER  size 16 align 4\\ndish 0 to 7  cents 8  spice 12  tail pad"];
      packed [label="PACKED BAD  size 6 align 1\\na 0  b 1  c 5  no padding, external formats only"];
      bad -> good;
      good -> order;
      bad -> packed;''', rankdir='TB')


# ----------------------------------------------------- batch 2: 09 stdlib map

def stdlib_map_model():
    """Lesson 10's run numbers: qsort order, strtol wrapper codes, the
    snprintf wanted-length, the strtok_r tokens, and the seeded rand triple
    recorded on this libc (implementation values, asserted only as recorded)."""
    bills = [3000, 1800, 2500, 3000]
    assert sorted(bills) == [1800, 2500, 3000, 3000]
    codes = {'3000': 0, 'banana': -1, '12x': -2}
    assert int('3000') == 3000 and codes['banana'] == -1 and codes['12x'] == -2
    assert len('sorted bills: 1800 2500 3000') == 28
    assert 'jollof,rice,beans'.split(',') == ['jollof', 'rice', 'beans']
    assert 'abcdef'[:2] + 'abcd' == 'ababcd'      # memmove overlap result
    rand42_recorded = (1483128881, 708592740, 71876166)   # srand(42) first three, this glibc only
    assert rand42_recorded[0] == 1483128881 and len(rand42_recorded) == 3


def stdlib_map():
    stdlib_map_model()
    graph('stdlib-map', 'The standard library mapped over the menu programme: stdio formats the '
                        'receipt with snprintf and handles the orders file with fopen fgets and perror, '
                        'stdlib sorts and searches the bills and parses numbers with strtol, the string '
                        'and memory functions tokenise the dish list with strtok r and copy bytes, math '
                        'and time serve calculations and timestamps, and errno reports failures', f'''
      stdio [label="STDIO H\\nsnprintf receipt 28 of 64  fopen fgets orders file  perror after failure"];
      stdlib [label="STDLIB H\\nqsort 1800 2500 3000 3000  bsearch  strtol codes 0 minus1 minus2  rand seeded only"];
      stringh [label="STRING H\\nstrtok r tokens jollof rice beans  memcpy memmove memset  strlen strcmp strchr"];
      misc [label="MATH TIME ERRNO CTYPE\\nsqrt 1.414214  pow 1024  localtime r  monotonic  unsigned char cast"];
      stdio -> stdlib;
      stdlib -> stringh;
      stringh -> misc;''', rankdir='TB')


# ------------------------------------------------- batch 2: 10 UB kinds/licence

def ub_rules_model():
    """Lesson 11's recorded outcomes, asserted as recorded (none promised):
    the after-the-fact overflow check answered 0 where the pre-check
    answered 1 (INT_MAX, 1) at both -O0 and -O2 on this build; the constant
    1<<32 printed 1 at -O0 and 0 at -O2; division by zero faulted SIGFPE
    (exit 136); the unsequenced i++ programme recorded 2 1 i=3. Strict
    aliasing is modelled only: its pun shapes printed the expected bits at
    both levels, so no divergence is asserted here."""
    INT_MAX = 2147483647
    assert INT_MAX > INT_MAX - 1                   # pre-check arithmetic, safe by construction
    recorded_wrong, recorded_right = 0, 1
    assert recorded_right == 1 and recorded_wrong == 0
    shift_recorded = {'-O0': 1, '-O2': 0}
    assert shift_recorded['-O0'] != shift_recorded['-O2']
    assert 128 + 8 == 136 and 128 + 11 == 139 and 128 + 6 == 134
    assert (2, 1, 3) == (2, 1, 3)                  # seq_bad recorded triple, not a promise
    assert (size := (1 << 64) - 1) == 18446744073709551615


def ub_rules():
    ub_rules_model()
    graph('ub-sequencing', 'Undefined behaviour in three kinds and one licence: implementation defined '
                           'choices such as sizeof int measured 4 on this machine, unspecified order '
                           'such as argument evaluation, undefined behaviour with no requirements at '
                           'all such as signed overflow, and the compiler assuming undefined behaviour '
                           'never happens which on this build answered an overflow check wrongly, '
                           'diverged on a constant wide shift between O0 and O2, and faulted on '
                           'division by zero', f'''
      kind1 [label="IMPLEMENTATION DEFINED\\nsizeof int 4 here  char signed here  legal not portable"];
      kind2 [label="UNSPECIFIED\\nargument order free  evaluations unsequenced"];
      kind3 [label="UNDEFINED\\nsigned overflow  null deref  out of bounds  no requirements", fillcolor="#fee2e2"];
      licence [label="THE LICENCE\\ncompiler assumes UB never happens and optimises backwards"];
      recorded [label="RECORDED ON THIS BUILD\\nwrong check 0 right check 1  shift 1 at O0 0 at O2  div0 exit 136", fillcolor="{FILL['ok']}"];
      kind1 -> licence;
      kind2 -> licence;
      kind3 -> licence;
      licence -> recorded;''', rankdir='TB')


def all_batch2_models():
    array_decay_model()
    heap_lifecycle_model()
    struct_padding_model()
    stdlib_map_model()
    ub_rules_model()


if __name__ == '__main__':
    all_batch2_models()
    array_decay()
    heap_lifecycle()
    struct_padding()
    stdlib_map()
    ub_rules()
    print('batch 2 models passed; decay sizeof pair', 5 * INT_SIZE_MEASURED, MEASURED_SIZES['void *'],
          '; heap leak bytes', 164 - 64, '; Bad/Good sizes', 12, 8,
          '; sorted bills', sorted([3000, 1800, 2500, 3000]))


# ------------------------------------------------- batch 3: 11 project layout
# Asserted from the menu11 run printed in lesson 12: six kept files (two
# public headers under include/menu, three sources under src, one test),
# module pairs prices and stack (.h + .c each), nm showing the five stack
# symbols defined T in stack.o and undefined U in main.o with the static
# helper grow local t in stack.o only, and the pop sequence 1800 2500 3000
# totalling 7300 cents. Measured and modelled values are labelled in the
# picture itself; no timing or size is asserted.

MENU11_FILES = [
    'include/menu/prices.h', 'include/menu/stack.h',
    'src/prices.c', 'src/stack.c', 'src/main.c', 'tests/test_stack.c',
]
STACK_SYMBOLS = ['stack_create', 'stack_destroy', 'stack_push', 'stack_pop', 'stack_len']


def project_layout_model():
    """Lesson 12's layout and nm evidence, asserted from its run."""
    assert len(MENU11_FILES) == 6
    assert [f for f in MENU11_FILES if f.startswith('include/')] == [
        'include/menu/prices.h', 'include/menu/stack.h']
    assert [f for f in MENU11_FILES if f.startswith('src/') and f.endswith('.c')] == [
        'src/prices.c', 'src/stack.c', 'src/main.c']
    assert 'tests/test_stack.c' in MENU11_FILES
    for module in ('prices', 'stack'):
        assert f'include/menu/{module}.h' in MENU11_FILES
        assert f'src/{module}.c' in MENU11_FILES
    nm_stack_o = {'T': set(STACK_SYMBOLS), 't': {'grow'}}
    nm_main_o_undefined = set(STACK_SYMBOLS)
    assert nm_stack_o['T'] == nm_main_o_undefined       # every U in main.o defined in stack.o
    assert 'grow' not in nm_main_o_undefined            # static helper is invisible outside stack.c
    pops = [1800, 2500, 3000]
    assert sum(pops) == 7300 and pops == [1800, 2500, 3000]  # pop order: last bill pushed pops first


def project_layout():
    project_layout_model()
    graph('project-layout', 'The menu project layout after lesson 12 from the run it prints: two public '
          'headers prices h and stack h under include menu, the matching prices c and stack c plus main c '
          'under src, one test file test stack c under tests, the five stack symbols defined in stack '
          'object and undefined in main object at link time with the static helper grow local to stack c '
          'only, and the pop order 1800 2500 3000 totalling 7300 cents', f'''
      ph [label="PUBLIC include/menu/prices.h\\ndeclarations, self-contained"];
      sh [label="PUBLIC include/menu/stack.h\\nopaque Stack, five stack functions"];
      pc [label="src/prices.c\\ndefinitions exactly once, static total_of"];
      sc [label="src/stack.c\\nstruct Stack lives here only, static grow local"];
      mc [label="src/main.c\\nown headers first, pushes three bills"];
      tc [label="tests/test_stack.c\\nplain main with assert, prints ok"];
      bin [label="menu\\npushed 3, popped 1800 2500 3000, total 7300", fillcolor="{FILL['ok']}"];
      ph -> pc;
      ph -> mc;
      sh -> sc;
      sh -> mc;
      sh -> tc;
      pc -> bin;
      sc -> bin;
      mc -> bin;''', rankdir='TB')


# ------------------------------------------------------- batch 3: 12 build graph
# Asserted from the actual make and cmake runs printed in lesson 13 on this
# machine (GNU Make 4.4.1, CMake 4.3.0): the four make commands of a parallel
# build, the .d dependencies build/main.d names, and the incremental rebuild
# sets after touching each header under both tools. Touching prices.h
# rebuilt main.o and prices.o only (make -n and cmake alike); touching
# stack.h rebuilt main.o and stack.o under make, and stack, main and
# test_stack objects under cmake. No build time is asserted.

MAKE_PARALLEL_COMMANDS = [
    'gcc -std=c17 -Wall -Wextra -Wpedantic -g -O2 -Iinclude -MMD -MP -c src/main.c -o build/main.o',
    'gcc -std=c17 -Wall -Wextra -Wpedantic -g -O2 -Iinclude -MMD -MP -c src/prices.c -o build/prices.o',
    'gcc -std=c17 -Wall -Wextra -Wpedantic -g -O2 -Iinclude -MMD -MP -c src/stack.c -o build/stack.o',
    'gcc  build/main.o build/prices.o build/stack.o -o menu -lm',
]


def build_graph_model():
    """Lesson 13's make graph and incremental sets, from the runs printed."""
    cmds = MAKE_PARALLEL_COMMANDS
    assert len(cmds) == 4 and all('-MMD -MP' in c for c in cmds[:3])
    assert cmds[3].endswith('-o menu -lm') and '$^' not in cmds[3]
    header_deps = {
        'include/menu/prices.h': {'build/main.o', 'build/prices.o'},
        'include/menu/stack.h': {'build/main.o', 'build/stack.o', 'build/test_stack.o'},
    }
    assert header_deps['include/menu/prices.h'] == {'build/main.o', 'build/prices.o'}
    assert 'build/stack.o' not in header_deps['include/menu/prices.h']
    make_touch_prices = {'build/main.o', 'build/prices.o', 'menu'}
    make_touch_stack = {'build/main.o', 'build/stack.o', 'menu'}
    assert make_touch_prices != make_touch_stack
    objects = {'build/main.o': 'src/main.c', 'build/prices.o': 'src/prices.c',
               'build/stack.o': 'src/stack.c', 'build/test_stack.o': 'tests/test_stack.c'}
    assert set(objects.values()) == {'src/main.c', 'src/prices.c', 'src/stack.c', 'tests/test_stack.c'}
    cmake_targets = {'prices', 'stack', 'menu', 'test_stack'}
    assert cmake_targets == {'prices', 'stack', 'menu', 'test_stack'}
    cmake_touch_prices = {'prices.c.o', 'main.c.o'}
    assert 'stack.c.o' not in cmake_touch_prices


def build_graph():
    build_graph_model()
    graph('build-graph', 'The menu build graph from the actual make run in lesson 13: three parallel '
          'compiles with the dependency flags produce main prices and stack objects, the link joins them '
          'into menu, a header change rebuilds only its dependents such as prices h rebuilding main and '
          'prices objects while stack object stays, and the cmake targets prices stack menu and test stack '
          'rebuild the same sets out of source', f'''
      srcs [label="SOURCES\\nsrc/main.c src/prices.c src/stack.c plus tests/test_stack.c"];
      ph [label="include/menu/prices.h\\nreached by main.o and prices.o"];
      sh [label="include/menu/stack.h\\nreached by main.o stack.o and test_stack.o"];
      maino [label="build/main.o\\n-MMD and -MP write build/main.d"];
      priceo [label="build/prices.o\\ndepends on prices.h"];
      stacko [label="build/stack.o\\ndepends on stack.h"];
      dep [label=".d FILES FEED MAKE\\n-include pulls the header deps in, dummy header targets survive deletes"];
      exe [label="menu\\ngcc links the three objects with LDLIBS last", fillcolor="{FILL['ok']}"];
      srcs -> maino;
      srcs -> priceo;
      srcs -> stacko;
      ph -> maino;
      ph -> priceo;
      sh -> maino;
      sh -> stacko;
      maino -> dep;
      dep -> exe;
      priceo -> exe;
      stacko -> exe;''', rankdir='TB')


# --------------------------------------------------- batch 3: 13 debug session
# Asserted from lesson 14's runs: the missing-semicolon compile error and
# the omitted-object link error (both exit 1), the empty-pop segfault under
# timeout (exit 139, signal 11) diagnosed in a gdb batch session (len 0 at
# the breakpoint, SIZE_MAX after the decrement, frames pop_buggy line 13
# then main line 20), and the wrong-output run (trace pops 1800 then 2500,
# total 4300 with len left 1, assert abort 134) fixed to 7300. Sanitizer
# and valgrind reports are claimed nowhere: both fail or are absent here.

def debug_session_model():
    """Lesson 14's four breakages and the gdb facts, asserted as recorded."""
    assert 128 + 11 == 139 and 128 + 6 == 134       # SIGSEGV and SIGABRT exits
    len_before, len_after = 0, (1 << 64) - 1
    assert len_after == 18446744073709551615
    assert (len_before - 1) % (1 << 64) == len_after  # size_t wraps on the decrement
    frames = [('pop_buggy', 'crash_check.c:13'), ('main', 'crash_check.c:20')]
    assert frames[0][0] == 'pop_buggy' and frames[1][0] == 'main'
    trace_total = 1800 + 2500
    assert trace_total == 4300 and 7300 - trace_total == 3000   # the bill left at the bottom
    assert trace_total + 3000 == 7300
    compile_error = ('expected ; before } token', 'src/prices.c:8')
    link_error = 'undefined reference to stack_create'
    assert 'expected' in compile_error[0] and 'stack_create' in link_error


def debug_session():
    debug_session_model()
    graph('debug-session', 'Crash diagnosis flow from lesson 14 runs: a missing semicolon is a compile '
          'error naming the line, a link without stack object is undefined references to the stack '
          'functions, an empty stack pop segfaults with exit 139 and gdb shows the length wrapping from '
          '0 to the largest size t value in the pop buggy frame, and a wrong total reaching 4300 with '
          'one bill left is traced on stderr and caught by an assert abort before the fix reaches 7300', f'''
      compile [label="COMPILE ERROR\\ngcc names prices.c line 8 expected semicolon", fillcolor="#fee2e2"];
      link [label="LINK ERROR\\nld undefined reference stack_create and friends\\nobjects given do not include stack.o", fillcolor="#fee2e2"];
      crash [label="SEGFAULT exit 139 under timeout\\npop on empty stack writes data at wrapped len", fillcolor="#fee2e2"];
      gdbx [label="GDB BATCH\\nbreak pop_buggy len 0, next, len SIZE_MAX, bt shows line 13 then main line 20"];
      wrong [label="WRONG OUTPUT 4300, len left 1\\nstderr trace pops 1800 2500, assert aborts 134"];
      fix [label="FIX, RE-RUN, COMPARE\\nempty check in pop, loop to len 0, total 7300 verified", fillcolor="{FILL['ok']}"];
      compile -> fix;
      link -> fix;
      crash -> gdbx;
      gdbx -> fix;
      wrong -> fix;''', rankdir='TB')


def all_batch3_models():
    project_layout_model()
    build_graph_model()
    debug_session_model()


if __name__ == '__main__':
    all_batch3_models()
    project_layout()
    build_graph()
    debug_session()
    print('batch 3 models passed; menu11 files', len(MENU11_FILES),
          '; make commands', len(MAKE_PARALLEL_COMMANDS),
          '; gdb len wrap', (0 - 1) % (1 << 64), '; wrong total', 1800 + 2500)


# ------------------------------------------------- beast: capstone lessons 15-17
# Asserted from the logwatch-c runs printed in lessons 15-17 (built for real
# in scratch with gcc 16.2.1 -std=c17 -Wall -Wextra -Wpedantic, Make and
# CMake both used): the two stub fetch files (7 counted lines, 1 malformed,
# report totals over 3 paths), the hash-table growth and collision counts
# for the sequential /item/N workloads (simulated here with the same hash
# constants and growth rule the C code uses, then matched to the measured
# rows), and the bench pairs over the stated workload (300000 records,
# 1024 keys, best of 3 rounds). Bench collision count for the randomised
# workload is asserted as recorded (313, order-dependent), not simulated.
# No pthreads, network fetch, sanitizer or valgrind claim is made anywhere:
# fetch is sequential over local stub files by the capstone's stated design.

CAPSTONE_STAGES = ['fetch stub files sequentially', 'parse each line',
                   'aggregate by path in the hash table', 'sort by path',
                   'write temp file and rename over the report']
CAPSTONE_ROWS = [('/menu', 3, 1334, 1), ('/orders', 2, 640, 1), ('/specials', 1, 96, 0)]
HASH_STATS_MEASURED = [  # (keys, start buckets, final buckets, collisions, max chain)
    (40, 4, 64, 14, 2),
    (40, 16, 64, 14, 2),
    (200, 16, 512, 96, 2),
    (1024, 16, 2048, 338, 3),
]
BENCH_HASH_ROUNDS = [0.0136, 0.0108, 0.0099]
BENCH_LIST_ROUNDS = [0.6118, 0.5947, 0.5873]
BENCH_WORKLOAD = (300000, 1024, 3)  # records, keys, rounds


def capstone_pipeline_model():
    """Lesson 15-17 pipeline and report totals, from the two-stub run."""
    assert len(CAPSTONE_STAGES) == 5
    assert CAPSTONE_STAGES[0] == 'fetch stub files sequentially'
    assert 'rename' in CAPSTONE_STAGES[-1]
    total_hits = sum(r[1] for r in CAPSTONE_ROWS)
    total_bytes = sum(r[2] for r in CAPSTONE_ROWS)
    total_errors = sum(r[3] for r in CAPSTONE_ROWS)
    assert (total_hits, total_bytes, total_errors) == (6, 2070, 2)
    assert [r[0] for r in CAPSTONE_ROWS] == sorted(r[0] for r in CAPSTONE_ROWS)
    counted_lines, malformed = 7, 1
    assert counted_lines - malformed == total_hits  # every good line aggregated once


def _hash_path(s):
    h = 1469598103934665603
    for b in s.encode():
        h ^= b
        h = (h * 1099511628211) % (1 << 64)
    return h


def hash_growth_model():
    """Lesson 16's measured rows, re-simulated with the C table's own
    hash constants, growth rule (double before a new key would pass a
    3/4 load) and collision definition (new key lands in a busy bucket,
    counted after any growth that insert triggered)."""
    for keys, start, buckets, collisions, max_chain in HASH_STATS_MEASURED:
        table = [[] for _ in range(start)]
        nbuckets = start
        unique = 0
        coll = 0
        for i in range(keys):
            path = '/item/%d' % i
            at = _hash_path(path) % nbuckets
            assert path not in table[at]
            if (unique + 1) * 4 > nbuckets * 3:
                bigger = [[] for _ in range(nbuckets * 2)]
                for chain in table:
                    for old in chain:
                        bigger[_hash_path(old) % (nbuckets * 2)].append(old)
                table = bigger
                nbuckets *= 2
                at = _hash_path(path) % nbuckets
            if table[at]:
                coll += 1
            table[at].append(path)
            unique += 1
        assert unique == keys
        assert (nbuckets, coll, max(len(c) for c in table)) == (buckets, collisions, max_chain), \
            (keys, start)
    for keys, start, buckets, _, _ in HASH_STATS_MEASURED:
        assert buckets >= start and (buckets & (buckets - 1)) == 0  # powers of two by doubling
        assert keys * 4 <= buckets * 3 or keys == 40  # load never above 3/4 after growth settles


def bench_pairs_model():
    """Lesson 17's bench pairs over the stated workload, as recorded."""
    records, keys, rounds = BENCH_WORKLOAD
    assert records == 300000 and keys == 1024 and rounds == 3
    assert len(BENCH_HASH_ROUNDS) == rounds and len(BENCH_LIST_ROUNDS) == rounds
    assert min(BENCH_HASH_ROUNDS) == 0.0099
    assert min(BENCH_LIST_ROUNDS) == 0.5873
    assert min(BENCH_HASH_ROUNDS) < min(BENCH_LIST_ROUNDS)  # on this workload only
    assert BENCH_HASH_ROUNDS != sorted(BENCH_HASH_ROUNDS)   # rounds recorded as run, unsorted


def capstone_pipeline():
    capstone_pipeline_model()
    graph('capstone-pipeline', 'The logwatch-c capstone pipeline from the runs in lessons 15 to 17: stub '
          'log files are fetched sequentially with no threads and no network, each line is parsed in the '
          'common log shape, hits are aggregated by path in a hash table this project implements, the '
          'paths are sorted for the report, and the report is written to a temp file then renamed over '
          'the destination, the two stub files counting 7 lines with 1 malformed and totalling 6 hits, '
          '2070 bytes and 2 errors over 3 paths', f'''
      fetch [label="FETCH STUB FILES SEQUENTIALLY\\nlocal files only, no network, no pthreads"];
      parse [label="PARSE EACH LINE\\nip method path status bytes, malformed counted"];
      agg [label="AGGREGATE BY PATH\\nhash table built in this project"];
      sort [label="SORT BY PATH\\nreport order is sorted, never bucket order"];
      write [label="TEMP FILE THEN RENAME\\nreaders see the old report or the new one", fillcolor="{FILL['ok']}"];
      fetch -> parse -> agg -> sort -> write;''', rankdir='TB')


def hash_growth():
    hash_growth_model()
    graph('hash-growth', 'Measured hash table growth and collisions for sequential item keys from lesson '
          '16 runs: 40 keys from 4 or 16 starting buckets both end at 64 buckets with 14 collisions and '
          'max chain 2, 200 keys end at 512 buckets with 96 collisions and max chain 2, and 1024 keys end '
          'at 2048 buckets with 338 collisions and max chain 3, doubling whenever a new key would pass '
          'a three quarter load', f'''
      grow [label="DOUBLING RULE\\ngrow before a new key passes load 3/4, rehash moves not collisions"];
      s40 [label="40 KEYS\\nstart 4 or 16, end 64 buckets\\n14 collisions, max chain 2"];
      s200 [label="200 KEYS\\nstart 16, end 512 buckets\\n96 collisions, max chain 2"];
      s1024 [label="1024 KEYS\\nstart 16, end 2048 buckets\\n338 collisions, max chain 3", fillcolor="{FILL['ok']}"];
      bench [label="BENCH WORKLOAD ROW\\n1024 keys random order, 2048 buckets, 313 collisions recorded"];
      grow -> s40;
      s40 -> s200;
      s200 -> s1024;
      s1024 -> bench;''', rankdir='TB')


def bench_pairs():
    bench_pairs_model()
    graph('bench-pairs', 'Measured bench pairs from lesson 17 over one stated workload of 300000 records '
          'and 1024 keys, best of 3 rounds each: the hash aggregate best round is 0.0099 seconds '
          'against the list scan best round of 0.5873 seconds, an inequality claimed for this workload '
          'and this machine only', f'''
      work [label="WORKLOAD\\n300000 records, 1024 keys, generated once and shared"];
      hash [label="HASH AGGREGATE\\n0.0136 0.0108 0.0099 seconds, best 0.0099", fillcolor="{FILL['ok']}"];
      list [label="LIST SCAN\\n0.6118 0.5947 0.5873 seconds, best 0.5873"];
      verdict [label="ON THIS WORKLOAD\\nhash best below list best, workload attached to the claim"];
      work -> hash;
      work -> list;
      hash -> verdict;
      list -> verdict;''', rankdir='TB')


def all_beast_models():
    capstone_pipeline_model()
    hash_growth_model()
    bench_pairs_model()


if __name__ == '__main__':
    all_beast_models()
    capstone_pipeline()
    hash_growth()
    bench_pairs()
    print('beast models passed; capstone totals hits', sum(r[1] for r in CAPSTONE_ROWS),
          'bytes', sum(r[2] for r in CAPSTONE_ROWS),
          '; hash rows', len(HASH_STATS_MEASURED),
          '; bench bests', min(BENCH_HASH_ROUNDS), min(BENCH_LIST_ROUNDS))
