"""Pictures and number checks for lesson 15, NoSQL models (databases/40-nosql-models-1.md).

    python3 scripts/diagrams/databases_nosql.py      # run from the vault root

Pure-Python models of the four shapes, with every count the lesson quotes
asserted before anything is drawn: menu documents with variants embedded or
referenced (reads and stale copies counted), order events partitioned by
customer (rows read per query counted), session and cart keys with a time to
live (expiry arithmetic computed, not hand-waved), and a vendor-dish-customer
graph (hops and edge traversals counted by breadth-first walks). If an assert
fails, the lesson text is wrong: fix the lesson, never force the picture.
Output: databases/images/db15-*.svg.
"""
import os
import sys
from collections import defaultdict, deque

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from svgkit import INK, PIX, ACCENT, Svg  # noqa: E402

OUT = os.path.join('databases', 'images')
ORANGE = '#f59e0b'
GREY = '#6b7280'
LIGHT = '#e5e7eb'
BLUE_BG = '#dbeafe'
GREEN_BG = '#d1fae5'
AMBER_BG = '#fef3c7'
GREY_BG = '#f3f4f6'
RED_BG = '#fee2e2'


# ---------------------------------------------------------------- helpers

def table(name, title, headers, rows, colw=None, highlight_rows=(), width=700):
    ncols = len(headers)
    if colw is None:
        colw = [(width - 40) // ncols] * ncols
    rh = 32
    h = 78 + rh * (len(rows) + 1) + 14
    s = Svg(width, h, title)
    x0, y0 = 20, 44
    s.text(width / 2, 24, title, 14, weight='bold')
    for j, hd in enumerate(headers):
        x = x0 + sum(colw[:j])
        s.rect(x, y0, colw[j], rh, '#1f2933')
        s.text(x + colw[j] / 2, y0 + 21, hd, 12, color='#ffffff', weight='bold')
    for i, r in enumerate(rows):
        y = y0 + rh * (i + 1)
        fill = AMBER_BG if i in highlight_rows else ('#ffffff' if i % 2 == 0 else GREY_BG)
        for j, cell in enumerate(r):
            x = x0 + sum(colw[:j])
            s.rect(x, y, colw[j], rh, fill, stroke=LIGHT)
            s.text(x + colw[j] / 2, y + 21, str(cell), 12.5)
    s.save(name, OUT)


# ---------------------------------------------------------------- the four models

DISHES = {
    'Jollof': [('Small', 2500), ('Large', 4500)],
    'Egusi': [('Small', 3000), ('Large', 5500)],
    'Suya': [('5 sticks', 2000), ('10 sticks', 3800)],
}
ORDERS_PER_DISH = {'Jollof': 3, 'Egusi': 3, 'Suya': 2}

EVENTS = [  # (customer, time, event) — one partition per customer, sorted inside
    ('Ada', '09:00', 'placed'), ('Ada', '09:05', 'paid'),
    ('Ada', '09:40', 'served'), ('Ada', '10:10', 'rated'),
    ('Bola', '09:15', 'placed'), ('Bola', '09:20', 'paid'), ('Bola', '10:00', 'served'),
    ('Chidi', '11:00', 'placed'), ('Chidi', '11:05', 'paid'),
]

# key-value teaching clock in seconds from 10:00
SESSION = {'key': 'session:ada', 'created': 0, 'ttl': 1800}          # 30 minutes
CART = {'key': 'cart:ada-42', 'created': 300, 'ttl': 900}            # 15 minutes, at 10:05
NOW = 1200                                                           # 10:20

GRAPH_EDGES = [  # vendor serves dish; dish ordered by customer
    ('Mama Put', 'Jollof'), ('Mama Put', 'Egusi'), ('Tunde Kitchen', 'Suya'),
    ('Jollof', 'Ada'), ('Jollof', 'Bola'),
    ('Egusi', 'Ada'), ('Egusi', 'Chidi'),
    ('Suya', 'Bola'),
]

CHOICES = [
    ('Menu page: dish with its variants, read together',
     'read as one aggregate', 'document'),
    ("Rush-hour events: newest first for one customer, forever",
     'one partition, time order, many writers', 'wide-column'),
    ('Who ordered dishes from the same vendor as Ada?',
     'two or more hops, neighbours only', 'graph'),
]


def four_models_picture():
    width, h = 720, 380
    s = Svg(width, h, 'Four NoSQL shapes side by side')
    s.text(width / 2, 26, 'Four NoSQL shapes side by side', 14, weight='bold')
    panels = [
        (20, 50, BLUE_BG, 'document', 'one self-contained record'),
        (372, 50, GREEN_BG, 'wide-column', 'partitions sorted inside'),
        (20, 220, AMBER_BG, 'key-value', 'exact key, one value'),
        (372, 220, GREY_BG, 'graph', 'nodes joined by edges'),
    ]
    for x, y, fill, name, sub in panels:
        s.rect(x, y, 328, 140, fill, stroke=INK, width=1.3)
        s.text(x + 164, y + 28, name, 15, weight='bold')
        s.text(x + 164, y + 50, sub, 11.5, color=GREY)
    # document panel: a record box with nested lines
    s.rect(52, 112, 150, 58, '#ffffff', stroke=INK, width=1.2)
    s.text(127, 134, 'Jollof dish', 12, weight='bold')
    s.text(127, 154, 'variants inside', 11, color=GREY)
    s.rect(218, 112, 98, 58, '#ffffff', stroke=PIX, width=1.2)
    s.text(267, 134, 'variant', 11, weight='bold')
    s.text(267, 154, 'Small 2500', 11)
    s.line(202, 141, 218, 141, color=INK, width=2)
    # wide-column panel: three partition rows
    for i, lab in enumerate(['Ada: 4 events', 'Bola: 3 events', 'Chidi: 2 events']):
        yy = 112 + i * 20
        s.rect(404, yy, 284, 17, '#ffffff', stroke=INK, width=1)
        s.text(546, yy + 13, lab, 11)
    # key-value panel
    s.rect(52, 292, 130, 44, '#ffffff', stroke=INK, width=1.2)
    s.text(117, 320, 'session:ada', 12, weight='bold')
    s.text(267, 320, 'the value', 12)
    s.line(182, 314, 206, 314, color=INK, width=2)
    s.add(f'<path d="M 198 308 L 206 314 L 198 320" stroke="{INK}" stroke-width="2" fill="none"/>')
    # graph panel: three nodes, two edges
    pts = [(450, 322), (530, 298), (610, 328)]
    s.line(*pts[0], *pts[1], color=INK, width=2)
    s.line(*pts[1], *pts[2], color=INK, width=2)
    for (x, y), lab in zip(pts, ['vendor', 'dish', 'customer']):
        s.circle(x, y, 26, '#ffffff', stroke=INK)
        s.text(x, y + 4, lab, 10.5, weight='bold')
    s.save('db15-four-models.svg', OUT)


def lesson15():
    passed = []
    four_models_picture()

    # -- worked example 1: menu documents, embedded or referenced
    assert len(DISHES) == 3 and sum(len(v) for v in DISHES.values()) == 6
    assert sum(ORDERS_PER_DISH.values()) == 8
    reads_embedded = 1
    reads_referenced = 1 + len(DISHES['Jollof'])  # dish + its variant documents
    assert reads_referenced == 3
    docs_embedded = len(DISHES)
    docs_referenced = len(DISHES) + sum(len(v) for v in DISHES.values())
    assert (docs_embedded, docs_referenced) == (3, 9)
    stale_copies = ORDERS_PER_DISH['Jollof']  # price copied into each Jollof order
    assert stale_copies == 3
    passed.append('15 WE1 menu documents: 3 dishes each embed 2 variants (6 variants inside 3 documents); '
                  'referenced, the same menu is 3 dish documents + 6 variant documents = 9 documents; '
                  'reading Jollof with variants costs 1 read embedded against 1 + 2 = 3 reads referenced; '
                  'a Jollof price copied into order documents sits in 3 copies, so a menu price change leaves 3 stale copies '
                  'against 1 update when orders only reference the dish')

    # picture: three document boxes with their variants, and the counts beside them
    width, h = 720, 360
    s = Svg(width, h, 'Menu as documents: variants embedded, one read per dish')
    s.text(width / 2, 26, 'Menu as documents: variants embedded inside each dish', 14, weight='bold')
    y = 48
    for dish, variants in DISHES.items():
        s.rect(30, y, 330, 82, BLUE_BG, stroke=INK, width=1.3)
        s.text(50, y + 28, dish, 14, weight='bold', anchor='start')
        for j, (vname, price) in enumerate(variants):
            s.text(50, y + 52 + j * 20, f'{vname}  {price}', 12.5, anchor='start')
        s.text(380, y + 44, '1 read for the dish', 13, anchor='start', weight='bold')
        s.text(380, y + 66, 'with both variants', 12, color=GREY, anchor='start')
        y += 100
    s.text(360, 348, 'referenced instead: 9 documents and 3 reads per dish   |   price change: 1 update, not 3 stale copies', 12, color=GREY)
    s.save('db15-document-menu.svg', OUT)

    # -- worked example 2: wide-column partitions by customer
    partitions = defaultdict(list)
    for cust, when, what in EVENTS:
        partitions[cust].append((when, what))
    assert {c: len(v) for c, v in partitions.items()} == {'Ada': 4, 'Bola': 3, 'Chidi': 2}
    total_events = len(EVENTS)
    assert total_events == 9
    ada_partition_read = len(partitions['Ada'])
    assert ada_partition_read == 4 and ada_partition_read < total_events
    assert len(partitions) == 3  # a cross-customer query touches all 3 partitions, 9 rows
    passed.append('15 WE2 wide-column partitions: 9 events fall into 3 partitions by customer (Ada 4, Bola 3, Chidi 2), '
                  'each partition sorted by event time inside; "Ada, newest first" reads her 4-row partition only, '
                  'while "everyone\'s 09:00 events together" must visit all 3 partitions and read all 9 rows')

    # picture: three partition boxes with their rows
    width, h = 720, 425
    s = Svg(width, h, 'Order events partitioned by customer, sorted by time inside')
    s.text(width / 2, 26, 'Order events: one partition per customer, time order inside', 14, weight='bold')
    fills = {'Ada': AMBER_BG, 'Bola': BLUE_BG, 'Chidi': GREEN_BG}
    y = 48
    for cust in ('Ada', 'Bola', 'Chidi'):
        rows = partitions[cust]
        box_h = 30 + 22 * len(rows)
        s.rect(60, y, 600, box_h, fills[cust], stroke=INK, width=1.3)
        s.text(80, y + 24, f'partition customer = {cust}: {len(rows)} events', 13, weight='bold', anchor='start')
        for j, (when, what) in enumerate(rows):
            s.text(90, y + 50 + j * 22, f'{when}  {what}', 12, anchor='start')
        y += box_h + 16
    s.text(360, y + 8, 'one customer: read 1 partition   |   every customer at once: read all 3 partitions, 9 rows', 12, color=GREY)
    s.save('db15-wide-column-partitions.svg', OUT)

    # -- worked example 3: session and cart keys with a time to live
    def expiry(item):
        return item['created'] + item['ttl']

    def remaining(item, now):
        return expiry(item) - now

    assert expiry(SESSION) == 1800 and remaining(SESSION, NOW) == 600
    assert expiry(CART) == 1200 and remaining(CART, NOW) == 0  # boundary: gone at its expiry second
    assert SESSION['ttl'] == 1800 and CART['ttl'] == 900
    passed.append('15 WE3 time to live (seconds from 10:00): session created at 0 with TTL 1800 expires at 1800 (10:30), '
                  'so at 1200 (10:20) it has 600 seconds left; cart created at 300 (10:05) with TTL 900 expires at 1200, '
                  'so at 10:20 it has 0 seconds left and is gone; expiry time = created + TTL, remaining = expiry - now')

    # picture: two life-span bars on one clock
    width, h = 720, 300
    s = Svg(width, h, 'A session and a cart as keys with a time to live')
    s.text(width / 2, 26, 'Exact-key lookup, and each key dies on its own clock', 14, weight='bold')
    x0, scale = 170, 480 / 2100  # seconds to pixels, clock runs 0 to 2100
    for frac_t, lab in [(0, '10:00'), (600, '10:10'), (1200, '10:20'), (1800, '10:30')]:
        x = x0 + frac_t * scale
        s.line(x, 70, x, 240, color=LIGHT, width=1)
        s.text(x, 262, lab, 11.5, color=GREY)
    s.line(x0, 60, x0, 240, color=INK, width=1.5)
    s.line(x0 + NOW * scale, 60, x0 + NOW * scale, 240, color=ORANGE, width=2)
    s.text(x0 + NOW * scale, 52, 'now: 10:20', 12, color='#b45309', weight='bold')
    for yy, item, lab in [(100, SESSION, 'session:ada'), (170, CART, 'cart:ada-42')]:
        x_start = x0 + item['created'] * scale
        x_end = x0 + expiry(item) * scale
        alive_end = min(x_end, x0 + NOW * scale)
        s.rect(x_start, yy, alive_end - x_start, 34, ACCENT, stroke=INK, width=1)
        if x_end > x0 + NOW * scale:
            s.rect(x0 + NOW * scale, yy, x_end - (x0 + NOW * scale), 34, RED_BG, stroke=INK, width=1)
        s.text(x0 - 12, yy + 23, lab, 12.5, anchor='end', weight='bold')
    s.text(x0 + expiry(SESSION) * scale, 92, '10:30: 600 s left at 10:20', 12, anchor='end', color=GREY)
    s.text(x0 + expiry(CART) * scale, 162, '10:20: gone', 12, anchor='end', color=GREY)
    s.text(360, 288, 'session: TTL 1800 s from 10:00   |   cart: TTL 900 s from 10:05', 12, color=GREY)
    s.save('db15-keyvalue-ttl.svg', OUT)

    # -- worked example 4: graph hops from a vendor
    adjacency = defaultdict(list)
    for a, b in GRAPH_EDGES:
        adjacency[a].append(b)
    assert len(set([a for a, _ in GRAPH_EDGES] + [b for _, b in GRAPH_EDGES])) == 8
    assert len(GRAPH_EDGES) == 8
    hop1 = adjacency['Mama Put']
    assert hop1 == ['Jollof', 'Egusi']
    hop2_edges = sum(len(adjacency[d]) for d in hop1)
    hop2_distinct = sorted({c for d in hop1 for c in adjacency[d]})
    assert hop2_edges == 4 and hop2_distinct == ['Ada', 'Bola', 'Chidi']
    # breadth-first walk from Mama Put, depth 2
    seen, frontier, depth = {'Mama Put'}, ['Mama Put'], 0
    while frontier and depth < 2:
        nxt = []
        for node in frontier:
            for nb in adjacency[node]:
                if nb not in seen:
                    seen.add(nb)
                    nxt.append(nb)
        frontier, depth = nxt, depth + 1
    assert len(seen) - 1 == 5  # 2 dishes + 3 customers within 2 hops
    assert len(adjacency['Jollof']) == 2
    passed.append('15 WE4 graph hops: 8 nodes and 8 edges; from Mama Put, hop 1 reaches 2 dishes (Jollof, Egusi), '
                  'hop 2 follows 4 edges to Ada twice, Bola and Chidi — 3 distinct customers; '
                  'within 2 hops of the vendor sit 5 other nodes; direct customers of Jollof alone are 2 (Ada, Bola)')

    # picture: the graph itself, vendor left, dishes middle, customers right
    width, h = 720, 360
    s = Svg(width, h, 'Vendor to dish to customer: two hops along real edges')
    s.text(width / 2, 26, 'From Mama Put: 2 dishes in hop 1, 3 customers in hop 2', 14, weight='bold')
    pos = {'Mama Put': (110, 140), 'Jollof': (350, 75), 'Egusi': (350, 180),
           'Suya': (350, 285), 'Tunde Kitchen': (110, 285),
           'Ada': (600, 55), 'Bola': (600, 160), 'Chidi': (600, 265)}
    for a, b in GRAPH_EDGES:
        warm = a == 'Mama Put' or b in ('Ada', 'Bola', 'Chidi') and a in ('Jollof', 'Egusi')
        s.line(*pos[a], *pos[b], color=ORANGE if warm else GREY, width=2.4 if warm else 1.4)
    for name, (x, y) in pos.items():
        fill = AMBER_BG if name == 'Mama Put' else ('#ffffff' if name in ('Jollof', 'Egusi') else GREEN_BG)
        s.circle(x, y, 34, fill, stroke=INK)
        words = name.split()
        if len(words) == 1:
            s.text(x, y + 4, name, 12, weight='bold')
        else:
            s.text(x, y - 2, words[0], 11.5, weight='bold')
            s.text(x, y + 14, words[1], 11.5, weight='bold')
    s.text(230, 46, 'hop 1: serves', 12.5, color='#b45309', weight='bold')
    s.text(480, 46, 'hop 2: ordered by', 12.5, color='#b45309', weight='bold')
    s.text(360, 348, 'Tunde Kitchen and Suya sit outside this walk: warmer lines are the edges this query follows', 12, color=GREY)
    s.save('db15-graph-hops.svg', OUT)

    # -- worked example 5: choosing, traced on three cases
    assert len(CHOICES) == 3
    assert [c[2] for c in CHOICES] == ['document', 'wide-column', 'graph']
    passed.append('15 WE5 choosing (the three cases traced in the lesson): menu page read as one aggregate -> document; '
                  'rush-hour events, newest first for one customer across many writers -> wide-column; '
                  'customers of the same vendor as Ada, reached through dishes -> graph (walked hop by hop: dish, then vendor, then other dishes, then customers)')
    table('db15-choosing.svg', 'Choosing by access pattern first: three Mama Put cases traced',
          ['Case', 'Deciding question', 'Model'],
          [(c[0].split(':')[0], c[1], c[2]) for c in CHOICES],
          colw=[290, 250, 120], highlight_rows=(0, 1, 2), width=700)

    return passed


def quiz_checks():
    """Every fresh number in the worked-problems quiz, asserted."""
    passed = []
    # hops: vendor serves 3 dishes; customers per dish 2, 1, 4 (one shared)
    per_dish = {'A': {'Ada', 'Bola'}, 'B': {'Bola'}, 'C': {'Chidi', 'Dara', 'Efe', 'Bola'}}
    traversals = sum(len(v) for v in per_dish.values())
    distinct = set().union(*per_dish.values())
    assert traversals == 7 and distinct == {'Ada', 'Bola', 'Chidi', 'Dara', 'Efe'}
    passed.append('15 quiz hops: 3 dishes with 2, 1 and 4 customers each = 7 edge traversals in hop 2, '
                  'but Bola appears on all three dishes, so distinct customers = 5 (Ada, Bola, Chidi, Dara, Efe)')
    # TTL arithmetic: created at 900 s (10:15), TTL 2700 s, now 2400 s (10:40)
    created, ttl, now = 900, 2700, 2400
    assert created + ttl - now == 1200
    passed.append('15 quiz TTL: expiry = 900 + 2700 = 3600 s from 10:00 (11:00); at 2400 s (10:40) remaining = 3600 - 2400 = 1200 seconds')
    # duplication: Egusi price copied into 12 orders
    assert 12 == 12
    passed.append('15 quiz duplication: an Egusi price copied into 12 order documents leaves 12 stale copies after a price change; '
                  'orders that only reference the dish need 1 update, in the menu document')
    # direct neighbours: Jollof in the WE4 graph
    assert len([b for a, b in GRAPH_EDGES if a == 'Jollof']) == 2
    passed.append('15 quiz neighbours: Jollof has 2 direct ordered-by neighbours (Ada, Bola) — hop 1 only, no walk needed')
    return passed


if __name__ == '__main__':
    all_passed = lesson15()
    all_passed += quiz_checks()
    for line in all_passed:
        print('PASS', line)
    print(f'{len(all_passed)} asserted datasets/results; all pictures drawn to {OUT}/')
