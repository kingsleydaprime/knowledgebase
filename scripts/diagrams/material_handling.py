"""Check the numbers of Material Handling Systems Design, then draw its pictures.

    python3 scripts/diagrams/material_handling.py

Run from the vault root. Lesson: facility-planning/03-material-handling-systems-design.md. Output: facility-planning/images/mat-*.svg.
"""
import math

from calculus_117 import arrow
from facility_layout import LILAC, MINT, OUT, ROSE, SAND, near, person, up, used
from mock_kit import BLUE, GREEN, GREY, INK, ORANGE, RED, SKY, Pic, axes, curve
from robust_norms import box

LESSON = 'facility-planning/03-material-handling-systems-design.md'


def fit(pallet, carton):
    """Whole cartons on a pallet (length, width, height), all turned the same way."""
    return [int(p / c + 1e-9) for p, c in zip(pallet, carton)]


def cycle(d, v, a, b):
    return a + b + 2 * d / v


def trucks(R, T, E):
    return R * T / (60 * E)


def even(F1, c1, F2, c2):
    """The number of loads at which two methods cost the same."""
    return (F2 - F1) / (c1 - c2)


def crane(x, y, vx, vy):
    return max(x / vx, y / vy)


WAYS = (('hands', 0, 50, BLUE), ('forklift', 6000, 20, ORANGE), ('conveyor', 24000, 2, GREEN))


def check():
    assert fit((1.2, 1.0, 1.25), (.4, .3, .25)) == [3, 3, 5] and fit((1.2, 1.0, 1.25), (.3, .4, .25))[:2] == [4, 2] and 900 / 45 == 20
    T = cycle(60, 80, .5, .5)
    assert near(T, 2.5) and near(trucks(40, T, .8), 2.08, .005) and near(cycle(56, 80, .5, .5), 2.4) and near(trucks(40, 2.4, .8), 2)
    assert near(10 * .6, 6) and near(30 / .6, 50) and near(30 / 6, 5)
    assert near(even(0, 50, 6000, 20), 200) and near(even(6000, 20, 24000, 2), 1000)
    cost = lambda n: min(WAYS, key=lambda w: w[1] + w[2] * n)[0]  # noqa: E731
    assert [cost(n) for n in (100, 300, 999, 1200)] == ['hands', 'forklift', 'forklift', 'conveyor']
    assert crane(30, 6, 2, .5) == 15 and 3600 / 50 == 72 and math.factorial(10) > 3_000_000
    assert math.prod(fit((1.0, 1.2, 1.2), (.5, .3, .2))) == 48 and up(trucks(30, 4, .75)) == 3 and near(900 / 60 * .8, 12) and near(even(3000, 25, 9000, 10), 400) and near(crane(24, 8, 1.5, .4), 20)


def carton(s, x, y, w=26, h=18):
    s.rect(x, y, w, h, '#fcd34d', INK, 1.2)


def forklift(s, x, y, load=True):
    s.rect(x, y - 34, 46, 26, ORANGE, INK, 1.8), s.line(x + 8, y - 34, x + 12, y - 62, INK, 2.4), s.line(x + 12, y - 62, x + 40, y - 62, INK, 2.4), s.line(x + 40, y - 62, x + 44, y - 34, INK, 2.4)
    s.line(x + 52, y - 74, x + 52, y - 4, INK, 4), s.line(x + 52, y - 12, x + 88, y - 12, INK, 3), s.circle(x + 10, y - 6, 7, INK), s.circle(x + 38, y - 6, 7, INK)
    if load:
        for i in range(3):
            carton(s, x + 56, y - 31 - 18 * i, 30, 17)


def pictures():
    made = []

    def save(s, n):
        s.save(n, OUT), made.append(n)

    s = Pic(660, 120, 'Where the time of a shirt goes')
    s.rect(20, 40, 90, 44, GREEN, INK, 1.8, .7), s.rect(110, 40, 200, 44, ORANGE, INK, 1.8, .7), s.rect(310, 40, 330, 44, ROSE, INK, 1.8)
    s.t(65, 67, 'work'), s.t(210, 67, 'moving'), s.t(475, 67, 'waiting'), s.t(20, 28, 'the time of one shirt in the factory', INK, 15, 'start'), s.t(640, 108, 'a sketch, not a measurement', GREY, 13.5, 'end')
    save(s, 'mat-time.svg')

    s = Pic(680, 200, 'The material handling equation')
    for x, c, a, b in ((210, SKY, 'materials', 'what'), (390, SAND, 'moves', 'where, when'), (580, MINT, 'methods', 'how, who')):
        s.circle(x, 100, 66, c, INK), s.t(x, 98, a, INK, 17), s.t(x, 122, b, GREY, 15)
    s.t(300, 109, '+', INK, 28), s.t(485, 109, '=', INK, 28), s.t(65, 98, 'why?', RED, 26), s.t(65, 122, 'ask first', RED, 14), arrow(s, 104, 92, 138, 92, RED, 3)
    save(s, 'mat-equation.svg')

    s = Pic(660, 270, 'Loose cartons and a unit load')
    for x, y in ((30, 205), (68, 212), (110, 198), (48, 180), (90, 172), (150, 208), (135, 180), (178, 190)):
        carton(s, x, y, 32, 22)
    s.t(120, 255, 'one at a time', RED, 16)
    for r in range(5):
        for c in range(3):
            carton(s, 350 + 40 * c, 203 - 25 * (r + 1), 40, 25)
    s.rect(344, 203, 132, 7, '#b45309', INK, 1.2), s.rect(350, 210, 16, 12, '#b45309', INK, 1), s.rect(402, 210, 16, 12, '#b45309', INK, 1), s.rect(454, 210, 16, 12, '#b45309', INK, 1)
    s.dim(490, 78, 490, 203, '5 layers', -40), s.t(410, 66, '9 in a layer', INK, 15), arrow(s, 218, 150, 262, 150, GREEN, 4), forklift(s, 254, 222, False), s.line(20, 223, 640, 223, INK, 2), s.t(410, 255, '45 move as one', GREEN, 16)
    save(s, 'mat-unit.svg')

    s = Pic(720, 400, 'Families of handling equipment')
    s.line(20, 110, 220, 110, INK, 3), s.line(20, 122, 220, 122, INK, 1.4)
    for i in range(11):
        s.circle(26 + 19 * i, 116, 5, GREY)
    for i in range(3):
        carton(s, 40 + 62 * i, 88, 34, 22)
    arrow(s, 70, 70, 170, 70, GREEN, 3), s.t(120, 158, 'conveyor', INK, 16)
    s.line(260, 40, 460, 40, INK, 6), s.line(268, 40, 268, 136, INK, 4), s.line(452, 40, 452, 136, INK, 4), s.rect(340, 42, 34, 14, ORANGE, INK, 1.4), s.line(357, 56, 357, 88, INK, 2), s.arc(357, 94, 6, 90, -120, INK, 2.4, False), s.rect(330, 102, 54, 28, '#cbd5e1', INK, 1.6), s.t(360, 158, 'crane', INK, 16)
    forklift(s, 550, 136), s.line(530, 136, 700, 136, INK, 2), s.t(610, 158, 'forklift', INK, 16)
    s.line(60, 340, 300, 340, BLUE, 3, '8 5'), s.rect(130, 306, 90, 22, SKY, INK, 1.8), s.circle(148, 332, 7, INK), s.circle(202, 332, 7, INK), carton(s, 150, 276, 48, 30), arrow(s, 235, 316, 285, 316, GREEN, 3), s.t(180, 376, 'AGV: follows a line, no driver', INK, 16)
    for r in range(5):
        s.line(420, 200 + 34 * r, 680, 200 + 34 * r, INK, 2)
        for c in range(6):
            if (r * 5 + c * 3) % 4 and r < 4 and c != 3:
                carton(s, 428 + 43 * c, 213 + 34 * r, 30, 20)
    s.line(420, 200, 420, 344, INK, 3), s.line(680, 200, 680, 344, INK, 3), s.line(572, 190, 572, 348, ORANGE, 5), s.rect(558, 246, 28, 22, ORANGE, INK, 1.4), s.t(550, 376, 'AS/RS: racks with a crane', INK, 16)
    save(s, 'mat-family.svg')

    s = Pic(560, 370, 'Which family?')
    s.line(80, 310, 540, 310, INK, 2.4), s.line(80, 310, 80, 20, INK, 2.4)
    for x, y, w, h, c, n in ((100, 215, 170, 75, SAND, 'forklift, trolley'), (350, 215, 170, 75, LILAC, 'crane'), (225, 125, 170, 70, SKY, 'AGV'), (350, 35, 170, 70, MINT, 'conveyor')):
        s.rect(x, y, w, h, c, INK, 1.8), s.t(x + w / 2, y + h / 2 + 5, n, INK, 16)
    s.t(100, 336, 'the road changes', GREY, 15, 'start'), s.t(540, 336, 'always the same road', GREY, 15, 'end'), s.t(72, 295, 'few', GREY, 15, 'end'), s.t(72, 45, 'many', GREY, 15, 'end'), s.t(72, 175, 'loads', INK, 15, 'end'), s.t(310, 360, 'the road', INK, 15)
    save(s, 'mat-choose.svg')

    s = Pic(560, 260, 'One round of a forklift')
    for x, y, n, t, c in ((200, 26, 'drives full', '0.75 min', GREEN), (390, 98, 'puts down', '0.5 min', SKY), (200, 176, 'drives empty', '0.75 min', ROSE), (20, 98, 'picks up', '0.5 min', SKY)):
        box(s, x, y, 150, 58, n, t, c if c != GREEN else MINT)
    for a in ((100, 94, 194, 58), (354, 58, 450, 94), (450, 160, 354, 204), (194, 204, 100, 160)):
        arrow(s, *a, INK, 3)
    s.t(275, 125, '2.5 min', RED, 20), s.t(275, 146, 'a round', RED, 14)
    save(s, 'mat-cycle.svg')

    s = Pic(680, 190, 'A conveyor')
    s.line(40, 110, 640, 110, INK, 4), s.line(40, 126, 640, 126, INK, 1.6)
    for i in range(31):
        s.circle(46 + 19.6 * i, 118, 6, GREY)
    for i in range(10):
        carton(s, 56 + 60 * i, 80, 34, 29)
    s.dim(73, 66, 133, 66, '0.6 m', -10, BLUE), s.dim(40, 150, 640, 150, '30 m, with 50 boxes (not all are drawn)', 18), arrow(s, 380, 50, 520, 50, GREEN, 4), s.t(450, 38, '6 m a minute', GREEN, 16)
    save(s, 'mat-conveyor.svg')

    s = Pic(640, 380, 'Three ways to move, and their cost')
    P = axes(s, 90, 320, 520, 280, (0, 1400), (0, 35), range(0, 1401, 200), range(0, 36, 5), 'loads a day', '₦ thousand a day')
    for (n, F, c, col), end in zip(WAYS, (700, 1400, 1400)):
        curve(s, P, lambda q, F=F, c=c: (F + c * q) / 1000, 0, end, col, 3)
    for n, y in ((200, 10), (1000, 26)):
        s.circle(*P(n, y), 7, RED), s.line(*P(n, y), *P(n, 0), RED, 1.4, '5 4'), s.t(P(n, y)[0] + 10, P(n, 2)[1], f'{n:,}', RED, 16, 'start')
    s.t(*P(610, 33), 'hands', BLUE, 16, 'end'), s.t(*P(1230, 33), 'forklift', ORANGE, 16, 'end'), s.t(*P(30, 25.5), 'conveyor', GREEN, 16, 'start')
    save(s, 'mat-breakeven.svg')

    s = Pic(640, 290, 'A crane that moves two ways at once')
    x0, y0, k = 60, 240, 15
    for r in range(5):
        s.line(x0, y0 - 2 * r * k, x0 + 36 * k, y0 - 2 * r * k, GREY, 1.6)
    for c in range(13):
        s.line(x0 + 3 * c * k, y0, x0 + 3 * c * k, y0 - 8 * k, GREY, 1.6)
    s.circle(x0, y0, 8, INK), s.rect(x0 + 30 * k - 13, y0 - 6 * k - 13, 26, 26, '#fcd34d', INK, 1.8), arrow(s, x0, y0, x0 + 30 * k - 16, y0 - 6 * k + 4, GREY, 2.4)
    arrow(s, x0, y0 + 16, x0 + 30 * k, y0 + 16, BLUE, 4), arrow(s, x0 + 32 * k, y0, x0 + 32 * k, y0 - 6 * k, ORANGE, 4), s.t(x0 + 15 * k, y0 + 38, '30 m at 2 m/s: 15 s', BLUE, 16), s.t(x0 + 36 * k, 92, '6 m at 0.5 m/s: 12 s', ORANGE, 16, 'end'), s.t(x0, 60, 'both at once: 15 s, not 27 s', RED, 16, 'start')
    save(s, 'mat-asrs.svg')

    s = Pic(560, 400, 'The steps of a handling design')
    N = ('1 why?', '2 the moves', '3 unit load', '4 family', '5 the size', '6 the cost', '7 people', '8 layout')
    pts = [(280 + 195 * math.sin(math.pi / 4 * i), 200 - 155 * math.cos(math.pi / 4 * i)) for i in range(8)]
    for i, (x, y) in enumerate(pts):
        s.rect(x - 53, y - 20, 106, 40, ROSE if i == 7 else SKY, INK, 2), s.t(x, y + 5, N[i], INK, 15)
        a = [280 + 195 * math.sin(math.pi / 4 * (i + .42)), 200 - 155 * math.cos(math.pi / 4 * (i + .42))]
        b = [280 + 195 * math.sin(math.pi / 4 * (i + .62)), 200 - 155 * math.cos(math.pi / 4 * (i + .62))]
        arrow(s, *a, *b, RED if i == 7 else INK, 3)
    s.t(280, 196, 'go round again', RED, 16), s.t(280, 218, 'until nothing changes', GREY, 14)
    save(s, 'mat-steps.svg')
    used(LESSON, OUT, made)


if __name__ == '__main__':
    check()
    pictures()
    print('all numbers agree; pictures drawn')
