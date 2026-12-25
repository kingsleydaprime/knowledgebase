"""Draw the pictures for backend section 15, Testing and Hardening, as small SVG files.

    python3 scripts/diagrams/backend_testing.py      # run from the vault root

The lessons' labs were run on 2026-12-25, so the numbers here are the ones the lessons work out from each lab's
settings, asserted against them. When a lab is run, put its measured numbers here and in the lesson together.
Output: backend/images/bt-*.svg.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from svgkit import INK, PIX, FONT, TRUE as RED, ACCENT as GREEN, Svg, save_dot  # noqa: E402
from backend_networking import FILL, GREY, MUTED, ORANGE  # noqa: E402

OUT = os.path.join('backend', 'images')


def graph(name, title, body, rankdir='LR', extra=''):
    src = (f'digraph {{ bgcolor="white"; pad=0.25; rankdir={rankdir}; nodesep=0.35; ranksep=0.5; {extra}\n'
           f'node [fontname="{FONT}", fontsize=13, shape=box, style="rounded,filled", fillcolor="{FILL["svc"]}", '
           f'color="{INK}", penwidth=1.3, margin="0.15,0.07"];\n'
           f'edge [fontname="{FONT}", fontsize=11, color="{INK}", fontcolor="#374151", arrowsize=0.8];\n'
           f'{body}\n}}')
    save_dot(src, 'bt-' + name + '.svg', title, OUT)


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
    s.save(f'bt-{name}.svg', OUT)


def two_ways(name, title, left, right):
    """Two side-by-side columns of steps: (heading, colour, [lines])."""
    s = Svg(720, 60 + 34 * max(len(left[2]), len(right[2])) + 20, title)
    for x, (head, color, lines) in [(30, left), (380, right)]:
        s.text(x + 155, 30, head, 13, weight='bold', color=color)
        for i, line in enumerate(lines):
            s.rect(x, 44 + i * 34, 310, 26, FILL['bad'] if color == RED and i == len(lines) - 1 else
                   (FILL['ok'] if i == len(lines) - 1 else '#f3f4f6'), INK, 0.6)
            s.text(x + 10, 61 + i * 34, line, 11.5, anchor='start')
    s.save(f'bt-{name}.svg', OUT)


# ---------------------------------------------------------------- Testing a Backend 1 and 2 (labs 02, 04)

assert int('5000') + 1500 == 6500 and '5000' + str(1500) == '50001500'


def fake_vs_real():
    two_ways('fake-vs-real', 'spentAfter(5,000 kobo spent, next order 1,500)',
             ('fake repository', GREEN, ['spentBy → 5000 (a number)', '5000 + 1500', '6500']),
             ('PostgreSQL', RED, ['sum() is a bigint → "5000" (a string)', '"5000" + 1500', '"50001500"']))


TESTS, PHONES = 200, 10
assert TESTS - PHONES == 190


def isolation():
    bars('isolation', f'{TESTS} tests sharing a database, {PHONES} phones: tests failed',
         ['nothing isolates them', 'TRUNCATE before each', 'transaction rolled back'], [TESTS - PHONES, 0.4, 0.4], '',
         colors=[RED, GREEN, GREEN], fmt='{:.0f}')


def timezone():
    s = Svg(720, 190, 'The same moment in UTC and in Lagos (UTC+1)')
    x0, w = 60, 600
    for row, (label, offset) in enumerate([('UTC', 0), ('Lagos', 1)]):
        y = 50 + row * 60
        s.text(x0 - 10, y + 16, label, 12.5, anchor='end')
        for h in range(20, 29):
            x = x0 + w * (h - 20) / 8
            day = 30 if (h + offset) < 24 else 1
            s.rect(x, y, w / 8 - 2, 24, '#dbeafe' if day == 30 else '#d1fae5', INK, 0.5)
            s.text(x + w / 16, y + 16, f'{(h + offset) % 24:02d}:00', 10)
        s.text(x0 + w + 6, y + 16, '', 10)
    mark = x0 + w * 3.5 / 8
    s.line(mark, 40, mark, 140, RED, 1.6, dash='4,3')
    s.text(mark, 160, '23:30 UTC on 30 Nov = 00:30 Lagos on 1 Dec', 11.5, color=RED)
    s.text(360, 180, 'blue: 30 November; green: 1 December', 11, color=MUTED)
    s.save('bt-timezone.svg', OUT)


# ---------------------------------------------------------------- Load Testing 1-3 (labs 03, 05, 06)

CAPACITY = 50


def open_closed():
    bars('open-closed', f'The same server (capacity {CAPACITY}/s) overloaded, measured two ways: p99',
         ['4 closed-model users', 'open model, 80 arrivals/s'], [80, 4800], ' ms', colors=[ORANGE, RED])


def stress():
    rates = [20, 40, 60, 80]
    # p99 of each 4-second step, measured 2026-12-25. Worked out: the queue grows by (rate - capacity) a second and
    # each request ahead costs 20 ms; the 80 step starts behind the queue the 60 step left.
    p99 = [40, 30, 1000, 3500]
    left = [(r - CAPACITY) * 4 for r in rates[2:]]
    worked = [left[0] * 1000 / CAPACITY, sum(left) * 1000 / CAPACITY]
    assert all(abs(m - w) < 0.35 * w for m, w in zip(p99[2:], worked))
    bars('stress', 'Stress in 4-second steps: p99 at the end of each step', [f'{r}/s' for r in rates], p99, ' ms',
         colors=[GREEN, GREEN, ORANGE, RED])


def spike():
    s = Svg(720, 250, 'A spike of 150/s for 2 s (from second 3 to 5): p99 by second')
    x0, w, y0, h = 70, 600, 200, 160
    queued = [20, 20, 20, 2000, 4000, 3200, 2400, 1600, 800, 30, 20]
    shed = [20, 20, 20, 400, 400, 20, 20, 20, 20, 20, 20]
    top = 4000
    for series, color, label in [(queued, RED, 'queueing'), (shed, GREEN, 'shedding at 20 in flight')]:
        pts = [f'{x0 + w * (i + 0.5) / 11:.1f},{y0 - h * v / top:.1f}' for i, v in enumerate(series)]
        s.path('M' + ' L'.join(pts), color, 2.2)
        s.text(x0 + w * 6.5 / 11 + 8, y0 - h * series[6] / top - 8, label, 11.5, anchor='start', color=color)
    s.rect(x0 + w * 3 / 11, y0 - h, w * 2 / 11, h, '#fef3c7', 'none', 1, 0.5)
    s.line(x0, y0, x0 + w, y0, INK, 1)
    for i in range(0, 12):
        s.text(x0 + w * i / 11, y0 + 16, f'{i}s', 10, color=MUTED)
    s.save('bt-spike.svg', OUT)


PER_REQ_KB, RATE = 0.42, 100   # measured 2026-12-25: 2.52 MB in 60 s


def soak():
    s = Svg(720, 230, f'Live heap during a soak at {RATE} requests a second')
    x0, w, y0, h = 70, 600, 190, 150
    mb = lambda t: 30 + t * RATE * PER_REQ_KB / 1000
    pts = [f'{x0 + w * t / 60:.1f},{y0 - h * (mb(t) - 28) / 8:.1f}' for t in range(0, 61, 5)]
    s.path('M' + ' L'.join(pts), RED, 2.2)
    s.rect(x0, y0 - h, w * 10 / 60, h, '#f3f4f6', 'none', 1, 0.6)
    s.text(x0 + w * 5 / 60, y0 - h + 16, 'a 10 s test', 11, color=MUTED)
    s.line(x0, y0, x0 + w, y0, INK, 1)
    s.text(x0 + w / 2, y0 + 18, 'seconds', 11, color=MUTED)
    s.text(x0 + w - 4, y0 - h * (mb(60) - 28) / 8 - 10, f'+{(mb(60) - 30):.1f} MB in 60 s ≈ {(mb(3600) - 30):.0f} MB an hour',
           11.5, anchor='end', color=RED)
    s.save('bt-soak.svg', OUT)


# ---------------------------------------------------------------- Breaking It (labs 07-11)

def signup_race():
    two_ways('signup-race', '10 signups for ada@mamaput.example at the same moment',
             ('check, then insert', RED, ['all 10: SELECT … → none found', 'all 10 wait a moment', 'all 10: INSERT → 10 accounts']),
             ('INSERT … ON CONFLICT on lower(email)', GREEN, ['all 10 INSERT at once', 'the unique index lets one in', '1 account, 9 "already registered"']))


def reset_links():
    graph('reset-links', 'Five reset requests in one minute, then later', '''
      r [label="5 requests\\n12:00", fillcolor="#f3f4f6"];
      l1 [label="link 1\\ncancelled by link 2", fillcolor="#fee2e2"]; l2 [label="link 2\\ncancelled by link 3", fillcolor="#fee2e2"];
      l3 [label="link 3\\nexpired at 12:30", fillcolor="#fef3c7"]; no [label="requests 4 and 5\\nrefused: 3 an hour", fillcolor="#f3f4f6"];
      f [label="new link at 13:05\\nworks once at 13:06", fillcolor="#d1fae5"];
      r -> l1 -> l2 -> l3; r -> no; l3 -> f [style=dashed];''')


def logout():
    two_ways('logout', 'A copy of the cookie, used after logout',
             ('signed token', RED, ['logout: the browser forgets it', 'the server has nothing to delete', 'the copy works until it expires']),
             ('stored session', GREEN, ['logout: DELETE the session row', 'the id now matches nothing', 'the copy gets 401 at once']))


INPUTS = [('empty form', 500, 400), ('only spaces', 201, 400), ('rating "five"', 201, 400), ('1 MB of text', 201, 413),
          ('3,000 characters', 201, 400), ('javascript: link', 201, 400), ('HTML as photo.jpg', 201, 415), ('real PNG', 201, 201),
          ('20 MB photo', 201, 413), ('/dishes/abc', 500, 404), ("new customer's orders", 404, 200)]


def input_table():
    s = Svg(560, 70 + 26 * len(INPUTS), 'Eleven strange inputs: status from each version')
    s.text(230, 30, 'input', 12, weight='bold', anchor='end')
    s.text(320, 30, 'trusting', 12, weight='bold')
    s.text(440, 30, 'careful', 12, weight='bold')
    for i, (name, bad, good) in enumerate(INPUTS):
        y = 44 + i * 26
        s.text(230, y + 15, name, 11.5, anchor='end')
        badfill = FILL['bad'] if bad == 500 or (bad == 201 and good != 201) or bad == 404 else FILL['ok']
        s.rect(280, y, 80, 20, badfill, INK, 0.5)
        s.text(320, y + 14, str(bad), 11)
        s.rect(400, y, 80, 20, FILL['ok'], INK, 0.5)
        s.text(440, y + 14, str(good), 11)
    s.save('bt-input-table.svg', OUT)


def double_tap():
    two_ways('double-tap', 'Two taps on Pay at the same moment',
             ('no key', RED, ['both read: order unpaid', 'both call the card provider', '2 charges']),
             ('the same Idempotency-Key', GREEN, ['first: INSERT key → claimed, charges', 'second: key taken → waits for it', '1 charge, both answer "paid"']))


def disconnect():
    two_ways('disconnect', 'The connection drops after the charge started',
             ('stop when the client leaves', RED, ['card charged', 'client gone → return', 'money taken, order unpaid']),
             ('finish what was started', GREEN, ['card charged', 'payment and order recorded', 'retry with the key: "paid"']))


def error_id():
    two_ways('error-id', 'An unexpected error, answered two ways',
             ('careless', RED, ['500 { error: "relation payments_secret…', 'stack: at Pool.query (/app/…)', 'internals shown to anyone']),
             ('careful', GREEN, ['500 { error: "something went wrong",', '      error_id: "7f3a1c2e" }', 'log: 7f3a1c2e + message + stack']))


CUSTOMERS, ORDERS = 50, 200


def restore():
    two_ways('restore', 'Restoring two backups into fresh databases',
             ('pg_dump --table orders', RED, ['orders only', 'restore: orders refers to customers', 'fails: customers does not exist']),
             ('pg_dump (everything)', GREEN, ['every table', 'restore into a fresh database', f'{CUSTOMERS} / {ORDERS} / same total: matches']))


if __name__ == '__main__':
    fake_vs_real(); isolation(); timezone()
    open_closed(); stress(); spike(); soak()
    signup_race(); reset_links(); logout(); input_table(); double_tap(); disconnect(); error_id(); restore()
