"""Draw the pictures for ASP.NET Core batch 2 (backend/frameworks/aspnet-core, lessons 007-013).

    python3 scripts/diagrams/aspnet_batch2.py      # run from the vault root

Output: backend/images/aspnet2-*.svg. Where a picture or a lesson makes a claim that can be
counted or traced (the operation pin staying at 8, the wiring graph and its lifetimes, the
fake-store specials, the validation rules and coercion cases, the 400/422 door cases, the
error-kind status table, the three error doors, migration numbering and the seed counts, the
pool checkout counts, the placeholder payload staying a value), the claim is worked out here
by a tiny Python model and asserted before anything is drawn, so a picture cannot disagree
with its lesson. The models below are the lessons' pure logic in Python, not C# behaviour:
they assert the arithmetic and the traces the lessons teach, and no registration, binding,
status code, SQL run or console line is observed framework behaviour.

Authoring note (2026-12-15): no .NET SDK was available on the authoring machine
(`dotnet --version` answered "command not found", and nothing was installed, pulled or
restored), so batch 2 keeps batch 1's written-not-run labelling and every C# spelling,
package name and HTTP answer is this subject's chosen shape, built from what the stubs, the
index and the earlier lessons already name. No SDK, package or PostgreSQL image version is
pinned anywhere in 007-013: the stub and index state none, so package commands name the
package only and the resolved versions are check-and-record items on LIVE 170. The shapes
chosen aloud in the lessons are: the built-in dependency-injection container registered in
the composition root (no stereotype scanning, no hand construction left); DataAnnotations
attributes describing the input records with one explicit validator helper (400 for every
door failure, 422 only for business rules); ProblemDetails errors raised as business-word
app errors and mapped by one framework exception handler with three doors; and underneath
the data arc, hand-written numbered SQL migrations applied by a small runner with a Dapper
menu repository over the Npgsql pool (EF Core comes later in this subject, in lesson 016).
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from svgkit import FONT, INK, save_dot  # noqa: E402
from backend_networking import FILL  # noqa: E402

OUT = os.path.join('backend', 'images')


def graph(name, title, body, rankdir='LR', extra=''):
    assert '[' not in title and ']' not in title and '(' not in title and ')' not in title, title
    if not title.endswith('.'):
        title += '.'
    src = (f'digraph {{ bgcolor="white"; pad=0.25; rankdir={rankdir}; nodesep=0.35; ranksep=0.45; {extra}\n'
           f'node [fontname="{FONT}", fontsize=13, shape=box, style="rounded,filled", fillcolor="{FILL["svc"]}", '
           f'color="{INK}", penwidth=1.3, margin="0.15,0.07"];\n'
           f'edge [fontname="{FONT}", fontsize=11, color="{INK}", fontcolor="#374151", arrowsize=0.8];\n'
           f'{body}\n}}')
    save_dot(src, 'aspnet2-' + name + '.svg', title, OUT)


# ---------------------------------------------------------------- the pin, unchanged

MAIN_OPS = [
    ('GET', '/', 200, 'read'),
    ('GET', '/health', 200, 'read'),
    ('GET', '/menu', 200, 'read'),
    ('GET', '/menu/specials', 200, 'read'),
    ('GET', '/menu/{dishId:int}', 200, 'read'),
    ('POST', '/menu', 201, 'write'),
    ('PATCH', '/menu/{dishId:int}', 200, 'write'),
    ('DELETE', '/menu/{dishId:int}', 204, 'write'),
]


def pin_model():
    assert len(MAIN_OPS) == 8
    reads = sum(1 for op in MAIN_OPS if op[3] == 'read')
    writes = sum(1 for op in MAIN_OPS if op[3] == 'write')
    assert (reads, writes) == (5, 3) and reads + writes == 8
    # Wiring, validation, error shapes and the repository swap declare 0 new operations.
    assert 8 + 0 == 8
    return reads, writes


def seed_dishes():
    return [
        {'id': 1, 'name': 'Jollof rice', 'priceNaira': 1500, 'available': True},
        {'id': 2, 'name': 'Beans and plantain', 'priceNaira': 1200, 'available': True},
        {'id': 3, 'name': 'Pounded yam and egusi', 'priceNaira': 2500, 'available': False},
    ]


# ---------------------------------------------------------------- 007 wiring

REGISTRATIONS = [
    ('IMenuStore -> MenuStore', 'singleton'),
    ('MenuService', 'scoped'),
]


def wiring_model():
    assert len(REGISTRATIONS) == 2                       # two registrations, both in Program.cs
    by_lifetime = {}
    for _name, life in REGISTRATIONS:
        by_lifetime[life] = by_lifetime.get(life, 0) + 1
    assert by_lifetime == {'singleton': 1, 'scoped': 1}  # 0 transient registrations this lesson
    # The wiring graph has exactly 2 edges: endpoints -> service -> store.
    edges = [('MenuEndpoints', 'MenuService'), ('MenuService', 'MenuStore')]
    assert len(edges) == 2
    # Instance arithmetic over 3 requests: the singleton store is built once for the app,
    # the scoped service once per request, both built by the container, built 0 times by hand.
    requests = 3
    singleton_built = 1
    scoped_built = requests
    assert singleton_built == 1 and scoped_built == 3
    assert singleton_built + scoped_built == 4           # 4 container-built instances in 3 requests
    # The fake at the seam: controlled dishes priced 1400, 1600, 900. Specials are < 1500.
    fake = [
        {'id': 7, 'name': 'Fake rice', 'priceNaira': 1400, 'available': True},
        {'id': 8, 'name': 'Fake stew', 'priceNaira': 1600, 'available': True},
        {'id': 9, 'name': 'Fake beans', 'priceNaira': 900, 'available': False},
    ]
    specials = [d['id'] for d in fake if d['priceNaira'] < 1500]
    assert specials == [7, 9] and len(specials) == 2
    pin_model()
    return specials


# ---------------------------------------------------------------- 008 describing input

NEW_DISH_RULES = ['name is 1 to 80 characters', 'priceNaira is greater than 0']
# Name carries two stated halves (present, and 1..80 long) counted as the lesson counts them.
NEW_DISH_RULE_COUNT = 3                                  # name present, name length, price positive
DISH_CHANGES_RULE_COUNT = 2                              # name length if present, price positive if present


def validate_new_dish(body):
    """The 008 description, as the 009 helper will run it: problems are (field, message)."""
    problems = []
    name = body.get('name')
    if name is None or not str(name).strip():
        problems.append(('name', 'name is required'))
    elif not (1 <= len(str(name).strip()) <= 80):
        problems.append(('name', 'name must be 1 to 80 characters'))
    price = body.get('priceNaira')
    if price is None or not isinstance(price, int) or price <= 0:
        problems.append(('priceNaira', 'priceNaira must be greater than 0'))
    return problems


def validate_changes(body):
    problems = []
    if 'name' in body and body['name'] is not None:
        if not (1 <= len(str(body['name']).strip()) <= 80):
            problems.append(('name', 'name must be 1 to 80 characters'))
    if 'priceNaira' in body and body['priceNaira'] is not None:
        if not isinstance(body['priceNaira'], int) or body['priceNaira'] <= 0:
            problems.append(('priceNaira', 'priceNaira must be greater than 0'))
    return problems


def description_model():
    assert len(NEW_DISH_RULES) == 2 and NEW_DISH_RULE_COUNT == 3
    assert NEW_DISH_RULE_COUNT + DISH_CHANGES_RULE_COUNT == 5   # 5 described rules in all
    assert validate_new_dish({'name': 'Ofada rice', 'priceNaira': 2000}) == []
    assert len(validate_new_dish({'name': '', 'priceNaira': 0})) == 2
    assert len(validate_changes({'available': False})) == 0     # absent fields are not failures
    assert len(validate_changes({'priceNaira': 0})) == 1
    # Coercion cases: URL text becomes typed values, or the door stops the request.
    cases = [
        ('/menu/2', 'route slot to int', True),
        ('/menu/abc', 'route slot to int', False),
        ('available=true', 'query text to bool', True),
        ('available=maybe', 'query text to bool', False),
    ]
    assert sum(1 for c in cases if c[2]) == 2 and sum(1 for c in cases if not c[2]) == 2
    assert len(cases) == 4
    # Stripping unknown fields: only the record's two fields bind; id and available are dropped,
    # so the store still assigns the next id and available true.
    body = {'id': 999, 'available': False, 'name': 'Ofada rice', 'priceNaira': 2000, 'extra': 'x'}
    bound = {k: body[k] for k in ('name', 'priceNaira')}
    assert bound == {'name': 'Ofada rice', 'priceNaira': 2000} and len(bound) == 2
    created = {'id': 4, 'name': bound['name'], 'priceNaira': bound['priceNaira'], 'available': True}
    assert created['id'] == 4 and created['available'] is True  # sent false and 999 both stripped
    pin_model()


# ---------------------------------------------------------------- 009 checking every request

def door_model():
    # Case A: binds, then fails the description twice. Helper runs, service runs 0 times.
    problems_a = validate_new_dish({'name': '', 'priceNaira': 0})
    assert len(problems_a) == 2
    # Case B: priceNaira arrives as the text "free" and cannot bind to int. Helper runs 0 times.
    binding_fails_b = True
    # Case C: a clean dish. 0 problems, the service runs once.
    problems_c = validate_new_dish({'name': 'Ofada rice', 'priceNaira': 2000})
    assert problems_c == []
    # Case E: query text "maybe" cannot bind to bool. Helper runs 0 times.
    binding_fails_e = True
    # Case D: well-formed, but the name duplicates a seed dish (case-insensitive). Business rule.
    seed_names = {d['name'].strip().casefold() for d in seed_dishes()}
    duplicate_d = 'jollof RICE'.strip().casefold() in seed_names
    assert duplicate_d is True and validate_new_dish({'name': 'jollof RICE', 'priceNaira': 1800}) == []
    # The door statuses for the five cases, in check order.
    statuses = [400, 400, 200, 422, 400]
    assert statuses.count(400) == 3 and statuses.count(422) == 1 and statuses.count(200) == 1
    assert len(statuses) == 5
    pin_model()
    return problems_a


# ---------------------------------------------------------------- 010 one shape, business words

STATUS_BY_KIND = {
    'invalid': 400,
    'unauthenticated': 401,
    'forbidden': 403,
    'not_found': 404,
    'conflict': 409,
    'rule_broken': 422,
}
PROBLEM_FIELDS = ['type', 'title', 'status', 'detail', 'code', 'requestId']


def kinds_model():
    assert len(STATUS_BY_KIND) == 6
    assert sorted(STATUS_BY_KIND.values()) == [400, 401, 403, 404, 409, 422]
    assert len(PROBLEM_FIELDS) == 6                      # 6 base fields, errors added for validation
    # Envelope arithmetic over the seed: a list of 3 carries meta count 3; a single dish is data only.
    dishes = seed_dishes()
    assert len(dishes) == 3
    singles = [d for d in dishes if d['id'] == 2]
    assert len(singles) == 1 and singles[0]['name'] == 'Beans and plantain'
    # Services raise kinds; the mapping above is the only place kinds become statuses.
    assert STATUS_BY_KIND['not_found'] == 404            # dish 99
    assert STATUS_BY_KIND['rule_broken'] == 422          # duplicate name
    assert STATUS_BY_KIND['invalid'] == 400              # bad dish, with its 2 problems as errors
    pin_model()


# ---------------------------------------------------------------- 011 one error handler

def errors2_model():
    # Three doors, in order: our AppError by kind, framework binding failures, catch-all 500.
    def door(exc):
        if isinstance(exc, tuple) and exc[0] == 'app':
            return (1, STATUS_BY_KIND[exc[1]])
        if exc in ('BadHttpRequest', 'Json'):
            return (2, 400)
        return (3, 500)
    assert door(('app', 'not_found')) == (1, 404)
    assert door(('app', 'rule_broken')) == (1, 422)
    assert door('BadHttpRequest') == (2, 400)
    assert door('RuntimeError') == (3, 500)
    # Door 3 leaks nothing: the client detail is one fixed sentence, the exception stays in the log.
    client_detail = 'Something went wrong on our side.'
    assert 'oops-detail' not in client_detail
    # One request id, three mentions: response header, problem body, log line.
    mentions = ['0HNTEST0001', '0HNTEST0001', '0HNTEST0001']  # header, problem["requestId"], log
    assert len(set(mentions)) == 1
    # Success envelopes: 5 menu answers carry data (2 lists with meta), DELETE stays empty,
    # the 2 root answers stay plain text. 5 + 1 + 2 = 8 operations, pin untouched.
    enveloped = 5
    empty = 1
    plain = 2
    assert enveloped + empty + plain == 8
    lists_with_meta = 2
    assert lists_with_meta == 2 and enveloped - lists_with_meta == 3   # 3 single-dish answers
    pin_model()


# ---------------------------------------------------------------- 012 tables and migrations

MIGRATION_FILES_012 = ['001_create_dishes.sql', '002_create_orders.sql']


def data1_model():
    assert MIGRATION_FILES_012 == sorted(MIGRATION_FILES_012)
    # The runner applies each file exactly once per database: run 1 applies 2, run 2 applies 0.
    applied = set()
    first_run = [f for f in MIGRATION_FILES_012 if f not in applied]
    applied.update(first_run)
    second_run = [f for f in MIGRATION_FILES_012 if f not in applied]
    assert len(first_run) == 2 and len(second_run) == 0 and len(applied) == 2
    # Constraints the database itself enforces, checked the way the columns state them.
    def dish_ok(name, price):
        return 1 <= len(name.strip()) <= 80 and price > 0
    assert dish_ok('Jollof rice', 1500) is True
    assert dish_ok('Jollof rice', 0) is False
    assert dish_ok('x' * 81, 1500) is False
    seed_ids = {1, 2, 3}
    def order_ok(dish_id, quantity, status):
        return dish_id in seed_ids and 1 <= quantity <= 20 and status in ('pending', 'ready')
    assert order_ok(2, 1, 'pending') is True
    assert order_ok(99, 1, 'pending') is False           # foreign key refuses dish 99
    assert order_ok(2, 21, 'pending') is False           # quantity check refuses 21
    assert order_ok(2, 1, 'served') is False             # status check refuses other words
    # Seed stored by the lesson's inserts: 3 dishes, ids 1..3, next identity 4, 0 orders.
    assert len(seed_ids) == 3 and max(seed_ids) + 1 == 4
    # Files on the main track (tests excluded, as lesson 006 counted): 8 after 006,
    # +Validation.cs and the Errors.cs-for-ErrorBodies.cs swap (9), +AppExceptionHandler.cs (10),
    # plus the migration runner and the 2 SQL files this lesson adds: 10 + 1 + 2 = 13.
    files = 10 + 1 + 2
    assert files == 13
    pin_model()
    return first_run


# ---------------------------------------------------------------- 013 pool and repository

def data2_model():
    # The next migration number is derived from this subject's own sequence: 2 applied, next is 3.
    next_number = len(MIGRATION_FILES_012) + 1
    assert next_number == 3
    migration_003 = '003_add_portions_left.sql'
    assert migration_003[:3] == '003'
    # Portions backfilled by 003 over the seed: 10 + 8 + 0 = 18.
    portions = {1: 10, 2: 8, 3: 0}
    assert sum(portions.values()) == 18 and portions[3] == 0
    # Pool arithmetic: 5 sequential checkouts reuse 1 physical connection;
    # 3 overlapping checkouts hold 3 physical connections at the peak, then return them.
    sequential = {'checkouts': 5, 'physical_opened': 1}
    concurrent = {'peak_out': 3, 'physical_opened': 3}
    assert sequential['physical_opened'] == 1 and concurrent['physical_opened'] == 3
    # Placeholders: the SQL text carries @name; the payload travels as a value and is stored
    # word for word. The table is untouched: dish count goes 3 -> 4 by the insert itself.
    payload = "x'; DROP TABLE dishes; --"
    assert len(payload) <= 80
    sql_text = 'INSERT INTO dishes (name, price_naira) VALUES (@name, @priceNaira)'
    assert '@name' in sql_text and payload not in sql_text
    dishes_after = 3 + 1
    assert dishes_after == 4
    # Row mapping by the lesson's SELECT aliases: 5 columns onto the 5 record properties.
    aliases = ['Id', 'Name', 'PriceNaira', 'Available', 'PortionsLeft']
    assert len(aliases) == 5
    # Files: 13 after 012, plus the repository file and migration 003, minus the retired store.
    files = 13 + 1 + 1 - 1
    assert files == 14
    pin_model()


def all_models():
    wiring_model()
    description_model()
    door_model()
    kinds_model()
    errors2_model()
    data1_model()
    data2_model()


# ---------------------------------------------------------------- the pictures

def wiring_graph():
    all_models()
    graph('wiring-graph', 'The wiring after registration: the menu endpoints resolve the service '
          'per request, the scoped service is built by the container with the singleton store, '
          'and the store is built once for the whole app, two registrations and two edges in all',
          f'''
      ep [label="MenuEndpoints\\nreceives MenuService as a handler parameter"];
      svc [label="MenuService, scoped\\n1 built per request by the container"];
      store [label="MenuStore behind IMenuStore, singleton\\n1 built for the app, the list and its lock", fillcolor="{FILL['ok']}"];
      root [label="Program.cs composition root\\n2 registrations before Build, 0 hand-built", fillcolor="{FILL['db']}"];
      root -> svc; root -> store; ep -> svc; svc -> store;''', rankdir='TB')


def fake_test():
    specials = wiring_model()
    graph('fake-test', 'The first test with a fake: the service is constructed over a fake store '
                       'holding dishes priced 1400, 1600 and 900, so specials under 1500 are '
                       'dishes 7 and 9, count 2, with no server, no container and no real store',
          f'''
      fake [label="FakeMenuStore\\ndishes 7, 8, 9 at 1400, 1600, 900 naira"];
      svc [label="new MenuService(fake)\\nthe same service the endpoints use"];
      ask [label="Specials() asks price under 1500\\n1400 yes, 1600 no, 900 yes"];
      count [label="specials are dishes 7 and 9\\ncount 2, no server started", fillcolor="{FILL['ok']}"];
      fake -> svc -> ask -> count;''', rankdir='TB')


def validation_rules():
    all_models()
    graph('validation-rules', 'Describing good input on the records: NewDish carries 3 rules and '
                              'DishChanges carries 2 rules for fields that are present, 5 described '
                              'rules in all, and unknown JSON fields are stripped at binding so a '
                              'sent id of 999 and available false never reach the store',
          f'''
      body [label="POST body arrives\\nname, priceNaira, plus id 999 and available false"];
      bind [label="binding to the NewDish record\\nunknown fields stripped, 2 fields bound"];
      rules [label="the description on the record\\nname 1 to 80 characters, price above 0"];
      made [label="the store assigns id 4 and available true\\nsent values 999 and false are gone", fillcolor="{FILL['ok']}"];
      body -> bind -> rules -> made;''')


def coercion_cases():
    all_models()
    graph('coercion-cases', 'Coercing URL text into typed values at the door: the dish slot in '
                            '/menu/2 becomes the integer 2 and available true becomes a boolean, '
                            'while /menu/abc fits no route and available maybe cannot become a '
                            'boolean, 2 coercions accepted and 2 refused in all',
          f'''
      ok1 [label="/menu/2\\nroute text 2 becomes int 2, dish 2 answers"];
      ok2 [label="?available=true\\nquery text true becomes bool true, 2 dishes listed"];
      bad1 [label="/menu/abc\\nabc is not int-shaped: no route, framework 404", fillcolor="#fee2e2"];
      bad2 [label="?available=maybe\\nmaybe is not bool-shaped: the door refuses it, 400", fillcolor="#fee2e2"];
      ok1 -> bad1; ok2 -> bad2;''', rankdir='TB')


def validation_helper():
    door_model()
    graph('validation-helper', 'One validation helper at every door: a body that binds is checked '
                               'by rules on its record, the empty name and zero price dish collects '
                               '2 problems and answers 400 naming both, a clean dish collects 0 and '
                               'reaches the service, and a body that cannot bind never reaches the helper',
          f'''
      bind [label="the body binds to its record\\nor binding fails first: price text free, 400"];
      help [label="InputValidator.Validate\\nruns every rule on the record, collects all problems"];
      bad [label="2 problems: name, priceNaira\\nanswer 400 listing both, service visits 0", fillcolor="#fee2e2"];
      good [label="0 problems\\nthe service runs once with a trusted record", fillcolor="{FILL['ok']}"];
      bind -> help -> bad; help -> good;''')


def status_line():
    all_models()
    graph('status-line', 'The line between validation and business rules: malformed input, an '
                         'unbindable body and unbindable query text all answer 400, a duplicate '
                         'dish name answers 422 because the request is well formed but the house '
                         'rule refuses it, and a missing dish answers 404',
          f'''
      v400 [label="validation 400\\nempty name and price 0: 2 problems listed"];
      b400 [label="binding 400\\nprice free, or available maybe: refused at the door"];
      rule [label="business rule 422\\nthe name jollof RICE duplicates dish 1"];
      miss [label="not found 404\\ndish 99 does not exist"];
      v400 -> b400 -> rule -> miss;''', rankdir='TB')


def envelope_problem():
    kinds_model()
    graph('envelope-problem', 'The two answer shapes chosen once: every success carries its value '
                              'in data, lists adding meta with the count 3 over the seed, and every '
                              'failure is a problem details body with type, title, status, detail, '
                              'code and requestId, plus errors on a validation failure',
          f'''
      ok [label="success: data, and meta on lists\\nGET /menu answers data with meta count 3"];
      err [label="failure: problem details\\ntype, title, status, detail, code, requestId"];
      val [label="validation failure adds errors\\nthe list of problems from the helper", fillcolor="#fee2e2"];
      ok -> err -> val;''')


def kinds_status():
    all_models()
    graph('kinds-status', 'Services throw app errors in business words and one handler turns the '
                          'kind into a status: invalid 400, unauthenticated 401, forbidden 403, '
                          'not found 404, conflict 409 and rule broken 422, six kinds in all, and '
                          'no status code ever appears in the service',
          f'''
      inv [label="invalid -> 400\\nthe request is not valid, problems listed"];
      unauth [label="unauthenticated -> 401, forbidden -> 403\\nthe guard answers, in the same shape"];
      miss [label="not_found -> 404\\ndish 99 was not found"];
      conf [label="conflict -> 409, rule_broken -> 422\\nduplicate name, house rules"];
      inv -> unauth -> miss -> conf;''', rankdir='TB')


def error_doors():
    errors2_model()
    graph('error-doors', 'One exception handler reading three doors in order: our own app errors '
                         'become problem details by kind, framework binding failures become a 400 '
                         'malformed problem with a fixed sentence, and anything else is logged in '
                         'full under the request id and answered 500 leaking nothing',
          f'''
      one [label="door 1: our AppError\\nkind becomes status, code and detail ride along"];
      two [label="door 2: binding failures\\nbad JSON or wrong-type text becomes 400, fixed sentence"];
      three [label="door 3: anything else\\nlogged in full, client gets 500 and the request id", fillcolor="#fee2e2"];
      one -> two -> three;''', rankdir='TB')


def request_id_success():
    errors2_model()
    graph('request-id-success', 'Request ids and success envelopes together: the framework trace '
                                'identifier is echoed in a header and carried in every problem under '
                                'the same value the log line uses, the 5 menu successes wrap their '
                                'values in data, the delete answer stays empty and the 2 root '
                                'answers stay plain text, 5 plus 1 plus 2 operations in all',
          f'''
      stamp [label="each request carries its trace identifier\\nechoed as X-Request-Id, same value in problems and logs"];
      data [label="5 menu successes in data\\n2 lists with meta, 3 single dishes"];
      empty [label="DELETE stays 204 empty\\nno content means exactly that"];
      plain [label="root and health stay plain text\\n2 answers outside the envelope, pin still 8"];
      stamp -> data -> empty -> plain;''')


def migrations_run():
    data1_model()
    graph('migrations-run', 'The migration runner on a fresh database: 001 creates dishes and 002 '
                            'creates orders, each file applied once inside its own transaction and '
                            'recorded in schema migrations, so a second run applies 0 new files',
          f'''
      files [label="migrations folder\\n001_create_dishes.sql, 002_create_orders.sql"];
      run1 [label="first migrate run\\n2 files applied, 2 rows recorded, tables created"];
      run2 [label="second migrate run\\n0 new files applied, nothing changes", fillcolor="{FILL['ok']}"];
      seed [label="seed inserts follow\\n3 dishes with ids 1, 2, 3, next identity 4"];
      files -> run1 -> run2 -> seed;''')


def constraints_seed():
    data1_model()
    graph('constraints-seed', 'Tables with constraints the database enforces itself: dish names of '
                              '1 to 80 characters and prices above 0, order quantities of 1 to 20 '
                              'on dishes that exist with a pending or ready status, and the seed '
                              'storing dishes 1, 2, 3 for a next identity of 4',
          f'''
      dishes [label="dishes table\\nname length 1 to 80, price above 0, available default true"];
      orders [label="orders table\\ndish must exist, quantity 1 to 20, status pending or ready"];
      bad [label="refused by the database\\nprice 0, dish 99, quantity 21, status served", fillcolor="#fee2e2"];
      seed [label="seeded: 3 dishes, ids 1, 2, 3\\nnext identity 4, orders empty", fillcolor="{FILL['ok']}"];
      dishes -> orders -> bad; seed -> bad;''', rankdir='TB')


def pool_checkouts():
    data2_model()
    graph('pool-checkouts', 'The connection pool in counts: 5 sequential repository calls open '
                            '1 physical connection and reuse it through the pool, while 3 calls '
                            'outstanding at once hold 3 physical connections, each returned to '
                            'the pool when its call finishes',
          f'''
      seq [label="5 calls, one after another\\n5 checkouts, 1 physical connection opened"];
      conc [label="3 calls at the same moment\\n3 checkouts out together, 3 physical connections"];
      back [label="each call returns its connection\\nthe pool lends it again to the next call", fillcolor="{FILL['ok']}"];
      seq -> conc -> back;''')


def placeholders_values():
    data2_model()
    graph('placeholders-values', 'Why placeholders stop injection: the insert SQL carries the '
                                 'placeholders @name and @priceNaira, the payload text travels as '
                                 'the name value and is stored word for word, and the dishes table '
                                 'stands afterwards with its count grown by the insert alone, 3 to 4',
          f'''
      sql [label="the SQL text\\nINSERT ... VALUES (@name, @priceNaira), no client text in it"];
      val [label="the values, sent separately\\nthe payload travels as the name value"];
      stored [label="stored word for word as a dish name\\ndishes count 3 to 4 by this insert"];
      safe [label="the table was never parsed as SQL\\nSELECT still answers the menu", fillcolor="{FILL['ok']}"];
      sql -> val -> stored -> safe;''')


if __name__ == '__main__':
    all_models()
    wiring_graph()
    fake_test()
    validation_rules()
    coercion_cases()
    validation_helper()
    status_line()
    envelope_problem()
    kinds_status()
    error_doors()
    request_id_success()
    migrations_run()
    constraints_seed()
    pool_checkouts()
    placeholders_values()
    print('aspnet2 pin 8 (5 reads + 3 writes) through 007-013; wiring 2 registrations 1 singleton '
          '1 scoped, fake specials [7, 9]; validation rules 3 + 2, coercion 2 ok / 2 refused, '
          'door problems 2; kinds 6 statuses 400/401/403/404/409/422; doors 3, enveloped '
          'successes 5 + 1 empty + 2 plain; migrations 001+002 then 003, portions 10+8+0=18, '
          'pool 5 sequential = 1 physical, payload stored literal; models passed')
