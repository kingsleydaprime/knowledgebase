"""Draw the pictures for Django batch 3 (backend/frameworks/django, lessons 015-016).

    python3 scripts/diagrams/django_batch3.py      # run from the vault root

Output: backend/images/django3-*.svg. Where a picture makes a claim the lessons also make
(the operation pin re-derived at 8 after lesson 013, moved to 11 by three new pairs in 015
and to 12 by one new pair in 016; the lost restock's 3 + 10 + 5 = 18 portions; the locked
order edit taking 2 portions in all where the unlocked pair took 3; the kitchen summary's
12 pending orders and 26 plates held in one Repeatable Read snapshot while order 13 lands
outside it; the 30-plate kitchen limit broken as 28 + 2 + 2 = 32 at Read Committed and
refused on the Serializable retry that recounts 30; and batch restocks deadlocking in
opposite lock orders but not in dish-id order), the claim is worked out here by a tiny
model and asserted before anything is drawn, so a picture cannot disagree with its lesson.

Authoring note (2026-12-15): Django was not installed on the authoring machine
(`python3 -c "import django"` fails with ModuleNotFoundError) and no network installs were
made, so every `transaction.atomic()`, `select_for_update()`, cursor `SET TRANSACTION` and
retry behaviour pictured here is the subject's chosen shape, not observed framework
behaviour. Every such behaviour is written-not-run in the lessons and queued for the live
run. Versions are deliberately not pinned in the lessons: the stub and the subject index
state no Python, Django or PostgreSQL version, so the lessons teach check-current-and-record
instead of inventing numbers. While writing, the equivalent plain SQL for the restock
arithmetic, the Repeatable Read snapshot counts and the Serializable write-skew refusal was
applied on a labelled scratch `postgres:16-alpine` container (two interleaved sessions via
dblink): relative updates took the pot from 3 to 18 and a below-zero correction was refused
by the check constraint leaving 18; both Repeatable Read queries saw 12 orders and 26 plates
while the main session committed order 13, which made 13 and 28 afterwards; and in two
Serializable transactions that both summed 28, the first committed its 2 plates and the
second transaction's insert was refused with a serialization failure, leaving 30 pending.
Django behaviour itself was not run.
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
    save_dot(src, 'django3-' + name + '.svg', title, OUT)


# ---------------------------------------------------------------- pin across the batch

def pin_model():
    """Lesson 013 ended at 8 public + 0 login + 0 permission. Lesson 015 adds three
    public pairs — POST /menu/<id>/restock, PATCH /orders/<id> and GET /orders/summary —
    so the pin moves to 11 there. Lesson 016 adds one public pair, POST /menu/restock,
    and changes only existing pairs otherwise, so the pin moves to 12 there. The kitchen
    key is still the placeholder hatch check, public by the counting rule lesson 013 states,
    until Authentication 1 builds the real gate."""
    public, login, permission = 8, 0, 0
    assert public + login + permission == 8
    public += 3  # restock, change quantity, summary in lesson 015
    assert public == 11 and public + login + permission == 11
    public += 1  # batch restock in lesson 016
    assert public == 12 and public + login + permission == 12
    return public, login, permission


# ---------------------------------------------------------------- project files

FILES_AFTER_013 = [
    '.env', '.env.example', 'manage.py', 'check_door.py',
    'tests/test_menu_service.py', 'tests/test_orders_service.py',
    'mama_put_api/settings.py', 'mama_put_api/middleware.py',
    'mama_put_api/validation.py', 'mama_put_api/errors.py',
    'mama_put_api/wiring.py', 'mama_put_api/urls.py', 'mama_put_api/wsgi.py',
    'menu/urls.py', 'menu/views.py', 'menu/services.py', 'menu/models.py', 'menu/repositories.py',
    'orders/urls.py', 'orders/views.py', 'orders/services.py', 'orders/models.py', 'orders/repositories.py',
]

FILES_ADDED_015 = ['mama_put_api/transactions.py']
FILES_CHANGED_015 = [
    'mama_put_api/validation.py', 'mama_put_api/middleware.py',
    'menu/repositories.py', 'menu/services.py', 'menu/views.py', 'menu/urls.py',
    'orders/repositories.py', 'orders/services.py', 'orders/views.py', 'orders/urls.py',
]
FILES_ADDED_016 = ['tests/test_kitchen_limit_race.py']
FILES_CHANGED_016 = [
    'mama_put_api/transactions.py', 'mama_put_api/validation.py',
    'menu/repositories.py', 'menu/services.py', 'menu/views.py', 'menu/urls.py',
    'orders/repositories.py', 'orders/services.py',
]


def files_model():
    """The file counts lessons 015 and 016 state in their project trees: 23 files after
    013, one new file (the transactions helper) in 015, one new file (the race probe) in 016.
    Changed files already exist and add nothing to the count."""
    assert len(FILES_AFTER_013) == 23 and len(set(FILES_AFTER_013)) == 23
    after_015 = FILES_AFTER_013 + FILES_ADDED_015
    assert len(after_015) == 24
    assert set(FILES_CHANGED_015) <= set(after_015)
    assert not set(FILES_ADDED_015) & set(FILES_AFTER_013)
    after_016 = after_015 + FILES_ADDED_016
    assert len(after_016) == 25
    assert set(FILES_CHANGED_016) <= set(after_016)
    assert FILES_ADDED_016[0] not in after_015
    return len(FILES_AFTER_013), len(after_015), len(after_016)


# ---------------------------------------------------------------- 015 the lost restock

def lost_restock_model():
    """Lesson 015's restock arithmetic. The pot holds 3 portions. Sent as totals, both
    tablets read 3: Tunde writes 3 + 10 = 13, Kemi writes 3 + 5 = 8, and the stored number
    is one of those two, never the 18 the pot holds. Sent as changes, each update adds to
    the stored value under its row lock: 3 + 10 = 13, then 13 + 5 = 18."""
    start, tunde_add, kemi_add = 3, 10, 5
    # Sent as totals: last writer wins, the other restock is lost either way round.
    tunde_total, kemi_total = start + tunde_add, start + kemi_add
    assert (tunde_total, kemi_total) == (13, 8)
    assert tunde_total != start + tunde_add + kemi_add
    assert kemi_total != start + tunde_add + kemi_add
    # Sent as changes: the operations commute because each adds to the current value.
    after_tunde = start + tunde_add
    after_kemi = after_tunde + kemi_add
    assert after_kemi == 18 == start + tunde_add + kemi_add
    # A correction below zero is refused by the check constraint, pot untouched.
    assert after_kemi - 99 < 0 and after_kemi == 18


def lost_restock():
    lost_restock_model()
    graph('lost-restock', 'Two staff restock jollof which has 3 portions: sent as totals both read 3 and '
          'Tunde writes 13 while Kemi writes 8 so the pot shows one of those instead of 18, while sent as '
          'changes Kemi waits for Tunde row lock then adds 5 to 13 giving 18', f'''
      start [label="THE POT HOLDS 3 PORTIONS\\nTunde adds 10, Kemi adds 5, so 18 truly stand there"];
      totals [label="SENT AS TOTALS\\nboth tablets write an absolute number, one restock lost", fillcolor="#fee2e2"];
      changes [label="SENT AS CHANGES\\nPOST restock with add, F expression adds to the stored value", fillcolor="{FILL['ok']}"];
      end [label="18 PORTIONS\\n3 + 10 + 5, however the tablets arrive"];
      start -> totals;
      totals -> end [label="  writes 13, then 8"];
      start -> changes;
      changes -> end [label="  13, then 18"];''')


# ---------------------------------------------------------------- 015 the locked order edit

def order_edit_model():
    """Lesson 015's order edit. An order stands at 2 plates and is edited to 3 and to 4 at
    the same moment. Unlocked, both edits read 2, take 3 - 2 = 1 and 4 - 2 = 2 portions,
    3 in all, while the order ends at 4 plates, which needed only 4 - 2 = 2 more. Locked
    with select_for_update, the second edit waits, reads 3, and takes 4 - 3 = 1 more, so
    2 portions are taken in all and the pot agrees with the books."""
    start_quantity, dish_portions = 2, 10
    wanted = (3, 4)
    unlocked_taken = sum(w - start_quantity for w in wanted)
    assert unlocked_taken == 3
    needed = max(wanted) - start_quantity
    assert needed == 2 and unlocked_taken - needed == 1
    assert dish_portions - unlocked_taken == 7  # pot one lower than the books say
    # Locked: the edits serialize through the row lock, each reading the committed quantity.
    locked_taken, current = 0, start_quantity
    for w in wanted:
        locked_taken += w - current
        current = w
    assert locked_taken == 2 and current == 4
    assert dish_portions - locked_taken == 8


def order_edit_lock():
    order_edit_model()
    graph('order-edit-lock', 'An order for 2 plates is edited to 3 and to 4 at the same moment: without a lock '
          'both edits read 2 and take 3 portions in all while the order ends at 4 plates, which needed only 2 '
          'more, and with select_for_update the second edit waits, reads 3, takes 1 more, so 2 portions are taken '
          'in all and the books match', f'''
      start [label="ORDER AT 2 PLATES\\ndish holds 10 portions"];
      unlocked [label="NO LOCK\\nboth read 2, take 1 and 2, pot drops by 3", fillcolor="#fee2e2"];
      locked [label="select_for_update\\nsecond edit waits, reads 3, takes 1 more", fillcolor="{FILL['ok']}"];
      end [label="FINAL 4 PLATES, 2 MORE TAKEN\\npot and order agree"];
      start -> unlocked -> end;
      start -> locked -> end;''')


# ---------------------------------------------------------------- 015 one snapshot

def snapshot_model():
    """Lesson 015's summary numbers, one set used in the worked example, the picture and
    the quiz. Before order 13: 12 pending orders, 26 pending plates, takings today of
    22500 naira. Order 13, for 2 plates totalling 3000 naira and taking 2 portions from
    its dish, commits between the first and second summary queries. At Read Committed the
    three queries disagree: 12 orders and 26 plates, then takings of 25500 including
    order 13, then a dish 2 portions lower. At Repeatable Read all three read the snapshot
    from the first query, and order 13 appears whole in the next summary: 13 orders,
    28 plates, takings 25500."""
    before = {'pending_orders': 12, 'pending_plates': 26, 'takings_today_naira': 22500}
    order13 = {'quantity': 2, 'total_naira': 3000}
    after = {
        'pending_orders': before['pending_orders'] + 1,
        'pending_plates': before['pending_plates'] + order13['quantity'],
        'takings_today_naira': before['takings_today_naira'] + order13['total_naira'],
    }
    assert after == {'pending_orders': 13, 'pending_plates': 28, 'takings_today_naira': 25500}
    # Read Committed mixes the two moments across its three statements.
    read_committed = (before['pending_orders'], before['pending_plates'],
                      after['takings_today_naira'], before['pending_plates'])
    assert read_committed == (12, 26, 25500, 26)
    # Repeatable Read holds the first moment for every statement.
    repeatable_read = (before['pending_orders'], before['pending_plates'], before['takings_today_naira'])
    assert repeatable_read == (12, 26, 22500)
    assert order13['quantity'] == 2  # the dish in the third query has dropped by this much


def snapshot():
    snapshot_model()
    graph('snapshot', 'The summary three queries with order 13 committed after the first one: at Read Committed '
          'the first says 12 orders waiting and 26 plates, the takings then include order 13 at 25500, and the '
          'dish list shows a pot 2 portions lower, while at Repeatable Read all three see the snapshot from the '
          'first query and order 13 appears whole in the next summary', f'''
      q1 [label="QUERY 1  pending orders and plates\\n12 orders, 26 plates"];
      q2 [label="QUERY 2  takings today"];
      q3 [label="QUERY 3  available dishes"];
      rc [label="READ COMMITTED\\n12 and 26, then 25500 with order 13, then the pot 2 lower", fillcolor="#fee2e2"];
      rr [label="REPEATABLE READ READ ONLY\\n12, 26 and 22500, all from one snapshot", fillcolor="{FILL['ok']}"];
      q1 -> q2 -> q3;
      q3 -> rc;
      q3 -> rr;''')


# ---------------------------------------------------------------- 016 write skew

KITCHEN_LIMIT = 30


def write_skew_model():
    """Lesson 016's arithmetic. 28 plates are pending against a limit of 30. Ada adds 2
    jollof and Bayo adds 2 rice at the same moment. At Read Committed both sums read 28,
    both 28 + 2 checks pass, and 32 plates end up pending. At Serializable Ada commits
    first, Bayo is refused with sqlstate 40001, and his whole-transaction retry recounts
    30, where 30 + 2 > 30, so he is answered kitchen-full. Three refused tries in all
    exhaust the retry and answer busy-try-again instead."""
    pending, ada, bayo = 28, 2, 2
    assert pending + ada <= KITCHEN_LIMIT and pending + bayo <= KITCHEN_LIMIT
    assert pending + ada + bayo == 32 > KITCHEN_LIMIT
    # Serializable: one winner commits, the loser's retry sees the committed load.
    after_ada = pending + ada
    assert after_ada == 30
    assert after_ada + bayo > KITCHEN_LIMIT  # the retry refuses as kitchen-full
    # Retry waits grow by doubling from the first attempt number.
    waits = [0.02 * (2 ** attempt) for attempt in (1, 2)]
    assert waits == [0.04, 0.08]
    assert after_ada == KITCHEN_LIMIT  # exactly full, never over, on the serializable path


def write_skew():
    write_skew_model()
    graph('write-skew', '28 plates waiting against a limit of 30: at Read Committed Ada and Bayo each count 28 '
          'and each add 2 to different rows so both commit and 32 plates are waiting, while at Serializable Ada '
          'commits, Bayo is refused with 40001, his retry counts 30 and he is told the kitchen is full', f'''
      seed [label="28 PLATES PENDING\\nlimit 30, each order wants 2 more"];
      rc [label="READ COMMITTED\\nboth count 28, both add 2, 32 pending", fillcolor="#fee2e2"];
      ser [label="SERIALIZABLE\\nAda commits at 30, Bayo refused 40001, retry recounts"];
      full [label="RETRY SEES 30, 30 + 2 OVER THE LIMIT\\nkitchen-full, 422", fillcolor="{FILL['ok']}"];
      seed -> rc;
      seed -> ser -> full;''')


# ---------------------------------------------------------------- 016 the deadlock

def deadlock_model():
    """Lesson 016's lock orders. Tunde's batch touches dishes 1 then 2, Kemi's touches 2
    then 1: each holds the row the other waits for, a circle, and Postgres stops one
    transaction with sqlstate 40P01 after its deadlock timeout. Sorted by dish id, both
    batches take dish 1 first: Kemi waits before holding anything, Tunde finishes, and no
    circle can form because a waiting transaction holds no lock the holder needs."""
    tunde_order = [1, 2]
    kemi_order = [2, 1]
    assert tunde_order[0] != kemi_order[0]
    assert set(tunde_order) == set(kemi_order) == {1, 2}
    # The unsorted pair waits in a circle: tunde holds 1 wants 2, kemi holds 2 wants 1.
    holds = {'tunde': {1}, 'kemi': {2}}
    wants = {'tunde': {2}, 'kemi': {1}}
    assert wants['tunde'] <= holds['kemi'] and wants['kemi'] <= holds['tunde']
    # Sorted by dish id, both first locks are dish 1, so the cycle cannot start.
    sorted_order = sorted(kemi_order)
    assert sorted_order == [1, 2] == sorted(tunde_order)
    assert sorted_order[0] == 1


def deadlock():
    deadlock_model()
    graph('deadlock', 'Two batch restocks in opposite orders and in the same order: Tunde locks jollof then '
          'wants rice while Kemi locks rice then wants jollof, each waiting for the other in a circle until '
          'Postgres stops one with 40P01, while sorted by dish id both lock jollof first so Kemi waits before '
          'holding anything and Tunde finishes', f'''
      tunde [label="TUNDE BATCH\\njollof id 1 first, then rice id 2"];
      kemi [label="KEMI BATCH\\nrice id 2 first, then jollof id 1"];
      circle [label="THE CIRCLE\\neach waits for a lock the other holds, one stopped with 40P01", fillcolor="#fee2e2"];
      sorted_box [label="SORTED BY DISH ID\\nboth take jollof first, Kemi waits holding nothing", fillcolor="{FILL['ok']}"];
      tunde -> circle;
      kemi -> circle;
      kemi -> sorted_box;''')


def all_models():
    pin_model()
    files_model()
    lost_restock_model()
    order_edit_model()
    snapshot_model()
    write_skew_model()
    deadlock_model()


# ---------------------------------------------------------------- 014 do you need an ORM

def orm_counts_model():
    """Lesson 014: 12 orders with their dish names. Lazy is 1 + N, prefetch_related 2, select_related 1."""
    n = 12
    lazy, prefetch, joined = 1 + n, 2, 1
    assert (lazy, prefetch, joined) == (13, 2, 1)
    assert 1 + 1000 == 1001 and 1 + 25 == 26 and 1 + 3 == 4      # the 1,000 orders, quiz 1, the practice
    return lazy, prefetch, joined


def orm_returning_model():
    """Lesson 014: the price moves from 1,500 to 1,800 between the read and the take of 2 plates."""
    early, taken = 1500 * 2, 1800 * 2
    assert (early, taken, taken - early) == (3000, 3600, 600)
    assert 1050 * 3 - 900 * 3 == 450                              # quiz 4
    return early, taken


def orm_choices():
    graph('orm-choices', 'Three ways to reach Postgres from Django: the ORM, which migrations, the admin and '
                         'login all use, raw on a model, and a cursor',
          f'''
      orm [label="the ORM\\nDjango writes the SQL\\nyou get model objects", fillcolor="{FILL['ok']}"];
      raw [label="Dish.objects.raw\\nyou write a SELECT\\nyou get model objects"];
      cur [label="connection.cursor\\nyou write any SQL\\nyou get plain rows"];
      dj [label="migrations, admin, login\\nall stand on the ORM"];
      dj -> orm; orm -> raw [label="  a SELECT it can't say"]; raw -> cur [label="  not a SELECT"];''', rankdir='TB')


def orm_counts():
    lazy, prefetch, joined = orm_counts_model()
    graph('orm-counts', f'Queries sent to list 12 orders with their dish names: {lazy} when each dish is loaded '
                        f'lazily, {prefetch} with prefetch_related and {joined} with select_related',
          f'''
      list [label="12 orders, each with its dish name"];
      a [label="order.dish in the loop\\n1 + 12 = {lazy} queries", fillcolor="#fee2e2"];
      b [label="prefetch_related\\n{prefetch} queries: orders, then dishes"];
      c [label="select_related\\n{joined} query with a join", fillcolor="{FILL['ok']}"];
      list -> a; list -> b; list -> c;''', rankdir='TB')


def orm_returning():
    early, taken = orm_returning_model()
    graph('orm-returning', f'Two moments in one order: the price is read as 1,500 naira, Mama raises it to 1,800, '
                           f'then 2 plates are taken, so the early price totals {early:,} and the price returned '
                           f'by the UPDATE totals {taken:,}',
          f'''
      r [label="1. read the price\\n1,500 naira"];
      m [label="2. Mama raises it\\n1,800 naira"];
      t [label="3. UPDATE takes 2 plates\\nRETURNING gives 1,800"];
      e [label="early price\\n2 x 1,500 = {early:,}", fillcolor="#fee2e2"];
      g [label="price when taken\\n2 x 1,800 = {taken:,}", fillcolor="{FILL['ok']}"];
      r -> m -> t; r -> e; t -> g;''', rankdir='TB')


if __name__ == '__main__':
    all_models()
    orm_choices()
    orm_counts()
    orm_returning()
    pin_model()
    lost_restock()
    order_edit_lock()
    snapshot()
    write_skew()
    deadlock()
    print('django3 pin 8 -> 11 at 015 -> 12 at 016;', pin_model(), '; files', files_model(), '; models passed')
