"""Draw the new pictures for SSG 517 Mock Exams 1 and 2 (real papers), and check every number and mark in them.

    python3 scripts/diagrams/ssg517_mocks.py      # run from the vault root

The papers are old-unilag-systems-engineering/500l/ssg-517-mock-exam-1.md (2025/26) and -2.md (2024/25). Our own
Mocks 3 and 4 are checked by systems_simulation.py. Output: systems-simulation/images/ssg517-*.svg.
"""
import math
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from svgkit import ACCENT, INK, PIX, TRUE, Svg  # noqa: E402
from systems_simulation import FONT, GREY, OUT, Plot, chi_square, close, dot_graph, mmc, pk_wq  # noqa: E402

FOLDER = 'old-unilag-systems-engineering/500l'
ASK = 'shape=diamond, style="filled", fillcolor="#fef3c7"'
GOOD, BAD, OUTSIDE = '#d1fae5', '#fee2e2', '#e5e7eb'


# ================================================================ pictures

def cluster(name, label):
    return f'subgraph cluster_{name} {{ label="{label}"; fontname="{FONT}"; fontsize=12; style="rounded,dashed"; color="{GREY}";'


def plant_model():
    body = [f'raw [label="Raw materials", fillcolor="{OUTSIDE}"];', f'order [label="Customer order\\n(random, seasonal)", fillcolor="{OUTSIDE}"];',
            cluster('s', 'System boundary'),
            'make [label="Process a batch"];', f'down [label="Machine\\nbroken down?", {ASK}];', 'fix [label="Repair", fillcolor="%s"];' % BAD,
            f'wh [label="Warehouse stock", fillcolor="{GOOD}"];', f'enough [label="Stock covers\\nthe order?", {ASK}];', '}',
            f'ship [label="Dispatched\\nto customer", fillcolor="{OUTSIDE}"];', f'lost [label="Part or all of\\nthe order is lost", fillcolor="{BAD}"];',
            'raw -> make; make -> down; down -> fix [label=" yes"]; fix -> make [constraint=false]; down -> wh [label=" no"];',
            'order -> enough; wh -> enough; enough -> ship [label=" yes"]; enough -> lost [label=" no"];',
            f'wh -> make [label=" feedback: full, stop;\\nlow, start again", style=dashed, color="{ACCENT}", fontcolor="{ACCENT}", constraint=false];']
    dot_graph(body, 'ssg517-plant-model.svg',
              'Conceptual model of the plant: inside the system boundary a batch is processed, a decision asks if the machine '
              'has broken down, good batches enter the warehouse, and a second decision asks if the stock covers an order; raw '
              'materials and customers are outside; a dashed feedback arrow goes from the warehouse stock level back to production')


def microgrid_flow():
    body = ['start [label="Next hour: read\\nsolar power and demand"];', f'sun [label="Solar covers\\nthe demand?", {ASK}];',
            f'load [label="Supply the load;\\ncharge the battery\\nwith what is left", fillcolor="{GOOD}"];',
            f'bat [label="Enough charge\\nin the battery?", {ASK}];', f'use [label="Use the battery", fillcolor="{GOOD}"];',
            f'grid [label="Buy the rest from\\nthe main grid", fillcolor="{BAD}"];',
            'start -> sun; sun -> load [label=" yes"]; sun -> bat [label=" no"]; bat -> use [label=" yes"]; bat -> grid [label=" no"];']
    dot_graph(body, 'ssg517-microgrid-flow.svg',
              'Flow diagram of the microgrid for one hour: if solar covers the demand, supply the load and charge the battery '
              'with what is left; if not, use the battery if it has enough charge, otherwise buy from the main grid')


def battery_states():
    body = ['node [shape=ellipse, style=filled];', 'idle [label="Idle", fillcolor="%s"];' % OUTSIDE,
            f'ch [label="Charging", fillcolor="{GOOD}"];', 'dis [label="Discharging", fillcolor="#fef3c7"];',
            'ch -> idle [label="battery full"]; idle -> ch [label="more solar\\nthan demand"];',
            'idle -> dis [label="less solar\\nthan demand"]; dis -> idle [label="battery empty"];']
    dot_graph(body, 'ssg517-battery-states.svg',
              'State chart of the battery with three states, idle, charging and discharging: solar surplus starts charging, a '
              'shortage starts discharging, a full battery goes from charging to idle and an empty one from discharging to idle',
              rankdir='LR', extra='ranksep=1.3; nodesep=0.6;')


def fit_steps():
    body = ['a [label="1. Clean the data,\\nsplit it by hour"];', 'b [label="2. Draw a histogram"];',
            'c [label="3. Choose a candidate\\ndistribution"];', 'd [label="4. Estimate its parameters"];',
            f'e [label="5. Does it pass\\nthe fit test?", {ASK}];', f'use [label="Use it in the model", fillcolor="{GOOD}"];',
            'emp [label="None fits: sample the\\ndata itself (empirical)", fillcolor="#fde68a"];',
            'a -> b -> c -> d -> e; e -> use [label=" yes"]; e -> emp [label=" no, and no\\ncandidate left"];',
            f'e -> c [label=" no, try another", style=dashed, color="{ACCENT}", fontcolor="{ACCENT}", constraint=false];']
    dot_graph(body, 'ssg517-fit-steps.svg',
              'Flow of the fitting method: clean the data and split it by hour, draw a histogram, choose candidate '
              'distributions, estimate parameters, test the fit; if it passes use it, if not try another candidate, and if none '
              'fits use the empirical distribution')


def warehouse():
    body = [f'order [label="Order arrives", fillcolor="{OUTSIDE}"];', cluster('w', 'Warehouse floor (system boundary)'),
            'q [label="Queue: wait for\\na free robot", fillcolor="#fde68a"];', 'st [label="Robot drives to storage\\nand picks the goods"];',
            'mv [label="Robot drives to a\\npacking station"];', 'pk [label="Goods are packed"];',
            f'low [label="Robot battery\\nlow?", {ASK}];', 'chg [label="Charge"];', f'free [label="Robot is free", fillcolor="{GOOD}"];', '}',
            f'out [label="Order leaves", fillcolor="{OUTSIDE}"];',
            'order -> q -> st -> mv -> pk -> out; mv -> low; low -> chg [label=" yes"]; low -> free [label=" no"]; chg -> free;',
            f'free -> q [label=" takes the next order", style=dashed, color="{ACCENT}", fontcolor="{ACCENT}", constraint=false];']
    dot_graph(body, 'ssg517-warehouse.svg',
              'Conceptual model of the robot warehouse: an order arrives and waits for a free robot, the robot drives to '
              'storage, picks the goods and drives to a packing station, where they are packed and leave; the robot then checks '
              'its battery and either goes to charge or becomes free for the next order')


def service_spread():
    s = Svg(600, 330, 'Average wait for one agent with the same 4 minute mean call: 8 minutes if every call is exactly 4 '
                      'minutes, 8.5 minutes if calls are normal with standard deviation 1, and 16 minutes if they are exponential')
    s.text(300, 24, 'Same mean call (4 minutes), different spread', size=14, weight='bold')
    p = Plot(s, 80, 45, 480, 220, 0, 3, 0, 20)
    p.axes([], range(0, 21, 5), '', 'average wait (minutes)')
    for i, (sd, label) in enumerate(((0, 'always 4 minutes'), (1, 'normal, st. dev. 1'), (4, 'exponential'))):
        w = pk_wq(0.2, 4, sd ** 2)
        x, y = p.P(i + 0.25, w)
        s.rect(x, y, 80, p.top + p.h - y, PIX)
        s.text(x + 40, y - 8, f'{w:g}', size=13, weight='bold')
        s.text(x + 40, p.top + p.h + 20, label, size=12)
    s.save('ssg517-service-spread.svg', OUT)


def supply_interval():
    lo, hi = 4.6 - HALF, 4.6 + HALF
    s = Svg(600, 190, "The model's 95 percent interval for the average delivery time runs from 4.24 to 4.96 days around 4.6, "
                      'and the real average of 5.2 days lies outside it')
    X = lambda d: 60 + (d - 4) / 1.5 * 480
    s.line(60, 130, 540, 130, width=1.5)
    for k in range(4):
        d = 4 + 0.5 * k
        s.line(X(d), 126, X(d), 134)
        s.text(X(d), 150, f'{d:g}', size=11, color='#374151')
    s.text(300, 176, 'average delivery time (days)', size=12)
    s.line(X(lo), 80, X(hi), 80, color=PIX, width=5)
    for v in (lo, hi):
        s.line(X(v), 70, X(v), 90, color=PIX, width=2.5)
        s.text(X(v), 108, f'{v:.2f}', size=12, color=PIX)
    s.circle(X(4.6), 80, 6, INK)
    s.text(X(4.6), 58, 'model: 4.6', size=13)
    s.circle(X(5.2), 80, 7, ACCENT)
    s.text(X(5.2), 58, 'real: 5.2', size=13, color=ACCENT, weight='bold')
    s.save('ssg517-supply-interval.svg', OUT)


def fleet_size():
    s = Svg(600, 360, 'Average wait for a robot against the number of robots: 3.3 minutes with 5 robots, 0.85 with 6 and 0.27 '
                      'with 7, while utilisation falls from 0.80 to 0.67 to 0.57')
    s.text(300, 24, '40 orders an hour, 10 trips an hour for each robot', size=14, weight='bold')
    p = Plot(s, 80, 45, 470, 240, 4.5, 8.5, 0, 4)
    p.axes([5, 6, 7, 8], range(5), 'number of robots', 'average wait (minutes)')
    pts = [(c, 60 * mmc(40, 10, c)['Wq']) for c in (5, 6, 7, 8)]
    p.curve(pts, PIX)
    for c, w in pts:
        p.dot(c, w, TRUE)
        x, y = p.P(c, w)
        s.text(x + 10, y - 22, f'{w:.2f} min', size=12, anchor='start', weight='bold')
        s.text(x + 10, y - 8, f'busy {40 / (10 * c):.0%}', size=11, anchor='start', color='#374151')
    s.save('ssg517-fleet-size.svg', OUT)


# ================================================================ checks

HALF = 2.262 * 0.5 / math.sqrt(10)


def check_numbers():
    assert close((60 - 51) / 60, 0.15) and close((60 - 57) / 60, 0.05)
    assert close(0.3 * 2 * 1.5, 0.9)
    assert close(pk_wq(0.2, 4, 1), 8.5) and close(0.2 * 17, 3.4)
    assert round((13.5 - 12) / 13.5 * 100) == 11
    assert close((200 - 180) / 200, 0.1) and close(60 / 25, 2.4)
    obs = [24, 18, 21, 17, 20]
    assert sum(obs) == 100 and close(chi_square(obs), 1.5)
    # chi-square, 3 degrees of freedom: the chance of passing 7.815 is 5%
    x = 7.815
    assert close(math.erfc(math.sqrt(x / 2)) + math.sqrt(2 * x / math.pi) * math.exp(-x / 2), 0.05, 1e-4)
    assert close(pk_wq(0.2, 4, 16), 16) and close(pk_wq(0.2, 4, 0), 8)
    assert (round(HALF, 2), round(4.6 - HALF, 2), round(4.6 + HALF, 2)) == (0.36, 4.24, 4.96)
    fleet = {c: mmc(40, 10, c) for c in (5, 6, 7)}
    waits = [60 * fleet[c]['Wq'] for c in (5, 6, 7)]
    assert [f'{w:.2f}' for w in waits] == ['3.32', '0.85', '0.27'], waits
    assert [round(40 / (10 * c), 2) for c in (5, 6, 7)] == [0.8, 0.67, 0.57]
    assert round(waits[0] - waits[1], 1) == 2.5 and round(waits[1] - waits[2], 1) == 0.6


def check_paper(n, marks, choose, total):
    with open(f'{FOLDER}/ssg-517-mock-exam-{n}.md') as f:
        text = f.read()
    for bit in ('minutes: 120\n', f'choose: {choose}\n', f'out of {total} marks', '**2 hours**'):
        assert bit in text, bit
    questions = re.split(r'^## Question \d\n', text, flags=re.M)[1:]
    assert [[int(m) for m in re.findall(r'<!-- q: [^\n]*marks="(\d+)"', q)] for q in questions] == marks, n
    assert sum(sorted(sum(m) for m in marks)[-choose:]) == total
    ids = re.findall(r'<!-- q: \w+ id="([0-9a-f]{8})"', text)
    assert len(ids) == len(set(ids)) == sum(len(m) for m in marks), 'question ids'
    for m, body, sol in re.findall(r'marks="(\d+)"[^\n]*-->\n(.*?)<details><summary>Solution</summary>(.*?)</details>', text, re.S):
        assert [int(x) for x in re.findall(r'\((\d+) marks?\)', body)] == [int(m)], (n, body[:80])
        assert '**Revise:**' in sol
        given = [int(x) for x in re.findall(r'\((\d+) marks?\)', sol)]
        yield int(m), given, sol
    for block in re.findall(r'\\begin\{aligned\}\n(.*?)\n\\end', text, re.S):
        lines = block.split('\n')
        assert '\\text{' in lines[0] and '&&' not in lines[-1], lines     # notes say the next step; the answer has none
        assert all('&&' in ln for ln in lines[:-1]), lines
    for img in re.findall(r'\]\(\.\./\.\./([^)]+\.svg)\)', text):
        assert os.path.exists(img), img
    for link in re.findall(r'\[\[([^|\]#]+)', text):
        assert os.path.exists(link + '.md'), link


if __name__ == '__main__':
    for draw in (plant_model, microgrid_flow, battery_states, fit_steps, warehouse, service_spread, supply_interval, fleet_size):
        draw()
    check_numbers()
    for args in ((1, [[5, 5, 5]] * 6, 4, 60), (2, [[5, 4, 5, 6], [4, 4, 6, 6], [5, 5, 5, 5], [4, 4, 6, 6], [4, 4, 6, 6]], 3, 60)):
        for m, given, sol in check_paper(*args):
            assert sum(given) == m, (args[0], m, given, sol.strip()[:70])
    print('all SSG 517 real-paper mock numbers check out')
