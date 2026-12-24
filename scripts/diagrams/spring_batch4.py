"""Draw the pictures for Spring Boot batch 4 (backend/frameworks/spring-boot, lessons 019-025).

    python3 scripts/diagrams/spring_batch4.py      # run from the vault root

Output: backend/images/sb4-*.svg. Where a picture makes a claim the lesson also makes (the
skipped order 21, the 500,000-order seed's 500 pending, the 21-row index scans against the
500,000-row sequential scans, five writes per order, the 182-day sunset, the 30-operation
pin), the claim is worked out here by a tiny model and asserted before anything is drawn, so
a picture cannot disagree with its lesson.

Authoring note (2026-12-14): no Maven and no Spring jars were available locally and no network
installs were made, so every Boot, springdoc and Flyway behaviour pictured here is this
subject's chosen shape, not observed framework behaviour. The SQL claims (keyset pages over
45 orders, the seeded plans, the pg_stat counts, the plain and concurrent build timings, the
trigram trial) were exercised on the labelled scratch postgres:16-alpine while writing; the
lessons pin postgres:17, and every Boot/springdoc/Flyway behaviour is on this batch's
live-check entry, LIVE-RUNS-TODO 152.
"""
import base64
import datetime
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from svgkit import FONT, INK, save_dot  # noqa: E402
from backend_networking import FILL  # noqa: E402

OUT = os.path.join('backend', 'images')


def graph(name, title, body, rankdir='LR', extra=''):
    src = (f'digraph {{ bgcolor="white"; pad=0.25; rankdir={rankdir}; nodesep=0.35; ranksep=0.45; {extra}\n'
           f'node [fontname="{FONT}", fontsize=13, shape=box, style="rounded,filled", fillcolor="{FILL["svc"]}", '
           f'color="{INK}", penwidth=1.3, margin="0.15,0.07"];\n'
           f'edge [fontname="{FONT}", fontsize=11, color="{INK}", fontcolor="#374151", arrowsize=0.8];\n'
           f'{body}\n}}')
    save_dot(src, 'sb4-' + name + '.svg', title, OUT)


# ---------------------------------------------------------------- 019 Listing 2

def offset_skip():
    pending = list(range(1, 46))          # 45 pending orders, oldest first
    limit = 20
    page1 = pending[:limit]
    pending_after = [o for o in pending if o != 7]   # order 7 marked ready
    offset_page2_first = pending_after[limit]
    skipped = [o for o in pending_after[:limit] if o not in page1]
    cursor = page1[-1]                    # bookmark: last order of page 1
    cursor_page2_first = min(o for o in pending_after if o > cursor)
    assert page1 == list(range(1, 21))
    assert offset_page2_first == 22, offset_page2_first
    assert 21 in skipped and 21 in pending_after
    assert cursor_page2_first == 21
    graph('offset-vs-cursor', 'On a changing list offset pagination skips: the cook sees pending '
          'orders 1 to 20, order 7 is marked ready, and page 2 (skip 20, take 20) starts at order 22, '
          'so order 21 is never cooked; a cursor saying "after order 20" starts at order 21, because the '
          'bookmark is a real position in the list, not a count', f'''
      p1 [label="page 1 (both ways)\\npending orders 1-20, oldest first"];
      ev [label="order 7 marked ready\\npending list shrinks behind the cook", fillcolor="#fee2e2"];
      off [label="offset page 2: skip 20, take 20\\nstarts at 22: order 21 skipped", fillcolor="#fee2e2"];
      cur [label="cursor page 2: after (created_at, id) of order 20\\nstarts at 21: nobody skipped", fillcolor="{FILL['ok']}"];
      p1 -> ev;
      ev -> off;
      ev -> cur;''')


def cursor_pages():
    pending = list(range(1, 46))
    limit = 20
    pages, fetched = [], []
    after = 0
    while True:
        rows = [o for o in pending if o > after][:limit + 1]   # the limit + 1 fetch
        fetched.append(len(rows))
        items = rows[:limit]
        pages.append(items)
        if len(rows) <= limit:
            nxt = None
            break
        after = items[-1]
        nxt = after
    assert pages == [list(range(1, 21)), list(range(21, 41)), list(range(41, 46))], pages
    assert fetched == [21, 21, 5], fetched
    assert nxt is None                     # last page: nextCursor is null, no total is claimed
    graph('cursor-pages', 'Cursor pages over 45 pending orders at 20 per page: each request fetches '
          'limit + 1 rows, sends 20, and bookmarks the 20th; the last page fetches only 5, so '
          'nextCursor comes back null and meta honestly carries just the limit and the next cursor, '
          'no total', f'''
      p1 [label="fetch 21, send 20: orders 1-20\\nmeta.nextCursor = bookmark of order 20"];
      p2 [label="after order 20: fetch 21, send 20\\norders 21-40, bookmark of order 40", fillcolor="{FILL['ok']}"];
      p3 [label="after order 40: fetch 21, only 5 arrive\\norders 41-45, meta.nextCursor = null", fillcolor="{FILL['ok']}"];
      note [label="no total, no page 9 of 12\\na count would cost a scan and lie by next request"];
      p1 -> p2 -> p3;
      p3 -> note;''')


# ---------------------------------------------------------------- 020 Indexes 1

SEED_TOTAL = 500_000
PENDING = SEED_TOTAL // 1000            # g % 1000 == 0
READY = SEED_TOTAL // 1000              # g % 1000 == 1
COLLECTED = SEED_TOTAL - PENDING - READY
SPAN_DAYS = SEED_TOTAL * 30 / 86_400


def seed_shape():
    assert (PENDING, READY, COLLECTED) == (500, 500, 499_000)
    assert 173 < SPAN_DAYS < 174         # 173.6 days: "about 174 days"
    assert SEED_TOTAL - PENDING == 499_500   # rows removed by the pending filter


def kitchen_plan():
    seed_shape()
    hits_index, hits_seq = 24, 4679      # scratch postgres:16-alpine, labelled in the lesson
    assert hits_index < hits_seq
    graph('kitchen-plan', 'The kitchen pending page over 500,000 orders (500 of them pending), with '
          'and without orders_status_created_id_idx: with the index an Index Scan reads 21 entries '
          'from the start of the pending section (24 buffer hits on the scratch machine); without '
          'it a Seq Scan reads all 500,000 rows, throws away 499,500, a Sort waits for all 500 '
          'pending ones (4,679 buffer hits), and the Limit takes 21 either way', f'''
      idx [label="WITH (status, created_at, id)\\nIndex Scan: 21 entries, already in order\\nLimit takes 21", fillcolor="{FILL['ok']}"];
      seq [label="WITHOUT it (tried in BEGIN ... ROLLBACK)\\nSeq Scan 500,000 rows, 499,500 removed\\nSort waits for all 500, Limit takes 21", fillcolor="#fee2e2"];
      both [label="same answer, same 21 orders\\nread the plan from the bottom up"];
      idx -> both;
      seq -> both;''', rankdir='TB')


def index_sections():
    seed_shape()
    sections = ['collected', 'pending', 'ready']
    assert len(sections) == 3
    graph('index-sections', 'Entries in the (status, created_at, id) index run as three sections, each '
          'in time order: collected, then pending, then ready. "Pending, oldest first" reads 21 '
          'entries from the start of one section, but "any status, oldest first" would need the '
          'oldest entry of all three sections merged, so Postgres reads the whole table and sorts; '
          'an index on (created_at, id) alone is one time-ordered list, and that page reads 21', f'''
      s1 [label="(status, created_at, id): three sections\\ncollected ... pending ... ready, each in time order"];
      q1 [label="pending, oldest first\\n21 entries from one section (Index Scan)", fillcolor="{FILL['ok']}"];
      q2 [label="any status, oldest first\\n500,000 rows read and sorted (Seq Scan)", fillcolor="#fee2e2"];
      alt [label="(created_at, id) alone: one time-ordered list\\nany-status page reads 21 (Index Scan)", fillcolor="{FILL['ok']}"];
      s1 -> q1;
      s1 -> q2;
      q2 -> alt;''')


# ---------------------------------------------------------------- 021 Indexes 2

def concurrently():
    plain_ms, concurrent_ms = 198, 246   # slowest plain and fastest concurrent build of three, PostgreSQL 18.6
    assert plain_ms < concurrent_ms      # concurrent is slower; it just never blocks writes
    graph('concurrently', 'Adding orders_created_id_idx on (created_at, id) to the seeded 500,000-row '
          'orders table at lunchtime: a plain CREATE INDEX held the write lock for its whole build '
          '(under 200 ms here; orders placed meanwhile wait), while CREATE INDEX '
          'CONCURRENTLY read the table twice, picked up the rows written meanwhile, and let the '
          'same orders go straight in (about 250 to 330 ms here, slower and never blocking)', f'''
      plain [label="plain CREATE INDEX\\nwrites wait for the whole build", fillcolor="#fee2e2"];
      wait [label="orders placed during the build\\nwait, then land"];
      conc [label="CREATE INDEX CONCURRENTLY\\npass 1, pass 2 for new rows, wait for old transactions", fillcolor="{FILL['ok']}"];
      flow [label="orders placed during the build\\ngo straight in"];
      plain -> wait;
      conc -> flow;''')


def index_cost():
    indexes = ['orders_pkey', 'orders_dish_id_idx', 'orders_status_created_id_idx', 'orders_created_id_idx']
    writes = 1 + len(indexes)            # the row plus one entry per index
    assert writes == 5
    status_scans = 3                     # scratch: 3 pending pages after pg_stat_reset + flush
    dish_fk_scans = 1                    # scratch: 1 refused dish delete (the FK check)
    graph('index-cost', 'What indexes cost and earn on the orders table: placing one order now writes '
          'the row plus one entry in each of its four indexes (primary key, dish_id, (status, '
          'created_at, id) and (created_at, id)), five writes in all. The counting ritual on scratch '
          'read 3 scans for the status index after 3 pending pages and 1 scan for dish_id from a '
          'single refused dish delete: little-used is not the same as useless', f'''
      ins [label="one INSERT INTO orders\\nthe row, plus one entry per index: 5 writes"];
      idxs [label="orders_pkey · orders_dish_id_idx (V002)\\norders_status_created_id_idx (V004) · orders_created_id_idx (V005)"];
      counts [label="pg_stat_user_indexes after a flush\\nstatus index 3 scans; dish_id 1 (one refused DELETE)", fillcolor="{FILL['ok']}"];
      ins -> idxs;
      counts -> idxs [label="  earns its keep  "];''')


def trigram():
    pattern = {'egu', 'gus', 'usi'}
    name_trigrams = {"  e", " eg", "egu", "gus", "usi", "si "}
    assert pattern <= name_trigrams
    graph('trigram', 'How a trigram index answers the menu search name ILIKE %egusi% on a big table: '
          'the pattern gives the trigrams egu, gus and usi; the dish name "Pounded yam and egusi" '
          'holds all three for the word egusi; the index finds the names holding all three, and each '
          'candidate is rechecked against the real pattern before it is returned. Tried on a 3-dish '
          'menu the planner still chooses a Seq Scan, so Mama Put does not ship it at this scale', f'''
      pat [label="pattern %egusi%\\ntrigrams: egu, gus, usi"];
      name [label="\\"Pounded yam and egusi\\"\\nholds egu, gus and usi"];
      idx [label="gin trigram index\\nnames holding all three trigrams"];
      chk [label="recheck each candidate\\nagainst the real %egusi% pattern", fillcolor="{FILL['ok']}"];
      pat -> idx;
      name -> idx;
      idx -> chk;''')


# ---------------------------------------------------------------- 022 Versioning 1

def presenters():
    naira = 1500
    assert naira * 100 == 150_000
    graph('presenters', 'One service, two presenters: the same Dish record from MenuService is shown '
          'by v1 as priceNaira 1500 for the old app and by v2 as price {amount 150000, currency NGN} '
          'for the new app; versions differ only at the edge, in how a dish is shown and how a create '
          'body is read, over one shared service, repository and database', f'''
      svc [label="MenuService (one copy)\\nthe same rules, the same Dish record"];
      v1 [label="DishV1View\\npriceNaira: 1500 (last month's app)"];
      v2 [label="DishV2View\\nprice: {{amount 150000, currency NGN}} (new app)", fillcolor="{FILL['ok']}"];
      svc -> v1;
      svc -> v2;''')


# ---------------------------------------------------------------- 023 Versioning 2

DEPRECATED_AT = datetime.date(2026, 12, 1)
SUNSET_AT = datetime.date(2027, 6, 1)


def deprecation():
    days = (SUNSET_AT - DEPRECATED_AT).days
    epoch = int(datetime.datetime(2026, 12, 1, tzinfo=datetime.timezone.utc).timestamp())
    assert days == 182, days
    assert epoch == 1_796_083_200, epoch
    graph('deprecation', 'Retiring v1: from 1 December 2026 every v1 and legacy answer carries '
          'Deprecation (@1796083200), Sunset (Tue, 01 Jun 2027 00:00:00 GMT) and Link headers, and '
          'the LogRequestsFilter access lines are counted per mount; from 1 June 2027, 182 days '
          'later, v1 answers 410 Gone with a problem pointing at the migration guide', f'''
      live [label="1 Dec 2026: v1 deprecated\\nDeprecation, Sunset, Link on every v1 answer"];
      count [label="count v1 callers\\ngrep the LogRequestsFilter access lines per mount"];
      gone [label="1 Jun 2027 (182 days): v1 retired\\n410 version-retired problem", fillcolor="#fee2e2"];
      live -> count -> gone;''')


def version_mounts():
    menu_ops = ['list', 'specials', 'get one', 'add', 'restock batch', 'restock one', 'change', 'remove']
    assert len(menu_ops) == 8
    graph('version-mounts', 'Three menu controller classes mount the same eight operations on one shared '
          'MenuService: /menu (the legacy alias), /v1/menu and /v2/menu, each presenting through its own '
          'view records. Orders are not versioned in this arc, so the one OrdersController keeps serving '
          '/orders unchanged', f'''
      legacy [label="/menu (legacy alias)\\nMenuController, v1 shape by default"];
      v1 [label="/v1/menu\\nMenuV1Controller, v1 shape"];
      v2 [label="/v2/menu\\nMenuV2Controller, v2 shape", fillcolor="{FILL['ok']}"];
      svc [label="one MenuService, one repository, one database\\nversions differ only at the edge"];
      ords [label="/orders (unchanged)\\nthe one OrdersController, all six operations"];
      legacy -> svc;
      v1 -> svc;
      v2 -> svc;''')


# ---------------------------------------------------------------- 024/025 API Docs

MENU_OPS = ['GET /menu', 'GET /menu/specials', 'GET /menu/{dishId}', 'POST /menu',
            'POST /menu/restock', 'POST /menu/{dishId}/restock', 'PATCH /menu/{dishId}',
            'DELETE /menu/{dishId}']
ORDERS_OPS = ['POST /orders', 'GET /orders', 'GET /orders/summary', 'GET /orders/{orderId}',
              'PATCH /orders/{orderId}/status', 'PATCH /orders/{orderId}']
DOC_PATHS = ['/v3/api-docs', '/swagger-ui.html']


def operation_count():
    assert len(MENU_OPS) == 8 and len(ORDERS_OPS) == 6
    total = 8 * 3 + 6                    # menu under legacy + v1 + v2 mounts; orders once
    assert total == 30, total
    assert '/v3/api-docs' not in MENU_OPS + ORDERS_OPS   # docs machinery is excluded, named
    return total


def schema_to_docs():
    total = operation_count()
    graph('schema-to-docs', 'Docs printed from the controllers: the view records and input records carry '
          'Bean Validation limits and springdoc annotations, springdoc-openapi scans the controller '
          'mappings at startup and assembles one OpenAPI document, served at /v3/api-docs with Swagger '
          'UI at /swagger-ui.html. The document holds 30 operations (8 menu operations under each of '
          'the legacy, v1 and v2 mounts, plus 6 orders operations), derived in the lesson', f'''
      code [label="controllers + view/input records\\n@Schema descriptions, Bean Validation limits"];
      scan [label="springdoc-openapi scans the mappings\\nat startup, no hand-written spec file"];
      doc [label="/v3/api-docs: one document, 30 operations\\n8 menu x 3 mounts + 6 orders", fillcolor="{FILL['ok']}"];
      ui [label="Swagger UI at /swagger-ui.html\\nTry it out fires a real request"];
      code -> scan -> doc -> ui;''')


def docs_honest():
    total = operation_count()
    graph('docs-honest', 'Keeping the document honest, three ways: springdoc serves the document and '
          'Swagger UI draws it, a curl snapshot writes openapi/openapi.json into the repo so every API '
          'change shows in the git diff, and a contract test reads the served document and pins the '
          '30-operation count and the v1/v2 dish property sets. The docs paths themselves '
          '(/v3/api-docs, /swagger-ui.html) are machinery, not operations, and stay outside the pin', f'''
      serve [label="served: /v3/api-docs + /swagger-ui.html"];
      save [label="committed: scripts/write-openapi.sh\\ncurl snapshot -> openapi/openapi.json"];
      test [label="checked: OpenApiContractTest\\npins 30 operations and the v1/v2 property sets", fillcolor="{FILL['ok']}"];
      lint [label="linted: Redocly over the committed file"];
      serve -> save -> lint;
      serve -> test;''')


def cursor_codec():
    text = json.dumps({"t": "2026-11-21T12:20:00.123456Z", "id": 20}, separators=(',', ':'))
    encoded = base64.urlsafe_b64encode(text.encode()).decode().rstrip('=')
    decoded = json.loads(base64.urlsafe_b64decode(encoded + '=' * (-len(encoded) % 4)))
    assert decoded == {"t": "2026-11-21T12:20:00.123456Z", "id": 20}
    assert int(decoded["id"]) == 20 and decoded["t"].endswith('123456Z')  # microseconds intact


if __name__ == '__main__':
    cursor_codec()
    offset_skip()
    cursor_pages()
    kitchen_plan()
    index_sections()
    concurrently()
    index_cost()
    trigram()
    presenters()
    deprecation()
    version_mounts()
    schema_to_docs()
    docs_honest()
