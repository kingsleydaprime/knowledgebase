"""Draw the pictures for ASP.NET Core batch 5 (backend/frameworks/aspnet-core, lessons 023-026).

    python3 scripts/diagrams/aspnet_batch5.py      # run from the vault root

Output: backend/images/aspnet5-*.svg. Every number a picture or a lesson claims (the change
classification, the naira-to-kobo arithmetic and its 32-bit overflow, the operation pin moving
from 16 to 32 when the menu is mounted three times, the kobo price-filter rounding, the 181-day
deprecation window and the v1 traffic shares, the attribute-to-schema keyword count, the typed
response count, and the two documents' 24 + 16 - 8 = 32) is worked out here by a tiny Python
model and asserted before anything is drawn, so a picture cannot disagree with its lesson. The
models are the lessons' arithmetic in Python, not C# or ASP.NET behaviour.

Authoring note (2026-12-17): no .NET SDK was available on the authoring machine, so batch 5
keeps batches 1-4's written-not-run labelling. Package names (Microsoft.AspNetCore.OpenApi,
Microsoft.Extensions.ApiDescription.Server, Swashbuckle.AspNetCore.SwaggerUI), generated file
names and every HTTP answer are the subject's chosen shapes, queued as LIVE checks.
"""
import datetime as dt
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from svgkit import FONT, INK, save_dot  # noqa: E402
from backend_networking import FILL  # noqa: E402

OUT = os.path.join('backend', 'images')


def graph(name, title, body, rankdir='LR', extra=''):
    assert '[' not in title and ']' not in title and '(' not in title and ')' not in title, title
    if not title.endswith('.'):
        title += '.'
    src = (f'digraph {{ bgcolor="white"; pad=0.25; rankdir={rankdir}; nodesep=0.35; ranksep=0.45; {extra}\n'
           f'node [fontname="{FONT}", fontsize=13, shape=box, style="rounded,filled", fillcolor="{FILL["svc"]}", '
           f'color="{INK}", penwidth=1.3, margin="0.15,0.07"];\n'
           f'edge [fontname="{FONT}", fontsize=11, color="{INK}", fontcolor="#374151", arrowsize=0.8];\n'
           f'{body}\n}}')
    save_dot(src, 'aspnet5-' + name + '.svg', title, OUT)


# ---------------------------------------------------------------- the pin, files, migrations

ROOT = [('GET', '/', 200, 'read'), ('GET', '/health', 200, 'read')]
MENU = [  # the eight menu operations, relative to one mount
    ('GET', '', 200, 'read'), ('GET', '/specials', 200, 'read'), ('GET', '/{dishId:int}', 200, 'read'),
    ('POST', '', 201, 'write'), ('PATCH', '/{dishId:int}', 200, 'write'),
    ('DELETE', '/{dishId:int}', 204, 'write'), ('POST', '/{dishId:int}/restock', 200, 'write'),
    ('POST', '/restock', 200, 'write'),
]
ORDERS = [
    ('POST', '/orders', 201, 'write'), ('GET', '/orders', 200, 'read'), ('GET', '/orders/summary', 200, 'read'),
    ('GET', '/orders/{orderId:int}', 200, 'read'), ('PATCH', '/orders/{orderId:int}/status', 200, 'write'),
    ('PATCH', '/orders/{orderId:int}', 200, 'write'),
]


def mounted(prefixes):
    return [(m, p + t, s, e) for p in prefixes for (m, t, s, e) in MENU]


def classify(ops):
    reads = sum(1 for op in ops if op[3] == 'read')
    writes = len(ops) - reads
    by_status = {}
    for op in ops:
        by_status[op[2]] = by_status.get(op[2], 0) + 1
    return reads, writes, by_status


def pin_model():
    at_022 = ROOT + mounted(['/menu']) + ORDERS
    assert len(at_022) == 16 and classify(at_022) == (8, 8, {200: 13, 201: 2, 204: 1})
    at_023 = at_022                                   # presenters change bodies, not routes
    at_024 = ROOT + mounted(['/menu', '/v1/menu', '/v2/menu']) + ORDERS
    assert len(at_024) == 8 * 3 + 6 + 2 == 32
    assert classify(at_024) == (14, 18, {200: 25, 201: 4, 204: 3})
    assert len({(m, p) for (m, p, _, _) in at_024}) == 32   # no path repeats across mounts
    # files: 023 +DishViews.cs +NewDishV2.cs; 024 +MenuV2Endpoints.cs +ApiVersionHeader.cs
    # +V1Deprecation.cs; 025 +OpenApiDocs.cs +Envelope.cs; 026 +two spec files +.spectral.yaml
    files = [28, 28 + 2, 30 + 3, 33 + 2, 35 + 3]
    assert files == [28, 30, 33, 35, 38]
    return at_024


# ---------------------------------------------------------------- 023 what breaks, and money

CHANGES = [  # (change, breaking?)
    ('add GET /menu/popular', False),
    ('add an optional description field to each dish', False),
    ('rename priceNaira to price', True),
    ('send priceNaira in kobo under the same name', True),
    ('allow dish names up to 120 characters instead of 80', False),
    ('make a new category field required on POST /menu', True),
    ('answer 400 instead of 404 for a dish that does not exist', True),
    ('make sort=priceNaira mean most expensive first', True),
]


def change_model():
    safe = sum(1 for _, b in CHANGES if not b)
    breaking = sum(1 for _, b in CHANGES if b)
    assert (safe, breaking) == (3, 5)
    return safe, breaking


def to_int32(n):
    n &= 0xFFFFFFFF
    return n - (1 << 32) if n >= (1 << 31) else n


def money_model():
    assert 1500 * 100 == 150000                                   # jollof out through v2
    int_max = 2**31 - 1
    assert to_int32(int_max * 100) == -100                        # int * 100 wraps: why Amount is long
    assert int_max * 100 == 214_748_364_700                       # the largest amount v2 accepts

    def accept(amount):  # NewDishV2.ToNewDish: whole naira only, inside NewDish's range
        if amount % 100 != 0:
            return None
        naira = amount // 100
        return naira if 1 <= naira <= int_max else None
    assert accept(250000) == 2500
    assert accept(250050) is None
    assert accept(214_748_364_700) == int_max
    assert accept(214_748_364_800) is None
    return True


# ---------------------------------------------------------------- 024 kobo filters, retiring v1

def kobo_filter_model():
    def min_naira(kobo):   # ceil: a dish must cost at least this many kobo
        return -(-kobo // 100)

    def max_naira(kobo):   # floor: a dish must cost at most this many kobo
        return kobo // 100
    assert min_naira(120001) == 1201 and max_naira(250050) == 2500
    prices = [1200, 1201, 1500, 2500, 2501]
    kept = [p for p in prices if min_naira(120001) <= p <= max_naira(250050)]
    assert kept == [1201, 1500, 2500]
    # the same keep-set computed in kobo, with no rounding at all
    assert kept == [p for p in prices if 120001 <= p * 100 <= 250050]
    return kept


DEPRECATED = dt.datetime(2027, 1, 1, tzinfo=dt.timezone.utc)
SUNSET = dt.datetime(2027, 7, 1, tzinfo=dt.timezone.utc)
WEEKS = [(1, 840, 1200), (8, 300, 1500), (20, 12, 1600)]   # (week, v1 + legacy requests, all menu requests)


def retirement_model():
    assert int(DEPRECATED.timestamp()) == 1798761600
    assert SUNSET.strftime('%a, %d %b %Y %H:%M:%S GMT') == 'Thu, 01 Jul 2027 00:00:00 GMT'
    assert (SUNSET - DEPRECATED).days == 181
    shares = [round(100 * v1 / total, 2) for _, v1, total in WEEKS]
    assert shares == [70.0, 20.0, 0.75]
    return shares


# ---------------------------------------------------------------- 025 docs from types

def schema_model():
    # NewDish: [Required] -> required; [StringLength(80, MinimumLength = 1)] -> minLength, maxLength;
    # [Range(1, int.MaxValue)] -> minimum, maximum
    keywords = {'Required': 1, 'StringLength': 2, 'Range': 2}
    assert sum(keywords.values()) == 5 and len(keywords) == 3
    # menu operations whose success answer carries a named body schema
    before = 0                                    # every handler returns IResult: no body known
    after = sum(1 for (_, _, s, _) in MENU if s != 204)
    assert (before, after) == (0, 7)
    return after


# ---------------------------------------------------------------- 026 two documents

def documents_model():
    ops = pin_model()
    v1 = [op for op in ops if not op[1].startswith('/v2/')]
    v2 = [op for op in ops if not op[1].startswith('/v1/') and not op[1].startswith('/menu')]
    shared = [op for op in v1 if op in v2]
    assert (len(v1), len(v2), len(shared)) == (24, 16, 8)
    assert len(v1) + len(v2) - len(shared) == 32 == len(ops)
    deprecated_v1 = [op for op in v1 if op[1].startswith('/menu') or op[1].startswith('/v1/')]
    assert len(deprecated_v1) == 16 and len(v1) + len(v2) == 40
    return len(v1), len(v2), len(shared)


def all_models():
    pin_model()
    change_model()
    money_model()
    kobo_filter_model()
    retirement_model()
    schema_model()
    documents_model()


# ---------------------------------------------------------------- pictures

def breaking_changes():
    change_model()
    graph('breaking-changes', 'Eight proposed changes sorted: 3 are safe inside v1 because old clients ignore or '
                              'never meet them, 5 break a client that is already shipped and need a new version',
          f'''
      safe [label="safe in v1: 3\\nadd GET /menu/popular\\nadd optional description\\nnames up to 120 characters", fillcolor="{FILL['ok']}"];
      brk [label="breaking: 5\\nrename priceNaira to price\\nkobo under the same name\\nnew required category\\n404 becomes 400\\nsort meaning flipped", fillcolor="#fee2e2"];
      q [label="does a shipped client\\nread, send or rely on it?"];
      q -> safe [label="no"]; q -> brk [label="yes"];''')


def presenters():
    money_model()
    graph('presenters', 'One service, two presenters: the same Dish with PriceNaira 1500 leaves v1 as priceNaira 1500 '
                        'and leaves v2 as price amount 150000 currency NGN, computed in long so no int wraps',
          f'''
      svc [label="MenuService\\nDish: Jollof rice, PriceNaira 1500"];
      v1 [label="DishV1.From\\npriceNaira: 1500", fillcolor="{FILL['ok']}"];
      v2 [label="DishV2.From\\nprice: amount 150000, currency NGN\\n1500L x 100 in long", fillcolor="{FILL['ok']}"];
      old [label="old phone app"]; new [label="new phone app"];
      svc -> v1 -> old; svc -> v2 -> new;''')


def mounts():
    pin_model()
    graph('mounts', 'Three mounts, one service: the v1 mapping method is called on /menu and on /v1/menu, the v2 '
                    'method on /v2/menu, 8 operations each, so with 6 orders and 2 root operations the pin is 32',
          f'''
      legacy [label="/menu\\nold address, v1 shape\\n8 operations"];
      v1 [label="/v1/menu\\nMapMenuV1\\n8 operations"];
      v2 [label="/v2/menu\\nMapMenuV2\\n8 operations", fillcolor="{FILL['ok']}"];
      svc [label="one MenuService\\none repository, one database"];
      rest [label="/orders 6 + root 2\\nnot versioned"];
      pin [label="8 x 3 + 6 + 2 = 32\\n14 reads + 18 writes", fillcolor="{FILL['ok']}"];
      legacy -> svc; v1 -> svc; v2 -> svc; svc -> pin; rest -> pin;''', rankdir='TB')


def retiring_v1():
    retirement_model()
    graph('retiring-v1', 'Retiring v1: Deprecation at 1 January 2027, Sunset 181 days later on 1 July 2027, '
                         'while the access log shows v1 traffic falling from 70 percent to 20 percent to 0.75 percent',
          f'''
      dep [label="1 Jan 2027\\nDeprecation: @1798761600\\nSunset + Link headers on every v1 answer"];
      w1 [label="week 1\\n840 of 1200 = 70%"];
      w8 [label="week 8\\n300 of 1500 = 20%"];
      w20 [label="week 20\\n12 of 1600 = 0.75%\\nemail the last callers"];
      sun [label="1 Jul 2027, 181 days on\\nv1 answers 410 Gone", fillcolor="#fee2e2"];
      dep -> w1 -> w8 -> w20 -> sun;''')


def docs_from_types():
    schema_model()
    graph('docs-from-types', 'Docs read from types: an IResult handler tells the generator nothing about its body, a '
                             'TypedResults handler names its body, so 7 of the 8 menu operations gain a body schema; '
                             'NewDish turns 3 attributes into 5 schema keywords',
          f'''
      ir [label="Results.Ok returns IResult\\nbody schema: unknown\\n0 of 8 menu operations", fillcolor="#fee2e2"];
      tr [label="TypedResults.Ok returns Ok of Envelope of DishV2\\nbody schema: named\\n7 of 8, DELETE 204 has no body", fillcolor="{FILL['ok']}"];
      nd [label="NewDish attributes: Required, StringLength, Range\\nschema: required, minLength, maxLength,\\nminimum, maximum = 5 keywords"];
      ir -> tr [label="change the return type"]; tr -> nd [style=dashed, label="inputs too"];''', rankdir='TB')


def two_documents():
    documents_model()
    graph('two-documents', 'Two documents, one app: v1 lists 24 operations of which 16 are marked deprecated, v2 '
                           'lists 16, the 8 orders and root operations appear in both, and 24 + 16 - 8 = 32 distinct',
          f'''
      d1 [label="openapi/v1.json\\n/menu 8 + /v1/menu 8 deprecated\\n+ shared 8 = 24"];
      d2 [label="openapi/v2.json\\n/v2/menu 8\\n+ shared 8 = 16", fillcolor="{FILL['ok']}"];
      sh [label="shared, no group name\\n/orders 6 + root 2 = 8"];
      tot [label="24 + 16 - 8 = 32\\nthe pin, counted twice over", fillcolor="{FILL['ok']}"];
      sh -> d1; sh -> d2; d1 -> tot; d2 -> tot;''', rankdir='TB')


def pin_counts():
    pin_model()
    graph('pin-counts', 'The operation pin across batch 5: presenters hold it at 16, three menu mounts take it to 32, '
                        'and the documentation lessons describe those 32 without adding any',
          f'''
      p16 [label="022 and 023\\n16 operations, 8 reads + 8 writes\\nfiles 28 then 30"];
      p32 [label="024 three menu mounts\\n32 operations, 14 reads + 18 writes\\nfiles 33", fillcolor="{FILL['ok']}"];
      hold [label="025 and 026 documents\\n32 held, machinery excluded\\nfiles 35 then 38"];
      p16 -> p32 -> hold;''', rankdir='TB')


if __name__ == '__main__':
    all_models()
    breaking_changes()
    presenters()
    mounts()
    retiring_v1()
    docs_from_types()
    two_documents()
    pin_counts()
    print('aspnet5 pin 16 -> 16 -> 32 -> 32 -> 32 (14 reads + 18 writes; 200x25 201x4 204x3); '
          'files 28 -> 30 -> 33 -> 35 -> 38, migrations 5 held; changes 3 safe 5 breaking; '
          '1500 -> 150000 kobo, int.MaxValue*100 wraps to -100, v2 max 214748364700; '
          'kobo filters 120001 -> 1201 and 250050 -> 2500 keep 3 of 5; deprecation window 181 days, '
          'v1 share 70 -> 20 -> 0.75; NewDish 3 attributes -> 5 keywords, typed bodies 0 -> 7 of 8; '
          'documents 24 + 16 - 8 = 32, 16 deprecated; models passed')
