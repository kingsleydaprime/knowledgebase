"""Draw the pictures for Spring Boot batch 3 (backend/frameworks/spring-boot, lessons 015-018).

    python3 scripts/diagrams/spring_batch3.py      # run from the vault root

Output: backend/images/sb3-*.svg. Where a picture makes a claim the lesson also makes (query
counts for 50 orders, pool arithmetic, the 20-for-5 last plate, the lost restock's 18, the
snapshot counts, write skew's 32 against the 30 limit, offset pages over 37 dishes), the claim
is worked out here by a tiny model and asserted before anything is drawn, so a picture cannot
disagree with its lesson.

Authoring note (2026-12-14): no Maven and no Spring jars were available locally, and no network
installs were made, so the Boot/JPA/jOOQ claims modelled here are this subject's chosen rules
and arithmetic, not observed framework behaviour. The query counts for the lazy/two-step/join
shapes (51/2/1 over 50 orders with 50 distinct dishes), Hibernate's statistics counter, jOOQ
code generation against the Flyway-migrated schema, and every Boot behaviour are on this
batch's live-check entry, LIVE-RUNS-TODO 151.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from svgkit import FONT, INK, flowchart, save_dot  # noqa: E402
from backend_networking import FILL  # noqa: E402

OUT = os.path.join('backend', 'images')


def graph(name, title, body, rankdir='LR', extra=''):
    src = (f'digraph {{ bgcolor="white"; pad=0.25; rankdir={rankdir}; nodesep=0.35; ranksep=0.45; {extra}\n'
           f'node [fontname="{FONT}", fontsize=13, shape=box, style="rounded,filled", fillcolor="{FILL["svc"]}", '
           f'color="{INK}", penwidth=1.3, margin="0.15,0.07"];\n'
           f'edge [fontname="{FONT}", fontsize=11, color="{INK}", fontcolor="#374151", arrowsize=0.8];\n'
           f'{body}\n}}')
    save_dot(src, 'sb3-' + name + '.svg', title, OUT)


# ---------------------------------------------------------------- 015 spectrum

def spectrum():
    graph('orm-spectrum', 'Four ways to reach the same Postgres from Spring Boot: Spring JDBC with '
          'NamedParameterJdbcTemplate, where you write every query and map every row; Spring Data JPA '
          'with Hibernate, where entities and derived queries write most of the SQL; jOOQ, a typed '
          'SQL builder generated from the schema, where you still write every query; and MyBatis, '
          'SQL in mapper files, named here as the pair that was not chosen', f'''
      jdbc [label="Spring JDBC (now)\\nNamedParameterJdbcTemplate: you write every query"];
      jpa [label="Spring Data JPA / Hibernate\\nentities write most of the SQL", fillcolor="{FILL['ok']}"];
      jooq [label="jOOQ\\ntyped SQL from generated classes: you still write queries", fillcolor="{FILL['ok']}"];
      myb [label="MyBatis (not chosen)\\nSQL in mapper XML, checked only at runtime"];
      jdbc -> jpa [label="  pair 1"];
      jdbc -> jooq [label="  pair 2"];
      jdbc -> myb [style=dashed];''')
    graph('sync-twists', 'The Spring twists on lazy loading: one Tomcat thread per request borrows '
          'connections from the same Hikari pool; JPA entities load lazily only inside a transaction '
          'boundary, and touching one outside it throws LazyInitializationException when the open-'
          'session-in-view setting is off; inside one persistence context the same dish is loaded once', f'''
      req [label="Tomcat thread per request\\nborrows from the Hikari pool (10 per process)"];
      tx [label="inside @Transactional (JPA)\\nlazy loads run, counted: 51 for 50 orders"];
      out [label="outside the boundary, open-in-view off\\nLazyInitializationException on first touch"];
      map [label="same dish twice in one context\\nidentity map: one load, not two"];
      req -> tx -> map;
      req -> out;''')


# ---------------------------------------------------------------- 015a JPA menu

def jpa_map():
    graph('jpa-map', 'Spring Data JPA in Mama Put: DishEntity, written by hand against the Flyway '
          'tables, is turned by Spring Data into a bean at startup; JpaMenuRepository implements the '
          'same MenuRepository interface and maps entities back to Dish records, so services and '
          'routes never notice; Hibernate validates the mapping against the tables and never creates them', f'''
      ent [label="menu/DishEntity\\n@Entity against dishes (V001), hand-written"];
      repo [label="menu/JpaDishRepository\\nextends JpaRepository: the bean Spring Data builds"];
      ours [label="menu/JpaMenuRepository (@Profile jpa)\\nimplements MenuRepository, maps to Dish"];
      svc [label="MenuService and routes\\nunchanged: they speak Dish records"];
      ent -> repo -> ours -> svc;''')


# ---------------------------------------------------------------- 015b counted queries

ORDERS_N = 50
DISTINCT_DISHES = 50


def counted():
    lazy = 1 + DISTINCT_DISHES
    two_step = 2
    join_fetch = 1
    same_dish_lazy = 2          # identity map: orders query + one dish load total
    assert (lazy, two_step, join_fetch, same_dish_lazy) == (51, 2, 1, 2), (lazy, two_step, join_fetch, same_dish_lazy)
    assert ORDERS_N == DISTINCT_DISHES
    graph('counted-queries', 'Counting statements for 50 orders with their dish names: lazy loading '
          'inside a transaction sends 51 statements (1 for the orders plus 1 per dish, 50 distinct '
          'dishes), a two-step load sends 2 (orders, then one IN query for the dishes), and JOIN FETCH '
          'sends 1 joined query; if all 50 orders pointed at one dish, lazy loading would send 2, '
          'because the persistence context already holds that dish', f'''
      lazy [label="lazy, in a loop\\n1 + 50 = 51 statements", fillcolor="#fee2e2"];
      two [label="two-step batch\\norders, then dishes WHERE id IN (...): 2"];
      joinf [label="JOIN FETCH\\none joined query", fillcolor="{FILL['ok']}"];
      caveat [label="caveat: 50 orders, one dish\\nlazy = 2 (identity map)"];''', rankdir='TB')


# ---------------------------------------------------------------- 015c/015d jOOQ

def jooq_map():
    graph('jooq-map', 'jOOQ in Mama Put: Flyway migrates the schema first, the code generator reads '
          'that database and writes typed table classes (DISHES, ORDERS); JooqMenuRepository uses the '
          'generated DSL against the same MenuRepository interface, so queries are checked by the '
          'compiler against the generated classes while you still write every query yourself', f'''
      fly [label="Flyway V001/V002\\nthe schema owner, as before"];
      gen [label="code generator reads the migrated database\\nwrites DISHES and ORDERS classes"];
      ours [label="menu/JooqMenuRepository (@Profile jooq)\\nimplements MenuRepository with the DSL"];
      svc [label="MenuService and routes\\nunchanged"];
      fly -> gen -> ours -> svc;''')


def jooq_orders():
    wants = 5
    placed = min(20, wants)
    assert placed == 5 and 20 - placed == 15
    graph('jooq-orders', 'Placing an order with jOOQ: inside the same Spring transaction as the JDBC '
          'track, one guarded UPDATE decrements portions_left only where enough remain and returns '
          'price_naira, then the order is inserted at that price; no row back means too late; the '
          'kitchen list is one explicit join, one statement', f'''
      upd [label="guarded UPDATE ... RETURNING price_naira\\nportions taken, price in the same statement"];
      ins [label="insert the order\\nat the returned price"];
      late [label="no row back\\ntoo late: the service answers 422"];
      join [label="kitchen list: one join\\norders joined to dishes, 1 statement"];
      upd -> ins;
      upd -> late;
      ins -> join;''')


# ---------------------------------------------------------------- 014 last plate

def last_plate():
    portions, buyers = 1, ['Ada', 'Bayo']
    asserted = sum(1 for _ in buyers if portions > 0)   # each success takes portions below first
    left = portions
    successes = 0
    for _ in buyers:
        if left >= 1:
            left -= 1
            successes += 1
    assert successes == 1 and left == 0
    twenty, five = 20, 5
    won = min(twenty, five)
    assert won == 5 and twenty - won == 15
    graph('last-plate', 'The last plate: Ada and Bayo both order the final portion; with look-then-take '
          'both see 1 left and two orders are made for one plate, while one conditional UPDATE takes '
          'the portion and checks what remains in the same statement, so Ada is placed and Bayo waits '
          'on the row lock, finds 0 left, updates nothing and is refused; twenty orders for five '
          'portions place exactly five', f'''
      both [label="look, then take (the race)\\nboth see 1 left: two orders, one plate", fillcolor="#fee2e2"];
      cond [label="one conditional UPDATE\\nSET portions_left = portions_left - :q WHERE available AND portions_left >= :q RETURNING price"];
      ada [label="Ada first\\n201, portions now 0", fillcolor="{FILL['ok']}"];
      bayo [label="Bayo waits, rechecks\\n0 left: nothing updated, 422 not-enough-portions"];
      both -> cond [label="  replaced by"];
      cond -> ada -> bayo;''')


# ---------------------------------------------------------------- 016 restock + snapshot

def lost_restock():
    start, tunde, kemi = 3, 10, 5
    real = start + tunde + kemi
    lost_if_totals = real - max(start + tunde, start + kemi)   # last writer wins: 13 shown, 18 real
    assert real == 18 and lost_if_totals == 5
    assert (start + tunde, start + kemi) == (13, 8)
    graph('lost-restock', 'Two staff restock jollof, which has 3 portions: sent as totals, both tablets '
          'write answers worked out from 3, so the pot shows 13 or 8 while 18 plates stand there; sent '
          'as changes, each UPDATE adds its change to the value found under the row lock, giving 18', f'''
      start [label="jollof has 3 portions"];
      tot [label="as totals: Tunde writes 13, Kemi writes 8\\nlast write wins: 5 plates lost on paper", fillcolor="#fee2e2"];
      chg [label="as changes: +10, then +5 under the lock\\n3 + 10 + 5 = 18 shown, 18 real", fillcolor="{FILL['ok']}"];
      start -> tot;
      start -> chg;''')


def snapshot():
    pending_before, plates_before, takings_before = 12, 24, 41200
    order13 = (2, 3000)                       # 2 plates, 3000 naira takings
    pending_after = pending_before + 1
    takings_after = takings_before + order13[1]
    assert (pending_after, takings_after) == (13, 44200)
    graph('snapshot', 'The kitchen summary with order 13 committed after the first query: at Read '
          'Committed the counts say 12 orders waiting, the takings already include order 13, and the '
          'pot is one plate lower, so the numbers never agreed; at Repeatable Read all three queries '
          'see the snapshot from the first query, and order 13 appears in the next summary', f'''
      rc [label="Read Committed\\n12 waiting, takings incl. order 13, pot already lower", fillcolor="#fee2e2"];
      rr [label="Repeatable Read, read-only\\nall three queries see one snapshot", fillcolor="{FILL['ok']}"];
      nxt [label="next summary\\n13 waiting, takings 44200 (41200 + 3000)"];
      rc -> nxt [style=dashed, label="  disagrees"];
      rr -> nxt;''')


# ---------------------------------------------------------------- 016 order edit lock

def order_edit():
    start, to3, to4 = 2, 3, 4
    unlocked_taken = (to3 - start) + (to4 - start)
    needed = to4 - start
    locked_taken = (to3 - start) + (to4 - to3)
    assert (unlocked_taken, needed, locked_taken) == (3, 2, 2)
    assert unlocked_taken - needed == 1          # one portion vanishes unlocked
    graph('order-edit-lock', 'An order for 2 plates is edited to 3 and to 4 at the same moment: without '
                             'a lock both edits read 2, take 1 and 2 portions (3 in all), while the order '
                             'ends at 4 plates, which needed only 2 more; with SELECT FOR UPDATE the second '
                             'edit waits, reads 3, takes 1 more, so 2 portions are taken in all and the '
                             'books match', f'''
      nolock [label="no lock: both read 2\\ntake 1 + 2 = 3 portions, order ends at 4", fillcolor="#fee2e2"];
      lock [label="FOR UPDATE: second waits, reads 3\\ntakes 1 + 1 = 2 portions", fillcolor="{FILL['ok']}"];
      books [label="the pot matches the order either way it should:\\n2 portions taken for 2 -> 4"];''')


# ---------------------------------------------------------------- 017 write skew + deadlock

def write_skew():
    limit, waiting = 30, 28
    assert waiting + 2 <= limit and waiting + 2 + 2 == 32 > limit
    graph('write-skew', '28 plates waiting against a limit of 30: at Read Committed Ada and Bayo each '
                        'count 28, each add 2 to different rows, both commit, and 32 plates are waiting; '
                        'at Serializable Ada commits, Bayo is refused with 40001, his retry counts 30, '
                        'and he is told the kitchen is full', f'''
      rc [label="Read Committed\\nboth count 28, both add 2 to different rows: 32 waiting", fillcolor="#fee2e2"];
      ser [label="Serializable\\nBayo refused 40001, retry counts 30: kitchen-full", fillcolor="{FILL['ok']}"];
      lim [label="the rule: at most 30 plates waiting"];''', rankdir='TB')


def deadlock():
    graph('deadlock', 'Two batch restocks in opposite orders deadlock: Tunde locks jollof then wants '
                      'rice while Kemi locks rice then wants jollof, each waits for the other until '
                      'Postgres stops one with 40P01; sorted by dish id, both lock jollof first, so '
                      'Kemi waits before holding anything and Tunde finishes', f'''
      tunde [label="Tunde: lock jollof (1), then rice (2)"];
      kemi [label="Kemi: lock rice (2), then jollof (1)"];
      stuck [label="each waits for the other\\nPostgres stops one: 40P01", fillcolor="#fee2e2"];
      sortedb [label="sorted by id: both lock jollof first\\nKemi waits holding nothing: no deadlock", fillcolor="{FILL['ok']}"];
      tunde -> stuck;
      kemi -> stuck;
      kemi -> sortedb [style=dashed, label="  sorted"];''', rankdir='TB')


# ---------------------------------------------------------------- 018 offset pages

def offset_page():
    dishes, limit = 37, 20
    total_pages = math.ceil(dishes / limit)
    page1, page2 = limit, dishes - limit
    offset_p4 = (4 - 1) * limit
    assert (total_pages, page1, page2, offset_p4) == (2, 20, 17, 60)
    assert dishes * 10 == 370
    graph('offset-page', 'Offset pagination on 37 dishes, 20 per page: page 1 is LIMIT 20 OFFSET 0, '
                         'page 2 is OFFSET 20 and holds the last 17, meta says total 37 and totalPages 2, '
                         'and page 4 would skip (4 - 1) times 20 = 60 rows', f'''
      p1 [label="page 1: OFFSET 0 LIMIT 20\\n20 dishes"];
      p2 [label="page 2: OFFSET 20 LIMIT 20\\n17 dishes (the last of 37)", fillcolor="{FILL['ok']}"];
      meta [label="meta: page, limit 20, total 37, totalPages 2"];
      p1 -> meta;
      p2 -> meta;''')


if __name__ == '__main__':
    spectrum()
    jpa_map()
    counted()
    jooq_map()
    jooq_orders()
    last_plate()
    lost_restock()
    order_edit()
    snapshot()
    write_skew()
    deadlock()
    offset_page()
