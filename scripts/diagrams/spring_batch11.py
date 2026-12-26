"""Diagrams for Spring Boot 063 to 071: more than one service.

Run: python3 scripts/diagrams/spring_batch11.py  -> backend/images/sb11-*.svg
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from svgkit import FONT, INK, save_dot  # noqa: E402
from backend_networking import FILL  # noqa: E402
from spring_batch10 import OUT, RED  # noqa: E402

YELLOW = '#fef9c3'


def graph(name, title, body, rankdir='LR', extra=''):
    assert not set('[]()') & set(title), title
    save_dot(f'digraph {{ bgcolor="white"; pad=0.25; rankdir={rankdir}; nodesep=0.35; ranksep=0.45; {extra}\n'
             f'node [fontname="{FONT}", fontsize=13, shape=box, style="rounded,filled", fillcolor="{FILL["svc"]}", '
             f'color="{INK}", penwidth=1.3, margin="0.15,0.07"];\n'
             f'edge [fontname="{FONT}", fontsize=11, color="{INK}", fontcolor="#374151", arrowsize=0.8];\n'
             f'{body}\n}}', 'sb11-' + name + '.svg', title.rstrip('.') + '.', OUT)


def where_to_cut():
    graph('where-to-cut', 'Where to cut. Payments and the menu must answer while somebody orders, so they stay together. '
          'Nobody waits for an email, so the emails can leave', f'''
      ask [label="does an order\\nwait for it?", fillcolor="{YELLOW}"];
      menu [label="the menu: yes\\nis there rice left?"]; pay [label="payments: yes\\nis it paid?"]; mail [label="emails: no\\na minute later is fine"];
      stay [label="stays in the app"]; go [label="can be its own program", fillcolor="{FILL['ok']}"];
      ask -> menu -> stay; ask -> pay -> stay; ask -> mail -> go;''')


def who_owns_what():
    graph('who-owns-what', 'Two programs, two databases. The app owns orders, payments, the menu and the customers. Notifications owns '
          'the list of sent messages. The app tells it what happened. Neither of them reads the database of the other', f'''
      app [label="the app\\nport 8080", fillcolor="{FILL['ok']}"]; note [label="notifications\\nport 8082", fillcolor="{FILL['ok']}"];
      db1 [label="mama_put\\norders, payments,\\nmenu, customers", shape=cylinder, style=filled]; db2 [label="mama_put_notifications\\nsent messages", shape=cylinder, style=filled];
      app -> note [label="order 42 is paid"]; app -> db1; note -> db2; note -> db1 [label="no entry", style=dashed, color="#b91c1c", fontcolor="#b91c1c"];
      {{rank=same; app; note}} {{rank=same; db1; db2}}''', rankdir='TB', extra='nodesep=1.5;')


def the_gap():
    graph('the-gap', 'Two ways that go wrong. First save and then send: a crash in between, and nobody hears of the payment. '
          'First send and then save: a crash in between, and everybody hears of a payment that does not exist', f'''
      a1 [label="save the payment"]; x1 [label="crash!", fillcolor="{RED}"]; b1 [label="send the event", style="rounded,dashed"]; r1 [label="paid,\\nbut nobody knows", fillcolor="{YELLOW}"];
      a2 [label="send the event"]; x2 [label="crash!", fillcolor="{RED}"]; b2 [label="save the payment", style="rounded,dashed"]; r2 [label="everybody knows,\\nbut it's not paid", fillcolor="{YELLOW}"];
      a1 -> x1 -> b1 -> r1; a2 -> x2 -> b2 -> r2;''')


def outbox():
    graph('outbox', 'The outbox. The payment and its event are saved in one transaction. The relay takes the event from there and puts it '
          'into the stream in Redis. After that it writes down that the event is gone', f'''
      subgraph cluster_t {{ label="one transaction"; fontname="{FONT}"; fontsize=12; style="rounded,dashed"; color="#64748b"; margin=12;
        pay [label="order 42 is paid"]; box [label="outbox:\\norder.paid", fillcolor="{YELLOW}"]; }}
      relay [label="the relay\\nin the worker"]; stream [label="the stream orders\\nin Redis", fillcolor="{FILL['ok']}"];
      pay -> box [style=invis]; box -> relay [label="1. take it\\n "]; relay -> stream [label="2. send it\\n "]; relay -> box [label="\\n3. it's gone", constraint=false];''')


def one_group():
    graph('one-group', 'One stream, and two copies of notifications in one group. Each message goes to one of them. '
          'Redis remembers how far the group has read', f'''
      s [label="the stream orders\\n41   42   43   44", fillcolor="{FILL['ok']}"];
      subgraph cluster_g {{ label="the group notifications"; fontname="{FONT}"; fontsize=12; style="rounded,dashed"; color="#64748b"; margin=12;
        one [label="copy one\\ngets 41 and 43"]; two [label="copy two\\ngets 42 and 44"]; }}
      s -> one; s -> two;''')


def life_of_a_message():
    graph('life-of-a-message', 'The life of a message. A copy takes it, and now it is in hand. If the work is done, the copy says so. '
          'If the copy crashes or fails, the message stays in hand, and after a minute somebody takes it again. '
          'What nobody can read, or what failed for a day, is put aside for a person', f'''
      new [label="new"]; hand [label="in hand", fillcolor="{YELLOW}"]; done [label="done", fillcolor="{FILL['ok']}"]; dead [label="put aside,\\nfor a person", fillcolor="{RED}"];
      new -> hand [label="a copy takes it"]; hand -> done [label="the email is out"]; hand -> dead [label="can't be read, or\\nfailed for a day"];
      hand -> hand [label="crashed or failed:\\nagain after a minute"];''')


def way_of_a_receipt():
    graph('way-of-a-receipt', 'The way of a receipt. First, the app says that order 42 is paid. Second, notifications hears it. Third, it asks the app '
          'for the address of customer 7. Fourth, the app answers. Fifth, notifications sends the email', f'''
      app [label="the app", fillcolor="{FILL['ok']}"]; s [label="the stream\\nin Redis"]; note [label="notifications", fillcolor="{FILL['ok']}"]; mail [label="an email to Bayo", fillcolor="{YELLOW}"];
      app -> s [label="1. 42 is paid\\nby customer 7"]; s -> note [label="2. a message"]; note -> app [label="3. who is 7?", constraint=false]; app -> note [label="4. Bayo, and his address", constraint=false];
      note -> mail [label="5. your receipt"];''')


def way_of_a_message():
    graph('way-of-a-message', 'The way of a message. An event comes, and we write down what we want to tell. The sender takes it and asks four questions. '
          'Is it night? Has this person had enough adverts? Which channel do they like? Which words are in use? '
          'Then it gives the message to a company', f'''
      e [label="order 42\\nis ready"]; m [label="messages\\ntell Bayo", shape=cylinder, style=filled, fillcolor="{YELLOW}"];
      s [label="the sender asks:\\l1. Is it night?\\l2. Enough adverts?\\l3. Which channel?\\l4. Which words?\\l", fillcolor="{FILL['ok']}"];
      c [label="a company\\nmail, SMS\\nor WhatsApp"]; b [label="Bayo's phone"];
      e -> m -> s -> c -> b;''')


def status_of_a_message():
    graph('status-of-a-message', 'The status of a message. It waits, then it is sent, and then the company says that it was delivered. '
          'If the company says that it failed, a message that the customer waits for goes back to waiting, for another channel. '
          'A message can also be refused or stopped while it waits', f'''
      w [label="waiting", fillcolor="{YELLOW}"]; s [label="sent"]; d [label="delivered", fillcolor="{FILL['ok']}"]; f [label="failed", fillcolor="{RED}"]; r [label="refused", fillcolor="{RED}"]; x [label="stopped"];
      w -> s [label="a company\\ntook it\\n "]; s -> d [label="it arrived"]; s -> f [label="it didn't"]; s -> w [label="it didn't, but\\nBayo waits for it:\\nanother channel"];
      w -> r [label="too many adverts,\\nor no way to him"]; w -> x [label="not true\\nany more"];''')


def bayos_week():
    graph('bayos-week', 'The adverts that Bayo gets. Monday 7, Wednesday 9 and Thursday 10 December: sent. Friday 11: refused, because there were three in seven days. '
          'Tuesday 15: sent, because Monday 7 is more than seven days ago', f'''
      a [label="Mon 7\\nsent", fillcolor="{FILL['ok']}"]; b [label="Wed 9\\nsent", fillcolor="{FILL['ok']}"]; c [label="Thu 10\\nsent", fillcolor="{FILL['ok']}"]; d [label="Fri 11\\nrefused", fillcolor="{RED}"]; e [label="Tue 15\\nsent", fillcolor="{FILL['ok']}"];
      a -> b -> c; c -> d [label="three in\\n7 days\\n "]; d -> e [label="Monday is\\ntoo long ago\\n "];''')


def rabbit_queues():
    graph('rabbit-queues', 'Our queues in RabbitMQ. The app gives each event to the exchange mama-put. It puts a copy into each queue that wants it. '
          'What fails goes to a waiting room, and after its pause it comes back to our queue, and to no other. What can not be read is put aside', f'''
      app [label="the app"]; x [label="the exchange\\nmama-put", shape=ellipse, style=filled, fillcolor="{YELLOW}"];
      q [label="our queue\\nnotifications", fillcolor="{FILL['ok']}"]; o [label="another queue\\n(maybe one day)", style="rounded,dashed"];
      w [label="waiting rooms\\n10 s, 1 min, 10 min", fillcolor="{YELLOW}"]; d [label="put aside,\\nfor a person", fillcolor="{RED}"];
      app -> x; x -> q [label="order.*"]; x -> o [style=dashed]; q -> w [label="it failed"]; w -> q [label="the pause\\nis over"]; q -> d [label="can't be read, or\\nfailed for a day"];''')


def tries_in_a_queue():
    graph('tries-in-a-queue', 'The tries of one event while our database is away. Try 1 fails at once, try 2 after 10 seconds, try 3 after 1 minute and 10 seconds, '
          'and try 4 comes 10 minutes later and works', f'''
      a [label="try 1\\n12:00:00", fillcolor="{RED}"]; b [label="try 2\\n12:00:10", fillcolor="{RED}"]; c [label="try 3\\n12:01:10", fillcolor="{RED}"]; d [label="try 4\\n12:11:10", fillcolor="{FILL['ok']}"];
      a -> b [label="10 s\\n "]; b -> c [label="1 min\\n "]; c -> d [label="10 min\\n "];''')


def partitions():
    share = lambda copies: [len(range(c, 6, copies)) for c in range(copies)]
    assert share(2) == [3, 3]
    graph('partitions', 'One topic with six partitions. All events of order 42 go into the same partition, one behind the other. '
          'With two copies of notifications, each copy reads three partitions', f'''
      app [label="the app"]; q [label="partition 2\\n42 paid | 48 paid | 42 ready", fillcolor="{YELLOW}"]; r [label="partitions 0 and 1\\nother orders"]; s [label="partitions 3, 4 and 5\\nother orders"];
      a [label="notifications,\\ncopy 1", fillcolor="{FILL['ok']}"]; b [label="notifications,\\ncopy 2", fillcolor="{FILL['ok']}"];
      app -> r -> a; app -> q -> a; app -> s -> b;''')


def overtaken():
    graph('overtaken', 'Two ways after a failed event. With a waiting room, ready waits, collected overtakes it, and Bayo gets the text after he has eaten. '
          'In a partition, collected waits behind ready, and so does the order of somebody else', f'''
      a1 [label="42 ready\\nfails", fillcolor="{RED}"]; a2 [label="42 collected\\nis heard"]; a3 [label="42 ready\\ncomes back", fillcolor="{RED}"]; a0 [label="a waiting room", fillcolor="{YELLOW}"];
      b1 [label="42 ready\\nfails", fillcolor="{RED}"]; b2 [label="42 ready\\nagain, and it works", fillcolor="{FILL['ok']}"]; b3 [label="42 collected", fillcolor="{FILL['ok']}"]; b4 [label="48 paid\\nhad to wait, too", fillcolor="{YELLOW}"]; b0 [label="a partition", fillcolor="{YELLOW}"];
      a0 -> a1 -> a2 -> a3; b0 -> b1 -> b2 -> b3 -> b4;''')


def waiting_calls():
    fast, slow = 100 * 5 / 1000, 100 * 4
    assert (fast, slow, slow / fast) == (0.5, 400, 800)
    graph('waiting-calls', 'A hundred calls each second. If the answer takes 5 ms, half a call is open at any moment. '
          'If it takes 4 seconds, 400 calls are open, and each one holds a place', f'''
      c [label="100 calls\\neach second"]; f [label="an answer\\nafter 5 ms"]; s [label="an answer\\nafter 4 s"];
      g [label="0.5 calls open", fillcolor="{FILL['ok']}"]; b [label="400 calls open,\\n800 times as many", fillcolor="{RED}"]; c -> f -> g; c -> s -> b;''')


def tries_multiply():
    assert 3 ** 3 == 27
    graph('tries-multiply', 'Three programs in a row, and each one tries three times. One request at the top becomes 27 calls at the bottom', f'''
      a [label="1 request"]; b [label="program A\\n3 tries"]; c [label="program B\\n9 tries"]; d [label="program C\\n27 tries", fillcolor="{YELLOW}"]; e [label="a database that\\nis already ill", fillcolor="{RED}"];
      a -> b -> c -> d -> e;''')


def breaker():
    graph('breaker', 'The three states of a breaker. Closed: all calls go through. After five failures in a row it opens, and every call fails at once. '
          'After 15 seconds, one call may try. If it works, the breaker closes. If not, it stays open for another 15 seconds', f'''
      c [label="closed\\nall may ask", fillcolor="{FILL['ok']}"]; o [label="open\\nnobody asks", fillcolor="{RED}"]; h [label="half open\\none may try", fillcolor="{YELLOW}"];
      c -> o [label="5 failures\\nin a row"]; o -> h [label="after 15 s"]; h -> o [label="it failed"]; h -> c [label="it worked"];''')


def layers_of_a_call():
    graph('layers-of-a-call', 'One question for the name of a dish, from the outside to the inside. First our own memory, then the breaker, then up to three tries, '
          'and each try has half a second. If all of it fails, we write your food', f'''
      q [label="the name\\nof dish 1?"]; m [label="do we know it?\\ngood for 10 min"]; b [label="breaker"]; r [label="up to\\n3 tries"]; d [label="0.5 s\\nfor each"]; a [label="the app", fillcolor="{FILL['ok']}"]; f [label="\\"your food\\"", fillcolor="{YELLOW}"];
      q -> m -> b -> r -> d -> a; b -> f [label="open, or\\nit failed"];''')


def the_gate():
    graph('the-gate', 'What happens to a call at the gate. No good token: UNAUTHENTICATED. A good token, but this program may not do it: PERMISSION DENIED. '
          'Otherwise it goes on to the method, and we write down who it was', f'''
      n [label="notifications\\nsigns with its\\nprivate key"]; t [label="is the token good?\\nour public key fits,\\nit's for us, not too old", fillcolor="{YELLOW}"]; m [label="may this program\\ndo that?", fillcolor="{YELLOW}"]; c [label="GetContact", fillcolor="{FILL['ok']}"];
      u [label="UNAUTHENTICATED", fillcolor="{RED}"]; p [label="PERMISSION_DENIED", fillcolor="{RED}"];
      n -> t -> m -> c; t -> u [label="no"]; m -> p [label="no"];''')


if __name__ == '__main__':
    where_to_cut()
    who_owns_what()
    the_gap()
    outbox()
    one_group()
    life_of_a_message()
    way_of_a_receipt()
    way_of_a_message()
    status_of_a_message()
    bayos_week()
    rabbit_queues()
    tries_in_a_queue()
    partitions()
    overtaken()
    waiting_calls()
    tries_multiply()
    breaker()
    layers_of_a_call()
    the_gate()
