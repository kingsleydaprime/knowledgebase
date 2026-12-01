"""Draw the pictures for backend section 07, Auth, as small SVG files.

    python3 scripts/diagrams/backend_auth.py      # run from the vault root

The lessons' labs haven't been run yet, so the numbers here are the ones the lessons work out from each lab's
settings, asserted against them. When a lab is run, put its measured numbers here and in the lesson together.
Output: backend/images/bau-*.svg.
"""
import base64
import hashlib
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from svgkit import INK, FONT, TRUE as RED, ACCENT as GREEN, Svg, save_dot  # noqa: E402
from backend_networking import FILL, GREY, MUTED, ORANGE, arrow, box, defs  # noqa: E402

OUT = os.path.join('backend', 'images')


def graph(name, title, body, rankdir='LR', extra=''):
    src = (f'digraph {{ bgcolor="white"; pad=0.25; rankdir={rankdir}; nodesep=0.35; ranksep=0.45; {extra}\n'
           f'node [fontname="{FONT}", fontsize=13, shape=box, style="rounded,filled", fillcolor="{FILL["svc"]}", '
           f'color="{INK}", penwidth=1.3, margin="0.15,0.07"];\n'
           f'edge [fontname="{FONT}", fontsize=11, color="{INK}", fontcolor="#374151", arrowsize=0.8];\n'
           f'{body}\n}}')
    save_dot(src, 'bau-' + name + '.svg', title, OUT)


def two_ways(name, title, left, right):
    """Two side-by-side columns of steps: (heading, colour, [lines]). The last line of each is the outcome."""
    s = Svg(720, 60 + 34 * max(len(left[2]), len(right[2])) + 20, title)
    for x, (head, color, lines) in [(30, left), (380, right)]:
        s.text(x + 155, 30, head, 13, weight='bold', color=color)
        for i, line in enumerate(lines):
            last = i == len(lines) - 1
            s.rect(x, 44 + i * 34, 310, 26, (FILL['bad'] if color == RED else FILL['ok']) if last else '#f3f4f6', INK, 0.6)
            s.text(x + 10, 61 + i * 34, line, 11.5, anchor='start')
    s.save(f'bau-{name}.svg', OUT)


def parts(name, title, pieces, note):
    """A string split into labelled parts: [(text, label, fill)], each part's width in proportion to its length."""
    total = sum(len(t) for t, _, _ in pieces)
    raw = [max(150, 660 * len(t) / total) for t, _, _ in pieces]
    widths = [w * 660 / sum(raw) for w in raw]   # every part at least readable, all of them inside 660
    s = Svg(720, 150, title)
    x = 30
    for (text, label, fill), w in zip(pieces, widths):
        s.rect(x, 40, w - 4, 34, fill, INK, 0.8)
        shown = text if len(text) * 7.2 < w - 10 else text[: int((w - 24) / 7.2)] + '…'
        s.text(x + (w - 4) / 2, 62, shown, 12)
        s.text(x + (w - 4) / 2, 94, label, 11.5, color=MUTED)
        x += w
    s.text(360, 132, note, 12, color=MUTED)
    s.save(f'bau-{name}.svg', OUT)


def seq(name, title, actors, messages, width=720, note=None):
    """A message-sequence picture. messages: (from, to, label, colour)."""
    gap = 50
    h = 80 + gap * len(messages) + (36 if note else 10)
    s = Svg(width, h, title)
    mk = defs(s)
    xs = [100 + i * (width - 200) / (len(actors) - 1) for i in range(len(actors))]
    for x, a in zip(xs, actors):
        box(s, x - 80, 12, 160, 32, FILL['client'] if a == actors[0] else FILL['svc'], a, size=12.5)
        s.line(x, 44, x, h - (40 if note else 12), GREY, 1.2, dash='4,4')
    y = 76
    for a, b, label, color in messages:
        x1, x2 = xs[actors.index(a)], xs[actors.index(b)]
        arrow(s, mk, x1, y, x2 + (-4 if x2 > x1 else 4), y, color, 1.8)
        s.text((x1 + x2) / 2, y - 7, label, 11.5, color=color if color != INK else INK)
        y += gap
    if note:
        s.text(width / 2, h - 14, note, 11.5, color=MUTED)
    s.save(f'bau-{name}.svg', OUT)


def timeline(name, title, rows, xmax, ticks, unit, note):
    """Horizontal bars: rows of (label, start, end, colour, end_label)."""
    s = Svg(720, 70 + 46 * len(rows) + 30, title)
    x0, w = 230, 440
    X = lambda v: x0 + w * v / xmax  # noqa: E731
    for t in ticks:
        s.line(X(t), 30, X(t), 40 + 46 * len(rows), GREY, 0.6, dash='3,3')
        s.text(X(t), 58 + 46 * len(rows), f'{t:g}{unit}', 11, color=MUTED)
    for i, (label, a, b, color, end) in enumerate(rows):
        y = 36 + i * 46
        s.text(x0 - 10, y + 18, label, 12.5, anchor='end')
        s.rect(X(a), y + 4, max(3, X(b) - X(a)), 22, color, INK, 0.5, opacity=0.85)
        s.text(min(X(b) + 6, 690), y + 19, end, 11, anchor='start' if X(b) < 600 else 'end', color=INK)
    s.text(360, 90 + 46 * len(rows), note, 11.5, color=MUTED)
    s.save(f'bau-{name}.svg', OUT)


# ---------------------------------------------------------------- 01 Storing passwords

N, R = 16384, 8
assert 128 * N * R == 16 * 1024 * 1024   # scrypt's memory per guess at N=16384, r=8: 16 MiB


def stored_hash():
    salt = bytes(range(16)).hex()
    h = hashlib.scrypt(b'jollof123', salt=bytes(range(16)), n=N, r=R, p=1, dklen=32).hex()
    assert len(salt) == 32 and len(h) == 64
    parts('stored-hash', 'One stored password hash, four parts joined by $',
          [('scrypt', 'scheme', FILL['client']), (str(N), 'cost N', FILL['cache']),
           (salt, 'salt: 16 random bytes', FILL['svc']), (h, 'hash: 32 bytes', FILL['db'])],
          'only the last part depends on the password; the first three say how to check it again')


def salt():
    fast = hashlib.sha256(b'jollof123').hexdigest()
    a = hashlib.scrypt(b'jollof123', salt=b'A' * 16, n=1024, r=8, p=1, dklen=32).hex()
    b = hashlib.scrypt(b'jollof123', salt=b'B' * 16, n=1024, r=8, p=1, dklen=32).hex()
    assert a != b
    two_ways('salt', 'Ada and Bola both choose jollof123',
             ('fast hash, no salt', RED, [f'ada:  {fast[:24]}…', f'bola: {fast[:24]}…', 'same string: one lookup cracks both']),
             ('scrypt with a salt each', GREEN, [f'ada:  {a[:24]}…', f'bola: {b[:24]}…', 'different: each must be guessed alone']))


# ---------------------------------------------------------------- 02 Sessions

ID_BYTES = 32
assert len(base64.urlsafe_b64encode(b'\0' * ID_BYTES).rstrip(b'=')) == 43


def session_flow():
    seq('session-flow', 'A session from login to logout', ['browser', 'Mama Put API', 'session store'], [
        ('browser', 'Mama Put API', 'POST /login  (email, password)', INK),
        ('Mama Put API', 'session store', 'save sha256(id) → customer 7', INK),
        ('Mama Put API', 'browser', '200  Set-Cookie: sid=…; HttpOnly; Secure', GREEN),
        ('browser', 'Mama Put API', 'GET /orders  Cookie: sid=…', INK),
        ('Mama Put API', 'session store', 'look up sha256(id) → customer 7', INK),
        ('browser', 'Mama Put API', 'POST /logout', INK),
        ('Mama Put API', 'session store', 'delete the record', ORANGE),
        ('browser', 'Mama Put API', 'GET /orders  with the same cookie → 401', RED),
    ], note='the store holds hashes, so a copy of it logs nobody in')


def timeouts():
    idle_min, absolute_days, every_min = 30, 7, 20
    last_alive = absolute_days * 24 * 60   # 10,080 minutes, a whole number of 20-minute steps
    assert last_alive % every_min == 0
    refused = (last_alive + every_min) / (24 * 60)
    assert round(refused, 2) == 7.01
    timeline('timeouts', 'When a session ends', [
        ('quiet: one request', 0, 0.02, ORANGE, f'ends {idle_min} min after its last request'),
        (f'busy: every {every_min} min', 0, absolute_days, FILL['svc'], f'refused at day {refused:.2f}'),
    ], 8, [0, 1, 2, 3, 4, 5, 6, 7, 8], 'd', 'the idle limit ends quiet sessions; the absolute limit ends busy ones too')


# ---------------------------------------------------------------- 03 Signed tokens

def jwt_parts():
    def b64(o):
        import json
        return base64.urlsafe_b64encode(json.dumps(o, separators=(',', ':')).encode()).rstrip(b'=').decode()
    head = b64({'alg': 'HS256', 'typ': 'JWT'})
    assert head == 'eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9'
    body = b64({'sub': '7', 'role': 'customer', 'iat': 1764579600, 'exp': 1764580500})
    assert 1764580500 - 1764579600 == 15 * 60
    parts('jwt-parts', 'A signed token: header.payload.signature',
          [(head, 'header: {"alg":"HS256","typ":"JWT"}', FILL['client']),
           (body, 'payload: sub, role, iat, exp', FILL['cache']),
           ('Hmz3…', 'signature: HMAC with the key', FILL['db'])],
          'the first two parts are base64url, which anyone can read; only the signature needs the key')


def revoke():
    issued, logout, ttl = 0, 1, 15
    assert issued + ttl == 15 and 14 < issued + ttl
    timeline('revoke', 'Logging out at minute 1', [
        ('session', 0, logout, FILL['ok'], 'refused from minute 1'),
        ('signed token', 0, issued + ttl, FILL['bad'], 'still accepted until minute 15'),
    ], 16, [0, 1, 2, 5, 10, 14, 15], 'm', 'deleting a session ends it; a token has nothing to delete, so it lasts until exp')


def sessions_vs_tokens():
    two_ways('sessions-vs-tokens', 'Sessions or signed tokens',
             ('sessions', INK, ['a random id in a cookie', 'one store lookup per request', 'logout ends it at once',
                                'fits: a website and its own API']),
             ('signed tokens', INK, ['claims + signature, readable', 'checked with the key, no lookup', 'works until exp',
                                     'fits: services, many APIs, short life']))


# ---------------------------------------------------------------- 04 API keys

def api_key():
    key_id, secret = '3f9a1c27', 'x' * 43
    key = f'mp_live_{key_id}_{secret}'
    assert len(key) == 60
    parts('api-key', 'An API key, and what the database keeps',
          [('mp_live_', 'whose, and production', FILL['cache']), (key_id, 'id: finds the row', FILL['svc']),
           ('kQ2v…43 characters', 'secret: 32 random bytes', FILL['bad'])],
          'stored: id, owner, scopes, sha256(key), lastUsed; never the key itself')


def rotation():
    rotate_at, overlap = 1, 24
    assert rotate_at + overlap == 25
    timeline('rotation', 'Rotating a key at hour 1', [
        ('old key', 0, rotate_at + overlap, FILL['client'], 'refused from hour 25'),
        ('new key', rotate_at, 30, FILL['ok'], 'works from hour 1'),
        ('revoked key', 0, 10, FILL['bad'], 'revoked at hour 10: refused at once'),
    ], 30, [0, 1, 10, 25, 30], 'h', 'for 24 hours both keys work, so the partner can switch without failures')


# ---------------------------------------------------------------- 05-06 Authorization

ORDERS = [{'id': i + 1, 'customer': i % 5 + 1, 'kitchen': i % 2 + 1} for i in range(50)]
assert sum(o['customer'] == 2 for o in ORDERS) == 10 and sum(o['kitchen'] == 1 for o in ORDERS) == 25
assert ORDERS[0]['customer'] == 1 and ORDERS[1]['customer'] == 2


def idor():
    two_ways('idor', 'Bola (customer 2) changes /orders/2 to /orders/1',
             ('role check only', RED, ['logged in? yes', 'customers may read orders? yes', '200: Ada\'s order, 1 Allen Avenue']),
             ('role and ownership', GREEN, ['logged in? yes', 'customers may read orders? yes', 'order 1 is Bola\'s? no → 404']))


def status_path():
    graph('status-path', 'Which refusal to send', f'''
      req [label="request", fillcolor="{FILL['client']}"];
      who [label="who is it?"]; see [label="may they see\\nthis record?"]; act [label="may they do\\nthis action?"];
      r401 [label="401", fillcolor="{FILL['bad']}"]; r404 [label="404", fillcolor="{FILL['bad']}"];
      r403 [label="403", fillcolor="{FILL['bad']}"]; ok [label="200", fillcolor="{FILL['ok']}"];
      req -> who; who -> r401 [label="nobody"]; who -> see [label="known"];
      see -> r404 [label="no"]; see -> act [label="yes"]; act -> r403 [label="no"]; act -> ok [label="yes"];''')


MIN = 60_000


def can(u, action, o, now):
    owns = u['role'] == 'customer' and o['customer'] == u['id']
    cooks = u['role'] == 'kitchen' and o['kitchen'] == u.get('kitchen')
    return {'read': owns or cooks or u['role'] in ('support', 'admin'),
            'cancel': owns and o['status'] == 'placed' and now - o['placed'] <= 5 * MIN,
            'markReady': cooks and o['status'] == 'cooking',
            'refund': u['role'] == 'admin' or (u['role'] == 'support' and o['total'] <= 2_000_000)}[action]


def scattered(u, action, o, now):
    return {'read': u['role'] in ('admin', 'support') or o['customer'] == u['id'] or o['kitchen'] == u.get('kitchen'),
            'cancel': u['role'] == 'customer' and o['status'] == 'placed',
            'markReady': u['role'] == 'kitchen' and o['kitchen'] == u.get('kitchen') and o['status'] == 'cooking',
            'refund': u['role'] in ('support', 'admin')}[action]


def matrix():
    users = [('ada', {'id': 1, 'role': 'customer'}), ('bola', {'id': 2, 'role': 'customer'}),
             ('kitchen1', {'id': 91, 'role': 'kitchen', 'kitchen': 1}), ('kitchen2', {'id': 92, 'role': 'kitchen', 'kitchen': 2}),
             ('support', {'id': 80, 'role': 'support'}), ('admin', {'id': 70, 'role': 'admin'})]
    order = {'customer': 1, 'kitchen': 1, 'status': 'placed', 'placed': -3 * MIN, 'total': 3_500_000}
    actions = ['read', 'cancel', 'markReady', 'refund']
    policy = {n: [a for a in actions if can(u, a, order, 0)] for n, u in users}
    assert policy == {'ada': ['read', 'cancel'], 'bola': [], 'kitchen1': ['read'], 'kitchen2': [], 'support': ['read'], 'admin': ['read', 'refund']}
    wrong = [(n, a) for n, u in users for a in actions if scattered(u, a, order, 0) != can(u, a, order, 0)]
    assert wrong == [('bola', 'cancel'), ('support', 'refund')]
    s = Svg(720, 70 + 36 * len(users) + 30, "Who may do what to Ada's order (kitchen 1, placed 3 minutes ago, ₦35,000)")
    for j, a in enumerate(actions):
        s.text(250 + j * 120, 34, a, 12.5, weight='bold')
    for i, (n, u) in enumerate(users):
        y = 46 + i * 36
        s.text(170, y + 19, n, 12.5, anchor='end')
        for j, a in enumerate(actions):
            bad = (n, a) in wrong
            ok = can(u, a, order, 0)
            s.rect(195 + j * 120, y, 110, 28, FILL['bad'] if bad else (FILL['ok'] if ok else '#f3f4f6'), INK, 0.6)
            s.text(250 + j * 120, y + 19, 'scattered: yes' if bad else ('yes' if ok else '-'), 11.5, color=RED if bad else INK)
    s.text(360, 70 + 36 * len(users) + 14, 'red: allowed by the scattered checks, refused by the policy', 11.5, color=MUTED)
    s.save('bau-matrix.svg', OUT)


def guard():
    graph('guard', 'One guard before every handler', f'''
      req [label="request", fillcolor="{FILL['client']}"];
      g [label="guard\\nreads the route's action"]; p [label="policy\\ncan(user, action, order, now)", fillcolor="{FILL['cache']}"];
      none [label="no action named\\n→ 403 for everyone", fillcolor="{FILL['bad']}"];
      no [label="401 / 404 / 403", fillcolor="{FILL['bad']}"]; h [label="handler", fillcolor="{FILL['ok']}"];
      req -> g; g -> none [label="none"]; g -> p [label="action"]; p -> no [label="no"]; p -> h [label="yes"];''')


# ---------------------------------------------------------------- 07-09 OAuth

def oauth_flow():
    seq('oauth-flow', 'Signing in with a provider: the authorization code flow',
        ['browser', 'Mama Put server', 'Naija ID'], [
            ('browser', 'Mama Put server', '1. "Continue with Naija ID"', INK),
            ('Mama Put server', 'browser', 'redirect + cookie: state, verifier, nonce', INK),
            ('browser', 'Naija ID', '2. /authorize?state, nonce, code_challenge', INK),
            ('Naija ID', 'browser', 'Ada logs in, presses Allow → redirect with code, state', INK),
            ('browser', 'Mama Put server', '3. /auth/callback?code&state (state checked)', INK),
            ('Mama Put server', 'Naija ID', '4. POST /token: code, client secret, verifier', GREEN),
            ('Naija ID', 'Mama Put server', 'signed ID token: iss, aud, sub, email, nonce', GREEN),
        ], note='the browser only ever carries the one-time code; the ID token goes server to server')


def pkce():
    verifier = 'dBjftJeZ4CVP-mB92K27uhbUJU1p1r_wW1gFWFOEjXk'
    challenge = base64.urlsafe_b64encode(hashlib.sha256(verifier.encode()).digest()).rstrip(b'=').decode()
    assert challenge == 'E9Melhoa2OwvFrEMTJguCHaoeK1t8URWbuGJSstw-cM'   # the example from RFC 7636
    two_ways('pkce', 'PKCE: the code only works with the verifier that made the challenge',
             ('Mama Put', GREEN, [f'keeps verifier {verifier[:14]}…', f'sends challenge {challenge[:14]}…',
                                  'swap: code + verifier → sha256 matches → token']),
             ('a thief with the code', RED, ['has the code from a log or an app', 'has no verifier',
                                             'swap: code + guess → no match → invalid_grant']))


def token_chain():
    graph('token-chain', "Facebook: the token you keep isn't the one you get", f'''
      code [label="authorization code", fillcolor="{FILL['client']}"];
      short [label="short-lived user token\\nabout 1 hour"]; long [label="long-lived user token\\nabout 60 days\\n(kept as refresh_token)", fillcolor="{FILL['cache']}"];
      page [label="Page token\\nused to post", fillcolor="{FILL['ok']}"];
      bad [label="Page token from the\\nshort token: dies in 1 hour", fillcolor="{FILL['bad']}"];
      code -> short [label="swap"]; short -> long [label="fb_exchange_token"]; long -> page [label="/me/accounts"];
      short -> bad [style=dashed, color="{RED}"];''')


def accounts_table():
    graph('accounts-table', 'Users and their linked sign-ins', f'''
      u [label="users\\nid 1 · ada@mail.ng · password hash", fillcolor="{FILL['db']}"];
      a1 [label="accounts\\nuser 1 · google · g-1", fillcolor="{FILL['svc']}"];
      a2 [label="accounts\\nuser 1 · github · gh-9", fillcolor="{FILL['svc']}"];
      note [label="UNIQUE (provider, provider_account_id)", shape=note, fillcolor="{FILL['cache']}"];
      u -> a1; u -> a2; a2 -> note [style=dotted, arrowhead=none];''')


def link_order():
    graph('link-order', 'Finding the user for a provider sign-in', f'''
      p [label="provider sign-in\\n(provider, sub, email)", fillcolor="{FILL['client']}"];
      s1 [label="1. account with\\nthis provider + sub?"]; s2 [label="2. email verified (=== true)\\nand a user has it?"];
      done [label="that user", fillcolor="{FILL['ok']}"]; link [label="link to that user", fillcolor="{FILL['ok']}"];
      refuse [label="email taken but unverified:\\nsign in, then connect", fillcolor="{FILL['bad']}"]; new [label="3. new user", fillcolor="{FILL['ok']}"];
      p -> s1; s1 -> done [label="yes"]; s1 -> s2 [label="no"]; s2 -> link [label="yes"];
      s2 -> refuse [label="taken, unverified"]; s2 -> new [label="nobody has it"];''', rankdir='TB')


if __name__ == '__main__':
    stored_hash(); salt()
    session_flow(); timeouts()
    jwt_parts(); revoke(); sessions_vs_tokens()
    api_key(); rotation()
    idor(); status_path(); matrix(); guard()
    oauth_flow(); pkce(); token_chain(); accounts_table(); link_order()
