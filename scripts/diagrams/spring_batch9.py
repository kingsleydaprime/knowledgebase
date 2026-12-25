"""Draw the pictures for Spring Boot batch 9 (backend/frameworks/spring-boot, lessons 050-055).

    python3 scripts/diagrams/spring_batch9.py      # run from the vault root

Output: backend/images/sb9-*.svg. Where a picture says a number that the lesson says too, a small model works it out
here first, so a picture can't disagree with its lesson. The lessons' own numbers come from the running app (labs/java).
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


# ---------------------------------------------------------------- 052 and 053 the chat

def chat_model():
    """ON CONFLICT (order_id, sender_id, client_id) DO NOTHING, and the next number is the highest one plus one."""
    chat = {('old', str(n)): n for n in range(1, 7)}            # messages 1 to 6

    def send(sender, client_id):
        chat.setdefault((sender, client_id), max(chat.values()) + 1)
        return chat[sender, client_id]
    assert [send('ada', 'c1'), send('ada', 'c1'), send('tunde', 'c1')] == [7, 7, 8] and len(chat) == 8


def missed_model():
    """A phone's thread asks for everything after the last number it sent. News that got lost costs nothing."""
    stored, sent, got = [], 9, []
    for number, told in ((10, False), (11, False), (12, True)):
        stored.append(number)
        if told:
            new = [n for n in stored if n > sent]
            got += new
            sent = got[-1]
    assert got == [10, 11, 12]


# ---------------------------------------------------------------- 054 and 055 GraphQL

def rest_calls_model():
    calls = {'the order': 1, 'its dish': 1, 'me': 1, 'my orders': 1, 'a dish for each of three orders': 3}
    assert sum(calls.values()) == 7


def cost(fields):
    """The same sum as CostLimit.java. A field is None, or its children, or (limit, children)."""
    total = 0
    for inside in fields.values():
        limit, inside = inside if isinstance(inside, tuple) else (1, inside)
        total += 1 + min(max(limit, 1), 50) * cost(inside or {})
    return total


def cost_model():
    screen = {'order': {'status': None, 'total': {'amount': None}, 'dish': {'name': None}},
              'me': {'name': None, 'orders': (3, {'items': {'id': None, 'dish': {'name': None}}})}}
    menu = (50, {'name': None, 'price': {'amount': None, 'currency': None}})
    assert cost(screen) == 21 and cost({'menu': menu}) == 201
    assert cost({f'a{i}': menu for i in range(5)}) == 1005 and cost({f'a{i}': menu for i in range(100)}) == 20100


def all_models():
    polling_model()
    snapshot_model()
    ticket_model()
    pubsub_model()
    thread_model()
    chat_model()
    missed_model()
    rest_calls_model()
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


RED = '#fee2e2'


def upgrade():
    graph('upgrade', 'What happens before the chat is open. The phone sends an ordinary GET with a ticket, and asks to '
          'change to a WebSocket. A page from a foreign website gets 403. A used ticket gets 401. A stranger to this order '
          'gets 404. Whoever passes gets 101, and from then on both sides may talk', f'''
      ask [label="GET /orders/42/chat?ticket=…\\nUpgrade: websocket"]; site [label="from our website?"];
      who [label="is the ticket good?"]; may [label="Ada, or the rider\\nof order 42?"];
      open [label="101\\nboth sides may talk now", fillcolor="{FILL['ok']}"];
      a [label="403", fillcolor="{RED}"]; b [label="401", fillcolor="{RED}"]; c [label="404", fillcolor="{RED}"];
      ask -> site; site -> who [label="yes"]; who -> may [label="yes"]; may -> open [label="yes"];
      site -> a [label="no"]; who -> b [label="no"]; may -> c [label="no"];
      {{rank=same; site; a}} {{rank=same; who; b}} {{rank=same; may; c}}''')


def resend():
    graph('resend', 'A message that is sent twice is kept once. Ada sends c1, and it becomes message 7. Her connection '
          'breaks before she sees it, so her phone sends c1 again. The database knows c1 from Ada, and nothing happens. '
          'Tunde also uses the name c1, but he is somebody else, so his becomes message 8', f'''
      t [label="Tunde sends c1"]; eight [label="kept as message 8", fillcolor="{FILL['ok']}"];
      again [label="Ada sends c1 again\\nbecause she saw nothing"]; same [label="Ada and c1? We have that.\\nNothing happens", fillcolor="#fef9c3"];
      a [label="Ada sends c1"]; seven [label="kept as message 7", fillcolor="{FILL['ok']}"];
      t -> eight; again -> same; a -> seven;''')


def chat_bus():
    graph('chat-bus', 'Two copies of the app and one chat. Tunde writes to copy B. B keeps the message in PostgreSQL, and '
          'then sends only the number 42 through Redis. Copy A hears it, and the thread of Ada\'s phone reads the new '
          'message from PostgreSQL', f'''
      tunde [label="Tunde"]; b [label="copy B"]; pg [label="PostgreSQL\\nhas the messages", shape=cylinder, style=filled];
      redis [label="Redis\\nchannel chats"]; a [label="copy A"]; ada [label="Ada", fillcolor="{FILL['ok']}"];
      tunde -> b [label="I'm outside"]; b -> pg [label="1. keep message 11"]; b -> redis [label="2. 42"];
      redis -> a [label="3. 42"]; pg -> a [label="4. what's after 10?", dir=both]; a -> ada [label="5. message 11"];''')


def gap_fill():
    graph('gap-fill', 'Lost news does no harm. This phone has message 9. The news of 10 and 11 got lost while Redis was '
          'away. Then the news of message 12 comes, and the thread asks for everything after 9. So the phone gets 10, 11 '
          'and 12 in the right order', f'''
      nine [label="the phone has\\nmessage 9"]; lost [label="10 and 11 are kept\\nbut nobody tells us", fillcolor="{RED}"];
      news [label="12 is kept\\nand we're told"]; ask [label="what comes\\nafter 9?"];
      all [label="10, 11, 12", fillcolor="{FILL['ok']}"];
      nine -> lost -> news -> ask -> all;''')


def slow_phone():
    graph('slow-phone', 'A phone that stops reading. Its thread has at most 50 messages in its hand and waits for the '
          'phone. All other messages stay in PostgreSQL. After about 20 seconds Tomcat gives up and the phone is let go. '
          'The other phones have their own threads and notice nothing', f'''
      pg [label="PostgreSQL\\nall the messages", shape=cylinder, style=filled];
      t1 [label="Tunde's thread waits\\nwith 50 messages at most"]; p1 [label="Tunde's phone\\nis frozen", fillcolor="{RED}"];
      gone [label="let go after 20 s"]; t2 [label="Ada's thread"]; p2 [label="Ada's phone\\nhears at once", fillcolor="{FILL['ok']}"];
      pg -> t1 -> p1 -> gone; pg -> t2 -> p2;''')


def doors():
    graph('doors', 'Two doors and one kitchen. REST and GraphQL both call the same services. The rules are in there, for '
          'example at most 20 plates, and who may see an order. Behind the services is the same database', f'''
      rest [label="REST\\nmany addresses"]; gql [label="GraphQL\\nPOST /graphql"];
      svc [label="MenuService, OrdersService\\nall the rules", fillcolor="{FILL['ok']}"]; pg [label="PostgreSQL", shape=cylinder, style=filled];
      rest -> svc; gql -> svc; svc -> pg;''')


def one_request():
    graph('one-request', 'The same screen twice. With REST the phone asks 7 times: for the order, its dish, me, my orders, '
          'and a dish for each of three orders. With GraphQL it asks once, and gets the fields that it named', f'''
      b [label="with GraphQL"]; g [label="one query that names\\nevery field", fillcolor="{FILL['ok']}"]; g1 [label="1 request"];
      a [label="with REST"]; r [label="order · its dish · me · my orders\\n3 more dishes", fillcolor="{RED}"]; r7 [label="7 requests"];
      b -> g -> g1; a -> r -> r7;''')


def dataloader():
    orders, dishes = 50, 20
    assert (orders, orders // dishes) == (50, 2)
    graph('dataloader', 'Fifty orders that need their dishes. Before, our method ran 50 times and asked for one dish each '
          'time. Now GraphQL collects the 50 orders and calls it once, and one SQL query gets all 20 dishes', f'''
      b [label="now: 50 orders"]; b1 [label="our method runs once\\nwith the whole list"]; b2 [label="one SQL query\\nfor 20 dishes", fillcolor="{FILL['ok']}"];
      a [label="before: 50 orders"]; a1 [label="our method runs 50 times\\none dish each time", fillcolor="{RED}"];
      b -> b1 -> b2; a -> a1;''')


def cost_limit():
    graph('cost-limit', 'What a query costs is counted before it runs. The screen of the phone costs 21. The whole menu '
          'costs 201. The menu five times costs 1005 and is refused, because the most is 1000. Nothing has asked the '
          'database by then', f'''
      s [label="the phone's screen: 21"]; m [label="the menu: 201"]; f [label="the menu 5 times: 1005"];
      c [label="CostLimit\\nat most 1000"]; ok [label="runs", fillcolor="{FILL['ok']}"]; no [label="refused\\nbefore anything runs", fillcolor="{RED}"];
      s -> c; m -> c; f -> c; c -> ok [label="21, 201"]; c -> no [label="1005"];''')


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
    print('sb9: the models agree, and the pictures are drawn')
