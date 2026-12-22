---
id: 852c9287-45dc-4793-be2f-99b172f89c18
---

# CI and Deployment 2: A Server and a Deploy

**A deployment is putting a new version of the code on the real servers and switching customers over to it.**

## Before you start
<!-- bite: 94bdb5a1-8937-4fde-9070-9ba8ebafeb17 -->

You should have the CI pipeline and tagged images from [[backend/frameworks/express/08-production/092-ci-and-deployment-1|CI and Deployment 1]], the API copies and `ops/roll.sh` from [[backend/frameworks/express/08-production/088-scaling-out-1|Scaling Out 1]], and the DNS records and Caddyfile from [[backend/frameworks/express/08-production/093-dns-and-tls|DNS and TLS]]. You'll also need a small Linux server (a VPS) with Docker installed and a domain name pointing at it. [[devops/04-vps/vps-setup|VPS Setup]] covers getting one ready. If you don't have one yet, read this part now and come back to the practice later.

After this lesson you will be able to:

1. Run the system on a server from the exact images CI built, with Caddy giving it HTTPS.
2. Deploy from CI through a script on the server, migrations first.
3. Check the new version from outside, and roll back by itself when it isn't ready.

## What a deployment is
<!-- bite: 1e08e23d-0c34-4656-8e64-dfd2d66effee -->

Part 1 left two tested images in the registry for every merge. Now they need a home: a server, HTTPS in front, migrations run in the right order, and a way back if the new version doesn't come up. So how does a merge become a live, checked deploy? **A good one is the same every time, checks that the new version works, and can go back to the old one by itself.**

This is part 2 of 3. We set up the server with a production Compose file and Caddy, then deploy from CI with a script that checks itself and rolls back. Part 3 makes database changes safe and covers rolling back by hand.

## Where we stopped
<!-- bite: 1a14d752-8c90-4a79-bcce-bf55a6dac6e1 -->

Part 1 made every pull request pass type-checks and tests on real databases, and every merge to `main` build two images tagged with its commit. Nothing runs them anywhere yet.

## Terms used in this lesson
<!-- bite: 7a76f176-e7c1-479a-b003-11a8909bde50 -->

1. **Reverse proxy**: This is the server in front of the app that takes HTTPS connections from the internet and passes requests on. We'll use Caddy, which gets HTTPS certificates by itself.
2. **Rollback**: This is going back to the previous working version.

## Step 1: the production Compose file
<!-- bite: 89b9827d-8e60-438f-ba4e-0bc88570ec31 -->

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
      API_URL: http://api:3000
      NOTIFICATIONS_URL: http://notifications:3100
      QUEUE_REDIS_URL: redis://queue-redis:6379
      TRUST_PROXY_HOPS: "1"
      OTEL_SERVICE_NAME: gateway
      OTEL_EXPORTER_OTLP_ENDPOINT: http://jaeger:4318
    healthcheck:
      test: ["CMD", "node", "-e", "fetch('http://127.0.0.1:8080/health/ready').then(r => process.exit(r.ok ? 0 : 1)).catch(() => process.exit(1))"]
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
3. **`TRUST_PROXY_HOPS`**: the gateway has one proxy in front (Caddy), so 1; the API has two (Caddy, then a gateway), so 2. Security 1's rate limits then see the real customer's address.

## Step 2: Caddy, and the server
<!-- bite: 13c4499a-e5a2-499f-bdc5-2aa66959b71f -->

One more container sits in front of everything, and the server needs a little setting up once.

`ops/Caddyfile` is the one from [[backend/frameworks/express/08-production/093-dns-and-tls|DNS and TLS]]: Caddy answers for `api.mamaput.example`, gets and renews its certificate by itself, redirects HTTP to HTTPS, and shares requests between `gateway:8080` and `gateway-2:8080`, checking each one's `/health/ready` every 2 seconds. (`encode` compresses responses; Caddy knows not to buffer the SSE stream from Real-time Updates 1.)

On the server, once:

1. Make a `deploy` user, and a folder `/srv/mama-put` with `compose.yaml`, `compose.prod.yaml`, `ops/`, and the production `.env` (written there by hand or from your secret manager, **never** from git).
2. Log Docker in to `ghcr.io` with a token that can only *read* packages.
3. Open only ports 22 (SSH), 80 and 443 in the firewall.

Paystack's webhook URL becomes `https://api.mamaput.example/webhooks/paystack`, with the **live** key in production's `.env` (Production Config and Docker 1's config check makes sure it's not the test one).

## Seeing the server
<!-- bite: 689b215c-62e1-449d-b9ef-16fb246e0358 -->

What the internet can reach on the server, and what it can't.

![On the server: the firewall lets in 22, 80 and 443; Caddy takes 80 and 443, gets the certificate, and shares requests between two gateway copies, checking /health/ready every 2 s; the gateways send API requests to three API copies and the rest to notifications; nothing else has a published port](../../../images/ex-production.svg)

## Step 3: deploying from CI
<!-- bite: 3821b157-d595-4183-85b4-72696e4924c1 -->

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

## Step 4: the deploy script
<!-- bite: a51f58c4-0681-41c2-a293-93966b979694 -->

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
    curl -fsS https://api.mamaput.example/health/ready > /dev/null && return 0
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

In words: pull the new images; run the migrations and stop if they fail; replace the API copies and then the gateways **one at a time** with Scaling Out 1's `roll.sh`, each waiting for the last to be healthy; check the public health URL for up to a minute; if it's healthy, replace the worker and notifications and remember this tag; if not, roll the old tag back the same way and fail the job, so you hear about it.

## Seeing a deploy check itself
<!-- bite: 83cd68d2-d140-4f98-91d6-1efd0285cf9f -->

What `deploy.sh` does, and the two ways it ends.

![deploy.sh pulls the new tag and runs the migrations, stopping if they fail; replaces api-1, api-2, api-3, then both gateways, one at a time, each waiting to be healthy; checks the public /health/ready up to 30 times, 2 seconds apart; ready within 60 seconds replaces the worker and notifications and saves the tag; otherwise it rolls the old tag back the same way and fails the job](../../../images/ex-deploy-script.svg)

## Step 4: an honest limit
<!-- bite: 42e79202-1ac6-4d78-80ee-b01434e77da3 -->

The deploy now replaces one copy at a time, so customers don't notice it. But everything still runs on **one server**, and it's worth knowing what that means.

If the VPS itself dies (a disk, the host, the data centre's network), every copy dies with it: three API copies, both gateways, and the replica too, which sits on the same machine. Three copies protect you from one crashed process and from deploys, not from losing the machine. Fixing that needs several servers, a way to place copies across them, and a way to create the servers themselves from files. That's [[backend/frameworks/express/08-production/096-kubernetes-and-terraform-1|Kubernetes and Terraform]], after part 3. The pipeline doesn't change: build, tag, migrate, roll out, check, roll back.

## Your project so far
<!-- bite: 7657dd26-fba7-4a15-9cf1-764f9b6aa9de -->

```text
mama-put/
├── .github/workflows/ci.yml             ← check → images → deploy (approval, SSH)
├── compose.prod.yaml                    ← NEW: pulls ${IMAGE_TAG} images, two gateways, no published app ports, Caddy on 80/443
├── deploy.sh                            ← NEW: pull, migrate, roll one copy at a time, health check, roll back on failure
└── ops/
    └── Caddyfile                        ← from DNS and TLS: HTTPS, two gateways with readiness checks, compression
```

Only the new and changed files are shown.

## Common mistakes
<!-- bite: 2714db49-5d1c-4b67-b1ca-83294043c35f -->

1. **Deploys nobody can run by hand.** Put the steps in a script on the server; CI just calls it.
2. **No health check after deploying.** "It started" isn't "it works". Check readiness from outside, and roll back automatically if it fails.

## Check your understanding
<!-- bite: 052192d2-bcdc-47ae-8ba4-241d401301f7 -->

Try each one before you open the answer.

1. <!-- q: mcq id="3b7a08d8" -->
   In `compose.prod.yaml`, why does each app service get `image: ...:${IMAGE_TAG}` and `build: !reset null`?

   - [x] To pull the exact image CI built, instead of building on the server
   - [ ] To build faster on the server
   - [ ] To always run the newest image
   - [ ] To turn off health checks

   <details><summary>Answer</summary>

   So production never builds anything: it pulls the exact image CI built and tested, for that commit. And Compose refuses to start if `IMAGE_TAG` isn't set.

   </details>

2. <!-- q: mcq id="4c181a0a" -->
   Which ports does the server's firewall let in?

   - [x] 22, 80 and 443
   - [ ] 22, 80, 443 and 3000
   - [ ] 80, 443 and 5432
   - [ ] Every port Compose uses

   <details><summary>Answer</summary>

   Only 22 (SSH), 80 and 443 (Caddy). Even the API's 3000 isn't published any more; Caddy reaches it on the internal network.

   </details>

3. <!-- q: open id="fc34eca3" -->
   `deploy.sh` starts a new version whose `/health/ready` never answers. What happens?

   <details><summary>Answer</summary>

   It checks for 60 seconds, then starts the previous tag again (from `.current-tag`) and exits with 1, so the CI job fails and you hear about it. `.current-tag` still holds the old, working tag.

   </details>

4. <!-- q: gap id="46f064d6" answers="30|thirty" -->
   `deploy.sh` checks the public health URL up to ___ times, 2 seconds apart, before giving up after 60 seconds.

   <details><summary>Answer</summary>

   30 times (30 × 2 s = 60 s).

   </details>

5. <!-- q: open id="d34edae1" -->
   Why do the deploy steps live in `deploy.sh` on the server, and not written out in the workflow?

   <details><summary>Answer</summary>

   So you can run exactly the same steps by hand in an emergency, when GitHub is down or you need to roll back fast. CI only calls the script with a tag.

   </details>

6. <!-- q: mcq id="4d3c8bb2" -->
   In production, why is `TRUST_PROXY_HOPS` 1 for the gateways and 2 for the API copies?

   - [x] Each counts the proxies in front of it (Caddy; then Caddy and a gateway), so rate limits see real customer addresses
   - [ ] To allow one retry per request
   - [ ] To let one server deploy at a time
   - [ ] To publish port 3000 once

   <details><summary>Answer</summary>

   A request reaches a gateway through one proxy (Caddy) and the API through two (Caddy, then a gateway). Trusting exactly that many hops lets each one find the customer's real address in `X-Forwarded-For`, so rate limits work per customer, not per proxy. Trusting more would let a customer fake their address by sending the header themselves.

   </details>

## Practice
<!-- bite: 64e991e3-c67f-485e-a272-d6021bdc482f -->

1. If you have a server: set up the `deploy` user, the firewall, Caddy, `compose.prod.yaml` and `deploy.sh`.
2. Add the `deploy` job with an approval, and deploy.
3. Deploy a version whose `/health/ready` always fails, and watch it roll back by itself.

**Done when** a deploy runs migrations first, checks health from outside, and rolls itself back if the check fails; and `https://api.mamaput.example/v2/menu` answers over HTTPS with nothing else on the server reachable from the internet except SSH.

## Before moving on
<!-- bite: 200d453e-c217-43f7-b070-93bef9a7f040 -->

A merge to `main` now ends with the new version live behind HTTPS: migrations first, health checked from outside, and an automatic rollback if it isn't ready.

But two things can still hurt: a migration the old code can't live with, and a bug the health check can't see. And the dependencies and the pipeline itself need looking after too.

**Next:** [[backend/frameworks/express/08-production/095-ci-and-deployment-3|CI and Deployment 3: Safe Changes, Rollbacks and Upkeep]]. Expand and contract, rolling back by hand, Dependabot, and keeping the pipeline safe.

## Related
<!-- bite: fdf9f917-7b0a-44dd-b94d-720a6ec706bd -->

- [[devops/04-vps/vps-setup|VPS Setup]]: preparing the server
- [[backend/frameworks/express/08-production/085-production-config-and-docker-1|Production Config and Docker 1]]: the readiness check Caddy and `deploy.sh` rely on
- [[backend/frameworks/express/08-production/093-dns-and-tls|Previous: DNS and TLS]]

## About this lesson
<!-- bite: ae77a8db-6b58-431d-abf4-57907324f217 -->

**Level:** Advanced. Lesson 94, part 2 of 3 on CI and deployment, in [[backend/frameworks/express/index|Express]]. Covers a production Compose override that pulls exact images and puts Caddy in front for automatic HTTPS and readiness checks, preparing the server, deploying through a GitHub environment with approval and a script on the server, migrations first, API copies and gateways replaced one at a time with `roll.sh`, a public health check with automatic rollback, and the limit of one server. Updated on 2026-12-10 for the gateway, Scaling Out and DNS and TLS. Split from the single "CI and Deployment" lesson on 2026-12-10.
