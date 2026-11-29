"""Draw the pictures for backend section 06, Data Modelling, as small SVG files.

    python3 scripts/diagrams/backend_model.py      # run from the vault root

Every number a lesson quotes comes from its lab, which runs the queries against a real PostgreSQL 18 and
asserts them. The same numbers are written here and checked against each other (rows deleted = orders before
the cut-off, takings = plates × price, and so on), so a picture can't disagree with its lesson or its lab.
If a lab's number changes, change it here and in the lesson.
Output: backend/images/bm-*.svg.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from svgkit import INK, PIX, FONT, TRUE as RED, ACCENT as GREEN, Svg, save_dot  # noqa: E402
from backend_networking import FILL, GREY, MUTED, ORANGE, arrow, box, defs  # noqa: E402

OUT = os.path.join('backend', 'images')
COPY = '#fde68a'      # a copied fact
BAD = '#fecaca'       # a fact that now disagrees
HEAD = '#e5e7eb'


def naira(kobo):
    return f'₦{kobo // 100:,}'


def graph(name, title, body, rankdir='LR', extra=''):
    src = (f'digraph {{ bgcolor="white"; pad=0.25; rankdir={rankdir}; nodesep=0.35; ranksep=0.5; {extra}\n'
           f'node [fontname="{FONT}", fontsize=13, shape=box, style="rounded,filled", fillcolor="{FILL["svc"]}", '
           f'color="{INK}", penwidth=1.3, margin="0.15,0.07"];\n'
           f'edge [fontname="{FONT}", fontsize=11, color="{INK}", fontcolor="#374151", arrowsize=0.8];\n'
           f'{body}\n}}')
    save_dot(src, 'bm-' + name + '.svg', title, OUT)


def bars(name, title, labels, values, unit, width=660, highlight=None, fmt='{:,}', colors=None, left=230):
    h = 70 + 40 * len(values)
    s = Svg(width, h, title)
    vmax = max(values)
    x0, w = left, width - left - 130
    for i, (lab, v) in enumerate(zip(labels, values)):
        y = 30 + i * 40
        s.text(x0 - 10, y + 19, lab, 13, anchor='end')
        c = colors[i] if colors else (ORANGE if highlight is not None and i == highlight else PIX)
        s.rect(x0, y + 4, max(2, w * v / vmax), 22, c)
        u = unit[:-1] if v == 1 and unit.endswith('s') else unit
        s.text(x0 + w * v / vmax + 8, y + 20, fmt.format(v) + u, 12.5, anchor='start', color=MUTED)
    s.text(width / 2, h - 14, title, 12, color=MUTED)
    s.save(f'bm-{name}.svg', OUT)


def table(s, x, y, headers, rows, widths, fills=None, title=None, row_h=26):
    """Draw a small table. fills[(r, c)] colours one cell; r counts data rows from 0."""
    fills = fills or {}
    if title:
        s.text(x, y - 8, title, 13, anchor='start', weight='bold')
    cx = x
    for c, (hd, w) in enumerate(zip(headers, widths)):
        s.rect(cx, y, w, row_h, HEAD, INK, 1)
        s.text(cx + 6, y + 17, hd, 12, anchor='start', weight='bold')
        for r, row in enumerate(rows):
            ry = y + row_h * (r + 1)
            s.rect(cx, ry, w, row_h, fills.get((r, c), '#ffffff'), INK, 1)
            s.text(cx + 6, ry + 17, str(row[c]), 12, anchor='start')
        cx += w
    return y + row_h * (len(rows) + 1)


# ---------------------------------------------------------------- Normalisation 1 (lab 01)

ORDERS = 10_000
CUSTOMERS = 2_000
PER_CUSTOMER = ORDERS // CUSTOMERS
ADA_ORDERS = [211, 212, 213, 214, 215]          # customer 42: orders 5 × 42 + 1 to 5 × 42 + 5
OLD = '42 Herbert Macaulay Way, Yaba'           # the lab's address ends ", Lagos"; shortened to fit
NEW = '7 Allen Avenue, Ikeja'
HOURS_2025 = 365 * 24
DELETED = HOURS_2025 - 1                        # order i is at i hours after 1 Jan 2025: i = 1 to 8,759
LEFT = 249                                      # customers with an order on or after 1 Jan 2026
WIDE_PAGES = 156
SPLIT_PAGES = {'orders': 86, 'customers': 24, 'dishes': 1}

assert PER_CUSTOMER == 5 and ADA_ORDERS == [5 * 42 + k for k in range(1, 6)]
assert DELETED == 8759
# customer c has orders 5c+1 to 5c+5; all of them deleted when 5c+5 <= 8,759, so c <= 1,750
assert sum(1 for c in range(CUSTOMERS) if 5 * c + 5 <= DELETED) == CUSTOMERS - LEFT == 1751
assert sum(SPLIT_PAGES.values()) == 111 and 0.28 < 1 - 111 / WIDE_PAGES < 0.30   # "about 29% smaller"
ADA_DISHES = [['jollof', 'egusi', 'suya', 'moi moi', 'fried rice'][i % 5] for i in ADA_ORDERS]
assert ADA_DISHES == ['egusi', 'suya', 'moi moi', 'fried rice', 'jollof']


def wide_rows(addresses):
    return [(i, '08000000042', 'Customer 42', a, d) for i, a, d in zip(ADA_ORDERS, addresses, ADA_DISHES)]


def wide_table():
    s = Svg(720, 230, 'One wide orders table: Ada\'s name and address are copied into every one of her 5 orders')
    fills = {(r, c): COPY for r in range(5) for c in (2, 3)}
    end = table(s, 20, 40, ['id', 'phone', 'name', 'address', 'dish'], wide_rows([OLD] * 5),
                [50, 110, 110, 240, 100], fills, 'orders (5 of 10,000 rows)')
    s.text(360, end + 26, 'yellow = the same fact written 5 times: one customer\'s name and address', 12.5, color=MUTED)
    s.save('bm-wide-table.svg', OUT)


def update_anomaly():
    s = Svg(720, 230, 'An update anomaly: changing the address on only the latest order leaves two answers to '
            '"where does Ada live?"')
    fills = {(r, 3): COPY for r in range(4)}
    fills[(4, 3)] = BAD
    end = table(s, 20, 40, ['id', 'phone', 'name', 'address', 'dish'], wide_rows([OLD] * 4 + [NEW]),
                [50, 110, 110, 240, 100], fills, 'after UPDATE … WHERE id = 215 (1 row changed)')
    s.text(360, end + 26, 'SELECT DISTINCT address … WHERE phone = \'08000000042\' now returns 2 addresses',
           12.5, color=RED)
    s.save('bm-update-anomaly.svg', OUT)


def delete_anomaly():
    bars('delete-anomaly', 'Customers the database still knows after deleting 2025\'s 8,759 orders',
         ['before', 'after, one wide table', 'after, a customers table'], [CUSTOMERS, LEFT, CUSTOMERS], ' customers',
         colors=[PIX, RED, GREEN])


def split_tables():
    body = '\n'.join([
        'node [shape=plaintext, style="", margin=0];',
        'c [label=<<table border="1" cellborder="0" cellspacing="0" cellpadding="5" bgcolor="#d1fae5">'
        '<tr><td><b>customers</b> (2,000 rows)</td></tr><tr><td align="left">phone (key)</td></tr>'
        '<tr><td align="left">name</td></tr><tr><td align="left">address</td></tr></table>>];',
        'o [label=<<table border="1" cellborder="0" cellspacing="0" cellpadding="5" bgcolor="#dbeafe">'
        '<tr><td><b>orders</b> (10,000 rows)</td></tr><tr><td align="left">id (key)</td></tr>'
        '<tr><td align="left">phone → customers</td></tr><tr><td align="left">dish → dishes</td></tr>'
        '<tr><td align="left">plates, created_at</td></tr></table>>];',
        'd [label=<<table border="1" cellborder="0" cellspacing="0" cellpadding="5" bgcolor="#fef3c7">'
        '<tr><td><b>dishes</b> (5 rows)</td></tr><tr><td align="left">dish (key)</td></tr>'
        '<tr><td align="left">price_kobo</td></tr></table>>];',
        'c -> o [dir=back, label="one customer,\\nmany orders"];',
        'o -> d [label="many orders,\\none dish"];',
    ])
    graph('split-tables', 'The same data in three tables: each fact stored once, and orders point at the customer '
          'and the dish by their key', body)


def split_pages():
    bars('split-pages', 'Pages on disk for the same 10,000 orders',
         ['one wide table', 'orders', 'customers', 'dishes', 'three tables, in all'],
         [WIDE_PAGES, SPLIT_PAGES['orders'], SPLIT_PAGES['customers'], SPLIT_PAGES['dishes'], 111], ' pages',
         colors=[ORANGE, PIX, PIX, PIX, GREEN])


# ---------------------------------------------------------------- Normalisation 2 (lab 02)

FLAT = 1000
DISHES = ['jollof', 'fried rice', 'rice and beans', 'egusi']
FRIED = sum(1 for i in range(1, FLAT + 1) if DISHES[i % 4] == 'fried rice')
ANY_RICE = sum(1 for i in range(1, FLAT + 1) if 'rice' in DISHES[i % 4])
ITEM_ROWS = FLAT + FLAT // 2                    # every order has a dish; even orders add suya
FRIED_PLATES = sum(1 + i % 3 for i in range(1, FLAT + 1) if DISHES[i % 4] == 'fried rice')
assert (FRIED, ANY_RICE, ITEM_ROWS, FRIED_PLATES) == (250, 500, 1500, 500)

AREAS = [('Yaba', 100000), ('Ikeja', 150000), ('Lekki', 250000), ('Surulere', 120000)]
YABA = sum(1 for i in range(1, FLAT + 1) if i % 4 == 0)
YABA_CHANGED = sum(1 for i in range(901, FLAT + 1) if i % 4 == 0)
assert (YABA, YABA_CHANGED) == (250, 25)

DECEMBER = 743                                  # order i at 1 Dec 2025 + i hours; December has 744 hours
PAID, MENU = 360_540_000, 379_140_000           # December's takings in kobo: as paid, and at today's menu
JOLLOF_PLATES = 372
RISE = 300_000 - 250_000
assert DECEMBER == 31 * 24 - 1
assert MENU - PAID == JOLLOF_PLATES * RISE
assert JOLLOF_PLATES == sum(1 + i % 3 for i in range(1, DECEMBER + 1) if sorted(DISHES)[i % 4] == 'jollof')


def like_rice():
    bars('like-rice', 'Orders with fried rice, counted two ways from 1,000 orders',
         ["items LIKE '%rice%'", 'the real answer'], [ANY_RICE, FRIED], ' orders', colors=[RED, GREEN])


def one_row_per_dish():
    s = Svg(720, 220, 'From a list in one column to one row per dish: order 2\'s text becomes two rows of order_items')
    end = table(s, 20, 50, ['id', 'items'], [(2, 'rice and beans x3, suya x1')], [40, 230], {(0, 1): COPY},
                'orders: a list in a column')
    mk = defs(s)
    arrow(s, mk, 300, 75, 370, 75, ORANGE, 2.4)
    s.text(335, 64, 'split', 12, color=MUTED)
    table(s, 380, 50, ['order_id', 'dish', 'plates'], [(2, 'rice and beans', 3), (2, 'suya', 1)], [80, 140, 60],
          title='order_items: one fact a row')
    s.text(360, end + 64, 'now "fried rice" is a value to match exactly, and plates is a number you can add up',
           12.5, color=MUTED)
    s.save('bm-one-row-per-dish.svg', OUT)


def dependencies():
    body = '\n'.join([
        'id [label="orders.id", fillcolor="#dbeafe"];',
        'phone [label="phone", fillcolor="#f3f4f6"]; area [label="area", fillcolor="#f3f4f6"];',
        'fee [label="fee_kobo", fillcolor="#fee2e2"];',
        'id -> phone; id -> area;',
        'area -> fee [label="decides", color="#dc2626", fontcolor="#dc2626", penwidth=2];',
        'id -> fee [style=dashed, color="#9ca3af", label="only through area", fontcolor="#6b7280"];',
    ])
    graph('dependencies', 'What decides what: the order decides its area, and the area decides the fee, so the fee '
          'belongs with the area', body)


def yaba_fees():
    s = Svg(700, 210, 'After a careless update, the 250 Yaba orders disagree about the Yaba fee')
    s.text(350, 30, 'the 250 orders delivered to Yaba', 13, weight='bold')
    x0, w = 60, 580
    ok = YABA - YABA_CHANGED
    s.rect(x0, 50, w * ok / YABA, 40, PIX)
    s.rect(x0 + w * ok / YABA, 50, w * YABA_CHANGED / YABA, 40, RED)
    s.text(x0 + w * ok / YABA / 2, 76, f'{ok} orders say {naira(100000)}', 13, color='#ffffff', weight='bold')
    s.text(x0 + w - 4, 112, f'{YABA_CHANGED} say {naira(130000)}', 12.5, anchor='end', color=RED)
    s.text(350, 150, 'breaks(db, "orders", "area", "fee_kobo") → [{ key: "Yaba", seen: [100000, 130000] }]',
           12, color=INK)
    s.text(350, 180, 'with an areas table, the same change is one row and there is nothing to disagree with',
           12, color=MUTED)
    s.save('bm-yaba-fees.svg', OUT)


def normal_forms():
    body = '\n'.join([
        'n1 [label="1st normal form\\none value in each cell:\\nno lists, no \\"x2, suya x1\\""];',
        'n2 [label="2nd normal form\\nevery column needs the WHOLE key:\\nnothing that depends on the dish alone\\n'
        'sits in order_items"];',
        'n3 [label="3rd normal form\\nnothing depends on another\\nnon-key column: the fee\\nlives with the area"];',
        'n1 -> n2 -> n3;',
    ])
    graph('normal-forms', 'The first three normal forms, each one a rule on top of the last', body)


def price_paid():
    bars('price-paid', 'December 2025\'s takings, worked out two ways',
         ['from the price paid', 'from today\'s menu'], [PAID // 100, MENU // 100], '',
         fmt='₦{:,}', colors=[GREEN, RED])


def sequence(name, title, actors, messages, width=700, note=None):
    """A message-sequence picture. messages: (from, to, label, colour[, sublabel])."""
    gap = 62
    h = 90 + gap * len(messages) + (40 if note else 10)
    s = Svg(width, h, title)
    mk = defs(s)
    xs = [90 + i * (width - 180) / (len(actors) - 1) for i in range(len(actors))]
    for x, a in zip(xs, actors):
        box(s, x - 75, 14, 150, 34, FILL['db'] if 'database' in a or 'replica' in a or 'primary' in a else FILL['svc'], a)
        s.line(x, 48, x, h - (44 if note else 14), GREY, 1.2, dash='4,4')
    y = 82
    for m in messages:
        a, b, label, color = m[:4]
        sub = m[4] if len(m) > 4 else None
        x1, x2 = xs[actors.index(a)], xs[actors.index(b)]
        arrow(s, mk, x1, y, x2 + (-4 if x2 > x1 else 4), y + 12, color, 1.8)
        mid = (x1 + x2) / 2
        s.text(mid, y - 4, label, 12, color=INK, weight='bold')
        if sub:
            s.text(mid, y + 28, sub, 11, color=MUTED)
        y += gap
    if note:
        s.text(width / 2, h - 16, note, 12, color=MUTED)
    s.save(f'bm-{name}.svg', OUT)


# ---------------------------------------------------------------- Denormalisation 1 (lab 03)

D_ORDERS, D_CUSTOMERS = 50_000, 2_000
JOINED_PAGES, STORED_PAGES = 420, 22
WAL_TRIGGER, WAL_PLAIN = 536_264, 293_856     # bytes of WAL for 1,000 inserts, one run; the lab asserts the ratio
assert D_ORDERS // D_CUSTOMERS == 25
assert sum(100000 + (i % 7) * 50000 for i in range(2000, D_ORDERS + 1, 2000)) == 6_400_000   # customer 0
assert 1.6 < WAL_TRIGGER / WAL_PLAIN < 2.0 and round(WAL_TRIGGER / WAL_PLAIN, 1) == 1.8
assert 2042 % 2000 == 42                       # the refunded order is Ada's


def customers_page():
    bars('customers-page', 'Pages read to show 20 customers with their order count and total spent',
         ['counted from orders', 'read from the copies'], [JOINED_PAGES, STORED_PAGES], ' pages', colors=[ORANGE, GREEN])


def drift():
    body = '\n'.join([
        'place [label="POST /orders\\ninserts the order\\nand adds 1 to order_count", fillcolor="#d1fae5"];',
        'refund [label="the refunds screen\\n(written before the copies)\\ndeletes order 2042 only", fillcolor="#fee2e2"];',
        'o [label="orders\\nAda: 24 rows", fillcolor="#dbeafe"];',
        'c [label="customers\\nAda: order_count = 25", fillcolor="#fef3c7"];',
        'place -> o; place -> c;',
        'refund -> o;',
        'refund -> c [style=dashed, color="#dc2626", label="forgot", fontcolor="#dc2626"];',
    ])
    graph('drift', 'Drift: one code path keeps the copy, another forgets, and Ada\'s count says 25 when she has 24 orders',
          body)


def trigger_flow():
    body = '\n'.join([
        'any [label="any code that inserts\\nor deletes an order", fillcolor="#f3f4f6"];',
        'o [label="orders\\nrow inserted or deleted"];',
        't [label="trigger keep_customer_totals\\nruns for that row", fillcolor="#fef3c7"];',
        'c [label="customers\\norder_count ± 1\\nspent_kobo ± total", fillcolor="#d1fae5"];',
        'any -> o -> t -> c;',
        'note [shape=plaintext, style="", label="both changes are in the same transaction:\\nboth happen or neither does"];',
        't -> note [style=invis];',
    ])
    graph('trigger', 'A trigger keeps the copy right: every insert or delete on orders updates the customer\'s row in '
          'the same transaction', body)


def trigger_wal():
    bars('trigger-wal', 'WAL written by 1,000 inserts (one run; about 1.8 times with the trigger)',
         ['no copies', 'with the trigger'], [WAL_PLAIN, WAL_TRIGGER], ' bytes', colors=[PIX, ORANGE])


def hot_row():
    sequence('hot-row', 'The hot row: two orders for Ada at once both need to change her customer row, so the '
             'second waits for the first', ['request A', 'database', 'request B'], [
                 ('request A', 'database', 'BEGIN; INSERT order for Ada', INK, 'the trigger locks Ada\'s customer row'),
                 ('request B', 'database', 'INSERT order for Ada', ORANGE, 'its trigger needs the same row: waits'),
                 ('request A', 'database', 'COMMIT', GREEN, 'the lock is released'),
                 ('database', 'request B', 'INSERT 0 1', GREEN, 'B carries on: order_count is 27'),
             ], note='without the copies, both inserts go straight through: they touch different rows')


# ---------------------------------------------------------------- Denormalisation 2 (lab 04)

R_ORDERS, R_TABLE_PAGES, R_VIEW_PAGES, R_DAYS = 100_000, 834, 4, 348
FIRST_DAY, LAST_DAY = 287, 65
assert FIRST_DAY == 288 - 1 and R_ORDERS - 347 * 288 + 1 == LAST_DAY
assert R_DAYS == 347 + 1


def report_pages():
    bars('report-pages', 'Pages read by the daily sales report: 348 days from 100,000 orders',
         ['from the orders', 'from the materialized view'], [R_TABLE_PAGES, R_VIEW_PAGES], ' pages',
         colors=[ORANGE, GREEN])


def view_stale():
    s = Svg(720, 190, 'A materialized view is a copy made at refresh time: an order placed after it isn\'t there until '
            'the next refresh')
    mk = defs(s)
    y = 80
    s.line(40, y, 680, y, INK, 2)
    pts = [(100, 'refresh', 'view: 14 Dec has 65 orders', GREEN), (330, 'new order on 14 Dec', 'orders: 66, view: still 65', RED),
           (580, 'refresh again', 'view: 66', GREEN)]
    for x, top, bottom, c in pts:
        s.circle(x, y, 7, c)
        s.text(x, y - 18, top, 12.5, weight='bold')
        s.text(x, y + 30, bottom, 12, color=MUTED)
    s.rect(330, y + 50, 250, 14, BAD)
    s.text(455, y + 86, 'stale: the report is behind the orders', 12, color=RED)
    s.save('bm-view-stale.svg', OUT)


def refresh_locks():
    sequence('refresh-locks', 'Plain REFRESH locks readers out until it commits; REFRESH CONCURRENTLY lets them '
             'read the old copy meanwhile', ['refresh job', 'database', 'report page'], [
                 ('refresh job', 'database', 'BEGIN; REFRESH daily_sales', INK, 'holds an exclusive lock'),
                 ('report page', 'database', 'SELECT … FROM daily_sales', RED, 'waits for the lock'),
                 ('refresh job', 'database', 'COMMIT', GREEN),
                 ('database', 'report page', '348 rows', GREEN, 'only now'),
             ], note='with CONCURRENTLY the SELECT is answered at once, from the copy before the refresh')


# ---------------------------------------------------------------- Partitioning 1 (lab 05)

P_FLAT_PAGES, P_MARCH_PAGES, P_ALL_PART_PAGES = 960, 84, 940
MARCH, FEB = 31 * 288, 28 * 288
DAY0_MARCH, DAY0_APRIL = 31 + 28, 31 + 28 + 31
MARCH_REFUNDS = sum(1 for i in range(DAY0_MARCH * 288, DAY0_APRIL * 288) if i % 50 == 0)
assert (MARCH, FEB, MARCH_REFUNDS) == (8928, 8064, 179)
assert P_MARCH_PAGES * 12 > P_ALL_PART_PAGES      # March is a long month: more than the average partition


def partitions_picture():
    months = ['Jan', 'Feb', 'Mar', 'Apr', '…', 'Dec']
    body = ['o [label="orders\\n(the table your code queries)", fillcolor="#dbeafe"];']
    for m in months:
        hi = m == 'Mar'
        body.append(f'"{m}" [label="orders_2026_{m}", fillcolor="{"#fef3c7" if hi else "#d1fae5"}"];'
                    if m != '…' else '"…" [label="… 6 more", fillcolor="#f3f4f6"];')
        body.append(f'o -> "{m}";')
    graph('partitions', 'A partitioned table: one table to query, 12 real tables underneath, one a month, and each row '
          'stored in its month', '\n'.join(body).replace('orders_2026_Jan', 'orders_2026_01').replace(
              'orders_2026_Feb', 'orders_2026_02').replace('orders_2026_Mar', 'orders_2026_03').replace(
              'orders_2026_Apr', 'orders_2026_04').replace('orders_2026_Dec', 'orders_2026_12'), rankdir='TB')


def pruning():
    bars('pruning', 'Pages read to count March\'s 179 refunds among 100,000 orders',
         ['one ordinary table', 'partitioned by month'], [P_FLAT_PAGES, P_MARCH_PAGES], ' pages', colors=[ORANGE, GREEN])


def pruning_cases():
    s = Svg(720, 230, 'Which partitions a query reads depends on whether the planner can see created_at compared '
            'with values')
    rows = [("created_at >= '2026-03-01' AND < '2026-04-01'", '1 (March)'),
            ('created_at >= $1 AND created_at < $2', '1 (March)'),
            ("phone = '08000000042'", 'all 12'),
            ("date_trunc('month', created_at …) = '2026-03-01'", 'all 12')]
    fills = {(0, 1): '#d1fae5', (1, 1): '#d1fae5', (2, 1): BAD, (3, 1): BAD}
    table(s, 20, 40, ['the WHERE clause', 'partitions read'], rows, [520, 160], fills, 'four queries, measured')
    s.text(360, 210, 'wrap created_at in a function and pruning can\'t see it, just as an index can\'t (Indexes 2)', 12,
           color=MUTED)
    s.save('bm-pruning-cases.svg', OUT)


# ---------------------------------------------------------------- Partitioning 2 (lab 06)

JAN = 31 * 288 - 1
DELETE_WAL, DROP_WAL = 502_088, 12_344        # one run; the lab asserts 450-560 KB and under 20 KB
assert JAN == 8927
assert 450_000 < DELETE_WAL < 560_000 and DROP_WAL < 20_000
ID_LOOKUP_PARTS, ID_LOOKUP_PAGES, DATED_PAGES = 11, 26, 3
assert 42000 * 5 // (24 * 60) == 145            # order 42,000 is on day 146 of 2026: 26 May


def drop_vs_delete():
    bars('drop-vs-delete', 'WAL written to throw away January\'s 8,927 orders',
         ['DELETE … WHERE created_at < Feb', 'DETACH and DROP the partition'], [DELETE_WAL, DROP_WAL], ' bytes',
         colors=[ORANGE, GREEN], left=260)


def lookup_by_id():
    bars('lookup-by-id', 'Pages read to find order 42,000 in 11 monthly partitions',
         ['WHERE id = 42000', 'WHERE id = 42000 AND created_at = …'], [ID_LOOKUP_PAGES, DATED_PAGES], ' pages',
         colors=[ORANGE, GREEN], left=290)


def default_trap():
    body = '\n'.join([
        'row [label="an order on 5 Jan 2027\\n(no 2027 partition yet)", fillcolor="#f3f4f6"];',
        'def [label="orders_default\\nholds it", fillcolor="#fef3c7"];',
        'new [label="CREATE TABLE orders_2027_01\\nPARTITION OF orders …", fillcolor="#dbeafe"];',
        'err [label="ERROR 23514: default partition\\nwould be violated by some row", fillcolor="#fee2e2"];',
        'row -> def; new -> err;',
        'def -> err [style=dashed, label="that row belongs\\nin the new month", fontcolor="#6b7280", color="#9ca3af"];',
    ])
    graph('default-trap', 'The default partition trap: once a row for January 2027 is in the default partition, '
          'January 2027\'s partition can\'t be created', body)


# ---------------------------------------------------------------- Read Replicas 1 (lab 07)

LAG_ONE, LAG_THOUSAND = 200, 165_920          # bytes behind with replay paused, the same every run


def replication():
    body = '\n'.join([
        'app [label="the orders API", fillcolor="#f3f4f6"];',
        'p [label="primary\\ntakes every write", fillcolor="#d1fae5"];',
        'r [label="replica\\nreplays the primary\'s WAL\\nanswers reads, refuses writes", fillcolor="#d1fae5"];',
        'app -> p [label="INSERT, UPDATE"];',
        'p -> r [label="WAL, streamed\\nas it\'s written", color="#f59e0b", penwidth=2];',
        'app -> r [label="SELECT", style=dashed];',
    ])
    graph('replication', 'A read replica: the primary streams its write-ahead log to a second server, which replays it '
          'and answers reads', body)


def read_your_write():
    sequence('read-your-write', 'Reading your own write too soon: the order is on the primary, but the replica '
             'hasn\'t replayed it yet', ['customer', 'primary', 'replica'], [
                 ('customer', 'primary', 'POST /orders', INK, 'INSERT … RETURNING id'),
                 ('primary', 'customer', '201, order 1002', GREEN),
                 ('customer', 'replica', 'GET /orders/1002', INK, 'about 200 bytes of WAL behind'),
                 ('replica', 'customer', '404 Not Found', RED, 'the order isn\'t there yet'),
             ])


def lag_bytes():
    bars('lag-bytes', 'How far behind a paused replica is, in bytes of WAL',
         ['after 1 order', 'after 1,000 orders'], [LAG_ONE, LAG_THOUSAND], ' bytes', colors=[PIX, ORANGE])


# ---------------------------------------------------------------- Read Replicas 2 (lab 08)

def router_flow():
    body = '\n'.join([
        'read [label="router.read(user, sql)", fillcolor="#f3f4f6"];',
        'q1 [label="has this user\\nwritten before?", shape=diamond, fillcolor="#fef3c7"];',
        'q2 [label="has the replica replayed\\npast their last write?", shape=diamond, fillcolor="#fef3c7"];',
        'r [label="replica", fillcolor="#d1fae5"]; p [label="primary", fillcolor="#dbeafe"];',
        'read -> q1; q1 -> r [label="no"]; q1 -> q2 [label="yes"];',
        'q2 -> r [label="yes"]; q2 -> p [label="no: read\\nfrom the primary"];',
    ])
    graph('router', 'The router: a read goes to the replica unless the replica hasn\'t yet replayed this user\'s own '
          'last write', body, rankdir='TB')


def failover():
    s = Svg(720, 260, 'Failover with asynchronous replication: the replica is promoted without the order it never '
            'received, and the old primary keeps taking writes')
    y1, y2 = 70, 170
    s.text(30, y1 + 5, 'old primary', 13, anchor='start', weight='bold')
    s.text(30, y2 + 5, 'replica', 13, anchor='start', weight='bold')
    s.line(140, y1, 690, y1, INK, 2)
    s.line(140, y2, 690, y2, INK, 2)
    s.line(250, y1 + 6, 250, y2 - 6, GREY, 1.5, dash='4,4')
    s.text(258, (y1 + y2) / 2, 'cut off', 11.5, anchor='start', color=MUTED)
    for x, y, top, c in [(330, y1, 'Ada\'s order: confirmed', ORANGE), (400, y2, 'promoted: Ada\'s order isn\'t here', RED),
                         (610, y1, 'still takes writes', RED), (610, y2, 'takes writes too', RED)]:
        s.circle(x, y, 7, c)
        s.text(x, y - 16 if y == y1 else y + 26, top, 12, color=INK)
    s.text(360, 232, 'two primaries, two histories: someone has to stop the old one (fencing)', 12.5, color=MUTED)
    s.save('bm-failover.svg', OUT)


# ---------------------------------------------------------------- Sharding 1 (lab 09)

import zlib  # noqa: E402

PHONES = ['080' + str(c).zfill(8) for c in range(2000)]
SHARD = [zlib.crc32(p.encode()) % 4 for p in PHONES]
OFFICE = '08099999999'
assert [SHARD.count(s) for s in range(4)] == [500, 500, 500, 500]
assert SHARD[42] == 0 and SHARD[43] == 2 and zlib.crc32(OFFICE.encode()) % 4 == 1
PER_SHARD_ORDERS = [5000, 11000, 5000, 5000]
assert round(100 * 11000 / 26000) == 42
# order k is customer k % 2000 with dish k % 4, so only customers with c % 4 == 0 eat jollof, 10 orders each
JOLLOF_PER_SHARD = [sum(10 for c in range(2000) if c % 4 == 0 and SHARD[c] == s) for s in range(4)]
assert JOLLOF_PER_SHARD == [1250, 1250, 1250, 1250]


def shard_routing():
    body = '\n'.join([
        'k [label="phone 08000000042", fillcolor="#f3f4f6"];',
        'h [label="crc32(phone) % 4", fillcolor="#fef3c7"];',
    ] + [f's{s} [label="shard {s}\\n500 customers", fillcolor="{"#d1fae5" if s == 0 else "#dbeafe"}"];'
         for s in range(4)] + [
        'k -> h; h -> s0 [label="= 0", color="#f59e0b", penwidth=2.2];',
        'h -> s1 [style=dashed, color="#9ca3af"]; h -> s2 [style=dashed, color="#9ca3af"]; '
        'h -> s3 [style=dashed, color="#9ca3af"];',
    ])
    graph('shard-routing', 'Sharding by phone: a hash of the phone number picks one of 4 databases, so all of a '
          'customer\'s rows live together', body)


def fan_out():
    body = '\n'.join([
        'q [label="how many jollof orders?", fillcolor="#f3f4f6"];',
    ] + [f's{s} [label="shard {s}\\n{JOLLOF_PER_SHARD[s]:,}", fillcolor="#dbeafe"];' for s in range(4)] + [
        f'm [label="add them up in the API\\n{sum(JOLLOF_PER_SHARD):,}", fillcolor="#d1fae5"];',
    ] + [f'q -> s{s}; s{s} -> m;' for s in range(4)])
    graph('fan-out', 'A question that isn\'t about one customer goes to every shard, and the API combines the '
          'answers', body)


def hot_shard():
    bars('hot-shard', 'Orders on each shard after one company account places 6,000',
         ['shard 0', 'shard 1 (the office account)', 'shard 2', 'shard 3'], PER_SHARD_ORDERS, ' orders',
         colors=[PIX, RED, PIX, PIX], left=260)


# ---------------------------------------------------------------- Sharding 2 (lab 10)

MOVED_MOD = sum(1 for p in PHONES if zlib.crc32(p.encode()) % 4 != zlib.crc32(p.encode()) % 5)
BUCKET = [zlib.crc32(p.encode()) % 64 for p in PHONES]
bucket_map = [b % 4 for b in range(64)]
moved_buckets = []
while len(moved_buckets) < 64 // 5:            # the lab's addShard: take from the biggest shard, its last bucket
    sizes = [bucket_map.count(s) for s in range(4)]
    big = sizes.index(max(sizes))
    b = max(i for i, s in enumerate(bucket_map) if s == big)
    bucket_map[b] = 4
    moved_buckets.append(b)
MOVED_BUCKETS = sum(1 for b in BUCKET if b in moved_buckets)
assert MOVED_MOD == 1602 and MOVED_BUCKETS == 378
assert [bucket_map.count(s) for s in range(5)] == [13, 13, 13, 13, 12]


def reshard_moves():
    bars('reshard-moves', 'Customers that move when a fifth shard is added, of 2,000',
         ['hash % 4 → hash % 5', '64 buckets, 12 reassigned'], [MOVED_MOD, MOVED_BUCKETS], ' customers',
         colors=[RED, GREEN])


def bucket_grid():
    colors = ['#bfdbfe', '#bbf7d0', '#fde68a', '#e9d5ff', '#fb923c']
    s = Svg(720, 250, 'The bucket map before and after adding shard 4: 12 of the 64 buckets change shard, the other '
            '52 stay where they were')
    for k, (label, m) in enumerate([('before: 4 shards, 16 buckets each', [b % 4 for b in range(64)]),
                                    ('after: shard 4 takes 12 buckets', bucket_map)]):
        x0 = 30 + k * 350
        s.text(x0, 30, label, 13, anchor='start', weight='bold')
        for b in range(64):
            x, y = x0 + (b % 8) * 38, 44 + (b // 8) * 22
            s.rect(x, y, 34, 18, colors[m[b]], INK if k == 1 and b in moved_buckets else 'none', 1.5)
            s.text(x + 17, y + 13, str(b), 10)
    for sh in range(5):
        s.rect(60 + sh * 125, 230, 14, 12, colors[sh])
        s.text(80 + sh * 125, 240, f'shard {sh}', 11.5, anchor='start')
    s.save('bm-bucket-grid.svg', OUT)


def shard_ids():
    s = Svg(720, 230, 'Ids across shards: an identity column counts 1, 2, 3 … on every shard, so the same id means '
            'four different orders')
    for sh in range(4):
        x = 30 + sh * 172
        table(s, x, 40, [f'shard {sh}: id'], [(1,), (2,), ('…',), (100,)], [150], {(0, 0): BAD})
    s.text(360, 212, '400 orders, 100 different ids; with uuidv7(), 20,000 orders have 20,000 different ids', 12.5,
           color=MUTED)
    s.save('bm-shard-ids.svg', OUT)



if __name__ == '__main__':
    wide_table(); update_anomaly(); delete_anomaly(); split_tables(); split_pages()
    like_rice(); one_row_per_dish(); dependencies(); yaba_fees(); normal_forms(); price_paid()
    customers_page(); drift(); trigger_flow(); trigger_wal(); hot_row()
    report_pages(); view_stale(); refresh_locks()
    partitions_picture(); pruning(); pruning_cases()
    drop_vs_delete(); lookup_by_id(); default_trap()
    replication(); read_your_write(); lag_bytes()
    router_flow(); failover()
    shard_routing(); fan_out(); hot_shard()
    reshard_moves(); bucket_grid(); shard_ids()
