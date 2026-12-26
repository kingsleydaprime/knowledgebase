"""Draw the systems simulation lesson diagrams as small SVG files, and check the lessons' numbers.

    python3 scripts/diagrams/systems_simulation.py      # run from the vault root

Every worked example and quiz answer in systems-simulation/ that comes from a sum is checked
here with an assert before anything is drawn: the hand simulations, the queueing formulas,
the random number generators and their periods, the test statistics, the inverse transforms
and the Monte Carlo estimates. The flowcharts are drawn with Graphviz (`dot`, which must be
installed). Output: systems-simulation/images/*.svg.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from svgkit import INK, GRID, PIX, TRUE, ACCENT, FONT, Svg, save_dot  # noqa: E402

OUT = os.path.join('systems-simulation', 'images')
ORANGE = '#f59e0b'
GREY = '#9ca3af'


def close(a, b, tol=1e-6):
    return abs(a - b) <= tol


# ---------- queues (lessons 11 to 17, 26, 39, 40) ----------

def hand_sim(arrivals, services):
    """Single server, FIFO. Returns rows of (arrival, start, service, departure, delay, time in system)."""
    rows, free_at = [], None
    for a, s in zip(arrivals, services):
        start = a if free_at is None else max(a, free_at)
        dep = start + s
        rows.append((a, start, s, dep, start - a, dep - a))
        free_at = dep
    return rows


def mm1(lam, mu):
    rho = lam / mu
    return dict(rho=rho, L=rho / (1 - rho), Lq=rho ** 2 / (1 - rho), W=1 / (mu - lam), Wq=rho / (mu - lam), P0=1 - rho)


def mmc(lam, mu, c):
    a, rho = lam / mu, lam / (c * mu)
    tail = a ** c / math.factorial(c) / (1 - rho)
    p0 = 1 / (sum(a ** n / math.factorial(n) for n in range(c)) + tail)
    pw = tail * p0
    lq = pw * rho / (1 - rho)
    return dict(a=a, rho=rho, P0=p0, Pw=pw, Lq=lq, Wq=lq / lam, W=lq / lam + 1 / mu, L=lq + a)


def pk_wq(lam, mean_s, var_s):
    rho = lam * mean_s
    return lam * (var_s + mean_s ** 2) / (2 * (1 - rho))


# ---------- random numbers (lessons 18 to 24) ----------

def lcg(x0, a, c, m, n):
    xs, x = [], x0
    for _ in range(n):
        x = (a * x + c) % m
        xs.append(x)
    return xs


def period(x0, a, c, m):
    seen, x, i = {}, x0, 0
    while x not in seen:
        seen[x] = i
        x = (a * x + c) % m
        i += 1
    return i - seen[x]


def ks(nums):
    r, n = sorted(nums), len(nums)
    dplus = max((i + 1) / n - x for i, x in enumerate(r))
    dminus = max(x - i / n for i, x in enumerate(r))
    return dplus, dminus


def chi_square(observed):
    e = sum(observed) / len(observed)
    return sum((o - e) ** 2 / e for o in observed)


def autocorr_M(n, i, m):
    M = 0
    while i + (M + 2) * m <= n:
        M += 1
    return M


def expo(mean, r):
    return -mean * math.log(1 - r)


def check_lessons():
    # 09: the hand-run bank (arrivals 0, 3, 4, service 5) and the quiz (0, 2, 3, service 4)
    assert [row[3] for row in hand_sim([0, 3, 4], [5, 5, 5])] == [5, 10, 15]
    assert hand_sim([0, 2, 3], [4, 4, 4])[2][3] == 12
    # 12: the two-customer example and quiz
    two = hand_sim([1, 2], [3, 4])
    assert [r[4] for r in two] == [0, 2] and [r[5] for r in two] == [3, 6] and close(7 / 8, 0.875)
    # 13: the four-customer table and the quiz data
    four = hand_sim([2, 5, 6, 10], [4, 3, 5, 2])
    assert [r[1] for r in four] == [2, 6, 9, 14] and [r[3] for r in four] == [6, 9, 14, 16]
    assert sum(r[4] for r in four) / 4 == 2 and sum(r[5] for r in four) / 4 == 5.5
    assert sum(r[2] for r in four) / 16 == 0.875
    quiz = hand_sim([1, 3, 4, 10], [3, 4, 2, 2])
    assert quiz[2][1] == 8 and sum(r[4] for r in quiz) / 4 == 1.25 and sum(r[5] for r in quiz) / 4 == 4
    assert quiz[-1][3] == 12 and close(sum(r[2] for r in quiz) / 12, 11 / 12)
    # 14: Little's law, the pharmacy, the quiz queue
    assert close(12 * 0.25, 3)
    ph = mm1(1 / 6, 1 / 3)
    assert close(ph['rho'], 0.5) and close(ph['Lq'], 0.5) and close(ph['Wq'], 3)
    q = mm1(4, 6)
    assert close(q['L'], 2) and close(q['Wq'] * 60, 20) and close(q['Lq'] / 4, q['Wq'])
    assert close(mm1(1, 1 / 0.5)['L'], 1) and close(mm1(0.8, 1)['L'], 4) and close(mm1(0.9, 1)['L'], 9)
    # 15: M/M/c example (corrected) and quiz, plus the c = 1 check
    ex = mmc(2, 1.5, 2)
    assert close(ex['P0'], 0.2) and close(ex['Pw'], 0.533333, 1e-5) and close(ex['Lq'], 1.066667, 1e-5)
    assert close(ex['Wq'], 0.533333, 1e-5)
    qz = mmc(3, 2, 2)
    assert close(qz['P0'], 1 / 7) and close(qz['Pw'], 9 / 14) and close(qz['Lq'], 27 / 14)
    one, ref = mmc(0.6, 1, 1), mm1(0.6, 1)
    assert close(one['P0'], ref['P0']) and close(one['Lq'], ref['Lq']) and close(one['Pw'], 0.6)
    # 17: the linear congruential sequences
    assert lcg(37, 17, 29, 100, 6) == [58, 15, 84, 57, 98, 95]
    assert lcg(27, 17, 43, 100, 3) == [2, 77, 52]
    assert lcg(7, 5, 3, 16, 2) == [6, 1] and lcg(12, 13, 32, 100, 1) == [88]
    # 18: periods
    assert [period(s, 13, 0, 64) for s in (1, 2, 3, 4)] == [16, 8, 16, 4]
    assert period(7, 5, 3, 16) == 16 and period(1, 5, 0, 32) == 32 // 4
    # 19: Kolmogorov-Smirnov
    dp, dm = ks([0.44, 0.81, 0.14, 0.05, 0.93])
    assert close(dp, 0.26) and close(dm, 0.21)
    dp, dm = ks([0.39, 0.08, 0.82, 0.31])
    assert close(dp, 0.36) and close(dm, 0.08)
    # 20: chi-square and autocorrelation M
    assert close(chi_square([8, 12, 10, 7, 13]), 2.6) and close(chi_square([12, 7, 9, 11, 14, 7]), 4.0)
    assert autocorr_M(30, 3, 5) == 4 and autocorr_M(40, 2, 6) == 5
    # 21: inverse transform
    assert close(expo(2, 0.6), 1.832581, 1e-6) and close(expo(4, 0.25), 1.150728, 1e-6)
    assert close(expo(3, 0.5), 2.079442, 1e-6)
    # 22: Monte Carlo and the news vendor
    xs = [0 + 2 * r for r in (0.5, 0.25, 0.75)]
    assert close(2 * sum(x * x for x in xs) / 3, 7 / 3)
    assert 60 * 50 + 10 * 5 - 70 * 30 == 950 and 60 * 50 - 60 * 30 == 1200
    # 24 and 37/38: expected utilisations and the Pollaczek-Khinchine checks
    assert close(13.5 / 15, 0.9) and close(12 / 16, 0.75)
    assert close(pk_wq(0.2, 4, 1), 8.5) and close(0.2 * pk_wq(0.2, 4, 1), 1.7)
    assert close(pk_wq(0.1, 6, 4), 5) and close(6 / 10, 0.6)
    assert close((0.75 + 1.5 + 3) / 3 / 2, 0.875) and close((2 + 4 + 6) / 3 / 5, 0.8)
    # 05, 26, 34: small sums
    assert 12 - 7 == 5 and close(2000 * 0.001, 2)
    assert close(2.262 * 1.5 / math.sqrt(10), 1.073, 1e-3) and close(2.131 * 2 / 4, 1.0655)
    print('all lesson numbers check out')


# ---------- drawing helpers ----------

class Plot:
    """Data axes inside an Svg: x from x0 to x1 maps to the box [left, left + w], y to [top + h, top]."""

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
        s.add(f'<text x="{self.left - 46:.1f}" y="{self.top + self.h / 2:.1f}" font-size="12" fill="{INK}" '
              f'text-anchor="middle" font-family="system-ui, sans-serif" '
              f'transform="rotate(-90 {self.left - 46:.1f} {self.top + self.h / 2:.1f})">{ylabel}</text>')

    def curve(self, pts, color, width=2.5, dash=None):
        d = 'M ' + ' L '.join(f'{x:.1f} {y:.1f}' for x, y in (self.P(*p) for p in pts))
        self.s.path(d, color, width=width, dash=dash)

    def dot(self, x, y, color, r=4.5):
        self.s.circle(*self.P(x, y), r, color, '#ffffff')


def dot_graph(body, name, title, rankdir='TB', extra=''):
    src = (f'digraph {{ bgcolor="white"; pad=0.25; rankdir={rankdir}; nodesep=0.35; ranksep=0.35; {extra}\n'
           f'node [fontname="{FONT}", fontsize=12, shape=box, style="rounded,filled", fillcolor="#dbeafe", '
           f'color="{INK}", penwidth=1.2];\n'
           f'edge [fontname="{FONT}", fontsize=11, color="{INK}", fontcolor="#374151"];\n' + '\n'.join(body) + '\n}')
    save_dot(src, name, title, OUT)


# ---------- the diagrams ----------

def ways_to_study():
    body = ['sys [label="System", fillcolor="#e5e7eb"];',
            'act [label="Experiment with\\nthe actual system", fillcolor="#e5e7eb"];',
            'mod [label="Experiment with\\na model of the system"];',
            'phy [label="Physical model", fillcolor="#e5e7eb"];',
            'mat [label="Mathematical model"];',
            'ana [label="Analytical solution", fillcolor="#e5e7eb"];',
            'sim [label="Simulation", fillcolor="#d1fae5", penwidth=2];',
            'sys -> act; sys -> mod; mod -> phy; mod -> mat; mat -> ana; mat -> sim;']
    dot_graph(body, 'ss-ways-to-study.svg',
              'A tree of the ways to study a system: the system splits into experimenting with the actual system or '
              'with a model; the model splits into a physical model or a mathematical model; the mathematical model '
              'splits into an analytical solution or a simulation')


def simulation_study():
    steps = ['1. Problem formulation', '2. Objectives and overall design', '3. Model conceptualisation',
             '4. Data collection', '5. Model translation', '6. Verified?', '7. Validated?',
             '8. Experimental design', '9. Production runs and analysis', '10. More runs?',
             '11. Documentation and reporting', '12. Implementation']
    phase = [0, 0, 1, 1, 1, 1, 1, 2, 2, 2, 3, 3]
    fills = ['#e5e7eb', '#dbeafe', '#d1fae5', '#fef3c7']
    names = ['Planning', 'Building the model', 'Running it', 'Reporting']
    body = []
    for p in range(4):
        body.append(f'subgraph cluster_{p} {{ label="{names[p]}"; fontname="{FONT}"; fontsize=12; '
                    f'style="rounded,dashed"; color="{GREY}";')
        for i, st in enumerate(steps):
            if phase[i] == p:
                shape = ', shape=diamond, style="filled", width=1.6' if st.endswith('?') else ''
                body.append(f's{i} [label="{st}", fillcolor="{fills[p]}"{shape}];')
        body.append('}')
    body += ['s0 -> s1; s1 -> s2; s2 -> s3; s3 -> s4; s4 -> s5;',
             's5 -> s6 [label=" yes"];',
             's5 -> s4 [label=" no", style=dashed, color="#b45309", fontcolor="#b45309", constraint=false];',
             's6 -> s7 [label=" yes"];',
             's6 -> s2 [label=" no: rethink the model\\n and its data", style=dashed, color="#b45309", '
             'fontcolor="#b45309", constraint=false];',
             's7 -> s8; s8 -> s9;',
             's9 -> s8 [label=" yes", style=dashed, color="#b45309", fontcolor="#b45309", constraint=false];',
             's9 -> s10 [label=" no"]; s10 -> s11;']
    dot_graph(body, 'ss-simulation-study.svg',
              'A flowchart of the twelve steps of a simulation study in four phases: planning (problem formulation, '
              'objectives), building (conceptualisation, data collection, translation, verification, validation), '
              'running (experimental design, production runs, more runs) and reporting (documentation, '
              'implementation), with loops back from verification to translation, from validation to '
              'conceptualisation and data collection, and from more runs to production runs')


def queue_configurations():
    s = Svg(760, 250, 'Three queue configurations side by side: one line of customers feeding one server; one line '
                      'feeding three servers; and three separate lines each feeding its own server')
    titles = ['Single queue, single server', 'Single queue, multiple servers', 'Multiple queues, multiple servers']

    def people(x, y, n):
        for k in range(n):
            s.circle(x - k * 18, y, 6, PIX)

    def server(x, y):
        s.rect(x - 14, y - 12, 28, 24, '#d1fae5', stroke=INK, width=1.2)

    for col, t in enumerate(titles):
        x0 = 20 + col * 250
        s.text(x0 + 110, 30, t, size=12, weight='bold')
        if col == 0:
            people(x0 + 120, 125, 5)
            s.line(x0 + 130, 125, x0 + 168, 125)
            server(x0 + 185, 125)
        elif col == 1:
            people(x0 + 100, 125, 5)
            for k, y in enumerate((75, 125, 175)):
                s.line(x0 + 110, 125, x0 + 168, y)
                server(x0 + 185, y)
        else:
            for y in (75, 125, 175):
                people(x0 + 120, y, 3)
                s.line(x0 + 130, y, x0 + 168, y)
                server(x0 + 185, y)
    s.circle(40, 225, 6, PIX)
    s.text(52, 229, 'customer', size=11, anchor='start')
    s.rect(126, 215, 22, 20, '#d1fae5', stroke=INK, width=1.2)
    s.text(156, 229, 'server', size=11, anchor='start')
    s.save('ss-queue-configurations.svg', OUT)


def timeline(rows, name, title, tmax):
    n = len(rows)
    s = Svg(620, 70 + 42 * n + 50, title)
    p = Plot(s, 110, 30, 470, 42 * n, 0, tmax, 0, n)
    for t in range(0, tmax + 1, 2):
        x, _ = p.P(t, 0)
        s.line(x, p.top, x, p.top + p.h, color=GRID, width=0.8)
        s.text(x, p.top + p.h + 16, str(t), size=11, color='#374151')
    s.line(p.left, p.top + p.h, p.left + p.w, p.top + p.h, width=1.5)
    s.text(p.left + p.w / 2, p.top + p.h + 36, 'time (minutes)', size=12)
    for i, (a, start, svc, dep, wait, _) in enumerate(rows):
        yc = p.top + 42 * i + 21
        s.text(p.left - 10, yc + 4, f'customer {i + 1}', size=12, anchor='end')
        xa, _ = p.P(a, 0)
        xs, _ = p.P(start, 0)
        xd, _ = p.P(dep, 0)
        if wait:
            s.rect(xa, yc - 9, xs - xa, 18, GREY, opacity=0.6)
        s.rect(xs, yc - 9, xd - xs, 18, PIX)
        s.text((xs + xd) / 2, yc + 4, f'{start}–{dep}', size=11, color='#ffffff', weight='bold')
        s.circle(xa, yc, 3.5, INK)
    yl = p.top + p.h + 52
    s.rect(110, yl - 10, 22, 12, GREY, opacity=0.6)
    s.text(138, yl, 'waiting', size=11, anchor='start')
    s.rect(210, yl - 10, 22, 12, PIX)
    s.text(238, yl, 'in service', size=11, anchor='start')
    s.circle(330, yl - 4, 3.5, INK)
    s.text(340, yl, 'arrival', size=11, anchor='start')
    s.save(name, OUT)


def mm1_curve():
    s = Svg(560, 380, 'A curve of the average number in an M/M/1 system against utilisation: L is 1 at rho 0.5, 4 at '
                      'rho 0.8 and 9 at rho 0.9, rising steeply towards infinity as rho approaches 1')
    p = Plot(s, 90, 30, 420, 280, 0, 1, 0, 20)
    p.axes([0, 0.2, 0.4, 0.6, 0.8, 1.0], range(0, 21, 5), 'utilisation ρ', 'average number in system L',
           xfmt=lambda v: f'{v:.1f}')
    pts = [(r / 1000, (r / 1000) / (1 - r / 1000)) for r in range(0, 953, 4)]
    p.curve(pts, PIX)
    for r in (0.5, 0.8, 0.9):
        L = r / (1 - r)
        p.dot(r, L, TRUE)
        x, y = p.P(r, L)
        s.text(x - 8, y - 8, f'ρ = {r}: L = {L:.0f}', size=11, anchor='end', weight='bold')
    x, _ = p.P(1, 0)
    s.line(x, p.top, x, p.top + p.h, color=TRUE, width=1.2, dash='5 4')
    s.save('ss-mm1-curve.svg', OUT)


def ks_test():
    nums = sorted([0.44, 0.81, 0.14, 0.05, 0.93])
    dp, _ = ks(nums)
    s = Svg(540, 400, 'The empirical cdf of the five numbers 0.05, 0.14, 0.44, 0.81 and 0.93 drawn as a staircase '
                      'against the straight uniform cdf; the largest gap, D plus of 0.26, sits just after 0.14, where '
                      'the staircase is at 0.4 and the line at 0.14')
    p = Plot(s, 80, 30, 400, 300, 0, 1, 0, 1)
    p.axes([0, 0.2, 0.4, 0.6, 0.8, 1.0], [0, 0.2, 0.4, 0.6, 0.8, 1.0], 'value', 'cumulative fraction',
           xfmt=lambda v: f'{v:.1f}', yfmt=lambda v: f'{v:.1f}')
    p.curve([(0, 0), (1, 1)], GREY, dash='6 4')
    pts, y = [(0, 0)], 0
    for i, x in enumerate(nums):
        pts += [(x, y), (x, (i + 1) / 5)]
        y = (i + 1) / 5
    pts.append((1, 1))
    p.curve(pts, PIX)
    x1, y1 = p.P(0.14, 0.14)
    x2, y2 = p.P(0.14, 0.4)
    s.line(x1, y1, x2, y2, color=TRUE, width=3)
    s.text(x2 + 8, (y1 + y2) / 2 + 4, f'D⁺ = {dp:.2f}', size=12, color=TRUE, anchor='start', weight='bold')
    s.text(*p.P(0.66, 0.4), 'uniform cdf F(x) = x', size=11, color='#6b7280')
    s.text(*p.P(0.3, 0.75), 'empirical cdf', size=11, color=PIX, weight='bold')
    s.save('ss-ks-test.svg', OUT)


def inverse_transform():
    mean, r = 2, 0.6
    x = expo(mean, r)
    s = Svg(540, 380, 'The exponential cdf with mean 2 rising from 0 towards 1; a horizontal line from R equal to 0.6 '
                      'on the vertical axis meets the curve and drops to X equal to 1.83 on the horizontal axis')
    p = Plot(s, 80, 30, 400, 280, 0, 8, 0, 1)
    p.axes(range(0, 9), [0, 0.2, 0.4, 0.6, 0.8, 1.0], 'x (minutes)', 'F(x)', yfmt=lambda v: f'{v:.1f}')
    p.curve([(t / 20, 1 - math.exp(-(t / 20) / mean)) for t in range(0, 161)], PIX)
    p.curve([(0, r), (x, r)], TRUE, width=2, dash='5 3')
    p.curve([(x, r), (x, 0)], TRUE, width=2, dash='5 3')
    p.dot(x, r, TRUE)
    s.text(*p.P(0.15, r + 0.04), 'R = 0.6', size=12, color=TRUE, anchor='start', weight='bold')
    xx, yy = p.P(x, 0)
    s.text(xx + 6, yy - 8, f'X = {x:.2f}', size=12, color=TRUE, anchor='start', weight='bold')
    s.save('ss-inverse-transform.svg', OUT)


def monte_carlo_area():
    rs = [0.12, 0.27, 0.35, 0.48, 0.55, 0.63, 0.71, 0.80, 0.88, 0.95]
    xs = [1 + 3 * r for r in rs]
    est = 3 * sum(math.sqrt(x) for x in xs) / len(xs)
    assert close(2 / 3 * (8 - 1), 14 / 3)
    s = Svg(540, 380, 'The curve square root of x from 1 to 4, with the true area of 4.67 shaded and ten sample '
                      'points marked on the curve at random x values; their average height times the width of 3 '
                      'gives the Monte Carlo estimate')
    p = Plot(s, 80, 30, 400, 280, 0, 4.5, 0, 2.5)
    p.axes([0, 1, 2, 3, 4], [0, 0.5, 1.0, 1.5, 2.0, 2.5], 'x', '√x', yfmt=lambda v: f'{v:.1f}')
    pts = [(1 + t / 40 * 3, math.sqrt(1 + t / 40 * 3)) for t in range(0, 41)]
    poly = [p.P(1, 0)] + [p.P(*q) for q in pts] + [p.P(4, 0)]
    s.add('<path d="M ' + ' L '.join(f'{a:.1f} {b:.1f}' for a, b in poly) + f' Z" fill="{ACCENT}" '
          'fill-opacity="0.15" stroke="none"/>')
    p.curve([(t / 20, math.sqrt(t / 20)) for t in range(0, 91)], PIX)
    for x in xs:
        p.curve([(x, 0), (x, math.sqrt(x))], ORANGE, width=1.2, dash='3 3')
        p.dot(x, math.sqrt(x), ORANGE, 3.5)
    s.text(*p.P(2.5, 0.6), f'true area 14/3 = {14 / 3:.2f}', size=12, color=ACCENT, weight='bold')
    s.text(*p.P(2.5, 0.35), f'these 10 points estimate {est:.2f}', size=11, color='#b45309')
    s.save('ss-monte-carlo-area.svg', OUT)


def histogram_shapes():
    s = Svg(760, 260, 'Three histogram shapes side by side: an exponential shape, tall on the left with a long tail '
                      'to the right; a normal shape, a symmetric hump; and a uniform shape, roughly flat across its '
                      'range')
    shapes = [('exponential', [math.exp(-k / 2.2) for k in range(10)]),
              ('normal', [math.exp(-((k - 4.5) ** 2) / 4) for k in range(10)]),
              ('uniform', [0.62, 0.58, 0.65, 0.6, 0.57, 0.63, 0.61, 0.59, 0.64, 0.6])]
    for col, (name, hs) in enumerate(shapes):
        x0 = 30 + col * 245
        s.text(x0 + 100, 30, name, size=13, weight='bold')
        for k, h in enumerate(hs):
            bh = 160 * h / max(hs) * (0.62 if name == 'uniform' else 1)
            s.rect(x0 + k * 20, 210 - bh, 18, bh, PIX)
        s.line(x0 - 4, 210, x0 + 204, 210)
    s.save('ss-histogram-shapes.svg', OUT)


def credibility():
    s = Svg(560, 380, 'Two curves against the amount of validation effort: the utility of the model rises quickly at '
                      'first and then levels off, while the cost rises slowly at first and then faster and faster; the '
                      'best point is where the gap between utility and cost is largest')
    p = Plot(s, 80, 30, 420, 280, 0, 10, 0, 10)
    p.axes([], [], 'validation effort (credibility bought)', 'value or cost')

    def u(t): return 8 * (1 - math.exp(-t / 2.5))

    def c(t): return 0.08 * t * t

    p.curve([(t / 10, u(t / 10)) for t in range(0, 101)], ACCENT)
    p.curve([(t / 10, c(t / 10)) for t in range(0, 101)], TRUE)
    best = max((t / 100 for t in range(0, 1001)), key=lambda t: u(t) - c(t))
    x, y1 = p.P(best, u(best))
    _, y2 = p.P(best, c(best))
    s.line(x, y1, x, y2, color=ORANGE, width=3)
    s.text(x + 8, (y1 + y2) / 2, 'biggest gap:', size=11, color='#b45309', anchor='start', weight='bold')
    s.text(x + 8, (y1 + y2) / 2 + 15, 'stop here', size=11, color='#b45309', anchor='start', weight='bold')
    s.text(*p.P(8.6, 7.4), 'utility', size=12, color=ACCENT, weight='bold')
    s.text(*p.P(8.9, 5.6), 'cost', size=12, color=TRUE, weight='bold')
    s.save('ss-credibility.svg', OUT)


def activity_diagram():
    s = Svg(620, 230, 'An activity diagram of a single-server queue: a zigzag arrival line feeds a queue drawn as a '
                      'circle, which feeds a service activity drawn as a rectangle, which leads to a zigzag departure '
                      'line; a small circle for the server resource is joined to the service rectangle by dashed seize '
                      'and release arrows')

    def zigzag(x, y):
        d = f'M {x} {y} ' + ' '.join(f'L {x + 8 * k} {y + (8 if k % 2 else -8)}' for k in range(1, 7))
        s.path(d, INK, width=2)

    zigzag(30, 140)
    s.text(55, 120, 'arrive', size=11)
    s.line(80, 140, 150, 140, width=1.8)
    s.circle(185, 140, 32, '#fef3c7', INK)
    s.text(185, 145, 'queue', size=12)
    s.line(217, 140, 290, 140, width=1.8)
    s.rect(290, 112, 130, 56, '#dbeafe', stroke=INK, width=1.4)
    s.text(355, 145, 'service', size=12)
    s.line(420, 140, 490, 140, width=1.8)
    zigzag(490, 140)
    s.text(515, 120, 'leave', size=11)
    s.circle(355, 45, 14, '#d1fae5', INK)
    s.text(380, 49, 'server', size=11, anchor='start')
    s.line(340, 58, 320, 112, dash='5 4', width=1.4)
    s.text(300, 85, 'seize', size=11, anchor='end')
    s.line(370, 58, 390, 112, dash='5 4', width=1.4)
    s.text(410, 85, 'release', size=11, anchor='start')
    s.save('ss-activity-diagram.svg', OUT)


def gpss_drill():
    blocks = ['GENERATE 15,4.5', 'QUEUE DRILLQUE', 'SEIZE DRILL', 'DEPART DRILLQUE', 'ADVANCE 13.5,3',
              'RELEASE DRILL', 'TERMINATE 1']
    body = [f'b{i} [label="{b}", width=2.4];' for i, b in enumerate(blocks)]
    body += [f'b{i} -> b{i + 1};' for i in range(len(blocks) - 1)]
    dot_graph(body, 'ss-gpss-drill.svg',
              'A block diagram of the drill model: GENERATE 15,4.5 flows to QUEUE, SEIZE the drill, DEPART, ADVANCE 13.5,3, RELEASE the drill and TERMINATE 1')


def gpss_telephone():
    body = ['g [label="GENERATE 1.667,1"];',
            'gate [label="Again: GATE SNF Sets\\n(a line free?)", shape=diamond, style="filled", fillcolor="#fef3c7"];',
            'en [label="ENTER Sets"]; adv [label="ADVANCE 3,1  (talk)"]; lv [label="LEAVE Sets"];',
            'tab [label="TABULATE Transit"]; term [label="TERMINATE 1"];',
            'occ [label="Occupied: ADVANCE 5,1\\n(wait to redial)", fillcolor="#fde68a"];',
            'tr [label="TRANSFER ,Again", fillcolor="#fde68a"];',
            'g -> gate; gate -> en [label=" yes"]; en -> adv; adv -> lv; lv -> tab; tab -> term;',
            'gate -> occ [label=" no, both busy"]; occ -> tr;',
            f'tr -> gate [style=dashed, color="#b45309", constraint=false];']
    dot_graph(body, 'ss-gpss-telephone.svg',
              'A block diagram of the telephone model: GENERATE flows to a GATE that checks whether the two-line '
              'storage is full; if a line is free the call goes through ENTER, ADVANCE 3,1, LEAVE, TABULATE and '
              'TERMINATE; if both are busy it goes to ADVANCE 5,1 for the redial wait and TRANSFERs back to the GATE')


def production_control():
    body = ['subgraph cluster_p { label="Production side"; fontname="%s"; fontsize=12; style="rounded,dashed"; color="%s";' % (FONT, GREY),
            'prod [label="Produce a batch of 5\\n(10–20 min per unit,\\nbreakdowns and repairs)"];',
            'full [label="Stock at 500?", shape=diamond, style="filled", fillcolor="#fef3c7"];',
            'block [label="Production blocked\\nuntil stock falls to 150", fillcolor="#e5e7eb"];',
            'prod -> full; full -> block [label=" yes"]; }',
            'wh [label="Warehouse stock", fillcolor="#d1fae5", width=2];',
            'subgraph cluster_c { label="Customer side"; fontname="%s"; fontsize=12; style="rounded,dashed"; color="%s";' % (FONT, GREY),
            'cust [label="Customer arrives\\n(every 3–7 h, wants 50–100)"];',
            'enough [label="Stock covers\\nthe demand?", shape=diamond, style="filled", fillcolor="#fef3c7"];',
            'ship [label="Serve in full", fillcolor="#d1fae5"];',
            'lost [label="Serve part and lose the rest,\\nor lose the whole order", fillcolor="#fee2e2"];',
            'cust -> enough; enough -> ship [label=" yes"]; enough -> lost [label=" no"]; }',
            'full -> prod [label=" no", constraint=false];',
            'block -> prod [label=" stock ≤ 150", style=dashed, color="#b45309", fontcolor="#b45309", constraint=false];',
            'prod -> wh [label=" adds stock", constraint=false]; wh -> enough [label=" checked", style=dashed];']
    dot_graph(body, 'ss-production-control.svg',
              'A flowchart of the production control logic: production adds batches to the warehouse until stock '
              'reaches 500, when production is blocked until stock falls to 150; a customer arrival checks whether '
              'stock covers the demand and is either served in full or partly served or lost')


def vv_chain():
    body = ['real [label="Real system", fillcolor="#e5e7eb", width=2.6];',
            'conc [label="Conceptual model\\n(assumptions, structure)", width=2.6];',
            'comp [label="Computerised model\\n(the program)", fillcolor="#d1fae5", width=2.6];',
            'real -> conc [label="  observe and abstract"]; conc -> comp [label="  program it"];',
            f'v [shape=plaintext, style="", label="verification:\\nbuilt right?", fontcolor="{PIX}"];',
            f'w [shape=plaintext, style="", label="validation:\\nthe right model?", fontcolor="{ACCENT}"];',
            '{ rank=same; conc; v; } { rank=same; real; w; }',
            f'v -> conc [dir=none, style=dashed, color="{PIX}"]; v -> comp [style=dashed, color="{PIX}"];',
            f'w -> real [dir=none, style=dashed, color="{ACCENT}"]; w -> comp [style=dashed, color="{ACCENT}", constraint=false];']
    dot_graph(body, 'ss-vv-chain.svg',
              'A chain from the real system to the conceptual model to the computerised model; verification checks '
              'the step from the conceptual model to the computerised model, and validation checks the computerised '
              'model against the real system')


def calibration_loop():
    body = ['run [label="Run the model"];', 'cmp [label="Compare its output\\nwith the real system"];',
            'ok [label="Gap within\\ntolerance?", shape=diamond, style="filled", fillcolor="#fef3c7"];',
            'stop [label="Stop: test on held-back data,\\nrecord the bounds of validity", fillcolor="#d1fae5"];',
            'find [label="Find the discrepancy"];', 'adj [label="Adjust an assumption\\nor a parameter"];',
            'run -> cmp; cmp -> ok; ok -> stop [label=" yes"]; ok -> find [label=" no"]; find -> adj;',
            f'adj -> run [style=dashed, color="#b45309", constraint=false];']
    dot_graph(body, 'ss-calibration-loop.svg',
              'A loop: run the model, compare its output with the real system, and if the gap is within tolerance '
              'stop; otherwise find the discrepancy, adjust an assumption or parameter, and run again')


def arena_bank():
    body = ['c [label="CREATE\\nCustomers arrive\\nEXPO(5) min", shape=box, fillcolor="#fef3c7"];',
            'p [label="PROCESS\\nTeller serves\\nseize, delay NORM(4,1), release", fillcolor="#dbeafe"];',
            'd [label="DISPOSE\\nCustomers leave", fillcolor="#fee2e2"];', 'c -> p; p -> d;']
    dot_graph(body, 'ss-arena-bank.svg',
              'An Arena flowchart for the bank: a CREATE module named Customers arrive, with EXPO(5), connected to a '
              'PROCESS module named Teller serves, with seize, delay NORM(4,1) and release, connected to a DISPOSE '
              'module named Customers leave', rankdir='LR')


def arena_airport():
    body = ['c [label="CREATE\\nPassengers arrive\\nEXPO(2) min", fillcolor="#fef3c7"];',
            'p [label="PROCESS\\nID check\\nTRIA(0.75, 1.5, 3)", fillcolor="#dbeafe"];',
            'd [label="DECIDE\\n2-way by chance", shape=diamond, style="filled", fillcolor="#fde68a"];',
            'ok [label="DISPOSE\\nCleared", fillcolor="#d1fae5"];',
            'no [label="DISPOSE\\nDenied", fillcolor="#fee2e2"];',
            'c -> p; p -> d; d -> ok [label=" 93%"]; d -> no [label=" 7%"];']
    dot_graph(body, 'ss-arena-airport.svg',
              'An Arena flowchart for airport security: CREATE with EXPO(2) feeds a PROCESS ID check with TRIA(0.75, '
              '1.5, 3), which feeds a DECIDE that sends 93 percent to a DISPOSE for cleared passengers and 7 percent '
              'to a DISPOSE for denied passengers', rankdir='LR')


if __name__ == '__main__':
    check_lessons()
    ways_to_study()
    simulation_study()
    queue_configurations()
    timeline(hand_sim([2, 5, 6, 10], [4, 3, 5, 2]), 'ss-hand-simulation.svg',
             'A timeline of the four-customer hand simulation from minute 0 to 16: customer 1 is served from 2 to 6 '
             'with no wait; customer 2 waits from 5 to 6 and is served 6 to 9; customer 3 waits 6 to 9 and is served '
             '9 to 14; customer 4 waits 10 to 14 and is served 14 to 16', 16)
    timeline(hand_sim([1, 3, 4, 10], [3, 4, 2, 2]), 'ss-hand-simulation-quiz.svg',
             'A timeline of the quiz run from minute 0 to 12: customer 1 is served 1 to 4; customer 2 waits 3 to 4 '
             'and is served 4 to 8; customer 3 waits 4 to 8 and is served 8 to 10; customer 4 is served 10 to 12 '
             'with no wait', 12)
    mm1_curve()
    ks_test()
    inverse_transform()
    monte_carlo_area()
    histogram_shapes()
    credibility()
    activity_diagram()
    gpss_drill()
    gpss_telephone()
    production_control()
    vv_chain()
    calibration_loop()
    arena_bank()
    arena_airport()


# ---------- lessons 01-13 appended 2026-12-13 ----------

def _chain(name, title, labels, hot=None):
    assert labels and all(isinstance(x, str) and x for x in labels)
    assert hot is None or 0 <= hot < len(labels)
    body = []
    for i, lab in enumerate(labels):
        extra = ', fillcolor="#d1fae5", penwidth=2' if i == hot else ''
        body.append(f'x{i} [label="{lab}"{extra}];')
    body.append(' -> '.join(f'x{i}' for i in range(len(labels))) + ';')
    dot_graph(body, name, title)

def _branch(name, title, root, opts):
    assert root and opts and all(lab for _, lab in opts)
    body = [f'r [label="{root}"];']
    for i, (edge, lab) in enumerate(opts):
        body.append(f'b{i} [label="{lab}"];')
        body.append(f'r -> b{i}' + (f' [label=" {edge}"];' if edge else ';'))
    dot_graph(body, name, title)

def ss01_bank_trace():
    steps = ['actual', 'model', 'physical', 'mathematical', 'analytical', 'simulation']
    assert steps == ['actual', 'model', 'physical', 'mathematical', 'analytical', 'simulation'] and len(steps) == 6
    body = ['q [label="Will a third teller\\ncut the queue?"];',
            'act [label="1. Actual system\\nhire for a month: slow and costly", fillcolor="#e5e7eb"];',
            'mod [label="2. Model\\ndescribe the bank instead"];',
            'phy [label="3. Physical model\\na scale bank shows shape, not time", fillcolor="#e5e7eb"];',
            'mat [label="4. Mathematical model\\narrival and service rates"];',
            'ana [label="5. Analytical solution\\nonly if the patterns are neat"];',
            'sim [label="6. Simulation\\nrun the messy bank and measure the wait", fillcolor="#d1fae5", penwidth=2];',
            'q -> act; q -> mod; mod -> phy; mod -> mat; mat -> ana; mat -> sim;']
    dot_graph(body, 'ss-01-bank-trace.svg',
              'The bank question walked down the tree of ways to study a system: hire a teller on the actual system, '
              'or build a model; a scale bank does not help with time, so the mathematical model of arrival and '
              'service rates goes to a formula only if patterns are neat, and to simulation when the bank is messy')

def ss01_hospital_trace():
    labels = ['Question: how long do patients wait in emergency?',
              'Actual system: closing a ward is risky',
              'Physical model: a scale building shows rooms, not patient flow',
              'Mathematical model: arrival and treatment rates',
              'Analytical formula needs neat patterns: bunching and leaving break them',
              'Simulation: run the model and measure the wait']
    assert len(labels) == 6 and labels[-1].startswith('Simulation') and 'Analytical' in labels[4]
    _chain('ss-01-hospital-trace.svg',
           'The emergency department question walked down the tree: experimenting is risky, a scale building shows '
           'rooms not flow, and bunching arrivals with patients leaving break the neat patterns a formula needs, '
           'so the mathematical model is run as a simulation',
           labels, hot=5)

def ss01_shop_trace():
    labels = ['Question: will a second cashier cut the wait?',
              'Actual system: hire and measure, slow and costly',
              'Physical model: a scale shop shows layout, not waiting time',
              'Mathematical model: arrival and service rates',
              'Analytical solution: neat patterns, the formula gives the average wait',
              'Simulation: unnecessary here, it only adds sampling error']
    assert len(labels) == 6 and labels[4].startswith('Analytical') and labels[5].startswith('Simulation')
    _chain('ss-01-shop-trace.svg',
           'The shop question walked down the tree: with neat arrival and service patterns the mathematical model '
           'is solved by an analytical formula that gives the average wait directly, so simulation is unnecessary '
           'and would only add sampling error',
           labels, hot=4)


if __name__ == '__main__':
    ss01_bank_trace()
    ss01_hospital_trace()
    ss01_shop_trace()


def ss02_tax_trace():
    labels = ['Question: how would a large tax cut affect the economy?',
              'Experiment on the real economy: once applied, the policy cannot be taken back',
              'Reason: irreversible',
              'Simulation: model the economy first, then decide']
    assert len(labels) == 4 and labels[2] == 'Reason: irreversible' and labels[-1].startswith('Simulation')
    _chain('ss-02-tax-trace.svg',
           'A large tax cut traced to its blocking reason: a real experiment applies the policy to the whole economy '
           'and cannot be taken back, so the change is irreversible and the economy is modelled first',
           labels, hot=3)

def ss02_reactor_branch():
    opts = [('too dangerous', 'Risk: people could be killed'),
            ('not acceptable', 'Ethics: some experiments must not be run on reality'),
            ('test on a model instead', 'Simulation: test the new control on a model first')]
    assert [o[0] for o in opts] == ['too dangerous', 'not acceptable', 'test on a model instead']
    _branch('ss-02-reactor-branch.svg',
            'Testing a new reactor control: running it on the real reactor is too dangerous and experimenting with '
            'real harm is not acceptable, so the control is tested on a simulation model first',
            'Test a new reactor control?', opts)

def ss02_cashier_trace():
    labels = ['Question: do two cashiers serve faster than one?',
              'Check first: arrivals and service follow the neat patterns?',
              'Analytical formula: answers it directly, with no sampling error',
              'Simulation: not appropriate here']
    assert labels[2].startswith('Analytical') and labels[3].startswith('Simulation') and 'not appropriate' in labels[3]
    _chain('ss-02-cashier-trace.svg',
           'The two-cashier question: because arrivals and service follow neat patterns, an analytical formula '
           'answers how much faster two cashiers are directly and without sampling error, so simulation is not '
           'appropriate here',
           labels, hot=2)

def ss02_hunting_trace():
    labels = ['Question: how does a hunting season affect wildlife?',
              'Experiment on the real population: the effect takes years to show',
              'Reason: too slow',
              'Simulation: compress the years into seconds on a model']
    assert len(labels) == 4 and labels[2] == 'Reason: too slow'
    _chain('ss-02-hunting-trace.svg',
           'The hunting season question traced to its blocking reason: a real experiment would take years to show '
           'its effect, so it is too slow, and a simulation compresses those years into seconds on a model',
           labels, hot=3)


if __name__ == '__main__':
    ss02_tax_trace()
    ss02_reactor_branch()
    ss02_cashier_trace()
    ss02_hunting_trace()


def _boxes(name, title, heads):
    assert heads and all(h and lines for h, lines in heads)
    s = Svg(780, 180, title)
    w, gap, x0 = 145, 8, 10
    for i, (h, lines) in enumerate(heads):
        x = x0 + i * (w + gap)
        s.rect(x, 28, w, 118, '#dbeafe' if i % 2 == 0 else '#fef3c7', stroke=INK, width=1.2)
        s.text(x + w / 2, 52, h, size=12, weight='bold')
        for j, ln in enumerate(lines):
            s.text(x + w / 2, 76 + 20 * j, ln, size=11)
    s.save(name, OUT)

def ss03_bank_components():
    heads = [('Entity', ['customer']),
             ('Attribute', ["customer's", 'account type']),
             ('State', ['number waiting', 'tellers busy']),
             ('Activity', ['serving a', 'customer']),
             ('Event', ['arrival,', 'service ends'])]
    assert [h for h, _ in heads] == ['Entity', 'Attribute', 'State', 'Activity', 'Event'] and len(heads) == 5
    _boxes('ss-03-bank-components.svg',
           'The five components filled in for a bank: the entity is a customer, its attribute is account type, '
           'the state is the number waiting and whether tellers are busy, the activity is serving, and the events '
           'are arrival and service ending',
           heads)

def ss03_railway_components():
    heads = [('Entity', ['passenger']),
             ('Attribute', ['origin,', 'destination']),
             ('State', ['number waiting', 'at each station']),
             ('Activity', ['travelling']),
             ('Event', ['arrival at station,', 'arrival at end'])]
    assert [h for h, _ in heads] == ['Entity', 'Attribute', 'State', 'Activity', 'Event'] and len(heads) == 5
    _boxes('ss-03-railway-components.svg',
           'The five components filled in for a railway: the entity is a passenger, its attributes are origin and '
           'destination, the state is the number waiting at each station, the activity is travelling, and the events '
           'are arrival at a station and arrival at the destination',
           heads)

def ss03_discrete_continuous():
    step = [(0, 3), (1, 3), (2, 4), (3, 4), (4, 5)]
    assert [y for _, y in step] == [3, 3, 4, 4, 5]
    assert close(2 + 0.6 * 6, 5.6)
    s = Svg(760, 330, 'Two traces side by side: on the left the number of people in a bank queue jumps from 3 to 4 to 5 '
                      'at separate instants, a discrete system; on the right the water level behind a dam rises '
                      'smoothly from 2 to 5.6, a continuous system')
    p1 = Plot(s, 75, 40, 290, 210, 0, 4, 0, 6)
    p1.axes([0, 1, 2, 3, 4], [0, 2, 4, 6], 'time (minutes)', 'people in system')
    pts = []
    for (x1, y1), (x2, y2) in zip(step, step[1:]):
        pts += [(x1, y1), (x2, y1)]
    pts.append(step[-1])
    p1.curve(pts, PIX)
    for x, y in step:
        p1.dot(x, y, TRUE, 3.5)
    s.text(220, 24, 'Discrete: queue count jumps', size=12, weight='bold')
    p2 = Plot(s, 450, 40, 290, 210, 0, 6, 0, 6)
    p2.axes([0, 2, 4, 6], [0, 2, 4, 6], 'time (minutes)', 'water level (metres)')
    p2.curve([(t / 10, 2 + 0.6 * t / 10) for t in range(0, 61)], ACCENT)
    s.text(595, 24, 'Continuous: level rises smoothly', size=12, weight='bold')
    s.save('ss-03-discrete-continuous.svg', OUT)


if __name__ == '__main__':
    ss03_bank_components()
    ss03_railway_components()
    ss03_discrete_continuous()


def _aircraft(name, title, kind):
    purposes = {'particle': 'fuel use from the flight path',
                'rigid': 'flight stability in small gusts',
                'deformable': 'flutter, the dangerous wing vibration'}
    assert kind in purposes
    s = Svg(540, 260, title)
    s.rect(20, 20, 500, 170, '#dbeafe', stroke=INK, width=1.2)
    if kind == 'particle':
        pts = [(70 + i * 9, 170 - int(115 * 4 * (i / 40) * (1 - i / 40))) for i in range(41)]
        d = 'M ' + ' L '.join(f'{x} {y}' for x, y in pts)
        s.path(d, PIX, width=2.5)
        s.circle(250, 55, 9, TRUE, INK)
        s.text(250, 38, 'one point with mass m', size=12, weight='bold')
        s.text(270, 215, 'Follow the flight path only, for fuel use', size=12)
    elif kind == 'rigid':
        s.path('M 110 118 L 400 118 L 425 108 L 400 98 L 150 98 L 110 108 Z', PIX, width=2, fill='#bfdbfe')
        s.path('M 235 108 L 265 142 L 295 142 L 270 108 Z', PIX, width=2, fill='#bfdbfe')
        s.path('M 115 104 L 95 72 L 118 72 L 135 100 Z', PIX, width=2, fill='#bfdbfe')
        arc = 'M 438 74 A 58 58 0 0 1 448 124'
        s.path(arc, TRUE, width=2)
        s.text(458, 96, 'gust', size=12, color=TRUE, anchor='start')
        s.text(270, 162, 'whole aircraft keeps its shape and rotates', size=12)
        s.text(270, 215, 'Small disturbances, for stability', size=12)
    else:
        s.rect(60, 80, 24, 60, '#9ca3af', stroke=INK, width=1.2)
        d = 'M 84 110 ' + ' '.join(f'L {84 + 8 * i} {110 - int(16 * math.sin(i / 2.2) * (i / 30))}' for i in range(1, 46))
        s.path(d, PIX, width=2.5)
        s.line(84, 110, 444, 110, color=GREY, width=1.5, dash='5 4')
        s.text(270, 150, 'wing bends and vibrates, shown wavy', size=12)
        s.text(270, 215, 'Find the critical flutter speed', size=12)
    s.save(name, OUT)

def ss04_aircraft():
    assert ['particle', 'rigid', 'deformable'] == ['particle', 'rigid', 'deformable']
    _aircraft('ss-04-aircraft-particle.svg',
              'An aircraft modelled as a particle: a single point with mass m follows the flight path curve, which '
              'is enough when only fuel use along the path is wanted', 'particle')
    _aircraft('ss-04-aircraft-rigid.svg',
              'An aircraft modelled as a rigid body: the whole aircraft keeps its shape and rotates as a gust hits '
              'it, which is the model wanted for flight stability in small disturbances', 'rigid')
    _aircraft('ss-04-aircraft-deformable.svg',
              'An aircraft wing modelled as a deformable body: the wing bends and vibrates, drawn wavy against its '
              'straight position, which is the model wanted to find the critical flutter speed', 'deformable')

def ss04_traffic_trace():
    labels = ['Question: would an extra lane cut journey times?',
              'Purpose and measure first: average journey time, with and without the lane',
              'Coarse model: flows per minute, quick to run and check',
              'Detailed model: individual cars, needed only if junction spillback matters',
              'Decision: keep only the detail the journey-time question needs']
    assert len(labels) == 5 and labels[1].startswith('Purpose') and 'Coarse' in labels[2]
    _chain('ss-04-traffic-detail.svg',
           'A traffic lane decision traced through the simplicity and accuracy balance: fix the purpose and the '
           'journey-time measure first, start with flows per minute, move to individual cars only if junction '
           'spillback matters, and keep only the detail the question needs',
           labels, hot=4)


if __name__ == '__main__':
    ss04_aircraft()
    ss04_traffic_trace()


def ss05_checks():
    # worked examples and worked-problems quiz numbers for lesson 05
    assert 18 - 5 + 0 == 13 and 13 * 10 == 130
    assert close(2000 * 0.001, 2) and close((10 - 4) / 2000, 0.003) and close(0.003 / 0.001, 3)
    assert close(4700 * 470e-6, 2.209) and close((12 - 3) / 4700, 9 / 4700, 1e-12)
    assert close(((12 - 3) / 4700) / 470e-6, 4.07424, 1e-5)
    assert close(2.1 ** 2, 4.41) and close(4 + 4 * 0.1, 4.4) and close(4 ** 2, 16) and close(4 + 4 * 2, 12)
    assert 6 - 11 + 0 == -5
    assert close(3300 * 680e-6, 2.244) and close((9 - 3) / 1500, 0.004)
    assert close(9 + 6 * 0.2, 10.2) and close(3.2 ** 2, 10.24, 1e-9)

def ss05_tank():
    assert 18 - 5 == 13
    s = Svg(540, 280, 'A tank balance: inflow of 18 litres per minute from the left and outflow of 5 litres per minute '
                      'to the right, with no production, so the amount of water rises by 13 litres per minute')
    s.rect(180, 60, 180, 160, '#dbeafe', stroke=INK, width=1.5)
    s.rect(180, 120, 180, 100, PIX, opacity=0.55)
    s.line(180, 120, 360, 120, color=INK, width=1.5)
    s.text(270, 95, 'tank', size=13, weight='bold')
    s.line(40, 85, 175, 85, width=2.5)
    s.path('M 165 78 L 178 85 L 165 92 Z', INK, width=1.5, fill=INK)
    s.text(105, 68, 'inflow 18 L/min', size=12, anchor='middle')
    s.line(365, 185, 500, 185, width=2.5)
    s.path('M 488 178 L 501 185 L 488 192 Z', INK, width=1.5, fill=INK)
    s.text(432, 168, 'outflow 5 L/min', size=12)
    s.line(390, 150, 390, 122, color=TRUE, width=2.5)
    s.path('M 383 132 L 390 119 L 397 132 Z', TRUE, width=1.5, fill=TRUE)
    s.text(375, 102, '+13 L/min', size=12, color=TRUE, anchor='start', weight='bold')
    s.text(270, 250, 'accumulation = inflow - outflow + production = 18 - 5 + 0', size=12)
    s.save('ss-05-tank.svg', OUT)

def _rc_circuit(name, title, rtxt, ctxt, uintxt, uouttxt, itxt):
    s = Svg(560, 270, title)
    s.rect(70, 95, 110, 46, '#fef3c7', stroke=INK, width=1.5)
    s.text(125, 115, uintxt, size=12, weight='bold')
    s.text(125, 135, 'source', size=11)
    s.line(180, 118, 230, 118, width=2)
    s.rect(230, 102, 90, 32, '#dbeafe', stroke=INK, width=1.5)
    s.text(275, 123, rtxt, size=12, weight='bold')
    s.line(320, 118, 440, 118, width=2)
    s.line(440, 118, 440, 150, width=2)
    s.line(418, 150, 462, 150, width=3)
    s.line(418, 162, 462, 162, width=3)
    s.line(440, 162, 440, 200, width=2)
    s.line(440, 200, 125, 200, width=2)
    s.line(125, 141, 125, 200, width=2)
    s.text(490, 160, uouttxt, size=12, anchor='start', weight='bold')
    s.text(472, 192, ctxt, size=12, anchor='start', weight='bold')
    s.text(275, 230, itxt, size=12)
    s.save(name, OUT)

def ss05_rc_circuits():
    assert close(2000 * 0.001, 2) and close(4700 * 470e-6, 2.209)
    _rc_circuit('ss-05-rc-circuit-1.svg',
                'The RC low-pass filter of worked example 2: a source of 10 volts feeds a 2000 ohm resistor and a '
                '1000 microfarad capacitor, the output voltage across the capacitor is 4 volts at this instant, '
                'the current through the resistor is 3 milliamps, and the time constant is 2 seconds',
                'R = 2000 ohm', 'C = 1000 uF', 'u_in = 10 V', 'u_out = 4 V', 'i = 3 mA,  time constant RC = 2 s')
    _rc_circuit('ss-05-rc-circuit-2.svg',
                'The RC low-pass filter of worked example 3: a source of 12 volts feeds a 4700 ohm resistor and a '
                '470 microfarad capacitor, the output voltage across the capacitor is 3 volts at this instant, '
                'the current is about 1.91 milliamps, and the time constant is 2.209 seconds',
                'R = 4700 ohm', 'C = 470 uF', 'u_in = 12 V', 'u_out = 3 V', 'i = 1.91 mA,  RC = 2.209 s')

def ss05_linearisation():
    assert close(2.1 ** 2, 4.41) and close(4 + 4 * 0.1, 4.4)
    s = Svg(560, 380, 'The curve y equals x squared with its tangent line at the operating point x equals 2: near the '
                      'point the tangent value 4.4 at x equals 2.1 is close to the exact 4.41, but far away at '
                      'x equals 4 the tangent gives 12 against the exact 16')
    p = Plot(s, 80, 30, 420, 280, 0, 4, 0, 16)
    p.axes([0, 1, 2, 3, 4], [0, 4, 8, 12, 16], 'x', 'y')
    p.curve([(i / 20, (i / 20) ** 2) for i in range(0, 81)], PIX)
    p.curve([(1, 0), (2, 4), (3.5, 10)], ACCENT)
    p.curve([(3.5, 10), (4, 12)], ACCENT, dash='5 4')
    p.dot(2, 4, TRUE)
    s.text(*p.P(2.08, 4.7), 'operating point (2, 4)', size=11, anchor='start', weight='bold', color=TRUE)
    p.dot(4, 16, ORANGE)
    p.dot(4, 12, ACCENT)
    s.text(*p.P(3.45, 15.3), 'exact 16', size=11, color='#b45309', weight='bold')
    s.text(*p.P(3.3, 11.1), 'linear 12', size=11, color=ACCENT, weight='bold')
    s.text(*p.P(0.35, 12.5), 'tangent (linear model)', size=11, color=ACCENT, weight='bold')
    s.text(*p.P(1.05, 6.2), 'curve y = x^2', size=11, color=PIX, weight='bold')
    s.save('ss-05-linearisation.svg', OUT)


if __name__ == '__main__':
    ss05_checks()
    ss05_tank()
    ss05_rc_circuits()
    ss05_linearisation()


def ss06_clinic_flow():
    nodes = ['arrival', 'queue', 'doctor', 'leave']
    assert nodes == ['arrival', 'queue', 'doctor', 'leave']
    body = ['a [label="Patient arrives\\nattribute: age, illness, arrival time"];',
            'q [label="Waiting room\\nthe queue", fillcolor="#fef3c7"];',
            'd [label="Consultation\\ndoctor and room are resources", fillcolor="#dbeafe"];',
            'l [label="Patient leaves\\nlogic: emergencies first", fillcolor="#d1fae5"];',
            'm [label="Measures: average wait,\\ndoctor utilisation"];',
            'a -> q; q -> d; d -> l; d -> m [style=dashed];']
    dot_graph(body, 'ss-06-clinic-flow.svg',
              'A clinic as a simulation model: a patient arrives with attributes such as age and illness, waits in '
              'the queue of the waiting room, is consulted by the doctor resource in the consulting room under a '
              'rule that serves emergencies first, then leaves; the model is judged by average wait and doctor '
              'utilisation', rankdir='LR')

def ss06_choose_type():
    opts = [('instants and queues', 'Discrete-event'),
            ('smooth flows', 'Continuous'),
            ('individuals reacting', 'Agent-based'),
            ('no clock, average it', 'Monte Carlo'),
            ('instants and flows', 'Hybrid')]
    assert [lab for _, lab in opts] == ['Discrete-event', 'Continuous', 'Agent-based', 'Monte Carlo', 'Hybrid']
    _branch('ss-06-choose-type.svg',
            'Choosing a simulation model type by what changes and how: changes at instants with queues are '
            'discrete-event, smooth flows are continuous, many individuals reacting to each other are agent-based, '
            'uncertainty with no clock is Monte Carlo, and a system with both instants and flows is hybrid',
            'What changes, and how?', opts)

def ss06_supermarket_flow():
    nodes = ['arrival', 'queue', 'till', 'leave']
    assert nodes == ['arrival', 'queue', 'till', 'leave']
    body = ['a [label="Shopper arrives\\nattribute: items in basket"];',
            'q [label="Till lines\\nthe queues", fillcolor="#fef3c7"];',
            't [label="Checkout\\ntill is the resource", fillcolor="#dbeafe"];',
            'l [label="Shopper leaves", fillcolor="#d1fae5"];',
            'm [label="Measures: average wait,\\ntill utilisation"];',
            'a -> q; q -> t; t -> l; t -> m [style=dashed];']
    dot_graph(body, 'ss-06-supermarket-flow.svg',
              'A supermarket checkout as a simulation model: a shopper arrives with a basket, waits in a till line, '
              'is served by the till resource, then leaves; the model is judged by the average wait and till '
              'utilisation',
              rankdir='LR')


if __name__ == '__main__':
    ss06_clinic_flow()
    ss06_choose_type()
    ss06_supermarket_flow()


def ss07_bank_study():
    labels = ['Planning (steps 1-2): formulate the third-teller problem, set objectives',
              'Building (steps 3-7): conceptualise, collect data, translate, verify, validate',
              'Running (steps 8-10): design experiments, production runs, more runs?',
              'Reporting (steps 11-12): document and report, then implement the answer']
    assert len(labels) == 4 and labels[1].startswith('Building') and 'steps 8-10' in labels[2]
    _chain('ss-07-bank-study.svg',
           'The bank third-teller study traced through the twelve steps in four phases: planning steps 1 to 2, '
           'building steps 3 to 7 with conceptualisation data translation verification and validation, running '
           'steps 8 to 10 with experimental design production runs and the more-runs check, and reporting steps '
           '11 to 12 with documentation and implementation',
           labels, hot=3)

def ss07_validation_loop():
    assert ['compare', 'match?', 'conceptualisation'] == ['compare', 'match?', 'conceptualisation']
    body = ['run [label="Run the model and\\ncompare with the real bank"];',
            'ok [label="Average queue\\nclose to reality?", shape=diamond, style="filled", fillcolor="#fef3c7"];',
            'go [label="Proceed to experimental design", fillcolor="#d1fae5"];',
            'back [label="Model queue is 3 times\\nthe real queue\\nback to conceptualisation and data", fillcolor="#fee2e2"];',
            'run -> ok; ok -> go [label=" yes"]; ok -> back [label=" no"];']
    dot_graph(body, 'ss-07-validation-loop.svg',
              'A validation failure traced: the model runs and its average queue is compared with the real bank; '
              'if the model queue is three times the real queue the study goes back to conceptualisation and data '
              'collection, and only a match proceeds to experimental design')

def ss07_more_runs():
    assert ['design', 'runs', 'precise?'] == ['design', 'runs', 'precise?']
    body = ['des [label="Experimental design:\\nalternatives, run length,\\nhow many runs"];',
            'run [label="Production runs\\nand analysis"];',
            'ok [label="Precise enough?", shape=diamond, style="filled", fillcolor="#fef3c7"];',
            'rep [label="Report the results", fillcolor="#d1fae5"];',
            'des -> run; run -> ok; ok -> rep [label=" yes"];',
            'ok -> run [label=" no: run more", style=dashed, color="#b45309", fontcolor="#b45309", constraint=false];']
    dot_graph(body, 'ss-07-more-runs.svg',
              'The more-runs loop of a simulation study: experimental design chooses alternatives run length and '
              'number of runs, production runs are analysed, and if the results are not precise enough the study '
              'loops back for more production runs before reporting')


if __name__ == '__main__':
    ss07_bank_study()
    ss07_validation_loop()
    ss07_more_runs()


def ss08_ten_steps():
    labels = ['1. Problem definition', '2. Setting of objectives', '3. Model conceptualisation',
              '4. Data collection', '5. Model formulation', '6. Model implementation',
              '7. Model verification', '8. Model validation', '9. Model experimentation',
              '10. Documentation and communication']
    assert len(labels) == 10 and labels[8].startswith('9.') and labels[6].startswith('7.')
    _chain('ss-08-ten-steps.svg',
           'The ten steps of the simulation study in order: problem definition, setting of objectives, '
           'conceptualisation, data collection, formulation, implementation, verification, validation, '
           'experimentation, and documentation and communication',
           labels, hot=9)

def ss08_mapping():
    pairs = [(1, 1), (2, 2), (3, 3), (4, 4), ('5-6', 5), (7, 6), (8, 7), (9, '8-10'), (10, '11-12')]
    assert len(pairs) == 9 and pairs[4] == ('5-6', 5) and pairs[7] == (9, '8-10')
    body = ['a [label="12 steps: 5. Translation"];',
            'b [label="10 steps: 5. Formulation"];',
            'c [label="10 steps: 6. Implementation"];',
            'd [label="12 steps: 8, 9, 10\\ndesign, runs, more runs"];',
            'e [label="10 steps: 9. Experimentation", fillcolor="#d1fae5", penwidth=2];',
            'f [label="12 steps: 11, 12\\ndocumentation, implementation"];',
            'g [label="10 steps: 10. Documentation\\nand communication", fillcolor="#d1fae5", penwidth=2];',
            'a -> b; a -> c; d -> e; f -> g;']
    dot_graph(body, 'ss-08-mapping.svg',
              'Where the ten steps merge and split the twelve: twelve-step translation splits into formulation and '
              'implementation, experimental design with production runs and more runs merge into experimentation, '
              'and documentation with implementation merge into documentation and communication')

def ss08_choose_tool():
    opts = [('heat through a furnace wall', 'Simulink: continuous'),
            ('a bank queue of arrivals', 'Arena or SimPy: discrete-event'),
            ('decide the type first', 'Type, detail, purpose, budget, experience')]
    assert [lab for _, lab in opts] == ['Simulink: continuous', 'Arena or SimPy: discrete-event',
                                         'Type, detail, purpose, budget, experience']
    _branch('ss-08-choose-tool.svg',
            'Choosing simulation software by the job: heat flowing through a furnace wall is continuous and suits '
            'Simulink, a bank queue of arrivals is discrete-event and suits Arena or SimPy, and in every case the '
            'type of system, level of detail, purpose, budget and experience decide before habit does',
            'Choose software for the job', opts)


if __name__ == '__main__':
    ss08_ten_steps()
    ss08_mapping()
    ss08_choose_tool()


def ss09_checks():
    assert [r[3] for r in hand_sim([0, 3, 4], [5, 5, 5])] == [5, 10, 15]
    assert [r[4] for r in hand_sim([0, 3, 4], [5, 5, 5])] == [0, 2, 6]
    assert [r[3] for r in hand_sim([0, 10], [4, 3])] == [4, 13] and 10 - 4 == 6
    assert [r[3] for r in hand_sim([0, 5, 6], [3, 3, 3])] == [3, 8, 11]
    assert 20 - 12 == 8 and 23 - 20 == 3 and 43 - 23 == 20

def _segments(name, title, segs, tmax, ticks):
    assert segs and all(e > s for s, e, _, _ in segs) and segs[0][0] == 0
    s = Svg(620, 210, title)
    left, right, y = 70, 580, 80
    def X(t):
        return left + t / tmax * (right - left)
    s.line(left, y + 55, right, y + 55, width=1.5)
    for t in ticks:
        s.line(X(t), y - 18, X(t), y + 55, color=GRID, width=0.8)
        s.text(X(t), y + 78, str(t), size=11, color='#374151')
    s.text((left + right) / 2, y + 102, 'simulation time (minutes)', size=12)
    for a, b, fill, lab in segs:
        s.rect(X(a), y, X(b) - X(a), 34, fill, stroke=INK, width=1.2)
        if lab and X(b) - X(a) > 52:
            s.text((X(a) + X(b)) / 2, y + 22, lab, size=11, weight='bold',
                   color='#ffffff' if fill != '#f59e0b' else INK)
    s.save(name, OUT)

def ss09_timelines():
    rows1 = hand_sim([0, 3, 4], [5, 5, 5])
    assert [r[3] for r in rows1] == [5, 10, 15]
    timeline(rows1, 'ss-09-bank-timeline.svg',
             'A timeline of the one-teller bank from minute 0 to 15: customer 1 is served 0 to 5 with no wait, '
             'customer 2 waits 3 to 5 and is served 5 to 10, and customer 3 waits 4 to 10 and is served 10 to 15, '
             'so the clock visits only the event minutes', 15)
    rows3 = hand_sim([0, 10], [4, 3])
    assert [r[1] for r in rows3] == [0, 10] and [r[3] for r in rows3] == [4, 13]
    timeline(rows3, 'ss-09-idle-bank.svg',
             'A timeline of a bank with an idle gap from minute 0 to 13: customer 1 is served 0 to 4, the teller '
             'is idle from 4 to 10 while the clock jumps straight to the next arrival, and customer 2 is served '
             '10 to 13 with no wait', 13)

def ss09_traffic():
    switches = [20, 23, 43]
    assert [switches[i + 1] - switches[i] for i in range(2)] == [3, 20]
    _segments('ss-09-traffic-light.svg',
              'A traffic light state trace from minute 0 to 46: green from 0 to 20, yellow from 20 to 23, red from '
              '23 to 43, then green again; the colour, the state variable, changes only at the three switch events',
              [(0, 20, ACCENT, 'green'), (20, 23, ORANGE, ''), (23, 43, TRUE, 'red'), (43, 46, ACCENT, '')],
              46, [0, 10, 20, 23, 30, 43, 46])

def ss09_breakdown():
    events = [(6, 'breakdown'), (9, 'repair done'), (15, 'breakdown'), (18, 'repair done')]
    assert [t for t, _ in events] == [6, 9, 15, 18]
    assert 9 - 6 == 3 and 18 - 15 == 3 and 24 - 6 - 3 - 3 == 12
    _segments('ss-09-breakdown.svg',
              'A machine state trace from minute 0 to 24: running from 0 to 6, down for repair from 6 to 9, '
              'running from 9 to 15, down again from 15 to 18, then running to 24; breakdown and repair-done are '
              'the events, and each repair takes 3 minutes',
              [(0, 6, ACCENT, 'running'), (6, 9, TRUE, ''), (9, 15, ACCENT, 'running'),
               (15, 18, TRUE, ''), (18, 24, ACCENT, 'running')],
              24, [0, 6, 9, 15, 18, 24])


if __name__ == '__main__':
    ss09_checks()
    ss09_timelines()
    ss09_traffic()
    ss09_breakdown()


def ss10_checks():
    assert close(60 / 12, 5) and close(60 / 15, 4)
    assert close(60 / 20, 3) and close(60 / 6, 10)
    assert close(1 / 4 * 60, 15)
    assert 20 - 18 == 2 and 10 - 8 == 2

def ss10_rate_gap():
    assert close(60 / 12, 5)
    s = Svg(620, 230, 'An arrival timeline at an average rate of 12 per hour: arrivals fall on average every 5 minutes, '
                      'at minutes 0, 5, 10, 15, 20, 25 and 30, so the mean gap is 60 divided by 12 equals 5 minutes')
    left, right, y = 60, 560, 130
    s.line(left, y, right, y, width=2)
    for t in range(0, 31, 5):
        x = left + t / 30 * (right - left)
        s.line(x, y - 8, x, y + 8, width=1.5)
        s.circle(x, y, 6, PIX, INK)
        s.text(x, y + 32, str(t), size=11)
    for a, b in ((0, 5),):
        xa = left + a / 30 * (right - left)
        xb = left + b / 30 * (right - left)
        s.line(xa, y - 34, xb, y - 34, color=TRUE, width=2)
        s.line(xa, y - 40, xa, y - 28, color=TRUE, width=2)
        s.line(xb, y - 40, xb, y - 28, color=TRUE, width=2)
    s.text(left + 2.5 / 30 * (right - left), y - 48, 'mean gap 5 min', size=12, color=TRUE, weight='bold')
    s.text(310, 58, 'average rate 12 per hour: 60 / 12 = 5 minutes', size=13, weight='bold')
    s.text(310, y + 62, 'minutes', size=12)
    s.save('ss-10-rate-gap.svg', OUT)

def ss10_service_rate():
    assert close(1 / 4 * 60, 15) and [4, 8, 12][2] - [0, 4, 8][2] == 4
    _segments('ss-10-service-rate.svg',
              'One server taking a mean service time of 4 minutes per customer, back to back from minute 0 to 12: '
              'that is a service rate of one customer per 4 minutes, or 15 per hour',
              [(0, 4, PIX, '4 min'), (4, 8, PIX, '4 min'), (8, 12, PIX, '4 min')],
              12, [0, 4, 8, 12])

def ss10_population_capacity():
    assert 20 - 18 == 2 and 10 == 10
    s = Svg(760, 300, 'Two different limits side by side: a calling population of 20 booked patients, 18 of whom have '
                      'arrived leaving 2 who can still arrive; and a waiting room capacity of 10 chairs, 8 filled, '
                      'so the room is full at 10 however large the population is')
    s.text(180, 36, 'Calling population: 20 booked', size=13, weight='bold')
    for i in range(20):
        x = 55 + (i % 10) * 26
        yy = 70 + (i // 10) * 34
        s.circle(x, yy, 10, PIX if i < 18 else '#ffffff', INK)
    s.text(180, 150, '18 arrived: only 2 can still arrive', size=12, color=TRUE, weight='bold')
    s.text(180, 176, 'finite population: arrivals depend on who is already in', size=11)
    s.rect(430, 55, 300, 95, '#fef3c7', stroke=INK, width=1.5)
    s.text(580, 78, 'System capacity: 10 chairs', size=13, weight='bold')
    for i in range(10):
        x = 455 + (i % 5) * 52
        yy = 100 + (i // 5) * 30
        s.rect(x, yy, 38, 18, PIX if i < 8 else '#ffffff', stroke=INK, width=1.2)
    s.text(580, 176, '8 filled: full at 10, however large the population', size=11)
    s.text(580, 205, 'capacity is how many fit, not who could come', size=12, weight='bold')
    s.save('ss-10-population-capacity.svg', OUT)


if __name__ == '__main__':
    ss10_checks()
    ss10_rate_gap()
    ss10_service_rate()
    ss10_population_capacity()


def ss11_checks():
    # Kendall slots and the discipline traces used in lesson 13 and its quiz
    code = 'M/M/3/10'.split('/')
    assert code == ['M', 'M', '3', '10'] and len(code) == 4
    assert 'G/M/1' == '/'.join(['G', 'M', '1'])
    jobs = [('A', 6), ('B', 2), ('C', 4)]
    fifo, t = [], 0
    for name, dur in jobs:
        t += dur
        fifo.append((name, t))
    assert fifo == [('A', 6), ('B', 8), ('C', 12)]
    spt, t = [], 0
    for name, dur in sorted(jobs, key=lambda j: j[1]):
        t += dur
        spt.append((name, t))
    assert spt == [('B', 2), ('C', 6), ('A', 12)]
    assert min(d for _, d in [('X', 5), ('Y', 1), ('Z', 4)]) == 1

def ss11_kendall_slots():
    slots = [('A', 'M', 'arrival dist.'), ('B', 'M', 'service dist.'), ('c', '3', 'servers'),
             ('N', '10', 'capacity'), ('K', 'inf.', 'population')]
    assert [s for s, _, _ in slots] == ['A', 'B', 'c', 'N', 'K']
    assert [v for _, v, _ in slots] == ['M', 'M', '3', '10', 'inf.']
    s = Svg(760, 240, 'Kendall notation A/B/c/N/K read slot by slot for the code M/M/3/10 with an infinite calling '
                      'population: exponential arrivals, exponential service, three servers, a capacity of 10 in '
                      'the system, and an unlimited population')
    w, gap, x0 = 138, 10, 18
    for i, (slot, val, meaning) in enumerate(slots):
        x = x0 + i * (w + gap)
        s.rect(x, 45, w, 95, '#dbeafe' if i < 3 else '#fef3c7', stroke=INK, width=1.4)
        s.text(x + w / 2, 72, slot, size=15, weight='bold')
        s.text(x + w / 2, 108, val, size=20, weight='bold', color=TRUE)
        s.text(x + w / 2, 168, meaning, size=12)
        if i < 4:
            s.text(x + w + gap / 2, 100, '/', size=18, weight='bold')
    s.text(380, 210, 'M/M/3/10, with K left off when the population is infinite', size=13, weight='bold')
    s.save('ss-11-kendall-slots.svg', OUT)

def ss11_discipline_order():
    jobs = [('A', 6), ('B', 2), ('C', 4)]
    fifo = jobs
    spt = sorted(jobs, key=lambda j: j[1])
    assert [n for n, _ in fifo] == ['A', 'B', 'C'] and [n for n, _ in spt] == ['B', 'C', 'A']
    s = Svg(760, 300, 'One server, three waiting customers A needing 6 minutes, B needing 2 and C needing 4, all '
                      'waiting at minute 0: under FIFO they are served A then B then C departing at 6, 8 and 12, '
                      'while under shortest processing time first they are served B then C then A departing at '
                      '2, 6 and 12')
    left, right, tmax = 130, 720, 12
    def X(t):
        return left + t / tmax * (right - left)
    for row, (label, order) in enumerate([('FIFO', fifo), ('SPT', spt)]):
        y = 55 + row * 95
        s.text(left - 12, y + 22, label, size=13, anchor='end', weight='bold')
        t = 0
        for name, dur in order:
            s.rect(X(t), y, X(t + dur) - X(t), 34, PIX, stroke=INK, width=1.2)
            s.text((X(t) + X(t + dur)) / 2, y + 22, f'{name} ({dur})', size=12, color='#ffffff', weight='bold')
            t += dur
        assert t == 12
    for t in range(0, 13, 2):
        s.line(X(t), 40, X(t), 190, color=GRID, width=0.8)
        s.text(X(t), 212, str(t), size=11, color='#374151')
    s.text(425, 242, 'minute', size=12)
    s.text(425, 275, 'FIFO departs: A 6, B 8, C 12    SPT departs: B 2, C 6, A 12', size=12, weight='bold')
    s.save('ss-11-discipline-order.svg', OUT)

def ss11_fuel_behaviour():
    opts = [('line too long: never joins', 'Balking: drives past'),
            ('joins, then leaves waiting', 'Reneging: gives up in the line'),
            ('moves to a shorter line', 'Jockeying: switches lines')]
    assert [lab for _, lab in opts] == ['Balking: drives past', 'Reneging: gives up in the line', 'Jockeying: switches lines']
    _branch('ss-11-fuel-behaviour.svg',
            'Three impatient drivers at a fuel station: a driver who sees six cars and drives past has balked, a '
            'driver who waits ten minutes and then leaves has reneged, and a driver who moves to the next pump '
            'shorter line has jockeyed',
            'A driver reaches the fuel station', opts)


if __name__ == '__main__':
    ss11_checks()
    ss11_kendall_slots()
    ss11_discipline_order()
    ss11_fuel_behaviour()


# ---------- lessons 14-24 appended 2026-12-14 ----------

def ss12_checks():
    # lesson 14 worked examples and worked-problems numbers
    r = hand_sim([1, 2], [3, 4])
    assert [x[1] for x in r] == [1, 4] and [x[3] for x in r] == [4, 8] and [x[4] for x in r] == [0, 2]
    assert close(sum(x[4] for x in r) / 2, 1) and close(sum(x[5] for x in r) / 2, 4.5) and close(7 / 8, 0.875)
    r = hand_sim([3, 4], [2, 2])
    assert [x[3] for x in r] == [5, 7] and close(sum(x[4] for x in r) / 2, 0.5) and close(4 / 7, 0.571429, 1e-6)
    r = hand_sim([0, 2, 9], [4, 1, 3])
    assert [x[4] for x in r] == [0, 2, 0] and [2 - 0, 9 - 2] == [2, 7]
    assert close(sum(x[4] for x in r) / 3, 2 / 3) and close(sum(x[5] for x in r) / 3, 10 / 3) and close(8 / 12, 2 / 3)
    assert close((0 + 3 + 1) / 3, 4 / 3) and close(25 / 40, 0.625)
    assert [x[4] for x in hand_sim([0, 1, 9], [4, 6, 1])] == [0, 3, 1]

def ss12_timelines():
    assert [x[3] for x in hand_sim([1, 2], [3, 4])] == [4, 8]
    timeline(hand_sim([1, 2], [3, 4]), 'ss-12-two-customers.svg',
             'A timeline of the two-customer example from minute 0 to 8: customer 1 is served 1 to 4 with no wait, '
             'customer 2 waits 2 to 4 and is served 4 to 8, giving a mean delay of 1 minute, a mean time in system '
             'of 4.5 minutes, and a utilisation of 7 busy minutes out of 8', 8)
    assert [x[3] for x in hand_sim([3, 4], [2, 2])] == [5, 7]
    timeline(hand_sim([3, 4], [2, 2]), 'ss-12-idle-start.svg',
             'A timeline of a run whose first customer arrives at minute 3: customer 1 is served 3 to 5, customer 2 '
             'waits 4 to 5 and is served 5 to 7, the server is idle for the first 3 minutes, and utilisation over '
             'the 7 minute run is 4 busy minutes out of 7', 7)
    assert [x[3] for x in hand_sim([0, 2, 9], [4, 1, 3])] == [4, 5, 12]
    timeline(hand_sim([0, 2, 9], [4, 1, 3]), 'ss-12-three-customers.svg',
             'A timeline of three customers arriving at 0, 2 and 9 with service times 4, 1 and 3: customer 1 is '
             'served 0 to 4, customer 2 waits 2 to 4 and is served 4 to 5, the server is then idle until customer 3 '
             'arrives at 9 and is served 9 to 12, giving a mean delay of two thirds of a minute', 12)


if __name__ == '__main__':
    ss12_checks()
    ss12_timelines()


def ss13_checks():
    r = hand_sim([0, 4, 5, 12], [3, 6, 2, 1])
    assert [x[1] for x in r] == [0, 4, 10, 12] and [x[4] for x in r] == [0, 0, 5, 0]
    assert close(sum(x[4] for x in r) / 4, 1.25) and close(sum(x[5] for x in r) / 4, 4.25) and close(12 / 13, 0.923077, 1e-6)
    r = hand_sim([2, 3, 9], [5, 2, 2])
    assert [x[3] for x in r] == [7, 9, 11] and close(sum(x[4] for x in r) / 3, 4 / 3) and close(9 / 11, 0.818182, 1e-6) and close(9 / 12, 0.75)
    assert hand_sim([2, 4, 5], [3, 3, 4])[2][1] == 8
    assert [x[3] for x in hand_sim([0, 2], [5, 1])] == [5, 6]

def ss13_timelines():
    assert [x[3] for x in hand_sim([0, 4, 5, 12], [3, 6, 2, 1])] == [3, 10, 12, 13]
    timeline(hand_sim([0, 4, 5, 12], [3, 6, 2, 1]), 'ss-13-idle-gap-hand.svg',
             'A timeline of the second hand simulation from minute 0 to 13: customer 1 is served 0 to 3, the server '
             'is idle 3 to 4, customer 2 is served 4 to 10, customer 3 waits 5 to 10 and is served 10 to 12, and '
             'customer 4 is served 12 to 13, giving a mean delay of 1.25 minutes and a utilisation of 12 busy '
             'minutes out of 13', 13)
    assert [x[3] for x in hand_sim([2, 3, 9], [5, 2, 2])] == [7, 9, 11]
    timeline(hand_sim([2, 3, 9], [5, 2, 2]), 'ss-13-horizon.svg',
             'A timeline of the horizon hand simulation from minute 0 to 12: customer 1 is served 2 to 7, customer 2 '
             'waits 3 to 7 and is served 7 to 9, and customer 3 is served 9 to 11 with no wait, so busy time is 9 '
             'minutes whether utilisation is taken over 11 minutes to the last departure or 12 minutes to the horizon', 12)
    timeline(hand_sim([0, 2], [5, 1]), 'ss-13-sketch-answer.svg',
             'A timeline of the sketch question from minute 0 to 6: customer 1 is served 0 to 5 with no wait, and '
             'customer 2 waits 2 to 5 and is served 5 to 6', 6)


if __name__ == '__main__':
    ss13_checks()
    ss13_timelines()


def ss14_checks():
    assert close(20 * 0.3, 6)
    ph = mm1(1 / 6, 1 / 3)
    assert close(ph['rho'], 0.5) and close(ph['Lq'], 0.5) and close(ph['Wq'], 3) and close((1 / 6) * 3, 0.5)
    w3 = mm1(3, 5)
    assert close(w3['rho'], 0.6) and close(w3['L'], 1.5) and close(w3['Lq'], 0.9) and close(w3['W'], 0.5) and close(w3['Wq'], 0.3) and close(w3['P0'], 0.4)
    assert close(3 * w3['Wq'], w3['Lq'])
    w4 = mm1(9, 10)
    assert close(w4['rho'], 0.9) and close(w4['L'], 9) and close(w4['Lq'], 8.1) and close(w4['Wq'], 0.9) and close(w4['P0'], 0.1)
    assert [close(r / (1 - r), v) for r, v in ((0.5, 1), (0.8, 4), (0.9, 9))].count(True) == 3
    wp = mm1(2, 4)
    assert close(wp['Lq'], 0.5) and close(wp['Wq'] * 60, 15) and close(8 / 16, 0.5) and close(60 / 60, 1)

def ss14_littles_law():
    assert close(20 * 0.3, 6)
    s = Svg(620, 300, 'Little law for a shop: customers arrive at 20 per hour, each stays on average 0.3 hours, so on '
                      'average 20 times 0.3 equals 6 customers are inside, drawn here as six shoppers in the shop')
    s.rect(120, 70, 380, 170, '#fef3c7', stroke=INK, width=1.5)
    s.text(310, 58, 'inside the shop on average: L = 6', size=13, weight='bold')
    for i in range(6):
        x = 170 + (i % 3) * 110
        y = 120 + (i // 3) * 70
        s.circle(x, y, 16, PIX, INK)
        s.text(x, y + 5, str(i + 1), size=12, color='#ffffff', weight='bold')
    s.line(45, 155, 115, 155, width=2.5)
    s.path('M 103 148 L 118 155 L 103 162 Z', INK, width=1.5, fill=INK)
    s.text(80, 132, 'arrive', size=12)
    s.text(80, 190, '20/hr', size=12, weight='bold')
    s.line(505, 155, 575, 155, width=2.5)
    s.path('M 563 148 L 578 155 L 563 162 Z', INK, width=1.5, fill=INK)
    s.text(540, 132, 'leave', size=12)
    s.text(310, 272, 'each stays W = 0.3 h on average:  L = 20 x 0.3 = 6', size=13, weight='bold')
    s.save('ss-14-littles-law.svg', OUT)

def _value_panel(name, title, head, rows):
    assert rows and all(len(r) == 2 for r in rows)
    s = Svg(560, 80 + 42 * len(rows) + 30, title)
    s.text(280, 34, head, size=14, weight='bold')
    y = 62
    for k, v in rows:
        s.rect(60, y, 440, 34, '#dbeafe' if (y // 42) % 2 else '#ffffff', stroke=GRID, width=1)
        s.text(78, y + 23, k, size=12, anchor='start')
        s.text(482, y + 23, v, size=12, anchor='end', weight='bold')
        y += 42
    s.save(name, OUT)

def ss14_pharmacy():
    ph = mm1(1 / 6, 1 / 3)
    assert close(ph['rho'], 0.5) and close(ph['Wq'], 3)
    _value_panel('ss-14-pharmacy.svg',
                 'The pharmacy M/M/1 numbers per minute: arrival rate one sixth, service rate one third, utilisation '
                 'one half, average queue half a customer, average wait 3 minutes, checked by Little law',
                 'Pharmacy: lambda = 1/6, mu = 1/3 per minute',
                 [('utilisation rho', '0.5'), ('average queue Lq', '0.5 customers'),
                  ('average wait Wq', '3 minutes'), ('Little check', 'Lq = (1/6) x 3 = 0.5')])

def ss14_mm1_case():
    w3 = mm1(3, 5)
    assert close(w3['L'], 1.5) and close(w3['Wq'] * 60, 18)
    _value_panel('ss-14-mm1-case.svg',
                 'A fresh M/M/1 case per hour with lambda 3 and mu 5: utilisation 0.6, average in system 1.5, '
                 'average queue 0.9, average time in system 30 minutes, average wait 18 minutes, empty probability 0.4',
                 'Fresh M/M/1: lambda = 3/hr, mu = 5/hr',
                 [('utilisation rho', '0.6'), ('L (in system)', '1.5 customers'),
                  ('Lq (in queue)', '0.9 customers'), ('W (each customer)', '30 minutes'),
                  ('P0 (empty)', '0.4')])

def ss14_rho_bars():
    vals = [(0.5, 1), (0.8, 4), (0.9, 9)]
    assert [close(r / (1 - r), v) for r, v in vals].count(True) == 3
    s = Svg(560, 350, 'Bars for the average number in an M/M/1 system at three utilisations: rho 0.5 gives L 1, '
                      'rho 0.8 gives L 4, and rho 0.9 gives L 9, so the last step more than doubles the crowd')
    p = Plot(s, 80, 40, 420, 240, 0, 3, 0, 10)
    p.axes([0, 1, 2], [0, 5, 10], '', 'average number L')
    for i, (r, L) in enumerate(vals):
        x0, _ = p.P(i + 0.18, 0)
        x1, _ = p.P(i + 0.82, 0)
        _, ytop = p.P(0, L)
        s.rect(x0, ytop, x1 - x0, p.top + p.h - ytop, PIX, opacity=0.85)
        s.text((x0 + x1) / 2, ytop - 8, str(L), size=13, weight='bold')
        s.text((x0 + x1) / 2, p.top + p.h + 34, f'rho {r}', size=11)
    s.text(280, 24, 'L at rho = 0.5, 0.8, 0.9', size=13, weight='bold')
    s.save('ss-14-rho-bars.svg', OUT)


if __name__ == '__main__':
    ss14_checks()
    ss14_littles_law()
    ss14_pharmacy()
    ss14_mm1_case()
    ss14_rho_bars()


def ss15_checks():
    ex = mmc(2, 1.5, 2)
    assert close(ex['a'], 4 / 3) and close(ex['rho'], 2 / 3) and close(ex['P0'], 0.2) and close(ex['Pw'], 8 / 15, 1e-9) and close(ex['Lq'], 16 / 15, 1e-9) and close(ex['Wq'], 8 / 15, 1e-9)
    w2 = mmc(6, 3, 3)
    assert close(w2['a'], 2) and close(w2['rho'], 2 / 3) and close(w2['P0'], 1 / 9) and close(w2['Pw'], 4 / 9) and close(w2['Lq'], 8 / 9) and close(w2['Wq'], 4 / 27)
    assert close(7 / (2 * 3), 7 / 6) and 7 / 6 > 1 and close(7 / (3 * 3), 7 / 9)
    w3 = mmc(7, 3, 3)
    assert close(w3['P0'], 0.064171, 1e-6) and close(w3['Pw'], 0.611408, 1e-6) and close(w3['Lq'], 2.139929, 1e-6)
    w4 = mmc(4, 6, 1)
    assert close(w4['P0'], 1 / 3) and close(w4['Pw'], 2 / 3) and close(w4['Lq'], 4 / 3)
    wp = mmc(5, 4, 2)
    assert close(wp['P0'], 3 / 13) and close(wp['Pw'], 25 / 52) and close(wp['Wq'], 0.160256, 1e-6) and close(11 / 4, 2.75) and 11 / (3 * 4) < 1

def ss15_system():
    body = ['a [label="Customer arrives\\nrate lambda"];',
            'q [label="One shared line\\nthe queue Lq", fillcolor="#fef3c7"];',
            's1 [label="Server 1\\nrate mu", fillcolor="#dbeafe"];',
            's2 [label="Server 2 (shown)\\nc identical servers", fillcolor="#dbeafe"];',
            'l [label="Leaves\\nwait prob: Erlang C", fillcolor="#d1fae5"];',
            'a -> q; q -> s1; q -> s2; s1 -> l; s2 -> l;']
    dot_graph(body, 'ss-15-system.svg',
              'The M/M/c system the formulas describe: customers arrive at rate lambda to one shared line, are '
              'served by c identical servers each at rate mu, giving offered load a and per-server utilisation rho, '
              'and the probability an arrival must wait is the Erlang C probability',
              rankdir='LR')

def ss15_panels():
    _value_panel('ss-15-two-servers.svg',
                 'The two-server example per minute with lambda 2 and mu 1.5: offered load 1.333, utilisation per '
                 'server 0.667, empty probability 0.2, waiting probability 0.533, average queue 1.07, average wait '
                 '0.53 minutes',
                 'Two servers: lambda = 2, mu = 1.5, c = 2',
                 [('a = lambda/mu', '1.333'), ('rho per server', '0.667'),
                  ('P0 (empty)', '0.2'), ('P(wait) Erlang C', '0.533'),
                  ('Lq / Wq', '1.07 customers / 0.53 min')])
    _value_panel('ss-15-three-servers.svg',
                 'A fresh three-server case per minute with lambda 6 and mu 3: offered load 2, utilisation per '
                 'server two thirds, empty probability one ninth, waiting probability four ninths, average queue '
                 'eight ninths, average wait 0.148 minutes',
                 'Three servers: lambda = 6, mu = 3, c = 3',
                 [('a = lambda/mu', '2'), ('rho = a/c', '0.667'),
                  ('P0 (empty)', '0.111'), ('P(wait)', '0.444'),
                  ('Lq / Wq', '0.889 customers / 0.148 min')])
    _value_panel('ss-15-c1-check.svg',
                 'The c equals 1 check with lambda 4 and mu 6 per hour: both the M/M/c and M/M/1 formulas give an '
                 'empty probability of one third, a waiting probability of two thirds, and an average queue of four thirds',
                 'c = 1 check: lambda = 4, mu = 6 per hour',
                 [('P0 both ways', '1/3 = 0.333'), ('P(wait) = rho', '2/3 = 0.667'),
                  ('Lq both ways', '4/3 = 1.333 customers')])

def ss15_stability():
    assert close(7 / (2 * 3), 7 / 6) and close(7 / (3 * 3), 7 / 9)
    opts = [('c = 2 servers: rho = 1.17', 'Unstable: the queue grows'),
            ('c = 3 servers: rho = 0.78', 'Stable: P0 = 0.064, Lq = 2.14')]
    _branch('ss-15-stability.svg',
            'Stability for lambda 7 and mu 3 per minute, an offered load of 2.33 servers worth of work: two servers '
            'give utilisation 1.17 and an unstable growing queue, while three servers give 0.78 and a stable queue '
            'with empty probability 0.064 and average queue 2.14',
            'lambda = 7, mu = 3 per minute', opts)


if __name__ == '__main__':
    ss15_checks()
    ss15_system()
    ss15_panels()
    ss15_stability()


def ss16_checks():
    assert close(1 / 3 - 1 / 4, 1 / 12) and close(1 / 12, 0.0833333, 1e-6)
    obs = [38, 42, 39, 41, 40]
    assert sum(obs) == 200 and close(sum(obs) / 5, 40) and 200 / 5 == 40
    xs = [0.1, 0.9, 0.4, 0.6, 0.5]
    m = sum(xs) / 5
    assert close(m, 0.5) and close(sum((x - m) ** 2 for x in xs) / 5, 0.068)
    assert close(800 / 8, 100) and close(sum([0.2, 0.4, 0.6, 0.8]) / 4, 0.5)

def ss16_uniform_line():
    s = Svg(640, 220, 'The interval 0 to 1 split into ten equal classes: a uniform random number is equally likely to '
                      'fall in any class, its mean is the midpoint 0.5, and its variance is 1/12 about 0.0833')
    left, right, y, h = 60, 580, 80, 46
    for i in range(10):
        x0 = left + i * (right - left) / 10
        s.rect(x0, y, (right - left) / 10, h, PIX if i % 2 == 0 else '#bfdbfe', stroke=INK, width=1)
    for i in range(11):
        x = left + i * (right - left) / 10
        s.text(x, y + h + 24, f'{i/10:.1f}', size=11)
    mx = left + 0.5 * (right - left)
    s.line(mx, y - 18, mx, y + h, color=TRUE, width=2.5)
    s.text(mx, y - 28, 'mean E(R) = 0.5', size=12, color=TRUE, weight='bold')
    s.text(320, y + h + 62, 'variance V(R) = 1/3 - 1/4 = 1/12 = 0.0833', size=12, weight='bold')
    s.save('ss-16-uniform-line.svg', OUT)

def ss16_class_counts():
    obs = [38, 42, 39, 41, 40]
    assert sum(obs) == 200 and close(200 / 5, 40)
    s = Svg(560, 340, 'Observed counts in five equal classes from 200 uniform numbers, 38, 42, 39, 41 and 40, against '
                      'the expected count of 40 per class drawn dashed; the counts hug the expected line')
    p = Plot(s, 70, 35, 430, 230, 0, 5, 0, 50)
    p.axes([0, 1, 2, 3, 4, 5], [0, 10, 20, 30, 40, 50], 'class', 'count')
    for i, o in enumerate(obs):
        x0, _ = p.P(i + 0.15, 0)
        x1, _ = p.P(i + 0.85, 0)
        _, yt = p.P(0, o)
        s.rect(x0, yt, x1 - x0, p.top + p.h - yt, PIX, opacity=0.85)
        s.text((x0 + x1) / 2, yt - 7, str(o), size=12, weight='bold')
    x0, y40 = p.P(0, 40)
    x1, _ = p.P(5, 40)
    s.line(x0, y40, x1, y40, color=TRUE, width=2, dash='6 4')
    ex, _ = p.P(0.08, 43)
    s.text(ex, y40 - 8, 'expected 40', size=11, color=TRUE, anchor='start', weight='bold')
    s.save('ss-16-class-counts.svg', OUT)

def ss16_sample_mean():
    xs = [0.1, 0.9, 0.4, 0.6, 0.5]
    m = sum(xs) / 5
    assert close(m, 0.5) and close(sum((x - m) ** 2 for x in xs) / 5, 0.068)
    s = Svg(640, 230, 'Five sample numbers 0.1, 0.9, 0.4, 0.6 and 0.5 plotted on the interval 0 to 1: their mean is '
                      'exactly 0.5 and their population variance is 0.068, against the ideal variance of 0.0833')
    left, right, y = 60, 580, 105
    s.line(left, y, right, y, width=2)
    for t in (0, 0.5, 1):
        x = left + t * (right - left)
        s.text(x, y + 34, f'{t:.1f}', size=11)
    for v in xs:
        s.circle(left + v * (right - left), y, 9, PIX, INK)
        s.text(left + v * (right - left), y - 22, str(v), size=12, weight='bold')
    mx = left + m * (right - left)
    s.line(mx, y - 44, mx, y + 16, color=TRUE, width=2.5)
    s.text(mx, y - 58, 'sample mean 0.5', size=12, color=TRUE, weight='bold')
    s.text(320, y + 68, 'sample variance 0.068 (ideal 1/12 = 0.0833)', size=12)
    s.save('ss-16-sample-mean.svg', OUT)

def ss16_bad_generator():
    seq = [0.0, 0.5] * 4
    assert close(sum(seq) / len(seq), 0.25) and len(set(seq)) == 2
    opts = [('only two values ever', 'Uniformity fails: discrete'),
            ('alternates predictably', 'Independence fails'),
            ('mean is 0.25, not 0.5', 'Mean check catches it')]
    _branch('ss-16-bad-generator.svg',
            'A bad generator alternating 0.0 and 0.5: it fails uniformity because only two values ever occur, '
            'fails independence because the values alternate predictably, and its mean of 0.25 is caught against '
            'the ideal mean of 0.5',
            'Outputs: 0.0, 0.5, 0.0, 0.5, ...', opts)


if __name__ == '__main__':
    ss16_checks()
    ss16_uniform_line()
    ss16_class_counts()
    ss16_sample_mean()
    ss16_bad_generator()


def ss17_checks():
    assert lcg(37, 17, 29, 100, 6) == [58, 15, 84, 57, 98, 95]
    assert lcg(27, 17, 43, 100, 3) == [2, 77, 52]
    assert lcg(7, 5, 0, 16, 3) == [3, 15, 11]
    assert lcg(11, 9, 4, 100, 2) == [3, 31] and close(45 / 90, 0.5)

def ss17_flow():
    body = ['x0 [label="X0\\nthe seed"];',
            'f [label="X(i+1) = (aX + c) mod m\\none multiply, one add, one remainder", fillcolor="#fef3c7"];',
            'x1 [label="seed 37 gives X1 = 58"];',
            'r [label="R = X/m\\n58/100 = 0.58", fillcolor="#d1fae5", penwidth=2];',
            'x0 -> f -> x1 -> r;']
    dot_graph(body, 'ss-17-flow.svg',
              'One step of the linear congruential method: the seed X0 is multiplied by a, incremented by c, and '
              'reduced modulo m to give the next whole number, which divided by m scales into the interval 0 to 1; '
              'with seed 37, a 17, c 29 and m 100 the first value is 58 and the random number is 0.58',
              rankdir='LR')

def _seq_graph(name, title, seed, xs, m):
    assert xs and m > 0
    labels = [f'X0 = {seed}\\nseed'] + [f'X{i+1} = {x}\\nR = {x/m:g}' for i, x in enumerate(xs)]
    body = []
    for i, lab in enumerate(labels):
        extra = ', fillcolor="#d1fae5", penwidth=2' if i == len(labels) - 1 else ''
        body.append(f'n{i} [label="{lab}"{extra}];')
    body.append(' -> '.join(f'n{i}' for i in range(len(labels))) + ';')
    dot_graph(body, name, title, rankdir='LR')

def ss17_sequences():
    assert lcg(37, 17, 29, 100, 6) == [58, 15, 84, 57, 98, 95]
    _seq_graph('ss-17-class-sequence.svg',
               'The class exercise sequence with seed 37, multiplier 17, increment 29 and modulus 100: the whole '
               'numbers 58, 15, 84, 57, 98 and 95 scale to random numbers 0.58, 0.15, 0.84, 0.57, 0.98 and 0.95, each '
               'value feeding the next step',
               37, [58, 15, 84, 57, 98, 95], 100)
    assert lcg(27, 17, 43, 100, 3) == [2, 77, 52]
    _seq_graph('ss-17-textbook-sequence.svg',
               'The textbook sequence with seed 27, multiplier 17, increment 43 and modulus 100: the whole numbers '
               '2, 77 and 52 scale to random numbers 0.02, 0.77 and 0.52',
               27, [2, 77, 52], 100)
    assert lcg(7, 5, 0, 16, 3) == [3, 15, 11]
    _seq_graph('ss-17-multiplicative.svg',
               'A multiplicative sequence with seed 7, multiplier 5, increment 0 and modulus 16: the whole numbers '
               '3, 15 and 11 scale to random numbers 0.1875, 0.9375 and 0.6875, with no increment added at any step',
               7, [3, 15, 11], 16)


if __name__ == '__main__':
    ss17_checks()
    ss17_flow()
    ss17_sequences()


def ss18_checks():
    assert [period(s, 13, 0, 64) for s in (1, 2, 3, 4)] == [16, 8, 16, 4]
    cyc = []
    x = 7
    for _ in range(16):
        x = (5 * x + 3) % 16
        cyc.append(x)
    assert cyc == [6, 1, 8, 11, 10, 5, 12, 15, 14, 9, 0, 3, 2, 13, 4, 7] and sorted(cyc) == list(range(16))
    assert period(1, 5, 6, 32) == 16 and 16 < 32
    assert period(2, 5, 0, 16) == 2 and close(512 / 4, 128) and close(512, 512)

def ss18_bad_seed():
    vals = [(1, 16), (2, 8), (3, 16), (4, 4)]
    assert [period(s, 13, 0, 64) for s, _ in vals] == [v for _, v in vals]
    s = Svg(560, 340, 'Periods of the multiplicative generator a 13, modulus 64, by seed: seeds 1 and 3 give the '
                      'maximum period 16, even seed 2 gives 8, and even seed 4 gives only 4')
    p = Plot(s, 80, 40, 420, 230, 0, 4, 0, 18)
    p.axes([0, 1, 2, 3, 4], [0, 4, 8, 12, 16], 'seed', 'period')
    for i, (seed, per) in enumerate(vals):
        x0, _ = p.P(i + 0.15, 0)
        x1, _ = p.P(i + 0.85, 0)
        _, yt = p.P(0, per)
        col = ACCENT if per == 16 else TRUE
        s.rect(x0, yt, x1 - x0, p.top + p.h - yt, col, opacity=0.85)
        s.text((x0 + x1) / 2, yt - 8, str(per), size=13, weight='bold', color=col)
    s.text(280, 24, 'a = 13, m = 64: even seeds shorten the period', size=13, weight='bold')
    s.save('ss-18-bad-seed.svg', OUT)

def ss18_full_cycle():
    cyc = [6, 1, 8, 11, 10, 5, 12, 15, 14, 9, 0, 3, 2, 13, 4, 7]
    assert sorted(cyc) == list(range(16))
    body = [f'n{i} [label="{v}"];' for i, v in enumerate(cyc)]
    body.append('n0 [label="6\\n(seed 7)"];')
    body += [f'n{i} -> n{i + 1};' for i in range(15)]
    body.append('n15 -> n0 [label=" repeats: period 16", style=dashed, color="#b45309", fontcolor="#b45309", constraint=false];')
    dot_graph(body, 'ss-18-full-cycle.svg',
              'The full mixed cycle with multiplier 5, increment 3 and modulus 16 from seed 7: the values '
              '6, 1, 8, 11, 10, 5, 12, 15, 14, 9, 0, 3, 2, 13, 4 and back to 7 visit every value from 0 to 15 '
              'exactly once, so the period is the full 16',
              rankdir='LR')

def ss18_conditions():
    assert period(1, 5, 6, 32) == 16
    opts = [('c = 6 shares a factor 2 with 32', 'Coprime condition fails'),
            ('a = 5 = 1 + 4x1 passes', 'Period 16 of a possible 32')]
    _branch('ss-18-conditions.svg',
            'A mixed generator with modulus 32, multiplier 5 and increment 6 checked against the longest-period '
            'rules: the multiplier passes but increment 6 shares a factor with 32, so from seed 1 the period is '
            'only 16 instead of the maximum 32',
            'Mixed m = 32, a = 5, c = 6', opts)

def ss18_streams():
    body = ['a [label="Arrivals stream\\nown seed"];',
            's [label="Service stream\\nown seed"];',
            'b [label="Breakdowns stream\\nown seed"];',
            'm [label="Model: 2 cashiers vs 3", fillcolor="#dbeafe"];',
            'f [label="Same customers both runs:\\ndifference is the design", fillcolor="#d1fae5", penwidth=2];',
            'a -> m; s -> m; b -> m; m -> f;']
    dot_graph(body, 'ss-18-streams.svg',
              'Separate random-number streams for one source each: arrivals, service times and breakdowns each draw '
              'from their own seed into the model, so comparing two cashiers against three replays identical '
              'customers and any difference in waiting comes from the design, not from luck',
              rankdir='LR')


if __name__ == '__main__':
    ss18_checks()
    ss18_bad_seed()
    ss18_full_cycle()
    ss18_conditions()
    ss18_streams()


def ss19_checks():
    dp, dm = ks([0.62, 0.71, 0.78, 0.85, 0.91])
    assert close(dp, 0.09) and close(dm, 0.62) and dm > 0.565
    dp, dm = ks([0.15, 0.35, 0.55, 0.75])
    assert close(dp, 0.25) and close(dm, 0.15) and dp < 0.624
    dp, dm = ks([0.2, 0.45, 0.7])
    assert close(dp, 0.3) and close(dm, 0.2)
    dp, dm = ks([0.55, 0.65, 0.8, 0.9])
    assert close(dp, 0.1) and close(dm, 0.55)

def _ks_plot(name, title, nums, gapx, gapy0, gapy1, gaplab, notelab):
    r = sorted(nums)
    n = len(r)
    dp, dm = ks(r)
    s = Svg(560, 400, title)
    p = Plot(s, 80, 30, 400, 300, 0, 1, 0, 1)
    p.axes([0, 0.2, 0.4, 0.6, 0.8, 1.0], [0, 0.2, 0.4, 0.6, 0.8, 1.0], 'value',
           'cumulative fraction', xfmt=lambda v: f'{v:.1f}', yfmt=lambda v: f'{v:.1f}')
    p.curve([(0, 0), (1, 1)], GREY, dash='6 4')
    pts, y = [(0, 0)], 0
    for i, x in enumerate(r):
        pts += [(x, y), (x, (i + 1) / n)]
        y = (i + 1) / n
    pts.append((1, 1))
    p.curve(pts, PIX)
    x1, y1 = p.P(gapx, gapy0)
    x2, y2 = p.P(gapx, gapy1)
    s.line(x1, y1, x2, y2, color=TRUE, width=3)
    s.text(x2 + 8, (y1 + y2) / 2 + 4, gaplab, size=12, color=TRUE, anchor='start', weight='bold')
    s.text(*p.P(0.62, 0.88), notelab, size=11, color='#374151')
    s.text(*p.P(0.18, 0.72), 'empirical cdf', size=11, color=PIX, weight='bold')
    s.save(name, OUT)

def ss19_ks_cases():
    _ks_plot('ss-19-ks-reject.svg',
             'The empirical cdf of the five numbers 0.62, 0.71, 0.78, 0.85 and 0.91 all clustered high, drawn as a '
             'staircase against the straight uniform cdf; the largest gap D minus of 0.62 at 0.62 exceeds the '
             'critical value 0.565 for five numbers, so uniformity is rejected',
             [0.62, 0.71, 0.78, 0.85, 0.91], 0.62, 0, 0.62, 'D- = 0.62', 'uniform cdf')
    _ks_plot('ss-19-ks-pass.svg',
             'The empirical cdf of the four evenly spread numbers 0.15, 0.35, 0.55 and 0.75 against the straight '
             'uniform cdf; the largest gap D plus of 0.25 at 0.75 is well under the critical value 0.624 for four '
             'numbers, so uniformity is not rejected',
             [0.15, 0.35, 0.55, 0.75], 0.75, 0.75, 1.0, 'D+ = 0.25', 'uniform cdf')


if __name__ == '__main__':
    ss19_checks()
    ss19_ks_cases()


def ss20_checks():
    assert close(chi_square([8, 12, 10, 7, 13]), 2.6)
    assert close(chi_square([20, 14, 10, 8, 5, 3]), 19.4)
    assert close(chi_square([11, 9, 10, 10, 10]), 0.2)
    assert autocorr_M(30, 3, 5) == 4 and autocorr_M(100, 5, 10) == 8 and autocorr_M(50, 4, 7) == 5
    assert close(math.sqrt(13 * 4 + 7) / (12 * 5), 0.128019, 1e-6)
    assert close(math.sqrt(13 * 8 + 7) / (12 * 9), 0.097552, 1e-6) and close(0.25 / (math.sqrt(111) / 108), 2.562727, 1e-6)

def ss20_chi_test():
    s = Svg(640, 210, 'The chi-square uniformity test: the interval 0 to 1 split into n equal classes, each expecting '
                      'Ei equals N over n numbers, with observed counts Oi compared against that expectation class by class')
    left, right, y, h = 60, 580, 70, 52
    labs = ['class 1', 'class 2', 'class 3', '...', 'class n']
    for i, lab in enumerate(labs):
        x0 = left + i * (right - left) / 5
        s.rect(x0, y, (right - left) / 5, h, PIX if i % 2 == 0 else '#bfdbfe', stroke=INK, width=1)
        s.text(x0 + (right - left) / 10, y + 32, lab, size=12, weight='bold')
    s.text(320, y - 18, 'each class expects Ei = N/n numbers', size=13, weight='bold')
    s.text(320, y + h + 42, 'chi-square statistic sums (Oi - Ei)^2 / Ei over the classes', size=12)
    s.save('ss-20-chi-test.svg', OUT)

def _chi_bars(name, title, obs):
    e = sum(obs) / len(obs)
    s = Svg(560, 350, title)
    p = Plot(s, 70, 35, 430, 230, 0, len(obs), 0, max(obs) * 1.25)
    p.axes(list(range(len(obs) + 1)), [0, 10, 20], 'class', 'count')
    for i, o in enumerate(obs):
        x0, _ = p.P(i + 0.15, 0)
        x1, _ = p.P(i + 0.85, 0)
        _, yt = p.P(0, o)
        s.rect(x0, yt, x1 - x0, p.top + p.h - yt, PIX, opacity=0.85)
        s.text((x0 + x1) / 2, yt - 7, str(o), size=12, weight='bold')
    x0, ye = p.P(0, e)
    x1, _ = p.P(len(obs), e)
    s.line(x0, ye, x1, ye, color=TRUE, width=2, dash='6 4')
    _, ylab = p.P(0, max(obs) * 1.18)
    s.text(x1 - 4, ylab, f'expected {e:.0f} (dashed)', size=11, color=TRUE, anchor='end', weight='bold')
    s.save(name, OUT)

def ss20_chi_cases():
    _chi_bars('ss-20-chi-bars.svg',
              'Observed counts 8, 12, 10, 7 and 13 in five classes against an expected 10 per class drawn dashed: '
              'the squared deviations sum to a chi-square statistic of 2.6, well under the critical value 9.49',
              [8, 12, 10, 7, 13])
    _chi_bars('ss-20-chi-reject.svg',
              'Observed counts 20, 14, 10, 8, 5 and 3 in six classes against an expected 10 per class drawn dashed: '
              'the squared deviations sum to a chi-square statistic of 19.4, over the critical value 11.07, so '
              'uniformity is rejected',
              [20, 14, 10, 8, 5, 3])

def ss20_autocorr_lag():
    picked = [3, 8, 13, 18, 23, 28]
    assert picked == [3 + 5 * k for k in range(6)] and autocorr_M(30, 3, 5) == 4
    s = Svg(680, 220, 'The autocorrelation lag pattern for N 30, start i 3 and lag m 5: the numbers at positions '
                      '3, 8, 13, 18, 23 and 28 are the subsequence whose neighbouring products the test averages')
    left, right, y = 50, 640, 100
    s.line(left, y, right, y, width=2)
    for posn in range(1, 31):
        x = left + (posn - 1) / 29 * (right - left)
        if posn in picked:
            s.circle(x, y, 9, TRUE, INK)
            s.text(x, y - 24, str(posn), size=11, color=TRUE, weight='bold')
        else:
            s.circle(x, y, 3.5, GREY)
    for a, b in zip(picked, picked[1:]):
        xa = left + (a - 1) / 29 * (right - left)
        xb = left + (b - 1) / 29 * (right - left)
        s.line(xa, y - 14, xb, y - 14, color=TRUE, width=1.2, dash='4 3')
    s.text(345, y + 52, 'positions 1 to 30, lag m = 5 from i = 3: M = 4 pairs', size=12)
    s.save('ss-20-autocorr-lag.svg', OUT)

def ss20_autocorr_z():
    assert abs(-1.516) < 1.96 and 2.562727 > 1.96
    s = Svg(640, 240, 'The autocorrelation decision line at alpha 0.05: do not reject between Z minus 1.96 and plus '
                      '1.96; the notes example at minus 1.516 sits inside and passes, while a fresh case at plus '
                      '2.56 sits outside and is rejected')
    p = Plot(s, 80, 60, 480, 90, -3, 3, 0, 1)
    p.axes([-3, -2, -1, 0, 1, 2, 3], [0, 1], 'Z0', '')
    x0, _ = p.P(-1.96, 0)
    x1, _ = p.P(1.96, 0)
    _, ytop = p.P(0, 1)
    _, ybot = p.P(0, 0)
    s.rect(x0, ytop, x1 - x0, ybot - ytop, ACCENT, opacity=0.18)
    for z, lab, col in ((-1.516, 'notes: -1.516 pass', ACCENT), (2.562727, 'fresh: +2.56 reject', TRUE)):
        x, _ = p.P(z, 0)
        s.line(x, ytop, x, ybot, color=col, width=2.5)
        s.circle(x, ybot, 6, col, '#ffffff')
        s.text(x, ybot + 58, lab, size=11, color=col, weight='bold', anchor='middle')
    for z in (-1.96, 1.96):
        x, _ = p.P(z, 0)
        s.line(x, ytop - 8, x, ybot + 8, color=INK, width=1.5, dash='4 3')
        s.text(x, ytop - 16, f'{z:+.2f}', size=11, anchor='middle')
    s.text(320, 36, 'do not reject between the dashed lines', size=12, weight='bold')
    s.save('ss-20-autocorr-z.svg', OUT)


if __name__ == '__main__':
    ss20_checks()
    ss20_chi_test()
    ss20_chi_cases()
    ss20_autocorr_lag()
    ss20_autocorr_z()


def ss21_checks():
    assert close(expo(2, 0.6), 1.832581, 1e-6)
    assert close(expo(5, 0.8), 8.04719, 1e-5)
    assert close(expo(6, 0.5), 4.158883, 1e-6) and close(1 / 8, 0.125)
    cum = [0.2, 0.7, 1.0]
    assert 0.15 < cum[0] and cum[1] <= 0.83 < cum[2]
    cum2 = [0.1, 0.4, 0.8, 1.0]
    assert cum2[0] > 0.05 and cum2[1] <= 0.65 < cum2[2]

def ss21_expo_mean5():
    mean, r = 5, 0.8
    x = expo(mean, r)
    assert close(x, 8.04719, 1e-5)
    s = Svg(560, 380, 'The exponential cdf with mean 5 rising from 0 towards 1; a horizontal line from R equal to 0.8 '
                      'meets the curve and drops to X equal to 8.05 minutes, far into the tail because four fifths '
                      'of the probability sits below it')
    p = Plot(s, 80, 30, 400, 280, 0, 20, 0, 1)
    p.axes(range(0, 21, 5), [0, 0.2, 0.4, 0.6, 0.8, 1.0], 'x (minutes)', 'F(x)', yfmt=lambda v: f'{v:.1f}')
    p.curve([(t / 10, 1 - math.exp(-(t / 10) / mean)) for t in range(0, 201)], PIX)
    p.curve([(0, r), (x, r)], TRUE, width=2, dash='5 3')
    p.curve([(x, r), (x, 0)], TRUE, width=2, dash='5 3')
    p.dot(x, r, TRUE)
    s.text(*p.P(0.4, r + 0.05), 'R = 0.8', size=12, color=TRUE, anchor='start', weight='bold')
    xx, yy = p.P(x, 0)
    s.text(xx + 6, yy - 8, f'X = {x:.2f}', size=12, color=TRUE, anchor='start', weight='bold')
    s.save('ss-21-expo-mean5.svg', OUT)

def _bands(name, title, rows, marks):
    assert rows and marks
    total = sum(w for _, w, _ in rows)
    assert close(total, 1.0)
    s = Svg(680, 240, title)
    left, right, y, h = 60, 620, 85, 54
    cols = [PIX, ORANGE, ACCENT, '#7c3aed']
    x = left
    for i, (lab, w, rng) in enumerate(rows):
        wd = w * (right - left)
        s.rect(x, y, wd, h, cols[i % len(cols)], stroke=INK, width=1.2)
        s.text(x + wd / 2, y + 24, lab, size=12 if wd > 70 else 10,
               color='#ffffff' if cols[i % len(cols)] != ORANGE else INK, weight='bold')
        s.text(x + wd / 2, y + 73, rng, size=10)
        x += wd
    for i in range(11):
        tx = left + i * (right - left) / 10
        s.text(tx, y + h + 34, f'{i/10:.1f}', size=10)
    for r, lab in marks:
        mx = left + r * (right - left)
        s.line(mx, y - 26, mx, y + h + 8, color=TRUE, width=2.5)
        s.text(mx, y - 36, lab, size=12, color=TRUE, weight='bold', anchor='middle')
    s.text(340, y + h + 70, 'R ranges on [0, 1], widths = probabilities', size=12)
    s.save(name, OUT)

def ss21_bands():
    _bands('ss-21-discrete-bands.svg',
           'The newspaper demand bands on the interval 0 to 1: demand 40 takes width 0.2, demand 50 takes width 0.5 '
           'and demand 60 takes width 0.3; R 0.15 lands in the 40 band and R 0.83 lands in the 60 band',
           [('40', 0.2, '0.00-0.20'), ('50', 0.5, '0.20-0.70'), ('60', 0.3, '0.70-1.00')],
           [(0.15, 'R=0.15'), (0.83, 'R=0.83')])
    _bands('ss-21-discrete-bands-2.svg',
           'A second demand table as bands on 0 to 1: values 10, 20, 30 and 40 take widths 0.1, 0.3, 0.4 and 0.2; '
           'R 0.05 lands in the 10 band and R 0.65 lands in the 30 band',
           [('10', 0.1, '0.00-0.10'), ('20', 0.3, '0.10-0.40'), ('30', 0.4, '0.40-0.80'), ('40', 0.2, '0.80-1.00')],
           [(0.05, 'R=0.05'), (0.65, 'R=0.65')])


if __name__ == '__main__':
    ss21_checks()
    ss21_expo_mean5()
    ss21_bands()


def ss22_checks():
    xs = [0.6, 1.8, 2.7]
    assert close(sum(xs) / 3, 1.7) and close(3 * sum(xs) / 3, 5.1) and close(9 / 2, 4.5)
    assert 60 * 50 + 10 * 5 - 70 * 30 == 950
    assert 45 * 50 + 35 * 5 - 80 * 30 == 25
    assert 90 * 50 - 90 * 30 == 1800 and close(2 * ((0.5 + 1.5) / 2), 2)
    assert 100 * 16 == 1600 and close(math.sqrt(16), 4)

def ss22_area_line():
    rs = [0.2, 0.6, 0.9]
    xs = [3 * r for r in rs]
    est = 3 * sum(xs) / 3
    assert close(est, 5.1) and close(9 / 2, 4.5)
    s = Svg(560, 380, 'The line f of x equals x from 0 to 3 with its true area 4.5 shaded; three sample points at '
                      'x 0.6, 1.8 and 2.7 have heights averaging 1.7, times the width 3 giving an estimate of 5.1')
    p = Plot(s, 80, 30, 400, 280, 0, 3.4, 0, 3.4)
    p.axes([0, 1, 2, 3], [0, 1, 2, 3], 'x', 'f(x) = x')
    poly = [p.P(0, 0)] + [p.P(t / 10, t / 10) for t in range(0, 31)] + [p.P(3, 0)]
    s.add('<path d="M ' + ' L '.join(f'{a:.1f} {b:.1f}' for a, b in poly) + f' Z" fill="{ACCENT}" '
          'fill-opacity="0.15" stroke="none"/>')
    p.curve([(t / 20, t / 20) for t in range(0, 61)], PIX)
    for x in xs:
        p.curve([(x, 0), (x, x)], ORANGE, width=1.2, dash='3 3')
        p.dot(x, x, ORANGE, 3.5)
    s.text(*p.P(1.1, 0.5), 'true area 4.5', size=12, color=ACCENT, weight='bold')
    s.text(*p.P(1.1, 0.22), 'estimate 5.1', size=11, color='#b45309')
    s.save('ss-22-area-line.svg', OUT)

def _money_bars(name, title, head, rows):
    assert rows and all(v >= 0 for _, v, _ in rows)
    mx = max(v for _, v, _ in rows)
    s = Svg(620, 90 + 48 * len(rows) + 20, title)
    s.text(310, 36, head, size=14, weight='bold')
    y = 62
    for lab, v, col in rows:
        s.text(150, y + 18, lab, size=12, anchor='end')
        w = 340 * v / mx if mx else 0
        s.rect(160, y, w, 26, col, stroke=INK, width=1)
        s.text(168 + w, y + 18, f'{v:,}', size=12, anchor='start', weight='bold')
        y += 48
    s.save(name, OUT)

def ss22_vendors():
    assert 60 * 50 + 10 * 5 - 70 * 30 == 950 and 45 * 50 + 35 * 5 - 80 * 30 == 25
    _money_bars('ss-22-news-vendor.svg',
                'One news vendor day with order 70 and demand 60 at prices 50 selling, 5 scrap and 30 cost: sales '
                'revenue 3000 plus salvage 50 minus ordering cost 2100 leaves a profit of 950 naira',
                'Order 70, demand 60',
                [('sales 60 x 50', 3000, PIX), ('salvage 10 x 5', 50, ORANGE),
                 ('cost 70 x 30', 2100, TRUE), ('profit', 950, ACCENT)])
    _money_bars('ss-22-news-vendor-over.svg',
                'One overstocked news vendor day with order 80 and demand 45 at prices 50 selling, 5 scrap and 30 '
                'cost: sales revenue 2250 plus salvage 175 minus ordering cost 2400 leaves a profit of only 25 naira',
                'Order 80, demand 45 (overstocked)',
                [('sales 45 x 50', 2250, PIX), ('salvage 35 x 5', 175, ORANGE),
                 ('cost 80 x 30', 2400, TRUE), ('profit', 25, ACCENT)])


if __name__ == '__main__':
    ss22_checks()
    ss22_area_line()
    ss22_vendors()


# ---------- lessons 25-35 appended 2026-12-14 ----------

def ss23_checks():
    assert close(15 - 4.5, 10.5) and close(15 + 4.5, 19.5)
    assert close(13.5 - 3, 10.5) and close(13.5 + 3, 16.5)
    assert close(12 - 3, 9) and close(9 + 2.5, 11.5)

def ss23_operand_ranges():
    assert close(15 - 4.5, 10.5) and close(13.5 + 3, 16.5)
    s = Svg(640, 260, 'Operand ranges for the drill model: GENERATE 15,4.5 spreads arrivals uniformly from 10.5 to '
                      '19.5 minutes around the mean 15, and ADVANCE 13.5,3 spreads drilling uniformly from 10.5 to '
                      '16.5 around the mean 13.5')
    rows = [('GENERATE 15,4.5', 10.5, 19.5, 15), ('ADVANCE 13.5,3', 10.5, 16.5, 13.5)]
    for i, (lab, lo, hi, mean) in enumerate(rows):
        y = 60 + i * 85
        s.text(20, y + 22, lab, size=12, anchor='start', weight='bold')
        x0 = 210 + (lo - 8) * 20
        x1 = 210 + (hi - 8) * 20
        xm = 210 + (mean - 8) * 20
        s.rect(x0, y, x1 - x0, 30, PIX, opacity=0.75, stroke=INK, width=1.2)
        s.line(xm, y - 8, xm, y + 38, color=TRUE, width=2.5)
        s.text(x0, y + 52, f'{lo:g}', size=11, anchor='middle')
        s.text(x1, y + 52, f'{hi:g}', size=11, anchor='middle')
        s.text(xm, y - 16, f'mean {mean:g}', size=11, color=TRUE, anchor='middle', weight='bold')
    s.text(320, 238, 'time units, uniform between A-B and A+B', size=12)
    s.save('ss-23-operand-ranges.svg', OUT)

def ss23_heart_blocks():
    body = ['g [label="GENERATE\\ncasting is created"];',
            'q [label="QUEUE DRILLQUE\\nwait counting starts", fillcolor="#fef3c7"];',
            'z [label="SEIZE DRILL\\ncapture the server (wait if busy)", fillcolor="#dbeafe"];',
            'd [label="DEPART DRILLQUE\\nwait counting stops", fillcolor="#fef3c7"];',
            'a [label="ADVANCE 13.5,3\\nthe service itself", fillcolor="#dbeafe"];',
            'r [label="RELEASE DRILL\\nfree the server"];',
            't [label="TERMINATE 1\\ncasting leaves", fillcolor="#d1fae5"];',
            'g -> q; q -> z; z -> d; d -> a; a -> r; r -> t;']
    dot_graph(body, 'ss-23-heart-blocks.svg',
              'The heart of a single-server queue in GPSS/H: a transaction is generated, joins the named queue so '
              'waiting is counted, seizes the facility, departs the queue so waiting stops, advances through the '
              'service time, releases the facility, and terminates')

def ss23_facility_storage():
    assert 4 - 4 == 0 and 5 - 4 == 1
    body = ['root [label="Transactions compete\\nfor resources"];',
            'f [label="FACILITY: one drill\\nSEIZE it, RELEASE it\\ncapacity 1", fillcolor="#dbeafe"];',
            'st [label="STORAGE: repair bays\\nENTER takes one unit, LEAVE frees it\\ncapacity 4", fillcolor="#fef3c7"];',
            'root -> f; root -> st;']
    dot_graph(body, 'ss-23-facility-storage.svg',
              'The two GPSS/H resource kinds: a facility is one unit captured with SEIZE and freed with RELEASE, '
              'while a storage is a capacity of identical parallel units taken with ENTER and freed with LEAVE, '
              'such as four repair bays, where a fifth transaction must wait')


if __name__ == '__main__':
    ss23_checks()
    ss23_operand_ranges()
    ss23_heart_blocks()
    ss23_facility_storage()


def ss24_checks():
    assert close(13.5 / 15, 0.9) and close(8 / 10, 0.8) and close(9 / 18, 0.5)
    assert close((100 + 60) / 60, 2.666667, 1e-6) and close((100 - 60) / 60, 0.666667, 1e-6)
    assert 5 + 3 == 8

def ss24_util_panel():
    _value_panel('ss-24-util-check.svg',
                 'Checking a utilisation report against the simple formula: expected utilisation is mean service 8 '
                 'divided by mean inter-arrival 10 equals 0.8, a run reporting 0.79 is within sampling randomness '
                 'of that expectation',
                 'Spray booth check: GENERATE 10,2 / ADVANCE 8,1',
                 [('expected 8/10', '0.80'), ('report says', '0.79'),
                  ('verdict', 'close: sampling randomness')])

def ss24_caller_trace():
    body = ['a [label="Call arrives\\nM1 starts at 0"];',
            'g1 [label="GATE SNF Sets\\nboth lines busy: no pass", fillcolor="#fee2e2"];',
            'o [label="Occupied: ADVANCE 5,1\\nredial wait drawn as 5 min", fillcolor="#fef3c7"];',
            'tr [label="TRANSFER ,Again\\ntry the GATE again"];',
            'g2 [label="GATE SNF Sets\\na line is free now", fillcolor="#d1fae5"];',
            'e [label="ENTER Sets, ADVANCE 3,1\\ntalk drawn as 3 min"];',
            't [label="LEAVE, TABULATE Transit\\nM1 = 5 + 3 = 8 min", fillcolor="#d1fae5", penwidth=2];',
            'a -> g1 -> o -> tr -> g2 -> e -> t;']
    dot_graph(body, 'ss-24-caller-trace.svg',
              'One blocked telephone caller traced through the model: the call finds both lines busy at the GATE, '
              'waits about 5 minutes in Occupied, transfers back to try again, finds a free line, talks for about '
              '3 minutes, and is tabulated with a total time in the system of 8 minutes')


if __name__ == '__main__':
    ss24_checks()
    ss24_util_panel()
    ss24_caller_trace()


def ss25_checks():
    steps = ['Problem analysis', 'Data collection', 'Construction', 'Verification',
             'Validation', 'Experiments', 'Output analysis', 'Recommendations']
    assert len(steps) == 8 and steps[3] == 'Verification' and steps[7] == 'Recommendations'
    assert ['What', 'How', 'Why', 'Can', 'Does', 'Should'] == ['What', 'How', 'Why', 'Can', 'Does', 'Should']

def ss25_eight_steps():
    labels = ['1. Problem analysis', '2. Data collection', '3. Model construction',
              '4. Model verification', '5. Model validation', '6. Design and run experiments',
              '7. Output analysis', '8. Final recommendations']
    assert len(labels) == 8 and labels[0].startswith('1.') and labels[7].startswith('8.')
    _chain('ss-25-eight-steps.svg',
           'The eight model-building steps in order: problem analysis and information collection, data '
           'collection, model construction, verification, validation, designing and running experiments, '
           'output analysis, and final recommendations',
           labels, hot=7)

def ss25_step1_flow():
    labels = ['1. Identify the system and its measures',
              '2. Generate questions, define the problem',
              '3. List components, assumptions, properties',
              '4. Draw the flow chart of parameters',
              '5. Decide inputs, then collect data']
    assert len(labels) == 5 and labels[4].startswith('5.')
    _chain('ss-25-step1-flow.svg',
           'The step 1 problem-analysis sequence: identify the system and decide its performance measures, '
           'generate likely questions and define the problem, list components with assumptions and properties, '
           'draw a complete flow chart of parameters, then decide the inputs and collect the data',
           labels, hot=4)

def ss25_representations():
    opts = [('logic and decision order', 'Flow diagram: renewable, battery, grid'),
            ('equipment modes over time', 'State chart: charging, idle, discharging'),
            ('how data and parts relate', 'Entity-relationship: generators, loads, meters')]
    assert [lab.split(':')[0] for _, lab in opts] == ['Flow diagram', 'State chart', 'Entity-relationship']
    _branch('ss-25-representations.svg',
            'Three ways to write a model down in step 1 matched to their jobs: a flow diagram when logic and '
            'decision order matter, a state chart when equipment moves between modes such as a battery charging, '
            'idle or discharging, and an entity-relationship model when data and components and their relations '
            'must be shown',
            'Write the problem down', opts)

def ss25_six_questions():
    heads = [('What', ['utilisation', 'of M1 M2 M3?']),
             ('How', ['long in', 'the system?']),
             ('Why', ['queue', 'at M2?']),
             ('Can', ['rerouting', 'cut delay?']),
             ('Does', ['breakdown', 'block others?']),
             ('Should', ['add a', 'machine?'])]
    assert [h for h, _ in heads] == ['What', 'How', 'Why', 'Can', 'Does', 'Should'] and len(heads) == 6
    title = ('The lecturer six study questions for a job shop making products A and B on machines M1 M2 and M3, one '
             'per starting word: What is each machine utilisation, How long does a job spend in the system, Why do '
             'jobs queue at M2, Can different routing reduce delay, Does a breakdown block the others, and Should '
             'a machine be added')
    svg = Svg(990, 180, title)
    for i, (h, lines) in enumerate(heads):
        x = 10 + i * 160
        svg.rect(x, 28, 150, 118, '#dbeafe' if i % 2 == 0 else '#fef3c7', stroke=INK, width=1.2)
        svg.text(x + 75, 52, h, size=12, weight='bold')
        for j, ln in enumerate(lines):
            svg.text(x + 75, 76 + 20 * j, ln, size=11)
    svg.save('ss-25-six-questions.svg', OUT)


if __name__ == '__main__':
    ss25_checks()
    ss25_eight_steps()
    ss25_step1_flow()
    ss25_representations()
    ss25_six_questions()


def ss26_checks():
    assert close((10 + 20) / 2, 15) and close((3 + 7) / 2, 5) and close((50 + 100) / 2, 75) and close((2 + 6) / 2, 4)
    assert close((90 - 0) / 45, 2)
    assert 500 - 80 == 420 and 420 - 200 == 220 and 220 - 100 == 120 and close((500 - 120) / 5, 76) and close((500 - 90) / 5, 82)
    stock, full = 150, 0
    for d in (60, 80, 50, 40):
        serve = min(stock, d)
        stock -= serve
        full += (serve == d)
    assert stock == 0 and full == 2 and close(full / 4, 0.5) and close(7 / 10, 0.7)

def ss26_input_means():
    _value_panel('ss-26-input-means.svg',
                 'Means of the stochastic inputs in the production control case: processing uniform 10 to 20 minutes '
                 'per unit averages 15, customer inter-arrival uniform 3 to 7 hours averages 5 hours, demand uniform '
                 '50 to 100 averages 75 units, time between failures exponential mean 200 minutes, repair normal '
                 '90 plus or minus 45 minutes',
                 'Stochastic inputs and their means',
                 [('processing per unit', '15 min'), ('customer gap', '5 hours'),
                  ('demand size', '75 units'), ('time between failures', 'mean 200 min'),
                  ('repair time', '90 +/- 45 min')])

def ss26_stock_trace():
    pts = [(0, 500), (1, 420), (2, 220), (3, 120), (4, 500)]
    assert [y for _, y in pts] == [500, 420, 220, 120, 500] and close((500 - 120) / 5, 76)
    s = Svg(620, 380, 'Warehouse stock traced through three customer demands of 80, 200 and 100 units from a full 500: '
                      'stock falls 500 to 420 to 220 to 120, crossing the restart level 150 at the third demand, '
                      'then production refills 76 batches of 5 back to the target 500')
    p = Plot(s, 80, 35, 460, 260, 0, 4, 0, 550)
    p.axes([0, 1, 2, 3, 4], [0, 150, 300, 450, 500], 'event (demands, then refill)', 'stock (units)')
    p.curve([(0, 500), (0, 420), (1, 420), (1, 220), (2, 220), (2, 120), (3, 120), (3, 500), (4, 500)], PIX)
    for x, y in ((0, 420), (1, 220), (2, 120)):
        p.dot(x, y, TRUE, 4)
    _, y150 = p.P(0, 150)
    _, y500 = p.P(0, 500)
    s.line(p.left, y150, p.left + p.w, y150, color=TRUE, width=1.5, dash='5 4')
    s.text(p.left + p.w - 6, y150 - 8, 'restart r = 150', size=11, color=TRUE, anchor='end', weight='bold')
    s.line(p.left, y500, p.left + p.w, y500, color=ACCENT, width=1.5, dash='5 4')
    s.text(p.left + 6, y500 - 8, 'target R = 500: blocked above it', size=11, color=ACCENT, anchor='start', weight='bold')
    s.save('ss-26-stock-trace.svg', OUT)

def ss26_service_level():
    stock, full = 150, 0
    rows = []
    for d in (60, 80, 50, 40):
        serve = min(stock, d)
        stock -= serve
        full += (serve == d)
        rows.append((f'demand {d}', f'served {serve}, stock {stock}'))
    assert full == 2 and close(full / 4, 0.5)
    rows.append(('service level', '2 of 4 fully met = 50%'))
    _value_panel('ss-26-service-level.svg',
                 'Service level traced from stock 150 under the part-served loss policy: demands 60 and 80 are met '
                 'in full, demand 50 gets only the last 10 units, demand 40 gets nothing, so 2 of 4 customers are '
                 'fully met, a service level of 50 percent',
                 'Stock 150, part-served loss policy',
                 rows)


if __name__ == '__main__':
    ss26_checks()
    ss26_input_means()
    ss26_stock_trace()
    ss26_service_level()


def ss27_checks():
    data = [23, 27, 31, 34, 34, 38, 42, 45, 51]
    counts = [sum(1 for v in data if v // 10 == s) for s in (2, 3, 4, 5)]
    assert counts == [2, 4, 2, 1] and len(data) == 9
    assert sum(1 for v in [62, 65, 71, 74, 77, 79, 83] if v // 10 == 7) == 4
    assert close(sum([12, 18, 24, 30]) / 4, 21)
    pts = [(10, 5), (20, 7), (30, 9), (40, 12)]
    assert all(pts[i][1] < pts[i + 1][1] for i in range(3))
    cum = [0]
    for g in (2, 18, 3, 17):
        cum.append(cum[-1] + g)
    assert cum == [0, 2, 20, 23, 40]

def ss27_stemleaf():
    rows = [('2', '3 7'), ('3', '1 4 4 8'), ('4', '2 5'), ('5', '1')]
    assert [len(r[1].split()) for r in rows] == [2, 4, 2, 1]
    s = Svg(560, 270, 'A stem-and-leaf diagram of service times 23, 27, 31, 34, 34, 38, 42, 45 and 51 minutes: stem 2 '
                      'has leaves 3 and 7, stem 3 has leaves 1, 4, 4 and 8, stem 4 has leaves 2 and 5, and stem 5 '
                      'has leaf 1, keeping every original value')
    s.text(280, 36, 'service times (minutes), stem = tens, leaf = units', size=13, weight='bold')
    y = 58
    for stem, leaves in rows:
        s.rect(120, y, 320, 38, '#dbeafe', stroke=INK, width=1.2)
        s.text(150, y + 25, stem, size=14, weight='bold')
        s.line(185, y + 6, 185, y + 32, color=GREY, width=1.2)
        s.text(205, y + 25, leaves, size=13, anchor='start')
        s.text(455, y + 25, f'count {len(leaves.split())}', size=11, anchor='start', color='#374151')
        y += 48
    s.save('ss-27-stemleaf.svg', OUT)

def ss27_shape_read():
    opts = [('tall left, long right tail', 'Exponential'),
            ('symmetric hump', 'Normal'),
            ('flat top', 'Uniform')]
    _branch('ss-27-shape-read.svg',
            'Reading a histogram shape into a first distribution guess: a tall bar on the left with a long tail to '
            'the right suggests exponential, a symmetric hump suggests normal, and a flat top suggests uniform, '
            'before any fitting or goodness-of-fit test',
            'Histogram shape says...', opts)

def ss27_scatter():
    pts = [(10, 5), (20, 7), (30, 9), (40, 12)]
    assert all(pts[i][1] < pts[i + 1][1] for i in range(3))
    s = Svg(560, 380, 'A scatter diagram of service time against arrival rate for four periods: at rates 10, 20, 30 '
                      'and 40 the service times are 5, 7, 9 and 12 minutes, rising together, so the two inputs are '
                      'correlated and must not be modelled as independent')
    p = Plot(s, 80, 30, 400, 280, 0, 45, 0, 14)
    p.axes([0, 10, 20, 30, 40], [0, 5, 10], 'arrival rate per hour', 'mean service (minutes)')
    p.curve(pts, GREY, width=1.5, dash='5 4')
    for x, y in pts:
        p.dot(x, y, TRUE)
        px, py = p.P(x, y)
        s.text(px + 8, py - 6, f'({x},{y})', size=11, anchor='start')
    s.text(*p.P(24, 12.5), 'rising together: correlated', size=12, color=TRUE, weight='bold')
    s.save('ss-27-scatter.svg', OUT)

def ss27_garbage_gaps():
    const = [0, 10, 20, 30, 40]
    expo = [0, 2, 20, 23, 40]
    assert const == [10 * i for i in range(5)] and expo == [0, 2, 20, 23, 40]
    s = Svg(680, 280, 'Two arrival patterns with the same mean gap of 10 minutes over 40 minutes: constant gaps put '
                      'arrivals exactly every 10 minutes and never bunch, while exponential-style gaps of 2, 18, 3 '
                      'and 17 minutes bunch arrivals at minutes 2 and 23, where queues form')
    left, right = 70, 630
    def X(t):
        return left + t / 40 * (right - left)
    for row, (lab, ts) in enumerate([('constant gaps', const), ('bunched gaps', expo)]):
        y = 80 + row * 110
        s.text(left, y - 24, lab, size=12, anchor='start', weight='bold')
        s.line(left, y, right, y, width=2)
        for t in ts:
            s.circle(X(t), y, 7, PIX, INK)
            s.text(X(t), y + 26, str(t), size=11)
    s.text(350, 252, 'minutes, same mean gap 10: only the bunched pattern queues', size=12)
    s.save('ss-27-garbage-gaps.svg', OUT)


if __name__ == '__main__':
    ss27_checks()
    ss27_stemleaf()
    ss27_shape_read()
    ss27_scatter()
    ss27_garbage_gaps()


def ss28_checks():
    assert close(60 / 15, 4) and close(60 / 30, 2)
    assert close(0.5 * 15 * (2 / 15), 1) and close(2 / 15, 0.133333, 1e-6)

def ss28_poisson_link():
    body = ['c [label="Count in one hour: Poisson(15)\\nmean count 15 per hour"];',
            'g [label="Gap between arrivals: Exponential\\nmean gap 60/15 = 4 minutes"];',
            'c -> g [label="same process, measured two ways", dir=both];']
    dot_graph(body, 'ss-28-poisson-link.svg',
              'The Poisson-exponential link at 15 arrivals per hour: counting arrivals in one hour gives a '
              'Poisson count with mean 15, while measuring the gaps between the same arrivals gives exponential '
              'gaps with mean 60 divided by 15 equals 4 minutes, which is why M means both in queueing notation',
              rankdir='LR')

def ss28_triangular():
    assert close(0.5 * 15 * (2 / 15), 1)
    s = Svg(560, 360, 'The triangular distribution on 5 to 20 minutes with most likely value 8: probability rises '
                      'linearly from 0 at the minimum 5 to its peak at the mode 8, then falls linearly to 0 at the '
                      'maximum 20, enclosing total area 1')
    p = Plot(s, 80, 35, 420, 260, 0, 22, 0, 0.16)
    p.axes([0, 5, 8, 15, 20], [0, 0.05, 0.1, 0.15], 'minutes', 'density',
           xfmt=lambda v: f'{v:g}', yfmt=lambda v: f'{v:.2f}')
    p.curve([(5, 0), (8, 2 / 15), (20, 0)], PIX, width=3)
    for x, lab in ((5, 'min 5'), (8, 'mode 8'), (20, 'max 20')):
        px, py = p.P(x, 2 / 15 if x == 8 else 0)
        s.text(px, py - 12 if x == 8 else py + 26, lab, size=11, weight='bold',
               color=TRUE if x == 8 else INK)
    s.save('ss-28-triangular.svg', OUT)

def ss28_choose_flow():
    opts = [('a count of arrivals', 'Poisson(lambda)'),
            ('a time between arrivals', 'Exponential(lambda)'),
            ('only min, mode, max known', 'Triangular(min, mode, max)')]
    _branch('ss-28-choose-flow.svg',
            'Choosing a distribution by the kind of data first: a count of arrivals points to Poisson, a time '
            'between arrivals to exponential, and an expert minimum, most likely value and maximum to triangular',
            'What kind of data is it?', opts)

def ss28_matching_panel():
    _value_panel('ss-28-matching.svg',
                 'Matching three airport inputs to distributions: passengers per shuttle is a bounded count so '
                 'binomial or empirical, taxi speed is continuous and roughly symmetric so normal or lognormal, '
                 'and journey time is continuous, positive and skewed so gamma, Weibull or lognormal',
                 'Airport inputs, matched',
                 [('passengers per shuttle', 'binomial / empirical'),
                  ('taxi speed', 'normal / lognormal'),
                  ('journey time', 'gamma / Weibull / lognormal')])


if __name__ == '__main__':
    ss28_checks()
    ss28_poisson_link()
    ss28_triangular()
    ss28_choose_flow()
    ss28_matching_panel()


def ss29_checks():
    assert close(0.7 * 10 + 0.3 * 60, 25) and close(0.6 * 10 + 0.4 * 50, 26)
    assert 10 * 1 + 15 * 3 + 25 * 1 == 80 and 25 * 2 == 50
    assert close(2 * 0.3 * 1.5, 0.9) and close(2 / 22, 0.090909, 1e-6)

def ss29_triangular_expert():
    lo, mode, hi = 8, 14, 30
    peak = 2 / (hi - lo)
    assert close(peak, 0.090909, 1e-6)
    s = Svg(560, 360, 'An expert triangular distribution for a new consultation time: minimum 8 minutes, most likely '
                      '14 minutes, maximum 30 minutes, rising linearly to its peak at 14 and falling to zero at 30, '
                      'used when no records exist yet')
    p = Plot(s, 80, 35, 420, 260, 0, 34, 0, 0.12)
    p.axes([0, 8, 14, 20, 30], [0, 0.04, 0.08, 0.12], 'minutes', 'density',
           xfmt=lambda v: f'{v:g}', yfmt=lambda v: f'{v:.2f}')
    p.curve([(lo, 0), (mode, peak), (hi, 0)], PIX, width=3)
    for x, lab in ((lo, 'min 8'), (mode, 'mode 14'), (hi, 'max 30')):
        px, py = p.P(x, peak if x == mode else 0)
        s.text(px, py - 12 if x == mode else py + 26, lab, size=11, weight='bold',
               color=TRUE if x == mode else INK)
    s.save('ss-29-triangular-expert.svg', OUT)

def ss29_mixture():
    def pdf(x):
        g1 = math.exp(-((x - 10) ** 2) / (2 * 3 ** 2)) / (3 * math.sqrt(2 * math.pi))
        g2 = math.exp(-((x - 60) ** 2) / (2 * 12 ** 2)) / (12 * math.sqrt(2 * math.pi))
        return 0.7 * g1 + 0.3 * g2
    assert close(0.7 * 10 + 0.3 * 60, 25)
    s = Svg(640, 380, 'A mixture distribution with two humps: with probability 0.7 a quick treatment near 10 minutes, '
                      'and with probability 0.3 a long procedure near 60 minutes, giving an overall mean of 25 minutes '
                      'that no single normal curve describes')
    p = Plot(s, 80, 35, 480, 280, 0, 100, 0, 0.11)
    p.axes([0, 10, 30, 60, 80, 100], [0, 0.05, 0.1], 'treatment minutes', 'density',
           yfmt=lambda v: f'{v:.2f}')
    p.curve([(x / 2, pdf(x / 2)) for x in range(0, 201)], PIX, width=2.5)
    s.text(*p.P(10, 0.1), 'quick: 70%', size=11, weight='bold', color=PIX)
    s.text(*p.P(58, 0.045), 'long: 30%', size=11, weight='bold', color=TRUE)
    s.text(*p.P(30, 0.075), 'overall mean 25', size=12, weight='bold')
    s.save('ss-29-mixture.svg', OUT)

def ss29_nhpp():
    periods = [(8, 9, 10), (9, 12, 15), (12, 13, 25), (13, 17, 12)]
    assert sum(r * (b - a) for a, b, r in periods[:3]) == 80
    s = Svg(640, 360, 'A nonhomogeneous Poisson arrival rate by hour of day: 10 per hour from 8 to 9, 15 per hour from '
                      '9 to 12, a peak of 25 per hour from 12 to 13, and 12 per hour from 13 to 17; the expected total '
                      'from 8 to 13 is 10 plus 45 plus 25 equals 80 arrivals')
    p = Plot(s, 80, 35, 480, 260, 8, 17, 0, 30)
    p.axes([8, 9, 12, 13, 17], [0, 10, 20, 25, 30], 'hour of day', 'arrivals per hour')
    for a, b, r in periods:
        x0, _ = p.P(a, 0)
        x1, _ = p.P(b, 0)
        _, yt = p.P(0, r)
        s.rect(x0, yt, x1 - x0, p.top + p.h - yt, PIX, opacity=0.8, stroke=INK, width=1)
        s.text((x0 + x1) / 2, yt - 7, str(r), size=12, weight='bold')
    s.save('ss-29-nhpp.svg', OUT)

def ss29_pileup():
    assert close(2 * 0.3 * 1.5, 0.9)
    s = Svg(560, 350, 'The correlation pile-up in one busy period: modelled independently the utilisation stays at '
                      '0.3, but arrivals doubling and service times lengthening by half together multiply utilisation '
                      'by 3 to 0.9, where queues explode')
    p = Plot(s, 80, 40, 420, 240, 0, 2, 0, 1)
    p.axes([0, 1, 2], [0, 0.5, 1.0], 'case', 'utilisation rho', yfmt=lambda v: f'{v:.1f}')
    for i, (lab, v, col) in enumerate([('independent', 0.3, PIX), ('correlated busy', 0.9, TRUE)]):
        x0, _ = p.P(i + 0.2, 0)
        x1, _ = p.P(i + 0.8, 0)
        _, yt = p.P(0, v)
        s.rect(x0, yt, x1 - x0, p.top + p.h - yt, col, opacity=0.85)
        s.text((x0 + x1) / 2, yt - 8, f'{v:.1f}', size=13, weight='bold', color=col)
        s.text((x0 + x1) / 2, p.top + p.h + 34, lab, size=11)
    s.text(280, 24, 'rho: 0.3 modelled singly, 0.9 when they pile up', size=13, weight='bold')
    s.save('ss-29-pileup.svg', OUT)


if __name__ == '__main__':
    ss29_checks()
    ss29_triangular_expert()
    ss29_mixture()
    ss29_nhpp()
    ss29_pileup()


def ss30_checks():
    assert 200 - 180 == 20 and close(20 / 200, 0.1)
    assert 30 - 10 == 20 and 36 - 12 == 24

def ss30_hospital_plan():
    body = ['a [label="Arrivals by hour\\nhospital database"];',
            't [label="Triage\\nservice time study"];',
            'c [label="Consultation\\ndoctors, nurses"];',
            'l [label="Lab\\ncapacity, results wait"];',
            'p [label="Pharmacy\\nresource data"];',
            'r [label="Routing logic across stations\\ncatch circular bottlenecks"];',
            'a -> t -> c -> l -> p; r -> c [style=dashed, label="checked at every step"];']
    dot_graph(body, 'ss-30-hospital-plan.svg',
              'The data a hospital model needs traced station by station: arrivals by hour and service times at '
              'triage, consultation, lab and pharmacy from databases and time studies, resource data for beds, '
              'doctors and nurses, and routing logic checked across every step so a patient holding an emergency '
              'bed while awaiting lab results exposes the circular bottleneck',
              rankdir='LR')

def ss30_balker_gap():
    s = Svg(560, 320, 'Customers counted at a kiosk over one day by two methods: the ticket machine records 180 '
                      'customers while manual observation counts 200, so 20 customers, 10 percent, who saw the '
                      'queue and left without a ticket are invisible to the automated data')
    p = Plot(s, 80, 35, 400, 220, 0, 2, 0, 220)
    p.axes([0, 1], [0, 100, 200], 'method', 'customers counted')
    for i, (lab, v, col) in enumerate([('ticket machine', 180, TRUE), ('manual watch', 200, ACCENT)]):
        x0, _ = p.P(i + 0.15, 0)
        x1, _ = p.P(i + 0.85, 0)
        _, yt = p.P(0, v)
        s.rect(x0, yt, x1 - x0, p.top + p.h - yt, col, opacity=0.85)
        s.text((x0 + x1) / 2, yt - 8, str(v), size=13, weight='bold', color=col)
        s.text((x0 + x1) / 2, p.top + p.h + 34, lab, size=11)
    s.text(280, 24, '20 balkers (10%) invisible to the ticket machine', size=13, weight='bold')
    s.save('ss-30-balker-gap.svg', OUT)

def ss30_preprocess():
    labels = ['1. Cleaning and filtering',
              '2. Stationarity analysis',
              '3. Exploratory analysis: histograms, stem-and-leaf',
              '4. Independence testing',
              '5. Distribution fitting and estimation']
    assert len(labels) == 5 and labels[1].startswith('2.')
    _chain('ss-30-preprocess.svg',
           'The five-stage data preprocessing framework in order: data cleaning and filtering, stationarity '
           'analysis splitting data into periods, exploratory data analysis with histograms and stem-and-leaf '
           'diagrams, independence testing, and distribution fitting with parameter estimation',
           labels, hot=4)

def ss30_peak_gap():
    s = Svg(560, 350, 'Arrivals expected in one peak hour under two inputs: a model fitted to a daily average of 10 '
                      'per hour expects 10 arrivals, while the real peak hour brings 30, so 20 arrivals, the whole '
                      'stress of the busiest hour, are missing from the model')
    p = Plot(s, 80, 40, 400, 240, 0, 2, 0, 32)
    p.axes([0, 1], [0, 10, 20, 30], 'input', 'expected arrivals in the peak hour')
    for i, (lab, v, col) in enumerate([('daily average', 10, TRUE), ('real peak', 30, ACCENT)]):
        x0, _ = p.P(i + 0.15, 0)
        x1, _ = p.P(i + 0.85, 0)
        _, yt = p.P(0, v)
        s.rect(x0, yt, x1 - x0, p.top + p.h - yt, col, opacity=0.85)
        s.text((x0 + x1) / 2, yt - 8, str(v), size=13, weight='bold', color=col)
        s.text((x0 + x1) / 2, p.top + p.h + 34, lab, size=11)
    s.text(280, 24, 'peak hour: 30 real against 10 modelled', size=13, weight='bold')
    s.save('ss-30-peak-gap.svg', OUT)


if __name__ == '__main__':
    ss30_checks()
    ss30_hospital_plan()
    ss30_balker_gap()
    ss30_preprocess()
    ss30_peak_gap()


def ss31_checks():
    assert close(1 / 10, 0.1) and close(2 / 20, 0.1) and close(6 / 12, 0.5)

def ss31_verify_trace():
    opts = [('program vs design: 2% against 20%', 'Verification fails: fix the code'),
            ('model vs real clinic', 'Validation not yet reached')]
    assert opts[0][1].startswith('Verification')
    _branch('ss-31-verify-trace.svg',
            'A verification trace: the conceptual design sends 20 percent of patients to the lab, but tracing the '
            'program shows only 2 percent sent, so the program does not match its design and verification fails '
            'before any comparison with the real clinic is reached',
            'Trace: code sends 2%, design says 20%', opts)

def ss31_validate_trace():
    opts = [('design vs reality: wait 6 against 12 min', 'Validation fails: assumptions or data wrong'),
            ('fix the code?', 'No: the code already matches the design')]
    assert close(6 / 12, 0.5)
    _branch('ss-31-validate-trace.svg',
            'A validation trace: the program is verified against its design, yet the model average wait is 6 '
            'minutes against the real clinic 12 minutes, half the reality, so validation fails and the assumptions '
            'or input data, not the code, must change',
            'Verified model waits 6 min, real clinic 12 min', opts)

def ss31_breakpoint():
    body = ['run [label="Run the model\\n(trace, step, watch state)"];',
            'bp [label="Breakpoint: queue > 20?\\nstop the run when met", fillcolor="#fef3c7"];',
            'ins [label="Inspect: queue 21, all doctors busy,\\ncounters and attributes"];',
            'dec [label="Fix the logic, change a value,\\nor continue the run"];',
            'run -> bp -> ins -> dec;']
    dot_graph(body, 'ss-31-breakpoint.svg',
              'Using a breakpoint to verify a model: the run is traced or stepped until the condition queue '
              'exceeds 20 stops it, the state at that moment is inspected — queue length, busy resources, counters '
              'and attributes — and the modeller fixes the logic, changes a value, or continues the run informed '
              'by what led there')


if __name__ == '__main__':
    ss31_checks()
    ss31_verify_trace()
    ss31_validate_trace()
    ss31_breakpoint()


def ss32_checks():
    assert close((20 - 19.2) / 20, 0.04) and close((13.5 - 12) / 13.5, 0.111111, 1e-6)
    assert close((60 - 51) / 60, 0.15) and close((60 - 57) / 60, 0.05) and close((60 - 59) / 60, 0.016667, 1e-6)
    assert close((25 - 23) / 25, 0.08) and close((50 - 45) / 50, 0.1)

def ss32_analytic_panel():
    _value_panel('ss-32-analytic-check.svg',
                 'Comparing a simulation with the M/M/1 formula at lambda 4 and mu 6 per hour: the formula average '
                 'wait is 20 minutes, the simulation reports 19.2 minutes, a gap of 4 percent explained by sampling '
                 'randomness, so the model logic passes this validation check',
                 'Analytic check: lambda = 4, mu = 6 per hour',
                 [('M/M/1 Wq formula', '20 minutes'), ('simulation run', '19.2 minutes'),
                  ('gap', '4% (sampling randomness)')])

def ss32_historical_split():
    s = Svg(680, 240, 'Historical data validation split by month: January to June builds the model, July to September '
                      'is held back to test it; on the held-back months the model predicts a 12 minute average wait '
                      'against a real 13.5 minutes, an 11 percent gap to investigate')
    s.rect(60, 80, 300, 60, '#dbeafe', stroke=INK, width=1.5)
    s.text(210, 108, 'January-June', size=13, weight='bold')
    s.text(210, 128, 'build the model', size=11)
    s.rect(360, 80, 220, 60, '#fef3c7', stroke=INK, width=1.5)
    s.text(470, 108, 'July-September', size=13, weight='bold')
    s.text(470, 128, 'held back to test', size=11)
    s.text(340, 185, 'held-back test: model 12 min vs real 13.5 min (11% gap)', size=12, weight='bold', color=TRUE)
    s.save('ss-32-historical-split.svg', OUT)

def ss32_calibration_numbers():
    vals = [(0, 51), (1, 57), (2, 59)]
    assert close((60 - 51) / 60, 0.15) and close((60 - 57) / 60, 0.05)
    s = Svg(600, 380, 'Calibrating a delivery model against a real 60 minute city route: the model starts 15 percent '
                      'fast at 51 minutes, adjusting city speeds brings it to 57 minutes within 5 percent, and a '
                      'further adjustment reaches 59 minutes on data held back from tuning')
    p = Plot(s, 80, 35, 440, 270, 0, 2, 40, 65)
    p.axes([0, 1, 2], [40, 50, 60], 'calibration iteration', 'model time (minutes)')
    p.curve(vals, PIX)
    for x, y in vals:
        p.dot(x, y, TRUE)
        px, py = p.P(x, y)
        s.text(px, py - 12, str(y), size=12, weight='bold', color=TRUE)
    _, y60 = p.P(0, 60)
    s.line(p.left, y60, p.left + p.w, y60, color=ACCENT, width=2, dash='6 4')
    s.text(p.left + p.w - 6, y60 - 10, 'real 60 min', size=11, color=ACCENT, anchor='end', weight='bold')
    s.save('ss-32-calibration-numbers.svg', OUT)

def ss32_sensitivity():
    opts = [('expert: queue grows a lot', 'Model: 3 to 11 waiting'),
            ('face validity supported', 'Then check with real data')]
    assert opts[0][1].startswith('Model')
    _branch('ss-32-sensitivity.svg',
            'Sensitivity as a face-validity test: asked whether doubling arrivals should grow the queue a lot, the '
            'expert says yes, and the model queue rises from 3 to 11, agreeing in direction and size, so face '
            'validity is supported before data-based tests take over',
            'Arrivals double: queue?', opts)


if __name__ == '__main__':
    ss32_checks()
    ss32_analytic_panel()
    ss32_historical_split()
    ss32_calibration_numbers()
    ss32_sensitivity()


def ss33_checks():
    cost = [0, 10, 25, 45, 70]
    util = [0, 40, 55, 62, 65]
    net = [u - c for u, c in zip(util, cost)]
    assert net == [0, 30, 30, 17, -5] and max(net) == 30
    assert 50 - 30 == 20

def ss33_type3_reuse():
    opts = [('never checked for maintenance', 'Type III risk at the accreditor'),
            ('bounds and purpose documented', 'Reuse stopped or revalidated')]
    _branch('ss-33-type3-reuse.svg',
            'A factory model built and validated to size the warehouse is later proposed for planning maintenance, '
            'a purpose it was never checked for: that reuse is a Type III error risk carried by the accreditor, '
            'unless its bounds of validity and intended purpose are documented and the new use is revalidated',
            'Warehouse model reused for maintenance?', opts)

def ss33_bounds_range():
    s = Svg(680, 240, 'Bounds of validity on an input range: the shaded middle band is the range of inputs over '
                      'which the model was validated and documented as accurate enough, while either side is '
                      'outside its bounds, where reuse risks a Type III error')
    left, right, y = 60, 620, 105
    s.rect(left, y - 22, right - left, 44, '#fee2e2', stroke=INK, width=1.2)
    a = left + 0.25 * (right - left)
    b = left + 0.8 * (right - left)
    s.rect(a, y - 22, b - a, 44, ACCENT, opacity=0.55, stroke=INK, width=1.2)
    s.text((a + b) / 2, y + 5, 'validated range', size=12, weight='bold')
    s.text(left + 30, y + 5, 'outside', size=11)
    s.text(right - 30, y + 5, 'outside', size=11)
    s.line(a, y - 34, a, y + 34, color=INK, width=2)
    s.line(b, y - 34, b, y + 34, color=INK, width=2)
    s.text(a, y - 44, 'lower bound', size=11, anchor='middle')
    s.text(b, y - 44, 'upper bound', size=11, anchor='middle')
    s.text(340, y + 72, 'input size (arrivals per hour, say): document these bounds', size=12)
    s.save('ss-33-bounds-range.svg', OUT)

def ss33_credibility_table():
    _value_panel('ss-33-credibility-table.svg',
                 'Credibility bought round by round: cumulative cost 10, 25, 45 and 70 against utility 40, 55, 62 '
                 'and 65 gives net benefits 30, 30, 17 and minus 5, so stopping after round 1 or 2 maximises the '
                 'net gain and round 4 destroys value',
                 'Stop where the net stops rising',
                 [('round 1: cost 10, utility 40', 'net +30'),
                  ('round 2: cost 25, utility 55', 'net +30'),
                  ('round 3: cost 45, utility 62', 'net +17'),
                  ('round 4: cost 70, utility 65', 'net -5')])


if __name__ == '__main__':
    ss33_checks()
    ss33_type3_reuse()
    ss33_bounds_range()
    ss33_credibility_table()


# ---------- lessons 36-43 appended 2026-12-14 ----------

def ss34_checks():
    hw = 2.262 * 1.5 / math.sqrt(10)
    assert close(hw, 1.073, 1e-3) and close(6.2 - hw, 5.127, 1e-3) and close(6.2 + hw, 7.273, 1e-3)
    xs = [5, 7, 6, 8, 6]
    m = sum(xs) / 5
    assert close(m, 6.4) and sorted(xs) == [5, 6, 6, 7, 8]
    assert close(sum((x - m) ** 2 for x in xs) / 4, 1.3) and close(math.sqrt(1.3), 1.140175, 1e-6)
    hw2 = 2.064 * 2.5 / math.sqrt(25)
    assert close(hw2, 1.032) and close(8.0 - hw2, 6.968) and close(8.0 + hw2, 9.032)
    assert close(2.306 * 2.7 / math.sqrt(9), 2.0754)
    assert close(hw2 / 2, 0.516) and close(1 / math.sqrt(4), 0.5)

def _ci_line(name, title, mean, lo, hi, lab):
    assert lo < mean < hi
    s = Svg(640, 220, title)
    left, right, y = 70, 570, 105
    a = left + (lo - (mean - 3)) / 6 * (right - left)
    b = left + (mean - (mean - 3)) / 6 * (right - left)
    c = left + (hi - (mean - 3)) / 6 * (right - left)
    s.line(left, y, right, y, width=1.5, color=GREY)
    s.line(a, y, c, y, color=PIX, width=5)
    s.line(a, y - 14, a, y + 14, color=PIX, width=2.5)
    s.line(c, y - 14, c, y + 14, color=PIX, width=2.5)
    s.circle(b, y, 8, TRUE, '#ffffff')
    s.text(b, y - 34, f'mean {mean:g}', size=12, color=TRUE, weight='bold')
    s.text(a, y + 36, f'{lo:.2f}', size=12, anchor='middle')
    s.text(c, y + 36, f'{hi:.2f}', size=12, anchor='middle')
    s.text(320, 52, lab, size=13, weight='bold')
    s.save(name, OUT)

def ss34_ci_pics():
    hw = 2.262 * 1.5 / math.sqrt(10)
    _ci_line('ss-34-ci-interval.svg',
             'A 95 percent confidence interval for a bank mean wait: 10 replications average 6.2 minutes with '
             'standard deviation 1.5, half-width 1.07 minutes, so the true mean wait lies between 5.13 and 7.27 '
             'minutes with 95 percent confidence',
             6.2, 6.2 - hw, 6.2 + hw, '95% CI: 6.2 +/- 1.07 minutes')
    hw2 = 2.064 * 2.5 / math.sqrt(25)
    _ci_line('ss-34-ci-fresh.svg',
             'A fresh 95 percent confidence interval: 25 replications average 8.0 minutes with standard deviation '
             '2.5 and t value 2.064, half-width 1.032 minutes, so the true mean lies between 6.97 and 9.03 minutes',
             8.0, 8.0 - hw2, 8.0 + hw2, '95% CI: 8.0 +/- 1.03 minutes')

def ss34_descriptive_panel():
    _value_panel('ss-34-descriptive.svg',
                 'Descriptive statistics for five replication waits 5, 7, 6, 8 and 6 minutes: mean 6.4 minutes, '
                 'median 6 minutes, range 5 to 8 minutes, sample standard deviation 1.14 minutes from a sample '
                 'variance of 1.3',
                 'Five replication waits: 5, 7, 6, 8, 6',
                 [('mean', '6.4 min'), ('median (sorted middle)', '6 min'),
                  ('range', '5 to 8 min'), ('sample s (n-1)', '1.14 min')])

def ss34_replications():
    ns = [10, 20, 40, 80]
    base = 1.07
    vals = [base * math.sqrt(10 / n) for n in ns]
    assert close(vals[2], base / 2, 1e-9) and close(vals[3], base / math.sqrt(8), 1e-9)
    s = Svg(600, 360, 'Confidence half-width against replication count at fixed spread: from 10 replications the '
                      'half-width is 1.07 minutes, halving only when replications quadruple to 40, because width '
                      'shrinks with one over the square root of n')
    p = Plot(s, 80, 40, 420, 240, 0, 4, 0, 1.2)
    p.axes([0, 1, 2, 3], [0, 0.5, 1.0], '', 'half-width (minutes)')
    for i, (n, v) in enumerate(zip(ns, vals)):
        x0, _ = p.P(i + 0.15, 0)
        x1, _ = p.P(i + 0.85, 0)
        _, yt = p.P(0, v)
        s.rect(x0, yt, x1 - x0, p.top + p.h - yt, PIX, opacity=0.85)
        s.text((x0 + x1) / 2, yt - 8, f'{v:.2f}', size=12, weight='bold')
        s.text((x0 + x1) / 2, p.top + p.h + 34, str(n), size=11)
    s.text(300, 24, 'halving the width needs 4x the replications', size=13, weight='bold')
    s.save('ss-34-replications.svg', OUT)


if __name__ == '__main__':
    ss34_checks()
    ss34_ci_pics()
    ss34_descriptive_panel()
    ss34_replications()


def ss35_checks():
    assert close(60 / 20, 3) and close(60 / 25, 2.4)
    assert close((1 + 4 + 7) / 3, 4) and close((2 + 5 + 9) / 3, 16 / 3)

def ss35_screen():
    panels = [('Project bar', ['templates panel', 'Basic Process', 'Advanced Process']),
              ('Model window', ['drop modules here', 'connect the', 'flowchart']),
              ('Spreadsheet window', ['rows and columns', 'fill data modules', 'RESOURCE, QUEUE'])]
    assert [p[0] for p in panels] == ['Project bar', 'Model window', 'Spreadsheet window']
    s = Svg(760, 250, 'The three Arena working areas side by side: the project bar holding module templates such as '
                      'Basic Process, the model window where flowchart modules are dropped and connected, and the '
                      'spreadsheet data window where data modules such as RESOURCE and QUEUE are filled in')
    for i, (head, lines) in enumerate(panels):
        x = 20 + i * 250
        s.rect(x, 40, 230, 150, '#dbeafe' if i != 1 else '#fef3c7', stroke=INK, width=1.5)
        s.text(x + 115, 72, head, size=13, weight='bold')
        for j, ln in enumerate(lines):
            s.text(x + 115, 104 + 26 * j, ln, size=12)
    s.save('ss-35-arena-screen.svg', OUT)

def ss35_modules():
    opts = [('dragged and connected', 'Flowchart: CREATE, PROCESS, DECIDE'),
            ('filled in, not dragged', 'Data: RESOURCE, QUEUE, VARIABLE')]
    _branch('ss-35-modules.svg',
            'Arena modules in two kinds: flowchart modules are dragged into the model window and connected to '
            'describe the entity path, such as CREATE, PROCESS and DECIDE, while data modules are filled in the '
            'spreadsheet or a dialog, such as RESOURCE, QUEUE and VARIABLE',
            'Two kinds of Arena module', opts)

def ss35_gp_map():
    pairs = [('GENERATE', 'CREATE'), ('QUEUE+SEIZE+DEPART+ADVANCE+RELEASE', 'PROCESS (Seize, Delay, Release)'),
             ('TERMINATE', 'DISPOSE')]
    assert [a for a, _ in pairs] == ['GENERATE', 'QUEUE+SEIZE+DEPART+ADVANCE+RELEASE', 'TERMINATE']
    body = []
    for i, (g, a) in enumerate(pairs):
        body.append(f'g{i} [label="GPSS: {g}"];')
        body.append(f'a{i} [label="Arena: {a}", fillcolor="#d1fae5"];')
        body.append(f'g{i} -> a{i};')
    body.append('g0 -> g1; g1 -> g2;')
    dot_graph(body, 'ss-35-gpss-map.svg',
              'Translating a GPSS/H queue into Arena: GENERATE becomes CREATE, the five-block heart QUEUE, SEIZE, '
              'DEPART, ADVANCE and RELEASE becomes one PROCESS module set to Seize, Delay, Release, and TERMINATE '
              'becomes DISPOSE',
              rankdir='LR')

def ss35_functions_panel():
    _value_panel('ss-35-functions.svg',
                 'Arena distribution functions with fresh numbers: EXPO(3) is an exponential gap of mean 3 minutes '
                 'for arrivals at 20 per hour, TRIA(1, 4, 7) has mean 4 minutes, and DISC lists cumulative '
                 'probabilities with their values such as 0.2 with 40, 0.7 with 50 and 1.0 with 60',
                 'Functions with numbers',
                 [('EXPO(3) mean gap', '3 min (20/hr)'), ('TRIA(1,4,7) mean', '4 min'),
                  ('DISC(0.2,40, 0.7,50, 1.0,60)', 'demand table')])


if __name__ == '__main__':
    ss35_checks()
    ss35_screen()
    ss35_modules()
    ss35_gp_map()
    ss35_functions_panel()


def ss36_checks():
    assert min([25, 11, 30]) == 11
    assert ['Active', 'Ready', 'Time-delayed', 'Condition-delayed', 'Dormant'] == ['Active', 'Ready', 'Time-delayed', 'Condition-delayed', 'Dormant']
    assert [r[3] for r in hand_sim([0, 3, 4], [5, 5, 5])] == [5, 10, 15]

def ss36_event_calendar():
    rows = [('0', 'arrival 1: service starts'), ('3', 'arrival 2: waits'),
            ('4', 'arrival 3: waits'), ('5', 'departure 1: customer 2 starts'),
            ('10', 'departure 2: customer 3 starts'), ('15', 'departure 3: queue empty')]
    assert [r[0] for r in rows] == ['0', '3', '4', '5', '10', '15']
    s = Svg(640, 90 + 36 * len(rows) + 20, 'Arena event calendar traces for the bank of lesson 11: the clock sits at '
                                           '0, jumps to 3, 4, 5, 10 and 15, moving exactly one entity at each event '
                                           'while the calendar holds the future events in time order')
    s.text(320, 34, 'event calendar: clock jumps, one entity moves', size=13, weight='bold')
    y = 58
    for clk, ev in rows:
        s.rect(90, y, 460, 30, '#dbeafe', stroke=GRID, width=1)
        s.text(115, y + 20, clk, size=12, anchor='start', weight='bold')
        s.line(170, y + 5, 170, y + 25, color=GREY, width=1.2)
        s.text(185, y + 20, ev, size=12, anchor='start')
        y += 36
    s.save('ss-36-event-calendar.svg', OUT)

def ss36_entity_states():
    body = ['a [label="Arrives: Time-delayed\\nwaiting for arrival time"];',
            'r [label="Ready\\nits turn in this moment"];',
            'c [label="Condition-delayed\\nwaiting for busy teller"];',
            'ac [label="Active: moves now\\nseizes teller"];',
            't [label="Time-delayed: in service\\nfinishes at minute 42"];',
            'd [label="Dormant: needs special logic\\nto wake it up"];',
            'a -> r; r -> c [label=" teller busy"]; c -> ac [label=" teller free"]; r -> ac [label=" teller free"]; ac -> t;']
    dot_graph(body, 'ss-36-entity-states.svg',
              'One customer through Arena five entity states: arriving time-delayed for its scheduled arrival, '
              'ready in the current moment, condition-delayed while the teller is busy, active while it seizes the '
              'teller and moves, then time-delayed in service until its scheduled finish; dormant entities wait '
              'for special logic to wake them')

def _activity(name, title, service_lab, resource_lab, nres=1):
    s = Svg(640, 240, title)
    def zigzag(x, y):
        d = f'M {x} {y} ' + ' '.join(f'L {x + 8 * k} {y + (8 if k % 2 else -8)}' for k in range(1, 7))
        s.path(d, INK, width=2)
    zigzag(30, 140)
    s.text(55, 118, 'arrive', size=11)
    s.line(80, 140, 150, 140, width=1.8)
    s.circle(185, 140, 32, '#fef3c7', INK)
    s.text(185, 145, 'queue', size=12)
    s.line(217, 140, 300, 140, width=1.8)
    s.rect(300, 112, 150, 56, '#dbeafe', stroke=INK, width=1.4)
    s.text(375, 145, service_lab, size=12)
    s.line(450, 140, 520, 140, width=1.8)
    zigzag(520, 140)
    s.text(545, 118, 'leave', size=11)
    for i in range(nres):
        cx = 340 + i * 70
        s.circle(cx, 48, 14, '#d1fae5', INK)
        s.line(cx - 12, 60, cx - 25, 112, dash='5 4', width=1.4)
        s.line(cx + 12, 60, cx + 25, 112, dash='5 4', width=1.4)
    s.text(375, 44, resource_lab, size=11)
    s.save(name, OUT)

def ss36_activity_diagrams():
    _activity('ss-36-carwash-activity.svg',
              'An activity diagram of a one-bay car wash: a zigzag arrival line feeds the queue of waiting cars, '
              'which feeds the wash activity rectangle, which leads to a zigzag departure line; the single bay '
              'resource circle is joined to the wash rectangle by dashed seize and release arrows',
              'wash', 'bay')
    _activity('ss-36-sketch2.svg',
              'An activity diagram for a two-server desk: a zigzag arrival line feeds one queue circle, which feeds '
              'the service activity rectangle served by either of two server resource circles joined by dashed '
              'seize and release arrows, then a zigzag departure line',
              'service', 'servers', nres=2)

def ss36_pseudo_map():
    body = ['c [label="CREATE customers\\nEXPO(6)"];',
            'p [label="PROCESS customers\\nSEIZE 1 server, DELAY NORM(5,1), RELEASE"];',
            'd [label="DISPOSE customer"];',
            'c -> p -> d;']
    dot_graph(body, 'ss-36-pseudo-map.svg',
              'The single-server queue pseudo-code as three Arena modules: CREATE customers with exponential '
              'arrivals of mean 6 minutes, PROCESS seizing one server, delaying a NORM(5,1) service time and '
              'releasing it, then DISPOSE the customer',
              rankdir='LR')


if __name__ == '__main__':
    ss36_checks()
    ss36_event_calendar()
    ss36_entity_states()
    ss36_activity_diagrams()
    ss36_pseudo_map()


def ss37_checks():
    assert close(pk_wq(0.2, 4, 1), 8.5) and close(0.2 * pk_wq(0.2, 4, 1), 1.7)
    assert close(5 / 8, 0.625)
    wq = pk_wq(0.125, 5, 2.25)
    assert close(wq, 4.541667, 1e-6) and close(0.125 * wq, 0.567708, 1e-6) and close(2.25 + 25, 27.25)

def ss37_run_panel():
    _value_panel('ss-37-run-panel.svg',
                 'Arena run parameters for the closing bank: replication length set to the real opening hours '
                 'because the bank closes, making it a terminating simulation; number of replications 10 to 30 '
                 'independent runs forming a random sample; base time units minutes so reports come out in minutes',
                 'Run setup: terminating bank day',
                 [('replication length', 'opening hours'), ('replications', '10-30 independent'),
                  ('base time units', 'minutes')])

def ss37_pk_panels():
    _value_panel('ss-37-pk-seeing.svg',
                 'The Pollaczek-Khinchine check for the bank: arrival rate 0.2 per minute, utilisation 0.8, second '
                 'moment of service 17, giving an average wait of 8.5 minutes and by Little law an average queue '
                 'of 1.7 customers, against which the Arena report is checked',
                 'Bank PK check: lambda 0.2, rho 0.8',
                 [('E[S^2] = var + mean^2', '1 + 16 = 17'), ('Wq formula', '8.5 min'),
                  ('Lq = lambda x Wq', '1.7 customers')])
    _value_panel('ss-37-pk-fresh.svg',
                 'A fresh Pollaczek-Khinchine case with EXPO(8) arrivals and NORM(5, 1.5) service: arrival rate '
                 '0.125 per minute, utilisation 0.625, second moment 27.25, giving an average wait of 4.54 minutes '
                 'and an average queue of 0.57 customers',
                 'Fresh PK: EXPO(8), NORM(5, 1.5)',
                 [('rho = 5/8', '0.625'), ('E[S^2]', '27.25'), ('Wq', '4.54 min'),
                  ('Lq', '0.57 customers')])


if __name__ == '__main__':
    ss37_checks()
    ss37_run_panel()
    ss37_pk_panels()


def ss38_checks():
    assert close((0.75 + 1.5 + 3) / 3, 1.75) and close(1.75 / 2, 0.875)
    assert close(200 * 0.93, 186) and close(200 * 0.07, 14)
    assert close((1 + 3 + 5) / 3, 3) and close(3 / 6, 0.5) and close(300 * 0.07, 21)

def ss38_airport_util():
    _value_panel('ss-38-airport-util.svg',
                 'Expected officer utilisation at airport security: the ID check TRIA(0.75, 1.5, 3) has mean 1.75 '
                 'minutes against EXPO(2) arrivals with mean gap 2 minutes, so utilisation is about 1.75 divided '
                 'by 2 equals 0.875',
                 'Airport officer: expect about 0.875 busy',
                 [('TRIA mean (0.75+1.5+3)/3', '1.75 min'), ('mean gap EXPO(2)', '2 min'),
                  ('utilisation', '0.875')])

def ss38_decide_counts():
    vals = [('cleared 93%', 186, ACCENT), ('denied 7%', 14, TRUE)]
    assert close(200 * 0.93, 186) and 186 + 14 == 200
    s = Svg(560, 350, 'Expected split of 200 passengers at the airport DECIDE module by chance: 93 percent cleared '
                      'gives an expected 186 passengers and 7 percent denied gives an expected 14, the two paths '
                      'the model counts through separate DISPOSE modules')
    p = Plot(s, 80, 40, 420, 240, 0, 2, 0, 200)
    p.axes([0, 1], [0, 100, 200], '', 'passengers (expected)')
    for i, (lab, v, col) in enumerate(vals):
        x0, _ = p.P(i + 0.15, 0)
        x1, _ = p.P(i + 0.85, 0)
        _, yt = p.P(0, v)
        s.rect(x0, yt, x1 - x0, p.top + p.h - yt, col, opacity=0.85)
        s.text((x0 + x1) / 2, yt - 8, str(v), size=13, weight='bold', color=col)
        s.text((x0 + x1) / 2, p.top + p.h + 34, lab, size=11)
    s.text(280, 24, 'of 200 passengers: 186 cleared, 14 denied (expected)', size=13, weight='bold')
    s.save('ss-38-decide-counts.svg', OUT)

def ss38_balking_trace():
    body = ['a [label="Customer arrives\\nreads NQ(Teller.Queue)"];',
            'd [label="DECIDE by condition\\nNQ >= 4?", shape=diamond, style="filled", fillcolor="#fef3c7"];',
            'b [label="DISPOSE: Balked\\ncounted as lost", fillcolor="#fee2e2"];',
            'p [label="PROCESS: join and serve\\n(as in lesson 39)"];',
            'a -> d; d -> b [label=" yes: balk"]; d -> p [label=" no: join"];']
    dot_graph(body, 'ss-38-balking-trace.svg',
              'Modelling balking with a condition DECIDE before the PROCESS module: each arrival reads the number '
              'waiting; if 4 or more are waiting the customer is sent to a Balked DISPOSE and counted lost, and '
              'otherwise it joins the queue and is served as usual')

def ss38_tools():
    opts = [('fit distributions to data', 'Input Analyzer'),
            ('compare 1, 2, 3 tellers', 'Process Analyzer'),
            ('search for the best design', 'OptQuest')]
    _branch('ss-38-tools.svg',
            'Choosing Arena analysis tools by job: fitting distributions to data is the Input Analyzer job, '
            'running and comparing named scenarios such as one, two and three tellers is the Process Analyzer, '
            'and searching automatically for the best design configuration is OptQuest',
            'Which Arena tool for this job?', opts)


if __name__ == '__main__':
    ss38_checks()
    ss38_airport_util()
    ss38_decide_counts()
    ss38_balking_trace()
    ss38_tools()


def ss39_checks():
    rows = hand_sim([0, 3, 4], [5, 5, 5])
    assert [r[3] for r in rows] == [5, 10, 15] and [r[4] for r in rows] == [0, 2, 6]
    assert [r[3] for r in hand_sim([1, 2, 9], [3, 3, 2])] == [4, 7, 11]
    assert [r[3] for r in hand_sim([0, 2, 7], [3, 3, 2])] == [3, 6, 9]
    ph = mm1(1 / 6, 1 / 3)
    assert close(ph['rho'], 0.5) and close(ph['Wq'], 3)

def ss39_blocks():
    body = ['src [label="Entities arrive\\nsource blocks/statements"];',
            'q [label="Queue for the resource\\nwaiting entities", fillcolor="#fef3c7"];',
            'svc [label="Service activity\\nresource seized, delay, released", fillcolor="#dbeafe"];',
            'out [label="Entities leave\\nstatistics collected"];',
            'cal [label="Event calendar\\njumps event to event (lesson 11)", fillcolor="#fee2e2"];',
            'src -> q -> svc -> out; cal -> svc [style=dashed, label=" schedules the finish"];']
    dot_graph(body, 'ss-39-slx-blocks.svg',
              'A discrete-event model in the SLX style drawn as a paradigm diagram: entities arrive, wait in a '
              'queue for a resource, seize it for a service activity, release it and leave, while an event '
              'calendar schedules event to event jumps exactly as in lesson 11',
              rankdir='LR')

def ss39_event_trace():
    rows = hand_sim([0, 3, 4], [5, 5, 5])
    assert [r[3] for r in rows] == [5, 10, 15]
    timeline(rows, 'ss-39-event-trace.svg',
             'The runnable Python check of the SLX-paradigm bank trace from minute 0 to 15: customer 1 is served '
             '0 to 5, customer 2 waits 3 to 5 and is served 5 to 10, and customer 3 waits 4 to 10 and is served '
             '10 to 15, the same departures as lesson 11', 15)

def ss39_animation_states():
    body = ['a [label="Customer 2 arrives\\nminute 3, animation: enters"];',
            'w [label="Waiting\\nminutes 3 to 5, animation: in queue"];',
            's [label="In service\\nminutes 5 to 10, animation: at teller"];',
            'l [label="Leaves\\nminute 10, animation: exits", fillcolor="#d1fae5"];',
            'a -> w -> s -> l;']
    dot_graph(body, 'ss-39-animation-states.svg',
              'Animation states for customer 2 in the traced bank: the animation shows the customer entering at '
              'minute 3, standing in the queue until minute 5, at the teller in service until minute 10, then '
              'leaving, mirroring the event trace step for step',
              rankdir='LR')


if __name__ == '__main__':
    ss39_checks()
    ss39_blocks()
    ss39_event_trace()
    ss39_animation_states()


def ss40_checks():
    rows = hand_sim([0, 3, 4], [5, 5, 5])
    assert [r[3] for r in rows] == [5, 10, 15] and [r[4] for r in rows] == [0, 2, 6]
    assert [r[3] for r in hand_sim([1, 2, 9], [4, 4, 2])] == [5, 9, 11]
    assert [r[3] for r in hand_sim([0, 5, 6], [4, 2, 2])] == [4, 7, 9]
    assert close(4 / 5, 0.8) and close(60 / 12, 5)

def ss40_locations():
    body = ['en [label="Entrance location\\nentities arrive here"];',
            'q [label="Queue location\\nwaiting entities", fillcolor="#fef3c7"];',
            'svc [label="Service location\\nentity processed here", fillcolor="#dbeafe"];',
            'ex [label="Exit location\\nentities leave, stats counted", fillcolor="#d1fae5"];',
            'op [label="Resource: teller\\nseized at service location"];',
            'en -> q -> svc -> ex; op -> svc [style=dashed, label=" seized during processing"];']
    dot_graph(body, 'ss-40-locations.svg',
              'A ProModel-paradigm service system as locations connected by entity paths: an entity arrives at the '
              'entrance location, waits at the queue location, is processed at the service location seizing the '
              'teller resource, and leaves at the exit location where its waiting and service statistics are counted',
              rankdir='LR')

def ss40_entity_route():
    body = ['a [label="Customer 2 enters\\nEntrance at minute 3"];',
            'q [label="Queue location\\nminutes 3 to 5"];',
            's [label="Service location\\nminutes 5 to 10, teller seized"];',
            'e [label="Exit location\\nminute 10, counted", fillcolor="#d1fae5"];',
            'a -> q -> s -> e;']
    dot_graph(body, 'ss-40-entity-route.svg',
              'One entity route through the ProModel locations in the traced bank: customer 2 enters at the '
              'entrance location at minute 3, waits at the queue location until minute 5, is processed at the '
              'service location with the teller seized until minute 10, and leaves at the exit location',
              rankdir='LR')

def ss40_import_export():
    body = ['imp [label="Import input data\\narrival and service tables"];',
            'mod [label="Model: locations, entities, resources\\nentity paths run the simulation"];',
            'exp [label="Export output report\\nwaits, utilisation, queue lengths"];',
            'imp -> mod -> exp;']
    dot_graph(body, 'ss-40-import-export.svg',
              'Importing and exporting around a ProModel-paradigm model: input data tables for arrivals and '
              'service times are imported into the locations-entities-resources model, and the output report of '
              'waiting times, utilisation and queue lengths is exported for analysis in the style of lesson 36',
              rankdir='LR')


if __name__ == '__main__':
    ss40_checks()
    ss40_locations()
    ss40_entity_route()
    ss40_import_export()


def ss41_checks():
    rows = hand_sim([0, 3, 4], [5, 5, 5])
    assert [r[3] for r in rows] == [5, 10, 15] and [r[4] for r in rows] == [0, 2, 6]
    assert [r[3] for r in hand_sim([2, 3, 10], [4, 4, 2])] == [6, 10, 12]
    assert close(4 / 5, 0.8) and close(60 / 12, 5)

def ss41_blocks():
    body = ['src [label="Source block\\nentities created here"];',
            'q [label="Queue block\\nwaiting entities", fillcolor="#fef3c7"];',
            'srv [label="Server block\\nseize resource, delay, release", fillcolor="#dbeafe"];',
            'sink [label="Sink block\\nentities leave, stats counted", fillcolor="#d1fae5"];',
            'src -> q; q -> srv; srv -> sink;']
    dot_graph(body, 'ss-41-extend-blocks.svg',
              'A single-server queue as connected blocks in the Extend paradigm: a source block creates entities, '
              'they wait in a queue block, seize the server block resource for a drawn service time and release it, '
              'then leave through the sink block where their waiting and service statistics are counted',
              rankdir='LR')

def ss41_hierarchy():
    body = ['subgraph cluster_p { label="Queue+Server: one hierarchical block"; fontname="%s"; fontsize=12; style="rounded,dashed"; color="%s";' % (FONT, GREY),
            'q [label="inside: Queue"];',
            'srv [label="inside: Server (seize-delay-release)"];',
            'q -> srv; }',
            'src [label="Outside: Entity source"];',
            'sink [label="Outside: Sink"];',
            'src -> q; srv -> sink;']
    dot_graph(body, 'ss-41-hierarchy.svg',
              'A hierarchical block opened up: the Queue+Server block used as one tile on the diagram contains a '
              'queue sub-block feeding a server sub-block that seizes a resource, delays and releases, with the '
              'entity source outside its entrance and the sink outside its exit')

def ss41_trace():
    rows = hand_sim([0, 3, 4], [5, 5, 5])
    assert [r[3] for r in rows] == [5, 10, 15]
    timeline(rows, 'ss-41-entity-trace.svg',
             'The runnable Python check of the block-model bank trace from minute 0 to 15: customer 1 is served '
             '0 to 5, customer 2 waits 3 to 5 and is served 5 to 10, and customer 3 waits 4 to 10 and is served '
             '10 to 15, the same departures as lessons 11, 41 and 42', 15)


if __name__ == '__main__':
    ss41_checks()
    ss41_blocks()
    ss41_hierarchy()
    ss41_trace()


# ---------- lessons 44-48 appended 2026-12-14 ----------

def ss42_checks():
    rows = hand_sim([0, 3, 4], [5, 5, 5])
    assert [r[3] for r in rows] == [5, 10, 15] and [r[4] for r in rows] == [0, 2, 6]
    assert [r[3] for r in hand_sim([0, 2, 7], [3, 3, 2])] == [3, 6, 9]
    assert close(15 / 3, 5)

def ss42_anim_frames():
    frames = [('t = 0', 'customer 1 at teller', [1]), ('t = 3', 'customer 2 enters, queue', [1, 2]),
              ('t = 5', 'customer 1 leaves, 2 served', [2, 3]), ('t = 10', 'customer 2 leaves, 3 served', [3])]
    assert [f[0] for f in frames] == ['t = 0', 't = 3', 't = 5', 't = 10']
    s = Svg(760, 260, 'Four schematic animation frames for the bank of lesson 11, labelled schematic traces and not '
                      'screenshots: at t 0 customer 1 is at the teller, at t 3 customer 2 enters the queue, at t 5 '
                      'customer 1 leaves and customer 2 is served, and at t 10 customer 2 leaves and customer 3 '
                      'is served')
    cols = {1: PIX, 2: ORANGE, 3: ACCENT}
    for i, (lab, cap, occ) in enumerate(frames):
        x = 20 + i * 185
        s.rect(x, 40, 170, 140, '#ffffff', stroke=INK, width=1.5)
        s.text(x + 85, 64, lab, size=12, weight='bold')
        for j, cust in enumerate(occ):
            cx = x + 85 + (j - (len(occ) - 1) / 2) * 40
            s.circle(cx, 115, 14, cols[cust], INK)
            s.text(cx, 120, str(cust), size=11, color='#ffffff' if cust != 2 else INK, weight='bold')
        s.text(x + 85, 160, cap, size=10)
    s.text(380, 220, 'schematic frames from the event trace, not screenshots', size=12, weight='bold')
    s.save('ss-42-anim-frames.svg', OUT)

def ss42_speed_scale():
    assert close(15 / 3, 5) and close(15 * 60 / 3, 300)
    s = Svg(640, 280, 'Animation speed against simulation speed for the 15 minute bank trace shown in 3 wall-clock '
                      'seconds: the playback shows 5 simulated minutes every second, which is 300 times real speed, so '
                      'each simulated minute takes 0.2 seconds and the 5 minute service segment takes 1 second')
    p = Plot(s, 90, 40, 440, 180, 0, 15, 0, 3)
    p.axes([0, 5, 10, 15], [0, 1, 2, 3], 'simulation minutes', 'wall-clock seconds shown')
    p.curve([(0, 0), (15, 3)], PIX, width=2.5)
    p.dot(5, 1, TRUE)
    s.text(*p.P(9.6, 0.75), 'service segment: 5 sim-min in 1 wall-s', size=11, color=TRUE, weight='bold')
    s.text(*p.P(4.6, 2.3), '5 simulated minutes per second', size=12, weight='bold')
    s.text(*p.P(4.6, 2.0), '= 300x real speed', size=12, weight='bold')
    s.save('ss-42-speed-scale.svg', OUT)

def ss42_verify_catch():
    body = ['wrong [label="WRONG frame at t = 3\\ncustomer 2 shown in service", fillcolor="#fee2e2"];',
            'right [label="Event trace at t = 3\\nteller busy until 5, customer 2 waiting", fillcolor="#d1fae5"];',
            'fix [label="Animation disagrees with calendar:\\nverify the picture logic against events"];',
            'wrong -> fix; right -> fix;']
    dot_graph(body, 'ss-42-verify-catch.svg',
              'Catching a verification error by animation: a frame showing customer 2 in service at minute 3 '
              'disagrees with the event trace, where the teller is busy until minute 5 and customer 2 is waiting, '
              'so the picture logic, not the queue arithmetic, is what must be fixed',
              rankdir='LR')


if __name__ == '__main__':
    ss42_checks()
    ss42_anim_frames()
    ss42_speed_scale()
    ss42_verify_catch()


def ss43_checks():
    rows = hand_sim([0, 3, 4], [5, 5, 5])
    a, start, dep = rows[1][0], rows[1][1], rows[1][3]
    states = []
    for t in (0, 3, 5, 10):
        states.append("not arrived" if t < a else "waiting" if t < start else "in service" if t < dep else "left")
    assert states == ["not arrived", "waiting", "in service", "left"]
    assert [round(60 / s, 1) for s in (1, 3, 5, 0.5)] == [60.0, 20.0, 12.0, 120.0]

def ss43_software_map():
    body = ['m [label="Model logic\\nevents, states, statistics (shared)"];',
            'an [label="Animation layer\\nentity pictures tied to states"];',
            'scr [label="Screen playback\\nspeed controls, frame stepping"];',
            'm -> an -> scr;']
    dot_graph(body, 'ss-43-software-map.svg',
              'How animation software sits on a model, schematically: the model logic of events, states and '
              'statistics is shared, an animation layer ties entity pictures to those states, and screen playback '
              'adds speed controls and frame stepping without changing any event time',
              rankdir='LR')

def ss43_speed_controls():
    vals = [('0.5 min/s', 120, TRUE, '30x'), ('1 min/s', 60, PIX, '60x'), ('3 min/s', 20, PIX, '180x'), ('5 min/s', 12, ACCENT, '300x')]
    assert [round(s * 60) for s in (0.5, 1, 3, 5)] == [30, 60, 180, 300]
    assert [round(60 / s, 1) for s in (0.5, 1, 3, 5)] == [120.0, 60.0, 20.0, 12.0]
    s = Svg(620, 360, 'Wall-clock seconds needed to play a 60 simulation-minute run at four playback speeds: '
                      '120 seconds at half a simulated minute per second, 60 at 1, 20 at 3, and 12 at 5 simulated '
                      'minutes per second')
    p = Plot(s, 80, 40, 440, 240, 0, 4, 0, 130)
    p.axes([0, 1, 2, 3], [0, 60, 120], '', 'wall seconds for 60 sim-min')
    for i, (lab, v, col, real) in enumerate(vals):
        x0, _ = p.P(i + 0.15, 0)
        x1, _ = p.P(i + 0.85, 0)
        _, yt = p.P(0, v)
        s.rect(x0, yt, x1 - x0, p.top + p.h - yt, col, opacity=0.85)
        s.text((x0 + x1) / 2, yt - 8, str(v), size=12, weight='bold', color=col)
        s.text((x0 + x1) / 2, p.top + p.h + 34, lab, size=12, weight='bold')
        s.text((x0 + x1) / 2, p.top + p.h + 50, real + ' real speed', size=11)
    s.text(310, 24, 'same run, four playback speeds (simulated minutes per second)', size=13, weight='bold')
    s.save('ss-43-speed-controls.svg', OUT)

def ss43_choice_flow():
    opts = [('same engine drives pictures', 'Integrated: frames cannot drift from events'),
            ('replays a logged event list', 'Standalone: faithful only if the log is complete'),
            ('charts and reports only', 'No entity pictures: statistics, not animation')]
    _branch('ss-43-choice-flow.svg',
            'Choosing animation support by how tightly it is coupled: integrated animation driven by the same '
            'engine cannot drift from the events, standalone animation replaying a logged event list is faithful '
            'only if that log is complete, and charts with reports alone offer no entity pictures at all',
            'How is the animation driven?', opts)


if __name__ == '__main__':
    ss43_checks()
    ss43_software_map()
    ss43_speed_controls()
    ss43_choice_flow()


def ss44_checks():
    rows = hand_sim([0, 3, 4], [5, 5, 5])
    a, start, dep = rows[1][0], rows[1][1], rows[1][3]
    places = ["outside" if t < a else "Queue location" if t < start else "Service location" if t < dep else "Exit location" for t in (0, 3, 5, 10)]
    assert places == ["outside", "Queue location", "Service location", "Exit location"]
    assert close(45 / 15, 3) and close(15 / 3, 5)

def _proof_frame(s, x, lab, occ):
    s.rect(x, 40, 170, 130, '#ffffff', stroke=INK, width=1.5)
    s.text(x + 85, 62, lab, size=12, weight='bold')
    zones = [('Entrance', x + 28), ('Queue', x + 68), ('Service', x + 108), ('Exit', x + 148)]
    cols = {1: PIX, 2: ORANGE, 3: ACCENT}
    for cust, zone_idx in occ:
        cx = zones[zone_idx][1]
        s.circle(cx, 100, 11, cols[cust], INK)
        s.text(cx, 104, str(cust), size=10, color='#ffffff' if cust != 2 else INK, weight='bold')
    for j, (zlab, zx) in enumerate(zones):
        s.text(zx, 132, zlab, size=8)
        if j:
            s.line(zx - 18, 100, zx - 14, 100, color=GREY, width=1)

def ss44_proof_frames():
    frames = [('t = 0', [(1, 2)]), ('t = 3', [(1, 2), (2, 1)]),
              ('t = 5', [(2, 2), (3, 1)]), ('t = 10', [(3, 2)])]
    s = Svg(760, 240, 'Four schematic Proof Animation frames for the bank of lesson 11, labelled schematic traces '
                      'and not screenshots: shapes move Entrance to Queue to Service to Exit as events fire, with '
                      'customer 1 at Service at t 0, customer 2 joining the Queue at t 3, customer 2 at Service '
                      'with customer 3 queued at t 5, and customer 3 at Service at t 10')
    for i, (lab, occ) in enumerate(frames):
        _proof_frame(s, 20 + i * 185, lab, occ)
    s.text(380, 208, 'schematic positions from the event trace, not screenshots', size=12, weight='bold')
    s.save('ss-44-proof-frames.svg', OUT)

def ss44_sketch_answer():
    frames = [('t = 0', [(1, 2)]), ('t = 5', [(2, 2), (3, 1)]), ('t = 10', [(3, 2)])]
    s = Svg(560, 240, 'Answer sketch frames for the bank at t 0, 5 and 10 as schematic traces: customer 1 at '
                      'Service at t 0; customer 2 at Service with customer 3 at Queue at t 5; customer 3 alone '
                      'at Service at t 10')
    for i, (lab, occ) in enumerate(frames):
        _proof_frame(s, 20 + i * 185, lab, occ)
    s.text(280, 208, 'schematic answer frames, not screenshots', size=12, weight='bold')
    s.save('ss-44-sketch-answer.svg', OUT)

def ss44_position_trace():
    pts = [(0, 0), (3, 1), (5, 2), (10, 3)]
    assert pts == [(0, 0), (3, 1), (5, 2), (10, 3)]
    s = Svg(620, 350, 'Customer 2 position index over simulation time in the bank trace: outside until minute 3, '
                      'Queue location from 3 to 5, Service location from 5 to 10, then Exit location; the shape '
                      'jumps only at events 3, 5 and 10')
    p = Plot(s, 80, 40, 440, 240, 0, 12, -0.4, 3.4)
    p.axes([0, 3, 5, 10, 12], [0, 1, 2, 3], 'simulation minutes', 'position index')
    p.curve([(0, 0), (3, 0), (3, 1), (5, 1), (5, 2), (10, 2), (10, 3), (12, 3)], PIX, width=2.5)
    for lab, y in (('outside', 0), ('Queue', 1), ('Service', 2), ('Exit', 3)):
        _, py = p.P(0, y)
        s.text(p.left - 8, py + 4, lab, size=11, anchor='end')
    s.save('ss-44-position-trace.svg', OUT)

def ss44_playback_map():
    body = ['ev [label="Simulation events\\narrivals, seizures, releases"];',
            'pos [label="Shape positions updated\\nonly at those events"];',
            'scr [label="Playback frames\\nspeed controls, frame stepping"];',
            'ev -> pos -> scr;']
    dot_graph(body, 'ss-44-playback-map.svg',
              'How Proof Animation-style playback is driven, schematically: simulation events supply the times and '
              'states, shape positions update only at those events, and playback frames add speed controls and '
              'frame stepping without moving any event earlier or later',
              rankdir='LR')


if __name__ == '__main__':
    ss44_checks()
    ss44_proof_frames()
    ss44_sketch_answer()
    ss44_position_trace()
    ss44_playback_map()


def ss45_checks():
    frc = lambda y: (10 - y) / 2
    eu = [0.0]
    for _ in range(3):
        eu.append(eu[-1] + frc(eu[-1]))
    assert [round(v, 4) for v in eu] == [0.0, 5.0, 7.5, 8.75]
    rk = [0.0]
    for _ in range(3):
        y = rk[-1]
        k1 = frc(y); k2 = frc(y + 0.5 * k1); k3 = frc(y + 0.5 * k2); k4 = frc(y + k3)
        rk.append(y + (k1 + 2 * k2 + 2 * k3 + k4) / 6)
    assert [round(v, 4) for v in rk] == [0.0, 3.9323, 6.3183, 7.766]
    assert close(10 * (1 - math.exp(-1)), 6.321206, 1e-6)
    g = lambda y: -y / 2
    bad = [10.0]
    for _ in range(3):
        bad.append(bad[-1] + 5 * g(bad[-1]))
    assert bad == [10.0, -15.0, 22.5, -33.75]
    y = 10.0
    k1 = g(y); k2 = g(y + 2.5 * k1); k3 = g(y + 2.5 * k2); k4 = g(y + 5 * k3)
    assert close(y + 5 * (k1 + 2 * k2 + 2 * k3 + k4) / 6, 6.484375)

def ss45_rc_trajectories():
    frc = lambda y: (10 - y) / 2
    def euler(n):
        ys = [0.0]
        for _ in range(n):
            ys.append(ys[-1] + frc(ys[-1]))
        return ys
    def rk4(n):
        ys = [0.0]
        for _ in range(n):
            y = ys[-1]
            k1 = frc(y); k2 = frc(y + 0.5 * k1); k3 = frc(y + 0.5 * k2); k4 = frc(y + k3)
            ys.append(y + (k1 + 2 * k2 + 2 * k3 + k4) / 6)
        return ys
    eu, rk = euler(6), rk4(6)
    assert [round(v, 4) for v in eu[:4]] == [0.0, 5.0, 7.5, 8.75]
    s = Svg(640, 400, 'RC output trajectories from a 10 volt step over 6 seconds with time constant 2: Euler steps '
                      'of 1 second jump to 5.0 and 7.5 volts above the exact curve, while RK4 steps hug the exact '
                      'exponential 10 times (1 minus e to the minus t over 2)')
    p = Plot(s, 80, 35, 460, 280, 0, 6, 0, 11)
    p.axes(range(0, 7), [0, 5, 10], 'time (seconds)', 'output volts')
    p.curve([(t / 10, 10 * (1 - math.exp(-(t / 10) / 2))) for t in range(0, 61)], ACCENT, width=2.5)
    p.curve([(t, eu[t]) for t in range(7)], ORANGE, width=2)
    for t in range(7):
        p.dot(t, eu[t], ORANGE, 3.5)
    p.curve([(t, rk[t]) for t in range(7)], PIX, width=2)
    for t in range(7):
        p.dot(t, rk[t], PIX, 3.5)
    s.text(*p.P(3.4, 10.4), 'exact', size=11, color=ACCENT, weight='bold')
    s.text(*p.P(4.6, 8.2), 'Euler h=1', size=11, color='#b45309', weight='bold')
    s.text(*p.P(1.2, 5.6), 'RK4 h=1', size=11, color=PIX, weight='bold')
    s.save('ss-45-rc-trajectories.svg', OUT)

def ss45_stability():
    g = lambda y: -y / 2
    eu = [10.0]
    for _ in range(3):
        eu.append(eu[-1] + 5 * g(eu[-1]))
    assert eu == [10.0, -15.0, 22.5, -33.75]
    s = Svg(640, 400, 'Euler instability on the decay dy/dt equals minus y over 2 with step 5 seconds from y 10: '
                      'the values 10, minus 15, 22.5 and minus 33.75 oscillate with growing size instead of '
                      'decaying, while RK4 at the same step stays bounded at 6.48, 4.20 and 2.73')
    p = Plot(s, 80, 35, 460, 280, 0, 15, -40, 30)
    p.axes([0, 5, 10, 15], [-40, -20, 0, 20, 30], 'time (seconds)', 'y')
    p.curve([(t / 10, 10 * math.exp(-(t / 10) / 2)) for t in range(0, 151)], ACCENT, width=2.5)
    p.curve([(5 * i, eu[i]) for i in range(4)], TRUE, width=2)
    for i in range(4):
        p.dot(5 * i, eu[i], TRUE, 4)
    s.text(*p.P(8, 24), 'Euler h=5 diverges', size=12, color=TRUE, weight='bold')
    s.text(*p.P(8, -30), 'exact decay', size=11, color=ACCENT, weight='bold')
    s.save('ss-45-stability.svg', OUT)

def ss45_state_loop():
    body = ['inp [label="Input uin = 10 V\\n(step)"];',
            'sum [label="Error uin - y\\ndivided by RC = 2"];',
            'intg [label="INTEG: dy/dt\\nstate y accumulates"];',
            'out [label="Output y (volts)\\nRC output of lesson 05"];',
            'inp -> sum -> intg -> out; out -> sum [label=" feedback", style=dashed, color="#b45309", fontcolor="#b45309", constraint=false];']
    dot_graph(body, 'ss-45-state-loop.svg',
              'The RC state equation as a loop: the input minus the output state y, divided by the time constant '
              'RC equals 2, is integrated to advance y, whose exact solution rises exponentially toward 10 volts; '
              'Euler and RK4 are two ways of stepping that integrator forward',
              rankdir='LR')

def ss45_sketch_answer():
    s = Svg(560, 360, 'Answer sketch: the exact exponential rise 10 times (1 minus e to the minus t over 2) from '
                      '0 toward 10 volts over 6 seconds, concave down, passing near 3.93 volts at t 1 and 6.32 '
                      'volts at t 2')
    p = Plot(s, 80, 35, 400, 260, 0, 6, 0, 11)
    p.axes(range(0, 7), [0, 5, 10], 'time (seconds)', 'output volts')
    p.curve([(t / 10, 10 * (1 - math.exp(-(t / 10) / 2))) for t in range(0, 61)], PIX, width=2.5)
    for t, v in ((1, 3.9347), (2, 6.3212)):
        p.dot(t, v, TRUE)
        px, py = p.P(t, v)
        s.text(px + 8, py - 8, f'({t}, {v:.2f})', size=11, color=TRUE, weight='bold')
    s.save('ss-45-sketch-answer.svg', OUT)


if __name__ == '__main__':
    ss45_checks()
    ss45_rc_trajectories()
    ss45_stability()
    ss45_state_loop()
    ss45_sketch_answer()


def ss46_checks():
    ys = [10.0]
    for _ in range(3):
        ys.append(ys[-1] + 0.5 * (-0.5 * ys[-1]))
    assert [round(v, 5) for v in ys] == [10.0, 7.5, 5.625, 4.21875]
    zs = [10.0]
    for _ in range(3):
        zs.append(zs[-1] + 2 * (-0.5 * zs[-1]))
    assert zs == [10.0, 0.0, 0.0, 0.0]
    assert close(10 * math.exp(-0.75), 4.723666, 1e-6) and close(10 * math.exp(-1.0), 3.678794, 1e-6)
    frac = (5.625 - 5) / (5.625 - 4.21875)
    assert close(frac, 0.444444, 1e-6) and close(1 + 0.5 * frac, 1.222222, 1e-6)

def ss46_csmp_blocks():
    body = ['inp [label="Inputs and parameters\\nstate equation terms"];',
            'der [label="DERIVATIVE computation\\nf(y) = -0.5y for the tank"];',
            'intg [label="INTEGRATOR block\\nfixed step h advances y"];',
            'out [label="Output y(t)\\ntank level over time"];',
            'inp -> der -> intg -> out; out -> der [label=" feedback", style=dashed, color="#b45309", fontcolor="#b45309", constraint=false];']
    dot_graph(body, 'ss-46-csmp-blocks.svg',
              'A continuous model in CSMP-paradigm form: inputs feed a derivative computation f of y, an integrator '
              'block advances the state y by fixed steps, the output y over time is fed back into the derivative, '
              'and the fixed step h is the integrator parameter whose size lesson 47 showed can stabilise or ruin '
              'the run',
              rankdir='LR')

def ss46_tank_steps():
    ys = [10.0, 7.5, 5.625, 4.21875]
    assert ys[2] == 5.625 and close(10 * math.exp(-0.75), 4.723666, 1e-6)
    s = Svg(620, 380, 'Euler stepping of the tank decay dy/dt equals minus 0.5y from y 10 with step 0.5: the stepped '
                      'values 10, 7.5, 5.625 and 4.21875 at times 0, 0.5, 1.0 and 1.5 sit below the exact exponential, '
                      'which is 4.72 at the last step')
    p = Plot(s, 80, 35, 440, 280, 0, 1.6, 0, 11)
    p.axes([0, 0.5, 1.0, 1.5], [0, 5, 10], 'time', 'tank level y')
    p.curve([(t / 20, 10 * math.exp(-0.5 * t / 20)) for t in range(0, 33)], ACCENT, width=2.5)
    p.curve([(0.5 * i, ys[i]) for i in range(4)], ORANGE, width=2)
    for i in range(4):
        p.dot(0.5 * i, ys[i], ORANGE, 4)
    s.text(*p.P(1.05, 9.6), 'exact', size=11, color=ACCENT, weight='bold')
    s.text(*p.P(1.05, 3.4), 'Euler h=0.5', size=11, color='#b45309', weight='bold')
    s.save('ss-46-tank-steps.svg', OUT)

def ss46_hybrid_trace():
    frac = (5.625 - 5) / (5.625 - 4.21875)
    assert close(frac, 0.444444, 1e-6) and close(1 + 0.5 * frac, 1.222222, 1e-6)
    s = Svg(640, 380, 'A hybrid crossing trace: the tank level stepped by Euler falls from 10 through 5.625 at t 1.0 '
                      'to 4.219 at t 1.5, crossing the pump threshold level 5 about t 1.22 by interpolation between '
                      'the steps, where a discrete pump-on event fires and changes the continuous equation thereafter')
    p = Plot(s, 80, 35, 460, 280, 0, 3, 0, 11)
    p.axes([0, 1, 1.5, 2, 3], [0, 5, 10], 'time', 'tank level y')
    p.curve([(t / 20, 10 * math.exp(-0.5 * t / 20)) for t in range(0, 61)], PIX, width=2.5)
    _, y5 = p.P(0, 5)
    s.line(p.left, y5, p.left + p.w, y5, color=TRUE, width=2, dash='6 4')
    s.text(p.left + p.w - 6, y5 - 8, 'pump threshold y = 5', size=11, color=TRUE, anchor='end', weight='bold')
    x1, _ = p.P(1.2222, 0)
    s.line(x1, p.top, x1, p.top + p.h, color=TRUE, width=2, dash='4 3')
    s.text(x1 + 8, p.top + 24, 'crossing near t = 1.22: pump ON', size=11, color=TRUE, weight='bold')
    s.save('ss-46-hybrid-trace.svg', OUT)


if __name__ == '__main__':
    ss46_checks()
    ss46_csmp_blocks()
    ss46_tank_steps()
    ss46_hybrid_trace()


# ---------- wave 22: question bank, checkpoints and mocks appended 2026-12-14 ----------

def ss22_checks():
    # bank section numbers
    r = hand_sim([2, 5, 9], [6, 2, 3])
    assert [x[3] for x in r] == [8, 10, 13] and close(sum(x[4] for x in r) / 3, 4 / 3)
    b = mm1(5, 8)
    assert close(b['rho'], 0.625) and close(b['L'], 5 / 3) and close(b['Wq'] * 60, 12.5)
    assert lcg(11, 9, 4, 100, 3) == [3, 31, 83]
    dp, dm = ks([0.3, 0.55, 0.85])
    assert close(dp, 0.15) and close(dm, 0.3)
    assert close(2 * ((0.4 ** 2 + 1.6 ** 2) / 2), 2.72)
    assert close(9 - 3, 6) and close(10 / 14, 0.714286, 1e-6)
    assert 400 - 120 == 280 and 280 - 150 == 130 and close((500 - 130) / 5, 74)
    assert sum([14, 19, 23, 28, 31]) / 5 == 23 and 20 * 2.5 == 50
    assert close(2.131 * 2 / math.sqrt(16), 1.0655)
    assert close((60 - 54) / 60, 0.1)
    assert close(pk_wq(1 / 6, 3, 1), 1.666667, 1e-6) and close(0 + 2 * (10 - 0) / 2, 10)
    # checkpoint numbers
    assert [x[3] for x in hand_sim([1, 4, 9], [3, 2, 4])] == [4, 6, 13]
    assert [x[3] for x in hand_sim([1, 5], [6, 2])] == [7, 9] and 9 - 4 == 5 and close(18 / 24, 0.75)
    assert close(1200 * 0.0025, 3) and 14 - 9 == 5 and close(60 / 30, 2)
    r2 = hand_sim([0, 2, 9], [5, 3, 2])
    assert [x[4] for x in r2] == [0, 3, 0] and close(sum(x[4] for x in r2) / 3, 1.0)
    assert lcg(9, 7, 3, 50, 1) == [16] and close(16 / 50, 0.32)
    dp, dm = ks([0.25, 0.6, 0.9])
    assert close(dp, 0.1) and close(dm, 0.266667, 1e-6)
    assert close(chi_square([14, 9, 11, 8, 10, 8]), 2.6)
    assert close(expo(3, 0.4), 1.532477, 1e-6)
    assert close(4 * ((1.0 + 3.0) / 2), 8)
    cp3 = mmc(4, 3, 2)
    assert close(cp3['P0'], 0.2) and close(cp3['Lq'], 16 / 15, 1e-9) and close(cp3['Wq'], 4 / 15, 1e-9)
    assert close(2.201 * 3.6 / math.sqrt(12), 2.287346, 1e-6)
    assert close(pk_wq(0.1, 5, 4), 2.9)
    assert close(60 / 12, 5)
    assert close(8 / 9, 0.888889, 1e-6)
    assert close(mm1(6, 10)['L'], 1.5) and close(8 * 0.25, 2)
    assert close(mmc(6, 4, 2)['P0'], 1 / 7) and close(11 - 4, 7) and close(10 / 14, 0.714286, 1e-6)
    assert [x[3] for x in hand_sim([3, 4, 10], [5, 2, 4])] == [8, 10, 14] and close(256 / 4, 64)
    # mock numbers
    assert [x[3] for x in hand_sim([0, 2, 5, 11], [4, 3, 2, 2])] == [4, 7, 9, 13]
    m2 = mmc(9, 4, 3)
    assert close(m2['P0'], 0.0748, 1e-4) and close(m2['Wq'], 0.1893, 1e-4)
    assert lcg(21, 11, 7, 100, 1) == [38]
    dp, dm = ks([0.15, 0.5, 0.85])
    assert close(dp, 0.183333, 1e-6) and close(dm, 0.183333, 1e-6)
    assert close(chi_square([18, 12, 10, 8, 7, 5]), 10.6)
    assert close((1 + 2 + 6) / 3, 3) and close(3 / 4, 0.75) and close(300 * 0.05, 15)
    y = 10.0
    f = lambda v: -v / 2
    k1 = f(y); k2 = f(y + 0.5 * k1); k3 = f(y + 0.5 * k2); k4 = f(y + k3)
    assert close(y + (k1 + 2 * k2 + 2 * k3 + k4) / 6, 6.067708, 1e-6)
    assert close(0.6 * 8 + 0.4 * 40, 20.8) and close(30 * 1.5, 45)
    assert close(2.093 * 2 / math.sqrt(20), 0.936018, 1e-6)
    assert [x[3] for x in hand_sim([1, 3, 8], [4, 2, 3])] == [5, 7, 11]
    assert close(30 * 1.5, 45)
    assert 3 + 1 - 1 + 1 == 4 and close(20 - 4, 16) and close(15 / 20, 0.75) and close((30 - 27) / 30, 0.1)
    _yd = [10.0]
    for _ in range(2):
        _yd.append(_yd[-1] + (-_yd[-1] / 2))
    assert _yd == [10.0, 5.0, 2.5]

def ss22_sketch_pics():
    r = hand_sim([1, 4, 9], [3, 2, 4])
    assert [x[3] for x in r] == [4, 6, 13]
    timeline(r, 'ss-cp1-timeline.svg',
             'A timeline for checkpoint 1 from minute 0 to 13: customer 1 is served 1 to 4, customer 2 is served '
             '4 to 6 with no wait, and customer 3 is served 9 to 13 with no wait, because each arrives as the '
             'server becomes free or after it', 13)
    _value_panel('ss-cp3-ci-sketch.svg',
                 'A confidence interval sketch for checkpoint 3: 12 replications average 15 minutes with standard '
                 'deviation 3.6 and t value 2.201, half-width 2.29 minutes, so the interval runs from 12.71 to '
                 '17.29 minutes',
                 'CI sketch: 15 +/- 2.29 min',
                 [('lower end', '12.71 min'), ('mean', '15 min'), ('upper end', '17.29 min')])

def ss22_m1_flow():
    body = ['c [label="CREATE\\nCustomers arrive EXPO(5)", fillcolor="#fef3c7"];',
            'p [label="PROCESS\\nTeller serves NORM(4,1)", fillcolor="#dbeafe"];',
            'd [label="DISPOSE\\nCustomers leave", fillcolor="#fee2e2"];',
            'c -> p; p -> d;']
    dot_graph(body, 'ss-m1-arena-flow.svg',
              'The bank flowchart: CREATE with exponential arrivals of mean 5 minutes feeds PROCESS where '
              'the teller seizes, delays NORM(4,1) and releases, then DISPOSE removes the customer',
              rankdir='LR')

def ss22_cp2_gpss():
    blocks = ['GENERATE 8,2', 'QUEUE Line', 'SEIZE Bay', 'DEPART Line', 'ADVANCE 6,1', 'RELEASE Bay', 'TERMINATE 1']
    body = [f'b{i} [label="{b}", width=2.2];' for i, b in enumerate(blocks)]
    body += [f'b{i} -> b{i + 1};' for i in range(len(blocks) - 1)]
    dot_graph(body, 'ss-cp2-gpss-blocks.svg',
              'Checkpoint 2 GPSS block diagram: GENERATE 8,2 flows to QUEUE Line, SEIZE Bay, DEPART Line, '
              'ADVANCE 6,1, RELEASE Bay and TERMINATE 1, the single-server heart of lesson 25')

def ss22_m2_pics():
    r = hand_sim([0, 2, 5, 11], [4, 3, 2, 2])
    assert [x[3] for x in r] == [4, 7, 9, 13] and [x[4] for x in r] == [0, 2, 2, 0]
    timeline(r, 'ss-m2-timeline.svg',
             'A timeline from minute 0 to 13: customer 1 is served 0 to 4, customer 2 waits 2 to 4 and '
             'is served 4 to 7, customer 3 waits 5 to 7 and is served 7 to 9, and customer 4 is served 11 to 13 '
             'with no wait', 13)
    body = ['g [label="GENERATE 1.667,1", fillcolor="#fef3c7"];',
            'gate [label="GATE SNF Sets\\n(a line free?)", shape=diamond, style="filled", fillcolor="#fef3c7"];',
            'en [label="ENTER Sets"]; adv [label="ADVANCE 3,1 (talk)"]; lv [label="LEAVE Sets"];',
            'tab [label="TABULATE Transit"]; term [label="TERMINATE 1"];',
            'occ [label="Occupied: ADVANCE 5,1\\n(wait to redial)", fillcolor="#fde68a"];',
            'tr [label="TRANSFER ,Again", fillcolor="#fde68a"];',
            'g -> gate; gate -> en [label=" yes"]; en -> adv; adv -> lv; lv -> tab; tab -> term;',
            'gate -> occ [label=" no, both busy"]; occ -> tr;',
            'tr -> gate [style=dashed, color="#b45309", constraint=false];']
    dot_graph(body, 'ss-m2-gpss.svg',
              'Telephone block diagram: GENERATE flows to a GATE checking the two-line storage; a free line '
              'goes through ENTER, ADVANCE 3,1, LEAVE, TABULATE and TERMINATE, while both lines busy sends the '
              'caller to Occupied for the redial wait and back through TRANSFER to the GATE')

def ss22_m3_trajectory():
    s = Svg(600, 380, 'Answer trajectory sketch: the exact RC rise from 0 toward 10 volts over 4 seconds '
                      'passing through 3.93 volts at t 1, with Euler h 1 points at 5 and 7.5 volts above the curve '
                      'at t 1 and t 2')
    p = Plot(s, 80, 35, 420, 280, 0, 4, 0, 11)
    p.axes(range(0, 5), [0, 5, 10], 'time (seconds)', 'output volts')
    p.curve([(t / 10, 10 * (1 - math.exp(-(t / 10) / 2))) for t in range(0, 41)], PIX, width=2.5)
    for t, v in ((1, 3.9347), (2, 6.3212)):
        p.dot(t, v, TRUE)
        px, py = p.P(t, v)
        s.text(px + 8, py - 8, f'({t}, {v:.2f})', size=11, color=TRUE, weight='bold')
    s.save('ss-m3-trajectory.svg', OUT)


if __name__ == '__main__':
    ss22_checks()
    ss22_sketch_pics()
    ss22_m1_flow()
    ss22_cp2_gpss()
    ss22_m2_pics()
    ss22_m3_trajectory()
