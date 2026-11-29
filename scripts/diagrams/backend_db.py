"""Draw the pictures for backend section 05, Database Internals, as small SVG files.

    python3 scripts/diagrams/backend_db.py      # run from the vault root

Every number a lesson quotes comes from its lab, which runs the queries against a real PostgreSQL 18 and
asserts them. The same numbers are written here and checked against each other (pages = index pages + table
pages, rows an hour × hours, and so on), so a picture can't disagree with its lesson or its lab. If a lab's
number changes, change it here and in the lesson.
Output: backend/images/bd-*.svg.
"""
import os
import sys
from datetime import datetime, timedelta

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from svgkit import INK, PIX, FONT, TRUE as TRUE_RED, ACCENT as ACCENT_OK, Svg, save_dot  # noqa: E402
from backend_networking import FILL, MUTED, ORANGE, K  # noqa: E402

OUT = os.path.join('backend', 'images')

# ---------------------------------------------------------------- the lab's numbers (PostgreSQL 18.6)

ORDERS = 100_000
CUSTOMERS = 20_000
PER_CUSTOMER = ORDERS // CUSTOMERS
PENDING = 200
TABLE_PAGES = 1149              # pg_relation_size('orders') / 8192
PHONE_INDEX_PAGES = 166         # pg_relation_size('orders_phone_idx') / 8192
INDEX_PAGES_READ = 2            # root + one leaf (bt_metap level 1)
PKEY_PAGES_READ = 3             # root + leaf + the one table page
ORDERS_AN_HOUR = 12             # one every 5 minutes
START = datetime(2026, 1, 1)
WAL_ONE, WAL_FIVE = 186_376, 502_392   # bytes of WAL for 1,000 inserts with 1 and 5 indexes

assert PER_CUSTOMER == 5
PHONE_PAGES_READ = INDEX_PAGES_READ + PER_CUSTOMER   # one table page per order: they're 20,000 rows apart
assert PHONE_PAGES_READ == 7
assert PKEY_PAGES_READ == INDEX_PAGES_READ + 1
ONE_DAY = 24 * ORDERS_AN_HOUR
assert ONE_DAY == 288
assert 2.6 < WAL_FIVE / WAL_ONE < 2.8      # the lesson says "about 2.7 times"


def graph(name, title, body, rankdir='LR', extra=''):
    src = (f'digraph {{ bgcolor="white"; pad=0.25; rankdir={rankdir}; nodesep=0.35; ranksep=0.5; {extra}\n'
           f'node [fontname="{FONT}", fontsize=13, shape=box, style="rounded,filled", fillcolor="{FILL["svc"]}", '
           f'color="{INK}", penwidth=1.3, margin="0.15,0.07"];\n'
           f'edge [fontname="{FONT}", fontsize=11, color="{INK}", fontcolor="#374151", arrowsize=0.8];\n'
           f'{body}\n}}')
    save_dot(src, 'bd-' + name + '.svg', title, OUT)


def bars(name, title, labels, values, unit, width=640, highlight=None, fmt='{:,}'):
    h = 70 + 40 * len(values)
    s = Svg(width, h, title)
    vmax = max(values)
    x0, w = 200, width - 320
    for i, (lab, v) in enumerate(zip(labels, values)):
        y = 30 + i * 40
        s.text(x0 - 10, y + 19, lab, 13, anchor='end')
        c = ORANGE if highlight is not None and i == highlight else PIX
        s.rect(x0, y + 4, max(2, w * v / vmax), 22, c)
        s.text(x0 + w * v / vmax + 8, y + 20, fmt.format(v) + unit, 12.5, anchor='start', color=MUTED)
    s.text(width / 2, h - 14, title, 12, color=MUTED)
    s.save(f'bd-{name}.svg', OUT)


# ---------------------------------------------------------------- Indexes 1

def pages_read():
    bars('pages-read', 'Pages read to find one customer\'s 5 orders among 100,000',
         ['no index (Seq Scan)', 'index on phone'], [TABLE_PAGES, PHONE_PAGES_READ], ' pages', highlight=1)


LEAVES = 164                    # items in the root page: one per leaf
LEAF_2_STARTS = 8_000_000_122   # the root's second key: leaf 1 holds 08000000000 to 08000000121
CUSTOMER_42_PAGES = [0, 230, 459, 689, 919]   # page numbers in the ctid of the 5 orders, from the lab's database
assert LEAVES + 2 == PHONE_INDEX_PAGES        # 164 leaves + the root + the meta page
assert len(CUSTOMER_42_PAGES) == PER_CUSTOMER
ROWS_A_PAGE = ORDERS / TABLE_PAGES            # about 87, stored in id order
assert all(abs((42 + k * CUSTOMERS) / ROWS_A_PAGE - p) < 1.5 for k, p in enumerate(CUSTOMER_42_PAGES))


def btree_lookup():
    """A two-level B-tree on phone: the root points at leaves by range, a leaf points at table rows."""
    assert (LEAF_2_STARTS - 8_000_000_000) * PER_CUSTOMER == 610   # entries in leaf 1: about 600
    pages = ', '.join(str(p) for p in CUSTOMER_42_PAGES)
    body = '\n'.join([
        f'root [label="root page: {LEAVES} pointers\\n08000000000 to 08000000121 → leaf 1\\n'
        f'08000000122 to 08000000243 → leaf 2\\n…", fillcolor="#dbeafe"];',
        f'l1 [label="leaf 1: phones in order\\n08000000041 → 5 row addresses\\n'
        f'08000000042 → table pages {pages}\\n08000000043 → 5 row addresses\\n…", fillcolor="#fef3c7"];',
        f'lo [label="leaves 2 to {LEAVES}\\n(not read)", fillcolor="#f3f4f6", fontcolor="#6b7280"];',
        f't [label="table: {TABLE_PAGES:,} pages\\nonly pages {pages}\\nare read", {K("db")[1:-1]}];',
        'root -> l1 [label="1. which leaf?", color="#f59e0b", penwidth=2.2];',
        'root -> lo [style=dashed, color="#9ca3af"];',
        'l1 -> t [label="2. 5 row addresses", color="#f59e0b", penwidth=2.2];',
    ])
    graph('btree-lookup', 'Looking up phone 08000000042: the root page says which leaf, the leaf lists 5 row '
          'addresses, and the database reads only those 5 table pages: 7 pages in all', body)


def btree_levels():
    """Each page points at about 600 others, so each level multiplies the rows reachable by 600."""
    assert 590 < ORDERS / PHONE_INDEX_PAGES < 610   # ~602 entries a page in the lab's index
    assert [600 ** n for n in (1, 2, 3, 4)] == [600, 360_000, 216_000_000, 129_600_000_000]
    rows = [('1 level', '600 rows'), ('2 levels', '360,000 rows'),
            ('3 levels', '216 million rows'), ('4 levels', '129.6 billion rows')]
    s = Svg(560, 60 + 46 * len(rows), 'Each extra level multiplies the rows a B-tree can reach by about 600')
    for i, (lev, reach) in enumerate(rows):
        y = 24 + i * 46
        for j in range(i + 1):
            s.rect(40 + j * 34, y, 28, 28, '#fef3c7' if j < i else '#dbeafe', INK, 1.2)
        s.text(200, y + 19, lev, 14, anchor='start', weight='bold')
        s.text(300, y + 19, reach, 14, anchor='start')
    s.text(280, 60 + 46 * len(rows) - 12, 'one square = one page read per lookup; the lab\'s 100,000 orders need 2',
           12, color=MUTED)
    s.save('bd-btree-levels.svg', OUT)


# ---------------------------------------------------------------- Indexes 2

def kitchen_plans():
    body = '\n'.join([
        'subgraph cluster_a { label="no index: 1,149 pages"; fontname="Helvetica"; color="#9ca3af";',
        '  a1 [label="Seq Scan\\nreads all 100,000\\nkeeps 200 pending", fillcolor="#fee2e2"];',
        '  a2 [label="Sort\\n200 by time"]; a3 [label="Limit\\n20", fillcolor="#d1fae5"];',
        '  a1 -> a2 -> a3; }',
        'subgraph cluster_b { label="index on status"; fontname="Helvetica"; color="#9ca3af";',
        '  b1 [label="Index Scan\\nfinds the 200 pending", fillcolor="#fef3c7"];',
        '  b2 [label="Sort\\n200 by time"]; b3 [label="Limit\\n20", fillcolor="#d1fae5"];',
        '  b1 -> b2 -> b3; }',
        'subgraph cluster_c { label="index on (status, created_at): 4 pages"; fontname="Helvetica"; color="#9ca3af";',
        '  c1 [label="Index Scan Backward\\nreads the newest 20\\nalready in order", fillcolor="#d1fae5"];',
        '  c3 [label="Limit\\n20", fillcolor="#d1fae5"];',
        '  c1 -> c3; }',
    ])
    graph('kitchen-plans', 'The kitchen query three ways: no index reads all 100,000 orders and sorts; an index on '
          'status finds 200 and still sorts; an index on status then time reads just the newest 20', body,
          rankdir='TB')


def composite_order():
    """The composite index's entries in order: all 'paid' by time, then all 'pending' by time."""
    s = Svg(700, 250, 'An index on (status, created_at) is sorted by status first, then by time inside each status')
    s.text(350, 22, 'orders_kitchen_idx, in its sorted order', 14, weight='bold')
    x = 20
    def at(i):  # created_at of order i: one every 5 minutes from 1 January 2026
        return (START + timedelta(minutes=5 * i)).strftime('%-d %b %H:%M')
    last_paid = ORDERS - PENDING
    assert at(1) == '1 Jan 00:05' and at(ORDERS) == '14 Dec 05:20'
    paid = [('paid', at(1)), ('paid', at(2)), ('…', ''), ('paid', at(last_paid))]
    pend = [('pending', at(last_paid + 1)), ('…', '')] + [('pending', at(i)) for i in range(ORDERS - 4, ORDERS + 1)]
    w = 640 / (len(paid) + len(pend))
    for i, (st, t) in enumerate(paid + pend):
        fill = '#f3f4f6' if st == 'paid' else ('#d1fae5' if i >= len(paid) + 2 else '#fef3c7')
        if st == '…':
            fill = '#ffffff'
        s.rect(x + i * w, 50, w - 4, 62, fill, INK, 1)
        s.text(x + i * w + w / 2 - 2, 76, st, 11.5, weight='bold')
        s.text(x + i * w + w / 2 - 2, 96, t, 9.5, color=MUTED)
    s.text(x + 2 * w, 136, f'{ORDERS - PENDING:,} paid orders, oldest first', 12, color=MUTED)
    s.text(x + (len(paid) + 3.5) * w, 136, f'{PENDING} pending, oldest first', 12, color=MUTED)
    s.path(f'M{x + 640 - 8},160 L{x + (len(paid) + 2) * w + 8},160', ORANGE, 2.5)
    s.path(f'M{x + (len(paid) + 2) * w + 18},152 L{x + (len(paid) + 2) * w + 6},160 '
           f'L{x + (len(paid) + 2) * w + 18},168', ORANGE, 2.5)
    s.text(x + (len(paid) + 4.5) * w, 186, 'kitchen query: jump to the end of "pending",', 12.5)
    s.text(x + (len(paid) + 4.5) * w, 204, 'read backwards, stop after 20', 12.5)
    s.text(350, 236, 'a query on created_at alone has to look inside every status block, not one place', 12,
           color=MUTED)
    s.save('bd-composite-order.svg', OUT)


def leftmost():
    body = '\n'.join([
        'q [label="WHERE created_at in 1 December\\n(no status, no phone)", fillcolor="#f3f4f6"];',
        'a [label="index (status, created_at)\\n2 statuses → 2 short jumps\\nPostgres 18 skip scan: Index Scan, 21 pages",'
        ' fillcolor="#d1fae5"];',
        'b [label="index (phone, created_at)\\n20,000 phones → 20,000 jumps\\nnot worth it: Seq Scan, 1,149 pages",'
        ' fillcolor="#fee2e2"];',
        'q -> a; q -> b;',
    ])
    graph('leftmost', 'Querying only the second column of a composite index: cheap when the first column has 2 values '
          '(skip scan), useless when it has 20,000', body)


def function_hides():
    body = '\n'.join([
        'idx [label="index on email\\nsorted by what is stored:\\nCustomer41@Mail.ng\\nCustomer42@Mail.ng\\n…"];',
        'q [label="WHERE lower(email) = \'customer42@mail.ng\'", fillcolor="#f3f4f6"];',
        'x [label="lower(email) isn\'t in the index\\n→ Seq Scan, 1,149 pages", fillcolor="#fee2e2"];',
        'e [label="index on lower(email)\\nsorted by customer41@mail.ng, customer42@mail.ng, …\\n→ Bitmap Index Scan, 5 rows",'
        ' fillcolor="#d1fae5"];',
        'q -> idx [label="looks here"]; idx -> x; q -> e [label="with an expression index"];',
    ])
    graph('function-hides', 'An index stores the column as it is; a query on lower(email) needs an index on '
          'lower(email)', body)


def wal_bytes():
    bars('wal-per-index', 'Bytes written to the WAL for the same 1,000 inserts',
         ['primary key only', 'primary key + 4 indexes'], [WAL_ONE, WAL_FIVE], ' bytes', highlight=1)


# ---------------------------------------------------------------- B-Trees and LSM Trees 1

# From the lab, 100,000 keys each (PostgreSQL 18.6). The uuidv4 numbers change a little every run, because the
# keys are random: the lab asserts fullness between 60% and 70% and more than 300 pages dirtied.
NUM_PAGES, V7_PAGES = 276, 388
FULL_NUM, FULL_V7, FULL_V4 = 89.8, 89.8, 65        # average leaf fullness, %
DIRTY_NUM, DIRTY_V7, DIRTY_V4 = 11, 13, 460        # pages changed by 1,000 more inserts
assert 60 < FULL_V4 < 70 and DIRTY_V4 > 300 and DIRTY_NUM < 30 and DIRTY_V7 < 30
assert round(DIRTY_V4 * 8192 / 1e6, 1) == 3.8      # the lesson's "about 3.8 MB to write back"


def in_place_update():
    body = '\n'.join([
        'w [label="UPDATE orders SET status = \'paid\'\\nWHERE id = 42", fillcolor="#f3f4f6"];',
        'wal [label="1. write a WAL record\\n(a few dozen bytes, at the end of the log)", fillcolor="#fef3c7"];',
        'find [label="2. walk the B-tree to the page\\nthat holds order 42"];',
        'page [label="3. change the row inside that 8 KB page\\nin memory: the page is now dirty"];',
        f'disk [label="4. later, at a checkpoint,\\nwrite the whole 8 KB page back\\nto the same place on disk", {K("db")[1:-1]}];',
        'w -> wal -> find -> page -> disk;',
    ])
    graph('in-place-update', 'A B-tree database changes data in place: log the change, find the page, change it in '
          'memory, and write the whole page back to its own spot later', body, rankdir='TB')


def leaf_strip(s, x, y, keys, cap, w=150, label=None, hi=None):
    """Draw one leaf page as a box of `cap` slots with the given keys."""
    slot = w / cap
    s.rect(x, y, w, 34, '#ffffff', INK, 1.3)
    for i, k in enumerate(keys):
        fill = '#fde68a' if hi is not None and k == hi else '#dbeafe'
        s.rect(x + i * slot + 1, y + 1, slot - 2, 32, fill)
        s.text(x + i * slot + slot / 2, y + 22, str(k), 12)
    if label:
        s.text(x + w / 2, y + 52, label, 11.5, color=MUTED)


def page_split():
    cap = 5
    full = [10, 20, 30, 40, 50]
    new = 35
    merged = sorted(full + [new])
    left, right = merged[:len(merged) // 2], merged[len(merged) // 2:]
    assert left == [10, 20, 30] and right == [35, 40, 50]
    s = Svg(700, 200, 'A page split: a new key arrives at a full leaf, so the leaf becomes two leaves, each half full')
    s.text(120, 26, 'a full leaf (room for 5)', 13, weight='bold')
    leaf_strip(s, 45, 40, full, cap)
    s.text(120, 112, f'insert {new}: it belongs in the middle', 12, color=MUTED)
    s.path('M215,57 L300,57', ORANGE, 2.5)
    s.path('M290,50 L300,57 L290,64', ORANGE, 2.5)
    s.text(500, 26, 'two leaves, each about half full', 13, weight='bold')
    leaf_strip(s, 330, 40, left, cap, label='leaf A: 3 of 5')
    leaf_strip(s, 520, 40, right, cap, label='leaf B: 3 of 5', hi=new)
    s.text(350, 150, 'the parent page gets a new pointer to leaf B; if the parent is full, it splits too', 12.5)
    s.text(350, 176, 'keys that only ever grow always land in the last leaf, so they fill it and start a new one instead',
           12, color=MUTED)
    s.save('bd-page-split.svg', OUT)


def key_order():
    s = Svg(700, 270, 'Where new keys land: ever-growing keys always go to the last leaf; random keys land on any leaf')
    leaves = 8
    for row, (title, targets, colour, note) in enumerate([
            ('bigint or UUIDv7: every new key is bigger than the last', [7], ACCENT_OK,
             'every insert lands on the same last page, already in memory, until it fills'),
            ('UUIDv4: every new key is random', [1, 2, 5, 6], ORANGE,
             'a different page almost every time: each one read, changed and written back')]):
        y = 26 + row * 130
        s.text(350, y, title, 13, weight='bold')
        for i in range(leaves):
            fill = '#fde68a' if i in targets else '#f3f4f6'
            s.rect(40 + i * 80, y + 46, 68, 30, fill, INK, 1.2)
            s.text(74 + i * 80, y + 66, f'leaf {i + 1}', 11.5)
        for t in targets:
            x = 74 + t * 80
            s.path(f'M{x},{y + 14} L{x},{y + 42}', colour, 2)
            s.path(f'M{x - 5},{y + 35} L{x},{y + 42} L{x + 5},{y + 35}', colour, 2)
        s.text(350, y + 98, note, 12, color=MUTED)
    s.save('bd-key-order.svg', OUT)


def key_costs():
    bars('leaf-fullness', 'How full the leaves end up after 100,000 inserts (average, %)',
         ['bigint id', 'UUIDv7', 'UUIDv4'], [FULL_NUM, FULL_V7, FULL_V4], '%', highlight=2, fmt='{}')
    bars('pages-dirtied', 'Pages changed by 1,000 more inserts into each 100,000-row table',
         ['bigint id', 'UUIDv7', 'UUIDv4'], [DIRTY_NUM, DIRTY_V7, DIRTY_V4], ' pages', highlight=2)


# ---------------------------------------------------------------- B-Trees and LSM Trees 2

LSM_WRITES, LSM_KEYS, MEM = 40_000, 10_000, 1_000
RUNS = LSM_WRITES // MEM
assert RUNS == 40
ORDER_1_RUN = RUNS // 4            # 'paid' is the last of 4 stages: the newest 10 runs; order 1 is the oldest of them
assert ORDER_1_RUN == 10


def lsm_write_path():
    body = '\n'.join([
        'put [label="put(order:00042, \'paid\')", fillcolor="#f3f4f6"];',
        'wal [label="log the write\\n(append to the end)", fillcolor="#fef3c7"];',
        f'mem [label="memtable in memory\\nholds {MEM:,} entries", fillcolor="#dbeafe"];',
        'flush [label="full? write it out once,\\nsorted, as a new run", fillcolor="#fef3c7"];',
        f'runs [label="runs on disk, newest first\\nnever changed again\\n({RUNS} after {LSM_WRITES:,} writes)", {K("db")[1:-1]}];',
        'comp [label="compaction, in the background:\\nmerge runs, keep the newest copy,\\ndrop tombstones", fillcolor="#d1fae5"];',
        'put -> wal -> mem -> flush -> runs; runs -> comp; comp -> runs [label="one bigger run"];',
    ])
    graph('lsm-write-path', 'An LSM tree never changes data in place: writes go to a memtable, full memtables are '
          'written out as sorted runs, and compaction merges runs later', body, rankdir='TB')


def lsm_read_path():
    s = Svg(700, 210, f'Reading from {RUNS} runs: check the memtable, then each run from newest to oldest, '
            'and stop at the first copy')
    s.text(350, 22, 'get(key): memtable first, then runs newest to oldest', 13, weight='bold')
    boxes = ['mem', '1', '2', '3', '…', '10', '11', '…', '40']
    for i, b in enumerate(boxes):
        x = 30 + i * 72
        fill = '#dbeafe' if b == 'mem' else '#f3f4f6'
        if b == str(ORDER_1_RUN):
            fill = '#d1fae5'
        s.rect(x, 44, 60, 36, fill, INK, 1.2)
        s.text(x + 30, 67, 'memtable' if b == 'mem' else ('run ' + b if b != '…' else '…'), 11)
    s.path(f'M60,100 L{30 + 5 * 72 + 30},100', ACCENT_OK, 2.5)
    s.text(250, 122, f'order:00001 → found in run {ORDER_1_RUN}: 10 runs checked', 12.5)
    s.path(f'M60,148 L{30 + 8 * 72 + 30},148', ORANGE, 2.5)
    s.text(330, 170, f'a key that was never written → every one of the {RUNS} runs checked', 12.5)
    s.text(350, 198, 'real LSM stores keep a small filter per run that says "definitely not here", to skip most runs',
           11.5, color=MUTED)
    s.save('bd-lsm-read-path.svg', OUT)


def tombstone():
    def run_of(stage, n):  # newest-first run number holding the write of `stage` for order n
        oldest_first = (stage * LSM_KEYS + n - 1) // MEM
        return RUNS - oldest_first
    assert [run_of(st, 42) for st in range(4)] == [40, 30, 20, 10]
    assert run_of(3, 1) == ORDER_1_RUN
    s = Svg(660, 206, 'Deleting in an LSM tree writes a tombstone: a newer entry that hides every older copy')
    rows = [('memtable', 'order:00042 → ✝ (tombstone)', '#fee2e2')] + [
        (f'run {run_of(st, 42)}', f'order:00042 → {STAGE}', '#f3f4f6')
        for st, STAGE in reversed(list(enumerate(['pending', 'cooking', 'ready', 'paid'])))]
    for i, (where, what, fill) in enumerate(rows):
        y = 14 + i * 36
        s.text(110, y + 22, where, 12.5, anchor='end', weight='bold')
        s.rect(125, y + 4, 300, 26, fill, INK, 1)
        s.text(275, y + 22, what, 12)
    s.text(450, 40, '← read stops here: "deleted"', 12, anchor='start', color=TRUE_RED)
    s.text(450, 104, 'still on disk,', 12, anchor='start', color=MUTED)
    s.text(450, 122, 'until compaction', 12, anchor='start', color=MUTED)
    s.text(450, 140, 'removes them', 12, anchor='start', color=MUTED)
    s.save('bd-tombstone.svg', OUT)


def compaction():
    bars('compaction', 'Entries on disk for 10,000 orders: every write before compaction, one copy each after',
         ['before (41 runs)', 'after (1 run)'], [LSM_WRITES + 1, LSM_KEYS - 1], ' entries', highlight=1)


if __name__ == '__main__':
    pages_read(); btree_lookup(); btree_levels()
    kitchen_plans(); composite_order(); leftmost(); function_hides(); wal_bytes()
    in_place_update(); page_split(); key_order(); key_costs()
    lsm_write_path(); lsm_read_path(); tombstone(); compaction()
