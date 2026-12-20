"""Draw the pictures for the SSG 439 production-planning lessons, and check every number in them.

    python3 scripts/diagrams/ppc_ssg439.py      # run from the vault root

The lessons are production-planning-and-inventory-control 01 to 19 (with 07a), operations-research/18a and the
SSG 439 question bank. Each worked example is computed once here, the figures the lessons print are asserted,
and the pictures are drawn from the same numbers. Past-paper data (the apple sales, the wholesale distributor,
the paint company, the nursing home, the toothpaste orders, Action Bitters) are copied from the scanned papers.
No libraries needed.
Output: production-planning-and-inventory-control/images/ssg439-*.svg and operations-research/images/ssg439-*.svg.
"""
import itertools
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from svgkit import INK, Svg  # noqa: E402
from systems_simulation import Plot  # noqa: E402

OUT = os.path.join('production-planning-and-inventory-control', 'images')
OUT_OR = os.path.join('operations-research', 'images')
BLUE, ORANGE, GREEN, PURPLE, RED, GREY = '#2563eb', '#f59e0b', '#059669', '#7c3aed', '#dc2626', '#6b7280'
LIGHT = '#e5e7eb'
Svg.subscripts = False


def close(a, b, tol=0.006):
    return abs(a - b) <= tol


# ================================================================ forecasting (07, 07a)

def sma(data, n):
    return sum(data[-n:]) / n


def least_squares(x, y):
    n = len(x)
    sx, sy = sum(x), sum(y)
    sxy = sum(a * b for a, b in zip(x, y))
    sxx = sum(a * a for a in x)
    syy = sum(b * b for b in y)
    b = (n * sxy - sx * sy) / (n * sxx - sx ** 2)
    a = sy / n - b * sx / n
    r = (n * sxy - sx * sy) / math.sqrt((n * sxx - sx ** 2) * (n * syy - sy ** 2))
    return a, b, r, (sx, sy, sxy, sxx, syy)


HEARTLAND = [50, 75, 130, 110, 90]                      # June to October
SERVICE = [37, 40, 41, 37, 45, 50, 43, 47, 56, 52, 55, 54]  # also Action Bitters, 2024/25 Q4
NURSING = [90, 80, 65, 70, 100, 85, 60, 75, 90, 85, 60, 75]
PAINT = [30, 35, 20, 15, 10, 10, 15, 20, 30, 35, 30, 10, 12, 20, 30]
TOOTHPASTE = {'Feb': 90, 'Mar': 110, 'Apr': 120, 'May': 90, 'Jun': 150, 'Jul': 140, 'Aug': 120, 'Sep': 100,
              'Oct': 110, 'Nov': 120}
APPLE_X = [104, 101, 106, 99, 95, 109, 120, 98, 90, 103]
APPLE_Y = [2.1, 1.9, 2.3, 1.5, 1.2, 2.7, 3.6, 1.4, 0.9, 2.0]
WHOLESALE_X = [87, 122, 119, 130, 93, 124, 115]
WHOLESALE_Y = [13.1, 17.4, 15.3, 22.8, 11.6, 19.2, 14.7]


def check_forecasting():
    assert close(sma(HEARTLAND, 3), 110)
    assert close(0.5 * 90 + 0.33 * 110 + 0.17 * 130, 103.4)
    # service calls: F(Feb) = 37, then smooth from February on
    fs = [37]
    for a in SERVICE[1:]:
        fs.append(0.3 * a + 0.7 * fs[-1])
    assert close(fs[1], 37.9) and close(fs[2], 38.83) and close(fs[-1], 51.79, 0.01)
    # errors of the smoothed forecasts, February to December
    errs = [a - fc for a, fc in zip(SERVICE[1:], fs[:-1])]
    mad = sum(abs(e) for e in errs) / len(errs)
    mse = sum(e * e for e in errs) / len(errs)
    mape = 100 * sum(abs(e) / a for e, a in zip(errs, SERVICE[1:])) / len(errs)
    ts = sum(errs) / mad
    assert close(sum(errs), 49.31, 0.01) and close(mad, 4.85, 0.01) and close(mse, 34.15, 0.01) \
        and close(mape, 9.87, 0.01) and close(ts, 10.16, 0.01)
    # nursing home: 12-month moving average, then smoothing
    assert close(sum(NURSING) / 12, 77.92)
    # paint: F15 from the average of weeks 1-14, then alpha = 0.2
    f15 = sum(PAINT[:14]) / 14
    assert sum(PAINT[:14]) == 292 and close(f15, 20.86) and close(f15 + 0.2 * (30 - f15), 22.69)
    f15b = sum(PAINT[11:14]) / 3
    assert close(f15b, 14) and close(f15b + 0.2 * (30 - f15b), 17.2)
    fp = [30]
    for a in PAINT:
        fp.append(0.2 * a + 0.8 * fp[-1])
    assert close(fp[-1], 22.15, 0.01)
    # toothpaste 3-month moving averages (forecast for the month, from the three before)
    m = list(TOOTHPASTE)
    v = list(TOOTHPASTE.values())
    ma = {m[i]: sum(v[i - 3:i]) / 3 for i in range(3, len(m))}
    assert close(ma['May'], 106.67) and close(ma['Jun'], 106.67) and close(ma['Jul'], 120) \
        and close(ma['Aug'], 126.67) and close(ma['Sep'], 136.67) and close(ma['Oct'], 120) and close(ma['Nov'], 110)
    assert close(sum(v[-3:]) / 3, 110)               # December
    assert close(0.17 * 120 + 0.33 * 100 + 0.50 * 110, 108.4)
    return fs, (mad, mse, mape, ts)


def check_regression():
    x = list(range(1, 13))
    a, b, r, sums = least_squares(x, SERVICE)
    assert sums[:4] == (78, 557, 3867, 650)
    assert close(a, 35.21, 0.01) and close(b, 1.7238, 0.0001) and close(a + 13 * b, 57.62, 0.01)
    assert close(35.2 + 1.72 * 13, 57.56)
    a, b, r, sums = least_squares(APPLE_X, APPLE_Y)
    assert sums[0] == 1025 and close(sums[1], 19.6) and close(sums[2], 2067.1) and sums[3] == 105673 \
        and close(sums[4], 44.02)
    assert close(10 * 2067.1 - 1025 * 19.6, 581) and 10 * 105673 - 1025 ** 2 == 6105
    assert close(r, 0.993, 0.0005) and close(b, 0.0952, 0.00005) and close(a, -7.79, 0.01)
    assert close(a + b * 112, 2.86, 0.005)      # 2.864 with full coefficients
    assert close(-7.79 + 0.0952 * 112, 2.87, 0.005)   # 2.872 with the rounded ones
    a, b, r, sums = least_squares(WHOLESALE_X, WHOLESALE_Y)
    assert sums[0] == 790 and close(sums[1], 114.1) and close(sums[2], 13197.3) and sums[3] == 90764 \
        and close(sums[4], 1947.59)
    assert close(a, -6.196, 0.001) and close(b, 0.19933, 0.00001) and close(r, 0.853, 0.0005)
    assert close(a + 127 * b, 19.12, 0.005)
    # the producer (07a Your turn), from the sums in the class notes
    n, sx, sy, sxy, sxx, syy = 10, 1311, 24.6, 3284.9, 177253, 61.36
    num, dx, dy = n * sxy - sx * sy, n * sxx - sx ** 2, n * syy - sy ** 2
    assert close(num, 598.4) and dx == 53809 and close(dy, 8.44)
    b = num / dx
    a = sy / n - b * sx / n
    assert close(b, 0.0111, 0.00005) and close(a, 1.002, 0.001) and close(num / math.sqrt(dx * dy), 0.89, 0.005)
    assert close(a + 175 * b, 2.95, 0.005)
    assert close((12 * 3867 - 78 * 557) / (12 * 650 - 78 ** 2), 1.724, 0.0005)


# ================================================================ sequencing (05)

JOBS = {'A': (6, 8), 'B': (2, 6), 'C': (8, 18), 'D': (3, 15), 'E': (9, 25)}   # (processing days, due day)
TWO_MACHINE = {'J1': (5, 2), 'J2': (1, 6), 'J3': (9, 7), 'J4': (3, 8), 'J5': (10, 4)}


def evaluate(order):
    t, flow, late = 0, [], []
    for j in order:
        p, d = JOBS[j]
        t += p
        flow.append(t)
        late.append(max(0, t - d))
    return sum(flow) / len(flow), sum(late) / len(late), max(late), sum(1 for v in late if v > 0)


def johnson(jobs):
    front, back, rem = [], [], dict(jobs)
    while rem:
        j = min(rem, key=lambda k: (min(rem[k]), k))
        a, b = rem.pop(j)
        if a <= b:
            front.append(j)
        else:
            back.insert(0, j)
    return front + back


def two_machine(seq):
    t1 = t2 = 0
    rows = []
    for j in seq:
        a, b = TWO_MACHINE[j]
        s1 = t1
        t1 += a
        s2 = max(t1, t2)
        t2 = s2 + b
        rows.append((j, s1, t1, s2, t2))
    return t2, rows


def check_sequencing():
    assert evaluate('ABCDE') == (15.4, 1.8, 4, 3)
    spt = sorted(JOBS, key=lambda j: JOBS[j][0])
    edd = sorted(JOBS, key=lambda j: JOBS[j][1])
    assert ''.join(spt) == 'BDACE' and evaluate(spt) == (13.0, 1.4, 3, 3)
    assert ''.join(edd) == 'BADCE' and evaluate(edd) == (13.6, 0.8, 3, 2)
    cr = {j: d / p for j, (p, d) in JOBS.items()}
    assert close(cr['A'], 1.33) and close(cr['E'], 2.78)
    seq = johnson(TWO_MACHINE)
    assert seq == ['J2', 'J4', 'J3', 'J5', 'J1']
    span, rows = two_machine(seq)
    assert span == 30 and two_machine(list(TWO_MACHINE))[0] == 34
    assert min(two_machine(p)[0] for p in itertools.permutations(TWO_MACHINE)) == 30
    idle2 = span - sum(b for a, b in TWO_MACHINE.values())
    assert idle2 == 3
    return rows


# ================================================================ aggregate planning (08)

AGG_DEMAND = [1000, 1200, 1500, 1900, 1800, 1600]
HIRE, FIRE, HOLD, PER_WORKER = 300, 500, 2, 50


def check_aggregate():
    level = (sum(AGG_DEMAND) - 700 + 100) / 6
    assert level == 1400 and level / PER_WORKER == 28
    inv, ends = 700, []
    for d in AGG_DEMAND:
        inv += level - d
        ends.append(inv)
    assert ends == [1100, 1300, 1200, 700, 300, 100]
    level_cost = 8 * HIRE + HOLD * sum(ends)
    assert level_cost == 11800
    chase = [300, 1200, 1500, 1900, 1800, 1700]
    assert sum(chase) == sum(AGG_DEMAND) - 700 + 100
    workers = [p // PER_WORKER for p in chase]
    assert workers == [6, 24, 30, 38, 36, 34]
    prev, hires, fires = 20, 0, 0
    for w in workers:
        hires += max(0, w - prev)
        fires += max(0, prev - w)
        prev = w
    assert (hires, fires) == (32, 18)
    chase_cost = hires * HIRE + fires * FIRE + HOLD * 100
    assert chase_cost == 18800
    return ends


# ================================================================ capacity (09)

def check_capacity():
    design, effective, actual = 100, 80, 72
    assert actual / design == 0.72 and actual / effective == 0.9
    # rough-cut check: 3 machines x 2 shifts x 8 h x 5 days x 0.85 = 204 h a week
    cap = 3 * 2 * 8 * 5 * 0.85
    assert close(cap, 204)
    loads = [180, 230, 195, 250]
    assert [l > cap for l in loads] == [False, True, False, True]
    assert sum(loads) == 855 and close(4 * cap, 816) and close(sum(loads) - 4 * cap, 39)   # short overall
    spare1, spare3 = cap - loads[0], cap - loads[2]
    assert close(spare1, 24) and close(spare3, 9)
    assert close(loads[1] - spare1 - cap, 2) and close(loads[3] - spare3 - cap, 37)
    assert close(3 * 8 * 0.85, 20.4) and 2 * 20.4 > 37
    return cap, loads


# ================================================================ line balancing (10)

LB_T = {'A': 5, 'B': 3, 'C': 4, 'D': 6, 'E': 4, 'F': 5, 'G': 7}
LB_P = {'A': [], 'B': ['A'], 'C': ['A'], 'D': ['B'], 'E': ['C'], 'F': ['D', 'E'], 'G': ['F']}


def largest_candidate(c):
    done, stations = [], []
    while len(done) < len(LB_T):
        st, left = [], c
        while True:
            cand = [e for e in LB_T if e not in done and all(p in done for p in LB_P[e]) and LB_T[e] <= left]
            if not cand:
                break
            e = max(cand, key=lambda k: (LB_T[k], -ord(k)))
            st.append(e)
            done.append(e)
            left -= LB_T[e]
        stations.append(st)
    return stations


def check_line_balance():
    c = 480 / 40
    total = sum(LB_T.values())
    assert c == 12 and total == 34 and math.ceil(total / c) == 3
    st = largest_candidate(c)
    assert st == [['A', 'C', 'B'], ['D', 'E'], ['F', 'G']]
    eff = total / (len(st) * c)
    assert close(eff, 0.944, 0.0005) and close(1 - eff, 0.056, 0.0005)
    return st


# ================================================================ stock levels (11), ABC (14)

def check_stock_levels():
    rol = 70 * 15
    mx = rol + 1000 - 30 * 10
    mn = rol - 50 * 12
    assert (rol, mx, mn) == (1050, 1750, 450)
    assert (mn + mx) / 2 == 1100 and mn + 1000 / 2 == 950
    assert 50 * 4 == 200
    # 19: cycle counts a day
    assert close((400 * 12 + 1200 * 4 + 3400 * 2) / 240, 68.33, 0.005)
    return rol, mx, mn


ABC_ITEMS = [('P1', 1500, 12), ('P2', 350, 20), ('P3', 4000, 0.5), ('P4', 50, 100), ('P5', 1500, 1),
             ('P6', 800, 30), ('P7', 4000, 0.25), ('P8', 100, 8), ('P9', 800, 0.5), ('P10', 1500, 0.2)]


def check_abc():
    vals = sorted(((n, d * c) for n, d, c in ABC_ITEMS), key=lambda t: -t[1])
    total = sum(v for _, v in vals)
    assert total == 60000
    assert [n for n, _ in vals] == ['P6', 'P1', 'P2', 'P4', 'P3', 'P5', 'P7', 'P8', 'P9', 'P10']
    cum, rows = 0, []
    for n, v in vals:
        cum += v
        rows.append((n, v, 100 * v / total, 100 * cum / total))
    assert close(rows[1][3], 70) and close(rows[3][3], 90) and close(rows[-1][3], 100)
    return rows


# ================================================================ EOQ (13), discounts (15)

def eoq(d, s, h):
    return math.sqrt(2 * d * s / h)


def check_eoq():
    q = eoq(10000, 50, 2)
    assert close(q, 707.1, 0.01) and close(10000 / q, 14.14, 0.01)
    q = eoq(5000, 40, 5)
    assert close(q, 282.84, 0.005)
    assert close(q / 2 * 5 + 5000 / q * 40, 1414.21, 0.01)
    q = eoq(9600, 75, 16)
    assert close(q, 300) and 9600 / q == 32 and 150 * 16 + 32 * 75 == 4800 and 288 / 32 == 9
    # how forgiving the curve is: 20 % above Q* costs under 2 % more
    q = eoq(10000, 50, 2)
    tc = lambda x: x / 2 * 2 + 10000 / x * 50  # noqa: E731
    assert close(tc(1.2 * q) / tc(q), 1.0167, 0.0001)


def check_discounts():
    d, s, i = 25000, 100, 0.30
    tmc = lambda q, p: q / 2 * i * p + d / q * s + d * p  # noqa: E731
    q1 = eoq(d, s, i * 20.90)
    q2 = eoq(d, s, i * 20.95)
    assert close(q1, 893.0, 0.1) and close(q2, 891.93, 0.01) and q1 < 1000 and 500 <= q2 < 1000
    assert close(tmc(q2, 20.95), 529355.80, 0.05)
    assert close(tmc(1000, 20.90), 528135.0, 0.01)
    return tmc


# ================================================================ MRP (16)

def check_mrp():
    # X needs 2 A and 1 B; A needs 3 C. Lead times X 1, A 2, B 1, C 1 week. 50 X due in week 6.
    x_net, x_rel = 50, 5
    a_gross = 2 * 50
    a_net = a_gross - 20
    a_rel = x_rel - 2
    b_net, b_rel = 50, x_rel - 1
    c_gross = 3 * a_net
    c_net = c_gross - 30
    c_rel = a_rel - 1
    assert (a_net, a_rel, b_rel, c_gross, c_net, c_rel) == (80, 3, 4, 240, 210, 2)
    # lot sizing: order Rs 50, carry Rs 0.10 per unit per week, charged on stock left at the end of each week
    net = [80, 100, 90, 60, 110, 90]
    s, h = 50, 0.10

    def cost(orders):
        stock, carry = 0, 0
        for wk, need in enumerate(net):
            stock += orders.get(wk, 0) - need
            assert stock >= 0
            carry += h * stock
        return round(carry + s * len(orders), 2)
    assert cost({k: v for k, v in enumerate(net)}) == 300
    q = eoq(sum(net) / 6, s, h)
    assert close(q, 297.2, 0.05)
    assert cost({0: 297, 3: 297}) == 184.3
    assert cost({0: 330, 4: 200}) == 155.0
    # least total cost: extend each lot while carrying stays below the order cost
    assert close(h * (100 * 1 + 90 * 2), 28) and close(h * (100 + 180 + 180), 46) \
        and close(h * (100 + 180 + 180 + 110 * 4), 90)


# ================================================================ kanban (17), DRP (18)

def check_kanban():
    n = 500 * 0.5 * 1.10 / 25
    assert close(n, 11)


DRP_LAGOS = [120, 120, 130, 130, 140, 140]
DRP_ABUJA = [80, 80, 90, 90, 90, 100]


def drp(forecast, on_hand, ss, q, lt):
    """Planned receipts and planned order releases for one depot: order q whenever stock would fall below ss."""
    stock, receipts, releases = on_hand, [0] * len(forecast), [0] * len(forecast)
    ends = []
    for t, f in enumerate(forecast):
        if stock - f < ss:
            receipts[t] = q
            if t - lt >= 0:
                releases[t - lt] = q
            stock += q
        stock -= f
        ends.append(stock)
    return receipts, releases, ends


def check_drp():
    rl, ol, el = drp(DRP_LAGOS, 300, 50, 300, 1)
    ra, oa, ea = drp(DRP_ABUJA, 200, 40, 250, 2)
    assert rl == [0, 0, 300, 0, 300, 0] and ol == [0, 300, 0, 300, 0, 0] and el == [180, 60, 230, 100, 260, 120]
    assert ra == [0, 0, 250, 0, 250, 0] and oa == [250, 0, 250, 0, 0, 0] and ea == [120, 40, 200, 110, 270, 170]
    central = [a + b for a, b in zip(ol, oa)]
    assert central == [250, 300, 250, 300, 0, 0]
    return central


# ================================================================ OR 18a: EPQ, ROP, newsvendor, (Q, R)

def check_or18a():
    d, p, h, s, D = 200, 800, 1, 45, 48000
    q = eoq(D, s, h) * math.sqrt(p / (p - d))
    assert close(q, 2400) and close(q * (1 - d / p), 1800) and close(q / d, 12) and close(q / p, 3)
    assert close(q / 2 * (1 - d / p) * h + D / q * s, 1800)
    # restaurant sauce: 50 jars a week, sd 3, lead time 2 weeks, 10 % risk
    rop = 50 * 2 + 1.28 * math.sqrt(2 * 9)
    assert close(rop, 105.43) and math.ceil(rop) == 106
    # variable lead time: same sauce but lead time mean 2 weeks, sd 0.5 week
    rop2 = 100 + 1.28 * math.sqrt(2 * 9 + 50 ** 2 * 0.25)
    assert close(rop2, 132.46, 0.005) and math.ceil(rop2) == 133
    # newsvendor
    cs, ce = 75 - 30, 30 - 5
    sl = cs / (cs + ce)
    assert close(sl, 0.643, 0.0005) and close(300 + 0.36 * 20, 307.2)
    # (Q, R) TV sets
    mu, sd, L, z = 44.58, 32.05, 2, 1.88
    hw = 0.18 * 250 / 52
    assert close(hw, 0.87, 0.006)
    R = mu * L + z * math.sqrt(L) * sd
    Q = math.sqrt(2 * mu * 4500 / 0.87)
    assert close(mu * L, 89.16) and close(z * math.sqrt(L) * sd, 85.21, 0.005) and close(R, 174.37, 0.005)
    assert math.ceil(R) == 175 and round(Q) == 679 and math.ceil(R) + round(Q) == 854
    # periodic review: review every 4 weeks, lead time 2 weeks, same demand
    S = (4 + 2) * mu + z * math.sqrt(6) * sd
    assert close(S, 415.07, 0.005) and close(6 * mu, 267.48) and math.ceil(S) == 416
    assert close(z * math.sqrt(6) * sd, 147.59, 0.005)
    assert close(1800 * (1 - 200 / 600), 1200) and (50 - 20) / ((50 - 20) + (20 - 10)) == 0.75
    return R, Q, S


# ================================================================ drawing

def draw_volume_variety():
    s = Svg(640, 400, 'The volume–variety matrix: job production at high variety and low volume, then batch, mass '
                      'and continuous production as volume rises and variety falls')
    s.line(90, 340, 600, 340, width=1.6)
    s.line(90, 340, 90, 40, width=1.6)
    s.text(345, 380, 'Variety of products  (high  →  low)', size=13)
    s.add('<text x="40" y="190" font-size="13" fill="#1f2937" text-anchor="middle" '
          'font-family="system-ui, sans-serif" transform="rotate(-90 40 190)">Volume  (low  →  high)</text>')
    boxes = [('Job / unit', 'one-off to order', 'boilers, tailoring', 110, 260, BLUE),
             ('Batch', 'lots, with set-ups', 'printing, drugs, parts', 230, 195, GREEN),
             ('Mass / flow', 'standard items, line', 'cars, bottling', 350, 130, ORANGE),
             ('Continuous', 'one flow, non-stop', 'refinery, cement', 470, 65, PURPLE)]
    for name, sub, eg, x, y, c in boxes:
        s.rect(x, y, 120, 64, c, opacity=0.15, stroke=c, width=1.4)
        s.text(x + 60, y + 22, name, size=13, weight='bold')
        s.text(x + 60, y + 40, sub, size=10.5, color=GREY)
        s.text(x + 60, y + 55, eg, size=10.5, color=GREY)
    s.text(470, 300, 'Flexibility and unit cost fall', size=11, color=GREY)
    s.text(470, 316, 'as you move up the diagonal', size=11, color=GREY)
    s.save('ssg439-volume-variety.svg', OUT)


def draw_ppc_stages():
    s = Svg(720, 250, 'The three stages of production planning and control: planning (pre-planning and active '
                      'planning), action (dispatching and progressing), and control (reporting and correcting), with '
                      'feedback from control to the next plan')
    stages = [('Planning', ['pre-planning: design, forecast,', 'process planning', 'active: routing, loading,',
                            'scheduling, materials']), ('Action', ['dispatching: release orders,', 'materials, tools',
                                                                   'progressing: follow-up', 'and expediting']),
              ('Control', ['status reports, inspection', 'material, tool, quality,', 'labour and cost control',
                           'corrective action'])]
    cols = [BLUE, ORANGE, GREEN]
    for i, (t, lines) in enumerate(stages):
        x = 30 + 235 * i
        s.rect(x, 40, 190, 140, cols[i], opacity=0.13, stroke=cols[i], width=1.5)
        s.text(x + 95, 64, t, size=15, weight='bold')
        for k, ln in enumerate(lines):
            s.text(x + 95, 92 + 20 * k, ln, size=11.5, color=GREY)
        if i < 2:
            s.line(x + 192, 110, x + 232, 110, width=2)
            s.path(f'M {x + 232} 110 l -8 -5 l 0 10 z', INK, width=1, fill=INK)
    s.path('M 595 182 L 595 220 L 125 220 L 125 182', GREY, width=1.6, dash='6 4')
    s.path('M 125 182 l -5 9 l 10 0 z', GREY, width=1, fill=GREY)
    s.text(360, 238, 'feedback: what control learns improves the next plan', size=12, color=GREY)
    s.save('ssg439-ppc-stages.svg', OUT)


ROUTE = [('10', 'Cut bar to 210 mm', 'Saw S1', '10', '2.0', 'stop gauge'),
         ('20', 'Turn diameters and face', 'Lathe L3', '30', '6.5', 'chuck, tool T12'),
         ('30', 'Mill keyway', 'Mill M2', '25', '4.0', 'keyway jig J4'),
         ('40', 'Heat treat', 'Furnace F1', '15', '3.0', 'tray'),
         ('50', 'Grind bearing seats', 'Grinder G1', '20', '5.0', 'centres'),
         ('60', 'Final inspection', 'QC bench', '0', '1.5', 'micrometer')]


def draw_route_sheet():
    s = Svg(720, 300, 'A route sheet for a drive shaft: six operations in order, each with its work centre, set-up '
                      'time, run time per piece in minutes, and the tools or fixtures needed')
    s.text(360, 28, 'ROUTE SHEET   Part: drive shaft DS-40   Material: 40 mm steel bar   Lot: 50', size=13,
           weight='bold')
    heads = ['Op', 'Operation', 'Work centre', 'Set-up (min)', 'Run (min/pc)', 'Tools / fixtures']
    xs = [30, 70, 265, 375, 480, 585]
    s.rect(20, 42, 680, 28, BLUE, opacity=0.15)
    for x, hd in zip(xs, heads):
        s.text(x, 61, hd, size=12, anchor='start', weight='bold')
    for i, row in enumerate(ROUTE):
        y = 92 + 30 * i
        if i % 2:
            s.rect(20, y - 19, 680, 30, LIGHT, opacity=0.6)
        for x, v in zip(xs, row):
            s.text(x, y, v, size=12, anchor='start')
    s.line(20, 72 + 30 * len(ROUTE), 700, 72 + 30 * len(ROUTE), color=GREY, width=1)
    s.text(360, 290, 'Routing fixes the path; loading and scheduling then decide which machine and when.', size=12,
           color=GREY)
    s.save('ssg439-route-sheet.svg', OUT)


def draw_material_cycle():
    s = Svg(720, 440, 'The material control cycle: stock reaches the re-order level and a purchase requisition is '
                      'raised; purchasing places an order; receiving; inspection; storage and records; issue to '
                      'production; records posted and stock reviewed, which starts the cycle again')
    steps = ['Re-order level reached:\npurchase requisition', 'Purchasing picks supplier,\nplaces order',
             'Receiving: goods in,\nreceiving report', 'Inspection: quality\nand quantity',
             'Storage: bin cards and\nstores records updated', 'Issue to production\nagainst requisition',
             'Records posted,\nstock levels reviewed']
    cx, cy, r = 360, 222, 165
    cols = [BLUE, PURPLE, ORANGE, RED, GREEN, BLUE, GREY]
    pts = []
    for i, t in enumerate(steps):
        ang = -math.pi / 2 + 2 * math.pi * i / len(steps)
        x, y = cx + 1.5 * r * math.cos(ang), cy + r * math.sin(ang)
        pts.append((x, y))
    for i in range(len(pts)):
        x1, y1 = pts[i]
        x2, y2 = pts[(i + 1) % len(pts)]
        mx, my = x1 + 0.5 * (x2 - x1), y1 + 0.5 * (y2 - y1)
        s.line(x1, y1, x2, y2, color=LIGHT, width=3)
        s.circle(mx, my, 4, GREY)
    for i, ((x, y), t) in enumerate(zip(pts, steps)):
        s.rect(x - 85, y - 22, 170, 44, '#ffffff', stroke=cols[i], width=1.6)
        a, b = t.split('\n')
        s.text(x, y - 4, f'{i + 1}. {a}', size=11, weight='bold')
        s.text(x, y + 13, b, size=11)
    s.text(cx, cy + 5, 'clockwise', size=12, color=GREY)
    s.save('ssg439-material-cycle.svg', OUT)


def draw_johnson(rows):
    s = Svg(720, 230, "Gantt chart of Johnson's sequence J2, J4, J3, J5, J1 on two machines: machine 1 runs "
                      'without a gap to day 28; machine 2 waits only at the start and finishes on day 30')
    p = Plot(s, 110, 40, 580, 120, 0, 30, 0, 2)
    cols = {'J1': BLUE, 'J2': GREEN, 'J3': ORANGE, 'J4': PURPLE, 'J5': RED}
    for x in range(0, 31, 5):
        px, _ = p.P(x, 0)
        s.line(px, 40, px, 160, color=LIGHT, width=0.8)
        s.text(px, 178, str(x), size=11, color=GREY)
    s.text(400, 200, 'days', size=12)
    for lane, name in [(1.5, 'Machine 1'), (0.5, 'Machine 2')]:
        _, py = p.P(0, lane)
        s.text(100, py + 5, name, size=12, anchor='end', weight='bold')
    for j, a0, a1, b0, b1 in rows:
        for lane, (u, v) in [(1.5, (a0, a1)), (0.5, (b0, b1))]:
            x0, y0 = p.P(u, lane + 0.35)
            x1, y1 = p.P(v, lane - 0.35)
            s.rect(x0, y0, x1 - x0, y1 - y0, cols[j], opacity=0.8)
            s.text((x0 + x1) / 2, (y0 + y1) / 2 + 4, j, size=11, color='#ffffff', weight='bold')
    s.text(400, 222, 'Makespan 30 days (34 in the order J1 to J5). Machine 2 idles 3 days in all: 0–1, 22–23 and 27–28.',
           size=11.5, color=GREY)
    s.save('ssg439-johnson-gantt.svg', OUT)


def draw_demand_components():
    s = Svg(720, 210, 'Four components of demand drawn over time: a trend that rises steadily, a seasonal pattern '
                      'that repeats every year, a cycle lasting several years, and random variation with no pattern')
    import random
    rng = random.Random(4)
    panels = [('Trend', lambda t: 2 + 0.25 * t),
              ('Seasonal', lambda t: 4 + 1.6 * math.sin(2 * math.pi * t / 4)),
              ('Cycle', lambda t: 4 + 1.8 * math.sin(2 * math.pi * t / 16)),
              ('Random', lambda t: 4 + rng.uniform(-1.8, 1.8))]
    for i, (name, f) in enumerate(panels):
        x = 20 + 175 * i
        p = Plot(s, x + 10, 40, 150, 120, 0, 16, 0, 8)
        s.line(x + 10, 160, x + 160, 160, width=1.3)
        s.line(x + 10, 40, x + 10, 160, width=1.3)
        pts = [(t / 2, f(t / 2)) for t in range(33)]
        p.curve(pts, [BLUE, GREEN, ORANGE, RED][i], width=2.2)
        s.text(x + 85, 30, name, size=13, weight='bold')
        s.text(x + 85, 180, 'time', size=11, color=GREY)
    s.save('ssg439-demand-components.svg', OUT)


def draw_forecast_process():
    s = Svg(720, 400, 'The forecasting process as a flow chart: purpose, collect data, plot and look for patterns, '
                      'choose a model, compute forecasts for the past, check accuracy; if not acceptable go back and '
                      'choose again, if acceptable forecast the planning horizon, adjust with judgement, and monitor')
    steps = ['1. Identify the purpose', '2. Collect historical data', '3. Plot data, find patterns',
             '4. Select a model', '5. Forecast the past periods', '6. Measure accuracy']
    for i, t in enumerate(steps):
        y = 20 + 52 * i
        s.rect(40, y, 230, 36, BLUE, opacity=0.13, stroke=BLUE, width=1.3)
        s.text(155, y + 23, t, size=12.5)
        if i < len(steps) - 1:
            s.line(155, y + 36, 155, y + 52, width=1.6)
    # decision diamond
    dx, dy = 155, 20 + 52 * 6 + 22
    s.path(f'M {dx} {dy - 24} L {dx + 70} {dy} L {dx} {dy + 24} L {dx - 70} {dy} Z', ORANGE, width=1.5,
           fill='#fef3c7')
    s.line(155, 20 + 52 * 5 + 36, 155, dy - 24, width=1.6)
    s.text(dx, dy + 4, 'Acceptable?', size=12, weight='bold')
    s.path(f'M {dx - 70} {dy} L 20 {dy} L 20 {20 + 3 * 52 + 18} L 40 {20 + 3 * 52 + 18}', RED, width=1.6)
    s.text(30, dy - 8, 'No', size=12, color=RED, weight='bold', anchor='start')
    s.text(310, 34, 'Yes:', size=12, color=GREEN, weight='bold', anchor='start')
    s.path(f'M {dx + 70} {dy} L 300 {dy} L 300 38 L 400 38', GREEN, width=1.6)
    right = ['7. Forecast the planning horizon', '8. Adjust with judgement and', '    market information',
             '9. Monitor results, track errors']
    s.rect(400, 20, 290, 36, GREEN, opacity=0.13, stroke=GREEN, width=1.3)
    s.text(545, 43, right[0], size=12.5)
    s.line(545, 56, 545, 80, width=1.6)
    s.rect(400, 80, 290, 46, GREEN, opacity=0.13, stroke=GREEN, width=1.3)
    s.text(545, 100, right[1], size=12.5)
    s.text(545, 117, 'market information', size=12.5)
    s.line(545, 126, 545, 150, width=1.6)
    s.rect(400, 150, 290, 36, GREEN, opacity=0.13, stroke=GREEN, width=1.3)
    s.text(545, 173, right[3], size=12.5)
    s.text(545, 212, 'feedback: rising errors send you back to step 4', size=11.5, color=GREY)
    s.save('ssg439-forecast-process.svg', OUT)


def draw_smoothing(fs):
    s = Svg(640, 330, 'Service calls January to December (dots) with the exponential smoothing forecasts for alpha '
                      '0.3 (line) starting from 37 in February; the forecast lags the rising demand and reaches 51.79 '
                      'for next January')
    p = Plot(s, 80, 30, 520, 230, 0.5, 13.5, 30, 60)
    p.axes(range(1, 14), range(30, 61, 10), 'month (13 = next January)', 'service calls')
    p.curve([(m + 2, f) for m, f in enumerate(fs)], ORANGE, width=2.5)
    for m, a in enumerate(SERVICE):
        p.dot(m + 1, a, BLUE)
    p.dot(13, fs[-1], ORANGE, r=6)
    x, y = p.P(13, fs[-1])
    s.text(x, y + 24, '51.79', size=12, color=ORANGE, weight='bold')
    s.text(150, 52, '● actual demand', size=12, color=BLUE, anchor='start')
    s.text(150, 70, '— smoothed forecast, α = 0.3', size=12, color=ORANGE, anchor='start')
    s.save('ssg439-smoothing.svg', OUT)


def draw_regression():
    a, b, r, _ = least_squares(APPLE_X, APPLE_Y)
    s = Svg(640, 340, 'Apple sales against the economic index for ten periods, with the least-squares line '
                      'Y = -7.79 + 0.0952x; the points lie close to the line (r = 0.993), and at x = 112 the line '
                      'gives 2.86')
    p = Plot(s, 80, 30, 520, 240, 85, 125, 0, 4)
    p.axes(range(85, 126, 5), range(0, 5), 'economic index x', 'sales Y (₦10,000)')
    p.curve([(86, a + b * 86), (124, a + b * 124)], ORANGE, width=2.2)
    for x, y in zip(APPLE_X, APPLE_Y):
        p.dot(x, y, BLUE)
    p.dot(112, a + b * 112, RED, r=6)
    px, py = p.P(112, a + b * 112)
    s.line(px, py, px, 270, color=RED, width=1.2, dash='4 3')
    s.text(px + 10, py + 18, 'x = 112: Y = 2.86', size=12, color=RED, anchor='start', weight='bold')
    s.text(110, 56, 'Y = −7.79 + 0.0952x,  r = 0.993', size=13, color=ORANGE, anchor='start', weight='bold')
    s.save('ssg439-regression.svg', OUT)


def draw_aggregate(ends):
    s = Svg(640, 340, 'Level plan: production is 1400 every month (line) while demand rises from 1000 to 1900 '
                      '(bars); stock built in months 1 and 2 is drawn down from month 3, ending at 100')
    p = Plot(s, 80, 50, 520, 220, 0.4, 6.6, 0, 2400)
    p.axes(range(1, 7), range(0, 2401, 500), 'month', 'units')
    for m, d in enumerate(AGG_DEMAND, 1):
        x0, y0 = p.P(m - 0.3, d)
        x1, y1 = p.P(m + 0.3, 0)
        s.rect(x0, y0, x1 - x0, y1 - y0, BLUE, opacity=0.35)
        s.text((x0 + x1) / 2, p.P(0, 2150)[1], str(d), size=11, color=BLUE, weight='bold')
        xe, ye = p.P(m, ends[m - 1])
        s.circle(xe, ye, 5, GREEN, '#ffffff')
    p.curve([(0.5, 1400), (6.5, 1400)], ORANGE, width=2.5)
    p.curve([(m, e) for m, e in enumerate(ends, 1)], GREEN, width=1.8, dash='5 4')
    s.text(100, 40, '▬ demand', size=12, color=BLUE, anchor='start')
    s.text(200, 40, '— level output 1400', size=12, color=ORANGE, anchor='start')
    s.text(360, 40, '● closing stock', size=12, color=GREEN, anchor='start')
    s.save('ssg439-aggregate.svg', OUT)


def draw_capacity(cap, loads):
    s = Svg(640, 320, 'Load profile for four weeks against available capacity of 204 hours: weeks 2 and 4 are '
                      'overloaded (230 and 250 hours), weeks 1 and 3 fit')
    p = Plot(s, 80, 30, 520, 220, 0.4, 4.6, 0, 300)
    p.axes(range(1, 5), range(0, 301, 50), 'week', 'machine hours')
    for w, ld in enumerate(loads, 1):
        x0, y0 = p.P(w - 0.3, ld)
        x1, y1 = p.P(w + 0.3, 0)
        c = RED if ld > cap else GREEN
        s.rect(x0, y0, x1 - x0, y1 - y0, c, opacity=0.5)
        s.text((x0 + x1) / 2, y1 - 12, str(ld), size=12, color='#ffffff', weight='bold')
    p.curve([(0.5, cap), (4.5, cap)], INK, width=2, dash='7 4')
    x, y = p.P(0.5, cap)
    s.text(x + 4, y - 8, 'capacity 204 h', size=12, anchor='start')
    s.save('ssg439-capacity-load.svg', OUT)


def draw_line_balance(st):
    s = Svg(720, 300, 'Precedence diagram for seven tasks A to G with times in minutes; with a 12-minute cycle the '
                      'largest-candidate rule puts A, C, B in station 1, D, E in station 2 and F, G in station 3')
    pos = {'A': (70, 150), 'B': (200, 90), 'C': (200, 210), 'D': (330, 90), 'E': (330, 210), 'F': (460, 150),
           'G': (590, 150)}
    cols = [BLUE, ORANGE, GREEN]
    for k, members in enumerate(st):
        xs = [pos[m][0] for m in members]
        ys = [pos[m][1] for m in members]
        s.rect(min(xs) - 42, min(ys) - 42, max(xs) - min(xs) + 84, max(ys) - min(ys) + 84, cols[k], opacity=0.1,
               stroke=cols[k], width=1.4)
        load = sum(LB_T[m] for m in members)
        s.text((min(xs) + max(xs)) / 2, max(ys) + 60, f'Station {k + 1}: {load} min', size=12, color=cols[k],
               weight='bold')
    for e, ps in LB_P.items():
        for q in ps:
            x1, y1 = pos[q]
            x2, y2 = pos[e]
            dx, dy = x2 - x1, y2 - y1
            L = math.hypot(dx, dy)
            ux, uy = dx / L, dy / L
            s.line(x1 + 24 * ux, y1 + 24 * uy, x2 - 26 * ux, y2 - 26 * uy, width=1.6)
            tx, ty = x2 - 26 * ux, y2 - 26 * uy
            s.path(f'M {tx:.1f} {ty:.1f} L {tx - 8 * ux - 4 * uy:.1f} {ty - 8 * uy + 4 * ux:.1f} '
                   f'L {tx - 8 * ux + 4 * uy:.1f} {ty - 8 * uy - 4 * ux:.1f} Z', INK, width=1, fill=INK)
    for e, (x, y) in pos.items():
        s.circle(x, y, 22, '#ffffff', INK)
        s.text(x, y - 1, e, size=14, weight='bold')
        s.text(x, y + 14, f'{LB_T[e]}', size=11, color=GREY)
    s.text(360, 26, 'Cycle time 12 min (480 min ÷ 40 units); total work 34 min; efficiency 94.4 %', size=12,
           color=GREY)
    s.save('ssg439-line-balance.svg', OUT)


def draw_stock_levels(rol, mx, mn):
    s = Svg(640, 340, 'Stock over time as a saw-tooth: it falls with use, and an order placed at the re-order level '
                      '1050 arrives a lead time later; the maximum (1750), re-order (1050), minimum (450) and danger '
                      '(200) levels are drawn across')
    p = Plot(s, 80, 30, 470, 250, 0, 60, 0, 2000)
    p.axes(range(0, 61, 10), range(0, 2001, 500), 'days', 'units in stock')
    pts = [(0, 1500)]
    # normal use 50 a day, lead time 12 days, order 1000
    t, stock = 0, 1500
    while t < 60:
        tr = t + (stock - rol) / 50
        arr = tr + 12
        pts += [(tr, rol), (min(arr, 60), rol - 50 * (min(arr, 60) - tr))]
        if arr >= 60:
            break
        stock = rol - 50 * 12 + 1000
        pts.append((arr, stock))
        t = arr
    p.curve(pts, BLUE, width=2.4)
    for v, name, c in [(mx, 'maximum 1750', RED), (rol, 're-order 1050', ORANGE), (mn, 'minimum 450', GREEN),
                       (200, 'danger 200', RED)]:
        p.curve([(0, v), (60, v)], c, width=1.3, dash='6 4')
        x, y = p.P(60, v)
        s.text(x + 6, y + 4, name, size=11.5, color=c, anchor='start')
    s.save('ssg439-stock-levels.svg', OUT)


def draw_planning_levels():
    s = Svg(640, 330, 'Planning levels from long range to day to day: business and resource planning over years, '
                      'aggregate planning over months, the master production schedule and material plans over weeks, '
                      'and shop-floor scheduling and control over days')
    levels = [('Long range (years)', 'business plan, products, facilities, resource planning', PURPLE),
              ('Medium range (3–18 months)', 'sales and operations / aggregate plan, workforce', BLUE),
              ('Short range (weeks)', 'master production schedule, MRP, rough-cut capacity', GREEN),
              ('Day to day', 'scheduling, dispatching, follow-up, control', ORANGE)]
    for i, (t, sub, c) in enumerate(levels):
        w = 380 + 70 * i
        x = 320 - w / 2
        y = 20 + 72 * i
        s.rect(x, y, w, 60, c, opacity=0.15, stroke=c, width=1.5)
        s.text(320, y + 25, t, size=13.5, weight='bold')
        s.text(320, y + 45, sub, size=11.5, color=GREY)
    s.text(320, 318, 'Each level works inside the limits set by the one above; detail grows as the horizon shrinks.',
           size=11.5, color=GREY)
    s.save('ssg439-planning-levels.svg', OUT)


def draw_eoq():
    d, sc, h = 10000, 50, 2
    q = eoq(d, sc, h)
    s = Svg(640, 340, 'Annual costs against order quantity for D = 10,000, S = ₦50, H = ₦2: holding cost rises '
                      'in a straight line, ordering cost falls, and the total is lowest at Q = 707 where the two are '
                      'equal at ₦707 each')
    p = Plot(s, 80, 30, 500, 250, 0, 2000, 0, 3000)
    p.axes(range(0, 2001, 500), range(0, 3001, 1000), 'order quantity Q', 'cost per year (₦)')
    p.curve([(x, x / 2 * h) for x in range(0, 2001, 50)], BLUE, width=2)
    p.curve([(x, d / x * sc) for x in range(170, 2001, 10)], GREEN, width=2)
    p.curve([(x, x / 2 * h + d / x * sc) for x in range(200, 2001, 10)], ORANGE, width=2.6)
    p.dot(q, q, RED, r=6)
    x, y = p.P(q, 2 * q)
    s.line(x, y, x, 280, color=RED, width=1.2, dash='4 3')
    p.dot(q, 2 * q, RED, r=6)
    s.text(x + 8, y - 8, 'Q* = 707, TC = ₦1414', size=12, color=RED, anchor='start', weight='bold')
    s.text(470, 60, '— total', size=12, color=ORANGE, anchor='start')
    s.text(470, 78, '— holding (Q/2)H', size=12, color=BLUE, anchor='start')
    s.text(470, 96, '— ordering (D/Q)S', size=12, color=GREEN, anchor='start')
    s.save('ssg439-eoq-costs.svg', OUT)


def draw_abc(rows):
    s = Svg(640, 340, 'ABC analysis of ten items: two items (20 % of items) give 70 % of annual value (class A), '
                      'the next two give 20 % (class B), and the last six (60 % of items) only 10 % (class C)')
    p = Plot(s, 80, 30, 500, 240, 0, 10, 0, 100)
    p.axes(range(0, 11), range(0, 101, 20), 'number of items, largest value first', 'cumulative % of value')
    cols = [BLUE] * 2 + [ORANGE] * 2 + [GREEN] * 6
    for i, (n, v, pc, cum) in enumerate(rows):
        x0, y0 = p.P(i + 0.15, pc)
        x1, y1 = p.P(i + 0.85, 0)
        s.rect(x0, y0, x1 - x0, y1 - y0, cols[i], opacity=0.45)
        s.text((x0 + x1) / 2, y0 - 5, n, size=10, color=GREY)
    p.curve([(0, 0)] + [(i + 1, r[3]) for i, r in enumerate(rows)], INK, width=2.2)
    for i, r in enumerate(rows):
        p.dot(i + 1, r[3], INK, r=3.5)
    for x0, x1, t, c in [(0, 2, 'A: 70 %', BLUE), (2, 4, 'B: 20 %', ORANGE), (4, 10, 'C: 10 %', GREEN)]:
        a, _ = p.P(x0, 0)
        b, _ = p.P(x1, 0)
        s.text((a + b) / 2, 52 if x0 else 120, t, size=13, color=c, weight='bold')
    s.save('ssg439-abc.svg', OUT)


def draw_discount(tmc):
    s = Svg(640, 340, 'Total cost of tyres against order quantity under three price breaks: each price has its own '
                      'curve, valid only in its range; the lowest feasible point is at the 1000 break, below the '
                      '₦20.95 curve at its EOQ of 892')
    p = Plot(s, 90, 30, 480, 240, 200, 1600, 525000, 555000)
    p.axes(range(200, 1601, 200), range(525000, 555001, 5000), 'order quantity Q', 'total cost (₦)',
           yfmt=lambda v: f'{v // 1000}k')
    for lo, hi, price, c in [(200, 499, 21.60, RED), (500, 999, 20.95, BLUE), (1000, 1600, 20.90, GREEN)]:
        p.curve([(q, tmc(q, price)) for q in range(lo, hi + 1, 10)], c, width=2.6)
        x, y = p.P(lo, tmc(lo, price))
    p.dot(892, tmc(891.93, 20.95), BLUE, r=6)
    p.dot(1000, tmc(1000, 20.90), GREEN, r=6)
    x, y = p.P(892, tmc(891.93, 20.95))
    s.text(x - 6, y + 22, 'EOQ 892: ₦529,356', size=11.5, color=BLUE, anchor='end', weight='bold')
    x, y = p.P(1000, tmc(1000, 20.90))
    s.text(x + 8, y - 12, 'Q = 1000: ₦528,135 (best)', size=11.5, color=GREEN, anchor='start', weight='bold')
    s.text(480, 52, '₦21.60 (1–499)', size=11.5, color=RED, anchor='start')
    s.text(480, 68, '₦20.95 (500–999)', size=11.5, color=BLUE, anchor='start')
    s.text(480, 84, '₦20.90 (1000+)', size=11.5, color=GREEN, anchor='start')
    s.save('ssg439-discount.svg', OUT)


def draw_bom():
    s = Svg(560, 300, 'Bill of materials for product X: level 0 is X (lead time 1 week); level 1 is 2 of part A '
                      '(lead time 2) and 1 of part B (lead time 1); level 2 is 3 of part C for each A (lead time 1)')
    nodes = {'X': (280, 50, 'X', 'LT 1 wk'), 'A': (170, 150, 'A (2)', 'LT 2 wk'), 'B': (390, 150, 'B (1)', 'LT 1 wk'),
             'C': (170, 250, 'C (3)', 'LT 1 wk')}
    for a, b in [('X', 'A'), ('X', 'B'), ('A', 'C')]:
        s.line(nodes[a][0], nodes[a][1] + 22, nodes[b][0], nodes[b][1] - 22, width=1.6)
    for k, (x, y, t, lt) in nodes.items():
        s.rect(x - 60, y - 22, 120, 44, BLUE if k == 'X' else GREEN, opacity=0.15, stroke=INK, width=1.3)
        s.text(x, y - 2, t, size=14, weight='bold')
        s.text(x, y + 15, lt, size=11, color=GREY)
    for y, t in [(50, 'Level 0'), (150, 'Level 1'), (250, 'Level 2')]:
        s.text(30, y + 4, t, size=12, color=GREY, anchor='start')
    s.text(470, 255, '(n) = quantity per parent', size=11, color=GREY)
    s.save('ssg439-bom.svg', OUT)


def draw_kanban():
    s = Svg(720, 260, 'A two-bin pull loop: the downstream station uses a container, sends its empty container and '
                      'card back upstream, and the card authorises the upstream station to make exactly one more '
                      'container; nothing is made without a card')
    boxes = [(60, 'Upstream station', 'makes parts only when\na card arrives', GREEN),
             (290, 'Kanban buffer', 'full containers,\neach with a card', ORANGE),
             (520, 'Downstream station', 'uses parts as the\ncustomer pulls', BLUE)]
    for x, t, sub, c in boxes:
        s.rect(x, 70, 150, 80, c, opacity=0.15, stroke=c, width=1.5)
        s.text(x + 75, 98, t, size=13, weight='bold')
        a, b = sub.split('\n')
        s.text(x + 75, 118, a, size=11, color=GREY)
        s.text(x + 75, 134, b, size=11, color=GREY)
    for x1, x2 in [(212, 288), (442, 518)]:
        s.line(x1, 100, x2, 100, width=2)
        s.path(f'M {x2} 100 l -9 -5 l 0 10 z', INK, width=1, fill=INK)
    s.text(370, 60, 'full containers move forward  →', size=12)
    s.path('M 595 152 L 595 205 L 135 205 L 135 152', RED, width=2, dash='7 4')
    s.path('M 135 152 l -5 9 l 10 0 z', RED, width=1, fill=RED)
    s.text(365, 225, '←  empty container + card go back: the signal to make one more', size=12, color=RED)
    s.text(360, 30, 'Number of kanbans = (demand × lead time × (1 + safety)) ÷ container size', size=12.5,
           weight='bold')
    s.save('ssg439-kanban.svg', OUT)


def draw_drp(central):
    s = Svg(640, 300, 'Distribution requirements planning: the planned orders of the Lagos and Abuja depots add up '
                      'to the gross requirements of the central warehouse (250, 300, 250, 300 in weeks 1 to 4), which '
                      'in turn feed the factory master schedule')
    s.rect(240, 20, 160, 50, PURPLE, opacity=0.15, stroke=PURPLE, width=1.5)
    s.text(320, 42, 'Factory', size=14, weight='bold')
    s.text(320, 60, 'master schedule', size=11, color=GREY)
    s.rect(220, 115, 200, 60, BLUE, opacity=0.15, stroke=BLUE, width=1.5)
    s.text(320, 138, 'Central warehouse', size=14, weight='bold')
    s.text(320, 158, 'gross: 250, 300, 250, 300 (wk 1–4)', size=11, color=GREY)
    for x, name, orders in [(110, 'Lagos depot', 'orders 300 in wk 2, 4'), (530, 'Abuja depot', 'orders 250 in wk 1, 3')]:
        s.rect(x - 90, 215, 180, 60, GREEN, opacity=0.15, stroke=GREEN, width=1.5)
        s.text(x, 238, name, size=14, weight='bold')
        s.text(x, 258, orders, size=11, color=GREY)
        s.line(x, 213, 320 + (x - 320) * 0.3, 177, width=1.6)
    s.line(320, 113, 320, 72, width=1.6)
    s.text(470, 95, 'requirements flow up ↑', size=12, color=GREY)
    s.text(470, 112, 'stock flows down ↓', size=12, color=GREY)
    assert central[:4] == [250, 300, 250, 300]
    s.save('ssg439-drp.svg', OUT)


def draw_warehouse():
    s = Svg(720, 250, 'Flow through a warehouse: receiving, put-away, storage, picking, packing and shipping, with '
                      'the warehouse management system recording every step by barcode or RFID and cycle counting '
                      'checking the stored stock')
    steps = [('Receiving', 'check, label'), ('Put-away', 'to a location'), ('Storage', 'racks, bins'),
             ('Picking', 'by order'), ('Packing', 'check, pack'), ('Shipping', 'load, dispatch')]
    for i, (t, sub) in enumerate(steps):
        x = 20 + 117 * i
        s.rect(x, 60, 100, 60, BLUE if i not in (2,) else GREEN, opacity=0.15, stroke=INK, width=1.2)
        s.text(x + 50, 86, t, size=13, weight='bold')
        s.text(x + 50, 104, sub, size=11, color=GREY)
        if i < len(steps) - 1:
            s.line(x + 101, 90, x + 115, 90, width=1.8)
            s.path(f'M {x + 117} 90 l -7 -4 l 0 8 z', INK, width=1, fill=INK)
    s.rect(20, 165, 685, 44, PURPLE, opacity=0.12, stroke=PURPLE, width=1.4)
    s.text(362, 192, 'Warehouse management system: scans at every step, locations, stock records, cycle counts, '
                     'reports', size=12)
    for i in range(6):
        x = 70 + 117 * i
        s.line(x, 122, x, 163, color=PURPLE, width=1.2, dash='3 3')
    s.text(362, 36, 'FIFO / FEFO rotation in storage; fast movers placed nearest the pick face', size=12, color=GREY)
    s.save('ssg439-warehouse-flow.svg', OUT)


def draw_epq():
    s = Svg(640, 320, 'Stock under the production-lot model for the toy wheels: during each 3-day run stock rises at '
                      '800 - 200 = 600 a day to a peak of 1800, then falls at 200 a day for 9 days; the cycle is 12 '
                      'days')
    p = Plot(s, 80, 30, 500, 220, 0, 36, 0, 2400)
    p.axes(range(0, 37, 6), range(0, 2401, 600), 'days', 'wheels in stock')
    pts = []
    for c in range(3):
        t0 = 12 * c
        pts += [(t0, 0), (t0 + 3, 1800), (t0 + 12, 0)]
    p.curve(pts, BLUE, width=2.4)
    for c in range(3):
        x0, y0 = p.P(12 * c, 2300)
        x1, _ = p.P(12 * c + 3, 0)
        s.rect(x0, y0, x1 - x0, 6, ORANGE)
    s.text(300, 70, '▬ production runs, 3 days each', size=12, color=ORANGE, anchor='start')
    p.curve([(0, 1800), (36, 1800)], RED, width=1.2, dash='6 4')
    x, y = p.P(36, 1800)
    s.text(x - 4, y - 8, 'I max = 1800', size=12, color=RED, anchor='end')
    s.save('ssg439-epq.svg', OUT_OR)


def main():
    fs, _ = check_forecasting()
    check_regression()
    rows = check_sequencing()
    ends = check_aggregate()
    cap, loads = check_capacity()
    st = check_line_balance()
    rol, mx, mn = check_stock_levels()
    abc = check_abc()
    check_eoq()
    tmc = check_discounts()
    check_mrp()
    check_kanban()
    central = check_drp()
    check_or18a()
    print('all lesson numbers check out')
    draw_volume_variety()
    draw_ppc_stages()
    draw_route_sheet()
    draw_material_cycle()
    draw_johnson(rows)
    draw_demand_components()
    draw_forecast_process()
    draw_smoothing(fs)
    draw_regression()
    draw_aggregate(ends)
    draw_capacity(cap, loads)
    draw_line_balance(st)
    draw_stock_levels(rol, mx, mn)
    draw_planning_levels()
    draw_eoq()
    draw_abc(abc)
    draw_discount(tmc)
    draw_bom()
    draw_kanban()
    draw_drp(central)
    draw_warehouse()
    draw_epq()


if __name__ == '__main__':
    main()
