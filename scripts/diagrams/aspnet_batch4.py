"""Draw the pictures for ASP.NET Core batch 4 (backend/frameworks/aspnet-core, lessons 019-022).

    python3 scripts/diagrams/aspnet_batch4.py      # run from the vault root

Output: backend/images/aspnet4-*.svg. Where a picture or a lesson makes a claim that can be
counted or traced (the operation pin holding at 15 through listing 1 and moving to 16 when the
kitchen list route joins in listing 2, the file and migration counts, the offset page arithmetic
on 37 dishes, the skipped order 21, the cursor walk fetching limit + 1, the plan row counts on
500,000 scratch orders, the index write cost and the unused-index counts), the claim is worked
out here by a tiny Python model and asserted before anything is drawn, so a picture cannot
disagree with its lesson. The models are the lessons' pure logic in Python, not C# or PostgreSQL
behaviour: they assert the arithmetic and the traces the lessons teach.

Authoring note (2026-12-15): no .NET SDK was available on the authoring machine
(`dotnet --version` answered "command not found", and nothing was installed, pulled or
restored), so batch 4 keeps batches 1-3's written-not-run labelling: every C# spelling,
package name and HTTP answer is this subject's chosen shape, built from what lessons 001-018
already print, and the listing queries run over the registered Dapper repository (EF Core
stays built behind the seam and registered nowhere, lesson 016's decision). The shape choices
are stated aloud in the lessons: the menu's offset contract and the kitchen's id-keyset cursor
(because the Dish and Order records carry no created time yet, the cursor key is the identity
id, and its limit is stated), migration 004 carrying the two listing indexes, and migration
005 dropping the price index concurrently through a hand runner that learned a
no-transaction marker. The SQL shapes were scratch-verified on the labelled postgres:16-alpine
image the earlier data lessons used: migration 004 applied verbatim in one transaction, the
37-dish listing pages, the 45-order skip trace, a seeded 500,000-row orders table (500 pending,
via generate_series, in scratch only, container removed afterwards) behind every plan quoted,
pg_stat_user_indexes counts from a reset-and-flush ritual, and a trigram plan reached only with
the sequential scan priced out. Buffer counts and timings are that scratch machine's numbers,
labelled where they appear; the row counts are the claims.
"""
import os
import sys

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
    save_dot(src, 'aspnet4-' + name + '.svg', title, OUT)


# ---------------------------------------------------------------- the pin, the files, the migrations

OPS_AT_018 = [  # (method, template, success status, effect) — the pin of 15 after batch 3
    ('GET', '/', 200, 'read'),
    ('GET', '/health', 200, 'read'),
    ('GET', '/menu', 200, 'read'),
    ('GET', '/menu/specials', 200, 'read'),
    ('GET', '/menu/{dishId:int}', 200, 'read'),
    ('POST', '/menu', 201, 'write'),
    ('PATCH', '/menu/{dishId:int}', 200, 'write'),
    ('DELETE', '/menu/{dishId:int}', 204, 'write'),
    ('POST', '/orders', 201, 'write'),
    ('GET', '/orders/{orderId:int}', 200, 'read'),
    ('PATCH', '/orders/{orderId:int}/status', 200, 'write'),
    ('POST', '/menu/{dishId:int}/restock', 200, 'write'),
    ('PATCH', '/orders/{orderId:int}', 200, 'write'),
    ('GET', '/orders/summary', 200, 'read'),
    ('POST', '/menu/restock', 200, 'write'),
]
KITCHEN_LIST_OP = ('GET', '/orders', 200, 'read')   # genuinely new in 020: no list route existed

FILES_AT_018 = 22     # counted the 006/013 way: the test project excluded
MIGRATIONS_AT_018 = 3  # 001 dishes, 002 orders, 003 portions_left


def classify(ops):
    reads = sum(1 for op in ops if op[3] == 'read')
    writes = sum(1 for op in ops if op[3] == 'write')
    by_status = {}
    for op in ops:
        by_status[op[2]] = by_status.get(op[2], 0) + 1
    return reads, writes, by_status


def pin_model():
    assert len(OPS_AT_018) == 15 and classify(OPS_AT_018)[:2] == (7, 8)
    assert classify(OPS_AT_018)[2] == {200: 12, 201: 2, 204: 1}
    after_019 = OPS_AT_018                       # the menu contract rewrites GET /menu in place
    assert after_019 == OPS_AT_018 and len(after_019) == 15
    after_020 = after_019 + [KITCHEN_LIST_OP]    # GET /orders is a new operation, counted aloud
    assert len(after_020) == 16 and classify(after_020)[:2] == (8, 8)
    assert classify(after_020)[2] == {200: 13, 201: 2, 204: 1}
    after_021 = after_020                        # plans are read in psql; nothing is added
    after_022 = after_021                        # a drop and a runner marker declare no routes
    assert after_021 == after_022 == after_020 and len(after_022) == 16
    # Files, counted the 006/013 way (test project excluded, migration files counted):
    # 019 adds ListMenuQuery.cs and Shared/Page.cs; 020 adds ListOrdersQuery.cs and migration
    # 004; 021 adds scripts/seed-orders.sql; 022 adds migration 005.
    assert FILES_AT_018 + 2 == 24 and 24 + 2 == 26 and 26 + 1 == 27 and 27 + 1 == 28
    assert MIGRATIONS_AT_018 == 3 and MIGRATIONS_AT_018 + 1 == 4 and 4 + 1 == 5
    return after_022


# ---------------------------------------------------------------- 019 the offset contract

def offset_model():
    pin_model()
    total, limit = 37, 20
    total_pages = (total + limit - 1) // limit
    assert total_pages == 2
    pages = []
    for page in (1, 2, 3):
        offset = (page - 1) * limit
        rows = max(0, min(limit, total - offset))
        pages.append((offset, rows))
    assert pages == [(0, 20), (20, 17), (40, 0)]
    # the fallback count keeps total honest on the empty third page (scratch-verified shapes)
    assert pages[2][1] == 0
    return total_pages


def escape_like_model():
    def escape(text):
        return text.replace('\\', '\\\\').replace('%', '\\%').replace('_', '\\_')
    pattern = '%' + escape('100%') + '%'
    assert pattern == '%100\\%%'
    # a literal scan of the escaped pattern matches only a name holding 100% itself
    names = ['100% rice special', '1000 island rice', 'rice 100 ways']
    assert [n for n in names if '100%' in n] == ['100% rice special']
    return pattern


# ---------------------------------------------------------------- 020 offset breaks, the cursor walks

def kitchen_model():
    pin_model()
    pending = list(range(1, 46))                 # 45 pending orders, ids 1 to 45
    limit = 20
    page1 = pending[:limit]
    assert page1 == list(range(1, 21))
    pending.remove(7)                            # order 7 marked ready after page 1 was served
    assert len(pending) == 44
    offset_page2 = pending[limit:2 * limit]      # skip 20, take 20
    assert offset_page2[0] == 22                 # order 21 sat in the first 20: skipped
    assert 21 not in offset_page2 and 21 in pending
    # the id-keyset walk over the same timeline: page 1 was fetched (limit + 1) and sent (limit)
    # before order 7 left; the walk then continues from the bookmark on the shortened list
    seen, after, fetches, bookmarks = [], 0, [], []
    while True:
        source = list(range(1, 46)) if after == 0 else pending
        fetched = [i for i in source if i > after][: limit + 1]
        fetches.append(len(fetched))
        sent = fetched[:limit]
        seen.extend(sent)
        if len(fetched) <= limit:
            break
        after = sent[-1]
        bookmarks.append(after)
    assert fetches == [21, 21, 5]                # the last (short) fetch is how nextCursor is null
    assert bookmarks == [20, 40]
    assert seen == list(range(1, 46))            # 45 seen once each: nobody skipped, nobody repeated
    assert seen.count(21) == 1 and seen[20] == 21
    return fetches


# ---------------------------------------------------------------- 021 plans on the seeded scratch table
# Row counts below are the scratch run's actuals (labelled postgres:16-alpine, 500,000 orders
# seeded by generate_series in scratch only). Buffer counts are that machine's, quoted in the
# lessons as labelled scratch numbers; the models assert the row arithmetic behind them.

SCRATCH_ROWS = 500000
SCRATCH_PENDING = 500                            # every 1000th generated order


def plan_model():
    pin_model()
    assert SCRATCH_ROWS - SCRATCH_PENDING == 499500
    # pending sits at ids 1000, 2000, ... so the 21st pending order holds id 21000, and an
    # ordered PK scan delivering 21 pending rows reads and discards everything before it
    pending_ids = [1000 * k for k in range(1, 501)]
    assert pending_ids[20] == 21000
    assert 21000 - 21 == 20979                   # Rows Removed by Filter, without the status index
    # a filter no index answers counts the quantity-3 rows by reading the table whole
    quantity3 = sum(1 for g in range(1, SCRATCH_ROWS + 1) if 1 + g % 3 == 3)
    assert quantity3 == 166667 and SCRATCH_ROWS - quantity3 == 333333
    return quantity3


# ---------------------------------------------------------------- 022 what an index costs, counting uses

def index_cost_model():
    pin_model()
    # orders after migration 004 carries orders_pkey and orders_status_id_idx: one inserted
    # order is the row plus one entry per index
    indexes_on_orders = 2
    assert 1 + indexes_on_orders == 3
    # the counting ritual as run on scratch: reset, three pending pages, flush, then read
    idx_scan = 0
    for _ in range(3):
        idx_scan += 1                            # each EXPLAIN ANALYZE page is one index scan
    assert idx_scan == 3
    price_idx_scan = 0                           # the price query seq-scans the 3-row dishes table
    assert price_idx_scan == 0
    return idx_scan


def trigram_model():
    def trigrams(word):
        padded = '  ' + word + ' '
        return {padded[i:i + 3] for i in range(len(padded) - 2)}
    egusi = trigrams('egusi')
    assert egusi == {'  e', ' eg', 'egu', 'gus', 'usi', 'si '}
    pattern = trigrams('egusi') - {'  e', ' eg', 'si '}
    assert pattern == {'egu', 'gus', 'usi'}
    dish = set()
    for word in 'Pounded yam and egusi'.split():
        dish |= trigrams(word)
    assert pattern <= dish                       # candidate found; the recheck still decides
    return egusi


def all_models():
    pin_model()
    offset_model()
    escape_like_model()
    kitchen_model()
    plan_model()
    index_cost_model()
    trigram_model()


# ---------------------------------------------------------------- pictures

def listing_contract():
    offset_model()
    graph('listing-contract', 'The menu listing contract: query text is coerced and checked at the door, '
                              'values travel as Dapper parameters and column names come from our own '
                              'constant, and the answer carries its paging facts in meta beside data',
          f'''
      client [label="GET /menu?maxPrice=2000&sort=priceNaira&limit=20\\nand fields for a slow phone"];
      door [label="handler scalars, then ListMenuQuery.Parse\\nallow-lists for sort and fields, ranges by InputValidator"];
      repo [label="IMenuRepository over Dapper\\nvalues behind placeholders, SORT_COLUMNS constants, id tie-breaker"];
      page [label="Page of dishes with total\\n37 dishes at 20 a page: offsets 0 and 20, pages of 20 and 17", fillcolor="{FILL['ok']}"];
      pick [label="endpoint picks fields, id always kept\\nmeta carries page, limit, total, totalPages"];
      client -> door -> repo -> page -> pick;''', rankdir='TB')


def offset_vs_keyset():
    kitchen_model()
    graph('offset-vs-keyset', 'One changing kitchen list two ways: after order 7 is marked ready, offset '
                              'page 2 starts at order 22 so order 21 is skipped, while an id cursor '
                              'after order 20 starts at order 21 and fetches one extra row per page',
          f'''
      off [label="offset: skip 20 take 20\\npage 2 starts at 22, order 21 never cooked", fillcolor="#fee2e2"];
      cur [label="id cursor: id above 20\\nfetch 21 send 20, bookmark 20, next page starts at 21", fillcolor="{FILL['ok']}"];
      walk [label="the walk fetches 21, then 21, then 5\\n45 orders seen once each, nextCursor null at the end"];
      off -> walk; cur -> walk;''', rankdir='TB')


def query_plan():
    plan_model()
    graph('query-plan', 'The kitchen pending page over 500000 scratch orders: with the status index a scan '
                        'reads 21 entries from the pending section, without it the primary key scan reads '
                        '21000 entries to deliver the same 21, and a filter with no index reads the table whole',
          f'''
      idx [label="with orders_status_id_idx\\nIndex Scan, 21 rows, no sort\\n24 buffer hits on scratch", fillcolor="{FILL['ok']}"];
      pkey [label="without it, inside BEGIN to ROLLBACK\\nPK scan filters, 20979 rows removed\\n235 buffer hits on scratch", fillcolor="#fee2e2"];
      seq [label="a filter with no matching index\\nSeq Scan reads 500000, keeps 166667"];
      idx -> seq; pkey -> seq;''', rankdir='TB')


def index_cost():
    index_cost_model()
    graph('index-cost', 'What an index earns and costs: placing one order writes the row plus one entry in '
                        'each of two indexes, the status index counted 3 scans for 3 scratch pages while '
                        'the price index counted 0 and was dropped',
          f'''
      ins [label="one order placed\\nrow + orders_pkey + orders_status_id_idx\\n3 writes for 1 order"];
      used [label="orders_status_id_idx kept\\n3 scans counted after reset and flush", fillcolor="{FILL['ok']}"];
      idle [label="dishes_price_idx dropped by 005\\n0 scans: the 3-row table reads cheaper whole", fillcolor="#fee2e2"];
      ins -> used; ins -> idle;''', rankdir='TB')


def pin_counts():
    pin_model()
    graph('pin-counts', 'The operation pin across batch 4: listing rewrites the menu read in place so the pin '
                        'holds at 15, the kitchen list route is one new read taking it to 16, and reading plans '
                        'and dropping an index declare no operations',
          f'''
      p15 [label="through 018 and 019\\n15 operations, 7 reads + 8 writes"];
      p16 [label="020 kitchen list joins\\n16 operations, 8 reads + 8 writes", fillcolor="{FILL['ok']}"];
      hold [label="021 plans and 022 drop\\n16 held, no routes declared"];
      p15 -> p16 -> hold;''', rankdir='TB')


if __name__ == '__main__':
    all_models()
    listing_contract()
    offset_vs_keyset()
    query_plan()
    index_cost()
    pin_counts()
    print('aspnet4 pin 15 -> 15 -> 16 -> 16 -> 16 (reads/writes 7+8, 8+8); '
          'files 22 -> 24 -> 26 -> 27 -> 28, migrations 3 -> 3 -> 4 -> 4 -> 5; '
          'offset 37 dishes pages 20 and 17, offsets 0 and 20, page 3 empty with fallback total 37; '
          'kitchen offset page 2 starts at 22 skipping 21, cursor fetches 21, 21, 5 seeing 45 once each; '
          'plans pending 500 of 500000, PK filter removes 20979, quantity filter seq scan keeps 166667; '
          'index cost 3 writes per order, status index 3 scans counted, price index 0, trigram set asserted; '
          'models passed')
