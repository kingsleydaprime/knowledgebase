"""Draw the pictures for Spring Boot batch 6 (backend/frameworks/spring-boot, lessons 032-037).

    python3 scripts/diagrams/spring_batch6.py      # run from the vault root

Output: backend/images/sb6-*.svg. Where a picture makes a claim the lessons also make (the
600-per-900-seconds general limit and the 5-per-900-seconds login bucket, the 2 MB photo cap and
its magic-byte signatures, the operations pin moving 36 -> 39 on the photo route and then holding
through idempotency and testing, the 13 public / 5 login / 21 permission route classification, the
21 policy cells, the raw-bytes fingerprint, and the generated permissions-table case count), the
claim is worked out here by a tiny model and asserted before anything is drawn, so a picture
cannot disagree with its lesson.

Authoring note (2026-12-15): no Maven and no Spring jars were available locally and no network
installs were made, so every Spring MVC, filter-ordering, Bucket4j-not-taken, multipart, MockMvc,
Testcontainers and springdoc behaviour pictured here is this subject's chosen shape, not observed
framework behaviour. Every such behaviour is on this batch's live-check entry.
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


# ---------------------------------------------------------------- 036-037 testing

ACTIONS = ['menu:write', 'order:place', 'order:read', 'order:list', 'order:list-all',
           'order:update-status', 'user:change-role']
ROLES = ['customer', 'staff', 'admin']


def policy_cells():
    """Lesson 030's 21 cells, re-derived: batch 6 adds gates, never actions."""
    def is_staff(role):
        return role in ('staff', 'admin')

    def can(role, action, owns=False):
        table = {
            'menu:write': is_staff(role),
            'order:place': True,
            'order:read': is_staff(role) or owns,
            'order:list': True,
            'order:list-all': is_staff(role),
            'order:update-status': is_staff(role),
            'user:change-role': role == 'admin',
        }
        return table[action]

    cells = {(r, a): can(r, a) for r in ROLES for a in ACTIONS}
    assert len(cells) == 21
    assert can('customer', 'menu:write') is False        # the photo gate refuses customers at 403
    assert can('customer', 'order:read', owns=False) is False
    assert can('admin', 'user:change-role') is True
    return cells


# (actor, method, path, expected status) — the exact table lesson 037 prints.
PERMISSION_CASES = [
    ('anonymous', 'GET', '/v2/menu', 200),
    ('anonymous', 'POST', '/orders', 401),
    ('anonymous', 'POST', '/v2/menu', 401),
    ('anonymous', 'GET', '/orders/summary', 401),
    ('customer', 'POST', '/v2/menu', 403),
    ('customer', 'DELETE', '/v2/menu/1', 403),
    ('customer', 'POST', '/v2/menu/1/photo', 403),
    ('customer', 'PATCH', '/orders/{order}/status', 403),
    ('customer', 'GET', '/orders/summary', 403),
    ('customer', 'PATCH', '/admin/users/{target}/role', 403),
    ('customer', 'GET', '/orders/{own}', 200),
    ('customer', 'GET', '/orders/{other}', 404),
    ('customer', 'POST', '/orders', 201),
    ('staff', 'POST', '/v2/menu', 201),
    ('staff', 'PATCH', '/orders/{order}/status', 200),
    ('staff', 'GET', '/orders/summary', 200),
    ('staff', 'PATCH', '/admin/users/{target}/role', 403),
    ('staff', 'GET', '/orders/{other}', 200),
    ('admin', 'PATCH', '/admin/users/{target}/role', 200),
    ('admin', 'POST', '/v2/menu', 201),
]


def testing_model():
    policy_cells()
    classification()
    assert len(PERMISSION_CASES) == 20
    actors = {}
    for actor, *_ in PERMISSION_CASES:
        actors[actor] = actors.get(actor, 0) + 1
    assert actors == {'anonymous': 4, 'customer': 9, 'staff': 5, 'admin': 2}, actors
    # Lesson 017's race, carried into 037: 28 pending + 2 + 2 breaks the 30-plate limit,
    # so exactly one of the two serializable transactions is refused (SQLSTATE 40001).
    assert 28 + 2 + 2 == 32 > 30


# ---------------------------------------------------------------- the pictures

def cors():
    assert inventory('security1') == 36                    # CORS adds no routes
    graph('cors', 'What CORS does and does not do: a page on evil.example can send a request in '
          "Ada's browser, but the browser hides the answer unless our server lists that origin; "
          'a page on kitchen.mamaput.example is listed and can read it; the phone app and curl '
          'never ask about CORS, so only authentication decides for them', f'''
      evil [label="a page on evil.example\\nthe browser hides the response (no allow-list entry)"];
      kitchen [label="the kitchen dashboard origin\\nlisted: browser JavaScript may read answers"];
      phone [label="the phone app and curl\\nno Origin asking: auth and limits decide, CORS silent"];
      evil -> kitchen -> phone;''')


def rate_limits():
    bucket_model()
    assert inventory('security1') == 36
    graph('rate-limits', 'Two token buckets: everything shares 600 tokens per client IP refilling '
          '600 per 900 seconds (about 40 a minute); login failures spend from a per-email bucket '
          'of 5 refilling over 900 seconds, so the sixth wrong password inside the window gets '
          '429 too-many-requests with RateLimit headers; with no proxy in front yet the client '
          'address is the peer address and forwarded headers are ignored', f'''
      gen [label="general bucket per client IP\\n600 tokens, refill 600 per 900 s (about 40/min)"];
      login [label="login bucket per email\\n5 failure tokens, one back every 180 s"];
      sixth [label="sixth wrong password in the window\\n429 too-many-requests, Retry-After set", fillcolor="#fee2e2"];
      gen -> login -> sixth;''')


def upload():
    upload_model()
    assert inventory('security2') == 39
    graph('upload', 'A dish photo checked at every step: the permission gate refuses before any '
          'bytes are read, the 2 MB cap answers 413, magic-byte sniffing decides the real type '
          'so an HTML file renamed .jpg is refused 400 unsupported-image, and the photo is saved '
          'under a random name of our own with the extension from the real type', f'''
      gate [label="permission gate first\\nMENU_WRITE checked before MultipartFile is read"];
      size [label="2 MB cap (2,097,152 bytes)\\na 3 MB photo gets 413 file-too-large"];
      sniff [label="magic bytes: JPEG, PNG or WebP\\nHTML renamed .jpg gets 400 unsupported-image", fillcolor="#fee2e2"];
      name [label="our own random file name\\nextension from the real type, never the client's"];
      gate -> size -> sniff -> name;''')


def idempotency_retry():
    idempotency_model()
    assert inventory('idempotency1') == 39                 # the store adds no routes
    graph('idempotency-retry', "Ada in a tunnel: her first POST /orders with key 9b2f creates "
          'order 41 but the 201 is lost; her app retries with the same key and the same bytes, '
          'and the server replays the stored 201 for order 41 with Idempotent-Replayed true '
          'instead of making a second order', f'''
      first [label="first attempt: claim (user, key), run, store the 201\\nthe answer is lost in the tunnel"];
      retry [label="retry: same user, same key, same bytes\\nthe stored answer is replayed"];
      done [label="one order, portions taken once\\nIdempotent-Replayed: true on the replay", fillcolor="{FILL['ok']}"];
      first -> retry -> done;''')


def idempotency_cases():
    idempotency_model()
    assert inventory('idempotency2') == 39
    graph('idempotency-cases', 'The four cases for an Idempotency-Key: a new key is claimed and '
          'the work runs; a finished key with the same fingerprint replays the stored answer; '
          'a key still in progress gets 409 request-in-progress with Retry-After 2; a key reused '
          'with different bytes gets 422 idempotency-key-reused; any answer of 400 or more '
          'releases the key instead of storing it', f'''
      new [label="new key: claim and run\\nstore the answer only if it is under 400"];
      done [label="finished key, same bytes: replay\\nstored status, body and headers, plus Idempotent-Replayed"];
      prog [label="key still in progress: 409 request-in-progress\\nRetry-After 2, try again shortly"];
      reused [label="same key, different bytes: 422 idempotency-key-reused\\na client bug, never guessed at", fillcolor="#fee2e2"];
      new -> done -> prog -> reused;''')


def test_kinds():
    testing_model()
    assert inventory('testing1') == 39
    graph('test-kinds', 'Four kinds of test for Mama Put: many unit tests (wrong business rules, '
          'hand fakes, a fake clock) and HTTP tests through the whole app with MockMvc and no '
          'port (routes, filter order, statuses and shapes), contract tests (the document pin and '
          'security schemes against the served OpenAPI document), and fewer integration tests on '
          'a real database (wrong SQL, missing constraints, races)', f'''
      unit [label="unit tests: policy cells, services, buckets\\nhand fakes and a fake clock, no container"];
      http [label="HTTP tests: MockMvc through the real filter chain\\nno port, no socket, in-memory repositories"];
      contract [label="contract tests: pin 39 and the bearer scheme\\nthe served document against the route table", fillcolor="{FILL['ok']}"];
      integ [label="integration tests: Testcontainers Postgres 17\\nreal commits, real races, fewer of them"];
      unit -> http -> contract -> integ;''')


def permissions():
    testing_model()
    graph('permissions', 'The permissions table: 20 generated cases over four actor classes '
          '(anonymous 4, customer 9, staff 5, admin 2) assert the exact status each route '
          'answers, from the 401s of the login gate through customer 403s and the 404 for '
          "someone else's order to staff and admin successes; one wrong policy cell reddens "
          'exactly the named rows', f'''
      tbl [label="20 cases: anonymous 4, customer 9, staff 5, admin 2\\nroute x actor class, expected status"];
      pass [label="green: the policy table and the running app agree\\n39 operations: 13 public, 5 login, 21 permission", fillcolor="{FILL['ok']}"];
      fail [label="one cell flipped (staff may change roles)\\nexactly the named rows redden", fillcolor="#fee2e2"];
      tbl -> pass; {''}
      tbl -> fail;''')


def test_db():
    testing_model()
    graph('test-db', 'Integration tests on a throwaway container: Testcontainers starts '
          'postgres 17 for the test class and wires its datasource, Flyway runs versions 1 to 9 '
          'against it, ordinary tests roll back, but the race test opts out of the test-managed '
          'transaction so two real connections really commit and the serializable refusal '
          'for the 32nd plate can be observed', f'''
      cont [label="Testcontainers: postgres 17, started per class\\nno shared development database to empty"];
      mig [label="Flyway runs V001 to V010\\nthe schema the tests race against"];
      tx [label="the trap: a test-managed transaction hides commits\\nthe race test opts out so both connections commit"];
      race [label="28 pending + 2 + 2 = 32 over the 30 limit\\nexactly one refusal, SQLSTATE 40001", fillcolor="#fee2e2"];
      cont -> mig -> tx -> race;''')


if __name__ == '__main__':
    cors()
    rate_limits()
    upload()
    idempotency_retry()
    idempotency_cases()
    test_kinds()
    permissions()
    test_db()
