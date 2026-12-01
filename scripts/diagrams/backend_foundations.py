"""Draw the pictures for backend section 01, Foundations, as small SVG files.

    python3 scripts/diagrams/backend_foundations.py      # run from the vault root

The lessons' labs haven't been run yet (they were split from two labs that were). Numbers the lessons work out are
asserted here from the same arithmetic as the labs; the timings in lessons 07 and 08 are the ones the earlier,
verified labs measured, and are marked as such in the lessons. Output: backend/images/bf-*.svg.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from svgkit import INK, FONT, TRUE as RED, ACCENT as GREEN, Svg, save_dot  # noqa: E402
from backend_networking import FILL, GREY, MUTED, ORANGE, arrow, box, defs  # noqa: E402

OUT = os.path.join('backend', 'images')
BLUE = '#3b82f6'


def graph(name, title, body, rankdir='LR', extra=''):
    src = (f'digraph {{ bgcolor="white"; pad=0.25; rankdir={rankdir}; nodesep=0.35; ranksep=0.45; {extra}\n'
           f'node [fontname="{FONT}", fontsize=13, shape=box, style="rounded,filled", fillcolor="{FILL["svc"]}", '
           f'color="{INK}", penwidth=1.3, margin="0.15,0.07"];\n'
           f'edge [fontname="{FONT}", fontsize=11, color="{INK}", fontcolor="#374151", arrowsize=0.8];\n'
           f'{body}\n}}')
    save_dot(src, 'bf-' + name + '.svg', title, OUT)


def two_ways(name, title, left, right):
    """Two side-by-side columns of steps: (heading, colour, [lines]). The last line of each is the outcome."""
    s = Svg(720, 60 + 34 * max(len(left[2]), len(right[2])) + 20, title)
    for x, (head, color, lines) in [(30, left), (380, right)]:
        s.text(x + 155, 30, head, 13, weight='bold', color=color)
        for i, line in enumerate(lines):
            last = i == len(lines) - 1
            s.rect(x, 44 + i * 34, 310, 26, (FILL['bad'] if color == RED else FILL['ok']) if last else '#f3f4f6', INK, 0.6)
            s.text(x + 10, 61 + i * 34, line, 11.5, anchor='start')
    s.save(f'bf-{name}.svg', OUT)


def seq(name, title, actors, messages, width=720, note=None):
    """A message-sequence picture. messages: (from, to, label, colour)."""
    gap = 50
    h = 80 + gap * len(messages) + (36 if note else 10)
    s = Svg(width, h, title)
    mk = defs(s)
    xs = [110 + i * (width - 220) / (len(actors) - 1) for i in range(len(actors))]
    for x, a in zip(xs, actors):
        box(s, x - 85, 12, 170, 32, FILL['client'] if a == actors[0] else FILL['svc'], a, size=12.5)
        s.line(x, 44, x, h - (40 if note else 12), GREY, 1.2, dash='4,4')
    y = 76
    for a, b, label, color in messages:
        x1, x2 = xs[actors.index(a)], xs[actors.index(b)]
        arrow(s, mk, x1, y, x2 + (-4 if x2 > x1 else 4), y, color, 1.8)
        s.text((x1 + x2) / 2, y - 7, label, 11.5, color=color)
        y += gap
    if note:
        s.text(width / 2, h - 14, note, 11.5, color=MUTED)
    s.save(f'bf-{name}.svg', OUT)


def bars(name, title, rows, xmax, unit, note, line=None):
    """Horizontal bars: (label, value, colour, end label). `line` = (value, label) draws a limit across them."""
    s = Svg(720, 60 + 44 * len(rows) + 40, title)
    x0, w = 230, 420
    X = lambda v: x0 + w * v / xmax  # noqa: E731
    for i, (label, v, color, end) in enumerate(rows):
        y = 30 + i * 44
        s.text(x0 - 10, y + 18, label, 12.5, anchor='end')
        s.rect(x0, y + 4, max(3, X(v) - x0), 24, color, INK, 0.5, opacity=0.85)
        if X(v) < 560:
            s.text(X(v) + 6, y + 21, end, 11.5, anchor='start')
        else:   # a long bar carries its label inside, in white
            s.text(X(v) - 8, y + 21, end, 11.5, anchor='end', color='#ffffff', weight='bold')
    if line:
        v, label = line
        s.line(X(v), 22, X(v), 40 + 44 * len(rows), RED, 1.6, dash='5,4')
        s.text(X(v), 56 + 44 * len(rows), label, 11.5, color=RED)
    s.text(360, 80 + 44 * len(rows), note, 11.5, color=MUTED)
    s.save(f'bf-{name}.svg', OUT)


# ---------------------------------------------------------------- 01 What a backend is

MENU = {'jollof': 1500, 'egusi': 2000, 'puff-puff': 300}


def kitchen():
    graph('kitchen', 'The Mama Put app and its backend', f'''
      app [label="Mama Put app\\n(the dining room)", fillcolor="{FILL['client']}"];
      be [label="backend (the kitchen)\\n1. remember: orders, menu, payments\\n2. enforce rules: no plates < 1\\n3. decide who may: Ada's orders are Ada's\\n4. talk to others: pay, email, SMS"];
      db [label="database", fillcolor="{FILL['db']}"]; pay [label="payment provider", fillcolor="{FILL['cache']}"];
      mail [label="email / SMS", fillcolor="{FILL['cache']}"];
      app -> be [label="requests"]; be -> app [label="answers"]; be -> db; be -> pay; be -> mail;''')


def never_trust():
    assert 2 * MENU['jollof'] == 3000
    two_ways('never-trust', 'Someone sends 2 plates of jollof with total: 1',
             ('server trusts the total', RED, ['request: 2 × jollof, total ₦1', 'reads body.total', 'charges ₦1']),
             ('server works it out', GREEN, ['request: 2 × jollof, total ₦1', 'ignores total; menu says ₦1,500', 'charges 2 × ₦1,500 = ₦3,000']))


def shapes():
    graph('shapes', 'Four places the line between frontend and backend can sit', f'''
      subgraph cluster_a {{ label="server-rendered"; fontname="{FONT}"; b1 [label="browser", fillcolor="{FILL['client']}"]; s1 [label="server"]; s1 -> b1 [label="HTML"]; }}
      subgraph cluster_b {{ label="API + single-page app"; fontname="{FONT}"; b2 [label="browser app", fillcolor="{FILL['client']}"]; s2 [label="API"]; s2 -> b2 [label="JSON"]; }}
      subgraph cluster_c {{ label="backend for frontend"; fontname="{FONT}"; m [label="phone app", fillcolor="{FILL['client']}"]; w [label="web app", fillcolor="{FILL['client']}"];
        bm [label="phone BFF"]; bw [label="web BFF"]; core [label="shared services", fillcolor="{FILL['db']}"]; bm -> m; bw -> w; core -> bm; core -> bw; }}
      subgraph cluster_d {{ label="serverless"; fontname="{FONT}"; b4 [label="app", fillcolor="{FILL['client']}"]; f [label="function × as many\\nas there are requests", fillcolor="{FILL['cache']}"]; f -> b4; }}''',
          rankdir='TB')


# ---------------------------------------------------------------- 02 HTTP servers

def request_path():
    graph('request-path', 'What a web server does with one request', f'''
      a [label="bytes arrive on\\na TCP connection", fillcolor="{FILL['client']}"]; b [label="parse: method, path,\\nheaders, body"];
      c [label="middleware, in order\\n(log, auth, …)"]; d [label="router: method + path\\n→ a handler"];
      e [label="handler: the work", fillcolor="{FILL['db']}"]; f [label="response written\\nback as bytes", fillcolor="{FILL['client']}"];
      a -> b -> c -> d -> e -> f;''')


def three_inputs():
    s = Svg(720, 210, 'Three places a handler reads input from')
    pieces = [('GET', 'method', '#f3f4f6'), ('/orders/', 'fixed path', '#f3f4f6'), ('7', 'path parameter: id', FILL['svc']),
              ('?status=paid', 'query string', FILL['cache'])]
    x = 40
    for text, label, fill in pieces:
        w = max(80, 13 * len(text))
        s.rect(x, 40, w - 4, 36, fill, INK, 0.8)
        s.text(x + (w - 4) / 2, 63, text, 14)
        s.text(x + (w - 4) / 2, 96, label, 11.5, color=MUTED)
        x += w
    s.rect(40, 120, 640, 40, FILL['db'], INK, 0.8)
    s.text(60, 145, 'body: {"dish": "jollof", "plates": 3}   (sent with POST, not with GET)', 13, anchor='start')
    s.text(360, 190, 'req.params.id = "7" · req.query.get("status") = "paid" · req.body.plates = 3', 12, color=MUTED)
    s.save('bf-three-inputs.svg', OUT)


def not_found_or_not_allowed():
    graph('404-405', 'A path nobody serves, or a method nobody serves there', f'''
      r [label="DELETE /orders", fillcolor="{FILL['client']}"]; p [label="any route with\\nthis path?"]; m [label="one with\\nthis method?"];
      n404 [label="404 Not Found", fillcolor="{FILL['bad']}"]; n405 [label="405 Method Not Allowed\\nAllow: GET, POST", fillcolor="{FILL['bad']}"];
      h [label="run the handler", fillcolor="{FILL['ok']}"];
      r -> p; p -> n404 [label="no"]; p -> m [label="yes"]; m -> n405 [label="no"]; m -> h [label="yes"];''')


def middleware_order():
    two_ways('middleware-order', 'The same two middleware, in two orders',
             ('logger, then auth', RED, ['logger: customer is …', 'auth: customer = ada', 'log says customer=undefined']),
             ('auth, then logger', GREEN, ['auth: customer = ada', 'logger: customer is …', 'log says customer=ada']))


# ---------------------------------------------------------------- 03 Request lifecycle 1

STAGES = ['1. accept and parse', '2. global middleware', '3. routing', '4. authentication, then authorisation',
          '5. validation', '6. HANDLER', '7. serialisation', '8. error mapping', '9. response middleware']


def nine_stages():
    s = Svg(720, 60 + 40 * len(STAGES) + 20, 'The nine stages, a funnel of decreasing distrust')
    for i, st in enumerate(STAGES):
        w = 600 - 30 * min(i, 5) if i <= 5 else 600 - 30 * 5
        x = 360 - w / 2
        fill = FILL['db'] if i == 5 else (FILL['client'] if i < 5 else FILL['svc'])
        s.rect(x, 30 + i * 40, w, 32, fill, INK, 0.8)
        s.text(360, 51 + i * 40, st, 13, weight='bold' if i == 5 else 'normal')
    s.text(40, 46, 'trust nothing', 11.5, color=RED, anchor='start')
    s.text(40, 46 + 5 * 40, 'typed, trusted', 11.5, color=GREEN, anchor='start')
    s.text(360, 60 + 40 * len(STAGES), 'stages 1–5 each remove one doubt; 7–9 shape what leaves', 11.5, color=MUTED)
    s.save('bf-nine-stages.svg', OUT)


def onion(name, title, layers, inner, trace, note, color=BLUE):
    """Nested boxes, outermost first, and the trace written beside them."""
    s = Svg(720, 300, title)
    for i, lay in enumerate(layers):
        s.rect(30 + i * 34, 30 + i * 34, 380 - i * 68, 230 - i * 68, '#f9fafb' if i % 2 else '#eef2ff', INK, 1)
        s.text(40 + i * 34, 48 + i * 34, lay, 12.5, anchor='start', weight='bold')
    k = len(layers)
    s.rect(30 + k * 34, 30 + k * 34, 380 - k * 68, 230 - k * 68, FILL['db'] if color != RED else FILL['bad'], INK, 1)
    s.text(220, 30 + k * 34 + (230 - k * 68) / 2 + 5, inner, 13, weight='bold')
    s.text(440, 40, 'the trace, in order', 12.5, weight='bold', anchor='start')
    for i, t in enumerate(trace):
        s.text(440, 66 + i * 24, f'{i + 1}. {t}', 12.5, anchor='start', color=RED if 'skipped' in t else INK)
    s.text(360, 288, note, 11.5, color=MUTED)
    s.save(f'bf-{name}.svg', OUT)


def onions():
    trace = ['timing in', 'auth in', 'handler', 'auth out', 'timing out']
    assert trace[0] == 'timing in' and trace[-1] == 'timing out'   # the first in is the last out
    onion('onion', 'Middleware is an onion: in through every layer, out in reverse', ['timing', 'auth'], 'handler', trace,
          'code before await next() runs on the way in; code after it, on the way out')
    onion('onion-throw', 'The handler throws: what still runs', ['catcher', 'timing (finally)', 'auth'], 'throws "boom"',
          ['auth in', 'boom thrown', 'auth out: skipped (no finally)', 'timing out (finally)', 'caught: boom'],
          'the error unwinds outward; only finally and catch blocks run on the way', color=RED)


# ---------------------------------------------------------------- 04 Request lifecycle 2

def parse():
    graph('parse', 'Parse, don\'t validate: one typed value out, or every problem at once', f'''
      raw [label="untrusted JSON\\n{{dish: \\"jollof\\", plates: \\"2\\", status: \\"paid\\"}}", fillcolor="{FILL['client']}"];
      p [label="parseCreateOrder"];
      ok [label="CreateOrder\\n{{dish: string, plates: Plates}}", fillcolor="{FILL['ok']}"];
      bad [label="422: unknown field: status;\\nplates must be a whole number", fillcolor="{FILL['bad']}"];
      h [label="placeOrder(input: CreateOrder)\\ntrusts its input", fillcolor="{FILL['db']}"];
      raw -> p; p -> ok [label="all good"]; p -> bad [label="anything wrong"]; ok -> h;''')


def idor():
    two_ways('idor', 'Ada (c7) asks for GET /orders/o2, which is Bola\'s',
             ('findById(o2)', RED, ['logged in? yes, Ada', 'order o2 exists? yes', '200: Bola\'s egusi, fraud score 0.81']),
             ('findOwned(o2, c7)', GREEN, ['logged in? yes, Ada', 'o2 and customer c7? no row', '404, same as /orders/o99']))


def dto():
    two_ways('dto', 'What GET /me sends',
             ('return user', RED, ['id: c7', 'name: Ada · email: ada@example.test', 'passwordHash: $scrypt$16384$… leaks']),
             ('return toUserResponse(user)', GREEN, ['id: c7', 'name: Ada · email: ada@example.test', 'nothing else: the list decides']))


ERRORS = [('ValidationError', 422), ('BadRequestError', 400), ('UnauthorizedError', 401), ('NotFoundError', 404),
          ('MethodNotAllowedError', 405), ('OutOfStockError', 409), ('PayloadTooLargeError', 413),
          ('TooManyRequestsError', 429), ('anything else', 500)]


def error_table():
    nodes = '\n'.join(f'e{i} [label="{e}", fillcolor="{FILL["client"]}"]; s{i} [label="{c}", fillcolor="{FILL["bad"] if c == 500 else FILL["svc"]}"]; '
                      f'e{i} -> t; t -> s{i};' for i, (e, c) in enumerate(ERRORS))
    graph('error-table', 'One function turns every error into a status code', f'''
      t [label="toHttp(err, requestId)", fillcolor="{FILL['cache']}"]; {nodes}''', extra='ranksep=0.9;')


# ---------------------------------------------------------------- 05 Request lifecycle 3

ORDER = ['requestId', 'metrics', 'errors', 'cors', 'rateLimit', 'authenticate', 'router']


def right_order():
    s = Svg(720, 130, 'The right order for Mama Put\'s middleware')
    mk = defs(s)
    w = 92
    for i, name in enumerate(ORDER):
        x = 14 + i * (w + 8)
        box(s, x, 30, w, 40, FILL['db'] if name == 'router' else FILL['svc'], name, size=11.5)
        if i:
            arrow(s, mk, x - 8, 50, x - 1, 50)
    s.text(360, 98, 'id before anything can fail · metrics see the final status · cheap limit before costly auth', 11.5, color=MUTED)
    s.text(360, 116, 'CORS answers preflights before auth asks for a token', 11.5, color=MUTED)
    s.save('bf-right-order.svg', OUT)


def guesses(limit, n, limit_first):
    """The statuses and token checks for n wrong guesses with a rate limit of `limit`."""
    if limit_first:
        return [401] * limit + [429] * (n - limit), limit
    return [401] * n, n   # a failed guess throws before it reaches the limit, so nothing is ever counted


def rate_before_auth():
    right, rc = guesses(5, 8, True)
    wrong, wc = guesses(5, 8, False)
    assert right == [401] * 5 + [429] * 3 and rc == 5 and wc == 8
    s = Svg(720, 190, 'Eight wrong tokens, a limit of 5 a second')
    for row, (label, sts, checks) in enumerate([('rate limit, then auth', right, rc), ('auth, then rate limit', wrong, wc)]):
        y = 40 + row * 64
        s.text(165, y + 22, label, 12.5, anchor='end')
        for i, st in enumerate(sts):
            s.rect(178 + i * 48, y, 42, 34, FILL['cache'] if st == 429 else FILL['bad'], INK, 0.6)
            s.text(199 + i * 48, y + 22, str(st), 12.5)
        s.text(574, y + 22, f'{checks} token checks', 12.5, anchor='start', color=GREEN if checks == 5 else RED, weight='bold')
    s.text(360, 175, '429 is a counter going up; 401 is a costly check. With auth first, the guesser is never slowed.', 11.5, color=MUTED)
    s.save('bf-rate-before-auth.svg', OUT)


def cors_preflight():
    seq('cors-preflight', 'Auth in front of CORS: the browser\'s preflight is refused', ['browser', 'Mama Put API'], [
        ('browser', 'Mama Put API', 'OPTIONS /orders (no token: preflights never carry one)', INK),
        ('Mama Put API', 'browser', '401 from auth, no CORS headers', RED),
    ], note='the browser never sends the POST; curl sends no preflight, so from curl everything works')


def cardinality():
    s = Svg(720, 230, 'Twenty order ids: keyed by raw path, or by route template')
    s.text(180, 28, 'raw path: 20 series', 13, weight='bold', color=RED)
    for i in range(20):
        r, c = divmod(i, 4)
        s.rect(40 + c * 72, 42 + r * 30, 66, 24, FILL['bad'], INK, 0.5)
        s.text(73 + c * 72, 58 + r * 30, f'/orders/o{i + 1}', 9.5)
    s.text(540, 28, 'route template: 2 series', 13, weight='bold', color=GREEN)
    s.rect(420, 60, 240, 34, FILL['ok'], INK, 0.8)
    s.text(540, 82, 'GET /orders/:id 200 → 1', 12.5)
    s.rect(420, 110, 240, 34, FILL['ok'], INK, 0.8)
    s.text(540, 132, 'GET /orders/:id 404 → 19', 12.5)
    s.text(360, 215, 'every new id adds a series to the left side, forever; the right side stays at 2', 11.5, color=MUTED)
    s.save('bf-cardinality.svg', OUT)


# ---------------------------------------------------------------- 06 Runtime 1: the three models

def three_models():
    s = Svg(720, 400, 'Three ways to serve three requests that each wait on the database')
    x0, unit = 200, 4.2   # px per ms
    def seg(y, a, b, color, label=''):
        s.rect(x0 + a * unit, y, max(2, (b - a) * unit), 20, color, INK, 0.4)
        if label:
            s.text(x0 + (a + b) / 2 * unit, y + 14, label, 10)
    s.text(20, 30, 'thread per request', 13, anchor='start', weight='bold')
    for i in range(3):   # each thread: 5 ms of work, 80 ms parked waiting, 5 ms of work
        y = 40 + i * 26
        s.text(x0 - 8, y + 14, f'thread {i + 1}', 11.5, anchor='end')
        seg(y, i * 2, i * 2 + 5, BLUE); seg(y, i * 2 + 5, i * 2 + 85, '#e5e7eb', 'parked, holding its thread'); seg(y, i * 2 + 85, i * 2 + 90, BLUE)
    s.text(20, 145, 'event loop', 13, anchor='start', weight='bold')
    y = 155
    s.text(x0 - 8, y + 14, 'the one thread', 11.5, anchor='end')
    for i in range(3):
        seg(y, i * 5, i * 5 + 5, BLUE, f'r{i + 1}')
        seg(y, 85 + i * 5, 90 + i * 5, BLUE, f'r{i + 1}')
    s.text(x0 + 47 * unit, y + 14, 'free: waits cost nothing', 10.5, color=MUTED)
    s.text(20, 215, 'green threads', 13, anchor='start', weight='bold')
    for i in range(2):
        y = 225 + i * 26
        s.text(x0 - 8, y + 14, f'OS thread {i + 1}', 11.5, anchor='end')
    seg(225, 0, 5, BLUE, 't1'); seg(225, 5, 10, BLUE, 't3'); seg(251, 0, 5, BLUE, 't2')
    seg(225, 85, 90, BLUE, 't1'); seg(251, 87, 92, BLUE, 't2'); seg(225, 90, 95, BLUE, 't3')
    s.text(x0 + 47 * unit, 244, 'tasks parked by the runtime', 10.5, color=MUTED)
    s.rect(200, 320, 20, 14, BLUE, INK, 0.4); s.text(226, 332, 'running code', 11, anchor='start')
    s.rect(330, 320, 20, 14, '#e5e7eb', INK, 0.4); s.text(356, 332, 'waiting for the database (80 ms)', 11, anchor='start')
    s.text(360, 370, 'the threads model pays a whole thread per wait; the other two pay almost nothing', 11.5, color=MUTED)
    s.save('bf-three-models.svg', OUT)


def in_progress(rate, secs):
    return rate * secs


def throughput(threads, secs):
    return threads / secs


def littles_law():
    rows = [(150, 0.1, 'normal: 100 ms'), (150, 2, 'database slow: 2 s'), (150, 0.5, 'with a 500 ms timeout')]
    busy = [in_progress(r, t) for r, t, _ in rows]
    assert [round(b) for b in busy] == [15, 300, 75]
    bars('littles-law', 'Threads busy at 150 requests a second, by Little\'s law',
         [(label, b, RED if b > 200 else BLUE, f'{round(b)} threads') for (_, _, label), b in zip(rows, busy)],
         320, '', 'each request in progress holds a thread: busy threads = arrival rate × time each', line=(200, 'pool of 200'))


def queue_growth():
    assert throughput(200, 2) == 100
    grow = 150 - throughput(200, 2)
    waiting = [grow * s for s in range(1, 11)]
    assert grow == 50 and waiting[-1] == 500
    s = Svg(720, 260, 'The line for a thread, a second at a time, with the database at 2 s')
    x0, y0, h = 80, 210, 160
    for i, wv in enumerate(waiting):
        bh = h * wv / 500
        s.rect(x0 + i * 58, y0 - bh, 44, bh, RED, INK, 0.4, opacity=0.8)
        s.text(x0 + i * 58 + 22, y0 - bh - 6, f'{int(wv)}', 11)
        s.text(x0 + i * 58 + 22, y0 + 16, f'{i + 1} s', 11, color=MUTED)
    s.line(x0 - 6, y0, x0 + 10 * 58, y0, INK, 1)
    s.text(360, 248, '150 arrive a second, 200 threads finish 100 a second: 50 more wait every second', 11.5, color=MUTED)
    s.save('bf-queue-growth.svg', OUT)


# ---------------------------------------------------------------- 07 Runtime 2: the event loop, measured

def blocked_loop():
    s = Svg(720, 250, 'Ten fast requests arrive 20 ms into 300 ms of work (measured in the earlier lab)')
    x0, unit = 40, 1.35
    def bar(y, a, b, color, label):
        s.rect(x0 + a * unit, y, max(3, (b - a) * unit), 24, color, INK, 0.5, opacity=0.85)
        s.text(x0 + b * unit + 6, y + 17, label, 11.5, anchor='start')
    s.text(40, 34, 'work on the loop', 13, anchor='start', weight='bold')
    bar(44, 0, 300, ORANGE, '/work: 300 ms of CPU')
    bar(74, 20, 320, FILL['bad'], 'each /fast: about 300 ms')
    s.text(40, 134, 'work in a worker thread', 13, anchor='start', weight='bold')
    bar(144, 0, 300, FILL['cache'], '/work, off the loop')
    bar(174, 20, 28, FILL['ok'], 'each /fast: about 8 ms')
    for t in (0, 100, 200, 300):
        s.line(x0 + t * unit, 36, x0 + t * unit, 205, GREY, 0.6, dash='3,3')
        s.text(x0 + t * unit, 222, f'{t} ms', 11, color=MUTED)
    s.text(360, 244, 'the fast requests had no work to do; on the loop they waited for someone else\'s', 11.5, color=MUTED)
    s.save('bf-blocked-loop.svg', OUT)


def percentile(xs, q):
    """Nearest-rank percentile: the smallest value with at least q of the values at or below it."""
    xs = sorted(xs)
    return xs[max(0, math.ceil(q * len(xs)) - 1)]


def p99_signature():
    """1,000 requests a minute (one every 60 ms). Every 100th is the report: 300 ms of CPU on the loop. Every other
    request needs 2 ms. One thread: each starts when it arrives or when the loop is free, whichever is later."""
    free, lat = 0, []
    for i in range(1000):
        t = i * 60
        work = 300 if i % 100 == 99 else 2
        start = max(t, free)
        free = start + work
        if work == 2:
            lat.append(free - t)
    p50, p95, p99 = percentile(lat, 0.5), percentile(lat, 0.95), percentile(lat, 0.99)
    mean = sum(lat) / len(lat)
    delayed = sum(1 for x in lat if x > 2)
    worst = max(lat)
    assert (p50, p95, p99, worst, delayed, round(mean)) == (2, 2, 184, 242, 45, 8), (p50, p95, p99, worst, delayed, mean)
    bars('p99-signature', 'Latency of the 990 ordinary requests, with the report on the loop',
         [('p50 (median)', p50, BLUE, f'{p50} ms'), ('p95', p95, BLUE, f'{p95} ms'), ('mean', mean, BLUE, f'{mean:.0f} ms'),
          ('p99', p99, RED, f'{p99} ms'), ('slowest', worst, RED, f'{worst} ms')], 300, '',
         f'{delayed} of 990 arrive while the loop is busy: the median doesn\'t move, the p99 jumps')


def lag_probe():
    s = Svg(720, 200, 'A timer asked for every 10 ms, and when it really fired')
    x0, unit = 40, 2.0
    due = list(range(0, 320, 10))
    fired = []
    for d in due:
        fired.append(d if not (40 < d <= 290) else None)
    s.line(x0, 90, x0 + 310 * unit, 90, INK, 1)
    for d in due:
        s.line(x0 + d * unit, 84, x0 + d * unit, 96, GREY, 1)
    s.rect(x0 + 40 * unit, 110, 250 * unit, 22, ORANGE, INK, 0.5, opacity=0.8)
    s.text(x0 + 165 * unit, 125, 'busyWait(250): the loop runs nothing else', 11.5)
    for d, f in zip(due, fired):
        if f is not None:
            s.circle(x0 + f * unit, 70, 4, GREEN)
    s.circle(x0 + 290 * unit, 70, 5, RED)
    s.text(x0 + 290 * unit, 56, 'due at 50 ms, fired at 290 ms: 240 ms late', 11.5, color=RED, anchor='end')
    s.text(x0, 40, 'ticks due', 11, anchor='start', color=MUTED)
    s.text(360, 170, 'event-loop delay is how late the timer fires: about how long the loop was blocked', 11.5, color=MUTED)
    s.save('bf-lag-probe.svg', OUT)


# ---------------------------------------------------------------- 08 Runtime 3: Node's hidden queues

ONE_THREAD = [75, 151, 236, 345]     # measured by the earlier, verified lab
FOUR_THREADS = [72, 74, 74, 124]


def libuv_pool():
    assert ONE_THREAD[-1] / ONE_THREAD[0] >= 2.5 > FOUR_THREADS[-1] / FOUR_THREADS[0]
    s = Svg(720, 250, 'Four pbkdf2 hashes started at once (one run of the earlier lab)')
    x0, unit = 200, 1.25
    for row, (label, times) in enumerate([('UV_THREADPOOL_SIZE=1', ONE_THREAD), ('default: 4 threads', FOUR_THREADS)]):
        y0 = 36 + row * 100
        s.text(x0 - 10, y0 + 40, label, 12.5, anchor='end')
        prev = 0
        for i, t in enumerate(times):
            start = prev if row == 0 else 0
            s.rect(x0 + start * unit, y0 + i * 20, (t - start) * unit, 16, BLUE if row else ORANGE, INK, 0.4, opacity=0.85)
            s.text(x0 + t * unit + 6, y0 + i * 20 + 12, f'{t} ms', 10.5, anchor='start')
            prev = t
    s.text(360, 238, 'one thread: a queue, each hash waiting for the one before; four: roughly together', 11.5, color=MUTED)
    s.save('bf-libuv-pool.svg', OUT)


def loop_phases():
    graph('loop-phases', 'One turn of Node\'s event loop', f'''
      t [label="timers that are due"]; io [label="I/O callbacks for\\nready sockets"]; im [label="setImmediate\\ncallbacks"];
      mq [label="after EVERY callback:\\nrun all microtasks\\n(promise continuations, await)", fillcolor="{FILL['cache']}"];
      t -> io -> im; im -> t [label="round again"]; io -> mq [style=dashed, arrowhead=none]; t -> mq [style=dashed, arrowhead=none];
      im -> mq [style=dashed, arrowhead=none];''')


def microtasks():
    two_ways('microtasks', 'A 0 ms timer, then a million steps that each await',
             ('await null every step', RED, ['each step resumes as a microtask', 'the queue never empties', 'timer fires after 1,000,000 steps']),
             ('setImmediate every 1,000', GREEN, ['the loop goes round its phases', 'the timer gets its turn', 'timer fires within the first 100,000']))


# ---------------------------------------------------------------- 09 Runtime 4: the limits in charge

def fanout():
    bars('fanout', '1,000 calls to one downstream service, 20 ms each',
         [('Promise.all', 1000, RED, '1,000 in flight at once'), ('mapLimit(…, 10)', 10, GREEN, '10 in flight; 100 take 200 ms')],
         1100, '', 'a limit is slower on purpose: it is the difference between a batch job and a flood')


def pool_waits():
    waits = [20 * (i // 10) for i in range(100)]   # 100 requests, 10 connections, 20 ms each: rounds of ten
    assert waits.count(0) == 10 and max(waits) == 180 and sum(waits) / len(waits) == 90
    s = Svg(720, 250, '100 requests, a pool of 10, a 20 ms query each: the wait for a connection')
    x0, y0, h = 60, 200, 150
    for i, w in enumerate(waits):
        bh = h * w / 180
        s.rect(x0 + i * 6, y0 - bh, 5, max(1, bh), ORANGE, 'none')
    s.line(x0, y0 - h * 90 / 180, x0 + 600, y0 - h * 90 / 180, RED, 1.4, dash='5,4')
    s.text(x0 + 604, y0 - h * 90 / 180 + 4, 'average 90 ms', 11, anchor='start', color=RED)
    s.line(x0, y0, x0 + 600, y0, INK, 1)
    s.text(x0, y0 + 16, 'first request', 11, anchor='start', color=MUTED)
    s.text(x0 + 600, y0 + 16, 'hundredth: 180 ms', 11, anchor='end', color=MUTED)
    s.text(360, 238, 'the query takes 20 ms; the wait before it, 0 to 180 ms, shows on no dashboard unless measured', 11.5, color=MUTED)
    s.save('bf-pool-waits.svg', OUT)


def frameworks():
    graph('frameworks', 'Read a framework\'s API, and you can tell its model', f'''
      subgraph cluster_a {{ label="every handler returns a promise or future"; fontname="{FONT}";
        a1 [label="Express · NestJS · Fastify"]; a2 [label="FastAPI async def · axum"]; }}
      subgraph cluster_b {{ label="handlers block, and that's fine"; fontname="{FONT}";
        b1 [label="Spring MVC · Django · Rails", fillcolor="{FILL['db']}"]; b2 [label="Go net/http", fillcolor="{FILL['db']}"]; }}
      subgraph cluster_c {{ label="a second, reactive version added later"; fontname="{FONT}";
        c1 [label="Spring WebFlux", fillcolor="{FILL['cache']}"]; }}
      a1 -> a2 [style=invis]; b1 -> b2 [style=invis];''', rankdir='TB')


if __name__ == '__main__':
    kitchen(); never_trust(); shapes()
    request_path(); three_inputs(); not_found_or_not_allowed(); middleware_order()
    nine_stages(); onions()
    parse(); idor(); dto(); error_table()
    right_order(); rate_before_auth(); cors_preflight(); cardinality()
    three_models(); littles_law(); queue_growth()
    blocked_loop(); p99_signature(); lag_probe()
    libuv_pool(); loop_phases(); microtasks()
    fanout(); pool_waits(); frameworks()
