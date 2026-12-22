"""Draw the pictures for Drogon 018-027 (transactions, listing, indexes, versioning, API docs).

    python3 scripts/diagrams/drogon_batch4.py      # run from the vault root

Output: backend/images/drogon4-*.svg. Every number in a picture, a worked example or a quiz of the
ten lessons is worked out here by a small Python model and asserted before anything is drawn. The
models are the lessons' arithmetic, not observed Drogon or Postgres behaviour.
"""
import os
import re
import sys
from datetime import datetime, timezone
from email.utils import format_datetime

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from svgkit import FONT, INK, save_dot  # noqa: E402
from backend_networking import FILL  # noqa: E402

OUT = os.path.join('backend', 'images')
OK, BAD, DB, IDLE, SVC = FILL['ok'], FILL['bad'], FILL['lb'], FILL['client'], FILL['svc']


def graph(name, title, body, rankdir='TB'):
    assert not set('[]()') & set(title), title
    if rankdir == 'LR':  # lift edge labels off the line
        body = re.sub(r'(-> \w+ \[label="[^"]+)"', r'\1\\n "', body)
    src = (f'digraph {{ bgcolor="white"; pad=0.25; rankdir={rankdir}; nodesep=0.35; ranksep=0.45;\n'
           f'node [fontname="{FONT}", fontsize=13, shape=box, style="rounded,filled", fillcolor="{SVC}", '
           f'color="{INK}", penwidth=1.3, margin="0.15,0.07"];\n'
           f'edge [fontname="{FONT}", fontsize=11, color="{INK}", fontcolor="#374151", arrowsize=0.8];\n'
           f'{body}\n}}')
    save_dot(src, 'drogon4-' + name + '.svg', title + '.', OUT)


# ---------------------------------------------------------------- 018-019: transactions

def as_changes(start, adds):
    return start + sum(adds)


def as_totals(start, adds):
    """Everyone read `start`; the last write wins."""
    return start + adds[-1]


def edit(pot, old, new):
    """(extra plates taken, pot afterwards) for one edit that reads the current quantity."""
    extra = new - old
    assert pot >= extra
    return extra, pot - extra


def both_commit(load, orders):
    return load + sum(orders)


def one_at_a_time(load, orders, limit):
    for n in orders:
        load += n if load + n <= limit else 0
    return load


def can_deadlock(a, b):
    """Two transactions can wait in a circle if they lock two shared rows in opposite orders."""
    shared = [r for r in a if r in b]
    return any(a.index(x) < a.index(y) and b.index(x) > b.index(y) for x in shared for y in shared)


def pause(attempt):
    middle = 20 * (1 << attempt)
    return middle // 2, middle * 3 // 2


def transactions():
    assert as_totals(6, [12, 4]) == 10 and as_changes(6, [12, 4]) == 22
    assert as_changes(3, [10, 5]) == 18 and as_totals(3, [5, 10]) == 13
    assert edit(1, 5, 2) == (-3, 4) and 2 * 1500 == 3000
    assert 40000 + 3000 == 43000 and 11 + 3 == 14 and 14 + 1 == 15
    assert as_changes(20, [8, -3, 6]) == 31 and as_totals(9, [11, 6]) == 15
    assert edit(7, 6, 2) == (-4, 11) and (8 - 4) * 2 == 8
    assert both_commit(28, [2, 2]) == 32 and one_at_a_time(28, [2, 2], 30) == 30
    assert both_commit(26, [3, 4]) == 33 and one_at_a_time(26, [3, 4], 30) == 29
    assert pause(1) == (20, 60) and pause(2) == (40, 120) and 3 * 10 + 60 + 120 == 210
    a, b, c = [4, 2, 7], [2, 9], [7, 4]
    assert [can_deadlock(a, b), can_deadlock(a, c), can_deadlock(b, c)] == [False, True, False]
    assert not can_deadlock(sorted(a), sorted(c))
    assert both_commit(44, [4, 6]) == 54 and one_at_a_time(44, [4, 6], 50) == 48
    assert 4 * 15 + 30 + 80 + 160 == 330
    p, q, r = [1, 5], [5, 1], [5, 8]
    assert [can_deadlock(p, q), can_deadlock(p, r), can_deadlock(q, r)].count(True) == 1

    graph('order-lock', 'Two requests change an order from 2 plates to 5: without a lock both take 3 more plates, 6 in all, and with FOR UPDATE the second reads 5 and takes none', f'''
      a0 [label="SELECT\\nno lock"]; a1 [label="both requests read 2"]; a2 [label="each takes 5 − 2 = 3"];
      a3 [label="6 plates taken\\nfor 3 more", fillcolor="{BAD}"];
      b0 [label="SELECT ...\\nFOR UPDATE"]; b1 [label="first reads 2, takes 3\\nsecond waits"]; b2 [label="second reads 5\\ntakes 5 − 5 = 0"];
      b3 [label="3 plates taken\\nfor 3 more", fillcolor="{OK}"];
      a0 -> a1 -> a2 -> a3; b0 -> b1 -> b2 -> b3;''')
    graph('lost-refill', 'Beans starts at 6: sent as totals the last write leaves 10, sent as changes the two refills add up to 22', f'''
      s [label="6 plates of beans", fillcolor="{DB}"];
      a [label="totals\\nTunde saves 6 + 12 = 18\\nKemi saves 6 + 4 = 10"]; ar [label="the database says 10\\n12 plates lost", fillcolor="{BAD}"];
      b [label="changes\\nadd 12, then add 4"]; br [label="the database says 22", fillcolor="{OK}"];
      s -> a -> ar; s -> b -> br;''')
    graph('shrink', 'An order shrinks from 5 plates to 2: extra is minus 3, the pot goes from 1 to 4, the total is 3000 naira', f'''
      o [label="order: 5 → 2\\nextra = 2 − 5 = −3"]; c [label="1 ≥ −3\\nallowed", fillcolor="{OK}"];
      p [label="pot: 1 − (−3) = 4", fillcolor="{DB}"]; t [label="order: 2 × 1500\\n= ₦3000", fillcolor="{DB}"];
      o -> c; c -> p; c -> t;''')
    graph('snapshot', 'An order commits between two queries: Read Committed shows 12 orders with 43000 naira, Repeatable Read shows 12 orders with 40000 naira', f'''
      q1 [label="query 1: count orders\\n12"]; n [label="a new order commits\\n₦3000", fillcolor="{IDLE}"];
      rc [label="Read Committed\\nquery 2 sees it: ₦43000"]; rr [label="Repeatable Read\\nquery 2 doesn't: ₦40000"];
      a [label="12 orders beside\\n13 orders' money", fillcolor="{BAD}"]; b [label="12 orders beside\\n12 orders' money", fillcolor="{OK}"];
      q1 -> n; n -> rc -> a; n -> rr -> b;''')
    graph('write-skew', 'Both orders count 28 plates: at Read Committed both commit and 32 are waiting, at Serializable the second is refused, runs again, counts 30 and is told the kitchen is full', f'''
      s [label="28 plates waiting, limit 30\\nAda counts 28, Bayo counts 28", fillcolor="{DB}"];
      a [label="Read Committed\\nboth commit"]; ar [label="28 + 2 + 2 = 32 waiting", fillcolor="{BAD}"];
      b [label="Serializable\\nAda commits, Bayo gets 40001"]; b2 [label="Bayo runs again\\ncounts 30, and 30 + 2 > 30"];
      br [label="30 waiting\\nBayo: kitchen-full", fillcolor="{OK}"];
      s -> a -> ar; s -> b -> b2 -> br;''')
    graph('deadlock', 'In opposite orders each transaction holds the row the other needs, in id order the second waits at the first row and both finish', f'''
      a1 [label="Tunde holds jollof\\nKemi holds beans"]; a2 [label="Tunde needs beans\\nKemi needs jollof"]; a3 [label="a circle\\nPostgres ends one: 40P01", fillcolor="{BAD}"];
      b1 [label="both want jollof first\\nTunde holds it"]; b2 [label="Kemi waits\\nholding nothing"]; b3 [label="Tunde finishes\\nthen Kemi does", fillcolor="{OK}"];
      a1 -> a2 -> a3; b1 -> b2 -> b3;''')
    graph('limit', 'Starting at 26 with a limit of 30: Read Committed accepts both orders and ends at 33, Serializable ends at 29', f'''
      s [label="26 waiting\\norders for 3 and 4", fillcolor="{DB}"];
      a [label="Read Committed\\n26 + 3 = 29 fits\\n26 + 4 = 30 fits"]; ar [label="33 waiting\\n3 over the limit", fillcolor="{BAD}"];
      b [label="Serializable\\n26 + 3 = 29 fits\\n29 + 4 = 33 doesn't"]; br [label="29 waiting", fillcolor="{OK}"];
      s -> a -> ar; s -> b -> br;''')
    graph('retry-time', 'Three tries of 10 ms with pauses of up to 60 and 120 ms between them add up to at most 210 ms', f'''
      t1 [label="try 1\\n10 ms"]; p1 [label="pause\\n≤ 60 ms", fillcolor="{IDLE}"]; t2 [label="try 2\\n10 ms"];
      p2 [label="pause\\n≤ 120 ms", fillcolor="{IDLE}"]; t3 [label="try 3\\n10 ms"]; e [label="409\\n≤ 210 ms", fillcolor="{BAD}"];
      t1 -> p1 -> t2 -> p2 -> t3 -> e;''', 'LR')
    graph('batches', 'A and C share dishes 4 and 7 in opposite orders, so they can deadlock; after sorting both take 4 first', f'''
      a [label="not sorted\\nA: 4, 2, 7\\nC: 7, 4"]; a2 [label="A holds 4, needs 7\\nC holds 7, needs 4", fillcolor="{BAD}"];
      b [label="sorted\\nA: 2, 4, 7\\nC: 4, 7"]; b2 [label="both take 4 first\\none waits, both finish", fillcolor="{OK}"];
      a -> a2; b -> b2;''')


# ---------------------------------------------------------------- 020-021: listing

def pages(total, limit):
    return (total + limit - 1) // limit


def on_last(total, limit):
    return total - (pages(total, limit) - 1) * limit


def place(n, limit):
    """(page, place on that page) of item n, both counted from 1."""
    return (n - 1) // limit + 1, (n - 1) % limit + 1


def by_offset(items, limit, page):
    return items[(page - 1) * limit:page * limit]


def after(items, last, limit):
    return [i for i in items if i > last][:limit]


def follow(total, limit):
    """Rows that come back for each page when every page asks for limit + 1."""
    got = []
    while True:
        got.append(min(limit + 1, total))
        if got[-1] <= limit:
            return got
        total -= limit


def listing():
    assert pages(47, 20) == 3 and on_last(47, 20) == 7 and 47 + 19 == 66
    assert (3 - 1) * 10 == 20 and place(58, 15) == (4, 13) and 45 + 13 == 58
    assert pages(128, 25) == 6 and (5 - 1) * 24 == 96 and on_last(68, 12) == 8 and 3 + 1 + 1 == 5
    left = [i for i in range(1, 13) if i not in (2, 4)]
    assert by_offset(left, 5, 2)[0] == 8 and after(left, 5, 5)[0] == 6 and left[:5] == [1, 3, 5, 6, 7]
    left = list(range(4, 13))
    assert by_offset(left, 4, 2) == [8, 9, 10, 11] and after(left, 4, 4) == [5, 6, 7, 8]
    assert follow(27, 10) == [11, 11, 7] and 15 + 1 == 16
    assert 499 * 20 == 9980 and 9980 + 20 == 10000
    assert by_offset(list(range(7, 21)), 6, 2)[0] == 13
    assert len(follow(92, 20)) - 1 == 4 and 49 * 50 + 50 == 2500 and len(follow(30, 10)) == 3

    graph('listing', 'One menu request goes through the reader, which gives one 400 with every mistake, then through SqlParts to a count and a page', f'''
      r [label="GET /menu?q=rice&maxPrice=2000", fillcolor="{IDLE}"]; q [label="QueryReader\\nchecks every parameter"];
      e [label="one 400\\nwith every mistake", fillcolor="{BAD}"]; p [label="SqlParts\\nconditions and values, kept apart"];
      c [label="count(*)\\nhow many match", fillcolor="{DB}"]; l [label="LIMIT and OFFSET\\none page", fillcolor="{DB}"];
      a [label="data and meta", fillcolor="{OK}"];
      r -> q; q -> e [label="  a mistake"]; q -> p [label="  all good"]; p -> c -> a; p -> l -> a;''')
    graph('pages', '47 dishes at 20 a page make two full pages and a last page of 7', f'''
      a [label="page 1\\ndishes 1 to 20"]; b [label="page 2\\ndishes 21 to 40"]; c [label="page 3\\ndishes 41 to 47\\n7 dishes", fillcolor="{OK}"];
      a -> b -> c;''', 'LR')
    graph('marks', 'Two filters take marks 1 and 2, then the limit takes 3 and the offset takes 4', f'''
      a [label="available\\n$1 = true"]; b [label="maxPrice\\n$2 = 2000"]; c [label="LIMIT\\n$3 = 10", fillcolor="{DB}"]; d [label="OFFSET\\n$4 = 20", fillcolor="{DB}"];
      a -> b -> c -> d;''', 'LR')
    graph('place', '57 items come before the 58th, which fills 3 pages of 15 and leaves 12, so it is 13th on page 4', f'''
      a [label="pages 1 to 3\\n3 × 15 = 45 items"]; b [label="page 4\\n12 items before it", fillcolor="{IDLE}"]; c [label="item 58\\n13th on page 4", fillcolor="{OK}"];
      a -> b -> c;''', 'LR')
    graph('skip', 'Page 1 shows orders 1 to 5, then 2 and 4 are finished: skipping 5 starts page 2 at order 8, so 6 and 7 are never shown, a cursor after order 5 starts at 6', f'''
      s [label="page 1: orders 1 2 3 4 5\\nthen 2 and 4 are finished", fillcolor="{DB}"];
      a [label="OFFSET 5\\nskips 1 3 5 6 7"]; ar [label="page 2 starts at 8\\n6 and 7 never shown", fillcolor="{BAD}"];
      b [label="cursor\\nafter order 5"]; br [label="page 2 starts at 6\\nnothing lost", fillcolor="{OK}"];
      s -> a -> ar; s -> b -> br;''')
    graph('lost-orders', 'After orders 1, 2 and 3 are finished, skipping 4 hides orders 5, 6 and 7, a cursor after order 4 shows 5 to 8', f'''
      s [label="still pending: 4 to 12\\nthe cook has seen 1 to 4", fillcolor="{DB}"];
      a [label="OFFSET 4\\nskips 4 5 6 7"]; ar [label="shows 8 9 10 11\\n5 6 7 are lost", fillcolor="{BAD}"];
      b [label="cursor\\nafter order 4"]; br [label="shows 5 6 7 8", fillcolor="{OK}"];
      s -> a -> ar; s -> b -> br;''')
    graph('extra-row', '27 orders at 10 a page: two pages get 11 rows back and send a cursor, the last gets 7 and sends none', f'''
      a [label="page 1\\n11 rows back\\nshow 10"]; b [label="page 2\\n11 rows back\\nshow 10"]; c [label="page 3\\n7 rows back\\nshow 7", fillcolor="{OK}"];
      a -> b [label="cursor"]; b -> c [label="cursor"];''', 'LR')
    graph('late-page', 'Page 500 with an offset walks through 10000 rows, with a cursor it reads 21', f'''
      a [label="OFFSET 9980\\nread 9980 rows\\nthrow them away"]; ar [label="10000 rows walked\\nfor 20 orders", fillcolor="{BAD}"];
      b [label="cursor\\njump to the place\\nin the index"]; br [label="21 rows read\\nfor 20 orders", fillcolor="{OK}"];
      a -> ar; b -> br;''')


# ---------------------------------------------------------------- 022-023: indexes and plans

def seq_scan(total, kept):
    """(rows kept, rows removed by the filter)"""
    return kept, total - kept


def writes(rows, indexes):
    return rows * (1 + indexes)


def pieces(word):
    return [word[i:i + 3] for i in range(len(word) - 2)]


def candidate(name, search):
    words = [p for w in re.findall(r"[a-z0-9]+", name.lower()) for p in pieces(w)]
    return all(p in words for p in pieces(search))


def indexes():
    pending = sum(g % 1000 == 0 for g in range(1, 500001))
    assert pending == 500 and seq_scan(500000, pending)[1] == 499500
    assert 500000 * 30 == 15000000 and round(15000000 / 86400) == 174
    assert seq_scan(80000, 200)[1] == 79800 and 200 / 80000 == 0.0025 and 80000 // 200 == 400
    assert seq_scan(120000, 600)[1] == 119400 and 3 + 249997 == 250000
    assert sum(g % 250 == 0 for g in range(1, 200001)) == 800 and 1000 // 20 == 50
    assert 14400 * 60 == 864000 == 10 * 86400 and 400 + 21 == 421
    assert writes(1, 4) == 5 and writes(2000, 4) == 10000 and writes(2000, 6) == 14000
    assert (14000 - 10000) / 10000 == 0.4 and 30000000 // 500000 == 60 and 60 // 4 == 15
    assert [len(pieces(w)) for w in ('beans', 'rice', 'ri')] == [3, 2, 0]
    assert pieces('beans') == ['bea', 'ean', 'ans'] and pieces('rice') == ['ric', 'ice']
    assert candidate('Ofada rice', 'rice') and not candidate('Ice cream', 'rice')
    assert candidate("Eric's ice cream", 'rice') and 'rice' not in "eric's ice cream"
    assert writes(800, 5) == 4800 and 45 // 5 == 9 and 1500 * 2 == 3000
    assert pieces('chicken') == ['chi', 'hic', 'ick', 'cke', 'ken']

    graph('two-plans', 'With the index Postgres reads 21 entries and stops, without it Postgres reads 500000 rows, keeps 500, sorts them and takes 21', f'''
      a [label="Index Scan\\nreads 21 entries, in order"]; ar [label="Limit\\n21 rows", fillcolor="{OK}"];
      b [label="Seq Scan\\nreads 500,000 rows", fillcolor="{BAD}"]; b2 [label="Filter\\nthrows away 499,500"]; b3 [label="Sort\\nneeds all 500 first"]; br [label="Limit\\n21 rows", fillcolor="{OK}"];
      a -> ar; b -> b2 -> b3 -> br;''')
    graph('column-order', 'The index on status, created_at and id has two parts, each in time order, so any status in time order needs a different index that starts with created_at', f'''
      a [label="index: status, created_at, id", fillcolor="{DB}"]; p [label="pending\\noldest ... newest", fillcolor="{OK}"]; r [label="ready\\noldest ... newest"];
      b [label="index: created_at, id", fillcolor="{DB}"]; all [label="every order\\noldest ... newest", fillcolor="{OK}"];
      a -> p; a -> r; b -> all;''')
    graph('wasted', 'A scan reads 80000 rows, throws away 79800 and keeps 200, which is a quarter of one percent', f'''
      s [label="Seq Scan\\n80,000 rows read", fillcolor="{DB}"]; k [label="200 kept\\n0.25%", fillcolor="{OK}"]; r [label="79,800 removed\\nby the filter", fillcolor="{BAD}"];
      s -> k; s -> r;''')
    graph('which-index', 'For one dish since a date, the index on dish_id then created_at reads one run in order, the other two read too much or need a sort', f'''
      q [label="dish 3, since a date,\\nin time order", fillcolor="{DB}"];
      a [label="created_at, dish_id\\nevery dish since then", fillcolor="{BAD}"]; b [label="dish_id\\nright dish, then a sort", fillcolor="{IDLE}"]; c [label="dish_id, created_at\\none run, in order", fillcolor="{OK}"];
      q -> a; q -> b; q -> c;''')
    graph('seed', '500000 orders at 30 seconds apart cover about 174 days, one in 1000 is pending, which is 500', f'''
      s [label="500,000 orders\\none every 30 seconds", fillcolor="{DB}"]; d [label="15,000,000 seconds\\nabout 174 days"]; p [label="1 in 1000 pending\\n500 orders", fillcolor="{OK}"];
      s -> d; s -> p;''')
    graph('concurrently', 'A plain build makes three new orders wait until it ends, a concurrent build lets them through and collects them in a second pass', f'''
      a [label="CREATE INDEX\\nthe table is locked for writing"]; a2 [label="3 new orders wait", fillcolor="{BAD}"]; a3 [label="the build ends\\nthe orders go in"];
      b [label="CREATE INDEX CONCURRENTLY\\nfirst pass"]; b2 [label="3 new orders go straight in", fillcolor="{OK}"]; b3 [label="second pass\\nadds those 3"];
      a -> a2 -> a3; b -> b2 -> b3;''')
    graph('index-cost', 'One new order is written to the table and to each of its four indexes, which is five writes', f'''
      o [label="one new order", fillcolor="{IDLE}"]; t [label="the orders table", fillcolor="{DB}"];
      i1 [label="primary key"]; i2 [label="dish_id"]; i3 [label="status,\\ncreated_at, id"]; i4 [label="created_at,\\nid"];
      o -> t; o -> i1; o -> i2; o -> i3; o -> i4;''')
    graph('trigram', "The search rice gives the pieces ric and ice: Ice cream has only one, Ofada rice has both and is kept, Eric's ice cream has both but fails the final check", f'''
      s [label="search: rice\\npieces: ric, ice", fillcolor="{DB}"];
      a [label="Ice cream\\nonly ice"]; b [label="Ofada rice\\nric and ice"]; c [label="Eric's ice cream\\nric and ice"];
      ar [label="never a candidate", fillcolor="{IDLE}"]; br [label="contains rice\\nkept", fillcolor="{OK}"]; cr [label="no rice in it\\nthrown out", fillcolor="{BAD}"];
      s -> a -> ar; s -> b -> br; s -> c -> cr;''')
    graph('writes-day', '2000 orders a day cost 10000 writes with 4 indexes and 14000 with 6', f'''
      o [label="2000 orders a day", fillcolor="{DB}"]; a [label="4 indexes\\n2000 × 5 = 10,000 writes", fillcolor="{OK}"]; b [label="6 indexes\\n2000 × 7 = 14,000 writes", fillcolor="{BAD}"];
      o -> a; o -> b;''')
    graph('blocked', 'A build of 60 seconds with an order every 4 seconds leaves 15 orders waiting, a concurrent build leaves none', f'''
      a [label="plain build\\n60 seconds locked"]; ar [label="60 ÷ 4 = 15\\norders waiting", fillcolor="{BAD}"];
      b [label="concurrent build\\nslower, not locked"]; br [label="0 orders waiting", fillcolor="{OK}"];
      a -> ar; b -> br;''')
    graph('pieces', 'Beans gives bea, ean and ans, rice gives ric and ice, ri gives none', f'''
      a [label="beans"]; ar [label="bea  ean  ans", fillcolor="{OK}"]; b [label="rice"]; br [label="ric  ice", fillcolor="{OK}"]; c [label="ri"]; cr [label="no pieces", fillcolor="{BAD}"];
      a -> ar; b -> br; c -> cr;''')


# ---------------------------------------------------------------- 024-025: versioning

INT_MAX = 2**31 - 1


def accepts(kobo):
    return 100 <= kobo <= 10_000_000 and kobo % 100 == 0


def price_range(low, high, unit):
    return (low + unit - 1) // unit, high // unit


def versioning():
    assert 1500 * 100 == 150000 and 30_000_000 * 100 == 3_000_000_000 > INT_MAX
    assert (2**63 - 1) // 3_000_000_000 > 3_000_000_000
    assert [accepts(k) for k in (250000, 250050, 99, 10_000_000)] == [True, False, False, True]
    assert 250050 % 100 == 50 and 87650 % 100 == 50 and 4250 * 100 == 425000 and INT_MAX // 100 == 21474836
    assert 8 * 3 + 6 + 2 == 32 and 32 - 16 == 16 and 9 * 4 + 7 == 43
    old, gone = datetime(2027, 1, 1, tzinfo=timezone.utc), datetime(2027, 7, 1, tzinfo=timezone.utc)
    assert (gone - old).days == 181 == 31 + 28 + 31 + 30 + 31 + 30
    assert int(old.timestamp()) == 1798761600 and format_datetime(gone, usegmt=True) == 'Thu, 01 Jul 2027 00:00:00 GMT'
    assert (datetime(2027, 6, 1) - datetime(2027, 3, 1)).days == 92
    assert price_range(120050, 199990, 100) == (1201, 1999) and price_range(75025, 0, 100)[0] == 751
    assert 1200 / 8000 == 0.15

    graph('breaking', 'Safe changes add something a client can ignore, breaking changes remove, rename or tighten something it relies on', f'''
      q [label="would last year's client\\nstill work?", fillcolor="{DB}"];
      a [label="yes: safe\\nnew route\\nnew field in the answer\\nnew optional input\\nlooser rule", fillcolor="{OK}"];
      b [label="no: breaking\\nfield removed or renamed\\nsame name, new meaning\\ninput now required\\nstricter rule, new status code", fillcolor="{BAD}"];
      q -> a; q -> b;''')
    graph('two-shapes', 'One stored dish costing 1500 naira goes to version 1 as priceNaira 1500 and to version 2 as 150000 kobo with a currency', f'''
      d [label="one Dish\\npriceNaira = 1500", fillcolor="{DB}"]; p1 [label="dishV1"]; p2 [label="dishV2\\n1500 × 100"];
      a [label="priceNaira: 1500", fillcolor="{OK}"]; b [label="price:\\namount 150000, currency NGN", fillcolor="{OK}"];
      d -> p1 -> a; d -> p2 -> b;''')
    graph('six-changes', 'Of six changes, three are safe and three are breaking', f'''
      a [label="3 safe\\nadd spicy\\nnames up to 120\\nnew route", fillcolor="{OK}"]; b [label="3 breaking\\nrename available\\nnames up to 40\\n202 instead of 201", fillcolor="{BAD}"];
      s [label="6 changes", fillcolor="{DB}"]; s -> a; s -> b;''')
    graph('too-big', 'Thirty million naira is three billion kobo, which is more than an int can hold but easy for an int64', f'''
      k [label="30,000,000 × 100\\n= 3,000,000,000 kobo", fillcolor="{DB}"]; a [label="int\\nat most 2,147,483,647\\ntoo small", fillcolor="{BAD}"]; b [label="int64_t\\nabout 9 billion billion\\nfits", fillcolor="{OK}"];
      k -> a; k -> b;''')
    graph('amounts', '250000 and 10000000 kobo are accepted, 250050 and 99 are refused', f'''
      a [label="250000\\n₦2500", fillcolor="{OK}"]; b [label="10000000\\n₦100000", fillcolor="{OK}"]; c [label="250050\\n50 kobo left over", fillcolor="{BAD}"]; d [label="99\\nless than ₦1", fillcolor="{BAD}"];
      s [label="checkMoney", fillcolor="{DB}"]; s -> a; s -> b; s -> c; s -> d;''')
    graph('mounts', 'One function mounts the same eight routes at three addresses, all of them use one MenuService', f'''
      m [label="mountMenu\\n8 routes", fillcolor="{DB}"]; a [label="/menu\\nversion 1", fillcolor="{IDLE}"]; b [label="/v1/menu\\nversion 1", fillcolor="{IDLE}"]; c [label="/v2/menu\\nversion 2"];
      s [label="one MenuService", fillcolor="{OK}"]; m -> a -> s; m -> b -> s; m -> c -> s;''')
    graph('vary', 'Without Vary a cache gives the stored version 2 answer to an old client, with Vary it keeps one answer for each version', f'''
      a [label="new client: Api-Version 2\\nthe cache stores the answer"]; a2 [label="old client asks for /menu"]; a3 [label="no Vary\\nit gets version 2", fillcolor="{BAD}"];
      b [label="new client: Api-Version 2\\nthe cache stores it for 2"]; b2 [label="old client asks for /menu"]; b3 [label="Vary: Api-Version\\nit gets version 1", fillcolor="{OK}"];
      a -> a2 -> a3; b -> b2 -> b3;''')
    graph('retire', 'Version 1 goes from normal, to deprecated in January, to switched off in July, then its code is deleted', f'''
      a [label="normal"]; b [label="1 Jan 2027\\ndeprecated\\n200 + headers", fillcolor="{IDLE}"]; c [label="1 Jul 2027\\nsunset\\n410 Gone", fillcolor="{BAD}"]; d [label="later\\ncode deleted", fillcolor="{OK}"];
      a -> b -> c -> d;''', 'LR')
    graph('count-32', 'Three mounts of 8 menu operations, 6 for orders and 2 root routes make 32', f'''
      a [label="menu\\n8 × 3 = 24"]; b [label="orders\\n6"]; c [label="root\\n2"]; t [label="32 operations", fillcolor="{OK}"];
      a -> t; b -> t; c -> t;''')
    graph('window', 'January to June 2027 is 181 days between the deprecation date and the sunset date', f'''
      a [label="1 Jan 2027\\ndeprecated", fillcolor="{IDLE}"]; m [label="31 + 28 + 31 + 30 + 31 + 30\\n= 181 days"]; b [label="1 Jul 2027\\nsunset", fillcolor="{BAD}"];
      a -> m -> b;''', 'LR')
    graph('range', '120050 kobo rounds up to 1201 naira, 199990 kobo rounds down to 1999 naira', f'''
      a [label="minPrice 120050\\n₦1200.50"]; ar [label="round up\\n₦1201", fillcolor="{OK}"]; b [label="maxPrice 199990\\n₦1999.90"]; br [label="round down\\n₦1999", fillcolor="{OK}"];
      a -> ar; b -> br;''')


# ---------------------------------------------------------------- 026-027: API docs

MONEY = [dict(name='amount', type='integer', min=100, max=10_000_000, step=100), dict(name='currency', type='string', only='NGN')]
NEW_DISH = [dict(name='name', type='string', min=1, max=80), dict(name='price', type='object', fields=MONEY)]


def check(shape, body, prefix=''):
    """The lesson's check(), row by row: the path of each problem."""
    bad = []
    for f in shape:
        path = prefix + f['name']
        if f['name'] not in body:
            bad.append(path)
        elif f['type'] == 'object':
            bad += check(f['fields'], body[f['name']], path + '.')
        else:
            v = body[f['name']]
            size = len(v.strip()) if f['type'] == 'string' else v
            if ('only' in f and v != f['only']) or size < f.get('min', size) or size > f.get('max', size) or size % f.get('step', 1):
                bad.append(path)
    return bad


def letters(text):
    return sum((b & 0xC0) != 0x80 for b in text.encode())


def api_docs():
    assert check(NEW_DISH, {'name': '  ', 'price': {'amount': 250050}}) == ['name', 'price.amount', 'price.currency']
    assert check(NEW_DISH, {'name': 'Jollof', 'price': {'amount': 150000, 'currency': 'NGN'}}) == []
    word = '\u1eb8ja'
    assert len(word.encode()) == 5 and letters(word) == len(word) == 3 and len('Jollof'.encode()) == letters('Jollof')
    assert len('₦4500'.encode()) == 7 and letters('₦4500') == 5
    assert len(range(5, 101, 5)) == 20 and (4 - 1) + 3 == 6
    assert 8 + 8 + 6 == 22 and 32 - 22 == 10 == 8 + 2 and 8 + 6 == 14 and 28 - 6 == 22
    routes = {'GET /v2/menu', 'GET /v2/menu/{dishId}/photo', 'GET /v2/openapi.json', 'GET /health'}
    ours = {r for r in routes if r.split()[1].startswith(('/v1/', '/v2/', '/orders')) and not r.endswith('/openapi.json')}
    assert ours - {'GET /v2/menu'} == {'GET /v2/menu/{dishId}/photo'}
    assert 27 - 21 - 2 == 4 and 5 + 5 + 7 == 17 == 24 - 7 and 9 + 17 == 26 and 150 * 20 - (150 + 40 * 20) == 2050

    graph('one-table', 'One shape goes to jsonSchema, which writes the description, and to check, which refuses bad input, so both always have the same limits', f'''
      t [label="one Shape\\nname: 1 to 80 characters", fillcolor="{DB}"]; j [label="jsonSchema"]; c [label="check"];
      jr [label="the document says\\nmaxLength 80", fillcolor="{OK}"]; cr [label="81 characters\\nget a 400", fillcolor="{OK}"];
      t -> j -> jr; t -> c -> cr;''')
    graph('money-schema', 'The amount row becomes minimum, maximum and multipleOf, the currency row becomes an enum with one value', f'''
      a [label="amount\\nmin 100, max 10,000,000, step 100", fillcolor="{DB}"]; ar [label="minimum 100\\nmaximum 10000000\\nmultipleOf 100", fillcolor="{OK}"];
      b [label="currency\\nonly NGN", fillcolor="{DB}"]; br [label="enum: NGN", fillcolor="{OK}"];
      a -> ar; b -> br;''')
    graph('three-issues', "The body has 3 issues: an empty name, an amount that isn't a multiple of 100, no currency", f'''
      b [label="the body", fillcolor="{DB}"]; n [label="name\\n0 characters left", fillcolor="{BAD}"]; p [label="price\\nlook inside"];
      a [label="price.amount\\n50 kobo left over", fillcolor="{BAD}"]; c [label="price.currency\\nnot there", fillcolor="{BAD}"];
      b -> n; b -> p; p -> a; p -> c;''')
    graph('bytes', 'The word Ẹja has 5 bytes and 3 characters, because the first letter takes 3 bytes', f'''
      w [label="Ẹja", fillcolor="{DB}"]; a [label="Ẹ\\n3 bytes", fillcolor="{BAD}"]; b [label="j\\n1 byte"]; c [label="a\\n1 byte"]; t [label="5 bytes\\n3 characters", fillcolor="{OK}"];
      w -> a -> t; w -> b -> t; w -> c -> t;''')
    graph('refs', 'Three operations point at one Problem and at one Dish, so each piece is written once', f'''
      a [label="listDishes"]; b [label="getDish"]; c [label="addDish"]; p [label="Problem\\nwritten once", fillcolor="{OK}"]; d [label="Dish\\nwritten once", fillcolor="{OK}"];
      a -> d; b -> d; c -> d; a -> p; b -> p; c -> p;''')
    graph('audit', "Drogon's list and the table are compared: a route in both is fine, a route only in Drogon's list stops the build", f'''
      l [label="Drogon's list\\ngetHandlersInfo", fillcolor="{DB}"]; t [label="our table\\nof operations", fillcolor="{DB}"]; c [label="compare"];
      a [label="in both\\nfine", fillcolor="{OK}"]; b [label="only in Drogon's list\\nstop the build", fillcolor="{BAD}"];
      l -> c; t -> c; c -> a; c -> b;''')
    graph('described', 'Of 32 operations, 22 are described and 10 are left out on purpose: 8 on the old menu address and 2 root routes', f'''
      t [label="32 operations", fillcolor="{DB}"]; a [label="22 described\\n8 + 8 + 6", fillcolor="{OK}"]; b [label="10 left out\\n8 on /menu, 2 root", fillcolor="{IDLE}"];
      t -> a; t -> b;''')
    graph('two-docs', 'Each document has 14 operations, 28 in total, the 6 order operations are in both', f'''
      m1 [label="8 on /v1/menu"]; o [label="6 for orders", fillcolor="{DB}"]; m2 [label="8 on /v2/menu"]; d1 [label="v1.json\\n14 operations", fillcolor="{OK}"]; d2 [label="v2.json\\n14 operations", fillcolor="{OK}"];
      m1 -> d1; o -> d1; o -> d2; m2 -> d2;''')
    graph('photo', 'Of four routes the audit accepts one, skips two and reports the photo route', f'''
      l [label="Drogon's list", fillcolor="{DB}"]; a [label="/v2/menu\\ndescribed", fillcolor="{OK}"]; b [label="/v2/menu/ID/photo\\nnot described", fillcolor="{BAD}"]; c [label="/v2/openapi.json\\nskipped", fillcolor="{IDLE}"]; d [label="/health\\nskipped", fillcolor="{IDLE}"];
      l -> a; l -> b; l -> c; l -> d;''')


if __name__ == '__main__':
    transactions()
    listing()
    indexes()
    versioning()
    api_docs()
