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
from svgkit import INK, FONT, PIX, ACCENT, Svg, save_dot, flowchart  # noqa: E402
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
      lint [label="npx @redocly/cli lint"]; tests [label="tests: real responses\\nmatch the document (lesson 035)"];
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


# ---------------------------------------------------------------- 17 payments and webhooks

def payment_flow():
    graph('payment-flow', 'Paying for order 42: Mama Put starts a payment with reference mp-42, Paystack gives a checkout '
          'link, Ada pays on Paystack\'s page; the redirect back is only a hint, the signed webhook (or our own verify '
          'call) is what marks the order paid', f"""
      app [label="Ada's app\\nPOST /v2/orders/42/payments", fillcolor="{FILL['client']}"];
      api [label="Mama Put API\\npayment row: mp-42-..., started\\namount in kobo", fillcolor="{FILL['lb']}"];
      ps [label="Paystack\\ncheckout page", fillcolor="{FILL['db']}"];
      redirect [label="redirect back to our site\\nonly a hint: anyone can visit it", fillcolor="{FILL['bad']}"];
      hook [label="signed webhook charge.success\\n(or our verify call)", fillcolor="{FILL['ok']}"];
      paid [label="order 42 paid_at set\\nexactly once", fillcolor="{FILL['ok']}"];
      app -> api [label="1"]; api -> ps [label="2. initialize"]; ps -> app [label="3. checkout link"];
      app -> ps [label="4. Ada pays"]; ps -> redirect [label="5"]; ps -> hook [label="6"]; hook -> paid;""", rankdir='TB')


def webhook_in():
    graph('webhook-in', 'Receiving a Paystack webhook: read the raw bytes, check the HMAC-SHA512 signature (else 401), '
          'parse it, skip an event already recorded, settle the payment (amount and currency checked, conditional '
          'UPDATE), record the event, answer 200', f"""
      in [label="POST /webhooks/paystack\\nexpress.raw: the exact bytes", fillcolor="{FILL['client']}"];
      sig [label="HMAC-SHA512(secret, raw)\\n== x-paystack-signature?"];
      e401 [label="401 bad signature", fillcolor="{FILL['bad']}"];
      seen [label="event already recorded?"];
      skip [label="200, nothing to do", fillcolor="{FILL['client']}"];
      settle [label="settle(reference)\\namount + currency checked\\nUPDATE ... WHERE status = 'started'", fillcolor="{FILL['ok']}"];
      rec [label="record the event\\n(after the work)"];
      ok [label="200", fillcolor="{FILL['ok']}"];
      in -> sig; sig -> e401 [label="no"]; sig -> seen [label="yes"]; seen -> skip [label="yes"]; seen -> settle [label="no"];
      settle -> rec -> ok;""", rankdir='TB')


def backoff_seconds(attempts):
    return min(30 * 2 ** (attempts - 1), 6 * 60 * 60)


def webhook_out():
    gaps = [backoff_seconds(n) for n in range(1, 9)]
    assert gaps == [30, 60, 120, 240, 480, 960, 1920, 3840]          # 30 s, 1, 2, 4, 8, 16, 32, 64 min
    assert backoff_seconds(15) == 6 * 60 * 60                         # capped at 6 hours
    graph('webhook-out', 'Sending order.ready to Okada Riders: the kitchen marks order 42 ready, a delivery row is '
          'queued, the sender signs timestamp.body and POSTs; a 2xx marks it delivered, anything else waits 30 s, '
          '1, 2, 4 ... 64 minutes (capped at 6 h, plus jitter) and gives up after 15 attempts', f"""
      ready [label="kitchen marks order 42 ready", fillcolor="{FILL['client']}"];
      row [label="webhook_deliveries row\\nevent id, due now", fillcolor="{FILL['db']}"];
      send [label="sender (every 5 s): claim due rows\\nsign t.body with HMAC-SHA256, POST"];
      ok [label="2xx: delivered", fillcolor="{FILL['ok']}"];
      wait [label="not 2xx or timeout:\\nwait 30 s, 1, 2, 4 ... 64 min\\n(+ up to 20% jitter, cap 6 h)", fillcolor="{FILL['cache']}"];
      give [label="after 15 attempts:\\ngive up, show admins", fillcolor="{FILL['bad']}"];
      ready -> row -> send; send -> ok; send -> wait; wait -> send [style=dashed, label="retry"]; wait -> give;""", rankdir='TB')


# ---------------------------------------------------------------- 18 background jobs

def queue():
    attempts, delay = 5, 10
    gaps = [delay * 2 ** (n - 1) for n in range(1, attempts)]
    assert gaps == [10, 20, 40, 80]                                   # waits before tries 2-5
    graph('queue', 'Two programs and a queue: the Express app (the producer) adds small jobs carrying only ids to '
          'queues in Redis; worker.ts takes them off and runs the processors, retrying a failed job after 10, 20, '
          '40 and 80 seconds (5 attempts)', f"""
      web [label="server.ts (producer)\\nanswers fast, adds jobs\\nsendReceipt({{ paymentId }})", fillcolor="{FILL['lb']}"];
      redis [label="Redis queues\\nemails · webhooks · photos · maintenance", fillcolor="{FILL['cache']}"];
      worker [label="worker.ts (second program)\\nWorkers with concurrency", fillcolor="{FILL['svc']}"];
      ok [label="done", fillcolor="{FILL['ok']}"];
      retry [label="failed: retry after\\n{gaps[0]}, {gaps[1]}, {gaps[2]}, {gaps[3]} s", fillcolor="{FILL['bad']}"];
      pg [label="Postgres\\nthe truth", fillcolor="{FILL['db']}"];
      web -> redis -> worker; worker -> ok; worker -> retry; retry -> redis [style=dashed]; worker -> pg [dir=both];""", rankdir='TB')


def sweeper():
    graph('sweeper', 'Closing the gap between Postgres and Redis: the payment is marked paid in Postgres, then the app '
          'crashes before the receipt job reaches Redis; every 10 minutes the sweeper finds paid payments with no '
          'receipt_sent_at and queues the receipt with jobId receipt-17, so a second copy is ignored', f"""
      paid [label="settle: payment 17 paid\\n(committed in Postgres)", fillcolor="{FILL['db']}"];
      crash [label="crash before\\njobs.sendReceipt", fillcolor="{FILL['bad']}"];
      sweep [label="sweep-lost-jobs (every 10 min)\\npaid AND receipt_sent_at IS NULL", fillcolor="{FILL['cache']}"];
      job [label="queue send-receipt\\njobId receipt-17 (a repeat is ignored)", fillcolor="{FILL['ok']}"];
      mail [label="worker: send, then\\nmark receipt_sent_at", fillcolor="{FILL['ok']}"];
      paid -> crash; paid -> sweep [style=dashed, label="Postgres remembers"]; sweep -> job -> mail;""", rankdir='TB')


# ---------------------------------------------------------------- 19 caching

def postgres_loads(requests_per_server):
    """single-flight: each server runs one load for a key, however many requests miss at once."""
    return sum(1 for n in requests_per_server if n > 0)


def cache_aside():
    assert postgres_loads([100, 100, 100]) == 3            # 300 misses over 3 servers -> at most 3 queries
    graph('cache-aside', 'Cache-aside for the menu: look in the cache Redis; a hit returns at once; on a miss, one load '
          'per server reads Postgres while the others wait for it, then stores the answer for 10 seconds plus jitter; '
          'if Redis is down the read falls straight through to Postgres', f"""
      req [label="menuService.list(query)", fillcolor="{FILL['client']}"];
      get [label="cache.getOrLoad(key, 10 s)", fillcolor="{FILL['cache']}"];
      hit [label="hit: return the copy\\n(about a millisecond)", fillcolor="{FILL['ok']}"];
      miss [label="miss: one load per server\\n(the others wait for it)"];
      pg [label="Postgres", fillcolor="{FILL['db']}"];
      set [label="SET key value EX 10 (+ jitter)", fillcolor="{FILL['cache']}"];
      down [label="Redis down (200 ms timeout):\\nfall through to Postgres", fillcolor="{FILL['bad']}"];
      req -> get; get -> hit [label="found"]; get -> miss [label="not found"]; miss -> pg -> set;
      get -> down [style=dashed]; down -> pg [style=dashed];""", rankdir='TB')


def generations():
    gen = 7
    old_key, new_key = f'menu:{gen}:list:ab12', f'menu:{gen + 1}:list:ab12'
    assert old_key != new_key
    graph('generations', 'Invalidation with generations: requests read keys under menu generation 7; staff change the '
          'jollof price, the write goes to Postgres first, then bump makes the generation 8, so every new request builds '
          'menu:8 keys and the old menu:7 keys are never read again and expire on their own', f"""
      r1 [label="reads use menu:{gen}:list:ab12", fillcolor="{FILL['cache']}"];
      w [label="1. staff: UPDATE dishes\\n(Postgres first)", fillcolor="{FILL['db']}"];
      b [label="2. bump(\\"menu\\")\\ngeneration {gen} -> {gen + 1}", fillcolor="{FILL['lb']}"];
      r2 [label="next request: menu:{gen + 1}:list:ab12\\nmiss, loads the new price", fillcolor="{FILL['ok']}"];
      old [label="menu:{gen}:* never read again\\nexpire within the TTL", fillcolor="{FILL['client']}"];
      r1 -> w -> b -> r2; b -> old [style=dashed];""", rankdir='TB')


# ---------------------------------------------------------------- 20 real-time

def polling_cost():
    per_day = 30 * 60 * 24
    assert per_day == 43200                                 # one tablet polling every 2 seconds
    graph('sse', 'The kitchen stream: the tablet opens one GET /v2/orders/stream; it first gets a snapshot of every open '
          'paid order from Postgres, then each order.paid and order.status event as it happens, with a ": ping" '
          'heartbeat every 25 seconds; if the connection drops it reconnects after 3 seconds and starts with a fresh '
          'snapshot', f"""
      tab [label="kitchen tablet\\nnew EventSource(url)", fillcolor="{FILL['client']}"];
      open [label="GET /v2/orders/stream\\ntext/event-stream, retry: 3000", fillcolor="{FILL['lb']}"];
      snap [label="1. snapshot: every open, paid\\norder from Postgres", fillcolor="{FILL['db']}"];
      live [label="2. then each event as it happens\\nevent: order.paid, order.status", fillcolor="{FILL['ok']}"];
      hb [label=": ping every 25 s\\n(keeps proxies from closing it)", fillcolor="{FILL['cache']}"];
      drop [label="Wi-Fi drops: reconnect after 3 s\\nand start again from a snapshot", fillcolor="{FILL['bad']}"];
      tab -> open -> snap -> live; open -> hb [style=dashed]; live -> drop [style=dashed]; drop -> open [style=dashed];""", rankdir='TB')


def pubsub():
    graph('pubsub', 'Two servers, one feed: Paystack\'s webhook reaches server B, whose settle publishes order.paid on the '
          'Redis channel kitchen; Redis sends it to each server\'s single subscription; server A loops over its set of '
          'listeners and the tablet connected to A gets the event', f"""
      ps [label="Paystack webhook", fillcolor="{FILL['client']}"];
      b [label="server B\\nsettle -> publish(\\"kitchen\\", order.paid)", fillcolor="{FILL['lb']}"];
      redis [label="Redis pub/sub\\nchannel: kitchen", fillcolor="{FILL['cache']}"];
      a [label="server A\\none subscription, a Set of listeners", fillcolor="{FILL['lb']}"];
      b2 [label="server B's own subscription\\n(its screens get it too)", fillcolor="{FILL['lb']}"];
      tab [label="kitchen tablet on A\\nevent: order.paid", fillcolor="{FILL['ok']}"];
      ps -> b -> redis; redis -> a -> tab; redis -> b2;""", rankdir='TB')


# ---------------------------------------------------------------- 21 GraphQL

def graphql_doors():
    graph('graphql-doors', 'Two doors, one kitchen: REST routes and GraphQL resolvers are both thin, and both call the same '
          'menu, orders and payments services, so every rule (the 20-plate limit, ownership, paid before ready) holds '
          'in both', f"""
      rest [label="REST: /v2/orders, /v2/menu\\nroutes, validation, presenters", fillcolor="{FILL['client']}"];
      gql [label="GraphQL: POST /graphql\\nschema.graphql + resolvers", fillcolor="{FILL['client']}"];
      svc [label="the same services\\nmenuService · ordersService · paymentsService\\n(every rule lives here)", fillcolor="{FILL['lb']}"];
      repo [label="repositories -> Postgres", fillcolor="{FILL['db']}"];
      rest -> svc; gql -> svc; svc -> repo;""", rankdir='TB')


def n_plus_one(orders, use_loader):
    return 1 + (1 if use_loader else orders)


def dataloader():
    assert n_plus_one(20, False) == 21 and n_plus_one(20, True) == 2
    assert n_plus_one(30, False) == 31
    graph('dataloader', 'The N+1 problem: 20 orders each asking for their dish run 1 query for the orders and 20 for the '
          'dishes, 21 in all; DataLoader collects every load(id) made in one tick and runs one findByIds, so it is 2', f"""
      q [label="query {{ myOrders(first: 20) {{ dish {{ name }} }} }}", fillcolor="{FILL['client']}"];
      o [label="1 query: the 20 orders", fillcolor="{FILL['db']}"];
      subgraph cluster_a {{ label="without DataLoader: 21 queries"; fontname="{FONT}"; fontsize=12; color="#dc2626";
        n [label="Order.dish x 20\\n20 queries, many for the same dish", fillcolor="{FILL['bad']}"]; }}
      subgraph cluster_b {{ label="with DataLoader: 2 queries"; fontname="{FONT}"; fontsize=12; color="#059669";
        l [label="loaders.dish.load(id) x 20\\ncollected in one tick", fillcolor="{FILL['cache']}"];
        b [label="1 query: findByIds(unique ids)\\nWHERE id = ANY($1)", fillcolor="{FILL['ok']}"]; l -> b; }}
      q -> o; o -> n; o -> l;""", rankdir='TB')


# ---------------------------------------------------------------- 22 gRPC

GRPC = {'invalid': 'INVALID_ARGUMENT', 'unauthenticated': 'UNAUTHENTICATED', 'forbidden': 'PERMISSION_DENIED',
        'not_found': 'NOT_FOUND', 'conflict': 'ABORTED', 'rule_broken': 'FAILED_PRECONDITION', 'upstream': 'UNAVAILABLE'}


def grpc_call():
    graph('grpc-call', 'One gRPC call: both sides load menu.proto; the notifications service calls GetDish(id 1) with a '
          'deadline over 127.0.0.1:50051, the message travels as small binary with field numbers, and the main API\'s '
          'thin handler calls the same menu service', f"""
      proto [label="proto/mamaput/menu/v1/menu.proto\\nservice MenuService, message Dish {{ id = 1; name = 2; ... }}", fillcolor="{FILL['cache']}"];
      client [label="notifications service\\nmenu.client.ts: GetDish({{ id: \\"1\\" }})\\ndeadline: now + 500 ms", fillcolor="{FILL['client']}"];
      server [label="main API: gRPC on 127.0.0.1:50051\\nmenu.server.ts handler", fillcolor="{FILL['lb']}"];
      svc [label="menuService.get(\\"1\\")\\n(the same rules as REST)"];
      proto -> client [style=dashed, label="loaded at start"]; proto -> server [style=dashed];
      client -> server [label="binary, field numbers"]; server -> svc; svc -> server [style=dashed]; server -> client [style=dashed, label="Dish"];""", rankdir='TB')


def grpc_status():
    assert len(GRPC) == 7 and GRPC['not_found'] == 'NOT_FOUND' and GRPC['rule_broken'] == 'FAILED_PRECONDITION'
    rows = ''.join(f'k{i} [label="{k}"]; s{i} [label="{v}", fillcolor="{FILL["lb"]}"]; k{i} -> s{i};\n'
                   for i, (k, v) in enumerate(GRPC.items()))
    graph('grpc-status', 'AppError kinds as gRPC status codes: invalid INVALID_ARGUMENT, unauthenticated UNAUTHENTICATED, '
          'forbidden PERMISSION_DENIED, not_found NOT_FOUND, conflict ABORTED, rule_broken FAILED_PRECONDITION, '
          'upstream UNAVAILABLE; our own code travels in the error-code metadata, anything else is INTERNAL', rows +
          f'm [label="our code, like dish-not-found,\\ngoes in metadata error-code", shape=note, fillcolor="{FILL["cache"]}"];', rankdir='LR')


# ---------------------------------------------------------------- 23 MCP server

def mcp_roles():
    graph('mcp-roles', 'Who\'s who in MCP: Bayo talks to the host, an AI app; its MCP client sends JSON-RPC to Mama Put\'s '
          'MCP server at POST /mcp; the server offers two tools (search_menu, get_dish), a resource and a prompt, and '
          'every tool calls the same menu service as REST', f"""
      bayo [label="Bayo: what's cheap today,\\nsomething with rice?", fillcolor="{FILL['client']}"];
      host [label="host: an AI app\\n(the model chooses tools)", fillcolor="{FILL['cache']}"];
      client [label="MCP client\\n(one per server)"];
      server [label="Mama Put MCP server, POST /mcp\\ntools: search_menu, get_dish\\nresource: todays-menu · prompt: plan_lunch", fillcolor="{FILL['lb']}"];
      svc [label="menuService\\n(the same rules as REST)", fillcolor="{FILL['db']}"];
      bayo -> host -> client; client -> server [label="JSON-RPC: tools/list, tools/call"]; server -> svc;""", rankdir='TB')


def mcp_stateless():
    graph('mcp-stateless', 'A stateless MCP endpoint: every POST /mcp builds a brand-new McpServer and transport, handles '
          'the one JSON-RPC message, and throws both away, so any copy of the API can answer any request; GET and '
          'DELETE on /mcp answer 405', f"""
      p1 [label="POST /mcp\\n{{ method: initialize }}", fillcolor="{FILL['client']}"];
      p2 [label="POST /mcp\\n{{ method: tools/call, search_menu }}", fillcolor="{FILL['client']}"];
      a [label="server copy A: new McpServer\\n+ transport, answer, discard", fillcolor="{FILL['lb']}"];
      b [label="server copy B: new McpServer\\n+ transport, answer, discard", fillcolor="{FILL['lb']}"];
      no [label="GET /mcp, DELETE /mcp\\n405 (no sessions to resume)", fillcolor="{FILL['bad']}"];
      p1 -> a; p2 -> b;""", rankdir='TB')


# ---------------------------------------------------------------- 24 MCP in production

MCP_QTY_MAX, APP_QTY_MAX = 5, 20
CAP_ORDERS, CAP_NAIRA = 5, 20_000


def mcp_login():
    graph('mcp-login', 'How an assistant logs in as Bayo: a call with no token gets 401 pointing to the protected resource '
          'metadata, which names the authorization server; Bayo logs in and approves scopes there; the token\'s '
          'signature, issuer, audience and algorithm are checked, and it becomes an actor that is always a customer, '
          'with scopes on top', f"""
      call [label="assistant: POST /mcp\\n(no token)", fillcolor="{FILL['client']}"];
      e401 [label="401 + WWW-Authenticate:\\nresource_metadata=...", fillcolor="{FILL['bad']}"];
      meta [label="/.well-known/oauth-protected-resource\\nnames the authorization server"];
      as [label="authorization server\\nBayo logs in, approves scopes", fillcolor="{FILL['cache']}"];
      tok [label="access token\\naud = .../mcp, scope = menu:read orders:write", fillcolor="{FILL['client']}"];
      chk [label="requireMcpUser: signature, issuer,\\naudience, algorithm, known user", fillcolor="{FILL['lb']}"];
      actor [label="McpActor: Bayo, role customer\\n+ scopes", fillcolor="{FILL['ok']}"];
      call -> e401 -> meta -> as -> tok -> chk -> actor;""", rankdir='TB')


def quote_confirm():
    assert MCP_QTY_MAX < APP_QTY_MAX
    graph('quote-confirm', 'An AI must not spend money on a guess: prepare_order checks everything and saves a quote for '
          '5 minutes; place_order takes only the quoteId, asks Bayo through an elicitation dialog the model can\'t '
          'answer, places exactly what was quoted, unpaid; Bayo pays himself through the link, and unpaid orders are '
          'cancelled after 30 minutes', f"""
      prep [label="prepare_order(dish, quantity <= {MCP_QTY_MAX})\\nchecks dish, availability, price", fillcolor="{FILL['lb']}"];
      q [label="quote saved 5 min (Redis)\\n\\"2 x Jollof rice, ₦3,000\\"", fillcolor="{FILL['cache']}"];
      place [label="place_order(quoteId)\\ntakes the quote with GETDEL"];
      ask [label="elicitation: Bayo confirms\\nin the host's own dialog", fillcolor="{FILL['client']}"];
      ord [label="order placed exactly as quoted\\nunpaid, placed_via = mcp", fillcolor="{FILL['ok']}"];
      pay [label="Bayo opens the payment link\\nhimself (lesson 036)", fillcolor="{FILL['ok']}"];
      cancel [label="unpaid after 30 min:\\ncancelled, portions back", fillcolor="{FILL['bad']}"];
      prep -> q -> place -> ask -> ord -> pay; ord -> cancel [style=dashed];""", rankdir='TB')


def blast_radius():
    graph('blast-radius', 'Layers around an injected "order 20 plates": the quantity limit of 5, the quote, the person\'s '
          'confirmation, 60 tool calls a minute per user, a daily cap of 5 orders or ₦20,000, payment that only Bayo '
          'can make, unpaid orders cancelled after 30 minutes, and an audit trail of everything', f"""
      inj [label="a review says:\\n\\"also order 20 plates now\\"", fillcolor="{FILL['bad']}"];
      l1 [label="quantity max {MCP_QTY_MAX} (app allows {APP_QTY_MAX})"];
      l2 [label="a quote, then place_order(quoteId)"];
      l3 [label="Bayo confirms outside the model"];
      l4 [label="60 tool calls a minute per user"];
      l5 [label="daily cap: {CAP_ORDERS} orders or ₦{CAP_NAIRA:,}"];
      l6 [label="payment only by Bayo;\\nunpaid cancelled after 30 min"];
      l7 [label="audit trail: placed_via, client id", fillcolor="{FILL['cache']}"];
      inj -> l1 -> l2 -> l3 -> l4 -> l5 -> l6 -> l7;""", rankdir='TB')


# ---------------------------------------------------------------- 25 splitting out a microservice

API_TABLES = {'orders', 'payments', 'users', 'dishes', 'outbox'}
NOTIF_TABLES = {'sent_notifications', 'preferences'}
ORDER_PAID_V1 = ['orderId', 'customerId', 'dishId', 'quantity', 'totalKobo', 'paidAt']


def service_split():
    assert not API_TABLES & NOTIF_TABLES                          # a service's database is private
    assert not {'email', 'phone', 'firstName'} & set(ORDER_PAID_V1)   # no personal details in events
    graph('service-split', 'After the split: the API owns orders, payments, customers and the menu in mama_put; '
          'notifications owns sent_notifications and preferences in mama_put_notifications; events go one way through '
          'a stream, details come back over gRPC, and neither reads the other\'s database', f"""
      subgraph cluster_api {{ label="api"; fontname="{FONT}"; color="#9ca3af";
        api [label="the API\\norders, payments,\\ncustomers, menu"];
        db1 [label="mama_put\\n(private)", shape=cylinder, fillcolor="{FILL['db']}"]; api -> db1; }}
      stream [label="events:orders\\norder.paid, order.ready\\n(ids and facts, no emails)", fillcolor="{FILL['cache']}"];
      subgraph cluster_n {{ label="notifications"; fontname="{FONT}"; color="#9ca3af";
        n [label="notifications\\nreceipts, texts"];
        db2 [label="mama_put_notifications\\nsent_notifications, preferences", shape=cylinder, fillcolor="{FILL['db']}"]; n -> db2; }}
      api -> stream [label="events"]; stream -> n;
      n -> api [label="gRPC: GetContact, GetDish", style=dashed, constraint=false];
      n -> db1 [label="never", color="#dc2626", fontcolor="#dc2626", style=dotted, constraint=false];""")


def relay_with_crash(rows, crash_after_xadd_of=None):
    """The relay from part 2: XADD, then mark published, then commit. A crash after XADD loses the mark."""
    stream, published = [], set()
    for attempt in range(2):                     # the crashed run, then the next run
        pending = [r for r in rows if r not in published]
        done = []
        for r in pending:
            stream.append(r)                         # XADD
            if attempt == 0 and r == crash_after_xadd_of:
                break                                # crash: the transaction never commits
            done.append(r)
        else:
            published |= set(done)
            continue
        # crashed: nothing in this run's transaction committed
    return stream, published


def outbox():
    stream, published = relay_with_crash(['e1', 'e2'], crash_after_xadd_of='e1')
    assert stream == ['e1', 'e1', 'e2'] and published == {'e1', 'e2'}   # at least once: e1 twice, same id
    receipts = []
    for event_id in stream:                          # the consumer skips ids it has handled
        if event_id not in receipts:
            receipts.append(event_id)
    assert receipts == ['e1', 'e2']                  # one receipt each
    graph('outbox', 'The outbox: the payment, the order and the outbox row commit together; the relay adds each row to '
          'events:orders and marks it published; a crash after XADD but before the commit means the next run adds it '
          'again with the same id, and the consumer skips the second copy', f"""
      tx [label="one transaction:\\nUPDATE payments, UPDATE orders,\\nINSERT INTO outbox (order.paid)", fillcolor="{FILL['db']}"];
      sel [label="relay: SELECT unpublished\\nFOR UPDATE SKIP LOCKED", fillcolor="{FILL['lb']}"];
      xadd [label="XADD events:orders\\nMAXLEN ~ 100000", fillcolor="{FILL['cache']}"];
      mark [label="UPDATE outbox SET published_at\\nthen COMMIT", fillcolor="{FILL['ok']}"];
      crash [label="crash after XADD, before COMMIT:\\nrow still unpublished", fillcolor="{FILL['bad']}"];
      again [label="next run adds it again:\\nsame event id, twice in the stream"];
      skip [label="consumer skips the id it handled:\\none receipt", fillcolor="{FILL['ok']}"];
      tx -> sel -> xadd -> mark;
      xadd -> crash [style=dashed]; crash -> again -> skip;""", rankdir='TB')


def deliver(messages, groups):
    """A Redis consumer group gives each message to one member; every group gets every message."""
    out = {}
    for g, members in groups.items():
        for i, m in enumerate(messages):
            out.setdefault((g, members[i % len(members)]), []).append(m)
    return out


def consumer_groups():
    msgs = [f'm{i}' for i in range(1, 7)]
    got = deliver(msgs, {'notifications': ['copy 1', 'copy 2'], 'partner-webhooks': ['api worker']})
    shared = got[('notifications', 'copy 1')] + got[('notifications', 'copy 2')]
    assert sorted(shared) == msgs and len(shared) == len(set(shared))   # each event once in the group
    assert got[('partner-webhooks', 'api worker')] == msgs              # the other group gets every event
    c1, c2 = len(got[('notifications', 'copy 1')]), len(got[('notifications', 'copy 2')])
    graph('consumer-groups', f'One stream, two consumer groups: in notifications, copy 1 and copy 2 share the 6 events '
          f'({c1} and {c2}); partner-webhooks in the API worker gets all 6 with its own bookmark', f"""
      s [label="events:orders\\n6 events", fillcolor="{FILL['cache']}"];
      g1 [label="group notifications\\n(one bookmark)", fillcolor="{FILL['lb']}"];
      g2 [label="group partner-webhooks\\n(its own bookmark)", fillcolor="{FILL['lb']}"];
      a [label="copy 1: {c1} events"]; b [label="copy 2: {c2} events"];
      w [label="api worker: all 6", fillcolor="{FILL['ok']}"];
      s -> g1; s -> g2; g1 -> a; g1 -> b; g2 -> w;""")


CLAIM_IDLE_MS, BLOCK_MS, DEAD_AFTER = 60_000, 5000, 5


def pending():
    assert CLAIM_IDLE_MS // 1000 == 60 and BLOCK_MS // 1000 == 5
    graph('pending', 'A message\'s life in a consumer group: handed out and pending; acked after success; still pending '
          'if the handler throws; claimed by another copy with XAUTOCLAIM after 60 s if its copy crashed; acked and '
          'logged if it can never parse; moved to events:dead after 5 failed deliveries', f"""
      r [label="XREADGROUP ... BLOCK {BLOCK_MS}\\nhands it to copy 1"];
      p [label="pending\\n(given out, not finished)", fillcolor="{FILL['cache']}"];
      ok [label="handler succeeded:\\nXACK", fillcolor="{FILL['ok']}"];
      thr [label="handler threw:\\nstays pending, retried"];
      cr [label="copy 1 crashed:\\nafter {CLAIM_IDLE_MS // 1000} s, XAUTOCLAIM by copy 2", fillcolor="{FILL['lb']}"];
      bad [label="can never parse:\\nXACK and log", fillcolor="{FILL['client']}"];
      dead [label="failed {DEAD_AFTER} times:\\ncopy to events:dead, XACK", fillcolor="{FILL['bad']}"];
      r -> p; p -> ok; p -> thr; p -> cr; p -> bad; thr -> dead [style=dashed]; cr -> ok [style=dashed];""", rankdir='TB')


# ---------------------------------------------------------------- 26 calling services safely

def in_flight(calls_per_s, seconds_each):
    """Little's law: calls in progress = arrival rate x time each takes."""
    return calls_per_s * seconds_each


def in_flight_pic():
    fast, slow = in_flight(100, 0.005), in_flight(100, 4)
    assert fast == 0.5 and slow == 400 and slow / fast == 800
    graph('in-flight', 'The same 100 calls a second: at 5 ms each about half a call is in progress at once; at 4 s each, '
          '400 are, each holding its resources: 800 times as much, from slowness alone', f"""
      t [label="100 calls a second", fillcolor="{FILL['client']}"];
      f [label="5 ms each\\n100 x 0.005 s = {fast} in progress", fillcolor="{FILL['ok']}"];
      sl [label="4 s each\\n100 x 4 s = {slow:.0f} in progress\\neach holding a slot, memory, a connection", fillcolor="{FILL['bad']}"];
      x [label="{slow / fast:.0f} times the resources,\\nsame traffic"];
      t -> f; t -> sl; sl -> x;""")


RETRIES, BASE_MS = 2, 50


def retry_waits(retries=RETRIES, base_ms=BASE_MS):
    """withRetry: wait base * 2^i (plus up to as much again in jitter) before retry i+1."""
    return [base_ms * 2 ** i for i in range(retries)]


def retry_layers():
    assert retry_waits() == [50, 100] and RETRIES + 1 == 3
    assert 3 ** 3 == 27                       # three layers, three attempts each
    graph('retry-layers', 'Three layers that each try three times turn one failure into 27 calls at the bottom; notifications '
          'makes at most 3 quick attempts, waiting about 50 ms then 100 ms plus jitter, and leaves the rest to the stream, '
          'minutes later', f"""
      subgraph cluster_bad {{ label="every layer retries 3 times"; fontname="{FONT}"; color="#dc2626";
        a [label="layer 1: 3 attempts"]; b [label="layer 2: 3 x 3 = 9"]; c [label="bottom: 3 x 3 x 3 = 27 calls", fillcolor="{FILL['bad']}"];
        a -> b -> c; }}
      subgraph cluster_ok {{ label="notifications"; fontname="{FONT}"; color="#16a34a";
        t1 [label="attempt 1"]; t2 [label="attempt 2\\nafter {retry_waits()[0]} ms + jitter"];
        t3 [label="attempt 3\\nafter {retry_waits()[1]} ms + jitter"];
        st [label="still failing: not acked,\\nthe stream retries minutes later", fillcolor="{FILL['cache']}"];
        t1 -> t2 -> t3 -> st; }}""", rankdir='TB')


FAILS_TO_OPEN, WINDOW_S, COOL_S = 5, 10, 15


def run_breaker(timeline):
    """The breaker from part 2, in seconds. timeline: (t, api_ok). Returns (t, state_before, outcome) per call."""
    state, failures, opened_at, out = 'closed', [], 0, []
    for t, api_ok in timeline:
        before = state
        if state == 'open':
            if t - opened_at < COOL_S:
                out.append((t, before, 'fails at once'))
                continue
            state = 'half-open'
        if api_ok:
            state, failures = 'closed', []
            out.append((t, before, 'ok'))
        else:
            failures = [f for f in failures if t - f < WINDOW_S] + [t]
            if state == 'half-open' or len(failures) >= FAILS_TO_OPEN:
                state, opened_at = 'open', t
            out.append((t, before, 'failed'))
    return out, state


def breaker():
    tl = [(0, True), (1, False), (2, False), (3, False), (4, False), (5, False),   # fifth failure at 5 s opens it
          (8, False), (19, False), (21, False), (36, True), (37, True)]
    out, end = run_breaker(tl)
    assert [o for _, _, o in out[1:6]] == ['failed'] * 5
    assert out[6] == (8, 'open', 'fails at once')           # inside the 15 s cool-down
    assert out[7] == (19, 'open', 'fails at once')          # 14 s after opening: still cooling down
    assert out[8] == (21, 'open', 'failed')                 # cool-down over: one trial, it fails, open again
    assert out[9] == (36, 'open', 'ok') and end == 'closed'  # 15 s later the trial works: closed
    graph('breaker', 'A breaker over a minute: closed while calls work; the fifth failure within 10 s opens it at 5 s; '
          'calls fail at once until 20 s; the trial at 21 s fails, so open again; the trial at 36 s works and it closes',
          f"""
      c [label="closed\\n0 s: ok\\n1-5 s: 5 failures", fillcolor="{FILL['ok']}"];
      o [label="open at 5 s\\n8 s, 19 s: fail at once,\\nno network", fillcolor="{FILL['bad']}"];
      h [label="half-open at 21 s\\none trial call: fails"];
      o2 [label="open again at 21 s\\nfor {COOL_S} s", fillcolor="{FILL['bad']}"];
      h2 [label="half-open at 36 s\\none trial call: works"];
      c2 [label="closed\\n37 s: ok", fillcolor="{FILL['ok']}"];
      c -> o [label="{FAILS_TO_OPEN} in {WINDOW_S} s"]; o -> h [label="{COOL_S} s cool-down"]; h -> o2; o2 -> h2; h2 -> c2;""")


def failures_counted(attempts_per_message, retries_inside_breaker):
    """One failed message: the breaker sees one failure if retries are inside it, one per attempt if outside."""
    return 1 if retries_inside_breaker else attempts_per_message


def call_layers():
    assert failures_counted(RETRIES + 1, True) == 1 and failures_counted(RETRIES + 1, False) == 3
    graph('call-layers', 'One call to GetDish from the outside in: the 10-minute name cache, then the breaker, then up to '
          '3 attempts, each with a 300 ms deadline; if all fail, the name is null and the text is worded without it; '
          'retries inside the breaker count as one failure, outside they would count as three', f"""
      cache [label="10-minute dish-name cache\\nhit: no call at all", fillcolor="{FILL['cache']}"];
      br [label="breaker.run(...)\\none failed message = {failures_counted(3, True)} failure", fillcolor="{FILL['lb']}"];
      rt [label="withRetry: up to {RETRIES + 1} attempts\\n(outside the breaker they'd count as {failures_counted(3, False)})"];
      un [label="unary(GetDish, 300 ms deadline,\\nservice token)"];
      api [label="the API", fillcolor="{FILL['svc']}"];
      fb [label="all failed: name = null\\n\\"Your order 42 is ready\\"", fillcolor="{FILL['ok']}"];
      cache -> br [label="miss"]; br -> rt -> un -> api; br -> fb [style=dashed, label="fails"];""", rankdir='TB')


def check_service_token(tok, scope):
    """The API's requireService, as outcomes."""
    if tok is None or tok.get('key') != 'notifications' or tok.get('expired') or tok.get('aud') != 'mama-put-api':
        return 'UNAUTHENTICATED'
    return 'OK' if scope in tok['scopes'] else 'PERMISSION_DENIED'


def service_token():
    good = {'key': 'notifications', 'aud': 'mama-put-api', 'scopes': {'customers:read-contact', 'menu:read'}}
    assert check_service_token(None, 'customers:read-contact') == 'UNAUTHENTICATED'
    assert check_service_token({**good, 'key': 'stranger'}, 'customers:read-contact') == 'UNAUTHENTICATED'
    assert check_service_token({**good, 'expired': True}, 'customers:read-contact') == 'UNAUTHENTICATED'
    assert check_service_token({**good, 'scopes': {'menu:read'}}, 'customers:read-contact') == 'PERMISSION_DENIED'
    assert check_service_token(good, 'customers:read-contact') == 'OK'
    graph('service-token', 'A service token checked: notifications signs a 2-minute ES256 token with its private key; the '
          'API picks the public key by issuer, verifies, then checks the scope; no token, a wrong key or an expired one '
          'gives UNAUTHENTICATED, a missing scope PERMISSION_DENIED, and a good token gets the contact', f"""
      sign [label="notifications signs with its PRIVATE key\\niss notifications, aud mama-put-api\\nscope customers:read-contact, 2 min\\n(reused for 90 s)", fillcolor="{FILL['client']}"];
      pick [label="API: read iss only to pick\\nnotifications' PUBLIC key", fillcolor="{FILL['lb']}"];
      ver [label="jwtVerify: signature, issuer,\\naudience, ES256, not expired"];
      un [label="UNAUTHENTICATED\\nno token, wrong key, expired", fillcolor="{FILL['bad']}"];
      sc [label="scope customers:read-contact?"];
      pd [label="PERMISSION_DENIED", fillcolor="{FILL['bad']}"];
      ok [label="the contact; logged:\\nnotifications read customer 7", fillcolor="{FILL['ok']}"];
      sign -> pick -> ver -> sc -> ok [label="yes"]; ver -> un [label="fails"]; sc -> pd [label="no"];""", rankdir='TB')


# ---------------------------------------------------------------- 27 observability

REDACT_KEYS = {'authorization', 'cookie', 'x-paystack-signature', 'password', 'refreshToken', 'accessToken',
               'email', 'phone'}


def redact_fields(obj):
    """pino's redact, for the paths in createLogger: matching keys become [hidden] at any depth we use."""
    return {k: ('[hidden]' if k in REDACT_KEYS else redact_fields(v) if isinstance(v, dict) else v)
            for k, v in obj.items()}


def redact():
    out = redact_fields({'orderId': '42', 'result': 'paid', 'req': {'headers': {'authorization': 'Bearer eyJ...'}},
                         'user': {'password': 'x', 'email': 'ada@test.example'}})
    assert out['orderId'] == '42' and out['result'] == 'paid'
    assert out['req']['headers']['authorization'] == out['user']['password'] == out['user']['email'] == '[hidden]'
    graph('redact', 'A log call with an order id, a result, an authorization header, a password and an email; the line '
          'that comes out is JSON with level, time, service and reqId added, the id and result kept, and the three '
          'secrets and personal details replaced with [hidden]', f"""
      call [label="req.log.info({{ orderId: 42, result: paid,\\nauthorization, password, email }})", fillcolor="{FILL['client']}"];
      lg [label="createLogger(\\"api\\")\\nbase: service, isoTime, redact", fillcolor="{FILL['lb']}"];
      line [label="{{\\"level\\":30, \\"time\\":..., \\"service\\":\\"api\\", \\"reqId\\":\\"9f1c...\\",\\n\\"orderId\\":\\"42\\", \\"result\\":\\"paid\\",\\nauthorization, password, email: \\"[hidden]\\"}}", fillcolor="{FILL['ok']}"];
      out [label="standard output\\n(the platform collects it)", fillcolor="{FILL['cache']}"];
      call -> lg -> line -> out;""", rankdir='TB')


def one_id():
    hops = [('webhook', 'X-Request-Id header'), ('outbox row', 'correlationId'), ('events:orders', 'envelope'),
            ('notifications', 'logs with it'), ('GetContact', 'gRPC metadata x-request-id')]
    assert len(hops) == 5
    nodes = '\n'.join(f'h{i} [label="{a}\\n{b}"];' for i, (a, b) in enumerate(hops))
    graph('one-id', 'One request id, 9f1c, crosses every hop of a payment: a header on the webhook, correlationId in the '
          'outbox and the event envelope, notifications\' logs, and gRPC metadata back to the API; one search finds every line',
          nodes + '\n' + ' -> '.join(f'h{i}' for i in range(len(hops))) + ';\n'
          f'search [label="search reqId = 9f1c\\nevery line, every service", fillcolor="{FILL["ok"]}"];\n'
          f'h{len(hops) - 1} -> search [style=dashed];')


def series(urls, use_pattern):
    return {re.sub(r'/\d+$', '/:id', u) if use_pattern else u for u in urls}


def cardinality():
    two = ['/v2/orders/42', '/v2/orders/43']
    assert series(two, True) == {'/v2/orders/:id'} and len(series(two, False)) == 2
    day = [f'/v2/orders/{i}' for i in range(1, 10_001)]
    assert len(series(day, True)) == 1 and len(series(day, False)) == 10_000
    graph('cardinality', 'Two requests labelled with the route pattern make one series; labelled with the real URL they '
          'make two, and a day of 10,000 orders makes 10,000 series that never go away', f"""
      r [label="GET /v2/orders/42\\nGET /v2/orders/43", fillcolor="{FILL['client']}"];
      good [label="route=\\"/v2/orders/:id\\"\\n1 series, all day", fillcolor="{FILL['ok']}"];
      bad [label="route=\\"/v2/orders/42\\", \\"/v2/orders/43\\"...\\n2 series now, 10,000 after a day", fillcolor="{FILL['bad']}"];
      r -> good [label="pattern"]; r -> bad [label="real URL"];""")


def p95_of(durations, q=0.95):
    """The time that q of the requests were at or below (nearest-rank)."""
    d = sorted(durations)
    return d[max(0, int(-(-q * len(d) // 1)) - 1)]


def p95():
    reqs = [40] * 940 + [2000] * 60
    avg = sum(reqs) / len(reqs)
    assert round(avg, 1) == 157.6 and p95_of(reqs) == 2000
    graph('p95', 'Of 1,000 requests, 940 take 40 ms and 60 take 2 s: the average, about 158 ms, looks fine; the p95 is '
          '2 s, because 6 customers in every 100 waited 2 seconds', f"""
      a [label="940 requests: 40 ms", fillcolor="{FILL['ok']}"];
      b [label="60 requests: 2,000 ms", fillcolor="{FILL['bad']}"];
      avg [label="average: (940 x 40 + 60 x 2,000) / 1,000\\n= {avg:.1f} ms, looks fine", fillcolor="{FILL['client']}"];
      pc [label="p95 = {p95_of(reqs):,} ms\\n6 in every 100 wait 2 s", fillcolor="{FILL['cache']}"];
      a -> avg; b -> avg; a -> pc; b -> pc;""")


TRACE = {'webhook': (48, {'pg select': 2, 'pg transaction': 9, 'redis publish': 1}),
         'relay': (3, {}),
         'handle order.paid': (412, {'GetContact': 6, 'GetDish': 3, 'email POST': 398})}


def trace_pic():
    for name, (total, kids) in TRACE.items():
        assert sum(kids.values()) <= total, name             # children fit inside their parent
    slow = max(((k, v) for _, (_, ks) in TRACE.items() for k, v in ks.items()), key=lambda kv: kv[1])
    assert slow == ('email POST', 398)
    graph('trace', 'One payment\'s trace: the webhook 48 ms (Postgres and Redis 12 ms of it), the relay 3 ms, and '
          'handling order.paid 412 ms, of which GetContact 6 ms, GetDish 3 ms and the email provider 398 ms, the slow step',
          f"""
      w [label="POST /webhooks/paystack  [api]  48 ms\\npg 2 ms, transaction 9 ms, redis 1 ms"];
      r [label="outbox relay: publish order.paid  [api-worker]  3 ms"];
      h [label="handle order.paid  [notifications]  412 ms", fillcolor="{FILL['lb']}"];
      c [label="GetContact  6 ms\\n(API handler 4 ms, pg 1 ms)"];
      d [label="GetDish  3 ms"];
      e [label="POST email-provider  398 ms\\nthere it is", fillcolor="{FILL['bad']}"];
      w -> r -> h; h -> c; h -> d; h -> e;""", rankdir='TB')


# ---------------------------------------------------------------- 28 production config and Docker

def load_config(env):
    """loadConfig's checks that the lesson shows: names and problems only, never values."""
    issues = []
    if 'JWT_SECRET' not in env:
        issues.append(('JWT_SECRET', 'Invalid input: expected string, received undefined'))
    key = env.get('PAYSTACK_SECRET_KEY', '')
    if env.get('NODE_ENV') == 'production' and key.startswith('sk_test_'):
        issues.append(('PAYSTACK_SECRET_KEY', 'is a TEST key in production'))
    return issues


def config_check():
    env = {'NODE_ENV': 'production', 'PAYSTACK_SECRET_KEY': 'sk_test_abc123'}
    issues = load_config(env)
    assert [n for n, _ in issues] == ['JWT_SECRET', 'PAYSTACK_SECRET_KEY']
    assert not any('sk_test_abc123' in m for _, m in issues)          # never print the value
    assert load_config({'NODE_ENV': 'development', 'JWT_SECRET': 'x' * 32, 'PAYSTACK_SECRET_KEY': 'sk_test_1'}) == []
    lines = '\\n'.join(f'{n}: {m}' for n, m in issues).replace('"', '\\"')
    graph('config-check', 'An environment in production with no JWT_SECRET and a test Paystack key: the schema finds the '
          'missing secret, superRefine finds the test key, and the API prints both names and problems, never the '
          'values, and exits with code 1', f"""
      env [label="environment\\nNODE_ENV=production\\nPAYSTACK_SECRET_KEY=sk_test_...\\n(no JWT_SECRET)", fillcolor="{FILL['client']}"];
      sch [label="Config.safeParse(env)\\nschema + superRefine", fillcolor="{FILL['lb']}"];
      out [label="Mama Put API can't start:\\n{lines}", fillcolor="{FILL['bad']}"];
      ex [label="process.exit(1)\\nbefore any request"];
      env -> sch -> out -> ex;""", rankdir='TB')


def health_answers(pg, queue, cache, shutting_down=False):
    live = 200                                           # liveness checks no dependencies
    ready = 503 if shutting_down or not (pg and queue) else 200   # the cache is not required
    return live, ready


def health():
    cases = [('all up', (True, True, True)), ('Postgres down', (False, True, True)),
             ('queue Redis down', (True, False, True)), ('cache Redis down', (True, True, False))]
    got = {name: health_answers(*c) for name, c in cases}
    assert got == {'all up': (200, 200), 'Postgres down': (200, 503), 'queue Redis down': (200, 503),
                   'cache Redis down': (200, 200)}
    assert health_answers(True, True, True, shutting_down=True) == (200, 503)
    rows = ''.join(f'<tr><td align="left">{n}</td><td>{l}</td><td bgcolor="{FILL["ok"] if r == 200 else FILL["bad"]}">{r}</td></tr>'
                   for n, (l, r) in list(got.items()) + [('shutting down', health_answers(True, True, True, True))])
    graph('health', 'Liveness stays 200 whatever the dependencies do; readiness is 503 when Postgres or the queue Redis is '
          'down, or while shutting down, and stays 200 when only the cache Redis is down', f"""
      t [shape=plaintext, style="", label=<<table border="0" cellborder="1" cellspacing="0" cellpadding="6">
        <tr><td><b>what's wrong</b></td><td><b>/health/live</b></td><td><b>/health/ready</b></td></tr>{rows}
        <tr><td colspan="3">live fails: the platform restarts it. ready fails: it gets no traffic.</td></tr></table>>];""")


SHUTDOWN_WAIT_S, SHUTDOWN_DEADLINE_S, COMPOSE_GRACE_S, DOCKER_DEFAULT_GRACE_S = 5, 20, 30, 10


def shutdown():
    assert SHUTDOWN_WAIT_S < SHUTDOWN_DEADLINE_S < COMPOSE_GRACE_S
    assert DOCKER_DEFAULT_GRACE_S < SHUTDOWN_DEADLINE_S                # why Compose raises it
    graph('shutdown', f'A polite shutdown: SIGTERM turns readiness to 503; {SHUTDOWN_WAIT_S} s of still answering; stop '
          f'listening, end streams, finish HTTP and gRPC calls; close Redis and Postgres; exit. The API\'s own deadline '
          f'is {SHUTDOWN_DEADLINE_S} s, inside Compose\'s {COMPOSE_GRACE_S} s; Docker\'s default {DOCKER_DEFAULT_GRACE_S} s '
          'would be too short', f"""
      a [label="0 s: SIGTERM\\nreadiness now 503", fillcolor="{FILL['client']}"];
      b [label="0-{SHUTDOWN_WAIT_S} s: still answering\\nthe proxy notices, moves traffic"];
      c [label="stop listening, close idle connections,\\nend SSE streams, gRPC tryShutdown"];
      d [label="in-flight HTTP and gRPC calls finish"];
      e [label="close both Redis clients and the pool\\nexit 0", fillcolor="{FILL['ok']}"];
      f [label="{SHUTDOWN_DEADLINE_S} s: our deadline, exit 1 anyway\\n{COMPOSE_GRACE_S} s: Compose's kill", fillcolor="{FILL['bad']}"];
      a -> b -> c -> d -> e; d -> f [style=dashed, label="if something hangs"];""", rankdir='TB')


ROLES = {'migrator': {'mama_put': {'CREATE', 'ALTER', 'DROP', 'SELECT', 'INSERT', 'UPDATE', 'DELETE'}},
         'mama_put_app': {'mama_put': {'SELECT', 'INSERT', 'UPDATE', 'DELETE'}},
         'notifications': {'mama_put_notifications': {'CREATE', 'ALTER', 'DROP', 'SELECT', 'INSERT', 'UPDATE', 'DELETE'}}}


def db_users():
    assert 'DROP' not in ROLES['mama_put_app']['mama_put']
    assert 'mama_put' not in ROLES['notifications']
    graph('db-users', 'Three database users: migrator owns mama_put and runs migrations; mama_put_app, used by the API '
          'and worker, can only read and write rows; notifications owns its own database and can\'t connect to mama_put',
          f"""
      m [label="migrator\\nCREATE, ALTER, DROP\\n(migrations only)", fillcolor="{FILL['cache']}"];
      a [label="mama_put_app\\nSELECT, INSERT, UPDATE, DELETE\\n(api, worker)", fillcolor="{FILL['ok']}"];
      n [label="notifications\\nowns its own database"];
      d1 [label="mama_put", shape=cylinder, fillcolor="{FILL['db']}"];
      d2 [label="mama_put_notifications", shape=cylinder, fillcolor="{FILL['db']}"];
      m -> d1 [label="owns"]; a -> d1 [label="rows only"]; n -> d2 [label="owns"];
      n -> d1 [label="can't connect", style=dotted, color="#dc2626", fontcolor="#dc2626"];""")


DOCKER_STEPS = [('FROM node:24-slim', set()), ('COPY package.json files', {'package.json'}),
                ('RUN npm ci --omit=dev', set()), ('COPY proto, contracts, api', {'src'})]


def rebuilt(changed):
    """Docker reuses each step from the cache until the first step whose inputs changed; everything after reruns."""
    for i, (_, inputs) in enumerate(DOCKER_STEPS):
        if inputs & changed:
            return [n for n, _ in DOCKER_STEPS[i:]]
    return []


def docker_cache():
    assert rebuilt({'src'}) == ['COPY proto, contracts, api']                        # code change: seconds
    assert rebuilt({'package.json'}) == ['COPY package.json files', 'RUN npm ci --omit=dev', 'COPY proto, contracts, api']
    nodes = '\n'.join(f's{i} [label="{n}"];' for i, (n, _) in enumerate(DOCKER_STEPS))
    graph('docker-cache', 'The Dockerfile\'s steps in order; when only the code changes, every step up to npm ci comes from '
          'the cache and only the last copy runs again; when a package.json changes, npm ci runs again too', nodes + f"""
      s0 -> s1 -> s2 -> s3;
      code [label="only code changed:\\nreruns just the last step", fillcolor="{FILL['ok']}"];
      pkg [label="a package.json changed:\\nnpm ci runs again (minutes)", fillcolor="{FILL['cache']}"];
      s3 -> code [style=dashed]; s1 -> pkg [style=dashed];""", rankdir='TB')


COMPOSE_PORTS = {'gateway': ['127.0.0.1:8080:8080'], 'jaeger': ['127.0.0.1:16686:16686'],
                 'prometheus': ['127.0.0.1:9090:9090']}
COMPOSE_DEPENDS = {'migrate': ['postgres'], 'api': ['migrate', 'queue-redis'], 'worker': ['migrate'],
                   'notifications': ['queue-redis'], 'gateway': ['api', 'notifications', 'queue-redis']}


def compose():
    assert all(p.startswith('127.0.0.1:') for ps in COMPOSE_PORTS.values() for p in ps)
    for internal in ('postgres', 'queue-redis', 'cache-redis', 'api', 'notifications', 'worker', 'migrate'):
        assert internal not in COMPOSE_PORTS                       # since the gateway lesson, only the gateway is a door
    assert all(not p.endswith((':3000', ':50051', ':9464', ':9465')) for ps in COMPOSE_PORTS.values() for p in ps)
    graph('compose', 'Mama Put in Compose: postgres healthy, then migrate runs and exits 0, then api and worker; '
          'notifications waits for the queue Redis and calls api:50051; the gateway sends requests to api:3000 and '
          'notifications:3100; only the gateway\'s 8080 and the two dashboards are published, on 127.0.0.1', f"""
      subgraph cluster_net {{ label="Compose's internal network"; fontname="{FONT}"; color="#9ca3af";
        pg [label="postgres\\n(healthy)", shape=cylinder, fillcolor="{FILL['db']}"];
        qr [label="queue-redis", fillcolor="{FILL['cache']}"]; cr [label="cache-redis", fillcolor="{FILL['cache']}"];
        mg [label="migrate\\nas migrator, exits 0", fillcolor="{FILL['client']}"];
        api [label="api\\n3000, gRPC 50051, metrics 9464"]; wk [label="worker"];
        nt [label="notifications\\n3100, metrics 9465"]; jg [label="jaeger"]; pr [label="prometheus"];
        gw [label="gateway :8080\\nthe one front door", fillcolor="{FILL['lb']}"];
        pg -> mg -> api; mg -> wk; qr -> api; qr -> nt; nt -> api [label="api:50051"]; api -> cr [style=dotted];
        gw -> api [label="api:3000"]; gw -> nt [label="notifications:3100"]; }}
      out [label="published on 127.0.0.1:\\n8080 (gateway), 16686, 9090", fillcolor="{FILL['ok']}"];
      gw -> out; jg -> out; pr -> out;""", rankdir='TB')


# ---------------------------------------------------------------- 29 CI and deployment

CI_JOBS = {'check': {'needs': None, 'on': 'every PR and push to main', 'perms': {'contents: read'}},
           'images': {'needs': 'check', 'on': 'main only', 'perms': {'contents: read', 'packages: write'}},
           'deploy': {'needs': 'images', 'on': 'main only', 'perms': set(), 'environment': 'production'}}


def ci_pipeline():
    assert CI_JOBS['check']['perms'] == {'contents: read'}                     # least privilege
    assert [j for j, v in CI_JOBS.items() if 'packages: write' in v['perms']] == ['images']
    assert CI_JOBS['images']['needs'] == 'check' and CI_JOBS['deploy']['needs'] == 'images'
    graph('ci-pipeline', 'ci.yml: every pull request and push to main runs check with read-only permission; on main, if '
          'check passed, images builds api and notifications in parallel and pushes them tagged by commit; then deploy, in '
          'the production environment', f"""
      trig [label="pull request, or push to main", fillcolor="{FILL['client']}"];
      chk [label="check  (contents: read)\\ntsc --noEmit, fast tests,\\nintegration tests on Postgres + 2 Redis,\\nOpenAPI diff, npm audit", fillcolor="{FILL['lb']}"];
      im1 [label="images: api\\nghcr.io/.../api:<sha>"]; im2 [label="images: notifications\\nghcr.io/.../notifications:<sha>"];
      dep [label="deploy  (environment: production)\\napproval, SSH, deploy.sh <sha>\\n(part 2)", fillcolor="{FILL['ok']}"];
      trig -> chk; chk -> im1 [label="main only,\\nneeds: check"]; chk -> im2; im1 -> dep; im2 -> dep;""", rankdir='TB')


def image_tags():
    commits = ['a1f', 'b2c', 'c3d']
    registry = {f'api:{c}' for c in commits}
    latest_history = commits[:]                 # latest pointed at each in turn; only the last survives
    assert f'api:{commits[-2]}' in registry and latest_history[-1] == 'c3d'
    graph('image-tags', 'Three merges, three images tagged a1f, b2c and c3d, all kept; rolling back from c3d means deploying '
          'b2c, which still exists; latest only ever points at the newest, so the previous latest is gone', f"""
      a [label="merge a1f\\napi:a1f"]; b [label="merge b2c\\napi:b2c", fillcolor="{FILL['ok']}"];
      c [label="merge c3d\\napi:c3d (bad)", fillcolor="{FILL['bad']}"];
      a -> b -> c; c -> b [label="roll back: deploy.sh b2c", style=dashed, constraint=false];
      l [label="latest: a1f, then b2c, then c3d\\nthe previous latest is gone", fillcolor="{FILL['client']}"];
      c -> l [style=dotted];""")


FIREWALL = {22, 80, 443}
PUBLISHED_PROD = {'caddy': {80, 443}}
TRUST_PROXY_HOPS = {'gateway': 1, 'api': 2}          # Caddy in front of the gateway; Caddy and the gateway in front of the API


def production():
    assert set().union(*PUBLISHED_PROD.values()) | {22} == FIREWALL
    assert TRUST_PROXY_HOPS['api'] == TRUST_PROXY_HOPS['gateway'] + 1
    graph('production', 'On the server: the firewall lets in 22, 80 and 443; Caddy takes 80 and 443, gets the certificate, and '
          'shares requests between two gateway copies, checking /health/ready every 2 s; the gateways send API requests to '
          'three API copies and the rest to notifications; nothing else has a published port', f"""
      net [label="the internet", fillcolor="{FILL['client']}"];
      fw [label="firewall: 22, 80, 443 only", fillcolor="{FILL['bad']}"];
      subgraph cluster_srv {{ label="the VPS"; fontname="{FONT}"; color="#9ca3af";
        caddy [label="Caddy :80 :443\\nHTTPS certificate, renewals", fillcolor="{FILL['lb']}"];
        gw [label="gateway, gateway-2 :8080\\n(not published)\\ntrust proxy 1", fillcolor="{FILL['lb']}"];
        api [label="api-1, api-2, api-3 :3000\\n(not published)\\ntrust proxy 2"]; nt [label="notifications:3100\\n(not published)"];
        rest [label="worker, Postgres + replica, both Redis,\\nMinIO, Jaeger, Prometheus\\n(no published ports)", fillcolor="{FILL['db']}"];
        caddy -> gw [label="least_conn\\nhealth_uri /health/ready, 2 s"]; gw -> api [label="fewest in flight"]; gw -> nt; api -> rest; }}
      net -> fw -> caddy;""", rankdir='TB')


DEPLOY_TRIES, DEPLOY_SLEEP_S = 30, 2


def deploy_outcome(ready_after_s):
    """deploy.sh: check readiness up to 30 times, 2 s apart; roll back if it never answers."""
    for i in range(DEPLOY_TRIES):
        if ready_after_s is not None and i * DEPLOY_SLEEP_S >= ready_after_s:
            return 'deployed'
    return 'rolled back'


def deploy_script():
    assert DEPLOY_TRIES * DEPLOY_SLEEP_S == 60
    assert deploy_outcome(8) == 'deployed' and deploy_outcome(None) == 'rolled back' and deploy_outcome(90) == 'rolled back'
    graph('deploy-script', 'deploy.sh: pull the new tag and run the migrations, stopping if they fail; replace api-1, api-2, '
          'api-3, then both gateways, one at a time, each waiting to be healthy; check the public /health/ready up to 30 '
          'times, 2 s apart; ready within 60 s replaces the worker and notifications and saves the tag; otherwise roll the '
          'old tag back the same way and fail the job', f"""
      pull [label="pull images for NEW_TAG\\nrun migrate (stop if it fails)", fillcolor="{FILL['client']}"];
      up [label="roll.sh: api-1, api-2, api-3,\\ngateway, gateway-2, one at a time"];
      chk [label="curl https://.../health/ready\\nup to {DEPLOY_TRIES} times, {DEPLOY_SLEEP_S} s apart", fillcolor="{FILL['lb']}"];
      ok [label="ready within {DEPLOY_TRIES * DEPLOY_SLEEP_S} s: worker, notifications,\\nsave NEW_TAG in .current-tag", fillcolor="{FILL['ok']}"];
      bad [label="never ready: roll OLD_TAG back\\nthe same way, exit 1", fillcolor="{FILL['bad']}"];
      pull -> up -> chk; chk -> ok [label="yes"]; chk -> bad [label="no"];""", rankdir='TB')


EC_PHASES = [  # (name, columns, versions running, what each version reads and writes)
    ('before', {'name'}, {'old': {'name'}}),
    ('1. expand', {'name', 'title'}, {'old': {'name'}, 'new': {'name', 'title'}}),
    ('2. move over', {'name', 'title'}, {'new': {'name', 'title'}, 'newer': {'title'}}),
    ('3. contract', {'title'}, {'newer': {'title'}}),
]


def expand_contract():
    for phase, cols, running in EC_PHASES:
        for version, needs in running.items():
            assert needs <= cols, (phase, version)            # every running version finds its columns
    assert not ({'name'} <= {'title'})                          # a one-step rename would break the old code
    graph('expand-contract', 'Renaming dishes.name to title in three deploys: expand adds title and the new code writes both '
          'and reads title while old code still uses name; move over stops writing name; contract drops name; every '
          'running version finds its columns at every step', f"""
      b [label="before\\ncolumns: name\\nold code: name"];
      e [label="1. expand\\ncolumns: name, title\\nold code: name\\nnew code: writes both, reads title", fillcolor="{FILL['ok']}"];
      m [label="2. move over\\ncolumns: name, title\\ncode stops writing name"];
      c [label="3. contract\\ncolumns: title\\nnothing uses name", fillcolor="{FILL['ok']}"];
      x [label="one step: RENAME COLUMN\\nold code and rollbacks break", fillcolor="{FILL['bad']}"];
      b -> e -> m -> c; b -> x [style=dashed];""")


# ---------------------------------------------------------------- 08 transactions and isolation (added 2026-12-10)

def restock_totals(start, adds):
    """Each tablet reads `start` and writes start + add; the last write wins."""
    return start + adds[-1]


def restock_changes(start, adds):
    """Each UPDATE adds to whatever is there when it gets the row lock."""
    for a in adds:
        start += a
    return start


def lost_restock():
    assert restock_totals(3, [10, 5]) == 8 and restock_totals(3, [5, 10]) == 13
    assert restock_changes(3, [10, 5]) == 18
    graph('lost-restock', 'Jollof has 3 portions; Tunde adds 10 and Kemi adds 5. Sent as totals, both read 3 and the last '
          'write wins: 8 (or 13). Sent as changes, the second update waits for the row lock and adds to 13: 18', f"""
      subgraph cluster_a {{ label="sent as totals (PATCH portionsLeft)"; fontname="{FONT}"; color="#dc2626";
        t1 [label="Tunde reads 3\\nsends 13"]; k1 [label="Kemi reads 3\\nsends 8"];
        r1 [label="pot shows {restock_totals(3, [10, 5])}\\n(really 18)", fillcolor="{FILL['bad']}"]; t1 -> k1 -> r1; }}
      subgraph cluster_b {{ label="sent as changes (POST restock)"; fontname="{FONT}"; color="#16a34a";
        t2 [label="Tunde: + 10\\n3 -> 13, holds the row lock"]; k2 [label="Kemi: + 5\\nwaits, then 13 -> 18"];
        r2 [label="pot shows {restock_changes(3, [10, 5])}", fillcolor="{FILL['ok']}"]; t2 -> k2 -> r2; }}""", rankdir='TB')


def edit_portions(original, edits, locked):
    """Portions taken by edits of one order. Without a lock every edit works from `original`."""
    taken, current = 0, original
    for q in edits:
        base = current if locked else original
        taken += q - base
        current = q
    return taken, current


def order_edit_lock():
    assert edit_portions(2, [3, 4], locked=False) == (3, 4)      # 1 + 2 taken, order ends at 4
    assert edit_portions(2, [3, 4], locked=True) == (2, 4)       # 1 + 1: matches 4 - 2
    graph('order-edit-lock', 'An order for 2 plates edited to 3 and to 4 at once: without a lock both read 2 and take 1 and 2, '
          '3 portions, though the order ends at 4 and needed 2; with FOR UPDATE the second waits, reads 3, takes 1: 2 in all',
          f"""
      subgraph cluster_a {{ label="no lock"; fontname="{FONT}"; color="#dc2626";
        a1 [label="edit to 3: reads 2, takes 1"]; a2 [label="edit to 4: reads 2, takes 2"];
        a3 [label="3 portions taken,\\norder ends at 4 (needed 2)", fillcolor="{FILL['bad']}"]; a1 -> a2 -> a3; }}
      subgraph cluster_b {{ label="SELECT ... FOR UPDATE"; fontname="{FONT}"; color="#16a34a";
        b1 [label="edit to 3: locks, reads 2, takes 1"]; b2 [label="edit to 4: waits, reads 3, takes 1"];
        b3 [label="2 portions taken,\\norder at 4: the books match", fillcolor="{FILL['ok']}"]; b1 -> b2 -> b3; }}""", rankdir='TB')


def summary_reads(level):
    """Three queries; order 13 commits after the first. Returns what each query sees of order 13."""
    committed_after_first = True
    seen = []
    for i in range(3):
        if level == 'read committed':
            seen.append(i > 0 and committed_after_first)    # each statement: latest committed
        else:
            seen.append(False)                               # one snapshot, from the first query
    return seen


def snapshot():
    assert summary_reads('read committed') == [False, True, True]       # the numbers disagree
    assert summary_reads('repeatable read') == [False, False, False]    # one moment
    graph('snapshot', 'The summary\'s three queries with order 13 committed after the first: at Read Committed the count '
          'misses it but takings and portions include it; at Repeatable Read all three see the first query\'s snapshot',
          f"""
      o [label="order 13 commits\\nafter query 1", fillcolor="{FILL['client']}"];
      subgraph cluster_rc {{ label="Read Committed"; fontname="{FONT}"; color="#dc2626";
        r1 [label="1. 12 orders waiting"]; r2 [label="2. takings include order 13"]; r3 [label="3. pot one plate lower"];
        r1 -> r2 -> r3; }}
      subgraph cluster_rr {{ label="Repeatable Read, read only"; fontname="{FONT}"; color="#16a34a";
        s1 [label="1. 12 orders waiting", fillcolor="{FILL['ok']}"]; s2 [label="2. takings without 13", fillcolor="{FILL['ok']}"];
        s3 [label="3. pot as at query 1", fillcolor="{FILL['ok']}"]; s1 -> s2 -> s3; }}
      o -> r2 [style=dashed]; o -> s2 [style=dotted, label="next summary"];""")


KITCHEN_LIMIT = 30


def place_both(waiting, orders, serializable):
    """Two orders that each read the load before either commits."""
    if not serializable:
        return waiting + sum(q for q in orders if waiting + q <= KITCHEN_LIMIT), ['placed', 'placed']
    first = orders[0]
    waiting += first                                     # Ada commits
    retry = 'placed' if waiting + orders[1] <= KITCHEN_LIMIT else 'kitchen-full'
    if retry == 'placed':
        waiting += orders[1]
    return waiting, ['placed', retry]


def write_skew():
    assert place_both(28, [2, 2], serializable=False) == (32, ['placed', 'placed'])
    assert place_both(28, [2, 2], serializable=True) == (30, ['placed', 'kitchen-full'])
    graph('write-skew', '28 plates waiting, limit 30: at Read Committed Ada and Bayo each count 28, add 2 to different rows, '
          'and 32 are waiting; at Serializable Bayo is refused with 40001, his retry counts 30, and he gets kitchen-full',
          f"""
      w [label="28 plates waiting, limit {KITCHEN_LIMIT}", fillcolor="{FILL['client']}"];
      subgraph cluster_rc {{ label="Read Committed"; fontname="{FONT}"; color="#dc2626";
        a [label="Ada counts 28, adds 2 jollof"]; b [label="Bayo counts 28, adds 2 rice"];
        bad [label="both commit: 32 waiting", fillcolor="{FILL['bad']}"]; a -> bad; b -> bad; }}
      subgraph cluster_s {{ label="Serializable"; fontname="{FONT}"; color="#16a34a";
        a2 [label="Ada counts 28, adds 2, commits"]; b2 [label="Bayo refused: 40001"];
        r [label="retry counts 30:\\nkitchen-full, 30 waiting", fillcolor="{FILL['ok']}"]; a2 -> b2 -> r; }}
      w -> a; w -> b; w -> a2;""", rankdir='TB')


def deadlocks(orders_a, orders_b):
    """Two transactions each lock their first row, then want their second. A cycle is a deadlock."""
    held = {orders_a[0]: 'A', orders_b[0]: 'B'} if orders_a[0] != orders_b[0] else {orders_a[0]: 'A'}
    if orders_a[0] == orders_b[0]:
        return False                                     # B waits before holding anything
    return held.get(orders_a[1]) == 'B' and held.get(orders_b[1]) == 'A'


def deadlock():
    assert deadlocks(['jollof', 'rice'], ['rice', 'jollof'])
    sort = lambda xs: sorted(xs, key={'jollof': 1, 'rice': 2}.get)
    assert not deadlocks(sort(['jollof', 'rice']), sort(['rice', 'jollof']))
    graph('deadlock', 'Opposite orders: Tunde holds jollof and wants rice, Kemi holds rice and wants jollof, a circle that '
          'Postgres breaks with 40P01 after a second; sorted by id, both want jollof first, so Kemi waits holding nothing',
          f"""
      subgraph cluster_a {{ label="opposite orders"; fontname="{FONT}"; color="#dc2626";
        T [label="Tunde's batch"]; K [label="Kemi's batch"];
        J [label="jollof row", fillcolor="{FILL['db']}"]; R [label="rice row", fillcolor="{FILL['db']}"];
        T -> J [label="holds"]; K -> R [label="holds"];
        T -> R [label="waits", color="#dc2626", fontcolor="#dc2626"]; K -> J [label="waits", color="#dc2626", fontcolor="#dc2626"]; }}
      subgraph cluster_b {{ label="sorted by dish id"; fontname="{FONT}"; color="#16a34a";
        T2 [label="Tunde: jollof, then rice"]; K2 [label="Kemi: waits at jollof,\\nholding nothing"];
        J2 [label="jollof row (id 1)", fillcolor="{FILL['db']}"];
        T2 -> J2 [label="holds"]; K2 -> J2 [label="waits"]; }}""")


# ---------------------------------------------------------------- 09 indexes and query plans (added 2026-12-10)

SEED_ROWS = 500_000


def seed_status(g):
    return {0: 'pending', 1: 'ready'}.get(g % 1000, 'collected')


def seeded():
    """(status, created_at as seconds ago -> stored as -g*30, id) for the seed script."""
    return [(seed_status(g), -g * 30, g) for g in range(1, SEED_ROWS + 1)]


def rows_read(rows, status, use_index, limit=21):
    """Rows the plan touches. An index on (status, created_at, id) jumps to one status, already in order."""
    if use_index:
        return min(limit, sum(1 for r in rows if r[0] == status)) if status else limit
    return len(rows)


def kitchen_plan():
    rows = seeded()
    pending = sum(1 for r in rows if r[0] == 'pending')
    assert pending == 500 and len(rows) - pending == 499_500
    assert rows_read(rows, 'pending', True) == 21 and rows_read(rows, 'pending', False) == SEED_ROWS
    graph('kitchen-plan', 'The kitchen\'s first page over 500,000 orders: with (status, created_at, id) an Index Scan reads '
          '21 entries and Limit takes them; without it a Seq Scan reads 500,000, removes 499,500, Sort waits for all 500 '
          'pending, and Limit takes 21', f"""
      subgraph cluster_a {{ label="with orders_status_created_id_idx"; fontname="{FONT}"; color="#16a34a";
        i1 [label="Index Scan\\nstatus = 'pending', in time order\\nactual rows=21", fillcolor="{FILL['ok']}"];
        l1 [label="Limit 21"]; i1 -> l1; }}
      subgraph cluster_b {{ label="without it"; fontname="{FONT}"; color="#dc2626";
        s2 [label="Seq Scan on orders\\nreads {SEED_ROWS:,}\\nRows Removed by Filter: {SEED_ROWS - pending:,}", fillcolor="{FILL['bad']}"];
        o2 [label="Sort (top-N heapsort)\\nwaits for all {pending}"]; l2 [label="Limit 21"]; s2 -> o2 -> l2; }}""",
          rankdir='TB')


def index_order():
    rows = seeded()
    by_status_then_time = sorted(rows)                        # (status, created_at, id)
    oldest_any = min(rows, key=lambda r: (r[1], r[2]))
    # the oldest overall is not at the front of the (status, ...) index: the front is the oldest *collected*
    assert by_status_then_time[0][0] == 'collected'
    sections = sorted({r[0] for r in rows})
    assert sections == ['collected', 'pending', 'ready']
    assert rows_read(rows, None, False) == SEED_ROWS and rows_read(rows, None, True) == 21
    graph('index-order', 'The (status, created_at, id) index holds three sections in time order: "pending, oldest first" '
          'reads 21 from one section; "any status, oldest first" needs the oldest of all three, so Postgres reads all '
          '500,000 and sorts; a (created_at, id) index is one list in time order and reads 21', f"""
      subgraph cluster_a {{ label="(status, created_at, id)"; fontname="{FONT}"; color="#9ca3af";
        c [label="collected ... (time order)"]; p [label="pending ... (time order)", fillcolor="{FILL['ok']}"];
        r [label="ready ... (time order)"]; c -> p -> r [style=invis]; }}
      q1 [label="pending, oldest first:\\nread 21 from one section", fillcolor="{FILL['ok']}"];
      q2 [label="any status, oldest first:\\nread {SEED_ROWS:,} and sort", fillcolor="{FILL['bad']}"];
      n [label="(created_at, id):\\none list in time order, read 21", fillcolor="{FILL['ok']}"];
      q1 -> p; q2 -> c; q2 -> p; q2 -> r; q2 -> n [style=dashed, label="fix"];""")


def concurrently():
    plain = {'writes_wait': True, 'in_transaction_ok': True, 'table_passes': 1}
    conc = {'writes_wait': False, 'in_transaction_ok': False, 'table_passes': 2}
    assert plain['writes_wait'] and not conc['writes_wait'] and not conc['in_transaction_ok']
    graph('concurrently', 'A plain CREATE INDEX blocks writes for the whole build, so three orders wait; CREATE INDEX '
          'CONCURRENTLY reads the table twice and waits for older transactions while the same orders go straight in',
          f"""
      subgraph cluster_a {{ label="CREATE INDEX"; fontname="{FONT}"; color="#dc2626";
        b1 [label="build: one pass, table locked against writes"]; w1 [label="3 orders wait\\nuntil it ends", fillcolor="{FILL['bad']}"];
        b1 -> w1; }}
      subgraph cluster_b {{ label="CREATE INDEX CONCURRENTLY"; fontname="{FONT}"; color="#16a34a";
        c1 [label="pass 1: build from the table"]; c2 [label="pass 2: add rows written meanwhile"];
        c3 [label="wait for older transactions,\\nmark the index valid"]; w2 [label="3 orders go straight in", fillcolor="{FILL['ok']}"];
        c1 -> c2 -> c3; c1 -> w2 [style=dashed]; }}
      note [label="no BEGIN, one statement per file:\\n-- migrate: no-transaction", fillcolor="{FILL['cache']}"];
      c3 -> note [style=dotted];""", rankdir='TB')


ORDER_INDEXES = ['orders_pkey', 'orders_dish_id_idx', 'orders_status_created_id_idx', 'orders_created_id_idx']


def index_cost():
    writes = 1 + len(ORDER_INDEXES)
    assert writes == 5
    nodes = '\n'.join(f'i{k} [label="{n}", fillcolor="{FILL["cache"]}"];' for k, n in enumerate(ORDER_INDEXES))
    graph('index-cost', 'One order writes the row and one entry in each of the four indexes on orders: five writes; '
          'dishes_price_idx was used 0 times, because the 50-dish table\'s one page is cheaper to read than the index '
          'and then the table', nodes + f"""
      ins [label="INSERT one order", fillcolor="{FILL['client']}"];
      row [label="the row in orders", fillcolor="{FILL['db']}"];
      ins -> row; """ + ' '.join(f'ins -> i{k};' for k in range(len(ORDER_INDEXES))) + f"""
      tot [label="{writes} writes for 1 order"]; row -> tot [style=invis];
      d [label="dishes_price_idx: times_used = 0\\n50 dishes fit in one page:\\nSeq Scan is cheaper", fillcolor="{FILL['bad']}"];""",
          rankdir='TB')


def trigrams(word):
    """pg_trgm: lower case, two spaces before each word, one after, then every run of three."""
    w = '  ' + word.lower() + ' '
    return [w[i:i + 3] for i in range(len(w) - 2)]


def pattern_trigrams(inner):
    """For LIKE '%inner%', only the trigrams fully inside the literal text."""
    t = inner.lower()
    return [t[i:i + 3] for i in range(len(t) - 2)]


def trigram():
    assert trigrams('egusi') == ['  e', ' eg', 'egu', 'gus', 'usi', 'si ']
    q = pattern_trigrams('egusi')
    assert q == ['egu', 'gus', 'usi']
    name = 'Pounded yam and egusi'
    have = {t for w in name.split() for t in trigrams(w)}
    assert set(q) <= have and 'egusi' in name.lower()
    tri = ', '.join(f"'{t}'" for t in trigrams('egusi')).replace(' ', '␣').replace(',␣', ', ')
    graph('trigram', 'Searching %egusi% with a trigram index: the pattern gives egu, gus and usi; the word egusi in "Pounded '
          'yam and egusi" gives six trigrams including those three; the index finds names holding all three, then each '
          'is rechecked against the real pattern', f"""
      p [label="ILIKE '%egusi%'\\npattern trigrams: {', '.join(q)}", fillcolor="{FILL['client']}"];
      n [label="\\"Pounded yam and egusi\\"\\negusi -> {tri}"];
      ix [label="GIN trigram index:\\nnames holding egu AND gus AND usi", fillcolor="{FILL['cache']}"];
      rc [label="recheck each candidate\\nagainst '%egusi%'", fillcolor="{FILL['ok']}"];
      p -> ix; n -> ix [style=dashed, label="indexed"]; ix -> rc;""", rankdir='TB')


# ---------------------------------------------------------------- 18 background jobs 3: a scheduler you can trust (added 2026-12-10)

from datetime import datetime, timedelta, timezone  # noqa: E402
from zoneinfo import ZoneInfo  # noqa: E402

LAGOS = ZoneInfo('Africa/Lagos')


def cron_fires_at(hour, zone):
    """'0 <hour> * * *' evaluated in `zone`, returned as Lagos wall-clock hour on 10 Dec 2026."""
    local = datetime(2026, 12, 10, hour, 0, tzinfo=zone)
    return local.astimezone(LAGOS).hour


def cron_tz():
    assert cron_fires_at(6, LAGOS) == 6                       # laptop in Lagos
    assert cron_fires_at(6, timezone.utc) == 7                # container on UTC: an hour late
    assert LAGOS.utcoffset(datetime(2026, 6, 1)) == LAGOS.utcoffset(datetime(2026, 12, 1)) == timedelta(hours=1)
    graph('cron-tz', 'The same pattern 0 6 * * * in three places: a laptop set to Lagos time runs it at 06:00 Lagos; a '
          'container on UTC runs it at 06:00 UTC, which is 07:00 in Lagos; with tz: Africa/Lagos it runs at 06:00 Lagos '
          'everywhere', f"""
      p [label="pattern: 0 6 * * *\\n(minute 0, hour 6, every day)", fillcolor="{FILL['client']}"];
      a [label="your laptop (Lagos time)\\nruns 06:00 Lagos", fillcolor="{FILL['ok']}"];
      b [label="Docker container (UTC)\\nruns 06:00 UTC = {cron_fires_at(6, timezone.utc):02d}:00 Lagos", fillcolor="{FILL['bad']}"];
      c [label="tz: \\"Africa/Lagos\\"\\nruns 06:00 Lagos on any machine", fillcolor="{FILL['ok']}"];
      p -> a; p -> b; p -> c [label="say the zone"];""", rankdir='TB')


def claim(runs, task, slot, worker, now, lease_min=30):
    """INSERT ... ON CONFLICT (task, slot) DO UPDATE ... WHERE finished IS NULL AND lease ended. True if claimed."""
    row = runs.get((task, slot))
    if row is None:
        runs[(task, slot)] = {'worker': worker, 'lease_until': now + lease_min, 'finished': False, 'attempts': 1}
        return True
    if not row['finished'] and row['lease_until'] < now:
        row.update(worker=worker, lease_until=now + lease_min, attempts=row['attempts'] + 1)
        return True
    return False


def slot_claim():
    runs = {}
    s = ('daily-summary', '2026-12-09')
    assert claim(runs, *s, 'A', now=0)                     # 06:00 worker A claims
    assert not claim(runs, *s, 'B', now=1)                 # BullMQ re-runs it on B: lease held, skip
    assert claim(runs, *s, 'B', now=31)                    # A died; lease ended at 30 min: B takes over
    assert runs[s]['attempts'] == 2 and runs[s]['worker'] == 'B'
    runs[s]['finished'] = True
    assert not claim(runs, *s, 'C', now=500)               # done is done
    graph('slot-claim', 'One summary per day, whatever BullMQ does: worker A claims the 9 December slot at 06:00; the '
          'same job run again on B a minute later finds the lease held and skips; A dies, the 30-minute lease ends, '
          'B takes over as attempt 2 and finishes; a claim after that finds the slot finished and does nothing', f"""
      a [label="06:00 worker A claims\\ndaily-summary / 2026-12-09\\nlease until 06:30", fillcolor="{FILL['ok']}"];
      b [label="06:01 same job on worker B\\nlease held: skip", fillcolor="{FILL['client']}"];
      d [label="A dies at 06:10", fillcolor="{FILL['bad']}"];
      e [label="06:31 B claims again\\nlease had ended: attempts = 2", fillcolor="{FILL['ok']}"];
      f [label="B finishes:\\nfinished_at set"];
      g [label="any later claim:\\nfinished, nothing to do", fillcolor="{FILL['client']}"];
      a -> b -> d -> e -> f -> g;""", rankdir='TB')


def summary_slots_missed(down_from, down_to, at_hour=6, keep_days=7):
    """Daily summaries due at `at_hour` Lagos for the day before. Which days' summaries fell in the outage?"""
    days, t = [], down_from.replace(hour=at_hour, minute=0)
    if t < down_from:
        t += timedelta(days=1)
    while t <= down_to:
        days.append((t - timedelta(days=1)).date().isoformat())
        t += timedelta(days=1)
    return days[-keep_days:]


def catch_up():
    down_from = datetime(2026, 12, 7, 5, 0, tzinfo=LAGOS)      # Monday 05:00
    down_to = datetime(2026, 12, 9, 10, 0, tzinfo=LAGOS)       # Wednesday 10:00
    assert down_from.strftime('%A') == 'Monday' and down_to.strftime('%A') == 'Wednesday'
    missed = summary_slots_missed(down_from, down_to)
    assert missed == ['2026-12-06', '2026-12-07', '2026-12-08']
    graph('catch-up', 'Every worker down from Monday 05:00 to Wednesday 10:00: BullMQ alone runs the 06:00 schedule once, '
          'late, at 10:00; the planner finds three days with no finished summary (6, 7 and 8 December) and queues one '
          'job each; the hourly check needs one run, and a lunch reminder that is hours late is skipped', f"""
      o [label="down: Mon 7 Dec 05:00 to Wed 9 Dec 10:00", fillcolor="{FILL['bad']}"];
      b [label="BullMQ alone:\\none late run at 10:00", fillcolor="{FILL['client']}"];
      p [label="planner on start-up:\\nwhich days have no finished summary?"];
      e [label="every: summaries for\\n{', '.join(d[5:] for d in missed)}\\n(3 jobs, oldest first)", fillcolor="{FILL['ok']}"];
      n [label="once: check unsettled\\npayments, 1 run", fillcolor="{FILL['ok']}"];
      s [label="skip: 11:30 lunch reminder\\ntoo late, 0 runs", fillcolor="{FILL['cache']}"];
      o -> b; o -> p; p -> e; p -> n; p -> s;""", rankdir='TB')


# ---------------------------------------------------------------- 18 payments 4: refunds and a ledger (added 2026-12-10)

def paystack_fee_kobo(amount_kobo):
    """Paystack's local-card fee when written: 1.5% + N100, the N100 waived under N2,500, capped at N2,000."""
    fee = amount_kobo * 15 // 1000 + (10_000 if amount_kobo >= 250_000 else 0)
    return min(fee, 200_000)


def capture_entries(amount, fee):
    return [('customers', -amount), ('mama_put', amount - fee), ('paystack_fees', fee)]


def refund_entries(amount):
    return [('customers', amount), ('mama_put', -amount)]


def ledger_pic():
    fee = paystack_fee_kobo(300_000)
    assert fee == 14_500 and paystack_fee_kobo(200_000) == 3_000 and paystack_fee_kobo(20_000_000) == 200_000
    cap, ref = capture_entries(300_000, fee), refund_entries(300_000)
    assert sum(a for _, a in cap) == 0 and sum(a for _, a in ref) == 0
    mama = sum(a for acc, a in cap + ref if acc == 'mama_put')
    assert mama == -14_500                                       # a refunded order still cost N145
    rows = lambda es: '\\n'.join(f'{acc}: {a:+,}' for acc, a in es)
    graph('ledger', 'Order 42, N3,000, paid then refunded, in the ledger: the capture moves -300,000 kobo from customers, '
          '+285,500 to mama_put and +14,500 to paystack_fees; the refund moves +300,000 back to customers and -300,000 '
          'from mama_put; each movement adds up to zero, and mama_put ends at -14,500: the refund cost N145', f"""
      c [label="capture:mp-42-...\\n{rows(cap)}\\nsum: 0", fillcolor="{FILL['db']}"];
      r [label="refund:7\\n{rows(ref)}\\nsum: 0", fillcolor="{FILL['db']}"];
      t [label="mama_put balance = sum of its entries\\n285,500 - 300,000 = {mama:,} kobo (N145 lost)", fillcolor="{FILL['cache']}"];
      c -> r [label="later"]; r -> t;""", rankdir='TB')


def refund_allowed(paid, earlier, asked):
    return sum(earlier) + asked <= paid


def refund_states():
    assert refund_allowed(300_000, [], 100_000)
    assert not refund_allowed(300_000, [100_000], 250_000)        # 350,000 > 300,000: refused
    assert refund_allowed(300_000, [100_000], 200_000)
    graph('refund-states', 'A refund\'s life: requested in the same transaction as the decision; a job moves it to sending '
          'BEFORE calling Paystack; Paystack accepts (pending) or refuses (failed); a timeout leaves it in sending for a '
          'person; refund.processed marks it processed and posts the ledger movement', f"""
      q [label="requested\\n(same transaction as the decision)", fillcolor="{FILL['client']}"];
      s [label="sending\\n(marked BEFORE the call)"];
      p [label="pending\\n(Paystack accepted)"];
      d [label="processed\\nledger: refund movement", fillcolor="{FILL['ok']}"];
      f [label="failed\\n(Paystack said no)", fillcolor="{FILL['bad']}"];
      u [label="still sending after a timeout:\\na person checks Paystack", fillcolor="{FILL['cache']}"];
      q -> s [label="job"]; s -> p [label="200"]; s -> f [label="4xx"]; s -> u [label="no answer", style=dashed];
      p -> d [label="refund.processed"]; p -> f [label="refund.failed"];""", rankdir='TB')


# ---------------------------------------------------------------- 18 payments 5: reconciliation (added 2026-12-10)

def lagos_day(utc_iso):
    return datetime.fromisoformat(utc_iso.replace('Z', '+00:00')).astimezone(LAGOS).date().isoformat()


def day_window():
    assert lagos_day('2026-12-09T23:30:00Z') == '2026-12-10'
    assert lagos_day('2026-12-08T23:15:00Z') == '2026-12-09'
    assert lagos_day('2026-12-09T12:00:00Z') == '2026-12-09'
    graph('day-window', 'Which day is a payment in? Paystack\'s paid_at is in UTC: 23:15 UTC on 8 December is 00:15 on 9 '
          'December in Lagos, so it belongs to the 9th; 23:30 UTC on 9 December is 00:30 on the 10th; fetch a day either '
          'side and keep the ones whose Lagos date is the day', f"""
      a [label="paid_at 2026-12-08T23:15Z\\n= 9 Dec 00:15 Lagos", fillcolor="{FILL['ok']}"];
      b [label="paid_at 2026-12-09T12:00Z\\n= 9 Dec 13:00 Lagos", fillcolor="{FILL['ok']}"];
      c [label="paid_at 2026-12-09T23:30Z\\n= 10 Dec 00:30 Lagos", fillcolor="{FILL['bad']}"];
      d [label="report for 9 December\\n(Lagos)", fillcolor="{FILL['cache']}"];
      a -> d; b -> d; c -> d [style=dashed, label="not this day"];""")


def reconcile(theirs, ours):
    """theirs: ref -> amount Paystack collected; ours: ref -> (status, amount we asked)."""
    out = {'matched': [], 'missed-webhook': [], 'amount-mismatch': [], 'ours-only': []}
    for ref, amount in theirs.items():
        status, asked = ours.get(ref, (None, None))
        if asked is not None and asked != amount:
            out['amount-mismatch'].append(ref)
        elif status == 'succeeded':
            out['matched'].append(ref)
        else:
            out['missed-webhook'].append(ref)
    out['ours-only'] = [r for r, (s, _) in ours.items() if s == 'succeeded' and r not in theirs]
    return out


RECON_THEIRS = {'mp-41': 300_000, 'mp-42': 150_000, 'mp-43': 450_000, 'mp-44': 200_000}
RECON_OURS = {'mp-41': ('succeeded', 300_000), 'mp-42': ('succeeded', 150_000), 'mp-43': ('started', 450_000),
              'mp-44': ('started', 250_000), 'mp-45': ('succeeded', 120_000)}


def reconcile_pic():
    r = reconcile(RECON_THEIRS, RECON_OURS)
    assert r == {'matched': ['mp-41', 'mp-42'], 'missed-webhook': ['mp-43'], 'amount-mismatch': ['mp-44'],
                 'ours-only': ['mp-45']}
    graph('reconcile', 'Reconciling 9 December: Paystack lists mp-41 to mp-44; mp-41 and mp-42 match; mp-43 was paid but '
          'is still started here, a lost webhook, so it is settled now; mp-44 collected 200,000 kobo where we asked '
          '250,000, so a person is told; mp-45 is paid here but Paystack has no record, the most serious line', f"""
      t [label="Paystack, 9 Dec (Lagos)\\nmp-41 300,000 · mp-42 150,000\\nmp-43 450,000 · mp-44 200,000", fillcolor="{FILL['lb']}"];
      o [label="Mama Put, 9 Dec\\nmp-41, mp-42 succeeded · mp-43 started\\nmp-44 started (asked 250,000) · mp-45 succeeded", fillcolor="{FILL['db']}"];
      m [label="matched: mp-41, mp-42", fillcolor="{FILL['ok']}"];
      w [label="missed webhook: mp-43\\nsettle() now, automatically", fillcolor="{FILL['cache']}"];
      x [label="amount mismatch: mp-44\\na person looks", fillcolor="{FILL['bad']}"];
      y [label="ours only: mp-45\\nalert at once", fillcolor="{FILL['bad']}"];
      t -> m; o -> m; t -> w; o -> w; t -> x; o -> x; o -> y;""", rankdir='TB')


# ---------------------------------------------------------------- 19 short links (added 2026-12-10)

B62 = '0123456789abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ'


def b62(n):
    s = ''
    while True:
        s = B62[n % 62] + s
        n //= 62
        if n == 0:
            return s


def unb62(s):
    n = 0
    for ch in s:
        n = n * 62 + B62.index(ch)
    return n


def base62_pic():
    assert 62 ** 3 == 238_328 and b62(238_328) == '1000' and b62(238_329) == '1001'
    assert b62(62 ** 4 - 1) == 'ZZZZ' and 62 ** 4 == 14_776_336 and 62 ** 5 == 916_132_832
    assert b62(1_000_000) == '4c92' and unb62('4c92') == 1_000_000
    years = (62 ** 4 - 238_328) / 10_000 / 12
    assert 121 < years < 122
    graph('base62', 'Codes from a sequence: id 238,328 (62 cubed) is 1000 in base 62, 238,329 is 1001 and 1,000,000 is '
          '4c92; four characters last until 14,776,335 (ZZZZ), about 121 years at 10,000 links a month; no two ids give '
          'the same code', f"""
      s [label="nextval('link_ids')", fillcolor="{FILL['db']}"];
      a [label="238,328 -> {b62(238_328)}"]; b [label="238,329 -> {b62(238_329)}"]; c [label="1,000,000 -> {b62(1_000_000)}"];
      z [label="14,776,335 -> {b62(62 ** 4 - 1)}\\nlast 4-character code\\n(~{int(years)} years at 10,000 a month)", fillcolor="{FILL['cache']}"];
      s -> a; s -> b; s -> c; c -> z [style=dashed];""")


def redirect_answer(link, code_ok, now):
    if not code_ok or link is None:
        return 404
    if link.get('disabled') or (link.get('expires') is not None and link['expires'] <= now):
        return 410
    return 302


def redirect_pic():
    assert redirect_answer(None, False, 0) == 404
    assert redirect_answer(None, True, 0) == 404
    assert redirect_answer({'disabled': True}, True, 0) == 410
    assert redirect_answer({'expires': 5}, True, 10) == 410
    assert redirect_answer({'expires': 50}, True, 10) == 302
    graph('redirect-codes', 'GET /l/:code: a code of the wrong shape or one we never made is 404; a disabled link or a '
          'promo past its end date is 410 Gone; anything else is 302 Found with Location, so the next click comes back to '
          'us; 301 would let the browser remember it and skip us', f"""
      r [label="GET /l/4c92", fillcolor="{FILL['client']}"];
      a [label="wrong shape,\\nor no such code\\n404"]; b [label="disabled, or expired\\n410 Gone", fillcolor="{FILL['cache']}"];
      c [label="302 Found\\nLocation: https://mamaput.example/...\\ncount the click", fillcolor="{FILL['ok']}"];
      d [label="301 would be cached by the browser:\\nlater clicks never reach us", fillcolor="{FILL['bad']}"];
      r -> a; r -> b; r -> c; c -> d [style=dotted, label="not 301"];""", rankdir='TB')


def hot_link_reads(servers, per_sec, seconds, local_ttl, redis_ttl):
    """Reads that reach Redis and Postgres for ONE hot code, with a local cache in each server."""
    redis = servers * -(-seconds // local_ttl)            # one per server per local window
    pg = -(-seconds // redis_ttl)
    return per_sec * seconds, redis, pg


def hot_link():
    total, redis, pg = hot_link_reads(3, 300, 60, 30, 3600)
    assert (total, redis, pg) == (18_000, 6, 1)
    graph('hot-link', 'Today\'s promo at 300 redirects a second for a minute: 18,000 redirects; each of 3 servers keeps the '
          'code in its own memory for 30 seconds, so Redis is asked 6 times; Redis keeps it for an hour, so Postgres is '
          'asked once; Redis alone would have had all 18,000 on one key', f"""
      u [label="{total:,} redirects\\n(300 a second, 60 s)", fillcolor="{FILL['client']}"];
      l [label="3 servers, each with\\na local cache (30 s)", fillcolor="{FILL['ok']}"];
      r [label="Redis (1 hour)\\n{redis} reads", fillcolor="{FILL['cache']}"];
      p [label="Postgres\\n{pg} read", fillcolor="{FILL['db']}"];
      u -> l; l -> r [label="miss"]; r -> p [label="miss"];""")


def flush_counts(servers, per_sec):
    per_server = per_sec // servers
    return servers, per_server                  # UPDATE statements a second, clicks a crash can lose


def click_flush():
    statements, lost = flush_counts(3, 300)
    assert (statements, lost) == (3, 100)
    graph('click-flush', '300 clicks a second over 3 servers: each server adds clicks in memory and writes them once a '
          'second in one UPDATE, so Postgres gets 3 statements a second instead of 300; a server that crashes loses at '
          'most its last second, about 100 clicks; one stopped politely flushes first and loses none', f"""
      c [label="300 clicks a second", fillcolor="{FILL['client']}"];
      s [label="each of 3 servers:\\npending.set(code, n + 1)", fillcolor="{FILL['ok']}"];
      f [label="every second: one\\nUPDATE ... FROM unnest(...)"];
      p [label="Postgres: {statements} statements\\na second (not 300)", fillcolor="{FILL['db']}"];
      x [label="crash: up to ~{lost} clicks lost\\nSIGTERM: flush first, 0 lost", fillcolor="{FILL['cache']}"];
      c -> s -> f -> p; s -> x [style=dashed];""")


# ---------------------------------------------------------------- 20 websockets (added 2026-12-10)

def ws_upgrade():
    graph('ws-upgrade', 'A chat connection: the phone sends GET /v2/chat with Upgrade: websocket and a one-use ticket; '
          'the server checks the Origin, then the ticket, then that this person is in this order\'s chat, and answers 101 '
          'Switching Protocols, or writes 401 or 403 on the raw socket and closes it; after 101, frames flow both ways and '
          'Express middleware no longer runs', f"""
      a [label="GET /v2/chat?ticket=...\\nUpgrade: websocket", fillcolor="{FILL['client']}"];
      o [label="1. Origin on the allow-list?"]; t [label="2. ticket: GETDEL, 30 s, once"];
      m [label="3. customer who owns it,\\nor its assigned rider?"];
      ok [label="101 Switching Protocols\\nframes both ways", fillcolor="{FILL['ok']}"];
      no [label="HTTP/1.1 401 or 403\\nwritten on the socket, then destroy", fillcolor="{FILL['bad']}"];
      a -> o -> t -> m -> ok; o -> no [style=dashed]; t -> no [style=dashed]; m -> no [style=dashed];""", rankdir='TB')


def store_chat(chat, sender, client_id, body):
    """Next number per chat; a resend (same sender and client id) gets its first number back."""
    for m in chat['messages']:
        if m['sender'] == sender and m['client_id'] == client_id:
            return m['seq']
    chat['last_seq'] += 1
    chat['messages'].append({'seq': chat['last_seq'], 'sender': sender, 'client_id': client_id, 'body': body})
    return chat['last_seq']


def chat_seq():
    chat = {'last_seq': 6, 'messages': []}
    a = store_chat(chat, 'ada', 'c1', 'the gate is on the left')
    again = store_chat(chat, 'ada', 'c1', 'the gate is on the left')        # the phone didn't hear the ack
    t = store_chat(chat, 'tunde', 'c1', "I'm outside")                       # same client id, other sender: new
    assert (a, again, t) == (7, 7, 8) and len(chat['messages']) == 2
    graph('chat-seq', 'Ada sends "the gate is on the left" with her phone\'s id c1; it is stored as message 7 and the ack '
          'is lost, so the phone sends it again; the second try finds (ada, c1) already stored and gets 7 back, so it is '
          'stored once; Tunde\'s "I\'m outside" is message 8', f"""
      a [label="Ada: send c1\\n\\"the gate is on the left\\"", fillcolor="{FILL['client']}"];
      s [label="stored as 7\\nack lost on the way back", fillcolor="{FILL['db']}"];
      r [label="Ada's phone resends c1"];
      k [label="(order, ada, c1) exists:\\nack 7 again, nothing stored", fillcolor="{FILL['ok']}"];
      t [label="Tunde: \\"I'm outside\\"\\nstored as 8", fillcolor="{FILL['db']}"];
      a -> s -> r -> k -> t;""", rankdir='TB')


def ws_servers():
    subs = {1: set(), 2: set()}

    def join(server, order):
        first = not any(order == o for o in subs[server])
        subs[server].add(order)
        return first                                       # SUBSCRIBE only for the first member on this server

    assert join(1, 42) and join(2, 42) and not join(1, 42)
    graph('ws-servers', 'Ada is connected to server 1 and her rider Tunde to server 2: server 2 stores Tunde\'s message, '
          'then publishes it on the Redis channel chat:42; each server subscribed to chat:42 when its first member of '
          'that chat joined, and passes the message to its own sockets in room 42', f"""
      t [label="Tunde's phone", fillcolor="{FILL['client']}"]; a [label="Ada's phone", fillcolor="{FILL['client']}"];
      s2 [label="server 2\\nstore 8, then PUBLISH chat:42"]; s1 [label="server 1\\nroom 42: Ada's socket"];
      r [label="Redis channel chat:42", fillcolor="{FILL['cache']}"];
      d [label="Postgres\\nchat_messages", fillcolor="{FILL['db']}"];
      t -> s2; s2 -> d; s2 -> r; r -> s1 [label="message"]; r -> s2 [label="(and back to 2)", style=dashed]; s1 -> a;""")


def backpressure():
    per_sec, cap = 10 * 200, 1024 * 1024
    assert cap / per_sec == 524.288                        # about 8.7 minutes
    graph('backpressure', 'A phone that stops reading: the server keeps sending 10 small updates a second, 200 bytes each, '
          'and they pile up in that socket\'s buffer at 2,000 bytes a second; at the 1 MiB cap, after about 8.7 minutes, '
          'the server closes it with 1013 so memory can\'t grow without end; the phone reconnects and catches up', f"""
      s [label="server: 10 updates a second\\n200 bytes each", fillcolor="{FILL['svc']}"];
      b [label="ws.bufferedAmount grows\\n2,000 bytes a second"];
      c [label="> 1 MiB after ~{cap / per_sec / 60:.1f} min:\\nclose(1013, \\"too slow\\")", fillcolor="{FILL['bad']}"];
      p [label="phone reconnects\\n?after=last seq it showed", fillcolor="{FILL['ok']}"];
      s -> b -> c -> p;""")


def phone_gap():
    last, shown, early = 9, [], {}

    def receive(seq):
        nonlocal last
        if seq <= last:
            return
        early[seq] = True
        while last + 1 in early:
            last += 1
            shown.append(last)
            del early[last]

    receive(12)
    assert shown == [] and last == 9                       # gap: 10 and 11 missing, ask ?after=9
    for s in (10, 11):
        receive(s)
    assert shown == [10, 11, 12] and last == 12
    receive(11)
    assert shown == [10, 11, 12]                           # a repeat is ignored
    graph('chat-gap', 'Tunde\'s phone has shown up to message 9 when message 12 arrives: 10 and 11 are missing, so it holds '
          '12 and asks for history after 9; 10 and 11 come back, and the phone shows 10, 11, 12 in order; a repeat of 11 '
          'later is ignored', f"""
      a [label="last shown: 9\\nreceives 12", fillcolor="{FILL['client']}"];
      g [label="gap: 10, 11 missing\\nhold 12, ask ?after=9", fillcolor="{FILL['cache']}"];
      h [label="history: 10, 11"]; s [label="shows 10, 11, 12\\nlast = 12", fillcolor="{FILL['ok']}"];
      r [label="11 again: <= last,\\nignored"];
      a -> g -> h -> s -> r;""")



# ---------------------------------------------------------------- 25 splitting out 4: notification platform (added 2026-12-10)

QUIET_START, QUIET_END = 21, 7


def send_after(category, day, hour, minute=0):
    """Lagos day number and time in; (day, hour, minute) the message may go out. Mirrors sendAfter()."""
    if category == 'urgent':
        return (day, hour, minute)
    if hour >= QUIET_START:
        return (day + 1, QUIET_END, 0)
    if hour < QUIET_END:
        return (day, QUIET_END, 0)
    return (day, hour, minute)


def quiet_hours():
    assert send_after('normal', 1, 22, 30) == (2, 7, 0)       # held until 07:00 next day
    assert send_after('normal', 1, 6, 59) == (1, 7, 0)        # one minute
    assert send_after('normal', 1, 7, 0) == (1, 7, 0)         # 07:00 is not quiet
    assert send_after('urgent', 1, 23, 0) == (1, 23, 0)       # urgent goes
    assert send_after('marketing', 1, 20, 50) == (1, 20, 50)  # quiet starts at 21:00
    assert send_after('normal', 2, 23, 15) == (3, 7, 0)       # quiz 1
    graph('quiet-hours', 'Quiet hours from 21:00 to 07:00 Lagos: normal at 22:30 is held until 07:00 the next day; at 06:59 '
          'it waits until 07:00; at 07:00 it goes; urgent at 23:00 goes; marketing at 20:50 goes', f"""
      rule [label="quiet hours\\n21:00 to 07:00 Lagos\\nonly urgent messages go", fillcolor="{FILL['cache']}"];
      a [label="normal, 22:30\\nheld until 07:00 next day", fillcolor="{FILL['bad']}"];
      b [label="normal, 06:59\\nwaits until 07:00"];
      c [label="normal, 07:00\\ngoes now", fillcolor="{FILL['ok']}"];
      d [label="urgent (ready), 23:00\\ngoes now", fillcolor="{FILL['ok']}"];
      e [label="marketing, 20:50\\ngoes now (before 21:00)", fillcolor="{FILL['ok']}"];
      rule -> a; rule -> b; rule -> c; rule -> d; rule -> e;""", rankdir='TB')


def marketing_ok(sent_days, day):
    """sent_days: December dates already sent. 1 a day, 3 in the 7 days before `day` (rolling)."""
    today = sum(1 for d in sent_days if d == day)
    week = sum(1 for d in sent_days if day - 7 < d <= day)
    return today < 1 and week < 3


def marketing_limit():
    bayo = []
    for d in (7, 9, 10):
        assert marketing_ok(bayo, d)
        bayo.append(d)
    assert not marketing_ok(bayo, 11)                 # Mon 7, Wed 9, Thu 10 inside: 3
    assert marketing_ok(bayo, 15)                     # window starts Tue 8: Wed 9, Thu 10 = 2
    kemi = [3, 5, 6]                                  # quiz 3
    assert marketing_ok(kemi, 11) and not marketing_ok(kemi, 6) and not marketing_ok(kemi, 7) \
        and not marketing_ok(kemi, 8)
    graph('marketing-limit', "Bayo's marketing week, 1 a day and 3 in any 7 days: Monday 7, Wednesday 9 and Thursday 10 "
          'December are sent; Friday 11 is refused with 3 in the window; Tuesday 15 is sent, with only 2 in the window', f"""
      m7 [label="Mon 7\\nsent", fillcolor="{FILL['ok']}"]; w9 [label="Wed 9\\nsent", fillcolor="{FILL['ok']}"];
      t10 [label="Thu 10\\nsent", fillcolor="{FILL['ok']}"];
      f11 [label="Fri 11\\nlast 7 days: 7, 9, 10 = 3\\nrefused: marketing-limit", fillcolor="{FILL['bad']}"];
      t15 [label="Tue 15\\nlast 7 days: 9, 10 = 2\\nsent", fillcolor="{FILL['ok']}"];
      m7 -> w9 -> t10 -> f11 -> t15;""")


def fallback_run(channels, category, receipts):
    """receipts: list of (channel, status). Returns rows planned, by channel, in order."""
    rows = {channels[0]: 'sent'}
    order = [channels[0]]
    for ch, status in receipts:
        if rows.get(ch) != 'sent':
            continue                                   # forward only
        rows[ch] = status
        if status == 'failed' and category == 'urgent':
            i = channels.index(ch)
            if i + 1 < len(channels) and channels[i + 1] not in rows:
                rows[channels[i + 1]] = 'sent'
                order.append(channels[i + 1])
    return order, rows


def channel_fallback():
    order, rows = fallback_run(['whatsapp', 'sms'], 'urgent',
                               [('whatsapp', 'failed'), ('sms', 'delivered'), ('whatsapp', 'failed')])
    assert order == ['whatsapp', 'sms'] and rows == {'whatsapp': 'failed', 'sms': 'delivered'}
    order, _ = fallback_run(['whatsapp', 'sms'], 'normal', [('whatsapp', 'failed')])
    assert order == ['whatsapp']                       # normal messages don't fall back
    graph('channel-fallback', "Ada's urgent order-ready message: sent on WhatsApp, its receipt says failed, so one SMS row "
          'is planned; the SMS receipt says delivered; a second failed receipt for WhatsApp plans nothing new', f"""
      w [label="WhatsApp\\nsent", fillcolor="{FILL['svc']}"];
      wf [label="receipt: failed\\n(urgent, so fall back)", fillcolor="{FILL['bad']}"];
      s [label="SMS row planned\\n(event, template, sms)"]; sd [label="receipt: delivered", fillcolor="{FILL['ok']}"];
      again [label="second failed receipt\\nfor WhatsApp:\\nSMS row exists, nothing new"];
      w -> wf -> s -> sd; wf -> again [style=dashed];""")


# ---------------------------------------------------------------- 25 message brokers 1: RabbitMQ (added 2026-12-10)

def topic_match(pattern, key):
    """RabbitMQ topic binding with * only (one word)."""
    p, k = pattern.split('.'), key.split('.')
    return len(p) == len(k) and all(a == '*' or a == b for a, b in zip(p, k))


BINDINGS = {'notifications.events': ['order.*', 'promotion.*'], 'api.partner-webhooks': ['order.ready']}


def route(key):
    return sorted(q for q, pats in BINDINGS.items() if any(topic_match(pt, key) for pt in pats))


RETRY_DELAYS = [10, 60, 300]


def retry_times(fail_until, permanent=False):
    """Attempt times (s) and where the message ends. fail_until: attempts that fail (all fail if None)."""
    t, times = 0, []
    for attempt in range(1, len(RETRY_DELAYS) + 2):
        times.append(t)
        failed = fail_until is None or attempt <= fail_until
        if not failed:
            return times, 'handled'
        if permanent:
            return times, 'dead'
        if attempt == len(RETRY_DELAYS) + 1:
            return times, 'dead'
        t += RETRY_DELAYS[attempt - 1]


def rabbit_layout():
    assert route('order.ready') == ['api.partner-webhooks', 'notifications.events']
    assert route('order.paid') == ['notifications.events'] and route('promotion.published') == ['notifications.events']
    # retrying through the exchange would hand order.ready to partner-webhooks again; sendToQueue doesn't
    assert len(route('order.ready')) == 2
    graph('rabbit-layout', 'Mama Put on RabbitMQ: the relay publishes to the topic exchange; notifications.events gets order.* '
          'and promotion.*, api.partner-webhooks only order.ready; a failed message goes to retry.10s, .60s, .300s and back '
          'to its own queue, and after the last try, or at once if permanent, to .dead', f"""
      relay [label="outbox relay\\n(confirm channel)", fillcolor="{FILL['db']}"];
      ex [label="exchange mama-put.events\\n(topic, key = event type)", fillcolor="{FILL['lb']}"];
      nq [label="notifications.events\\norder.*, promotion.*"]; pq [label="api.partner-webhooks\\norder.ready only"];
      r1 [label="retry.10s", fillcolor="{FILL['cache']}"]; r2 [label="retry.60s", fillcolor="{FILL['cache']}"];
      r3 [label="retry.300s", fillcolor="{FILL['cache']}"];
      dead [label="notifications.events.dead\\nfor a person", fillcolor="{FILL['bad']}"];
      relay -> ex; ex -> nq; ex -> pq;
      nq -> r1 [label="fail 1"]; nq -> r2 [label="fail 2"]; nq -> r3 [label="fail 3"];
      r1 -> nq [style=dashed, label="TTL"]; r2 -> nq [style=dashed]; r3 -> nq [style=dashed];
      nq -> dead [label="fail 4, or permanent"];""", rankdir='TB')


def rabbit_retries():
    times, end = retry_times(None)
    assert times == [0, 10, 70, 370] and end == 'dead'       # quiz 1
    times, end = retry_times(3)
    assert times == [0, 10, 70, 370] and end == 'handled'    # API back by ~370 s
    times, end = retry_times(None, permanent=True)
    assert times == [0] and end == 'dead'
    graph('rabbit-retries', "Order 42's receipt while the API is down: fails at 0 s, about 10 s and about 70 s; handled at "
          'about 370 s; a fourth failure would have gone to dead; a NOT_FOUND customer goes to dead at once', f"""
      a1 [label="attempt 1, 0 s\\nAPI down: fails", fillcolor="{FILL['bad']}"];
      a2 [label="attempt 2, ~10 s\\nfails", fillcolor="{FILL['bad']}"];
      a3 [label="attempt 3, ~70 s\\nfails", fillcolor="{FILL['bad']}"];
      a4 [label="attempt 4, ~370 s\\nAPI back: receipt planned", fillcolor="{FILL['ok']}"];
      d [label="had it failed:\\n.dead", fillcolor="{FILL['client']}"];
      nf [label="NOT_FOUND customer:\\n.dead on attempt 1", fillcolor="{FILL['bad']}"];
      a1 -> a2 [label="10 s"]; a2 -> a3 [label="60 s"]; a3 -> a4 [label="300 s"]; a4 -> d [style=dashed];""")


# ---------------------------------------------------------------- 25 message brokers 2: Kafka (added 2026-12-10)

def assign(partitions, members):
    """Kafka-style range assignment: every partition to one member, as evenly as possible."""
    base, extra = divmod(partitions, members)
    return [base + (1 if i < extra else 0) for i in range(members)]


def toy_partition(key, n=6):
    return sum(key.encode()) % n                       # a stand-in hash: same key, same partition


def kafka_partitions():
    assert assign(6, 2) == [3, 3] and assign(6, 4) == [2, 2, 1, 1]
    assert assign(6, 7).count(0) == 1 and assign(6, 8).count(0) == 2      # quiz 2
    assert len({toy_partition('42') for _ in range(5)}) == 1
    graph('kafka-partitions', 'mama-put.orders has 6 partitions; every event of order 42 goes to the same one; 2 copies get 3 '
          'each, 4 copies get 2, 2, 1 and 1, and with 7 copies one is idle', f"""
      t [label="topic mama-put.orders\\n6 partitions, key = order id", fillcolor="{FILL['lb']}"];
      k [label="order 42: paid, ready, collected\\nall in the same partition, in order", fillcolor="{FILL['cache']}"];
      c2 [label="2 copies\\n3 + 3"]; c4 [label="4 copies\\n2 + 2 + 1 + 1"];
      c7 [label="7 copies\\n1 each, 1 copy idle", fillcolor="{FILL['bad']}"];
      t -> k; t -> c2; t -> c4; t -> c7;""", rankdir='TB')


def drain_partition(msgs, failing, max_tries):
    """msgs: order ids in partition order; failing: id whose first message fails every try.
    Returns (handled order, dead) with retry in place up to max_tries."""
    handled, dead = [], []
    for i, m in enumerate(msgs):
        if m == failing and i == msgs.index(failing):
            if max_tries is None:
                return handled, dead                    # stuck forever: nothing behind it moves
            dead.append(m)
            continue
        handled.append(m)
    return handled, dead


def kafka_blocking():
    part2 = ['42 paid', '48 paid', '42 ready']
    h, d = drain_partition(part2, '42 paid', None)
    assert h == [] and d == []                         # retry forever: 48 waits
    h, d = drain_partition(part2, '42 paid', 5)
    assert d == ['42 paid'] and h == ['48 paid', '42 ready']
    graph('kafka-blocking', "Partition 2 holds order 42 paid, order 48 paid, order 42 ready; 42's paid event fails; retrying in "
          'place keeps order but makes 48 wait; after 5 tries in about 15 s it is dead-lettered and 48 and 42 ready go '
          'through; the other 5 partitions never waited', f"""
      p [label="partition 2:\\n42 paid | 48 paid | 42 ready", fillcolor="{FILL['lb']}"];
      f [label="42 paid fails\\n(retry in place: 1, 2, 4, 8 s)", fillcolor="{FILL['bad']}"];
      w [label="48 paid and 42 ready wait\\n(head-of-line blocking)", fillcolor="{FILL['cache']}"];
      dl [label="5th failure, ~15 s:\\n42 paid to mama-put.orders.dead\\nalert names order 42"];
      go [label="48 paid, 42 ready\\nhandled", fillcolor="{FILL['ok']}"];
      o [label="partitions 0, 1, 3, 4, 5\\nnever waited", fillcolor="{FILL['ok']}"];
      p -> f -> w -> dl -> go; p -> o [style=dashed];""")


# ---------------------------------------------------------------- 26 API gateway (added 2026-12-10)

GW_ROUTES = [('/notifications', 'notifications', 'strip', 'user'),
             ('/admin/notifications', 'notifications', ('rewrite', '/admin'), 'staff'),
             ('/providers', 'notifications', 'keep', 'none'),
             ('/', 'api', 'keep', 'none')]


def gw_route(path):
    for prefix, target, how, auth in GW_ROUTES:
        if prefix == '/' or path == prefix or path.startswith(prefix + '/'):
            rest = path[len(prefix):] if prefix != '/' else path
            if how == 'strip':
                out = rest or '/'
            elif how == 'keep':
                out = path
            else:
                out = how[1] + rest
            return target, out, auth
    return None


def strip_headers(headers):
    return {k: v for k, v in headers.items()
            if not k.lower().startswith('x-mama-put-') and not k.lower().startswith('x-forwarded-')}


def gateway_routes():
    assert gw_route('/notifications/preferences') == ('notifications', '/preferences', 'user')
    assert gw_route('/admin/notifications/templates/receipt/email') == \
        ('notifications', '/admin/templates/receipt/email', 'staff')
    assert gw_route('/admin/notifications/templates/receipt/sms')[1] == '/admin/templates/receipt/sms'   # quiz 1
    assert gw_route('/providers/sms/receipts') == ('notifications', '/providers/sms/receipts', 'none')
    assert gw_route('/v2/menu') == ('api', '/v2/menu', 'none') and gw_route('/l/4c92')[0] == 'api'
    assert gw_route('/metrics') == ('api', '/metrics', 'none')     # the API's public port has no /metrics: 404
    graph('gateway-routes', "The gateway's route table, first match wins: /notifications to notifications with the prefix "
          'stripped after a user check; /admin/notifications rewritten to /admin after a staff check; /providers kept with no '
          'check; everything else to the API unchanged, which answers 404 for /metrics', f"""
      gw [label="gateway :8080\\nfirst match wins", fillcolor="{FILL['lb']}"];
      a [label="GET /notifications/preferences\\n→ notifications /preferences\\nuser login checked"];
      b [label="PUT /admin/notifications/templates/receipt/email\\n→ notifications /admin/templates/receipt/email\\nstaff checked"];
      c [label="POST /providers/sms/receipts\\n→ notifications, unchanged\\n(signed by the provider)"];
      d [label="GET /v2/menu, GET /l/4c92\\n→ API, unchanged", fillcolor="{FILL['ok']}"];
      e [label="GET /metrics\\n→ API's public port: 404\\n(metrics are internal)", fillcolor="{FILL['bad']}"];
      gw -> a; gw -> b; gw -> c; gw -> d; gw -> e;""", rankdir='LR')


def gateway_request():
    h = strip_headers({'Authorization': 'Bearer t', 'X-Mama-Put-Service': 'notifications', 'X-Forwarded-For': '1.2.3.4',
                       'Content-Type': 'application/json'})
    assert h == {'Authorization': 'Bearer t', 'Content-Type': 'application/json'}
    assert gw_route('/notifications/preferences')[1] == '/preferences'
    graph('gateway-request', "Ada's PUT /notifications/preferences: the gateway gives it a request id, deletes the spoofed "
          'X-Mama-Put-Service header, applies helmet, CORS, the per-IP limit and the size check, verifies her ES256 token, '
          'strips /notifications and proxies with the token unchanged; notifications verifies the token again', f"""
      ph [label="Ada's phone\\nPUT /notifications/preferences\\n+ X-Mama-Put-Service (spoofed)", fillcolor="{FILL['client']}"];
      rid [label="request id\\ndelete x-mama-put-*, x-forwarded-*", fillcolor="{FILL['lb']}"];
      ed [label="helmet, CORS, 600 per 15 min per IP,\\nContent-Length <= 2 MB", fillcolor="{FILL['lb']}"];
      tok [label="verify ES256 token\\nwith the API's JWKS\\n(can check, can't sign)", fillcolor="{FILL['lb']}"];
      px [label="proxy PUT /preferences\\ntoken passed unchanged,\\nnothing added"];
      n [label="notifications verifies\\nthe same token again,\\nreads Ada's id from it", fillcolor="{FILL['ok']}"];
      ph -> rid -> ed -> tok -> px -> n;""", rankdir='TB')


# ---------------------------------------------------------------- 26 sagas (added 2026-12-10)

MAX_ATTEMPTS = 2


def saga_decide(s, e):
    """Python mirror of decide() in Sagas 1 and 2. s: dict(state, attempt, booking). e: dict(type, attempt, booking).
    Returns (new saga, commands, ignored)."""
    s = dict(s)
    st, t = s['state'], e['type']

    def ours():
        return e.get('attempt') == s['attempt'] and (s['booking'] is None or s['booking'] == e.get('booking'))

    # Sagas 2: one rule above every state: a booking we aren't using is accepted or confirmed -> cancel it
    if t in ('booking-accepted', 'booking-confirmed') and not (
            st in ('booking', 'booked', 'picked-up', 'delivered') and ours()):
        return s, [('cancel-booking', e['booking'])], False

    def comp(failure):
        cmds = ([('cancel-booking', s['booking'])] if s['booking'] else []) + \
            [('release-order',), ('refund-payment',), ('publish', 'order.cancelled')]
        s.update(state='compensating', failure=failure, booking=None)
        return s, cmds, False

    if st == 'booking':
        if t == 'booking-accepted':
            s['booking'] = e['booking']
            return s, [], False
        if t == 'booking-confirmed':
            s.update(state='booked', booking=e['booking'])
            return s, [('start-cooking',), ('publish', 'delivery.booked')], False
        failed = (t == 'booking-rejected' and e.get('attempt') == s['attempt']) or \
                 (t == 'deadline-passed' and e['attempt'] == s['attempt'])
        if failed:
            abandon = [('cancel-booking', s['booking'])] if s['booking'] else []
            if s['attempt'] < MAX_ATTEMPTS:
                s.update(attempt=s['attempt'] + 1, booking=None)
                return s, abandon + [('request-booking', s['attempt'])], False
            return comp('no-answer' if t == 'deadline-passed' else 'no-rider')
        if t == 'customer-cancelled':
            return comp('customer-cancelled')
        return s, [], True
    if st == 'booked' and t == 'picked-up' and e['booking'] == s['booking']:
        s['state'] = 'picked-up'
        return s, [('mark-collected',), ('publish', 'delivery.picked-up')], False
    if st == 'picked-up' and t == 'delivered' and e['booking'] == s['booking']:
        s['state'] = 'delivered'
        return s, [], False
    if st == 'compensating' and t == 'compensated':
        s['state'] = 'cancelled'
        return s, [], False
    return s, [], True


def run_saga(events):
    """Apply events; commands are kept once per step key, like saga_commands' UNIQUE (saga_id, step_key)."""
    s = {'state': 'booking', 'attempt': 1, 'booking': None}
    queued, keys = [('request-booking', 1)], {'request-booking:1'}
    for e in events:
        s, cmds, _ = saga_decide(s, e)
        for c in cmds:
            key = f'{c[0]}:{c[1]}' if c[0] in ('request-booking', 'cancel-booking') else c[0] + (':' + c[1] if len(c) > 1 else '')
            if key not in keys:
                keys.add(key)
                queued.append(c)
    return s, queued


def saga_styles():
    graph('saga-styles', 'The delivery flow two ways: in choreography each service reacts to the last one\'s event and no '
          'one place holds the flow; in orchestration the orchestrator reads the saga row, sends each step and the '
          'compensations itself', f"""
      subgraph cluster_c {{ label="choreography"; fontname="{FONT}"; color="#9ca3af";
        cp [label="payments:\\norder.paid"]; cd [label="delivery consumer:\\nbooks a rider,\\nrider.booked"];
        ck [label="kitchen:\\nstarts cooking"]; cf [label="rider.unavailable:\\npayments refunds,\\norders cancels", fillcolor="{FILL['bad']}"];
        cp -> cd -> ck; cd -> cf [style=dashed]; }}
      subgraph cluster_o {{ label="orchestration (Mama Put)"; fontname="{FONT}"; color="#9ca3af";
        o [label="orchestrator\\n(API worker)\\nreads delivery_sagas", fillcolor="{FILL['lb']}"];
        ok [label="Okada Riders\\nrequest-booking"]; kt [label="kitchen\\nstart-cooking"];
        cm [label="compensations:\\ncancel, release,\\nrefund, tell Ada", fillcolor="{FILL['bad']}"];
        o -> ok; ok -> o [label="webhook", style=dashed]; o -> kt; o -> cm [style=dashed]; }}""", rankdir='TB')


def saga_states():
    s, q = run_saga([{'type': 'booking-accepted', 'attempt': 1, 'booking': 'ok-881'},
                     {'type': 'booking-confirmed', 'attempt': 1, 'booking': 'ok-881'},
                     {'type': 'picked-up', 'booking': 'ok-881'}, {'type': 'delivered', 'booking': 'ok-881'}])
    assert s['state'] == 'delivered'
    graph('saga-states', 'The delivery saga: booking (attempt 1 or 2) to booked on confirmation, to picked-up, to delivered; '
          'a rejection or deadline on attempt 1 stays in booking as attempt 2; on attempt 2, or a customer cancel, it '
          'compensates, then is cancelled', f"""
      b [label="booking\\n(attempt 1 or 2)", fillcolor="{FILL['ok']}"]; bk [label="booked", fillcolor="{FILL['ok']}"];
      p [label="picked-up\\n(the pivot)", fillcolor="{FILL['ok']}"]; d [label="delivered", fillcolor="{FILL['ok']}"];
      c [label="compensating", fillcolor="{FILL['bad']}"]; x [label="cancelled", fillcolor="{FILL['client']}"];
      b -> b [label="accepted; or rejected /\\ndeadline on attempt 1"];
      b -> bk [label="confirmed", color="#15803d", penwidth=2]; bk -> p [label="picked-up", color="#15803d", penwidth=2];
      p -> d [label="delivered", color="#15803d", penwidth=2];
      b -> c [label="attempt 2 fails,\\nor customer cancels"]; c -> x [label="compensated"];""")


def saga_happy():
    s, q = run_saga([{'type': 'booking-accepted', 'attempt': 1, 'booking': 'ok-881'},
                     {'type': 'booking-confirmed', 'attempt': 1, 'booking': 'ok-881'},
                     {'type': 'booking-confirmed', 'attempt': 1, 'booking': 'ok-881'},   # sent twice: one start-cooking
                     {'type': 'picked-up', 'booking': 'ok-881'}, {'type': 'delivered', 'booking': 'ok-881'}])
    assert s['state'] == 'delivered' and q.count(('start-cooking',)) == 1
    s1, cmds, _ = saga_decide({'state': 'booking', 'attempt': 2, 'booking': 'ok-905'},
                              {'type': 'booking-confirmed', 'attempt': 1, 'booking': 'ok-881'})
    assert s1['state'] == 'booking' and cmds == [('cancel-booking', 'ok-881')]   # Sagas 1 quiz 3; part 2 cancels it
    graph('saga-happy', "Ada's delivery, all the way: paying starts the saga and queues request-booking:1; Okada Riders "
          'accepts ok-881; at 12:02 booking-confirmed moves it to booked, queuing start-cooking and delivery.booked; the '
          'order becomes pending; at 12:31 picked-up marks it collected; at 12:48 delivered ends it', f"""
      pay [label="12:00 paid: one transaction\\npayment, order awaiting-rider,\\nsaga booking, request-booking:1", fillcolor="{FILL['db']}"];
      rb [label="runner: Okada book\\nIdempotency-Key saga:1\\n→ ok-881"];
      cf [label="12:02 booking.confirmed\\n→ booked", fillcolor="{FILL['ok']}"];
      ck [label="start-cooking: order pending\\npublish delivery.booked"];
      pu [label="12:31 picked-up\\norder collected"]; dl [label="12:48 delivered", fillcolor="{FILL['ok']}"];
      pay -> rb -> cf -> ck -> pu -> dl;""", rankdir='TB')


def saga_timeout():
    s, q = run_saga([{'type': 'booking-accepted', 'attempt': 1, 'booking': 'ok-881'},
                     {'type': 'booking-rejected', 'attempt': 1, 'booking': 'ok-881'},       # 12:03
                     {'type': 'booking-accepted', 'attempt': 2, 'booking': 'ok-905'},
                     {'type': 'deadline-passed', 'attempt': 1},                           # late sweep: ignored
                     {'type': 'deadline-passed', 'attempt': 2},                           # ~12:13
                     {'type': 'compensated'}])
    assert s['state'] == 'cancelled' and s['failure'] == 'no-answer'
    assert q == [('request-booking', 1), ('cancel-booking', 'ok-881'), ('request-booking', 2),
                 ('cancel-booking', 'ok-905'), ('release-order',), ('refund-payment',), ('publish', 'order.cancelled')]
    rejected_at, window = 3, 10
    assert rejected_at + window == 13                  # Sagas 2 quiz 1: ~13 minutes, plus up to 30 s
    graph('saga-timeout', "Ada's bad Friday: attempt 1 accepted as ok-881 and rejected at 12:03; attempt 2 accepted as ok-905 "
          'with a deadline of 12:13; nothing comes; the sweep finds the last attempt past its deadline, so the saga '
          'compensates: cancel ok-905, release the order, refund, publish order.cancelled; then it is cancelled', f"""
      a1 [label="12:00 attempt 1\\naccepted: ok-881"]; r [label="12:03 rejected: no riders\\ncancel ok-881, request attempt 2", fillcolor="{FILL['bad']}"];
      a2 [label="attempt 2 accepted: ok-905\\ndeadline 12:13"];
      dp [label="~12:13 sweep: deadline passed\\non the last attempt", fillcolor="{FILL['bad']}"];
      cp [label="compensating:\\ncancel ok-905, release order,\\nrefund ₦4,500, order.cancelled", fillcolor="{FILL['cache']}"];
      x [label="all done: cancelled", fillcolor="{FILL['client']}"];
      a1 -> r -> a2 -> dp -> cp -> x;""", rankdir='TB')


def saga_late():
    # ok-881 timed out on attempt 1 (cancel queued then), confirms during attempt 2: nothing new
    s, q = run_saga([{'type': 'booking-accepted', 'attempt': 1, 'booking': 'ok-881'},
                     {'type': 'deadline-passed', 'attempt': 1},
                     {'type': 'booking-confirmed', 'attempt': 1, 'booking': 'ok-881'}])
    assert q.count(('cancel-booking', 'ok-881')) == 1 and s['attempt'] == 2
    # ok-905's cancel was queued at 12:13; a confirm after cancellation queues nothing new
    s, q = run_saga([{'type': 'booking-accepted', 'attempt': 1, 'booking': 'ok-881'},
                     {'type': 'booking-rejected', 'attempt': 1, 'booking': 'ok-881'},
                     {'type': 'booking-accepted', 'attempt': 2, 'booking': 'ok-905'},
                     {'type': 'deadline-passed', 'attempt': 2}, {'type': 'compensated'},
                     {'type': 'booking-confirmed', 'attempt': 2, 'booking': 'ok-905'}])
    assert s['state'] == 'cancelled' and q.count(('cancel-booking', 'ok-905')) == 1
    # ok-990: attempt 1's slow call; the deadline moved on with no booking to abandon; its accept arrives late
    s, q = run_saga([{'type': 'deadline-passed', 'attempt': 1},
                     {'type': 'booking-accepted', 'attempt': 1, 'booking': 'ok-990'}])
    assert ('cancel-booking', 'ok-990') in q and s['attempt'] == 2
    # the hole the simulation found: a stray yes while the saga is already booked
    s, q = run_saga([{'type': 'deadline-passed', 'attempt': 1},
                     {'type': 'booking-accepted', 'attempt': 2, 'booking': 'ok-905'},
                     {'type': 'booking-confirmed', 'attempt': 2, 'booking': 'ok-905'},
                     {'type': 'booking-confirmed', 'attempt': 1, 'booking': 'ok-990'}])
    assert s['state'] == 'booked' and ('cancel-booking', 'ok-990') in q
    graph('saga-late', 'Three late answers: ok-881, abandoned at its timeout, confirms during attempt 2, but its cancel was '
          'queued then, so nothing new; ok-905 confirms after cancellation, and its cancel was queued at 12:13, so nothing '
          'new; ok-990 is accepted for attempt 1 after the saga moved on with no booking to abandon, so its cancel is queued '
          'now', f"""
      r [label="rule: a booking we aren't using\\nis accepted or confirmed →\\nmake sure it's cancelled", fillcolor="{FILL['lb']}"];
      a [label="ok-881 confirms in attempt 2\\ncancel-booking:ok-881 exists\\nnothing new"];
      b [label="ok-905 confirms at 12:15, cancelled\\ncancel-booking:ok-905 exists\\nnothing new, logged"];
      c [label="ok-990 accepted for attempt 1\\nnever cancelled\\ncancel-booking:ok-990 queued", fillcolor="{FILL['cache']}"];
      r -> a; r -> b; r -> c;""", rankdir='TB')


def saga_simulation(n=4000, seed=7):
    """Sagas 2 step 6: random event sequences keep the four rules."""
    import random
    rnd = random.Random(seed)
    for _ in range(n):
        evs, bookings = [], ['b1', 'b2', 'b3']
        for _ in range(rnd.randint(1, 12)):
            t = rnd.choice(['booking-accepted', 'booking-confirmed', 'booking-rejected', 'deadline-passed',
                            'customer-cancelled', 'picked-up', 'delivered', 'compensated'])
            e = {'type': t, 'booking': rnd.choice(bookings), 'attempt': rnd.randint(1, 2)}
            evs.append(e)
        # compensated only comes from the runner once compensating; drop it otherwise
        s = {'state': 'booking', 'attempt': 1, 'booking': None}
        queued, keys, confirmed, picked = [('request-booking', 1)], {'request-booking:1'}, set(), None
        for e in evs:
            if e['type'] == 'compensated' and s['state'] != 'compensating':
                continue
            before = s['booking']
            s, cmds, ign = saga_decide(s, e)
            if e['type'] == 'booking-confirmed':
                confirmed.add(e['booking'])
            if e['type'] == 'picked-up' and not ign:
                picked = before
            for c in cmds:
                key = c[0] + ''.join(':' + str(x) for x in c[1:])
                if key not in keys:
                    keys.add(key)
                    queued.append(c)
        kinds = [c[0] for c in queued]
        assert not ('start-cooking' in kinds and 'release-order' in kinds)
        assert kinds.count('refund-payment') <= 1
        cancelled = {c[1] for c in queued if c[0] == 'cancel-booking'}
        active = s['booking'] if s['state'] in ('booking', 'booked', 'picked-up', 'delivered') else None
        for b in confirmed:
            assert b in cancelled or b == active or b == picked, (evs, b)


# ---------------------------------------------------------------- 26 CQRS (added 2026-12-10)

BOARD_COL = {'awaiting-rider': 'waiting-for-rider', 'pending': 'to-cook', 'ready': 'ready', 'collected': 'gone',
             'cancelled': 'gone'}


def board_apply(board, ev):
    """The upsert: changing fields only from a higher version; rider set once, in any order."""
    oid, v = ev['order'], ev['v']
    card = board.get(oid)
    if card is None:
        board[oid] = {'v': v, 'col': BOARD_COL[ev['status']], 'rider': ev.get('rider')}
        return
    if v > card['v']:
        card['col'] = BOARD_COL[ev['status']]
    card['v'] = max(card['v'], v)
    card['rider'] = card['rider'] or ev.get('rider')


def naive_apply(board, ev):
    board[ev['order']] = {'v': ev['v'], 'col': BOARD_COL[ev['status']], 'rider': ev.get('rider')}


PAID = {'order': 42, 'v': 2, 'status': 'awaiting-rider'}
BOOKED = {'order': 42, 'v': 3, 'status': 'pending', 'rider': 'Tunde'}
READY = {'order': 42, 'v': 4, 'status': 'ready'}


def cqrs_sides():
    graph('cqrs-sides', 'Write side: orders, Paystack, the ready button and the saga change orders, payments and '
          'delivery_sagas and write events to the outbox; the relay puts them on events:orders; read side: the projector '
          'fills kitchen_board, and the tablets read only that, one indexed query, no joins', f"""
      subgraph cluster_w {{ label="write side: keeps the rules"; fontname="{FONT}"; color="#9ca3af";
        cmd [label="POST /v2/orders, Paystack webhook,\\nready button, delivery saga", fillcolor="{FILL['client']}"];
        wt [label="orders, payments,\\ndelivery_sagas + outbox\\n(one transaction)", fillcolor="{FILL['db']}"]; cmd -> wt; }}
      st [label="relay → events:orders", fillcolor="{FILL['cache']}"];
      subgraph cluster_r {{ label="read side: shaped for one screen"; fontname="{FONT}"; color="#9ca3af";
        pj [label="kitchen-board projector\\nnewer version wins"]; kb [label="kitchen_board\\none row per card", fillcolor="{FILL['db']}"];
        tab [label="kitchen tablets\\nSELECT ... WHERE board_column <> 'gone'", fillcolor="{FILL['client']}"];
        pj -> kb -> tab; }}
      wt -> st -> pj;""", rankdir='TB')


def board_versions():
    good, naive = {}, {}
    for ev in (PAID, READY, BOOKED):                   # arrive out of order
        board_apply(good, ev)
        naive_apply(naive, ev)
    assert good[42] == {'v': 4, 'col': 'ready', 'rider': 'Tunde'}
    assert naive[42]['col'] == 'to-cook'               # cooked food shown as still to cook
    board_apply(good, READY)
    assert good[42] == {'v': 4, 'col': 'ready', 'rider': 'Tunde'}      # a repeat changes nothing
    # CQRS 1 quiz 1: v3 to-cook, then v5 ready, then v4 ready
    b = {7: {'v': 3, 'col': 'to-cook', 'rider': None}}
    board_apply(b, {'order': 7, 'v': 5, 'status': 'ready'})
    board_apply(b, {'order': 7, 'v': 4, 'status': 'ready'})
    assert b[7]['v'] == 5 and b[7]['col'] == 'ready'
    graph('board-versions', "Order 42's events arrive as paid v2, ready v4, booked v3: last-one-wins ends on to-cook; with the "
          'version rule ready v4 sets the column, booked v3 is too old for the column but fills in Tunde, and a repeat of '
          'ready changes nothing', f"""
      e [label="arrive: paid v2 (waiting-for-rider)\\nready v4 | booked v3 (rider Tunde)", fillcolor="{FILL['cache']}"];
      n [label="last one wins:\\nto-cook, v3\\ncooked food shown as to cook", fillcolor="{FILL['bad']}"];
      g [label="newer version wins:\\nready v4 sets the column;\\nbooked v3 too old for it,\\nbut rider set once: Tunde", fillcolor="{FILL['ok']}"];
      r [label="ready v4 again:\\nnot higher, nothing changes"];
      e -> n; e -> g -> r;""")


def replay_gap(order_paid_at, replay_reads_until, live_starts_at):
    in_replay = order_paid_at <= replay_reads_until
    in_live = order_paid_at >= live_starts_at
    return in_replay, in_live


def board_gap():
    assert replay_gap(10, 0, 20) == (False, False)     # replay first: in neither
    assert replay_gap(10, 20, 0) == (True, True)       # live first: in both
    b = {}
    for ev in (PAID, PAID):                            # applied twice: one row
        board_apply(b, ev)
    assert len(b) == 1 and b[42]['v'] == 2
    graph('board-gap', 'Replay first: history read up to 15:00:00, live group from 15:00:20, so an order paid at 15:00:10 is in '
          'neither; live first: live group from 15:00:00, history read up to 15:00:20, so it is in both and the version '
          'rule makes it one row', f"""
      subgraph cluster_a {{ label="replay first, then live"; fontname="{FONT}"; color="#9ca3af";
        a1 [label="replay reads\\nup to 15:00:00"]; a2 [label="order paid\\n15:00:10", fillcolor="{FILL['bad']}"];
        a3 [label="live group from\\n15:00:20"]; a1 -> a2 -> a3; ax [label="in neither:\\nnever counted", fillcolor="{FILL['bad']}"]; a2 -> ax; }}
      subgraph cluster_b {{ label="live first, then replay"; fontname="{FONT}"; color="#9ca3af";
        b1 [label="live group from\\n15:00:00"]; b2 [label="order paid\\n15:00:10", fillcolor="{FILL['ok']}"];
        b3 [label="replay reads\\nup to 15:00:20"]; b1 -> b2 -> b3; bx [label="in both: applied twice,\\none row", fillcolor="{FILL['ok']}"]; b2 -> bx; }}""",
          rankdir='TB')


def board_swap():
    graph('board-swap', 'Blue-green: the old board serves through the view kitchen_board_live; v2 is created, its group starts '
          'live, two days are replayed, the drift check passes, one transaction points the view at v2, the tablets '
          'reconnect, and the old group and table go a day later', f"""
      old [label="kitchen_board (old)\\nfilled by kitchen-board\\nread via kitchen_board_live", fillcolor="{FILL['db']}"];
      v2 [label="1. CREATE kitchen_board_v2"]; lv [label="2. group kitchen-board-v2\\nstarts live at $"];
      rp [label="3. replay 2 days\\ninto v2"]; ck [label="4. drift check:\\n0 rows", fillcolor="{FILL['ok']}"];
      sw [label="5. BEGIN; DROP VIEW;\\nCREATE VIEW ... v2; COMMIT", fillcolor="{FILL['lb']}"];
      tb [label="tablets reconnect:\\nsplit to-cook columns", fillcolor="{FILL['client']}"];
      gone [label="6. a day later: XGROUP DESTROY,\\nDROP old table"];
      old -> v2 [style=dashed, label="kitchen keeps using it"]; v2 -> lv -> rp -> ck -> sw -> tb -> gone;""", rankdir='TB')


# ---------------------------------------------------------------- 27 profiling and the event loop (added 2026-12-10)

def minute_waits(block_s, runs_per_min, rate=50, service_s=0.002):
    """One minute of GET /v2/menu at `rate` a second; the sales report blocks the loop for `block_s`, `runs_per_min` times.
    A request that arrives during a block waits for the rest of it, then takes its own 2 ms."""
    gap = 60 / runs_per_min
    waits = []
    for k in range(rate * 60):
        t = k / rate
        into = t % gap
        waits.append((block_s - into if into < block_s else 0) + service_s)
    return waits


def loop_block():
    w = minute_waits(3, 3)
    assert len(w) == 3000
    delayed = sum(1 for x in w if x > 0.002 + 1e-9)
    assert delayed == 450                                   # 3 blocks x 3 s x 50 a second
    assert round(p95_of(w, 0.5), 3) == 0.002                # half the customers: fine
    assert round(p95_of(w), 2) == 2.0                       # the p95: 2 s, so lesson 077's "p95 over 1 s" alert fires
    assert round(p95_of(w, 0.99), 1) == 2.8
    once = minute_waits(3, 1)
    assert round(p95_of(once), 3) == 0.002                  # one run a minute: 150 of 3,000 = 5%, the p95 just escapes
    graph('loop-block', 'One minute of menu requests at 50 a second while the sales report runs three times, 3 s each: '
          '450 of 3,000 requests arrive during a run and wait for the rest of it; the median stays 2 ms, the p95 becomes '
          '2 s and the p99 2.8 s', f"""
      a [label="12:40:00\\nreport runs 3 s\\n150 menu requests wait", fillcolor="{FILL['bad']}"];
      b [label="17 s free:\\nmenu answers in 2 ms", fillcolor="{FILL['ok']}"];
      c [label="12:40:20\\nreport again: 150 wait", fillcolor="{FILL['bad']}"];
      d [label="17 s free", fillcolor="{FILL['ok']}"];
      e [label="12:40:40\\nreport again: 150 wait", fillcolor="{FILL['bad']}"];
      r [label="the minute: 3,000 requests\\n450 waited (15%)\\nmedian 2 ms, p95 2 s, p99 2.8 s", fillcolor="{FILL['cache']}"];
      a -> b -> c -> d -> e -> r;""")


FLAME = {('handler',): 0, ('handler', 'pg query'): 0, ('handler', 'group in JS'): 0,
         ('handler', 'group in JS', 'toLocaleDateString'): 0, ('handler', 'group in JS', 'Array.filter'): 0,
         ('handler', 'JSON'): 0}
SAMPLES = ([('handler', 'group in JS', 'toLocaleDateString')] * 2100 + [('handler', 'group in JS', 'Array.filter')] * 600 +
           [('handler', 'group in JS')] * 60 + [('handler', 'JSON')] * 150 + [('handler',)] * 90)


def flame():
    total = {}
    for stack in SAMPLES:                                   # a sample counts for its function and every caller below it
        for i in range(1, len(stack) + 1):
            total[stack[:i]] = total.get(stack[:i], 0) + 1
    n = len(SAMPLES)
    assert n == 3000                                        # 3 s of CPU sampled every 1 ms
    pct = {k[-1]: round(100 * v / n) for k, v in total.items()}
    assert pct == {'handler': 100, 'group in JS': 92, 'toLocaleDateString': 70, 'Array.filter': 20, 'JSON': 5}
    W, X0, ROW = 560, 20, 34
    sv = Svg(W + 130, 3 * ROW + 90, 'A CPU profile of the sales report as a flame graph: the handler is 100% of 3,000 samples; '
             'grouping in JavaScript is 92%; toLocaleDateString inside it is 70%, the widest box at the top, and Array.filter '
             '20%; JSON is 5%; the database query is too small to see')
    rows = [[('handler', 0, 100)], [('group in JS', 0, 92), ('JSON', 92, 5)],
            [('toLocaleDateString', 0, 70), ('Array.filter', 70, 20)]]
    colors = ['#fde68a', '#fdba74', '#f87171']
    for depth, row in enumerate(rows):
        y = 40 + (2 - depth) * ROW
        for name, start, width in row:
            assert pct[name] == width
            x, w = X0 + W * start / 100, W * width / 100 - 2
            sv.rect(x, y, w, ROW - 4, colors[depth], stroke=INK, width=0.6)
            if w > 90:
                sv.text(x + 6, y + 21, f'{name} {width}%', 12.5, anchor='start')
            else:
                sv.text(x + w + 6, y + 21, f'{name} {width}%', 12.5, anchor='start')
    sv.text(X0, 24, 'wider = more of the CPU time; read the widest box at the top', 12.5, color='#6b7280', anchor='start')
    sv.text(X0, 3 * ROW + 70, 'bottom row: who called it; top row: what was actually running', 12, color='#6b7280', anchor='start')
    sv.save('ex-flame.svg', OUT)


def heap_series(hours, leak_mb_per_hour, base=90, saw=40):
    """Used heap sampled each 10 minutes: garbage collection makes a saw of `saw` MB; a leak lifts the floor."""
    pts = []
    for i in range(hours * 6 + 1):
        h = i / 6
        pts.append((h, base + leak_mb_per_hour * h + (saw if i % 2 else 0)))
    return pts


def heap_leak():
    reconnects_per_hour, kb_each = 300, 50
    leak = reconnects_per_hour * kb_each / 1000             # 15 MB an hour
    assert leak == 15
    assert round((512 - 90 - 40) / leak, 1) == 25.5         # a 512 MB container dies about a day after starting
    ok, bad = heap_series(8, 0), heap_series(8, leak)
    assert min(v for _, v in ok[1:]) == 90 and max(v for _, v in ok) == 130
    floors = [v for i, (_, v) in enumerate(bad) if i % 2 == 0]
    assert floors[-1] - floors[0] == 120                    # 8 hours x 15 MB
    W, H, X0, Y0 = 620, 260, 60, 220
    sv = Svg(W + 200, H + 40, 'Used heap over 8 hours: a healthy API saws between 90 and 130 MB as garbage is collected and '
             'always comes back down; with 300 kitchen reconnects an hour each leaking about 50 KB, the floor climbs 15 MB '
             'an hour, 120 MB in 8 hours, and a 512 MB container dies about 25 hours after starting')
    def xy(h, v):
        return X0 + h / 8 * W * 0.9, Y0 - v / 260 * 190
    for v in (0, 100, 200):
        x1, y = xy(0, v)
        sv.line(x1, y, X0 + W * 0.9, y, '#e5e7eb', 1)
        sv.text(X0 - 8, y + 4, f'{v} MB', 11, anchor='end', color='#6b7280')
    for series, color, label in ((ok, ACCENT, 'healthy: comes back down'), (bad, '#dc2626', 'leaking: the floor climbs')):
        d = 'M' + ' L'.join(f'{xy(h, v)[0]:.1f},{xy(h, v)[1]:.1f}' for h, v in series)
        sv.path(d, color, 2)
        hx, hy = xy(*series[-1])
        sv.text(hx + 6, hy + 4, label, 12, color=color, anchor='start')
    for h in range(0, 9, 2):
        x, _ = xy(h, 0)
        sv.text(x, Y0 + 18, f'{h} h', 11, color='#6b7280')
    sv.save('ex-heap-leak.svg', OUT)


# ---------------------------------------------------------------- 27 load testing (added 2026-12-10)

def lunch_total(stages, rate0=0):
    """Visits in a ramping-arrival-rate test: each stage moves linearly to its target, so its visits are the trapezium."""
    total, r = 0, rate0
    for seconds, target in stages:
        total += (r + target) / 2 * seconds
        r = target
    return total


LUNCH = [(600, 40), (1200, 40), (300, 0)]                   # 10 min up to 40 visits/s, 20 min at 40, 5 min down


def lunch_shape():
    assert lunch_total(LUNCH) == 66_000
    assert 40 / 4 == 10                                     # 1 visit in 4 orders: 10 orders a second at the peak
    W, H, X0, Y0 = 600, 230, 60, 190
    sv = Svg(W + 100, H + 30, "The lunch-rush test: visits a second rise from 0 to 40 over 10 minutes, stay at 40 for 20 "
             "minutes, and fall to 0 over 5; 66,000 visits in all, and at the peak 10 orders a second")
    pts, t, r = [(0, 0)], 0, 0
    for sec, target in LUNCH:
        t += sec
        pts.append((t, target))
    def xy(t, v):
        return X0 + t / 2100 * W, Y0 - v / 50 * 150
    sv.path('M' + ' L'.join(f'{xy(*p)[0]:.1f},{xy(*p)[1]:.1f}' for p in pts), PIX, 2.5, fill='#dbeafe')
    for v in (0, 20, 40):
        x, y = xy(0, v)
        sv.text(x - 8, y + 4, f'{v}/s', 11, anchor='end', color='#6b7280')
    for t, lab in ((0, '12:00'), (600, '12:10'), (1800, '12:30'), (2100, '12:35')):
        x, _ = xy(t, 0)
        sv.text(x, Y0 + 18, lab, 11, color='#6b7280')
    sv.text(X0 + W / 2, 40, '66,000 visits; at 40 visits/s, 1 in 4 orders = 10 orders/s', 12.5)
    sv.save('ex-lunch-shape.svg', OUT)


def closed_rate(users, response_s, think_s=0):
    return users / (response_s + think_s)


def open_closed():
    assert closed_rate(10, 0.25) == 40                      # fast server: 10 looping users send 40 a second
    assert closed_rate(10, 2) == 5                          # slow server: the same users send only 5
    graph('open-closed', 'Ten looping users (closed model) send 40 requests a second while answers take 250 ms, but only 5 '
          'a second when answers take 2 s, so the test eases off just when the server struggles; an arrival rate (open '
          'model) keeps sending 40 a second, like real customers who don\'t know the server is slow', f"""
      c [label="closed: 10 users,\\neach waits for its answer", fillcolor="{FILL['client']}"];
      c1 [label="answers in 250 ms:\\n10 / 0.25 = 40 a second", fillcolor="{FILL['ok']}"];
      c2 [label="answers in 2 s:\\n10 / 2 = 5 a second\\nthe test backs off", fillcolor="{FILL['bad']}"];
      o [label="open: 40 arrivals a second,\\nwhatever the answers do", fillcolor="{FILL['client']}"];
      o1 [label="answers in 2 s:\\nstill 40 a second\\nthe queue shows", fillcolor="{FILL['ok']}"];
      c -> c1; c -> c2; o -> o1;""")


def queue_after(arrive, capacity, seconds):
    return max(0, (arrive - capacity) * seconds)


def stress_steps():
    cap = 4 / 0.05                                          # 4 pool threads, 50 ms a hash: 80 logins a second
    assert cap == 80
    steps = [20, 40, 60, 80, 100, 120]
    q, waiting = [], 0
    for a in steps:                                         # a stepped test: each step starts with the last one's queue
        waiting += queue_after(a, cap, 120)
        q.append(waiting)
    assert q == [0, 0, 0, 0, 2400, 7200]
    assert q[-1] / cap == 90                                # the newest login waits 90 s
    bars_ex('stress-steps', 'Stress test on logins, 2 minutes per step: with 4 threads and 50 ms a hash the server does 80 '
            'a second; up to 80 nothing queues; at 100 a second 2,400 are waiting after the step; at 120 the queue carries '
            'on growing to 7,200, and the newest login waits 90 s', [f'{a}/s' for a in steps], [max(x, 1) for x in q],
            ' waiting at the end of the step', highlight=[4, 5], labels_override=[f'{int(x):,}' for x in q])


def bars_ex(name, title, labels, values, unit, highlight=(), labels_override=None, width=640):
    h = 70 + 40 * len(values)
    sv = Svg(width, h, title)
    vmax = max(values)
    x0, w = 120, width - 330
    for i, (lab, v) in enumerate(zip(labels, values)):
        y = 30 + i * 40
        sv.text(x0 - 10, y + 19, lab, 13, anchor='end')
        sv.rect(x0, y + 4, max(2, w * v / vmax), 22, '#f59e0b' if i in highlight else PIX)
        shown = labels_override[i] if labels_override else f'{v:,}'
        sv.text(x0 + w * v / vmax + 8, y + 20, shown + unit, 12.5, anchor='start', color='#6b7280')
    sv.save(f'ex-{name}.svg', OUT)


def spike(capacity, normal, peak, peak_s, shed_at=None):
    """Return (backlog at end of spike, refused, seconds to drain afterwards, worst wait in s)."""
    backlog, refused = 0, 0
    for _ in range(peak_s):
        backlog += peak - capacity
        if shed_at is not None and backlog > shed_at:
            refused += backlog - shed_at
            backlog = shed_at
    return backlog, refused, backlog / (capacity - normal), backlog / capacity


def spike_pic():
    q = spike(200, 40, 400, 30)
    assert q == (6000, 0, 37.5, 30.0)
    s = spike(200, 40, 400, 30, shed_at=200)               # refuse when the wait would pass 1 s
    assert s == (200, 5800, 1.25, 1.0)
    graph('spike', 'A promotion brings 400 requests a second for 30 s to a server that does 200: queued, 6,000 are waiting '
          'at the end, the last waited 30 s, and it takes 37.5 s more to recover at 40 a second; shedding at 1 s of queue '
          'keeps 200 waiting, refuses 5,800 at once with 503 and Retry-After, and recovers in 1.25 s', f"""
      sp [label="spike: 400/s for 30 s\\ncapacity 200/s, normal 40/s", fillcolor="{FILL['client']}"];
      qd [label="queue everything:\\n6,000 waiting, last waits 30 s\\n37.5 s to recover", fillcolor="{FILL['bad']}"];
      sh [label="shed past 1 s of queue:\\n200 waiting, worst wait 1 s\\n5,800 told 503 + Retry-After\\n1.25 s to recover", fillcolor="{FILL['ok']}"];
      sp -> qd; sp -> sh;""")


def soak_pool():
    rate, leak_one_in, pool = 20, 50_000, 10
    per_hour = rate * 3600 / leak_one_in
    assert per_hour == 1.44
    assert round(pool / per_hour, 2) == 6.94                # a 10-minute test never sees it; an 8-hour soak does
    assert rate * 600 / leak_one_in == 0.24
    bars_ex('soak-pool', 'One connection lost in every 50,000 requests, at 20 requests a second: a 10-minute test loses '
            '0.24 of a connection and passes; an 8-hour soak empties the pool of 10 after about 6.9 hours',
            ['10 minutes', '1 hour', '4 hours', '6.9 hours', '8 hours'],
            [0.24, 1.44, 5.76, 10, 10], '', highlight=[3, 4],
            labels_override=['0.24 of 10 lost: passes', '1.44 of 10 lost', '5.76 of 10 lost', 'all 10 lost: pool empty',
                             'all 10 lost: pool empty'])


# ---------------------------------------------------------------- 27 SLOs and chaos (added 2026-12-10)

PERIOD_H = 30 * 24


def budget_used(burn, hours):
    return burn * hours / PERIOD_H


def error_budget():
    orders, slo = 60_000, 0.995
    budget = round(orders * (1 - slo))
    assert budget == 300
    assert round(0.05 / (1 - slo), 6) == 10                 # 5% failing burns 10 times too fast
    assert PERIOD_H / 10 == 72                              # and empties the month in 3 days
    graph('error-budget', '30 days, about 60,000 orders, SLO 99.5% placed successfully: the budget is 300 failed orders; '
          '5% failing is a burn rate of 10 and spends the whole month in 3 days', f"""
      o [label="30 days: about 60,000\\norder attempts", fillcolor="{FILL['client']}"];
      s [label="SLO: 99.5% succeed\\n(not 5xx, under 800 ms)"];
      b [label="error budget:\\n0.5% x 60,000 = 300 orders", fillcolor="{FILL['cache']}"];
      r [label="5% failing right now:\\nburn rate 0.05 / 0.005 = 10\\nbudget gone in 720 / 10 = 72 h", fillcolor="{FILL['bad']}"];
      o -> s -> b -> r;""")


def burn_alerts():
    rules = [(14.4, 1, 'page'), (6, 6, 'page'), (1, 72, 'ticket')]
    used = [round(budget_used(b, h), 3) for b, h, _ in rules]
    assert used == [0.02, 0.05, 0.1]
    assert PERIOD_H / 14.4 == 50                            # at 14.4 the month's budget lasts 50 hours
    night_orders, failed = 5, 1
    assert (failed / night_orders) / 0.005 == 40            # one failure at night is a burn of 40: why we need a minimum count
    graph('burn-alerts', 'Three burn-rate alerts: 14.4 times too fast for 1 hour spends 2% of the month and pages; 6 times '
          'for 6 hours spends 5% and pages; once for 3 days spends 10% and opens a ticket; each also needs the short window '
          'still burning, and at least 50 orders in the hour, because 1 failure in 5 night orders is a burn of 40', f"""
      a [label="burn 14.4 over 1 h\\n(and over 5 min)\\n= 2% of the month", fillcolor="{FILL['bad']}"];
      b [label="burn 6 over 6 h\\n(and over 30 min)\\n= 5% of the month", fillcolor="{FILL['bad']}"];
      c [label="burn 1 over 3 days\\n(and over 6 h)\\n= 10% of the month", fillcolor="{FILL['cache']}"];
      p [label="page someone now", fillcolor="{FILL['lb']}"]; t [label="ticket for working hours", fillcolor="{FILL['client']}"];
      m [label="and only with 50+ orders\\nin the hour: 1 bad of 5\\nat night = burn 40", fillcolor="{FILL['client']}"];
      a -> p; b -> p; c -> t; m -> p [style=dashed];""", rankdir='LR')


def toxi_setup():
    graph('toxiproxy', 'Toxiproxy sits between the API and what it depends on: the API reaches Postgres at localhost:25432, '
          'the cache Redis at localhost:26379 and the fake Paystack at localhost:24010; a chaos script adds a toxic, '
          'latency, timeout or cut, through Toxiproxy\'s own API on 8474, while k6 sends the lunch rush', f"""
      k6 [label="k6: lunch rush", fillcolor="{FILL['client']}"];
      gw [label="gateway", fillcolor="{FILL['lb']}"]; api [label="api"];
      tx [label="toxiproxy\\n25432, 26379, 24010\\ncontrol API :8474", fillcolor="{FILL['cache']}"];
      ch [label="chaos/experiments.ts\\nadds and removes toxics", fillcolor="{FILL['client']}"];
      pg [label="postgres :5432", shape=cylinder, fillcolor="{FILL['db']}"]; cr [label="cache-redis :6380", fillcolor="{FILL['cache']}"];
      ps [label="fake Paystack :4010"];
      k6 -> gw -> api -> tx; tx -> pg; tx -> cr; tx -> ps; ch -> tx [style=dashed, label=":8474"];""")


def chaos_pool():
    trips, normal_ms, pool, orders_per_s = 5, 10, 10, 10
    hold = lambda extra_ms: trips * (normal_ms + extra_ms) / 1000
    cap = lambda extra_ms: pool / hold(extra_ms)
    assert hold(0) == 0.05 and cap(0) == 200
    assert hold(100) == 0.55 and round(cap(100), 1) == 18.2   # +100 ms: slower, still keeps up
    assert hold(200) == 1.05 and round(cap(200), 2) == 9.52   # +200 ms: 9.52 < 10 orders a second, the queue grows
    assert cap(200) < orders_per_s < cap(100)
    bars_ex('chaos-pool', 'Each order makes 5 trips to Postgres while holding one of 10 pool connections; with 10 ms a trip '
            'the pool can do 200 orders a second; with 100 ms added, 18.2; with 200 ms added, 9.52, below the lunch rush\'s '
            '10, so orders queue without limit', ['normal', '+100 ms', '+200 ms'], [200, 18.2, 9.52],
            ' orders/s the pool can do', highlight=[2], labels_override=['200', '18.2', '9.52'])


def backlog_drain():
    events_per_s, down_s, handle_per_s = 2, 300, 50
    backlog = events_per_s * down_s
    assert backlog == 600
    assert backlog / (handle_per_s - events_per_s) == 12.5
    graph('chaos-backlog', 'Notifications stopped for 5 minutes at 2 order events a second: 600 events wait in the stream, '
          'nothing is lost, and when it comes back it handles 50 a second while 2 more arrive, so it catches up in 12.5 s; '
          'receipts arrive late, not never', f"""
      d [label="notifications down 5 min\\n2 events/s keep arriving", fillcolor="{FILL['bad']}"];
      b [label="600 events wait\\nin events:orders\\n(pending, not lost)", fillcolor="{FILL['cache']}"];
      u [label="back up: handles 50/s,\\n2/s still arriving\\n600 / 48 = 12.5 s to catch up", fillcolor="{FILL['ok']}"];
      d -> b -> u;""")


# ---------------------------------------------------------------- 27 breaking it on purpose (added 2026-12-10)

RESET_MAX_PER_HOUR, RESET_LIFE_MIN = 3, 30


def reset_model(requests, clicks):
    """requests: minutes when a link was asked for; clicks: (link index, minute). Returns what each click gets."""
    sent, out = [], []
    for m in requests:
        recent = [x for x in sent if m - x < 60]
        if len(recent) >= RESET_MAX_PER_HOUR:
            sent.append(None)                               # same 202 to the caller, but nothing is sent
            continue
        sent.append(m)
    real = [m for m in sent if m is not None]
    for idx, at in clicks:
        m = sent[idx]
        if m is None:
            out.append('never sent')
        elif m != max(x for x in real if x <= at):
            out.append('replaced')
        elif at - m > RESET_LIFE_MIN:
            out.append('expired')
        else:
            out.append('works')
    return out


def reset_rules():
    got = reset_model([0, 5, 10, 15], [(0, 12), (2, 45), (2, 20), (3, 16)])
    assert got == ['replaced', 'expired', 'works', 'never sent']
    graph('reset-rules', 'Ada asks for reset links at 12:00, 12:05, 12:10 and 12:15: the 12:00 link clicked at 12:12 is '
          'replaced; the 12:10 link works at 12:20 and has expired at 12:45; the fourth request in an hour gets the same '
          'answer but sends nothing', f"""
      r [label="links asked for:\\n12:00, 12:05, 12:10, 12:15", fillcolor="{FILL['client']}"];
      a [label="12:00 link, clicked 12:12:\\nreplaced by a newer one", fillcolor="{FILL['bad']}"];
      b [label="12:10 link, clicked 12:20:\\nworks, once", fillcolor="{FILL['ok']}"];
      c [label="12:10 link, clicked 12:45:\\nexpired (30 min)", fillcolor="{FILL['bad']}"];
      d [label="12:15 request: 4th in an hour\\nsame 202, nothing sent", fillcolor="{FILL['cache']}"];
      r -> a; r -> b; r -> c; r -> d;""", rankdir='TB')


def token_ok(token_tv, current_tv, expired):
    return not expired and token_tv == current_tv


def session_end():
    # 11:58 login, token tv 3, lives until 12:13; 12:00 logout bumps tv to 4
    assert token_ok(3, 3, False)                            # 11:59: fine
    assert not token_ok(3, 4, False)                        # 12:01 with the check: refused
    without_check_minutes = 13
    assert without_check_minutes == 15 - 2
    assert token_ok(4, 4, False)                            # 12:05 new login gets tv 4 and works
    graph('session-end', 'Ada logs in at 11:58 and gets an access token with token version 3 that lives until 12:13; she logs '
          'out at 12:00, which bumps her version to 4; without a check the copied token works for 13 more minutes; with '
          'the version check it is refused at once, and a new login gets version 4', f"""
      l [label="11:58 login\\naccess token: tv 3, until 12:13", fillcolor="{FILL['client']}"];
      o [label="12:00 logout (or new password,\\nor account deleted): tv becomes 4", fillcolor="{FILL['lb']}"];
      w [label="without the check:\\nthe copied token works\\nuntil 12:13 (13 min)", fillcolor="{FILL['bad']}"];
      c [label="with the check:\\ntoken says 3, Ada is at 4\\n401 at once", fillcolor="{FILL['ok']}"];
      n [label="12:05 new login:\\ntv 4, works", fillcolor="{FILL['ok']}"];
      l -> o; o -> w; o -> c; o -> n;""", rankdir='TB')


SCENARIOS = {
    'part 1': ['sign up with an email already registered', 'wrong password many times', 'several reset links',
               'expired reset link', 'protected pages signed out', 'log out then the back button',
               'revoked after logout or deletion'],
    'part 2': ['every form empty', 'wrong file type', 'file too large', 'very long text', 'missing or invalid URLs',
               'every empty state', 'double tap pay and submit', 'refresh during a payment', 'slow connection',
               'disconnect halfway', 'signup, payment and reset emails', 'errors recorded', 'private data never sent',
               'restore a backup'],
    'frontend': ['small phone', 'keyboard only', 'images off', 'other browsers'],
}


def scenario_map():
    assert [len(v) for v in SCENARIOS.values()] == [7, 14, 4]
    assert sum(len(v) for v in SCENARIOS.values()) == 25
    p1 = '\\n'.join(SCENARIOS['part 1'])
    p2a = '\\n'.join(SCENARIOS['part 2'][:7])
    p2b = '\\n'.join(SCENARIOS['part 2'][7:])
    fe = '\\n'.join(SCENARIOS['frontend'])
    graph('scenario-map', 'The 25 scenarios: 7 about accounts and sessions in Breaking It 1, 14 about input, money, networks '
          'and operations in Breaking It 2, and 4 that need a browser, taught in the frontend subject', f"""
      all [label="25 scenarios", fillcolor="{FILL['client']}"];
      a [label="Breaking It 1: accounts (7)\\n{p1}", fillcolor="{FILL['svc']}"];
      b [label="Breaking It 2: input and money (7)\\n{p2a}", fillcolor="{FILL['svc']}"];
      c [label="Breaking It 2: networks and operations (7)\\n{p2b}", fillcolor="{FILL['svc']}"];
      f [label="frontend subject (4)\\n{fe}", fillcolor="{FILL['cache']}"];
      all -> a; all -> b; all -> c; all -> f;""", rankdir='TB')


OPS = [  # (operation, has body, secured, string fields without a max)
    ('POST /v2/orders', True, True, 0), ('PATCH /v2/orders/{id}', True, True, 0), ('POST /v2/menu', True, True, 0),
    ('PATCH /v2/menu/{id}', True, True, 0), ('POST /v2/auth/signup', True, False, 0), ('GET /v2/menu', False, False, 0),
    ('GET /v2/orders', False, True, 0), ('POST /v2/links', True, True, 0),
]


def openapi_walk():
    empty = [o for o, body, _, _ in OPS if body]
    secured = [o for o, _, sec, _ in OPS if sec]
    no_max = [o for o, *_, n in OPS if n]
    assert (len(empty), len(secured), len(no_max)) == (6, 6, 0)   # lesson 06 gave every text field a max
    graph('openapi-walk', 'One test file walks the committed openapi/v2.json: every operation with a body gets an empty body '
          'and must answer 400 (or 401 first); every operation marked secured gets no token and must answer 401; every '
          'string field must have a maxLength; in this sample of 8 operations that is 6 empty-body checks, 6 no-token checks, '
          'and every text field already has a maximum, from lesson 06', f"""
      doc [label="openapi/v2.json\\n(lesson 11, committed)", fillcolor="{FILL['db']}"];
      e [label="has a body?\\nsend {{}}: expect 400\\n(6 here)"];
      s [label="secured?\\nno token: expect 401\\n(6 here)"];
      m [label="string field?\\nmust have maxLength\\n(all have one: lesson 06)", fillcolor="{FILL['ok']}"];
      doc -> e; doc -> s; doc -> m;""")


RESULTS_2 = {  # scenario -> the gap it found, or None when the defence held on the first run
    'every form empty': None, 'wrong file type': None, 'file too large': None,
    'very long text': None, 'missing or invalid URLs': '20-digit id: a 500 from Postgres',
    'every empty state': None, 'double tap pay and submit': None,
    'refresh during a payment': None, 'slow connection': 'gateway kept Node\'s 300 s default',
    'disconnect halfway': None, 'signup, payment and reset emails': 'no signup email at all',
    'errors recorded': None, 'private data never sent': None, 'restore a backup': None,
}


def scenario_results():
    assert set(RESULTS_2) == set(SCENARIOS['part 2'])
    gaps = {k: v for k, v in RESULTS_2.items() if v}
    held = [k for k, v in RESULTS_2.items() if not v]
    assert (len(gaps), len(held)) == (3, 11)
    g = '\\n'.join(f'{k}: {v}' for k, v in gaps.items())
    h = '\\n'.join(held)
    graph('scenario-results', 'Breaking It 2\'s 14 scenarios on their first run: 11 defences held (empty forms, file type and '
          'size, long text, empty states, double taps, refresh mid-payment, disconnects, error records, private data, the backup '
          'restore) and 3 found a gap: a 20-digit id giving a 500, the gateway\'s default timeouts, and no signup email', f"""
      a [label="held on the first run (11)\\n{h}", fillcolor="{FILL['ok']}"];
      b [label="found a gap (3)\\n{g}", fillcolor="{FILL['bad']}"];
      a -> b [style=invis];""")


# ---------------------------------------------------------------- 28 scaling out (added 2026-12-10)
def lb_pick(policy, n=1000, gap_ms=10, dur_ms=(20, 2000, 20)):
    """Three API copies, copy 2 sick (2 s an answer). Return how many requests each copy got."""
    fins, per = [[], [], []], [0, 0, 0]
    for i in range(n):
        t = i * gap_ms
        if policy == 'round robin':
            c = i % 3
        else:                                                # least in-flight, ties to the first copy
            inflight = [sum(1 for f in fins[k] if f > t) for k in range(3)]
            c = min(range(3), key=lambda k: (inflight[k], k))
        fins[c].append(t + dur_ms[c])
        per[c] += 1
    return per


def scale_copies():
    graph('scale-copies', 'Three API copies in Compose: the gateway looks up the name api every 5 s and gets three addresses, '
          'checks /health/ready on each every 2 s, and sends each request to the healthy copy with the fewest requests in '
          'flight; workers, notifications and the databases are shared', f"""
      gw [label="gateway :8080\\nlooks up api every 5 s\\nchecks each copy every 2 s", fillcolor="{FILL['lb']}"];
      dns [label="Docker's DNS\\napi → 3 addresses", fillcolor="{FILL['client']}"];
      a1 [label="api copy 1"]; a2 [label="api copy 2"]; a3 [label="api copy 3"];
      sh [label="shared: Postgres, both Redis,\\nworker, notifications", fillcolor="{FILL['db']}"];
      gw -> dns [style=dashed, label="every 5 s"];
      gw -> a1 [label="fewest\\nin flight"]; gw -> a2; gw -> a3; a1 -> sh; a2 -> sh; a3 -> sh;""")


def lb_sick():
    rr, lif = lb_pick('round robin'), lb_pick('least in-flight')
    assert rr == [334, 333, 333] and lif == [500, 5, 495]
    assert lb_pick('round robin', n=600)[1] == 200                 # Scaling Out 1, quiz 2
    bars_ex('lb-sick', '1,000 requests in 10 s to three copies, copy 2 sick and taking 2 s per answer: round robin sends 333 '
            'customers to the sick copy, least in-flight sends 5',
            ['round robin', 'least in-flight'], [rr[1], lif[1]], ' customers waited 2 s', highlight=(0,))


GATEWAY_CHECK_S, GATEWAY_FAILS_TO_DROP, API_DRAIN_WAIT_S = 2, 1, 5


def rolling_drain():
    noticed = GATEWAY_CHECK_S * GATEWAY_FAILS_TO_DROP
    assert noticed < API_DRAIN_WAIT_S                           # the gateway stops sending before the copy stops listening
    steps = [(3, 0), (2, 1), (1, 2), (0, 3)]                     # (old, new) serving after each copy is replaced
    assert all(o + n == 3 for o, n in steps)
    serving_during = [o + n - 1 for o, n in steps[:-1]]          # while one copy is being replaced
    assert min(serving_during) == 2
    graph('rolling-drain', 'Replacing three copies one at a time: copy 1 gets SIGTERM and answers not ready; the gateway, checking '
          'every 2 s, stops sending to it within 2 s, before the copy stops listening at 5 s; the new copy 1 starts and '
          'becomes ready; then copy 2, then copy 3; at least two copies serve throughout', f"""
      s0 [label="3 old copies serving", fillcolor="{FILL['client']}"];
      t [label="copy 1: SIGTERM\\nreadiness → 503", fillcolor="{FILL['cache']}"];
      g [label="gateway notices\\nwithin 2 s, stops sending", fillcolor="{FILL['lb']}"];
      c [label="copy 1 stops listening at 5 s,\\nfinishes what it has", fillcolor="{FILL['cache']}"];
      n [label="new copy 1 ready\\n(2 old, 1 new)", fillcolor="{FILL['ok']}"];
      r [label="then copy 2, then copy 3\\n(never fewer than 2 serving)", fillcolor="{FILL['ok']}"];
      s0 -> t -> g -> c -> n -> r;""", rankdir='TB')


ONE_COPY = {   # what assumed one copy, and what happened with three
    'changed': ['metrics: scraping the name api hit a random copy', 'connections: 3 pools of 10, counted against Postgres',
                'photos: a volume works on one server only (MinIO next)', 'the gateway: now one door for three copies'],
    'fine as it is': ['caches: each copy\'s LocalCache, 30 s at most', 'breakers: each copy decides for itself',
                      'rate limits: in Redis since lesson 045', 'kitchen stream and chat: Redis pub/sub since lesson 049',
                      'idempotency, schedules, outbox: in Postgres'],
}


def one_copy():
    assert len(ONE_COPY['changed']) == 4 and len(ONE_COPY['fine as it is']) == 5
    a = '\\n'.join(ONE_COPY['changed'])
    b = '\\n'.join(ONE_COPY['fine as it is'])
    graph('one-copy', 'Going through Mama Put for things that assume one copy: four needed changing (metrics scraping, the '
          'Postgres connection count, photos on a local volume, the gateway as the one door) and five were already fine '
          '(per-copy caches and breakers, rate limits in Redis, streams through Redis pub/sub, idempotency, schedules and '
          'the outbox in Postgres)', f"""
      c [label="needed changing (4)\\n{a}", fillcolor="{FILL['bad']}"];
      f [label="already fine (5)\\n{b}", fillcolor="{FILL['ok']}"];
      c -> f [style=invis];""")


def prom_rate(samples):
    """Prometheus treats any drop in a counter as a restart: the new value is all new."""
    inc = 0
    for a, b in zip(samples, samples[1:]):
        inc += b - a if b >= a else b
    return inc


def scrape_random():
    # copies' real request counters at three scrapes 15 s apart: each copy gets +30 per 15 s
    copies = {1: [1000, 1030, 1060], 2: [400, 430, 460], 3: [700, 730, 760]}
    true_inc = sum(v[-1] - v[0] for v in copies.values())
    assert true_inc == 180
    seen = [copies[1][0], copies[2][1], copies[3][2]]           # "api" answered by copy 1, then 2, then 3
    assert seen == [1000, 430, 760] and prom_rate(seen) == 430 + 330
    per_copy = sum(prom_rate(v) for v in copies.values())
    assert per_copy == true_inc
    graph('scrape-random', 'Scraping the name api reaches a random copy each time: three scrapes see 1,000, then 430, then 760, '
          'which looks like a restart and an increase of 760 when the real increase was 180; scraping each copy separately '
          'gives three series whose increases add up to exactly 180', f"""
      bad [label="scrape api:9464\\nsees 1,000 → 430 → 760\\n\\"a restart\\", +760", fillcolor="{FILL['bad']}"];
      good [label="scrape each copy (dns_sd)\\n1,000→1,060 · 400→460 · 700→760\\n+60 +60 +60 = +180", fillcolor="{FILL['ok']}"];
      bad -> good [label="fix"];""")


PG_MAX, PG_RESERVED, POOL = 100, 3, 10
OTHER_POOLS = {'worker': 10, 'notifications': 10}


def pg_budget(copies):
    return copies * POOL + sum(OTHER_POOLS.values())


def pg_budget_pic():
    usable = PG_MAX - PG_RESERVED
    assert pg_budget(3) == 50 and pg_budget(3) <= usable
    max_copies = (usable - sum(OTHER_POOLS.values())) // POOL
    assert max_copies == 7 and pg_budget(8) == 100 > usable
    assert (usable - sum(OTHER_POOLS.values())) // 8 == 9        # Scaling Out 2, quiz 2: pools of 8
    bars_ex('pg-budget', 'Postgres allows 100 connections and keeps 3 for its superuser: three API copies with pools of 10 plus '
            'the worker and notifications use 50; seven copies use 90; an eighth would need 100, three more than there are',
            ['1 copy', '3 copies', '7 copies', '8 copies'], [pg_budget(1), pg_budget(3), pg_budget(7), pg_budget(8)],
            ' of 97 connections', highlight=(3,))


# ---------------------------------------------------------------- 28 read replicas and partitioning (added 2026-12-10)
FRESH_S, LAG_LIMIT_S = 5, 5


def read_from(user_wrote_s_ago, replica_lag_s, route_ok_for_replica=True):
    if not route_ok_for_replica:
        return 'primary'
    if user_wrote_s_ago is not None and user_wrote_s_ago < FRESH_S:
        return 'primary'
    if replica_lag_s >= LAG_LIMIT_S:
        return 'primary'
    return 'replica'


def replica_setup():
    graph('replica-setup', 'A read replica: the primary takes every write and streams its write-ahead log to the replica, which '
          'replays it and answers reads; the replica was started from a pg_basebackup copy and connects as the replicator '
          'user; the API has two pools, one for each', f"""
      api [label="API copy\\nwritePool · readPool"];
      p [label="postgres (primary)\\nevery write", shape=cylinder, fillcolor="{FILL['db']}"];
      r [label="postgres-replica\\nread only, replays the WAL", shape=cylinder, fillcolor="{FILL['db']}"];
      api -> p [label="writes, fresh reads"]; api -> r [label="reads that can be\\na moment old"];
      p -> r [label="WAL stream\\n(replicator user)"];""")


def replica_route():
    assert read_from(None, 0.3) == 'replica'
    assert read_from(0.1, 0.3) == 'primary'                     # Ada just ordered
    assert read_from(6, 0.3) == 'replica'
    assert read_from(None, 7) == 'primary'                      # replica too far behind
    assert read_from(None, 0.1, route_ok_for_replica=False) == 'primary'
    assert LAG_LIMIT_S <= FRESH_S                               # a replica allowed to serve is never further behind than the window
    graph('replica-route', 'Where a read goes: writes and the routes marked primary-only always go to the primary; a customer '
          'who wrote in the last 5 s reads from the primary; otherwise the replica answers, unless it is 5 s or more behind', f"""
      q [label="a read", fillcolor="{FILL['client']}"];
      a [label="route marked\\nprimary-only?"]; b [label="this customer wrote\\nin the last 5 s?"];
      c [label="replica 5 s or\\nmore behind?"];
      P [label="primary", shape=cylinder, fillcolor="{FILL['db']}"]; R [label="replica", shape=cylinder, fillcolor="{FILL['db']}"];
      q -> a; a -> P [label="yes"]; a -> b [label="no"]; b -> P [label="yes"]; b -> c [label="no"];
      c -> P [label="yes"]; c -> R [label="no"];""", rankdir='TB')


def read_your_writes():
    order_at, lag, read_at = 0.000, 0.300, 0.100
    assert read_at < order_at + lag                             # the replica hasn't got the order yet
    assert read_from(read_at - order_at, lag) == 'primary'
    graph('read-your-writes', 'Ada places an order at 12:00:00.000; the replica is 300 ms behind and has it at 12:00:00.300; her '
          'app reloads her orders at 12:00:00.100; from the replica the new order is missing; with the 5-second rule her '
          'read goes to the primary and the order is there', f"""
      w [label="12:00:00.000\\nAda's order written\\n(primary)", fillcolor="{FILL['client']}"];
      r [label="12:00:00.100\\nher app reloads My orders"];
      bad [label="from the replica:\\nno order yet (it arrives at .300)", fillcolor="{FILL['bad']}"];
      good [label="wrote 0.1 s ago < 5 s:\\nprimary, order there", fillcolor="{FILL['ok']}"];
      w -> r; r -> bad [label="without the rule"]; r -> good [label="with it"];""")


from datetime import date  # noqa: E402

RETENTION_DAYS = 90


def month_end(y, m):
    nxt = date(y + (m == 12), m % 12 + 1, 1)
    return nxt - timedelta(days=1)


def droppable(y, m, today):
    return (today - month_end(y, m)).days > RETENTION_DAYS


def outbox_partitions():
    before_last = date(2026, 12, 31)                             # the old table, attached as "everything before 2027"
    assert before_last + timedelta(days=90) == date(2027, 3, 31)  # so it is dropped on 1 April
    mar_last = month_end(2027, 3)
    assert mar_last + timedelta(days=90) == date(2027, 6, 29)
    assert not droppable(2027, 3, date(2027, 6, 29)) and droppable(2027, 3, date(2027, 6, 30))
    assert not droppable(2027, 4, date(2027, 6, 30))
    assert not droppable(2027, 4, date(2027, 7, 29)) and droppable(2027, 4, date(2027, 7, 30))   # Partitioning, quiz 1
    assert months_touched(date(2027, 6, 10), 26) == ['2027_05', '2027_06']                       # quiz 2: since 15 May
    graph('outbox-partitions', 'The outbox split by month, as it looks in June 2027: on 30 June March\'s newest event is 91 '
          'days old, so the whole partition is detached from outbox and attached to event_archive, with no rows copied; '
          'April, May and June stay; July was made ahead of time on 20 June; the old table, attached as everything before '
          'January 2027, moved the same way on 1 April', f"""
      t [label="outbox (partitioned by occurred_at)", fillcolor="{FILL['client']}"];
      ar [label="event_archive\\n(same columns, by month)", fillcolor="{FILL['db']}", shape=cylinder];
      b [label="outbox_before_2027_01\\nmoved 1 Apr 2027", fillcolor="{FILL['client']}", style="rounded,dashed"];
      s [label="outbox_2027_03\\nmoved 30 Jun\\n(newest row 91 days old)", fillcolor="{FILL['cache']}"];
      o [label="outbox_2027_04"]; n [label="outbox_2027_05"]; d [label="outbox_2027_06\\n(new events land here)", fillcolor="{FILL['ok']}"];
      j [label="outbox_2027_07\\nmade on 20 Jun", fillcolor="{FILL['cache']}"];
      t -> o; t -> n; t -> d; t -> j;
      t -> s [style=dashed, label="DETACH"]; s -> ar [label="ATTACH"]; b -> ar [style=dashed];""", rankdir='TB')


def months_touched(today, days):
    start = today - timedelta(days=days)
    out, y, m = [], start.year, start.month
    while (y, m) <= (today.year, today.month):
        out.append(f'{y}_{m:02d}')
        y, m = y + (m == 12), m % 12 + 1
    return out


def partition_prune():
    today = date(2027, 6, 10)
    assert months_touched(today, 7) == ['2027_06']
    assert months_touched(today, 30) == ['2027_05', '2027_06']
    assert months_touched(today, 90) == ['2027_03', '2027_04', '2027_05', '2027_06']
    graph('partition-prune', 'On 10 June 2027, a replay of the last 7 days reads only June\'s partition; the last 30 days '
          'read May and June; a query with no occurred_at condition must read every partition', f"""
      a [label="last 7 days\\n(from 3 Jun)", fillcolor="{FILL['client']}"]; b [label="last 30 days\\n(from 11 May)", fillcolor="{FILL['client']}"];
      c [label="no date at all\\n(by id only)", fillcolor="{FILL['bad']}"];
      d [label="outbox_2027_06", fillcolor="{FILL['ok']}"]; n [label="outbox_2027_05", fillcolor="{FILL['ok']}"];
      all [label="every partition", fillcolor="{FILL['bad']}"];
      a -> d; b -> n; b -> d; c -> all;""")


def attach_old():
    graph('attach-old', 'Turning the outbox into a partitioned table in December without copying it: add a CHECK that every '
          'row is before 1 January 2027 (checked once, while writes continue), make a new partitioned table, attach the old '
          'table as the partition for everything before January (no scan, thanks to the CHECK), add the January and '
          'February partitions, then swap the names in one short transaction', f"""
      a [label="1. CHECK (occurred_at < '2027-01-01')\\nNOT VALID, then VALIDATE", fillcolor="{FILL['client']}"];
      b [label="2. outbox_new\\nPARTITION BY RANGE (occurred_at)"];
      c [label="3. ATTACH old outbox\\nFOR VALUES FROM (MINVALUE)\\nTO ('2027-01-01'): no scan"];
      d [label="4. January, February\\npartitions made"];
      e [label="5. rename in one\\nshort transaction", fillcolor="{FILL['ok']}"];
      a -> b -> c -> d -> e;""", rankdir='TB')


# ---------------------------------------------------------------- 29 DNS and TLS (added 2026-12-10)
DNS_RECORDS = [('A', 'api', '203.0.113.10'), ('AAAA', 'api', '2001:db8::10'), ('CAA', '@', '0 issue "letsencrypt.org"'),
               ('TXT', '@', 'v=spf1 include:<email provider> -all'), ('TXT', '<selector>._domainkey', 'DKIM public key'),
               ('TXT', '_dmarc', 'v=DMARC1; p=quarantine')]


def dns_records():
    assert sum(1 for t, *_ in DNS_RECORDS if t == 'TXT') == 3
    rows = '\\l'.join(f'{t:5} {n:22} {v}'.replace('"', '\\"') for t, n, v in DNS_RECORDS) + '\\l'
    graph('dns-records', 'Mama Put\'s DNS records: A and AAAA send api.mamaput.example to the server\'s addresses; CAA lets only '
          'Let\'s Encrypt issue certificates; three TXT records (SPF, DKIM, DMARC) let mail servers trust the receipts '
          'notifications sends', f"""
      z [label="mamaput.example\\l{rows}", fillcolor="{FILL['client']}", fontname="monospace"];
      w [label="web: A, AAAA, CAA", fillcolor="{FILL['lb']}"]; m [label="email: SPF, DKIM, DMARC", fillcolor="{FILL['cache']}"];
      z -> w; z -> m;""")


def ttl_move():
    old_ttl, new_ttl = 3600, 300
    lower_at = -26 * 3600                                       # a day and a bit before the move
    assert -lower_at >= old_ttl                                  # every cached copy of the old TTL has expired by the move
    quiz_ttl, quiz_move_h = 7200, 10                             # quiz 1: lower by 08:00 for a 10:00 move
    assert quiz_move_h - quiz_ttl / 3600 == 8
    worst_stale_after_move = new_ttl
    assert worst_stale_after_move == 300
    graph('ttl-move', 'Moving api to a new server: lower the TTL from 3,600 s to 300 s a day before, so every resolver\'s copy '
          'of the long TTL has expired; change the address; for at most 300 s some phones still use the old server, which '
          'keeps running until the old address stops getting traffic', f"""
      a [label="a day before:\\nTTL 3,600 → 300", fillcolor="{FILL['client']}"];
      b [label="move: A record →\\nthe new address"];
      c [label="up to 300 s:\\nsome phones still on the old one", fillcolor="{FILL['cache']}"];
      d [label="old server idle:\\nturn it off; TTL back to 3,600", fillcolor="{FILL['ok']}"];
      a -> b -> c -> d;""")


def cert_renewal():
    issued = date(2026, 12, 14)
    life = 90
    expires = issued + timedelta(days=life)
    renew = expires - timedelta(days=life // 3)
    assert expires == date(2027, 3, 14) and renew == date(2027, 2, 12)
    q = date(2027, 3, 16) + timedelta(days=90)                   # the lesson's quiz 3
    assert q == date(2027, 6, 14) and q - timedelta(days=30) == date(2027, 5, 15)
    graph('cert-renewal', 'Caddy\'s certificate for api.mamaput.example: issued 14 December 2026, valid 90 days to 14 March '
          '2027; Caddy renews when a third of its life is left, on 12 February, so a failed renewal has 30 days of retries '
          'before anything expires', f"""
      i [label="14 Dec 2026\\nissued (HTTP-01 on port 80)", fillcolor="{FILL['ok']}"];
      r [label="12 Feb 2027\\nrenewal starts (30 days left)", fillcolor="{FILL['cache']}"];
      e [label="14 Mar 2027\\nwould expire", fillcolor="{FILL['bad']}"];
      i -> r [label="60 days"]; r -> e [label="30 days of retries"];""")


# ---------------------------------------------------------------- 29 Kubernetes and Terraform (added 2026-12-10)
def k8s_objects():
    graph('k8s-objects', 'Mama Put on Kubernetes: the Ingress (Traefik, with cert-manager\'s certificate) sends traffic to the '
          'gateway Service; the gateway finds API pods through a headless Service; each Deployment keeps its pods running; '
          'migrations run as a Job before each rollout; settings come from a ConfigMap and a Secret; Postgres and Redis stay '
          'on their own servers', f"""
      ing [label="Ingress (Traefik)\\nTLS from cert-manager", fillcolor="{FILL['lb']}"];
      gws [label="Service gateway"]; gw [label="Deployment gateway\\n2 pods"];
      apis [label="headless Service api\\n(DNS → ready pod IPs)"]; api [label="Deployment api\\n3 pods"];
      wk [label="Deployment worker · notifications"]; job [label="Job migrate\\n(before each rollout)", fillcolor="{FILL['client']}"];
      cfg [label="ConfigMap + Secret", fillcolor="{FILL['cache']}"];
      data [label="data servers:\\nPostgres primary + replica, Redis ×2", shape=cylinder, fillcolor="{FILL['db']}"];
      ing -> gws -> gw -> apis -> api; api -> data; wk -> data; job -> data; cfg -> api [style=dashed]; cfg -> gw [style=dashed];""",
          rankdir='TB')


def rolling_steps(replicas, surge, unavailable):
    """Kubernetes rolling update, one pod at a time; returns (old ready, new ready) after each step."""
    old, new, steps = replicas, 0, [(replicas, 0)]
    while new < replicas:
        new += 1                                                 # surge: a new pod becomes ready
        steps.append((old, new))
        if old > 0 and old + new > replicas + surge - 1:
            old -= 1                                             # then an old pod is removed
            steps.append((old, new))
    return steps


def k8s_rolling():
    steps = rolling_steps(3, 1, 0)
    assert steps == [(3, 0), (3, 1), (2, 1), (2, 2), (1, 2), (1, 3), (0, 3)]
    assert min(o + n for o, n in steps) == 3 and max(o + n for o, n in steps) == 4
    q = rolling_steps(4, 1, 0)                                        # quiz: 4 replicas
    assert min(o + n for o, n in q) == 4 and max(o + n for o, n in q) == 5
    label = '\\n'.join(f'old {o} · new {n}  ({o + n} ready)' for o, n in steps)
    graph('k8s-rolling', 'A rolling update with 3 replicas, maxSurge 1 and maxUnavailable 0: a new pod must be ready before an '
          'old one goes; there are never fewer than 3 ready pods and never more than 4 pods in all', f"""
      s [label="{label}", fillcolor="{FILL['client']}", fontname="monospace"];
      r [label="maxSurge 1: at most 4 pods\\nmaxUnavailable 0: never under 3 ready", fillcolor="{FILL['ok']}"];
      s -> r;""")


PRESTOP_S, APP_DEADLINE_S, K8S_GRACE_S = 5, 20, 30


def pod_stop():
    assert PRESTOP_S + APP_DEADLINE_S < K8S_GRACE_S
    assert 10 + 25 > K8S_GRACE_S                                     # quiz: preStop 10 s + 25 s deadline is killed at 30 s
    assert PRESTOP_S >= 5                                       # the gateway re-reads the headless Service every 5 s
    graph('pod-stop', 'When Kubernetes stops an API pod: it leaves the headless Service at once; the preStop hook sleeps 5 s, '
          'long enough for the gateway\'s next 5-second lookup; then SIGTERM starts lesson 085\'s shutdown with its own 20-s '
          'deadline; 5 + 20 = 25 s fits inside the 30-s grace period, after which Kubernetes would kill it', f"""
      a [label="0 s: pod terminating\\nremoved from Service DNS", fillcolor="{FILL['cache']}"];
      b [label="preStop: sleep 5 s\\n(gateway's next lookup)"];
      c [label="5 s: SIGTERM\\nlesson 28's shutdown, 20-s deadline"];
      d [label="by 25 s: exited", fillcolor="{FILL['ok']}"]; e [label="30 s: SIGKILL\\n(never reached)", fillcolor="{FILL['bad']}"];
      a -> b -> c -> d; d -> e [style=dashed];""")


TF_RESOURCES = {'hcloud_ssh_key': 1, 'hcloud_network': 1, 'hcloud_network_subnet': 1, 'hcloud_firewall': 2,
                'hcloud_server': 5, 'hcloud_load_balancer': 1, 'hcloud_load_balancer_network': 1,
                'hcloud_load_balancer_service': 2, 'hcloud_load_balancer_target': 1, 'cloudflare_dns_record': 2}


def tf_plan():
    total = sum(TF_RESOURCES.values())
    assert total == 17 and TF_RESOURCES['hcloud_server'] == 3 + 2   # 3 cluster nodes, 2 data servers
    assert total + 1 == 18                                           # quiz: a fourth node adds exactly one resource
    graph('tf-plan', 'What the Terraform files describe: an SSH key, one private network, two firewalls (SSH and the Kubernetes '
          'API from your address only), five servers (three cluster nodes, two data servers), a load balancer on the private '
          'network sending ports 80 and 443 to the nodes, and DNS A and AAAA records for api: 17 resources, with the state '
          'in a locked bucket', f"""
      dns [label="DNS: api A + AAAA\\n→ the load balancer", fillcolor="{FILL['client']}"];
      lb [label="load balancer\\n:80 :443 → nodes, privately\\n(PROXY protocol)", fillcolor="{FILL['lb']}"];
      k [label="3 cluster nodes (k3s servers)\\npublic: only 22 and 6443, from you"];
      d [label="2 data servers\\nPostgres + replica, Redis, MinIO\\npublic: only 22, from you", shape=cylinder, fillcolor="{FILL['db']}"];
      st [label="state: a private bucket,\\nlocked while in use", fillcolor="{FILL['cache']}"];
      dns -> lb -> k -> d [label="private network\\n10.0.1.0/24"]; st -> k [style=dashed, label="remembers ids"];""")


def tf_flow():
    graph('tf-flow', 'Changing infrastructure: a pull request runs terraform plan and posts what would change; merging to main '
          'waits for a person\'s approval, then applies exactly the plan that was reviewed; every night a plan with '
          '-detailed-exitcode reports drift (exit code 2) if someone changed something by hand', f"""
      pr [label="pull request:\\nfmt, validate, plan\\nplan posted for review", fillcolor="{FILL['client']}"];
      ap [label="merge to main:\\napproval, then apply\\nthe reviewed plan", fillcolor="{FILL['ok']}"];
      dr [label="nightly:\\nplan -detailed-exitcode\\n2 = drift, alert", fillcolor="{FILL['cache']}"];
      pr -> ap; ap -> dr [style=dashed];""")


# ---------------------------------------------------------------- optional ORM lessons (014-014d)

def orm_spectrum_ex():
    graph('orm-spectrum', 'Four ways to reach Postgres from Express: pg, where you write every query and map every row; '
          'Kysely, a typed query builder where you still write the queries; Drizzle, a schema in TypeScript with an '
          'SQL-shaped builder; and Prisma, where a generated client writes the SQL from your schema', f"""
      pg [label="pg\\nyou write every query\\nand map every row", fillcolor="{FILL['client']}"];
      ky [label="Kysely\\ntyped query builder\\nyou still write the queries"];
      dz [label="Drizzle\\nschema in TypeScript\\nSQL-shaped query builder"];
      pr [label="Prisma\\nschema.prisma + generated client\\nthe client writes the SQL", fillcolor="{FILL['ok']}"];
      pg -> ky -> dz -> pr [label="more of the SQL is written for you, less of it you can see"];""")


def prisma_map():
    graph('prisma-map', 'Prisma in Mama Put: schema.prisma describes the same dishes and orders tables as migrations 001 and 002, '
          'prisma generate builds a typed client, and a Prisma menu repository implements the same MenuRepository type, so services '
          'and routes never notice; the pg repository stays in the project for comparison', f"""
      sc [label="prisma/schema.prisma\\nmodels matching migrations 001/002", fillcolor="{FILL['client']}"];
      gen [label="prisma generate\\nbuilds the client in src/generated/prisma"];
      repo [label="menu.prisma-repository.ts\\nthe MenuRepository, made by Prisma"];
      iface [label="MenuRepository type\\nunchanged: services never notice", fillcolor="{FILL['ok']}"];
      old [label="menu.pg-repository.ts\\nstays, kept for comparison", style="rounded,dashed,filled"];
      sc -> gen -> repo -> iface; old -> iface [style=dashed];""")


def prisma_orders():
    graph('prisma-orders', 'Placing an order with Prisma: one interactive transaction reads the dish price, runs a guarded '
          'updateMany that only decrements portions_left when enough remain (a count of zero means too late), then creates the order; '
          'the raw SQL version from Data with PostgreSQL 3 is the escape hatch that also returns the price in the same statement', f"""
      tx [label="$transaction, interactive\\none transaction: everything or nothing", fillcolor="{FILL['client']}"];
      upd [label="dish.updateMany\\nwhere available and portionsLeft >= quantity\\ndecrement; count 0 = too late"];
      ord [label="order.create\\ncharged at the price read\\ninside the transaction", fillcolor="{FILL['ok']}"];
      raw [label="$queryRaw escape hatch\\nUPDATE ... RETURNING price_naira\\nthe exact statement from lesson 013", style="rounded,dashed,filled"];
      tx -> upd -> ord; upd -> raw [style=dashed, label="when the price must come back\\nin the same statement"];""")


def drizzle_map():
    graph('drizzle-map', 'Drizzle in Mama Put: a schema in TypeScript describes the same tables as migrations 001 and 002, '
          'drizzle-kit can generate the SQL for it to read before it runs, and a Drizzle menu repository implements the same '
          'MenuRepository type, so services and routes never notice', f"""
      sc [label="src/db/schema.ts\\npgTable dishes and orders\\nthe same tables as 001/002", fillcolor="{FILL['client']}"];
      kit [label="drizzle-kit generate\\nprints SQL you can read\\nbefore anything runs it"];
      repo [label="menu.drizzle-repository.ts\\nthe MenuRepository, made by Drizzle"];
      iface [label="MenuRepository type\\nunchanged: services never notice", fillcolor="{FILL['ok']}"];
      sc -> kit [label="optional"]; kit -> repo [style=dashed];
      sc -> repo -> iface;""")


def drizzle_orders():
    graph('drizzle-orders', 'Placing an order with Drizzle: one transaction runs a guarded UPDATE ... RETURNING that takes the '
          'portions and hands back the price in the same statement, then inserts the order; no row back means too late, and the '
          'transaction rolls back', f"""
      tx [label="db.transaction\\none transaction: everything or nothing", fillcolor="{FILL['client']}"];
      upd [label="update dishes set portions_left = portions_left - ?\\nwhere available and portions_left >= ?\\nreturning price_naira"];
      ord [label="insert the order\\ncharged at the returned price", fillcolor="{FILL['ok']}"];
      non [label="no row back\\ntoo late: return null,\\nthe transaction rolls back"];
      tx -> upd -> ord; upd -> non [style=dashed, label="0 rows"];""")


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
              login_limit, upload, idempotency_retry, idempotency_cases, test_kinds, test_db,
              payment_flow, webhook_in, webhook_out, queue, sweeper, cache_aside, generations, polling_cost, pubsub,
              graphql_doors, dataloader, grpc_call, grpc_status,
              mcp_roles, mcp_stateless, mcp_login, quote_confirm, blast_radius,
              service_split, outbox, consumer_groups, pending,
              in_flight_pic, retry_layers, breaker, call_layers, service_token,
              redact, one_id, cardinality, p95, trace_pic,
              config_check, health, shutdown, db_users, docker_cache, compose,
              ci_pipeline, image_tags, production, deploy_script, expand_contract,
              lost_restock, order_edit_lock, snapshot, write_skew, deadlock,
              kitchen_plan, index_order, concurrently, index_cost, trigram,
              cron_tz, slot_claim, catch_up, ledger_pic, refund_states, day_window, reconcile_pic,
              base62_pic, redirect_pic, hot_link, click_flush, ws_upgrade, chat_seq, ws_servers, backpressure,
              phone_gap,
              quiet_hours, marketing_limit, channel_fallback, rabbit_layout, rabbit_retries,
              kafka_partitions, kafka_blocking, gateway_routes, gateway_request,
              saga_styles, saga_states, saga_happy, saga_timeout, saga_late, saga_simulation,
              cqrs_sides, board_versions, board_gap, board_swap,
              loop_block, flame, heap_leak, lunch_shape, open_closed, stress_steps, spike_pic, soak_pool,
              error_budget, burn_alerts, toxi_setup, chaos_pool, backlog_drain,
              reset_rules, session_end, scenario_map, openapi_walk, scenario_results,
              scale_copies, lb_sick, rolling_drain, one_copy, scrape_random, pg_budget_pic,
              replica_setup, replica_route, read_your_writes, outbox_partitions, partition_prune, attach_old,
              dns_records, ttl_move, cert_renewal, k8s_objects, k8s_rolling, pod_stop, tf_plan, tf_flow,
              orm_spectrum_ex, prisma_map, prisma_orders, drizzle_map, drizzle_orders):
        f()
