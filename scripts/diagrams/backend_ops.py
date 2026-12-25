"""Draw the pictures for backend section 14, Production Engineering, as small SVG files.

    python3 scripts/diagrams/backend_ops.py      # run from the vault root

The lessons' labs were run on 2026-12-25. Lesson 04's numbers are exact (its lab is arithmetic on a fixed month,
recomputed here); the others are worked out from each lab's settings and asserted against them.
Output: backend/images/bo-*.svg.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from svgkit import INK, PIX, FONT, TRUE as RED, ACCENT as GREEN, Svg, save_dot  # noqa: E402
from backend_networking import FILL, GREY, MUTED, ORANGE  # noqa: E402
from backend_messaging import Timeline  # noqa: E402

OUT = os.path.join('backend', 'images')


def graph(name, title, body, rankdir='LR', extra=''):
    src = (f'digraph {{ bgcolor="white"; pad=0.25; rankdir={rankdir}; nodesep=0.35; ranksep=0.5; {extra}\n'
           f'node [fontname="{FONT}", fontsize=13, shape=box, style="rounded,filled", fillcolor="{FILL["svc"]}", '
           f'color="{INK}", penwidth=1.3, margin="0.15,0.07"];\n'
           f'edge [fontname="{FONT}", fontsize=11, color="{INK}", fontcolor="#374151", arrowsize=0.8];\n'
           f'{body}\n}}')
    save_dot(src, 'bo-' + name + '.svg', title, OUT)


def bars(name, title, labels, values, unit, width=700, colors=None, fmt='{:,}', left=250):
    h = 70 + 40 * len(values)
    s = Svg(width, h, title)
    vmax = max(values)
    x0, w = left, width - left - 160
    for i, (lab, v) in enumerate(zip(labels, values)):
        y = 30 + i * 40
        s.text(x0 - 10, y + 19, lab, 13, anchor='end')
        s.rect(x0, y + 4, max(2, w * v / vmax), 22, colors[i] if colors else PIX)
        s.text(x0 + w * v / vmax + 8, y + 20, fmt.format(v) + unit, 12.5, anchor='start', color=MUTED)
    s.text(width / 2, h - 14, title, 12, color=MUTED)
    s.save(f'bo-{name}.svg', OUT)


class Line(Timeline):
    def save(self, name):
        self.s.save(f'bo-{name}.svg', OUT)


# ---------------------------------------------------------------- Observability 1 and 2 (labs 01, 02)

def request_id():
    s = Svg(720, 250, '100 orders at once: text lines against lines with a request id')
    texts = ['order received', 'price looked up', 'order received', 'payment taken', 'order saved', 'payment taken']
    s.text(170, 30, 'plain text', 13, weight='bold')
    for i, t in enumerate(texts):
        s.text(40, 56 + i * 24, f'12:41:0{i} INFO {t}', 11.5, anchor='start', color=MUTED)
    s.text(530, 30, 'filtered by request_id = 7f3a', 13, weight='bold')
    story = ['order received', 'price looked up', 'payment taken (300 ms)', 'order saved', 'request finished, 312 ms']
    for i, t in enumerate(story):
        s.rect(380, 42 + i * 28, 310, 22, '#d1fae5' if i != 2 else '#fef3c7', INK, 0.6)
        s.text(390, 57 + i * 28, f'"request_id":"7f3a" {t}', 11, anchor='start')
    s.text(360, 235, 'which "payment taken" was slow? the id answers it', 12, color=MUTED)
    s.save('bo-request-id.svg', OUT)


FAST, SLOW = 980, 20
MEAN = (FAST * 10 + SLOW * 800) / 1000
P99 = 500 + 500 * ((990 - FAST) / SLOW)
assert 25 <= MEAN <= 27 and P99 == 750


def percentiles():
    s = Svg(720, 230, '1,000 order times, sorted, with the mean and the p99')
    x0, w, y0, h = 60, 600, 190, 150
    for i in range(1000):
        v = 800 if i >= FAST else 10
        x = x0 + w * i / 1000
        s.line(x, y0, x, y0 - h * v / 800, RED if v > 100 else PIX, 0.7)
    for label, v, c in [(f'mean {MEAN:.0f} ms', MEAN, ORANGE), (f'p99 {P99:.0f} ms', P99, RED)]:
        y = y0 - h * v / 800
        s.line(x0, y, x0 + w, y, c, 1.4, dash='5,3')
        s.text(x0 + 6, y - 5, label, 11.5, anchor='start', color=c)
    s.text(360, 215, 'each line is one request; the 20 slow ones are on the right', 12, color=MUTED)
    s.save('bo-percentiles.svg', OUT)


# ---------------------------------------------------------------- Distributed Tracing (lab 03)

SPANS = [('gateway', 'POST /orders', 0, 425, 0), ('gateway', 'check login', 1, 4, 1),
         ('orders', 'POST /orders', 6, 421, 1), ('orders', 'INSERT orders', 7, 22, 2), ('orders', 'call payments', 23, 420, 2),
         ('payments', 'POST /charges', 24, 425 - 1, 3), ('payments', 'card provider charge', 25, 425 - 2, 4)]
assert len(SPANS) == 7            # the lab's trace: 2 spans in the gateway, 3 in orders, 2 in payments


def trace():
    s = Svg(740, 60 + 30 * len(SPANS), "One order's trace as a waterfall (ms)")
    x0, w, tmax = 260, 400, 430
    colors = {'gateway': '#e0e7ff', 'orders': '#dbeafe', 'payments': '#fef3c7'}
    for i, (svc, name, a, b, depth) in enumerate(SPANS):
        y = 30 + i * 30
        s.text(x0 - 10 - 0 * depth, y + 15, f'{"  " * depth}{svc}: {name}', 11.5, anchor='end')
        s.rect(x0 + w * a / tmax, y, max(2, w * (b - a) / tmax), 20, colors[svc], INK, 0.6)
        s.text(x0 + w * b / tmax + 4, y + 15, f'{b - a} ms', 10.5, anchor='start', color=MUTED)
    s.save('bo-trace.svg', OUT)


# ---------------------------------------------------------------- SLOs and SLIs (lab 04)

DAY, PER_MIN, SLO = 1440, 1000, 0.999
OUTAGE, SLOW_BURN, BLIP = 10 * DAY + 14 * 60, 20 * DAY, 25 * DAY + 9 * 60
BAD = []
for i in range(30 * DAY):
    b = 1 if i % 5 == 0 else 0
    if OUTAGE <= i < OUTAGE + 20:
        b = PER_MIN
    elif SLOW_BURN <= i < SLOW_BURN + DAY:
        b = 9
    elif i == BLIP:
        b = 300
    BAD.append(b)
TOTAL_BAD = sum(BAD)
ALLOWED = round((1 - SLO) * 30 * DAY * PER_MIN)
assert TOTAL_BAD == 41_607 and ALLOWED == 43_200


def budget():
    parts = [('outage, day 10', 20_000), ('slow day 20', 12_960), ('blip, day 25', 300)]
    background = TOTAL_BAD - sum(v for _, v in parts)
    parts.insert(2, ('background', background))
    left = ALLOWED - TOTAL_BAD
    s = Svg(720, 170, f'The month\'s error budget: {ALLOWED:,} bad requests at 99.9%')
    x, x0, w = 40, 40, 640
    cols = [RED, ORANGE, GREY, PIX]
    for (label, v), c in zip(parts, cols):
        bw = w * v / ALLOWED
        s.rect(x, 50, bw, 34, c)
        if bw > 60:
            s.text(x + bw / 2, 72, f'{v:,}', 11, color='white')
        s.text(x + bw / 2, 104 + (12 if bw < 60 else 0), label, 10.5, color=MUTED)
        x += bw
    s.rect(x, 50, w * left / ALLOWED, 34, '#d1fae5', INK, 0.6)
    s.text(x + 4, 44, f'{left:,} left', 11, anchor='start', color=GREEN)
    s.text(360, 155, f'{TOTAL_BAD:,} spent: {TOTAL_BAD / ALLOWED:.0%}', 12, color=MUTED)
    s.save('bo-budget.svg', OUT)


def burn():
    pre = [0]
    for b in BAD:
        pre.append(pre[-1] + b)
    rate = lambda end, win: ((pre[end + 1] - pre[max(0, end - win + 1)]) / ((end - max(0, end - win + 1) + 1) * PER_MIN)) / (1 - SLO)
    s = Svg(740, 260, 'Burn rate over the last hour, across the month (log scale)')
    x0, w, y0, h = 60, 560, 210, 170
    ly = lambda v: y0 - h * (math.log10(max(v, 0.1)) + 1) / 4          # 0.1 .. 1,000
    for v, label, c in [(14.4, 'page line 14.4', RED), (6, 'ticket line 6', ORANGE), (1, 'on budget', GREY)]:
        s.line(x0, ly(v), x0 + w, ly(v), c, 1, dash='4,3')
        s.text(x0 + w + 4, ly(v) + 4, label, 10, anchor='start', color=c)
    pts = []
    for i in range(0, 30 * DAY, 30):
        pts.append(f'{x0 + w * i / (30 * DAY):.1f},{ly(rate(i, 60)):.1f}')
    s.path('M' + ' L'.join(pts), PIX, 1.4)
    for d in range(0, 31, 5):
        s.text(x0 + w * d / 30, y0 + 16, f'day {d}', 10, color=MUTED)
    s.save('bo-burn.svg', OUT)


# ---------------------------------------------------------------- Chaos Testing (lab 05)

def timeout():
    bars('timeout', 'Payments slowed by 2 seconds: time per call', ['no timeout', '300 ms timeout (fails fast)'],
         [2000, 300], ' ms', colors=[RED, GREEN])


ORDERS, ATTEMPTS, THRESHOLD = 100, 3, 5
assert ORDERS * ATTEMPTS == 300 and THRESHOLD * ATTEMPTS == 15


def breaker_pic():
    bars('breaker', f'Payments down, {ORDERS} orders: calls that reached it', ['retries alone (3 attempts)', 'breaker opening after 5 failures'],
         [ORDERS * ATTEMPTS, THRESHOLD * ATTEMPTS], '', colors=[RED, GREEN], left=270)


# ---------------------------------------------------------------- Profiling (lab 06)

def profile():
    bars('profile', 'Self time by function during 10 searches (an illustration until the lab is run)',
         ['hasTag, sharesTag, includes, some', 'filter, map, spread', 'JSON.stringify', 'HTTP and the rest'],
         [78, 12, 6, 4], '%', colors=[RED, ORANGE, GREY, GREY], left=270)


PER_SEARCH_KB = 17


def leak():
    s = Svg(720, 230, 'Live heap over 200 searches, after garbage collection')
    x0, w, y0, h = 70, 600, 190, 150
    top = 200 * PER_SEARCH_KB / 1000 + 1
    for leakish, c, label in [(True, RED, 'keeping every result'), (False, GREEN, 'not keeping them')]:
        pts = [f'{x0 + w * i / 200:.1f},{y0 - h * ((i * PER_SEARCH_KB / 1000 if leakish else 0) + 0.6) / top:.1f}' for i in range(0, 201, 10)]
        s.path('M' + ' L'.join(pts), c, 2)
        s.text(x0 + w - 4, y0 - h * ((200 * PER_SEARCH_KB / 1000 if leakish else 0) + 0.6) / top - 8, label, 11.5, anchor='end', color=c)
    s.line(x0, y0, x0 + w, y0, INK, 1)
    s.text(x0 + w / 2, y0 + 18, 'requests', 11, color=MUTED)
    s.text(36, y0 - h / 2, 'MB', 11, color=MUTED)
    s.save('bo-leak.svg', OUT)


if __name__ == '__main__':
    request_id(); percentiles(); trace(); budget(); burn(); timeout(); breaker_pic(); profile(); leak()
