"""Draw the pictures for the GEG 411 mock exams, and check every number, word limit and mark in them.

    python3 scripts/diagrams/geg411_mocks.py      # run from the vault root

The papers are old-unilag-systems-engineering/400l/geg-411-mock-exam-1.md to -6.md. The checks read the papers,
so a changed figure or a model answer that grows past its word limit fails here.
Output: research/images/geg411-m*.svg. (The lesson pictures the papers reuse come from techcomm_geg411.py.)
"""
import datetime
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from svgkit import INK, Svg  # noqa: E402
from techcomm_geg411 import BLUE, GREEN, GREY, LIGHT, ORANGE, PURPLE, RED, RES, arrow, arrowhead, box  # noqa: E402

FOLDER = 'old-unilag-systems-engineering/400l'
Svg.subscripts = False

# ================================================================ the data in the papers

WEIGHTS = {'first': (0.40, 0.30, 0.20, 0.10), 'new': (0.40, 0.10, 0.40, 0.10)}
OPTIONS = {'Generator': (4, 1, 4, 1), 'Solar': (4, 5, 2, 5), 'Inverter': (2, 4, 4, 4)}
TOTALS = {'first': {'Generator': 2.8, 'Solar': 4.0, 'Inverter': 3.2},
          'new': {'Generator': 3.4, 'Solar': 3.4, 'Inverter': 3.2}}
REPAIRS = {'Agege': (9, 6), 'Ketu': (12, 9), 'Yaba': (15, 9)}
TALK = [('Opening', 1), ('Point 1', 2), ('Point 2', 2), ('Point 3', 2), ('Close', 1), ('Questions', 2)]

# every topic on the GEG 411 course page, and words that must appear in a paper that tests it
TOPICS = {
    'What technical communication is': 'technical communication', 'Audience analysis': 'executive',
    'The communication process': 'noise', 'The writing process': 'proofread', 'Article review': 'review',
    'Library search': 'following? .*citations|follow citations|search plan', 'Web search engines': 'google scholar',
    'Wikis': r'\bwiki', 'Ethical issues': 'falsification', 'Publication types': 'theory paper', 'Essays': r'\bessay',
    'Books': 'textbook', 'Referencing styles': 'IEEE', 'Plagiarism and EndNote': 'endnote',
    'Authoring tools': 'openoffice', 'Reports': 'appendix|figures in a report', 'Technical report writing': 'technical report',
    'Final-year project reports': 'final-year project', 'Technical proposals': 'proposal',
    'Emails, memos, agendas and minutes': 'memo', 'Presentations': 'audience', 'Crisis communication': 'crisis',
    'Acrobat': 'acrobat', 'Illustrator': 'illustrator', 'Macromedia': 'macromedia', 'Feasibility': 'feasibility study',
}


def paper(n):
    with open(f'{FOLDER}/geg-411-mock-exam-{n}.md') as f:
        return f.read()


def part(text, heading):
    """The text of one ### part."""
    m = re.search(r'^### \(\w+\) ' + re.escape(heading) + r'\n(.*?)(?=^##)', text, re.M | re.S)
    assert m, heading
    return m.group(1)


def quoted_words(text, heading):
    """How many words the block-quoted model answer has, from its greeting to its sign-off."""
    lines = [l[1:].strip() for l in part(text, heading).split('\n') if l.startswith('>')]
    return len(re.sub(r'[*#]', '', ' '.join(lines)).split())


def has(text, *bits):
    for b in bits:
        assert b in text, b


def check_shape(text, marks):
    """Marks per question, 30 one-mark objective questions with one right option each, and even answer letters."""
    questions = re.split(r'^## Question \d\n', text, flags=re.M)[1:]
    got = [sum(int(m) for m in re.findall(r'marks="(\d+)"', q)) for q in questions]
    assert got == marks, got
    assert sum(sorted(got, reverse=True)[:4]) == 90
    letters = [0, 0, 0, 0]
    items = re.findall(r'q: mcq .*?\n(.*?)<details>', questions[5], re.S)
    assert len(items) == 30
    for item in items:
        opts = re.findall(r'^- \[([ x])\]', item, re.M)
        assert len(opts) == 4 and opts.count('x') == 1, item
        letters[opts.index('x')] += 1
    assert min(letters) >= 7, letters


def check_dates(text, year=2026):
    """Weekday names agree with a 2026 calendar."""
    for day, d, month in re.findall(r'(Monday|Tuesday|Wednesday|Thursday|Friday|Saturday|Sunday) (\d+) '
                                    r'(September|October|November)', text):
        real = datetime.datetime.strptime(f'{d} {month} {year}', '%d %B %Y').strftime('%A')
        assert real == day, (day, d, month)


def check_topics(text):
    body = text.split('## About this mock exam')[0]
    for topic, pattern in TOPICS.items():
        assert re.search(pattern, body, re.I), topic


def checks_mock1():
    t = paper(1)
    check_shape(t, [20, 12, 20, 20, 20, 30])
    chapters = part(t, 'The chapters of a project report')
    assert sum(int(m) for m in re.findall(r'\((\d) marks', chapters.split('Solution')[1])) == 20


def check_real(n, per_question, best):
    """A real four-question paper, any three answered: marks per question, the marks in each part, and the dates."""
    t = paper(n)
    questions = re.split(r'^## Question \d\n', t, flags=re.M)[1:]
    assert len(questions) == 4 and 'choose: 3' in t and f'out of {best} marks' in t and 3 * per_question == best
    for q in questions:
        q = q.split('## About this mock exam')[0]
        total = 0
        for p in re.split(r'^### ', q, flags=re.M)[1:]:
            m = int(re.search(r'marks="(\d+)"', p).group(1))
            asked, solved = p.split('<details>')
            assert f'({m} marks)' in asked, p[:50]
            steps = [int(k) for k in re.findall(r'\((\d+) marks?\)$', solved, re.M)]      # a scheme written as a list
            assert not steps or sum(steps) == m, (n, p[:50], steps)
            total += m
        assert total == per_question, (n, q[:50], total)
    check_dates(t)
    return t


def checks_mocks_2_to_4():
    check_real(2, 30, 90)
    check_real(3, 30, 90)
    t = check_real(4, 20, 60)
    words = part(t, 'Words that are fair to everyone')
    passage, table = words.split('<details>')
    fair = re.findall(r'\*([a-z ]+)\*', passage)
    assert len(fair) == 9
    for w in fair:
        assert f'| {w} |' in table, w


def checks_mock5():
    t = paper(5)
    check_shape(t, [20] * 5 + [30])
    check_dates(t)
    check_topics(t)
    for name, weights in WEIGHTS.items():
        assert abs(sum(weights) - 1) < 1e-9
        for option, scores in OPTIONS.items():
            assert abs(sum(w * s for w, s in zip(weights, scores)) - TOTALS[name][option]) < 1e-9, option
    q = part(t, 'The decision matrix')
    for sums in re.findall(r'= ([\d. +]+) = \\mathbf\{([\d.]+)\}|\$([\d. +]+) = \\mathbf\{([\d.]+)\}', q):
        s, total = [x for x in sums if x]
        assert abs(sum(map(float, s.split('+'))) - float(total)) < 1e-9, s
    assert len(re.findall(r'\\mathbf', q)) == 6
    assert quoted_words(t, 'The executive summary') <= 120, quoted_words(t, 'The executive summary')
    release = part(t, 'A press release')
    assert quoted_words(t, 'A press release') <= 200, quoted_words(t, 'A press release')
    order = ['FOR IMMEDIATE RELEASE', 'LAGOS, 7 September', 'record is safe', 'What students should do', 'We are sorry',
             'Next update', 'About Lagoon', 'Media contact', '###']
    spots = [release.index(k) for k in order]
    assert spots == sorted(spots)
    # posted at 11 a.m., three hours after the 8 a.m. failure
    assert 11 - 8 == 3
    # payback
    assert 1_500_000 - 300_000 == 1_200_000 and 3_600_000 / 1_200_000 == 3
    has(t, '₦1{,}200{,}000', r'\mathbf{3\ \text{years}}')
    assert 11 - 7 == 4                                     # street light: four more hours a night


def checks_mock6():
    t = paper(6)
    check_shape(t, [20] * 5 + [30])
    check_dates(t)
    check_topics(t)
    before, after = zip(*REPAIRS.values())
    assert sum(before) / 3 == 12 and sum(after) / 3 == 8 and abs((12 - 8) / 12 - 1 / 3) < 1e-12
    for station, (b, a) in REPAIRS.items():
        has(t, f'| {station} | {b} | {a} |')
    assert sum(m for _, m in TALK) == 10
    assert 400 * 300 * 3 == 360_000 and 2000 * 1500 * 3 == 9_000_000 and 9_000_000 / 360_000 == 25
    has(t, '360{,}000', '9{,}000{,}000', '25 times')
    agenda = [int(m) for m in re.findall(r'^\| \d\. .*\| (\d+) \|$', part(t, 'Agenda and minutes'), re.M)]
    assert len(agenda) == 5 and sum(agenda) == 45, agenda
    # 5 October to 18 October, both days counted, is 14 days
    assert (datetime.date(2026, 10, 18) - datetime.date(2026, 10, 5)).days + 1 == 14
    for heading, limit in (('A request by email', 120), ('A memo', 80), ('The rumour', 80)):
        assert quoted_words(t, heading) <= limit, (heading, quoted_words(t, heading))


# ================================================================ pictures

def draw_m1_chapters():
    s = Svg(720, 400, 'The five chapters of a project report in order, each with its main sub-headings, between the '
                      'abstract and the references and appendices')
    rows = [('Abstract', 'problem, method, results, recommendation, in one page', GREY),
            ('1. Introduction', 'background · problem · aim and objectives · scope · significance', BLUE),
            ('2. Literature review', 'key ideas · what others did · the gap', PURPLE),
            ('3. Methodology', 'the design · data collection · analysis · validation', GREEN),
            ('4. Results and discussion', 'tables and figures · what they mean', ORANGE),
            ('5. Summary and conclusion', 'conclusion for each objective · recommendations', RED),
            ('References, appendices', 'every source cited · code, raw data, calculations', GREY)]
    for i, (name, sub, c) in enumerate(rows):
        y = 18 + i * 53
        s.rect(20, y, 680, 40, c, opacity=0.13, stroke=c, width=1.5)
        s.text(34, y + 25, name, size=13, weight='bold', anchor='start')
        s.text(236, y + 25, sub, size=12.5, anchor='start')
        if i < len(rows) - 1:
            arrow(s, 120, y + 40, 120, y + 52, GREY, 1.4)
    s.save('geg411-m1-chapters.svg', RES)


def draw_m5_matrix():
    s = Svg(720, 360, 'Weighted totals for the generator, solar and inverter under two sets of weights: 2.8, 4.0 and '
                      '3.2 at first, then 3.4, 3.4 and 3.2')
    base, scale = 290, 48
    for v in range(0, 6):
        s.line(70, base - v * scale, 700, base - v * scale, color=LIGHT if v else INK, width=1)
        s.text(58, base - v * scale + 4, v, size=12, anchor='end')
    s.add(f'<text x="24" y="170" font-size="12" fill="{INK}" text-anchor="middle" '
          f'font-family="system-ui, sans-serif" transform="rotate(-90 24 170)">weighted total (out of 5)</text>')
    cols = {'Generator': ORANGE, 'Solar': GREEN, 'Inverter': BLUE}
    for g, (key, label) in enumerate((('first', 'First weights'), ('new', 'Purchase cost weighs more'))):
        for i, (name, v) in enumerate(TOTALS[key].items()):
            x = 100 + g * 310 + i * 90
            s.rect(x, base - v * scale, 70, v * scale, cols[name], opacity=0.75)
            s.text(x + 35, base - v * scale - 8, f'{v:.1f}', size=14, weight='bold')
            s.text(x + 35, base + 18, name, size=12)
        s.text(225 + g * 310, base + 44, label, size=13, weight='bold')
    s.text(225, 28, 'solar wins clearly', size=12.5, color=GREEN, weight='bold')
    s.text(535, 28, 'solar and the generator tie', size=12.5, color=RED, weight='bold')
    s.save('geg411-m5-matrix.svg', RES)


def draw_m5_process():
    s = Svg(720, 340, 'The communication process for the lab email: technologist, encoding with short forms, message, '
                      'email and first-year students, with jargon as noise and no feedback')
    s.rect(12, 34, 696, 262, '#ffffff', stroke=GREY, width=1)
    s.text(360, 24, 'Context: new students in a lab with real dangers', size=12.5, color=GREY, weight='bold')
    steps = [('Sender', ['the', 'technologist'], BLUE), ('Encoding', ['“PPE”, “w.e.f.”'], PURPLE),
             ('Message', ['wear a coat', 'and glasses'], GREEN), ('Channel', ['the email'], ORANGE),
             ('Receiver', ['first-year', 'students'], BLUE)]
    for i, (name, sub, c) in enumerate(steps):
        x = 26 + i * 138
        box(s, x, 124, 116, 78, name, c, sub, sub_size=12)
        if i < 4:
            arrow(s, x + 116, 163, x + 136, 163)
    s.rect(262, 52, 196, 34, RED, opacity=0.12, stroke=RED)
    s.text(360, 74, 'Noise: short forms', size=12.5, color=RED, weight='bold')
    arrow(s, 360, 86, 360, 121, RED, 1.8)
    s.path('M 636 204 C 636 270, 84 270, 84 206', GREY, width=2.2, dash='7 6')
    arrowhead(s, 84, 206, -1.5708, GREY, 2.2)
    s.text(360, 280, 'Feedback: none came back', size=12.5, color=RED, weight='bold')
    s.text(360, 322, 'With no feedback, the technologist didn’t know the message had failed until Monday.', size=12.5)
    s.save('geg411-m5-process.svg', RES)


def draw_m6_talk():
    s = Svg(720, 170, 'The ten minutes of the talk: opening 1, three points of 2 minutes each, close 1 and questions 2')
    cols = [BLUE, GREEN, GREEN, GREEN, PURPLE, ORANGE]
    x, unit = 30, 66
    s.text(30, 28, 'A ten-minute talk', size=14, weight='bold', anchor='start')
    for (name, m), c in zip(TALK, cols):
        s.rect(x, 48, m * unit - 3, 56, c, opacity=0.18, stroke=c, width=1.5)
        s.text(x + m * unit / 2 - 1, 73, name, size=12.5, weight='bold')
        s.text(x + m * unit / 2 - 1, 92, f'{m} min', size=12)
        x += m * unit
    assert x == 30 + 10 * unit
    for t in range(0, 11):
        s.line(30 + t * unit, 110, 30 + t * unit, 118, color=GREY, width=1)
        s.text(30 + t * unit, 134, t, size=12, color=GREY)
    s.text(360, 158, 'minutes from the start', size=12, color=GREY)
    s.save('geg411-m6-talk.svg', RES)


def draw_m6_repairs():
    s = Svg(720, 390, 'Bar chart of average repair time in hours at Agege, Ketu and Yaba: 9, 12 and 15 before the '
                      'store, and 6, 9 and 9 after')
    s.text(360, 28, 'The spare-parts store cut repair time by a third (12 h to 8 h on average)', size=15, weight='bold')
    base, scale = 320, 16
    for v in range(0, 16, 3):
        s.line(80, base - v * scale, 690, base - v * scale, color=LIGHT if v else INK, width=1)
        s.text(68, base - v * scale + 4, v, size=12, anchor='end')
    s.add(f'<text x="30" y="200" font-size="12.5" fill="{INK}" text-anchor="middle" '
          f'font-family="system-ui, sans-serif" transform="rotate(-90 30 200)">average repair time (hours)</text>')
    for i, (station, pair) in enumerate(REPAIRS.items()):
        for j, (v, name, c) in enumerate(zip(pair, ('before', 'after'), (GREY, BLUE))):
            x = 115 + i * 200 + j * 72
            s.rect(x, base - v * scale, 64, v * scale, c, opacity=0.75)
            s.text(x + 32, base - v * scale - 7, v, size=14, weight='bold')
            s.text(x + 32, base + 18, name, size=12)
        s.text(183 + i * 200, base + 42, station, size=13.5, weight='bold')
    s.save('geg411-m6-repairs.svg', RES)


def main():
    checks_mock1()
    checks_mocks_2_to_4()
    checks_mock5()
    checks_mock6()
    for name in sorted(globals()):
        if name.startswith('draw_m') and name[6].isdigit():
            globals()[name]()
    print('all GEG 411 mock exam numbers check out')


if __name__ == '__main__':
    main()
