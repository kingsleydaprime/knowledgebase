"""Draw the pictures for the Axum subject (backend/frameworks/axum) as small SVG files.

    python3 scripts/diagrams/backend_axum.py      # run from the vault root

Output: backend/images/ax-*.svg. Where a picture makes a claim the lesson also makes (which route an
exact path beats, what status a wrong method gets, which layer a request reaches first, which way the
feature arrows point), the claim is worked out here by a tiny model and asserted before anything is
drawn, so a picture can't disagree with its lesson.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from svgkit import FONT, INK, flowchart, save_dot  # noqa: E402
from backend_networking import FILL  # noqa: E402

OUT = os.path.join('backend', 'images')
ORANGE_EDGE = '#d97706'
RED = '#dc2626'


def graph(name, title, body, rankdir='LR', extra=''):
    src = (f'digraph {{ bgcolor="white"; pad=0.25; rankdir={rankdir}; nodesep=0.35; ranksep=0.45; {extra}\n'
           f'node [fontname="{FONT}", fontsize=13, shape=box, style="rounded,filled", fillcolor="{FILL["svc"]}", '
           f'color="{INK}", penwidth=1.3, margin="0.15,0.07"];\n'
           f'edge [fontname="{FONT}", fontsize=11, color="{INK}", fontcolor="#374151", arrowsize=0.8];\n'
           f'{body}\n}}')
    save_dot(src, 'ax-' + name + '.svg', title, OUT)


# ---------------------------------------------------------------- 001 set-up

def setup():
    flowchart([('Rust 1.85 or newer, with rustup (rustup.rs)', 'fixed'),
               ('check: rustc --version and cargo --version print versions', 'prog'),
               ('VS Code with the rust-analyzer extension, and curl in a terminal', 'fixed'),
               ('mama-put/: cargo new mama-put (Cargo.toml, src/main.rs, a git repo)', 'data'),
               ('check: cargo run prints Hello, world! and cargo check is quiet', 'prog'),
               ('Docker (or Podman), and the PostgreSQL 18 image (needed from Data with PostgreSQL 1)', 'fixed'),
               ('check: docker run hello-world, then psql --version', 'prog')],
              'ax-setup.svg',
              'Setting up for Axum: Rust and a check that it runs, an editor and curl, the mama-put project, '
              'a check that it builds, then Docker and PostgreSQL with a check of their own', OUT)


# ---------------------------------------------------------------- 002 first server

LAYERS = ['your handlers', 'AXUM', 'TOWER', 'HYPER', 'TOKIO']


def four_layers():
    assert LAYERS == ['your handlers', 'AXUM', 'TOWER', 'HYPER', 'TOKIO'], LAYERS
    graph('four-layers', 'The stack under every Axum app, top to bottom: your handlers, then Axum (routing and '
          'extractors), Tower (the Service trait and middleware), hyper (HTTP itself) and Tokio (the async '
          'runtime, sockets and timers)', f'''
      h [label="your handlers\\nthe menu, orders, payments...", fillcolor="{FILL['ok']}"];
      a [label="AXUM\\nrouting, extractors, return values into responses"];
      t [label="TOWER\\nthe Service trait; middleware"];
      hy [label="HYPER\\nHTTP/1.1 and HTTP/2, bytes in and out"];
      to [label="TOKIO\\nasync runtime: sockets, timers, tasks on a few threads"];
      h -> a -> t -> hy -> to;''', rankdir='TB')


def route_status(method, path, routes):
    """Tiny model of the router in Your First Axum Server: routes maps path -> allowed methods."""
    if path not in routes:
        return 404, None
    if method not in routes[path]:
        return 405, ', '.join(sorted(list(routes[path]) + (['HEAD'] if 'GET' in routes[path] else [])))
    return 200, routes[path][method]


def request_path():
    routes = {'/': {'GET': 'open'}, '/menu': {'GET': 'menu'}}
    assert route_status('GET', '/menu', routes) == (200, 'menu')
    assert route_status('POST', '/', routes)[0] == 405
    assert route_status('GET', '/nope', routes)[0] == 404
    code, allow = route_status('POST', '/', routes)
    assert allow == 'GET, HEAD', allow
    graph('request-path', 'One request, GET /menu: curl connects to the Tokio listener, hyper turns bytes into '
          'a request, the Axum router matches GET /menu, your handler returns a value that becomes the '
          'response; an unknown path is 404 and a known path with the wrong method is 405 with an allow header', f'''
      curl [label="1. curl\\nGET /menu", fillcolor="{FILL['client']}"];
      lis [label="2. TcpListener accepts\\nhyper reads the request"];
      rtr [label="3. Router matches\\nGET /menu -> menu()", fillcolor="{FILL['lb']}"];
      h [label="4. your async fn\\nreturns a value"];
      resp [label="5. IntoResponse: status, headers, body\\nback to curl as bytes", fillcolor="{FILL['ok']}"];
      miss [label="path unknown: 404\\npath known, method wrong: 405 + allow: GET,HEAD", fillcolor="{FILL['bad']}"];
      curl -> lis -> rtr -> h -> resp;
      rtr -> miss [style=dashed, color="{RED}", fontcolor="{RED}", label="otherwise"];''')


# ---------------------------------------------------------------- 003 routing and extractors

def pick_route(path, patterns):
    """Exact written paths beat captures, whatever order they were added in (Routing and Extractors)."""
    def matches(pat):
        ps, qs = pat.strip('/').split('/'), path.strip('/').split('/')
        return len(ps) == len(qs) and all(p.startswith('{') or p == q for p, q in zip(ps, qs))
    found = [p for p in patterns if matches(p)]
    exact = [p for p in found if '{' not in p]
    return exact[0] if exact else (found[0] if found else None)


def extractor_model(path_id, body):
    """What the extractors in Routing and Extractors do before a handler runs."""
    try:
        dish_id = int(path_id)
    except ValueError:
        return ('rejection', 400, f'Cannot parse `{path_id}` to a `u64`')
    if not isinstance(body, dict) or 'priceNaira' not in body:
        return ('rejection', 422, 'missing field priceNaira')
    return ('handler', 200, dish_id)


def extractor_door():
    pats = ['/menu/{id}', '/menu/specials', '/menu']
    assert pick_route('/menu/specials', pats) == '/menu/specials'
    assert pick_route('/menu/2', pats) == '/menu/{id}'
    assert extractor_model('abc', {'priceNaira': 1500})[1] == 400
    assert extractor_model('2', {'name': 'Beans'})[1] == 422
    assert extractor_model('2', {'priceNaira': 1500}) == ('handler', 200, 2)
    graph('extractor-door', 'Extractors at the door: Path turns abc into a 400 before list_dishes-style handlers '
          'run, a body missing priceNaira is a 422 rejection, and only a request that parses reaches your '
          'handler with typed values; /menu/specials also wins over /menu/{id} because an exact path beats a capture', f'''
      req [label="GET /menu/abc\\nPOST /menu (no price)", fillcolor="{FILL['client']}"];
      ex [label="extractors\\nPath<u64>, Query, Json<NewDish>", fillcolor="{FILL['lb']}"];
      bad [label="rejection before the handler\\n400 bad path, 422 bad body", fillcolor="{FILL['bad']}"];
      h [label="your handler\\nid is already a u64, body already a struct", fillcolor="{FILL['ok']}"];
      prec [label="/menu/specials beats /menu/{{id}}\\nan exact path wins over a capture", fillcolor="{FILL['cache']}"];
      req -> ex;
      ex -> bad [label="can't parse"];
      ex -> h [label="parses"];
      req -> prec [style=dashed, color="{ORANGE_EDGE}", label="GET /menu/specials"];''')


def shared_menu():
    dishes = ['Jollof rice']
    # Two requests at once, but each takes the lock inside the store and drops the guard on return:
    # the second add happens strictly after the first, so nothing is lost.
    for name in ['Beans and plantain', 'Egusi soup']:
        dishes.append(name)
    assert dishes == ['Jollof rice', 'Beans and plantain', 'Egusi soup']
    graph('shared-menu', 'One menu, many requests: State hands every handler a clone of the same Arc, the '
          'Mutex inside lets one request at a time reach the Vec, and the guard unlocks itself when it goes '
          'out of scope at the end of the function', f'''
      s1 [label="handler 1\\nState(Arc<Mutex<Menu>>)", fillcolor="{FILL['client']}"];
      s2 [label="handler 2, another thread\\nState(Arc<Mutex<Menu>>)", fillcolor="{FILL['client']}"];
      arc [label="Arc\\ncloning adds an owner, not a copy"];
      lock [label="Mutex<Menu>\\nlock() waits your turn, guard unlocks on Drop", fillcolor="{FILL['lb']}"];
      menu [label="Menu\\nVec<Dish> behind the lock", fillcolor="{FILL['ok']}"];
      s1 -> arc; s2 -> arc; arc -> lock -> menu [label="one at a time"];''')


# ---------------------------------------------------------------- 004 middleware

def enter_order(added):
    """The last .layer added is the outermost, so a request reaches it first."""
    return list(reversed(added))


def panic_outcome(enter_first_to_last):
    """Logger outside the panic catcher: the 500 is logged. Catcher outside: the logger never sees it."""
    log_at = enter_first_to_last.index('log_requests')
    catch_at = enter_first_to_last.index('CatchPanicLayer')
    return 'logged 500' if log_at < catch_at else 'not logged'


def middleware_chain():
    added = ['CatchPanicLayer', 'TimeoutLayer', 'log_requests']
    enter = enter_order(added)
    assert enter == ['log_requests', 'TimeoutLayer', 'CatchPanicLayer'], enter
    assert panic_outcome(enter) == 'logged 500'
    graph('middleware-chain', 'The chain in Middleware: a request reaches log_requests first (the last layer '
          'added is the outermost), then the timeout, then CatchPanicLayer, then the router; kitchen_only '
          'guards only the write routes, and the response travels back out through every layer', f'''
      req [label="POST /menu with X-Staff-Key", fillcolor="{FILL['client']}"];
      log [label="log_requests (outermost)\\ncopies method and path first"];
      to [label="TimeoutLayer\\n10 seconds"];
      cp [label="CatchPanicLayer\\na panic becomes a 500"];
      rtr [label="router\\npublic routes + kitchen routes", fillcolor="{FILL['lb']}"];
      k [label="kitchen_only (route_layer)\\nwrites only, matched routes only"];
      h [label="add_dish\\n201 Created", fillcolor="{FILL['ok']}"];
      e401 [label="401 kitchen staff only\\n(handler never runs)", fillcolor="{FILL['bad']}"];
      req -> log -> to -> cp -> rtr -> k -> h;
      k -> e401 [label="wrong key", color="{RED}", fontcolor="{RED}"];
      h -> log [style=dashed, color="{ORANGE_EDGE}", label="response back out: status in hand"];''', rankdir='TB')


def middleware_order():
    good = enter_order(['CatchPanicLayer', 'TimeoutLayer', 'log_requests'])
    swapped = enter_order(['TimeoutLayer', 'log_requests', 'CatchPanicLayer'])
    assert panic_outcome(good) == 'logged 500'
    assert panic_outcome(swapped) == 'not logged'
    graph('middleware-order', 'Order is behaviour: logger outside the panic catcher logs the 500; with the '
          'catcher outside, the panic flies straight past the logger, its after-code never runs, and the one '
          'request you most needed to see is not in the log', f'''
      subgraph cluster_r {{ label="... CatchPanicLayer, then log_requests last (outermost)"; fontname="{FONT}"; fontsize=13; color="#059669";
        r1 [label="log_requests"]; r2 [label="handler panics", fillcolor="{FILL['bad']}"];
        r3 [label="500 sent, and logged", fillcolor="{FILL['ok']}"];
        r1 -> r2 -> r3 [label="caught inside the logger"]; }}
      subgraph cluster_w {{ label="... log_requests, then CatchPanicLayer last (outermost)"; fontname="{FONT}"; fontsize=13; color="{RED}";
        w1 [label="CatchPanicLayer"]; w2 [label="log_requests"];
        w3 [label="after-code skipped\\nno log line at all", fillcolor="{FILL['bad']}"];
        w1 -> w2 -> w3 [label="flies past the logger"]; }}''', rankdir='TB')


# ---------------------------------------------------------------- 005 structuring

ARROWS = {'handlers': ['service', 'model'], 'service': ['store', 'model'],
          'store': ['model'], 'model': [], 'lib': ['handlers', 'service']}


def feature_shape():
    def reaches(a, b, seen=None):
        seen = seen or set()
        if a == b:
            return True
        if a in seen:
            return False
        seen.add(a)
        return any(reaches(n, b, seen) for n in ARROWS.get(a, []))
    assert reaches('handlers', 'store') and reaches('service', 'model')
    assert not reaches('store', 'service') and not reaches('model', 'handlers')
    graph('feature-shape', 'One feature, four files with one job each: handlers speak HTTP and call the service, '
          'the service holds Mama Put rules and calls the store, the store keeps and finds data, and the model '
          'types are shared; menu/mod.rs re-exports only the front-counter names (the router, Dish, NewDish, '
          'MenuService, MenuError)', f'''
      h [label="menu/handlers.rs\\nHTTP in, HTTP out, status codes", fillcolor="{FILL['client']}"];
      s [label="menu/service.rs\\nMama's rules, plain values, MenuError"];
      st [label="menu/store.rs\\nkeeps and finds dishes; the Mutex lives here", fillcolor="{FILL['db']}"];
      m [label="menu/model.rs\\nDish, NewDish, DishChanges", fillcolor="{FILL['cache']}"];
      mod [label="menu/mod.rs\\nthe front counter: pub use only", fillcolor="{FILL['lb']}"];
      h -> s -> st;
      s -> m; st -> m; h -> m;
      mod -> h [style=dashed, color="{ORANGE_EDGE}", label="offers router, Dish, MenuService..."];''')


# ---------------------------------------------------------------- 006 state and DI

APPSTATE = {'menu': 'MenuService', 'orders': 'OrderService', 'clock': 'Clock'}


def app_state():
    # FromRef: a handler asking for State<MenuService> gets the menu field of the one AppState.
    def resolve(requested):
        for field, ty in APPSTATE.items():
            if ty == requested:
                return f'AppState.{field}'
        return None
    assert resolve('MenuService') == 'AppState.menu'
    assert resolve('OrderService') == 'AppState.orders'
    assert resolve('StaffKey') is None    # not in AppState; its middleware takes it separately
    graph('app-state', 'main is the composition root: it builds the memory stores, the Clock and the sample '
          'dishes, and hands them over as one AppState; each handler takes only the slice it needs with '
          'State<MenuService> or State<Clock> through FromRef, and a test builds an AppState with an empty '
          'or fake store instead', f'''
      main [label="main (composition root)\\nbuilds stores, Clock, sample dishes", fillcolor="{FILL['client']}"];
      state [label="AppState\\nmenu, orders, clock", fillcolor="{FILL['lb']}"];
      menu [label="State<MenuService>\\nFromRef slice"];
      ords [label="State<OrderService>\\nFromRef slice"];
      clock [label="State<Clock>\\nFromRef slice"];
      test [label="a test\\nAppState with an empty/fake store", fillcolor="{FILL['cache']}"];
      main -> state -> menu; state -> ords; state -> clock;
      test -> state [style=dashed, color="{ORANGE_EDGE}", label="same shape, nothing real"];''')


# ---------------------------------------------------------------- 007 validation 1

def camel_case(snake):
    out, upper = '', False
    for c in snake:
        if c == '_':
            upper = True
        elif upper:
            out += c.upper(); upper = False
        else:
            out += c
    return out


def validation_model(body):
    """ValidatedJson in Input Validation 1: strict fields first, then every value rule."""
    known = {'name', 'priceNaira', 'available', 'special'}
    unknown = [f for f in body if f not in known]
    if unknown:
        return ('refused', 400, f'unknown field `{unknown[0]}`')
    bad = []
    if not (1 <= len(body.get('name', '')) <= 80):
        bad.append((camel_case('name'), 'must be 1 to 80 characters'))
    if not (1 <= body.get('priceNaira', 0) <= 1_000_000):
        bad.append((camel_case('price_naira'), 'must be from ₦1 to ₦1,000,000'))
    if bad:
        return ('refused', 400, bad)
    return ('handler', 200, body)


def validation_door():
    assert camel_case('price_naira') == 'priceNaira'
    assert camel_case('dish_id') == 'dishId'
    assert validation_model({'prise': 1800})[1] == 400
    kind, _, bad = validation_model({'name': '', 'priceNaira': 0})
    assert kind == 'refused' and [f for f, _ in bad] == ['name', 'priceNaira'], bad
    assert validation_model({'name': 'Jollof rice', 'priceNaira': 1500})[0] == 'handler'
    graph('validation-door', 'ValidatedJson at the door: serde with deny_unknown_fields refuses a field nobody '
          'asked for (prise, or totalNaira on an order), then validator checks every value rule and reports '
          'every bad field at once, in camel case; only a body that passes both reaches the handler as a type '
          'that cannot exist otherwise', f'''
      req [label="POST /menu\\n{{\\"prise\\":1800}} or a bad price", fillcolor="{FILL['client']}"];
      ex [label="ValidatedJson<NewDish>\\nserde (deny_unknown_fields), then validate()", fillcolor="{FILL['lb']}"];
      bad [label="400 BadInput\\nboth fields named, camel case, sorted", fillcolor="{FILL['bad']}"];
      h [label="your handler\\nthe dish passed every rule", fillcolor="{FILL['ok']}"];
      req -> ex;
      ex -> bad [label="unknown field or bad value"];
      ex -> h [label="both checks pass"];''')


# ---------------------------------------------------------------- 008 validation 2

def door_or_service(name, quantity, body_bytes):
    """The line in Input Validation 2: the door checks the slip, the service checks the world."""
    if body_bytes > 16 * 1024:
        return ('door', 413, 'body too large')
    if not (1 <= len(name) <= 80):
        return ('door', 400, 'name length')
    if not (1 <= quantity <= 20):
        return ('door', 400, 'quantity range')
    if name.strip() == '':
        return ('service', 422, 'a dish needs a name')
    return ('service', 200, 'ok')


def door_vs_service():
    assert 16 * 1024 == 16384 and 2 * 1024 * 1024 == 2097152
    assert door_or_service('   ', 1, 300) == ('service', 422, 'a dish needs a name')
    assert door_or_service('Jollof', 21, 100)[1] == 400
    assert door_or_service('Jollof', 1, 20000)[1] == 413
    assert door_or_service('Jollof', 2, 300)[1] == 200
    graph('door-vs-service', 'Two layers of checks: the door (ValidatedJson, Path, Query, and the 16 KB body '
          'limit) refuses what the request alone shows is wrong with a 400 or 413, before any handler runs; '
          'the service refuses what needs the world (a name that is only spaces, a dish that is gone, the '
          'shop closed) with 404, 409 or 422, and it still checks its own rules because jobs and tests '
          'never pass through the door', f'''
      req [label="a request\\nbody, path, query, size", fillcolor="{FILL['client']}"];
      door [label="the door\\nValidatedJson, Path, Query, 16 KB limit", fillcolor="{FILL['lb']}"];
      d400 [label="400 or 413\\nfix your request", fillcolor="{FILL['bad']}"];
      svc [label="the service\\nMama's rules, against the world", fillcolor="{FILL['cache']}"];
      s422 [label="404, 409 or 422\\nMama said no", fillcolor="{FILL['bad']}"];
      ok [label="the handler's answer\\n201, 200...", fillcolor="{FILL['ok']}"];
      req -> door;
      door -> d400 [label="the slip is wrong"];
      door -> svc [label="the slip is fine"];
      svc -> s422 [label="the world says no"];
      svc -> ok [label="both say yes"];''')


# ---------------------------------------------------------------- 009 errors 1

ERR_MAP = {
    'MenuError::NotFound': (404, 'dish-not-found'), 'MenuError::NoName': (422, 'dish-needs-name'),
    'MenuError::BadPrice': (422, 'bad-price'), 'MenuError::HasOrders': (409, 'dish-has-orders'),
    'OrderError::ShopClosed': (409, 'shop-closed'), 'OrderError::BadQuantity': (422, 'bad-quantity'),
    'OrderError::NoSuchDish': (422, 'no-such-dish'), 'OrderError::DishUnavailable': (409, 'dish-unavailable'),
    'OrderError::NotFound': (404, 'order-not-found'), 'OrderError::BadStatusChange': (409, 'bad-status-change'),
    'JsonRejection::MissingJsonContentType': (415, 'not-json'),
    'JsonRejection::BytesRejection': (413, 'body-too-large'),
    'ValidationErrors': (400, 'invalid-fields'), 'PathRejection': (400, 'bad-path'),
    'QueryRejection': (400, 'bad-query'),
}


def error_chain():
    assert ERR_MAP['MenuError::NotFound'] == (404, 'dish-not-found')
    assert ERR_MAP['OrderError::ShopClosed'] == (409, 'shop-closed')
    assert ERR_MAP['JsonRejection::MissingJsonContentType'] == (415, 'not-json')
    assert ERR_MAP['JsonRejection::BytesRejection'] == (413, 'body-too-large')
    assert ERR_MAP['ValidationErrors'] == (400, 'invalid-fields')
    codes = [v[1] for v in ERR_MAP.values()]
    assert len(codes) == len(set(codes)), 'every error kind has its own code'
    graph('error-chain', 'One error type, converted into from every side: feature errors and extractor '
          'refusals become an ApiError with From, so ? does the converting; ApiError tucks itself into the '
          'response extensions, and the one write_problems middleware writes the RFC 9457 problem body; an '
          'internal error logs its real cause and shows the client only a fixed sentence', f'''
      feat [label="MenuError, OrderError\\nMama's rules, no HTTP in them", fillcolor="{FILL['client']}"];
      ext [label="extractor refusals\\nJson, Path, Query, ValidatedJson"];
      conv [label="From<...> for ApiError\\n? converts on the way out", fillcolor="{FILL['lb']}"];
      api [label="ApiError\\nstatus, code, title, detail, fields"];
      exts [label="response extensions\\nthe error rides out, unseen"];
      write [label="write_problems (one place)\\napplication/problem+json", fillcolor="{FILL['ok']}"];
      hid [label="ApiError::internal\\ncause to the log, fixed sentence to the client", fillcolor="{FILL['bad']}"];
      feat -> conv; ext -> conv; conv -> api -> exts -> write;
      api -> hid [style=dashed, color="{RED}", fontcolor="{RED}", label="nothing planned for"];''')


# ---------------------------------------------------------------- 010 errors 2

LAYERS_010 = ['SetRequestIdLayer', 'TraceLayer', 'PropagateRequestIdLayer', 'write_problems',
              'CatchPanicLayer', 'TimeoutLayer', 'DefaultBodyLimit']


def layer_stack():
    assert LAYERS_010 == ['SetRequestIdLayer', 'TraceLayer', 'PropagateRequestIdLayer', 'write_problems',
                          'CatchPanicLayer', 'TimeoutLayer', 'DefaultBodyLimit']
    # TraceLayer must sit inside SetRequestIdLayer, or the span is made before there is an ID to put in it.
    assert LAYERS_010.index('SetRequestIdLayer') < LAYERS_010.index('TraceLayer')
    # write_problems must sit outside CatchPanicLayer, or a panic flies past it unwritten.
    assert LAYERS_010.index('write_problems') < LAYERS_010.index('CatchPanicLayer')
    body = f'''
      setid [label="1. SetRequestIdLayer\\nmake an ID if the request has none", fillcolor="{FILL['client']}"];
      trace [label="2. TraceLayer\\nopens the span: method, path, request_id"];
      prop [label="3. PropagateRequestIdLayer\\nID onto the response headers"];
      wp [label="4. write_problems\\nevery error becomes a problem body", fillcolor="{FILL['lb']}"];
      cp [label="5. CatchPanicLayer\\na panic becomes ApiError::internal"];
      to [label="6. TimeoutLayer\\n10 seconds, then a 408 problem"];
      lim [label="7. DefaultBodyLimit\\n16 KB"];
      h [label="router, kitchen guard, handler\\nevery success in Data(...)", fillcolor="{FILL['ok']}"];
      setid -> trace -> prop -> wp -> cp -> to -> lim -> h;'''
    graph('layer-stack', 'The ServiceBuilder stack in Errors and Structured Responses 2, outermost first: the '
          'request ID is set, TraceLayer opens a span carrying it so every log line inside knows it, the ID '
          'is propagated to the response, write_problems writes every error body, then panics, timeouts and '
          'the body limit; ServiceBuilder reads top down, unlike a chain of .layer calls', body, rankdir='TB')


# ---------------------------------------------------------------- 011 postgres 1

SEED = [('Jollof rice', 1500, True, 40), ('Beans and plantain', 1200, True, 25),
        ('Egusi and pounded yam', 2500, False, 0)]


def migrations():
    files = ['0001_create_dishes.sql', '0002_create_orders.sql']
    assert files == sorted(files)
    assert [p for *_, p in SEED] == [40, 25, 0] and sum(p for *_, p in SEED) == 65
    applied = []
    for _ in range(2):                      # running twice: the second run applies nothing
        for f in files:
            if f not in applied:
                applied.append(f)
    assert applied == files
    graph('migrations', 'Migrations: numbered SQL files in git (0001 dishes, 0002 orders) run in order on every '
          'database and are recorded in _sqlx_migrations, so running again does nothing and editing a file '
          'that has run makes sqlx refuse; seed.sql is sample data run by hand, never a migration, because '
          'production must not get Mama\'s starting menu', f'''
      files [label="migrations/\\n0001 dishes, 0002 orders (checks, foreign key, index)", fillcolor="{FILL['client']}"];
      run [label="sqlx migrate run\\nor sqlx::migrate!() at start-up", fillcolor="{FILL['lb']}"];
      rec [label="_sqlx_migrations\\neach file once, checksum kept"];
      db [label="Postgres 18 in Docker\\nDATABASE_URL from .env (never in git)", fillcolor="{FILL['db']}"];
      seed [label="seed.sql, by hand, once\\n40 + 25 + 0 portions", fillcolor="{FILL['cache']}"];
      files -> run -> rec -> db;
      seed -> db [style=dashed, color="{ORANGE_EDGE}", label="sample data, not structure"];''')


# ---------------------------------------------------------------- 012 postgres 2

def coalesce_patch(dish, changes):
    """PATCH in one UPDATE: COALESCE($n, column) keeps the column when nothing was sent."""
    out = dict(dish)
    for col, val in changes.items():
        if val is not None:
            out[col] = val
    return out


def checked_query():
    dish = {'name': 'Jollof rice', 'price_naira': 1500, 'available': True}
    assert coalesce_patch(dish, {'price_naira': 1800}) == {'name': 'Jollof rice', 'price_naira': 1800, 'available': True}
    assert coalesce_patch(dish, {}) == dish
    sql = 'SELECT id, name FROM dishes WHERE name = $1'
    hostile = "x' OR '1'='1"
    assert hostile not in sql and '$1' in sql      # the value travels separately, never inside the SQL
    graph('checked-query', 'sqlx checking a query while compiling: query_as! sends the SQL to the real database '
          'at DATABASE_URL (migrations applied) and checks the tables, the column types against the struct '
          'and the argument types; at run time the value goes as a bind parameter ($1), so a name like '
          'x\' OR \'1\'=\'1 is compared as data and can never become SQL; building needs a database, or the '
          'saved checks from cargo sqlx prepare', f'''
      code [label="query_as!(Dish, \\"SELECT ... WHERE id = $1\\", id)", fillcolor="{FILL['client']}"];
      check [label="at compile time\\nSQL checked against the real schema", fillcolor="{FILL['lb']}"];
      nodb [label="no table? compile error\\nrelation \\"dishes\\" does not exist", fillcolor="{FILL['bad']}"];
      run [label="at run time\\n$1 sent as data, rows become Dish", fillcolor="{FILL['ok']}"];
      code -> check;
      check -> nodb [label="migrations not run"];
      check -> run [label="schema and types fit"];''')


# ---------------------------------------------------------------- 013 postgres 3

def last_plate(portions, attempts):
    """The guarded UPDATE, modelled: one row lock at a time, check and change in one statement."""
    won, left = 0, portions
    for qty in attempts:
        if left >= qty:
            left -= qty; won += 1
    return won, left


def last_plate_pic():
    assert last_plate(1, [1, 1]) == (1, 0)
    assert last_plate(5, [3, 3]) == (1, 2)
    assert last_plate(1, [1] * 10) == (1, 0)
    graph('last-plate', 'The last plate: Ada and Bayo both run the guarded UPDATE (portions_left >= quantity) '
          'in a transaction; Postgres locks the dish row for the first, the second waits, then re-checks the '
          'WHERE, finds 0 left and updates nothing, so exactly one gets an order and the other gets '
          'not-enough-portions; taking the plate and inserting the order commit together or not at all', f'''
      ada [label="Ada orders 1\\nbegins a transaction", fillcolor="{FILL['client']}"];
      bayo [label="Bayo orders 1, same moment\\nbegins a transaction", fillcolor="{FILL['client']}"];
      upd [label="UPDATE ... WHERE portions_left >= 1\\nthe dish row locked while it changes", fillcolor="{FILL['lb']}"];
      win [label="one update returns the price\\ninsert the order, commit", fillcolor="{FILL['ok']}"];
      lose [label="the other updates nothing\\nNone: roll back, 422 not-enough-portions", fillcolor="{FILL['bad']}"];
      ada -> upd; bayo -> upd; upd -> win; upd -> lose;''')


if __name__ == '__main__':
    setup()
    four_layers()
    request_path()
    extractor_door()
    shared_menu()
    middleware_chain()
    middleware_order()
    feature_shape()
    app_state()
    validation_door()
    door_vs_service()
    error_chain()
    layer_stack()
    migrations()
    checked_query()
    last_plate_pic()
    print('axum pictures done')
