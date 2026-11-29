"""Draw the pictures for backend section 03, API Engineering, as small SVG files.

    python3 scripts/diagrams/backend_api.py      # run from the vault root

Message sequences are drawn by hand with the Svg class; boxes-and-arrows pictures are
laid out by Graphviz (`dot`). Every number a lesson quotes is computed here first and
asserted, so a picture can never disagree with its lesson: the order's price in naira
and kobo, the Deprecation timestamp, the days between deprecation and sunset, and the
problem+json fields. If an assert fails, the lesson is wrong: fix the lesson, then the
number here.
Output: backend/images/ba-*.svg.
"""
import json
import os
import sys
from datetime import datetime, timezone

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from svgkit import INK, PIX, TRUE, ACCENT, FONT, Svg, save_dot  # noqa: E402
from backend_networking import FILL, GREY, MUTED, ORANGE, K, arrow, box, defs  # noqa: E402

OUT = os.path.join('backend', 'images')


def graph(name, title, body, rankdir='LR', extra=''):
    src = (f'digraph {{ bgcolor="white"; pad=0.25; rankdir={rankdir}; nodesep=0.35; ranksep=0.5; {extra}\n'
           f'node [fontname="{FONT}", fontsize=13, shape=box, style="rounded,filled", fillcolor="{FILL["svc"]}", '
           f'color="{INK}", penwidth=1.3, margin="0.15,0.07"];\n'
           f'edge [fontname="{FONT}", fontsize=11, color="{INK}", fontcolor="#374151", arrowsize=0.8];\n'
           f'{body}\n}}')
    save_dot(src, 'ba-' + name + '.svg', title, OUT)


def sequence(name, title, actors, messages, width=660):
    """A message-sequence picture. messages: (from, to, label, colour[, sublabel])."""
    gap = 66
    h = 90 + gap * len(messages) + 10
    s = Svg(width, h, title)
    mk = defs(s)
    xs = [90 + i * (width - 180) / (len(actors) - 1) for i in range(len(actors))]
    for x, a in zip(xs, actors):
        box(s, x - 70, 14, 140, 34, FILL['client'] if a == actors[0] else FILL['svc'], a)
        s.line(x, 48, x, h - 14, GREY, 1.2, dash='4,4')
    y = 82
    for m in messages:
        a, b, label, color = m[:4]
        sub = m[4] if len(m) > 4 else None
        x1, x2 = xs[actors.index(a)], xs[actors.index(b)]
        arrow(s, mk, x1, y, x2 + (-4 if x2 > x1 else 4), y + 14, color, 1.8)
        mid = (x1 + x2) / 2
        s.text(mid, y - 4, label, 12.5, color=INK, weight='bold')
        if sub:
            s.text(mid, y + 32, sub, 11, color=MUTED)
        y += gap
    s.save(f'ba-{name}.svg', OUT)


# ---------------------------------------------------------------- REST Resources 1

def resource_map():
    """The orders resource: two URLs, the methods each one answers, and what the rest get."""
    body = '\n'.join([
        f'c [label="/orders\\n(the collection)", {K("client")[1:-1]}];',
        f'i [label="/orders/7\\n(one item)", {K("client")[1:-1]}];',
        'g1 [label="GET: list every order\\n200"];',
        'p1 [label="POST: make a new order\\n201 + Location: /orders/8"];',
        'x1 [label="PUT, PATCH, DELETE\\n405 + Allow: GET, POST", fillcolor="#fee2e2"];',
        'g2 [label="GET: read order 7\\n200, or 404 if there is none"];',
        'p2 [label="PATCH: change its status\\n200"];',
        'x2 [label="POST, PUT, DELETE\\n405 + Allow: GET, PATCH", fillcolor="#fee2e2"];',
        'c -> g1; c -> p1; c -> x1; i -> g2; i -> p2; i -> x2;',
        '{rank=same; c; i} c -> i [style=invis];',
    ])
    graph('resource-map', 'The orders resource: the collection and one item, the methods each answers, and 405 with an Allow header for the rest', body)


def create_then_read():
    order = {'id': 1, 'dish': 'jollof', 'plates': 2, 'status': 'pending'}
    assert json.dumps(order, separators=(',', ':')) == '{"id":1,"dish":"jollof","plates":2,"status":"pending"}'
    sequence('create-then-read', 'Creating an order: POST to the collection, 201 with a Location header, then GET that location',
             ['phone app', 'Mama Put API'], [
                 ('phone app', 'Mama Put API', 'POST /orders', PIX, '{"dish":"jollof","plates":2}'),
                 ('Mama Put API', 'phone app', '201 Created', ACCENT, 'Location: /orders/1'),
                 ('phone app', 'Mama Put API', 'GET /orders/1', PIX),
                 ('Mama Put API', 'phone app', '200 OK', ACCENT, '{"id":1, ..., "status":"pending"}'),
             ])


def method_promises():
    """Which methods are safe (change nothing) and idempotent (twice = once)."""
    rows = [('GET', True, True), ('PUT', False, True), ('DELETE', False, True),
            ('PATCH', False, False), ('POST', False, False)]
    assert [m for m, safe, _ in rows if safe] == ['GET']
    assert [m for m, _, idem in rows if idem] == ['GET', 'PUT', 'DELETE']
    s = Svg(560, 70 + 42 * len(rows), 'Which HTTP methods are safe (change nothing) and idempotent (sending twice has the same effect as once)')
    s.text(200, 34, 'safe', 14, weight='bold')
    s.text(340, 34, 'idempotent', 14, weight='bold')
    for i, (m, safe, idem) in enumerate(rows):
        y = 50 + i * 42
        s.rect(40, y, 480, 34, '#f9fafb' if i % 2 else '#ffffff', stroke='#e5e7eb')
        s.text(90, y + 22, m, 14, weight='bold')
        for x, ok in ((200, safe), (340, idem)):
            s.text(x, y + 23, 'yes' if ok else 'no', 14, color=ACCENT if ok else TRUE, weight='bold')
    s.text(280, 50 + 42 * len(rows) + 14, 'PATCH can be made idempotent ("set status to paid"), but HTTP does not promise it', 11.5, color=MUTED)
    s.save('ba-method-promises.svg', OUT)


# ---------------------------------------------------------------- REST Resources 2

def problem_anatomy():
    p = {'type': 'https://mamaput.example/problems/invalid-order', 'title': 'The order is not valid',
         'status': 422, 'errors': [{'field': 'plates', 'message': 'must be a whole number from 1 to 20'}]}
    lines = [
        ('HTTP/1.1 422 Unprocessable Content', 'the status: the request was understood, but the order is wrong'),
        ('Content-Type: application/problem+json', 'tells the client "this is an error in the standard shape"'),
        ('', ''),
        ('{', ''),
        (f'  "type": "{p["type"]}",', 'which problem: a fixed URL your client code can switch on'),
        (f'  "title": "{p["title"]}",', 'a short summary for people, the same every time'),
        (f'  "status": {p["status"]},', 'the status again, for logs that lose the headers'),
        ('  "errors": [', 'an extension: every bad field, so the form marks them all'),
        (f'    {{ "field": "plates", "message": "{p["errors"][0]["message"]}" }}', ''),
        ('  ]', ''),
        ('}', ''),
    ]
    s = Svg(1040, 40 + 26 * len(lines) + 20, 'A problem+json error response, line by line: status, content type, type, title, status and the field errors')
    s.rect(14, 14, 620, 26 * len(lines) + 16, '#f9fafb', stroke='#d1d5db')
    for i, (code, note) in enumerate(lines):
        y = 38 + i * 26
        s.add(f'<text x="26" y="{y}" font-family="monospace" font-size="12.5" fill="{INK}" xml:space="preserve">'
              f'{code.replace("&", "&amp;").replace("<", "&lt;")}</text>')
        if note:
            s.line(640, y - 4, 656, y - 4, GREY, 1)
            s.text(662, y, note, 11.5, color=MUTED, anchor='start')
    s.save('ba-problem-anatomy.svg', OUT)


def which_status():
    """Questions the server asks about a bad request, in order, and the status each answer gives."""
    body = '\n'.join([
        'q1 [label="Is the body valid JSON?", fillcolor="#f3f4f6"];',
        'q2 [label="Are the fields right?\\n(dish named, plates 1 to 20)", fillcolor="#f3f4f6"];',
        'q3 [label="Does the order exist?", fillcolor="#f3f4f6"];',
        'q4 [label="Can it do that now?\\n(a cancelled order can\'t be paid)", fillcolor="#f3f4f6"];',
        'q5 [label="Did our own code work?", fillcolor="#f3f4f6"];',
        'ok [label="2xx", fillcolor="#d1fae5"];',
        's400 [label="400 bad-json", fillcolor="#fee2e2"];',
        's422 [label="422 invalid-order\\n+ every bad field", fillcolor="#fee2e2"];',
        's404 [label="404 not-found", fillcolor="#fee2e2"];',
        's409 [label="409 wrong-state", fillcolor="#fee2e2"];',
        's500 [label="500 internal\\n(details only in your logs)", fillcolor="#fef3c7"];',
        'q1 -> q2 [label="yes"]; q2 -> q3 [label="yes"]; q3 -> q4 [label="yes"]; q4 -> q5 [label="yes"]; q5 -> ok [label="yes"];',
        'q1 -> s400 [label="no"]; q2 -> s422 [label="no"]; q3 -> s404 [label="no"]; q4 -> s409 [label="no"]; q5 -> s500 [label="no"];',
        '{rank=same; q1; s400} {rank=same; q2; s422} {rank=same; q3; s404} {rank=same; q4; s409} {rank=same; q5; s500}',
    ])
    graph('which-status', 'Which error status: check the JSON (400), the fields (422), that it exists (404), that it can happen now (409); a bug is 500', body, rankdir='TB')


# ---------------------------------------------------------------- Versioning

def two_views():
    total_kobo = 450_000
    assert total_kobo / 100 == 4500
    body = '\n'.join([
        f'o [label="one order inside the backend\\n{{ id: 7, dish: jollof, plates: 2,\\ntotalKobo: 450000 }}", {K("db")[1:-1]}];',
        'v1 [label="toV1 → GET /v1/orders/7\\n{ id: 7, dish: \\"jollof\\", plates: 2,\\nprice: 4500 }", fillcolor="#fef3c7"];',
        'v2 [label="toV2 → GET /v2/orders/7\\n{ id: 7, items: [{ dish, plates }],\\ntotal: { amount: 450000, currency: \\"NGN\\" } }", fillcolor="#d1fae5"];',
        'o -> v1 [label="naira, one dish"]; o -> v2 [label="kobo, many dishes"];',
    ])
    graph('two-views', 'One order stored once, shown two ways: v1 as a naira price, v2 as kobo with a currency and a list of items', body)


def retirement_timeline():
    deprecated = datetime(2026, 12, 1, tzinfo=timezone.utc)
    sunset = datetime(2027, 6, 30, 23, 59, 59, tzinfo=timezone.utc)
    v2_live = datetime(2026, 10, 1, tzinfo=timezone.utc)
    assert int(deprecated.timestamp()) == 1796083200      # lesson: Deprecation: @1796083200
    days = (sunset.date() - deprecated.date()).days
    assert days == 211                                     # lesson: "about seven months"
    s = Svg(720, 190, 'Retiring v1: v2 goes live, v1 is marked deprecated on 1 December 2026, and its sunset is 30 June 2027')
    mk = defs(s)
    x0, x1 = 60, 680
    t0, t1 = datetime(2026, 9, 1, tzinfo=timezone.utc), datetime(2027, 8, 1, tzinfo=timezone.utc)
    X = lambda d: x0 + (x1 - x0) * (d - t0).total_seconds() / (t1 - t0).total_seconds()  # noqa: E731
    arrow(s, mk, x0, 100, x1, 100, INK, 1.6)
    s.rect(X(v2_live), 60, X(sunset) - X(v2_live), 22, '#fef3c7', stroke=ORANGE)
    s.text((X(v2_live) + X(deprecated)) / 2, 76, 'v1 as before', 11.5, color=INK)
    s.text((X(deprecated) + X(sunset)) / 2, 76, 'v1 still answers, with Deprecation and Sunset headers', 11.5, color=INK)
    s.rect(X(v2_live), 118, x1 - X(v2_live) - 6, 22, '#d1fae5', stroke=ACCENT)
    s.text((X(v2_live) + x1) / 2, 134, 'v2 answers', 11.5, color=INK)
    for d, label, c in ((v2_live, 'v2 live, 1 Oct', ACCENT), (deprecated, 'deprecated, 1 Dec', ORANGE),
                        (sunset, 'sunset, 30 Jun 2027', TRUE)):
        s.line(X(d), 44, X(d), 108, c, 2)
        s.text(X(d), 36, label, 12, color=c, weight='bold')
    s.text(360, 172, f'{days} days between deprecation and sunset: time to find every v1 caller and help them move', 12, color=MUTED)
    s.save('ba-retirement-timeline.svg', OUT)


# ---------------------------------------------------------------- Pagination

def order_row(s, x, y, ids, window=None, colors=None, size=40, label=None):
    """A row of order boxes, newest first, with an optional page window (start, length)."""
    colors = colors or {}
    if label:
        s.text(x - 12, y + size / 2 + 5, label, 12, anchor='end', weight='bold')
    for i, oid in enumerate(ids):
        bx = x + i * (size + 6)
        fill, stroke = colors.get(oid, ('#ffffff', INK))
        s.rect(bx, y, size, size, fill, stroke, 1.3)
        s.text(bx + size / 2, y + size / 2 + 5, str(oid), 13, weight='bold')
    if window:
        a, n = window
        s.rect(x + a * (size + 6) - 4, y - 5, n * (size + 6) + 2, size + 10, 'none', PIX, 2.5)


def offset_page(rows, offset, limit):
    return rows[offset:offset + limit]


def offset_drift():
    start = list(range(10, 0, -1))
    after_new = [11] + start
    after_paid = [o for o in start if o != 9]
    assert offset_page(start, 0, 3) == [10, 9, 8]
    assert offset_page(after_new, 3, 3) == [8, 7, 6]          # lesson: 8 shown twice
    assert offset_page(after_paid, 3, 3) == [6, 5, 4]         # lesson: 7 never shown
    s = Svg(760, 370, 'Offset pages drift: a new order 11 pushes 8 onto page 2 as well; order 9 being paid pulls 7 back onto page 1, so it is never shown')
    x0 = 190
    s.text(380, 22, 'page size 3, newest first; the blue frame is what the screen fetches', 12, color=MUTED)
    order_row(s, x0, 40, start, (0, 3), label='page 1, offset 0')
    s.text(x0, 104, '... then order 11 arrives, and the screen asks for page 2:', 11.5, anchor='start', color=MUTED)
    order_row(s, x0, 114, after_new, (3, 3), {11: ('#d1fae5', ACCENT), 8: ('#fef3c7', ORANGE)}, label='page 2, offset 3')
    s.text(x0 + 11 * 46 + 4, 139, '8 again', 12, ORANGE, 'start', 'bold')
    s.line(20, 180, 740, 180, '#e5e7eb', 1)
    order_row(s, x0, 200, start, (0, 3), label='page 1, offset 0')
    s.text(x0, 264, '... then order 9 is paid, and the screen asks for page 2:', 11.5, anchor='start', color=MUTED)
    order_row(s, x0, 274, after_paid, (3, 3), {7: ('#fee2e2', TRUE)}, label='page 2, offset 3')
    s.text(x0 + 9 * 46 + 4, 299, '7 never shown', 12, TRUE, 'start', 'bold')
    s.save('ba-offset-drift.svg', OUT)


def rows_read():
    size, pages = 20, [1, 100, 1000]
    offset = [p * size for p in pages]                        # it walks past (p - 1) * size rows, then reads size
    cursor = [size for _ in pages]
    assert offset == [20, 2000, 20000] and cursor == [20, 20, 20]
    labels, values = [], []
    for p, o, c in zip(pages, offset, cursor):
        labels += [f'page {p:,}, offset', f'page {p:,}, cursor']
        values += [o, c]
    h = 70 + 34 * len(values)
    s = Svg(680, h, 'Rows the database reads for one page of 20: offset reads every row it skips (20, 2,000, 20,000); a cursor reads 20 at any depth')
    vmax = max(values)
    x0, w = 170, 400
    for i, (lab, v) in enumerate(zip(labels, values)):
        y = 24 + i * 34
        s.text(x0 - 10, y + 17, lab, 12.5, anchor='end')
        s.rect(x0, y + 3, max(3, w * v / vmax), 20, ORANGE if 'offset' in lab else ACCENT)
        s.text(x0 + max(3, w * v / vmax) + 8, y + 18, f'{v:,} rows', 12, anchor='start', color=MUTED)
    s.text(340, h - 14, 'Same table of 100,000 orders, page size 20, an index on (created_at, id)', 12, color=MUTED)
    s.save('ba-rows-read.svg', OUT)


def cursor_holds():
    start = list(range(10, 0, -1))
    now = [11] + [o for o in start if o not in (9, 8)]
    page2 = [o for o in now if o < 8][:3]                      # everything after the cursor (480, 8)
    assert page2 == [7, 6, 5]
    s = Svg(760, 220, 'A cursor remembers the last order seen, not a position: after 11 arrives and 9 and 8 are paid, page 2 still starts at 7')
    mk = defs(s)
    x0 = 190
    order_row(s, x0, 30, start, (0, 3), label='page 1')
    s.text(x0 + 3 * 46 + 6, 92, 'cursor = after (480, 8)', 12, PIX, 'start', 'bold')
    arrow(s, mk, x0 + 3 * 46 - 3, 96, x0 + 3 * 46 - 3, 78, PIX, 1.8)
    order_row(s, x0, 120, now, None, {11: ('#d1fae5', ACCENT)}, label='later, page 2')
    i = now.index(7)
    s.rect(x0 + i * 46 - 4, 115, 3 * 46 + 2, 50, 'none', PIX, 2.5)
    s.text(x0 + (i + 1.5) * 46, 196, '7, 6, 5: nothing twice, nothing missed', 12, ACCENT, 'middle', 'bold')
    s.save('ba-cursor-holds.svg', OUT)


def cursor_anatomy():
    import base64
    raw = json.dumps({'createdAt': 480, 'id': 8}, separators=(',', ':'))
    enc = base64.urlsafe_b64encode(raw.encode()).decode().rstrip('=')
    assert enc == 'eyJjcmVhdGVkQXQiOjQ4MCwiaWQiOjh9'               # the lab checks the same string
    body = '\n'.join([
        f'o [label="last order on the page\\n{{ id: 8, createdAt: 480, dish: jollof }}", {K("db")[1:-1]}];',
        f'k [label="its sort key only\\n{raw.replace(chr(34), chr(92) + chr(34))}", fillcolor="#f3f4f6"];',
        f'c [label="base64url\\n{enc}", fillcolor="#fef3c7"];',
        'u [label="GET /v2/orders?limit=3&after=eyJj...", fillcolor="#d1fae5"];',
        'o -> k [label="keep (createdAt, id)"]; k -> c [label="encode"]; c -> u [label="client sends it back"];',
    ])
    graph('cursor-anatomy', 'Making a cursor: take the last order\'s sort key (createdAt and id), encode it as base64url, and the client sends it back as ?after=', body, rankdir='TB')


if __name__ == '__main__':
    resource_map(); create_then_read(); method_promises()
    problem_anatomy(); which_status()
    two_views(); retirement_timeline()
    offset_drift(); rows_read(); cursor_holds(); cursor_anatomy()
