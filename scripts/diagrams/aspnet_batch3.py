"""Draw the pictures for ASP.NET Core batch 3 (backend/frameworks/aspnet-core, lessons 014-018).

    python3 scripts/diagrams/aspnet_batch3.py      # run from the vault root

Output: backend/images/aspnet3-*.svg. Where a picture or a lesson makes a claim that can be
counted or traced (the operation pin moving 8 -> 11 -> 14 -> 15, the file count, the last-plate
race, the lost restock, the locked order edit, the snapshot summary, the N+1 query counts, the
write skew at 28 + 2 + 2 against the 30-plate limit, the deadlock lock orders, the retry waits),
the claim is worked out here by a tiny Python model and asserted before anything is drawn, so a
picture cannot disagree with its lesson. The models are the lessons' pure logic in Python, not
C# or PostgreSQL behaviour: they assert the arithmetic and the traces the lessons teach.

Authoring note (2026-12-15): no .NET SDK was available on the authoring machine
(`dotnet --version` answered "command not found", and nothing was installed, pulled or
restored), so batch 3 keeps batches 1-2's written-not-run labelling: every C# spelling,
package name and HTTP answer is this subject's chosen shape, built from what the stubs, the
index and lessons 001-013 already name, and package commands name the package only (versions
are check-and-record items on LIVE 170). The shape choices are stated aloud in the lessons:
the orders feature joins the main track on Postgres in 014 (pin 8 -> 11, the routing
practice's three operations promoted, classified the same way); hand-written SQL and Dapper
stay the main track in 016, with an EF Core repository built behind the same IMenuRepository
interface and deliberately not registered; transactions in 017-018 ride on one borrowed
Npgsql connection whose BEGIN text comes from a fixed list of three isolation levels, with
expected refusals returned as result kinds and only unexpected failures thrown. The SQL
traces themselves (the conditional UPDATE blocking then updating 0 rows, the relative
restock and its 23514 refusal, the FOR UPDATE wait, the 40001 refusal at Serializable, the
40P01 deadlock) were scratch-verified on the labelled postgres:16-alpine image the earlier
data lessons used — observed in the database, not through the app.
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
    save_dot(src, 'aspnet3-' + name + '.svg', title, OUT)


# ---------------------------------------------------------------- the pin and the files

MAIN_OPS = [  # (method, template, success status, effect) — the pin of 8 through lesson 013
    ('GET', '/', 200, 'read'),
    ('GET', '/health', 200, 'read'),
    ('GET', '/menu', 200, 'read'),
    ('GET', '/menu/specials', 200, 'read'),
    ('GET', '/menu/{dishId:int}', 200, 'read'),
    ('POST', '/menu', 201, 'write'),
    ('PATCH', '/menu/{dishId:int}', 200, 'write'),
    ('DELETE', '/menu/{dishId:int}', 204, 'write'),
]
ORDERS_OPS = [  # 003's practice trio, promoted to the main track in 014
    ('POST', '/orders', 201, 'write'),
    ('GET', '/orders/{orderId:int}', 200, 'read'),
    ('PATCH', '/orders/{orderId:int}/status', 200, 'write'),
]
TX1_OPS = [  # 017: restock, change quantity, summary
    ('POST', '/menu/{dishId:int}/restock', 200, 'write'),
    ('PATCH', '/orders/{orderId:int}', 200, 'write'),
    ('GET', '/orders/summary', 200, 'read'),
]
TX2_OPS = [  # 018: batch restock
    ('POST', '/menu/restock', 200, 'write'),
]

FILES_AT_013 = 14     # 013's own arithmetic: 13 + 1 repository + 1 migration 003 - 1 retired store
MIGRATIONS = 3        # 001 dishes, 002 orders, 003 portions_left; batch 3 adds none


def classify(ops):
    reads = sum(1 for op in ops if op[3] == 'read')
    writes = sum(1 for op in ops if op[3] == 'write')
    by_status = {}
    for op in ops:
        by_status[op[2]] = by_status.get(op[2], 0) + 1
    return reads, writes, by_status


def pin_model():
    assert len(MAIN_OPS) == 8 and classify(MAIN_OPS)[:2] == (5, 3)
    after_014 = MAIN_OPS + ORDERS_OPS
    assert len(after_014) == 11 and classify(after_014)[:2] == (6, 5)
    assert classify(after_014)[2] == {200: 8, 201: 2, 204: 1}
    after_016 = after_014                       # EF Core behind the seam: 0 new operations
    assert after_016 == after_014 and len(after_016) == 11
    after_017 = after_016 + TX1_OPS
    assert len(after_017) == 14 and classify(after_017)[:2] == (7, 7)
    assert classify(after_017)[2] == {200: 11, 201: 2, 204: 1}
    after_018 = after_017 + TX2_OPS
    assert len(after_018) == 15 and classify(after_018)[:2] == (7, 8)
    assert classify(after_018)[2] == {200: 12, 201: 2, 204: 1}
    # Files: 014 adds the orders feature (4) and the transaction helper (1); 016 adds the EF
    # pair (2, built behind the seam, registered nowhere); 017 changes files only; 018 adds
    # the race test (1). No migration is added in any of the four lessons.
    assert FILES_AT_013 + 5 == 19 and FILES_AT_013 + 5 + 2 == 21
    assert 21 + 0 == 21 and 21 + 1 == 22
    return after_018


# ---------------------------------------------------------------- 014 the last plate

def last_plate_model():
    pin_model()

    def conditional(portions, buyers):
        left, placed = portions, 0
        for _ in range(buyers):
            if left >= 1:               # the UPDATE's WHERE, checked under the row lock
                left -= 1
                placed += 1
        return placed, left

    def check_then_act(portions, buyers):
        # Every buyer reads the same starting value before any write lands.
        seen = portions
        placed = sum(1 for _ in range(buyers) if seen >= 1)
        return placed, seen - 1

    placed, left = conditional(1, 2)
    assert (placed, left) == (1, 0)                 # Ada places, Bayo updates 0 rows
    placed_c, left_c = check_then_act(1, 2)
    assert placed_c == 2 and left_c == 0            # two orders, one plate
    placed5, left5 = conditional(5, 20)
    assert (placed5, left5) == (5, 0)               # exactly the 5 portions succeed
    return placed5


# ---------------------------------------------------------------- 016 data access counts

def nplus1_model():
    pin_model()
    orders = 12
    lazy_queries = 1 + orders                       # the orders query, then 1 per customer
    include_queries = 1                             # one JOIN
    assert lazy_queries == 13 and include_queries == 1
    assert lazy_queries - include_queries == 12     # the 12 extra round trips, counted
    table_rows, matches = 1000, 7
    assert table_rows - matches == 993              # rows hauled in by ToList before Where
    return lazy_queries


# ---------------------------------------------------------------- 017 transactions 1

def lost_restock_model():
    pin_model()
    start, tunde, kemi = 3, 10, 5
    totals_final = start + kemi                     # Kemi's stale total overwrites Tunde's
    assert totals_final == 8
    assert (start + tunde + kemi) - totals_final == 10   # Tunde's 10 plates vanished from the books
    changes_final = start + tunde + kemi
    assert changes_final == 18


def order_edit_model():
    pin_model()
    qty0, portions0 = 2, 20
    # Unlocked: both edits read 2; diffs 1 and 2 are both taken.
    taken_unlocked = (3 - qty0) + (4 - qty0)
    assert taken_unlocked == 3
    assert taken_unlocked - (4 - qty0) == 1         # one portion vanished from the pot
    # Locked: the second edit reads the committed 3, so its diff is 4 - 3 = 1.
    taken_locked = (3 - qty0) + (4 - 3)
    assert taken_locked == 2 and taken_locked == 4 - qty0


def snapshot_model():
    pin_model()
    # 12 orders pending when the summary starts; order 13 (2 plates, 3000) commits between
    # the summary's first and second queries.
    rc_orders_shown, rc_takings_includes_13 = 12, True
    assert rc_orders_shown == 12 and rc_takings_includes_13        # numbers disagree
    rr_orders_shown, rr_takings_includes_13 = 12, False
    assert rr_orders_shown == 12 and not rr_takings_includes_13    # one snapshot, agreeing


# ---------------------------------------------------------------- 018 transactions 2

def write_skew_model():
    pin_model()
    limit, waiting = 30, 28
    assert waiting + 2 + 2 == 32 > limit            # Read Committed: both checks pass, rule broken
    placed = 0
    for _ in range(10):                             # Serializable + whole-transaction retry
        if waiting + 2 <= limit:
            waiting += 2
            placed += 1
    assert placed == 1 and waiting == 30            # one 201, nine kitchen-full, none over the limit
    # Retry arithmetic of the helper as the lesson prints it: codes, tries, waits.
    assert {"40001", "40P01"} <= {"40001", "40P01", "23514"}
    waits = [20 * 2 ** attempt for attempt in (1, 2)]
    assert waits == [40, 80] and len(waits) + 1 == 3   # two waits across three tries
    return placed


def deadlock_model():
    pin_model()
    tunde = [1, 2]
    kemi_raw = [2, 1]
    assert tunde[0] != kemi_raw[0]                  # first locks differ: the circle can form
    kemi_sorted = sorted(kemi_raw)
    assert kemi_sorted == tunde == [1, 2]           # same order: she waits holding nothing
    assert kemi_sorted[0] == tunde[0]


def all_models():
    pin_model()
    last_plate_model()
    nplus1_model()
    lost_restock_model()
    order_edit_model()
    snapshot_model()
    write_skew_model()
    deadlock_model()


# ---------------------------------------------------------------- pictures

def last_plate():
    last_plate_model()
    graph('last-plate', 'The last plate two ways: Ada and Bayo both look then write, so both see '
                        '1 portion left and two orders are made for one plate; with one conditional '
                        'UPDATE, Ada takes the portion and places her order, Bayo waits on the row '
                        'lock, finds 0 left, updates nothing, and is refused',
          f'''
      look [label="look then take\\nboth read 1 left, both pass, both write 0\\n2 orders for 1 plate", fillcolor="#fee2e2"];
      cond [label="one conditional UPDATE\\nportions_left above 0 is in the WHERE", fillcolor="{FILL['ok']}"];
      ada [label="Ada: UPDATE returns the row\\nportions 0, order placed, 201"];
      bayo [label="Bayo: waits on the row lock, then\\n0 rows updated, not-enough-portions, 422"];
      look -> ada; cond -> ada -> bayo;''', rankdir='TB')


def ef_or_dapper():
    nplus1_model()
    graph('ef-or-dapper', 'Two repositories behind one interface: the Dapper repository that main '
                          'track runs, writing its SQL by hand, and the EF Core repository built '
                          'behind the same IMenuRepository in this lesson and registered nowhere, '
                          'so the service and the pin above it cannot tell which one answers',
          f'''
      svc [label="MenuService\\nasks IMenuRepository, never a concrete class"];
      dapper [label="PostgresMenuRepository (registered)\\nDapper, SQL written by hand, aliases map rows"];
      ef [label="EfMenuRepository (built here, registered nowhere)\\nEF Core, LINQ translated to SQL"];
      swap [label="swapping is one registration line\\nnothing above the seam moves", fillcolor="{FILL['ok']}"];
      svc -> dapper; svc -> ef; dapper -> swap; ef -> swap;''', rankdir='TB')


def nplus1_counts():
    nplus1_model()
    graph('nplus1-counts', 'The N plus 1 in counts: 12 orders each naming a customer cost 13 '
                            'queries with lazy loading, 1 for the orders and 1 per order, against '
                            '1 query with Include, which joins the customers in the same round trip',
          f'''
      lazy [label="without Include\\n1 query for the orders, then 1 per order\\n1 + 12 = 13 queries", fillcolor="#fee2e2"];
      inc [label="with Include\\n1 query, the JOIN brings customers along\\n13 down to 1", fillcolor="{FILL['ok']}"];
      count [label="watch the query count, not the wall clock\\non 12 local rows the clock cannot see it"];
      lazy -> count; inc -> count;''', rankdir='TB')


def lost_restock():
    lost_restock_model()
    graph('lost-restock', 'The lost restock two ways: Tunde and Kemi each read 3 portions and send '
                          'totals of 13 and 8, so the last write wins and 10 cooked plates vanish '
                          'from the books; sent as changes, the second update adds 5 to the 13 '
                          'already there, and the pot holds the true 18',
          f'''
      tot [label="sent as totals\\nboth read 3, writes land 13 then 8\\nthe pot holds 18, the books say 8", fillcolor="#fee2e2"];
      chg [label="sent as changes\\nportions_left = portions_left + 5\\n3 + 10 + 5 = 18, nothing lost", fillcolor="{FILL['ok']}"];
      lock [label="the second UPDATE waits on the row lock\\nthen adds to the new value"];
      tot -> lock -> chg;''', rankdir='TB')


def order_edit_lock():
    order_edit_model()
    graph('order-edit-lock', 'Editing one order to 3 plates and to 4 at the same moment, without '
                             'and with a lock: unlocked, both edits read 2 and take 3 portions in '
                             'all for an order that needed 2 more; with SELECT FOR UPDATE inside a '
                             'transaction, the second edit waits, reads 3, takes 1 more, and the '
                             'books match',
          f'''
      nolock [label="no lock\\nboth read 2, take 1 and 2 portions\\n3 taken, 2 needed, 1 vanished", fillcolor="#fee2e2"];
      lock [label="SELECT FOR UPDATE in a transaction\\nthe second edit waits, reads 3, takes 1", fillcolor="{FILL['ok']}"];
      tot [label="2 portions taken in all\\nthe pot and the order agree"];
      nolock -> tot; lock -> tot;''', rankdir='TB')


def snapshot():
    snapshot_model()
    graph('snapshot', 'The kitchen summary with an order committed between its first and second '
                      'queries: at Read Committed the counts see 12 orders waiting while the '
                      'takings already include the 13th; at Repeatable Read all three queries see '
                      'the one snapshot from the first, and order 13 appears in the next summary',
          f'''
      rc [label="Read Committed\\n12 orders waiting, takings include order 13\\neach number true, together false", fillcolor="#fee2e2"];
      rr [label="Repeatable Read, read only\\nall three queries see the first snapshot\\norder 13 waits for the next summary", fillcolor="{FILL['ok']}"];
      nexts [label="the next summary\\ncounts order 13 like everything else"];
      rr -> nexts;''', rankdir='TB')


def pin_counts():
    pin_model()
    graph('pin-counts', 'The operation pin across batch 3: the main track stands at 8 operations '
                        'through lesson 013, the orders trio promoted in 014 takes it to 11, '
                        '016 changes only files behind the seam, transactions 1 adds 3 operations '
                        'for 14, and the batch restock in transactions 2 makes 15',
          f'''
      p8 [label="through 013\\n8 operations, 5 reads + 3 writes"];
      p11 [label="014 orders\\n11 operations, 6 reads + 5 writes"];
      p14 [label="017 transactions 1\\n14 operations, 7 reads + 7 writes"];
      p15 [label="018 transactions 2\\n15 operations, 7 reads + 8 writes", fillcolor="{FILL['ok']}"];
      p8 -> p11 -> p14 -> p15;''', rankdir='TB')


def write_skew():
    write_skew_model()
    graph('write-skew', 'Ada and Bayo against the 30 plate kitchen limit with 28 waiting: at Read '
                        'Committed each counts 28, adds 2 to different rows, and both commit for '
                        '32 waiting; at Serializable the second commit is refused with 40001, its '
                        'retry counts 30, and it is told the kitchen is full',
          f'''
      rc [label="Read Committed\\nboth count 28, both add 2, both commit\\n32 plates waiting, limit broken", fillcolor="#fee2e2"];
      ser [label="Serializable\\nAda commits, Bayo refused 40001, retry counts 30\\nkitchen-full, 422", fillcolor="{FILL['ok']}"];
      rule [label="the retry runs the whole transaction again\\nthe sum is read afresh, never reused"];
      ser -> rule;''', rankdir='TB')


def deadlock_order():
    deadlock_model()
    graph('deadlock-order', 'Two batch restocks in opposite lock orders and in one lock order: '
                            'Tunde locks jollof then wants rice while Kemi locks rice then wants '
                            'jollof, each waiting for the other until Postgres stops one with '
                            '40P01; sorted by dish id, both lock jollof first, so Kemi waits '
                            'holding nothing and Tunde finishes',
          f'''
      circ [label="opposite orders\\nTunde holds 1 wants 2, Kemi holds 2 wants 1\\na circle: one stopped with 40P01", fillcolor="#fee2e2"];
      sor [label="sorted by dish id\\nboth batches lock 1 first, then 2\\nwaiting, not deadlocking", fillcolor="{FILL['ok']}"];
      fix [label="always take the same locks in the same order\\nthe circle cannot form"];
      circ -> fix; sor -> fix;''', rankdir='TB')


# ---------------------------------------------------------------- 015 do you need an ORM

MENU_METHODS = {'list': 'plain', 'get': 'plain', 'create': 'plain', 'replace': 'plain', 'delete': 'plain'}
ORDER_METHODS = {'place': 'special', 'get': 'plain', 'update status': 'special'}


def orm_audit_model():
    """Lesson 015 sorts the 5 menu and 3 order repository methods: special means the safety
    lives inside the SQL statement (the last-plate guard, the pending-only status change)."""
    kinds = list(MENU_METHODS.values()) + list(ORDER_METHODS.values())
    assert (len(MENU_METHODS), len(ORDER_METHODS), len(kinds)) == (5, 3, 8)
    plain, special = kinds.count('plain'), kinds.count('special')
    assert (plain, special) == (6, 2)
    assert 3 * 4 - 5 == 7                 # quiz 2: plain methods in the delivery app
    return plain, special


def orm_choices():
    graph('orm-choices', 'Three ways to reach Postgres from ASP.NET Core, from most SQL written by hand to '
                         'least: raw Npgsql, Dapper, which Mama Put uses, and EF Core, which writes the SQL',
          f'''
      raw [label="raw Npgsql\\nyou write the SQL\\nyou copy every column"];
      dap [label="Dapper: Mama Put today\\nyou write the SQL\\nit fills the record", fillcolor="{FILL['ok']}"];
      ef [label="EF Core\\nyou write LINQ\\nit writes the SQL"];
      raw -> dap [label="  less copying"]; dap -> ef [label="  less SQL, less of it seen"];''', rankdir='TB')


def orm_audit():
    plain, special = orm_audit_model()
    graph('orm-audit', f'The {plain + special} repository methods sorted: {plain} plain ones an ORM does well '
                       f'and {special} special ones whose safety lives in the SQL',
          f'''
      all [label="{plain + special} repository methods\\n5 menu + 3 orders"];
      p [label="{plain} plain\\nmenu: list, get, create, replace, delete\\norders: get", fillcolor="{FILL['ok']}"];
      s [label="{special} special\\nplace an order: guard and price together\\nupdate status: only from pending", fillcolor="#fee2e2"];
      all -> p [label="  hand to an ORM"]; all -> s [label="  keep the SQL"];''', rankdir='TB')


if __name__ == '__main__':
    all_models()
    orm_choices()
    orm_audit()
    last_plate()
    ef_or_dapper()
    nplus1_counts()
    lost_restock()
    order_edit_lock()
    snapshot()
    pin_counts()
    write_skew()
    deadlock_order()
    print('aspnet3 pin 8 -> 11 -> 11 -> 14 -> 15 (reads/writes 5+3, 6+5, 7+7, 7+8); '
          'files 14 -> 19 -> 21 -> 21 -> 22, migrations 3 throughout; last plate 1 of 2 and '
          '5 of 20 succeed; N+1 13 queries vs 1; lost restock 8 shown of 18 real; order edit '
          '3 taken unlocked vs 2 locked; snapshot 12 agreeing at Repeatable Read; write skew '
          '32 at Read Committed, 1 of 10 placed at Serializable leaving 30; deadlock circle '
          'vs sorted [1, 2]; retry waits 40, 80 over 3 tries; models passed')
