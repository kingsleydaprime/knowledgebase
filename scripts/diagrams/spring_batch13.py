"""Diagrams for Spring Boot 077 to 086: observability, profiling, load, reliability.

Run from the vault's root: python3 scripts/diagrams/spring_batch13.py  -> backend/images/sb13-*.svg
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
             f'{body}\n}}', 'sb13-' + name + '.svg', title.rstrip('.') + '.', OUT)


def one_number():
    graph('one-number', 'One number travels with the work. The gateway gives the request the number 9f1c. The app gets it in a header, and writes it into '
          'its log, into the job and into the event. The worker finds it in the job, notifications finds it in the event, and sends it along when it asks the app', f'''
      g [label="gateway\\nmakes 9f1c", fillcolor="{YELLOW}"]; a [label="app"]; w [label="worker"]; n [label="notifications"]; l [label="search for 9f1c:\\nall lines", fillcolor="{GREEN}"];
      g -> a [label="header"]; a -> w [label="in the job"]; a -> n [label="in the event"]; n -> a [label="gRPC header", style=dashed];
      w -> l [style=dotted]; n -> l [style=dotted];''')


if __name__ == '__main__':
    for draw in [one_number]:
        draw()
