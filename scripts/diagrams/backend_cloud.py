"""Draw the pictures for backend section 13, Cloud and Infrastructure, as small SVG files.

    python3 scripts/diagrams/backend_cloud.py      # run from the vault root

Labs 06, 07 and 09 were run on 2026-12-25; the container labs haven't been run yet, so the numbers here are the ones the lessons work out; each is asserted
against the lab's settings where there is one. When a lab is run, put its measured numbers here and in the lesson
together. Output: backend/images/bk-*.svg.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from svgkit import INK, PIX, FONT, TRUE as RED, ACCENT as GREEN, Svg, save_dot  # noqa: E402
from backend_networking import FILL, GREY, MUTED, ORANGE  # noqa: E402
from backend_messaging import Timeline  # noqa: E402

OUT = os.path.join('backend', 'images')


def graph(name, title, body, rankdir='LR', extra=''):
    src = (f'digraph {{ bgcolor="white"; pad=0.25; rankdir={rankdir}; nodesep=0.35; ranksep=0.5; {extra}\n'
           f'node [fontname="{FONT}", fontsize=13, shape=box, style="rounded,filled", fillcolor="{FILL["svc"]}", '
           f'color="{INK}", penwidth=1.3, margin="0.15,0.07"];\n'
           f'edge [fontname="{FONT}", fontsize=11, color="{INK}", fontcolor="#374151", arrowsize=0.8];\n'
           f'{body}\n}}')
    save_dot(src, 'bk-' + name + '.svg', title, OUT)


def bars(name, title, labels, values, unit, width=700, colors=None, fmt='{:,}', left=250):
    h = 70 + 40 * len(values)
    s = Svg(width, h, title)
    vmax = max(values)
    x0, w = left, width - left - 160
    for i, (lab, v) in enumerate(zip(labels, values)):
        y = 30 + i * 40
        s.text(x0 - 10, y + 19, lab, 13, anchor='end')
        s.rect(x0, y + 4, max(2, w * v / vmax), 22, colors[i] if colors else PIX)
        s.text(x0 + w * v / vmax + 8, y + 20, fmt.format(v) + unit, 12.5, anchor='start', color=MUTED)
    s.text(width / 2, h - 14, title, 12, color=MUTED)
    s.save(f'bk-{name}.svg', OUT)


class Line(Timeline):
    def save(self, name):
        self.s.save(f'bk-{name}.svg', OUT)


# ---------------------------------------------------------------- Containers 1 and 2 (labs 01, 02)

NAIVE_MB, SLIM_MB = 1_100, 170       # node:24 plus TypeScript; node:24-alpine plus pg: estimates until run
assert SLIM_MB * 4 < NAIVE_MB


def size():
    bars('size', 'Mama Put\'s image, built two ways', ['naive (node:24, everything)', 'multi-stage (alpine, runtime only)'],
         [NAIVE_MB, SLIM_MB], ' MB', colors=[RED, GREEN])


def cache():
    graph('cache', 'A one-line code change: which layers are rebuilt', '''
      subgraph cluster_n { label="naive"; fontname="Helvetica"; style="rounded,dashed";
        n1 [label="FROM node:24", fillcolor="#d1fae5"]; n2 [label="COPY . .\\n(changed)", fillcolor="#fee2e2"];
        n3 [label="RUN npm install\\n(rebuilt)", fillcolor="#fee2e2"]; n1 -> n2 -> n3; }
      subgraph cluster_m { label="multi-stage"; fontname="Helvetica"; style="rounded,dashed";
        m1 [label="FROM node:24-alpine", fillcolor="#d1fae5"]; m2 [label="COPY package files", fillcolor="#d1fae5"];
        m3 [label="RUN npm ci\\n(cached)", fillcolor="#d1fae5"]; m4 [label="COPY server.ts\\n(rebuilt)", fillcolor="#fef3c7"];
        m1 -> m2 -> m3 -> m4; }''', rankdir='TB')


GRACE_S = 10


def stop():
    t = Line(f'podman stop with a {GRACE_S}-second grace period', GRACE_S * 1000 + 800, 3, tick=2000)
    t.label(0, 'Node as PID 1, no handler')
    t.span(0, 0, GRACE_S * 1000, '#fecaca', 'SIGTERM ignored … SIGKILL at 10 s')
    t.label(1, '--init')
    t.span(1, 0, 300, GREEN)
    t.s.text(t.x(400), t.y(1) + 17, 'stops in well under a second', 11, anchor='start')
    t.label(2, 'SIGTERM handler')
    t.span(2, 0, 300, GREEN)
    t.s.text(t.x(400), t.y(2) + 17, 'finishes requests in flight, then exits', 11, anchor='start')
    t.save('stop')


# ---------------------------------------------------------------- Kubernetes 1 and 2 (labs 03, 04)

def k8s_objects():
    graph('k8s-objects', 'A Deployment keeps 3 pods; a Service finds them by label', '''
      d [label="Deployment mama-put\\nreplicas: 3", fillcolor="#e0e7ff"];
      p1 [label="pod\\napp: mama-put"]; p2 [label="pod\\napp: mama-put"]; p3 [label="pod\\napp: mama-put"];
      s [label="Service mama-put\\nselector app: mama-put", shape=hexagon, fillcolor="#fef3c7"];
      c [label="http://mama-put", fillcolor="#f3f4f6"];
      d -> p1; d -> p2; d -> p3; c -> s; s -> p1; s -> p2; s -> p3;''')


def rolling():
    s = Svg(720, 200, 'A rolling update under steady traffic')
    rows = [('plain Deployment', 'requests dropped as pods are swapped', RED, [0.18, 0.21, 0.45, 0.49, 0.71, 0.74]),
            ('probes + maxUnavailable 0 + drain', 'no requests dropped', GREEN, [])]
    x0, w = 280, 400
    for i, (name, note, color, fails) in enumerate(rows):
        y = 40 + i * 70
        s.text(x0 - 10, y + 17, name, 12.5, anchor='end')
        s.rect(x0, y, w, 24, '#d1fae5', INK, 0.6)
        for f in fails:
            s.rect(x0 + w * f, y, 6, 24, RED)
        s.text(x0 + w / 2, y + 42, note, 11.5, color=color)
    s.save('bk-rolling.svg', OUT)


# ---------------------------------------------------------------- Infrastructure as Code (lab 05)

RESOURCES = 3


def plan():
    graph('plan', 'terraform plan: the files, the state and reality, compared', f'''
      f [label="main.tf\\nwhat you want", fillcolor="#e0e7ff"];
      st [label="state\\nwhat Terraform made", shape=cylinder, fillcolor="#fef3c7"];
      r [label="what exists\\n(podman, AWS)", fillcolor="#d1fae5"];
      p [label="plan\\nfirst run: {RESOURCES} to add\\nsecond run: no changes", fillcolor="#f3f4f6"];
      f -> p; st -> p; r -> p;''')


def replace():
    graph('replace', 'Two kinds of change in a plan', '''
      u [label="~ update in place\\ne.g. a tag or a setting\\nthe resource stays", fillcolor="#fef3c7"];
      r [label="-/+ must be replaced\\ne.g. a new image version\\ndestroy, then create", fillcolor="#fee2e2"];''')


# ---------------------------------------------------------------- CI/CD 1 and 2 (labs 06, 07)

def pipeline():
    graph('pipeline', 'Mama Put\'s pipeline', '''
      pr [label="pull request\\nor push", fillcolor="#f3f4f6"];
      subgraph cluster_t { label="job: test (every change)"; fontname="Helvetica"; style="rounded,dashed";
        i [label="npm ci"]; l [label="lint"]; t [label="tests against\\nPostgreSQL service"]; i -> l -> t; }
      subgraph cluster_b { label="job: image (main only, after test)"; fontname="Helvetica"; style="rounded,dashed";
        b [label="docker build"]; p [label="push\\napi:<commit>", fillcolor="#d1fae5"]; b -> p; }
      pr -> i; t -> b;''')


OLD_ORDERS, EACH = 200, 50
assert EACH + (OLD_ORDERS + EACH) == 300


def rename():
    graph('rename', 'A one-step rename during a rolling deploy', f'''
      m [label="migration\\nRENAME phone TO customer_phone", fillcolor="#fef3c7"];
      old [label="old pods (v1), still running\\nINSERT … (phone): column does not exist", fillcolor="#fee2e2"];
      new [label="new pods (v4)\\nuse customer_phone: fine", fillcolor="#d1fae5"];
      r [label="until the last old pod is replaced:\\nevery v1 request fails ({EACH + OLD_ORDERS + EACH} in the lab)", fillcolor="#f3f4f6"];
      m -> old; m -> new; old -> r;''')


def expand_contract():
    stages = [('expand', 'add customer_phone'), ('v1 → v2', 'write both, read old'), ('backfill', 'copy old rows'),
              ('v2 → v3', 'write both, read new'), ('relax', 'phone may be empty'), ('v3 → v4', 'write new only'),
              ('contract', 'drop phone')]
    body = ''
    for i, (a, b) in enumerate(stages):
        fill = '#fef3c7' if '→' not in a else '#d1fae5'
        body += f's{i} [label="{a}\\n{b}", fillcolor="{fill}"];\n'
        if i:
            body += f's{i - 1} -> s{i};\n'
    graph('expand-contract', 'Expand and contract: migrations (yellow) and releases (green), each safe beside the last', body,
          extra='ranksep=0.3;')


def aws():
    graph('aws', 'Mama Put on AWS, in two availability zones', '''
      net [label="internet", fillcolor="#f3f4f6"];
      alb [label="Application Load Balancer\\n(public subnets, both zones)", fillcolor="#e0e7ff"];
      subgraph cluster_a { label="zone a, private"; fontname="Helvetica"; style="rounded,dashed";
        ea [label="ECS tasks"]; rp [label="RDS primary", shape=cylinder, fillcolor="#d1fae5"]; }
      subgraph cluster_b { label="zone b, private"; fontname="Helvetica"; style="rounded,dashed";
        eb [label="ECS tasks"]; rs [label="RDS standby", shape=cylinder, fillcolor="#d1fae5"]; }
      cache [label="ElastiCache", shape=cylinder, fillcolor="#fef3c7"];
      nat [label="NAT gateway\\n(outbound only)", fillcolor="#fee2e2"];
      net -> alb; alb -> ea; alb -> eb; ea -> rp; eb -> rp; rp -> rs [label=" copies", style=dashed];
      ea -> cache; eb -> cache; ea -> nat [style=dashed]; eb -> nat [style=dashed];''', rankdir='TB')


# ---------------------------------------------------------------- Service Mesh 1 (lab 09)

MESH_N, FAIL_EVERY = 100, 5          # 100 calls; the menu service fails every 5th request it receives
TIMEOUT_MS, SLOW_MS = 500, 3000


def mesh_run(n, retries, fail_every=FAIL_EVERY):
    """Calls the app makes, through a sidecar retrying `retries` times: (failed, tries the menu saw)."""
    seen = failed = 0
    for _ in range(n):
        for _ in range(retries + 1):
            seen += 1
            if seen % fail_every:
                break
        else:
            failed += 1
    return failed, seen


NO_SIDECAR = mesh_run(MESH_N, 0)
ONE_RETRY = mesh_run(MESH_N, 1)
assert NO_SIDECAR == (20, 100)
assert ONE_RETRY == (0, 124), ONE_RETRY      # every failure is retried once and the retry works
RETRIED = ONE_RETRY[1] - MESH_N
assert RETRIED == 24 and RETRIED / MESH_N == 0.24   # 24% more load on the menu service
POST_FAILED = mesh_run(MESH_N, 0)[0]           # a POST is never retried, so the sidecar changes nothing
assert POST_FAILED == 20
SLOW_WITH_SIDECAR = TIMEOUT_MS * 2              # 1 try + 1 retry, each cut off at 500 ms
assert SLOW_WITH_SIDECAR == 1000 < SLOW_MS


def sidecar_pic():
    graph('sidecar', 'A sidecar beside each service: the app calls localhost, the sidecar does the rest', f"""
      subgraph cluster_o {{ label="orders pod"; fontname="Helvetica"; style="rounded,dashed";
        oa [label="orders app\\nplain fetch()"]; os [label="sidecar\\nretries, timeouts,\\nrequest ids, mTLS", fillcolor="{FILL['cache']}"]; }}
      subgraph cluster_m {{ label="menu pod"; fontname="Helvetica"; style="rounded,dashed";
        ms [label="sidecar", fillcolor="{FILL['cache']}"]; ma [label="menu app"]; }}
      cp [label="control plane\\nsends every sidecar\\nits settings and certificates", fillcolor="{FILL['lb']}"];
      oa -> os [label=" localhost"]; os -> ms [label=" encrypted"]; ms -> ma [label=" localhost"];
      cp -> os [style=dashed]; cp -> ms [style=dashed];""", rankdir='LR')


def mesh_retries():
    bars('mesh-retries', f'{MESH_N} GET calls to a menu service that fails every {FAIL_EVERY}th request',
         ['failed, no sidecar', 'failed, sidecar retrying once', 'requests the menu saw, retrying'],
         [NO_SIDECAR[0], max(ONE_RETRY[0], 0.001), ONE_RETRY[1]], '', colors=[RED, GREEN, ORANGE],
         fmt='{:,.0f}')


# ---------------------------------------------------------------- Service Mesh 2 (lab 10)

SPLIT_V1, SPLIT_V2 = 90, 10
LOAD_S, EVERY_S = 30, 0.05            # the load pod's run and its pause between calls
MAX_CALLS = int(LOAD_S / EVERY_S)
assert MAX_CALLS == 600               # at most; each wget adds its own time, so the test asks for > 300
assert SPLIT_V2 / (SPLIT_V1 + SPLIT_V2) == 0.10
FAIL_SHARE = 1 / FAIL_EVERY
assert FAIL_SHARE == 0.20             # with no retries, every 5th answer from each pod is a 503
# with 2 retries, a call fails only if all 3 tries land on a failing turn: at most 0.2^3 if turns were random
assert FAIL_SHARE ** 3 < 0.02


def linkerd():
    graph('linkerd', 'Linkerd on the kind cluster: the control plane and a proxy in every Mama Put pod', f"""
      subgraph cluster_l {{ label="namespace linkerd (control plane)"; fontname="Helvetica"; style="rounded,dashed";
        id [label="identity\\nissues certificates", fillcolor="{FILL['lb']}"];
        dst [label="destination\\nendpoints, retries, routes", fillcolor="{FILL['lb']}"]; }}
      subgraph cluster_a {{ label="load pod"; fontname="Helvetica"; style="rounded,dashed";
        la [label="wget loop"]; lp [label="linkerd-proxy", fillcolor="{FILL['cache']}"]; }}
      subgraph cluster_b {{ label="mama-put-v1 pod (×2)"; fontname="Helvetica"; style="rounded,dashed";
        bp [label="linkerd-proxy", fillcolor="{FILL['cache']}"]; ba [label="api"]; }}
      la -> lp [label=" http://mama-put"]; lp -> bp [label=" mTLS"]; bp -> ba;
      id -> lp [style=dashed]; id -> bp [style=dashed]; dst -> lp [style=dashed];""", rankdir='LR')


def split():
    graph('split', f'An HTTPRoute splits calls to mama-put {SPLIT_V1}/{SPLIT_V2} between v1 and v2', f"""
      c [label="caller's sidecar", fillcolor="{FILL['cache']}"];
      r [label="HTTPRoute mama-put-split\\nparent: Service mama-put", fillcolor="{FILL['lb']}"];
      v1 [label="mama-put-v1\\n2 pods"]; v2 [label="mama-put-v2\\n1 pod", fillcolor="{FILL['ok']}"];
      c -> r; r -> v1 [label=" weight {SPLIT_V1}"]; r -> v2 [label=" weight {SPLIT_V2}"];""", rankdir='LR')


if __name__ == '__main__':
    size(); cache(); stop()
    k8s_objects(); rolling()
    plan(); replace()
    pipeline(); rename(); expand_contract(); aws()
    sidecar_pic(); mesh_retries()
    linkerd(); split()
