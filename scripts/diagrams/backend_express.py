"""Draw the pictures for the Express subject (backend/frameworks/express) as small SVG files.

    python3 scripts/diagrams/backend_express.py      # run from the vault root

Output: backend/images/ex-*.svg. Where a picture makes a claim the lesson also makes (which route wins,
which status an error kind gets), the claim is worked out here by a tiny model of Express and asserted
before anything is drawn, so a picture can't disagree with its lesson.
"""
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from svgkit import INK, FONT, save_dot, flowchart  # noqa: E402
from backend_networking import FILL  # noqa: E402

OUT = os.path.join('backend', 'images')
ORANGE_EDGE = '#d97706'


def graph(name, title, body, rankdir='LR', extra=''):
    src = (f'digraph {{ bgcolor="white"; pad=0.25; rankdir={rankdir}; nodesep=0.35; ranksep=0.45; {extra}\n'
           f'node [fontname="{FONT}", fontsize=13, shape=box, style="rounded,filled", fillcolor="{FILL["svc"]}", '
           f'color="{INK}", penwidth=1.3, margin="0.15,0.07"];\n'
           f'edge [fontname="{FONT}", fontsize=11, color="{INK}", fontcolor="#374151", arrowsize=0.8];\n'
           f'{body}\n}}')
    save_dot(src, 'ex-' + name + '.svg', title, OUT)


# ---------------------------------------------------------------- a tiny model of Express routing

def route_regex(path):
    """'/menu/:id' -> a regex. ':name' matches one path segment, as in Express."""
    return re.compile('^' + re.sub(r':(\w+)', r'(?P<\1>[^/]+)', path) + '/?$')


def first_match(routes, method, path):
    """Express walks routes in the order they were added; the first that matches answers."""
    for i, (m, p) in enumerate(routes):
        if m == method and route_regex(p).match(path):
            return i, route_regex(p).match(path).groupdict()
    return None, {}


# ---------------------------------------------------------------- 00 set-up

def setup():
    flowchart([('Node.js 24 LTS or newer (nodejs.org, a version manager, or your package manager)', 'fixed'),
               ('VS Code, and curl in a terminal', 'fixed'),
               ('mama-put-api/: npm init, express, TypeScript and the @types packages', 'data'),
               ('package.json scripts + tsconfig.json', 'data'),
               ('check: GET / answers Mama Put is open!', 'prog'),
               ('Docker (or Podman), and the PostgreSQL 17 image (needed from lesson 08)', 'fixed'),
               ('check: docker run hello-world, then psql --version', 'prog')],
              'ex-setup.svg',
              'Setting up for Express: Node, an editor and curl, the project folder, a check that it answers, '
              'then Docker and PostgreSQL with a check of their own', OUT)


# ---------------------------------------------------------------- 01 first app

def request_path():
    routes = [('GET', '/'), ('GET', '/menu')]
    i, _ = first_match(routes, 'GET', '/menu')
    assert i == 1                                   # lesson 01: GET / is skipped, GET /menu answers
    assert first_match(routes, 'GET', '/suya')[0] is None   # no route: Express's own 404
    graph('request-path', 'One request, GET /menu, from curl to the answer in seven steps', f'''
      curl [label="1. curl\\nGET /menu", fillcolor="{FILL['client']}"];
      node_http [label="2. Node http server\\n(made by app.listen)", fillcolor="{FILL['lb']}"];
      objs [label="3. Express builds\\nreq and res"];
      r1 [label="4. GET /\\nno match", fillcolor="{FILL['client']}", fontcolor="#6b7280"];
      r2 [label="4. GET /menu\\nmatch", fillcolor="{FILL['ok']}"];
      h [label="5-6. your handler\\nres.json([...])\\n200, application/json"];
      back [label="7. the JSON menu\\nback to curl", fillcolor="{FILL['client']}"];
      curl -> node_http -> objs -> r1;
      r1 -> r2 [label="next in order"];
      r2 -> h -> back;''')


# ---------------------------------------------------------------- 02 routing

def route_order():
    wrong = [('GET', '/menu/:id'), ('GET', '/menu/specials')]
    right = [('GET', '/menu/specials'), ('GET', '/menu/:id')]
    i, params = first_match(wrong, 'GET', '/menu/specials')
    assert i == 0 and params == {'id': 'specials'}  # the slot swallows "specials" -> 404 Dish not found
    i, _ = first_match(right, 'GET', '/menu/specials')
    assert i == 0
    i, params = first_match(right, 'GET', '/menu/2')
    assert i == 1 and params == {'id': '2'}
    graph('route-order', 'Route order: with /menu/:id first, GET /menu/specials runs the one-dish handler with '
          'id "specials" and gets 404; with the fixed path first, specials answers and /menu/2 still reaches :id', f'''
      subgraph cluster_w {{ label="Wrong order"; fontname="{FONT}"; fontsize=13; color="#dc2626";
        wreq [label="GET /menu/specials", fillcolor="{FILL['client']}"];
        w1 [label="1. GET /menu/:id\\nid = \\"specials\\"", fillcolor="{FILL['bad']}"];
        w2 [label="2. GET /menu/specials\\nnever reached", fillcolor="{FILL['client']}", fontcolor="#6b7280"];
        wout [label="404 Dish not found", fillcolor="{FILL['bad']}"];
        wreq -> w1 -> wout; w1 -> w2 [style=dashed, color="#9ca3af"]; }}
      subgraph cluster_r {{ label="Right order"; fontname="{FONT}"; fontsize=13; color="#059669";
        rreq [label="GET /menu/specials", fillcolor="{FILL['client']}"];
        r1 [label="1. GET /menu/specials", fillcolor="{FILL['ok']}"];
        r2 [label="2. GET /menu/:id\\n(still gets /menu/2)"];
        rout [label="200 the specials", fillcolor="{FILL['ok']}"];
        rreq -> r1 -> rout; r1 -> r2 [style=dashed, color="#9ca3af"]; }}''', rankdir='TB')


def menu_resource():
    table = [('GET', '/menu', 200), ('GET', '/menu/:id', 200), ('POST', '/menu', 201),
             ('PATCH', '/menu/:id', 200), ('DELETE', '/menu/:id', 204)]
    assert [s for _, _, s in table] == [200, 200, 201, 200, 204]
    graph('menu-resource', 'The menu as a resource: /menu is the collection (GET lists, POST adds, 201), '
          '/menu/:id is one dish (GET 200, PATCH 200, DELETE 204)', f'''
      col [label="/menu\\nthe collection", fillcolor="{FILL['db']}"];
      one [label="/menu/:id\\none dish", fillcolor="{FILL['db']}"];
      g1 [label="GET: list dishes\\n200 OK"]; p1 [label="POST: add a dish\\n201 Created + Location"];
      g2 [label="GET: one dish\\n200 OK"]; pa [label="PATCH: change some fields\\n200 OK"];
      d [label="DELETE: remove it\\n204 No Content"];
      col -> g1; col -> p1; one -> g2; one -> pa; one -> d;''', rankdir='LR')


# ---------------------------------------------------------------- 03 middleware

def middleware_chain():
    graph('middleware-chain', 'The middleware chain for PATCH /menu/2: logRequests, express.json, the menu router, '
          'kitchenOnly, loadDish, then the handler; each step passes on with next() or answers and stops; '
          'the logger prints on the way out', f'''
      req [label="PATCH /menu/2", fillcolor="{FILL['client']}"];
      log [label="logRequests\\nnotes the time"];
      json [label="express.json()\\nreads the body"];
      router [label="menuRouter\\n(path starts /menu)", fillcolor="{FILL['lb']}"];
      kitchen [label="kitchenOnly\\nchecks the staff key"];
      load [label="loadDish\\nres.locals.dish"];
      h [label="handler\\nchanges the dish", fillcolor="{FILL['ok']}"];
      e401 [label="401 Kitchen staff only", fillcolor="{FILL['bad']}"];
      e404 [label="404 Dish not found", fillcolor="{FILL['bad']}"];
      out [label="on finish: logger prints\\nPATCH /menu/2 -> 200 (1 ms)", fillcolor="{FILL['cache']}"];
      req -> log -> json -> router -> kitchen -> load -> h [label="next()"];
      kitchen -> e401 [label="answers, stops", color="#dc2626", fontcolor="#dc2626"];
      load -> e404 [label="answers, stops", color="#dc2626", fontcolor="#dc2626"];
      h -> out [style=dashed, color="{ORANGE_EDGE}", label="on the way out"];''', rankdir='TB')


# ---------------------------------------------------------------- 04 structuring

def layers():
    graph('layers', 'Three layers, each calling only the one below: menu.routes.ts talks HTTP (the waiter), '
          'menu.service.ts holds the rules (the cook), menu.repository.ts keeps the data (the storekeeper)', f'''
      app [label="app.ts\\nmiddleware and routers in order", fillcolor="{FILL['lb']}"];
      routes [label="menu.routes.ts (the waiter)\\nreads req, picks the status, sends res"];
      service [label="menu.service.ts (the cook)\\nbusiness rules, no req or res"];
      repo [label="menu.repository.ts (the storekeeper)\\nsaves and fetches"];
      data [label="an array today\\nPostgreSQL in lesson 08", fillcolor="{FILL['db']}"];
      app -> routes -> service -> repo -> data;''', rankdir='TB')


# ---------------------------------------------------------------- 05 wiring

def wiring():
    graph('wiring', 'The composition root: buildDeps in server.ts builds the repositories, hands them to the services, '
          'and hands the services to createApp; a test hands the orders service a fake menu instead', f'''
      subgraph cluster_root {{ label="server.ts: buildDeps()"; fontname="{FONT}"; fontsize=13; color="#2563eb";
        mr [label="createInMemoryMenuRepository(seed)", fillcolor="{FILL['db']}"];
        orr [label="createInMemoryOrdersRepository()", fillcolor="{FILL['db']}"];
        ms [label="createMenuService({{ menuRepository }})"];
        os [label="createOrdersService({{ ordersRepository, menuService }})"];
        mr -> ms; orr -> os; ms -> os; }}
      app [label="createApp(deps)\\nrouters receive their services", fillcolor="{FILL['lb']}"];
      ms -> app; os -> app;
      fake [label="test: a fake menu\\n{{ get: async () => finished dish }}", fillcolor="{FILL['cache']}"];
      os2 [label="createOrdersService(...)\\nin orders.service.test.ts"];
      fake -> os2 [label="handed in", color="{ORANGE_EDGE}", fontcolor="{ORANGE_EDGE}"];''', rankdir='TB')


# ---------------------------------------------------------------- 06 validation

STATUS_FOR = {'malformed input': 400, 'missing thing': 404, 'business rule broken': 422, 'created': 201}


def validation_door():
    graph('validation-door', 'Validation at the door: the request body arrives as unknown, validate() either '
          'throws a ValidationError (400, every issue listed) or returns a typed NewDish that the service and '
          'repository can trust', f'''
      req [label="req.body\\n(unknown)", fillcolor="{FILL['client']}"];
      v [label="validate(NewDishSchema, req.body, \\"body\\")", fillcolor="{FILL['cache']}"];
      bad [label="ValidationError\\n400 with every issue", fillcolor="{FILL['bad']}"];
      svc [label="menuService.add(input)\\ninput: NewDish"];
      repo [label="menuRepository.create(...)", fillcolor="{FILL['db']}"];
      req -> v; v -> bad [label="fails", color="#dc2626", fontcolor="#dc2626"];
      v -> svc [label="clean, trimmed, typed"]; svc -> repo;''', rankdir='LR')


def status_choice():
    assert STATUS_FOR == {'malformed input': 400, 'missing thing': 404, 'business rule broken': 422, 'created': 201}
    graph('status-choice', 'Choosing the status for POST /orders in the order the code checks: malformed input is 400 '
          'at the door; then in the service more than 20 plates is 422, a dish that does not exist is 404, a finished '
          'dish is 422; otherwise 201', f'''
      req [label="POST /orders", fillcolor="{FILL['client']}"];
      q1 [label="Is the input well formed?\\n(schema, at the door)", shape=diamond, style=filled, fillcolor="#fff7ed"];
      q2 [label="20 plates or fewer?\\n(service rule)", shape=diamond, style=filled, fillcolor="#fff7ed"];
      q3 [label="Does the dish exist?\\n(service)", shape=diamond, style=filled, fillcolor="#fff7ed"];
      q4 [label="Is the dish available?\\n(service rule)", shape=diamond, style=filled, fillcolor="#fff7ed"];
      s400 [label="{STATUS_FOR['malformed input']} Bad Request\\nquantity: \\"two\\"", fillcolor="{FILL['bad']}"];
      s422a [label="{STATUS_FOR['business rule broken']} too-many-plates\\n25 plates", fillcolor="{FILL['bad']}"];
      s404 [label="{STATUS_FOR['missing thing']} Not Found\\ndish 999", fillcolor="{FILL['bad']}"];
      s422b [label="{STATUS_FOR['business rule broken']} dish-unavailable\\nthe pot is finished", fillcolor="{FILL['bad']}"];
      s201 [label="{STATUS_FOR['created']} Created", fillcolor="{FILL['ok']}"];
      req -> q1; q1 -> s400 [label="no"]; q1 -> q2 [label="yes"];
      q2 -> s422a [label="no"]; q2 -> q3 [label="yes"];
      q3 -> s404 [label="no"]; q3 -> q4 [label="yes"];
      q4 -> s422b [label="no"]; q4 -> s201 [label="yes"];''', rankdir='TB')


# ---------------------------------------------------------------- 07 errors

STATUS = {'invalid': 400, 'unauthenticated': 401, 'forbidden': 403, 'not_found': 404, 'conflict': 409,
          'rule_broken': 422}


def error_kinds():
    assert len(STATUS) == 6 and STATUS['rule_broken'] == 422 and STATUS['conflict'] == 409
    rows = ''.join(f'k{i} [label="{k}", fillcolor="{FILL["svc"]}"]; s{i} [label="{v}", fillcolor="{FILL["lb"]}", width=0.8];'
                   f' k{i} -> s{i};\n' for i, (k, v) in enumerate(STATUS.items()))
    graph('error-kinds', 'Services throw error kinds in business words; only the error handler turns each kind into a '
          'status: invalid 400, unauthenticated 401, forbidden 403, not_found 404, conflict 409, rule_broken 422',
          f'''svc [label="service throws\\nruleBroken(\\"dish-unavailable\\", ...)", fillcolor="{FILL['cache']}"];
      h [label="error handler\\nSTATUS[err.kind]", fillcolor="{FILL['lb']}"];
      svc -> h;
      {''.join(f'h -> k{i};' for i in range(len(STATUS)))}
      {rows}''', rankdir='LR')


def error_doors():
    graph('error-doors', 'The error handler has three doors in order: an AppError becomes a problem with its status, '
          'a body parser error becomes 400 malformed-json or 413 body-too-large, and anything else is logged in full '
          'and answered 500 with only the request ID', f'''
      err [label="anything thrown\\nor passed to next(err)", fillcolor="{FILL['client']}"];
      d0 [label="headers already sent?", shape=diamond, style=filled, fillcolor="#fff7ed"];
      d1 [label="err instanceof AppError?", shape=diamond, style=filled, fillcolor="#fff7ed"];
      d2 [label="body parser error?", shape=diamond, style=filled, fillcolor="#fff7ed"];
      x [label="next(err): Express\\ncloses the connection", fillcolor="{FILL['client']}"];
      a [label="door 1: problem\\nSTATUS[kind], code, detail", fillcolor="{FILL['ok']}"];
      b [label="door 2: 400 malformed-json\\nor 413 body-too-large", fillcolor="{FILL['cache']}"];
      c [label="door 3: log everything\\n500 + requestId only", fillcolor="{FILL['bad']}"];
      err -> d0; d0 -> x [label="yes"]; d0 -> d1 [label="no"];
      d1 -> a [label="yes"]; d1 -> d2 [label="no"];
      d2 -> b [label="yes"]; d2 -> c [label="no"];''', rankdir='TB')


def envelope():
    graph('envelope', 'One shape for every answer: success is { data, meta } and every error is a problem details '
          'object with type, title, status, detail, code and requestId', f'''
      ok [label="success\\n{{ \\"data\\": ..., \\"meta\\": {{ \\"count\\": 2 }} }}", fillcolor="{FILL['ok']}"];
      prob [label="error (application/problem+json)\\ntype, title, status, detail,\\ncode, requestId (+ errors for 400)", fillcolor="{FILL['bad']}"];
      client [label="the phone app\\nchecks the status, then\\nreads data or problem.code", fillcolor="{FILL['client']}"];
      ok -> client; prob -> client;''', rankdir='LR')


# ---------------------------------------------------------------- 08 data with PostgreSQL

def migrations():
    files = ['001_create_dishes.sql', '002_create_orders.sql', '003_add_dish_description.sql']
    applied = {'001_create_dishes.sql', '002_create_orders.sql'}
    to_run = [f for f in sorted(files) if f not in applied]
    assert to_run == ['003_add_dish_description.sql']          # the runner applies only the new one
    assert [f for f in sorted(files) if f not in applied | set(to_run)] == []   # a second run does nothing
    graph('migrations', 'The migration runner: it lists migrations/ in order, skips the files recorded in the '
          'schema_migrations table (001 and 002), runs only 003 inside a transaction and records it, so a second run '
          'does nothing', f"""
      folder [label="migrations/\\n001_create_dishes.sql\\n002_create_orders.sql\\n003_add_dish_description.sql", fillcolor="{FILL['client']}"];
      table [label="schema_migrations\\n001, 002 already applied", fillcolor="{FILL['db']}"];
      runner [label="npm run migrate\\nfor each file, in order", fillcolor="{FILL['lb']}"];
      skip [label="001, 002: skip"];
      run [label="003: BEGIN, run the SQL,\\nrecord it, COMMIT", fillcolor="{FILL['ok']}"];
      again [label="run it again:\\nnothing to do", fillcolor="{FILL['client']}"];
      folder -> runner; table -> runner; runner -> skip; runner -> run; run -> again [style=dashed];""", rankdir='TB')


POOL_MAX = 10


def pool():
    requests = 11
    borrowed, waiting = min(requests, POOL_MAX), max(0, requests - POOL_MAX)
    assert (borrowed, waiting) == (10, 1)
    graph('pool', 'A connection pool with max 10: eleven requests need the database at once, ten borrow a connection, '
          'the eleventh waits a few milliseconds until one is given back', f"""
      reqs [label="11 requests\\nat the same instant", fillcolor="{FILL['client']}"];
      pool [label="pg.Pool, max {POOL_MAX}\\nopened once, reused", fillcolor="{FILL['lb']}"];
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
    assert take_portions_atomic(1, 2) == 1         # exactly one 201, the other 422 not-enough-portions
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
        r1 [label="Ada: 201", fillcolor="{FILL['ok']}"]; r2 [label="Bayo: 422\\nnot-enough-portions", fillcolor="{FILL['bad']}"];
        u1 -> r1; u1 -> u2 [style=dashed, label="then"]; u2 -> u3 -> r2; }}""", rankdir='TB')


# ---------------------------------------------------------------- 09 listing

def offset_page():
    total, limit = 37, 20
    pages = -(-total // limit)
    assert pages == 2
    page2_offset, page2_count = (2 - 1) * limit, total - limit
    assert (page2_offset, page2_count) == (20, 17)
    graph('offset-page', 'Offset pagination on 37 dishes, 20 per page: page 1 is OFFSET 0 LIMIT 20, page 2 is OFFSET 20 '
          'and holds the last 17, and meta says total 37, totalPages 2', f"""
      q1 [label="GET /menu?page=1&limit=20", fillcolor="{FILL['client']}"];
      q2 [label="GET /menu?page=2&limit=20", fillcolor="{FILL['client']}"];
      s1 [label="OFFSET 0 LIMIT 20\\ndishes 1-20"]; s2 [label="OFFSET {page2_offset} LIMIT 20\\ndishes 21-37 ({page2_count})"];
      m [label="meta: page, limit 20,\\ntotal {total}, totalPages {pages}", fillcolor="{FILL['cache']}"];
      q1 -> s1 -> m; q2 -> s2 -> m;""", rankdir='LR')


def kitchen_pages(use_cursor):
    pending = list(range(1, 46))
    page1 = pending[:20]
    pending.remove(7)                          # order 7 is marked ready while the cook works
    if use_cursor:
        last = page1[-1]
        return page1, [o for o in pending if o > last][:20]
    return page1, pending[20:40]


def offset_vs_cursor():
    p1, p2 = kitchen_pages(False)
    assert p1[-1] == 20 and p2[0] == 22        # offset skips order 21
    _, c2 = kitchen_pages(True)
    assert c2[0] == 21                         # the cursor carries on from the bookmark
    graph('offset-vs-cursor', 'On a changing list offset skips: the cook sees pending orders 1 to 20, order 7 is marked '
          'ready, and page 2 (skip 20) starts at order 22, so order 21 is never cooked; a cursor saying "after order 20" '
          'starts at 21', f"""
      p1 [label="page 1: pending orders 1-20", fillcolor="{FILL['client']}"];
      ch [label="order 7 marked ready\\n(everything after it moves up one)", fillcolor="{FILL['cache']}"];
      off [label="offset: skip 20, take 20\\nstarts at order {p2[0]}", fillcolor="{FILL['bad']}"];
      lost [label="order 21 skipped:\\nnobody cooks it", fillcolor="{FILL['bad']}"];
      cur [label="cursor: after (created_at, id) of order 20\\nstarts at order {c2[0]}", fillcolor="{FILL['ok']}"];
      p1 -> ch; ch -> off -> lost; ch -> cur;""", rankdir='TB')


# ---------------------------------------------------------------- 10 versioning

def presenters():
    price_naira = 1500
    amount = price_naira * 100
    assert amount == 150000
    graph('presenters', 'One service, two presenters: the same Dish from menuService is shown by v1 as priceNaira 1500 and '
          'by v2 as price amount 150000 kobo with currency NGN', f"""
      svc [label="menuService.get(\\"1\\")\\none Dish, one set of rules", fillcolor="{FILL['db']}"];
      v1 [label="menuV1.presentDish\\n{{ priceNaira: {price_naira} }}"];
      v2 [label="menuV2.presentDish\\n{{ price: {{ amount: {amount}, currency: NGN }} }}"];
      old [label="GET /v1/menu/1\\nlast month's app", fillcolor="{FILL['client']}"];
      new [label="GET /v2/menu/1\\nthe new app", fillcolor="{FILL['client']}"];
      svc -> v1 -> old; svc -> v2 -> new;""", rankdir='LR')


def deprecation():
    import datetime as dt
    deprecated, sunset = dt.date(2026, 12, 1), dt.date(2027, 6, 1)
    assert (sunset - deprecated).days == 182
    graph('deprecation', 'Retiring v1: from 1 December 2026 every v1 answer carries Deprecation, Sunset and Link headers '
          'and usage is counted; from 1 June 2027 v1 answers 410 Gone', f"""
      a [label="before 1 Dec 2026\\nv1 works as normal", fillcolor="{FILL['client']}"];
      b [label="1 Dec 2026 - 31 May 2027\\nv1 works, with Deprecation,\\nSunset and Link headers;\\nusage counted per version", fillcolor="{FILL['cache']}"];
      c [label="from 1 Jun 2027\\n410 Gone + a problem\\npointing to the guide", fillcolor="{FILL['bad']}"];
      a -> b [label="deprecate"]; b -> c [label="sunset ({(sunset - deprecated).days} days)"];""", rankdir='LR')


# ---------------------------------------------------------------- 11 API docs

def schema_to_docs():
    graph('schema-to-docs', 'Docs printed from the notebook: the zod schemas that validate requests carry .meta '
          'descriptions, z.toJSONSchema turns them into JSON Schema, buildOpenApi adds the hand-written summaries and '
          'errors, and Swagger UI draws the page', f"""
      z [label="zod schemas + .meta()\\n(they already guard the door)", fillcolor="{FILL['cache']}"];
      js [label="z.toJSONSchema(...)\\nJSON Schema 2020-12"];
      hand [label="by hand: summaries,\\nerrors, security", fillcolor="{FILL['client']}"];
      doc [label="buildOpenApi(\\"v2\\", menuV2)\\nOpenAPI 3.1 document", fillcolor="{FILL['lb']}"];
      ui [label="Swagger UI at /docs\\nTry it out", fillcolor="{FILL['ok']}"];
      z -> js -> doc; hand -> doc; doc -> ui;""", rankdir='LR')


def docs_honest():
    graph('docs-honest', 'Keeping the document honest: npm run openapi writes openapi/v1.json and v2.json, which are '
          'committed so every API change shows in the diff, linted with Redocly, and checked against real responses '
          'in the tests', f"""
      build [label="buildOpenApi for v1 and v2", fillcolor="{FILL['lb']}"];
      serve [label="served: /v1/openapi.json,\\n/v2/openapi.json, /docs"];
      files [label="npm run openapi\\nopenapi/v1.json, v2.json (committed)", fillcolor="{FILL['db']}"];
      diff [label="git diff shows every\\nfield added or removed", fillcolor="{FILL['cache']}"];
      lint [label="npx @redocly/cli lint"]; tests [label="tests: real responses\\nmatch the document (lesson 16)"];
      build -> serve; build -> files; files -> diff; files -> lint; files -> tests;""", rankdir='TB')


# ---------------------------------------------------------------- 12 authentication

def password_hash():
    graph('password-hash', 'Storing passwords: at sign-up argon2id mixes the password with a random salt into a slow, '
          'one-way hash that is stored; at login argon2.verify checks a typed password against the hash; the password '
          'itself is never stored', f"""
      su [label="sign-up\\npassword: jollof-is-life", fillcolor="{FILL['client']}"];
      h [label="argon2id(password, random salt)\\nslow on purpose", fillcolor="{FILL['cache']}"];
      db [label="users.password_hash\\n$argon2id$v=19$...", fillcolor="{FILL['db']}"];
      li [label="login\\ntyped password", fillcolor="{FILL['client']}"];
      v [label="argon2.verify(hash, typed)\\ntrue or false"];
      su -> h -> db; li -> v; db -> v;""", rankdir='LR')


ACCESS_MIN, REFRESH_DAYS = 15, 30


def token_refresh():
    assert ACCESS_MIN * 60 == 900                  # expiresIn: 900 in the lesson's login answer
    graph('token-refresh', 'Access and refresh tokens: login gives a 15-minute signed access token and a 30-day refresh '
          'token stored as a hash; refreshing marks the old one used and gives a new pair; using an old one again '
          'revokes every refresh token for that user', f"""
      login [label="login\\n(email + password)", fillcolor="{FILL['client']}"];
      pair [label="access token: JWT, {ACCESS_MIN} min (expiresIn 900)\\nrefresh token: 32 random bytes, {REFRESH_DAYS} days,\\nstored as a SHA-256 hash", fillcolor="{FILL['lb']}"];
      use [label="every request:\\nAuthorization: Bearer <access>"];
      ref [label="POST /auth/refresh\\nmark old token used, new pair", fillcolor="{FILL['ok']}"];
      reuse [label="old refresh token again:\\nrevoke all, 401 refresh-token-reused", fillcolor="{FILL['bad']}"];
      login -> pair -> use; pair -> ref [label="after 15 min"]; ref -> pair [style=dashed]; ref -> reuse [label="thief tries the old one"];""", rankdir='TB')


def req_user():
    graph('req-user', 'req.user: authenticate reads Authorization Bearer, verifies the JWT and sets req.user, or answers '
          '401 invalid-token; requireUser on routes that need a login answers 401 login-required when req.user is '
          'missing; then the handler reads req.user.id', f"""
      req [label="POST /v2/orders", fillcolor="{FILL['client']}"];
      auth [label="authenticate (every request)\\nno header: req.user stays undefined\\nvalid JWT: req.user = {{ id, role }}"];
      bad [label="401 invalid-token", fillcolor="{FILL['bad']}"];
      need [label="requireUser\\n(routes that need a login)"];
      none [label="401 login-required\\n+ WWW-Authenticate", fillcolor="{FILL['bad']}"];
      h [label="handler\\ncustomerId = req.user!.id", fillcolor="{FILL['ok']}"];
      req -> auth; auth -> bad [label="bad or expired token"]; auth -> need; need -> none [label="no user"]; need -> h;""", rankdir='TB')


# ---------------------------------------------------------------- 13 authorization

def policy():
    graph('policy', 'One policy, asked from two places: the table agreed with Mama becomes RULES in policy.ts, can(actor, '
          'action, resource) looks the rule up, requirePermission asks it before a route runs, and services ask it once '
          'the order is loaded', f"""
      table [label="the table, agreed with Mama\\nactions x customer, staff, admin", fillcolor="{FILL['client']}"];
      rules [label="policy.ts\\nRULES: Record<Action, Rule>\\ncan(actor, action, resource)", fillcolor="{FILL['lb']}"];
      route [label="requirePermission(\\"menu:write\\")\\nbefore the route: role only"];
      svc [label="ordersService.get(actor, id)\\nafter loading: is it theirs?"];
      table -> rules; rules -> route; rules -> svc;""", rankdir='TB')


def refusal_status(logged_in, allowed, secret):
    if not logged_in:
        return 401
    if allowed:
        return 200
    return 404 if secret else 403


def which_refusal():
    assert refusal_status(False, False, False) == 401
    assert refusal_status(True, False, False) == 403     # a customer deleting a public dish
    assert refusal_status(True, False, True) == 404      # Ada asking for Bayo's order
    graph('which-refusal', 'Choosing the refusal: not logged in is 401; logged in but not allowed is 403 when the thing '
          'is public, like a customer deleting a dish, and 404 when its existence is private, like Ada asking for '
          'Bayo\'s order', f"""
      q1 [label="Do we know who you are?", shape=diamond, style=filled, fillcolor="#fff7ed"];
      q2 [label="Are you allowed?", shape=diamond, style=filled, fillcolor="#fff7ed"];
      q3 [label="Is it secret that\\nthe thing exists?", shape=diamond, style=filled, fillcolor="#fff7ed"];
      s401 [label="401 Unauthorized\\nno token, or a bad one", fillcolor="{FILL['bad']}"];
      ok [label="200, go ahead", fillcolor="{FILL['ok']}"];
      s403 [label="403 Forbidden\\ncustomer: DELETE /v2/menu/1", fillcolor="{FILL['bad']}"];
      s404 [label="404 Not Found\\nAda: GET /v2/orders/7 (Bayo's)", fillcolor="{FILL['bad']}"];
      q1 -> s401 [label="no"]; q1 -> q2 [label="yes"]; q2 -> ok [label="yes"]; q2 -> q3 [label="no"];
      q3 -> s403 [label="no"]; q3 -> s404 [label="yes"];""", rankdir='TB')


# ---------------------------------------------------------------- 14 security

GENERAL = (600, 15)    # requests per 15 minutes
LOGIN = (5, 15)        # failed logins per 15 minutes


def cors():
    graph('cors', 'What CORS does and doesn\'t do: a page on evil.example can send a request in Ada\'s browser, but the '
          'browser won\'t let it read the answer unless our server lists that origin; the phone app and curl never '
          'ask about CORS at all', f"""
      evil [label="page on evil.example\\n(in Ada's browser)", fillcolor="{FILL['bad']}"];
      kitchen [label="page on kitchen.mamaput.example\\n(listed origin)", fillcolor="{FILL['ok']}"];
      phone [label="phone app, curl\\n(not a browser page)", fillcolor="{FILL['client']}"];
      api [label="Mama Put API\\ncors({{ origin: allow-list }})", fillcolor="{FILL['lb']}"];
      b1 [label="browser hides the answer\\nfrom the page", fillcolor="{FILL['bad']}"];
      b2 [label="browser lets the page\\nread the answer", fillcolor="{FILL['ok']}"];
      b3 [label="no CORS check:\\nonly auth decides", fillcolor="{FILL['cache']}"];
      evil -> api; kitchen -> api; phone -> api;
      api -> b1 [label="no Allow-Origin"]; api -> b2 [label="Allow-Origin"]; api -> b3;""", rankdir='TB')


def login_limit():
    per_min = GENERAL[0] / GENERAL[1]
    assert per_min == 40
    attempts = [('fail', 401)] * 5 + [('fail', 429)]
    assert sum(1 for _, st in attempts if st == 401) == LOGIN[0] and attempts[-1][1] == 429
    graph('login-limit', 'Two rate limits: everything shares 600 requests per 15 minutes per caller, about 40 a minute; '
          'login allows 5 failed attempts per 15 minutes, so the sixth wrong password gets 429 Too Many Requests', f"""
      gen [label="generalLimit\\n{GENERAL[0]} per {GENERAL[1]} min per caller\\n(about {per_min:.0f} a minute)", fillcolor="{FILL['lb']}"];
      log [label="loginLimit on POST /auth/login\\n{LOGIN[0]} failed per {LOGIN[1]} min\\nskipSuccessfulRequests: true", fillcolor="{FILL['lb']}"];
      f1 [label="wrong passwords 1-5\\n401 invalid-credentials"];
      f6 [label="wrong password 6\\n429 + RateLimit headers", fillcolor="{FILL['bad']}"];
      gen -> log [style=dashed, label="login also counts here"]; log -> f1 -> f6;""", rankdir='TB')


def upload():
    max_bytes = 2 * 1024 * 1024
    assert max_bytes == 2_097_152 and 3 * 1024 * 1024 > max_bytes     # a 3 MB photo is refused with 413
    graph('upload', 'A dish photo, checked at every step: permission first, then multer\'s limits (2 MB, one file, '
          'else 413), then the magic bytes (only JPEG, PNG or WebP, else 400 unsupported-image), then a random '
          'file name of our own', f"""
      req [label="POST /v2/menu/1/photo\\nform field: photo", fillcolor="{FILL['client']}"];
      perm [label="1. requirePermission(\\"menu:write\\")\\nbefore reading any bytes"];
      lim [label="2. multer limits\\n2 MB, 1 file, 0 fields"];
      magic [label="3. file-type reads the first bytes\\nJPEG FF D8 FF, PNG, WebP?"];
      name [label="4. random name + our extension\\nuploads/photos/<uuid>.jpg", fillcolor="{FILL['ok']}"];
      e413 [label="413 body-too-large\\n(a 3 MB photo)", fillcolor="{FILL['bad']}"];
      e400 [label="400 unsupported-image\\n(HTML renamed .jpg)", fillcolor="{FILL['bad']}"];
      req -> perm -> lim -> magic -> name; lim -> e413 [label="too big"]; magic -> e400 [label="not an image"];""", rankdir='TB')


# ---------------------------------------------------------------- 15 idempotency

def idem_case(store, key, fingerprint):
    if key not in store:
        return 'run'
    state, fp = store[key]
    if fp != fingerprint:
        return 422
    return 'replay' if state == 'done' else 409


def idempotency_retry():
    graph('idempotency-retry', 'Ada in a tunnel: her first POST /orders with key 9b2f creates order 41 but the 201 is '
          'lost; her app retries with the same key, and the server replays the stored 201 for order 41 instead of '
          'making a second order', f"""
      t1 [label="1. POST /orders\\nIdempotency-Key: 9b2f...", fillcolor="{FILL['client']}"];
      w [label="2. claim key, take portions,\\nwrite order 41, store the 201"];
      lost [label="3. 201 lost in the tunnel", fillcolor="{FILL['bad']}"];
      t2 [label="4. retry: same key, same body", fillcolor="{FILL['client']}"];
      r [label="5. replay the stored 201\\norder 41, Idempotent-Replayed: true", fillcolor="{FILL['ok']}"];
      t1 -> w -> lost -> t2 -> r;""", rankdir='TB')


def idempotency_cases():
    store = {'a': ('done', 'f1'), 'b': ('in_progress', 'f2')}
    assert idem_case(store, 'new', 'f9') == 'run'
    assert idem_case(store, 'a', 'f1') == 'replay'
    assert idem_case(store, 'b', 'f2') == 409
    assert idem_case(store, 'a', 'f-other') == 422
    graph('idempotency-cases', 'The four cases for an Idempotency-Key: a new key is claimed and the work runs; a finished '
          'key with the same body replays the stored answer; a key still in progress gets 409 with Retry-After 2; a '
          'key reused with a different body gets 422', f"""
      k [label="POST with Idempotency-Key", fillcolor="{FILL['client']}"];
      q1 [label="seen this key\\n(for this user)?", shape=diamond, style=filled, fillcolor="#fff7ed"];
      q2 [label="same fingerprint\\n(method, path, body)?", shape=diamond, style=filled, fillcolor="#fff7ed"];
      q3 [label="state?", shape=diamond, style=filled, fillcolor="#fff7ed"];
      run [label="claim it, do the work,\\nstore the answer", fillcolor="{FILL['ok']}"];
      e422 [label="422 idempotency-key-reused", fillcolor="{FILL['bad']}"];
      rep [label="replay the stored answer", fillcolor="{FILL['ok']}"];
      e409 [label="409 request-in-progress\\nRetry-After: 2", fillcolor="{FILL['cache']}"];
      k -> q1; q1 -> run [label="no"]; q1 -> q2 [label="yes"]; q2 -> e422 [label="no"]; q2 -> q3 [label="yes"];
      q3 -> rep [label="done"]; q3 -> e409 [label="in_progress"];""", rankdir='TB')


# ---------------------------------------------------------------- 16 testing

TEST_KINDS = [('Unit', '~1 ms', 'wrong business rules'), ('HTTP', '~5 ms', 'routes, middleware order, statuses, shapes'),
              ('Contract', '~5 ms', 'docs and code drifting apart'), ('Integration', '~50 ms', 'wrong SQL, constraints, races')]


def test_kinds():
    assert [k for k, _, _ in TEST_KINDS] == ['Unit', 'HTTP', 'Contract', 'Integration']
    rows = ''.join(f'k{i} [label="{k} ({t})\\ncatches: {c}", fillcolor="{["#d1fae5", "#dbeafe", "#e0e7ff", "#fef3c7"][i]}"];\n'
                   for i, (k, t, c) in enumerate(TEST_KINDS))
    graph('test-kinds', 'Four kinds of test for Mama Put: many unit tests (about 1 ms, wrong rules) and HTTP tests (about '
          '5 ms, routes and middleware), contract tests (about 5 ms, docs drifting), and fewer integration tests (about '
          '50 ms, SQL, constraints and races)', rows + 'k0 -> k1 -> k2 -> k3 [style=invis];\n'
          'note [shape=plaintext, style="", label="write many at the top,\\nfewer at the bottom"];', rankdir='TB')


def test_db():
    graph('test-db', 'Integration tests on their own database: .env.test points at mama_put_test, the migrations run '
          'once, every test starts with TRUNCATE ... RESTART IDENTITY, and the files run one at a time because they '
          'share the database', f"""
      env [label=".env.test\\nDATABASE_URL=.../mama_put_test", fillcolor="{FILL['client']}"];
      mig [label="before all: run the migrations"];
      tr [label="before each: TRUNCATE ... RESTART IDENTITY\\n(the name must end in _test)", fillcolor="{FILL['cache']}"];
      t [label="test: 20 parallel orders,\\n5 portions, expect exactly 5", fillcolor="{FILL['ok']}"];
      one [label="--test-concurrency=1\\none file at a time", fillcolor="{FILL['lb']}"];
      env -> mig -> tr -> t; one -> t [style=dashed];""", rankdir='TB')


if __name__ == '__main__':
    setup()
    request_path()
    route_order()
    menu_resource()
    middleware_chain()
    layers()
    wiring()
    validation_door()
    status_choice()
    error_kinds()
    error_doors()
    envelope()
    for f in (migrations, pool, injection, last_plate, offset_page, offset_vs_cursor, presenters, deprecation,
              schema_to_docs, docs_honest, password_hash, token_refresh, req_user, policy, which_refusal, cors,
              login_limit, upload, idempotency_retry, idempotency_cases, test_kinds, test_db):
        f()
