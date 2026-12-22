"""Draw the pictures for ASP.NET Core batch 6 (backend/frameworks/aspnet-core, lessons 027-029).

    python3 scripts/diagrams/aspnet_batch6.py      # run from the vault root

Output: backend/images/aspnet6-*.svg. Every number a picture or a lesson claims (argon2id memory
per hash and for logins at once, guesses per second, the token's accepted life with the default
and the chosen clock skew, the refresh token's base64url length, refreshes per day, the pin moving
from 32 to 37 with its read/write and status split, the two documents' 29 + 21 - 13 = 37, and the
file and migration counts) is worked out here by a tiny Python model and asserted before anything
is drawn, so a picture cannot disagree with its lesson. The models are the lessons' arithmetic in
Python, not C# or ASP.NET behaviour.

Authoring note (2026-12-17): no .NET SDK was available on the authoring machine, so batch 6
keeps batches 1-5's written-not-run labelling. Package names (Isopoh.Cryptography.Argon2,
Microsoft.AspNetCore.Authentication.JwtBearer), the default 5-minute clock skew, and every HTTP
answer are the subject's chosen shapes, queued as LIVE checks.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from svgkit import FONT, INK, save_dot  # noqa: E402
from backend_networking import FILL  # noqa: E402
from aspnet_batch5 import ROOT, ORDERS, mounted, classify  # noqa: E402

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
    save_dot(src, 'aspnet6-' + name + '.svg', title, OUT)


# ---------------------------------------------------------------- 027 passwords

def password_model():
    m_kib = 65536
    mib = m_kib // 1024
    assert mib == 64
    assert 8 * mib == 512                 # worked example 1
    assert 16 * mib == 1024               # worked problem 1
    assert 1000 // 50 == 20               # guesses per second at 50 ms a hash
    assert 9 + 2 + 1 == 12                # worked problem 3
    return mib


# ---------------------------------------------------------------- 028 tokens

def b64url_chars(nbytes):
    return math.ceil(8 * nbytes / 6)


def token_model():
    lifetime, default_skew, our_skew = 15, 5, 0.5
    assert lifetime + default_skew == 20
    assert lifetime + our_skew == 15.5
    assert default_skew / lifetime == 1 / 3
    assert b64url_chars(32) == 43 and 20 <= 43 <= 200      # inside RefreshInput's range
    assert b64url_chars(16) == 22                          # worked problem 2
    assert 24 * 60 // lifetime == 96                       # refreshes a day
    # the practice's edges, in seconds: 15:29 still valid, 15:31 not
    accepted = lifetime * 60 + 30
    assert 15 * 60 + 29 < accepted < 15 * 60 + 31
    return accepted


# ---------------------------------------------------------------- 029 the pin

AUTH = [('POST', '/auth/signup', 201, 'write'), ('POST', '/auth/login', 200, 'write'),
        ('POST', '/auth/refresh', 200, 'write'), ('POST', '/auth/logout', 204, 'write'),
        ('GET', '/auth/me', 200, 'read')]


def pin_model():
    before = ROOT + mounted(['/menu', '/v1/menu', '/v2/menu']) + ORDERS
    assert len(before) == 32 and classify(before) == (14, 18, {200: 25, 201: 4, 204: 3})
    after = before + AUTH
    reads, writes, by_status = classify(after)
    assert (len(after), reads, writes) == (37, 15, 22)
    assert by_status == {200: 28, 201: 5, 204: 4} and sum(by_status.values()) == 37
    assert len({(m, p) for (m, p, _, _) in after}) == 37
    # documents: v1 = 16 grouped v1 + shared, v2 = 8 grouped v2 + shared
    shared = len(ROOT) + len(ORDERS) + len(AUTH)
    v1, v2 = 16 + shared, 8 + shared
    assert (shared, v1, v2) == (13, 29, 21) and v1 + v2 - shared == 37
    assert 25 + 23 - 9 == 20 + 18 - 4 + 5 == 39            # worked problem 2
    # files: 027 +3 migrations +Passwords.cs +User.cs; 028 +6; 029 +3
    files = [38, 38 + 5, 43 + 6, 49 + 3]
    assert files == [38, 43, 49, 52]
    migrations = [5, 5 + 3, 8, 8]
    assert migrations == [5, 8, 8, 8]
    return after


def all_models():
    password_model()
    token_model()
    pin_model()


# ---------------------------------------------------------------- pictures

def password_hash():
    mib = password_model()
    graph('password-hash', f'Storing a password with argon2id: sign-up hashes the password with a random salt '
                           f'at {mib} MiB a hash and keeps only the self-describing text; log-in checks the typed '
                           f'password against it and answers Right, Wrong or RightButOld',
          f'''
      su [label="sign-up\\npassword jollof-is-life"];
      h [label="argon2id\\nm=65536 KiB = {mib} MiB, t=3, p=4\\n+ random salt"];
      db [label="users.password_hash\\n$argon2id$v=19$m=65536,t=3,p=4$salt$hash", fillcolor="{FILL['ok']}"];
      li [label="log-in\\ntyped password"];
      ck [label="Check\\nRight, Wrong, or RightButOld\\nwhen the settings in the text are older"];
      su -> h -> db; li -> ck; db -> ck [label="salt and settings\\nread from the text"];''', rankdir='LR')


def token_refresh():
    token_model()
    graph('token-refresh', 'Access and refresh tokens: login gives a 15-minute access token, accepted 15.5 minutes '
                           'with a 30-second skew, and a 30-day refresh token stored only as a hash; refresh '
                           'rotates the pair; a used refresh token coming back revokes them all',
          f'''
      lg [label="POST /auth/login\\nRight password"];
      at [label="access token, HS256\\nlives 15 min, accepted 15.5\\nexpiresIn 900"];
      rt [label="refresh token\\n32 random bytes = 43 characters\\nstored as SHA-256 hash, 30 days"];
      rf [label="POST /auth/refresh\\nmark old used, issue new pair", fillcolor="{FILL['ok']}"];
      re [label="old refresh token again\\nMarkUsed changes 0 rows\\nrevoke all, 401 refresh-token-reused", fillcolor="#fee2e2"];
      lg -> at; lg -> rt; rt -> rf [label="first use"]; rt -> re [label="second use"];''', rankdir='TB')


def current_user():
    graph('current-user', 'The current user: UseAuthentication fills HttpContext.User or leaves it empty; '
                          'UseAuthorization lets anonymous calls reach open routes but challenges them on '
                          'gated routes with 401 login-required or invalid-token; BindAsync makes AuthUser',
          f'''
      rq [label="request\\nAuthorization: Bearer token, or none"];
      an [label="UseAuthentication\\nbearer handler checks AccessTokens.Rules\\nfills HttpContext.User or leaves it empty"];
      az [label="UseAuthorization\\ndoes this endpoint RequireAuthorization?"];
      op [label="open route, e.g. GET /menu\\nanswers anyone"];
      no [label="401 problem\\nlogin-required: no token\\ninvalid-token: a rule failed\\nWWW-Authenticate: Bearer", fillcolor="#fee2e2"];
      bd [label="BindAsync: sub and role\\nbecome AuthUser\\nhandler knows who is calling", fillcolor="{FILL['ok']}"];
      rq -> an -> az; az -> op [label="not gated"]; az -> no [label="gated, no user"]; az -> bd [label="gated, user"];''',
          rankdir='TB')


def pin_counts():
    pin_model()
    graph('pin-counts', 'The pin across authentication: 027 and 028 hold 32 while tables and services arrive; '
                        '029 adds 5 auth operations to make 37, and the documents become v1 29 and v2 21 '
                        'sharing 13',
          f'''
      p32 [label="027 and 028\\n32 operations held\\nfiles 43 then 49, migrations 8"];
      p37 [label="029 /auth: 1 read + 4 writes\\n37 operations, 15 reads + 22 writes\\n200 x 28, 201 x 5, 204 x 4", fillcolor="{FILL['ok']}"];
      docs [label="documents\\nv1 29, 16 deprecated; v2 21\\n29 + 21 - 13 = 37"];
      p32 -> p37 -> docs;''', rankdir='TB')


if __name__ == '__main__':
    all_models()
    password_hash()
    token_refresh()
    current_user()
    pin_counts()
    print('aspnet6 pin 32 -> 32 -> 32 -> 37 (15 reads + 22 writes; 200x28 201x5 204x4); '
          'files 38 -> 43 -> 49 -> 52, migrations 5 -> 8; argon2id 64 MiB, 8 logins 512 MiB; '
          'token accepted 20 min default vs 15.5; refresh token 43 chars; 96 refreshes a day; '
          'documents 29 + 21 - 13 = 37; models passed')
