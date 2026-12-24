"""Draw the pictures for the SSG 513 mock exams made from real papers, and check every number and mark in them.

    python3 scripts/diagrams/ssg513_mocks.py      # run from the vault root

The papers are old-unilag-systems-engineering/500l/ssg-513-mock-exam-1.md (2025/26), -2.md (2024/25) and -3.md
(2023/24). The checks work each table out again and look for its rows in the papers, so a changed figure fails here.
Mocks 4 and 5 are ours; planning_scheduling.py checks those. Output: planning-and-scheduling/images/ssg513-*.svg.
"""
import math
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ps_calc import aoa, brooks, caf_table, close, cpm, crash_table, paths, phi, slope, te, var  # noqa: E402
from planning_scheduling import (CRANEBURG, ORANGE, OUT, PERT_AJ, PIX, PRE_1920, SOFTWARE, SW_CRASH,  # noqa: E402
                                 SW_CRASH_ACTS, TASKS_1920, Plot, aoa_graph, aon)
from svgkit import ACCENT, INK, Svg  # noqa: E402

FOLDER = 'old-unilag-systems-engineering/500l'

# ================================================================ the data in the papers

REFINERY = {'A': (1, 2, 24), 'B': (2, 3, 16), 'C': (2, 6, 16), 'D': (2, 8, 40), 'E': (2, 9, 24), 'F': (3, 4, 16),
            'G': (3, 5, 8), 'H': (4, 5, 0), 'I': (5, 7, 6), 'J': (6, 7, 0), 'K': (6, 14, 12), 'L': (7, 14, 36),
            'M': (8, 14, 8), 'N': (9, 10, 16), 'O': (9, 13, 4), 'P': (10, 11, 16), 'Q': (10, 12, 24),
            'R': (11, 12, 0), 'S': (12, 13, 8), 'T': (13, 14, 16), 'U': (14, 15, 8)}
REF_NET = {(i, j): d for i, j, d in REFINERY.values()}
BIG = {(1, 2): 1, (2, 3): 10, (2, 4): 4, (2, 12): 1, (2, 15): 3, (3, 22): 28, (4, 5): 7, (4, 6): 6, (5, 7): 9,
       (6, 7): 8, (7, 8): 1, (8, 9): 1, (9, 10): 1, (9, 22): 3, (10, 11): 1, (11, 22): 0, (12, 13): 3, (12, 14): 18,
       (13, 22): 1, (14, 22): 24, (15, 16): 1, (15, 18): 1, (16, 17): 24, (16, 19): 0, (17, 22): 36, (18, 19): 0,
       (18, 21): 20, (19, 20): 2, (20, 22): 11, (21, 22): 30, (22, 23): 1}
ELIB = {'A': (1, 5, 9, []), 'B': (5, 6, 7, []), 'C': (2, 3, 4, ['A']), 'D': (2, 5, 8, ['A']), 'E': (1, 4, 7, ['B']),
        'F': (1, 2, 3, ['C', 'D']), 'G': (1, 1, 1, ['E']), 'H': (3, 4, 5, ['G']), 'I': (1, 3, 5, ['F', 'G']),
        'J': (1, 1, 1, ['H']), 'K': (2, 7, 12, ['I', 'J'])}
COSTS = {'A': (80, 100, 150), 'B': (40, 50, 75), 'C': (200, 200, 200), 'D': (50, 60, 60), 'E': (30, 40, 60)}
PROJECTS = [(1.45, 2.13, 1.42), (1.62, 1, 1.58), (1, 2.13, 1), (1.89, 2.67, 3.35), (2.17, 3.33, 2.78),
            (2.12, 3.38, 2.78), (2.49, 3.67, 1.34), (2.51, 3.88, 2.37), (3.7, 3.61, 3.34), (3.58, 3.56, 4.22),
            (4.44, 3.78, 3.54), (6.39, 3.88, 5.74)]                      # cost, P(success), payoff
ABCD = {'2025': {'A': (3, 1, 4000, 14000), 'B': (7, 3, 1000, 11000), 'C': (4, 2, 4000, 18000), 'D': (5, 2, 2000, 13000)},
        'older': {'A': (4, 2, 4000, 14000), 'B': (8, 5, 1000, 11000), 'C': (5, 4, 4000, 18000), 'D': (5, 3, 2000, 13000)}}
ABCD_PRE = {'A': [], 'B': ['A'], 'C': ['A'], 'D': ['C']}
SW_AOA = {(1, 2): 5, (2, 4): 3, (2, 3): 2, (3, 4): 0, (4, 6): 2, (3, 5): 1, (6, 7): 4, (5, 7): 4}
SW_NAME = {(1, 2): 'A', (2, 4): 'B', (2, 3): 'C', (3, 4): 'dummy', (4, 6): 'D', (3, 5): 'E', (6, 7): 'F', (5, 7): 'G'}
DEV_AOA = {(1, 2): 3, (1, 3): 5, (1, 4): 7, (2, 5): 8, (3, 6): 5, (4, 7): 5, (6, 8): 4, (7, 8): 5, (5, 9): 6, (8, 9): 4}
DEV_NAME = dict(zip(DEV_AOA, 'ABCDEFGHIJ'))


# ================================================================ table rows, worked out from the data

def g(x, places=2):
    """A number the way the papers print it: no trailing zeros."""
    s = f'{x:.{places}f}'
    return s.rstrip('0').rstrip('.') if '.' in s else s


def event_rows(net):
    """| event | earliest | latest |, with the sum that gives each."""
    early, late, _, T = aoa(net)
    rows = []
    for e in sorted(early):
        ins = [(early[i], d) for (i, j), d in net.items() if j == e]
        outs = [(late[j], d) for (i, j), d in net.items() if i == e]
        first = '0' if not ins else _pick('max', [f'{a} + {d}' for a, d in ins], [a + d for a, d in ins])
        last = f'{T}' if not outs else _pick('min', [f'{a} - {d}' for a, d in outs], [a - d for a, d in outs])
        rows.append(f'| {e} | ${first}$ | ${last}$ |')
    return rows


def _pick(how, sums, values):
    best = {'max': max, 'min': min}[how](values)
    if len(sums) == 1:
        return f'{sums[0]} = {best}'
    return f'\\{how}({", ".join(sums)}) = {best}'


def activity_rows(net, names=None):
    """| activity | time | ES | EF | LS | LF | float |, critical ones in bold."""
    _, _, acts, _ = aoa(net)
    rows = []
    for (i, j), v in acts.items():
        lab = f'{names[(i, j)]} ({i}-{j})' if names else f'{i}-{j}'
        lab = f'**{lab}**' if v['TF'] == 0 else lab
        rows.append(f"| {lab} | {net[(i, j)]} | {v['ES']} | {v['EF']} | {v['LS']} | {v['LF']} | {v['TF']} |")
    return rows


def pert_rows(acts):
    return [f'| {k} | {a}, {m}, {b} | {g(te(a, m, b))} | {g(var(a, b), 3)} |' for k, (a, m, b, _) in acts.items()]


def path_table(acts):
    """[(path, expected time, variance)], longest first, for a PERT network."""
    ps = paths({k: (te(*v[:3]), v[3]) for k, v in acts.items()})
    out = [(p, t, sum(var(acts[k][0], acts[k][2]) for k in p.split('-'))) for p, t in ps]
    return sorted(out, key=lambda r: -r[1])


def ref_paths():
    """Every path through the refinery network, by activity letter, longest first."""
    out = []

    def walk(e, letters, length):
        nxt = [(k, v) for k, v in REFINERY.items() if v[0] == e]
        if not nxt:
            out.append(('-'.join(letters), length))
        for k, (_, j, d) in nxt:
            walk(j, letters + [k], length + d)
    walk(1, [], 0)
    return sorted(out, key=lambda r: -r[1])


def score(cost, p, payoff):
    return (p + 2 * payoff) / cost


def score_rows():
    ranked = sorted(range(12), key=lambda i: -score(*PROJECTS[i]))
    rank = {i: r + 1 for r, i in enumerate(ranked)}
    return [f'| {i + 1} | {g(c)} | {g(p)} | {g(pay)} | {g(p + 2 * pay)} | {score(c, p, pay):.2f} | {rank[i]} |'
            for i, (c, p, pay) in enumerate(PROJECTS)]


def caf_rows():
    c = caf_table(TASKS_1920, [8, 10], 0.6)
    raf = [f"| {k} | {v['t']:.3f} | {v['RAF']:.3f} | {v['sRAF']:.1f} |" for k, v in c.items()]
    saf = [f"| {k} | {v['t']:.3f} | {v['s']:.3f} | {v['st']:.3f} | {v['sSAF']:.1f} |" for k, v in c.items()]
    caf = [f"| {k} | {v['sRAF']:.1f} | {v['sSAF']:.1f} | {v['CAF']:.1f} | {v['sCAF']:.1f} |" for k, v in c.items()]
    return raf, saf, caf


def cost_rows():
    return [f'| {k} | {a}, {m}, {b} | {te(a, m, b):.2f} | {var(a, b):.2f} |' for k, (a, m, b) in COSTS.items()]


def money(x):
    return f'{x:,.0f}'.replace(',', '{,}')


# ================================================================ the checks

def paper(n):
    with open(f'{FOLDER}/ssg-513-mock-exam-{n}.md') as f:
        return f.read()


def has(text, *bits):
    for b in bits:
        assert b in text, b


def check_shape(n, marks, choose):
    """The marks per question, the marks printed in each part, and the paper's total."""
    text = paper(n)
    has(text, 'minutes: 150\n', f'choose: {choose}\n', 'out of 100 marks', '2 hours 30 minutes')
    questions = re.split(r'^## Question \d\n', text, flags=re.M)[1:]
    assert [sum(int(m) for m in re.findall(r'marks="(\d+)"', q)) for q in questions] == marks, n
    for m, body in re.findall(r'marks="(\d+)"[^>]*-->\n(.*?)<details>', text, re.S):
        printed = [int(x) for x in re.findall(r'\((\d+) marks?\)', body)]
        assert sum(printed) == int(m), (n, m, printed)
    for m, sol in re.findall(r'marks="(\d+)".*?<summary>Solution</summary>(.*?)</details>', text, re.S):
        given = [float(x) for x in re.findall(r'\((\d+(?:\.\d+)?) marks?(?: each[^)]*)?\)', sol)]
        assert given and sum(given) == int(m), (n, m, given, sol[:80])
        assert '**Revise:**' in sol
    for block in re.findall(r'\\begin\{aligned\}\n(.*?)\n\\end', text, re.S):
        lines = block.split('\n')
        assert '\\text{' in lines[0] and '&&' not in lines[-1], lines     # notes say the next step; the answer has none


def check_pert_aj(text):
    has(text, *pert_rows(PERT_AJ))
    p = path_table(PERT_AJ)
    assert [(a, t) for a, t, _ in p] == [('A-D-G-H-J', 20), ('A-C-H-J', 19), ('A-C-F-J', 16), ('A-B-E-I-J', 14)]
    assert close(p[0][2], 5.556, 1e-3)
    sd = math.sqrt(p[0][2])
    assert close(sd, 2.357, 1e-3)
    for T, z, prob in ((21, 0.42, 0.664), (24, 1.70, 0.955), (30, 4.24, 1.0)):
        assert close((T - 20) / sd, z, 6e-3) and close(phi((T - 20) / sd), prob, 6e-4), T
    has(text, '5.556', '2.357', '0.664', '0.955', '4.24')


def check_elib(text):
    has(text, *pert_rows(ELIB))
    p = path_table(ELIB)
    assert [(a, t) for a, t, _ in p] == [('B-E-G-H-J-K', 23), ('A-D-F-I-K', 22), ('B-E-G-I-K', 21), ('A-C-F-I-K', 20)]
    total = 1
    for name, t, v in p:
        z = (25 - t) / math.sqrt(v)
        has(text, f'| {name} | {g(t)} | {v:.3f} | {z:.2f} | {phi(z):.4f} |')
        total *= phi(z)
    assert close(total, 0.716, 5e-4)


def check_abcd(text, which, fixed, T, total):
    d = ABCD[which]
    r, got = cpm({k: (d[k][0], ABCD_PRE[k]) for k in d})
    assert got == T and [k for k in r if r[k]['TF'] == 0] == ['A', 'C', 'D']
    has(text, *(f'| {k} | {tn} | {tc} | {cn:,} | {cc:,} |'.replace('| ' + str(tn), f"| {ABCD_PRE[k][0] if ABCD_PRE[k] else '-'} | {tn}", 1)
                for k, (tn, tc, cn, cc) in d.items()))
    has(text, *(money(slope(*d[k])) for k in d))
    assert sum(v[2] for v in d.values()) + fixed * T == total
    has(text, money(total))


def check_software(text):
    rows = crash_table(SW_CRASH_ACTS, SW_CRASH, 100)
    assert [r[:3] for r in rows] == [(14, 1900, 3300), (13, 1950, 3250), (12, 2000, 3200), (11, 2100, 3200),
                                     (10, 2400, 3400), (9, 2700, 3600)]
    has(text, *(f'| {d} | {c or "none"} | {dc:,.0f} | {100 * d:,} | {tc:,.0f} |' for d, dc, tc, c in rows))
    full = {k: (SW_CRASH[k][0], v[1]) for k, v in SW_CRASH_ACTS.items()}
    assert sorted(paths(full), key=lambda p: -p[1])[0] == ('A-B-D-F', 9) and cpm(full)[1] == 9
    assert sorted(n for _, n in paths(full)) == [8, 8, 9]
    assert sum(v[2] for v in SW_CRASH.values()) == 2825
    assert aoa(SW_AOA)[3] == 14
    assert {k: slope(SW_CRASH_ACTS[k][0], *SW_CRASH[k]) for k in 'ABCDFG'} == \
        {'A': 100, 'B': 50, 'C': 125, 'D': 50, 'F': 200, 'G': 100}


def check_parameter():
    for t in (1.0, 1.4, 2.0):
        a, m, b, T = t * t - t, t, t * t + t, t * t + 2 * t
        assert a <= m <= b and close(te(a, m, b), (t * t + 2 * t) / 3) and close((b - a) / 6, t / 3)
        assert close((T - te(a, m, b)) / ((b - a) / 6), 2 * (t + 2))


def check_mock1():
    text = paper(1)
    check_shape(1, [25] * 6, 4)
    check_parameter()
    for x, h in ((4, 8), (5, 6), (2.5, 7)):
        W = x * (h + 2) + (x - 1) * (h - 1) + (x + 2) * h / 2 + (x + 3) * (h + 4)
        assert close(W, 3.5 * x * h + 5 * x + 3 * h + 13)
    h = (374 - 10 * 4) / (7 * 4 + 6)
    assert close(h, 9.8235, 1e-4) and close(3.5 * 4 * h + 5 * 4 + 3 * h + 13, 200)
    check_pert_aj(text)
    check_elib(text)
    assert aoa(CRANEBURG)[3] == 36
    has(text, *event_rows(CRANEBURG), *activity_rows(CRANEBURG))
    for rows in caf_rows():
        has(text, *rows)
    c = caf_table(TASKS_1920, [8, 10], 0.6)
    s = brooks({k: (c[k]['t'], PRE_1920[k], TASKS_1920[k][3]) for k in c}, [8, 10], {k: c[k]['sCAF'] for k in c})
    has(text, *(f'| {k} | {st:.2f} | {fi:.2f} |' for k, (st, fi) in sorted(s.items(), key=lambda kv: (kv[1], kv[0]))))
    assert close(max(f for _, f in s.values()), 30.833, 1e-3)
    assert close(cpm({k: (c[k]['t'], PRE_1920[k]) for k in c})[1], 13.333, 1e-3)
    check_abcd(text, '2025', 4500, 12, 65000)
    check_software(text)


def check_mock2():
    text = paper(2)
    check_shape(2, [40, 30, 30, 30, 30], 3)
    check_parameter()
    p = ref_paths()
    assert len(p) == 8 and p[0] == ('A-E-N-Q-S-T-U', 120) and p[1] == ('A-E-N-P-R-S-T-U', 112)
    has(text, *(f'| {a} | {n} |' for a, n in p[1:]))
    has(text, *event_rows(REF_NET), *activity_rows(REF_NET, {(i, j): k for k, (i, j, _) in REFINERY.items()}))
    has(text, *score_rows())
    check_elib(text)
    assert aoa(DEV_AOA)[3] == 21 and sorted(n for _, n in paths(SOFTWARE)) == [17, 18, 21]
    has(text, *event_rows(DEV_AOA), *activity_rows(DEV_AOA, DEV_NAME))
    assert 6 * 8 + 4 * 6 + 5 * 6 + 3 * 4 == 114
    check_abcd(text, 'older', 3500, 14, 60000)


def check_mock3():
    text = paper(3)
    check_shape(3, [40, 30, 30, 30, 30], 3)
    check_software(text)
    check_abcd(text, 'older', 3500, 14, 60000)
    has(text, *event_rows(CRANEBURG), *activity_rows(CRANEBURG))
    assert len(BIG) == 31
    early, _, acts, T = aoa(BIG)
    assert T == 66 and [k for k, v in acts.items() if v['TF'] == 0] == \
        [(1, 2), (2, 15), (15, 16), (16, 17), (17, 22), (22, 23)]
    has(text, *('|'.join(r.split('|')[:3]) + '|' for r in event_rows(BIG)))
    mean, v = sum(te(*c) for c in COSTS.values()), sum(var(c[0], c[2]) for c in COSTS.values())
    assert close(mean, 457.5) and close(v, 197.92, 5e-3) and close(math.sqrt(v), 14.07, 5e-3)
    lo, hi = (450 - mean) / math.sqrt(v), (500 - mean) / math.sqrt(v)
    assert close(lo, -0.53, 5e-3) and close(hi, 3.02, 5e-3)
    assert close(phi(lo), 0.297, 5e-4) and close(phi(hi), 0.9987, 5e-5) and close(phi(hi) - phi(lo), 0.702, 5e-4)
    has(text, *cost_rows(), '0.9987 - 0.297', '0.702')
    check_pert_aj(text)


# ================================================================ the pictures

def network(net, name, title, names=None, dummies=()):
    early, late, acts, _ = aoa(net)
    lab = {ij: (f'{names[ij]} {d}' if names and names[ij] != 'dummy' else 'dummy' if ij in dummies else f'{d}')
           for ij, d in net.items()}
    aoa_graph(lab, name, title, dummies=dummies, crit={ij for ij, v in acts.items() if v['TF'] == 0},
              event_labels={e: f'{e}\\n{early[e]} | {late[e]}' for e in early})


def draw_networks():
    network(REF_NET, 'ssg513-refinery.svg', 'The refinery arrow network, events 1 to 15 with earliest and latest times; '
            'the critical path A-E-N-Q-S-T-U is orange and takes 120 hours',
            {(i, j): k for k, (i, j, _) in REFINERY.items()}, {(4, 5), (6, 7), (11, 12)})
    network(BIG, 'ssg513-big-network.svg', 'The 23-event construction network with earliest and latest times; the '
            'critical path 1-2-15-16-17-22-23 is orange and takes 66', dummies={(11, 22), (16, 19), (18, 19)})
    network(SW_AOA, 'ssg513-software-aoa.svg', 'Arrow diagram of the software project: a dummy runs from event 3 to '
            'event 4 so that D waits for both B and C; A-B-D-F is critical at 14 days', SW_NAME, {(3, 4)})
    network(DEV_AOA, 'ssg513-softdev-aoa.svg', 'Arrow diagram of the ten-task software project, events 1 to 9; '
            'C-F-H-J is critical at 21 weeks', DEV_NAME)
    for key, name in (('2025', 'ssg513-abcd-2025.svg'), ('older', 'ssg513-abcd.svg')):
        d = ABCD[key]
        net = {(1, 2): d['A'][0], (2, 3): d['C'][0], (3, 4): d['D'][0], (2, 4): d['B'][0]}
        network(net, name, f'Arrow diagram: A from 1 to 2, C from 2 to 3, D from 3 to 4 and B from 2 to 4; A-C-D is '
                f'critical at {aoa(net)[3]} days', {(1, 2): 'A', (2, 3): 'C', (3, 4): 'D', (2, 4): 'B'})


def node(i, j):
    return f'N{i}_{j}'


def draw_nodes():
    real = {ij: d for ij, d in CRANEBURG.items() if ij != (1, 2)}
    acts = {node(i, j): (d, [node(a, b) for (a, b) in real if b == i]) for (i, j), d in real.items()}
    r, T = cpm(acts)
    assert T == 36
    aon(acts, 'ssg513-cappa-aon.svg', 'The same network with activities in boxes: 1-3, 3-5, 5-6, 6-8 and 8-9 are '
        'critical and add up to 36 days', labels={node(i, j): f'{i}-{j}   {d}' for (i, j), d in real.items()},
        crit=[k for k, v in r.items() if v['TF'] == 0])
    for acts, name, title in (
            (PERT_AJ, 'ssg513-pert-aj.svg', 'The A to J network with expected times in boxes; A-D-G-H-J is critical at 20 days'),
            (ELIB, 'ssg513-elibrary.svg', 'The A to K network with expected times in boxes; B-E-G-H-J-K is critical at 23 days')):
        net = {k: (te(*v[:3]), v[3]) for k, v in acts.items()}
        r, _ = cpm(net)
        aon(net, name, title, crit=[k for k, v in r.items() if close(v['TF'], 0)])


def normal(name, title, mu, sd, lo, hi, ticks, shade, marks, xlab, note):
    s = Svg(640, 300, title)
    top = 1 / (sd * math.sqrt(2 * math.pi))
    p = Plot(s, 60, 34, 540, 196, lo, hi, 0, top * 1.12)
    p.axes(ticks, [], xlab, '')

    def f(x):
        return top * math.exp(-((x - mu) / sd) ** 2 / 2)
    a, b = max(shade[0], lo), min(shade[1], hi)
    xs = [a + (b - a) * i / 200 for i in range(201)]
    d = 'M ' + ' L '.join(f'{p.P(x, y)[0]:.1f} {p.P(x, y)[1]:.1f}' for x, y in [(a, 0)] + [(x, f(x)) for x in xs] + [(b, 0)])
    s.path(d + ' Z', 'none', fill='#bfdbfe')
    p.curve([(lo + (hi - lo) * i / 300, f(lo + (hi - lo) * i / 300)) for i in range(301)], PIX, width=2.6)
    for x, lab, col, height, side in marks:
        px, y0 = p.P(x, 0)
        _, y1 = p.P(x, top * height)
        s.line(px, y0, px, y1, color=col, width=1.5, dash='4,4')
        s.text(px + {'start': 6, 'end': -6, 'middle': 0}[side], y1 - 5, lab, size=12, color=col, weight='bold', anchor=side)
    s.text(*p.P(note[0], top * note[1]), note[2], size=13, weight='bold')
    s.save(name, OUT)


def draw_curves():
    normal('ssg513-parameter.svg', 'Normal curve for t = 1: the expected time is 1, and the deadline 3 is six standard '
           'deviations to the right, so almost all of the area is before it', 1, 1 / 3, 0, 3.4, [0, 1, 2, 3], (0, 3),
           [(1, 'expected time 1', INK, 1, 'middle'), (3, 'deadline 3', ORANGE, 0.45, 'middle')], 'time when t = 1',
           (2.1, 0.62, '6 standard deviations apart'))
    v = sum(var(c[0], c[2]) for c in COSTS.values())
    normal('ssg513-cost-450-500.svg', 'Normal curve for the total cost with mean 457.5 naira; the area between 450 and 500 '
           'is shaded and is about 0.70', 457.5, math.sqrt(v), 410, 510, range(410, 511, 10), (450, 500),
           [(450, '450', ORANGE, 0.95, 'end'), (457.5, 'mean 457.5', INK, 1, 'start'), (500, '500', ORANGE, 0.3, 'middle')],
           'total cost (naira)', (464, 0.35, '0.70'))


def draw_workload():
    """Each engineer's workload is a rectangle: days along the bottom, hours per day up the side."""
    s = Svg(700, 300, "Four rectangles, one per engineer, days across and hours a day up: Ayomide x by h + 2, Bisola "
                      "x - 1 by h - 1, Caroline x + 2 by half of h, Daniel x + 3 by h + 4; the workload is the total area")
    s.text(350, 24, 'Workload = area of each rectangle (drawn for x = 4, h = 8)', size=14, weight='bold')
    x0, base = 70, 250
    for i, (who, days, hours, a, b) in enumerate((('Ayomide', 4, 10, 'x', 'h + 2'), ('Bisola', 3, 7, 'x - 1', 'h - 1'),
                                                  ('Caroline', 6, 4, 'x + 2', 'h / 2'), ('Daniel', 7, 12, 'x + 3', 'h + 4'))):
        w, h = days * 22, hours * 15
        s.rect(x0, base - h, w, h, (PIX, ACCENT, ORANGE, '#7c3aed')[i], opacity=0.35, stroke=INK)
        s.text(x0 + w / 2, base - h - 8, who, size=13, weight='bold')
        s.text(x0 + w / 2, base + 18, f'{a} days', size=12.5)
        s.text(x0 - 6, base - h / 2 + 4, b, size=12.5, anchor='end')
        x0 += w + 62
    s.save('ssg513-workload.svg', OUT)


def draw_scores():
    s = Svg(660, 400, 'Scores of the twelve projects in order: project 4 scores 4.96, 6 scores 4.22, 3 scores 4.13 and 5 '
                      'scores 4.10, then the rest down to 2.40 or so; the best three are highlighted')
    s.text(330, 24, 'Score = (P(success) + 2 x payoff) / cost', size=14, weight='bold')
    order = sorted(range(12), key=lambda i: -score(*PROJECTS[i]))
    for r, i in enumerate(order):
        v, y = score(*PROJECTS[i]), 42 + r * 29
        s.text(120, y + 15, f'Project {i + 1}', size=12.5, anchor='end')
        s.rect(130, y, v * 90, 21, ORANGE if r < 3 else PIX)
        s.text(136 + v * 90, y + 15, f'{v:.2f}', size=12.5, anchor='start', weight='bold' if r < 3 else 'normal')
    s.save('ssg513-scores.svg', OUT)


def main():
    draw_networks()
    draw_nodes()
    draw_curves()
    draw_workload()
    draw_scores()
    for check in (check_mock1, check_mock2, check_mock3):
        check()
    print('all SSG 513 real-paper mock numbers check out')


if __name__ == '__main__':
    main()
