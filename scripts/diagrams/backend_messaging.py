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


if __name__ == '__main__':
    request_path(); job_flow(); naive_race(); duplicates(); skip_locked(); workers_time()
    states(); lease(); slow(); backoff(); shutdown()
