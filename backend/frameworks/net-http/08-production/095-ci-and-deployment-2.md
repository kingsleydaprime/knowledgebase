---
id: 3621246b-b63f-4b0c-ad4a-469db71b58c5
---

# CI and Deployment 2: A Server and a Deploy

**A zero-downtime deploy replaces a running version with a new one without any moment where nobody is answering: pull the new images, run the migrations while the old code still serves, start each new copy beside the old ones, wait until it is healthy, and only then stop the old one — copy by copy.**

## Before you start
<!-- bite: 7e99b963-5767-437f-a8f7-4514a6aaf72a -->

You should have:

1. The pipeline and published images from [[backend/frameworks/net-http/08-production/093-ci-and-deployment-1|CI and Deployment 1]].
2. A name pointing at your server, with its certificate story understood, from [[backend/frameworks/net-http/08-production/094-dns-and-tls|DNS and TLS]] (step 6 there wrote the production Caddyfile this lesson deploys).
3. The whole system in Compose from [[backend/frameworks/net-http/08-production/088-production-config-and-docker-3|Production Config and Docker 3]], and `ops/roll.sh` from [[backend/frameworks/net-http/08-production/089-scaling-out-1|Scaling Out 1]].

After this lesson you will be able to:

1. Prepare a server safely: a deploy user, SSH keys only, a firewall, Docker, server-held secrets and tested backups.
2. Deploy from CI over SSH with a key restricted by `command=`/`restrict` to one script, behind a production approval.
3. Replace the gateway and API copies one at a time with `ops/roll.sh`, so a deploy never leaves nothing running.
4. Smoke-test from outside after every deploy, with the versions logged for a rollback.

## What a zero-downtime deploy is
<!-- bite: e39b28e8-844e-4dbd-ab67-0b9c3112d3c3 -->

The pipeline checks and publishes every change, and the images sit in a registry tagged by commit. But nothing is running them: there is no server, no name, and no safe way for CI to put a new version live. What does it take to prepare one server properly, and to let a key do exactly one thing — deploy a named commit, and nothing else? The old pots stay hot until the new stew is ready; that is the whole trick, and everything in this lesson is plumbing around it.

This is part 2 of 3. [[backend/frameworks/net-http/08-production/096-ci-and-deployment-3|CI and Deployment 3]] makes the schema changes such a deploy survives, and rolling back.

![One deploy, in order: pull the new images, run the migrations while the old version still serves, replace the two gateway copies one at a time, then the three API copies one at a time (each healthy before the next is touched), then worker and notifications, and finally a smoke request from outside](../../../images/nh-deploy-roll.svg)

## Terms used in this lesson
<!-- bite: 77143ce8-a61d-4b33-92b5-2e628d6d724e -->

1. **Deploy user**: This is the unprivileged `deploy` account that owns the checkout and may run Docker — and, through its one authorized key, nothing else.
2. **`command=` / `restrict`**: These are `authorized_keys` options: `command=` forces one script whatever the key asks for; `restrict` turns off terminals, forwarding and everything else.
3. **Environment (production)**: This is GitHub's deploy target holding the deploy key and known-hosts, optionally requiring a person's approval before the job runs.
4. **Rolling update**: This is replacing copies a few at a time — here, one at a time with `ops/roll.sh` — so some are always running.
5. **Smoke test**: This is one real request from outside after a deploy, through DNS, TLS and the gateway, proving the world can still reach the system.

## Step 3: the server
<!-- bite: dd62510f-cf8e-4308-bf10-09ce0b3889b7 -->

A fresh Ubuntu server, prepared once. As `root`, or with `sudo`:

```bash
# A user for deploying, who can run Docker but nothing else as root.
adduser --disabled-password --gecos "" deploy
install -d -m 700 -o deploy -g deploy /home/deploy/.ssh

# SSH: keys only, no root logins.
sed -i 's/^#\?PasswordAuthentication .*/PasswordAuthentication no/; s/^#\?PermitRootLogin .*/PermitRootLogin no/' /etc/ssh/sshd_config
systemctl reload ssh

# Firewall: SSH, HTTP and HTTPS. Nothing else from outside.
ufw allow OpenSSH
ufw allow 80/tcp
ufw allow 443/tcp
ufw --force enable

# Docker Engine and the Compose plugin: follow docs.docker.com/engine/install/ubuntu, then
usermod -aG docker deploy
```

1. **A `deploy` user** in the `docker` group runs everything. (Being in the `docker` group is close to being root, since Docker can do anything on the machine; that's why only the deploy key can log in as this user, and only to run one script, below.)
2. **No passwords over SSH**, and no logging in as `root`. Passwords can be guessed; keys can't.
3. **The firewall** allows exactly what Caddy needs (80 and 443) and SSH. [[backend/frameworks/net-http/08-production/088-production-config-and-docker-3|Production Config and Docker 3]]' Compose file already publishes nothing else, except Prometheus and Jaeger on `127.0.0.1`; the firewall is the second lock.

Then, as `deploy`, the project itself:

```bash
git clone https://github.com/you/mama-put.git /srv/mama-put    # needs a read-only deploy key if the repo is private
cd /srv/mama-put
./deploy/make-secrets.sh                                        # Production Config and Docker 3: random passwords and keys, once
echo "sk_live_..." > secrets/paystack_secret_key                # the real ones, typed in here, never in git
echo "IMAGE_PREFIX=ghcr.io/you/mamaput" > .env                  # Compose reads .env for ${IMAGE_PREFIX}
echo "$GHCR_READ_TOKEN" | docker login ghcr.io -u you --password-stdin   # only if the images are private
```

The server keeps **its own secrets**, made on the server, and they never leave it. CI never sees the Paystack key or the database passwords: it only tells the server which version to run. A leaked CI secret can trigger a deploy; it can't read customers' data.

**DNS**: point `api.mamaput.example`'s A record at the server's IP address, as [[backend/frameworks/net-http/08-production/094-dns-and-tls|DNS and TLS]] set out. The first time Caddy starts and gets a request for that name, it fetches a certificate from Let's Encrypt by itself (that lesson's staging warning applies: test with the staging CA first, or the rate limits will have opinions).

**Backups.** Before the first real order, set up nightly backups, because a server's disk is one bad day from gone:

```bash
# /etc/cron.d/mamaput-backup  (runs as deploy at 03:15 every night)
15 3 * * * deploy cd /srv/mama-put && docker compose exec -T postgres pg_dump -U postgres -Fc mamaput > /srv/backups/mamaput-$(date +\%F).dump && find /srv/backups -name '*.dump' -mtime +14 -delete
```

Then copy `/srv/backups` off the server every night (to your hosting company's object storage, say), because a backup on the same disk dies with it. And once, on a quiet afternoon, **restore** a backup into a fresh database and check the orders are there. A backup nobody has ever restored is a hope, not a backup.

## Step 4: deploying from CI
<!-- bite: 0d08f75f-f986-4c1d-91fa-7e9d67aa78fb -->

### One key, one command

CI logs in to the server over SSH as `deploy`, with a key made just for it:

```bash
ssh-keygen -t ed25519 -N "" -C "ci-deploy" -f ci-deploy
```

On the server, the public half goes in `/home/deploy/.ssh/authorized_keys`, with two words in front of it that change everything:

```text
command="/srv/mama-put/deploy/deploy.sh",restrict ssh-ed25519 AAAAC3Nza... ci-deploy
```

1. **`command="..."`**: whatever this key asks to run, the server runs `deploy.sh` instead. The command the key *asked* for is passed to the script as `$SSH_ORIGINAL_COMMAND`, and that's how CI says which version.
2. **`restrict`**: no terminal, no port forwarding, no anything else.

So the key in GitHub's secrets can do exactly one thing: deploy a version of Mama Put. Even if it leaked, nobody could use it to get a shell.

In GitHub, the private half goes in a secret, `DEPLOY_SSH_KEY`, on an **environment** called `production`. In the environment's settings, add yourself as a **required reviewer**: then every deploy waits for a person to click "approve". (Remove that when you trust the pipeline. Some teams never do.) Also store `DEPLOY_KNOWN_HOSTS`, the server's own key, from `ssh-keyscan your.server.ip`, so CI can be sure it's talking to your server and not an impostor.

### The deploy job

```yaml
  deploy:
    needs: [publish]
    runs-on: ubuntu-24.04
    environment: production
    concurrency:
      group: deploy-production
      cancel-in-progress: false
    steps:
      - name: Deploy over SSH
        env:
          SSH_KEY: ${{ secrets.DEPLOY_SSH_KEY }}
          KNOWN_HOSTS: ${{ secrets.DEPLOY_KNOWN_HOSTS }}
          HOST: ${{ vars.DEPLOY_HOST }}
        run: |
          install -m 700 -d ~/.ssh
          echo "$SSH_KEY" > ~/.ssh/deploy && chmod 600 ~/.ssh/deploy
          echo "$KNOWN_HOSTS" > ~/.ssh/known_hosts
          ssh -i ~/.ssh/deploy "deploy@$HOST" "${{ github.sha }}"
```

1. **`environment: production`** gives the job that environment's secrets, and its approval rule.
2. **`concurrency` without cancelling**: two deploys never run at once, and a deploy that has started is never cut off half-way. The next one waits its turn.
3. **Secrets go through `env`**, not straight into the script. GitHub hides them in the logs either way, but passing them as environment variables means a strange character in a secret can't change what the shell command does.
4. **The only thing sent is the commit**, as the "command" the key asks for.

### The script on the server

`deploy/deploy.sh`, committed with everything else:

```bash
#!/usr/bin/env bash
# deploy.sh COMMIT: run that version of Mama Put. Called by CI's key, or by hand for a rollback.
set -euo pipefail
cd /srv/mama-put

version=${SSH_ORIGINAL_COMMAND:-${1:-}}
if [[ ! $version =~ ^[0-9a-f]{40}$ ]]; then
  echo "usage: deploy.sh <full commit sha>" >&2
  exit 2
fi

exec 9>/tmp/mamaput-deploy.lock
flock -n 9 || { echo "another deploy is running" >&2; exit 1; }

echo "deploying $version"
git fetch --quiet origin
git checkout --quiet --detach "$version"       # compose.yaml and deploy/ as they were in this version
export VERSION=$version

export COMPOSE_PROD=1                           # compose.yaml + compose.prod.yaml, as roll.sh expects
docker compose -f compose.yaml -f compose.prod.yaml pull --quiet api gateway worker notifications migrate
docker compose -f compose.yaml -f compose.prod.yaml run --rm migrate   # the schema first; old code must still work with it (CI and Deployment 3, step 5)
./ops/roll.sh gateway-1 gateway-2 api-1 api-2 api-3   # one copy at a time, healthy before the next (Scaling Out 1)
docker compose -f compose.yaml -f compose.prod.yaml up -d --no-deps --wait worker notifications
docker compose -f compose.yaml -f compose.prod.yaml up -d --wait       # anything else whose settings changed (Caddy, Prometheus)

curl -fsS --max-time 5 https://api.mamaput.example/ >/dev/null   # can the world reach it?
echo "$(date -Is) $version" >> /srv/mama-put-deploys.log
echo "deployed $version"
```

Read it as a checklist that can't be skipped:

1. **Check the input.** `$SSH_ORIGINAL_COMMAND` came over the network. Only a 40-character commit hash gets past the pattern, so nothing else can be smuggled in.
2. **One deploy at a time on the server too**, with `flock`: a lock file that a second copy of the script can't take.
3. **The configuration of that version.** `git checkout` the same commit, so the `compose.yaml`, Caddyfile and alert rules match the code being deployed.
4. **Pull before changing anything**, so a missing image (a typo, a failed publish) stops the deploy before it starts.
5. **Migrations first**, as a one-off container (Production Config and Docker 3). If a migration fails, `set -e` stops the script, and the old version keeps running, untouched.
6. **The API, without downtime** (below).
7. **The worker and notifications**, replaced the ordinary way. They don't answer customers; Production Config and Docker 1's polite stop and [[backend/frameworks/net-http/07-more-than-one-service/064-splitting-out-a-microservice-3|Splitting Out a Microservice 3]]' acks mean nothing in flight is lost, and the stream holds anything that arrives in the few seconds between.
8. **A smoke test**: one real request from outside, through DNS and Caddy and HTTPS. If it fails, the script exits with an error, CI shows red, and you look.
9. **A log of deploys**, which is the list of good versions to roll back to.

### The production Compose file, and replacing copies one at a time

On your laptop there is one gateway and the API copies are named `api-1` to `api-3` ([[backend/frameworks/net-http/08-production/089-scaling-out-1|Scaling Out 1]]). On the server there are **two** gateways, because the gateway is now the one door ([[backend/frameworks/net-http/08-production/090-scaling-out-2|Scaling Out 2]], step 5). `compose.prod.yaml`, committed beside `compose.yaml`, is the small difference:

```yaml
services:
  gateway-1: &gateway-1
    <<: *go-service                  # the shared block from compose.yaml
    image: ${IMAGE_PREFIX:-mamaput}-gateway:${VERSION:-dev}
    build: { context: ., args: { CMD: gateway, VERSION: "${VERSION:-dev}" } }
    env_file: [deploy/gateway.env]
    environment:
      API_URL: http://api:8080
      NOTIFICATIONS_URL: http://notifications:8080
    networks:
      backend: {}
      edge: { aliases: [gateway] }   # the name gateway finds both copies
    depends_on:
      api: { condition: service_healthy }
      notifications: { condition: service_healthy }
  gateway-2: { <<: *gateway-1 }      # the same block again, second copy
  caddy:
    depends_on:
      gateway-1: { condition: service_healthy }
      gateway-2: { condition: service_healthy }
```

Caddy's production Caddyfile from [[backend/frameworks/net-http/08-production/094-dns-and-tls|DNS and TLS]] (`reverse_proxy gateway:8080`, `least_conn`, 2-second `/readyz` checks) resolves the alias to both copies, balances them, checks each gateway's own `/readyz` on `:8080`, and retries a refused connection on the other for up to 2 seconds. The API's `ClientIP(hops)` is 2 here (Caddy, then gateway), as [[backend/frameworks/net-http/07-more-than-one-service/071-api-gateway|API Gateway]] set it.

### Replacing the copies with nothing dropped

`docker compose up -d` on its own would recreate every copy more or less together, and for a few seconds there'd be little to answer with. [[backend/frameworks/net-http/08-production/089-scaling-out-1|Scaling Out 1]]' `ops/roll.sh` already does the careful thing — replace one named service, wait for `healthy`, move to the next — so the deploy job is one line:

```bash
./ops/roll.sh gateway-1 gateway-2 api-1 api-2 api-3
```

1. **One at a time, healthy before the next.** `roll.sh` recreates a service, polls its health check (the `/app healthcheck` subcommand) for up to 60 seconds, and stops the whole rollout there if it never becomes healthy — the remaining old copies keep serving.
2. **Gateways first is safe** because Caddy keeps the other gateway answering while one is replaced, checks `/readyz` every 2 seconds, and fails a refused request over to the healthy copy within `lb_try_duration`.
3. **The drain does the rest.** A replaced copy says "not ready" and waits 5 seconds before stopping listening (Production Config and Docker 1), longer than both Caddy's 2-second check and the gateway's 2-second check, so requests already sent still finish and new ones go elsewhere. Requests in flight on the old copy finish normally.
4. **Streams reconnect.** A replaced copy ends its kitchen streams and rider chats; the clients reconnect with jitter ([[backend/frameworks/net-http/05-what-real-products-need/052-websockets-2|WebSockets 2]]) and the stream resends from the last event id. Nothing is lost.
5. **If a new copy never becomes healthy**, the rollout stops with a mix of versions serving — one reason [[backend/frameworks/net-http/08-production/096-ci-and-deployment-3|CI and Deployment 3]]' expand-and-contract rules exist: old and new code must both work against the schema during every rollout and rollback.

## The Go in this lesson
<!-- bite: 3169dd40-6ba6-4583-91a8-fa3e6a5d6b0c -->

There is no new Go in this lesson — the deploy is bash, SSH and Compose. Two Go facts from earlier lessons carry it:

1. **The `healthcheck` subcommand** ([[backend/frameworks/net-http/08-production/086-production-config-and-docker-1|Production Config and Docker 1]]): `--wait` and `roll.sh` both watch it, because a distroless image has no `curl` to ask any other way.
2. **`main.version`** ([[backend/frameworks/net-http/08-production/087-production-config-and-docker-2|Production Config and Docker 2]]): every published image carries its commit, so the version in the logs after a deploy is the version CI meant to ship.

## Your project so far
<!-- bite: c240137a-615e-4eef-9d6b-07c6142f0a9e -->

```text
mama-put/
├── compose.prod.yaml          ← NEW: gateway-1 and gateway-2 for the server; Caddy waits on both
├── deploy/
│   ├── deploy.sh              ← NEW: check the commit, lock, checkout, pull, migrate, roll, smoke test, log
│   └── Caddyfile              ← from DNS and TLS: two gateways, least_conn, 2 s /readyz checks
└── ops/
    └── roll.sh                ← from Scaling Out 1; the deploy runs it for gateway-1… api-3
```

And on the server, outside git: `/srv/mama-put` (a checkout of the deployed commit), `secrets/`, `.env` with `IMAGE_PREFIX`, `/srv/mama-put-deploys.log`, `/srv/backups`, and the restricted deploy key in `authorized_keys`.

## Common mistakes
<!-- bite: 7e350315-9c4e-46dc-84e4-d35472a5f25b -->

1. **A deploy key that can open a shell.** `command="...",restrict`. The key should be able to do exactly one thing.
2. **Production secrets in CI.** Every workflow change could leak them. Keep them on the server; CI holds only the deploy key.
3. **Migrations after the new code starts.** Migrate first (CI and Deployment 3 makes it safe); a failed migration then leaves the old version serving.
4. **Restarting every copy at once.** Roll one at a time; healthy before the next.
5. **Backups never restored.** Restore one, on purpose, before you need to — and copy them off the server, because a backup on the same disk dies with it.

## Check your understanding
<!-- bite: 128a630e-d2c7-43a1-8a2a-654e4f40aadf -->

Try each one before you open the answer.

1. <!-- q: open id="cb9a1d9d" -->
   The deploy key leaks. What can someone do with it, and what stops them doing more?

   <details><summary>Answer</summary>

   Run `deploy.sh` with some commit — that is, deploy a version of Mama Put that exists in the repository and the registry. The `command=` and `restrict` options in `authorized_keys` mean the key cannot open a shell, forward ports or run anything else, and the script refuses anything that isn't a 40-character commit hash. The real secrets stay on the server, out of reach; a leaked key can trigger deploys, not read customers' data.

   </details>

2. <!-- q: mcq id="c217dd4f" -->
   Why does `deploy.sh` take a `flock`, when CI already serializes deploys with `concurrency`?

   - [ ] To make the deploy faster
   - [x] Because a person can also run `deploy.sh` by hand for a rollback — two deploys must never interleave on the server
   - [ ] Because GitHub's concurrency does not work
   - [ ] To stop the smoke test running twice

   <details><summary>Answer</summary>

   CI's `concurrency` group serializes CI deploys only. The same script is run by hand during a rollback ([[backend/frameworks/net-http/08-production/096-ci-and-deployment-3|CI and Deployment 3]]), so the server takes its own lock: a second deploy fails immediately instead of racing the first to pull, migrate and replace copies.

   </details>

3. <!-- q: open id="8c2c154e" -->
   Walk through `roll.sh` replacing `api-1`, `api-2` and `api-3` during a deploy. How many API copies serve at each moment, and what happens if the new `api-2` never becomes healthy?

   <details><summary>Answer</summary>

   Always at least two: three serve; `api-1` is recreated and waits for healthy (two old copies serve throughout its restart, and the gateway stops sending to it within its 2-second check, before its 5-second drain ends); then `api-2`, then `api-3`. If the new `api-2` never becomes healthy, `roll.sh` stops there: copy 1 on the new version and copy 3 on the old one serve customers, the deploy exits non-zero, and expand-and-contract ([[backend/frameworks/net-http/08-production/096-ci-and-deployment-3|CI and Deployment 3]]) is what makes that mix safe.

   </details>

4. <!-- q: mcq id="30eb476d" -->
   The deploy finishes "successfully" — every command exited 0. Why does `deploy.sh` still curl the site from outside?

   - [ ] To warm the cache
   - [x] Because Compose succeeding only proves containers started; the curl proves DNS, TLS, Caddy, the gateway and the API all answer for a real customer
   - [ ] Because `set -e` needs a final command
   - [ ] To log the version

   <details><summary>Answer</summary>

   A deploy can restart every container happily while DNS points at the wrong server, the certificate expired, or Caddy cannot reach the gateway. One real HTTPS request from outside exercises the whole path; if it fails the script exits non-zero and CI shows red while you still know the previous version.

   </details>

5. <!-- q: open id="de839c35" -->
   Why do the server's secrets never pass through CI, even though CI is what triggers the deploy?

   <details><summary>Answer</summary>

   CI only sends the commit to run. The database passwords, JWT secret and Paystack key were made on the server and live in its `secrets/` folder; Compose hands each only to the containers listing it. A leaked CI secret can trigger a deploy of a version in the registry — it cannot read the secrets, the database, or customers' data. Keeping production secrets out of CI also means a workflow change can never print or exfiltrate them.

   </details>

## Practice
<!-- bite: 6a3083b9-f2af-4b1d-8faf-1b40d408e791 -->

1. Prepare a server as in step 3, point a domain (or a free subdomain) at it, and do a first deploy by hand with `deploy.sh <commit>`.
2. Make the restricted deploy key and prove its limits: `ssh -i ci-deploy deploy@server` runs `deploy.sh`, and `ssh -i ci-deploy deploy@server anything-else` still runs `deploy.sh` (and refuses the input). No shell should ever appear.
3. Add the `production` environment and the deploy job to GitHub, and let a push to `main` deploy by itself, after your approval.
4. Run `curl` in a loop against the live API (`while true; do curl -s -o /dev/null -w '%{http_code}\n' https://api.mamaput.example/; sleep 0.2; done`) during a deploy, and check every line says `200`.
5. Restore last night's backup into a scratch database on your laptop (`pg_restore -d mamaput_restore mamaput-YYYY-MM-DD.dump`) and count the orders.

**Done when** a push to `main` publishes, waits for your approval, and deploys; the curl loop sees no failures during it; the deploy key cannot open a shell; and you've restored a backup at least once.

## Before moving on
<!-- bite: 15ffddb9-de11-400b-bb92-260fbe85d156 -->

A change can now travel from a pull request to a running server with nobody SSHing in to improvise: checked by CI, published by commit, approved, migrated first, rolled out copy by copy, smoke-tested, and logged. Two questions remain, and both are about the day something goes wrong: can the new code live with the schema it just created — and if it can't, or shouldn't, how do you go back?

**Next:** [[backend/frameworks/net-http/08-production/096-ci-and-deployment-3|CI and Deployment 3: Safe Changes, Rollbacks and Upkeep]]. Expand and contract, rolling back by hand, Dependabot, and a safe pipeline.

## Related
<!-- bite: 2e786151-6eca-485c-9fa2-10d9681ded85 -->

- [[backend/frameworks/net-http/08-production/094-dns-and-tls|Previous: DNS and TLS]]
- [[backend/frameworks/net-http/08-production/096-ci-and-deployment-3|Next: CI and Deployment 3]]
- [[backend/frameworks/express/08-production/094-ci-and-deployment-2|The same lesson in Express]] — roll.sh and two gateways behind Caddy, in Node
- [[backend/frameworks/net-http/08-production/089-scaling-out-1|Scaling Out 1]] — the `roll.sh` this deploy runs

## About this lesson
<!-- bite: 390806b4-1451-4af0-900b-e87b18900ea2 -->

- **Not run yet:** brought to the standard on 2026-12-12. The old scale-in-place `rollout.sh` is replaced by [[backend/frameworks/net-http/08-production/089-scaling-out-1|Scaling Out 1]]' `ops/roll.sh` over the named gateway and API copies (the server now runs two gateways, from [[backend/frameworks/net-http/08-production/090-scaling-out-2|Scaling Out 2]]), and `deploy.sh` pulls and rolls them through `compose.prod.yaml`. Not re-run. Live checks are in `~/.cache/mama-put-build/LIVE-RUNS-TODO.md`.
- **Level:** Advanced. Lesson 95, part 2 of 3 on CI and deployment, in [[backend/frameworks/net-http/index|net/http]]. Covers preparing a server (a deploy user, keys-only SSH, a firewall, Docker, server-held secrets and tested backups), a restricted deploy key with `command=` and `restrict`, production environments with approval and serialized deploys, the production Compose file with two gateway copies, a deploy script that checks its input, locks, migrates first, rolls copies out one at a time and smoke-tests, and keeping the versions logged.
- **History:** part 2 of the old lesson *CI and Deployment*, split on 2026-12-10; brought to the standard on 2026-12-12. Parts [[backend/frameworks/net-http/08-production/093-ci-and-deployment-1|1]] and [[backend/frameworks/net-http/08-production/096-ci-and-deployment-3|3]].
