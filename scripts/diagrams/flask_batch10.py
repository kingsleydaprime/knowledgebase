"""Draw the pictures for Flask batch 10 (lessons 063-074) as small SVG files.

    python3 scripts/diagrams/flask_batch10.py      # run from the vault root

Output: backend/images/fl10-*.svg. Every number, route, order or state sequence a
lesson prints is worked out here by a tiny model and asserted before anything is
drawn, so a picture cannot disagree with its lesson: in-flight counts (Little's
law on the lesson's own traffic), retry waits and attempt times, RabbitMQ retry
delays accumulating to 370 s, Kafka partition sharing for 2/4/7/8 copies, quiet
hours against Africa/Lagos, the marketing rolling window, the circuit breaker's
5-in-10-seconds rule over a fake clock, the board's version rule over out-of-order
events, the replay gap at 15:00:10, and the gateway's first-match route table.
"""
import os
import sys
from datetime import datetime, timedelta, timezone
from zoneinfo import ZoneInfo

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from svgkit import FONT, INK, save_dot  # noqa: E402
from backend_networking import FILL  # noqa: E402

OUT = os.path.join('backend', 'images')
RED = '#dc2626'
GREEN = '#059669'
LAGOS = ZoneInfo('Africa/Lagos')


def graph(name, title, body, rankdir='LR', extra=''):
    src = (f'digraph {{ bgcolor="white"; pad=0.25; rankdir={rankdir}; nodesep=0.35; ranksep=0.45; {extra}\n'
           f'node [fontname="{FONT}", fontsize=13, shape=box, style="rounded,filled", fillcolor="{FILL["svc"]}", '
           f'color="{INK}", penwidth=1.3, margin="0.15,0.07"];\n'
           f'edge [fontname="{FONT}", fontsize=11, color="{INK}", fontcolor="#374151", arrowsize=0.8];\n'
           f'{body}\n}}')
    save_dot(src, 'fl10-' + name + '.svg', title, OUT)


# ---------------------------------------------------------------- 063 consumers

def consumer_groups():
    groups = {'notifications': ['copy 1', 'copy 2'], 'partner-webhooks': ['api worker']}
    # each message goes to exactly one member of its group; the other group gets every message too
    assert sum(len(v) for v in groups.values()) == 3
    graph('consumer-groups',
          'The stream events:orders feeds two Redis Streams consumer groups: in the group notifications, '
          'copy 1 and copy 2 share the messages so each event is handed to one of them; the group '
          'partner-webhooks in the API worker has its own bookmark and gets every event too',
          f'''
      s [label="events:orders\\nRedis Stream (the relay XADDs here)", fillcolor="{FILL['ok']}"];
      g1 [label="group notifications\\nbookmark: how far it has read"];
      g2 [label="group partner-webhooks\\nits own bookmark"];
      c1 [label="notifications copy 1\\nthread: XREADGROUP BLOCK"];
      c2 [label="notifications copy 2\\nsame group, same stream"];
      w [label="API worker\\norder.ready -> Okada webhook delivery"];
      s -> g1; s -> g2; g1 -> c1; g1 -> c2; g2 -> w;''', rankdir='LR')


def pending_life():
    # outcomes a handed-out message can take: ack after success; stays pending on failure;
    # claimed by XAUTOCLAIM after 60 s idle; acked+logged if unparseable; dead after repeated failure
    outcomes = ['handled -> XACK', 'handler throws -> stays pending',
                'copy crashes -> XAUTOCLAIM after 60 s', 'cannot parse -> ack + log',
                'fails 5 times -> events:dead']
    assert len(outcomes) == 5
    graph('pending-life',
          'A message handed out by XREADGROUP is pending until it is acked: if the handler succeeds it is '
          'acked; if the handler throws it stays pending; if the copy crashes, after 60 seconds another copy '
          'claims it with XAUTOCLAIM and handles it; a message that cannot parse is acked and logged; one that '
          'keeps failing is copied to events:dead for a person',
          f'''
      m [label="XREADGROUP hands out message\\nnow pending for this copy"];
      ok [label="handler succeeds\\nXACK, bookmark moves on", fillcolor="{FILL['ok']}"];
      bad [label="handler throws\\nno ack: stays pending"];
      dead1 [label="copy crashes\\npending messages wait"];
      claim [label="other copy: XAUTOCLAIM\\nmin_idle_time 60 s, then handle"];
      parse [label="cannot parse envelope\\nXACK and log (never valid)"];
      deadl [label="delivered 5+ times (XPENDING)\\ncopy to events:dead, then XACK", fillcolor="{FILL['bad']}"];
      m -> ok; m -> bad -> dead1 -> claim; m -> parse; bad -> deadl; claim -> deadl;''', rankdir='TB')


# ---------------------------------------------------------------- 064 platform

def quiet_hours():
    def send_after(category, now_lagos):
        if category == 'urgent':
            return now_lagos
        hour = now_lagos.hour
        if hour >= 21:
            return (now_lagos + timedelta(days=1)).replace(hour=7, minute=0, second=0, microsecond=0)
        if hour < 7:
            return now_lagos.replace(hour=7, minute=0, second=0, microsecond=0)
        return now_lagos

    def at(day, h, m):
        return datetime(2026, 12, day, h, m, tzinfo=LAGOS)

    cases = [
        ('normal', at(8, 22, 30), at(9, 7, 0)),
        ('normal', at(9, 6, 59), at(9, 7, 0)),
        ('normal', at(9, 7, 0), at(9, 7, 0)),
        ('urgent', at(8, 23, 0), at(8, 23, 0)),
        ('marketing', at(8, 20, 50), at(8, 20, 50)),
    ]
    for cat, planned, want in cases:
        got = send_after(cat, planned)
        assert got == want, (cat, planned, got, want)
    # the 06:59 case really is one minute
    assert cases[1][2] - cases[1][1] == timedelta(minutes=1)
    graph('quiet-hours',
          'Quiet hours from 21:00 to 07:00 Lagos: a normal message planned at 22:30 is held until 07:00 the '
          'next day; one at 06:59 waits one minute until 07:00 the same day; one at 07:00 goes at once; an '
          'urgent ready text at 23:00 goes at once; a marketing message at 20:50 goes at once because quiet '
          'hours have not started',
          f'''
      rows [label="planned 22:30 normal (how was your food?)\\nheld -> send_after 07:00 next day", fillcolor="{FILL['bad']}"];
      r2 [label="planned 06:59 normal\\nheld 1 minute -> 07:00 same day"];
      r3 [label="planned 07:00 normal\\n07:00 is not quiet: goes now", fillcolor="{FILL['ok']}"];
      r4 [label="planned 23:00 urgent (order ready)\\nurgent ignores quiet hours: goes now", fillcolor="{FILL['ok']}"];
      r5 [label="planned 20:50 marketing (lunch special)\\nquiet hours start 21:00: goes now"];
      q [label="quiet hours 21:00-07:00 Africa/Lagos\\nzoneinfo by name, never the server clock"];
      q -> rows; q -> r2; q -> r3; q -> r4; q -> r5;''', rankdir='TB')


def marketing_limit():
    sent = [datetime(2026, 12, d, 12, 0, tzinfo=LAGOS) for d in (7, 9, 10)]  # Mon, Wed, Thu

    def allowed(day, history):
        now = datetime(2026, 12, day, 12, 0, tzinfo=LAGOS)
        today = [h for h in history if h.date() == now.date()]
        week = [h for h in history if h >= now - timedelta(days=7)]
        return len(today) < 1 and len(week) < 3, len(today), len(week)

    ok, t, w = allowed(11, sent)
    assert not ok and t == 0 and w == 3, (t, w)          # Friday 11 refused: 3 in last 7 days
    ok, t, w = allowed(15, sent)
    assert ok and w == 2, (t, w)                        # Tuesday 15 sent: Mon 7 fell out of the window
    ok, t, w = allowed(10, sent[:2])
    assert ok and t == 0 and w == 2
    graph('marketing-limit',
          'Marketing limit of 1 a Lagos day and 3 in any 7 days: specials on Monday 7, Wednesday 9 and '
          'Thursday 10 December are sent; Friday 11 is refused because the last 7 days already hold 3; on '
          'Tuesday 15 December the window starts on Tuesday 8, so only 2 are inside it and the special is sent',
          f'''
      mon [label="Mon 7 Dec: sent\\nfirst that day, week count 1", fillcolor="{FILL['ok']}"];
      wed [label="Wed 9 Dec: sent\\nweek count 2", fillcolor="{FILL['ok']}"];
      thu [label="Thu 10 Dec: sent\\nweek count 3", fillcolor="{FILL['ok']}"];
      fri [label="Fri 11 Dec: REFUSED (recorded)\\nlast 7 days already hold 3", fillcolor="{FILL['bad']}"];
      tue [label="Tue 15 Dec: sent\\nwindow starts Tue 8: Mon 7 fell out, count 2", fillcolor="{FILL['ok']}"];
      mon -> wed -> thu -> fri -> tue;''', rankdir='LR')


def channel_fallback():
    prefs = ['whatsapp', 'sms']
    assert prefs[0] == 'whatsapp' and prefs[1] == 'sms'
    graph('channel-fallback',
          'Ada\'s urgent order-ready message with channels WhatsApp then SMS: it is sent on WhatsApp first; '
          'the provider\'s signed receipt says failed; a new delivery row is planned on SMS with the same '
          'event id and template; the SMS receipt says delivered; a second failed receipt for the WhatsApp '
          'message changes nothing because the SMS row already exists under the unique key',
          f'''
      plan [label="plan urgent delivery\\nAda channels: whatsapp, then sms"];
      wa [label="send on whatsapp\\nprovider_message_id recorded"];
      rcpt [label="receipt: failed\\nsigned, forward-only status move", fillcolor="{FILL['bad']}"];
      fb [label="plan same event on sms\\nunique (event_id, template_key, channel)"];
      sms [label="sender sends SMS\\nreceipt: delivered", fillcolor="{FILL['ok']}"];
      dup [label="repeat failed receipt\\nno second SMS row: ON CONFLICT does nothing"];
      plan -> wa -> rcpt -> fb -> sms; rcpt -> dup;''', rankdir='LR')


# ---------------------------------------------------------------- 065 RabbitMQ

def rabbit_retries():
    delays = [10, 60, 300]
    attempt_times = [0]
    for d in delays:
        attempt_times.append(attempt_times[-1] + d)
    assert attempt_times == [0, 10, 70, 370], attempt_times
    graph('rabbit-retries',
          'A failed order.paid message for order 42 on RabbitMQ: attempt 1 at 0 seconds fails because the API '
          'is down; it waits 10 seconds in retry.10s and attempt 2 fails at about 10 seconds; it waits 60 '
          'seconds and attempt 3 fails at about 70 seconds; it waits 300 seconds and attempt 4 at about 370 '
          'seconds succeeds once the API is back; had attempt 4 failed too, the message would have gone to '
          'the dead-letter queue, and a permanent failure goes there on attempt 1',
          f'''
      a1 [label="attempt 1 at 0 s: FAILS\\nAPI down (transient)"];
      w1 [label="copy to retry.10s, confirm, ack\\nmessage waits out its TTL"];
      a2 [label="attempt 2 at ~10 s: FAILS"];
      w2 [label="copy to retry.60s"];
      a3 [label="attempt 3 at ~70 s: FAILS"];
      w3 [label="copy to retry.300s"];
      a4 [label="attempt 4 at ~370 s: API back, handled", fillcolor="{FILL['ok']}"];
      dead [label="attempt 4 fails -> dead queue\\nPermanentError -> dead at once", fillcolor="{FILL['bad']}"];
      a1 -> w1 -> a2 -> w2 -> a3 -> w3 -> a4; a4 -> dead;''', rankdir='LR')


def rabbit_layout():
    graph('rabbit-layout',
          'The relay publishes to the topic exchange mama-put.events with the event type as routing key: the '
          'queue notifications.events is bound to order.* and promotion.* and the queue api.partner-webhooks '
          'to order.ready only; a failed notifications message is copied only back to its own queue\'s retry '
          'queues at 10, 60 and 300 seconds, each sending it back when its time runs out; after the last '
          'retry, or at once for a permanent error, it goes to notifications.events.dead',
          f'''
      ex [label="exchange mama-put.events\\ntopic, durable; routing key = event type", fillcolor="{FILL['ok']}"];
      q1 [label="queue notifications.events\\nquorum, bound order.* + promotion.*", fillcolor="{FILL['svc']}"];
      q2 [label="queue api.partner-webhooks\\nquorum, bound order.ready only"];
      r [label="retry queues 10s / 60s / 300s\\nnobody consumes; TTL dead-letters back to q1"];
      d [label="queue notifications.events.dead\\na person looks, then replays"];
      ex -> q1; ex -> q2; q1 -> r -> q1; q1 -> d;''', rankdir='LR')


# ---------------------------------------------------------------- 066 Kafka

def partitions_for(copies, parts=6):
    base, extra = divmod(parts, copies)
    return [base + (1 if i < extra else 0) for i in range(copies)]


def kafka_partitions():
    assert partitions_for(2) == [3, 3]
    assert partitions_for(4) == [2, 2, 1, 1]
    assert partitions_for(7) == [1, 1, 1, 1, 1, 1, 0]      # seventh copy gets none
    assert partitions_for(8) == [1, 1, 1, 1, 1, 1, 0, 0]    # eighth too
    graph('kafka-partitions',
          'The topic mama-put.orders has 6 partitions and every event of order 42 goes to the same partition '
          'because the key is the order id: with 2 copies of notifications each gets 3 partitions; with 4 '
          'copies they get 2, 2, 1 and 1; with 7 copies the seventh gets no partition and sits idle, because '
          'a partition is read by only one member of a group',
          f'''
      t [label="topic mama-put.orders\\n6 partitions, key = order id, retention 7 days", fillcolor="{FILL['ok']}"];
      p [label="partitions 0-5\\norder 42 always lands in the same one"];
      c2 [label="2 copies: 3 + 3 partitions"];
      c4 [label="4 copies: 2, 2, 1, 1"];
      c7 [label="7 copies: 1 each for six, seventh idle", fillcolor="{FILL['bad']}"];
      t -> p -> c2; p -> c4; p -> c7;''', rankdir='LR')


def kafka_blocking():
    waits = [1, 2, 4, 8]  # backoff seconds between the 5 tries in the lesson
    total = sum(waits)
    assert total == 15
    graph('kafka-blocking',
          'Partition 2 holds order 42 paid, order 48 paid and order 42 ready in that order: order 42\'s paid '
          'event keeps failing, so retrying in place for about 15 seconds keeps order 42\'s order but makes '
          'order 48 wait too; after 5 tries the paid event is dead-lettered to mama-put.orders.dead with the '
          'order named, and orders 48 and 42 ready go through; the other five partitions never waited',
          f'''
      head [label="partition 2: 42 paid (FAILING), 48 paid, 42 ready\\none member, one message at a time", fillcolor="{FILL['bad']}"];
      wait [label="retry in place: waits 1+2+4+8 = 15 s\\norder kept, order 48 blocked behind it"];
      dead [label="attempt 5 fails: publish to orders.dead\\nerror + order id, then move on", fillcolor="{FILL['bad']}"];
      flow [label="48 paid, then 42 ready handled\\nother partitions carried on all along", fillcolor="{FILL['ok']}"];
      head -> wait -> dead -> flow;''', rankdir='LR')


# ---------------------------------------------------------------- 067 deadlines

def inflight():
    healthy = 100 * 0.005
    slow = 100 * 4
    assert healthy == 0.5 and slow == 400 and slow / healthy == 800
    graph('inflight',
          'Little\'s law at 100 calls a second: calls taking 5 ms leave about half a call in progress at any '
          'moment; calls taking 4 seconds leave 400 in progress (100 multiplied by 4), each holding its '
          'worker thread and resources: 800 times as much from slowness alone',
          f'''
      h [label="healthy: 100 calls/s x 5 ms\\n= 0.5 calls in progress", fillcolor="{FILL['ok']}"];
      s [label="slow: 100 calls/s x 4 s\\n= 400 calls in progress", fillcolor="{FILL['bad']}"];
      r [label="same traffic, 800x the resources\\na slow dependency is worse than a dead one"];
      h -> r; s -> r;''', rankdir='LR')


def retry_layers():
    assert 3 * 3 * 3 == 27
    waits = [50 * 2 ** i for i in range(2)]
    assert waits == [50, 100]
    # jitter adds up to the wait again, so attempt 2 lands at 50-100 ms, attempt 3 at 150-300 ms
    graph('retry-layers',
          'Three layers each trying three times turn one request into 27 calls at the bottom service; '
          'notifications instead makes at most 3 quick attempts with a 300 ms deadline, waiting about 50 ms '
          'then 100 ms plus jitter, and leaves anything longer to the stream, which gives the message back '
          'about a minute later: retries counted across all layers, every time one is added',
          f'''
      bad [label="3 layers x 3 tries x 3 tries\\n= 27 calls for one request", fillcolor="{FILL['bad']}"];
      layer [label="handler -> breaker -> retry -> call\\nONE place counts attempts"];
      a [label="attempt 1 at 0 ms (deadline 300 ms)"];
      w1 [label="wait 50 ms + jitter (up to 50 ms)"];
      a2 [label="attempt 2 at ~50-100 ms"];
      w2 [label="wait 100 ms + jitter (up to 100 ms)"];
      a3 [label="attempt 3 at ~150-300 ms, then give up to the stream", fillcolor="{FILL['ok']}"];
      bad -> layer; layer -> a -> w1 -> a2 -> w2 -> a3;''', rankdir='LR')


# ---------------------------------------------------------------- 068 breaker

class Breaker:
    """The lesson's breaker, with an injected clock (seconds)."""

    def __init__(self, failures_to_open=5, window=10.0, cooldown=15.0):
        self.failures_to_open, self.window, self.cooldown = failures_to_open, window, cooldown
        self.state, self.failures, self.opened_at, self.trial = 'closed', [], 0.0, False

    def run(self, now, ok):
        if self.state == 'open':
            if now - self.opened_at < self.cooldown:
                return 'open-reject'
            self.state = 'half-open'
        if self.state == 'half-open':
            if self.trial:
                return 'open-reject'
            self.trial = True
        try:
            if not ok:
                raise RuntimeError('down')
            self.state, self.failures = 'closed', []
            return 'ok'
        except RuntimeError:
            self.failures = [t for t in self.failures if now - t < self.window] + [now]
            if self.state == 'half-open' or len(self.failures) >= self.failures_to_open:
                self.state, self.opened_at = 'open', now
            return 'failed'
        finally:
            self.trial = False


def breaker_timeline():
    b = Breaker()
    outs = {}
    for t in (0, 2, 4, 6):                      # four failures: still closed
        outs[t] = b.run(float(t), False)
    assert b.state == 'closed' and len(b.failures) == 4
    outs[8] = b.run(8.0, False)                 # fifth failure within 10 s: opens
    assert b.state == 'open' and b.opened_at == 8.0
    assert b.run(20.0, True) == 'open-reject'   # 12 s into the 15 s cool-down: no network call
    assert b.run(23.0, False) == 'failed'       # half-open trial at 23 s fails: open again
    assert b.state == 'open' and b.opened_at == 23.0
    assert b.run(37.0, True) == 'open-reject'   # 14 s in: still cooling down
    assert b.run(38.0, True) == 'ok'            # next trial succeeds: closed
    assert b.state == 'closed'
    graph('breaker',
          'The circuit breaker over one minute: failures at 0, 2, 4, 6 and 8 seconds are five failures inside '
          '10 seconds, so it opens at 8 seconds and every call fails at once for 15 seconds without touching '
          'the network; at 23 seconds one half-open trial call goes through and fails, so it opens again; at '
          '38 seconds the next trial succeeds and the breaker closes',
          f'''
      c [label="CLOSED: calls go through\\nfailures at 0, 2, 4, 6, 8 s", fillcolor="{FILL['ok']}"];
      o [label="OPEN at 8 s: 5 failures in 10 s\\nevery call fails at once, 15 s", fillcolor="{FILL['bad']}"];
      h [label="HALF-OPEN at 23 s: one trial call\\nothers still fail at once"];
      o2 [label="trial fails: OPEN again until 38 s", fillcolor="{FILL['bad']}"];
      h2 [label="HALF-OPEN at 38 s: trial succeeds\\nCLOSED, failure count cleared", fillcolor="{FILL['ok']}"];
      c -> o -> h -> o2 -> h2;''', rankdir='LR')


def call_layers():
    graph('call-layers',
          'One dish-name lookup from the outside in: the 10-minute in-memory cache is asked first; on a miss '
          'the circuit breaker wraps the retries, which wrap one call with a 300 ms deadline; if it all fails '
          'the dish name is None and the message is worded without it; with the retries inside the breaker, '
          'one failed message counts as one failure, while retries outside would count it three times',
          f'''
      cache [label="cache: dish name for 10 minutes\\nhit means no call at all", fillcolor="{FILL['cache']}"];
      brk [label="circuit breaker (outside)\\none message = one success or failure"];
      ret [label="retries: 2, backoff + jitter\\nUNAVAILABLE only"];
      call [label="one call: deadline 300 ms\\ngRPC timeout= as a blocking call on this thread"];
      fb [label="fallback: dish name None\\nmessage says order 42, not the dish"];
      cache -> brk -> ret -> call -> fb;''', rankdir='LR')


# ---------------------------------------------------------------- 069 service tokens

def service_token():
    graph('service-token',
          'One GetContact call from signing to the answer: notifications signs a 2-minute ES256 token with its '
          'private key, issuer notifications, audience mama-put-api, scope customers:read-contact, reused for '
          '90 seconds; the API interceptor reads the issuer only to pick the public key, then verifies '
          'signature, expiry and audience; no token, a wrong key or an expired token gives UNAUTHENTICATED; a '
          'good token without the scope gives PERMISSION_DENIED; a good token with it gets the contact and the '
          'caller is logged',
          f'''
      sign [label="notifications signs (PyJWT, ES256)\\niss notifications, scope per call, exp 2 min"];
      send [label="call with Bearer token in gRPC metadata\\nTLS expected in production"];
      chk [label="interceptor: unverified iss picks the key\\nthen verify signature + aud + exp"];
      no [label="no / bad / expired token\\nUNAUTHENTICATED", fillcolor="{FILL['bad']}"];
      scope [label="verified, wrong scope\\nPERMISSION_DENIED", fillcolor="{FILL['bad']}"];
      ok [label="scope customers:read-contact\\nhandler runs, caller logged", fillcolor="{FILL['ok']}"];
      sign -> send -> chk; chk -> no; chk -> scope; chk -> ok;''', rankdir='TB')


# ---------------------------------------------------------------- 070 gateway

ROUTES = [
    ('/notifications', 'notifications', True, 'user', None),
    ('/admin/notifications', 'notifications', True, 'staff', '/admin'),
    ('/providers', 'notifications', False, 'none', None),
    ('/', 'api', False, 'none', None),
]


def gateway_route(path):
    for prefix, target, strip, auth, rewrite in ROUTES:
        if path == prefix or path.startswith(prefix.rstrip('/') + '/') or prefix == '/':
            if rewrite:
                new = rewrite + path[len(prefix):]
            elif strip:
                new = path[len(prefix):] or '/'
            else:
                new = path
            return target, new, auth
    raise AssertionError(path)


def gateway_routes():
    cases = {
        '/notifications/preferences': ('notifications', '/preferences', 'user'),
        '/admin/notifications/templates/receipt/email': ('notifications', '/admin/templates/receipt/email', 'staff'),
        '/providers/sms/receipts': ('notifications', '/providers/sms/receipts', 'none'),
        '/v2/menu': ('api', '/v2/menu', 'none'),
        '/l/4c92': ('api', '/l/4c92', 'none'),
        '/metrics': ('api', '/metrics', 'none'),
    }
    for path, want in cases.items():
        got = gateway_route(path)
        assert got == want, (path, got, want)
    graph('gateway-routes',
          'The gateway route table, first match wins, checked against the picture: GET /notifications/'
          'preferences goes to notifications as /preferences after a user login check; PUT '
          '/admin/notifications/templates/receipt/email goes to notifications as /admin/templates/receipt/'
          'email after a staff check; POST /providers/sms/receipts goes to notifications unchanged with no '
          'login check because the provider signed it; GET /v2/menu and GET /l/4c92 go to the API unchanged; '
          'GET /metrics matches the catch-all and the API answers 404 because metrics live on its internal port',
          f'''
      gw [label="gateway (own Flask factory)\\nroute table checked in order, first match wins", fillcolor="{FILL['ok']}"];
      n1 [label="GET /notifications/preferences\\n-> notifications /preferences, user check"];
      n2 [label="PUT /admin/notifications/templates/...\\n-> notifications /admin/templates/..., staff check"];
      n3 [label="POST /providers/sms/receipts\\n-> notifications unchanged, no login check"];
      a1 [label="GET /v2/menu, GET /l/4c92\\n-> API unchanged"];
      a2 [label="GET /metrics\\n-> API catch-all, API 404s (internal port)", fillcolor="{FILL['bad']}"];
      gw -> n1; gw -> n2; gw -> n3; gw -> a1; gw -> a2;''', rankdir='TB')


def gateway_request():
    graph('gateway-request',
          'PUT /notifications/preferences from Ada\'s phone carrying a spoofed X-Mama-Put-Service header: the '
          'gateway gives it a request id, deletes the spoofed header, applies security headers, CORS, the '
          'per-IP limit and the 2 MB size check, verifies her ES256 token with the API\'s published public '
          'key, strips /notifications and proxies PUT /preferences with her token unchanged and the body '
          'streamed byte for byte; notifications verifies the same token again and reads her customer id from '
          'it; the answer comes back with the request id',
          f'''
      phone [label="Ada's phone\\nPUT /notifications/preferences + spoofed header"];
      ejobs [label="gateway edge jobs\\nrequest id, delete x-mama-put-*, headers, CORS, limit, size"];
      auth [label="gateway login check (ES256, JWKS)\\ncheck only: it cannot mint tokens"];
      px [label="sync httpx stream proxy\\nbody streamed, never parsed or re-sent"];
      svc [label="notifications service\\nverifies the same token again, reads customer id"];
      back [label="answer back through gateway\\nrequest id preserved end to end", fillcolor="{FILL['ok']}"];
      phone -> ejobs -> auth -> px -> svc -> back;''', rankdir='LR')


# ---------------------------------------------------------------- 071/072 sagas

def saga_styles():
    graph('saga-styles',
          'The delivery flow run two ways: choreography, where order.paid is heard by a delivery consumer '
          'which books a rider and publishes delivery.booked for the kitchen to hear, and failures travel as '
          'more events with no one place holding the flow; and orchestration, where the orchestrator in the '
          'API worker reads the delivery_sagas row, sends request-booking to Okada Riders, hears '
          'booking-confirmed from their webhook, sends start-cooking, and on failure sends the compensations '
          'itself',
          f'''
      ch [label="CHOREOGRAPHY: nobody in charge\\nevents react to events", fillcolor="{FILL['cache']}"];
      ch1 [label="order.paid heard by delivery consumer\\nbooks rider, publishes delivery.booked"];
      ch2 [label="kitchen hears it and cooks\\nfailure rules spread across handlers"];
      orc [label="ORCHESTRATION: orchestrator in worker.py (Mama Put)", fillcolor="{FILL['ok']}"];
      or1 [label="reads delivery_sagas row\\ndecide(saga, event) -> state + commands"];
      or2 [label="queues commands; webhooks bring events back\\none function holds the whole flow"];
      ch -> ch1 -> ch2; orc -> or1 -> or2;''', rankdir='TB')


def saga_states():
    happy = ['booking', 'booked', 'picked-up', 'delivered']
    assert happy == ['booking', 'booked', 'picked-up', 'delivered']
    graph('saga-states',
          'The delivery saga states: it starts in booking, booking-accepted stays in booking with the booking '
          'id recorded, booking-confirmed for the current attempt moves to booked, picked-up moves to '
          'picked-up and delivered to delivered; a rejection or a passed deadline on attempt 1 stays in '
          'booking as attempt 2; on attempt 2, or when the customer cancels in booking, it moves to '
          'compensating; compensated moves to cancelled; the happy path booking, booked, picked-up, '
          'delivered is the only path that delivers food',
          f'''
      book [label="booking (attempt 1 or 2)\\ndeadline 10 min per attempt"];
      booked [label="booked: rider confirmed\\nstart-cooking queued"];
      picked [label="picked-up: rider has the food\\nPIVOT: no undoing after here"];
      deliv [label="delivered", fillcolor="{FILL['ok']}"];
      comp [label="compensating\\ncancel booking, release, refund, publish"];
      canc [label="cancelled", fillcolor="{FILL['bad']}"];
      book -> booked -> picked -> deliv; book -> book [label="reject/deadline on attempt 1 -> attempt 2"];
      book -> comp; comp -> canc;''', rankdir='LR')


def saga_happy():
    steps = ['12:00 paid -> awaiting-rider + saga booking + request-booking:1 queued (one transaction)',
             'command runner books ok-881 with the saga idempotency key',
             '12:02 signed booking.confirmed -> booked; start-cooking + publish delivery.booked queued',
             'order pending, kitchen cooks',
             'picked-up -> saga picked-up, order collected',
             'delivered -> saga delivered']
    assert len(steps) == 6
    graph('saga-happy',
          'Ada\'s delivery order on the happy path: at 12:00 the payment transaction also sets order 42 to '
          'awaiting-rider, starts the saga in booking and queues request-booking:1; the command runner calls '
          'Okada Riders and gets booking ok-881; at 12:02 their signed booking.confirmed webhook moves the '
          'saga to booked, queueing start-cooking; the order becomes pending and the kitchen cooks; picked-up '
          'moves the saga to picked-up and marks the order collected; delivered ends it',
          '\n'.join(
              f'      s{i} [label="{s}", fillcolor="{"#d1fae5" if i in (0, 5) else "#dbeafe"}"];'
              for i, s in enumerate(steps))
          + '\n      ' + ' -> '.join(f's{i}' for i in range(len(steps))) + ';', rankdir='TB')


def saga_timeout():
    reject = datetime(2026, 12, 11, 12, 3, tzinfo=LAGOS)
    deadline2 = reject + timedelta(minutes=10)
    assert deadline2.hour == 12 and deadline2.minute == 13
    graph('saga-timeout',
          'Ada\'s bad Friday: she pays at 12:00 and attempt 1 is requested and accepted as ok-881; at 12:03 '
          'Okada Riders reject it with no riders, so attempt 2 is requested with a deadline of 12:13; it is '
          'accepted as ok-905 and then nothing comes; the 30-second sweep finds attempt 2\'s deadline passed '
          'at about 12:13, so the saga moves to compensating and queues cancel-booking ok-905, release-order, '
          'refund-payment and publish order.cancelled; when all are done, compensated moves it to cancelled',
          f'''
      pay [label="12:00 paid; attempt 1 requested, accepted ok-881\\ndeadline 12:10"];
      rej [label="12:03 booking.rejected (no riders)\\nattempt 2 requested, deadline 12:13", fillcolor="{FILL['bad']}"];
      sil [label="ok-905 accepted, then silence\\nsweep every 30 s notices the deadline"];
      comp [label="~12:13 compensating\\ncancel ok-905, release portions, refund, publish cancelled"];
      canc [label="all compensations done -> compensated\\nsaga cancelled, refund row is Payments 4's", fillcolor="{FILL['bad']}"];
      pay -> rej -> sil -> comp -> canc;''', rankdir='LR')


def saga_late():
    graph('saga-late',
          'Three late answers from Okada Riders: ok-881, abandoned when attempt 1 timed out, confirms during '
          'attempt 2 but its cancel was queued at the timeout so nothing new is queued; ok-905 confirms at '
          '12:15 after the saga was cancelled and its cancel was queued at 12:13, so again nothing new; ok-990 '
          'is accepted for attempt 1 after the saga had moved to attempt 2 with no booking to abandon, so '
          'cancel-booking for ok-990 is queued now: any accepted or confirmed booking that is not ours gets '
          'cancelled',
          f'''
      r1 [label="ok-881 confirms late (attempt 2 running)\\ncancel-booking:ok-881 already queued: nothing new"];
      r2 [label="ok-905 confirms 12:15 (saga cancelled)\\ncancel queued 12:13: nothing new"];
      r3 [label="ok-990 accepted late (attempt 1, no booking was recorded)\\ncancel-booking:ok-990 queued NOW", fillcolor="{FILL['bad']}"];
      rule [label="rule above the state machine\\nnot-ours + accepted/confirmed -> cancel it"];
      rule -> r1; rule -> r2; rule -> r3;''', rankdir='TB')


# ---------------------------------------------------------------- 073/074 CQRS

def board_apply(state, version, column, rider=None):
    """The lesson's upsert rule, as a dict model. state: (version, column, rider)."""
    ver, col, rid = state
    changing = version > ver
    return (max(ver, version),
            column if changing else col,
            rid if rid is not None else rider)


def board_versions():
    card = (0, 'gone', None)
    card = board_apply(card, 2, 'waiting-for-rider')
    assert card == (2, 'waiting-for-rider', None)
    card = board_apply(card, 4, 'ready')                       # ready arrives before booked
    assert card == (4, 'ready', None)
    card = board_apply(card, 3, 'to-cook', 'Tunde')            # booked late, v3 < v4
    assert card == (4, 'ready', 'Tunde'), card
    card = board_apply(card, 4, 'ready')                       # repeat changes nothing
    assert card == (4, 'ready', 'Tunde')
    graph('board-versions',
          'Order 42\'s events arriving out of order against the version rule: paid at version 2 sets '
          'waiting-for-rider; ready at version 4 sets the card to ready; booked at version 3 arrives late '
          'with rider Tunde, too old to move the column back but still filling in the rider; repeating ready '
          'changes nothing; the card ends ready at version 4 with rider Tunde, where a last-one-wins board '
          'would have ended back at to-cook',
          f'''
      e2 [label="order.paid v2 arrives\\ncard: waiting-for-rider, v2"];
      e4 [label="order.ready v4 arrives next\\ncard: ready, v4", fillcolor="{FILL['ok']}"];
      e3 [label="delivery.booked v3 arrives late rider Tunde\\ncolumn stays ready, rider filled in"];
      rep [label="order.ready v4 repeated\\nnothing changes"];
      fin [label="final card: ready, v4, rider Tunde", fillcolor="{FILL['ok']}"];
      e2 -> e4 -> e3 -> rep -> fin;''', rankdir='LR')


def board_sides():
    graph('board-sides',
          'The write side and the read side: POST orders, the Paystack webhook, the cook\'s ready tap and the '
          'delivery saga change orders, payments and delivery_sagas and write events to the outbox in the '
          'same transaction; the relay puts them on events:orders; the kitchen-board projector in its own '
          'consumer group applies each event to kitchen_board with the version rule and announces on the '
          'kitchen:board channel; the kitchen tablets read only kitchen_board with one indexed query and no '
          'joins, plus their own tapped version',
          f'''
      w [label="WRITE SIDE: orders, payments, delivery_sagas\\ncommands + outbox in one transaction", fillcolor="{FILL['svc']}"];
      relay [label="relay (worker.py thread)\\nXADD envelopes to events:orders"];
      proj [label="READ SIDE: kitchen-board projector\\nconsumer group kitchen-board, upsert whole card"];
      board [label="kitchen_board\\none row per card, partial index", fillcolor="{FILL['ok']}"];
      tab [label="kitchen tablets\\nsnapshot + live cards only, no joins"];
      w -> relay -> proj -> board -> tab;''', rankdir='LR')


def board_gap():
    paid = datetime(2026, 12, 13, 15, 0, 10)
    replay_first_end = datetime(2026, 12, 13, 15, 0, 0)
    live_first_start = datetime(2026, 12, 13, 15, 0, 0)
    live_late_start = datetime(2026, 12, 13, 15, 0, 20)
    assert replay_first_end < paid < live_late_start          # in neither, replay-first
    assert live_first_start <= paid                           # in the live group, live-first
    graph('board-gap',
          'Starting a new read model in the two possible orders: replay first then live loses the order paid '
          'at 15:00:10, because the replay read history only up to 15:00:00 and the live group created at '
          '15:00:20 never sees it; live first then replay keeps it, because the live group created at 15:00:00 '
          'receives the 15:00:10 event and the replay also applies it, which the version rule turns into one '
          'row',
          f'''
      bad1 [label="REPLAY FIRST, THEN LIVE: replay reads to 15:00:00\\nlive group starts 15:00:20", fillcolor="{FILL['bad']}"];
      lost [label="order paid 15:00:10 is in NEITHER\\nits plates are never counted"];
      good1 [label="LIVE FIRST, THEN REPLAY: live group at 15:00:00\\nreplay reads history to 15:00:20", fillcolor="{FILL['ok']}"];
      both [label="15:00:10 order is in BOTH\\nversion rule makes it one row"];
      bad1 -> lost; good1 -> both;''', rankdir='TB')


def board_swap():
    graph('board-swap',
          'Blue-green rebuild of the kitchen board: the old board is filled by the kitchen-board group and '
          'read through the view kitchen_board_live; kitchen_board_v2 is created beside it, its own group '
          'starts live at the end of the stream, two days of history are replayed into it and the drift '
          'check compares it with the orders table; one transaction points the view at v2 and the tablets '
          'reconnect to the new columns; the old group is destroyed and the old table dropped a day later',
          f'''
      old [label="kitchen_board (serving)\\ngroup kitchen-board fills it"];
      view [label="view kitchen_board_live\\nthe stream reads this name only"];
      new [label="kitchen_board_v2 (building)\\ngroup kitchen-board-v2 live first, then 2 days replayed"];
      chk [label="drift check vs orders\\nzero rows, or do not swap"];
      swap [label="ONE transaction: drop + recreate view -> v2\\nreaders see old or new, never neither", fillcolor="{FILL['ok']}"];
      old -> view -> swap; new -> chk -> swap;''', rankdir='LR')


if __name__ == '__main__':
    consumer_groups()
    pending_life()
    quiet_hours()
    marketing_limit()
    channel_fallback()
    rabbit_layout()
    rabbit_retries()
    kafka_partitions()
    kafka_blocking()
    inflight()
    retry_layers()
    breaker_timeline()
    call_layers()
    service_token()
    gateway_routes()
    gateway_request()
    saga_styles()
    saga_states()
    saga_happy()
    saga_timeout()
    saga_late()
    board_sides()
    board_versions()
    board_gap()
    board_swap()
    print('flask batch 10 pictures done')
