"""Shared checks and drawings for the course mock exams: read a paper's parts, check its marks, and draw the common charts."""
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
