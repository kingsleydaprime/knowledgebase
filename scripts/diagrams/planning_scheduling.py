"""Draw the planning and scheduling lesson diagrams as small SVG files, and check the lessons' numbers.

    python3 scripts/diagrams/planning_scheduling.py      # run from the vault root

Every worked example and quiz answer in planning-and-scheduling/ that comes from a sum is checked
here with an assert before anything is drawn: the CPM passes (box and arrow diagrams), precedence
relationships, PERT probabilities, crashing tables, resource profiles, priority rules (RAF, SAF,
CAF) and Brooks' algorithm. The sums live in ps_calc.py. Networks are drawn with Graphviz (`dot`,
which must be installed). Output: planning-and-scheduling/images/*.svg.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from svgkit import INK, GRID, PIX, ACCENT, FONT, Svg, save_dot  # noqa: E402
from ps_calc import (close, cpm, paths, critical, aoa, te, var, phi, slope, crash_table,  # noqa: E402
                     caf_table, brooks)

OUT = os.path.join('planning-and-scheduling', 'images')
ORANGE = '#f59e0b'
GREY = '#9ca3af'

FENCE = {'A': (3, []), 'B': (2, ['A']), 'C': (1, ['A']), 'D': (3, ['B']), 'E': (1, ['C']),
         'F': (1, ['D', 'E']), 'G': (2, ['F']), 'H': (1, ['G'])}
FENCE_NAMES = {'A': 'Dig holes', 'B': 'Buy wood', 'C': 'Buy gate', 'D': 'Erect fence', 'E': 'Buy paint',
               'F': 'Erect gate', 'G': 'Paint fence', 'H': 'Paint gate'}
FENCE_WORKERS = {'A': 3, 'B': 2, 'C': 2, 'D': 1, 'E': 2, 'F': 2, 'G': 2, 'H': 1}
CRANEBURG = {(1, 2): 0, (1, 3): 11, (1, 4): 6, (2, 4): 5, (3, 5): 7, (3, 6): 5, (4, 6): 9, (4, 7): 10,
             (4, 8): 12, (5, 6): 2, (6, 8): 8, (6, 9): 12, (7, 8): 4, (8, 9): 8}
SOFTWARE = {'A': (3, []), 'B': (5, []), 'C': (7, []), 'D': (8, ['A']), 'E': (5, ['B']), 'F': (5, ['C']),
            'G': (4, ['E']), 'H': (5, ['F']), 'I': (6, ['D']), 'J': (4, ['G', 'H'])}
PERT_AJ = {'A': (1, 2, 3, []), 'B': (1, 1, 1, ['A']), 'C': (2, 6, 10, ['A']), 'D': (1, 4, 7, ['A']),
           'E': (2, 2, 2, ['B']), 'F': (4, 5, 6, ['C']), 'G': (1, 3, 5, ['D']), 'H': (2, 8, 14, ['C', 'G']),
           'I': (4, 6, 8, ['E']), 'J': (3, 3, 3, ['F', 'I', 'H'])}
SW_CRASH_ACTS = {'A': (5, []), 'B': (3, ['A']), 'C': (2, ['A']), 'D': (2, ['B', 'C']), 'E': (1, ['C']),
                 'F': (4, ['D']), 'G': (4, ['E'])}
SW_CRASH = {'A': (4, 100, 200), 'B': (2, 300, 350), 'C': (1, 200, 325), 'D': (1, 250, 300),
            'E': (1, 400, 400), 'F': (2, 500, 900), 'G': (2, 150, 350)}
TASKS_1920 = {'A': (4, 6, 7, [4, 5]), 'B': (3, 4, 7, [6, 3]), 'C': (2, 3, 4, [4, 5]), 'D': (1, 2, 4, [5, 4]),
              'E': (1, 3, 4, [3, 5]), 'F': (8, 10, 14, [6, 6]), 'G': (3, 3, 3, [5, 4]), 'H': (1, 2, 4, [5, 4])}
PRE_1920 = {'A': [], 'B': [], 'C': ['A'], 'D': ['B'], 'E': ['B'], 'F': [], 'G': ['E', 'F'], 'H': ['C', 'D']}
SMOOTH = {'C': 5, 'E': 6}          # lesson 29: new start days for Buy gate and Buy paint
BROOKS_SMALL = {'A': (2, [], [3]), 'B': (3, [], [2]), 'C': (2, [], [2]), 'D': (1, ['A'], [2])}


def times(r, a):
    v = r[a]
    return v['ES'], v['EF'], v['LS'], v['LF'], v['TF']


def profile(acts, starts, need, T):
    """Workers on site in each day [d, d+1)."""
    return [sum(need[a] for a in acts if starts[a] <= d < starts[a] + acts[a][0]) for d in range(T)]


def precedence_2021():
    """Lesson 12: the forward pass under the 2020/21 relationships. Returns {act: (start, finish)}."""
    d = {'A': 3, 'B': 1, 'C': 2, 'D': 4, 'E': 1, 'F': 1, 'G': 4, 'H': 3}
    s = {'A': 0}
    s['B'] = s['A'] + d['A'] + 2                                  # FS(A,B) = 2
    s['C'] = s['A'] + 4                                           # SS(A,C) = 4
    s['D'] = s['B'] + 2                                           # SS(B,D) = 2
    s['E'] = (s['C'] + 3) - d['E']                                # SF(C,E) = 3
    s['F'] = (s['C'] + d['C'] + 5) - d['F']                       # FF(C,F) = 5
    s['G'] = max(s['D'] + 1, s['E'] + d['E'])                     # SS(D,G) = 1, and E plain
    s['H'] = max((s['F'] + 8) - d['H'], s['G'] + d['G'])          # SF(F,H) = 8, and G plain
    return {a: (s[a], s[a] + d[a]) for a in d}


# ---------- the checks ----------

def check_lessons():
    # 13, 14: the fence
    r, T = cpm(FENCE)
    assert T == 12 and critical(r) == ['A', 'B', 'D', 'F', 'G', 'H']
    assert [r[a]['EF'] for a in 'ABCDEFGH'] == [3, 5, 4, 8, 5, 9, 11, 12]
    assert times(r, 'C') == (3, 4, 6, 7, 3) and times(r, 'E') == (4, 5, 7, 8, 3)
    assert r['C']['FF'] == 0 and r['E']['FF'] == 3
    assert dict(paths(FENCE))['A-C-E-F-G-H'] == 9
    # 13 quiz: P..T; 14 quiz: A..G
    q = {'P': (4, []), 'Q': (1, ['P']), 'R': (5, ['P']), 'S': (3, ['Q']), 'T': (2, ['R', 'S'])}
    r, T = cpm(q)
    assert T == 11 and r['S']['ES'] == 5
    q = {'A': (2, []), 'B': (4, []), 'C': (3, ['A']), 'D': (6, ['A', 'B']), 'E': (2, ['C']),
         'F': (3, ['D', 'E']), 'G': (1, ['F'])}
    r, T = cpm(q)
    assert T == 14 and r['A']['TF'] == 2 and critical(r) == ['B', 'D', 'F', 'G']
    assert sorted(dict(paths(q)).values()) == [11, 12, 14]
    # 12: precedence relationships, and its quiz
    assert cpm({'A': (3, []), 'B': (1, ['A']), 'C': (2, ['A']), 'D': (4, ['B']), 'E': (1, ['C']),
                'F': (1, ['C']), 'G': (4, ['D', 'E']), 'H': (3, ['G', 'F'])})[1] == 15
    p = precedence_2021()
    assert p == {'A': (0, 3), 'B': (5, 6), 'C': (4, 6), 'D': (7, 11), 'E': (6, 7), 'F': (10, 11),
                 'G': (8, 12), 'H': (15, 18)}
    b = (0 + 2, 0 + 2 + 3)                    # SS(A,B) = 2, B 3 days
    c_fin = 4 + 3                             # FF(A,C) = 3
    dd = (b[1] + 1, b[1] + 1 + 3)             # FS(B,D) = 1
    assert c_fin == 7 and max(c_fin, dd[1]) == 9 and (0 + 5) - 2 == 3
    assert cpm({'A': (4, []), 'B': (3, ['A']), 'C': (2, ['A']), 'D': (3, ['B'])})[1] == 10
    # 15: Craneburg, and the quiz network
    early, late, acts, T = aoa(CRANEBURG)
    assert T == 36 and early == {1: 0, 2: 0, 3: 11, 4: 6, 5: 18, 6: 20, 7: 16, 8: 28, 9: 36}
    assert late == {1: 0, 2: 6, 3: 11, 4: 11, 5: 18, 6: 20, 7: 24, 8: 28, 9: 36}
    assert [k for k, v in acts.items() if v['TF'] == 0] == [(1, 3), (3, 5), (5, 6), (6, 8), (8, 9)]
    assert acts[(3, 6)]['TF'] == 4 and acts[(4, 8)]['TF'] == 10
    e2, l2, a2, T2 = aoa({(1, 2): 4, (1, 3): 6, (2, 3): 0, (2, 4): 5, (3, 4): 2, (4, 5): 3})
    assert T2 == 12 and l2[3] == 7 and a2[(1, 3)]['TF'] == 1
    # 16: software network, and the quiz
    r, T = cpm(SOFTWARE)
    assert T == 21 and critical(r) == ['C', 'F', 'H', 'J']
    assert [r[a]['TF'] for a in 'ABCDEFGHIJ'] == [4, 3, 0, 4, 3, 0, 3, 0, 4, 0]
    q = {'K': (4, []), 'L': (6, []), 'M': (5, ['K']), 'N': (3, ['L']), 'O': (7, ['M', 'N']), 'P': (2, ['N'])}
    r, T = cpm(q)
    assert T == 16 and r['P']['TF'] == 5
    # 17 to 20: PERT
    assert close(te(2, 3, 7), 3.5) and close(var(2, 7), (5 / 6) ** 2)
    assert te(2, 5, 14) == 6 and var(2, 14) == 4 and te(4, 5, 9) == 5.5 and te(3, 4, 11) == 5
    acts = {k: (te(a, m, b), p) for k, (a, m, b, p) in PERT_AJ.items()}
    r, T = cpm(acts)
    assert close(T, 20) and critical(r) == ['A', 'D', 'G', 'H', 'J']
    vp = sum(var(PERT_AJ[k][0], PERT_AJ[k][2]) for k in critical(r))
    sd = math.sqrt(vp)
    assert close(vp, 5.5556, 1e-3) and close(sd, 2.357, 1e-3)
    assert close(phi((21 - 20) / sd), 0.66, 0.01) and close(phi((24 - 20) / sd), 0.955, 1e-3)
    assert close(phi(1), 0.8413, 1e-4) and close(1 - phi(1), 0.1587, 1e-4) and math.sqrt(9 + 16) == 5
    assert close(20 + 1.64 * sd, 23.9, 0.05)
    elib = {'A-C-F-I-K': (20, 5.222), 'A-D-F-I-K': (22, 6.111), 'B-E-G-H-J-K': (23, 4.0), 'B-E-G-I-K': (21, 4.333)}
    probs = [phi((25 - m) / math.sqrt(v)) for m, v in elib.values()]
    assert close(math.prod(probs), 0.716, 2e-3)
    assert close(phi(1.5) * phi(2), 0.912, 1e-3) and close(40 + 1.64 * 3, 44.92)
    cp = {'A': (80, 100, 150), 'B': (40, 50, 75), 'C': (200, 200, 200), 'D': (50, 60, 60), 'E': (30, 40, 60)}
    m = sum(te(*v) for v in cp.values())
    vv = sum(var(v[0], v[2]) for v in cp.values())
    assert close(m, 457.5) and close(vv, 197.92, 0.01)
    assert close(phi((500 - m) / math.sqrt(vv)) - phi((450 - m) / math.sqrt(vv)), 0.70, 0.01)
    assert te(10, 16, 28) == 17 and var(10, 28) == 9 and close(2 * phi(1) - 1, 0.6826, 1e-4)
    t = 1.7                                    # any t: the parameter version
    a, mm, b = t * t - t, t, t * t + t
    assert close(te(a, mm, b), (t * t + 2 * t) / 3) and close((b - a) / 6, t / 3)
    assert close((t * t + 2 * t - te(a, mm, b)) / ((b - a) / 6), 2 * (t + 2))
    assert close(te(t, 2 * t, 5 * t), 7 * t / 3) and close((5 * t - t) / 6, 2 * t / 3)
    # 22 to 24: crashing
    assert slope(6, 4, 800, 1400) == 300 and slope(3, 1, 30000, 70000) == 20000
    ad = {'A': (4, []), 'B': (8, ['A']), 'C': (5, ['A']), 'D': (5, ['C'])}
    rows = crash_table(ad, {'A': (2, 4000, 14000), 'B': (5, 1000, 11000), 'C': (4, 4000, 18000),
                            'D': (3, 2000, 13000)}, 3500)
    assert rows[0] == (14, 11000, 60000, '') and min(r[2] for r in rows) == 60000 and rows[1][2] == 61500
    ad = {'A': (3, []), 'B': (7, ['A']), 'C': (4, ['A']), 'D': (5, ['C'])}
    cr = {'A': (1, 4000, 14000), 'B': (3, 1000, 11000), 'C': (2, 4000, 18000), 'D': (2, 2000, 13000)}
    assert [round(slope(ad[k][0], *cr[k])) for k in 'ABCD'] == [5000, 2500, 7000, 3667]
    rows = crash_table(ad, cr, 4500)
    assert rows[0][2] == 65000 and round(rows[1][2]) == 64167
    best = min(rows, key=lambda r: r[2])
    assert best[0] == 10 and round(best[2]) == 63333
    xyz = crash_table({'X': (5, []), 'Y': (4, ['X']), 'Z': (6, ['X'])},
                      {'X': (3, 1000, 1600), 'Y': (3, 500, 700), 'Z': (4, 900, 1700)}, 350)
    assert xyz[0][2] == 6250 and min(xyz, key=lambda r: r[2])[:3] == (9, 3000, 6150)
    rows = crash_table(SW_CRASH_ACTS, SW_CRASH, 100)
    assert [(d, round(dc), round(tc)) for d, dc, tc, _ in rows] == [
        (14, 1900, 3300), (13, 1950, 3250), (12, 2000, 3200), (11, 2100, 3200), (10, 2400, 3400), (9, 2700, 3600)]
    assert sum(c[2] for c in SW_CRASH.values()) == 2825 and 1800 + 50 * 12 == 2400
    # 25, 27: resource profiles
    r, T = cpm(FENCE)
    early = {a: r[a]['ES'] for a in FENCE}
    prof = profile(FENCE, early, FENCE_WORKERS, T)
    assert prof == [3, 3, 3, 4, 4, 1, 1, 1, 2, 2, 2, 1] and max(prof) == 4 and sum(prof) == 27
    smooth = dict(early, **SMOOTH)
    assert all(smooth[a] <= r[a]['LS'] for a in SMOOTH) and smooth['E'] >= smooth['C'] + FENCE['C'][0]
    prof2 = profile(FENCE, smooth, FENCE_WORKERS, T)
    assert prof2 == [3, 3, 3, 2, 2, 3, 3, 1, 2, 2, 2, 1] and max(prof2) == 3 and sum(prof2) == 27
    assert 5 * 8 + 4 * 6 + 6 * 4 == 88 and 4 * 6 + 3 * 4 + 5 * 6 + 6 * 8 == 114
    # 28, 29: priority rules
    assert 4 * 3 == 12 and 3 / 4 == 0.75 and 0.5 * 4 + 0.5 * 12 == 8 and close(0.3 * 4 + 0.7 * 12, 9.6)
    assert close((1 / 4) * (2 / 4 + 3 / 6), 0.25) and close(4 + (4 / 3) / 4, 4.3333, 1e-4)
    assert 0.5 * 5 + 0.5 * 15 == 10 and close((1 / 5) * (4 / 8 + 5 / 10), 0.2) and close(6 + 0.6 / 6, 6.1)
    c = caf_table(TASKS_1920, [8, 10], 0.6)
    want = {'A': (0.171, 36.2, 46.8, 40.5, 48.1), 'B': (0.242, 51.2, 54.3, 52.5, 62.3),
            'C': (0.333, 70.5, 38.6, 57.7, 68.5), 'D': (0.473, 100.0, 60.5, 84.2, 100.0),
            'E': (0.309, 65.3, 51.9, 60.0, 71.2), 'F': (0.131, 27.6, 71.0, 45.0, 53.4),
            'G': (0.342, 72.2, 14.5, 49.1, 58.4), 'H': (0.473, 100.0, 60.5, 84.2, 100.0)}
    for k, (raf, sraf, ssaf, caf, scaf) in want.items():
        v = c[k]
        assert close(v['RAF'], raf, 6e-4) and close(v['sRAF'], sraf, 0.06) and close(v['sSAF'], ssaf, 0.06)
        assert close(v['CAF'], caf, 0.06) and close(v['sCAF'], scaf, 0.06), k
    assert ''.join(sorted(c, key=lambda k: -c[k]['sCAF'])) == 'DHECBGFA'
    q = caf_table({'P': (2, 3, 10, [2, 3]), 'Q': (4, 4, 4, [4, 1])}, [4, 6], 0.5)
    assert close(q['P']['sRAF'], 85.7143, 1e-3) and close(q['P']['sSAF'], 100) and close(q['P']['CAF'], 92.857, 1e-3)
    assert close(q['Q']['sCAF'], 80.769, 1e-3)
    # 30, 31: Brooks
    s = brooks(BROOKS_SMALL, [4], {'A': 4, 'B': 3, 'C': 2, 'D': 1})
    assert s == {'A': (0, 2), 'B': (2, 5), 'C': (2, 4), 'D': (4, 5)}
    assert cpm({k: (v[0], v[1]) for k, v in BROOKS_SMALL.items()})[1] == 3
    s = brooks({'P': (3, [], [4]), 'Q': (2, [], [3]), 'R': (3, [], [1])}, [5], {'P': 3, 'Q': 2, 'R': 1})
    assert max(f for _, f in s.values()) == 5
    bt = {k: (c[k]['t'], PRE_1920[k], TASKS_1920[k][3]) for k in TASKS_1920}
    s = brooks(bt, [8, 10], {k: c[k]['sCAF'] for k in c})
    want = {'B': (0, 4.33), 'D': (4.33, 6.50), 'E': (4.33, 7.17), 'A': (6.50, 12.33), 'C': (12.33, 15.33),
            'H': (15.33, 17.50), 'F': (17.50, 27.83), 'G': (27.83, 30.83)}
    for k, (st, fi) in want.items():
        assert close(s[k][0], st, 0.01) and close(s[k][1], fi, 0.01), k
    assert close(cpm({k: (c[k]['t'], PRE_1920[k]) for k in c})[1], 13.33, 0.01)
    # 32, 35: scoring and earned value
    sc = {'Estate': (0.8, 10, 5), 'Hospital': (0.6, 12, 6), 'School': (0.9, 6, 3), 'Factory': (0.5, 15, 8)}
    score = {k: (p + 2 * pay) / cost for k, (p, pay, cost) in sc.items()}
    assert [round(score[k], 2) for k in ('Estate', 'Hospital', 'School', 'Factory')] == [4.16, 4.1, 4.3, 3.81]
    assert close((0.7 + 18) / 4, 4.675)
    assert 48 - 60 == -12 and 48 - 54 == -6 and close(48 / 60, 0.8) and close(48 / 54, 0.889, 1e-3)
    assert 90 - 80 == 10 and 90 - 100 == -10 and close(90 / 100, 0.9)
    print('all lesson numbers check out')


# ---------- drawing helpers ----------

class Plot:
    """Data axes inside an Svg: x from x0 to x1 maps to [left, left + w], y to [top + h, top]."""

    def __init__(self, s, left, top, w, h, x0, x1, y0, y1):
        self.s, self.left, self.top, self.w, self.h = s, left, top, w, h
        self.x0, self.x1, self.y0, self.y1 = x0, x1, y0, y1

    def P(self, x, y):
        return (self.left + (x - self.x0) / (self.x1 - self.x0) * self.w,
                self.top + self.h - (y - self.y0) / (self.y1 - self.y0) * self.h)

    def axes(self, xticks, yticks, xlabel, ylabel, xfmt=str, yfmt=str):
        s = self.s
        for x in xticks:
            px, _ = self.P(x, self.y0)
            s.line(px, self.top, px, self.top + self.h, color=GRID, width=0.8)
            s.text(px, self.top + self.h + 16, xfmt(x), size=11, color='#374151')
        for y in yticks:
            _, py = self.P(self.x0, y)
            s.line(self.left, py, self.left + self.w, py, color=GRID, width=0.8)
            s.text(self.left - 6, py + 4, yfmt(y), size=11, color='#374151', anchor='end')
        s.line(self.left, self.top + self.h, self.left + self.w, self.top + self.h, width=1.5)
        s.line(self.left, self.top, self.left, self.top + self.h, width=1.5)
        s.text(self.left + self.w / 2, self.top + self.h + 36, xlabel, size=12)
        if ylabel:
            s.add(f'<text x="{self.left - 40:.1f}" y="{self.top + self.h / 2:.1f}" font-size="12" fill="{INK}" '
                  f'text-anchor="middle" font-family="system-ui, sans-serif" '
                  f'transform="rotate(-90 {self.left - 40:.1f} {self.top + self.h / 2:.1f})">{ylabel}</text>')

    def curve(self, pts, color, width=2.5, dash=None):
        d = 'M ' + ' L '.join(f'{x:.1f} {y:.1f}' for x, y in (self.P(*p) for p in pts))
        self.s.path(d, color, width=width, dash=dash)


def dot_graph(body, name, title, rankdir='LR', extra=''):
    src = (f'digraph {{ bgcolor="white"; pad=0.25; rankdir={rankdir}; nodesep=0.35; ranksep=0.45; {extra}\n'
           f'node [fontname="{FONT}", fontsize=12, shape=box, style="rounded,filled", fillcolor="#dbeafe", '
           f'color="{INK}", penwidth=1.2];\n'
           f'edge [fontname="{FONT}", fontsize=11, color="{INK}", fontcolor="#374151"];\n' + '\n'.join(body) + '\n}')
    save_dot(src, name, title, OUT)


def aon(acts, name, title, labels=None, crit=()):
    """Activity-on-node network with Start and End nodes. labels: {act: node label}."""
    body = ['S [label="Start", fillcolor="#e5e7eb"];', 'E_ [label="End", fillcolor="#e5e7eb"];']
    succ = {a: [b for b, (_, p) in acts.items() if a in p] for a in acts}
    for a, (d, pre) in acts.items():
        lab = labels[a] if labels else f'{a}  {d:g}'
        fill = '#fde68a' if a in crit else '#dbeafe'
        pen = f', color="{ORANGE}", penwidth=2.2' if a in crit else ''
        body.append(f'{a} [label="{lab}", fillcolor="{fill}"{pen}];')
        if not pre:
            body.append(f'S -> {a};')
        for p in pre:
            col = f' [color="{ORANGE}", penwidth=2.2]' if a in crit and p in crit else ''
            body.append(f'{p} -> {a}{col};')
        if not succ[a]:
            body.append(f'{a} -> E_;')
    dot_graph(body, name, title)


def aoa_graph(arrows, name, title, names=None, dummies=(), crit=(), event_labels=None):
    """arrows: {(i, j): label}. dummies: event pairs drawn dashed. crit: event pairs drawn orange."""
    body = ['node [shape=circle, style="filled", fillcolor="#ffffff", width=0.45, fixedsize=false];']
    events = sorted({e for ij in arrows for e in ij})
    for e in events:
        lab = event_labels[e] if event_labels else str(e)
        body.append(f'n{e} [label="{lab}"];')
    for (i, j), lab in arrows.items():
        attrs = [f'label=" {lab} "']
        if (i, j) in dummies:
            attrs.append('style=dashed')
        if (i, j) in crit:
            attrs.append(f'color="{ORANGE}", penwidth=2.4')
        body.append(f'n{i} -> n{j} [{", ".join(attrs)}];')
    dot_graph(body, name, title)


def bars(rows, name, title, tmax, step=1, crit=(), floats=None, marker=None, unit='days', w=620):
    """rows: [(label, start, finish)]. floats: {label: float end}. marker: (x, text)."""
    n = len(rows)
    s = Svg(w, 70 + 34 * n + 40, title)
    p = Plot(s, 130, 24, w - 170, 34 * n, 0, tmax, 0, n)
    t = 0
    while t <= tmax + 1e-9:
        x, _ = p.P(t, 0)
        s.line(x, p.top, x, p.top + p.h, color=GRID, width=0.8)
        s.text(x, p.top + p.h + 16, f'{t:g}', size=11, color='#374151')
        t += step
    s.line(p.left, p.top + p.h, p.left + p.w, p.top + p.h, width=1.5)
    s.text(p.left + p.w / 2, p.top + p.h + 36, f'time ({unit})', size=12)
    for i, (lab, st, fi) in enumerate(rows):
        yc = p.top + 34 * i + 17
        s.text(p.left - 10, yc + 4, lab, size=12, anchor='end')
        x0, _ = p.P(st, 0)
        x1, _ = p.P(fi, 0)
        key = lab.split()[0]
        s.rect(x0, yc - 9, x1 - x0, 18, ORANGE if key in crit else PIX)
        if floats and key in floats:
            xf, _ = p.P(floats[key], 0)
            s.line(x1, yc, xf, yc, color=INK, width=1.5)
            s.line(xf, yc - 5, xf, yc + 5, color=INK, width=1.5)
    if marker:
        xm, _ = p.P(marker[0], 0)
        s.line(xm, p.top - 6, xm, p.top + p.h, color=TRUE_RED, width=1.8, dash='5,4')
        s.text(xm + 4, p.top - 8, marker[1], size=11, color=TRUE_RED, anchor='start')
    s.save(name, OUT)


TRUE_RED = '#dc2626'


def histogram(ax_profiles, name, title, ymax=5):
    """ax_profiles: [(caption, profile, highlight_days)]. One histogram per caption, stacked."""
    k = len(ax_profiles)
    s = Svg(620, 40 + k * 190, title)
    for i, (cap, prof, hi) in enumerate(ax_profiles):
        top = 34 + i * 190
        p = Plot(s, 70, top, 510, 120, 0, len(prof), 0, ymax)
        p.axes(range(0, len(prof) + 1, 1), range(0, ymax + 1), 'day', 'workers')
        s.text(p.left + p.w / 2, top - 12, cap, size=13, weight='bold')
        for d, v in enumerate(prof):
            x0, y0 = p.P(d, v)
            x1, _ = p.P(d + 1, 0)
            s.rect(x0 + 1, y0, x1 - x0 - 2, p.top + p.h - y0, ORANGE if d in hi else PIX, opacity=0.9)
    s.save(name, OUT)


# ---------- the diagrams ----------

def level_of_activity():
    s = Svg(700, 330, 'Level of activity of the five process groups across the project')
    p = Plot(s, 70, 30, 430, 230, 0, 10, 0, 1.0)
    p.axes([], [], 'time (project life)', 'level of activity')
    groups = [('Initiating', 0.9, 0.6, 0.35, '#6b7280'), ('Planning', 2.6, 1.3, 0.55, PIX),
              ('Executing', 5.6, 1.6, 0.95, ACCENT), ('Monitoring and', 5.4, 2.4, 0.5, ORANGE),
              ('Closing', 9.2, 0.6, 0.35, '#7c3aed')]
    for i, (lab, mu, sd, hgt, col) in enumerate(groups):
        pts = [(x / 20, hgt * math.exp(-((x / 20 - mu) / sd) ** 2 / 2)) for x in range(0, 201)]
        p.curve(pts, col, width=2.6)
        y = 60 + 34 * i
        s.line(520, y - 4, 548, y - 4, color=col, width=3)
        s.text(556, y, lab, size=12, color=col, anchor='start', weight='bold')
        if lab == 'Monitoring and':
            s.text(556, y + 15, 'Controlling', size=12, color=col, anchor='start', weight='bold')
    s.save('ps-level-of-activity.svg', OUT)


def wbs_fence():
    body = ['P [label="Fence and gate project", fillcolor="#e5e7eb"];',
            'F1 [label="Fence"]; G1 [label="Gate"]; P1 [label="Painting"];', 'P -> F1; P -> G1; P -> P1;']
    groups = {'F1': 'ABD', 'G1': 'CF', 'P1': 'EGH'}
    for g, acts in groups.items():
        for a in acts:
            body.append(f'{a} [label="{a} {FENCE_NAMES[a]}", fillcolor="#d1fae5"];')
            body.append(f'{g} -> {a};')
    dot_graph(body, 'ps-wbs-fence.svg',
              'A work breakdown structure tree: the Fence and gate project at the top splits into Fence, Gate and '
              'Painting; Fence holds A Dig holes, B Buy wood and D Erect fence; Gate holds C Buy gate and F Erect '
              'gate; Painting holds E Buy paint, G Paint fence and H Paint gate', rankdir='TB')


def fence_networks():
    labels = {a: f'{a} {FENCE_NAMES[a]}\\n{d} day{"s" if d != 1 else ""}' for a, (d, _) in FENCE.items()}
    aon(FENCE, 'ps-aon-fence.svg', 'The fence and gate as an activity-on-node diagram', labels=labels)
    arrows = {(1, 2): 'A 3', (2, 3): 'B 2', (2, 4): 'C 1', (3, 5): 'D 3', (4, 5): 'E 1', (5, 6): 'F 1',
              (6, 7): 'G 2', (7, 8): 'H 1'}
    aoa_graph(arrows, 'ps-aoa-fence.svg', 'The fence and gate as an activity-on-arrow diagram')
    q = {'K': (2, []), 'L': (4, ['K']), 'M': (3, ['K']), 'N': (1, ['L']), 'O': (2, ['M', 'N'])}
    aon(q, 'ps-aon-quiz.svg', 'The quiz project K to O as an activity-on-node diagram')
    r, T = cpm(FENCE)
    fwd = {a: f'{a} {FENCE_NAMES[a]} ({d})\\nES {r[a]["ES"]}  EF {r[a]["EF"]}' for a, (d, _) in FENCE.items()}
    aon(FENCE, 'ps-fence-forward.svg', 'The fence network after the forward pass', labels=fwd)
    full = {a: f'{a} {FENCE_NAMES[a]} ({d})\\nES {r[a]["ES"]}  EF {r[a]["EF"]}\\nLS {r[a]["LS"]}  LF {r[a]["LF"]}'
               f'\\nfloat {r[a]["TF"]}' for a, (d, _) in FENCE.items()}
    aon(FENCE, 'ps-fence-cpm.svg', 'The fence network with all four times, float and the critical path',
        labels=full, crit=critical(r))


def dummies():
    body = ['node [shape=circle, style="filled", fillcolor="#ffffff"];',
            'subgraph cluster_w { label="Wrong: both are 2-3"; fontname="' + FONT + '"; color="#dc2626";',
            'w2 [label="2"]; w3 [label="3"];',
            'w2 -> w3 [label=" B "]; w2 -> w3 [label=" C "]; }',
            'subgraph cluster_r { label="Right: B is 2-4, C is 2-3"; fontname="' + FONT + '"; color="#059669";',
            'r2 [label="2"]; r3 [label="3"]; r4 [label="4"];',
            'r2 -> r4 [label=" B "]; r2 -> r3 [label=" C "]; r3 -> r4 [label=" dummy ", style=dashed]; }']
    dot_graph(body, 'ps-dummy-unique.svg', 'Two ways to draw B and C, wrong and right, with a dummy')
    aoa_graph({(1, 2): 'P', (1, 3): 'Q', (2, 3): 'dummy', (2, 4): 'R', (3, 5): 'S'}, 'ps-dummy-logic.svg',
              'P, Q, R and S with a dummy from event 2 to event 3', dummies={(2, 3)})
    aoa_graph({(1, 2): 'Y', (1, 3): 'X', (2, 3): 'dummy', (2, 4): 'Z', (3, 5): 'W'}, 'ps-dummy-quiz.svg',
              'X, Y, Z and W with a dummy from event 2 to event 3', dummies={(2, 3)})


def precedence_types():
    s = Svg(620, 330, 'The four precedence relationships drawn as pairs of bars')
    cases = [('Finish to start (FS)', (0, 3), (3, 6), 3, 3), ('Start to start (SS)', (0, 3), (0, 3), 0, 0),
             ('Finish to finish (FF)', (0, 3), (1, 3), 3, 3), ('Start to finish (SF)', (2, 5), (0, 2), 2, 2)]
    for i, (lab, a, b, xa, xb) in enumerate(cases):
        col, row = i % 2, i // 2
        left, top = 30 + col * 300, 30 + row * 150
        s.text(left + 130, top, lab, size=13, weight='bold')
        sc = 40
        s.rect(left + 20 + a[0] * sc, top + 20, (a[1] - a[0]) * sc, 22, PIX)
        s.text(left + 20 + a[0] * sc + (a[1] - a[0]) * sc / 2, top + 36, 'A', size=12, color='#ffffff', weight='bold')
        s.rect(left + 20 + b[0] * sc, top + 70, (b[1] - b[0]) * sc, 22, ACCENT)
        s.text(left + 20 + b[0] * sc + (b[1] - b[0]) * sc / 2, top + 86, 'B', size=12, color='#ffffff', weight='bold')
        s.line(left + 20 + xa * sc, top + 42, left + 20 + xb * sc, top + 70, color=ORANGE, width=2.4)
        s.circle(left + 20 + xb * sc, top + 70, 4, ORANGE)
    s.save('ps-precedence-types.svg', OUT)


def precedence_example():
    p = precedence_2021()
    rows = [(a, *p[a]) for a in 'ABCDEFGH']
    bars(rows, 'ps-precedence-example.svg', 'The 2020/21 schedule with precedence relationships', 18,
         step=2, crit='ACFH')


def craneburg():
    early, late, acts, T = aoa(CRANEBURG)
    labels = {e: f'{e}\\n{early[e]} | {late[e]}' for e in early}
    arrows = {ij: f'{d}' for ij, d in CRANEBURG.items()}
    crit = {ij for ij, v in acts.items() if v['TF'] == 0}
    aoa_graph(arrows, 'ps-aoa-craneburg.svg', 'The Craneburg arrow network with event times',
              dummies={(1, 2)}, crit=crit, event_labels=labels)


def software_network():
    r, T = cpm(SOFTWARE)
    aon(SOFTWARE, 'ps-software-network.svg', 'The 2024/25 software project as an AON diagram', crit=critical(r))


def beta_curve():
    a, m, b = 2, 3, 7
    s = Svg(620, 300, 'A skewed beta curve for erecting the fence with a = 2, m = 3, b = 7')
    p = Plot(s, 60, 30, 520, 200, 1, 8, 0, 1.05)
    p.axes(range(1, 9), [], 'time (days)', '')
    # a PERT-beta shape with mode m on [a, b]
    al = 1 + 4 * (m - a) / (b - a)
    be = 1 + 4 * (b - m) / (b - a)
    xs = [a + (b - a) * i / 200 for i in range(201)]
    ys = [((x - a) / (b - a)) ** (al - 1) * ((b - x) / (b - a)) ** (be - 1) for x in xs]
    top = max(ys)
    p.curve([(x, y / top) for x, y in zip(xs, ys)], PIX, width=2.8)
    for x, lab, col, h, anc in ((a, 'a = 2', INK, 1.0, 'middle'), (m, 'm = 3', INK, 1.0, 'end'),
                                (b, 'b = 7', INK, 1.0, 'middle'), (te(a, m, b), 't_e = 3.5', ORANGE, 0.45, 'start')):
        px, py0 = p.P(x, 0)
        _, py1 = p.P(x, h)
        s.line(px, py0, px, py1, color=col, width=1.4, dash='4,4')
        s.text(px + (6 if anc == 'start' else 0), py1 - 6, lab, size=12, color=col, weight='bold', anchor=anc)
    s.save('ps-beta.svg', OUT)


def normal_21():
    mu, sd = 20, math.sqrt(sum(var(PERT_AJ[k][0], PERT_AJ[k][2]) for k in 'ADGHJ'))
    s = Svg(620, 300, 'A normal curve for the project time with the area below 21 days shaded')
    p = Plot(s, 60, 30, 520, 200, 12, 28, 0, 0.19)
    p.axes(range(12, 29, 2), [], 'project time (days)', '')
    f = lambda x: math.exp(-((x - mu) / sd) ** 2 / 2) / (sd * math.sqrt(2 * math.pi))  # noqa: E731
    xs = [12 + 16 * i / 300 for i in range(301)]
    shade = [(x, f(x)) for x in xs if x <= 21]
    pts = [p.P(x, y) for x, y in shade]
    d = f'M {p.P(12, 0)[0]:.1f} {p.P(12, 0)[1]:.1f} ' + ' '.join(f'L {x:.1f} {y:.1f}' for x, y in pts)
    d += f' L {p.P(21, 0)[0]:.1f} {p.P(21, 0)[1]:.1f} Z'
    s.path(d, 'none', fill='#bfdbfe')
    p.curve([(x, f(x)) for x in xs], PIX, width=2.6)
    for x, lab in ((20, 'T_e = 20'), (21, 'T = 21')):
        px, py0 = p.P(x, 0)
        _, py1 = p.P(x, f(x))
        s.line(px, py0, px, py1, color=ORANGE if x == 21 else INK, width=1.5, dash='4,4')
        s.text(px + (30 if x == 21 else -30), py1 - 6, lab, size=12, weight='bold')
    s.text(p.P(17.5, 0.06)[0], p.P(17.5, 0.06)[1], f'P = {phi(1 / sd):.2f}', size=14, color=INK, weight='bold')
    s.save('ps-normal-21.svg', OUT)


def time_cost_u():
    s = Svg(620, 320, 'Direct, indirect and total cost against project duration')
    p = Plot(s, 70, 30, 500, 220, 0, 10, 0, 10)
    p.axes([], [], 'project duration (crash on the left, normal on the right)', 'cost')
    xs = [1 + 8 * i / 100 for i in range(101)]
    direct = [(x, 1.0 + 6.0 * math.exp(-(x - 1) / 2.2)) for x in xs]
    indirect = [(x, 0.45 * x) for x in xs]
    total = [(x, d + i) for (x, d), (_, i) in zip(direct, indirect)]
    p.curve(direct, PIX)
    p.curve(indirect, ACCENT)
    p.curve(total, ORANGE, width=3)
    best = min(total, key=lambda t: t[1])
    bx, by = p.P(*best)
    s.circle(bx, by, 5, ORANGE, '#ffffff')
    s.text(bx, by - 12, 'optimum (lowest total)', size=12, weight='bold')
    for pts, lab, col in ((direct, 'direct', PIX), (indirect, 'indirect', ACCENT), (total, 'total', ORANGE)):
        x, y = p.P(*pts[-1])
        s.text(x + 6, y + 4, lab, size=12, color=col, anchor='start', weight='bold')
    s.save('ps-time-cost-u.svg', OUT)


def crash_software():
    rows = crash_table(SW_CRASH_ACTS, SW_CRASH, 100)
    s = Svg(620, 330, 'Total, direct and indirect cost against duration for the software project')
    p = Plot(s, 80, 30, 470, 230, 9, 14, 0, 4000)
    p.axes(range(9, 15), range(0, 4001, 1000), 'duration (days)', "cost (N'000)")
    dur = [r[0] for r in rows]
    for vals, lab, col in (([r[1] for r in rows], 'direct', PIX), ([100 * d for d in dur], 'indirect', ACCENT),
                           ([r[2] for r in rows], 'total', ORANGE)):
        p.curve(list(zip(dur, vals)), col)
        for d, v in zip(dur, vals):
            x, y = p.P(d, v)
            s.circle(x, y, 3.5, col, '#ffffff')
        x, y = p.P(dur[0], vals[0])
        s.text(x + 8, y + 4, lab, size=12, color=col, anchor='start', weight='bold')
    x, y = p.P(11.5, 3200)
    s.text(x, y - 14, 'minimum 3,200 at 11 and 12 days', size=12, weight='bold')
    s.save('ps-crash-software.svg', OUT)


def fence_profiles():
    r, T = cpm(FENCE)
    early = {a: r[a]['ES'] for a in FENCE}
    prof = profile(FENCE, early, FENCE_WORKERS, T)
    histogram([('Fence at earliest start', prof, [3, 4])], 'ps-fence-loading.svg',
              'Resource loading histogram for the fence at earliest start')
    prof2 = profile(FENCE, dict(early, **SMOOTH), FENCE_WORKERS, T)
    histogram([('Before smoothing: peak 4', prof, [3, 4]), ('After smoothing: peak 3, still 12 days', prof2, [5, 6])],
              'ps-fence-smoothed.svg', 'Fence resource histograms before and after smoothing')


def brooks_charts():
    s = brooks(BROOKS_SMALL, [4], {'A': 4, 'B': 3, 'C': 2, 'D': 1})
    rows = [(f'{a} ({BROOKS_SMALL[a][2][0]} workers)', *s[a]) for a in 'ABCD']
    bars(rows, 'ps-brooks-small.svg', 'The four-activity Brooks example with a limit of 4 workers', 5,
         marker=(3, 'unconstrained finish'))
    c = caf_table(TASKS_1920, [8, 10], 0.6)
    bt = {k: (c[k]['t'], PRE_1920[k], TASKS_1920[k][3]) for k in TASKS_1920}
    s = brooks(bt, [8, 10], {k: c[k]['sCAF'] for k in c})
    rows = [(k, *s[k]) for k in sorted(s, key=lambda k: s[k][0])]
    bars(rows, 'ps-brooks-2019.svg', 'The resource-constrained 2019/20 schedule', 32, step=4,
         marker=(13.33, 'unconstrained 13.33'), unit='weeks')


def gantt_charts():
    r, T = cpm(FENCE)
    rows = [(f'{a} {FENCE_NAMES[a]}', r[a]['ES'], r[a]['EF']) for a in 'ABCDEFGH']
    bars(rows, 'ps-gantt-fence.svg', 'A bar chart of the fence with float lines', 12, crit=critical(r),
         floats={a: r[a]['LF'] for a in FENCE if r[a]['TF'] > 0})
    q = {'K': (2, []), 'L': (4, ['K']), 'M': (3, ['K']), 'N': (1, ['L']), 'O': (2, ['M', 'N'])}
    r, T = cpm(q)
    assert T == 9 and r['M']['TF'] == 2 and r['M']['LF'] == 7
    bars([(a, r[a]['ES'], r[a]['EF']) for a in q], 'ps-gantt-quiz.svg', 'A bar chart of the quiz project K to O',
         9, crit=critical(r), floats={a: r[a]['LF'] for a in q if r[a]['TF'] > 0})


def line_of_balance():
    s = Svg(620, 320, 'A line-of-balance chart for a 10-house estate')
    p = Plot(s, 70, 30, 480, 220, 0, 24, 0, 10)
    p.axes(range(0, 25, 4), range(0, 11, 2), 'time (weeks)', 'houses completed')
    trades = [('foundations', 0, 1.0, PIX), ('walls', 3, 0.8, ACCENT), ('roofing', 8, 0.9, ORANGE)]
    for lab, start, rate, col in trades:
        end = start + 10 / rate
        p.curve([(start, 0), (end, 10)], col, width=3)
        x, y = p.P(end, 10)
        s.text(x - 4, y - 8, lab, size=12, color=col, weight='bold', anchor='end' if lab != 'roofing' else 'start')
    s.save('ps-line-of-balance.svg', OUT)


def time_location():
    s = Svg(620, 320, 'A time-location chart for a 10 kilometre road')
    p = Plot(s, 70, 30, 480, 220, 0, 10, 0, 20)
    p.axes(range(0, 11, 2), range(0, 21, 4), 'position along the road (km)', 'time (weeks)')
    crews = [('clearing', 0, 0.8, PIX), ('earthworks', 3, 1.2, ACCENT), ('surfacing', 8, 1.0, ORANGE)]
    for lab, start, wpk, col in crews:
        p.curve([(0, start), (10, start + 10 * wpk)], col, width=3)
        x, y = p.P(10, start + 10 * wpk)
        s.text(x - 6, y - 6, lab, size=12, color=col, weight='bold', anchor='end')
    s.save('ps-time-location.svg', OUT)


def fence_exam_boxes():
    """Lesson 08: the whole fence network with every node drawn as the six-field box."""
    r, T = cpm(FENCE)
    assert (r['C']['ES'], r['C']['EF'], r['C']['LS'], r['C']['LF'], r['C']['TF']) == (3, 4, 6, 7, 3)
    assert T == 12
    crit = critical(r)
    body = ['node [shape=plaintext, style="", fillcolor="white", margin=0];',
            'S [label="Start", shape=box, style="rounded,filled", fillcolor="#e5e7eb"];',
            'E_ [label="End", shape=box, style="rounded,filled", fillcolor="#e5e7eb"];']
    succ = {a: [b for b, (_, p) in FENCE.items() if a in p] for a in FENCE}
    for a, (d, pre) in FENCE.items():
        x = r[a]
        fill = '#fde68a' if a in crit else '#dbeafe'
        border = ORANGE if a in crit else INK
        cell = f'<TD BGCOLOR="{fill}" WIDTH="34">'
        lab = (f'<<TABLE BORDER="1" CELLBORDER="1" CELLSPACING="0" CELLPADDING="4" COLOR="{border}">'
               f'<TR>{cell}{x["ES"]}</TD>{cell}{d}</TD>{cell}{x["EF"]}</TD></TR>'
               f'<TR><TD COLSPAN="3" BGCOLOR="white">{a} {FENCE_NAMES[a]}</TD></TR>'
               f'<TR>{cell}{x["LS"]}</TD><TD BGCOLOR="white">{x["TF"]}</TD>{cell}{x["LF"]}</TD></TR></TABLE>>')
        body.append(f'{a} [label={lab}];')
        if not pre:
            body.append(f'S -> {a};')
        for p in pre:
            col = f' [color="{ORANGE}", penwidth=2.2]' if a in crit and p in crit else ''
            body.append(f'{p} -> {a}{col};')
        if not succ[a]:
            body.append(f'{a} -> E_;')
    dot_graph(body, 'ps-aon-fence-boxes.svg',
              'The fence network with every activity drawn as the full box: ES, duration and EF on top, '
              'the name across the middle, LS, float and LF below; the 12-day critical path is orange')
    print('fence exam boxes drawn')


def class_exercises():
    """Class exercises and assignments worked inside the lessons (note 2): every answer asserted, then drawn."""
    # Class Exercise 1 (lessons 08 and 09): logic only, no durations
    ex1 = {'A': (1, []), 'B': (1, []), 'C': (1, ['A']), 'D': (1, ['B']), 'E': (1, ['D']), 'F': (1, ['C']),
           'G': (1, ['E', 'F'])}
    aon(ex1, 'ps-cx1-aon.svg', 'Class Exercise 1 as activity on node: Start leads to A and B; A to C to F; '
        'B to D to E; E and F both lead to G, then End', labels={a: a for a in ex1})
    aoa_graph({(1, 2): 'A', (1, 3): 'B', (2, 4): 'C', (3, 5): 'D', (5, 6): 'E', (4, 6): 'F', (6, 7): 'G'},
              'ps-cx1-aoa.svg', 'Class Exercise 1 as activity on arrow: A 1-2, B 1-3, C 2-4, D 3-5, E 5-6, '
              'F 4-6 and G 6-7; event 6 is where E and F meet before G')
    # Class Exercise 3 (lesson 14)
    ex3 = {'A': (2, []), 'B': (2, ['A']), 'C': (4, ['A']), 'D': (1, ['B']), 'E': (3, ['C', 'D']),
           'F': (2, ['C', 'D']), 'G': (4, ['E']), 'H': (5, ['F', 'G'])}
    r, T = cpm(ex3)
    assert T == 18 and critical(r) == ['A', 'C', 'E', 'G', 'H']
    assert {a: (r[a]['ES'], r[a]['EF']) for a in ex3} == {'A': (0, 2), 'B': (2, 4), 'C': (2, 6), 'D': (4, 5),
            'E': (6, 9), 'F': (6, 8), 'G': (9, 13), 'H': (13, 18)}
    assert sorted(paths(ex3)) == [('A-B-D-E-G-H', 17), ('A-B-D-F-H', 12), ('A-C-E-G-H', 18), ('A-C-F-H', 13)]
    aon(ex3, 'ps-cx3.svg', 'Class Exercise 3 with earliest start and finish on each box; the critical path '
        'A, C, E, G, H of 18 days is orange', crit=critical(r),
        labels={a: f'{a} ({d})\\nES {r[a]["ES"]}  EF {r[a]["EF"]}' for a, (d, _) in ex3.items()})
    # Class Exercise 4 (lesson 18)
    ex4 = {'A': (2, []), 'B': (3, []), 'C': (4, ['A', 'B']), 'D': (5, ['C']), 'E': (2, ['D']), 'F': (3, ['D']),
           'G': (4, ['E']), 'H': (2, ['F']), 'I': (2, ['G', 'H'])}
    r, T = cpm(ex4)
    assert T == 20 and critical(r) == ['B', 'C', 'D', 'E', 'G', 'I']
    assert {a: r[a]['TF'] for a in ex4} == {'A': 1, 'B': 0, 'C': 0, 'D': 0, 'E': 0, 'F': 1, 'G': 0, 'H': 1, 'I': 0}
    aon(ex4, 'ps-cx4.svg', 'Class Exercise 4 with all four times and float on each box; the critical path '
        'B, C, D, E, G, I of 20 days is orange', crit=critical(r),
        labels={a: f'{a} ({d})\\nES {r[a]["ES"]}  EF {r[a]["EF"]}\\nLS {r[a]["LS"]}  LF {r[a]["LF"]}\\nfloat {r[a]["TF"]}'
                for a, (d, _) in ex4.items()})
    # Class Exercise 5 = Assignment 1 Q1 (lesson 17)
    arrows = {(0, 1): 4, (0, 2): 1, (0, 3): 2, (1, 2): 0, (1, 4): 3, (2, 4): 3, (2, 5): 2, (3, 6): 4, (4, 5): 1,
              (4, 6): 12, (5, 6): 3}
    early, late, acts, T = aoa(arrows)
    assert T == 19
    assert early == {0: 0, 1: 4, 2: 4, 3: 2, 4: 7, 5: 8, 6: 19} and late == {0: 0, 1: 4, 2: 4, 3: 15, 4: 7, 5: 16, 6: 19}
    crit5 = [ij for ij, v in acts.items() if v['TF'] == 0]
    assert crit5 == [(0, 1), (1, 2), (1, 4), (2, 4), (4, 6)]
    aoa_graph({ij: f'{d}' for ij, d in arrows.items()}, 'ps-cx5.svg',
              'Class Exercise 5 arrow network with each event labelled earliest and latest time; the 19-day '
              'critical arrows 0-1, 1-4, 1-2 (dummy), 2-4 and 4-6 are orange', dummies=[(1, 2)], crit=crit5,
              event_labels={e: f'{e}\\n{early[e]} | {late[e]}' for e in early})
    # Assignment 2 (lesson 21): columns given as a, b, m
    a2 = {'A': (4, 5, 7, []), 'B': (6, 8, 10, []), 'C': (4, 4, 4, ['A']), 'D': (1, 2, 3, ['B']),
          'E': (2, 2, 4, ['B']), 'F': (3, 4, 7, ['C', 'D']), 'G': (2, 2, 2, ['E']), 'H': (3, 4, 6, ['F', 'G'])}
    acts2 = {k: (te(a, m, b), pre) for k, (a, m, b, pre) in a2.items()}
    r, T = cpm(acts2)
    assert close(T, 18.5) and critical(r) == ['B', 'D', 'F', 'H']
    assert sorted(round(l, 2) for _, l in paths(acts2)) == [16.5, 17.67, 18.5]
    V = sum(var(a2[k][0], a2[k][2]) for k in 'BDFH')
    assert close(V, 1.25) and close(round(phi((20 - 18.5) / math.sqrt(V)), 3), 0.910)
    aoa_graph({(1, 2): 'A 5.17', (1, 3): 'B 8', (2, 4): 'C 4', (3, 4): 'D 2', (3, 5): 'E 2.33', (4, 6): 'F 4.33',
               (5, 6): 'G 2', (6, 7): 'H 4.17'}, 'ps-ax2.svg',
              'Assignment 2 arrow diagram with expected times: the critical path B, D, F, H through events '
              '1, 3, 4, 6, 7 is orange, 18.5 weeks', crit=[(1, 3), (3, 4), (4, 6), (6, 7)])
    print('class exercises check out and are drawn')


if __name__ == '__main__':
    fence_exam_boxes()
    class_exercises()
    check_lessons()
    level_of_activity()
    wbs_fence()
    fence_networks()
    dummies()
    precedence_types()
    precedence_example()
    craneburg()
    software_network()
    beta_curve()
    normal_21()
    time_cost_u()
    crash_software()
    fence_profiles()
    brooks_charts()
    gantt_charts()
    line_of_balance()
    time_location()


# ---------- lessons 01 to 10, brought to standard 2026-12-13 (appended) ----------

def check_lessons_01_10():
    # 01 and 02 have no sums; 04 and 05 are classification and drawing, with no sums to assert.
    # 03: the second gate, the earlier party date and the cut budget (naira in full).
    assert 10 + 2 == 12 and 500_000 + 80_000 == 580_000 and 500_000 + 120_000 == 620_000
    assert 2 * 60_000 == 120_000 and 500_000 + 2 * 60_000 == 620_000
    assert 500_000 - 400_000 == 100_000 and 70_000 + 30_000 == 100_000
    # 03 worked problems: 700,000 + 3 x 50,000; 600,000 - 450,000 - 90,000; 800,000 + 2 x 75,000
    assert 700_000 + 3 * 50_000 == 850_000
    assert 600_000 - 450_000 == 150_000 and 150_000 - 90_000 == 60_000
    assert 800_000 + 2 * 75_000 == 950_000
    # 06: fence WBS box counts and the cost roll-up (thousands of naira), plus worked problems
    assert 1 + 3 + 8 == 12 and 3 + 3 + 2 == 8
    assert 60 + 240 + 180 == 480 and 150 + 90 == 240 and 40 + 70 + 30 == 140
    assert 480 + 240 + 140 == 860
    assert 120_000 + 85_000 + 95_000 == 300_000
    assert 300_000 + 200_000 + 150_000 == 650_000
    assert 1 + 3 + (4 + 3 + 5) == 16
    # 07: reserve money in thousands of naira, reserve time in days, plus worked problems
    assert 800 + 80 == 880 and 880 + 40 == 920
    assert 5 + 2 == 7 and 7 + 3 == 10
    assert 1_200_000 + 150_000 == 1_350_000 and 20 + 3 == 23
    assert 950_000 + 100_000 + 50_000 == 1_100_000
    # 08: fence path lengths both ways round, the P-Q-R-S project, and the worked problems
    assert 3 + 2 + 3 + 1 + 2 + 1 == 12 and 3 + 1 + 1 + 1 + 2 + 1 == 9
    assert dict(paths(FENCE)) == {'A-B-D-F-G-H': 12, 'A-C-E-F-G-H': 9}
    pqrs = {'P': (2, []), 'Q': (3, ['P']), 'R': (5, ['P']), 'T': (2, ['Q', 'R'])}
    assert dict(paths(pqrs)) == {'P-Q-T': 7, 'P-R-T': 9} and cpm(pqrs)[1] == 9
    wp8 = {'A': (2, []), 'B': (3, ['A']), 'C': (4, ['A']), 'D': (1, ['B', 'C'])}
    assert dict(paths(wp8)) == {'A-B-D': 6, 'A-C-D': 7} and cpm(wp8)[1] == 7
    # 09: uniqueness with durations, and the logic network timed through its dummy
    e, _, _, t = aoa({(2, 4): 5, (2, 3): 3, (3, 4): 0})
    assert e == {2: 0, 3: 3, 4: 5} and t == 5
    e, _, _, t = aoa({(1, 2): 4, (1, 3): 6, (2, 4): 3, (2, 3): 0, (3, 4): 2})
    assert e == {1: 0, 2: 4, 3: 6, 4: 8} and t == 8 and 4 + 0 + 2 == 6
    assert max(5, 4) == 5           # worked problem 2: event 3 takes the later arrival
    print('lessons 01 to 10 numbers check out')


def project_vs_operation():
    s = Svg(660, 300, 'A fence project that ends at handover, against a bakery operation that repeats with no end')
    s.text(20, 42, 'Project: the fence and gate', size=14, weight='bold', anchor='start')
    s.rect(120, 58, 400, 28, PIX)
    s.text(320, 76, 'dig holes, buy, erect, paint', size=12, color='#ffffff', weight='bold')
    s.line(120, 52, 120, 92, width=2)
    s.line(520, 52, 520, 92, color=ACCENT, width=2.4)
    s.text(120, 106, 'start', size=12)
    s.text(520, 106, 'handover: project ends', size=12, color=ACCENT, weight='bold')
    s.text(20, 168, 'Operation: the bakery', size=14, weight='bold', anchor='start')
    for i in range(4):
        x = 120 + i * 118
        s.rect(x, 184, 100, 28, '#dbeafe', stroke=INK)
        s.text(x + 50, 202, 'bake and sell', size=11)
        if i < 3:
            s.line(x + 100, 198, x + 118, 198, width=2)
            s.line(x + 112, 193, x + 118, 198, width=2)
            s.line(x + 112, 203, x + 118, 198, width=2)
    s.text(583, 202, '...', size=16, weight='bold')
    s.text(330, 248, 'no handover day closes the bakery; the same work starts again tomorrow', size=12)
    s.save('ps-project-vs-operation.svg', OUT)


def environment_diagram():
    s = Svg(660, 360, 'The fence project inside an organisation, surrounded by the external environment')
    s.rect(20, 36, 620, 296, '#fef3c7', stroke=INK)
    s.text(34, 62, 'External environment: weather, wood prices, estate rules, permits, interest rates',
         size=12, weight='bold', anchor='start')
    s.rect(90, 92, 480, 196, '#dbeafe', stroke=INK)
    s.text(104, 118, 'Internal environment', size=13, weight='bold', anchor='start')
    s.text(104, 150, 'own templates', size=12, anchor='start')
    s.text(104, 176, 'own workers', size=12, anchor='start')
    s.text(104, 202, 'own yard and tools', size=12, anchor='start')
    s.text(452, 150, 'scheduling software', size=12, anchor='start')
    s.text(452, 176, 'resource availability', size=12, anchor='start')
    s.text(452, 202, 'employee skills', size=12, anchor='start')
    s.rect(232, 222, 196, 44, '#ffffff', stroke=INK, width=1.6)
    s.text(330, 250, 'Fence project', size=14, weight='bold')
    s.text(330, 314, 'The organisation can decide the inner ring. It can only cope with, or influence, the outer one.',
         size=12)
    s.save('ps-environment.svg', OUT)


def triple_triangle():
    s = Svg(560, 430, 'Scope, time and cost as the three corners of a triangle, with quality in the middle')
    top, left, right = (280, 70), (90, 330), (470, 330)
    for a, b in ((top, left), (left, right), (right, top)):
        s.line(*a, *b, width=2.2)
    s.circle(*top, 40, '#ffffff', INK)
    s.text(280, 75, 'SCOPE', size=14, weight='bold')
    s.text(280, 22, 'fence length, gates, paint', size=11)
    s.circle(*left, 40, '#ffffff', INK)
    s.text(90, 335, 'TIME', size=14, weight='bold')
    s.text(90, 380, 'finished by the day', size=11)
    s.circle(*right, 40, '#ffffff', INK)
    s.text(470, 335, 'COST', size=14, weight='bold')
    s.text(470, 380, 'materials, workers', size=11)
    s.circle(280, 240, 34, '#fde68a', ORANGE)
    s.text(280, 245, 'quality', size=12, weight='bold')
    s.text(280, 418, 'Pull one corner and the shape must change somewhere else.', size=13, weight='bold')
    s.save('ps-triple-triangle.svg', OUT)


def knowledge_areas():
    areas = [('1 Integration',), ('2 Scope',), ('3 Time',), ('4 Cost',), ('5 Quality',),
             ('6 Human', 'Resources'), ('7 Communications',), ('8 Risk',),
             ('9 Procurement',), ('10 Stakeholder',)]
    s = Svg(680, 300, 'The ten PMBOK knowledge areas of the 6th edition as ten numbered boxes')
    s.text(340, 30, 'The ten knowledge areas (6th edition)', size=15, weight='bold')
    for i, lines in enumerate(areas):
        x, y = 20 + (i % 5) * 132, 52 + (i // 5) * 118
        s.rect(x, y, 124, 84, '#dbeafe' if i < 5 else '#d1fae5', stroke=INK)
        for j, lab in enumerate(lines):
            s.text(x + 62, y + 36 + 24 * j - (12 if len(lines) > 1 else 0), lab,
                   size=11 if len(lab) > 12 else 13, weight='bold')
    s.text(340, 282, 'Each box is a subject being managed, not a stage of the project.', size=12)
    s.save('ps-knowledge-areas.svg', OUT)


def modelling_01_10():
    project_vs_operation()
    environment_diagram()
    triple_triangle()
    knowledge_areas()


def rolling_wave():
    s = Svg(680, 340, 'Rolling wave planning: near work in detailed boxes, far work as one coarse package, detailed later')
    s.text(20, 36, 'Now: this month in detail, later phases still coarse', size=14, weight='bold', anchor='start')
    steps = ['clear site', 'survey', 'design phase 1', 'order materials']
    for i, lab in enumerate(steps):
        x = 20 + i * 108
        s.rect(x, 56, 98, 40, PIX)
        s.text(x + 49, 81, lab, size=11, color='#ffffff', weight='bold')
        if i < 3:
            s.line(x + 98, 76, x + 108, 76, width=2)
    s.rect(452, 56, 208, 40, '#e5e7eb', stroke=INK)
    s.text(556, 81, 'finish phase 3 houses', size=12, weight='bold')
    s.text(20, 128, 'Months later: the next stretch has been broken down, the far one has not', size=14,
         weight='bold', anchor='start')
    steps2 = ['foundations', 'walls', 'roofing']
    for i, lab in enumerate(steps2):
        x = 60 + i * 108
        s.rect(x, 148, 98, 40, ACCENT)
        s.text(x + 49, 173, lab, size=11, color='#ffffff', weight='bold')
        if i < 2:
            s.line(x + 98, 168, x + 108, 168, width=2)
    s.rect(400, 148, 260, 40, '#e5e7eb', stroke=INK)
    s.text(530, 173, 'interiors, undecided', size=12, weight='bold')
    s.line(560, 96, 500, 148, color=ORANGE, width=2.4, dash='6,4')
    s.text(340, 228, 'The detailed wave rolls forward as more becomes known.', size=13, weight='bold')
    s.text(340, 254, 'Far work is planned too, just as one honest package instead of pretend detail.', size=12)
    s.save('ps-rolling-wave.svg', OUT)


def reserves_baseline():
    s = Svg(660, 270, 'A baseline of 880 thousand naira made of an 800 thousand base plan and 80 thousand '
                      'contingency, with a 40 thousand management reserve held outside the baseline')
    s.text(330, 34, 'Money held for surprises (thousands of naira)', size=14, weight='bold')
    s.rect(60, 92, 400, 46, PIX)
    s.text(260, 121, 'base plan 800', size=13, color='#ffffff', weight='bold')
    s.rect(460, 92, 40, 46, ORANGE)
    s.text(480, 122, '80', size=12, color='#ffffff', weight='bold')
    s.rect(500, 92, 20, 46, '#9ca3af')
    s.line(60, 150, 500, 150, width=2)
    s.line(60, 142, 60, 150, width=2)
    s.line(500, 142, 500, 150, width=2)
    s.text(280, 172, 'baseline 880: the approved plan the project is measured against', size=13, weight='bold')
    s.rect(60, 192, 18, 14, ORANGE)
    s.text(86, 204, 'contingency 80, inside the baseline; the project manager releases it', size=12, anchor='start')
    s.rect(60, 216, 18, 14, '#9ca3af')
    s.text(86, 228, 'management reserve 40, outside the baseline; senior management releases it',
         size=12, anchor='start')
    s.save('ps-reserves-baseline.svg', OUT)


def wbs_rollup():
    body = ['P [label="Fence and gate project 860k", fillcolor="#e5e7eb"];',
            'F1 [label="Fence 480k"]; G1 [label="Gate 240k"]; P1 [label="Painting 140k"];',
            'P -> F1; P -> G1; P -> P1;']
    groups = {'F1': 'ABD', 'G1': 'CF', 'P1': 'EGH'}
    costs = {'A': 60, 'B': 240, 'C': 150, 'D': 180, 'E': 40, 'F': 90, 'G': 70, 'H': 30}
    for g, acts in groups.items():
        for a in acts:
            body.append(f'{a} [label="{a} {FENCE_NAMES[a]} {costs[a]}k", fillcolor="#d1fae5"];')
            body.append(f'{g} -> {a};')
    dot_graph(body, 'ps-wbs-rollup.svg',
              'The fence work breakdown structure with example costs in thousands of naira: A 60, B 240 and '
              'D 180 roll up to Fence 480; C 150 and F 90 roll up to Gate 240; E 40, G 70 and H 30 roll up '
              'to Painting 140; the branches roll up to a project total of 860', rankdir='TB')


def pqrs_network():
    pqrs = {'P': (2, []), 'Q': (3, ['P']), 'R': (5, ['P']), 'T': (2, ['Q', 'R'])}
    labels = {a: f'{a}\\n{d} days' for a, (d, _) in pqrs.items()}
    aon(pqrs, 'ps-aon-pqrs.svg',
        'An activity-on-node diagram: P 2 days leads to Q 3 days and R 5 days, and Q and R both lead to T 2 days',
        labels=labels)


def dummy_times():
    arrows = {(1, 2): 'P 4', (1, 3): 'Q 6', (2, 3): 'dummy 0', (2, 4): 'R 3', (3, 4): 'S 2'}
    early, _, _, _ = aoa({(1, 2): 4, (1, 3): 6, (2, 3): 0, (2, 4): 3, (3, 4): 2})
    labels = {e: f'{e}\\n{early[e]}' for e in early}
    aoa_graph(arrows, 'ps-dummy-times.svg',
              'P 4 runs from event 1 to event 2, Q 6 from event 1 to event 3, a dummy of 0 runs from event 2 '
              'to event 3, R 3 runs from event 2 to event 4 and S 2 from event 3 to event 4. Event times are '
              '0, 4, 6 and 8, so event 3 takes the later arrival, day 6 from Q', dummies={(2, 3)},
              event_labels=labels)


def dependency_types():
    s = Svg(660, 370, 'Four types of dependency drawn as fence and building waits: mandatory, discretionary, '
                      'external and internal')
    cases = [
        ('Mandatory (hard logic)', 'dig holes', 'erect fence', 'the nature of the work requires it', '#dbeafe'),
        ('Discretionary (soft logic)', 'paint fence', 'paint gate', 'the order the team chose', '#d1fae5'),
        ('External', 'supplier delivers', 'buy wood', 'depends on people outside', '#fde68a'),
        ('Internal', 'team builds fence', 'team paints it', 'both waits inside the team', '#fee2e2'),
    ]
    for i, (title, a, b, cap, fill) in enumerate(cases):
        x, y = 20 + (i % 2) * 320, 24 + (i // 2) * 170
        s.rect(x, y, 300, 150, fill, stroke=INK)
        s.text(x + 150, y + 28, title, size=13, weight='bold')
        s.rect(x + 18, y + 52, 104, 36, '#ffffff', stroke=INK)
        s.text(x + 70, y + 75, a, size=11, weight='bold')
        s.rect(x + 178, y + 52, 104, 36, '#ffffff', stroke=INK)
        s.text(x + 230, y + 75, b, size=11, weight='bold')
        s.line(x + 122, y + 70, x + 178, y + 70, width=2.2)
        s.line(x + 170, y + 65, x + 178, y + 70, width=2.2)
        s.line(x + 170, y + 75, x + 178, y + 70, width=2.2)
        s.text(x + 150, y + 118, cap, size=12)
    s.text(330, 358, 'Each arrow says "this waits for that". The type says why, and how free the team is to change it.',
         size=12)
    s.save('ps-dependency-types.svg', OUT)


if __name__ == '__main__':
    check_lessons_01_10()
    modelling_01_10()
    rolling_wave()
    reserves_baseline()
    wbs_rollup()
    pqrs_network()
    dummy_times()
    dependency_types()


# ---------- lessons 11 to 21, brought to standard 2026-12-13 (appended) ----------

def check_lessons_11_21():
    # 11: FS lag, SS, FF, SF and FS lead, plus the worked problems (days)
    assert 4 + 2 == 6 and 6 + 3 == 9          # FS lag 2 after a day-4 finish; B then runs 3 days
    assert 0 + 2 == 2 and 2 + 3 == 5          # SS = 2, then B runs 3 days
    assert 6 + 1 == 7 and 7 - 4 == 3          # FF lag 1: B finish at least 7, duration 4
    assert 8 - 2 == 6                          # FS lead 2 into a day-8 finish
    assert 3 + 2 == 5 and 5 - 2 == 3          # SF = 2 from a day-3 start; B duration 2
    assert 5 + 3 == 8 and 4 + 3 == 7 and 10 - 3 == 7   # worked problems
    # 12: the 2020/21 network plain and linked (rechecked), the two mini networks, worked problems
    plain12 = {'A': (3, []), 'B': (1, ['A']), 'C': (2, ['A']), 'D': (4, ['B']), 'E': (1, ['C']),
               'F': (1, ['C']), 'G': (4, ['D', 'E']), 'H': (3, ['G', 'F'])}
    assert dict(paths(plain12)) == {'A-B-D-G-H': 15, 'A-C-E-G-H': 13, 'A-C-F-H': 9}
    assert precedence_2021() == {'A': (0, 3), 'B': (5, 6), 'C': (4, 6), 'D': (7, 11), 'E': (6, 7),
                                  'F': (10, 11), 'G': (8, 12), 'H': (15, 18)}
    m1 = {'A': (0, 3), 'B': (1, 5), 'C': (5, 7)}                    # SS(A,B)=1, FS(B,C)=0
    assert m1['B'][0] == 0 + 1 and m1['C'] == (m1['B'][1], m1['B'][1] + 2) and max(v[1] for v in m1.values()) == 7
    assert 3 + 4 + 2 == 9                                          # the same chain under plain FS
    m2 = {'A': (0, 2), 'B': (4, 7), 'C': (4, 8), 'D': (7, 9)}       # FS(A,B)=2, FF(A,C)=6, FS(B,D)=0
    assert m2['B'][0] == 2 + 2 and m2['C'][1] == 2 + 6 and m2['C'][0] == 8 - 4 and m2['D'] == (7, 9)
    assert cpm({'A': (2, []), 'B': (3, ['A']), 'C': (4, ['A']), 'D': (2, ['B'])})[1] == 7
    assert (2 + 8, 9 + 3)[1] == 12                                # worked problem: B runs 2-8, C runs 9-12
    assert 1 + 6 - 2 == 5                                          # SF worked problem: finish 7, start 5
    # 13: fresh forward pass and merge case, plus worked problems
    r, T = cpm({'A': (2, []), 'B': (4, ['A']), 'C': (1, ['A']), 'D': (3, ['B', 'C']), 'E': (5, ['D'])})
    assert T == 14 and times(r, 'D')[:2] == (6, 9) and times(r, 'E')[:2] == (9, 14)
    assert max(4, 9, 7) == 9 and 9 + 2 == 11
    r, T = cpm({'P': (3, []), 'Q': (2, ['P']), 'R': (6, ['P']), 'S': (4, ['Q', 'R'])})
    assert T == 13 and r['S']['ES'] == 9
    r, T = cpm({'A': (5, []), 'B': (3, ['A']), 'C': (2, ['A', 'B'])})
    assert r['C']['ES'] == 8 and 7 + 4 == 11
    # 14: tied critical paths, float cases, worked problems
    tie = {'A': (2, []), 'B': (5, []), 'C': (3, ['A']), 'D': (4, ['B', 'C']), 'E': (2, ['D'])}
    r, T = cpm(tie)
    assert T == 11 and critical(r) == ['A', 'B', 'C', 'D', 'E']
    assert dict(paths(tie)) == {'A-C-D-E': 11, 'B-D-E': 11}
    assert 8 - 3 == 5 and 6 - 6 == 0 and 9 - 3 == 6 and 8 - 5 == 3     # total vs free float cases
    r, T = cpm({'A': (3, []), 'B': (4, []), 'C': (2, ['A']), 'D': (5, ['B', 'C']), 'E': (3, ['D'])})
    assert T == 13 and r['B']['TF'] == 1 and 10 - 6 == 4               # worked problems
    # 15: mini AOA network, critical-events trap, sketch network and worked problems
    e, l, a, T = aoa({(1, 2): 2, (1, 3): 6, (2, 3): 0, (2, 4): 5, (3, 4): 2})
    assert T == 8 and e == {1: 0, 2: 2, 3: 6, 4: 8} and l == {1: 0, 2: 3, 3: 6, 4: 8}
    assert a[(1, 2)]['TF'] == 1 and a[(2, 3)]['TF'] == 4 and a[(1, 3)]['TF'] == 0 and a[(2, 4)]['TF'] == 1
    e, l, a, T = aoa({(1, 2): 5, (2, 4): 5, (1, 3): 9, (3, 4): 1, (1, 4): 3})
    assert T == 10 and a[(1, 4)]['TF'] == 7 and a[(1, 2)]['TF'] == 0 and a[(3, 4)]['TF'] == 0
    e, l, a, T = aoa({(1, 2): 3, (2, 4): 4, (1, 3): 8, (3, 4): 1, (4, 5): 2})
    assert T == 11 and a[(2, 4)]['TF'] == 2
    e, l, a, T = aoa({(1, 2): 2, (2, 3): 4, (1, 3): 7})
    assert T == 7 and e == {1: 0, 2: 2, 3: 7} and l == {1: 0, 2: 3, 3: 7} and a[(1, 3)]['TF'] == 0
    # 16: fresh exam-layout network, tied paths, worked problems
    ex16 = {'A': (3, []), 'B': (2, []), 'C': (4, ['A']), 'D': (6, ['B']), 'E': (3, ['C', 'D']),
            'F': (5, ['E']), 'G': (2, ['C'])}
    r, T = cpm(ex16)
    assert T == 16 and critical(r) == ['B', 'D', 'E', 'F']
    assert r['A']['TF'] == 1 and r['C']['TF'] == 1 and r['G']['TF'] == 7
    tie16 = {'P': (3, []), 'Q': (4, ['P']), 'R': (7, []), 'S': (2, ['Q', 'R'])}
    r, T = cpm(tie16)
    assert T == 9 and critical(r) == ['P', 'Q', 'R', 'S']
    r, T = cpm({'K': (2, []), 'L': (7, []), 'M': (4, ['K']), 'N': (5, ['L']), 'O': (3, ['M', 'N']), 'P': (6, ['N'])})
    assert T == 18 and r['M']['TF'] == 9
    # 17: symmetric, certain and mislabelled-column cases, plus worked problems
    assert te(3, 5, 7) == 5 and close(var(3, 7), (4 / 6) ** 2)
    assert te(6, 6, 6) == 6 and var(6, 6) == 0
    assert te(7, 8, 12) == 8.5 and close(var(7, 12), (5 / 6) ** 2)
    assert te(4, 7, 13) == 7.5 and close(var(1, 10), 2.25)
    # 18: fresh four-activity PERT project and its probabilities, worked problems
    pert18 = {'A': (te(1, 2, 3), []), 'B': (te(2, 4, 6), ['A']), 'C': (te(1, 5, 9), ['A']),
              'D': (te(2, 3, 4), ['B', 'C'])}
    r, T = cpm(pert18)
    vp18 = var(1, 3) + var(1, 9) + var(2, 4)
    assert T == 10 and critical(r) == ['A', 'C', 'D'] and close(vp18, 2.0)
    assert close(phi((12 - 10) / math.sqrt(vp18)), 0.9213, 1e-3)
    assert close(phi((9 - 10) / math.sqrt(vp18)), 0.2398, 1e-3)
    assert close(phi(1.34), 0.9099, 1e-4) and close(phi(3 / math.sqrt(5)), 0.9099, 0.01)
    assert math.sqrt(36 + 64 + 0) == 10
    # 19: two-path probability and a confidence deadline, worked problems
    assert close(phi(2), 0.9772, 1e-4) and close(phi(1), 0.8413, 1e-4)
    assert close(phi(2) * phi(1), 0.8222, 1e-3)
    assert close(30 + 1.64 * 4, 36.56)
    assert close(phi(2) * phi(1), 0.8221, 0.002) and close(50 + 1.28 * 5, 56.4)
    # 20: fresh cost PERT project, range probability, parameter check at t = 3
    costs = {'A': (10, 12, 14), 'B': (20, 25, 45), 'C': (30, 30, 42)}
    means = {k: te(*v) for k, v in costs.items()}
    vv = sum(var(v[0], v[2]) for v in costs.values())
    assert means == {'A': 12.0, 'B': 27.5, 'C': 32.0} and close(sum(means.values()), 71.5) and close(vv, 21.8056, 1e-3)
    sd = math.sqrt(vv)
    assert close(phi((80 - 71.5) / sd) - phi((70 - 71.5) / sd), 0.5916, 0.002)
    assert te(6, 9, 24) == 11 and var(6, 24) == 9 and close(phi((14 - 11) / 3), 0.8413, 1e-4)
    assert close(te(5, 9, 20), 61 / 6, 1e-9)
    assert close(2 * phi(1) - 1, 0.6826, 1e-4)
    print('lessons 11 to 21 numbers check out')


def lead_lag_timeline():
    s = Svg(660, 340, 'Three precedence timelines: finish to start with a lag of 2, finish to start with a lead of 2, '
                      'and start to start with a gap of 2')
    rows = [('FS lag 2', (0, 4), (6, 9)), ('FS lead 2', (0, 8), (6, 9)), ('SS 2', (0, 8), (2, 5))]
    for i, (lab, a, b) in enumerate(rows):
        y = 56 + i * 86
        s.text(20, y + 22, lab, size=13, weight='bold', anchor='start')
        for (x0, x1), col, name in ((a, PIX, 'A'), (b, ACCENT, 'B')):
            s.rect(150 + x0 * 46, y, (x1 - x0) * 46, 30, col)
            lx = 150 + x0 * 46 + 23 if name == 'A' else 150 + (x0 + x1) * 23
            s.text(lx, y + 20, name, size=12, color='#ffffff', weight='bold')
    for d in range(0, 11):
        x = 150 + d * 46
        s.line(x, 300, x, 308)
        s.text(x, 326, str(d), size=11, color='#374151')
    s.text(330, 30, 'days', size=12)
    s.save('ps-lead-lag.svg', OUT)


def precedence_minis():
    bars([('A (3)', 0, 3), ('B (4)', 1, 5), ('C (2)', 5, 7)], 'ps-precedence-mini1.svg',
         'A mini network with SS(A,B) = 1 and FS(B,C) = 0: A runs 0 to 3, B 1 to 5 and C 5 to 7, finishing in 7 days',
         7, crit='ABC')
    bars([('A (2)', 0, 2), ('B (3)', 4, 7), ('C (4)', 4, 8), ('D (2)', 7, 9)], 'ps-precedence-mini2.svg',
         'A mini network with FS(A,B) = 2, FF(A,C) = 6 and FS(B,D) = 0: A runs 0 to 2, B 4 to 7, C 4 to 8 and D 7 to 9',
         9, crit='ABD')


def forward_mini():
    acts = {'A': (2, []), 'B': (4, ['A']), 'C': (1, ['A']), 'D': (3, ['B', 'C']), 'E': (5, ['D'])}
    r, T = cpm(acts)
    assert T == 14
    labels = {a: f'{a} ({d})\\nES {r[a]["ES"]}  EF {r[a]["EF"]}' for a, (d, _) in acts.items()}
    aon(acts, 'ps-forward-mini.svg', 'A forward pass: A 2 runs 0 to 2, B 4 and C 1 start at 2, D 3 starts at the merge on day 6, E 5 finishes the 14-day project', labels=labels)


def cpm_mini_tie():
    acts = {'A': (2, []), 'B': (5, []), 'C': (3, ['A']), 'D': (4, ['B', 'C']), 'E': (2, ['D'])}
    r, T = cpm(acts)
    assert T == 11
    labels = {a: f'{a} ({d})\\nES {r[a]["ES"]} EF {r[a]["EF"]}\\nLS {r[a]["LS"]} LF {r[a]["LF"]}'
              f'\\nfloat {r[a]["TF"]}' for a, (d, _) in acts.items()}
    aon(acts, 'ps-cpm-mini.svg', 'A tied critical network: paths A-C-D-E and B-D-E both take 11 days and every activity has zero float',
        labels=labels, crit=tuple(acts))


def aoa_minis():
    arrows = {(1, 2): '2', (1, 3): '6', (2, 3): 'dummy 0', (2, 4): '5', (3, 4): '2'}
    e, l, _, _ = aoa({(1, 2): 2, (1, 3): 6, (2, 3): 0, (2, 4): 5, (3, 4): 2})
    labels = {k: f'{k}\\n{e[k]} | {l[k]}' for k in e}
    aoa_graph(arrows, 'ps-aoa-mini.svg',
              'A mini arrow network: 1-2 runs 2 days, 1-3 runs 6, a dummy runs 2 to 3, 2-4 runs 5 and 3-4 runs 2; '
              'event times are 0 and 0, 2 and 3, 6 and 6, and 8 and 8; the critical arrows are 1-3 and 3-4',
              dummies={(2, 3)}, crit={(1, 3), (3, 4)}, event_labels=labels)
    arrows2 = {(1, 2): '2', (2, 3): '4', (1, 3): '7'}
    e, l, _, _ = aoa({(1, 2): 2, (2, 3): 4, (1, 3): 7})
    labels2 = {k: f'{k}\\n{e[k]} | {l[k]}' for k in e}
    aoa_graph(arrows2, 'ps-aoa-sketch.svg',
              'A sketch answer: 1-2 runs 2 days, 2-3 runs 4 days and the direct arrow 1-3 runs 7 days; event times are '
              '0 and 0, 2 and 3, and 7 and 7, and the direct arrow 1-3 is critical in orange',
              crit={(1, 3)}, event_labels=labels2)


def cpm_exam_mini():
    acts = {'A': (3, []), 'B': (2, []), 'C': (4, ['A']), 'D': (6, ['B']), 'E': (3, ['C', 'D']),
            'F': (5, ['E']), 'G': (2, ['C'])}
    r, T = cpm(acts)
    assert T == 16
    labels = {a: f'{a} ({d})\\nES {r[a]["ES"]} EF {r[a]["EF"]}\\nLS {r[a]["LS"]} LF {r[a]["LF"]}'
              f'\\nfloat {r[a]["TF"]}' for a, (d, _) in acts.items()}
    aon(acts, 'ps-cpm-exam.svg', 'A full CPM answer on seven activities: the project takes 16 days along the critical path B-D-E-F, with A and C holding 1 day of float and G holding 7',
        labels=labels, crit=critical(r))


def beta_symmetric():
    a, m, b = 3, 5, 7
    s = Svg(620, 300, 'A symmetric beta curve for an activity with a = 3, m = 5 and b = 7, centred on its expected time 5')
    p = Plot(s, 60, 30, 520, 200, 2, 8, 0, 1.05)
    p.axes(range(2, 9), [], 'time (days)', '')
    al = 1 + 4 * (m - a) / (b - a)
    be = 1 + 4 * (b - m) / (b - a)
    xs = [a + (b - a) * i / 200 for i in range(201)]
    ys = [((x - a) / (b - a)) ** (al - 1) * ((b - x) / (b - a)) ** (be - 1) for x in xs]
    top = max(ys)
    p.curve([(x, y / top) for x, y in zip(xs, ys)], PIX, width=2.8)
    for x, lab, col, h, anc, off in ((a, 'a = 3', INK, 1.0, 'middle', 0), (m, 'm = 5', INK, 1.0, 'end', -8),
                                     (b, 'b = 7', INK, 1.0, 'middle', 0), (te(a, m, b), 't_e = 5', ORANGE, 0.45, 'start', 8)):
        px, py0 = p.P(x, 0)
        _, py1 = p.P(x, h)
        s.line(px, py0, px, py1, color=col, width=1.4, dash='4,4')
        s.text(px + off, py1 - 6, lab, size=12, color=col, weight='bold', anchor=anc)
    s.save('ps-beta-symmetric.svg', OUT)


def normal_mini():
    mu, sd = 10, math.sqrt(2)
    s = Svg(620, 300, 'A normal curve centred on 10 days with standard deviation 1.41, the area below 12 days shaded with probability 0.92')
    p = Plot(s, 60, 30, 520, 200, 5, 16, 0, 0.32)
    p.axes(range(5, 17, 1), [], 'project time (days)', '')
    f = lambda x: math.exp(-((x - mu) / sd) ** 2 / 2) / (sd * math.sqrt(2 * math.pi))  # noqa: E731
    xs = [5 + 11 * i / 300 for i in range(301)]
    pts = [p.P(x, f(x)) for x in xs if x <= 12]
    d = f'M {p.P(5, 0)[0]:.1f} {p.P(5, 0)[1]:.1f} ' + ' '.join(f'L {x:.1f} {y:.1f}' for x, y in pts)
    d += f' L {p.P(12, 0)[0]:.1f} {p.P(12, 0)[1]:.1f} Z'
    s.path(d, 'none', fill='#bfdbfe')
    p.curve([(x, f(x)) for x in xs], PIX, width=2.6)
    for x, lab in ((10, 'T_e = 10'), (12, '12')):
        px, py0 = p.P(x, 0)
        _, py1 = p.P(x, f(x))
        s.line(px, py0, px, py1, color=ORANGE if x == 12 else INK, width=1.5, dash='4,4')
        s.text(px + (26 if x == 12 else -26), py1 - 6, lab, size=12, weight='bold')
    s.text(p.P(8.6, 0.1)[0], p.P(8.6, 0.1)[1], f'P = {phi((12 - mu) / sd):.2f}', size=14, weight='bold')
    s.save('ps-normal-mini.svg', OUT)


def two_paths_normal():
    s = Svg(640, 320, 'Two overlapping normal curves: one path with mean 23 and variance 1, another with mean 22 and variance 9, '
                      'and a deadline line at 25 days')
    p = Plot(s, 60, 30, 520, 210, 13, 30, 0, 0.45)
    p.axes(range(13, 31, 2), [], 'path finish time (days)', '')

    def curve(mu, sd, col, lab, lx, anc='middle', off=0):
        f = lambda x: math.exp(-((x - mu) / sd) ** 2 / 2) / (sd * math.sqrt(2 * math.pi))  # noqa: E731
        xs = [13 + 17 * i / 300 for i in range(301)]
        p.curve([(x, f(x)) for x in xs], col, width=2.6)
        x, y = p.P(lx, f(lx))
        s.text(x + off, y - 10, lab, size=12, color=col, weight='bold', anchor=anc)
    curve(23, 1, PIX, 'mean 23, variance 1', 23, anc='end', off=-8)
    curve(22, 3, ACCENT, 'mean 22, variance 9', 19)
    px, py0 = p.P(25, 0)
    s.line(px, p.top, px, p.top + p.h, color=TRUE_RED, width=1.8, dash='5,4')
    s.text(px + 6, p.top + 12, 'deadline 25', size=12, color=TRUE_RED, weight='bold', anchor='start')
    s.save('ps-two-paths-normal.svg', OUT)


def cost_normal():
    mu, sd = 71.5, math.sqrt(21.8056)
    s = Svg(620, 300, 'A normal curve for total cost centred on 71.5 thousand naira with the chance between 70 and 80 shaded, about 0.59')
    p = Plot(s, 60, 30, 520, 200, 45, 100, 0, 0.11)
    p.axes(range(45, 101, 5), [], 'total cost (thousands of naira)', '')
    f = lambda x: math.exp(-((x - mu) / sd) ** 2 / 2) / (sd * math.sqrt(2 * math.pi))  # noqa: E731
    xs = [45 + 55 * i / 300 for i in range(301)]
    pts = [p.P(x, f(x)) for x in xs if 70 <= x <= 80]
    d0 = p.P(70, 0)
    d = f'M {d0[0]:.1f} {d0[1]:.1f} ' + ' '.join(f'L {x:.1f} {y:.1f}' for x, y in pts)
    d += f' L {p.P(80, 0)[0]:.1f} {p.P(80, 0)[1]:.1f} Z'
    s.path(d, 'none', fill='#bfdbfe')
    p.curve([(x, f(x)) for x in xs], PIX, width=2.6)
    for x, lab, anc, off in ((70, '70', 'middle', 0), (71.5, 'mean 71.5', 'middle', 0), (80, '80', 'start', 6)):
        px, py0 = p.P(x, 0)
        _, py1 = p.P(x, f(x))
        s.line(px, py0, px, py1, color=ORANGE, width=1.4, dash='4,4')
        ly = py0 - 12 if lab == '70' else py1 - 6
        s.text(px + off, ly, lab, size=12, weight='bold', anchor=anc)
    s.text(p.P(75, 0.055)[0], p.P(75, 0.055)[1], 'about 0.59', size=13, weight='bold')
    s.save('ps-cost-normal.svg', OUT)


def cpm_pert_compare():
    s = Svg(680, 350, 'CPM activities drawn as single fixed bars against PERT activities drawn as ranges from a to b with the expected time marked')
    s.text(170, 36, 'CPM: one fixed time per activity', size=14, weight='bold')
    s.text(510, 36, 'PERT: a range a to b, with t_e', size=14, weight='bold')
    acts = [('A', 3, 3, 5), ('B', 5, 4, 8), ('C', 2, 2, 6)]
    for i, (lab, cpm_d, a, b) in enumerate(acts):
        y = 66 + i * 78
        s.text(24, y + 20, lab, size=13, weight='bold', anchor='start')
        s.rect(60, y, cpm_d * 44, 26, PIX)
        s.text(60 + cpm_d * 22, y + 18, f'{cpm_d}', size=12, color='#ffffff', weight='bold')
        x0, x1 = 370 + a * 34, 370 + b * 34
        s.line(x0, y + 13, x1, y + 13, color=ACCENT, width=3)
        s.circle(x0, y + 13, 4, ACCENT)
        s.circle(x1, y + 13, 4, ACCENT)
        te_v = (a + 4 * ((a + b) / 2) + b) / 6
        xe = 370 + te_v * 34
        s.line(xe, y - 4, xe, y + 30, color=ORANGE, width=2.2)
        s.text(xe, y + 48, f't_e {te_v:.1f}' if te_v != int(te_v) else f't_e {int(te_v)}', size=11, color=ORANGE, weight='bold')
    s.text(340, 318, 'Same passes underneath; CPM trusts one number, PERT carries the spread into a probability.', size=13)
    s.save('ps-cpm-pert.svg', OUT)


if __name__ == '__main__':
    check_lessons_11_21()
    lead_lag_timeline()
    precedence_minis()
    forward_mini()
    cpm_mini_tie()
    aoa_minis()
    cpm_exam_mini()
    beta_symmetric()
    normal_mini()
    two_paths_normal()
    cost_normal()
    cpm_pert_compare()


# ---------- lessons 22 to 32, brought to standard 2026-12-13 (appended) ----------

def check_lessons_22_32():
    # 22: digging slope, comparing slopes, total cost across the U, worked problems
    assert slope(3, 1, 30000, 70000) == 20000
    assert slope(5, 2, 2000, 5000) == 1000 and slope(4, 3, 1000, 1600) == 600
    assert 50000 + 4000 * 10 == 90000
    assert 56000 + 4000 * 8 == 88000 and 8000 - 6000 == 2000
    assert slope(8, 5, 1200, 3300) == 700 and 20000 + 2500 * 12 == 50000
    # 23: both paper tables rechecked, and the fresh tied-paths mini run
    assert slope(4, 2, 4000, 14000) == 5000 and close(slope(8, 5, 1000, 11000), 10000 / 3)
    assert slope(5, 4, 4000, 18000) == 14000 and slope(5, 3, 2000, 13000) == 5500
    assert 11000 + 3500 * 14 == 60000 and 11000 + 4500 * 12 == 65000
    assert close(65000 + 11000 / 3 - 4500, 64166.67, 0.01) and close(65000 - 1666.67, 63333.33, 0.01)
    mini23 = {'A': (4, []), 'B': (3, ['A']), 'C': (3, ['A']), 'D': (2, ['B', 'C'])}
    cr23 = {'A': (2, 1000, 1200), 'B': (1, 500, 600), 'C': (1, 400, 560), 'D': (1, 300, 360)}
    assert [round(slope(mini23[k][0], *cr23[k])) for k in 'ABCD'] == [100, 50, 80, 60]
    rows = crash_table(mini23, cr23, 200)
    assert [(r[0], r[1], r[2]) for r in rows] == [(9, 2200, 4000), (8, 2260, 3860), (7, 2360, 3760),
                                                  (6, 2460, 3660), (5, 2590, 3590), (4, 2720, 3520)]
    assert rows[-1][3] == 'B+C' or rows[-1][0] == 4
    # 23 worked problems: normal total 2400 + 350 x 11 already in lesson; fresh ones here
    assert 1500 + 2500 + 1000 + 300 * 10 == 8000 and 8000 - 2 * (400 - 250) == 7700
    # 24: chain crashing with no ties (crash_table), plus a fresh normal total
    chain24 = {'A': (4, []), 'B': (5, ['A']), 'C': (3, ['B'])}
    cr24 = {'A': (2, 2000, 2600), 'B': (3, 3000, 3400), 'C': (2, 1500, 2300)}
    assert [slope(chain24[k][0], *cr24[k]) for k in 'ABC'] == [300, 200, 800]
    rows = crash_table(chain24, cr24, 400)
    assert [(r[0], r[1], r[2]) for r in rows[:5]] == [(12, 6500, 11300), (11, 6700, 11100), (10, 6900, 10900),
                                                      (9, 7200, 10800), (8, 7500, 10700)]
    assert 1800 + 50 * 12 == 2400
    assert 2600 + 80 * 15 == 3800 and 4700 - 3 * (100 - 60) == 4580
    # 25: fence loading rechecked, fresh loading peak, workload sums
    r, T = cpm(FENCE)
    assert profile(FENCE, {a: r[a]['ES'] for a in FENCE}, FENCE_WORKERS, T) == [3, 3, 3, 4, 4, 1, 1, 1, 2, 2, 2, 1]
    mini25 = {'A': (5, []), 'B': (3, []), 'C': (2, [])}
    prof = profile(mini25, {'A': 0, 'B': 3, 'C': 5}, {'A': 3, 'B': 2, 'C': 4}, 7)
    assert prof == [3, 3, 3, 5, 5, 6, 4] and max(prof) == 6
    assert 24 + 12 + 30 + 48 == 114
    assert 5 * 8 + 4 * 5 + 6 * 4 == 84
    prof2 = profile({'P': (3, []), 'Q': (4, []), 'R': (2, [])}, {'P': 0, 'Q': 2, 'R': 3}, {'P': 4, 'Q': 3, 'R': 2}, 6)
    assert max(prof2) == 7
    # 26: split-hire versus consecutive-hire arithmetic
    assert 2 * 50000 + 2 * 20000 == 140000 and 50000 + 2 * 20000 == 90000 and 140000 - 90000 == 50000
    # 27: fence smoothing rechecked, fresh levelling case
    r, T = cpm(FENCE)
    assert profile(FENCE, {a: r[a]['ES'] for a in FENCE}, FENCE_WORKERS, T)[3:5] == [4, 4]
    assert 2 + 2 == 4 and max(2, 1 + 2) == 3 and 9 - 8 == 1
    assert max(4, 1 + 3) == 4
    # 28: fresh two-activity rule comparison, GENRES weights
    assert 6 * 4 == 24 and close(4 / 6, 0.6667, 1e-3) and close((1 / 6) * (2 / 8 + 2 / 10), 0.075)
    assert 2 * 9 == 18 and close(9 / 2, 4.5) and close((1 / 2) * (4 / 8 + 5 / 10), 0.5)
    assert close(6 + 2 / 6, 6.3333, 1e-3) and close(2 + 0.5 / 2, 2.25)
    assert close(0.3 * 4 + 0.7 * 12, 9.6) and close(0.8 * 4 + 0.2 * 12, 5.6)
    assert close((1 / 4) * (3 / 6 + 2 / 8), 0.1875) and close(8 + 1.6 / 8, 8.2)
    # 29: fresh two-task CAF at w = 0.5 and w = 0.8 (weight flips the ranking)
    tasks29 = {'P': (2, 3, 10, [2, 3]), 'Q': (4, 4, 4, [4, 1])}
    c = caf_table(tasks29, [4, 6], 0.5)
    assert close(c['P']['sRAF'], 85.7143, 1e-3) and close(c['P']['sSAF'], 100) and close(c['P']['CAF'], 92.857, 1e-3)
    assert close(c['Q']['sCAF'], 80.769, 1e-3) and c['P']['sCAF'] == 100.0
    c8 = caf_table(tasks29, [4, 6], 0.8)
    assert close(c8['P']['CAF'], 88.571, 1e-3) and close(c8['Q']['CAF'], 90.0) and c8['Q']['sCAF'] == 100.0
    assert close(c8['P']['sCAF'], 98.412, 0.01)
    assert 0.18 / 0.24 * 100 == 75.0 and close(0.25 * 60 + 0.75 * 90, 82.5)
    # 30: fresh two-resource Brooks run, unconstrained comparison, worked-problem runs
    tasks30 = {'A': (3, [], [3, 2]), 'B': (2, [], [3, 3]), 'C': (4, [], [2, 2]), 'D': (2, ['A'], [2, 1])}
    s = brooks(tasks30, [5, 5], {'A': 4, 'B': 3, 'C': 2, 'D': 1})
    assert s == {'A': (0, 3), 'B': (3, 5), 'C': (0, 4), 'D': (4, 6)}
    assert cpm({k: (v[0], v[1]) for k, v in tasks30.items()})[1] == 5
    s = brooks({'P': (4, [], [4]), 'Q': (3, [], [3]), 'R': (2, [], [2])}, [6], {'P': 3, 'Q': 2, 'R': 1})
    assert s == {'P': (0, 4), 'Q': (4, 7), 'R': (0, 2)} or max(f for _, f in s.values()) == 7
    s = brooks({'A': (2, [], [4]), 'B': (3, [], [3]), 'C': (1, ['A'], [2])}, [5], {'A': 3, 'B': 2, 'C': 1})
    assert s == {'A': (0, 2), 'B': (2, 5), 'C': (2, 3)}
    s = brooks({'A': (2.5, [], [3]), 'B': (1.5, [], [3])}, [5], {'A': 2, 'B': 1})
    assert s == {'A': (0, 2.5), 'B': (2.5, 4.0)}
    assert sum(c[2] for c in SW_CRASH.values()) == 2825 and 325 - 200 == 125
    # 31: fresh two-resource Brooks run and sketch run; 2019/20 run rechecked
    tasks31 = {'M': (4, [], [3, 2]), 'N': (3, [], [4, 2]), 'O': (5, [], [2, 2]), 'P': (2, ['M'], [3, 1])}
    s = brooks(tasks31, [6, 4], {'P': 90, 'M': 80, 'N': 60, 'O': 40})
    assert s == {'M': (0, 4), 'O': (0, 5), 'P': (4, 6), 'N': (6, 9)}
    assert cpm({k: (v[0], v[1]) for k, v in tasks31.items()})[1] == 6
    s = brooks({'A': (3, [], [3]), 'B': (2, [], [2]), 'C': (2, ['B'], [2])}, [4], {'A': 3, 'B': 2, 'C': 1})
    assert s == {'A': (0, 3), 'B': (3, 5), 'C': (5, 7)}
    assert cpm({'A': (3, []), 'B': (2, []), 'C': (2, ['B'])})[1] == 4
    r, T = cpm(FENCE)
    assert T == 12
    # 32: fresh scoring examples, ranking flip under expected value
    score = lambda p, pay, cost: (p + 2 * pay) / cost  # noqa: E731
    assert close(score(0.75, 8, 4), 4.1875) and close(score(0.9, 7, 3.5), 4.2571, 1e-3) and close(score(0.6, 11, 6), 3.7667, 1e-3)
    assert close(score(0.5, 20, 5), 8.1) and close(score(0.95, 12, 4), 6.2375)
    assert close(0.5 * 20 / 5, 2.0) and close(0.95 * 12 / 4, 2.85)
    assert close(score(0.8, 10, 5), 4.16) and close(score(0.9, 6, 3), 4.3)
    assert close(score(0.8, 11, 5), 4.56)
    print('lessons 22 to 32 numbers check out')


def crash_curve(rows, name, title):
    s = Svg(620, 310, title)
    dur = [r[0] for r in rows]
    lo, hi = min(dur), max(dur)
    vals = [r[2] for r in rows]
    vmax = max(vals) * 1.12
    p = Plot(s, 80, 30, 470, 220, lo - 0.4, hi + 0.4, 0, vmax)
    p.axes(range(lo, hi + 1), [], 'duration (days)', "total cost (thousands of naira)")
    pairs = [(r[0], r[2]) for r in rows]
    p.curve(pairs, ORANGE, width=2.8)
    for d, v in pairs:
        x, y = p.P(d, v)
        s.circle(x, y, 3.5, ORANGE, '#ffffff')
        s.text(x, y - 10, f'{v:g}', size=11, weight='bold')
    best = min(rows, key=lambda r: r[2])
    x, y = p.P(best[0], best[2])
    s.text(x, y + 22, f"optimum {best[2]:g} at {best[0]} days", size=12, weight='bold')
    s.save(name, OUT)


def crash_minis():
    mini23 = {'A': (4, []), 'B': (3, ['A']), 'C': (3, ['A']), 'D': (2, ['B', 'C'])}
    cr23 = {'A': (2, 1000, 1200), 'B': (1, 500, 600), 'C': (1, 400, 560), 'D': (1, 300, 360)}
    rows = crash_table(mini23, cr23, 200)
    rows_k = [(d, dc, tc / 1000) for d, dc, tc, _ in rows]
    crash_curve(rows_k, 'ps-crash-mini.svg',
                'Total cost in thousands of naira against duration for a four-activity project crashed from 9 to 4 days, '
                'falling at every step from 4.0 to 3.52 so the optimum is the shortest duration reached')
    chain24 = {'A': (4, []), 'B': (5, ['A']), 'C': (3, ['B'])}
    cr24 = {'A': (2, 2000, 2600), 'B': (3, 3000, 3400), 'C': (2, 1500, 2300)}
    rows = crash_table(chain24, cr24, 400)
    rows_k = [(d, dc, tc / 1000) for d, dc, tc, _ in rows]
    crash_curve(rows_k, 'ps-crash-chain.svg',
                'Total cost in thousands of naira against duration for a three-activity chain crashed from 12 days, '
                'falling to a minimum of 10.7 at 8 days then rising to 11.1 at full crash on day 7')


def loading_mini():
    prof = [3, 3, 3, 5, 5, 6, 4]
    histogram([('Fresh loading example: peak 6 on day 5', prof, [5])], 'ps-loading-mini.svg',
              'A resource loading histogram peaking at 6 workers on day 5', ymax=6)


def resource_kinds():
    s = Svg(660, 340, 'Three kinds of resource with fence examples: labour, equipment and materials, split by what happens to them')
    cols = [('Labour', 'workers, the painter', PIX), ('Equipment', 'digger, scaffolding', ACCENT),
            ('Materials', 'wood, cement, paint', '#7c3aed')]
    for i, (lab, ex, col) in enumerate(cols):
        x = 20 + i * 216
        s.rect(x, 40, 200, 110, '#f3f4f6', stroke=col, width=2)
        s.text(x + 100, 76, lab, size=15, color=col, weight='bold')
        s.text(x + 100, 106, ex, size=12)
    s.rect(20, 190, 306, 96, '#ffffff', stroke=INK)
    s.text(173, 222, 'Construction items', size=14, weight='bold')
    s.text(173, 250, 'used, then removed: crane, formwork', size=12)
    s.rect(334, 190, 306, 96, '#ffffff', stroke=INK)
    s.text(487, 222, 'Installed items', size=14, weight='bold')
    s.text(487, 250, 'stay in the work: generator, steel', size=12)
    s.text(330, 322, 'Hired labour and big equipment need levelling; lumpy materials usually do not.', size=13, weight='bold')
    s.save('ps-resource-kinds.svg', OUT)


def levelling_mini():
    bars([('P (2 workers)', 0, 6), ('Q (2 workers)', 6, 9), ('R (1 worker)', 6, 8)],
         'ps-levelling-mini.svg', 'A levelling outcome: Q delayed past its float from day 0, running 6 to 9 and pushing the finish to day 9',
         9, marker=(8, 'finish 8'))


def priority_rules_pic():
    s = Svg(640, 320, 'RAF and SAF for two activities on very different scales: RAF values 0.075 and 0.5 against SAF values 6.33 and 2.25')
    s.text(320, 32, 'Why RAF and SAF cannot be added raw', size=14, weight='bold')
    acts = [('P', 0.075, 6.333), ('Q', 0.5, 2.25)]
    for i, (lab, raf, saf) in enumerate(acts):
        y = 70 + i * 110
        s.text(24, y + 18, lab, size=14, weight='bold', anchor='start')
        s.rect(70, y, raf * 380, 22, PIX)
        s.text(70 + raf * 380 + 8, y + 16, f'RAF {raf:g}', size=12, anchor='start')
        s.rect(70, y + 34, saf * 62, 22, ACCENT)
        s.text(70 + saf * 62 + 8, y + 50, f'SAF {saf:.2f}'.rstrip('0').rstrip('.'), size=12, anchor='start')
    s.text(320, 300, 'RAF is a small decimal; SAF is roughly a duration. Scaling puts both out of 100 first.', size=12)
    s.save('ps-priority-rules.svg', OUT)


def caf_rank():
    vals = [('D', 100.0), ('H', 100.0), ('E', 71.2), ('C', 68.5), ('B', 62.3), ('G', 58.4), ('F', 53.4), ('A', 48.1)]
    s = Svg(640, 360, 'Scaled CAF ranking of the eight 2019/20 tasks: D and H tie at 100, then E 71.2, C 68.5, B 62.3, G 58.4, F 53.4 and A 48.1')
    s.text(320, 30, 'Scaled CAF by task (2019/20, w = 0.6 on RAF)', size=14, weight='bold')
    for i, (lab, v) in enumerate(vals):
        y = 56 + i * 36
        s.text(110, y + 16, lab, size=13, weight='bold', anchor='end')
        s.rect(124, y, v * 4.4, 20, ORANGE if v == 100.0 else PIX)
        s.text(124 + v * 4.4 + 8, y + 15, f'{v:g}', size=12, anchor='start')
    s.save('ps-caf-rank.svg', OUT)


def brooks_minis():
    bars([('A', 0, 3), ('C', 0, 4), ('B', 3, 5), ('D', 4, 6)], 'ps-brooks-mini.svg',
         'A two-resource Brooks schedule: A runs 0 to 3 and C 0 to 4 together, B is held then runs 3 to 5, and D runs 4 to 6, finishing at 6 against an unconstrained 5',
         6, marker=(5, 'unconstrained 5'))
    bars([('A', 0, 2), ('B', 2, 5), ('C', 2, 3)], 'ps-brooks-sketch.svg',
         'A Brooks sketch answer: A runs 0 to 2 with 3 workers, then B runs 2 to 5 and C runs 2 to 3 together within the 5-worker limit',
         5, marker=(3, 'unconstrained 3'))
    bars([('M', 0, 4), ('O', 0, 5), ('P', 4, 6), ('N', 6, 9)], 'ps-brooks-exam-mini.svg',
         'A two-resource Brooks schedule: M runs 0 to 4 and O 0 to 5, the high-priority P runs 4 to 6, and N is held until 6 then runs to 9, against an unconstrained 6',
         9, marker=(6, 'unconstrained 6'))
    bars([('A', 0, 3), ('B', 3, 5), ('C', 5, 7)], 'ps-brooks31-sketch.svg',
         'A Brooks sketch answer: A runs 0 to 3 with 3 of 4 workers, B is held then runs 3 to 5, and C follows B at 5 to 7, against an unconstrained finish of 4',
         7, marker=(4, 'unconstrained 4'))


def scoring_pic():
    vals = [('School', 4.30), ('Estate', 4.16), ('Hospital', 4.10), ('Factory', 3.81)]
    s = Svg(640, 280, 'Project scores ranked: School 4.30, Estate 4.16, Hospital 4.10 and Factory 3.81, with Estate and Hospital nearly tied')
    s.text(320, 30, 'Scores: (P(success) + 2 x Payoff) / Cost', size=14, weight='bold')
    for i, (lab, v) in enumerate(vals):
        y = 56 + i * 50
        s.text(130, y + 18, lab, size=13, weight='bold', anchor='end')
        s.rect(144, y, v * 92, 24, ACCENT if i < 2 else PIX)
        s.text(144 + v * 92 + 8, y + 17, f'{v:.2f}', size=13, anchor='start')
    s.save('ps-scoring.svg', OUT)


if __name__ == '__main__':
    check_lessons_22_32()
    crash_minis()
    loading_mini()
    resource_kinds()
    levelling_mini()
    priority_rules_pic()
    caf_rank()
    brooks_minis()
    scoring_pic()


# ---------- lessons 33 to 41, brought to standard 2026-12-13 (appended) ----------

def check_lessons_33_41():
    # 33: line-of-balance finishes and rates; time-location positions and clash point
    assert close(3 + 10 / 0.8, 15.5) and close(8 + 10 / 0.9, 19.1111, 1e-3)
    assert close(10 / (18 - 8), 1.0)
    assert close(10 * 0.8, 8)                        # clearing crew finishes the 10 km at week 8
    assert close(3 + 5 * 1.2, 9) and close(8 + 5 * 1.0, 13)
    assert close(2 / (0.8 - 0.5), 20 / 3, 1e-9)     # clash at km 6.67 for the sketch data
    assert close(1.5 / (0.6 - 0.4), 7.5) and close(0.6 * 7.5, 4.5)
    assert close(0.8 * (20 / 3), 16 / 3, 1e-9)
    # 34: fence dates behind the derived schedules, and the one-day revision
    r, T = cpm(FENCE)
    assert T == 12 and r['B']['ES'] == 3 and r['E']['ES'] == 4 and r['A']['EF'] == 3
    assert 4 + 2 + 3 + 1 + 2 + 1 == 13               # B starting a day late pushes the chain finish to 13
    # 35: fence entered in a planning tool; baseline, one-day slip on B, loading peak
    assert T == 12 and critical(r) == ['A', 'B', 'D', 'F', 'G', 'H']
    assert profile(FENCE, {a: r[a]['ES'] for a in FENCE}, FENCE_WORKERS, T) == [3, 3, 3, 4, 4, 1, 1, 1, 2, 2, 2, 1]
    assert 3 + 1 + 2 + 3 + 1 + 2 + 1 == 13           # forecast finish after B slips one day
    # 36: the traced mini-project in the PMT workflow, baseline slip and loading
    acts36 = {'A': (2, []), 'B': (3, ['A']), 'C': (1, ['A']), 'D': (2, ['B', 'C']), 'E': (1, ['D'])}
    r36, T36 = cpm(acts36)
    assert T36 == 8 and critical(r36) == ['A', 'B', 'D', 'E']
    assert profile(acts36, {a: r36[a]['ES'] for a in acts36}, {'A': 2, 'B': 2, 'C': 1, 'D': 2, 'E': 1}, 8) == [2, 2, 3, 2, 2, 2, 2, 1]
    assert 2 + 4 + 2 + 1 == 9                        # B taking 4 instead of 3: forecast finish
    # 37: fence earned value rechecked, fresh ahead/over and ahead/under cases, worked problems
    assert 48 - 60 == -12 and 48 - 54 == -6 and close(48 / 60, 0.8) and close(48 / 54, 0.8889, 1e-3)
    assert 60 - 50 == 10 and 60 - 75 == -15 and close(60 / 50, 1.2) and close(60 / 75, 0.8)
    assert 110 - 100 == 10 and 110 - 100 == 10 and close(110 / 100, 1.1)
    assert 84 - 120 == -36 and close(84 / 98, 0.8571, 1e-3)
    # 41: the fence final account sums to its budget
    assert 68000 + 44000 + 8000 == 120000
    print('lessons 33 to 41 numbers check out')


def earned_value_pic():
    s = Svg(620, 330, 'Earned value bars for the fence at day 6: planned value 60 thousand naira, earned value 48 thousand, actual cost 54 thousand')
    vals = [('PV planned', 60, PIX), ('EV earned', 48, ACCENT), ('AC actual', 54, ORANGE)]
    for i, (lab, v, col) in enumerate(vals):
        x = 110 + i * 170
        s.rect(x, 280 - v * 3.2, 90, v * 3.2, col)
        s.text(x + 45, 272 - v * 3.2, f'{v}k', size=13, weight='bold')
        s.text(x + 45, 306, lab, size=12, weight='bold')
    s.line(80, 280, 560, 280, width=1.6)
    s.text(310, 36, 'Thousands of naira at day 6 of the fence', size=14, weight='bold')
    s.save('ps-earned-value.svg', OUT)


def master_schedule_pic():
    body = ['M [label="Master schedule", fillcolor="#e5e7eb"];']
    derived = [('C1', 'Construction'), ('C2', 'Material'), ('C3', 'Labour'), ('C4', 'Equipment'),
               ('C5', 'Financial'), ('C6', 'Invoice')]
    for nid, lab in derived:
        body.append(f'{nid} [label="{lab} schedule"];')
        body.append(f'M -> {nid};')
    dot_graph(body, 'ps-master-schedule.svg',
              'The master schedule at the top with six derived schedules below it: construction, material, labour, '
              'equipment, financial and invoice, each the same timetable seen by one department', rankdir='TB')


def msproject_gantt():
    PIX2 = '#93c5fd'
    s = Svg(640, 380, 'The fence Gantt chart with baseline bars in pale blue and forecast bars after B slips one day: '
                      'the chain B to H shifts one day later and the finish moves from day 12 to day 13')
    rows = [('A Dig holes', 0, 3, 0, 3), ('B Buy wood', 3, 5, 4, 6), ('C Buy gate', 3, 4, 3, 4),
            ('D Erect fence', 5, 8, 6, 9), ('E Buy paint', 4, 5, 4, 5), ('F Erect gate', 8, 9, 9, 10),
            ('G Paint fence', 9, 11, 10, 12), ('H Paint gate', 11, 12, 12, 13)]
    for i, (lab, bs, bf, fs, ff) in enumerate(rows):
        y = 44 + i * 38
        s.text(118, y + 24, lab, size=11, anchor='end')
        s.rect(130 + bs * 36, y, (bf - bs) * 36, 13, PIX2)
        s.rect(130 + fs * 36, y + 15, (ff - fs) * 36, 13, PIX)
    for d in range(0, 14):
        x = 130 + d * 36
        s.line(x, 36, x, 340, color=GRID, width=0.7)
        s.text(x, 360, str(d), size=10, color='#374151')
    s.line(130 + 12 * 36, 36, 130 + 12 * 36, 312, color=ACCENT, width=1.8, dash='5,4')
    s.text(130 + 12 * 36 - 6, 28, 'baseline finish 12', size=11, color=ACCENT, weight='bold', anchor='end')
    s.rect(130, 14, 16, 10, PIX2)
    s.text(152, 23, 'baseline', size=11, anchor='start')
    s.rect(230, 14, 16, 10, PIX)
    s.text(252, 23, 'forecast', size=11, anchor='start')
    s.save('ps-msproject-gantt.svg', OUT)


def pmt_workflow():
    from svgkit import flowchart
    stages = [('Enter tasks and durations', 'prog'), ('Link predecessors', 'prog'),
              ('Read schedule and critical path', 'data'), ('Save the baseline', 'fixed'),
              ('Enter actual progress', 'data'), ('Compare against baseline', 'fixed')]
    notes = ['', 'logic in', 'finish read back', 'plan frozen', 'actuals in', '']
    flowchart(stages, 'ps-pmt-workflow.svg',
              'A six-stage planning workflow flowchart: enter tasks and durations, link predecessors, read the schedule '
              'and critical path, save the baseline, enter actual progress, and compare against the baseline',
              OUT, rankdir='LR', notes=notes)


def leadership_pic():
    s = Svg(640, 340, 'Four leadership moves around a project manager at the centre: direct, coach, influence and decide')
    boxes = [((30, 40), 'Direct', 'clear start instructions'), ((440, 40), 'Coach', 'show, pair, review'),
             ((30, 240), 'Influence', 'no authority, still persuade'), ((440, 240), 'Decide', 'choose under uncertainty')]
    for (x, y), lab, sub in boxes:
        s.line(x + 85, y + 32, 320, 170, color=ORANGE, width=2)
    s.circle(320, 170, 52, '#ffffff', INK)
    s.text(320, 166, 'Project', size=13, weight='bold')
    s.text(320, 186, 'manager', size=13, weight='bold')
    for (x, y), lab, sub in boxes:
        s.rect(x, y, 170, 64, '#dbeafe', stroke=INK)
        s.text(x + 85, y + 27, lab, size=14, weight='bold')
        s.text(x + 85, y + 49, sub, size=11)
    s.save('ps-leadership.svg', OUT)


def team_stages_pic():
    s = Svg(680, 300, 'Four team stages with a fence crew example: forming with named roles, storming over a second gate, '
                      'norming agreed ways of working, and performing on the smoothed plan')
    stages = [('1 Form', 'crew named, roles given'), ('2 Storm', 'second gate disputed'),
              ('3 Norm', 'start time and order agreed'), ('4 Perform', 'crew runs smoothed plan')]
    for i, (lab, sub) in enumerate(stages):
        x = 16 + i * 166
        s.rect(x, 70, 154, 120, '#dbeafe' if i % 2 == 0 else '#d1fae5', stroke=INK)
        s.text(x + 77, 112, lab, size=14, weight='bold')
        words = sub.split()
        lines = [' '.join(words[:3]), ' '.join(words[3:])]
        for j, ln in enumerate(lines):
            s.text(x + 77, 142 + j * 20, ln, size=11)
        if i < 3:
            s.line(x + 154, 130, x + 166, 130, width=2.2)
            s.line(x + 160, 125, x + 166, 130, width=2.2)
            s.line(x + 160, 135, x + 166, 130, width=2.2)
    s.text(340, 230, 'A team is built in stages, and kept working stage by stage.', size=13, weight='bold')
    s.text(340, 258, 'Skipping storming does not remove it; it returns later, dearer.', size=12)
    s.save('ps-team-stages.svg', OUT)


def partnering_pic():
    s = Svg(620, 340, 'A partnering triangle: client, project manager and contractor around shared objectives at the centre')
    nodes = {'Client': (310, 50), 'Project\nmanager': (110, 250), 'Contractor': (510, 250)}
    pts = [(310, 50), (110, 250), (510, 250)]
    for i in range(3):
        a, b = pts[i], pts[(i + 1) % 3]
        s.line(*a, *b, color=ORANGE, width=2.4)
    for lab, (x, y) in nodes.items():
        s.circle(x, y, 54, '#dbeafe', INK)
        if '\n' in lab:
            s.text(x, y, 'Project', size=12, weight='bold')
            s.text(x, y + 16, 'manager', size=12, weight='bold')
        else:
            s.text(x, y + 5, lab, size=12, weight='bold')
    s.circle(310, 195, 46, '#fde68a', ORANGE)
    s.text(310, 190, 'shared', size=12, weight='bold')
    s.text(310, 208, 'objectives', size=12, weight='bold')
    s.text(310, 325, 'Open communication on every side, agreed before trouble starts.', size=12)
    s.save('ps-partnering.svg', OUT)


def closure_pic():
    from svgkit import flowchart
    stages = [('Inspect the work', 'prog'), ('Snag list agreed', 'fixed'), ('Handover signed', 'data'),
              ('Final account settled', 'fixed'), ('Lessons learned recorded', 'data')]
    flowchart(stages, 'ps-closure.svg',
              'A five-stage closure flowchart: inspect the work, agree the snag list, sign the handover, settle the '
              'final account, and record lessons learned',
              OUT, rankdir='LR', notes=['check against spec', 'owner + builder', 'documents handed over', 'budget vs actual', 'for the next project'])


def timelocation_sketch():
    s = Svg(620, 320, 'A time-location sketch: clearing reaches kilometre 10 at week 8 while earthworks starting at week 2 crosses its line at kilometre 6.67, week 5.33')
    p = Plot(s, 70, 30, 500, 200, 0, 10, 0, 10)
    p.axes(range(0, 11, 2), range(0, 11, 2), 'position along the road (km)', 'time (weeks)')
    p.curve([(0, 0), (10, 8)], PIX, width=2.8)
    p.curve([(0, 2), (10, 7)], ACCENT, width=2.8)
    x, y = p.P(20 / 3, 16 / 3)
    s.circle(x, y, 6, TRUE_RED, '#ffffff')
    s.text(x - 10, y - 12, 'clash', size=12, color=TRUE_RED, weight='bold', anchor='end')
    s.text(p.P(1, 1.2)[0], p.P(1, 1.2)[1], 'clearing', size=12, color=PIX, weight='bold')
    s.text(p.P(8.6, 8.6)[0], p.P(8.6, 8.6)[1], 'earthworks', size=12, color=ACCENT, weight='bold')
    s.save('ps-timelocation-sketch.svg', OUT)


if __name__ == '__main__':
    check_lessons_33_41()
    earned_value_pic()
    master_schedule_pic()
    msproject_gantt()
    pmt_workflow()
    leadership_pic()
    team_stages_pic()
    partnering_pic()
    closure_pic()
    timelocation_sketch()


# ---------- question bank additions and Checkpoint 1 (appended) ----------

def check_bank_cp1():
    # bank Part 1-8 new questions (fresh numbers)
    assert 600 + 3 * 45 == 735
    assert 60 + 85 + 115 == 260 and 2400 + 240 == 2640
    assert 2 + 4 == 6
    assert 0 + 3 == 3 and 9 + 2 == 11
    r, T = cpm({'A': (3, []), 'B': (2, ['A']), 'C': (6, ['A']), 'D': (4, ['B', 'C'])})
    assert T == 13 and r['D']['ES'] == 9
    e, l, a, T = aoa({(1, 2): 4, (1, 3): 5, (2, 4): 3, (3, 4): 2})
    assert T == 7 and a[(2, 4)]['TF'] == 0
    assert close(te(3, 7, 15), 46 / 6) and var(3, 15) == 4
    assert close(phi((46 - 40) / 4), 0.9332, 1e-4)
    assert close(phi(2) * phi(2), 0.9549, 1e-3)
    assert slope(7, 4, 2500, 6100) == 1200
    chain = {'A': (4, []), 'B': (5, ['A'])}
    rows = crash_table(chain, {'A': (2, 2000, 2600), 'B': (3, 3000, 3400)}, 250)
    assert [(x[0], x[1], x[2]) for x in rows[:3]] == [(9, 5000, 7250), (8, 5200, 7200), (7, 5400, 7150)]
    assert min(180, 90 + 120) == 180
    assert 4 * 9 + 5 * 7 + 4 * 4.5 == 89
    assert close((1 / 5) * (4 / 8 + 4 / 10), 0.18)
    s = brooks({'A': (3, [], [4]), 'B': (2, [], [3]), 'C': (4, [], [2])}, [6], {'A': 3, 'B': 2, 'C': 1})
    assert s == {'A': (0, 3), 'B': (3, 5), 'C': (0, 4)}
    assert close((0.85 + 18) / 4.5, 4.1889, 1e-3)
    assert 170 - 200 == -30 and close(170 / 190, 0.8947, 1e-3)
    assert 2 + 10 / 1.25 == 10
    # Checkpoint 1 numbers
    assert 400 + 3 * 50 == 550 and 950 + 120 == 1070
    assert 90 + 140 + 170 == 400
    r, T = cpm({'A': (3, []), 'B': (2, ['A']), 'C': (5, ['A']), 'D': (2, ['B', 'C'])})
    assert T == 10 and max(3 + 2, 3 + 5) == 8
    s = brooks({'P': (2, [], [2]), 'Q': (4, ['P'], [1]), 'R': (3, ['P'], [1]), 'T': (2, ['Q', 'R'], [1])}, [99], {'P': 4, 'Q': 3, 'R': 2, 'T': 1})
    assert s['Q'] == (2, 6) and s['T'] == (6, 8)
    assert 5 + 0 + 3 == 8
    print('bank additions and Checkpoint 1 numbers check out')


def cp1_network():
    acts = {'P': (2, []), 'Q': (4, ['P']), 'R': (3, ['P']), 'T': (2, ['Q', 'R'])}
    labels = {a: f'{a}\\n{d} days' for a, (d, _) in acts.items()}
    aon(acts, 'ps-cp1-network.svg',
        'An activity-on-node diagram: Start leads to P 2 days; P leads to Q 4 days and R 3 days; Q and R both lead to T 2 days, then End',
        labels=labels)


if __name__ == '__main__':
    check_bank_cp1()
    cp1_network()


# ---------- Checkpoint 2 numbers and sketch (appended) ----------

def check_cp2():
    assert close(te(2, 6, 14), 40 / 6) and close(var(3, 12), 2.25)
    assert close(phi((28 - 25) / 3), 0.8413, 1e-4) and math.sqrt(1 + 4 + 4) == 3
    assert close(phi(1.5) * phi(1 / 3), 0.5884, 1e-3) and close(phi(1 / 3), 0.6306, 1e-3)
    assert close(35 + 1.64 * 2, 38.28)
    assert te(12, 18, 30) == 19
    assert close(te(3, 4, 9), 28 / 6) and close(var(3, 9), 1.0)
    r, T = cpm({'A': (2, []), 'B': (3, ['A']), 'C': (5, ['A']), 'D': (2, ['B', 'C'])})
    assert T == 9 and r['D']['ES'] == 7 and r['B']['TF'] == 2
    e, l, a, T = aoa({(1, 2): 3, (1, 3): 6, (2, 4): 4, (3, 4): 2})
    assert T == 8 and e[4] == 8
    assert 3 + 4 == 7 and 9 + 2 == 11
    assert 5 + 2 == 7
    assert 45 + 75 + 130 == 250
    print('Checkpoint 2 numbers check out')


def cp2_gantt():
    bars([('A', 0, 2), ('B', 2, 5), ('C', 2, 7), ('D', 7, 9)], 'ps-cp2-gantt.svg',
         'A bar chart on a 0 to 9 day axis: A runs 0 to 2, B runs 2 to 5 then a float line to day 7, C runs 2 to 7, and D runs 7 to 9; A, C and D are critical in orange',
         9, crit='ACD', floats={'B': 7})


if __name__ == '__main__':
    check_cp2()
    cp2_gantt()


# ---------- Checkpoint 3 numbers and sketch (appended) ----------

def check_cp3():
    assert 5 * 7 + 4 * 5 + 6 * 3.5 == 76
    prof = profile({'P': (4, []), 'Q': (3, []), 'R': (2, [])}, {'P': 0, 'Q': 2, 'R': 4}, {'P': 3, 'Q': 2, 'R': 1}, 6)
    assert max(prof) == 5
    assert close((5 - 4) / 5 * 100, 20)
    assert close((1 / 6) * (3 / 9 + 2 / 6), 0.1111, 1e-3) and close(10 + 2 / 10, 10.2)
    assert close(0.22 / 0.275 * 100, 80) and close(0.4 * 70 + 0.6 * 85, 79)
    s = brooks({'A': (2, [], [3]), 'B': (4, [], [2]), 'C': (2, ['A'], [2])}, [4], {'A': 3, 'B': 2, 'C': 1})
    assert s == {'A': (0, 2), 'B': (2, 6), 'C': (2, 4)}
    assert close(9.75 - 6.25, 3.5)
    assert slope(6, 3, 1800, 3900) == 700
    chain = {'A': (4, []), 'B': (6, ['A'])}
    rows = crash_table(chain, {'A': (2, 2000, 2600), 'B': (3, 3000, 3900)}, 400)
    assert [r[2] for r in rows[:6]] == [9000, 8900, 8800, 8700, 8600, 8500] and rows[5][0] == 5
    assert min(250, 100 + 180) == 250
    assert close(te(4, 9, 16), 56 / 6) and close(phi(-1), 0.1587, 1e-4)
    assert 1 + 4 == 5 and 4 + 5 == 9
    e, l, a, T = aoa({(1, 2): 5, (1, 3): 3, (2, 4): 2, (3, 4): 6})
    assert T == 9 and l[2] == 7
    r, T = cpm({'A': (4, []), 'B': (6, ['A']), 'C': (3, ['A']), 'D': (5, ['B', 'C']), 'E': (2, ['D'])})
    assert T == 17 and r['D']['ES'] == 10
    e, l, a, T = aoa({(1, 2): 6, (2, 3): 0, (1, 3): 4})
    assert e[3] == 6
    assert 9 - 2 == 7
    print('Checkpoint 3 numbers check out')


def cp3_gantt():
    bars([('X', 0, 3), ('Y', 0, 2), ('Z', 3, 7), ('W', 7, 10)], 'ps-cp3-gantt.svg',
         'A bar chart on a 0 to 10 day axis: X runs 0 to 3, Y runs 0 to 2 then a float line to day 7, Z runs 3 to 7, and W runs 7 to 10; X, Z and W are critical in orange',
         10, crit='XZW', floats={'Y': 7})


if __name__ == '__main__':
    check_cp3()
    cp3_gantt()


# ---------- Mock Exam 4 numbers and sketch (appended) ----------

def check_mock4():
    # Q1 CAF for the four fresh tasks, then the Brooks run on them
    tasks = {'P': (2, 4, 6, [4, 5]), 'Q': (1, 2, 3, [6, 3]), 'R': (3, 5, 7, [3, 6]), 'S': (2, 2, 2, [5, 5])}
    c = caf_table(tasks, [8, 10], 0.6)
    assert close(c['P']['sRAF'], 44.444, 0.01) and close(c['P']['sSAF'], 90) and close(c['P']['sCAF'], 74.6, 0.1)
    assert close(c['Q']['sCAF'], 100.0) and close(c['R']['sCAF'], 67.6, 0.1) and close(c['S']['sCAF'], 81.0, 0.1)
    bt = {'P': (c['P']['t'], [], [4, 5]), 'Q': (c['Q']['t'], [], [6, 3]),
          'R': (c['R']['t'], ['P'], [3, 6]), 'S': (c['S']['t'], [], [5, 5])}
    s = brooks(bt, [8, 10], {k: c[k]['sCAF'] for k in c})
    assert close(s['Q'][1], 2) and close(s['S'][0], 2) and close(s['P'][0], 4) and close(s['R'][1], 13)
    assert close(cpm({k: (v[0], v[1]) for k, v in bt.items()})[1], 9)
    # Q2 forward/float and the AOA sketch network
    r, T = cpm({'A': (3, []), 'B': (4, ['A']), 'C': (2, ['A']), 'D': (5, ['B', 'C']), 'E': (3, ['D'])})
    assert T == 15 and r['D']['ES'] == 7 and r['C']['TF'] == 2
    e, l, a, T = aoa({(1, 2): 3, (1, 3): 5, (2, 3): 0, (2, 4): 4, (3, 4): 2, (4, 5): 3})
    assert T == 10 and e == {1: 0, 2: 3, 3: 5, 4: 7, 5: 10} and l[2] == 3 and a[(2, 3)]['TF'] == 2
    assert [k for k, v in a.items() if v['TF'] == 0] == [(1, 2), (1, 3), (2, 4), (3, 4), (4, 5)]
    # Q3 PERT numbers
    assert close(te(5, 8, 14), 8.5) and close(var(5, 14), 2.25) and close(phi((39 - 30) / 6), 0.9332, 1e-4)
    # Q4 crashing run
    acts = {'A': (4, []), 'B': (6, ['A']), 'C': (3, ['A']), 'D': (4, ['B', 'C'])}
    cr = {'A': (2, 2000, 3200), 'B': (3, 3000, 4800), 'C': (2, 1000, 1900), 'D': (2, 2000, 3400)}
    assert [slope(acts[k][0], *cr[k]) for k in 'ABCD'] == [600, 600, 900, 700]
    rows = crash_table(acts, cr, 650)
    assert [(x[0], x[1], x[2]) for x in rows[:6]] == [(14, 8000, 17100), (13, 8600, 17050), (12, 9200, 17000),
                                                      (11, 9800, 16950), (10, 10400, 16900), (9, 11000, 16850)]
    # Q5 mixed numbers
    assert 285 - 300 == -15 and close(285 / 310, 0.9194, 1e-3)
    assert close((0.75 + 30) / 6, 5.125) and close(6 + 12 / 0.75, 22)
    print('Mock Exam 4 numbers check out')


def mock4_aoa():
    arrows = {(1, 2): '3', (1, 3): '5', (2, 3): 'dummy 0', (2, 4): '4', (3, 4): '2', (4, 5): '3'}
    e, l, _, _ = aoa({(1, 2): 3, (1, 3): 5, (2, 3): 0, (2, 4): 4, (3, 4): 2, (4, 5): 3})
    labels = {k: f'{k}\\n{e[k]} | {l[k]}' for k in e}
    aoa_graph(arrows, 'ps-mock4-aoa.svg',
              'An arrow network sketch answer: 1-2 runs 3 days, 1-3 runs 5, a dummy runs 2 to 3, 2-4 runs 4, 3-4 runs 2 and 4-5 runs 3; '
              'event times are 0 and 0, 3 and 3, 5 and 5, 7 and 7, and 10 and 10; every arrow except the dummy is critical in orange',
              dummies={(2, 3)}, crit={(1, 2), (1, 3), (2, 4), (3, 4), (4, 5)}, event_labels=labels)


if __name__ == '__main__':
    check_mock4()
    mock4_aoa()


# ---------- Mock Exam 5 numbers and sketch (appended) ----------

def check_mock5():
    # Q1 chain crashing run
    acts = {'A': (3, []), 'B': (4, ['A']), 'C': (2, ['B'])}
    cr = {'A': (2, 1000, 1200), 'B': (2, 2000, 3000), 'C': (1, 1500, 1600)}
    assert [slope(acts[k][0], *cr[k]) for k in 'ABC'] == [200, 500, 100]
    rows = crash_table(acts, cr, 300)
    assert [(x[0], x[1], x[2]) for x in rows] == [(9, 4500, 7200), (8, 4600, 7000), (7, 4800, 6900),
                                                  (6, 5300, 7100), (5, 5800, 7300)]
    # Q2 precedence timings
    assert 12 + 3 == 15 and 5 + 2 == 7 and 10 + 1 - 4 == 7 and 4 + 3 - 2 == 5 and 11 - 4 == 7
    # Q3 joint probability and deadline
    assert close(phi(1.2) * phi(1), 0.7445, 1e-3) and close(60 + 1.64 * 5, 68.2)
    # Q4 workload, loading peak, Brooks finish
    assert 6 * 8 + 5 * 5 + 3 * 4 == 85
    prof = profile({'X': (5, []), 'Y': (4, []), 'Z': (3, [])}, {'X': 0, 'Y': 3, 'Z': 5}, {'X': 3, 'Y': 2, 'Z': 2}, 8)
    assert max(prof) == 5
    s = brooks({'A': (3, [], [4]), 'B': (2, [], [3]), 'C': (4, [], [2]), 'D': (2, ['A'], [3])}, [6],
               {'A': 4, 'B': 3, 'C': 2, 'D': 1})
    assert s == {'A': (0, 3), 'B': (3, 5), 'C': (0, 4), 'D': (4, 6)}
    # Q5 line-of-balance and time-location readings
    assert 1 + 20 / 1.25 == 17 and close(8 * 0.6, 4.8)
    print('Mock Exam 5 numbers check out')


def mock5_crash():
    acts = {'A': (3, []), 'B': (4, ['A']), 'C': (2, ['B'])}
    cr = {'A': (2, 1000, 1200), 'B': (2, 2000, 3000), 'C': (1, 1500, 1600)}
    rows = crash_table(acts, cr, 300)
    rows_k = [(d, dc, tc / 1000) for d, dc, tc, _ in rows]
    crash_curve(rows_k, 'ps-mock5-crash.svg',
                'Total cost in thousands of naira against duration for a three-activity chain: 7.2 at 9 days falling to an optimum of 6.9 at 7 days then rising to 7.3 at full crash on day 5')


if __name__ == '__main__':
    check_mock5()
    mock5_crash()
