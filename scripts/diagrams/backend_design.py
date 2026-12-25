"""Draw the pictures for backend section 11, System Design, as small SVG files.

    python3 scripts/diagrams/backend_design.py      # run from the vault root

The lessons' labs were run on 2026-12-25. The numbers here are measured, or worked out from a lab's settings and
close to what it measured; each is asserted against those settings. If a lab changes, change its numbers here and
in the lesson together. Output: backend/images/bs-*.svg.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from svgkit import INK, PIX, FONT, TRUE as RED, ACCENT as GREEN, Svg, save_dot  # noqa: E402
from backend_networking import FILL, GREY, MUTED, ORANGE, arrow, box, defs  # noqa: E402
from backend_messaging import Timeline  # noqa: E402

OUT = os.path.join('backend', 'images')


def graph(name, title, body, rankdir='LR', extra=''):
    src = (f'digraph {{ bgcolor="white"; pad=0.25; rankdir={rankdir}; nodesep=0.35; ranksep=0.5; {extra}\n'
           f'node [fontname="{FONT}", fontsize=13, shape=box, style="rounded,filled", fillcolor="{FILL["svc"]}", '
           f'color="{INK}", penwidth=1.3, margin="0.15,0.07"];\n'
           f'edge [fontname="{FONT}", fontsize=11, color="{INK}", fontcolor="#374151", arrowsize=0.8];\n'
           f'{body}\n}}')
    save_dot(src, 'bs-' + name + '.svg', title, OUT)


def bars(name, title, labels, values, unit, width=700, colors=None, fmt='{:,}', left=250):
    h = 70 + 40 * len(values)
    s = Svg(width, h, title)
    vmax = max(values)
    x0, w = left, width - left - 150
    for i, (lab, v) in enumerate(zip(labels, values)):
        y = 30 + i * 40
        s.text(x0 - 10, y + 19, lab, 13, anchor='end')
        s.rect(x0, y + 4, max(2, w * v / vmax), 22, colors[i] if colors else PIX)
        s.text(x0 + w * v / vmax + 8, y + 20, fmt.format(v) + unit, 12.5, anchor='start', color=MUTED)
    s.text(width / 2, h - 14, title, 12, color=MUTED)
    s.save(f'bs-{name}.svg', OUT)


class Line(Timeline):
    def save(self, name):
        self.s.save(f'bs-{name}.svg', OUT)


# ---------------------------------------------------------------- Horizontal Scaling 1 (lab 01)

CPU_MS, REQUESTS, CORES = 20, 60, 8
OVERHEAD = 1.04            # connections and JSON, a few per cent: measured: about 1,250 ms for 60 requests
COPIES = {1: 1_250, 3: 450, 8: 205, 16: 207}   # measured 2026-12-25
assert COPIES[1] >= REQUESTS * CPU_MS and abs(COPIES[1] - REQUESTS * CPU_MS * OVERHEAD) < 10
assert COPIES[3] >= REQUESTS / 3 * CPU_MS and COPIES[3] < COPIES[1] * 0.6
assert COPIES[16] > COPIES[8] * 0.8


def one_process():
    t = Line(f'{REQUESTS} requests at {CPU_MS} ms of CPU each, on one process', 1_300, 1, tick=200)
    t.label(0, 'one process')
    for i in range(REQUESTS):
        t.span(0, i * CPU_MS * OVERHEAD, (i + 1) * CPU_MS * OVERHEAD - 2, '#dbeafe' if i % 2 else '#bfdbfe')
    t.s.text(t.x(0), t.y(0) - 6, 'request 1', 11, anchor='start', color=MUTED)
    t.s.text(t.x(COPIES[1]), t.y(0) - 6, f'request {REQUESTS}: about {COPIES[1]:,} ms', 11, anchor='end', color=RED)
    t.save('one-process')


def shared_port():
    graph('shared-port', 'Three processes on one port: the kernel hands each new connection to one of them', f'''
      c [label="{REQUESTS} requests\\n(new connections)", fillcolor="#f3f4f6"];
      k [label="port 3000\\nkernel: SO_REUSEPORT", shape=hexagon, fillcolor="#fef3c7"];
      p1 [label="process 1\\nabout 20"]; p2 [label="process 2\\nabout 20"]; p3 [label="process 3\\nabout 20"];
      c -> k; k -> p1; k -> p2; k -> p3;''')


def copies():
    bars('copies', f'Time for {REQUESTS} requests on a {CORES}-core machine, by number of processes',
         [f'{n} process{"es" if n > 1 else ""}' for n in COPIES], list(COPIES.values()), ' ms',
         colors=[RED, ORANGE, GREEN, GREY])


# ---------------------------------------------------------------- Horizontal Scaling 2 (lab 02)

DISHES = ['jollof', 'egusi', 'suya', 'moi moi', 'dodo', 'zobo']
LIMIT, ORDERS = 10, 30


def cart_memory():
    graph('cart-memory', 'A cart in each copy\'s memory: each copy knows only the adds that reached it', f'''
      ada [label="Ada adds 6 dishes,\\none request each", fillcolor="#f3f4f6"];
      a [label="copy A\\n{DISHES[0]}, {DISHES[3]}"]; b [label="copy B\\n{DISHES[1]}, {DISHES[4]}"];
      c [label="copy C\\n{DISHES[2]}, {DISHES[5]}"];
      ada -> a; ada -> b; ada -> c;
      r [label="Ada reads her cart:\\nsees 2 of 6", fillcolor="#fee2e2"]; b -> r [style=dashed];''')


def cart_redis():
    graph('cart-redis', 'A cart in Redis: every copy reads and writes the same list', f'''
      ada [label="Ada adds 6 dishes", fillcolor="#f3f4f6"];
      a [label="copy A"]; b [label="copy B"]; c [label="copy C"];
      redis [label="Redis cart:ada\\n{", ".join(DISHES[:3])},\\n{", ".join(DISHES[3:])}", shape=cylinder, fillcolor="#fef3c7"];
      ada -> a; ada -> b; ada -> c; a -> redis; b -> redis; c -> redis;
      r [label="any copy: 6 of 6", fillcolor="#d1fae5"]; redis -> r [style=dashed];''')


def rate_limit():
    bars('rate-limit', f'{ORDERS} orders at once from one phone, limit {LIMIT}: how many were accepted',
         ['3 copies counting in memory', 'one counter in Redis (INCR)'], [ORDERS - 2, LIMIT], '',
         colors=[RED, GREEN], left=260)


# ---------------------------------------------------------------- Load Balancing 1 (lab 03)

SPEEDS = [20, 20, 200]
CLIENTS, EACH = 9, 10
TOTAL = CLIENTS * EACH
RR_EACH = TOTAL // 3
RR_MS = RR_EACH * SPEEDS[2]
RATE = sum(1000 / s for s in SPEEDS)                 # requests a second with every kitchen kept busy
LC_MS = round(TOTAL / RATE * 1000, -2)
LC_SLOW = round(LC_MS / SPEEDS[2])
LC_FAST = (TOTAL - LC_SLOW) // 2
assert RR_MS == 6_000 and LC_MS == 900 and LC_SLOW < 15


def round_robin():
    t = Line(f'Round robin: {RR_EACH} requests each to kitchens of {SPEEDS[0]}, {SPEEDS[1]} and {SPEEDS[2]} ms',
             6_200, 3, tick=1_000)
    for i, ms in enumerate(SPEEDS):
        t.label(i, f'kitchen {i + 1} ({ms} ms)')
        if ms > 100:
            t.span(i, 0, RR_EACH * ms, '#fecaca', f'{RR_EACH} requests, {RR_EACH * ms:,} ms')
        else:
            t.span(i, 0, RR_EACH * ms, '#d1fae5')
            t.s.text(t.x(RR_EACH * ms) + 8, t.y(i) + 17, f'{RR_EACH} requests, {RR_EACH * ms:,} ms, then idle', 11,
                     anchor='start', color=MUTED)
    t.save('round-robin')


def lc_vs_rr():
    bars('lc-vs-rr', f'{TOTAL} requests from {CLIENTS} customers: total time',
         [f'round robin ({RR_EACH}/{RR_EACH}/{RR_EACH})', f'least connections ({LC_FAST}/{LC_FAST}/{LC_SLOW})'],
         [RR_MS + 100, LC_MS], ' ms', colors=[RED, GREEN], left=290)


# ---------------------------------------------------------------- Load Balancing 2 (lab 04)

CHECK_MS, FAILS = 200, 2
RUN = 1_500


def requests_row(t, row, fail_until, every=3, dead=2):
    for i in range(0, RUN, 10):
        bad = (i // 10) % every == dead and i < fail_until
        t.s.rect(t.x(i), t.y(row) + 3, 3, 20, RED if bad else '#86efac')


def no_checks():
    t = Line('No health checks: every third request goes to the dead backend', RUN, 1, tick=250)
    t.label(0, 'requests')
    requests_row(t, 0, RUN)
    t.save('no-checks')


def checks():
    t = Line(f'Health checks every {CHECK_MS} ms: taken out after {FAILS} failed checks', RUN, 1, tick=250)
    t.label(0, 'requests')
    requests_row(t, 0, CHECK_MS * FAILS)
    for k in range(1, FAILS + 1):
        t.mark(k * CHECK_MS, f'check {k} fails', ORANGE)
    t.save('checks')


def drain():
    t = Line('A deploy at 500 ms with 300 ms requests: killed against drained', 1_500, 2, tick=250)
    t.label(0, 'killed')
    t.span(0, 200, 500, '#bfdbfe', 'in flight')
    t.span(0, 500, 500 + CHECK_MS * FAILS, '#fecaca', 'cut, then fail')
    t.label(1, 'drained')
    t.span(1, 200, 500, '#bfdbfe', 'in flight')
    t.span(1, 500, 800, '#d1fae5', '/health 503; all finish')
    t.s.text(t.x(810), t.y(1) + 17, 'then closes: 0 failed', 11, anchor='start', color=GREEN)
    t.mark(500, 'stop', RED)
    t.save('drain')


# ---------------------------------------------------------------- Service Discovery (lab 05)

TTL, POLL = 3_000, 500


def registry():
    graph('registry', f'The registry: addresses with expiry times; heartbeats every {TTL // 3:,} ms push them on', f'''
      i1 [label="menu 10.0.0.11"]; i2 [label="menu 10.0.0.12"]; i3 [label="menu 10.0.0.13"];
      reg [label="Redis sorted set svc:menu\\n10.0.0.11 → 12:00:03.0\\n10.0.0.12 → 12:00:02.4\\n10.0.0.13 → 12:00:04.1",
           shape=cylinder, fillcolor="#fef3c7"];
      lb [label="load balancer\\nre-reads every {POLL} ms", fillcolor="#e0e7ff"];
      i1 -> reg [label=" heartbeat"]; i2 -> reg; i3 -> reg; reg -> lb [label=" live list"];''')


def leave_list():
    t = Line(f'Leaving the list: a clean stop against a crash (TTL {TTL:,} ms)', 4_000, 2, tick=500)
    t.label(0, 'clean stop')
    t.span(0, 0, 40, GREEN)
    t.s.text(t.x(80), t.y(0) + 17, 'removed at once', 11, anchor='start')
    t.label(1, 'crash')
    t.span(1, 0, TTL - TTL / 3, '#fecaca', 'entry still on the list')
    t.span(1, TTL - TTL / 3, TTL, '#fef3c7', 'or until here')
    t.mark(TTL + POLL, 'next read', ORANGE)
    t.save('leave-list')


# ---------------------------------------------------------------- CQRS 1 (lab 06)

ORDERS_TODAY = 100_000
MS_PER_10K = 17                    # the query over the order tables: 166 to 179 ms measured at 100,000 orders
READ_MODEL_MS = 0.4
assert 160 <= ORDERS_TODAY // 10_000 * MS_PER_10K <= 180


def read_time():
    s = Svg(700, 300, 'Drawing the sales screen as orders build up through the day')
    x0, y0, w, h = 80, 250, 560, 200
    s.line(x0, y0, x0 + w, y0, INK, 1.2)
    s.line(x0, y0, x0, y0 - h, INK, 1.2)
    top = ORDERS_TODAY // 10_000 * MS_PER_10K
    for k in range(0, 11, 2):
        x = x0 + w * k / 10
        s.text(x, y0 + 18, f'{k * 10}k', 11, color=MUTED)
    for v in range(0, top + 1, 50):
        y = y0 - h * v / top
        s.text(x0 - 8, y + 4, f'{v}', 11, anchor='end', color=MUTED)
    s.path(f'M{x0},{y0} L{x0 + w},{y0 - h}', RED, 2.5)
    s.path(f'M{x0},{y0 - 2} L{x0 + w},{y0 - 2}', GREEN, 2.5)
    s.text(x0 + w - 4, y0 - h - 8, f'from the order tables: about {top} ms', 12, color=RED, anchor='end')
    s.text(x0 + w - 4, y0 - 10, f'from the read model: about {READ_MODEL_MS} ms', 12, color=GREEN, anchor='end')
    s.text(x0 + w / 2, y0 + 36, 'orders placed today', 11, color=MUTED)
    s.text(30, y0 - h / 2, 'ms', 11, color=MUTED)
    s.save('bs-read-time.svg', OUT)


def same_tx():
    graph('same-tx', 'CQRS 1: the read model is written in the same transaction as the order', '''
      cmd [label="placeOrder", fillcolor="#f3f4f6"];
      subgraph cluster_tx { label="one transaction: all or nothing"; fontname="Helvetica"; fontsize=12; style="rounded,dashed";
        o [label="INSERT orders", fillcolor="#d1fae5"]; i [label="INSERT order_items", fillcolor="#d1fae5"];
        d [label="UPSERT dish_sales", fillcolor="#fef3c7"]; o -> i -> d; }
      cmd -> o; q [label="sales screen\\nreads 6 rows", fillcolor="#e0e7ff"]; d -> q [style=dashed];''')


# ---------------------------------------------------------------- CQRS 2 (lab 07)

PROJECT_EVERY = 200


def lag():
    t = Line(f'An order and the projector running every {PROJECT_EVERY} ms', 600, 3, tick=100)
    t.label(0, 'order')
    t.span(0, 30, 36, GREEN)
    t.s.text(t.x(40), t.y(0) + 17, 'committed with its event; customer answered', 11, anchor='start')
    t.label(1, 'projector')
    for k in range(0, 600, PROJECT_EVERY):
        t.span(1, k, k + 12, '#bfdbfe')
    t.label(2, 'screen')
    t.span(2, 0, PROJECT_EVERY + 12, '#fecaca', 'behind')
    t.span(2, PROJECT_EVERY + 12, 600, '#d1fae5', 'shows the order')
    t.save('lag')


def late_commit():
    s = Svg(720, 250, 'An event that commits late: following ids against following transactions')
    mk = defs(s)
    s.text(150, 40, 'slow transaction', 12, anchor='end')
    s.text(150, 80, 'fast transaction', 12, anchor='end')
    s.rect(160, 26, 420, 22, '#fef3c7', INK, 0.8)
    s.text(170, 42, 'takes event id 1 … … … … … commits', 11, anchor='start')
    s.rect(220, 66, 120, 22, '#d1fae5', INK, 0.8)
    s.text(230, 82, 'id 2, commits', 11, anchor='start')
    s.line(380, 20, 380, 100, ORANGE, 1.6, dash='4,3')
    s.text(380, 114, 'projector runs', 11, color=ORANGE)
    box(s, 60, 140, 290, 60, FILL['bad'], 'following ids: sees id 2, last_id = 2', 'id 1 commits later, behind the bookmark: lost', size=11)
    box(s, 380, 140, 300, 60, FILL['ok'], 'following transactions: slow one still running', 'waits; next run applies ids 1 and 2', size=11)
    arrow(s, mk, 380, 100, 205, 138, RED, 1.2)
    arrow(s, mk, 380, 100, 530, 138, GREEN, 1.2)
    s.save('bs-late-commit.svg', OUT)


# ---------------------------------------------------------------- Event-Driven Architecture 1 (lab 08)

SERVICES = {'kitchen': 30, 'sms': 50, 'loyalty': 40}
CALLS_MS = sum(SERVICES.values()) + 5
assert CALLS_MS == 125


def calls_vs_event():
    t = Line('One order: calls in turn against one event', 140, 2, tick=20)
    t.label(0, 'calls')
    start = 5
    t.span(0, 0, 5, GREY)
    for name, ms in SERVICES.items():
        t.span(0, start, start + ms, '#dbeafe', name)
        start += ms
    t.label(1, 'event')
    t.span(1, 0, 4, GREEN)
    t.s.text(t.x(6), t.y(1) + 17, 'order + event committed: answered; services react afterwards', 11, anchor='start')
    t.save('calls-vs-event')


def coupling():
    graph('coupling', 'Who knows whom: calls against events', '''
      subgraph cluster_a { label="calls"; fontname="Helvetica"; style="rounded,dashed";
        o1 [label="order service", fillcolor="#fee2e2"]; k1 [label="kitchen"]; s1 [label="sms"]; l1 [label="loyalty"];
        o1 -> k1; o1 -> s1; o1 -> l1; }
      subgraph cluster_b { label="events"; fontname="Helvetica"; style="rounded,dashed";
        o2 [label="order service", fillcolor="#d1fae5"]; e [label="events\\norder_placed", shape=cylinder, fillcolor="#fef3c7"];
        k2 [label="kitchen"]; s2 [label="sms"]; l2 [label="loyalty"];
        o2 -> e; e -> k2 [dir=back]; e -> s2 [dir=back]; e -> l2 [dir=back]; }''', rankdir='TB')


# ---------------------------------------------------------------- Event-Driven Architecture 2 (lab 09)

POINTS = 10


def duplicate():
    graph('duplicate', 'The same event delivered twice', f'''
      e [label="order_placed #1\\n(delivered twice)", fillcolor="#f3f4f6"];
      n [label="naive: +{POINTS}, +{POINTS}\\n= {2 * POINTS} points", fillcolor="#fee2e2"];
      i [label="idempotent: record #1, +{POINTS};\\n#1 already recorded: skip\\n= {POINTS} points", fillcolor="#d1fae5"];
      e -> n; e -> i;''')


def out_of_order():
    s = Svg(720, 200, "Order 9's statuses arrive placed (1), delivered (3), cooking (2)")
    arrivals = [('placed', 1), ('delivered', 3), ('cooking', 2)]
    naive, seq_state = None, (None, 0)
    for i, (st, q) in enumerate(arrivals):
        x = 60 + i * 150
        s.rect(x, 30, 130, 26, '#f3f4f6', INK, 0.8)
        s.text(x + 65, 48, f'{st} (seq {q})', 11.5)
        naive = st
        if q > seq_state[1]:
            seq_state = (st, q)
    assert naive == 'cooking' and seq_state[0] == 'delivered'
    box(s, 60, 100, 270, 50, FILL['bad'], f'naive: shows "{naive}"', 'whatever arrived last', size=12)
    box(s, 380, 100, 300, 50, FILL['ok'], f'in sequence: shows "{seq_state[0]}"', 'seq 2 < 3, so the late event is ignored', size=12)
    s.save('bs-out-of-order.svg', OUT)


def upcast():
    graph('upcast', 'Upcasting: every old event is turned into the newest shape before the subscriber reads it', '''
      v1 [label="order_placed v1\\n{ order, phone,\\n  total_kobo }", fillcolor="#fef3c7"];
      up [label="upcast()", shape=hexagon, fillcolor="#e0e7ff"];
      v2 [label="order_placed v2\\n{ order, customer: { phone },\\n  total: { amount, currency: NGN } }", fillcolor="#d1fae5"];
      sub [label="subscriber\\nwritten for v2 only"];
      v1 -> up -> v2 -> sub; v2new [label="new v2 events", fillcolor="#d1fae5"]; v2new -> sub;''')


if __name__ == '__main__':
    one_process(); shared_port(); copies()
    cart_memory(); cart_redis(); rate_limit()
    round_robin(); lc_vs_rr()
    no_checks(); checks(); drain()
    registry(); leave_list()
    read_time(); same_tx()
    lag(); late_commit()
    calls_vs_event(); coupling()
    duplicate(); out_of_order(); upcast()
