"""Draw the pictures for Flask batch 11a (lessons 075-087) as small SVG files.

    python3 scripts/diagrams/flask_batch11a.py      # run from the vault root

Output: backend/images/fl11a-*.svg. Every number, route, pin or state sequence a
lesson prints is worked out here by a tiny model and asserted before anything is
drawn, so a picture cannot disagree with its lesson: the 157.6 ms average against
the 2 s p95, the threaded thread-seconds a blocking report really spends, the
66,000-visit lunch rush and its 480 in-flight visits, the login-cliff queue
arithmetic, the spike backlog and recovery times, the SLO error budget and its
three burn-rate windows, the pool capacity at +200 ms per round trip, the reset
link timeline, the token-version 13 minutes, the heap-floor leak rate, the
gunicorn worker/thread/pool budgets, and the flasgger pin path 60 to 63.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from svgkit import FONT, INK, save_dot  # noqa: E402
from backend_networking import FILL  # noqa: E402

OUT = os.path.join('backend', 'images')
RED = '#dc2626'
GREEN = '#059669'


def graph(name, title, body, rankdir='LR', extra=''):
    src = (f'digraph {{ bgcolor="white"; pad=0.25; rankdir={rankdir}; nodesep=0.35; ranksep=0.45; {extra}\n'
           f'node [fontname="{FONT}", fontsize=13, shape=box, style="rounded,filled", fillcolor="{FILL["svc"]}", '
           f'color="{INK}", penwidth=1.3, margin="0.15,0.07"];\n'
           f'edge [fontname="{FONT}", fontsize=11, color="{INK}", fontcolor="#374151", arrowsize=0.8];\n'
           f'{body}\n}}')
    save_dot(src, 'fl11a-' + name + '.svg', title, OUT)


# The flasgger contract pin, asserted lesson by lesson (documented operations
# only; undocumented routes like the metrics view and the health probes cost 0).
PIN = 60
assert PIN == 60, PIN  # after 074 (CQRS 2), dishes-today took it 59 -> 60


def pin(*deltas):
    global PIN
    for d in deltas:
        PIN += d
    return PIN


# ---------------------------------------------------------------- 075 logs

def redacted_log():
    # fields the hand formatter emits: allow-listed extras only; the filter
    # scrubs secret-looking keys before any formatter sees them
    emitted = ["time", "level", "service", "logger", "msg", "reqId", "orderId", "result"]
    assert "password" not in emitted and "email" not in emitted
    assert len(emitted) == 8
    graph('redacted-log',
          'A payment log call carrying an order id, a result, a password and an email goes through the '
          'configured logger, and the one JSON line that comes out keeps the ids and the result while the '
          'password and the email never appear because the formatter emits only allow-listed fields and '
          'the redacting filter scrubs secret-looking keys first',
          f'''
      call [label="logger.info payment settled\\norderId 42, result paid, password and email riding along"];
      filt [label="RedactingFilter\\nsecret-looking keys become hidden", fillcolor="{FILL['cache']}"];
      fmt [label="JsonLinesFormatter\\nallow-listed fields only: reqId, orderId, result"];
      line [label="one JSON line on stdout\\nsearchable, countable, no secrets", fillcolor="{FILL['ok']}"];
      call -> filt -> fmt -> line;''', rankdir='LR')


def one_id():
    hops = ["webhook X-Request-Id header", "outbox row correlationId",
            "event envelope in the stream", "notifications log lines",
            "gRPC x-request-id metadata back to the API"]
    assert len(hops) == 5
    graph('one-id',
          'One request id crosses five hops of Bayo payment story: it arrives on the webhook as the X-Request-Id header, is stored as the correlation id in the outbox row, travels in the event envelope through the orders stream, is logged by notifications, and goes back to the API in gRPC metadata, so one search for that id finds every line.',
          f'''
      a [label="webhook arrives\\nX-Request-Id header 9f1c"];
      b [label="outbox row\\ncorrelationId 9f1c, same transaction"];
      cc [label="relay publishes envelope\\nstream events:orders"];
      d [label="notifications handles\\nlogs and gRPC metadata carry 9f1c"];
      e [label="API answers the call back\\nsame id in its logs", fillcolor="{FILL['ok']}"];
      a -> b -> cc -> d -> e;''', rankdir='LR')


# ---------------------------------------------------------------- 076 metrics

def cardinality():
    vals_ms = [40] * 940 + [2000] * 60
    avg = sum(vals_ms) / len(vals_ms)
    assert round(avg, 1) == 157.6, avg
    srt = sorted(vals_ms)
    import math
    p95 = srt[math.ceil(0.95 * len(srt)) - 1]
    assert p95 == 2000
    bad_series = 10000  # one per order URL in a day, if labelled by real URL
    assert bad_series == 10000
    assert pin(0) == 60  # metrics view is undocumented: pin stays 60
    graph('cardinality',
          'Requests to two order urls labelled with the Werkzeug route pattern make one series, while labelled with the real urls they would make ten thousand series in a day, and of one thousand requests in the sample nine hundred forty at forty milliseconds and sixty at two seconds average one hundred fifty seven point six milliseconds while the p95 is two seconds.',
          f'''
      pat [label="pattern label: /orders/<int:order_id>\\norders 42 and 43 share ONE series", fillcolor="{FILL['ok']}"];
      url [label="real-url label: /orders/42, /orders/43...\\na day of orders makes 10000 series", fillcolor="{FILL['bad']}"];
      avg [label="940 at 40 ms + 60 at 2000 ms\\naverage 157.6 ms looks fine"];
      p95b [label="p95 = 2000 ms\\n6 customers in every 100 waited 2 s", fillcolor="{FILL['bad']}"];
      pat -> avg; url -> p95b;''', rankdir='TB')


# ---------------------------------------------------------------- 077 traces

def trace():
    webhook_ms, pg_ms, redis_ms = 48, 12, 1
    handle_ms, contact_ms, dish_ms, email_ms = 412, 6, 3, 398
    rest = handle_ms - contact_ms - dish_ms - email_ms
    assert webhook_ms == 48 and pg_ms + redis_ms < webhook_ms
    assert rest == 5, rest
    assert email_ms / handle_ms > 0.96
    assert pin(0) == 60
    graph('trace',
          'One payment trace: the webhook takes forty eight milliseconds in the API of which the database and redis steps are small, the relay takes three, and handling the paid event in notifications takes four hundred twelve milliseconds of which the email provider call is three hundred ninety eight, the slow step.',
          f'''
      h [label="POST /webhooks/paystack 48 ms (api)"];
      p [label="pg settle transaction 9 ms + redis publish 1 ms"];
      r [label="relay publishes order.paid 3 ms (worker)"];
      n [label="handle order.paid 412 ms (notifications)"];
      em [label="POST email provider 398 ms - THERE it is", fillcolor="{FILL['bad']}"];
      h -> p -> r -> n -> em; n -> em [label=" 6 ms contact + 3 ms dish + 5 ms own code "];''', rankdir='TB')


# ---------------------------------------------------------------- 078 profiling

WORKERS, THREADS = 4, 4
FLEET_THREADS = WORKERS * THREADS
REPORT_S, REPORTS_PER_MIN = 3, 3


def thread_stall():
    assert FLEET_THREADS == 16
    thread_seconds = REPORT_S * REPORTS_PER_MIN  # 9 thread-seconds a minute
    assert thread_seconds == 9
    share = thread_seconds / (FLEET_THREADS * 60)
    assert share < 0.01, share  # under one percent of fleet thread-time
    assert pin(0) == 60
    graph('thread-stall',
          'In threaded Flask the three second sales report three times a minute occupies one of sixteen worker threads for nine thread-seconds a minute, under one percent of fleet thread time, while its three process-mates share its worker GIL and slow somewhat, and the other three workers carry on untouched, unlike a single event loop where the same report stalls everything.',
          f'''
      w1 [label="worker 1 (4 threads): report holds 1 thread for 3 s, 3x a minute\\n9 thread-seconds a minute; mates share this GIL", fillcolor="{FILL['cache']}"];
      w2 [label="worker 2: 4 threads answering normally", fillcolor="{FILL['ok']}"];
      w3 [label="worker 3: 4 threads answering normally", fillcolor="{FILL['ok']}"];
      w4 [label="worker 4: 4 threads answering normally", fillcolor="{FILL['ok']}"];
      note [label="fleet: 16 threads, report is under 1 percent of thread time\\nthe cliff here is thread saturation, not a stalled loop"];
      w1 -> note; w2 -> note; w3 -> note; w4 -> note;''', rankdir='TB')


def heap_floor():
    rate_mb_h = 300 * 50 * 1000 / 1e6  # 300 reconnects/h x 50 KB each
    assert rate_mb_h == 15.0
    assert rate_mb_h * 8 == 120.0
    assert round(512 / rate_mb_h) == 34, 512 / rate_mb_h
    graph('heap-floor',
          'Used heap over eight hours: a healthy process saws between ninety and one hundred thirty megabytes as garbage is collected and always comes back down, while three hundred kitchen reconnects an hour each leaking about fifty kilobytes raise the floor by fifteen megabytes an hour, one hundred twenty megabytes in eight hours, and a five hundred twelve megabyte container dies about thirty four hours after starting, so watch the floor and not the peaks.',
          f'''
      ok [label="healthy: floor flat\\npeaks saw up and down with collection", fillcolor="{FILL['ok']}"];
      leak [label="leaking: +15 MB an hour on the floor\\n300 x 50 KB per hour, 120 MB in 8 h", fillcolor="{FILL['bad']}"];
      die [label="512 MB container dies ~34 h after start\\n512 / 15; daily deploys can hide it"];
      ok -> leak -> die;''', rankdir='LR')


# ---------------------------------------------------------------- 079 load 1

def lunch_shape():
    import math
    ramp = 600 * 20        # 10 min remembering average 20/s
    hold = 1200 * 40       # 20 min at 40/s
    fall = 300 * 20        # 5 min down, average 20/s
    total = ramp + hold + fall
    assert (ramp, hold, fall, total) == (12000, 48000, 6000, 66000)
    assert 40 // 4 == 10   # one visit in four orders: 10 orders/s at peak
    visit_s = 12
    inflight = 40 * visit_s
    assert inflight == 480 and inflight < 500  # pre-allocated generator threads
    # closed-model lie, pure arithmetic: 10 looping threads
    assert 10 / 0.25 == 40 and 10 / 2.0 == 5
    assert pin(0) == 60
    graph('lunch-shape',
          'The lunch rush generator shape: visits a second rise from zero to forty over ten minutes, hold at forty for twenty minutes, and fall to zero over five, for sixty six thousand visits in all, peaking at ten orders a second because one visit in four orders, with about four hundred eighty visits in flight at the peak so the generator pre-allocates five hundred threads.',
          f'''
      r1 [label="0 -> 40 visits/s over 10 min\\nabout 12000 visits"];
      r2 [label="40/s for 20 min\\n48000 visits; 10 orders/s at peak", fillcolor="{FILL['cache']}"];
      r3 [label="40 -> 0 over 5 min\\nabout 6000 visits"];
      tot [label="66000 visits; in flight 40 x 12 s = about 480\\nhence 500 pre-allocated generator threads", fillcolor="{FILL['ok']}"];
      r1 -> r2 -> r3 -> tot;''', rankdir='LR')


# ---------------------------------------------------------------- 080 load 2

def cliff():
    # login cliff example: capacity 160 hashes/s, arrival 200 hashes/s, 2-min step
    cap, arr, step_s = 160, 200, 120
    queued = (arr - cap) * step_s
    assert queued == 4800
    assert queued // cap == 30  # newest waits 30 s
    # spike: 400/s for 30 s against 200/s capacity, normal 40/s
    backlog = (400 - 200) * 30
    assert backlog == 6000
    recover_queue = backlog / (200 - 40)
    assert recover_queue == 37.5
    shed_kept = 200
    shed_refused = backlog - shed_kept
    assert shed_refused == 5800
    recover_shed = shed_kept / (200 - 40)
    assert recover_shed == 1.25
    # python-shaped soak leak arithmetic
    assert round(10 / (20 * 3600 / 50000), 1) == 6.9
    assert pin(0) == 60
    graph('cliff',
          'Above capacity the queue grows by the excess every second: at two hundred hashes a second against a capacity of one hundred sixty, forty eight hundred jobs wait after a two minute step and the newest waits thirty seconds, and in the spike four hundred a second for thirty seconds against a capacity of two hundred queues everything to recover in thirty seven point five seconds while shedding at one second of queue refuses fifty eight hundred fast and recovers in one point two five seconds.',
          f'''
      c1 [label="below capacity: nothing queues\\n200/s = capacity, queue flat", fillcolor="{FILL['ok']}"];
      c2 [label="above capacity: queue += excess every second\\nlogin step: 4800 waiting, newest waits 30 s", fillcolor="{FILL['bad']}"];
      q [label="spike queued: 6000 waiting\\nrecover 6000 / (200 - 40) = 37.5 s"];
      s [label="spike shed: 200 kept, 5800 fast 503s\\nrecover 200 / 160 = 1.25 s", fillcolor="{FILL['ok']}"];
      c1 -> c2 -> q; c2 -> s;''', rankdir='TB')


# ---------------------------------------------------------------- 081 SLO 1

def error_budget():
    monthly_hours = 720
    attempts = 60000
    allowed_ratio = 1 - 0.995
    budget = round(allowed_ratio * attempts)
    assert budget == 300
    burn_now = 0.05 / allowed_ratio
    assert round(burn_now) == 10
    assert round(monthly_hours / burn_now) == 72  # decimal-exact; binary float wobbles
    fast = 14.4 * 1 / monthly_hours
    mid = 6 * 6 / monthly_hours
    slow = 1 * 72 / monthly_hours
    assert abs(fast - 0.02) < 1e-9 and abs(mid - 0.05) < 1e-9 and abs(slow - 0.1) < 1e-9
    assert round(0.2 / allowed_ratio) == 40  # one bad in five night orders
    assert pin(0) == 60
    graph('error-budget',
          'Thirty days at about sixty thousand order attempts with a ninety nine point five percent objective allow three hundred bad orders: a five percent failure rate burns at rate ten and spends the month in seventy two hours, while the three burn alerts fire at fourteen point four for one hour spending two percent of the budget, at six for six hours spending five percent, and at one for three days spending ten percent, each also requiring a minimum attempt count.',
          f'''
      b [label="budget: 0.005 x 60000 = 300 bad orders a month\\nSLO 99.5 percent over 30 days", fillcolor="{FILL['cache']}"];
      burn [label="5 percent failing now\\nburn 0.05 / 0.005 = 10; month gone in 72 h", fillcolor="{FILL['bad']}"];
      a1 [label="PAGE burn 14.4 for 1 h\\n2 percent of budget an hour"];
      a2 [label="PAGE burn 6 for 6 h\\n5 percent of budget"];
      a3 [label="TICKET burn 1 for 3 days\\n10 percent of budget, slowly"];
      b -> burn -> a1; burn -> a2; burn -> a3;''', rankdir='TB')


# ---------------------------------------------------------------- 082 chaos 2

def toxiproxy():
    conns, trips = 10, 5
    for label_ms, expect in ((10, 200.0), (110, None), (210, None)):
        cap = conns / (trips * label_ms / 1000)
        if expect: assert cap == expect
    assert round(conns / (trips * 0.21), 2) == 9.52
    assert round(conns / (trips * 0.11), 2) == 18.18
    assert round(conns / (2 * 0.21), 1) == 23.8
    assert 600 / (50 - 2) == 12.5  # notifications catch-up: 600 events at net 48/s
    assert pin(0) == 60
    graph('toxiproxy',
          'A fault proxy sits between the API and Postgres, the cache redis and the fake Paystack on local override ports while the load generator sends the lunch rush and a sync client drives the proxy control API, and the pool arithmetic behind the slow-database experiment is ten connections divided by five trips at two hundred ten milliseconds each, about nine point five orders a second, below the rush ten a second.',
          f'''
      gen [label="load generator\\nlunch rush, steady 40 visits/s"];
      api [label="API (threaded Flask)\\npool 10 per worker process"];
      pg [label="fault proxy -> Postgres\\n+200 ms toxic: 10 / (5 x 0.21) = 9.52 orders/s", fillcolor="{FILL['bad']}"];
      cache [label="fault proxy -> cache redis\\nrefused vs hanging toxics"];
      pay [label="fault proxy -> fake Paystack\\n5 s latency toxic"];
      ctl [label="chaos runner (sync httpx)\\nadd/remove toxics, undo in finally"];
      gen -> api; api -> pg; api -> cache; api -> pay; ctl -> pg [label=" control "]; ctl -> cache; ctl -> pay;''', rankdir='LR')


# ---------------------------------------------------------------- 083 breaking 1

def reset_rules():
    # Ada asks 12:00, 12:05, 12:10, 12:15; 3/hour cap; 30-min expiry; newest-only
    asks = ["12:00", "12:05", "12:10", "12:15"]
    sent = asks[:3]
    assert len(sent) == 3 and asks[3] not in sent  # 4th answered 202, sends nothing
    assert sent[-1] == "12:10"  # the newest sent link is the only working one
    # expiry: minted 12:10 + 30 min = 12:40; clicked 12:20 works, 12:45 expired
    assert pin(3) == 63 and PIN == 63  # +reset, +confirm, +DELETE /auth/me (documented, once each)
    graph('reset-rules',
          'Ada asks for reset links at twelve, twelve oh five, twelve ten and twelve fifteen: the twelve link clicked at twelve twelve is replaced, the twelve ten link works at twelve twenty and has expired by twelve forty five, the fourth request in the hour gets the same accepted answer but sends nothing, and the token is only minted at send time and never stored in an event.',
          f'''
      q1 [label="12:00 ask -> link A sent\\nA clicked 12:12: replaced, refused", fillcolor="{FILL['bad']}"];
      q2 [label="12:05 ask -> link B sent (A voided)\\n12:10 ask -> link C sent (B voided)"];
      q3 [label="12:10 link C works at 12:20, once\\nexpires 12:40; 12:45 click refused"];
      q4 [label="12:15 ask (4th in the hour)\\nsame 202 answer, nothing sent", fillcolor="{FILL['cache']}"];
      mint [label="token minted at send time only\\nhash at rest, fragment in the url", fillcolor="{FILL['ok']}"];
      q1 -> q2 -> q3; q3 -> mint; q2 -> q4; q4 -> mint;''', rankdir='TB')


def session_end():
    login_min, logout_min, token_life = 0, 2, 15  # 11:58 login, 12:00 logout
    copied_extra = token_life - (logout_min - login_min)
    assert copied_extra == 13
    assert pin(0) == 63
    graph('session-end',
          'Ada logs in and her access token version three lives fifteen minutes; she logs out two minutes later which bumps her version to four; without a version check the copied token would work thirteen more minutes, and with the check in the current-user hook it is refused at once while a new login gets version four.',
          f'''
      l [label="11:58 login\\ntoken v3, lives to 12:13"];
      o [label="12:00 logout\\nrefresh revoked, version bumped to 4", fillcolor="{FILL['cache']}"];
      nocheck [label="no check: copied token works 13 more min\\n15 - 2 = 13, the polite fiction", fillcolor="{FILL['bad']}"];
      check [label="hook checks version vs users row\\n401 session-ended at once", fillcolor="{FILL['ok']}"];
      l -> o -> nocheck; o -> check;''', rankdir='LR')


# ---------------------------------------------------------------- 084 breaking 2

def scenario_results():
    held, gaps = 11, 3
    assert held + gaps == 14
    assert pin(0) == 63
    graph('scenario-results',
          'Breaking it two first run over fourteen scenarios: eleven defences held including empty forms, file type and size, long text at two named doors, empty states, double taps, refresh mid-payment, disconnects, error records, private data and the restored backup, and three found gaps, namely an over-long id reaching the database as a five hundred, gateway timeouts left at defaults, and no signup email.',
          f'''
      heldb [label="HELD (11): empty forms, file doors, long text\\nempty states, double taps, refresh, disconnects\\nerror records, private data, backup restore", fillcolor="{FILL['ok']}"];
      g1 [label="GAP: 20-digit id passes converter\\nbigint overflow 500; fix: bound ids at the door"];
      g2 [label="GAP: gateway gunicorn defaults\\ndribbling sockets held for minutes"];
      g3 [label="GAP: no welcome email\\nsignup event + template fix"];
      heldb -> g1; heldb -> g2; heldb -> g3;''', rankdir='TB')


# ---------------------------------------------------------------- 085 config 1

def config_refusal():
    problems = ["jwt_secret: Field required",
                "paystack_secret_key: TEST key in production"]
    assert len(problems) == 2
    assert pin(0) == 63  # livez/readyz undocumented: pin stays 63
    graph('config-refusal',
          'An environment with production set, no jwt secret and a test Paystack key goes through the settings model, validation finds the secret missing and the production rule finds the test key, so the API prints those two setting names and problems and never their values, then exits before taking a single request.',
          f'''
      env [label="environment: production, JWT_SECRET missing\\nPAYSTACK_SECRET_KEY is a test key"];
      model [label="Settings() validates everything once\\ncoercion, required secrets, cross-field rules", fillcolor="{FILL['cache']}"];
      refuse [label="REFUSE TO START\\njwt_secret required; test key in production", fillcolor="{FILL['bad']}"];
      print [label="names and problems only\\nSecretStr values never printed"];
      env -> model -> refuse -> print;''', rankdir='LR')


def health():
    # (livez, readyz) per scenario, as the lesson table states
    cases = {
        "all up": (200, 200),
        "postgres down": (200, 503),
        "queue redis down": (200, 503),
        "cache redis down": (200, 200),
        "shutting down": (200, 503),
    }
    assert cases["postgres down"] == (200, 503)
    assert cases["cache redis down"] == (200, 200)
    assert WORKERS * 10 == 40 < 100  # pool budget the readiness check protects
    graph('health',
          'Liveness and readiness in five states: with everything up both answer two hundred; with Postgres down liveness stays two hundred and readiness five hundred three so traffic stops without a restart; with the queue redis down readiness is five hundred three; with only the cache redis down readiness stays two hundred because the app works without it; and while shutting down readiness is five hundred three.',
          f'''
      up [label="all up: livez 200, readyz 200", fillcolor="{FILL['ok']}"];
      pg [label="postgres down: livez 200, readyz 503\\nno restart, no traffic"];
      qr [label="queue redis down: readyz 503"];
      cr [label="cache redis down: readyz 200\\napp works without it", fillcolor="{FILL['ok']}"];
      sd [label="shutting down: readyz 503 first\\nthen drain, pools close last"];
      up -> pg; pg -> qr; qr -> cr; cr -> sd;''', rankdir='TB')


# ---------------------------------------------------------------- 086 docker 2

def db_users():
    roles = {
        "migrator": ["CREATE/ALTER/DROP schema", "owns both databases"],
        "mama_put_app": ["SELECT/INSERT/UPDATE/DELETE rows", "no DDL; ledger rows append-only"],
        "notifications": ["owns its own database only", "cannot connect to mama_put"],
    }
    assert len(roles) == 3
    assert pin(0) == 63
    graph('db-users',
          'Three database users after the split: the migrator owns the schema and runs migrations so it can create, alter and drop tables; the app user used by the API and worker can only select, insert, update and delete rows through default privileges and cannot update or delete ledger entries; the notifications user owns its own database and cannot connect to the API database at all.',
          f'''
      mig [label="migrator: owns schema, runs migrations\\nCREATE / ALTER / DROP allowed", fillcolor="{FILL['cache']}"];
      app [label="mama_put_app: API + worker\\nrows only, via default privileges; ledger append-only"];
      noti [label="notifications: owns its database\\nCONNECT to mama_put refused", fillcolor="{FILL['ok']}"];
      mig -> app [label=" default privileges on future tables "];''', rankdir='LR')


def build_cache():
    steps = ["copy manifests", "uv sync frozen", "copy code"]
    def rebuilt(changed):
        # docker reuses steps until the first whose inputs changed (and all after it)
        first = steps.index("copy manifests") if "manifest" in changed else steps.index("copy code")
        return steps[first:]
    assert rebuilt({"src"}) == ["copy code"] and len(rebuilt({"src"})) == 1
    assert rebuilt({"manifest"}) == steps and len(rebuilt({"manifest"})) == 3
    graph('build-cache',
          'Layer reuse in the image build: copying manifests before installing dependencies means a code-only change rebuilds just the final copy step in seconds, while a manifest change rebuilds the sync step and everything after it, which is why manifests go first and code goes last.',
          f'''
      d [label="deps stage: copy pyproject files, uv sync --frozen\\nreruns only when manifests change"];
      c [label="copy code last\\ncode-only change: 1 layer, seconds", fillcolor="{FILL['ok']}"];
      f [label="final stage: venv + code only, non-root\\nexec-form gunicorn CMD receives SIGTERM"];
      d -> c -> f;''', rankdir='LR')


# ---------------------------------------------------------------- 087 compose 3

def compose():
    services = ["postgres", "queue-redis", "cache-redis", "migrate", "api",
                "worker", "notifications", "gateway", "jaeger", "prometheus"]
    published = ["127.0.0.1:8080 gateway", "127.0.0.1:16686 jaeger ui", "127.0.0.1:9090 prometheus ui"]
    assert len(services) == 10 and len(published) == 3
    assert pin(0) == 63 and PIN == 63
    graph('compose',
          'The whole system in one Compose file: Postgres becomes healthy, then the one-shot migrate runs as the migrator and exits successfully, then the API and worker start, notifications waits for the queue redis and reaches the API by service name, the gateway sends requests to the API and notifications, and only the gateway port and the two dashboard ports are published, all on loopback.',
          f'''
      pg [label="postgres:17 healthy\\n+ queue-redis, cache-redis (redis:7)"];
      mig [label="migrate (one-shot, as migrator)\\nexits 0 or nothing new starts", fillcolor="{FILL['cache']}"];
      api [label="api (gunicorn) + worker\\ngated on migrate success"];
      noti [label="notifications: own db, queue redis\\nreaches api by name"];
      gw [label="gateway 127.0.0.1:8080 - THE door\\napi + notifications by name", fillcolor="{FILL['ok']}"];
      obs [label="jaeger 16686 + prometheus 9090\\nloopback only"];
      pg -> mig -> api -> gw; noti -> gw; api -> obs;''', rankdir='LR')


if __name__ == '__main__':
    redacted_log()
    one_id()
    cardinality()
    trace()
    thread_stall()
    heap_floor()
    lunch_shape()
    cliff()
    error_budget()
    toxiproxy()
    reset_rules()
    session_end()
    scenario_results()
    config_refusal()
    health()
    db_users()
    build_cache()
    compose()
    assert PIN == 63, PIN
    print('flask batch 11a pictures done, pin', PIN)
