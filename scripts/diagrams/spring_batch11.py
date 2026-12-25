"""Diagrams for Spring Boot 063 to 065: more than one service.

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


if __name__ == '__main__':
    where_to_cut()
    who_owns_what()
    the_gap()
    outbox()
    one_group()
    life_of_a_message()
    way_of_a_receipt()
