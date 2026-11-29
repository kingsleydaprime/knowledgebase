"""Draw the pictures for backend section 09, Caching, as small SVG files.

    python3 scripts/diagrams/backend_cache.py      # run from the vault root

Every number a lesson quotes comes from its lab, which runs against a real PostgreSQL 18 and real Redis-compatible
servers and asserts it. The same numbers are written here and checked against each other, and the key spreads
of lesson 08 are recomputed with Python's zlib.crc32, which gives the same values as Node's.
Output: backend/images/bc-*.svg.
"""
import math
import os
import sys
import zlib

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from svgkit import INK, PIX, FONT, TRUE as RED, ACCENT as GREEN, Svg, save_dot  # noqa: E402
from backend_networking import FILL, GREY, MUTED, ORANGE, arrow, box, defs  # noqa: E402

OUT = os.path.join('backend', 'images')
BAD = '#fecaca'
HEAD = '#e5e7eb'


def graph(name, title, body, rankdir='LR', extra=''):
    src = (f'digraph {{ bgcolor="white"; pad=0.25; rankdir={rankdir}; nodesep=0.35; ranksep=0.5; {extra}\n'
           f'node [fontname="{FONT}", fontsize=13, shape=box, style="rounded,filled", fillcolor="{FILL["svc"]}", '
           f'color="{INK}", penwidth=1.3, margin="0.15,0.07"];\n'
           f'edge [fontname="{FONT}", fontsize=11, color="{INK}", fontcolor="#374151", arrowsize=0.8];\n'
           f'{body}\n}}')
    save_dot(src, 'bc-' + name + '.svg', title, OUT)


def bars(name, title, labels, values, unit, width=680, colors=None, fmt='{:,}', left=250):
    h = 70 + 40 * len(values)
    s = Svg(width, h, title)
    vmax = max(values)
    x0, w = left, width - left - 140
    for i, (lab, v) in enumerate(zip(labels, values)):
        y = 30 + i * 40
        s.text(x0 - 10, y + 19, lab, 13, anchor='end')
        s.rect(x0, y + 4, max(2, w * v / vmax), 22, colors[i] if colors else PIX)
        u = {' queries': ' query', ' views': ' view', ' misses': ' miss'}.get(unit, unit) if v == 1 else unit
        s.text(x0 + w * v / vmax + 8, y + 20, fmt.format(v) + u, 12.5, anchor='start', color=MUTED)
    s.text(width / 2, h - 14, title, 12, color=MUTED)
    s.save(f'bc-{name}.svg', OUT)


def table(s, x, y, headers, rows, widths, fills=None, title=None, row_h=26):
    fills = fills or {}
    if title:
        s.text(x, y - 8, title, 13, anchor='start', weight='bold')
    cx = x
    for c, (hd, w) in enumerate(zip(headers, widths)):
        s.rect(cx, y, w, row_h, HEAD, INK, 1)
        s.text(cx + 6, y + 17, hd, 12, anchor='start', weight='bold')
        for r, row in enumerate(rows):
            ry = y + row_h * (r + 1)
            s.rect(cx, ry, w, row_h, fills.get((r, c), '#ffffff'), INK, 1)
            s.text(cx + 6, ry + 17, str(row[c]), 12, anchor='start')
        cx += w
    return y + row_h * (len(rows) + 1)


def sequence(name, title, actors, messages, width=720, note=None):
    """A message-sequence picture. messages: (from, to, label, colour[, sublabel])."""
    gap = 58
    h = 90 + gap * len(messages) + (40 if note else 10)
    s = Svg(width, h, title)
    mk = defs(s)
    xs = [90 + i * (width - 180) / (len(actors) - 1) for i in range(len(actors))]
    for x, a in zip(xs, actors):
        store = a in ('database', 'Redis', 'cache')
        box(s, x - 75, 14, 150, 34, FILL['db'] if store else FILL['svc'], a)
        s.line(x, 48, x, h - (44 if note else 14), GREY, 1.2, dash='4,4')
    y = 82
    for m in messages:
        a, b, label, color = m[:4]
        sub = m[4] if len(m) > 4 else None
        x1, x2 = xs[actors.index(a)], xs[actors.index(b)]
        arrow(s, mk, x1, y, x2 + (-4 if x2 > x1 else 4), y + 10, color, 1.8)
        s.text((x1 + x2) / 2, y - 4, label, 12, weight='bold')
        if sub:
            s.text((x1 + x2) / 2, y + 26, sub, 11, color=MUTED)
        y += gap
    if note:
        s.text(width / 2, h - 16, note, 12, color=MUTED)
    s.save(f'bc-{name}.svg', OUT)


# ---------------------------------------------------------------- Redis 1 (lab 01)

KEYS_WRITTEN = 20_000
NOEVICT_KEPT = 5_700          # about: the lab asserts 5,000 to 6,500, and kept + refused = 20,000
LRU_KEPT = 7_300              # about: the lab asserts 6,500 to 8,000
assert 5000 < NOEVICT_KEPT < 6500 and 6500 < LRU_KEPT < 8000


def redis_types():
    body = '\n'.join([
        'r [label="Redis\\none big table of keys,\\nheld in memory", fillcolor="#d1fae5"];',
        's [label="special → \\"ofada\\"\\na string, gone after 1 s (EX)"];',
        'v [label="views:suya → 100\\na counter: INCR adds 1"];',
        'h [label="dish:jollof → { price_kobo: 250000,\\nportions: 39 }\\na hash: named fields"];',
        'r -> s; r -> v; r -> h;',
    ])
    graph('redis-types', 'Redis keeps keys in memory; each key holds a string, a counter or a hash, and any key can '
          'have an expiry', body)


def incr_race():
    bars('incr-race', '100 views counted at the same moment',
         ['read, add 1, write back', 'INCR'], [1, 100], ' views', colors=[RED, GREEN])


def eviction():
    s = Svg(700, 210, 'Writing 20,000 small keys into 2 MB: noeviction refuses writes once full; allkeys-lru throws '
            'out the least recently used keys instead')
    x0, w = 200, 440
    for i, (label, kept, rest, rest_label, color) in enumerate([
            ('noeviction', NOEVICT_KEPT, KEYS_WRITTEN - NOEVICT_KEPT, 'refused: OOM error', RED),
            ('allkeys-lru', LRU_KEPT, KEYS_WRITTEN - LRU_KEPT, 'written, then evicted', ORANGE)]):
        y = 40 + i * 70
        s.text(x0 - 10, y + 22, label, 13, anchor='end', weight='bold')
        s.rect(x0, y, w * kept / KEYS_WRITTEN, 32, PIX)
        s.rect(x0 + w * kept / KEYS_WRITTEN, y, w * rest / KEYS_WRITTEN, 32, color)
        s.text(x0 + 6, y + 21, f'kept: about {kept:,}', 12, anchor='start', color='#ffffff', weight='bold')
        s.text(x0 + w - 6, y + 50, f'{rest_label}: about {rest:,}', 11.5, anchor='end', color=MUTED)
    s.text(350, 195, 'a cache wants allkeys-lru: losing an old copy is a miss, not an error', 12, color=MUTED)
    s.save('bc-eviction.svg', OUT)


# ---------------------------------------------------------------- Cache-Aside 1 (lab 02)

NO_CACHE_MS, CACHED_MS = 52, 1       # averages over 200 requests, three runs: 51.7-51.9 and 0.9-1.1


def cache_aside():
    body = '\n'.join([
        'req [label="GET /menu", fillcolor="#f3f4f6"];',
        'c [label="1. GET menu\\nfrom Redis", fillcolor="#d1fae5"];',
        'hit [label="hit: return it", fillcolor="#d1fae5"];',
        'db [label="2. miss: run the\\nmenu query", fillcolor="#dbeafe"];',
        'set [label="3. SET menu … EX 60\\nthen return it", fillcolor="#fef3c7"];',
        'req -> c; c -> hit [label="found"]; c -> db [label="null"]; db -> set;',
    ])
    graph('cache-aside', 'Cache-aside: look in the cache; on a miss, load from the database and leave a copy with an '
          'expiry', body)


def menu_latency():
    bars('menu-latency', 'Average time for one GET /menu, over 200 requests',
         ['no cache', 'cache-aside'], [NO_CACHE_MS, CACHED_MS], ' ms', colors=[ORANGE, GREEN])


def ttl_queries():
    s = Svg(700, 170, 'With a 1-second TTL, 25 requests over 2.5 seconds reach the database 3 times')
    y = 80
    s.line(40, y, 660, y, INK, 2)
    for k in range(25):
        x = 50 + k * 24
        miss = k in (0, 10, 20)
        s.circle(x, y, 6 if miss else 3.5, RED if miss else PIX)
    for k, label in [(0, '0 s: miss'), (10, '1 s: expired, miss'), (20, '2 s: miss')]:
        s.text(50 + k * 24, y - 18, label, 12)
    s.text(350, 130, 'small blue dots are hits, read from Redis; red ones went to the database', 12, color=MUTED)
    s.save('bc-ttl-queries.svg', OUT)


# ---------------------------------------------------------------- Cache-Aside 2 (lab 03)

def stampede():
    bars('stampede', 'Database queries when 100 requests arrive while the menu isn\'t cached',
         ['plain cache-aside', 'with a SET NX lock'], [100, 1], ' queries', colors=[RED, GREEN])


def lock_flow():
    sequence('lock-flow', 'The lock: one request wins SET NX and loads the menu; the others wait and read the copy',
             ['request 1', 'Redis', 'request 2', 'database'], [
                 ('request 1', 'Redis', 'SET menu:lock NX → OK', GREEN, 'it won: it loads the menu'),
                 ('request 2', 'Redis', 'SET menu:lock NX → nil', ORANGE, 'someone else is loading: wait 20 ms'),
                 ('request 1', 'database', 'the menu query', INK),
                 ('request 1', 'Redis', 'SET menu; DEL menu:lock', GREEN),
                 ('request 2', 'Redis', 'GET menu → hit', GREEN, 'no second query'),
             ], note='the lock expires by itself after 2 seconds (PX 2000), in case its holder crashes')


def negative():
    bars('negative', 'Database queries for 1,000 lookups of an order that doesn\'t exist',
         ['caching only what was found', 'also caching "none" for 30 s'], [1000, 1], ' queries',
         colors=[RED, GREEN], left=270)


SPREAD_SECONDS = 13                     # 54 to 66 seconds: the lab asserts 12 to 14 different seconds
assert round(1000 / SPREAD_SECONDS) == 77
assert round(60 * 0.9) == 54 and round(60 * 1.1) == 66 and 66 - 54 + 1 == SPREAD_SECONDS


def jitter():
    s = Svg(700, 270, 'When 1,000 keys cached together expire: all in the same second, or spread over about 13 with '
            '10% jitter')
    x0, w = 120, 450
    for i, (label, counts) in enumerate([('EX 60', {60: 1000}),
                                         ('EX 54 to 66', {t: 1000 / SPREAD_SECONDS for t in range(54, 67)})]):
        y = 30 + i * 100
        s.text(x0 - 12, y + 66, label, 12.5, anchor='end', weight='bold')
        s.line(x0, y + 72, x0 + w, y + 72, GREY, 1)
        for t, n in counts.items():
            x = x0 + (t - 52) * w / 16
            hgt = max(3, 60 * n / 1000)
            s.rect(x, y + 72 - hgt, w / 16 - 4, hgt, RED if n > 500 else PIX)
        top = max(counts.values())
        s.text(x0 + w + 8, y + 66, f'{top:,.0f} a second' if top > 500 else 'about 77 a second', 11.5,
               anchor='start', color=MUTED)
    s.text(x0 + w / 2, 225, 'seconds until expiry, 52 to 68', 11.5, color=MUTED)
    s.text(350, 255, 'the same total load, but no single second where every key misses at once', 12, color=MUTED)
    s.save('bc-jitter.svg', OUT)


# ---------------------------------------------------------------- Write-Through and Write-Behind (lab 04)

VIEWS, FLUSH_EVERY = 10_000, 1_000
assert VIEWS // FLUSH_EVERY == 10
FLUSHED, LOST = 1500, 700
assert FLUSHED // 5 == 300                # jollof's share of the first 1,500 views, all that reached the database


def write_paths():
    body = '\n'.join([
        'w [label="a write", fillcolor="#f3f4f6"];',
        'a [label="cache-aside\\nupdate the database,\\ndelete the copy", fillcolor="#dbeafe"];',
        't [label="write-through\\nupdate the database,\\nwrite the new copy", fillcolor="#d1fae5"];',
        'b [label="write-behind\\nwrite only to Redis,\\nflush to the database later", fillcolor="#fef3c7"];',
        'w -> a; w -> t; w -> b;',
        'a2 [shape=plaintext, style="", label="next read: a miss"]; t2 [shape=plaintext, style="", label="next read: a hit"];',
        'b2 [shape=plaintext, style="", label="the database is behind;\\nRedis holds the truth for now"];',
        'a -> a2 [style=invis]; t -> t2 [style=invis]; b -> b2 [style=invis];',
    ])
    graph('write-paths', 'Three ways to handle a write when there is a cache', body)


def write_reads():
    bars('write-reads', 'Read queries in a day of 100 price changes and 1,000 reads',
         ['delete on write', 'write-through'], [100, 0], ' queries', colors=[ORANGE, GREEN])


def write_behind():
    bars('write-behind', '10,000 dish views, flushed every 1,000',
         ['views counted in Redis', 'writes to the database'], [VIEWS, VIEWS // FLUSH_EVERY], '',
         colors=[PIX, GREEN])


def lost_views():
    s = Svg(700, 180, 'Write-behind\'s risk: views counted in Redis but not yet flushed are lost if Redis loses its '
            'memory')
    x0, w, total = 60, 580, FLUSHED + LOST
    s.rect(x0, 50, w * FLUSHED / total, 36, GREEN)
    s.rect(x0 + w * FLUSHED / total, 50, w * LOST / total, 36, RED)
    s.text(x0 + w * FLUSHED / total / 2, 73, f'{FLUSHED:,} views: flushed, safe', 12.5, color='#ffffff', weight='bold')
    s.text(x0 + w * FLUSHED / total + w * LOST / total / 2, 73, f'{LOST} jollof views: lost', 12, color='#ffffff',
           weight='bold')
    s.text(350, 120, 'jollof ends at 300 in the database, not 1,000', 12.5)
    s.text(350, 150, 'fine for view counts; never for orders or money', 12, color=MUTED)
    s.save('bc-lost-views.svg', OUT)


# ---------------------------------------------------------------- Invalidation 1 (lab 05)

def race():
    sequence('race', 'The race that leaves a stale copy: a slow reader fills the cache with the old price after the '
             'writer deleted it', ['reader', 'Redis', 'writer', 'database'], [
                 ('reader', 'Redis', 'GET price:jollof → miss', INK),
                 ('reader', 'database', 'SELECT → 250000', INK, 'then the reader is slow: a GC pause, a busy CPU'),
                 ('writer', 'database', 'UPDATE → 300000', GREEN),
                 ('writer', 'Redis', 'DEL price:jollof', GREEN, 'nothing to delete yet'),
                 ('reader', 'Redis', 'SET price:jollof 250000 EX 3600', RED, 'stale, for an hour'),
             ])


def fixes():
    s = Svg(720, 210, 'How long the stale copy from the race lasts, with each fix')
    rows = [('delete after the write (no fix)', 'the whole TTL: 1 hour'),
            ('a short TTL (1 second)', 'up to 1 second'),
            ('delete again 200 ms later', 'up to 200 ms'),
            ('versions, checked in a Lua script', 'never: the older copy is refused')]
    fills = {(0, 1): BAD, (3, 1): '#d1fae5'}
    table(s, 20, 40, ['what the writer does', 'stale for'], rows, [380, 300], fills, 'measured in the lab')
    s.save('bc-fixes.svg', OUT)


# ---------------------------------------------------------------- Invalidation 2 (lab 06)

AREAS = 10
SCAN_CALLS = 970          # about: 971, 970, 971 in three runs; the lab asserts 900 to 1,200
assert 100_010 / 100 < SCAN_CALLS * 1.1 and 900 < SCAN_CALLS < 1200


def tags():
    body = ['t [label="tag:dish:jollof\\na set of 10 keys", fillcolor="#fef3c7"];']
    for a in ['Yaba', 'Ikeja', 'Lekki', '… 7 more']:
        body.append(f'"{a}" [label="page:{a}", fillcolor="#dbeafe"];' if a[0] != '…'
                    else f'"{a}" [label="{a}", fillcolor="#f3f4f6"];')
        body.append(f't -> "{a}";')
    graph('tags', 'A tag: every cached page that shows jollof is listed in one set, so invalidating jollof deletes '
          'exactly those', '\n'.join(body))


def invalidate_ways():
    s = Svg(720, 200, 'Three ways to clear the 10 area pages when jollof\'s price changes')
    rows = [('tags: SMEMBERS, DEL keys, DEL tag', '3 commands', 'exactly the 10 pages'),
            ('versions: INCR menu:version', '1 command', '10 old keys left until their TTL'),
            ("SCAN MATCH 'page:*'", f'about {SCAN_CALLS} commands', 'walks all 100,010 keys')]
    table(s, 20, 40, ['way', 'round trips', 'what it costs'], rows, [250, 170, 260],
          {(2, 1): BAD, (2, 2): BAD}, 'among 100,000 other keys, measured')
    s.save('bc-invalidate-ways.svg', OUT)


# ---------------------------------------------------------------- Distributed Caching 1 (lab 07)

def local_stale():
    bars('local-stale', 'Of 300 requests after the price change, how many saw the old price',
         ['local caches only', 'shared Redis', 'local + Redis + pub/sub'], [200, 0, 0], '',
         colors=[RED, GREEN, GREEN], left=260)


def two_level():
    body = '\n'.join([
        'subgraph cluster_a { label="server A"; style=rounded; a [label="local cache"]; }',
        'subgraph cluster_b { label="server B"; style=rounded; b [label="local cache"]; }',
        'subgraph cluster_c { label="server C"; style=rounded; c [label="local cache"]; }',
        'r [label="Redis\\nshared copy +\\ninvalidate channel", fillcolor="#d1fae5"];',
        'db [label="database", fillcolor="#dbeafe"];',
        'a -> r; b -> r; c -> r; r -> db [label="miss"];',
        'r -> b [label="PUBLISH\\ninvalidate", style=dashed, color="#f59e0b", fontcolor="#b45309"];',
        'r -> c [style=dashed, color="#f59e0b"];',
    ])
    graph('two-level', 'Two levels: each server checks its own memory, then Redis, then the database; a change is '
          'published so every server drops its local copy', body, rankdir='TB')


def redis_gets():
    bars('redis-gets', 'Trips to Redis for 3,000 requests over 3 servers',
         ['shared Redis only', 'local cache in front'], [3000, 3], '', colors=[ORANGE, GREEN])


# ---------------------------------------------------------------- Distributed Caching 2 (lab 08)

ORDER_KEYS = [f'order:{i + 1}' for i in range(10_000)]
THREE = ['cache-1', 'cache-2', 'cache-3']


def by_mod(nodes):
    return lambda k: nodes[zlib.crc32(k.encode()) % len(nodes)]


def by_ring(nodes, points=200):
    ring = sorted((zlib.crc32(f'{n}#{i}'.encode()), n) for n in nodes for i in range(points))
    ats = [a for a, _ in ring]

    def pick(k):
        import bisect
        i = bisect.bisect_left(ats, zlib.crc32(k.encode()))
        return ring[i % len(ring)][1]
    return pick


def spread(pick, nodes):
    return [sum(1 for k in ORDER_KEYS if pick(k) == n) for n in nodes]


def moved(a, b):
    return sum(1 for k in ORDER_KEYS if a(k) != b(k))


MOD3, RING3 = by_mod(THREE), by_ring(THREE)
assert spread(MOD3, THREE) == [3232, 3346, 3422]
assert spread(RING3, THREE) == [3680, 2920, 3400]
MOD_REMOVE = moved(MOD3, by_mod(THREE[:2]))
RING_REMOVE = moved(RING3, by_ring(THREE[:2]))
MOD_ADD = moved(MOD3, by_mod(THREE + ['cache-4']))
RING_ADD = moved(RING3, by_ring(THREE + ['cache-4']))
assert (MOD_REMOVE, RING_REMOVE, MOD_ADD, RING_ADD) == (6672, 3400, 7546, 2487)
assert MOD_REMOVE == 3422 + 3250
assert sorted({RING3(f'menu#{i}') for i in range(3)}) == THREE      # the lab's three copies land on three nodes


def ring_picture():
    s = Svg(560, 470, 'A hash ring: each node is placed at 200 points around a circle, and a key goes to the next '
            'point clockwise')
    cx, cy, rad = 280, 230, 170
    colors = {'cache-1': PIX, 'cache-2': GREEN, 'cache-3': ORANGE}
    s.circle(cx, cy, rad, 'none', GREY)
    for n in THREE:
        for i in range(0, 200, 4):                       # every 4th point, so the picture stays readable
            a = 2 * math.pi * zlib.crc32(f'{n}#{i}'.encode()) / 2 ** 32 - math.pi / 2
            s.circle(cx + rad * math.cos(a), cy + rad * math.sin(a), 4, colors[n])
    key = 'order:42'
    a = 2 * math.pi * zlib.crc32(key.encode()) / 2 ** 32 - math.pi / 2
    s.line(cx, cy, cx + (rad - 12) * math.cos(a), cy + (rad - 12) * math.sin(a), RED, 2)
    s.text(cx, cy + 5, f'{key} → {RING3(key)}', 13, weight='bold')
    for i, n in enumerate(THREE):
        s.circle(150 + i * 120, 445, 6, colors[n])
        s.text(162 + i * 120, 450, n, 12, anchor='start')
    s.save('bc-ring.svg', OUT)


def node_changes():
    bars('node-changes', 'Of 10,000 cached keys, how many miss after the nodes change',
         ['modulo, remove cache-3', 'ring, remove cache-3', 'modulo, add cache-4', 'ring, add cache-4'],
         [MOD_REMOVE, RING_REMOVE, MOD_ADD, RING_ADD], ' misses', colors=[RED, GREEN, RED, GREEN], left=230)


def hot_key():
    s = Svg(700, 220, 'A hot key: 3,000 reads of one key all hit one node; three copies of it spread the reads')
    x0, w = 230, 330
    hot = THREE.index(RING3('menu'))
    for i, (label, counts) in enumerate([('one key, "menu"', [3000 if j == hot else 0 for j in range(3)]),
                                         ('three copies, menu#0 to #2', [1000, 1000, 1000])]):
        y = 40 + i * 80
        s.text(x0 - 10, y + 30, label, 12.5, anchor='end')
        for j, n in enumerate(counts):
            s.rect(x0 + j * 120, y + 40 - 36 * n / 3000, 90, max(2, 36 * n / 3000), RED if n == 3000 else PIX)
            s.text(x0 + j * 120 + 45, y + 56, f'cache-{j + 1}: {n:,}', 11.5, color=MUTED)
    s.text(350, 205, 'each copy has to be updated or invalidated too: 3 keys for 1 fact', 12, color=MUTED)
    s.save('bc-hot-key.svg', OUT)


if __name__ == '__main__':
    redis_types(); incr_race(); eviction()
    cache_aside(); menu_latency(); ttl_queries()
    stampede(); lock_flow(); negative(); jitter()
    write_paths(); write_reads(); write_behind(); lost_views()
    race(); fixes()
    tags(); invalidate_ways()
    local_stale(); two_level(); redis_gets()
    ring_picture(); node_changes(); hot_key()
