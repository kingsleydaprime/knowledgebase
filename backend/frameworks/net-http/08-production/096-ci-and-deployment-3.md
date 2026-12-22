---
id: 608cfd32-5ba1-40e2-9f2a-cad223248291
---

# CI and Deployment 3: Safe Changes, Rollbacks and Upkeep

**Expand and contract is changing a database schema in separate deploys: first add the new thing alongside the old (expand), switch the code to it (switch), and only later remove the old (contract) — so both the old and the new code work against the schema at every moment in between.**

## Before you start
<!-- bite: 1898007e-0593-45ed-a021-d9dce693bbe9 -->

You should have the deploy from [[backend/frameworks/net-http/08-production/095-ci-and-deployment-2|CI and Deployment 2]] running: a push can reach the server, roll every copy, and smoke-test itself.

After this lesson you will be able to:

1. Change the schema in three deploys — expand, switch, contract — so old and new code both work throughout, including during a rollback.
2. Roll back by deploying the previous commit, and know what a rollback cannot undo.
3. Keep dependencies fresh with Dependabot and a scheduled vulnerability check.
4. Keep the pipeline itself from becoming the weak point.

## What expand and contract is
<!-- bite: 7994ffea-477b-484c-9a95-45a966ba8d87 -->

A deploy now runs the migrations first, while the old version still serves, and rolls copies out one at a time — so for a while, old code runs against the new schema, and a rollback means old code runs against it again. What makes that safe instead of terrifying, and what do you do in the first minute when a deploy goes wrong anyway? Expand and contract is [[backend/frameworks/net-http/03-designing-the-api-properly/022-versioning-1|Versioning 1]]' "add, don't change; remove only when nobody uses it", for the database. Rollback (**deploying the previous commit's images again**, which step 6 covers) depends on it: migrations are never undone, so old code must survive the new schema.

## Step 5: changing the database without breaking anything
<!-- bite: b530f423-c259-4f3b-ab6a-9ed6d7975e85 -->

Look at the order in `deploy.sh` again: migrations run **first**, while the old version is still serving. And during the rollout, old and new API copies serve at the same time. So for a while, **the old code runs against the new schema**. And if you roll back (step 6), the old code runs against the new schema again, because migrations aren't undone.

So every migration must be safe for the code **before** it. That rules out a whole kind of change done in one step. Renaming `dishes.name` to `dishes.title`, done as one migration, breaks every old copy the moment it runs: they all still say `SELECT name`.

![Changing a column live, in three deploys: expand adds the new column and writes both while still reading the old; switch reads the new one (still writing both, in case of a rollback); contract, days later, stops writing the old and drops it — so old and new code both work against the schema throughout](../../../images/nh-expand-contract.svg)

Instead, **expand, then contract**, over several deploys:

1. **Expand** (deploy 1): add the new column, `title`, and copy `name` into it. The code writes **both** and still reads `name`. Old code doesn't know `title` exists, and doesn't care.
2. **Switch** (deploy 2): the code reads `title` (and still writes both, in case of a rollback to deploy 1).
3. **Contract** (deploy 3, days later, when nobody will roll back past deploy 2): stop writing `name`, and a migration drops it.

It's [[backend/frameworks/net-http/03-designing-the-api-properly/022-versioning-1|Versioning 1]]' API versioning ("add, don't change; remove only when nobody uses it"), for the database — and Versioning 1 promised this step: its prices-in-kobo migration renamed `price_naira` to `price_kobo` in one go, which was only safe because Mama Put wasn't live yet and the app could be stopped. Done live, it would be three deploys: add `price_kobo` and fill it, write both and read the new one, then drop `price_naira`. [[backend/frameworks/net-http/02-the-core-backend/012-data-with-postgres-2|Data with PostgreSQL 2]]' customer migration was the safe kind already: it added `customer_id` as a nullable column, so old inserts that didn't know about it kept working.

Two more habits, for tables with many rows:

1. **`CREATE INDEX CONCURRENTLY`** for new indexes on big tables, so writes aren't blocked while it builds. It can't run inside a transaction, so the migration runner needs a way to mark such a file — ours has it since [[backend/frameworks/net-http/03-designing-the-api-properly/021-indexes-and-query-plans-2|Indexes and Query Plans 2]]: a first line reading `-- migrate: no-transaction` runs the file's statements one by one, outside a transaction.
2. **A `lock_timeout`** at the top of migrations: `SET lock_timeout = '5s'`. If a migration has to wait for a lock (a long query is holding the table), it fails after 5 seconds instead of queueing behind it while every new query queues behind *it*, freezing the site. A failed migration is retried at a quieter time; a frozen site isn't.

## Step 6: rolling back
<!-- bite: 552c7fc1-5166-495a-871c-681b160a49e7 -->

The new version is out, and the error rate climbs ([[backend/frameworks/net-http/08-production/078-observability-3|Observability 3]]' `ManyServerErrors` fires). Don't debug in production. **Go back first, then find out why.**

Rolling back is a deploy of the previous version:

```bash
ssh you@your.server
tail -n 5 /srv/mama-put-deploys.log            # the last versions that went out
/srv/mama-put/deploy/deploy.sh 9b1e4c7...      # the one before the bad one
```

The same script, the same checks, the same zero-downtime rollout. It works because:

1. **Every version's images are still in the registry**, tagged by commit (step 2). Nothing to rebuild.
2. **The old code works with the new schema**, because of step 5. The migration doesn't need undoing.
3. **The configuration comes back too**: `git checkout` of the old commit brings back its `compose.yaml`, `compose.prod.yaml` and Caddyfile.

What a rollback **can't** undo: data. If the bad version wrote wrong prices into orders, going back stops it writing more, but the rows it wrote are still wrong. That's a data fix, with a careful script, a test on a copy first, and a backup taken just before.

Then, calmly: find the commit in `git log`, look at its trace and logs in [[backend/frameworks/net-http/08-production/076-observability-1|Observability 1]]' tools (every line says its `version`), write the failing test from what happened, fix, and push. The pipeline takes it from there.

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
2. **Pin actions to a commit.** `actions/checkout@v7` follows whatever its owners tag as `v4`. If an action you use is ever taken over, the next run uses the attacker's code with your permissions. Writing `actions/checkout@<full commit sha> # v7` pins it exactly. Dependabot (step 7) still updates pinned actions for you. The examples here use `@v7` so they're easy to read; pin them in your repository.
3. **Never `pull_request_target` with the pull request's code.** Plain `pull_request` runs a stranger's pull request with no secrets and a read-only token, which is safe. `pull_request_target` runs with your secrets, and checking out the pull request's code under it hands your secrets to whoever wrote it. `actions/checkout` refuses to do that from v7 on, unless the step sets `allow-unsafe-pr-checkout: true`. Never set it to get past the error.
4. **Secrets stay on the server.** CI holds one secret that matters, the deploy key, and it can only run `deploy.sh`.
5. **Approvals for production**, at least until you trust the pipeline.
6. **Everything in git.** The workflow, the Dockerfile, the Compose file and the scripts are reviewed like code, because they are code.

## The Go in this lesson
<!-- bite: b6e68776-4083-44ab-8241-142055a5f4b6 -->

There is no new Go API here — the work is SQL deploys and workflow YAML. The commands the pipeline runs are the ones [[backend/frameworks/net-http/08-production/093-ci-and-deployment-1|CI and Deployment 1]] pinned:

1. **`go tool govulncheck ./...`**: run on every push there; step 7 runs it on a schedule too, for holes found in code nobody has touched.
2. **`make test`** ([[backend/frameworks/net-http/04-who-can-do-what/035-testing-1|Testing 1]]): the race-detector suite a fix must grow before it ships again.
3. **The migration files themselves**: plain `.sql` in `migrations/`, applied by `cmd/migrate` — the only "code" this lesson changes by hand.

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
│   └── deploy.sh                  ← from CI and Deployment 2: check, lock, pull, migrate, roll, smoke test, log
├── ops/
│   └── roll.sh                    ← from Scaling Out 1: one named copy at a time, healthy before the next
├── Dockerfile · compose.yaml · compose.prod.yaml   ← from Production Config and Docker 3 and CI and Deployment 2
├── cmd/ · internal/ · proto/ · migrations/   ← the whole system so far
└── Makefile                       ← generate, test, test-integration, proto-check
```

And on the server, outside git: `/srv/mama-put` (a checkout of the deployed commit), `secrets/`, `.env` with `IMAGE_PREFIX`, `/srv/mama-put-deploys.log`, `/srv/backups`, and the restricted deploy key in `authorized_keys`.

## Common mistakes
<!-- bite: 0740aa76-d13c-4dc8-ba7d-28adbe3ed866 -->

1. **Migrations after the new code starts**, or migrations the old code can't live with. Migrate first, expand and contract.
2. **Debugging in production during an incident.** Roll back first; understand after.
3. **Renaming a column in one migration.** Old code breaks the moment it runs — and breaks again on rollback. Three deploys.
4. **Dependencies nobody updates.** Dependabot weekly, `govulncheck` on a schedule, and the pipeline running both.
5. **Actions pinned to a moving tag, and `pull_request_target` with untrusted code.** The pipeline becomes the way in.

## Check your understanding
<!-- bite: b2e496e0-408b-4be5-b6e8-55fbb610780c -->

Try each one before you open the answer.

1. <!-- q: open id="21e495dc" -->
   You need to rename `orders.quantity` to `orders.plates`. Why can't it be one migration, and what are the steps?

   <details><summary>Answer</summary>

   During a deploy, and after any rollback, old code runs against the new schema. Old code says `quantity`, so a rename would break it the moment the migration ran. Instead: add `plates`, copy `quantity` into it, and make the code write both (deploy 1, expand); make the code read `plates` (deploy 2, switch); later, when nobody will roll back past deploy 2, stop writing `quantity` and drop it (deploy 3, contract).

   </details>

2. <!-- q: open id="252752d2" -->
   A deploy has made the error rate jump. What do you do first, and why does that work without undoing the migration it ran?

   <details><summary>Answer</summary>

   Roll back first: run `deploy.sh` with the previous good commit from the deploys log. It works because the old images are still in the registry, tagged by commit, and because every migration is written to be safe for the code before it, so the old version runs happily on the new schema. Then find out why, write the failing test, fix and push.

   </details>

3. <!-- q: mcq id="f16c6fce" -->
   The bad version wrote wrong prices into 40 orders before the rollback. What does the rollback fix?

   - [x] It stops the bad version writing more; the wrong rows are still wrong and need a separate, careful data fix
   - [ ] Everything, including the wrong rows
   - [ ] Nothing: rollbacks only change logs
   - [ ] The schema, by undoing the migration

   <details><summary>Answer</summary>

   A rollback deploys old code; it does not undo data. Correcting the rows is a data fix — a careful script, tested on a copy first, with a backup taken just before.

   </details>

4. <!-- q: open id="e9a4211b" -->
   Why run `govulncheck` on a Monday schedule when CI already runs it on every push?

   <details><summary>Answer</summary>

   A push is when *your* code changes. A newly published vulnerability in a library you haven't touched for months changes nothing in your repo, so no push happens — but the hole is now in your running code. The scheduled run finds it within a week even if nobody commits anything.

   </details>

5. <!-- q: mcq id="02df5a4c" -->
   A workflow uses `actions/checkout@v7` and a `pull_request_target` trigger, with `allow-unsafe-pr-checkout: true` so it can check out the pull request's code. What is wrong with each?

   - [x] `@v7` follows whatever the tag points to tomorrow, and `pull_request_target` runs the stranger's code with your secrets in reach
   - [ ] Nothing: tags are immutable and `pull_request_target` has no secrets
   - [ ] `@v7` is too new, and `pull_request_target` is slow
   - [ ] Both are fine until Dependabot updates them

   <details><summary>Answer</summary>

   Pin actions to a full commit SHA (`actions/checkout@<sha> # v7`) so a moved tag cannot change what runs with your permissions; Dependabot still updates the pin for you. And never check out pull-request code under `pull_request_target`, which runs with secrets — plain `pull_request` runs a stranger's change with no secrets and a read-only token, which is safe.

   </details>

## Practice
<!-- bite: 93fe06fe-b4f1-463b-9975-de4c900f1ced -->

1. Do a rename with expand and contract over three deploys (`orders.quantity` → `orders.plates` is a good one), and roll back once in the middle to prove the old code still works on the new schema.
2. Do a rollback on purpose: deploy a version whose logs say so, then deploy the previous commit, and check the version in the logs changes back.
3. Add `dependabot.yml` and open the first dependency pull request it creates; merge it only through the pipeline.
4. Pin every action in your workflows to a full commit SHA, and confirm Dependabot still proposes updates for the pins.

**Done when** the rename happened in three deploys with a rollback in the middle dropping nothing; rolling back to the previous commit is one command; Dependabot's pull request is green through the pipeline; and every action is pinned by SHA.

## Before moving on
<!-- bite: e0667c26-13d1-4ea6-8790-4b22659bf2c6 -->

Schema changes, rollbacks, fresh dependencies and a pipeline that can't be turned into a door: a deploy is now boring, which is the compliment it wants. One thing is still true, though — everything above runs on **one server**. Three API copies, two gateways and a replica on one machine means one dead disk takes all of them at lunchtime. What would it take to stop being one machine?

**Next:** [[backend/frameworks/net-http/08-production/097-kubernetes-and-terraform-1|Kubernetes and Terraform 1: Servers from Files]]. Terraform for servers, network, firewalls, load balancer and DNS, with a three-node k3s cluster.

## Related
<!-- bite: c0c93666-c6ae-4c7b-889b-715de55ed924 -->

- [[backend/frameworks/net-http/08-production/095-ci-and-deployment-2|Previous: CI and Deployment 2]]
- [[backend/frameworks/net-http/08-production/097-kubernetes-and-terraform-1|Next: Kubernetes and Terraform 1]]
- [[backend/frameworks/express/08-production/095-ci-and-deployment-3|The same lesson in Express]] — expand and contract for a Node monorepo
- [[backend/frameworks/net-http/03-designing-the-api-properly/022-versioning-1|Versioning 1]] — the API-side rule this mirrors

## About this lesson
<!-- bite: e4b1b263-ea88-4f2b-b9b8-4b42c089bb4e -->

- **Not run yet:** brought to the standard on 2026-12-12, code unchanged; the whole-topic quiz, practice and mistakes were split to the three CI parts, and the closing "end of the road" section moved to [[backend/frameworks/net-http/08-production/098-kubernetes-and-terraform-2|Kubernetes and Terraform 2]], where it now closes the subject. Not re-run. Live checks are in `~/.cache/mama-put-build/LIVE-RUNS-TODO.md`.
- **Level:** Advanced. Lesson 96, part 3 of 3 on CI and deployment, in [[backend/frameworks/net-http/index|net/http]]. Covers expand-and-contract migrations with concurrent indexes and lock timeouts, rollback by commit (and what it cannot undo), Dependabot and scheduled vulnerability checks, and keeping the pipeline itself safe (least permissions, pinned actions, no untrusted code under secrets).
- **History:** part 3 of the old lesson *CI and Deployment*, split on 2026-12-10; brought to the standard on 2026-12-12. Earlier parts: [[backend/frameworks/net-http/08-production/093-ci-and-deployment-1|CI and Deployment 1]] and [[backend/frameworks/net-http/08-production/095-ci-and-deployment-2|CI and Deployment 2]].
