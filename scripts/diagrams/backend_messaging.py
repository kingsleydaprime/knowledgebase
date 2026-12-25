"""Draw the pictures for backend section 10, Messaging and Async, as small SVG files.

    python3 scripts/diagrams/backend_messaging.py      # run from the vault root

Every number a lesson quotes comes from its lab, which runs against a real PostgreSQL 18 (and, from lesson 03, real
brokers) and asserts it. The same numbers are written here and checked against each other.
Output: backend/images/bq-*.svg.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from svgkit import INK, PIX, FONT, TRUE as RED, ACCENT as GREEN, Svg, save_dot  # noqa: E402
from backend_networking import FILL, GREY, MUTED, ORANGE, arrow, box, defs  # noqa: E402
from backend_cache import table  # noqa: E402

OUT = os.path.join('backend', 'images')


def graph(name, title, body, rankdir='LR', extra=''):
    src = (f'digraph {{ bgcolor="white"; pad=0.25; rankdir={rankdir}; nodesep=0.35; ranksep=0.5; {extra}\n'
           f'node [fontname="{FONT}", fontsize=13, shape=box, style="rounded,filled", fillcolor="{FILL["svc"]}", '
           f'color="{INK}", penwidth=1.3, margin="0.15,0.07"];\n'
           f'edge [fontname="{FONT}", fontsize=11, color="{INK}", fontcolor="#374151", arrowsize=0.8];\n'
           f'{body}\n}}')
    save_dot(src, 'bq-' + name + '.svg', title, OUT)


def bars(name, title, labels, values, unit, width=680, colors=None, fmt='{:,}', left=250):
    h = 70 + 40 * len(values)
    s = Svg(width, h, title)
    vmax = max(values)
    x0, w = left, width - left - 140
    for i, (lab, v) in enumerate(zip(labels, values)):
        y = 30 + i * 40
        s.text(x0 - 10, y + 19, lab, 13, anchor='end')
        s.rect(x0, y + 4, max(2, w * v / vmax), 22, colors[i] if colors else PIX)
        s.text(x0 + w * v / vmax + 8, y + 20, fmt.format(v) + unit, 12.5, anchor='start', color=MUTED)
    s.text(width / 2, h - 14, title, 12, color=MUTED)
    s.save(f'bq-{name}.svg', OUT)


def sequence(name, title, actors, messages, width=720, note=None):
    """A message-sequence picture. messages: (from, to, label, colour[, sublabel])."""
    gap = 52
    h = 90 + gap * len(messages) + (40 if note else 10)
    s = Svg(width, h, title)
    mk = defs(s)
    xs = [90 + i * (width - 180) / (len(actors) - 1) for i in range(len(actors))]
    for x, a in zip(xs, actors):
        box(s, x - 70, 14, 140, 34, FILL['db'] if a == 'jobs table' else FILL['svc'], a)
        s.line(x, 48, x, h - (44 if note else 14), GREY, 1.2, dash='4,4')
    y = 82
    for m in messages:
        a, b, label, color = m[:4]
        x1, x2 = xs[actors.index(a)], xs[actors.index(b)]
        arrow(s, mk, x1, y, x2 + (-4 if x2 > x1 else 4), y + 10, color, 1.8)
        s.text((x1 + x2) / 2, y - 4, label, 12, weight='bold')
        if len(m) > 4:
            s.text((x1 + x2) / 2, y + 26, m[4], 11, color=MUTED)
        y += gap
    if note:
        s.text(width / 2, h - 16, note, 12, color=MUTED)
    s.save(f'bq-{name}.svg', OUT)


class Timeline:
    """Rows of bars on one time axis, in milliseconds."""

    def __init__(self, title, t_max, rows, width=720, left=170, tick=100):
        self.rows = rows
        self.h = 80 + 46 * rows
        self.s = Svg(width, self.h, title)
        self.x0, self.w, self.t_max = left, width - left - 30, t_max
        self.mk = defs(self.s)
        axis = 40 + 46 * rows
        self.s.line(self.x0, axis, self.x0 + self.w, axis, INK, 1.2)
        for t in range(0, t_max + 1, tick):
            self.s.line(self.x(t), axis, self.x(t), axis + 5, INK, 1.2)
            self.s.text(self.x(t), axis + 19, f'{t:,}', 11, color=MUTED)
        self.s.text(self.x0 + self.w, axis + 34, 'milliseconds', 11, color=MUTED, anchor='end')

    def x(self, t):
        return self.x0 + self.w * t / self.t_max

    def y(self, row):
        return 30 + 46 * row

    def label(self, row, text):
        self.s.text(self.x0 - 10, self.y(row) + 17, text, 12.5, anchor='end')

    def span(self, row, t1, t2, color, text='', text_color=INK):
        self.s.rect(self.x(t1), self.y(row) + 3, max(2, self.x(t2) - self.x(t1)), 20, color, INK, 0.8)
        if text:
            self.s.text((self.x(t1) + self.x(t2)) / 2, self.y(row) + 17, text, 11, color=text_color)

    def mark(self, t, text, color=RED, rows=None):
        top, bottom = self.y(0) - 4, self.y(rows if rows is not None else self.rows) - 8
        self.s.line(self.x(t), top, self.x(t), bottom, color, 1.4, dash='4,3')
        self.s.text(self.x(t), top - 4, text, 11, color=color)

    def save(self, name):
        self.s.save(f'bq-{name}.svg', OUT)


# ---------------------------------------------------------------- Queues and Workers 1 (lab 01)

ORDERS = 50
SMS_MS = 20
INLINE_MS = 1_130        # about: 1,118 to 1,132 in four runs; the lab asserts at least 50 × 20 = 1,000
QUEUED_MS = 260          # about: 256 to 264; the lab asserts under half of inline
assert INLINE_MS >= ORDERS * SMS_MS and QUEUED_MS < INLINE_MS / 2
JOBS = 100
NAIVE_TEXTS = 397        # every run; the lab asserts 380 to 400, with at least 95 customers texted twice or more
assert 380 <= NAIVE_TEXTS <= 4 * JOBS
ONE_WORKER_MS = 2_300    # about: 2,282 to 2,326; 100 × 20 ms of sending plus the claims
FOUR_WORKERS_MS = 610    # about: 586 to 633; the lab asserts under a third of one worker
assert ONE_WORKER_MS >= JOBS * SMS_MS and FOUR_WORKERS_MS < ONE_WORKER_MS / 3


def request_path():
    bars('request-path', f'{ORDERS} orders, one after another, with a {SMS_MS} ms SMS provider',
         ['text inside the request', 'add a job, text later'], [INLINE_MS, QUEUED_MS], ' ms',
         colors=[RED, GREEN])


def job_flow():
    graph('job-flow', 'The order and its job are saved in one transaction; workers send the texts later', '''
      req [label="POST /orders", fillcolor="#f3f4f6"];
      subgraph cluster_tx { label="one transaction"; fontname="Helvetica"; fontsize=12; style="rounded,dashed";
        o [label="INSERT order", fillcolor="#d1fae5"]; j [label="INSERT job", fillcolor="#d1fae5"];
        p [label="UPDATE portions", fillcolor="#d1fae5"]; o -> j -> p [style=invis]; }
      req -> o [label="  answered\\n  after COMMIT"];
      t [label="jobs table\\nstatus = queued", shape=cylinder, fillcolor="#d1fae5"];
      j -> t [style=dashed];
      w1 [label="worker 1"]; w2 [label="worker 2"]; w3 [label="worker 3"]; w4 [label="worker 4"];
      t -> w1; t -> w2; t -> w3; t -> w4;
      s [label="SMS provider\\n20 ms a text", fillcolor="#fef3c7"];
      w1 -> s; w2 -> s; w3 -> s; w4 -> s;''')


def naive_race():
    sequence('naive-race', 'Two naive workers: both find job 1 before either marks it done',
             ['worker 1', 'jobs table', 'worker 2', 'SMS provider'], [
                 ('worker 1', 'jobs table', 'SELECT … queued LIMIT 1', INK, 'job 1'),
                 ('worker 2', 'jobs table', 'SELECT … queued LIMIT 1', INK, 'job 1 again: still queued'),
                 ('worker 1', 'SMS provider', 'send to 080…01', ORANGE),
                 ('worker 2', 'SMS provider', 'send to 080…01', RED, 'the same customer, a second text'),
                 ('worker 1', 'jobs table', "UPDATE … 'done'", INK),
                 ('worker 2', 'jobs table', "UPDATE … 'done'", INK, 'already done: nothing stops it')],
             note='with 4 workers in step, 100 jobs became 397 texts')


def duplicates():
    bars('duplicates', f'Texts sent for {JOBS} jobs by 4 workers',
         ['find, then mark done (naive)', 'UPDATE … SKIP LOCKED'], [NAIVE_TEXTS, JOBS], ' texts',
         colors=[RED, GREEN])


def skip_locked():
    s = Svg(720, 300, 'Four claims at the same moment: each skips the rows already locked and takes the next')
    rows = [(1, 'queued', 'locked by worker 1'), (2, 'queued', 'locked by worker 2'),
            (3, 'queued', 'locked by worker 3'), (4, 'queued', 'locked by worker 4'),
            (5, 'queued', 'free'), (6, 'queued', 'free')]
    fills = {(i, 2): '#dbeafe' for i in range(4)}
    table(s, 30, 46, ['id', 'status', 'at this moment'], rows, [60, 110, 200], fills, 'jobs')
    notes = ['worker 1: row 1 is free, lock it', 'worker 2: row 1 locked, skip; take 2',
             'worker 3: skip 1 and 2; take 3', 'worker 4: skip 1, 2 and 3; take 4']
    for i, n in enumerate(notes):
        s.text(430, 46 + 26 * (i + 1) + 17, n, 12, anchor='start')
    s.text(360, 270, 'without SKIP LOCKED, workers 2 to 4 would wait for row 1 instead', 12, color=MUTED)
    s.save('bq-skip-locked.svg', OUT)


def workers_time():
    bars('workers-time', f'{JOBS} texts of {SMS_MS} ms each, claimed with SKIP LOCKED',
         ['1 worker', '4 workers'], [ONE_WORKER_MS, FOUR_WORKERS_MS], ' ms', colors=[PIX, GREEN])


# ---------------------------------------------------------------- Queues and Workers 2 (lab 02)

LEASE_MS = 300
SLOW_MS = 600
BEAT_MS = LEASE_MS // 3
BASE_MS = 100
MAX_ATTEMPTS = 5
GAPS = [106, 207, 410]   # about: 105–110, 203–209, 403–415 in seven runs; the lab asserts each within 80 ms
BACKOFF = [BASE_MS * 2 ** (n - 1) for n in (1, 2, 3)]
assert BACKOFF == [100, 200, 400] and all(b <= g < b + 80 for b, g in zip(BACKOFF, GAPS))
assert sum(BASE_MS * 2 ** (n - 1) for n in range(1, MAX_ATTEMPTS)) == 1_500   # waits before a job fails
STOP_AT, JOB_MS, STOP_JOBS = 250, 100, 20
DONE_AT_STOP = -(-STOP_AT // JOB_MS)   # the job in hand when stop() is called finishes too
assert DONE_AT_STOP == 3


def states():
    graph('states', 'The life of a job', f'''
      q [label="queued\\n(run_at ≤ now)", fillcolor="#fef3c7"];
      r [label="running\\nlocked_by, locked_until"];
      d [label="done", fillcolor="#d1fae5"]; f [label="failed\\nstays for a person", fillcolor="#fee2e2"];
      q -> r [label=" claim: attempts + 1"];
      r -> d [label=" handler returned"];
      r -> q [label=" handler threw, attempts < {MAX_ATTEMPTS}\\n run_at = now + {BASE_MS} × 2^(attempts − 1) ms"];
      r -> r [label=" lease ran out:\\n another worker claims it"];
      r -> f [label=" threw on attempt {MAX_ATTEMPTS}"];''', rankdir='LR')


def lease():
    t = Timeline('Worker A claims the job and dies; the lease runs out at 300 ms and worker B takes it',
                 600, 2)
    t.label(0, 'worker A')
    t.span(0, 0, LEASE_MS, '#dbeafe', 'holds the lease, never finishes')
    t.label(1, 'worker B')
    t.span(1, 0, 8, ORANGE)
    t.s.text(t.x(12), t.y(1) + 17, 'looks: nothing it may take', 11, anchor='start', color=MUTED)
    t.span(1, 350, 360, GREEN)
    t.s.text(t.x(368), t.y(1) + 17, 'attempt 2: sends, done', 11, anchor='start')
    t.mark(LEASE_MS, 'lease ends')
    t.save('lease')


def slow():
    t = Timeline(f'A {SLOW_MS} ms job and a {LEASE_MS} ms lease, without and with a heartbeat', 1_000, 4)
    t.label(0, 'no heartbeat: A')
    t.span(0, 0, SLOW_MS, '#dbeafe', 'attempt 1 … sends')
    t.label(1, 'B')
    t.span(1, LEASE_MS + 10, LEASE_MS + 10 + SLOW_MS, '#fecaca', 'attempt 2 … sends again')
    t.mark(LEASE_MS, 'lease ends', rows=2)
    t.label(2, 'heartbeat: A')
    t.span(2, 0, SLOW_MS, '#d1fae5', 'attempt 1 … sends once')
    for b in range(BEAT_MS, SLOW_MS, BEAT_MS):
        t.s.line(t.x(b), t.y(2) - 7, t.x(b), t.y(2) + 3, GREEN, 2.5)
    t.s.text(t.x(SLOW_MS) + 6, t.y(2) + 2, 'a beat every 100 ms', 10.5, anchor='start', color=GREEN)
    t.label(3, 'B')
    t.s.text(t.x(10), t.y(3) + 17, f'never sees an expired lease: each beat sets it {LEASE_MS} ms ahead',
             11, anchor='start', color=MUTED)
    t.save('slow')


def backoff():
    starts = [0]
    for g in GAPS:
        starts.append(starts[-1] + g)
    t = Timeline('The provider fails 3 times: each wait is twice the last, and attempt 4 succeeds', 800, 1)
    t.label(0, 'attempts')
    for i, a in enumerate(starts):
        t.span(0, a, a + 8, RED if i < 3 else GREEN)
        t.s.text(t.x(a + 4), t.y(0) - 4, f'{i + 1}', 12, weight='bold')
    for i, (a, g) in enumerate(zip(starts, GAPS)):
        t.s.text(t.x(a + g / 2), t.y(0) + 40, f'waited {g} ms', 11, color=MUTED)
    t.save('backoff')


def shutdown():
    t = Timeline(f'stop() at {STOP_AT} ms: job {DONE_AT_STOP} is in hand and finishes; '
                 f'{STOP_JOBS - DONE_AT_STOP} stay queued', 500, 1)
    t.label(0, 'one worker')
    for j in range(DONE_AT_STOP):
        t.span(0, j * JOB_MS + 2, (j + 1) * JOB_MS, '#d1fae5', f'job {j + 1}')
    t.mark(STOP_AT, 'stop()', ORANGE)
    t.s.text(t.x(DONE_AT_STOP * JOB_MS + 8), t.y(0) + 17, 'exits: nothing left running', 11, anchor='start')
    t.save('shutdown')


def offsets(s, x, y, n, cell, fills, numbered=True):
    """One partition drawn as a row of offset cells. fills: offset -> colour."""
    for o in range(n):
        s.rect(x + o * cell, y, cell - 2, 24, fills.get(o, '#f3f4f6'), INK, 0.6)
        if numbered:
            s.text(x + o * cell + cell / 2 - 1, y + 16, str(o), 10)


# ---------------------------------------------------------------- RabbitMQ 1 (lab 03)

RMQ_MSGS = 100
CRASH_MS = 200
AUTO_SENT = CRASH_MS // SMS_MS            # about 10; the lab asserts 5 to 15
REQUEUED = RMQ_MSGS - AUTO_SENT          # manual ack: about 90 back; sent + requeued is 99 to 101
RMQ_SLOW_MS, RMQ_FAST_MS = 100, 10
NOLIMIT_EACH = RMQ_MSGS // 2
NOLIMIT_MS = NOLIMIT_EACH * RMQ_SLOW_MS
assert NOLIMIT_MS == 5_000
P1_MS, P1_FAST = 1_120, 89   # measured by the rabbitmq-1 lab on RabbitMQ 4.4.1 (1,123 to 1,133 ms)
P1_SLOW = RMQ_MSGS - P1_FAST
assert P1_MS > RMQ_MSGS / (1 / RMQ_SLOW_MS + 1 / RMQ_FAST_MS)   # no faster than with no overhead at all


def rabbit_model():
    graph('rabbit-model', 'Publishers send to an exchange; bindings copy messages into queues; consumers ack', '''
      pub [label="publisher\\n(POST /orders)", fillcolor="#f3f4f6"];
      ex [label="exchange\\norders", shape=hexagon, fillcolor="#fef3c7"];
      q1 [label="queue sms", shape=cylinder, fillcolor="#d1fae5"];
      q2 [label="queue kitchen", shape=cylinder, fillcolor="#d1fae5"];
      c1 [label="SMS consumer"]; c2 [label="kitchen consumer"];
      pub -> ex [label=" publish"];
      ex -> q1 [label=" binding"]; ex -> q2 [label=" binding"];
      q1 -> c1 [label=" push"]; q2 -> c2 [label=" push"];
      c1 -> q1 [label=" ack: delete", style=dashed, constraint=false];
      c2 -> q2 [label=" ack: delete", style=dashed, constraint=false];''')


def ack_lost():
    s = Svg(720, 230, f'A consumer dies after {CRASH_MS} ms holding {RMQ_MSGS} messages')
    x0, w = 145, 420
    sent_w = w * AUTO_SENT / RMQ_MSGS
    for row, (name, back, note) in enumerate([
            ('auto ack', 0, f'about {REQUEUED} lost: counted done when pushed'),
            ('manual ack', REQUEUED, f'about {REQUEUED} back in the queue')]):
        y = 40 + row * 80
        s.text(130, y + 18, name, 13, anchor='end', weight='bold')
        s.rect(x0, y, sent_w, 26, PIX, INK, 0.8)
        s.text(x0 + sent_w / 2, y + 18, f'{AUTO_SENT}', 11, color='white')
        s.rect(x0 + sent_w, y, w - sent_w, 26, '#d1fae5' if back else '#fecaca', INK, 0.8)
        s.text(x0 + sent_w + (w - sent_w) / 2, y + 18, note, 11.5)
        s.text(x0 + w + 10, y + 18, f'{AUTO_SENT + back} of {RMQ_MSGS} safe', 12, anchor='start',
               color=GREEN if back else RED)
    s.text(360, 210, f'{CRASH_MS} ms ÷ {SMS_MS} ms a text ≈ {AUTO_SENT} texts (blue) before the crash', 12,
           color=MUTED)
    s.save('bq-ack-lost.svg', OUT)


def prefetch():
    t = Timeline(f'{RMQ_MSGS} messages, a {RMQ_SLOW_MS} ms and a {RMQ_FAST_MS} ms consumer', 5_000, 4, tick=1_000)
    t.label(0, 'no limit: slow')
    t.span(0, 0, NOLIMIT_MS, '#fecaca', f'{NOLIMIT_EACH} messages, {NOLIMIT_MS:,} ms')
    t.label(1, 'fast')
    t.span(1, 0, NOLIMIT_EACH * RMQ_FAST_MS, '#dbeafe')
    t.s.text(t.x(NOLIMIT_EACH * RMQ_FAST_MS) + 6, t.y(1) + 17, f'{NOLIMIT_EACH}, then idle', 11, anchor='start')
    t.label(2, 'prefetch 1: slow')
    t.span(2, 0, P1_MS, '#d1fae5')
    t.s.text(t.x(P1_MS) + 6, t.y(2) + 17, f'about {P1_SLOW}', 11, anchor='start')
    t.label(3, 'fast')
    t.span(3, 0, P1_MS, '#d1fae5')
    t.s.text(t.x(P1_MS) + 6, t.y(3) + 17, f'about {P1_FAST}: all done in about {P1_MS:,} ms', 11, anchor='start')
    t.save('prefetch')


# ---------------------------------------------------------------- RabbitMQ 2 (lab 04)

RESTART = {'classic, not persistent': 0, 'classic, persistent': 100, 'quorum queue': 100}
MAX_LEN = 10
TOPIC_KEYS = ['order.placed.yaba', 'order.placed.ikeja', 'order.placed.lekki', 'order.cancelled.yaba',
              'order.cancelled.ikeja', 'order.refunded.yaba', 'order.placed.yaba.express']
BINDINGS = [('sms', 'order.placed.*'), ('audit', 'order.#'), ('yaba-kitchen', '*.*.yaba')]


def topic_match(p, k):
    """RabbitMQ's topic match on word lists: * is exactly one word, # is zero or more."""
    if not p:
        return not k
    if p[0] == '#':
        return any(topic_match(p[1:], k[i:]) for i in range(len(k) + 1))
    return bool(k) and p[0] in ('*', k[0]) and topic_match(p[1:], k[1:])


TOPIC_COUNTS = {q: sum(topic_match(b.split('.'), k.split('.')) for k in TOPIC_KEYS) for q, b in BINDINGS}
assert TOPIC_COUNTS == {'sms': 3, 'audit': 7, 'yaba-kitchen': 3}, TOPIC_COUNTS


def restart():
    bars('restart', f'{RMQ_MSGS} messages, then the broker restarts: how many are still there',
         list(RESTART), list(RESTART.values()), '', colors=[RED, GREEN, GREEN])


def confirms():
    s = Svg(720, 210, f'Publishing {RMQ_MSGS} messages to a queue that holds {MAX_LEN}')
    x0, w = 170, 420
    kw = w * MAX_LEN / RMQ_MSGS
    for row, (name, left, right, bad) in enumerate([
            ('plain channel', 'kept', f'{RMQ_MSGS - MAX_LEN} lost, and publish said true', True),
            ('confirm channel', 'acks', f'{RMQ_MSGS - MAX_LEN} nacks: you know which', False)]):
        y = 40 + row * 70
        s.text(x0 - 12, y + 18, name, 13, anchor='end', weight='bold')
        s.rect(x0, y, kw, 26, '#d1fae5', INK, 0.8)
        s.text(x0 + kw / 2, y + 18, f'{MAX_LEN}', 11)
        s.text(x0 + kw / 2, y - 5, left, 10.5, color=MUTED)
        s.rect(x0 + kw, y, w - kw, 26, '#fecaca' if bad else '#fef3c7', INK, 0.8)
        s.text(x0 + kw + (w - kw) / 2, y + 18, right, 11.5, color=RED if bad else INK)
    s.text(360, 190, f'the first nack is message {MAX_LEN + 1}: the queue was full', 12, color=MUTED)
    s.save('bq-confirms.svg', OUT)


def topic():
    body = 'ex [label="topic exchange\\norder-events", shape=hexagon, fillcolor="#fef3c7"];\n'
    for i, k in enumerate(TOPIC_KEYS):
        body += f'k{i} [label="{k}", fillcolor="#f3f4f6", fontsize=11]; k{i} -> ex [arrowsize=0.5];\n'
    for q, b in BINDINGS:
        n = q.replace('-', '_')
        body += (f'{n} [label="{q}\\n{TOPIC_COUNTS[q]} messages", shape=cylinder, fillcolor="#d1fae5"];\n'
                 f'ex -> {n} [label=" {b}"];\n')
    graph('topic', f'{len(TOPIC_KEYS)} order events through a topic exchange: * is one word, # is any number',
          body)


# ---------------------------------------------------------------- Kafka 1 (lab 05)

PARTS_CUSTOMERS = [10, 10, 5]           # murmur2 of the 25 lab phones mod 3, as the lab asserts
EVENTS_EACH = 12
PARTS_EVENTS = [c * EVENTS_EACH for c in PARTS_CUSTOMERS]
assert PARTS_EVENTS == [120, 120, 60] and sum(PARTS_EVENTS) == 300


def partitions():
    bars('partitions', f'{sum(PARTS_CUSTOMERS)} phones hashed with murmur2 into 3 partitions, '
         f'{EVENTS_EACH} events each', [f'partition {i}: {c} customers' for i, c in enumerate(PARTS_CUSTOMERS)],
         PARTS_EVENTS, ' events', left=230)


def nokey():
    s = Svg(720, 250, "Where three customers' events go, with a key and without")
    cols = [('#dbeafe', 'Ada'), ('#fef3c7', 'Bola'), ('#d1fae5', 'Chidi')]
    for half, (title, keyed) in enumerate([('key = phone', True), ('no key: round robin', False)]):
        x = 30 + half * 350
        s.text(x + 170, 30, title, 13, weight='bold')
        for p in range(3):
            y = 50 + p * 55
            s.text(x + 30, y + 18, f'p{p}', 12, anchor='end')
            for e in range(6):
                who = p if keyed else (p + e) % 3
                s.rect(x + 40 + e * 46, y, 42, 26, cols[who][0], INK, 0.6)
                s.text(x + 61 + e * 46, y + 17, cols[who][1], 10)
    s.text(360, 230, 'with a key, each customer is in one log, in order; without one, every customer is in all three',
           12, color=MUTED)
    s.save('bq-nokey.svg', OUT)


def log():
    s = Svg(720, 170, "One partition: reading moves a group's bookmark, it never removes anything")
    n, cell, x0 = 24, 24, 40
    offsets(s, x0, 70, n, cell, {o: '#d1fae5' for o in range(n)}, numbered=False)
    s.text(x0 + 4, 64, 'offset 0', 11, anchor='start', color=MUTED)
    s.text(x0 + n * cell - 4, 64, '119', 11, anchor='end', color=MUTED)
    mk = defs(s)
    end = x0 + n * cell
    for label, pos, color in [('kitchen group at 120', 120, GREEN), ('reports group at 45', 45, ORANGE)]:
        x = x0 + n * cell * pos / 120
        arrow(s, mk, x, 130, x, 98, color, 1.8)
        s.text(x, 146, label, 12, color=color, anchor='end' if pos == 120 else 'middle')
    arrow(s, mk, end + 4, 82, end + 60, 82, GREY, 1.6, dash='4,3')
    s.text(end + 34, 74, 'new events', 10.5, color=MUTED)
    s.save('bq-log.svg', OUT)


# ---------------------------------------------------------------- Kafka 2 (lab 06)

GROUP_STEPS = [[3], [2, 1], [1, 1, 1], [1, 1, 1, 0]]
assert all(sum(g) == 3 for g in GROUP_STEPS)
CRASH_AT, EVERY = 60, 25
LAST_COMMIT = CRASH_AT // EVERY * EVERY            # committed after offset 49
TWICE = CRASH_AT - LAST_COMMIT                     # commit after: 50 to 59 handled again
NEVER = LAST_COMMIT + EVERY - CRASH_AT             # commit before: 75 was committed, 60 to 74 never handled
assert (LAST_COMMIT, TWICE, NEVER) == (50, 10, 15)
TAKINGS = 748_500


def groups():
    s = Svg(720, 230, 'Three partitions shared out as members join the group')
    cols = [PIX, GREEN, ORANGE]
    for row, g in enumerate(GROUP_STEPS):
        y = 30 + row * 46
        s.text(150, y + 18, f'{len(g)} member{"s" if len(g) > 1 else ""}', 13, anchor='end')
        x = 165
        for m, n in enumerate(g):
            w = 130 * n if n else 70
            s.rect(x, y, w, 26, cols[m] if n else '#f3f4f6', INK, 0.8)
            s.text(x + w / 2, y + 18, (f'{n} partition{"s" if n > 1 else ""}' if n else 'idle'), 11,
                   color='white' if n else MUTED)
            x += w + 6
    s.text(360, 215, 'a partition goes to one member at a time, so a fourth member gets nothing', 12, color=MUTED)
    s.save('bq-groups.svg', OUT)


def commit():
    s = Svg(740, 240, f'A crash at offset {CRASH_AT}, committing every {EVERY}')
    n, cell, x0 = 80, 7, 150
    for row, (name, fills, note, color) in enumerate([
            ('commit after', {o: '#fecaca' for o in range(LAST_COMMIT, CRASH_AT)},
             f'{LAST_COMMIT} to {CRASH_AT - 1} handled twice ({TWICE})', RED),
            ('commit before', {o: '#fef3c7' for o in range(CRASH_AT, LAST_COMMIT + EVERY)},
             f'{CRASH_AT} to {LAST_COMMIT + EVERY - 1} never handled ({NEVER})', ORANGE)]):
        y = 50 + row * 80
        s.text(x0 - 10, y + 16, name, 13, anchor='end', weight='bold')
        for o in range(n):
            s.rect(x0 + o * cell, y, cell - 1, 22, fills.get(o, '#d1fae5' if o < CRASH_AT else '#f3f4f6'))
        for o in (0, LAST_COMMIT, CRASH_AT, LAST_COMMIT + EVERY):
            s.text(x0 + o * cell, y - 5, str(o), 10, color=MUTED)
        s.line(x0 + CRASH_AT * cell, y - 2, x0 + CRASH_AT * cell, y + 26, RED, 2)
        s.text(x0 + n * cell / 2, y + 44, note, 12, color=color)
    s.text(370, 225, f'the restart reads from the committed offset: {LAST_COMMIT} when committing after, '
                     f'{LAST_COMMIT + EVERY} when committing before', 12, color=MUTED)
    s.save('bq-commit.svg', OUT)


def replay():
    graph('replay', "Replay: reset the group's offsets and read every event again", f'''
      t [label="orders topic\\n300 events, all kept", shape=cylinder, fillcolor="#d1fae5"];
      r1 [label="takings group\\nfirst read: ₦{TAKINGS:,}"];
      reset [label="reset offsets\\nto the start", fillcolor="#fef3c7"];
      r2 [label="takings group\\nread again: ₦{TAKINGS:,}"];
      t -> r1 -> reset -> r2; t -> r2 [style=dashed, label=" same 300"];''')


# ---------------------------------------------------------------- Azure Service Bus (lab 07)

MAX_DELIVERY = 3


def peek_lock():
    graph('peek-lock', 'Peek-lock: a message is locked while one receiver works on it', f'''
      q [label="queue", shape=cylinder, fillcolor="#d1fae5"];
      l [label="locked\\nto one receiver", fillcolor="#fef3c7"];
      d [label="deleted", fillcolor="#d1fae5"];
      dlq [label="dead-letter sub-queue\\nMaxDeliveryCountExceeded", fillcolor="#fee2e2"];
      q -> l [label=" receive"];
      l -> d [label=" complete"];
      l -> q [label=" abandon or lock expires:\\n delivery count + 1"];
      l -> dlq [label=" past MaxDeliveryCount ({MAX_DELIVERY})"];''')


def sessions():
    graph('sessions', 'A session queue: each receiver locks one customer and gets that customer in order', '''
      subgraph cluster_q { label="session queue"; fontname="Helvetica"; style="rounded,dashed";
        a [label="Ada: 1 2 3 4", fillcolor="#dbeafe"]; b [label="Bola: 1 2 3 4", fillcolor="#fef3c7"];
        c [label="Chidi: 1 2 3 4", fillcolor="#d1fae5"]; }
      r1 [label="receiver 1", fillcolor="#f3f4f6"]; r2 [label="receiver 2", fillcolor="#f3f4f6"];
      a -> r1 [label=" locked: Ada"]; b -> r2 [label=" locked: Bola"];
      c -> r1 [style=dashed, label=" next free\\n session"];''')


def sb_topic():
    graph('sb-topic', 'A Service Bus topic: each subscription gets its own copy, a filter picks some', '''
      t [label="topic order-events\\n6 events, 3 in Yaba", shape=hexagon, fillcolor="#fef3c7"];
      s1 [label="subscription sms\\nno filter: 6", shape=cylinder, fillcolor="#d1fae5"];
      s2 [label="subscription yaba-kitchen\\narea = 'yaba': 3", shape=cylinder, fillcolor="#d1fae5"];
      t -> s1; t -> s2;''')


# ---------------------------------------------------------------- Dead-Letter Queues 1 (lab 08)

QUORUM_LIMIT = 20
DLQ_LIMIT = 3


def poison():
    s = Svg(720, 240, 'Tries of one poison message, three ways')
    rows = [('classic + requeue', 'over a thousand a second, for ever: the queue behind it stops', RED, None),
            ('quorum, RabbitMQ 4 default', f'{QUORUM_LIMIT + 1} tries, then silently deleted', ORANGE,
             QUORUM_LIMIT + 1),
            (f'limit {DLQ_LIMIT} + dead-letter exchange', f'{DLQ_LIMIT + 1} tries, then kept in sms.dead', GREEN,
             DLQ_LIMIT + 1)]
    x0, w, scale = 245, 440, 40
    for i, (name, note, color, tries) in enumerate(rows):
        y = 34 + i * 60
        s.text(x0 - 12, y + 18, name, 12.5, anchor='end')
        bw = w if tries is None else w * tries / scale
        s.rect(x0, y, bw, 26, color)
        if tries is None:
            s.text(x0 + w / 2, y + 44, note, 11.5, color=RED)
        else:
            s.text(x0 + bw + 8, y + 18, note, 11.5, anchor='start')
    s.text(360, 225, 'bar length is the number of tries; the first one never stops', 12, color=MUTED)
    s.save('bq-poison.svg', OUT)


def dlx():
    graph('dlx', f'A quorum queue with a delivery limit of {DLQ_LIMIT} and a dead-letter exchange', f'''
      p [label="publisher", fillcolor="#f3f4f6"];
      q [label="queue sms\\nquorum, x-delivery-limit {DLQ_LIMIT}", shape=cylinder, fillcolor="#d1fae5"];
      c [label="SMS consumer"];
      x [label="exchange sms.dlx", shape=hexagon, fillcolor="#fef3c7"];
      d [label="queue sms.dead\\nx-death: delivery_limit", shape=cylinder, fillcolor="#fee2e2"];
      p -> q -> c;
      c -> q [label=" reject, requeue", style=dashed, constraint=false];
      q -> x [label=" past the limit"]; x -> d;''')


def error_kinds():
    graph('error-kinds', 'Sort a failure before deciding what to do with it', '''
      e [label="handler threw", fillcolor="#f3f4f6"];
      t [label="temporary\\ntimeout, provider down", fillcolor="#fef3c7"];
      p [label="permanent\\ninvalid data, missing record, a bug", fillcolor="#fee2e2"];
      r [label="retry with backoff"]; d [label="dead-letter at once", fillcolor="#fee2e2"];
      e -> t -> r; e -> p -> d;''')


# ---------------------------------------------------------------- Dead-Letter Queues 2 (lab 09)

DLT_ORDERS = 20
BAD = {5: 'invalid phone number', 12: 'invalid phone number', 17: 'unknown dish: ofada stew'}
STUCK_AT = min(BAD)
assert DLT_ORDERS - len(BAD) == 17 and STUCK_AT == 5
FIXED = [o for o, e in BAD.items() if e == 'invalid phone number']
assert FIXED == [5, 12]


def stuck():
    s = Svg(720, 170, f'No dead-letter topic: the partition stops at offset {STUCK_AT}')
    cell, x0 = 30, 60
    fills = {o: '#d1fae5' for o in range(STUCK_AT)}
    fills[STUCK_AT] = '#fecaca'
    offsets(s, x0, 60, DLT_ORDERS, cell, fills)
    s.text(x0 + STUCK_AT * cell / 2, 50, 'handled', 11, color=GREEN)
    s.text(x0 + STUCK_AT * cell + 14, 104, 'fails, for ever', 11, color=RED)
    s.text(x0 + (STUCK_AT + 1 + DLT_ORDERS) * cell / 2, 50, f'{DLT_ORDERS - STUCK_AT - 1} waiting', 11,
           color=MUTED)
    s.text(360, 145, f'committed offset stays at {STUCK_AT}: lag {DLT_ORDERS - STUCK_AT} and growing', 12,
           color=MUTED)
    s.save('bq-stuck.svg', OUT)


def dlt():
    s = Svg(720, 210, 'With a dead-letter topic: 3 tries, then a copy to orders.dlt, and carry on')
    cell, x0 = 30, 60
    fills = {o: ('#fecaca' if o in BAD else '#d1fae5') for o in range(DLT_ORDERS)}
    s.text(x0 - 8, 76, 'orders', 12, anchor='end')
    offsets(s, x0, 60, DLT_ORDERS, cell, fills)
    mk = defs(s)
    for i, (o, e) in enumerate(BAD.items()):
        x = x0 + o * cell + cell / 2
        arrow(s, mk, x, 86, 142 + i * 220, 128, RED, 1.4)
        box(s, 50 + i * 220, 130, 185, 40, FILL['bad'], e, f'from orders/0@{o}', size=11)
    s.text(360, 195, f'{DLT_ORDERS - len(BAD)} handled, committed offset {DLT_ORDERS}, '
                     f'{len(BAD)} in orders.dlt', 12, color=MUTED)
    s.save('bq-dlt.svg', OUT)


def redrive_pic():
    s = Svg(720, 190, f'Redrive after the fix: {len(FIXED)} phone-number letters go back to the end')
    cell, x0 = 28, 40
    n = DLT_ORDERS + len(FIXED)
    fills = {o: '#d1fae5' for o in range(n)}
    for o in BAD:
        fills[o] = '#f3f4f6'
    for o in range(DLT_ORDERS, n):
        fills[o] = '#bfdbfe'
    offsets(s, x0, 50, n, cell, fills)
    s.text(x0 + (DLT_ORDERS + len(FIXED) / 2) * cell, 42, 'redriven: was ' + ' and '.join(map(str, FIXED)),
           10.5, color=PIX, anchor='end')
    s.text(x0 + DLT_ORDERS * cell - 4, 96, f'end offset now {n}', 11.5, color=PIX, anchor='start')
    box(s, 470, 120, 210, 40, FILL['bad'], 'unknown dish: ofada stew', 'stays in orders.dlt', size=11)
    s.text(230, 145, 'redriven copies arrive after newer orders', 12, color=MUTED)
    s.save('bq-redrive.svg', OUT)


if __name__ == '__main__':
    request_path(); job_flow(); naive_race(); duplicates(); skip_locked(); workers_time()
    states(); lease(); slow(); backoff(); shutdown()
    rabbit_model(); ack_lost(); prefetch(); restart(); confirms(); topic()
    partitions(); nokey(); log(); groups(); commit(); replay()
    peek_lock(); sessions(); sb_topic(); poison(); dlx(); error_kinds()
    stuck(); dlt(); redrive_pic()
