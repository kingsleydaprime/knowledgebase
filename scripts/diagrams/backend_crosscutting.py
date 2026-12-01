"""Draw the pictures for backend section 08, Cross-Cutting Concerns, as small SVG files.

    python3 scripts/diagrams/backend_crosscutting.py      # run from the vault root

The lessons' labs haven't been run yet, so the numbers here are the ones the lessons work out from each lab's
settings, asserted against them. When a lab is run, put its measured numbers here and in the lesson together.
Output: backend/images/bx-*.svg.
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
    save_dot(src, 'bx-' + name + '.svg', title, OUT)


def bars(name, title, labels, values, unit, width=720, colors=None, fmt='{:,}', left=300, log=False):
    import math
    h = 70 + 40 * len(values)
    s = Svg(width, h, title)
    scale = (lambda v: math.log10(max(v, 1))) if log else (lambda v: v)
    vmax = max(scale(v) for v in values)
    x0, w = left, width - left - 150
    for i, (lab, v) in enumerate(zip(labels, values)):
        y = 30 + i * 40
        bw = max(2, w * scale(v) / vmax)
        s.text(x0 - 10, y + 19, lab, 13, anchor='end')
        s.rect(x0, y + 4, bw, 22, colors[i] if colors else PIX)
        s.text(x0 + bw + 8, y + 20, fmt.format(v) + unit, 12.5, anchor='start', color=MUTED)
    s.text(width / 2, h - 14, title + (' (log scale)' if log else ''), 12, color=MUTED)
    s.save(f'bx-{name}.svg', OUT)


def two_ways(name, title, left, right):
    """Two side-by-side columns of steps: (heading, colour, [lines])."""
    s = Svg(720, 60 + 34 * max(len(left[2]), len(right[2])) + 20, title)
    for x, (head, color, lines) in [(30, left), (380, right)]:
        s.text(x + 155, 30, head, 13, weight='bold', color=color)
        for i, line in enumerate(lines):
            last = i == len(lines) - 1
            s.rect(x, 44 + i * 34, 310, 26, (FILL['bad'] if color == RED else FILL['ok']) if last else '#f3f4f6', INK, 0.6)
            s.text(x + 10, 61 + i * 34, line, 11.5, anchor='start')
    s.save(f'bx-{name}.svg', OUT)


# ---------------------------------------------------------------- 01-02 Validation and DTOs

def boundary():
    graph('boundary', 'Parse once, at the boundary', f'''
      req [label="request body\\n(unknown)", fillcolor="{FILL['client']}"];
      parse [label="parseOrder(body, now)"];
      bad [label="422: every bad field\\nat once", fillcolor="{FILL['bad']}"];
      svc [label="service\\n(takes a NewOrder)"]; db [label="database code\\n(takes a NewOrder)", fillcolor="{FILL['db']}"];
      req -> parse; parse -> bad [label="errors"]; parse -> svc [label="NewOrder"]; svc -> db;''')


PRICE_JOLLOF, PLATES = 150_000, 2
assert PRICE_JOLLOF * PLATES == 300_000


def validate_parse():
    two_ways('validate-parse', 'The same body, { dish: " Jollof ", plates: 2 }',
             ('validate, then use the body', RED, ['validateOrder → ok', 'PRICES[" Jollof "] → undefined', 'total: NaN kobo']),
             ('parse, then use the order', GREEN, ['parseOrder → { dish: "jollof", plates: 2 }', 'PRICES["jollof"] → 150,000', f'total: {PRICE_JOLLOF * PLATES:,} kobo']))


def dto():
    graph('dto', 'Three shapes for one customer', f'''
      inp [label="UpdateProfile\\nname, email", fillcolor="{FILL['client']}"];
      row [label="CustomerRow\\nid, name, email, passwordHash,\\nrole, walletKobo, internalNotes, createdAt", fillcolor="{FILL['db']}"];
      out [label="CustomerView\\nid, name, email, memberSince", fillcolor="{FILL['client']}"];
      inp -> row [label="applyUpdate"]; row -> out [label="toView"];''')


WALLET = 99_999_900
assert WALLET // 100 == 999_999


def mass_assignment():
    two_ways('mass-assignment', 'Ada sends { name: "Ada O.", role: "admin", walletKobo: 99999900 }',
             ('{ ...row, ...body }', RED, ['name: Ada O.', 'role: admin', f'wallet: ₦{WALLET // 100:,}']),
             ('parseUpdate, then applyUpdate', GREEN, ['role: "can\'t be changed here"', 'walletKobo: "can\'t be changed here"', 'nothing changed']))


# ---------------------------------------------------------------- 03 Configuration and Secrets

def config_fail():
    two_ways('config-fail', 'LOG_LEVEL=verbose and no PAYMENT_SECRET',
             ('read in each handler', RED, ['server starts', 'menu, menu, menu: fine', 'first payment: fails']),
             ('loadConfig at startup', GREEN, ['LOG_LEVEL must be one of …', 'PAYMENT_SECRET must be …', 'refuses to start; old version stays']))


def flags():
    counts = [1, 5, 10]
    combos = [2 ** n for n in counts]
    assert combos == [2, 32, 1024]
    bars('flags', 'Combinations of on/off feature flags', [f'{n} flag' + ('s' if n > 1 else '') for n in counts], combos, '',
         colors=[GREEN, ORANGE, RED], left=200)


# ---------------------------------------------------------------- 04 Error Handling

def one_way_out():
    two_ways('one-way-out', 'Three failures: no such order, not enough money, a bug',
             ('a try/catch in each route', RED, ['{ "error": "order not found" }', '{ "message": …, "success": false }', 'Error: connect ECONNREFUSED 10.0.0.5 …']),
             ('every route inside handle()', GREEN, ['404 { type, title, status, code, traceId }', '409 { type, title, status, code, traceId }', '500 { type, title, status, code, traceId }']))


# ---------------------------------------------------------------- 05-06 Security Headers and CORS

def csp():
    rows = [('no policy', [1, 1, 1]), ("'unsafe-inline'", [1, 1, 0]), ('nonce', [1, 0, 0])]
    cols = ["page's own script", 'injected inline', 'from evil.example']
    s = Svg(720, 210, 'Which scripts run under each policy')
    for j, c in enumerate(cols):
        s.text(300 + j * 140, 36, c, 12, weight='bold')
    for i, (name, cells) in enumerate(rows):
        y = 56 + i * 44
        s.text(200, y + 20, name, 13, anchor='end')
        for j, ok in enumerate(cells):
            bad = ok and j > 0
            s.rect(240 + j * 140, y, 120, 30, FILL['bad'] if bad else (FILL['ok'] if ok or j > 0 else '#f3f4f6'), INK, 0.6)
            s.text(300 + j * 140, y + 20, 'runs' if ok else 'blocked', 12, color=RED if bad else INK)
    s.text(360, 200, 'red: an attacker\'s script that runs', 11.5, color=MUTED)
    s.save('bx-csp.svg', OUT)


def preflight():
    s = Svg(720, 300, 'A preflight, then the real request')
    xb, xa = 150, 570
    for x, label in [(xb, 'browser, page on app.mamaput.example'), (xa, 'api.mamaput.example')]:
        s.text(x, 30, label, 12.5, weight='bold')
        s.line(x, 42, x, 280, GREY, 1.2, dash='4,3')
    msgs = [(xb, xa, 'OPTIONS /orders/7  Origin, Access-Control-Request-Method: PATCH', INK),
            (xa, xb, '204  Allow-Origin: app.mamaput.example, Allow-Methods, Max-Age: 86400', GREEN),
            (xb, xa, 'PATCH /orders/7  Cookie: session=…', INK),
            (xa, xb, '200  Allow-Origin: app.mamaput.example, Allow-Credentials: true', GREEN)]
    for i, (a, b, text, color) in enumerate(msgs):
        y = 70 + i * 55
        s.line(a, y, b, y, color, 1.6)
        tip = b - 8 if b > a else b + 8
        s.path(f'M{tip},{y - 5} L{b},{y} L{tip},{y + 5}', color, 1.6)
        s.text((a + b) / 2, y - 8, text, 11, color=color)
    s.text(360, 292, 'the page may read the answer; for the next day the browser can skip the preflight', 11.5, color=MUTED)
    s.save('bx-preflight.svg', OUT)


# ---------------------------------------------------------------- 07-08 File Uploads

def magic():
    rows = [('a real PNG', [0x89, 0x50, 0x4E, 0x47, 0x0D, 0x0A, 0x1A, 0x0A], GREEN),
            ('a real JPEG', [0xFF, 0xD8, 0xFF, 0xE0], GREEN),
            ('"photo.jpg" (PHP)', list(b'<?php'), RED)]
    assert bytes(rows[2][1]).decode() == '<?php'
    s = Svg(720, 190, 'The first bytes of three files')
    for i, (name, bs, color) in enumerate(rows):
        y = 30 + i * 46
        s.text(190, y + 20, name, 13, anchor='end')
        for j, b in enumerate(bs):
            s.rect(210 + j * 52, y, 46, 30, FILL['ok'] if color == GREEN else FILL['bad'], INK, 0.6)
            s.text(233 + j * 52, y + 20, f'{b:02X}', 12.5)
    s.text(360, 180, '3C 3F 70 68 70 is the text "<?php": no image signature, so it is refused', 11.5, color=MUTED)
    s.save('bx-magic.svg', OUT)


def bomb():
    side = 50_000
    decoded = side * side * 4
    assert decoded == 10_000_000_000
    bars('bomb', 'A decompression bomb: bytes on disk and bytes once opened', ['the uploaded file', 'opened (50,000 × 50,000 × 4)'],
         [64, decoded], ' bytes', colors=[GREEN, RED], left=260, log=True)


def direct():
    seconds = 2 * 1024 * 1024 * 8 / 2_000_000
    assert round(seconds, 1) == 8.4
    bars('direct', 'API time on one 2 MB upload from a phone at 2 Mbit/s',
         ['bytes through the API', 'direct to storage: sign + confirm'], [round(seconds * 1000), 20], ' ms',
         colors=[RED, GREEN], left=280)


if __name__ == '__main__':
    boundary(); validate_parse(); dto(); mass_assignment()
    config_fail(); flags()
    one_way_out()
    csp(); preflight()
    magic(); bomb(); direct()
