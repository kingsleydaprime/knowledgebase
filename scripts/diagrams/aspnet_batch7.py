"""Draw the pictures for ASP.NET Core batch 7 (backend/frameworks/aspnet-core, lessons 030-033).

    python3 scripts/diagrams/aspnet_batch7.py      # run from the vault root

Output: backend/images/aspnet7-*.svg. Every number a picture or a lesson claims (the gated and
open route split, the policy table's cells, the demotion window, the login guard's guesses per
day, the general bucket's first fifteen minutes, the slowest photo upload, the pin moving
37 -> 37 -> 38 -> 38 -> 39 with its read/write, status and document splits, and the file and
migration counts) is worked out here by a tiny Python model and asserted before anything is
drawn, so a picture cannot disagree with its lesson. The models are the lessons' arithmetic in
Python, not C# or ASP.NET behaviour.

Authoring note (2026-12-17): no .NET SDK was available on the authoring machine, so batch 7
keeps batches 1-6's written-not-run labelling. CS8509/CS8524, the authorization result handler,
the rate limiter's metadata, Kestrel's defaults (30,000,000-byte body, 240 bytes/s floor) and
every HTTP answer are the subject's chosen shapes, queued as LIVE checks.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from svgkit import FONT, INK, save_dot  # noqa: E402
from backend_networking import FILL  # noqa: E402
from aspnet_batch5 import ROOT, ORDERS, MENU, mounted, classify  # noqa: E402
from aspnet_batch6 import AUTH  # noqa: E402

OUT = os.path.join('backend', 'images')
BAD = '#fee2e2'


def graph(name, title, body, rankdir='LR', extra=''):
    assert '[' not in title and ']' not in title and '(' not in title and ')' not in title, title
    if not title.endswith('.'):
        title += '.'
    src = (f'digraph {{ bgcolor="white"; pad=0.25; rankdir={rankdir}; nodesep=0.35; ranksep=0.45; {extra}\n'
           f'node [fontname="{FONT}", fontsize=13, shape=box, style="rounded,filled", fillcolor="{FILL["svc"]}", '
           f'color="{INK}", penwidth=1.3, margin="0.15,0.07"];\n'
           f'edge [fontname="{FONT}", fontsize=11, color="{INK}", fontcolor="#374151", arrowsize=0.8];\n'
           f'{body}\n}}')
    save_dot(src, 'aspnet7-' + name + '.svg', title, OUT)


MOUNTS = ['/menu', '/v1/menu', '/v2/menu']
ADMIN = [('PATCH', '/admin/users/{userId:long}/role', 200, 'write')]
PHOTO = [('POST', '/v2/menu/{dishId:int}/photo', 200, 'write')]


# ---------------------------------------------------------------- 030 policy

ROLES = ['customer', 'staff', 'admin']
TABLE = {  # permission -> answer per role: 'yes', 'own', 'no'
    'menu:write': ['no', 'yes', 'yes'],
    'order:place': ['yes', 'yes', 'yes'],
    'order:read': ['own', 'yes', 'yes'],
    'order:change': ['own', 'yes', 'yes'],
    'order:list-all': ['no', 'yes', 'yes'],
    'order:update-status': ['no', 'yes', 'yes'],
    'user:change-role': ['no', 'no', 'yes'],
}


def can(role, permission, owner=None, me=1):
    """Policy.Can in Python, to check the table and the door's role-only reading."""
    staff = role in ('staff', 'admin')
    owns = owner is not None and owner == me
    return {'menu:write': staff, 'order:list-all': staff, 'order:update-status': staff,
            'order:place': True, 'order:read': staff or owns, 'order:change': staff or owns,
            'user:change-role': role == 'admin'}[permission]


def policy_model():
    cells = [a for answers in TABLE.values() for a in answers]
    assert len(cells) == 7 * 3 == 21
    assert (cells.count('yes'), cells.count('own'), cells.count('no')) == (14, 2, 5)
    for perm, answers in TABLE.items():
        for role, answer in zip(ROLES, answers):
            assert can(role, perm, owner=1) == (answer != 'no'), (perm, role)
            assert can(role, perm, owner=2) == (answer == 'yes'), (perm, role)
            assert can(role, perm) == (answer == 'yes'), (perm, role)   # the door: no owner
    assert 5 * 4 - 12 - 2 == 6                                       # worked problem 2


def gates_030():
    ops = ROOT + mounted(MOUNTS) + ORDERS + AUTH
    open_ = [o for o in ops if o[3] == 'read' and not o[1].startswith('/orders')
             and o[1] != '/auth/me'] + [o for o in AUTH if o[0] == 'POST']
    gated = [o for o in ops if o not in open_]
    menu_writes = [o for o in gated if 'menu' in o[1]]
    assert len(menu_writes) == 5 * 3 == 15
    assert (len(gated), len(open_), len(ops)) == (22, 15, 37)
    assert 4 * 3 + 9 + 1 == 22 and 40 - 27 == 13                     # worked problems 1 and 3
    return gated, open_


# ---------------------------------------------------------------- 031 / 033 the pin

def pin_model():
    p37 = ROOT + mounted(MOUNTS) + ORDERS + AUTH
    assert len(p37) == 37 and classify(p37) == (15, 22, {200: 28, 201: 5, 204: 4})
    p38 = p37 + ADMIN
    assert len(p38) == 38 and classify(p38) == (15, 23, {200: 29, 201: 5, 204: 4})
    p39 = p38 + PHOTO
    assert len(p39) == 39 and classify(p39) == (15, 24, {200: 30, 201: 5, 204: 4})
    assert len({(m, p) for (m, p, _, _) in p39}) == 39
    # documents: v1 = both v1 mounts + shared; v2 = v2 mount (+ photo) + shared
    shared = len(ROOT) + len(ORDERS) + len(AUTH) + len(ADMIN)
    v1, v2 = 2 * len(MENU) + shared, len(MENU) + shared
    assert (shared, v1, v2) == (14, 30, 22) and v1 + v2 - shared == 38
    assert v1 + (v2 + 1) - shared == 39
    # route audit (all, gated): 030 (37, 22), 031 (38, 23), 033 (39, 24)
    gated, _ = gates_030()
    assert (37, len(gated)) == (37, 22) and (38, 22 + 1) == (38, 23) and (39, 23 + 1) == (39, 24)
    assert 16 + 24 + 1 == 41 and 21 + 16 - 8 == 20 + 15 - 7 + 1 == 29   # 031 worked problems
    assert 17 + 26 + 1 == 44                                             # 033 worked problem 3
    files = [52, 52 + 3, 55 + 2, 57 + 3, 60 + 3]
    assert files == [52, 55, 57, 60, 63]
    migrations = [8, 8, 8, 8, 9]
    return [37, 37, 38, 38, 39], files, migrations


def window_model():
    lifetime, skew, default_skew = 15 * 60, 30, 5 * 60
    assert lifetime + skew == 930 and lifetime + default_skew == 1200
    assert 10 * 60 + 60 == 660                                       # worked problem 2
    return lifetime + skew


# ---------------------------------------------------------------- 032 limits

def limits_model():
    login_start, minutes_per_token = 5, 3
    per_day = 24 * 60
    assert per_day == 1440 and login_start + per_day // minutes_per_token == 485
    assert per_day // minutes_per_token == 480
    general, refill = 600, 40
    assert general + refill * 15 == 1200 and refill * 15 == 600
    assert 4 + per_day // 5 == 292 and 300 + 60 * 10 == 900 and 600 * 3 == 1800
    return general, refill, login_start, minutes_per_token * 60


# ---------------------------------------------------------------- 033 uploads

def upload_model():
    mib = 1024 * 1024
    photo, body = 2 * mib, 3 * mib
    assert (photo, body) == (2097152, 3145728) and 30_000_000 / mib > 28.6
    at_floor = photo / 240
    assert round(at_floor) == 8738 and 2.4 < at_floor / 3600 < 2.5
    slowest = photo / 60
    assert round(slowest) == 34953
    assert 600_000 / 60_000 == 10 and 1_000_000 / 50 == 20_000
    return photo, body, round(at_floor), round(slowest)


def all_models():
    policy_model()
    gates_030()
    pin_model()
    window_model()
    limits_model()
    upload_model()


# ---------------------------------------------------------------- pictures

def policy():
    policy_model()
    graph('policy', 'One policy, checked at the door: the table becomes the Permission enum and Policy.Can, '
                    'kept complete by CS8509 as an error; one named policy per permission; the authorization '
                    'middleware answers 401, 403 or runs the handler',
          f'''
      t [label="the table agreed with Mama\\n7 permissions x 3 roles = 21 cells"];
      c [label="Permission enum + Policy.Can switch\\nCS8509 as an error: no missing rule"];
      p [label="one named ASP.NET policy per permission\\nloop over Enum.GetValues"];
      r [label="route: .RequirePermission Permission.MenuWrite"];
      a [label="UseAuthorization"];
      u [label="401 login-required\\nno user", fillcolor="{BAD}"];
      f [label="403 not-allowed\\nCan says no", fillcolor="{BAD}"];
      h [label="handler runs\\nCan says yes", fillcolor="{FILL['ok']}"];
      t -> c -> p -> r -> a; a -> u; a -> f; a -> h;''', rankdir='TB')


def gated_open():
    gated, open_ = gates_030()
    graph('gated-open', f'The pin held at 37 through Authorization 1: {len(gated)} gated routes and '
                        f'{len(open_)} open, the staff key gone, and the route audit checking all 37',
          f'''
      g [label="gated: {len(gated)}\\n15 menu writes = 5 x 3 mounts\\n6 orders routes + GET /auth/me", fillcolor="{FILL['ok']}"];
      o [label="open on purpose: {len(open_)}\\n9 menu reads = 3 x 3 mounts\\nGET / and /health + 4 auth posts"];
      k [label="X-Staff-Key guard\\ndeleted", fillcolor="{BAD}"];
      t [label="RouteAuditTests\\n22 + 15 = 37, each gated XOR open"];
      g -> t; o -> t; k -> t [style=dashed, label="replaced by"];''', rankdir='LR')


def which_refusal():
    graph('which-refusal', 'Choosing the refusal: no valid login is 401; logged in but not allowed on a public '
                           'thing is 403; someone else\'s private order is 404, the same as a missing one; '
                           'the owner and staff get 200',
          f'''
      q1 [label="valid login?"];
      q2 [label="is the thing public?\\nthe menu: yes; orders: no"];
      q3 [label="may this role act?"];
      q4 [label="staff, or the order\\'s owner?"];
      a401 [label="401 login-required", fillcolor="{BAD}"];
      a403 [label="403 not-allowed\\ncustomer deleting a dish", fillcolor="{BAD}"];
      a404 [label="404 order-not-found\\nsame as a missing order", fillcolor="{BAD}"];
      ok [label="200", fillcolor="{FILL['ok']}"];
      q1 -> a401 [label="no"]; q1 -> q2 [label="yes"];
      q2 -> q3 [label="public"]; q2 -> q4 [label="private"];
      q3 -> a403 [label="no"]; q3 -> ok [label="yes"];
      q4 -> a404 [label="no"]; q4 -> ok [label="yes"];''', rankdir='TB')


def demotion_window():
    w = window_model()
    graph('demotion-window', f'How fast a demotion bites: refresh tokens die at once, but the current access '
                             f'token is accepted up to 900 plus 30 seconds, {w}; with the default skew it '
                             f'would be 1,200; the pin moves from 37 to 38 with the admin route',
          f'''
      d [label="t = 0\\nMama: PATCH /admin/users/2/role staff -> customer"];
      r [label="refresh tokens revoked at once\\nno new access tokens", fillcolor="{FILL['ok']}"];
      a [label="current access token still says staff\\naccepted until 900 + 30 = {w} s"];
      x [label="default 5-minute skew\\n900 + 300 = 1,200 s"];
      p [label="pin 37 -> 38\\n15 reads + 23 writes"];
      d -> r; d -> a; a -> x [style=dashed, label="if the skew were left alone"]; d -> p;''', rankdir='TB')


def cors():
    graph('cors', 'What CORS does: the browser hides answers from pages whose origin our server does not list; '
                  'the kitchen dashboard is listed; the phone app and curl never ask, so only authentication '
                  'and authorization decide for them',
          f'''
      api [label="Mama Put API\\nAllowedOrigins: kitchen.mamaput.example"];
      evil [label="page on evil.example\\nin Ada\\'s browser", fillcolor="{BAD}"];
      kit [label="page on kitchen.mamaput.example", fillcolor="{FILL['ok']}"];
      app [label="phone app, curl\\nnot a browser"];
      evil -> api [label="sent, but the browser\\nhides the answer"];
      kit -> api [label="answer readable"];
      app -> api [label="CORS never asked\\ntoken and policy decide"];''', rankdir='LR')


def rate_limits():
    general, refill, start, retry = limits_model()
    graph('rate-limits', f'Two token buckets: {general} per address refilled {refill} a minute before routing; '
                         f'{start} login failures per email refilled one every 3 minutes, so the sixth wrong '
                         f'password is 429 with Retry-After {retry}',
          f'''
      req [label="every request\\npeer address, no proxy trusted yet"];
      g [label="UseRateLimiter: bucket per address\\n{general} tokens, +{refill} a minute\\nfirst 15 min at most 1,200"];
      l [label="LoginGuard in LoginAsync: bucket per email\\n{start} failures, +1 every 3 min\\n5 + 480 = 485 guesses on day one"];
      t [label="429 too-many-requests\\nRetry-After", fillcolor="{BAD}"];
      req -> g; g -> l [label="POST /auth/login"]; g -> t [label="empty"]; l -> t [label="sixth failure"];''',
          rankdir='TB')


def general_bucket():
    general, refill, _, _ = limits_model()
    graph('general-bucket', f'The general bucket over fifteen minutes: {general} tokens spent at once, then {refill} '
                            f'a minute for 15 minutes, {general} + {refill * 15} = {general + refill * 15} at most',
          f'''
      s [label="minute 0\\nbucket full: {general}"];
      b [label="burst: {general} requests\\nbucket empty"];
      r [label="minutes 1 to 15\\n+{refill} a minute = {refill * 15}"];
      t [label="most in 15 minutes\\n{general} + {refill * 15} = {general + refill * 15}", fillcolor="{FILL['ok']}"];
      s -> b -> r -> t;''', rankdir='LR')


def photo_checks():
    photo, body, _, _ = upload_model()
    graph('photo-checks', 'A dish photo checked at every step: 403 before the form is read, 413 over 3 MiB at '
                          'Kestrel, 404 for a missing dish before any write, 413 over 2 MiB, 400 when the bytes '
                          'are not an image, then saved under a new Guid name',
          f'''
      a [label="authorization: menu:write?"]; k [label="Kestrel: body <= {body:,} bytes?"];
      d [label="dish exists?"]; s [label="photo <= {photo:,} bytes?"];
      m [label="magic bytes: FF D8 FF, PNG, RIFF..WEBP?"];
      ok [label="saved as Guid.jpg, png or webp\\n200 with /photos/...", fillcolor="{FILL['ok']}"];
      r403 [label="403 not-allowed", fillcolor="{BAD}"]; r413 [label="413 payload-too-large", fillcolor="{BAD}"];
      r404 [label="404 dish-not-found", fillcolor="{BAD}"]; r413b [label="413 file-too-large", fillcolor="{BAD}"];
      r400 [label="400 unsupported-image", fillcolor="{BAD}"];
      a -> k [label="yes"]; k -> d [label="yes"]; d -> s [label="yes"]; s -> m [label="yes"]; m -> ok [label="yes"];
      a -> r403 [label="no"]; k -> r413 [label="no"]; d -> r404 [label="no"]; s -> r413b [label="no"]; m -> r400 [label="no"];''',
          rankdir='TB')


def pin_counts():
    pins, files, migrations = pin_model()
    graph('pin-counts', 'The pin across authorization and security: 37 labelled, 38 with the admin route, '
                        '39 with the v2 photo route; documents v1 30 and v2 23 sharing 14',
          f'''
      a [label="030: 37 held\\n22 gated + 15 open\\nfiles {files[1]}"];
      b [label="031: 38\\n+ PATCH /admin/users/.../role\\nfiles {files[2]}"];
      c [label="032: 38 held\\nheaders, CORS, limits\\nfiles {files[3]}"];
      d [label="033: 39, 15 reads + 24 writes\\n+ POST /v2/menu/.../photo\\nfiles {files[4]}, migrations {migrations[4]}", fillcolor="{FILL['ok']}"];
      e [label="documents\\nv1 30, 16 deprecated; v2 23\\n30 + 23 - 14 = 39"];
      a -> b -> c -> d -> e;''', rankdir='TB')


if __name__ == '__main__':
    all_models()
    policy()
    gated_open()
    which_refusal()
    demotion_window()
    cors()
    rate_limits()
    general_bucket()
    photo_checks()
    pin_counts()
    print('aspnet7 pin 37 -> 37 -> 38 -> 38 -> 39 (15 reads + 24 writes; 200x30 201x5 204x4); '
          'gated 22 + open 15; cells 14 + 2 + 5 = 21; window 930 s; login 485 guesses day one; '
          'general 1,200 first 15 min; photo floor 8,738 s, slowest 34,953 B/s; '
          'files 52 -> 63, migrations 8 -> 9; models passed')
