"""Check the counts, word splits and sums in the six Use of English lessons, then draw their pictures.

    python3 scripts/diagrams/use_of_english.py

Run from the vault root. Lessons: engineers-in-society/11 and english-writing/03, 16, 22, 23, 24, 27, 32. Output: cpy-*.svg in
engineers-in-society/images, and snd-, wrd-, mod-, ess-, ict-, sty- and scan-*.svg in english-writing/images.
"""
import glob
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import society_kit as K  # noqa: E402
from society_kit import BLUE, GREEN, GREY, INK, ORANGE, PURPLE, RED, TINT, Svg, arrow, bars, box, chain, columns, person, tick, words  # noqa: E402

C5 = [BLUE, GREEN, ORANGE, PURPLE, RED]
SOC, ENG = 'engineers-in-society/images', 'english-writing/images'
FOUND = 0


def said(path, *texts):
    """Each text must stand in the lesson, word for word."""
    global FOUND
    t = open(glob.glob(path + '*.md')[0]).read()
    for x in texts:
        assert x in t, (path, x)
        FOUND += 1


def save(s, name):
    s.save(name + '.svg', K.OUT)


def cards(name, title, items, cols=4, w=170, h=76, size=14, gap=12, note=None):
    """A grid of boxes. items: (head, text[, colour])."""
    rows = -(-len(items) // cols)
    s = Svg(cols * (w + gap) + gap, rows * (h + gap) + gap + (28 if note else 0), title)
    for i, it in enumerate(items):
        r, c = divmod(i, cols)
        box(s, gap + c * (w + gap), gap + r * (h + gap), w, h, it[1], it[2] if len(it) > 2 else C5[i % 5], size, it[0])
    if note:
        words(s, s.w / 2, s.h - 18, note, s.w - 20, 14, GREY, '600')
    save(s, name)


def links(name, title, rows, w1=330, w2=230, h=44, size=14, heads=None):
    """Left box -> right box, one row each. rows: (left, right, colour)."""
    top = 34 if heads else 10
    s = Svg(w1 + w2 + 90, top + len(rows) * (h + 10) + 6, title)
    if heads:
        s.text(10 + w1 / 2, 24, heads[0], size=15, color=GREY, weight='700'), s.text(80 + w1 + w2 / 2, 24, heads[1], size=15, color=GREY, weight='700')
    for i, (a, b, c) in enumerate(rows):
        y = top + i * (h + 10)
        box(s, 10, y, w1, h, a, INK, size), arrow(s, 14 + w1, y + h / 2, 74 + w1, y + h / 2, c, 2.4), box(s, 78 + w1, y, w2, h, '', c, size, b)
    save(s, name)


def pieces(name, title, rows, w=130, h=66, note=None):
    """Words cut into pieces. rows: (whole, [(piece, meaning)])."""
    n = max(len(p) for _, p in rows)
    s = Svg(max(n * (w + 26) + 190, 420), len(rows) * (h + 18) + 12 + (24 if note else 0), title)
    for j, (whole, ps) in enumerate(rows):
        y = 12 + j * (h + 18)
        words(s, 84, y + h / 2, whole, 158, 16, INK, '700')
        for i, (p, m) in enumerate(ps):
            x = 176 + i * (w + 26)
            box(s, x, y, w, h, m, C5[i], 14, p)
            if i:
                s.text(x - 13, y + h / 2 + 6, '+', size=19, weight='700')
    if note:
        words(s, s.w / 2, s.h - 16, note, s.w - 20, 14, GREY, '600')
    save(s, name)


def two(name, title, a, b, W=700, h=130, note=None):
    """Two large panels side by side: (head, text, colour, ok or None)."""
    s = Svg(W, h + 24 + (26 if note else 0), title)
    w = (W - 36) / 2
    for i, (hd, t, c, ok) in enumerate((a, b)):
        x = 12 + i * (w + 12)
        box(s, x, 12, w, h, t, c, 15, hd)
        if ok is not None:
            tick(s, x + w - 24, 32, ok)
    if note:
        words(s, W / 2, s.h - 16, note, W - 30, 14, GREY, '600')
    save(s, name)


def strip(name, title, parts, unit, note=None, W=700):
    """One bar cut into parts that add up. parts: (label, value, colour)."""
    s, tot, x = Svg(W, 104 + (24 if note else 0), title), sum(p[1] for p in parts), 14
    for lab, v, c in parts:
        w = (W - 28) * v / tot
        s.rect(x, 34, w, 40, c, '#ffffff', 1.5), s.text(x + w / 2, 60, f'{v}', size=16, color='#ffffff', weight='700'), words(s, x + w / 2, 20, lab, max(w + 40, 60), 13.5, c, '700')
        x += w
    s.text(W / 2, 96, f'{tot} {unit}', size=15, weight='700')
    if note:
        words(s, W / 2, 116, note, W - 30, 14, GREY, '600')
    save(s, name)


def beats(name, title, data):
    """One row of blocks for each word; the stressed beat is tall. data: (word, [beats], stressed index or None)."""
    s = Svg(680, 12 + 58 * len(data), title)
    for j, (w, bs, st) in enumerate(data):
        y = 12 + 58 * j
        assert ''.join(bs) == w
        s.text(140, y + 32, w, size=17, weight='700', anchor='end')
        for i, b in enumerate(bs):
            up = st == i
            s.rect(160 + 84 * i, y + (0 if up else 12), 78, 46 if up else 34, RED if up else BLUE), s.text(199 + 84 * i, y + 34, b.upper() if up else b, size=16, color='#ffffff', weight='700')
        s.text(168 + 84 * len(bs), y + 34, f'{len(bs)} beat{"s" * (len(bs) > 1)}', size=15, color=GREY, anchor='start')
    save(s, name)


def ethics():
    K.OUT, f = SOC, 'engineers-in-society/11-'
    assert 1960 + 70 == 2030 and 1975 + 70 == 2045 and 2 / 300 < .01
    said(f, '\\mathbf{2030}', '1 January **2031**', '1 January 2046', 'under 1%')
    s = Svg(640, 280, 'Law and ethics overlap')
    for x, c, t in ((235, BLUE, 'Law'), (405, GREEN, 'Ethics')):
        s.add(f'<circle cx="{x}" cy="150" r="118" fill="{c}" fill-opacity=".16" stroke="{c}" stroke-width="2.4"/>'), s.text(x + (-80 if x < 300 else 80), 28, t, size=19, color=c, weight='700')
    words(s, 176, 150, 'a form filled in with the wrong ink', 104, 14), words(s, 320, 150, 'stealing', 90, 16, RED, '700'), words(s, 464, 150, 'breaking a promise to a friend', 104, 14), save(s, 'cpy-law')
    columns('cpy-three', 'Three honest ways', [('Quote', BLUE, ['their exact words', 'in quotation marks', 'cite']), ('Paraphrase', GREEN, ['the same idea', 'your words, your shape', 'cite']), ('Summarise', ORANGE, ['the main point only', 'your words, much shorter', 'cite'])], W=680)
    s = Svg(700, 196, 'Three students judged')
    for i, (a, t, ok, w) in enumerate((('Ada', 'two words changed, nobody named', False, 'plagiarism'), ('Tunde', 'new words, new shape, Bello (2021) named', True, 'honest'), ('Zainab', 'new words, but nobody named', False, 'plagiarism'))):
        y = 10 + 60 * i
        box(s, 10, y, 100, 50, '', C5[i], 15, a), box(s, 118, y, 380, 50, t, INK), tick(s, 530, y + 25, ok), s.text(552, y + 31, w, size=15, color=GREEN if ok else RED, weight='700', anchor='start')
    save(s, 'cpy-ex1')
    cards('cpy-six', 'Six kinds of work', [('Literary', 'novels, essays, letters, computer programs'), ('Musical', 'the tune and its notes'), ('Artistic', 'paintings, photographs, plans'), ('Audiovisual', 'films, videos'), ('Sound recording', 'the recorded track'), ('Broadcast', 'a radio or TV programme')], cols=3, w=210, h=84)
    s = Svg(680, 220, 'One idea, two books')
    box(s, 220, 12, 240, 56, 'a tortoise tricks the birds', GREY, 14, 'The idea: free to all'), arrow(s, 280, 72, 180, 108, INK), arrow(s, 400, 72, 500, 108, INK)
    box(s, 40, 112, 270, 92, '"Tortoise sewed on one feather from each bird and grinned."', BLUE, 14, 'Book A: protected'), box(s, 370, 112, 270, 92, '"Nobody saw him fly. They only heard him land."', GREEN, 14, 'Book B: protected'), save(s, 'cpy-idea')
    s = Svg(700, 130, 'Protected until the end of 2030')
    X = lambda y: 40 + (y - 1960) * 560 / 71  # noqa: E731
    s.rect(X(1961), 50, X(2031) - X(1961), 28, BLUE), s.rect(X(2031), 50, 80, 28, GREEN), s.text(320, 70, 'protected: 70 years', size=15, color='#ffffff', weight='700'), s.text(X(2031) + 40, 70, 'free', size=15, color='#ffffff', weight='700')
    s.text(60, 36, 'writer dies, 1960', size=14, anchor='start'), s.text(X(1961), 100, 'end of 1960', size=14), s.text(X(2031), 100, 'end of 2030', size=14, weight='700'), save(s, 'cpy-ex2')
    s = Svg(660, 270, 'The four questions on a pair of scales')
    s.path('M 330 30 L 330 236 M 280 240 L 380 240', INK, 6), s.path('M 130 60 L 530 60', INK, 5), s.circle(330, 60, 8, ORANGE, INK)
    for x, a, b in ((130, '1. Why?', '2. What kind of work?'), (530, '3. How much?', '4. Does it hurt the market?')):
        s.path(f'M {x} 60 L {x - 90} 176 M {x} 60 L {x + 90} 176', GREY, 1.6), box(s, x - 90, 84, 180, 40, '', BLUE, 14.5, a), box(s, x - 90, 130, 180, 40, '', PURPLE, 13, b), s.path(f'M {x - 100} 176 Q {x} 212 {x + 100} 176 Z', INK, 2, '#e2e8f0')
    save(s, 'cpy-four')
    bars('cpy-ex3', 'How much of the book', [('Musa', 2, GREEN, '2 pages'), ('The shop', 300, RED, '300 pages')], left=100)
    s = Svg(640, 190, 'Which wrong is it')
    s.text(400, 24, 'plagiarism', size=15, weight='700'), s.text(555, 24, 'infringement', size=15, weight='700')
    for i, (t, p, q) in enumerate((('(a) old essay, your name', 1, 0), ('(b) new film, full credits', 0, 1), ('(c) living poet, your name', 1, 1))):
        y = 38 + 50 * i
        box(s, 10, y, 290, 42, t, INK, 15)
        for x, v in ((400, p), (555, q)):
            box(s, x - 60, y, 120, 42, '', RED if v else GREY, 15, 'yes' if v else 'no')
    save(s, 'cpy-ex4')
    chain('cpy-path', 'Is it all right to use?', [('Did I make it?', 'yes: use it'), ('Is it free?', 'public domain or open licence'), ('Fair dealing?', 'the four questions'), ('Permission?', 'ask, in writing'), ('Name the author', 'every time')], W=780, h=92)


def sounds():
    K.OUT, f = ENG, 'english-writing/22-'
    short, long_, diph = 'ɪ e æ ʌ ɒ ʊ ə'.split(), 'iː ɑː ɔː uː ɜː'.split(), 'eɪ aɪ ɔɪ aʊ əʊ ɪə eə ʊə'.split()
    plain, odd = 'p b t d k g f v s z h m n l r w'.split(), 'θ ð ʃ ʒ tʃ dʒ ŋ j'.split()
    cons = set(plain + odd)
    assert (len(short), len(long_), len(diph), len(plain), len(cons)) == (7, 5, 8, 16, 24) and len(short + long_ + diph) + len(cons) == 44
    t = open(glob.glob(f + '*.md')[0]).read()
    for head in ('## Place', '## Manner'):
        sec = t.split(head)[1].split('\n## ')[0]
        got = [x for m in re.findall(r'/([^/\n]+)/ \|', sec) for x in m.split()]
        assert sorted(got) == sorted(cons), (head, set(got) ^ cons)
    voiced = set('b d g v ð z ʒ dʒ m n ŋ l r w j'.split())
    for a, b in ('pb', 'td', 'kg', 'fv', 'θð', 'sz', 'ʃʒ', ('tʃ', 'dʒ')):
        assert a not in voiced and b in voiced
    said(f, '44 sounds: 20 vowels and 24 consonants', '7 short and 5 long', *(f'/{v}/' for v in short + long_ + diph + odd))
    s = Svg(680, 230, 'Letters and sounds')
    box(s, 20, 88, 90, 54, '', RED, 22, 'c')
    for i, (w, p) in enumerate((('cat', '/k/'), ('city', '/s/'), ('ocean', '/ʃ/'))):
        arrow(s, 114, 115, 176, 45 + 70 * i, RED), box(s, 180, 18 + 70 * i, 120, 54, p, RED, 15, w)
    box(s, 570, 88, 90, 54, '', BLUE, 20, '/iː/')
    for i, w in enumerate(('see', 'sea', 'me', 'key')):
        box(s, 380, 12 + 54 * i, 100, 44, '', BLUE, 16, w), arrow(s, 484, 34 + 54 * i, 566, 115, BLUE)
    save(s, 'snd-letters')
    two('snd-two', 'Phonetics and phonology', ('Phonetics', 'How is /p/ made? The lips close, the air bursts out, and the ear hears it.', BLUE, None), ('Phonology', 'What does /p/ do in English? Change it to /b/, and pin becomes bin.', GREEN, None), h=116)
    cards('snd-pairs', 'Four minimal pairs', [('pin | bin', '/p/ or /b/'), ('ship | sheep', '/ɪ/ or /iː/'), ('fan | van', '/f/ or /v/'), ('bat | bet', '/æ/ or /e/')], w=150, h=88, size=15)
    s = Svg(640, 210, 'A vowel and a consonant')
    for x, c, t1, t2 in ((150, GREEN, 'vowel: aaah', 'the air flows out'), (480, RED, 'consonant: b', 'the lips stop it')):
        s.path(f'M {x - 90} 62 Q {x} 40 {x + 56} 66 M {x - 90} 128 Q {x} 150 {x + 56} 124', INK, 5)
        arrow(s, x - 90, 95, x + (112 if c == GREEN else 34), 95, c, 5)
        if c == RED:
            s.path(f'M {x + 56} 66 Q {x + 74} 82 {x + 56} 95 M {x + 56} 124 Q {x + 74} 108 {x + 56} 95', RED, 9)
        s.text(x, 178, t1, size=17, color=c, weight='700'), s.text(x, 200, t2, size=15)
    save(s, 'snd-flow')
    cards('snd-diph', 'Eight diphthongs', [(f'{a} → {b}', w) for a, b, w in (('e', 'ɪ', 'day'), ('a', 'ɪ', 'my'), ('ɔ', 'ɪ', 'boy'), ('a', 'ʊ', 'now'), ('ə', 'ʊ', 'go'), ('ɪ', 'ə', 'near'), ('e', 'ə', 'hair'), ('ʊ', 'ə', 'pure'))], w=140, h=66, size=17)
    s = Svg(560, 200, 'Does the throat buzz')
    for x, c, w, t in ((150, GREEN, '/z/', 'it buzzes: voiced'), (410, GREY, '/s/', 'no buzz: voiceless')):
        s.path(f'M {x - 46} 20 L {x - 46} 150 M {x + 30} 20 L {x + 30} 150', INK, 4), s.path(f'M {x + 100} 98 L {x + 38} 88', '#8d5524', 16), s.text(x - 8, 60, w, size=24, color=c, weight='700')
        if c == GREEN:
            [s.path(f'M {x - 34} {y} q 6 -9 13 0 t 13 0 t 13 0 t 13 0', GREEN, 2.6) for y in (84, 98, 112)]
        s.text(x, 182, t, size=16, color=c, weight='700')
    save(s, 'snd-voice')
    s = Svg(700, 330, 'Where the air is blocked')
    s.path('M 92 118 Q 130 78 190 76 Q 320 62 430 96 Q 478 112 486 160 L 486 308', INK, 4), s.path('M 112 210 Q 150 250 220 262 Q 330 276 400 300', INK, 4)
    s.path('M 150 205 Q 176 158 236 172 Q 330 178 396 158 Q 452 190 446 300 L 330 270 Q 200 262 150 205 Z', RED, 1.5, '#fca5a5')
    s.path('M 92 118 Q 72 138 98 148 Q 112 140 112 118 Z M 96 214 Q 74 198 98 184 Q 114 190 114 212 Z', INK, 1.5, '#f87171'), s.path('M 124 112 L 128 148 L 144 146 L 146 100 Z M 124 216 L 130 186 L 146 190 L 148 226 Z', INK, 1.5, '#ffffff')
    for n, x, y in ((1, 72, 166), (2, 118, 168), (3, 148, 170), (4, 180, 96), (5, 218, 92), (6, 292, 92), (7, 398, 106), (8, 466, 262)):
        s.circle(x, y, 12, BLUE, '#ffffff'), s.text(x, y + 5, str(n), size=14, color='#ffffff', weight='700')
    for i, t in enumerate(('two lips', 'lip and teeth', 'tongue and teeth', 'the ridge', 'behind the ridge', 'hard roof', 'soft roof', 'throat')):
        s.text(530, 40 + 36 * i, f'{i + 1}. {t}', size=15.5, anchor='start', weight='600')
    save(s, 'snd-mouth')
    cards('snd-ex1', 'Describing b and s', [('/b/', 'voiced + bilabial + plosive'), ('/s/', 'voiceless + alveolar + fricative')], cols=2, w=280, h=74, size=16)
    clap = {'goat': ['goat'], 'table': ['ta', 'ble'], 'engineer': ['en', 'gi', 'neer'], 'electricity': ['e', 'lec', 'tri', 'ci', 'ty']}

    beats('snd-claps', 'Beats in words', [(w, b, None) for w, b in clap.items()])
    beats('snd-ex2', 'Stressed beats', [('teacher', ['teach', 'er'], 0), ('information', ['in', 'for', 'ma', 'tion'], 2), ('economic', ['e', 'co', 'nom', 'ic'], 2)])
    cards('snd-ex3', 'Pairs that are often swapped', [('think | tink', '/θ/ and /t/'), ('cup | cop', '/ʌ/ and /ɒ/'), ('ship | sheep', '/ɪ/ and /iː/'), ('bird | bed', '/ɜː/ and /e/')], w=150, h=88, size=15)


def wordform():
    K.OUT, f = ENG, 'english-writing/23-'
    for whole, ps in (('unbreakable', 'un break able'), ('disagreement', 'dis agree ment'), ('unemployment', 'un employ ment'), ('unhelpful', 'un help ful'), ('misspell', 'mis spell'), ('disappear', 'dis appear')):
        assert ps.replace(' ', '') == whole
    assert 'smoke'[:2] + 'fog'[1:] == 'smog' and 'breakfast'[:2] + 'lunch'[1:] == 'brunch' and 'motor'[:2] + 'hotel'[2:] == 'motel' and 'examination'.startswith('exam') and 'laboratory'.startswith('lab') and 'advertisement'.startswith('advert')
    said(f, '*mis* + *spell* = *misspell*', '*dis* + *appear* = *disappear*', 'eight ways')
    pieces('wrd-break', 'Unbreakable', [('unbreakable', [('un-', 'not'), ('break', 'break'), ('-able', 'can be')])])
    s = Svg(660, 170, 'A train of pieces')
    for x, c, h, t in ((30, ORANGE, 'un-', 'prefix'), (240, BLUE, 'happi', 'root: the engine'), (450, GREEN, '-ness', 'suffix')):
        box(s, x, 34 if c == BLUE else 48, 180, 84 if c == BLUE else 70, t, c, 15, h), [s.circle(x + d, 130, 13, INK) for d in (40, 140)]
    s.line(210, 100, 240, 100, INK, 5), s.line(420, 100, 450, 100, INK, 5), s.line(10, 146, 650, 146, GREY, 4), save(s, 'wrd-train')
    s = Svg(600, 230, 'Words from use')
    box(s, 230, 86, 140, 56, '', BLUE, 20, 'use')
    for x, y, h, t, c in ((20, 14, 'useful', 'adjective', GREEN), (420, 14, 'useless', 'adjective', RED), (20, 158, 'user', 'noun: a person', ORANGE), (420, 158, 'misuse', 'use wrongly', PURPLE)):
        box(s, x, y, 160, 58, t, c, 14, h), arrow(s, 230 if x < 200 else 370, 100 if y < 90 else 130, 184 if x < 200 else 416, 48 if y < 90 else 182, c)
    save(s, 'wrd-use')
    two('wrd-inflect', 'Inflection and derivation', ('Inflection: one word', 'walk, walks, walked, walking', BLUE, None), ('Derivation: a new word', 'walk (verb) → walker (a person)', GREEN, None), h=86)
    pieces('wrd-ex1', 'Two words taken apart', [('disagreement', [('dis-', 'not'), ('agree', 'root, a verb'), ('-ment', 'makes a noun')]), ('irresponsibility', [('ir-', 'not'), ('responsible', 'an adjective'), ('-ity', 'makes a noun')])])
    s = Svg(690, 176, 'One root, four jobs')
    for i, r in enumerate((('noun', 'verb', 'adjective', 'adverb'), ('success', 'succeed', 'successful', 'successfully'), ('beauty', 'beautify', 'beautiful', 'beautifully'), ('decision', 'decide', 'decisive', 'decisively'))):
        for j, w in enumerate(r):
            x, y = 8 + 170 * j, 8 + 41 * i
            s.rect(x, y, 164, 36, C5[j] if i == 0 else TINT[C5[j]], C5[j]), s.text(x + 82, y + 24, w, size=15.5, color='#ffffff' if i == 0 else INK, weight='700' if i == 0 else 'normal')
    save(s, 'wrd-ex2')
    pieces('wrd-compound', 'Compounds', [('toothbrush', [('tooth', 'whole word'), ('brush', 'whole word')]), ('blackboard', [('black', 'whole word'), ('board', 'whole word')])])
    s = Svg(600, 200, 'Water as a noun and a verb')
    s.path('M 90 40 L 104 136 L 166 136 L 180 40', INK, 3.5), s.path('M 95 74 L 104 134 L 166 134 L 175 74 Z', BLUE, 1, '#93c5fd'), s.path('M 380 70 L 380 130 L 460 130 L 460 70 Z', INK, 3, '#86efac'), s.path('M 380 116 L 336 74', INK, 9), s.path('M 460 80 Q 500 100 460 122', INK, 6)
    [s.line(330 - 9 * i, 82 + 4 * i, 322 - 9 * i, 112 + 4 * i, BLUE, 3) for i in range(3)]
    s.path('M 306 150 L 306 128 M 306 138 Q 290 130 288 120 M 306 138 Q 320 130 324 124', GREEN, 4), s.text(135, 176, 'noun: a glass of water', size=16, color=BLUE, weight='700'), s.text(410, 176, 'verb: water the plants', size=16, color=GREEN, weight='700'), save(s, 'wrd-convert')
    cards('wrd-blend', 'Three blends', [('SMoke + fOG', 'smog'), ('BReakfast + lUNCH', 'brunch'), ('MOtor + hoTEL', 'motel')], cols=3, w=210, h=70, size=16)
    columns('wrd-borrow', 'First letters and borrowed words', [('First letters', BLUE, ['UNESCO: said as a word', 'NAFDAC: said as a word', 'ATM: said letter by letter']), ('Borrowed', ORANGE, ['algebra: Arabic', 'piano: Italian', 'safari: Swahili'])], W=620)
    cards('wrd-eight', 'Eight ways to make a word', [('1. Prefix', 're + write'), ('2. Suffix', 'teach + er'), ('3. Compound', 'tooth + brush'), ('4. Conversion', 'to google'), ('5. Clipping', 'exam'), ('6. Blend', 'smog'), ('7. Acronym', 'UNESCO'), ('8. Borrowing', 'algebra')], w=150, h=70, size=15)
    links('wrd-ex3', 'Which way was it made', [('rebuild', 'affixation', BLUE), ('football', 'compounding', GREEN), ('advert', 'clipping', ORANGE), ('email', 'blending', PURPLE), ('to text', 'conversion', RED)], w1=160, w2=200, h=38, size=16)
    pieces('wrd-ex4', 'Autobiographical', [('auto|biographical', [('auto', 'self'), ('bio', 'life'), ('graph', 'write'), ('-ical', 'adjective')])], w=112)


def modality():
    K.OUT, f = ENG, 'english-writing/24-'
    nine = 'can could may might will would shall should must'.split()
    said(f, 'Can, could, may, might, will, would, shall, should, must', *(f'**{m}' for m in ('can', 'could', 'must', 'should', 'shall')))
    assert len(nine) == 9
    s = Svg(640, 200, 'Who is calling')
    s.rect(24, 24, 84, 152, INK), s.rect(32, 40, 68, 110, '#dbeafe'), s.circle(66, 163, 6, '#ffffff'), s.text(66, 98, 'ring!', size=17, weight='700')
    for i, (t, w, c) in enumerate((('It might be Mum.', 190, ORANGE), ('It must be Mum.', 330, BLUE), ('It is Mum.', 440, GREEN))):
        s.rect(150, 24 + 54 * i, w, 42, c), s.text(162, 51 + 54 * i, t, size=17, color='#ffffff', weight='700', anchor='start')
    s.text(162, 194, 'a longer bar means more sure', size=14, color=GREY, anchor='start'), save(s, 'mod-phone')
    cards('mod-nine', 'The nine modal verbs', [('can | could', ''), ('may | might', ''), ('will | would', ''), ('shall | should', ''), ('must', '')], cols=5, w=118, h=66, size=17)
    s = Svg(680, 170, 'The pattern of a modal')
    for i, (h, t) in enumerate((('subject', 'she'), ('modal', 'can'), ('plain verb', 'swim'))):
        box(s, 60 + 196 * i, 12, 168, 64, t, C5[i], 17, h)
        if i:
            s.text(46 + 196 * i, 51, '+', size=20, weight='700')
    for i, t in enumerate(('she can swims', 'she can to swim', 'she cans swim')):
        tick(s, 40 + 218 * i, 128, False), s.text(60 + 218 * i, 134, t, size=16, color=RED, anchor='start')
    save(s, 'mod-rules')
    K.timeline('mod-able', 'Ability in time', [('past', 'At six, she could read.', ORANGE), ('now', 'She can read.', BLUE), ('future', 'She will be able to read.', GREEN)], W=620, H=190)
    s = Svg(620, 200, 'Three steps of politeness')
    for i, (w, t) in enumerate((('Can I…?', 'friendly'), ('Could I…?', 'more polite'), ('May I…?', 'formal'))):
        h = 56 + 46 * i
        s.rect(30 + 190 * i, 190 - h, 180, h, C5[i]), s.text(120 + 190 * i, 216 - h, w, size=18, color='#ffffff', weight='700'), s.text(120 + 190 * i, 238 - h, t, size=15, color='#ffffff')
    save(s, 'mod-polite')
    two('mod-trap', 'Forbidden or not necessary', ('You must not swim here.', 'Forbidden. There are crocodiles.', RED, None), ("You don't have to swim here.", 'Not necessary, but you may. There is a bridge.', GREEN, None), h=92)
    s = Svg(560, 260, 'The ladder of certainty')
    s.line(60, 14, 60, 250, INK, 5), s.line(170, 14, 170, 250, INK, 5)
    for i, (w, t, c) in enumerate((('must', "I'm almost sure it's true", GREEN), ('will', 'I say it will happen', GREEN), ('should', 'I expect it', BLUE), ('may', 'perhaps', ORANGE), ('might, could', 'perhaps, less sure', ORANGE), ("can't", "I'm almost sure it's false", RED))):
        y = 34 + 39 * i
        s.line(60, y + 12, 170, y + 12, INK, 4), s.text(115, y + 4, w, size=16, color=c, weight='700'), s.text(196, y + 8, t, size=16, anchor='start')
    save(s, 'mod-ladder')
    s = Svg(640, 170, 'Two meanings of must')
    box(s, 250, 14, 140, 48, '', INK, 20, 'must'), arrow(s, 270, 66, 180, 96, BLUE), arrow(s, 370, 66, 460, 96, ORANGE)
    box(s, 20, 100, 285, 60, 'You must be home by nine.', BLUE, 15, 'A rule: deontic'), box(s, 335, 100, 285, 60, 'You must be tired.', ORANGE, 15, 'A guess: epistemic'), save(s, 'mod-two')
    links('mod-ex1', 'What each modal signals', [('You may leave now.', 'permission', BLUE), ('It may rain.', 'possibility', ORANGE), ('Bola can speak Hausa.', 'ability', GREEN), ('You should sleep more.', 'advice', PURPLE)], w1=250, w2=160, h=38, size=15.5)
    s = Svg(660, 214, 'From an order to a request')
    for i, (t, c) in enumerate((('Send me my result.', RED), ('Can you send me my result?', ORANGE), ('Could you please send me my result?', GREEN), ('Would you be able to send me my result?', BLUE))):
        box(s, 10 + 40 * i, 10 + 50 * i, 430, 42, t, c, 15.5)
    s.text(462, 36, 'an order', size=15, color=RED, anchor='start', weight='700'), s.text(536, 136, 'good for email', size=15, color=GREEN, anchor='start', weight='700'), save(s, 'mod-ex2')
    pieces('mod-past', 'Modals about the past', [('they', [('modal', 'must'), ('have', 'have'), ('participle', 'gone')])], note='They must have gone. Never "must of".')
    s = Svg(680, 206, 'The empty pot')
    s.path('M 40 110 L 52 170 L 138 170 L 150 110 Z', INK, 3, '#94a3b8'), s.line(28, 110, 162, 110, INK, 5), s.text(95, 194, 'empty', size=15), person(s, 230, 176, 1.25, ORANGE, 1), [s.circle(x, y, 2.6, '#ffffff', INK) for x, y in ((222, 91), (230, 94), (238, 91), (244, 104))]
    for i, (t, c) in enumerate((('He must have eaten it.', GREEN), ("She can't have eaten it.", RED), ('I should have hidden it.', BLUE))):
        box(s, 310, 20 + 58 * i, 340, 46, '', c, 16, t)
    save(s, 'mod-ex3')


def page(s, x, y, w, h):
    s.rect(x, y, w, h, '#ffffff', INK, 1.8)


def essays():
    K.OUT, f = ENG, 'english-writing/27-'
    t = open(glob.glob(f + '*.md')[0]).read()
    passage = re.search(r'\*(Plastic waste.*?)\*', t, re.S)[1]
    assert len(passage.split()) == 45 and 30 - 5 - 3 == 22 and 45 - 5 - 3 == 37
    notes = t.split('> **City floods**')[1].split('\n\n')[0]
    n = 2 + len(re.findall(r"[A-Za-z.]*[a-z]", notes))
    assert 18 <= n <= 25, n
    said(f, '\\mathbf{22}', 'Forty-five words became about twenty')
    s = Svg(640, 190, 'From a page to a card')
    page(s, 20, 14, 130, 160), [s.line(34, 32 + 13 * i, 136 - (i % 3) * 14, 32 + 13 * i, GREY, 3) for i in range(11)], arrow(s, 160, 94, 226, 94, INK, 3), person(s, 290, 176, 1.55, BLUE), arrow(s, 350, 94, 416, 94, INK, 3)
    box(s, 426, 44, 200, 100, '• cause → effect|• two reasons|• source, p. 12', GREEN, 15), s.text(85, 188, '', size=10), save(s, 'ess-notes')
    chain('ess-steps', 'Five steps', [('Ask', 'what do I need?'), ('Skim', 'headings, first, last'), ('Read', 'one section'), ('Close and write', 'your own words'), ('Check', 'add the source')], W=780, h=88)
    bars('ess-speed', 'Speech is faster than the hand', [('speech', 150, BLUE, 'about 150 words a minute'), ('handwriting', 25, ORANGE, 'about 25')], left=110, top=230)
    s = Svg(720, 220, 'Four layouts')
    for i, h in enumerate(('Outline', 'Mind map', 'Table', 'Cornell')):
        x = 12 + 178 * i
        page(s, x, 34, 162, 172), s.text(x + 81, 24, h, size=16, color=C5[i], weight='700')
    for i, d in enumerate((0, 20, 20, 0, 20, 20)):
        s.circle(28 + d, 58 + 25 * i, 4, BLUE), s.line(40 + d, 58 + 25 * i, 150, 58 + 25 * i, BLUE if not d else GREY, 4)
    for a, b in ((214, 66), (330, 66), (212, 176), (332, 176)):
        s.line(271, 120, a, b, GREEN, 3), s.circle(a, b, 14, TINT[GREEN], GREEN)
    s.circle(271, 120, 22, GREEN)
    [s.line(368, y, 530, y, ORANGE, 2) for y in (72, 116, 160)], [s.line(x, 34, x, 206, ORANGE, 2) for x in (422, 476)]
    s.line(594, 34, 594, 162, PURPLE, 2.5), s.line(546, 162, 708, 162, PURPLE, 2.5), words(s, 570, 98, 'Q?', 40, 16, PURPLE, '700'), words(s, 651, 98, 'notes', 90, 16), words(s, 627, 184, 'summary', 140, 15), save(s, 'ess-layouts')
    s = Svg(720, 230, 'A passage and its notes')
    page(s, 12, 14, 260, 200), words(s, 142, 114, passage, 236, 13.5), arrow(s, 280, 114, 326, 114, INK, 3)
    for i, (a, b, c) in enumerate((('plastic', 'blocked drains', ORANGE), ('rain + blocked drains', 'floods', BLUE), ('floods', 'damage, disease', RED), ('best cure', 'less plastic', GREEN))):
        box(s, 336, 14 + 51 * i, 180, 42, a, c, 14.5), arrow(s, 520, 35 + 51 * i, 552, 35 + 51 * i, c, 2.4), box(s, 556, 14 + 51 * i, 150, 42, b, c, 14.5)
    save(s, 'ess-ex1')
    s = Svg(620, 220, 'A heap and a house')
    for x, y, c in ((40, 150, BLUE), (100, 156, GREEN), (160, 148, ORANGE), (66, 112, RED), (128, 108, PURPLE), (214, 156, BLUE)):
        s.add(f'<rect x="{x}" y="{y}" width="52" height="32" fill="{c}" stroke="{INK}" transform="rotate({(x * 7) % 34 - 17} {x + 26} {y + 16})"/>')
    s.path('M 366 74 L 470 16 L 574 74 Z', INK, 2, BLUE), s.text(470, 60, 'introduction', size=14, color='#ffffff', weight='700')
    [(s.rect(384, 78 + 32 * i, 172, 28, c), s.text(470, 97 + 32 * i, f'body {i + 1}', size=14, color='#ffffff', weight='700')) for i, c in enumerate((GREEN, ORANGE, PURPLE))], s.rect(366, 176, 208, 28, RED), s.text(470, 195, 'conclusion', size=14, color='#ffffff', weight='700'), s.text(140, 212, 'a list of facts', size=15), arrow(s, 290, 130, 350, 130, INK, 3), save(s, 'ess-house')
    cards('ess-four', 'Four kinds of essay', [('Narrative', 'tells a story'), ('Descriptive', 'paints a picture'), ('Expository', 'explains'), ('Argumentative', 'takes a side')], w=160, h=72, size=15)
    s = Svg(620, 208, 'The four layers of a paragraph')
    for i, (h, t) in enumerate((('Point', 'Bus lanes save time.'), ('Evidence', 'A 60-minute trip takes 35.'), ('Explanation', "The bus doesn't wait behind cars."), ('Link', 'Time is not the only thing it saves.'))):
        s.rect(12, 10 + 48 * i, 150, 42, C5[i]), s.text(87, 37 + 48 * i, h, size=17, color='#ffffff', weight='700'), box(s, 168, 10 + 48 * i, 436, 42, t, C5[i], 15.5)
    save(s, 'ess-peel')
    s = Svg(720, 260, 'The plan of an essay')
    box(s, 130, 10, 460, 54, 'Every student should learn basic coding', BLUE, 15, 'Thesis')
    for i, (h, t, c) in enumerate((('Body 1', 'clear thinking', GREEN), ('Body 2', 'saves time', GREEN), ('Body 3', 'opens jobs', GREEN), ('Other side', '"not everyone will code", and the answer', ORANGE))):
        x = 10 + 178 * i
        arrow(s, 360, 66, x + 83, 98, INK, 1.8), box(s, x, 102, 166, 84, t, c, 14, h)
    box(s, 130, 206, 460, 44, 'back to the thesis, and one next step', RED, 14), save(s, 'ess-ex2')
    s = Svg(560, 250, 'Two funnels')
    s.path('M 60 14 L 500 14 L 360 98 L 200 98 Z', BLUE, 2, TINT[BLUE]), s.path('M 200 152 L 360 152 L 500 236 L 60 236 Z', RED, 2, TINT[RED])
    s.text(280, 40, 'Introduction: the wide topic', size=16, weight='700'), s.text(280, 84, 'thesis', size=16, color=BLUE, weight='700'), s.text(280, 131, 'body', size=17, color=GREEN, weight='700'), s.text(280, 178, 'thesis again', size=16, color=RED, weight='700'), s.text(280, 222, 'Conclusion: why it matters', size=16, weight='700'), save(s, 'ess-ex3')
    strip('ess-time', 'Thirty minutes', [('plan', 5, ORANGE), ('write', 22, BLUE), ('check', 3, GREEN)], 'minutes')


def ict():
    K.OUT, f = ENG, 'english-writing/32-'
    assert 120 - 4 * 25 == 20 == 4 * 5 and 150 - 4 * 30 == 30
    said(f, '\\mathbf{20}', '$4 \\times 5 = 20$')
    s = Svg(660, 170, 'Four tools of ICT')
    s.rect(30, 56, 110, 66, '#a16207', INK), s.circle(62, 90, 20, '#fde68a', INK), s.path('M 40 56 L 90 20', INK, 3), s.rect(94, 72, 36, 12, '#ffffff', INK)
    s.rect(190, 30, 130, 88, INK), s.rect(200, 40, 110, 68, '#93c5fd'), s.path('M 255 118 L 230 128 M 255 118 L 280 128', INK, 4), s.rect(376, 34, 116, 74, INK), s.rect(384, 42, 100, 58, '#bbf7d0'), s.path('M 362 124 L 506 124 L 494 110 L 374 110 Z', INK, 2, '#94a3b8'), s.rect(560, 26, 56, 100, INK), s.rect(566, 36, 44, 74, '#fecaca')
    [s.text(x, 152, t, size=16, weight='700') for x, t in ((85, 'radio'), (255, 'television'), (434, 'computer'), (588, 'phone'))], save(s, 'ict-what')
    s = Svg(560, 220, 'The four language skills')
    [s.text(x, 26, t, size=16, color=GREY, weight='700') for x, t in ((225, 'by ear and mouth'), (445, 'on paper or screen'))]
    for j, (r, a, b, c) in enumerate((('In:|receptive', 'Listening', 'Reading', BLUE), ('Out:|productive', 'Speaking', 'Writing', GREEN))):
        words(s, 58, 78 + 88 * j, r, 110, 15, c, '700'), box(s, 120, 40 + 88 * j, 210, 78, '', c, 19, a), box(s, 340, 40 + 88 * j, 210, 78, '', c, 19, b)
    save(s, 'ict-skills')
    s = Svg(640, 200, 'Together or at your own time')
    person(s, 70, 150, .9, BLUE), person(s, 150, 150, .9, GREEN, 1), person(s, 230, 150, .9, ORANGE, 2), s.text(150, 40, '8:00 pm for all', size=17, color=BLUE, weight='700'), s.text(150, 184, 'Synchronous: a live class', size=16, weight='700')
    for x, c, t, k in ((410, BLUE, '6 am', 0), (490, GREEN, '1 pm', 1), (570, ORANGE, '11 pm', 2)):
        person(s, x, 150, .9, c, k), s.text(x, 48, t, size=16, color=c, weight='700')
    s.line(320, 20, 320, 180, GREY, 2, '6 5'), s.text(490, 184, 'Asynchronous: a recording', size=16, weight='700'), save(s, 'ict-sync')
    columns('ict-balance', 'The good and the bad', [('Good', GREEN, ['any time, any place', 'real speakers to hear', 'private, quick feedback']), ('Bad', RED, ['cost of data and power', 'distraction', 'wrong feedback, less talk'])], W=620)
    s = Svg(560, 130, 'What the checker lets through')
    for i, (t, bad) in enumerate((('I', 0), ('will', 0), ('meat', 1), ('you', 0), ('their.', 1))):
        x = 16 + 106 * i
        box(s, x, 16, 98, 46, '', RED if bad else GREY, 18, t)
        if bad:
            s.text(x + 49, 86, 'meet' if t == 'meat' else 'there', size=17, color=GREEN, weight='700')
    s.text(280, 116, 'Every word exists, so the simple checker is happy.', size=15, color=GREY, weight='600'), save(s, 'ict-check')
    links('ict-ex1', 'Four mistakes', [('Their are…', 'There: missed', RED), ('to many cars', 'too: missed', RED), ('there drivers', 'their: missed', RED), ('dont', "don't: found", GREEN)], w1=170, w2=180, h=38, size=16)
    two('ict-ai', 'Two ways to ask', ('It works, you watch', '"Write my essay." The tool gets the practice.', RED, False), ('You work, it coaches', '"Name my three commonest mistakes." You get the practice.', GREEN, True), h=104)
    chain('ict-ex2', 'Need, limits, tools', [('Need', 'speaking'), ('Limits', 'cheap phone, little data'), ('Tools', 'recorder, offline dictionary, one call a week')], W=680, h=92)
    strip('ict-ex3', 'Two hours a week', [('listening', 25, BLUE), ('speaking', 25, GREEN), ('reading', 25, ORANGE), ('writing', 25, PURPLE), ('words', 20, RED)], 'minutes')


def gaps():
    """The kinds of sentence in lesson 03, and scanning in lesson 16."""
    K.OUT = ENG
    cards('sty-purpose', 'Four kinds of sentence by purpose', [('Statement .', 'The tap is broken.'), ('Question ?', 'Is the tap broken?'), ('Command . or !', 'Fix the tap.'), ('Exclamation !', 'What a noisy tap it is!')], w=165, h=74, size=15)
    s = Svg(700, 232, 'Four kinds of sentence by structure')
    for i, (h, cl) in enumerate((('Simple', ['The tap is broken']), ('Compound', ['The tap is broken', 'so', 'we carry buckets']), ('Complex', ['Because', 'the tap is broken', 'we carry buckets']), ('Mixed', ['Because', 'the tap is broken', 'we carry buckets', 'and', 'we are tired']))):
        y, x = 10 + 55 * i, 122
        s.text(10, y + 28, h, size=16, color=C5[i], weight='700', anchor='start')
        dep = False
        for c in cl:
            if ' ' in c:
                w = 138 if i == 3 else 168
                box(s, x, y, w, 42, c, ORANGE if dep else BLUE, 13.5)
                dep = False
            else:
                w = 62
                words(s, x + w / 2, y + 21, c, 64, 14, INK, '700')
                dep = c == 'Because'
            x += w + 8
    save(s, 'sty-structure')
    s = Svg(640, 200, 'Skimming and scanning')
    for x, c, t in ((20, BLUE, 'Skim: what is it about?'), (350, ORANGE, 'Scan: what time is the exam?')):
        page(s, x, 12, 270, 150), [s.line(x + 16, 32 + 14 * i, x + 250 - (i % 3) * 18, 32 + 14 * i, '#cbd5e1', 5) for i in range(9)], s.text(x + 135, 186, t, size=16, color=c, weight='700')
    [s.line(36, y, 260, y, BLUE, 6) for y in (32, 144)], s.path('M 60 44 Q 290 74 90 100 Q 40 118 200 136', BLUE, 2.6, dash='7 5')
    s.rect(470, 78, 74, 22, '#ffedd5', ORANGE, 2), s.text(507, 94, '9:30 am', size=14, weight='700'), s.add(f'<circle cx="507" cy="89" r="44" fill="none" stroke="{ORANGE}" stroke-width="4"/>'), s.path('M 538 120 L 566 150', ORANGE, 8), save(s, 'scan-skim')


if __name__ == '__main__':
    for fn in (ethics, sounds, wordform, modality, essays, ict, gaps):
        fn()
    want = {os.path.basename(p) for g in ('engineers-in-society/11-*.md', *(f'english-writing/{n}-*.md' for n in ('03', '16', 22, 23, 24, 27, 32))) for q in glob.glob(g) for p in re.findall(r'images/[\w-]+\.svg', open(q).read())}
    miss = [p for p in want if not (os.path.exists(f'{SOC}/{p}') or os.path.exists(f'{ENG}/{p}'))]
    assert not miss, miss
    print(f'use of English: every count holds, {FOUND} texts found, {len(want)} pictures in the lessons')
