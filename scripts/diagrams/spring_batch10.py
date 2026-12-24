"""Draw the pictures for Spring Boot batch 10 (backend/frameworks/spring-boot, lessons 056-061).

    python3 scripts/diagrams/spring_batch10.py      # run from the vault root

Output: backend/images/sb10-*.svg. Where a picture makes a claim the lessons also make (the
operations pin staying 58 through gRPC and the MCP endpoint counting as framework-held, the
metadata operation moving the pin to 59, policy cells staying 33, migrations V020 and V021,
the proto wire size against the JSON fragment, the 100-id batch cap, the deadline arithmetic,
the portions stream sequence, the naira formatting and available combination in MCP summaries,
the stateless endpoint discarding a server per POST, the OAuth check table, the scope-plus-
permission double lock, the quote arithmetic with its 5-minute life and one-use take, and the
30-minute unpaid cancellation returning portions), the claim is worked out here by a tiny model
and asserted before anything is drawn, so a picture cannot disagree with its lesson.

Authoring note (2026-12-15): no Maven and no Spring, gRPC or Spring AI jars were available
locally and no network installs were made, so every codegen, gRPC transport, MCP transport,
token-decoder and elicitation behaviour pictured here is this subject's chosen shape, not
observed framework behaviour. Every such behaviour is on this batch's live-check entry (LIVE 169).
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
    save_dot(src, 'sb10-' + name + '.svg', title, OUT)


# ---------------------------------------------------------------- pin, cells, migrations

def pin_model():
    """58 = 15 public + 10 login + 33 permission at lesson 055; inventory 59 incl POST /graphql."""
    public, login, permission = 15, 10, 33
    assert public + login + permission == 58
    inventory = 58 + 1                                              # framework-held POST /graphql
    assert inventory == 59
    # 056-057: the gRPC listener on 50051 is not an MVC handler mapping and emits no
    # springdoc operation, so both numbers stay exactly where they were.
    assert public + login + permission == 58 and inventory == 59    # after 056
    assert public + login + permission == 58 and inventory == 59    # after 057
    # 058: POST /mcp is one framework-held MVC handler, like POST /graphql: +0 operations.
    inventory += 1
    assert public + login + permission == 58 and inventory == 60    # after 058
    assert public + login + permission == 58 and inventory == 60    # after 059 (config only)
    # 060: our own metadata controller is a real MVC operation springdoc can describe.
    public += 1
    inventory += 1
    assert (public, login, permission) == (16, 10, 33) and public + login + permission == 59
    assert inventory == 61                                          # 59 pin + /graphql + /mcp
    assert public + login + permission == 59 and inventory == 61    # after 061
    return public, login, permission, inventory


def cells_model():
    """Eleven actions since lesson 050; MCP scopes are not policy actions, so cells stay 33."""
    actions = 11
    assert 3 * actions == 33
    assert 3 * actions == 33                                        # 056-061 add no Action


def migration_model():
    """V019 was lesson 052's migration; V020 arrives in 060 and V021 in 061, each derived aloud."""
    migrations = [None, None, None, None, 'V020 mcp_identity', 'V021 cancelled_orders']
    numbers = [int(m.split()[0][1:]) for m in migrations if m]
    assert numbers == [20, 21], numbers
    assert 19 + 1 == 20 and 20 + 1 == 21
    assert 19 + 2 == 21                                             # two migrations in the batch


# ---------------------------------------------------------------- 056 proto wire and batch cap

def varint_len(n):
    length = 1
    while n >= 128:
        n >>= 7
        length += 1
    return length


def wire_size_model():
    price_kobo = 1500 * 100
    assert price_kobo == 150000
    assert varint_len(price_kobo) == 3                              # 150000 fits in 3 varint bytes
    proto_field = 1 + varint_len(price_kobo)                        # 1 tag byte + the value
    assert proto_field == 4
    json_fragment = '"priceKobo":150000'
    assert len(json_fragment) == 18
    assert proto_field < len(json_fragment)
    # int32 portionsLeft=40: 1 tag byte + 1 varint byte against a 16-character JSON fragment.
    assert 1 + varint_len(40) == 2 and len('"portionsLeft":40') == 17


def batch_cap_model():
    limit = 100
    assert len([1, 4, 7]) <= limit
    assert 101 > limit                                              # 101 ids refused before the service
    requested = [1, 4, 7, 999]
    known = {1, 4, 7}
    found = [i for i in requested if i in known]
    assert found == [1, 4, 7] and len(found) == 3                   # unknown id omitted, order kept


def id_check_model():
    import re
    pattern = re.compile(r'^\d{1,18}$')
    assert pattern.match('1') and pattern.match('999999999999999999')
    assert not pattern.match('abc') and not pattern.match('') and not pattern.match('1' * 19)


# ---------------------------------------------------------------- 057 errors, deadlines, streams

ERROR_KINDS = ['INVALID', 'UNAUTHENTICATED', 'FORBIDDEN', 'NOT_FOUND', 'CONFLICT',
               'RULE_BROKEN', 'TOO_MANY_REQUESTS', 'PAYLOAD_TOO_LARGE', 'UPSTREAM']

STATUS_MAP = {
    'INVALID': 'INVALID_ARGUMENT',
    'UNAUTHENTICATED': 'UNAUTHENTICATED',
    'FORBIDDEN': 'PERMISSION_DENIED',
    'NOT_FOUND': 'NOT_FOUND',
    'CONFLICT': 'ABORTED',
    'RULE_BROKEN': 'FAILED_PRECONDITION',
    'TOO_MANY_REQUESTS': 'RESOURCE_EXHAUSTED',
    'PAYLOAD_TOO_LARGE': 'RESOURCE_EXHAUSTED',
    'UPSTREAM': 'UNAVAILABLE',
}


def error_map_model():
    assert len(ERROR_KINDS) == 9
    assert set(STATUS_MAP) == set(ERROR_KINDS)                      # exhaustive: no kind unmapped
    assert STATUS_MAP['NOT_FOUND'] == 'NOT_FOUND'
    assert STATUS_MAP['UPSTREAM'] == 'UNAVAILABLE'
    assert STATUS_MAP['TOO_MANY_REQUESTS'] == STATUS_MAP['PAYLOAD_TOO_LARGE'] == 'RESOURCE_EXHAUSTED'


def deadline_model():
    handler_ms, deadline_ms = 1000, 500
    waited = min(handler_ms, deadline_ms)
    assert waited == 500 and waited < handler_ms                    # caller stops at its deadline
    test_handler_ms, test_deadline_ms = 1000, 100
    assert min(test_handler_ms, test_deadline_ms) == 100
    assert test_deadline_ms * 5 == deadline_ms                      # the test deadline is a fifth of the default


def stream_model():
    portions = 40
    events = []
    portions -= 2                                                   # an order for 2 plates of dish 1
    events.append((1, portions))
    assert events == [(1, 38)]
    portions = 12                                                   # staff set the count to 12
    events.append((1, portions))
    assert events == [(1, 38), (1, 12)] and len(events) == 2
    wanted = {1}
    assert all(dish_id in wanted for dish_id, _ in events)


def reserved_model():
    fields = {1: 'id', 2: 'name', 3: 'price_kobo', 4: 'available', 5: 'portions_left', 6: 'photo_url'}
    assert max(fields) == 6 and 7 not in fields                     # the next free field number is 7
    reserved = {6, 'photo_url'}
    assert 6 in reserved and 'photo_url' in reserved                # reuse of either is refused by the compiler
    assert 7 not in reserved


# ---------------------------------------------------------------- 058 MCP tools

def naira_model():
    price_naira = 1500
    assert f"₦{price_naira:,}" == '₦1,500'
    assert price_naira * 100 == 150000                              # exact kobo beside the display price
    assert f"₦{3000:,}" == '₦3,000'


def available_model():
    def shown(flag, portions):
        return flag and portions > 0
    assert shown(True, 40) is True
    assert shown(True, 0) is False                                  # flagged available, pot empty
    assert shown(False, 40) is False


def search_cap_model():
    assert min(50, 20) == 20                                        # the tool asks for at most 20 dishes
    assert min(7, 20) == 7


def tool_error_model():
    message = 'Dish 99 was not found. Use search_menu to find dish ids.'
    assert 'search_menu' in message and '99' in message


# ---------------------------------------------------------------- 059 stateless endpoint

def stateless_model():
    posts = ['initialize', 'tools/list', 'tools/call search_menu']
    servers_built = 0
    sessions_kept = 0
    for _ in posts:
        servers_built += 1                                          # one fresh server per POST, then discarded
    assert servers_built == 3 and sessions_kept == 0
    assert servers_built == len(posts)                              # any copy can answer any POST


def resource_cap_model():
    assert min(80, 50) == 50                                        # the menu resource caps at 50 dishes
    assert min(50, 50) == 50


def budget_parse_model():
    import re
    pattern = re.compile(r'^\d{1,6}$')
    assert pattern.match('3000') and pattern.match('999999')
    assert not pattern.match('3000.50') and not pattern.match('-5') and not pattern.match('')
    assert int('3000') <= 999999


# ---------------------------------------------------------------- 060 OAuth checks and scopes

def token_walk_model():
    """One row per check layer; every failure path ends in the same 401 challenge."""
    cases = {
        'no token': False,
        'bad signature': False,
        'wrong issuer': False,
        'wrong audience': False,
        'expired': False,
        'unknown user': False,
        'good token': True,
    }
    refused = [name for name, allowed in cases.items() if not allowed]
    assert len(refused) == 6 and cases['good token'] is True


def actor_model():
    stored_role = 'staff'
    actor_role = 'customer'                                         # an MCP actor is always a customer
    assert stored_role != actor_role


def scope_walk_model():
    def allowed(scopes, needed):
        return needed in scopes and True                            # scope first, person permission second
    assert allowed({'menu:read'}, 'menu:read') is True
    assert allowed({'menu:read'}, 'orders:read') is False           # my_orders refused on scope alone
    assert allowed({'menu:read', 'orders:read'}, 'orders:read') is True
    assert allowed(set(), 'menu:read') is False


def external_subject_model():
    users = {1: ('ada@example.com', 'ext-ada'), 2: ('bayo@example.com', None), 3: (None, None)}
    # The partial unique index admits any number of NULLs but no repeated subject.
    subjects = [s for _, s in users.values() if s is not None]
    assert len(subjects) == len(set(subjects)) == 1
    assert users[1][1] == 'ext-ada'


# ---------------------------------------------------------------- 061 quotes, confirmation, cancel

def quote_arithmetic_model():
    price_naira, quantity = 1500, 2
    total_naira = price_naira * quantity
    assert total_naira == 3000
    assert total_naira * 100 == 300000                              # kobo in the quote and the checkout
    assert 5 * price_naira == 7500 and 5 * 100 * price_naira == 750000
    assert quantity <= 5 < 6                                        # 6 plates is refused at the tool door


def quote_lifecycle_model():
    saved_at, ttl_seconds = 0, 300                                  # 5 minutes
    expires_at = saved_at + ttl_seconds
    assert expires_at == 300 and 301 > expires_at                   # a take at t=301 finds nothing
    store = {'mcp-quote:7:q1': ('dish', 1, 2, 300000)}
    key = 'mcp-quote:7:q1'
    assert store.pop(key) == ('dish', 1, 2, 300000)                 # GETDEL: read and delete in one step
    assert key not in store                                         # second take, same thread or racing twin: empty
    assert 'mcp-quote:8:q1' not in store                            # another user's key never matches


def idempotency_model():
    placed = {}

    def place(quote_id):
        key = 'mcp-' + quote_id
        if key not in placed:
            placed[key] = 42                                        # the first call creates order 42
        return placed[key]
    assert place('q1') == 42 and place('q1') == 42 and len(placed) == 1


def cancel_model():
    cutoff_seconds = 30 * 60
    assert cutoff_seconds == 1800
    created_at, now = 0, 1900
    stale = now - created_at > cutoff_seconds
    assert stale is True                                            # 1900 > 1800: cancelled by the sweep
    assert (now - created_at) == 1900
    portions = 40 - 2                                               # the unpaid order took 2
    assert portions == 38
    portions += 2                                                   # the sweep gives them back
    assert portions == 40
    # A paid order and a ready order are never in the stale set, however old.
    def cancellable(status, paid):
        return status == 'pending' and not paid
    assert cancellable('pending', False) is True
    assert cancellable('pending', True) is False
    assert cancellable('ready', False) is False


def all_models():
    pin_model()
    cells_model()
    migration_model()
    wire_size_model()
    batch_cap_model()
    id_check_model()
    error_map_model()
    deadline_model()
    stream_model()
    reserved_model()
    naira_model()
    available_model()
    search_cap_model()
    tool_error_model()
    stateless_model()
    resource_cap_model()
    budget_parse_model()
    token_walk_model()
    actor_model()
    scope_walk_model()
    external_subject_model()
    quote_arithmetic_model()
    quote_lifecycle_model()
    idempotency_model()
    cancel_model()


# ---------------------------------------------------------------- the pictures

def proto_wire():
    all_models()
    graph('proto-wire', 'One price two spellings: the JSON fragment names the field in 18 characters '
          'while the proto field is a 4 byte tag and value, and the field numbers are what travel on the wire', f'''
      json [label="JSON priceKobo 150000\\n18 characters, name every time", fillcolor="#fee2e2"];
      proto [label="proto3 field 3, int64 150000\\ntag 1 byte plus 3 varint bytes, 4 in all"];
      mine [label="ask for the dish by field numbers\\nname bytes never travel", fillcolor="{FILL['ok']}"];
      json -> proto -> mine;''')


def grpc_call():
    all_models()
    graph('grpc-call', 'One gRPC call between our services: both sides build from menu proto, the '
          'notifications service calls GetDish for dish 1 with a 500 millisecond deadline on port 50051, '
          'and the thin handler in the main app calls the same menu service REST and GraphQL call', f'''
      caller [label="notifications service\\nblocking stub built from the proto"];
      wire [label="binary Dish message, field numbers\\n127.0.0.1 port 50051, never the internet"];
      handler [label="MenuGrpcService bean\\nid checked, then the menu service"];
      svc [label="same MenuService, same cache\\nREST GraphQL and gRPC are three doors", fillcolor="{FILL['ok']}"];
      caller -> wire -> handler -> svc;''')


def status_map():
    all_models()
    graph('status-map', 'Our error kinds as gRPC status codes: invalid unauthenticated forbidden and '
          'not found keep their meanings, conflict is aborted, a broken rule is failed precondition, '
          'too many requests and too large are both resource exhausted, upstream trouble is unavailable, '
          'and our own code rides in the error-code trailing metadata', f'''
      kinds [label="nine ErrorKind values\\nan exhaustive switch refuses a tenth"];
      codes [label="NOT_FOUND ABORTED FAILED_PRECONDITION\\nRESOURCE_EXHAUSTED UNAVAILABLE"];
      hidden [label="our code in trailing metadata\\nunknown errors masked as INTERNAL", fillcolor="{FILL['ok']}"];
      kinds -> codes -> hidden;''')


def deadline_stream():
    all_models()
    graph('deadline-and-stream', 'A deadline stops the wait and a stream carries the changes: the '
          'caller gives up after 500 milliseconds against a 1000 millisecond handler, and WatchPortions '
          'sends 38 after an order for 2 and 12 after a staff change until the caller hangs up', f'''
      call [label="GetDish with a 500 ms deadline\\n1000 ms handler fails DEADLINE_EXCEEDED"];
      watch [label="WatchPortions for dish 1\\nportions 38, then 12"];
      gone [label="caller hangs up or deadline passes\\nserver unsubscribes at once", fillcolor="{FILL['ok']}"];
      call -> watch -> gone;''')


def mcp_roles():
    all_models()
    graph('mcp-roles', 'Who is who in MCP: Bayo asks the host, its client sends JSON-RPC to the MCP '
          'server tools, every tool calls the same menu service REST calls, and the results go back '
          'as text the model reads and structured data the client can rely on', f'''
      host [label="the host Bayo uses\\nthe model chooses tools there"];
      client [label="its MCP client\\ntools list and tools call over JSON-RPC"];
      tools [label="search_menu and get_dish\\ndescribed for a model reader"];
      svc [label="same menu service and cache\\nno rules in the tool layer", fillcolor="{FILL['ok']}"];
      host -> client -> tools -> svc;''')


def tool_recovery():
    all_models()
    graph('tool-recovery', 'An error the model can act on: get_dish for dish 99 answers isError with '
          'the dish missing and the instruction to use search_menu, the model searches by name, and '
          'the right dish id comes back on the second try', f'''
      ask [label="get_dish with dish id 99\\nthe service says not found"];
      err [label="isError text names search_menu\\nthe model reads its own error", fillcolor="#fee2e2"];
      retry [label="search_menu rice finds dish 1\\nthe second try is the right call", fillcolor="{FILL['ok']}"];
      ask -> err -> retry;''')


def mcp_stateless():
    all_models()
    graph('mcp-stateless', 'A stateless MCP endpoint: every POST to slash mcp builds a fresh server '
          'and transport, answers the one message, and throws both away, so three posts cost three '
          'servers and no session is ever kept between requests', f'''
      post1 [label="POST initialize\\nfresh server one, discarded"];
      post2 [label="POST tools list\\nfresh server two, discarded"];
      post3 [label="POST tools call search_menu\\nfresh server three, discarded"];
      any [label="any app copy can answer any post\\nnothing to share between copies", fillcolor="{FILL['ok']}"];
      post1 -> post2 -> post3 -> any;''')


def resource_prompt():
    all_models()
    graph('resource-and-prompt', 'A resource and a prompt: the person or app attaches todays menu '
          'as context under its URI, and picks plan lunch with a budget of 3000 whole naira, while '
          'only tools are the models own choice during a conversation', f'''
      res [label="resource mamaput menu today\\nattached by the person or app"];
      prompt [label="prompt plan lunch, budget 3000\\nready-made words for the model"];
      tool [label="tools stay the model choice\\nsearch_menu reads the same menu", fillcolor="{FILL['ok']}"];
      res -> prompt -> tool;''')


def mcp_login():
    all_models()
    graph('mcp-login', 'Logging in as the person: a call with no token gets 401 pointing at the '
          'protected resource metadata, the person logs in at the authorization server and approves '
          'scopes, and every later call carries a token whose audience is the MCP server itself', f'''
      first [label="POST slash mcp, no token\\n401 with resource metadata pointer", fillcolor="#fee2e2"];
      meta [label="metadata names the authorization server\\nand the supported scopes"];
      login [label="the person logs in there, never in the assistant\\nresulting token audience is this server"];
      check [label="signature issuer audience expiry and known user\\nall six failures answer the same 401", fillcolor="{FILL['ok']}"];
      first -> meta -> login -> check;''')


def scope_lock():
    all_models()
    graph('scope-double-lock', 'Two locks on one door: the scope says what this assistant was '
          'allowed to do, with Bayo approving only menu read, and the persons own permissions still '
          'apply underneath, so my orders fails on the scope while own orders stay scoped in the service', f'''
      scope [label="scope menu read only\\nmy_orders needs orders read", fillcolor="#fee2e2"];
      actor [label="actor is always a customer\\nclient id and scopes ride along"];
      svc [label="listOldestFirst scopes in the database\\nBayo sees Bayo orders only", fillcolor="{FILL['ok']}"];
      scope -> actor -> svc;''')


def quote_confirm():
    all_models()
    graph('quote-confirm', 'No spending on a guess: prepare order checks the dish and saves a quote '
          'for 2 plates at 300000 kobo for 5 minutes, place order takes that one quote once, the '
          'person confirms outside the model, and the unpaid order waits for Bayo to pay himself', f'''
      prep [label="prepare_order quantity at most 5\\nquote 2 times jollof 300000 kobo, 5 minutes"];
      place [label="place_order takes only the quote id\\nGETDEL once, only for its owner"];
      confirm [label="person confirms in the host dialog\\nthe model cannot answer for them"];
      pay [label="unpaid order plus payment link\\nBayo pays, the AI never does", fillcolor="{FILL['ok']}"];
      prep -> place -> confirm -> pay;''')


def unpaid_cancel():
    all_models()
    graph('unpaid-cancel', 'Clearing away unpaid orders: an order placed at time zero and still '
          'pending and unpaid at 1900 seconds is past the 1800 second line, the sweep cancels it and '
          'returns its 2 portions, and paid or ready orders are never in the stale set', f'''
      stale [label="pending and unpaid, created 1900 seconds ago\\ncutoff is 1800 seconds"];
      cancel [label="status becomes cancelled\\nportions 38 plus 2 back to 40"];
      safe [label="paid and ready orders excluded\\nthe kitchen cooks paid orders only", fillcolor="{FILL['ok']}"];
      stale -> cancel -> safe;''')


if __name__ == '__main__':
    all_models()
    proto_wire()
    grpc_call()
    status_map()
    deadline_stream()
    mcp_roles()
    tool_recovery()
    mcp_stateless()
    resource_prompt()
    mcp_login()
    scope_lock()
    quote_confirm()
    unpaid_cancel()
    print('sb10 pin 58 -> 59;', pin_model(), '; cells 33; inventory 59 -> 61; migrations V020 V021; models passed')
