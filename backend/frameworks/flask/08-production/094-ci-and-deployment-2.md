---
id: c636dcd1-5ab9-4aac-8834-2009a1a1e5b9
---

# CI and Deployment 2: A Server and a Deploy

**A deployment is replacing the running version with a new one in a way that keeps the service correct throughout: migrations first, then copies swapped one at a time behind readiness, then proof (smoke checks) that the new version actually serves — with the previous version one command away if it doesn't.**

## Before you start
<!-- bite: 4d35ab1f-d430-403f-a96e-7e7afbc6dd63 -->

You should have the pipeline and images from [[backend/frameworks/flask/08-production/092-ci-and-deployment-1|CI and Deployment 1]], the name and padlock from [[backend/frameworks/flask/08-production/093-dns-and-tls|DNS and TLS]], the rolling script from [[backend/frameworks/flask/08-production/088-scaling-out-1|Scaling Out 1]], and Caddy's config shape from the DNS lesson.

After this lesson you will be able to:

1. Run production from `compose.yaml` + `compose.prod.yaml`: pulled commit-tagged images, two gateways, nothing published but Caddy's 80/443.
2. Deploy from CI over SSH into a protected environment, one `concurrency: production` at a time.
3. Roll out with a self-checking `deploy.sh` (migrate → roll copies → smoke → rollback), and state its honest limit.

## What a deployment is
<!-- bite: 0783a7d9-c01b-4064-9f2a-120c8eca0c5d -->

CI builds commit-tagged images. DNS points at a server. So how does production actually run — and how does a verified image get from the registry onto that server, rolled out one copy at a time, with a way back if it's wrong? The deploy script is the contract; CI just invokes it.

This is part 2 of 3. Here: the production server, its Compose override, Caddy, SSH deploys, and the self-checking script. Part 3 makes the changes themselves safe (expand/contract), rollbacks routine, and dependencies fresh.

## Where we stopped
<!-- bite: c9d9ca20-c4c8-40e0-af04-ceb46e83f946 -->

Images exist in a registry, tagged by commit. The DNS name resolves to a server with nothing deployed on it. Between "image exists" and "customers served by it" sits everything this lesson assembles: the production file, the front proxy, the deploy identity, and the script that swaps versions without dropping the kitchen.

## Terms used in this lesson
<!-- bite: 5f12b852-cf9e-4630-908a-f568fad62457 -->

1. **Override file**: This is a second Compose file layered over the first (`-f compose.yaml -f compose.prod.yaml`) changing only production differences.
2. **Deploy (SSH)**: This is CI logging into the server with a scoped key and running the on-server script — the key lives in the protected production environment, nowhere else.
3. **Smoke check**: This is a small post-deploy probe (readiness on every copy, one real request) run by the deploy script itself before it declares success.
4. **Rollback**: This is deploying the previous commit's tag again — same command, older argument.

## Step 1: the production Compose file
<!-- bite: 6e1f518d-52bc-46cb-80f7-b3bfa8cae622 -->

On the VPS, the system runs from the same `compose.yaml`, with a second file, `compose.prod.yaml`, that changes only what's different in production:

```yaml
x-api-image: &api-image
  image: ghcr.io/you/mama-put/api:${IMAGE_TAG:?}
  build: !reset null

x-behind-two-proxies: &behind-two
  BEHIND_PROXY_HOPS: "2"

services:
  migrate: { <<: *api-image }
  api-1: { <<: *api-image, environment: *behind-two }
  api-2: { <<: *api-image, environment: *behind-two }
  api-3: { <<: *api-image, environment: *behind-two }
  worker: { <<: *api-image }
  notifications:
    image: ghcr.io/you/mama-put/notifications:${IMAGE_TAG:?}
    build: !reset null

  gateway:
    image: ghcr.io/you/mama-put/gateway:${IMAGE_TAG:?}
    build: !reset null
    ports: !reset []
    environment:
      BEHIND_PROXY_HOPS: "1"
  gateway-2:                             # a whole service: YAML anchors can't reach into compose.yaml
    image: ghcr.io/you/mama-put/gateway:${IMAGE_TAG:?}
    init: true
    restart: unless-stopped
    stop_grace_period: 30s
    env_file: [.env]
    environment:
      API_URL: http://api:8000
      NOTIFICATIONS_URL: http://notifications:8100
      QUEUE_REDIS_URL: redis://queue-redis:6379
      BEHIND_PROXY_HOPS: "1"
    healthcheck:
      test: ["CMD-SHELL", "python -c \"import urllib.request; urllib.request.urlopen('http://127.0.0.1:8080/health')\""]
      interval: 10s

  caddy:
    image: caddy:2
    restart: unless-stopped
    ports: ["80:80", "443:443"]
    volumes:
      - ./ops/Caddyfile:/etc/caddy/Caddyfile:ro
      - caddy_data:/data
    depends_on: [gateway, gateway-2]

volumes:
  caddy_data:
```

1. **`image: ...:${IMAGE_TAG}` and `build: !reset null`**: in production, don't build; pull the exact image CI built, for every API copy, the worker, notifications and both gateways. `IMAGE_TAG` must be set, or Compose refuses.
2. **Two gateways, and nothing else published.** `ports: !reset []` takes the gateway's `127.0.0.1:8080` from Production Config and Docker 3 away; the only doors to the internet are Caddy's 80 and 443. The second gateway exists only here, because in development one is enough.
3. **`BEHIND_PROXY_HOPS`**: the gateway has one proxy in front (Caddy), so 1; the API has two (Caddy, then a gateway), so 2. Security 1's client-IP logic then sees the real customer's address. (This is [[backend/frameworks/flask/08-production/085-production-config-and-docker-1|lesson 085]]'s setting name and per-environment progression, now with its production values.)

## Step 2: Caddy, and the server
<!-- bite: 72254a7f-f202-4b58-8c7f-c7b47b3610f5 -->

One more container sits in front of everything, and the server needs a little setting up once.

`ops/Caddyfile` is the one from [[backend/frameworks/flask/08-production/093-dns-and-tls|DNS and TLS]]: Caddy answers for `api.mamaput.example`, gets and renews its certificate by itself, redirects HTTP to HTTPS, and shares requests between `gateway:8080` and `gateway-2:8080`, checking each one's `/health` every 2 seconds. (`encode` compresses responses; Caddy knows not to buffer the kitchen SSE stream from Real-time Updates 1.)

On the server, once:

1. Make a `deploy` user, and a folder `/srv/mama-put` with `compose.yaml`, `compose.prod.yaml`, `ops/roll.sh`, `deploy.sh`, and the production `.env` (written there by hand or from your secret manager, **never** from git). The `.env` is Production Config and Docker 1's settings file — including `IMAGE_TAG` management below and hop counts.
2. Log Docker in to `ghcr.io` with a token that can only *read* packages.
3. Open only ports 22 (SSH), 80 and 443 in the firewall.

Paystack's webhook URL becomes `https://api.mamaput.example/webhooks/paystack`, with the **live** key in production's `.env` (Production Config and Docker 1's config check makes sure it's not the test one — the settings model refuses to start otherwise, on every copy).

## Seeing the server
<!-- bite: 71059090-f03b-4583-9f9b-4c74b3661106 -->

What the internet can reach on the server, and what it can't.

![On the server the firewall lets in ports 22, 80 and 443; Caddy takes 80 and 443, gets the certificate, and shares requests between two gateway copies checking each gateway health route every 2 seconds; the gateways send API requests to the three API copies and the rest to notifications; nothing else has a published port.](../../../images/fl11b-production.svg)

## Step 3: deploying from CI
<!-- bite: 34cbfb04-d123-4c9a-aeb7-1aef26e944c2 -->

A third job deploys what the second built:

```yaml
  deploy:
    needs: images
    runs-on: ubuntu-latest
    environment: production
    concurrency: production
    steps:
      - name: Set up SSH
        run: |
          mkdir -p ~/.ssh
          echo "${{ secrets.DEPLOY_SSH_KEY }}" > ~/.ssh/id_ed25519
          chmod 600 ~/.ssh/id_ed25519
          echo "${{ secrets.DEPLOY_KNOWN_HOSTS }}" > ~/.ssh/known_hosts

      - name: Deploy
        run: ssh deploy@${{ vars.DEPLOY_HOST }} "cd /srv/mama-put && ./deploy.sh ${{ github.sha }}"
```

1. **`environment: production`**: GitHub environments can require a person's approval before the job runs, and hold their own secrets. The SSH key lives there, available only to this job, only after approval if you want it.
2. **`concurrency: production`**: two deploys never run at once.
3. **`known_hosts`**: the server's identity is checked, so the key is only ever sent to the real server.

## Step 4: the deploy script — it checks itself
<!-- bite: 27949a75-5bac-446f-b59a-ae072bcacc5a -->

The steps themselves live in a script on the server, `deploy.sh`, so you can run exactly the same thing by hand in an emergency:

```bash
#!/bin/bash
set -euo pipefail

TAG="${1:?usage: deploy.sh <commit-sha>}"
export COMPOSE_PROD=1 IMAGE_TAG="$TAG"
COMPOSE="docker compose -f compose.yaml -f compose.prod.yaml"

prev="$(cat .current-tag 2>/dev/null || true)"

rollback() {
  echo "deploy of $TAG failed; rolling back to ${prev:-<none>}"
  [ -n "$prev" ] || exit 1
  export IMAGE_TAG="$prev"
  $COMPOSE run --rm migrate || true
  ./ops/roll.sh api-1 api-2 api-3 || true
  $COMPOSE up -d --no-deps gateway gateway-2 notifications worker || true
  exit 1
}
trap rollback ERR

$COMPOSE pull migrate api-1 api-2 api-3 worker notifications gateway gateway-2
$COMPOSE run --rm migrate
./ops/roll.sh api-1 api-2 api-3
$COMPOSE up -d --no-deps gateway gateway-2 notifications worker

# Smoke: every copy ready, the gateways healthy, one real request through the front door.
for svc in api-1 api-2 api-3; do
  $COMPOSE exec -T "$svc" python -c \
    "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8000/readyz')"
done
$COMPOSE exec -T gateway python -c \
  "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8080/health')"
curl -fsS https://api.mamaput.example/v2/menu >/dev/null

echo "$TAG" > .current-tag
trap - ERR
echo "deployed $TAG"
```

In words: pull the exact images, run migrations **first and to completion** (the one-shot `migrate` service from Production Config and Docker 3, as migrator, running this subject's `scripts/migrate.py` — a failed migration exits non-zero and trips the trap before any copy rolls), roll the API copies **one at a time** via Scaling Out 1's `roll.sh`, bring gateways/notifications/worker over, then smoke-check from inside each container: `/readyz` on every API copy (the route [[backend/frameworks/flask/08-production/085-production-config-and-docker-1|lesson 085]] defined, probed with the stdlib `urllib` one-liner the slim image requires, no curl inside), the gateway's own `/health`, and one real `GET /v2/menu` through the public front door. Any step failing trips the `trap`: redeploy the previous tag (`$prev` from `.current-tag`) and exit non-zero so CI shows red. Record the new tag only after the smoke passes.

![The deploy script pulls the new commit-tagged images and runs the migrations as the migrator, stopping if they fail; replaces api-1, api-2 and api-3 one at a time waiting for health, then the gateways, notifications and worker; checks readiness on every copy and one real menu request through the front door; only then records the new tag, and otherwise rolls the previous tag back and fails the job.](../../../images/fl11b-deploy-script.svg)

## Step 4 (continued): an honest limit
<!-- bite: 7412faac-4c48-4f1b-b560-a1f0edd18052 -->

The rollback redeploys the previous **code** against the **new** schema. That is safe exactly when the migration was expand-only (next lesson's discipline). If a migration contracted something the old code needs, rollback-by-image cannot save you — which is why CI and Deployment 3 exists: migrations are written so old and new code both work, always, and rollbacks stay boring.

Also honest: the smoke checks reach container-localhost through `compose exec`, which assumes the Compose service layout of the day; their job is to fail loudly, and a brittle check that false-alarms trains people to ignore it. Keep the smoke set tiny and stable (readyz per copy + gateway health + one menu GET), and let CI's full suite own depth. And the whole file is written-not-run here, like the workflow before it — bash-syntax-checked, queued live, never claimed deployed.

## The Python in this lesson
<!-- bite: 78801009-c4d3-4880-9df4-ec9f5d5f9904 -->

No new Python this lesson — the deploy is shell and YAML — and two existing Python touchpoints carry it:

1. **The one-shot migrate service runs this subject's runner**: `python scripts/migrate.py` as `migrator` (Production Config and Docker 3's service, command unchanged by the prod override), including the Indexes and Query Plans 2 `-- migrate: no-transaction` handling for concurrent indexes. A failed migration exits non-zero and the `ERR` trap fires before any copy rolls.
2. **Smoke checks hit `/readyz` and `/health` ([[backend/frameworks/flask/08-production/085-production-config-and-docker-1|lesson 085]] and API Gateway)**: the same readiness routes Compose healthchecks and Caddy's probes use — one definition of ready per layer, exercised by deploy, platform and humans alike.

## Your project so far
<!-- bite: 35573735-fb1b-4686-b7c5-a075af5cae6c -->

```text
mama-put/
├── compose.prod.yaml        ← NEW: pulled commit-tagged images, two gateways, Caddy (only 80/443 published)
├── deploy.sh                  ← NEW: pull, migrate, roll, smoke, rollback on failure; .current-tag records the live SHA
└── .github/workflows/ci.yml   ← gains the deploy job (SSH, production environment, concurrency: production)
```

Only the new and changed files are shown.

## Common mistakes
<!-- bite: d7c0a7dd-4dda-44b1-98c6-9c2f95b9a67b -->

1. **Building on the server.** Production pulls the exact images CI built and tested; a server-side build is untested code in production clothing.
2. **Publishing the gateway in prod.** `ports: !reset []` — Caddy's 80/443 are the only doors. A second published port is a second front door nobody configured.
3. **Deploys without a lock.** Two overlapping deploys interleave rolls unpredictably. `concurrency: production` in CI and one script on the box.
4. **Smoke checks that only ping a process.** Readiness without a real request proves the process is up, not that it serves. One cheap real GET through the front door, every time.
5. **Rollback by hope.** The script's rollback is the previous *image tag*; if migrations contracted the schema, that's not a rollback (next lesson). Expand first, always.

## Check your understanding
<!-- bite: e333abe2-7273-4f0a-884e-bae02edf6be5 -->

Try each one before you open the answer.

1. <!-- q: exact id="552228b1" answer="443" -->
   On the production server, which port is the only one besides 80 and 22 open to the internet — the one Caddy terminates TLS on?

   <details><summary>Answer</summary>

   443. The firewall admits 22 (SSH), 80 (ACME challenge + redirect) and 443 (HTTPS); everything else — API copies, gateways' 8080, Postgres, Redis, gRPC, metrics — stays on the internal network.

   </details>

2. <!-- q: open id="0526ca6c" -->
   The deploy's smoke check fails on api-2's `/readyz` after a successful roll. Walk what `deploy.sh` does next and why the trap exists.

   <details><summary>Answer</summary>

   The `ERR` trap fires `rollback`: it redeploys `.current-tag`'s images (previous SHA) — migrate again (idempotent), roll all three copies back, gateways/notifications/worker over — and exits 1 so CI shows red. The tag file only advances after smoke passes, so "previous" is always a known-good deploy.

   </details>

3. <!-- q: mcq id="543c61af" -->
   Why does `compose.prod.yaml` set `build: !reset null` on every service?

   - [x] Production must run the exact images CI built and tested, pulled by tag — never a server-side build
   - [ ] Compose forbids build+image together
   - [ ] It saves disk space
   - [ ] The server has no Docker

   <details><summary>Answer</summary>

   The artefact that passed CI is the artefact that runs. Building on the server produces untested code in production's clothing, and breaks the tag=commit traceability rollback depends on.

   </details>

4. <!-- q: open id="0bd1defd" -->
   `BEHIND_PROXY_HOPS` is 2 for the API copies and 1 for the gateways in production. Trace the hops.

   <details><summary>Answer</summary>

   Internet → Caddy (hop 1 for the gateway: the gateway trusts one proxy in front of it) → gateway → API (second hop: the API trusts two). Security 1's client-IP logic then walks two entries back to the real customer instead of counting Caddy as the customer.

   </details>

5. <!-- q: gap id="39bdad78" answers="migrate|migration" -->
   In `deploy.sh`, the one-shot that must succeed before any copy rolls is the ___ service.

   <details><summary>Answer</summary>

   The **`migrate`** service (as `migrator`, running `scripts/migrate.py`): schema first, to completion, then copies — so new code never runs against an unmigrated database, and a failed migration stops the deploy before anything serves differently.

   </details>

## Practice
<!-- bite: 18cead83-4dfd-462e-9655-5d3a43e0c429 -->

1. Write `compose.prod.yaml` and `deploy.sh`; provision a staging VPS-shaped box (a second directory on your machine via a separate Compose project name works to learn the mechanics).
2. Deploy a good commit, then a deliberately broken one (readiness never passes), and watch the rollback restore the good tag with CI red.

**Done when** only 80/443/22 answer from outside; a deploy rolls copies one at a time with the front door serving throughout; the broken deploy exits non-zero with the previous tag live and `.current-tag` unchanged; and re-running the same deploy by hand matches CI's exactly.

## Before moving on
<!-- bite: 6c9f08eb-3cbd-4063-98ab-50ea5b8e3249 -->

A commit can now travel from pull request to production front door by itself: checked, imaged, migrated, rolled, smoke-tested — and rolled back by the same script that shipped it.

Two questions remain about that journey: what if the schema change itself breaks the old code (or the rollback), and how do dozens of dependencies stay fresh without a human remembering? That's the next lesson.

**Next:** [[backend/frameworks/flask/08-production/095-ci-and-deployment-3|CI and Deployment 3: Safe Changes, Rollbacks and Upkeep]]. Expand and contract, rolling back by hand, Dependabot, and a safe pipeline.

## Related
<!-- bite: 37fb026a-cfdb-4662-af3b-49e16c6f7265 -->

- [[backend/frameworks/flask/08-production/093-dns-and-tls|Previous: DNS and TLS]]
- [[backend/frameworks/flask/08-production/088-scaling-out-1|Scaling Out 1]] — the one-at-a-time roll `deploy.sh` rides on
- [[backend/frameworks/flask/08-production/092-ci-and-deployment-1|CI and Deployment 1]] — the images and tags this deploy consumes

## About this lesson
<!-- bite: 101de73b-a3ae-49c1-ba6a-1a1ea0931cac -->

- **Not run yet:** written from [[backend/frameworks/express/08-production/094-ci-and-deployment-2|CI and Deployment 2]] in Flask/Compose idiom, and not run. Adaptations pinned: production runs the same `compose.yaml` plus `compose.prod.yaml` (pulled commit-tagged images with `build: !reset null`, two gateways, Caddy as the only published surface on 80/443, `BEHIND_PROXY_HOPS` 1/2 per hop — this subject's setting name from [[backend/frameworks/flask/08-production/085-production-config-and-docker-1|lesson 085]]); Caddy probes the gateways' `/health` (API Gateway's route), the gateways probe the API copies' `/readyz` (Scaling Out 1); deploys run from CI over SSH in the protected `production` environment with `concurrency: production`, executing the on-server `deploy.sh` (pull → one-shot migrate **as migrator** via this subject's `scripts/migrate.py` to completion → `ops/roll.sh` one copy at a time → gateways/notifications/worker → smoke: per-copy `/readyz` and gateway `/health` via in-container stdlib urllib (slim images carry no curl, the Production Config and Docker 3 precedent) + one real menu GET through the front door → record `.current-tag` only after smoke, with an `ERR` trap rolling back to the previous tag), its honest limit stated (rollback redeploys code against new schema — safe only under next lesson's expand discipline). Live risks queued: Compose override/anchor merging in the installed Compose version, `!reset` semantics, SSH known-hosts handling in CI, container-exec smoke brittleness, and migration idempotence under the trap's re-run. No new routes: the pin stays **63**.
- **Level:** Advanced. Part 2 of 3 on CI and deployment, in [[backend/frameworks/flask/index|Flask]]. Covers the production Compose override (pulled commit-tagged images, two gateways, Caddy-only publishing), server hardening (deploy user, read-only registry token, firewall), SSH deploys from a protected environment, and a self-checking `deploy.sh` with migration-first ordering, per-copy rolls, smoke checks and automatic rollback.
