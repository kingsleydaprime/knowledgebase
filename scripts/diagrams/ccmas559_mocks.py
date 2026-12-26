"""Check the three LAG-SSG 559 mock exams (Cloud Computing, CCMAS), then draw their pictures.

    python3 scripts/diagrams/ccmas559_mocks.py

Run from the vault root. Papers: unilag-ccmas-systems-engineering/500l/lag-ssg-559-mock-exam-1.md to -3.md. The sums come from
cloud_databases.py, cloud_migration.py and edge_cloud.py. Output: devops/images/c559-*.svg.
"""
from calculus_117 import arrow
from cloud_databases import copies, down, pair
from cloud_migration import copy_hours, equal_hours, forecast, right_size
from edge_cloud import average, cloud_answer, rtt
from mock_kit import BLUE, GREEN, GREY, INK, ORANGE, RED, SKY, Paper, Pic, drawn
from robust_norms import box

OUT = 'devops/images'
near = lambda a, b, tol=1e-9: abs(a - b) <= tol  # noqa: E731


def check():
    m1, m2, m3 = P = [Paper(f'unilag-ccmas-systems-engineering/500l/lag-ssg-559-mock-exam-{n}.md') for n in (1, 2, 3)]
    # mock 1
    assert near(2 * 730 * .05, 73) and near(73 + 500 * .02 + 300 * .09, 110)
    m1.has('1b', '1460', '110')
    assert near(24 * .06 / .72, 2) and 64 * 4 == 256 and 90 - 64 == 26
    m1.has('2a', 'n&=2'), m1.has('2c', '256', '26')
    assert near(down(.99), 87.6) and near(pair(.99), .9999) and near(down(pair(.99)), .876) and 350 * 9 == 3150
    m1.has('3a', '87.6', '0.9999', '0.876'), m1.has('3b', '3150')
    assert near(copy_hours(540, 50, .75), 32) and near(32 * 3600, 115200) and 540 * 8000 == 4320000
    m1.has('4b', '115200', '32')
    assert rtt(4600) == 46 and near(average(12, 130, .85), 31.5)
    m1.has('5a', '46', '31.5')
    # mock 2
    assert 120 + 180 + 50 == 350 and 10 * 305 == 3050
    m2.has('1b', '350', '3050')
    assert 500 * 240 == 120000 and near(120 * .09, 10.8) and near(2 * 50 * .24, 24)
    m2.has('2b', '120', '10.80', '24')
    assert 90 * 24 == 2160 and near(1500 * .8, 1200) and copies(7200, 1500, .8) == 6
    m2.has('3c', '2160'), m2.has('4a', '6')
    assert 2315 % 7 == 5 and 7 * 330 == 2310 and 2315 % 8 == 3 and 8 * 289 == 2312
    m2.has('4b', '2310', '2312', '5', '3')
    assert near(32 * .2 / .64, 10) and right_size(32, .2, .64) == 10 and near(equal_hours(.10, .16), 456.25) and near(360 * .16, 57.6) and near(730 * .1, 73)
    m2.has('5a', '10', '16 GB'), m2.has('5b', '456.25', '57.60', '73')
    whole = pair(.998) * .9995
    assert near(pair(.998), .999996) and near(whole, .999496, 1e-8) and near(down(whole), 4.42, .005) and near(down(.998), 17.52) and 3.9 < 17.52 / 4.42 < 4.1
    m2.has('6a', '0.999496', '4.42', '17.52')
    # mock 3
    assert near(36 / .000012, 3e6, 1e-3) and 40000 * 30 == 1200000 and near(1200000 * .000012, 14.4) and near(60 + .04 * 900, 96)
    m3.has('1a', '3000000', '14.40'), m3.has('1b', '96')
    assert sum(.5 * 2 ** k for k in range(4)) == 7.5 and (300 - 120) * 10 == 1800 and 1800 / (120 - 20) == 18
    m3.has('2a', '7.5'), m3.has('2b', '1800', '18')
    assert near(20000 * .05 * .08, 80) and near(20000 * .08, 1600) and near(600 * 7 / 60, 70)
    m3.has('3a', '80', '1600'), m3.has('4a', '70', '45')
    assert 7200 / 60 + 60 + 250 == 430 and 90 + 110 + 30 + 80 == 310 and near(forecast(135, 9), 450) and near(450 / 9000, .05)
    m3.has('5a', '430', '310', '120'), m3.has('5b', '450', '0.05')
    t = cloud_answer(5, 25, 70, 20)
    assert t == 290 and near(.5 * t / 1000, .145) and near(.5 * .16, .08) and .08 < .1 < .145
    m3.has('6a', '290', '0.145', '0.08')
    return P


def pictures():
    s = Pic(680, 330, 'Virtual machines and containers')
    s.t(170, 24, 'virtual machines', INK, 16), s.t(510, 24, 'containers', INK, 16)
    for i in range(3):
        box(s, 30 + 96 * i, 40, 88, 46, 'app', '', '#dcfce7', GREEN), box(s, 30 + 96 * i, 92, 88, 60, 'guest', 'system', '#fef3c7', ORANGE), box(s, 370 + 96 * i, 92, 88, 46, 'app', '', '#dcfce7', GREEN)
    for x, y, h, a, f, c in ((30, 158, 46, 'hypervisor', SKY, BLUE), (30, 210, 60, 'physical server', '#e2e8f0', GREY), (370, 144, 34, 'container engine', SKY, BLUE), (370, 184, 40, 'one operating system', '#fef3c7', ORANGE), (370, 230, 40, 'physical server', '#e2e8f0', GREY)):
        box(s, x, y, 280, h, a, '', f, c)
    s.t(170, 304, 'three systems must boot', GREY, 14), s.t(510, 304, 'they share one system', GREY, 14)
    s.save('c559-m1-stack.svg', OUT)

    s = Pic(700, 300, 'A miss and a hit')
    for y, name in ((30, 'first time: a miss'), (180, 'second time: a hit')):
        s.t(20, y - 8, name, RED if y == 30 else GREEN, 16, 'start')
        box(s, 20, y + 10, 120, 70, 'student', '', '#dcfce7', GREEN), box(s, 290, y + 10, 130, 70, 'near store', 'keeps a copy' if y == 30 else 'has it', '#fef3c7', ORANGE), box(s, 560, y + 10, 120, 70, 'origin', '' if y == 30 else 'sleeps', SKY, BLUE)
        arrow(s, 140, y + 30, 287, y + 30, INK, 2.6), arrow(s, 290, y + 62, 143, y + 62, INK, 2.6), s.t(214, y + 22, '1', INK, 15), s.t(214, y + 80, '4' if y == 30 else '2', INK, 15)
        if y == 30:
            arrow(s, 420, y + 30, 557, y + 30, INK, 2.6), arrow(s, 560, y + 62, 423, y + 62, INK, 2.6), s.t(490, y + 22, '2', INK, 15), s.t(490, y + 80, '3', INK, 15)
    s.save('c559-m1-cdn.svg', OUT)

    s = Pic(680, 300, 'Upload with a presigned address')
    box(s, 30, 120, 130, 64, 'browser', '', '#dcfce7', GREEN), box(s, 480, 20, 160, 64, 'server', 'signs, checks', '#fef3c7', ORANGE), box(s, 480, 220, 160, 64, 'storage', '', SKY, BLUE)
    arrow(s, 110, 118, 477, 34, INK, 2.4), arrow(s, 480, 56, 150, 130, INK, 2.4, ), s.t(270, 62, '1. may I? a signed address', INK, 15, 'end')
    arrow(s, 160, 172, 477, 252, BLUE, 5), s.t(290, 232, '2. the video', BLUE, 16, 'end')
    arrow(s, 160, 150, 500, 87, GREEN, 2.4), s.t(380, 132, '3. done', GREEN, 15, 'start'), arrow(s, 590, 84, 590, 217, GREEN, 2.4), s.t(602, 156, 'there?', GREEN, 15, 'start')
    s.save('c559-m2-presign.svg', OUT)

    s = Pic(700, 290, 'One cloud works and one waits')
    box(s, 20, 110, 100, 56, 'people', '', '#dcfce7', GREEN), box(s, 190, 110, 110, 56, 'switch', '', '#fee2e2', RED), arrow(s, 120, 138, 187, 138, INK, 2.6)
    for y, n, c in ((40, 'cloud 1: serves', BLUE), (180, 'cloud 2: waits', GREY)):
        s.rect(400, y - 6, 280, 86, '#f8fafc', c, 2), s.t(540, y - 14, n, c, 15), box(s, 414, y + 10, 100, 52, 'app', '', SKY, BLUE), box(s, 560, y + 10, 108, 52, 'database', '', '#fef3c7', ORANGE)
    arrow(s, 300, 126, 397, 84, INK, 2.8), s.line(300, 152, 388, 208, GREY, 2.6, '7 5'), arrow(s, 380, 203, 397, 214, GREY, 2.6), arrow(s, 640, 102, 640, 187, ORANGE, 3), s.t(628, 146, 'copied all the time', ORANGE, 14, 'end'), s.t(330, 206, 'after a failure', GREY, 13, 'end')
    s.save('c559-m2-passive.svg', OUT)

    s = Pic(680, 270, 'The circuit breaker')
    box(s, 30, 40, 150, 64, 'closed', 'calls pass', '#dcfce7', GREEN), box(s, 500, 40, 150, 64, 'open', 'fails at once', '#fee2e2', RED), box(s, 265, 180, 150, 64, 'half-open', 'one test call', '#fef3c7', ORANGE)
    arrow(s, 180, 72, 497, 72, RED, 2.8), s.t(340, 62, 'many failures', RED, 15)
    arrow(s, 540, 104, 418, 196, INK, 2.6), s.t(462, 144, 'after a wait', INK, 15, 'end'), arrow(s, 415, 226, 600, 107, RED, 2.6), s.t(550, 172, 'test fails', RED, 15, 'start')
    arrow(s, 265, 212, 105, 107, GREEN, 2.8), s.t(170, 178, 'test works', GREEN, 15, 'end')
    s.save('c559-m3-breaker.svg', OUT)

    s = Pic(720, 280, 'A farm that decides by itself')
    s.rect(14, 24, 420, 240, '#f0fdf4', GREEN, 1.6), s.t(28, 46, 'the farm', GREEN, 15, 'start')
    for i in range(3):
        s.ball(60, 90 + 60 * i, 13, fill='#fde68a'), arrow(s, 76, 90 + 60 * i, 197, 125 + 14 * i, INK, 2)
    s.t(60, 246, 'soil sensors', INK, 14), box(s, 200, 104, 120, 64, 'gateway', 'decides', '#fef3c7', ORANGE), box(s, 210, 210, 100, 42, 'pump', '', SKY, BLUE), arrow(s, 260, 168, 260, 207, RED, 3), s.t(272, 194, 'stop', RED, 15, 'start')
    box(s, 570, 104, 130, 64, 'cloud', 'history, learning', SKY, BLUE)
    s.line(320, 122, 556, 122, GREY, 2.6, '8 6'), arrow(s, 552, 122, 567, 122, GREY, 2.6), s.t(500, 112, 'summary', GREY, 14), s.line(570, 152, 334, 152, GREY, 2.6, '8 6'), arrow(s, 338, 152, 323, 152, GREY, 2.6), s.t(500, 172, 'new rules', GREY, 14)
    s.save('c559-m3-farm.svg', OUT)


if __name__ == '__main__':
    P = check()
    pictures()
    drawn(P)
