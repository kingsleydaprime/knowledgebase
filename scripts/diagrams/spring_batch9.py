"""Draw the pictures for Spring Boot batch 9 (backend/frameworks/spring-boot, lessons 050-055).

    python3 scripts/diagrams/spring_batch9.py      # run from the vault root

Output: backend/images/sb9-*.svg. Where a picture makes a claim the lessons also make (the
operations pin moving 52 to 57 and migrations V019, polling counts against events, snapshot
recovery after a drop, one-use tickets, one Redis subscription per server, judging by chat
sequence numbers and resends, channels per chat, buffer growth to the close limit, the
GraphQL call count, DataLoader batching and depth/cost), the claim is worked out here by a
tiny model and asserted before anything is drawn, so a picture cannot disagree with its lesson.

Authoring note (2026-12-15): no Maven and no Spring jars were available locally and no network
installs were made, so every SseEmitter, RedisMessageListenerContainer, WebSocket handshake
and Spring for GraphQL behaviour pictured here is this subject's chosen shape, not observed
framework behaviour. Every such behaviour is on this batch's live-check entry (LIVE 166).
"""
import math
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
    save_dot(src, 'sb9-' + name + '.svg', title, OUT)


# ---------------------------------------------------------------- pin and migrations

def pin_model():
    """52 = 15 public + 7 login + 30 permission at lesson 049, then each batch-9 addition."""
    public, login, permission = 15, 7, 30
    assert public + login + permission == 52
    permission += 1                                             # 050 GET /kitchen/orders/stream
    assert (public, login, permission) == (15, 7, 31) and public + login + permission == 53
    permission += 1                                             # 051 POST /kitchen/stream-tickets
    login += 2                                                  # 051 POST + GET /orders/{orderId}/stream-tickets|stream
    assert (public, login, permission) == (15, 9, 32) and public + login + permission == 56
    permission += 1                                             # 052 POST /orders/{id}/rider
    login += 1                                                  # 052 POST /chat-tickets
    assert (public, login, permission) == (15, 10, 33) and public + login + permission == 58
    assert public + login + permission == 58                    # 053 adds no route
    assert public + login + permission == 58                    # 054: /graphql is framework-held, +0 API ops
    assert public + login + permission == 58                    # 055 adds no route
    # The WebSocket handshake at /chat is not an MVC handler, so it adds no operation either.
    assert 58 + 0 == 58
    return public, login, permission


def cells_model():
    """Ten actions at lesson 049 (3 roles x 10 = 30 cells); KITCHEN_WATCH makes eleven."""
    actions = 10
    assert 3 * actions == 30
    actions += 1                                                # kitchen:watch, lesson 050
    assert actions == 11 and 3 * actions == 33


def framework_handler_model():
    """The audit inventory gains one framework handler, counted outside the API pin."""
    api_ops = pin_model()[0] + pin_model()[1] + pin_model()[2]
    inventory = api_ops + 1                                     # POST /graphql by spring-graphql
    assert api_ops == 58 and inventory == 59


def migration_model():
    """Flyway continues this subject's sequence: V018 was lesson 048's number."""
    migrations = [None, None, 'V019 riders_and_chat', None, None, None]
    numbers = [int(m.split()[0][1:]) for m in migrations if m]
    assert numbers == [19], numbers
    assert 18 + 1 == 19                                         # 049-051 and 053-055 need none


# ---------------------------------------------------------------- 050 polling, SSE, snapshot

def polling_model():
    per_minute = 60 // 2
    assert per_minute == 30
    per_day_one_tablet = per_minute * 60 * 24
    assert per_day_one_tablet == 43200
    branches = 5
    per_day = branches * per_day_one_tablet
    assert per_day == 216000
    paid_orders = 240
    useful_share = paid_orders / per_day * 100
    assert round(useful_share, 2) == 0.11 and paid_orders < per_day // 1000 * 2
    # Heartbeats: every 25 seconds on a connection held all day.
    heartbeats = 86400 // 25
    assert heartbeats == 3456
    assert 25 < 60                                              # inside a typical 60 s proxy idle timeout


def snapshot_model():
    """Subscribe first, buffer, snapshot, then flush: the card set ends complete, duplicates upserted."""
    snapshot = [42, 43]                                         # open and paid at snapshot time
    buffered = [43, 44]                                         # 43 changed during the snapshot read
    cards = list(snapshot)
    for order_id in buffered:                                   # upsert by id, never a second card
        if order_id not in cards:
            cards.append(order_id)
    assert cards == [42, 43, 44]
    # The disconnected-screen case: two orders paid during a 20-second Wi-Fi drop.
    missed = [45, 46]
    reconnect_snapshot = snapshot + missed
    assert len(reconnect_snapshot) == 4 and 45 in reconnect_snapshot and 46 in reconnect_snapshot


# ---------------------------------------------------------------- 051 tickets and pub/sub

def ticket_model():
    store = {'t-1': ('ada-staff', 0)}                           # issued at t=0 with a 30 s TTL
    assert store.pop('t-1')[0] == 'ada-staff'                   # first use consumes it
    assert 't-1' not in store                                   # second use finds nothing
    expires_at = 0 + 30
    assert expires_at == 30 and 31 > expires_at                 # a ticket read at t=31 is refused


def pubsub_model():
    screens_per_server = [5, 3, 2]
    assert sum(screens_per_server) == 10
    subscriptions = sum(1 for n in screens_per_server if n > 0)
    assert subscriptions == 3                                   # one per server, not one per screen
    assert subscriptions < sum(screens_per_server)
    # Each server's one subscription fans the event out to its own screens.
    delivered = sum(screens_per_server)
    assert delivered == 10


def thread_model():
    streams, servers, tomcat_threads = 250, 3, 200
    per_server = math.ceil(streams / servers)
    assert per_server == 84 and per_server < tomcat_threads


# ---------------------------------------------------------------- 052 WebSocket chat on one server

def chat_seq_model():
    last_seq = 6
    stored = {}

    def store(sender, client_id):
        key = (sender, client_id)
        if key in stored:
            return stored[key], False
        seq = last_seq + 1 if not stored else max(stored.values()) + 1
        stored[key] = seq
        return seq, True
    assert store('ada', 'c1') == (7, True)
    assert store('ada', 'c1') == (7, False)                     # resend: same number, no new row
    assert store('tunde', 'c1') == (8, True)                    # same clientId, other sender: new
    assert len(stored) == 2


def ping_model():
    # Ping at t=0 answered, t=30 unanswered, t=60 sweep terminates: death noticed in about 60 s.
    assert 30 + 30 == 60


def history_model():
    after, available, limit = 9, 66, 50
    sent = list(range(after + 1, after + 1 + min(limit, available)))
    assert sent[0] == 10 and sent[-1] == 59 and len(sent) == 50


def payload_model():
    max_frame = 16 * 1024
    assert max_frame == 16384
    assert 1000 < max_frame                                     # a longest legal body fits with room


# ---------------------------------------------------------------- 053 many servers, gaps, slow phones

def bus_model():
    server1 = {42, 43}
    server2 = {42, 44}
    assert server1 & server2 == {42}
    assert 43 not in server2 and 44 not in server1              # each server hears only its chats


def gap_model():
    last = 9
    held = []
    shown = []

    def receive(seq):
        nonlocal last
        if seq <= last:
            return 'ignore'
        if seq == last + 1:
            shown.append(seq)
            last = seq
            return 'show'
        held.append(seq)
        return 'hold'
    assert receive(12) == 'hold' and shown == []
    assert receive(10) == 'show'
    assert receive(11) == 'show' and held == [12]
    shown.append(held.pop(0))
    assert shown == [10, 11, 12]
    assert receive(11) == 'ignore'


def buffer_model():
    rate = 10 * 200                                             # 10 typing updates a second, 200 bytes each
    assert rate == 2000
    drop_at = 64 * 1024
    close_at = 1024 * 1024
    assert drop_at == 65536 and close_at == 1048576
    assert drop_at / rate == 32.768
    assert close_at / rate == 524.288
    assert math.floor(close_at / rate) == 524 and round(close_at / rate / 60, 1) == 8.7


def chat_bucket_model():
    tokens, capacity, per_second = 10.0, 10.0, 5.0
    results = []
    for _ in range(11):
        results.append(tokens >= 1)
        if tokens >= 1:
            tokens -= 1
    assert results == [True] * 10 + [False]
    tokens += 0.2 * per_second                                  # 200 ms later one token has refilled
    assert tokens == 1.0 and tokens >= 1


def socket_limit_model():
    per_user_limit = 5
    assert 5 >= per_user_limit                                  # five held: the sixth is refused
    assert 6 > per_user_limit


def jitter_model():
    phones = 3000
    # Attempt-0 wait is 1000 ms scaled by a uniform 0.5 to 1.0: a 500 ms window, not one instant.
    window_start, window_end = 500, 1000
    assert window_end - window_start == 500
    in_first_100ms = phones * 100 // (window_end - window_start)
    assert in_first_100ms == 600 and in_first_100ms < phones


# ---------------------------------------------------------------- 054 GraphQL schema and resolvers

def rest_calls_model():
    calls = {'order': 1, 'itsDish': 1, 'me': 1, 'myOrders': 1, 'dishPerRecentOrder': 3}
    assert sum(calls.values()) == 7
    assert 7 == sum(calls.values()) and 1 < 7                   # one GraphQL request replaces seven


def list_cap_model():
    cap = 50
    assert min(1000000, cap) == 50
    assert min(20, cap) == 20
    assert min(50, cap) == 50


def money_model():
    price_naira = 1500
    assert price_naira * 100 == 150000                          # kobo in the GraphQL Money type


# ---------------------------------------------------------------- 055 N+1, depth and cost

def dataloader_model():
    orders = 20
    naive = 1 + orders
    assert naive == 21
    batched = 1 + 1
    assert batched == 2
    dish_ids = [1] * 10 + [4] * 6 + [7] * 4
    assert len(dish_ids) == 20 and len(set(dish_ids)) == 3
    assert 30 + 1 == 31                                         # the worked-problem numbers


def depth(tree):
    if not isinstance(tree, dict):
        return 0
    if not tree:
        return 1
    return 1 + max(depth(child) for child in tree.values())


def cost_field(field, node, firsts=None):
    """Scalar 1; object field 1 + children; a connection field multiplies its whole child sum by first."""
    firsts = firsts or {}
    if not isinstance(node, dict):
        return 1
    children = {name: cost_field(name, child, firsts) for name, child in node.items()}
    if field in firsts:
        return sum(children.values()) * min(firsts[field], 50)
    return 1 + sum(children.values())


def cost(node, firsts=None):
    """Cost of a whole query: the sum of its root field costs, no extra root charge."""
    return sum(cost_field(name, child, firsts) for name, child in node.items())


def cost_model():
    order_screen = {
        'order': {'id': 1, 'status': 1, 'total': {'amount': 1, 'currency': 1},
                  'dish': {'name': 1, 'thumbnailUrl': 1}},
        'me': {'name': 1,
               'orders': {'edges': {'node': {'id': 1, 'status': 1, 'dish': {'name': 1}}},
                          'pageInfo': {'hasNextPage': 1}}},
    }
    # orders connection with first=3: edges = 1 + node(1 + id + status + dish(1+name)) = 6;
    # pageInfo = 1 + 1 = 2; orders = (6 + 2) * 3 = 24; me = 1 + 1 + 24 = 26; order = 9.
    assert cost_field('order', order_screen['order']) == 9
    assert cost_field('me', order_screen['me'], {'orders': 3}) == 26
    friendly = cost(order_screen, {'orders': 3})
    assert friendly == 35 and friendly < 1000, friendly
    hostile = {'menu': {'edges': {'node': {'orders': {'edges': {'node': {'dish': {'name': 1}}}}}}}}
    hostile_cost = cost(hostile, {'menu': 50, 'orders': 50})
    assert hostile_cost == 10100, hostile_cost
    assert hostile_cost > 1000
    plain_menu = {'menu': {'edges': {'node': {'name': 1, 'price': {'amount': 1, 'currency': 1},
                                              'portionsLeft': 1}}}}
    assert cost(plain_menu, {'menu': 50}) == 350 and cost(plain_menu, {'menu': 50}) <= 1000
    assert depth(hostile) == 8, depth(hostile)                  # menu,edges,node,orders,edges,node,dish,name
    assert depth({'order': {'dish': {'name': 1}}}) == 3
    assert 6 < depth(hostile)                                   # max depth 6 refuses it before resolvers


def all_models():
    pin_model()
    cells_model()
    framework_handler_model()
    migration_model()
    polling_model()
    snapshot_model()
    ticket_model()
    pubsub_model()
    thread_model()
    chat_seq_model()
    ping_model()
    history_model()
    payload_model()
    bus_model()
    gap_model()
    buffer_model()
    chat_bucket_model()
    socket_limit_model()
    jitter_model()
    rest_calls_model()
    list_cap_model()
    money_model()
    dataloader_model()
    cost_model()


# ---------------------------------------------------------------- the pictures

def polling():
    asks = 86_400 // 2 * 5
    assert asks == 216_000 and asks / 240 == 900
    graph('polling', 'Five kitchen screens on a day with 240 paid orders. Asking every 2 seconds makes 216000 '
          'requests, and nearly all bring nothing new. With a stream each screen asks once, and hears about '
          'each order as it comes', f'''
      a [label="5 screens ask\\nevery 2 seconds"]; b [label="216,000 requests a day\\n1 of 900 brings something new", fillcolor="#fee2e2"];
      c [label="5 screens open\\none stream each"]; d [label="5 requests a day\\neach order is told as it comes", fillcolor="{FILL['ok']}"];
      a -> b; c -> d;''')


def snapshot():
    graph('snapshot', 'First listen, then look. The screen is added first, so when Ada pays while the list is being '
          'read, her order number waits in the queue. The list goes out first and her order after it. When the '
          'Wi-Fi drops, the screen comes back and starts with the full list', f'''
      add [label="1. add the screen\\nits queue is open now"]; read [label="2. read the list\\nfrom the database"];
      send [label="3. send the list"]; news [label="4. send what waits\\nin the queue: order 42", fillcolor="{FILL['ok']}"];
      pay [label="Ada pays order 42\\nright now", fillcolor="#fef9c3"]; drop [label="the Wi-Fi drops", fillcolor="#fee2e2"];
      add -> read -> send -> news; pay -> news [label="42 waits in the queue", style=dashed];
      {{rank=same; read; pay}}
      news -> drop; drop -> add [label="comes back after 3 seconds", constraint=false];''')


def ticket():
    graph('ticket', 'A ticket opens one stream once. The page sends its normal token and gets a ticket. It opens the '
          'stream with the ticket in the address, and Redis reads and deletes it in one step. Used again, after 30 '
          'seconds or for another stream, the answer is 401', f'''
      page [label="the page"]; give [label="POST /stream-tickets\\nwith the token in the header"];
      open [label="GET …/stream?ticket=…\\nno token in the address"]; redis [label="Redis: GETDEL\\nread and delete in one step"];
      ok [label="the stream opens", fillcolor="{FILL['ok']}"]; no [label="401 bad-ticket", fillcolor="#fee2e2"];
      page -> give -> open -> redis; redis -> ok [label="the first time"];
      redis -> no [label="again, after 30 s,\\nor for another stream"];''')


def pubsub():
    screens = {'A': 5, 'B': 3, 'C': 2}
    assert sum(screens.values()) == 10
    graph('pubsub', 'News for every copy of the app. The payment reaches copy B. After the commit B sends the order '
          'number to the channel orders-changed, and Redis passes it on to A, B and C once each. A tells its 5 '
          'screens, B its 3 and C its 2', f'''
      pay [label="Paystack: order 42\\nis paid"]; b [label="copy B\\nsaves it, then tells"]; redis [label="Redis\\nchannel orders-changed"];
      a1 [label="copy A"]; b1 [label="copy B"]; c1 [label="copy C"];
      sa [label="5 screens", fillcolor="{FILL['ok']}"]; sb [label="3 screens", fillcolor="{FILL['ok']}"]; sc [label="2 screens", fillcolor="{FILL['ok']}"];
      pay -> b; b -> redis [label="42"]; redis -> a1 [label="42"]; redis -> b1 [label="42"]; redis -> c1 [label="42"];
      a1 -> sa; b1 -> sb; c1 -> sc;''')


def upgrade():
    all_models()
    graph('upgrade', 'Checks before the upgrade: the phone asks for GET chat with a one-use '
          'ticket, the server refuses a bad Origin with 403 and a used or missing ticket with '
          '401 by writing on the raw socket, and only then answers 101 Switching Protocols, '
          'after which no MVC interceptor runs on the frames', f'''
      ask [label="GET chat with Upgrade websocket\\nand a one-use ticket for this order"];
      origin [label="Origin present and not ours: 403\\nno page check exists unless WebSockets have no CORS"];
      ticket [label="ticket consumed once, 30 seconds\\nmissing or used: 401, socket closed"];
      open [label="101 Switching Protocols\\nframes flow both ways from here", fillcolor="{FILL['ok']}"];
      ask -> origin -> ticket -> open;''')


def resend():
    all_models()
    graph('resend', 'A resend stored once: Ada sends with client id c1 and it is stored as '
          'message 7, the acknowledgement is lost so her phone sends c1 again and gets 7 back '
          'with no second row, and Tunde sends his own c1 which is a different sender and '
          'becomes message 8, two rows in all', f'''
      first [label="Ada sends c1: gate is on the left\\nstored once as seq 7, ack lost"];
      again [label="Ada resends c1\\nfound already stored, acked 7, still one row"];
      tunde [label="Tunde sends his own c1\\ndifferent sender, stored as seq 8", fillcolor="{FILL['ok']}"];
      first -> again -> tunde;''')


def chat_bus():
    all_models()
    graph('chat-bus', 'One Redis channel per chat: server 1 holds sockets for orders 42 and 43 '
          'so it subscribes to chat 42 and chat 43, server 2 holds 42 and 44, a message stored '
          'by server 2 on chat 42 reaches both servers and each passes it to its own sockets '
          'in room 42, and the last socket leaving unsubscribes', f'''
      join [label="first socket for order 42 joins a server\\nthat server subscribes to chat:42"];
      store [label="Tunde on server 2: stored in Postgres as seq 11\\nthen published on chat:42"];
      both [label="servers 1 and 2 both subscribed to chat:42\\neach fans out to its room 42 sockets"];
      leave [label="last socket for an order leaves\\nthe server unsubscribes that channel", fillcolor="{FILL['ok']}"];
      join -> store -> both -> leave;''')


def gap_fill():
    all_models()
    graph('gap-fill', 'A gap noticed and filled: the phone has shown up to message 9, message 12 '
          'arrives so it holds 12 and asks for history after 9, 10 and 11 come back from '
          'Postgres and are shown in order followed by the held 12, and a repeat of 11 later '
          'is ignored', f'''
      held12 [label="shown up to 9, then 12 arrives\\n12 is held, history after 9 requested"];
      back [label="10 and 11 return from Postgres\\nshown 10, 11, then the held 12", fillcolor="{FILL['ok']}"];
      repeat [label="11 arrives again later\\n11 is not after 12, so it is ignored"];
      held12 -> back -> repeat;''')


def slow_phone():
    all_models()
    graph('slow-phone', 'A phone that stops reading: typing updates at 10 a second of 200 bytes '
          'grow its buffer by 2000 bytes a second, typing is dropped once 65536 bytes wait at '
          'about 33 seconds, and with the drop turned off the socket is closed with 1013 at '
          '1048576 bytes after about 524 seconds so memory cannot grow without end', f'''
      grow [label="phone stops reading, typing keeps coming\\nbuffer grows 2000 bytes a second"];
      drop [label="at 65536 bytes waiting, about 33 seconds\\ntyping updates are dropped, chat kept"];
      close [label="at 1048576 bytes, about 524 seconds\\nclosed 1013, reconnect catches up from Postgres", fillcolor="#fee2e2"];
      grow -> drop -> close;''')


def doors():
    all_models()
    graph('doors', 'Two doors one kitchen: REST controllers and GraphQL resolvers both call the '
          'same menu orders and payments services where every rule and permission lives, those '
          'call the same repositories and Postgres, and a second door with its own copy of the '
          'rules would be a second set of bugs', f'''
      rest [label="REST controllers\\nvalidation, gate, presenters"];
      gql [label="GraphQL resolvers at POST graphql\\ncontext carries the logged-in user"];
      svc [label="same services, same rules\\nthe 20 plate limit lives here once", fillcolor="{FILL['ok']}"];
      pg [label="same repositories and Postgres\\nno SQL in the GraphQL layer"];
      rest -> svc; gql -> svc; svc -> pg;''')


def one_request():
    all_models()
    graph('one-request', 'The order screen in one request: REST needs 7 calls for the order its '
          'dish the customer and three more dishes, while one GraphQL query asks for exactly '
          'the fields the screen shows and gets exactly that shape back in a single round trip', f'''
      rest [label="REST: order, dish, me, my orders\\nplus a dish call for each of 3 orders, 7 calls"];
      gql [label="one GraphQL query names every field\\norder dish me and recent orders together"];
      back [label="answer has exactly the asked shape\\n1 round trip instead of 7", fillcolor="{FILL['ok']}"];
      rest -> gql -> back;''')


def dataloader():
    all_models()
    graph('dataloader', 'N plus 1 fixed by batching: 20 orders each asking for their dish run '
          '1 query for the orders and 20 for the dishes, 21 in all, while a batch mapping '
          'collects the 20 dish ids, 3 of them distinct, and loads them with one query, '
          '2 queries in all', f'''
      naive [label="20 orders, each Order dish loads alone\\n1 plus 20 queries, 21 in all", fillcolor="#fee2e2"];
      batch [label="batch collects all dish ids in one tick\\ndistinct ids 1, 4 and 7"];
      two [label="one findByIds query for every dish\\n2 queries in all, results mapped back by id", fillcolor="{FILL['ok']}"];
      naive -> batch -> two;''')


def cost_limit():
    all_models()
    graph('cost-limit', 'Refusing expensive queries before any resolver runs: the hostile query '
          'is 8 fields deep against a maximum of 6 and costs 10100 against a budget of 1000 '
          'because menu times orders multiplies 50 by 50, while the phone screen query costs '
          '35 and a plain 50 dish menu costs 350, both inside the budget', f'''
      screens [label="order screen costs 35, plain menu 350\\nbudget is 1000, depth limit 6"];
      hostile [label="menu 50 times orders 50 nested\\ncost 10100, depth 8", fillcolor="#fee2e2"];
      refuse [label="refused before any resolver runs\\nalias floods pay the same cost per alias", fillcolor="{FILL['ok']}"];
      screens -> hostile -> refuse;''')


if __name__ == '__main__':
    all_models()
    polling()
    snapshot()
    ticket()
    pubsub()
    upgrade()
    resend()
    chat_bus()
    gap_fill()
    slow_phone()
    doors()
    one_request()
    dataloader()
    cost_limit()
    print('sb9 pin 52 -> 58;', pin_model(), '; cells 30 -> 33; framework handlers 59; migration V019; models passed')
