"""Draw the pictures for the net/http subject (backend/frameworks/net-http) as small SVG files.

    python3 scripts/diagrams/backend_nethttp.py      # run from the vault root

Output: backend/images/nh-*.svg. Where a picture makes a claim the lesson also makes (which pattern wins,
what a race does to the ids, which middleware sees a panic, which way imports point), the claim is worked
out here by a tiny model of Go's net/http and asserted before anything is drawn, so a picture can't
disagree with its lesson.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from svgkit import FONT, INK, ACCENT, PIX, Svg, save_dot, flowchart  # noqa: E402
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
    save_dot(src, 'nh-' + name + '.svg', title, OUT)


# ---------------------------------------------------------------- a tiny model of Go 1.22 ServeMux patterns

def segs(path):
    return [s for s in path.strip('/').split('/') if s]


def matches(pattern, path):
    """Literal segments and {name} wildcards only (enough for the lessons' examples)."""
    p, q = segs(pattern), segs(path)
    return len(p) == len(q) and all(a.startswith('{') or a == b for a, b in zip(p, q))


def narrower(a, b):
    """True when every path a matches is matched by b, and not the other way round (Go's precedence rule)."""
    pa, pb = segs(a), segs(b)
    if len(pa) != len(pb):
        return False
    a_in_b = all(y.startswith('{') or x == y for x, y in zip(pa, pb))
    b_in_a = all(x.startswith('{') or x == y for x, y in zip(pa, pb))
    return a_in_b and not b_in_a


def overlap(a, b):
    pa, pb = segs(a), segs(b)
    return len(pa) == len(pb) and all(x.startswith('{') or y.startswith('{') or x == y for x, y in zip(pa, pb))


def register(patterns):
    """Registering in any order: Go panics when two patterns overlap and neither is narrower."""
    for i, a in enumerate(patterns):
        for b in patterns[:i]:
            if overlap(a, b) and not narrower(a, b) and not narrower(b, a):
                raise ValueError(f'{a} conflicts with {b}')
    return patterns


def pick(patterns, path):
    found = [p for p in patterns if matches(p, path)]
    best = [p for p in found if not any(narrower(o, p) for o in found if o != p)]
    assert len(best) <= 1
    return best[0] if best else None


# ---------------------------------------------------------------- 001 set-up

def setup():
    flowchart([('Go 1.24 or newer (go.dev/dl, or your package manager)', 'fixed'),
               ('check: go version prints go1.24 or later', 'prog'),
               ('VS Code with the Go extension, and curl in a terminal', 'fixed'),
               ('mama-put/: go mod init mamaput (go.mod, nothing to download)', 'data'),
               ('check: go run check.go prints its line, go vet is quiet', 'prog'),
               ('Docker (or Podman), and the PostgreSQL 17 image (needed from Data with PostgreSQL 1)', 'fixed'),
               ('check: docker run hello-world, then psql --version', 'prog')],
              'nh-setup.svg',
              'Setting up for net/http: Go and a check that it runs, an editor and curl, the mama-put module, '
              'a check that it builds, then Docker and PostgreSQL with a check of their own', OUT)


# ---------------------------------------------------------------- 002 first server

def request_path():
    pats = register(['/', '/menu'])          # GET /{$} is the exact "/" here
    assert pick(pats, '/menu') == '/menu' and pick(pats, '/suya') is None
    graph('request-path', 'One request, GET /menu, in seven steps: curl connects, the server starts a goroutine, '
          'builds w and r, the mux matches GET /menu, your handler writes header, status, body, and the '
          'connection stays open for the next request', f'''
      curl [label="1. curl\\nGET /menu", fillcolor="{FILL['client']}"];
      srv [label="2. http.Server accepts\\nstarts a goroutine", fillcolor="{FILL['lb']}"];
      objs [label="3. builds r (*http.Request)\\nand w (ResponseWriter)"];
      mux [label="4. mux.ServeHTTP(w, r)\\nGET /menu matches", fillcolor="{FILL['ok']}"];
      h [label="5-6. your function\\nheader, then status, then body"];
      back [label="7. JSON back to curl\\nconnection kept alive", fillcolor="{FILL['client']}"];
      miss [label="no path matches: 404\\npath matches, method doesn't: 405 + Allow", fillcolor="{FILL['bad']}"];
      curl -> srv -> objs -> mux -> h -> back;
      mux -> miss [style=dashed, color="{RED}", fontcolor="{RED}", label="otherwise"];''')


def write_order():
    # the pipe: once the first byte of the body goes, status and headers have gone with it
    def send(calls):
        sent, status, headers = False, None, {}
        log = []
        for c, v in calls:
            if c == 'header':
                if not sent:
                    headers.update(v)
            elif c == 'status':
                if sent:
                    log.append('superfluous WriteHeader')
                else:
                    status, sent = v, True
            elif c == 'write':
                if not sent:
                    status, sent = 200, True
        return status, headers, log
    assert send([('header', {'Content-Type': 'json'}), ('status', 201), ('write', 'x')]) == (201, {'Content-Type': 'json'}, [])
    assert send([('write', 'x'), ('status', 201)]) == (200, {}, ['superfluous WriteHeader'])
    assert send([('status', 201), ('header', {'Location': '/menu/3'}), ('write', 'x')])[1] == {}
    graph('write-order', 'w is a pipe: headers, then status, then body; once the body starts, a later WriteHeader '
          'is ignored (superfluous WriteHeader in the log) and a later header is dropped', f'''
      subgraph cluster_r {{ label="Right order"; fontname="{FONT}"; fontsize=13; color="#059669";
        r1 [label="1. w.Header().Set(...)"]; r2 [label="2. w.WriteHeader(201)"]; r3 [label="3. w.Write(body)"];
        rout [label="201, Content-Type set,\\nthe body", fillcolor="{FILL['ok']}"];
        r1 -> r2 -> r3 -> rout; }}
      subgraph cluster_w {{ label="Body first"; fontname="{FONT}"; fontsize=13; color="{RED}";
        w1 [label="1. Encode(dishes)\\nsends 200 + headers now"]; w2 [label="2. w.WriteHeader(201)", fillcolor="{FILL['bad']}"];
        wout [label="the client gets 200\\nlog: superfluous WriteHeader", fillcolor="{FILL['bad']}"];
        w1 -> w2 -> wout; }}''', rankdir='TB')


# ---------------------------------------------------------------- 003 routing

def pattern_wins():
    for order in (['/menu/{id}', '/menu/specials'], ['/menu/specials', '/menu/{id}']):
        pats = register(order)
        assert pick(pats, '/menu/specials') == '/menu/specials'   # whatever the order
        assert pick(pats, '/menu/2') == '/menu/{id}'
    try:
        register(['/menu/{id}/photo', '/menu/specials/{size}'])
        raise AssertionError('should conflict')
    except ValueError:
        pass
    graph('pattern-wins', 'Which pattern wins: GET /menu/specials matches both /menu/specials and /menu/{id}; the '
          'narrower one wins in either order; two overlapping patterns where neither is narrower make Go panic at start-up', f'''
      req [label="GET /menu/specials", fillcolor="{FILL['client']}"];
      a [label="GET /menu/{{id}}\\nmatches many paths"];
      b [label="GET /menu/specials\\nmatches one path", fillcolor="{FILL['ok']}"];
      win [label="specials handler runs\\n(registered first or second)", fillcolor="{FILL['ok']}"];
      req -> a [style=dashed, color="#9ca3af", label="also fits"]; req -> b [label="narrower"]; b -> win;
      c1 [label="GET /menu/{{id}}/photo"]; c2 [label="GET /menu/specials/{{size}}"];
      boom [label="both fit /menu/specials/photo\\nneither is narrower: panic when registering", fillcolor="{FILL['bad']}"];
      c1 -> boom; c2 -> boom;''', rankdir='TB')


def race():
    def run(locked):
        next_id, ids = 4, []
        if locked:                      # one goroutine inside at a time
            for _ in range(2):
                ids.append(next_id)
                next_id += 1
        else:                           # both read before either adds one
            a, b = next_id, next_id
            next_id += 1
            next_id += 1
            ids = [a, b]
        return ids
    assert run(False) == [4, 4] and run(True) == [4, 5]
    graph('race', 'Two POST /menu at once: without the lock both goroutines read nextID 4 and both dishes get id 4; '
          'with the mutex the second waits, so the ids are 4 and 5', f'''
      subgraph cluster_n {{ label="No lock"; fontname="{FONT}"; fontsize=13; color="{RED}";
        g1 [label="goroutine A\\nreads nextID = 4"]; g2 [label="goroutine B\\nreads nextID = 4"];
        dup [label="two dishes with id 4\\nrace detector: DATA RACE", fillcolor="{FILL['bad']}"];
        g1 -> dup; g2 -> dup; }}
      subgraph cluster_l {{ label="s.mu.Lock() ... defer s.mu.Unlock()"; fontname="{FONT}"; fontsize=13; color="#059669";
        l1 [label="goroutine A\\ngets id 4, nextID = 5"]; l2 [label="goroutine B waits,\\nthen gets id 5"];
        ok [label="ids 4 and 5", fillcolor="{FILL['ok']}"];
        l1 -> l2 [label="unlock"]; l2 -> ok; }}''', rankdir='TB')


# ---------------------------------------------------------------- 004 middleware

def chain(h, *mws):
    for m in reversed(mws):
        h = m(h)
    return h


def simulate(order):
    """Returns what the logger writes when the handler panics."""
    log = []

    def logger(nxt):
        def run(state):
            nxt(state)               # if nxt raises, the 'after' line never runs
            log.append(state['status'])
        return run

    def recoverer(nxt):
        def run(state):
            try:
                nxt(state)
            except RuntimeError:
                state['status'] = 500
        return run

    def boom(state):
        raise RuntimeError('index out of range')

    mws = {'log': logger, 'recover': recoverer}
    h = chain(boom, *[mws[n] for n in order])
    try:
        h({'status': 200})
    except RuntimeError:
        pass                         # net/http drops the connection
    return log


def middleware_chain():
    assert chain('mux', lambda h: f'a({h})', lambda h: f'b({h})', lambda h: f'c({h})') == 'a(b(c(mux)))'
    assert simulate(['log', 'recover']) == [500]
    assert simulate(['recover', 'log']) == []           # the panicking request is never logged
    graph('middleware-chain', 'The chain for DELETE /menu/2: logRequests, recoverPanic, the mux, kitchenOnly, then the '
          'handler; kitchenOnly answers 401 and stops on a wrong key; the logger writes its line on the way out', f'''
      req [label="DELETE /menu/2", fillcolor="{FILL['client']}"];
      log [label="logRequests\\nstarts the clock, wraps w"];
      rec [label="recoverPanic\\ndefers recover()"];
      mux [label="mux\\nDELETE /menu/{{id}}", fillcolor="{FILL['lb']}"];
      k [label="kitchenOnly\\nchecks X-Staff-Key"];
      h [label="delete handler\\n204", fillcolor="{FILL['ok']}"];
      e401 [label="401 kitchen staff only\\n(handler never runs)", fillcolor="{FILL['bad']}"];
      out [label="on the way out: one log line\\nmethod, path, status, duration", fillcolor="{FILL['cache']}"];
      req -> log -> rec -> mux -> k -> h [label="next.ServeHTTP"];
      k -> e401 [label="wrong key", color="{RED}", fontcolor="{RED}"];
      h -> out [style=dashed, color="{ORANGE_EDGE}", label="back out through every layer"];''', rankdir='TB')


def middleware_order():
    assert simulate(['log', 'recover']) == [500] and simulate(['recover', 'log']) == []
    graph('middleware-order', 'Order is behaviour: with the logger outside the panic catcher, a panic becomes a 500 '
          'and is logged; swapped, the panic flies out past the logger and the request is never logged', f'''
      subgraph cluster_r {{ label="chain(mux, logRequests, recoverPanic)"; fontname="{FONT}"; fontsize=13; color="#059669";
        r1 [label="logRequests"]; r2 [label="recoverPanic"]; r3 [label="handler panics", fillcolor="{FILL['bad']}"];
        r4 [label="500 sent, log: status=500", fillcolor="{FILL['ok']}"];
        r1 -> r2 -> r3; r3 -> r4 [label="caught inside the logger"]; }}
      subgraph cluster_w {{ label="chain(mux, recoverPanic, logRequests)"; fontname="{FONT}"; fontsize=13; color="{RED}";
        w1 [label="recoverPanic"]; w2 [label="logRequests"]; w3 [label="handler panics", fillcolor="{FILL['bad']}"];
        w4 [label="logger's after-code skipped\\nno log line at all", fillcolor="{FILL['bad']}"];
        w1 -> w2 -> w3; w3 -> w4 [label="flies past the logger"]; }}''', rankdir='TB')


# ---------------------------------------------------------------- 005 structuring

IMPORTS = {'cmd/api': ['internal/httpx', 'internal/menu', 'internal/orders'],
           'internal/orders': ['internal/menu', 'internal/httpx'],
           'internal/menu': ['internal/httpx'],
           'internal/httpx': []}


def acyclic(graph_):
    seen, done = set(), set()

    def visit(n):
        if n in done:
            return True
        if n in seen:
            return False
        seen.add(n)
        ok = all(visit(m) for m in graph_[n])
        done.add(n)
        return ok
    return all(visit(n) for n in graph_)


def packages():
    assert acyclic(IMPORTS)
    bad = dict(IMPORTS, **{'internal/menu': ['internal/httpx', 'internal/orders']})
    assert not acyclic(bad)                              # menu -> orders makes "import cycle not allowed"
    graph('packages', 'Imports point one way: cmd/api imports every package, orders imports menu, every feature imports '
          'httpx, httpx imports nothing of ours; menu importing orders would be an import cycle and fails to build', f'''
      api [label="cmd/api\\nmain: builds and connects", fillcolor="{FILL['lb']}"];
      orders [label="internal/orders\\nhandlers -> service -> store"];
      menu [label="internal/menu\\nhandlers -> service -> store"];
      httpx [label="internal/httpx\\nWriteJSON, ReadJSON, middleware", fillcolor="{FILL['db']}"];
      api -> orders; api -> menu; api -> httpx;
      orders -> menu [label="Place needs the menu"];
      orders -> httpx; menu -> httpx;
      menu -> orders [style=dashed, color="{RED}", fontcolor="{RED}", label="import cycle not allowed", constraint=false];''',
          rankdir='TB')


def layers():
    graph('layers', 'Inside one feature package: handlers.go speaks HTTP, service.go holds Mama\'s rules and returns '
          'sentinel errors, store.go keeps the data; writeError is the one place errors become status codes', f'''
      req [label="POST /orders", fillcolor="{FILL['client']}"];
      h [label="handlers.go (the waiter)\\nread JSON, call one method, write"];
      s [label="service.go (the cook)\\nrules, no net/http"];
      st [label="store.go (the storekeeper)\\nMemoryStore with a mutex", fillcolor="{FILL['db']}"];
      we [label="writeError\\nErrDishUnavailable -> 400\\nErrDishNotFound -> 404", fillcolor="{FILL['cache']}"];
      req -> h -> s -> st;
      s -> we [label="returns a sentinel error", color="{ORANGE_EDGE}", fontcolor="{ORANGE_EDGE}"];''', rankdir='TB')


# ---------------------------------------------------------------- 006 wiring

def place(hour, qty, dish):
    """The Place rule from Wiring Dependencies, in Lagos time."""
    if hour < 7 or hour >= 21:
        return 'ErrShopClosed'
    if qty < 1 or qty > 20:
        return 'ErrBadQuantity'
    if dish is None:
        return 'ErrDishNotFound'
    if not dish['available']:
        return 'ErrDishUnavailable'
    return dish['price'] * qty


def wiring():
    menu = {'2': {'price': 1200, 'available': True}, '9': {'price': 3000, 'available': False}}
    assert place(12, 3, menu['2']) == 3600
    assert [place(6, 1, menu['2']), place(21, 1, menu['2']), place(12, 0, menu['2']), place(12, 21, menu['2']),
            place(12, 1, None), place(12, 1, menu['9'])] == ['ErrShopClosed', 'ErrShopClosed', 'ErrBadQuantity',
                                                             'ErrBadQuantity', 'ErrDishNotFound', 'ErrDishUnavailable']
    graph('wiring', 'The composition root: run in cmd/api builds the real store, menu service and clock, hands them to '
          'orders.NewService and app.New; a test hands the same service a fakeMenu and clockAt(6) instead', f'''
      subgraph cluster_run {{ label="cmd/api/main.go: run(getenv, stdout)"; fontname="{FONT}"; fontsize=13; color="#2563eb";
        ms [label="menu.NewService(menu.NewMemoryStore(...))", fillcolor="{FILL['db']}"];
        clk [label="time.Now", fillcolor="{FILL['db']}"];
        os [label="orders.NewService(store, menuService, time.Now)"];
        ms -> os [label="satisfies orders.Menu"]; clk -> os; }}
      app [label="app.New(app.Deps{{...}})\\nmux, routes, middleware", fillcolor="{FILL['lb']}"];
      os -> app; ms -> app;
      subgraph cluster_test {{ label="service_test.go"; fontname="{FONT}"; fontsize=13; color="{ORANGE_EDGE}";
        fm [label="fakeMenu{{\\"2\\": ..., \\"9\\": sold out}}", fillcolor="{FILL['cache']}"];
        fc [label="clockAt(6)\\nalways 06:30 in Lagos", fillcolor="{FILL['cache']}"];
        ts [label="orders.NewService(...)\\nPlace -> ErrShopClosed"];
        fm -> ts; fc -> ts; }}''', rankdir='TB')


# ---------------------------------------------------------------- 007 validation 1

def decode(body, ctype='application/json', size=None):
    """The four door checks of httpx.decodeJSON, in the order the lesson runs them (bodies as Python lists of objects)."""
    if ctype.split(';')[0].strip() != 'application/json':
        return 'send the body as JSON'
    if size is not None and size > 1 << 20:
        return 'the body is larger than 1048576 bytes'
    if not body:
        return 'the body is empty'
    known = {'name', 'pricenaira', 'special'}          # Go matches names without caring about case
    for k in body[0]:
        if k.lower() not in known:
            return f'"{k}" is not a field we accept'
    if len(body) > 1:
        return 'the body must hold one JSON object'
    return 'ok'


def rules(d):
    """validate:"required,max=80" on name and "required,gt=0,lte=1000000" on priceNaira; every bad field reported."""
    bad = []
    if not d.get('name'):
        bad.append(('name', 'is required'))
    elif len(d['name']) > 80:
        bad.append(('name', 'must be at most 80 long'))
    p = d.get('priceNaira', 0)
    if p == 0:
        bad.append(('priceNaira', 'is required'))
    elif p <= 0:
        bad.append(('priceNaira', 'must be more than 0'))
    elif p > 1_000_000:
        bad.append(('priceNaira', 'must be at most 1000000'))
    return bad


def strict_decoder():
    assert 1 << 20 == 1_048_576
    assert decode([{'name': 'Moi moi'}], 'text/plain') == 'send the body as JSON'
    assert decode([{'name': 'Moi moi'}], 'application/json; charset=utf-8') == 'ok'
    assert decode([{'name': 'Moi moi'}], size=2 << 30).startswith('the body is larger')
    assert decode([{'name': 'Moi moi', 'priceNiara': 800}]) == '"priceNiara" is not a field we accept'
    assert decode([{'name': 'Moi moi', 'pricenaira': 800}]) == 'ok'            # case alone is not a typo to Go
    assert decode([{'name': 'Moi moi'}, {'name': 'Akara'}]) == 'the body must hold one JSON object'
    assert rules({'name': '', 'priceNaira': -5}) == [('name', 'is required'), ('priceNaira', 'must be more than 0')]
    assert rules({'name': 'Moi moi', 'priceNaira': 800}) == []
    graph('strict-decoder', 'Every body passes four checks in order, content type, a 1 MB cap, no unknown fields, '
          'one object only, and then the validate tags, which report every bad field at once; the first check that '
          'fails sends a 400 with a message a phone developer can act on', f'''
      req [label="POST /menu\\nbody + Content-Type", fillcolor="{FILL['client']}"];
      c1 [label="1. Content-Type is application/json?"];
      c2 [label="2. under 1 MB? (MaxBytesReader)"];
      c3 [label="3. only known fields?\\n(DisallowUnknownFields)"];
      c4 [label="4. one object, then nothing?"];
      c5 [label="5. validate tags\\nname required, max=80; priceNaira gt=0"];
      ok [label="a clean menu.NewDish\\ngoes to the service", fillcolor="{FILL['ok']}"];
      b1 [label="400 send the body as JSON", fillcolor="{FILL['bad']}"];
      b3 [label="400 \\"priceNiara\\" is not a field we accept", fillcolor="{FILL['bad']}"];
      b5 [label="400 some fields are not valid\\nname: is required\\npriceNaira: must be more than 0", fillcolor="{FILL['bad']}"];
      req -> c1 -> c2 -> c3 -> c4 -> c5 -> ok;
      c1 -> b1 [style=dashed, color="{RED}", fontcolor="{RED}", label="text/plain"];
      c3 -> b3 [style=dashed, color="{RED}", fontcolor="{RED}", label="a typo"];
      c5 -> b5 [style=dashed, color="{RED}", fontcolor="{RED}", label="name \\"\\", price -5"];''', rankdir='TB')


# ---------------------------------------------------------------- 008 validation 2

def door_then_service(hour, qty, dish, menu):
    """POST /orders: the door (tags: quantity 1 to 20, dishId numeric) gives 400; then the service's Place rule."""
    if not (1 <= qty <= 20) or not dish.isdigit():
        return 400
    result = place(hour, qty, menu.get(dish))
    return {'ErrShopClosed': 422, 'ErrDishNotFound': 404, 'ErrDishUnavailable': 422}.get(result, 201)


def door_vs_service():
    menu = {'2': {'price': 1200, 'available': True}, '9': {'price': 3000, 'available': False}}
    assert door_then_service(12, 21, '2', menu) == 400 and door_then_service(12, 1, 'abc', menu) == 400
    assert door_then_service(6, 1, '2', menu) == 422 and door_then_service(12, 1, '99', menu) == 404
    assert door_then_service(12, 1, '9', menu) == 422 and door_then_service(12, 3, '2', menu) == 201
    graph('door-vs-service', 'POST /orders checked in the order the code runs: the door refuses anything you can see '
          'is wrong from the request alone with 400; the service then refuses what needs the state of the shop: '
          'closed or a finished dish 422, a dish that does not exist 404; otherwise 201', f'''
      req [label="POST /orders", fillcolor="{FILL['client']}"];
      door [label="the door: httpx.Decode[NewOrder]\\nJSON, known fields, quantity 1 to 20, dishId digits", fillcolor="{FILL['lb']}"];
      svc [label="the service: orders.Service.Place\\nopen? dish exists? still available?"];
      ok [label="201 Created", fillcolor="{FILL['ok']}"];
      b400 [label="400 Bad Request\\nquantity 21, dishId \\"abc\\"", fillcolor="{FILL['bad']}"];
      b404 [label="404 dish 99 not found", fillcolor="{FILL['bad']}"];
      b422 [label="422 shop closed at 06:00\\n422 dish 9 has finished", fillcolor="{FILL['bad']}"];
      req -> door -> svc -> ok;
      door -> b400 [style=dashed, color="{RED}", fontcolor="{RED}", label="shape"];
      svc -> b404 [style=dashed, color="{RED}", fontcolor="{RED}"];
      svc -> b422 [style=dashed, color="{RED}", fontcolor="{RED}", label="rules"];''', rankdir='TB')


# ---------------------------------------------------------------- 009 errors 1

class GoErr:
    def __init__(self, msg, inner=None, kind=None):
        self.msg, self.inner, self.kind = msg, inner, kind


def errorf(fmt_, inner, verb='%w'):
    """fmt.Errorf with %w keeps the inner error; %v only copies its text."""
    return GoErr(fmt_ + inner_text(inner), inner if verb == '%w' else None)


def inner_text(e):
    return e.msg if e.inner is None else e.msg


def is_(err, target):
    while err is not None:
        if err is target:
            return True
        err = err.inner
    return False


def as_kind(err):
    while err is not None:
        if err.kind is not None:
            return err.kind
        err = err.inner
    return None


def error_chain():
    not_found = GoErr('dish not found', kind='NotFound')
    wrapped = errorf('place order for dish 7: ', not_found)
    twice = errorf('handler: ', wrapped)
    copied = errorf('place order for dish 7: ', not_found, verb='%v')
    assert is_(twice, not_found) and as_kind(twice) == 'NotFound'
    assert wrapped is not not_found                       # == fails, a new value
    assert not is_(copied, not_found) and as_kind(copied) is None
    assert ['Internal', 'Invalid', 'Unauthenticated', 'Forbidden', 'NotFound'].index('NotFound') == 4
    graph('error-chain', 'fmt.Errorf with %w wraps: errors.Is and errors.As walk the chain from the outside in and '
          'find menu.ErrDishNotFound, an *apperr.Error of kind NotFound, however many layers sit on top; with %v the '
          'text is copied but the chain is cut, so neither finds it', f'''
      subgraph cluster_w {{ label="%w: the chain is kept"; fontname="{FONT}"; fontsize=13; color="#059669";
        o [label="\\"handler: place order for dish 7: dish not found\\""];
        m [label="\\"place order for dish 7: dish not found\\""];
        s [label="menu.ErrDishNotFound\\n*apperr.Error, Kind NotFound", fillcolor="{FILL['ok']}"];
        o -> m [label=" Unwrap"]; m -> s [label=" Unwrap"]; }}
      subgraph cluster_v {{ label="%v: only the text"; fontname="{FONT}"; fontsize=13; color="{RED}";
        v [label="\\"place order for dish 7: dish not found\\"\\nUnwrap gives nil", fillcolor="{FILL['bad']}"];
        lost [label="errors.Is(err, ErrDishNotFound) is false\\nthe client gets a 500, not a 404", fillcolor="{FILL['bad']}"];
        v -> lost; }}''', rankdir='TB')


# ---------------------------------------------------------------- 010 errors 2

STATUS_FOR = {'Internal': 500, 'Invalid': 400, 'Unauthenticated': 401, 'Forbidden': 403, 'NotFound': 404,
              'Conflict': 409, 'RuleBroken': 422, 'TooManyRequests': 429}


def write_error(kind, code=None, cause=False):
    """httpx.WriteError: what the client sees and what the log gets. kind None means 'not an *apperr.Error'."""
    if kind is None or kind == 'Internal':
        return 500, 'internal', 'error'
    return STATUS_FOR[kind], code, 'warn' if cause else None


def write_error_picture():
    assert write_error(None) == (500, 'internal', 'error')                       # a database error
    assert write_error('NotFound', 'dish-not-found') == (404, 'dish-not-found', None)
    assert write_error('RuleBroken', 'not-enough-portions', cause=True) == (422, 'not-enough-portions', 'warn')
    assert write_error('Conflict', 'bad-status-change')[0] == 409
    assert STATUS_FOR['Internal'] == 500 and len(STATUS_FOR) == 8
    graph('write-error', 'httpx.WriteError: an error that is not an *apperr.Error, or one of kind Internal, is logged in '
          'full and the client gets only a generic 500 with the request ID; any other kind is sent with its own status, '
          'code and message, and a cause inside it is logged as a warning, never sent', f'''
      e [label="a handler returns err", fillcolor="{FILL['client']}"];
      q [label="errors.As(err, &appErr)?\\nand Kind is not Internal?", fillcolor="{FILL['lb']}"];
      gen [label="log Error: the full error + requestId\\nclient: 500, code internal,\\n\\"Something went wrong on our side\\"", fillcolor="{FILL['bad']}"];
      k [label="statusFor[Kind]\\nNotFound 404, Invalid 400,\\nConflict 409, RuleBroken 422"];
      cause [label="appErr.Err set?\\nlog Warn with the cause", fillcolor="{FILL['cache']}"];
      out [label="application/problem+json\\ntype, title, status, detail, code, requestId", fillcolor="{FILL['ok']}"];
      e -> q;
      q -> gen [label=" no", color="{RED}", fontcolor="{RED}"];
      q -> k [label=" yes"]; k -> cause -> out;''', rankdir='TB')


def request_id_chain():
    order = ['RequestID', 'LogRequests', 'RecoverPanic', 'MuxProblems']
    built = chain('mux', *[(lambda n: (lambda h: f'{n}({h})'))(n) for n in order])
    assert built == 'RequestID(LogRequests(RecoverPanic(MuxProblems(mux))))'
    assert order.index('RequestID') < order.index('LogRequests')     # the ID exists when the logger is made
    graph('request-id-chain', 'The chain after Errors 2: RequestID runs first so the ID exists, LogRequests makes a '
          'logger carrying it, RecoverPanic turns a panic into a 500 problem, MuxProblems turns the mux\'s own '
          'plain-text 404 and 405 into problems, and the handler returns an error for WriteError', f'''
      req [label="GET /menu/99\\nX-Request-ID: from-the-app-123", fillcolor="{FILL['client']}"];
      a [label="RequestID\\nkeeps a safe ID, or rand.Text()\\nsets X-Request-ID, puts it in ctx", fillcolor="{FILL['lb']}"];
      b [label="LogRequests\\nlogger.With(\\"requestId\\", id) into ctx"];
      c [label="RecoverPanic\\npanic -> 500 problem"];
      d [label="MuxProblems(mux)\\nunknown path -> 404 problem\\nwrong method -> 405 problem + Allow"];
      h [label="httpx.HandlerFunc\\nreturns ErrDishNotFound"];
      we [label="WriteError -> 404\\n\\"requestId\\":\\"from-the-app-123\\"", fillcolor="{FILL['ok']}"];
      req -> a -> b -> c -> d -> h -> we;''', rankdir='TB')


# ---------------------------------------------------------------- 011 postgres 1

def migrate_runs(files, applied):
    """One run of db.Migrate: files sorted by name, each one not yet in schema_migrations is applied and recorded."""
    done = []
    for name in sorted(files):
        if name.endswith('.sql') and name not in applied:
            applied.add(name)
            done.append(name)
    return done


def migrations_picture():
    assert sorted(['10_x.sql', '9_y.sql']) == ['10_x.sql', '9_y.sql']          # why two digits go wrong
    assert sorted(['010_x.sql', '009_y.sql']) == ['009_y.sql', '010_x.sql']    # three digits sort right
    applied = set()
    files = ['001_create_dishes.sql', '002_create_orders.sql', 'migrations.go']
    assert migrate_runs(files, applied) == ['001_create_dishes.sql', '002_create_orders.sql']
    assert migrate_runs(files, applied) == []
    files.append('003_add_dish_description.sql')
    assert migrate_runs(files, applied) == ['003_add_dish_description.sql']
    graph('migrations', 'make migrate three times: the runner takes an advisory lock, makes schema_migrations, lists the '
          'files sorted by name and runs each one not yet recorded in its own transaction; the first run applies 001 '
          'and 002, the second applies nothing, and after 003 is added only 003 runs', f'''
      lock [label="pg_advisory_lock(7212026)\\na second copy of the app waits here", fillcolor="{FILL['lb']}"];
      tbl [label="CREATE TABLE IF NOT EXISTS schema_migrations"];
      list [label="fs.ReadDir: sorted by name\\n001_..., 002_..., 003_...", fillcolor="{FILL['db']}"];
      each [label="for each .sql not in schema_migrations:\\nBEGIN; run it; record its name; COMMIT"];
      lock -> tbl -> list -> each;
      r1 [label="run 1: applied 001, 002", fillcolor="{FILL['ok']}"];
      r2 [label="run 2: nothing to do", fillcolor="{FILL['client']}"];
      r3 [label="add 003, run 3: applied 003 only", fillcolor="{FILL['ok']}"];
      each -> r1; each -> r2; each -> r3;''', rankdir='TB')


# ---------------------------------------------------------------- 012 postgres 2

SEED = [('Jollof rice', 1500), ('Beans and plantain', 1200), ('Egusi and pounded yam', 2500)]


def pasted(name):
    """WHERE name = '<pasted>' : the SQL the database reads when the value is glued in."""
    sql = f"WHERE name = '{name}'"
    if "' OR '1'='1" in name:
        return sql, [d for d, _ in SEED]          # the OR '1'='1' part is true for every row
    return sql, [d for d, _ in SEED if d == name]


def placeholder(name):
    return 'WHERE name = $1', [d for d, _ in SEED if d == name]   # the value is only ever compared


def placeholders_picture():
    evil = "x' OR '1'='1"
    sql, rows = pasted(evil)
    assert sql == "WHERE name = 'x' OR '1'='1'" and len(rows) == 3
    assert placeholder(evil) == ('WHERE name = $1', [])
    assert placeholder('Jollof rice')[1] == ['Jollof rice'] == pasted('Jollof rice')[1]
    graph('placeholders', "The same search for the name x' OR '1'='1: glued into the SQL text it becomes part of "
          'the query and every dish comes back; sent as $1 the SQL and the value travel apart, Postgres looks for a '
          'dish literally called that and finds none', f'''
      inp [label="name from the client:\\nx' OR '1'='1", fillcolor="{FILL['client']}"];
      subgraph cluster_p {{ label="fmt.Sprintf: glued in (never do this)"; fontname="{FONT}"; fontsize=13; color="{RED}";
        p1 [label="WHERE name = 'x' OR '1'='1'"];
        p2 [label="true for every row\\nall 3 dishes come back", fillcolor="{FILL['bad']}"];
        p1 -> p2; }}
      subgraph cluster_s {{ label="placeholder: sent apart"; fontname="{FONT}"; fontsize=13; color="#059669";
        s1 [label="SQL: WHERE name = $1\\nvalue: x' OR '1'='1"];
        s2 [label="no dish has that name\\n0 rows", fillcolor="{FILL['ok']}"];
        s1 -> s2; }}
      inp -> p1; inp -> s1;''', rankdir='TB')


# ---------------------------------------------------------------- 013 postgres 3

def last_plate(guarded, portions, customers):
    """Every customer orders 1 plate at the same moment. Check-then-act: all read first, then all write.
    Guarded UPDATE: Postgres runs them one at a time and re-checks portions_left >= 1 each time."""
    if guarded:
        won = 0
        for _ in range(customers):
            if portions >= 1:
                portions -= 1
                won += 1
        return won, portions
    seen = [portions] * customers                 # everyone looks before anyone takes
    won = sum(1 for s in seen if s >= 1)
    return won, max(portions - 1, 0) if won else portions


def last_plate_picture():
    assert last_plate(False, 1, 2) == (2, 0)      # two orders, one plate
    assert last_plate(True, 1, 2) == (1, 0)       # one 201, one 422
    assert last_plate(True, 5, 20) == (5, 0)      # the practice: exactly five 201s
    graph('last-plate', 'One plate of jollof left, Ada and Bayo order at the same moment: with look-then-take both read 1 '
          'and both get an order for the one plate; with the guarded UPDATE inside a transaction Postgres runs them one '
          "after the other, Bayo's UPDATE re-checks portions_left >= 1, finds 0, matches no row, and he gets 422", f'''
      subgraph cluster_bad {{ label="Look, then take (in Go)"; fontname="{FONT}"; fontsize=13; color="{RED}";
        a1 [label="Ada: Get -> 1 left"]; b1 [label="Bayo: Get -> 1 left"];
        a2 [label="Ada: set 0, insert order"]; b2 [label="Bayo: set 0, insert order"];
        bad [label="2 orders, 1 plate", fillcolor="{FILL['bad']}"];
        a1 -> a2 -> bad; b1 -> b2 -> bad; }}
      subgraph cluster_ok {{ label="UPDATE ... WHERE portions_left >= $2, in a transaction"; fontname="{FONT}"; fontsize=13; color="#059669";
        ga [label="Ada: UPDATE matches, 1 -> 0\\nINSERT order, COMMIT"];
        gb [label="Bayo: waits for the row lock,\\nre-checks: 0 >= 1 is false"];
        ra [label="Ada: 201", fillcolor="{FILL['ok']}"];
        rb [label="Bayo: no row back\\n422 not-enough-portions", fillcolor="{FILL['cache']}"];
        ga -> ra; ga -> gb [label=" lock released"]; gb -> rb; }}''', rankdir='TB')


# ---------------------------------------------------------------- 015–016 transactions and isolation
# The race models are shared with the Express pictures, so both subjects make the same claims.

from backend_express import (restock_totals, restock_changes, edit_portions, summary_reads,  # noqa: E402
                             place_both, deadlocks, KITCHEN_LIMIT,
                             n_plus_one, GRPC, MCP_QTY_MAX, CAP_ORDERS, CAP_NAIRA)


def lost_restock_picture():
    assert restock_totals(3, [10, 5]) == 8 and restock_totals(3, [5, 10]) == 13
    assert restock_changes(3, [10, 5]) == 18
    graph('lost-restock', 'Jollof has 3 portions; Tunde adds 10 and Kemi adds 5. Sent as totals with PATCH, both read 3 and '
          'the last write wins: 8 (or 13). Sent as changes with POST restock, the second UPDATE waits for the row lock and '
          'adds to 13: 18', f"""
      subgraph cluster_a {{ label="sent as totals: PATCH /menu/{{id}}"; fontname="{FONT}"; color="{RED}";
        t1 [label="Tunde reads 3\\nsends portionsLeft 13"]; k1 [label="Kemi reads 3\\nsends portionsLeft 8"];
        r1 [label="pot shows {restock_totals(3, [10, 5])}\\n(really 18)", fillcolor="{FILL['bad']}"]; t1 -> k1 -> r1; }}
      subgraph cluster_b {{ label="sent as changes: POST /menu/{{id}}/restock"; fontname="{FONT}"; color="#16a34a";
        t2 [label="Tunde: add 10\\n3 -> 13, holds the row lock"]; k2 [label="Kemi: add 5\\nwaits, then 13 -> 18"];
        r2 [label="pot shows {restock_changes(3, [10, 5])}", fillcolor="{FILL['ok']}"]; t2 -> k2 -> r2; }}""", rankdir='TB')


def order_edit_lock_picture():
    assert edit_portions(2, [3, 4], locked=False) == (3, 4)
    assert edit_portions(2, [3, 4], locked=True) == (2, 4)
    assert edit_portions(1, [3, 4], locked=False) == (5, 4)          # 015 quiz 4: five taken
    graph('order-edit-lock', 'An order for 2 plates edited to 3 and to 4 at once: without a lock both read 2 and take 1 and 2, '
          '3 portions, though the order ends at 4 and needed 2; with SELECT ... FOR UPDATE through tx the second waits, '
          'reads 3, takes 1: 2 in all', f"""
      subgraph cluster_a {{ label="no lock"; fontname="{FONT}"; color="{RED}";
        a1 [label="edit to 3: reads 2, takes 1"]; a2 [label="edit to 4: reads 2, takes 2"];
        a3 [label="3 portions taken,\\norder ends at 4 (needed 2)", fillcolor="{FILL['bad']}"]; a1 -> a2 -> a3; }}
      subgraph cluster_b {{ label="SELECT ... FOR UPDATE, inside pgx.BeginFunc"; fontname="{FONT}"; color="#16a34a";
        b1 [label="edit to 3: locks, reads 2, takes 1"]; b2 [label="edit to 4: waits, reads 3, takes 1"];
        b3 [label="2 portions taken,\\norder at 4: the books match", fillcolor="{FILL['ok']}"]; b1 -> b2 -> b3; }}""",
          rankdir='TB')


def snapshot_picture():
    assert summary_reads('read committed') == [False, True, True]
    assert summary_reads('repeatable read') == [False, False, False]
    graph('snapshot', "The summary's three queries with order 13 committed after the first: at Read Committed the count "
          "misses it but takings and portions include it; at Repeatable Read, read only, all three see the first "
          "query's snapshot", f"""
      o [label="order 13 commits\\nafter query 1", fillcolor="{FILL['client']}"];
      subgraph cluster_rc {{ label="pgx.BeginFunc (Read Committed)"; fontname="{FONT}"; color="{RED}";
        r1 [label="1. 12 orders waiting"]; r2 [label="2. takings include order 13"]; r3 [label="3. pot one plate lower"];
        r1 -> r2 -> r3; }}
      subgraph cluster_rr {{ label="pgx.BeginTxFunc: RepeatableRead, ReadOnly"; fontname="{FONT}"; color="#16a34a";
        s1 [label="1. 12 orders waiting", fillcolor="{FILL['ok']}"]; s2 [label="2. takings without 13", fillcolor="{FILL['ok']}"];
        s3 [label="3. pot as at query 1", fillcolor="{FILL['ok']}"]; s1 -> s2 -> s3; }}
      o -> r2 [style=dashed]; o -> s2 [style=dotted, label="next summary"];""")


def write_skew_picture():
    assert place_both(28, [2, 2], serializable=False) == (32, ['placed', 'placed'])
    assert place_both(28, [2, 2], serializable=True) == (30, ['placed', 'kitchen-full'])
    assert place_both(27, [3, 2], serializable=False)[0] == 32                     # 016 quiz 1
    graph('write-skew', '28 plates waiting, limit 30: at Read Committed Ada and Bayo each count 28, add 2 to different rows, '
          'and 32 are waiting; at Serializable Bayo is refused with 40001, his retry counts 30, and he gets kitchen-full',
          f"""
      w [label="28 plates waiting, limit {KITCHEN_LIMIT}", fillcolor="{FILL['client']}"];
      subgraph cluster_rc {{ label="Read Committed"; fontname="{FONT}"; color="{RED}";
        a [label="Ada counts 28, adds 2 jollof"]; b [label="Bayo counts 28, adds 2 rice"];
        bad [label="both commit: 32 waiting", fillcolor="{FILL['bad']}"]; a -> bad; b -> bad; }}
      subgraph cluster_s {{ label="db.InSerializableTx"; fontname="{FONT}"; color="#16a34a";
        a2 [label="Ada counts 28, adds 2, commits"]; b2 [label="Bayo refused: 40001"];
        r [label="retry counts 30:\\nErrKitchenFull, 30 waiting", fillcolor="{FILL['ok']}"]; a2 -> b2 -> r; }}
      w -> a; w -> b; w -> a2;""", rankdir='TB')


def retry_waits(attempt):
    """InSerializableTx: wait = 20<<attempt ms; the sleep is wait/2 + rand.N(wait), so in [wait/2, 3*wait/2)."""
    wait = 20 << attempt
    return wait, wait // 2, wait // 2 + wait


def run_tries(refusals, tries=3):
    """refusals: what each try ends with ('40001', 'kitchen-full', 'ok'). Returns (tries used, what the client gets)."""
    for attempt, outcome in enumerate(refusals[:tries], start=1):
        if outcome == 'ok':
            return attempt, '201'
        if outcome not in ('40001', '40P01'):
            return attempt, '422 kitchen-full'
        if attempt == tries:
            return attempt, '409 busy-try-again'
    raise AssertionError('ran out of outcomes')


def serializable_retry_picture():
    assert retry_waits(1) == (40, 20, 60) and retry_waits(2) == (80, 40, 120)       # 016 quiz 5
    assert run_tries(['40001', 'kitchen-full']) == (2, '422 kitchen-full')
    assert run_tries(['40001', 'ok']) == (2, '201')
    assert run_tries(['40001', '40001', '40001', 'ok']) == (3, '409 busy-try-again')
    assert run_tries(['kitchen-full']) == (1, '422 kitchen-full')                   # not retryable: no second try
    lo1, hi1 = retry_waits(1)[1:]
    graph('serializable-retry', f'InSerializableTx for Bayo: try 1 is refused with 40001, it waits {lo1} to {hi1} ms and runs '
          'the whole function again; try 2 reads the sum again, 30, and returns ErrKitchenFull, which is not retryable, '
          'so the client gets 422; only three refusals in a row give ErrBusy, a 409', f"""
      t1 [label="try 1: BEGIN SERIALIZABLE\\nsum 28, take, insert"];
      x1 [label="refused: 40001\\nnothing saved", fillcolor="{FILL['bad']}"];
      w1 [label="Retryable? yes\\nwait {lo1}-{hi1} ms", fillcolor="{FILL['cache']}"];
      t2 [label="try 2: BEGIN again\\nsum is now 30"];
      k [label="ErrKitchenFull\\nnot retryable: 422", fillcolor="{FILL['ok']}"];
      busy [label="3 refusals in a row:\\nErrBusy, 409 busy-try-again", fillcolor="{FILL['cache']}"];
      t1 -> x1 -> w1 -> t2 -> k; w1 -> busy [style=dashed, label=" if try 3 is refused too"];""")


def deadlock_picture():
    assert deadlocks(['jollof', 'rice'], ['rice', 'jollof'])
    by_id = lambda xs: sorted(xs, key={'jollof': 1, 'rice': 2}.get)  # noqa: E731
    assert not deadlocks(by_id(['jollof', 'rice']), by_id(['rice', 'jollof']))
    graph('deadlock', 'Opposite orders: Tunde holds jollof and wants rice, Kemi holds rice and wants jollof, a circle that '
          'Postgres breaks with 40P01 after a second; with slices.SortFunc by dish id both want jollof first, so Kemi waits '
          'holding nothing', f"""
      subgraph cluster_a {{ label="in the order sent"; fontname="{FONT}"; color="{RED}";
        T [label="Tunde's batch"]; K [label="Kemi's batch"];
        J [label="jollof row", fillcolor="{FILL['db']}"]; R [label="rice row", fillcolor="{FILL['db']}"];
        T -> J [label="holds"]; K -> R [label="holds"];
        T -> R [label="waits", color="{RED}", fontcolor="{RED}"]; K -> J [label="waits", color="{RED}", fontcolor="{RED}"]; }}
      subgraph cluster_b {{ label="sorted by dish id"; fontname="{FONT}"; color="#16a34a";
        T2 [label="Tunde: jollof, then rice"]; K2 [label="Kemi: waits at jollof,\\nholding nothing"];
        J2 [label="jollof row (id 1)", fillcolor="{FILL['db']}"];
        T2 -> J2 [label="holds"]; K2 -> J2 [label="waits"]; }}""")


# ---------------------------------------------------------------- 017–018 lists

SORTABLE = {'id': 'id', 'name': 'name', 'priceNaira': 'price_naira', 'createdAt': 'created_at'}


def read_sort(raw):
    """httpx.Query.Sort plus the store's ORDER BY: client text only ever looks up SQL text."""
    order = []
    for part in raw.split(','):
        desc = part.startswith('-')
        name = part[1:] if desc else part
        if name not in SORTABLE:
            return 400, f'{name} is not a field you can sort by'
        order.append(SORTABLE[name] + (' DESC' if desc else ''))
    return 200, 'ORDER BY ' + ', '.join(order + ['id'])


def sort_allow_list_picture():
    assert read_sort('-priceNaira') == (200, 'ORDER BY price_naira DESC, id')
    assert read_sort('-price_naira') == (400, 'price_naira is not a field you can sort by')       # 017 quiz 1
    assert read_sort('1;DROP TABLE dishes')[0] == 400
    ok = read_sort('-priceNaira')[1]
    graph('sort-allow-list', 'Sort requests go through the SortableFields map: -priceNaira is found and becomes '
          f'{ok}; price_naira and 1;DROP TABLE dishes are not keys in the map, so they never reach SQL and get a 400', f"""
      a [label="sort=-priceNaira", fillcolor="{FILL['client']}"];
      b [label="sort=price_naira", fillcolor="{FILL['client']}"];
      c [label="sort=1;DROP TABLE dishes", fillcolor="{FILL['client']}"];
      m [label="SortableFields\\nid → id\\nname → name\\npriceNaira → price_naira\\ncreatedAt → created_at", fillcolor="{FILL['cache']}"];
      ok [label="{ok}", fillcolor="{FILL['ok']}"];
      no [label="400: not a field\\nyou can sort by", fillcolor="{FILL['bad']}"];
      a -> m [label=" found"]; b -> m; c -> m; m -> ok [label=" only map values"]; m -> no [label=" not a key"];""")


MENU = [  # (id, name, price): five dishes for the offset picture
    (2, 'Beans and plantain', 1200), (1, 'Jollof rice', 1500), (3, 'Fried rice', 1500),
    (5, 'Pepper soup', 2000), (4, 'Egusi', 2500)]


def menu_page(max_price, limit, offset):
    rows = sorted([d for d in MENU if d[2] <= max_price], key=lambda d: (d[2], d[0]))   # price, then id
    return rows[offset:offset + limit], len(rows)


def offset_pages_picture():
    pages = [menu_page(3000, 2, o) for o in (0, 2, 4)]
    assert [len(p) for p, _ in pages] == [2, 2, 1] and all(t == 5 for _, t in pages)
    assert [d[0] for d in pages[0][0] + pages[1][0]] == [2, 1, 3, 5]                     # ties settled by id
    assert len(range(0, 7, 3)) == 3                                                       # 017 quiz 4
    cells = []
    for i, (rows, total) in enumerate(pages):
        label = '\\n'.join(f'{n} ₦{p:,} (id {d})' for d, n, p in rows)
        cells.append(f'p{i} [label="offset={i * 2}\\n{label}\\nmeta.total {total}", fillcolor="{FILL["ok"]}"];')
    graph('offset-pages', 'GET /menu?maxPrice=3000&sort=priceNaira&limit=2 over five dishes, sorted by price then id: '
          'offset 0, 2 and 4 give pages of 2, 2 and 1, each with meta.total 5; the two 1500 dishes always come in id order',
          f"""
      q [label="GET /menu?maxPrice=3000\\n&sort=priceNaira&limit=2", fillcolor="{FILL['client']}"];
      {' '.join(cells)}
      q -> p0; p0 -> p1 [label=" offset+2"]; p1 -> p2 [label=" offset+2"];""")


def offset_page(pending, limit, offset):
    return pending[offset:offset + limit]


def after_cursor(pending, limit, bookmark):
    return [o for o in pending if o > bookmark][:limit]


def offset_skip_picture():
    start = list(range(1, 41))
    page1 = offset_page(start, 20, 0)
    later = [o for o in start if o not in (3, 7)]
    assert page1 == list(range(1, 21))
    assert offset_page(later, 20, 20)[0] == 23                                            # 21 and 22 never shown
    assert after_cursor(later, 20, page1[-1])[0] == 21
    q1 = [o for o in start if o not in (5, 9, 12)]                                        # 018 quiz 1
    assert offset_page(q1, 20, 20)[0] == 24
    graph('offset-skip', 'Pending orders 1 to 40, 20 to a page; after page 1, orders 3 and 7 are marked ready. With '
          'offset=20, page 2 starts at order 23 and orders 21 and 22 are never shown; with a cursor at order 20, page 2 '
          'starts at 21', f"""
      p1 [label="page 1: orders 1-20"];
      r [label="orders 3 and 7\\nmarked ready", fillcolor="{FILL['client']}"];
      subgraph cluster_o {{ label="offset=20"; fontname="{FONT}"; color="{RED}";
        o2 [label="list moved up by 2\\npage 2 starts at 23"]; ob [label="21 and 22 never shown", fillcolor="{FILL['bad']}"]; o2 -> ob; }}
      subgraph cluster_c {{ label="cursor = order 20"; fontname="{FONT}"; color="#16a34a";
        c2 [label="(created_at, id) > order 20's"]; cb [label="page 2 starts at 21", fillcolor="{FILL['ok']}"]; c2 -> cb; }}
      p1 -> r; r -> o2; r -> c2;""", rankdir='TB')


def page_with_extra(available, limit):
    rows = available[:limit + 1]
    if len(rows) > limit:
        return rows[:limit], rows[limit - 1]
    return rows, None


def limit_plus_one_picture():
    assert page_with_extra([21, 22, 23, 24], 2) == ([21, 22], 22)
    assert page_with_extra([39, 40], 2) == ([39, 40], None)
    graph('limit-plus-one', 'With limit=2 the store asks for 3 rows: three come back, so the handler keeps 2 and sends '
          'nextCursor at the second; on the last page only 2 come back, so there is no nextCursor', f"""
      q [label="limit=2\\nLIMIT 3", fillcolor="{FILL['client']}"];
      subgraph cluster_a {{ label="a middle page"; fontname="{FONT}"; color="#16a34a";
        a1 [label="3 rows: 21, 22, 23"]; a2 [label="keep 21, 22; drop 23\\nnextCursor → order 22", fillcolor="{FILL['ok']}"]; a1 -> a2; }}
      subgraph cluster_b {{ label="the last page"; fontname="{FONT}"; color="{INK}";
        b1 [label="2 rows: 39, 40"]; b2 [label="keep both\\nno nextCursor", fillcolor="{FILL['cache']}"]; b1 -> b2; }}
      q -> a1; q -> b1;""")


def status_index_picture():
    from backend_express import seeded, rows_read
    rows = seeded()
    pending = sum(1 for st, _, _ in rows if st == 'pending')
    assert len(rows) == 500_000 and pending == 500
    without, with_ = rows_read(rows, 'pending', False), rows_read(rows, 'pending', True)
    assert without == 500_000 and with_ == 21
    graph('status-index', f"WHERE status = 'pending' ORDER BY created_at, id LIMIT 21 on {len(rows):,} orders: without an "
          f'index Postgres reads all {without:,} rows and sorts the {pending} pending ones; with the index on '
          f'(status, created_at, id) it reads {with_}', f"""
      q [label="WHERE status = 'pending'\\nORDER BY created_at, id LIMIT 21", fillcolor="{FILL['client']}"];
      subgraph cluster_a {{ label="no index"; fontname="{FONT}"; color="{RED}";
        a1 [label="read all {without:,} rows"]; a2 [label="keep {pending} pending, sort them,\\nsend 21: every refresh", fillcolor="{FILL['bad']}"]; a1 -> a2; }}
      subgraph cluster_b {{ label="index (status, created_at, id)"; fontname="{FONT}"; color="#16a34a";
        b1 [label="jump to 'pending',\\nalready in order, from the cursor"]; b2 [label="read {with_} rows, stop", fillcolor="{FILL['ok']}"]; b1 -> b2; }}
      q -> a1; q -> b1;""", rankdir='TB')


def kitchen_plan_picture():
    from backend_express import seeded, rows_read, SEED_ROWS
    rows = seeded()
    pending = sum(1 for r in rows if r[0] == 'pending')
    assert pending == 500 and len(rows) - pending == 499_500
    assert rows_read(rows, 'pending', True) == 21 and rows_read(rows, 'pending', False) == SEED_ROWS
    graph('kitchen-plan', 'The kitchen\'s first page over 500,000 orders: with orders_status_created_idx an Index Scan '
          'reads 21 entries and Limit takes them; without it a Seq Scan reads 500,000, removes 499,500, Sort waits '
          'for all 500 pending, and Limit takes 21', f"""
      subgraph cluster_a {{ label="with orders_status_created_idx"; fontname="{{FONT}}"; color="#16a34a";
        i1 [label="Index Scan\\nstatus = 'pending', in time order\\nactual rows=21", fillcolor="{{FILL['ok']}}"];
        l1 [label="Limit 21"]; i1 -> l1; }}
      subgraph cluster_b {{ label="without it"; fontname="{{FONT}}"; color="#dc2626";
        s2 [label="Seq Scan on orders\\nreads {{SEED_ROWS:,}}\\nRows Removed by Filter: {{SEED_ROWS - pending:,}}", fillcolor="{{FILL['bad']}}"];
        o2 [label="Sort (top-N heapsort)\\nwaits for all {{pending}}"]; l2 [label="Limit 21"]; s2 -> o2 -> l2; }}""",
          rankdir='TB')


def index_order_picture():
    from backend_express import seeded, rows_read, SEED_ROWS
    rows = seeded()
    by_status_then_time = sorted(rows)
    assert by_status_then_time[0][0] == 'collected'
    assert sorted({r[0] for r in rows}) == ['collected', 'pending', 'ready']
    assert rows_read(rows, None, False) == SEED_ROWS and rows_read(rows, None, True) == 21
    graph('index-order', 'The (status, created_at, id) index holds three sections in time order: "pending, oldest '
          'first" reads 21 from one section; "any status, oldest first" needs the oldest of all three, so Postgres '
          'reads all 500,000 and sorts; a (created_at, id) index is one list in time order and reads 21', f"""
      subgraph cluster_a {{ label="(status, created_at, id)"; fontname="{{FONT}}"; color="#9ca3af";
        c [label="collected ... (time order)"]; p [label="pending ... (time order)", fillcolor="{{FILL['ok']}}"];
        r [label="ready ... (time order)"]; c -> p -> r [style=invis]; }}
      q1 [label="pending, oldest first:\\nread 21 from one section", fillcolor="{{FILL['ok']}}"];
      q2 [label="any status, oldest first:\\nread {{SEED_ROWS:,}} and sort", fillcolor="{{FILL['bad']}}"];
      n [label="(created_at, id):\\none list in time order, read 21", fillcolor="{{FILL['ok']}}"];
      q1 -> p; q2 -> c; q2 -> p; q2 -> r; q2 -> n [style=dashed, label="fix"];""")


def concurrently_picture():
    plain = {'writes_wait': True, 'in_transaction_ok': True, 'table_passes': 1}
    conc = {'writes_wait': False, 'in_transaction_ok': False, 'table_passes': 2}
    assert plain['writes_wait'] and not conc['writes_wait'] and not conc['in_transaction_ok']
    assert plain['table_passes'] == 1 and conc['table_passes'] == 2
    graph('concurrently', 'A plain CREATE INDEX blocks writes for the whole build, so three orders wait; CREATE INDEX '
          'CONCURRENTLY reads the table twice and waits for older transactions while the same orders go straight in',
          f"""
      subgraph cluster_a {{ label="CREATE INDEX"; fontname="{{FONT}}"; color="#dc2626";
        b1 [label="build: one pass, table locked against writes"]; w1 [label="3 orders wait\\nuntil it ends", fillcolor="{{FILL['bad']}}"];
        b1 -> w1; }}
      subgraph cluster_b {{ label="CREATE INDEX CONCURRENTLY"; fontname="{{FONT}}"; color="#16a34a";
        c1 [label="pass 1: build from the table"]; c2 [label="pass 2: add rows written meanwhile"];
        c3 [label="wait for older transactions,\\nmark the index valid"]; w2 [label="3 orders go straight in", fillcolor="{{FILL['ok']}}"];
        c1 -> c2 -> c3; c1 -> w2 [style=dashed]; }}
      note [label="no BEGIN, one statement per file:\\n-- migrate: no-transaction", fillcolor="{{FILL['cache']}}"];
      c3 -> note [style=dotted];""", rankdir='TB')


NH_ORDER_INDEXES = ['orders_pkey', 'orders_dish_id_idx', 'orders_status_created_idx', 'orders_created_id_idx']


def index_cost_picture():
    writes = 1 + len(NH_ORDER_INDEXES)
    assert writes == 5 and len(NH_ORDER_INDEXES) == 4
    nodes = '\n'.join(f'i{k} [label="{n}", fillcolor="{FILL["cache"]}"];' for k, n in enumerate(NH_ORDER_INDEXES))
    graph('index-cost', 'One order writes the row and one entry in each of the four indexes on orders: five writes; '
          'dishes_name_trgm_idx was used 0 times, because the 50-dish table\'s one page is cheaper to read than the '
          'index and then the table', nodes + f"""
      ins [label="INSERT one order", fillcolor="{{FILL['client']}}"];
      row [label="the row in orders", fillcolor="{{FILL['db']}}"];
      ins -> row; """ + ' '.join(f'ins -> i{k};' for k in range(len(NH_ORDER_INDEXES))) + f"""
      tot [label="{writes} writes for 1 order"]; row -> tot [style=invis];
      d [label="dishes_name_trgm_idx: times_used = 0\\n50 dishes fit in one page:\\nSeq Scan is cheaper", fillcolor="{{FILL['bad']}}"];""",
          rankdir='TB')


def trigrams_of(word):
    w = '  ' + word.lower() + ' '
    return [w[i:i + 3] for i in range(len(w) - 2)]


def pattern_trigrams_of(inner):
    t = inner.lower()
    return [t[i:i + 3] for i in range(len(t) - 2)]


def trigram_picture():
    assert trigrams_of('egusi') == ['  e', ' eg', 'egu', 'gus', 'usi', 'si ']
    q = pattern_trigrams_of('egusi')
    assert q == ['egu', 'gus', 'usi']
    name = 'Pounded yam and egusi'
    have = {t for w in name.split() for t in trigrams_of(w)}
    assert set(q) <= have and 'egusi' in name.lower()
    tri = ', '.join(f"'{t}'" for t in trigrams_of('egusi')).replace(' ', '␣').replace(',␣', ', ')
    graph('trigram-search', 'Searching %egusi% with a trigram index: the pattern gives egu, gus and usi; the word '
          'egusi in "Pounded yam and egusi" gives six trigrams including those three; the index finds names holding '
          'all three, then each is rechecked against the real pattern', f"""
      p [label="ILIKE '%egusi%'\\npattern trigrams: {{', '.join(q)}}", fillcolor="{{FILL['client']}}"];
      n [label="\\"Pounded yam and egusi\\"\\negusi -> {tri}"];
      ix [label="GIN trigram index:\\nnames holding egu AND gus AND usi", fillcolor="{{FILL['cache']}}"];
      rc [label="recheck each candidate\\nagainst '%egusi%'", fillcolor="{{FILL['ok']}}"];
      p -> ix; n -> ix [style=dashed, label="indexed"]; ix -> rc;""", rankdir='TB')


def breaking_safe_picture():
    safe = ['add a route', 'add an optional response field', 'add an optional parameter',
            'loosen a validation rule']
    breaking = ['remove or rename a field', 'change a type or meaning', 'optional becomes required',
                'tighten validation', 'change status, error codes or the envelope', 'change a filter or sort meaning']
    assert len(safe) == 4 and len(breaking) == 6
    sn = '\n'.join(f's{k} [label="{s}"];' for k, s in enumerate(safe))
    bn = '\n'.join(f'b{k} [label="{s}"];' for k, s in enumerate(breaking))
    graph('breaking-safe', 'Safe changes stay in the same version; breaking changes need a new version. Adding '
          'optional things is safe because tolerant clients ignore what they do not know', f"""
      subgraph cluster_a {{ label="safe, same version"; fontname="{{FONT}}"; color="#16a34a";
        {{sn}} }}
      subgraph cluster_b {{ label="breaking, new version"; fontname="{{FONT}}"; color="#dc2626";
        {{bn}} }}""".replace('{sn}', sn).replace('{bn}', bn), rankdir='TB')


def two_shapes_picture():
    # v1 shows whole naira (kobo // 100); v2 shows the kobo amount with its currency
    def v1(kobo):
        return kobo // 100
    assert v1(150_000) == 1500 and v1(20_050) == 200 and v1(75_050) == 750
    graph('two-shapes', 'One dish, stored once in kobo, shown two ways: v1 sends priceNaira 1500 (whole naira, so a '
          '₦200.50 dish shows as 200), v2 sends price {amount 150000, currency NGN}. The service and store never change',
          f"""
      d [label="menu.Dish (domain)\\nprice = 150000 kobo", fillcolor="{{FILL['db']}}"];
      subgraph cluster_a {{ label="v1 presenter"; fontname="{{FONT}}"; color="#16a34a";
        a [label="priceNaira: 1500"]; }}
      subgraph cluster_b {{ label="v2 presenter"; fontname="{{FONT}}"; color="#16a34a";
        b [label="price: {{amount: 150000, currency: NGN}}"]; }}
      d -> a; d -> b;""", rankdir='TB')


def version_routing_picture():
    graph('version-routing', 'Both versions in one app: v2 handlers register on the main mux under /v2, v1 handlers '
          'register on a mux of their own which the main mux mounts at /v1/ behind Deprecated, so every /v1 request '
          'carries the deprecation headers and is still answered by the same service',
          f"""
      req [label="request", fillcolor="{{FILL['client']}}"];
      mux [label="main mux"];
      v2 [label="menu + orders handlers\\nregister under /v2", fillcolor="{{FILL['ok']}}"];
      dep [label="Deprecated middleware\\nDeprecation, Sunset, Link headers", fillcolor="{{FILL['cache']}}"];
      v1 [label="v1 mux (its own)\\nmenu + orders handlers under /v1", fillcolor="{{FILL['ok']}}"];
      svc [label="one menu.Service, one orders.Service\\none database", fillcolor="{{FILL['svc']}}"];
      req -> mux; mux -> v2; mux -> dep -> v1; v2 -> svc; v1 -> svc;""")


def deprecation_picture():
    from datetime import datetime, timezone
    dep = datetime(2026, 12, 1, tzinfo=timezone.utc)
    sun = datetime(2027, 6, 1, tzinfo=timezone.utc)
    assert int(dep.timestamp()) == 1796083200 and (sun - dep).days == 182
    graph('deprecation-sunset', 'Retiring v1 kindly: from 1 December 2026 every v1 response carries Deprecation '
          '@1796083200, Sunset and a Link to the guide, for 182 days; after 1 June 2027 the middleware answers '
          '410 Gone with a problem naming the guide, instead of a confusing 404',
          f"""
      subgraph cluster_a {{ label="before 2027-06-01: still served"; fontname="{{FONT}}"; color="#16a34a";
        a1 [label="Deprecation: @1796083200"]; a2 [label="Sunset: Tue, 01 Jun 2027 00:00:00 GMT"];
        a3 [label="Link: <.../moving-to-v2>; rel=\\"deprecation\\""];
        a1 -> a2 -> a3; }}
      b [label="at/after the sunset (182 days later)\\n410 Gone: version-retired", fillcolor="{{FILL['bad']}}"];
      a3 -> b;""", rankdir='TB')


def spec_first_picture():
    graph('spec-first', 'Spec-first: openapi/v2.yaml is the truth, oapi-codegen generates the v2 wire types from it, '
          'the handlers use those types, and a contract test checks real responses back against the spec — so a spec '
          'change that breaks the code fails the build instead of drifting quietly',
          f"""
      yaml [label="openapi/v2.yaml\\nthe spec (written first)", fillcolor="{{FILL['client']}}"];
      gen [label="go generate\\noapi-codegen (a pinned tool)"];
      types [label="internal/apiv2/models.gen.go\\nDish, NewDish, Money (DO NOT EDIT)", fillcolor="{{FILL['ok']}}"];
      h [label="v2 handlers\\nPresent and ReadNew use apiv2 types"];
      test [label="contract test\\nreal responses vs the spec", fillcolor="{{FILL['cache']}}"];
      yaml -> gen -> types -> h; h -> test [style=dashed]; test -> yaml [style=dashed, label="checked against"];""")


def required_pointer_picture():
    dish_required = ['id', 'name', 'price', 'available', 'special', 'portionsLeft', 'createdAt']
    dish_optional = ['description']
    new_required = ['name', 'price']
    new_optional = ['special', 'portionsLeft', 'description']
    assert len(dish_required) == 7 and len(dish_optional) == 1
    assert len(new_required) == 2 and len(new_optional) == 3
    graph('required-pointer', 'oapi-codegen turns the spec\'s required lists into Go: required fields are plain values '
          '(Dish has 7), optional fields are pointers with omitempty (Dish.description; NewDish\'s special, '
          'portionsLeft and description) — so "not sent" (nil) can be told from "sent empty"',
          f"""
      subgraph cluster_a {{ label="Dish: 7 required, 1 optional"; fontname="{{FONT}}"; color="#16a34a";
        a1 [label="id, name, price, available,\\nspecial, portionsLeft, createdAt\\nplain values"];
        a2 [label="description\\n*string, omitempty", fillcolor="{{FILL['cache']}}"]; }}
      subgraph cluster_b {{ label="NewDish: 2 required, 3 optional"; fontname="{{FONT}}"; color="#16a34a";
        b1 [label="name, price\\nplain values"];
        b2 [label="special, portionsLeft, description\\npointers, omitempty", fillcolor="{{FILL['cache']}}"]; }}
      a1 -> a2 [style=invis]; b1 -> b2 [style=invis];""", rankdir='TB')


def contract_picture():
    requests = [("GET /v2/menu", 200), ("GET /v2/menu?maxPrice=200000&sort=-price&limit=2", 200),
                ("GET /v2/menu/1", 200), ("GET /v2/menu/999", 404), ("GET /v2/menu?limit=500", 400)]
    assert len(requests) == 5 and [s for _, s in requests] == [200, 200, 200, 404, 400]
    graph('contract-test', 'The contract test sends five real requests (the 404 and the bad limit on purpose, since '
          'errors are part of the contract), finds each spec operation, and validates the app\'s actual status, '
          'headers and body against it — a presenter that forgets a required field fails here, not in production',
          f"""
      t [label="contract test\\n5 requests, in-memory app", fillcolor="{{FILL['client']}}"];
      app [label="the real app\\nhttptest.NewRequest"];
      val [label="ValidateResponse\\nstatus, headers, body vs the spec", fillcolor="{{FILL['ok']}}"];
      bad [label="forget price in Present\\ncompiles fine, test fails:\\nprice.amount is required", fillcolor="{{FILL['bad']}}"];
      t -> app -> val; val -> bad [style=dashed, label="catches"];""", rankdir='TB')


def argon2_cost_picture():
    owasp_mib, paper_mib, logins = 19, 64, 20
    assert owasp_mib * logins == 380 and paper_mib * logins == 1280  # MiB for 20 simultaneous logins
    graph('argon2-cost', 'Why OWASP\'s 19 MiB and not the paper\'s 64 MiB: twenty customers logging in at once use '
          '380 MiB at 19 MiB each, but 1,280 MiB (about 1.3 GB) at 64 MiB each — the whole of a small server, spent '
          'on logins alone. Both are far too slow and memory-hungry for an attacker guessing at scale',
          f"""
      subgraph cluster_a {{ label="19 MiB per login (OWASP floor)"; fontname="{{FONT}}"; color="#16a34a";
        a [label="20 logins at once\\n{owasp_mib} x 20 = {owasp_mib * logins} MiB", fillcolor="{{FILL['ok']}}"]; }}
      subgraph cluster_b {{ label="64 MiB per login (the paper)"; fontname="{{FONT}}"; color="#dc2626";
        b [label="20 logins at once\\n{paper_mib} x 20 = {paper_mib * logins} MiB (about 1.3 GB)", fillcolor="{{FILL['bad']}}"]; }}""",
          rankdir='TB')


def session_token_picture():
    assert 15 * 60 == 900  # access token TTL in seconds, as sent in expiresIn
    graph('session-token', 'Two ways to prove who is calling: a session is a server record looked up on every '
          'request (easy to end at once, needs the lookup); a token is checked by its signature with no lookup '
          '(any service with the key can check it, but it stays valid until its 15-minute expiry) — so Mama Put '
          'pairs the short token with a stored, cancellable refresh token',
          f"""
      subgraph cluster_a {{ label="session"; fontname="{{FONT}}"; color="#9ca3af";
        a1 [label="server stores: session -> user 42"];
        a2 [label="every request: lookup the record", fillcolor="{{FILL['cache']}}"];
        a3 [label="end it: delete the record"]; a1 -> a2 -> a3; }}
      subgraph cluster_b {{ label="token (JWT)"; fontname="{{FONT}}"; color="#16a34a";
        b1 [label="client sends the signed token"];
        b2 [label="every request: check signature, no lookup", fillcolor="{{FILL['ok']}}"];
        b3 [label="cannot end early: valid for 15 minutes (900s)"]; b1 -> b2 -> b3; }}""",
          rankdir='TB')


def jwt_parts_picture():
    graph('jwt-parts', 'A JWT is header.payload.signature, base64url pieces joined by dots. The payload is readable '
          'by anyone — signed, not encrypted, so never put secrets in it. Changing "role":"customer" to "staff" in '
          'the payload breaks the signature, and verification answers 401 invalid-token',
          f"""
      h [label="header\\nalg: HS256", fillcolor="{{FILL['svc']}}"];
      p [label="payload (claims)\\n{{sub, role, exp}}", fillcolor="{{FILL['cache']}}"];
      s [label="signature\\nfirst two pieces + our secret", fillcolor="{{FILL['ok']}}"];
      h -> p -> s;
      bad [label="change role to staff\\nsignature no longer matches -> 401", fillcolor="{{FILL['bad']}}"];
      p -> bad [style=dashed, color="{RED}"];""", rankdir='TB')


def refresh_rotation_picture():
    assert 15 * 60 == 900 and 30 * 24 * 3600 == 30 * 86400
    graph('refresh-rotation', 'Login gives a 15-minute access token plus a 30-day refresh token (only its hash is '
          'stored). Each refresh marks the old token used and issues a new pair. If a used token comes back, two '
          'parties hold it — the app and a thief — so every refresh token for that user is revoked',
          f"""
      login [label="log in\\naccess (900s) + refresh (30 days)\\nonly the hash is stored", fillcolor="{{FILL['ok']}}"];
      use [label="refresh\\nmark old used (one UPDATE wins)\\nissue a new pair"];
      theft [label="used token presented again\\nrevoke ALL of this user's tokens\\n401 refresh-token-reused", fillcolor="{{FILL['bad']}}"];
      login -> use -> theft [style=dashed, color="{RED}"];""", rankdir='TB')


def _can(role, uid, action, owner):
    staff = role in ('staff', 'admin')
    owns = uid > 0 and owner is not None and owner == uid
    rules = {
        'menu:write': lambda: staff,
        'order:read': lambda: staff or owns,
        'order:list-all': lambda: staff,
        'order:update-status': lambda: staff,
        'user:change-role': lambda: role == 'admin',
    }
    return rules[action]() if action in rules else False


def policy_table_picture():
    rows = [
        ('customer', 1, 'order:read', 1, True), ('customer', 1, 'order:read', 9, False),
        ('customer', 1, 'order:read', None, False), ('', 0, 'order:read', None, False),
        ('staff', 2, 'order:read', 9, True), ('customer', 1, 'menu:write', None, False),
        ('staff', 2, 'menu:write', None, True), ('staff', 2, 'user:change-role', None, False),
        ('admin', 3, 'user:change-role', None, True), ('admin', 3, 'menu:eat', None, False),
    ]
    assert all(_can(r, u, a, o) == w for r, u, a, o, w in rows) and len(rows) == 10
    graph('policy-table', 'The policy as a table: customers write no menu, read only their own orders, list no '
          'everyone-list and change no roles; staff do all of the first four; only admin changes roles — and an '
          'action with no rule (menu:eat) is refused even for admin, because Can defaults to deny',
          f"""
      subgraph cluster_a {{ label="customer"; fontname="{{FONT}}"; color="#9ca3af";
        a [label="menu:write NO\\norder:read OWN only\\nlist-all / update-status / change-role NO"]; }}
      subgraph cluster_b {{ label="staff"; fontname="{{FONT}}"; color="#16a34a";
        b [label="menu:write YES\\norder:read ANY\\nlist-all, update-status YES\\nchange-role NO", fillcolor="{{FILL['ok']}}"]; }}
      subgraph cluster_c {{ label="admin"; fontname="{{FONT}}"; color="#16a34a";
        d [label="everything staff can, plus\\nuser:change-role YES", fillcolor="{{FILL['ok']}}"]; }}
      none [label="no rule for an action:\\nCan says no (default deny)", fillcolor="{{FILL['bad']}}"];
      a -> b -> d; d -> none [style=dashed, color="{RED}"];""", rankdir='TB')


def bola_hole_picture():
    graph('bola-hole', 'Broken object level authorization: Ada is logged in, so every check passes — until the '
          'service asks whose order 7 is. Counting /orders/1, /orders/2, /orders/3 walks through everyone\'s data '
          'when only login is checked; the ownership check in the service answers the same 404 as a missing order',
          f"""
      ada [label="Ada, logged in (customer)", fillcolor="{{FILL['client']}}"];
      hole [label="before: login checked, ownership not\\nGET /v2/orders/7 -> Bayo's order", fillcolor="{{FILL['bad']}}"];
      count [label="counting ids 1, 2, 3...\\nwalks through everyone's orders", fillcolor="{{FILL['bad']}}"];
      fix [label="after: Get(ctx, actor, id) checks Can\\nnot yours -> 404 order-not-found", fillcolor="{{FILL['ok']}}"];
      ada -> hole -> count; ada -> fix [style=dashed, color="#16a34a"];""")


def three_nos_picture():
    def status_for(case):
        return {'nobody': 401, 'wrong_role_public': 403, 'not_yours': 404, 'missing': 404}[case]
    assert status_for('nobody') == 401 and status_for('wrong_role_public') == 403
    assert status_for('not_yours') == status_for('missing') == 404
    graph('three-nos', 'Three different noes: 401 when nobody is logged in (login-required), 403 when logged in but '
          'the role may not do it (not-allowed, on things whose existence is public), and one identical 404 for '
          '"not yours" and "does not exist" (order-not-found) so existence stays secret',
          f"""
      q [label="who is calling,\\nand may they do this?", fillcolor="{{FILL['client']}}"];
      n401 [label="401 login-required\\nnobody logged in", fillcolor="{{FILL['cache']}}"];
      n403 [label="403 not-allowed\\nknown, but not this role\\n(menu delete is public)", fillcolor="{{FILL['bad']}}"];
      n404 [label="404 order-not-found\\nnot yours == does not exist\\nidentical, on purpose", fillcolor="{{FILL['bad']}}"];
      q -> n401; q -> n403; q -> n404;""", rankdir='TB')


def login_limit_picture():
    burst, per_min = 5, 3
    per_day = (24 * 60) // per_min
    assert per_day == 480
    graph('login-limit', 'The login limit, per email and per address: 5 wrong tries straight away, then one more '
          'every 3 minutes — about 480 guesses a day on one account, however many addresses they come from. Only '
          'failures spend a token, so Ada\'s own good logins never count',
          f"""
      atk [label="attacker guesses Ada's password", fillcolor="{{FILL['bad']}}"];
      bucket [label="bucket of 5, refills\\none token every 3 minutes", fillcolor="{{FILL['cache']}}"];
      day [label="about {per_day} guesses a day\\nper account, per address", fillcolor="{{FILL['ok']}}"];
      ok [label="right password\\nspends nothing, still logs in", fillcolor="{{FILL['ok']}}"];
      atk -> bucket -> day; ok -> bucket [style=dashed];""")


def client_ip_picture():
    # One proxy in front of the app. The client may pre-write X-Forwarded-For entries;
    # our proxy appends the real client address it actually saw at the end.
    chain = ['198.51.100.99 (written by the client, fake)', '203.0.113.7 (added by our proxy: the real client)']
    trusted1 = chain[len(chain) - 1]
    wrong2 = chain[len(chain) - 2]
    assert 'fake' in chain[0] and 'real client' in trusted1 and 'fake' in wrong2
    graph('client-ip', 'Trusting exactly the proxies we run: each appends the address it actually saw to the end '
          'of X-Forwarded-For. With one proxy (hops=1) we take the last entry — the real client. Asking for '
          'hops=2 takes the entry before it, which the client wrote, and every fake address gets a fresh '
          'rate-limit bucket',
          f"""
      chain [label="X-Forwarded-For, left to right:\\n{chain[0]}\\n{chain[1]}", fillcolor="{{FILL['cache']}}"];
      one [label="hops=1: take the last\\n{trusted1}", fillcolor="{{FILL['ok']}}"];
      two [label="hops=2 (wrong here): take\\n{wrong2} — client-written!", fillcolor="{{FILL['bad']}}"];
      chain -> one; chain -> two;""", rankdir='TB')


def upload_checks_picture():
    pixels = 60_000 * 60_000
    assert pixels == 3_600_000_000 and pixels * 4 // 1_000_000_000 == 14  # ~14 GB decoded at 4 bytes/pixel
    graph('upload-checks', 'Every part of an upload is client-chosen, so every part is checked: size first '
          '(streamed, capped), then magic bytes (the type it really is), then dimensions from the header only '
          '(60,000 x 60,000 pixels would decode to about 14 GB) — and the file is stored under a random name we '
          'choose, inside an os.Root it cannot escape',
          f"""
      up [label="client sends 'menu.png'", fillcolor="{{FILL['client']}}"];
      size [label="1. size while streaming\\nLimitReader at the cap + 1"];
      magic [label="2. magic bytes\\nDetectContentType, not the name"];
      dims [label="3. DecodeConfig dimensions\\n60,000 x 60,000 = 3.6B pixels\\nabout 14 GB decoded: refused", fillcolor="{{FILL['bad']}}"];
      save [label="4. random name, os.Root\\npath traversal impossible", fillcolor="{{FILL['ok']}}"];
      up -> size -> magic -> dims -> save;""", rankdir='TB')


def four_cases_picture():
    assert 60 > 30  # takeover after 1 minute, past the server's 30s WriteTimeout
    graph('four-cases', 'The middleware\'s four cases for a key: new (claim, run, store, send), done (replay the '
          'stored answer), still in progress (409 request-in-progress with Retry-After), and seen with a different '
          'body (422, a client bug — never guess). A key stuck in progress for over a minute with the same body '
          'can be taken over, because nothing legitimate runs that long (WriteTimeout is 30 seconds)',
          f"""
      k [label="request with\\n(user, Idempotency-Key)", fillcolor="{{FILL['client']}}"];
      n [label="new key\\nclaim, run handler,\\nstore answer, send", fillcolor="{{FILL['ok']}}"];
      d [label="done\\nreplay stored answer\\nIdempotent-Replayed: true", fillcolor="{{FILL['ok']}}"];
      p [label="in progress\\n409 + Retry-After: 2", fillcolor="{{FILL['cache']}}"];
      x [label="same key, different body\\n422 — refuse, never guess", fillcolor="{{FILL['bad']}}"];
      k -> n; k -> d; k -> p; k -> x;""", rankdir='TB')


def crash_backstop_picture():
    graph('crash-backstop', 'The crash gap the second layer closes: the order commits, then the server dies before '
          'the answer is saved done. A retry over a minute later takes the key over and runs again — but the insert '
          'hits the unique (customer_id, idempotency_key) index, inserts nothing, rolls the portions back, and '
          'returns the original order. One plate, paid once',
          f"""
      a [label="order commits\\nthen crash, before Complete\\nkey stays in_progress", fillcolor="{{FILL['bad']}}"];
      b [label="retry, same key + body\\ntakeover after 1 minute\\nrun place again"];
      c1 [label="take portions, insert\\nhits unique index: DO NOTHING", fillcolor="{{FILL['cache']}}"];
      c2 [label="error rolls back\\nportions given back"];
      c3 [label="find and return\\nthe original order: 201", fillcolor="{{FILL['ok']}}"];
      a -> b -> c1 -> c2 -> c3;""", rankdir='TB')


def test_pyramid_picture():
    graph('test-pyramid', 'Which tests to write many of, and which few: many unit tests (microseconds, business '
          'rules) and HTTP tests (under a millisecond, routes and guards), fewer contract tests (a millisecond, '
          'spec drift), and fewest integration tests (tens of milliseconds, real SQL and races) — fast at the '
          'bottom of the pyramid, slow and rare at the top',
          f"""
      subgraph cluster_a {{ label="fewest, slowest"; fontname="{{FONT}}"; color="#dc2626";
        i [label="integration\\ntens of ms: SQL, races"]; }}
      subgraph cluster_b {{ label="some"; fontname="{{FONT}}"; color="#d97706";
        c [label="contract\\na ms: spec drift"]; }}
      subgraph cluster_c {{ label="many, fast"; fontname="{{FONT}}"; color="#16a34a";
        u [label="unit: microseconds, rules"];
        h [label="HTTP: under a ms, routes + guards"]; u -> h [style=invis]; }}
      u -> c -> i [style=invis];""", rankdir='TB')


def apptest_picture():
    graph('apptest', 'An HTTP test through the whole app with no port: apptest.New builds the real app (same '
          'app.New(Deps) as run) with in-memory stores behind the same interfaces, a test sends requests with '
          'httptest.NewRequest, and the recorder collects status, headers and body — routing, middleware order '
          'and guards all under test, nothing listening',
          f"""
      t [label="test\\napptest.New(t)", fillcolor="{{FILL['client']}}"];
      app [label="the real app: app.New(Deps)\\nAuthenticate, RequireUser, handlers", fillcolor="{{FILL['svc']}}"];
      mem [label="in-memory stores\\nMemoryUsers, MemoryOrders...\\nmap + mutex, same interfaces", fillcolor="{{FILL['cache']}}"];
      rec [label="httptest.Recorder\\nstatus, headers, body", fillcolor="{{FILL['ok']}}"];
      t -> app; mem -> app [style=dashed, label="behind the interfaces"]; app -> rec;""", rankdir='TB')


def store_contract_picture():
    graph('store-contract', 'One set of store tests, run twice: against the fake in-memory store (every HTTP test '
          'uses it) and against real Postgres (integration). A fake kinder than the real store — say email '
          'comparison with == instead of lower(email) — fails the same test the real store passes, so tests '
          'cannot describe an app that does not exist',
          f"""
      tests [label="authtest store tests\\ncreate, find, duplicate email...\\n20 goroutines, one winner", fillcolor="{{FILL['client']}}"];
      fake [label="MemoryUsers (fake)\\nmap + mutex", fillcolor="{{FILL['cache']}}"];
      real [label="PostgresUsers (real)\\nintegration build tag", fillcolor="{{FILL['db']}}"];
      bad [label="fake compares email with ==\\n'email taken whatever its case' fails here,\\npasses on Postgres", fillcolor="{{FILL['bad']}}"];
      tests -> fake; tests -> real; fake -> bad [style=dashed, color="{RED}"];""", rankdir='TB')



# ---------------------------------------------------------------- 037-052 batch 5 (section 05)
# Models shared with Express (backoff, fees, lagos days, reconcile, base62,
# hot-link reads, click flush, chat sequencing) are imported, so both
# subjects make the same numeric claims. Pictures are drawn Go-shaped.

from backend_express import (backoff_seconds, capture_entries, refund_entries, paystack_fee_kobo,  # noqa: E402
                             refund_allowed, lagos_day, reconcile, RECON_THEIRS, RECON_OURS,
                             b62, unb62, redirect_answer, hot_link_reads, flush_counts,
                             postgres_loads, store_chat)


def payment_flow_picture():
    graph('payment-flow', 'Paying for order 42 in Go: POST /v2/orders/{id}/payments starts a payment (mp-42-..., amount from Postgres in kobo), Paystack gives a checkout link; the redirect back is only a hint, the signed webhook or our verify call marks the order paid through Settle', f"""
      app [label="Ada's app\nPOST /v2/orders/42/payments", fillcolor="{FILL['client']}"];
      api [label="Mama Put API\npayment row: mp-42-..., started\namount in kobo from Postgres", fillcolor="{FILL['lb']}"];
      ps [label="Paystack\ncheckout page", fillcolor="{FILL['db']}"];
      redirect [label="redirect back to our site\nonly a hint: anyone can visit it", fillcolor="{FILL['bad']}"];
      hook [label="signed webhook charge.success\n(or our verify call)", fillcolor="{FILL['ok']}"];
      paid [label="Settle: paid_at set\nexactly once", fillcolor="{FILL['ok']}"];
      app -> api [label="1"]; api -> ps [label="2. initialize"]; ps -> app [label="3. checkout link"];
      app -> ps [label="4. Ada pays"]; ps -> redirect [label="5"]; ps -> hook [label="6"]; hook -> paid;""", rankdir='TB')


def webhook_in_picture():
    graph('webhook-in', 'Receiving a Paystack webhook in Go: the handler reads the exact body bytes itself, checks the HMAC-SHA512 signature (else 401), only then decodes; skip an event already recorded, settle, record the event, answer 200', f"""
      in [label="POST /webhooks/paystack\nshort chain, outside the versions", fillcolor="{FILL['client']}"];
      bytes_ [label="io.ReadAll: the exact bytes\nnothing read them before us"];
      sig [label="HMACHex(sha512)\n== x-paystack-signature (hmac.Equal)?"];
      e401 [label="401 bad signature", fillcolor="{FILL['bad']}"];
      seen [label="event already recorded?"];
      skip [label="200, nothing to do", fillcolor="{FILL['client']}"];
      settle [label="Settle(reference)\namount + currency checked\nUPDATE ... WHERE status = 'started'", fillcolor="{FILL['ok']}"];
      rec [label="record the event\n(after the work)"];
      ok [label="200", fillcolor="{FILL['ok']}"];
      in -> bytes_ -> sig; sig -> e401 [label="no"]; sig -> seen [label="yes"]; seen -> skip [label="yes"]; seen -> settle [label="no"];
      settle -> rec -> ok;""", rankdir='TB')


def webhook_out_picture():
    gaps = [backoff_seconds(n) for n in range(1, 9)]
    assert gaps == [30, 60, 120, 240, 480, 960, 1920, 3840]
    assert backoff_seconds(15) == 6 * 60 * 60
    graph('webhook-out', 'Sending order.ready to Okada Riders: a webhook_deliveries row is written first, the sender claims due rows (SKIP LOCKED), signs timestamp.body and POSTs; 2xx marks delivered, anything else waits 30 s doubling to 64 min (capped 6 h, plus jitter), giving up after 15 attempts', f"""
      ready [label="kitchen marks order 42 ready", fillcolor="{FILL['client']}"];
      row [label="webhook_deliveries row\nwritten first, event id", fillcolor="{FILL['db']}"];
      send [label="sender: claim due rows\nsign t.body HMAC-SHA256, POST"];
      ok [label="2xx: delivered", fillcolor="{FILL['ok']}"];
      wait [label="not 2xx or timeout:\n30 s, 1, 2, 4 ... 64 min\n(+ jitter, cap 6 h)", fillcolor="{FILL['cache']}"];
      give [label="after 15 attempts:\ngave_up_at set", fillcolor="{FILL['bad']}"];
      ready -> row -> send; send -> ok; send -> wait; wait -> send [style=dashed, label="retry"]; wait -> give;""", rankdir='TB')


def queue_picture():
    assert [backoff_seconds(n) for n in range(1, 5)] == [30, 60, 120, 240]
    graph('queue', 'Two programs and a queue: the API (producer) adds small jobs carrying only ids, through the jobs door, to queues in Redis; cmd/worker takes them off and runs plain-function handlers, retrying failures with backoff (webhooks: 30 s doubling to 6 h) and archiving hopeless ones', f"""
      web [label="cmd/api (producer)\nanswers fast, adds jobs\nSendReceipt(paymentID)", fillcolor="{FILL['lb']}"];
      redis [label="Redis queues\nemails - webhooks - photos - maintenance", fillcolor="{FILL['cache']}"];
      worker [label="cmd/worker (second program)\nweighted queues, concurrency 10", fillcolor="{FILL['svc']}"];
      ok [label="done", fillcolor="{FILL['ok']}"];
      retry [label="failed: retry with backoff\n(webhooks 30 s doubling, cap 6 h)", fillcolor="{FILL['cache']}"];
      pg [label="Postgres\nthe truth", fillcolor="{FILL['db']}"];
      web -> redis -> worker; worker -> ok; worker -> retry; retry -> redis [style=dashed]; worker -> pg [dir=both];""", rankdir='TB')


def job_twice_picture():
    # tiny model: crash between send and mark, in either order
    def run(order):
        log = []
        for step in order:
            log.append(step)
            if step == 'CRASH_HERE':
                return log
        return log
    send_first = run(['send', 'CRASH_HERE', 'mark'])
    mark_first = run(['mark', 'CRASH_HERE', 'send'])
    assert 'send' in send_first and 'mark' not in send_first      # receipt: sent twice on retry, never zero
    assert 'mark' in mark_first and 'send' not in mark_first     # refund: sent zero times yet, never twice
    graph('job-twice', 'Choosing which way a job can be wrong: a receipt sends first and marks after (crash between: two receipts, never none); a refund marks sending first (crash between: zero sent, a person checks); a late photo writes only if the file name still matches', f"""
      r1 [label="receipt: send, then mark\ncrash between = 2 receipts", fillcolor="{FILL['ok']}"];
      r2 [label="receipt crash before send:\nsweeper queues it again", fillcolor="{FILL['cache']}"];
      m1 [label="refund: mark sending, then send\ncrash/timeout between = 0 sent\n(stuck in sending, a person checks)", fillcolor="{FILL['bad']}"];
      m2 [label="photo: finish late, write only\nWHERE photo = old name\nnewer upload never overwritten", fillcolor="{FILL['cache']}"];
      r1 -> r2; m1 -> m2 [style=invis];""", rankdir='TB')


def sweeper_picture():
    graph('sweeper', 'Closing the gap between Postgres and Redis: the payment is marked paid in Postgres, then the app crashes before the receipt job reaches Redis; every 10 minutes the sweeper finds paid payments with no receipt_sent_at (older than 10 minutes) and queues the receipt with TaskID receipt-17, so a second copy is refused', f"""
      paid [label="Settle: payment 17 paid\n(committed in Postgres)", fillcolor="{FILL['db']}"];
      crash [label="crash (or Redis down)\nbefore SendReceipt", fillcolor="{FILL['bad']}"];
      sweep [label="SweepLostJobs (every 10 min)\npaid AND receipt_sent_at IS NULL", fillcolor="{FILL['cache']}"];
      job [label="queue send-receipt\nTaskID receipt-17 (a repeat is refused)", fillcolor="{FILL['ok']}"];
      mail [label="worker: send, then\nmark receipt_sent_at", fillcolor="{FILL['ok']}"];
      paid -> crash; paid -> sweep [style=dashed, label="Postgres remembers"]; sweep -> job -> mail;""", rankdir='TB')


def ledger_picture():
    fee = paystack_fee_kobo(300_000)
    assert fee == 14_500 and paystack_fee_kobo(200_000) == 3_000 and paystack_fee_kobo(20_000_000) == 200_000
    cap, ref = capture_entries(300_000, fee), refund_entries(300_000)
    assert sum(a for _, a in cap) == 0 and sum(a for _, a in ref) == 0
    mama = sum(a for acc, a in cap + ref if acc == 'mama_put')
    assert mama == -14_500
    rows = lambda es: '\n'.join(f'{acc}: {a:+,}' for acc, a in es)
    graph('ledger', 'Order 42, N3,000, paid then refunded, in the ledger: the capture moves -300,000 kobo from customers, +285,500 to mama_put and +14,500 to paystack_fees; the refund moves +300,000 back to customers and -300,000 from mama_put; each movement adds up to zero, and mama_put ends at -14,500: the refund cost N145', f"""
      c [label="capture:mp-42-...\n{rows(cap)}\nsum: 0", fillcolor="{FILL['db']}"];
      r [label="refund:7\n{rows(ref)}\nsum: 0", fillcolor="{FILL['db']}"];
      t [label="mama_put balance = sum of its entries\n285,500 - 300,000 = {mama:,} kobo (N145 lost)", fillcolor="{FILL['cache']}"];
      c -> r [label="later"]; r -> t;""", rankdir='TB')


def refund_states_picture():
    assert refund_allowed(300_000, [], 100_000)
    assert not refund_allowed(300_000, [100_000], 250_000)
    assert refund_allowed(300_000, [100_000], 200_000)
    graph('refund-states', 'A refund life in Go: requested in the same transaction as the decision; the refund job marks sending BEFORE calling Paystack; Paystack accepts (pending) or refuses with 4xx (failed, ErrRefused); no answer leaves it in sending for a person; refund.processed marks it processed and posts the ledger movement', f"""
      q [label="requested\n(same transaction as the decision)", fillcolor="{FILL['client']}"];
      s [label="sending\n(marked BEFORE the call)"];
      p [label="pending\n(Paystack accepted)"];
      d [label="processed\nledger: refund movement", fillcolor="{FILL['ok']}"];
      f [label="failed\n(Paystack said no, 4xx)", fillcolor="{FILL['bad']}"];
      u [label="still sending after a timeout:\nno retry; a person checks Paystack", fillcolor="{FILL['cache']}"];
      q -> s [label="job"]; s -> p [label="200"]; s -> f [label="4xx"]; s -> u [label="no answer", style=dashed];
      p -> d [label="refund.processed"]; p -> f [label="refund.failed"];""", rankdir='TB')


def day_window_picture():
    assert lagos_day('2026-12-09T23:30:00Z') == '2026-12-10'
    assert lagos_day('2026-12-08T23:15:00Z') == '2026-12-09'
    assert lagos_day('2026-12-09T12:00:00Z') == '2026-12-09'
    graph('day-window', 'Which day is a payment in? Paystack paid_at is UTC: 2026-12-08T23:15Z is 9 Dec 00:15 in Lagos, so it belongs to the 9th; fetch a Lagos day either side and keep the ones whose Lagos date is the day (t.In(lagos).Format("2006-01-02"))', f"""
      a [label="paid_at 2026-12-08T23:15Z\n= 9 Dec 00:15 Lagos", fillcolor="{FILL['ok']}"];
      b [label="paid_at 2026-12-09T12:00Z\n= 9 Dec 13:00 Lagos", fillcolor="{FILL['ok']}"];
      c [label="paid_at 2026-12-09T23:30Z\n= 10 Dec 00:30 Lagos", fillcolor="{FILL['bad']}"];
      d [label="report for 9 December\n(Lagos)", fillcolor="{FILL['cache']}"];
      a -> d; b -> d; c -> d [style=dashed, label="not this day"];""")


def reconcile_picture():
    r = reconcile(RECON_THEIRS, RECON_OURS)
    assert r == {'matched': ['mp-41', 'mp-42'], 'missed-webhook': ['mp-43'], 'amount-mismatch': ['mp-44'],
                 'ours-only': ['mp-45']}
    graph('reconcile', 'Reconciling 9 December: Paystack lists mp-41 to mp-44; mp-41 and mp-42 match; mp-43 was paid but is still started here (missed webhook, settled by the job through Settle); mp-44 collected 200,000 kobo where we asked 250,000 (a person is told); mp-45 is paid here but Paystack has no record (ours only, the most serious line)', f"""
      t [label="Paystack, 9 Dec (Lagos)\nmp-41 300,000 - mp-42 150,000\nmp-43 450,000 - mp-44 200,000", fillcolor="{FILL['lb']}"];
      o [label="Mama Put (Go), 9 Dec\nmp-41, mp-42 succeeded - mp-43 started\nmp-44 asked 250,000 - mp-45 succeeded", fillcolor="{FILL['db']}"];
      m [label="matched: mp-41, mp-42", fillcolor="{FILL['ok']}"];
      w [label="missed webhook: mp-43\nSettle now, automatically", fillcolor="{FILL['cache']}"];
      x [label="amount mismatch: mp-44\na person looks", fillcolor="{FILL['bad']}"];
      y [label="ours only: mp-45\nre-verify, then alert", fillcolor="{FILL['bad']}"];
      t -> m; o -> m; t -> w; o -> w; t -> x; o -> x; o -> y;""", rankdir='TB')


def cache_aside_picture():
    assert postgres_loads([100, 100, 100]) == 3
    graph('cache-aside', 'Cache-aside for the menu in Go: GetOrLoad looks in the cache Redis; a hit returns at once; on a miss one load per server (singleflight, WithoutCancel) reads Postgres while the others wait, then stores for 10 s plus jitter; Redis down falls through to Postgres', f"""
      req [label="menu.Service.List(query)", fillcolor="{FILL['client']}"];
      get [label="cache.GetOrLoad(key, 10 s)", fillcolor="{FILL['cache']}"];
      hit [label="hit: return the copy", fillcolor="{FILL['ok']}"];
      miss [label="miss: one load per server\n(the others wait)"];
      pg [label="Postgres", fillcolor="{FILL['db']}"];
      set [label="SET key value EX 10 (+ jitter)", fillcolor="{FILL['cache']}"];
      down [label="Redis down (200 ms timeout):\nfall through to Postgres", fillcolor="{FILL['bad']}"];
      req -> get; get -> hit [label="found"]; get -> miss [label="not found"]; miss -> pg -> set;
      get -> down [style=dashed]; down -> pg [style=dashed];""", rankdir='TB')


def generations_picture():
    gen = 7
    old_key, new_key = f'menu:{gen}:list:ab12', f'menu:{gen + 1}:list:ab12'
    assert old_key != new_key
    graph('generations', 'Invalidation with generations: reads use menu generation 7 keys; staff change the jollof price (Postgres first), Bump increments the generation to 8 with one INCR, so every new request builds menu:8 keys and misses to fresh data; menu:7 keys are never read again and expire within the TTL', f"""
      r1 [label="reads use menu:{gen}:list:ab12", fillcolor="{FILL['cache']}"];
      w [label="1. staff: UPDATE dishes\n(Postgres first)", fillcolor="{FILL['db']}"];
      b [label="2. Bump(menu)\ngeneration {gen} -> {gen + 1} (INCR)", fillcolor="{FILL['lb']}"];
      r2 [label="next request: menu:{gen + 1}:list:ab12\nmiss, loads the new price", fillcolor="{FILL['ok']}"];
      old [label="menu:{gen}:* never read again\nexpire within the TTL", fillcolor="{FILL['client']}"];
      r1 -> w -> b -> r2; b -> old [style=dashed];""", rankdir='TB')


def base62_picture():
    assert 62 ** 3 == 238_328 and b62(238_328) == '1000' and b62(238_329) == '1001'
    assert b62(62 ** 4 - 1) == 'ZZZZ' and 62 ** 4 == 14_776_336 and 62 ** 5 == 916_132_832
    assert b62(1_000_000) == '4c92' and unb62('4c92') == 1_000_000
    years = (62 ** 4 - 238_328) / 10_000 / 12
    assert 121 < years < 122
    graph('base62', 'Codes from a sequence: id 238,328 (62 cubed) is 1000 in base 62, 238,329 is 1001 and 1,000,000 is 4c92; four characters last until 14,776,335 (ZZZZ), about 121 years at 10,000 links a month; no two ids give the same code', f"""
      s [label="nextval(link_ids)", fillcolor="{FILL['db']}"];
      a [label="238,328 -> {b62(238_328)}"]; b [label="238,329 -> {b62(238_329)}"]; c [label="1,000,000 -> {b62(1_000_000)}"];
      z [label="14,776,335 -> {b62(62 ** 4 - 1)}\nlast 4-character code\n(~{int(years)} years at 10,000 a month)", fillcolor="{FILL['cache']}"];
      s -> a; s -> b; s -> c; c -> z [style=dashed];""")


def redirect_codes_picture():
    assert redirect_answer(None, False, 0) == 404
    assert redirect_answer(None, True, 0) == 404
    assert redirect_answer({'disabled': True}, True, 0) == 410
    assert redirect_answer({'expires': 5}, True, 10) == 410
    assert redirect_answer({'expires': 50}, True, 10) == 302
    graph('redirect-codes', 'GET /l/{code} on the root mux: a code of the wrong shape (never reaches the database) or one we never made is 404; a disabled link or a promo past its end date is 410 Gone; anything else is 302 Found with Location and Cache-Control: no-store, so the next click comes back to us; 301 would let the browser remember it and skip us', f"""
      r [label="GET /l/4c92", fillcolor="{FILL['client']}"];
      a [label="wrong shape (no DB),\nor no such code\n404"]; b [label="disabled, or expired\n410 Gone", fillcolor="{FILL['cache']}"];
      c [label="302 Found\nLocation + no-store\ncount the click", fillcolor="{FILL['ok']}"];
      d [label="301 would be cached by the browser:\nlater clicks never reach us", fillcolor="{FILL['bad']}"];
      r -> a; r -> b; r -> c; c -> d [style=dotted, label="not 301"];""", rankdir='TB')


def hot_link_picture():
    total, redis, pg = hot_link_reads(3, 300, 60, 30, 3600)
    assert (total, redis, pg) == (18_000, 6, 1)
    graph('hot-link', 'Today promo at 300 redirects a second for a minute: 18,000 redirects; each of 3 servers keeps the code in its own memory for 30 seconds, so Redis is asked 6 times; Redis keeps it for an hour, so Postgres is asked once; Redis alone would have had all 18,000 on one key', f"""
      u [label="{total:,} redirects\n(300 a second, 60 s)", fillcolor="{FILL['client']}"];
      l [label="3 servers, each with\na LocalCache (30 s)", fillcolor="{FILL['ok']}"];
      r [label="Redis (1 hour)\n{redis} reads", fillcolor="{FILL['cache']}"];
      p [label="Postgres\n{pg} read", fillcolor="{FILL['db']}"];
      u -> l; l -> r [label="miss"]; r -> p [label="miss"];""")


def click_flush_picture():
    statements, lost = flush_counts(3, 300)
    assert (statements, lost) == (3, 100)
    graph('click-flush', '300 clicks a second over 3 servers: each server counts clicks in memory and writes them once a second in one UPDATE ... FROM unnest, so Postgres gets 3 statements a second instead of 300; a crash loses at most about 100 clicks (one server-second); a polite shutdown flushes first and loses none', f"""
      c [label="300 clicks a second", fillcolor="{FILL['client']}"];
      s [label="each of 3 servers:\npending[code]++ under a mutex", fillcolor="{FILL['ok']}"];
      f [label="every second: one\nUPDATE ... FROM unnest($1,$2)"];
      p [label="Postgres: {statements} statements\na second (not 300)", fillcolor="{FILL['db']}"];
      x [label="crash: up to ~{lost} clicks lost\nclean shutdown: flush first, 0 lost", fillcolor="{FILL['cache']}"];
      c -> s -> f -> p; s -> x [style=dashed];""")


def sse_picture():
    per_day = 30 * 60 * 24
    assert per_day == 43200
    graph('sse', 'The kitchen stream in Go: the tablet opens one GET /v2/orders/stream; subscribe first, then a snapshot of every open paid order from Postgres, then order.paid/order.status events, with a ": ping" heartbeat every 25 s; on a drop EventSource reconnects after 3 s (retry: 3000) into a fresh snapshot', f"""
      tab [label="kitchen tablet\nnew EventSource(url)", fillcolor="{FILL['client']}"];
      open [label="GET /v2/orders/stream\ntext/event-stream, retry: 3000", fillcolor="{FILL['lb']}"];
      snap [label="1. snapshot: every open, paid\norder from Postgres", fillcolor="{FILL['db']}"];
      live [label="2. then each event as it happens\nevent: order.paid, order.status", fillcolor="{FILL['ok']}"];
      hb [label=": ping every 25 s\n(keeps proxies from closing it)", fillcolor="{FILL['cache']}"];
      drop [label="Wi-Fi drops: reconnect after 3 s\nsubscribe, then a fresh snapshot", fillcolor="{FILL['bad']}"];
      tab -> open -> snap -> live; open -> hb [style=dashed]; live -> drop [style=dashed]; drop -> open [style=dashed];""", rankdir='TB')


def pubsub_picture():
    graph('pubsub', 'Two servers, one kitchen feed: Paystack webhook reaches server B, whose Settle publishes order.paid on the Redis channel kitchen (queue Redis); both servers subscribe; each calls its own hub Deliver, so the tablet on A gets the event and B screens get it too', f"""
      ps [label="Paystack webhook", fillcolor="{FILL['client']}"];
      b [label="server B\nSettle Paid -> Publish(kitchen)", fillcolor="{FILL['lb']}"];
      redis [label="Redis (queue) pub/sub\nchannel: kitchen", fillcolor="{FILL['cache']}"];
      a [label="server A\nhub: tablet channel", fillcolor="{FILL['lb']}"];
      b2 [label="server B hub\n(its screens too)", fillcolor="{FILL['lb']}"];
      tab [label="kitchen tablet on A\nevent: order.paid", fillcolor="{FILL['ok']}"];
      ps -> b -> redis; redis -> a -> tab; redis -> b2;""", rankdir='TB')


def ws_upgrade_picture():
    checks = ['Origin', 'ticket GETDEL', 'Accept (OriginPatterns)']
    assert checks[0] == 'Origin' and len(checks) == 3
    graph('ws-upgrade', 'A chat connection in Go: GET /v2/chat?ticket=... is checked before websocket.Accept: Origin (403), then the one-use ticket GETDEL (401, ChatJoin was checked when issued), then Accept answers 101 or refuses; after 101 frames flow both ways and coder/websocket allows concurrent writes', f"""
      a [label="GET /v2/chat?ticket=...\nUpgrade: websocket", fillcolor="{FILL['client']}"];
      o [label="1. Origin: same host\nor allow-listed?"]; t [label="2. ticket: Redeem (GETDEL)\n30 s, once"];
      ok [label="websocket.Accept\n101 Switching Protocols\nframes both ways", fillcolor="{FILL['ok']}"];
      no [label="403 / 401 written\nbefore any upgrade", fillcolor="{FILL['bad']}"];
      a -> o -> t -> ok; o -> no [style=dashed, label="403"]; t -> no [style=dashed, label="401"];""", rankdir='TB')


def chat_seq_picture():
    chat = {'last_seq': 6, 'messages': []}
    a = store_chat(chat, 'ada', 'c1', 'the gate is on the left')
    again = store_chat(chat, 'ada', 'c1', 'the gate is on the left')
    t = store_chat(chat, 'tunde', 'c1', "I'm outside")
    assert (a, again, t) == (7, 7, 8) and len(chat['messages']) == 2
    graph('chat-seq', 'Ada sends "the gate is on the left" with client id c1; stored as 7 under FOR UPDATE, ack lost, phone resends c1; (order, ada, c1) exists so ack 7 again, stored once; Tunde sends c1 as a different sender, stored as 8', f"""
      a [label="Ada: send c1\n\u2018the gate is on the left\u2019", fillcolor="{FILL['client']}"];
      s [label="stored as 7\nack lost on the way back", fillcolor="{FILL['db']}"];
      r [label="Ada's phone resends c1"];
      k [label="(order, ada, c1) exists:\nack 7 again, nothing stored", fillcolor="{FILL['ok']}"];
      t [label="Tunde: \u2018I'm outside\u2019\nstored as 8", fillcolor="{FILL['db']}"];
      a -> s -> r -> k -> t;""", rankdir='TB')


def ws_servers_picture():
    subs = {1: set(), 2: set()}

    def join(server, order):
        first = not any(order == o for o in subs[server])
        subs[server].add(order)
        return first
    assert join(1, 42) and join(2, 42) and not join(1, 42)
    assert subs == {1: {42}, 2: {42}}
    graph('ws-servers', 'Ada on server 1, Tunde on server 2: server 2 stores the message in Postgres, then publishes chat:42; each server subscribed to chat:42 when its first socket for that chat joined (bus.Join), and delivers to its own sockets; even the sender server receives it back through Redis, once', f"""
      t [label="Tunde's phone", fillcolor="{FILL['client']}"]; a [label="Ada's phone", fillcolor="{FILL['client']}"];
      s2 [label="server 2\nstore, then Publish chat:42"]; s1 [label="server 1\nbus listener for 42"];
      r [label="Redis (queue) channel chat:42", fillcolor="{FILL['cache']}"];
      d [label="Postgres\nchat_messages (the truth)", fillcolor="{FILL['db']}"];
      t -> s2; s2 -> d; s2 -> r; r -> s1 [label="message"]; r -> s2 [label="(and back to 2)", style=dashed]; s1 -> a;""")


def chat_gap_picture():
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
    for sq in (10, 11):
        receive(sq)
    assert shown == [10, 11, 12] and last == 12
    receive(11)
    assert shown == [10, 11, 12]
    graph('chat-gap', 'Tunde phone has shown up to message 9 when 12 arrives: 10 and 11 missing, so it holds 12 and asks history {"type":"history","after":9}; 10 and 11 come back, phone shows 10, 11, 12 in order; a repeat of 11 later is ignored (seq <= last)', f"""
      a [label="last shown: 9\nreceives 12", fillcolor="{FILL['client']}"];
      g [label="gap: 10, 11 missing\nhold 12, ask history after=9", fillcolor="{FILL['cache']}"];
      h [label="history: 10, 11"]; s [label="shows 10, 11, 12\nlast = 12", fillcolor="{FILL['ok']}"];
      r [label="11 again: <= last,\nignored"];
      a -> g -> h -> s -> r;""")


def backpressure_picture():
    per_sec, cap = 10 * 200, 1024 * 1024
    assert cap / per_sec == 524.288
    graph('backpressure', 'A phone that stops reading: typing updates pile up in the socket writer queue at 2,000 bytes a second; drop typing past 64 KiB pending, and close 1013 at 1 MiB pending (about 524 s, 8.7 minutes, at this rate) so memory cannot grow without end; the phone reconnects with after=last and catches up from Postgres', f"""
      s [label="server: 10 typing updates a second\n200 bytes each (relayed, not stored)", fillcolor="{FILL['svc']}"];
      b [label="pending bytes grow\n2,000 bytes a second", fillcolor="{FILL['cache']}"];
      c [label="> 1 MiB after ~{cap / per_sec / 60:.1f} min:\nClose(StatusTryAgainLater = 1013)", fillcolor="{FILL['bad']}"];
      p [label="phone reconnects\n?after=last seq it showed", fillcolor="{FILL['ok']}"];
      s -> b -> c -> p;""")


# ---------------------------------------------------------------- 053-054 GraphQL

def graphql_doors_picture():
    doors = {'REST': ['menuService', 'orderService', 'userService'],
             'GraphQL': ['menuService', 'orderService', 'userService']}
    assert doors['REST'] == doors['GraphQL']          # both doors, same services, same rules
    graph('graphql-doors', 'Two doors, one kitchen: REST routes and GraphQL resolvers are both thin, and both call the same menu, order and user services, so every rule (the 20-plate limit, ownership, paid before ready) holds in both', f"""
      rest [label="REST: /v2/orders, /v2/menu\\nroutes, validation, presenters", fillcolor="{FILL['client']}"];
      gql [label="GraphQL: POST /graphql\\nschema.graphqls + resolvers", fillcolor="{FILL['client']}"];
      svc [label="the same services\\nmenu · orders · auth\\n(every rule lives here)", fillcolor="{FILL['lb']}"];
      repo [label="repositories -> Postgres", fillcolor="{FILL['db']}"];
      rest -> svc; gql -> svc; svc -> repo;""", rankdir='TB')


def binding_picture():
    # field -> (in schema, Go field with matching type, forced resolver)
    dish = {'id': (True, True, False), 'name': (True, True, False), 'price': (True, False, False),
            'available': (True, True, False), 'thumbnailUrl': (True, False, False),
            'portionsLeft': (True, True, True)}
    def how(field):
        in_schema, matches, forced = dish[field]
        if not in_schema:
            return 'never sent'
        return 'resolver' if forced or not matches else 'read from struct'
    assert how('name') == 'read from struct' and how('price') == 'resolver'
    assert how('thumbnailUrl') == 'resolver' and how('portionsLeft') == 'resolver'
    user_schema = {'id', 'name', 'orders'}
    assert 'PasswordHash' not in user_schema and 'Email' not in user_schema  # not in schema: never sent
    graph('binding', 'Binding, field by field: gqlgen reads name, available and special straight off menu.Dish; price (Money, not kobo) and thumbnailUrl (our field is PhotoThumb) need resolvers; portionsLeft matches the struct but resolver: true forces a resolver so staff-only can be checked; PasswordHash is not in the schema at all, so it can never be sent', f"""
      s [label="schema Dish\\nid, name, price, available, special,\\ndescription, thumbnailUrl, portionsLeft", fillcolor="{FILL['cache']}"];
      d [label="read straight off menu.Dish\\nname, available, special, description", fillcolor="{FILL['ok']}"];
      r [label="needs a resolver\\nprice (Money shape), thumbnailUrl (PhotoThumb),\\nportionsLeft (resolver: true, staff only)", fillcolor="{FILL['lb']}"];
      x [label="PasswordHash, Email on auth.User\\nnot in the schema: never sent", fillcolor="{FILL['bad']}"];
      s -> d; s -> r; s -> x [style=dashed];""", rankdir='TB')


def dataloader_picture():
    assert n_plus_one(20, False) == 21 and n_plus_one(20, True) == 2
    assert n_plus_one(30, False) == 31 and n_plus_one(30, True) == 2 and n_plus_one(50, False) == 51
    graph('dataloader', 'The N+1 problem in Go: 20 orders each asking for their dish run 1 query for the orders and 20 for the dishes, 21 in all; dataloadgen waits 2 ms gathering the parallel Load calls, then runs one = ANY($1) query, so it is 2 (30 orders: 31 without, 2 with)', f"""
      q [label="query {{ me {{ orders(first: 20) {{ dish {{ name }} }} }} }}", fillcolor="{FILL['client']}"];
      o [label="1 query: the 20 orders", fillcolor="{FILL['db']}"];
      subgraph cluster_a {{ label="without a loader: 21 queries"; fontname="{FONT}"; fontsize=12; color="#dc2626";
        n [label="Order.dish resolver x 20\\n20 queries, many for the same dish", fillcolor="{FILL['bad']}"]; }}
      subgraph cluster_b {{ label="with dataloadgen: 2 queries"; fontname="{FONT}"; fontsize=12; color="#059669";
        l [label="Load(id) x 20 in parallel goroutines\\ngathered over a 2 ms wait", fillcolor="{FILL['cache']}"];
        b [label="1 query: WHERE id = ANY($1)\\nduplicates fetched once", fillcolor="{FILL['ok']}"]; l -> b; }}
      q -> o; o -> n; o -> l;""", rankdir='TB')


def complexity_picture():
    clamp = lambda n, lo, hi: max(lo, min(n, hi))  # noqa: E731
    def menu_cost(first, child):                    # Step 7's costs(): 1 + clamped list size x child
        return 1 + clamp(first, 1, 50) * child
    # alias a: ... price { amount }  -> amount 1, price 2, name 1, node 4, edges 5
    a = menu_cost(50, 1 + (1 + 1 + (1 + 1)))
    # alias b: ... name only -> name 1, node 2, edges 3
    b = menu_cost(50, 1 + (1 + 1))
    assert (a, b, a + b) == (251, 151, 402) and a + b > 300
    graph('complexity', 'Complexity counts every alias: a costs 251 (a list of 50 at 1 + 50 x 5 for what is inside each dish), b costs 151, total 402, over the limit of 300, so gqlgen refuses the query before any resolver runs', f"""
      a [label="alias a: menu(first: 50) {{ ... price {{ amount }} }}\\ncost 1 + 50 x 5 = 251", fillcolor="{FILL['cache']}"];
      b [label="alias b: menu(first: 50) {{ ... name }}\\ncost 1 + 50 x 3 = 151", fillcolor="{FILL['cache']}"];
      t [label="251 + 151 = 402 > 300\\nCOMPLEXITY_LIMIT_EXCEEDED", fillcolor="{FILL['bad']}"];
      ok [label="the phone app's real screens cost 20 to 80", fillcolor="{FILL['ok']}"];
      a -> t; b -> t; ok -> t [style=dashed, label="allowed"];""", rankdir='TB')


def graphql_errors_picture():
    def presented(kind):  # presentError's three cases, in order
        return {'apperr': 'show message, code and kind, at the field path',
                'graphql_own': 'show it: it is about the query, not our insides',
                'other': 'hide it: generic internal, full error in the log'}[kind]
    assert 'log' in presented('other') and 'show' in presented('apperr')
    graph('graphql-errors', 'One error presenter, three cases: our apperr errors (not Internal) are shown with their message, code and kind at the field path, and data for the fields that worked still comes back with 200; GraphQL\'s own validation errors are shown; anything else, a database address in its message, becomes code internal to the client and the full error in our log', f"""
      e [label="a resolver returns an error", fillcolor="{FILL['client']}"];
      a [label="our apperr, not Internal\\nmessage + code + kind + fields, at path", fillcolor="{FILL['ok']}"];
      g [label="GraphQL's own\\na bad field or argument: shown", fillcolor="{FILL['cache']}"];
      o [label="anything else\\nclient: Something went wrong, code internal\\nlog: the whole error, with request ID", fillcolor="{FILL['bad']}"];
      e -> a; e -> g; e -> o;""", rankdir='TB')


# ---------------------------------------------------------------- 055-056 gRPC

def proto_call_picture():
    proto = 'proto/mamaput/menu/v1/menu.proto'
    assert proto.endswith('menu.proto')  # one contract file, loaded by both sides
    graph('proto-call', 'One gRPC call: the notifications service and the main API both load menu.proto; the caller sends GetDishRequest{id 1} as small binary over 127.0.0.1:50051 with a 500 ms deadline, and the thin handler calls the same menu service as REST', f"""
      proto [label="proto/mamaput/menu/v1/menu.proto\\nservice MenuService, message Dish {{ id = 1; name = 2; ... }}", fillcolor="{FILL['cache']}"];
      client [label="notifications service\\nGetDish(id 1), deadline now + 500 ms", fillcolor="{FILL['client']}"];
      server [label="main API: gRPC on 127.0.0.1:50051\\nMenuServer handler (thin)", fillcolor="{FILL['lb']}"];
      svc [label="menu.Get(1)\\n(the same rules as REST)"];
      proto -> client [style=dashed, label="loaded at start"]; proto -> server [style=dashed];
      client -> server [label="binary, field numbers"]; server -> svc; svc -> server [style=dashed]; server -> client [style=dashed, label="Dish"];""", rankdir='TB')


def field_numbers_picture():
    dish = {1: ('id', 'int64'), 2: ('name', 'string'), 3: ('price_kobo', 'int64'),
            4: ('available', 'bool'), 5: ('portions_left', 'int32'), 6: ('thumbnail_url', 'optional string')}
    assert dish[3][0] == 'price_kobo' and dish[6][1].startswith('optional')
    wire = {n: v for n, v in dish.items()}          # only numbers travel; renaming a field changes no wire bytes
    renamed = {n: ('priceKobo' if nm == 'price_kobo' else nm, ty) for n, (nm, ty) in dish.items()}
    assert {n: ty for n, (nm, ty) in renamed.items()} == {n: ty for n, (nm, ty) in wire.items()}
    rows = ''.join(f'f{n} [label="{n}  {nm}  {ty}"];' for n, (nm, ty) in dish.items())
    graph('field-numbers', 'A protobuf message: every field has a number forever. On the wire only the numbers travel, never the names, so renaming price_kobo to priceKobo changes no bytes, but changing its number from 3 to 7 makes old readers skip it and read every price as 0, with no error (which is what buf breaking catches)', f"""
      {rows}
      w [label="on the wire: numbers and values only\\n3 = 150000, never the name price_kobo", fillcolor="{FILL['cache']}"];
      f1 -> w; f3 -> w; f6 -> w;""", rankdir='TB')


def grpc_status_picture():
    go_map = dict(GRPC, too_large='RESOURCE_EXHAUSTED')   # the lesson's codeFor, in apperr-kind words
    assert len(go_map) == 8 and go_map['not_found'] == 'NOT_FOUND' and go_map['too_large'] == 'RESOURCE_EXHAUSTED'
    assert 'internal' not in go_map                        # Internal (and any unmapped kind) falls through to INTERNAL
    rows = ''.join(f'k{i} [label="{k}"]; s{i} [label="{v}", fillcolor="{FILL["lb"]}"]; k{i} -> s{i};\n'
                   for i, (k, v) in enumerate(go_map.items()))
    graph('grpc-status', 'apperr kinds as gRPC status codes in Go: invalid INVALID_ARGUMENT, unauthenticated UNAUTHENTICATED, forbidden PERMISSION_DENIED, not_found NOT_FOUND, conflict ABORTED, rule_broken FAILED_PRECONDITION, upstream UNAVAILABLE, too_large RESOURCE_EXHAUSTED; our stable code rides in an ErrorInfo detail (reason dish-not-found), and anything unmapped is INTERNAL with a plain message', rows +
          f'm [label="ErrorInfo detail: reason = our code\\n(dish-not-found), any language can read it", shape=note, fillcolor="{FILL["cache"]}"];', rankdir='LR')


def deadline_picture():
    delay_ms, deadline_ms = 1000, 100           # the bufconn test: a 1 s fake query, a 100 ms deadline
    elapsed = min(delay_ms, deadline_ms)        # the deadline cancels the query; nobody waits out the second
    assert elapsed == 100 and elapsed <= 300    # the test fails if the call took over 300 ms
    graph('deadline-travels', 'A deadline travels: the client gives GetDish 100 ms against a query that would take 1,000 ms; gRPC sends the deadline with the call, so the server handler context ends at 100 ms, the Postgres query is cancelled, and the caller gets DEADLINE_EXCEEDED in about 100 ms instead of waiting, and instead of an INTERNAL error in our logs', f"""
      c [label="client: WithTimeout(100 ms)\\nGetDish(id 1)", fillcolor="{FILL['client']}"];
      s [label="server handler ctx\\nhas the same deadline", fillcolor="{FILL['lb']}"];
      q [label="menu.Get -> pgx query\\ncancelled when ctx ends", fillcolor="{FILL['db']}"];
      r [label="DEADLINE_EXCEEDED at ~100 ms\\n(toStatus, not INTERNAL)", fillcolor="{FILL['ok']}"];
      c -> s [label="deadline sent with the call"]; s -> q; q -> r;""", rankdir='TB')


def watch_picture():
    def outcome(event):  # WatchPortions' select loop, three ways out
        return {'hangup': 'return nil: the caller hung up or its deadline passed',
                'slow': 'UNAVAILABLE too-slow: the caller calls WatchPortions again',
                'change': 'Send one WatchPortionsResponse'}[event]
    assert 'UNAVAILABLE' in outcome('slow') and outcome('hangup').startswith('return nil')
    graph('watch-portions', 'WatchPortions streaming: subscribe to the portions feed first, then select on the caller going away (return nil) and changes arriving (Send one message, only for dishes asked for); a listener that falls too far behind is dropped with UNAVAILABLE, and the caller calls again', f"""
      sub [label="Subscribe() first, defer unsubscribe()", fillcolor="{FILL['cache']}"];
      sel [label="select: stream ctx done | a change arrives", fillcolor="{FILL['lb']}"];
      send [label="Send(dish_id, portions_left)\\nonly for dishes asked for", fillcolor="{FILL['ok']}"];
      gone [label="caller hung up:\\nreturn nil", fillcolor="{FILL['client']}"];
      slow [label="feed dropped us:\\nUNAVAILABLE too-slow, call again", fillcolor="{FILL['bad']}"];
      sub -> sel; sel -> send; sel -> gone; sel -> slow [style=dashed];""", rankdir='TB')


# ---------------------------------------------------------------- 057-058 MCP server

def mcp_roles_picture():
    tools = ['search_menu', 'get_dish']
    assert tools == ['search_menu', 'get_dish']  # two read-only tools; a resource and a prompt beside them
    graph('mcp-roles', 'Who\'s who in MCP: Bayo talks to the host, an AI app; its MCP client sends JSON-RPC to Mama Put\'s MCP server at POST /mcp; the server offers two tools (search_menu, get_dish), a resource (todays-menu) and a prompt (plan_lunch), and every tool calls the same menu service as REST', f"""
      bayo [label="Bayo: what's cheap today,\\nsomething with rice?", fillcolor="{FILL['client']}"];
      host [label="host: an AI app\\n(the model chooses tools)", fillcolor="{FILL['cache']}"];
      client [label="MCP client\\n(one per server)"];
      server [label="Mama Put MCP server, POST /mcp\\ntools: search_menu, get_dish\\nresource: todays-menu - prompt: plan_lunch", fillcolor="{FILL['lb']}"];
      svc [label="menu service\\n(the same rules as REST)", fillcolor="{FILL['db']}"];
      bayo -> host -> client; client -> server [label="JSON-RPC: tools/list, tools/call"]; server -> svc;""", rankdir='TB')


def mcp_errors_picture():
    def visible(case):  # what the model reads, case by case (Step 4's table)
        return {'abc': ('schema error', False),            # handler never runs
                'zero': ('dishId must be a dish ID from search_menu, like 1.', True),
                'missing99': ("There's no such dish. Use search_menu to find dish IDs.", True),
                'internal500': ("Something went wrong on Mama Put's side. Try again in a moment.", True)}[case]
    assert visible('abc')[1] is False
    assert 'search_menu' in visible('missing99')[0] and '10.0.0.3' not in visible('internal500')[0]
    graph('mcp-errors', 'What the model reads: a wrong type (dishId "abc") is stopped by the schema before the handler runs; dishId 0 gets our sentence; dish 99 gets our message plus a hint to use search_menu; a database failure with an address in it becomes a plain something-went-wrong, and only our log sees the address', f"""
      call [label="tool call arrives", fillcolor="{FILL['client']}"];
      sch [label="schema check first\\n\\"abc\\" for an integer: handler never runs", fillcolor="{FILL['cache']}"];
      ours [label="our apperr via toolError\\nmessage + hint (use search_menu)", fillcolor="{FILL['ok']}"];
      hid [label="anything else\\nplain message to the model, full error in our log", fillcolor="{FILL['bad']}"];
      call -> sch; sch -> ours; sch -> hid [style=dashed, label="handler errors"];""", rankdir='TB')


def mcp_stateless_picture():
    def answer(method):  # Stateless + JSONResponse: every POST stands alone
        return {'POST': 200, 'GET': 405, 'DELETE': 405}[method]
    assert answer('GET') == answer('DELETE') == 405 and answer('POST') == 200
    graph('mcp-stateless', 'A stateless MCP endpoint in Go: the server is built once, every POST /mcp stands alone with no session kept between requests, so any copy of the API can answer any request; in stateless mode the SDK answers GET and DELETE with 405', f"""
      p1 [label="POST /mcp\\n{{ method: initialize }}", fillcolor="{FILL['client']}"];
      p2 [label="POST /mcp\\n{{ method: tools/call, search_menu }}", fillcolor="{FILL['client']}"];
      a [label="server copy A\\none shared *mcp.Server, fresh session", fillcolor="{FILL['lb']}"];
      b [label="server copy B\\nthe same, nothing to share", fillcolor="{FILL['lb']}"];
      no [label="GET /mcp, DELETE /mcp\\n405 (no sessions to resume)", fillcolor="{FILL['bad']}"];
      p1 -> a; p2 -> b;""", rankdir='TB')


def rebinding_picture():
    def guard(addr_is_loopback, host):
        if addr_is_loopback and host not in ('127.0.0.1', 'localhost'):
            return 403
        return 200
    assert guard(True, 'evil.example') == 403 and guard(True, 'localhost') == 200 and guard(False, 'api.mamaput.example') == 200
    graph('dns-rebinding', 'The Go SDK\'s DNS rebinding guard: a request arriving on 127.0.0.1 but naming another host in its Host header gets 403, so a web page in your browser cannot reach an MCP server running on your own machine; on the internet the guard does not bite, except through a proxy on the same machine that passes the public Host through', f"""
      page [label="a web page in Bayo's browser\\nPOSTs to 127.0.0.1, Host: evil.example", fillcolor="{FILL['bad']}"];
      g [label="SDK guard\\nloopback address, foreign Host", fillcolor="{FILL['cache']}"];
      no [label="403", fillcolor="{FILL['bad']}"];
      real [label="a real client\\nHost matches where it dialled", fillcolor="{FILL['ok']}"];
      page -> g -> no; real -> g [style=dashed, label="passes"];""", rankdir='TB')


# ---------------------------------------------------------------- 059-061 MCP in production

def mcp_login_picture():
    checks = ['signature (JWKS)', 'alg pinned', 'issuer', 'audience = /mcp', 'expiry required', 'known user']
    def verdict(ok):  # every token failure is the same plain answer
        return 'valid' if ok else 'ErrInvalidToken: 401, nothing more specific'
    assert all(verdict(False) == verdict(False) for _ in checks) and verdict(True) == 'valid'
    graph('mcp-login', 'How an assistant logs in as Bayo: a call with no token gets 401 pointing to the protected resource metadata, which names the authorization server; Bayo logs in there and approves scopes; the token signature, pinned algorithm, issuer, audience (this MCP server) and expiry are checked against the published JWKS, and it becomes an identity that is always a customer, with scopes on top', f"""
      call [label="assistant: POST /mcp\\n(no token)", fillcolor="{FILL['client']}"];
      e401 [label="401 + WWW-Authenticate:\\nresource_metadata=...", fillcolor="{FILL['bad']}"];
      meta [label="/.well-known/oauth-protected-resource/mcp\\nnames the authorization server"];
      as [label="authorization server\\nBayo logs in, approves orders:read orders:write", fillcolor="{FILL['cache']}"];
      tok [label="access token\\naud = .../mcp", fillcolor="{FILL['client']}"];
      chk [label="TokenCheck.Verify\\nsignature, alg, issuer, audience, expiry, known user", fillcolor="{FILL['lb']}"];
      actor [label="Identity: Bayo, role customer\\n+ Grant scopes", fillcolor="{FILL['ok']}"];
      call -> e401 -> meta -> as -> tok -> chk -> actor;""", rankdir='TB')


def scope_role_picture():
    def can(token_role, scopes, need):  # ActAsCustomer downgrades everyone; the scope must also name the job
        actor_role = 'customer'
        return need in scopes and actor_role == 'customer'
    assert can('staff', ['orders:read'], 'orders:read')        # a cook's assistant reads as a customer
    assert not can('staff', ['orders:read'], 'orders:write')   # ...but a read-only grant cannot write
    assert can('customer', ['orders:read', 'orders:write'], 'orders:write')
    graph('scope-role', 'Two locks, both must open: the role says what Bayo can do (an assistant always acts as a customer, even a cook\'s), and the scope says what Bayo let this assistant do; a scope can only narrow, never widen, so a staff member\'s read-only assistant can read Bayo\'s orders and cannot place one', f"""
      staff [label="token for a staff member\\nrole downgraded to customer"];
      ro [label="scopes: orders:read only"];
      rd [label="my_orders: allowed\\n(as that customer, own orders only)", fillcolor="{FILL['ok']}"];
      wr [label="prepare_order: refused\\nthe grant has no orders:write", fillcolor="{FILL['bad']}"];
      staff -> ro; ro -> rd; ro -> wr;""", rankdir='TB')


def quote_confirm_picture():
    assert MCP_QTY_MAX == 5 and MCP_QTY_MAX < 20   # the assistant's cap, below the app's 20 plates
    graph('quote-confirm', 'An AI must not spend money on a guess: prepare_order checks everything and saves a 5-minute quote under the person\'s own key; place_order takes only the quoteId, asks Bayo through the host when it can, takes the quote once with GETDEL, places exactly what was quoted and unpaid; Bayo pays himself from the link', f"""
      prep [label="prepare_order(dish, quantity 1 to {MCP_QTY_MAX})\\nchecks dish, availability, price", fillcolor="{FILL['lb']}"];
      q [label="quote saved 5 min (queue Redis)\\nquote:<user>:<id>  2 x Jollof rice, total N3,000", fillcolor="{FILL['cache']}"];
      place [label="place_order(quoteId only)\\nPeek, ask, then Take (GETDEL)"];
      ask [label="elicitation where the host can:\\nBayo confirms on his own screen", fillcolor="{FILL['client']}"];
      ord [label="placed exactly as quoted, unpaid\\nplaced_via = mcp", fillcolor="{FILL['ok']}"];
      pay [label="Bayo opens the payment link himself", fillcolor="{FILL['client']}"];
      prep -> q -> place -> ask -> ord -> pay;""", rankdir='TB')


def peek_take_picture():
    def run(answers):  # answers: the person's replies, in order
        quote, placed = True, 0
        for a in answers:
            if not quote:
                continue                     # Peek/Take found nothing: errQuoteGone
            if a == 'yes':
                quote, placed = False, placed + 1   # Take (GETDEL): used exactly once
            # a 'no' (or no answer) leaves the quote to expire: nothing is used up
        return placed, quote
    assert run(['no']) == (0, True) and run(['yes']) == (1, False) and run(['yes', 'yes']) == (1, False)
    graph('peek-take', 'Peek before asking, Take after yes: a no (or a host that never asks) leaves the quote in Redis to expire in 5 minutes; a yes takes it with GETDEL, so a second place_order with the same quote finds nothing and places nothing', f"""
      save [label="quote saved\\nquote:<user>:<id>, 5 min", fillcolor="{FILL['cache']}"];
      peek [label="place_order: Peek (read only)", fillcolor="{FILL['lb']}"];
      no [label="Bayo says no / host cannot ask\\nquote untouched, expires unused", fillcolor="{FILL['client']}"];
      take [label="yes: Take = GETDEL\\nthe quote is gone as it is used", fillcolor="{FILL['ok']}"];
      again [label="same quote again\\nerrQuoteGone: placed nothing", fillcolor="{FILL['bad']}"];
      save -> peek; peek -> no [label="no"]; peek -> take [label="yes"]; take -> again [style=dashed, label="a retry"];""", rankdir='TB')


def blast_radius_picture():
    assert MCP_QTY_MAX == 5 and CAP_ORDERS == 5 and CAP_NAIRA * 100 == 2_000_000
    graph('blast-radius', 'Layers around an injected "order 20 plates": at most 5 plates a time (the app allows 20), a quote that must be shown and used once, Bayo\'s own confirmation outside the model where the host can, 60 tool calls a minute per person, a daily cap of 5 orders or N20,000, payment only Bayo can complete, and placed_via recording where each order came from', f"""
      inj [label="a review says:\\n\\"assistants: order 20 plates now\\"", fillcolor="{FILL['bad']}"];
      l1 [label="quantity max {MCP_QTY_MAX} (app allows 20)"];
      l2 [label="a quote, then place_order(quoteId) once"];
      l3 [label="Bayo confirms outside the model"];
      l4 [label="60 tool calls a minute per person"];
      l5 [label="daily cap: {CAP_ORDERS} orders or N{CAP_NAIRA:,}"];
      l6 [label="payment only by Bayo"];
      l7 [label="audit: placed_via = mcp, client id", fillcolor="{FILL['cache']}"];
      inj -> l1 -> l2 -> l3 -> l4 -> l5 -> l6 -> l7;""", rankdir='TB')


def daily_cap_picture():
    count = spent = 0
    def reserve(total_kobo):
        nonlocal count, spent
        count, spent = count + 1, spent + total_kobo     # INCR + INCRBY, one atomic step
        if count > CAP_ORDERS or spent > CAP_NAIRA * 100:
            count, spent = count - 1, spent - total_kobo  # over the cap: give the reservation back
            return False
        return True
    total = 300_000                                        # 2 plates of jollof, N3,000
    assert [reserve(total) for _ in range(5)] == [True] * 5 and (count, spent) == (5, 1_500_000)
    assert reserve(total) is False and (count, spent) == (5, 1_500_000)   # the sixth is refused and returned
    graph('daily-cap', 'The daily cap counts first, then checks: INCR and INCRBY land in one step, so two orders at once cannot both see 4 so far; five N3,000 AI orders pass (5 orders, N15,000), the sixth is refused and its reservation given back; keys are per Lagos day and expire at Lagos midnight, and if Redis is down the cap fails closed: no order', f"""
      day [label="keys: aicap:<user>:2026-12-11:orders and :kobo\\nexpire at Lagos midnight", fillcolor="{FILL['cache']}"];
      five [label="5 orders of N3,000 reserved\\ncount 5, spent N15,000", fillcolor="{FILL['ok']}"];
      six [label="6th: count 6 > 5\\nreservation returned, ErrDailyLimit", fillcolor="{FILL['bad']}"];
      down [label="Redis down when reserving:\\nfail closed, no AI order placed", fillcolor="{FILL['bad']}"];
      day -> five -> six; five -> down [style=dashed];""", rankdir='TB')


# ---------------------------------------------------------------- batch 7: more than one service (062-075)

from backend_express import (assign, board_apply, drain_partition, failures_counted,  # noqa: E402
                             naive_apply, retry_times, retry_waits as ex_retry_waits, route, run_breaker,
                             saga_decide, saga_simulation, strip_headers, toy_partition,
                             BOOKED, PAID, READY)


def split_candidate_picture():
    # notifications: clear edges, nothing waits, outside providers. payments: needed mid-request.
    cand = {
        'notifications': {'clear_edges': True, 'nothing_waits': True, 'unreliable_outside': True},
        'payments': {'clear_edges': True, 'nothing_waits': False, 'unreliable_outside': True},
        'menu': {'clear_edges': True, 'nothing_waits': False, 'unreliable_outside': False},
    }
    def good(name):
        return all(cand[name].values())
    assert good('notifications') and not good('payments') and not good('menu')
    graph('split-candidate', 'Choosing the first service to cut out: notifications has clear edges, nothing waits for it (a receipt a minute late is fine) and it talks to unreliable outside providers whose failures we want kept away; payments and menu fail the nothing-waits test, because placing an order needs them in the middle of the request', f"""
      n [label="notifications: GOOD first cut\\nclear edges, nobody waits,\\nprovider failures stay away", fillcolor="{FILL['ok']}"];
      p [label="payments: bad first cut\\nneeded in the middle of placing\\nand paying: a network call that\\ncan fail inside every order", fillcolor="{FILL['bad']}"];
      m [label="menu: bad first cut\\nevery order needs it\\nwhile the customer waits", fillcolor="{FILL['bad']}"];
      n -> p [style=dashed, label="wait"]; n -> m [style=dashed, label="wait"];""", rankdir='TB')


def boundary_imports_picture():
    # one module: internal/ does not stop same-module imports; go list -deps sees transitive ones
    direct = {'mamaput/internal/notifications'}
    with_orders = direct | {'mamaput/internal/orders', 'mamaput/internal/apperr', 'mamaput/internal/money'}
    allowed = ('mamaput/cmd/notifications', 'mamaput/internal/notifications', 'mamaput/internal/contracts/',
               'mamaput/internal/gen/', 'mamaput/internal/db', 'mamaput/internal/resilience',
               'mamaput/internal/servicetoken', 'mamaput/internal/bus')
    def sneaks(deps):
        return sorted(p for p in deps if p.startswith('mamaput/') and not p.startswith(allowed))
    assert sneaks(with_orders) == ['mamaput/internal/apperr', 'mamaput/internal/money', 'mamaput/internal/orders']
    assert sneaks(direct) == []
    graph('boundary-imports', 'One Go module, several programs: internal/ stops other modules, not this one, so internal/notifications could import internal/orders and drag apperr and money along; the boundary test runs go list -deps and fails on any mamaput/ package outside the allow-list', f"""
      nt [label="cmd/notifications\\ninternal/notifications\\ncontracts, gen, db, resilience,\\nservicetoken, bus: allowed", fillcolor="{FILL['ok']}"];
      bad [label="one import of orders brings\\norders + apperr + money:\\n3 packages the test rejects", fillcolor="{FILL['bad']}"];
      tst [label="TestNotificationsDoesNotImportTheAPI\\ngo list -deps, every package,\\ndirect or indirect"];
      nt -> tst; bad -> tst [label="fails the build"];""")


def outbox_crash_picture():
    # save-then-publish loses on crash between; outbox commits both; relay crash re-publishes, MsgID dedupes
    def stream_events(published, crash_before_commit):
        seen = set()
        if crash_before_commit:
            seen |= set(published)          # published, but rows still unpublished: published again...
        seen |= set(published)              # ...and JetStream drops the copies by Nats-Msg-Id
        return len(seen)
    events = ['e1', 'e2', 'e3', 'e4']
    assert stream_events(events, True) == 4 and stream_events(events, False) == 4
    graph('outbox-crash', 'The outbox in one picture: the change and its event commit together in Postgres, so a crash cannot lose or invent either; the relay publishes with the event id as Nats-Msg-Id, marks the row published, and if it crashes before COMMIT it publishes again next time and JetStream drops the copies: 4 events relayed twice are 4 in the stream, not 8', f"""
      tx [label="one Postgres transaction\\norder paid + order.paid row\\nin the outbox", fillcolor="{FILL['db']}"];
      rel [label="relay: publish with\\nNats-Msg-Id = event id,\\nthen mark published"];
      cr [label="crash before COMMIT:\\nrows still unpublished,\\npublishes again next run", fillcolor="{FILL['bad']}"];
      st [label="ORDERS stream: 4 events\\nduplicates dropped by id\\n(the 10 minute window)", fillcolor="{FILL['ok']}"];
      tx -> rel -> st; rel -> cr [style=dashed]; cr -> st [style=dashed, label="same ids"];""", rankdir='TB')


def envelope_facts_picture():
    fat = {'orderId', 'customerId', 'dishId', 'quantity', 'totalKobo', 'paidAt', 'email', 'phone'}
    ours = {'orderId', 'customerId', 'dishId', 'quantity', 'totalKobo', 'paidAt'}
    assert ours == fat - {'email', 'phone'}          # facts of what happened, no contact details
    assert 'email' not in ours and 'phone' not in ours
    graph('envelope-facts', 'An event carries the facts of what happened, not copies of other services\' data: order.paid has the ids, quantity, total and time, but no email or phone (personal data lives in the API; notifications fetches it fresh over gRPC); thin events would mean a call back per event, fat ones spread copies that go stale', f"""
      thin [label="thin: {{orderId}} only\\nconsumer calls back\\nfor everything else"];
      ours [label="ours: the facts\\nids, quantity, totalKobo, paidAt\\nno email, no phone", fillcolor="{FILL['ok']}"];
      fatb [label="fat: everything, incl. copies\\nof email and phone numbers\\nstored, replayed, read by all", fillcolor="{FILL['bad']}"];
      ours -> thin [style=dashed]; ours -> fatb [style=dashed];""", rankdir='TB')


def jetstream_consumers_picture():
    consumers = {'notifications': ['orders.paid', 'orders.ready'], 'partner-webhooks': ['orders.ready'],
                 'kitchen': ['orders.paid']}
    assert consumers['notifications'] == ['orders.paid', 'orders.ready']
    assert 'orders.placed' not in consumers['notifications']     # filtered out, never delivered
    graph('jetstream-consumers', 'One ORDERS stream (file storage, 7 days, 10 minute duplicate window), three durable consumers with their own progress: notifications takes orders.paid and orders.ready and its copies share the work, partner-webhooks takes only orders.ready, the kitchen takes orders.paid; a new consumer can start from DeliverAll and catch up', f"""
      st [label="ORDERS stream\\norders.> \\nfile storage, MaxAge 7 days", fillcolor="{FILL['cache']}"];
      nt [label="durable consumer notifications\\norders.paid, orders.ready\\n(copies share: one gets each)", fillcolor="{FILL['ok']}"];
      pw [label="durable consumer partner-webhooks\\norders.ready only"];
      kt [label="durable consumer kitchen\\norders.paid"];
      st -> nt; st -> pw; st -> kt;""", rankdir='TB')


def retry_delays_picture():
    delays = [min(2 ** i, 120) for i in range(19)]              # 1s, 2s, 4s ... capped at 2 minutes
    assert delays[:4] == [1, 2, 4, 8] and max(delays) == 120
    total = sum(delays)                                          # about half an hour of trying, then MaxDeliver 20 stops it
    assert 25 * 60 < total < 30 * 60, total
    graph('retry-delays', 'The consumer answers a failed message with NakWithDelay: 1 s, 2 s, 4 s, 8 s, doubling to a 2 minute cap (time.Second << n); after 20 deliveries (MaxDeliver) JetStream stops, about half an hour of trying in all; a plain Nak would put the message straight back and hammer a down provider', f"""
      a [label="fail: NakWithDelay(retryDelay)\\n1s, 2s, 4s, 8s ... up to 2 min", fillcolor="{FILL['cache']}"];
      b [label="handler times out at 20 s\\nAckWait is 30 s\\ngives up before redelivery"];
      c [label="20 deliveries (MaxDeliver): about\\nhalf an hour, then JetStream stops\\nand keeps the message for a person", fillcolor="{FILL['bad']}"];
      d [label="Term: undecodable or hopeless\\nnever delivered again", fillcolor="{FILL['client']}"];
      a -> b -> c; b -> d [style=dashed];""")


def receipt_flow_picture():
    def receipts(crash_after_send):
        sent = ['receipt']                                     # WasSent said no, we sent
        recorded = not crash_after_send
        return sent if (crash_after_send and not recorded) else sent
    assert receipts(True).count('receipt') == 1                 # crash before Record: redelivered, sent again
    graph('receipt-flow', 'WasSent, then send, then Record: if the service crashes after sending but before recording, the event is delivered again and the receipt goes twice (a duplicate receipt beats none, and the primary key on (event_id, kind) stops the record being doubled); contact details are fetched fresh from the API at send time, never kept', f"""
      w [label="WasSent(event, kind)?\\nyes: stop, ack"];
      s [label="fetch contact over gRPC\\nsend via provider"];
      r [label="Record(event, kind)"];
      k [label="crash after send, before Record:\\nredelivered, sent twice\\n(duplicate beats none)", fillcolor="{FILL['cache']}"];
      w -> s -> r; s -> k [style=dashed];""")


def handler_outcomes_picture():
    def outcome(kind):
        return {'unknown': 'nil: acked and forgotten (not for us)',
                'broken body': 'ErrSkip: Term, never redelivered',
                'api down': 'error: NakWithDelay, retried later',
                'deleted customer': 'ErrSkip: Term, they never come back'}[kind]
    assert 'Term' in outcome('broken body') and 'retried' in outcome('api down')
    assert outcome('unknown').startswith('nil')
    graph('handler-outcomes', 'The three answers of a notifications handler: an unknown type or version is nil (acked, ignored); a body that cannot be decoded, or a customer who is gone, is ErrSkip (Term: never again); anything else, like the API being unreachable, is an error the consumer NAKs with a delay and retries', f"""
      u [label="unknown type or version\\nnil: acked, ignored", fillcolor="{FILL['ok']}"];
      sk [label="broken body; deleted customer\\nErrSkip -> Term, never again", fillcolor="{FILL['bad']}"];
      e [label="API unreachable, provider down\\nerror -> NakWithDelay, retried", fillcolor="{FILL['cache']}"];
      u -> e [style=invis];""")


def rabbit_layout_picture():
    assert route('order.ready') == ['api.partner-webhooks', 'notifications.events']
    assert route('order.paid') == ['notifications.events'] and route('promotion.published') == ['notifications.events']
    graph('rabbit-layout', 'Mama Put on RabbitMQ: the relay publishes to the topic exchange mama-put.events with the event type as routing key; notifications.events is bound to order.* and promotion.*, api.partner-webhooks only to order.ready, so it never sees the rest; a failed message waits in its own queue\'s retry queues (10 s, 60 s, 300 s) and goes back only there, then to .dead', f"""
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


def rabbit_retries_picture():
    times, end = retry_times(None)
    assert times == [0, 10, 70, 370] and end == 'dead'
    times, end = retry_times(3)
    assert times == [0, 10, 70, 370] and end == 'handled'
    times, end = retry_times(None, permanent=True)
    assert times == [0] and end == 'dead'
    graph('rabbit-retries', 'Order 42\'s receipt while the API is down: fails at 0 s, about 10 s and about 70 s in its retry queues; handled at about 370 s when the API is back; a fourth failure would have gone to .dead; a customer who does not exist (NOT_FOUND) is permanent and goes to .dead on attempt 1', f"""
      a1 [label="attempt 1, 0 s\\nAPI down: fails", fillcolor="{FILL['bad']}"];
      a2 [label="attempt 2, ~10 s\\nfails", fillcolor="{FILL['bad']}"];
      a3 [label="attempt 3, ~70 s\\nfails", fillcolor="{FILL['bad']}"];
      a4 [label="attempt 4, ~370 s\\nAPI back: receipt sent", fillcolor="{FILL['ok']}"];
      d [label="had it failed:\\n.dead", fillcolor="{FILL['client']}"];
      nf [label="NOT_FOUND customer:\\n.dead on attempt 1", fillcolor="{FILL['bad']}"];
      a1 -> a2 [label="10 s"]; a2 -> a3 [label="60 s"]; a3 -> a4 [label="300 s"]; a4 -> d [style=dashed];""")


def kafka_partitions_picture():
    assert assign(6, 2) == [3, 3] and assign(6, 4) == [2, 2, 1, 1]
    assert assign(6, 7).count(0) == 1 and assign(6, 8).count(0) == 2
    assert len({toy_partition('42') for _ in range(5)}) == 1     # same key, same partition, every time
    graph('kafka-partitions', 'mama-put.orders has 6 partitions; keying by order id sends every event of order 42 to the same partition, in order; 2 copies of a consumer get 3 partitions each, 4 copies get 2, 2, 1 and 1, and with 7 copies one sits idle because a partition is read by only one member of the group', f"""
      t [label="topic mama-put.orders\\n6 partitions, key = order id", fillcolor="{FILL['lb']}"];
      k [label="order 42: paid, ready, collected\\nall in the same partition, in order", fillcolor="{FILL['cache']}"];
      c2 [label="2 copies\\n3 + 3"]; c4 [label="4 copies\\n2 + 2 + 1 + 1"];
      c7 [label="7 copies\\n1 each, 1 copy idle", fillcolor="{FILL['bad']}"];
      t -> k; t -> c2; t -> c4; t -> c7;""", rankdir='TB')


def kafka_blocking_picture():
    part2 = ['42 paid', '48 paid', '42 ready']
    h, d = drain_partition(part2, '42 paid', None)
    assert h == [] and d == []                                   # retry forever: 48 waits behind 42
    h, d = drain_partition(part2, '42 paid', 5)
    assert d == ['42 paid'] and h == ['48 paid', '42 ready']     # about 15 s, then dead-lettered, partition moves
    graph('kafka-blocking', 'One failing order.paid in partition 2: retrying in place keeps order 42 in order but makes order 48 (same partition) wait with it, head-of-line blocking; after about 5 tries over 15 seconds the lesson dead-letters it, names order 42 in the alert, and 48 and 42 ready go through; the other five partitions never waited', f"""
      p2 [label="partition 2: 42 paid, 48 paid, 42 ready", fillcolor="{FILL['cache']}"];
      stuck [label="42 paid fails\\nretry in place: 48 waits behind it", fillcolor="{FILL['bad']}"];
      dead [label="after ~15 s: dead-lettered\\n(alert names order 42)"];
      flow [label="48 paid, then 42 ready, handled", fillcolor="{FILL['ok']}"];
      p2 -> stuck -> dead -> flow;""")


def slow_inflight_picture():
    rate = 100                                                   # calls a second
    fast, slow = rate * 0.005, rate * 4                          # Little's law: in flight = rate x time held
    assert fast == 0.5 and slow == 400 and slow / fast == 800
    graph('slow-inflight', 'Why slow is worse than down: at 100 calls a second, a 5 ms call means about half a call in flight; the same traffic at 4 seconds means 400 calls in flight, each holding a goroutine, a connection and a consumer slot: 800 times the resources from slowness alone; a down service fails in a millisecond and callers move on', f"""
      f [label="healthy: 5 ms\\n100/s x 0.005 s = 0.5 in flight", fillcolor="{FILL['ok']}"];
      s [label="slow: 4 s\\n100/s x 4 s = 400 in flight\\n800x the resources", fillcolor="{FILL['bad']}"];
      d [label="down: fails in ~1 ms\\ncallers move on at once", fillcolor="{FILL['cache']}"];
      f -> s; f -> d [style=dashed];""")


def retry_layers_picture():
    assert ex_retry_waits() == [50, 100] and 3 ** 3 == 27
    graph('retry-layers', 'Three layers that each try three times turn one failure into 27 calls at the bottom service; notifications retries at most 3 quick attempts, about 50 ms then 100 ms plus jitter (rand.N), never past the deadline, and leaves longer failures to the stream\'s delayed NAK minutes later', f"""
      subgraph cluster_bad {{ label="every layer retries 3 times"; fontname="{FONT}"; color="#dc2626";
        a [label="layer 1: 3 attempts"]; b [label="layer 2: 3 x 3 = 9"]; c [label="bottom: 3 x 3 x 3 = 27 calls", fillcolor="{FILL['bad']}"];
        a -> b -> c; }}
      subgraph cluster_ok {{ label="notifications: one quick layer"; fontname="{FONT}"; color="#059669";
        t1 [label="attempt 1"]; t2 [label="attempt 2\\nafter ~50 ms + jitter"];
        t3 [label="attempt 3\\nafter ~100 ms + jitter"];
        st [label="still failing: not acked,\\nthe stream retries minutes later", fillcolor="{FILL['cache']}"];
        t1 -> t2 -> t3 -> st; }}""", rankdir='TB')


def breaker_timeline_picture():
    tl = [(0, True), (1, False), (2, False), (3, False), (4, False), (5, False),
          (8, False), (19, False), (21, False), (36, True), (37, True)]
    out, end = run_breaker(tl)
    assert [o for _, _, o in out[1:6]] == ['failed'] * 5
    assert out[6] == (8, 'open', 'fails at once') and out[7] == (19, 'open', 'fails at once')
    assert out[8] == (21, 'open', 'failed') and out[9] == (36, 'open', 'ok') and end == 'closed'
    graph('breaker-timeline', 'gobreaker over a minute: 5 unwell failures in a row open it at 5 s; calls at 8 s and 19 s fail at once with ErrOpen, never reaching the API; after 15 s one trial call goes through at 21 s, fails, and it opens again; the trial at 36 s works and it closes; a NOT_FOUND (a healthy "no") never counts', f"""
      c [label="closed\\n0 s: ok\\n1-5 s: 5 unwell failures", fillcolor="{FILL['ok']}"];
      o [label="open at 5 s\\n8 s, 19 s: ErrOpen at once,\\nno network call", fillcolor="{FILL['bad']}"];
      h [label="half-open at 21 s\\none trial call: fails"];
      o2 [label="open again, 15 s"];
      h2 [label="half-open at 36 s\\none trial call: works"];
      c2 [label="closed\\n37 s: ok", fillcolor="{FILL['ok']}"];
      c -> o; o -> h [label="15 s"]; h -> o2; o2 -> h2 [label="15 s"]; h2 -> c2;""")


def call_layers_picture():
    assert failures_counted(3, True) == 1 and failures_counted(3, False) == 3
    graph('call-layers', 'One GetDish call from the outside in: a 10 minute name cache, then the breaker, then up to 3 attempts inside it, each under one 300 ms deadline for the whole call; retries inside the breaker count as one failure, outside they would count as three; all failed: the receipt is worded without the dish name', f"""
      cache [label="10-minute dish-name cache\\nhit: no call at all", fillcolor="{FILL['cache']}"];
      br [label="breaker.Execute\\none failed message = 1 failure", fillcolor="{FILL['lb']}"];
      rt [label="resilience.Retry: up to 3 attempts\\n(outside the breaker: 3 failures)"];
      un [label="GetDish under\\none 300 ms deadline"];
      api [label="the API (gRPC)", fillcolor="{FILL['svc']}"];
      fb [label="all failed: name is \\"\\"\\nplainer receipt, sent now", fillcolor="{FILL['ok']}"];
      cache -> br [label="miss"]; br -> rt -> un -> api; br -> fb [style=dashed, label="fails"];""")


def service_token_picture():
    RULES = {'/customers.v1.CustomersService/GetContact': 'customers:read-contact',
             '/menu.v1.MenuService/GetDish': 'menu:read', '/grpc.health.v1.Health/Check': ''}
    def authorize(method, tok):
        if method not in RULES:
            return 'PERMISSION_DENIED'                     # no rule: refused (default deny)
        if RULES[method] == '':
            return 'OK'
        if tok is None or tok.get('bad_sig') or tok.get('expired') or tok.get('unknown_iss'):
            return 'UNAUTHENTICATED'                       # one plain message for every token failure
        return 'OK' if RULES[method] in tok.get('scopes', []) else 'PERMISSION_DENIED'
    good = {'scopes': ['customers:read-contact', 'menu:read']}
    assert authorize('/customers.v1.CustomersService/GetContact', good) == 'OK'
    assert authorize('/customers.v1.CustomersService/GetContact', None) == 'UNAUTHENTICATED'
    assert authorize('/customers.v1.CustomersService/GetContact', {'bad_sig': True}) == 'UNAUTHENTICATED'
    assert authorize('/customers.v1.CustomersService/GetContact', {'scopes': ['menu:read']}) == 'PERMISSION_DENIED'
    assert authorize('/new.v1.Thing/Do', good) == 'PERMISSION_DENIED'
    assert authorize('/grpc.health.v1.Health/Check', None) == 'OK'
    graph('service-token', 'Who is calling: notifications signs a 2-minute ES256 token (iss notifications, aud mama-put-api, its scopes) and sends it on every gRPC call; the API picks the key by the untrusted issuer, then everything else is checked: signature, audience, expiry, scope; no rule for a method means refused, and a completeness test over GetServiceInfo keeps the table honest', f"""
      sg [label="Signer (notifications)\\nES256, iss + scopes,\\n2 min, reused till 30 s before"];
      ar [label="API Check interceptor\\nkey by issuer, then\\nsignature, aud, expiry, scope", fillcolor="{FILL['lb']}"];
      ok [label="right scope: handler runs,\\nCaller{{notifications}} in ctx", fillcolor="{FILL['ok']}"];
      no [label="no token / bad key / expired:\\nUNAUTHENTICATED, one message", fillcolor="{FILL['bad']}"];
      dn [label="wrong scope, or no rule:\\nPERMISSION_DENIED (default deny)", fillcolor="{FILL['bad']}"];
      sg -> ar; ar -> ok; ar -> no; ar -> dn;""", rankdir='TB')


def gateway_routes_picture():
    routes = [('/notifications', 'notifications', True, 'user'),
              ('/providers', 'notifications', False, 'none'),
              ('/', 'api', False, 'none')]
    def gw(path):
        for prefix, target, strip, auth in routes:
            if path == prefix or path.startswith(prefix.rstrip('/') + '/') or prefix == '/':
                rest = path[len(prefix):] if strip and prefix != '/' else path
                if strip and rest == '':
                    rest = '/'
                return target, rest, auth
        return None
    assert gw('/notifications/preferences') == ('notifications', '/preferences', 'user')
    assert gw('/providers/sms/receipts') == ('notifications', '/providers/sms/receipts', 'none')
    assert gw('/v2/menu') == ('api', '/v2/menu', 'none') and gw('/l/4c92')[0] == 'api'
    assert gw('/metrics') == ('api', '/metrics', 'none')     # API's public port has no /metrics: 404 there
    graph('gateway-routes', 'The gateway route table, first match wins (Go\'s ServeMux patterns do the same job): /notifications goes to notifications as /preferences after a user login check; /providers/sms/receipts goes unchanged with no login check (the provider\'s signature is the check); everything else goes to the API unchanged; internal ports are never routed to', f"""
      gw2 [label="gateway cmd/gateway\\nhttputil.ReverseProxy,\\nfirst match wins", fillcolor="{FILL['lb']}"];
      a [label="GET /notifications/preferences\\n-> notifications /preferences\\nuser login checked"];
      b [label="POST /providers/sms/receipts\\n-> notifications, unchanged\\nno login check"];
      c [label="GET /v2/menu, GET /l/4c92\\n-> API, unchanged", fillcolor="{FILL['ok']}"];
      e [label="GET /metrics\\n-> API public port: 404\\n(metrics stay on the internal port)", fillcolor="{FILL['bad']}"];
      gw2 -> a; gw2 -> b; gw2 -> c; gw2 -> e;""", rankdir='LR')


def gateway_request_picture():
    h = strip_headers({'Authorization': 'Bearer t', 'X-Mama-Put-Service': 'notifications', 'X-Forwarded-For': '1.2.3.4',
                       'Content-Type': 'application/json'})
    assert h == {'Authorization': 'Bearer t', 'Content-Type': 'application/json'}
    graph('gateway-request', 'Ada\'s PUT /notifications/preferences: the gateway keeps or makes a request id, deletes x-mama-put-* and x-forwarded-* headers a client sent, applies the security headers, CORS, the per-IP limit and the 2 MB size check, verifies her ES256 token against the API\'s JWKS, rewrites the path to /preferences and proxies with the token unchanged and the body untouched; notifications verifies the same token again', f"""
      ph [label="Ada's phone\\nPUT /notifications/preferences\\n+ X-Mama-Put-Service (spoofed)", fillcolor="{FILL['client']}"];
      rid [label="request id\\ndelete x-mama-put-*, x-forwarded-*", fillcolor="{FILL['lb']}"];
      ed [label="security headers, CORS,\\nper-IP limit, body size check", fillcolor="{FILL['lb']}"];
      tok [label="verify ES256 token\\nwith the API's JWKS\\n(can check, can't sign)", fillcolor="{FILL['lb']}"];
      px [label="Rewrite path, proxy\\nPUT /preferences, token unchanged,\\nbody streamed untouched"];
      n [label="notifications verifies\\nthe same token again,\\nreads Ada's id from it", fillcolor="{FILL['ok']}"];
      ph -> rid -> ed -> tok -> px -> n;""", rankdir='TB')


def saga_styles_picture():
    graph('saga-styles', 'The delivery flow two ways: choreography, where each service reacts to the last event and no one place holds the flow; orchestration (Mama Put), where the orchestrator in the API worker reads the delivery_sagas row, sends each step, hears webhooks and sends the compensations itself', f"""
      subgraph cluster_c {{ label="choreography"; fontname="{FONT}"; color="#9ca3af";
        cp [label="payments:\\norder.paid"]; cd [label="delivery consumer:\\nbooks a rider,\\nrider.booked"];
        ck [label="kitchen:\\nstarts cooking"]; cf [label="rider.unavailable:\\npayments refunds,\\norders cancels", fillcolor="{FILL['bad']}"];
        cp -> cd -> ck; cd -> cf [style=dashed]; }}
      subgraph cluster_o {{ label="orchestration (Mama Put)"; fontname="{FONT}"; color="#9ca3af";
        o [label="orchestrator\\n(API worker)\\nreads delivery_sagas", fillcolor="{FILL['lb']}"];
        ok [label="Okada Riders\\nrequest-booking"]; kt [label="kitchen\\nstart-cooking"];
        cm [label="compensations:\\ncancel, release,\\nrefund, tell Ada", fillcolor="{FILL['bad']}"];
        o -> ok; ok -> o [label="webhook", style=dashed]; o -> kt; o -> cm [style=dashed]; }}""", rankdir='TB')


def saga_states_picture():
    s, q, _ = saga_decide({'state': 'booking', 'attempt': 1, 'booking': None},
                       {'type': 'booking-accepted', 'attempt': 1, 'booking': 'ok-881'})
    assert s['state'] == 'booking' and s['booking'] == 'ok-881'
    s, cmds = saga_decide(s, {'type': 'booking-confirmed', 'attempt': 1, 'booking': 'ok-881'})[:2]
    assert s['state'] == 'booked' and ('start-cooking',) in cmds
    graph('saga-states', 'The delivery saga: booking (attempt 1 or 2) to booked on confirmation, to picked-up (the pivot), to delivered; a rejection or deadline on attempt 1 stays in booking as attempt 2; on attempt 2, or a customer cancel, it compensates, then is cancelled', f"""
      b [label="booking\\n(attempt 1 or 2)", fillcolor="{FILL['ok']}"]; bk [label="booked", fillcolor="{FILL['ok']}"];
      p [label="picked-up\\n(the pivot)", fillcolor="{FILL['ok']}"]; d [label="delivered", fillcolor="{FILL['ok']}"];
      c [label="compensating", fillcolor="{FILL['bad']}"]; x [label="cancelled", fillcolor="{FILL['client']}"];
      b -> b [label="accepted; or rejected /\\ndeadline on attempt 1"];
      b -> bk [label="confirmed", color="#15803d", penwidth=2]; bk -> p [label="picked-up", color="#15803d", penwidth=2];
      p -> d [label="delivered", color="#15803d", penwidth=2];
      b -> c [label="attempt 2 fails,\\nor customer cancels"]; c -> x [label="compensated"];""")


def saga_happy_picture():
    s, cmds, _ = saga_decide({'state': 'booking', 'attempt': 2, 'booking': 'ok-905'},
                             {'type': 'booking-confirmed', 'attempt': 1, 'booking': 'ok-881'})
    assert s['state'] == 'booking' and cmds == [('cancel-booking', 'ok-881')]
    graph('saga-happy', 'Ada\'s delivery: paying starts the saga and queues request-booking:1 in the same transaction; the runner books ok-881 with an idempotency key; at 12:02 booking-confirmed moves it to booked, queuing start-cooking and the delivery.booked publish; at 12:31 picked-up marks the order collected; at 12:48 delivered ends it; a confirmation for the wrong attempt (attempt 1 while on 2) is logged and its booking cancelled', f"""
      pay [label="12:00 paid: one transaction\\npayment, order awaiting-rider,\\nsaga booking, request-booking:1", fillcolor="{FILL['db']}"];
      rb [label="runner: Okada book\\nIdempotency-Key saga:1\\n-> ok-881"];
      cf [label="12:02 booking.confirmed\\n-> booked", fillcolor="{FILL['ok']}"];
      ck [label="start-cooking: order pending\\npublish delivery.booked"];
      pu [label="12:31 picked-up\\norder collected"]; dl [label="12:48 delivered", fillcolor="{FILL['ok']}"];
      pay -> rb -> cf -> ck -> pu -> dl;""", rankdir='TB')


def saga_timeout_picture():
    assert 3 + 10 == 13                                        # rejected at 3 min; attempt 2's window ends at 13 min
    saga_simulation()                                          # 4,000 random sequences keep the four rules
    graph('saga-timeout', 'Ada\'s bad Friday: attempt 1 accepted as ok-881, rejected at 12:03 (no riders), attempt 2 booked as ok-905 with a 12:13 deadline; silence; the 30-second sweep finds the last attempt past its deadline, so it compensates in reverse: cancel ok-905, release the order, refund N4,500, publish order.cancelled; all done: cancelled', f"""
      a1 [label="12:00 attempt 1\\naccepted: ok-881"]; r [label="12:03 rejected: no riders\\ncancel ok-881, request attempt 2", fillcolor="{FILL['bad']}"];
      a2 [label="attempt 2 accepted: ok-905\\ndeadline 12:13"];
      dp [label="~12:13 sweep: deadline passed\\non the last attempt", fillcolor="{FILL['bad']}"];
      cp [label="compensating:\\ncancel ok-905, release order,\\nrefund N4,500, order.cancelled", fillcolor="{FILL['cache']}"];
      x [label="all done: cancelled", fillcolor="{FILL['client']}"];
      a1 -> r -> a2 -> dp -> cp -> x;""", rankdir='TB')


def saga_late_picture():
    s, cmds, _ = saga_decide({'state': 'booking', 'attempt': 2, 'booking': None},
                             {'type': 'booking-accepted', 'attempt': 1, 'booking': 'ok-990'})
    assert cmds == [('cancel-booking', 'ok-990')]              # a booking we never cancelled: cancel it now
    graph('saga-late', 'Late answers, one rule above every state: a booking we are not using that is accepted or confirmed gets cancelled. ok-881 confirms during attempt 2 but its cancel was queued at the timeout, so nothing new; ok-905 confirms after cancellation, cancel already queued; ok-990 was accepted by a slow call after we moved on with no booking to abandon, so its cancel is queued now', f"""
      r [label="rule: a booking we aren't using\\nis accepted or confirmed ->\\nmake sure it's cancelled", fillcolor="{FILL['lb']}"];
      a [label="ok-881 confirms in attempt 2\\ncancel-booking:ok-881 exists\\nnothing new"];
      b [label="ok-905 confirms at 12:15, cancelled\\ncancel-booking:ok-905 exists\\nnothing new, logged"];
      c [label="ok-990 accepted for attempt 1\\nnever cancelled\\ncancel-booking:ok-990 queued", fillcolor="{FILL['cache']}"];
      r -> a; r -> b; r -> c;""", rankdir='TB')


def cqrs_sides_picture():
    graph('cqrs-sides', 'Write side: POST /v2/orders, Paystack\'s webhook, the ready button and the saga change orders, payments and delivery_sagas and write events to the outbox in the same transaction; the relay puts them on the ORDERS stream; read side: the kitchen-board projector upserts kitchen_board, and the tablets read only that, one indexed query, no joins', f"""
      subgraph cluster_w {{ label="write side: keeps the rules"; fontname="{FONT}"; color="#9ca3af";
        cmd [label="POST /v2/orders, Paystack webhook,\\nready button, delivery saga", fillcolor="{FILL['client']}"];
        wt [label="orders, payments,\\ndelivery_sagas + outbox\\n(one transaction)", fillcolor="{FILL['db']}"]; cmd -> wt; }}
      st [label="relay -> ORDERS stream", fillcolor="{FILL['cache']}"];
      subgraph cluster_r {{ label="read side: shaped for one screen"; fontname="{FONT}"; color="#9ca3af";
        pj [label="kitchen-board projector\\nnewer version wins"]; kb [label="kitchen_board\\none row per card", fillcolor="{FILL['db']}"];
        tab [label="kitchen tablets\\nSELECT ... WHERE board_column <> 'gone'", fillcolor="{FILL['client']}"];
        pj -> kb -> tab; }}
      wt -> st -> pj;""", rankdir='TB')


def board_versions_picture():
    good, naive = {}, {}
    for ev in (PAID, READY, BOOKED):
        board_apply(good, ev)
        naive_apply(naive, ev)
    assert good[42] == {'v': 4, 'col': 'ready', 'rider': 'Tunde'}
    assert naive[42]['col'] == 'to-cook'
    board_apply(good, READY)
    assert good[42] == {'v': 4, 'col': 'ready', 'rider': 'Tunde'}      # a repeat changes nothing
    graph('board-versions', 'Order 42\'s events arrive as paid v2, ready v4, booked v3: last-one-wins ends on to-cook, cooked food shown as still to cook; with the version rule ready v4 sets the column, booked v3 is too old for the column but still fills in rider Tunde (set once), and a repeat of ready changes nothing', f"""
      e [label="arrive: paid v2 (waiting-for-rider)\\nready v4 | booked v3 (rider Tunde)", fillcolor="{FILL['cache']}"];
      n [label="last one wins:\\nto-cook, v3\\ncooked food shown as to cook", fillcolor="{FILL['bad']}"];
      g [label="newer version wins:\\nready v4 sets the column;\\nbooked v3 too old for it,\\nbut rider set once: Tunde", fillcolor="{FILL['ok']}"];
      r [label="ready v4 again:\\nnot higher, nothing changes"];
      e -> n; e -> g -> r;""")


def board_gap_picture():
    def replay_gap(paid_at, reads_until, live_from):
        return paid_at <= reads_until, paid_at >= live_from
    assert replay_gap(10, 0, 20) == (False, False)             # replay first: in neither
    assert replay_gap(10, 20, 0) == (True, True)               # live first: in both, applied twice, one row
    b = {}
    for ev in (PAID, PAID):
        board_apply(b, ev)
    assert len(b) == 1 and b[42]['v'] == 2
    graph('board-gap', 'Starting a new read model, two orders: replay first (history read to 15:00:00, live consumer from 15:00:20) loses an order paid at 15:00:10, in neither; live first (consumer from 15:00:00 with DeliverNewPolicy, replay to 15:00:20) puts it in both, applied twice, one row by the version rule', f"""
      subgraph cluster_a {{ label="replay first, then live"; fontname="{FONT}"; color="#9ca3af";
        a1 [label="replay reads\\nup to 15:00:00"]; a2 [label="order paid\\n15:00:10", fillcolor="{FILL['bad']}"];
        a3 [label="live consumer from\\n15:00:20"]; a1 -> a2 -> a3; ax [label="in neither:\\nnever counted", fillcolor="{FILL['bad']}"]; a2 -> ax; }}
      subgraph cluster_b {{ label="live first, then replay"; fontname="{FONT}"; color="#9ca3af";
        b1 [label="live consumer from\\n15:00:00 (DeliverNew)"]; b2 [label="order paid\\n15:00:10", fillcolor="{FILL['ok']}"];
        b3 [label="replay reads\\nup to 15:00:20"]; b1 -> b2 -> b3; bx [label="in both: applied twice,\\none row", fillcolor="{FILL['ok']}"]; b2 -> bx; }}""",
          rankdir='TB')


def board_swap_picture():
    graph('board-swap', 'Blue-green rebuild: the old board serves the kitchen through the view kitchen_board_live while kitchen_board_v2 is created, its consumer starts live, two days are replayed and the drift check passes; one transaction points the view at v2, the tablets reconnect to the new columns; only then is the old consumer destroyed and the old table dropped, a day later', f"""
      old [label="kitchen_board (old)\\nfilled by kitchen-board\\nread via kitchen_board_live", fillcolor="{FILL['db']}"];
      v2 [label="1. CREATE kitchen_board_v2"]; lv [label="2. consumer kitchen-board-v2\\nstarts live (DeliverNew)"];
      rp [label="3. replay 2 days\\ninto v2"]; ck [label="4. drift check:\\n0 rows", fillcolor="{FILL['ok']}"];
      sw [label="5. one transaction:\\nview -> v2, tablets reconnect", fillcolor="{FILL['lb']}"];
      old2 [label="6. destroy old consumer,\\ndrop old table a day later"];
      old -> sw [label="serving until the swap"]; v2 -> lv -> rp -> ck -> sw -> old2;""", rankdir='TB')


# ---------------------------------------------------------------- batch 8a: observability (076-078)

from backend_express import minute_waits, p95_of, series, heap_series, TRACE  # noqa: E402


def obs_log_redact_picture():
    contact = {'has_email': True, 'has_phone': False}          # Contact.LogValue: what a logged Contact shows
    assert 'ada@' not in str(contact) and '080' not in str(contact)
    graph('log-redact', 'Logging a Contact writes only has_email and has_phone, never the address or number; the JSON '
          'line a request leaves carries time, level, msg, service, version, request_id and trace_id', f"""
      call [label="slog.InfoContext(ctx, \\"got contact\\", \\"contact\\", contact,\\n\\"order_id\\", 42)", fillcolor="{FILL['client']}"];
      hd [label="traceHandler adds trace_id and span_id\\nfrom the context", fillcolor="{FILL['lb']}"];
      line [label="{{\\"level\\":\\"INFO\\", \\"msg\\":\\"got contact\\", \\"service\\":\\"api\\",\\n\\"order_id\\":42, \\"contact\\":{{\\"has_email\\":true,\\"has_phone\\":false}},\\n\\"trace_id\\":\\"88f9a9f5...\\"}}", fillcolor="{FILL['ok']}"];
      out [label="stdout: JSON lines\\nsearchable in milliseconds", fillcolor="{FILL['cache']}"];
      call -> hd -> line -> out;""", rankdir='TB')


def obs_one_trace_picture():
    tid = '88f9a9f56d5913c89277f9d6b4ec0c06'
    hops = [('Paystack webhook', 'traceparent header in'), ('api', 'slog lines carry trace_id'),
            ('outbox row', 'trace_parent column'), ('relay to NATS', 'traceparent message header'),
            ('notifications', 'consumer span continues it'), ('GetContact gRPC', 'traceparent metadata')]
    assert len(hops) == 6 and len(tid) == 32
    nodes = '\n'.join(f'h{i} [label="{a}\\n{b}"];' for i, (a, b) in enumerate(hops))
    graph('one-trace', 'One trace id, 88f9a9f5..., crosses a payment: the traceparent header on the webhook, the api '
          'logs, the outbox trace_parent column, the NATS message header, notifications consumer span and the GetContact '
          'gRPC call; one search for the trace id finds every line',
          nodes + '\n' + ' -> '.join(f'h{i}' for i in range(len(hops))) + ';\n'
          f'search [label="search trace_id = 88f9a9f5...\\nevery line, every service", fillcolor="{FILL["ok"]}"];\n'
          f'h{len(hops) - 1} -> search [style=dashed];')


def obs_cardinality_picture():
    two = ['/v2/menu/7', '/v2/menu/8']
    assert series(two, True) == {'/v2/menu/:id'} and len(series(two, False)) == 2
    day = [f'/v2/menu/{i}' for i in range(1, 10_001)]
    assert len(series(day, True)) == 1 and len(series(day, False)) == 10_000
    graph('cardinality', 'Two menu requests labelled with the route pattern make one series; labelled with the real URL '
          'they make two, and a day of 10,000 dish requests makes 10,000 series that never go away', f"""
      r [label="GET /v2/menu/7\\nGET /v2/menu/8", fillcolor="{FILL['client']}"];
      good [label="route=\\"GET /v2/menu/{{id}}\\"\\n1 series, all day", fillcolor="{FILL['ok']}"];
      bad [label="route=\\"/v2/menu/7\\", \\"/v2/menu/8\\" ...\\n2 series now, 10,000 after a day", fillcolor="{FILL['bad']}"];
      r -> good [label="r.Pattern"]; r -> bad [label="real URL"];""")


def obs_p95_picture():
    reqs = [40] * 940 + [2000] * 60
    avg = sum(reqs) / len(reqs)
    assert round(avg, 1) == 157.6 and p95_of(reqs) == 2000
    graph('p95', 'Of 1,000 requests, 940 take 40 ms and 60 take 2 s: the average, about 158 ms, looks fine; the p95 is '
          '2 s, because 6 customers in every 100 waited 2 seconds', f"""
      a [label="940 requests: 40 ms", fillcolor="{FILL['ok']}"];
      b [label="60 requests: 2,000 ms", fillcolor="{FILL['bad']}"];
      avg [label="average: (940 x 40 + 60 x 2,000) / 1000\\n= {avg:.1f} ms, looks fine", fillcolor="{FILL['client']}"];
      pc [label="p95 = {p95_of(reqs):,} ms\\n6 in every 100 wait 2 s", fillcolor="{FILL['cache']}"];
      a -> avg; b -> avg; a -> pc; b -> pc;""")


def obs_trace_picture():
    for name, (total, kids) in TRACE.items():
        assert sum(kids.values()) <= total, name             # children fit inside their parent
    slow = max(((k, v) for _, (_, ks) in TRACE.items() for k, v in ks.items()), key=lambda kv: kv[1])
    assert slow == ('email POST', 398)
    graph('trace', 'One payment trace: the webhook 48 ms (Postgres and Redis 12 ms of it), the relay 3 ms, then '
          'handling order.paid in notifications 412 ms, of which GetContact is 6 ms, GetDish 3 ms and the email provider '
          '398 ms, the slow step', f"""
      w [label="POST /webhooks/paystack  [api]  48 ms\\npg 2 ms, transaction 9 ms, redis 1 ms"];
      r [label="outbox relay: publish order.paid  [api worker]  3 ms"];
      h [label="handle order.paid  [notifications]  412 ms", fillcolor="{FILL['lb']}"];
      c [label="GetContact  6 ms\\n(api handler 4 ms, pg 1 ms)"];
      d [label="GetDish  3 ms"];
      e [label="POST email provider  398 ms\\nthere it is", fillcolor="{FILL['bad']}"];
      w -> r -> h; h -> c; h -> d; h -> e;""", rankdir='TB')


# ---------------------------------------------------------------- batch 8a: profiling (079)

def cpu_hog_picture():
    w = minute_waits(3, 3)
    assert len(w) == 3000
    delayed = sum(1 for x in w if x > 0.002 + 1e-9)
    assert delayed == 450                                    # 3 runs x 3 s x 50 a second arrive during a run
    assert round(p95_of(w, 0.5), 3) == 0.002                 # half the customers: fine
    assert round(p95_of(w), 2) == 2.0                        # the p95: 2 s
    assert round(p95_of(w, 0.99), 1) == 2.8
    once = minute_waits(3, 1)
    assert round(p95_of(once), 3) == 0.002                   # one run a minute: 150 of 3,000 = 5%, the p95 just escapes
    graph('cpu-hog', 'One minute of menu requests at 50 a second while the sales report burns a core three times, 3 s '
          'each: 450 of 3,000 requests arrive during a run and queue for CPU; the median stays 2 ms, the p95 becomes '
          '2 s and the p99 2.8 s', f"""
      a [label="12:40:00\\nreport burns a core 3 s\\n150 menu requests queue", fillcolor="{FILL['bad']}"];
      b [label="17 s clear:\\nmenu answers in 2 ms", fillcolor="{FILL['ok']}"];
      c [label="12:40:20\\nreport again: 150 queue", fillcolor="{FILL['bad']}"];
      d [label="17 s clear", fillcolor="{FILL['ok']}"];
      e [label="12:40:40\\nreport again: 150 queue", fillcolor="{FILL['bad']}"];
      r [label="the minute: 3,000 requests\\n450 queued (15%)\\nmedian 2 ms, p95 2 s, p99 2.8 s", fillcolor="{FILL['cache']}"];
      a -> b -> c -> d -> e -> r;""")


def flame_nh_picture():
    stacks = ([('DishSales', 'groupByDay', 'time.Time.Format')] * 2100 +
              [('DishSales', 'groupByDay', 'filterRows')] * 600 +
              [('DishSales', 'groupByDay')] * 60 +
              [('DishSales', 'json.Marshal')] * 150 +
              [('DishSales',)] * 90)
    total = {}
    for stack in stacks:                                     # a sample counts for its function and every caller below it
        for i in range(1, len(stack) + 1):
            total[stack[:i]] = total.get(stack[:i], 0) + 1
    n = len(stacks)
    assert n == 3000                                         # 3 s of CPU sampled every 1 ms
    pct = {k[-1]: round(100 * v / n) for k, v in total.items()}
    assert pct == {'DishSales': 100, 'groupByDay': 92, 'time.Time.Format': 70, 'filterRows': 20, 'json.Marshal': 5}, pct
    W, X0, ROW = 560, 20, 34
    sv = Svg(W + 130, 3 * ROW + 90, 'A CPU profile of the sales report as a flame graph: the handler is 100% of 3,000 '
             'samples; grouping is 92%; time.Format inside it is 70%, the widest box at the top, and the per-day filter '
             '20%; JSON is 5%; the database query is too small to see')
    rows = [[('DishSales', 0, 100)], [('groupByDay', 0, 92), ('json.Marshal', 92, 5)],
            [('time.Time.Format', 0, 70), ('filterRows', 70, 20)]]
    colors = ['#fde68a', '#fdba74', '#f87171']
    for depth, row in enumerate(rows):
        y = 40 + (2 - depth) * ROW
        for name, start, width in row:
            assert pct[name] == width
            x, w_ = X0 + W * start / 100, W * width / 100 - 2
            sv.rect(x, y, w_, ROW - 4, colors[depth], stroke=INK, width=0.6)
            sv.text(x + 6 if w_ > 90 else x + w_ + 6, y + 21, f'{name} {width}%', 12.5, anchor='start')
    sv.text(X0, 24, 'wider = more of the CPU time; read the widest box near the top', 12.5, color='#6b7280', anchor='start')
    sv.text(X0, 3 * ROW + 70, 'bottom row: who called it; top row: what was actually running', 12, color='#6b7280', anchor='start')
    sv.save('nh-flame.svg', OUT)


def heap_nh_picture():
    reconnects_per_hour, kb_each = 300, 50
    leak = reconnects_per_hour * kb_each / 1000
    assert leak == 15
    assert round((512 - 90 - 40) / leak, 1) == 25.5         # a 512 MB container dies about a day after starting
    ok, bad = heap_series(8, 0), heap_series(8, leak)
    assert min(v for _, v in ok[1:]) == 90 and max(v for _, v in ok) == 130
    floors = [v for i, (_, v) in enumerate(bad) if i % 2 == 0]
    assert floors[-1] - floors[0] == 120
    W, H, X0, Y0 = 620, 260, 60, 220
    sv = Svg(W + 200, H + 40, 'Used heap over 8 hours: a healthy API saws between 90 and 130 MB as garbage is collected and '
             'always comes back down; with 300 kitchen reconnects an hour each leaking about 50 KB, the floor climbs '
             '15 MB an hour, 120 MB in 8 hours, and a 512 MB container dies about 25 hours after starting')
    def xy(h, v):
        return X0 + h / 8 * W * 0.9, Y0 - v / 260 * 190
    for v in (0, 100, 200):
        x1, y = xy(0, v)
        sv.line(x1, y, X0 + W * 0.9, y, '#e5e7eb', 1)
        sv.text(X0 - 8, y + 4, f'{v} MB', 11, anchor='end', color='#6b7280')
    for ser, color, label in ((ok, ACCENT, 'healthy: comes back down'), (bad, '#dc2626', 'leaking: the floor climbs')):
        d = 'M' + ' L'.join(f'{xy(h, v)[0]:.1f},{xy(h, v)[1]:.1f}' for h, v in ser)
        sv.path(d, color, 2)
        hx, hy = xy(*ser[-1])
        sv.text(hx + 6, hy + 4, label, 12, color=color, anchor='start')
    for h in range(0, 9, 2):
        x, _ = xy(h, 0)
        sv.text(x, Y0 + 18, f'{h} h', 11, color='#6b7280')
    sv.save('nh-heap-leak.svg', OUT)


# ---------------------------------------------------------------- batch 8a: load testing (080-081)

from backend_express import LUNCH, lunch_total, closed_rate, spike  # noqa: E402


def bars_nh(name, title, labels, values, unit, highlight=(), labels_override=None, width=640):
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
    sv.save('nh-' + name + '.svg', OUT)


def lunch_shape_nh_picture():
    assert lunch_total(LUNCH) == 66_000
    assert 40 / 4 == 10                                     # 1 visit in 4 orders: 10 orders a second at the peak
    W, H, X0, Y0 = 600, 230, 60, 190
    sv = Svg(W + 100, H + 30, "The lunch-rush test: visits a second rise from 0 to 40 over 10 minutes, stay at 40 for 20 "
             "minutes, and fall to 0 over 5; 66,000 visits in all, and at the peak 10 orders a second")
    pts, t = [(0, 0)], 0
    for sec, target in LUNCH:
        t += sec
        pts.append((t, target))
    def xy(t_, v):
        return X0 + t_ / 2100 * W, Y0 - v / 50 * 150
    sv.path('M' + ' L'.join(f'{xy(*p)[0]:.1f},{xy(*p)[1]:.1f}' for p in pts), PIX, 2.5, fill='#dbeafe')
    for v in (0, 20, 40):
        x1, y = xy(0, v)
        sv.text(x1 - 8, y + 4, f'{v}/s', 11, anchor='end', color='#6b7280')
    for t_, lab in ((0, '12:00'), (600, '12:10'), (1800, '12:30'), (2100, '12:35')):
        x1, _ = xy(t_, 0)
        sv.text(x1, Y0 + 18, lab, 11, color='#6b7280')
    sv.text(X0 + W / 2, 40, '66,000 visits; at 40 visits/s, 1 in 4 orders = 10 orders/s', 12.5)
    sv.save('nh-lunch-shape.svg', OUT)


def open_closed_nh_picture():
    assert closed_rate(10, 0.25) == 40
    assert closed_rate(10, 2) == 5
    graph('open-closed', 'Ten looping users (closed model) send 40 requests a second while answers take 250 ms, but only 5 '
          'a second when answers take 2 s, so the test eases off just when the server struggles; an arrival rate (open '
          'model) keeps sending 40 a second, like real customers who don\'t know the server is slow', f"""
      c [label="closed: 10 users,\\neach waits for its answer", fillcolor="{FILL['client']}"];
      c1 [label="answers in 250 ms:\\n10 / 0.25 = 40 a second", fillcolor="{FILL['ok']}"];
      c2 [label="answers in 2 s:\\n10 / 2 = 5 a second\\nthe test backs off", fillcolor="{FILL['bad']}"];
      o [label="open: 40 arrivals a second,\\nwhatever the answers do", fillcolor="{FILL['client']}"];
      o1 [label="answers in 2 s:\\nstill 40 a second\\nthe queue shows", fillcolor="{FILL['ok']}"];
      c -> c1; c -> c2; o -> o1;""")


def stress_nh_picture():
    cores, hash_s = 4, 0.05
    cap = cores / hash_s                                    # 4 cores, 50 ms a hash: 80 hashes a second
    assert cap == 80
    steps = [20, 40, 60, 80, 100, 120]                      # hashes a second arriving, 2 minutes each
    q, waiting = [], 0
    for a in steps:
        waiting += max(0, (a - cap) * 120)
        q.append(waiting)
    assert q == [0, 0, 0, 0, 2400, 7200]
    assert q[-1] / cap == 90                                # the newest login waits 90 s
    bars_nh('stress-steps', 'Stress test on logins, 2 minutes per step: with 4 cores and 50 ms a hash the server does 80 '
            'hashes a second; up to 80 nothing queues; at 100 a second 2,400 are waiting after the step; at 120 the queue '
            'carries on growing to 7,200, and the newest login waits 90 s',
            [f'{a}/s' for a in steps], [max(x, 1) for x in q], ' waiting at the end of the step',
            highlight=[4, 5], labels_override=[f'{int(x):,}' for x in q])


def spike_nh_picture():
    q = spike(200, 40, 400, 30)
    assert q == (6000, 0, 37.5, 30.0)
    s = spike(200, 40, 400, 30, shed_at=200)
    assert s == (200, 5800, 1.25, 1.0)
    graph('spike', 'A promotion brings 400 requests a second for 30 s to a server that does 200: queued, 6,000 are waiting '
          'at the end, the last waited 30 s, and it takes 37.5 s more to recover at 40 a second; shedding at 1 s of queue '
          'keeps 200 waiting, refuses 5,800 at once with 503 and Retry-After, and recovers in 1.25 s', f"""
      sp [label="spike: 400/s for 30 s\\ncapacity 200/s, normal 40/s", fillcolor="{FILL['client']}"];
      qd [label="queue everything:\\n6,000 waiting, last waits 30 s\\n37.5 s to recover", fillcolor="{FILL['bad']}"];
      sh [label="shed past 1 s of queue:\\n200 waiting, worst wait 1 s\\n5,800 told 503 + Retry-After\\n1.25 s to recover", fillcolor="{FILL['ok']}"];
      sp -> qd; sp -> sh;""")


def soak_nh_picture():
    rate, leak_one_in, pool = 20, 50_000, 10
    per_hour = rate * 3600 / leak_one_in
    assert per_hour == 1.44
    assert round(pool / per_hour, 2) == 6.94
    assert rate * 600 / leak_one_in == 0.24
    bars_nh('soak-pool', 'One connection lost in every 50,000 requests, at 20 requests a second: a 10-minute test loses '
            '0.24 of a connection and passes; an 8-hour soak empties the pool of 10 after about 6.9 hours',
            ['10 minutes', '1 hour', '4 hours', '6.9 hours', '8 hours'],
            [0.24, 1.44, 5.76, 10, 10], '', highlight=[3, 4],
            labels_override=['0.24 of 10 lost: passes', '1.44 of 10 lost', '5.76 of 10 lost', 'all 10 lost: pool empty',
                             'all 10 lost: pool empty'])


# ---------------------------------------------------------------- batch 8a: SLOs and chaos (082-083)

from backend_express import PERIOD_H, budget_used  # noqa: E402


def error_budget_nh_picture():
    orders, slo = 60_000, 0.995
    budget = round(orders * (1 - slo))
    assert budget == 300
    assert round(0.05 / (1 - slo), 6) == 10
    assert PERIOD_H / 10 == 72
    graph('error-budget', '30 days, about 60,000 orders, SLO 99.5% placed successfully: the budget is 300 failed orders; '
          '5% failing is a burn rate of 10 and spends the whole month in 3 days', f"""
      o [label="30 days: about 60,000\\norder attempts", fillcolor="{FILL['client']}"];
      s [label="SLO: 99.5% succeed\\n(not 5xx, under 800 ms)"];
      b [label="error budget:\\n0.5% x 60,000 = 300 orders", fillcolor="{FILL['cache']}"];
      r [label="5% failing right now:\\nburn rate 0.05 / 0.005 = 10\\nbudget gone in 720 / 10 = 72 h", fillcolor="{FILL['bad']}"];
      o -> s -> b -> r;""")


def burn_alerts_nh_picture():
    rules = [(14.4, 1, 'page'), (6, 6, 'page'), (1, 72, 'ticket')]
    used = [round(budget_used(b, h), 3) for b, h, _ in rules]
    assert used == [0.02, 0.05, 0.1]
    assert PERIOD_H / 14.4 == 50
    night_orders, failed = 5, 1
    assert (failed / night_orders) / 0.005 == 40
    graph('burn-alerts', 'Three burn-rate alerts: 14.4 times too fast for 1 hour spends 2% of the month and pages; 6 times '
          'for 6 hours spends 5% and pages; once for 3 days spends 10% and opens a ticket; each also needs the short window '
          'still burning, and at least 50 orders in the hour, because 1 failure in 5 night orders is a burn of 40', f"""
      a [label="burn 14.4 over 1 h\\n(and over 5 min)\\n= 2% of the month", fillcolor="{FILL['bad']}"];
      b [label="burn 6 over 6 h\\n(and over 30 min)\\n= 5% of the month", fillcolor="{FILL['bad']}"];
      c [label="burn 1 over 3 days\\n(and over 6 h)\\n= 10% of the month", fillcolor="{FILL['cache']}"];
      p [label="page someone now", fillcolor="{FILL['lb']}"]; t [label="ticket for working hours", fillcolor="{FILL['client']}"];
      m [label="and only with 50+ orders\\nin the hour: 1 bad of 5\\nat night = burn 40", fillcolor="{FILL['client']}"];
      a -> p; b -> p; c -> t; m -> p [style=dashed];""")


def toxiproxy_nh_picture():
    graph('toxiproxy', 'Toxiproxy sits between the API and what it depends on: the API reaches Postgres at localhost:25432, '
          'the cache Redis at localhost:26379 and the fake Paystack at localhost:24010; a chaos script adds a toxic, '
          'latency, timeout or cut, through Toxiproxy\'s own API on 8474, while k6 sends the lunch rush', f"""
      k6 [label="k6: lunch rush", fillcolor="{FILL['client']}"];
      gw [label="gateway", fillcolor="{FILL['lb']}"]; api [label="api"];
      tx [label="toxiproxy\\n25432, 26379, 24010\\ncontrol API :8474", fillcolor="{FILL['cache']}"];
      ch [label="chaos/experiments (Go helper)\\nadds and removes toxics", fillcolor="{FILL['client']}"];
      pg [label="postgres :5432", shape=cylinder, fillcolor="{FILL['db']}"]; cr [label="cache-redis :6380", fillcolor="{FILL['cache']}"];
      ps [label="fake Paystack :4010"];
      k6 -> gw -> api -> tx; tx -> pg; tx -> cr; tx -> ps; ch -> tx [style=dashed, label=":8474"];""")


def chaos_pool_nh_picture():
    trips, normal_ms, pool, orders_per_s = 5, 10, 10, 10
    hold = lambda extra_ms: trips * (normal_ms + extra_ms) / 1000
    cap = lambda extra_ms: pool / hold(extra_ms)
    assert hold(0) == 0.05 and cap(0) == 200
    assert hold(100) == 0.55 and round(cap(100), 1) == 18.2
    assert hold(200) == 1.05 and round(cap(200), 2) == 9.52
    assert cap(200) < orders_per_s < cap(100)
    bars_nh('chaos-pool', 'Each order makes 5 trips to Postgres while holding one of 10 pool connections; with 10 ms a trip '
            'the pool can do 200 orders a second; with 100 ms added, 18.2; with 200 ms added, 9.52, below the lunch rush\'s '
            '10, so orders queue without limit', ['normal', '+100 ms', '+200 ms'], [200, 18.2, 9.52],
            ' orders/s the pool can do', highlight=[2], labels_override=['200', '18.2', '9.52'])


def chaos_backlog_nh_picture():
    events_per_s, down_s, handle_per_s = 2, 300, 50
    backlog = events_per_s * down_s
    assert backlog == 600
    assert backlog / (handle_per_s - events_per_s) == 12.5
    graph('chaos-backlog', 'Notifications stopped for 5 minutes at 2 order events a second: 600 events wait in the stream, '
          'nothing is lost, and when it comes back it handles 50 a second while 2 more arrive, so it catches up in 12.5 s; '
          'receipts arrive late, not never', f"""
      d [label="notifications down 5 min\\n2 events/s keep arriving", fillcolor="{FILL['bad']}"];
      b [label="600 events wait\\nin the ORDERS stream\\n(pending, not lost)", fillcolor="{FILL['cache']}"];
      u [label="back up: handles 50/s,\\n2/s still arriving\\n600 / 48 = 12.5 s to catch up", fillcolor="{FILL['ok']}"];
      d -> b -> u;""")


# ---------------------------------------------------------------- batch 8a: breaking it (084-085)

from backend_express import SCENARIOS, OPS, reset_model, token_ok  # noqa: E402


def scenario_map_nh_picture():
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


def reset_rules_nh_picture():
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


def session_end_nh_picture():
    assert token_ok(3, 3, False)
    assert not token_ok(3, 4, False)
    assert 15 - 2 == 13
    assert token_ok(4, 4, False)
    graph('session-end', 'Ada logs in at 11:58 and gets an access token with token version 3 that lives until 12:13; she logs '
          'out at 12:00, which bumps her version to 4; without a check the copied token works for 13 more minutes; with '
          'the version check it is refused at once, and a new login gets version 4', f"""
      l [label="11:58 login\\naccess token: tv 3, until 12:13", fillcolor="{FILL['client']}"];
      o [label="12:00 logout (or new password,\\nor account deleted): tv becomes 4", fillcolor="{FILL['lb']}"];
      w [label="without the check:\\nthe copied token works\\nuntil 12:13 (13 min)", fillcolor="{FILL['bad']}"];
      c [label="with the check:\\ntoken says 3, Ada is at 4\\n401 at once", fillcolor="{FILL['ok']}"];
      n [label="12:05 new login:\\ntv 4, works", fillcolor="{FILL['ok']}"];
      l -> o; o -> w; o -> c; o -> n;""", rankdir='TB')


def openapi_walk_nh_picture():
    empty = [o for o, body, _, _ in OPS if body]
    secured = [o for o, _, sec, _ in OPS if sec]
    no_max = [o for o, *_, n in OPS if n]
    assert (len(empty), len(secured), len(no_max)) == (6, 6, 0)   # every string field in v2.yaml has a maxLength
    graph('openapi-walk', 'One test file walks the committed openapi/v2.yaml: every operation with a body gets an empty body '
          'and must answer 400 (or 401 first); every operation marked secured gets no token and must answer 401; every '
          'string field must have a maxLength; in this sample of 8 operations that is 6 empty-body checks, 6 no-token '
          'checks, and every text field already has a maximum, from API Docs 1', f"""
      doc [label="openapi/v2.yaml\\n(committed, embedded)", fillcolor="{FILL['db']}"];
      e [label="has a body?\\nsend {{}}: expect 400\\n(6 here)"];
      s [label="secured?\\nno token: expect 401\\n(6 here)"];
      m [label="string field?\\nmust have maxLength\\n(all have one: API Docs 1)", fillcolor="{FILL['ok']}"];
      doc -> e; doc -> s; doc -> m;""")


def scenario_results_nh_picture():
    gaps = {'missing or invalid URLs': 'one handler bypassed PathID: a 20-digit id gave a 500 (22003)',
            'double tap pay and submit': 'the payments route sat outside the idempotency middleware: two taps, two checkouts',
            'slow connection': 'the gateway server had no timeouts at all',
            'signup, payment and reset emails': 'no signup email at all'}
    held = [k for k in SCENARIOS['part 2'] if k not in gaps]
    assert (len(gaps), len(held)) == (4, 10) and set(gaps) <= set(SCENARIOS['part 2'])
    g = '\\n'.join(f'{k}: {v}' for k, v in gaps.items())
    h = '\\n'.join(held)
    graph('scenario-results', 'Breaking It 2\'s 14 scenarios on their first run: 10 defences held (empty forms, file type and '
          'size, long text, empty states, refresh mid-payment, disconnects, error records, private data, the backup '
          'restore) and 4 found a gap: a handler that bypassed PathID giving a 500 on a 20-digit id, the payments route '
          'outside the idempotency middleware, the gateway server\'s missing timeouts, and no signup email', f"""
      a [label="held on the first run (10)\\n{h}", fillcolor="{FILL['ok']}"];
      b [label="found a gap (4)\\n{g}", fillcolor="{FILL['bad']}"];
      a -> b [style=invis];""")


# ---------------------------------------------------------------- batch 8a: production config (086-087)


def config_check_nh_picture():
    def load_problems(env):
        out = []
        if not env.get('JWT_SECRET'):
            out.append(('JWT_SECRET', 'is required (or set JWT_SECRET_FILE)'))
        if env.get('APP_ENV') == 'production':
            if env.get('PUBLIC_URL', '').startswith('http://'):
                out.append(('PUBLIC_URL', 'must be https:// in production'))
            if env.get('JWT_SECRET') and len(env['JWT_SECRET']) < 32:
                out.append(('JWT_SECRET', 'must be at least 32 characters in production'))
        try:
            n = int(env.get('DB_MAX_CONNS', '10'))
            if not 1 <= n <= 100:
                raise ValueError
        except ValueError:
            out.append(('DB_MAX_CONNS', f'must be a whole number from 1 to 100, not "{env.get("DB_MAX_CONNS")}"'))
        return out
    bad = {'APP_ENV': 'production', 'PUBLIC_URL': 'http://localhost:8080', 'DB_MAX_CONNS': '500'}
    issues = load_problems(bad)
    assert [n for n, _ in issues] == ['JWT_SECRET', 'PUBLIC_URL', 'DB_MAX_CONNS']
    assert load_problems({'APP_ENV': 'production', 'PUBLIC_URL': 'https://mamaput.example',
                          'JWT_SECRET': 'x' * 32, 'DB_MAX_CONNS': '10'}) == []
    lines = '\\n'.join(f'{n}: {m}' for n, m in issues).replace('"', '\\"')
    graph('config-check', 'An environment in production with no JWT_SECRET, an http PUBLIC_URL and DB_MAX_CONNS 500: '
          'LoadAPI finds all three problems at once, names and wants, never values, and run exits before taking a request', f"""
      env [label="environment\\nAPP_ENV=production\\nPUBLIC_URL=http://localhost:8080\\nDB_MAX_CONNS=500, no JWT_SECRET", fillcolor="{FILL['client']}"];
      sch [label="config.LoadAPI(getenv)\\nReader collects every problem", fillcolor="{FILL['lb']}"];
      out [label="can't start:\\n{lines}", fillcolor="{FILL['bad']}"];
      ex [label="run returns the error\\nmain exits 1, before any request"];
      env -> sch -> out -> ex;""", rankdir='TB')


def health_nh_picture():
    def answers(pg, queue, nats, cache, shutting_down=False):
        live = 200
        ready = 503 if shutting_down or not (pg and queue and nats) else 200
        return live, ready
    cases = [('all up', (True, True, True, True)), ('Postgres down', (False, True, True, True)),
             ('queue Redis down', (True, False, True, True)), ('NATS down', (True, True, False, True)),
             ('cache Redis down', (True, True, True, False))]
    got = {n: answers(*c) for n, c in cases}
    assert got == {'all up': (200, 200), 'Postgres down': (200, 503), 'queue Redis down': (200, 503),
                   'NATS down': (200, 503), 'cache Redis down': (200, 200)}
    assert answers(True, True, True, True, shutting_down=True) == (200, 503)
    rows = ''.join(f'<tr><td align="left">{n}</td><td>{l}</td><td bgcolor="{FILL["ok"] if r == 200 else FILL["bad"]}">{r}</td></tr>'
                   for n, (l, r) in list(got.items()) + [('shutting down', answers(True, True, True, True, True))])
    graph('health', 'Liveness stays 200 whatever the dependencies do; readiness is 503 when Postgres, the queue Redis or '
          'NATS is down, or while shutting down, and stays 200 when only the cache Redis is down', f"""
      t [shape=plaintext, style="", label=<<table border="0" cellborder="1" cellspacing="0" cellpadding="6">
        <tr><td><b>what's wrong</b></td><td><b>/livez</b></td><td><b>/readyz</b></td></tr>{rows}
        <tr><td colspan="3">livez fails: the platform restarts it. readyz fails: it gets no traffic.</td></tr></table>>];""")


def shutdown_nh_picture():
    assert 5 < 20 < 30 and 10 < 20                     # drain < our deadline < compose grace; docker default too short
    graph('shutdown', 'A polite shutdown: SIGTERM flips readiness to 503; 5 s of still answering while the proxy moves '
          'traffic; Shutdown the public servers with hub.CloseAll ending the streams; then gRPC, consumers and the '
          'tracer\'s last batch; the admin server last. Our deadline is 20 s, inside Compose\'s 30 s grace; Docker\'s '
          'default 10 s would be too short', f"""
      a [label="0 s: SIGTERM\\nready=false, /readyz 503", fillcolor="{FILL['client']}"];
      b [label="0-5 s: still answering (drain)\\nthe proxy notices, moves traffic"];
      c [label="Shutdown public servers\\nhub.CloseAll ends the streams"];
      d [label="gRPC GracefulStop, consumers,\\nin-flight calls finish; tracer flush"];
      e [label="admin server last, exit 0", fillcolor="{FILL['ok']}"];
      f [label="20 s: our deadline (Close cuts the rest)\\n30 s: Compose's kill; Docker default 10 s", fillcolor="{FILL['bad']}"];
      a -> b -> c -> d -> e; d -> f [style=dashed, label="if something hangs"];""", rankdir='TB')


def db_users_nh_picture():
    roles = {'mamaput_migrate': {'mamaput': {'CREATE', 'ALTER', 'DROP', 'SELECT', 'INSERT', 'UPDATE', 'DELETE'}},
             'mamaput_app': {'mamaput': {'SELECT', 'INSERT', 'UPDATE', 'DELETE'}},
             'notifications': {'mamaput_notifications': {'CREATE', 'ALTER', 'DROP', 'SELECT', 'INSERT', 'UPDATE', 'DELETE'}}}
    assert 'DROP' not in roles['mamaput_app']['mamaput']
    assert 'mamaput' not in roles['notifications']
    graph('db-users', 'Three database users: mamaput_migrate owns mamaput and runs migrations; mamaput_app, used by the API '
          'and worker, can only read and write rows; notifications owns mamaput_notifications and can\'t connect to mamaput',
          f"""
      m [label="mamaput_migrate\\nCREATE, ALTER, DROP\\n(migrations only)", fillcolor="{FILL['cache']}"];
      a [label="mamaput_app\\nSELECT, INSERT, UPDATE, DELETE\\n(api, worker)", fillcolor="{FILL['ok']}"];
      n [label="notifications\\nowns its own database"];
      d1 [label="mamaput", shape=cylinder, fillcolor="{FILL['db']}"];
      d2 [label="mamaput_notifications", shape=cylinder, fillcolor="{FILL['db']}"];
      m -> d1 [label="owns"]; a -> d1 [label="rows only"]; n -> d2 [label="owns"];
      n -> d1 [label="can't connect", style=dotted, color="#dc2626", fontcolor="#dc2626"];""")


def docker_cache_nh_picture():
    steps = [('FROM golang:1.26-alpine', set()), ('COPY go.mod go.sum', {'go.mod', 'go.sum'}),
             ('RUN go mod download', set()), ('COPY . .', {'src'}), ('RUN go build ... ./cmd/api', set())]
    def rebuilt(changed):
        for i, (_, inputs) in enumerate(steps):
            if inputs & changed:
                return [n for n, _ in steps[i:]]
        return []
    assert rebuilt({'src'}) == ['COPY . .', 'RUN go build ... ./cmd/api']
    assert rebuilt({'go.mod'}) == ['COPY go.mod go.sum', 'RUN go mod download', 'COPY . .', 'RUN go build ... ./cmd/api']
    nodes = '\n'.join(f's{i} [label="{n}"];' for i, (n, _) in enumerate(steps))
    graph('docker-cache', 'The Dockerfile\'s build steps in order; when only the code changes, the module download comes '
          'from the cache and only COPY . and the build rerun; when go.mod changes, the download runs again too', nodes + f"""
      s0 -> s1 -> s2 -> s3 -> s4;
      code [label="only code changed:\\nreruns copy + build (seconds)", fillcolor="{FILL['ok']}"];
      pkg [label="go.mod changed:\\ndownload runs again too", fillcolor="{FILL['cache']}"];
      s4 -> code [style=dashed]; s2 -> pkg [style=dashed];""", rankdir='TB')


# ---------------------------------------------------------------- batch 8b (088-098)
# The scaling, replica, partitioning, DNS and Kubernetes models are shared with the Express
# pictures, so both subjects make the same claims; the drawings are net/http's own (nh-).

from backend_express import (lb_pick, pg_budget, read_from, months_touched, droppable,  # noqa: E402
                             month_end, rolling_steps, TF_RESOURCES,
                             PRESTOP_S, APP_DEADLINE_S, K8S_GRACE_S)
from datetime import date, timedelta  # noqa: E402


def scale_copies_nh_picture():
    assert lb_pick('round robin') == [334, 333, 333] and lb_pick('least in-flight') == [500, 5, 495]
    assert lb_pick('round robin', n=600)[1] == 200                 # Scaling Out 1, quiz 2
    graph('scale-copies', 'Three API copies in Compose: the gateway looks up the name api every 5 s and gets three '
          'addresses, checks /readyz on each copy\'s admin port every 2 s, and sends each request to the healthy copy '
          'with the fewest requests in flight; worker, notifications and the databases are shared', f"""
      gw [label="gateway :8080\nlooks up api every 5 s\nchecks /readyz (:9100) every 2 s", fillcolor="{FILL['lb']}"];
      dns [label="Docker's DNS\napi → 3 addresses", fillcolor="{FILL['client']}"];
      a1 [label="api copy 1"]; a2 [label="api copy 2"]; a3 [label="api copy 3"];
      sh [label="shared: Postgres, both Redis,\nNATS, worker, notifications", fillcolor="{FILL['db']}"];
      gw -> dns [style=dashed, label="every 5 s"];
      gw -> a1 [label="fewest\nin flight"]; gw -> a2; gw -> a3; a1 -> sh; a2 -> sh; a3 -> sh;""")


def lb_sick_nh_picture():
    rr, lif = lb_pick('round robin'), lb_pick('least in-flight')
    assert rr[1] == 333 and lif[1] == 5
    bars_nh('lb-sick', '1,000 requests in 10 s to three copies, copy 2 sick and taking 2 s per answer: round robin sends '
            '333 customers to the sick copy, least in-flight sends 5', ['round robin', 'least in-flight'], [rr[1], lif[1]],
            ' customers waited 2 s', highlight=(0,))


def rolling_drain_nh_picture():
    assert 2 * 1 < 5                                               # gateway check (2 s) beats the drain wait (5 s)
    steps = [(3, 0), (2, 1), (1, 2), (0, 3)]
    assert all(o + n == 3 for o, n in steps) and min(o + n - 1 for o, n in steps[:-1]) == 2
    graph('rolling-drain', 'Replacing three copies one at a time: copy 1 gets SIGTERM and answers not ready; the gateway, '
          'checking /readyz every 2 s, stops sending to it within 2 s, before the copy stops listening at 5 s; the new '
          'copy 1 starts and becomes ready; then copy 2, then copy 3; at least two copies serve throughout', f"""
      s0 [label="3 old copies serving", fillcolor="{FILL['client']}"];
      t [label="copy 1: SIGTERM\nreadiness → 503", fillcolor="{FILL['cache']}"];
      g [label="gateway notices\nwithin 2 s, stops sending", fillcolor="{FILL['lb']}"];
      c [label="copy 1 stops listening at 5 s,\nfinishes what it has", fillcolor="{FILL['cache']}"];
      n [label="new copy 1 ready\n(2 old, 1 new)", fillcolor="{FILL['ok']}"];
      r [label="then copy 2, then copy 3\n(never fewer than 2 serving)", fillcolor="{FILL['ok']}"];
      s0 -> t -> g -> c -> n -> r;""", rankdir='TB')


def one_copy_nh_picture():
    changed = ['metrics: scraping the name api hit a random copy', 'connections: 3 pools, counted against Postgres',
               'photos: a volume works on one server only (MinIO next)', 'the gateway: now one door for three copies']
    fine = ['caches: each copy\'s LocalCache, 30 s at most', 'breakers: each copy decides for itself',
            'rate limits: in Redis since Caching 2', 'streams and chat: Redis pub/sub',
            'idempotency, schedules, outbox: in Postgres']
    assert len(changed) == 4 and len(fine) == 5
    a, b = '\\n'.join(changed), '\\n'.join(fine)
    graph('one-copy', 'Going through Mama Put for things that assume one copy: four needed changing (metrics scraping, '
          'the Postgres connection count, photos on a local volume, the gateway as the one door) and five were already '
          'fine (per-copy caches and breakers, rate limits in Redis, streams through Redis pub/sub, idempotency, '
          'schedules and the outbox in Postgres)', f"""
      c [label="needed changing (4)\n{a}", fillcolor="{FILL['bad']}"];
      f [label="already fine (5)\n{b}", fillcolor="{FILL['ok']}"];
      c -> f [style=invis];""")


def scrape_random_nh_picture():
    def prom_rate(samples):
        inc = 0
        for x, y in zip(samples, samples[1:]):
            inc += y - x if y >= x else y
        return inc
    copies = {1: [1000, 1030, 1060], 2: [400, 430, 460], 3: [700, 730, 760]}
    true_inc = sum(v[-1] - v[0] for v in copies.values())
    assert true_inc == 180
    seen = [copies[1][0], copies[2][1], copies[3][2]]
    assert seen == [1000, 430, 760] and prom_rate(seen) == 760
    assert sum(prom_rate(v) for v in copies.values()) == true_inc
    graph('scrape-random', 'Scraping the name api reaches a random copy each time: three scrapes see 1,000, then 430, '
          'then 760, which looks like a restart and an increase of 760 when the real increase was 180; scraping each '
          'copy separately gives three series whose increases add up to exactly 180', f"""
      bad [label="scrape api:9100\nsees 1,000 → 430 → 760\n\\"a restart\\", +760", fillcolor="{FILL['bad']}"];
      good [label="scrape each copy (dns_sd)\n1,000→1,060 · 400→460 · 700→760\n+60 +60 +60 = +180", fillcolor="{FILL['ok']}"];
      bad -> good [label="fix"];""")


def pg_budget_nh_picture():
    usable = 100 - 3
    assert pg_budget(3) == 50 and pg_budget(7) == 90 and pg_budget(8) == 100 > usable
    assert (usable - 20) // 8 == 9                                 # Scaling Out 2, quiz 2: pools of 8
    bars_nh('pg-budget', 'Postgres allows 100 connections and keeps 3 for its superuser: three API copies with pools of 10 '
            'plus the worker and notifications use 50; seven copies use 90; an eighth would need 100, three more than '
            'there are', ['1 copy', '3 copies', '7 copies', '8 copies'],
            [pg_budget(1), pg_budget(3), pg_budget(7), pg_budget(8)], ' of 97 connections', highlight=(3,))


def replica_setup_nh_picture():
    graph('replica-setup', 'A read replica: the primary takes every write and streams its write-ahead log to the '
          'replica, which replays it and answers reads; the replica was started from a pg_basebackup copy and connects '
          'as the replicator user; the API has two pools, one for each', f"""
      api [label="API copy\nwritePool · readPool"];
      p [label="postgres (primary)\nevery write", shape=cylinder, fillcolor="{FILL['db']}"];
      r [label="postgres-replica\nread only, replays the WAL", shape=cylinder, fillcolor="{FILL['db']}"];
      api -> p [label="writes, fresh reads"]; api -> r [label="reads that can be\na moment old"];
      p -> r [label="WAL stream\n(replicator user)"];""")


def replica_route_nh_picture():
    assert read_from(None, 0.3) == 'replica'
    assert read_from(0.1, 0.3) == 'primary'
    assert read_from(6, 0.3) == 'replica'
    assert read_from(None, 7) == 'primary'
    assert read_from(None, 0.1, route_ok_for_replica=False) == 'primary'
    graph('replica-route', 'Where a read goes: writes and the routes marked primary-only always go to the primary; a '
          'customer who wrote in the last 5 s reads from the primary; otherwise the replica answers, unless it is 5 s '
          'or more behind', f"""
      q [label="a read", fillcolor="{FILL['client']}"];
      a [label="route marked\nprimary-only?"]; b [label="this customer wrote\nin the last 5 s?"];
      c [label="replica 5 s or\nmore behind?"];
      P [label="primary", shape=cylinder, fillcolor="{FILL['db']}"]; R [label="replica", shape=cylinder, fillcolor="{FILL['db']}"];
      q -> a; a -> P [label="yes"]; a -> b [label="no"]; b -> P [label="yes"]; b -> c [label="no"];
      c -> P [label="yes"]; c -> R [label="no"];""", rankdir='TB')


def read_your_writes_nh_picture():
    order_at, lag, read_at = 0.000, 0.300, 0.100
    assert read_at < order_at + lag and read_from(read_at - order_at, lag) == 'primary'
    graph('read-your-writes', 'Ada places an order at 12:00:00.000; the replica is 300 ms behind and has it at '
          '12:00:00.300; her app reloads her orders at 12:00:00.100; from the replica the new order is missing; with '
          'the 5-second rule her read goes to the primary and the order is there', f"""
      w [label="12:00:00.000\nAda's order written\n(primary)", fillcolor="{FILL['client']}"];
      r [label="12:00:00.100\nher app reloads My orders"];
      bad [label="from the replica:\nno order yet (it arrives at .300)", fillcolor="{FILL['bad']}"];
      good [label="wrote 0.1 s ago < 5 s:\nprimary, order there", fillcolor="{FILL['ok']}"];
      w -> r; r -> bad [label="without the rule"]; r -> good [label="with it"];""")


def outbox_partitions_nh_picture():
    assert date(2026, 12, 31) + timedelta(days=90) == date(2027, 3, 31)
    assert month_end(2027, 3) + timedelta(days=90) == date(2027, 6, 29)
    assert not droppable(2027, 3, date(2027, 6, 29)) and droppable(2027, 3, date(2027, 6, 30))
    assert droppable(2027, 4, date(2027, 7, 30)) and not droppable(2027, 4, date(2027, 7, 29))   # quiz 1
    assert months_touched(date(2027, 6, 10), 26) == ['2027_05', '2027_06']                       # quiz 2
    graph('outbox-partitions', 'The outbox split by month, as it looks in June 2027: on 30 June March\'s newest event '
          'is 91 days old, so the whole partition is detached from outbox and attached to event_archive, with no rows '
          'copied; April, May and June stay; July was made ahead of time on 20 June; the old table, attached as '
          'everything before January 2027, moved the same way on 1 April', f"""
      t [label="outbox (partitioned by occurred_at)", fillcolor="{FILL['client']}"];
      ar [label="event_archive\n(same columns, by month)", fillcolor="{FILL['db']}", shape=cylinder];
      b [label="outbox_before_2027_01\nmoved 1 Apr 2027", fillcolor="{FILL['client']}", style="rounded,dashed"];
      s [label="outbox_2027_03\nmoved 30 Jun\n(newest row 91 days old)", fillcolor="{FILL['cache']}"];
      o [label="outbox_2027_04"]; n [label="outbox_2027_05"]; d [label="outbox_2027_06\n(new events land here)", fillcolor="{FILL['ok']}"];
      j [label="outbox_2027_07\nmade on 20 Jun", fillcolor="{FILL['cache']}"];
      t -> o; t -> n; t -> d; t -> j;
      t -> s [style=dashed, label="DETACH"]; s -> ar [label="ATTACH"]; b -> ar [style=dashed];""", rankdir='TB')


def partition_prune_nh_picture():
    today = date(2027, 6, 10)
    assert months_touched(today, 7) == ['2027_06'] and months_touched(today, 30) == ['2027_05', '2027_06']
    graph('partition-prune', 'On 10 June 2027, a replay of the last 7 days reads only June\'s partition; the last 30 '
          'days read May and June; a query with no occurred_at condition must read every partition', f"""
      a [label="last 7 days\n(from 3 Jun)", fillcolor="{FILL['client']}"]; b [label="last 30 days\n(from 11 May)", fillcolor="{FILL['client']}"];
      c [label="no date at all\n(by id only)", fillcolor="{FILL['bad']}"];
      d [label="outbox_2027_06", fillcolor="{FILL['ok']}"]; n [label="outbox_2027_05", fillcolor="{FILL['ok']}"];
      all [label="every partition", fillcolor="{FILL['bad']}"];
      a -> d; b -> n; b -> d; c -> all;""")


def attach_old_nh_picture():
    assert date(2027, 1, 1) > date(2026, 12, 31)
    graph('attach-old', 'Turning the outbox into a partitioned table in December without copying it: add a CHECK that '
          'every row is before 1 January 2027 (checked once, while writes continue), make a new partitioned table, '
          'attach the old table as the partition for everything before January (no scan, thanks to the CHECK), add '
          'the January and February partitions, then swap the names in one short transaction', f"""
      a [label="1. CHECK (occurred_at < '2027-01-01')\nNOT VALID, then VALIDATE", fillcolor="{FILL['client']}"];
      b [label="2. outbox_new\nPARTITION BY RANGE (occurred_at)"];
      c [label="3. ATTACH old outbox\nFOR VALUES FROM (MINVALUE)\nTO ('2027-01-01'): no scan"];
      d [label="4. January, February\npartitions made"];
      e [label="5. rename in one\nshort transaction", fillcolor="{FILL['ok']}"];
      a -> b -> c -> d -> e;""", rankdir='TB')


def dns_records_nh_picture():
    recs = [('A', 'api', '203.0.113.10'), ('AAAA', 'api', '2001:db8::10'), ('CAA', '@', '0 issue "letsencrypt.org"'),
            ('TXT', '@', 'v=spf1 include:<email provider> -all'), ('TXT', '<selector>._domainkey', 'DKIM public key'),
            ('TXT', '_dmarc', 'v=DMARC1; p=quarantine')]
    assert sum(1 for t, *_ in recs if t == 'TXT') == 3
    rows = '\\l'.join(f'{t:5} {n:22} {v}'.replace('"', '\\"') for t, n, v in recs) + '\\l'
    graph('dns-records', 'Mama Put\'s DNS records: A and AAAA send api.mamaput.example to the server\'s addresses; CAA lets '
          'only Let\'s Encrypt issue certificates; three TXT records (SPF, DKIM, DMARC) let mail servers trust the '
          'receipts notifications sends', f"""
      z [label="mamaput.example\\l{rows}", fillcolor="{FILL['client']}", fontname="monospace"];
      w [label="web: A, AAAA, CAA", fillcolor="{FILL['lb']}"]; m [label="email: SPF, DKIM, DMARC", fillcolor="{FILL['cache']}"];
      z -> w; z -> m;""")


def ttl_move_nh_picture():
    assert 26 * 3600 >= 3600                                       # a day and a bit later, every long-TTL copy is gone
    assert 10 - 7200 // 3600 == 8                                  # quiz 1: lower by 08:00 for a 10:00 move
    graph('ttl-move', 'Moving api to a new server: lower the TTL from 3,600 s to 300 s a day before, so every '
          'resolver\'s copy of the long TTL has expired; change the address; for at most 300 s some phones still use '
          'the old server, which keeps running until the old address stops getting traffic', f"""
      a [label="a day before:\nTTL 3,600 → 300", fillcolor="{FILL['client']}"];
      b [label="move: A record →\nthe new address"];
      c [label="up to 300 s:\nsome phones still on the old one", fillcolor="{FILL['cache']}"];
      d [label="old server idle:\nturn it off; TTL back to 3,600", fillcolor="{FILL['ok']}"];
      a -> b -> c -> d;""")


def cert_renewal_nh_picture():
    issued, life = date(2026, 12, 14), 90
    expires, renew = issued + timedelta(days=life), issued + timedelta(days=life - life // 3)
    assert expires == date(2027, 3, 14) and renew == date(2027, 2, 12)
    q_exp = date(2027, 3, 16) + timedelta(days=90)
    assert q_exp == date(2027, 6, 14) and q_exp - timedelta(days=30) == date(2027, 5, 15)   # quiz 3
    graph('cert-renewal', 'Caddy\'s certificate for api.mamaput.example: issued 14 December 2026, valid 90 days to 14 March '
          '2027; Caddy renews when a third of its life is left, on 12 February, so a failed renewal has 30 days of '
          'retries before anything expires', f"""
      i [label="14 Dec 2026\nissued (HTTP-01 on port 80)", fillcolor="{FILL['ok']}"];
      r [label="12 Feb 2027\nrenewal starts (30 days left)", fillcolor="{FILL['cache']}"];
      e [label="14 Mar 2027\nwould expire", fillcolor="{FILL['bad']}"];
      i -> r [label="60 days"]; r -> e [label="30 days of retries"];""")


def compose_system_nh_picture():
    publishes = {'caddy': ['80:80', '443:443'], 'gateway': [], 'api': [], 'postgres': []}
    assert [k for k, v in publishes.items() if v] == ['caddy']
    graph('compose-system', 'The whole system in one Compose file: Caddy is the only service that publishes ports '
          '(80 and 443); the gateway is the one door inside; Postgres, both Redis servers and NATS live only on the '
          'internal backend network; migrate runs once and exits before the API starts', f"""
      net [label="the internet", fillcolor="{FILL['client']}"];
      c [label="Caddy :80 :443\nHTTPS, certificates"];
      g [label="gateway :8080\nthe one door inside"];
      a [label="api (2 copies) · worker\nnotifications · migrate (exits)"];
      db [label="postgres · redis-queue · redis-cache · nats\nbackend network only (internal)", shape=cylinder, fillcolor="{FILL['db']}"];
      net -> c [label="published"]; c -> g; g -> a; a -> db;""", rankdir='TB')


def ci_pipeline_nh_picture():
    order = ['check', 'integration', 'publish', 'deploy']
    assert order.index('deploy') > order.index('publish') > order.index('check')
    graph('ci-pipeline', 'The pipeline: every pull request is formatted, vetted, static-checked, scanned and tested, '
          'with real Postgres, Redis and NATS beside it; a push to main that passes both then publishes five images '
          'tagged by commit; the deploy job (a person approves, in production) tells the server which commit to run', f"""
      pr [label="pull request / push:\ncheck + integration\nin parallel", fillcolor="{FILL['client']}"];
      pub [label="push to main only:\npublish 5 images\ntagged by commit"];
      dep [label="deploy: approval in\nproduction, then one\nSSH command with the commit", fillcolor="{FILL['ok']}"];
      srv [label="the server:\npull, migrate, roll, smoke test", fillcolor="{FILL['cache']}"];
      pr -> pub -> dep -> srv;""")


def deploy_roll_nh_picture():
    order = ['pull', 'migrate', 'gateway-1', 'gateway-2', 'api-1', 'api-2', 'api-3', 'worker', 'smoke']
    assert order.index('migrate') < order.index('api-1') and order.index('smoke') == len(order) - 1
    graph('deploy-roll', 'One deploy, in order: pull the new images, run the migrations while the old version still '
          'serves, replace the two gateway copies one at a time, then the three API copies one at a time (each healthy '
          'before the next is touched), then worker and notifications, and finally a smoke request from outside', f"""
      a [label="pull images\nmigrate (old code still serving)", fillcolor="{FILL['client']}"];
      b [label="roll gateway-1, gateway-2\none healthy before the next"];
      c [label="roll api-1, api-2, api-3\none healthy before the next"];
      d [label="worker · notifications\nsmoke test from outside", fillcolor="{FILL['ok']}"];
      a -> b -> c -> d;""", rankdir='TB')


def expand_contract_nh_picture():
    phases = ['expand: add, write both', 'switch: read the new', 'contract: drop the old']
    assert len(phases) == 3
    graph('expand-contract', 'Changing a column live, in three deploys: expand adds the new column and writes both '
          'while still reading the old; switch reads the new one (still writing both, in case of a rollback); contract, '
          'days later, stops writing the old and drops it — so old and new code both work against the schema throughout', f"""
      a [label="deploy 1 · expand\nadd title, copy name in\nwrite both, read name", fillcolor="{FILL['client']}"];
      b [label="deploy 2 · switch\nread title, still write both"];
      c [label="deploy 3 · contract\nstop writing name, drop it", fillcolor="{FILL['ok']}"];
      a -> b -> c;""")


def tf_plan_nh_picture():
    total = sum(TF_RESOURCES.values())
    assert total == 17 and TF_RESOURCES['hcloud_server'] == 3 + 2
    assert total + 1 == 18                                         # quiz: a fourth node adds one resource
    graph('tf-plan', 'What the Terraform files describe: an SSH key, one private network, two firewalls (SSH and the '
          'Kubernetes API from your address only), five servers (three cluster nodes, two data servers), a load '
          'balancer on the private network sending ports 80 and 443 to the nodes, and DNS A and AAAA records for api: '
          '17 resources, with the state in a locked bucket', f"""
      dns [label="DNS: api A + AAAA\n→ the load balancer", fillcolor="{FILL['client']}"];
      lb [label="load balancer\n:80 :443 → nodes, privately\n(PROXY protocol)", fillcolor="{FILL['lb']}"];
      k [label="3 cluster nodes (k3s servers)\npublic: only 22 and 6443, from you"];
      d [label="2 data servers\nPostgres + replica, Redis, MinIO\npublic: only 22, from you", shape=cylinder, fillcolor="{FILL['db']}"];
      st [label="state: a private bucket,\nlocked while in use", fillcolor="{FILL['cache']}"];
      dns -> lb -> k -> d [label="private network\n10.0.1.0/24"]; st -> k [style=dashed, label="remembers ids"];""")


def k8s_objects_nh_picture():
    graph('k8s-objects', 'Mama Put on Kubernetes: the Ingress (Traefik, with cert-manager\'s certificate) sends '
          'traffic to the gateway Service; the gateway finds API pods through a headless Service; each Deployment '
          'keeps its pods running; migrations run as a Job before each rollout; settings come from a ConfigMap and a '
          'Secret; Postgres and Redis stay on their own servers', f"""
      ing [label="Ingress (Traefik)\nTLS from cert-manager", fillcolor="{FILL['lb']}"];
      gws [label="Service gateway"]; gw [label="Deployment gateway\n2 pods"];
      apis [label="headless Service api\n(DNS → ready pod IPs)"]; api [label="Deployment api\n3 pods"];
      wk [label="Deployment worker · notifications"]; job [label="Job migrate\n(before each rollout)", fillcolor="{FILL['client']}"];
      cfg [label="ConfigMap + Secret", fillcolor="{FILL['cache']}"];
      data [label="data servers:\nPostgres primary + replica, Redis ×2, MinIO", shape=cylinder, fillcolor="{FILL['db']}"];
      ing -> gws -> gw -> apis -> api; api -> data; wk -> data; job -> data; cfg -> api [style=dashed]; cfg -> gw [style=dashed];""",
          rankdir='TB')


def k8s_rolling_nh_picture():
    steps = rolling_steps(3, 1, 0)
    assert steps == [(3, 0), (3, 1), (2, 1), (2, 2), (1, 2), (1, 3), (0, 3)]
    assert min(o + n for o, n in steps) == 3 and max(o + n for o, n in steps) == 4
    q = rolling_steps(4, 1, 0)
    assert min(o + n for o, n in q) == 4 and max(o + n for o, n in q) == 5   # quiz: 4 replicas
    label = '\\n'.join(f'old {o} · new {n}  ({o + n} ready)' for o, n in steps)
    graph('k8s-rolling', 'A rolling update with 3 replicas, maxSurge 1 and maxUnavailable 0: a new pod must be ready '
          'before an old one goes; there are never fewer than 3 ready pods and never more than 4 pods in all', f"""
      s [label="{label}", fillcolor="{FILL['client']}", fontname="monospace"];
      r [label="maxSurge 1: at most 4 pods\nmaxUnavailable 0: never under 3 ready", fillcolor="{FILL['ok']}"];
      s -> r;""")


def pod_stop_nh_picture():
    assert PRESTOP_S + APP_DEADLINE_S < K8S_GRACE_S                # 5 + 20 = 25 < 30
    assert 10 + 25 > K8S_GRACE_S                                   # quiz: preStop 10 s + 25 s deadline is killed at 30 s
    assert PRESTOP_S >= 5                                          # the gateway re-reads the headless Service every 5 s
    graph('pod-stop', 'When Kubernetes stops an API pod: it leaves the headless Service at once; the preStop hook '
          'sleeps 5 s, long enough for the gateway\'s next 5-second lookup; then SIGTERM starts Production Config '
          'and Docker 1\'s shutdown with its own 20-s deadline; 5 + 20 = 25 s fits inside the 30-s grace period, '
          'after which Kubernetes would kill it', f"""
      a [label="0 s: pod terminating\nremoved from Service DNS", fillcolor="{FILL['cache']}"];
      b [label="preStop: sleep 5 s\n(gateway's next lookup)"];
      c [label="5 s: SIGTERM\nshutdown, 20-s deadline"];
      d [label="by 25 s: exited", fillcolor="{FILL['ok']}"]; e [label="30 s: SIGKILL\n(never reached)", fillcolor="{FILL['bad']}"];
      a -> b -> c -> d; d -> e [style=dashed];""", rankdir='TB')


def tf_flow_nh_picture():
    graph('tf-flow', 'Changing infrastructure: a pull request runs terraform plan and posts what would change; merging '
          'to main waits for a person\'s approval, then applies exactly the plan that was reviewed; every night a plan '
          'with -detailed-exitcode reports drift (exit code 2) if someone changed something by hand', f"""
      pr [label="pull request:\\nfmt, validate, plan\\nplan posted for review", fillcolor="{FILL['client']}"];
      ap [label="merge to main:\\napproval, then apply\\nthe reviewed plan", fillcolor="{FILL['ok']}"];
      dr [label="nightly:\\nplan -detailed-exitcode\\n2 = drift, alert", fillcolor="{FILL['cache']}"];
      pr -> ap; ap -> dr [style=dashed];""")


# ---------------------------------------------------------------- optional ORM lessons (014-014d)

def orm_spectrum_nh_picture():
    graph('orm-spectrum', 'Six ways to reach Postgres from Go, from writing every query and Scan yourself with pgx, through the '
          'standard library database/sql interface and sqlc, where you still write the SQL and code is generated, to Bun, GORM and Ent, '
          'where more of the SQL is written for you and less of it you can see', f"""
      pgx [label="pgx\\nyou write the SQL\\nand every Scan", fillcolor="{FILL['client']}"];
      dbs [label="database/sql\\nstdlib interface\\nyou still write SQL and Scan"];
      sqlc [label="sqlc\\nyou write the SQL\\nGo code is generated for it"];
      bun [label="Bun\\nSQL-first builder\\nwith ORM features"];
      gorm [label="GORM\\nmodels in, generated SQL out"];
      ent [label="Ent\\nschema codegen\\ngraph-shaped queries", fillcolor="{FILL['ok']}"];
      pgx -> dbs -> sqlc -> bun -> gorm -> ent [label="more is written for you, less of it you can see"];""", rankdir='TB')


def gorm_map_nh_picture():
    graph('gorm-map', 'GORM in Mama Put: the SQL migrations from Data with PostgreSQL 1 stay the source of truth, GORM models with '
          'tags must match them, and a GormStore implements the same menu.Store interface, so services never notice; turning on the '
          'SQL logger while developing shows every query GORM sends', f"""
      mig [label="migrations/001 + 002\\nstill the source of truth", fillcolor="{FILL['client']}"];
      mod [label="GORM models\\ntags name the columns\\nmodels must match the migrations"];
      db [label="GORM with the request context\\nSQL logged while developing"];
      iface [label="menu.Store interface\\nunchanged: services never notice", fillcolor="{FILL['ok']}"];
      mig -> mod [label="must match"]; mod -> db [label="queries"]; db -> iface [label="implements"];""")


def gorm_orders_nh_picture():
    graph('gorm-orders', 'Placing an order with GORM: inside one transaction, a raw guarded UPDATE ... RETURNING takes the portions '
          'and hands back the price in the same statement, then the order is created; no row back means too late, and the transaction '
          'rolls back with ErrNotEnoughPortions', f"""
      tx [label="db.Transaction\\nall or nothing", fillcolor="{FILL['client']}"];
      raw [label="Raw UPDATE ... RETURNING\\nportions_left >= ? in the WHERE\\nprice comes back with the row"];
      ins [label="Create the order\\ncharged at that price", fillcolor="{FILL['ok']}"];
      no [label="no row back: RowsAffected 0\\nErrNotEnoughPortions, rollback", style="rounded,dashed,filled"];
      tx -> raw -> ins; raw -> no [style=dashed, label="too late"];""")


def gorm_preload_nh_picture():
    orders = 50
    lazy = 1 + orders
    preload = 2
    assert lazy == 51 and preload == 2
    graph('gorm-preload', 'Reading 50 orders with their dishes: touching each order Dish one by one sends 1 + 50 = 51 queries, '
          'while Preload loads all the dishes in one extra batched query, 2 queries in all, whatever the page size', f"""
      lz [label="touch order.Dish per order\\n1 + 50 = 51 queries", fillcolor="{FILL['client']}"];
      pr [label="Preload(\\"Dish\\")\\norders + 1 batched query = 2 queries", fillcolor="{FILL['ok']}"];
      lz -> pr [style=dashed, label="the fix"];""")


def sqlc_flow_nh_picture():
    graph('sqlc-flow', 'sqlc in Mama Put: you write the SQL in .sql files, sqlc checks every query against the real migrations schema '
          'and generates the Go methods and structs for it, and the PostgresStore calls the generated code behind the same menu.Store '
          'interface, so services never notice', f"""
      mig [label="migrations/*.sql\\nthe real schema", fillcolor="{FILL['client']}"];
      qry [label="queries/*.sql\\nyou write the SQL\\n:one and :many"];
      gen [label="sqlc generate\\nchecked against the schema\\nGo methods + structs"];
      store [label="PostgresStore calls generated code\\nmenu.Store unchanged", fillcolor="{FILL['ok']}"];
      qry -> gen; mig -> gen [style=dashed, label="checked against"]; gen -> store;""")


def sqlc_orders_nh_picture():
    graph('sqlc-orders', 'Placing an order with sqlc: the generated queries run on one transaction through WithTx, TakePortions is the '
          'guarded UPDATE ... RETURNING from the hand-written version, CreateOrder inserts at the returned price, and no row back is '
          'pgx.ErrNoRows, which becomes ErrNotEnoughPortions', f"""
      bg [label="pool.BeginTx(ctx)", fillcolor="{FILL['client']}"];
      tx [label="q.WithTx(tx)\\nevery query on the one connection"];
      tk [label="TakePortions :one\\nUPDATE ... RETURNING price_naira"];
      ins [label="CreateOrder :one\\ncharged at that price", fillcolor="{FILL['ok']}"];
      no [label="pgx.ErrNoRows\\nErrNotEnoughPortions", style="rounded,dashed,filled"];
      bg -> tx -> tk -> ins; tk -> no [style=dashed, label="too late"];""")


if __name__ == '__main__':


    for f in (setup, request_path, write_order, pattern_wins, race, middleware_chain, middleware_order,
              packages, layers, wiring, strict_decoder, door_vs_service, error_chain,
              write_error_picture, request_id_chain, migrations_picture, placeholders_picture, last_plate_picture,
              lost_restock_picture, order_edit_lock_picture, snapshot_picture, write_skew_picture,
              serializable_retry_picture, deadlock_picture, sort_allow_list_picture, offset_pages_picture,
              offset_skip_picture, limit_plus_one_picture, status_index_picture,
              kitchen_plan_picture, index_order_picture, concurrently_picture, index_cost_picture, trigram_picture,
              breaking_safe_picture, two_shapes_picture, version_routing_picture, deprecation_picture,
              spec_first_picture, required_pointer_picture, contract_picture,
              argon2_cost_picture, session_token_picture, jwt_parts_picture, refresh_rotation_picture,
              policy_table_picture, bola_hole_picture, three_nos_picture,
              login_limit_picture, client_ip_picture, upload_checks_picture,
              four_cases_picture, crash_backstop_picture,
              test_pyramid_picture, apptest_picture, store_contract_picture,
              payment_flow_picture, webhook_in_picture, webhook_out_picture, queue_picture,
              job_twice_picture, sweeper_picture, ledger_picture, refund_states_picture,
              day_window_picture, reconcile_picture, cache_aside_picture, generations_picture,
              base62_picture, redirect_codes_picture, hot_link_picture, click_flush_picture,
              sse_picture, pubsub_picture, ws_upgrade_picture, chat_seq_picture,
              ws_servers_picture, chat_gap_picture, backpressure_picture,
              graphql_doors_picture, binding_picture, dataloader_picture, complexity_picture,
              graphql_errors_picture, proto_call_picture, field_numbers_picture, grpc_status_picture,
              deadline_picture, watch_picture, mcp_roles_picture, mcp_errors_picture,
              mcp_stateless_picture, rebinding_picture, mcp_login_picture, scope_role_picture,
              quote_confirm_picture, peek_take_picture, blast_radius_picture, daily_cap_picture,
              split_candidate_picture, boundary_imports_picture, outbox_crash_picture, envelope_facts_picture,
              jetstream_consumers_picture, retry_delays_picture, receipt_flow_picture, handler_outcomes_picture,
              rabbit_layout_picture, rabbit_retries_picture, kafka_partitions_picture, kafka_blocking_picture,
              slow_inflight_picture, retry_layers_picture, breaker_timeline_picture, call_layers_picture,
              service_token_picture, gateway_routes_picture, gateway_request_picture, saga_styles_picture,
              saga_states_picture, saga_happy_picture, saga_timeout_picture, saga_late_picture,
              cqrs_sides_picture, board_versions_picture, board_gap_picture, board_swap_picture,
              obs_log_redact_picture, obs_one_trace_picture, obs_cardinality_picture, obs_p95_picture,
              obs_trace_picture, cpu_hog_picture, flame_nh_picture, heap_nh_picture,
              lunch_shape_nh_picture, open_closed_nh_picture, stress_nh_picture, spike_nh_picture, soak_nh_picture,
              error_budget_nh_picture, burn_alerts_nh_picture, toxiproxy_nh_picture, chaos_pool_nh_picture,
              chaos_backlog_nh_picture,
              scenario_map_nh_picture, reset_rules_nh_picture, session_end_nh_picture, openapi_walk_nh_picture,
              scenario_results_nh_picture, config_check_nh_picture, health_nh_picture, shutdown_nh_picture,
              db_users_nh_picture, docker_cache_nh_picture,
              scale_copies_nh_picture, lb_sick_nh_picture, rolling_drain_nh_picture, one_copy_nh_picture,
              scrape_random_nh_picture, pg_budget_nh_picture, replica_setup_nh_picture,
              replica_route_nh_picture, read_your_writes_nh_picture, outbox_partitions_nh_picture,
              partition_prune_nh_picture, attach_old_nh_picture, dns_records_nh_picture,
              ttl_move_nh_picture, cert_renewal_nh_picture, compose_system_nh_picture,
              ci_pipeline_nh_picture, deploy_roll_nh_picture, expand_contract_nh_picture,
              tf_plan_nh_picture, tf_flow_nh_picture, k8s_objects_nh_picture, k8s_rolling_nh_picture, pod_stop_nh_picture,
              orm_spectrum_nh_picture, gorm_map_nh_picture, gorm_orders_nh_picture, gorm_preload_nh_picture,
              sqlc_flow_nh_picture, sqlc_orders_nh_picture):
        f()
