---
id: cdb5f285-6ab4-4828-837f-3e1af3c0bd9a
---

# CI and Deployment 3: Safe Changes, Rollbacks and Upkeep

**Expand and contract is a way of changing the database in steps, so the old and new versions of the code both work at every moment.**

## Before you start
<!-- bite: 4f03c731-f361-47e0-9643-3d8578d57da0 -->

You should have `deploy.sh` deploying and rolling back by itself from [[backend/frameworks/axum/08-production/101-ci-and-deployment-2|CI and Deployment 2]].

After this lesson you will be able to:

1. Change the database without downtime, with expand and contract.
2. Roll back quickly by hand, and keep rollbacks rare and small.
3. Keep dependencies up to date without drama, and keep the pipeline itself safe.

## What expand and contract is
<!-- bite: f7a2eb37-b16c-4697-973b-81aa3ad5b8b5 -->

Part 2 deploys a new version and rolls back if it doesn't come up. But what if the new version renamed a column the old code still reads? Or the health check passes and checkout breaks anyway? So how do you change the database, go back, and keep it all fresh, safely? First you add the new thing beside the old, then you move the code over, and only at the end do you take the old thing away.

This is part 3 of 3. We change the database safely, roll back by hand, keep dependencies fresh, and protect the pipeline. (The end-of-the-subject look back lives in [[backend/frameworks/axum/08-production/104-kubernetes-and-terraform-2|Kubernetes and Terraform 2]], where this subject actually ends.)

## Where we stopped
<!-- bite: f17cdd7f-dc18-4e2c-a700-911aafac42d6 -->

Part 2 made a merge to `main` end with the new version live behind HTTPS, health checked from outside, and an automatic rollback if it isn't ready. That rollback runs the old code, against whatever the migration did to the database.

## Terms used in this lesson
<!-- bite: c174d435-87ed-47a4-9d68-f04a9452da8f -->

1. **Expand and contract**: This is a way of changing the database in steps, so the old and new versions of the code both work at every moment.
2. **Roll forward**: This means fixing a bad change with a new change, instead of trying to undo the old one.
3. **Feature flag**: This is a setting that switches a feature on or off without a deploy.

## Step 1: changing the database without breaking anything
<!-- bite: bd1e63ab-bfae-4f2f-b121-52c984eee44c -->

Look at the deploy again. For a short while, the **old** code is still running while the migration has already changed the database. And if we roll back, the **old** code runs against the **new** database. So every migration must work with both the version before it and the version after.

Most migrations already do: adding a table, adding a column with a default or that can be empty, adding an index. They're invisible to old code.

The dangerous ones rename, remove or change. Say Mama wants `dishes.name` to become `dishes.title`. Doing it in one migration (`ALTER TABLE dishes RENAME COLUMN name TO title`) breaks the old code the moment the migration runs — and sqlx's checked queries make it worse in a useful way: the old copy's queries were checked at compile time against the old schema, so they still compile, and then fail at runtime against the renamed column. A rollback is broken completely.

**Expand and contract** does it in three deploys:

1. **Expand.** A migration adds `title`, copies `name` into it, and the new code writes **both** columns and reads `title`. Old code still works: it only knows `name`, which is still there and still kept up to date — and sqlx's compile-time checks pass for both copies, because both columns exist.
2. **Move over.** Once every running copy is the new code (and you're sure you won't roll back past it), the next version stops writing `name`.
3. **Contract.** A later migration drops `name`. Nothing reads or writes it by then — and the checked queries in the code that remains compile against the post-contract schema, which is how the compiler tells you the move-over really finished.

It's [[backend/frameworks/axum/03-designing-the-api-properly/026-versioning-2|Versioning 2]]' rule ("add, don't change; then retire the old thing") applied to the database. It's slower, and it means you never have to choose between "keep the site up" and "change the schema".

## Seeing expand and contract
<!-- bite: 2bea4fb0-592a-4357-b2aa-5b655d399daa -->

Renaming `dishes.name` to `dishes.title` in three deploys, with old and new code both working at every step.

![Deploy 1, expand: the table has name and title, the new code writes both and reads title, and the old code still reads and writes name; deploy 2, move over: the code stops writing name; deploy 3, contract: a migration drops name, which nothing uses any more; at every step every running version finds the columns it needs](../../../images/ax-expand-contract.svg)

## Step 1: rolling back data
<!-- bite: 448bec57-1a48-47bc-a206-d9f7c8d2843f -->

Code goes back easily. Data doesn't.

Code is easy to roll back: run the previous image. Data isn't: if a migration deleted a column, rolling back the code doesn't bring the column back. That's why the rule is **roll forward**: migrations are written so they never need undoing (expand and contract), and if something's wrong, the fix is a new migration, not a "down" migration run in a panic. And take a backup before any migration that removes anything ([[backend/frameworks/axum/08-production/094-production-config-and-docker-3|Production Config and Docker 3]]' `pg_dump`, scheduled nightly at least, and tested by restoring — Breaking It on Purpose 2's restore check).

## Step 2: rolling back
<!-- bite: 3c73f924-c4cc-4c8b-a2f8-ba84200c33e1 -->

When the new version is live and something's wrong (the health check passed, but checkout is failing):

```bash
ssh deploy@api.mamaput.example
cd /srv/mama-put
cat .current-tag              # the bad one
./deploy.sh <previous-sha>    # the good one
```

Because every image is tagged with its commit id and kept in the registry, "the previous version" is one command away, and it's the same command as a normal deploy. Practise it once on a quiet day, so on a bad day it's boring. (Keep a list of recent good tags: `git log --oneline main` shows them, and the registry has every one.)

Two habits make rollbacks rare and small:

1. **Deploy small changes, often.** A deploy with one change has one thing that can be wrong. A deploy with a month of changes has a hundred.
2. **Feature flags** for risky features: ship the code switched off, then switch it on in config ([[backend/frameworks/axum/08-production/092-production-config-and-docker-1|Production Config and Docker 1]]) for staff first, then everyone. Switching it off again is faster than any deploy.

Watch Observability 3's graphs for a few minutes after every deploy: error rate, p95, and `mamaput_payments_settled_total`. The alerts are there for the things you miss.

## Step 3: keeping dependencies fresh
<!-- bite: 0611f0a5-3b36-4f90-a1b1-186f4ae3a608 -->

Security 2's promise. `.github/dependabot.yml`:

```yaml
version: 2
updates:
  - package-ecosystem: cargo
    directory: "/"
    schedule: { interval: weekly }
    groups:
      minor-and-patch:
        update-types: ["minor", "patch"]

  - package-ecosystem: docker
    directory: "/"
    schedule: { interval: weekly }

  - package-ecosystem: github-actions
    directory: "/"
    schedule: { interval: weekly }
```

Every week, Dependabot opens pull requests for newer versions: crates (small updates grouped into one pull request, so you're not buried), the Rust base image in the Dockerfile, and the Actions in the workflow. Each pull request runs the full CI pipeline — formatting, Clippy, the query-cache check, and every test — so you can see whether the update breaks anything before you merge it. Security fixes come straight away, not weekly: Dependabot opens those the moment a crate is flagged, and `cargo audit` in the check job says the same thing from the other side.

A dependency kept up to date a little every week is easy. One left for two years is a project of its own.

## Step 4: keeping the pipeline itself safe
<!-- bite: c6ec8da4-bda8-4762-9c02-86dd41a28c63 -->

The pipeline can deploy to production, so it's worth protecting like production ([[devops/05-ci-cd/13-pipeline-security|Pipeline Security]] goes deeper):

1. **Least permissions per job**, as in CI and Deployment 1: read-only by default, `packages: write` only where images are pushed.
2. **Secrets only where needed**: the SSH key in the `production` environment, not in the whole repository.
3. **Pull requests from forks get no secrets.** GitHub's `pull_request` trigger already does this. Never change it to `pull_request_target` for a workflow that runs the pull request's code: that gives strangers' code your secrets.
4. **Pin third-party Actions.** A tag like `@v4` can be moved by its owner; a full commit hash can't. Dependabot will keep hashes up to date for you.
5. **Never print secrets.** GitHub hides known secrets in logs, but `echo $SECRET | base64` slips past. Don't echo them at all.

## Your project so far
<!-- bite: 7eab8d96-83c8-4040-9952-2ed838617b10 -->

```text
mama-put/
├── .github/
│   ├── workflows/
│   │   └── ci.yml                   ← check (fmt, clippy, query cache, audit) → test → images (four, tagged by commit) → deploy (approval, SSH)
│   └── dependabot.yml               ← NEW: cargo, Docker base image, Actions, weekly
├── compose.yaml · compose.prod.yaml ← builds locally; pulls ${IMAGE_TAG} in production, Caddy on 80/443
├── deploy.sh                          ← pull, migrate, roll one copy at a time, health check, roll back on failure
├── deploy/                              ← postgres-init, prometheus configs, alerts, Caddyfile
├── gateway/ · contracts/ · telemetry/ · notifications/
└── src/                                 ← the API: 90 lessons of Mama Put, in one workspace
```

Only the new and changed files are shown.

## Common mistakes
<!-- bite: 667ac018-1eb0-4c8b-bb66-f289fbef7b4f -->

1. **Migrations that break the running version.** Renames and drops in one step. Expand, then contract.
2. **Counting on "down" migrations.** Roll forward; take backups; test restores.
3. **Secrets everywhere.** Whole-repository secrets, `echo`ed in logs, available to pull requests from forks.
4. **Updating dependencies once a year.** Small and weekly, through CI, or never at all, and then all at once in a crisis.
5. **Never practising a rollback.** The first time shouldn't be at 9 p.m. on a Friday.

## Check your understanding
<!-- bite: 718bcb4b-8dbf-49af-9970-0fe953db816d -->

Try each one before you open the answer.

1. <!-- q: open id="b10cf6d4" -->
   During a deploy, which versions of the code run against the new database schema, and what does that mean for migrations?

   <details><summary>Answer</summary>

   Both the old version (still running until it's replaced, or brought back by a rollback) and the new one. So every migration must work for both: add things freely; rename, change or remove only in steps.

   </details>

2. <!-- q: open id="4cced9d7" -->
   How would you rename `dishes.name` to `dishes.title` without breaking anything?

   <details><summary>Answer</summary>

   Expand: add `title`, copy `name` into it, and deploy code that writes both and reads `title`. Once nothing old is running, stop writing `name`. Contract: a later migration drops `name`.

   </details>

3. <!-- q: open id="fa983c4c" -->
   The new version passes its health check, but checkout starts failing. What do you do, and why is it quick?

   <details><summary>Answer</summary>

   Roll back: run `deploy.sh` with the previous commit's tag. It's quick because the old image is still in the registry, tagged by commit, and the deploy script is the same one used every day. Then find and fix the bug with a new change, through CI as usual.

   </details>

4. <!-- q: mcq id="fedb201e" -->
   A migration that dropped a column turns out to be a mistake. What does "roll forward" tell you to do?

   - [x] Fix it with a new migration, using the backup taken before the drop
   - [ ] Run the "down" migration
   - [ ] Deploy the previous image and wait
   - [ ] Delete the migration file

   <details><summary>Answer</summary>

   Write a new migration that fixes it (and restore the data from the backup you took before the drop). Rolling the code back doesn't bring the column back, and a panicked "down" migration is how data gets lost twice.

   </details>

5. <!-- q: mcq id="42c971e4" -->
   Why must a workflow that runs a pull request's code never use `pull_request_target`?

   - [x] It gives the pull request's code your secrets
   - [ ] It runs too slowly
   - [ ] It can't run tests
   - [ ] It only works on `main`

   <details><summary>Answer</summary>

   `pull_request_target` runs with your repository's secrets. Running a stranger's code from a fork with it hands them those secrets. Plain `pull_request` gives forks no secrets.

   </details>

6. <!-- q: gap id="5cdc4c2a" answers="week|weekly" -->
   Our `dependabot.yml` asks for update pull requests once a ___, while security fixes come straight away.

   <details><summary>Answer</summary>

   Week.

   </details>

## Practice
<!-- bite: 7985927a-fd65-466d-9ad3-6279cd3c7bd3 -->

1. Do a full expand-and-contract rename of a column across three pull requests.
2. Roll back by hand once, on purpose: run `deploy.sh` with the previous tag, then deploy the current one again.
3. Add `dependabot.yml`, and merge the first update it opens after CI passes.

**Done when** the rename went through three deploys with the API answering throughout; you've rolled back by hand once, on purpose; and the first Dependabot update was merged only after CI passed.

## Before moving on
<!-- bite: e0a0dc12-1daa-4302-9b5a-21341116cffe -->

Database changes are now safe to deploy (expand, move over, contract), mistakes roll forward, any tag can be rolled back to, dependencies stay fresh, and the pipeline itself is locked down.

One limit is left, and CI and Deployment 2 named it: everything runs on one server. Three copies protect you from a crashed process and from deploys, not from losing the machine. What does it take to run Mama Put on several servers, and to create those servers from files instead of by hand?

**Next:** [[backend/frameworks/axum/08-production/103-kubernetes-and-terraform-1|Kubernetes and Terraform 1: Servers from Files]]. Terraform for the servers, network, firewalls, load balancer and DNS, and a three-node k3s cluster started as they boot.

## Related
<!-- bite: d9661c35-53bb-4efe-acee-2ff74897924f -->

- [[backend/frameworks/axum/index|Axum]]: all the lessons of this subject
- [[devops/05-ci-cd/13-pipeline-security|Pipeline Security]]: keeping a pipeline safe, in more depth
- [[backend/frameworks/axum/08-production/101-ci-and-deployment-2|Previous: CI and Deployment 2]]

## About this lesson
<!-- bite: 107bce67-71e5-4e9d-bf20-b21ef8773efa -->

- **Not run yet:** written from the [[backend/frameworks/express/08-production/095-ci-and-deployment-3|Express version]] in Rust on 2026-12-13, adapted to Axum's real state after [[backend/frameworks/axum/08-production/101-ci-and-deployment-2|CI and Deployment 2]] (sqlx's compile-time query checks make expand-and-contract *visible* in the compiler: both copies compile while both columns exist, and the contract step fails the build until the old column stops being read; Dependabot tracks `cargo`, the Docker base image and Actions, with `cargo audit` on the check side; no end-of-subject section here — it lives in Kubernetes and Terraform 2, this subject's last lesson), without running the code. Listed in the live-runs checks for this batch.
- **Level:** Advanced. Lesson 102, part 3 of 3 on CI and deployment, in [[backend/frameworks/axum/index|Axum]]. Covers expand-and-contract migrations, rolling forward, backups, rolling back by tag, small deploys and feature flags, Dependabot for crates, base images and Actions, and keeping the pipeline itself secure. Written against GitHub Actions and sqlx 0.9; not run yet.
