"""Diagrams for Spring Boot 072 to 076: the front door, sagas and CQRS.

Run: python3 scripts/diagrams/spring_batch12.py  -> backend/images/sb12-*.svg
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from svgkit import FONT, INK, save_dot  # noqa: E402
from backend_networking import FILL  # noqa: E402
from spring_batch10 import OUT, RED  # noqa: E402

YELLOW, GREEN = '#fef9c3', FILL['ok']


def graph(name, title, body, rankdir='LR', extra=''):
    assert not set('[]()') & set(title), title
    save_dot(f'digraph {{ bgcolor="white"; pad=0.25; rankdir={rankdir}; nodesep=0.35; ranksep=0.45; {extra}\n'
             f'node [fontname="{FONT}", fontsize=13, shape=box, style="rounded,filled", fillcolor="{FILL["svc"]}", '
             f'color="{INK}", penwidth=1.3, margin="0.15,0.07"];\n'
             f'edge [fontname="{FONT}", fontsize=11, color="{INK}", fontcolor="#374151", arrowsize=0.8];\n'
             f'{body}\n}}', 'sb12-' + name + '.svg', title.rstrip('.') + '.', OUT)


def one_door():
    graph('one-door', 'One door for two programs. The phone knows only the gateway. Paths that begin with /notifications go to '
          'notifications, and everything else goes to the app. Nobody outside reaches the two programs directly', f'''
      phone [label="Bayo's phone"]; door [label="the gateway\\nport 8000", fillcolor="{YELLOW}"];
      app [label="the app\\nport 8080", fillcolor="{GREEN}"]; note [label="notifications\\nport 8082", fillcolor="{GREEN}"];
      phone -> door; door -> note [label="/notifications/…"]; door -> app [label="everything else"];''')


def at_the_door():
    graph('at-the-door', 'What happens at the door. The request gets a number, and headers that only we may write are taken away. '
          'Too many requests: 429. No good token for a closed path: 401. Then it goes on, with the same token, and the program behind looks at it again', f'''
      a [label="a request"]; b [label="1. a number,\\nclean headers", fillcolor="{YELLOW}"]; c [label="2. too many?", fillcolor="{YELLOW}"];
      d [label="3. a good token?", fillcolor="{YELLOW}"]; e [label="the program\\nlooks at the token again", fillcolor="{GREEN}"];
      x [label="429", fillcolor="{RED}"]; y [label="401 or 403", fillcolor="{RED}"];
      a -> b -> c -> d -> e; c -> x [label="yes"]; d -> y [label="no"];''')


def good_day():
    graph('good-day', 'A good day. The delivery goes from wanted to looking, then coming, on the way, and delivered. On each arrow is '
          'the news that moves it. Below is what the order is meanwhile: awaiting rider, pending, collected', f'''
      w [label="WANTED\\nnot paid yet"]; l [label="LOOKING\\norder: awaiting_rider", fillcolor="{YELLOW}"]; c [label="COMING\\norder: pending, they cook", fillcolor="{YELLOW}"];
      o [label="ON_THE_WAY\\norder: collected", fillcolor="{YELLOW}"]; d [label="DELIVERED", fillcolor="{GREEN}"];
      w -> l [label="paid"]; l -> c [label="rider found"]; c -> o [label="picked up"]; o -> d [label="arrived"];''')


def two_ways():
    graph('two-ways', 'Two ways to run a saga. Without a boss, each program hears the news of the others and does its own step, and nobody '
          'knows the whole plan. With a boss, one place knows where we are, and tells everybody what to do next', f'''
      subgraph cluster_a {{ label="without a boss"; fontname="{FONT}"; fontsize=12; style="rounded,dashed"; color="#64748b"; margin=12;
        p [label="payments"]; r [label="riders"]; k [label="kitchen"]; p -> r [label="paid"]; r -> k [label="rider found"]; k -> p [label="can't cook", style=dashed]; }}
      subgraph cluster_b {{ label="with a boss"; fontname="{FONT}"; fontsize=12; style="rounded,dashed"; color="#64748b"; margin=12;
        b [label="the plan", fillcolor="{YELLOW}"]; p2 [label="payments"]; r2 [label="riders"]; k2 [label="kitchen"]; b -> p2; b -> r2; b -> k2; }}''', extra='nodesep=0.5;')


def bad_day():
    graph('bad-day', 'A bad day. Paid, and first attempt: nobody is free. Second attempt: no answer for ten minutes. Then everything is undone, '
          'the last thing first: the booking is cancelled, the plates go back, the money goes back, and Ada hears why', f'''
      a [label="paid"]; b [label="attempt 1", fillcolor="{YELLOW}"]; c [label="attempt 2", fillcolor="{YELLOW}"];
      u [label="undo", fillcolor="{RED}"]; x [label="1. cancel the booking\\n2. plates back\\n3. money back\\n4. tell Ada"]; e [label="CANCELLED\\nand all is clean", fillcolor="{GREEN}"];
      a -> b; b -> c [label="nobody is free"]; c -> u [label="ten minutes\\nof silence"]; u -> x -> e;''')


def no_way_back():
    graph('no-way-back', 'Until when can we go back? While we look for a rider, everything can be undone. When a rider is found, the kitchen cooks, '
          'and only a person decides. When the rider has the food, there is only forward', f'''
      l [label="LOOKING\\neverything can be undone", fillcolor="{GREEN}"]; c [label="COMING\\nthey cook: call Mama", fillcolor="{YELLOW}"];
      o [label="ON_THE_WAY\\nonly forward", fillcolor="{RED}"]; d [label="DELIVERED"]; x [label="CANCELLED"];
      l -> c -> o -> d; l -> x [label="undo"]; {{rank=same; l; x}}''')


def two_sides():
    graph('two-sides', 'Two sides. On the left, a payment or a tap on ready changes the orders, and adds a line to the history in the same transaction. '
          'A moment later, the projector takes the line and changes a card on the board. The kitchen screen only reads the board', f'''
      a [label="Ada pays,\\na cook taps"]; o [label="orders\\n+ one line of history", fillcolor="{YELLOW}"]; p [label="projector"];
      b [label="kitchen_board", fillcolor="{GREEN}"]; s [label="screen in\\nthe kitchen"];
      a -> o [label="change"]; o -> p [label="a moment later"]; p -> b [label="newer wins"]; b -> s [label="read"];''')


def rebuild():
    graph('rebuild', 'A rebuild. In one transaction, the old cards are deleted and new ones are made from the newest line of each order. Until the commit, '
          'the kitchen sees the old board. A new payment only adds a line to the history, and the projector puts it on the board after the commit', f'''
      h [label="history\\nnewest line of each order", fillcolor="{YELLOW}"]; n [label="new cards\\nnobody sees them yet"]; c [label="commit", fillcolor="{GREEN}"];
      s [label="all screens\\nstart over"]; o [label="old board\\nthe kitchen still reads it"]; p [label="Bayo pays now:\\none more line"]; w [label="projector waits,\\nthen puts it up"];
      h -> n -> c -> s; o -> c [style=dashed]; p -> w -> s;''')


if __name__ == '__main__':
    for draw in [one_door, at_the_door, good_day, two_ways, bad_day, no_way_back, two_sides, rebuild]:
        draw()
