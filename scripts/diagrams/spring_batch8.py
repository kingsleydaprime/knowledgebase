"""Draw the pictures for Spring Boot batch 8 (backend/frameworks/spring-boot, lessons 044-049).

    python3 scripts/diagrams/spring_batch8.py      # run from the vault root

Output: backend/images/sb8-*.svg. The numbers in the pictures are worked out by models() first,
with the same rules as the lessons' Java, so a picture can't disagree with its lesson.
"""
import os
import re
import sys
from datetime import datetime
from zoneinfo import ZoneInfo

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from svgkit import FONT, INK, save_dot  # noqa: E402
from backend_networking import FILL  # noqa: E402

OUT = os.path.join('backend', 'images')
OK, BAD, GREY = f'fillcolor="{FILL["ok"]}"', 'fillcolor="#fee2e2"', 'fillcolor="#f3f4f6"'


def graph(name, title, body, rankdir='LR'):
    assert not set('[]()') & set(title), title
    body = re.sub(r'(-> \w+ \[label="[^"]*)"', r'\1\\n "', body)   # an empty line lifts the text off its arrow
    save_dot(f'digraph {{ bgcolor="white"; pad=0.25; rankdir={rankdir}; nodesep=0.35; ranksep=0.5;\n'
             f'node [fontname="{FONT}", fontsize=13, shape=box, style="rounded,filled", fillcolor="{FILL["svc"]}", '
             f'color="{INK}", penwidth=1.3, margin="0.15,0.07"];\n'
             f'edge [fontname="{FONT}", fontsize=11, color="{INK}", fontcolor="#374151", arrowsize=0.8];\n'
             f'{body}\n}}', 'sb8-' + name + '.svg', title, OUT)


# ---------------------------------------------------------------- models of the Java

DIGITS = '0123456789abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ'


def base62_of(number):
    code = ''
    while True:
        number, digit = divmod(number, 62)
        code = DIGITS[digit] + code
        if number == 0:
            return code


def lagos_day(utc):
    return datetime.fromisoformat(utc + '+00:00').astimezone(ZoneInfo('Africa/Lagos')).day


def models():
    capture = {'customers': -300000, 'mama_put': 285500, 'paystack_fees': 14500}
    refund = {'mama_put': -300000, 'customers': 300000}
    assert sum(capture.values()) == 0 and sum(refund.values()) == 0
    total = {account: capture[account] + refund.get(account, 0) for account in capture}
    assert total == {'customers': 0, 'mama_put': -14500, 'paystack_fees': 14500}

    assert [lagos_day('2026-12-' + t) for t in ('08T22:59', '08T23:15', '09T12:00', '09T23:30')] == [8, 9, 9, 10]
    assert (base62_of(238_328), base62_of(238_329), base62_of(1_000_000), base62_of(14_776_335)) == ('1000', '1001', '4c92', 'ZZZZ')

    # a bucket: 5 guesses in 15 minutes, written down as the minute when it's full again
    full_at, answers = 0, []
    for _ in range(6):
        allowed = full_at + 3 <= 15
        full_at += 3 * allowed
        answers.append(allowed)
    assert answers == [True] * 5 + [False] and full_at == 15

    assert (300 * 60, 60 // 10 * 3) == (18_000, 18)


# ---------------------------------------------------------------- 044, 045: payments

def ledger():
    graph('ledger', 'Two movements for one order. The capture takes 300000 kobo from customers and gives '
          '285500 to Mama and 14500 to Paystack. The refund takes 300000 from Mama and gives them back. '
          'Each movement adds up to zero', f'''
      subgraph cluster_a {{ label="capture: Ada pays"; fontname="{FONT}"; fontsize=12; style="rounded,dashed"; color="{INK}";
        a [label="customers   -300000\\nmama_put   +285500\\npaystack_fees   +14500"]; az [label="together 0", {OK}]; }}
      subgraph cluster_b {{ label="refund: Ada gets it back"; fontname="{FONT}"; fontsize=12; style="rounded,dashed"; color="{INK}";
        b [label="mama_put   -300000\\ncustomers   +300000"]; bz [label="together 0", {OK}]; }}
      end [label="at the end\\ncustomers   0\\nmama_put   -14500\\npaystack_fees   +14500"];
      a -> az [style=invis]; b -> bz [style=invis];
      az -> end; bz -> end;''')


def refund_states():
    graph('refund-states', 'The life of a refund. Requested, then sending before we call Paystack. With a number '
          'it is pending, with a no it is failed. Without an answer it stays in sending and is never sent again. '
          'When the bank is done it is processed, and only then it goes into the books', f'''
      requested -> sending [label="before we\\ncall Paystack"];
      sending -> pending [label="Paystack gives\\na number"];
      sending -> failed [label="Paystack says no"];
      waits [label="no answer: it stays in sending,\\nand we never send it again.\\nWe look in Paystack's list", {GREY}];
      sending -> waits [style=dashed, dir=none];
      pending -> processed [label="the bank is done"];
      pending -> failed [label="the bank refuses"];
      processed [label="processed\\nnow it's in the books", {OK}];
      failed [{BAD}];''')


def day_window():
    graph('day-window', 'We ask Paystack for three days in UTC and keep one day in Lagos, from 23:00 UTC on the '
          '8th to 23:00 UTC on the 9th. 22:59 UTC on the 8th belongs to the 8th, 23:15 on the 8th and 12:00 on '
          'the 9th belong to the 9th, 23:30 on the 9th belongs to the 10th', f'''
      subgraph cluster_all {{ label="what we ask Paystack for: 8 to 10 December, UTC"; fontname="{FONT}"; fontsize=12; style="rounded,dashed"; color="{INK}";
        a [label="8 Dec, 22:59 UTC\\nin Lagos 23:59 on the 8th", {GREY}];
        subgraph cluster_day {{ label="9 December in Lagos"; style="rounded,filled"; fillcolor="#f0fdf4";
          b [label="8 Dec, 23:15 UTC\\nin Lagos 00:15 on the 9th", {OK}];
          c [label="9 Dec, 12:00 UTC\\nin Lagos 13:00 on the 9th", {OK}]; }}
        d [label="9 Dec, 23:30 UTC\\nin Lagos 00:30 on the 10th", {GREY}]; }}
      a -> b -> c -> d;''')


def reconcile():
    graph('reconcile', 'Five payments of 9 December. mp-41 and mp-42 match. mp-43 is paid at Paystack and still '
          'started here, so it is settled now. mp-44 has another amount, so a person must look. mp-45 is only '
          'here, so we ask once more, and then a person must look', f'''
      lists [label="Paystack's list\\nand our list"];
      ok [label="matched", {OK}]; now [label="settled now", {OK}]; person [label="a person must look", {BAD}];
      again [label="ask Paystack\\nonce more"];
      lists -> ok [label="mp-41, mp-42: on both"];
      lists -> now [label="mp-43: started here"];
      lists -> person [label="mp-44: 200000, not 250000"];
      lists -> again [label="mp-45: only here"];
      again -> person [label="still unknown"];''')


# ---------------------------------------------------------------- 046, 047: caching

def cache_aside():
    graph('cache-aside', 'A request for the menu looks into Redis first. If the copy is there, the answer goes back. '
          'If not, or if Redis is silent for 200 milliseconds, one request asks PostgreSQL, the others wait for '
          'it, and the answer is kept for 10 to 11 seconds', f'''
      ask [label="show me the menu"]; redis [label="Redis:\\nis there a copy?"];
      answer [label="the answer", {OK}];
      one [label="one request loads,\\nthe others wait for it"]; pg [label="PostgreSQL"];
      ask -> redis; redis -> answer [label="yes"];
      redis -> one [label="no, or no answer\\nin 200 ms"];
      one -> pg; pg -> answer [label="keep a copy\\nfor 10 to 11 s"];''')


def generations():
    graph('generations', 'Two readers and one change. The first gets 1500 under menu:7:dish:1. The change is '
          'committed, and then the number goes from 7 to 8. The next reader asks for menu:8:dish:1, finds '
          'nothing, and loads 2000. The old copy is never read again', f'''
      r1 [label="a reader\\nmenu:7:dish:1\\n1,500 naira"];
      db [label="Mama's change\\nis committed\\nin PostgreSQL"];
      num [label="gen:menu\\n7 becomes 8"];
      r2 [label="the next reader\\nmenu:8:dish:1\\nnothing there, so load:\\n2,000 naira", {OK}];
      old [label="menu:7:dish:1\\nnobody reads it any more,\\nand it ends by itself", {GREY}];
      r1 -> db -> num -> r2; num -> old [style=dashed];''')


def etag():
    graph('etag', 'A phone and the menu. First it gets everything with a fingerprint. For 10 seconds it does not '
          'ask at all. Then it asks with the fingerprint and gets 304 without a body. After a new price the '
          'fingerprint is different, and it gets everything again', f'''
      a [label="first time\\n200, the whole menu\\nETag A, max-age=10"];
      b [label="within 10 seconds\\nit doesn't ask\\nand shows its copy", {OK}];
      c [label="later: still A?\\n304, no body", {OK}];
      d [label="after a new price: still A?\\n200, the whole menu\\nETag B"];
      a -> b -> c -> d;''')


def shared_limits():
    graph('shared-limits', 'Three copies of the app ask one key in a second Redis, which says when the bucket is full '
          'again. Five guesses are allowed in total, and the sixth is refused, whichever copy gets it. If that Redis '
          'is down, each copy counts alone, up to five', f'''
      who [label="wrong passwords\\nfor Ada"];
      a [label="app, copy 1"]; b [label="app, copy 2"]; c [label="app, copy 3"];
      row [label="Redis only for limits\\nguess:ada@example.com\\nfull again at 12:15"];
      yes [label="guesses 1 to 5\\nare checked", {OK}]; no [label="guess 6: 429", {BAD}];
      alone [label="that Redis is down:\\neach copy counts alone,\\nup to 5", {GREY}];
      who -> a; who -> b; who -> c; a -> row; b -> row; c -> row; row -> yes; row -> no;
      c -> alone [style=dashed];''')


# ---------------------------------------------------------------- 048, 049: short links

def base62():
    numbers = [238_328, 238_329, 1_000_000, 14_776_335]
    boxes = '\n'.join(f'n{i} [label="{n:,}"]; c{i} [label="{base62_of(n)}", {OK}]; n{i} -> c{i};' for i, n in reversed(list(enumerate(numbers))))
    graph('base62', 'Numbers and their codes in base 62. 238328 is 1000, 238329 is 1001, 1000000 is 4c92, and '
          '14776335 is ZZZZ, the last one with four characters', boxes)


def redirect_answers():
    graph('redirect-answers', 'What a short link answers. A code we do not know: 404. Switched off or over: 410. '
          'All others: 302 with the address in Location, and the phone asks us again with every click', f'''
      ask [label="GET /l/1000"]; known [label="do we know\\nthe code?"]; over [label="switched off,\\nor over?"];
      no [label="404\\na small page", {BAD}]; gone [label="410\\nThis special is over.", {BAD}];
      go [label="302\\nLocation: the long address", {OK}];
      ask -> known; known -> no [label="no"]; known -> over [label="yes"];
      over -> gone [label="yes"]; over -> go [label="no"];
      go -> ask [label="the next click asks us again", style=dashed, constraint=false];''')


def hot_link():
    graph('hot-link', 'One minute of the Friday special with 300 clicks a second. 18000 clicks reach three copies '
          'of the app. Each looks into PostgreSQL once every 10 seconds, so the database is asked 18 times', f'''
      clicks [label="18,000 clicks\\nin one minute"];
      a [label="app, copy 1\\nremembers for 10 s"]; b [label="app, copy 2\\nremembers for 10 s"]; c [label="app, copy 3\\nremembers for 10 s"];
      pg [label="PostgreSQL\\nis asked 18 times", {OK}];
      clicks -> a [label="6,000"]; clicks -> b [label="6,000"]; clicks -> c [label="6,000"];
      a -> pg [label="6"]; b -> pg [label="6"]; c -> pg [label="6"];''')


def click_flush():
    graph('click-flush', '300 clicks a second on three copies of the app. Each counts in memory and writes once a '
          'second, so PostgreSQL gets 3 writes a second. A copy that is asked to stop writes first. One that '
          'crashes loses what it counted since its last write', f'''
      clicks [label="300 clicks\\na second"];
      a [label="app, copy 1\\ncounts in memory"]; b [label="app, copy 2\\ncounts in memory"]; c [label="app, copy 3\\ncounts in memory"];
      pg [label="PostgreSQL\\n3 writes a second", {OK}];
      stop [label="asked to stop:\\nwrites first, loses nothing", {OK}]; crash [label="crash:\\nloses what it counted\\nsince its last write", {BAD}];
      clicks -> a; clicks -> b; clicks -> c;
      a -> pg [label="once a second"]; b -> pg [label="once a second"]; c -> pg [label="once a second"];
      pg -> stop [style=invis]; pg -> crash [style=invis];''')


if __name__ == '__main__':
    models()
    for draw in (ledger, refund_states, day_window, reconcile, cache_aside, generations, etag, shared_limits,
                 base62, redirect_answers, hot_link, click_flush):
        draw()
