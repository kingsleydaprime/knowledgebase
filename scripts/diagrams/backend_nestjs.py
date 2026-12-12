"""Draw the pictures for the NestJS subject (backend/frameworks/nestjs) as small SVG files.

    python3 scripts/diagrams/backend_nestjs.py      # run from the vault root

Output: backend/images/ns-*.svg. Where a picture makes a claim the lesson also makes (which migration
runs, how many connections the pool hands out, how many orders the last plate can take), the claim is
worked out here by a tiny model and asserted before anything is drawn, so a picture can't disagree
with its lesson.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from svgkit import INK, FONT, save_dot  # noqa: E402
from backend_networking import FILL  # noqa: E402

OUT = os.path.join('backend', 'images')


def graph(name, title, body, rankdir='LR', extra=''):
    src = (f'digraph {{ bgcolor="white"; pad=0.25; rankdir={rankdir}; nodesep=0.35; ranksep=0.45; {extra}\n'
           f'node [fontname="{FONT}", fontsize=13, shape=box, style="rounded,filled", fillcolor="{FILL["svc"]}", '
           f'color="{INK}", penwidth=1.3, margin="0.15,0.07"];\n'
           f'edge [fontname="{FONT}", fontsize=11, color="{INK}", fontcolor="#374151", arrowsize=0.8];\n'
           f'{body}\n}}')
    save_dot(src, 'ns-' + name + '.svg', title, OUT)


# ---------------------------------------------------------------- 012 data with PostgreSQL 1

def migrations():
    files = ['001_create_dishes.sql', '002_create_orders.sql', '003_add_dish_description.sql']
    applied = {'001_create_dishes.sql', '002_create_orders.sql'}
    to_run = [f for f in sorted(files) if f not in applied]
    assert to_run == ['003_add_dish_description.sql']          # the runner applies only the new one
    assert [f for f in sorted(files) if f not in applied | set(to_run)] == []   # a second run does nothing
    graph('migrations', 'The NestJS migration runner: it lists migrations/ in order, skips the files recorded in the '
          'schema_migrations table (001 and 002), runs only 003 inside a transaction and records it, so a second run '
          'does nothing', f"""
      folder [label="migrations/\\n001_create_dishes.sql\\n002_create_orders.sql\\n003_add_dish_description.sql", fillcolor="{FILL['client']}"];
      table [label="schema_migrations\\n001, 002 already applied", fillcolor="{FILL['db']}"];
      runner [label="npm run migrate\\nfor each file, in order", fillcolor="{FILL['lb']}"];
      skip [label="001, 002: skip"];
      run [label="003: BEGIN, run the SQL,\\nrecord it, COMMIT", fillcolor="{FILL['ok']}"];
      again [label="run it again:\\nnothing to do", fillcolor="{FILL['client']}"];
      folder -> runner; table -> runner; runner -> skip; runner -> run; run -> again [style=dashed];""", rankdir='TB')


# ---------------------------------------------------------------- 013 data with PostgreSQL 2

POOL_MAX = 10


def pool():
    requests = 11
    borrowed, waiting = min(requests, POOL_MAX), max(0, requests - POOL_MAX)
    assert (borrowed, waiting) == (10, 1)
    graph('pool', 'A connection pool with max 10, provided once by NestJS in DatabaseModule: eleven requests need the '
          'database at once, ten borrow a connection, the eleventh waits a few milliseconds until one is given back', f"""
      reqs [label="11 requests\\nat the same instant", fillcolor="{FILL['client']}"];
      pool [label="PG_POOL from DatabaseModule, max {POOL_MAX}\\nopened once, reused everywhere", fillcolor="{FILL['lb']}"];
      busy [label="{borrowed} borrow a connection\\nrun their queries, give it back"];
      wait [label="{waiting} waits\\nfor the first one returned", fillcolor="{FILL['cache']}"];
      pg [label="PostgreSQL\\nat most {POOL_MAX} connections from us", fillcolor="{FILL['db']}"];
      reqs -> pool; pool -> busy; pool -> wait; busy -> pg; wait -> busy [style=dashed, label="then"];""", rankdir='TB')


def injection():
    bad = "SELECT * FROM dishes WHERE id = " + "1;DROP TABLE orders"
    assert bad.count(';') == 1                                  # the pasted value turned one statement into two
    graph('injection', 'SQL injection: pasting the id 1;DROP TABLE orders into the SQL text makes two statements and '
          'deletes every order; with a placeholder, Postgres gets the SQL and the value separately and the value '
          'just matches no dish', f"""
      subgraph cluster_bad {{ label="Pasted into the text"; fontname="{FONT}"; fontsize=13; color="#dc2626";
        b1 [label="`WHERE id = ${{id}}`", fillcolor="{FILL['bad']}"];
        b2 [label="SELECT ... WHERE id = 1;\\nDROP TABLE orders", fillcolor="{FILL['bad']}"];
        b3 [label="two statements run:\\nevery order gone", fillcolor="{FILL['bad']}"];
        b1 -> b2 -> b3; }}
      subgraph cluster_ok {{ label="A placeholder"; fontname="{FONT}"; fontsize=13; color="#059669";
        g1 [label="WHERE id = $1   with   [id]", fillcolor="{FILL['ok']}"];
        g2 [label="SQL and value\\nsent separately", fillcolor="{FILL['ok']}"];
        g3 [label="a strange id:\\nmatches no dish", fillcolor="{FILL['ok']}"];
        g1 -> g2 -> g3; }}""", rankdir='TB')


# ---------------------------------------------------------------- 014 data with PostgreSQL 3

def take_portions_naive(portions, orders):
    """check, then act: every request reads before anyone writes."""
    seen = [portions for _ in range(orders)]
    return sum(1 for s in seen if s >= 1)


def take_portions_atomic(portions, orders):
    """UPDATE ... WHERE portions_left >= 1: the row lock makes them take turns."""
    ok = 0
    for _ in range(orders):
        if portions >= 1:
            portions -= 1
            ok += 1
    return ok


def last_plate():
    assert take_portions_naive(1, 2) == 2          # two orders for one plate
    assert take_portions_atomic(1, 2) == 1         # exactly one 201, the other 422
    assert take_portions_atomic(5, 20) == 5        # the practice: 20 parallel orders for 5 portions
    graph('last-plate', 'The last plate: when Ada and Bayo both look and then take, both see 1 left and two orders are '
          'made for one plate; with one conditional UPDATE, Ada takes it, Bayo waits on the row lock, finds 0 left, '
          'updates nothing and gets 422', f"""
      subgraph cluster_bad {{ label="Look, then take (a race)"; fontname="{FONT}"; fontsize=13; color="#dc2626";
        a1 [label="Ada reads: 1 left"]; b1 [label="Bayo reads: 1 left"];
        a2 [label="Ada sets 0,\\nwrites her order"]; b2 [label="Bayo sets 0,\\nwrites his order"];
        bad [label="2 orders, 1 plate", fillcolor="{FILL['bad']}"];
        a1 -> a2 -> bad; b1 -> b2 -> bad; }}
      subgraph cluster_ok {{ label="One conditional UPDATE"; fontname="{FONT}"; fontsize=13; color="#059669";
        u1 [label="Ada: UPDATE ... WHERE portions_left >= 1\\n1 -> 0, row comes back", fillcolor="{FILL['ok']}"];
        u2 [label="Bayo: same UPDATE\\nwaits for Ada's row lock"];
        u3 [label="re-checks: 0 >= 1 is false\\nno row comes back"];
        r1 [label="Ada: 201", fillcolor="{FILL['ok']}"]; r2 [label="Bayo: 422\\nnot enough portions left", fillcolor="{FILL['bad']}"];
        u1 -> r1; u1 -> u2 [style=dashed, label="then"]; u2 -> u3 -> r2; }}""", rankdir='TB')


# ---------------------------------------------------------------- optional ORM lessons (014a-014e)

def orm_spectrum_ns():
    spectrum = ['pg', 'Kysely', 'Drizzle', 'Prisma']   # from "you write every query" to "a generated client writes it"
    assert spectrum == ['pg', 'Kysely', 'Drizzle', 'Prisma']
    graph('orm-spectrum', 'Four ways to reach Postgres from NestJS: pg, where you write every query and map every row; '
          'Kysely, a typed query builder where you still write the queries; Drizzle, a schema in TypeScript with an '
          'SQL-shaped builder; and Prisma, where a generated client writes the SQL from your schema', f"""
      pg [label="pg\\nyou write every query\\nand map every row", fillcolor="{FILL['client']}"];
      ky [label="Kysely\\ntyped query builder\\nyou still write the queries"];
      dz [label="Drizzle\\nschema in TypeScript\\nSQL-shaped query builder"];
      pr [label="Prisma\\nschema.prisma + generated client\\nthe client writes the SQL", fillcolor="{FILL['ok']}"];
      pg -> ky -> dz -> pr [label="more of the SQL is written for you, less of it you can see"];""")


def prisma_map_ns():
    graph('prisma-map', 'Prisma in NestJS: schema.prisma describes the same dishes and orders tables as migrations '
          '001 and 002, prisma generate builds a typed client, PrismaService (in the global PrismaModule) runs it on '
          'your pool, and a Prisma menu repository implements the same MENU_REPOSITORY token, so MenuService and '
          'MenuController never notice; one provider line in MenuModule is the whole swap', f"""
      sc [label="prisma/schema.prisma\\nmodels matching migrations 001/002", fillcolor="{FILL['client']}"];
      gen [label="prisma generate\\nbuilds the client in src/generated/prisma"];
      svc [label="PrismaService extends PrismaClient\\nPrismaModule is @Global(), pool from lesson 013"];
      repo [label="PrismaMenuRepository (@Injectable)\\nprovides MENU_REPOSITORY"];
      iface [label="MenuService unchanged\\ncontrollers never notice the swap", fillcolor="{FILL['ok']}"];
      old [label="PgMenuRepository\\nstays, kept for comparison", style="rounded,dashed,filled"];
      sc -> gen -> svc -> repo -> iface; old -> iface [style=dashed];""")


def prisma_orders_ns():
    orders = 50
    lazy_queries = 1 + orders                 # the orders, then one findUnique per order in a loop
    include_queries = 2                       # orders, then one batched IN query for their dishes
    assert (lazy_queries, include_queries) == (51, 2)
    assert take_portions_atomic(5, 20) == 5   # the guarded updateMany still gives exactly five orders
    graph('prisma-orders', 'Placing an order with Prisma in NestJS: one interactive transaction runs a guarded '
          'updateMany that only decrements portions_left when enough remain (a count of zero means too late), then '
          'creates the order; the $queryRaw version keeps the exact UPDATE ... RETURNING from lesson 014 as the '
          'escape hatch, and include loads 50 orders with their dishes in 2 queries, not 51', f"""
      tx [label="$transaction, interactive\\none transaction: everything or nothing", fillcolor="{FILL['client']}"];
      upd [label="dish.updateMany\\nwhere available and portionsLeft >= quantity\\ndecrement; count 0 = too late"];
      ord [label="order.create\\ncharged at the price read\\ninside the transaction", fillcolor="{FILL['ok']}"];
      raw [label="$queryRaw escape hatch\\nUPDATE ... RETURNING price_naira\\nthe exact statement from lesson 014", style="rounded,dashed,filled"];
      inc [label="include: {{ dish: true }}\\n{include_queries} queries, not {lazy_queries}", fillcolor="{FILL['cache']}"];
      tx -> upd -> ord; upd -> raw [style=dashed, label="when the price must come back\\nin the same statement"]; inc -> ord [style=dashed];""")


def drizzle_map_ns():
    graph('drizzle-map', 'Drizzle in NestJS: a schema in TypeScript describes the same tables as migrations 001 and '
          '002, drizzle-kit can generate the SQL for it to read before it runs, DrizzleService wraps drizzle(pool) '
          'from the lesson 013 pool, and a Drizzle menu repository implements the same MENU_REPOSITORY token, so one '
          'provider line in MenuModule is the whole swap', f"""
      sc [label="src/shared/database/schema.ts\\npgTable dishes and orders\\nthe same tables as 001/002", fillcolor="{FILL['client']}"];
      kit [label="drizzle-kit generate\\nprints SQL you can read\\nbefore anything runs it"];
      svc [label="DrizzleService\\ndrizzle(pool), logger on in development"];
      repo [label="DrizzleMenuRepository (@Injectable)\\nprovides MENU_REPOSITORY"];
      iface [label="MenuService unchanged\\ncontrollers never notice the swap", fillcolor="{FILL['ok']}"];
      sc -> kit [label="optional"]; kit -> repo [style=dashed];
      sc -> svc -> repo -> iface;""")


def drizzle_orders_ns():
    assert take_portions_atomic(1, 2) == 1    # one plate, two orders: exactly one succeeds
    assert take_portions_atomic(5, 20) == 5   # the practice race still gives exactly five orders
    graph('drizzle-orders', 'Placing an order with Drizzle in NestJS: one transaction runs a guarded '
          'UPDATE ... RETURNING that takes the portions and hands back the price in the same statement, then inserts '
          'the order; no row back means too late, and the transaction rolls back', f"""
      tx [label="db.transaction\\none transaction: everything or nothing", fillcolor="{FILL['client']}"];
      upd [label="update dishes set portions_left = portions_left - ?\\nwhere available and portions_left >= ?\\nreturning price_naira"];
      ord [label="insert the order\\ncharged at the returned price", fillcolor="{FILL['ok']}"];
      non [label="no row back\\ntoo late: return null,\\nthe transaction rolls back"];
      tx -> upd -> ord; upd -> non [style=dashed, label="0 rows"];""")


if __name__ == '__main__':
    migrations()
    pool()
    injection()
    last_plate()
    orm_spectrum_ns()
    prisma_map_ns()
    prisma_orders_ns()
    drizzle_map_ns()
    drizzle_orders_ns()
