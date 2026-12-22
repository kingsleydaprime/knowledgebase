"""Draw the pictures for Drogon 014-015 (Data with PostgreSQL 2 and 3).

    python3 scripts/diagrams/drogon_batch3.py      # run from the vault root

Output: backend/images/drogon3-*.svg. Every number in a picture, a worked example or a quiz of the
two lessons is worked out here by a small Python model and asserted before anything is drawn. The
models are the lessons' arithmetic, not observed Drogon or Postgres behaviour.
"""
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from svgkit import FONT, INK, save_dot  # noqa: E402
from backend_networking import FILL  # noqa: E402

OUT = os.path.join('backend', 'images')
OK, BAD, DB, IDLE, SVC = FILL['ok'], FILL['bad'], FILL['lb'], FILL['client'], FILL['svc']


def graph(name, title, body, rankdir='TB'):
    assert not set('[]()') & set(title), title
    if rankdir == 'LR':  # lift edge labels off the line
        body = re.sub(r'(-> \w+ \[label="[^"]+)"', r'\1\\n "', body)
    src = (f'digraph {{ bgcolor="white"; pad=0.25; rankdir={rankdir}; nodesep=0.35; ranksep=0.45;\n'
           f'node [fontname="{FONT}", fontsize=13, shape=box, style="rounded,filled", fillcolor="{SVC}", '
           f'color="{INK}", penwidth=1.3, margin="0.15,0.07"];\n'
           f'edge [fontname="{FONT}", fontsize=11, color="{INK}", fontcolor="#374151", arrowsize=0.8];\n'
           f'{body}\n}}')
    save_dot(src, 'drogon3-' + name + '.svg', title + '.', OUT)


# ---------------------------------------------------------------- the models

def connections(number, threads, fast):
    """Connections one copy of the app opens: a normal client's total, or a fast client's per-thread count."""
    return number * threads if fast else number


def most_copies(limit, reserved, per_copy):
    return (limit - reserved) // per_copy


def per_second(lanes, ms):
    return lanes * 1000 // ms


def guarded(left, orders):
    """Orders through the guarded UPDATE: rows changed for each, and what is left."""
    rows = []
    for want in orders:
        hit = left >= want
        rows.append(int(hit))
        left -= want if hit else 0
    return rows, left


def look_then_take(left, orders):
    """Everyone reads the same number before anyone writes: how many orders pass the check."""
    return sum(left >= want for want in orders)


def search(names, text, pasted):
    """Rows a name search returns when the text is pasted into the SQL, or sent as $1."""
    if pasted and text == "x' OR true --":
        return len(names)               # WHERE name = 'x' OR true
    return names.count(text)


def lessons():
    # 014
    assert connections(10, 8, fast=False) == 10 and connections(10, 8, fast=True) == 80
    assert most_copies(100, 3, 10) == 9 and 9 * 10 == 90 and 10 * 10 == 100 > 97
    assert most_copies(100, 3, 80) == 1
    menu = ['Jollof rice', 'Beans and plantain', 'Pounded yam and egusi']
    assert search(menu, "x' OR true --", True) == 3 and search(menu, "x' OR true --", False) == 0
    # 015
    assert look_then_take(1, [1, 1]) == 2 and guarded(1, [1, 1]) == ([1, 0], 0)
    assert guarded(5, [2, 2, 2, 1]) == ([1, 1, 0, 1], 0) and (2 + 2 + 1) * 1500 == 7500
    assert 8 + 3 == 11 and 5 + 1 == 6 and 3 + 2 == 5


def quizzes():
    # 014
    assert connections(6, 12, fast=True) == 72 and connections(15, 16, fast=False) * 4 == 60
    assert most_copies(200, 3, 12) == 16 and 16 * 12 == 192
    assert per_second(20, 5) == 4000
    assert search(['a', 'b', 'c', 'd', 'e', 'f'], "x' OR true --", True) == 6
    # 015
    assert guarded(8, [3, 4, 2, 1]) == ([1, 1, 0, 1], 0)
    assert guarded(10, [4, 7, 3]) == ([1, 0, 1], 3)
    assert 3 * 1800 == 5400 and look_then_take(1, [1] * 5) == 5


# ---------------------------------------------------------------- 014

def lesson_014():
    graph('pool', 'A normal client opens 10 connections in total for 8 threads, a fast client opens 10 for each thread, 80 in all', f'''
      n [label="isFast = false\\nconnectionNumber = 10", fillcolor="{OK}"]; nt [label="8 request threads\\nshare one pool"];
      nc [label="10 connections", fillcolor="{DB}"];
      f [label="isFast = true\\nconnectionNumber = 10", fillcolor="{IDLE}"]; ft [label="8 request threads\\neach has its own 10"];
      fc [label="8 × 10 = 80 connections", fillcolor="{BAD}"];
      n -> nt -> nc; f -> ft -> fc;''')
    graph('exception-doors', 'Two doors lead to one problem answer: a filter throw is caught by ErrorCatchFilter, a handler throw goes to the exception handler', f'''
      g [label="StaffGuardFilter throws\\nbefore any handler runs"]; h [label="a handler throws\\nduring or after co_await"];
      c [label="ErrorCatchFilter\\nits try is still open", fillcolor="{OK}"]; d [label="Drogon catches it\\ncalls our exception handler", fillcolor="{OK}"];
      p [label="shared::answerFor\\none problem answer", fillcolor="{DB}"];
      g -> c -> p; h -> d -> p;''')
    graph('injection', 'One name search, two ways: pasted into the SQL it returns all 3 dishes, sent as a parameter it returns 0', f'''
      t [label="the customer types\\nx' OR true --", fillcolor="{IDLE}"];
      a [label="pasted into the text\\nWHERE name = 'x' OR true --'"]; b [label="sent beside the text\\nWHERE name = $1"];
      ar [label="true for every row\\n3 dishes come back", fillcolor="{BAD}"]; br [label="no dish has that name\\n0 dishes come back", fillcolor="{OK}"];
      t -> a -> ar; t -> b -> br;''')
    graph('copies', 'Nine copies of the app fit in 97 free connections because 9 times 10 is 90, and a tenth copy would need 100', f'''
      l [label="Postgres allows 100\\nkeeps 3 for admins\\n97 left", fillcolor="{DB}"];
      a [label="9 copies × 10\\n90 connections", fillcolor="{OK}"]; b [label="10 copies × 10\\n100 connections", fillcolor="{BAD}"];
      l -> a [label="  90 ≤ 97, fits"]; l -> b [label="  100 > 97, refused"];''')


# ---------------------------------------------------------------- 015

def lesson_015():
    graph('last-plate', 'One plate, two customers: look then take sells it twice, the guarded UPDATE sells it once', f'''
      a0 [label="1 plate left", fillcolor="{DB}"]; a1 [label="Ada looks: 1\\nBayo looks: 1"];
      a2 [label="both checks pass\\nboth take it"]; a3 [label="2 orders\\n1 plate", fillcolor="{BAD}"];
      b0 [label="1 plate left", fillcolor="{DB}"]; b1 [label="Ada's UPDATE: 1 ≥ 1\\nshe takes it, 0 left"];
      b2 [label="Bayo's UPDATE waited\\n0 ≥ 1 is false, no row"]; b3 [label="1 order\\n1 plate", fillcolor="{OK}"];
      a0 -> a1 -> a2 -> a3; b0 -> b1 -> b2 -> b3;''')
    graph('tx-end', 'Three ways a Drogon transaction ends: destroyed after success it commits, a failed statement rolls it back, and your own throw commits unless you call rollback first', f'''
      a [label="every statement worked\\ntx is destroyed"]; ar [label="COMMIT", fillcolor="{OK}"];
      b [label="a statement failed\\nDrogon calls rollback"]; br [label="ROLLBACK", fillcolor="{OK}"];
      c [label="your own code throws\\ntx is destroyed"]; cr [label="COMMIT\\nunless you called\\ntx->rollback()", fillcolor="{BAD}"];
      a -> ar; b -> br; c -> cr;''')
    rows, left = guarded(5, [2, 2, 2, 1])
    pot, body = 5, f's0 [label="5 left", fillcolor="{DB}"];'
    for i, (want, hit) in enumerate(zip([2, 2, 2, 1], rows), 1):
        sign = '≥' if hit else '<'
        after = pot - want * hit
        body += (f's{i} [label="order {i} wants {want}\\n{pot} {sign} {want}: {"taken" if hit else "refused"}\\n{after} left", '
                 f'fillcolor="{OK if hit else BAD}"]; s{i - 1} -> s{i};')
        pot = after
    assert pot == left == 0
    graph('five-plates', 'Five plates and orders for 2, 2, 2 and 1: the third is refused with 1 left, the fourth takes the last plate', body, 'LR')


if __name__ == '__main__':
    lessons()
    quizzes()
    lesson_014()
    lesson_015()
