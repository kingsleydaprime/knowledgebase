"""Check every worked number in devops/08-cloud/04-cloud-databases.md, then draw its pictures.

    python3 scripts/diagrams/cloud_databases.py

Run from the vault root. Output: devops/images/cd-*.svg. The functions are used again by ccmas559_mocks.py.
"""
import math
import re
import subprocess
import sys
import tempfile

from calculus_117 import arrow
from mock_kit import BLUE, GREEN, GREY, INK, ORANGE, RED, SKY, Pic, axes
from robust_norms import box

OUT = 'devops/images'
LESSON = 'devops/08-cloud/04-cloud-databases.md'
YEAR = 8760
near = lambda a, b, tol=1e-9: abs(a - b) <= tol  # noqa: E731


def pair(a, n=2):
    """Availability of n copies which fail separately, when one is enough."""
    return 1 - (1 - a) ** n


def down(a, hours=YEAR):
    return (1 - a) * hours


def copies(load, limit, part=.7):
    return math.ceil(load / (limit * part) - 1e-9)


def check():
    text = open(LESSON, encoding='utf-8').read()

    def has(*xs):
        for x in xs:
            assert x in text, x
    assert near(down(.995), 43.8) and near(pair(.995), .999975) and near(down(pair(.995)), .219) and round(.219 * 60) == 13
    has('43.8', '0.999975', '0.219')
    assert 200 * 15 == 3000 and round(200 / 12) == 17
    has('3000', '{17}')
    assert near(2500 * .7, 1750) and round(9000 / 1750, 2) == 5.14 and copies(9000, 2500) == 6 and round(3000 / 1750, 2) == 1.71 and copies(3000, 2500) == 2
    has('5.14', '1.71')
    assert 1047 % 4 == 3 and 4 * 261 == 1044 and 1047 % 5 == 2 and 5 * 209 == 1045 and 1048 % 4 == 0
    code, printed = re.search(r'```python\n(.*?)```.*?```text\n(.*?)```', text, re.S).groups()
    with tempfile.NamedTemporaryFile('w', suffix='.py') as f:
        f.write(code), f.flush()
        assert subprocess.run([sys.executable, f.name], capture_output=True, text=True, check=True).stdout == printed
    assert 120 / 1 == 120 and round(120e6 / (30 * 86400)) == 46
    assert near(down(.999), 8.76) and copies(5000, 2000) == 4 and round(5000 / 1400, 2) == 3.57 and 100 * 12 == 1200 and 440 % 6 == 2 and 6 * 73 == 438
    has('8.76', '3.57', '1200', '438')


def pictures():
    s = Pic(680, 330, 'Who does what')
    rows = ('access', 'tables and queries', 'machine size', 'backups, failover', 'patching', 'hardware')
    for i, (name, mine) in enumerate((('your own machine', 5), ('managed', 3), ('serverless', 2))):
        x = 40 + 210 * i
        s.t(x + 90, 26, name, INK, 16)
        for j, r in enumerate(rows):
            you = j < mine
            s.rect(x, 40 + 40 * j, 180, 36, '#fef3c7' if you else SKY, ORANGE if you else BLUE, 1.6), s.t(x + 90, 63 + 40 * j, r, INK, 14)
    s.rect(200, 296, 18, 18, '#fef3c7', ORANGE, 1.6), s.t(226, 310, 'you', INK, 15, 'start'), s.rect(320, 296, 18, 18, SKY, BLUE, 1.6), s.t(346, 310, 'the provider', INK, 15, 'start')
    s.save('cd-who.svg', OUT)

    s = Pic(660, 270, 'A primary and its standby')
    for x, name in ((230, 'zone A'), (450, 'zone B')):
        s.rect(x, 40, 180, 200, '#f8fafc', GREY, 1.6), s.t(x + 90, 30, name, GREY, 15)
    box(s, 30, 110, 110, 56, 'app', '', '#dcfce7', GREEN), box(s, 260, 70, 120, 56, 'primary', '', SKY, BLUE), box(s, 480, 70, 120, 56, 'standby', '', '#fef3c7', ORANGE)
    arrow(s, 140, 130, 257, 100, INK, 2.6), arrow(s, 380, 98, 477, 98, BLUE, 2.6), s.t(430, 88, 'copy', BLUE, 14)
    s.line(140, 150, 200, 205, RED, 2.6, '7 5'), s.line(200, 205, 540, 205, RED, 2.6, '7 5'), arrow(s, 540, 205, 540, 129, RED, 2.6), s.t(320, 226, 'after a failure', RED, 14)
    s.save('cd-standby.svg', OUT)

    s = Pic(680, 200, 'RPO and RTO')
    y = 110
    arrow(s, 30, y, 655, y, INK, 2.4)
    for x, a, c in ((130, 'last backup', GREEN), (360, 'accident', RED), (560, 'working again', BLUE)):
        s.ball(x, y, 9, fill=c), s.t(x, y + 34, a, c, 16)
    s.dim(130, 72, 360, 72, ''), s.t(245, 58, 'lost data: RPO', INK, 16), s.dim(360, 72, 560, 72, ''), s.t(460, 58, 'down: RTO', INK, 16), s.t(640, y + 34, 'time', GREY, 14)
    s.save('cd-rpo.svg', OUT)

    s = Pic(660, 270, 'Four shards')
    box(s, 100, 24, 180, 44, 'school 1047', '', '#dcfce7', GREEN), box(s, 380, 24, 180, 44, 'school 1048', '', '#fef3c7', ORANGE)
    for i in range(4):
        x = 40 + 155 * i
        box(s, x, 180, 115, 56, f'shard {i}', '', SKY, BLUE)
    arrow(s, 230, 68, 555, 177, GREEN, 2.8), arrow(s, 430, 68, 105, 177, ORANGE, 2.8), s.t(520, 128, 'remainder 3', GREEN, 15, 'start'), s.t(140, 128, 'remainder 0', ORANGE, 15, 'end')
    s.save('cd-shards.svg', OUT)

    s = Pic(660, 290, 'The choice when the cable is cut')
    box(s, 60, 30, 130, 56, 'Lagos', '', SKY, BLUE), box(s, 470, 30, 130, 56, 'Abuja', '', SKY, BLUE)
    s.line(190, 58, 305, 58, INK, 4), s.line(355, 58, 470, 58, INK, 4), s.line(318, 40, 342, 76, RED, 4), s.line(342, 40, 318, 76, RED, 4)
    arrow(s, 505, 88, 250, 188, GREEN, 2.8), arrow(s, 545, 88, 505, 188, ORANGE, 2.8), s.t(335, 134, 'refuse', GREEN, 16, 'end'), s.t(540, 140, 'accept', ORANGE, 16, 'start')
    box(s, 90, 192, 230, 60, 'right data, but down', 'consistency', '#dcfce7', GREEN), box(s, 390, 192, 230, 60, 'up, but copies disagree', 'availability', '#fef3c7', ORANGE)
    s.save('cd-cap.svg', OUT)

    s = Pic(600, 320, 'By the hour or by the request')
    P = axes(s, 70, 260, 480, 200, (0, 200), (0, 200), [0, 40, 80, 120, 160, 200], [0, 60, 120, 180], 'requests in a month (millions)', 'cost (dollars)')
    s.line(*P(0, 120), *P(200, 120), BLUE, 3), s.line(*P(0, 0), *P(200, 200), RED, 3), s.ball(*P(120, 120), 7, fill=INK)
    s.t(*P(38, 128), 'instance', BLUE, 16), s.t(*P(158, 178), 'serverless', RED, 16, 'end'), s.t(*P(126, 104), '120 million', INK, 15, 'start')
    s.save('cd-cost.svg', OUT)


if __name__ == '__main__':
    check()
    pictures()
    print('all numbers agree; pictures drawn')
