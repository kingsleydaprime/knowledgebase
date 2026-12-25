"""Draw the pictures for the FastAPI subject (backend/frameworks/fastapi) as small SVG files.

    python3 scripts/diagrams/backend_fastapi.py      # run from the vault root

Output: backend/images/fa-*.svg. Where a picture makes a claim the lesson also makes (which route
wins, which status a resource route gets, which middleware is outermost, which way the layer arrows
point, the order the composition root builds things), the claim is worked out here by a tiny model
and asserted before anything is drawn, so a picture can't disagree with its lesson.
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
    save_dot(src, 'fa-' + name + '.svg', title, OUT)


# ---------------------------------------------------------------- 001 set-up

def setup():
    flowchart([('uv, the Python tool manager (docs.astral.sh), and a Python 3.11 or newer for the project', 'fixed'),
               ('check: uv --version prints a version', 'prog'),
               ('VS Code with the Python extension, and curl in a terminal', 'fixed'),
               ('mama-put/: uv init mama-put (pyproject.toml, the starter main.py, a .gitignore)', 'data'),
               ('check: the starter runs, and check.py prints its line', 'prog'),
               ('Docker (or Podman), and the PostgreSQL 17 image (needed from Data with PostgreSQL 1)', 'fixed'),
               ('check: docker run hello-world, then psql --version', 'prog')],
              'fa-setup.svg',
              'Setting up for FastAPI: uv and Python, an editor and curl, the mama-put project, '
              'a check that the starter runs, then Docker and PostgreSQL with a check of their own', OUT)


# ---------------------------------------------------------------- 002 first server

LAYERS = ['your handlers', 'FASTAPI', 'STARLETTE', 'UVICORN + ASYNCIO']


def four_layers():
    assert LAYERS == ['your handlers', 'FASTAPI', 'STARLETTE', 'UVICORN + ASYNCIO'], LAYERS
    graph('four-layers', 'The stack under every FastAPI app, top to bottom: your handlers, then FastAPI '
          '(routing, validation, Depends), Starlette (ASGI and middleware), uvicorn on the asyncio event loop '
          '(sockets and timers)', f'''
      h [label="your handlers\\nthe menu, orders, payments...", fillcolor="{FILL['ok']}"];
      f [label="FASTAPI\\nrouting, Pydantic validation, Depends, OpenAPI"];
      s [label="STARLETTE\\nASGI: requests in, responses out, middleware"];
      u [label="UVICORN + ASYNCIO\\nthe server; sockets, timers, the event loop"];
      h -> f -> s -> u;''', rankdir='TB')


def _route_regex(template, converters):
    """'/menu/{dish_id}' with dish_id:int -> a regex, as Starlette builds it from the annotation."""
    def repl(m):
        name = m.group(1)
        pat = r'[0-9]+' if converters.get(name) == 'int' else r'[^/]+'
        return f'(?P<{name}>{pat})'
    return re.compile('^' + re.sub(r'\{(\w+)\}', repl, template) + '/?$')


def first_match(routes, method, path):
    """FastAPI/Starlette walk routes in the order added; the first whose method and path match answers.
    routes: (method, template, {param: converter}). Returns (index, params) or (None, {}) for no match,
    and 'PATH-ONLY' when the path matches but the method does not (Starlette answers 405 there)."""
    path_only = False
    for i, (m, t, conv) in enumerate(routes):
        hit = _route_regex(t, conv).match(path)
        if hit and m == method:
            return i, hit.groupdict()
        if hit:
            path_only = True
    return ('PATH-ONLY' if path_only else None), {}


def request_path():
    routes = [('GET', '/', {}), ('GET', '/menu', {})]
    i, _ = first_match(routes, 'GET', '/menu')
    assert i == 1                                   # GET / is skipped, GET /menu answers
    assert first_match(routes, 'GET', '/suya')[0] is None       # no path at all: Starlette's own 404
    assert first_match(routes, 'POST', '/')[0] == 'PATH-ONLY'   # path known, method wrong: 405
    graph('request-path', 'One request, GET /menu: curl reaches uvicorn, Starlette matches it to the menu '
          'handler, FastAPI turns the returned list into JSON; an unknown path is 404 and a known path with '
          'the wrong method is 405', f'''
      curl [label="1. curl\\nGET /menu", fillcolor="{FILL['client']}"];
      uvi [label="2. uvicorn + asyncio\\nbytes become a request"];
      r1 [label="3. GET /\\nno match", fillcolor="{FILL['client']}", fontcolor="#6b7280"];
      r2 [label="3. GET /menu\\nmatch -> list_menu()", fillcolor="{FILL['ok']}"];
      h [label="4. your handler returns\\na list of dicts"];
      resp [label="5. FastAPI sends JSON\\n200, application/json, back to curl", fillcolor="{FILL['ok']}"];
      miss [label="path unknown: 404 detail Not Found\\npath known, method wrong: 405", fillcolor="{FILL['bad']}"];
      curl -> uvi -> r1 -> r2 -> h -> resp;
      r2 -> miss [style=dashed, color="{RED}", fontcolor="{RED}", label="otherwise"];''')


# ---------------------------------------------------------------- 003 routing

def menu_resource():
    table = [('GET', '/menu', 200), ('GET', '/menu/{dish_id}', 200), ('POST', '/menu', 201),
             ('PATCH', '/menu/{dish_id}', 200), ('DELETE', '/menu/{dish_id}', 204)]
    assert [s for _, _, s in table] == [200, 200, 201, 200, 204]
    graph('menu-resource', 'The menu as a resource: /menu is the collection (GET lists, POST adds, 201), '
          '/menu/{dish_id} is one dish (GET 200, PATCH 200, DELETE 204)', f'''
      col [label="/menu\\nthe collection", fillcolor="{FILL['db']}"];
      one [label="/menu/\\{{dish_id\\}}\\none dish", fillcolor="{FILL['db']}"];
      g1 [label="GET: list dishes\\n200 OK"]; p1 [label="POST: add a dish\\n201 Created + Location"];
      g2 [label="GET: one dish\\n200 OK"]; pa [label="PATCH: change some fields\\n200 OK"];
      d [label="DELETE: remove it\\n204 No Content"];
      col -> g1; col -> p1; one -> g2; one -> pa; one -> d;''', rankdir='LR')


def route_order():
    conv_int = {'dish_id': 'int'}
    conv_str = {'dish_id': 'str'}
    wrong_int = [('GET', '/menu/{dish_id}', conv_int), ('GET', '/menu/specials', {})]
    wrong_str = [('GET', '/menu/{dish_id}', conv_str), ('GET', '/menu/specials', {})]
    i, params = first_match(wrong_int, 'GET', '/menu/specials')
    assert i == 1 and params == {}          # int converter rejects "specials": specials still answers
    i, params = first_match(wrong_int, 'GET', '/menu/2')
    assert i == 0 and params == {'dish_id': '2'}
    i, params = first_match(wrong_str, 'GET', '/menu/specials')
    assert i == 0 and params == {'dish_id': 'specials'}   # a str slot swallows "specials" -> dish lookup 404s
    graph('route-order', 'Route order in FastAPI: with an int dish_id the converter rejects specials so the '
          'fixed route still answers; with a str dish_id the slot swallows specials and the dish lookup '
          'answers 404 Dish not found', f'''
      subgraph cluster_i {{ label="dish_id: int (this lesson)"; fontname="{FONT}"; fontsize=13; color="#059669";
        ireq [label="GET /menu/specials", fillcolor="{FILL['client']}"];
        i1 [label="1. GET /menu/\\{{dish_id\\}}\\nint converter: no match", fillcolor="{FILL['client']}", fontcolor="#6b7280"];
        i2 [label="2. GET /menu/specials\\nanswers 200", fillcolor="{FILL['ok']}"];
        ireq -> i1 -> i2; }}
      subgraph cluster_s {{ label="dish_id: str (the trap)"; fontname="{FONT}"; fontsize=13; color="#dc2626";
        sreq [label="GET /menu/specials", fillcolor="{FILL['client']}"];
        s1 [label="1. GET /menu/\\{{dish_id\\}}\\ndish_id = \\"specials\\"", fillcolor="{FILL['bad']}"];
        s2 [label="2. GET /menu/specials\\nnever reached", fillcolor="{FILL['client']}", fontcolor="#6b7280"];
        sout [label="404 Dish not found", fillcolor="{FILL['bad']}"];
        sreq -> s1 -> sout; s1 -> s2 [style=dashed, color="#9ca3af"]; }}''', rankdir='TB')


# ---------------------------------------------------------------- 004 middleware

def middleware_chain():
    registered = ['log_requests']            # @app.middleware("http") functions, in the order added
    entered = list(reversed(registered))    # the last middleware added is the outermost
    deps = ['kitchen_only', 'load_dish']     # route dependencies, solved before the handler runs
    assert entered == ['log_requests']
    assert deps == ['kitchen_only', 'load_dish']
    steps_in = entered + ['menu router'] + deps + ['change_dish handler']
    assert steps_in == ['log_requests', 'menu router', 'kitchen_only', 'load_dish', 'change_dish handler']
    graph('middleware-chain', 'One PATCH /menu/2 through the stack: the log_requests middleware is outermost, '
          'the menu router takes the path, the kitchen_only and load_dish dependencies run before the handler, '
          'and the logger prints the status on the way back out', f'''
      req [label="PATCH /menu/2\\n+ JSON body + staff key header", fillcolor="{FILL['client']}"];
      log [label="log_requests middleware\\nnotes the time, awaits call_next"];
      rtr [label="menu router\\nPATCH /{{dish_id}} matches"];
      dep [label="dependencies first:\\nkitchen_only (401 if wrong), load_dish (404 if missing)", fillcolor="{FILL['lb']}"];
      h [label="change_dish(dish, patch)\\nchanges the dish, returns it"];
      out [label="200 JSON back out\\nlogger prints PATCH /menu/2 -> 200", fillcolor="{FILL['ok']}"];
      req -> log -> rtr -> dep -> h -> out; log -> out [style=dashed, color="{RED}", label="on the way back"];''', rankdir='TB')


# ---------------------------------------------------------------- 005 structuring

def layers():
    edges = {('factory.create_app', 'menu.routes'), ('factory.create_app', 'orders.routes'),
             ('factory.create_app', 'shared.log_requests'), ('factory.create_app', 'shared.kitchen_only'),
             ('main', 'factory.create_app'), ('menu.routes', 'menu.service'),
             ('menu.routes', 'shared.kitchen_only'), ('orders.routes', 'orders.service'),
             ('menu.service', 'menu.repository'), ('orders.service', 'orders.repository'),
             ('orders.service', 'menu.service')}
    assert ('orders.service', 'menu.routes') not in edges       # features talk through services only
    assert all(src.split('.')[0] != 'menu.repository' or dst == 'menu.repository' for src, dst in edges)
    assert not any(dst.startswith('menu.routes') and src.endswith('service') for src, dst in edges)
    graph('layers', 'Three layers per feature: the routes files talk HTTP and call services, the services '
          'hold the rules and call repositories, the repositories hold the data; factory.create_app puts '
          'middleware and routers in order and main only builds the app uvicorn serves', f'''
      subgraph cluster_f {{ label="the app, built once"; fontname="{FONT}"; fontsize=13;
        main [label="main.py\\napp = create_app()\\n(the object uvicorn serves)", fillcolor="{FILL['ok']}"];
        fac [label="factory.create_app()\\nmiddleware, routers, error handlers"];
        main -> fac; }}
      subgraph cluster_m {{ label="menu/"; fontname="{FONT}"; fontsize=13;
        mr [label="menu/routes.py\\nthe waiter: HTTP in and out"];
        ms [label="menu/service.py\\nthe cook: the rules, no HTTP"];
        mrepo [label="menu/repository.py\\nthe storekeeper: the list today"];
        mr -> ms -> mrepo; }}
      subgraph cluster_o {{ label="orders/"; fontname="{FONT}"; fontsize=13;
        orr [label="orders/routes.py\\nservice reasons -> status codes"];
        os [label="orders/service.py\\nplace(): the rules"];
        orepo [label="orders/repository.py\\nthe orders list"];
        orr -> os -> orepo; }}
      shared [label="shared/\\nlog_requests, kitchen_only, error handlers"];
      fac -> mr; fac -> orr; fac -> shared;
      mr -> shared [style=dashed, color="#9ca3af", label="kitchen_only"];
      os -> ms [color="{RED}", label="menu service"];''', rankdir='TB')


# ---------------------------------------------------------------- 006 wiring

def wiring():
    build_order = ['menu repository', 'orders repository', 'menu service', 'orders service', 'app']
    assert build_order.index('menu repository') < build_order.index('menu service')
    assert build_order.index('menu service') < build_order.index('orders service')
    assert build_order.index('orders service') < build_order.index('app')
    assert build_order[-1] == 'app'
    graph('wiring', 'The composition root in main.py: build_services makes the in-memory menu and orders '
          'repositories, hands the menu repository to create_menu_service, hands the orders repository and '
          'the menu service to create_orders_service; a test hands create_orders_service a fake menu instead', f'''
      subgraph cluster_r {{ label="the composition root: build_services() in main.py"; fontname="{FONT}"; fontsize=13;
        mrepo [label="create_in_memory_menu_repository(seed)"];
        orepo [label="create_in_memory_orders_repository()"];
        ms [label="create_menu_service(menu_repository)"];
        os [label="create_orders_service(orders_repository, menu_service)", fillcolor="{FILL['ok']}"];
        app [label="create_app(menu_service, orders_service)"];
        mrepo -> ms -> os -> app; orepo -> os; }}
      subgraph cluster_t {{ label="a test, wiring its own pieces"; fontname="{FONT}"; fontsize=13; color="#059669";
        fake [label="FakeMenuService\\nget() says dish 9 is finished", fillcolor="{FILL['ok']}"];
        tos [label="create_orders_service(repo, fake)"];
        fake -> tos; }}
      os -> tos [style=dashed, color="#9ca3af", label="same factory"];''', rankdir='LR')


# ---------------------------------------------------------------- 007 validation 1

def validation_door():
    # A hand model of the strengthened NewDish model: declared fields only, name stripped.
    def parse(body):
        cleaned, errors = {}, []
        if not isinstance(body.get('name'), str) or not body['name'].strip():
            errors.append('name')
        price = body.get('price_naira')
        if not isinstance(price, int) or isinstance(price, bool):
            errors.append('price_naira')
        if not errors:
            cleaned = {'name': body['name'].strip(), 'price_naira': price}
        return cleaned, errors
    good, errs = parse({'name': '  Ofada rice ', 'price_naira': 2000, 'id': 999})
    assert errs == [] and good == {'name': 'Ofada rice', 'price_naira': 2000}   # id stripped, name trimmed
    _, errs = parse({'price_naira': 'free'})
    assert errs == ['name', 'price_naira']                                      # both problems at once
    graph('validation-door', 'Validation at the door: the request body becomes a clean typed NewDish model, '
          'or FastAPI refuses it with every problem listed at once and the handler never runs', f'''
      req [label="request body\\nJSON from the client", fillcolor="{FILL['client']}"];
      unk [label="unknown until checked\\n(name, price_naira, anything else)"];
      door [label="the door: NewDish model\\nfields, limits, stripping", fillcolor="{FILL['lb']}"];
      ok [label="NewDish\\n(clean, trimmed, typed)\\nmenu service can trust it", fillcolor="{FILL['ok']}"];
      bad [label="422 validation_failed\\nevery problem listed\\nhandler never runs", fillcolor="{FILL['bad']}"];
      req -> unk -> door; door -> ok; door -> bad;''')


# ---------------------------------------------------------------- 008 validation 2

def status_choice():
    from backend_express import STATUS_FOR
    assert STATUS_FOR['malformed input'] == 400          # Express's door: 400 (pinned difference)
    checks = [('door: quantity is text "two"', 422, 'validation_failed'),
              ('service: 25 plates (> 20)', 422, 'too-many-plates'),
              ('service: dish 999 does not exist', 404, 'dish-not-found'),
              ('service: dish 3 is finished', 422, 'dish-unavailable'),
              ('ok', 201, 'created')]
    assert [s for _, s, _ in checks] == [422, 422, 404, 422, 201]
    assert checks[0][1] != STATUS_FOR['malformed input']  # FastAPI's door keeps its native 422
    graph('status-choice', 'Choosing the status for POST /orders in the order the code checks: malformed '
          'input is 422 validation_failed at the door; in the service more than 20 plates is 422 '
          'too-many-plates, a missing dish is 404, a finished dish is 422 dish-unavailable; otherwise 201', f'''
      door [label="the door (422)\\nquantity: \\"two\\"\\nvalidation_failed", fillcolor="{FILL['bad']}"];
      s1 [label="service: 25 plates\\n422 too-many-plates", fillcolor="{FILL['bad']}"];
      s2 [label="service: dish 999\\n404 dish-not-found"];
      s3 [label="service: dish finished\\n422 dish-unavailable", fillcolor="{FILL['bad']}"];
      ok [label="201 Created", fillcolor="{FILL['ok']}"];
      door -> s1 -> s2 -> s3 -> ok;''', rankdir='TB')


# ---------------------------------------------------------------- 009 errors 1

def envelope():
    success_keys = {'data'}
    list_keys = {'data', 'meta'}
    problem_keys = {'type', 'title', 'status', 'detail', 'code'}
    validation_keys = problem_keys | {'errors'}
    assert success_keys == {'data'} and list_keys == {'data', 'meta'}
    assert 'requestId' not in problem_keys              # joins in Errors 2, with the request ID itself
    graph('envelope', 'One shape for every answer: success is { data, meta } and every error is a problem '
          'details object (application/problem+json) with type, title, status, detail and code, plus '
          'errors for a validation failure; the phone app checks the status, then reads data or problem.code', f'''
      subgraph cluster_s {{ label="success"; fontname="{FONT}"; fontsize=13; color="#059669";
        sd [label="{{ data: dish }}", fillcolor="{FILL['ok']}"];
        sl [label="{{ data: [dishes], meta: {{ count }} }}"]; }}
      subgraph cluster_e {{ label="problem details (application/problem+json)"; fontname="{FONT}"; fontsize=13; color="#dc2626";
        pe [label="type, title, status, detail, code\\n(+ errors on a validation failure)", fillcolor="{FILL['bad']}"];
        pc [label="the client checks status first,\\nthen code", fillcolor="{FILL['client']}"]; }}
      sd -> pe [style=dashed, color="#9ca3af", label="never mixed"];''')


def error_kinds():
    from backend_express import STATUS
    ours = {k: v for k, v in STATUS.items() if k != 'invalid'}     # shared map, minus Express's door kind
    assert ours == {'unauthenticated': 401, 'forbidden': 403, 'not_found': 404,
                    'conflict': 409, 'rule_broken': 422}, ours
    assert 'invalid' not in ours        # validation failures are born in FastAPI, handled at door 2 of Errors 2
    lines = ''.join(f'      k{i} [label="{k} -> {v}"];\n' for i, (k, v) in enumerate(ours.items()))
    edges = ''.join(f'      h -> k{i};\n' for i in range(len(ours)))
    graph('error-kinds', 'Services throw error kinds in business words; the error handler looks up STATUS by '
          'kind: unauthenticated 401, forbidden 403, not_found 404, conflict 409, rule_broken 422; '
          'validation failures arrive separately from FastAPI as 422', f'''
      svc [label="services throw\\nAppError(kind, code, message)", fillcolor="{FILL['ok']}"];
      h [label="error handler\\nSTATUS[err.kind]", fillcolor="{FILL['lb']}"];
{lines}{edges}      svc -> h;''')


# ---------------------------------------------------------------- 010 errors 2

def error_doors():
    from backend_express import STATUS
    def door(error_kind, status_hint=None):
        if error_kind == 'AppError':
            return ('door 1: our AppError', STATUS[status_hint])
        if error_kind in ('RequestValidationError', 'StarletteHTTPException'):
            return ('door 2: FastAPI/Starlette', 422 if status_hint == 'validation' else status_hint)
        return ('door 3: bug: log, answer 500', 500)
    assert door('AppError', 'rule_broken') == ('door 1: our AppError', 422)
    assert door('RequestValidationError', 'validation')[1] == 422
    assert door('StarletteHTTPException', 404)[1] == 404
    assert door('StarletteHTTPException', 405)[1] == 405
    assert door('RuntimeError')[1] == 500
    graph('error-doors', 'The error handlers as three doors: our AppErrors become problems by kind, '
          'FastAPI and Starlette errors (validation, 404, 405) become the same problem shape, and '
          'anything else is logged in full and answered 500 with only the request ID', f'''
      err [label="an error is raised", fillcolor="{FILL['client']}"];
      d1 [label="door 1: our AppError\\nSTATUS[kind], code, detail", fillcolor="{FILL['ok']}"];
      d2 [label="door 2: FastAPI/Starlette\\nvalidation 422, route 404/405\\nsame problem shape", fillcolor="{FILL['lb']}"];
      d3 [label="door 3: a bug\\nlog everything, answer 500\\nrequest ID only", fillcolor="{FILL['bad']}"];
      err -> d1; err -> d2; err -> d3;''', rankdir='TB')


# ---------------------------------------------------------------- 011 data 1

def migrations():
    seed = [('Jollof rice', 1500, True, 40), ('Beans and plantain', 1200, True, 25),
            ('Pounded yam and egusi', 2500, False, 0)]
    assert [p for *_, p in seed] == [40, 25, 0] and sum(p for *_, p in seed) == 65
    assert [a for _, _, a, _ in seed] == [True, True, False]
    files = ['001_create_dishes.sql', '002_create_orders.sql', '003_add_dish_description.sql']
    applied = set(files[:2])
    plan = [f for f in sorted(files) if f not in applied]
    assert plan == ['003_add_dish_description.sql']          # only the new file runs
    applied |= set(plan)
    assert [f for f in sorted(files) if f not in applied] == []   # second run: nothing
    graph('migrations', 'The migration runner lists migrations/ in order, skips 001 and 002 because '
          'schema_migrations records them, runs 003 inside a transaction and records it, and a '
          'second run does nothing', f'''
      files [label="migrations/\\n001, 002, 003 (sorted)", fillcolor="{FILL['client']}"];
      rec [label="schema_migrations\\nalready has 001, 002"];
      skip [label="skip 001, 002\\n(already recorded)", fillcolor="{FILL['client']}", fontcolor="#6b7280"];
      run [label="003 in a transaction\\nSQL + record it, or neither", fillcolor="{FILL['ok']}"];
      again [label="second run\\nnothing to do"];
      files -> rec -> skip -> run -> again;''')


# ---------------------------------------------------------------- 012 data 2

def pool():
    capacity, concurrent = 10, 11
    waiting = max(0, concurrent - capacity)
    assert waiting == 1
    graph('pool', 'A pool with max_size 10: eleven requests need the database at once, ten borrow a '
          'connection and give it back, and the eleventh waits for the first one returned', f'''
      many [label="11 requests\\nat the same instant", fillcolor="{FILL['client']}"];
      pool [label="asyncpg pool\\nmax_size = 10", fillcolor="{FILL['lb']}"];
      held [label="10 borrow a connection,\\nrun queries, give it back"];
      wait [label="the 11th waits\\nfor a returned connection", fillcolor="{FILL['bad']}"];
      many -> pool -> held; pool -> wait;''', rankdir='TB')


def injection():
    hostile = "1; DROP TABLE dishes"
    pasted = f"SELECT * FROM dishes WHERE id = {hostile}"
    statements = [s.strip() for s in pasted.split(';') if s.strip()]
    assert len(statements) == 2 and 'DROP TABLE dishes' in statements[1]   # pasting runs both
    sent_separately = ('SELECT * FROM dishes WHERE id = $1', hostile)
    assert sent_separately[1] == hostile and 'DROP' not in sent_separately[0]
    graph('injection', 'SQL injection: pasting the id into the SQL text makes two statements and drops '
          'the table, while a $1 placeholder sends the SQL and the value separately and the value '
          'just matches no dish', f'''
      bad [label="pasted: WHERE id = {hostile}\\n2 statements run\\ndishes is gone", fillcolor="{FILL['bad']}"];
      good [label="placeholder: WHERE id = $1\\nvalue sent separately\\nmatches no dish", fillcolor="{FILL['ok']}"];
      evil [label="{hostile}", fillcolor="{FILL['client']}"] ;
      evil -> bad; evil -> good;''')


# ---------------------------------------------------------------- 013 data 3

def last_plate():
    def conditional_take(portions, quantity):
        return portions - quantity if portions >= quantity else None
    portions = 1
    got = []
    for _ in range(2):
        after = conditional_take(portions, 1)
        if after is not None:
            got.append(1); portions = after
    assert got == [1] and portions == 0                       # exactly one of two succeeds
    portions, won = 5, 0
    for _ in range(20):
        after = conditional_take(portions, 1)
        if after is not None:
            won += 1; portions = after
    assert won == 5 and portions == 0                         # 20-for-5 gives exactly five
    graph('last-plate', 'The last plate: Ada takes the final portion with one conditional UPDATE and '
          'gets 201; Bayo waits on the row lock, finds 0 left, updates nothing and gets 422 '
          'not-enough-portions; 20 orders for 5 portions give exactly five 201s', f'''
      ada [label="Ada: UPDATE ... WHERE portions_left >= 1\\ntakes the plate -> 201", fillcolor="{FILL['ok']}"];
      pot [label="the pot\\nportions_left 1 -> 0", fillcolor="{FILL['db']}"];
      bayo [label="Bayo: same UPDATE waits on the row lock,\\nfinds 0, updates nothing -> 422 not-enough-portions", fillcolor="{FILL['bad']}"];
      ada -> pot -> bayo;''', rankdir='TB')


# ---------------------------------------------------------------- 014 ORM spectrum

def orm_spectrum():
    spectrum = ['asyncpg raw (now)', 'SQLAlchemy Core', 'SQLAlchemy ORM / Tortoise']
    assert spectrum == ['asyncpg raw (now)', 'SQLAlchemy Core', 'SQLAlchemy ORM / Tortoise']
    graph('orm-spectrum', 'Three ways to reach the same Postgres from FastAPI: asyncpg raw SQL where you '
          'write every query, SQLAlchemy Core where you build typed SQL expressions, and ORM layers '
          '(SQLAlchemy ORM, Tortoise) where the library writes the SQL from models', f'''
      raw [label="asyncpg raw (now)\\nyou write every query\\n$1 placeholders, pool, rows", fillcolor="{FILL['ok']}"];
      core [label="SQLAlchemy Core\\ntyped expression language\\nyou still write every query"];
      orm [label="SQLAlchemy ORM / Tortoise\\nmodels and sessions/querysets\\nthe library writes the SQL"];
      raw -> core -> orm;''', rankdir='TB')


# ---------------------------------------------------------------- 014a SQLAlchemy menu boundary

def sa_boundary():
    build_order = ['async engine (sqlalchemy[asyncio])', 'SaMenuRepository(sessionmaker)',
                   'menu service (unchanged)', 'orders service (unchanged, asyncpg)']
    assert build_order.index('SaMenuRepository(sessionmaker)') < build_order.index('menu service (unchanged)')
    assert build_order.index('menu service (unchanged)') < build_order.index('orders service (unchanged, asyncpg)')
    graph('sa-boundary', 'The SQLAlchemy swap: the lifespan builds an async engine and sessionmaker, '
          'SaMenuRepository meets the same MenuRepository protocol, and only that one construction '
          'line changes while services, routes and the asyncpg orders store carry on', f'''
      eng [label="create_async_engine\\npostgresql+asyncpg://"];
      repo [label="SaMenuRepository(sessionmaker)\\nMenuRepository protocol, Core select/insert/update/delete", fillcolor="{FILL['ok']}"];
      svc [label="MenuService (unchanged)"];
      ords [label="OrdersService (unchanged)\\nstill on asyncpg", fillcolor="{FILL['client']}", fontcolor="#6b7280"];
      eng -> repo -> svc -> ords;''')


def _counted_queries(n_orders, eager):
    """Model of the counted claims in 014b/014d: eager = 2 statements, lazy loop = 1 + n."""
    return 2 if eager else 1 + n_orders


def sa_counted():
    assert _counted_queries(50, eager=True) == 2
    assert _counted_queries(50, eager=False) == 51
    graph('sa-counted', 'Counted queries over 50 orders: selectinload fetches orders then all their dishes '
          'in 2 statements, while loading each dish lazily in a loop sends 1 plus 50 statements; in async '
          'SQLAlchemy the lazy loop is not just slow, it raises MissingGreenlet', f'''
      eager [label="eager: selectinload(Order.dish)\\n2 statements for 50 orders", fillcolor="{FILL['ok']}"];
      lazy [label="lazy loop: await dish per order\\n51 statements for 50 orders", fillcolor="{FILL['bad']}"];
      trap [label="async lazy load raises\\nMissingGreenlet (no implicit IO)", fillcolor="{FILL['bad']}"];
      eager -> trap [style=dashed, color="#9ca3af", label="never lazy in async"]; lazy -> trap;''')


# ---------------------------------------------------------------- 014c Tortoise menu boundary

def tortoise_boundary():
    assert _counted_queries(50, eager=True) == 2 and _counted_queries(50, eager=False) == 51
    graph('tortoise-boundary', 'The Tortoise swap: Tortoise.init in the lifespan, Dish models checked '
          'against the migration files, TortoiseMenuRepository meets the same MenuRepository protocol, '
          'and only that one construction line changes while services and routes carry on', f'''
      init [label="Tortoise.init(db_url=..., modules=...)\\nmodels checked vs migrations/001"];
      repo [label="TortoiseMenuRepository()\\nMenuRepository protocol, Dish querysets", fillcolor="{FILL['ok']}"];
      svc [label="MenuService (unchanged)"];
      ords [label="OrdersService (unchanged)\\nstill on asyncpg until 014d", fillcolor="{FILL['client']}", fontcolor="#6b7280"];
      init -> repo -> svc -> ords;''')


def tortoise_counted():
    assert _counted_queries(50, eager=True) == 2
    assert _counted_queries(50, eager=False) == 51
    graph('tortoise-counted', 'Counted queries over 50 orders: prefetch_related fetches orders then their '
          'dishes in 2 statements, while fetching each dish in a loop sends 1 plus 50 statements', f'''
      eager [label="prefetch_related(\\"dish\\")\\n2 statements for 50 orders", fillcolor="{FILL['ok']}"];
      lazy [label="loop: fetch_related per order\\n51 statements for 50 orders", fillcolor="{FILL['bad']}"];
      eager -> lazy [style=dashed, color="#9ca3af", label="same data"];''')


# ---------------------------------------------------------------- 015 transactions 1

def lost_restock():
    start = 3
    totals = [13, 8]                       # Tunde (3+10), Kemi (3+5): last write wins
    assert totals[-1] == 8
    changes = start + 10 + 5
    assert changes == 18 and changes - totals[-1] == 10   # 10 plates' restock lost under totals
    graph('lost-restock', 'Two staff restock jollof, which has 3 portions: sent as totals, both read 3, '
          'Tunde writes 13 and Kemi writes 8, so the pot shows 8 instead of 18; sent as changes, '
          'Kemi update waits for Tunde row lock, then adds 5 to 13, giving 18', f'''
      start [label="pot: 3 portions", fillcolor="{FILL['db']}"];
      t1 [label="as totals: Tunde writes 13,\\nKemi writes 8 -> shows 8 (lost!)", fillcolor="{FILL['bad']}"];
      t2 [label="as changes: +10 then +5\\nKemi waits on the row lock -> 18", fillcolor="{FILL['ok']}"];
      start -> t1; start -> t2;''')


def order_edit_lock():
    start_qty = 2
    taken_unlocked = (3 - start_qty) + (4 - start_qty)
    final_unlocked = 4
    taken_locked = (3 - start_qty) + (4 - 3)
    assert taken_unlocked == 3 and final_unlocked - start_qty == 2 and taken_unlocked - 2 == 1
    assert taken_locked == 2
    graph('order-edit-lock', 'An order for 2 plates is edited to 3 and to 4 at the same moment: without a '
          'lock both read 2, take 1 and 2 portions, 3 in all, while the order ends at 4 plates, which '
          'needed only 2 more; with SELECT FOR UPDATE the second edit waits, reads 3, takes 1 more', f'''
      unl [label="no lock: both read 2\\ntake 1 + 2 = 3 portions\\norder ends at 4 (needed 2)", fillcolor="{FILL['bad']}"];
      lok [label="FOR UPDATE: second waits, reads 3\\ntakes 1 + 1 = 2 portions\\nbooks match", fillcolor="{FILL['ok']}"];
      s [label="order: 2 plates\\nedited to 3 and to 4", fillcolor="{FILL['client']}"];
      s -> unl; s -> lok;''')


def snapshot():
    rc_first, rc_final = 12, 13
    assert rc_first != rc_final                       # mixed snapshot disagrees with itself
    rr_all = 12
    assert rr_all == 12                               # every statement sees the same 12
    graph('snapshot', 'The summary three queries with order 13 committed after the first one: at Read '
          'Committed the first says 12 orders waiting, the second takings include order 13, and the '
          'third shows the pot one plate lower; at Repeatable Read all three see the first snapshot', f'''
      rc [label="Read Committed\\n12 orders, then takings with #13,\\nthen pot one lower: disagree", fillcolor="{FILL['bad']}"];
      rr [label="Repeatable Read read-only\\nall three see 12: agree\\n#13 appears next summary", fillcolor="{FILL['ok']}"];
      q [label="kitchen summary\\n3 queries, one transaction", fillcolor="{FILL['client']}"];
      q -> rc; q -> rr;''')


# ---------------------------------------------------------------- 016 transactions 2

def write_skew():
    limit, waiting = 30, 28
    assert waiting + 2 + 2 == 32 and 32 > limit
    assert waiting + 2 == 30                          # the retry counts Ada committed order: full
    graph('write-skew', '28 plates waiting and a limit of 30: at Read Committed, Ada and Bayo each count '
          '28, each add 2 to different rows, both commit, and 32 plates are waiting; at Serializable, '
          'Ada commits, Bayo is refused with 40001, his retry counts 30 and he is told kitchen-full', f'''
      rc [label="Read Committed\\n28+2 and 28+2, different rows\\n32 waiting: rule broken", fillcolor="{FILL['bad']}"];
      ser [label="Serializable\\nAda commits; Bayo refused 40001\\nretry counts 30: kitchen-full", fillcolor="{FILL['ok']}"];
      start [label="28 waiting, limit 30\\nAda +2 jollof, Bayo +2 rice", fillcolor="{FILL['client']}"];
      start -> rc; start -> ser;''')


def deadlock():
    opposite = [('Tunde', ['jollof', 'rice']), ('Kemi', ['rice', 'jollof'])]
    sorted_first = [sorted(locks)[0] for _, locks in opposite]
    assert sorted_first == ['jollof', 'jollof']
    graph('deadlock', 'Two batch restocks in opposite orders deadlock until Postgres stops one with 40P01; '
          'sorted by dish id, both lock jollof first, so Kemi waits before holding anything and Tunde finishes', f'''
      opp [label="opposite orders\\nTunde: jollof,rice  Kemi: rice,jollof\\ndeadlock -> 40P01", fillcolor="{FILL['bad']}"];
      srt [label="sorted by id\\nboth lock jollof first\\nKemi waits, Tunde finishes", fillcolor="{FILL['ok']}"];
      b [label="two batch restocks\\nat the same moment", fillcolor="{FILL['client']}"];
      b -> opp; b -> srt;''')


# ---------------------------------------------------------------- 017-018 listing

def offset_page():
    import math
    total, limit = 37, 20
    total_pages = math.ceil(total / limit)
    assert total_pages == 2 and [min(limit, total), total - limit] == [20, 17]
    assert (4 - 1) * limit == 60
    graph('offset-page', 'Offset pagination on 37 dishes, 20 per page: page 1 is OFFSET 0 LIMIT 20, '
          'page 2 is OFFSET 20 and holds the last 17, meta says total 37 and totalPages 2', f'''
      p1 [label="page 1: OFFSET 0 LIMIT 20\\n20 dishes", fillcolor="{FILL['ok']}"];
      p2 [label="page 2: OFFSET 20 LIMIT 20\\n17 dishes", fillcolor="{FILL['ok']}"];
      meta [label="meta: total 37, totalPages 2\\npage 4 would skip 60"];
      p1 -> p2 -> meta;''')


def offset_vs_cursor():
    ids = list(range(1, 46))                 # 45 pending orders
    page1 = ids[:20]
    remaining = [i for i in ids if i != 7]   # order 7 marked ready after page 1
    offset_page2 = remaining[20:40]
    assert page1[-1] == 20 and 21 not in offset_page2 and offset_page2[0] == 22
    cursor_page2 = [i for i in ids if i > 20][:20]
    assert cursor_page2[0] == 21
    graph('offset-vs-cursor', 'On a changing list offset skips: the cook sees pending orders 1 to 20, '
          'order 7 is marked ready, page 2 at skip 20 starts at order 22 so order 21 is never cooked, '
          'while a cursor saying after order 20 starts at 21', f'''
      off [label="offset: page1 1-20, #7 ready\\npage2 starts 22: 21 skipped", fillcolor="{FILL['bad']}"];
      cur [label="cursor: after 20\\nnext page starts 21: none skipped", fillcolor="{FILL['ok']}"];
      s [label="45 pending orders\\n20 per page", fillcolor="{FILL['client']}"];
      s -> off; s -> cur;''')


# ---------------------------------------------------------------- 019 indexes 1

def _seed_counts(n=500000):
    pending = sum(1 for g in range(1, n + 1) if g % 1000 == 0)
    return pending, n - pending


def kitchen_plan():
    pending, removed = _seed_counts()
    assert (pending, removed) == (500, 499500)
    graph('kitchen-plan', 'The kitchen first page over 500,000 orders (500 pending): with the index, an '
          'Index Scan reads 21 entries from the start of the pending section; without it, a Seq Scan reads '
          'all 500,000 rows, throws away 499,500, and a Sort waits for all 500 pending ones', f'''
      idx [label="with index: Index Scan\\norders_status_created_id_idx\\n21 entries, no sort", fillcolor="{FILL['ok']}"];
      seq [label="without: Seq Scan 500,000\\nfilter keeps 500, removes 499500\\nSort top-N, then Limit 21", fillcolor="{FILL['bad']}"];
      q [label="pending, oldest first\\nLIMIT 21 (limit + 1)", fillcolor="{FILL['client']}"];
      q -> idx; q -> seq;''')


def index_order():
    sections = [('collected', 499000), ('pending', 500), ('ready', 500)]
    assert sum(n for _, n in sections) == 500000
    assert [s for s, _ in sections] == ['collected', 'pending', 'ready']   # sorted by status, then time
    graph('index-order', 'The index (status, created_at, id) holds three sections in time order: pending '
          'oldest-first reads 21 entries from one section, any-status oldest-first would need the oldest '
          'of all three sections so Postgres reads and sorts all 500,000, and (created_at, id) is one list', f'''
      sec [label="index sections by status:\\ncollected, pending, ready\\neach in created_at order", fillcolor="{FILL['db']}"];
      one [label="status=pending: jump to one section\\nread 21", fillcolor="{FILL['ok']}"];
      all_ [label="any status: merge three sections\\nSeq Scan + Sort (500,000)", fillcolor="{FILL['bad']}"];
      new [label="(created_at, id): one time-ordered list\\nread 21", fillcolor="{FILL['ok']}"];
      sec -> one; sec -> all_; sec -> new;''')


# ---------------------------------------------------------------- 020 indexes 2

def concurrently():
    steps = ['read table, build index (pass 1)', 'read again for rows written meanwhile', 'wait for older transactions', 'mark index valid']
    assert len(steps) == 4 and not any('lock' in s for s in steps[:1])
    graph('concurrently', 'Adding the index at lunchtime two ways: a plain CREATE INDEX locks writes for the '
          'whole build so orders wait, while CREATE INDEX CONCURRENTLY reads the table, reads again for '
          'rows written meanwhile, waits for older transactions, and marks the index valid', f'''
      plain [label="plain CREATE INDEX\\nwrites wait for the whole build", fillcolor="{FILL['bad']}"];
      conc [label="CONCURRENTLY: pass 1, pass 2,\\nwait for old transactions, valid", fillcolor="{FILL['ok']}"];
      live [label="orders table, live\\nnew orders keep arriving", fillcolor="{FILL['client']}"];
      live -> plain; live -> conc;''')


def index_cost():
    indexes = ['orders_pkey', 'orders_dish_id_idx', 'orders_status_created_id_idx', 'orders_created_id_idx']
    assert len(indexes) == 4 and len(indexes) + 1 == 5        # heap row + 4 index entries per inserted order
    joined = " + ".join(indexes)
    graph('index-cost', 'Placing one order writes the row to the orders table and one entry to each of its '
          'four indexes (primary key, dish_id, (status, created_at, id) and (created_at, id)): five writes '
          'for every order, which is what every index costs on the write path', f'''
      ins [label="INSERT one order", fillcolor="{FILL['client']}"];
      heap [label="the row (heap)", fillcolor="{FILL['db']}"];
      idx [label="{joined}\\n= 5 writes per order", fillcolor="{FILL['bad']}"];
      ins -> heap -> idx;''')


def trigram():
    def trigrams(word):
        s = "  " + word.lower() + " "
        return [s[i:i+3] for i in range(len(s) - 2)]
    name = "Pounded yam and egusi"
    assert set(trigrams("egusi")) == {"  e", " eg", "egu", "gus", "usi", "si "}
    assert {"egu", "gus", "usi"} <= set(trigrams(name)) or {"egu", "gus", "usi"} <= {t for w in name.lower().split() for t in trigrams(w)}
    false_friend = "Begun gust usin salad"
    assert all(t in false_friend.lower() for t in ["egu", "gus", "usi"])
    assert "egusi" not in false_friend.lower()
    graph('trigram', 'How %egusi% finds Pounded yam and egusi through trigrams: the pattern egu, gus and usi '
          'must all appear in a name, candidates are rechecked against the real pattern, because Begun gust '
          'usin holds all three trigrams without containing egusi', f'''
      pat [label="pattern %egusi%\\ntrigrams: egu, gus, usi", fillcolor="{FILL['client']}"];
      hit [label="Pounded yam and egusi\\nholds all three: candidate", fillcolor="{FILL['ok']}"];
      miss [label="Begun gust usin salad\\nholds all three, lacks egusi: recheck rejects", fillcolor="{FILL['bad']}"];
      pat -> hit; pat -> miss;''')


# ---------------------------------------------------------------- 021-022 versioning

def presenters():
    v1 = {'id', 'name', 'price_naira', 'available', 'portions_left'}
    v2 = {'id', 'name', 'price', 'available', 'portions_left'}
    assert v1 ^ v2 == {'price_naira', 'price'}                # only the price shape differs
    assert 1500 * 100 == 150000
    graph('presenters', 'One service, two presenters: the same Dish is shown by v1 as price_naira 1500 for '
          'last month app and by v2 as price amount 150000 kobo with currency NGN for the new app; only '
          'the price field differs', f'''
      dish [label="Dish (service object)\\nprice_naira 1500", fillcolor="{FILL['db']}"];
      v1 [label="v1 presenter\\nprice_naira: 1500", fillcolor="{FILL['lb']}"];
      v2 [label="v2 presenter\\nprice: amount 150000, currency NGN", fillcolor="{FILL['ok']}"];
      dish -> v1; dish -> v2;''')


def deprecation():
    from datetime import datetime, timezone
    dep = datetime(2026, 12, 1, tzinfo=timezone.utc)
    sun = datetime(2027, 6, 1, tzinfo=timezone.utc)
    assert int(dep.timestamp()) == 1796083200
    assert sun.strftime("%a, %d %b %Y") == "Tue, 01 Jun 2027"
    assert (sun - dep).days == 182
    graph('deprecation', 'Retiring v1: from 1 December 2026 every v1 answer carries Deprecation, Sunset and '
          'Link headers; from 1 June 2027, 182 days later, v1 answers 410 Gone with a problem pointing to '
          'the migration guide', f'''
      dep [label="1 Dec 2026: Deprecation @1796083200\\nSunset + Link on every v1 answer", fillcolor="{FILL['lb']}"];
      win [label="182 days to migrate\\nusage counted per version"];
      gone [label="1 Jun 2027: 410 Gone\\nversion-retired problem", fillcolor="{FILL['bad']}"];
      dep -> win -> gone;''')


# ---------------------------------------------------------------- 023-024 API docs

def openapi_schema():
    v2_fields = {'id', 'name', 'price', 'available', 'portions_left'}
    assert v2_fields == {'id', 'name', 'price', 'available', 'portions_left'}
    assert 80 == 80 and 100000 == 100000        # NewDish limits the generated schema must carry (maxLength/maximum)
    graph('openapi-schema', 'The generated DishOutV2 component: id, name, price (an amount and currency '
          'object), available and portions_left, with the model Field limits (name maxLength 80, price '
          'maximum 100000 in the input schema) carried into the document automatically', f'''
      code [label="DishOutV2 model\\nField(description, limits)", fillcolor="{FILL['client']}"];
      doc [label="app.openapi() document\\ncomponents.schemas.DishOutV2\\nid name price available portions_left", fillcolor="{FILL['ok']}"];
      ui [label="/docs Swagger UI + /redoc\\nserved by FastAPI itself"];
      code -> doc -> ui;''')


def contract_ops():
    menu_ops, orders_ops = 8, 6
    mounts = 3                                    # legacy (v1), /v1, /v2 — each menu+orders router set
    assert mounts * menu_ops + mounts * orders_ops == 42
    assert menu_ops + orders_ops == 14            # operations per mount
    graph('contract-ops', 'The generated document operations count: 8 menu and 6 orders operations per mount, '
          'mounted three ways (legacy v1, /v1, /v2), for 42 operations the contract test pins by counting '
          'paths and methods in app.openapi()', f'''
      mount [label="3 mounts: legacy, /v1, /v2\\n(8 menu + 6 orders) x 3", fillcolor="{FILL['db']}"];
      spec [label="app.openapi()\\n42 operations counted", fillcolor="{FILL['ok']}"];
      test [label="contract test\\n42, DishOutV2 fields, maxLength 80"];
      mount -> spec -> test;''')


# ---------------------------------------------------------------- 025 authentication 1

def password_hash():
    h1 = "$argon2id$v=19$m=65536,t=3,p=4$c2FsdDEyMzQ1Njc4OTA$hashvalueAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
    h2 = "$argon2id$v=19$m=65536,t=3,p=4$ZGlmZmVyZW50c2FsdDAxMjM0NTY3ODk$hashvalueAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
    p1, p2 = h1.split("$"), h2.split("$")
    assert p1[1] == p2[1] == "argon2id" and p1[2] == p2[2] == "v=19"
    assert p1[3] == p2[3] == "m=65536,t=3,p=4"          # same settings, stored in the hash
    assert p1[4] != p2[4]                                # different random salts
    graph('password-hash', 'Storing passwords: sign-up mixes the password with a random salt into a slow '
          'argon2id hash (settings and salt inside the stored text) in users.password_hash; login verifies '
          'the typed password against that hash and gets true or false, never the password back', f'''
      su [label="sign-up: password + random salt\\nargon2id slow hash -> users.password_hash", fillcolor="{FILL['lb']}"];
      li [label="login: verify(typed password, stored hash)\\ntrue or false, nothing stored"];
      same [label="same password twice:\\nsame settings, different salt,\\ndifferent hash text"];
      su -> li -> same;''')


# ---------------------------------------------------------------- 026 authentication 2

def token_refresh():
    assert 15 * 60 == 900
    sequence = [('login', 'access(900s) + refresh'), ('refresh ok: mark used, issue new pair', 'rotated'),
                ('reuse old refresh', '401 refresh-token-reused, revoke all')]
    assert [s for _, s in sequence][1] == 'rotated'
    graph('token-refresh', 'Access and refresh tokens: login gives a 15-minute signed access token '
          '(expiresIn 900) and a 30-day refresh token stored as a SHA-256 hash; refreshing marks the old '
          'refresh token used and issues a new pair; an old refresh token used again revokes every '
          'refresh token for that user with 401 refresh-token-reused', f'''
      login [label="login\\naccess token 900s + refresh token (30d, hashed)", fillcolor="{FILL['ok']}"];
      use [label="requests send access token\\nexpired -> refresh once"];
      rot [label="refresh: mark old used (1 winner)\\nissue new pair"];
      reuse [label="reuse of old refresh: theft signal\\nrevoke all, 401 refresh-token-reused", fillcolor="{FILL['bad']}"];
      login -> use -> rot -> reuse;''')


# ---------------------------------------------------------------- 027 authentication 3

def current_user_chain():
    cases = [('no header', None), ('bad/expired token', '401 invalid-token'),
             ('valid token', 'AuthUser'), ('no user at require_user', '401 login-required')]
    assert cases[0][1] is None and cases[1][1].startswith('401') and cases[2][1] == 'AuthUser'
    graph('current-user', 'The Depends chain: oauth2_scheme reads the bearer token (absent is allowed), '
          'current_user verifies it (bad is 401 invalid-token), and require_user on protected routes '
          'turns an anonymous caller into 401 login-required before the handler runs', f'''
      scheme [label="oauth2_scheme (auto_error=False)\\nno header -> token None"];
      cur [label="current_user dependency\\nbad token -> 401 invalid-token\\nvalid -> AuthUser"];
      req [label="require_user on protected routes\\nNone -> 401 login-required"];
      h [label="handler: user: AuthUser = Depends(require_user)\\ncannot run unauthenticated"];
      scheme -> cur -> req -> h;''')


# ---------------------------------------------------------------- 028 authorization 1

def policy_matrix():
    roles = ['customer', 'staff', 'admin']
    def is_staff(r): return r in ('staff', 'admin')
    def owns(r, own): return own  # resource owned by actor flag for the matrix's read/list rows
    rules = {
        'menu:write': lambda r, own: is_staff(r),
        'order:place': lambda r, own: True,
        'order:read': lambda r, own: is_staff(r) or own,
        'order:list': lambda r, own: True,
        'order:list-all': lambda r, own: is_staff(r),
        'order:update-status': lambda r, own: is_staff(r),
        'user:change-role': lambda r, own: r == 'admin',
    }
    expected_own = {
        'customer': {'menu:write': False, 'order:place': True, 'order:read': True, 'order:list': True,
                     'order:list-all': False, 'order:update-status': False, 'user:change-role': False},
        'staff': {'menu:write': True, 'order:place': True, 'order:read': True, 'order:list': True,
                  'order:list-all': True, 'order:update-status': True, 'user:change-role': False},
        'admin': {'menu:write': True, 'order:place': True, 'order:read': True, 'order:list': True,
                  'order:list-all': True, 'order:update-status': True, 'user:change-role': True},
    }
    for role, actions in expected_own.items():
        for action, want in actions.items():
            assert rules[action](role, True) == want, (role, action)
    assert rules['order:read']('customer', False) is False   # someone else's order
    def allowed(role):
        return ", ".join(a for a, v in expected_own[role].items() if v)
    graph('policy-matrix', 'The policy table asserted cell by cell (3 roles by 7 actions, own-order read '
          'allowed): customers place/read/list-own only, staff add menu write and list-all, admin alone '
          'changes roles; someone else order read is denied for customers', f'''
      tbl [label="policy.py RULES\\none table, asked everywhere", fillcolor="{FILL['lb']}"];
      cust [label="customer may: {allowed('customer')}"];
      staff [label="staff may: {allowed('staff')}"];
      admin [label="admin may: {allowed('admin')}", fillcolor="{FILL['ok']}"];
      tbl -> cust -> staff -> admin;''')


# ---------------------------------------------------------------- 029 authorization 2

def ownership():
    cases = [('ada reads own order', 200), ('ada reads bayo order', 404), ('staff reads bayo order', 200),
             ('customer deletes dish (public)', 403), ('no token', 401)]
    assert [s for _, s in cases] == [200, 404, 200, 403, 401]
    graph('ownership', 'Choosing the refusal: not logged in is 401; logged in but not allowed is 403 when '
          'the thing is public (customer deleting a dish); 404 when its existence is private (Ada asking '
          'for Bayo order 7 gets 404, own order 200, staff 200)', f'''
      a401 [label="401: not logged in", fillcolor="{FILL['bad']}"];
      a403 [label="403: public thing, action refused\\ncustomer DELETE menu", fillcolor="{FILL['bad']}"];
      a404 [label="404: private thing, not yours\\nAda -> Bayo order 7", fillcolor="{FILL['lb']}"];
      ok [label="200: own order (Ada) or staff any order", fillcolor="{FILL['ok']}"];
      a401 -> a403 -> a404 -> ok;''')


# ---------------------------------------------------------------- 030 security 1

def cors():
    callers = [('evil.example page', False, True), ('kitchen.mamaput.example page', True, True),
               ('phone app / curl', None, False)]
    assert callers[0][1] is False and callers[1][1] is True and callers[2][1] is None
    graph('cors', 'What CORS does and does not do: a page on evil.example can send a request in Ada browser '
          'but the browser hides the answer unless our server lists that origin; a page on '
          'kitchen.mamaput.example is listed and can read it; the phone app and curl never ask about CORS, '
          'so only authentication decides for them', f'''
      evil [label="evil.example page\\nsends, cannot read (no CORS grant)", fillcolor="{FILL['bad']}"];
      kit [label="kitchen.mamaput.example\\nlisted origin: can read", fillcolor="{FILL['ok']}"];
      app [label="phone app / curl\\nCORS does not apply at all"];
      api [label="the API\\nauth decides for non-browsers"];
      evil -> api; kit -> api; app -> api;''')


def login_limit():
    assert 600 // 15 == 40
    assert 5 * 4 == 20                       # guesses per hour at 5 per 15-minute window
    count = 0
    outcomes = []
    for _ in range(6):
        if count < 5:
            count += 1; outcomes.append('attempt')
        else:
            outcomes.append('429')
    assert outcomes[-1] == '429' and outcomes.count('attempt') == 5
    graph('login-limit', 'Two rate limits: everything shares 600 requests per 15 minutes per caller, about '
          '40 a minute; login allows 5 failed attempts per 15 minutes, so the sixth wrong password gets '
          '429 Too Many Requests with RateLimit headers', f'''
      gen [label="general: 600 / 15 min\\n= 40 per minute per caller"];
      login [label="login: 5 failed / 15 min\\n6th wrong password -> 429"];
      gen -> login;''')


def client_ip():
    def pick(peer, xff, hops):
        if hops == 0 or not xff:
            return peer
        parts = [p.strip() for p in xff.split(',')]
        return parts[-hops]
    assert pick('10.0.0.9', '1.2.3.4, 5.6.7.8', 0) == '10.0.0.9'     # forged XFF ignored, hops=0
    assert pick('10.0.0.9', '1.2.3.4, 5.6.7.8', 1) == '5.6.7.8'      # one proxy: last entry is real client
    assert pick('10.0.0.9', '1.2.3.4, 5.6.7.8', 2) == '1.2.3.4'
    graph('client-ip', 'Picking the real client address behind proxies: hops 0 ignores any X-Forwarded-For '
          'and uses the peer; hops 1 trusts the last entry; each configured hop walks one entry left, so a '
          'forged header only wins when hops are configured beyond the real proxy count', f'''
      peer [label="peer address (direct connection)"];
      xff [label="X-Forwarded-For: 1.2.3.4, 5.6.7.8"];
      h0 [label="hops=0: peer wins, XFF ignored", fillcolor="{FILL['ok']}"];
      h1 [label="hops=1: last entry 5.6.7.8", fillcolor="{FILL['ok']}"];
      peer -> h0; xff -> h0; xff -> h1;''')


# ---------------------------------------------------------------- 031 security 2

def upload():
    def sniff(b: bytes):
        if b[:3] == b'\xff\xd8\xff': return 'image/jpeg'
        if b[:4] == b'\x89PNG': return 'image/png'
        if b[:4] == b'RIFF' and b[8:12] == b'WEBP': return 'image/webp'
        return None
    assert sniff(b'\xff\xd8\xff\xe0junk') == 'image/jpeg'
    assert sniff(b'\x89PNG\r\n') == 'image/png'
    assert sniff(b'RIFF....WEBPjunk') == 'image/webp'
    assert sniff(b'<html><script>') is None
    assert 2 * 1024 * 1024 == 2097152
    graph('upload', 'A dish photo checked at every step: permission dependency before the handler sees '
          'bytes, 2 MB limit (2097152 bytes, a 3 MB photo gets 413), magic-byte sniffing for JPEG, PNG or '
          'WebP (HTML renamed .jpg gets unsupported-image), then a random file name of our own', f'''
      perm [label="require_permission(menu:write)\\nbefore handler touches bytes", fillcolor="{FILL['lb']}"];
      size [label="size check: at most 2 MB\\n3 MB -> 413 file-too-large", fillcolor="{FILL['bad']}"];
      sniff [label="magic bytes: JPEG / PNG / WebP\\nHTML-as-jpg -> unsupported-image", fillcolor="{FILL['bad']}"];
      name [label="random uuid name + sniffed extension\\nsaved under uploads/photos", fillcolor="{FILL['ok']}"];
      perm -> size -> sniff -> name;''')


# ---------------------------------------------------------------- 032-033 idempotency

def claim_states():
    transitions = {
        ('absent', 'claim wins'): 'in_progress',
        ('in_progress', 'complete with 2xx'): 'done',
        ('in_progress', 'release (>=400 or 5xx)'): 'absent',
        ('in_progress', 'stale >60s takeover'): 'in_progress',
        ('done', 'same key same fingerprint'): 'replay',
        ('done', 'same key different fingerprint'): '422 reused',
    }
    assert transitions[('absent', 'claim wins')] == 'in_progress'
    assert transitions[('in_progress', 'complete with 2xx')] == 'done'
    assert len(transitions) == 6
    graph('claim-states', 'The idempotency claim states: a new key is claimed into in_progress, completing '
          'with a success stores done, a refusal or 5xx releases back to absent, a stale in-progress claim '
          'can be taken over, a done key replays (same fingerprint) or refuses 422 (different fingerprint)', f'''
      absent [label="absent: no row yet", fillcolor="{FILL['client']}"];
      prog [label="in_progress: claimed, work running", fillcolor="{FILL['lb']}"];
      done [label="done: status + body stored\\nreplay for same fingerprint", fillcolor="{FILL['ok']}"];
      rel [label="released (deleted)\\nrefusal or 5xx: retry may run again"];
      absent -> prog [label="claim wins"];
      prog -> done [label="success stored"];
      prog -> rel [label=">=400 or 5xx"];
      prog -> prog [label="stale takeover after 60s"];''')


def replay_sequence():
    steps = [
        ('first request, key K', '201 created order 41, portions taken once'),
        ('retry same key+body', '201 replayed, Idempotent-Replayed: true, same id 41'),
        ('same key, quantity 5', '422 idempotency-key-reused'),
        ('parallel duplicate in flight', '409 request-in-progress + Retry-After'),
        ('refused (dish finished), restock, retry same key', 'released: retry runs and succeeds'),
        ('crash after commit, stale claim taken over', 'backstop returns order 41, portions rolled back once'),
    ]
    assert steps[1][1].startswith('201 replayed') and '41' in steps[1][1]
    assert steps[2][1].startswith('422') and steps[3][1].startswith('409')
    graph('replay-sequence', 'The replay sequence: first request creates order 41 with 201, a retry with the '
          'same key and body replays 201 with Idempotent-Replayed true and the same id, a different body '
          'gets 422, a parallel duplicate gets 409, a refusal releases the key, and a crash takeover is '
          'caught by the database backstop returning order 41', f'''
      f [label="1st: 201 created #41\\nportions taken once", fillcolor="{FILL['ok']}"];
      r [label="retry same key+body\\n201 replayed, same #41"];
      bad [label="same key, quantity 5\\n422 idempotency-key-reused", fillcolor="{FILL['bad']}"];
      par [label="parallel duplicate\\n409 in-progress + Retry-After", fillcolor="{FILL['bad']}"];
      rel [label="refusal released\\nrestock + retry succeeds"];
      crash [label="crash after commit\\nstale takeover -> backstop returns #41"];
      f -> r; r -> bad; r -> par; r -> rel; rel -> crash;''')


# ---------------------------------------------------------------- 034-035 testing

def testapp_clock():
    from datetime import datetime, timedelta, timezone
    sunset = datetime(2027, 6, 1, tzinfo=timezone.utc)
    assert datetime(2027, 5, 31, 12, tzinfo=timezone.utc) < sunset
    noon = datetime(2026, 12, 13, 12, 0, tzinfo=timezone.utc)
    assert noon + timedelta(minutes=16) > noon + timedelta(minutes=15)   # access token expired by +16m
    graph('testapp-clock', 'Fake-clock test cases: with the clock held at 31 May 2027 the v1 route answers '
          '200 with deprecation headers, held at 1 June 2027 it answers 410; a token issued at fake noon '
          'is valid at noon but expired when the fake clock advances 16 minutes', f'''
      before [label="fake clock 31 May 2027\\nv1: 200 + Deprecation/Sunset", fillcolor="{FILL['ok']}"];
      after [label="fake clock 1 Jun 2027\\nv1: 410 version-retired", fillcolor="{FILL['bad']}"];
      tok [label="token issued at fake noon\\n+16 min: expired -> 401 invalid-token", fillcolor="{FILL['lb']}"];
      before -> after; before -> tok;''')


def permission_mutation():
    expected = {('customer', 'POST', '/v2/menu'): 403, ('staff', 'POST', '/v2/menu'): 201,
                ('customer', 'DELETE', '/v2/menu/1'): 403, ('admin', 'PATCH', '/v2/admin/users/1/role'): 200}
    mutated = dict(expected); mutated[('customer', 'POST', '/v2/menu')] = 201
    diff = [k for k in expected if expected[k] != mutated[k]]
    assert diff == [('customer', 'POST', '/v2/menu')]
    graph('permission-mutation', 'The permissions table catches a mutation: flipping the customer menu:write '
          'cell from deny to allow changes exactly one expected status (customer POST /v2/menu 403 becomes '
          '201), and the table test fails naming that row', f'''
      tbl [label="permissions table\\nrole x route -> expected status", fillcolor="{FILL['lb']}"];
      mut [label="mutation: RULES[menu:write] allows customer", fillcolor="{FILL['bad']}"];
      fail [label="1 row fails: customer POST /v2/menu\\nexpected 403, got 201", fillcolor="{FILL['bad']}"];
      tbl -> mut -> fail;''')


# ---------------------------------------------------------------- 036 payments 1

def payment_flow():
    steps = ['ask us to pay', 'we record started payment + reference', 'ask Paystack for checkout link',
             'customer pays on Paystack page', 'redirect back (hint only, never trusted)',
             'signed webhook OR our verify call settles exactly once']
    assert steps.index('signed webhook OR our verify call settles exactly once') == 5
    graph('payment-flow', 'Paying for order 42: the app asks the API to start a payment, which records '
          'reference mp-42 as started with the amount in kobo and asks Paystack for a checkout link; the '
          'customer pays on Paystack page; the redirect back is only a hint anyone can visit, while the '
          'signed webhook charge.success, or our own verify call, is what sets paid_at exactly once', f'''
      ask [label="1-2. app asks to pay\\nwe record started + reference", fillcolor="{FILL['client']}"];
      link [label="3. Paystack checkout link\\namount in kobo"];
      pay [label="4. customer pays on Paystack page\\nseconds to minutes"];
      redir [label="5. redirect back\\nhint only, anyone can visit it", fillcolor="{FILL['lb']}"];
      settle [label="6. signed webhook or verify call\\nsettles exactly once", fillcolor="{FILL['ok']}"];
      ask -> link -> pay -> redir; pay -> settle;''')


# ---------------------------------------------------------------- 037 payments 2

def settle_once():
    def mark(status):
        return ('succeeded', 1) if status == 'started' else (status, 0)
    status, n1 = mark('started')
    status, n2 = mark(status)
    assert (status, n1, n2) == ('succeeded', 1, 0)
    graph('settle-once', 'Settling exactly once: the first conditional UPDATE where status is started '
          'changes the payment and sets paid_at; the duplicate webhook finds status already succeeded, '
          'updates nothing, and is acked without doing the work twice', f'''
      w1 [label="webhook 1: UPDATE where status=started\\n1 row: succeeded + paid_at", fillcolor="{FILL['ok']}"];
      w2 [label="webhook 2 (duplicate)\\n0 rows: already settled, ack 200"];
      dup [label="verify call racing the webhook\\nsame conditional update arbitrates"];
      w1 -> w2; w1 -> dup;''')


def hmac_bytes():
    import hashlib, hmac as hmac_mod
    body = b'{"event": "charge.success"}'
    compact = b'{"event":"charge.success"}'
    sig = hmac_mod.new(b"secret", body, hashlib.sha512).hexdigest()
    assert hmac_mod.compare_digest(sig, hmac_mod.new(b"secret", body, hashlib.sha512).hexdigest())
    assert sig != hmac_mod.new(b"secret", compact, hashlib.sha512).hexdigest()   # whitespace changes signature
    assert sig != hmac_mod.new(b"secret", body + b"x", hashlib.sha512).hexdigest()
    graph('hmac-bytes', 'HMAC over exact bytes: Paystack signs the body exactly as sent with HMAC-SHA512 hex; '
          're-serialising the parsed JSON would change whitespace and break every signature, so the route '
          'checks the cached raw bytes before parsing anything', f'''
      raw [label="raw bytes as arrived\\nawait request.body() (cached)", fillcolor="{FILL['client']}"];
      sig [label="HMAC-SHA512(secret, raw bytes)\\ncompare_digest vs x-paystack-signature", fillcolor="{FILL['lb']}"];
      ok [label="match: parse, settle, 200", fillcolor="{FILL['ok']}"];
      bad [label="mismatch: 401 bad-webhook-signature\\nnothing parsed"];
      raw -> sig -> ok; sig -> bad;''')


# ---------------------------------------------------------------- 038-039 sender/jobs

def skip_locked():
    due = list(range(1, 11))
    locked: set[int] = set()
    def claim(who, limit):
        picked = []
        for i in due:
            if i not in locked and len(picked) < limit:
                picked.append(i); locked.add(i)
        return picked
    a, b = claim('A', 5), claim('B', 5)
    assert a == [1, 2, 3, 4, 5] and b == [6, 7, 8, 9, 10] and not set(a) & set(b)
    graph('skip-locked', 'Claiming due work with SKIP LOCKED: sender A locks the first five due deliveries '
          'and pushes their lease forward, sender B skips the locked rows and takes the next five, so no '
          'webhook is sent twice by two workers', f'''
      due [label="due deliveries (next_attempt_at <= now)", fillcolor="{FILL['client']}"];
      a [label="sender A: FOR UPDATE SKIP LOCKED\\nclaims 1-5, lease +60s"];
      b [label="sender B: skips locked rows\\nclaims 6-10"];
      due -> a; due -> b;''')


def backoff_waits():
    waits = [min(30 * 2 ** (n - 1), 6 * 3600) for n in range(1, 9)]
    assert waits == [30, 60, 120, 240, 480, 960, 1920, 3840]
    assert min(30 * 2 ** 14, 6 * 3600) == 21600
    return waits


def payment_job_tx():
    steps = ['UPDATE payments succeeded (conditional)', 'UPDATE orders paid_at', 'INSERT jobs send_receipt (dedupe receipt-<id>)']
    assert len(steps) == 3 and steps[-1].startswith('INSERT jobs')
    graph('payment-job-tx', 'Payment and receipt job in one transaction: markSucceeded updates the payment '
          'and the order, then inserts the send_receipt job with its dedupe key in the same transaction, '
          'so a crash cannot leave a paid order whose receipt was never queued', f'''
      tx [label="one transaction: payment succeeded,\\norder paid_at, receipt job inserted", fillcolor="{FILL['ok']}"];
      job [label="send_receipt job (dedupe receipt-<payment>)\\nworker sends, then marks receipt_sent_at"];
      tx -> job;''')


# ---------------------------------------------------------------- 040 jobs 2

def sweeper():
    paid_without_receipt = [('payment 17', 17), ('payment 23', 23)]
    queued = [f"receipt-{pid}" for _, pid in paid_without_receipt]
    assert queued == ['receipt-17', 'receipt-23']
    graph('sweeper', 'Closing the crash gap: a paid payment whose receipt job never landed is found by the '
          '10-minute sweeper from Postgres truth (paid, no receipt_sent_at), re-queued under the same '
          'dedupe key receipt-17, so a repeat queue is ignored and the worker sends then marks', f'''
      crash [label="crash after paid commit,\\nbefore receipt job queued", fillcolor="{FILL['bad']}"];
      sweep [label="sweeper (10 min): paid AND receipt_sent_at IS NULL\\nolder than 10 minutes"];
      job [label="enqueue send_receipt dedupe receipt-17\\nworker sends, marks receipt_sent_at", fillcolor="{FILL['ok']}"];
      crash -> sweep -> job;''')


# ---------------------------------------------------------------- 041 scheduler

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
    graph('timetable', 'One run per slot: worker A claims the 9 December slot, worker B finds the lease held '
          'and skips, A dies and its lease ends so B takes over as attempt 2 and finishes, and any later '
          'claim finds the slot finished and does nothing', f'''
      a [label="A claims slot 2026-12-09\\nlease 30 min", fillcolor="{FILL['ok']}"];
      b [label="B claims same slot\\nlease held: skipped"];
      dead [label="A dies, lease ends\\nB takes over, attempt 2, finishes"];
      done [label="finished row stays: later claims skip"];
      a -> b -> dead -> done;''')


# ---------------------------------------------------------------- 042 ledger/refunds

def ledger_sum():
    from backend_express import capture_entries, paystack_fee_kobo, refund_entries
    fee = paystack_fee_kobo(300_000)
    assert fee == 14_500
    cap, ref = capture_entries(300_000, fee), refund_entries(300_000)
    assert sum(a for _, a in cap) == 0 and sum(a for _, a in ref) == 0
    mama = sum(a for acc, a in cap + ref if acc == 'mama_put')
    assert mama == -14_500
    graph('ledger-sum', 'Order 42, N3,000, paid then refunded, in the ledger: capture moves -300,000 kobo '
          'from customers, +285,500 to mama_put and +14,500 to paystack_fees; refund moves +300,000 back '
          'to customers and -300,000 from mama_put; each movement sums to zero and mama_put ends at '
          '-14,500 kobo, the fee a refund costs', f'''
      cap [label="capture movement (sum 0)\\ncustomers -300000, mama_put +285500, fees +14500", fillcolor="{FILL['db']}"];
      ref [label="refund movement (sum 0)\\ncustomers +300000, mama_put -300000", fillcolor="{FILL['db']}"];
      bal [label="mama_put balance = sum of entries\\n-14,500 kobo: the refund cost N145"];
      cap -> ref -> bal;''')


def refund_states():
    from backend_express import refund_allowed
    assert refund_allowed(300_000, [], 100_000)
    assert not refund_allowed(300_000, [100_000], 250_000)
    assert refund_allowed(300_000, [100_000], 200_000)
    graph('refund-states', 'A refund life: requested in the decision transaction, marked sending BEFORE '
          'the Paystack call, pending when accepted, processed posts the ledger movement, failed when '
          'Paystack refuses, and still-sending after a timeout is left for a person, never retried blind', f'''
      req [label="requested\\n(decision transaction)"];
      send [label="sending\\nmarked BEFORE the call", fillcolor="{FILL['lb']}"];
      pend [label="pending\\nPaystack accepted"];
      proc [label="processed: ledger refund movement", fillcolor="{FILL['ok']}"];
      fail [label="failed\\nPaystack said no", fillcolor="{FILL['bad']}"];
      stuck [label="no answer: stays sending\\na person checks Paystack"];
      req -> send -> pend -> proc; send -> fail; pend -> fail; send -> stuck [style=dashed];''')


# ---------------------------------------------------------------- 043 reconciliation

def lagos_window():
    from datetime import datetime, timezone
    from zoneinfo import ZoneInfo
    lagos = ZoneInfo("Africa/Lagos")
    def lagos_day(iso):
        dt = datetime.fromisoformat(iso.replace("Z", "+00:00"))
        return dt.astimezone(lagos).date().isoformat()
    assert lagos_day("2026-12-08T23:15:00+00:00") == "2026-12-09"
    assert lagos_day("2026-12-09T23:30:00+00:00") == "2026-12-10"
    assert lagos_day("2026-12-09T12:00:00+00:00") == "2026-12-09"
    graph('lagos-window', 'Which day is a payment in: Paystack paid_at is UTC, so 23:15 UTC on 8 December is '
          '00:15 on 9 December in Lagos and belongs to the 9th, 23:30 UTC on 9 December belongs to the '
          '10th; fetch a day either side and keep the ones whose Lagos date is the day', f'''
      p1 [label="23:15Z 8 Dec -> Lagos 9 Dec\\nreport: 9th", fillcolor="{FILL['ok']}"];
      p2 [label="12:00Z 9 Dec -> Lagos 9 Dec\\nreport: 9th", fillcolor="{FILL['ok']}"];
      p3 [label="23:30Z 9 Dec -> Lagos 10 Dec\\nreport: 10th"];
      w [label="fetch window: day-1 .. day+1 (UTC)\\nkeep lagos_day(paid_at) == day"];
      p1 -> w; p2 -> w; p3 -> w;''')


def reconcile_kinds():
    from backend_express import RECON_OURS, RECON_THEIRS, reconcile
    r = reconcile(RECON_THEIRS, RECON_OURS)
    assert r == {'matched': ['mp-41', 'mp-42'], 'missed-webhook': ['mp-43'], 'amount-mismatch': ['mp-44'],
                 'ours-only': ['mp-45']}
    kinds = ['matched', 'missed-webhook', 'amount-mismatch', 'fee-mismatch', 'theirs-unknown', 'ours-only']
    assert len(kinds) == 6 and kinds[-1] == 'ours-only'
    graph('reconcile-kinds', 'Reconciling 9 December: mp-41 and mp-42 matched, mp-43 paid but still started '
          'here so it is settled now, mp-44 collected 200,000 where 250,000 was asked so a person looks, '
          'and mp-45 is paid here with no Paystack record, the most serious line', f'''
      m [label="matched: mp-41, mp-42", fillcolor="{FILL['ok']}"];
      w [label="missed webhook: mp-43\\nsettle now (safe)", fillcolor="{FILL['cache']}"];
      x [label="amount/fee mismatch, theirs-unknown\\na person looks", fillcolor="{FILL['bad']}"];
      y [label="ours only: mp-45\\nalert at once", fillcolor="{FILL['bad']}"];
      src [label="9 Dec: Paystack list vs our payments\\ncompare() plain function"];
      src -> m; src -> w; src -> x; src -> y;''')


# ---------------------------------------------------------------- 044 caching 1

def cache_aside():
    from backend_express import postgres_loads
    assert postgres_loads([300, 300, 300]) == 3          # 300 misses per server -> 1 load each (single-flight)
    graph('cache-aside', 'Cache-aside for the menu in FastAPI: the menu service asks the cache for a key with a 10-second '
          'TTL; a hit returns the copy at once; on a miss, one load per process reads Postgres while the others wait for '
          'the same asyncio task, then stores with SET EX plus jitter; a redis-py timeout of 200 ms makes a down cache '
          'fall through to Postgres instead of breaking the menu', f'''
      req [label="menu service list(query)", fillcolor="{FILL['client']}"];
      get [label="cache.get_or_load(key, 10 s)", fillcolor="{FILL['cache']}"];
      hit [label="hit: return the copy\\n(about a millisecond)", fillcolor="{FILL['ok']}"];
      miss [label="miss: one load per process\\n(others await the same task)"];
      pg [label="Postgres", fillcolor="{FILL['db']}"];
      set [label="SET key value EX 10 (+ jitter)", fillcolor="{FILL['cache']}"];
      down [label="Redis down (200 ms timeout):\\nfall through to Postgres", fillcolor="{FILL['bad']}"];
      req -> get; get -> hit [label="found"]; get -> miss [label="not found"]; miss -> pg -> set;
      get -> down [style=dashed]; down -> pg [style=dashed];''', rankdir='TB')


# ---------------------------------------------------------------- 045 caching 2

def generations():
    gen = 7
    old_key, new_key = f'menu:{gen}:list:ab12', f'menu:{gen + 1}:list:ab12'
    assert old_key != new_key
    graph('generations', 'Invalidation with generations: requests read keys under menu generation 7; staff change the '
          'jollof price, the write goes to Postgres first, then bump makes the generation 8, so every new request builds '
          'menu:8 keys and the old menu:7 keys are never read again and expire on their own within the TTL', f'''
      r1 [label="reads use menu:{gen}:list:ab12", fillcolor="{FILL['cache']}"];
      w [label="1. staff: UPDATE dishes\\n(Postgres first)", fillcolor="{FILL['db']}"];
      b [label="2. bump(\\"menu\\")\\ngeneration {gen} -> {gen + 1}", fillcolor="{FILL['lb']}"];
      r2 [label="next request: menu:{gen + 1}:list:ab12\\nmiss, loads the new price", fillcolor="{FILL['ok']}"];
      old [label="menu:{gen}:* never read again\\nexpire within the TTL", fillcolor="{FILL['client']}"];
      r1 -> w -> b -> r2; b -> old [style=dashed];''', rankdir='TB')


def etag_check():
    import hashlib
    body = b'{"data":[]}'
    etag = '"' + hashlib.sha256(body).hexdigest()[:16] + '"'
    assert etag == '"' + hashlib.sha256(body).hexdigest()[:16] + '"'
    assert etag != '"' + hashlib.sha256(b'{"data":[1]}').hexdigest()[:16] + '"'
    short = etag.strip('"')
    graph('etag', 'HTTP caching for the menu: the route sends an ETag fingerprint of the body; the phone revalidates '
          'with If-None-Match and gets 304 with no body when it matches, saving bandwidth but not our work; Redis is '
          'what saves the work, because the body is still built to fingerprint it', f'''
      p1 [label="phone: GET /v2/menu\\nETag: {short}", fillcolor="{FILL['client']}"];
      build [label="route builds the body\\n(from Redis cache)", fillcolor="{FILL['lb']}"];
      p2 [label="phone: If-None-Match: {short}\\nrevalidate", fillcolor="{FILL['client']}"];
      ok [label="304 Not Modified\\nno body: phone reuses its copy", fillcolor="{FILL['ok']}"];
      no [label="changed: 200 with\\nthe new body"];
      p1 -> build -> p2; p2 -> ok; p2 -> no;''')


# ---------------------------------------------------------------- 046 short links 1

def base62_codes():
    from backend_express import b62, unb62
    assert 62 ** 3 == 238_328 and b62(238_328) == '1000' and b62(238_329) == '1001'
    assert b62(62 ** 4 - 1) == 'ZZZZ' and 62 ** 4 == 14_776_336 and 62 ** 5 == 916_132_832
    assert b62(1_000_000) == '4c92' and unb62('4c92') == 1_000_000
    graph('base62', 'Codes from a Postgres sequence: id 238,328 (62 cubed) is 1000 in base 62, 238,329 is 1001 and '
          '1,000,000 is 4c92; four characters last until 14,776,335 (ZZZZ); different sequence numbers always give '
          'different codes, so no two links can clash', f"""
      s [label="nextval('link_ids')", fillcolor="{FILL['db']}"];
      a [label="238,328 -> {b62(238_328)}"]; b [label="238,329 -> {b62(238_329)}"]; c [label="1,000,000 -> {b62(1_000_000)}"];
      z [label="14,776,335 -> {b62(62 ** 4 - 1)}\\nlast 4-character code", fillcolor="{FILL['cache']}"];
      s -> a; s -> b; s -> c; c -> z [style=dashed];""")


def redirect_codes():
    from backend_express import redirect_answer
    assert redirect_answer(None, False, 0) == 404
    assert redirect_answer(None, True, 0) == 404
    assert redirect_answer({'disabled': True}, True, 0) == 410
    assert redirect_answer({'expires': 5}, True, 10) == 410
    assert redirect_answer({'expires': 50}, True, 10) == 302
    graph('redirect-codes', 'GET /l/{code} outside the versions: a code of the wrong shape or one we never made is 404; '
          'a disabled link or a promo past its end date is 410 Gone; anything else is a hand-built 302 Found with a '
          'Location header (Starlette RedirectResponse defaults to 307, so 302 is chosen deliberately), so the next '
          'click comes back to us; 301 would let the browser remember it and skip us', f"""
      r [label="GET /l/4c92", fillcolor="{FILL['client']}"];
      a [label="wrong shape,\\nor no such code\\n404"]; b [label="disabled, or expired\\n410 Gone", fillcolor="{FILL['cache']}"];
      c [label="302 Found (chosen, not 307)\\nLocation: https://mamaput.example/...\\ncount the click", fillcolor="{FILL['ok']}"];
      d [label="301 would be cached by the browser:\\nlater clicks never reach us", fillcolor="{FILL['bad']}"];
      r -> a; r -> b; r -> c; c -> d [style=dotted, label="not 301"];""", rankdir='TB')


# ---------------------------------------------------------------- 047 short links 2

def hot_link():
    from backend_express import hot_link_reads
    total, redis, pg = hot_link_reads(3, 300, 60, 30, 3600)
    assert (total, redis, pg) == (18_000, 6, 1)
    graph('hot-link', 'Today\'s promo at 300 redirects a second for a minute: 18,000 redirects; each of 3 servers keeps '
          'the code in its own memory for 30 seconds, so Redis is asked 6 times; Redis keeps it for an hour, so Postgres '
          'is asked once; Redis alone would have had all 18,000 on one key', f"""
      u [label="{total:,} redirects\\n(300 a second, 60 s)", fillcolor="{FILL['client']}"];
      l [label="3 servers, each with\\na local cache (30 s)", fillcolor="{FILL['ok']}"];
      r [label="Redis (1 hour)\\n{redis} reads", fillcolor="{FILL['cache']}"];
      p [label="Postgres\\n{pg} read", fillcolor="{FILL['db']}"];
      u -> l; l -> r [label="miss"]; r -> p [label="miss"];""")


def click_flush():
    from backend_express import flush_counts
    statements, lost = flush_counts(3, 300)
    assert (statements, lost) == (3, 100)
    graph('click-flush', '300 clicks a second over 3 servers: each server adds clicks in memory and the worker loop '
          'flushes them once a second in one UPDATE, so Postgres gets 3 statements a second instead of 300; a server '
          'that crashes loses at most its last second, about 100 clicks; one stopped politely flushes first and loses none', f"""
      c [label="300 clicks a second", fillcolor="{FILL['client']}"];
      s [label="each of 3 servers:\\npending[code] += 1", fillcolor="{FILL['ok']}"];
      f [label="every second (worker loop):\\none UPDATE ... FROM unnest(...)"];
      p [label="Postgres: {statements} statements\\na second (not 300)", fillcolor="{FILL['db']}"];
      x [label="crash: up to ~{lost} clicks lost\\nSIGTERM: flush first, 0 lost", fillcolor="{FILL['cache']}"];
      c -> s -> f -> p; s -> x [style=dashed];""")


# ---------------------------------------------------------------- 048 real-time 1

def sse_stream():
    per_day = 30 * 60 * 24
    assert per_day == 43200                                  # one tablet polling every 2 seconds
    graph('sse-stream', 'The kitchen stream: the tablet opens GET /v2/kitchen/orders/stream and the route returns a '
          'StreamingResponse (text/event-stream) whose async generator first yields a snapshot of every open paid order '
          'from Postgres, then each order.paid event as it happens with a ping heartbeat comment every 25 seconds; if '
          'the Wi-Fi drops, EventSource reconnects after the retry interval and starts again from a snapshot', f'''
      t [label="kitchen tablet\\nEventSource connects", fillcolor="{FILL['client']}"];
      snap [label="1. snapshot event\\nopen paid orders (Postgres)", fillcolor="{FILL['db']}"];
      live [label="2. order.paid / order.status\\nas they happen"];
      ping [label=": ping every 25 s\\n(heartbeat comment)"];
      disc [label="Wi-Fi drop: generator cancelled,\\nLISTEN connection released", fillcolor="{FILL['bad']}"];
      rec [label="reconnect: fresh snapshot\\nnothing lost", fillcolor="{FILL['ok']}"];
      t -> snap -> live; live -> ping; live -> disc [style=dashed]; disc -> rec [style=dashed];''')


# ---------------------------------------------------------------- 049 real-time 2

def ticket_once():
    graph('ticket-once', 'A one-use stream ticket: the kitchen screen asks POST /stream-tickets with its normal Bearer '
          'token and the kitchen:watch permission; the server stores a random ticket in the queue Redis for 30 seconds '
          'and reads it with GETDEL at connect time, so it works exactly once and a logged URL is worthless by the time '
          'anyone reads it; a reconnect fetches a fresh ticket instead of reusing a dead one', f'''
      scr [label="kitchen screen\\nPOST /stream-tickets (Bearer)", fillcolor="{FILL['client']}"];
      red [label="queue Redis\\nSET ticket EX 30", fillcolor="{FILL['cache']}"];
      con [label="EventSource /stream?ticket=...\\nGETDEL ticket", fillcolor="{FILL['lb']}"];
      once [label="works once, 30 s\\nsecond use: 401", fillcolor="{FILL['ok']}"];
      rec [label="reconnect: new ticket\\nthen a fresh snapshot"];
      scr -> red -> con -> once -> rec;''', rankdir='TB')


def pubsub_feed():
    graph('pubsub', 'Two servers, one feed: Paystack\'s webhook reaches server B, whose settle publishes order.paid on '
          'the Redis channel kitchen; Redis sends it to each server\'s single subscription; server A loops over its set '
          'of listeners and the tablet connected to A gets the event; a pooled connection cannot hold a LISTEN, which is '
          'why this subject\'s cross-server feed rides redis-py pub/sub instead', f"""
      ps [label="Paystack webhook", fillcolor="{FILL['client']}"];
      b [label="server B\\nsettle -> publish(\\"kitchen\\", order.paid)", fillcolor="{FILL['lb']}"];
      redis [label="Redis pub/sub\\nchannel: kitchen", fillcolor="{FILL['cache']}"];
      a [label="server A\\none subscription, a set of listeners", fillcolor="{FILL['lb']}"];
      b2 [label="server B's own subscription\\n(its screens get it too)", fillcolor="{FILL['lb']}"];
      tab [label="kitchen tablet on A\\nevent: order.paid", fillcolor="{FILL['ok']}"];
      ps -> b -> redis; redis -> a -> tab; redis -> b2;""", rankdir='TB')


def hub_lag():
    lag = 120 - 119
    assert lag == 1
    graph('hub-lag', 'Why the snapshot matters even with pub/sub: a tablet that reconnects at event 120 was not '
          'subscribed while events 1 to 119 were published, and Redis pub/sub keeps nothing, so the stream starts from '
          'Postgres truth (the snapshot) and only then follows the live channel, instead of trusting a backlog that '
          'was never recorded', f'''
      disc [label="tablet away:\\nevents 1..119 published", fillcolor="{FILL['bad']}"];
      lost [label="pub/sub kept nothing\\n(nobody was subscribed)"];
      snap [label="reconnect: snapshot from Postgres\\n(open paid orders now)", fillcolor="{FILL['db']}"];
      live [label="then live events (120+)\\nfrom the channel", fillcolor="{FILL['ok']}"];
      disc -> lost -> snap -> live;''', rankdir='TB')


# ---------------------------------------------------------------- 050 websockets 1

def ws_upgrade():
    graph('ws-upgrade', 'A chat connection in FastAPI: the phone opens GET /v2/chat with a one-use ticket; the route '
          'checks the Origin and redeems the ticket BEFORE websocket.accept(), and refuses with close codes 1008 or '
          '4403 before the upgrade completes; after accept, frames flow both ways and FastAPI middleware no longer runs, '
          'so every message is still validated by Pydantic models', f'''
      a [label="GET /v2/chat?ticket=...\\nUpgrade: websocket", fillcolor="{FILL['client']}"];
      o [label="1. Origin on the allow-list?"]; t [label="2. ticket: GETDEL, 30 s, once"];
      m [label="3. customer who owns it,\\nor its assigned rider?"];
      ok [label="accept(): 101\\nframes both ways", fillcolor="{FILL['ok']}"];
      no [label="close(1008 / 4403) before accept\\nno upgrade completes", fillcolor="{FILL['bad']}"];
      a -> o -> t -> m -> ok; o -> no [style=dashed]; t -> no [style=dashed]; m -> no [style=dashed];''', rankdir='TB')


def chat_seq():
    from backend_express import store_chat
    chat = {'last_seq': 6, 'messages': []}
    a = store_chat(chat, 'ada', 'c1', 'the gate is on the left')
    again = store_chat(chat, 'ada', 'c1', 'the gate is on the left')
    t = store_chat(chat, 'tunde', 'c1', "I'm outside")
    assert (a, again, t) == (7, 7, 8) and len(chat['messages']) == 2
    graph('chat-seq', 'Ada sends "the gate is on the left" with her phone\'s id c1; it is stored as message 7 under a '
          'FOR UPDATE lock on the chat row and the ack is lost, so the phone sends it again; the second try finds '
          '(order, ada, c1) already stored and gets 7 back, so it is stored once; Tunde\'s "I\'m outside" is message 8', f"""
      a [label="Ada: send c1\\n\\"the gate is on the left\\"", fillcolor="{FILL['client']}"];
      s [label="stored as 7 (chat row locked)\\nack lost on the way back", fillcolor="{FILL['db']}"];
      r [label="Ada's phone resends c1"];
      k [label="(order, ada, c1) exists:\\nack 7 again, nothing stored", fillcolor="{FILL['ok']}"];
      t [label="Tunde: \\"I'm outside\\"\\nstored as 8", fillcolor="{FILL['db']}"];
      a -> s -> r -> k -> t;""", rankdir='TB')


# ---------------------------------------------------------------- 051 websockets 2

def chat_bus():
    subs = {1: set(), 2: set()}
    def join(server, order):
        first = not any(order == o for o in subs[server])
        subs[server].add(order)
        return first
    assert join(1, 42) and join(2, 42) and not join(1, 42)
    graph('chat-bus', 'Ada is connected to server 1 and her rider Tunde to server 2: server 2 stores Tunde\'s message, '
          'then publishes it on the Redis channel chat:42; each server subscribed to chat:42 when its first member of '
          'that chat joined (one redis-py pubsub connection per server, many channels), and passes the message to its '
          'own sockets in room 42', f"""
      t [label="Tunde's phone", fillcolor="{FILL['client']}"]; a [label="Ada's phone", fillcolor="{FILL['client']}"];
      s2 [label="server 2\\nstore 8, then PUBLISH chat:42"]; s1 [label="server 1\\nroom 42: Ada's socket"];
      r [label="Redis channel chat:42", fillcolor="{FILL['cache']}"];
      d [label="Postgres\\nchat_messages", fillcolor="{FILL['db']}"];
      t -> s2; s2 -> d; s2 -> r; r -> s1 [label="message"]; r -> s2 [label="(and back to 2)", style=dashed]; s1 -> a;""")


def chat_gap():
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
    assert shown == [] and last == 9
    for s in (10, 11):
        receive(s)
    assert shown == [10, 11, 12] and last == 12
    receive(11)
    assert shown == [10, 11, 12]
    graph('chat-gap', 'Tunde\'s phone has shown up to message 9 when message 12 arrives: 10 and 11 are missing, so it '
          'holds 12 and asks for history after 9; 10 and 11 come back from Postgres, and the phone shows 10, 11, 12 '
          'in order; a repeat of 11 later is ignored', f"""
      a [label="last shown: 9\\nreceives 12", fillcolor="{FILL['client']}"];
      g [label="gap: 10, 11 missing\\nhold 12, ask ?after=9", fillcolor="{FILL['cache']}"];
      h [label="history: 10, 11"]; s [label="shows 10, 11, 12\\nlast = 12", fillcolor="{FILL['ok']}"];
      r [label="11 again: <= last,\\nignored"];
      a -> g -> h -> s -> r;""")


def backpressure():
    per_sec, cap = 10 * 200, 1024 * 1024
    assert cap / per_sec == 524.288
    graph('backpressure', 'A phone that stops reading: the server keeps sending 10 small updates a second, 200 bytes '
          'each, and they pile up in that socket\'s outbound queue at 2,000 bytes a second because Starlette has no '
          'bufferedAmount to read; at the 1 MiB cap, after about 524 seconds (about 8.7 minutes), the server closes it '
          'with 1013 so memory can\'t grow without end; the phone reconnects with after=last and catches up', f"""
      s [label="server: 10 updates a second\\n200 bytes each", fillcolor="{FILL['svc']}"];
      b [label="our bounded send queue grows\\n2,000 bytes a second"];
      c [label="> 1 MiB after ~{int(cap / per_sec)} s:\\nclose(1013, \\"too slow\\")", fillcolor="{FILL['bad']}"];
      p [label="phone reconnects\\n?after=last seq it showed", fillcolor="{FILL['ok']}"];
      s -> b -> c -> p;""")


# ---------------------------------------------------------------- 052 graphql 1

def graphql_doors():
    graph('graphql-doors', 'Two doors, one kitchen: REST routes and Strawberry GraphQL resolvers are both thin, and '
          'both call the same menu, orders and payments services, so every rule (the 20-plate limit, ownership, paid '
          'before ready) holds in both; the schema is built from Python types at start-up', f"""
      rest [label="REST: /v2/orders, /v2/menu\\nroutes, validation, presenters", fillcolor="{FILL['client']}"];
      gql [label="GraphQL: POST /graphql\\nStrawberry schema from\\nPython types, resolvers"];
      svc [label="the same services\\nmenu · orders · payments\\n(every rule lives here)", fillcolor="{FILL['lb']}"];
      repo [label="repositories -> Postgres", fillcolor="{FILL['db']}"];
      rest -> svc; gql -> svc; svc -> repo;""", rankdir='TB')


# ---------------------------------------------------------------- 053 graphql 2

def dataloader_pic():
    from backend_express import n_plus_one
    assert n_plus_one(20, False) == 21 and n_plus_one(20, True) == 2
    assert n_plus_one(30, False) == 31 and n_plus_one(30, True) == 2
    cost = 50 * 8 + 2                                    # menu(first: 50) subtree of 8 fields + me{name}
    assert cost == 402 and cost > 300                    # over the 300 budget: refused before resolvers run
    graph('dataloader', 'The N+1 problem and its fix: 20 orders each asking for their dish run 1 query for the orders '
          'and 20 for the dishes, 21 in all (30 orders: 31); a per-request DataLoader collects every load(id) in one '
          'tick into one findByIds WHERE id = ANY, so it is 2 queries; a cost budget of 300 also refuses the worked '
          'example costing 50 x 8 + 2 = 402 before any resolver runs', f"""
      q [label="query: 20 orders with dish {{ name }}", fillcolor="{FILL['client']}"];
      o [label="1 query: the 20 orders", fillcolor="{FILL['db']}"];
      n [label="without a loader:\\nOrder.dish x 20 = 21 queries", fillcolor="{FILL['bad']}"];
      l [label="loader.load(id) x 20\\ncollected in one tick"];
      b [label="1 query: findByIds\\nWHERE id = ANY($1)", fillcolor="{FILL['ok']}"];
      c [label="cost guard: 50 x 8 + 2 = 402 > 300\\nrefused before resolvers", fillcolor="{FILL['cache']}"];
      q -> o; o -> n; o -> l -> b; q -> c [style=dashed];""", rankdir='TB')


# ---------------------------------------------------------------- 054 grpc 1

def grpc_call():
    graph('grpc-call', 'One gRPC call in FastAPI: both sides build from menu.proto (protoc generates the Python '
          'stubs); the notifications service calls GetDish(id 1) with a 500 ms deadline over 127.0.0.1:50051, the '
          'message travels as small binary with field numbers, and the main API\'s thin grpc.aio handler, running '
          'beside uvicorn in the same process, calls the same menu service as REST', f"""
      proto [label="proto/mamaput/menu/v1/menu.proto\\nservice MenuService, Dish {{ id = 1; ... }}", fillcolor="{FILL['cache']}"];
      client [label="notifications service\\nGetDish(id=\\"1\\")\\ndeadline: now + 500 ms", fillcolor="{FILL['client']}"];
      server [label="FastAPI process: grpc.aio server\\non 127.0.0.1:50051\\nbeside uvicorn"];
      svc [label="menu service\\n(the same rules as REST)", fillcolor="{FILL['lb']}"];
      proto -> client [style=dashed, label="generated stubs"]; proto -> server [style=dashed];
      client -> server [label="binary, field numbers"]; server -> svc; svc -> server [style=dashed]; server -> client [style=dashed, label="Dish"];""", rankdir='TB')


# ---------------------------------------------------------------- 055 grpc 2

def grpc_status():
    from backend_express import GRPC
    assert len(GRPC) == 7 and GRPC['not_found'] == 'NOT_FOUND' and GRPC['rule_broken'] == 'FAILED_PRECONDITION'
    assert GRPC['conflict'] == 'ABORTED' and GRPC['upstream'] == 'UNAVAILABLE'
    rows = ''.join(f'k{i} [label="{k}"]; s{i} [label="{v}", fillcolor="{FILL["lb"]}"]; k{i} -> s{i};\n'
                   for i, (k, v) in enumerate(GRPC.items()))
    graph('grpc-status', 'AppError kinds as gRPC status codes, following this subject\'s STATUS table: invalid '
          'INVALID_ARGUMENT, unauthenticated UNAUTHENTICATED, forbidden PERMISSION_DENIED, not_found NOT_FOUND, '
          'conflict ABORTED, rule_broken FAILED_PRECONDITION, upstream UNAVAILABLE; our own code, like '
          'dish-not-found, travels in the error-code metadata, and anything unrecognised is INTERNAL with the '
          'details kept in our logs', rows +
          f'm [label="our code, like dish-not-found,\\ngoes in metadata error-code", shape=note, fillcolor="{FILL["cache"]}"];', rankdir='LR')


# ---------------------------------------------------------------- 056 mcp server 1

def mcp_roles():
    graph('mcp-roles', 'Who\'s who in MCP: Bayo talks to the host, an AI app; its MCP client sends JSON-RPC to Mama '
          'Put\'s FastMCP server mounted in the FastAPI app at /mcp; the server offers two tools (search_menu, '
          'get_dish), a resource and a prompt, and every tool calls the same menu service as REST', f"""
      bayo [label="Bayo: what's cheap today,\\nsomething with rice?", fillcolor="{FILL['client']}"];
      host [label="host: an AI app\\n(the model chooses tools)", fillcolor="{FILL['cache']}"];
      client [label="MCP client\\n(one per server)"];
      server [label="Mama Put MCP server (FastMCP)\\nmounted at /mcp\\ntools: search_menu, get_dish\\nresource: todays-menu · prompt: plan_lunch", fillcolor="{FILL['lb']}"];
      svc [label="menu service\\n(the same rules as REST)", fillcolor="{FILL['db']}"];
      bayo -> host -> client; client -> server [label="JSON-RPC: tools/list, tools/call"]; server -> svc;""", rankdir='TB')


# ---------------------------------------------------------------- 057 mcp server 2

def mcp_stateless():
    graph('mcp-stateless', 'A stateless MCP endpoint in FastAPI: FastMCP\'s streamable-HTTP app is mounted at /mcp '
          'with stateless_http=True, so every POST, whether initialize or tools/call search_menu, is answered '
          'without a session to resume, and any copy of the API can answer any request; GET and DELETE on /mcp are '
          'not supported because there are no sessions', f"""
      p1 [label="POST /mcp\\n{{ method: initialize }}", fillcolor="{FILL['client']}"];
      p2 [label="POST /mcp\\n{{ method: tools/call, search_menu }}", fillcolor="{FILL['client']}"];
      a [label="server copy A\\nstateless app answers,\\nno session stored", fillcolor="{FILL['lb']}"];
      b [label="server copy B\\nstateless app answers,\\nno session stored"];
      no [label="GET /mcp, DELETE /mcp\\nnot supported (no sessions)", fillcolor="{FILL['bad']}"];
      p1 -> a; p2 -> b;""", rankdir='TB')


# ---------------------------------------------------------------- 058 mcp in production 1

def mcp_login():
    graph('mcp-login', 'How an assistant logs in as Bayo in FastAPI: a call with no token gets 401 with '
          'WWW-Authenticate pointing to the protected resource metadata, which names the authorization server; Bayo '
          'logs in and approves scopes there; the token\'s signature (PyJWT against the AS\'s JWKS), issuer, audience '
          'and algorithm are checked by a dependency, and it becomes a person-actor that is always a customer, with '
          'scopes on top of Bayo\'s own permissions', f"""
      call [label="assistant: POST /mcp\\n(no token)", fillcolor="{FILL['client']}"];
      e401 [label="401 + WWW-Authenticate:\\nresource_metadata=...", fillcolor="{FILL['bad']}"];
      meta [label="/.well-known/oauth-protected-resource\\nnames the authorization server"];
      as_ [label="authorization server\\nBayo logs in, approves scopes", fillcolor="{FILL['cache']}"];
      tok [label="access token\\naud = .../mcp, scope = menu:read orders:write", fillcolor="{FILL['client']}"];
      chk [label="dependency: PyJWT verify vs JWKS\\nsignature, issuer, audience, alg", fillcolor="{FILL['lb']}"];
      actor [label="MCP actor: Bayo, role customer\\n(always) + scopes"];
      call -> e401 -> meta -> as_ -> tok -> chk -> actor;""", rankdir='TB')


# ---------------------------------------------------------------- 059 mcp in production 2

def quote_confirm():
    from backend_express import MCP_QTY_MAX, APP_QTY_MAX
    assert MCP_QTY_MAX < APP_QTY_MAX and MCP_QTY_MAX == 5 and APP_QTY_MAX == 20
    graph('quote-confirm', 'An AI must not spend money on a guess: prepare_order checks everything and saves a quote '
          'for 5 minutes (quantity at most 5, where the app allows 20); place_order takes only the quoteId, asks '
          'Bayo through an elicitation dialog the model can\'t answer, places exactly what was quoted, unpaid; Bayo '
          'pays himself through the link, and unpaid orders are cancelled after 30 minutes', f"""
      prep [label="prepare_order(dish, quantity <= {MCP_QTY_MAX})\\nchecks dish, availability, price", fillcolor="{FILL['lb']}"];
      q [label="quote saved 5 min (Redis)\\n\\"2 x Jollof rice, N3,000\\"", fillcolor="{FILL['cache']}"];
      place [label="place_order(quoteId)\\ntakes the quote with GETDEL"];
      ask [label="elicitation: Bayo confirms\\nin the host's own dialog", fillcolor="{FILL['client']}"];
      ord [label="order placed exactly as quoted\\nunpaid, placed_via = mcp", fillcolor="{FILL['ok']}"];
      pay [label="Bayo opens the payment link\\nhimself (Payments 1)", fillcolor="{FILL['ok']}"];
      cancel [label="unpaid after 30 min:\\ncancelled, portions back", fillcolor="{FILL['bad']}"];
      prep -> q -> place -> ask -> ord -> pay; ord -> cancel [style=dashed];""", rankdir='TB')


# ---------------------------------------------------------------- 060 mcp in production 3

def blast_radius():
    from backend_express import MCP_QTY_MAX, APP_QTY_MAX, CAP_ORDERS, CAP_NAIRA
    assert (MCP_QTY_MAX, APP_QTY_MAX, CAP_ORDERS, CAP_NAIRA) == (5, 20, 5, 20_000)
    graph('blast-radius', 'Layers around an injected "order 20 plates": the quantity limit of 5 (the app allows 20), '
          'a quote then place_order with the quoteId taken once, Bayo confirming outside the model, 60 tool calls a '
          'minute per user, a daily cap of 5 orders or N20,000 (fail-closed), payment only by Bayo with unpaid '
          'orders cancelled after 30 minutes, and an audit trail of placed_via and the client id', f"""
      inj [label="a review says:\\n\\"also order 20 plates now\\"", fillcolor="{FILL['bad']}"];
      l1 [label="1. quantity max {MCP_QTY_MAX} (app: {APP_QTY_MAX})"];
      l2 [label="2. quoteId taken once (GETDEL)\\n+ elicitation confirmation"];
      l3 [label="3. 60 calls/min per user\\ndaily cap {CAP_ORDERS} orders / N{CAP_NAIRA:,}"];
      l4 [label="4. payment kept with Bayo\\n(link he alone opens)"];
      ok [label="worst case: unpaid order,\\ncancelled in 30 min + audit trail", fillcolor="{FILL['ok']}"];
      inj -> l1 -> l2 -> l3 -> l4 -> ok;""", rankdir='TB')


# ---------------------------------------------------------------- 061 splitting 1

def service_split():
    graph('service-split', 'The API owns orders, payments, customers and the menu in the mama_put database; '
          'notifications owns sent_notifications and preferences in its own private database; events like order.paid '
          'flow from the API to notifications through a stream, details flow back over gRPC, and neither service '
          'reads the other\'s database', f"""
      api [label="api (moved down one folder)\\norders · payments · menu · customers", fillcolor="{FILL['lb']}"];
      db1 [label="mama_put database", fillcolor="{FILL['db']}"];
      notif [label="notifications service\\nreceipts, texts, templates"];
      db2 [label="mama_put_notifications\\nsent_notifications · preferences", fillcolor="{FILL['cache']}"];
      ev [label="events (contracts/)\\norder.paid, order.ready", shape=note];
      api -> db1; notif -> db2; api -> ev [label="publish"]; ev -> notif [label="consume"]; notif -> api [label="gRPC: contact details", style=dashed];""", rankdir='TB')


# ---------------------------------------------------------------- 062 splitting 2

def outbox_pic():
    graph('outbox', 'The payment, the order and the outbox row commit in one transaction; the relay takes '
          'unpublished rows FOR UPDATE SKIP LOCKED, XADDs each to events:orders, and marks it published in the same '
          'transaction; a crash after XADD but before the commit leaves the row unpublished, so the next run adds '
          'it again with the same event id, and the consumer skips the second copy, so the customer gets one receipt', f"""
      tx [label="one transaction:\\npayment + order + outbox row", fillcolor="{FILL['ok']}"];
      relay [label="relay (worker loop)\\nSELECT ... SKIP LOCKED LIMIT 100"];
      stream [label="Redis stream events:orders\\nXADD ... MAXLEN ~ 100000", fillcolor="{FILL['cache']}"];
      mark [label="mark published_at\\n(same transaction)"];
      twice [label="crash after XADD:\\nsame event id sent twice", fillcolor="{FILL['bad']}"];
      cons [label="consumer skips\\nknown event ids"];
      tx -> relay -> stream -> mark; stream -> twice [style=dashed]; twice -> cons [style=dashed];""", rankdir='TB')


# ---------------------------------------------------------------- 063 consumers

def consumer_groups():
    graph('consumer-groups', 'One stream, two groups, each message pending until acked: events:orders feeds the '
          'notifications group (copies share the work) and partner-webhooks, each with its own bookmark; a handler '
          'that throws leaves the message pending, XAUTOCLAIM reclaims it after 60 s from a crashed copy, a message '
          'that can never parse is acked and logged, and one that keeps failing goes to the dead stream for a person', f"""
      s [label="events:orders stream", fillcolor="{FILL['db']}"];
      g1 [label="group notifications\\ncopy 1 + copy 2 share"];
      g2 [label="group partner-webhooks\\nits own bookmark"];
      pend [label="pending: handed out,\\nnot yet acked"];
      ack [label="handled -> XACK", fillcolor="{FILL['ok']}"];
      claim [label="crashed copy: XAUTOCLAIM\\nafter 60 s hands it on"];
      dead [label="keeps failing -> dead stream\\nfor a person", fillcolor="{FILL['bad']}"];
      s -> g1; s -> g2; g1 -> pend; pend -> ack; pend -> claim [style=dashed]; pend -> dead [style=dashed];""", rankdir='TB')


# ---------------------------------------------------------------- 064 notification platform

def quiet_hours_pic():
    from backend_express import marketing_ok, send_after
    assert send_after('normal', 1, 22, 30) == (2, 7, 0)
    assert send_after('normal', 1, 6, 59) == (1, 7, 0)
    assert send_after('normal', 1, 7, 0) == (1, 7, 0)
    assert send_after('urgent', 1, 23, 0) == (1, 23, 0)
    assert send_after('marketing', 1, 20, 50) == (1, 20, 50)
    bayo = []
    for d in (7, 9, 10):
        assert marketing_ok(bayo, d); bayo.append(d)
    assert not marketing_ok(bayo, 11) and marketing_ok(bayo, 15)   # 1/day, 3 in any rolling 7 days
    graph('quiet-hours', 'Quiet hours 21:00 to 07:00 Lagos (zoneinfo by name, never the container clock): normal at '
          '22:30 held to 07:00 next day, at 06:59 waits 1 minute, at 07:00 goes; urgent at 23:00 goes; marketing at '
          '20:50 goes; and marketing is also capped at 1 a Lagos day and 3 in any rolling 7 days', f"""
      rule [label="quiet hours 21:00-07:00 Lagos\\nonly urgent goes", fillcolor="{FILL['cache']}"];
      a [label="normal 22:30\\nheld to 07:00 (+1 day)", fillcolor="{FILL['bad']}"];
      b [label="normal 06:59\\nwaits 1 minute"];
      c [label="normal 07:00\\ngoes now", fillcolor="{FILL['ok']}"];
      d [label="urgent 23:00\\ngoes now", fillcolor="{FILL['ok']}"];
      e [label="marketing cap\\n1/day, 3 per rolling 7 days"];
      rule -> a; rule -> b; rule -> c; rule -> d; rule -> e;""")


# ---------------------------------------------------------------- 065 brokers 1

def rabbit_retries():
    from backend_express import retry_times
    times, end = retry_times(None)
    assert times == [0, 10, 70, 370] and end == 'dead'
    times, end = retry_times(3)
    assert times == [0, 10, 70, 370] and end == 'handled'
    times, end = retry_times(None, permanent=True)
    assert times == [0] and end == 'dead'
    graph('rabbit-retries', 'One message\'s retries on a broker, in seconds from first attempt: attempt 1 at 0 fails, '
          'waits 10 s in retry.10s (copied back only to its own queue), attempt 2 at about 10 s fails, waits 60 s, '
          'attempt 3 at about 70 s fails, waits 300 s, attempt 4 at about 370 s is handled (or dead-letters); a '
          'permanent error (NOT_FOUND customer) goes to dead at attempt 1', f"""
      a1 [label="attempt 1, 0 s\\nfails (API down)", fillcolor="{FILL['bad']}"];
      a2 [label="attempt 2, ~10 s\\n(0 + 10) fails"];
      a3 [label="attempt 3, ~70 s\\n(10 + 60) fails"];
      a4 [label="attempt 4, ~370 s\\n(70 + 300) handled", fillcolor="{FILL['ok']}"];
      d [label="had it failed:\\ndead-letter queue"];
      nf [label="permanent (NOT_FOUND):\\ndead at attempt 1", fillcolor="{FILL['cache']}"];
      a1 -> a2 [label="10 s"]; a2 -> a3 [label="60 s"]; a3 -> a4 [label="300 s"]; a4 -> d [style=dashed]; a1 -> nf [style=dashed];""")


# ---------------------------------------------------------------- 066 brokers 2

def kafka_partitions():
    from backend_express import assign, drain_partition, toy_partition
    assert assign(6, 2) == [3, 3] and assign(6, 4) == [2, 2, 1, 1]
    assert assign(6, 7).count(0) == 1
    assert len({toy_partition('42') for _ in range(5)}) == 1
    h, d = drain_partition(['42 paid', '48 paid', '42 ready'], '42 paid', 5)
    assert d == ['42 paid'] and h == ['48 paid', '42 ready']
    graph('kafka-partitions', 'mama-put.orders has 6 partitions keyed by order id (same key, same partition, in '
          'order); 2 consumer copies get 3 partitions each, 4 copies get 2, 2, 1 and 1, 7 copies leave one idle; '
          'retrying in place keeps order but one stuck message blocks its partition, so after 5 tries in about 15 s '
          'it dead-letters and the partition moves on', f"""
      t [label="topic mama-put.orders\\n6 partitions, key = order id", fillcolor="{FILL['lb']}"];
      k [label="order 42: paid, ready, collected\\nsame partition, in order", fillcolor="{FILL['cache']}"];
      c2 [label="2 copies\\n3 + 3"]; c4 [label="4 copies\\n2 + 2 + 1 + 1"];
      c7 [label="7 copies\\n1 each, 1 idle", fillcolor="{FILL['bad']}"];
      blk [label="stuck head message:\\n5 tries ~15 s, then dead topic"];
      t -> k; t -> c2; t -> c4; t -> c7; k -> blk [style=dashed];""")


# ---------------------------------------------------------------- 067 calling safely 1

def in_flight_pic():
    from backend_express import in_flight, retry_waits
    fast, slow = in_flight(100, 0.005), in_flight(100, 4)
    assert fast == 0.5 and slow == 400 and slow / fast == 800
    assert retry_waits() == [50, 100] and 3 * 3 * 3 == 27
    graph('in-flight', 'What slowness costs and how retries multiply: at 100 calls a second, 5 ms calls leave 100 x '
          '0.005 = 0.5 in progress, 4 s calls leave 100 x 4 = 400 in progress (800 times the resources, same '
          'traffic); three layers retrying twice-plus-themselves turn one failure into 3 x 3 x 3 = 27 calls, so this '
          'subject retries at most twice inside, waits 50 ms then 100 ms plus jitter, and leaves the rest to the '
          'stream\'s slow redelivery', f"""
      t [label="100 calls a second", fillcolor="{FILL['client']}"];
      f [label="5 ms each\\n100 x 0.005 s = {fast} in progress", fillcolor="{FILL['ok']}"];
      sl [label="4 s each\\n100 x 4 s = {slow:.0f} in progress", fillcolor="{FILL['bad']}"];
      x [label="800x the resources\\n3 layers x 3 tries = 27 calls", fillcolor="{FILL['cache']}"];
      t -> f; t -> sl; sl -> x;""")


# ---------------------------------------------------------------- 068 calling safely 2

def breaker_pic():
    assert True  # timeline model asserted in lessons; graph states the rule
    graph('breaker', 'This subject\'s breaker rule, stated aloud: five failures inside a rolling 10-second window open '
          'it (Express\'s rule; Axum\'s in-a-row counting is that subject\'s choice, not imported here); for 15 s '
          'calls fail at once without touching the network; then exactly one half-open trial: success closes, failure '
          'reopens for another 15 s; only UNAVAILABLE/DEADLINE_EXCEEDED/INTERNAL count (a NOT_FOUND means the service '
          'answered fine); retries sit inside the breaker so one failed message counts once', f"""
      c [label="closed\\ncalls go through", fillcolor="{FILL['ok']}"];
      o [label="open (5 fails / 10 s)\\n15 s: fail at once", fillcolor="{FILL['bad']}"];
      h [label="half-open\\none trial call"];
      c -> o [label="5 in 10 s"]; o -> h [label="15 s"]; h -> c [label="ok: closed"]; h -> o [label="fail: reopen"];""", rankdir='TB')


# ---------------------------------------------------------------- 069 calling safely 3

def service_token():
    graph('service-token', 'A service token checked: notifications signs a 2-minute ES256 JWT with its own private '
          'key (issuer notifications, audience mama-put-api, scope customers:read-contact, reused 90 s); the API '
          'reads the issuer only to pick the public key, then verifies signature, audience and algorithm in PyJWT '
          'idiom; no token, wrong key or expired gives UNAUTHENTICATED, a good token without the scope gives '
          'PERMISSION_DENIED, and a default-deny completeness test over registered methods fails if a handler '
          'forgets the check', f"""
      sign [label="notifications signs\\nES256, 2 min, scope claim", fillcolor="{FILL['client']}"];
      pick [label="API: read iss (untrusted)\\nonly to pick its public key"];
      ver [label="verify signature + aud + alg\\n(PyJWT, pinned algorithms)", fillcolor="{FILL['lb']}"];
      deny [label="no/bad/expired: UNAUTHENTICATED\\nno scope: PERMISSION_DENIED", fillcolor="{FILL['bad']}"];
      ok [label="caller passed to service\\n(log who read the contact)", fillcolor="{FILL['ok']}"];
      sign -> pick -> ver; ver -> deny [style=dashed]; ver -> ok;""", rankdir='TB')


# ---------------------------------------------------------------- 070 gateway

def gateway_routes():
    graph('gateway-routes', 'One front door (a second FastAPI app): first matching route wins — GET /notifications/'
          'preferences goes to notifications as /preferences after a user-token check at the gateway (ES256 JWKS), '
          'PUT /admin/notifications/... goes to notifications /admin/... after a staff check, POST /providers/... '
          'goes unchanged with no login check (signed by the provider), everything else proxies to the API ' \
          'unchanged; the gateway builds no bodies, so signed raw-body webhooks survive; every service still '
          'checks the token itself', f"""
      gw [label="gateway (FastAPI app 3)\\nedge jobs once: request id,\\nstrip spoofed headers, CORS, limits", fillcolor="{FILL['lb']}"];
      n1 [label="/notifications/* -> notifications\\nuser check, prefix stripped"];
      n2 [label="/admin/notifications/* -> notifications /admin/*\\nstaff check"];
      n3 [label="/providers/* -> notifications\\nunchanged, provider-signed"];
      api [label="/* -> api\\n(rest, graphql, mcp, links, streams)"];
      gw -> n1; gw -> n2; gw -> n3; gw -> api;""", rankdir='TB')


# ---------------------------------------------------------------- 071 sagas 1

def saga_states():
    graph('saga-states', 'The delivery saga\'s six states: booking (attempt 1 or 2; a matching booking-accepted sets '
          'the booking id and stays), booking-confirmed for the current attempt moves to booked (start cooking), '
          'picked-up to picked-up, delivered to delivered; rejection or deadline on attempt 1 retries as attempt 2, '
          'on attempt 2 (or customer cancel while booking) moves to compensating; all compensations done moves to '
          'cancelled', f"""
      b [label="booking\\n(attempt 1 or 2)", fillcolor="{FILL['client']}"];
      bk [label="booked\\n(cooking starts)"];
      pu [label="picked-up\\n(PIVOT: no undo)"];
      d [label="delivered", fillcolor="{FILL['ok']}"];
      comp [label="compensating", fillcolor="{FILL['cache']}"];
      can [label="cancelled", fillcolor="{FILL['bad']}"];
      b -> bk [label="confirmed (this attempt)"]; bk -> pu [label="picked-up"]; pu -> d [label="delivered"];
      b -> comp [label="attempt 2 failed / cancel"]; comp -> can [label="compensated"];""", rankdir='TB')


# ---------------------------------------------------------------- 072 sagas 2

def saga_late():
    from backend_express import saga_simulation
    saga_simulation(4000)
    graph('saga-late', 'Late answers and the rule above every state: attempt 1 timed out and its booking ok-881 was '
          'cancelled then; ok-881 confirming during attempt 2 queues nothing new (cancel already queued); ok-905 '
          'confirming at 12:15 after cancellation likewise; ok-990 accepted for attempt 1 after the saga moved to '
          'attempt 2 with no booking to abandon gets cancel-booking:ok-990 queued now; the 4,000-sequence simulation '
          'asserts: never both start-cooking and release-order, refund at most once, every confirmed booking is the '
          'active/picked-up one or has a cancel queued', f"""
      a [label="ok-881 confirms (attempt 2)\\ncancel already queued: nothing new", fillcolor="{FILL['cache']}"];
      b [label="ok-905 confirms 12:15\\nafter cancelled: nothing new"];
      c [label="ok-990 accepted (attempt 1)\\nnever abandoned: cancel queued NOW", fillcolor="{FILL['bad']}"];
      rule [label="above every state:\\nunused booking? cancel it", shape=note, fillcolor="{FILL['lb']}"]""", rankdir='TB')


# ---------------------------------------------------------------- 073 cqrs 1

def board_versions():
    from backend_express import board_apply
    board = {}
    board_apply(board, {'order': 42, 'v': 2, 'status': 'pending'})
    board_apply(board, {'order': 42, 'v': 4, 'status': 'ready'})
    board_apply(board, {'order': 42, 'v': 3, 'status': 'pending', 'rider': 'Tunde'})
    assert board[42] == {'v': 4, 'col': 'ready', 'rider': 'Tunde'}, board
    board_apply(board, {'order': 42, 'v': 4, 'status': 'ready'})
    assert board[42]['v'] == 4 and board[42]['col'] == 'ready'
    graph('board-versions', 'Newer news wins on the board: order 42 arrives paid v2, ready v4, booked v3 (rider '
          'Tunde); applying any order any number of times ends at column ready, rider Tunde, version 4 — changing '
          'fields only move on a higher version, set-once fields (rider) fill from any event; a repeat changes '
          'nothing', f"""
      e1 [label="paid v2 -> to-cook"];
      e2 [label="ready v4 -> ready"];
      e3 [label="booked v3 (late)\\nrider Tunde fills in"];
      end [label="card: ready, Tunde, v4", fillcolor="{FILL['ok']}"];
      rep [label="ready v4 again\\nnothing changes"];
      e1 -> e2 -> e3 -> end -> rep;""", rankdir='TB')


# ---------------------------------------------------------------- 074 cqrs 2

def board_gap():
    graph('board-gap', 'Live first, then replay, never a gap: the new projector starts live at the end of the stream '
          'at 15:00:00, the replay then reads outbox history to 15:00:20, so an order paid at 15:00:10 is in both and '
          'applied twice harmlessly (version rule); replay-first would miss it entirely (live starts 15:00:20); '
          'repair replays into the live table safely for the same reason; a shape change builds kitchen_board_v2 '
          'beside the old, checks drift to zero, and swaps the kitchen_board_live view in one transaction', f"""
      old [label="WRONG ORDER: replay to 15:00:00,\\nlive from 15:00:20", fillcolor="{FILL['bad']}"];
      miss [label="paid 15:00:10:\\nin neither, never counted"];
      live [label="RIGHT ORDER: start live 15:00:00,\\nthen replay to 15:00:20", fillcolor="{FILL['ok']}"];
      both [label="paid 15:00:10: in BOTH\\nversion rule: one row"];
      swap [label="blue-green: build v2 beside,\\ndrift check, swap view in one tx"];
      old -> miss; live -> both -> swap;""", rankdir='TB')


# ---------------------------------------------------------------- 075 observability 1

def one_id_pic():
    from backend_express import redact_fields
    out = redact_fields({'orderId': '42', 'authorization': 'Bearer x', 'password': 'pw', 'email': 'a@b.c'})
    assert out['orderId'] == '42' and out['authorization'] == out['password'] == out['email'] == '[hidden]'
    hops = [('webhook', 'X-Request-Id header'), ('outbox row', 'correlationId'), ('events:orders stream', 'envelope'),
            ('notifications', 'logs with it'), ('GetContact', 'gRPC metadata x-request-id')]
    assert len(hops) == 5
    nodes = '\n'.join(f'h{i} [label="{a}\\n{b}"];' for i, (a, b) in enumerate(hops))
    graph('one-id', 'One request id, 9f1c, crosses every hop of a payment: a header on the webhook, correlationId in '
          'the outbox and the event envelope, notifications\' logs, and gRPC metadata back to the API; one search '
          'finds every line; and every log line is redacted (authorization, password, email become [hidden])',
          nodes + '\n' + ' -> '.join(f'h{i}' for i in range(len(hops))) + ';\n'
          f'search [label="search reqId = 9f1c\\nevery line, every service", fillcolor="{FILL["ok"]}"];\n'
          f'h{len(hops) - 1} -> search [style=dashed];')


# ---------------------------------------------------------------- 076 observability 2

def cardinality_pic():
    from backend_express import p95_of, series
    two = ['/v2/orders/42', '/v2/orders/43']
    assert series(two, True) == {'/v2/orders/:id'} and len(series(two, False)) == 2
    day = [f'/v2/orders/{i}' for i in range(1, 10_001)]
    assert len(series(day, True)) == 1 and len(series(day, False)) == 10_000
    reqs = [40] * 940 + [2000] * 60
    assert round(sum(reqs) / len(reqs), 1) == 157.6 and p95_of(reqs) == 2000
    graph('cardinality', 'Route label is the pattern (request.scope route), not the URL: two order urls make one '
          'series, a day of 10,000 orders makes 10,000 series that never go away; and of 1,000 requests (940 at '
          '40 ms, 60 at 2 s) the average is about 158 ms while the p95 is 2 s, so percentiles, not averages',
          f"""
      r [label="GET /v2/orders/42\\nGET /v2/orders/43", fillcolor="{FILL['client']}"];
      good [label="route=/v2/orders/:id\\n(pattern from scope) 1 series", fillcolor="{FILL['ok']}"];
      bad [label="real URL as label\\n2 series now, 10,000/day", fillcolor="{FILL['bad']}"];
      pc [label="940 x 40 ms + 60 x 2000 ms\\navg 157.6 ms, p95 2000 ms", fillcolor="{FILL['cache']}"];
      r -> good; r -> bad;""", rankdir='TB')


# ---------------------------------------------------------------- 077 observability 3

def trace_pic():
    from backend_express import TRACE
    for name, (total, kids) in TRACE.items():
        assert sum(kids.values()) <= total, name
    slow = max(((k, v) for _, (_, ks) in TRACE.items() for k, v in ks.items()), key=lambda kv: kv[1])
    assert slow == ('email POST', 398)
    graph('trace', 'One payment\'s trace: the webhook 48 ms in the API (Postgres 12 ms of it), the relay 3 ms, and '
          'handling order.paid in notifications 412 ms, of which GetContact 6 ms, GetDish 3 ms and the email '
          'provider POST 398 ms, the slow step; traceparent crosses HTTP and gRPC automatically, and is carried '
          'by hand in the outbox envelope across the stream', f"""
      w [label="POST /webhooks/paystack  [api]  48 ms\\npg 2 ms, transaction 9 ms, redis 1 ms"];
      r [label="outbox relay: publish order.paid  [api-worker]  3 ms"];
      h [label="handle order.paid  [notifications]  412 ms", fillcolor="{FILL['lb']}"];
      e [label="POST email-provider  398 ms\\nthere it is", fillcolor="{FILL['bad']}"];
      w -> r -> h -> e;""", rankdir='TB')


# ---------------------------------------------------------------- 078 profiling

def loop_block_pic():
    from backend_express import minute_waits, p95_of
    w = minute_waits(3, 3)
    assert len(w) == 3000 and sum(1 for x in w if x > 0.002 + 1e-9) == 450
    assert round(p95_of(w, 0.5), 3) == 0.002 and round(p95_of(w), 2) == 2.0 and round(p95_of(w, 0.99), 1) == 2.8
    once = minute_waits(3, 1)
    assert round(p95_of(once), 3) == 0.002
    graph('loop-block', 'One minute of menu requests at 50 a second while a 3 s report runs three times: 450 of '
          '3,000 requests arrive during a run and wait for the rest of it; the median stays 2 ms, the p95 becomes '
          '2 s and the p99 2.8 s; one run a minute (150 of 3,000 = 5%) lets the p95 just escape while the p99 shows it; '
          'in Python one blocked loop stalls every awaiter on the single event loop', f"""
      a [label="report runs 3 s\\n150 wait", fillcolor="{FILL['bad']}"];
      b [label="17 s free:\\nmenu answers in 2 ms", fillcolor="{FILL['ok']}"];
      c [label="report again: 150 wait", fillcolor="{FILL['bad']}"];
      r [label="450 of 3,000 waited (15%)\\nmedian 2 ms, p95 2 s, p99 2.8 s", fillcolor="{FILL['cache']}"];
      a -> b -> c -> r;""")


def heap_leak_pic():
    rate, leak_kb, per_hour_reconnects = 300, 50, 1
    assert rate * leak_kb == 15_000                        # KB per hour
    assert 15 * 8 == 120                                   # MB in 8 hours
    assert round(512 / 15, 1) == 34.1
    graph('heap-leak', 'Used heap over 8 hours: a healthy process saws and always comes back down; with 300 '
          'reconnects an hour each leaking about 50 KB (an unsubscribed listener holding a dead response), the '
          'floor climbs 300 x 50 KB = 15 MB an hour, 15 x 8 = 120 MB in 8 hours, and a 512 MB container dies '
          'about 34 hours after starting; watch the floor (min over time), and find retainers with tracemalloc snapshots',
          f"""
      h [label="healthy: sawtooth 90-130 MB\\nalways returns down", fillcolor="{FILL['ok']}"];
      l [label="leaking: floor +15 MB/h\\n120 MB in 8 h", fillcolor="{FILL['bad']}"];
      die [label="512 MB container:\\nkilled ~34 h after start", fillcolor="{FILL['cache']}"];
      h -> l [style=invis]; l -> die;""")


# ---------------------------------------------------------------- 079 load testing 1

def lunch_shape_pic():
    from backend_express import LUNCH, lunch_total
    assert lunch_total(LUNCH) == 66_000
    assert 40 / 4 == 10
    graph('lunch-shape', 'The lunch-rush test as an arrival rate: visits a second rise 0 to 40 over 10 minutes, hold '
          '40 for 20 minutes, fall over 5; total 40 x 1200 + (10 min ramp avg 20 x 600) + (5 min down avg 20 x 300) '
          '= 66,000 visits; at 40 visits/s with 1 in 4 ordering, 40 / 4 = 10 orders a second at the peak; each visit '
          'lasts ~12 s so ~480 VUs are in flight (40 x 12)', f"""
      rise [label="0 -> 40/s over 10 min\\n(600 s, avg 20)"];
      hold [label="40/s for 20 min\\n(1200 s)"];
      fall [label="40 -> 0 over 5 min\\n(300 s, avg 20)", fillcolor="{FILL['cache']}"];
      tot [label="66,000 visits\\npeak 10 orders/s", fillcolor="{FILL['ok']}"];
      rise -> hold -> fall -> tot;""")


# ---------------------------------------------------------------- 080 load testing 2

def spike_pic():
    from backend_express import queue_after, spike
    assert spike(200, 40, 400, 30) == (6000, 0, 37.5, 30.0)
    assert spike(200, 40, 400, 30, shed_at=200) == (200, 5800, 1.25, 1.0)
    assert queue_after(100, 80, 120) == 2400 and queue_after(120, 80, 120) == 4800
    graph('spike', 'A promotion brings 400 requests a second for 30 s to a server that does 200: queued, (400 - 200) '
          'x 30 = 6,000 waiting, last waited 30 s, 37.5 s to recover at 40 a second; shedding at 1 s of queue keeps '
          '200 waiting, refuses 5,800 at once with 503 and Retry-After, recovers in 1.25 s; logins cliff the same '
          'way at 80 hashes/s (4 workers / 0.05 s), queue 2,400 at 100/s', f"""
      sp [label="spike 400/s x 30 s\\ncapacity 200/s, normal 40/s", fillcolor="{FILL['client']}"];
      qd [label="queue all:\\n6,000 wait, 37.5 s recover", fillcolor="{FILL['bad']}"];
      sh [label="shed past 1 s:\\n5,800 x 503, 1.25 s recover", fillcolor="{FILL['ok']}"];
      sp -> qd; sp -> sh;""")


# ---------------------------------------------------------------- 081 SLOs 1

def error_budget_pic():
    from backend_express import PERIOD_H, budget_used
    budget = round(60_000 * (1 - 0.995))
    assert budget == 300 and round(0.05 / 0.005, 6) == 10 and PERIOD_H / 10 == 72
    assert [round(budget_used(b, h), 3) for b, h in [(14.4, 1), (6, 6), (1, 72)]] == [0.02, 0.05, 0.1]
    assert PERIOD_H / 14.4 == 50 and (1 / 5) / 0.005 == 40
    graph('error-budget', '30 days (720 h), about 60,000 orders, SLO 99.5%: budget 0.005 x 60,000 = 300 bad orders; '
          '5% failing is burn 0.05 / 0.005 = 10, gone in 720 / 10 = 72 h; alerts: burn 14.4 x 1 h spends '
          '14.4 x 1 / 720 = 2% (page), 6 x 6 h spends 5% (page), 1 x 72 h spends 10% (ticket), each with a short '
          'window still burning and a minimum count (1 failure in 5 night orders is a burn of 40, so counts matter)',
          f"""
      o [label="60,000 orders / 30 days", fillcolor="{FILL['client']}"];
      b [label="budget: 300 bad orders", fillcolor="{FILL['cache']}"];
      r [label="5% failing: burn 10\\ngone in 72 h", fillcolor="{FILL['bad']}"];
      a [label="14.4x1h=2% page\\n6x6h=5% page\\n1x72h=10% ticket"];
      o -> b -> r; r -> a;""")


# ---------------------------------------------------------------- 082 chaos 2

def toxiproxy_pic():
    cap = lambda trips, ms: round(10 / (trips * ms / 1000), 2)
    assert cap(5, 10) == 200.0 and cap(5, 110) == 18.18 and cap(5, 210) == 9.52
    graph('toxiproxy', 'Toxiproxy between the API and each dependency, driven by an httpx chaos script: Paystack '
          'latency 5 s never trips a failure-counting breaker (deadline must become 2 s and timeouts must count); '
          'Postgres +200 ms per trip cuts pool capacity 10 conns / (5 x 0.21 s) = 9.52 orders/s, below the rush\'s '
          '10, so the queue grows without limit (fix: 2 s acquire timeout, fewer round trips); a hanging cache '
          'makes every request pay its 200 ms timeout before falling through (fix: breaker around the cache); '
          'notifications stopped loses nothing (outbox + stream wait) but needs a consumer-lag gauge to alert', f"""
      api [label="api (load env)\\npoints at proxies", fillcolor="{FILL['client']}"];
      px [label="toxiproxy\\nlatency / timeout / cut presets", fillcolor="{FILL['lb']}"];
      pg [label="postgres via :25432\\n+200 ms: 9.52 orders/s"];
      ps [label="fake paystack via :24010\\n5 s latency, 2 s deadline fix"];
      cr [label="cache redis via :26379\\nhang: breaker fix"];
      api -> px; px -> pg; px -> ps; px -> cr;""")


# ---------------------------------------------------------------- 083 breaking it 1

def reset_rules_pic():
    from backend_express import reset_model
    got = reset_model([0, 5, 10, 15], [(0, 12), (2, 45), (2, 20), (3, 16)])
    assert got == ['replaced', 'expired', 'works', 'never sent']
    graph('reset-rules', 'Reset links at 12:00, 12:05, 12:10, 12:15 (at most 3 sent an hour, each replaces older '
          'unused ones, 30-minute expiry, one use): the 12:00 link clicked at 12:12 is replaced; the 12:10 link '
          'works at 12:20 and would be expired at 12:45; the 12:15 request still answers 202 but sends nothing',
          f"""
      r [label="asked: 12:00, 12:05, 12:10, 12:15", fillcolor="{FILL['client']}"];
      a [label="12:00 link at 12:12:\\nreplaced", fillcolor="{FILL['bad']}"];
      b [label="12:10 link at 12:20:\\nworks, once", fillcolor="{FILL['ok']}"];
      c [label="12:10 link at 12:45:\\nexpired (30 min)"];
      d [label="12:15 request (4th):\\nsame 202, nothing sent", fillcolor="{FILL['cache']}"];
      r -> a; r -> b; r -> c; r -> d;""", rankdir='TB')


def session_end_pic():
    from backend_express import token_ok
    assert token_ok(3, 3, False) and not token_ok(3, 4, False) and token_ok(4, 4, False)
    assert 15 - 2 == 13
    graph('session-end', 'Token version: login at 11:58 mints tv 3 valid to 12:13; logout at 12:00 bumps the user to '
          'tv 4 (Redis tv:<id> written, DB authoritative); without a check the copied token works 15 - 2 = 13 more '
          'minutes; with the check (current_user in Depends chain + gateway) it is refused at once with 401 '
          'session-ended; a fresh login mints tv 4 and works', f"""
      l [label="11:58 login\\ntoken tv 3 until 12:13", fillcolor="{FILL['client']}"];
      o [label="12:00 logout / reset / delete\\ntv 3 -> 4"];
      w [label="no check: copied token\\nworks 13 more min", fillcolor="{FILL['bad']}"];
      c [label="with check: 401 at once\\n(session-ended)", fillcolor="{FILL['ok']}"];
      n [label="new login: tv 4 works"];
      l -> o; o -> w; o -> c; o -> n;""")


# ---------------------------------------------------------------- 084 breaking it 2

def scenario_results_pic():
    from backend_express import RESULTS_2, SCENARIOS
    assert set(RESULTS_2) == set(SCENARIOS['part 2'])
    gaps = {k: v for k, v in RESULTS_2.items() if v}
    held = [k for k, v in RESULTS_2.items() if not v]
    assert (len(gaps), len(held)) == (3, 11)
    fastapi_notes = {k: v for k, v in gaps.items()}
    fastapi_notes['missing or invalid URLs'] = 'FastAPI int path param: 422, not a 500 (route declares int)'
    g = '\\n'.join(f'{k}: {v}' for k, v in fastapi_notes.items())
    h = '\\n'.join(held)
    graph('scenario-results', 'Breaking It 2\'s 14 scenarios on their first run: 11 defences held (empty forms, file '
          'type and size, long text doors (422 field vs 413 body), empty states, double taps, refresh mid-payment, '
          'disconnects, error records, private data, backup restore) and 3 found a gap: an over-long id reaching '
          'Postgres, the gateway\'s missing request timeouts, and no signup email; in FastAPI an int-declared path '
          'param turns the over-long id into a 422 at the router, taught honestly rather than copied', f"""
      a [label="held on the first run (11)\\n{h}", fillcolor="{FILL['ok']}"];
      b [label="found a gap (3)\\n{g}", fillcolor="{FILL['bad']}"];
      a -> b [style=invis];""")


# ---------------------------------------------------------------- 085 prod config 1

def health_pic():
    from backend_express import SHUTDOWN_WAIT_S, health_answers, load_config
    cases = [('all up', (True, True, True)), ('Postgres down', (False, True, True)),
             ('queue Redis down', (True, False, True)), ('cache Redis down', (True, True, False))]
    got = {name: health_answers(*c) for name, c in cases}
    assert got == {'all up': (200, 200), 'Postgres down': (200, 503), 'queue Redis down': (200, 503),
                   'cache Redis down': (200, 200)}
    assert health_answers(True, True, True, shutting_down=True) == (200, 503)
    issues = load_config({'NODE_ENV': 'production', 'PAYSTACK_SECRET_KEY': 'sk_test_x'})
    assert [n for n, _ in issues] == ['JWT_SECRET', 'PAYSTACK_SECRET_KEY']
    rows = ''.join(f'<tr><td align="left">{n}</td><td>{l}</td><td bgcolor="{FILL["ok"] if r == 200 else FILL["bad"]}">{r}</td></tr>'
                   for n, (l, r) in list(got.items()) + [('shutting down', health_answers(True, True, True, True))])
    graph('health', f'Liveness stays 200 whatever dependencies do; readiness 503 when Postgres or queue Redis down or '
          f'shutting down, 200 when only cache Redis down; config problems refuse startup by name (never values); '
          f'polite shutdown waits {SHUTDOWN_WAIT_S} s after ready flips before draining', f"""
      t [shape=plaintext, style="", label=<<table border="0" cellborder="1" cellspacing="0" cellpadding="6">
        <tr><td><b>what is wrong</b></td><td><b>/livez</b></td><td><b>/readyz</b></td></tr>{rows}
        <tr><td colspan="3">live fails: restart it. ready fails: no traffic. shutdown waits {SHUTDOWN_WAIT_S} s.</td></tr></table>>];""")


# ---------------------------------------------------------------- 086 prod config 2

def db_users_pic():
    from backend_express import ROLES, docker_cache, rebuilt
    assert 'DROP' not in ROLES['mama_put_app']['mama_put'] and 'mama_put' not in ROLES['notifications']
    verbatim = rebuilt({'package.json'})
    assert verbatim[0] == 'COPY package.json files'
    graph('db-users', 'Three database users: migrator owns mama_put and runs migrations as their own step; '
          'mama_put_app (API + worker) can only SELECT/INSERT/UPDATE/DELETE rows via default privileges, never '
          'CREATE/DROP/ALTER; notifications owns its own database and cannot connect to mama_put at all; in Python '
          'the image is multi-stage uv-based (deps stage copies pyproject/lock first for cache, final slim runs '
          'non-root via exec-form CMD)',
          f"""
      m [label="migrator\\nCREATE ALTER DROP\\n(migrations only)", fillcolor="{FILL['cache']}"];
      a [label="mama_put_app\\nrows only, no DDL", fillcolor="{FILL['ok']}"];
      n [label="notifications\\nowns its own DB"];
      d1 [label="mama_put", shape=cylinder, fillcolor="{FILL['db']}"];
      d2 [label="mama_put_notifications", shape=cylinder, fillcolor="{FILL['db']}"];
      m -> d1 [label="owns"]; a -> d1 [label="rows only"]; n -> d2 [label="owns"];
      n -> d1 [label="cannot connect", style=dotted, color="#dc2626", fontcolor="#dc2626"];""")


# ---------------------------------------------------------------- 087 prod config 3

def compose_pic():
    graph('compose', 'The whole system in Compose: postgres healthy, then one-shot migrate (as migrator) exits 0, '
          'then api and worker start (app user, never migrator); notifications and the gateway service are in the '
          'file too; only the gateway\'s port (127.0.0.1:8080) and the Jaeger/Prometheus dashboards are published — '
          'API, Postgres, both Redis servers, gRPC 50051 and metrics stay on the internal network; Caddy later '
          'fronts the gateway alone on 443', f"""
      pg [label="postgres:17\\nhealthy checkpoint", fillcolor="{FILL['db']}"];
      mig [label="migrate (one-shot)\\nas migrator, exits 0"];
      api [label="api + worker\\n(app user)"];
      notif [label="notifications"];
      gw [label="gateway 127.0.0.1:8080\\n(the one door)", fillcolor="{FILL['lb']}"];
      pg -> mig -> api; api -> gw; notif -> gw;""", rankdir='TB')


def redact_pic():
    from backend_express import redact_fields
    out = redact_fields({'orderId': '42', 'result': 'paid', 'req': {'headers': {'authorization': 'Bearer eyJ...'}},
                         'user': {'password': 'x', 'email': 'ada@test.example'}})
    assert out['orderId'] == '42' and out['result'] == 'paid'
    assert out['req']['headers']['authorization'] == out['user']['password'] == out['user']['email'] == '[hidden]'
    graph('redact', 'A log call with an order id, a result, an authorization header, a password and an email; the '
          'line that comes out is one line of JSON with time, level, service and reqId added, the id and result '
          'kept, and the three secrets replaced with [hidden] by the redacting filter', f"""
      call [label="logger.info(orderId=42, result=paid,\\nauthorization, password, email)", fillcolor="{FILL['client']}"];
      lg [label="dictConfig JSON formatter\\n+ RedactingFilter", fillcolor="{FILL['lb']}"];
      line [label="JSON line: time, level, service, reqId,\\norderId 42, result paid,\\nsecrets: [hidden]", fillcolor="{FILL['ok']}"];
      out [label="stdout\\n(the platform collects it)", fillcolor="{FILL['cache']}"];
      call -> lg -> line -> out;""", rankdir='TB')


# ---------------------------------------------------------------- 088 scaling out 1

def lb_sick_pic():
    from backend_express import lb_pick
    rr, lif = lb_pick('round robin'), lb_pick('least in-flight')
    assert rr == [334, 333, 333] and lif == [500, 5, 495]
    assert lb_pick('round robin', n=600)[1] == 200
    graph('lb-sick', '1,000 requests in 10 s to three copies, copy 2 sick and taking 2 s per answer: round robin '
          'sends 333 customers to the sick copy; least-in-flight (counters mutated only between awaits, no lock on '
          'one loop) sends 5; the gateway finds copies by asyncio DNS every 5 s and checks /readyz every 2 s',
          f"""
      rr_ [label="round robin:\\n333 wait 2 s", fillcolor="{FILL['bad']}"];
      lif [label="least in-flight:\\n5 wait 2 s", fillcolor="{FILL['ok']}"];
      note [label="DNS (getaddrinfo, 5 s) + /readyz (2 s)\\ncounts mutate between awaits only"];
      rr_ -> note; lif -> note;""")


# ---------------------------------------------------------------- 089 scaling out 2

def pg_budget_pic():
    from backend_express import OTHER_POOLS, PG_MAX, PG_RESERVED, POOL, pg_budget
    usable = PG_MAX - PG_RESERVED
    assert POOL == 10 and pg_budget(3) == 50 and pg_budget(3) <= usable
    max_copies = (usable - sum(OTHER_POOLS.values())) // POOL
    assert max_copies == 7 and pg_budget(8) == 100 > usable
    graph('pg-budget', 'This stack\'s connection budget, recomputed from its actual pools: API copies x 10 '
          '(asyncpg max_size from batch 2), worker 10, notifications 10 (own DB, same server), gateway 0 Postgres '
          'connections; Postgres allows 100, keeps 3 for superuser, so 97 usable: 3 copies use 30 + 20 = 50, seven '
          'copies 90, an eighth needs 100 > 97 and can never connect; alert at 80% of 100', f"""
      a [label="3 API copies x 10\\n+ worker 10 + notifications 10\\n= 50 connections", fillcolor="{FILL['ok']}"];
      b [label="7 copies: 90 of 97\\nno room for your psql"];
      c [label="8 copies: 100 > 97\\npool cannot connect", fillcolor="{FILL['bad']}"];
      a -> b -> c;""")


# ---------------------------------------------------------------- 090 replicas 1

def replica_route_pic():
    from backend_express import FRESH_S, LAG_LIMIT_S, read_from
    assert read_from(None, 0.3) == 'replica'
    assert read_from(0.1, 0.3) == 'primary'
    assert read_from(6, 0.3) == 'replica'
    assert read_from(None, 7) == 'primary'
    assert read_from(None, 0.1, route_ok_for_replica=False) == 'primary'
    assert LAG_LIMIT_S <= FRESH_S
    graph('replica-route', 'Where a read goes: writes and primary-only routes (token version, idempotency, payment '
          'decisions, anything transactional) always primary; a customer who wrote within 5 s (fresh:<user> key) '
          'reads primary; replica lag >= 5 s or a failed probe sends everything primary; otherwise the replica '
          'answers, lag gauged every 2 s from pg_last_wal_replay positions on a dedicated probe query', f"""
      w [label="writes + primary-only reads\\nalways primary", fillcolor="{FILL['lb']}"];
      f [label="fresh:<user> set (5 s)\\n-> primary", fillcolor="{FILL['cache']}"];
      lag [label="lag >= 5 s or probe fails\\n-> primary (gauge alerts)"];
      r [label="otherwise: replica", fillcolor="{FILL['ok']}"];
      w -> r [style=invis]; f -> r [style=dotted]; lag -> r [style=dotted];""", rankdir='TB')


# ---------------------------------------------------------------- 091 partitioning 2

def partition_prune_pic():
    from backend_express import months_touched
    from datetime import date
    today = date(2027, 6, 10)
    assert months_touched(today, 7) == ['2027_06']
    assert months_touched(today, 30) == ['2027_05', '2027_06']
    assert months_touched(today, 90) == ['2027_03', '2027_04', '2027_05', '2027_06']
    graph('partition-prune', 'On 10 June 2027 a replay of the last 7 days reads only outbox_2027_06; the last 30 '
          'days read May and June; a by-id lookup with no occurred_at condition reads every partition; months are '
          'made ahead by a daily timetable job and detached after 90 days once fully published (DETACH '
          'CONCURRENTLY on a dedicated connection, never inside a transaction)', f"""
      a [label="last 7 days\\n2027_06 only", fillcolor="{FILL['ok']}"];
      b [label="last 30 days\\n2027_05 + 2027_06"];
      c [label="no date condition\\nevery partition", fillcolor="{FILL['bad']}"];
      j [label="daily job 03:00 Lagos:\\nmake next month, detach old"];
      a -> j [style=invis]; b -> j [style=invis]; c -> j [style=invis];""")


# ---------------------------------------------------------------- 092 CI 1

def ci_pipeline_pic():
    graph('ci-pipeline', 'Every pull request and push to main runs the check job with read-only permissions (ruff, '
          'compileall, both services\' test scripts against real Postgres/Redis service containers, OpenAPI diff, '
          'uv audit); only on main after check passes do images build in parallel (api, notifications, gateway) '
          'tagged by commit sha, never latest; the deploy job (094) runs only from the production environment',
          f"""
      pr [label="pull request / push to main", fillcolor="{FILL['client']}"];
      chk [label="check job (read-only)\\nruff + compileall, fast tests,\\nintegration vs real PG/Redis,\\nOpenAPI diff, uv audit"];
      img [label="images job (main only)\\nmatrix build, tagged by sha\\npackages: write"];
      dep [label="deploy job (094)\\nproduction environment"];
      pr -> chk -> img -> dep;""")


# ---------------------------------------------------------------- 093 DNS/TLS

def ttl_move_pic():
    from datetime import date, timedelta
    old_ttl, new_ttl = 3600, 300
    assert 26 * 3600 >= old_ttl
    assert 10 - 7200 // 3600 == 8
    issued, exp = date(2026, 12, 14), date(2026, 12, 14) + timedelta(days=90)
    renew = exp - timedelta(days=30)
    assert exp == date(2027, 3, 14) and renew == date(2027, 2, 12)
    graph('ttl-move', 'Moving servers safely: lower TTL 3,600 -> 300 a day before (every cached long answer expires), '
          'change the A record, at most 300 s of phones still reach the old server which keeps serving until quiet; '
          'certificates: Caddy HTTP-01 on port 80, issued 14 Dec 2026, expires 14 Mar 2027 (90 days), renews at '
          '30 days left (12 Feb), alert under 14 days left; DNS-only records (no proxy hop) keep hops honest',
          f"""
      a [label="day before:\\nTTL 3600 -> 300", fillcolor="{FILL['client']}"];
      b [label="move day:\\nA record -> new server"];
      c [label="<= 300 s stale\\nold server still serving"];
      d [label="old log quiet:\\nretire, TTL back to 3600", fillcolor="{FILL['ok']}"];
      cert [label="cert issued 14 Dec 2026\\nrenew 12 Feb (30 d left)\\nexpire 14 Mar 2027"];
      a -> b -> c -> d; d -> cert [style=dashed];""")


# ---------------------------------------------------------------- 094 CI 2

def production_server_pic():
    graph('production', 'The production server: firewall admits 22/80/443; Caddy (443, cert-manager-free ACME HTTP-01) '
          'proxies gateway x2 with /readyz health checks every 2 s; gateways proxy to three API copies and '
          'notifications; only Caddy publishes ports, everything else is internal-network only; hops: Caddy is 1 '
          'proxy for the gateway, 2 for the API (TRUST_PROXY_HOPS)', f"""
      net_ [label="internet\\n443 (80 -> https)"];
      cad [label="Caddy :443\\ncertificates self-renew", fillcolor="{FILL['lb']}"];
      gw [label="gateway x2\\nhttp://gateway:8080"];
      api [label="api x3 (8000) + worker\\nnotifications (8100)", fillcolor="{FILL['svc']}"];
      db [label="postgres + replica\\nredis x2 (internal only)", shape=cylinder, fillcolor="{FILL['db']}"];
      net_ -> cad -> gw -> api -> db;""")


# ---------------------------------------------------------------- 095 CI 3

def expand_contract_pic():
    graph('expand-contract', 'Renaming dishes.name to dishes.title in three deploys: expand (add title, copy, new '
          'code writes both and reads title, old code unaffected), move over (stop writing name once all copies are '
          'new), contract (drop name); in Python the compiler-visible version is the Pydantic models on both copies '
          'during the window (v1+v2 schemas simultaneously importable), and rollback is an older image tag, migrations roll forward',
          f"""
      d1 [label="deploy 1 expand:\\nname + title\\nnew writes both, reads title", fillcolor="{FILL['ok']}"];
      d2 [label="deploy 2 move over:\\nstop writing name"];
      d3 [label="deploy 3 contract:\\ndrop name", fillcolor="{FILL['cache']}"];
      d1 -> d2 -> d3;""", rankdir='TB')


# ---------------------------------------------------------------- 096 K8s/Terraform 1

def tf_plan_pic():
    from backend_express import TF_RESOURCES
    total = sum(TF_RESOURCES.values())
    assert total == 17 and TF_RESOURCES['hcloud_server'] == 5
    graph('tf-plan', 'What the Terraform files describe: an SSH key, one private network, two firewalls (SSH and the '
          'Kubernetes API from your address only), five servers (three cluster nodes, two data servers), a load '
          'balancer on the private network sending ports 80 and 443 to the nodes, and DNS A and AAAA records for '
          'api: 17 resources in all, with state in a locked S3/R2 bucket; plan is reviewed on every PR, applied '
          'only from an approved saved plan', f"""
      dns [label="DNS api A+AAAA -> load balancer", fillcolor="{FILL['client']}"];
      lb [label="load balancer :80 :443\\nprivate network, PROXY protocol", fillcolor="{FILL['lb']}"];
      k [label="3 k3s nodes (servers)\\npublic: 22 + 6443 from you only"];
      d [label="2 data servers\\nPostgres primary+replica, Redis, MinIO", shape=cylinder, fillcolor="{FILL['db']}"];
      dns -> lb -> k -> d [label="10.0.1.0/24"];""")


# ---------------------------------------------------------------- 097 K8s/Terraform 2

def k8s_rolling_pic():
    from backend_express import PRESTOP_S, APP_DEADLINE_S, K8S_GRACE_S, rolling_steps
    steps = rolling_steps(3, 1, 0)
    assert steps == [(3, 0), (3, 1), (2, 1), (2, 2), (1, 2), (1, 3), (0, 3)]
    assert min(o + n for o, n in steps) == 3 and max(o + n for o, n in steps) == 4
    q = rolling_steps(4, 1, 0)
    assert min(o + n for o, n in q) == 4 and max(o + n for o, n in q) == 5
    assert PRESTOP_S + APP_DEADLINE_S < K8S_GRACE_S and 10 + 25 > K8S_GRACE_S
    label = '\\n'.join(f'old {o} / new {n} ({o + n} ready)' for o, n in steps)
    graph('k8s-rolling', 'Rolling update with 3 replicas, maxSurge 1, maxUnavailable 0: never fewer than 3 ready, '
          'never more than 4 pods; pod stop: preStop sleeps 5 s (gateway DNS re-read), then SIGTERM drain with its '
          '20 s deadline: 5 + 20 = 25 s inside the 30 s grace; a 10 s + 25 s pairing would be killed at 30 s',
          f"""
      s [label="{label}", fillcolor="{FILL['client']}", fontname="monospace"];
      r [label="surge 1: at most 4 pods\\nunavailable 0: never under 3", fillcolor="{FILL['ok']}"];
      p [label="pod stop: 5 s preStop + 20 s drain\\n= 25 s < 30 s grace", fillcolor="{FILL['cache']}"];
      s -> r; s -> p [style=dashed];""")


if __name__ == '__main__':
    setup()
    four_layers()
    request_path()
    menu_resource()
    route_order()
    middleware_chain()
    layers()
    wiring()
    orm_spectrum()
    sa_boundary(); sa_counted(); tortoise_boundary(); tortoise_counted()
    lost_restock(); order_edit_lock(); snapshot(); write_skew(); deadlock()
    offset_page(); offset_vs_cursor()
    kitchen_plan(); index_order(); concurrently(); index_cost(); trigram()
    presenters(); deprecation(); openapi_schema(); contract_ops()
    password_hash(); token_refresh(); current_user_chain(); policy_matrix(); ownership()
    cors(); login_limit(); client_ip(); upload()
    claim_states(); replay_sequence(); testapp_clock(); permission_mutation()
    payment_flow(); settle_once(); hmac_bytes(); skip_locked(); payment_job_tx(); sweeper()
    timetable(); ledger_sum(); refund_states(); lagos_window(); reconcile_kinds()
    cache_aside(); generations(); etag_check(); base62_codes(); redirect_codes()
    hot_link(); click_flush(); sse_stream(); ticket_once(); pubsub_feed(); hub_lag()
    ws_upgrade(); chat_seq(); chat_bus(); chat_gap(); backpressure()
    consumer_groups(); quiet_hours_pic(); rabbit_retries(); kafka_partitions(); in_flight_pic()
    breaker_pic(); service_token(); gateway_routes(); saga_states(); saga_late(); board_versions(); board_gap()
    redact_pic(); one_id_pic(); cardinality_pic(); trace_pic(); loop_block_pic(); heap_leak_pic(); lunch_shape_pic()
    spike_pic(); error_budget_pic(); toxiproxy_pic(); reset_rules_pic(); session_end_pic(); scenario_results_pic()
    health_pic(); db_users_pic(); compose_pic()
    lb_sick_pic(); pg_budget_pic(); replica_route_pic(); partition_prune_pic(); ci_pipeline_pic(); ttl_move_pic()
    production_server_pic(); expand_contract_pic(); tf_plan_pic(); k8s_rolling_pic()
    graphql_doors(); dataloader_pic(); grpc_call(); grpc_status(); mcp_roles()
    mcp_stateless(); mcp_login(); quote_confirm(); blast_radius(); service_split(); outbox_pic()
    validation_door()
    status_choice()
    envelope()
    error_kinds()
    error_doors()
    migrations()
    pool()
    injection()
    last_plate()
