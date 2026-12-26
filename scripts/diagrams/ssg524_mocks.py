"""Check the three SSG 524 mock exams (Automated Reasoning), then draw their pictures.

    python3 scripts/diagrams/ssg524_mocks.py

Run from the vault root. Papers: old-unilag-systems-engineering/500l/ssg-524-mock-exam-1.md to -3.md. The Prolog, Lisp,
grammar, resolution, chaining and planning answers are found by small programs, which read the code printed in the papers
where there is some. Output: artificial-intelligence/images/ssg524-*.svg.
"""
import re
from collections import deque
from itertools import product

from ai_logic import dcg_parse, fc_rounds, lisp_render, lisp_run, resolve, unify, walk
from mock_kit import BLUE, GREEN, GREY, INK, ORANGE, RED, SKY, WOOD, Paper, Pic, arrow, drawn

OUT = 'artificial-intelligence/images'


# ------------------------------------------------------------------ a tiny Prolog that reads the printed programs
def atom(s):
    s = s.strip()
    m = re.fullmatch(r'(\w+)\((.*)\)', s)
    if m:
        args, depth, cur = [], 0, ''
        for c in m[2] + ',':
            if c == ',' and depth == 0:
                args.append(atom(cur))
                cur = ''
            else:
                depth += (c == '(') - (c == ')')
                cur += c
        return (m[1], *args)
    if '\\=' in s:
        return ('neq', *(atom(x) for x in s.split('\\=')))
    return s


def program(text):
    out = []
    for c in re.findall(r'^\s*([a-z].*)\.\s*$', text, re.M):
        head, _, body = c.partition(':-')
        out.append((atom(head), [atom(g) for g in re.split(r',\s*(?![^()]*\))', body)] if body else []))
    return out


def run(cl, goals, s=None, depth=0):
    s = s or {}
    assert depth < 60, 'runs for ever'
    if not goals:
        yield s
        return
    g, rest = goals[0], goals[1:]
    if g[0] == 'neq':
        if walk(g[1], s) != walk(g[2], s):
            yield from run(cl, rest, s, depth + 1)
        return
    ren = lambda t: (t[0], *map(ren, t[1:])) if isinstance(t, tuple) else f'{t}_{depth}' if t[0].isupper() else t  # noqa: E731
    for head, body in cl:
        n = unify(g, ren(head), s)
        if n is not None:
            yield from run(cl, [ren(b) for b in body] + list(rest), n, depth + 1)


def ask(cl, query, var):
    return [walk(var, s) for s in run(cl, [atom(query)])]


def code(part, lang='prolog'):
    return '\n'.join(re.findall(rf'```{lang}\n(.*?)```', part, re.S))


# ------------------------------------------------------------------ planning
def plan(start, goal, ops):
    """Breadth-first search. ops {name: (needs, adds, deletes)}. Gives every shortest plan's states."""
    seen, q = {frozenset(start)}, deque([(frozenset(start), [])])
    while q:
        st, path = q.popleft()
        if set(goal) <= st:
            return path
        for n, (need, add, cut) in ops.items():
            if set(need) <= st:
                new = (st - set(cut)) | set(add)
                if new not in seen:
                    seen.add(new)
                    q.append((new, path + [(n, set(new))]))


def blocks():
    o = {}
    for x in 'ab':
        y = 'ab'.replace(x, '')
        H, C = f'Holding({x})', f'Clear({x})'
        o[f'pickup({x})'] = ([C, 'HandEmpty', f'OnTable({x})'], [H], [C, 'HandEmpty', f'OnTable({x})'])
        o[f'putdown({x})'] = ([H], [f'OnTable({x})', C, 'HandEmpty'], [H])
        o[f'stack({x}, {y})'] = ([H, f'Clear({y})'], [f'On({x}, {y})', C, 'HandEmpty'], [H, f'Clear({y})'])
        o[f'unstack({x}, {y})'] = ([f'On({x}, {y})', C, 'HandEmpty'], [H, f'Clear({y})'], [f'On({x}, {y})', C, 'HandEmpty'])
    return o


def bike():
    o = {}
    for p, q in (('shop', 'house'), ('house', 'shop')):
        o[f'load({p})'] = ([f'BikeAt({p})', f'ParcelAt({p})'], ['OnBike'], [f'ParcelAt({p})'])
        o[f'ride({p}, {q})'] = ([f'BikeAt({p})'], [f'BikeAt({q})'], [f'BikeAt({p})'])
        o[f'drop({p})'] = ([f'BikeAt({p})', 'OnBike'], [f'ParcelAt({p})'], ['OnBike'])
    return o


def refute(clauses):
    """True when the empty clause can be reached, one pair at a time."""
    S = {frozenset(c) for c in clauses}
    while True:
        new = set()
        for a, b in product(S, S):
            hits = [x for x in a if (x[1:] if x[0] == '-' else '-' + x) in b]
            if len(hits) == 1:
                new.add(resolve(a, b))
        if frozenset() in new:
            return True
        if new <= S:
            return False
        S |= new


def rows(part):
    """The truth values in a printed table."""
    return [[c.strip().strip('*') for c in r.split('|')[1:-1]] for r in re.findall(r'^\| (?:T|F) .*$', part, re.M)]


def check():
    m1, m2, m3 = P = [Paper(f'old-unilag-systems-engineering/500l/ssg-524-mock-exam-{n}.md') for n in (1, 2, 3)]
    tf = lambda *v: ['T' if x else 'F' for x in v]  # noqa: E731
    PQ = list(product((True, False), repeat=2))
    # mock 1
    R = [((('noCrank',), ('dimLights',)), ('flatBattery',)), ((('cranks',), ('noSmoke',)), ('noFuelArriving',)), ((('flatBattery',),), ('chargeBattery',)),
         ((('noFuelArriving',), ('tankFull',)), ('cleanFuelPipe',))]
    r, k = fc_rounds({('cranks',), ('noSmoke',), ('tankFull',)}, R)
    assert r == [{('noFuelArriving',)}, {('cleanFuelPipe',)}] and len(k) == 5
    assert rows(m1['2a']) == [tf(p, q, not p or q, not q, (not p or q) and not q) for p, q in PQ]
    assert rows(m1['2b']) == [tf(p, q, p and q, not (p and q), not p or not q) for p, q in PQ]
    W, cooks, helps = 'ABC', 'AC', {'AB', 'BC'}
    assert (all(x in cooks for x in W), any(x + 'C' in helps for x in W), all(x not in cooks or any(x + y in helps for y in W) for x in W)) == (False, True, False)
    u = unify(atom('likes(X, rice)'), atom('likes(tolu, Y)'))
    assert u == {'X': 'tolu', 'Y': 'rice'} and unify(atom('owns(X, X)'), atom('owns(musa, ada)')) is None
    u = unify(atom('route(X, stop(Y))'), atom('route(yaba, stop(X))'))
    assert walk('X', u) == walk('Y', u) == 'yaba'
    fam = program(code(m1['4b']))
    assert len(fam) == 6 and ask(fam, 'anc(nkechi, W)', 'W') == ['obi', 'uche', 'ife', 'dayo']
    try:
        ask([(atom('anc(X, Y)'), [atom('anc(Z, Y)'), atom('parent(X, Z)')])] + fam, 'anc(nkechi, W)', 'W')
        raise SystemExit('the left-recursive rule should run for ever')
    except AssertionError:
        pass
    start = {'On(a, b)', 'OnTable(b)', 'Clear(a)', 'HandEmpty'}
    b = plan(start, ['On(b, a)'], blocks())
    assert [n for n, _ in b] == ['unstack(a, b)', 'putdown(a)', 'pickup(b)', 'stack(b, a)'] and b[0][1] == {'OnTable(b)', 'Clear(b)', 'Holding(a)'}
    for n, _ in b:
        assert f'`{n}`' in m1['5b']
    bag = lambda t: [t.split().count(w) for w in ('rice', 'stew', 'hot', 'cold')]  # noqa: E731
    assert bag('hot rice hot stew') == bag('stew hot rice hot') == [1, 1, 2, 0]
    # mock 2
    assert refute([['-P', 'Q'], ['-Q', 'R'], ['P'], ['-R']])
    for e, want in (("(car '(yam egg oil))", 'yam'), ("(cdr '(yam egg oil))", '(egg oil)'), ("(cons 'salt '(egg oil))", '(salt egg oil)'), ("(car (cdr '(yam egg oil)))", 'egg'), ("(null '())", 't')):
        assert f'`{e}`' in m2['2a'] and lisp_render(lisp_run(e, {})) == want and f'`{want}`' in m2['2a'], e
    env = {}
    assert lisp_run("(progn " + code(m2['2b'], 'lisp') + " (my-sum '(4 7 2)))", env) == 13
    m2.has('2b', 13)
    F = {('Trader', 'ada'), ('Trader', 'bola'), ('HasShop', 'ada'), ('HasShop', 'bola'), ('NoDebt', 'bola'), ('NoDebt', 'chi')}
    r, k = fc_rounds(F, [((('Trader', '?x'), ('HasShop', '?x')), ('SteadyIncome', '?x')), ((('SteadyIncome', '?x'), ('NoDebt', '?x')), ('LoanOk', '?x'))])
    assert r == [{('SteadyIncome', 'ada'), ('SteadyIncome', 'bola')}, {('LoanOk', 'bola')}] and len(k) == 9
    m2.has('3a', 9)
    G = {}
    for h, body in re.findall(r'^(\w+)\s*--> (.*)\.$', m2.t, re.M):
        G.setdefault(h, []).append([x.strip(' []') for x in body.split(',')])
    assert [len(dcg_parse(t.split(), G)) for t in ('ben washes the pot', 'the ben sings', 'ben washes')] == [1, 0, 0]
    db = program('\n'.join(f + '.' for f in re.findall(r'`((?:teaches|takes)\([a-z]+, [a-z]+\))`', m2['4c']))) + program(code(m2['4c']))
    assert len(db) == 7 and ask(db, 'student_of(S, eze)', 'S') == ['ada', 'chi']
    b = plan({'BikeAt(house)', 'ParcelAt(shop)'}, ['ParcelAt(house)'], bike())
    assert len(b) == 4
    for i, (n, st) in enumerate(b, 1):
        assert re.search(rf'\| {i} \| `{re.escape(n)}` \| (.*) \|', m2['6a']) and set(re.findall(r'`([^`]+)`', re.search(rf'\| {i} \| `{re.escape(n)}` \| (.*) \|', m2['6a'])[1])) == st, n
    # mock 3
    assert rows(m3['2a']) == [tf(b, k, b or k, not b) + ['yes' if (b or k) and not b else 'no'] for b, k in PQ]
    assert refute([['-G', 'D'], ['-D', 'B'], ['G', 'B'], ['-B']]) and not refute([['P', 'Q'], ['-P', '-Q']])
    kin = program(code(m3.t.split('## Question 3')[1].split('### (a)')[0]))
    kin += program(code(m3['3a']))
    assert len(kin) == 7 and ask(kin, 'grandparent(ada, W)', 'W') == ['dan', 'efe', 'femi'] and ask(kin, 'grandparent(W, femi)', 'W') == ['ada']
    assert ask(kin, 'sibling(efe, W)', 'W') == ['femi']
    mem = lambda a, xs: bool(xs) and (a == xs[0] or mem(a, xs[1:]))  # noqa: E731
    assert mem('yam', ['rice', 'yam', 'oil']) and not mem('egg', ['rice', 'yam'])
    m3.has('4c', 49)
    lend = program('\n'.join(f + '.' for f in re.findall(r'`((?:owns|near)\([a-z]+, [a-z]+\))`', m3['5b'].split('---')[0].split('<details>')[0]))) + program(code(m3['5b']))
    assert len(lend) == 7 and ask(lend, 'can_lend(P, drill)', 'P') == ['tola']
    return P


# ------------------------------------------------------------------ pictures
def box(s, x, y, t, fill=SKY, w=130, h=36, size=13.5):
    s.rect(x - w / 2, y - h / 2, w, h, fill, INK, 1.6)
    s.t(x, y + 5, t, size=size)


def tree(name, title, spots, joins, w, h, fills=None, bw=130):
    """spots {key: (x, y, label)}; joins [(parent below or child, other)] drawn as plain lines."""
    s = Pic(w, h, title)
    for a, b in joins:
        s.line(spots[a][0], spots[a][1], spots[b][0], spots[b][1], INK, 1.8)
    for k, (x, y, t) in spots.items():
        box(s, x, y, t, (fills or {}).get(k, SKY), bw)
    s.save(name, OUT)


def draw():
    s = Pic(660, 250, 'Forward chaining on the generator')
    for x, y, t, f in ((90, 50, 'cranks', WOOD), (90, 120, 'noSmoke', WOOD), (90, 200, 'tankFull', WOOD), (330, 85, 'noFuelArriving', SKY), (560, 145, 'cleanFuelPipe', '#d1fae5')):
        box(s, x, y, t, f)
    for a in ((157, 50, 263, 78), (157, 120, 263, 92), (397, 88, 493, 138), (157, 200, 493, 153)):
        arrow(s, *a, INK, 2)
    s.t(215, 90, 'R2', RED), s.t(480, 105, 'R4', RED), s.t(330, 45, 'round 1', GREY), s.t(560, 105, 'round 2', GREY)
    s.save('ssg524-m1-chain.svg', OUT)
    s = Pic(700, 190, 'Turning a two-block tower over')
    for i, (st, cap) in enumerate((('ab', 'start'), ('b^a', 'unstack a'), ('a|b', 'put a down'), ('a^b', 'pick up b'), ('ba', 'stack b on a'))):
        x = 75 + 138 * i
        s.line(x - 55, 140, x + 55, 140, INK, 2.5), s.t(x, 172, cap, INK, 13)
        put = lambda n, X, Y: (s.rect(X - 17, Y - 34, 34, 34, SKY if n == 'a' else '#d1fae5', INK, 1.8), s.t(X, Y - 11, n))  # noqa: E731
        if '^' in st:
            put(st[0], x - 20, 140), put(st[2], x + 25, 80), s.line(x + 25, 46, x + 25, 18, RED, 2.5), s.t(x + 42, 28, 'hand', RED, 12, 'start')
        elif '|' in st:
            put(st[0], x - 24, 140), put(st[2], x + 24, 140)
        else:
            put(st[1], x, 140), put(st[0], x, 106)
    s.save('ssg524-m1-blocks.svg', OUT)
    s = Pic(560, 300, 'AI contains machine learning, which contains deep learning')
    for x, y, w, h, c, t in ((40, 25, 480, 250, SKY, 'Artificial intelligence'), (85, 80, 390, 170, '#d1fae5', 'Machine learning'), (135, 140, 290, 85, WOOD, 'Deep learning')):
        s.rect(x, y, w, h, c, INK, 1.8), s.t(x + w / 2, y + 28, t)
    s.t(110, 68, '(i) chess rules', RED, 13, 'start'), s.t(280, 205, '(ii) face unlock', RED, 13)
    s.save('ssg524-m1-boxes.svg', OUT)
    tree('ssg524-m2-resolution.svg', 'Resolution tree for R', {'a': (130, 35, '{¬Q, R}'), 'b': (330, 35, '{¬R}'), 'c': (230, 110, '{¬Q}'), 'd': (430, 110, '{¬P, Q}'), 'e': (330, 185, '{¬P}'), 'f': (530, 185, '{P}'), 'g': (430, 260, '{ } empty')},
         [('a', 'c'), ('b', 'c'), ('c', 'e'), ('d', 'e'), ('e', 'g'), ('f', 'g')], 640, 295, {'b': '#fee2e2', 'g': '#d1fae5'})
    tree('ssg524-m2-backward.svg', 'Backward chaining from LoanOk(bola)', {'a': (400, 35, 'LoanOk(bola)'), 'b': (230, 125, 'SteadyIncome(bola)'), 'c': (560, 125, 'NoDebt(bola)'), 'd': (110, 215, 'Trader(bola)'), 'e': (350, 215, 'HasShop(bola)')},
         [('a', 'b'), ('a', 'c'), ('b', 'd'), ('b', 'e')], 680, 250, {'c': '#d1fae5', 'd': '#d1fae5', 'e': '#d1fae5'}, 160)
    tree('ssg524-m2-parse.svg', 'Parse tree of ben washes the pot', {'s': (240, 30, 's'), 'n': (80, 95, 'np'), 'v': (370, 95, 'vp'), 'a': (80, 160, 'name'), 'b': (250, 160, 'v'), 'c': (460, 160, 'np'), 'd': (400, 225, 'det'), 'e': (530, 225, 'n'),
          'w': (80, 290, 'ben'), 'x': (250, 290, 'washes'), 'y': (400, 290, 'the'), 'z': (530, 290, 'pot')},
         [('s', 'n'), ('s', 'v'), ('n', 'a'), ('v', 'b'), ('v', 'c'), ('c', 'd'), ('c', 'e'), ('a', 'w'), ('b', 'x'), ('d', 'y'), ('e', 'z')], 620, 325, {k: WOOD for k in 'wxyz'}, 84)
    s = Pic(620, 230, 'A small semantic net about a market')
    for x, y, t in ((90, 50, 'Iya Bose'), (320, 50, 'trader'), (540, 50, 'person'), (90, 180, 'pepper'), (320, 180, 'food')):
        box(s, x, y, t)
    for a, l, lx, ly in (((157, 50, 253, 50), 'is a', 205, 40), ((387, 50, 473, 50), 'is a', 430, 40), ((90, 70, 90, 160), 'sells', 118, 120), ((157, 180, 253, 180), 'is a', 205, 170)):
        arrow(s, *a, INK, 2), s.t(lx, ly, l, RED)
    s.save('ssg524-m3-net.svg', OUT)
    s = Pic(660, 200, 'The list rice, beans, yam as cells')
    for i, t in enumerate(('rice', 'beans', 'yam')):
        x = 40 + 180 * i
        s.rect(x, 75, 70, 40, WOOD if i == 0 else SKY, INK, 1.8), s.rect(x + 70, 75, 40, 40, '#ffffff', INK, 1.8), s.t(x + 35, 100, t)
        arrow(s, x + 90, 95, x + 177, 95, INK, 2), s.circle(x + 90, 95, 4, INK)
    s.t(605, 100, '( )'), s.t(75, 60, 'car', RED), s.line(220, 135, 620, 135, GREEN, 2.5), s.line(220, 128, 220, 135, GREEN, 2.5), s.line(620, 128, 620, 135, GREEN, 2.5), s.t(420, 160, 'cdr: the rest, still a list', GREEN)
    s.save('ssg524-m3-cells.svg', OUT)


if __name__ == '__main__':
    P = check()
    draw()
    drawn(P)
