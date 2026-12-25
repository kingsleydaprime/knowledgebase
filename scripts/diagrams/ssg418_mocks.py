"""Draw the pictures for the three SSG 418 mock exams, and check every number and mark in them.

    python3 scripts/diagrams/ssg418_mocks.py      # run from the vault root

The papers are old-unilag-systems-engineering/400l/ssg-418-mock-exam-1.md to -3.md: 1 = 2023/24, 2 and 3 are ours
(2 is built on the 2021/22 questions that survive). The answers are computed here and each one must be printed in its paper.
The drill report in Mock 1 and the load in Mock 2 come from the small simulations below, not from GPSS/H.
Output: systems-simulation/images/ssg418-m<paper>-*.svg. The other pictures the papers use come from the lessons.
"""
import heapq
import math
import os
import random
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from control_sweep import (BLUE, GREEN, GREY, INK, ORANGE, PURPLE, RED, Svg, blk, capacitor, inductor, label,  # noqa: E402
                           poly, resistor, source, wire)
from systems_simulation import Plot as BasePlot  # noqa: E402

Svg.subscripts = True
OUT = os.path.join('systems-simulation', 'images')
PAPER = 'old-unilag-systems-engineering/400l/ssg-418-mock-exam-%d.md'


def save(s, name):
    s.save(f'ssg418-{name}.svg', OUT)


class Plot(BasePlot):
    def X(self, x):
        return self.P(x, self.y0)[0]

    def Y(self, y):
        return self.P(self.x0, y)[1]


def arrow(s, x1, y1, x2, y2, col=INK, w=2, dash=None):
    s.line(x1, y1, x2, y2, col, w, dash)
    a = math.atan2(y2 - y1, x2 - x1)
    for d in (0.45, -0.45):
        s.line(x2, y2, x2 - 9 * math.cos(a + d), y2 - 9 * math.sin(a + d), col, w)


def near(a, b, tol=1e-6):
    assert abs(a - b) <= tol, (a, b)


# ================================================================ the simulations

def drill(seed=23, n=100):
    """Castings every 10 +/- 2.5, drilling 13.5 +/- 3, one drill, until n are drilled."""
    r = random.Random(seed)
    t = free = 0.0
    arr, start, dep = [], [], []
    while len(dep) < n or t <= dep[n - 1]:
        t += r.uniform(7.5, 12.5)
        b = max(t, free)
        free = b + r.uniform(10.5, 16.5)
        arr.append(t)
        start.append(b)
        dep.append(free)
    end = dep[n - 1]

    def waiting(T):
        return sum(a <= T < b for a, b in zip(arr, start))
    times = [a for a in arr if a <= end]
    busy = sum(dep[i] - start[i] for i in range(n))
    waits = [start[i] - arr[i] for i in range(n)]
    curve = [(T, waiting(T)) for T in [end * k / 300 for k in range(300)] + [end - 1e-9]]
    return {'end': end, 'util': busy / end, 'mean': busy / n, 'arrived': len(times), 'left': waiting(end - 1e-9),
            'longest': max(waiting(a) for a in times), 'wait': sum(waits) / n, 'curve': curve}


def shop(seed=1, T=1200000.0):
    """The TV repair shop with one repairman; jobs of priority 3 interrupt the others. Returns the busy fraction."""
    r = random.Random(seed)
    kinds = {1: (2400, 480, 600, 60), 2: (300, 60, 120, 30), 3: (90, 10, 15, 5)}
    nxt = {p: r.uniform(a - b, a + b) for p, (a, b, *_) in kinds.items()}
    queue, now, k, busy, cur = [], 0.0, 0, 0.0, None                # cur = [priority, order, work left]
    while now < T:
        p = min(nxt, key=nxt.get)
        t = nxt[p]
        if cur and now + cur[2] <= t:                               # the job ends before the next arrival
            now += cur[2]
            busy += cur[2]
            cur = None
        else:
            if cur:
                cur[2] -= t - now
                busy += t - now
            now = t
            a, b, c, d = kinds[p]
            nxt[p] = now + r.uniform(a - b, a + b)
            k += 1
            heapq.heappush(queue, (-p, k, r.uniform(c - d, c + d)))
            if cur and p == 3 and cur[0] < 3:                       # interrupt: back to the front of its own kind
                heapq.heappush(queue, (-cur[0], cur[1], cur[2]))
                cur = None
        if cur is None and queue:
            q, o, w = heapq.heappop(queue)
            cur = [-q, o, w]
    return busy / now


def kiosk():
    arr, ser = [0, 3, 4, 9, 19, 20], [5, 4, 3, 4, 3, 2]
    rows, free = [], 0
    for a, s in zip(arr, ser):
        b = max(a, free)
        free = b + s
        rows.append((a, b, s, free, b - a))
    return rows


def lcg(n):
    x, out = 5, []
    for _ in range(n):
        x = (13 * x + 11) % 32
        out.append(x)
    return out


def euler(h, n):
    T = [90.0]
    for _ in range(n):
        T.append(T[-1] - 0.2 * h * (T[-1] - 30))
    return T


def circuit(R=125.0, L=0.1, C=1e-5, V=25.0, t1=0.012, n=6000):
    h, v, i = t1 / n, 0.0, 0.0
    ts, ys = [0.0], [0.0]

    def f(v, i):
        return ((V - v) / R - i) / C, v / L
    for k in range(n):
        a = f(v, i)
        b = f(v + h / 2 * a[0], i + h / 2 * a[1])
        c = f(v + h / 2 * b[0], i + h / 2 * b[1])
        d = f(v + h * c[0], i + h * c[1])
        v += h / 6 * (a[0] + 2 * b[0] + 2 * c[0] + d[0])
        i += h / 6 * (a[1] + 2 * b[1] + 2 * c[1] + d[1])
        ts.append((k + 1) * h)
        ys.append(i)
    return ts, ys


def cloud(s, x, y):
    for dx, dy in ((-8, 3), (8, 3), (0, -6)):
        s.circle(x + dx, y + dy, 10, '#e5e7eb', GREY)


def pipe(s, x1, y1, x2, y2, text, ty):
    """A flow with a valve half way, and its name above or below."""
    s.line(x1, y1, x2, y2, BLUE, 6)
    a = math.atan2(y2 - y1, x2 - x1)
    for d in (0.5, -0.5):
        s.line(x2, y2, x2 - 14 * math.cos(a + d), y2 - 14 * math.sin(a + d), BLUE, 4)
    mx, my = (x1 + x2) / 2, (y1 + y2) / 2
    s.path(f'M {mx - 11} {my - 13} L {mx + 11} {my - 13} L {mx - 11} {my + 13} L {mx + 11} {my + 13} Z', INK, 1.6, fill='#ffffff')
    label(s, mx, my + ty, text, INK, 13)


# ================================================================ pictures

def draw_m1():
    s = Svg(700, 350, 'Mean time at a switch, in service times, against its utilisation. The curve is 2 at 0.5, 5 at 0.8, 10 at 0.9 and 20 at 0.95, and climbs steeply towards 1')
    p = Plot(s, 80, 40, 580, 240, 0, 1, 0, 25)
    p.axes([0, .2, .4, .6, .8, 1], [0, 5, 10, 15, 20, 25], 'utilisation of the switch', 'mean time at the switch (service times)')
    xs = [0.96 * k / 300 for k in range(301)]
    poly(p, xs, [1 / (1 - x) for x in xs], BLUE)
    for x in (.5, .8, .9, .95):
        p.dot(x, 1 / (1 - x), RED)
        px, py = p.P(x, 1 / (1 - x))
        label(s, px - 10, py - 8, f'{100 * x:.0f}% busy: {1 / (1 - x):.0f}', INK, 12, 'end')
    save(s, 'm1-delay')

    s = Svg(780, 320, 'The assembly line: parts arrive at station A. A robot carries each to the queue at station B for assembly, then a robot carries it to the queue at station C for the '
                      'quality check. A part that passes leaves the line. A part that fails goes back to B')
    y = 120
    arrow(s, 15, y, 78, y)
    label(s, 45, y - 12, 'parts', INK, 12)
    blk(s, 80, y - 28, 90, 56, 'A: arrive')
    blk(s, 290, y - 28, 100, 56, 'B: assemble')
    blk(s, 500, y - 28, 90, 56, 'C: check')
    for x0, x1 in ((170, 288), (390, 498)):
        arrow(s, x0, y, x1, y)
        label(s, x0 + 33, y - 12, 'robot', GREEN, 12)
        for k in range(3):                                          # the queue in front of the next station
            s.circle(x1 - 14 - 13 * k, y - 12, 5, ORANGE)
        label(s, x1 - 27, y - 24, 'queue', ORANGE, 12)
    arrow(s, 590, y, 628, y)
    s.path(f'M 630 {y} L 665 {y - 35} L 700 {y} L 665 {y + 35} Z', INK, 2, fill='#fef3c7')
    label(s, 665, y + 5, 'pass?', INK, 12)
    arrow(s, 700, y, 765, y)
    label(s, 730, y - 12, 'yes: leaves', GREEN, 12)
    wire(s, 665, y + 35, 665, 230, RED)
    wire(s, 665, 230, 340, 230, RED)
    arrow(s, 340, 230, 340, y + 30, RED)
    label(s, 500, 222, 'no: back to B for rework', RED, 12)
    label(s, 390, 290, 'The orange dots are parts waiting', GREY, 12)
    save(s, 'm1-line')

    s = Svg(760, 370, 'Stock-and-flow diagram: admissions flow from a cloud into the stock Students. Graduations and dropouts flow out to clouds. Students sets crowding, '
                      'which acts back on the admissions valve with a minus sign, and Students acts on both outflow valves')
    cloud(s, 40, 180)
    pipe(s, 62, 180, 288, 180, 'admissions', 34)
    s.rect(290, 135, 150, 90, '#fef3c7', INK, 2)
    label(s, 365, 185, 'Students', INK, 15)
    pipe(s, 440, 155, 690, 155, 'graduations', -24)
    cloud(s, 714, 155)
    pipe(s, 440, 210, 690, 210, 'dropouts', 32)
    cloud(s, 714, 210)
    s.circle(270, 60, 30, '#ffffff', PURPLE)
    label(s, 270, 24, 'crowding', PURPLE, 13)
    arrow(s, 335, 133, 294, 82, PURPLE, 1.8, '6 4')
    label(s, 330, 98, '+', GREEN, 17)
    arrow(s, 243, 75, 182, 160, PURPLE, 1.8, '6 4')
    label(s, 198, 108, '−', RED, 19)
    s.path('M 400 135 Q 440 70 545 106', PURPLE, 1.8, dash='6 4')
    arrow(s, 545, 106, 562, 114, PURPLE, 1.8)
    s.path('M 400 225 Q 440 300 545 268', PURPLE, 1.8, dash='6 4')
    arrow(s, 545, 268, 562, 260, PURPLE, 1.8)
    label(s, 470, 78, '+', GREEN, 17)
    label(s, 470, 300, '+', GREEN, 17)
    label(s, 380, 342, 'Thick pipes carry students. Dashed arrows show what sets each valve.', GREY, 12)
    save(s, 'm1-stock')

    s = Svg(640, 440, 'Block diagram of the drill: GENERATE 10,2.5, QUEUE DRILLQUE, SEIZE DRILL, DEPART DRILLQUE, ADVANCE 13.5,3.0, RELEASE DRILL and TERMINATE 1. '
                      'Waiting is counted from QUEUE to DEPART, and the drill is held from SEIZE to RELEASE')
    names = ['GENERATE 10,2.5', 'QUEUE DRILLQUE', 'SEIZE DRILL', 'DEPART DRILLQUE', 'ADVANCE 13.5,3.0', 'RELEASE DRILL', 'TERMINATE 1']
    for k, t in enumerate(names):
        blk(s, 220, 20 + 58 * k, 200, 38, t)
        if k:
            arrow(s, 320, 58 * k, 320, 18 + 58 * k)
    for x, k0, k1, col, t, anchor, side in ((205, 1, 3, ORANGE, 'waiting is counted', 'end', -1), (435, 2, 5, GREEN, 'the drill is held', 'start', 1)):
        y0, y1 = 39 + 58 * k0, 39 + 58 * k1
        s.path(f'M {x} {y0} L {x + 14 * side} {y0} L {x + 14 * side} {y1} L {x} {y1}', col, 2.5)
        label(s, x + 24 * side, (y0 + y1) / 2 + 5, t, col, 13, anchor)
    save(s, 'm1-blocks')

    d = drill()
    s = Svg(700, 340, 'Castings waiting at the drill against time. The queue climbs almost in a straight line from 0 to 35 at 1362 minutes')
    p = Plot(s, 80, 40, 580, 230, 0, 1400, 0, 40)
    p.axes(range(0, 1401, 200), range(0, 41, 10), 'time (minutes)', 'castings waiting')
    poly(p, *zip(*d['curve']), BLUE)
    p.dot(d['end'], d['left'], RED)
    px, py = p.P(d['end'], d['left'])
    label(s, px - 12, py - 6, 'the run ends: 35 waiting', RED, 13, 'end')
    label(s, 120, 68, '3.5 minutes more work than time in every 10', GREY, 12, 'start')
    save(s, 'm1-queue')


def draw_m2():
    s = Svg(780, 330, 'Left: a tank with a floor area of 2 square metres, 0.006 cubic metres a second running in and h over 250 leaking out. Right: its depth against time from empty, '
                      'reaching 0.95 metres at 500 seconds and flattening at 1.5 metres')
    s.rect(60, 150, 160, 110, '#bfdbfe')
    s.path('M 60 80 L 60 260 L 220 260 L 220 80', INK, 3)
    arrow(s, 20, 50, 88, 50, BLUE, 3)
    arrow(s, 90, 50, 90, 140, BLUE, 3)
    label(s, 20, 34, '0.006 m³/s in', BLUE, 13, 'start')
    arrow(s, 220, 245, 285, 245, ORANGE, 3)
    label(s, 252, 232, 'h/250', ORANGE, 13)
    arrow(s, 190, 205, 190, 152, INK, 1.8)
    arrow(s, 190, 205, 190, 258, INK, 1.8)
    label(s, 178, 210, 'h', INK, 15)
    label(s, 140, 290, 'floor area 2 m²', INK, 13)
    p = Plot(s, 390, 40, 350, 220, 0, 2500, 0, 2)
    p.axes([0, 500, 1000, 1500, 2000, 2500], [0, .5, 1, 1.5, 2], 'time (s)', 'depth h (m)')
    ts = [2500 * k / 300 for k in range(301)]
    p.curve([(0, 1.5), (2500, 1.5)], GREY, 1.6, '6 4')
    poly(p, ts, [1.5 * (1 - math.exp(-t / 500)) for t in ts], BLUE)
    label(s, 430, p.P(0, 1.5)[1] - 9, 'settles at 1.5 m', GREEN, 13, 'start')
    save(s, 'm2-tank')

    s = Svg(660, 320, 'The circuit: the source Va feeds R in series, then C and L side by side between the same two points. i flows through R, iL down through L, and v is the voltage across the pair')
    source(s, 110, 80, 250, 'V_a')
    resistor(s, 110, 80, 370, 80)
    label(s, 240, 62, 'R', INK, 15)
    arrow(s, 145, 66, 190, 66, RED)
    label(s, 167, 54, 'i', RED, 15)
    capacitor(s, 370, 80, 370, 250)
    label(s, 345, 170, 'C', INK, 15, 'end')
    wire(s, 370, 80, 500, 80)
    inductor(s, 500, 80, 500, 250)
    label(s, 478, 170, 'L', INK, 15, 'end')
    arrow(s, 520, 95, 520, 138, RED)
    label(s, 542, 122, 'i_L', RED, 15)
    wire(s, 110, 250, 500, 250)
    for y in (80, 250):
        s.circle(370, y, 4, INK)
    arrow(s, 590, 165, 590, 84, PURPLE, 1.8)
    arrow(s, 590, 165, 590, 246, PURPLE, 1.8)
    label(s, 604, 170, 'v', PURPLE, 15, 'start')
    label(s, 330, 296, 'C and L join the same two points, so both have the voltage v', GREY, 13)
    save(s, 'm2-circuit')

    ts, ys = circuit()
    s = Svg(700, 340, 'Inductor current against time: it rises to a peak of 0.251 A at 3.4 ms, swings about 0.2 A and settles there')
    p = Plot(s, 80, 40, 580, 230, 0, 12, 0, .3)
    p.axes(range(0, 13, 2), [0, .05, .1, .15, .2, .25, .3], 'time (ms)', 'inductor current (A)')
    p.curve([(0, .2), (12, .2)], GREY, 1.6, '6 4')
    poly(p, [1000 * t for t in ts], ys, BLUE)
    k = max(range(len(ys)), key=ys.__getitem__)
    p.dot(1000 * ts[k], ys[k], RED)
    px, py = p.P(1000 * ts[k], ys[k])
    label(s, px + 10, py - 8, 'peak 0.251 A', RED, 13, 'start')
    label(s, 655, p.P(0, .2)[1] + 20, 'final value 0.2 A', GREEN, 13, 'end')
    save(s, 'm2-current')

    s = Svg(700, 210, 'Timeline: the customer set is worked on from 9:00 to 10:00, the on-the-spot job takes 10:00 to 10:15, and the set carries on from 10:15 to 11:15')

    def X(m):
        return 60 + m * 4.2
    for a, b, y, col, t in ((0, 60, 60, BLUE, 'first 60 min'), (75, 135, 60, BLUE, 'last 60 min')):
        blk(s, X(a), y, X(b) - X(a), 40, t, col)
    blk(s, X(60), 60, X(75) - X(60), 40, '15', ORANGE)
    label(s, X(30), 45, "customer's set", BLUE, 13)
    label(s, X(105), 45, "customer's set", BLUE, 13)
    label(s, X(67.5), 45, 'on the spot', ORANGE, 13)
    s.line(X(0), 130, X(135), 130, INK, 1.5)
    for m, t in ((0, '9:00'), (60, '10:00'), (75, '10:15'), (135, '11:15')):
        s.line(X(m), 100, X(m), 136, GREY, 1)
        label(s, X(m), 153, t, INK, 13)
    label(s, X(60), 178, 'PREEMPT', RED, 12, 'end')
    label(s, X(75), 178, 'RETURN', GREEN, 12, 'start')
    save(s, 'm2-interrupt')

    s = Svg(820, 520, 'Block diagram of the repair shop. Column 1, overhauls: GENERATE 2400,480 priority 1, QUEUE, SEIZE MAN, DEPART, ADVANCE 600,60, RELEASE MAN, TERMINATE. '
                      'Column 2, customers sets: GENERATE 300,60 priority 2, the same blocks, ADVANCE 120,30. Column 3, on the spot: GENERATE 90,10 priority 3, QUEUE, PREEMPT MAN,PR, DEPART, '
                      'ADVANCE 15,5, RETURN MAN, TERMINATE. Column 4, the timer: GENERATE 120000, TERMINATE 1')
    cols = (('Overhauls', BLUE, ['GENERATE 2400,480,,,1', 'QUEUE OVERQ', 'SEIZE MAN', 'DEPART OVERQ', 'ADVANCE 600,60', 'RELEASE MAN', 'TERMINATE']),
            ("Customers' sets", GREEN, ['GENERATE 300,60,,,2', 'QUEUE SETQ', 'SEIZE MAN', 'DEPART SETQ', 'ADVANCE 120,30', 'RELEASE MAN', 'TERMINATE']),
            ('On the spot', ORANGE, ['GENERATE 90,10,,,3', 'QUEUE SPOTQ', 'PREEMPT MAN,PR', 'DEPART SPOTQ', 'ADVANCE 15,5', 'RETURN MAN', 'TERMINATE']),
            ('Timer', PURPLE, ['GENERATE 120000', 'TERMINATE 1']))
    for c, (name, col, blocks) in enumerate(cols):
        x = 15 + 200 * c
        label(s, x + 92, 30, name, col, 14)
        for k, t in enumerate(blocks):
            y = 48 + 60 * k
            blk(s, x, y, 185, 38, t, RED if t.split()[0] in ('PREEMPT', 'RETURN') else col, 12)
            if k:
                arrow(s, x + 92, y - 22, x + 92, y - 2)
    label(s, 410, 498, 'All three kinds of job share one facility, MAN. The red blocks interrupt him and give him back.', GREY, 13)
    save(s, 'm2-shop')


def draw_m3():
    rows = kiosk()
    s = Svg(760, 330, 'Timeline of six customers over 24 minutes. Customer 1 is served 0 to 5. Customer 2 waits 3 to 5 and is served 5 to 9. Customer 3 waits 4 to 9 and is served 9 to 12. '
                      'Customer 4 waits 9 to 12 and is served 12 to 16. Customer 5 is served 19 to 22. Customer 6 waits 20 to 22 and is served 22 to 24')

    def X(m):
        return 90 + m * 26.5
    s.rect(X(16), 32, X(19) - X(16), 232, '#f3f4f6')
    label(s, X(17.5), 52, 'idle', GREY, 13)
    for t in range(0, 25, 2):
        s.line(X(t), 32, X(t), 264, '#e5e7eb', 1)
        label(s, X(t), 282, str(t), INK, 12)
    for k, (a, b, _, d, w) in enumerate(rows):
        y = 40 + 37 * k
        label(s, 78, y + 18, str(k + 1), INK, 14, 'end')
        if w:
            s.rect(X(a), y, X(b) - X(a), 27, ORANGE, ORANGE, 1.5, 0.25)
            label(s, (X(a) + X(b)) / 2, y + 18, str(w), INK, 12)
        s.rect(X(b), y, X(d) - X(b), 27, BLUE, BLUE, 1.5, 0.35)
        label(s, (X(b) + X(d)) / 2, y + 18, str(d - b), INK, 12)
    label(s, 40, 25, 'customer', INK, 12)
    s.rect(250, 300, 16, 14, ORANGE, ORANGE, 1.5, 0.25)
    label(s, 272, 312, 'waiting', INK, 12, 'start')
    s.rect(350, 300, 16, 14, BLUE, BLUE, 1.5, 0.35)
    label(s, 372, 312, 'being served', INK, 12, 'start')
    label(s, 560, 312, 'time (minutes)', INK, 12, 'start')
    save(s, 'm3-kiosk')

    v = [5] + lcg(32)
    s = Svg(720, 340, 'The values X0 to X32 of the generator in order. Each of 0 to 31 appears once in X0 to X31, and X32 is 5 again, the same as the seed')
    p = Plot(s, 70, 40, 610, 230, 0, 33, 0, 32)
    p.axes(range(0, 33, 4), range(0, 33, 8), 'step', 'value')
    s.line(p.P(0, 5)[0], p.P(0, 5)[1], p.P(32, 5)[0], p.P(32, 5)[1], RED, 1.4, '6 4')
    for i, x in enumerate(v):
        p.dot(i, x, RED if i in (0, 32) else BLUE)
    label(s, 375, 26, 'All 32 values appear once, then step 32 gives the seed, 5, again', INK, 13)
    save(s, 'm3-period')

    s = Svg(700, 350, 'Bars of the daily profit: 16, 8, 16, 16 and 8 thousand naira. A line at 12.8 marks the simulated mean and a line at 14.4 marks the true mean')
    p = Plot(s, 80, 40, 440, 240, 0, 5, 0, 20)
    p.axes([], range(0, 21, 4), 'day (demand in brackets)', 'profit (thousand naira)')
    for k, (q, d) in enumerate(((16, 40), (8, 30), (16, 50), (16, 40), (8, 30))):
        x, y = p.P(k + 0.2, q)
        s.rect(x, y, 0.6 * 88, p.P(0, 0)[1] - y, BLUE, BLUE, 1.5, 0.35)
        label(s, x + 26, y - 7, str(q), INK, 13)
        label(s, x + 26, 298, f'{k + 1} ({d})', INK, 12)
    for m, col, t in ((12.8, RED, 'simulated mean 12.8'), (14.4, GREEN, 'true mean 14.4')):
        y = p.P(0, m)[1]
        s.line(80, y, 528, y, col, 2, '7 4')
        label(s, 534, y + 5, t, col, 13, 'start')
    save(s, 'm3-bakery')

    s = Svg(700, 360, 'The curve x squared plus 1 from 0 to 3, area shaded, with the four points at x = 0.6, 1.2, 1.5 and 2.7, and a dashed rectangle 3 wide and 3.835 high')
    p = Plot(s, 80, 40, 440, 250, 0, 3, 0, 10)
    p.axes([0, .5, 1, 1.5, 2, 2.5, 3], range(0, 11, 2), 'x', 'f(x)')
    xs = [3 * k / 100 for k in range(101)]
    pts = [p.P(x, x * x + 1) for x in xs]
    s.add('<path d="M {} L {} Z" fill="{}" fill-opacity="0.15"/>'.format(
        ' L '.join(f'{x:.1f} {y:.1f}' for x, y in pts), ' L '.join(f'{x:.1f} {y:.1f}' for x, y in (p.P(3, 0), p.P(0, 0))), BLUE))
    poly(p, xs, [x * x + 1 for x in xs], BLUE)
    x0, y0 = p.P(0, 3.835)
    s.path(f'M {x0} {p.P(0, 0)[1]} L {x0} {y0} L {p.P(3, 0)[0]} {y0} L {p.P(3, 0)[0]} {p.P(0, 0)[1]}', ORANGE, 2.2, dash='7 4')
    label(s, 530, y0 + 5, 'mean height 3.835', ORANGE, 13, 'start')
    label(s, 530, y0 + 25, 'area 3 × 3.835 = 11.505', ORANGE, 13, 'start')
    for R in (.2, .5, .9, .4):
        x = 3 * R
        p.dot(x, x * x + 1, RED, 5.5)
        px, py = p.P(x, x * x + 1)
        dx, dy, anchor = (12, 14, 'start') if R == .5 else (-8, -10, 'end')     # clear of the dashed line
        label(s, px + dx, py + dy, f'{x * x + 1:.2f}', RED, 12, anchor)
    save(s, 'm3-area')

    s = Svg(700, 350, 'Cooling tea: the exact curve from 90 falls towards 30 degrees, and the Euler points 90, 66, 51.6 and 42.96 lie below it. At 6 minutes the exact value is 48.07')
    p = Plot(s, 80, 40, 580, 240, 0, 8, 20, 100)
    p.axes(range(9), range(20, 101, 20), 'time (minutes)', 'temperature (°C)')
    xs = [8 * k / 200 for k in range(201)]
    p.curve([(0, 30), (8, 30)], GREY, 1.5, '6 4')
    poly(p, xs, [30 + 60 * math.exp(-0.2 * x) for x in xs], BLUE)
    e = euler(2, 3)
    p.curve([(2 * k, T) for k, T in enumerate(e)], ORANGE, 2)
    for k, T in enumerate(e):
        p.dot(2 * k, T, ORANGE, 5.5)
        if k:
            px, py = p.P(2 * k, T)
            label(s, px - 8, py + 20, f'{T:g}', ORANGE, 13, 'end')
    p.dot(6, 30 + 60 * math.exp(-1.2), BLUE)
    px, py = p.P(6, 48.07)
    label(s, px + 8, py - 8, 'exact 48.07', BLUE, 13, 'start')
    label(s, 655, p.P(0, 30)[1] + 18, 'the room, 30 °C', GREY, 12, 'end')
    save(s, 'm3-cooling')

    s = Svg(700, 350, 'Euler with a 12-minute step: 90, then minus 54, then 147.6 degrees, swinging wider about 30 degrees. The exact curve falls smoothly to 30')
    p = Plot(s, 80, 40, 580, 240, 0, 26, -80, 160)
    p.axes([0, 6, 12, 18, 24], range(-80, 161, 40), 'time (minutes)', 'temperature (°C)')
    xs = [26 * k / 200 for k in range(201)]
    p.curve([(0, 30), (26, 30)], GREY, 1.5, '6 4')
    poly(p, xs, [30 + 60 * math.exp(-0.2 * x) for x in xs], BLUE)
    e = euler(12, 2)
    p.curve([(12 * k, T) for k, T in enumerate(e)], RED, 2)
    for k, T in enumerate(e):
        p.dot(12 * k, T, RED, 5.5)
    for k, dx, dy, t, anchor in ((0, 12, 0, '90', 'start'), (1, 12, 8, '−54: frozen', 'start'), (2, -12, 0, '147.6: boiling', 'end')):
        px, py = p.P(12 * k, e[k])
        label(s, px + dx, py + dy, t, RED, 13, anchor)
    px, py = p.P(3.2, 30 + 60 * math.exp(-0.64))
    label(s, 190, py - 14, 'exact', BLUE, 13, 'start')
    save(s, 'm3-unstable')

    s = Svg(780, 330, 'Integrator diagram: F through a gain of 0.5 enters a summing point whose output is x double dot. An integrator gives x dot, a second integrator gives x. '
                      'x dot goes back through a gain of 3 and x through a gain of 4, both with minus signs')
    y = 90
    arrow(s, 25, y, 78, y)
    label(s, 40, y - 12, 'F', INK, 15)
    blk(s, 80, y - 22, 60, 44, '0.5', GREEN)
    arrow(s, 140, y, 216, y)
    label(s, 205, y - 14, '+', INK, 14)
    s.circle(232, y, 15, 'white', INK)
    label(s, 232, y + 5, 'Σ', INK, 14)
    arrow(s, 247, y, 338, y)
    label(s, 292, y - 12, 'ẍ', PURPLE, 16)
    blk(s, 340, y - 28, 70, 56, '∫', BLUE, 24)
    arrow(s, 410, y, 508, y)
    label(s, 459, y - 12, 'ẋ', PURPLE, 16)
    blk(s, 510, y - 28, 70, 56, '∫', BLUE, 24)
    arrow(s, 580, y, 730, y)
    label(s, 745, y + 5, 'x', PURPLE, 16)
    for x, yy, g, end, sx in ((459, 175, '3', 240, 248), (650, 260, '4', 224, 208)):
        s.circle(x, y, 4, INK)
        wire(s, x, y, x, yy)
        arrow(s, x, yy, 372, yy)
        blk(s, 310, yy - 20, 60, 40, g, ORANGE)
        wire(s, 310, yy, end, yy)
        arrow(s, end, yy, end, y + 15)
        label(s, sx, y + 34, '−', RED, 17)
    label(s, 390, 312, 'ẍ = 0.5F − 3ẋ − 4x', INK, 15)
    save(s, 'm3-integrators')


# ================================================================ the numbers

def nums_1():
    d = drill()
    near(d['util'], 0.991, 5e-4)
    near(1 / (1 - 0.9), 10)
    near(1 / (1 - 0.95), 20)
    return [(d['end'], '| 1362.205 minutes |'), (d['util'], '| 0.991 |'), (d['mean'], '| 13.501 minutes |'), (d['arrived'], '| Castings that arrived | 135 |'),
            (d['left'], '| Castings still waiting at the end | 35 |'), (d['longest'], '| Longest queue | 35 |'), (d['wait'], '| 166.9 minutes |'),
            (100 * d['util'], '99.1% of the time'), (13.5 / 10, r'\mathbf{1.35}'), (13.5 / 20, r'\mathbf{0.675}'), (100 * 13.5 / 20, '68% of the time'), (8 / 10, '0.8$'),
            (1 / (1 - .5), '2 service times'), (20000 / 5, '4,000 graduate each year')], ['`SEIZE DRILL` with `ENTER DRILLS`']


def nums_2():
    wn, w = 1 / math.sqrt(0.1 * 1e-5), math.sqrt(9.81 / 0.8)
    z = 1 / (2 * wn * 125 * 1e-5)
    over = math.exp(-z * math.pi / math.sqrt(1 - z * z))
    ts, ys = circuit()
    k = max(range(len(ys)), key=ys.__getitem__)
    near(ys[k], 0.2 * (1 + over), 1e-4)                             # the stepped model agrees with the formula
    rho = 600 / 2400 + 120 / 300 + 15 / 90
    near(shop(), rho, 0.005)                                        # and the simulated shop agrees with its load
    # the pendulum: check the final equation against the two force equations at made-up values
    th, dth, ddu, l, g, m = 0.7, 1.3, 2.1, 0.8, 9.81, 3.0
    ddth = (-ddu * math.cos(th) - g * math.sin(th)) / l
    ay = ddu + l * ddth * math.cos(th) - l * dth ** 2 * math.sin(th)
    az = l * ddth * math.sin(th) + l * dth ** 2 * math.cos(th)
    F = -m * ay / math.sin(th)
    near(m * az, F * math.cos(th) - m * g, 1e-9)
    # the circuit: check the final equation against the three it came from
    R, L, C, iL, d1, d2 = 125.0, 0.1, 1e-5, 0.03, 40.0, 9000.0
    v, dv = L * d1, L * d2
    near(R * (C * dv + iL) + v, R * L * C * d2 + L * d1 + R * iL, 1e-9)
    return [(0.006 * 250, r'\mathbf{1.5\ m}'), (w, r'\mathbf{3.50\ rad/s}'), (2 * math.pi / w, r'\mathbf{1.79\ s}'), (wn, r'\mathbf{1000\ rad/s}'), (2 * wn * 125 * 1e-5, '2.5}'),
            (z, r'\mathbf{0.4}'), (math.sqrt(1 - z * z), '0.9165'), (25 / 125, r'\mathbf{0.2\ A}'), (over, r'\mathbf{0.254}'), (ys[k], r'\mathbf{0.251\ A}'), (1000 * ts[k], '3.4 milliseconds'),
            (40 * 60, 'is 2400 minutes'), (2000 * 60, 'GENERATE   120000'), (15 / 90, '0.167'), (rho, r'\mathbf{0.817}'), (100 * rho, '82% of the time')], ['**11:15**']


def nums_3():
    r = kiosk()
    rows = [f'| {i + 1} | {a} | {b} | {s} | {d} | {w} |' for i, (a, b, s, d, w) in enumerate(r)]
    n, B, T = 6, sum(x[2] for x in r), r[-1][3]
    xs = [5] + lcg(5)
    for i in range(1, 6):
        q = math.floor(xs[i] / 32 * 1e4 + 0.5) / 1e4
        rows.append(f'| {i} | {13 * xs[i - 1] + 11} | {xs[i]} | {q:.4f} |')
    assert sorted(lcg(32)) == list(range(32)) and lcg(32)[-1] == 5
    profits = []
    for i, u in enumerate((43, 8, 91, 65, 17)):
        dem = 30 if u < 20 else 40 if u < 70 else 50
        sales, scrap = 1000 * min(dem, 40), 200 * max(40 - dem, 0)
        profits.append(sales + scrap - 24000)
        rows.append(f'| {i + 1} | {u:02d} | {dem} | {sales:,} | {scrap:,} | 24,000 | {profits[-1]:,} |')
    fs = [(3 * R) ** 2 + 1 for R in (.2, .5, .9, .4)]
    rows += [f'| {R} | {3 * R:.1f} | {f:.2f} |' for R, f in zip((.2, .5, .9, .4), fs)]
    near(3 ** 3 / 3 + 3, 12)
    area = 3 * sum(fs) / 4
    e, big, ex = euler(2, 3), euler(12, 2), 30 + 60 * math.exp(-1.2)
    # the rearranged spring equation, at made-up values
    x, v, F = 0.4, 1.7, 5.0
    near(2 * (0.5 * F - 3 * v - 4 * x) + 6 * v + 8 * x, F)
    return [(sum(x[4] for x in r) / n, r'\mathbf{2\ minutes}'), (sum(x[3] - x[0] for x in r) / n, r'\mathbf{5.5\ minutes}'), (B, '21}{24}'), (B / T, r'\mathbf{0.875}'),
            (B / n, '3.5$ minutes'), (sum(profits), '64000}{5}'), (sum(profits) / 5, r'\mathbf{12{,}800\ naira}'), (.2 * 8000 + .8 * 16000, '14{,}400$ naira'),
            (sum(fs) / 4, '3.835 '), (area, r'\mathbf{11.505}'), (area - 12, r'\mathbf{-0.495}'), (100 * (12 - area) / 12, '4% too low'), (.8 / .2, r'\mathbf{4}'),
            (16 * 50, r'\mathbf{800\ runs}'), (e[1], r'\mathbf{66\ ^\circ C}'), (e[2], r'\mathbf{51.6\ ^\circ C}'), (e[3], r'\mathbf{42.96\ ^\circ C}'), (ex, r'\mathbf{48.07\ ^\circ C}'),
            (e[3] - ex, r'\mathbf{-5.11\ ^\circ C}'), (big[1], r'\mathbf{-54\ ^\circ C}'), (big[2], r'\mathbf{147.6\ ^\circ C}'), (1 - 0.2 * 12, '-1.4'), (2 / 0.2, '10 minutes')], rows


# ================================================================ the papers

def check_paper(n):
    with open(PAPER % n) as f:
        text = f.read()
    for bit in ('minutes: 120\n', 'choose: 4\n', 'out of 60 marks'):
        assert bit in text, (n, bit)
    qs = re.split(r'^## (?:Question \d|About.*)\n', text, flags=re.M)[1:-1]
    assert [sum(int(m) for m in re.findall(r'<!-- q: [^\n]*marks="(\d+)"', q)) for q in qs] == [15] * 5, n
    bad = []
    ids = re.findall(r'<!-- q: \w+ id="([0-9a-f]{8})"', text)
    parts = re.findall(r'marks="(\d+)" -->\n(.*?)<details><summary>Solution</summary>(.*?)</details>', text, re.S)
    assert len(ids) == len(set(ids)) == len(parts)
    for m, body, sol in parts:
        if re.findall(r'\((\d+) marks?\)', body) != [m]:
            bad.append((n, 'question marks', body[:70]))
        given = [int(x) for x in re.findall(r'\((\d+) marks?[^)]*\)', sol)]
        if sum(given) != int(m):
            bad.append((n, 'solution marks', body[:70], m, given))
        if '**Revise:**' not in sol:
            bad.append((n, 'no Revise line', body[:70]))
    for block in re.findall(r'\\begin\{aligned\}(.*?)\\end\{aligned\}', text, re.S):
        if '&&' in block.strip().split('\n')[-1]:
            bad.append((n, 'note on the last line', block.strip()[-70:]))
    pics = re.findall(r'\]\(\.\./\.\./([^)]+\.svg)\)', text)
    bad += [(n, 'no picture', i) for i in pics if not os.path.exists(i)]
    bad += [(n, 'no lesson', k) for k in re.findall(r'\[\[([^|\]#]+)', text) if not os.path.exists(k + '.md')]
    answers, rows = globals()[f'nums_{n}']()
    for value, shown in answers:
        num = re.search(r'-?\d+(\.\d+)?', shown.replace('{,}', '').replace(',', '')).group(0)
        places = len(num.split('.')[1]) if '.' in num else 0
        if abs(value - float(num)) > 0.5 * 10 ** -places + 1e-9:
            bad.append((n, 'wrong number', value, shown))
        if shown not in text:
            bad.append((n, 'not printed', shown))
    bad += [(n, 'row not printed', r) for r in rows if r not in text]
    return len(answers) + len(rows), len(pics), bad


if __name__ == '__main__':
    for draw in (draw_m1, draw_m2, draw_m3):
        draw()
    done = [check_paper(k) for k in (1, 2, 3)]
    problems = [b for *_, bs in done for b in bs]
    for b in problems:
        print(b)
    print(f'SSG 418 mocks: {sum(a for a, *_ in done)} answers, {sum(b for _, b, _ in done)} pictures, {len(problems)} problems')
    sys.exit(bool(problems))
