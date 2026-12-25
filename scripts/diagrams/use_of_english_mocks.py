"""Check the syllogisms, limits, beats and marks in the GST 105 and GST 111 mock exams, then draw their pictures.

    python3 scripts/diagrams/use_of_english_mocks.py

Run from the vault root. Papers: old-unilag-systems-engineering/100l/gst-105-mock-exam-1.md to -3.md, and
unilag-ccmas-systems-engineering/100l/gst-111-mock-exam-1.md to -3.md. Output: gst105-*.svg and gst111-*.svg in
engineers-in-society/images (circles) and english-writing/images (beats). The other pictures come from use_of_english.py.
"""
import math
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import society_kit as K  # noqa: E402
import ssg141_mocks as base  # noqa: E402
from philosophy_logic import C3, R3, inside, three, valid, venn  # noqa: E402
from ssg141_mocks import has  # noqa: E402
from use_of_english import ENG, SOC, beats  # noqa: E402

W, N = 'english-writing/', 'engineers-in-society/'
TOPICS = tuple(W + f'{n:02d}-' for n in (22, 2, 23, 3, 24, 16, 26, 14, 8, 15, 17, 18, 27, 32, 30)) + tuple(N + n for n in ('06-', '07-', '11-')) + ('job-search/09-', 'engineering-design-and-prototyping/36-')

# where the edge of the S circle passes through the part shared by P and M
EDGE = min(((x, y) for x in range(100, 320) for y in range(40, 260) if inside(x, y, 'P') and inside(x, y, 'M')), key=lambda q: abs(math.dist(q, C3['S']) - R3) + .01 * abs(q[1] - 160))


def paper(course, n):
    t = base.paper(n, course, TOPICS, 'old-unilag' if course == 'gst-105' else 'unilag-ccmas')
    whole = ''.join(t.values())
    assert W + '04-' in whole or W + '05-' in whole, 'concord'
    assert W + '06-' in whole or W + '07-' in whole, 'tense'
    return t


def limit(part, most, start, least=1):
    """The model answer that begins with `start` keeps to its word limit."""
    said = re.search(r'\*\*(' + re.escape(start) + r'.*?)\*\*', part.split('<details>')[1])[1]
    n = len([w for w in said.split() if re.search(r'\w', w)])
    assert least <= n <= most, (start, n, most)
    base.FOUND += 1


def circles(name, p1, p2, c, names, ok, verdict, a, b):
    assert valid(p1, p2, c) == ok, name
    venn(name, p1, p2, c, names, ('Valid|' if ok else 'Invalid|') + verdict, a, b)


def gst105():
    p = paper('gst-105', 1)
    has(p['1a'], 'voiced alveolar plosive', 'four'), has(p['4b'], 'valid', 'Induction'), has(p['3b'], 'is', 'has', 'Present perfect', 'Past continuous'), has(p['5a'], 'infringement')
    limit(p['2b'], 25, 'Many small shops'), limit(p['6b'], 10, 'The meeting')
    letter = re.sub(r'\(\d+ marks?\)|[*>]', '', p['5b'].split('Repair of the Street')[1].split('Dear Sir or Madam,')[1].split('Yours')[0]).split()
    assert 50 <= len(letter) <= 80, len(letter)
    circles('gst105-m1-nurses', 'E MP', 'A SM', 'E SP', {'S': 'nurses', 'P': 'shout', 'M': 'patient'}, True, 'All that S and P share is shaded.', 'No patient people shout', 'All nurses are patient')
    beats('gst105-m1-beats', 'Celebration in beats', [('celebration', ['cel', 'e', 'bra', 'tion'], 2)])
    p = paper('gst-105', 2)
    assert 1990 + 70 == 2060 and 40 - 6 - 4 == 30 and round(100 * 20 / 240) == 8
    has(p['1a'], 'invalid'), has(p['1b'], 2060), has(p['5a'], 30, 'Expository'), limit(p['6a'], 20, 'Bicycles')
    circles('gst105-m2-poets', 'A PM', 'A SM', 'A SP', {'S': 'teachers', 'P': 'poets', 'M': 'readers'}, False, 'S has an open part outside P.', 'All poets are readers', 'All teachers are readers')
    beats('gst105-m2-beats', 'Export as a noun and a verb', [('export', ['ex', 'port'], 0), ('export', ['ex', 'port'], 1)])
    p = paper('gst-105', 3)
    assert 2000 + 50 == 2050
    has(p['2a'], 'valid', 'Induction'), has(p['2b'], 2050), has(p['3a'], '20 vowels', '24 consonants', 'five'), limit(p['4a'], 15, 'Solar'), limit(p['4b'], 25, 'To sleep well')
    circles('gst105-m3-mangoes', 'A MP', 'I SM', 'I SP', {'S': 'in this bag', 'P': 'fruits', 'M': 'mangoes'}, True, 'The cross is in S and in P.', 'All mangoes are fruits', 'Some in the bag are mangoes')
    beats('gst105-m3-beats', 'University in beats', [('university', ['u', 'ni', 'ver', 'si', 'ty'], 2)])


def gst111():
    p = paper('gst-111', 1)
    assert 40 * 9 == 360 and 1 + 6 + 1 + 2 == 10
    has(p['1a'], 360), has(p['3a'], 'valid', 'Inductive', 'Deductive'), limit(p['1b'], 20, 'Talking drum'), limit(p['6b'], 7, 'We cannot'), limit(p['5b'], 70, 'I am writing to ask', 40)
    circles('gst111-m1-snakes', 'E MP', 'A SM', 'E SP', {'S': 'snakes', 'P': 'feathers', 'M': 'reptiles'}, True, 'All that S and P share is shaded.', 'No reptiles have feathers', 'All snakes are reptiles')
    p = paper('gst-111', 2)
    has(p['1a'], 'invalid', 'weak'), limit(p['4b'], 30, 'Two sisters who')
    assert not valid('I MP', 'A SM', 'I SP')
    s = K.Svg(660, 290, 'The pilots')
    three(s, 0, 14, shade=[(1, 0, 0), (1, 1, 0)], cross=(EDGE,), names={'S': 'pilots', 'P': 'old', 'M': 'careful'})
    K.box(s, 392, 80, 250, 130, 'The cross sits on the edge of "pilots", so it may be outside.', K.RED, 15, 'Invalid'), s.save('gst111-m2-pilots.svg', SOC)
    beats('gst111-m2-beats', 'Four words in beats', [('light', ['light'], None), ('table', ['ta', 'ble'], 0), ('computer', ['com', 'pu', 'ter'], 1), ('information', ['in', 'for', 'ma', 'tion'], 2)])
    p = paper('gst-111', 3)
    has(p['2a'], 'invalid'), has(p['2b'], 'Fabrication', '50 years'), limit(p['3b'], 30, 'A fast station')
    assert not valid('A MP', 'E SM', 'E SP')
    circles('gst111-m3-goats', 'A MP', 'E SM', 'E SP', {'S': 'goats', 'P': 'lay eggs', 'M': 'birds'}, False, 'S and P still share an open part.', 'All birds lay eggs', 'No goats are birds')
    beats('gst111-m3-beats', 'Scientific in beats', [('scientific', ['sci', 'en', 'ti', 'fic'], 2)])


if __name__ == '__main__':
    K.OUT = ENG
    gst105(), gst111()
    print(f'GST 105 and GST 111 mocks: {base.FOUND} answers found, every mark adds up')
