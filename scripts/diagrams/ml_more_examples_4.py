"""Draw the pictures for the extra worked examples in Clustering 1-2, PCA,
Pattern Recognition 2 and Parametric and Non-parametric Classifiers 1-2
(batch 4 of the ML worked-examples pass).

    python3 scripts/diagrams/ml_more_examples_4.py      # run from the vault root

Each function computes its example's numbers, asserts what the lesson prints,
then draws. If an assert fails, the lesson is wrong: fix the lesson, not the
picture. Output: machine-learning/images/*.svg.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from machine_learning import ORANGE, OUT, Plot, arrow_defs  # noqa: E402
from ml_more_examples import GREY, FAINT, PURPLE, r  # noqa: E402
from svgkit import INK, PIX, ACCENT, TRUE, Svg  # noqa: E402


def d2(p, q):
    return sum((a - b) ** 2 for a, b in zip(p, q))


def mean(pts):
    return tuple(sum(p[k] for p in pts) / len(pts) for k in range(len(pts[0])))


def kmeans(points, cents, max_iter=20):
    """Plain K-means. Returns the list of (assignment, new centroids) per iteration."""
    steps = []
    for _ in range(max_iter):
        groups = [[] for _ in cents]
        for p in points:
            ds = [d2(p, c) for c in cents]
            assert ds.count(min(ds)) == 1, 'tie in assignment'
            groups[ds.index(min(ds))].append(p)
        new = [mean(g) for g in groups]
        steps.append((groups, new))
        if new == cents:
            break
        cents = new
    return steps


def wcss(groups, cents):
    return sum(d2(p, c) for g, c in zip(groups, cents) for p in g)


def equal_plot(s, x0, y0, w, xr, yr, xl='feature 1', yl='feature 2'):
    h = w * (yr[1] - yr[0]) / (xr[1] - xr[0])
    p = Plot(s, x0, y0, w, h, xr, yr)
    p.axes(xl, yl, xticks=range(xr[0], xr[1] + 1), yticks=range(yr[0], yr[1] + 1))
    return p


def cross(s, p, c, col, size=7):
    x, y = p.X(c[0]), p.Y(c[1])
    s.line(x - size, y - size, x + size, y + size, col, 3)
    s.line(x - size, y + size, x + size, y - size, col, 3)


# ---------- Clustering 1: K-means by hand ----------

KM_PTS = [(1, 1), (2, 1), (0, 4), (5, 4), (6, 5), (4, 6)]
KM_START = [(1, 1), (2, 1)]


def clustering1():
    steps = kmeans(KM_PTS, KM_START)
    (g0, c0), (g1, c1), (g2, c2) = steps
    assert g0 == [[(1, 1), (0, 4)], [(2, 1), (5, 4), (6, 5), (4, 6)]]
    assert c0 == [(0.5, 2.5), (4.25, 4.0)]
    assert [d2(p, KM_START[0]) for p in KM_PTS] == [0, 1, 10, 25, 41, 34]
    assert [d2(p, KM_START[1]) for p in KM_PTS] == [1, 0, 13, 18, 32, 29]
    assert g1 == [[(1, 1), (2, 1), (0, 4)], [(5, 4), (6, 5), (4, 6)]] and c1 == [(1, 2), (5, 5)]
    assert d2((2, 1), c0[0]) == 4.5 and r(d2((2, 1), c0[1]), 4) == 14.0625
    assert g2 == g1 and c2 == c1 and len(steps) == 3
    assert wcss(g2, c2) == 12 and [d2(p, (1, 2)) for p in g2[0]] == [1, 2, 5] and [d2(p, (5, 5)) for p in g2[1]] == [1, 1, 2]

    s = Svg(440, 430, 'K-means example 1, the first round: starting centroids (1, 1) and (2, 1). Each point joins the nearer '
                      'one: (1, 1) and (0, 4) join the first, the other four join the second. The centroids then move to '
                      'the means of their groups, (0.5, 2.5) and (4.25, 4)')
    mk = arrow_defs(s)
    p = equal_plot(s, 50, 20, 340, (0, 7), (0, 7))
    for pt in KM_PTS:
        p.dot(*pt, ORANGE if pt in g0[0] else PIX, 6)
        s.text(p.X(pt[0]) + 8, p.Y(pt[1]) - 6, f'{pt}', 10, ORANGE if pt in g0[0] else PIX, 'start', 'bold')
    for old, new, col in zip(KM_START, c0, (ORANGE, PIX)):
        cross(s, p, old, FAINT, 6)
        s.add(f'<line x1="{p.X(old[0]):.1f}" y1="{p.Y(old[1]):.1f}" x2="{p.X(new[0]):.1f}" y2="{p.Y(new[1]):.1f}" '
              f'stroke="{col}" stroke-width="1.6" stroke-dasharray="4 3" marker-end="{mk[col]}"/>')
        cross(s, p, new, col)
    s.text(220, 420, 'Grey crosses: the start. Coloured crosses: the means after round 1.', 11)
    s.save('km1-ex1-first-round.svg', OUT)

    s = Svg(440, 430, 'K-means example 2, converged: in round 2 the point (2, 1) switches to the first group, and the '
                      'centroids move to (1, 2) and (5, 5); in round 3 nothing changes, so K-means stops. The total squared '
                      'distance, WCSS, is 8 + 4 = 12')
    p = equal_plot(s, 50, 20, 340, (0, 7), (0, 7))
    for g, c, col in zip(g2, c2, (ORANGE, PIX)):
        for pt in g:
            s.line(p.X(pt[0]), p.Y(pt[1]), p.X(c[0]), p.Y(c[1]), col, 1.2, '3 3')
            p.dot(*pt, col, 6)
            s.text(p.X(pt[0]) + 8, p.Y(pt[1]) - 6, f'd² = {d2(pt, c):g}', 10, col, 'start', 'bold')
        cross(s, p, c, col)
        s.text(p.X(c[0]) + 10, p.Y(c[1]) + 18, f'{tuple(int(v) for v in c)}', 11, col, 'start', 'bold')
    s.text(220, 420, 'Stable after round 2. WCSS = (1 + 2 + 5) + (1 + 1 + 2) = 12.', 12, INK, 'middle', 'bold')
    s.save('km1-ex2-converged.svg', OUT)

    rect = [(0, 0), (0, 1), (4, 0), (4, 1)]
    bad = kmeans(rect, [(0, 0), (0, 1)])
    good = kmeans(rect, [(0, 0), (4, 0)])
    bg, bc = bad[-1]
    gg, gc = good[-1]
    assert bc == [(2, 0), (2, 1)] and wcss(bg, bc) == 16
    assert gc == [(0, 0.5), (4, 0.5)] and wcss(gg, gc) == 1
    s = Svg(520, 280, 'K-means example 3, a bad start: four points at the corners of a 4 by 1 rectangle. Starting at (0, 0) '
                      'and (0, 1), K-means splits top from bottom, centroids (2, 0) and (2, 1), WCSS 16, and gets stuck. '
                      'Starting at (0, 0) and (4, 0), it splits left from right, WCSS 1')
    for k, (title, groups, cents, w) in enumerate((('start (0, 0), (0, 1): stuck', bg, bc, 16),
                                                   ('start (0, 0), (4, 0): good', gg, gc, 1))):
        p = Plot(s, 40 + k * 260, 40, 200, 50, (-0.5, 4.5), (-0.5, 1.5))
        h = 200 * 2 / 5
        p = Plot(s, 40 + k * 260, 40, 200, h, (-0.5, 4.5), (-0.5, 1.5))
        s.text(140 + k * 260, 28, title, 12, TRUE if k == 0 else ACCENT, 'middle', 'bold')
        for g, c, col in zip(groups, cents, (ORANGE, PIX)):
            for pt in g:
                s.line(p.X(pt[0]), p.Y(pt[1]), p.X(c[0]), p.Y(c[1]), col, 1.2, '3 3')
                p.dot(*pt, col, 7)
            cross(s, p, c, col)
        s.text(140 + k * 260, 160, f'WCSS = {w}', 14, TRUE if k == 0 else ACCENT, 'middle', 'bold')
    s.text(260, 210, 'Each round of the stuck run keeps the same groups: every point is already', 11)
    s.text(260, 228, 'nearest its own centroid. K-means only finds a local best.', 11)
    s.text(260, 256, 'Fix: run it several times from different starts and keep the lowest WCSS (n_init).', 11, GREY)
    s.save('km1-ex3-bad-start.svg', OUT)

    pts = [2, 3, 4, 5, 40]
    m = sum(pts) / len(pts)
    cost = {c: sum(abs(x - c) for x in pts) for c in pts}
    assert m == 10.8 and cost == {2: 44, 3: 41, 4: 40, 5: 41, 40: 146} and min(cost, key=cost.get) == 4
    s = Svg(500, 200, 'K-means against K-medoid with an outlier: values 2, 3, 4, 5 and 40. The mean, 10.8, is dragged towards '
                      '40 where no point is; the medoid, the point with the smallest total distance to the others, is 4')
    p = Plot(s, 30, 70, 440, 10, (0, 42), (0, 1))
    s.line(p.X(0), p.Y(0), p.X(42), p.Y(0), INK, 1.2)
    for t in (0, 10, 20, 30, 40):
        s.line(p.X(t), p.Y(0) - 4, p.X(t), p.Y(0) + 4, INK, 1)
        s.text(p.X(t), p.Y(0) + 20, str(t), 11)
    for x in pts:
        p.dot(x, 0, PIX, 6)
    s.line(p.X(m), p.Y(0) - 40, p.X(m), p.Y(0), TRUE, 2, '5 3')
    s.text(p.X(m), p.Y(0) - 46, 'mean 10.8', 12, TRUE, 'middle', 'bold')
    s.line(p.X(4), p.Y(0) - 22, p.X(4), p.Y(0), ACCENT, 2)
    s.text(p.X(4), p.Y(0) - 28, 'medoid 4', 12, ACCENT, 'end', 'bold')
    s.text(250, 130, 'Total distance from each candidate: 2 → 44, 3 → 41, 4 → 40, 5 → 41, 40 → 146.', 11)
    s.text(250, 156, 'The medoid is a real point and ignores how far away 40 is; the mean is pulled 6.8 towards it.', 11)
    s.text(250, 182, 'One outlier moves a mean a lot and a medoid hardly at all.', 11, GREY)
    s.save('km1-ex4-medoid.svg', OUT)


# ---------- Clustering 2: WCSS and silhouette from raw points ----------

ONE_D = [1, 2, 3, 10, 11, 12]


def ss1(vals):
    m = sum(vals) / len(vals)
    return sum((v - m) ** 2 for v in vals)


def clustering2():
    w = {1: ss1(ONE_D), 2: ss1([1, 2, 3]) + ss1([10, 11, 12]), 3: ss1([1, 2, 3]) + ss1([10, 11]) + ss1([12])}
    assert w == {1: 125.5, 2: 4, 3: 2.5}
    s = Svg(470, 316, 'Clustering example 3, WCSS by hand on 1, 2, 3, 10, 11, 12: one cluster gives 125.5, two clusters '
                      '{1, 2, 3} and {10, 11, 12} give 2 + 2 = 4, three clusters give 2.5. The big drop stops at k = 2, '
                      'which is the elbow')
    p = Plot(s, 70, 20, 370, 210, (0.5, 3.5), (0, 140))
    p.axes('k (number of clusters)', 'WCSS', xticks=(1, 2, 3), yticks=(0, 40, 80, 120))
    p.curve([(k, w[k]) for k in (1, 2, 3)], PIX, 2.2)
    for k in (1, 2, 3):
        p.dot(k, w[k], ORANGE if k == 2 else PIX, 7 if k == 2 else 5)
        s.text(p.X(k) + 10, p.Y(w[k]) - 8, f'{w[k]:g}', 12, ORANGE if k == 2 else PIX, 'start', 'bold')
    s.text(p.X(2) + 10, p.Y(w[2]) - 26, 'elbow', 12, ORANGE, 'start', 'bold')
    s.text(235, 288, 'k = 1: mean 6.5, squares 30.25 + 20.25 + 12.25 + 12.25 + 20.25 + 30.25 = 125.5', 10, INK)
    s.text(235, 306, 'k = 2: each half has mean 2 or 11 and squares 1 + 0 + 1 = 2, total 4', 10, INK)
    s.save('km2-ex3-wcss.svg', OUT)

    groups = ([1, 2, 3], [10, 11, 12])
    def sil(x):
        own = next(g for g in groups if x in g)
        other = next(g for g in groups if x not in g)
        a = sum(abs(x - y) for y in own if y != x) / (len(own) - 1)
        b = sum(abs(x - y) for y in other) / len(other)
        return a, b, (b - a) / max(a, b)
    a3, b3, s3 = sil(3)
    assert (a3, b3, s3) == (1.5, 8, 0.8125)
    vals = [sil(x)[2] for x in ONE_D]
    assert r(vals[0], 4) == 0.85 and r(vals[1], 4) == 0.8889 and r(sum(vals) / 6, 4) == 0.8505
    s = Svg(500, 230, 'Silhouette example from raw points: for the point 3 in the cluster {1, 2, 3}, a is the average distance '
                      'to 1 and 2, (2 + 1) / 2 = 1.5, and b is the average distance to 10, 11 and 12, (7 + 8 + 9) / 3 = 8, '
                      'so s = (8 − 1.5) / 8 = 0.8125')
    p = Plot(s, 30, 90, 440, 10, (0, 13), (0, 1))
    s.line(p.X(0), p.Y(0), p.X(13), p.Y(0), INK, 1.2)
    for t in range(0, 14):
        s.line(p.X(t), p.Y(0) - 3, p.X(t), p.Y(0) + 3, INK, 1)
        s.text(p.X(t), p.Y(0) + 18, str(t), 10)
    for x in ONE_D:
        p.dot(x, 0, ORANGE if x < 5 else PIX, 6 if x != 3 else 8)
    for y, col, top in ((1, ORANGE, 30), (2, ORANGE, 44)):
        s.line(p.X(3), p.Y(0) - top, p.X(y), p.Y(0) - top, col, 1.6)
        s.text((p.X(3) + p.X(y)) / 2, p.Y(0) - top - 4, f'{3 - y}', 10, col, 'middle', 'bold')
    for y, top in ((10, 30), (11, 44), (12, 58)):
        s.line(p.X(3), p.Y(0) - top, p.X(y), p.Y(0) - top, PIX, 1.6)
        s.text((p.X(3) + p.X(y)) / 2, p.Y(0) - top - 4, f'{y - 3}', 10, PIX, 'middle', 'bold')
    s.text(250, 150, 'a = (2 + 1) / 2 = 1.5 (own cluster)    b = (7 + 8 + 9) / 3 = 8 (other cluster)', 11, INK, 'middle', 'bold')
    s.text(250, 176, 's(3) = (8 − 1.5) / 8 = 0.8125, close to 1: well inside its cluster', 12, INK, 'middle', 'bold')
    s.text(250, 204, 'Averaged over all six points, the silhouette score is about 0.850.', 11, GREY)
    s.save('km2-ex4-silhouette.svg', OUT)


# ---------- PCA ----------

PCA_PTS = [(1, 2), (2, 1), (3, 4), (4, 3)]


def pca():
    mx, my = mean(PCA_PTS)
    cen = [(x - mx, y - my) for x, y in PCA_PTS]
    n = len(PCA_PTS)
    vx = sum(a * a for a, _ in cen) / (n - 1)
    vy = sum(b * b for _, b in cen) / (n - 1)
    cxy = sum(a * b for a, b in cen) / (n - 1)
    assert (mx, my) == (2.5, 2.5) and cen == [(-1.5, -0.5), (-0.5, -1.5), (0.5, 1.5), (1.5, 0.5)]
    assert r(vx, 6) == r(5 / 3, 6) and r(vy, 6) == r(5 / 3, 6) and cxy == 1
    l1, l2 = vx + cxy, vx - cxy
    assert r(l1, 6) == r(8 / 3, 6) and r(l2, 6) == r(2 / 3, 6) and r(l1 / (l1 + l2), 6) == 0.8
    u = (1 / math.sqrt(2), 1 / math.sqrt(2))
    proj = [a * u[0] + b * u[1] for a, b in cen]
    assert [r(v, 3) for v in proj] == [-1.414, -1.414, 1.414, 1.414]
    # check: the variance of the projections is the first eigenvalue
    assert r(sum(v * v for v in proj) / (n - 1), 6) == r(l1, 6)

    s = Svg(440, 350, 'PCA example 1, centring: four points (1, 2), (2, 1), (3, 4), (4, 3) have mean (2.5, 2.5). Subtracting '
                      'it gives (−1.5, −0.5), (−0.5, −1.5), (0.5, 1.5), (1.5, 0.5), now centred on (0, 0). Their variances '
                      'are 5/3 each and their covariance is 1')
    p = Plot(s, 50, 20, 260, 260, (-2, 2), (-2, 2))
    p.axes('x − 2.5', 'y − 2.5', xticks=(-2, -1, 0, 1, 2), yticks=(-2, -1, 0, 1, 2))
    for (a, b), (x, y) in zip(cen, PCA_PTS):
        p.dot(a, b, PIX, 6)
        s.text(p.X(a) + 8, p.Y(b) - 6, f'({a:g}, {b:g})', 10, PIX, 'start', 'bold')
    p.dot(0, 0, INK, 4)
    s.text(330, 60, 'var(x) = 5/3', 12, INK, 'start', 'bold')
    s.text(330, 84, 'var(y) = 5/3', 12, INK, 'start', 'bold')
    s.text(330, 108, 'cov(x, y) = 1', 12, INK, 'start', 'bold')
    s.text(330, 150, 'covariance', 11, GREY, 'start')
    s.text(330, 168, 'matrix:', 11, GREY, 'start')
    for j, row in enumerate((('5/3', '1'), ('1', '5/3'))):
        s.text(330, 194 + j * 22, '[', 14, INK, 'start')
        s.text(355, 194 + j * 22, row[0], 12, INK, 'middle', 'bold')
        s.text(395, 194 + j * 22, row[1], 12, INK, 'middle', 'bold')
        s.text(412, 194 + j * 22, ']', 14, INK, 'start')
    s.text(220, 342, 'Positive covariance: when x is above its mean, y tends to be too.', 11)
    s.save('pca-ex1-centre.svg', OUT)

    s = Svg(440, 230, 'PCA example 2, eigenvalues: the covariance matrix with 5/3 on the diagonal and 1 off it has eigenvalues '
                      '5/3 + 1 = 8/3 along (1, 1) and 5/3 − 1 = 2/3 along (1, −1). PC 1 carries 8/3 of the total 10/3, '
                      'which is 80% of the variance')
    tot = l1 + l2
    for i, (lab, lv, col, frac) in enumerate((('PC 1, direction (1, 1)', l1, PIX, '8/3 → 80%'),
                                             ('PC 2, direction (1, −1)', l2, ORANGE, '2/3 → 20%'))):
        y = 40 + i * 60
        s.text(170, y + 20, lab, 12, INK, 'end', 'bold')
        s.rect(180, y, lv / tot * 220, 30, col)
        s.text(180 + lv / tot * 220 + 8, y + 20, frac, 12, col, 'start', 'bold')
    s.text(220, 172, 'Total variance = 5/3 + 5/3 = 10/3, and 8/3 + 2/3 = 10/3 too.', 11, INK)
    s.text(220, 196, 'Keeping only PC 1 keeps 80% of the spread with half the features.', 12, INK, 'middle', 'bold')
    s.text(220, 220, 'For [a b; b a] the eigenvalues are a + b and a − b.', 10, GREY)
    s.save('pca-ex2-eigen.svg', OUT)

    s = Svg(480, 340, 'PCA example 3, projecting onto PC 1: the unit direction (1, 1)/√2 gives each centred point one number: '
                      '−1.414, −1.414, 1.414, 1.414; the two features become one')
    p = Plot(s, 50, 20, 260, 260, (-2, 2), (-2, 2))
    p.axes('x − 2.5', 'y − 2.5', xticks=(-2, -1, 0, 1, 2), yticks=(-2, -1, 0, 1, 2))
    s.line(p.X(-2), p.Y(-2), p.X(2), p.Y(2), PIX, 1.6)
    s.text(p.X(1.9), p.Y(1.9) + 16, 'PC 1', 11, PIX, 'end', 'bold')
    for (a, b), v in zip(cen, proj):
        fx, fy = v * u[0], v * u[1]
        s.line(p.X(a), p.Y(b), p.X(fx), p.Y(fy), FAINT, 1.2, '3 3')
        p.dot(a, b, INK, 5)
        p.dot(fx, fy, ORANGE, 6)
    s.text(330, 80, 'score = point · (1, 1)/√2', 11, INK, 'start', 'bold')
    for j, ((a, b), v) in enumerate(zip(cen, proj)):
        s.text(330, 110 + j * 22, f'({a:g}, {b:g}) → {v:.3f}', 11, ORANGE, 'start', 'bold')
    s.text(220, 330, 'Each point drops onto the PC 1 line. Its position along the line is its new single feature.', 10)
    s.save('pca-ex3-project.svg', OUT)

    ev = [4.2, 2.1, 0.5, 0.2]
    tot = sum(ev)
    cum = [sum(ev[:i + 1]) / tot for i in range(4)]
    assert tot == 7 and [r(c, 3) for c in cum] == [0.6, 0.9, 0.971, 1.0]
    s = Svg(470, 300, 'PCA example 4, how many components: eigenvalues 4.2, 2.1, 0.5 and 0.2 out of a total of 7 give '
                      'cumulative variance 60%, 90%, 97.1% and 100%; to keep 95% you need 3 components')
    p = Plot(s, 70, 20, 370, 210, (0.4, 4.6), (0, 1.05))
    p.axes('number of components kept', 'share of variance kept', xticks=(1, 2, 3, 4), yticks=(0, 0.5, 0.95, 1))
    for i, c in enumerate(cum, start=1):
        s.rect(p.X(i - 0.3), p.Y(c), p.X(i + 0.3) - p.X(i - 0.3), p.Y(0) - p.Y(c), ACCENT if i == 3 else PIX,
               opacity=1 if i == 3 else 0.6)
        s.text(p.X(i), p.Y(c) - 6, f'{c * 100:.1f}%'.replace('.0%', '%'), 11, INK, 'middle', 'bold')
    s.line(p.X(0.4), p.Y(0.95), p.X(4.6), p.Y(0.95), TRUE, 1.4, '6 4')
    s.text(p.X(0.5), p.Y(0.95) - 6, '95% target', 11, TRUE, 'start', 'bold')
    s.text(235, 282, '4.2/7 = 60%, (4.2 + 2.1)/7 = 90%, (4.2 + 2.1 + 0.5)/7 ≈ 97.1%: keep 3.', 11, INK, 'middle', 'bold')
    s.save('pca-ex4-how-many.svg', OUT)


# ---------- Pattern Recognition 2: nearest mean ----------

def nearest_mean():
    ripe, unripe, over = [(8, 3), (9, 2), (7, 4)], [(3, 8), (2, 9), (4, 7)], [(9, 1), (10, 1), (8, 1)]
    means = {'ripe': mean(ripe), 'unripe': mean(unripe), 'overripe': mean(over)}
    assert means == {'ripe': (8, 3), 'unripe': (3, 8), 'overripe': (9, 1)}
    new = (9, 2)
    dd = {k: d2(new, m) for k, m in means.items()}
    assert dd == {'ripe': 2, 'unripe': 72, 'overripe': 1}
    s = Svg(440, 410, 'Nearest-mean example 2, three classes: ripe mean (8, 3), unripe mean (3, 8), overripe mean (9, 1). '
                      'The new mango (9, 2) has squared distance 2 to ripe, 72 to unripe and 1 to overripe, so it is '
                      'classed overripe')
    p = equal_plot(s, 50, 20, 340, (0, 11), (0, 10), 'sweetness', 'firmness')
    cols = {'ripe': ORANGE, 'unripe': ACCENT, 'overripe': PURPLE}
    for k, pts in (('ripe', ripe), ('unripe', unripe), ('overripe', over)):
        for pt in pts:
            p.dot(*pt, cols[k], 4.5)
        cross(s, p, means[k], cols[k], 6)
        s.text(p.X(means[k][0]) - 10, p.Y(means[k][1]) + (4 if k != 'overripe' else 20), f'{k} {means[k]}', 10, cols[k],
               'end', 'bold')
        s.line(p.X(new[0]), p.Y(new[1]), p.X(means[k][0]), p.Y(means[k][1]), cols[k], 1.2, '3 3')
    p.dot(*new, INK, 6)
    s.text(p.X(new[0]) + 8, p.Y(new[1]) - 8, 'new (9, 2)', 11, INK, 'start', 'bold')
    s.text(220, 380, 'Squared distances: ripe 1 + 1 = 2, overripe 0 + 1 = 1, unripe 36 + 36 = 72.', 11)
    s.text(220, 400, 'Nearest is overripe.', 12, INK, 'middle', 'bold')
    s.save('pr2-ex2-three-classes.svg', OUT)

    assert d2((5, 5), (8, 3)) == d2((5, 5), (3, 8)) == 13
    assert d2((6, 5), (8, 3)) == 8 and d2((6, 5), (3, 8)) == 18
    s = Svg(440, 430, 'Nearest-mean example 3, the boundary: points equally far from the ripe mean (8, 3) and the unripe '
                      'mean (3, 8) lie on the line firmness = sweetness. The mango (5, 5) is on it, 13 from each; the mango '
                      '(6, 5) is below it, so ripe')
    p = equal_plot(s, 50, 20, 340, (0, 10), (0, 10), 'sweetness', 'firmness')
    s.line(p.X(0), p.Y(0), p.X(10), p.Y(10), TRUE, 2)
    s.text(p.X(9.6), p.Y(9.6) + 16, 'boundary: firmness = sweetness', 10, TRUE, 'end', 'bold')
    for m_, col, lab in (((8, 3), ORANGE, 'ripe mean'), ((3, 8), ACCENT, 'unripe mean')):
        cross(s, p, m_, col, 6)
        s.text(p.X(m_[0]) + 10, p.Y(m_[1]) + 4, lab, 10, col, 'start', 'bold')
    for pt, lab, dx, dy, anc in (((5, 5), '(5, 5): tie, 13 and 13', -10, -10, 'end'),
                                 ((6, 5), '(6, 5): ripe, 8 against 18', 10, 20, 'start')):
        p.dot(*pt, INK, 6)
        s.text(p.X(pt[0]) + dx, p.Y(pt[1]) + dy, lab, 10, INK, anc, 'bold')
    s.text(220, 420, 'Sweeter than firm → ripe. Firmer than sweet → unripe.', 12, INK, 'middle', 'bold')
    s.save('pr2-ex3-boundary.svg', OUT)


# ---------- Parametric 1: Gaussians and Parzen windows ----------

def gauss(x, mu, var):
    return 1 / math.sqrt(2 * math.pi * var) * math.exp(-(x - mu) ** 2 / (2 * var))


def parametric1():
    # example 2: the densities step by step
    a = dict(sq=(7.5 - 4.8) ** 2, var=14.96)
    b = dict(sq=(7.5 - 5.8) ** 2, var=0.56)
    assert r(a['sq'], 4) == 7.29 and r(b['sq'], 4) == 2.89
    assert r(a['sq'] / (2 * a['var']), 4) == 0.2436 and r(b['sq'] / (2 * b['var']), 3) == 2.580
    assert r(math.exp(-0.2436), 3) == 0.784 and r(math.exp(-2.580), 4) == 0.0758
    assert r(1 / math.sqrt(2 * math.pi * 14.96), 4) == 0.1031 and r(1 / math.sqrt(2 * math.pi * 0.56), 3) == 0.533
    pa, pb = gauss(7.5, 4.8, 14.96), gauss(7.5, 5.8, 0.56)
    assert r(pa, 4) == 0.0808 and r(pb, 4) == 0.0404
    s = Svg(500, 230, 'Gaussian example 2, the densities step by step at x = 7.5. Class A: squared gap 7.29, divided by 2 × '
                      '14.96 is 0.2436, e to the minus that is 0.784, times 0.1031 gives 0.0808. Class B: squared gap 2.89, '
                      'divided by 2 × 0.56 is 2.580, e to the minus that is 0.0758, times 0.533 gives 0.0404')
    heads = ('', '(x − μ)²', '÷ 2σ²', 'e^(−…)', '× 1/√(2πσ²)')
    rows = (('A: μ 4.8, σ² 14.96', '7.29', '0.2436', '0.784', '0.0808'),
            ('B: μ 5.8, σ² 0.56', '2.89', '2.580', '0.0758', '0.0404'))
    xs = (120, 210, 290, 370, 450)
    for x, h in zip(xs, heads):
        s.text(x, 30, h, 11, GREY, 'middle', 'bold')
    for i, row in enumerate(rows):
        y = 70 + i * 50
        col = ORANGE if i == 0 else PIX
        for j, (x, v) in enumerate(zip(xs, row)):
            s.text(x, y, v, 12 if j else 11, col if j in (0, 4) else INK, 'middle', 'bold')
    s.text(250, 180, 'A’s wide bell is still fairly high at 7.5; B’s narrow bell has fallen away.', 11)
    s.text(250, 206, 'Density A 0.0808 > density B 0.0404, so the Gaussian says A.', 12, INK, 'middle', 'bold')
    s.save('pnp1-ex2-densities.svg', OUT)

    c, d = [3, 4, 4, 5], [8, 9, 9, 10]
    mc, md = sum(c) / 4, sum(d) / 4
    vc, vd = sum((v - mc) ** 2 for v in c) / 4, sum((v - md) ** 2 for v in d) / 4
    assert (mc, vc, md, vd) == (4, 0.5, 9, 0.5)
    pc, pd = gauss(6, 4, 0.5), gauss(6, 9, 0.5)
    assert r(1 / math.sqrt(math.pi), 4) == 0.5642 and r(pc, 4) == 0.0103 and r(pd, 7) == 0.0000696
    s = Svg(470, 300, 'Gaussian example 3, when the bell fits: class C at 3, 4, 4, 5 (mean 4, variance 0.5) and class D at '
                      '8, 9, 9, 10 (mean 9, variance 0.5). At x = 6 the C density is about 0.0103 and the D density about '
                      '0.00007, so C, which agrees with the nearest point, 5')
    p = Plot(s, 60, 20, 380, 200, (0, 12), (0, 0.6))
    p.axes('feature value', 'density', xticks=(0, 2, 4, 6, 8, 10, 12), yticks=(0, 0.2, 0.4, 0.6))
    for mu, col, pts in ((4, ORANGE, c), (9, PIX, d)):
        p.curve([(t / 20, gauss(t / 20, mu, 0.5)) for t in range(0, 241)], col, 2)
        for v in pts:
            p.dot(v, 0.01, col, 5)
    s.line(p.X(6), p.Y(0), p.X(6), p.Y(0.6), INK, 1.2, '4 3')
    s.text(p.X(6) + 6, p.Y(0.55), 'x = 6', 11, INK, 'start', 'bold')
    s.text(235, 272, 'p_C(6) = 0.5642 × e^(−4) ≈ 0.0103    p_D(6) = 0.5642 × e^(−9) ≈ 0.00007', 11, INK, 'middle', 'bold')
    s.text(235, 292, 'Each class really is one clump, so the Gaussian and the data agree: C.', 11, GREY)
    s.save('pnp1-ex3-bell-fits.svg', OUT)

    A, B, x = [1, 2, 2, 9, 10], [5, 5, 6, 6, 7], 7.5
    def parzen(vals, h):
        inside = [v for v in vals if x - h / 2 <= v <= x + h / 2]
        return len(inside), len(inside) / (len(vals) * h)
    assert parzen(A, 6) == (2, 2 / 30) and parzen(B, 6) == (5, 5 / 30)
    assert r(2 / 30, 4) == 0.0667 and r(5 / 30, 4) == 0.1667
    assert parzen(A, 0.5) == (0, 0) and parzen(B, 0.5) == (0, 0)
    assert parzen(A, 2) == (0, 0) and parzen(B, 2) == (1, 0.1)
    s = Svg(500, 260, 'Parzen example 4, the window width matters: at x = 7.5, width 0.5 holds no points of either class, so '
                      'no answer; width 2 holds one B, density 0.1 against 0; width 6 holds two A and five B, densities '
                      '0.0667 against 0.1667, still B')
    p = Plot(s, 30, 40, 440, 10, (0, 11), (0, 1))
    s.line(p.X(0), p.Y(0), p.X(11), p.Y(0), INK, 1.2)
    for t in range(0, 12):
        s.line(p.X(t), p.Y(0) - 3, p.X(t), p.Y(0) + 3, INK, 1)
        s.text(p.X(t), p.Y(0) + 18, str(t), 10)
    for v in A:
        p.dot(v, 0, ORANGE, 5.5)
    for v in sorted(set(B)):
        p.dot(v, 0, PIX, 5.5)
        if B.count(v) > 1:
            s.text(p.X(v), p.Y(0) - 10, '×2', 9, PIX, 'middle', 'bold')
    for i, (h, txt) in enumerate(((0.5, 'width 0.5: A 0, B 0 → no answer'), (2, 'width 2: A 0, B 0.1 → B'),
                                  (6, 'width 6: A 0.0667, B 0.1667 → B'))):
        y = p.Y(0) + 40 + i * 30
        s.rect(p.X(x - h / 2), y, p.X(x + h / 2) - p.X(x - h / 2), 16, '#fef3c7', ORANGE, 1)
        s.text(p.X(x - h / 2) - 8, y + 12, txt, 11, INK, 'end', 'bold')
    s.text(250, 236, 'Too narrow: empty windows. Too wide: it starts to blur back towards a single hump.', 11)
    s.save('pnp1-ex4-window-width.svg', OUT)


# ---------- Parametric 2: kappa, MAE and RMSE ----------

def kappa(tp, fn, fp, tn):
    n = tp + fn + fp + tn
    po = (tp + tn) / n
    pe = ((tp + fn) * (tp + fp) + (fp + tn) * (fn + tn)) / n ** 2
    return po, pe, (po - pe) / (1 - pe)


def conf_grid(s, x0, y0, cells, title, col):
    s.text(x0 + 90, y0 - 10, title, 12, col, 'middle', 'bold')
    labs = (('TP', 'FN'), ('FP', 'TN'))
    for i in range(2):
        for j in range(2):
            good = i == j
            s.rect(x0 + 20 + j * 80, y0 + 20 + i * 50, 76, 46, '#ecfdf5' if good else '#fee2e2', ACCENT if good else TRUE, 1)
            s.text(x0 + 58 + j * 80, y0 + 40 + i * 50, labs[i][j], 10, GREY, 'middle', 'bold')
            s.text(x0 + 58 + j * 80, y0 + 58 + i * 50, str(cells[i][j]), 13, INK, 'middle', 'bold')
    s.text(x0 + 58, y0 + 14, 'said +', 9, GREY)
    s.text(x0 + 138, y0 + 14, 'said −', 9, GREY)
    s.text(x0 + 16, y0 + 48, 'is +', 9, GREY, 'end')
    s.text(x0 + 16, y0 + 98, 'is −', 9, GREY, 'end')


def parametric2():
    po, pe, k = kappa(0, 10, 0, 90)
    assert (po, pe, k) == (0.9, 0.9, 0.0)
    po2, pe2, k2 = kappa(10, 40, 40, 10)
    assert (po2, pe2, r(k2, 6)) == (0.2, 0.5, -0.6)
    for name, cells, title, col, po_, pe_, kk, note in (
            ('pnp2-ex2-kappa-lazy.svg', ((0, 10), (0, 90)), 'always says −', PIX, 0.9, 0.9, '0',
             '90% accurate yet kappa 0: it never found a single positive.'),
            ('pnp2-ex3-kappa-negative.svg', ((10, 40), (40, 10)), 'worse than luck', TRUE, 0.2, 0.5, '−0.6',
             'Below 0: worse than guessing with the same totals.')):
        s = Svg(300, 250, f'Kappa example: a classifier that {title}, with TP {cells[0][0]}, FN {cells[0][1]}, FP '
                          f'{cells[1][0]}, TN {cells[1][1]}: observed agreement {po_}, chance agreement {pe_}, kappa {kk}')
        conf_grid(s, 50, 30, cells, title, col)
        s.text(150, 170, f'p_o = {po_}   p_e = {pe_}', 12, INK, 'middle', 'bold')
        s.text(150, 194, f'κ = ({po_} − {pe_}) / (1 − {pe_}) = {kk}', 12, col, 'middle', 'bold')
        s.text(150, 226, note, 10, GREY)
        s.save(name, OUT)

    e1 = [0.1, 0.1, 0.1, 0.9]
    mae1, rmse1 = sum(e1) / 4, math.sqrt(sum(v * v for v in e1) / 4)
    assert r(mae1, 6) == 0.3 and r(sum(v * v for v in e1), 6) == 0.84 and r(rmse1, 3) == 0.458
    probs, truth = [0.9, 0.2, 0.6, 0.7], [1, 0, 0, 1]
    e2 = [abs(t - q) for q, t in zip(probs, truth)]
    assert [r(v, 6) for v in e2] == [0.1, 0.2, 0.6, 0.3]
    mae2, rmse2 = sum(e2) / 4, math.sqrt(sum(v * v for v in e2) / 4)
    assert r(mae2, 6) == 0.3 and r(sum(v * v for v in e2), 6) == 0.5 and r(rmse2, 4) == 0.3536
    for name, title, errs, mae_, rmse_, note in (
            ('pnp2-ex4-one-big-error.svg', 'one big error', e1, 0.3, 0.458, 'Squaring makes the 0.9 count extra.'),
            ('pnp2-ex5-from-probabilities.svg', 'errors from probabilities', e2, 0.3, 0.354,
             'Errors: |1 − 0.9|, |0 − 0.2|, |0 − 0.6|, |1 − 0.7|')):
        s = Svg(280, 270, f'MAE and RMSE example, {title}: errors {", ".join(f"{e:g}" for e in errs)} give MAE {mae_} '
                          f'and RMSE {rmse_}')
        s.text(140, 24, title, 12, INK, 'middle', 'bold')
        for j, e in enumerate(errs):
            h = e * 150
            s.rect(40 + j * 52, 190 - h, 38, h, ORANGE if e >= 0.6 else PIX)
            s.text(59 + j * 52, 186 - h, f'{e:g}', 10, INK, 'middle', 'bold')
        s.line(30, 190 - mae_ * 150, 250, 190 - mae_ * 150, ACCENT, 1.6, '5 3')
        s.line(30, 190 - rmse_ * 150, 250, 190 - rmse_ * 150, TRUE, 1.6, '2 3')
        s.text(140, 214, f'MAE = {mae_:g}   RMSE = {rmse_:g}', 12, INK, 'middle', 'bold')
        s.text(140, 236, note, 10, GREY)
        s.text(140, 258, 'Green dashes: MAE. Red dots: RMSE.', 10, GREY)
        s.save(name, OUT)


def quiz_checks():
    # Clustering 1
    assert d2((3, 2), (1, 1)) == 5 and d2((3, 2), (6, 5)) == 18
    assert mean([(2, 4), (4, 6), (6, 2)]) == (4, 4)
    assert wcss([[(0, 0), (2, 0)]], [(1, 0)]) == 2
    cost = {c: sum(abs(x - c) for x in [1, 2, 3, 50]) for c in [1, 2, 3, 50]}
    assert sum([1, 2, 3, 50]) / 4 == 14
    # Clustering 2
    assert ss1([2, 4, 9]) == 26
    a, b = abs(4 - 2), (abs(4 - 9) + abs(4 - 11)) / 2
    assert r((b - a) / max(a, b), 4) == 0.6667
    # PCA
    assert (3 + 1, 3 - 1) == (4, 2) and r(4 / 6, 4) == 0.6667
    assert r((2 * 1 + 2 * 1) / math.sqrt(2), 4) == 2.8284
    ev = [5, 3, 1, 1]
    assert [sum(ev[:i + 1]) / 10 for i in range(4)] == [0.5, 0.8, 0.9, 1.0]
    cen = [(-1, -2), (1, 2)]
    assert sum(x * y for x, y in cen) / 1 == 4
    # Pattern Recognition 2
    assert mean([(2, 6), (4, 8), (6, 4)]) == (4, 6)
    assert d2((5, 4), (2, 2)) == 13 and d2((5, 4), (7, 5)) == 5
    assert d2((4, 4), (2, 6)) == d2((4, 4), (6, 2))
    # Parametric 1
    assert r(gauss(3, 2, 1), 4) == 0.2420 and r(gauss(2, 2, 1), 4) == 0.3989
    assert [v for v in [1, 3, 4, 8] if 2 <= v <= 6] == [3, 4] and 2 / (4 * 4) == 0.125
    # Parametric 2
    po, pe, k = kappa(45, 5, 5, 45)
    assert (po, pe, r(k, 6)) == (0.9, 0.5, 0.8)
    assert r(math.sqrt((0.04 + 0.16 + 0.36 + 0.64) / 4), 4) == 0.5477
    po, pe, k = kappa(0, 20, 0, 180)
    assert (po, pe, k) == (0.9, 0.9, 0.0)


if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    clustering1()
    clustering2()
    pca()
    nearest_mean()
    parametric1()
    parametric2()
    quiz_checks()
    print('Batch 4 example pictures written to', OUT)
