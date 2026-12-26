"""Check every number in engineering-economics/44-feasibility-and-the-business-case.md, then draw its pictures.

    python3 scripts/diagrams/feasibility.py

Run from the vault root. Output: engineering-economics/images/ee-44-*.svg.
"""
from calculus_117 import arrow
from mock_kit import BLUE, GREEN, GREY, INK, ORANGE, RED, SKY, Pic, axes
from robust_norms import box

OUT = 'engineering-economics/images'
LESSON = 'engineering-economics/44-feasibility-and-the-business-case.md'
PA = round((1 - 1.2 ** -5) / .2, 4)
FULL, RUN, COST = 240 * 200 * 300, 5_600_000, 12_000_000


def npv(occupancy):
    return (FULL * occupancy - RUN) * PA - COST


def check():
    text = open(LESSON, encoding='utf-8').read()
    near = lambda a, b, tol=1e-6: abs(a - b) <= tol  # noqa: E731
    assert PA == 2.9906 and near(240 / 6 * .25 / .6, 16.7, .05) and near(30 / (5 * .75), 8) and near(12 / (5 * .6), 4)
    assert near(FULL * .7 - RUN, 4_480_000) and near(npv(.7), 1_397_888, 1) and round(COST / PA) == 4_012_573
    be = (COST / PA + RUN) / FULL
    assert round(be, 3) == .668 and round(160 / 240, 2) == .67 and round(npv(.5) / 1e6, 1) == -7.2 and near(6.3 / 9, .7)
    for x in ('16.7', '4480000', '1397888', '4012573', '9612573', '0.668', '₦7.2 million'):
        assert x in text, x


def pictures():
    s = Pic(620, 300, 'The cold room')
    s.rect(60, 90, 480, 170, SKY, BLUE, 3)
    for i in range(8):
        s.rect(70 + 58.5 * i, 58, 52, 24, '#1e3a8a', '#93c5fd', 1.6)
    s.t(300, 44, '8 kW of panels', INK, 16)
    for x0 in (80, 370):
        for i in range(3):
            for j in range(4):
                s.rect(x0 + 52 * i, 220 - 36 * j + 6, 44, 28, '#fde68a', ORANGE, 1.6)
    s.t(300, 180, 'path', GREY, 15), s.t(300, 284, '16.7 square metres, 240 crates', INK, 16)
    s.save('ee-44-room.svg', OUT)

    s = Pic(620, 340, 'NPV against occupancy')
    P = axes(s, 80, 280, 480, 220, (40, 100), (-12, 16), [40, 50, 60, 70, 80, 90, 100], [-12, -6, 0, 6, 12], 'places rented (%)', 'NPV (million naira)')
    s.line(*P(40, 0), *P(100, 0), INK, 1.8), s.line(*P(40, npv(.4) / 1e6 if npv(.4) / 1e6 > -12 else -12), *P(40, -12), GREY, 0.1)
    lo = 100 * ((-12e6 + COST) / PA + RUN) / FULL
    a = max(40, lo)
    s.line(*P(a, npv(a / 100) / 1e6), *P(100, npv(1) / 1e6), BLUE, 3.4)
    for o, lab, c, dx, dy, an in ((66.8, 'breaks even at 67%', INK, 12, 22, 'start'), (70, "Tunde's guess", GREEN, -10, -12, 'end'), (50, 'loss of 7.2 million', RED, 14, 8, 'start')):
        x, y = P(o, npv(o / 100) / 1e6)
        s.ball(x, y, 7, fill=c), s.t(x + dx, y + dy, lab, c, 15, an)
    s.save('ee-44-breakeven.svg', OUT)

    s = Pic(760, 230, 'Three gates')
    box(s, 10, 50, 90, 54, 'idea', '', '#f8fafc', GREY)
    for i, (n, q, f, c) in enumerate((('technical', 'can we build it?', SKY, BLUE), ('financial', 'does it pay?', '#fef3c7', ORANGE), ('social', 'will people accept?', '#dcfce7', GREEN))):
        x = 140 + 175 * i
        box(s, x, 50, 140, 54, n, q, f, c), arrow(s, x - (40 if i == 0 else 35), 77, x - 3, 77, INK, 2.4), arrow(s, x + 70, 104, x + 70, 165, RED, 2.2)
    arrow(s, 630, 77, 662, 77, INK, 2.4), box(s, 665, 50, 85, 54, 'money', '', '#dcfce7', GREEN)
    box(s, 140, 168, 490, 46, 'not yet: change the plan and try again', '', '#fee2e2', RED), s.line(140, 191, 55, 191, RED, 2.4), arrow(s, 55, 191, 55, 107, RED, 2.4)
    s.save('ee-44-gates.svg', OUT)


if __name__ == '__main__':
    check()
    pictures()
    print('all numbers agree; pictures drawn')
