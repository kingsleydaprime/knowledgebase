"""Draw the pictures for backend section 13, Cloud and Infrastructure, as small SVG files.

    python3 scripts/diagrams/backend_cloud.py      # run from the vault root

The lessons' labs haven't been run yet, so the numbers here are the ones the lessons work out; each is asserted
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


if __name__ == '__main__':
    size(); cache(); stop()
    k8s_objects(); rolling()
    plan(); replace()
    pipeline(); rename(); expand_contract(); aws()
