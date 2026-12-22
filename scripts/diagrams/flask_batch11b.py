"""Draw the pictures for Flask batch 11b (lessons 088-097, the final batch).

    python3 scripts/diagrams/flask_batch11b.py      # run from the vault root

Output: backend/images/fl11b-*.svg. Every number a lesson prints is worked out
here by a tiny model and asserted before anything is drawn, so a picture cannot
disagree with its lesson: the sick-copy split (333 round-robin against 6
least-in-flight from a seeded simulation), this stack's Postgres connection
budget recomputed from its gunicorn workers and pools (47 of 97 in Compose,
a seven-copy ceiling; 58 of 97 on Kubernetes, a six-copy ceiling), the metrics
flatline a scrape of the alias draws, replica routing cases and the
lag/fresh invariant, partition months touched and the 30 June move date,
certificate dates (14 Dec 2026 + 90 days, renewal 30 days before expiry),
the counted Terraform estate (17 resources), rolling-update bounds and the
pod-stop grace arithmetic (5 + 30 = 35 inside a 45-second grace), and the
flasgger pin held at 63 (no new documented routes in this batch).
"""
import heapq
import os
import random
import sys
from datetime import date, timedelta

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from svgkit import FONT, INK, save_dot  # noqa: E402
from backend_networking import FILL  # noqa: E402

OUT = os.path.join('backend', 'images')
RED = '#dc2626'
GREEN = '#059669'


def graph(name, title, body, rankdir='LR', extra=''):
    src = (f'digraph {{ bgcolor="white"; pad=0.25; rankdir={rankdir}; nodesep=0.35; ranksep=0.45; {extra}\n'
           f'node [fontname="{FONT}", fontsize=13, shape=box, style="rounded,filled", fillcolor="{FILL["svc"]}", '
           f'color="{INK}", penwidth=1.3, margin="0.15,0.07"];\n'
           f'edge [fontname="{FONT}", fontsize=11, color="{INK}", fontcolor="#374151", arrowsize=0.8];\n'
           f'{body}\n}}')
    save_dot(src, 'fl11b-' + name + '.svg', title, OUT)


def svg(name, title, body, rankdir='LR'):
    graph(name, title, body, rankdir=rankdir)


# The flasgger contract pin: 63 after lesson 083's trio, held through batch 11a,
# and no lesson in 088-097 documents a new route, so it never moves here.
PIN = 63
assert PIN == 63, PIN

# ------------------------------------------------------------ 088 scaling out 1

def simulate_sick_copy(policy, seed=42):
    """1,000 requests, ~10 ms apart; two healthy copies answering in 10-30 ms, one
    sick copy in 1,800-2,200 ms. Deterministic under the seeded generator."""
    rng = random.Random(seed)
    in_flight = [0, 0, 0]
    counts = [0, 0, 0]
    events = []  # (finish time, copy)
    rr = 0
    t = 0.0
    for _ in range(1000):
        t += rng.uniform(5, 15)
        while events and events[0][0] <= t:
            _, c = heapq.heappop(events)
            in_flight[c] -= 1
        if policy == 'rr':
            c = rr % 3
            rr += 1
        else:
            c = min(range(3), key=lambda j: (in_flight[j], j))
        counts[c] += 1
        in_flight[c] += 1
        dur = rng.uniform(1800, 2200) if c == 2 else rng.uniform(10, 30)
        heapq.heappush(events, (t + dur, c))
    assert sum(counts) == 1000, counts
    return counts


RR_COUNTS = simulate_sick_copy('rr')
LF_COUNTS = simulate_sick_copy('least')
assert RR_COUNTS == [334, 333, 333], RR_COUNTS          # every third request, whatever copy 2's state
assert LF_COUNTS == [592, 402, 6], LF_COUNTS            # the sick copy only wins when both healthy copies are busy
assert LF_COUNTS[2] < RR_COUNTS[2] // 10, LF_COUNTS


def copies():
    svg('copies',
        'Three API copies behind the gateway: the gateway finds the copies by looking up the name api in a '
        'background thread every 5 seconds and gets three addresses; it checks each copy readiness endpoint '
        'every 2 seconds and a new copy takes no traffic until its first check passes; for each request it '
        'picks the healthy copy with the fewest requests in flight, counted under a lock because gateway '
        'threads run at the same time, and each parked gateway thread is one request in flight',
        r'''
      gw [label="gateway (one Flask factory)\nfind: DNS every 5 s, in a thread\ncheck: /readyz every 2 s\npick: fewest in flight, under a lock"];
      a1 [label="api-1\n4 workers x 4 threads = 16"];
      a2 [label="api-2\n4 workers x 4 threads = 16"];
      a3 [label="api-3\n4 workers x 4 threads = 16"];
      gw -> a1; gw -> a2; gw -> a3;
      gw -> gw [label="name api\n= 3 addresses"];''', rankdir='TB')


def sick_copy():
    svg('sick-copy',
        f'1,000 requests to three copies with copy 2 sick at about 2 seconds per answer: taking turns sends '
        f'333 customers to the sick copy; choosing the healthy copy with the fewest requests in flight sends '
        f'it {LF_COUNTS[2]}, because healthy copies sit near zero in flight while the sick copy count stays '
        f'pinned high; the counts come from the seeded simulation asserted in the diagram script',
        r'''
      rr [label="taking turns (round robin)\ncopy 2 gets 333 of 1,000"];
      lf [label="fewest in flight wins\ncopy 2 gets 6 of 1,000"];
      note [label="healthy copies answer in about 20 ms:\ntheir in-flight count is near zero\nwhile copy 2 sits at its slow ceiling"];
      rr -> note; lf -> note;''', rankdir='TB')


# ------------------------------------------------------------ 089 scaling out 2

# Postgres default max_connections 100, minus the 3 reserved for the superuser.
PG_USABLE = 97
POOL_PER_WORKER = 3            # DB_POOL_MAX, set in this lesson (was 10 per process)
WORKERS_PER_COPY = 4           # gunicorn -w 4, from Production Config and Docker 1
PER_COPY = WORKERS_PER_COPY * POOL_PER_WORKER          # 12 connections per API copy at most
WORKER_POOL = 5                # worker.py is one process, its own pool
NOTIF_WORKERS = 2              # notifications gunicorn workers, pinned in this lesson
NOTIF_PER_COPY = NOTIF_WORKERS * POOL_PER_WORKER       # 6
OTHERS_COMPOSE = WORKER_POOL + NOTIF_PER_COPY          # 11, at one worker and one notifications copy
TOTAL_3 = 3 * PER_COPY + OTHERS_COMPOSE
MAX_COPIES_COMPOSE = (PG_USABLE - OTHERS_COMPOSE) // PER_COPY
assert PG_USABLE == 97 and PER_COPY == 12 and OTHERS_COMPOSE == 11
assert TOTAL_3 == 47, TOTAL_3
assert MAX_COPIES_COMPOSE == 7 and 7 * PER_COPY + OTHERS_COMPOSE == 95 <= PG_USABLE
assert 8 * PER_COPY + OTHERS_COMPOSE == 107 > PG_USABLE
ALERT_AT = 80                  # 80% of the 100 default, the alert threshold from the lesson


def budget():
    svg('budget',
        'Postgres allows 100 connections and keeps 3 for its superuser, leaving 97 usable: each API copy at '
        'most uses 12 (4 gunicorn workers times a pool cap of 3 per worker process), so three copies use 36, '
        'plus the worker at 5 and notifications at 6, which is 47 in all; seven copies use 95, and an eighth '
        'would need 107, more than there are, so seven is the ceiling in Compose',
        r'''
      u [label="97 usable connections\n(100 minus 3 superuser reserve)"];
      c [label="3 API copies: 36\n(4 workers x pool 3 x 3 copies)"];
      o [label="worker 5 + notifications 6 = 11"];
      t [label="47 in all at three copies\nalert at 80; ceiling is 7 copies (95)"];
      u -> t; c -> t; o -> t;''', rankdir='TB')


def metrics_scrape():
    # Every copy counts its own requests. In one window each of the three copies serves 600 more.
    per_copy_increase = 600
    alias_readings = [per_copy_increase] * 3     # a scrape of the alias lands on a different copy each time
    alias_rate = alias_readings[-1] - alias_readings[0]
    summed = per_copy_increase * 3
    assert alias_rate == 0 and summed == 1800, (alias_rate, summed)
    svg('metrics-scrape',
        'Scraping the alias api reaches a different copy each time: every copy served 600 more requests in '
        'the window, so three alias scrapes all read 600 for that window and the rate looks flat at zero, '
        'while scraping each copy separately and summing the per-process registries gives the true 1,800',
        r'''
      a [label="scrape the alias: 600, 600, 600\nlooks flat; rate reads zero"];
      s [label="scrape each copy: 600 + 600 + 600\nsummed without instance: 1,800"];
      a -> s [label="the fix"];''', rankdir='TB')


# ------------------------------------------------------------ 090 read replicas 1

LAG_LIMIT_S = 5.0
FRESH_S = 5.0
assert LAG_LIMIT_S <= FRESH_S, (LAG_LIMIT_S, FRESH_S)   # the invariant that makes one design of two numbers


def route(fresh, lag_s, primary_only=False, usable=True, cache_ok=True):
    """The lesson's routing rule, as a pure function of its four inputs."""
    if primary_only or not usable or not cache_ok:
        return 'primary'
    if lag_s >= LAG_LIMIT_S:
        return 'primary'
    return 'primary' if fresh else 'replica'


ROUTE_CASES = [
    # (fresh, lag, primary_only, usable, cache_ok, expected)
    (False, 0.3, False, True, True, 'replica'),
    (True, 0.3, False, True, True, 'primary'),     # wrote 0.1 s ago, 5 s fresh window open
    (False, 0.3, False, True, True, 'replica'),    # wrote 6 s ago: window closed
    (False, 7.0, False, True, True, 'primary'),    # lag over the limit
    (False, 0.3, True, True, True, 'primary'),     # a decision read
    (False, 0.3, False, True, False, 'primary'),   # cache down: slower, never wrong
]
for fresh, lag, only, usable, ok, expected in ROUTE_CASES:
    got = route(fresh, lag, only, usable, ok)
    assert got == expected, (fresh, lag, only, usable, ok, got, expected)


def replica_setup():
    svg('replica-setup',
        'A streaming replica: the primary takes every write and streams its write-ahead log to the replica, '
        'which replays it and answers reads; the replica was started from a pg_basebackup copy with a '
        'replication slot named replica_1 and connects as the replicator user, which can only stream the log; '
        'the API holds two pools per process, one for writes on the primary and one for replica reads',
        r'''
      p [label="primary postgres:17\nall writes, slot replica_1\nkeeps at most 10 GB of WAL"];
      r [label="replica postgres:17\npg_basebackup bootstrap\nreplays, answers reads"];
      api [label="api copies: two pools per worker\nwrite pool + read pool"];
      p -> r [label="WAL streaming"];
      api -> p [label="writes"];
      api -> r [label="replica reads"];''', rankdir='TB')


def replica_route():
    svg('replica-route',
        'Where a read goes: writes and decision reads always go to the primary; a customer who wrote within '
        'the last 5 seconds reads from the primary; replica lag of 5 seconds or more, a failed probe, or a '
        'dead cache sends everything to the primary; otherwise the replica answers',
        r'''
      q [label="a read arrives"];
      f [label="fresh writer (5 s)\nor primary-only?\nyes -> primary"];
      l [label="lag at least 5 s, probe failed,\nor cache down?\nyes -> primary"];
      r [label="replica"];
      q -> f -> l -> r;''', rankdir='TB')


# ------------------------------------------------------------ 091 partitioning 2

TODAY = date(2027, 6, 10)


def months_touched(days):
    cutoff = TODAY - timedelta(days=days)
    months = set()
    d = cutoff
    while d <= TODAY:
        months.add(d.strftime('%Y_%m'))
        d = date(d.year + (d.month == 12), d.month % 12 + 1, 1)
    return sorted(months)


assert months_touched(7) == ['2027_06'], months_touched(7)
assert months_touched(30) == ['2027_05', '2027_06'], months_touched(30)
assert months_touched(90) == ['2027_03', '2027_04', '2027_05', '2027_06'], months_touched(90)
MARCH_NEWEST = date(2027, 3, 31)
MARCH_MOVES = MARCH_NEWEST + timedelta(days=90) + timedelta(days=1)
assert MARCH_MOVES == date(2027, 6, 30), MARCH_MOVES


def partition_switch():
    svg('partition-switch',
        'Turning the outbox into a partitioned table in December without copying it: add a unique index and '
        'a check that every row is before 1 January 2027 and validate the check while writes continue; make '
        'a new partitioned table; attach the old table as the partition for everything before January with '
        'no scan, thanks to the check; add the January and February partitions; then swap the names in one '
        'short transaction guarded by a 2-second lock timeout',
        r'''
      s1 [label="1. unique (id, occurred_at) + CHECK\nbefore 2027-01-01, validated"];
      s2 [label="2. new partitioned table\nold table attached as pre-2027"];
      s3 [label="3. January and February\npartitions made"];
      s4 [label="4. rename swap\none short transaction"];
      s1 -> s2 -> s3 -> s4;''', rankdir='TB')


def partition_prune():
    svg('partition-prune',
        'On 10 June 2027 a replay of the last 7 days reads only the June 2027 partition; the last 30 days '
        'read May and June; the last 90 days read March to June; a query with no occurred_at condition must '
        'read every partition',
        r'''
      d7 [label="last 7 days\n2027_06 only"];
      d30 [label="last 30 days\n2027_05 + 2027_06"];
      d90 [label="last 90 days\n2027_03 .. 2027_06"];
      all_ [label="no date condition\nevery partition"];
      d7 -> all_; d30 -> all_; d90 -> all_;''', rankdir='TB')


# ------------------------------------------------------------ 092 CI 1

SERVICES = ['api', 'notifications', 'gateway']   # the worker rides the api image (Production Config 2)
assert len(SERVICES) == 3


def ci_pipeline():
    svg('ci-pipeline',
        'Every pull request and every push to main runs the check job with read-only permission: compile and '
        'test scripts for every service against real Postgres and both Redis servers, the contract test '
        'pinning 63 operations against the committed openapi document, and the dependency audit; only on '
        'main and only if check passed, the images job builds the three services in parallel and pushes '
        'them tagged with the full commit SHA, with permission to write packages',
        r'''
      chk [label="check job (read-only)\ncompileall + every test script\ncontract pin 63 + uv audit"];
      img [label="images job (packages: write)\napi, notifications, gateway\ntagged by commit SHA"];
      dep [label="deploy job\nproduction environment (next lessons)"];
      chk -> img -> dep;''', rankdir='TB')


# ------------------------------------------------------------ 093 DNS and TLS

ISSUE = date(2026, 12, 14)
EXPIRY = ISSUE + timedelta(days=90)
RENEW = EXPIRY - timedelta(days=30)
assert EXPIRY == date(2027, 3, 14), EXPIRY
assert RENEW == date(2027, 2, 12), RENEW
assert (RENEW - ISSUE).days == 60 and (EXPIRY - RENEW).days == 30


def ttl_move():
    svg('ttl-move',
        'Moving api to a new server: lower the TTL from 3600 seconds to 300 seconds a day before, so every '
        'cached copy of the long TTL has expired by the move; change the address; for at most 300 seconds '
        'some phones still use the old server, which keeps serving until its log goes quiet; then the TTL '
        'goes back to 3600 seconds',
        r'''
      a [label="a day before\nTTL 3600 -> 300"];
      b [label="move day\npoint A at the new server"];
      c [label="at most 300 s\nsome phones still reach the old one"];
      d [label="old log quiet\nTTL back to 3600"];
      a -> b -> c -> d;''', rankdir='TB')


def cert_renewal():
    svg('cert-renewal',
        'A certificate issued on 14 December 2026 is valid for 90 days to 14 March 2027; Caddy renews when '
        '30 days of life are left, on 12 February 2027, which is 60 days in, so a failed renewal has 30 '
        'days of retries before anything expires',
        r'''
      i [label="issued\n14 Dec 2026"];
      r [label="renewal begins\n12 Feb 2027\n(30 days left)"];
      e [label="expires\n14 Mar 2027\n(90 days)"];
      i -> r -> e;''', rankdir='TB')


# ------------------------------------------------------------ 094 CI 2

def production():
    svg('production',
        'On the production server the firewall lets in ports 22, 80 and 443; Caddy takes 80 and 443, gets '
        'the certificate, and shares requests between two gateway copies, checking each gateway health '
        'route every 2 seconds; the gateways send API requests to the three API copies and the rest to '
        'notifications; nothing else has a published port',
        r'''
      fw [label="firewall: 22, 80, 443 only"];
      cad [label="Caddy: 80 and 443\nTLS ends here"];
      g1 [label="gateway"];
      g2 [label="gateway-2"];
      a [label="api-1, api-2, api-3\n(notifications for its routes)"];
      fw -> cad -> g1; cad -> g2; g1 -> a; g2 -> a;''', rankdir='TB')


def deploy_script():
    svg('deploy-script',
        'The deploy script pulls the new commit-tagged images and runs the migrations as the migrator, '
        'stopping if they fail; replaces api-1, api-2 and api-3 one at a time waiting for health, then the '
        'gateways, notifications and worker; checks readiness on every copy and one real menu request '
        'through the front door; only then records the new tag, and otherwise rolls the previous tag back '
        'and fails the job',
        r'''
      s1 [label="pull + migrate (as migrator)\nfailure stops everything"];
      s2 [label="roll api-1, api-2, api-3\none at a time, waiting healthy"];
      s3 [label="gateways, notifications, worker\nthen smoke checks"];
      s4 [label="pass: record the tag\nfail: previous tag rolls back"];
      s1 -> s2 -> s3 -> s4;''', rankdir='TB')


# ------------------------------------------------------------ 095 CI 3

def expand_contract():
    svg('expand-contract',
        'Renaming dishes name to title in three deploys: first add title and have the new code write both '
        'columns while reading title, with the old code still using name; then stop writing name once every '
        'copy runs the new code; finally drop name when nothing reads or writes it; at every step every '
        'running version finds the columns it needs',
        r'''
      d1 [label="deploy 1 expand\nname + title; new code writes both, reads title"];
      d2 [label="deploy 2 move over\nnew code stops writing name"];
      d3 [label="deploy 3 contract\ndrop name; nothing uses it"];
      d1 -> d2 -> d3;''', rankdir='TB')


# ------------------------------------------------------------ 096 Terraform 1

TF_PARTS = {
    'ssh key': 1,
    'network + subnet': 2,
    'firewalls': 2,
    'servers (3 nodes + 2 data)': 5,
    'load balancer (itself, network, target, 2 services)': 5,
    'DNS records (A + AAAA)': 2,
}
TF_TOTAL = sum(TF_PARTS.values())
assert TF_TOTAL == 17, TF_TOTAL
assert TF_TOTAL + 1 == 18   # a fourth node is exactly one more resource


def tf_estate():
    svg('tf-estate',
        'What the Terraform files describe: an SSH key, one private network with its subnet, two firewalls '
        'admitting SSH and the Kubernetes API from your address only, five servers (three cluster nodes and '
        'two data servers), a load balancer on the private network sending ports 80 and 443 to the nodes, '
        'and DNS A and AAAA records for api: 17 resources in all, with the state in a locked bucket',
        r'''
      k [label="ssh key x1"];
      n [label="network + subnet x2"];
      f [label="firewalls x2\n(SSH + API from your address)"];
      s [label="servers x5\n3 k3s nodes + 2 data servers"];
      lb [label="load balancer x5\nports 80 and 443 to the nodes"];
      d [label="DNS records x2\nA and AAAA for api"];
      k -> s; n -> s; n -> lb; f -> s; lb -> d;''', rankdir='TB')


# ------------------------------------------------------------ 097 Terraform 2

# Kubernetes connection budget: same pools, more replicas of the other services.
WORKER_REPLICAS_K8S = 2
NOTIF_REPLICAS_K8S = 2
OTHERS_K8S = WORKER_REPLICAS_K8S * WORKER_POOL + NOTIF_REPLICAS_K8S * NOTIF_PER_COPY
MAX_PODS_K8S = (PG_USABLE - OTHERS_K8S) // PER_COPY
assert OTHERS_K8S == 22, OTHERS_K8S
assert MAX_PODS_K8S == 6 and 6 * PER_COPY + OTHERS_K8S == 94 <= PG_USABLE
assert 7 * PER_COPY + OTHERS_K8S == 106 > PG_USABLE
TOTAL_3_K8S = 3 * PER_COPY + OTHERS_K8S
assert TOTAL_3_K8S == 58, TOTAL_3_K8S

# Threaded capacity carried into the manifests: one pod runs the image CMD
# (gunicorn -w 4 --threads 4), so replicas multiply whole worker sets.
THREADS_PER_POD = WORKERS_PER_COPY * 4
assert THREADS_PER_POD == 16
assert 3 * THREADS_PER_POD == 48 and MAX_PODS_K8S * THREADS_PER_POD == 96


def rolling_walk(replicas, surge=1, unavailable=0):
    """(old ready, new ready) states under maxSurge/maxUnavailable, adding a ready
    new pod before removing an old one while the bounds allow."""
    states = [(replicas, 0)]
    old, new = replicas, 0
    while (old, new) != (0, replicas):
        if new < replicas and old + new < replicas + surge and new + old - 0 >= 0:
            new += 1
            states.append((old, new))
            if (old, new) == (0, replicas):
                break
        if old > 0 and (old + new - 1) >= replicas - unavailable:
            old -= 1
            states.append((old, new))
    return states


WALK3 = rolling_walk(3)
assert WALK3 == [(3, 0), (3, 1), (2, 1), (2, 2), (1, 2), (1, 3), (0, 3)], WALK3
assert min(o + n for o, n in WALK3) == 3 and max(o + n for o, n in WALK3) == 4
WALK4 = rolling_walk(4)
assert min(o + n for o, n in WALK4) == 4 and max(o + n for o, n in WALK4) == 5, WALK4

# Pod-stop budget in this subject: preStop sleep, then SIGTERM; the app drain is
# gunicorn's graceful timeout from the Dockerfile (30 s), not a lifespan deadline.
PRESTOP_S = 5
GRACEFUL_S = 30
K8S_GRACE_S = 45
assert PRESTOP_S + GRACEFUL_S == 35 <= K8S_GRACE_S
assert PRESTOP_S + GRACEFUL_S > 30          # a 30-second grace copied from Compose would kill it mid-request


def k8s_rolling():
    svg('k8s-rolling',
        'A rolling update with 3 replicas, maxSurge 1 and maxUnavailable 0: the steps run '
        '(3,0) (3,1) (2,1) (2,2) (1,2) (1,3) (0,3); there are never fewer than 3 ready pods and never more '
        'than 4 pods in all; with 4 replicas the bounds are at least 4 ready and at most 5 in all. Stopping '
        'a pod: the preStop hook sleeps 5 seconds, then SIGTERM starts the graceful drain with its 30-second '
        'timeout, and 5 plus 30 is 35 seconds inside the 45-second grace period',
        r'''
      w [label="rollout states (old, new)\n(3,0) (3,1) (2,1) (2,2)\n(1,2) (1,3) (0,3)"];
      b [label="never below 3 ready\nnever above 4 pods in all"];
      stop [label="pod stop: 5 s preStop sleep\n+ 30 s graceful drain = 35 s\ninside the 45 s grace"];
      w -> b; w -> stop;''', rankdir='TB')


if __name__ == '__main__':
    copies()
    sick_copy()
    budget()
    metrics_scrape()
    replica_setup()
    replica_route()
    partition_switch()
    partition_prune()
    ci_pipeline()
    ttl_move()
    cert_renewal()
    production()
    deploy_script()
    expand_contract()
    tf_estate()
    k8s_rolling()
    print(f'fl11b: pin held at {PIN}; sick copy rr={RR_COUNTS} least={LF_COUNTS}; '
          f'compose budget {TOTAL_3}/{PG_USABLE} max {MAX_COPIES_COMPOSE} copies; '
          f'k8s budget {TOTAL_3_K8S}/{PG_USABLE} max {MAX_PODS_K8S} pods; '
          f'terraform resources {TF_TOTAL}; cert renews {RENEW} expires {EXPIRY}; '
          f'march moves {MARCH_MOVES}; walk3={WALK3}')
