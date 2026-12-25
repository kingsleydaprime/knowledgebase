"""Draw the pictures for backend section 12, Microservices, as small SVG files.

    python3 scripts/diagrams/backend_services.py      # run from the vault root

The lessons' labs were run on 2026-12-25, so the numbers here are the ones the lessons work out from each lab's
settings; each is asserted against those settings. When a lab is run, put its measured numbers here and in the
lesson together. Output: backend/images/bm-*.svg.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from svgkit import INK, PIX, FONT, TRUE as RED, ACCENT as GREEN, Svg, save_dot  # noqa: E402
from backend_networking import FILL, GREY, MUTED, ORANGE  # noqa: E402
from backend_messaging import Timeline  # noqa: E402

OUT = os.path.join('backend', 'images')


def graph(name, title, body, rankdir='LR', extra=''):
    src = (f'digraph {{ bgcolor="white"; pad=0.25; rankdir={rankdir}; nodesep=0.35; ranksep=0.5; {extra}\n'
           f'node [fontname="{FONT}", fontsize=13, shape=box, style="rounded,filled", fillcolor="{FILL["svc"]}", '
           f'color="{INK}", penwidth=1.3, margin="0.15,0.07"];\n'
           f'edge [fontname="{FONT}", fontsize=11, color="{INK}", fontcolor="#374151", arrowsize=0.8];\n'
           f'{body}\n}}')
    save_dot(src, 'bm-' + name + '.svg', title, OUT)


def bars(name, title, labels, values, unit, width=700, colors=None, fmt='{:,}', left=260):
    h = 70 + 40 * len(values)
    s = Svg(width, h, title)
    vmax = max(values)
    x0, w = left, width - left - 160
    for i, (lab, v) in enumerate(zip(labels, values)):
        y = 30 + i * 40
        s.text(x0 - 10, y + 19, lab, 13, anchor='end')
        s.rect(x0, y + 4, max(2, w * v / vmax), 22, colors[i] if colors else PIX)
        s.text(x0 + w * v / vmax + 8, y + 20, fmt.format(v) + unit, 12.5, anchor='start', color=MUTED)
    s.text(width / 2, h - 14, title, 12, color=MUTED)
    s.save(f'bm-{name}.svg', OUT)


class Line(Timeline):
    def save(self, name):
        self.s.save(f'bm-{name}.svg', OUT)


# ---------------------------------------------------------------- Service Boundaries 1 (lab 01)

MENU_MS = 20
ASK_MS = 2 * MENU_MS + 5          # a 2-dish order: two calls, plus the insert
COPY_MS = 1
assert COPY_MS < ASK_MS / 4


def split():
    graph('split', 'One database becomes two, and the foreign key between them goes', '''
      subgraph cluster_m { label="menu service"; fontname="Helvetica"; style="rounded,dashed";
        md [label="menu database\\ndishes", shape=cylinder, fillcolor="#d1fae5"]; }
      subgraph cluster_o { label="orders service"; fontname="Helvetica"; style="rounded,dashed";
        od [label="orders database\\norders, order_items,\\ndish_prices (a copy)", shape=cylinder, fillcolor="#d1fae5"]; }
      od -> md [label=" no foreign key:\\n can't see it", style=dashed, color="#dc2626", fontcolor="#dc2626"];
      md -> od [label=" dish_changed events\\n keep the copy", constraint=false];''')


def ask_vs_copy():
    bars('ask-vs-copy', 'A 2-dish order: asking the menu service against reading the local copy',
         ['asking (menu up)', 'from the copy'], [ASK_MS, COPY_MS], ' ms', colors=[ORANGE, GREEN])


# ---------------------------------------------------------------- Service Boundaries 2 (lab 02)

CALL_MS = 15
CHATTY_DEPTH, PARALLEL_DEPTH = 7, 2
assert 1 + 4 + 1 + 1 == CHATTY_DEPTH


def call_depth():
    t = Line(f'The "my order" page at {CALL_MS} ms a call', 120, 5, tick=15)
    t.label(0, 'chatty')
    names = ['order', 'dish 1', 'dish 2', 'dish 3', 'dish 4', 'payment', 'cust.']
    for i, n in enumerate(names):
        t.span(0, i * CALL_MS, (i + 1) * CALL_MS - 1, '#fecaca', n)
    t.label(1, 'parallel: order')
    t.span(1, 0, CALL_MS - 1, '#d1fae5', 'order')
    for row, n in [(2, 'dishes (batch)'), (3, 'payment'), (4, 'customer')]:
        t.label(row, n)
        t.span(row, CALL_MS, 2 * CALL_MS - 1, '#d1fae5')
    t.mark(CHATTY_DEPTH * CALL_MS, f'chatty done, {CHATTY_DEPTH * CALL_MS} ms', RED)
    t.mark(PARALLEL_DEPTH * CALL_MS, f'{PARALLEL_DEPTH * CALL_MS} ms', GREEN)
    t.save('call-depth')


MINUTES_A_MONTH = 30 * 24 * 60
AVAIL = [1, 4, 10]


def availability():
    down = [round((1 - 0.999 ** n) * MINUTES_A_MONTH) for n in AVAIL]
    assert 40 <= down[0] <= 45 and 160 <= down[1] <= 180
    bars('availability', 'Minutes of failure a month when a page needs every service, each at 99.9%',
         [f'{n} service{"s" if n > 1 else ""}' for n in AVAIL], down, ' min', colors=[GREEN, ORANGE, RED])


# ---------------------------------------------------------------- The Outbox 1 and 2 (labs 03, 04)

def dual_write():
    graph('dual-write', 'Dual write: the order commits, the process dies, the event is never published', '''
      a [label="INSERT order\\nCOMMIT", fillcolor="#d1fae5"];
      x [label="process dies\\n(deploy, crash, OOM)", fillcolor="#fee2e2"];
      b [label="publish order_placed", fillcolor="#f3f4f6", fontcolor="#6b7280", style="rounded,dashed"];
      k [label="kitchen, payments, SMS:\\nnever hear of it", fillcolor="#fee2e2"];
      a -> x -> b [style=dashed]; b -> k [style=dashed];''')


def outbox():
    graph('outbox', 'The outbox: order and event in one transaction; the relay publishes afterwards', '''
      subgraph cluster_tx { label="one transaction"; fontname="Helvetica"; style="rounded,dashed";
        o [label="INSERT order", fillcolor="#d1fae5"]; e [label="INSERT outbox row", fillcolor="#fef3c7"]; o -> e; }
      r [label="relay\\nevery pass", fillcolor="#e0e7ff"];
      b [label="broker", shape=hexagon, fillcolor="#f3f4f6"];
      e -> r [label=" unsent rows"]; r -> b [label=" publish"]; r -> e [label=" mark sent", style=dashed, constraint=false];''')


def skip_locked():
    s = Svg(720, 190, 'Two relays with SKIP LOCKED: each row once, but batches finish in any order')
    rows = [('relay A', 'ids 21–25: order 12 placed …', '#dbeafe', 0, 330), ('relay B', 'ids 26–30: order 12 paid …', '#fef3c7', 0, 230)]
    for i, (name, text, fill, start, end) in enumerate(rows):
        y = 40 + i * 50
        s.text(110, y + 17, name, 12.5, anchor='end')
        s.rect(120 + start, y, end, 26, fill, INK, 0.8)
        s.text(130 + start, y + 17, text, 11, anchor='start')
    s.line(350, 30, 350, 130, GREEN, 1.4, dash='4,3')
    s.text(350, 145, 'B publishes "paid" here', 11, color=GREEN)
    s.line(450, 30, 450, 130, RED, 1.4, dash='4,3')
    s.text(450, 165, 'A publishes "placed" after it', 11, color=RED)
    s.save('bm-skip-locked.svg', OUT)


POLL_MS = 1000


def notify():
    bars('notify', 'Average time from commit to publish',
         [f'polling every {POLL_MS:,} ms', 'LISTEN/NOTIFY'], [POLL_MS // 2, 3], ' ms', colors=[ORANGE, GREEN])


# ---------------------------------------------------------------- Distributed Transactions (lab 05)

def tpc():
    graph('2pc', 'Two-phase commit: everyone prepares, then everyone commits', '''
      c [label="coordinator", fillcolor="#e0e7ff"];
      o [label="orders database", shape=cylinder, fillcolor="#d1fae5"];
      p [label="payments database", shape=cylinder, fillcolor="#d1fae5"];
      c -> o [label=" 1. PREPARE"]; c -> p [label=" 1. PREPARE"];
      o -> c [label=" promised", style=dashed]; p -> c [label=" promised", style=dashed];
      c -> o [label=" 2. COMMIT PREPARED", color="#059669"]; c -> p [label=" 2. COMMIT PREPARED", color="#059669"];''')


def in_doubt():
    graph('in-doubt', 'The coordinator dies between the phases: both halves wait, holding their locks', '''
      c [label="coordinator\\n(died after phase 1)", fillcolor="#fee2e2"];
      o [label="order-3-orders\\nprepared, in doubt", shape=cylinder, fillcolor="#fef3c7"];
      p [label="order-3-payments\\nprepared, in doubt\\nwallet row locked", shape=cylinder, fillcolor="#fef3c7"];
      t [label="top-up to the same wallet\\nwaits … lock timeout", fillcolor="#fee2e2"];
      c -> o [style=dashed]; c -> p [style=dashed]; t -> p [label=" blocked"];''')


# ---------------------------------------------------------------- Sagas 1 and 2 (labs 06, 07)

def saga_chain(name, title, steps):
    body = ''
    for i, (label, fill) in enumerate(steps):
        body += f's{i} [label="{label}", fillcolor="{fill}"];\n'
        if i:
            body += f's{i - 1} -> s{i};\n'
    graph(name, title, body)


def saga_declined():
    saga_chain('saga-declined', 'A declined payment: one step done, one step undone', [
        ('create order\\n(pending)', '#d1fae5'), ('take payment\\nfailed: declined', '#fee2e2'),
        ('undo: cancel order', '#fef3c7')])


def saga_sold_out():
    saga_chain('saga-sold-out', 'Sold out after payment: compensations run newest first', [
        ('create order', '#d1fae5'), ('take payment\\n₦20', '#d1fae5'), ('reserve portions\\nfailed: sold out', '#fee2e2'),
        ('undo: refund ₦20', '#fef3c7'), ('undo: cancel order', '#fef3c7')])


def saga_resume():
    graph('saga-resume', 'A crash after the payment commits: recovery runs the step again, and it does nothing', '''
      a [label="take payment\\ncommits (row + debit)", fillcolor="#d1fae5"];
      x [label="crash before saving\\nsaga log: next = take payment", fillcolor="#fee2e2"];
      r [label="recovery: take payment again\\npayment row exists → skip", fillcolor="#fef3c7"];
      n [label="reserve portions,\\nconfirm: charged once", fillcolor="#d1fae5"];
      a -> x -> r -> n;''')


def orchestration():
    graph('orchestration', 'The order saga: an orchestrator against choreography', '''
      subgraph cluster_a { label="orchestration"; fontname="Helvetica"; style="rounded,dashed";
        o [label="orchestrator\\n+ saga log", fillcolor="#e0e7ff"]; a1 [label="orders"]; a2 [label="payments"]; a3 [label="kitchen"];
        o -> a1; o -> a2; o -> a3; }
      subgraph cluster_b { label="choreography"; fontname="Helvetica"; style="rounded,dashed";
        b1 [label="orders"]; b2 [label="payments"]; b3 [label="kitchen"];
        b1 -> b2 [label=" order created"]; b2 -> b3 [label=" payment taken"]; b3 -> b1 [label=" portions reserved"]; }''',
          rankdir='TB')


# ---------------------------------------------------------------- API Gateways (lab 08)

MOBILE_MS = 100
DIRECT_MS = 2 * (MOBILE_MS + CALL_MS) + 30
AGG_MS = MOBILE_MS + 2 * CALL_MS + 10
assert AGG_MS < DIRECT_MS - MOBILE_MS / 2


def gateway():
    graph('gateway', 'One front door: login, rate limit and routing at the edge', '''
      app [label="phone app,\\nwebsite", fillcolor="#f3f4f6"];
      g [label="API gateway\\n1. check login\\n2. rate limit\\n3. route by path", fillcolor="#e0e7ff"];
      subgraph cluster_p { label="private network"; fontname="Helvetica"; style="rounded,dashed";
        o [label="orders"]; m [label="menu"]; p [label="payments"]; c [label="customers"]; }
      app -> g [label=" token"]; g -> o [label=" /orders"]; g -> m [label=" /menu"]; g -> p [label=" /payments"];
      g -> c [label=" /customers\\n x-customer-id"];''')


def aggregate():
    bars('aggregate', f'"My order" from a phone, with {MOBILE_MS} ms more per phone request',
         ['4 calls from the app (2 deep)', '1 aggregated call'], [DIRECT_MS, AGG_MS], ' ms', colors=[ORANGE, GREEN])


# ---------------------------------------------------------------- Backends for Frontends (lab 09)

import json  # noqa: E402

BFF_DISHES = {
    1: dict(name='jollof', price=1500, description='Party jollof rice cooked over firewood, with fried plantain',
            photo='/img/jollof.webp'),
    2: dict(name='egusi', price=2000, description='Egusi soup with assorted meat and pounded yam',
            photo='/img/egusi.webp'),
    3: dict(name='suya', price=1200, description='Spicy grilled beef skewers with onions and yaji',
            photo='/img/suya.webp'),
    4: dict(name='moi moi', price=900, description='Steamed bean pudding with egg and fish', photo='/img/moi-moi.webp'),
}
BFF_ORDER = dict(id=512, customer=7, dishes=[1, 2, 3, 4], total=5100, discount=500)


def js_bytes(obj):
    """Bytes in JSON.stringify(obj): no spaces, keys in the order written."""
    return len(json.dumps(obj, separators=(',', ':'), ensure_ascii=False).encode())


DISHES_SUM = sum(d['price'] for d in BFF_DISHES.values())
assert DISHES_SUM == 5600 and DISHES_SUM - BFF_ORDER['discount'] == BFF_ORDER['total'] == 5100

APP_SCREEN = dict(order=512, status='paid', total=5100,
                  dishes=[dict(name=d['name'], photo=d['photo']) for d in BFF_DISHES.values()])
WEB_SCREEN = dict(order=512, customer='Ada', status='paid', total=5100, discount=500,
                  dishes=[dict(name=d['name'], description=d['description'], price=d['price'])
                          for d in BFF_DISHES.values()])
ONE_SIZE = dict(order=512, customer='Ada', status='paid', total=5100, discount=500,
                dishes=[dict(name=d['name'], description=d['description'], price=d['price'], photo=d['photo'])
                        for d in BFF_DISHES.values()])
APP_BYTES, WEB_BYTES, ONE_BYTES = js_bytes(APP_SCREEN), js_bytes(WEB_SCREEN), js_bytes(ONE_SIZE)
APP_CALLS, WEB_CALLS = 3, 4          # app: orders, menu, payments; web: those and customers
assert (APP_BYTES, WEB_BYTES, ONE_BYTES) == (229, 463, 569), (APP_BYTES, WEB_BYTES, ONE_BYTES)
assert APP_BYTES < ONE_BYTES / 2     # the phone gets less than half of the one-size answer


def bff():
    graph('bff', 'One backend for each frontend, behind the shared gateway', f"""
      app [label="phone app", fillcolor="{FILL['client']}"]; web [label="website", fillcolor="{FILL['client']}"];
      g [label="API gateway\\nlogin, rate limit, routing", fillcolor="{FILL['lb']}"];
      ab [label="app-bff\\nGET /my-order/512\\n{APP_CALLS} calls, {APP_BYTES} bytes", fillcolor="{FILL['cache']}"];
      wb [label="web-bff\\nGET /my-order/512\\n{WEB_CALLS} calls, {WEB_BYTES} bytes", fillcolor="{FILL['cache']}"];
      subgraph cluster_p {{ label="services own the data and the rules"; fontname="Helvetica"; style="rounded,dashed";
        o [label="orders\\ntotal {BFF_ORDER['total']}"]; m [label="menu"]; p [label="payments"]; c [label="customers"]; }}
      app -> g [label=" /app/..."]; web -> g [label=" /web/..."]; g -> ab; g -> wb;
      ab -> o; ab -> m; ab -> p; wb -> o; wb -> m; wb -> p; wb -> c;""", rankdir='LR')


def bff_bytes():
    bars('bff-bytes', '"My order" for order 512: bytes sent to each client',
         ['one endpoint for every client', 'web-bff (website)', 'app-bff (phone)'],
         [ONE_BYTES, WEB_BYTES, APP_BYTES], ' bytes', colors=[ORANGE, PIX, GREEN])


def bff_total():
    bars('bff-total', 'The total for order 512: from the orders service, or added up in a BFF',
         ['orders service (₦500 off applied)', 'a BFF adding up menu prices'],
         [BFF_ORDER['total'], DISHES_SUM], '', colors=[GREEN, RED], fmt='₦{:,}')


if __name__ == '__main__':
    split(); ask_vs_copy()
    call_depth(); availability()
    dual_write(); outbox(); skip_locked(); notify()
    tpc(); in_doubt()
    saga_declined(); saga_sold_out(); saga_resume(); orchestration()
    gateway(); aggregate()
    bff(); bff_bytes(); bff_total()
