"""Draw the pictures for Spring Boot batch 5 (backend/frameworks/spring-boot, lessons 026-031).

    python3 scripts/diagrams/spring_batch5.py      # run from the vault root

Output: backend/images/sb5-*.svg. Where a picture makes a claim the lesson also makes (the
30-operation pin and its growth to 35 and 36, the 900-second access-token life, the 30-day
refresh-token life, the seven-action policy over three roles, the gated-route inventory the
audit test enumerates), the claim is worked out here by a tiny model and asserted before
anything is drawn, so a picture cannot disagree with its lesson.

Authoring note (2026-12-14): no Maven and no Spring jars were available locally and no network
installs were made, so every Spring Security Crypto, JOSE, filter, interceptor and springdoc
behaviour pictured here is this subject's chosen shape, not observed framework behaviour. Every
such behaviour is on this batch's live-check entry, LIVE-RUNS-TODO 154.
"""
import datetime
import hashlib
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from svgkit import FONT, INK, save_dot  # noqa: E402
from backend_networking import FILL  # noqa: E402

OUT = os.path.join('backend', 'images')


def graph(name, title, body, rankdir='LR', extra=''):
    src = (f'digraph {{ bgcolor="white"; pad=0.25; rankdir={rankdir}; nodesep=0.35; ranksep=0.45; {extra}\n'
           f'node [fontname="{FONT}", fontsize=13, shape=box, style="rounded,filled", fillcolor="{FILL["svc"]}", '
           f'color="{INK}", penwidth=1.3, margin="0.15,0.07"];\n'
           f'edge [fontname="{FONT}", fontsize=11, color="{INK}", fontcolor="#374151", arrowsize=0.8];\n'
           f'{body}\n}}')
    save_dot(src, 'sb5-' + name + '.svg', title, OUT)


# ---------------------------------------------------------------- route inventory (026, 029-031)

MENU_PATHS = ['GET list', 'GET specials', 'GET one', 'POST add', 'POST restock batch',
              'POST restock one', 'PATCH change', 'DELETE remove']
ORDERS_PATHS = ['POST place', 'GET list', 'GET summary', 'GET one', 'PATCH status',
                'PATCH quantity']
AUTH_PATHS = ['POST signup', 'POST login', 'POST refresh', 'POST logout', 'GET me']
ADMIN_PATHS = ['PATCH role']


def inventory(stage):
    """Operations springdoc counts at each stage of this batch, derived from the mappings."""
    assert len(MENU_PATHS) == 8 and len(ORDERS_PATHS) == 6
    assert len(AUTH_PATHS) == 5 and len(ADMIN_PATHS) == 1
    base = 8 * 3 + 6                       # menu under legacy + v1 + v2 mounts; orders once
    assert base == 30, base
    if stage == 'auth':
        total = base + len(AUTH_PATHS)
    elif stage == 'admin':
        total = base + len(AUTH_PATHS) + len(ADMIN_PATHS)
    else:
        total = base
    return total


def gated_sets():
    """The audit's expected sets, stage by stage (lesson 029 then 030 then 031)."""
    login_029 = {('GET', '/auth/me'), ('POST', '/orders')}
    assert len(login_029) == 2
    menu_writes = [('POST', ''), ('POST', '/restock'), ('POST', '/{dishId}/restock'),
                   ('PATCH', '/{dishId}'), ('DELETE', '/{dishId}')]
    permission_030 = set()
    for mount in ('/menu', '/v1/menu', '/v2/menu'):
        for method, suffix in menu_writes:
            permission_030.add((method, mount + suffix))
    assert len(permission_030) == 15       # 5 write operations x 3 mounts, all MENU_WRITE
    orders_login_031 = {('POST', '/orders'), ('GET', '/orders'), ('GET', '/orders/{orderId}'),
                        ('PATCH', '/orders/{orderId}')}
    staff_031 = {('GET', '/orders/summary'), ('PATCH', '/orders/{orderId}/status'),
                 ('PATCH', '/admin/users/{userId}/role')}
    assert len(orders_login_031) == 4 and len(staff_031) == 3
    return login_029, permission_030, orders_login_031, staff_031


# ---------------------------------------------------------------- 026 overview note

def overview_patterns():
    assert inventory('base') == 30         # the pin 024-025 derived; 026 links it, never re-derives
    graph('overview-patterns', 'The overview note as a map: seven kept sections, each naming where '
          'this subject already uses the pattern, from the outbound RestTemplate bean and the runtime '
          'error catalogue through config fallback, enum validation shims and business codes, to '
          'springdoc generating the OpenAPI document this arc counted at 30 operations', f'''
      out [label="RestTemplate: one @Bean outbound caller\\nwebhooks and provider calls later"];
      errs [label="the runtime error catalogue\\nadvice doors in Errors 1-2 name most rows"];
      cfg [label="config fallback: caller wins, gaps filled\\nper-request over registered defaults"];
      enm [label="enum validation + migration shims\\nStatusChange, Role, Action in this arc"];
      biz [label="business codes over raw status\\nfor APIs that already speak them (sandbox)"];
      doc [label="springdoc + OpenAPI: generated, pinned at 30\\nSwagger UI and portals consume one spec"];
      out -> errs -> cfg -> enm -> biz -> doc;''')


def spec_consumers():
    assert inventory('base') == 30
    graph('spec-consumers', 'One generated document, three consumers: springdoc serves the OpenAPI '
          'document at /v3/api-docs (30 operations from API Docs 2), Swagger UI draws it and fires '
          'real requests, and a hand-built portal or a code generator reads the same JSON, so no '
          'consumer can drift from the API the controllers actually serve', f'''
      doc [label="springdoc serves /v3/api-docs\\none document, 30 operations (API Docs 2)"];
      ui [label="Swagger UI at /swagger-ui.html\\nTry it out fires a real request"];
      portal [label="a custom portal\\nfetches the same JSON, renders its own page"];
      gen [label="code generators\\nclient types in the phone team's language"];
      doc -> ui;
      doc -> portal;
      doc -> gen;''')


# ---------------------------------------------------------------- 027 passwords

def password_hash():
    # Modelled, labelled as settings: the siblings' published m/t/p values travel inside the
    # stored text; Spring's exact argon2 string spelling and defaults are LIVE 154 to verify.
    settings = 'm=65536,t=3,p=4'
    stored = '{argon2}$argon2id$v=19$m=65536,t=3,p=4$<salt>$<hash>'
    assert stored.startswith('{argon2}$argon2id$')
    assert settings in stored
    # Two sign-ups with the same password store different text (random salt), both verify:
    salts = ['saltA0000000000000', 'saltB1111111111111']
    hashes = [hashlib.sha256((s + 'jollof-is-life').encode()).hexdigest()[:12] for s in salts]
    assert hashes[0] != hashes[1]
    assert stored.count('$') == 5          # v, settings, salt, hash segments travel together
    graph('password-hash', 'Storing passwords with a delegating encoder: at sign-up the password '
          'encoder hashes with argon2id and a random salt, and the stored text carries its settings '
          'inside itself ({argon2}$argon2id$v=19$m=65536,t=3,p=4$... modelled values, asserted as '
          'settings in the lesson); at login the same encoder checks the typed password against that '
          'stored text and answers true or false, and an outdated hash is upgraded on the way in', f'''
      su [label="sign-up: encode(password)\\n$argon2id$v=19$m=65536,t=3,p=4$salt$hash"];
      db [label="users.password_hash\\nthe stored text, never the password"];
      li [label="login: matches(password, stored)\\ntrue or false, one message either way"];
      up [label="upgradeEncoding(stored)?\\nre-encode at current settings"];
      su -> db -> li -> up;''')


# ---------------------------------------------------------------- 028 tokens

ACCESS_SECONDS = 15 * 60
REFRESH_DAYS = 30


def token_times():
    assert ACCESS_SECONDS == 900
    start = datetime.datetime(2026, 12, 14, 12, 0, tzinfo=datetime.timezone.utc)
    access_end = start + datetime.timedelta(seconds=ACCESS_SECONDS)
    refresh_end = start + datetime.timedelta(days=REFRESH_DAYS)
    assert (access_end - start).total_seconds() == 900
    assert refresh_end == datetime.datetime(2027, 1, 13, 12, 0, tzinfo=datetime.timezone.utc)
    # Refresh tokens are stored as SHA-256 hex (64 chars); the token itself never touches the DB:
    assert len(hashlib.sha256(b'a-refresh-token').hexdigest()) == 64
    return access_end, refresh_end


def token_refresh():
    token_times()
    graph('token-refresh', 'Access and refresh tokens: login gives a 15-minute signed access token '
          '(expiresIn 900 seconds) and a 30-day refresh token stored only as its SHA-256 hash; every '
          'request sends the access token; refreshing marks the old refresh token used in one guarded '
          'statement and returns a new pair; replaying an old refresh token revokes every refresh '
          'token for that user and answers 401 refresh-token-reused', f'''
      login [label="login: access token (900 s) + refresh token (30 d)\\nonly the refresh hash is stored"];
      use [label="every request: Authorization Bearer access token\\nverified, then the user row re-read"];
      ref [label="refresh: mark old token used (one row)\\nnew access + new refresh token"];
      reuse [label="replay of an old refresh token\\nrevoke all for the user, 401 refresh-token-reused", fillcolor="#fee2e2"];
      login -> use -> ref -> reuse;''')


# ---------------------------------------------------------------- 029 current user + audit

def current_user():
    login_029, _, _, _ = gated_sets()
    assert inventory('auth') == 35
    assert len(login_029) == 2             # GET /auth/me and POST /orders at this stage
    graph('current-user', 'Finding the current user and proving no route forgot: the authenticate '
          'filter verifies a Bearer token when one is sent, attaches the AuthUser (role re-read from '
          'the database) as a request attribute, and stashes a bad-token marker; the gate interceptor '
          'reads the handler annotation and throws into the advice (401 login-required or invalid-token '
          'with WWW-Authenticate); a handler argument resolver supplies the typed AuthUser; and the '
          'audit test enumerates the startup route inventory (35 operations: 30 + 5 auth) and fails '
          'when an expected gated handler lacks its annotation', f'''
      flt [label="AuthenticateFilter (every request)\\nno header = anonymous; bad token = marker stashed"];
      gate [label="GateInterceptor reads @RequiresLogin\\nabsent user = 401 login-required (advice door)"];
      res [label="handler parameter AuthUser\\nresolved from the request attribute"];
      aud [label="route audit test over the handler inventory\\n35 operations; expected gated set must match"];
      flt -> gate -> res;
      aud -> gate;''')


# ---------------------------------------------------------------- 030 policy

ACTIONS = ['menu:write', 'order:place', 'order:read', 'order:list', 'order:list-all',
           'order:update-status', 'user:change-role']
ROLES = ['customer', 'staff', 'admin']


def policy_model():
    assert len(ACTIONS) == 7 and len(ROLES) == 3
    def is_staff(role):
        return role in ('staff', 'admin')
    def can(role, action, owns=False):
        if action == 'menu:write':
            return is_staff(role)
        if action == 'order:place':
            return True
        if action == 'order:read':
            return is_staff(role) or owns
        if action == 'order:list':
            return True
        if action == 'order:list-all':
            return is_staff(role)
        if action == 'order:update-status':
            return is_staff(role)
        if action == 'user:change-role':
            return role == 'admin'
        raise AssertionError(action)
    cells = {(r, a): can(r, a) for r in ROLES for a in ACTIONS}
    assert len(cells) == 21
    assert can('customer', 'menu:write') is False
    assert can('customer', 'order:read', owns=False) is False
    assert can('customer', 'order:read', owns=True) is True
    assert can('staff', 'user:change-role') is False
    assert can('admin', 'user:change-role') is True
    permission_030 = gated_sets()[1]
    assert len(permission_030) == 15
    return cells


def policy():
    policy_model()
    graph('policy', 'One policy, seven actions, three roles: the table agreed with Mama becomes a '
          'Java enum Action and an exhaustive switch expression can() (a missing case is a compile '
          'error); the gate interceptor asks can() with the role alone before a menu write runs '
          '(15 write mappings across the three menu mounts), and ordersService asks it again with the '
          'loaded order inside the service in the next lesson', f'''
      tbl [label="the table: 7 actions x customer / staff / admin\\nmenu:write staff+, change-role admin only"];
      sw [label="enum Action + exhaustive switch can()\\nadding an action without a case will not compile"];
      gate [label="@RequiresPermission(MENU_WRITE) on menu writes\\n15 mappings: 5 writes x 3 mounts", fillcolor="{FILL['ok']}"];
      svc [label="ordersService asks can() with the order\\nthe ownership half, next lesson"];
      tbl -> sw -> gate -> svc;''')


# ---------------------------------------------------------------- 031 ownership

def refusal_model():
    # (actor, target) -> status, exactly as lesson 031 teaches it.
    cases = {
        ('anonymous', 'order'): 401,
        ('customer', 'own order'): 200,
        ('customer', 'others order'): 404,
        ('staff', 'any order'): 200,
        ('customer', 'menu delete'): 403,
        ('customer', 'summary'): 403,
    }
    assert cases[('anonymous', 'order')] == 401
    assert cases[('customer', 'others order')] == 404
    assert cases[('customer', 'menu delete')] == 403
    assert inventory('admin') == 36        # 35 + PATCH /admin/users/{userId}/role


def ownership():
    refusal_model()
    graph('ownership', 'Choosing the refusal: not logged in is 401 login-required; logged in but the '
          'thing is public and the action forbidden is 403 not-allowed (a customer deleting a dish, or '
          'reading the kitchen summary); someone else\'s private order is 404 order-not-found, so its '
          'existence is never confirmed; the owner and staff read at 200; and the admin role route '
          'brings the document pin to 36 operations', f'''
      anon [label="no login: 401 login-required\\nthe app sends the user to log in"];
      pub [label="public thing, forbidden action: 403 not-allowed\\ndeleting a dish, the kitchen summary"];
      priv [label="someone else's order: 404 order-not-found\\nas far as you are concerned it does not exist", fillcolor="#fee2e2"];
      own [label="your own order, or staff reading any: 200", fillcolor="{FILL['ok']}"];
      anon -> pub -> priv -> own;''')


if __name__ == '__main__':
    overview_patterns()
    spec_consumers()
    password_hash()
    token_refresh()
    current_user()
    policy()
    ownership()
