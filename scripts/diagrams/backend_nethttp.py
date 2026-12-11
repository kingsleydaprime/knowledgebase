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
from svgkit import FONT, INK, save_dot, flowchart  # noqa: E402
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


# ---------------------------------------------------------------- 014–015 transactions and isolation
# The race models are shared with the Express pictures, so both subjects make the same claims.

from backend_express import (restock_totals, restock_changes, edit_portions, summary_reads,  # noqa: E402
                             place_both, deadlocks, KITCHEN_LIMIT)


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
    assert edit_portions(1, [3, 4], locked=False) == (5, 4)          # 014 quiz 4: five taken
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
    assert place_both(27, [3, 2], serializable=False)[0] == 32                     # 015 quiz 1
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
    assert retry_waits(1) == (40, 20, 60) and retry_waits(2) == (80, 40, 120)       # 015 quiz 5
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


# ---------------------------------------------------------------- 016–017 lists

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
    assert read_sort('-price_naira') == (400, 'price_naira is not a field you can sort by')       # 016 quiz 1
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
    assert len(range(0, 7, 3)) == 3                                                       # 016 quiz 4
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
    q1 = [o for o in start if o not in (5, 9, 12)]                                        # 017 quiz 1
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


if __name__ == '__main__':
    for f in (setup, request_path, write_order, pattern_wins, race, middleware_chain, middleware_order,
              packages, layers, wiring, strict_decoder, door_vs_service, error_chain,
              write_error_picture, request_id_chain, migrations_picture, placeholders_picture, last_plate_picture,
              lost_restock_picture, order_edit_lock_picture, snapshot_picture, write_skew_picture,
              serializable_retry_picture, deadlock_picture, sort_allow_list_picture, offset_pages_picture,
              offset_skip_picture, limit_plus_one_picture, status_index_picture):
        f()
