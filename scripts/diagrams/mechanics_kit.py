"""Shared drawing helpers for the mechanics scripts: forces, blocks, slopes, wheels and dimension lines."""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from calculus_100 import BLUE, GREEN, GREY, INK, ORANGE, RED, Plot, area, near  # noqa: E402,F401
from calculus_117 import arrow  # noqa: E402
from svgkit import Svg  # noqa: E402

RBD = 'rigid-body-dynamics/images'
WOOD, SKY, SAND = '#fde68a', '#dbeafe', '#e5e7eb'
rad, deg, sqrt = math.radians, math.degrees, math.sqrt


def at(x, y, a, r):
    """The point a distance r from (x, y), at a degrees anticlockwise from the right."""
    return x + r * math.cos(rad(a)), y - r * math.sin(rad(a))


class Pic(Svg):
    def arr(self, x, y, a, n, lab=None, color=RED, side=0, w=2.8, size=14):
        """An arrow from (x, y) in direction a. The label sits past the tip, or beside the middle when side is not 0."""
        x2, y2 = at(x, y, a, n)
        arrow(self, x, y, x2, y2, color, w)
        if lab:
            if side:
                lx, ly = at(*at(x, y, a, n / 2), a + 90, side)
                c = math.cos(rad(a + 90)) * side
            else:
                lx, ly = at(x2, y2, a, 9)
                c = math.cos(rad(a))
            up = math.sin(rad(a))
            anchor = 'start' if c > .3 else 'end' if c < -.3 else 'middle'
            dy = 5 if side or abs(up) < .5 else (0 if up > 0 else 11)
            self.text(lx, ly + dy, lab, size=size, color=color, anchor=anchor, weight='700')
        return x2, y2

    def t(self, x, y, s, color=INK, size=14, anchor='middle'):
        self.text(x, y, s, size=size, color=color, anchor=anchor, weight='700')

    def poly(self, pts, fill, stroke=INK, w=2, op=1):
        self.add('<path d="M ' + ' L '.join(f'{x:.1f} {y:.1f}' for x, y in pts) + f' Z" fill="{fill}" stroke="{stroke}" stroke-width="{w}" fill-opacity="{op}"/>')

    def block(self, x, y, w, h, lab=None, a=0, fill=WOOD, size=14):
        """A box whose middle is (x, y), turned by a degrees."""
        c, s = math.cos(rad(a)), math.sin(rad(a))
        self.poly([(x + p * c + q * s, y - p * s + q * c) for p, q in ((-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2))], fill)
        if lab:
            self.t(x, y + 5, lab, size=size)

    def ground(self, x1, x2, y, w=2.5):
        self.line(x1, y, x2, y, INK, w)
        for k in range(int((x2 - x1) // 14)):
            self.line(x1 + 14 * k + 10, y, x1 + 14 * k, y + 9, GREY, 1)

    def wall(self, x, y1, y2, left=True):
        self.line(x, y1, x, y2, INK, 2.5)
        d = -9 if left else 9
        for k in range(int((y2 - y1) // 14)):
            self.line(x, y1 + 14 * k, x + d, y1 + 14 * k + 10, GREY, 1)

    def ball(self, x, y, r, lab=None, fill=WOOD, color=INK, size=14):
        self.add(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r}" fill="{fill}" stroke="{INK}" stroke-width="2"/>')
        if lab:
            self.t(x, y + 5, lab, size=size, color=color)

    def arc(self, x, y, r, a1, a2, color=GREY, w=1.8, lab=None, head=False, size=14):
        """An arc anticlockwise from a1 to a2 degrees; head puts an arrow at a2 (or at a2 when it is smaller)."""
        n = 40
        p = [at(x, y, a1 + (a2 - a1) * k / n, r) for k in range(n + 1)]
        self.path('M ' + ' L '.join(f'{u:.1f} {v:.1f}' for u, v in p), color, w)
        if head:
            arrow(self, *p[-3], *p[-1], color, w)
        if lab:
            self.t(*[v + d for v, d in zip(at(x, y, (a1 + a2) / 2, r + 15), (0, 5))], lab, color, size)

    def dim(self, x1, y1, x2, y2, lab, off=14, color=GREY):
        """A measured length, with small bars at the ends."""
        a = math.atan2(y2 - y1, x2 - x1)
        nx, ny = -math.sin(a), math.cos(a)
        self.line(x1, y1, x2, y2, color, 1.5)
        for x, y in ((x1, y1), (x2, y2)):
            self.line(x - 5 * nx, y - 5 * ny, x + 5 * nx, y + 5 * ny, color, 1.5)
        x, y = (x1 + x2) / 2 + off * nx, (y1 + y2) / 2 + off * ny + 5
        self.t(x, y, lab, color, 13.5, 'middle' if abs(nx) < .5 else ('start' if off * nx > 0 else 'end'))

    def slope(self, x, y, base, tan, lab='θ'):
        """A slope with its sharp corner at the bottom right (x, y); it climbs to the left. Gives back a function: how far up the slope -> point."""
        a = math.atan(tan)
        self.poly([(x, y), (x - base, y), (x - base, y - base * tan)], SAND)
        self.arc(x, y, 46, 180 - deg(a), 180, INK)
        self.t(*[v + d for v, d in zip(at(x, y, 180 - deg(a) / 2, 62), (0, 5))], lab)
        return lambda d, up=0: (x - d * math.cos(a) + up * math.sin(a), y - d * math.sin(a) - up * math.cos(a))

    def rope(self, *pts, color=INK, w=2):
        for p, q in zip(pts, pts[1:]):
            self.line(*p, *q, color, w)


def sheet(names, folder, out, cols=3):
    """A contact sheet for looking at the pictures (needs ImageMagick)."""
    import subprocess
    subprocess.run(['magick', 'montage', '-density', '60', *[os.path.join(folder, n) for n in names], '-tile', f'{cols}x', '-geometry', '+8+8', '-background', '#888', out], check=True)
