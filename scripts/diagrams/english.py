"""Draw the English writing diagrams (english-writing/).

    python3 scripts/diagrams/english.py      # run from the vault root

Output: english-writing/images/en-*.svg. Most pictures are labelled sentences: each
sentence is cut into chunks, each chunk gets a box and a label underneath, and arcs
join the chunks that must agree. The checks are about the language: every chunk joins
back into the exact sentence the lesson quotes, every arc joins real chunks, and the
running example's numbers (word counts, the tank sum) are asserted.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from svgkit import INK, Svg, flowchart  # noqa: E402

OUT = os.path.join('english-writing', 'images')
BLUE, ORANGE, GREEN, RED, GREY, PURPLE = '#2563eb', '#f59e0b', '#059669', '#dc2626', '#6b7280', '#7c3aed'
CH = 8.1          # rough width of one character at size 15
PAD = 16


def text_w(t, size=15):
    return len(t) * CH * size / 15 + PAD


def sentence_figure(name, title, rows, alt, arcs=(), width=760, notes=()):
    """rows: list of (sentence, [(chunk, label, colour)]); arcs: (row, i, j, label, colour);
    notes: (row, text, colour) printed under a row."""
    for sentence, chunks in rows:
        joined = ' '.join(c for c, _, _ in chunks).replace(' ,', ',').replace(' .', '.')
        assert joined == sentence, (joined, sentence)
    row_h = 118
    h = 60 + row_h * len(rows) + 10
    s = Svg(width, h, alt)
    s.text(width / 2, 28, title, size=15, weight='bold')
    for r, (sentence, chunks) in enumerate(rows):
        y = 78 + r * row_h
        total = sum(text_w(c) for c, _, _ in chunks) + 8 * (len(chunks) - 1)
        x = max(16, (width - total) / 2)
        centres = []
        for k, (c, label, col) in enumerate(chunks):
            w = text_w(c)
            s.rect(x, y, w, 34, col, opacity=0.13, stroke=col, width=1.5)
            s.text(x + w / 2, y + 23, c, size=15, weight='bold')
            if label:
                s.text(x + w / 2, y + 54 + (16 if len(chunks) > 6 and k % 2 else 0), label, size=11.5, color=col, weight='bold')
            centres.append(x + w / 2)
            x += w + 8
        for (ar, i, j, label, col) in [a for a in arcs if a[0] == r]:
            assert 0 <= i < len(chunks) and 0 <= j < len(chunks) and i != j
            x1, x2 = centres[i], centres[j]
            top = y - 22
            s.path(f'M {x1:.1f} {y} C {x1:.1f} {top}, {x2:.1f} {top}, {x2:.1f} {y}', col, width=2)
            s.circle(x2, y, 3.5, col)
            s.text((x1 + x2) / 2, top + 2, label, size=11.5, color=col, weight='bold')
        for (nr, t, col) in [n for n in notes if n[0] == r]:
            s.text(width / 2, y + 78, t, size=12.5, color=col, weight='bold')
    s.save(name, OUT)


def bars(name, title, items, alt, unit='words', width=700):
    """items: (label, value, colour)."""
    top = max(v for _, v, _ in items)
    h = 70 + 46 * len(items)
    s = Svg(width, h, alt)
    s.text(width / 2, 28, title, size=15, weight='bold')
    for i, (label, v, col) in enumerate(items):
        y = 52 + i * 46
        s.text(200, y + 22, label, size=13, anchor='end')
        w = (width - 330) * v / top
        s.rect(212, y, w, 32, col, opacity=0.85)
        s.text(212 + w + 8, y + 22, f'{v} {unit}', size=13, weight='bold', anchor='start')
    s.save(name, OUT)


def words(t):
    return len(t.split())


# ---------------------------------------------------------------- the running example

DRAFT = ("Every morning, the students in Block C wakes up by 5am to fetch water. The tap in the hostel have not worked "
         "since january. We carries buckets from the borehole which is behind the faculty, its a fifteen minutes walk. "
         "Many of us has missed our first lecture because of this. Last semester, the hall warden promise to buy a tank but "
         "nothing have happened. A 5000 litres tank cost about ₦450,000. If each of the 200 students in the block contribute "
         "₦2,250 we can buy it ourself. In my opinion i think that the management should consider the possibility of looking "
         "into the matter urgently. Water is life.")

FINAL = ("Every morning, the students in Block C wake up at 5 am to fetch water. The hostel tap hasn't worked since "
         "January, so we carry buckets from the borehole behind the faculty: a fifteen-minute walk each way. Many of us "
         "have missed our first lecture because of it.\n\n"
         "Last semester, the hall warden promised to buy a tank, but nothing has happened. A 5,000-litre tank costs about "
         "₦450,000. If each of the 200 students in the block contributes ₦2,250, we can buy it ourselves.\n\n"
         "We ask the hall management to approve the collection this month, so the tank is in place before the dry season.")


ERRORS = [  # (what the draft says, the fix, the lesson that teaches it)
    ('students … wakes', 'wake', '04'), ('the tap … have', 'has', '04'), ('We carries', 'carry', '04'),
    ('Many of us has', 'have', '05'), ('each … contribute', 'contributes', '05'), ('A … tank cost', 'costs', '04'),
    ('nothing have happened', 'has', '05'), ('ourself', 'ourselves', '05'),
    ('the warden promise', 'promised', '07'),
    ('…faculty, its a…', 'comma splice: a colon', '09'), ('…a tank but nothing…', 'comma before but', '08'),
    ('If … ₦2,250 we can', 'comma after the if-part', '08'),
    ('its', "it's", '10'), ('fifteen minutes walk', 'fifteen-minute walk', '10'), ('5000 litres tank', '5,000-litre tank', '10'),
    ('january', 'January', '11'), ('i think', 'I think', '11'), ('5am', '5 am', '11'), ('5000', '5,000', '11'),
    ('the borehole which is behind', 'the borehole behind', '15'), ('In my opinion I think that', 'cut: say it', '15'),
    ('consider the possibility of looking into', 'ask for something specific', '15'), ('Water is life.', 'cut the cliché', '13'),
    ('one block of text', 'three paragraphs', '14')]


def check_example():
    assert 200 * 2250 == 450_000
    assert len(ERRORS) == 24
    return words(DRAFT), words(FINAL)


# ---------------------------------------------------------------- one picture per lesson

def l01():
    flowchart([('You: what you mean', 'data'), ('The page: only the words you chose', 'prog'),
               ('The reader: alone, busy, can\'t ask you', 'fixed')], 'en-writer-reader.svg',
              'Writing as a one-way line: what you mean goes onto the page, and the page alone reaches the reader, who is '
              'busy and cannot ask you what you meant. Everything the reader needs has to be in the words', OUT, rankdir='LR')


def l02():
    sentence_figure('en-parts-of-speech.svg', 'one sentence, every word labelled', [(
        'The tired students quickly carried heavy buckets to the old hostel .'.replace(' .', '.'),
        [('The', 'determiner', GREY), ('tired', 'adjective', ORANGE), ('students', 'noun', BLUE),
         ('quickly', 'adverb', PURPLE), ('carried', 'verb', RED), ('heavy', 'adjective', ORANGE),
         ('buckets', 'noun', BLUE), ('to', 'preposition', GREEN), ('the', 'determiner', GREY),
         ('old', 'adjective', ORANGE), ('hostel.', 'noun', BLUE)])],
        'The sentence The tired students quickly carried heavy buckets to the old hostel, with every word labelled: The, '
        'determiner; tired, adjective; students, noun; quickly, adverb; carried, verb; heavy, adjective; buckets, noun; to, '
        'preposition; the, determiner; old, adjective; hostel, noun', width=900)


def l03():
    sentence_figure('en-sentence-core.svg', 'every sentence has a subject and a verb', [
        ('The tap leaks.', [('The tap', 'subject', BLUE), ('leaks.', 'verb', RED)]),
        ('Ada carried two buckets.', [('Ada', 'subject', BLUE), ('carried', 'verb', RED), ('two buckets.', 'object', GREEN)]),
        ('Because the tap leaks.', [('Because', 'joining word', GREY), ('the tap', 'subject', BLUE), ('leaks.', 'verb', RED)])],
        'Three examples. The tap leaks: subject and verb, a complete sentence. Ada carried two buckets: subject, verb and '
        'object, a complete sentence. Because the tap leaks: it has a subject and a verb, but the joining word because '
        'leaves it waiting for the rest, so on its own it is a fragment',
        notes=[(0, 'complete', GREEN), (1, 'complete', GREEN), (2, 'a fragment: "because…" what?', RED)])


def l04():
    sentence_figure('en-concord-subject.svg', 'find the real subject, then match the verb', [
        ('The tap in the hostel have not worked.', [('The tap', 'subject: one tap', BLUE), ('in the hostel', 'extra detail', GREY),
                                                     ('have', 'verb: wrong', RED), ('not worked.', '', GREY)]),
        ('The tap in the hostel has not worked.', [('The tap', 'subject: one tap', BLUE), ('in the hostel', 'extra detail', GREY),
                                                    ('has', 'verb: right', GREEN), ('not worked.', '', GREY)])],
        'The tap in the hostel have not worked, corrected to has not worked. The subject is the tap, one tap, so the verb is '
        'has. The words in the hostel sit between them and are extra detail; the verb agrees with the tap, not with the '
        'hostel',
        arcs=[(0, 0, 2, 'one tap ≠ have', RED), (1, 0, 2, 'one tap → has', GREEN)])


def l05():
    sentence_figure('en-concord-tricky.svg', 'tricky subjects', [
        ('Each of the students contributes.', [('Each', 'subject: one', BLUE), ('of the students', 'extra detail', GREY),
                                               ('contributes.', 'singular verb', GREEN)]),
        ('Neither the warden nor the porters have keys.', [('Neither the warden', '', GREY), ('nor the porters', 'nearest: plural', BLUE),
                                                           ('have', 'plural verb', GREEN), ('keys.', '', GREY)])],
        'Two tricky subjects. Each of the students contributes: each is the subject and means one, so the verb is '
        'singular. Neither the warden nor the porters have keys: with neither and nor, the verb agrees with the nearer '
        'subject, the porters, which is plural',
        arcs=[(0, 0, 2, 'each = one', GREEN), (1, 1, 2, 'nearest decides', GREEN)])


TENSES = [('past', ['carried', 'was carrying', 'had carried']), ('present', ['carry', 'am carrying', 'have carried']),
          ('future', ['will carry', 'will be carrying', 'will have carried'])]


def l06():
    assert [t for t, _ in TENSES] == ['past', 'present', 'future'] and all(len(f) == 3 for _, f in TENSES)
    s = Svg(760, 330, 'The nine main tense forms of carry, on a time line from past to future. Past: carried, was carrying, '
                      'had carried. Present: carry, am carrying, have carried. Future: will carry, will be carrying, will have '
                      'carried. Down the side: simple for a fact or a finished action, continuous for something in progress, '
                      'perfect for something finished before a point in time')
    s.text(380, 28, 'nine tense forms of "carry"', size=15, weight='bold')
    s.line(140, 70, 730, 70, color=INK, width=2)
    s.path('M 722 64 L 732 70 L 722 76', INK, width=2)
    for i, (t, forms) in enumerate(TENSES):
        x = 230 + i * 200
        s.circle(x, 70, 6, BLUE if t == 'present' else GREY)
        s.text(x, 56, t, size=14, weight='bold', color=BLUE if t == 'present' else INK)
        for j, f in enumerate(forms):
            s.rect(x - 85, 96 + j * 70, 170, 40, [BLUE, ORANGE, GREEN][j], opacity=0.13, stroke=[BLUE, ORANGE, GREEN][j])
            s.text(x, 121 + j * 70, f, size=14, weight='bold')
    for j, (aspect, use) in enumerate([('simple', 'a fact, a finished act'), ('continuous', 'in progress'),
                                       ('perfect', 'done before a point')]):
        s.text(20, 113 + j * 70, aspect, size=13, weight='bold', color=[BLUE, ORANGE, GREEN][j], anchor='start')
        s.text(20, 130 + j * 70, use, size=11, color=GREY, anchor='start')
    s.save('en-tense-grid.svg', OUT)


def l07():
    s = Svg(760, 250, 'Since January, up to now: the tap stopped in January, and it is still not working now, so the present '
                      'perfect has not worked joins a past starting point to the present. The simple past promised marks one '
                      'finished event last semester')
    s.text(380, 28, 'present perfect joins a past start to now', size=15, weight='bold')
    s.line(40, 120, 720, 120, color=INK, width=2)
    s.path('M 712 114 L 722 120 L 712 126', INK, width=2)
    pts = [(120, 'last semester'), (300, 'January'), (650, 'now')]
    for x, t in pts:
        s.circle(x, 120, 6, INK)
        s.text(x, 150, t, size=13, weight='bold')
    s.rect(300, 92, 350, 16, ORANGE, opacity=0.5)
    s.text(475, 84, 'the tap hasn\'t worked since January', size=13.5, weight='bold', color='#b45309')
    s.circle(120, 120, 9, BLUE)
    s.text(40, 190, 'the warden promised: one finished event', size=13, color=BLUE, weight='bold', anchor='start')
    s.text(475, 190, 'still true now → present perfect', size=13, color='#b45309', weight='bold')
    s.save('en-since-now.svg', OUT)


def l08():
    sentence_figure('en-comma-splice.svg', 'a comma splice, and three fixes', [
        ('The tap is broken, we carry buckets.', [('The tap is broken,', 'a full sentence', BLUE), ('we carry buckets.', 'a full sentence', BLUE)]),
        ('The tap is broken. We carry buckets.', [('The tap is broken.', 'full stop', GREEN), ('We carry buckets.', '', GREEN)]),
        ('The tap is broken, so we carry buckets.', [('The tap is broken,', '', GREEN), ('so', 'comma + joining word', GREEN),
                                                      ('we carry buckets.', '', GREEN)]),
        ('Because the tap is broken, we carry buckets.', [('Because the tap is broken,', 'make one part depend', GREEN),
                                                           ('we carry buckets.', '', GREEN)])],
        'A comma splice: The tap is broken, we carry buckets, two full sentences joined by only a comma. Three fixes: a full '
        'stop, The tap is broken. We carry buckets; a comma with a joining word, The tap is broken, so we carry buckets; or '
        'making one part depend on the other, Because the tap is broken, we carry buckets',
        notes=[(0, 'wrong: a comma alone can\'t join two sentences', RED)])


def l09():
    sentence_figure('en-semicolon-colon.svg', 'semicolon joins equals; colon points ahead', [
        ('The tap is broken; the borehole is far.', [('The tap is broken;', 'full sentence', BLUE), ('the borehole is far.', 'full sentence', BLUE)]),
        ('We need one thing: a tank.', [('We need one thing:', 'full sentence', BLUE), ('a tank.', 'what it points to', ORANGE)]),
        ('The borehole is far — fifteen minutes each way.', [('The borehole is far —', 'main sentence', BLUE),
                                                            ('fifteen minutes each way.', 'an aside, stressed', PURPLE)])],
        'Three marks. A semicolon joins two full sentences that are closely linked: The tap is broken; the borehole is far. '
        'A colon after a full sentence points ahead to what explains or lists it: We need one thing: a tank. A dash sets '
        'off an aside with emphasis: The borehole is far, fifteen minutes each way',
        arcs=[(0, 0, 1, 'equal partners', BLUE), (1, 0, 1, 'points ahead', ORANGE)])


def l10():
    sentence_figure('en-apostrophe-hyphen.svg', 'apostrophes and hyphens', [
        ("It's a fifteen-minute walk.", [("It's", 'it is', GREEN), ('a', '', GREY), ('fifteen-minute', 'one describing word', ORANGE),
                                         ('walk.', '', GREY)]),
        ("The students' tank is ready.", [('The', '', GREY), ("students'", 'belongs to many students', BLUE), ('tank', '', GREY),
                                           ('is ready.', '', GREY)])],
        'Apostrophes and hyphens. It\'s a fifteen-minute walk: it\'s means it is, and fifteen-minute is hyphenated because '
        'the two words together describe the walk. The students\' tank is ready: the apostrophe after the s shows the tank '
        'belongs to many students')


def l11():
    sentence_figure('en-capitals-numbers.svg', 'capitals, numbers and units', [
        ('since january, i think', [('since', '', GREY), ('january', 'month: capital', RED), (',', '', GREY), ('i', 'I: always capital', RED),
                                    ('think', '', GREY)]),
        ('A 5,000-litre tank at 5 am', [('A', '', GREY), ('5,000-litre', 'comma in thousands', GREEN), ('tank', '', GREY), ('at', '', GREY),
                                       ('5 am', 'space before am', GREEN)])],
        'Capitals and numbers. In since january, I think, the month January and the word I always take capitals. In A '
        '5,000-litre tank at 5 am, thousands take a comma, the number and its unit are hyphenated when they describe the '
        'tank, and a space goes between 5 and am')


def l12():
    long = ('We carries buckets from the borehole which is behind the faculty, its a fifteen minutes walk and many of us '
            'has missed our first lecture because of this.')
    split = ['We carry buckets from the borehole behind the faculty.', "It's a fifteen-minute walk each way.",
             'Many of us have missed our first lecture because of it.']
    assert words(long) == 28 and [words(x) for x in split] == [9, 6, 11]
    bars('en-sentence-length.svg', 'one 28-word sentence, or three short ones', [
        ('one long sentence', 28, RED), ('sentence 1', 9, GREEN), ('sentence 2', 6, GREEN), ('sentence 3', 11, GREEN)],
        'Sentence length. One draft sentence of 28 words carries three ideas, the buckets, the walk and the missed '
        'lectures. Split into three sentences of 9, 6 and 11 words, each carries one idea')


PLAIN = [('utilise', 'use'), ('commence', 'start'), ('in order to', 'to'), ('at this point in time', 'now'),
         ('due to the fact that', 'because'), ('make a decision', 'decide')]


def l13():
    assert all(words(p) <= words(i) for i, p in PLAIN)
    s = Svg(700, 330, 'Inflated words and their plain partners: utilise becomes use; commence, start; in order to, to; at '
                      'this point in time, now; due to the fact that, because; make a decision, decide')
    s.text(350, 28, 'inflated → plain', size=15, weight='bold')
    for i, (inf, pl) in enumerate(PLAIN):
        y = 52 + i * 44
        s.rect(60, y, 280, 34, RED, opacity=0.1, stroke=RED)
        s.text(200, y + 23, inf, size=14)
        s.line(350, y + 17, 400, y + 17, color=GREY, width=2)
        s.path(f'M 392 {y + 11} L 402 {y + 17} L 392 {y + 23}', GREY, width=2)
        s.rect(410, y, 230, 34, GREEN, opacity=0.12, stroke=GREEN)
        s.text(525, y + 23, pl, size=14, weight='bold')
    s.save('en-plain-words.svg', OUT)


def l14():
    flowchart([('Topic sentence: the one idea of the paragraph', 'data'),
               ('Support: facts, numbers, an example', 'prog'), ('Support: why it matters', 'prog'),
               ('Link: a sentence that leads to the next paragraph', 'fixed')], 'en-paragraph.svg',
              'The shape of a paragraph: a topic sentence that states its one idea, supporting sentences with facts, numbers or '
              'an example and why it matters, and an optional linking sentence that leads to the next paragraph', OUT)


WORDY = 'In my opinion i think that the management should consider the possibility of looking into the matter urgently.'
TIGHT = 'We ask the hall management to approve the collection this month.'


def l15():
    assert words(WORDY) == 18 and words(TIGHT) == 11
    bars('en-cutting.svg', 'the same request, cut', [('draft', words(WORDY), RED), ('cut and made specific', words(TIGHT), GREEN)],
         'Cutting the draft\'s closing sentence. In my opinion I think that the management should consider the possibility '
         'of looking into the matter urgently is 18 words and asks for nothing specific. We ask the hall management to '
         'approve the collection this month is 11 words and says who should do what, and when')


def l16():
    flowchart([('Skim: title, first and last paragraphs', 'data'), ('Find the main idea in one sentence', 'prog'),
               ('Separate fact from opinion', 'prog'), ('Read between the lines: what is implied?', 'prog'),
               ('Check: can you say it back in your words?', 'fixed')], 'en-reading.svg',
              'Reading for meaning in five steps: skim the title and first and last paragraphs; find the main idea in one '
              'sentence; separate facts from opinions; work out what is implied but not said; then check you can say it '
              'back in your own words', OUT)


PASSAGE = ("Across Nigeria, the evening hum of generators is giving way to the quiet of solar panels. Ten years ago, a solar "
           "system for a small flat was a luxury; today, a set of panels, a battery and an inverter can cost less than two years "
           "of petrol for a small generator. For many households, that sum is the whole argument. "
           "The panels themselves have become cheap. The battery is now the expensive part, and it is the part most likely to "
           "fail. A cheap battery may last two years; a good lithium battery can last ten. Buyers who choose on price alone often "
           "find themselves paying twice. "
           "Installation matters as much as equipment. Panels shaded by a water tank for half the day produce far less than the "
           "label promises, and undersized cables waste power as heat. Several electricians interviewed for this article said "
           "that most of the 'solar doesn't work' complaints they hear come from poor installation, not poor panels. "
           "Solar is not a complete answer for everyone. A family that runs air conditioners all night will need a large and "
           "costly system, and in the rainy season, cloudy days cut output sharply. Still, for lighting, fans, phones and a "
           "fridge, solar has become the sensible choice for millions of homes. The question is no longer whether solar works in "
           "Nigeria, but whether buyers will spend wisely on the parts that matter.")
SUMMARY = ("Solar power now often costs a Nigerian household less than two years of generator petrol, and it suits lighting, "
           "fans, phones and fridges, though not heavy night-time air conditioning or long cloudy spells. Its value depends on "
           "two things buyers often neglect: a good battery, since cheap ones fail within about two years, and careful "
           "installation, which electricians say causes most failures.")


def l17():
    passage, summary = words(PASSAGE), words(SUMMARY)
    assert (passage, summary) == (233, 62) and round(summary / passage, 2) == 0.27
    assert round(100 * (400 - 340) / 400) == 15           # lesson 15 quiz
    sleep = ('Many students study late at night for the quiet, but this can backfire. Sleep, especially early deep sleep, '
             'strengthens what was learned during the day, so a student who reads until 3 am may remember less than one who '
             'sleeps eight hours. Tiredness also slows reasoning and causes careless mistakes. Students should find quiet '
             'places in the day and sleep at night.')
    assert words(sleep) == 62                              # lesson 17 model answer
    email = ('I am writing on behalf of the residents of Block C to ask for your approval to collect money for a water tank. '
             'The Block C tap has not worked since January, and students fetch water from the borehole behind the faculty, a '
             'fifteen-minute walk each way. A 5,000-litre tank costs about ₦450,000. If each of the 200 students in the block '
             'contributes ₦2,250, we can buy it ourselves. All 12 room representatives have agreed to the plan. Could you '
             'approve the collection by 20 December, so the tank is installed before the dry season? I would be happy to meet '
             'you to discuss it. Thank you for your time.')
    assert words(email) == 110 and round(450 / 25) == 18   # lesson 18 email body; lesson 20 quiz
    bars('en-summary.svg', 'a summary keeps the main ideas, in about a quarter', [('the passage', passage, GREY),
                                                                                   ('the summary', summary, BLUE)],
         f'Summary length: the {passage}-word passage on solar power summarised in {summary} words, about a quarter, keeping '
         'the main idea and the key supporting points and dropping the examples and the opening scene-setting')


def l18():
    s = Svg(700, 380, 'The parts of a formal email: a subject line that says what it is about; a greeting with the person\'s '
                      'title; an opening line with the purpose; the details, briefly; a clear request with a date; a polite '
                      'close; and your full name, with your matric number or role')
    parts = [('Subject:', 'Request: approve a water-tank collection, Block C', BLUE),
             ('Greeting:', 'Dear Mr Okafor,', GREY), ('Purpose:', 'I am writing on behalf of Block C residents to ask…', GREEN),
             ('Details:', 'The tap has not worked since January… ₦2,250 each…', GREY),
             ('Request:', 'Could you approve the collection by 20 December?', ORANGE),
             ('Close:', 'Thank you for your time. Yours sincerely,', GREY), ('Name:', 'Ada Nwosu, 200-level, Block C rep', GREY)]
    s.text(350, 28, 'a formal email, part by part', size=15, weight='bold')
    for i, (k, v, col) in enumerate(parts):
        y = 48 + i * 46
        s.rect(20, y, 660, 38, col, opacity=0.1, stroke=col)
        s.text(34, y + 24, k, size=13, weight='bold', color=col, anchor='start')
        s.text(130, y + 24, v, size=13, anchor='start')
    s.save('en-email.svg', OUT)


PASSES = [('1. Structure: is the order right?', 'data'), ('2. Paragraphs: one idea each?', 'prog'),
          ('3. Sentences: clear, complete, not too long?', 'prog'), ('4. Words: plain, precise, cut?', 'prog'),
          ('5. Grammar: concord and tense?', 'prog'), ('6. Punctuation, capitals, numbers', 'prog'),
          ('7. Proofread aloud, slowly', 'fixed')]


def l19():
    assert len(PASSES) == 7
    flowchart(PASSES, 'en-editing-passes.svg',
              'Editing a whole piece in seven passes, from big to small: structure, then paragraphs, then sentences, then '
              'words, then grammar, then punctuation, capitals and numbers, and last, a slow proofread aloud. Fixing big '
              'things first means you never polish a sentence you later delete', OUT)


def l20():
    d, f = check_example()
    bars('en-before-after.svg', 'Ada\'s article: about the same length, far fewer errors', [
        ('draft: words', d, GREY), ('final: words', f, BLUE), ('draft: errors', len(ERRORS), RED), ('final: errors', 0, GREEN)],
        f'Ada\'s article before and after. The draft had {d} words and {len(ERRORS)} errors of concord, tense, punctuation, capitals, '
        f'numbers and wording, in one block. The final version has {f} words in three paragraphs, none of those errors, and '
        'a specific request at the end', unit='')


if __name__ == '__main__':
    check_example()
    for f in (l01, l02, l03, l04, l05, l06, l07, l08, l09, l10, l11, l12, l13, l14, l15, l16, l17, l18, l19, l20):
        f()
    print('english diagrams: done')
