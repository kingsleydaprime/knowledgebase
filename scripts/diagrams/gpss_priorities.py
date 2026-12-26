"""Check every number in systems-simulation/50-gpss-3.md, simulate its clinic, then draw its pictures.

    python3 scripts/diagrams/gpss_priorities.py

Run from the vault root. GPSS/H isn't on the laptop: the clinic is simulated here in Python. Output: systems-simulation/images/ss-gpss3-*.svg.
"""
import random

from calculus_117 import arrow
from mock_kit import BLUE, GREEN, GREY, INK, ORANGE, RED, SKY, Pic
from robust_norms import box

OUT = 'systems-simulation/images'
LESSON = 'systems-simulation/50-gpss-3.md'


def clinic(end, seed):
    """Minute-by-event run: emergencies take the doctor at once, and a check-up goes on with what was left. Returns the busy share."""
    r = random.Random(seed)
    jobs = []
    for gap, half, work, wide, p in ((30, 10, 15, 5, 1), (240, 60, 20, 10, 3)):
        t = r.uniform(gap - half, gap + half)
        while t < end:
            jobs.append((t, -p, r.uniform(work - wide, work + wide)))
            t += r.uniform(gap - half, gap + half)
    jobs.sort()
    t, busy, wait, i = 0, 0, [], 0
    while t < end:
        while i < len(jobs) and jobs[i][0] <= t:
            wait.append([jobs[i][1], jobs[i][0], jobs[i][2]])
            i += 1
        nxt = min(jobs[i][0] if i < len(jobs) else end, end)
        if not wait:
            t = nxt
            continue
        wait.sort()
        step = min(wait[0][2], nxt - t)
        t, busy = t + step, busy + step
        wait[0][2] -= step
        if wait[0][2] <= 1e-9:
            wait.pop(0)
    return busy / end


def check():
    text = open(LESSON, encoding='utf-8').read()
    assert 15 - 6 == 9 and 6 + 20 + 9 == 35 and 12 + 20 + 3 == 35 and 10 * 8 * 60 == 4800 and 15 * 8 * 60 == 7200 and 40 + 10 == 50
    load = 15 / 30 + 20 / 240
    assert round(load, 3) == .583 and abs(25 / 50 + 8 / 40 - .7) < 1e-9
    runs = [clinic(4800, k) for k in range(60)]
    assert abs(sum(runs) / 60 - load) < .01, sum(runs) / 60
    assert text.count('TERMINATE  1') == 2 and '10:35' in text and '0.583' in text and text.count('GENERATE   30,10,,,1') == 2


def pictures():
    s = Pic(620, 230, 'Arrival order and service order')
    people = {'Ade': (SKY, BLUE), 'Bisi': ('#dcfce7', GREEN), 'nurse': ('#fee2e2', RED)}
    s.t(20, 66, 'arrive', INK, 16, 'start'), s.t(20, 176, 'served', INK, 16, 'start')
    at = {}
    for y, order in ((40, ('Ade', 'Bisi', 'nurse')), (150, ('nurse', 'Ade', 'Bisi'))):
        for i, n in enumerate(order):
            x = 130 + 165 * i
            box(s, x, y, 120, 46, n, '', *people[n])
            if y == 40:
                at[n] = x + 60
            else:
                arrow(s, at[n], 88, x + 60, 147, people[n][1], 2.6)
    s.save('ss-gpss3-order.svg', OUT)

    s, X = Pic(680, 190, 'An interrupted check-up'), lambda m: 50 + 16 * m
    for a, b, lab, f, c in ((0, 6, 'check-up', SKY, BLUE), (6, 26, 'emergency', '#fee2e2', RED), (26, 35, 'the rest', SKY, BLUE)):
        s.rect(X(a), 50, X(b) - X(a), 54, f, c, 2), s.t(X((a + b) / 2), 82, lab, INK, 15), s.t(X((a + b) / 2), 36, f'{b - a} min', c, 14)
    for m, lab in ((0, '10:00'), (6, '10:06'), (26, '10:26'), (35, '10:35')):
        s.line(X(m), 104, X(m), 120, GREY, 1.6), s.t(X(m), 140, lab, INK, 14)
    s.save('ss-gpss3-interrupt.svg', OUT)

    s = Pic(720, 400, 'The clinic in blocks')
    for x, name, blocks, f, c in ((30, 'check-ups', ('GENERATE 30,10,,,1', 'QUEUE ROOM', 'SEIZE DOC', 'DEPART ROOM', 'ADVANCE 15,5', 'RELEASE DOC', 'TERMINATE'), SKY, BLUE), (270, 'emergencies', ('GENERATE 240,60,,,3', 'PREEMPT DOC,PR', 'ADVANCE 20,10', 'RETURN DOC', 'TERMINATE'), '#fee2e2', RED), (510, 'timer', ('GENERATE 4800', 'TERMINATE 1'), '#fef3c7', ORANGE)):
        s.t(x + 90, 24, name, c, 16)
        for i, b in enumerate(blocks):
            y = 40 + 51 * i
            s.rect(x, y, 180, 34, f, c, 1.8), s.t(x + 90, y + 22, b, INK, 14)
            if i:
                arrow(s, x + 90, y - 17, x + 90, y - 1, INK, 2)
    s.save('ss-gpss3-clinic.svg', OUT)

    s, k = Pic(640, 130, 'The load on the doctor'), 5.6
    for a, b, lab, f, c in ((0, 50, 'check-ups 50%', SKY, BLUE), (50, 58.3, '8%', '#fee2e2', RED), (58.3, 100, 'free', '#f8fafc', GREY)):
        s.rect(40 + a * k, 40, (b - a) * k, 50, f, c, 2), s.t(40 + (a + b) / 2 * k, 70, lab, INK, 15)
    s.t(40 + 54 * k, 112, 'emergencies', RED, 14)
    s.save('ss-gpss3-load.svg', OUT)


if __name__ == '__main__':
    check()
    pictures()
    print('all numbers agree; pictures drawn')
