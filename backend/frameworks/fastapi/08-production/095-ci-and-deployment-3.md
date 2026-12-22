---
id: 69728ebe-90ba-4ec7-b751-48ddfa198261
---

# CI and Deployment 3: Safe Changes, Rollbacks and Upkeep

**Expand and contract is changing a schema in three moves: first add the new shape while keeping the old (expand), switch readers and writers over (move over), then remove the old shape (contract) — so at every moment, both the old code and the new code work against the database as it is.**

## Before you start
<!-- bite: 44979c89-1a07-4c13-a6ac-4f2dfb9464a0 -->

You should have the pipeline, images and self-checking deploy from [[backend/frameworks/fastapi/08-production/094-ci-and-deployment-2|CI and Deployment 2]], and Versioning 1–2's rules from [[backend/frameworks/fastapi/03-designing-the-api-properly/021-versioning-1|Versioning 1]].

After this lesson you will be able to:

1. Change a schema with expand-and-contract, so old and new code both work at every step — in Python, with both Pydantic model versions importable during the window.
2. Roll back by hand in one command, and know why data only ever rolls forward.
3. Keep dependencies fresh with Dependabot (uv/pip, Docker bases, Actions) and keep the pipeline itself safe (least privilege, pinned actions, no secrets in logs).

## What expand and contract is
<!-- bite: c5be6eba-4962-4aee-bb6d-9ea71884646d -->

Deploys are automated and rollbacks are one command. So what makes a *change* safe to ship and safe to undo — and how do the dependencies underneath it all stay fresh without a human remembering? Expand and contract is Versioning 1's "add, don't change; then retire the old thing" applied to tables, events and configs. Paired with it: **roll forward** — code rolls back by tag, data never rolls back; fixes are new migrations, not down-migrations.

This is part 3 of 3, the last CI lesson. Here: expand-and-contract (the Python shape), manual rollback, Dependabot, and pipeline safety.

## Where we stopped
<!-- bite: 7dbd5e4e-3edd-4426-bf48-c42dd4bfda03 -->

CI and Deployment 2's `deploy.sh` rolls back to the previous image on failure — against the *new* schema. That rollback is only safe if the migration it just ran is compatible with the old code. Nothing so far guarantees that: the next migration that renames or drops a column turns every rollback into a second outage.

## Think of it like this
<!-- bite: 99361366-b498-44d2-85e6-036bd105c91b -->

Renaming a street in Mama's market: paint the new name beside the old, tell the drivers both names for a month, then paint over the old. At every moment, everyone can still find the shop.

One-step renames find nobody. Data and code deployed together find everybody — until the day they don't, mid-deploy, with customers watching.

**Where the picture stops working.** Streets don't have two readers running at once. During a rolling deploy, old and new code *do* run side by side against one schema — which is exactly why expand must precede the code that needs it, and contract must wait until the old code is gone everywhere.

## Terms used in this lesson
<!-- bite: a27fcffd-323b-43f3-999e-00a34cd94745 -->

1. **Expand**: This is the migration that adds the new shape (column, table, event field) while keeping the old fully working.
2. **Contract**: This is the later migration that removes the old shape, once nothing reads or writes it.
3. **Dual-write window**: This is the period where new code writes both shapes (old and new) so either reader finds consistent data.
4. **Roll forward**: This is fixing forward with a new migration/deploy instead of undoing data changes. Code rolls back; data doesn't.

## Step 1: changing the database without breaking anything
<!-- bite: 51598aa5-3fce-4fa0-843a-c115c721951f -->

Look at the deploy again. For a short while, the **old** code is still running while the migration has already changed the database. And if we roll back, the **old** code runs against the **new** database. So every migration must work with both the version before it and the version after.

Most migrations already do: adding a table, adding a column with a default or that can be empty, adding an index. They're invisible to old code.

The dangerous ones rename, remove or change. Say Mama wants `dishes.name` to become `dishes.title`. Doing it in one migration (`ALTER TABLE dishes RENAME COLUMN name TO title`) breaks the old code the moment the migration runs, and breaks a rollback completely.

**Expand and contract** does it in three deploys:

1. **Expand.** A migration adds `title`, copies `name` into it, and the new code writes **both** columns and reads `title`. Old code still works: it only knows `name`, which is still there and still kept up to date.
2. **Move over.** Once every running copy is the new code (and you're sure you won't roll back past it), the next version stops writing `name`.
3. **Contract.** A later migration drops `name`. Nothing reads or writes it by then.

It's Versioning 2's rule ("add, don't change; then retire the old thing") applied to the database. It's slower, and it means you never have to choose between "keep the site up" and "change the schema".

**The Python shape of it**, stated honestly because it differs from compiled subjects: during the window, both model versions exist as Pydantic models in the codebase at once — the repository maps rows to `DishV1` (reading `name`) and `DishV2` (reading `title`) side by side, and the *compiler-visible version* is importable code, not a type-level guarantee. Nothing in Python stops a careless edit from reading the contracted column early; what stops it is the sequence (expand ships first, contract ships last, each behind the full CI suite) plus Coding 2's contract tests pinning both shapes' responses during the window. The discipline is the same; the enforcement is tests and migration order, not the type system. (The same applies to event payloads: `OrderPaidV1` and `OrderPaidV2` coexist in `contracts/events.py`'s `EVENT_TYPES` during a move-over, exactly as splits-out versioning taught.)

## Seeing expand and contract
<!-- bite: f8e7b7f9-c0b2-49f1-812d-016395b9528e -->

Renaming `dishes.name` to `dishes.title` in three deploys, with old and new code both working at every step.

![Deploy 1, expand: the table has name and title, the new code writes both and reads title, and the old code still reads and writes name; deploy 2, move over: the code stops writing name; deploy 3, contract: a migration drops name, which nothing uses any more; at every step every running version finds the columns it needs](../../../images/fa-expand-contract.svg)

## Step 1 (continued): rolling back data — you don't
<!-- bite: f3109ee5-bb05-454c-9934-7e4efccbc377 -->

Code goes back easily. Data doesn't.

Code is easy to roll back: run the previous image. Data isn't: if a migration deleted a column, rolling back the code doesn't bring the column back. That's why the rule is **roll forward**: migrations are written so they never need undoing (expand and contract), and if something's wrong, the fix is a new migration, not a "down" migration run in a panic. And take a backup before any migration that removes anything (Production Config and Docker 3's `pg_dump`, scheduled nightly at least, and tested by restoring — Breaking It 2's drill).

## Step 2: rolling back, by hand
<!-- bite: f09dbe99-0503-4a6f-8364-de2cdd761fbe -->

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
2. **Feature flags** for risky features: ship the code switched off, then switch it on in config (Production Config 1's `Settings` — a boolean field like `new_checkout_enabled: bool = False`) for staff first, then everyone. Switching it off again is faster than any deploy.

Watch Observability 2's graphs for a few minutes after every deploy: error rate, p95, and `payments_settled_total`. The alerts are there for the things you miss.

## Step 3: keeping dependencies fresh — Dependabot for uv
<!-- bite: 043a90ca-526e-4685-b8e0-fbc455036420 -->

Security 2's promise. `.github/dependabot.yml`:

```yaml
version: 2
updates:
  - package-ecosystem: "pip"
    directory: "/"
    schedule: { interval: weekly }
    groups:
      minor-and-patch:
        update-types: ["minor", "patch"]

  - package-ecosystem: docker
    directories: ["/api", "/notifications", "/gateway"]
    schedule: { interval: weekly }

  - package-ecosystem: github-actions
    directory: "/"
    schedule: { interval: weekly }
```

Every week, Dependabot opens pull requests for newer versions: Python packages (minor/patch grouped into one pull request, so you're not buried; majors arrive individually for review), the Python base image in every Dockerfile, and the Actions in the workflow. Each pull request runs the full CI pipeline, so you can see whether the update breaks anything before you merge it. Security fixes come straight away, not weekly.

The honest caveat, stated: Dependabot's `pip` ecosystem understands `requirements.txt`-style files and `pyproject.toml` dependency lists, and uv workspaces resolve through the root `pyproject.toml` + `uv.lock` — the update PRs land, and CI's `uv sync --frozen` is what proves the bumped lock still installs and tests green. If a bump needs a lockfile regeneration beyond Dependabot's edit, CI goes red on the lock check and a human runs `uv lock --upgrade-package <name>` — stated, not hidden, because the alternative (a bot silently rewriting resolves) is worse.

A dependency kept up to date a little every week is easy. One left for two years is a project of its own.

## Step 4: keeping the pipeline itself safe
<!-- bite: 60ad3006-31ef-4cc8-9bdf-a47f5f1e083e -->

The pipeline can deploy to production, so it's worth protecting like production ([[devops/05-ci-cd/13-pipeline-security|Pipeline Security]] goes deeper):

1. **Least permissions per job**, as above: read-only by default, `packages: write` only where images are pushed.
2. **Secrets only where needed**: the SSH key in the `production` environment, not in the whole repository.
3. **Pull requests from forks get no secrets.** GitHub's `pull_request` trigger already does this. Never change it to `pull_request_target` for a workflow that runs the pull request's code: that gives strangers' code your secrets.
4. **Pin third-party Actions.** A tag like `@v7` can be moved by its owner; a full commit hash can't. Dependabot will keep hashes up to date for you.
5. **Never print secrets.** GitHub hides known secrets in logs, but `echo $SECRET | base64` slips past. Don't echo them at all.

## The Python in this lesson
<!-- bite: 711eadd5-7cf5-4bd9-93cb-d48ed862d963 -->

1. **Both model versions importable during a move-over**: `DishV1` and `DishV2` Pydantic models coexist in the repo through the window; the contract tests pin both responses. Python has no compile-time exhaustiveness here — sequence plus tests carry it, stated in Step 1.
2. **Event payload versions in one dict**: `EVENT_TYPES = {"order.paid": {1: OrderPaidV1, 2: OrderPaidV2}}` lets producers and consumers straddle a rename exactly as the schema straddles it.
3. **`uv.lock` as the artefact Dependabot moves**: bumps land as lockfile diffs, and CI's `--frozen` sync proves them. The lockfile is committed, reviewed, and binary-never (it's text diffs all the way down).
4. **Feature flags as `Settings` booleans**: `new_checkout_enabled: bool = False` read once at start-up per copy — flipping it is a config change + roll, reverting is the same in reverse, no code deploy either way.
5. **Rollback = redeploy an old tag**: `deploy.sh <sha>` is version-agnostic; the registry's permanence (SHA tags) is what makes "previous" a name, not a search.

## Your project so far
<!-- bite: e1015bd2-3bac-4fe7-b302-7b449da1f6a9 -->

```text
mama-put/
├── .github/
│   ├── dependabot.yml          ← NEW: pip (uv workspace), docker bases, actions — weekly, grouped minor/patch
│   └── workflows/ci.yml        ← gains nothing new here; its protections are the point (pinned actions, least privilege)
├── DECISIONS.md                ← expand/contract is the migration rule; roll forward, never down
└── api/                        ← example through-window state: DishV1+DishV2 models, dual-write in the repository
```

Only the new and changed files are shown.

## Common mistakes
<!-- bite: b9e8d0c2-46b9-40ed-87a5-f40e9d9f9d6e -->

1. **One-step renames/drops.** Old code breaks the instant the migration lands, and rollback breaks with it. Expand, move over, contract — three deploys.
2. **Down migrations in a panic.** Rolling data back is how you lose the column *and* the rows. Roll forward: new migration, new deploy.
3. **Big-bang deploys.** A month of changes has a month of possible causes. Small, often, with flags for the risky tenth.
4. **Stale dependencies.** Weekly small bumps are chores; yearly ones are projects (and CVEs). Dependabot + CI green-or-red, every week.
5. **Unlocked pipeline permissions.** Read-only default, write only where needed, secrets only in the production environment, actions pinned by hash. The pipeline *is* production access.

## Check your understanding
<!-- bite: c953d527-b625-4029-b7b7-e25c00b78ae7 -->

Try each one before you open the answer.

1. <!-- q: open id="81ffc944" -->
   A migration renames `dishes.name` to `title` in one step, and the deploy's smoke check fails, triggering rollback. Walk the failure.

   <details><summary>Answer</summary>

   The rename lands while old copies still run — their `SELECT name` now errors, so the site breaks before the new code even arrives. Rollback redeploys old images against the renamed schema, which they also can't read. Expand-first (add `title`, dual-write, read new) keeps old code working throughout, and contract waits until nothing reads `name`.

   </details>

2. <!-- q: mcq id="7ad57fce" -->
   In this subject's Python shape, what enforces "both model versions during the window" and the contract step's safety?

   - [x] Sequence + tests: both Pydantic models exist side by side, contract tests pin both shapes, and migrations ship expand-first/contract-last behind full CI
   - [ ] The type system refuses reads of the old column
   - [ ] Postgres forbids dropping a read column
   - [ ] uv workspace versioning

   <details><summary>Answer</summary>

   Python has no compile-time exhaustiveness for this. The compiler-visible version is importable models on both copies during the window; CI and the contract tests are the enforcement, stated honestly instead of implied.

   </details>

3. <!-- q: exact id="a1533e75" answer="3" -->
   Expand-and-contract takes how many deploys minimum? (Expand, move over can ride the expand deploy's follow-up, contract.)

   <details><summary>Answer</summary>

   3 deploys minimum: expand (new code writes both, reads new), move-over (stop writing old — can be the same release train's next deploy), contract (drop old). Collapsing expand+contract into one is the one-step rename that breaks rollback.

   </details>

4. <!-- q: open id="501b575c" -->
   Checkout is failing on the new version but readiness passed. Give the by-hand rollback, and why data isn't rolled back with it.

   <details><summary>Answer</summary>

   `ssh` in, read `.current-tag`, `./deploy.sh <previous-sha>` — the same self-checking script, previous tag. Code rolls back by image; data doesn't roll back at all: the migration that shipped with the bad version already ran, so the fix-forward or the pre-planned expand/contract compatibility is what makes the old code safe against the new schema.

   </details>

5. <!-- q: mcq id="9391a5e7" -->
   Which pipeline change is safe for fork pull requests?

   - [x] Keeping `pull_request` (no secrets for forks) with least-privilege permissions
   - [ ] Switching to `pull_request_target` so fork PRs get CI secrets
   - [ ] Granting `packages: write` to the check job
   - [ ] Echoing the deploy key into logs for debugging

   <details><summary>Answer</summary>

   Forks get no secrets under `pull_request`; `pull_request_target` would run strangers' code with production secrets attached. Permissions stay read-only except the exact jobs that need more, and secrets are never echoed.

   </details>

## Practice
<!-- bite: dff27120-cb20-4a5c-b3c4-aca6f60bea68 -->

1. Do one real rename expand-and-contract style (add column → dual-write deploy → move-over deploy → contract deploy), with both model versions and contract tests through the window.
2. Add Dependabot for pip/docker/actions, pin workflow actions by hash, and practise a by-hand rollback on a quiet day.

**Done when** old and new code both serve correctly at every step of the rename (prove it by rolling copies mid-window); a rollback-by-tag completes in one command with the front door serving throughout; Dependabot opens its first grouped weekly PR and CI judges it; and no workflow file grants more than its job needs (audit the YAML by eye).

## Before moving on
<!-- bite: 92595ce6-27ca-4098-b3a5-4a611d5ad4bc -->

Changes are safe to ship and safe to undo, dependencies stay fresh by automation, and the pipeline holding the keys is itself least-privilege. The deploy machinery is complete for one server.

Next, the servers themselves become files: Terraform for the network and nodes, a three-node k3s cluster, and Mama Put running on Kubernetes — the same apps, the same probes, the same gateway logic, on infrastructure you can rebuild from a repository.

**Next:** [[backend/frameworks/fastapi/08-production/096-kubernetes-and-terraform-1|Kubernetes and Terraform 1: Servers from Files]]. Terraform for servers, network, firewalls, load balancer and DNS, with a three-node k3s cluster.

## Related
<!-- bite: 9afed115-9b02-4f78-9476-02e2504eeab8 -->

- [[backend/frameworks/fastapi/08-production/094-ci-and-deployment-2|Previous: CI and Deployment 2]]
- [[backend/frameworks/fastapi/03-designing-the-api-properly/021-versioning-1|Versioning 1]] — add, don't change, at the schema level too
- [[devops/05-ci-cd/13-pipeline-security|Pipeline Security]] — protecting the thing that can deploy

## About this lesson
<!-- bite: 66ffdde3-b0e0-4ff9-bbf1-2295be0861c8 -->

- **Not run yet:** written from [[backend/frameworks/express/08-production/095-ci-and-deployment-3|CI and Deployment 3]] in FastAPI/GitHub Actions idiom, and not run. Adaptations pinned: expand-and-contract is taught with this subject's honest enforcement story — both Pydantic model versions (and both event payload versions) coexist importably during the window, with sequence + contract tests carrying what a compiled subject would get from the type system (the Axum 101 point, restated for Python); rollbacks are image-tag redeploys of the previous SHA while data only rolls forward (new migrations, pre-tested backups), feature flags are `Settings` booleans; Dependabot covers pip (uv workspace lockfile, grouped minor/patch — with the honest caveat that lock regeneration beyond Dependabot's edit surfaces as a red CI lock check for a human `uv lock` bump), Docker bases for all three apps, and Actions, each PR judged by the full pipeline; pipeline hardening is least-per-job permissions, production-environment-only secrets, fork-PR secret isolation, hash-pinned actions, and never echoing secrets. Live-check risks: Dependabot's uv-workspace handling in the installed configuration, `uv audit` flag spelling, hash-pinning maintenance burden, and contract-test coverage of both model versions during a live window.
- **Level:** Advanced. Lesson 95, part 3 of 3 on CI and deployment, in [[backend/frameworks/fastapi/index|FastAPI]]. Covers expand-and-contract schema change (with both Pydantic versions through the window), roll-forward data discipline, by-hand rollback to a previous commit tag, feature flags as settings, Dependabot upkeep, and keeping the pipeline itself least-privilege and secret-safe.
