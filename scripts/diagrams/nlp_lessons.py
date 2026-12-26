"""Check the numbers in the natural language processing lessons, then draw their pictures. No numpy.

    python3 scripts/diagrams/nlp_lessons.py

Lessons: natural-language-processing/02 to 05 (tokenisation; stop words, stemming and lemmatisation; tagging 1 and 2).
The same algorithms the lessons teach (byte-pair encoding, Porter step 1, the most-frequent-tag tagger, Viterbi) are run here,
and Viterbi is checked against trying every row. The programs printed in the lessons are NOT run by this script.
Output: natural-language-processing/images/nlp-*.svg. Run from the vault root.
"""
import glob
import re
from collections import Counter
from itertools import groupby, product
from math import prod

from calculus_117 import arrow
from mechanics_kit import BLUE, GREEN, GREY, INK, ORANGE, RED, SAND, SKY, WOOD, Pic, Plot

SUBJECT = 'natural-language-processing'
OUT = SUBJECT + '/images'
MINT, ROSE, WHITE, LILAC = '#dcfce7', '#fee2e2', '#ffffff', '#ede9fe'


def near(a, b, tol=1e-9):
    assert abs(a - b) <= tol * max(1, abs(b)), (a, b)


# ------------------------------------------------------------------ the algorithms
def tokens(text, lower=True):
    """The three rules of lesson 02."""
    return re.findall(r"\w+|[^\w\s]", text.lower() if lower else text)


def join(sym, pair):
    out, i = [], 0
    while i < len(sym):
        if tuple(sym[i:i + 2]) == pair:
            out.append(sym[i] + sym[i + 1])
            i += 2
        else:
            out.append(sym[i])
            i += 1
    return out


def count_pairs(split, words):
    c = Counter()
    for w, n in words.items():
        for p in zip(split[w], split[w][1:]):
            c[p] += n
    return c


def learn(words, k):
    split, log = {w: [*w, '_'] for w in words}, []
    for _ in range(k):
        c = count_pairs(split, words)
        top = max(c.values())
        pair = next(p for p in c if c[p] == top)
        split = {w: join(v, pair) for w, v in split.items()}
        log.append((pair, top, dict(split)))
    return log


def cut(word, merges):
    path = [[*word, '_']]
    for p in merges:
        path.append(join(path[-1], p))
    return path


def shape(w):
    out = ''
    for i, c in enumerate(w):
        out += 'V' if c in 'aeiou' or (c == 'y' and i and out[i - 1] == 'C') else 'C'
    return out


def squeeze(w):
    return ''.join(k for k, _ in groupby(shape(w)))


def measure(w):
    return squeeze(w).count('VC')


def step1a(w):
    for a, b in (('sses', 'ss'), ('ies', 'i'), ('ss', 'ss'), ('s', '')):
        if w.endswith(a):
            return w[:len(w) - len(a)] + b
    return w


def step1b(w):
    if w.endswith('eed'):
        return w[:-1] if measure(w[:-3]) > 0 else w
    for a in ('ed', 'ing'):
        if w.endswith(a):
            r = w[:-len(a)]
            if 'V' not in shape(r):
                return w
            if r[-2:] in ('at', 'bl', 'iz'):
                return r + 'e'
            if len(r) > 1 and r[-1] == r[-2] and shape(r)[-1] == 'C' and r[-1] not in 'lsz':
                return r[:-1]
            if measure(r) == 1 and shape(r)[-3:] == 'CVC' and r[-1] not in 'wxy':
                return r + 'e'
            return r
    return w


def stem(w):
    w = step1b(step1a(w))
    return w[:-1] + 'i' if w[-1] == 'y' and 'V' in shape(w[:-1]) else w


STEP = {'start': dict(D=.5, N=.3, V=.2), 'D': dict(D=0, N=.8, V=0), 'N': dict(D=.1, N=.2, V=.5), 'V': dict(D=.5, N=.3, V=.1)}
EMIT = {'D': dict(the=.5), 'N': dict(water=.2, plants=.1, boys=.1), 'V': dict(water=.1, plants=.05)}


def score(words, tags):
    return prod(STEP[a][b] * EMIT[b].get(w, 0) for a, b, w in zip(['start', *tags], tags, words))


def viterbi(words):
    """The grid (one dict of tag -> score for each word), the back pointers, and the best row."""
    grid, back = [], []
    for i, w in enumerate(words):
        old = grid[-1] if i else {'start': 1}
        g, b = {}, {}
        for t in 'DNV':
            b[t] = max(old, key=lambda o: old[o] * STEP[o][t])
            g[t] = old[b[t]] * STEP[b[t]][t] * EMIT[t].get(w, 0)
        grid.append(g), back.append(b)
    row = [max(grid[-1], key=grid[-1].get)]
    for b in reversed(back[1:]):
        row.append(b[row[-1]])
    return grid, back, row[::-1]


MSG = 'Abeg, how much is 2 plates of jollof?'
RICE = 'Rice is sweet, but jollof rice is sweeter.'
BUS = 'The bus left the park. The driver slept.'
ORDER = 'i want ofada rice and fried fish please'.split()
KNOWN = {'i', 'want', 'jollof', 'rice', 'and', 'fish', 'please'}
CORPUS = dict(cook=4, cooked=3, looked=2)
LOG = learn(CORPUS, 5)
MERGES = [p for p, _, _ in LOG]
STOP = {'the', 'at', 'is', 'not', 'and'}
BUKKA = 'the rice at the bukka is not bad and the stew is good'.split()
COUNTS = {'the': dict(DET=50), 'cook': dict(VERB=12, NOUN=8), 'can': dict(AUX=30, NOUN=10), 'wash': dict(VERB=9, NOUN=1)}
SENT, GOLD = 'the cook can wash the can'.split(), 'DET NOUN AUX VERB DET NOUN'.split()
OURS = [max(COUNTS[w], key=COUNTS[w].get) for w in SENT]
TRAIN = [('the cook tastes the fish', 'DNVDN'), ('cook the fish', 'VDN'), ('the boys cook rice', 'DNVN'), ('the boys fish', 'DNV')]


def check():
    T = {k: open(glob.glob(f'{SUBJECT}/{k:02d}-*.md')[0], encoding='utf-8').read() for k in (2, 3, 4, 5)}

    def says(k, *xs):
        for x in xs:
            assert x in T[k], (k, x)
    # 02
    assert len(MSG) == 37 and len(tokens(MSG)) == 10
    t = tokens(RICE)
    assert (len(t), len(set(t))) == (10, 8)
    assert [(len(tokens(BUS, lo)), len(set(tokens(BUS, lo)))) for lo in (False, True)] == [(10, 8), (10, 7)]
    assert [w for w in ORDER if w not in KNOWN] == ['ofada', 'fried'] and len(ORDER) == 8
    c = count_pairs({w: [*w, '_'] for w in CORPUS}, CORPUS)
    assert [c[tuple(p)] for p in ('co', 'oo', 'ok', 'k_', 'ke', 'ed', 'd_', 'lo')] == [7, 9, 9, 4, 5, 5, 5, 2] and len(c) == 8
    says(2, '| Count | 7 | **9** | 9 | 4 | 5 | 5 | 5 | 2 |')
    for i, (p, n, sp) in enumerate(LOG, 1):
        says(2, f"| {i} | {p[0]} + {p[1]} | {n} | " + ' | '.join(' '.join(sp[w]) for w in CORPUS) + ' |', f'{i} {p[0]} + {p[1]} {n}\n')
    path = cut('cooled', MERGES)
    says(2, '| start | | c o o l e d _ |', *(f"| {i}. {p[0]} + {p[1]} | {'yes' if path[i] != path[i - 1] else 'no'} | {'**' * (i == 5)}{' '.join(path[i])}{'**' * (i == 5)} |" for i, p in enumerate(MERGES, 1)))
    says(2, str(path[-1]), str(cut('locked', MERGES)[-1]))
    assert len(path[-1]) == 4 and len(cut('locked', MERGES)[-1]) == 5
    assert len({x for w in CORPUS for x in [*w, '_']}) == 7 and len('unfollowable') == 12
    t = tokens('Come and eat. Come and dance!')
    assert (len(t), len(set(t))) == (8, 6)
    assert count_pairs({w: [*w, '_'] for w in ('hat', 'chat', 'hot')}, dict(hat=6, chat=5, hot=2))['h', 'a'] == 11
    assert cut('doing', [('i', 'n'), ('in', 'g'), ('ing', '_'), ('s', 'ing_')])[-1] == ['d', 'o', 'ing_']
    # 03
    kept = [w for w in BUKKA if w not in STOP]
    assert len(BUKKA) == 13 and kept == 'rice bukka bad stew good'.split() and round(800 / 13, 1) == 61.5
    for w, b in dict(dresses='dress', berries='berri', plates='plate').items():
        says(3, f'| {w} → {b} |')
        assert step1a(w) == b
    assert step1a('class') == 'class'
    assert [(squeeze(w), measure(w)) for w in ('fry', 'plate', 'tomatoes', 'kitchen', 'market')] == [('CV', 0), ('CVCV', 1), ('CVCVCVC', 3), ('CVCVC', 2), ('CVCVC', 2)]
    assert [' '.join(shape(w)) for w in ('fry', 'plate', 'tomatoes')] == ['C C V', 'C C V C V', 'C V C V C V V C']
    for w, b in zip('cooking planning baking sing'.split(), 'cook plan bake sing'.split()):
        assert stem(w) == b
    for w in 'dresses berries class plates cooking planning baking sing agreed berry fry'.split():
        says(3, f'{w} -> {stem(w)}\n')
    assert [stem(w) for w in ('creating', 'planned', 'hoping', 'stopped', 'berry')] == ['create', 'plan', 'hope', 'stop', 'berri']
    assert all(stem(w) == w for w in ('sing', 'king', 'ring', 'bring', 'yam', 'bake', 'go', 'went')) and shape('yam') == 'CVC' and shape('toy') == 'CVC'
    assert {stem(w) for w in 'cook cooks cooked cooking'.split()} == {'cook'} and 5 / 8 == .625
    assert [stem(w) for w in 'mice were running saw leaves'.split()] == 'mice were run saw leave'.split()
    g = 'the goat is in the yard eating a green leaf'.split()
    assert len(g) == 10 and sum(w in {'the', 'a', 'is', 'in'} for w in g) == 5
    # 04
    assert OURS == 'DET VERB AUX VERB DET AUX'.split() and sum(a == b for a, b in zip(OURS, GOLD)) == 4
    says(4, str(OURS), '| Tagger | ' + ' | '.join(OURS) + ' |', '| Gold | ' + ' | '.join(GOLD) + ' |')
    assert f'{.97 ** 20:.3f} {.92 ** 20:.3f} {.9 ** 5:.5f}' == '0.544 0.189 0.59049' and round(.92 * 500, 9) == 460
    # 05
    tag, step, em = Counter(), Counter(), Counter()
    for s, ts in TRAIN:
        says(5, f"| {s} | {' '.join(ts)} |")
        tag.update(ts), step.update(zip(ts, ts[1:])), em.update(zip(ts, s.split()))
    assert (tag['D'], tag['N'], tag['V'], step['N', 'V'], step['V', 'D'], em['N', 'fish'], step['D', 'N']) == (5, 6, 4, 3, 2, 2, 5)
    a = 'water the plants'.split()
    near(score(a, 'NDN'), .00024), near(score(a, 'VDN'), .0004)
    for s, want, best in ((a, 'VDN', .0004), ('boys water plants'.split(), 'NVN', .000045)):
        g, _, row = viterbi(s)
        assert ''.join(row) == want == ''.join(max(product('DNV', repeat=3), key=lambda r: score(s, r)))
        near(max(g[-1].values()), best), says(5, f"{' '.join(s)} -> {' '.join(want)} {best:.6f}")
    g = viterbi(a)[0]
    near(g[0]['N'], .06), near(g[0]['V'], .02), near(g[1]['D'], .005), near(g[2]['V'], 0)
    g = viterbi('boys water plants'.split())[0]
    for (i, t), v in {(0, 'N'): .03, (1, 'N'): .0012, (1, 'V'): .0015, (2, 'N'): .000045, (2, 'V'): .00003}.items():
        near(g[i][t], v)
    assert 3 ** 10 == 59049 and len(str(17 ** 20)) == 25 and 17 ** 2 * 20 == 5780
    near(.4 * .5 * .6 * .1, .012), near(max(.02 * .6, .03 * .1) * .2, .0024)
    assert all(sum(r.values()) <= 1 for r in [*STEP.values(), *EMIT.values()])
    # every picture a lesson shows is drawn, and every picture drawn is shown
    shown = {x for t in T.values() for x in re.findall(r'images/(nlp-[\w-]+)\.svg', t)}
    assert shown == {name(n) for n in SIZE}, shown ^ {name(n) for n in SIZE}


# ------------------------------------------------------------------ drawing
SIZE = {}


def name(n):
    return 'nlp-' + n.rstrip('_').replace('_', '-')


def pic(title, w=600, h=300):
    """Each function below draws the picture nlp-<its name>.svg."""
    def wrap(f):
        SIZE[f.__name__] = (f, title, w, h)
        return f
    return wrap


def box(s, x, y, w, h, t, fill=SKY, color=INK, size=14, edge=INK):
    """A box with its left top corner at (x, y). t is a text or a list of lines."""
    s.rect(x, y, w, h, fill, edge, 1.8)
    ls = t if isinstance(t, (list, tuple)) else [t]
    for j, u in enumerate(ls):
        s.t(x + w / 2, y + h / 2 + 5 + (size + 5) * (j - (len(ls) - 1) / 2), u, color, size)


def wide(t, size=14):
    return max(size * 1.9, len(t) * size * .62 + 14)


def row(s, y, items, fills=SKY, size=14, h=32, gap=7, x=None, edge=INK, colors=INK):
    """Boxes side by side, in the middle of the picture unless x is given. Gives back the middle of each box."""
    ws = [wide(t, size) for t in items]
    total = sum(ws) + gap * (len(ws) - 1)
    x = (s.w - total) / 2 if x is None else x
    assert x >= 4 and x + total <= s.w - 4, (s.title, x, total)
    mids = []
    for i, (t, w) in enumerate(zip(items, ws)):
        pick = lambda v: v if isinstance(v, str) else v[i]  # noqa: E731
        box(s, x, y, w, h, t, pick(fills), pick(colors), size, pick(edge))
        mids.append(x + w / 2)
        x += w + gap
    return mids


def cross(s, x, y, r=9, c=RED, w=3.5):
    s.line(x - r, y - r, x + r, y + r, c, w), s.line(x - r, y + r, x + r, y - r, c, w)


def tick(s, x, y, c=GREEN):
    s.path(f'M {x - 9} {y} L {x - 3} {y + 7} L {x + 10} {y - 9}', c, 3.6)


def fan(s, left, right, fill=MINT, x1=60, x2=400, top=20, h=34, gap=12, w=130):
    """Boxes on the left that all point to one box on the right."""
    mid = top + (len(left) * (h + gap) - gap) / 2
    for i, t in enumerate(left):
        y = top + i * (h + gap)
        box(s, x1, y, w, h, t), arrow(s, x1 + w + 4, y + h / 2, x2 - 6, mid + (i - (len(left) - 1) / 2) * 6, GREY, 2)
    box(s, x2, mid - 24, w, 48, right, fill, size=16)


def face(s, x, y, happy=True, r=24):
    s.ball(x, y, r, fill=WOOD if happy else ROSE)
    s.circle(x - 8, y - 6, 3, INK), s.circle(x + 8, y - 6, 3, INK)
    s.path(f'M {x - 10} {y + (7 if happy else 13)} Q {x} {y + (17 if happy else 3)} {x + 10} {y + (7 if happy else 13)}', INK, 2.4)


def person(s, x, y, fill=SKY):
    s.ball(x, y, 14, fill=WOOD), s.path(f'M {x - 20} {y + 48} Q {x} {y + 2} {x + 20} {y + 48} Z', INK, 2, fill)


# ------------------------------------------------------------------ 02
@pic('One row of characters becomes ten tokens', 600, 200)
def tokens_(s):
    s.t(300, 24, 'what the computer gets: 37 characters', GREY)
    for i, c in enumerate(MSG):
        s.rect(23 + i * 15, 36, 15, 26, WOOD if c == ' ' else WHITE, GREY, 1), s.text(30.5 + i * 15, 54, c, size=13)
    arrow(s, 300, 70, 300, 104, INK, 3), s.t(312, 92, 'cut', INK, 14, 'start')
    row(s, 116, tokens(MSG, False), [MINT if t.isalnum() else ROSE for t in tokens(MSG)], 13.5, gap=6), s.t(300, 180, '10 tokens: 8 words and 2 punctuation marks', GREEN)


@pic('Yam for the pot, text for the computer', 600, 260)
def yam(s):
    for x, head, a, b in ((105, 'too big', 'a whole sentence', 'never seen twice'), (300, 'good', 'words, or pieces', 'they still mean something'), (495, 'too small', 'single letters', 'mean nothing alone')):
        s.t(x, 24, head, GREEN if head == 'good' else RED, 16)
        s.path(f'M {x - 55} 90 L {x - 48} 165 Q {x} 182 {x + 48} 165 L {x + 55} 90', INK, 3, SAND), s.line(x - 66, 90, x + 66, 90, INK, 4)
        if head == 'too big':
            s.rect(x - 78, 50, 156, 32, '#b45309', INK, 2)
        for i in range(5 if head == 'good' else 0):
            s.rect(x - 38 + (i % 3) * 27, 104 + (i // 3) * 28, 22, 21, WHITE, '#b45309', 2.5)
        if head == 'too small':
            s.path(f'M {x - 46} 120 Q {x - 23} 108 {x} 120 T {x + 46} 120 L {x + 42} 158 Q {x} 170 {x - 42} 158 Z', '#b45309', 2, WHITE)
        s.t(x, 212, a), s.t(x, 233, b, GREY, 13)


@pic('Four notes, two kinds', 600, 210)
def wallet(s):
    s.rect(30, 50, 300, 130, '#b45309', INK, 2.5, .35)
    for i, (n, c) in enumerate((('₦200', MINT), ('₦200', MINT), ('₦200', MINT), ('₦500', LILAC))):
        box(s, 46 + i * 68, 70 + (i % 2) * 22, 62, 66, n, c)
    s.t(180, 34, '4 notes = 4 tokens', INK, 16), arrow(s, 345, 115, 395, 115, INK, 3)
    box(s, 420, 70, 62, 66, '₦200', MINT), box(s, 500, 70, 62, 66, '₦500', LILAC), s.t(490, 34, '2 kinds = 2 types', INK, 16)


@pic('Cutting at spaces, and cutting better', 600, 210)
def spaces(s):
    a, b = MSG.split(), tokens(MSG)
    s.t(300, 26, 'cut at the spaces only', RED), row(s, 40, a, [ROSE if not t.isalnum() else SKY for t in a], 13.5)
    s.t(300, 122, 'cut the punctuation off too, and make the letters small', GREEN), row(s, 136, b, [SKY if t.isalnum() else WOOD for t in b], 13.5, gap=6)
    s.t(300, 95, 'jollof? and jollof would be two different words', GREY, 13)


@pic('Where the knife goes', 600, 190)
def hard(s):
    for i, (t, parts, why) in enumerate((('₦1,500', ['₦', '1,500'], 'the comma stays'), ('Dr. Ada', ['Dr.', 'Ada'], 'the full stop stays'), ("don't", ['do', "n't"], 'two words were hiding'))):
        y = 18 + i * 56
        box(s, 30, y, 110, 36, t, WOOD), arrow(s, 148, y + 18, 200, y + 18, INK, 2.6), row(s, y, parts, MINT, h=36, x=215), s.t(395, y + 23, why, GREY, 14, 'start')


def paint(ts):
    """One colour for every type that appears more than once; the others stay white."""
    c, palette = Counter(ts), iter((WOOD, MINT, LILAC, ROSE))
    many = {t: next(palette) for t in dict.fromkeys(ts) if c[t] > 1}
    return [many.get(t, WHITE) for t in ts]


@pic('Ten tokens, eight types', 600, 190)
def ex21(s):
    t = tokens(RICE)
    s.t(300, 24, '10 tokens'), row(s, 36, t, paint(t)), arrow(s, 300, 76, 300, 102, INK, 2.6)
    u = list(dict.fromkeys(t))
    s.t(300, 170, '8 types: each different token once'), row(s, 112, u, [dict(zip(t, paint(t)))[x] for x in u])


@pic('The and the', 600, 190)
def ex22(s):
    for y, lo, lab in ((24, False, 'without lowercasing: 8 types'), (110, True, 'with lowercasing: 7 types')):
        t = tokens(BUS, lo)
        f = [ROSE if x == 'the' and not lo else p for x, p in zip(t, paint(t))]
        s.t(300, y, lab), row(s, y + 12, t, f, 13.5)


@pic('A word that is not in the vocabulary', 600, 220)
def oov(s):
    for i, (w, ok) in enumerate((('rice', 1), ('ofada', 0), ('fish', 1))):
        y = 24 + i * 60
        box(s, 30, y, 100, 38, w, SKY), arrow(s, 136, y + 19, 206, y + 19, INK, 2.4), arrow(s, 394, y + 19, 446, y + 19, GREEN if ok else RED, 2.8)
        box(s, 455, y, 110, 38, w if ok else '<UNK>', MINT if ok else ROSE)
    s.rect(212, 14, 176, 180, SAND, INK, 2), s.t(300, 40, 'vocabulary', GREY)
    for i, w in enumerate(('i, want', 'jollof, rice', 'and, fish', 'please')):
        s.t(300, 74 + i * 30, w)


@pic('Two of eight tokens are lost', 600, 170)
def ex23(s):
    s.t(300, 22, 'what the customer wrote', GREY), row(s, 32, ORDER, SKY)
    s.t(300, 98, 'what the kitchen reads', GREY), row(s, 108, [w if w in KNOWN else '<UNK>' for w in ORDER], [MINT if w in KNOWN else ROSE for w in ORDER])


@pic('Three sizes of token', 600, 210)
def subword(s):
    for y, lab, ts, c, note in ((18, 'word', ['unfollowable'], ROSE, 'never seen: lost'), (80, 'subword', ['un', 'follow', 'able'], MINT, 'three known pieces'), (142, 'character', list('unfollowable'), WOOD, '')):
        s.t(100, y + 22, lab, INK, 15, 'end'), row(s, y, ts, c, x=120, gap=5), s.t(420, y + 22, note, GREY, 14, 'start')
    s.t(320, 200, 'twelve letters: known, but the text gets long', GREY)


@pic('The loop of byte-pair encoding', 600, 190)
def bpe(s):
    for i, (t, c) in enumerate(((['count every pair', 'of neighbours'], SKY), (['join the', 'top pair'], WOOD), (['write down', 'the merge'], MINT))):
        box(s, 25 + i * 195, 40, 160, 66, t, c)
        if i < 2:
            arrow(s, 189 + i * 195, 73, 216 + i * 195, 73, INK, 2.8)
    s.line(495, 106, 495, 146, INK, 2.6), s.line(495, 146, 105, 146, INK, 2.6), arrow(s, 105, 146, 105, 110, INK, 2.8), s.t(300, 170, 'again, until you have enough merges')


@pic('Five merges', 640, 330)
def ex24(s):
    for j, w in enumerate(CORPUS):
        s.t([140, 320, 520][j], 22, f'{w}  × {CORPUS[w]}', BLUE, 15)
    prev = {w: [*w, '_'] for w in CORPUS}
    for i, (lab, sp) in enumerate([('start', prev), *((f'{a} + {b}', q) for (a, b), _, q in LOG)]):
        y = 36 + i * 48
        s.t(8, y + 21, lab, GREY, 12.5, 'start')
        for j, w in enumerate(CORPUS):
            ws = [wide(t, 12.5) for t in sp[w]]
            x = [140, 320, 520][j] - (sum(ws) + 3 * (len(ws) - 1)) / 2
            row(s, y, sp[w], [WOOD if t not in prev[w] else SKY for t in sp[w]], 12.5, 30, 3, x)
        prev = sp


@pic('Cutting a new word', 600, 330)
def ex25(s):
    path = cut('cooled', MERGES)
    for i, p in enumerate(path):
        y, new = 14 + i * 52, i and p != path[i - 1]
        s.t(150, y + 21, 'start' if not i else f'{i}.  ' + ' + '.join(MERGES[i - 1]), INK if new or not i else GREY, 14, 'end')
        row(s, y, p, [WOOD if new and t not in path[i - 1] else SKY for t in p], x=180), s.t(470, y + 21, '' if not i else 'joined' if new else 'not there', GREEN if new else GREY, 14, 'start')


@pic('Twelve pieces', 600, 170)
def vocab(s):
    st = list(dict.fromkeys(x for w in CORPUS for x in [*w, '_']))
    s.t(150, 28, '7 start symbols'), row(s, 44, st, SKY, x=20, gap=6), s.t(450, 28, '5 merged pieces'), row(s, 44, [a + b for a, b in MERGES], WOOD, x=322, gap=6)
    s.text(299, 68, '+', size=24), s.t(300, 125, 'vocabulary: 7 + 5 = 12 pieces', GREEN, 17)


# ------------------------------------------------------------------ 03
@pic('Four forms, one word', 600, 200)
def norm(s):
    fan(s, ['cook', 'cooks', 'cooked', 'cooking'], 'cook')


@pic('Three names, one boy', 600, 180)
def names(s):
    for i, t in enumerate(('Chinedu', 'Nedu', 'Edu')):
        y = 20 + i * 48
        box(s, 70, y, 130, 34, t), arrow(s, 206, y + 17, 408, 86 + (i - 1) * 8, GREY, 2)
    person(s, 445, 65, MINT), s.t(445, 140, 'one boy', GREEN)


@pic('The words that carry the subject', 600, 120)
def stop(s):
    t = 'the rice at the bukka is good'.split()
    row(s, 24, t, [SAND if w in STOP else MINT for w in t], 16, 38, colors=['#9ca3af' if w in STOP else INK for w in t]), s.t(300, 98, 'grey: stop words', GREY)


@pic('Thirteen tokens, eight removed', 640, 170)
def ex31(s):
    m = row(s, 24, BUKKA, [ROSE if w in STOP else MINT for w in BUKKA], 13, gap=5)
    for x, w in zip(m, BUKKA):
        if w in STOP:
            cross(s, x, 40, 10, RED, 2.4)
    arrow(s, 320, 64, 320, 96, INK, 2.8), row(s, 106, [w for w in BUKKA if w not in STOP], MINT, 15)
    s.t(320, 160, '5 of 13 are left', GREY)


@pic('Not bad is not bad', 600, 130)
def notbad(s):
    row(s, 44, ['not', 'bad'], [WOOD, SKY], 16, 38, x=40), face(s, 215, 63)
    arrow(s, 262, 63, 352, 63, RED, 3), s.t(306, 46, 'stop list', RED, 13), row(s, 44, ['bad'], SKY, 16, 38, x=385), face(s, 490, 63, False)


@pic('Three parts of one word', 600, 150)
def parts(s):
    for x, w, t, lab, c in ((110, 90, 'un', 'prefix', WOOD), (206, 170, 'cook', 'stem', MINT), (382, 90, 'ed', 'suffix', LILAC)):
        box(s, x, 30, w, 54, t, c, size=22), s.t(x + w / 2, 110, lab, INK, 15)
    s.t(300, 138, 'prefixes and suffixes are both affixes', GREY, 13)


@pic('Two forms land on one label', 600, 130)
def stemming(s):
    for y, w, r in ((18, 'berry', 'y → i'), (76, 'berries', 'ies → i')):
        box(s, 40, y, 120, 36, w), arrow(s, 166, y + 18, 224, y + 18, INK, 2.4), box(s, 230, y, 110, 36, r, WOOD), arrow(s, 346, y + 18, 424, 65 + (y - 47) / 5, INK, 2.4)
    box(s, 430, 42, 130, 46, 'berri', MINT, size=17)


@pic('The first rule that fits', 600, 250)
def step1a_(s):
    for i, (w, r) in enumerate((('dresses', 'sses → ss'), ('berries', 'ies → i'), ('class', 'ss → ss'), ('plates', 's → nothing'))):
        y = 16 + i * 58
        box(s, 235, y, 130, 38, r, WOOD), box(s, 40, y, 120, 38, w), arrow(s, 166, y + 19, 229, y + 19, INK, 2.4), arrow(s, 371, y + 19, 434, y + 19, GREEN, 2.6), box(s, 440, y, 120, 38, step1a(w), MINT)
        if i < 3:
            arrow(s, 300, y + 40, 300, y + 56, GREY, 2)


def groups(s, w, x, y, d=32):
    """The letters of a word: consonant groups blue, vowel groups orange, with a bracket under every VC."""
    g, i = [], 0
    for k, r in groupby(shape(w)):
        n = len(list(r))
        g.append((k, i, n)), s.rect(x + i * d, y, n * d, 34, WOOD if k == 'V' else SKY, INK, 1.8)
        for j in range(i, i + n):
            s.t(x + (j + .5) * d, y + 23, w[j], INK, 17)
        s.t(x + (i + n / 2) * d, y - 7, k, ORANGE if k == 'V' else BLUE, 15)
        i += n
    for (k, a, _), (_, b, n) in zip(g, g[1:]):
        if k == 'V':
            s.path(f'M {x + a * d + 5} {y + 41} v 8 H {x + (b + n) * d - 5} v -8', GREEN, 2.6), s.t(x + (a + b + n) / 2 * d, y + 66, 'VC', GREEN)


@pic('The measure of plate', 600, 190)
def measure_(s):
    s.t(190, 40, 'letters', GREY, 14, 'end'), s.t(190, 125, 'squeezed', GREY, 14, 'end')
    for i, c in enumerate('plate'):
        k = shape('plate')[i]
        s.rect(215 + i * 32, 16, 32, 34, WOOD if k == 'V' else SKY, INK, 1.8), s.t(231 + i * 32, 39, c, INK, 17), s.t(231 + i * 32, 68, k, ORANGE if k == 'V' else BLUE, 15)
    groups(s, 'plate', 215, 102), s.t(415, 125, 'one VC, so m = 1', GREEN, 15, 'start')


@pic('Three measures', 600, 290)
def ex32(s):
    for i, w in enumerate(('fry', 'plate', 'tomatoes')):
        groups(s, w, 70, 28 + i * 92), s.t(400, 52 + i * 92, f'm = {measure(w)}', GREEN, 18, 'start')


@pic('Step 1b as a road map', 600, 250)
def step1b_(s):
    box(s, 30, 20, 180, 50, ['cut off ed or ing.', 'Is a vowel left?'], WOOD), arrow(s, 214, 45, 300, 45, RED, 2.8), s.t(256, 36, 'no', RED), box(s, 306, 20, 200, 50, 'put it back: sing', ROSE)
    arrow(s, 120, 72, 120, 104, GREEN, 2.8), s.t(134, 94, 'yes', GREEN, 14, 'start')
    s.t(120, 128, 'look at the end', INK)
    for i, (a, b) in enumerate((('at, bl, iz', 'add e: create'), ('double letter', 'drop one: plan'), ('m = 1 and C V C', 'add e: bake'), ('none of these', 'done: cook'))):
        x = 18 + i * 144
        box(s, x, 146, 132, 34, a, SKY, size=13), arrow(s, x + 66, 182, x + 66, 202, INK, 2.2), box(s, x, 206, 132, 34, b, MINT, size=13)


@pic('Four words in ing', 600, 250)
def ex33(s):
    for i, (w, m, r) in enumerate((('cooking', 'cook', 'fine as it is'), ('planning', 'plann', 'drop one n'), ('baking', 'bak', 'add e'), ('sing', 's', 'no vowel: stop!'))):
        y, ok = 14 + i * 58, w != 'sing'
        box(s, 14, y, 105, 38, w), arrow(s, 123, y + 19, 157, y + 19, INK, 2.4), box(s, 162, y, 90, 38, m, WOOD if ok else ROSE), arrow(s, 256, y + 19, 440, y + 19, GREEN if ok else RED, 2.4), s.t(346, y + 12, r, GREEN if ok else RED, 13.5), box(s, 446, y, 120, 38, stem(w), MINT)


@pic('Two ways to go wrong', 600, 200)
def overunder(s):
    s.t(150, 26, 'over-stemming', RED, 16), s.t(450, 26, 'under-stemming', RED, 16), s.line(300, 12, 300, 188, GREY, 1.5, '5 5')
    box(s, 20, 46, 120, 36, 'universe'), box(s, 160, 46, 120, 36, 'university'), arrow(s, 80, 86, 135, 120, INK, 2.4), arrow(s, 220, 86, 165, 120, INK, 2.4), box(s, 90, 126, 120, 36, 'univers', ROSE), s.t(150, 185, 'strangers joined', GREY)
    for x, w in ((335, 'go'), (465, 'went')):
        box(s, x, 46, 100, 36, w), arrow(s, x + 50, 86, x + 50, 120, INK, 2.4), box(s, x, 126, 100, 36, w, ROSE)
    s.t(450, 185, 'one family kept apart', GREY)


@pic('One word, two lemmas', 600, 170)
def saw(s):
    box(s, 30, 62, 100, 44, 'saw', SKY, size=17)
    for y, a, b, c in ((18, 'verb: I saw him', 'see', 40), (108, 'noun: bring the saw', 'saw', 130)):
        arrow(s, 134, 84, 194, y + 22, INK, 2.6), box(s, 200, y, 190, 44, a, WOOD), arrow(s, 395, y + 22, 452, y + 22, INK, 2.6), box(s, 458, y, 110, 44, b, MINT, size=17)


@pic('Stem and lemma side by side', 600, 190)
def ex34(s):
    ws, lem = 'mice were running saw leaves'.split(), 'mouse be run see leaf'.split()
    s.t(80, 42, 'stem', ORANGE, 15, 'end'), s.t(80, 100, 'word', INK, 15, 'end'), s.t(80, 158, 'lemma', GREEN, 15, 'end')
    for i, (w, m) in enumerate(zip(ws, lem)):
        x, same = 96 + i * 100, stem(w) == m
        box(s, x, 20, 88, 34, stem(w), MINT if same else WOOD), box(s, x, 78, 88, 34, w), box(s, x, 136, 88, 34, m, MINT)
        arrow(s, x + 44, 76, x + 44, 58, GREY, 2), arrow(s, x + 44, 114, x + 44, 132, GREY, 2)


@pic('Speed against care', 600, 170)
def choose(s):
    for x, head, ls, c in ((25, 'stemming', ['fast', 'rules only', 'berri'], WOOD), (325, 'lemmatisation', ['slower', 'dictionary and job', 'berry'], MINT)):
        s.rect(x, 14, 250, 142, c, INK, 2), s.t(x + 125, 42, head, INK, 17)
        for i, t in enumerate(ls):
            s.t(x + 125, 76 + i * 28, t, INK, 15)


# ------------------------------------------------------------------ 04
TC = dict(PROPN=LILAC, VERB=ROSE, ADJ=WOOD, NOUN=MINT, ADV='#cffafe', NUM=SAND, PUNCT=WHITE, AUX='#ffedd5', DET=SKY, PRON='#fce7f3', ADP='#ecfccb', CCONJ='#e0e7ff')


def tagged(s, y, words, tags, size=15, w=None, good=None):
    """Words with their tags below. Gives back the middle of each column."""
    w = w or min(92, (s.w - 30) / len(words))
    x0 = (s.w - w * len(words)) / 2
    for i, (a, t) in enumerate(zip(words, tags)):
        x = x0 + i * w
        s.t(x + w / 2, y + 16, a, INK, size), arrow(s, x + w / 2, y + 23, x + w / 2, y + 39, GREY, 1.8)
        box(s, x + 4, y + 42, w - 8, 32, t, TC[t], size=13.5, edge=INK if good is None or good[i] else RED)
    return [x0 + (i + .5) * w for i in range(len(words))]


@pic('Every token gets a tag', 600, 110)
def pos(s):
    tagged(s, 14, 'Ada ate hot puffs'.split(), 'PROPN VERB ADJ NOUN'.split(), 17, 110)


@pic('The place tells you the job', 600, 230)
def bello(s):
    for x, p, j in ((100, 'at home', 'father'), (300, 'at work', 'driver'), (500, 'in church', 'usher')):
        person(s, x, 34, SKY), s.t(x, 104, p, GREY), s.t(x, 124, j, BLUE, 16)
    s.line(30, 140, 570, 140, GREY, 1.5, '5 5')
    for x, a, t in ((160, 'drink water', 'NOUN'), (440, 'water the plants', 'VERB')):
        s.t(x, 166, a, INK, 16), box(s, x - 45, 180, 90, 34, t, TC[t])


@pic('Twelve tags', 600, 230)
def tags(s):
    for i, (t, e) in enumerate(zip('NOUN PROPN VERB AUX ADJ ADV PRON DET ADP NUM CCONJ PUNCT'.split(), 'rice Lagos eat can hot quickly she the in two and ?'.split())):
        x, y = 22 + (i % 4) * 142, 14 + (i // 4) * 72
        s.rect(x, y, 130, 60, TC[t], INK, 1.8), s.t(x + 65, y + 24, t, INK, 15), s.t(x + 65, y + 47, e, GREY, 14.5)


@pic('An open and a closed house', 600, 240)
def classes(s):
    for x, head, ls, c in ((90, 'open class', 'nouns, verbs, adjectives', MINT), (370, 'closed class', 'the, she, in, and', ROSE)):
        s.poly([(x - 14, 90), (x + 80, 40), (x + 174, 90)], SAND), s.rect(x, 90, 160, 100, c, INK, 2.2), s.t(x + 80, 26, head, INK, 16), s.t(x + 80, 218, ls, GREY)
    s.rect(100, 130, 36, 60, WHITE, INK, 2), s.rect(432, 130, 36, 60, '#b45309', INK, 2), s.circle(460, 162, 4, WOOD, INK)
    s.rect(442, 150, 16, 13, WOOD, INK, 1.5), s.path('M 445 150 v -5 a 5 5 0 0 1 10 0 v 5', INK, 2)
    for y, t in ((140, 'selfie'), (174, 'podcast')):
        s.t(38, y + 5, t, BLUE, 14), arrow(s, 68, y, 108, y, BLUE, 2.4)


@pic('Seven tokens, seven tags', 640, 110)
def ex41(s):
    tagged(s, 14, 'Ada quickly ate two hot puffs .'.split(), 'PROPN ADV VERB NUM ADJ NOUN PUNCT'.split(), 15.5, 88)


@pic('Two jobs for can', 600, 160)
def ex42(s):
    m = tagged(s, 50, 'I can open the can .'.split(), 'PRON AUX VERB DET NOUN PUNCT'.split(), 17, 94)
    for a, b, t in ((2, 1, 'before a verb'), (3, 4, 'after the')):
        s.path(f'M {m[a]} 48 Q {(m[a] + m[b]) / 2} 22 {m[b] + (8 if a > b else -8)} 42', ORANGE, 2.4), arrow(s, m[b] + (12 if a > b else -12), 39, m[b] + (3 if a > b else -3), 48, ORANGE, 2.4), s.t((m[a] + m[b]) / 2, 22, t, ORANGE, 13.5)


@pic('Count, then take the winner', 600, 200)
def mft(s):
    box(s, 16, 40, 170, 110, ['the/DET can/NOUN', 'I/PRON can/AUX', 'we/PRON can/AUX', '...'], SAND, size=13.5), s.t(101, 28, 'tagged by people', GREY)
    arrow(s, 192, 95, 228, 95, INK, 3), s.t(314, 28, 'counts for can', GREY)
    s.line(238, 150, 390, 150, INK, 2)
    for x, n, t in ((258, 30, 'AUX'), (332, 10, 'NOUN')):
        s.rect(x, 150 - n * 3.2, 42, n * 3.2, TC[t], INK, 1.8), s.t(x + 21, 168, t, INK, 13), s.t(x + 21, 144 - n * 3.2, n, INK, 14)
    arrow(s, 398, 95, 434, 95, INK, 3), box(s, 442, 66, 142, 58, ['can: always', 'AUX'], TC['AUX'], size=15)


@pic('AUX wins for can', 600, 170)
def ex43(s):
    for y, t, p in ((44, 'AUX', .75), (104, 'NOUN', .25)):
        s.t(110, y + 25, t, INK, 16, 'end'), s.rect(125, y, 400 * p, 38, TC[t], INK, 2), s.t(135 + 400 * p, y + 25, f'{p}', INK, 16, 'start')
    s.poly([(502, 58), (506, 40), (516, 52), (526, 36), (536, 52), (546, 40), (550, 58)], '#facc15'), s.t(526, 80, 'winner', GREEN, 13.5)


@pic('Compare with the gold tags', 600, 180)
def accuracy(s):
    a, b = ['DET', 'NOUN', 'VERB', 'NOUN'], ['DET', 'NOUN', 'VERB', 'ADV']
    s.t(120, 42, 'tagger', INK, 15, 'end'), s.t(120, 98, 'gold', ORANGE, 15, 'end')
    for i, (p, q) in enumerate(zip(a, b)):
        x = 140 + i * 106
        box(s, x, 20, 92, 34, p, TC[p]), box(s, x, 76, 92, 34, q, TC[q], edge=ORANGE), (tick if p == q else cross)(s, x + 46, 138)
    s.t(300, 172, '3 of 4 tokens are right', GREY)


@pic('Two mistakes, both after the', 600, 160)
def ex44(s):
    ok = [a == b for a, b in zip(OURS, GOLD)]
    m = tagged(s, 14, SENT, OURS, 17, 94, ok)
    for x, r, g in zip(m, ok, GOLD):
        (tick if r else cross)(s, x, 106)
        if not r:
            s.t(x, 140, f'it is {g}', RED, 13.5)


@pic('The chance of a perfect sentence', 600, 300)
def ex45(s):
    p = Plot(s, (70, 30, 470, 215), (0, 40), (0, 1), (0, 10, 20, 30, 40), (0, .25, .5, .75, 1), ' ')
    s.t(305, 286, 'tokens in the sentence', GREY)
    for a, c, lab, dy in ((.97, BLUE, '97% right', -8), (.92, ORANGE, '92% right', -8)):
        p.curve(lambda n, a=a: a ** n, color=c, width=3), p.dot(20, a ** 20, f'{100 * a ** 20:.1f}%', c, 10, dy)
    p.seg(20, 0, 20, 1), p.text(31, .5, '97% tagger', BLUE, 15), p.text(6.2, .32, '92% tagger', ORANGE, 15)


@pic('Clues in the shape of a word', 600, 170)
def unknown(s):
    for x, a, b, c, t, why, front in ((30, 'Z', 'ubi', '', 'PROPN', 'a capital letter', 1), (215, 'blorp', 'ed', '', 'VERB', 'ends in ed', 0), (400, 'slow', 'ly', '', 'ADV', 'ends in ly', 0)):
        wa, wb = 15 * len(a) + 8, 15 * len(b) + 8
        x0 = x + 85 - (wa + wb) / 2
        for u, w, z in ((a, wa, x0), (b, wb, x0 + wa)):
            hot = (u == a) == bool(front)
            s.rect(z, 18, w, 42, WOOD if hot else WHITE, INK, 1.8), s.t(z + w / 2, 46, u, ORANGE if hot else INK, 20)
        s.t(x + 85, 84, why, GREY), box(s, x + 35, 102, 100, 38, t, TC[t], size=15)


# ------------------------------------------------------------------ 05
HC = dict(D=SKY, N=MINT, V=ROSE)


def node(s, x, y, t, r=22, fill=None, edge=INK, w=2):
    s.add(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r}" fill="{fill or HC.get(t, SAND)}" stroke="{edge}" stroke-width="{w}"/>'), s.t(x, y + 6, t, INK, 17 if len(t) < 3 else 13)


def link(s, x1, y1, x2, y2, c=INK, w=2.4, r=24):
    """An arrow between two circles, from edge to edge."""
    d = ((x2 - x1) ** 2 + (y2 - y1) ** 2) ** .5
    u, v = (x2 - x1) / d, (y2 - y1) / d
    arrow(s, x1 + r * u, y1 + r * v, x2 - (r + 3) * u, y2 - (r + 3) * v, c, w)


@pic('Two clues for one tag', 600, 180)
def hmm(s):
    node(s, 130, 50, 'V', 28), s.t(130, 104, 'the tag before', BLUE), node(s, 330, 50, '?', 28, WOOD), box(s, 275, 120, 110, 40, 'water', WHITE, size=17)
    link(s, 130, 50, 330, 50, BLUE, 3.4, 31), arrow(s, 330, 117, 330, 83, ORANGE, 3.4), s.t(400, 146, 'the word itself', ORANGE, 14, 'start'), s.t(372, 56, 'the tag we want', INK, 14, 'start')


@pic('Hidden work, sounds you hear', 600, 220)
def kitchen(s):
    s.t(20, 30, 'behind the door', GREY, 14, 'start'), s.rect(12, 40, 576, 66, SAND, INK, 2), s.t(20, 210, 'what you hear', GREY, 14, 'start')
    for i, (a, b) in enumerate((('wash', 'water running'), ('cut', 'tock, tock, tock'), ('fry', 'tssss'))):
        x = 110 + i * 190
        box(s, x - 50, 54, 100, 38, a, HC['DNV'[i]], size=16), arrow(s, x, 108, x, 146, ORANGE, 2.8), box(s, x - 72, 150, 144, 36, b, WHITE)
        if i < 2:
            arrow(s, x + 54, 73, x + 136, 73, BLUE, 2.8)


@pic('Transitions and emissions', 600, 210)
def clues(s):
    xs = (70, 215, 360, 505)
    for i, (x, t, w) in enumerate(zip(xs, ('start', 'D', 'N', 'V'), ('', 'the', 'boys', 'fish'))):
        node(s, x, 70, t, 26)
        if i:
            link(s, xs[i - 1], 70, x, 70, BLUE, 3, 28), arrow(s, x, 99, x, 138, ORANGE, 3), box(s, x - 42, 142, 84, 36, w, WHITE, size=16)
    s.t(287, 28, 'transition: from tag to tag', BLUE, 15), s.t(92, 134, 'emission:', ORANGE, 14), s.t(92, 154, 'from tag to word', ORANGE, 14)


@pic('Only the tag before counts', 600, 160)
def promises(s):
    xs = (90, 230, 370, 510)
    for i, (x, t) in enumerate(zip(xs, 'DNVN')):
        node(s, x, 60, t, 26, None if i > 1 else '#f3f4f6', INK if i > 1 else GREY)
        if i:
            link(s, xs[i - 1], 60, x, 60, ORANGE if i == 3 else '#9ca3af', 4 if i == 3 else 2, 28)
    s.t(160, 118, 'forgotten', GREY, 15), s.t(440, 118, 'this step is all that counts', ORANGE, 15)


@pic('Counting in the training corpus', 600, 330)
def ex51(s):
    for i, (t, ts) in enumerate(TRAIN):
        y, ws = 40 + i * 78, t.split()
        for j, (w, k) in enumerate(zip(ws, ts)):
            x = 70 + j * 112
            node(s, x, y, k, 20), s.t(x, y + 38, w, INK, 14.5)
            if j:
                hot = ts[j - 1] + k == 'NV'
                link(s, x - 112, y, x, y, ORANGE if hot else '#9ca3af', 4 if hot else 1.8, 21)


@pic('A map of the steps', 600, 340)
def model(s):
    P = {'start': (70, 170), 'D': (250, 60), 'N': (480, 170), 'V': (250, 280)}

    def go(a, b, off, lab, dx=0, dy=0, c=INK):
        (x1, y1), (x2, y2) = P[a], P[b]
        d = ((x2 - x1) ** 2 + (y2 - y1) ** 2) ** .5
        nx, ny = -(y2 - y1) / d * off, (x2 - x1) / d * off
        link(s, x1 + nx, y1 + ny, x2 + nx, y2 + ny, c, 2.2, 27), s.t((x1 + x2) / 2 + nx * 2.3 + dx, (y1 + y2) / 2 + ny * 2.3 + 5 + dy, lab, c, 14)
    go('start', 'D', 0, '0.5', -14, -14), go('start', 'V', 0, '0.2', -14, 14), go('start', 'N', 0, '0.3', -65, -12)
    go('D', 'N', -9, '0.8', 0, 0, BLUE), go('N', 'D', -9, '0.1', 0, 0, GREEN), go('N', 'V', -9, '0.5', 0, 0, GREEN), go('V', 'N', -9, '0.3', 0, 0, RED), go('V', 'D', 0, '0.5', 20, 55, RED)
    for x, y, lab, c in ((480, 170, '0.2', GREEN), (250, 280, '0.1', RED)):
        if lab == '0.2':
            s.path(f'M {x + 20} {y - 17} C {x + 75} {y - 45} {x + 75} {y + 45} {x + 26} {y + 20}', c, 2.2), arrow(s, x + 34, y + 25, x + 22, y + 17, c, 2.2), s.t(x + 80, y + 5, lab, c)
        else:
            s.path(f'M {x - 20} {y + 17} C {x - 50} {y + 60} {x + 50} {y + 60} {x + 22} {y + 24}', c, 2.2), arrow(s, x + 26, y + 32, x + 18, y + 19, c, 2.2), s.t(x + 52, y + 44, lab, c)
    for t, (x, y) in P.items():
        node(s, x, y, t, 26)


@pic('Two rows of tags', 600, 260)
def ex52(s):
    ws = 'water the plants'.split()
    for r, (ts, c) in enumerate((('NDN', GREY), ('VDN', GREEN))):
        y, xs = 48 + r * 122, (45, 170, 300, 430)
        node(s, xs[0], y, 'start', 24)
        for i, t in enumerate(ts):
            a = 'start' if not i else ts[i - 1]
            node(s, xs[i + 1], y, t, 22), link(s, xs[i], y, xs[i + 1], y, c, 2.8), s.t((xs[i] + xs[i + 1]) / 2, y - 12, STEP[a][t], BLUE), s.t(xs[i + 1], y + 42, ws[i]), s.t(xs[i + 1], y + 61, EMIT[t][ws[i]], ORANGE)
        s.t(468, y + 6, f'{score(ws, ts):.5f}'.rstrip('0'), c, 19, 'start')
    s.t(300, 252, 'blue: transitions  ·  orange: emissions', GREY, 13)


@pic('The weaker path is cut', 600, 200)
def prune(s):
    P = dict(a=(70, 50), b=(70, 150), m=(270, 100), c=(430, 45), d=(430, 100), e=(430, 155))
    link(s, *P['a'], *P['m'], GREEN, 4), link(s, *P['b'], *P['m'], RED, 2.2), cross(s, 170, 125, 11)
    for k in 'cde':
        link(s, *P['m'], *P[k], GREEN, 2.6)
    for k, t in zip('abmcde', 'VNNDNV'):
        node(s, *P[k], t)
    s.t(165, 52, '0.0045', GREEN, 15), s.t(135, 162, '0.0024', RED, 15), s.t(462, 95, 'the same steps', GREY, 13.5, 'start'), s.t(462, 113, 'for both paths', GREY, 13.5, 'start')


def trellis(s, words, show, best=None, dead=True, top=60, gap=78):
    """The Viterbi grid. show(i, t) gives the text below a box."""
    grid, back, _ = viterbi(words)
    X, Y = [150 + i * 180 for i in range(len(words))], {t: top + j * gap for j, t in enumerate('DNV')}
    for i, w in enumerate(words):
        s.t(X[i], 24, w, INK, 17)
        for t in 'DNV':
            if i:
                for o in 'DNV':
                    if grid[i - 1][o] and grid[i][t]:
                        on = best and best[i - 1] == o and best[i] == t
                        link(s, X[i - 1], Y[o], X[i], Y[t], GREEN if on else INK if back[i][t] == o else '#cbd5e1', 5 if on else 2 if back[i][t] == o else 1.6)
    for i in range(len(words)):
        for t in 'DNV':
            v = grid[i][t]
            node(s, X[i], Y[t], t, 22, None if v else '#f3f4f6', GREEN if best and best[i] == t else INK if v else '#cbd5e1', 4 if best and best[i] == t else 2)
            if v:
                s.t(X[i], Y[t] + 40, show(v), INK, 13.5)


@pic('One box of the Viterbi grid', 600, 260)
def viterbi_(s):
    X, Y = (90, 270, 450), dict(D=60, N=130, V=200)
    for i, x in enumerate(X):
        s.t(x, 24, ('word 1', 'word 2', 'word 3')[i], GREY, 15)
        for t in 'DNV':
            if i == 1:
                link(s, X[0], Y[t], x, Y['N'], GREEN if t == 'V' else '#9ca3af', 5 if t == 'V' else 2)
    for x in X:
        for t, y in Y.items():
            node(s, x, y, t, 22, None, GREEN if x == 270 and t == 'N' else INK, 4 if x == 270 and t == 'N' else 2)
    s.t(300, 250, 'three ways in, and only the best one is kept', GREEN, 15)


num = lambda v: f'{v:.6f}'.rstrip('0')  # noqa: E731


@pic('Viterbi on water the plants', 600, 280)
def ex53(s):
    trellis(s, 'water the plants'.split(), num, 'VDN')


@pic('Viterbi on boys water plants', 600, 280)
def ex54(s):
    trellis(s, 'boys water plants'.split(), num, 'NVN')


@pic('How much work', 600, 170)
def ex55(s):
    s.t(20, 32, 'try every row: 17 to the power 20', RED, 15, 'start'), s.rect(20, 42, 560, 34, ROSE, INK, 1.8), s.t(300, 65, f'{17 ** 20:,}', INK, 15)
    s.t(20, 112, 'Viterbi: 17 × 17 × 20', GREEN, 15, 'start'), s.rect(20, 122, 8, 34, GREEN, INK, 1.2), s.t(40, 145, '5,780', INK, 15, 'start')


@pic('Three limits', 600, 160)
def limits(s):
    for i, (a, b, c) in enumerate(((['0.0000…', 'so small it is 0'], 'tiny numbers', WOOD), (['blorp', '0 for every tag'], 'unknown words', ROSE), (['boys … … water', 'too far away'], 'a short memory', LILAC))):
        x = 15 + i * 195
        s.t(x + 90, 28, b, INK, 16), box(s, x, 42, 180, 90, a, c, size=15)


if __name__ == '__main__':
    check()
    for n, (f, title, w, h) in SIZE.items():
        s = Pic(w, h, title)
        f(s)
        s.save(name(n) + '.svg', OUT)
    print(len(SIZE), 'pictures')
