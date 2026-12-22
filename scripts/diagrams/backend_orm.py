"""Draw the pictures for "Do You Need an ORM?" in 12 backend frameworks.

    python3 scripts/diagrams/backend_orm.py      # run from the vault root

Output: backend/images/orm-<framework>-*.svg, one or two per lesson, for gin, chi, actix-web, node,
crow, boost-beast, drogon, c-sockets, civetweb, libmicrohttpd, kore and ulfius. Every number a
picture or a worked example uses is worked out here by a small Python model and asserted before
anything is drawn: the arithmetic of the lessons, not the behaviour of any library or database.
The quiz and practice answers are asserted in quiz_answers().
"""
import math
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from svgkit import FONT, INK, save_dot  # noqa: E402
from backend_networking import FILL  # noqa: E402

OUT = os.path.join('backend', 'images')
OK, BAD, DB, WARN, IDLE = FILL['ok'], FILL['bad'], FILL['lb'], FILL['cache'], FILL['client']


def graph(name, title, body, rankdir='TB', extra=''):
    assert not set('[]()') & set(title), title
    if not title.endswith('.'):
        title += '.'
    if rankdir == 'LR':  # lift edge labels off the line
        body = re.sub(r'(-> \w+ \[label="[^"]+)"', r'\1\\n "', body)
    src = (f'digraph {{ bgcolor="white"; pad=0.25; rankdir={rankdir}; nodesep=0.35; ranksep=0.45; {extra}\n'
           f'node [fontname="{FONT}", fontsize=13, shape=box, style="rounded,filled", fillcolor="{FILL["svc"]}", '
           f'color="{INK}", penwidth=1.3, margin="0.15,0.07"];\n'
           f'edge [fontname="{FONT}", fontsize=11, color="{INK}", fontcolor="#374151", arrowsize=0.8];\n'
           f'{body}\n}}')
    save_dot(src, 'orm-' + name + '.svg', title, OUT)


def ladder(name, title, steps, links):
    """Choices from most SQL written by hand (top) to least; steps are (label, fill)."""
    body = ''.join(f'n{i} [label="{label}", fillcolor="{fill}"];' for i, (label, fill) in enumerate(steps))
    body += ''.join(f'n{i} -> n{i + 1} [label="  {text}"];' for i, text in enumerate(links))
    graph(name, title, body)


# ---------------------------------------------------------------- the models

def guarded(left, orders):
    """Run orders through the guarded update: rows changed for each, and what is left."""
    rows = []
    for want in orders:
        hit = left >= want
        rows.append(int(hit))
        left -= want if hit else 0
    return rows, left


def read_check_save(left, orders):
    """Everyone reads the same number first, then saves: plates promised, and the last save."""
    winners = [w for w in orders if left >= w]
    return sum(winners), left - winners[-1]


def per_second(lanes, ms):
    return lanes * 1000 // ms


def last_answer(requests, lanes, ms):
    return math.ceil(requests / lanes) * ms


def lesson_numbers():
    assert read_check_save(3, [2, 2]) == (4, 1) and guarded(3, [2, 2]) == ([1, 0], 1)          # gin
    assert [q * 3 for q in (1 + 24, 2, 1)] == [75, 6, 3]                                        # chi
    assert per_second(2, 40) == 50 and per_second(10, 40) == 250                                # actix-web
    assert (3 * 1800, 3 * 1500, 3 * 1800 - 3 * 1500) == (5400, 4500, 900)                       # node
    assert 7 - 5 == 2                                                                           # crow
    assert last_answer(25, 1, 40) == 1000 and last_answer(25, 5, 40) == 200                     # boost-beast
    assert 4 + 1 == 5 and 6 - 5 == 1                                                            # drogon
    assert (5 + 6 + 4) * 2 == 30                                                                # c-sockets
    assert (100 - 3) // 10 == 9 and 97 - 9 * 10 == 7                                            # civetweb
    assert 7 * 12 == 84 and 20 + 7 * 2 == 34 and 84 - 34 == 50 and 12 * 2 == 20 + 2 * 2         # libmicrohttpd
    assert guarded(4, [3, 2]) == ([1, 0], 1) and 3 * 700 == 2100                                # kore
    assert guarded(2, [2, 1]) == ([1, 0], 0) and (2 + 1) - 2 == 1                               # ulfius


def quiz_answers():
    assert read_check_save(6, [5, 5])[0] == 10 and guarded(6, [5, 5]) == ([1, 0], 1)            # gin
    assert read_check_save(5, [3, 3])[0] == 6 and guarded(5, [3, 3]) == ([1, 0], 2)
    assert 1 + 40 == 41 and 41 * 4 - 2 * 4 == 156 and 1 + 2 * 24 == 49                          # chi
    assert per_second(4, 50) == 80 and per_second(6, 50) == 120                                 # actix-web
    assert per_second(8, 20) == 400 and per_second(12, 20) == 600
    assert 4 * 2200 - 4 * 2000 == 800                                                           # node
    assert 11 - 8 == 3                                                                          # crow
    assert last_answer(30, 1, 30) == 900 and last_answer(30, 6, 30) == 150                      # boost-beast
    assert last_answer(40, 1, 25) == 1000 and last_answer(40, 8, 25) == 125
    assert guarded(3, [4])[0] == [0] and 10 - (2 + 1) == 7                                      # drogon
    assert (7 + 11) * 2 == 36                                                                   # c-sockets
    assert 97 // 20 == 4 and 97 // 6 == 16                                                      # civetweb
    assert 8 * 13 - (25 + 8 * 3) == 55                                                          # libmicrohttpd
    assert guarded(9, [5, 6, 2]) == ([1, 0, 1], 2) and guarded(7, [4, 4, 3]) == ([1, 0, 1], 0)  # kore
    assert guarded(6, [4, 3, 2]) == ([1, 0, 1], 0) and (4 + 3 + 2) - 6 == 3                     # ulfius


# ---------------------------------------------------------------- Go

def go():
    ladder('gin-choices', 'Three ways to reach Postgres from Gin: pgx, sqlc and GORM, from most SQL written by hand to least',
           [('pgx: Mama Put today\\nyou write the SQL\\nyou scan each column', OK),
            ('sqlc\\nyou write the SQL\\nit writes the Go', FILL['svc']),
            ('GORM\\nyou write Go\\nit writes the SQL', FILL['svc'])],
           ['no more Scan lines', 'less SQL, less of it seen'])
    graph('gin-race', 'Two requests for 2 plates each from a pot of 3: read, check, save promises 4, the guarded update promises 2', f'''
      b0 [label="3 left", fillcolor="{DB}"]; b1 [label="Ada: 3 ≥ 2\\ntakes 2, 1 left"];
      b2 [label="Bayo: 1 ≥ 2 is false\\nno row changes"]; b3 [label="2 plates promised\\n1 really left", fillcolor="{OK}"];
      a0 [label="3 left", fillcolor="{DB}"]; a1 [label="Ada reads 3\\nBayo reads 3"];
      a2 [label="both check 3 ≥ 2\\nboth pass"]; a3 [label="both save 1\\n4 plates promised", fillcolor="{BAD}"];
      b0 -> b1 -> b2 -> b3; a0 -> a1 -> a2 -> a3;''', rankdir='LR')
    ladder('chi-choices', 'Three ways to reach Postgres from Chi, and where you look when a page is slow',
           [('pgx: Mama Put today\\nSQL in your Go file\\nCollectRows fills structs', OK),
            ('sqlc\\nSQL in its own file\\nchecked Go functions', FILL['svc']),
            ('GORM\\nstruct calls\\nSQL seen in a log', FILL['svc'])],
           ['SQL checked before the build', 'SQL written for you'])
    graph('chi-counts', 'Queries sent to list 24 orders with their dish names: 25 in a loop, 2 with Preload, 1 with a join', f'''
      page [label="kitchen page\\n24 orders", fillcolor="{IDLE}"];
      loop [label="a query in the loop\\n1 + 24 = 25 queries\\n75 ms waiting", fillcolor="{BAD}"];
      pre [label="Preload\\n2 queries\\n6 ms waiting", fillcolor="{OK}"];
      join [label="a join\\n1 query\\n3 ms waiting", fillcolor="{OK}"];
      page -> loop; page -> pre; page -> join;''')


# ---------------------------------------------------------------- Rust and Node

def rust_and_node():
    ladder('actix-choices', 'Three ways to reach Postgres from Actix Web: sqlx, Diesel and SeaORM, with what checks each',
           [('sqlx: Mama Put today\\nyou write the SQL\\nchecked by a real database', OK),
            ('Diesel\\nyou write Rust shaped like SQL\\nchecked by schema.rs', FILL['svc']),
            ('SeaORM\\nyou call methods on an entity\\nit writes the SQL', FILL['svc'])],
           ['SQL becomes Rust', 'less SQL, less of it seen'])
    graph('actix-block', 'Two Actix workers and a 40 millisecond query: 50 orders a second when blocked, 250 when the wait moves', f'''
      q [label="orders, 40 ms\\nper query", fillcolor="{IDLE}"];
      w [label="2 workers\\nwait themselves", fillcolor="{BAD}"]; r1 [label="at most\\n2 × 25 = 50 a second"];
      b [label="2 workers stay free\\nweb::block or async waits", fillcolor="{OK}"]; r2 [label="10 connections\\n10 × 25 = 250 a second"];
      q -> w [label="blocking"]; w -> r1; q -> b [label="not blocking"]; b -> r2;''', rankdir='LR')
    ladder('node-choices', 'Three ways to reach Postgres from Node: pg, Drizzle and Prisma, from most SQL written by hand to least',
           [('pg: Mama Put today\\nyou write the SQL\\nyou get plain rows', OK),
            ('Drizzle\\nyou write JavaScript\\nshaped like SQL', FILL['svc']),
            ('Prisma\\nyou call a generated client\\nit writes the SQL', FILL['svc'])],
           ['columns have names in code', 'less SQL, less of it seen'])
    graph('node-gap', 'Taking plates and reading the price in two queries: the price changes in between and the bill is 900 too much', f'''
      a [label="query 1: take 3 plates\\nprice is ₦1,500"]; b [label="Mama changes\\nthe price to ₦1,800", fillcolor="{WARN}"];
      c [label="query 2: read the price\\n₦1,800"]; d [label="charged ₦5,400\\nagreed ₦4,500\\n₦900 too much", fillcolor="{BAD}"];
      a -> b -> c -> d;''', rankdir='LR')


# ---------------------------------------------------------------- C++

def cpp():
    ladder('crow-choices', 'Three ways to reach Postgres from Crow: libpqxx, sqlpp23 and ODB, from most SQL written by hand to least',
           [('libpqxx: Mama Put today\\nyou write the SQL\\nyou read typed values', OK),
            ('sqlpp23\\nyou write C++ expressions\\nthe compiler checks them', FILL['svc']),
            ('ODB\\nyou mark up a class\\nit writes the SQL', FILL['svc'])],
           ['a generation step', "ODB's own compiler"])
    graph('crow-rename', 'A renamed column used by 7 queries: who finds the broken ones with libpqxx and with sqlpp23', f'''
      r [label="column renamed\\n7 queries use it", fillcolor="{IDLE}"];
      p1 [label="libpqxx\\nbuild finds 0"]; p2 [label="tests find 5"]; p3 [label="customers find 2", fillcolor="{BAD}"];
      s1 [label="sqlpp23\\nregenerate the header"]; s2 [label="build finds 7", fillcolor="{OK}"];
      r -> p1 -> p2 -> p3; r -> s1 -> s2;''', rankdir='LR')
    graph('beast-choices', 'Database choices for Boost.Beast: three libraries that block their thread, and one that waits on the loop', f'''
      h [label="Beast handler\\non the event loop", fillcolor="{IDLE}"];
      t [label="database threads", fillcolor="{WARN}"]; l [label="stays on the loop", fillcolor="{WARN}"];
      p [label="libpqxx: Mama Put\\nyou write the SQL", fillcolor="{OK}"]; s [label="sqlpp23\\nchecked C++"]; o [label="ODB\\nit writes the SQL"];
      a [label="libpq, async calls\\nyou write the SQL\\nand the waiting"];
      h -> t [label="  these block"]; h -> l [label="  this doesn't"];
      t -> p; t -> s; t -> o; l -> a;''')
    graph('beast-wait', '25 orders with 40 millisecond queries: the last waits 1000 on a blocked loop, 200 with 5 database threads', f'''
      o [label="25 orders\\n40 ms each", fillcolor="{IDLE}"];
      b1 [label="run on the loop\\none after another"]; b2 [label="last answer: 1000 ms\\n/health waits too", fillcolor="{BAD}"];
      t1 [label="5 database threads\\n5 rounds of 5"]; t2 [label="last answer: 200 ms\\n/health answers at once", fillcolor="{OK}"];
      o -> b1 -> b2; o -> t1 -> t2;''', rankdir='LR')
    graph('drogon-doors', 'Two ways to reach Postgres in Drogon through one set of connections: DbClient and CoroMapper', f'''
      c [label="controller", fillcolor="{IDLE}"]; s [label="your store class"];
      d [label="DbClient\\nyou write the SQL\\nyou get rows", fillcolor="{OK}"]; m [label="CoroMapper\\nyou call methods on models\\nit writes the SQL", fillcolor="{OK}"];
      p [label="the same connections"]; g [label="Postgres", fillcolor="{DB}"];
      c -> s; s -> d [label="  special"]; s -> m [label="  plain"]; d -> p; m -> p; p -> g;''')
    graph('drogon-sort', 'Six operations sorted: 5 go through the mapper, and placing an order goes through SQL', f'''
      q [label="6 operations:\\nis a model or a\\ncount enough?", fillcolor="{IDLE}"];
      y [label="mapper: 5\\nlist, get, add, delete,\\nmark ready", fillcolor="{OK}"];
      n [label="SQL: 1\\nplace an order\\nneeds the price back", fillcolor="{WARN}"];
      q -> y [label="yes"]; q -> n [label="no"];''', rankdir='LR')


# ---------------------------------------------------------------- C

def c_frameworks():
    graph('csockets-value', 'One value on its way from Postgres to a struct field, with every step after the first written by you', f'''
      a [label="Postgres\\ninteger 1500", fillcolor="{DB}"]; b [label="PGresult\\ntext \\"1500\\""]; c [label="PQgetvalue\\nchar *"];
      d [label="strtol\\nint 1500"]; e [label="dish.price_naira", fillcolor="{OK}"];
      a -> b [label="libpq"]; b -> c [label="you"]; c -> d [label="you"]; d -> e [label="you"];''', rankdir='LR')
    graph('civetweb-choices', 'Two ways to reach Postgres from civetweb, both with SQL you write, and no mainstream ORM beside them', f'''
      h [label="civetweb handler", fillcolor="{IDLE}"];
      l [label="libpq: Mama Put today\\nyou write the SQL\\nvalues travel as text", fillcolor="{OK}"];
      e [label="ecpg\\nyou write the SQL\\nvalues land in C variables"];
      o [label="an ORM\\nno mainstream one in C", style="rounded,dashed", fillcolor="white"];
      g [label="Postgres", fillcolor="{DB}"];
      h -> l; h -> e; h -> o [style=dashed]; l -> g; e -> g;''')
    graph('civetweb-connections', 'Each server opens 10 connections: 9 servers fit in the 97 available, a tenth would need 100', f'''
      s [label="1 server\\n10 workers\\n10 connections"]; n [label="9 servers\\n90 connections", fillcolor="{OK}"];
      t [label="10 servers\\n100 connections", fillcolor="{BAD}"]; p [label="Postgres\\n97 available", fillcolor="{DB}"];
      s -> n; s -> t; n -> p [label="fits, 7 spare"]; t -> p [label="3 refused"];''', rankdir='LR')
    graph('lmhd-helper', 'A libmicrohttpd handler calls your own helper, which calls libpq, which reaches Postgres', f'''
      h [label="libmicrohttpd\\nhandler", fillcolor="{IDLE}"]; o [label="db_one_int\\nyour helper", fillcolor="{OK}"];
      l [label="libpq\\nPQexecParams"]; p [label="Postgres", fillcolor="{DB}"];
      h -> o [label="your SQL"]; o -> l [label="same SQL"]; l -> p [label="same SQL"];''', rankdir='LR')
    graph('lmhd-lines', 'Checking code for 7 queries: 84 lines without a helper and 34 with one', f'''
      q [label="7 queries", fillcolor="{IDLE}"]; a [label="no helper\\n7 × 12 lines"]; b [label="helper\\n20 + 7 × 2 lines"];
      x [label="84 lines", fillcolor="{BAD}"]; y [label="34 lines\\n50 saved", fillcolor="{OK}"];
      q -> a -> x; q -> b -> y;''', rankdir='LR')
    graph('kore-layers', "Kore's pgsql layer between your handler and libpq, with the jobs it does and the jobs left to you", f'''
      h [label="your handler\\nthe SQL, each conversion", fillcolor="{WARN}"];
      k [label="kore_pgsql\\nconnections, waiting, errors", fillcolor="{OK}"];
      l [label="libpq"]; p [label="Postgres", fillcolor="{DB}"];
      h -> k -> l -> p;''')
    graph('kore-trace', 'Two orders against 4 portions: 3 passes the guard and leaves 1, then 2 fails it and still leaves 1', f'''
      s [label="4 left", fillcolor="{DB}"]; a [label="Chidi wants 3\\n4 ≥ 3 is true\\n1 row", fillcolor="{OK}"]; m [label="1 left", fillcolor="{DB}"];
      b [label="Halima wants 2\\n1 ≥ 2 is false\\n0 rows", fillcolor="{BAD}"]; e [label="1 left", fillcolor="{DB}"];
      s -> a -> m -> b -> e;''', rankdir='LR')
    graph('ulfius-choices', 'Two ways to reach Postgres from Ulfius: Hoel, which writes simple SQL from JSON, and libpq', f'''
      c [label="Ulfius callback", fillcolor="{IDLE}"];
      j [label="Hoel, JSON form\\nit writes simple SQL\\nrows come back as JSON", fillcolor="{OK}"];
      r [label="Hoel, h_execute_query\\nyou write the SQL\\nit reads the types", fillcolor="{OK}"];
      l [label="libpq\\nyou write the SQL\\nyou convert each value"]; p [label="Postgres", fillcolor="{DB}"];
      c -> j; c -> r; c -> l; j -> p; r -> p; l -> p;''')
    graph('ulfius-ok', 'Two orders against 2 plates: h_update says H_OK to both, while RETURNING gives 1 row and then 0', f'''
      f [label="2 left\\nFunke wants 2", fillcolor="{IDLE}"]; e [label="0 left\\nEmeka wants 1", fillcolor="{IDLE}"];
      f1 [label="h_update: H_OK"]; e1 [label="h_update: H_OK\\nnothing changed", fillcolor="{BAD}"];
      f2 [label="RETURNING: 1 row"]; e2 [label="RETURNING: 0 rows\\nso answer 422", fillcolor="{OK}"];
      f -> f1; f -> f2; e -> e1; e -> e2; f1 -> e [style=invis]; f2 -> e [style=invis];''', rankdir='LR')


if __name__ == '__main__':
    lesson_numbers()
    quiz_answers()
    go()
    rust_and_node()
    cpp()
    c_frameworks()
    print('backend_orm: all asserts passed')
