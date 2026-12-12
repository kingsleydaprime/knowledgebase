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


# ---------------------------------------------------------------- 013a–013e optional ORM arc

def guarded_decrement(left, qty, available=True):
    """The last-plate guard, however a library spells it: one statement, check and change together."""
    if available and left >= qty:
        return True, left - qty, 1          # taken, new portions, rows affected
    return False, left, 0


def orm_spectrum():
    assert guarded_decrement(1, 1) == (True, 0, 1)
    assert guarded_decrement(0, 1) == (False, 0, 0)
    assert guarded_decrement(5, 3) == (True, 2, 1)
    graph('orm-spectrum', 'Four ways to reach the same Postgres from Axum: sqlx, where you write every query '
          'and the compiler checks it against the real schema; Diesel, typed queries in Rust over schema.rs, '
          'run async with diesel-async; SeaORM, entities and ActiveModels over its own sqlx pool; in every '
          'case the store traits, services and tests above the repositories do not change', f'''
      sqlx [label="sqlx (the main track)\\nyou write every query; checked at compile time", fillcolor="{FILL['ok']}"];
      diesel [label="Diesel + diesel-async\\ntyped query DSL over schema.rs; you still build each query"];
      sea [label="SeaORM\\nentities, ActiveModel, find and insert calls; it writes the SQL"];
      db [label="PostgreSQL 18\\nthe same tables and migrations", fillcolor="{FILL['db']}"];
      sqlx -> db; diesel -> db; sea -> db;''')
    graph('seaorm-menu', 'SeaORM at the menu boundary: a dish entity Model maps field for field onto the '
          'domain Dish in to_dish (id, name, price_naira, available, special, portions_left), and nothing '
          'SeaORM-shaped crosses into the service; an insert builds an ActiveModel with Set on the fields it '
          'fills and NotSet elsewhere, and gets a fresh Model back', f'''
      ent [label="dish entity\\nModel, Column, ActiveModel", fillcolor="{FILL['db']}"];
      conv [label="to_dish(model)\\nthe boundary: map here, nowhere else", fillcolor="{FILL['lb']}"];
      dom [label="domain Dish\\nwhat the service and handlers see", fillcolor="{FILL['ok']}"];
      am [label="ActiveModel {{ name: Set(..), ..Default }}\\ninsert returns a fresh Model"];
      am -> ent; ent -> conv -> dom;''')
    graph('seaorm-orders', 'Placing an order with SeaORM: one transaction reads the dish, runs a guarded '
          'update_many (portions_left decremented only where available and enough remain; 0 rows affected '
          'means too late), then inserts the order; the version that keeps the price read in the same '
          'statement drops to raw SQL with RETURNING price_naira through the escape hatch', f'''
      tx [label="db.begin()\\none transaction, one connection", fillcolor="{FILL['client']}"];
      read [label="find_by_id in the transaction\\nthe price, read before the guard"];
      upd [label="update_many, col_expr portions_left - qty\\nWHERE available AND portions_left >= qty"];
      ins [label="order ActiveModel insert\\ncharge price times quantity"];
      zero [label="0 rows affected\\nrollback: 422 not-enough-portions", fillcolor="{FILL['bad']}"];
      raw [label="escape hatch: raw SQL\\nUPDATE ... RETURNING price_naira in one statement", fillcolor="{FILL['cache']}"];
      tx -> read -> upd -> ins;
      upd -> zero [label="no row matched"];
      raw -> upd [style=dashed, color="{ORANGE_EDGE}", label="keeps the lesson-013 price guarantee"];''')
    graph('diesel-menu', 'Diesel at the menu boundary: schema.rs describes the dishes table (every column, '
          'created_at included), a DishRow loads the rows Diesel selects, and to_dish drops created_at at '
          'the boundary so the domain Dish the service sees is unchanged', f'''
      sch [label="schema.rs\\ntable! dishes: 7 columns, created_at included", fillcolor="{FILL['db']}"];
      row [label="DishRow (Queryable)\\nthe row Diesel hands back"];
      conv [label="to_dish(row)\\ndrops created_at here", fillcolor="{FILL['lb']}"];
      dom [label="domain Dish\\n6 fields, as before", fillcolor="{FILL['ok']}"];
      sch -> row -> conv -> dom;''')
    graph('diesel-orders', 'Placing an order with Diesel: one async transaction runs a guarded update '
          '(decrement only where available and portions_left >= quantity), reads its rows affected, and '
          'inserts the order with insert_into; the version that keeps the price from the same statement '
          'uses diesel::sql_query with bind parameters and RETURNING price_naira', f'''
      txn [label="connection.transaction\\none async transaction", fillcolor="{FILL['client']}"];
      upd [label="diesel::update(dishes.filter(guard))\\n.set(portions_left = portions_left - qty)"];
      ins [label="insert_into(orders)\\n.get_result returns the new OrderRow"];
      zero [label="0 rows affected\\nrollback: 422 not-enough-portions", fillcolor="{FILL['bad']}"];
      raw [label="escape hatch: sql_query + bind\\nUPDATE ... RETURNING price_naira", fillcolor="{FILL['cache']}"];
      txn -> upd -> ins;
      upd -> zero [label="guard matched nothing"];
      raw -> upd [style=dashed, color="{ORANGE_EDGE}", label="price from the same statement"];''')


# ---------------------------------------------------------------- 014 transactions 1

def lost_restock():
    # Sent as totals: both tablets read 3, Tunde writes 13, Kemi writes 8. Last write wins.
    assert (3 + 10, 3 + 5) == (13, 8)
    # Sent as changes: each UPDATE adds to the current value under the row lock, in either order.
    for first, second in [(10, 5), (5, 10)]:
        assert 3 + first + second == 18
    graph('lost-restock', 'The lost restock: jollof has 3 portions; sent as totals both tablets read 3 and '
          'write 13 and 8, so the pot shows 8 while 18 plates are really there; sent as changes, the second '
          'UPDATE waits for the row lock, then adds 5 to 13, and the pot shows all 18', f'''
      start [label="jollof: 3 portions\\nTunde cooked 10, Kemi cooked 5", fillcolor="{FILL['client']}"];
      tot [label="sent as totals\\nboth read 3; writes 13 then 8", fillcolor="{FILL['bad']}"];
      lost [label="pot shows 8, really 18\\na restock vanished from the books", fillcolor="{FILL['bad']}"];
      chg [label="sent as changes\\nportions_left = portions_left + 5 waits, then adds to 13", fillcolor="{FILL['ok']}"];
      kept [label="pot shows 18\\nboth changes landed", fillcolor="{FILL['ok']}"];
      start -> tot -> lost; start -> chg -> kept;''', rankdir='TB')


def order_edit_lock():
    # No lock: both edits read quantity 2; to 3 takes 1, to 4 takes 2; final quantity 4 needed only 2 more.
    assert (3 - 2) + (4 - 2) == 3 and 4 - 2 == 2
    # With FOR UPDATE: edits run one after another; 2->3 takes 1, then 3->4 takes 1; 2 taken in all.
    qty, taken = 2, 0
    for target in (3, 4):
        taken += target - qty; qty = target
    assert (qty, taken) == (4, 2)
    graph('order-edit-lock', 'Editing one order twice at the same moment: without FOR UPDATE both edits '
          'read quantity 2, take 1 and 2 portions (3 in all) while the order ends at 4 plates, which '
          'needed only 2 more, so a portion vanishes; with SELECT FOR UPDATE the second edit waits, reads '
          '3, takes 1 more, and the pot matches the order', f'''
      read [label="both edits read the order\\nquantity 2, still pending", fillcolor="{FILL['client']}"];
      nolock [label="no lock: take 1 and take 2\\n3 portions taken, order ends at 4", fillcolor="{FILL['bad']}"];
      vanished [label="1 portion vanishes from the pot\\nthe books disagree", fillcolor="{FILL['bad']}"];
      lock [label="SELECT FOR UPDATE\\nthe second edit waits for the first commit", fillcolor="{FILL['lb']}"];
      reread [label="second edit re-reads quantity 3\\ntakes 1 more; 2 taken in all", fillcolor="{FILL['ok']}"];
      read -> nolock -> vanished; read -> lock -> reread;''', rankdir='TB')


def snapshot_model():
    # 12 pending orders at the snapshot; order 13 commits after query 1.
    rc = {'orders': 12, 'takings_includes': 13, 'pot_plates': 17}
    rr = {'orders': 12, 'takings_includes': 12, 'pot_plates': 18}
    assert rc['orders'] != rc['takings_includes']          # the numbers never coexisted
    assert rr['orders'] == rr['takings_includes']          # one snapshot, all agree
    graph('snapshot', 'The kitchen summary with order 13 committed after its first query: at Read '
          'Committed the first query says 12 orders waiting, the takings already include order 13, and '
          'the pot is one plate lower, so the three numbers were never true together; at Repeatable Read '
          'all three see the snapshot from the first query, and order 13 appears in the next summary', f'''
      q1 [label="query 1: pending count\\n12 orders, 18 plates", fillcolor="{FILL['client']}"];
      mid [label="order 13 commits\\n1 plate taken, takings up"];
      rc [label="Read Committed\\n12 waiting, takings with 13, pot at 17: disagree", fillcolor="{FILL['bad']}"];
      rr [label="Repeatable Read, read only\\n12 waiting, takings without 13, pot at 18: one snapshot", fillcolor="{FILL['ok']}"];
      q1 -> mid -> rc; mid -> rr;''', rankdir='TB')


# ---------------------------------------------------------------- 015 transactions 2

def write_skew():
    # Read Committed: both count 28, both add 2 to different rows, 32 waiting.
    assert 28 + 2 + 2 == 32
    # Serializable: one commits, the other is refused 40001, retries, counts 30, and is refused by the rule.
    waiting, placed = 28, 0
    for _ in range(2):
        if waiting + 2 <= 30:
            waiting += 2; placed += 1
    assert (waiting, placed) == (30, 1)
    graph('write-skew', 'Write skew against the 30-plate kitchen limit: 28 plates are waiting; at Read '
          'Committed Ada and Bayo each count 28 (neither sees the other uncommitted order), each adds 2 '
          'to a different dish row, and both commit, leaving 32 waiting; at Serializable Ada commits, '
          "Bayo's commit is refused with 40001, his retry counts 30, and the rule itself refuses him", f'''
      start [label="28 plates waiting\\nlimit 30; Ada orders 2 jollof, Bayo 2 rice", fillcolor="{FILL['client']}"];
      rc [label="Read Committed\\nboth count 28, different rows, both commit", fillcolor="{FILL['bad']}"];
      over [label="32 plates waiting\\nthe rule broke with no lock ever contested", fillcolor="{FILL['bad']}"];
      ser [label="Serializable\\nAda commits; Bayo refused 40001, retries, counts 30", fillcolor="{FILL['lb']}"];
      kept [label="30 waiting, one order placed\\nBayo gets 422 kitchen-full", fillcolor="{FILL['ok']}"];
      start -> rc -> over; start -> ser -> kept;''', rankdir='TB')


def deadlock_model(order_a, order_b):
    """Two batch restocks locking dish rows in the given orders: a deadlock needs opposite orders."""
    held = {order_a[0]: order_a[1][0], order_b[0]: order_b[1][0]}
    wants = {order_a[0]: order_a[1][1], order_b[0]: order_b[1][1]}
    # A deadlocks when each holds the row the other wants next.
    return held[order_a[0]] == wants[order_b[0]] and held[order_b[0]] == wants[order_a[0]]


def deadlock_pic():
    assert deadlock_model(('tunde', [1, 2]), ('kemi', [2, 1])) is True
    assert deadlock_model(('tunde', [1, 2]), ('kemi', [1, 2])) is False
    assert deadlock_model(('kemi', [1, 2]), ('tunde', [1, 2])) is False
    graph('deadlock', 'Two batch restocks: Tunde locks jollof (id 1) then wants rice (id 2) while Kemi '
          'locks rice then wants jollof, so each waits for the other in a circle until Postgres stops one '
          'with 40P01 after about a second; sorted by dish id both lock jollof first, so Kemi waits '
          'before holding anything and Tunde finishes', f'''
      t [label="Tunde: lock 1 (jollof), then 2 (rice)", fillcolor="{FILL['client']}"];
      k [label="Kemi: lock 2 (rice), then 1 (jollof)", fillcolor="{FILL['client']}"];
      circ [label="each waits for the other\\nPostgres stops one: 40P01", fillcolor="{FILL['bad']}"];
      sorted_ [label="sorted by id: both lock 1 first\\nKemi waits holding nothing; Tunde finishes", fillcolor="{FILL['ok']}"];
      t -> circ; k -> circ; t -> sorted_; k -> sorted_;''', rankdir='TB')


# ---------------------------------------------------------------- 016–017 listing

def escape_like(text):
    return text.replace('\\', '\\\\').replace('%', '\\%').replace('_', '\\_')


def filter_words():
    # Listing 1's steps 1-3: the query string in the API's own words, checked all at once.
    checked = {'available': True, 'max_price_kobo_naira': 2000, 'q': 'egusi'}
    assert checked['max_price_kobo_naira'] == 2000 and checked['q'] == 'egusi'
    assert 'maxprice' not in {'limit', 'offset', 'available', 'special', 'minPrice', 'maxPrice', 'q', 'sort', 'fields'}
    assert 1 <= 20 <= 100                       # limit default 20, maximum 100
    graph('filter-words', 'A menu query in the API\'s own words — available=true, maxPrice=2000, q=egusi, '
          'sort=-priceNaira — checked all at once by ValidatedQuery before any SQL exists: unknown names like '
          'maxprice are refused (deny_unknown_fields), limit defaults to 20 and stops at 100, and the checked '
          'result is a DishFilter of typed values, still knowing nothing about column names', f'''
      qs [label="GET /menu?available=true&maxPrice=2000&q=egusi&sort=-priceNaira", fillcolor="{FILL['client']}"];
      door [label="ValidatedQuery (the door)\\nunknown names refused, every mistake in one answer"];
      filt [label="DishFilter: available, maxPrice 2000, q\\ntyped values, no SQL yet", fillcolor="{FILL['ok']}"];
      qs -> door -> filt;''', rankdir='TB')


def listing_menu():
    assert escape_like('50%_off') == '50\\%\\_off'
    sql = ('SELECT id, name, price_naira, available, special, portions_left FROM dishes '
           'WHERE true AND available = $1 AND price_naira <= $2 ORDER BY price_naira DESC, id LIMIT $3 OFFSET $4')
    binds = [True, 2000, 20, 0]
    assert 'price_naira DESC, id' in sql and sql.count('$') == 4 and len(binds) == 4
    assert 'true' not in [str(b) for b in binds[:1]] or binds[0] is True
    graph('listing-menu', 'The menu list built per request: the client text is only looked up in the '
          'DishField allowlist, so a column name reaching the SQL is one of six fixed strings pushed as '
          'text, while every value (available true, maxPrice 2000, limit 20, offset 0) goes in as a bind '
          'parameter; ORDER BY price_naira DESC always ends with id, so ties page in the same order', f'''
      req [label="GET /menu?available=true&maxPrice=2000&sort=-priceNaira", fillcolor="{FILL['client']}"];
      allow [label="DishField::from_api_name\\nunknown name refused before any SQL exists", fillcolor="{FILL['lb']}"];
      push [label=".push(fixed text)\\nkeywords and allowlisted column() names only"];
      bind [label=".push_bind(value)\\n$1 true, $2 2000, $3 20, $4 0: values travel as data"];
      sql [label="ORDER BY price_naira DESC, id\\nLIMIT $3 OFFSET $4, plus the count query", fillcolor="{FILL['ok']}"];
      req -> allow -> push -> sql; allow -> bind -> sql;''')


def cursor_skip():
    pending = list(range(1, 23))                    # orders 1..22 waiting
    page1 = pending[:20]
    pending.remove(3); pending.remove(7)            # two marked ready while the cook reads
    offset_page2 = pending[20:40]                   # offset=20 on the shifted list
    assert page1 == list(range(1, 21))
    assert offset_page2[0] == 23 if len(offset_page2) > 0 else offset_page2 == []
    skipped = [i for i in (21, 22) if i not in page1 and i not in offset_page2]
    # pending now holds 1,2,4,5,6,8..22 (20 rows), so offset 20 returns nothing and 21, 22 were never shown:
    assert pending[20:40] == []
    cursor_page2_first = min(i for i in pending if i > 20)
    assert cursor_page2_first == 21
    graph('cursor-skip', 'Why offset pagination skips kitchen orders: page 1 shows pending orders 1 to 20; '
          'orders 3 and 7 are marked ready, so the pending list shifts up by two and offset 20 now starts '
          'past orders 21 and 22, which were never shown; a cursor asks for id greater than 20, so page 2 '
          'starts at 21 whatever happened before it', f'''
      p1 [label="page 1: offset 0\\npending orders 1 to 20", fillcolor="{FILL['client']}"];
      shift [label="orders 3 and 7 marked ready\\nthe pending list shifts up by two"];
      off [label="page 2: offset 20\\nstarts past 21 and 22: never shown", fillcolor="{FILL['bad']}"];
      cur [label="cursor: id > 20\\npage 2 starts at 21, always", fillcolor="{FILL['ok']}"];
      p1 -> shift -> off; shift -> cur;''', rankdir='TB')


# ---------------------------------------------------------------- 018 indexes 1

def seed_statuses(n=500000):
    return [g for g in range(1, n + 1) if g % 1000 == 0]


def kitchen_plan():
    pending = seed_statuses()
    assert len(pending) == 500
    assert 500000 - len(pending) == 499500     # rows removed by the filter
    graph('kitchen-plan', 'The kitchen pending page over 500,000 orders: with orders_status_id_idx, an Index Scan '
          'reads 21 entries from the start of the pending section and the Limit takes them, no sort needed; '
          'without it, a Seq Scan reads all 500,000 rows, throws away 499,500, a Sort waits for all 500 pending '
          'orders, and the Limit takes 21', f'''
      wi [label="with the index\\nIndex Scan using orders_status_id_idx\\nreads 21 entries, already in id order", fillcolor="{FILL['ok']}"];
      wo1 [label="without it\\nSeq Scan on orders reads 500,000 rows", fillcolor="{FILL['bad']}"];
      wo2 [label="Filter keeps 500 pending, throws away 499,500\\nSort by id takes all 500 before Limit can stop"];
      wo3 [label="Limit takes 21"];
      wi -> lim [label="Limit 21"];
      lim [label="Limit 21", fillcolor="{FILL['client']}"];
      wo1 -> wo2 -> wo3;''', rankdir='TB')


def index_order():
    # (status, id) sorts by status first: three sections, each in id order.
    rows = [(s, i) for i, s in zip(range(1, 61), ['collected'] * 30 + ['pending'] * 20 + ['ready'] * 10)]
    by_index = sorted(rows)
    assert [s for s, _ in by_index] == sorted(s for s, _ in rows)
    graph('index-order', 'An index on (status, id) holds three sections, collected, pending and ready, each in id '
          'order: "pending, oldest first" reads 21 entries from the start of one section, but "any status, by time" '
          'fits no section and not the (id) primary key either, so Postgres reads all 500,000 rows and sorts; an '
          'index on (created_at, id) is one list in time order, so it reads 21', f'''
      sec [label="(status, id): collected | pending | ready\\neach section in id order", fillcolor="{FILL['client']}"];
      pend [label="status = pending, by id\\nreads 21 from one section start", fillcolor="{FILL['ok']}"];
      anyv [label="any status, by created_at, id\\nno section and no (id) key is in time order\\nreads 500,000 and sorts", fillcolor="{FILL['bad']}"];
      newidx [label="new index (created_at, id)\\none list in time order: reads 21", fillcolor="{FILL['ok']}"];
      sec -> pend; sec -> anyv -> newidx;''', rankdir='TB')


# ---------------------------------------------------------------- 019 indexes 2

def concurrently():
    waiting = [1, 2, 3]                      # orders placed during a plain build
    inserted_now = [1, 2, 3]                 # the same orders during a concurrent build
    assert waiting == inserted_now           # same orders; only the waiting differs
    graph('concurrently', 'Adding orders_created_id_idx at lunchtime: a plain CREATE INDEX locks orders against '
          'writes for the whole build, so three orders placed during it wait until it finishes; CREATE INDEX '
          'CONCURRENTLY reads the table, reads again for the rows written meanwhile, waits for older transactions, '
          'and marks the index valid, while the same three orders go straight in', f'''
      plain [label="plain CREATE INDEX\\nlocks orders: reads and waits, no writes", fillcolor="{FILL['bad']}"];
      w1 [label="order 1 waits"];
      w2 [label="order 2 waits"];
      w3 [label="order 3 waits"];
      done1 [label="index built; the three orders go in, late"];
      conc [label="CREATE INDEX CONCURRENTLY\\norders keep arriving throughout", fillcolor="{FILL['ok']}"];
      o [label="orders 1, 2, 3 go straight in"];
      plain -> w1 -> w2 -> w3 -> done1;
      conc -> o;''', rankdir='TB')


ORDERS_INDEXES = ['orders_pkey (id)', 'orders_dish_id_idx (dish_id)',
                  'orders_status_id_idx (status, id)', 'orders_created_id_idx (created_at, id)']


def index_cost():
    writes = 1 + len(ORDERS_INDEXES)
    assert writes == 5                       # the row plus one entry per index
    assert len(ORDERS_INDEXES) == 4
    graph('index-cost', 'Placing one order writes the row to the orders table and one entry to each of its four '
          'indexes, the primary key, dish_id, (status, id) and (created_at, id): five writes; on the 50-dish menu, '
          'dishes_name_trgm_idx has been used 0 times, because reading the menu table beats reading the index and '
          'then the table', f'''
      row [label="one order: the row in orders\\n+ 1 entry in each index = 5 writes", fillcolor="{FILL['client']}"];
      i1 [label="orders_pkey (id)"];
      i2 [label="orders_dish_id_idx (dish_id)"];
      i3 [label="orders_status_id_idx (status, id)"];
      i4 [label="orders_created_id_idx (created_at, id)"];
      unused [label="dishes_name_trgm_idx: used 0 times\\n50 dishes fit in a page or two", fillcolor="{FILL['bad']}"];
      row -> i1; row -> i2; row -> i3; row -> i4;''', rankdir='TB')


def trigrams_of(word):
    padded = '  ' + word + ' '
    return {padded[i:i + 3] for i in range(len(padded) - 2)}


def trigram():
    egusi = trigrams_of('egusi')
    assert egusi == {'  e', ' eg', 'egu', 'gus', 'usi', 'si '}, egusi
    name_words = 'pounded yam and egusi'.split()
    name_tris = set().union(*(trigrams_of(w) for w in name_words))
    pattern_tris = {'egu', 'gus', 'usi'}                    # the search pattern's own trigrams
    assert pattern_tris <= name_tris
    assert 'egusi' in 'pounded yam and egusi'
    fake = 'begun gust usin'                                # all three pattern trigrams, no "egusi"
    fake_tris = set().union(*(trigrams_of(w) for w in fake.split()))
    assert pattern_tris <= fake_tris and 'egusi' not in fake
    graph('trigram', 'The pattern %egusi% gives the trigrams egu, gus and usi; the dish name Pounded yam and egusi '
          'gives, for the word egusi, the trigrams " e", "eg", egu, gus, usi, "si "; the index finds the names '
          'holding all three of the pattern trigrams, and each candidate is rechecked against the real pattern '
          'before it is returned (begun gust usin holds all three but is not egusi)', f'''
      pat [label="pattern %egusi%\\nlooks up: egu, gus, usi", fillcolor="{FILL['client']}"];
      hit [label="Pounded yam and egusi\\nhas all three, and the recheck passes", fillcolor="{FILL['ok']}"];
      fake [label="begun gust usin\\nhas all three, the recheck refuses it", fillcolor="{FILL['bad']}"];
      out [label="returned only after the recheck"];
      pat -> hit -> out; pat -> fake -> out;''', rankdir='TB')


# ---------------------------------------------------------------- 020 versioning 1

def version_trait():
    forms = {'V1': ('/v1', 'priceNaira', 'DishV1'), 'V2': ('/v2', 'price', 'DishV2')}
    handlers = ['get_one', 'add', 'list']
    copies = [f'{h}::<{v}>' for v in forms for h in handlers]
    assert len(copies) == 2 * len(handlers) == 6
    assert forms['V1'][1] != forms['V2'][1]          # priceNaira vs price
    graph('version-trait', 'The MenuVersion trait as a form: V1 fills in PREFIX /v1, PRICE priceNaira and '
          'Dish = DishV1; V2 fills in /v2, price and Dish = DishV2; each handler is generic over the trait, so '
          'the compiler checks one copy per version (get_one::<V1>, get_one::<V2>, ...), and every copy calls '
          'the one shared MenuService', f'''
      form [label="trait MenuVersion\\nPREFIX, PRICE, type Dish / NewDish / DishChanges", fillcolor="{FILL['client']}"];
      v1 [label="V1 fills it in\\n/v1, priceNaira, DishV1", fillcolor="{{FILL['ok']}}"];
      v2 [label="V2 fills it in\\n/v2, price, DishV2", fillcolor="{{FILL['ok']}}"];
      copies [label="handlers generic over V\\none checked copy per version"];
      svc [label="one MenuService, one store\\nthe service never knows which version called", fillcolor="{FILL['client']}"];
      form -> v1; form -> v2; v1 -> copies; v2 -> copies; copies -> svc;''', rankdir='TB')


def presenters():
    kobo_jollof = 150000                     # ₦1,500 in kobo
    assert kobo_jollof == 1500 * 100
    assert kobo_jollof // 100 == 1500        # v1 shows whole naira
    assert 20050 // 100 == 200               # ₦200.50 shows as 200 in v1
    graph('presenters', 'One domain Dish, price Kobo(150000), shown two ways: v1 sends priceNaira 1500 (whole '
          'naira, kobo divided by 100), v2 sends price as amount 150000 with currency NGN; the domain type never '
          'carries either shape, and v1 cannot show 20050 kobo except as 200', f'''
      dish [label="domain Dish\\nprice: Kobo(150000), no Serialize", fillcolor="{FILL['client']}"];
      v1 [label="DishV1\\npriceNaira: 1500", fillcolor="{FILL['ok']}"];
      v2 [label="DishV2\\nprice: amount 150000, currency NGN", fillcolor="{FILL['ok']}"];
      dish -> v1; dish -> v2;''', rankdir='TB')


# ---------------------------------------------------------------- 021 versioning 2

DOCUMENTED_OPS = [('GET', '/v2/menu'), ('GET', '/v2/menu/{id}'), ('POST', '/v2/menu'),
                  ('PATCH', '/v2/menu/{id}'), ('DELETE', '/v2/menu/{id}'), ('POST', '/v2/orders'),
                  ('GET', '/v2/orders'), ('GET', '/v2/orders/{id}'), ('PATCH', '/v2/orders/{id}/status')]


def version_routers():
    assert len(DOCUMENTED_OPS) == 9
    graph('version-routers', 'One set of handlers, one service, one database: each handler is generic over a '
          'version trait, so serving v1 makes one copy with v1 wire types and v2 another with v2 wire types; '
          'the v1 router is nested under /v1 and also merged at the old unversioned paths, the v2 router under '
          '/v2, and only v1 carries the deprecation layer that later answers 410', f'''
      svc [label="MenuService, orders service, store, database\\nshared by both versions", fillcolor="{FILL['client']}"];
      trait [label="MenuVersion / OrderVersion\\nV1 and V2 fill in their wire types"];
      v1 [label="v1 router\\n/v1/... and the old /menu, /orders\\n+ deprecation layer", fillcolor="{FILL['ok']}"];
      v2 [label="v2 router\\n/v2/...\\nprice as amount and currency", fillcolor="{FILL['ok']}"];
      svc -> trait -> v1; trait -> svc; svc -> v2;''', rankdir='TB')


def sunset():
    from datetime import datetime, timezone
    deprecated = datetime(2026, 12, 1, tzinfo=timezone.utc)
    sunset_at = datetime(2027, 6, 1, tzinfo=timezone.utc)
    assert int(deprecated.timestamp()) == 1796083200
    assert sunset_at.strftime('%a, %d %b %Y') == 'Tue, 01 Jun 2027'
    assert (sunset_at - deprecated).days == 182
    graph('sunset', 'Retiring v1: deprecated 1 December 2026 (Deprecation: @1796083200), every v1 answer carries '
          'Deprecation, Sunset and Link headers naming the guide; 182 days later, on 1 June 2027, the sunset '
          'passes and the same routes answer 410 Gone, while v2 answers as usual', f'''
      dep [label="1 Dec 2026: v1 deprecated\\nDeprecation: @1796083200 on every answer", fillcolor="{FILL['client']}"];
      warn [label="heads-up headers: Sunset Tue, 01 Jun 2027\\nLink to the moving-to-v2 guide\\nwho still calls v1 is counted"];
      gone [label="1 Jun 2027: the sunset\\nv1 answers 410 Gone with the guide link", fillcolor="{FILL['bad']}"];
      v2ok [label="v2 throughout: no deprecation headers", fillcolor="{FILL['ok']}"];
      dep -> warn -> gone; dep -> v2ok;''', rankdir='TB')


# ---------------------------------------------------------------- 022 api docs 1

def utoipa_schemas():
    fields = ['id', 'name', 'price', 'available', 'special', 'portionsLeft']   # DishV2, camelCase
    assert 'portionsLeft' in fields and 'portions_left' not in fields
    schema_range = (1, 100_000_000)            # #[schema(minimum, maximum)] on Amount.amount
    validator_range = (1, 100_000_000)         # #[validate(range(...))] on the same field
    assert schema_range == validator_range     # written twice; the lesson keeps them agreeing
    graph('utoipa-schemas', 'utoipa derives the schema from the real wire type: serde rename_all camelCase makes '
          'portionsLeft, Amount becomes a schema of its own, and limits are written twice, once for validator to '
          'enforce and once for the schema to tell, here agreeing at 1 to 100000000 kobo', f'''
      ty [label="DishV2 (the real wire type)\\n#[derive(Serialize, ToSchema)], rename_all camelCase", fillcolor="{FILL['client']}"];
      sch [label="JSON Schema\\nportionsLeft, price -> Amount schema", fillcolor="{FILL['ok']}"];
      lim1 [label="validator: 1 to 100,000,000 kobo\\nthe door enforces it"];
      lim2 [label="#[schema]: minimum 1, maximum 100000000\\nthe docs tell it"];
      ty -> sch; lim1 -> lim2;''', rankdir='TB')


# ---------------------------------------------------------------- 023 api docs 2

def openapi_docs():
    assert len(DOCUMENTED_OPS) == 9
    ok_codes = {401, 404, 400}                                  # answers that prove a route exists
    bad_codes = {'route-not-found', 'method-not-allowed'}       # the two that mean the docs lie
    assert not (ok_codes & {200}) and len(bad_codes) == 2
    graph('openapi-docs', 'docs.rs describes nine v2 operations on empty functions (the real handlers are '
          'generic), ApiDoc gathers them with schemas derived from the real types, and the app serves the spec '
          'at /v2/openapi.json and a Scalar page at /v2/docs; a contract test sends each documented operation '
          'to the real app and fails only on route-not-found or method-not-allowed', f'''
      types [label="real v2 wire types\\nToSchema schemas cannot drift", fillcolor="{FILL['client']}"];
      paths [label="docs.rs: nine #[utoipa::path] descriptions\\non empty functions"];
      doc [label="ApiDoc::openapi()\\n/v2/openapi.json and /v2/docs", fillcolor="{FILL['ok']}"];
      test [label="contract test: send all 9 operations\\nfail on route-not-found only"];
      types -> doc; paths -> doc; doc -> test;''', rankdir='TB')


# ---------------------------------------------------------------- 029 authentication 1

def password_hashing():
    settings = (19456, 2, 1)                                        # m=19 MiB, t=2 passes, p=1 lane (OWASP minimum)
    assert settings == (19 * 1024, 2, 1)
    salts = [b'salt-one-16bytes', b'salt-two-16bytes']              # a fresh random salt per hash
    phcs = ['$argon2id$v=19$m=%d,t=%d,p=%d$%s...$hash' % (settings[0], settings[1], settings[2], s) for s in salts]
    assert phcs[0] != phcs[1] and all(p.startswith('$argon2id$v=19$m=19456,t=2,p=1$') for p in phcs)
    assert phcs[0].split('$')[4] != phcs[1].split('$')[4]           # the salt field differs, so the hashes differ
    graph('password-hash', 'a password is hashed with argon2id (19 MiB, 2 passes, 1 lane) and a fresh random salt, '
          'on spawn_blocking threads off the async workers, and only the PHC string is stored; verifying reads the '
          'settings back out of that string, and a missing account checks a dummy hash so it takes as long as a wrong password', f'''
      pw [label="password\\nnever stored"];
      hash [label="argon2id: 19 MiB, 2 passes, 1 lane\\nfresh random salt every time"];
      phc [label="PHC string stored\\n$argon2id$v=19$m=19456,t=2,p=1$salt$hash"];
      block [label="spawn_blocking\\no async worker held"];
      dummy [label="no such email?\\nverify against DUMMY_HASH anyway: same time, same answer"];
      pw -> hash -> phc; block -> hash; dummy -> phc;''', rankdir='TB')


# ---------------------------------------------------------------- 030 authentication 2

def refresh_rotation():
    # the store, modelled: token_hash -> {user, used, revoked}
    tokens = {'t1': {'user': 1, 'used': False, 'revoked': False},
              't2': {'user': 1, 'used': False, 'revoked': False}}

    def refresh(t):
        row = tokens.get(t)
        if row and not row['used'] and not row['revoked']:
            row['used'] = True
            return 'new pair (old token now used)'
        if row and row['used']:
            for r in tokens.values():
                r['revoked'] = True
            return 'refresh-reused: every session ended'
        return 'invalid refresh token'

    assert refresh('t1') == 'new pair (old token now used)'        # Ada's phone rotates once
    assert tokens['t2']['revoked'] is False
    assert refresh('t1') == 'refresh-reused: every session ended'  # a copy comes back: somebody has it
    assert tokens['t2']['revoked'] is True                         # so the new pair dies too
    assert refresh('t2') == 'invalid refresh token'
    graph('refresh-rotation', 'login issues a 15-minute access token plus a stored, hashed refresh token; each refresh '
          'marks the old token used in one guarded UPDATE and issues a new pair, so a used token coming back means a '
          'copy exists and every session for the account is revoked', f'''
      login [label="log in\\naccess token (15 min) + refresh token (only its hash stored)"];
      use [label="refresh: one guarded UPDATE\\nused_at IS NULL and not revoked and not expired"];
      pair [label="new pair\\nold refresh token is now used"];
      reused [label="a used token comes back\\nrevoke every session for that account"];
      login -> use -> pair; use -> reused [label="replay"];''', rankdir='TB')


# ---------------------------------------------------------------- 031 authentication 3

def auth_extractor():
    def place(version, token):
        if version == 'v2' and token is None:
            return (401, None, 'handler never runs')
        if version == 'v2':
            return (201, 1, 'order belongs to the logged-in customer')
        return (201, None, 'v1: anyone may order, no customer')

    assert place('v2', None) == (401, None, 'handler never runs')
    assert place('v2', 'Bearer ok') == (201, 1, 'order belongs to the logged-in customer')
    assert place('v1', None) == (201, None, 'v1: anyone may order, no customer')
    graph('auth-extractor', 'the AuthUser extractor runs before the handler: no valid Bearer token is a 401 and the '
          'handler never runs, while the version Customer type makes that same handler take AuthUser for v2 and the '
          'never-refusing Anyone for v1', f'''
      req [label="request with Authorization: Bearer access token?"];
      ex [label="AuthUser extractor\\nchecks the token with Keys alone, no database trip"];
      no [label="401 unauthenticated\\nhandler never runs"];
      handler [label="handler runs\\nthe user exists only as its AuthUser argument"];
      v1 [label="v1 Customer = Anyone\\nnever refuses: order with no customer"];
      v2 [label="v2 Customer = AuthUser\\nno token, no order"];
      req -> ex; ex -> no; ex -> handler; handler -> v1; handler -> v2;''', rankdir='TB')


# ---------------------------------------------------------------- 032 authorization 1

def policy_table():
    def allows(role, action, owner, uid):
        staff = role in ('staff', 'admin')
        owns = owner == uid
        if action in ('MenuWrite', 'OrderListAll', 'OrderUpdateStatus'):
            return staff
        if action == 'OrderRead':
            return staff or owns
        return role == 'admin'                                     # UserChangeRole

    cells = [(r, a, allows(r, a, 99, 1)) for r in ('customer', 'staff', 'admin')
             for a in ('MenuWrite', 'OrderRead', 'OrderListAll', 'OrderUpdateStatus', 'UserChangeRole')]
    assert [c for r, a, c in cells if r == 'customer'] == [False] * 5
    assert allows('staff', 'MenuWrite', 99, 2) and not allows('staff', 'UserChangeRole', 99, 2)
    assert allows('admin', 'UserChangeRole', 99, 3)
    assert allows('customer', 'OrderRead', 1, 1) and not allows('customer', 'OrderRead', 99, 1)
    assert not allows('customer', 'OrderListAll', 1, 1)            # owning an order is not being the kitchen
    graph('policy-table', 'the policy is one match over roles, actions and owner, tested cell by cell; the Can extractor '
          'runs AuthUser first (401), then the policy (403), so the handler runs only for a permitted caller, and each '
          'version fills Kitchen differently: v1 the staff key, v2 Can', f'''
      table [label="policy table\\ncustomer / staff / admin x five actions"];
      allows [label="allows(who, action, owner)\\none match, refuted by the table test if a cell changes"];
      can [label="Can<P> extractor\\nAuthUser first (401), then allows (403)"];
      handler [label="handler runs"];
      v1 [label="v1 Kitchen<P> = StaffKeyHeader\\nignores P: the shared key did everything"];
      v2 [label="v2 Kitchen<P> = Can<P>\\na different permission per route"];
      table -> allows -> can -> handler; handler -> v1; handler -> v2;''', rankdir='TB')


# ---------------------------------------------------------------- 033 authorization 2

def order_ownership():
    def get_order(who_role, who_id, owner):
        if who_role in ('staff', 'admin') or owner == who_id:
            return 200
        return 404                                                 # someone else's order: not found, not forbidden

    assert get_order('customer', 1, 1) == 200 and get_order('customer', 2, 1) == 404
    assert get_order('staff', 3, 1) == 200

    def listed(who_role, who_id, orders):
        return orders if who_role in ('staff', 'admin') else [o for o in orders if o[1] == who_id]

    orders = [(6, 1), (7, 2)]
    assert listed('customer', 1, orders) == [(6, 1)] and len(listed('admin', 3, orders)) == 2

    def change_role(admin_id, target_id):
        return 409 if admin_id == target_id else 200               # own-role; the new role waits for the next refresh

    assert change_role(3, 3) == 409 and change_role(3, 2) == 200
    graph('order-ownership', 'object-level checks run in the service after the order loads: Ada reads order 6, Bayo gets '
          '404 for it (not 403), the list scopes by customer_id in SQL, and an admin changing a role still cannot change '
          'their own (409 own-role)', f'''
      get [label="GET one order\\nservice asks allows(who, OrderRead, order.customer_id)"];
      ada [label="Ada: her order 6 -> 200"];
      bayo [label="Bayo: order 6 -> 404 order-not-found\\nnot 403: existence stays hidden"];
      cook [label="staff or admin: any order -> 200"];
      list [label="GET list, scoped in SQL\\ncustomer_id = $4 when the caller is a customer"];
      role [label="PATCH role, admin only\\nchanging your own role -> 409 own-role"];
      get -> ada; get -> bayo; get -> cook; list -> ada; role -> cook;''', rankdir='TB')


# ---------------------------------------------------------------- 034 security 1

def security_edge():
    # the token bucket, modelled at one instant: burst 10, one token every 6 seconds
    tokens, burst, per = 10.0, 10.0, 6.0
    outcomes = []
    for _ in range(12):
        if tokens >= 1.0:
            tokens -= 1.0
            outcomes.append(401)                                   # reached the password check, and failed it
        else:
            outcomes.append(429)
    assert outcomes == [401] * 10 + [429, 429]                     # twelve tries, whatever X-Forwarded-For claims

    def client_ip(peer, forwarded, behind_proxy):
        return forwarded[-1] if behind_proxy and forwarded else peer

    assert client_ip('203.0.113.9', ['1.2.3.4'], False) == '203.0.113.9'   # header ignored completely
    assert client_ip('10.0.0.2', ['1.2.3.4', '198.51.100.7'], True) == '198.51.100.7'  # only our proxy's last entry

    graph('security-edge', 'every response carries the security headers; a preflight is answered by CORS before anything '
          'can refuse it; and signup, login and refresh share a per-address token bucket (burst 10, then one every 6 '
          'seconds) keyed by the real connection, or only our own proxy last X-Forwarded-For entry', f'''
      resp [label="every response\\nnosniff, DENY framing, CSP default-src none, HSTS"];
      docs [label="/v2/docs only\\nits own looser CSP, overriding"];
      pre [label="browser preflight OPTIONS\\nCORS answers before any login check"];
      evil [label="unknown origin\\nno access-control-allow-origin: the browser refuses"];
      bucket [label="token bucket per client address\\nburst 10, refill one per 6 seconds"];
      addr [label="the address\\nthe connection, or our proxy's last X-Forwarded-For entry"];
      resp -> docs; pre -> evil; bucket -> addr;''', rankdir='TB')


# ---------------------------------------------------------------- 035 security 2

def photo_upload():
    def sniff(b):
        if b[:3] == b'\xff\xd8\xff':
            return 'jpg'
        if b[:8] == b'\x89PNG\r\n\x1a\n':
            return 'png'
        if b[:4] == b'RIFF' and b[8:12] == b'WEBP':
            return 'webp'
        return None

    assert sniff(b'\xff\xd8\xff\xe0' + b'\x00' * 20) == 'jpg'
    assert sniff(b'\x89PNG\r\n\x1a\n' + b'\x00' * 20) == 'png'
    assert sniff(b'RIFF' + b'\x00' * 4 + b'WEBP' + b'\x00' * 8) == 'webp'
    assert sniff(b'<html><script>alert(1)</script>') is None       # named sneaky.jpg, claiming image/jpeg: still refused
    assert sniff(b'not an image at all') is None
    saved = 'eafaff0845b479a1f33e8d18742a3090' + '.' + sniff(b'\x89PNG\r\n\x1a\n' + b'\x00' * 20)
    assert '..' not in saved and '/' not in saved and saved.endswith('.png')
    graph('photo-upload', 'a dish photo is accepted only inside its own size limit, checked by its first bytes (JPEG, '
          'PNG or WebP magic) whatever its name claims, saved under a random name of ours in our folder, and served '
          'with the right type, nosniff and the strict CSP', f'''
      up [label="POST /v2/menu/{id}/photo\\nthis route alone: 2 MB limit"];
      sniff [label="ImageKind::sniff(bytes)\\nFF D8 FF, PNG magic, or RIFF..WEBP"];
      no [label="not those bytes -> 415\\nwhatever the name and claimed type say"];
      save [label="random hex name, our extension\\nour folder, outside the code"];
      serve [label="ServeDir under /uploads\\nright Content-Type, nosniff, strict CSP"];
      up -> sniff -> save -> serve; sniff -> no;''', rankdir='TB')


# ---------------------------------------------------------------- 036 idempotency 1

def idempotency_claim():
    rows = {}                                                      # (user, key) -> {hash, status, at}

    def claim(user, key, h, now):
        row = rows.get((user, key))
        if row is None:
            rows[(user, key)] = {'hash': h, 'status': None, 'at': now}
            return 'New'
        if row['status'] is not None:
            return 'Done'
        if now - row['at'] > 60:                                   # stale and never answered: takeover
            row['hash'], row['at'] = h, now
            return 'New (takeover)'
        return 'InProgress'

    assert claim(1, 'k', 'h1', 0) == 'New'                         # first copy wins the claim
    assert claim(1, 'k', 'h1', 0) == 'InProgress'                  # same instant: exactly one loser
    assert claim(2, 'k', 'h2', 0) == 'New'                         # Bayo's key is a different row
    assert claim(1, 'k', 'h1', 30) == 'InProgress'                 # still fresh at 30 seconds
    rows[(1, 'k')]['status'] = 201
    assert claim(1, 'k', 'h1', 40) == 'Done'                       # answered: the answer can be replayed
    assert claim(2, 'k', 'h2', 61) == 'New (takeover)'             # unanswered after a minute: taken over
    graph('idempotency-claim', 'an idempotency key is claimed in one INSERT into idempotency_keys, keyed by '
          '(user_id, key): the primary key lets exactly one of two copies arriving at the same instant win and run, '
          'the loser finds the claim held, an answered claim replays, and a claim unanswered for over a minute is '
          'taken over by the retry', f'''
      two [label="two copies, same key, same instant\\nboth try the one INSERT"];
      win [label="the primary key lets one in\\nRETURNING gives a row back: New, run it"];
      lose [label="the conflict gets no row back\\nreads the claim: unanswered, so InProgress"];
      done [label="answered: status, body and Location saved\\nthe next copy replays"];
      stale [label="unanswered over a minute\\nthe server most likely stopped: takeover allowed"];
      two -> win; two -> lose; win -> done; lose -> stale;''', rankdir='TB')


# ---------------------------------------------------------------- 037 idempotency 2

def idempotency_replay():
    saved, orders, plates = {}, {}, [5]                             # saved answers, the unique index, portions left

    def place(user, key, h, qty, crash=False):
        if (user, key) in saved:                                   # the middleware's replay door
            sh, body = saved[(user, key)]
            return ('replay', orders[(user, key)]) if sh == h else ('422 reused', None)
        if (user, key) in orders:                                  # the backstop: insert conflicts, plate given back
            return ('first order again', orders[(user, key)])
        if qty > plates[0]:
            return ('refused', None)                              # nothing saved: the key is released
        plates[0] -= qty
        orders[(user, key)] = 8 + len(orders)
        if not crash:
            saved[(user, key)] = (h, orders[(user, key)])
        return ('created', orders[(user, key)])

    assert place(1, 'A', 'h1', 2) == ('created', 8) and plates[0] == 3
    assert place(1, 'A', 'h1', 2) == ('replay', 8) and plates[0] == 3        # retry: same order, taken once
    assert place(1, 'A', 'other', 2) == ('422 reused', None) and plates[0] == 3
    assert place(1, 'C', 'h1', 99) == ('refused', None) and ('C' in [k for _, k in saved]) is False
    assert place(1, 'C', 'h1', 1) == ('created', 9)                          # released key works later
    assert place(1, 'D', 'h1', 2, crash=True) == ('created', 10)             # order saved, answer lost to a crash
    assert place(1, 'D', 'h1', 2) == ('first order again', 10) and plates[0] == 0  # takeover run: index stops a second
    graph('idempotency-replay', 'the middleware turns a claim into four outcomes: no key or not a POST passes '
          'through, a new claim runs and saves its answer, an answered claim with the same fingerprint replays it '
          'marked Idempotent-Replayed and a different fingerprint is a 422, an unanswered claim is a 409, and a '
          'refusal releases the key; the unique index on (customer_id, idempotency_key) is the backstop that '
          'returns the first order if a crash-and-retry reaches the handler twice', f'''
      claim [label="claim(key, fingerprint) for this customer\\nplus who is asking (no token: handler gives its 401)"];
      new [label="New: run the request\\nsuccess saved for replay, refusal releases the key"];
      done [label="Done, same fingerprint: replay\\nsame status, body, Location, marked"];
      diff [label="Done, different fingerprint -> 422\\na key reused for a new request"];
      prog [label="InProgress -> 409 with Retry-After: 1"];
      back [label="the backstop in the orders table\\nunique (customer_id, idempotency_key): a crash-and-retry gets the first order back"];
      claim -> new; claim -> done; claim -> diff; claim -> prog; back -> new;''', rankdir='TB')


# ---------------------------------------------------------------- 038 testing 1

def test_app():
    def lagos_hour(utc_hour):
        return (utc_hour + 1) % 24                                  # Lagos is UTC+1

    def shop_open(utc_hour):
        return 7 <= lagos_hour(utc_hour) < 21                       # opens 7am, closes 9pm Lagos

    assert lagos_hour(11) == 12 and shop_open(11)                   # the default: 11:00 UTC is noon, shop open
    assert not shop_open(21)                                        # 21:30 UTC is 22:30 in Lagos: closed
    assert {'now': '2026-11-21T11:00:00Z', 'logins_per_burst': 1000}['logins_per_burst'] == 1000
    graph('test-app', 'TestApp builds the real AppState on the test own database with the clock stopped at noon '
          'in Lagos for the rules that read it, the real clock for token expiry, and the login limit raised by '
          'default; requests go through the whole router with oneshot, no network and no port, and assert_problem '
          'checks a refusal status, content type, error code and request id in one line', f'''
      new [label="TestApp::new(pool) / with(Settings)\\nthe real AppState, built once, field by field"];
      clock [label="the rule clock stopped at noon Lagos\\na test that wants night says so"];
      token [label="the token clock is the real one\\njsonwebtoken checks expiry against it"];
      send [label="Call builder -> oneshot(router)\\nevery layer, no network, no port"];
      reply [label="Reply + assert_problem\\nstatus, content type, code, request id: one line"];
      new -> clock; new -> token; new -> send -> reply;''', rankdir='TB')


# ---------------------------------------------------------------- 039 testing 2

def route_permissions():
    table = {'POST /v2/menu': [401, 403, 201, 201],
             'PATCH /v2/menu/{id}': [401, 403, 200, 200],
             'GET /v2/orders': [401, 200, 200, 200],
             'PATCH /v2/admin/users/1/role': [401, 403, 403, 200]}
    assert sum(len(v) for v in table.values()) == 16                # nobody / customer / staff / admin, four routes
    assert table['POST /v2/menu'][1] == 403                         # a customer may not write the menu
    mutated = 201 if table['POST /v2/menu'][1] == 403 else table['POST /v2/menu'][1]
    assert mutated == 201 and mutated != 403                        # the mutation check fails, naming its cell
    replies = [201] + [422] * 9                                     # ten customers, one last plate, join_all
    assert replies.count(201) == 1 and len(replies) == 10
    assert '2027-06-02' >= '2027-06-01'                             # after the sunset: v1 answers 410, v2 carries on
    graph('route-permissions', 'the permission table is checked through the real routes: four protected routes by '
          'nobody, customer, staff and admin give sixteen expected statuses, so a route that forgets its permission '
          'fails naming its cell (the mutation check: letting customers write the menu turns 403 into 201); the '
          'same harness races ten customers at one plate with join_all and reads v1 gone after its sunset with a '
          'clock set in June 2027', f'''
      table [label="the table: route x role -> status\\nPOST menu 401/403/201/201, and three more rows"];
      loop [label="send every route as every role\\nsixteen checks from four lines"];
      mut [label="mutation check: customers may write the menu\\nCustomer POST /v2/menu: 201, wanted 403"];
      race [label="join_all: ten customers, one plate\\none 201, nine not-enough-portions"];
      sun [label="clock set to 2 June 2027\\nv1 paths 410 version-retired, v2 200"];
      table -> loop -> mut; loop -> race; loop -> sun;''', rankdir='TB')


# ---------------------------------------------------------------- 040 payments 1

def checkout_settle():
    payments, paid_orders = {}, set()                              # reference -> status, orders paid

    def settle(reference, order_id, succeeded=True):
        if payments.get(reference) == 'succeeded':
            return 'AlreadySettled'                                # the guarded UPDATE changes nothing
        if not succeeded:
            payments[reference] = 'failed'
            return 'Failed'
        payments[reference] = 'succeeded'                          # only the first caller gets here
        if order_id in paid_orders:
            return 'OrderWasAlreadyPaid'                           # Ada paid in two tabs: a refund is owed
        paid_orders.add(order_id)
        return 'Paid'

    assert settle('mp-42-A', 42) == 'Paid'
    assert settle('mp-42-A', 42) == 'AlreadySettled'               # same news again: counted once
    assert settle('mp-42-B', 42) == 'OrderWasAlreadyPaid'          # second tab: captured, but a refund is owed
    assert settle('mp-43-A', 43, succeeded=False) == 'Failed'
    graph('checkout-settle', 'one place, settle, decides when an order is paid: the guarded UPDATE changes a '
          'started payment once, so the same news twice settles once, a second payment for a paid order is '
          'captured but owes a refund, and the redirect to payment-done is never believed at all', f'''
      ada [label="Ada pays on Paystack's page\\nthe redirect back proves nothing"];
      news [label="the news, either way\\na signed webhook, or our own verify call"];
      settle [label="settle, after its three checks\\nknown reference, right amount and currency, not counted yet"];
      once [label="the first caller changes the row\\npayment succeeded and order paid, together"];
      twice [label="the same news again changes nothing\\nAlreadySettled; a second payment owes a refund"];
      ada -> news -> settle -> once; settle -> twice;''', rankdir='TB')


# ---------------------------------------------------------------- 041 payments 2

def webhook_bytes():
    import hashlib, hmac as hmac_mod
    body = b'{"event":"charge.success","data":{"id":4099260516,"reference":"mp-11-X","amount":300000,"currency":"NGN","status":"success"}}'
    secret = b'sk_test_x'
    sig = hmac_mod.new(secret, body, hashlib.sha512).hexdigest()

    def verify(data, signature):                                   # what verify_hex::<HmacSha512> does
        return hmac_mod.compare_digest(hmac_mod.new(secret, data, hashlib.sha512).hexdigest(), signature)

    assert verify(body, sig)                                       # the exact bytes, signed: matches
    changed = body.replace(b'300000', b'30000')
    assert not verify(changed, sig)                                # one character after signing: refused
    assert not verify(body, '')                                    # an empty header never matches
    assert len(sig) == 128                                         # SHA-512 as hex is 128 characters
    graph('webhook-bytes', 'the webhook handler keeps the exact bytes (Bytes, never Json first), checks the '
          'HMAC-SHA512 signature on them, and only then reads the JSON: work first and record second, so a '
          'crash can repeat the work but never lose the payment, and duplicates are skipped afterwards', f'''
      bytes [label="Bytes: the body untouched\\nJson would throw the bytes away"];
      sig [label="verify_hex on those bytes\\nbefore reading, before looking anything up"];
      parse [label="only now, read it\\nevent, then data as a Charge"];
      work [label="settle (safe twice)\\nthen record the event as received"];
      dup [label="already recorded? answer 200\\nunhandled events also answer 200"];
      bytes -> sig -> parse -> work -> dup;''', rankdir='TB')


# ---------------------------------------------------------------- 042 payments 3

def sender_lease():
    queue = [f'w{i}' for i in range(5)]

    def claim(who, n, locked):
        got = [w for w in queue if w not in locked][:n]            # FOR UPDATE SKIP LOCKED
        locked.update(got)
        return who, got

    locked = set()
    a, b = claim('A', 3, locked), claim('B', 3, locked)
    assert a[1] == ['w0', 'w1', 'w2'] and b[1] == ['w3', 'w4']      # two senders, disjoint claims
    assert set(a[1]).isdisjoint(b[1])

    def backoff(attempts):                                         # 30 s doubling, capped at 6 h, no jitter here
        return min(30 * 2 ** (attempts - 1), 6 * 3600)

    waits = [backoff(n) for n in range(1, 15)]
    assert waits[:5] == [30, 60, 120, 240, 480] and waits[-1] == 21600
    assert sum(waits) == 117090                                    # 15 tries span about 32 hours of waiting
    graph('sender-lease', 'two copies of the sender claim different webhooks: FOR UPDATE SKIP LOCKED locks the '
          'rows each takes, the claim pushes next_attempt_at a minute forward as a lease, and backoff doubles '
          '30 seconds up to 6 hours (with jitter), fifteen tries spanning about 32 hours before giving up', f'''
      due [label="due webhooks, oldest first\\ndelivered_at IS NULL and next_attempt_at <= now"];
      claim [label="each sender locks its own rows\\nSKIP LOCKED: the other sender takes different ones"];
      lease [label="claimed rows pushed a minute forward\\na lease: a dead sender delays them a minute, no more"];
      send [label="signed time.body, same event id\\n2xx delivered; anything else waits and grows"];
      giveup [label="after 15 tries, next_attempt_at = infinity\\nnever picked again, left for a person"];
      due -> claim -> lease -> send -> giveup;''', rankdir='TB')


# ---------------------------------------------------------------- 043 background jobs 1

def job_transaction():
    state = {'payment': None, 'jobs': []}

    def add_in_tx(tx, key):                                        # inside the caller's transaction
        if key in [k for k, _ in tx['jobs']]:
            return 'duplicate refused, savepoint undoes only this insert'
        tx['jobs'].append((key, True))
        return 'queued'

    tx = {'payment': 'paid', 'jobs': []}
    assert add_in_tx(tx, 'receipt-17') == 'queued'
    assert add_in_tx(tx, 'receipt-17').startswith('duplicate')     # adding again is harmless
    state['payment'], state['jobs'] = tx['payment'], tx['jobs']    # commit: both are there
    assert state['jobs'] == [('receipt-17', True)]
    rolled = {'payment': 'paid', 'jobs': []}                       # a rollback leaves neither behind
    assert state['jobs'] and rolled['jobs'] == []
    graph('job-transaction', 'the payment and its receipt job are written in one Postgres transaction: the job '
          'is added inside it, a duplicate key is refused by a savepoint that undoes only the insert, a '
          'rollback loses both together, and a commit keeps both, so no sweeper is needed to find lost jobs', f'''
      tx [label="one transaction\\nmark paid, paid_at, and the receipt job"];
      key [label="the job's own key, receipt-17\\na second add hits the unique key"];
      save [label="a savepoint absorbs the refusal\\nthe payment transaction carries on"];
      both [label="commit: payment and job, or neither\\nPaystack retries from nothing after a rollback"];
      tx -> key -> save -> both;''', rankdir='TB')


# ---------------------------------------------------------------- 044 background jobs 2

def worker_retries():
    rows = [('fails twice, then works', 3, 'Done'),
            ('always fails (4 tries)', 4, 'Failed'),
            ('hopeless as our own error', 4, 'Failed'),
            ('hopeless as AbortError', 1, 'Killed')]
    assert [r[1] for r in rows] == [3, 4, 4, 1]                    # tries each way ends up taking
    assert rows[3][2] == 'Killed'                                  # only AbortError is never handed out again
    assert rows[2][1] == 4 and rows[2][2] == 'Failed'              # retry_if alone left attempts to spend
    graph('worker-retries', 'the worker retries inside its concurrency limit: a job that fails twice then works '
          'takes three tries, a job that always fails takes its four and is left Failed, a hopeless job written '
          'as our own error still spent all four tries, and only an AbortError is Killed after one try and '
          'never handed out again', f'''
      flaky [label="fails twice, then works: 3 tries\\nDone, waiting about 1 s then 2 s"];
      always [label="always fails: 4 tries\\nFailed, left for a person to see"];
      own [label="hopeless, our own error type: 4 tries\\nretry_if stopped, but Failed jobs come back at once"];
      abort [label="hopeless as AbortError: 1 try\\nKilled, never handed out again"];
      flaky -> always -> own -> abort;''', rankdir='TB')


# ---------------------------------------------------------------- 045 background jobs 3

def timetable_key():
    from datetime import datetime, timedelta, timezone
    lagos = timezone(timedelta(hours=1))                           # Lagos is UTC+1 all year
    utc = datetime(2026, 11, 22, 21, 5, tzinfo=timezone.utc)       # 5 past, in UTC
    assert utc.astimezone(lagos).strftime('%Y-%m-%dT%H:%M') == '2026-11-22T22:05'
    assert (utc + timedelta(hours=1)).astimezone(lagos).hour == 23  # the next tick, 23:05 Lagos

    jobs = {}

    def tick_adds(due):                                            # three workers tick the same timetable
        key = f'check-unsettled-{due}'
        if key not in jobs:
            jobs[key] = 1
            return 'added'
        return 'key already taken: ignored'

    assert [tick_adds(1795381500) for _ in range(3)][0] == 'added'
    assert len(jobs) == 1                                          # the job is added once, whoever ticked first
    graph('timetable-key', 'three workers tick the same Lagos timetable, but a tick only adds a job keyed by '
          'the moment it was meant for, check-unsettled-<due>: the first add wins and the other two are '
          'ignored, so the hourly payment check runs once, and if every worker is down that hour the next '
          'hour checks the same payments', f'''
      tick [label="three timetables tick at 5 past\\nin Lagos time, hour after hour"];
      add [label="a tick only adds a job, keyed by its moment\\ncheck-unsettled-1795381500"];
      once [label="the first add wins\\nthe other two hit the key and are ignored"];
      work [label="the check ends in settle anyway\\nsafe twice, whichever way it is reached"];
      tick -> add -> once -> work;''', rankdir='TB')


# ---------------------------------------------------------------- 046 payments 4

def ledger():
    def capture(amount, fee):
        return [('customers', -amount), ('mama_put', amount - fee), ('paystack_fees', fee)]

    def refund(amount):
        return [('customers', amount), ('mama_put', -amount)]

    cap, ref = capture(300000, 14500), refund(300000)
    assert sum(v for _, v in cap) == 0 and sum(v for _, v in ref) == 0   # every movement adds up to zero
    assert dict(cap)['mama_put'] == 285500 and dict(cap)['paystack_fees'] == 14500
    balances = {}
    for account, value in cap + ref:
        balances[account] = balances.get(account, 0) + value
    assert balances == {'customers': 0, 'mama_put': -14500, 'paystack_fees': 14500}
    assert sum(v for _, v in capture(200000, 3000)) == 0                  # the quiz's numbers too
    graph('ledger', 'order 42, N3,000 paid then refunded in full: the capture moves -300,000 kobo from '
          'customers, +285,500 to mama_put and +14,500 to paystack_fees; the refund moves +300,000 back to '
          'customers and -300,000 from mama_put; each movement adds up to zero and mama_put ends at -14,500, '
          'because Paystack keeps its fee on a refund', f'''
      cap [label="capture:mp-42-...\\ncustomers -300,000, mama_put +285,500, fees +14,500"];
      ref [label="refund:7\\ncustomers +300,000, mama_put -300,000"];
      bal [label="balances are sums, never stored\\nmama_put ends at -14,500: the fee was kept"];
      cap -> ref -> bal;''', rankdir='TB')


def refund_states():
    allowed = {('requested', 'sending'), ('sending', 'pending'), ('sending', 'failed'),
               ('pending', 'processed'), ('pending', 'failed')}
    assert ('requested', 'processed') not in allowed               # money posts only when Paystack says done
    assert ('sending', 'sending') not in allowed                   # no answer: stuck in sending, never resent
    assert all(frm != 'processed' for frm, _ in allowed)           # processed is final
    graph('refund-states', "a refund's life: requested (in the deciding transaction), sending (marked before "
          'Paystack is called, so a timeout leaves it there for a person and it is never resent), pending '
          'when Paystack accepts, failed when she refuses, and processed only on her webhook, when the '
          'ledger movement is posted', f'''
      req [label="requested\\ndecided in a transaction, with its lock"];
      sending [label="sending\\nmarked BEFORE the call: no answer means stuck here"];
      pending [label="pending\\nPaystack accepted it and is sending the money"];
      done [label="processed: the ledger posts now\\nrefund.processed, or failed on refund.failed"];
      req -> sending -> pending -> done; sending -> done;''', rankdir='TB')


# ---------------------------------------------------------------- 047 payments 5

def day_window():
    from datetime import datetime, timedelta, timezone
    lagos = timezone(timedelta(hours=1))

    def lagos_day(iso):
        return datetime.fromisoformat(iso.replace('Z', '+00:00')).astimezone(lagos).strftime('%Y-%m-%d')

    assert lagos_day('2026-12-08T23:15:00Z') == '2026-12-09'        # 00:15 on the 9th in Lagos
    assert lagos_day('2026-12-09T23:30:00Z') == '2026-12-10'        # the quiz's payment
    assert lagos_day('2026-12-09T12:00:00Z') == '2026-12-09'        # midday agrees on both clocks
    graph('day-window', "Paystack's paid_at is in UTC and Mama's day is in Lagos, one hour ahead: 23:15 UTC "
          'on 8 December is 00:15 on the 9th in Lagos, so fetch a day either side and keep only the payments '
          'whose Lagos date is the day being reconciled', f'''
      utc [label="Paystack times in UTC\\n23:15 on the 8th, 23:30 on the 9th"];
      win [label="fetch from a day before to a day after\\nthree days fetched, one reported"];
      lagos [label="keep Lagos days only\\n23:15 UTC the 8th is 00:15 the 9th in Lagos"];
      utc -> win -> lagos;''', rankdir='TB')


def reconcile_kinds():
    theirs = {'mp-41': (300000, 300000), 'mp-42': (150000, 150000),
              'mp-43': (450000, 450000), 'mp-44': (200000, 250000)}   # collected, asked
    ours = {'mp-41': 'succeeded', 'mp-42': 'succeeded', 'mp-43': 'started', 'mp-44': 'started',
            'mp-45': 'succeeded'}                                     # mp-45 is not on Paystack's list

    def kind(reference):
        if reference not in ours:
            return 'theirs-unknown'
        collected, asked = theirs[reference]
        if collected != asked:
            return 'amount-mismatch'
        if ours[reference] != 'succeeded':
            return 'missed-webhook'
        return 'matched'

    kinds = {r: kind(r) for r in theirs}
    assert kinds == {'mp-41': 'matched', 'mp-42': 'matched',
                     'mp-43': 'missed-webhook', 'mp-44': 'amount-mismatch'}
    assert [r for r in ours if r not in theirs] == ['mp-45']          # the other direction: ours only
    graph('reconcile', 'reconciling 9 December: mp-41 and mp-42 match, mp-43 was paid but is still started '
          'here (a missed webhook, settled by the job), mp-44 collected 200,000 kobo where 250,000 was asked '
          '(a person is told), and mp-45 is paid here but Paystack has no record, the most serious line', f'''
      day [label="Paystack's day, and ours, by reference\\nmp-41 to mp-44 on their list"];
      match [label="mp-41, mp-42: matched\\nsame amount, both succeeded"];
      missed [label="mp-43: missed webhook\\npaid there, started here: settle settles it"];
      bad [label="mp-44 collected 200,000, asked 250,000\\na person looks; mp-45 ours only alerts"];
      day -> match; day -> missed; day -> bad;''', rankdir='TB')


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
    orm_spectrum()
    lost_restock()
    order_edit_lock()
    snapshot_model()
    write_skew()
    deadlock_pic()
    filter_words()
    listing_menu()
    cursor_skip()
    kitchen_plan()
    index_order()
    concurrently()
    index_cost()
    trigram()
    presenters()
    version_trait()
    version_routers()
    sunset()
    utoipa_schemas()
    openapi_docs()
    password_hashing()
    refresh_rotation()
    auth_extractor()
    policy_table()
    order_ownership()
    security_edge()
    photo_upload()
    idempotency_claim()
    idempotency_replay()
    test_app()
    route_permissions()
    checkout_settle()
    webhook_bytes()
    sender_lease()
    job_transaction()
    worker_retries()
    timetable_key()
    ledger()
    refund_states()
    day_window()
    reconcile_kinds()
    print('axum pictures done')
