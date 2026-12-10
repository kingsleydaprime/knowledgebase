---
id: 852c9287-45dc-4793-be2f-99b172f89c18
---

# CI and Deployment 2: A Server and a Deploy

Part 1 left two tested images in the registry for every merge. Now they need a home: a server, HTTPS in front, migrations run in the right order, and a way back if the new version doesn't come up. So how does a merge become a live, checked deploy?

## Before you start
<!-- bite: 94bdb5a1-8937-4fde-9070-9ba8ebafeb17 -->

You should have the CI pipeline and tagged images from [[backend/frameworks/express/29-ci-and-deployment-1|CI and Deployment 1]]. You'll also need a small Linux server (a VPS) with Docker installed and a domain name pointing at it. [[devops/04-vps/vps-setup|VPS Setup]] covers getting one ready. If you don't have one yet, read this part now and come back to the practice later.

After this lesson you will be able to:

1. Run the system on a server from the exact images CI built, with Caddy giving it HTTPS.
2. Deploy from CI through a script on the server, migrations first.
3. Check the new version from outside, and roll back by itself when it isn't ready.

## What a deployment is
<!-- bite: 1e08e23d-0c34-4656-8e64-dfd2d66effee -->

**A deployment is putting a new version of the code on the real servers and switching customers over to it. A good one is the same every time, checks that the new version works, and can go back to the old one by itself.**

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
services:
  migrate:
    image: ghcr.io/you/mama-put/api:${IMAGE_TAG:?}
    build: !reset null
  api:
    image: ghcr.io/you/mama-put/api:${IMAGE_TAG:?}
    build: !reset null
    ports: !reset []
    environment:
      TRUST_PROXY_HOPS: "1"
  worker:
    image: ghcr.io/you/mama-put/api:${IMAGE_TAG:?}
    build: !reset null
  notifications:
    image: ghcr.io/you/mama-put/notifications:${IMAGE_TAG:?}
    build: !reset null

  caddy:
    image: caddy:2
    restart: unless-stopped
    ports: ["80:80", "443:443"]
    volumes:
      - ./ops/Caddyfile:/etc/caddy/Caddyfile:ro
      - caddy_data:/data
    depends_on: [api]

volumes:
  caddy_data:
```

1. **`image: ...:${IMAGE_TAG}` and `build: !reset null`**: in production, don't build; pull the exact image CI built. `IMAGE_TAG` must be set, or Compose refuses.
2. **`ports: !reset []` on the API**: port 3000 isn't published at all any more. The only doors to the internet are Caddy's 80 and 443.
3. **`TRUST_PROXY_HOPS: 1`**: there's exactly one proxy in front now, so lesson 14's `trust proxy` is 1, and rate limits see real customer addresses.

## Step 2: Caddy, and the server
<!-- bite: 13c4499a-e5a2-499f-bdc5-2aa66959b71f -->

One more container sits in front of everything, and the server needs a little setting up once.

`ops/Caddyfile`:

```text
api.mamaput.example {
	reverse_proxy api:3000 {
		health_uri /health/ready
		health_interval 5s
	}
	encode zstd gzip
}
```

That's all Caddy needs. It gets a free HTTPS certificate for `api.mamaput.example` by itself, renews it by itself, redirects HTTP to HTTPS, and sends requests to the API. It checks `/health/ready` every 5 seconds, which is the readiness check lesson 28 built, doing its job. (`encode` compresses responses; Caddy knows not to buffer the SSE stream from lesson 20.)

On the server, once:

1. Make a `deploy` user, and a folder `/srv/mama-put` with `compose.yaml`, `compose.prod.yaml`, `ops/`, and the production `.env` (written there by hand or from your secret manager, **never** from git).
2. Log Docker in to `ghcr.io` with a token that can only *read* packages.
3. Open only ports 22 (SSH), 80 and 443 in the firewall.

Paystack's webhook URL becomes `https://api.mamaput.example/webhooks/paystack`, with the **live** key in production's `.env` (lesson 28's config check makes sure it's not the test one).

## Seeing the server
<!-- bite: 689b215c-62e1-449d-b9ef-16fb246e0358 -->

What the internet can reach on the server, and what it can't.

![The firewall lets in only ports 22, 80 and 443; Caddy takes 80 and 443, gets the HTTPS certificate, and passes requests to api:3000 on the internal network, checking /health/ready every 5 seconds; the API, the worker, notifications, Postgres and both Redis servers have no published ports at all](../../images/ex-production.svg)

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
COMPOSE="docker compose -f compose.yaml -f compose.prod.yaml"
OLD_TAG="$(cat .current-tag 2>/dev/null || true)"

export IMAGE_TAG="$NEW_TAG"
$COMPOSE pull migrate api worker notifications
$COMPOSE up -d --remove-orphans     # migrate runs first; api and worker wait for it to succeed

# Is the new version really serving?
for i in $(seq 1 30); do
  if curl -fsS https://api.mamaput.example/health/ready > /dev/null; then
    echo "$NEW_TAG" > .current-tag
    echo "deployed $NEW_TAG"
    exit 0
  fi
  sleep 2
done

echo "new version not ready after 60 s, rolling back to $OLD_TAG"
if [ -n "$OLD_TAG" ]; then
  export IMAGE_TAG="$OLD_TAG"
  $COMPOSE up -d api worker notifications
fi
exit 1
```

In words: pull the new images; start them (Compose runs `migrate` first, and lesson 28's `depends_on` means a failed migration stops the new version from starting at all); check the public health URL for a minute; if it's healthy, remember this tag; if not, put the previous tag back and fail the job, so you hear about it.

## Seeing a deploy check itself
<!-- bite: 83cd68d2-d140-4f98-91d6-1efd0285cf9f -->

What `deploy.sh` does, and the two ways it ends.

![deploy.sh pulls the images for the new tag and runs up -d, so migrate runs first and a failed migration stops the new version from starting; then it checks the public /health/ready up to 30 times, 2 seconds apart; if it answers within 60 seconds, the new tag is saved in .current-tag; if not, the old tag is started again and the job fails so someone hears about it](../../images/ex-deploy-script.svg)

## Step 4: an honest limit
<!-- bite: 42e79202-1ac6-4d78-80ee-b01434e77da3 -->

The deploy works, but on one server it isn't perfect, and it's worth knowing why.

On one server, `up -d` replaces the API container, and for a few seconds while the new one starts, Caddy has nothing healthy to send requests to. Lesson 28's polite shutdown means no request is *dropped*, but some will wait or get an error in that window. For Mama Put at 3 p.m., that's acceptable. For true zero-downtime, run two copies of the API and replace them one at a time (a "rolling" deploy), which Caddy can balance between; or move to a platform that does this for you (most container platforms and Kubernetes do). The pipeline doesn't change: build, tag, migrate, roll out, check, roll back.

## Your project so far
<!-- bite: 7657dd26-fba7-4a15-9cf1-764f9b6aa9de -->

```text
mama-put/
├── .github/workflows/ci.yml             ← check → images → deploy (approval, SSH)
├── compose.prod.yaml                    ← NEW: pulls ${IMAGE_TAG} images, no published API port, Caddy on 80/443
├── deploy.sh                            ← NEW: pull, up (migrate first), health check, roll back on failure
└── ops/
    └── Caddyfile                        ← NEW: HTTPS, reverse proxy with readiness checks, compression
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
   Why is `TRUST_PROXY_HOPS` set to 1 in production?

   - [x] There is exactly one proxy (Caddy) in front, so rate limits see real customer addresses
   - [ ] To allow one retry per request
   - [ ] To let one server deploy at a time
   - [ ] To publish port 3000 once

   <details><summary>Answer</summary>

   There's exactly one proxy, Caddy, in front of the API. Trusting one hop lets the API see the customer's real address in `X-Forwarded-For`, so rate limits work per customer, not per Caddy.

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

**Next:** [[backend/frameworks/express/29-ci-and-deployment-3|CI and Deployment 3: Safe Changes, Rollbacks and Upkeep]]. Expand and contract, rolling back by hand, Dependabot, and keeping the pipeline safe.

## Related
<!-- bite: fdf9f917-7b0a-44dd-b94d-720a6ec706bd -->

- [[devops/04-vps/vps-setup|VPS Setup]]: preparing the server
- [[backend/frameworks/express/28-production-config-and-docker-1|Production Config and Docker 1]]: the readiness check Caddy and `deploy.sh` rely on
- [[backend/frameworks/express/29-ci-and-deployment-1|Previous: CI and Deployment 1]]

## About this lesson
<!-- bite: ae77a8db-6b58-431d-abf4-57907324f217 -->

**Level:** Advanced. Lesson 29, part 2 of 3 on CI and deployment, in [[backend/frameworks/express/index|Express]]. Covers a production Compose override that pulls exact images and puts Caddy in front for automatic HTTPS and readiness checks, preparing the server, deploying through a GitHub environment with approval and a script on the server, migrations first and a public health check with automatic rollback, and the limits of single-server deploys. Split from the single "CI and Deployment" lesson on 2026-12-10.
