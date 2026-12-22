"""Draw the pictures for Drogon 028-030 (authentication).

    python3 scripts/diagrams/drogon_batch5.py      # run from the vault root

Output: backend/images/drogon5-*.svg. Every number in a picture, a worked example or a quiz of the
three lessons is worked out here and asserted before anything is drawn. The 90 ms for one argon2id
hash was measured with libsodium on a laptop; everything else is the lessons' arithmetic.
"""
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from svgkit import FONT, INK, save_dot  # noqa: E402
from backend_networking import FILL  # noqa: E402

OUT = os.path.join('backend', 'images')
OK, BAD, DB, IDLE, SVC = FILL['ok'], FILL['bad'], FILL['lb'], FILL['client'], FILL['svc']


def graph(name, title, body, rankdir='TB'):
    assert not set('[]()') & set(title), title
    if rankdir == 'LR':  # lift edge labels off the line
        body = re.sub(r'(-> \w+ \[label="[^"]+)"', r'\1\\n "', body)
    src = (f'digraph {{ bgcolor="white"; pad=0.25; rankdir={rankdir}; nodesep=0.35; ranksep=0.45;\n'
           f'node [fontname="{FONT}", fontsize=13, shape=box, style="rounded,filled", fillcolor="{SVC}", '
           f'color="{INK}", penwidth=1.3, margin="0.15,0.07"];\n'
           f'edge [fontname="{FONT}", fontsize=11, color="{INK}", fontcolor="#374151", arrowsize=0.8];\n'
           f'{body}\n}}')
    save_dot(src, 'drogon5-' + name + '.svg', title + '.', OUT)


def minutes(clock):
    h, m = clock.split(':')
    return int(h) * 60 + int(m)


def left(made, life, now):
    """Minutes a token still works."""
    return minutes(made) + life - minutes(now)


def last_done(logins, threads, ms):
    return -(-logins // threads) * ms


def passwords():
    assert 1_000_000 * 90 // 1000 == 90_000 and 90_000 / 3600 == 25 and 1_000_000 / 1_000_000 == 1
    assert last_done(40, 4, 90) == 900 and 4 * 64 == 256 and 40 * 64 == 2560 and 65536 // 1024 == 64
    assert 300_000 * 60 // 1000 == 18_000 and 18_000 / 3600 == 5
    assert last_done(12, 2, 100) == 600 and 400 // 46 == 8 and 8 * 46 == 368 and 32768 // 1024 == 32

    graph('password', 'At sign-up the password and a random salt go into argon2id and only the hash is stored, and at login the typed password is hashed with the same salt and compared', f'''
      p [label="sign up\\njollof-is-life", fillcolor="{IDLE}"]; s [label="random salt", fillcolor="{IDLE}"]; a [label="argon2id\\n64 MB, 90 ms"];
      d [label="users.password_hash\\ncost, salt and hash", fillcolor="{DB}"];
      l [label="log in\\ntyped password", fillcolor="{IDLE}"]; v [label="argon2id again\\nsame salt and cost"]; y [label="same hash\\nlet them in", fillcolor="{OK}"]; n [label="different\\n401", fillcolor="{BAD}"];
      p -> a; s -> a; a -> d; d -> v; l -> v; v -> y; v -> n;''')
    graph('hash-threads', 'On a request thread one login makes the menu requests behind it wait 90 ms, and with separate hashing threads they are answered at once', f'''
      a0 [label="request thread\\nhashes for Ada"]; a1 [label="Bayo and Chidi\\nwant the menu", fillcolor="{IDLE}"]; a2 [label="they wait\\n90 ms", fillcolor="{BAD}"];
      b0 [label="request thread\\ngives the hash away"]; bw [label="hashing thread\\n90 ms for Ada", fillcolor="{DB}"]; b1 [label="Bayo and Chidi\\nwant the menu", fillcolor="{IDLE}"]; b2 [label="answered\\nat once", fillcolor="{OK}"];
      a0 -> a1 -> a2; b0 -> bw; b0 -> b1 -> b2;''')
    graph('guess-cost', 'Trying a million passwords on one account takes 1 second with SHA-256 and 25 hours with argon2id', f'''
      l [label="a list of\\n1,000,000 passwords", fillcolor="{DB}"]; a [label="SHA-256\\n1 microsecond each"]; ar [label="1 second", fillcolor="{BAD}"];
      b [label="argon2id\\n90 ms each"]; br [label="90,000 s\\n25 hours", fillcolor="{OK}"]; l -> a -> ar; l -> b -> br;''')
    graph('rush', '40 logins on 4 threads take 10 rounds of 90 ms, so the last finishes at 900 ms', f'''
      a [label="round 1\\n4 logins\\nat 90 ms"]; b [label="round 2\\n8 done\\nat 180 ms"]; c [label="...", fillcolor="{IDLE}"]; d [label="round 10\\n40 done\\nat 900 ms", fillcolor="{OK}"];
      a -> b -> c -> d;''', 'LR')
    graph('memory', 'With 4 hashing threads the rush uses 256 MB, and with a thread for each login it uses 2560 MB', f'''
      l [label="40 logins\\ntogether", fillcolor="{DB}"]; a [label="4 at a time\\n4 × 64 MB"]; ar [label="256 MB", fillcolor="{OK}"]; b [label="all at once\\n40 × 64 MB"]; br [label="2560 MB", fillcolor="{BAD}"];
      l -> a -> ar; l -> b -> br;''')


def tokens():
    assert 1798812300 - 1798811400 == 900 == 15 * 60
    assert left('14:50', 15, '14:58') == 7 and 43 * 6 == 258 and 64 ** 43 == 2 ** 258
    assert 2 ** 258 // 10 ** 76 == 46 and 26 ** 10 // 10 ** 12 == 141
    assert 1800001200 - 1800000000 == 1200 == 20 * 60 and left('09:40', 30, '09:52') == 18
    assert 16 ** 32 == 2 ** 128 and 8 * 60 // 20 == 24

    # the theft, played both ways: whoever comes second sets off the alarm
    for first, second in (('Ada', 'thief'), ('thief', 'Ada')):
        used, live, alarm = set(), {'R1'}, None
        for who in (first, second):
            if 'R1' in used:
                live.clear()
                alarm = who
            else:
                used.add('R1')
                live = {'R2'}
        assert alarm == second and not live

    graph('jwt', 'A token has three pieces: a header with the algorithm, a payload with the claims, and a signature made from the first two and the secret', f'''
      h [label="header\\nHS256"]; p [label="payload\\nuser 42, customer,\\nends 15:05"]; k [label="the secret\\nonly on the server", fillcolor="{BAD}"]; s [label="signature", fillcolor="{OK}"];
      t [label="header.payload.signature", fillcolor="{DB}"];
      h -> s; p -> s; k -> s; h -> t; p -> t; s -> t;''')
    graph('stolen-access', 'A token made at 14:50 ends at 15:05, so a thief who copies it at 14:58 has 7 minutes', f'''
      a [label="14:50\\nmade"]; b [label="14:58\\ncopied", fillcolor="{BAD}"]; c [label="15:05\\nends", fillcolor="{OK}"];
      a -> b [label="8 min"]; b -> c [label="7 min"];''', 'LR')
    graph('bits', 'Each of 43 characters gives 6 bits, 258 bits in all', f'''
      a [label="1 character\\n64 choices"]; b [label="64 = 2 × 2 × 2 × 2 × 2 × 2\\n6 bits"]; c [label="43 characters\\n43 × 6 = 258 bits", fillcolor="{OK}"]; a -> b -> c;''', 'LR')
    graph('reuse', 'Whoever sends the used token second sets off the alarm, every token is revoked, and only Ada can log in again', f'''
      s [label="Ada and a thief\\nboth have R1", fillcolor="{DB}"]; a [label="the first one sends R1\\nand gets R2"]; b [label="the second one sends R1\\nit's already used", fillcolor="{BAD}"];
      r [label="revoke every token\\nof this user"]; y [label="Ada\\nlogs in again", fillcolor="{OK}"]; n [label="the thief\\nhas no password", fillcolor="{BAD}"];
      s -> a -> b -> r; r -> y; r -> n;''')


def routes():
    opened, login, kitchen = 3 * 3 + 4 + 2, 3 + 1, 5 * 3 + 3
    assert (opened, login, kitchen, opened + login + kitchen) == (15, 4, 18, 37) and 32 + 5 == 37
    assert 8 + 6 + 5 == 19 and 8 + 8 + 6 + 5 == 27 and 27 + 10 == 37 and 19 * 2 - 6 - 5 == 27
    assert left('10:00', 15, '10:04') == 11 and left('18:30', 20, '18:37') == 13
    assert 6 * 2 + 9 + 5 == 26 and 2 * 2 + 5 == 9 and 24 + 3 + 4 == 31 and len('Bearer ') == 7

    graph('current-user', 'With no token or a bad one the filter answers 401 and the handler never runs, and with a good token it puts the user on the request and the handler reads it', f'''
      r [label="POST /orders", fillcolor="{IDLE}"]; f [label="LoginRequired\\nchecks the token"]; a [label="401 login-required", fillcolor="{BAD}"]; b [label="401 invalid-token", fillcolor="{BAD}"];
      u [label="on the request:\\nuser 42, customer", fillcolor="{DB}"]; h [label="placeOrder\\ncurrentUser", fillcolor="{OK}"];
      r -> f; f -> a [label="  no token"]; f -> b [label="  bad token"]; f -> u [label="  good token"]; u -> h;''')
    graph('locks', '37 operations: 15 are open, 4 need a login and 18 need kitchen staff', f'''
      t [label="37 operations", fillcolor="{DB}"]; a [label="15 open\\n9 menu, 4 accounts, 2 root", fillcolor="{IDLE}"]; b [label="4 LoginRequired\\n3 orders, 1 me"]; c [label="18 KitchenOnly\\n15 menu, 3 orders", fillcolor="{OK}"];
      t -> a; t -> b; t -> c;''')
    graph('docs', 'Each document has 19 operations, and 27 different ones are described, which with the 10 left out makes 37', f'''
      m1 [label="8 on /v1/menu"]; o [label="6 orders\\n5 accounts", fillcolor="{DB}"]; m2 [label="8 on /v2/menu"]; d1 [label="v1.json\\n19 operations", fillcolor="{OK}"]; d2 [label="v2.json\\n19 operations", fillcolor="{OK}"];
      m1 -> d1; o -> d1; o -> d2; m2 -> d2;''')
    graph('tunde', "Tunde's role goes at 10:04 but his token says staff until 10:15, 11 minutes more", f'''
      a [label="10:00\\ntoken made\\nstaff"]; b [label="10:04\\nrole removed", fillcolor="{BAD}"]; c [label="10:15\\ntoken ends", fillcolor="{OK}"];
      a -> b [label="4 min"]; b -> c [label="11 min"];''', 'LR')


if __name__ == '__main__':
    passwords()
    tokens()
    routes()
