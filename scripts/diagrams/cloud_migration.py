"""Check every worked number in devops/08-cloud/05-cloud-migration-management-and-cost.md, then draw its pictures.

    python3 scripts/diagrams/cloud_migration.py

Run from the vault root. Output: devops/images/cm-*.svg. The functions are used again by ccmas559_mocks.py.
"""
import math

from calculus_117 import arrow
from mock_kit import BLUE, GREEN, GREY, INK, ORANGE, RED, SKY, Pic, axes
from robust_norms import box

OUT = 'devops/images'
LESSON = 'devops/08-cloud/05-cloud-migration-management-and-cost.md'
MONTH = 730
near = lambda a, b, tol=1e-9: abs(a - b) <= tol  # noqa: E731


def copy_hours(gb, mbps, part):
    return gb * 8000 / (mbps * part) / 3600


def right_size(now, busy, accept):
    return math.ceil(now * busy / accept - 1e-9)


def equal_hours(committed, demand, hours=MONTH):
    return committed / demand * hours


def forecast(spent, days, month=30):
    return spent / days * month


def check():
    text = open(LESSON, encoding='utf-8').read()

    def has(*xs):
        for x in xs:
            assert x in text, x
    assert near(copy_hours(900, 100, .8), 25) and round(25 / 8) == 3 and near(copy_hours(180, 100, .8), 5)
    has('90000', '25 \\text{ h}', '18000')
    assert 6000 / 48 + 90 + 300 == 515 and 2 * 70 + 120 + 45 + 100 == 405 and 515 - 300 == 215 and 405 - 100 == 305
    has('515', '405', '215', '305')
    assert round(8 * .14 / .6, 2) == 1.87 and right_size(8, .14, .6) == 2 and near(280 / 8 * 2, 70) and right_size(16, .15, .6) == 4
    has('1.87')
    assert near(equal_hours(.06, .10), 438) and near(220 * .1, 22) and near(730 * .06, 43.8) and near(730 * .04, 29.2) and near(equal_hours(.14, .2), 511)
    has('438', '43.80', '29.20', '511')
    assert near(forecast(186, 12), 465) and 465 - 400 == 65 and near(405 / 8100, .05) and near(forecast(72, 8), 270)
    has('465', '270')


def pictures():
    s = Pic(700, 400, 'Choosing a way to move')
    qs = (('Does anybody use it?', 'no', 'retire'), ('Can it move now?', 'no', 'retain'), ('Is there a ready service?', 'yes', 'repurchase'), ('Is one part a pain?', 'yes', 'replatform'), ('Must it scale a lot?', 'yes', 'refactor'))
    for i, (q, w, r) in enumerate(qs):
        y = 20 + 66 * i
        box(s, 120, y, 250, 42, q, '', SKY, BLUE), box(s, 500, y, 150, 42, r, '', '#fef3c7', ORANGE)
        arrow(s, 370, y + 21, 497, y + 21, ORANGE, 2.4), s.t(432, y + 14, w, ORANGE, 15)
        arrow(s, 245, y + 42, 245, y + 64, BLUE, 2.4), s.t(258, y + 59, 'yes' if w == 'no' else 'no', BLUE, 14, 'start')
    box(s, 120, 350, 250, 42, 'rehost', '', '#dcfce7', GREEN)
    s.save('cm-rs.svg', OUT)

    s = Pic(760, 240, 'Four stages of a cutover')
    for i, (name, link, old, new) in enumerate((('1. copy', 'all the data', 1, 0), ('2. follow', 'every change', 1, 0), ('3. short stop', 'the last ones', 0, 0), ('4. new one serves', '', 0, 1))):
        x = 14 + 188 * i
        s.rect(x, 40, 168, 180, '#f8fafc', GREY, 1.4), s.t(x + 84, 28, name, INK, 16)
        for y, lab, on in ((56, 'old', old), (152, 'new', new)):
            box(s, x + 24, y, 120, 50, lab, 'serves' if on else 'no writes' if i == 2 else 'waits' if i == 3 else 'fills up', '#dcfce7' if on else '#e2e8f0', GREEN if on else GREY)
        if link:
            arrow(s, x + 40, 108, x + 40, 149, BLUE, 2.8), s.t(x + 52, 134, link, BLUE, 13, 'start')
    s.save('cm-cutover.svg', OUT)

    s = Pic(680, 210, 'Two bills side by side')
    k = .98
    for y, name, parts in ((40, 'cloud', ((140, 'machines', BLUE), (120, 'database', GREEN), (45, 'files', ORANGE), (100, 'time', GREY))), (120, 'old server', ((125, 'server', BLUE), (90, 'power', ORANGE), (300, 'time', GREY)))):
        x = 100
        s.t(90, y + 27, name, INK, 15, 'end')
        for v, lab, c in parts:
            s.rect(x, y, v * k, 42, c, '#ffffff', 1.6), s.t(x + v * k / 2, y + 26, v, '#ffffff', 15), s.t(x + v * k / 2, y + 60, lab, GREY, 12)
            x += v * k
        s.t(x + 10, y + 27, f'${sum(p[0] for p in parts)}', RED, 16, 'start')
    s.save('cm-bill.svg', OUT)

    s = Pic(600, 320, 'Promise or by the hour')
    P = axes(s, 70, 260, 480, 200, (0, 730), (0, 80), [0, 200, 400, 600], [0, 20, 40, 60, 80], 'hours used in a month', 'cost (dollars)')
    s.line(*P(0, 43.8), *P(730, 43.8), BLUE, 3), s.line(*P(0, 0), *P(730, 73), RED, 3), s.ball(*P(438, 43.8), 7, fill=INK), s.ball(*P(220, 22), 7, fill=ORANGE)
    s.t(*P(120, 48), 'promise', BLUE, 16), s.t(*P(600, 68), 'on demand', RED, 16, 'end'), s.t(*P(455, 35), '438 h', INK, 15, 'start'), s.t(*P(240, 16), 'test machine', ORANGE, 15, 'start')
    s.save('cm-commit.svg', OUT)


if __name__ == '__main__':
    check()
    pictures()
    print('all numbers agree; pictures drawn')
