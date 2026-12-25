"""Draw the pictures for backend section 02, Networking and Protocols, as small SVG files.

    python3 scripts/diagrams/backend_networking.py      # run from the vault root

Message sequences (the TCP handshake, TLS, the WebSocket upgrade) are drawn by hand
with the Svg class; boxes-and-arrows pictures are laid out by Graphviz (`dot`).
Every number a lesson quotes is computed here first and asserted, so a picture can
never disagree with its lesson: TCP sequence numbers, Content-Length, chunk sizes,
round trips, the Sec-WebSocket-Accept value, the masked frame bytes, the protobuf
bytes, polling request counts and the reconnect delays. If an assert fails, the
lesson is wrong: fix the lesson, then the number here.
Output: backend/images/bn-*.svg.
"""
import base64
import hashlib
import json
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from svgkit import INK, PIX, TRUE, ACCENT, FONT, Svg, save_dot  # noqa: E402

OUT = os.path.join('backend', 'images')
ORANGE = '#f59e0b'
GREY = '#6b7280'
MUTED = '#4b5563'
FILL = {'client': '#f3f4f6', 'svc': '#dbeafe', 'db': '#d1fae5', 'cache': '#fef3c7',
        'lb': '#e0e7ff', 'bad': '#fee2e2', 'ok': '#d1fae5'}


# ---------------------------------------------------------------- helpers

def defs(s, colors=(INK, PIX, TRUE, ORANGE, ACCENT, GREY)):
    s.add('<defs>' + ''.join(
        f'<marker id="m{i}" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" '
        f'orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" fill="{c}"/></marker>'
        for i, c in enumerate(colors)) + '</defs>')
    return {c: f'url(#m{i})' for i, c in enumerate(colors)}


def arrow(s, mk, x1, y1, x2, y2, color=INK, width=1.6, dash=None):
    d = f' stroke-dasharray="{dash}"' if dash else ''
    s.add(f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{color}" '
          f'stroke-width="{width}" marker-end="{mk[color]}"{d}/>')


def box(s, x, y, w, h, fill, label, sub=None, size=13, stroke=INK):
    s.add(f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="7" fill="{fill}" '
          f'stroke="{stroke}" stroke-width="1.3"/>')
    if sub:
        s.text(x + w / 2, y + h / 2 - 3, label, size, weight='bold')
        s.text(x + w / 2, y + h / 2 + 13, sub, size - 2.5, color=MUTED)
    else:
        s.text(x + w / 2, y + h / 2 + 4.5, label, size, weight='bold')


def sequence(name, title, actors, messages, width=660, note=None):
    """A message-sequence picture. actors: names. messages: (from, to, label, colour[, sublabel])."""
    gap = 66
    h = 90 + gap * len(messages) + (40 if note else 10)
    s = Svg(width, h, title)
    mk = defs(s)
    xs = [90 + i * (width - 180) / (len(actors) - 1) for i in range(len(actors))]
    for x, a in zip(xs, actors):
        box(s, x - 70, 14, 140, 34, FILL['svc'] if a != actors[0] else FILL['client'], a)
        s.line(x, 48, x, h - (44 if note else 14), GREY, 1.2, dash='4,4')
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
    if note:
        s.text(width / 2, h - 16, note, 12, color=MUTED)
    s.save(f'bn-{name}.svg', OUT)


def K(kind, **kw):
    a = {'fillcolor': FILL[kind]}
    if kind == 'db' or kind == 'cache':
        a['shape'] = 'cylinder'
    a.update(kw)
    return '[' + ', '.join(f'{k}="{v}"' for k, v in a.items()) + ']'


def graph(name, title, body, rankdir='LR', extra=''):
    src = (f'digraph {{ bgcolor="white"; pad=0.25; rankdir={rankdir}; nodesep=0.35; ranksep=0.5; {extra}\n'
           f'node [fontname="{FONT}", fontsize=13, shape=box, style="rounded,filled", fillcolor="{FILL["svc"]}", '
           f'color="{INK}", penwidth=1.3, margin="0.15,0.07"];\n'
           f'edge [fontname="{FONT}", fontsize=11, color="{INK}", fontcolor="#374151", arrowsize=0.8];\n'
           f'{body}\n}}')
    save_dot(src, 'bn-' + name + '.svg', title, OUT)


def bars(name, title, labels, values, unit, color=PIX, width=620, highlight=None, fmt='{:,}'):
    h = 70 + 40 * len(values)
    s = Svg(width, h, title)
    vmax = max(values)
    x0, w = 150, width - 260
    for i, (lab, v) in enumerate(zip(labels, values)):
        y = 30 + i * 40
        s.text(x0 - 10, y + 19, lab, 13, anchor='end')
        c = ORANGE if highlight is not None and i == highlight else color
        s.rect(x0, y + 4, max(2, w * v / vmax), 22, c)
        s.text(x0 + w * v / vmax + 8, y + 20, fmt.format(v) + unit, 12.5, anchor='start', color=MUTED)
    s.text(width / 2, h - 14, title, 12, color=MUTED)
    s.save(f'bn-{name}.svg', OUT)


# ---------------------------------------------------------------- TCP/IP 1

def layers():
    """An order message wrapped by each layer, with each header's usual size."""
    payload = 'ORDER jollof 2\n'
    sizes = {'Ethernet header': 14, 'IP header': 20, 'TCP header': 20}
    assert len(payload.encode()) == 15
    assert sum(sizes.values()) == 54            # lesson: "54 bytes of envelopes"
    s = Svg(640, 260, 'An order line of 15 bytes inside a TCP segment, inside an IP packet, inside an Ethernet frame')
    nest = [('Ethernet frame (link layer): which device on this network', '14-byte header', '#e0e7ff'),
            ('IP packet (internet layer): which computer, by IP address', '20-byte header', '#dbeafe'),
            ('TCP segment (transport layer): which program, by port; in order', '20-byte header', '#d1fae5'),
            ('Your bytes (application): ORDER jollof 2', '15 bytes', '#fef3c7')]
    for i, (lab, sub, fill) in enumerate(nest):
        x, y = 20 + i * 22, 18 + i * 40
        s.rect(x, y, 600 - i * 44, 224 - i * 52, fill, INK, 1.3)
        s.text(x + 12, y + 22, lab, 13, anchor='start', weight='bold')
        s.text(600 - i * 22 + 8, y + 22, sub, 11.5, anchor='end', color=MUTED)
    s.save('bn-layers.svg', OUT)


def handshake():
    client_isn, server_isn = 100, 300
    syn_ack_ack = client_isn + 1
    final_ack = server_isn + 1
    assert (syn_ack_ack, final_ack) == (101, 301)
    sequence('tcp-handshake', 'The TCP three-way handshake: SYN seq 100, SYN-ACK seq 300 ack 101, ACK ack 301, then data',
             ['Phone (client)', 'Mama Put server'],
             [('Phone (client)', 'Mama Put server', 'SYN  seq=100', PIX, '"I want to talk. My numbers start at 100."'),
              ('Mama Put server', 'Phone (client)', f'SYN-ACK  seq=300  ack={syn_ack_ack}', ACCENT, '"Got 100. Mine start at 300."'),
              ('Phone (client)', 'Mama Put server', f'ACK  ack={final_ack}', PIX, '"Got 300." Connection open.'),
              ('Phone (client)', 'Mama Put server', 'ORDER jollof 2', ORANGE, 'data can flow now, one round trip later')],
             note='One round trip before the first byte of your request can be sent.')


# ---------------------------------------------------------------- TCP/IP 2

def split_lines(buffer, chunk):
    """The same framing rule as the lesson's splitLines(): keep the leftover."""
    buffer += chunk
    *lines, rest = buffer.split('\n')
    return lines, rest


def stream_chunks():
    sent = ['ORDER jollof 2\n', 'ORDER suya 1\n']
    arrived = ['ORDER jollof 2\nORD', 'ER suya 1\n']
    assert ''.join(sent) == ''.join(arrived)
    buf, out, steps = '', [], []
    for c in arrived:
        lines, buf = split_lines(buf, c)
        out += lines
        steps.append((c, list(lines), buf))
    assert out == ['ORDER jollof 2', 'ORDER suya 1'] and buf == ''
    assert steps[0][2] == 'ORD'
    s = Svg(660, 300, 'Two lines sent as two writes arrive as two different chunks; the buffer keeps ORD until the rest comes')
    s.text(20, 28, 'Sent (two writes)', 13, anchor='start', weight='bold')
    x = 20
    for w in sent:
        wd = 9 * len(w) + 10
        box(s, x, 38, wd, 30, FILL['client'], w.replace('\n', '\\n'), size=12)
        x += wd + 10
    s.text(20, 104, 'Arrived (two chunks, cut somewhere else)', 13, anchor='start', weight='bold')
    x = 20
    for c in arrived:
        wd = 9 * len(c) + 10
        box(s, x, 114, wd, 30, FILL['cache'], c.replace('\n', '\\n'), size=12)
        x += wd + 10
    s.text(20, 180, 'What splitLines() does with each chunk', 13, anchor='start', weight='bold')
    for i, (c, lines, rest) in enumerate(steps):
        y = 196 + i * 44
        got = ', '.join(lines) if lines else '(nothing yet)'
        s.text(30, y + 18, f'chunk {i + 1}: lines out = {got}', 12.5, anchor='start')
        s.text(640, y + 18, f'kept for next time: "{rest}"', 12.5, anchor='end',
               color=ORANGE if rest else ACCENT, weight='bold')
    s.save('bn-stream-chunks.svg', OUT)


# ---------------------------------------------------------------- HTTP internals

def http_anatomy():
    body = '{"dish":"jollof","qty":2}'
    assert len(body.encode()) == 25
    lines = [('POST /orders HTTP/1.1', 'request line: method, path, version', '#dbeafe'),
             ('Host: mamaput.example', 'headers: one "Name: value" per line', '#e0e7ff'),
             ('Content-Type: application/json', '', '#e0e7ff'),
             (f'Content-Length: {len(body.encode())}', 'how many body bytes to read', '#fde68a'),
             ('', 'a blank line: headers are over', '#f3f4f6'),
             (body, 'body: exactly 25 bytes', '#d1fae5')]
    s = Svg(660, 60 + 40 * len(lines), 'An HTTP request on the wire: request line, headers, a blank line, then a 25-byte body')
    for i, (txt, note, fill) in enumerate(lines):
        y = 20 + i * 40
        s.rect(20, y, 330, 32, fill, INK, 1.1)
        s.add(f'<text x="30" y="{y + 21}" font-size="13" fill="{INK}" font-family="ui-monospace, monospace">'
              f'{(txt or "(empty)").replace("&", "&amp;").replace("<", "&lt;")}\\r\\n</text>' if txt != body else
              f'<text x="30" y="{y + 21}" font-size="13" fill="{INK}" font-family="ui-monospace, monospace">{txt}</text>')
        if note:
            s.text(366, y + 21, note, 12.5, anchor='start', color=MUTED)
    s.text(330, 40 * len(lines) + 46, 'Every line ends in \\r\\n (2 bytes). The body has no line ending: its length says where it stops.',
           11.5, color=MUTED)
    s.save('bn-http-anatomy.svg', OUT)


def chunked():
    parts = ['Jollof rice ', 'is ready']
    sizes = [len(p.encode()) for p in parts]
    assert sizes == [12, 8] and [format(n, 'x') for n in sizes] == ['c', '8']
    wire = ''.join(f'{n:x}\r\n{p}\r\n' for n, p in zip(sizes, parts)) + '0\r\n\r\n'
    assert wire == 'c\r\nJollof rice \r\n8\r\nis ready\r\n0\r\n\r\n'
    rows = [('c', 'size of the next chunk in hexadecimal: c = 12', '#fde68a'),
            ('Jollof rice ', 'the 12 bytes', '#d1fae5'),
            ('8', 'next chunk: 8 bytes', '#fde68a'),
            ('is ready', 'the 8 bytes', '#d1fae5'),
            ('0', 'a zero-size chunk: the body is finished', '#fee2e2'),
            ('', 'final blank line', '#f3f4f6')]
    s = Svg(620, 40 + 40 * len(rows), 'A chunked body: size c (12) then 12 bytes, size 8 then 8 bytes, then size 0 to finish')
    for i, (txt, note, fill) in enumerate(rows):
        y = 16 + i * 40
        s.rect(20, y, 220, 32, fill, INK, 1.1)
        s.add(f'<text x="30" y="{y + 21}" font-size="13" fill="{INK}" font-family="ui-monospace, monospace">'
              f'{txt.replace(" ", "·") if txt else "(empty)"}\\r\\n</text>')
        s.text(256, y + 21, note, 12.5, anchor='start', color=MUTED)
    s.save('bn-chunked.svg', OUT)


def h1_vs_h2():
    rtt, n = 100, 3
    h1_one_conn = n * rtt
    h2 = rtt
    assert (h1_one_conn, h2) == (300, 100)
    s = Svg(660, 250, 'Three requests at 100 ms each: HTTP/1.1 on one connection takes 300 ms, HTTP/2 sends them together in 100 ms')
    scale = 1.6
    x0 = 150

    def lane(y, label, segs):
        s.text(x0 - 10, y + 18, label, 13, anchor='end', weight='bold')
        for (start, dur, txt, col) in segs:
            s.rect(x0 + start * scale, y, dur * scale - 3, 26, col, INK, 1)
            s.text(x0 + (start + dur / 2) * scale, y + 17, txt, 11.5)
    lane(30, 'HTTP/1.1', [(0, 100, 'menu', '#dbeafe'), (100, 100, 'prices', '#d1fae5'), (200, 100, 'photo', '#fef3c7')])
    lane(90, 'HTTP/2', [(0, 100, 'menu', '#dbeafe')])
    lane(118, '', [(0, 100, 'prices', '#d1fae5')])
    lane(146, '', [(0, 100, 'photo', '#fef3c7')])
    for t in (0, 100, 200, 300):
        s.line(x0 + t * scale, 190, x0 + t * scale, 198, GREY)
        s.text(x0 + t * scale, 214, f'{t} ms', 11.5, color=MUTED)
    s.line(x0, 194, x0 + 300 * scale, 194, GREY)
    s.text(330, 240, 'HTTP/1.1 waits for each answer before the next ask; HTTP/2 interleaves all three on one connection.',
           11.5, color=MUTED)
    s.save('bn-h1-vs-h2.svg', OUT)


# ---------------------------------------------------------------- TLS

def tls_handshake():
    rtt = 80
    tls13 = (1 + 1 + 1) * rtt       # TCP, TLS 1.3, then the HTTP request itself
    tls12 = (1 + 2 + 1) * rtt
    assert (tls13, tls12) == (240, 320)
    sequence('tls13', 'The TLS 1.3 handshake: ClientHello with a key share, ServerHello with certificate and Finished, then the encrypted request',
             ['Phone (client)', 'mamaput.example'],
             [('Phone (client)', 'mamaput.example', 'ClientHello + key share', PIX, 'ciphers I know, my half of the key'),
              ('mamaput.example', 'Phone (client)', 'ServerHello + key share', ACCENT, 'my half of the key; both sides now share a secret'),
              ('mamaput.example', 'Phone (client)', 'Certificate + signature + Finished', ACCENT, 'proof I own the name mamaput.example'),
              ('Phone (client)', 'mamaput.example', 'Finished + GET /menu (encrypted)', ORANGE, 'the request rides on the second flight')],
             note='TLS 1.3 costs 1 round trip after TCP. At 80 ms: TCP 80 + TLS 80 + request 80 = 240 ms to the answer.')


def chain_of_trust():
    graph('chain-of-trust', 'Chain of trust: a root certificate in your phone signs an intermediate, which signs the mamaput.example certificate',
          f'root [label="Root CA\\n(already in the phone)", fillcolor="{FILL["ok"]}"];\n'
          f'inter [label="Intermediate CA\\n(sent by the server)", fillcolor="{FILL["lb"]}"];\n'
          f'leaf [label="mamaput.example certificate\\n(sent by the server)", fillcolor="{FILL["cache"]}"];\n'
          'root -> inter [label="  signs"]; inter -> leaf [label="  signs"];', rankdir='TB')


def tls_termination():
    graph('tls-termination', 'TLS terminated at the load balancer: HTTPS from the phone, plain HTTP or re-encrypted HTTPS to the app servers',
          f'phone [label="Phone", fillcolor="{FILL["client"]}"];\n'
          f'lb [label="Load balancer\\nholds the certificate", fillcolor="{FILL["lb"]}"];\n'
          'a1 [label="App server 1"]; a2 [label="App server 2"];\n'
          'phone -> lb [label=" HTTPS (public internet)", color="#059669", fontcolor="#059669", penwidth=2];\n'
          'lb -> a1 [label=" HTTP or mTLS\\n (private network)"]; lb -> a2;')


# ---------------------------------------------------------------- DNS

def dns_resolution():
    graph('dns-resolution', 'Resolving api.mamaput.example: the laptop asks its resolver, which asks the root, then .example, then the mamaput.example name server',
          f'laptop [label="Your laptop\\n(stub resolver)", fillcolor="{FILL["client"]}"];\n'
          f'res [label="Recursive resolver\\n(ISP, 1.1.1.1 or 8.8.8.8)", fillcolor="{FILL["lb"]}"];\n'
          'root [label="Root servers"]; ng [label=".example servers"]; auth [label="mamaput.example name server\\n(authoritative)"];\n'
          'laptop -> res [label=" 1. api.mamaput.example?"];\n'
          'res -> root [label=" 2. ask .example"]; res -> ng [label=" 3. ask mamaput.example\'s server"];\n'
          'res -> auth [label=" 4. A 203.0.113.10, TTL 300"];\n'
          'res -> laptop [label=" 5. answer (cached for 300 s)", style=dashed];')


def dns_ttl():
    old_ttl, new_ttl = 3600, 300
    assert old_ttl // 60 == 60 and new_ttl // 60 == 5
    s = Svg(660, 220, 'Moving servers: with a TTL of 3600 s some users reach the old server for up to 60 minutes, with 300 s only up to 5')
    x0, scale = 120, 5.0   # 5 px per minute
    for i, (label, ttl_min, col) in enumerate([('TTL 3600 s', 60, TRUE), ('TTL 300 s', 5, ACCENT)]):
        y = 40 + i * 70
        s.text(x0 - 10, y + 18, label, 13, anchor='end', weight='bold')
        s.rect(x0, y, ttl_min * scale, 26, '#fee2e2' if i == 0 else '#d1fae5', col, 1.2)
        s.text(x0 + ttl_min * scale + 8, y + 18, f'old server for up to {ttl_min} min', 12, anchor='start',
               color=MUTED)
    s.line(x0, 30, x0, 160, ORANGE, 2)
    s.text(x0, 180, 'record changed', 12, color=ORANGE, weight='bold')
    for m in (0, 15, 30, 45, 60):
        s.text(x0 + m * scale, 205, f'{m} min', 11, color=MUTED)
    s.save('bn-dns-ttl.svg', OUT)


# ---------------------------------------------------------------- REST, GraphQL, gRPC

def varint(n):
    out = bytearray()
    while True:
        b = n & 0x7F
        n >>= 7
        if n:
            out.append(b | 0x80)
        else:
            out.append(b)
            return bytes(out)


def protobuf_bytes():
    """Encode Dish { id = 1 (varint): 150, name = 2 (string): "Suya" } by hand."""
    assert varint(150) == bytes([0x96, 0x01])
    name = 'Suya'.encode()
    msg = bytes([(1 << 3) | 0]) + varint(150) + bytes([(2 << 3) | 2, len(name)]) + name
    assert msg.hex(' ') == '08 96 01 12 04 53 75 79 61' and len(msg) == 9
    js = json.dumps({'id': 150, 'name': 'Suya'}, separators=(',', ':'))
    assert js == '{"id":150,"name":"Suya"}' and len(js) == 24
    cells = [('08', 'field 1, varint', '#dbeafe'), ('96 01', '150', '#dbeafe'),
             ('12', 'field 2, bytes', '#d1fae5'), ('04', 'length 4', '#d1fae5'), ('53 75 79 61', '"Suya"', '#d1fae5')]
    s = Svg(660, 210, 'The same dish as JSON is 24 bytes; as protobuf it is 9 bytes: 08 96 01 12 04 53 75 79 61')
    s.text(20, 30, f'JSON, 24 bytes:  {js}', 13.5, anchor='start', weight='bold')
    s.text(20, 70, 'Protobuf, 9 bytes:', 13.5, anchor='start', weight='bold')
    x = 20
    for hexs, note, fill in cells:
        w = 22 * len(hexs.split()) + 40
        s.rect(x, 84, w, 34, fill, INK, 1.1)
        s.add(f'<text x="{x + w / 2:.1f}" y="{106}" font-size="14" fill="{INK}" text-anchor="middle" '
              f'font-family="ui-monospace, monospace">{hexs}</text>')
        s.text(x + w / 2, 138, note, 11.5, color=MUTED)
        x += w + 8
    s.text(330, 182, 'Field names live in the shared .proto file, not in every message. That is where the bytes go.',
           12, color=MUTED)
    s.save('bn-protobuf-bytes.svg', OUT)


def n_plus_one():
    dishes = 20
    naive, batched = 1 + dishes, 2
    assert (naive, batched) == (21, 2)
    bars('n-plus-one', 'Database queries for one GraphQL menu of 20 dishes with their vendors: 21 naive, 2 with a batch loader',
         ['naive resolvers', 'DataLoader'], [naive, batched], ' queries', highlight=0)


# ---------------------------------------------------------------- real-time

def poll_cost():
    intervals = [1, 2, 5, 10]
    per_day = [86400 // i for i in intervals]
    assert per_day == [86400, 43200, 17280, 8640]
    bars('poll-cost', 'Requests per day from ONE screen polling every 1, 2, 5 or 10 seconds',
         [f'every {i} s' for i in intervals], per_day, ' a day', highlight=1)


def realtime_timelines():
    s = Svg(680, 300, 'Four ways to get news: polling asks on a timer, long polling waits for news, SSE and WebSockets keep one connection open')
    mk = defs(s)
    x0, x1 = 150, 650
    events = [260, 470]           # when the kitchen marks an order ready (px)
    lanes = ['Polling', 'Long polling', 'SSE', 'WebSocket']
    for i, lab in enumerate(lanes):
        y = 40 + i * 62
        s.text(x0 - 12, y + 6, lab, 13, anchor='end', weight='bold')
        s.line(x0, y, x1, y, GREY, 1)
        if lab == 'Polling':
            for x in range(x0 + 20, x1, 80):
                arrow(s, mk, x, y - 14, x, y - 2, PIX, 1.4)
            for e in events:
                s.circle(e, y + 14, 5, ORANGE)
        elif lab == 'Long polling':
            starts = [x0 + 20, events[0] + 6]
            for st, e in zip(starts, events):
                s.rect(st, y - 8, e - st, 16, '#dbeafe', PIX, 1)
                s.circle(e, y + 14, 5, ORANGE)
        else:
            s.rect(x0 + 20, y - 8, x1 - x0 - 30, 16, '#d1fae5' if lab == 'SSE' else '#e0e7ff', ACCENT, 1)
            for e in events:
                arrow(s, mk, e, y + 22, e, y + 10, ORANGE, 1.6)
            if lab == 'WebSocket':
                arrow(s, mk, 380, y - 22, 380, y - 10, PIX, 1.6)
                s.text(380, y - 26, 'client can send too', 11, color=PIX)
    s.text(415, 285, 'Orange: the moment an order is ready. Blue arrows: the client asking. Bars: a connection held open.',
           11.5, color=MUTED)
    s.save('bn-realtime-timelines.svg', OUT)


WS_GUID = '258EAFA5-E914-47DA-95CA-C5AB0DC85B11'


def ws_accept(key):
    return base64.b64encode(hashlib.sha1((key + WS_GUID).encode()).digest()).decode()


def ws_handshake():
    key = 'dGhlIHNhbXBsZSBub25jZQ=='                  # the example key in RFC 6455
    accept = ws_accept(key)
    assert accept == 's3pPLMBiTxaQ9kYGzzhZRbK+xOo='
    sequence('ws-handshake', 'The WebSocket handshake: an HTTP GET asking to upgrade with a key, a 101 answer with the matching accept value',
             ['Kitchen screen', 'Mama Put server'],
             [('Kitchen screen', 'Mama Put server', 'GET /live  Upgrade: websocket', PIX, f'Sec-WebSocket-Key: {key}'),
              ('Mama Put server', 'Kitchen screen', '101 Switching Protocols', ACCENT, f'Sec-WebSocket-Accept: {accept}'),
              ('Mama Put server', 'Kitchen screen', 'frame: {"order":42,"status":"paid"}', ORANGE, 'no more HTTP: WebSocket frames both ways'),
              ('Kitchen screen', 'Mama Put server', 'frame: {"ack":42}', PIX, 'the screen can talk back on the same connection')],
             note='accept = base64( SHA-1( key + 258EAFA5-E914-47DA-95CA-C5AB0DC85B11 ) )')


def ws_frame():
    mask = bytes([0x37, 0xFA, 0x21, 0x3D])
    payload = b'Hello'
    masked = bytes(b ^ mask[i % 4] for i, b in enumerate(payload))
    frame = bytes([0x81, 0x80 | len(payload)]) + mask + masked
    assert frame.hex(' ') == '81 85 37 fa 21 3d 7f 9f 4d 51 58'      # RFC 6455 section 5.7
    s = Svg(720, 330, 'A masked text frame for Hello: 81 85, mask 37 fa 21 3d, then 7f 9f 4d 51 58, each byte XORed with the mask')
    cells = [('81', 'FIN=1, opcode 1 (text)', '#dbeafe'), ('85', 'MASK=1, length 5', '#e0e7ff'),
             ('37 fa 21 3d', 'masking key', '#fde68a'), ('7f 9f 4d 51 58', 'masked "Hello"', '#d1fae5')]
    x = 20
    for hexs, note, fill in cells:
        w = max(150, 26 * len(hexs.split()) + 40)
        s.rect(x, 20, w, 36, fill, INK, 1.1)
        s.add(f'<text x="{x + w / 2:.1f}" y="43" font-size="14" fill="{INK}" text-anchor="middle" '
              f'font-family="ui-monospace, monospace">{hexs}</text>')
        s.text(x + w / 2, 76, note, 11.5, color=MUTED)
        x += w + 10
    s.text(20, 118, 'Unmasking, byte by byte (payload byte i XOR mask byte i mod 4):', 13, anchor='start', weight='bold')
    heads = ['i', 'masked', 'mask', 'XOR', 'letter']
    for j, hd in enumerate(heads):
        s.text(60 + j * 120, 146, hd, 12.5, weight='bold')
    for i, b in enumerate(masked):
        y = 170 + i * 28
        orig = b ^ mask[i % 4]
        assert orig == payload[i]
        vals = [str(i), f'{b:02x}', f'{mask[i % 4]:02x}', f'{orig:02x}', chr(orig)]
        for j, v in enumerate(vals):
            s.text(60 + j * 120, y, v, 13, color=ORANGE if j == 4 else INK, weight='bold' if j == 4 else 'normal')
    s.save('bn-ws-frame.svg', OUT)


def backoff(attempt, base=1, cap=30):
    return min(cap, base * 2 ** (attempt - 1))


def backoff_chart():
    delays = [backoff(a) for a in range(1, 8)]
    assert delays == [1, 2, 4, 8, 16, 30, 30]
    bars('backoff', 'Reconnect delays: 1, 2, 4, 8, 16 seconds, then capped at 30 (full jitter picks a random wait up to each bar)',
         [f'attempt {a}' for a in range(1, 8)], delays, ' s', fmt='{}')


def herd():
    random.seed(7)
    n, buckets = 1000, 10
    no_jitter = [0] * buckets
    no_jitter[-1] = n                       # everyone retries at exactly 1.0 s
    jitter = [0] * buckets
    for _ in range(n):
        jitter[min(buckets - 1, int(random.random() * buckets))] += 1
    assert sum(jitter) == n and max(jitter) < 140
    s = Svg(680, 250, 'A server restart: 1000 screens reconnecting at exactly 1 s hit it all at once; with jitter about 100 arrive per 100 ms')
    for k, (label, data, col) in enumerate([('no jitter', no_jitter, TRUE), ('full jitter', jitter, ACCENT)]):
        x0 = 40 + k * 330
        s.text(x0 + 140, 24, label, 13, weight='bold')
        for i, v in enumerate(data):
            h = 150 * v / n
            s.rect(x0 + i * 28, 190 - h, 24, h, col)
        s.line(x0, 190, x0 + 280, 190, GREY)
        s.text(x0, 208, '0 s', 11, color=MUTED, anchor='start')
        s.text(x0 + 280, 208, '1 s', 11, color=MUTED, anchor='end')
    s.text(205, 60, '1000 at once', 12, color=TRUE, weight='bold')
    s.text(505, 120, f'{min(jitter)}-{max(jitter)} per 100 ms', 12, color=ACCENT, weight='bold')
    s.text(340, 236, 'Same 1000 reconnects; jitter spreads them so the restarted server survives them.', 11.5, color=MUTED)
    s.save('bn-herd.svg', OUT)


def ws_scale():
    graph('ws-scale', 'Two servers share news through Redis pub/sub: the order is paid on server A, the kitchen screen is connected to server B',
          f'ada [label="Ada\'s phone\\npays order 42", fillcolor="{FILL["client"]}"];\n'
          f'kitchen [label="Kitchen screen\\n(WebSocket)", fillcolor="{FILL["client"]}"];\n'
          f'lb [label="Load balancer", fillcolor="{FILL["lb"]}"];\n'
          'a [label="Server A"]; b [label="Server B"];\n'
          f'redis [label="Redis\\nchannel orders", {K("cache")[1:-1]}];\n'
          'ada -> lb -> a; kitchen -> lb [dir=both]; lb -> b [dir=both, label=" kitchen\'s connection"];\n'
          'a -> redis [label=" PUBLISH order 42 paid", color="#f59e0b", fontcolor="#b45309", penwidth=2];\n'
          'redis -> b [label=" message", color="#f59e0b", fontcolor="#b45309", penwidth=2];')


def ws_memory():
    conns, kb_each = 50_000, 50
    total_gb = conns * kb_each / 1_000_000
    assert total_gb == 2.5
    return total_gb


if __name__ == '__main__':
    layers(); handshake(); stream_chunks()
    http_anatomy(); chunked(); h1_vs_h2()
    tls_handshake(); chain_of_trust(); tls_termination()
    dns_resolution(); dns_ttl()
    protobuf_bytes(); n_plus_one()
    poll_cost(); realtime_timelines(); ws_handshake(); ws_frame()
    backoff_chart(); herd(); ws_scale(); ws_memory()
