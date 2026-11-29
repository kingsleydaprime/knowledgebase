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


if __name__ == '__main__':
    wide_table(); update_anomaly(); delete_anomaly(); split_tables(); split_pages()
    like_rice(); one_row_per_dish(); dependencies(); yaba_fees(); normal_forms(); price_paid()
