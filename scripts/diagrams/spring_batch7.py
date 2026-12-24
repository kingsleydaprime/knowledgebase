"""Draw the pictures for Spring Boot batch 7 (backend/frameworks/spring-boot, lessons 038-043).

    python3 scripts/diagrams/spring_batch7.py      # run from the vault root

Output: backend/images/sb7-*.svg. The numbers in the pictures (waits, days, sizes) are worked out here
by small models of the lessons' Java and asserted before anything is drawn. The Java itself is run by
backend/frameworks/spring-boot/labs/java.
"""
import os
import re
import sys
from datetime import date, datetime, timedelta
from zoneinfo import ZoneInfo

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from svgkit import FONT, INK, save_dot  # noqa: E402
from backend_networking import FILL  # noqa: E402

OUT = os.path.join('backend', 'images')
OK, BAD = f'fillcolor="{FILL["ok"]}"', 'fillcolor="#fee2e2"'


def graph(name, title, body, rankdir='LR'):
    assert not set('[]()') & set(title), title
    body = re.sub(r'(-> \w+ \[label="[^"]*)"', r'\1\\n "', body)   # an empty line lifts the text off its arrow
    save_dot(f'digraph {{ bgcolor="white"; pad=0.25; rankdir={rankdir}; nodesep=0.35; ranksep=0.5;\n'
             f'node [fontname="{FONT}", fontsize=13, shape=box, style="rounded,filled", fillcolor="{FILL["svc"]}", '
             f'color="{INK}", penwidth=1.3, margin="0.15,0.07"];\n'
             f'edge [fontname="{FONT}", fontsize=11, color="{INK}", fontcolor="#374151", arrowsize=0.8];\n'
             f'{body}\n}}', 'sb7-' + name + '.svg', title, OUT)


# ---------------------------------------------------------------- models of the Java

def pause(failures):
    """Backoff.pause without the luck."""
    return min(30 * 2 ** (failures - 1), 6 * 3600)


def add(jobs, kind, about):
    """INSERT ... ON CONFLICT (kind, about) DO NOTHING"""
    if (kind, about) in jobs:
        return False
    jobs.append((kind, about))
    return True


def last_due(now, hour):
    """Schedule.lastDue"""
    in_lagos = now.astimezone(ZoneInfo('Africa/Lagos'))
    return in_lagos.date() - timedelta(days=2 if in_lagos.hour < hour else 1)


def models():
    assert 2 * 1500 * 100 == 300000
    waits = [pause(n) for n in range(1, 15)]                 # 15 tries have 14 waits between them
    assert waits[:5] == [30, 60, 120, 240, 480] and waits[10:] == [21600] * 4
    assert 32 < sum(waits) / 3600 < 33
    assert round(waits[9] / 60) == 256                       # 4 h 16 min
    assert 60 > 20 + 30                                      # the lease outlasts a heartbeat and a polite stop
    jobs = []
    assert [add(jobs, 'check-payments', '14:00') for _ in range(3)] == [True, False, False]
    friday = datetime(2026, 12, 11, 10, 0, tzinfo=ZoneInfo('Africa/Lagos'))
    assert friday.strftime('%A') == 'Friday' and last_due(friday, 6) == date(2026, 12, 10)
    sent = date(2026, 12, 6)                                 # Sunday's, sent on Monday at six
    assert sent.strftime('%A') == 'Sunday'
    due = [last_due(friday, 6) - timedelta(days=n) for n in range(6, -1, -1)]
    assert [d.strftime('%A') for d in due if d > sent] == ['Monday', 'Tuesday', 'Wednesday', 'Thursday']


# ---------------------------------------------------------------- the pictures

def checkout():
    graph('checkout', 'Starting a payment for order 42. The app saves a payments row, asks Paystack for a '
          'checkout with the amount in kobo, and gives the link to Ada. She pays on Paystack\'s page. Her '
          'browser comes back, which proves nothing. Then Paystack\'s webhook tells our server, and that is '
          'what counts', f'''
      tap [label="1. Ada taps Pay\\nPOST /orders/42/payments"];
      row [label="2. We save a payment\\nmp-42-..., 300000 kobo, started"];
      ask [label="3. We ask Paystack\\nand get a link"];
      page [label="4. Ada pays\\non Paystack's page", fillcolor="#ffffff"];
      back [label="5a. Her browser comes back\\nproves nothing", {BAD}];
      hook [label="5b. Paystack's webhook\\nthis one counts", {OK}];
      tap -> row -> ask -> page; page -> back [style=dashed]; page -> hook;''')


def checkout_retry():
    graph('checkout-retry', 'Two taps on Pay. The same key: the second tap gets the saved answer again, so '
          'there is one row in payments and one reference. A new key: a second row with its own reference, '
          'which is right when the first card was refused', f'''
      first [label="Ada taps Pay\\nkey A"];
      row [label="payment 1\\nits own reference"];
      same [label="a second tap\\nkey A again"];
      saved [label="the saved answer\\nno new row", {OK}];
      other [label="later, another card\\nkey B"];
      second [label="payment 2\\na new reference"];
      first -> row; same -> saved; other -> second;
      {{rank=same; first; same; other}} first -> same -> other [style=invis];''')


def webhook_check():
    graph('webhook-check', 'A webhook arrives. First we make the signature ourselves from the raw bytes and '
          'compare. Wrong or missing: 401, and we stop. Right: we read the JSON. Not JSON: 400. Another kind '
          'of news: 200, and nothing else. charge.success: settle, then 200', f'''
      raw [label="raw bytes arrive"];
      sign [label="is the\\nsignature right?"];
      parse [label="read the JSON"];
      no [label="401\\nbad-signature", {BAD}];
      bad [label="400\\nbad-webhook", {BAD}];
      other [label="200\\nnothing to do"];
      settle [label="settle, then 200", {OK}];
      raw -> sign; sign -> no [label="no"]; sign -> parse [label="yes"];
      parse -> bad [label="not JSON"]; parse -> other [label="other news"];
      parse -> settle [label="charge.success"];''')


def settle_once():
    graph('settle-once', 'The same news arrives twice. The first one changes the payment from started to '
          'succeeded and marks the order paid, both in one transaction. The second one finds the status '
          'succeeded already, changes no row, and stops', f'''
      one [label="the news, first time"];
      two [label="the same news again"];
      subgraph cluster_tx {{ label="one transaction"; fontname="{FONT}"; fontsize=12; style="rounded,dashed"; color="{INK}";
        pay [label="payment: started\\nbecomes succeeded"]; order [label="order 42: paid_at = now", {OK}]; pay -> order; }}
      none [label="status is succeeded already\\n0 rows change, stop"];
      one -> pay; two -> none; {{rank=same; one; two}}''')


def backoff():
    graph('backoff', 'The waits between tries double from 30 seconds: 30 s, 1 min, 2 min, 4 min and so on, up '
          'to 6 hours. Luck adds up to a fifth. After the fifteenth failure the sender stops, about 32 and a '
          'half hours after the first try', f'''
      t1 [label="try 1"]; t2 [label="try 2"]; t3 [label="try 3"]; t4 [label="try 4"];
      t11 [label="try 11"]; t15 [label="try 15"]; stop [label="stop\\na person looks", {BAD}];
      t1 -> t2 [label="30 s"]; t2 -> t3 [label="1 min"]; t3 -> t4 [label="2 min"];
      t4 -> t11 [label="4 min, 8 min, ...", style=dashed]; t11 -> t15 [label="6 h each time", style=dashed];
      t15 -> stop [label="fails"];''')


def delivery_retry():
    graph('delivery-retry', 'Tunde marks order 42 as ready. The order and a row in webhook_deliveries are saved '
          'in one transaction, and his tap is answered. Every few seconds the sender takes one due row, signs '
          'it and sends it. If they answer 2xx it is delivered. If not, it gets a later time and is tried '
          'again', f'''
      tap [label="Tunde taps ready"];
      row [label="one transaction:\\norder ready + delivery saved"];
      take [label="the sender takes\\none due delivery"];
      send [label="sign and send"];
      done [label="delivered", {OK}];
      tap -> row; row -> take [label="a few seconds later", style=dashed]; take -> send;
      send -> done [label="2xx"]; send -> take [label="anything else:\\nwait longer"];''')


def receipt_tx():
    graph('receipt-tx', 'One transaction does three things: the payment becomes succeeded, the order gets '
          'paid_at, and the job send-receipt is written down. If any of them fails, none of them is saved. A '
          'second webhook finds the payment succeeded and adds nothing', f'''
      news [label="webhook: Ada paid"];
      subgraph cluster_tx {{ label="one transaction: all three, or none"; fontname="{FONT}"; fontsize=12; style="rounded,dashed"; color="{INK}";
        a [label="payment succeeded"]; b [label="order paid"]; c [label="job send-receipt"]; a -> b -> c; }}
      worker [label="later: a worker\\nsends the email", {OK}];
      news -> a; c -> worker [style=dashed];''')


def two_programs():
    graph('two-programs', 'Two programs share one PostgreSQL. The app answers customers and writes jobs. The '
          'worker takes jobs that are due, does them, and marks them done. It renews its lease every 20 '
          'seconds. If it dies, the lease runs out after a minute and another worker takes the job', f'''
      app [label="the app, port 8080\\nanswers customers"];
      db [label="PostgreSQL\\ntable jobs", shape=cylinder, fillcolor="#ffffff"];
      w1 [label="worker 1\\ndied: lease runs out in 60 s", {BAD}];
      w2 [label="worker 2\\nrenews its lease every 20 s", {OK}];
      out [label="emails, webhooks", fillcolor="#ffffff"];
      app -> db [label="writes jobs"]; db -> w1 [style=dashed]; db -> w2 [label="takes jobs"]; w2 -> out;''')


def delayed():
    graph('delayed', 'An order is collected at 13:00. In the same transaction a job is written down with run_at '
          '14:00. Until then no worker can take it, and restarting changes nothing. At 14:00 a worker takes '
          'it, checks that the order is still collected, and sends the email', f'''
      add [label="13:00\\norder collected\\n+ job with run_at 14:00"];
      wait [label="until 14:00\\nno worker can take it\\nrestarts change nothing"];
      check [label="14:00\\nstill collected?"];
      mail [label="email to Ada", {OK}]; no [label="do nothing"];
      add -> wait -> check; check -> mail [label="yes"]; check -> no [label="no"];''')


def sweeper():
    graph('sweeper', 'Three workers look at the clock every minute and all write down check-payments for 14:00. '
          'The database keeps the first and ignores the others, because kind and about are unique. One worker '
          'takes the job and asks Paystack about every payment that is still open', f'''
      a [label="worker 1, 14:00"]; b [label="worker 2, 14:00"]; c [label="worker 3, 14:01"];
      job [label="one job\\ncheck-payments, 14:00"];
      ask [label="one worker asks Paystack\\nabout every open payment", {OK}];
      a -> job [label="first: kept"]; b -> job [label="ignored", style=dashed];
      c -> job [label="ignored", style=dashed]; job -> ask;''')


def slot_claim():
    graph('slot-claim', 'Two workers plan at the same moment, and both write down daily-summary for 9 December. '
          'The database keeps one. Worker A takes it and dies. Its lease runs out after a minute, and worker '
          'B takes the same job as its second try and finishes it', f'''
      plan [label="A and B both plan\\ndaily-summary, 9 December"];
      job [label="the database\\nkeeps one job"];
      a [label="A takes it: try 1\\nand dies", {BAD}];
      b [label="B takes it: try 2\\ndone", {OK}];
      plan -> job -> a; a -> b [label="lease runs out\\nafter 60 s"];''')


def catchup():
    days = ''.join(f'{d} [label="{d}", {OK}];' for d in ('Mon', 'Tue', 'Wed', 'Thu'))
    graph('catchup', 'The workers were off from Tuesday early until Friday at 10:00. The last summary that was '
          'sent is for Sunday. On Friday the summaries for Monday, Tuesday, Wednesday and Thursday are due, '
          'and each is sent once. The clean-up runs only once, for Thursday', f'''
      sun [label="Sun\\nsent on Monday"];
      back [label="Friday 10:00\\na worker is back\\nwhich days are missing?"];
      {days} clean [label="Thu", {OK}];
      sun -> back; back -> Mon [label="summary"]; back -> Tue; back -> Wed; back -> Thu; back -> clean [label="clean-up"];''')


if __name__ == '__main__':
    models()
    for draw in (checkout, checkout_retry, webhook_check, settle_once, backoff, delivery_retry,
                 receipt_tx, two_programs, delayed, sweeper, slot_claim, catchup):
        draw()
