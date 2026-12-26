"""Check the three LAG-SSG 574 mock exams (Introductory Energy Economics), then draw their pictures.

    python3 scripts/diagrams/ccmas574_mocks.py

Run from the vault root. Papers: unilag-ccmas-systems-engineering/500l/lag-ssg-574-mock-exam-1.md to -3.md. Each market is
solved again here with whole fractions. Output: engineering-economics/images/ccmas574-*.svg.
"""
from fractions import Fraction as F

from mock_kit import BLUE, GREEN, GREY, INK, ORANGE, RED, SKY, WOOD, Paper, Pic, arrow, axes, drawn

OUT = 'engineering-economics/images'


def meet(a, b, c, d):
    """Where a + b x = c + d x: gives x and the common value."""
    x = F(c - a, b - d)
    return x, a + b * x


def pct(old, new):
    return F(new - old, old) * 100


def check():
    m1, m2, m3 = P = [Paper(f'unilag-ccmas-systems-engineering/500l/lag-ssg-574-mock-exam-{n}.md') for n in (1, 2, 3)]
    # mock 1
    assert [sum(r) for r in ((3, 5, 2), (4, 7, 4), (6, 9, 5))] == [10, 15, 20]
    m1.has('1a', 10, 15, 20)
    assert pct(5000, 4500) == -10 and pct(800, 1000) == 25 and F(-10, 25) == F(-4, 10)
    m1.has('2a', -10, 25, -.4, 800 * 5000, 1000 * 4500)
    y = [20, 12, 7, 5]
    assert [a - b for a, b in zip(y, y[1:])] == [8, 5, 2]
    m1.has('3a', 8, 5, 2)
    assert meet(240, -4, 40, 6) == (20, 160) and (240 - 60, 40 + 90) == (180, 130) and F(1, 2) * 160 * 40 == 3200
    m1.has('4a', 20, 160), m1.has('4b', 180, 130, 50), m1.has('4c', 3200)
    q = [0, 4, 7, 9, 10]
    mrp = [(b - a) * 6000 for a, b in zip(q, q[1:])]
    assert mrp == [24000, 18000, 12000, 6000] and sum(v >= 12500 for v in mrp) == 2
    m1.has('5a', 2, 12000, 24000, 18000, 6000), m1.has('5c', 1800000)
    assert meet(300, -1, 60, 2)[0] == 80 and meet(300, -1, 120, 2)[0] == 60 and meet(300, -1, 60 + 60, 2)[0] == 60
    m1.has('6a', 80, 60), m1.has('6b', 600, 600000)
    # mock 2
    assert pct(8000, 6000) == -25 and pct(40, 52) == 30
    m2.has('1a', -25, 30), m2.has('2a', -.5, 1.5), m2.has('2b', .6, -.2), m2.has('3b', 4, 24000)
    assert meet(200, -2, 20, 4) == (30, 140) and meet(200, -2, 50, 4) == (25, 150)
    m2.has('4b', 30, 140, 25, 150)
    assert meet(1200, -80, 200, 120) == (5, 800) and (1200 - 480, 200 + 720) == (720, 920)
    m2.has('5a', 5, 800), m2.has('5b', 720, 920, 200, 80)
    L = [sum(r) for r in ((50, 40, 25), (35, 25, 15), (20, 10, 10))]
    assert L == [115, 75, 40] and sum(v >= 70 for v in L) == 2
    m2.has('6b', 115, 75, 40, 2, 0)
    # mock 3
    m3.has('1b', 30, 10, 25), m3.has('2a', -.1, -2, -1), m3.has('2c', 200000, 176000)
    c = [8 * m + 5 * w for m, w in zip((1, 2, 3, 4), (9, 6, 4, 3))]
    assert c == [53, 46, 44, 47]
    m3.has('3a', *c)
    assert meet(100, -2, 20, 2) == (20, 60)
    m3.has('4a', 20, 60, 400), m3.has('4b', 18000, 12000)
    g, k = 18, 12
    assert 60 - 2 * g + k == 2 * g and 30 - 2 * k + g == 2 * k
    m3.has('5a', 12, 18, 1800, 1200)
    assert meet(200, -1, 50, 2)[0] == 50 and meet(230, -1, 50, 2)[0] == 60
    m3.has('6a', 50, 60), m3.has('6b', 140000)
    return P


def seg(s, p, a, b, color, w=3, dash=None):
    s.line(*p(*a), *p(*b), color, w, dash)


def dot(s, p, x, y, t='', dx=10, dy=-8, color=RED, an='start'):
    s.circle(*p(x, y), 5.5, color)
    if t:
        s.t(p(x, y)[0] + dx, p(x, y)[1] + dy, t, color, 14, an)


def draw():
    s = Pic(540, 330, 'Market demand for cooking gas')
    p = axes(s, 80, 280, 420, 230, (0, 25), (800, 1600), (0, 5, 10, 15, 20, 25), (800, 1000, 1200, 1400, 1600), 'quantity (kg a month)', 'price (naira a kg)', fy=lambda v: f'{v:,}')
    seg(s, p, (10, 1400), (20, 1000), BLUE)
    for q, r in ((10, 1400), (15, 1200), (20, 1000)):
        dot(s, p, q, r, f'{q} kg')
    s.save('ccmas574-m1-demand.svg', OUT)

    s = Pic(520, 340, 'The isoquant of the clinic')
    p = axes(s, 70, 290, 400, 240, (0, 5), (0, 24), range(6), range(0, 25, 4), 'solar panels', 'diesel (litres)')
    pts = [(1, 20), (2, 12), (3, 7), (4, 5)]
    for a, b in zip(pts, pts[1:]):
        seg(s, p, a, b, BLUE)
    for x, y in pts:
        dot(s, p, x, y, f'({x}, {y})')
    s.t(p(3.6, 14)[0], p(3.6, 14)[1], 'same electricity', BLUE), s.t(p(3.6, 12.4)[0], p(3.6, 12.4)[1], 'at every point', BLUE)
    s.save('ccmas574-m1-isoquant.svg', OUT)

    s = Pic(600, 380, 'Smoke: the market and the best quantity')
    p = axes(s, 70, 325, 420, 280, (0, 120), (0, 320), (0, 20, 40, 60, 80, 100, 120), (0, 60, 120, 180, 240, 300), 'units (thousands a day)', 'naira a unit')
    s.poly([p(60, 240), p(80, 220), p(80, 280)], RED, 'none', 0, .35)
    seg(s, p, (0, 300), (120, 180), BLUE), seg(s, p, (0, 60), (120, 300), ORANGE), seg(s, p, (0, 120), (100, 320), RED)
    for x, y, t, c in ((80, 220, 'market 80', INK), (60, 240, 'best 60', GREEN)):
        s.line(*p(x, y), *p(x, 0), c, 1.6, '5 4'), s.circle(*p(x, y), 5.5, c)
    s.t(p(80, 220)[0] + 12, p(80, 220)[1] + 56, 'market 80', INK, 14, 'start'), s.t(p(60, 240)[0] - 12, p(60, 240)[1] - 22, 'best 60', GREEN, 14, 'end')
    s.t(p(120, 180)[0] + 8, p(120, 180)[1] + 5, 'demand', BLUE, 14, 'start'), s.t(p(120, 300)[0] + 8, p(120, 300)[1] + 5, "seller's cost", ORANGE, 14, 'start')
    s.t(p(100, 320)[0] - 8, p(100, 320)[1] - 8, 'full cost', RED, 14, 'start'), s.t(p(84, 249)[0], p(84, 249)[1] + 5, 'loss', RED, 14, 'start')
    s.save('ccmas574-m1-smoke.svg', OUT)

    for name, title, new in (('m2-supply', 'Supply shifts to the right', 'supply'), ('m3-shift', 'Demand shifts to the right', 'demand')):
        s = Pic(560, 350, title)
        p = axes(s, 70, 300, 400, 250, (60, 200), (0, 60), (60, 100, 140, 150, 200) if new == 'supply' else (), (0, 25, 30, 60) if new == 'supply' else (), 'quantity', 'price')
        D = lambda q: (200 - q) / 2  # noqa: E731
        S0, S1, D1 = lambda q: (q - 20) / 4, lambda q: (q - 50) / 4, lambda q: (240 - q) / 2  # noqa: E731
        up = lambda f, a, b, c, d=None: seg(s, p, (a, f(a)), (b, f(b)), c, 3, d)  # noqa: E731
        lab = lambda q, y, t, c: s.t(p(q, y)[0] + 6, p(q, y)[1] + 5, t, c, 14, 'start')  # noqa: E731
        up(D, 82, 190, BLUE), up(S0, 60, 196, GREY if new == 'supply' else ORANGE)
        if new == 'supply':
            up(S1, 62, 196, ORANGE), dot(s, p, 140, 30, 'old', 0, -12, INK, 'middle'), dot(s, p, 150, 25, 'new', 2, 24, RED, 'middle')
            lab(196, S0(196), 'old supply', GREY), lab(196, S1(196), 'new supply', ORANGE), lab(190, 5, 'demand', BLUE)
            arrow(s, *p(82, 15), *p(107, 15), RED, 2.4)
        else:
            up(D1, 122, 196, RED), dot(s, p, 140, 30, 'old', 0, 26, INK, 'middle')
            q = F(500, 3)
            dot(s, p, float(q), float((240 - q) / 2), 'new', 0, -14, RED, 'middle')
            lab(190, 5, 'old demand', BLUE), lab(196, D1(196), 'new demand', RED), lab(196, S0(196), 'supply', ORANGE)
            arrow(s, *p(104, 49), *p(136, 49), RED, 2.4)
        s.save(f'ccmas574-{name}.svg', OUT)

    s = Pic(620, 270, 'The two extreme demand curves')
    for x, t, c in ((60, 'perfectly inelastic', 'v'), (360, 'perfectly elastic', 'h')):
        s.line(x, 210, x + 210, 210, INK, 2), s.line(x, 210, x, 40, INK, 2)
        s.line(*((x + 105, 210, x + 105, 50) if c == 'v' else (x, 120, x + 200, 120)), BLUE, 4)
        s.t(x + 105, 256, t), s.t(x + 105, 232, 'quantity', GREY, 13), s.t(x, 28, 'price', GREY, 13)
    s.save('ccmas574-m3-extremes.svg', OUT)

    s = Pic(560, 370, 'Consumer surplus and producer surplus')
    p = axes(s, 70, 320, 400, 270, (0, 40), (0, 110), (0, 10, 20, 30, 40), (0, 20, 60, 100), 'kits (hundreds)', 'price (thousand naira)')
    s.poly([p(0, 100), p(20, 60), p(0, 60)], BLUE, 'none', 0, .25), s.poly([p(0, 20), p(20, 60), p(0, 60)], ORANGE, 'none', 0, .3)
    seg(s, p, (0, 100), (40, 20), BLUE), seg(s, p, (0, 20), (40, 100), ORANGE), seg(s, p, (0, 60), (20, 60), INK, 1.8, '5 4')
    dot(s, p, 20, 60, '(20, 60)', 12, 5)
    s.t(p(6, 72)[0], p(6, 72)[1] + 5, 'buyers: 400', BLUE), s.t(p(6, 48)[0], p(6, 48)[1] + 5, 'sellers: 400', ORANGE)
    s.t(p(40, 20)[0] + 6, p(40, 20)[1] + 5, 'demand', BLUE, 14, 'start'), s.t(p(40, 100)[0] + 6, p(40, 100)[1] + 5, 'supply', ORANGE, 14, 'start')
    s.save('ccmas574-m3-surplus.svg', OUT)


if __name__ == '__main__':
    P = check()
    draw()
    drawn(P)
