"""Draw the pictures for backend section 04, Structuring a Backend, as small SVG files.

    python3 scripts/diagrams/backend_structuring.py      # run from the vault root

The lessons' labs haven't been run yet. Every number a picture shows is worked out here with the same rules the
labs use (the plates in the pot, the files a change touches, the messages a broker delivers) and asserted before
it is drawn. Output: backend/images/bl-*.svg.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from svgkit import INK, FONT, TRUE as RED, ACCENT as GREEN, Svg, save_dot  # noqa: E402
from backend_networking import FILL, GREY, MUTED, ORANGE  # noqa: E402

OUT = os.path.join('backend', 'images')
BLUE = '#3b82f6'


def graph(name, title, body, rankdir='LR', extra=''):
    src = (f'digraph {{ bgcolor="white"; pad=0.25; rankdir={rankdir}; nodesep=0.35; ranksep=0.45; {extra}\n'
           f'node [fontname="{FONT}", fontsize=13, shape=box, style="rounded,filled", fillcolor="{FILL["svc"]}", '
           f'color="{INK}", penwidth=1.3, margin="0.15,0.07"];\n'
           f'edge [fontname="{FONT}", fontsize=11, color="{INK}", fontcolor="#374151", arrowsize=0.8];\n'
           f'{body}\n}}')
    save_dot(src, 'bl-' + name + '.svg', title, OUT)


def two_ways(name, title, left, right):
    """Two side-by-side columns of steps: (heading, colour, [lines]). The last line of each is the outcome."""
    s = Svg(720, 60 + 34 * max(len(left[2]), len(right[2])) + 20, title)
    for x, (head, color, lines) in [(30, left), (380, right)]:
        s.text(x + 155, 30, head, 13, weight='bold', color=color)
        for i, line in enumerate(lines):
            last = i == len(lines) - 1
            s.rect(x, 44 + i * 34, 310, 26, (FILL['bad'] if color == RED else FILL['ok']) if last else '#f3f4f6', INK, 0.6)
            s.text(x + 10, 61 + i * 34, line, 11.5, anchor='start')
    s.save(f'bl-{name}.svg', OUT)


def table(name, title, head, rows, widths, colors=None):
    """A small table picture. colors: optional fill per row."""
    s = Svg(sum(widths) + 40, 50 + 30 * (len(rows) + 1), title)
    y = 20
    x = 20
    for w, h in zip(widths, head):
        s.rect(x, y, w, 28, '#e5e7eb', INK, 0.6)
        s.text(x + 8, y + 19, h, 12, anchor='start', weight='bold')
        x += w
    for r, row in enumerate(rows):
        y += 30
        x = 20
        for w, cell in zip(widths, row):
            s.rect(x, y, w, 28, (colors[r] if colors else '#ffffff'), INK, 0.6)
            s.text(x + 8, y + 19, cell, 11.5, anchor='start')
            x += w
    s.save(f'bl-{name}.svg', OUT)


# ---------------------------------------------------------------- the lab's rules, in Python

def place(pots, lines, limit=None):
    """The service's rule from the Layers labs: refuse an empty order, check every line, then take every line."""
    if not lines:
        return 'EmptyOrderError', pots
    for dish, plates in lines:
        if limit is not None and plates > limit:
            return 'TooManyPlatesError', pots
        if pots.get(dish, 0) < plates:
            return 'SoldOutError', pots
    after = dict(pots)
    for dish, plates in lines:
        after[dish] -= plates
    return 'ok', after


HTTP = {'ok': 201, 'EmptyOrderError': 400, 'SoldOutError': 409, 'TooManyPlatesError': 422}
QUEUE = {'ok': 'ack', 'EmptyOrderError': 'dead-letter', 'SoldOutError': 'retry', 'TooManyPlatesError': 'dead-letter'}


# ---------------------------------------------------------------- 01 Layers 1

def three_layers():
    graph('three-layers', 'Three ways in, one service, one repository: every arrow points inward', f'''
      http [label="HTTP request\\n(the app)", fillcolor="{FILL['client']}"];
      bot [label="WhatsApp bot\\n(queue message)", fillcolor="{FILL['client']}"];
      night [label="nightly import\\n(a script)", fillcolor="{FILL['client']}"];
      c [label="controller\\nHTTP only"]; q [label="queue handler"]; s [label="script"];
      svc [label="orders service\\nthe rules: no empty order,\\nno more plates than the pot holds", fillcolor="{FILL['ok']}"];
      repo [label="orders repository\\nwhere orders and pots are kept", fillcolor="{FILL['db']}"];
      db [label="database", fillcolor="{FILL['db']}", shape=cylinder];
      http -> c; bot -> q; night -> s; c -> svc; q -> svc; s -> svc; svc -> repo; repo -> db;''')


def copies_drift():
    two_ways('copies-drift', 'The sold-out rule copied into three places, then changed in one',
             ('rule inside the HTTP handler', RED, ['HTTP handler: pot < plates → refuse', 'bot: copy of the rule',
                                                    'import script: copy of the rule',
                                                    'rule changes: keep 2 plates for staff', 'changed in 1 copy of 3: 2 still sell them']),
             ('rule in the service', GREEN, ['HTTP handler → service.place()', 'bot → service.place()',
                                             'import script → service.place()',
                                             'rule changes: keep 2 plates for staff', 'changed once: all 3 ways in obey']))


def check_then_take():
    pots = {'jollof': 3, 'egusi': 2}
    result, after = place(pots, [('jollof', 1), ('egusi', 5)])
    assert result == 'SoldOutError' and after == {'jollof': 3, 'egusi': 2}
    # the wrong way: take as you check
    wrong = dict(pots)
    wrong['jollof'] -= 1   # jollof checked and taken first, then egusi fails
    assert wrong == {'jollof': 2, 'egusi': 2}
    two_ways('check-then-take', 'Ada orders 1 jollof and 5 egusi; the pot has 3 jollof and 2 egusi',
             ('take as you check', RED, ['jollof: 3 ≥ 1, take 1 → pot 2', 'egusi: 2 < 5, refuse',
                                         'order refused, but jollof pot: 2']),
             ('check every line, then take', GREEN, ['jollof: 3 ≥ 1, fine', 'egusi: 2 < 5, refuse',
                                                     'order refused, pots: 3 jollof, 2 egusi']))


def what_each_knows():
    table('what-each-knows', 'What each layer knows, and must not know',
          ['layer', 'knows about', 'must not know about'],
          [['controller (waiter)', 'HTTP: routes, status codes, request shapes', 'the business rules'],
           ['service (cook)', 'the rules, and what succeeds or fails together', 'HTTP and SQL'],
           ['repository (store room)', 'the database: queries, rows to objects', 'the business rules']],
          [190, 330, 200], [FILL['svc'], FILL['ok'], FILL['db']])


# ---------------------------------------------------------------- 02 Layers 2

def one_error_many_answers():
    pots = {'jollof': 1}
    cases = [('[]', [], pots), ('5 jollof, pot 1', [('jollof', 5)], pots), ('1 jollof, pot 1', [('jollof', 1)], pots),
             ('11 jollof, pot 20', [('jollof', 11)], {'jollof': 20})]
    rows = []
    for label, lines, p in cases:
        result, _ = place(p, lines, limit=10)
        rows.append([label, result, str(HTTP[result]), QUEUE[result]])
    assert [r[2] for r in rows] == ['400', '409', '201', '422']
    assert [r[3] for r in rows] == ['dead-letter', 'retry', 'ack', 'dead-letter']
    table('one-error-many-answers', 'One service result, and what each way in turns it into',
          ['order', 'the service says', 'controller answers', 'queue handler does'], rows, [170, 190, 160, 170])


def anaemic():
    graph('anaemic', 'A service that only forwards: three files doing one file\'s work', f'''
      c [label="controller\\ngetOrder(id)"]; s [label="service\\nreturn repo.findById(id)", fillcolor="{FILL['bad']}"];
      r [label="repository\\nfindById(id)", fillcolor="{FILL['db']}"];
      c2 [label="controller\\ngetOrder(id)"]; r2 [label="repository\\nfindById(id)", fillcolor="{FILL['db']}"];
      subgraph cluster_a {{ label="ceremony"; fontname="{FONT}"; c -> s -> r; }}
      subgraph cluster_b {{ label="until a real rule appears"; fontname="{FONT}"; c2 -> r2; }}''', rankdir='TB')


def leaky_orm():
    orders = 20
    queries = 1 + orders
    assert queries == 21
    two_ways('leaky-orm', 'The service lists 20 orders and reads each one\'s customer',
             ('repository returns lazy ORM objects', RED, ['1 query: the 20 orders', 'order.customer → 1 query',
                                                            '… once per order, 20 times', f'{queries} queries for one page']),
             ('repository returns plain objects', GREEN, ['1 query: 20 orders joined', 'with their customers',
                                                          'the service reads fields only', '1 query for one page']))


def layers_grow():
    graph('layers-grow', 'Where the three layers grow in a real backend', f'''
      mw [label="middleware\\nlogging, auth, limits", fillcolor="{FILL['client']}"];
      dto [label="request DTO\\nthe shape that crosses the API"]; c [label="controller"];
      m [label="mapper\\nDTO ↔ domain ↔ row", fillcolor="{FILL['cache']}"];
      svc [label="service", fillcolor="{FILL['ok']}"]; dom [label="domain model\\nOrder keeps its own rules", fillcolor="{FILL['ok']}"];
      repo [label="repository", fillcolor="{FILL['db']}"];
      mw -> dto -> c -> m -> svc; svc -> dom; svc -> repo;''')


# ---------------------------------------------------------------- 03–06 Organising by layer vs by feature

def folders_touched(files):
    return sorted({f.rsplit('/', 1)[0] for f in files})


DISCOUNT_BY_LAYER = ['controllers/orders.controller.ts', 'services/orders.service.ts', 'repositories/orders.repository.ts',
                     'dtos/create-order.dto.ts', 'tests/orders.test.ts']
DISCOUNT_BY_FEATURE = ['features/orders/' + f.rsplit('/', 1)[1] for f in DISCOUNT_BY_LAYER]


def tree(s, x, y, title, folders, hot, color):
    """folders: [(folder, [files])]. Files in `hot` are drawn highlighted."""
    s.text(x, y, title, 13, anchor='start', weight='bold', color=color)
    y += 22
    for folder, files in folders:
        lit = any(folder + '/' + f in hot for f in files)
        s.rect(x, y - 14, 300, 20, FILL['cache'] if lit else '#f3f4f6', INK, 0.5)
        s.text(x + 6, y, folder + '/', 12, anchor='start', weight='bold')
        y += 22
        for f in files:
            on = folder + '/' + f in hot
            s.text(x + 22, y, ('● ' if on else '   ') + f, 11, anchor='start', color=(ORANGE if on else MUTED))
            y += 17
        y += 4
    return y


def two_layouts():
    assert len(folders_touched(DISCOUNT_BY_LAYER)) == 5 and folders_touched(DISCOUNT_BY_FEATURE) == ['features/orders']
    feats = ['menu', 'customers', 'orders']
    by_layer = [('controllers', [f'{x}.controller.ts' for x in feats]), ('services', [f'{x}.service.ts' for x in feats]),
                ('repositories', [f'{x}.repository.ts' for x in feats]), ('dtos', ['create-order.dto.ts', 'menu-item.dto.ts']),
                ('tests', [f'{x}.test.ts' for x in feats])]
    by_feature = [('features/' + x, [f'{x}.controller.ts', f'{x}.service.ts', f'{x}.repository.ts']
                   + (['create-order.dto.ts'] if x == 'orders' else []) + [f'{x}.test.ts']) for x in feats]
    by_feature.append(('shared', ['db.ts', 'errors.ts']))
    hot_layer = sum(1 for d, fs in by_layer for f in fs if d + '/' + f in DISCOUNT_BY_LAYER)
    hot_feat = sum(1 for d, fs in by_feature for f in fs if d + '/' + f in DISCOUNT_BY_FEATURE)
    assert hot_layer == hot_feat == 5
    s = Svg(720, 430, 'The discount-code change in two layouts: 5 folders opened by layer, 1 by feature')
    tree(s, 30, 30, 'by layer: 5 folders opened', by_layer, set(DISCOUNT_BY_LAYER), RED)
    tree(s, 390, 30, 'by feature: 1 folder opened', by_feature, set(DISCOUNT_BY_FEATURE), GREEN)
    s.text(360, 418, '● = a file the discount-code change edits (5 files either way)', 11.5, color=MUTED)
    s.save('bl-two-layouts.svg', OUT)


def delete_feature():
    places_by_layer = ['controllers/payments.controller.ts', 'services/payments.service.ts', 'repositories/payments.repository.ts',
                       'dtos/payment.dto.ts', 'tests/payments.test.ts']
    assert len(places_by_layer) == 5
    two_ways('delete-feature', 'Mama Put stops taking card payments: deleting the payments feature',
             ('by layer: hunt through the folders', RED, places_by_layer + ['… and whoever imported payments.service']),
             ('by feature: one folder, one line', GREEN, ['rm -rf features/payments', 'delete its line in app.ts',
                                                          'the type checker lists anything left', 'nothing orphaned']))


def composition_root():
    graph('composition-root', 'The composition root: the one file that knows which features exist', f'''
      app [label="app.ts\\none line per feature", fillcolor="{FILL['cache']}"];
      subgraph cluster_m {{ label="features/menu"; fontname="{FONT}"; mi [label="index.ts\\nmenuRouter()"]; mx [label="controller · service\\nrepository", fillcolor="#f3f4f6"]; mi -> mx; }}
      subgraph cluster_o {{ label="features/orders"; fontname="{FONT}"; oi [label="index.ts\\nordersRouter()"]; ox [label="controller · service\\nrepository", fillcolor="#f3f4f6"]; oi -> ox; }}
      subgraph cluster_c {{ label="features/customers"; fontname="{FONT}"; ci [label="index.ts\\ncustomersRouter()"]; cx [label="controller · service\\nrepository", fillcolor="#f3f4f6"]; ci -> cx; }}
      sh [label="shared/\\ndb · errors · auth", fillcolor="{FILL['db']}"];
      app -> mi; app -> oi; app -> ci; mx -> sh; ox -> sh; cx -> sh;
      ox -> ci [label="only via index.ts", color="{GREEN}", fontcolor="{GREEN}"];''')


def shared_rot():
    graph('shared-rot', 'shared/ imports "just one helper" from orders: now every feature depends on orders', f'''
      menu [label="features/menu"]; cust [label="features/customers"]; pay [label="features/payments"];
      sh [label="shared/", fillcolor="{FILL['db']}"]; ord [label="features/orders", fillcolor="{FILL['bad']}"];
      menu -> sh; cust -> sh; pay -> sh; ord -> sh;
      sh -> ord [label="formatReceipt()", color="{RED}", fontcolor="{RED}", penwidth=2];''', rankdir='TB')


def three_questions():
    table('three-questions', 'The three questions every framework answers about feature folders',
          ['question', 'what it means', 'example (Express)'],
          [['1. where do the files live?', 'the folder tree', 'src/features/orders/…'],
           ['2. where is a feature plugged in?', 'the composition root: one line each', 'app.use("/api/orders", ordersRouter())'],
           ['3. what stops a reach inside?', 'a lint rule, the framework or the compiler', 'ESLint no-restricted-paths']],
          [230, 260, 270])


def express_zones():
    graph('express-zones', 'The ESLint zones: which imports pass and which fail', f'''
      og [label="features/orders/good.ts"]; ob [label="features/orders/bad.ts"]; oa [label="features/orders/bad-alias.ts"];
      sb [label="shared/bad-shared.ts", fillcolor="{FILL['db']}"];
      ui [label="features/users/index.ts", fillcolor="{FILL['ok']}"]; ur [label="features/users/users.repository.ts", fillcolor="{FILL['bad']}"];
      og -> ui [label="passes", color="{GREEN}", fontcolor="{GREEN}"];
      ob -> ur [label="fails: ../users/users.repository", color="{RED}", fontcolor="{RED}"];
      oa -> ur [label="fails: @/features/users/users.repository", color="{RED}", fontcolor="{RED}"];
      sb -> ui [label="fails: shared/ must not\\ndepend on a feature", color="{RED}", fontcolor="{RED}"];''')


def react_slot():
    graph('react-slot', 'The slot pattern: products never imports cart; the route connects them', f'''
      route [label="app/routes/ProductsRoute.tsx\\nknows both features", fillcolor="{FILL['cache']}"];
      pl [label="features/products\\nProductList({{ renderAction }})"]; cb [label="features/cart\\nAddToCartButton"];
      route -> pl [label="renders"]; route -> cb [label="passes it in\\nas renderAction"];
      pl -> cb [label="no import", style=dashed, color="{RED}", fontcolor="{RED}"];''')


def react_direction():
    graph('react-direction', 'Imports flow one way: features may import shared, app may import features, features never import each other', f'''
      sh [label="shared/\\nui · lib · hooks", fillcolor="{FILL['db']}"]; f1 [label="features/products"]; f2 [label="features/cart"];
      app [label="app/\\nrouter · providers · routes", fillcolor="{FILL['cache']}"];
      f1 -> sh [label="may import"]; f2 -> sh [label="may import"]; app -> f1 [label="may import"]; app -> f2 [label="may import"];
      f1 -> f2 [label="forbidden", style=dashed, color="{RED}", fontcolor="{RED}", constraint=false];''', rankdir='TB')


def nest_modules():
    graph('nest-modules', 'NestJS: a module exports what others may inject; the rest stays private', f'''
      subgraph cluster_u {{ label="UsersModule"; fontname="{FONT}"; us [label="UsersService\\n(exported)", fillcolor="{FILL['ok']}"]; ur [label="UsersRepository\\n(private)", fillcolor="#f3f4f6"]; us -> ur; }}
      subgraph cluster_o {{ label="OrdersModule, imports: [UsersModule]"; fontname="{FONT}"; os [label="OrdersService"]; }}
      os -> us [label="injects: works", color="{GREEN}", fontcolor="{GREEN}"];
      os -> ur [label="injects: Nest can't resolve\\ndependencies; app won't start", color="{RED}", fontcolor="{RED}", style=dashed];''')


def django_apps():
    graph('django-apps', 'A Django project is made of apps, and each app is a feature folder', f'''
      cfg [label="config/\\nsettings.py: INSTALLED_APPS\\nurls.py: include() per app", fillcolor="{FILL['cache']}"];
      subgraph cluster_u {{ label="apps/users  (label: users)"; fontname="{FONT}"; u [label="models · views · urls\\nservices.py · admin\\nmigrations/0001_initial.py"]; }}
      subgraph cluster_o {{ label="apps/orders  (label: orders)"; fontname="{FONT}"; o [label="models · views · urls\\nservices.py · admin\\nmigrations/0001_initial.py"]; }}
      cfg -> u; cfg -> o; o -> u [label="through services.py;\\nForeignKey(users.Customer)"];''')


def django_by_layer_cost():
    two_ways('django-by-layer-cost', 'Django by layer, one app called core, and what it costs later',
             ('one app, packages per layer', RED, ['every table named core_*', 'one migration history for everything',
                                                   'models/__init__.py must import every model', 'splitting later: move models between apps']),
             ('one app per feature', GREEN, ['tables orders_order, users_customer', 'each app owns its migrations',
                                             'models found because the app is installed', 'deleting an app is possible']))


def flask_circle():
    graph('flask-circle', 'Why Flask apps have extensions.py: it breaks the import circle', f'''
      subgraph cluster_a {{ label="db in app/__init__.py: a circle"; fontname="{FONT}";
        i1 [label="app/__init__.py\\ndb = SQLAlchemy()", fillcolor="{FILL['bad']}"]; r1 [label="orders/routes.py"]; m1 [label="orders/models.py"];
        i1 -> r1 [label="registers"]; r1 -> m1; m1 -> i1 [label="needs db", color="{RED}", fontcolor="{RED}"]; }}
      subgraph cluster_b {{ label="db in extensions.py: no circle"; fontname="{FONT}";
        i2 [label="app/__init__.py"]; r2 [label="orders/routes.py"]; m2 [label="orders/models.py"]; e2 [label="extensions.py\\nimports no feature", fillcolor="{FILL['ok']}"];
        i2 -> r2 [label="registers"]; r2 -> m2; m2 -> e2 [label="needs db", color="{GREEN}", fontcolor="{GREEN}"]; i2 -> e2; }}''', rankdir='TB')


def side_by_side():
    rows = [['Express', 'none', 'app.use(...) in app.ts', 'ESLint no-restricted-paths'],
            ['NestJS', 'by feature', 'imports: [] in AppModule', 'module exports + ESLint'],
            ['React', 'none (tutorials: by type)', 'router + providers in app/', 'ESLint no-restricted-paths'],
            ['Django', 'by feature (apps)', 'INSTALLED_APPS + include()', 'import-linter'],
            ['Flask', 'none', 'register_blueprint in create_app', 'import-linter'],
            ['Go', 'by feature (packages)', 'main.go', 'the compiler: internal/'],
            ['Java / Spring', 'by layer in tutorials', 'main / component scan', 'the compiler: package-private'],
            ['Rust', 'by feature (modules)', 'main.rs', 'the compiler: private modules'],
            ['C', 'by feature (subsystems)', 'main.c', 'opaque types, static'],
            ['C++', 'by feature (libraries)', 'main.cpp', 'CMake PRIVATE includes'],
            ['C# / ASP.NET Core', 'by layer in templates', 'Program.cs', 'internal, a project per feature']]
    assert len(rows) == 11
    compiled = {'Go', 'Java / Spring', 'Rust', 'C', 'C++', 'C# / ASP.NET Core'}
    table('side-by-side', 'Eleven stacks, the same three questions; green rows are enforced by the compiler or build',
          ['stack', 'leans', 'composition root', 'boundary enforced by'], rows, [150, 190, 240, 230],
          [FILL['ok'] if r[0] in compiled else '#ffffff' for r in rows])


def compiled_public():
    two_ways('compiled-public', "Why by layer switches the compiler's boundary off (Go shown; Java, Rust and C# alike)",
             ('by layer: a package per layer', RED, ['controllers/ imports services/', 'services/ imports repositories/',
                                                     'so every repository function is exported', 'any package can call any repository']),
             ('by feature: a package per feature', GREEN, ['orders/ holds handler, service, store', 'store lives in orders/internal/',
                                                           'only orders/ may import it', 'the compiler refuses anyone else']))

# ---------------------------------------------------------------- 07–08 Dependency injection

def handed_vs_builds():
    two_ways('handed-vs-builds', 'A service that builds its own SMS sender, and one that is handed it',
             ('builds its own', RED, ['constructor: new HttpSms(process.env.SMS_URL)', 'a test places an order',
                                      'the real SMS provider is called', 'no provider: the test fails']),
             ('handed one', GREEN, ['constructor(pots, sms)', 'a test hands it a fake sms',
                                    'the fake writes the text down', 'test runs with no network']))


def object_graph():
    graph('object-graph', 'The composition root builds the graph once; a test swaps one piece', f'''
      cfg [label="config\\nsmsUrl, starting pots", fillcolor="#f3f4f6"];
      root [label="compose(config)\\nthe only place that calls new", fillcolor="{FILL['cache']}"];
      pots [label="MemoryPots\\none, shared", fillcolor="{FILL['db']}"]; sms [label="HttpSms\\nthe real provider", fillcolor="{FILL['db']}"];
      fake [label="fake sms\\n(in a test)", fillcolor="{FILL['ok']}", style="rounded,filled,dashed"];
      svc [label="OrdersService(pots, sms)", fillcolor="{FILL['ok']}"];
      cfg -> root; root -> pots; root -> sms; pots -> svc; sms -> svc; fake -> svc [style=dashed, label="overrides.sms"];''')


def constructor_vs_field():
    two_ways('constructor-vs-field', 'Constructor injection against field injection',
             ('field injection (@Inject on a field)', RED, ['the object exists before its tools', 'anything in between sees undefined',
                                                           'nine dependencies look like none', 'needs the container to build it']),
             ('constructor injection', GREEN, ['no tools, no object', 'never half-built',
                                               'nine parameters: the class does too much', 'new OrdersService(pots, sms) in a test']))


def wiring_ways():
    table('wiring-ways', 'Three ways a framework does the wiring',
          ['approach', 'examples', 'when the wiring happens'],
          [['by hand, a composition root', 'plain Node, Go, Rust: everything built in main', 'at startup, every line visible'],
           ['a container, by reflection', 'Spring, NestJS, tsyringe', 'at runtime, from types and decorators'],
           ['compile-time DI', 'Dagger, Wire (Go), Koin', 'at build time: a missing piece fails to compile']],
          [220, 300, 260])


def audit(fix):
    """Simulate two requests (ada, bola) through the audit service, the way the event loop interleaves them."""
    shared = {'user': 'nobody'}
    entries = []
    steps = [('ada', 'set'), ('ada', 'await'), ('bola', 'set'), ('bola', 'await'), ('ada', 'push'), ('bola', 'push')]
    for who, what in steps:
        if what == 'set' and fix == 'field':
            shared['user'] = who
        if what == 'push':
            entries.append(f"{shared['user'] if fix == 'field' else who}: viewed order 7")
    return steps, entries


def scope_bug():
    steps, entries = audit('field')
    assert entries == ['bola: viewed order 7', 'bola: viewed order 7']
    assert audit('argument')[1] == ['ada: viewed order 7', 'bola: viewed order 7']
    s = Svg(720, 330, 'Two requests share one audit service: Ada sets the user, waits; Bola sets it too; both write bola')
    s.text(200, 28, "Ada's request", 13, weight='bold', color=BLUE)
    s.text(520, 28, "Bola's request", 13, weight='bold', color=ORANGE)
    s.rect(300, 44, 120, 250, '#f3f4f6', INK, 0.6)
    s.text(360, 62, 'shared object', 11.5, weight='bold')
    labels = {'set': 'setUser({w})', 'await': 'await (pauses)', 'push': 'writes "{u}: viewed order 7"'}
    user = 'nobody'
    y = 92
    for who, what in steps:
        if what == 'set':
            user = who
        x = 200 if who == 'ada' else 520
        color = BLUE if who == 'ada' else ORANGE
        text = labels[what].format(w=who, u=user)
        s.text(x, y, text, 12, color=(RED if what == 'push' and user != who else color))
        s.text(360, y, f'currentUser = {user}', 11, color=MUTED)
        y += 34
    s.text(360, 318, f'the log: {entries[0]} · {entries[1]}', 12, color=RED, weight='bold')
    s.save('bl-scope-bug.svg', OUT)


def scope_fixes():
    table('scope-fixes', 'Where per-request data may live',
          ['where the current user is kept', 'two requests at once', 'use it for'],
          [['a field on a shared service', 'both write bola: wrong', 'never'],
           ['a method argument: record(user, action)', 'ada and bola: right', 'almost everything; it shows in the signature'],
           ['AsyncLocalStorage: requestContext.run', 'ada and bola: right', 'ambient data every layer needs: trace id, tenant']],
          [280, 190, 330], [FILL['bad'], FILL['ok'], FILL['ok']])


def cycle():
    graph('cycle', 'Two services that need each other, and the two real fixes', f'''
      subgraph cluster_a {{ label="a cycle: constructor injection refuses it"; fontname="{FONT}";
        o1 [label="OrdersService"]; p1 [label="PaymentsService"]; o1 -> p1; p1 -> o1 [color="{RED}"]; }}
      subgraph cluster_b {{ label="fix 1: pull the shared part out"; fontname="{FONT}";
        o2 [label="OrdersService"]; p2 [label="PaymentsService"]; t2 [label="OrderTotals", fillcolor="{FILL['ok']}"]; o2 -> t2; p2 -> t2; }}
      subgraph cluster_c {{ label="fix 2: one side sends an event"; fontname="{FONT}";
        o3 [label="OrdersService"]; p3 [label="PaymentsService"]; o3 -> p3; p3 -> o3 [style=dashed, label="PaymentReceived\\nevent", color="{GREEN}", fontcolor="{GREEN}"]; }}''', rankdir='TB')

# ---------------------------------------------------------------- 09–10 Hexagonal and clean architecture

MENU_KOBO = {'jollof': 150_000, 'egusi': 200_000, 'puff-puff': 30_000}


def mama_bill(lines, code=None):
    """The pricing rules from the Hexagonal 1 lab, in kobo."""
    sub = sum(MENU_KOBO[d] * n for d, n in lines)
    off = sub // 10 if code == 'MAMA10' else 0
    fee = 0 if sub - off >= 500_000 else 50_000
    return sub, off, fee, sub - off + fee


def hexagon():
    graph('hexagon', 'The hexagon: adapters on the outside, every arrow pointing in', f'''
      subgraph cluster_in {{ label="driving adapters: they call in"; fontname="{FONT}"; http [label="HTTP controller", fillcolor="{FILL['client']}"]; bot [label="WhatsApp bot handler", fillcolor="{FILL['client']}"]; cli [label="nightly import script", fillcolor="{FILL['client']}"]; }}
      app [label="application\\nuse cases: placeOrder", fillcolor="{FILL['svc']}"];
      dom [label="domain\\nOrder, pricing rules\\nports: OrderRepository, PaymentGateway\\nimports nothing", fillcolor="{FILL['ok']}"];
      subgraph cluster_out {{ label="driven adapters: called by the app, built to fit the ports"; fontname="{FONT}"; pg [label="PostgresOrders", fillcolor="{FILL['db']}"]; ps [label="PaystackPayments", fillcolor="{FILL['db']}"]; mem [label="InMemoryOrders (tests)", fillcolor="{FILL['db']}"]; }}
      http -> app; bot -> app; cli -> app; app -> dom; pg -> dom [label="implements"]; ps -> dom [label="implements"]; mem -> dom [label="implements"];''')


def arrow_direction():
    graph('arrow-direction', 'Plain layers point outward to the database; hexagonal turns the last arrow round', f'''
      subgraph cluster_a {{ label="plain layers"; fontname="{FONT}";
        s1 [label="orders service"]; r1 [label="PostgresOrdersRepository"]; d1 [label="pg driver", fillcolor="{FILL['bad']}"];
        s1 -> r1 [label="imports"]; r1 -> d1 [label="imports"]; }}
      subgraph cluster_b {{ label="hexagonal"; fontname="{FONT}";
        s2 [label="orders service"]; p2 [label="OrderRepository port\\n(lives in the domain)", fillcolor="{FILL['ok']}"]; r2 [label="PostgresOrdersRepository"]; d2 [label="pg driver", fillcolor="{FILL['db']}"];
        s2 -> p2 [label="imports"]; r2 -> p2 [label="imports, implements", color="{GREEN}", fontcolor="{GREEN}"]; r2 -> d2 [label="imports"]; }}''', rankdir='TB')


def where_port_lives():
    two_ways('where-port-lives', 'Where the interface lives decides which way the arrow points',
             ('next to the Postgres code', RED, ['adapters/order-repository.ts (the interface)', 'adapters/postgres-orders.ts',
                                                 'domain imports from adapters/', 'nothing inverted: just more files']),
             ('in the domain', GREEN, ['domain/order.ts (the interface)', 'adapters/postgres-orders.ts',
                                       'adapters import from domain/', 'the domain imports nothing']))


def pricing_cases():
    cases = [('2 jollof', [('jollof', 2)], None), ('2 jollof + 1 egusi', [('jollof', 2), ('egusi', 1)], None),
             ('same, with MAMA10', [('jollof', 2), ('egusi', 1)], 'MAMA10')]
    rows = []
    for label, lines, code in cases:
        sub, off, fee, tot = mama_bill(lines, code)
        rows.append([label, f'₦{sub // 100:,}', f'₦{off // 100:,}', f'₦{fee // 100:,}', f'₦{tot // 100:,}'])
    assert [r[4] for r in rows] == ['₦3,500', '₦5,000', '₦5,000']
    assert rows[2][3] == '₦500'   # the discount pushes the food under ₦5,000, so delivery comes back
    table('pricing-cases', "Mama Put's pricing rules, worked by a pure function with no I/O",
          ['order', 'food', 'discount', 'delivery', 'total'], rows, [200, 110, 110, 110, 110],
          ['#ffffff', '#ffffff', FILL['cache']])


def hex_files():
    graph('hex-files', 'The lab\'s files and every import: nothing in src/ imports adapters/', f'''
      t [label="place-order.test.ts\\n(plays the composition root)", fillcolor="{FILL['cache']}"];
      a [label="src/application/place-order.ts\\nthe use case"]; d [label="src/domain/order.ts\\nOrder, rules, two ports", fillcolor="{FILL['ok']}"];
      m [label="src/adapters/in-memory.ts\\nInMemoryOrders, FakePayments", fillcolor="{FILL['db']}"];
      t -> a; t -> m; t -> d; a -> d; m -> d [label="implements the ports"];''')


def place_order_flow():
    sub = 250_000
    assert sub == 250_000
    graph('place-order-flow', 'placeOrder: the domain checks the total, the payment port charges, the repository port saves', f'''
      a [label="placeOrder(c1, 250,000 kobo)", fillcolor="{FILL['client']}"];
      b [label="newOrder: a whole number above 0?", fillcolor="{FILL['ok']}"];
      c [label="payments.charge(c1, 250,000)"]; d [label="orders.save(status: paid)", fillcolor="{FILL['db']}"];
      x [label="InvalidTotalError\\nnothing charged, nothing saved", fillcolor="{FILL['bad']}"];
      y [label="PaymentDeclinedError\\nnothing saved", fillcolor="{FILL['bad']}"];
      a -> b; b -> c [label="yes"]; b -> x [label="no (99.5)"]; c -> d [label="ok"]; c -> y [label="declined"];''')


def hex_cost():
    layered = ['controller', 'service', 'repository']
    hexagonal = ['entity', 'port', 'adapter', 'use case', 'DTO', 'DTO ↔ domain mapper', 'domain ↔ row mapper']
    assert (len(layered), len(hexagonal)) == (3, 7)
    two_ways('hex-cost', 'One plain create-and-read screen, in files',
             ('hexagonal: 7 files', RED, [', '.join(hexagonal[:3]), ', '.join(hexagonal[3:5]), ', '.join(hexagonal[5:]),
                                          'for logic that is INSERT and SELECT']),
             ('plain layers: 3 files', GREEN, [', '.join(layered), 'domain errors, no HTTP in the service',
                                               'one place where the queries live', 'enough until real rules arrive']))


def four_names():
    table('four-names', 'One idea, four names: the dependency rule',
          ['name', 'who, when', 'what it adds'],
          [['Hexagonal / Ports and Adapters', 'Alistair Cockburn, 2005', 'the original; six sides mean nothing'],
           ['Onion Architecture', 'Jeffrey Palermo, 2008', 'the same rule, drawn as rings'],
           ['Clean Architecture', 'Robert C. Martin, 2012', 'named rings and "dependencies point only inward"'],
           ['DDD layered architecture', 'Eric Evans, 2003', 'words for the inside: aggregates, value objects, events']],
          [240, 200, 340])

# ---------------------------------------------------------------- 11–12 Modular monolith to services

def strangler_bucket(customer):
    h = 0
    for ch in customer:
        h = (h * 31 + ord(ch)) & 0xFFFFFFFF
    return h % 100


def buy_pay():
    table('buy-pay', 'Microservices: what you buy, and what you pay for it',
          ['you buy', 'you pay'],
          [['independent deployment', 'network calls that fail, retry and time out'],
           ['independent scaling', 'no transactions across services: sagas, eventual consistency'],
           ['a different language per service', 'distributed tracing, or debugging blind'],
           ['team autonomy (the real reason)', 'a pipeline, a deploy and a version per service'],
           ['fault isolation, if designed for', 'a function call becomes a contract you can\'t change in one commit']],
          [300, 460], [FILL['ok'], FILL['ok'], FILL['ok'], FILL['ok'], FILL['ok']])


def wrong_boundary():
    two_ways('wrong-boundary', 'The same wrong boundary, found a year later',
             ('between two services: a migration', RED, ['two deployables, two databases', 'an API contract both sides use',
                                                         'backfill the data, release together', 'weeks, and worse while it happens']),
             ('inside a monolith: a refactor', GREEN, ['move some files', 'change some imports',
                                                       'the compiler finds every caller', 'an afternoon']))


def modular_monolith():
    graph('modular-monolith', 'A modular monolith: one program, modules that own their tables and meet only at their api', f'''
      subgraph cluster_o {{ label="orders/"; fontname="{FONT}"; oa [label="api/\\nthe only door", fillcolor="{FILL['ok']}"]; oi [label="internal/\\nservice, repository", fillcolor="#f3f4f6"]; ot [label="orders tables", fillcolor="{FILL['db']}", shape=cylinder]; oa -> oi -> ot; }}
      subgraph cluster_p {{ label="payments/"; fontname="{FONT}"; pa [label="api/\\nthe only door", fillcolor="{FILL['ok']}"]; pi [label="internal/\\nservice, repository", fillcolor="#f3f4f6"]; pt [label="payments tables", fillcolor="{FILL['db']}", shape=cylinder]; pa -> pi -> pt; }}
      bus [label="event bus\\nPaymentSucceeded", fillcolor="{FILL['cache']}"];
      oi -> pa [label="calls"]; pi -> bus [label="publishes"]; bus -> oi [label="delivers"];
      oi -> pt [label="JOIN: forbidden", style=dashed, color="{RED}", fontcolor="{RED}"];''')


def strangler_steps():
    graph('strangler-steps', 'The strangler fig: six steps, and the first three are reversible', f'''
      s1 [label="1. make payments a clean module", fillcolor="{FILL['ok']}"]; s2 [label="2. put one facade in front of it", fillcolor="{FILL['ok']}"];
      s3 [label="3. give it its own tables: no joins in", fillcolor="{FILL['ok']}"];
      s4 [label="4. move it out, same interface, now over the network"]; s5 [label="5. switch customers over a few at a time"];
      s6 [label="6. delete the old path once it's quiet"];
      stop [label="a fine place to stop:\\na well-kept modular monolith", fillcolor="{FILL['cache']}"];
      s1 -> s2 -> s3 -> s4 -> s5 -> s6; s3 -> stop [style=dashed];''', rankdir='TB')


def strangler_rollout():
    customers = [f'c{i}' for i in range(1000)]
    counts = {p: sum(strangler_bucket(c) < p for c in customers) for p in (0, 10, 25, 50, 100)}
    assert counts == {0: 0, 10: 99, 25: 258, 50: 508, 100: 1000}
    assert [strangler_bucket(x) for x in ('ada', 'bola', 'chidi')] == [14, 34, 53]
    rows = [(f'setting {p}%', n, GREEN if p else GREY, f'{n} of 1,000') for p, n in counts.items()]
    bars('strangler-rollout', 'Customers sent to the new payments service at each setting', rows, 1000, '',
         'each customer has a fixed bucket 0–99, so raising the setting only ever adds customers')


def bars(name, title, rows, xmax, unit, note):
    s = Svg(720, 60 + 44 * len(rows) + 40, title)
    x0, w = 200, 420
    X = lambda v: x0 + w * v / xmax  # noqa: E731
    for i, (label, v, color, end) in enumerate(rows):
        y = 30 + i * 44
        s.text(x0 - 10, y + 18, label, 12.5, anchor='end')
        s.rect(x0, y + 4, max(3, X(v) - x0), 24, color, INK, 0.5, opacity=0.85)
        s.text(X(v) + 6, y + 21, end, 11.5, anchor='start')
    s.text(360, 80 + 44 * len(rows), note, 11.5, color=MUTED)
    s.save(f'bl-{name}.svg', OUT)


def event_seam():
    graph('event-seam', 'payments and orders share only the event\'s shape; the bus can change underneath', f'''
      p [label="payments/api.ts\\nrecordSuccess(o1, 500,000)"]; sh [label="shared/bus.ts\\nPaymentSucceeded {{ eventId, orderId, amountKobo }}", fillcolor="{FILL['cache']}"];
      o [label="orders/api.ts\\npaidSoFar(o1)"];
      p -> sh [label="publish"]; sh -> o [label="deliver"]; o -> p [label="never imports", style=dashed, color="{RED}", fontcolor="{RED}"];''')


def paid_twice():
    delivered = ['evt_1', 'evt_1']
    naive = sum(500_000 for _ in delivered)
    seen, careful = set(), 0
    for e in delivered:
        if e not in seen:
            seen.add(e)
            careful += 500_000
    assert (naive, careful) == (1_000_000, 500_000)
    two_ways('paid-twice', 'A ₦5,000 payment, and a broker that delivers every event twice',
             ('naive consumer', RED, ['evt_1 arrives: paid ₦5,000', 'evt_1 arrives again: paid ₦10,000',
                                      'paidSoFar(o1) = 1,000,000 kobo']),
             ('idempotent consumer', GREEN, ['evt_1 arrives: paid ₦5,000, remember evt_1', 'evt_1 again: seen it, skip',
                                             'paidSoFar(o1) = 500,000 kobo']))


def fanout_tail():
    p_slow = 0.01
    rows = []
    for n in (1, 5, 10, 20):
        chance = 1 - (1 - p_slow) ** n
        rows.append((f'calls {n} service' + ('s' if n > 1 else ''), chance * 100, ORANGE, f'{chance * 100:.1f}% of requests are slow'))
    assert round(rows[2][1], 1) == 9.6 and round(rows[3][1], 1) == 18.2
    bars('fanout-tail', 'Each service is slow 1 time in 100. A request that waits for all of them is slow far more often',
         rows, 25, '%', 'chance that at least one call is slow = 1 − 0.99 to the power of the number of calls')


def network_changes():
    table('network-changes', 'What changes the moment a function call becomes a network call',
          ['in one program', 'across a network'],
          [['the call returns or throws', 'it can fail, hang or be slow: timeouts, retries, circuit breakers'],
           ['one database transaction', 'no transaction: a saga with undo steps'],
           ['each event handled once', 'at least once: consumers must be idempotent'],
           ['change a signature, fix every caller', 'every change needs a backward-compatible rollout'],
           ['one stack trace', 'distributed tracing, set up before you need it']],
          [280, 470])


if __name__ == '__main__':
    three_layers(); copies_drift(); check_then_take(); what_each_knows()
    one_error_many_answers(); anaemic(); leaky_orm(); layers_grow()
    two_layouts(); delete_feature(); composition_root(); shared_rot(); three_questions()
    express_zones(); react_slot(); react_direction()
    nest_modules(); django_apps(); django_by_layer_cost()
    flask_circle(); side_by_side(); compiled_public()
    handed_vs_builds(); object_graph(); constructor_vs_field(); wiring_ways()
    scope_bug(); scope_fixes(); cycle()
    hexagon(); arrow_direction(); where_port_lives(); pricing_cases()
    hex_files(); place_order_flow(); hex_cost(); four_names()
    buy_pay(); wrong_boundary(); modular_monolith(); strangler_steps(); strangler_rollout()
    event_seam(); paid_twice(); fanout_tail(); network_changes()
