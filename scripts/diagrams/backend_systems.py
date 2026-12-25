"""Draw the pictures for backend section 16, Build Real Systems, as small SVG files.

    python3 scripts/diagrams/backend_systems.py      # run from the vault root

The lessons' labs were run on 2026-12-25, so the numbers here are the ones the lessons work out from each lab's
settings, asserted against them. When a lab is run, put its measured numbers here and in the lesson together.
Output: backend/images/br-*.svg.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from svgkit import INK, PIX, FONT, TRUE as RED, ACCENT as GREEN, Svg, save_dot  # noqa: E402
from backend_networking import FILL, GREY, MUTED, ORANGE  # noqa: E402

OUT = os.path.join('backend', 'images')


def graph(name, title, body, rankdir='LR', extra=''):
    src = (f'digraph {{ bgcolor="white"; pad=0.25; rankdir={rankdir}; nodesep=0.35; ranksep=0.5; {extra}\n'
           f'node [fontname="{FONT}", fontsize=13, shape=box, style="rounded,filled", fillcolor="{FILL["svc"]}", '
           f'color="{INK}", penwidth=1.3, margin="0.15,0.07"];\n'
           f'edge [fontname="{FONT}", fontsize=11, color="{INK}", fontcolor="#374151", arrowsize=0.8];\n'
           f'{body}\n}}')
    save_dot(src, 'br-' + name + '.svg', title, OUT)


def bars(name, title, labels, values, unit, width=700, colors=None, fmt='{:,}', left=300):
    h = 70 + 40 * len(values)
    s = Svg(width, h, title)
    vmax = max(values)
    x0, w = left, width - left - 120
    for i, (lab, v) in enumerate(zip(labels, values)):
        y = 30 + i * 40
        s.text(x0 - 10, y + 19, lab, 13, anchor='end')
        s.rect(x0, y + 4, max(2, w * v / vmax), 22, colors[i] if colors else PIX)
        s.text(x0 + max(2, w * v / vmax) + 8, y + 20, fmt.format(v) + unit, 12.5, anchor='start', color=MUTED)
    s.text(width / 2, h - 14, title, 12, color=MUTED)
    s.save(f'br-{name}.svg', OUT)


# ---------------------------------------------------------------- 01 A URL Shortener

def shortener():
    graph('shortener', 'The URL shortener: create, redirect through a cache, count clicks in memory', f'''
      staff [label="Mama Put staff\\nPOST /links", fillcolor="{FILL['client']}"];
      phone [label="customer\\nGET mpt.ng/4dXa", fillcolor="{FILL['client']}"];
      app [label="shortener"];
      cache [label="cache\\ncode → URL", fillcolor="{FILL['cache']}"];
      counts [label="click counts\\nin memory", fillcolor="{FILL['cache']}"];
      db [label="PostgreSQL\\nlinks: code, url, clicks\\ncodes from a sequence", fillcolor="{FILL['db']}", shape=cylinder];
      staff -> app [label="check URL, new code"]; app -> db [label="INSERT"];
      phone -> app; app -> cache [label="1. look up"]; cache -> db [label="2. on a miss", style=dashed];
      app -> phone [label="302 to the menu", constraint=false];
      app -> counts [label="+1"]; counts -> db [label="flush every second\\nUPDATE … clicks + n"];''')


def zipf():
    links, cache = 2000, 200
    h = [0.0]
    for k in range(1, links + 1):
        h.append(h[-1] + 1 / k)
    share = h[cache] / h[links]
    assert round(share * 100) == 72
    s = Svg(720, 280, f'Share of clicks taken by the most-clicked links, of {links:,} (link k clicked 1/k as often as link 1)')
    x0, w, y0, ht = 80, 580, 220, 170
    pts = [f'{x0 + w * k / links:.1f},{y0 - ht * h[k] / h[links]:.1f}' for k in range(0, links + 1, 10)]
    s.path('M' + ' L'.join(pts), PIX, 2.4)
    s.line(x0, y0, x0 + w, y0, INK, 1)
    s.line(x0, y0, x0, y0 - ht, INK, 1)
    mx, my = x0 + w * cache / links, y0 - ht * share
    s.line(mx, y0, mx, my, RED, 1.4, dash='4,3')
    s.line(x0, my, mx, my, RED, 1.4, dash='4,3')
    s.circle(mx, my, 4, RED)
    s.text(mx + 10, my + 18, f'the top {cache} links (a tenth): {share:.0%} of clicks', 12, color=RED, anchor='start')
    for k in (0, 500, 1000, 1500, 2000):
        s.text(x0 + w * k / links, y0 + 16, f'{k:,}', 10.5, color=MUTED)
    for p in (0, 50, 100):
        s.text(x0 - 8, y0 - ht * p / 100 + 4, f'{p}%', 10.5, color=MUTED, anchor='end')
    s.text(x0 + w / 2, y0 + 36, 'links, most clicked first', 11.5, color=MUTED)
    s.text(360, 22, 'A 200-entry cache answers about 61% of redirects', 12.5)
    s.save('br-zipf.svg', OUT)


# ---------------------------------------------------------------- 02 Payment Processing

def payments():
    graph('payments', 'Payments: signed webhooks, applied once, forward only, posted to a balanced ledger', f'''
      prov [label="payment provider", fillcolor="{FILL['client']}"];
      hook [label="webhook handler\\n1. verify signature\\n2. skip event ids already seen\\n3. move status forward only"];
      db [label="PostgreSQL, one transaction\\npayments: created → authorized → captured → refunded\\nprovider_events: ids applied\\nledger: entries adding to 0", fillcolor="{FILL['db']}", shape=cylinder];
      rec [label="daily reconcile job"];
      report [label="provider's settlement report", fillcolor="{FILL['client']}"];
      prov -> hook [label="signed event\\n(maybe twice, maybe late)"]; hook -> db;
      report -> rec; rec -> db [label="compare each payment"];
      rec -> diff [label="missing or different"]; diff [label="list for a person to check", fillcolor="{FILL['bad']}"];''')


def ledger():
    amount, fee = 3000, round(3000 * 0.015)
    rows = [("customer's card", -amount), ("Mama Put's revenue", amount - fee), ('provider fees', fee)]
    assert fee == 45 and sum(v for _, v in rows) == 0
    s = Svg(720, 230, 'A captured ₦30 payment as ledger entries, in kobo')
    mid, scale = 430, 200 / amount
    for i, (label, v) in enumerate(rows):
        y = 40 + i * 44
        s.text(210, y + 18, label, 13, anchor='end')
        x = mid if v > 0 else mid + v * scale
        s.rect(x, y + 3, max(2, abs(v) * scale), 22, GREEN if v > 0 else RED)
        s.text(mid + 8 + v * scale if v > 0 else mid + v * scale + 8, y + 19, f'{v:+,}'.replace('-', '−'), 12.5,
               color=MUTED if v > 0 else 'white', anchor='start')
    s.line(mid, 30, mid, 170, INK, 1.2)
    s.text(mid, 195, 'total: −3,000 + 2,955 + 45 = 0', 13, weight='bold')
    s.text(mid, 216, 'every movement adds up to zero, so no money appears or disappears', 11.5, color=MUTED)
    s.save('br-ledger.svg', OUT)


# ---------------------------------------------------------------- 03 A Notification Platform

def notify():
    graph('notify', 'The notification platform: one place decides how each event reaches the customer', f'''
      svc [label="orders, payments,\\nriders, marketing", fillcolor="{FILL['client']}"];
      q [label="event queue", fillcolor="{FILL['cache']}"];
      d [label="seen this event id\\nin the last day?"]; p [label="customer's preferences\\n(or the defaults)"];
      c [label="promo: over 5 today?\\npromo at 22:00–07:00 Lagos?"];
      held [label="held until 07:00\\nreleased by a job", fillcolor="{FILL['cache']}"];
      sms [label="SMS: sms-a, then sms-b"]; push [label="push"]; email [label="email"];
      failed [label="failed: retry job\\nwith backoff", fillcolor="{FILL['bad']}"];
      svc -> q -> d; d -> drop [label="yes"]; drop [label="skip", fillcolor="{FILL['client']}"];
      d -> p [label="no"]; p -> c; c -> held [label="quiet hours"]; c -> sms; c -> push; c -> email;
      sms -> failed [label="both down", style=dashed];''')


# ---------------------------------------------------------------- 04 A Distributed Job Scheduler

def scheduler():
    graph('scheduler', 'Three copies tick; the row lock gives each due slot to one of them', f'''
      a [label="copy a: tick"]; b [label="copy b: tick"]; c [label="copy c: tick"];
      db [label="schedules\\nrelease-promos: every 300 s\\nnext_due 10:05, lease_until —", fillcolor="{FILL['db']}", shape=cylinder];
      runs [label="runs\\nunique (schedule, due)", fillcolor="{FILL['db']}", shape=cylinder];
      a -> db [label="FOR UPDATE SKIP LOCKED\\ngets the row"];
      b -> db [label="row locked: skips it", style=dashed, color="{GREY}"];
      c -> db [label="row locked: skips it", style=dashed, color="{GREY}"];
      db -> runs [label="a inserts the 10:05 run,\\nnext_due → 10:10,\\nlease until 10:07"];
      fin [label="finish: clears the lease\\nif it's still this run's"]; runs -> fin [style=dashed];''', rankdir='TB')


def copies():
    copies_, slots = 3, 12
    assert copies_ * slots == 36
    bars('copies', 'An hour of a 5-minute job on 3 copies: runs', ['a timer in each copy', 'ticking the shared table'],
         [copies_ * slots, slots], ' runs', colors=[RED, GREEN], left=220)


def overlap():
    s = Svg(720, 200, 'Reconciliation every minute: a run that takes 90 seconds')
    x0, w = 80, 560
    x = lambda sec: x0 + w * sec / 180
    s.line(x0, 140, x0 + w, 140, INK, 1)
    for sec, label in [(0, '10:00'), (60, '10:01'), (120, '10:02'), (180, '10:03')]:
        s.line(x(sec), 136, x(sec), 144, INK, 1)
        s.text(x(sec), 160, label, 11, color=MUTED)
    s.rect(x(0), 50, x(90) - x(0), 26, PIX)
    s.text((x(0) + x(90)) / 2, 67, 'run 1 (lease held)', 11.5, color='white')
    s.rect(x(120), 50, x(170) - x(120), 26, PIX)
    s.text((x(120) + x(170)) / 2, 67, 'run 2', 11.5, color='white')
    for sec, label, color in [(0, 'claimed', GREEN), (60, 'skipped: still running', RED), (120, 'claimed', GREEN)]:
        s.circle(x(sec), 110, 6, color)
        s.text(x(sec), 128 - 32, label, 11, color=color)
    s.text(360, 188, 'never two runs at once: the 10:01 slot is skipped, not started on top of run 1', 11.5, color=MUTED)
    s.save('br-overlap.svg', OUT)


# ---------------------------------------------------------------- 05 A Real-Time Messaging System

def chat():
    graph('chat', 'Live order chat across two servers, with PostgreSQL as the record and the bus', f'''
      ada [label="Ada's phone", fillcolor="{FILL['client']}"]; tunde [label="Tunde's phone\\n(last seen: 3)", fillcolor="{FILL['client']}"];
      s1 [label="server 1\\nLISTEN chat"]; s2 [label="server 2\\nLISTEN chat"];
      db [label="PostgreSQL, one transaction:\\nlock chat 512, seq = last + 1\\nINSERT message\\nNOTIFY chat", fillcolor="{FILL['db']}", shape=cylinder];
      ada -> s1 [label="send, client id a-4"]; s1 -> db;
      db -> s1 [label="on commit", style=dashed]; db -> s2 [label="on commit", style=dashed];
      s1 -> ada [label="seq 4"]; s2 -> tunde [label="seq 4"];
      tunde -> s2 [label="reconnect: after 3\\n→ history", style=dotted, constraint=false];''')


def fanout():
    bars('fanout', "Ada sends 3 messages through server 1: what Tunde, on server 2, sees",
         ["servers that don't share", 'both listening on PostgreSQL'], [0, 3], ' messages', colors=[RED, GREEN], left=260)


def catchup():
    s = Svg(720, 190, "Tunde's phone: messages 1 to 9 of order 512's chat")
    x0, bw = 70, 64
    kinds = {1: 'live', 2: 'live', 3: 'live', 9: 'live'}
    for n in range(1, 10):
        kind = kinds.get(n, 'history')
        x = x0 + (n - 1) * bw
        s.rect(x, 60, bw - 6, 40, FILL['ok'] if kind == 'live' else FILL['cache'], INK, 0.8)
        s.text(x + (bw - 6) / 2, 85, str(n), 14, weight='bold')
    s.rect(x0 + 3 * bw - 3, 44, 5 * bw, 64, 'none', RED, 1.4)
    s.text(x0 + 5.5 * bw - 3, 36, 'in the tunnel: sent while he was away', 11.5, color=RED)
    s.text(x0 + 1.5 * bw - 3, 126, 'live, server 2', 11, color=MUTED)
    s.text(x0 + 5.5 * bw - 3, 126, 'history after 3, on reconnecting to server 1', 11, color=MUTED)
    s.text(x0 + 8.5 * bw - 3, 126, 'live, server 1', 11, color=MUTED)
    s.text(360, 175, 'each number shown once, in order, whichever server he comes back to', 11.5, color=MUTED)
    s.save('br-catchup.svg', OUT)


if __name__ == '__main__':
    shortener(); zipf()
    payments(); ledger()
    notify()
    scheduler(); copies(); overlap()
    chat(); fanout(); catchup()
