---
id: 3621246b-b63f-4b0c-ad4a-469db71b58c5
---

# CI and Deployment 2: A Server and a Deploy

**This lesson carries on from [[backend/frameworks/net-http/08-production/091-ci-and-deployment-1|CI and Deployment 1: A Pipeline That Checks Every Change]].**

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
3. **The firewall** allows exactly what Caddy needs (80 and 443) and SSH. Lesson 28's Compose file already publishes nothing else, except Prometheus and Jaeger on `127.0.0.1`; the firewall is the second lock.

Then, as `deploy`, the project itself:

```bash
git clone https://github.com/you/mama-put.git /srv/mama-put    # needs a read-only deploy key if the repo is private
cd /srv/mama-put
./deploy/make-secrets.sh                                        # lesson 28: random passwords and keys, once
echo "sk_live_..." > secrets/paystack_secret_key                # the real ones, typed in here, never in git
echo "IMAGE_PREFIX=ghcr.io/you/mamaput" > .env                  # Compose reads .env for ${IMAGE_PREFIX}
echo "$GHCR_READ_TOKEN" | docker login ghcr.io -u you --password-stdin   # only if the images are private
```

The server keeps **its own secrets**, made on the server, and they never leave it. CI never sees the Paystack key or the database passwords: it only tells the server which version to run. A leaked CI secret can trigger a deploy; it can't read customers' data.

**DNS**: point `api.mamaput.ng`'s A record at the server's IP address. The first time Caddy starts and gets a request for that name, it fetches a certificate from Let's Encrypt by itself.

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

docker compose pull --quiet api worker notifications migrate
docker compose run --rm migrate                 # the schema first; old code must still work with it (step 5)
./deploy/rollout.sh api                         # new API copies up and healthy before the old ones go
docker compose up -d --no-deps --wait worker notifications
docker compose up -d --wait                     # anything else whose settings changed (Caddy, Prometheus)

curl -fsS --max-time 5 https://api.mamaput.ng/ >/dev/null   # can the world reach it?
echo "$(date -Is) $version" >> /srv/mama-put-deploys.log
echo "deployed $version"
```

Read it as a checklist that can't be skipped:

1. **Check the input.** `$SSH_ORIGINAL_COMMAND` came over the network. Only a 40-character commit hash gets past the pattern, so nothing else can be smuggled in.
2. **One deploy at a time on the server too**, with `flock`: a lock file that a second copy of the script can't take.
3. **The configuration of that version.** `git checkout` the same commit, so the `compose.yaml`, Caddyfile and alert rules match the code being deployed.
4. **Pull before changing anything**, so a missing image (a typo, a failed publish) stops the deploy before it starts.
5. **Migrations first**, as a one-off container (lesson 28). If a migration fails, `set -e` stops the script, and the old version keeps running, untouched.
6. **The API, without downtime** (below).
7. **The worker and notifications**, replaced the ordinary way. They don't answer customers; lesson 28's polite stop and lesson 25's acks mean nothing in flight is lost, and the stream holds anything that arrives in the few seconds between.
8. **A smoke test**: one real request from outside, through DNS and Caddy and HTTPS. If it fails, the script exits with an error, CI shows red, and you look.
9. **A log of deploys**, which is the list of good versions to roll back to.

### Replacing the API with nothing dropped

`docker compose up -d` on its own would recreate both API copies more or less together, and for a few seconds there'd be nothing to answer. `deploy/rollout.sh` starts the new copies **beside** the old ones, waits until they're healthy, and only then stops the old ones:

```bash
#!/usr/bin/env bash
# rollout.sh SERVICE: replace every container of SERVICE with the new image, without a moment with none running.
set -euo pipefail
service=$1
old=$(docker compose ps -q "$service")

if [[ -z $old ]]; then # first deploy: nothing to replace
  docker compose up -d --no-deps --wait "$service"
  exit 0
fi
count=$(echo "$old" | wc -l)

echo "starting $count new $service containers beside the $count old ones"
if ! docker compose up -d --no-deps --no-recreate --scale "$service=$((count * 2))" --wait --wait-timeout 120 "$service"; then
  echo "the new containers never became healthy: removing them, keeping the old ones" >&2
  for id in $(docker compose ps -q "$service"); do
    grep -q "$id" <<<"$old" || docker rm -f "$id" >/dev/null
  done
  exit 1
fi

sleep 5 # Caddy asks DNS for the API's addresses every 2 seconds (lesson 28): let it find the new ones
echo "new ones are healthy; stopping the old ones politely"
docker stop --time 30 $old >/dev/null
docker rm $old >/dev/null
echo "done: $(docker compose ps -q "$service" | wc -l) $service containers on the new version"
```

1. **`--scale api=4 --no-recreate`**: with `VERSION` set to the new commit, Compose makes two *more* containers from the new image and leaves the two old ones exactly as they are.
2. **`--wait`** waits for the new containers' health checks (lesson 28's `/app healthcheck`) to pass, up to two minutes.
3. **If they never get healthy**, the new ones are removed and the old ones keep serving. A broken build can't take the site down; the deploy fails and you see it in CI.
4. **`sleep 5`** gives Caddy time to see the new addresses (lesson 28's `refresh 2s`) before the old ones disappear.
5. **`docker stop --time 30`** sends `SIGTERM` and waits up to 30 seconds: lesson 28's polite stop runs in full. Its drain delay and Caddy's `lb_try_duration` mean requests in flight finish, and new ones go to the new copies.

I tested this with two versions of a small image built like lesson 28's, checking twice a second how many healthy copies were running. The count never went below two: `2 2 4 2 2 2 2 2`. Two old, four for a moment, two new. And running `docker compose up -d --wait` afterwards, with the same version, left the new copies alone, which is why `deploy.sh` can finish with a plain `up` for everything else.

(There's a Docker plugin, `docker rollout`, that does the same as this script with more care for corner cases. Writing it out shows exactly what a zero-downtime deploy is: never stop the old until the new is ready.)

**Next:** [[backend/frameworks/net-http/08-production/094-ci-and-deployment-3|CI and Deployment 3: Safe Changes, Rollbacks and Upkeep]].

## About this lesson
<!-- bite: 72bcc821-09d6-481a-b7aa-0e8b1235f309 -->

Part 2 of 3 of the old lesson *CI and Deployment*, split on 2026-12-10 without re-checking the content. Its quiz, practice and project tree are in [[backend/frameworks/net-http/08-production/094-ci-and-deployment-3|CI and Deployment 3: Safe Changes, Rollbacks and Upkeep]] until it is brought to the standard.
