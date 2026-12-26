"""Shared checks and drawings for the course mock exams: read a paper's parts, check its marks, and draw the common charts."""
import math
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from calculus_117 import arrow  # noqa: E402
from mechanics_kit import BLUE, GREEN, GREY, INK, ORANGE, RED, SAND, SKY, WOOD, Pic  # noqa: E402,F401
from svgkit import GRID  # noqa: E402


class Paper:
    """One mock exam: p['1a'] is the text of Question 1 (a); p.has('1a', ...) looks for values in its solution."""

    def __init__(self, path):
        self.path, self.t = path, open(path, encoding='utf-8').read()
        self.parts, self.found = {}, 0
        for q, body in re.findall(r'^## Question (\d)\n(.*?)(?=^## )', self.t, re.M | re.S):
            for x in re.split(r'^### ', body, flags=re.M)[1:]:
                self.parts[q + x[1]] = x
        self.shape()

    def shape(self, each=15):
        total = {}
        for k, x in self.parts.items():
            m = int(re.search(r'marks="(\d+)"', x)[1])
            asked, solved = x.split('<details>')
            assert f'({m} mark' in asked, (self.path, k)
            if 'q: open' in x or 'q: sketch' in x:
                got = sum(int(v) for v in re.findall(r'\((\d+) marks?[,)]', solved))
                assert got == m, (self.path, k, 'adds to', got, 'not', m)
            assert '**Revise:**' in solved, (self.path, k)
            total[k[0]] = total.get(k[0], 0) + m
        assert total == {str(q): each for q in range(1, 7)}, (self.path, total)
        for img in re.findall(r'\]\(((?:\.\./)+[^)]+\.svg)\)', self.t):
            self.images = getattr(self, 'images', []) + [os.path.normpath(os.path.join(os.path.dirname(self.path), img))]

    def __getitem__(self, k):
        return self.parts[k]

    def has(self, k, *xs):
        """Each value must stand in the solution of part k as a whole number or phrase."""
        clean = lambda v: re.sub(r'\\mathbf|\\text|[{},*$\s]', '', str(v))  # noqa: E731
        sol = clean(self.parts[k].split('<details>')[1])
        for x in xs:
            s = clean(x)
            assert re.search(rf'(?<![\d.]){re.escape(s)}(?![\d])' if s[:1].isdigit() else re.escape(s), sol), (self.path, k, x)
            self.found += 1


def drawn(papers):
    """Every picture a paper shows must exist."""
    n = 0
    for p in papers:
        for f in getattr(p, 'images', []):
            assert os.path.exists(f), f
            n += 1
    print(f'{sum(p.found for p in papers)} answers checked in {len(papers)} papers; {n} pictures in place')


# ------------------------------------------------------------------ drawings
def network(name, out, title, nodes, edges, critical=(), w=620, h=230, size=(104, 44)):
    """Activity on node. nodes {id: (x, y, label)}; edges [(a, b)]; critical = ids in order."""
    s = Pic(w, h, title)
    bw, bh = size
    crit = set(zip(critical, critical[1:]))
    for a, b in edges:
        (x1, y1, _), (x2, y2, _) = nodes[a], nodes[b]
        arrow(s, x1 + bw / 2, y1, x2 - bw / 2 - 2, y2, RED if (a, b) in crit else INK, 2.8 if (a, b) in crit else 1.8)
    for k, (x, y, lab) in nodes.items():
        s.rect(x - bw / 2, y - bh / 2, bw, bh, '#fee2e2' if k in critical else SKY, RED if k in critical else INK, 2)
        s.t(x, y + 5, lab)
    s.save(name, out)


def gantt(name, out, title, rows, end, critical=(), floats=None, unit='day', w=620, row=34):
    """rows [(label, start, finish)]; floats {label: latest finish} drawn dashed."""
    s = Pic(w, 62 + row * len(rows), title)
    x0, k = 60, (w - 90) / end
    y1 = 20 + row * len(rows)
    for d in range(end + 1):
        s.line(x0 + d * k, 14, x0 + d * k, y1, GRID, 1)
        if end <= 20 or d % 5 == 0:
            s.text(x0 + d * k, y1 + 17, d, size=12)
    for i, (n, a, b) in enumerate(rows):
        y = 18 + row * i
        c = RED if n in critical else BLUE
        s.t(38, y + 20, n)
        s.rect(x0 + a * k, y + 4, (b - a) * k, row - 12, c, c, 1, .75)
        if floats and floats.get(n, b) > b:
            s.add(f'<rect x="{x0 + b * k:.1f}" y="{y + 4}" width="{(floats[n] - b) * k:.1f}" height="{row - 12}" fill="none" stroke="{GREY}" stroke-dasharray="4 3" stroke-width="1.5"/>')
    s.t(x0 + end * k / 2, y1 + 36, unit, GREY, 13)
    s.save(name, out)


def bars(s, x, y, w, h, vals, top, color=BLUE, limit=None, head='', unit='day', labels=None):
    """A histogram with its corner (0, 0) at (x, y). One bar for each period."""
    k, bw = h / top, w / len(vals)
    for v in range(top + 1):
        s.line(x, y - v * k, x + w, y - v * k, GRID, .8)
        s.text(x - 9, y - v * k + 4, v, size=11.5, anchor='end')
    for i, v in enumerate(vals):
        s.rect(x + i * bw, y - v * k, bw, v * k, color, '#ffffff', 1, .8)
        s.text(x + (i + .5) * bw, y + 15, labels[i] if labels else i + 1, size=11.5)
    s.line(x, y, x + w, y, INK, 1.6), s.line(x, y, x, y - h, INK, 1.6)
    if limit:
        s.line(x, y - limit * k, x + w, y - limit * k, RED, 2, '6 4')
    s.t(x + w / 2, y + 33, unit, GREY, 13), s.t(x + w / 2, y - h - 10, head, INK, 14)


def axes(s, x, y, w, h, xr, yr, xt, yt, xl='', yl='', grid=True, fx=str, fy=str):
    """Axes from data ranges. Gives back a function: data point -> place on the page."""
    P = lambda a, b: (x + (a - xr[0]) / (xr[1] - xr[0]) * w, y - (b - yr[0]) / (yr[1] - yr[0]) * h)  # noqa: E731
    for v in xt:
        px = P(v, yr[0])[0]
        s.line(px, y, px, y - h if grid else y + 4, GRID, .9)
        s.text(px, y + 17, fx(v), size=12)
    for v in yt:
        py = P(xr[0], v)[1]
        s.line(x, py, x + w if grid else x - 4, py, GRID, .9)
        s.text(x - 8, py + 4, fy(v), size=12, anchor='end')
    s.line(x, y, x + w, y, INK, 1.6), s.line(x, y, x, y - h, INK, 1.6)
    s.t(x + w / 2, y + 36, xl, GREY, 13), s.t(x - 6, y - h - 12, yl, GREY, 13, 'start')
    return P


def curve(s, P, f, a, b, color=BLUE, w=2.6, n=120, dash=None):
    s.path('M ' + ' L '.join('%.1f %.1f' % P(t, f(t)) for t in (a + (b - a) * i / n for i in range(n + 1))), color, w, dash=dash)


def power_grid(name, out, title, names, w=600, h=350):
    """The power-interest grid. names: who is high/low (power, interest) as (hh, hl, lh, ll)."""
    s = Pic(w, h, title)
    x0, y0, bw, bh = 70, 20, (w - 90) / 2, (h - 80) / 2
    for i, (n, rule, c) in enumerate(((names[1], 'keep satisfied', '#ffedd5'), (names[0], 'manage closely', '#fee2e2'), (names[3], 'monitor', '#f1f5f9'), (names[2], 'keep informed', '#dcfce7'))):
        x, y = x0 + bw * (i % 2), y0 + bh * (i // 2)
        s.rect(x, y, bw, bh, c, INK, 1.8)
        s.t(x + bw / 2, y + bh / 2 - 10, n, size=16), s.t(x + bw / 2, y + bh / 2 + 18, rule, GREY, 15)
    for i, t in enumerate(('low', 'high')):
        s.t(x0 + bw * (i + .5), h - 38, t, size=14), s.t(x0 - 12, y0 + bh * (1.5 - i) + 5, t, size=14, anchor='end')
    s.t(x0 + bw, h - 12, 'interest', BLUE, 16), s.t(x0 - 12, y0 + bh + 5, 'power', BLUE, 16, 'end')
    s.save(name, out)


def tree(name, out, title, top, parts, w=760, h=262):
    """A work breakdown structure with three levels. parts: [(part, [packages])]."""
    s, n = Pic(w, h, title), len(parts)
    cw = (w - 20) / n
    s.line(w / 2, 48, w / 2, 70, INK, 1.8), s.line(10 + cw / 2, 70, w - 10 - cw / 2, 70, INK, 1.8)
    s.rect(w / 2 - 90, 12, 180, 38, '#fde68a', INK, 1.8), s.t(w / 2, 37, top, size=16)
    for i, (p, subs) in enumerate(parts):
        x = 10 + cw * (i + .5)
        s.line(x, 70, x, 90, INK, 1.8), s.rect(x - cw / 2 + 8, 90, cw - 16, 38, SKY, INK, 1.8), s.t(x, 115, p, size=15.5)
        for j, t in enumerate(subs):
            y = 144 + 54 * j
            s.line(x - cw / 2 + 18, 128, x - cw / 2 + 18, y + 19, INK, 1.5), s.line(x - cw / 2 + 18, y + 19, x - cw / 2 + 30, y + 19, INK, 1.5)
            s.rect(x - cw / 2 + 30, y, cw - 38, 38, '#dcfce7', INK, 1.5), s.t(x + 11, y + 24, t, size=14)
    s.save(name, out)


def corners(limits, atleast=False):
    """Corners of a two-variable linear program. limits: (a, b, c) for ax + by <= c (or >= c), with x, y >= 0."""
    L = [*limits, (1, 0, 0), (0, 1, 0)]
    out = set()
    for i in range(len(L)):
        for j in range(i):
            (a, b, c), (d, e, f) = L[i], L[j]
            k = a * e - b * d
            if abs(k) < 1e-9:
                continue
            x, y = (c * e - b * f) / k, (a * f - c * d) / k
            if x > -1e-9 and y > -1e-9 and all((a * x + b * y >= c - 1e-9) if atleast else (a * x + b * y <= c + 1e-9) for a, b, c in limits):
                out.add((round(x, 6) + 0., round(y, 6) + 0.))
    return out


def region(name, out, title, limits, labels, best, top, step=2, atleast=False, xl='x', yl='y'):
    """The region of a two-variable linear program, its lines, and its corners. labels: (text, x, y) for each line."""
    s = Pic(620, 390, title)
    P = axes(s, 70, 325, 500, 285, (0, top[0]), (0, top[1]), range(0, top[0] + 1, step), range(0, top[1] + 1, step), xl, yl)
    pts = sorted((p for p in corners(limits, atleast) if p != (0, 0)), key=lambda p: (p[0], -p[1]))
    poly = pts + ([(top[0], 0), top, (0, top[1])] if atleast else [(0, 0)])
    s.poly([P(*p) for p in poly], '#dcfce7', '#dcfce7', 1, .75)
    for (a, b, c), col, (t, tx, ty) in zip(limits, (BLUE, ORANGE), labels):
        s.line(*P(0, c / b), *P(c / a, 0), col, 3), s.t(*P(tx, ty), t, col, 15)
    for p in sorted(corners(limits, atleast)):
        hit = p == best
        x, y = P(*p)
        s.circle(x, y, 7 if hit else 5, RED if hit else INK)
        inside = not atleast and not hit and p != (0, 0)   # corners on an axis: write inside the region, off the lines
        dx, dy, side = (9, 40, 'start') if inside and p[0] == 0 else (-38, -10, 'end') if inside else (11, -10, 'start')
        s.t(x + dx, y + dy, f'({p[0]:g}, {p[1]:g})' + (' best' if hit else ''), RED if hit else INK, 15, side)
    s.save(name, out)


# ------------------------------------------------------------------ answers for the project management papers
phi = lambda z: (1 + math.erf(z / math.sqrt(2))) / 2  # noqa: E731
pairs = lambda n: sum(range(n))  # noqa: E731


def cpm(acts):
    """{id: (days, [before])} in building order. Gives {id: (ES, EF, LS, LF)} and the duration."""
    E, L = {}, {}
    for k, (d, b) in acts.items():
        s = max((E[x][1] for x in b), default=0)
        E[k] = (s, s + d)
    T = max(f for _, f in E.values())
    for k in reversed(acts):
        f = min((L[j][0] for j, (_, b) in acts.items() if k in b), default=T)
        L[k] = (f - acts[k][0], f)
    return {k: E[k] + L[k] for k in acts}, T


def table(p, k, acts):
    """Every row of the ES, EF, LS, LF and float table must stand in the solution."""
    for a, (es, ef, ls, lf) in cpm(acts)[0].items():
        row = f'| {a} | {acts[a][0]} | {es} | {ef} | {ls} | {lf} | ' + (f'**{ls - es}**' if ls == es else str(ls - es)) + ' |'
        assert row in p[k], (k, row)


def pert(rows):
    return {k: ((a + 4 * m + b) / 6, ((b - a) / 6) ** 2) for k, a, m, b in rows}


def earned(pv, ev, ac):
    return [f'{v:g}' for v in (round(ev - pv, 4), round(ev - ac, 4), round(ev / pv, 2), round(ev / ac, 2))]


def lp(limits, profit, least=False):
    """Best corner by trying them all, then checked against a fine search of the region."""
    f = lambda p: profit[0] * p[0] + profit[1] * p[1]  # noqa: E731
    best = (min if least else max)(corners(limits, least), key=f)
    for i in range(0, 61):
        for j in range(0, 61):
            q = (i / 4, j / 4)
            if all((a * q[0] + b * q[1] >= c) if least else (a * q[0] + b * q[1] <= c) for a, b, c in limits):
                assert (f(q) >= f(best) - 1e-9) if least else (f(q) <= f(best) + 1e-9), q
    return best, f(best)
