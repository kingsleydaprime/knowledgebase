---
id: 608cfd32-5ba1-40e2-9f2a-cad223248291
---

# CI and Deployment 3: Safe Changes, Rollbacks and Upkeep

**This lesson carries on from [[backend/frameworks/net-http/08-production/093-ci-and-deployment-2|CI and Deployment 2: A Server and a Deploy]].**

## Step 5: changing the database without breaking anything
<!-- bite: b530f423-c259-4f3b-ab6a-9ed6d7975e85 -->

Look at the order in `deploy.sh` again: migrations run **first**, while the old version is still serving. And during the rollout, old and new API copies serve at the same time. So for a while, **the old code runs against the new schema**. And if you roll back (step 6), the old code runs against the new schema again, because migrations aren't undone.

So every migration must be safe for the code **before** it. That rules out a whole kind of change done in one step. Renaming `dishes.name` to `dishes.title`, done as one migration, breaks every old copy the moment it runs: they all still say `SELECT name`.

Instead, **expand, then contract**, over several deploys:

1. **Expand** (deploy 1): add the new column, `title`, and copy `name` into it. The code writes **both** and still reads `name`. Old code doesn't know `title` exists, and doesn't care.
2. **Switch** (deploy 2): the code reads `title` (and still writes both, in case of a rollback to deploy 1).
3. **Contract** (deploy 3, days later, when nobody will roll back past deploy 2): stop writing `name`, and a migration drops it.

It's lesson 10's API versioning ("add, don't change; remove only when nobody uses it"), for the database. Lesson 10 promised this step: its `005_prices_in_kobo.sql` renamed `price_naira` to `price_kobo` in one go, which was only safe because Mama Put wasn't live yet and the app could be stopped. Done live, it would be three deploys: add `price_kobo` and fill it, write both and read the new one, then drop `price_naira`. Lesson 12's migration was the safe kind already: it added `customer_id` as a nullable column, so old inserts that didn't know about it kept working.

Two more habits, for tables with many rows:

1. **`CREATE INDEX CONCURRENTLY`** for new indexes on big tables, so writes aren't blocked while it builds. It can't run inside a transaction, so lesson 8's runner needs a way to mark such a migration (a comment on its first line, `-- no-transaction`, is a common choice).
2. **A `lock_timeout`** at the top of migrations: `SET lock_timeout = '5s'`. If a migration has to wait for a lock (a long query is holding the table), it fails after 5 seconds instead of queueing behind it while every new query queues behind *it*, freezing the site. A failed migration is retried at a quieter time; a frozen site isn't.

## Step 6: rolling back
<!-- bite: 552c7fc1-5166-495a-871c-681b160a49e7 -->

The new version is out, and the error rate climbs (lesson 27's `ManyServerErrors` fires). Don't debug in production. **Go back first, then find out why.**

Rolling back is a deploy of the previous version:

```bash
ssh you@your.server
tail -n 5 /srv/mama-put-deploys.log            # the last versions that went out
/srv/mama-put/deploy/deploy.sh 9b1e4c7...      # the one before the bad one
```

The same script, the same checks, the same zero-downtime rollout. It works because:

1. **Every version's images are still in the registry**, tagged by commit (step 2). Nothing to rebuild.
2. **The old code works with the new schema**, because of step 5. The migration doesn't need undoing.
3. **The configuration comes back too**: `git checkout` of the old commit brings back its `compose.yaml` and Caddyfile.

What a rollback **can't** undo: data. If the bad version wrote wrong prices into orders, going back stops it writing more, but the rows it wrote are still wrong. That's a data fix, with a careful script, a test on a copy first, and a backup taken just before.

Then, calmly: find the commit in `git log`, look at its trace and logs in lesson 27's tools (every line says its `version`), write the failing test from what happened, fix, and push. The pipeline takes it from there.

## Step 7: keeping dependencies fresh
<!-- bite: bbccf4e7-5845-4c87-8761-3f8729cf84d8 -->

Old dependencies collect known holes. `.github/dependabot.yml`:

```yaml
version: 2
updates:
  - package-ecosystem: gomod
    directory: /
    schedule: { interval: weekly }
    groups:
      all-go: { patterns: ["*"] }
  - package-ecosystem: github-actions
    directory: /
    schedule: { interval: weekly }
  - package-ecosystem: docker
    directory: /
    schedule: { interval: weekly }
```

Every week, GitHub's Dependabot opens pull requests updating Go modules (grouped into one pull request, so it's one review, not thirty), the actions in the workflow, and the images in the `Dockerfile`. Each one runs the whole pipeline, so an update that breaks a test never gets merged.

And because new vulnerabilities are found in old code, run `govulncheck` on a schedule too, not just when you push: add `schedule: [{ cron: "0 6 * * 1" }]` to a small workflow that runs only that step, every Monday morning. A hole found in a library you haven't touched for months still shows up.

## Step 8: keeping the pipeline itself safe
<!-- bite: 29705e18-f1d7-4700-95b9-6218a7820f84 -->

The pipeline can deploy to production, so it's worth attacking. A few habits keep it from being the weak point:

1. **Least permissions, per job.** `contents: read` at the top; `packages: write` only for `publish`; the deploy key only in the `production` environment.
2. **Pin actions to a commit.** `actions/checkout@v4` follows whatever its owners tag as `v4`. If an action you use is ever taken over, the next run uses the attacker's code with your permissions. Writing `actions/checkout@<full commit sha> # v4` pins it exactly. Dependabot (step 7) still updates pinned actions for you. The examples here use `@v4` so they're easy to read; pin them in your repository.
3. **Never `pull_request_target` with the pull request's code.** Plain `pull_request` runs a stranger's pull request with no secrets and a read-only token, which is safe. `pull_request_target` runs with your secrets, and checking out the pull request's code under it hands your secrets to whoever wrote it.
4. **Secrets stay on the server.** CI holds one secret that matters, the deploy key, and it can only run `deploy.sh`.
5. **Approvals for production**, at least until you trust the pipeline.
6. **Everything in git.** The workflow, the Dockerfile, the Compose file and the scripts are reviewed like code, because they are code.

## The Go in this lesson
<!-- bite: e2a7fad0-6673-47f7-bb7f-b1028af77132 -->

1. **`go-version-file: go.mod`**: CI uses the exact Go version the module says, the same as everyone's laptop.
2. **`go tool staticcheck ./...`**, `go tool govulncheck ./...`, `go tool buf`: Tools pinned in `go.mod`, run without installing anything.
3. **`gofmt -l .`**: Lists files that aren't formatted; an empty list means all is well.
4. **`go test -race -shuffle=on ./...`**: Every test, with the race detector, in a random order each run, so tests that secretly depend on each other's order are found.
5. **`-tags integration`** and **`-p 1`** (lesson 16): The tests that need real dependencies, one package at a time.
6. **`-ldflags "-X main.version=$SHA"`**: The commit baked into the binary, reported in every log line and trace.
7. **One `Dockerfile` for many `cmd/` programs**: `--build-arg CMD=...` and a CI matrix build them all from one module.

## Your project so far
<!-- bite: 0a17ff5f-07ff-4b0a-a8b2-e3a14aadb2c2 -->

```text
mama-put/
├── .github/
│   ├── workflows/
│   │   ├── ci.yml                 ← NEW: check, integration, publish (4 images), deploy
│   │   └── vulncheck.yml          ← NEW: govulncheck every Monday
│   └── dependabot.yml             ← NEW: Go modules, actions and images, weekly
├── go.mod                         ← tool honnef.co/go/tools/cmd/staticcheck
├── deploy/
│   ├── deploy.sh                  ← NEW: check the commit, lock, checkout, pull, migrate, rollout, smoke test, log
│   ├── rollout.sh                 ← NEW: new copies beside the old, healthy first, old ones stopped politely
│   └── ...                        ← lesson 28's Caddyfile, postgres-init.sh, make-secrets.sh, env files, Prometheus
├── Dockerfile · compose.yaml      ← lesson 28
├── cmd/ · internal/ · proto/ · migrations/   ← the whole system, lessons 1–28
└── Makefile                       ← generate, test, test-integration, proto-check
```

And on the server, outside git: `/srv/mama-put` (a checkout of the deployed commit), `secrets/`, `.env` with `IMAGE_PREFIX`, `/srv/mama-put-deploys.log`, `/srv/backups`, and the restricted deploy key in `authorized_keys`.

## Common mistakes
<!-- bite: aa1c0644-dcbb-4b8f-abd2-a1433eaceda3 -->

1. **Tests that only run on your laptop.** If CI doesn't run them, they'll stop being run. Everything in the pipeline, and a protected `main`.
2. **Forgetting the generated code check.** The spec says one thing, the code another. `make generate && git diff --exit-code`.
3. **Images tagged `latest`.** Nobody knows what's running, and there's nothing to roll back to. Tag with the commit.
4. **Building images on a laptop.** Unrepeatable, and whatever was uncommitted goes live. Build in CI, from the commit.
5. **Production secrets in CI.** Every workflow change could leak them. Keep them on the server.
6. **A deploy key that can open a shell.** `command="...",restrict`.
7. **Migrations after the new code starts**, or migrations the old code can't live with. Migrate first, expand and contract.
8. **Restarting every copy at once.** Start the new ones, wait for healthy, then stop the old.
9. **No smoke test.** Everything "succeeded", and the site is down. One real request from outside.
10. **Debugging in production during an incident.** Roll back first; understand after.
11. **Backups never restored.** Restore one, on purpose, before you need to.
12. **Actions pinned to a moving tag, and `pull_request_target` with untrusted code.** The pipeline becomes the way in.

## Check your understanding
<!-- bite: 53d3da03-3084-48d3-bbec-16cff4742e62 -->

1. Name four checks in the `check` job, and for each, the earlier lesson whose promise it keeps.
2. Why is NATS started with `docker run` in the integration job, when Postgres and Redis are `services`?
3. Why are images tagged with the commit and not `latest`, and what does that make possible?
4. The deploy key leaks. What can someone do with it, and what stops them doing more?
5. Walk through `rollout.sh` replacing two API copies. When are there four, and what happens if the new ones never get healthy?
6. You need to rename `orders.quantity` to `orders.plates`. Why can't it be one migration, and what are the steps?
7. A deploy has made the error rate jump. What do you do first, and why does that work without undoing the migration it ran?

<details>
<summary>Answers, after your attempt</summary>

1. Any four of: `gofmt` (lesson 1's one format); generated code up to date (lessons 11, 21 and 22's generators); `go vet` (lesson 22's `cancel` and others); `govulncheck` (lesson 14); `buf lint` and `buf breaking` (lesson 22's contract rules); `make test`, which includes lesson 25's boundary test and lessons 13 and 26's completeness tests, all with the race detector (lesson 2).
2. GitHub's `services` containers can't be given command-line arguments, and NATS needs `-js` to turn on JetStream, which lesson 25's code depends on. `docker run` in a step can pass the flag.
3. A commit tag says exactly which code is in the image, never changes, and leaves every version published. That makes deploys repeatable, logs and traces traceable to code, and rollback a matter of deploying an older tag that's still in the registry.
4. Run `deploy.sh` with some commit, which means deploying a version of Mama Put that exists in the repository and the registry. The `command=` and `restrict` options in `authorized_keys` mean the key can't open a shell, forward ports or run anything else, and the script refuses anything that isn't a 40-character commit hash. The real secrets stay on the server, out of reach.
5. It records the two old containers' IDs, then scales to four with `--no-recreate`, so two new ones start from the new image beside the old two; that's when there are four. `--wait` waits for the new ones to be healthy, then after 5 seconds (for Caddy to see them) the old two are stopped politely and removed. If the new ones never get healthy, the script removes them and exits with an error, and the old two never stopped serving.
6. During a deploy, and after any rollback, old code runs against the new schema. Old code says `quantity`, so a rename would break it the moment the migration ran. Instead: add `plates`, copy `quantity` into it, and make the code write both (deploy 1); make the code read `plates` (deploy 2); later, when nobody will roll back past deploy 2, stop writing `quantity` and drop it (deploy 3).
7. Roll back first: run `deploy.sh` with the previous good commit from the deploys log. It works because the old images are still in the registry, and because every migration is written to be safe for the code before it, so the old version runs happily on the new schema. Then find out why, write the failing test, fix and push.

</details>

## Practice
<!-- bite: b9bc209e-2a24-4056-8ee2-313120efd103 -->

1. Add `ci.yml` to your repository, open a pull request with a badly formatted file, and watch `check` fail. Then protect `main` so it can't be merged.
2. Run actionlint on the workflow before pushing it, and fix anything it finds.
3. Prepare a server as in step 3, point a domain (or a free subdomain) at it, and do a first deploy by hand with `deploy.sh <commit>`.
4. Make the restricted deploy key, add it and the `production` environment to GitHub, and let a push to `main` deploy by itself.
5. Run `curl` in a loop against the live API (`while true; do curl -s -o /dev/null -w '%{http_code}\n' https://api.mamaput.ng/; sleep 0.2; done`) during a deploy, and check every line says `200`.
6. Do a rollback on purpose: deploy, then deploy the previous commit, and check the version in the logs changes back.
7. Restore last night's backup into a scratch database on your laptop (`pg_restore -d mamaput_restore mamaput-YYYY-MM-DD.dump`) and count the orders.
8. Do a rename with expand and contract over three deploys, and roll back once in the middle to prove it holds.

**Done when** a pull request can't be merged unless every check passes; a push to `main` publishes four images tagged with its commit and, after your approval, deploys them; a `curl` loop sees no failures during a deploy; rolling back to the previous commit is one command and drops nothing; the deploy key can't open a shell; and you've restored a backup at least once.

## The end of the road, and the start of the next
<!-- bite: 1368b933-ea95-45c5-820d-b53dbc8fddba -->

Okay!!!!! Look at where Mama Put API started: in lesson 1, a few lines of Go answering "Mama Put is open!".

Now it's a production system:

1. A menu, orders and customer accounts in PostgreSQL, with rules in the services, the last plate going to exactly one customer, and roles that decide who can do what.
2. A well-designed REST API with one response shape, pagination, filtering and sorting, two versions side by side, and OpenAPI docs generated into Go types.
3. Payments through Paystack that can't be counted twice, webhooks in and out, idempotency so retries are harmless, background jobs, a fail-open Redis cache, and a kitchen screen that updates live.
4. The same services behind GraphQL for the phone app, gRPC for our own services, and MCP for AI assistants that act for a customer and can never spend their money on a guess.
5. A second service for notifications, fed by an outbox and NATS, calling back with deadlines, retries, circuit breakers and signed service tokens.
6. Logs, metrics and traces across every service, typed config, health checks, polite shutdown, 10 MB images, the whole system in one Compose file, and a pipeline that tests, publishes, deploys without dropping an order, and rolls back in one command.

Almost all of it on Go's standard library, with small, focused packages only where the standard library really has nothing. That's the Go way, and you've now seen how far it goes.

What next? The same Mama Put API is built in [[backend/frameworks/chi/index|Chi]], a router that sits on top of everything you know here, and in [[backend/frameworks/gin/index|Gin]], a full framework that does more for you and asks you to do things its way. Building the same system again in each is the quickest way to see what a framework actually gives you, and what it costs.

## Related
<!-- bite: 11a75083-4a81-49da-8b2f-a3a0ca8b846f -->

- [[backend/frameworks/net-http/index|net/http: all the lessons]]
- [[backend/frameworks/express/08-production/091-ci-and-deployment-1|The same lesson in Express]] — the same pipeline for a Node monorepo
- [[backend/frameworks/net-http/04-who-can-do-what/033-testing-1|Testing]] — the tests the pipeline runs
- [[backend/frameworks/net-http/08-production/084-production-config-and-docker-1|Production Config and Docker]] — the images and Compose file being deployed
- [[backend/frameworks/chi/index|Chi]] — the same app with a router on top

## About this lesson
<!-- bite: 35b4b562-39d2-4afa-b450-098152461500 -->

**Level:** Advanced. Lesson 29, the last, of the [[backend/frameworks/net-http/index|net/http]] subject. Written for Go 1.24 or later, GitHub Actions and the GitHub container registry, Docker Engine with Compose v2 or later, and an Ubuntu server. Covers a CI workflow with formatting, generated-code, vet, staticcheck, govulncheck and buf checks, unit and integration tests with service containers and a hand-started NATS, actionlint, protected branches, publishing images per program with a matrix, commit tags and build caches, least-privilege job permissions, preparing a server with a deploy user, keys-only SSH, a firewall, server-held secrets and tested backups, a restricted deploy key with `command=` and `restrict`, production environments with approval and serialized deploys, a deploy script that checks its input, locks, migrates first, rolls the API out with no downtime and smoke-tests, a rolling update with Compose's `--scale --no-recreate --wait`, expand-and-contract migrations with concurrent indexes and lock timeouts, rollback by commit, Dependabot and scheduled vulnerability checks, and keeping the pipeline itself safe.

Split from the old lesson *CI and Deployment* on 2026-12-10 into 3 parts, without re-checking the content; this is part 3. Earlier parts: [[backend/frameworks/net-http/08-production/091-ci-and-deployment-1|CI and Deployment 1: A Pipeline That Checks Every Change]], [[backend/frameworks/net-http/08-production/093-ci-and-deployment-2|CI and Deployment 2: A Server and a Deploy]].
