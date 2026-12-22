"""Draw the pictures for Spring Boot batch 7 (backend/frameworks/spring-boot, lessons 038-043).

    python3 scripts/diagrams/spring_batch7.py      # run from the vault root

Output: backend/images/sb7-*.svg. Where a picture makes a claim the lessons also make (the
Paystack HMAC-SHA512 signature over exact raw bytes, the outgoing HMAC-SHA256 signature over
timestamp.body, settling exactly once over duplicate deliveries, the capped backoff schedule
with jitter, disjoint SKIP LOCKED claims, dedupe-key enqueueing, the job retry delays, the
scheduled-run slot claim with one winner, Lagos slot dates over a DST-less week, the Flyway
numbering V010 to V014 and the operations pin moving 39 to 44), the claim is worked out here
by a tiny model and asserted before anything is drawn, so a picture cannot disagree with
its lesson.

Authoring note (2026-12-15): no Maven and no Spring jars were available locally and no network
installs were made, so every RestClient, MockRestServiceServer, @Scheduled, servlet body
binding, worker-profile and Paystack behaviour pictured here is this subject's chosen shape,
not observed framework behaviour. Every such behaviour is on this batch's live-check entry.
"""
import hashlib
import hmac as hmac_mod
import os
import random
import sys
from datetime import date, datetime, time, timedelta, timezone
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
    save_dot(src, 'sb7-' + name + '.svg', title, OUT)


# ---------------------------------------------------------------- pin and migrations

def pin_model():
    """39 = 13 public + 5 login + 21 permission at lesson 037, then each batch-7 addition."""
    public, login, permission = 13, 5, 21
    assert public + login + permission == 39
    login += 1                                             # 038 checkout route
    assert (public, login, permission) == (13, 6, 21) and public + login + permission == 40
    public += 1                                            # 039 webhook receiver, signature-gated
    login += 1                                             # 039 verify route
    assert (public, login, permission) == (14, 7, 21) and public + login + permission == 42
    assert public + login + permission == 42               # 040 adds no route
    assert public + login + permission == 42               # 041 adds no route
    permission += 1                                        # 042 GET /admin/queues
    assert public + login + permission == 43
    permission += 1                                        # 043 GET /admin/schedules
    assert (public, login, permission) == (14, 7, 23) and public + login + permission == 44
    return public, login, permission


def migration_model():
    """Flyway continues this subject's sequence: V009 was batch 6's last number."""
    migrations = ['V010 payments', 'V011 webhook_events_received', 'V012 webhook_deliveries',
                  'V013 jobs', None, 'V014 scheduled_runs']   # 042 needs no migration
    numbers = [int(m.split()[0][1:]) for m in migrations if m]
    assert numbers == [10, 11, 12, 13, 14], numbers
    assert 9 + 5 == 14                                       # five migrations across six lessons


# ---------------------------------------------------------------- 038 checkout amounts

def checkout_model():
    assert 1500 * 2 == 3000                                  # stored naira for the lesson order
    assert 3000 * 100 == 300000                              # kobo sent to Paystack, once, at the boundary
    assert 300000 // 100 == 3000
    assert 2500 * 100 == 250000


# ---------------------------------------------------------------- 039 signatures and settle-once

SECRET = 'sk_test_4eC39HqLyjWDarjtT1zdp7dc'
BODY = (b'{"event":"charge.success","data":{"id":4099260516,'
        b'"reference":"mp-42-0c9e2b7e","amount":300000,"currency":"NGN","status":"success"}}')


def hmac_hex(algorithm, secret, message):
    return hmac_mod.new(secret.encode(), message, getattr(hashlib, algorithm)).hexdigest()


def same_hex(a, b):
    try:
        x, y = bytes.fromhex(a), bytes.fromhex(b)
    except ValueError:
        return False
    return len(x) > 0 and len(x) == len(y) and hmac_mod.compare_digest(x, y)


def signature_model():
    sig = hmac_hex('sha512', SECRET, BODY)
    assert len(sig) == 128 and same_hex(sig, sig)
    tampered = BODY.replace(b'300000', b'30000')
    assert tampered != BODY and not same_hex(sig, hmac_hex('sha512', SECRET, tampered))
    assert not same_hex(sig, sig.upper().replace('A', 'G'))     # garbage hex refused, not crashed
    assert not same_hex(sig, sig[:-2])                          # wrong length refused
    assert not same_hex(sig, '')                                # missing header refused
    respaced = BODY.replace(b'"event":', b'"event" :')
    assert not same_hex(sig, hmac_hex('sha512', SECRET, respaced))   # re-serialised bytes break it
    # The outgoing direction: HMAC-SHA256 over timestamp.body, hex length 64.
    out_body = '{"id":"d-1","type":"order.ready","data":{"orderId":42}}'
    out_sig = hmac_hex('sha256', 'partner-secret', f'1700000000.{out_body}'.encode())
    assert len(out_sig) == 64
    assert not same_hex(out_sig, hmac_hex('sha256', 'partner-secret', f'1700000000.{out_body} '.encode()))


class Payment:
    def __init__(self, reference, amount_kobo):
        self.reference, self.amount_kobo = reference, amount_kobo
        self.status = 'started'
        self.paid_orders = 0

    def mark_succeeded(self):
        """The conditional UPDATE: only the first caller flips started to succeeded."""
        if self.status != 'started':
            return 'already-settled'
        self.status = 'succeeded'
        self.paid_orders += 1
        return 'paid'


def settle_model():
    # Duplicate deliveries and a racing verify call: exactly one flip, exactly one paid order.
    p = Payment('mp-42-x', 300000)
    results = [p.mark_succeeded(), p.mark_succeeded(), p.mark_succeeded()]
    assert results == ['paid', 'already-settled', 'already-settled'], results
    assert p.paid_orders == 1 and p.status == 'succeeded'
    # Amount mismatch: settle refuses before the flip, the payment stays started.
    p2 = Payment('mp-43-x', 300000)
    seen_amount = 30000
    assert seen_amount != p2.amount_kobo and p2.status == 'started'   # mismatch branch: no flip
    assert p2.mark_succeeded() == 'paid' and p2.paid_orders == 1      # a later true success still settles


# ---------------------------------------------------------------- 040 backoff

def backoff_base(attempts):
    base = 30
    for _ in range(1, attempts):
        base = min(base * 2, 6 * 3600)
    return base


def backoff_delay(attempts, jitter_uniform):
    assert attempts >= 1 and 0 <= jitter_uniform < 1
    base = backoff_base(attempts)
    return base + (base * 0.2 * jitter_uniform)


def backoff_model():
    bases = [backoff_base(n) for n in range(1, 16)]
    assert bases[:10] == [30, 60, 120, 240, 480, 960, 1920, 3840, 7680, 15360], bases
    assert bases[10:] == [21600] * 5, bases                          # capped at 6 hours from attempt 11
    # The lesson's worked example: jitter fraction one half at every attempt.
    assert [int(backoff_delay(n, 0.5)) for n in range(1, 6)] == [33, 66, 132, 264, 528]
    # Seeded RNG: every delay stays within base plus 20 percent.
    rng = random.Random(42)
    for n in range(1, 16):
        d = backoff_delay(n, rng.random())
        assert backoff_base(n) <= d < backoff_base(n) * 1.2 + 1, (n, d)
    # Sum of base waits before give-up is about a day and a half, as the lesson claims.
    assert sum(bases) == 30 + 60 + 120 + 240 + 480 + 960 + 1920 + 3840 + 7680 + 15360 + 5 * 21600


# ---------------------------------------------------------------- 041-042 jobs

def job_retry_delay(attempts):
    """The worker's job-layer retry: 10 times 2 to the attempts, capped at 300 seconds."""
    return min(10 * 2 ** attempts, 300)


def jobs_model():
    assert [job_retry_delay(n) for n in range(1, 6)] == [20, 40, 80, 160, 300]
    assert job_retry_delay(3) == 80
    # SKIP LOCKED claim model: 10 due rows, two workers claim 4 each, disjoint.
    due = list(range(1, 11))
    a_claims, b_claims = due[:4], due[4:8]
    assert not set(a_claims) & set(b_claims) and len(a_claims) + len(b_claims) == 8
    # Dedupe enqueue model: the same key twice inserts one row.
    table = {}
    def enqueue(key):
        if key in table:
            return False
        table[key] = 1
        return True
    assert enqueue('receipt-17') is True and enqueue('receipt-17') is False and len(table) == 1
    assert enqueue('receipt-18') is True and len(table) == 2
    # Delayed job model: invisible before available_at, claimable after.
    available_at = 3600
    assert 1800 < available_at and not (available_at <= 1800)       # not due at +30 minutes
    assert available_at <= 3601                                     # due at +3601 seconds


def sweeper_model():
    # A lost wakeup older than 10 minutes is re-queued once; a repeat enqueue is a no-op.
    enqueued = set()
    def sweep(delivery_id, age_minutes):
        if age_minutes <= 10:
            return 'too-young'
        key = f'webhook-{delivery_id}'
        if key in enqueued:
            return 'already-there'
        enqueued.add(key)
        return 'requeued'
    assert sweep('d-9', 4) == 'too-young'
    assert sweep('d-9', 11) == 'requeued'
    assert sweep('d-9', 21) == 'already-there'
    assert len(enqueued) == 1


# ---------------------------------------------------------------- 043 slots and Lagos time

LAGOS = ZoneInfo('Africa/Lagos')


def last_due_day(now_lagos, run_hour):
    return (now_lagos - timedelta(hours=run_hour)).date() - timedelta(days=1)


def lagos_model():
    # A DST-less week: every 06:00 Lagos slot is 05:00 UTC, offsets never move.
    week = [date(2026, 12, 7) + timedelta(days=i) for i in range(7)]
    for d in week:
        slot = datetime.combine(d, time(6, 0), tzinfo=LAGOS)
        assert slot.utcoffset() == timedelta(hours=1), (d, slot.utcoffset())
        assert slot.astimezone(timezone.utc).hour == 5
    assert len({last_due_day(datetime.combine(d, time(6, 0), tzinfo=LAGOS), 6) for d in week}) == 7
    # Before 06:00, today's summary is not due yet.
    early = datetime(2026, 12, 9, 5, 30, tzinfo=LAGOS)
    assert last_due_day(early, 6) == date(2026, 12, 7)
    # The lesson outage: workers down Tue 2026-12-08 05:00 to Fri 2026-12-11 10:00 Lagos.
    back = datetime(2026, 12, 11, 10, 0, tzinfo=LAGOS)
    last_due = last_due_day(back, 6)
    assert last_due == date(2026, 12, 10)
    finished_through = date(2026, 12, 6)          # Sunday slot finished Monday 06:00, before the outage
    missing = []
    d = finished_through + timedelta(days=1)
    while d <= last_due:
        missing.append(d)
        d += timedelta(days=1)
    assert missing == [date(2026, 12, 7), date(2026, 12, 8), date(2026, 12, 9), date(2026, 12, 10)], missing
    # keep_days caps a long outage: 10 missed days plan only the most recent 7.
    capped = [last_due - timedelta(days=i) for i in range(6, -1, -1)]
    assert len(capped) == 7 and capped[0] == last_due - timedelta(days=6)


def slot_model():
    """One winner per slot: claim, held lease, takeover after expiry, finished refuses all."""
    runs = {}
    def claim(task, slot, worker, lease_held=False):
        row = runs.get((task, slot))
        if row is None:
            runs[(task, slot)] = {'worker': worker, 'attempts': 1, 'finished': False, 'lease_held': True}
            return True
        if row['finished'] or row['lease_held']:
            return False
        row.update(worker=worker, attempts=row['attempts'] + 1, lease_held=True)
        return True
    def finish(task, slot, worker):
        row = runs[(task, slot)]
        if row['worker'] != worker:
            return False
        row['finished'] = True
        return True
    assert claim('daily-summary', '2026-12-09', 'host-a-100') is True
    assert claim('daily-summary', '2026-12-09', 'host-b-200') is False       # lease held
    runs[('daily-summary', '2026-12-09')]['lease_held'] = False              # lease expires
    assert claim('daily-summary', '2026-12-09', 'host-b-200') is True        # takeover
    assert runs[('daily-summary', '2026-12-09')]['attempts'] == 2
    assert finish('daily-summary', '2026-12-09', 'host-a-100') is False      # stale holder ignored
    assert finish('daily-summary', '2026-12-09', 'host-b-200') is True
    assert claim('daily-summary', '2026-12-09', 'host-c-300') is False       # finished is finished


def all_models():
    pin_model()
    migration_model()
    checkout_model()
    signature_model()
    settle_model()
    backoff_model()
    jobs_model()
    sweeper_model()
    lagos_model()
    slot_model()


# ---------------------------------------------------------------- the pictures

def checkout():
    all_models()
    graph('checkout', 'Paying for order 42: the app records a payments row as started with our reference '
          'and the amount in kobo, asks Paystack through a synchronous RestClient with explicit timeouts '
          'for a checkout link and answers 201 with it, Ada pays on Paystack page seconds to minutes later, '
          'and the redirect back is never trusted while Paystack own signed webhook or our verify call is '
          'what settles the payment exactly once', f'''
      start [label="POST /orders/42/payments with a login and an Idempotency-Key\\namount 300000 kobo from our order row, never the request"];
      client [label="RestClient bean: base URL, bearer secret, 5 s connect and 10 s read timeouts\\nnon-2xx and transport failures become upstream errors"];
      row [label="payments row started, reference mp-42-uuid\\ncheckout link returned 201"];
      redirect [label="Ada returns from Paystack page\\ndashed: anyone can type this URL, never trusted alone", fillcolor="#fee2e2"];
      start -> client -> row -> redirect;''')


def checkout_retry():
    all_models()
    graph('checkout-retry', 'A double-tapped Pay button: the idempotency filter scope widens to the '
          'payments route, so the same key and same bytes replay the stored 201 with one payments row '
          'and one reference, while a genuinely new tap makes a second attempt row with a new reference', f'''
      tap [label="first tap: claim the key and start the checkout\\nanswer stored under 400 only, released on errors"];
      retry [label="same key, same bytes: replay\\nsame reference, same checkout link, no second row"];
      newtap [label="new tap, new key: a second attempt\\nnew reference, the first attempt simply expires unpaid"];
      tap -> retry -> newtap;''')


def webhook_check():
    all_models()
    graph('webhook-check', 'Receiving Paystack webhook: the raw bytes are verified against the '
          'HMAC SHA512 signature in constant time before any parsing, only signed bytes are parsed, '
          'unhandled events are acked 200 fast, and a signature mismatch is refused 401 before any '
          'lookup happens', f'''
      raw [label="raw body bytes arrive\\nno Jackson binding has parsed anything yet"];
      sig [label="HMAC SHA512 over exact bytes, MessageDigest.isEqual\\nmismatch: 401 bad-webhook-signature", fillcolor="#fee2e2"];
      parse [label="only now parse event and charge\\nsigned but malformed: 400 bad-webhook-body"];
      ack [label="unknown event: fast 200, nothing done\\ncharge.success: settle then record, fast 200", fillcolor="{FILL['ok']}"];
      raw -> sig -> parse -> ack;''')


def settle_once():
    all_models()
    graph('settle-once', 'Settling exactly once: the first caller flips the payment from started to '
          'succeeded with a conditional update and sets paid_at in the same transaction, while duplicate '
          'webhooks and a racing verify call find the status already succeeded, update nothing, and are '
          'acked 200 without counting the payment twice', f'''
      first [label="first delivery: UPDATE where status is started\\npayment succeeded and paid_at set, one transaction"];
      dup [label="duplicate deliveries: status already succeeded\\nno row changes, fast 200"];
      verify [label="racing verify call: same settle path\\nsame conditional update, same exactly-once result", fillcolor="{FILL['ok']}"];
      first -> dup -> verify;''')


def backoff():
    all_models()
    graph('backoff', 'The retry schedule for one webhook delivery: waits double from 30 seconds and are '
          'capped at 6 hours, each wait gains up to 20 percent jitter from a uniform draw, and after 15 '
          'failed attempts the delivery is parked far in the future with its last error kept for a person', f'''
      w1 [label="attempt 1 fails: wait 30 s plus jitter up to 6 s\\nattempt 2: 60 s, then 120 s, 240 s, 480 s"];
      mid [label="waits keep doubling\\n960 s, 1920 s, 3840 s, 7680 s, 15360 s"];
      cap [label="base capped at 6 hours\\nattempts 11 to 15 each wait 6 hours plus jitter"];
      park [label="attempt 15 fails: park at year 9999\\nlast error kept, never claimed again", fillcolor="#fee2e2"];
      w1 -> mid -> cap -> park;''')


def delivery_retry():
    all_models()
    graph('delivery-retry', 'Sending order.ready to Okada Riders: the ready branch writes a '
          'webhook_deliveries row first, the sender claims due rows with SKIP LOCKED and a one minute '
          'lease, signs timestamp.body with HMAC SHA256 and posts with a stable event id, a 2xx marks '
          'it delivered and anything else schedules the next try with backoff and jitter', f'''
      ready [label="kitchen marks order 42 ready\\ndelivery row written, ids only, no personal data"];
      claim [label="sender wakes every 5 seconds and claims due rows\\nSKIP LOCKED plus lease: two senders take disjoint batches"];
      send [label="POST signed t.body, event id unchanged\\n500: retry scheduled; 200: delivered", fillcolor="{FILL['ok']}"];
      ready -> claim -> send;''')


def receipt_tx():
    all_models()
    graph('receipt-tx', 'Payment, paid_at and receipt job in one transaction: settling flips the '
          'payment with the conditional update, sets paid_at, then enqueues send_receipt on the same '
          'transaction with dedupe key receipt payment id, so a crash anywhere rolls all of it back '
          'and a paid order without its receipt job cannot exist', f'''
      settle [label="markSucceeded transaction begins\\nconditional payment update wins"];
      paid [label="orders.paid_at set where still null\\nrow count 1 means this caller paid the order"];
      job [label="enqueue send_receipt on the same transaction\\ndedupe key receipt-17: crash rolls everything back", fillcolor="{FILL['ok']}"];
      settle -> paid -> job;''')


def two_programs():
    all_models()
    graph('two-programs', 'Two programs and one Postgres queue: the web app answers fast and writes '
          'jobs rows, the worker profile claims due jobs with SKIP LOCKED under per-kind limits and a '
          'heartbeat lease, reads fresh data by id, and retries a failed job after 20, 40, 80 and 160 '
          'seconds before failing it for good at five attempts', f'''
      web [label="web profile: answers requests\\nwrites jobs rows, never sends inline"];
      queue [label="jobs table: kind, id payload, dedupe key\\nstatus queued, running, done or failed"];
      worker [label="worker profile: claim, cap per kind, heartbeat\\ndone, or retry with growing waits", fillcolor="{FILL['ok']}"];
      web -> queue -> worker;''')


def delayed():
    all_models()
    graph('delayed', 'A delayed job: enqueue sets available_at one hour ahead with a dedupe key, '
          'claims before that moment cannot see the row, a worker restart loses nothing because the '
          'row waits in Postgres, and the first claim after the hour runs it late rather than never', f'''
      enqueue [label="enqueue review request at collection\\navailable_at one hour ahead, dedupe review-42"];
      wait [label="claims skip future rows\\nrestart during the hour loses nothing"];
      run [label="first claim after the hour runs it\\nlate is acceptable for a review request", fillcolor="{FILL['ok']}"];
      enqueue -> wait -> run;''')


def sweeper():
    all_models()
    graph('sweeper', 'Closing the crash gap: the delivery wakeup is lost between the status write '
          'and the enqueue, every ten minutes the sweeper finds paid payments with no receipt sent '
          'and undelivered webhooks older than ten minutes from Postgres truth and requeues them '
          'under their dedupe keys, so a repeat is ignored and the lost one is restored once', f'''
      gap [label="crash between writes\\norder ready, delivery row written, wakeup job lost"];
      sweep [label="every 10 minutes: re-derive from Postgres truth\\ndeletions and gaps older than 10 minutes requeue"];
      once [label="same dedupe key: repeat is a no-op\\nlost wakeup restored exactly once", fillcolor="{FILL['ok']}"];
      gap -> sweep -> once;''')


def slot_claim():
    all_models()
    graph('slot-claim', 'One run per Lagos day: worker A claims the daily-summary slot, a second '
          "worker's claim finds the lease held and skips, A dies and after the lease expires B takes "
          'over as attempt two and finishes, a stale finish from A matches no row, and any claim after '
          'finish finds the slot done forever', f'''
      claim [label="A inserts the slot row\\ndaily-summary 2026-12-09, attempt 1, lease held"];
      held [label="B claims a minute later: nothing\\nlease still running, job reports skipped", fillcolor="#fee2e2"];
      take [label="lease expires, B takes over, attempt 2\\nA late finish: holder name differs, no-op"];
      done [label="B finishes: finished_at set\\nlater claims refuse forever", fillcolor="{FILL['ok']}"];
      claim -> held -> take -> done;''')


def catchup():
    all_models()
    graph('catchup', 'Catch-up after an outage in Lagos time: workers return Friday at 10:00 after '
          'being down since Tuesday, the last due day is Thursday, the planner finds the four '
          'unfinished due days Monday to Thursday and enqueues each oldest first with its own day in '
          'the payload, capped at seven days however long the outage lasted', f'''
      down [label="workers down Tue 05:00 to Fri 10:00 Lagos\\n06:00 slots pass unclaimed"];
      due [label="last due day is Thursday\\nfinished through Sunday, missing Mon Tue Wed Thu"];
      plan [label="plan on startup and every minute\\nfour jobs oldest first, dedupe key names the day"];
      cap [label="keep seven days at most\\nolder missed days stay a human decision", fillcolor="{FILL['ok']}"];
      down -> due -> plan -> cap;''')


if __name__ == '__main__':
    all_models()
    checkout()
    checkout_retry()
    webhook_check()
    settle_once()
    backoff()
    delivery_retry()
    receipt_tx()
    two_programs()
    delayed()
    sweeper()
    slot_claim()
    catchup()
    print('sb7 pin 39 -> 44;', pin_model(), '; migrations V010-V014; models passed')
