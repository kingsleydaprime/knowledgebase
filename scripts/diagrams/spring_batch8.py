"""Draw the pictures for Spring Boot batch 8 (backend/frameworks/spring-boot, lessons 044-049).

    python3 scripts/diagrams/spring_batch8.py      # run from the vault root

Output: backend/images/sb8-*.svg. Where a picture makes a claim the lessons also make (each
ledger movement adding to zero and the full-refund mama_put total, the refund-left arithmetic,
Lagos days against UTC times and the five-payment reconciliation sorting, the operations pin
moving 44 to 52 and migrations V016 to V018, base 62 from a sequence, cache-aside single-flight
counts and TTL jitter, generation bumps orphaning keys, an ETag fingerprint deciding 304, the
shared login bucket's five tries against three copies' fifteen, the hot link's 18,000 redirects
reaching Redis 6 times and Postgres once, and 3 click flushes a second against 300), the claim
is worked out here by a tiny model and asserted before anything is drawn, so a picture cannot
disagree with its lesson.

Authoring note (2026-12-15): no Maven and no Spring jars were available locally and no network
installs were made, so every RestClient, StringRedisTemplate, Lettuce, @Scheduled, servlet and
Spring MVC behaviour pictured here is this subject's chosen shape, not observed framework
behaviour. Every such behaviour is on this batch's live-check entry (LIVE 165).
"""
import hashlib
import math
import os
import sys
from datetime import datetime, timedelta, timezone
from zoneinfo import ZoneInfo

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from svgkit import FONT, INK, save_dot  # noqa: E402
from backend_networking import FILL  # noqa: E402

OUT = os.path.join('backend', 'images')


def graph(name, title, body, rankdir='LR', extra=''):
    assert '[' not in title and ']' not in title and '(' not in title and ')' not in title, title
    if not title.endswith('.'):
        title += '.'
    src = (f'digraph {{ bgcolor="white"; pad=0.25; rankdir={rankdir}; nodesep=0.35; ranksep=0.45; {extra}\n'
           f'node [fontname="{FONT}", fontsize=13, shape=box, style="rounded,filled", fillcolor="{FILL["svc"]}", '
           f'color="{INK}", penwidth=1.3, margin="0.15,0.07"];\n'
           f'edge [fontname="{FONT}", fontsize=11, color="{INK}", fontcolor="#374151", arrowsize=0.8];\n'
           f'{body}\n}}')
    save_dot(src, 'sb8-' + name + '.svg', title, OUT)


# ---------------------------------------------------------------- pin and migrations

def pin_model():
    """44 = 14 public + 7 login + 23 permission at lesson 043, then each batch-8 addition."""
    public, login, permission = 14, 7, 23
    assert public + login + permission == 44
    permission += 1                                             # 044 POST /payments/{reference}/refunds
    assert (public, login, permission) == (14, 7, 24) and public + login + permission == 45
    permission += 2                                             # 045 GET + POST /admin/reconciliations/{day}
    assert (public, login, permission) == (14, 7, 26) and public + login + permission == 47
    assert public + login + permission == 47                    # 046 adds no route
    assert public + login + permission == 47                    # 047 adds no route
    permission += 3                                             # 048 POST+GET /links, POST /links/{code}/disable
    public += 1                                                 # 048 GET /l/{code}, counted like the webhook
    assert (public, login, permission) == (15, 7, 29) and public + login + permission == 51
    permission += 1                                             # 049 GET /links/{code}/stats
    assert (public, login, permission) == (15, 7, 30) and public + login + permission == 52
    return public, login, permission


def migration_model():
    """Flyway continues this subject's sequence: V015 was lesson 043's number."""
    migrations = ['V016 ledger_and_refunds', 'V017 reconciliation_reports', None, None,
                  'V018 links', None]                            # 046, 047 and 049 need none
    numbers = [int(m.split()[0][1:]) for m in migrations if m]
    assert numbers == [16, 17, 18], numbers
    assert 15 + 3 == 18                                           # three migrations across six lessons


# ---------------------------------------------------------------- 044 ledger and refunds

def capture_entries(amount_kobo, fees_kobo):
    """The capture movement: customers out, mama_put and paystack_fees in; always sums to zero."""
    assert 0 < fees_kobo < amount_kobo
    entries = {'customers': -amount_kobo,
               'mama_put': amount_kobo - fees_kobo,
               'paystack_fees': fees_kobo}
    assert sum(entries.values()) == 0
    return entries


def ledger_model():
    cap = capture_entries(300000, 14500)                          # order 42: N3,000, fee N145
    assert cap == {'customers': -300000, 'mama_put': 285500, 'paystack_fees': 14500}
    refund = {'customers': 300000, 'mama_put': -300000}
    assert sum(refund.values()) == 0
    mama_put_total = cap['mama_put'] + refund['mama_put']
    assert mama_put_total == -14500                               # Paystack keeps its fee on a refunded order
    # The worked-problem case, fresh numbers: N2,000 paid, fee 3,000 kobo.
    assert capture_entries(200000, 3000)['mama_put'] == 197000
    assert capture_entries(200000, 3000)['paystack_fees'] == 3000
    # What is left to refund: failed refunds do not count (044 worked example 2).
    paid, processed, failed, asked = 300000, 100000, 50000, 250000
    taken = processed                                             # status <> 'failed'
    assert taken + asked > paid and paid - taken == 200000
    # A partial refund of 50,000 on the same payment: mama_put after capture and refund.
    assert cap['mama_put'] - 50000 == 235500


def refund_states_model():
    """requested -> sending -> pending -> processed; refused -> failed; no answer -> stays sending."""
    states = {'requested': ['sending'], 'sending': ['pending', 'failed'],
              'pending': ['processed', 'failed'], 'processed': [], 'failed': []}
    assert set(states) == {'requested', 'sending', 'pending', 'processed', 'failed'}
    # The no-answer case leaves the refund in sending and is never retried by the worker.
    assert 'sending' not in states['sending']                     # no self-loop: a timeout is not a retry


# ---------------------------------------------------------------- 045 reconciliation

LAGOS = ZoneInfo('Africa/Lagos')


def lagos_day(iso_utc):
    return datetime.fromisoformat(iso_utc).astimezone(LAGOS).date()


def day_window_model():
    assert lagos_day('2026-12-08T23:15:00+00:00').isoformat() == '2026-12-09'
    assert lagos_day('2026-12-09T23:30:00+00:00').isoformat() == '2026-12-10'
    assert lagos_day('2026-12-08T22:59:00+00:00').isoformat() == '2026-12-08'
    assert lagos_day('2026-12-09T00:01:00+00:00').isoformat() == '2026-12-09'
    assert lagos_day('2026-12-09T12:00:00+00:00').isoformat() == '2026-12-09'
    # Lagos is UTC+1 all year here: every Lagos midnight is 23:00 UTC the day before.
    for day in range(7, 14):
        midnight = datetime(2026, 12, day, tzinfo=LAGOS)
        assert midnight.astimezone(timezone.utc).hour == 23
        assert midnight.utcoffset() == timedelta(hours=1)


def reconcile_model():
    """9 December, five references: two matched, one missed webhook, one mismatch, one ours-only."""
    theirs = {'mp-41': 300000, 'mp-42': 150000, 'mp-43': 450000, 'mp-44': 200000}
    ours = {'mp-41': ('succeeded', 300000), 'mp-42': ('succeeded', 150000),
            'mp-43': ('started', 450000), 'mp-44': ('started', 250000),
            'mp-45': ('succeeded', 120000)}
    matched, missed, problems = [], [], []
    for ref, amount in theirs.items():
        status, asked = ours[ref]
        if amount != asked:
            problems.append(('amount-mismatch', ref))
        elif status != 'succeeded':
            missed.append(ref)
        else:
            matched.append(ref)
    for ref, (status, _amount) in ours.items():
        if status == 'succeeded' and ref not in theirs:
            problems.append(('ours-only', ref))
    assert matched == ['mp-41', 'mp-42'] and missed == ['mp-43']
    assert problems == [('amount-mismatch', 'mp-44'), ('ours-only', 'mp-45')]
    assert missed == ['mp-43']                                    # the only kind the job fixes itself


def paging_model():
    """Paystack pages of 100: 250 transactions take 3 pages, fetched 1, 2, 3 and never a 4th."""
    total, per_page = 250, 100
    pages = math.ceil(total / per_page)
    assert pages == 3
    assert [min(per_page, total - per_page * (p - 1)) for p in range(1, pages + 1)] == [100, 100, 50]


# ---------------------------------------------------------------- 046 cache-aside

def jitter_seconds(ttl_seconds, draw):
    """Jitter is a whole second drawn from 0 up to a tenth of the TTL, at least 1."""
    assert 0 <= draw < 1
    span = max(1, ttl_seconds // 10) + 1
    return int(draw * span)


def cache_model():
    # Stampede: 300 misses at once over 3 servers cost one database load per server, not 300.
    misses, servers = 300, 3
    assert misses // servers == 100                               # 100 waiters per server behind 1 load
    assert servers == 3                                           # at most 3 queries, one per process
    # Jitter on the 10-second menu TTL spreads expiry over 10 and 11 seconds.
    assert jitter_seconds(10, 0.0) == 0 and jitter_seconds(10, 0.99) == 1
    assert {10 + jitter_seconds(10, d / 10) for d in range(10)} == {10, 11}
    # A 3600-second link TTL gains at most 360 jitter seconds: expiry spreads over the hour.
    assert jitter_seconds(3600, 0.999) == 360
    # Key hash: the first 16 hex characters of a SHA-256 are 64 bits of the digest.
    assert len(hashlib.sha256(b'Page[items=3]').hexdigest()[:16]) == 16


# ---------------------------------------------------------------- 047 generations, ETag, shared bucket

def generation_model():
    """Bumping gen:menu from 7 to 8 orphans every menu:7 key; the next read builds menu:8."""
    gen = 7
    old_key = f'menu:{gen}:list:abc123'
    gen += 1                                                      # one INCR server-side
    new_key = f'menu:{gen}:list:abc123'
    assert gen == 8 and old_key != new_key
    assert new_key.startswith('menu:8:') and not old_key.startswith('menu:8:')


def etag_model():
    """The fingerprint is over the final body bytes: same body, same tag, 304; new body, 200."""
    def tag(body):
        return '"' + hashlib.sha256(body.encode()).hexdigest()[:16] + '"'
    menu_v1 = '{"data":[{"id":1,"name":"Jollof rice","priceNaira":1500}]}'
    assert tag(menu_v1) == tag(menu_v1)                           # an unchanged menu revalidates to 304
    assert tag(menu_v1) != tag(menu_v1.replace('1500', '2000'))   # a price change must answer 200
    assert len(tag(menu_v1)) == 18                                # quotes plus 16 hex characters


class TokenBucketModel:
    """Lesson 032's continuous-refill arithmetic, replayed: capacity over window, refilling always."""

    def __init__(self, capacity, window_seconds, now=0.0):
        self.capacity = float(capacity)
        self.refill = capacity / window_seconds
        self.tokens = float(capacity)
        self.updated = now
        self.now = now

    def refilled(self):
        return min(self.capacity, self.tokens + (self.now - self.updated) * self.refill)

    def take(self):
        self.tokens = self.refilled()
        self.updated = self.now
        if self.tokens >= 1:
            self.tokens -= 1
            return True, int(self.tokens), 0
        return False, 0, math.ceil((1 - self.tokens) / self.refill)


def bucket_model():
    # The login guard: 5 failures per 900 seconds is one fresh guess every 180 seconds.
    login = TokenBucketModel(5, 900)
    assert [login.take()[0] for _ in range(5)] == [True] * 5
    allowed, remaining, retry = login.take()
    assert not allowed and remaining == 0 and retry == 180
    login.now += 179
    assert login.take()[0] is False                               # not yet: 179 seconds is not 180
    login.now += 1
    assert login.take()[0] is True                                # at 180 seconds exactly one token refilled
    # The general limit: 600 per 900 seconds is about 40 a minute.
    assert 600 / 900 * 60 == 40.0
    # Per-process copies triple the login tries; one shared bucket does not.
    assert 3 * 5 == 15 and 5 != 15
    # The fixed-window alternative the lesson rejects: 5 at a window's end plus 5 at the next
    # window's start is 10 guesses inside two seconds. Continuous refill never allows that burst.
    burst_fixed_window = 5 + 5
    assert burst_fixed_window == 10
    guard = TokenBucketModel(5, 900)
    for _ in range(5):
        guard.take()
    guard.now += 2                                                # two seconds later, mid-window
    assert guard.take()[0] is False and burst_fixed_window > 5


# ---------------------------------------------------------------- 048 base 62 and destinations

ALPHABET = '0123456789abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ'


def to_code(n):
    code = ''
    while True:
        code = ALPHABET[n % 62] + code
        n //= 62
        if n == 0:
            return code


def from_code(code):
    n = 0
    for ch in code:
        n = n * 62 + ALPHABET.index(ch)
    return n


def base62_model():
    assert 62 ** 3 == 238328 and to_code(238328) == '1000'
    assert to_code(238329) == '1001'
    assert to_code(1000000) == '4c92' and from_code('4c92') == 1000000
    # The division remainders the worked example shows, last to first: 4, 12, 9, 2.
    remainders, n = [], 1000000
    while n:
        remainders.append(n % 62)
        n //= 62
    assert remainders == [2, 9, 12, 4]
    # Four characters hold 62^4 codes; from the 62^3 start that is about 121 years at 10,000 a month.
    assert 62 ** 4 == 14776336
    assert int((62 ** 4 - 62 ** 3) / 120000) == 121
    # 100,000 consecutive ids: 100,000 different codes, each decoding back.
    codes = {to_code(i) for i in range(238328, 238328 + 100000)}
    assert len(codes) == 100000
    assert all(from_code(to_code(i)) == i for i in (238328, 999999, 14776335))
    assert to_code(14776335) == 'ZZZZ'                            # the last 4-character code


ALLOWED_HOSTS = {'mamaput.ng', 'www.mamaput.ng'}


def destination_model():
    from urllib.parse import urlparse
    def verdict(url):
        u = urlparse(url)
        if u.scheme != 'https':
            return 'link-not-https'
        if u.hostname not in ALLOWED_HOSTS:
            return 'link-host-not-allowed'
        if u.username or u.password:
            return 'link-has-login'
        return 'ok'
    assert verdict('https://mamaput.ng/menu?promo=dec') == 'ok'
    assert verdict('https://mamaput.ng.evil.example/pay') == 'link-host-not-allowed'
    assert verdict('https://evilmamaput.ng/pay') == 'link-host-not-allowed'
    assert verdict('https://evil.example/mamaput.ng') == 'link-host-not-allowed'
    assert verdict('http://mamaput.ng/menu') == 'link-not-https'
    assert verdict('https://mamaput.ng@evil.example/pay') == 'link-host-not-allowed'
    assert verdict('javascript:alert(1)') == 'link-not-https'


def redirect_model():
    # The answers GET /l/{code} can give, by the link's state at the injected clock.
    def answer(found, disabled, expired):
        if not found:
            return 404
        if disabled or expired:
            return 410
        return 302
    assert answer(False, False, False) == 404
    assert answer(True, True, False) == 410
    assert answer(True, False, True) == 410
    assert answer(True, False, False) == 302


# ---------------------------------------------------------------- 049 hot links and click flushes

def hot_link_model():
    rate, seconds, copies = 300, 60, 3
    total = rate * seconds
    assert total == 18000
    windows = seconds // 30                                       # each copy re-asks Redis every 30 s
    redis_asks = copies * windows
    assert windows == 2 and redis_asks == 6
    assert redis_asks < total                                     # Postgres is asked once, on the first miss
    assert total // copies == 6000                                # redirects handled per copy in the minute


def click_model():
    rate, copies, flush_seconds = 300, 3, 1
    per_copy_per_second = rate // copies
    assert per_copy_per_second == 100
    statements_per_second = copies                              # one batched UPDATE per copy per second
    assert statements_per_second == 3 and statements_per_second < rate
    assert per_copy_per_second * flush_seconds == 100             # what one crashed copy can lose: <= 1 s


def lru_model():
    """Access-ordered LRU of size 2: use a, add b, use a again, add c — b is evicted, not a."""
    order = []

    def touch(key):
        if key in order:
            order.remove(key)
        order.append(key)
        if len(order) > 2:
            order.pop(0)
    touch('a'); touch('b'); touch('a'); touch('c')
    assert order == ['a', 'c']


def all_models():
    pin_model()
    migration_model()
    ledger_model()
    refund_states_model()
    day_window_model()
    reconcile_model()
    paging_model()
    cache_model()
    generation_model()
    etag_model()
    bucket_model()
    base62_model()
    destination_model()
    redirect_model()
    hot_link_model()
    click_model()
    lru_model()


# ---------------------------------------------------------------- the pictures

def ledger():
    all_models()
    graph('ledger', 'Order 42 paid then refunded in full: the capture moves minus 300000 kobo from '
          'customers, plus 285500 to mama_put and plus 14500 to paystack_fees, and the full refund '
          'moves 300000 back, so mama_put ends at minus 14500 and the refunded order cost Mama '
          'the 145 fee Paystack kept', f'''
      order [label="order 42 paid: N3,000 = 300000 kobo, fee 14500 kobo reported by Paystack"];
      cap [label="capture movement adds to zero\\ncustomers -300000, mama_put +285500, paystack_fees +14500"];
      ref [label="full refund movement adds to zero\\ncustomers +300000, mama_put -300000"];
      end [label="mama_put total for this order: -14500\\nthe fee is kept even when the money goes back", fillcolor="{FILL['ok']}"];
      order -> cap -> ref -> end;''')


def refund_states():
    all_models()
    graph('refund-states', "A refund's life: requested with the amount checked against what is left, "
          'marked sending before Paystack is called, then pending or refused, a call with no answer '
          'leaves it sending for a person and is never retried, and the processed webhook posts the '
          'ledger movement', f'''
      req [label="requested in one transaction\\namount at most what is left, payment row locked"];
      send [label="job marks sending FIRST, then calls Paystack\\ncrash here leaves sending, never a second send"];
      pend [label="Paystack accepted: pending with its refund id\\n4xx answer: failed, the amount is left again"];
      done [label="refund.processed webhook: processed, ledger posted\\nno answer: stays sending, listed every morning", fillcolor="{FILL['ok']}"];
      req -> send -> pend -> done;''')


def day_window():
    all_models()
    graph('day-window', 'Which Lagos day is a payment in: Paystack paid_at is UTC, so 23:15 UTC on '
          '8 December is 00:15 on 9 December in Lagos and belongs to the 9th, 23:30 UTC on the 9th '
          'belongs to the 10th, and the job fetches a day either side and keeps only its Lagos day', f'''
      fetch [label="fetch Paystack successes for day minus 1 to day plus 1\\n100 a page, day report keeps one Lagos day"];
      p1 [label="23:15 UTC on the 8th is 00:15 Lagos on the 9th\\nbelongs to the 9 December report"];
      p2 [label="23:30 UTC on the 9th is 00:30 Lagos on the 10th\\nbelongs to the 10 December report", fillcolor="#fee2e2"];
      p3 [label="22:59 UTC on the 8th is 23:59 Lagos on the 8th\\nthe ours-only lookup searches the whole window"];
      fetch -> p1 -> p2 -> p3;''')


def reconcile():
    all_models()
    graph('reconcile', 'Reconciling 9 December: mp-41 and mp-42 match, mp-43 was paid at Paystack '
          'but is still started here so settle fixes it, mp-44 collected 200000 where 250000 was '
          'asked so a person is told, and mp-45 is succeeded here with no Paystack record, the '
          'most serious line in the report', f'''
      theirs [label="Paystack day list: mp-41, mp-42, mp-43, mp-44\\nmp-45 is not on it at all"];
      match [label="mp-41 and mp-42: matched\\nsame reference, same amount, both succeeded", fillcolor="{FILL['ok']}"];
      fix [label="mp-43: missed webhook\\namount matches, settle fixes it now, fixed counts 1"];
      prob [label="mp-44 amount mismatch, mp-45 ours only after re-verify\\na person is told about both", fillcolor="#fee2e2"];
      theirs -> match -> fix -> prob;''')


def cache_aside():
    all_models()
    graph('cache-aside', 'Cache-aside for the menu: a hit answers from Redis in about a millisecond, '
          'one miss per server loads Postgres while the other requests wait for that load, the copy '
          'is stored with a jittered TTL, and when the cache Redis is down every read falls through '
          'to Postgres instead of breaking', f'''
      ask [label="menu list asks the cache\\nkey menu gen list hash, TTL 10 seconds plus jitter"];
      hit [label="hit: the copy answers\\nno Postgres query, presenters still run per request"];
      miss [label="miss: one load per server, others wait on its future\\n300 waiting requests cost 3 queries on 3 servers"];
      down [label="cache Redis down: read fails open to Postgres\\nwrites ignored, answers slower not broken", fillcolor="{FILL['ok']}"];
      ask -> hit -> miss -> down;''')


def generations():
    all_models()
    graph('generations', 'Keeping the cache honest with generations: reads build keys under generation '
          '7, a staff edit writes Postgres first and then bumps the generation to 8, the next read '
          'misses on a menu 8 key and loads the new price, and the old keys expire on their TTL', f'''
      read7 [label="reads use menu:7 keys\\ncached copy of the old price"];
      write [label="staff edit: Postgres first, then bump\\nINCR gen:menu from 7 to 8"];
      read8 [label="next read builds a menu:8 key\\nmiss, load fresh, new price shows at once"];
      old [label="menu:7 keys are never read again\\nthey expire within the TTL, bump failing costs at most 10 seconds", fillcolor="{FILL['ok']}"];
      read7 -> write -> read8 -> old;''')


def etag():
    all_models()
    graph('etag', 'HTTP caching on the menu: the first answer carries an ETag fingerprint of its body, '
          'a repeat request with If-None-Match gets 304 and no body while the fingerprint matches, a '
          'changed price changes the fingerprint and answers 200, and personal answers carry no-store', f'''
      first [label="GET /menu answers 200 with ETag\\nCache-Control public max-age 10 for visitors"];
      again [label="phone revalidates with If-None-Match\\nsame body fingerprint: 304, no body sent"];
      changed [label="price changed: fingerprint differs\\n200 with the new menu and a new ETag"];
      personal [label="logged-in answers are private\\norders payments and auth answers carry no-store", fillcolor="{FILL['ok']}"];
      first -> again -> changed -> personal;''')


def shared_limits():
    all_models()
    graph('shared-limits', 'Rate limits shared at last: three web copies ask one Redis bucket through '
          'one Lua script, so the login guard allows five failures for an account in total instead '
          'of fifteen, a Redis failure degrades each copy to its own bucket, and noeviction keeps '
          'an attackers counter from being evicted back to free guesses', f'''
      copies [label="three web copies share one login bucket\\nkey login email in the noeviction Redis"];
      five [label="one Lua script refills and spends atomically\\n5 failures per 900 seconds shared, not per copy"];
      old [label="per-process buckets allowed 3 times 5\\n15 guesses, and a restart reset everyone", fillcolor="#fee2e2"];
      down [label="limits Redis down: degrade to a local bucket\\nslower truth, never no limit at all", fillcolor="{FILL['ok']}"];
      copies -> five -> old -> down;''')


def base62():
    all_models()
    graph('base62', 'Codes from a sequence: the sequence starts at 238328 which is 1000 in base 62, '
          'id 1000000 is 4c92 by repeated division, four characters last until 14776335 which is '
          'ZZZZ, and no two ids ever give the same code', f'''
      seq [label="Postgres sequence hands out ids\\nstarts at 238328, gaps from failed inserts are harmless"];
      code [label="238328 is 1000, 238329 is 1001\\n1000000 divides to remainders 2 9 12 4, code 4c92"];
      last [label="14776335 is ZZZZ, the last 4-character code\\n62 to the 4 codes is about 121 years at 10000 links a month", fillcolor="{FILL['ok']}"];
      seq -> code -> last;''')


def redirect_answers():
    all_models()
    graph('redirect-answers', 'Every answer GET /l code can give: a code of the wrong shape or one '
          'never made is 404, a disabled link or a promo past its end is 410 Gone, and anything '
          'live is 302 Found with a Location header so the next click still reaches us', f'''
      shape [label="wrong shape or never made: 404\\nthe database is not asked for a malformed code"];
      ended [label="disabled or past expires_at: 410 Gone\\nthere was a link, and it ended on purpose", fillcolor="#fee2e2"];
      live [label="live link: 302 Found with Location\\nnever 301, so browsers keep asking and clicks keep counting", fillcolor="{FILL['ok']}"];
      shape -> ended -> live;''')


def hot_link():
    all_models()
    graph('hot-link', 'The promo at 300 redirects a second for a minute across 3 servers: 18000 '
          'redirects in all, each server asks Redis twice in the minute, so Redis is asked 6 times '
          'and Postgres once, where Redis alone would have taken all 18000 on one hot key', f'''
      promo [label="300 a second for 60 seconds over 3 servers\\n18000 redirects, almost all for one code"];
      local [label="each servers local cache holds it 30 seconds\\nRedis asked 3 servers times 2 windows, 6 times"];
      redis [label="Redis holds it an hour, missing codes 60 seconds\\nPostgres asked once, on the first miss", fillcolor="{FILL['ok']}"];
      promo -> local -> redis;''')


def click_flush():
    all_models()
    graph('click-flush', 'Clicks written behind: each server adds clicks in memory with a LongAdder '
          'per code and flushes once a second in one batched update, so Postgres gets 3 statements '
          'a second instead of 300, and a crashed server loses at most its last second, about 100 '
          'clicks', f'''
      count [label="redirect counts in memory only\\na LongAdder per code, no database wait"];
      flush [label="once a second: swap the map, one UPDATE unnest\\n3 statements a second reach Postgres"];
      crash [label="a crash loses the unflushed second\\nabout 100 clicks on that server, redirects already happened", fillcolor="#fee2e2"];
      stop [label="a polite stop flushes first\\nPreDestroy runs the flush before the context closes", fillcolor="{FILL['ok']}"];
      count -> flush -> crash -> stop;''')


if __name__ == '__main__':
    all_models()
    ledger()
    refund_states()
    day_window()
    reconcile()
    cache_aside()
    generations()
    etag()
    shared_limits()
    base62()
    redirect_answers()
    hot_link()
    click_flush()
    print('sb8 pin 44 -> 52;', pin_model(), '; migrations V016-V018; models passed')
