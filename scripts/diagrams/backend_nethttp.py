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


if __name__ == '__main__':
    for f in (setup, request_path, write_order, pattern_wins, race, middleware_chain, middleware_order,
              packages, layers, wiring):
        f()
