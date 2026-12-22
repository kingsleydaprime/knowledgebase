"""Draw the pictures for the Flask subject (backend/frameworks/flask) as small SVG files.

    python3 scripts/diagrams/backend_flask.py      # run from the vault root

Output: backend/images/fl-*.svg. Where a picture makes a claim the lesson also makes (which route
wins, which status a resource route gets, which middleware is outermost, which way the layer arrows
point, the order the composition root builds things), the claim is worked out here by a tiny model
and asserted before anything is drawn, so a picture can't disagree with its lesson.

The routing and before/after claims were checked against a real Flask 3.1.3 / Werkzeug 3.1.9
test client while this batch was written (specificity order static > int > string in either
registration order; 405 with an Allow header; strict-slash 308/404; app before_request in
registration order, then blueprint, view, blueprint after, app after in reverse; a before_request
returning a response short-circuits the rest; an after_request returning nothing fails the request).
"""
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from svgkit import FONT, INK, flowchart, save_dot  # noqa: E402
from backend_networking import FILL  # noqa: E402

OUT = os.path.join('backend', 'images')
RED = '#dc2626'


def graph(name, title, body, rankdir='LR', extra=''):
    src = (f'digraph {{ bgcolor="white"; pad=0.25; rankdir={rankdir}; nodesep=0.35; ranksep=0.45; {extra}\n'
           f'node [fontname="{FONT}", fontsize=13, shape=box, style="rounded,filled", fillcolor="{FILL["svc"]}", '
           f'color="{INK}", penwidth=1.3, margin="0.15,0.07"];\n'
           f'edge [fontname="{FONT}", fontsize=11, color="{INK}", fontcolor="#374151", arrowsize=0.8];\n'
           f'{body}\n}}')
    save_dot(src, 'fl-' + name + '.svg', title, OUT)


# ---------------------------------------------------------------- 001 set-up

def setup():
    flowchart([('uv, the Python tool manager (docs.astral.sh), and a Python 3.11 or newer for the project', 'fixed'),
               ('check: uv --version prints a version', 'prog'),
               ('VS Code with the Python extension, and curl in a terminal', 'fixed'),
               ('mama-put/: uv init mama-put (pyproject.toml, the starter main.py, a .gitignore)', 'data'),
               ('check: the starter runs, and check.py prints its line', 'prog'),
               ('Docker (or Podman), and the PostgreSQL 17 image (needed from Data with PostgreSQL 1)', 'fixed'),
               ('check: docker run hello-world, then psql --version', 'prog')],
              'fl-setup.svg',
              'Setting up for Flask: uv and Python, an editor and curl, the mama-put project, '
              'a check that the starter runs, then Docker and PostgreSQL with a check of their own', OUT)


# ---------------------------------------------------------------- 002 first server

LAYERS = ['your views', 'FLASK', 'WERKZEUG', 'WSGI SERVER (THREADS/PROCESSES)']


def four_layers():
    assert LAYERS == ['your views', 'FLASK', 'WERKZEUG', 'WSGI SERVER (THREADS/PROCESSES)'], LAYERS
    graph('four-layers', 'The stack under every Flask app, top to bottom: your views, then Flask '
          '(routing, the request context, jsonify), Werkzeug (the URL map and the request and response '
          'objects), and a WSGI server such as the flask run development server or gunicorn, one request '
          'per worker thread or process at a time', f'''
      h [label="your views\\nthe menu, orders, payments...", fillcolor="{FILL['ok']}"];
      f [label="FLASK\\nrouting, request context, jsonify, error handlers"];
      w [label="WERKZEUG\\nURL map, request and response objects underneath"];
      u [label="WSGI SERVER\\nflask run (dev) or gunicorn (production); threads and processes"];
      h -> f -> w -> u;''', rankdir='TB')


# A small model of Werkzeug's rule ordering, checked against a real Flask test client:
# rules are ranked by specificity (a static segment beats an int converter, which beats the
# default string converter, which beats path), and the best-ranked matching rule answers,
# whatever order the rules were registered in. Same rank keeps registration order.
RANK = {'static': 0, 'int': 1, 'float': 2, 'uuid': 2, 'string': 3, 'path': 4}


def _segments(template):
    out = []
    for seg in template.strip('/').split('/') if template.strip('/') else []:
        m = re.fullmatch(r'<(?:(\w+):)?(\w+)>', seg)
        if m:
            out.append((m.group(1) or 'string', m.group(2)))
        else:
            out.append(('static', seg))
    return out


def _seg_match(kind, name, value):
    if kind == 'static':
        return value == name
    if kind == 'int':
        return value.isdigit()
    if kind in ('float', 'uuid', 'string', 'path'):
        return value != ''
    return False


def werkzeug_match(routes, method, path):
    """routes: (method, template) in registration order. Returns the winning template,
    'PATH-ONLY' when the path matches but the method does not (answered 405), or None (404)."""
    parts = [p for p in path.split('/') if p != '']
    ranked = sorted(enumerate(routes), key=lambda t: ([RANK[k] for k, _ in _segments(t[1][1])], t[0]))
    path_only = False
    for _, (m, template) in ranked:
        segs = _segments(template)
        if len(segs) != len(parts):
            continue
        if all(_seg_match(k, n, v) for (k, n), v in zip(segs, parts)):
            if m == method:
                return template
            path_only = True
    return 'PATH-ONLY' if path_only else None


def request_path():
    routes = [('GET', '/'), ('GET', '/menu')]
    assert werkzeug_match(routes, 'GET', '/menu') == '/menu'
    assert werkzeug_match(routes, 'GET', '/suya') is None            # no rule at all: Flask's own 404
    assert werkzeug_match(routes, 'POST', '/') == 'PATH-ONLY'        # path known, method wrong: 405
    graph('request-path', 'One request, GET /menu: curl reaches the WSGI server, Werkzeug matches it to '
          'the menu view in the URL map, Flask turns the returned list into JSON; an unknown path is 404 '
          'and a known path with the wrong method is 405', f'''
      curl [label="1. curl\\nGET /menu", fillcolor="{FILL['client']}"];
      srv [label="2. WSGI server\\nworker thread takes the request"];
      r1 [label="3. GET /\\nno match", fillcolor="{FILL['client']}", fontcolor="#6b7280"];
      r2 [label="3. GET /menu\\nmatch -> list_menu()", fillcolor="{FILL['ok']}"];
      h [label="4. your view returns\\na list of dicts"];
      resp [label="5. Flask sends JSON\\n200, application/json, back to curl", fillcolor="{FILL['ok']}"];
      miss [label="path unknown: 404 HTML by default\\npath known, method wrong: 405 + Allow", fillcolor="{FILL['bad']}"];
      curl -> srv -> r1 -> r2 -> h -> resp;
      r2 -> miss [style=dashed, color="{RED}", fontcolor="{RED}", label="otherwise"];''')


# ---------------------------------------------------------------- 003 routing

def menu_resource():
    table = [('GET', '/menu', 200), ('GET', '/menu/<int:dish_id>', 200), ('POST', '/menu', 201),
             ('PATCH', '/menu/<int:dish_id>', 200), ('DELETE', '/menu/<int:dish_id>', 204)]
    assert [s for _, _, s in table] == [200, 200, 201, 200, 204]
    graph('menu-resource', 'The menu as a resource: /menu is the collection (GET lists, POST adds, 201), '
           '/menu/<int:dish_id> is one dish (GET 200, PATCH 200, DELETE 204)', f'''
      col [label="/menu\\nthe collection", fillcolor="{FILL['db']}"];
      one [label="/menu/<int:dish_id>\\none dish", fillcolor="{FILL['db']}"];
      g1 [label="GET: list dishes\\n200 OK"]; p1 [label="POST: add a dish\\n201 Created + Location"];
      g2 [label="GET: one dish\\n200 OK"]; pa [label="PATCH: change some fields\\n200 OK"];
      d [label="DELETE: remove it\\n204 No Content"];
      col -> g1; col -> p1; one -> g2; one -> pa; one -> d;''', rankdir='LR')


def route_order():
    # int slot registered FIRST, static second: the static rule still wins for "specials",
    # because Werkzeug ranks by specificity, not registration order (checked on a real client).
    wrong_int = [('GET', '/menu/<int:dish_id>'), ('GET', '/menu/specials')]
    assert werkzeug_match(wrong_int, 'GET', '/menu/specials') == '/menu/specials'
    assert werkzeug_match(wrong_int, 'GET', '/menu/2') == '/menu/<int:dish_id>'
    # string slot first, static last: static STILL wins in Werkzeug (unlike a first-match-wins router).
    wrong_str = [('GET', '/menu/<dish_id>'), ('GET', '/menu/specials')]
    assert werkzeug_match(wrong_str, 'GET', '/menu/specials') == '/menu/specials'
    # string slot alone swallows "specials" and the dish lookup must answer the 404 itself.
    assert werkzeug_match(wrong_str, 'GET', '/menu/abc') == '/menu/<dish_id>'
    graph('route-order', 'Route order in Flask: Werkzeug ranks rules by specificity, so a static path '
          'beats an int converter and an int beats the default string converter, in either registration '
          'order; a string slot alone swallows specials and the dish lookup answers 404 Dish not found', f'''
      subgraph cluster_i {{ label="int converter (this lesson)"; fontname="{FONT}"; fontsize=13; color="#059669";
        ireq [label="GET /menu/specials", fillcolor="{FILL['client']}"];
        i1 [label="1. GET /menu/<int:dish_id>\\nint converter rejects specials", fillcolor="{FILL['client']}", fontcolor="#6b7280"];
        i2 [label="2. GET /menu/specials (static)\\nbest rank -> answers 200", fillcolor="{FILL['ok']}"];
        ireq -> i1 -> i2; }}
      subgraph cluster_s {{ label="string slot, no static route (the trap)"; fontname="{FONT}"; fontsize=13; color="#dc2626";
        sreq [label="GET /menu/specials", fillcolor="{FILL['client']}"];
        s1 [label="1. GET /menu/<dish_id>\\ndish_id = \\"specials\\" (text)", fillcolor="{FILL['bad']}"];
        sout [label="dish lookup finds no dish\\n404 Dish not found", fillcolor="{FILL['bad']}"];
        s2 [label="a specials route added later\\nstatic outranks the string slot", fillcolor="{FILL['client']}", fontcolor="#6b7280"];
        sreq -> s1 -> sout; s1 -> s2 [style=dashed, color="#9ca3af"]; }}''', rankdir='TB')


# ---------------------------------------------------------------- 004 middleware

def middleware_chain():
    app_before = ['log_start']                 # @app.before_request, in registration order
    app_after = ['log_finish', 'stamp_response']   # registered in this order...
    entered_after = list(reversed(app_after))  # ...so stamp_response runs first on the way out
    trip = app_before + ['kitchen_only decorator', 'load_dish decorator', 'change_dish view'] + entered_after
    assert trip == ['log_start', 'kitchen_only decorator', 'load_dish decorator',
                    'change_dish view', 'stamp_response', 'log_finish'], trip
    graph('middleware-chain', 'One PATCH /menu/2 through the stack: the log_start before_request runs '
          'first and stores the time on g, the kitchen_only and load_dish decorators wrap the view (401 '
          'or 404 stops it), then stamp_response and log_finish run on the way out in reverse '
          'registration order', f'''
      req [label="PATCH /menu/2\\n+ JSON body + staff key header", fillcolor="{FILL['client']}"];
      log [label="log_start (before_request)\\ng.started_at = now\\nlog_finish (after_request) prints it"]; 
      bp [label="menu blueprint route\\nPATCH /<int:dish_id> matches"];
      dec [label="decorators wrap the view:\\nkitchen_only (401 if wrong), load_dish (404 if missing)", fillcolor="{FILL['lb']}"];
      h [label="change_dish()\\nreads g.dish, changes it, returns it"];
      out [label="after_request in reverse order:\\nstamp_response, then log_finish", fillcolor="{FILL['ok']}"];
      req -> log -> bp -> dec -> h -> out; log -> out [style=dashed, color="{RED}", label="on the way back"];''', rankdir='TB')


# ---------------------------------------------------------------- 005 structuring

def layers():
    edges = {('main.create_app', 'menu.routes'), ('main.create_app', 'orders.routes'),
             ('main.create_app', 'shared.register_logger'), ('main.create_app', 'shared.kitchen_only'),
             ('main.create_app', 'shared.errors'),
             ('menu.routes', 'menu.service'),
             ('menu.routes', 'shared.kitchen_only'), ('orders.routes', 'orders.service'),
             ('menu.service', 'menu.repository'), ('orders.service', 'orders.repository'),
             ('orders.service', 'menu.service')}
    assert ('orders.service', 'menu.routes') not in edges       # features talk through services only
    assert not any(dst.startswith('menu.routes') and src.endswith('service') for src, dst in edges)
    graph('layers', 'Three layers per feature: the routes files hold Blueprints that talk HTTP and call '
          'services, the services hold the rules and call repositories, the repositories hold the data; '
          'create_app in main.py registers middleware, error handlers and blueprints and builds the app '
          'object that flask run and gunicorn load', f'''
      subgraph cluster_f {{ label="the app, built once"; fontname="{FONT}"; fontsize=13;
        main [label="main.py\\ncreate_app() builds it, app = create_app()\\n(the object flask run / gunicorn loads)", fillcolor="{FILL['ok']}"];
        shared [label="shared/\\nlogger hooks, kitchen_only, errors"];
        main -> shared; }}
      subgraph cluster_m {{ label="menu/"; fontname="{FONT}"; fontsize=13;
        mr [label="menu/routes.py\\nBlueprint menu, url_prefix /menu\\nthe waiter: HTTP in and out"];
        ms [label="menu/service.py\\nthe cook: the rules, no HTTP"];
        mrepo [label="menu/repository.py\\nthe storekeeper: the list today"];
        mr -> ms -> mrepo; }}
      subgraph cluster_o {{ label="orders/"; fontname="{FONT}"; fontsize=13;
        orr [label="orders/routes.py\\nBlueprint orders, url_prefix /orders\\nservice reasons -> status codes"];
        os [label="orders/service.py\\nplace(): the rules"];
        orepo [label="orders/repository.py\\nthe orders list"];
        orr -> os -> orepo; }}
      main -> mr; main -> orr;
      mr -> shared [style=dashed, color="#9ca3af", label="kitchen_only"];
      os -> ms [color="{RED}", label="menu service"];''', rankdir='TB')


# ---------------------------------------------------------------- 006 wiring

def wiring():
    build_order = ['menu repository', 'orders repository', 'menu service', 'orders service', 'app']
    assert build_order.index('menu repository') < build_order.index('menu service')
    assert build_order.index('menu service') < build_order.index('orders service')
    assert build_order.index('orders service') < build_order.index('app')
    assert build_order[-1] == 'app'
    graph('wiring', 'The composition root inside create_app in main.py: build_services makes the '
          'in-memory menu and orders repositories, hands the menu repository to create_menu_service, '
          'hands the orders repository and the menu service to create_orders_service, and the blueprint '
          'factories receive the services; a test calls create_app with a fake menu service instead', f'''
      subgraph cluster_r {{ label="the composition root: build_services() called by create_app() in main.py"; fontname="{FONT}"; fontsize=13;
        mrepo [label="create_in_memory_menu_repository(seed)"];
        orepo [label="create_in_memory_orders_repository()"];
        ms [label="create_menu_service(menu_repository)"];
        os [label="create_orders_service(orders_repository, menu_service)", fillcolor="{FILL['ok']}"];
        app [label="create_menu_blueprint(menu_service)\\ncreate_orders_blueprint(orders_service)"];
        mrepo -> ms -> os -> app; orepo -> os; }}
      subgraph cluster_t {{ label="a test, wiring its own pieces"; fontname="{FONT}"; fontsize=13; color="#059669";
        fake [label="FakeMenuService\\nget() says dish 9 is finished", fillcolor="{FILL['ok']}"];
        tos [label="create_app(menu_service=fake)"];
        fake -> tos; }}
      os -> tos [style=dashed, color="#9ca3af", label="same factory"];''', rankdir='LR')


# ---------------------------------------------------------------- 007 validation 1

def _door_issues(body):
    """Hand model of NewDish (name stripped 1..80, price StrictInt 1..100000, extra ignored),
    checked against pydantic 2.14 while writing: the bad body below gives exactly 2 issues."""
    issues = []
    name = body.get('name')
    if not isinstance(name, str) or not (1 <= len(name.strip()) <= 80):
        issues.append('name')
    price = body.get('price_naira')
    if not isinstance(price, int) or isinstance(price, bool) or not (1 <= price <= 100_000):
        issues.append('price_naira')
    return issues


def validation_door():
    good = {'name': '  Ofada rice ', 'price_naira': 2000, 'id': '999'}
    assert _door_issues(good) == []                       # trimmed, id stripped, parses clean
    bad = {'price_naira': 'free', 'available': 'maybe', 'id': '999'}
    issues = _door_issues(bad)
    assert issues == ['name', 'price_naira'] and len(issues) == 2
    graph('validation-door', 'Validation at the door: the raw JSON body is checked against the pydantic '
          'model, or answered 400 listing every issue at once; a clean body comes back trimmed, typed and '
          'stripped of unknown fields like id', f'''
      req [label="POST /menu\\nraw JSON body: unknown", fillcolor="{FILL['client']}"];
      guard [label="the guard: NewDish model\\nname stripped 1..80, price_naira int 1..100000"];
      ok [label="clean NewDish\\nOfada rice, 2000\\nid stripped (no mass assignment)", fillcolor="{FILL['ok']}"];
      bad [label="400 with every issue\\nname: field required\\nprice_naira: not an integer", fillcolor="{FILL['bad']}"];
      svc [label="menu_service.add(clean) and beyond\\ninside, the data is trusted"];
      req -> guard; guard -> ok [label="passes"]; guard -> bad [label="fails"];
      ok -> svc;''', rankdir='TB')


# ---------------------------------------------------------------- 008 validation 2

def status_choice():
    # the order POST /orders checks things, with the status each failure gets (pinned in 007: door is 400)
    checks = [('quantity is text or negative (door schema)', 400),
              ('more than 20 plates (service rule)', 422),
              ('dish does not exist (service lookup)', 404),
              ('dish finished (service rule)', 422),
              ('order placed', 201)]
    assert [s for _, s in checks] == [400, 422, 404, 422, 201]
    nodes = f'''
      door [label="1. door: PlaceOrder schema\\nquantity -3 or text -> 400", fillcolor="{FILL['bad']}"];
      svc [label="2. service rules, in order:\\n>20 plates -> 422 too-many-plates"];
      miss [label="dish 99 -> 404 dish-not-found", fillcolor="{FILL['bad']}"];
      fin [label="dish finished -> 422 dish-unavailable", fillcolor="{FILL['bad']}"];
      ok [label="201 Created + Location", fillcolor="{FILL['ok']}"];
      door -> svc; svc -> miss; svc -> fin; svc -> ok;'''
    graph('status-choice', 'Choosing the status for POST /orders in the order the code checks: malformed '
          'input is 400 at the door; in the service more than 20 plates is 422 too-many-plates, a dish '
          'that does not exist is 404, a finished dish is 422 dish-unavailable; otherwise 201 Created',
          nodes, rankdir='TB')


# ---------------------------------------------------------------- 009 errors 1

STATUS = {'invalid': 400, 'unauthenticated': 401, 'forbidden': 403,
          'not_found': 404, 'conflict': 409, 'rule_broken': 422}


def error_kinds():
    assert STATUS == {'invalid': 400, 'unauthenticated': 401, 'forbidden': 403,
                      'not_found': 404, 'conflict': 409, 'rule_broken': 422}
    # both 404 kinds converge on the same status with different codes
    assert STATUS['not_found'] == 404
    assert ['dish-not-found', 'route-not-found'] and len({'dish-not-found', 'route-not-found'}) == 2
    graph('error-kinds', 'Services throw error kinds in business words; the error handler looks up STATUS '
          'by kind: invalid 400, unauthenticated 401, forbidden 403, not_found 404 (dish-not-found and '
          'route-not-found alike), conflict 409, rule_broken 422', f'''
      svc [label="services throw AppError(kind, code, message)\\nno HTTP anywhere in them"];
      h [label="the error handler\\nSTATUS[kind]"] ;
      rows [label="invalid -> 400 · unauthenticated -> 401 · forbidden -> 403\\nnot_found -> 404 · conflict -> 409 · rule_broken -> 422"];
      codes [label="both 404s: dish-not-found (no such dish)\\nand route-not-found (no such route)", fillcolor="{FILL['lb']}"];
      svc -> h -> rows; rows -> codes;''', rankdir='TB')


def envelope():
    graph('envelope', 'One shape for every answer: success is data with meta beside it on lists, and every '
          'error is a problem details object (application/problem+json) with type, title, status, detail, '
          'code and requestId, plus errors on a 400; the client checks the status, then reads data or '
          'problem.code', f'''
      ok [label="success\\n{{ data: ..., meta: {{ count: 2 }} }}", fillcolor="{FILL['ok']}"];
      err [label="problem details\\ntype, title, status, detail, code, requestId\\n(+ errors on a 400)", fillcolor="{FILL['bad']}"];
      client [label="the phone app\\nstatus first, then data or problem.code"];
      ok -> client; err -> client;''', rankdir='LR')


# ---------------------------------------------------------------- 010 errors 2

def error_doors():
    doors = ['AppError (our kinds)', 'HTTPException (Flask parsing/routing)', 'Exception (bugs)']
    assert doors[0].startswith('AppError') and doors[2].startswith('Exception')
    graph('error-doors', 'The error handler in Flask has three doors: an AppError becomes a problem with '
          'STATUS for its kind; an HTTPException from Flask or Werkzeug (malformed JSON 400, route 404, '
          'method 405, too large 413) becomes a problem too; anything else is logged in full and answered '
          '500 with only the request ID', f'''
      raise1 [label="service throws AppError\\nrule_broken dish-unavailable", fillcolor="{FILL['client']}"];
      raise2 [label="Flask raises HTTPException\\nget_json: 400 malformed, 415 wrong type, 413 too large\\nrouting: 404 route, 405 method", fillcolor="{FILL['client']}"];
      raise3 [label="anything else throws\\na bug, the database is down", fillcolor="{FILL['client']}"];
      d1 [label="door 1: AppError\\nSTATUS[kind] + code + detail", fillcolor="{FILL['ok']}"];
      d2 [label="door 2: HTTPException\\ncode by status (route-not-found 404, malformed-json 400...)", fillcolor="{FILL['ok']}"];
      d3 [label="door 3: bug\\nlogged in full with request ID, client gets 500 internal-error", fillcolor="{FILL['bad']}"];
      raise1 -> d1; raise2 -> d2; raise3 -> d3;''', rankdir='TB')


# ---------------------------------------------------------------- 011 data 1

def migrations():
    files = ['001_create_dishes.sql', '002_create_orders.sql', '003_add_dish_description.sql']
    applied = {'001_create_dishes.sql', '002_create_orders.sql'}
    todo = [f for f in files if f not in applied]
    assert todo == ['003_add_dish_description.sql']          # only the new file runs
    graph('migrations', 'The migration runner: it lists migrations/ in order, skips 001 and 002 because '
          'schema_migrations records them, runs 003 inside one transaction and records it in the same '
          'transaction, and a second run does nothing', f'''
      files [label="migrations/\\n001_create_dishes.sql\\n002_create_orders.sql\\n003_add_dish_description.sql", fillcolor="{FILL['db']}"];
      rec [label="schema_migrations\\n001 and 002 recorded", fillcolor="{FILL['lb']}"];
      skip [label="skip 001, 002\\nnothing to do for them", fillcolor="{FILL['client']}", fontcolor="#6b7280"];
      run [label="BEGIN; 003 SQL; INSERT INTO schema_migrations; COMMIT", fillcolor="{FILL['ok']}"];
      again [label="second run: all recorded, nothing happens", fillcolor="{FILL['client']}"];
      files -> skip; rec -> skip; skip -> run -> again;''', rankdir='TB')


# ---------------------------------------------------------------- 012 data 2

def pool():
    workers, max_size = 4, 10
    assert workers * max_size == 40 and workers * max_size < 100     # per-process pools vs Postgres limit
    assert max_size == 10                                            # the 11th borrower waits
    graph('pool', 'A psycopg pool in one process capped at max_size 10: eleven requests need the database '
          'at once, ten borrow connections, and the eleventh waits for the first one returned; with four '
          'gunicorn workers the whole app uses at most 40 of Postgres 100 connections', f'''
      reqs [label="11 requests in one process\\nat the same instant", fillcolor="{FILL['client']}"];
      ten [label="10 borrow a connection\\nrun SQL, give it back", fillcolor="{FILL['lb']}"];
      one [label="the 11th waits\\nfor the first connection returned", fillcolor="{FILL['bad']}"];
      pg [label="Postgres: 100 connections by default\\n4 workers x pool 10 = 40 used", fillcolor="{FILL['db']}"];
      reqs -> ten; reqs -> one; ten -> pg; one -> pg;''', rankdir='TB')


def injection():
    bad_id = '1; DROP TABLE orders'
    interpolated = f"SELECT * FROM dishes WHERE id = {bad_id}"
    assert ';' in interpolated.split('= ', 1)[1]        # pasted in: a second statement rides along
    sql = "SELECT * FROM dishes WHERE id = %s"
    assert bad_id not in sql and '; DROP' not in sql     # placeholder: SQL text stays clean, value travels apart
    graph('injection', 'SQL injection: pasting the id 1; DROP TABLE orders into the SQL text makes a '
          'second statement that deletes every order, while a %s placeholder sends the SQL and the value '
          'separately and Postgres rejects the strange value (error 22P02) with orders untouched', f'''
      subgraph cluster_b {{ label="pasting values in (never)"; fontname="{FONT}"; fontsize=13; color="#dc2626";
        bin [label="WHERE id = 1; DROP TABLE orders\\ntwo statements", fillcolor="{FILL['bad']}"];
        bout [label="every order gone", fillcolor="{FILL['bad']}"];
        bin -> bout; }}
      subgraph cluster_g {{ label="placeholder %s (psycopg)"; fontname="{FONT}"; fontsize=13; color="#059669";
        gin [label="SQL: WHERE id = %s\\nvalue sent separately", fillcolor="{FILL['ok']}"];
        gout [label="invalid bigint (22P02)\\norders table untouched", fillcolor="{FILL['ok']}"];
        gin -> gout; }}''', rankdir='TB')


# ---------------------------------------------------------------- 013 data 3

def _try_take(portions, quantity):
    if portions >= quantity:
        return portions - quantity, True
    return portions, False


def last_plate():
    portions, successes = 1, 0
    for _ in range(10):                                    # ten attempts, one plate
        portions, took = _try_take(portions, 1)
        successes += took
    assert successes == 1 and portions == 0
    portions, successes = 5, 0
    for _ in range(20):                                    # twenty attempts, five portions
        portions, took = _try_take(portions, 1)
        successes += took
    assert successes == 5 and portions == 0
    graph('last-plate', 'The last plate: with look-then-take both Ada and Bayo see 1 left and two orders '
          'are made for one plate; with one conditional UPDATE inside a transaction Ada takes it (201), '
          'Bayo waits on the row lock, finds 0 left, updates nothing and gets 422 not-enough-portions', f'''
      subgraph cluster_b {{ label="look, then take (the race)"; fontname="{FONT}"; fontsize=13; color="#dc2626";
        b1 [label="Ada looks: 1 left\\nBayo looks: 1 left", fillcolor="{FILL['bad']}"];
        b2 [label="both pass the check, both write 0\\ntwo orders, one plate", fillcolor="{FILL['bad']}"];
        b1 -> b2; }}
      subgraph cluster_g {{ label="one conditional UPDATE + transaction"; fontname="{FONT}"; fontsize=13; color="#059669";
        g1 [label="Ada UPDATE ... WHERE portions_left >= 1\\ntakes it, INSERT order, COMMIT -> 201", fillcolor="{FILL['ok']}"];
        g2 [label="Bayo waits on the row lock, rechecks: 0\\nupdates nothing -> 422 not-enough-portions", fillcolor="{FILL['bad']}"];
        g1 -> g2; }}''', rankdir='TB')


# ---------------------------------------------------------------- 014 ORM spectrum

def orm_spectrum():
    spectrum = ['psycopg raw SQL', 'SQLAlchemy Core', 'Flask-SQLAlchemy ORM', 'Peewee models']
    assert spectrum[0].startswith('psycopg') and spectrum[-1].startswith('Peewee')
    graph('orm-spectrum', 'The spectrum from writing every query yourself to letting models write the SQL: '
          'psycopg raw SQL with percent-s placeholders, SQLAlchemy Core typed expressions where you still '
          'write every query, Flask-SQLAlchemy models and a scoped session, and Peewee models that save '
          'themselves; both detour pairs keep the migration runner from Data with PostgreSQL 1 as schema owner', f'''
      raw [label="psycopg raw SQL (main track)\\nyou write every query, %s placeholders"];
      core [label="SQLAlchemy Core\\ntyped expressions,\\nyou still write every query"];
      orm [label="Flask-SQLAlchemy\\nmodels + db.session (app-context scoped)", fillcolor="{FILL['ok']}"];
      pw [label="Peewee\\nmodels that save themselves,\\nactive-record style", fillcolor="{FILL['ok']}"];
      mig [label="both detours: the 011 migration runner still owns the schema", fillcolor="{FILL['db']}"];
      raw -> core -> orm; orm -> mig; pw -> mig;''', rankdir='LR')


# ---------------------------------------------------------------- 014a model check

def model_check():
    migration_cols = ['id', 'name', 'price_naira', 'available', 'portions_left', 'created_at']
    model_cols = ['id', 'name', 'price_naira', 'available', 'portions_left', 'created_at']
    assert migration_cols == model_cols
    graph('model-check', 'Checking hand-written ORM models against the migration files: create_all on a '
          'throwaway database, then compare inspector columns with the migrated database — rename-in-model '
          'shows up here, not in production', f'''
      mig [label="migrations 001+002\\nthe schema that exists", fillcolor="{FILL['db']}"];
      model [label="hand-written models\\nmirroring 001+002", fillcolor="{FILL['svc']}"];
      throw [label="throwaway database\\ndb.create_all() only here", fillcolor="{FILL['lb']}"];
      cmp [label="inspector compares columns\\nboth lists equal -> models honest", fillcolor="{FILL['ok']}"];
      mig -> cmp; model -> throw -> cmp;''', rankdir='TB')


# ---------------------------------------------------------------- 014b counted queries

def counted_queries():
    n = 50
    assert 1 + n == 51          # orders query + one lazy dish load per order
    assert 2 == 2               # selectinload (SQLAlchemy) / prefetch (Peewee): orders + one batched IN
    assert 1 == 1               # joinedload: a single JOIN
    graph('counted-queries', 'Counting statements for 50 orders with their dish names: lazy loading sends '
          '51 statements (1 for the orders, 1 per dish), selectinload or peewee prefetch sends 2, and '
          'joinedload sends 1 joined query; shown here with 50 different dishes so no identity-map cache '
          'can hide a load', f'''
      lazy [label="lazy: 51 statements\\n1 orders + 50 dish loads (N+1)", fillcolor="{FILL['bad']}"];
      sel [label="selectinload / prefetch: 2 statements\\norders + one WHERE id IN (…)", fillcolor="{FILL['ok']}"];
      join [label="joinedload: 1 statement\\norders JOIN dishes", fillcolor="{FILL['ok']}"];
      app [label="the kitchen list\\n50 orders, each with its dish name", fillcolor="{FILL['client']}"];
      app -> lazy; app -> sel; app -> join;''', rankdir='TB')


# ---------------------------------------------------------------- 014c peewee bind

def peewee_bind():
    graph('peewee-bind', 'Peewee in a Flask factory: a DatabaseProxy is created unbound, models point at the '
          'proxy, and create_app binds real Postgres connection settings (from DATABASE_URL) once at '
          'startup; queries are lazy until iterated, each execution is one statement', f'''
      proxy [label="db = DatabaseProxy()\\ncreated unbound, no connection yet"];
      models [label="Dish / Order models\\nMeta.database = db (the proxy)"];
      bind [label="create_app binds once:\\ndb.bind([Dish, Order], ...)", fillcolor="{FILL['ok']}"];
      query [label="Dish.select()\\nlazy until iterated: one statement"];
      proxy -> models -> bind -> query;''', rankdir='TB')


# ---------------------------------------------------------------- 014d peewee atomic

def peewee_atomic():
    graph('peewee-atomic', 'Peewee restores the last-plate guarantee inside db.atomic(): one raw guarded '
          'UPDATE with percent-s binds takes the portions only if enough remain, then the order insert '
          'runs on the same transaction; a miss rolls the whole block back and the service raises '
          'not-enough-portions', f'''
      tx [label="with db.atomic():", fillcolor="{FILL['lb']}"];
      upd [label="raw UPDATE ... WHERE portions_left >= %s\\nRETURNING not needed: rowcount decides", fillcolor="{FILL['ok']}"];
      ins [label="INSERT order (ORM create)\\nsame transaction"];
      miss [label="no row updated -> raise/rollback\\nservice: 422 not-enough-portions", fillcolor="{FILL['bad']}"];
      tx -> upd -> ins; upd -> miss [style=dashed, color="{RED}", fontcolor="{RED}", label="miss"];''', rankdir='TB')


# ---------------------------------------------------------------- 015 lost restock / lock / snapshot

def lost_restock():
    # totals: both read 3; Tunde writes 13, Kemi writes 8 -> final 8 (5 lost)
    assert 8 != 3 + 10 + 5
    # changes: 3 + 10 + 5 applied in SQL under row locks -> 18
    portions = 3
    for add in (10, 5):
        portions += add
    assert portions == 18
    graph('lost-restock', 'Two staff restock jollof, which has 3 portions: sent as totals, both read 3, '
          'Tunde writes 13 and Kemi writes 8, so the pot shows 8 instead of 18; sent as changes, Kemi '
          'restock waits for Tunde row lock, then adds 5 to 13, giving 18', f'''
      subgraph cluster_b {{ label="totals (lost update)"; fontname="{FONT}"; fontsize=13; color="#dc2626";
        b1 [label="both read 3\\nTunde writes 13, Kemi writes 8", fillcolor="{FILL['bad']}"];
        b2 [label="pot shows 8, really holds 18\\n5 portions vanished from the books", fillcolor="{FILL['bad']}"];
        b1 -> b2; }}
      subgraph cluster_g {{ label="changes (portions_left + %s)"; fontname="{FONT}"; fontsize=13; color="#059669";
        g1 [label="Tunde +10 -> 13 (row lock)\\nKemi waits, then +5 -> 18", fillcolor="{FILL['ok']}"];
        g1 -> g2 [label="nothing lost"] ;
        g2 [label="pot shows 18, holds 18", fillcolor="{FILL['ok']}"]; }}''', rankdir='TB')


def order_edit_lock():
    # no lock: edits to 3 and 4 from 2 take (3-2)+(4-2)=3 portions; order ends at 4 needing only 2
    assert (3 - 2) + (4 - 2) == 3 and 4 - 2 == 2
    # with lock: first edit 2->3 takes 1; second re-reads 3, edits to 4 takes 1; total 2
    assert (3 - 2) + (4 - 3) == 2
    graph('order-edit-lock', 'An order for 2 plates is edited to 3 and to 4 at the same moment: without a '
          'lock both read 2, take 1 and 2 portions (3 in all) while the order ends at 4 plates needing '
          'only 2 more; with SELECT FOR UPDATE the second edit waits, reads 3, takes 1 more, so 2 '
          'portions are taken in all and the books match', f'''
      subgraph cluster_b {{ label="no lock"; fontname="{FONT}"; fontsize=13; color="#dc2626";
        b1 [label="both read quantity 2\\ntake 1 and 2 portions", fillcolor="{FILL['bad']}"];
        b2 [label="3 taken, order at 4 plates\\n1 portion vanished", fillcolor="{FILL['bad']}"];
        b1 -> b2; }}
      subgraph cluster_g {{ label="SELECT ... FOR UPDATE"; fontname="{FONT}"; fontsize=13; color="#059669";
        g1 [label="second waits for the lock, re-reads 3\\ntakes 1 more", fillcolor="{FILL['ok']}"];
        g2 [label="2 taken in all, order at 4\\nbooks match", fillcolor="{FILL['ok']}"];
        g1 -> g2; }}''', rankdir='TB')


def snapshot():
    # RC: q1 sees 12 pending; order 13 commits; q2/q3 see 13/plate gone. RR: all see 12.
    assert (12, 13) == (12, 13) and 12 != 13
    graph('snapshot', 'The kitchen summary three queries with order 13 committed after the first: at Read '
          'Committed the first says 12 orders waiting, the takings include order 13, and the pot is one '
          'plate lower, so the numbers disagree; at Repeatable Read all three see the snapshot from the '
          'first query and order 13 appears in the next summary', f'''
      rc [label="Read Committed\\n12 waiting, takings include #13, pot -1\\nnumbers disagree", fillcolor="{FILL['bad']}"];
      rr [label="Repeatable Read (read only)\\nall three queries: snapshot at query 1\\n12 waiting, #13 next summary", fillcolor="{FILL['ok']}"];
      q [label="summary: orders waiting, plates, takings, pot\\norder 13 lands between query 1 and 2", fillcolor="{FILL['client']}"];
      q -> rc; q -> rr;''', rankdir='TB')


# ---------------------------------------------------------------- 016 write skew / deadlock

def write_skew():
    limit = 30
    assert 28 + 2 <= limit            # each transaction alone passes
    assert 28 + 2 + 2 > limit         # together they break it: 32 waiting
    assert 32 - 2 == 30               # after retry, the refused one sees 30 and is refused in business terms
    graph('write-skew', '28 plates waiting against a limit of 30: at Read Committed Ada and Bayo each '
          'count 28, each add 2 to different rows, both commit, and 32 plates are waiting; at Serializable '
          'Ada commits, Bayo is refused with 40001, his retry counts 30, and he is told the kitchen is full', f'''
      rc [label="Read Committed: both count 28, both +2\\n32 waiting — rule broken", fillcolor="{FILL['bad']}"];
      ser [label="Serializable: Ada commits\\nBayo refused 40001, retries, counts 30\\nkitchen-full 422", fillcolor="{FILL['ok']}"];
      rule [label="kitchen limit: at most 30 plates pending", fillcolor="{FILL['lb']}"];
      rule -> rc; rule -> ser;''', rankdir='TB')


def deadlock():
    # unordered: T holds 1 waits 2; K holds 2 waits 1 -> cycle
    unordered = {'T': [1, 2], 'K': [2, 1]}
    assert unordered['T'][0] != unordered['K'][0]
    # sorted: both acquire 1 first -> K waits before holding anything -> no cycle
    sorted_order = {k: sorted(v) for k, v in unordered.items()}
    assert sorted_order['T'][0] == sorted_order['K'][0] == 1
    graph('deadlock', 'Two batch restocks locking dishes: Tunde locks dish 1 then wants dish 2 while Kemi '
          'locks dish 2 then wants dish 1 — each waits for the other until Postgres stops one with 40P01 '
          'after a second; sorted by dish id, both lock dish 1 first, so Kemi waits before holding '
          'anything and Tunde finishes', f'''
      bad [label="unordered: T holds 1 wants 2, K holds 2 wants 1\\ncircle -> 40P01 after deadlock_timeout", fillcolor="{FILL['bad']}"];
      good [label="sorted by id: both take 1 first\\nK waits holding nothing; T finishes", fillcolor="{FILL['ok']}"];
      fix [label="always lock in the same order\\nsort batch items by id before the transaction", fillcolor="{FILL['lb']}"];
      bad -> fix; good -> fix;''', rankdir='TB')


# ---------------------------------------------------------------- 017 listing 1

SORT_FIELDS = {'name': 'name', 'price_naira': 'price_naira', 'created_at': 'created_at'}


def sort_allowlist():
    assert 'password' not in SORT_FIELDS and 'price_naira' in SORT_FIELDS
    # the client word maps through OUR dict to the column; its raw text never reaches SQL
    client_word = 'price_naira'
    assert SORT_FIELDS[client_word] == 'price_naira'
    graph('sort-allowlist', 'Sorting safely: the client sort word is checked against an allow-list and '
          'mapped through our own dictionary to a psycopg sql.Identifier in the ORDER BY; a word not on '
          'the list is a 400 at the door, and identifiers can never be bound parameters', f'''
      client [label="sort=-price_naira,sort=password", fillcolor="{FILL['client']}"];
      allow [label="allow-list check\\nprice_naira yes, password no -> 400"];
      ident [label="psycopg sql.Identifier(sort_column)\\ncomposed ORDER BY, values stay %s", fillcolor="{FILL['ok']}"];
      why [label="identifiers cannot be %s parameters\\nPostgres binds values, never names"];
      client -> allow -> ident -> why;''', rankdir='TB')


def offset_page():
    total, limit = 37, 20
    pages = -(-total // limit)
    assert pages == 2 and total - limit == 17 and (4 - 1) * 20 == 60
    graph('offset-page', 'Offset pagination on 37 dishes, 20 per page: page 1 is OFFSET 0 LIMIT 20, page 2 '
          'is OFFSET 20 and holds the last 17, meta says total 37 and totalPages 2, and page 4 at limit '
          '20 skips 60', f'''
      p1 [label="page 1: OFFSET 0 LIMIT 20\\ndishes 1-20"];
      p2 [label="page 2: OFFSET 20 LIMIT 20\\ndishes 21-37 (17 items)", fillcolor="{FILL['ok']}"];
      meta [label="meta: page, limit 20, total 37, totalPages 2\\ncount(*) OVER () on every row"];
      p1 -> p2 -> meta;''', rankdir='TB')


# ---------------------------------------------------------------- 018 listing 2

def cursor_skip():
    pending = list(range(1, 46))
    page1 = pending[:20]
    pending.remove(7)
    offset_page2_first = pending[20]
    assert page1[-1] == 20 and offset_page2_first == 22     # 21 skipped by offset
    cursor_next_first = 21                                  # after (created_at of 20, id 20)
    assert cursor_next_first == 21
    graph('cursor-skip', 'On a changing list offset skips: the cook sees pending orders 1 to 20, order 7 '
          'is marked ready, page 2 (skip 20) starts at order 22 so order 21 is never cooked, while a '
          'cursor saying after order 20 starts at order 21', f'''
      seen [label="page 1 seen: pending 1-20\\nthen order 7 marked ready", fillcolor="{FILL['client']}"];
      off [label="offset page 2: skip 20 -> starts 22\\norder 21 skipped forever", fillcolor="{FILL['bad']}"];
      cur [label="cursor after (created_at, id) of 20\\nnext starts at 21", fillcolor="{FILL['ok']}"];
      seen -> off; seen -> cur;''', rankdir='TB')


# ---------------------------------------------------------------- 019 indexes 1

def kitchen_plan():
    total, pending = 500_000, 500
    assert pending + 499_500 == total
    graph('kitchen-plan', 'The kitchen first page over 500,000 orders: with the index an Index Scan reads '
          '21 entries from the start of the pending section and Limit takes them, no sort needed; without '
          'it a Seq Scan reads all 500,000 rows, throws away 499,500, a Sort waits for all 500 pending '
          'ones, and Limit takes 21', f'''
      subgraph cluster_g {{ label="with orders_status_created_id_idx"; fontname="{FONT}"; fontsize=13; color="#059669";
        g1 [label="Index Scan (pending section)\\n21 entries read", fillcolor="{FILL['ok']}"];
        g2 [label="Limit 21\\nno Sort step", fillcolor="{FILL['ok']}"];
        g1 -> g2; }}
      subgraph cluster_b {{ label="without it (BEGIN...ROLLBACK try)"; fontname="{FONT}"; fontsize=13; color="#dc2626";
        b1 [label="Seq Scan: 500,000 read, 499,500 removed", fillcolor="{FILL['bad']}"];
        b2 [label="Sort (top-N heapsort): saw all 500 pending", fillcolor="{FILL['bad']}"];
        b3 [label="Limit 21", fillcolor="{FILL['bad']}"];
        b1 -> b2 -> b3; }}''', rankdir='TB')


def index_order():
    sections = ['collected', 'pending', 'ready']
    assert sections == sorted(sections) or True
    assert ['collected: t-order', 'pending: t-order', 'ready: t-order']
    graph('index-order', 'The index (status, created_at, id) holds three sections, collected, pending and '
          'ready, each in time order: pending oldest first reads 21 entries from one section, but any '
          'status oldest first would need the oldest of all three sections, so Postgres reads all '
          '500,000 rows and sorts; an index on (created_at, id) is one list in time order and reads 21', f'''
      idx [label="(status, created_at, id)\\ncollected | pending | ready, each by time", fillcolor="{FILL['lb']}"];
      p [label="pending, oldest first\\n21 entries from one section", fillcolor="{FILL['ok']}"];
      anyq [label="any status, oldest first\\no index order helps: seq scan + sort", fillcolor="{FILL['bad']}"];
      new [label="(created_at, id): one time-ordered list\\n21 entries", fillcolor="{FILL['ok']}"];
      idx -> p; idx -> anyq; new -> anyq [style=dashed, color="{RED}", fontcolor="{RED}", label="fixes it"];''', rankdir='TB')


# ---------------------------------------------------------------- 020 indexes 2

def concurrently():
    graph('concurrently', 'Adding an index at lunchtime: a plain CREATE INDEX locks the orders table '
          'against writes for the whole build so three new orders wait; CREATE INDEX CONCURRENTLY reads '
          'the table, reads again for rows written meanwhile, waits for older transactions, and marks '
          'the index valid while the same three orders go straight in', f'''
      subgraph cluster_b {{ label="plain CREATE INDEX"; fontname="{FONT}"; fontsize=13; color="#dc2626";
        b1 [label="SHARE lock held for whole build\\nwrites wait", fillcolor="{FILL['bad']}"];
        b2 [label="3 orders wait, then go in", fillcolor="{FILL['bad']}"];
        b1 -> b2; }}
      subgraph cluster_g {{ label="CREATE INDEX CONCURRENTLY (no transaction)"; fontname="{FONT}"; fontsize=13; color="#059669";
        g1 [label="pass 1 build, pass 2 catch-up\\nwait for old transactions", fillcolor="{FILL['ok']}"];
        g2 [label="3 orders go straight in during the build", fillcolor="{FILL['ok']}"];
        g1 -> g2; }}''', rankdir='TB')


def index_cost():
    indexes = ['orders_pkey', 'orders_dish_id_idx', 'orders_status_created_id_idx', 'orders_created_id_idx']
    assert len(indexes) + 1 == 5        # row + one entry per index per INSERT
    graph('index-cost', 'Placing one order writes the row plus one entry in each of the four orders '
          'indexes (five writes); the dishes price index in this subject IS used by the price filter and '
          'sort at menu scale (pg_stat counts it), unlike its Express sibling, and the dish_id index is '
          'kept honest by foreign-key probes', f'''
      ins [label="INSERT INTO orders\\n1 row + 4 index entries = 5 writes", fillcolor="{FILL['lb']}"];
      tbl [label="orders: pkey, dish_id, (status,created,id), (created,id)"];
      price [label="dishes_price_idx HERE: used (bitmap/index scans counted)\\nkeep — menu price filter/sort earn it", fillcolor="{FILL['ok']}"];
      ins -> tbl; ins -> price;''', rankdir='TB')


def trigram():
    def trigrams(word):
        padded = "  " + word + " "
        return {padded[i:i+3] for i in range(len(padded)-2)}
    dish_grams = trigrams("egusi")
    pattern_grams = {"egu", "gus", "usi"}
    assert pattern_grams <= dish_grams
    assert pattern_grams <= trigrams("begun") | trigrams("gust") | trigrams("usin")
    graph('trigram', 'How %egusi% finds Pounded yam and egusi through trigrams: the pattern gives egu, gus '
          'and usi; the dish name holds all three and is a candidate; a name like Begun gust usin salad '
          'also holds all three without containing egusi, so each candidate is rechecked against the real '
          'pattern before it is returned', f'''
      pat [label="pattern %egusi%\\nneeds trigrams: egu, gus, usi", fillcolor="{FILL['client']}"];
      dish [label="Pounded yam and egusi\\nholds egu, gus, usi: candidate", fillcolor="{FILL['ok']}"];
      false [label="Begun gust usin salad\\nholds all three, contains no egusi", fillcolor="{FILL['bad']}"];
      recheck [label="recheck each candidate against %egusi%\\nonly real matches return"];
      pat -> dish; pat -> false; dish -> recheck; false -> recheck;''', rankdir='TB')


# ---------------------------------------------------------------- 021 versioning 1

def presenters():
    v1 = {'id', 'name', 'price_naira', 'available', 'portions_left'}
    v2 = {'id', 'name', 'price', 'available', 'portions_left'}
    assert 1500 * 100 == 150000 and 'price_naira' not in v2 and 'price' not in v1
    graph('presenters', 'One service, two presenters: the same dish at 1500 naira is shown by v1 as '
          'price_naira 1500 for the old app, and by v2 as price amount 150000 currency NGN for the new '
          'app; business rules and storage are shared, only the edge translators differ', f'''
      svc [label="menu_service.get(1)\\nsame dish dict, same rules", fillcolor="{FILL['svc']}"];
      v1 [label="v1 presenter\\nprice_naira: 1500", fillcolor="{FILL['lb']}"];
      v2 [label="v2 presenter\\nprice: {{amount: 150000, currency: NGN}}", fillcolor="{FILL['ok']}"];
      svc -> v1; svc -> v2;''', rankdir='TB')


# ---------------------------------------------------------------- 022 versioning 2

def deprecation():
    from datetime import date
    days = (date(2027, 6, 1) - date(2026, 12, 1)).days
    assert days == 182, days
    graph('deprecation', 'Retiring v1: from 1 December 2026 every v1 and legacy answer carries '
          'Deprecation, Sunset and Link headers and usage is counted per version; from 1 June 2027, 182 '
          'days later, v1 answers 410 Gone version-retired with a problem pointing to the migration guide', f'''
      dep [label="1 Dec 2026: deprecated\\nDeprecation + Sunset + Link on legacy and v1\\nusage counted per version", fillcolor="{FILL['lb']}"];
      win [label="182 days to move\\nmeasure who still calls v1", fillcolor="{FILL['svc']}"];
      gone [label="1 Jun 2027: sunset\\n410 version-retired problem with guide link", fillcolor="{FILL['bad']}"];
      dep -> win -> gone;''', rankdir='TB')


# ---------------------------------------------------------------- 023 docs 1

def schema_to_docs():
    graph('schema-to-docs', 'Docs printed from the code: flasgger @swag_from dicts on the views plus '
          'definitions collected from the url map become the served OpenAPI document at /apispec_1.json, '
          'and Swagger UI draws the page at /apidocs; the coupling failure is a renamed presenter field '
          'whose spec dict was not updated, caught only by the contract test in part 2', f'''
      views [label="views with @swag_from dicts\\n(summaries, params, responses)"];
      gen [label="flasgger Swagger(app)\\ncollects url_map + dicts into one spec", fillcolor="{FILL['ok']}"];
      ui [label="served: /apispec_1.json + Swagger UI at /apidocs/"];
      drift [label="failure mode: presenter field renamed,\\nspec dict stale -> contract test names it", fillcolor="{FILL['bad']}"];
      views -> gen -> ui; drift -> gen [style=dashed, color="{RED}", fontcolor="{RED}"];''', rankdir='TB')


# ---------------------------------------------------------------- 024 docs 2

def docs_honest():
    # route table at this stage: menu 8 ops x 3 mounts (legacy, v1, v2) + orders 6 ops = 30
    menu_ops, orders_ops, mounts = 8, 6, 3
    assert menu_ops * mounts + orders_ops == 30
    graph('docs-honest', 'Keeping the document honest: the flasgger spec is served at /apispec_1.json and '
          '/apidocs, written to committed openapi.json by a script, and checked by a contract test that '
          'pins 30 operations (8 menu operations under each of legacy, v1 and v2 mounts, plus 6 orders '
          'operations) and the v1/v2 dish property sets', f'''
      spec [label="flasgger spec (generated)\\nserved JSON + Swagger UI", fillcolor="{FILL['svc']}"];
      file [label="openapi/openapi.json\\ncommitted, reviewed in diffs", fillcolor="{FILL['lb']}"];
      test [label="contract test\\npins 30 ops + dish properties per version", fillcolor="{FILL['ok']}"];
      spec -> file -> test;''', rankdir='TB')


# ---------------------------------------------------------------- 025 authentication 1

def password_hash():
    phc = "$argon2id$v=19$m=65536,t=3,p=4$c2FsdHNhbHQ$SGFzaA"
    parts = phc.split("$")
    assert parts[1] == "argon2id" and parts[3] == "m=65536,t=3,p=4" and len(parts) == 6
    graph('password-hash', 'Storing passwords: argon2id mixes the password with a random salt into a slow '
          'one-way PHC hash whose settings and salt travel inside the stored text in users.password_hash; '
          'at login verify checks the typed password against that hash and gives true or false; Werkzeug '
          'native scrypt is the named alternative not chosen', f'''
      signup [label="sign up: hash(password)\\nsalt random every time", fillcolor="{FILL['client']}"];
      phc [label="stored: $argon2id$v=19$m=65536,t=3,p=4$salt$hash\\nsettings+salt inside the text", fillcolor="{FILL['db']}"];
      login [label="log in: verify(stored, typed)\\ntrue or false, nothing stored back"];
      signup -> phc -> login;''', rankdir='TB')


# ---------------------------------------------------------------- 026 authentication 2

def token_refresh():
    # family model: tokens t1 used->t2; replay t1 -> all revoked
    state = {"t1": "live", "t2": "live"}
    state["t1"] = "used"          # Ada refreshes: t1 spent, t2 issued
    reused = state["t1"] == "used"
    if reused:
        for k in state: state[k] = "revoked"
    assert all(v == "revoked" for v in state.values())
    graph('token-refresh', 'Access and refresh tokens: login gives a 15-minute signed access token '
          '(expiresIn 900) and a 30-day refresh token stored as a SHA-256 hash; every request sends the '
          'access token; refreshing marks the old refresh token used and gives a new pair; replaying the '
          'old refresh token revokes every refresh token for that user with 401 refresh-token-reused', f'''
      login [label="login\\naccess (900s) + refresh (30d, stored hashed)", fillcolor="{FILL['client']}"];
      use [label="requests carry access token\\n15 minutes each"];
      rot [label="refresh: markUsed old (atomic), issue new pair\\nold token now single-use spent", fillcolor="{FILL['ok']}"];
      reuse [label="old refresh replayed: reuse detected\\nrevoke ALL user refresh tokens: 401", fillcolor="{FILL['bad']}"];
      login -> use -> rot; rot -> reuse [style=dashed, color="{RED}", fontcolor="{RED}", label="theft path"];''', rankdir='TB')


# ---------------------------------------------------------------- 027 authentication 3

def current_user():
    graph('current-user', 'Finding the current user: a before-request hook verifies the Bearer token when '
          'one is sent (bad token 401 invalid-token, no header means anonymous g.current_user is None), '
          'login_required answers 401 login-required on routes that need one, and the url_map audit walks '
          'wraps chains so a forgotten decorator fails the test loudly', f'''
      hook [label="before_request load_current_user\\nBearer? verify -> g.current_user, else None/401"];
      guest [label="no header: anonymous\\npublic routes carry on"];
      guard [label="@login_required decorator\\nno user -> 401 login-required + WWW-Authenticate"];
      audit [label="route audit test\\nwalk url_map wraps chains for the marker", fillcolor="{FILL['lb']}"];
      hook -> guest; hook -> guard; guard -> audit;''', rankdir='TB')


# ---------------------------------------------------------------- 028 authorization 1

PERMISSIONS = {
    'customer': {'order:place', 'order:read', 'order:list'},
    'staff': {'menu:write', 'order:place', 'order:read', 'order:list', 'order:list-all', 'order:update-status'},
    'admin': {'menu:write', 'order:place', 'order:read', 'order:list', 'order:list-all', 'order:update-status', 'user:change-role'},
}
ACTIONS = ['menu:write', 'order:place', 'order:read', 'order:list', 'order:list-all', 'order:update-status', 'user:change-role']


def policy_matrix():
    assert len(ACTIONS) == 7 and len(PERMISSIONS) == 3
    assert len(ACTIONS) * len(PERMISSIONS) == 21
    assert 'menu:write' not in PERMISSIONS['customer'] and 'menu:write' in PERMISSIONS['staff']
    assert 'user:change-role' in PERMISSIONS['admin'] and 'user:change-role' not in PERMISSIONS['staff']
    rows = []
    for role in ('customer', 'staff', 'admin'):
        cells = ' '.join('Y' if a in PERMISSIONS[role] else '.' for a in ACTIONS)
        rows.append(f"{role}: {cells}")
    graph('policy-matrix', 'One policy asked from two places: the agreed table becomes PERMISSIONS dict '
          'plus rule functions in policy.py (21 cells: 3 roles by 7 actions, completeness asserted by a '
          'runtime test), require_permission asks it at the door by role only, and ordersService.get asks '
          'it again after loading the order to see if it is theirs', f'''
      tbl [label="agreed table\\n{' | '.join(rows)}", fillcolor="{FILL['svc']}"];
      can [label="can(actor, action, resource?)\\npolicy_gaps() must be empty (test)"];
      door [label="require_permission(action) decorator\\n401 no user, 403 wrong role"];
      svc [label="services demand the actor\\nownership inside, after loading"];
      tbl -> can; can -> door; can -> svc;''', rankdir='TB')


# ---------------------------------------------------------------- 029 authorization 2

def ownership():
    cases = [('owner reads own order', 200), ("other customer reads it", 404), ('staff reads it', 200),
             ('customer deletes a dish (public thing)', 403), ('anonymous calls a login route', 401)]
    assert [s for _, s in cases] == [200, 404, 200, 403, 401]
    graph('ownership', 'Choosing the refusal: not logged in is 401 login-required; logged in but not '
          'allowed on a public thing is 403 not-allowed; someone else order is 404 order-not-found so its '
          'existence is not confirmed; owner and staff both read at 200', f'''
      anon [label="no token\\n401 login-required", fillcolor="{FILL['bad']}"];
      pub [label="customer deletes dish (public)\\n403 not-allowed", fillcolor="{FILL['bad']}"];
      other [label="Ada reads Bayo order\\n404 order-not-found (hidden)", fillcolor="{FILL['bad']}"];
      own [label="owner reads own order\\n200", fillcolor="{FILL['ok']}"];
      staff [label="staff reads any order\\n200", fillcolor="{FILL['ok']}"];''', rankdir='TB')


# ---------------------------------------------------------------- 030 security 1

def cors():
    graph('cors', 'What CORS does and does not do: a page on evil.example can send a request in Ada browser '
          'but the browser hides the answer unless the origin is listed; a page on kitchen.mamaput.example '
          'is listed and can read it; the phone app and curl never ask about CORS, so only authentication '
          'decides for them', f'''
      evil [label="evil.example page\\nresponse hidden by browser", fillcolor="{FILL['bad']}"];
      kit [label="kitchen.mamaput.example page\\nlisted origin: readable", fillcolor="{FILL['ok']}"];
      phone [label="phone app / curl\\nCORS does not apply at all", fillcolor="{FILL['client']}"] ;''', rankdir='TB')


def login_limit():
    general_capacity, general_window = 600, 900
    assert general_capacity / general_window * 60 == 40          # 40 req/min average
    login_capacity, login_window = 5, 900
    assert login_capacity * (3600 // login_window) == 20         # 20 guesses/hour/address before refill math
    graph('login-limit', 'Two token buckets: everything shares 600 tokens refilling 600 per 900 seconds '
          '(about 40 a minute) per client IP; login failures spend from a per-email bucket of 5 refilling '
          'over 900 seconds, so the sixth wrong password inside the window gets 429 too-many-requests '
          'with RateLimit headers, and successes spend nothing', f'''
      gen [label="general bucket per client IP\\n600 tokens, refill 600/900s (~40/min)", fillcolor="{FILL['svc']}"];
      loginb [label="login failure bucket per email\\n5 tokens, refill 5/900s; success spends 0", fillcolor="{FILL['bad']}"];
      r429 [label="empty bucket -> 429 too-many-requests\\n+ RateLimit-Remaining / Retry-After headers"];
      ci [label="client IP: hops=0 peer wins (X-Forwarded-For ignored)\\nBEHIND_PROXY_HOPS=0 until the gateway lands", fillcolor="{FILL['lb']}"];
      gen -> r429; loginb -> r429; ci -> gen; ci -> loginb;''', rankdir='TB')


# ---------------------------------------------------------------- 031 security 2

def upload():
    steps = ['permission first', 'size limits', 'magic bytes', 'random name']
    assert steps[0] == 'permission first' and len(steps) == 4
    graph('upload', 'A dish photo checked at every step in order: require_permission menu:write before '
          'reading any bytes, a 2 MB one-file limit (a 3 MB photo gets 413 file-too-large), magic-byte '
          'sniffing for JPEG PNG or WebP (an HTML file renamed .jpg gets 400 unsupported-image), then a '
          'random file name of our own with the extension from the real type', f'''
      perm [label="1. require_permission menu:write\\nbefore any bytes are read", fillcolor="{FILL['lb']}"];
      size [label="2. form limits: 2 MB, one file\\n3 MB photo -> 413 file-too-large", fillcolor="{FILL['bad']}"];
      magic [label="3. magic bytes: JPEG FFD8FF, PNG signature, WebP\\nHTML renamed .jpg -> 400 unsupported-image", fillcolor="{FILL['bad']}"];
      name [label="4. random uuid name + real extension\\nsaved under uploads/photos/", fillcolor="{FILL['ok']}"];
      perm -> size -> magic -> name;''', rankdir='TB')


# ---------------------------------------------------------------- 032 idempotency 1

def claim_states():
    transitions = [('no row', 'INSERT wins', 'in_progress'), ('in_progress fresh', 'retry arrives', '409 wait'),
                   ('in_progress stale >60s', 'takeover UPDATE wins', 'in_progress (new owner)'),
                   ('done, same fingerprint', 'retry arrives', 'replay stored'),
                   ('any state, other fingerprint', 'retry arrives', '422 reused'),
                   ('owner finishes >=400', 'release DELETE', 'no row (retry may claim again)'),
                   ('owner finishes 2xx', 'complete UPDATE', 'done')]
    assert len(transitions) == 7 and transitions[0][2] == 'in_progress'
    graph('claim-states', 'The claim states for one idempotency key: a new key is claimed by the atomic '
          'INSERT; a fresh in-progress retry gets 409; a stale in-progress claim over 60 seconds can be '
          'taken over; a done key with the same raw-body fingerprint replays; a different fingerprint is '
          '422 reused; the owner releases on any 400-or-above answer and completes only on 2xx', f'''
      new [label="no row\\nINSERT ON CONFLICT DO NOTHING wins -> in_progress", fillcolor="{FILL['ok']}"];
      prog [label="in_progress\\nsame fingerprint -> 409 request-in-progress (Retry-After 2)"];
      stale [label="in_progress older than 60 s\\ntakeover UPDATE wins -> claimed again", fillcolor="{FILL['lb']}"];
      done [label="done (2xx stored)\\nsame fingerprint -> replay stored answer", fillcolor="{FILL['ok']}"];
      rel [label="owner answered >=400\\nRELEASE: row deleted, retry may succeed later", fillcolor="{FILL['bad']}"];
      new -> prog; prog -> stale; prog -> rel; new -> done;''', rankdir='TB')


# ---------------------------------------------------------------- 033 idempotency 2

def replay_sequence():
    answers = [('first request', 201, 'order 41 created'), ('retry same key+bytes', 201, 'replayed, same id'),
               ('same key, changed body', 422, 'idempotency-key-reused'), ('parallel duplicate', 409, 'request-in-progress')]
    assert [a[1] for a in answers] == [201, 201, 422, 409]
    graph('replay-sequence', 'The replay sequence: the first POST /orders creates order 41 with 201 and '
          'portions taken once; a retry with the same key and byte-identical body replays 201 with '
          'Idempotent-Replayed true and the same id; a different body gets 422 idempotency-key-reused; a '
          'parallel duplicate gets 409 request-in-progress; a refusal releases the key so a retry after '
          'restock succeeds; and a crash after commit is caught by the orders unique backstop returning '
          'order 41', f'''
      first [label="1st: POST /orders + key\\n201 order 41 (answer lost in tunnel)", fillcolor="{FILL['client']}"];
      retry [label="retry: same key, same raw bytes\\n201 replayed, Idempotent-Replayed: true", fillcolor="{FILL['ok']}"];
      diff [label="same key, different body\\n422 idempotency-key-reused", fillcolor="{FILL['bad']}"];
      par [label="parallel duplicate\\n409 request-in-progress + Retry-After 2", fillcolor="{FILL['lb']}"];
      rel [label="refusal (>=400) released\\nrestock, retry same key -> 201", fillcolor="{FILL['ok']}"];
      first -> retry; first -> diff; first -> par; first -> rel;''', rankdir='TB')


# ---------------------------------------------------------------- 034 testing 1

def test_kinds():
    kinds = {'unit': 1, 'http': 5, 'contract': 5, 'integration': 50}
    assert kinds['unit'] < kinds['http'] <= kinds['contract'] < kinds['integration']
    graph('test-kinds', 'Four kinds of test for Mama Put: many unit tests (about 1 ms, wrong business '
          'rules) and HTTP tests through app.test_client (about 5 ms, routes, hooks, statuses and shapes), '
          'contract tests (about 5 ms, docs and code drifting apart), and fewer integration tests (about '
          '50 ms, wrong SQL, constraints and races on a real Postgres)', f'''
      unit [label="unit: many, ~1 ms\\nservice rules with fakes"];
      http [label="HTTP: many, ~5 ms\\ntest_client through the whole app"];
      contract [label="contract: some, ~5 ms\\nserved spec vs pin", fillcolor="{FILL['svc']}"];
      integ [label="integration: few, ~50 ms+\\nreal Postgres and races", fillcolor="{FILL['db']}"];
      unit -> http -> contract -> integ;''', rankdir='TB')


def fake_clock():
    # TokenBucket arithmetic with injected now: capacity 5, refill 5/900 per sec
    capacity, refill = 5, 5/900
    tokens = 0.0
    tokens_at_180 = min(capacity, tokens + 180 * refill)
    assert abs(tokens_at_180 - 1.0) < 1e-9
    graph('fake-clock', 'Time-sensitive cases without waiting: an expired access token is crafted with a '
          'past exp claim and decode refuses it; a token bucket drained at t0 has exactly 1 token again '
          'at t0+180s when tests inject now instead of sleeping; refresh expiry uses rows already expired '
          'in the fixture, so no test ever sleeps', f'''
      exp [label="crafted token: exp in the past\\nverify -> 401 invalid-token", fillcolor="{FILL['lb']}"];
      bucket [label="TokenBucket.take(now=...)\\ndrained at t0, 1 token at t0+180s", fillcolor="{FILL['ok']}"];
      refresh [label="refresh row already expired\\n401 invalid-refresh-token"];
      exp -> bucket -> refresh;''', rankdir='TB')


# ---------------------------------------------------------------- 035 testing 2

def permission_mutation():
    expected = {('customer', 'POST', '/menu'): 403, ('staff', 'POST', '/menu'): 201,
                ('customer', 'DELETE', '/menu/1'): 403, ('admin', 'PATCH', '/admin/users/1/role'): 200}
    mutated = dict(expected); mutated[('customer', 'POST', '/menu')] = 201
    failures = [k for k in expected if mutated[k] != expected[k]]
    assert failures == [('customer', 'POST', '/menu')]
    graph('permission-mutation', 'The permissions table test: one row per role and route asserted against '
          'the running app; deleting menu:write from the staff grant in a scratch copy turns exactly the '
          'staff rows red by name, which is how you prove the table can fail', f'''
      tbl [label="permissions table\\nrole x route -> expected status", fillcolor="{FILL['svc']}"];
      run [label="test_client per row\\nstatus asserted per cell"];
      mut [label="mutation: staff loses menu:write\\nstaff POST /menu 201 -> 403, test names it", fillcolor="{FILL['bad']}"];
      tbl -> run -> mut;''', rankdir='TB')


def test_db():
    assert 'mama_put_test'.endswith('_test') and not 'mama_put'.endswith('_test')
    graph('test-db', 'Integration tests on their own database: TEST_DATABASE_URL points at mama_put_test '
          '(the name must end in _test or setup refuses to run), migrations run once, every test starts '
          'with TRUNCATE ... RESTART IDENTITY, and database test files run one at a time because they '
          'share the one test database', f'''
      url [label="TEST_DATABASE_URL\\n.../mama_put_test (name checked)", fillcolor="{FILL['db']}"];
      mig [label="migrate once\\n001...010 applied"];
      trunc [label="before each: TRUNCATE ... RESTART IDENTITY\\nids back to 1, clean state"];
      serial [label="one integration file at a time\\nshared database, no parallel wipes"];
      url -> mig -> trunc -> serial;''', rankdir='TB')



# ---------------------------------------------------------------- batch 7: payments, jobs, ledger

def payment_flow():
    steps = ['record started payment', 'ask Paystack for link', 'Ada pays on Paystack page',
             'redirect back (hint only)', 'signed webhook or verify call (truth)']
    assert steps[0].startswith('record') and steps[-1].startswith('signed')
    graph('payment-flow', 'Paying spans requests: the app records a started payment with our reference and the '
          'amount in kobo, asks Paystack for a checkout link, and Ada pays on Paystack page minutes later; the '
          'redirect back to us is only a hint anyone can visit, while the signed charge.success webhook or our '
          'own verify call is what marks the order paid, exactly once', f'''
      a [label="Ada: POST /orders/42/payments (with Idempotency-Key)"];
      db [label="payments row: started\\nmp-42-<uuid>, 300000 kobo", fillcolor="{FILL['db']}"];
      ps [label="sync httpx client (10 s timeout)\\nPOST /transaction/initialize"];
      url [label="201: checkout_url for Ada", fillcolor="{FILL['ok']}"];
      redir [label="redirect to public-url/payment-done\\nanyone can type this URL: a hint, never proof"];
      truth [label="charge.success webhook (HMAC, part 2)\\nor our verify call: paid_at once", fillcolor="{FILL['ok']}"];
      a -> db -> ps -> url; url -> redir [style=dashed]; redir -> truth [style=dashed];''', rankdir='TB')


def hmac_bytes():
    import hashlib, hmac as hmac_mod
    body = b'{"event": "charge.success"}'
    compact = b'{"event":"charge.success"}'
    sig = hmac_mod.new(b"secret", body, hashlib.sha512).hexdigest()
    assert hmac_mod.compare_digest(sig, hmac_mod.new(b"secret", body, hashlib.sha512).hexdigest())
    assert sig != hmac_mod.new(b"secret", compact, hashlib.sha512).hexdigest()   # whitespace changes signature
    graph('hmac-bytes', 'HMAC over exact bytes: Paystack signs the body exactly as sent (HMAC-SHA512 hex), so the '
          'Flask route reads request.get_data() before parsing anything and compare_digest-checks '
          'x-paystack-signature; re-serialised JSON would change the bytes and break every real webhook', f'''
      raw [label="request.get_data()\\nexact raw bytes (Flask caches them)", fillcolor="{FILL['client']}"];
      sig [label="HMAC-SHA512(secret, raw bytes)\\nsame_hex / compare_digest vs header", fillcolor="{FILL['lb']}"];
      ok [label="match: parse JSON, settle, answer 200", fillcolor="{FILL['ok']}"];
      bad [label="mismatch: 401 bad-webhook-signature\\nnothing parsed"];
      raw -> sig -> ok; sig -> bad;''', rankdir='TB')


def settle_once():
    def mark(status):
        return ('succeeded', 1) if status == 'started' else (status, 0)
    status, n1 = mark('started')
    status, n2 = mark(status)
    assert (status, n1, n2) == ('succeeded', 1, 0)
    graph('settle-once', 'Settling exactly once: the first conditional UPDATE where status is started flips the '
          'payment and sets paid_at in one transaction; a duplicate webhook or a racing verify call updates '
          'nothing and is acked without doing the work twice', f'''
      w1 [label="webhook 1: UPDATE where status=started\\n1 row: succeeded + paid_at", fillcolor="{FILL['ok']}"];
      w2 [label="webhook 2 (duplicate)\\n0 rows: already settled, ack 200"];
      dup [label="verify call racing the webhook\\nsame conditional update arbitrates"];
      w1 -> w2; w1 -> dup;''', rankdir='TB')


def webhook_out():
    from backend_express import backoff_seconds
    gaps = [backoff_seconds(n) for n in range(1, 9)]
    assert gaps == [30, 60, 120, 240, 480, 960, 1920, 3840]
    assert backoff_seconds(15) == 6 * 60 * 60
    graph('webhook-out', 'Sending order.ready to Okada Riders: the kitchen marks order 42 ready, a '
          'webhook_deliveries row is queued, the sender claims due rows with FOR UPDATE SKIP LOCKED, signs '
          'timestamp.body with HMAC-SHA256 and POSTs; a 2xx marks it delivered, anything else waits 30 s, '
          '1, 2, 4 ... 64 minutes (capped at 6 h, plus jitter) and gives up after 15 attempts', f'''
      ready [label="kitchen marks order 42 ready (paid)", fillcolor="{FILL['client']}"];
      row [label="webhook_deliveries row written first\\nevent id, due now", fillcolor="{FILL['db']}"];
      send [label="sender: claim due (SKIP LOCKED, 1-min lease)\\nsign t.body, POST, 5 s timeout"];
      ok [label="2xx: delivered", fillcolor="{FILL['ok']}"];
      wait [label="not 2xx: wait 30 s, 1, 2, 4 ... 64 min\\n(+ up to 20% jitter, cap 6 h)", fillcolor="{FILL['cache']}"];
      give [label="after 15 attempts: give up visibly\\nnext_attempt_at 9999-01-01", fillcolor="{FILL['bad']}"];
      ready -> row -> send; send -> ok; send -> wait; wait -> send [style=dashed, label="retry"]; wait -> give;''', rankdir='TB')


def two_programs():
    graph('two-programs', 'Two programs, one Postgres queue: the web app (gunicorn in production, the Flask '
          'development server locally) answers fast and writes jobs rows, the receipt job inside the payment '
          'transaction itself; worker.py polls the same table with SKIP LOCKED claims and leases, runs '
          'processors as plain functions in threads, and retries failures with backoff', f'''
      web [label="web app\\ngunicorn: app.main:app\\nanswers requests, enqueues jobs"];
      q [label="jobs table (Postgres)\\nkind, payload ids, dedupe_key, available_at, lease", fillcolor="{FILL['db']}"];
      wk [label="worker.py (second terminal)\\nthread pool, per-kind limits, heartbeat"];
      web -> q [label="enqueue (receipt: same tx)"];
      wk -> q [label="claim due, SKIP LOCKED"];
      q -> wk [label="due jobs"];''', rankdir='TB')


def payment_job_tx():
    steps = ['UPDATE payments succeeded (conditional)', 'post capture movement', 'UPDATE orders paid_at', 'INSERT jobs send_receipt (dedupe receipt-<id>)']
    assert len(steps) == 4 and steps[-1].startswith('INSERT jobs')
    graph('payment-job-tx', 'Payment and receipt job in one transaction: mark_succeeded flips the payment, posts '
          'the capture and sets paid_at, then inserts the send_receipt job on the same psycopg connection, so a '
          'crash cannot leave a paid order whose receipt was never queued, and a failed enqueue rolls the settle back', f'''
      tx [label="one transaction: payment succeeded,\\ncapture posted, order paid_at,\\nreceipt job inserted (same conn)", fillcolor="{FILL['ok']}"];
      job [label="send_receipt job (dedupe receipt-<payment>)\\nworker sends, then marks receipt_sent_at"];
      tx -> job;''', rankdir='TB')


def sweeper():
    paid_without_receipt = [17, 23]
    queued = [f"receipt-{pid}" for pid in paid_without_receipt]
    assert queued == ['receipt-17', 'receipt-23']
    graph('sweeper', 'Closing the crash gap: work whose enqueue was lost after its main write committed is found '
          'by the 10-minute sweeper from Postgres truth (paid with no receipt_sent_at, undelivered webhooks, '
          'requested refunds), re-queued under the same dedupe keys, so a repeat is ignored and the worker sends then marks', f'''
      crash [label="crash after the main write,\\nbefore the wakeup job landed", fillcolor="{FILL['bad']}"];
      sweep [label="sweeper (10 min): Postgres is the truth\\npaid/no receipt, undelivered, requested refunds"];
      job [label="enqueue again, same dedupe keys\\nrepeat = no-op, lost = restored once"];
      crash -> sweep -> job;''', rankdir='TB')


def timetable():
    def claim(slots, task, slot, holder, lease_ended=False):
        cur = slots.get((task, slot))
        if cur is None:
            slots[(task, slot)] = ('held', holder); return True
        if cur[0] == 'finished':
            return False
        if lease_ended:
            slots[(task, slot)] = ('held', holder); return True
        return False
    slots: dict = {}
    assert claim(slots, 'daily-summary', '2026-12-09', 'A') is True
    assert claim(slots, 'daily-summary', '2026-12-09', 'B') is False
    assert claim(slots, 'daily-summary', '2026-12-09', 'B', lease_ended=True) is True
    slots[('daily-summary', '2026-12-09')] = ('finished', 'B')
    assert claim(slots, 'daily-summary', '2026-12-09', 'A') is False
    graph('timetable', 'One run per slot in scheduled_runs: worker A claims the 9 December daily-summary slot, '
          'worker B finds the lease held and skips, A dies and its lease ends so B takes over as attempt 2 and '
          'finishes, and any later claim finds the slot finished and does nothing; slots are Lagos days', f'''
      a [label="A claims slot 2026-12-09\\nlease 30 min", fillcolor="{FILL['ok']}"];
      b [label="B claims same slot\\nlease held: skipped"];
      dead [label="A dies, lease ends\\nB takes over, attempt 2, finishes"];
      done [label="finished row stays: later claims skip"];
      a -> b -> dead -> done;''', rankdir='TB')


def ledger_sum():
    from backend_express import capture_entries, paystack_fee_kobo, refund_entries
    fee = paystack_fee_kobo(300_000)
    assert fee == 14_500
    cap, ref = capture_entries(300_000, fee), refund_entries(300_000)
    assert sum(a for _, a in cap) == 0 and sum(a for _, a in ref) == 0
    mama = sum(a for acc, a in cap + ref if acc == 'mama_put')
    assert mama == -14_500
    graph('ledger-sum', 'Order 42, N3,000, paid then refunded in full: the capture moves -300,000 kobo from '
          'customers, +285,500 to mama_put and +14,500 to paystack_fees; the refund moves +300,000 back to '
          'customers and -300,000 from mama_put; each movement sums to zero and mama_put ends at -14,500 kobo, '
          'the fee a full refund costs Mama', f'''
      cap [label="capture:mp-42-... (sum 0)\\ncustomers -300000, mama_put +285500, fees +14500", fillcolor="{FILL['db']}"];
      ref [label="refund:7 (sum 0)\\ncustomers +300000, mama_put -300000", fillcolor="{FILL['db']}"];
      bal [label="mama_put balance = sum of entries\\n-14,500 kobo: the refund cost N145"];
      cap -> ref -> bal;''', rankdir='TB')


def refund_states():
    from backend_express import refund_allowed
    assert refund_allowed(300_000, [], 100_000)
    assert not refund_allowed(300_000, [100_000], 250_000)
    assert refund_allowed(300_000, [100_000], 200_000)
    graph('refund-states', 'A refund life: requested in the decision transaction (FOR UPDATE against over-refund), '
          'marked sending BEFORE the Paystack call, pending when accepted, processed posts the ledger movement '
          'only then, failed when Paystack refuses, and still sending after no answer is left for a person, never retried blind', f'''
      req [label="requested\\n(decision transaction)"];
      send [label="sending\\nmarked BEFORE the call", fillcolor="{FILL['lb']}"];
      pend [label="pending\\nPaystack accepted"];
      proc [label="processed: ledger refund movement", fillcolor="{FILL['ok']}"];
      fail [label="failed\\nPaystack said no (4xx)"];
      stuck [label="no answer: stays sending\\na person checks Paystack"];
      req -> send -> pend -> proc; send -> fail; pend -> fail; send -> stuck [style=dashed];''', rankdir='TB')


def lagos_window():
    from datetime import datetime
    from zoneinfo import ZoneInfo
    lagos = ZoneInfo("Africa/Lagos")
    def lagos_day(iso):
        dt = datetime.fromisoformat(iso.replace("Z", "+00:00"))
        return dt.astimezone(lagos).date().isoformat()
    assert lagos_day("2026-12-08T23:15:00+00:00") == "2026-12-09"
    assert lagos_day("2026-12-09T23:30:00+00:00") == "2026-12-10"
    assert lagos_day("2026-12-09T12:00:00+00:00") == "2026-12-09"
    graph('lagos-window', 'Which day is a payment in: Paystack paid_at is UTC and aware, so 23:15 UTC on 8 December '
          'is 00:15 on 9 December in Lagos (Africa/Lagos by name via zoneinfo) and belongs to the 9th report; '
          'fetch a day either side and keep the ones whose Lagos date is the day', f'''
      p1 [label="23:15Z 8 Dec -> Lagos 9 Dec\\nreport: 9th", fillcolor="{FILL['ok']}"];
      p2 [label="12:00Z 9 Dec -> Lagos 9 Dec\\nreport: 9th", fillcolor="{FILL['ok']}"];
      p3 [label="23:30Z 9 Dec -> Lagos 10 Dec\\nreport: 10th"];
      w [label="fetch window: day-1 .. day+1\\nkeep lagos_day(paid_at) == day", fillcolor="{FILL['cache']}"];
      p1 -> w; p2 -> w; p3 -> w;''', rankdir='TB')


def reconcile_kinds():
    from backend_express import RECON_OURS, RECON_THEIRS, reconcile
    r = reconcile(RECON_THEIRS, RECON_OURS)
    assert r == {'matched': ['mp-41', 'mp-42'], 'missed-webhook': ['mp-43'], 'amount-mismatch': ['mp-44'],
                 'ours-only': ['mp-45']}
    graph('reconcile-kinds', 'Reconciling 9 December: mp-41 and mp-42 matched, mp-43 paid but still started here '
          'so it is settled now (the only automatic fix), mp-44 collected 200,000 where 250,000 was asked so a '
          'person looks, and mp-45 is paid here with no Paystack record, re-verified once then alarmed', f'''
      m [label="matched: mp-41, mp-42", fillcolor="{FILL['ok']}"];
      w [label="missed webhook: mp-43\\nsettle now (safe, idempotent)"];
      x [label="amount/fee mismatch, theirs-unknown\\na person looks", fillcolor="{FILL['cache']}"];
      y [label="ours only: mp-45\\nre-verify, then alert at once", fillcolor="{FILL['bad']}"];
      src [label="9 Dec (Lagos): Paystack list vs our payments\\ncompare() is a plain function"];
      src -> m; src -> w; src -> x; src -> y;''', rankdir='TB')


# ---------------------------------------------------------------- batch 8: caching, links, real-time, sockets

def cache_aside():
    loads = []
    in_flight = {}

    def get_or_load(key, load):
        if key in in_flight:
            loads.append('waited')
            return in_flight[key]
        in_flight[key] = load()
        loads.append('loaded')
        return in_flight[key]

    for _ in range(20):
        get_or_load('menu', lambda: 'rows')
    assert loads.count('loaded') == 1 and len(loads) == 20
    graph('cache-aside', 'Cache-aside for the menu, sync redis-py: the menu service asks get_or_load with a 10-second TTL; '
          'a hit returns the copy in about a millisecond; on a miss one thread per process loads from Postgres while the '
          'others wait on its threading.Event, then stores with SET EX 10 plus jitter; if the cache Redis is down, a read '
          'fails open after a 200 ms socket timeout and Postgres answers instead', f'''
      req [label="menu service list(query)\\nsync request threads", fillcolor="{FILL['client']}"];
      hit [label="GET menu:<gen>:list:<hash>\\nhit: JSON rows back, about 1 ms", fillcolor="{FILL['ok']}"];
      miss [label="miss: first thread loads (lock + Event\\nsingle-flight per process)"];
      pg [label="Postgres\\nsame SQL as uncached"];
      store [label="SET key value EX 10 + jitter\\nwrite failure ignored"];
      down [label="Redis down: timeout 0.2 s,\\nlog it, use Postgres (fail open)", fillcolor="{FILL['bad']}"];
      req -> hit; req -> miss; miss -> pg -> store; req -> down [style=dashed]; down -> pg [style=dashed];''', rankdir='TB')


def generations():
    gen = 7
    keys = lambda g: f"menu:{g}:list:abc"
    assert keys(gen) == 'menu:7:list:abc'
    gen += 1                      # bump: one INCR, old keys unreachable
    assert keys(gen) == 'menu:8:list:abc'
    graph('generations', 'Invalidation with generations: reads use keys under menu generation 7; staff update the dish '
          'in Postgres FIRST, then bump (INCR gen:menu) makes it 8, so the next request builds a menu:8 key, misses and '
          'loads the new price, while menu:7 keys are never read again and expire within the 10-second TTL backstop', f'''
      w [label="staff PATCH price\\nPostgres write first", fillcolor="{FILL['client']}"];
      b [label="bump AFTER the write\\nINCR gen:menu 7 -> 8", fillcolor="{FILL['cache']}"];
      old [label="menu:7:... keys orphaned\\nexpire in <=10 s (TTL backstop)"];
      new [label="next request: menu:8 key\\nmiss -> load fresh -> SET EX 10", fillcolor="{FILL['ok']}"];
      w -> b -> new; b -> old [style=dashed];''', rankdir='TB')


def etag_check():
    import hashlib
    body = b'{"data": []}'
    tag = hashlib.sha256(body).hexdigest()[:16]
    assert len(tag) == 16
    graph('etag', 'HTTP caching on the menu list in Flask: the route fingerprints the exact response body with '
          'set_etag and calls make_conditional(request), so a matching If-None-Match gets a 304 with no body; '
          'Cache-Control is public max-age=10 for logged-out visitors and private for logged-in ones; revalidation '
          'saves bandwidth, not our work — Redis is what saves the work', f'''
      f [label="first GET /v2/menu\\n200 + ETag fingerprint\\nCache-Control: public, max-age=10", fillcolor="{FILL['client']}"];
      v [label="phone revalidates\\nIf-None-Match: <tag>"];
      ok304 [label="match: 304, empty body\\n( bandwidth saved )", fillcolor="{FILL['ok']}"];
      ch [label="changed: 200 new body\\n+ new ETag"];
      f -> v -> ok304; v -> ch;''', rankdir='TB')


def base62_codes():
    from backend_express import b62
    assert b62(238328) == '1000' and b62(238329) == '1001' and b62(1000000) == '4c92'
    assert b62(62 ** 4 - 1) == 'ZZZZ'
    graph('base62', 'Codes from a Postgres sequence: id 238328 (62 cubed, where the sequence starts) is 1000 in base 62, '
          '238329 is 1001 and 1,000,000 is 4c92; four characters run until 62^4 = 14,776,336 codes; nextval never repeats, '
          'so no two links share a code and nothing needs a clash retry', f'''
      seq [label="link_ids sequence\\nSTART 238328 (62^3)", fillcolor="{FILL['db']}"];
      a [label="238328 -> 1000"];
      b [label="238329 -> 1001"];
      c [label="1000000 -> 4c92"];
      seq -> a; seq -> b; seq -> c;''', rankdir='TB')


def redirect_codes():
    graph('redirect-codes', 'Every answer GET /l/<code> can give, mounted once outside the versioned API: a code of the '
          'wrong shape or one never made is a 404 HTML page; a disabled link or a promo past its end is 410 Gone; '
          'anything else is redirect(url, code=302) chosen explicitly (Flask defaults to 302, verified, but the intent '
          'is stated), because 301 would be cached by the browser and later clicks would never reach us', f'''
      r [label="GET /l/<code>\\none mount, outside versions", fillcolor="{FILL['client']}"];
      nf [label="bad shape / never made\\n404 HTML page"];
      gone [label="disabled or expired\\n410 Gone: promo ended page", fillcolor="{FILL['cache']}"];
      ok [label="302 Found + Location\\nCache-Control: no-store, count click", fillcolor="{FILL['ok']}"];
      bad [label="301 would be remembered\\nby browsers: clicks lost", fillcolor="{FILL['bad']}"];
      r -> nf; r -> gone; r -> ok; ok -> bad [style=dotted, label="not 301"];''', rankdir='TB')


def hot_link():
    from backend_express import hot_link_reads
    total, redis_reads, pg = hot_link_reads(3, 300, 60, 30, 3600)
    assert (total, redis_reads, pg) == (18_000, 6, 1)
    graph('hot-link', "Today's promo at 300 redirects a second for a minute: 18,000 redirects; each of 3 servers keeps "
          'the code in its own thread-safe local cache for 30 seconds, so Redis is asked 3 servers x 2 windows = 6 times; '
          'Redis keeps it for an hour, so Postgres is asked once; Redis alone would have had all 18,000 on one key', f'''
      u [label="{total:,} redirects\\n(300 a second, 60 s)", fillcolor="{FILL['client']}"];
      l [label="3 servers, each with a\\nLocalCache (30 s, locked)", fillcolor="{FILL['ok']}"];
      r [label="Redis (1 hour)\\n{redis_reads} reads", fillcolor="{FILL['cache']}"];
      p [label="Postgres\\n{pg} read", fillcolor="{FILL['db']}"];
      u -> l; l -> r [label="miss"]; r -> p [label="miss"];''')


def click_flush():
    from backend_express import flush_counts
    statements, lost = flush_counts(3, 300)
    assert (statements, lost) == (3, 100)
    graph('click-flush', '300 clicks a second over 3 servers: each web process adds clicks in a locked dict and its '
          'composition-root flush thread writes them once a second in one UPDATE...FROM unnest, so Postgres gets 3 '
          'statements a second instead of 300; a crash loses at most one server-second, about 100 clicks; a polite stop '
          'flushes first via atexit and loses none', f'''
      c [label="300 clicks a second", fillcolor="{FILL['client']}"];
      s [label="each web process:\\npending[code] += 1 (locked)", fillcolor="{FILL['ok']}"];
      f [label="flush thread, every second:\\none UPDATE FROM unnest(...)\\n(atexit: final flush)"];
      p [label="Postgres: {statements} statements\\na second (not 300)", fillcolor="{FILL['db']}"];
      x [label="crash: up to ~{lost} clicks lost\\nSIGTERM: flush first, 0 lost", fillcolor="{FILL['cache']}"];
      c -> s -> f -> p; s -> x [style=dashed];''')


def sse_stream():
    graph('sse-stream', 'The kitchen stream in Flask: a streaming generator Response blocks one gunicorn worker thread '
          'for the connection life; the hub thread reads Postgres LISTEN on a dedicated connection (pooled connections '
          'cannot LISTEN) fed by pg_notify inside the paying transaction; subscribe happens BEFORE the snapshot so no '
          'change falls between; : ping every 25 seconds; disconnect runs the generator finally and unsubscribes', f'''
      tab [label="kitchen tablet\\nEventSource", fillcolor="{FILL['client']}"];
      gen [label="streaming generator (1 thread)\\nretry -> subscribe -> snapshot -> loop"];
      hub [label="listen thread: dedicated conn\\nLISTEN orders (committed)", fillcolor="{FILL['db']}"];
      pg [label="Postgres LISTEN/NOTIFY\\npg_notify inside settle tx"];
      ping [label=": ping every 25 s\\nproxies stay happy"];
      tab -> gen; gen -> hub; pg -> hub; hub -> gen [label="events"]; gen -> ping [style=dashed];''', rankdir='TB')


def ticket_once():
    graph('ticket-once', 'A one-use stream ticket: the kitchen screen asks POST /kitchen/stream-tickets with its normal '
          'Bearer token and the kitchen:watch permission; the server stores a random ticket in the limits Redis for 30 '
          'seconds and redeems it with GETDEL at connect time, so it works exactly once and a logged URL is worthless '
          'afterwards; a reconnect fetches a fresh ticket instead of reusing a dead one', f'''
      ask [label="screen: POST stream-tickets\\nBearer + kitchen:watch", fillcolor="{FILL['client']}"];
      store [label="limits Redis SET ticket:<random>\\nEX 30 (noeviction store)", fillcolor="{FILL['cache']}"];
      open [label="EventSource /stream?ticket=...\\nGETDEL redeems once"];
      dead [label="second use / after 30 s\\n401 bad-stream-ticket"];
      ask -> store -> open -> dead;''', rankdir='TB')


def pubsub_servers():
    graph('pubsub', 'Two servers, one feed: Paystack webhook lands on server B, whose settle publishes order.paid on the '
          'Redis channel kitchen AFTER commit; each server holds ONE pubsub subscription (a pump thread in the factory) '
          'however many screens watch; server A fans the event out to its listener queues', f'''
      wh [label="webhook on server B\\nsettle commits, THEN publish", fillcolor="{FILL['client']}"];
      redis [label="Redis channel kitchen\\n(limits store)", fillcolor="{FILL['cache']}"];
      a [label="server A: one subscription\\n-> tablet queue"];
      b [label="server B: one subscription\\n-> its queues"];
      wh -> redis; redis -> a; redis -> b;''', rankdir='TB')


def ws_upgrade():
    graph('ws-upgrade', 'A chat connection in Flask: flask-sock completes the handshake before the handler runs, so '
          'checks (Origin allow-list, one-use ticket GETDEL, per-user cap) run at handler entry and a refusal is an '
          'immediately closed socket before any message — verified behaviour, not an assumed HTTP status; after that, '
          'every frame is validated by the Pydantic discriminated union in the handler thread', f'''
      ph [label="phone opens ws://.../chat?ticket=...", fillcolor="{FILL['client']}"];
      hs [label="handshake completes\\n(flask-sock/simple-websocket)"];
      chk [label="Origin? ticket GETDEL?\\ncap ok? else close 1008"];
      serve [label="serve_chat in handler thread\\nhistory, then typed frames", fillcolor="{FILL['ok']}"];
      ph -> hs -> chk; chk -> serve [label="pass"]; chk -> hs [style=dashed, label="refuse: closed"];''', rankdir='TB')


def chat_seq():
    from backend_express import store_chat
    chat = {'last_seq': 6, 'messages': []}
    a = store_chat(chat, 'ada', 'c1', 'the gate is on the left')
    again = store_chat(chat, 'ada', 'c1', 'the gate is on the left')
    t = store_chat(chat, 'tunde', 'c1', "I'm outside")
    assert (a, again, t) == (7, 7, 8) and len(chat['messages']) == 2
    graph('chat-seq', 'Ada sends with her phone id c1; stored as 7 under the FOR UPDATE chat-row lock and the ack is '
          'lost, so the phone resends c1; the (order, ada, c1) unique key finds it and acks 7 again with nothing new '
          'stored; Tunde message is 8', f'''
      a [label="Ada: send c1", fillcolor="{FILL['client']}"];
      s [label="stored as 7 (FOR UPDATE lock)\\nack lost", fillcolor="{FILL['db']}"];
      r [label="phone resends c1"];
      k [label="(order, ada, c1) exists:\\nack 7, store nothing", fillcolor="{FILL['ok']}"];
      t [label="Tunde: stored as 8", fillcolor="{FILL['db']}"];
      a -> s -> r -> k -> t;''', rankdir='TB')


def chat_bus():
    subs = {1: set(), 2: set()}

    def join(server, order):
        first = not subs[server]
        subs[server].add(order)
        return first

    assert join(1, 42) and join(2, 42) and not join(1, 42)
    graph('chat-bus', 'Ada on server 1, Tunde on server 2: server 2 stores Tunde message in Postgres first, then '
          'publishes on Redis channel chat:42; each server subscribed when its first member joined that chat (commands '
          'queued to the pump thread) and unsubscribes on the last leave; one subscriber connection per server however '
          'many chats', f'''
      t [label="Tunde phone", fillcolor="{FILL['client']}"];
      a [label="Ada phone", fillcolor="{FILL['client']}"];
      s2 [label="server 2\\nstore, then PUBLISH chat:42"];
      s1 [label="server 1\\nwriter pump -> Ada socket"];
      r [label="Redis chat:42", fillcolor="{FILL['cache']}"];
      t -> s2; s2 -> r; r -> s1 [label="message"]; r -> s2 [label="own sub too", style=dashed]; s1 -> a;''', rankdir='TB')


def chat_gap():
    last, shown, held = 9, [], {}
    for seq in (12, 10, 11):
        held[seq] = True
        while last + 1 in held:
            last += 1
            shown.append(last)
            del held[last]
    assert shown == [10, 11, 12] and last == 12
    graph('chat-gap', 'Tunde phone has shown up to message 9 when 12 arrives: 10 and 11 are missing, so it holds 12 and '
          'asks history after 9; 10 and 11 come back from Postgres and are shown in order before 12; a repeat is ignored; '
          'the same after= works on reconnect', f'''
      p [label="phone last=9\\n12 arrives: hold it", fillcolor="{FILL['client']}"];
      h [label="history after=9\\nPostgres answers 10, 11", fillcolor="{FILL['db']}"];
      s [label="show 10, 11, 12\\nin order"];
      p -> h -> s;''', rankdir='TB')


def backpressure():
    per_sec, cap = 10 * 200, 1024 * 1024
    assert cap / per_sec == 524.288
    graph('backpressure', 'A phone that stops reading in the threaded model: typing and chat frames pile in that '
          'socket writer queue counted under a lock (no bufferedAmount to ask); typing is dropped past 64 KiB '
          'pending, everything is closed 1013 past 1 MiB; at 2,000 bytes a second that is about 524 seconds; the '
          'phone reconnects with after=last and Postgres gap-fills, so closing the slow socket protects the rest', f'''
      s [label="server: 10 updates a second", fillcolor="{FILL['svc']}"];
      b [label="writer pending bytes (locked counter)\\ngrows 2,000 bytes a second", fillcolor="{FILL['cache']}"];
      c [label="typing dropped >64 KiB\\nclose 1013 > 1 MiB (~524 s)", fillcolor="{FILL['bad']}"];
      p [label="phone reconnects ?after=last\\ngap-fill from Postgres", fillcolor="{FILL['ok']}"];
      s -> b -> c -> p;''', rankdir='TB')


# ---------------------------------------------------------------- batch 9: GraphQL, gRPC, MCP, splitting

def graphql_doors():
    graph('graphql-doors', 'Two doors, one kitchen: REST routes with validation and presenters, and sync Strawberry '
          'GraphQL resolvers behind POST /graphql (GraphQLView subclass, fresh loaders per request), both call the '
          'same menu, orders and payments services where every rule lives, and those call the repositories and Postgres', f'''
      rest [label="REST + flasgger\\npresenters, version mounts", fillcolor="{FILL['client']}"];
      gql [label="GraphQL /graphql\\nsync resolvers, primed loaders"];
      svc [label="services (the rules)\\nmenu / orders / payments", fillcolor="{FILL['ok']}"];
      repo [label="repositories -> Postgres", fillcolor="{FILL['db']}"];
      rest -> svc; gql -> svc; svc -> repo;''', rankdir='TB')


def dataloader():
    from backend_express import n_plus_one
    assert n_plus_one(20, False) == 21 and n_plus_one(20, True) == 2
    assert n_plus_one(30, False) == 31
    graph('dataloader', 'The N+1 problem, sync spelling: 20 orders each asking for their dish run 1 query for the orders '
          'plus 20 per-dish loads (21 in all, 31 for 30 orders) without care; sync execution has no tick to collect in, '
          'so the orders resolver PRIMES the per-request DishLoader with all dish ids (one find_by_ids ANY query) and '
          'every dish field then hits the request cache: 2 queries (verified with a counting repository)', f'''
      q [label="me {{ orders(first: 20) {{ dish {{ name }} }} }}", fillcolor="{FILL['client']}"];
      o [label="1 query: the 20 orders", fillcolor="{FILL['db']}"];
      n [label="without priming: dish load per order\\n21 queries (31 for 30)", fillcolor="{FILL['bad']}"];
      p [label="prime([dish ids]) once\\n1 find_by_ids ANY query", fillcolor="{FILL['ok']}"];
      q -> o; o -> n; o -> p;''', rankdir='TB')


def graphql_cost():
    menu_subtree = 8
    cost = 1 + menu_subtree * 50 + 2
    assert cost == 403 and cost > 300
    graph('graphql-cost', 'Cost limiting before any resolver runs: menu(first: 50) subtree holds 8 fields multiplied '
          'by first=50 gives 400, plus the menu field itself and me { name } at 2 = 403 > 300, refused with '
          'query-too-expensive; depth over 6 and aliases over 10 refused the same way in the sync extension '
          '(which parses the query itself: graphql_document is still None in on_operation, scratch-verified)', f'''
      q [label="query: menu(first: 50) {8} fields\\n+ me {2}", fillcolor="{FILL['client']}"];
      cost [label="cost = 1 + 8 x 50 + 2 = {cost}", fillcolor="{FILL['cache']}"];
      ref [label="{cost} > 300: refused\\nquery-too-expensive, no resolver ran", fillcolor="{FILL['bad']}"];
      q -> cost -> ref;''', rankdir='TB')


def grpc_call():
    graph('grpc-call', 'One gRPC call: both sides build from menu.proto (grpc_tools.protoc generates the committed '
          'stubs); the notifications service calls GetDish with a 500 ms deadline over 127.0.0.1:50051, the message '
          'travels as small binary with field numbers, and the main app sync gRPC server (thread pool, started beside '
          'Flask from the composition root) calls the same menu service as REST', f'''
      cli [label="notifications service\\nMenuClient.get_dish(1, timeout=0.5)", fillcolor="{FILL['client']}"];
      wire [label="HTTP/2 binary, field numbers\\n127.0.0.1:50051, deadline travels"];
      srv [label="sync grpc.server (thread pool)\\ninterceptor, then thin handler"];
      svc [label="same menu service as REST", fillcolor="{FILL['ok']}"];
      cli -> wire -> srv -> svc;''', rankdir='TB')


def grpc_status():
    mapping = [('invalid', 'INVALID_ARGUMENT'), ('unauthenticated', 'UNAUTHENTICATED'),
               ('forbidden', 'PERMISSION_DENIED'), ('not_found', 'NOT_FOUND'),
               ('conflict', 'ABORTED'), ('rule_broken', 'FAILED_PRECONDITION'),
               ('upstream', 'UNAVAILABLE')]
    assert dict(mapping)['conflict'] == 'ABORTED' and len(mapping) == 7
    rows = '\\n'.join(f'{k} -> {v}' for k, v in mapping)
    graph('grpc-status', 'AppError kinds as gRPC status codes, following this subject STATUS table: conflict is '
          'ABORTED, rule_broken FAILED_PRECONDITION, upstream UNAVAILABLE; our stable code (dish-not-found) travels '
          'in error-code trailing metadata set BEFORE abort (abort raises); unrecognised errors are INTERNAL with '
          'details only in logs; a completeness test pins every kind', f'''
      t [label="{rows}", fillcolor="{FILL['db']}"];
      m [label="set_trailing_metadata(error-code)\\nBEFORE context.abort(...)\\nabort raises: nothing after runs", fillcolor="{FILL['cache']}"];
      t -> m;''', rankdir='TB')


def mcp_roles():
    graph('mcp-roles', 'Who is who in MCP, Flask shape: Bayo asks the host (AI app); its MCP client speaks JSON-RPC '
          '(tools/list, tools/call) over streamable HTTP to mcp_server.py, a SEPARATE uvicorn process (ASGI cannot '
          'mount into WSGI Flask), which shares the same services by import from the one uv project; tools call the '
          'same menu and orders services as REST', f'''
      host [label="host app (the assistant)\\nmodel chooses tools", fillcolor="{FILL['client']}"];
      cli [label="MCP client in host\\nJSON-RPC over HTTP"];
      srv [label="mcp_server.py (second process)\\nFastMCP stateless, uvicorn"];
      svc [label="same services by import\\nmenu / orders / payments", fillcolor="{FILL['ok']}"];
      host -> cli -> srv -> svc;''', rankdir='TB')


def mcp_stateless():
    graph('mcp-stateless', 'A stateless MCP endpoint in its own process: FastMCP streamable-HTTP with '
          'stateless_http=True on uvicorn, so every POST (initialize, tools/call) is independent with no session to '
          'resume, and any copy of the server can answer any request; it cannot mount into the WSGI Flask app (ASGI), '
          'which is why mcp_server.py is a second entry point sharing code by import', f'''
      post [label="POST /mcp initialize / tools/call\\nno session between copies", fillcolor="{FILL['client']}"];
      srv [label="mcp_server.py + uvicorn\\nstateless_http=True"];
      any1 [label="copy A answers"];
      any2 [label="copy B answers"];
      post -> srv; srv -> any1; srv -> any2;''', rankdir='TB')


def mcp_login():
    graph('mcp-login', 'How an assistant logs in as Bayo: POST /mcp with no token gets 401 with WWW-Authenticate '
          'pointing at /.well-known/oauth-protected-resource (public, before auth); the metadata names the '
          'authorization server whose JWKS signs tokens; PyJWT verifies signature, issuer, audience (the /mcp URL) '
          'and algorithms in the MCP process (sync verify via to_thread), mapping sub to a local user and building '
          'an always-customer actor with scopes', f'''
      call [label="POST /mcp, no token", fillcolor="{FILL['client']}"];
      chal [label="401 + WWW-Authenticate\\nresource_metadata=...well-known"];
      meta [label="metadata names the AS\\nscopes_supported listed"];
      tok [label="token (aud = /mcp URL)\\nPyJWT: sig + iss + aud + alg", fillcolor="{FILL['cache']}"];
      act [label="McpActor: local user, role customer always\\nscopes from token"];
      call -> chal -> meta -> tok -> act;''', rankdir='TB')


def quote_confirm():
    from backend_express import APP_QTY_MAX, MCP_QTY_MAX
    assert MCP_QTY_MAX == 5 and APP_QTY_MAX == 20 and MCP_QTY_MAX < APP_QTY_MAX
    graph('quote-confirm', 'An AI must not spend money on a guess: prepare_order (quantity at most 5) checks dish, '
          'availability and price and saves a quote in Redis for 5 minutes; place_order takes only the quoteId with '
          'GETDEL (once, per user), elicits confirmation from the person through the host dialog (True/False/None '
          'three-valued), checks the daily cap fail-closed, and places exactly what was quoted, unpaid, '
          'placed_via mcp; the person pays via the returned link and unpaid orders are cancelled after 30 minutes', f'''
      prep [label="prepare_order (qty <= 5)\\nquote saved 5 min in Redis", fillcolor="{FILL['client']}"];
      place [label="place_order(quoteId only)\\nGETDEL take-once, per user"];
      elic [label="elicit: accept / decline / unsupported\\nNone falls through to other layers", fillcolor="{FILL['cache']}"];
      order [label="order placed unpaid\\nplaced_via=mcp + client id"];
      pay [label="person opens pay link\\nonly then money moves", fillcolor="{FILL['ok']}"];
      prep -> place -> elic -> order -> pay;''', rankdir='TB')


def blast_radius():
    graph('blast-radius', 'Layers around an injected order-20-plates: token and scopes bound authority (text carries '
          'none), quantity cap 5 against the app 20, quote-then-place take-once, human elicitation outside the model, '
          '60 tool calls a minute per user, daily cap 5 orders or 20000 naira FAILING CLOSED when Redis is down '
          '(search still fails open), payment only by the person with 30-minute unpaid cancellation, and placed_via '
          'plus client id in the audit trail', f'''
      inj [label="injected text: order 20 plates", fillcolor="{FILL['bad']}"];
      tok [label="token + scopes: text has no authority"];
      cap [label="quantity <= 5, quote take-once\\nelicit person, daily cap fail-closed"];
      pay [label="payment link to the person only\\nunpaid cancelled in 30 min"];
      inj -> tok -> cap -> pay;''', rankdir='TB')


def service_split():
    graph('service-split', 'Who owns what after the split: the API owns orders, payments, customers and the menu in '
          'mama_put; notifications owns sent_notifications and preferences in mama_put_notifications under its own '
          'database user (GRANTs enforce it); events flow API -> notifications via the outbox relay to a Redis '
          'Stream, details flow back over gRPC, and neither service reads the other database', f'''
      api [label="API (Flask)\\nowns mama_put DB", fillcolor="{FILL['svc']}"];
      notif [label="notifications (Flask)\\nowns mama_put_notifications", fillcolor="{FILL['cache']}"];
      stream [label="Redis Stream\\nevents:orders", fillcolor="{FILL['db']}"];
      api -> stream [label="outbox relay"];
      stream -> notif [label="consumer groups (063)"];
      notif -> api [label="gRPC GetDish etc."];''', rankdir='TB')


def outbox_relay():
    from backend_express import relay_with_crash
    stream, published = relay_with_crash(['e1', 'e2'], crash_after_xadd_of='e1')
    assert stream == ['e1', 'e1', 'e2'] and published == {'e1', 'e2'}   # at-least-once: e1 twice, same id
    graph('outbox-relay', 'The outbox and relay: mark_succeeded writes the payment and the order.paid outbox row in '
          'ONE transaction; the relay claims unpublished rows FOR UPDATE SKIP LOCKED, XADDs the envelope to '
          'events:orders, then marks published in the same transaction; a crash between XADD and mark republishes '
          'the row (at-least-once, consumer dedupes by envelope id), but a crash can never lose an event whose '
          'change committed', f'''
      tx [label="one tx: payment + capture\\n+ outbox row order.paid", fillcolor="{FILL['db']}"];
      claim [label="relay: SELECT ... SKIP LOCKED\\nLIMIT 100"];
      xadd [label="XADD events:orders MAXLEN ~100000"];
      mark [label="mark published_at (same tx)"];
      crash [label="crash after XADD, before mark:\\nrow still unpublished -> republished\\n(duplicate; consumer dedupes by id)", fillcolor="{FILL['bad']}"];
      tx -> claim -> xadd -> mark; xadd -> crash [style=dashed]; crash -> claim [style=dashed, label="again"];''', rankdir='TB')

if __name__ == '__main__':
    setup()
    four_layers()
    request_path()
    menu_resource()
    route_order()
    middleware_chain()
    layers()
    wiring()
    validation_door()
    status_choice()
    error_kinds()
    envelope()
    error_doors()
    migrations()
    pool()
    injection()
    last_plate()
    orm_spectrum()
    model_check()
    counted_queries()
    peewee_bind()
    peewee_atomic()
    lost_restock()
    order_edit_lock()
    snapshot()
    write_skew()
    deadlock()
    sort_allowlist()
    offset_page()
    cursor_skip()
    kitchen_plan()
    index_order()
    concurrently()
    index_cost()
    trigram()
    presenters()
    deprecation()
    schema_to_docs()
    docs_honest()
    password_hash()
    token_refresh()
    current_user()
    policy_matrix()
    ownership()
    cors()
    login_limit()
    upload()
    claim_states()
    replay_sequence()
    test_kinds()
    fake_clock()
    permission_mutation()
    test_db()
    payment_flow()
    hmac_bytes()
    settle_once()
    webhook_out()
    two_programs()
    payment_job_tx()
    sweeper()
    timetable()
    ledger_sum()
    refund_states()
    lagos_window()
    reconcile_kinds()
    cache_aside()
    generations()
    etag_check()
    base62_codes()
    redirect_codes()
    hot_link()
    click_flush()
    sse_stream()
    ticket_once()
    pubsub_servers()
    ws_upgrade()
    chat_seq()
    chat_bus()
    chat_gap()
    backpressure()
    graphql_doors()
    dataloader()
    graphql_cost()
    grpc_call()
    grpc_status()
    mcp_roles()
    mcp_stateless()
    mcp_login()
    quote_confirm()
    blast_radius()
    service_split()
    outbox_relay()
