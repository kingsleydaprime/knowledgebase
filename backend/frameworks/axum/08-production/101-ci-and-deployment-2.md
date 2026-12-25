---
id: db6bb138-1ad2-4951-b7ce-056fe3e29183
---

# CI and Deployment 2: A Server and a Deploy

**A deployment is putting a new version of the code on the real servers and switching customers over to it.**

## Before you start
<!-- bite: 7a164a0a-e62b-46b7-8aaf-b75fddf54479 -->

You should have the CI pipeline and tagged images from [[backend/frameworks/axum/08-production/099-ci-and-deployment-1|CI and Deployment 1]], the API copies and `ops/roll.sh` from [[backend/frameworks/axum/08-production/095-scaling-out-1|Scaling Out 1]], and the DNS records and Caddyfile from [[backend/frameworks/axum/08-production/100-dns-and-tls|DNS and TLS]]. You'll also need a small Linux server (a VPS) with Docker installed and a domain name pointing at it. [[devops/04-vps/vps-setup|VPS Setup]] covers getting one ready. If you don't have one yet, read this part now and come back to the practice later.

After this lesson you will be able to:

1. Run the system on a server from the exact images CI built, with Caddy giving it HTTPS.
2. Deploy from CI through a script on the server, migrations first.
3. Check the new version from outside, and roll back by itself when it isn't ready.

## What a deployment is
<!-- bite: b2dd2933-186a-4396-925e-a345c715c2fa -->

Part 1 left tested images in the registry for every merge. Now they need a home: a server, HTTPS in front, migrations run in the right order, and a way back if the new version doesn't come up. So how does a merge become a live, checked deploy? **A good one is the same every time, checks that the new version works, and can go back to the old one by itself.**

This is part 2 of 3. We set up the server with a production Compose file and Caddy, then deploy from CI with a script that checks itself and rolls back. [[backend/frameworks/axum/08-production/102-ci-and-deployment-3|Part 3]] makes database changes safe and covers rolling back by hand.

## Where we stopped
<!-- bite: 861c939e-a288-410d-9a7a-89212623b03e -->

Part 1 made every pull request pass formatting, Clippy, the query-cache check and tests on real Postgres and NATS, and every merge to `main` build images tagged with its commit. Nothing runs them anywhere yet.

## Terms used in this lesson
<!-- bite: f83032e2-982c-4e06-868a-a0d7469bdf20 -->

1. **Reverse proxy**: This is the server in front of the app that takes HTTPS connections from the internet and passes requests on. We'll use Caddy, which gets HTTPS certificates by itself.
2. **Rollback**: This is going back to the previous working version.

## Step 1: the production Compose file
<!-- bite: 5fc46e16-887a-4919-9613-acb9605fa1f8 -->

On the VPS, the system runs from the same `compose.yaml` ([[backend/frameworks/axum/08-production/094-production-config-and-docker-3|Production Config and Docker 3]]'s, with [[backend/frameworks/axum/08-production/095-scaling-out-1|Scaling Out 1]]' three named copies), with a second file, `compose.prod.yaml`, that changes only what's different in production:

```yaml
x-api-image: &api-image
  image: ghcr.io/you/mama-put/api:${IMAGE_TAG:?}
  build: !reset null

services:
  migrate: { <<: *api-image }          # command added below: runs the migrations once and exits
  api-1: { <<: *api-image }
  api-2: { <<: *api-image }
  api-3: { <<: *api-image }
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
      API_URL: http://api:8080
      NOTIFICATIONS_URL: http://notifications:3100
      GENERAL_RATE_LIMIT: "600"
      BEHIND_PROXY_HOPS: "1"
      LISTEN_ADDR: 0.0.0.0:8080
    healthcheck:
      test: ["CMD", "/usr/local/bin/gateway", "healthcheck"]
      interval: 10s

  caddy:
    image: caddy:2
    restart: unless-stopped
    ports: ["80:80", "443:443"]
    volumes:
      - ./deploy/Caddyfile:/etc/caddy/Caddyfile:ro
      - caddy_data:/data
    depends_on: [gateway, gateway-2]

volumes:
  caddy_data:
```

Three things to notice in that file, plus the migrations:

1. **`image: ...:${IMAGE_TAG}` and `build: !reset null`**: in production, don't build; pull the exact image CI built, for every API copy, the worker, notifications and both gateways. `IMAGE_TAG` must be set, or Compose refuses.
2. **Two gateways, and nothing else published.** `ports: !reset []` takes the gateway's loopback publication away; the only doors to the internet are Caddy's 80 and 443. The second gateway exists only here, because in development one is enough. (Its `healthcheck` reuses the gateway binary's own `healthcheck` argument, the same trick as the API's in Production Config and Docker 1 — one subcommand beside `main`'s usual work.)
3. **Proxy hops become a count.** Security 1's `ClientIp` trusted the last `X-Forwarded-For` entry behind a boolean `BEHIND_PROXY`. With Caddy in front of the gateway in front of the API, each service must count from the right: the gateway trusts 1 proxy (Caddy appended the customer), the API trusts 2 (Caddy, then the gateway appended Caddy's address). `HttpConfig` gains the count (`BEHIND_PROXY_HOPS`, default 0 = trust nobody, read the peer), and the gateway's edge middleware **appends** its peer instead of replacing the header once Caddy is in front. Security 1's rate limits then see real customer addresses.
4. **Migrations run once, first.** The `migrate` service uses the API image with a `migrate` subcommand (beside `healthcheck` in `main`: build the pool, run `sqlx::migrate!()`, exit). It is not a long-running service; `deploy.sh` runs it with `docker compose run --rm migrate` before anything rolls, so three copies starting together never race the migrator.

## Step 2: Caddy, and the server
<!-- bite: 05b55bf2-18f7-4244-954d-3e37ea297adc -->

One more container sits in front of everything, and the server needs a little setting up once.

`deploy/Caddyfile` is the one from [[backend/frameworks/axum/08-production/100-dns-and-tls|DNS and TLS]]: Caddy answers for `api.mamaput.example`, gets and renews its certificate by itself, redirects HTTP to HTTPS, and shares requests between `gateway:8080` and `gateway-2:8080`, checking each one's `/readyz` every 2 seconds. (`encode` compresses responses; `flush_interval -1` keeps the kitchen stream flowing at once.)

On the server, once:

1. Make a `deploy` user, and a folder `/srv/mama-put` with `compose.yaml`, `compose.prod.yaml`, `deploy/`, `ops/`, and the production `.env` (written there by hand or from your secret manager, **never** from git).
2. Log Docker in to `ghcr.io` with a token that can only *read* packages.
3. Open only ports 22 (SSH), 80 and 443 in the firewall.

Paystack's webhook URL becomes `https://api.mamaput.example/webhooks/paystack`, with the **live** key in production's `.env` ([[backend/frameworks/axum/08-production/092-production-config-and-docker-1|Production Config and Docker 1]]' config check makes sure it's not the test one).

## Seeing the server
<!-- bite: e256e544-c16c-4ed8-adf6-27219cc5a80f -->

What the internet can reach on the server, and what it can't.

![On the server: the firewall lets in 22, 80 and 443; Caddy takes 80 and 443, gets the certificate, and shares requests between two gateway copies, checking /readyz every 2 s; the gateways send API requests to three API copies and the rest to notifications; nothing else has a published port](../../../images/ax-production.svg)

## Step 3: deploying from CI
<!-- bite: 9e816b30-286a-42b9-8740-f6914603097c -->

A third job deploys what the second built. It reuses part 1's SSH key and its one-command rule, unchanged — only the command it sends is now `deploy.sh <sha>` in the server folder, because the script lives there and knows the Compose files:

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

## Step 4: the deploy script
<!-- bite: 51388166-3103-4dd8-9690-489369ed31a4 -->

The steps themselves live in a script on the server, `deploy.sh`, so you can run exactly the same thing by hand in an emergency:

```bash
#!/bin/bash
set -euo pipefail
NEW_TAG="$1"
export COMPOSE_PROD=1
COMPOSE="docker compose -f compose.yaml -f compose.prod.yaml"
OLD_TAG="$(cat .current-tag 2>/dev/null || true)"
ROLL="api-1 api-2 api-3 gateway gateway-2"

ready() {                                  # is the public URL answering?
  for i in $(seq 1 30); do
    curl -fsS https://api.mamaput.example/readyz > /dev/null && return 0
    sleep 2
  done
  return 1
}

export IMAGE_TAG="$NEW_TAG"
$COMPOSE pull
$COMPOSE run --rm migrate                  # migrations first; a failure stops everything here
if ./ops/roll.sh $ROLL && ready; then
  $COMPOSE up -d --no-deps worker notifications
  echo "$NEW_TAG" > .current-tag
  echo "deployed $NEW_TAG"
  exit 0
fi

echo "new version not ready, rolling back to $OLD_TAG"
if [ -n "$OLD_TAG" ]; then
  export IMAGE_TAG="$OLD_TAG"
  ./ops/roll.sh $ROLL
fi
exit 1
```

In words: pull the new images; run the migrations and stop if they fail; replace the API copies and then the gateways **one at a time** with [[backend/frameworks/axum/08-production/095-scaling-out-1|Scaling Out 1]]' `roll.sh`, each waiting for the last to be healthy; check the public health URL for up to a minute; if it's healthy, replace the worker and notifications and remember this tag; if not, roll the old tag back the same way and fail the job, so you hear about it.

## Seeing a deploy check itself
<!-- bite: e12a2a9b-34e5-4a15-a60c-db8bf85c0ddf -->

What `deploy.sh` does, and the two ways it ends.

![deploy.sh pulls the new tag and runs the migrations, stopping if they fail; replaces api-1, api-2, api-3, then both gateways, one at a time, each waiting to be healthy; checks the public /readyz up to 30 times, 2 seconds apart; ready within 60 seconds replaces the worker and notifications and saves the tag; otherwise it rolls the old tag back the same way and fails the job](../../../images/ax-deploy-script.svg)

## Step 4: an honest limit
<!-- bite: ac29ea60-de57-4746-9f6f-88d1ad57cc2f -->

The deploy now replaces one copy at a time, so customers don't notice it. But everything still runs on **one server**, and it's worth knowing what that means.

If the VPS itself dies (a disk, the host, the data centre's network), every copy dies with it: three API copies, both gateways, and the replica too, which sits on the same machine. Three copies protect you from one crashed process and from deploys, not from losing the machine. Fixing that needs several servers, a way to place copies across them, and a way to create the servers themselves from files. That's [[backend/frameworks/axum/08-production/103-kubernetes-and-terraform-1|Kubernetes and Terraform]], after part 3. The pipeline doesn't change: build, tag, migrate, roll out, check, roll back.

## The Rust in this lesson
<!-- bite: 6bf0f012-fea5-4193-9f21-6fdae973907e -->

1. **A `migrate` subcommand beside `healthcheck`**: `std::env::args().nth(1)` matching `"migrate"` runs the migrations and exits 0/1 — the same shape part 1 used for `healthcheck`, so the distroless image needs no shell tools to be operated.
2. **`BEHIND_PROXY_HOPS` as a counted setting**: `HttpConfig` reads a `usize` where `behind_proxy: bool` stood, and `ClientIp::of` takes the entry that many places from the right end of `X-Forwarded-For` (0 = the peer, as before). One integer replaces a boolean, and two deployments behind different numbers of proxies set it differently.
3. **Appending to a header value**: the gateway edge middleware pushes `", {peer}"` (or sets the header when absent) instead of replacing it — `HeaderValue` appends via `headers.append`, which keeps both entries in order for the next hop to count.

## Your project so far
<!-- bite: f102fb0e-8172-45db-8ad1-51e14ef8672e -->

```text
mama-put/
├── .github/workflows/ci.yml             ← check → images → deploy (approval, SSH)
├── compose.prod.yaml                    ← NEW: pulls ${IMAGE_TAG} images, two gateways, no published app ports, Caddy on 80/443
├── deploy.sh                            ← NEW: pull, migrate, roll one copy at a time, health check, roll back on failure
├── src/
│   ├── main.rs                          ← `migrate` subcommand beside `healthcheck`
│   └── http/http.rs                     ← BEHIND_PROXY_HOPS counted from the right in ClientIp
└── deploy/
    └── Caddyfile                        ← from DNS and TLS: HTTPS, two gateways with readiness checks, compression
```

Only the new and changed files are shown.

## Common mistakes
<!-- bite: 86cb7f11-e012-4032-af00-7cb6cb52d3fa -->

1. **Deploys nobody can run by hand.** Put the steps in a script on the server; CI just calls it.
2. **No health check after deploying.** "It started" isn't "it works". Check readiness from outside, and roll back automatically if it fails.
3. **Building on the server.** Slow, and not what CI tested. Pull the exact images by commit.

## Check your understanding
<!-- bite: 422192b4-e2e5-4019-bb10-7d32a16b90c8 -->

Try each one before you open the answer.

1. <!-- q: mcq id="5ddf02f1" -->
   In `compose.prod.yaml`, why does each app service get `image: ...:${IMAGE_TAG}` and `build: !reset null`?

   - [x] To pull the exact image CI built, instead of building on the server
   - [ ] To build faster on the server
   - [ ] To always run the newest image
   - [ ] To turn off health checks

   <details><summary>Answer</summary>

   So production never builds anything: it pulls the exact image CI built and tested, for that commit. And Compose refuses to start if `IMAGE_TAG` isn't set.

   </details>

2. <!-- q: mcq id="0c1a64a6" -->
   Which ports does the server's firewall let in?

   - [x] 22, 80 and 443
   - [ ] 22, 80, 443 and 8080
   - [ ] 80, 443 and 5432
   - [ ] Every port Compose uses

   <details><summary>Answer</summary>

   Only 22 (SSH), 80 and 443 (Caddy). Even the gateway's 8080 isn't published any more; Caddy reaches it on the internal network.

   </details>

3. <!-- q: open id="48eb9e82" -->
   `deploy.sh` starts a new version whose `/readyz` never answers. What happens?

   <details><summary>Answer</summary>

   It checks for 60 seconds, then starts the previous tag again (from `.current-tag`) and exits with 1, so the CI job fails and you hear about it. `.current-tag` still holds the old, working tag.

   </details>

4. <!-- q: gap id="7b0df7d4" answers="30|thirty" -->
   `deploy.sh` checks the public health URL up to ___ times, 2 seconds apart, before giving up after 60 seconds.

   <details><summary>Answer</summary>

   30 times (30 × 2 s = 60 s).

   </details>

5. <!-- q: open id="309f783d" -->
   Why do the deploy steps live in `deploy.sh` on the server, and not written out in the workflow?

   <details><summary>Answer</summary>

   So you can run exactly the same steps by hand in an emergency, when GitHub is down or you need to roll back fast. CI only calls the script with a tag.

   </details>

6. <!-- q: mcq id="369a9166" -->
   In production, why is the behind-proxy count 1 for the gateways and 2 for the API copies?

   - [x] Each counts the proxies in front of it (Caddy; then Caddy and a gateway), so rate limits see real customer addresses
   - [ ] To allow one retry per request
   - [ ] To let one server deploy at a time
   - [ ] To publish port 8080 once

   <details><summary>Answer</summary>

   A request reaches a gateway through one proxy (Caddy) and the API through two (Caddy, then a gateway). Trusting exactly that many hops lets each one find the customer's real address in `X-Forwarded-For`, so rate limits work per customer, not per proxy. Trusting more would let a customer fake their address by sending the header themselves.

   </details>

## Practice
<!-- bite: f75c9bc0-02aa-4a5d-b81e-3dc8fcdff2ea -->

1. If you have a server: set up the `deploy` user, the firewall, Caddy, `compose.prod.yaml` and `deploy.sh`.
2. Add the `deploy` job with an approval, and deploy.
3. Deploy a version whose `/readyz` always fails, and watch it roll back by itself.

**Done when** a deploy runs migrations first, checks health from outside, and rolls itself back if the check fails; and `https://api.mamaput.example/v2/menu` answers over HTTPS with nothing else on the server reachable from the internet except SSH.

## Before moving on
<!-- bite: 93689c48-fbb6-41e1-8e6f-9e01e40a2dd7 -->

A merge to `main` now ends with the new version live behind HTTPS: migrations first, health checked from outside, and an automatic rollback if it isn't ready.

But two things can still hurt: a migration the old code can't live with, and a bug the health check can't see. And the dependencies and the pipeline itself need looking after too.

**Next:** [[backend/frameworks/axum/08-production/102-ci-and-deployment-3|CI and Deployment 3: Safe Changes, Rollbacks and Upkeep]]. Expand and contract, rolling back by hand, Dependabot, and keeping the pipeline safe.

## Related
<!-- bite: 742870c6-9b44-4daa-afdf-890d95265c3d -->

- [[devops/04-vps/vps-setup|VPS Setup]]: preparing the server
- [[backend/frameworks/axum/08-production/092-production-config-and-docker-1|Production Config and Docker 1]]: the readiness check Caddy and `deploy.sh` rely on
- [[backend/frameworks/axum/08-production/100-dns-and-tls|Previous: DNS and TLS]]

## About this lesson
<!-- bite: c254e12e-6826-4b8f-8388-b5b1c912a920 -->

- **Not run yet:** written from the [[backend/frameworks/express/08-production/094-ci-and-deployment-2|Express version]] in Rust on 2026-12-13, adapted to Axum's real state after [[backend/frameworks/axum/08-production/100-dns-and-tls|DNS and TLS]] (the production file overrides Production Config and Docker 3's fixed Compose — two gateway copies with `ports: !reset []`, Caddy on 80/443 only — and `deploy.sh` rolls `api-1 api-2 api-3 gateway gateway-2` through Scaling Out 1's `roll.sh`; migrations run as a one-off `migrate` service using a new `migrate` subcommand beside `healthcheck`, since sqlx runs them in the API's `main` today and three copies must not race it; Security 1's boolean `BEHIND_PROXY` becomes a counted `BEHIND_PROXY_HOPS` so the gateway trusts 1 hop and the API 2), without running the code. Listed in the live-runs checks for this batch.
- **Level:** Advanced. Lesson 101, part 2 of 3 on CI and deployment, in [[backend/frameworks/axum/index|Axum]]. Covers a production Compose override that pulls exact images and puts Caddy in front for automatic HTTPS and readiness checks, preparing the server, deploying through a GitHub environment with approval and a script on the server, migrations first, API copies and gateways replaced one at a time with `roll.sh`, a public health check with automatic rollback, counted proxy hops, and the limit of one server. Written against Docker Compose v2 and GitHub Actions; not run yet.
