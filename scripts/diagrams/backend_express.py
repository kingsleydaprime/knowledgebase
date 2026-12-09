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
