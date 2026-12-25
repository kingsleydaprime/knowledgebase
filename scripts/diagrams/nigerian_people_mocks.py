"""Check the sums, dates and marks in the GST 103 and GST 112 mock exams, then draw their pictures.

    python3 scripts/diagrams/nigerian_people_mocks.py

Run from the vault root. Papers: old-unilag-systems-engineering/100l/gst-103-mock-exam-1.md to -3.md, and
unilag-ccmas-systems-engineering/100l/gst-112-mock-exam-1.md to -3.md. Output: g112-*.svg and g103-*.svg in nigerian-studies/images.
The other picture comes from nigerian_people.py.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ssg141_mocks as base  # noqa: E402
from nigerian_people import BLUE, GREEN, INK, ORANGE, RED, Svg, arrow, bars, box, save, words  # noqa: E402

TOPICS = tuple(f'nigerian-studies/{n:02d}-' for n in range(1, 10))
has = base.has


def gst112():
    p = base.paper(1, 'gst-112', TOPICS, 'unilag-ccmas')
    has(p['2b'], 30 + 6 + 4 - 46, f'{100 * 30 // 40}\\%'), has(p['1a'], 'Nok, Igbo-Ukwu, Benin'), has(p['2a'], 'Clifford, 1922', 'Richards, 1946', 'Lyttelton, 1954')
    p = base.paper(2, 'gst-112', TOPICS, 'unilag-ccmas')
    has(p['1a'], f'₦{round(30000 * 1.18)}'), has(p['4a'], f'₦{35000 - 14000}', f'{100 * 21 // 35}\\%'), has(p['5a'], f'{.52 * 50:g} million'), has(p['6b'], 48 // 6)
    has(p['3a'], '12, 19, 21, 30, 36'), has(p['2a'], 'Lagos 1861, the protectorates 1900, Sokoto 1903')
    assert 8 - 5 == 3
    p = base.paper(3, 'gst-112', TOPICS, 'unilag-ccmas')
    has(p['1b'], f'{100 * 28 // 70}\\%'), has(p['2b'], f'+{64 - 52} billion'), has(p['3a'], f'{.13 * 900:g} billion'), has(p['3b'], 10 // 5, 1 / 5), has(p['4b'], f'{100 * 42 // 120}\\%', '29 May 1999'), has(p['5a'], 'Flora Shaw', 1897)


def gst103():
    p = base.paper(1, 'gst-103', TOPICS, 'old-unilag')
    has(p['2b'], f'₦{80000 - 48000}', f'{100 * 32 // 80}\\%'), has(p['5a'], f'{round(100 * 2.4 / 3.7)}\\%'), has(p['3a'], 'Richards Constitution', '1 October 1963'), has(p['4b'], 'March 1984', 1993)
    p = base.paper(2, 'gst-103', TOPICS, 'old-unilag')
    has(p['1a'], 1963 - 1914, '1 January 1914'), has(p['2a'], round(.35 * 40000)), has(p['3b'], f'{100 * 54 // 72}\\%'), has(p['5a'], f'{100 * 300 // 400}\\%'), has(p['5b'], 1957, 1959)
    p = base.paper(3, 'gst-103', TOPICS, 'old-unilag')
    a = round(60000 * 1.2)
    b = round(a * 1.1)
    assert b - a == 7200 and 20000 - 5000 == 15000
    has(p['2a'], f'₦{a}', f'₦{b}'), has(p['3a'], f'₦{9000 - 5000}', f'₦{20000 - 9000}', f'{100 * 5 // 20}\\%'), has(p['5a'], 119, 1897, 2025)


def draw():
    s = Svg(640, 270, 'Three colonial railway lines')
    s.path('M 0 214 Q 160 200 320 214 T 640 208 L 640 270 L 0 270 Z', '#7dd3fc', 1, '#bae6fd'), words(s, 320, 254, 'the sea', 120, 14, '#0369a1', '700')
    for x, t, c in ((110, 'cocoa farms', GREEN), (320, 'tin mine', INK), (530, 'groundnut farms', ORANGE)):
        box(s, x - 75, 14, 150, 42, t, c, 15), s.line(x, 58, x, 176, INK, 5)
        for i in range(8):
            s.line(x - 10, 66 + 14 * i, x + 10, 66 + 14 * i, INK, 2)
        arrow(s, x + 26, 80, x + 26, 160, RED, 3), box(s, x - 45, 178, 90, 34, 'port', BLUE, 15)
    save(s, 'g112-2-rail')
    bars('g112-1-zamu', 'What Zamu sold abroad', [('copper', 30, ORANGE, '₦30 billion'), ('tea', 6, GREEN, '₦6 billion'), ('cloth', 4, BLUE, '₦4 billion')], left=80, W=560)
    bars('g103-2-districts', 'Poor people in three districts', [('Ayo', 35, GREEN, '35%'), ('Bako', 60, ORANGE, '60%'), ('Chidi', 80, RED, '80%')], top=100, left=70, W=560)
    bars('g103-3-cocoa', 'From cocoa to chocolate', [('cocoa', 5000, GREEN, '₦5,000'), ('butter', 9000, ORANGE, '₦9,000'), ('chocolate', 20000, RED, '₦20,000')], left=100, W=600)


if __name__ == '__main__':
    gst112(), gst103(), draw()
    print(f'{base.FOUND} answers found in the papers')
