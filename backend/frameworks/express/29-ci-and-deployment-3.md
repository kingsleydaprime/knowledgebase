---
id: c5463c40-1ade-48f7-8830-9ab6f78b5108
---

# CI and Deployment 3: Safe Changes, Rollbacks and Upkeep

Part 2 deploys a new version and rolls back if it doesn't come up. But what if the new version renamed a column the old code still reads? Or the health check passes and checkout breaks anyway? So how do you change the database, go back, and keep it all fresh, safely?

## Before you start
<!-- bite: 18be873e-0368-4e58-a3ba-d326c2e318e3 -->

You should have `deploy.sh` deploying and rolling back by itself from [[backend/frameworks/express/29-ci-and-deployment-2|CI and Deployment 2]].

After this lesson you will be able to:

1. Change the database without downtime, with expand and contract.
2. Roll back quickly by hand, and keep rollbacks rare and small.
3. Keep dependencies up to date without drama, and keep the pipeline itself safe.

## What expand and contract is
<!-- bite: e5152706-86fb-4ddd-917c-320270eadc8d -->

**Expand and contract is a way of changing the database in steps, so the old and new versions of the code both work at every moment.** First you add the new thing beside the old, then you move the code over, and only at the end do you take the old thing away.

This is part 3 of 3, and the last lesson of the subject. We change the database safely, roll back by hand, keep dependencies fresh, protect the pipeline, and then look back at the whole road.

## Where we stopped
<!-- bite: b3a357b2-9836-4cbe-8ee6-0a4b8c5e5815 -->

Part 2 made a merge to `main` end with the new version live behind HTTPS, health checked from outside, and an automatic rollback if it isn't ready. That rollback runs the old code, against whatever the migration did to the database.

## Terms used in this lesson
<!-- bite: 44241201-58bf-4b24-b107-0a9326d2e71a -->

1. **Expand and contract**: This is a way of changing the database in steps, so the old and new versions of the code both work at every moment.
2. **Roll forward**: This means fixing a bad change with a new change, instead of trying to undo the old one.
3. **Feature flag**: This is a setting that switches a feature on or off without a deploy.

## Step 1: changing the database without breaking anything
<!-- bite: 925501e8-d67b-49ac-bbab-49c1fb01b481 -->

Look at the deploy again. For a short while, the **old** code is still running while the migration has already changed the database. And if we roll back, the **old** code runs against the **new** database. So every migration must work with both the version before it and the version after.

Most migrations already do: adding a table, adding a column with a default or that can be empty, adding an index. They're invisible to old code.

The dangerous ones rename, remove or change. Say Mama wants `dishes.name` to become `dishes.title`. Doing it in one migration (`ALTER TABLE dishes RENAME COLUMN name TO title`) breaks the old code the moment the migration runs, and breaks a rollback completely.

**Expand and contract** does it in three deploys:

1. **Expand.** A migration adds `title`, copies `name` into it, and the new code writes **both** columns and reads `title`. Old code still works: it only knows `name`, which is still there and still kept up to date.
2. **Move over.** Once every running copy is the new code (and you're sure you won't roll back past it), the next version stops writing `name`.
3. **Contract.** A later migration drops `name`. Nothing reads or writes it by then.

It's lesson 10's rule ("add, don't change; then retire the old thing") applied to the database. It's slower, and it means you never have to choose between "keep the site up" and "change the schema".

## Seeing expand and contract
<!-- bite: 96fcd43e-7425-46ee-9517-4e9ef5edd7b7 -->

Renaming `dishes.name` to `dishes.title` in three deploys, with old and new code both working at every step.

![Deploy 1, expand: the table has name and title, the new code writes both and reads title, and the old code still reads and writes name; deploy 2, move over: the code stops writing name; deploy 3, contract: a migration drops name, which nothing uses any more; at every step every running version finds the columns it needs](../../images/ex-expand-contract.svg)

## Step 1: rolling back data
<!-- bite: 12b0cd6a-e655-46cb-8d03-6287d1bff090 -->

Code goes back easily. Data doesn't.

Code is easy to roll back: run the previous image. Data isn't: if a migration deleted a column, rolling back the code doesn't bring the column back. That's why the rule is **roll forward**: migrations are written so they never need undoing (expand and contract), and if something's wrong, the fix is a new migration, not a "down" migration run in a panic. And take a backup before any migration that removes anything (lesson 28's `pg_dump`, scheduled nightly at least, and tested by restoring).

## Step 2: rolling back
<!-- bite: c96b453a-2b61-48d4-93a9-4ae9fdf5a4f4 -->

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
2. **Feature flags** for risky features: ship the code switched off, then switch it on in config (lesson 28) for staff first, then everyone. Switching it off again is faster than any deploy.

Watch lesson 27's graphs for a few minutes after every deploy: error rate, p95, and `payments_settled_total`. The alerts are there for the things you miss.

## Step 3: keeping dependencies fresh
<!-- bite: 50fe2db6-ea1f-49a8-9f81-c3b2252b1001 -->

Lesson 14's promise. `.github/dependabot.yml`:

```yaml
version: 2
updates:
  - package-ecosystem: npm
    directory: "/"
    schedule: { interval: weekly }
    groups:
      minor-and-patch:
        update-types: ["minor", "patch"]

  - package-ecosystem: docker
    directories: ["/api", "/notifications"]
    schedule: { interval: weekly }

  - package-ecosystem: github-actions
    directory: "/"
    schedule: { interval: weekly }
```

Every week, Dependabot opens pull requests for newer versions: npm packages (small updates grouped into one pull request, so you're not buried), the Node base image in both Dockerfiles, and the Actions in the workflow. Each pull request runs the full CI pipeline, so you can see whether the update breaks anything before you merge it. Security fixes come straight away, not weekly.

A dependency kept up to date a little every week is easy. One left for two years is a project of its own.

## Step 4: keeping the pipeline itself safe
<!-- bite: 6dee6d24-3b1b-483c-9a29-107546ccb78c -->

The pipeline can deploy to production, so it's worth protecting like production ([[devops/05-ci-cd/10-pipeline-security|Pipeline Security]] goes deeper):

1. **Least permissions per job**, as above: read-only by default, `packages: write` only where images are pushed.
2. **Secrets only where needed**: the SSH key in the `production` environment, not in the whole repository.
3. **Pull requests from forks get no secrets.** GitHub's `pull_request` trigger already does this. Never change it to `pull_request_target` for a workflow that runs the pull request's code: that gives strangers' code your secrets.
4. **Pin third-party Actions.** A tag like `@v6` can be moved by its owner; a full commit hash can't. Dependabot will keep hashes up to date for you.
5. **Never print secrets.** GitHub hides known secrets in logs, but `echo $SECRET | base64` slips past. Don't echo them at all.

## Your project so far
<!-- bite: 164771f1-6b8a-42dc-8d1b-a6f9453e382f -->

```text
mama-put/
├── .github/
│   ├── workflows/
│   │   └── ci.yml                   ← check (types, tests on real Postgres/Redis, OpenAPI, audit)
│   │                                  → images (both services, tagged by commit) → deploy (approval, SSH)
│   └── dependabot.yml               ← NEW: npm, Docker base images, Actions, weekly
├── compose.yaml                     ← from lesson 28: builds locally
├── compose.prod.yaml                ← pulls ${IMAGE_TAG} images, no published API port, Caddy on 80/443
├── deploy.sh                        ← pull, up (migrate first), health check, roll back on failure
├── ops/
│   ├── Caddyfile                    ← HTTPS, reverse proxy with readiness checks, compression
│   ├── postgres-init/ · prometheus.yml · alerts.yml
├── .env.example · .dockerignore · package.json · package-lock.json
├── proto/ · contracts/
├── api/                             ← Dockerfile, src/, migrations/, openapi/, tests: 29 lessons of Mama Put
└── notifications/                   ← Dockerfile, src/, migrations/, tests
```

The whole project, as it stands at the end of the subject.

## Common mistakes
<!-- bite: 25c9b558-a259-4c20-8a58-e6b182a16a8f -->

1. **Migrations that break the running version.** Renames and drops in one step. Expand, then contract.
2. **Counting on "down" migrations.** Roll forward; take backups; test restores.
3. **Secrets everywhere.** Whole-repository secrets, `echo`ed in logs, available to pull requests from forks.
4. **Updating dependencies once a year.** Small and weekly, through CI, or never at all, and then all at once in a crisis.
5. **Never practising a rollback.** The first time shouldn't be at 9 p.m. on a Friday.

## Check your understanding
<!-- bite: d3abcfcf-46c1-4b59-aefe-426775970c3d -->

Try each one before you open the answer.

1. <!-- q: open id="ffc71ddd" -->
   During a deploy, which versions of the code run against the new database schema, and what does that mean for migrations?

   <details><summary>Answer</summary>

   Both the old version (still running until it's replaced, or brought back by a rollback) and the new one. So every migration must work for both: add things freely; rename, change or remove only in steps.

   </details>

2. <!-- q: open id="3cd4115d" -->
   How would you rename `dishes.name` to `dishes.title` without breaking anything?

   <details><summary>Answer</summary>

   Expand: add `title`, copy `name` into it, and deploy code that writes both and reads `title`. Once nothing old is running, stop writing `name`. Contract: a later migration drops `name`.

   </details>

3. <!-- q: open id="3b87b40c" -->
   The new version passes its health check, but checkout starts failing. What do you do, and why is it quick?

   <details><summary>Answer</summary>

   Roll back: run `deploy.sh` with the previous commit's tag. It's quick because the old image is still in the registry, tagged by commit, and the deploy script is the same one used every day. Then find and fix the bug with a new change, through CI as usual.

   </details>

4. <!-- q: mcq id="31688dbb" -->
   A migration that dropped a column turns out to be a mistake. What does "roll forward" tell you to do?

   - [x] Fix it with a new migration, using the backup taken before the drop
   - [ ] Run the "down" migration
   - [ ] Deploy the previous image and wait
   - [ ] Delete the migration file

   <details><summary>Answer</summary>

   Write a new migration that fixes it (and restore the data from the backup you took before the drop). Rolling the code back doesn't bring the column back, and a panicked "down" migration is how data gets lost twice.

   </details>

5. <!-- q: mcq id="25a69463" -->
   Why must a workflow that runs a pull request's code never use `pull_request_target`?

   - [x] It gives the pull request's code your secrets
   - [ ] It runs too slowly
   - [ ] It can't run tests
   - [ ] It only works on `main`

   <details><summary>Answer</summary>

   `pull_request_target` runs with your repository's secrets. Running a stranger's code from a fork with it hands them those secrets. Plain `pull_request` gives forks no secrets.

   </details>

6. <!-- q: gap id="8f24f744" answers="week|weekly" -->
   Our `dependabot.yml` asks for update pull requests once a ___, while security fixes come straight away.

   <details><summary>Answer</summary>

   Week.

   </details>

## Practice
<!-- bite: d0b794c1-b54f-4a30-8be8-997fc0cd33ea -->

1. Do a full expand-and-contract rename of a column across three pull requests.
2. Roll back by hand once, on purpose: run `deploy.sh` with the previous tag, then deploy the current one again.
3. Add `dependabot.yml`, and merge the first update it opens after CI passes.

**Done when** the rename went through three deploys with the API answering throughout; you've rolled back by hand once, on purpose; and the first Dependabot update was merged only after CI passed.

## The end of the road, and the start of the next
<!-- bite: 26c9a1c6-7131-4d5a-9ca9-429f7a6816bb -->

Look at where Mama Put API started, in lesson 1: one file, one route, "Mama Put is open!".

It's now a production system. A REST API with one response shape, validation, problem details, pagination, filtering, search, sorting, field selection, two versions side by side, and OpenAPI docs. Accounts with hashed passwords, rotating refresh tokens and a written permission policy. Security headers, CORS, rate limits and safe uploads. Idempotent orders that can't happen twice, and a last plate that goes to exactly one customer. Payments through Paystack, verified webhooks in and signed webhooks out. Background jobs, a cache that stays honest, a live kitchen screen. GraphQL for the phone app, gRPC between services, and an MCP server that lets AI assistants order safely for real people. A second service listening to events through an outbox, calling back with deadlines, retries, circuit breakers and its own identity. Logs, metrics and traces across all of it. Containers, health checks, polite shutdowns, and a pipeline that tests, builds, deploys and rolls back by itself.

None of the ideas in those 29 lessons belong to Express. Validation at the door, rules in services, one error shape, conditional updates for races, idempotency keys, the outbox, deadlines, readiness: they're the same in every framework and every language. Express was just the place we built them first. The other framework subjects build the **same** Mama Put API, in their own style, so you can see which parts are the framework and which parts are simply good backend engineering.

**Next:** [[backend/frameworks/index|All frameworks]]. Pick another framework and build the same Mama Put API again, in its own style.

## Related
<!-- bite: 5520fdc9-ac7e-4b11-a3a3-a4f7f68d262b -->

- [[backend/frameworks/express/index|Express]]: all the lessons of this subject
- [[devops/05-ci-cd/10-pipeline-security|Pipeline Security]]: keeping a pipeline safe, in more depth
- [[backend/frameworks/express/29-ci-and-deployment-2|Previous: CI and Deployment 2]]

## About this lesson
<!-- bite: c510dc25-080f-46a5-a21f-b89cb1d91534 -->

**Level:** Advanced. Lesson 29, part 3 of 3 on CI and deployment, and the last lesson of [[backend/frameworks/express/index|Express]]. Covers expand-and-contract migrations, rolling forward, backups, rolling back by tag, small deploys and feature flags, Dependabot for npm, base images and Actions, and keeping the pipeline itself secure. Split from the single "CI and Deployment" lesson on 2026-12-10.
