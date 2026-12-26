"""Check the numbers in the natural language processing lessons, then draw their pictures. No numpy.

    python3 scripts/diagrams/nlp_lessons.py

Lessons: natural-language-processing/02 to 12 (tokens, stemming, tagging, names, n-gram models, their evaluation and smoothing, parsing, word senses).
The same algorithms the lessons teach (byte-pair encoding, Porter step 1, the most-frequent-tag tagger, Viterbi) are run here,
and Viterbi is checked against trying every row. The programs printed in the lessons are NOT run by this script.
Output: natural-language-processing/images/nlp-*.svg. Run from the vault root.
"""
import glob
import re
from collections import Counter
from itertools import groupby, product
from math import inf, log2, prod

from calculus_117 import arrow
from mechanics_kit import BLUE, GREEN, GREY, INK, ORANGE, RED, SAND, SKY, WOOD, Pic, Plot

SUBJECT = 'natural-language-processing'
LAST = 12     # the last lesson that is written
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


NAMES = {'Lagos': 'LOC', 'Lagos State': 'LOC', 'Lagos State University': 'ORG', 'Ojo': 'LOC'}


def longest(words, names=NAMES, most=3):
    """BIO tags from a list of names, the longest piece first."""
    out, i = [], 0
    while i < len(words):
        n = next((n for n in range(min(most, len(words) - i), 0, -1) if ' '.join(words[i:i + n]) in names), 0)
        k = names[' '.join(words[i:i + n])] if n else ''
        out += ['B-' + k] + ['I-' + k] * (n - 1) if n else ['O']
        i += n or 1
    return out


def spans(words, tags):
    """The names that a row of BIO tags marks."""
    out = []
    for w, t in zip(words, tags):
        if t[0] == 'B':
            out.append(([w], t[2:]))
        elif t[0] == 'I':
            assert out[-1][1] == t[2:]
            out[-1][0].append(w)
    return [(' '.join(w), k) for w, k in out]


def f1(p, r):
    return 2 * p * r / (p + r)


ADA, ADAT = 'Ada Obi sells fish in Port Harcourt .'.split(), 'B-PER I-PER O O O B-LOC I-LOC O'.split()
MUSA, MUSAT = 'I told Musa Ada Obi is coming .'.split(), 'O O B-PER B-PER I-PER O O O'.split()
LASU = 'Lagos State University is in Ojo .'.split()
TRUE6 = [('Ada Obi', 'PER'), ('First Bank', 'ORG'), ('Port Harcourt', 'LOC'), ('Kano', 'LOC')]
FOUND6 = [('Ada', 'PER'), ('First Bank', 'ORG'), ('Port Harcourt', 'LOC'), ('Fish', 'PER'), ('Kano', 'LOC')]


ORDERS = ['i want rice', 'i want jollof rice', 'i want beans', 'you want jollof rice', 'you eat rice']
AFTER = {}
for _line in ORDERS:
    _w = ['start', *_line.split(), 'end']
    for _a, _b in zip(_w, _w[1:]):
        AFTER.setdefault(_a, Counter())[_b] += 1
NEXT = 'i you want eat jollof rice beans end'.split()      # every word that can come next


def bi(new, old, k=0):
    """The bigram probability; k is what smoothing adds to every count."""
    return (AFTER[old][new] + k) / (sum(AFTER[old].values()) + k * len(NEXT))


def steps(line):
    w = ['start', *line.split(), 'end']
    return list(zip(w, w[1:]))


def lm(line, k=0):
    return prod(bi(b, a, k) for a, b in steps(line))


def grams(w, n):
    return [tuple(w[i:i + n]) for i in range(len(w) - n + 1)]


def tri(new, a, b):
    c = Counter(g for line in ORDERS for g in grams(['start', *line.split(), 'end'], 3))
    return c[a, b, new] / sum(n for g, n in c.items() if g[:2] == (a, b))


def greedy():
    w = ['start']
    while w[-1] != 'end':
        w.append(AFTER[w[-1]].most_common(1)[0][0])
    return ' '.join(w[1:-1])


def perplexity(ps):
    """Both ways, by the root and by logarithms, and they must agree."""
    if 0 in ps:
        return inf
    a, b = prod(ps) ** (-1 / len(ps)), 2 ** (-sum(log2(p) for p in ps) / len(ps))
    near(a, b)
    return a


BEANS = [bi(b, a) for a, b in steps('you want beans')]


SINGLE = Counter(w for line in ORDERS for w in [*line.split(), 'end'])


def mix(new, old, lam=.7):
    return lam * bi(new, old) + (1 - lam) * SINGLE[new] / sum(SINGLE.values())


RULES = [('S', 'NP', 'VP'), ('NP', 'D', 'N'), ('NP', 'NP', 'PP'), ('VP', 'V', 'NP'), ('VP', 'VP', 'PP'), ('PP', 'P', 'NP')]
RP = dict(zip(RULES, (1, .5, .2, .6, .4, 1)))
KIND = {**dict.fromkeys(('the', 'a'), 'D'), **dict.fromkeys(('with', 'in'), 'P'), **dict.fromkeys(('saw', 'washed', 'ate'), 'V'), **dict.fromkeys('cook pot boy man torch park goat yam'.split(), 'N')}
COOK, TORCH = 'the cook washed the pot', 'the boy saw the man with the torch'


def cky(line):
    """The table: (start, end) -> the trees of that group, each (label, left, right) or (label, word)."""
    w = line.split()
    T = {(i, i + 1): [(KIND[u], u)] for i, u in enumerate(w)}
    for size in range(2, len(w) + 1):
        for i in range(len(w) - size + 1):
            j = i + size
            T[i, j] = [(a, x, y) for c in range(i + 1, j) for x in T[i, c] for y in T[c, j] for a, b, d in RULES if (b, d) == (x[0], y[0])]
    return T, [t for t in T[0, len(w)] if t[0] == 'S']


def ptree(t):
    return 1 if len(t) == 2 else RP[t[0], t[1][0], t[2][0]] * ptree(t[1]) * ptree(t[2])


def leaves(t):
    return [t[1]] if len(t) == 2 else leaves(t[1]) + leaves(t[2])


def groups10(t):
    """Every group of two words or more in a tree."""
    return [] if len(t) == 2 else [' '.join(leaves(t))] + groups10(t[1]) + groups10(t[2])


TREES = sorted(cky(TORCH)[1], key=ptree, reverse=True)      # tree A first


WIN = {('D', 'N'): 1, ('NP', 'PP'): 0, ('V', 'NP'): 0, ('VP', 'PP'): 0, ('P', 'NP'): 1, ('NP', 'VP'): 1}     # which part is the head


def headword(t, at=0, out=None):
    """The number of the head word of a phrase tree; out collects the arrows as {dependent: head}. Words count from 1."""
    if len(t) == 2:
        return at + 1
    a, b = headword(t[1], at, out), headword(t[2], at + len(leaves(t[1])), out)
    w, o = (b, a) if WIN[t[1][0], t[2][0]] else (a, b)
    out[o] = w
    return w


def moves(heads):
    """The arc-standard moves that build a tree: (move, stack, buffer, new arrow). heads[i] is the head of word i + 1."""
    h = dict(enumerate(heads, 1))
    st, bu, done, log = [0], list(h), set(), []
    while bu or len(st) > 1:
        top, low = st[-1], st[-2] if len(st) > 1 else None
        if low and h[low] == top:
            m, new = 'Left', (top, low)
            st.pop(-2), done.add(low)
        elif low is not None and h[top] == low and not [w for w in h if h[w] == top and w not in done]:
            m, new = 'Right', (low, top)
            st.pop(), done.add(top)
        else:
            m, new = 'Shift', None
            st.append(bu.pop(0))
        log.append((m, list(st), list(bu), new))
    return log


def crossed(heads):
    e = [tuple(sorted((i, h))) for i, h in enumerate(heads, 1) if h]
    return [(a, b) for a in e for b in e if a[0] < b[0] < a[1] < b[1]]


def is_tree(heads):
    def up(i, seen=()):
        return i == 0 or (i not in seen and up(heads[i - 1], (*seen, i)))
    return heads.count(0) == 1 and all(up(i) for i in range(1, len(heads) + 1))


DEP = {     # words, heads (0 is the root), labels
    COOK: ((2, 3, 0, 5, 3), 'det nsubj root det obj'.split()),
    'Ada gave the boy a mango': ((2, 0, 4, 2, 6, 2), 'nsubj root det iobj det obj'.split()),
    'Ada washed the pot': ((2, 0, 4, 2), 'nsubj root det obj'.split()),
    'Ada saw a goat yesterday that wore a hat': ((2, 0, 4, 2, 2, 7, 4, 9, 7), 'nsubj root det obj obl nsubj acl det obj'.split()),
    'Musa sold a fat goat': ((2, 0, 5, 5, 2), 'nsubj root det amod obj'.split()),
    TORCH: ((2, 3, 0, 5, 3, 8, 8, 3), 'det nsubj root det obj case det obl'.split()),
}
WRONG = ((2, 0, 4, 2, 6, 4), 'nsubj root det obj det nmod'.split())


STOP12 = set('a the to of and or it i my they them that for on from was is'.split())
ENTRY = {'money': ('a place that keeps money for people and lends it to them', 'I went to the bank to save my money'),
         'river': ('the land along the side of a river or a canal', 'they sat on the bank and watched the water')}


def clean(text, target):
    return [w for w in dict.fromkeys(text.lower().split()) if w not in STOP12 and w != target]


def lesk(line, target='bank'):
    """The words that the context shares with every entry, and the winner (the first sense at a tie)."""
    share = {s: [w for w in clean(line, target) if w in clean(' '.join(e), target)] for s, e in ENTRY.items()}
    return max(share, key=lambda s: len(share[s])), share


CRANE = {'bird': dict(flew=4, water=3, wings=1, nest=1, tree=1), 'machine': dict(lifted=4, heavy=5, steel=3, driver=2, road=1)}
CLUES = [w for d in CRANE.values() for w in d]
PRIOR = dict(bird=.4, machine=.6)


def nb(sense, *ws):
    return PRIOR[sense] * prod((CRANE[sense].get(w, 0) + 1) / (sum(CRANE[sense].values()) + len(CLUES)) for w in ws)


def check():
    T = {k: open(glob.glob(f'{SUBJECT}/{k:02d}-*.md')[0], encoding='utf-8').read() for k in range(2, LAST + 1)}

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
    # 06
    says(6, '| Tag | ' + ' | '.join(x if x == 'O' else f'**{x}**' for x in ADAT) + ' |', '| BIO | ' + ' | '.join(x if x == 'O' else f'**{x}**' for x in MUSAT) + ' |')
    assert spans(ADA, ADAT) == [('Ada Obi', 'PER'), ('Port Harcourt', 'LOC')] and spans(MUSA, MUSAT) == [('Musa', 'PER'), ('Ada Obi', 'PER')]
    says(6, ' '.join(longest(LASU)), ''.join(f'{w} {t}\n' for w, t in zip(LASU, longest(LASU))))
    right = len(set(TRUE6) & set(FOUND6))
    assert (right, len(FOUND6), len(TRUE6)) == (3, 5, 4) and f'{f1(3 / 5, 3 / 4):.3f}' == '0.667' and round(f1(1, .1), 2) == .18
    near(1.2 * .75, .9), near(.6 + .75, 1.35), near(188 / 200, .94), near(28 / 40, .7), near(f1(.4, .6), .48)
    assert len(spans('abcdefg', 'B-ORG I-ORG O B-PER B-PER I-PER O'.split())) == 3
    # 07
    w = 'start i want jollof rice end'.split()
    says(7, ' · '.join(' '.join(g) for g in grams(w, 2)), ' · '.join(' '.join(g) for g in grams(w, 3)), *(f'| start {x} end |' for x in ORDERS))
    assert (len(grams(w, 2)), len(grams(w, 3))) == (5, 4)
    for a in AFTER:
        says(7, f'| {a} |' + ''.join(f' {bi(b, a):g} |' if bi(b, a) else ' |' for b in NEXT))
        near(sum(bi(b, a) for b in NEXT), 1)
    for x, v in (('i want rice', .15), ('you want beans', .05), ('i eat rice', 0)):
        near(lm(x), v), says(7, f'{x}: {v:.3f}\n')
    assert greedy() == 'i want jollof rice' and 'you want beans' not in ORDERS
    near(tri('jollof', 'you', 'want'), 1), near(tri('jollof', 'i', 'want'), 1 / 3), near(.5 * .2 * .6, .06)
    assert (10 ** 4) ** 3 == 10 ** 12 and 500 ** 2 == 250000
    # 08
    near(.8 * 600, 480), near(perplexity([.1] * 4), 10), near(prod(BEANS), .05), near(20 ** .25, perplexity(BEANS))
    assert BEANS == [.4, .5, .25, 1] and tri('beans', 'you', 'want') == 0
    for t, ps in (('four digits', [.1] * 4), ('you want beans, bigram', BEANS), ('you want beans, trigram', [.4, .5, 0, 1]), ('example 5', [1 / 2, 1 / 4, 1 / 8, 1 / 4])):
        says(8, f'{t}: {perplexity(ps):.2f}\n')
    assert f"{perplexity([bi(b, a) for a, b in steps('i want jollof rice')]):.2f}" == '1.27'
    near(perplexity([.2, .2]), 5), near(perplexity([.5, .25, 1]), 2), near(perplexity([1 / 4, 1 / 16]), 2 ** 3)
    # 09
    assert sum(SINGLE.values()) == 22 and set(SINGLE) == set(NEXT) and len(NEXT) == 8 and (SINGLE['eat'], SINGLE['want'], SINGLE['rice'], SINGLE['beans']) == (1, 4, 4, 1)
    near(bi('eat', 'i', 1), 1 / 11), near(bi('want', 'i', 1), 4 / 11)
    for a in AFTER:
        near(sum(bi(b, a, .1) for b in NEXT), 1), near(sum(mix(b, a) for b in NEXT), 1)
    row9 = [bi(b, a, 1) for a, b in steps('i eat rice')]
    for v, w in zip(row9, (4 / 13, 1 / 11, 2 / 9, 5 / 12)):
        near(v, w)
    assert (13 * 11, 143 * 9, 1287 * 12) == (143, 1287, 15444) and f'{lm("i eat rice", 1):.5f}' == '0.00259' and round(1 / .00259, 1) == 386.1
    says(9, f'i eat rice: {perplexity(row9):.2f}\n', *(f'{w} ' + ' '.join(f'{v:.3f}' for v in [*(bi(w, 'i', k) for k in (0, .1, 1)), mix(w, 'i')]) + '\n' for w in ('want', 'eat')))
    assert f'{51 / 10100:.5f} {.1 / 3.8:.4f} {3.1 / 3.8:.3f} {.3 / 22:.4f} {1.2 / 22:.4f}' == '0.00505 0.0263 0.816 0.0136 0.0545'
    near(.8 * .4 + .2 * .1, .34), near(.5 / (5 + .5 * 10), .05)
    # 10
    T10, (t10,) = cky(COOK)
    assert sorted(groups10(t10)) == ['the cook', 'the cook washed the pot', 'the pot', 'washed the pot'] and len(T10) == 15
    for (i, j), ts in T10.items():
        if j - i > 1:
            g = ' '.join(COOK.split()[i:j])
            line = next(x for x in T[10].split('\n') if x.startswith(f'| {j - i} | {g} |'))
            assert line.endswith(f'| **{ts[0][0]}** |' if ts else '| nothing |'), line
    for x in (COOK, 'washed the cook the pot', TORCH, TORCH + ' in the park'):
        says(10, f'{x} -> {len(cky(x)[1])}\n')
    for k, n in enumerate((1, 2, 5, 14, 42)):
        assert len(cky('the boy saw the man' + ' in the park' * k)[1]) == n
        says(10, f'| {k} | {n} |')
    assert 'the man with the torch' in groups10(TREES[1]) and 'saw the man' in groups10(TREES[0])
    near(ptree(TREES[0]), .03), near(ptree(TREES[1]), .015), near(.4 ** 2 * .8, .128)
    assert 8 * 9 / 2 == 36 and 20 * 21 / 2 == 210
    # 11
    for x, (h, lab) in DEP.items():
        assert len(x.split()) == len(h) == len(lab) and is_tree(h) and bool(crossed(h)) == ('yesterday' in x), x
    out = {}
    assert headword(t10, 0, out) == 3 and len(out) == 4 and {**out, 3: 0} == dict(enumerate(DEP[COOK][0], 1))
    got = []
    for t in TREES:
        out = {}
        headword(t, 0, out), got.append(out[8])
    assert got == [3, 5] and dict(enumerate(DEP[TORCH][0], 1)) == {**{k: v for k, v in out.items()}, 8: 3, 3: 0}
    w = ['root', *'Ada washed the pot'.split()]
    log = moves(DEP['Ada washed the pot'][0])
    assert len(log) == 8
    says(11, ''.join(f"{m:5} {' '.join(w[i] for i in st)}\n" for m, st, _, _ in log))
    for i, (m, st, bu, new) in enumerate(log, 1):
        e = f'{w[new[0]]} → {w[new[1]]} ' if new else ''
        says(11, f"| {i} | {m if m == 'Shift' else f'**{m}**'} | {' '.join(w[k] for k in st)} | {''.join(w[k] + ' ' for k in bu)}| {e}|")
    for x, (h, _) in DEP.items():
        assert crossed(h) or len(moves(h)) == 2 * len(h)
    g, l6 = DEP['Ada gave the boy a mango']
    uas = [a == b for a, b in zip(g, WRONG[0])]
    las = [u and a == b for u, a, b in zip(uas, l6, WRONG[1])]
    assert (sum(uas), sum(las), len(g)) == (5, 4, 6) and f'{5 / 6:.3f} {4 / 6:.3f}' == '0.833 0.667'
    w = ['root', *'Ada gave the boy a mango'.split()]
    for i in range(6):
        says(11, f'| {w[i + 1]} | {w[g[i]]}, {l6[i]} | {w[WRONG[0][i]]}, {WRONG[1][i]} |')
    # 12
    for i, (sense, (g, e)) in enumerate(ENTRY.items()):
        says(12, f"| bank{'₁₂'[i]} | {g} | {e} |")
        assert re.sub(r'\*', '', next(x for x in T[12].split('\n') if x.startswith(f"- bank{'₁₂'[i]}: "))).split(': ')[1] == ', '.join(clean(g + ' ' + e, 'bank'))
    for x, win, n in (('The bank lends money to farmers', 'money', (2, 0)), ('The boys fished from the bank of the river', 'river', (0, 1)), ('The bank was closed on Friday', 'money', (0, 0))):
        got, share = lesk(x)
        assert got == win and tuple(map(len, share.values())) == n
        says(12, x, f"{got} {({k: len(v) for k, v in share.items()})}\n")
    assert len(CLUES) == 10 and [sum(d.values()) for d in CRANE.values()] == [10, 15]
    for k, d in CRANE.items():
        says(12, f'| {k} | ' + ' | '.join(str(d.get(w, 0)) for w in CLUES) + f' | {sum(d.values())} |')
    for ws, a, b in ((('flew', 'water'), .02, .00096), (('lifted', 'heavy', 'water'), .0002, .001152)):
        near(nb('bird', *ws), a), near(nb('machine', *ws), b)
    assert 20 < .02 / .00096 < 21 and 5.7 < .001152 / .0002 < 5.8 and 39 / 60 == .65
    near(.3 * .5 * .2, .03), near((2 + 1) / (18 + 12), .1)
    assert set(clean('the pupil opened his book in class', 'pupil')) & set(clean('a child who learns in a school class the pupil read her book', 'pupil')) == {'book', 'class', 'in'}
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


# ------------------------------------------------------------------ 06
NC = dict(PER=SKY, LOC=MINT, ORG='#ffedd5', O=WHITE)


def bio(s, y, words, tags, size=15, w=None, x=None):
    """Words with their BIO tags in coloured boxes below. Gives back the middle of each word."""
    ws = [w or max(wide(u, size), wide(t, 13)) for u, t in zip(words, tags)]
    x = (s.w - sum(ws) - 6 * (len(ws) - 1)) / 2 if x is None else x
    mids = []
    for u, t, v in zip(words, tags, ws):
        c = NC[t.split('-')[-1]]
        s.t(x + v / 2, y + 16, u, INK, size), box(s, x, y + 26, v, 30, t, c, INK if c != WHITE else GREY, 13.5)
        mids.append(x + v / 2)
        x += v + 6
    return mids


def bars(s, x, y, items, scale, h=28, gap=14, size=14, lab=90):
    """Lying bars: (label, value, colour, text at the end)."""
    for i, (a, v, c, e) in enumerate(items):
        u = y + i * (h + gap)
        s.t(x + lab, u + h / 2 + 5, a, INK, size, 'end'), s.rect(x + lab + 10, u, max(v * scale, 1.5), h, c, INK, 1.8), s.t(x + lab + 18 + v * scale, u + h / 2 + 5, e, INK, size, 'start')


def cards(s, items, y=42, h=90, size=14.5):
    """Cards side by side: (head, lines, colour)."""
    w = (s.w - 30 - 15 * (len(items) - 1)) / len(items)
    for i, (b, a, c) in enumerate(items):
        x = 15 + i * (w + 15)
        s.t(x + w / 2, y - 14, b, INK, 15.5), box(s, x, y, w, h, a, c, size=size)


@pic('Three names in one sentence', 600, 130)
def ner(s):
    m = row(s, 34, ['Ada Obi', 'left', 'First Bank', 'in', 'Port Harcourt'], [NC['PER'], WHITE, NC['ORG'], WHITE, NC['LOC']], 17, 40, edge=[INK, WHITE, INK, WHITE, INK])
    for x, t, c in ((m[0], 'person', BLUE), (m[2], 'organisation', ORANGE), (m[4], 'place', GREEN)):
        s.t(x, 100, t, c, 15)


@pic('Three highlighters and a page', 600, 230)
def highlighters(s):
    for i, (t, c, d) in enumerate((('people', '#93c5fd', BLUE), ('places', '#86efac', GREEN), ('organisations', '#fdba74', ORANGE))):
        y = 34 + i * 62
        s.rect(40, y, 100, 30, c, INK, 2), s.rect(140, y + 5, 22, 20, SAND, INK, 2), s.poly([(162, y + 8), (178, y + 11), (178, y + 19), (162, y + 22)], d), s.t(196, y + 21, t, d, 15, 'start')
    s.rect(350, 14, 220, 204, WHITE, INK, 2), s.t(460, 42, 'DAILY NEWS', INK, 17)
    for i, (a, b, c) in enumerate(((0, 60, '#93c5fd'), (90, 80, '#86efac'), (30, 95, '#fdba74'), (120, 50, '#93c5fd'), (10, 70, '#86efac'))):
        y = 66 + i * 30
        s.line(368, y, 552, y, '#9ca3af', 3), s.rect(368 + a, y - 9, b, 18, c, 'none', 0, .75)


@pic('Person, place and organisation', 600, 180)
def types(s):
    for i, (t, c, e) in enumerate((('PER', 'PER', 'Ada Obi'), ('LOC', 'LOC', 'River Niger'), ('ORG', 'ORG', 'First Bank'))):
        x = 15 + i * 195
        s.rect(x, 10, 180, 160, NC[c], INK, 2), s.t(x + 90, 34, t, INK, 17), s.t(x + 90, 156, e, INK, 15)
    person(s, 105, 72, WHITE)
    s.path('M 230 112 q 20 -34 40 -14 t 40 -14 t 50 -18', BLUE, 12), s.poly([(240, 72), (258, 48), (276, 72)], GREEN)
    s.poly([(445, 78), (495, 48), (545, 78)], SAND), s.rect(450, 78, 90, 46, WHITE, INK, 2)
    for x in (462, 482, 502, 522):
        s.rect(x, 84, 8, 40, SAND, INK, 1.4)


@pic('Beginning, inside, outside', 600, 150)
def bio_(s):
    m = bio(s, 40, 'fish in Port Harcourt today'.split(), 'O O B-LOC I-LOC O'.split(), 17, 104)
    s.path(f'M {m[2] - 50} 38 v -10 H {m[3] + 50} v 10', GREEN, 2.4), s.t((m[2] + m[3]) / 2, 20, 'one span', GREEN, 15)
    for x, t in ((m[0], 'outside'), (m[2], 'beginning'), (m[3], 'inside'), (m[4], 'outside'), (m[1], 'outside')):
        s.t(x, 118, t, GREY, 14)


@pic('Eight tokens, eight tags', 640, 90)
def ex61(s):
    bio(s, 12, ADA, ADAT, 15.5, 72)


@pic('Two people, not one', 600, 210)
def ex62(s):
    s.t(24, 26, 'plain labels', GREY, 14, 'start'), s.t(24, 124, 'BIO tags', GREY, 14, 'start')
    s.rect(150, 40, 330, 34, NC['PER'], INK, 2), s.t(315, 62, 'Musa   Ada   Obi', INK, 16), s.t(315, 95, 'one person? two? three?', RED, 14.5)
    box(s, 150, 138, 105, 34, 'Musa', NC['PER'], size=16), box(s, 270, 138, 210, 34, 'Ada   Obi', NC['PER'], size=16)
    s.t(202, 194, 'B', GREEN, 16), s.t(340, 194, 'B', GREEN, 16), s.t(410, 194, 'I', GREEN, 16), s.t(500, 160, 'two', GREEN, 15, 'start')


@pic('The longest match', 600, 180)
def longest_(s):
    for i, (t, w, c, k) in enumerate((('Lagos State University', 390, NC['ORG'], 'ORG'), ('Lagos State', 210, NC['LOC'], 'LOC'), ('Lagos', 100, NC['LOC'], 'LOC'))):
        y = 14 + i * 54
        box(s, 40, y, w, 40, t, c, size=17, edge=GREEN if not i else INK), s.t(52 + w, y + 26, k, INK, 15, 'start')
        (tick if not i else cross)(s, 560, y + 20)


@pic('A school and a place', 600, 110)
def ex63(s):
    m = row(s, 24, ['Lagos State University', 'is', 'in', 'Ojo', '.'], [NC['ORG'], WHITE, WHITE, NC['LOC'], WHITE], 17, 40)
    s.t(m[0], 90, 'B-ORG I-ORG I-ORG', INK, 14)
    for x, t in zip(m[1:], ('O', 'O', 'B-LOC', 'O')):
        s.t(x, 90, t, INK, 14)


@pic('Clues around a name', 600, 200)
def nerclues(s):
    box(s, 235, 80, 130, 44, 'Bello ?', WOOD, size=18)
    for x1, x2, t, lab in ((40, 230, 'Mrs', 'the word before'), (450, 370, 'said', 'the word after')):
        box(s, x1, 84, 100, 36, t, WHITE, size=17), s.t(x1 + 50, 142, lab, GREY, 14)
        arrow(s, x1 + 104 if x1 < x2 else x1 - 4, 102, x2, 102, BLUE, 3)
    s.t(300, 26, 'a capital letter', GREY, 14), arrow(s, 300, 36, 276, 76, ORANGE, 3), s.t(300, 180, 'every clue says: PER', GREEN, 16)


@pic('Man or company', 600, 220)
def ex64(s):
    s.t(24, 26, 'Dangote', INK, 16, 'start'), bars(s, 20, 36, [('ORG', .7, NC['ORG'], '0.7'), ('PER', .3, NC['PER'], '0.3')], 400, 26, 6)
    s.t(24, 128, 'Alhaji Dangote', INK, 16, 'start'), bars(s, 20, 138, [('ORG', .1, NC['ORG'], '0.1'), ('PER', .9, NC['PER'], '0.9')], 400, 26, 6)


def fish(s, x, y, c=SKY):
    s.poly([(x + 14, y), (x + 28, y - 9), (x + 28, y + 9)], c, INK, 1.6), s.add(f'<ellipse cx="{x}" cy="{y}" rx="18" ry="10" fill="{c}" stroke="{INK}" stroke-width="1.8"/>'), s.circle(x - 9, y - 2, 2, INK)


@pic('The net and the pond', 600, 262)
def net(s):
    s.add(f'<ellipse cx="300" cy="118" rx="270" ry="108" fill="#e0f2fe" stroke="{BLUE}" stroke-width="2"/>')
    s.add(f'<ellipse cx="200" cy="115" rx="125" ry="66" fill="{WHITE}" fill-opacity="0.6" stroke="{ORANGE}" stroke-width="3" stroke-dasharray="7 5"/>')
    for x, y in ((130, 95), (190, 80), (170, 130)):
        fish(s, x, y, MINT)
    for x, y in ((235, 140), (260, 100)):
        s.add(f'<ellipse cx="{x}" cy="{y}" rx="22" ry="8" fill="{WOOD}" stroke="{INK}" stroke-width="1.8"/>'), s.path(f'M {x - 8} {y - 7} q 10 -10 18 1', INK, 2.4)
    fish(s, 430, 110, MINT)
    s.t(204, 200, '3 fish, 2 slippers', ORANGE, 14), s.t(436, 152, 'one got away', BLUE, 14)
    s.t(160, 250, 'precision: 3 of 5', ORANGE, 15.5), s.t(440, 250, 'recall: 3 of 4', BLUE, 15.5)


@pic('F1 stays close to the smaller one', 600, 210)
def harmonic(s):
    bars(s, 30, 18, [('precision', 1, SKY, '1'), ('recall', .1, ROSE, '0.1'), ('ordinary mean', .55, SAND, '0.55'), ('F1', f1(1, .1), WOOD, '0.18')], 380, 32, 14, 15, 115)


@pic('True names and found names', 640, 200)
def ex65(s):
    xs = dict(zip(('Ada Obi', 'First Bank', 'Port Harcourt', 'Fish', 'Kano'), (118, 238, 366, 478, 572)))
    s.t(8, 45, 'true', INK, 14, 'start'), s.t(8, 155, 'found', INK, 14, 'start')
    for t, k in TRUE6:
        box(s, xs[t] - 56 if t != 'Kano' else 530, 22, 112 if t != 'Kano' else 84, 36, t, NC[k], size=15)
    for t, k in FOUND6:
        x = xs['Ada Obi' if t == 'Ada' else t]
        w = {'Ada': 60, 'Fish': 62, 'Kano': 84}.get(t, 112)
        ok = (t, k) in TRUE6
        box(s, x - w / 2, 132, w, 36, t, NC[k], size=15, edge=GREEN if ok else RED)
        s.line(x, 62, x, 128, GREEN, 4) if ok else cross(s, x, 95 if t == 'Ada' else 110)


@pic('Two hundred tokens', 600, 230)
def lazy(s):
    names6 = {23, 24, 61, 87, 88, 89, 130, 131, 155, 156, 181, 182}
    assert len(names6) == 12
    for k in range(200):
        x, y = 50 + k % 25 * 20, 14 + k // 25 * 20
        s.rect(x, y, 17, 17, '#fdba74' if k in names6 else '#e5e7eb', INK if k in names6 else 'none', 1.6)
    s.t(180, 206, '188 grey: O, and right', GREY, 15), s.t(430, 206, '12 orange: names, all missed', ORANGE, 15)


@pic('Three limits of lists and clues', 600, 150)
def nerlimits(s):
    cards(s, (('new names', ["Iya Basira's shop", 'on no list'], ROSE), ('lost capitals', ['i saw ada', 'in kano'], WOOD), ('names in names', ['(Lagos) State', 'University'], LILAC)))


# ------------------------------------------------------------------ 07
FC = {'start': SAND, 'end': SAND, 'i': SKY, 'you': SKY, 'want': LILAC, 'eat': LILAC, 'jollof': WOOD, 'rice': WOOD, 'beans': WOOD}


@pic('What comes next?', 600, 200)
def nextword(s):
    s.t(100, 105, 'I want jollof …', INK, 18)
    for i, (t, v) in enumerate((('rice', .7), ('spaghetti', .1), ('from', .06), ('today', .04))):
        y = 24 + i * 42
        arrow(s, 180, 99, 226, y + 14, GREY, 1.8), bars(s, 225, y, [(t, v, WOOD if not i else SAND, f'{v}')], 300, 28, 0, 15, 85)


@pic('The keyboard guesses', 600, 250)
def phone(s):
    s.add(f'<rect x="170" y="8" width="260" height="234" rx="20" fill="#f8fafc" stroke="{INK}" stroke-width="3"/>')
    s.rect(188, 30, 224, 44, WHITE, GREY, 1.5), s.t(202, 58, 'good|', INK, 18, 'start')
    for i, t in enumerate(('night', 'morning', 'luck')):
        box(s, 188 + i * 76, 86, 72, 34, t, WOOD if i == 1 else SKY, size=14.5)
    for j, ks in enumerate(('qwertyuiop', 'asdfghjkl', 'zxcvbnm')):
        for i, k in enumerate(ks):
            x = 300 - len(ks) * 11 + i * 22
            s.rect(x + 1.5, 134 + j * 32, 19, 26, WHITE, GREY, 1.2), s.t(x + 11, 152 + j * 32, k, INK, 13)
    arrow(s, 500, 103, 424, 103, ORANGE, 3), s.t(510, 98, 'its three', ORANGE, 15, 'start'), s.t(510, 118, 'guesses', ORANGE, 15, 'start')


@pic('Same sound, two sentences', 600, 170)
def eye(s):
    for i, h in enumerate((10, 26, 40, 18, 34, 50, 24, 38, 14, 28, 8)):
        s.line(30 + i * 13, 85 - h, 30 + i * 13, 85 + h, BLUE, 5)
    s.t(95, 158, 'one sound', GREY, 15)
    for y, t, ok in ((46, 'I want rice', True), (124, 'eye want rice', False)):
        arrow(s, 176, 85 + (y - 85) * .3, 246, y, INK, 2.6), box(s, 252, y - 22, 170, 44, t, MINT if ok else ROSE, size=17)
        (tick if ok else cross)(s, 450, y), s.t(474, y + 5, 'likely' if ok else 'very unlikely', GREEN if ok else RED, 15, 'start')


@pic('Each word looks back at all the others', 600, 190)
def chain(s):
    xs = (110, 300, 490)
    for i, (x, t, p) in enumerate(zip(xs, ('i', 'want', 'rice'), ('P(i)', 'P(want | i)', 'P(rice | i want)'))):
        box(s, x - 50, 90, 100, 44, t, FC[t], size=18), s.t(x, 164, p, INK, 15)
        for j in range(i):
            h = 88 - 28 * (i - j)
            s.path(f'M {x - 12 + 14 * j} 86 Q {(x + xs[j]) / 2} {h - 24 * (i - j)} {xs[j] + 22} 82', ORANGE, 2.2), arrow(s, xs[j] + 27, 77, xs[j] + 20, 86, ORANGE, 2.2)
    for x in (205, 395):
        s.t(x, 170, '×', INK, 20)


def words7(s, y, line, size=15, h=32, x=None, edge=INK, gap=7, fills=None):
    w = line.split()
    return row(s, y, w, fills or [FC[u] for u in w], size, h, gap, x, edge)


@pic('A sliding window', 600, 230)
def ngrams(s):
    w = 'start i want jollof rice end'.split()
    for k in range(3):
        y = 20 + k * 72
        xs = [70 + i * 92 for i in range(6)]
        for i, (x, t) in enumerate(zip(xs, w)):
            on = i in (k, k + 1)
            box(s, x - 38, y, 76, 32, t, FC[t] if on else WHITE, INK if on else GREY, 15.5, INK if on else '#cbd5e1')
        s.add(f'<rect x="{xs[k] - 44}" y="{y - 7}" width="180" height="46" rx="8" fill="none" stroke="{ORANGE}" stroke-width="3.5"/>')
        if k < 2:
            arrow(s, xs[k] + 46, y + 44, xs[k] + 92, y + 60, ORANGE, 2.6)


@pic('Five bigrams, four trigrams', 600, 330)
def ex71(s):
    w = 'start i want jollof rice end'.split()
    s.t(150, 24, '5 bigrams', INK, 16), s.t(440, 24, '4 trigrams', INK, 16)
    for n, x0, dx in ((2, 150, 72), (3, 440, 72)):
        for j, g in enumerate(grams(w, n)):
            for i, t in enumerate(g):
                box(s, x0 + (i - n / 2) * dx, 40 + j * 56, dx - 4, 34, t, FC[t], size=15)


@pic('How far does the model look back?', 600, 210)
def lookback(s):
    xs = [80 + i * 110 for i in range(5)]
    for i, (x, t) in enumerate(zip(xs, 'today i really want ?'.split())):
        on = i >= 3
        box(s, x - 46, 26, 92, 42, t, WOOD if i == 4 else LILAC if on else '#f3f4f6', INK if on else '#9ca3af', 17, INK if on else '#cbd5e1')
    for n, t, x, y, c in ((1, 'bigram model', xs[4] - 14, 102, GREEN), (2, 'trigram model', xs[4] + 16, 156, BLUE)):
        s.path(f'M {x} 74 V {y} H {xs[4 - n]}', c, 3), arrow(s, xs[4 - n], y, xs[4 - n], 74, c, 3), s.t((x + xs[4 - n]) / 2, y + 20, t, c, 15)


@pic('What comes after want', 600, 190)
def bigram(s):
    node(s, 130, 95, 'want', 34, LILAC)
    for y, t in ((36, 'rice'), (95, 'jollof'), (154, 'beans')):
        n = AFTER['want'][t]
        arrow(s, 168, 95 + (y - 95) * .35, 346, y, ORANGE if n == 2 else INK, 2 + n), box(s, 352, y - 20, 90, 40, t, WOOD, size=17), s.t(256, 95 + (y - 95) * .68 - 9, f'{n} of 4', INK, 15), s.t(456, y + 6, f'{bi(t, "want")}', INK, 17, 'start')


@pic('Counting in five orders', 600, 260)
def ex72(s):
    for j, line in enumerate(ORDERS):
        w = ['start', *line.split(), 'end']
        for i, t in enumerate(w):
            hot = t == 'want' or (t == 'jollof' and w[i - 1] == 'want')
            box(s, 60 + i * 82, 14 + j * 48, 76, 34, t, WOOD if hot and t == 'jollof' else LILAC if hot else WHITE, INK if hot else GREY, 15.5, ORANGE if hot and t == 'jollof' else INK if hot else '#cbd5e1')


@pic('A map of the words', 640, 250)
def wordmap(s):
    P7 = dict(start=(46, 140), i=(150, 80), you=(150, 210), want=(280, 80), eat=(280, 210), jollof=(405, 98), beans=(450, 34), rice=(500, 210), end=(596, 120))
    for a, c in AFTER.items():
        for b in c:
            link(s, *P7[a], *P7[b], ORANGE if bi(b, a) == 1 else INK, 1.4 + 2.4 * bi(b, a), 28)
            (x1, y1), (x2, y2) = P7[a], P7[b]
            dx, dy = {('start', 'i'): (-14, -6), ('start', 'you'): (-14, 14), ('you', 'want'): (-16, -4), ('want', 'rice'): (-10, 18), ('jollof', 'rice'): (18, -4), ('want', 'beans'): (0, -10), ('want', 'jollof'): (6, -6), ('rice', 'end'): (18, 14)}.get((a, b), (0, -10))
            s.t((x1 + x2) / 2 + dx, (y1 + y2) / 2 + dy, f'{bi(b, a):g}', INK, 14)
    for t, (x, y) in P7.items():
        node(s, x, y, t, 27, FC[t])


@pic('Two sentences, two scores', 640, 230)
def ex73(s):
    for r, line in enumerate(('i want rice', 'you want beans')):
        y, xs = 60 + r * 112, [44 + i * 112 for i in range(5)]
        for i, t in enumerate(['start', *line.split(), 'end']):
            node(s, xs[i], y, t, 28, FC[t])
        for i, (a, b) in enumerate(steps(line)):
            link(s, xs[i], y, xs[i + 1], y, BLUE, 2.8, 30), s.t((xs[i] + xs[i + 1]) / 2, y - 14, f'{bi(b, a):g}', BLUE, 15)
        s.t(530, y + 7, f'= {lm(line):.2f}', GREEN, 20, 'start')


@pic('Two words back', 600, 230)
def ex74(s):
    for y, a, out in ((46, 'you want', ['jollof']), (150, 'i want', ['rice', 'jollof', 'beans'])):
        box(s, 50, y - 22, 130, 44, a, LILAC, size=17)
        for i, t in enumerate(out):
            v = y + (i - (len(out) - 1) / 2) * 50
            hot = t == 'jollof'
            arrow(s, 186, y + (v - y) * .3, 356, v, ORANGE if hot else INK, 5 if len(out) == 1 else 2.2), box(s, 362, v - 19, 96, 38, t, WOOD, size=16), s.t(474, v + 6, '1' if len(out) == 1 else f'{tri(t, *a.split()):.3f}', INK, 16, 'start')


@pic('Too many rows', 600, 190)
def ex75(s):
    for i, (t, k, e) in enumerate((('unigrams', 4, '10,000'), ('bigrams', 8, '100,000,000'), ('trigrams', 12, '1,000,000,000,000'))):
        s.t(110, 42 + i * 52, t, INK, 16, 'end')
        s.rect(122, 22 + i * 52, k * 22, 32, (MINT, WOOD, ROSE)[i], INK, 1.8), s.t(132 + k * 22, 43 + i * 52, e, INK, 15, 'start')
    s.t(300, 180, 'the bar grows with the number of zeros', GREY, 14)


@pic('Always the biggest', 600, 190)
def greedy_(s):
    w = ['start', *greedy().split(), 'end']
    xs = [48 + i * 100 for i in range(6)]
    for i, (a, b) in enumerate(zip(w, w[1:])):
        link(s, xs[i], 60, xs[i + 1], 60, GREEN, 4.5, 30), s.t((xs[i] + xs[i + 1]) / 2, 42, f'{bi(b, a):g}', GREEN, 15)
        for j, (t, _) in enumerate((x for x in AFTER[a].items() if x[0] != b)):
            y = 120 + 44 * j
            s.line(xs[i] + 14, 84, xs[i + 1] - 34, y, '#cbd5e1', 2), box(s, xs[i + 1] - 32, y - 15, 64, 32, t, '#f3f4f6', GREY, 14.5, '#cbd5e1'), s.t(xs[i + 1] + 38, y + 6, f'{bi(t, a):g}', GREY, 13.5, 'start')
    for x, t in zip(xs, w):
        node(s, x, 60, t, 27, FC[t])


@pic('Three limits of n-grams', 600, 150)
def nglimits(s):
    cards(s, (('new pairs', ['i eat', 'never seen, so 0'], ROSE), ('a short memory', ['keys … … are', 'too far back'], LILAC), ('no meaning', ['yam and beans?', 'just two words'], WOOD)))


# ------------------------------------------------------------------ 08
def robot(s, x, y, calm, c):
    s.line(x, y - 44, x, y - 30, INK, 2.4), s.circle(x, y - 47, 5, c, INK), s.rect(x - 32, y - 30, 64, 52, c, INK, 2.2)
    for d in (-13, 13):
        s.circle(x + d, y - 10, 4 if calm else 8, INK if calm else WHITE, INK)
        if not calm:
            s.circle(x + d, y - 10, 3, INK)
    s.path(f'M {x - 12} {y + 9} q 12 8 24 0', INK, 2.6) if calm else s.add(f'<ellipse cx="{x}" cy="{y + 11}" rx="6" ry="7" fill="{INK}"/>')


@pic('Calm and surprised', 600, 230)
def surprise(s):
    for y, calm, c, hs, t in ((62, True, MINT, (.8, .7, .9, .8), 'a good model'), (172, False, ROSE, (.1, .05, .2, .08), 'a bad model')):
        robot(s, 60, y, calm, c), s.t(104, y - 30, t, INK, 15, 'start')
        for i, (w, h) in enumerate(zip('the goat ate grass'.split(), hs)):
            x = 130 + i * 118
            s.t(x + 40, y + 34, w, INK, 16), s.rect(x + 2, y - 4, 76, 14, WHITE, GREY, 1.4), s.rect(x + 2, y - 4, 76 * h, 14, GREEN if calm else RED), s.t(x + 40, y - 12, ('no surprise', 'ah!')[not calm], GREY, 13)


@pic('Practice and exam', 600, 220)
def exam(s):
    for i in range(4):
        s.rect(70 + i * 8, 44 - i * 7, 130, 140, WHITE, INK, 2)
    for i in range(4):
        s.t(108, 58 + i * 32, f'{i + 1}.', INK, 15), s.line(120, 53 + i * 32, 182, 53 + i * 32, '#9ca3af', 3), tick(s, 206, 52 + i * 32)
    s.t(160, 210, 'practice: with the answers', GREY, 15)
    s.rect(370, 60, 170, 105, SAND, INK, 2.4), s.path('M 370 60 L 455 122 L 540 60', INK, 2.4), s.t(455, 152, 'EXAM', INK, 17)
    s.path('M 443 104 v -10 a 12 12 0 0 1 24 0 v 10', INK, 3.4), s.rect(436, 104, 38, 28, WOOD, INK, 2), s.circle(455, 116, 4, INK)
    s.t(455, 210, 'exam: locked away', GREY, 15)


@pic('The whole phone, or the model alone', 600, 230)
def twoways(s):
    s.t(16, 24, 'extrinsic', ORANGE, 16, 'start')
    s.add(f'<rect x="120" y="14" width="250" height="92" rx="14" fill="#f8fafc" stroke="{INK}" stroke-width="2.6"/>')
    box(s, 134, 38, 66, 40, 'sound', WHITE), arrow(s, 203, 58, 222, 58, INK), box(s, 226, 38, 66, 40, 'model', WOOD), arrow(s, 295, 58, 314, 58, INK), box(s, 318, 38, 42, 40, 'text', WHITE)
    s.t(245, 98, 'the phone', GREY, 13.5), arrow(s, 376, 58, 424, 58, ORANGE, 3), box(s, 430, 34, 156, 48, ['count the mistakes', 'of the phone'], '#ffedd5', size=13.5)
    s.t(16, 154, 'intrinsic', BLUE, 16, 'start'), box(s, 120, 150, 100, 48, 'new text', WHITE), arrow(s, 224, 174, 252, 174, INK), box(s, 256, 150, 80, 48, 'model', WOOD), arrow(s, 340, 174, 424, 174, BLUE, 3), box(s, 430, 150, 156, 48, 'how surprised?', SKY)


@pic('Training, development, test', 600, 170)
def split3(s):
    for x, w, t, c, n, m in ((20, 400, 'training set', MINT, 'count here', 220), (420, 80, 'dev', WOOD, 'try ideas here', 452), (500, 80, 'test', ROSE, 'open once', 548)):
        s.rect(x, 40, w, 60, c, INK, 2.2), s.t(x + w / 2, 76, t, INK, 17), s.t(m, 128 if t != 'dev' else 150, n, GREY, 14.5)
    s.line(460, 103, 455, 134, GREY, 1.6)
    s.path('M 532 28 v -7 a 8 8 0 0 1 16 0 v 7', INK, 2.8), s.rect(527, 26, 26, 19, WOOD, INK, 1.8)


@pic('Six hundred sentences', 600, 130)
def ex81(s):
    for x, n, t, c in ((30, 480, 'training: 480', MINT), (462, 60, '60', WOOD), (516, 60, '60', ROSE)):
        s.rect(x, 30, n * .9, 50, c, INK, 2.2), s.t(x + n * .45, 61, t, INK, 17)
    s.t(489, 104, 'dev', GREY, 15), s.t(543, 104, 'test', GREY, 15), s.t(246, 104, '80% of 600', GREY, 15)


def crossing(s, x, y, n, reach=88, spread=100, c=ORANGE, w=5):
    """A person at the left, and n equal roads."""
    for i in range(n):
        v = y + (i - (n - 1) / 2) * (spread / max(n - 1, 1))
        s.line(x, y, x + reach, v, '#cbd5e1', w + 3), arrow(s, x, y, x + reach, v, c, 1.8)
    s.ball(x, y, 9, fill=WOOD)


@pic('One road, two roads, ten roads', 600, 190)
def roads(s):
    for i, (n, t) in enumerate(((1, 'not puzzled'), (2, 'a little puzzled'), (10, 'very puzzled'))):
        x = 50 + i * 200
        crossing(s, x, 74, n, 100, 70 if n == 2 else 110, w=5 if n < 3 else 2), s.t(x + 50, 154, f'perplexity {n}', INK, 16), s.t(x + 50, 176, t, GREY, 14)


@pic('Turn it round, then share it', 600, 170)
def ppformula(s):
    for x, w, t, n, c in ((14, 130, 'P = 1/16', 'a small probability', ROSE), (234, 110, '16', 'a big puzzle', WOOD), (434, 150, '2 for each word', 'the perplexity', MINT)):
        box(s, x, 54, w, 50, t, c, size=17), s.t(x + w / 2, 130, n, GREY, 14)
    for x, a, b in ((148, 'one divided', 'by P'), (348, 'fourth root', '(N = 4)')):
        arrow(s, x, 79, x + 80, 79, INK, 3), s.t(x + 40, 28, a, BLUE, 13.5), s.t(x + 40, 46, b, BLUE, 13.5)
    s.t(509, 158, '2 × 2 × 2 × 2 = 16', INK, 14)


@pic('Ten roads at every digit', 600, 190)
def ex82(s):
    for i, d in enumerate('4071'):
        x = 30 + i * 145
        for k in range(10):
            on = str(k) == d
            y = 14 + k * 14
            s.line(x, 77, x + 80, y, GREEN if on else '#cbd5e1', 3.4 if on else 1.6), s.t(x + 90, y + 5, k, GREEN if on else GREY, 13)
        s.ball(x, 77, 9, fill=WOOD), s.t(x + 46, 178, '0.1', INK, 16)


@pic('A new order', 600, 190)
def ex83(s):
    for i, ((a, b), p) in enumerate(zip(steps('you want beans'), BEANS)):
        x = 40 + i * 82
        s.rect(x, 130 - 100 * p, 54, 100 * p, FC[b], INK, 2), s.t(x + 27, 122 - 100 * p, f'{p:g}', INK, 15), s.t(x + 27, 152, b, INK, 15)
    s.line(30, 130, 350, 130, INK, 2), arrow(s, 372, 85, 412, 85, INK, 3), crossing(s, 445, 80, 2, 105, 64), s.t(500, 152, 'about 2 roads', INK, 15), s.t(500, 176, 'perplexity 2.11', GREEN, 16)


@pic('One divided by P', 600, 280)
def ex84(s):
    p = Plot(s, (80, 30, 440, 200), (0, 1), (0, 40), (0, .25, .5, .75, 1), (0, 10, 20, 30, 40), 'P')
    p.curve(lambda x: 1 / x if x > .001 else None, .0251, 1, BLUE, 3.4), p.dot(.05, 20, '1/0.05 = 20', GREEN, 14, 5)
    s.t(120, 24, 'up and up, without end', RED, 15, 'start'), s.t(300, 268, 'the probability of the text', GREY, 14)


@pic('Surprise in bits', 600, 290)
def bits(s):
    p = Plot(s, (80, 24, 440, 210), (0, 1), (0, 5), (0, .25, .5, .75, 1), (0, 1, 2, 3, 4, 5), 'p')
    p.curve(lambda x: -log2(x) if x > .001 else None, .0313, 1, ORANGE, 3.4)
    for x, t in ((1, '0 bits'), (.5, '1 bit'), (.25, '2 bits'), (.125, '3 bits')):
        p.dot(x, -log2(x), t, INK, 12 if x < 1 else -14, -8 if x < 1 else -14)
    s.t(300, 278, 'the probability that the model gave the word', GREY, 14)


@pic('The average surprise', 600, 220)
def ex85(s):
    for i, (n, t) in enumerate(((1, '1/2'), (2, '1/4'), (3, '1/8'), (2, '1/4'))):
        x = 90 + i * 95
        s.rect(x, 170 - n * 44, 60, n * 44, WOOD, INK, 2), s.t(x + 30, 194, t, INK, 16), s.t(x + 30, 162 - n * 44, f'{n} bit' + 's' * (n > 1), INK, 14.5)
    s.line(60, 170, 470, 170, INK, 2), s.line(60, 82, 470, 82, GREEN, 2.6, '7 5'), s.t(480, 78, 'average:', GREEN, 15, 'start'), s.t(480, 98, 'H = 2 bits', GREEN, 15, 'start')


@pic('A real test', 600, 170)
def wsj(s):
    bars(s, 10, 16, [('unigram', 962, ROSE, '962'), ('bigram', 170, WOOD, '170'), ('trigram', 109, MINT, '109')], .44, 36, 14, 16, 80)


@pic('Four questions', 640, 210)
def fair(s):
    for i, t in enumerate(('the same test text?', 'the same vocabulary?', 'the same tokens?', 'a really new text?')):
        y = 24 + i * 46
        s.rect(20, y, 26, 26, WHITE, INK, 2.2), tick(s, 34, y + 11), s.t(58, y + 19, t, INK, 16, 'start')
    for x, v, t, u, c in ((330, 1.27, 'i want jollof rice', 'seen before', ROSE), (490, 2.11, 'you want beans', 'new', MINT)):
        s.rect(x + 25, 150 - v * 52, 70, v * 52, c, INK, 2), s.t(x + 60, 142 - v * 52, f'{v}', INK, 16), s.t(x + 60, 172, t, INK, 14.5), s.t(x + 60, 194, u, GREY, 14)
    s.line(320, 150, 620, 150, INK, 2)


@pic('What perplexity does not tell', 600, 150)
def pplimits(s):
    cards(s, (('smooth, but false', ['Kano is the capital', 'of Nigeria'], ROSE), ('a better number', ['but the phone', 'is no better'], WOOD), ('no fixed scale', ['is 109 good?', 'compared to what?'], LILAC)))


# ------------------------------------------------------------------ 09
def nexts(s, x, base, k, H, w=30, gap=6, size=12.5, num=True):
    """Bars for every word that can come after i."""
    for i, b in enumerate(NEXT):
        v, u = bi(b, 'i', k), x + i * (w + gap)
        new = not AFTER['i'][b]
        if v:
            s.rect(u, base - v * H, w, v * H, WOOD if new else MINT, INK, 1.8)
        else:
            s.line(u, base - 2, u + w, base - 2, RED, 3)
        s.t(u + w / 2, base + 18, b, INK, size)
    s.line(x - 6, base, x + 8 * (w + gap), base, INK, 2)


@pic('Holes and small bars', 640, 240)
def smooth(s):
    nexts(s, 16, 190, 0, 140), nexts(s, 346, 190, 1, 140), arrow(s, 306, 120, 336, 120, INK, 3)
    s.t(160, 26, 'before: one tower, seven holes', RED, 15), s.t(484, 26, 'after: no holes', GREEN, 15), s.t(320, 232, 'which word comes after i?', GREY, 14)


def plate(s, x, y, fill=WOOD, r=44, soup=1.0):
    s.add(f'<ellipse cx="{x}" cy="{y}" rx="{r}" ry="{r * .42:.1f}" fill="{WHITE}" stroke="{INK}" stroke-width="2.2"/>')
    if soup:
        s.add(f'<ellipse cx="{x}" cy="{y}" rx="{r * .74 * soup:.1f}" ry="{r * .28 * soup:.1f}" fill="#f59e0b" stroke="{INK}" stroke-width="1.4"/>')


@pic('A spoon from every plate', 600, 230)
def soup(s):
    s.rect(20, 172, 380, 12, '#b45309', INK, 2)
    for x in (80, 210, 340):
        person(s, x, 74, SKY), plate(s, x, 150, soup=.86)
        s.path(f'M {x + 22} 132 Q {(x + 520) / 2} {-10 + (x - 80) * .2} 508 128', ORANGE, 2, dash='6 5')
    arrow(s, 500, 116, 510, 130, ORANGE, 2.6)
    s.rect(478, 172, 104, 12, '#b45309', INK, 2), plate(s, 530, 150, soup=.6), person(s, 566, 74, MINT)
    s.t(210, 212, 'the pairs that we have seen', GREY, 15), s.t(530, 212, 'the visitor', GREEN, 15)


@pic('Mostly empty', 600, 240)
def sparse(s):
    full = {(3, 2), (7, 5), (12, 1), (18, 8), (21, 3), (9, 9), (15, 6), (1, 7), (24, 5), (5, 0), (17, 2)}
    for i in range(27):
        for j in range(10):
            s.rect(100 + i * 18, 34 + j * 18, 16, 16, GREEN if (i, j) in full else '#f1f5f9', '#cbd5e1', 1)
    s.t(340, 22, 'the next word', GREY, 14), s.t(48, 126, 'the old', GREY, 14), s.t(48, 144, 'word', GREY, 14)
    s.t(190, 234, 'green: seen', GREEN, 15), s.t(420, 234, 'grey: impossible, or not yet?', GREY, 15)


@pic('One extra count for everybody', 640, 190)
def addone(s):
    for i, b in enumerate(NEXT):
        x, n = 18 + i * 77, AFTER['i'][b]
        s.t(x + 34, 30, b, INK, 15.5), box(s, x, 42, 68, 34, str(n), MINT if n else ROSE, size=17), s.t(x + 34, 98, '+ 1', ORANGE, 16), box(s, x, 108, 68, 34, str(n + 1), WOOD, size=17)
    s.t(320, 174, '3 counts have become 3 + 8 = 11', INK, 16)


@pic('A new arrow', 600, 160)
def ex91(s):
    for x, t, k in ((60, 'before', 0), (360, 'after', 1)):
        node(s, x, 86, 'i', 28, SKY), node(s, x + 170, 86, 'eat', 28, LILAC), s.t(x + 85, 26, t, GREY, 15)
        if k:
            link(s, x, 86, x + 170, 86, GREEN, 4, 30), s.t(x + 85, 74, '1/11', GREEN, 17), s.t(x + 85, 112, '0.091', GREEN, 15)
        else:
            s.line(x + 32, 86, x + 138, 86, RED, 2, '6 6'), cross(s, x + 85, 86, 10), s.t(x + 85, 122, '0', RED, 17)
    arrow(s, 280, 86, 312, 86, INK, 3)


@pic('Eleven slices', 600, 170)
def ex92(s):
    x = 25
    for b in ['want'] * 4 + [b for b in NEXT if b != 'want']:
        s.rect(x, 56, 50, 52, MINT if b == 'want' else WOOD, INK, 1.8)
        if b != 'want':
            s.t(x + 25, 87, b, INK, 14)
        x += 50
    s.rect(98, 66, 54, 32, MINT), s.t(125, 88, 'want', INK, 18), s.t(125, 36, '4 of 11', GREEN, 16), s.t(400, 36, '7 words, 1 of 11 each', ORANGE, 16), s.t(300, 142, 'together: 11 of 11, exactly one full pot', INK, 15)


@pic('The bridge is repaired', 640, 190)
def ex93(s):
    w, xs = ['start', 'i', 'eat', 'rice', 'end'], [50 + i * 135 for i in range(5)]
    for i, (a, b) in enumerate(steps('i eat rice')):
        new = not AFTER[a][b]
        link(s, xs[i], 70, xs[i + 1], 70, GREEN if new else BLUE, 5 if new else 2.8, 30), s.t((xs[i] + xs[i + 1]) / 2, 54, ('4/13', '1/11', '2/9', '5/12')[i], GREEN if new else BLUE, 16)
    for x, t in zip(xs, w):
        node(s, x, 70, t, 28, FC[t])
    s.t(252, 116, 'it was 0', RED, 14), s.t(320, 160, 'P = 0.00259, so the perplexity is 4.43', INK, 17)


@pic('Far too much', 600, 230)
def toomuch(s):
    s.line(100, 180, 520, 180, INK, 2)
    for x, v, t, u in ((170, .5, 'no smoothing', '0.5'), (370, 51 / 10100, 'add-one', '0.00505')):
        s.rect(x, 180 - 220 * v, 90, 220 * v, MINT if v == .5 else ROSE, INK, 2), s.t(x + 45, 170 - 220 * v, u, INK, 16), s.t(x + 45, 204, t, INK, 15)
    s.t(300, 24, 'morning after good, with a vocabulary of 10,000 words', GREY, 14)


@pic('Three sizes of spoon', 600, 230)
def ex94(s):
    for j, (w, c) in enumerate((('want', MINT), ('eat', WOOD))):
        x0 = 70 + j * 280
        s.line(x0 - 20, 176, x0 + 220, 176, INK, 2), s.t(x0 + 100, 24, f'{w} after i', INK, 16)
        for i, k in enumerate((0, .1, 1)):
            v = bi(w, 'i', k)
            s.rect(x0 + i * 72, 176 - 116 * v, 54, max(116 * v, .5), c, INK, 1.8), s.t(x0 + i * 72 + 27, 168 - 116 * v, f'{v:.3f}' if 0 < v < 1 else f'{v:g}', INK, 14.5), s.t(x0 + i * 72 + 27, 198, ('none', 'k = 0.1', 'k = 1')[i], GREY, 14)


@pic('Two ways to use the unigram', 600, 230)
def backoff(s):
    s.t(145, 24, 'backoff', INK, 16), s.t(450, 24, 'interpolation', INK, 16), s.line(300, 16, 300, 214, '#cbd5e1', 2)
    box(s, 20, 46, 110, 38, 'bigram', SKY, size=16), cross(s, 160, 65), s.t(180, 70, 'never seen', RED, 14, 'start')
    arrow(s, 75, 88, 75, 146, ORANGE, 3.4), s.t(90, 122, 'step back', ORANGE, 14.5, 'start'), box(s, 20, 152, 110, 38, 'unigram', WOOD, size=16), tick(s, 160, 170)
    box(s, 325, 46, 110, 38, 'bigram', SKY, size=16), box(s, 465, 46, 110, 38, 'unigram', WOOD, size=16)
    arrow(s, 380, 88, 430, 134, INK, 3), arrow(s, 520, 88, 470, 134, INK, 3), box(s, 395, 140, 110, 50, 'both', MINT, size=17)


@pic('Seven cups and three cups', 600, 210)
def interp(s):
    for i in range(10):
        x = 22 + i * 36
        s.poly([(x, 60), (x + 28, 60), (x + 23, 100), (x + 5, 100)], SKY if i < 7 else WOOD, INK, 1.8)
    s.t(144, 40, 'bigram: 7 cups', BLUE, 16), s.t(330, 40, 'unigram: 3 cups', ORANGE, 16)
    arrow(s, 392, 80, 442, 80, INK, 3.4)
    s.poly([(456, 40), (556, 40), (544, 160), (468, 160)], WHITE), s.poly([(465, 126), (547, 126), (544, 160), (468, 160)], SKY, 'none', 0)
    s.poly([(456.5, 45), (555.5, 45), (550, 100), (462, 100)], WOOD, 'none', 0), s.poly([(462, 78), (552.3, 78), (544, 160), (468, 160)], SKY, 'none', 0)
    s.poly([(456, 40), (556, 40), (544, 160), (468, 160)], 'none'), s.path('M 554 66 q 34 4 -4 58', INK, 3)
    s.t(196, 146, '0.7 × bigram + 0.3 × unigram', INK, 17), s.t(506, 188, 'one full jug', GREEN, 15)


@pic('Two parts in every bar', 600, 200)
def ex95(s):
    for y, w, a, b in ((30, 'want', .7, '0.7 + 0.0545 = 0.7545'), (110, 'eat', 0, '0 + 0.0136 = 0.0136')):
        u = .3 * SINGLE[w] / 22
        s.t(80, y + 27, w, INK, 17, 'end')
        if a:
            s.rect(92, y, a * 330, 40, SKY, INK, 1.8)
        s.rect(92 + a * 330, y, u * 330, 40, WOOD, INK, 1.8), s.t(104 + (a + u) * 330, y + 26, b, INK, 15, 'start')
    s.rect(150, 172, 16, 16, SKY, INK), s.t(174, 186, 'from the bigram', GREY, 14, 'start'), s.rect(330, 172, 16, 16, WOOD, INK), s.t(354, 186, 'from the unigram', GREY, 14, 'start')


@pic('One friend, many friends', 600, 230)
def friends(s):
    node(s, 60, 100, 'Port', 28, SKY), link(s, 60, 100, 210, 100, INK, 9, 32), s.t(130, 80, '300', INK, 15), box(s, 214, 80, 90, 40, 'Harcourt', ROSE, size=16), s.t(180, 206, '1 friend', RED, 16)
    for i, t in enumerate(('want', 'eat', 'jollof', 'cook', '…')):
        y = 26 + i * 38
        s.t(384, y + 5, t, INK, 15), arrow(s, 414, y, 496, 100 + (y - 100) * .28, INK, 2)
    box(s, 502, 80, 76, 40, 'rice', MINT, size=17), s.t(490, 222, '40 friends', GREEN, 16)


@pic('A seat for strangers', 640, 210)
def unk(s):
    for i, t in enumerate(('rice', 'beans', 'jollof', 'UNK')):
        x, c = 210 + i * 105, WOOD if t == 'UNK' else SKY
        s.rect(x, 60, 76, 62, c, INK, 2.2), s.rect(x - 4, 122, 84, 16, c, INK, 2.2), s.line(x + 4, 138, x + 4, 172, INK, 4), s.line(x + 72, 138, x + 72, 172, INK, 4), s.t(x + 38, 97, t, INK, 17)
    person(s, 80, 86, MINT), s.t(80, 160, 'amala', GREEN, 17)
    s.path('M 110 70 Q 330 -30 550 44', ORANGE, 3), arrow(s, 546, 41, 562, 52, ORANGE, 3), s.t(320, 200, 'no seat with this name? Sit on UNK.', GREY, 15)


@pic('From easy to good', 640, 240)
def ladder(s):
    for i, (t, c) in enumerate((('add-one', ROSE), ('add-k', '#ffedd5'), ('backoff', WOOD), ('interpolation', SKY), ('Kneser-Ney', MINT))):
        x, h = 15 + i * 123, 44 + i * 36
        s.rect(x, 226 - h, 118, h, c, INK, 2), s.t(x + 59, 226 - h + 27, t, INK, 15.5)
    s.t(20, 40, 'better for n-grams', GREEN, 15, 'start'), arrow(s, 160, 36, 250, 20, GREEN, 3)


# ------------------------------------------------------------------ 10
LC = dict(S=SAND, NP=SKY, VP=ROSE, PP=LILAC, D=WHITE, N=WHITE, V=WHITE, P=WHITE)


def tree(s, t, x1, x2, top, step, bottom=None, hot=(), size=15, word=15):
    """A constituency tree with its words in one row at the bottom. hot = groups with an orange edge."""
    n, k = len(leaves(t)), [0]
    dx = (x2 - x1) / n
    deep = lambda u: 1 if len(u) == 2 else 1 + max(deep(u[1]), deep(u[2]))  # noqa: E731
    floor = bottom or top + step * deep(t)
    out = []

    def go(u, d):
        y = top + d * step
        if len(u) == 2:
            x = x1 + (k[0] + .5) * dx
            k[0] += 1
            y = floor - step * .82
            s.line(x, y, x, floor - 14, GREY, 1.6), s.t(x, floor, u[1], INK, word)
        else:
            (a, ya), (b, yb) = go(u[1], d + 1), go(u[2], d + 1)
            x = (a + b) / 2
            on = ' '.join(leaves(u)) in hot
            for v, z in ((a, ya), (b, yb)):
                s.line(x, y, v, z, ORANGE if on else INK, 3 if on else 1.8)
        w = 20 + 9 * len(u[0])
        out.append((x, y, w, u[0], ' '.join(leaves(u)) in hot))
        return x, y
    go(t, 0)
    for x, y, w, lab, on in out:
        box(s, x - w / 2, y - 13, w, 26, lab, LC[lab], size=size, edge=ORANGE if on else INK)


def man(s, x, y, c, name_, big=1.0):
    s.ball(x, y, 13 * big, fill=WOOD), s.path(f'M {x - 17 * big} {y + 46 * big} Q {x} {y + 4 * big} {x + 17 * big} {y + 46 * big} Z', INK, 2, c), s.t(x, y + 64 * big, name_, INK, 14.5)


def torch_(s, x, y, beam=True, d=1):
    if beam:
        s.poly([(x + 22 * d, y - 6), (x + 120 * d, y - 30), (x + 120 * d, y + 30), (x + 22 * d, y + 6)], '#fef9c3', 'none', 0)
    s.rect(min(x, x + 16 * d), y - 4, 16, 9, INK), s.poly([(x + 16 * d, y - 4), (x + 24 * d, y - 9), (x + 24 * d, y + 10), (x + 16 * d, y + 5)], RED)


@pic('Who has the torch?', 600, 220)
def torch(s):
    torch_(s, 92, 74), man(s, 70, 54, SKY, 'the boy'), man(s, 232, 54, MINT, 'the man'), s.t(150, 170, 'the boy has it', INK, 16), s.t(150, 194, 'he sees with the torch', GREY, 14)
    s.line(300, 16, 300, 204, '#cbd5e1', 2)
    s.line(392, 50, 498, 50, BLUE, 2, '6 6'), man(s, 370, 54, SKY, 'the boy'), man(s, 520, 54, MINT, 'the man'), torch_(s, 540, 76, False), s.t(450, 170, 'the man has it', INK, 16), s.t(450, 194, 'the boy sees that man', GREY, 14)


@pic('Bags in bags', 600, 230)
def suitcase(s):
    s.path('M 250 26 v -14 h 100 v 14', INK, 5), s.rect(60, 26, 480, 190, WOOD, INK, 2.6), s.t(74, 48, 'suitcase', INK, 15, 'start')
    s.rect(84, 60, 330, 140, SKY, INK, 2.2), s.t(98, 82, 'bigger bag', INK, 15, 'start'), s.rect(108, 94, 190, 92, ROSE, INK, 2.2), s.t(122, 115, 'small bag', INK, 15, 'start')
    box(s, 120, 130, 78, 38, 'soap', WHITE), box(s, 206, 130, 84, 38, 'toothbrush', WHITE, size=13), box(s, 312, 112, 88, 48, 'towel', WHITE), box(s, 432, 100, 90, 60, 'shoes', WHITE)


def under(s, x1, x2, y, t, c):
    s.path(f'M {x1} {y} v 9 H {x2} v -9', c, 2.6)
    if t:
        s.t((x1 + x2) / 2, y + 28, t, c, 15)


def strip(s, y, line, w=84, x0=None, size=16, fills=None):
    """Words in equal boxes. Gives back the left and right edge of each."""
    ws = line.split()
    x0 = (s.w - len(ws) * (w + 6)) / 2 if x0 is None else x0
    for i, u in enumerate(ws):
        box(s, x0 + i * (w + 6), y, w, 36, u, (fills or [WHITE] * 9)[i], size=size)
    return [(x0 + i * (w + 6), x0 + i * (w + 6) + w) for i in range(len(ws))]


@pic('The swap test', 600, 220)
def swap(s):
    e = strip(s, 60, COOK, 98)
    under(s, e[0][0], e[1][1], 102, 'she', GREEN), under(s, e[3][0], e[4][1], 102, 'it', GREEN), under(s, e[2][0], e[4][1], 144, 'did', GREEN)
    a, b = e[2][0], e[3][1]
    s.path(f'M {a} 54 v -9 H {b} v 9', RED, 2.6), s.t((a + b) / 2 - 12, 34, 'it', RED, 15), cross(s, (a + b) / 2 + 16, 28, 7)


@pic('Three constituents', 640, 150)
def ex101(s):
    e = strip(s, 26, 'the old man sold a goat in the market', 62, size=15.5)
    for i, j, t in ((0, 2, 'he'), (4, 5, 'it'), (6, 8, 'there')):
        under(s, e[i][0], e[j][1], 70, t, GREEN)


@pic('Four kinds of phrase', 640, 200)
def phrases(s):
    for i, (k, n, e) in enumerate((('S', 'sentence', 'the cook washed the pot'), ('NP', 'noun phrase', 'the pot'), ('VP', 'verb phrase', 'washed the pot'), ('PP', 'prepositional phrase', 'with the torch'))):
        x, y = 15 + i % 2 * 310, 12 + i // 2 * 92
        s.rect(x, y, 300, 82, LC[k], INK, 2), s.t(x + 34, y + 49, k, INK, 22), s.t(x + 180, y + 34, n, GREY, 14.5), s.t(x + 180, y + 60, e, INK, 16)


@pic('Opening a symbol', 600, 210)
def rule(s):
    box(s, 260, 14, 80, 38, 'NP', LC['NP'], size=18)
    for x, t, w in ((190, 'D', 'the'), (410, 'N', 'pot')):
        arrow(s, 300, 54, x + (12 if x < 300 else -12), 88, INK, 2.6), box(s, x - 34, 92, 68, 38, t, WHITE, size=18), arrow(s, x, 132, x, 160, ORANGE, 2.6), s.t(x, 184, w, INK, 18)
    s.t(16, 40, 'nonterminal', BLUE, 15, 'start'), s.t(16, 116, 'nonterminals', BLUE, 15, 'start'), s.t(16, 184, 'terminals', ORANGE, 15, 'start')


@pic('A rule that calls itself', 600, 200)
def recursive(s):
    for i, (w, t) in enumerate(((560, None), (370, None), (130, 'the man'))):
        x, y, h = 20 + i * 12, 14 + i * 26, 160 - i * 40
        s.rect(x, y, w - i * 12, h, (SKY, '#eff6ff', WHITE)[i], INK, 2.2), s.t(x + 20, y + 19, 'NP', BLUE, 15)
    s.t(108, 122, 'the man', INK, 17), box(s, 196, 80, 180, 50, 'with the torch', LILAC, size=17), box(s, 412, 72, 150, 66, 'in the park', LILAC, size=17)


@pic('The tree of a sentence', 600, 330)
def ex102(s):
    tree(s, cky(COOK)[1][0], 40, 560, 30, 72, 310, size=17, word=17)


@pic('Two trees for one sentence', 760, 404)
def ex103(s):
    for x, t, n, g in ((8, TREES[0], 'A: seen with the torch', 'saw the man with the torch'), (388, TREES[1], 'B: the man with the torch', 'the man with the torch')):
        tree(s, t, x, x + 364, 62, 54, 388, (g,), 14, 14.5), s.t(x + 182, 26, n, ORANGE, 17)
    s.line(380, 12, 380, 392, '#cbd5e1', 2)


@pic('How fast the trees multiply', 600, 240)
def manytrees(s):
    s.line(50, 190, 550, 190, INK, 2)
    for k, n in enumerate((1, 2, 5, 14, 42)):
        x = 72 + k * 96
        s.rect(x, 190 - n * 3.6, 60, n * 3.6, ROSE if k > 2 else MINT, INK, 1.8), s.t(x + 30, 182 - n * 3.6, n, INK, 17), s.t(x + 30, 212, k, INK, 15)
    s.t(300, 233, 'prepositional phrases at the end', GREY, 14), s.t(56, 34, 'number of trees', GREY, 14, 'start')


@pic('Three ways to open NP', 600, 180)
def pcfg(s):
    box(s, 50, 68, 90, 44, 'NP', LC['NP'], size=19)
    for y, t, p, e in ((32, 'D + N', .5, 'the pot'), (90, 'NP + PP', .2, 'the man with the torch'), (148, 'a name', .3, 'Ada')):
        arrow(s, 144, 90 + (y - 90) * .2, 266, y, INK, 1.4 + 6 * p), box(s, 272, y - 18, 100, 36, t, WHITE, size=16), s.t(204, 90 + (y - 90) * .62 - 10, p, ORANGE, 16), s.t(386, y + 5, e, GREY, 15, 'start')


@pic('Tree A wins', 600, 190)
def ex104(s):
    bars(s, 6, 34, [('tree A', .03, MINT, '0.03'), ('tree B', .015, ROSE, '0.015')], 9000, 44, 30, 16, 66)
    s.t(98, 62, 'VP → VP PP: 0.4', INK, 15, 'start')
    s.rect(300, 116, 170, 28, WHITE), s.t(310, 135, 'NP → NP PP: 0.2', INK, 15, 'start')


@pic('Two cuts for three words', 600, 200)
def ckycut(s):
    for x, a, b, t in ((40, 1, 2, 'V + NP: the rule fits'), (330, 2, 1, 'nothing + N')):
        ws, y = 'washed the pot'.split(), 60
        w = 70
        for i, u in enumerate(ws):
            box(s, x + i * w + (18 if i >= a else 0), y, w, 40, u, MINT if a == 1 else '#f3f4f6', size=15.5)
        c = x + a * w + 9
        s.line(c, 40, c, 120, ORANGE, 3, '6 4'), s.t(x + 112, 30, f'cut: {a} and {b}', ORANGE, 15.5), s.t(x + 112, 156, t, GREEN if a == 1 else RED, 16)
        (tick if a == 1 else cross)(s, x + 112, 180)


@pic('A staircase of boxes', 640, 330)
def ex105(s):
    T10, w = cky(COOK)[0], COOK.split()
    for (i, j), ts in T10.items():
        n = j - i
        x, y = 100 + (i + (n - 1) / 2) * 106, 240 - (n - 1) * 54
        t = ts[0][0] if ts else ''
        s.rect(x, y, 98, 46, LC[t] if n > 1 and t else SAND if t else WHITE, GREEN if t and n > 1 else INK if t else '#cbd5e1', 3.4 if t and n > 1 else 1.6), s.t(x + 49, y + 30, t or '–', INK if t else '#9ca3af', 18)
    for i, u in enumerate(w):
        s.t(149 + i * 106, 312, u, INK, 17)
    for n in range(1, 6):
        s.t(14, 268 - (n - 1) * 54, f'{n} word' + 's' * (n > 1), GREY, 14, 'start')


@pic('Three limits of grammars', 600, 150)
def cfglimits(s):
    cards(s, (('rules leak', ['abeg, that one', 'na wahala'], WOOD), ('rules are blind', ['saw the man', 'with the beard?'], ROSE), ('free word order', ['partners stand', 'far apart'], LILAC)))


@pic('The tree of the goat ate a yam', 600, 330)
def goat(s):
    tree(s, cky('the goat ate a yam')[1][0], 40, 560, 30, 72, 310, size=17, word=17)


# ------------------------------------------------------------------ 11
def arcs(s, y, line, heads, labels=None, w=None, x0=None, color=INK, hot=None, root=True, size=17, up=34, below=False, words=True, fill=WHITE, lsize=13.5):
    """Words in a row with an arrow from every head to its dependent. hot = {word number: colour}. Gives back the middles."""
    ws, hot = line.split(), hot or {}
    w = w or min(110, (s.w - 40) / len(ws))
    x0 = (s.w - w * len(ws)) / 2 if x0 is None else x0
    X = [x0 + w * (i + .5) for i in range(len(ws))]
    sg = 1 if below else -1
    e = y + (12 if below else -20)
    if words:
        for x, u in zip(X, ws):
            s.t(x, y, u, INK, size)

    def level(i, h):
        a, b = sorted((i, h))
        inner = [level(j, k) for j, k in enumerate(heads) if k >= 0 and (j, k) != (i, h) and a <= min(j, k) and max(j, k) <= b and (min(j, k), max(j, k)) != (a, b)]
        return 1 + max(inner, default=0)
    heads = [h - 1 for h in heads]
    tops = max(level(i, h) for i, h in enumerate(heads) if h >= 0)
    for i, h in enumerate(heads):
        c = hot.get(i + 1, color)
        if h < 0:
            if root:
                arrow(s, X[i], e + sg * (tops * up + 24), X[i], e, c, 2.4), s.t(X[i] + 9, e + sg * (tops * up + 18) + 4, 'root', c, lsize, 'start')
            continue
        d = 1 if h > i else -1
        off = [k for k in range(len(heads)) if heads[k] == h and (k < h) == (i < h)]
        spread = 8 + 6 * sorted(off, key=lambda k: -abs(k - h)).index(i)
        xa, xb, top = X[h] - d * spread, X[i] + d * (4 if heads.count(i) else 0), e + sg * (level(i, h) * up)
        r = min(12, abs(xa - xb) / 3)
        s.path(f'M {xa} {e} V {top - sg * r} Q {xa} {top} {xa - d * r} {top} H {xb + d * r} Q {xb} {top} {xb} {top - sg * r} V {e - sg * 0 + sg * 6}', c, 3.4 if i + 1 in hot else 2)
        arrow(s, xb, e + sg * 8, xb, e, c, 3 if i + 1 in hot else 2)
        if labels:
            t, m = labels[i], (xa + xb) / 2
            s.rect(m - 4.4 * len(t) - 4, top - 8, 8.8 * len(t) + 8, 16, fill), s.t(m, top + 5, t, c if i + 1 in hot else BLUE, lsize)
    return X


@pic('From word to word', 600, 170)
def dep(s):
    arcs(s, 140, COOK, DEP[COOK][0], w=112, root=False, hot={2: ORANGE, 5: ORANGE}, size=19)


@pic('One boss for everybody', 600, 250)
def company(s):
    L = (('boss', 'transport', 'kitchen', 'driver', 'cleaner'), ('washed', 'cook', 'pot', 'the', 'the'))
    for x0, ws, c in ((20, L[0], SAND), (320, L[1], SKY)):
        P = [(x0 + 130, 40), (x0 + 60, 125), (x0 + 200, 125), (x0 + 60, 210), (x0 + 200, 210)]
        for a, b in ((0, 1), (0, 2), (1, 3), (2, 4)):
            arrow(s, P[a][0] + (0 if a else (-20 if b == 1 else 20)), P[a][1] + 20, P[b][0], P[b][1] - 23, INK, 2.4)
        for (x, y), t in zip(P, ws):
            box(s, x - 48, y - 20, 96, 40, t, WOOD if t in ('boss', 'washed') else c, size=16)
    s.line(300, 14, 300, 236, '#cbd5e1', 2)


@pic('Head and dependent', 600, 150)
def head(s):
    box(s, 150, 84, 110, 44, 'old', WHITE, size=19), box(s, 340, 84, 110, 44, 'goat', WOOD, size=19)
    s.path('M 395 80 V 52 Q 395 40 383 40 H 217 Q 205 40 205 52 V 72', INK, 2.8), arrow(s, 205, 66, 205, 80, INK, 2.8)
    s.t(135, 112, 'dependent', BLUE, 16, 'end'), s.t(465, 112, 'head', ORANGE, 16, 'start'), s.t(300, 28, 'an old goat is a kind of goat', GREY, 14)


@pic('Who did what to whom', 640, 220)
def deplabels(s):
    x = 'Ada gave the boy a mango'
    arcs(s, 196, x, *DEP[x], w=102, up=40, hot={1: GREEN, 4: ORANGE, 6: RED}, size=18, lsize=15)


@pic('Five words, five arrows', 600, 200)
def ex111(s):
    arcs(s, 176, COOK, *DEP[COOK], w=112, up=42, size=19, lsize=15)


@pic('Three broken trees', 640, 200)
def deprules(s):
    def bend(x1, x2, y, h, c):
        s.path(f'M {x1} {y} Q {(x1 + x2) / 2} {y - 2 * h} {x2} {y - 8}', c, 2.6), arrow(s, x2 - (5 if x2 > x1 else -5), y - 14, x2, y, c, 2.6)
    for i, t in enumerate(('two roots', 'two heads', 'a loop')):
        x = 20 + i * 210
        s.rect(x, 12, 190, 176, '#fafafa', '#cbd5e1', 1.6), s.t(x + 95, 176, t, RED, 16)
        xs = [x + 35, x + 95, x + 155]
        for u, k in zip(xs, 'abc'):
            box(s, u - 20, 100, 40, 36, k, SKY, size=17)
        if i == 0:
            for u in (xs[0], xs[2]):
                arrow(s, u, 44, u, 96, RED, 3)
            bend(xs[2] - 8, xs[1], 96, 26, INK)
        elif i == 1:
            arrow(s, xs[0], 36, xs[0], 96, INK, 2.4), bend(xs[0] + 8, xs[1] - 6, 96, 28, RED), bend(xs[2] - 4, xs[1] + 6, 96, 28, RED), bend(xs[0] + 3, xs[2] + 4, 96, 56, INK)
        else:
            arrow(s, xs[0], 36, xs[0], 96, INK, 2.4), bend(xs[1] - 4, xs[2], 96, 40, RED)
            s.path(f'M {xs[2]} 138 Q {xs[1] + 30} 172 {xs[1]} 146', RED, 2.6), arrow(s, xs[1] + 8, 152, xs[1] - 1, 141, RED, 2.6)


@pic('One arrow decides', 680, 240)
def ex112(s):
    X = arcs(s, 186, TORCH, DEP[TORCH][0], w=80, up=34, color='#9ca3af', hot={8: ORANGE}, size=17, root=False)
    s.t(330, 40, 'obl: seen with the torch', ORANGE, 15)
    s.path(f'M {X[4]} 196 V 212 Q {X[4]} 222 {X[4] + 10} 222 H {X[7] - 10} Q {X[7]} 222 {X[7]} 212 V 204', BLUE, 3.4), arrow(s, X[7], 208, X[7], 195, BLUE, 3)
    s.rect(410, 212, 176, 20, WHITE), s.t(498, 227, 'nmod: the man with it', BLUE, 15)


@pic('The winner goes up', 600, 200)
def headrule(s):
    box(s, 120, 20, 130, 40, 'NP: pot', LC['NP'], size=17), box(s, 50, 130, 90, 40, 'D: the', WHITE, size=16), box(s, 230, 130, 90, 40, 'N: pot', WOOD, size=16)
    s.line(170, 62, 95, 128, INK, 2), arrow(s, 275, 126, 208, 66, GREEN, 4), s.t(262, 88, 'the winner', GREEN, 15, 'start')
    arrow(s, 352, 100, 398, 100, INK, 3), s.t(455, 146, 'the', INK, 19), s.t(545, 146, 'pot', INK, 19)
    s.path('M 545 122 V 92 Q 545 80 533 80 H 467 Q 455 80 455 92 V 114', INK, 2.6), arrow(s, 455, 108, 455, 122, INK, 2.6), s.t(500, 180, 'pot → the', INK, 16)


@pic('Washed climbs to the top', 640, 350)
def ex113(s):
    t10 = cky(COOK)[1][0]
    w, dx, n = COOK.split(), 120, [0]

    def go(t, d):
        y = 30 + d * 74
        if len(t) == 2:
            i = n[0]
            n[0] += 1
            return 80 + i * dx, 300, i
        a, b = go(t[1], d + 1), go(t[2], d + 1)
        x, win = (a[0] + b[0]) / 2, WIN[t[1][0], t[2][0]]
        for k, (u, v, i) in enumerate((a, b)):
            s.line(x, y, u, v - (16 if v < 300 else 18), GREEN if k == win else INK, 4.5 if k == win else 1.8)
        i = (a, b)[win][2]
        lab = f'{t[0]}: {w[i]}'
        box(s, x - 48, y - 16, 96, 32, lab, LC[t[0]], size=15.5)
        return x, y, i
    go(t10, 0)
    for i, u in enumerate(w):
        box(s, 80 + i * dx - 44, 282, 88, 38, u, WOOD if u == 'washed' else WHITE, size=17)
    s.t(16, 344, 'green: the winner goes up', GREEN, 14, 'start')


@pic('Two arrows cross', 700, 200)
def cross__(s):
    x = 'Ada saw a goat yesterday that wore a hat'
    h, lab = DEP[x]
    arcs(s, 176, x, h, None, w=74, up=30, color='#9ca3af', hot={5: BLUE, 7: ORANGE}, size=16, root=False)


@pic('Stack, buffer and three moves', 640, 230)
def stack(s):
    for i, t in enumerate(('root', 'washed', 'the')):
        box(s, 40, 130 - i * 40, 110, 36, t, WOOD if i else SAND, size=16)
    s.path('M 30 40 V 172 H 160 V 40', INK, 2.6), s.t(95, 198, 'stack', INK, 16)
    box(s, 250, 90, 90, 40, 'pot', SKY, size=16), s.path('M 240 80 H 350 M 240 140 H 350', INK, 2.6), s.t(295, 168, 'buffer', INK, 16)
    s.path('M 246 100 Q 200 30 150 28', ORANGE, 3), arrow(s, 158, 29, 112, 34, ORANGE, 3), s.t(222, 30, 'Shift', ORANGE, 16)
    for y, t, a in ((40, 'Left', 'top → the one below'), (110, 'Right', 'the one below → top')):
        s.rect(400, y, 224, 56, MINT if t == 'Left' else LILAC, INK, 1.8), s.t(512, y + 23, t, INK, 16), s.t(512, y + 45, a, INK, 14.5)
    s.t(512, 198, 'and the dependent goes away', GREY, 14)


@pic('The stack after every move', 720, 330)
def ex114(s):
    w = ['root', *'Ada washed the pot'.split()]
    for k, (m, st, _, new) in enumerate(moves(DEP['Ada washed the pot'][0])):
        x, y = 12 + k % 4 * 177, 10 + k // 4 * 160
        s.rect(x, y, 166, 150, '#fafafa', '#cbd5e1', 1.6), s.t(x + 10, y + 22, f'{k + 1}. {m}', GREY if m == 'Shift' else GREEN if m == 'Left' else BLUE, 15.5, 'start')
        for i, u in enumerate(st):
            box(s, x + 10, y + 118 - i * 28, 74, 25, w[u], SAND if not u else WOOD if u == 2 else WHITE, size=14)
        if new:
            s.t(x + 126, y + 92, w[new[0]], INK, 14.5), arrow(s, x + 126, y + 98, x + 126, y + 116, ORANGE, 2.8), s.t(x + 126, y + 132, w[new[1]], INK, 14.5)


@pic('On once, off once', 600, 170)
def moves_(s):
    s.line(40, 100, 560, 100, INK, 2.4)
    for i, t in enumerate('Ada washed the pot'.split()):
        x = 100 + i * 133
        s.t(x, 128, t, INK, 17), arrow(s, x - 16, 28, x - 16, 92, GREEN, 3.4), arrow(s, x + 16, 92, x + 16, 28, RED, 3.4), s.t(x - 26, 56, 'on', GREEN, 14.5, 'end'), s.t(x + 26, 56, 'off', RED, 14.5, 'start')
    s.t(300, 158, '4 words × 2 = 8 moves', INK, 16)


@pic('What counts for UAS and LAS', 600, 180)
def uaslas(s):
    for x, t in ((330, 'UAS'), (480, 'LAS')):
        s.t(x, 28, t, INK, 17)
    for i, (t, a, b, c) in enumerate((('head right, label right', 1, 1, MINT), ('head right, label wrong', 1, 0, WOOD), ('head wrong', 0, 0, ROSE))):
        y = 42 + i * 44
        box(s, 20, y, 230, 36, t, c, size=15), (tick if a else cross)(s, 330, y + 18), (tick if b else cross)(s, 480, y + 18)


@pic('True arrows and found arrows', 640, 340)
def ex115(s):
    x = 'Ada gave the boy a mango'
    arcs(s, 170, x, *DEP[x], w=100, up=34, size=18, lsize=14.5, hot={}, root=False)
    arcs(s, 178, x, *WRONG, w=100, up=34, size=18, lsize=14.5, below=True, words=False, color='#6b7280', hot={6: RED, 4: ORANGE}, root=False)
    s.t(14, 30, 'true', GREEN, 16, 'start'), s.t(14, 300, 'the parser', GREY, 16, 'start'), s.t(460, 316, 'red: wrong head', RED, 14.5), s.t(270, 316, 'orange: wrong label', ORANGE, 14.5)


@pic('Boxes or arrows', 600, 300)
def twotrees(s):
    s.rect(12, 14, 576, 110, SAND, INK, 2), s.t(30, 34, 'S', INK, 15), s.rect(24, 44, 190, 68, LC['NP'], INK, 2), s.t(44, 62, 'NP', INK, 14), s.rect(226, 24, 350, 92, LC['VP'], INK, 2), s.t(248, 42, 'VP', INK, 14), s.rect(364, 44, 200, 66, LC['NP'], INK, 2), s.t(384, 62, 'NP', INK, 14)
    for x, t in zip((76, 162, 294, 416, 510), COOK.split()):
        s.t(x, 96, t, INK, 18)
    arcs(s, 282, COOK, DEP[COOK][0], w=112, size=18, root=False)


@pic('Musa sold a fat goat', 600, 220)
def musa(s):
    x = 'Musa sold a fat goat'
    arcs(s, 196, x, *DEP[x], w=112, up=40, size=19, lsize=15)


# ------------------------------------------------------------------ 12
def house(s, x, y, t):
    s.poly([(x - 60, y), (x, y - 36), (x + 60, y)], SAND), s.rect(x - 54, y, 108, 60, WHITE, INK, 2), s.t(x, y - 9, t, INK, 14)
    for d in (-40, -16, 8, 32):
        s.rect(x + d, y + 8, 9, 52, SAND, INK, 1.4)


def bird(s, x, y, k=1.0, c=WHITE):
    """A crane with long legs."""
    s.line(x - 4 * k, y + 16 * k, x - 8 * k, y + 50 * k, INK, 2.4), s.line(x + 8 * k, y + 16 * k, x + 6 * k, y + 50 * k, INK, 2.4)
    s.add(f'<ellipse cx="{x}" cy="{y}" rx="{30 * k}" ry="{17 * k}" fill="{c}" stroke="{INK}" stroke-width="2.2"/>')
    s.path(f'M {x + 22 * k} {y - 8 * k} Q {x + 48 * k} {y - 14 * k} {x + 34 * k} {y - 46 * k}', INK, 4), s.ball(x + 34 * k, y - 50 * k, 8 * k, fill=RED), s.poly([(x + 41 * k, y - 53 * k), (x + 62 * k, y - 48 * k), (x + 41 * k, y - 46 * k)], WOOD)
    s.path(f'M {x - 22 * k} {y - 4 * k} Q {x - 2 * k} {y + 14 * k} {x + 16 * k} {y - 4 * k}', INK, 1.8)


def riverside(s, x, y):
    s.path(f'M {x - 80} {y + 40} V {y} H {x - 14} Q {x + 14} {y + 4} {x + 24} {y + 40} Z', INK, 2, MINT)
    s.path(f'M {x + 14} {y + 18} q 9 -8 18 0 t 18 0 t 18 0 t 18 0 V {y + 40} H {x + 24} Z', BLUE, 2.4, '#bfdbfe'), s.t(x - 48, y + 26, 'bank', INK, 14)


@pic('One word, two meanings', 600, 200)
def bank(s):
    box(s, 245, 76, 110, 46, 'bank', WOOD, size=20), arrow(s, 240, 99, 178, 99, INK, 3), arrow(s, 360, 99, 418, 99, INK, 3)
    house(s, 105, 76, 'BANK'), s.ball(105, 154, 11, '₦', '#facc15'), s.t(105, 190, 'the money sense', GREY, 15)
    riverside(s, 505, 92), s.line(462, 92, 462, 62, INK, 3), s.ball(462, 54, 9, fill=WOOD), s.path('M 464 72 L 530 48 V 100', INK, 1.8), s.t(500, 190, 'the river sense', GREY, 15)


@pic('Which Emeka?', 600, 220)
def emeka(s):
    for i, c in enumerate((SKY, MINT, LILAC)):
        x = 110 + i * 190
        s.ball(x, 80, 18, fill=WOOD), s.path(f'M {x - 27} 150 Q {x} 82 {x + 27} 150 Z', INK, 2, c), s.t(x, 176, 'Emeka', INK, 16)
        if i == 0:
            s.ball(x + 48, 138, 13, fill=WHITE), s.circle(x + 48, 138, 4, INK)
        elif i == 1:
            s.rect(x + 38, 112, 22, 38, '#334155', INK, 2), s.rect(x + 41, 117, 16, 26, SKY)
        else:
            s.rect(x + 36, 118, 36, 28, ROSE, INK, 2), s.line(x + 54, 118, x + 54, 146, INK, 2)
    s.t(110, 28, 'has scored again', ORANGE, 16), arrow(s, 110, 36, 110, 57, ORANGE, 3)


@pic('Strangers and cousins', 620, 230)
def cousins(s):
    s.t(150, 26, 'homonymy: strangers', RED, 16), s.t(470, 26, 'polysemy: cousins', GREEN, 16), s.line(312, 14, 312, 216, '#cbd5e1', 2)
    s.path('M 76 100 Q 50 70 20 92 Q 36 96 38 112 Q 54 104 62 116 L 76 124 L 90 116 Q 98 104 114 112 Q 116 96 132 92 Q 102 70 76 100 Z', INK, 2, '#64748b'), s.circle(71, 104, 2.5, WHITE), s.circle(81, 104, 2.5, WHITE)
    s.path('M 200 146 L 262 84', INK, 18), s.path('M 200 146 L 262 84', WOOD, 13), s.path('M 192 154 L 204 142', INK, 6), s.ball(224, 82, 9, fill=WHITE)
    s.rect(150, 60, 10, 104, ROSE, INK, 1.8), s.t(76, 192, 'bat (animal)', INK, 15), s.t(232, 192, 'bat (stick)', INK, 15)
    face(s, 380, 104, True, 34), s.add(f'<ellipse cx="380" cy="116" rx="11" ry="8" fill="{RED}" stroke="{INK}" stroke-width="2"/>')
    s.path('M 500 60 Q 520 90 508 116 Q 496 132 480 146 L 600 146 Q 560 130 548 110 Q 540 90 540 60 Z', BLUE, 2, '#bfdbfe'), s.rect(480, 146, 120, 20, '#93c5fd', BLUE, 1.6)
    s.line(420, 116, 486, 136, GREEN, 3, '7 5'), s.t(380, 192, 'mouth (face)', INK, 15), s.t(540, 192, 'mouth (river)', INK, 15), s.t(470, 218, 'both are openings', GREY, 14)


@pic('A small piece of WordNet', 600, 250)
def wordnet(s):
    P = dict(animal=(240, 36), bird=(240, 118), parrot=(130, 200), crane=(350, 200))
    for a, b in (('bird', 'animal'), ('parrot', 'bird'), ('crane', 'bird')):
        (x1, y1), (x2, y2) = P[a], P[b]
        arrow(s, x1, y1 - 20, x2 + (x1 - x2) * .3, y2 + 22, INK, 2.6)
    for t, (x, y) in P.items():
        box(s, x - 55, y - 19, 110, 38, t, WOOD if t == 'bird' else SKY, size=17)
    box(s, 440, 99, 100, 38, 'wing', LILAC, size=17), s.line(297, 118, 438, 118, ORANGE, 2.6, '7 5'), s.t(368, 108, 'a part: meronym', ORANGE, 13.5)
    s.t(306, 42, 'hypernym of bird', BLUE, 14.5, 'start'), s.t(240, 244, 'hyponyms of bird', BLUE, 14.5), s.t(150, 80, 'is a kind of', GREY, 14)


@pic('One sense comes out', 640, 190)
def wsd(s):
    row(s, 20, 'the boys fished from the bank of the river'.split(), [WHITE] * 5 + [WOOD] + [WHITE] * 3, 15, 34)
    s.t(120, 82, 'white: the context', GREY, 14), s.t(520, 82, 'yellow: the target word', ORANGE, 14)
    arrow(s, 320, 60, 320, 100, INK, 3), box(s, 220, 106, 200, 66, ['bank₁: money', 'bank₂: river'], SAND, size=16), arrow(s, 426, 139, 480, 139, INK, 3), box(s, 486, 116, 110, 46, 'bank₂', MINT, size=19), s.t(206, 144, 'the list of senses', GREY, 14, 'end')


@pic('Forty and ten', 600, 200)
def ex121(s):
    for k in range(50):
        x, y = 50 + k % 10 * 34, 16 + k // 10 * 32
        s.rect(x, y, 30, 28, MINT if k < 40 else SKY, INK, 1.5)
        if k >= 40:
            cross(s, x + 15, y + 14, 7)
    s.t(410, 70, '40 × money: right', GREEN, 16, 'start'), s.t(410, 162, '10 × river: wrong', RED, 16, 'start')


@pic('Count the shared words', 600, 240)
def lesk_(s):
    for x, c, t in ((220, SKY, 'the context'), (380, WOOD, 'the entry')):
        s.add(f'<ellipse cx="{x}" cy="130" rx="150" ry="88" fill="{c}" fill-opacity="0.55" stroke="{INK}" stroke-width="2.2"/>'), s.t(x + (-60 if x < 300 else 60), 28, t, INK, 16)
    s.t(140, 136, 'farmers', INK, 17), s.t(300, 118, 'lends', GREEN, 18), s.t(300, 148, 'money', GREEN, 18)
    for i, t in enumerate(('place', 'keeps', 'people', 'went, save')):
        s.t(456, 94 + i * 28, t, INK, 15.5)
    s.t(300, 234, 'overlap: 2', GREEN, 16)


@pic('Two words match', 640, 220)
def ex122(s):
    ctx, share = clean('The bank lends money to farmers', 'bank'), lesk('The bank lends money to farmers')[1]
    Y = {w: 40 + i * 62 for i, w in enumerate(ctx)}
    for w, y in Y.items():
        box(s, 20, y - 19, 110, 38, w, SKY, size=17)
    for i, k in enumerate(ENTRY):
        x0, y0 = 250, 14 + i * 104
        s.rect(x0, y0, 376, 90, MINT if share[k] else '#f3f4f6', INK if share[k] else GREY, 1.8), s.t(x0 + 12, y0 + 21, f"bank{'₁₂'[i]}", INK, 15, 'start'), s.t(x0 + 366, y0 + 21, f'overlap {len(share[k])}', GREEN if share[k] else GREY, 15, 'end')
        ws = clean(' '.join(ENTRY[k]), 'bank')
        rest = [w for w in ws if w not in ctx]
        for j, w in enumerate([share[k][0], *rest[:3], share[k][1], *rest[3:]] if share[k] else ws):
            u, v = x0 + 48 + j % 4 * 92, y0 + 48 + j // 4 * 26
            s.t(u, v, w, GREEN if w in ctx else INK, 15.5)
            if w in ctx:
                s.path(f'M 134 {Y[w]} C 200 {Y[w]} 200 {v - 5} {u - 28} {v - 5}', GREEN, 2.6)


@pic('A match, and no match', 640, 190)
def ex123(s):
    for i, (x, t, w) in enumerate((('The boys fished from the bank of the river', 'river is in the entry of bank₂', 'bank₂'), ('The bank was closed on Friday', 'nothing matches: take the most common', 'bank₁'))):
        y = 14 + i * 90
        s.rect(12, y, 616, 76, '#fafafa', '#cbd5e1', 1.6), s.t(28, y + 28, x, INK, 16, 'start'), s.t(28, y + 57, t, GREEN if i == 0 else ORANGE, 15, 'start'), arrow(s, 440, y + 38, 490, y + 38, INK, 3), box(s, 500, y + 16, 110, 44, w, MINT if i == 0 else WOOD, size=18)


@pic('Two bags of clue words', 640, 260)
def bags(s):
    for x, k, c in ((160, 'bird', SKY), (480, 'machine', WOOD)):
        s.path(f'M {x - 50} 78 Q {x - 150} 250 {x} 250 Q {x + 150} 250 {x + 50} 78 Z', INK, 2.4, c), s.line(x - 56, 78, x + 56, 78, INK, 5), s.t(x, 60, f'crane: {k}', INK, 17)
        for i, (w, n) in enumerate(CRANE[k].items()):
            s.t(x + (0, -30, 44, -36, 40)[i], (108, 138, 166, 194, 218)[i], f'{w} × {n}', INK, 12.5 + n)


@pic('The bird wins', 600, 230)
def ex124(s):
    bird(s, 100, 90, 1), s.path('M 20 160 q 20 -12 40 0 t 40 0 t 40 0 t 40 0', BLUE, 3), s.t(100, 198, 'flew over the water', GREY, 14.5)
    bars(s, 190, 60, [('bird', .02, MINT, '0.02'), ('machine', .00096, ROSE, '0.00096')], 12500, 40, 26, 16, 76)


@pic('Two clues against one', 600, 260)
def ex125(s):
    s.line(300, 40, 300, 220, INK, 6), s.poly([(255, 236), (345, 236), (300, 212)], GREY), s.line(120, 96, 480, 56, INK, 6), s.ball(300, 74, 8, fill=WOOD)
    for x, y, t, ws, c in ((120, 96, 'machine', ('lifted', 'heavy'), WOOD), (480, 56, 'bird', ('water',), SKY)):
        s.line(x, y, x - 60, y + 74, INK, 2), s.line(x, y, x + 60, y + 74, INK, 2), s.path(f'M {x - 76} {y + 74} Q {x} {y + 112} {x + 76} {y + 74} Z', INK, 2.2, SAND), s.t(x, y + 118, t, INK, 17)
        for i, w in enumerate(ws):
            box(s, x - 34, y + 46 - i * 30, 68, 27, w, c, size=14.5)
    s.t(120, 246, '0.001152', GREEN, 16), s.t(480, 206, '0.0002', GREY, 16)


@pic('Three habits of words', 640, 180)
def habits(s):
    for i, t in enumerate(('the nearest word', 'one sense per text', 'grammar helps')):
        x = 12 + i * 208
        s.rect(x, 36, 200, 132, (SKY, MINT, LILAC)[i], INK, 2), s.t(x + 100, 24, t, INK, 15.5)
    box(s, 24, 80, 84, 36, 'savings', WOOD, size=15), box(s, 114, 80, 84, 36, 'bank', WHITE, size=15), s.t(112, 146, 'a collocation', GREY, 14)
    for j in range(4):
        y = 60 + j * 28
        s.line(236, y, 404, y, '#94a3b8', 3)
        if j != 2:
            box(s, 250 + j * 26, y - 11, 62, 22, 'bank₁', WHITE, size=13)
    s.t(528, 86, 'I bank with them', INK, 17), s.t(528, 116, 'a verb', ORANGE, 15.5), s.t(528, 144, 'so it is not a river', GREY, 14)


@pic('How good can it get?', 660, 240)
def ceiling(s):
    s.line(195, 14, 195, 206, INK, 2)
    for i, (t, a, b, c) in enumerate((('most frequent sense', 65, 65, ROSE), ('the best programs', 80, 80, WOOD), ('two people agree', 70, 80, SKY), ('unrelated senses', 90, 90, MINT))):
        y = 20 + i * 47
        s.t(185, y + 22, t, INK, 15, 'end'), s.rect(195, y, a * 3.6, 34, c, INK, 1.8)
        if b > a:
            s.rect(195 + a * 3.6, y, (b - a) * 3.6, 34, WHITE, INK, 1.8)
        s.t(205 + b * 3.6, y + 22, {65: '65%', 70: '70–80%', 80: '80%', 90: '90% or more'}[a], INK, 15, 'start')
    s.t(320, 232, 'about: the numbers are rounded', GREY, 14)


if __name__ == '__main__':
    check()
    for n, (f, title, w, h) in SIZE.items():
        s = Pic(w, h, title)
        f(s)
        s.save(name(n) + '.svg', OUT)
    print(len(SIZE), 'pictures')
