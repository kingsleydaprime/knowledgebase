"""Check every worked number in devops/08-cloud/06-edge-computing-and-multi-cloud.md, then draw its pictures.

    python3 scripts/diagrams/edge_cloud.py

Run from the vault root. Output: devops/images/ec-*.svg. The functions are used again by ccmas559_mocks.py.
"""
from calculus_117 import arrow
from cloud_databases import down, pair
from mock_kit import BLUE, GREEN, GREY, INK, ORANGE, RED, SKY, Pic, axes
from robust_norms import box

OUT = 'devops/images'
LESSON = 'devops/08-cloud/06-edge-computing-and-multi-cloud.md'
near = lambda a, b, tol=1e-9: abs(a - b) <= tol  # noqa: E731


def rtt(km, v=200):
    return 2 * km / v


def average(near_ms, far_ms, hit):
    return near_ms + (1 - hit) * far_ms


def cloud_answer(mb, mbps, trip, think):
    return 1000 * mb / mbps + trip + think


def check():
    text = open(LESSON, encoding='utf-8').read()

    def has(*xs):
        for x in xs:
            assert x in text, x
    assert rtt(5000) == 50 and near(rtt(20), .2) and 4 * 100 == 400 and rtt(3200) == 32
    assert near(average(10, 110, .9), 21) and near(average(10, 110, .4), 76) and near(average(8, 100, .8), 28) and near(1000 * .1, 100) and near(400 * .15, 60)
    assert 20 * 4 == 80 and near(20 * .02, .4) and near(80 / .4, 200)
    assert cloud_answer(2, 20, 90, 15) == 205 and 120 / 15 == 8 and cloud_answer(1, 10, 30, 10) == 140
    both = pair(.999) * .9999
    assert near(both, .999899, 1e-9) and near(down(both), .88, .005) and round(down(both) * 60) == 53 and near(down(.999), 8.76) and near(300 * .09, 27)
    has('50 \\text{ ms}', '21 \\text{ ms}', '76 \\text{ ms}', '205', '0.999899', '0.88', '8.76', '53 minutes', '28 \\text{ ms}', '140 \\text{ ms}', '60 \\text{ GB}')


def pictures():
    s = Pic(700, 230, 'Near and far')
    box(s, 30, 80, 110, 60, 'phone', 'Lagos', '#dcfce7', GREEN), box(s, 230, 20, 140, 60, 'near store', 'Lagos', '#fef3c7', ORANGE), box(s, 550, 140, 130, 60, 'origin', 'London', SKY, BLUE)
    s.line(140, 98, 227, 58, ORANGE, 3), s.t(200, 96, '20 km', ORANGE, 15, 'start'), s.line(140, 122, 547, 172, BLUE, 3, '9 6'), s.t(330, 170, '5,000 km', BLUE, 16), s.t(330, 192, 'at least 50 ms there and back', GREY, 14)
    s.save('ec-distance.svg', OUT)

    s = Pic(580, 310, 'Average wait against hit ratio')
    P = axes(s, 70, 250, 460, 190, (0, 1), (0, 130), [0, .2, .4, .6, .8, 1], [0, 30, 60, 90, 120], 'hit ratio h', 'average wait (ms)', fx=lambda v: f'{v:g}')
    s.line(*P(0, 120), *P(1, 10), BLUE, 3)
    for h, v, a, dx in ((.9, 21, '21 ms', -8), (.4, 76, '76 ms', 10)):
        s.ball(*P(h, v), 7, fill=RED)
        x, y = P(h, v)
        s.t(x + dx, y - 12 if dx > 0 else y + 18, a, RED, 15, 'start' if dx > 0 else 'end')
    s.save('ec-hit.svg', OUT)

    s = Pic(720, 270, 'From the device to the region')
    for i, (n, ms, w, f, c) in enumerate((('device', '0 ms', 44, '#dcfce7', GREEN), ('gateway', '1 ms', 84, '#fef3c7', ORANGE), ('edge site', '5 to 20 ms', 124, '#fee2e2', RED), ('region', '50 to 150 ms', 170, SKY, BLUE))):
        x = 24 + 176 * i
        s.rect(x, 205 - w, 140, w, f, c, 2), s.t(x + 70, 205 - w / 2 + 5, n, INK, 16), s.t(x + 70, 228, ms, c, 15)
        if i < 3:
            arrow(s, x + 142, 195, x + 174, 195, GREY, 2.2)
    s.t(360, 256, 'taller means more computing power', GREY, 14)
    s.save('ec-ladder.svg', OUT)

    s = Pic(680, 190, 'Which one answers first')
    k = 2.4
    for y, name, parts in ((30, 'cloud', ((100, 'sending', BLUE), (90, 'round trip', ORANGE), (15, 'think', GREEN))), (110, 'edge', ((120, 'thinking', GREEN),))):
        x = 80
        s.t(70, y + 26, name, INK, 16, 'end')
        for v, lab, c in parts:
            s.rect(x, y, v * k, 40, c, '#ffffff', 1.6), s.t(x + v * k / 2, y + 26, v, '#ffffff', 15), s.t(x + v * k / 2, y + 58, lab, GREY, 13)
            x += v * k
        s.t(x + 12, y + 26, f'{sum(p[0] for p in parts)} ms', RED, 16, 'start')
    s.save('ec-race.svg', OUT)

    s = Pic(620, 230, 'Two clouds behind one switch')
    box(s, 20, 85, 100, 56, 'people', '', '#dcfce7', GREEN), box(s, 210, 85, 120, 56, 'switch', '99.99%', '#fee2e2', RED), box(s, 440, 20, 150, 60, 'cloud 1', '99.9%', SKY, BLUE), box(s, 440, 146, 150, 60, 'cloud 2', '99.9%', SKY, BLUE)
    arrow(s, 120, 113, 207, 113, INK, 2.6), arrow(s, 330, 102, 437, 54, INK, 2.6), arrow(s, 330, 124, 437, 172, INK, 2.6), s.t(270, 172, 'everybody passes here', RED, 14)
    s.save('ec-two.svg', OUT)


if __name__ == '__main__':
    check()
    pictures()
    print('all numbers agree; pictures drawn')
