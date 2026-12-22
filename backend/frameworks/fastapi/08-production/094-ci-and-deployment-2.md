---
id: afb89bb7-df34-4f27-b6ac-57ba16b10bf8
---

# CI and Deployment 2: A Server and a Deploy

**A deployment is replacing the running version with a new one in a way that keeps the service correct throughout: migrations first, then copies swapped one at a time behind readiness, then proof (smoke checks) that the new version actually serves — with the previous version one command away if it doesn't.**

## Before you start
<!-- bite: 36af8d18-c0ef-45f2-b571-12be0a236bda -->

You should have the pipeline and images from [[backend/frameworks/fastapi/08-production/092-ci-and-deployment-1|CI and Deployment 1]], the name and padlock from [[backend/frameworks/fastapi/08-production/093-dns-and-tls|DNS and TLS]], the rolling script from [[backend/frameworks/fastapi/08-production/088-scaling-out-1|Scaling Out 1]], and Caddy's config shape from the DNS lesson.

After this lesson you will be able to:

1. Run production from `compose.yaml` + `compose.prod.yaml`: pulled commit-tagged images, two gateways, nothing published but Caddy's 80/443.
2. Deploy from CI over SSH into a protected environment, one `concurrency: production` at a time.
3. Roll out with a self-checking `deploy.sh` (migrate → roll copies → smoke → rollback), and state its honest limit.

## What a deployment is
<!-- bite: d73f1653-bab8-4380-9462-dd68814eee7d -->

CI builds commit-tagged images. DNS points at a server. So how does production actually run — and how does a verified image get from the registry onto that server, rolled out one copy at a time, with a way back if it's wrong? The deploy script is the contract; CI just invokes it.

This is part 2 of 3. Here: the production server, its Compose override, Caddy, SSH deploys, and the self-checking script. Part 3 makes the changes themselves safe (expand/contract), rollbacks routine, and dependencies fresh.

## Where we stopped
<!-- bite: 535867b6-279e-4c07-b16d-4a5f509832fb -->

Images exist in a registry, tagged by commit. The DNS name resolves to a server with nothing deployed on it. Between "image exists" and "customers served by it" sits everything this lesson assembles: the production file, the front proxy, the deploy identity, and the script that swaps versions without dropping the kitchen.

## Terms used in this lesson
<!-- bite: e0eb2bdd-548e-4f01-a322-a94818150f0e -->

1. **Override file**: This is a second Compose file layered over the first (`-f compose.yaml -f compose.prod.yaml`) changing only production differences.
2. **Deploy (SSH)**: This is CI logging into the server with a scoped key and running the on-server script — the key lives in the protected production environment, nowhere else.
3. **Smoke check**: This is a small post-deploy probe (readyz on every copy, one real request per route family) run by the deploy script itself before it declares success.
4. **Rollback**: This is deploying the previous commit's tag again — same command, older argument.

## Step 1: the production Compose file
<!-- bite: 6e42cc40-3f07-4857-8dd3-50ab729dca52 -->

On the VPS, the system runs from the same `compose.yaml`, with a second file, `compose.prod.yaml`, that changes only what's different in production:

```yaml
x-api-image: &api-image
  image: ghcr.io/you/mama-put/api:${IMAGE_TAG:?}
  build: !reset null

x-behind-two-proxies: &behind-two
  TRUST_PROXY_HOPS: "2"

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
      TRUST_PROXY_HOPS: "1"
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
      TRUST_PROXY_HOPS: "1"
      OTEL_SERVICE_NAME: gateway
      OTEL_EXPORTER_OTLP_ENDPOINT: http://jaeger:4318
    healthcheck:
      test: ["CMD-SHELL", "python -c \"import urllib.request; urllib.request.urlopen('http://127.0.0.1:8080/readyz')\""]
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
2. **Two gateways, and nothing else published.** `ports: !reset []` takes the gateway's `127.0.0.1:8080` away; the only doors to the internet are Caddy's 80 and 443. The second gateway exists only here, because in development one is enough.
3. **`TRUST_PROXY_HOPS`**: the gateway has one proxy in front (Caddy), so 1; the API has two (Caddy, then a gateway), so 2. Security 2's client-IP logic then sees the real customer's address.

## Step 2: Caddy, and the server
<!-- bite: 0fddf417-ac73-4897-8a7c-9c6bd3be8df3 -->

One more container sits in front of everything, and the server needs a little setting up once.

`ops/Caddyfile` is the one from [[backend/frameworks/fastapi/08-production/093-dns-and-tls|DNS and TLS]]: Caddy answers for `api.mamaput.example`, gets and renews its certificate by itself, redirects HTTP to HTTPS, and shares requests between `gateway:8080` and `gateway-2:8080`, checking each one's `/readyz` every 2 seconds. (`encode` compresses responses; Caddy knows not to buffer the SSE stream from Real-time Updates 1.)

On the server, once:

1. Make a `deploy` user, and a folder `/srv/mama-put` with `compose.yaml`, `compose.prod.yaml`, `ops/roll.sh`, and the production `.env` (written there by hand or from your secret manager, **never** from git). The `.env` is Production Config 1's settings file — including `IMAGE_TAG` management below and hop counts.
2. Log Docker in to `ghcr.io` with a token that can only *read* packages.
3. Open only ports 22 (SSH), 80 and 443 in the firewall.

Paystack's webhook URL becomes `https://api.mamaput.example/webhooks/paystack`, with the **live** key in production's `.env` (Production Config 1's config check makes sure it's not the test one).

## Seeing the server
<!-- bite: 6647626a-f23b-44a6-84bc-d6ae8e68a78c -->

What the internet can reach on the server, and what it can't.

![On the server: the firewall lets in 22, 80 and 443; Caddy takes 80 and 443, gets the certificate, and shares requests between two gateway copies, checking /readyz every 2 s; the gateways send API requests to three API copies and the rest to notifications; nothing else has a published port](../../../images/fa-production.svg)

## Step 3: deploying from CI
<!-- bite: ec6259e5-e8bc-4930-82c3-d356004c4d2c -->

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
<!-- bite: c4b84dc5-672f-4ee3-a9be-7639e9344a39 -->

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
  $COMPOSE up -d --no-deps migrate || true
  ./ops/roll.sh api-1 api-2 api-3 || true
  $COMPOSE up -d --no-deps gateway gateway-2 notifications worker || true
  exit 1
}
trap rollback ERR

$COMPOSE pull migrate api-1 api-2 api-3 worker notifications gateway gateway-2
$COMPOSE up -d --no-deps migrate
$COMPOSE exec -T migrate python -m app.db.migrate --check     # ensure migrations completed (one-shot already ran set -e via up? force run:)
$COMPOSE run --rm migrate
./ops/roll.sh api-1 api-2 api-3
$COMPOSE up -d --no-deps gateway gateway-2 notifications worker

# Smoke: every copy ready, the front door serves, the schema matches the pin.
for svc in api-1 api-2 api-3; do
  cid="$($COMPOSE ps -q "$svc")"
  curl -fsS "http://$(docker inspect -f '{{range .NetworkSettings.Networks}}{{.IPAddress}}{{end}}' "$cid"):8000/readyz" >/dev/null
done
curl -fsS http://127.0.0.1:8080/readyz >/dev/null
curl -fsS http://127.0.0.1:8080/v2/menu >/dev/null

echo "$TAG" > .current-tag
trap - ERR
echo "deployed $TAG"
```

In words: pull the exact images, run migrations **first and to completion** (as migrator, via the one-shot service — `up -d` then an explicit `run --rm` so a failed migration stops everything here), roll the API copies **one at a time** via Scaling Out 1's `roll.sh`, bring gateways/notifications/worker over, then smoke-check: every copy's `/readyz` straight off its container IP, the gateway's own readiness, and one real `GET /v2/menu` through the front door. Any step failing trips the `trap`: redeploy the previous tag (`$prev` from `.current-tag`) and exit non-zero so CI shows red. Record the new tag only after the smoke passes.

## Step 4 (continued): an honest limit
<!-- bite: 7e82f82c-7160-47b7-a9a9-4d0d509dc4e9 -->

The rollback redeploys the previous **code** against the **new** schema. That is safe exactly when the migration was expand-only (next lesson's discipline). If a migration contracted something the old code needs, rollback-by-image cannot save you — which is why CI and Deployment 3 exists: migrations are written so old and new code both work, always, and rollbacks stay boring.

Also honest: `curl` from inside the deploy host to container IPs assumes the Compose network addressing of the day; the smoke checks' job is to fail loudly, and a brittle check that false-alarms trains people to ignore it. Keep the smoke set tiny and stable (readyz per copy + one menu GET), and let CI's full suite own depth.

## The Python in this lesson
<!-- bite: c2781712-2789-4ff4-9418-fc3989d236b1 -->

No new Python this lesson — the deploy is shell and YAML — and two existing Python touchpoints carry it:

1. **The one-shot migrate service runs the subject's runner**: `python -m app.db.migrate` as `migrator`, including the batch-4 `-- migrate: no-transaction` handling for concurrent indexes. A failed migration exits non-zero and the `ERR` trap fires before any copy rolls.
2. **Smoke checks hit `/readyz` (Production Config 1)**: the same readiness route Compose healthchecks and Caddy's probes use — one definition of ready, exercised by deploy, platform and humans alike.

## Your project so far
<!-- bite: fceaf467-a997-4b14-b21b-792ad2a1aeeb -->

```text
mama-put/
├── compose.prod.yaml        ← NEW: pulled commit-tagged images, two gateways, Caddy (only 80/443 published)
├── deploy.sh                  ← NEW: pull, migrate, roll, smoke, rollback on failure; .current-tag records the live SHA
└── .github/workflows/ci.yml   ← gains the deploy job (SSH, production environment, concurrency: production)
```

Only the new and changed files are shown.

## Common mistakes
<!-- bite: 81f7bd7e-16d4-42cf-9f10-9312bdd2fbdf -->

1. **Building on the server.** Production pulls the exact images CI built and tested; a server-side build is untested code in production clothing.
2. **Publishing the gateway in prod.** `ports: !reset []` — Caddy's 80/443 are the only doors. A second published port is a second front door nobody configured.
3. **Deploys without a lock.** Two overlapping deploys interleave rolls unpredictably. `concurrency: production` in CI and one script on the box.
4. **Smoke checks that only ping.** Readiness without a real request proves the process is up, not that it serves. One cheap real GET, every time.
5. **Rollback by hope.** The script's rollback is the previous *image tag*; if migrations contracted the schema, that's not a rollback (next lesson). Expand first, always.

## Check your understanding
<!-- bite: d61e871f-e3ae-4ea6-8c51-446e911f2232 -->

Try each one before you open the answer.

1. <!-- q: exact id="94e5f8e8" answer="443" -->
   On the production server, which port is the only one besides 80 and 22 open to the internet — the one Caddy terminates TLS on?

   <details><summary>Answer</summary>

   443. The firewall admits 22 (SSH), 80 (ACME challenge + redirect) and 443 (HTTPS); everything else — API, gateways' 8080, Postgres, Redis, gRPC, metrics — stays on the internal network.

   </details>

2. <!-- q: open id="67bace5c" -->
   The deploy's smoke check fails on api-2's `/readyz` after a successful roll. Walk what `deploy.sh` does next and why the trap exists.

   <details><summary>Answer</summary>

   The `ERR` trap fires `rollback`: it redeploys `.current-tag`'s images (previous SHA) — migrate again (idempotent), roll all three copies back, gateways/notifications/worker over — and exits 1 so CI shows red. The tag file only advances after smoke passes, so "previous" is always a known-good deploy.

   </details>

3. <!-- q: mcq id="8a80bb07" -->
   Why does `compose.prod.yaml` set `build: !reset null` on every service?

   - [x] Production must run the exact images CI built and tested, pulled by tag — never a server-side build
   - [ ] Compose forbids build+image together
   - [ ] It saves disk space
   - [ ] The server has no Docker

   <details><summary>Answer</summary>

   The artefact that passed CI is the artefact that runs. Building on the server produces untested code in production's clothing, and breaks the tag=commit traceability rollback depends on.

   </details>

4. <!-- q: open id="26f93546" -->
   `TRUST_PROXY_HOPS` is 2 for the API and 1 for the gateway in production. Trace the hops.

   <details><summary>Answer</summary>

   Internet → Caddy (hop 1 for the gateway: the gateway trusts one proxy in front of it) → gateway → API (second hop: the API trusts two). Security 2's client-IP logic then walks two entries back to the real customer instead of counting Caddy as the customer.

   </details>

5. <!-- q: gap id="8bcab867" answers="migrate|migration" -->
   In `deploy.sh`, the one-shot that must succeed before any copy rolls is the ___ service.

   <details><summary>Answer</summary>

   The **`migrate`** service (as `migrator`): schema first, to completion, then copies — so new code never runs against an unmigrated database, and a failed migration stops the deploy before anything serves differently.

   </details>

## Practice
<!-- bite: c1095ac5-e0f4-44c0-b891-b6286b5dcc9d -->

1. Write `compose.prod.yaml` and `deploy.sh`; provision a staging VPS-shaped box (a second directory on your machine via a separate Compose project name works to learn the mechanics).
2. Deploy a good commit, then a deliberately broken one (readiness never passes), and watch the rollback restore the good tag with CI red.

**Done when** only 80/443/22 answer from outside; a deploy rolls copies one at a time with the front door serving throughout; the broken deploy exits non-zero with the previous tag live and `.current-tag` unchanged; and re-running the same deploy by hand matches CI's exactly.

## Before moving on
<!-- bite: 0fada433-01ec-4722-8404-ec89795081e0 -->

A commit can now travel from pull request to production front door by itself: checked, imaged, migrated, rolled, smoke-tested — and rolled back by the same script that shipped it.

Two questions remain about that journey: what if the schema change itself breaks the old code (or the rollback), and how do dozens of dependencies stay fresh without a human remembering? That's the next lesson.

**Next:** [[backend/frameworks/fastapi/08-production/095-ci-and-deployment-3|CI and Deployment 3: Safe Changes, Rollbacks and Upkeep]]. Expand and contract, rolling back by hand, Dependabot, and a safe pipeline.

## Related
<!-- bite: aa3ae567-0d6e-4148-a91c-0b793fb6296c -->

- [[backend/frameworks/fastapi/08-production/093-dns-and-tls|Previous: DNS and TLS]]
- [[backend/frameworks/fastapi/08-production/088-scaling-out-1|Scaling Out 1]] — the one-at-a-time roll `deploy.sh` rides on
- [[backend/frameworks/fastapi/08-production/092-ci-and-deployment-1|CI and Deployment 1]] — the images and tags this deploy consumes

## About this lesson
<!-- bite: f89d84f2-3000-4246-aeda-018923376a6c -->

- **Not run yet:** written from [[backend/frameworks/express/08-production/094-ci-and-deployment-2|CI and Deployment 2]] in FastAPI/Compose idiom, and not run. Adaptations pinned: production runs the same `compose.yaml` plus `compose.prod.yaml` (pulled commit-tagged images with `build: !reset null`, two gateways, Caddy as the only published surface on 80/443, `TRUST_PROXY_HOPS` 1/2 per hop) rather than the dev file's build+loopback shape; deploys run from CI over SSH in the protected `production` environment with `concurrency: production`, executing the on-server `deploy.sh` (pull → one-shot migrate **as migrator** to completion → `ops/roll.sh` one copy at a time → gateways/notifications/worker → smoke: per-copy `/readyz` + one real menu GET → record `.current-tag` only after smoke, with an `ERR` trap rolling back to the previous tag), its honest limit stated (rollback redeploys code against new schema — safe only under next lesson's expand discipline). Live-check risks: Compose override/anchor merging in the installed Compose version, `!reset` semantics, SSH known-hosts handling in CI, container-IP smoke addressing brittleness, and migration idempotence under the trap's re-run.
- **Level:** Advanced. Lesson 94, part 2 of 3 on CI and deployment, in [[backend/frameworks/fastapi/index|FastAPI]]. Covers the production Compose override (pulled commit-tagged images, two gateways, Caddy-only publishing), server hardening (deploy user, read-only registry token, firewall), SSH deploys from a protected environment, and a self-checking `deploy.sh` with migration-first ordering, per-copy rolls, smoke checks and automatic rollback.
