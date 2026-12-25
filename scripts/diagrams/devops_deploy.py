"""Draw the pictures for DevOps CI/CD 10-12, Deployment Strategies 1-3, as small SVG files.

    python3 scripts/diagrams/devops_deploy.py      # run from the vault root

The lessons' labs were run on 2026-12-25, so the numbers here are the ones the lessons work out from each lab's
settings; each is asserted. The canary and feature-flag counts are exact (weighted round robin and a hash), and
match the lab's assertions. When a lab is run, put its measured numbers here and in the lesson together.
Output: devops/images/dp-*.svg.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from svgkit import INK, PIX, FONT, TRUE as RED, ACCENT as GREEN, Svg, save_dot  # noqa: E402
from backend_networking import FILL, MUTED, ORANGE  # noqa: E402

OUT = os.path.join('devops', 'images')

# ---------------------------------------------------------------- the labs' settings

BOOT_MS = 1000        # an instance takes 1 s to start (menus loaded, caches warm) before it can answer
EVERY_MS = 20         # the lab's client sends one request every 20 ms
INSTANCES = 3

RECREATE_FAILED = BOOT_MS // EVERY_MS
assert RECREATE_FAILED == 50          # about 50 requests land in the 1-second gap; the lab accepts 30-70
ROLLING_PEAK = INSTANCES + 1          # one new instance at a time beside the old ones
BLUE_GREEN_PEAK = 2 * INSTANCES       # all of blue and all of green, until blue is stopped
assert (ROLLING_PEAK, BLUE_GREEN_PEAK) == (4, 6)
ROLLING_MS = INSTANCES * BOOT_MS      # each new instance boots before the next old one goes
BLUE_GREEN_MS = BOOT_MS               # green's 3 instances boot together
assert (ROLLING_MS, BLUE_GREEN_MS) == (3000, 1000)

CANARY_W, CANARY_N = (90, 10), 1000
CANARY_TO_V2 = CANARY_N * CANARY_W[1] // sum(CANARY_W)
assert CANARY_TO_V2 == 100            # weighted round robin: exactly 10 of every 100
CHECK_AFTER = 200                     # the canary check looks at the first 200 requests
CANARY_FAILED_BEFORE_ROLLBACK = CHECK_AFTER * CANARY_W[1] // sum(CANARY_W)
assert CANARY_FAILED_BEFORE_ROLLBACK == 20   # a v2 that fails every call hurts 20 requests, not 200


def fnv_bucket(key):
    """The lab's bucket(): FNV-1a, 32 bits, mod 100."""
    h = 0x811c9dc5
    for ch in key:
        h ^= ord(ch)
        h = (h * 0x01000193) & 0xFFFFFFFF
    return h % 100


USERS = [f'user-{i}' for i in range(1, 1001)]
FLAG_ON = {p: sum(fnv_bucket(f'new-checkout:{u}') < p for u in USERS) for p in (10, 50)}
assert FLAG_ON == {10: 107, 50: 509}, FLAG_ON   # the lab asserts the same counts
assert 80 <= FLAG_ON[10] <= 120 and 450 <= FLAG_ON[50] <= 550, FLAG_ON
STILL_ON = all(fnv_bucket(f'new-checkout:{u}') < 50 for u in USERS if fnv_bucket(f'new-checkout:{u}') < 10)
assert STILL_ON                       # raising 10% to 50% keeps every user who already had it
assert fnv_bucket("new-checkout:user-1") == 63


def graph(name, title, body, rankdir='LR'):
    src = (f'digraph {{ bgcolor="white"; pad=0.25; rankdir={rankdir}; nodesep=0.35; ranksep=0.5;\n'
           f'node [fontname="{FONT}", fontsize=13, shape=box, style="rounded,filled", fillcolor="{FILL["svc"]}", '
           f'color="{INK}", penwidth=1.3, margin="0.15,0.07"];\n'
           f'edge [fontname="{FONT}", fontsize=11, color="{INK}", fontcolor="#374151", arrowsize=0.8];\n'
           f'{body}\n}}')
    save_dot(src, 'dp-' + name + '.svg', title, OUT)


def bars(name, title, labels, values, unit, colors, fmt='{:,}', width=700, left=270):
    h = 70 + 40 * len(values)
    s = Svg(width, h, title)
    vmax = max(values)
    x0, w = left, width - left - 150
    for i, (lab, v) in enumerate(zip(labels, values)):
        y = 30 + i * 40
        s.text(x0 - 10, y + 19, lab, 13, anchor='end')
        s.rect(x0, y + 4, max(2, w * v / vmax), 22, colors[i])
        s.text(x0 + w * v / vmax + 8, y + 20, fmt.format(v) + unit, 12.5, anchor='start', color=MUTED)
    s.text(width / 2, h - 14, title, 12, color=MUTED)
    s.save(f'dp-{name}.svg', OUT)


def timeline(name, title, rows, total_ms):
    """rows: (label, [(start_ms, end_ms, colour, text)])"""
    w, left = 760, 150
    h = 60 + 46 * len(rows)
    s = Svg(w, h, title)
    k = (w - left - 30) / total_ms
    for i, (lab, spans) in enumerate(rows):
        y = 24 + i * 46
        s.text(left - 10, y + 20, lab, 13, anchor='end')
        for a, b, col, txt in spans:
            s.rect(left + a * k, y + 4, (b - a) * k, 26, col, stroke=INK, width=0.6)
            if txt:
                s.text(left + (a + b) / 2 * k, y + 22, txt, 12)
    y = 24 + len(rows) * 46
    for t in range(0, total_ms + 1, 1000):
        s.line(left + t * k, y, left + t * k, y + 6, MUTED)
        s.text(left + t * k, y + 20, f'{t / 1000:g} s', 11, color=MUTED)
    s.save(f'dp-{name}.svg', OUT)


def recreate():
    timeline('recreate', f'Recreate: v1 stops, and nothing answers for the {BOOT_MS} ms v2 takes to start', [
        ('v1', [(0, 1000, '#dbeafe', 'v1 answering')]),
        ('v2', [(1000, 2000, '#fef3c7', 'booting'), (2000, 3000, '#d1fae5', 'v2 answering')]),
        ('customers', [(0, 1000, '#d1fae5', 'ok'), (1000, 2000, '#fee2e2', f'~{RECREATE_FAILED} fail'),
                       (2000, 3000, '#d1fae5', 'ok')]),
    ], 3000)


def rolling():
    rows = [('new one booting', [(i * BOOT_MS, (i + 1) * BOOT_MS, '#fef3c7', f'#{i + 1} boots') for i in range(INSTANCES)])]
    for i in range(INSTANCES):
        swap = (i + 1) * BOOT_MS
        rows.append((f'instance {i + 1}', [(0, swap, '#dbeafe', 'v1'), (swap, ROLLING_MS + 500, '#d1fae5', 'v2')]))
    rows.append(('customers', [(0, BOOT_MS, '#d1fae5', 'all v1'), (BOOT_MS, ROLLING_MS, '#fde68a', 'v1 and v2 mixed'),
                               (ROLLING_MS, ROLLING_MS + 500, '#d1fae5', 'v2')]))
    timeline('rolling', f'Rolling: one instance at a time, no failures, but v1 and v2 answer side by side for '
                        f'{(ROLLING_MS - BOOT_MS) / 1000:g} s', rows, ROLLING_MS + 500)


def blue_green():
    graph('blue-green', 'Blue-green: green is started and checked beside blue, then the proxy flips every request at once',
          f'''
      c [label="customers", fillcolor="{FILL['client']}"];
      p [label="proxy\\n(nginx)", fillcolor="{FILL['lb']}"];
      subgraph cluster_b {{ label="blue: v1, live until the flip"; fontname="Helvetica"; style="rounded,dashed";
        b1 [label="v1"]; b2 [label="v1"]; b3 [label="v1"]; }}
      subgraph cluster_g {{ label="green: v2, checked, then live"; fontname="Helvetica"; style="rounded,dashed";
        g1 [label="v2", fillcolor="{FILL['ok']}"]; g2 [label="v2", fillcolor="{FILL['ok']}"]; g3 [label="v2", fillcolor="{FILL['ok']}"]; }}
      c -> p; p -> b2 [style=dashed, label=" before"]; p -> g2 [penwidth=2.2, color="{GREEN}", label=" after the flip"];''')


def peaks():
    bars('peaks', 'Instances running at the busiest moment of a deploy, for 3 instances of the app',
         ['recreate', 'rolling, one at a time', 'blue-green'], [INSTANCES, ROLLING_PEAK, BLUE_GREEN_PEAK], '',
         [PIX, PIX, ORANGE])


def canary():
    bars('canary', f'A broken v2 as a {CANARY_W[1]}% canary, checked after {CHECK_AFTER} requests, '
                   f'against a full rollout',
         ['failed: canary, rolled back', f'failed: full rollout, same {CHECK_AFTER}'],
         [CANARY_FAILED_BEFORE_ROLLBACK, CHECK_AFTER], ' requests', [GREEN, RED])


def flags():
    bars('flags', 'The new checkout flag for 1,000 users: each user hashes to a bucket 0-99',
         ['on at 10%', 'on at 50%'], [FLAG_ON[10], FLAG_ON[50]], ' users', [PIX, PIX])


if __name__ == '__main__':
    print('flag counts', FLAG_ON)
    recreate(); rolling(); blue_green(); peaks(); canary(); flags()
