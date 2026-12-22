"""Pictures and number checks for the Elasticsearch lessons (databases/engines/elasticsearch).

    python3 scripts/diagrams/db_engines_elasticsearch.py   # from the vault root

No Elasticsearch server is used. A small Python version of the standard
analyser, posting lists, BM25 scoring, refresh and sequence numbers is run over
Mama Put's six dishes and five customers, and every number quoted in the
lessons, quizzes and practice is asserted here.
Output: databases/engines/elasticsearch/images/es-*.svg.
"""
import math
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from svgkit import INK, PIX, ACCENT, Svg, save_dot  # noqa: E402

OUT = os.path.join('databases', 'engines', 'elasticsearch', 'images')
ORANGE = '#f59e0b'
GREY = '#6b7280'
LIGHT = '#e5e7eb'
AMBER_BG = '#fef3c7'
GREY_BG = '#f3f4f6'
RED = '#dc2626'


def table(name, title, headers, rows, colw=None, highlight_rows=(), width=680):
    ncols = len(headers)
    if colw is None:
        colw = [(width - 40) // ncols] * ncols
    rh = 30
    h = 78 + rh * (len(rows) + 1) + 14
    s = Svg(width, h, title)
    x0, y0 = 20, 44
    s.text(width / 2, 24, title, 14, weight='bold')
    for j, hd in enumerate(headers):
        x = x0 + sum(colw[:j])
        s.rect(x, y0, colw[j], rh, '#1f2933')
        s.text(x + colw[j] / 2, y0 + 20, hd, 12, color='#ffffff', weight='bold')
    for i, r in enumerate(rows):
        y = y0 + rh * (i + 1)
        fill = AMBER_BG if i in highlight_rows else ('#ffffff' if i % 2 == 0 else GREY_BG)
        for j, cell in enumerate(r):
            x = x0 + sum(colw[:j])
            s.rect(x, y, colw[j], rh, fill, stroke=LIGHT)
            s.text(x + colw[j] / 2, y + 20, str(cell), 12.5)
    s.save(name, OUT)


def bars(name, title, labels, values, unit='', width=680, fmt='{:,}', highlight_last=True):
    h = 74 + 42 * len(values) + 8
    s = Svg(width, h, title)
    s.text(width / 2, 24, title, 14, weight='bold')
    vmax = max(values) or 1
    x0, w = 250, width - 380
    for i, (lab, v) in enumerate(zip(labels, values)):
        y = 42 + i * 42
        s.text(x0 - 10, y + 20, lab, 13, anchor='end')
        c = ORANGE if (highlight_last and i == len(values) - 1) else PIX
        bw = max(2, w * v / vmax)
        s.rect(x0, y + 3, bw, 24, c)
        s.text(x0 + bw + 8, y + 20, fmt.format(v) + unit, 13, anchor='start', color=INK)
    s.save(name, OUT)


def timeline(name, title, events, width=720):
    h = 170
    s = Svg(width, h, title)
    s.text(width / 2, 26, title, 14, weight='bold')
    y = 95
    x0, x1 = 50, width - 50
    s.line(x0, y, x1, y, color=INK, width=2)
    for frac, top, bot, col in events:
        x = x0 + frac * (x1 - x0)
        s.circle(x, y, 7, col, stroke=INK)
        s.text(x, y - 18, top, 12.5, weight='bold')
        s.text(x, y + 38, bot, 11.5, color=GREY)
    s.save(name, OUT)


def flow(name, title, stages):
    from svgkit import flowchart
    flowchart(stages, name, title, OUT)


# ---------------------------------------------------------------- seed data
# id, name, price in naira, tags, category, available, description
DISHES = [
    (1, 'Jollof rice', 1500, ('rice', 'party'), 'rice', True,
     'Smoky party jollof rice with tomato and peppers'),
    (2, 'Beans and plantain', 1200, ('vegan', 'protein'), 'vegan', True,
     'Beans with sweet fried plantain and a filling plate'),
    (3, 'Pounded yam and egusi', 2500, ('swallow',), 'swallow', False,
     'Pounded yam with rich egusi soup'),
    (4, 'Suya platter', 2000, ('grill', 'spicy'), 'grill', True,
     'Grilled spicy suya platter with onions'),
    (5, 'Fried rice', 1800, ('rice',), 'rice', True,
     'Fried rice with vegetables and egg'),
    (6, 'Moi moi', 900, ('vegan', 'steam'), 'vegan', True,
     'Steamed bean cake, a light vegan dish'),
]
CUSTOMERS = [
    (1, 'Ada Okafor', 'Lagos'), (2, 'Tunde Bakare', 'Ibadan'),
    (3, 'Chioma Eze', 'Lagos'), (4, 'Musa Bello', 'Kano'),
    (5, 'Ngozi Obi', 'Enugu'),
]
PRICES = [d[2] for d in DISHES]
assert len(DISHES) == 6 and len(CUSTOMERS) == 5 and sum(PRICES) == 9900


# ---------------------------------------------------------------- the model
def analyse(text):
    """The standard analyser: cut into words, then small letters."""
    return re.findall(r'[a-z0-9]+', text.lower())


def bm25(texts, i, query):
    """Elasticsearch's default score for text i (k1 = 1.2, b = 0.75)."""
    docs = [analyse(t) for t in texts]
    n, avg = len(docs), sum(map(len, docs)) / len(docs)
    total = 0.0
    for word in analyse(query):
        tf = docs[i].count(word)
        df = sum(word in d for d in docs)
        if tf:
            idf = math.log(1 + (n - df + 0.5) / (df + 0.5))
            total += 2.2 * idf * tf / (tf + 1.2 * (0.25 + 0.75 * len(docs[i]) / avg))
    return total


NAMES = [d[1] for d in DISHES]
TEXTS = [d[6] for d in DISHES]


def scores(query, name_boost=1, description=False):
    """{dish id: score}, best field wins, highest first."""
    out = {}
    for i, d in enumerate(DISHES):
        s = name_boost * bm25(NAMES, i, query)
        if description:
            s = max(s, bm25(TEXTS, i, query))
        if s > 0:
            out[d[0]] = round(s, 2)
    return dict(sorted(out.items(), key=lambda kv: -kv[1]))


def postings(texts, word):
    return [i + 1 for i, t in enumerate(texts) if word in analyse(t)]


def tagged(tag):
    return {d[0] for d in DISHES if tag in d[3]}


class Index:
    """Saved documents wait in memory until a refresh; each save takes the next number."""

    def __init__(self):
        self.waiting, self.visible, self.seq, self.next = {}, {}, {}, 0

    def save(self, doc_id, doc, if_seq=None):
        if if_seq is not None and self.seq.get(doc_id) != if_seq:
            return 409
        self.waiting[doc_id] = doc
        self.seq[doc_id] = self.next
        self.next += 1
        return 200

    def refresh(self):
        self.visible.update(self.waiting)
        self.waiting.clear()


def ceil_div(a, b):
    return -(-a // b)


# ---------------------------------------------------------------- pictures
def lesson01():
    table('es-01-health-shape.svg', 'What to look for in the health reply', ['Field', 'What you want'],
          [('number_of_nodes', '1'), ('status', 'green'), ('unassigned_shards', '0'),
           ('status when a spare copy is asked for', 'yellow')], colw=[340, 300], highlight_rows=(1,))
    flow('es-01-connect-path.svg', 'From an empty laptop to the first answer',
         [('Start the container', 'prog'), ('Wait for the node to start', 'prog'),
          ('Ask with curl', 'prog'), ('Read the version and the health', 'data')])
    table('es-01-version-trap.svg', 'Is the right server answering?', ['What', 'What you should see'],
          [('you asked for', 'version 8'), ('the reply begins with 8', 'right server'),
           ('the reply begins with 7', 'another server answered')], colw=[320, 320], highlight_rows=(1,))
    table('es-01-first-dish.svg', 'The reply to your first save', ['Part of the reply', 'Value'],
          [('_index', 'dishes'), ('_id', '1'), ('result', 'created'), ('_version', '1')], colw=[320, 320], highlight_rows=(2,))
    table('es-01-port-heap.svg', 'Two settings in the run command', ['Setting', 'What it means'],
          [('-p 19200:9200', '19200 on the laptop leads to 9200 inside'),
           ('-Xms512m -Xmx512m', 'memory fixed at 512 MB')], colw=[260, 380])


def lesson02():
    exact = [n for n in NAMES if n == 'Jollof rice']
    small = [n for n in NAMES if n == 'jollof rice']
    rice = postings(NAMES, 'rice')
    lagos = [c for c in CUSTOMERS if c[2] == 'Lagos']
    ada = [c for c in CUSTOMERS if 'ada' in analyse(c[1])]
    assert rice == [1, 5] and len(exact) == 1 and small == [] and len(lagos) == 2 and len(ada) == 1
    table('es-02-dishes-mapping.svg', 'The six fields of a dish', ['Field', 'Type'],
          [('name', 'text, and also keyword'), ('description', 'text'), ('tags', 'keyword'), ('category', 'keyword'),
           ('price', 'integer'), ('available', 'boolean')], colw=[260, 380], highlight_rows=(0,))
    table('es-02-dynamic-trap.svg', 'What the quotes do to a price', ['What was sent', 'What it becomes'],
          [('"price": "1500"', 'text: no average, no sorting'), ('"price": 1500, declared integer', 'a number: everything works')],
          colw=[320, 320], highlight_rows=(0,))
    bars('es-02-text-keyword.svg', 'How many of the six dishes are found',
         ['text: rice', 'keyword: Jollof rice', 'keyword: jollof rice'], [len(rice), len(exact), len(small)])
    table('es-02-customer-search.svg', 'Searching the five customers', ['You search for', 'Found'],
          [('name with the word Ada', '1 customer'), ('city that is exactly Lagos', '2 customers')], colw=[320, 320], highlight_rows=(1,))
    bars('es-02-rebuild-copy.svg', 'The real dishes and their copies',
         ['PostgreSQL (real)', 'Elasticsearch (copy)'], [6, 6])


def lesson03():
    one = scores('fried rice')
    three = scores('fried rice', name_boost=3, description=True)
    assert one == {5: 2.80, 1: 1.12} and three == {5: 8.40, 1: 3.36, 2: 0.92}, (one, three)
    assert scores('rice') == {1: 1.12, 5: 1.12} and scores('JOLLOF') == {1: 1.68}
    left = [i for i in postings(NAMES, 'rice') if DISHES[i - 1][5] and DISHES[i - 1][2] <= 2000
            and 'spicy' not in DISHES[i - 1][3]]
    assert left == [1, 5]
    assert len(tagged('rice')) == len(tagged('vegan')) == 2 and sum(PRICES) / 6 == 1650
    bars('es-03-match-or.svg', 'Scores for the search "fried rice"', ['Fried rice', 'Jollof rice'],
         [one[5], one[1]], fmt='{:.2f}', highlight_last=False)
    table('es-03-term-keyword.svg', 'The same dish, asked for in three ways', ['How you ask', 'Dishes found'],
          [('term: Jollof rice', '1'), ('term: jollof rice', '0'), ('match: JOLLOF', '1')], colw=[360, 280], highlight_rows=(1,))
    bars('es-03-multi-boost.svg', 'Scores when the name counts three times', ['Fried rice', 'Jollof rice', 'Beans and plantain'],
         [three[5], three[1], three[2]], fmt='{:.2f}', highlight_last=False)
    table('es-03-bool-query.svg', 'Following the dishes through each condition', ['Condition', 'Dishes left'],
          [('must: rice', '1 and 5'), ('filter: available, at most 2000', '1 and 5'), ('must_not: spicy', '1 and 5'),
           ('should: jollof', '1 first, then 5')], colw=[360, 280], highlight_rows=(3,))
    table('es-03-aggregations.svg', 'Counting and averaging the six dishes', ['Question', 'Answer'],
          [('dishes tagged rice', '2'), ('dishes tagged vegan', '2'), ('average price', '1650 naira')], colw=[320, 320], highlight_rows=(2,))


def lesson04():
    assert postings(NAMES, 'rice') == postings(TEXTS, 'rice') == [1, 5]
    assert postings(NAMES, 'fried') == [5] and postings(TEXTS, 'fried') == [2, 5]
    assert postings(NAMES, 'jollof') == [1] and analyse('Jollof Rice!') == ['jollof', 'rice']
    r, v = tagged('rice'), tagged('vegan')
    assert r | v == {1, 2, 5, 6} and r & v == set() and 9010 // 10 == 901
    assert sorted(NAMES) == ['Beans and plantain', 'Fried rice', 'Jollof rice', 'Moi moi', 'Pounded yam and egusi', 'Suya platter']
    assert sorted(NAMES + ['akara'])[-1] == 'akara'
    by_price = [d[1] for d in sorted(DISHES, key=lambda d: d[2])]
    assert by_price[1] == 'Beans and plantain' and by_price[2:4] == ['Jollof rice', 'Fried rice']
    drinks = ['Cold Zobo', 'Zobo with Ginger', 'Ginger beer']
    assert {w: postings(drinks, w) for w in ('beer', 'cold', 'ginger', 'with', 'zobo')} == \
        {'beer': [3], 'cold': [1], 'ginger': [2, 3], 'with': [2], 'zobo': [1, 2]}
    assert not set(analyse('beans')) & set(analyse(TEXTS[5])) and 'bean' in analyse(TEXTS[5])
    table('es-04-postings-rice.svg', 'Where the word "rice" leads', ['Where', 'Posting list'],
          [('name', '1, 5'), ('description', '1, 5'), ('tags', '1, 5')], colw=[300, 340])
    flow('es-04-analyser-chain.svg', 'How "Jollof Rice!" is cleaned',
         [('Jollof Rice!', 'prog'), ('Cut into words: Jollof, Rice', 'prog'),
          ('Small letters: jollof, rice', 'data'), ('Your search words get the same cleaning', 'data')])
    bars('es-04-set-ops.svg', 'How many dishes each question finds',
         ['tag rice', 'tag vegan', 'rice or vegan', 'rice and vegan'], [len(r), len(v), len(r | v), len(r & v)])
    table('es-04-keyword-subfield.svg', 'Which field does each job?', ['Job', 'Field'],
          [('find an exact name', 'name.keyword'), ('sort from A to Z', 'name.keyword'), ('count each tag', 'tags')], colw=[320, 320])
    bars('es-04-pagination.svg', 'Results ranked to show ten of them', ['page 1', 'page 901'], [10, 9010])


def lesson05():
    ix = Index()
    ix.save(1, 'Akara')
    before = len(ix.visible)
    ix.refresh()
    assert (before, len(ix.visible)) == (0, 1)
    ix = Index()
    for d in DISHES:
        ix.save(d[0], d[2])
    assert ix.seq[1] == 0 and ix.save(1, 1600, if_seq=0) == 200 and ix.seq[1] == 6
    assert ix.save(1, 1700, if_seq=0) == 409 and ix.save(1, 1700, if_seq=6) == 200 and ix.seq[1] == 7
    assert [ix.save(6, 950), ix.save(2, 1250), ix.save(1, 9999, if_seq=0)] == [200, 200, 409]
    timeline('es-05-refresh.svg', 'Saved first, searchable a moment later',
             [(0.08, 'you save a dish', 'it is safe', INK), (0.5, 'you search', '0 found', RED), (0.95, 'after the refresh', '1 found', ACCENT)])
    timeline('es-05-seq-conflict.svg', 'Two people change one price',
             [(0.08, 'both read', 'number 0, price 1500', INK), (0.5, 'Ngozi saves', 'number 6, price 1600', ACCENT),
              (0.95, 'Tunde saves', 'refused: 409', RED)])
    table('es-05-partial-update.svg', 'An _update that names only the price', ['Field', 'What happens'],
          [('price', '1500 becomes 1600'), ('the other five fields', 'stay the same')], colw=[320, 320], highlight_rows=(0,))
    table('es-05-bulk-items.svg', 'One bulk request, three answers', ['Change', 'Answer'],
          [('dish 6 to 950', '200, saved'), ('dish 2 to 1250', '200, saved'), ('dish 1, with an old number', '409, refused')],
          colw=[340, 300], highlight_rows=(2,))
    timeline('es-05-no-multidoc.svg', 'A crash between two saves',
             [(0.08, 'save Jollof rice', 'new price', INK), (0.5, 'crash', 'the program stops', RED),
              (0.95, 'Fried rice', 'still the old price', RED)])


def lesson06():
    assert 2 + 1 == 3 and 3 + 3 == 6 and [6 * (1 + r) for r in (0, 1, 2)] == [6, 12, 18]
    saves = (0.2, 0.5, 0.8)
    seen = [0 if t < 1.0 else sum(s <= 1.0 for s in saves) for t in (0.9, 1.1)]
    assert seen == [0, 3]
    timeline('es-06-segments.svg', 'Two refreshes, then a merge',
             [(0.08, 'first refresh', 'segment of 2 dishes', INK), (0.5, 'second refresh', 'segment of 1 dish', PIX),
              (0.95, 'merge', 'one segment of 3', ACCENT)])
    timeline('es-06-translog.svg', 'How three dishes survive a crash',
             [(0.08, '3 dishes saved', 'in the translog', INK), (0.5, 'crash', 'memory is wiped', RED), (0.95, 'start again', 'all 3 come back', ACCENT)])
    timeline('es-06-refresh-timing.svg', 'The same search, 0.2 seconds apart',
             [(0.08, 'search at 0.9 s', '0 found', RED), (0.5, 'refresh at 1.0 s', '3 dishes added', INK), (0.95, 'search at 1.1 s', '3 found', ACCENT)])
    bars('es-06-disk-copies.svg', 'Six dishes on disk', ['no replica', '1 replica'], [6, 12])


def lesson07():
    shards = lambda p, r: p * (1 + r)  # noqa: E731
    assert [shards(1, 1), shards(3, 1), shards(5, 2)] == [2, 6, 15]
    assert [ceil_div(g, 30) for g in (90, 100)] == [3, 4]
    assert (17 % 3, 17 % 5, 18 % 3, 18 % 5) == (2, 2, 0, 3)
    assert [n // 2 + 1 for n in (3, 5, 2)] == [2, 3, 2]
    assert ceil_div(200, 30) == 7 and shards(7, 1) == 14
    bars('es-07-shard-copies.svg', 'Six dishes with one spare copy', ['shards', 'dishes on disk'], [2, 12])
    bars('es-07-shard-sizing.svg', 'Primary shards needed, at 30 GB each', ['Mama Put', '90 GB', '100 GB'], [1, 3, 4])
    table('es-07-allocation.svg', 'Where can the replica go?', ['Nodes', 'What happens'],
          [('1 node', 'no home for the replica: yellow'), ('2 nodes', 'one can die, the data survives')], colw=[240, 400], highlight_rows=(1,))
    table('es-07-node-roles.svg', 'The jobs that nodes do', ['Node', 'Job'],
          [('master', 'makes the decisions'), ('data', 'keeps the shards and searches them'),
           ('coordinating', 'sends out searches, joins the answers'), ('ingest', 'prepares documents before saving')], colw=[240, 400])


def lesson08():
    free = sum(d[5] for d in DISHES)
    assert (len(DISHES), free, 6 - free, sum(PRICES)) == (6, 5, 1, 9900)
    assert [ceil_div(*x) for x in ((6, 2), (1000, 300), (1000000, 5000))] == [3, 4, 200] and 1000 - 3 * 300 == 100
    timeline('es-08-snapshot-restore.svg', 'Lost and brought back',
             [(0.08, 'snapshot', '6 dishes kept', INK), (0.5, 'index deleted', 'snapshot still has 6', RED), (0.95, 'restore', '6 dishes again', ACCENT)])
    bars('es-08-rebuild-batches.svg', 'Six dishes, two at a time', ['batch 1', 'batch 2', 'batch 3'], [2, 2, 2], highlight_last=False)
    table('es-08-verify-counts.svg', 'Four checks after a rebuild', ['Check', 'Should be'],
          [('number of dishes', '6'), ('available', '5'), ('not available', '1'), ('all prices added up', '9900')], colw=[320, 320])
    table('es-08-restore-vs-rebuild.svg', 'Which way back?', ['What you have', 'What to do'],
          [('a good snapshot', 'restore it, usually faster'), ('no snapshot', 'rebuild from PostgreSQL'),
           ('a snapshot with a wrong mapping', 'rebuild from PostgreSQL')], colw=[320, 320], highlight_rows=(0,))


def lesson09():
    times = [12, 45, 8, 130, 22, 250, 31, 60]
    slow = [t for t in times if t >= 100]
    assert len(times) == 8 and slow == [130, 250] and sum(slow) == 380 and sum(t >= 50 for t in times) == 3
    assert 900 * 3 == 2700 and 150 * 10000 == 1500000 and 40 * 50000 == 2000000 and 300 * 2000 == 600000
    assert 1 + 2 + 4 + 8 == 15
    table('es-09-health-colours.svg', 'What the three colours mean', ['Colour', 'Meaning'],
          [('green', 'every shard has a home'), ('yellow', 'a replica has no home'), ('red', 'a primary has no home')],
          colw=[240, 400], highlight_rows=(1,))
    table('es-09-allocation-explain.svg', 'Two common reasons for no home', ['Reason', 'What it means', 'Fix'],
          [('same_shard', 'this node has a copy already', 'add a node'), ('disk_threshold', 'the disk is too full', 'free some space')],
          colw=[180, 260, 200])
    bars('es-09-slow-log.svg', 'Searches that took 100 ms or more', ['all searches', 'written down'], [len(times), len(slow)])
    bars('es-09-indexing-pressure.svg', 'Ten bulk requests at once', ['accepted', 'told to come back'], [8, 2])
    s = Svg(720, 170, 'The life of a log index')
    s.text(360, 26, 'The life of a log index', 14, weight='bold')
    s.line(50, 95, 670, 95, color=INK, width=2)
    for k, (a, c, col) in enumerate([('hot', 'written, searched a lot', ORANGE), ('warm', 'searched sometimes', PIX),
                                     ('cold', 'cheap, slow disks', LIGHT), ('delete', 'gone', RED)]):
        x = 95 + k * 176
        s.circle(x, 95, 7, col, stroke=INK)
        s.text(x, 77, a, 12.5, weight='bold')
        s.text(x, 133, c, 11.5, color=GREY)
    s.save('es-09-ilm-phases.svg', OUT)


def lesson10():
    assert 3000 - 2950 == 50 and 500 - 480 == 20 and 4 * 90 == 360 and 360 / (10 - 4) == 60 and 10000 // 500 == 20
    timeline('es-10-dual-write.svg', 'A crash between the two saves',
             [(0.08, 'PostgreSQL', 'new price saved', INK), (0.5, 'crash', 'search shows the old price', RED), (0.95, 'repair', 'both agree', ACCENT)])
    timeline('es-10-outbox.svg', 'The note is not forgotten',
             [(0.08, 'change and note', 'saved together', INK), (0.5, 'relay crashes', 'note not marked done', RED),
              (0.95, 'does it again', 'still 6 dishes', ACCENT)])
    bars('es-10-cdc-lag.svg', 'Changes made and copied: the lag is 0', ['made', 'copied'], [3, 3], highlight_last=False)
    table('es-10-reconcile.svg', 'Comparing the copy with PostgreSQL', ['Dish', 'PostgreSQL', 'Search', 'What to do'],
          [('Jollof rice', '1600', '1500', 'send it again'), ('Fried rice', '1800', '1800', 'nothing'),
           ('Suya platter', '2000', 'missing', 'send it again')], colw=[180, 140, 140, 180], highlight_rows=(0, 2))
    bars('es-10-rest-requests.svg', 'Trips needed to save six dishes', ['one by one', 'bulk'], [6, 1])


def quizzes():
    """Every number in the quizzes and practice, by lesson file."""
    zobo = ['Cold zobo', 'Zobo with ginger', 'Palm wine', 'Ginger beer', 'Kunu', 'ZOBO']
    cities = ['Lagos', 'Abuja', 'lagos', 'Lagos', 'Lagos Island', 'Kano']
    songs = ['Lagos nights', 'Night bus', 'Good night Lagos', 'Rainy day']
    books = ['The Lagos Story', 'Lagos by Night', 'Night Market', 'A Lagos Night']
    assert len(postings(zobo, 'zobo')) == 3 and cities.count('Lagos') == 2                     # 03
    assert sum([300, 400, 600, 500]) / 4 == 450 and len(postings(songs, 'night')) == 2         # 05
    plantain = set(postings(NAMES, 'plantain')) | set(postings(TEXTS, 'plantain'))
    vegan = [d[0] for d in sorted(DISHES, key=lambda d: d[2]) if d[5] and 'vegan' in d[3]]
    assert plantain == {2} and vegan == [6, 2] and sum(1000 <= p <= 1900 for p in PRICES) == 3  # 05
    assert 500 + 20 == 520 and {3, 7, 9} & {7, 8, 9} == {7, 9}                                 # 06
    assert 4000 + 40 == 4040 and 40 * 100 == 4000 and postings(books, 'lagos') == [1, 2, 4]     # 07
    assert 8 + 5 + 2 - 2 == 13 and 400 * 3 == 1200                                             # 10
    assert ceil_div(140, 30) == 5 and 4 * (1 + 2) == 12 and 7 // 2 + 1 == 4                    # 11
    assert ceil_div(4200, 500) == 9 and 4200 - 8 * 500 == 200 and 1500 + 2100 + 1800 + 2200 == 7600  # 12
    assert sum(t >= 200 for t in (180, 200, 90, 450, 199)) == 2                                # 13
    assert sum(t >= 80 for t in (79, 80, 15, 210, 95, 60)) == 3 and 25 - 18 == 7               # 14
    pg, search = {1, 2, 3, 4, 5}, {1, 2, 4, 5, 8}
    assert len(pg - search) + len(search - pg) + 1 == 3 and 400 / (15 - 7) == 50               # 16


if __name__ == '__main__':
    parts = (lesson01, lesson02, lesson03, lesson04, lesson05, lesson06, lesson07, lesson08, lesson09, lesson10, quizzes)
    for part in parts:
        part()
    print(f'{len(parts)} groups of checks passed; pictures in {OUT}/')
