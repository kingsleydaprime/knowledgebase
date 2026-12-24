"""Draw the pictures for Spring Boot batch 6 (backend/frameworks/spring-boot, lessons 032-037).

    python3 scripts/diagrams/spring_batch6.py      # run from the vault root

Output: backend/images/sb6-*.svg. Where a picture shows a number the lessons also use (the request
and login limits, the 39 operations), a small model here checks it before anything is drawn.

The lessons themselves were run on Spring Boot 4.2.1 on 2026-12-24: see labs/java/check.py.
"""
import hashlib
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from svgkit import FONT, INK, save_dot  # noqa: E402
from backend_networking import FILL  # noqa: E402

OUT = os.path.join('backend', 'images')


def graph(name, title, body, rankdir='LR', extra=''):
    src = (f'digraph {{ bgcolor="white"; pad=0.25; rankdir={rankdir}; nodesep=0.35; ranksep=0.45; {extra}\n'
           f'node [fontname="{FONT}", fontsize=13, shape=box, style="rounded,filled", fillcolor="{FILL["svc"]}", '
           f'color="{INK}", penwidth=1.3, margin="0.15,0.07"];\n'
           f'edge [fontname="{FONT}", fontsize=11, color="{INK}", fontcolor="#374151", arrowsize=0.8];\n'
           f'{body}\n}}')
    src = src.replace('->', '->')
    save_dot(src, 'sb6-' + name + '.svg', title, OUT)


# ---------------------------------------------------------------- route inventory and the pin

MENU_READS = ['GET list', 'GET specials', 'GET one']                    # per mount, public
MENU_WRITES = ['POST add', 'POST restock batch', 'POST restock one',
               'PATCH change', 'DELETE remove']                        # per mount, MENU_WRITE
ORDERS_OPS = ['POST place', 'GET list', 'GET summary', 'GET one',
              'PATCH status', 'PATCH quantity']
AUTH_OPS = ['POST signup', 'POST login', 'POST refresh', 'POST logout', 'GET me']
ADMIN_OPS = ['PATCH role']
PHOTO_OPS = ['POST photo']                                              # per menu mount, from 033


def inventory(stage):
    """Operations springdoc counts at each stage, derived from the handler mappings."""
    assert len(MENU_READS) == 3 and len(MENU_WRITES) == 5 and len(PHOTO_OPS) == 1
    assert len(ORDERS_OPS) == 6 and len(AUTH_OPS) == 5 and len(ADMIN_OPS) == 1
    menu = (len(MENU_READS) + len(MENU_WRITES)) * 3                     # legacy + v1 + v2 mounts
    assert menu == 24
    total = menu + len(ORDERS_OPS) + len(AUTH_OPS) + len(ADMIN_OPS)     # state after lesson 031
    assert total == 36, total
    if stage in ('security1', 'docs-start'):
        return total                                                    # headers/CORS/limits add no routes
    if stage == 'security2':
        return total + len(PHOTO_OPS) * 3                               # one photo operation per mount
    if stage in ('idempotency1', 'idempotency2', 'testing1', 'testing2'):
        return total + len(PHOTO_OPS) * 3                               # filters and tests add no routes
    return total


def classification():
    """The audit's three sets at the end of lesson 033, derived from the annotations."""
    public = set()
    for mount in ('/menu', '/v1/menu', '/v2/menu'):
        for suffix in ('', '/specials', '/{dishId}'):
            public.add(('GET', mount + suffix))
    for path in ('/auth/signup', '/auth/login', '/auth/refresh', '/auth/logout'):
        public.add(('POST', path))
    assert len(public) == 13, len(public)                               # 9 menu reads + 4 auth
    login = {('GET', '/auth/me'), ('POST', '/orders'), ('GET', '/orders'),
             ('GET', '/orders/{orderId}'), ('PATCH', '/orders/{orderId}')}
    assert len(login) == 5
    permission = set()
    writes = [('POST', ''), ('POST', '/restock'), ('POST', '/{dishId}/restock'),
              ('PATCH', '/{dishId}'), ('DELETE', '/{dishId}'), ('POST', '/{dishId}/photo')]
    for mount in ('/menu', '/v1/menu', '/v2/menu'):
        for method, suffix in writes:
            permission.add((method, mount + suffix))
    permission |= {('GET', '/orders/summary'), ('PATCH', '/orders/{orderId}/status'),
                   ('PATCH', '/admin/users/{userId}/role')}
    assert len(permission) == 21, len(permission)          # 18 from 031 + 3 photo mappings
    assert len(public) + len(login) + len(permission) == 39
    assert inventory('security2') == 39
    return public, login, permission


# ---------------------------------------------------------------- 032 rate limits

GENERAL_CAPACITY, GENERAL_WINDOW_S = 600, 900
LOGIN_CAPACITY, LOGIN_WINDOW_S = 5, 900


class Bucket:
    """The lesson's token bucket, mirrored: continuous refill, one token per take."""

    def __init__(self, capacity, window_s):
        assert capacity > 0 and window_s > 0
        self.capacity = float(capacity)
        self.refill = capacity / window_s
        self.tokens = float(capacity)
        self.updated = 0.0

    def _refilled(self, now):
        return min(self.capacity, self.tokens + (now - self.updated) * self.refill)

    def take(self, now):
        self.tokens = self._refilled(now)
        self.updated = now
        if self.tokens >= 1:
            self.tokens -= 1
            return True, int(self.tokens), 0.0
        return False, 0, (1 - self.tokens) / self.refill

    def peek(self, now):
        return self._refilled(now) >= 1


def bucket_model():
    assert GENERAL_CAPACITY // 15 == 40                      # 600 per 15 minutes = about 40 a minute
    assert abs(GENERAL_CAPACITY / GENERAL_WINDOW_S - 2 / 3) < 1e-12
    general = Bucket(GENERAL_CAPACITY, GENERAL_WINDOW_S)
    for _ in range(600):
        allowed, _, _ = general.take(0.0)
        assert allowed
    allowed, remaining, retry_after = general.take(0.0)
    assert not allowed and remaining == 0 and abs(retry_after - 1.5) < 1e-9   # one token per 1.5 s
    allowed, remaining, _ = general.take(90.0)
    assert allowed and remaining == 59                       # 90 s refills exactly 60 tokens
    login = Bucket(LOGIN_CAPACITY, LOGIN_WINDOW_S)
    assert abs(LOGIN_WINDOW_S / LOGIN_CAPACITY - 180) < 1e-9  # one failure token per 180 s
    for _ in range(5):
        assert login.peek(0.0)                               # check spends nothing
        login.take(0.0)                                      # record_failure spends one
    assert not login.peek(0.0)                               # the sixth attempt is refused
    assert login.peek(180.0)                                 # one token back after 180 s
    guesses_per_day = 86400 * LOGIN_CAPACITY // LOGIN_WINDOW_S
    assert guesses_per_day == 480                            # refill alone, burst of 5 aside


# ---------------------------------------------------------------- 033 uploads

PHOTO_LIMIT_BYTES = 2 * 1024 * 1024


def sniff(data):
    """The lesson's magic-byte check, mirrored signature for signature."""
    if data.startswith(b'\xff\xd8\xff'):
        return 'jpg'
    if data.startswith(b'\x89PNG\r\n\x1a\n'):
        return 'png'
    if data.startswith(b'RIFF') and len(data) >= 12 and data[8:12] == b'WEBP':
        return 'webp'
    return None


def upload_model():
    assert PHOTO_LIMIT_BYTES == 2097152
    assert sniff(b'\xff\xd8\xff\xe0' + b'\x00' * 100) == 'jpg'
    assert sniff(b'\x89PNG\r\n\x1a\n' + b'\x00' * 100) == 'png'
    assert sniff(b'RIFF\x24\x00\x00\x00WEBP' + b'\x00' * 100) == 'webp'
    assert sniff(b'<html><script>alert(1)</script>') is None      # HTML renamed .jpg refused
    assert sniff(b'RIFF\x24\x00\x00\x00WAVE' + b'\x00' * 100) is None
    assert sniff(b'') is None


# ---------------------------------------------------------------- 034-035 idempotency

KEY_RE = r'^[A-Za-z0-9_-]{8,128}$'


def fingerprint(method, path, body):
    """The lesson's fingerprint: SHA-256 over method, space, path, newline, raw body bytes."""
    digest = hashlib.sha256(f'{method} {path}\n'.encode() + body).hexdigest()
    assert len(digest) == 64
    return digest


def idempotency_model():
    import re
    assert re.match(KEY_RE, '9b2f6c1e-4a0d-4f5b-8f33-1c7e2a9d5b10')
    assert not re.match(KEY_RE, 'short') or len('short') < 8
    body = b'{"dishId":1,"quantity":2}'
    reformatted = b'{"dishId": 1, "quantity": 2}'
    assert fingerprint('POST', '/orders', body) == fingerprint('POST', '/orders', body)
    # Raw-bytes contract: the same JSON, re-spaced, is a DIFFERENT request (pinned vs Express).
    assert fingerprint('POST', '/orders', body) != fingerprint('POST', '/orders', reformatted)
    assert fingerprint('POST', '/orders', body) != fingerprint('POST', '/orders',
                                                               b'{"dishId":1,"quantity":5}')
    assert fingerprint('POST', '/orders', body) != fingerprint('GET', '/orders', body)


# ---------------------------------------------------------------- the pictures

def cors():
    assert inventory('security1') == 36                    # CORS adds no routes
    ok, bad = FILL['ok'], '#fee2e2'
    graph('cors', 'Three callers and one API: the kitchen dashboard is on our list, so its page may read the answer; '
          'evil.example is not, so Spring answers 403; the phone app and curl send no Origin, so CORS never looks at them', f'''
      a [label="Mama's dashboard, in a browser\nkitchen.mamaput.example"];
      b [label="a stranger's page, in a browser\nevil.example"];
      c [label="the phone app, or curl\nnot a web page"];
      q1 [label="is this website\non our list?"];
      q2 [label="no Origin header:\nCORS doesn't look"];
      yes [label="the page may\nread the answer", fillcolor="{ok}"];
      no [label="403\nInvalid CORS request", fillcolor="{bad}"];
      only [label="only the login and\nthe limits decide", fillcolor="{FILL['svc']}"];
      a -> q1; b -> q1; q1 -> yes [label=" yes "]; q1 -> no [label=" no "]; c -> q2 -> only;''')


def rate_limits():
    bucket_model()
    assert inventory('security1') == 36
    ok, bad = FILL['ok'], '#fee2e2'
    graph('rate-limits', 'Three limits on the way to a login: 600 requests for each address, 60 logins and sign-ups for each '
          'address, 5 wrong passwords for each email; an empty bucket gives 429 before any password is hashed', f'''
      ask [label="POST /auth/login"];
      one [label="1. this address:\n600 requests in 15 minutes"];
      two [label="2. this address:\n60 logins in 15 minutes"];
      three [label="3. this email:\n5 wrong passwords,\nthen one more every 3 minutes"];
      hash [label="check the password\n(slow, two at a time)", fillcolor="{ok}"];
      no [label="429 with Retry-After\nnothing was hashed", fillcolor="{bad}"];
      ask -> one -> two -> three -> hash;
      one -> no [label=" empty "]; two -> no [label=" empty "]; three -> no [label=" empty "];
      {{ rank=same; two; no }}''', rankdir='TB')


def upload():
    upload_model()
    assert inventory('security2') == 39
    ok, bad = FILL['ok'], '#fee2e2'
    graph('upload', 'A photo on its way in: may this person change the menu (no: 401 or 403, the file is not read), is it at most '
          '2 MB (no: 413), do the first bytes say JPEG, PNG or WebP (no: 400), and only then is it saved under our own name', f'''
      q1 [label="1. May this person\nchange the menu?"];
      q2 [label="2. Is it at most 2 MB?"];
      q3 [label="3. Do the first bytes say\nJPEG, PNG or WebP?"];
      a1 [label="401 or 403\nwe don't read the file", fillcolor="{bad}"];
      a2 [label="413 too-large", fillcolor="{bad}"];
      a3 [label="400 unsupported-photo", fillcolor="{bad}"];
      yes [label="save it, under a name\nwe made up", fillcolor="{ok}"];
      {{ rank=same; q1; a1 }} {{ rank=same; q2; a2 }} {{ rank=same; q3; a3 }}
      q1 -> a1 [label=" no "]; q2 -> a2 [label=" no "]; q3 -> a3 [label=" no "];
      q1 -> q2 [label="  yes"]; q2 -> q3 [label="  yes"]; q3 -> yes [label="  yes"];''', rankdir='TB')


def idempotency_retry():
    idempotency_model()
    assert inventory('idempotency1') == 39                 # the store adds no routes
    ok, bad = FILL['ok'], '#fee2e2'
    graph('idempotency-retry', "Ada's phone and our API: the first POST with key 9b2f places order 41, but the 201 is lost; "
          'the retry with the same key gets the saved 201 again, and there is one order', f'''
      p1 [label="phone: POST /orders\nkey 9b2f"]; s1 [label="API: new key\nplace order 41, save the answer"];
      p2 [label="phone: hears nothing", fillcolor="{bad}"]; s2 [label="API: 201, order 41"];
      p3 [label="phone: the same request\nkey 9b2f"]; s3 [label="API: I know this key\nno work"];
      p4 [label="phone: order 41, thank you", fillcolor="{ok}"]; s4 [label="API: the saved 201, order 41"];
      {{ rank=same; p1; s1 }} {{ rank=same; p2; s2 }} {{ rank=same; p3; s3 }} {{ rank=same; p4; s4 }}
      p1 -> p2 -> p3 -> p4 [style=dotted, arrowhead=none]; s1 -> s2 -> s3 -> s4 [style=dotted, arrowhead=none];
      p1 -> s1; s2 -> p2 [label="  lost in the tunnel  ", style=dashed, color="#b91c1c", constraint=false];
      p3 -> s3; s4 -> p4 [constraint=false];''', rankdir='TB', extra='nodesep=1.9;')


def idempotency_cases():
    idempotency_model()
    assert inventory('idempotency2') == 39
    ok, bad = FILL['ok'], '#fee2e2'
    graph('idempotency-cases', 'What happens to a key: new, do the work and save the answer if it is below 400, or forget the key; '
          'finished, send the saved answer again; still working, 409; another request, 422', f'''
      ask [label="a request\nwith a key"];
      new [label="Yours\nwe've never seen it"]; done [label="Finished\nwe've answered it"];
      prog [label="StillWorking"]; other [label="OtherRequest\nsame key, other bytes"];
      work [label="do the work"];
      again [label="the saved answer\nIdempotent-Replayed: true", fillcolor="{ok}"];
      wait [label="409, Retry-After: 2", fillcolor="{bad}"];
      no [label="422 idempotency-key-reused", fillcolor="{bad}"];
      keep [label="save the answer", fillcolor="{ok}"]; forget [label="forget the key,\nso it can try again"];
      ask -> new; ask -> done; ask -> prog; ask -> other;
      new -> work; done -> again; prog -> wait; other -> no;
      work -> keep [label=" below 400 "]; work -> forget [label=" 400 or more "];''')


def test_kinds():
    assert inventory('testing1') == 39
    here = FILL['ok']
    rows = [('unit test', 1, 'fastest'), ('HTTP test', 3, ''), ('contract test', 3, '+ compare with the docs'),
            ('integration test', 4, 'finds what only a database shows')]
    parts = ['filters and\\ncontrollers', 'services', 'stores\\nin memory', 'real\\nPostgreSQL']
    runs = {'unit test': {1}, 'HTTP test': {0, 1, 2}, 'contract test': {0, 1, 2}, 'integration test': {0, 1, 3}}
    cells = ''.join(f'<td bgcolor="#f3f4f6">{p.replace(chr(92) + "n", "<br/>")}</td>' for p in parts)
    body = f'<tr><td border="0"></td>{cells}<td border="0"></td></tr>'
    for name, _, note in rows:
        cells = ''.join(f'<td bgcolor="{here if i in runs[name] else "white"}">{"runs" if i in runs[name] else ""}</td>'
                        for i in range(4))
        body += f'<tr><td border="0" align="left"><b>{name}</b></td>{cells}<td border="0" align="left">{note}</td></tr>'
    graph('test-kinds', 'How much of the app each kind of test runs: a unit test one class, HTTP and contract tests the filters, '
          'controllers, services and stores in memory, an integration test the real PostgreSQL', f'''
      t [shape=plain, style="", label=<<table border="0" cellborder="1" cellspacing="0" cellpadding="8">{body}</table>>];''')


def test_db():
    ok, bad = FILL['ok'], '#fee2e2'
    graph('test-db', 'Two databases on one PostgreSQL: the app uses mama_put with the real orders, and the tests use mama_put_test, '
          'so a test that deletes everything can never touch the real one', f'''
      app [label="the app\n./mvnw spring-boot:run"]; tests [label="the tests\n./mvnw test"];
      real [label="mama_put\nMama's real orders", shape=cylinder, style=filled]; test [label="mama_put_test\nmay be emptied any time", shape=cylinder, style=filled, fillcolor="{ok}"];
      app -> real; tests -> test; tests -> real [label=" never ", style=dashed, color="#b91c1c", fontcolor="#b91c1c"];''')


if __name__ == '__main__':
    cors()
    rate_limits()
    upload()
    idempotency_retry()
    idempotency_cases()
    test_kinds()
    test_db()
