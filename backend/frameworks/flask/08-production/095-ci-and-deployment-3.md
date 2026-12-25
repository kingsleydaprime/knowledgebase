---
id: 21678f46-b1ad-4bf8-8769-1dfa3623a67f
---

# CI and Deployment 3: Safe Changes, Rollbacks and Upkeep

**Expand and contract is changing a schema in three moves: first add the new shape while keeping the old (expand), switch readers and writers over (move over), then remove the old shape (contract) — so at every moment, both the old code and the new code work against the database as it is.**

## Before you start
<!-- bite: 9ab560f1-1622-4fdf-bb7c-05022256ea75 -->

You should have the pipeline, images and self-checking deploy from [[backend/frameworks/flask/08-production/094-ci-and-deployment-2|CI and Deployment 2]], and Versioning 1–2's rules from [[backend/frameworks/flask/03-designing-the-api-properly/021-versioning-1|Versioning 1]].

After this lesson you will be able to:

1. Change a schema with expand-and-contract, so old and new code both work at every step — in Python, with both presenter shapes importable during the window.
2. Roll back by hand in one command, and know why data only ever rolls forward.
3. Keep dependencies fresh with Dependabot (uv/pip, Docker bases, Actions) and keep the pipeline itself safe (least privilege, pinned actions, no secrets in logs).

## What expand and contract is
<!-- bite: 3438dc31-052c-4b05-9ddb-61269e16981c -->

Deploys are automated and rollbacks are one command. So what makes a *change* safe to ship and safe to undo — and how do the dependencies underneath it all stay fresh without a human remembering? Expand and contract is Versioning 1's "add, don't change; then retire the old thing" applied to tables, events and configs. Paired with it: **roll forward** — code rolls back by tag, data never rolls back; fixes are new migrations, not down-migrations.

This is part 3 of 3, the last CI lesson. Here: expand-and-contract (the Python shape), manual rollback, Dependabot, and pipeline safety.

## Where we stopped
<!-- bite: 2778585d-4006-4a23-a501-bcb42b90b980 -->

CI and Deployment 2's `deploy.sh` rolls back to the previous image on failure — against the *new* schema. That rollback is only safe if the migration it just ran is compatible with the old code. Nothing so far guarantees that: the next migration that renames or drops a column turns every rollback into a second outage.

## Think of it like this
<!-- bite: f5d11a83-c6b7-4087-8cf6-95a8350a6764 -->

Renaming a street in Mama's market: paint the new name beside the old, tell the drivers both names for a month, then paint over the old. At every moment, everyone can still find the shop.

One-step renames find nobody. Data and code deployed together find everybody — until the day they don't, mid-deploy, with customers watching.

**Where the picture stops working.** Streets don't have two readers running at once. During a rolling deploy, old and new code *do* run side by side against one schema — which is exactly why expand must precede the code that needs it, and contract must wait until the old code is gone everywhere.

## Terms used in this lesson
<!-- bite: 994a94ba-1329-499e-a3df-273e84ee53c6 -->

1. **Expand**: This is the migration that adds the new shape (column, table, event field) while keeping the old fully working.
2. **Contract**: This is the later migration that removes the old shape, once nothing reads or writes it.
3. **Dual-write window**: This is the period where new code writes both shapes (old and new) so either reader finds consistent data.
4. **Roll forward**: This is fixing forward with a new migration/deploy instead of undoing data changes. Code rolls back; data doesn't.

## Step 1: changing the database without breaking anything
<!-- bite: 27d45056-6af2-4a6c-b6e7-45a123f196fd -->

Look at the deploy again. For a short while, the **old** code is still running while the migration has already changed the database. And if we roll back, the **old** code runs against the **new** database. So every migration must work with both the version before it and the version after.

Most migrations already do: adding a table, adding a column with a default or that can be empty, adding an index. They're invisible to old code.

The dangerous ones rename, remove or change. Say Mama wants the `dishes.name` column to be called `title` in the database. Doing it in one migration (`ALTER TABLE dishes RENAME COLUMN name TO title`) breaks the old code the moment the migration runs, and breaks a rollback completely.

**Expand and contract** does it in three deploys:

1. **Expand.** A migration — `033_dish_title_expand.sql`, next in this subject's sequence after [[backend/frameworks/flask/08-production/091-read-replicas-and-partitioning-2|lesson 091]]'s `032` — adds `title`, copies `name` into it, and the new code writes **both** columns and reads `title`. Old code still works: it only knows `name`, which is still there and still kept up to date.
2. **Move over.** Once every running copy is the new code (and you're sure you won't roll back past it), the next version stops writing `name`.
3. **Contract.** A later migration, `034_dish_drop_name.sql`, drops `name`. Nothing reads or writes it by then.

It's Versioning 2's rule ("add, don't change; then retire the old thing") applied to the database. It's slower, and it means you never have to choose between "keep the site up" and "change the schema".

**The Python shape of it**, in this subject's idiom: presenters are functions over row dicts (Versioning 1's choice), so during the window the v1 presenter reads the `name` key and the v2 presenter reads the `title` key, side by side in the same codebase, and the repository's insert/update SQL dual-writes both columns:

```python
def update_dish(conn, dish_id: int, *, name: str, title: str) -> None:
    conn.execute(
        "UPDATE dishes SET name = %s, title = %s WHERE id = %s",
        (name, title, dish_id),
    )
```

Nothing in Python stops a careless edit from reading the contracted column early; what stops it is the sequence (expand ships first, contract ships last, each behind the full CI suite) plus the contract tests pinning both shapes' responses during the window. The discipline is the same; the enforcement is tests and migration order, not the type system. (The API contract itself does not change in this example — the presenters still emit the same fields, so the pin stays **63** and the property-set assertions in API Docs 2's contract test stay green throughout; only the column under them moves.) The same applies to event payloads: both payload versions coexist in `contracts/events.py` during a move-over, exactly as Splitting Out taught.

## Seeing expand and contract
<!-- bite: 6323d1cf-384a-4f53-86d2-2497dc630ab2 -->

Renaming `dishes.name` to `title` in three deploys, with old and new code both working at every step.

![Deploy 1, expand: the table has name and title, the new code writes both and reads title, and the old code still reads and writes name; deploy 2, move over: the code stops writing name; deploy 3, contract: a migration drops name, which nothing uses any more; at every step every running version finds the columns it needs.](../../../images/fl11b-expand-contract.svg)

## Step 1 (continued): rolling back data — you don't
<!-- bite: a8c0d102-c320-408e-835d-b60f6e4e6d55 -->

Code goes back easily. Data doesn't.

Code is easy to roll back: run the previous image. Data isn't: if a migration deleted a column, rolling back the code doesn't bring the column back. That's why the rule is **roll forward**: migrations are written so they never need undoing (expand and contract), and if something's wrong, the fix is a new migration, not a "down" migration run in a panic. And take a backup before any migration that removes anything (Production Config and Docker 3's `pg_dump`, scheduled nightly at least, and tested by restoring — Breaking It on Purpose 2's drill).

## Step 2: rolling back, by hand
<!-- bite: 54352345-ff40-48c3-a97f-c117a991dfc4 -->

When the new version is live and something's wrong (the health check passed, but checkout is failing):

```bash
ssh deploy@api.mamaput.example
cd /srv/mama-put
cat .current-tag              # the bad one
./deploy.sh PREVIOUS_SHA    # the good one (the previous commit's full SHA)
```

Because every image is tagged with its commit id and kept in the registry, "the previous version" is one command away, and it's the same command as a normal deploy. Practise it once on a quiet day, so on a bad day it's boring. (Keep a list of recent good tags: `git log --oneline main` shows them, and the registry has every one.)

Two habits make rollbacks rare and small:

1. **Deploy small changes, often.** A deploy with one change has one thing that can be wrong. A deploy with a month of changes has a hundred.
2. **Feature flags** for risky features: ship the code switched off, then switch it on in config (Production Config and Docker 1's `Settings` — a boolean field like `new_checkout_enabled: bool = False`) for staff first, then everyone. Switching it off again is an env change on the server plus a roll of the copies — faster than any code deploy, and the same in reverse.

Watch Observability 2's graphs for a few minutes after every deploy: error rate, p95, and `payments_settled_total`. The alerts are there for the things you miss.

## Step 3: keeping dependencies fresh — Dependabot for uv
<!-- bite: f91594c6-e7c4-4962-b98a-d44cf199c550 -->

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

The honest caveat, stated: Dependabot's `pip` ecosystem understands `requirements.txt`-style files and `pyproject.toml` dependency lists, and uv resolves through the root `pyproject.toml` + `uv.lock` — the update PRs land, and CI's `uv sync --frozen` is what proves the bumped lock still installs and tests green. If a bump needs a lockfile regeneration beyond Dependabot's edit, CI goes red on the lock check and a human runs `uv lock --upgrade-package <name>` — stated, not hidden, because the alternative (a bot silently rewriting resolves) is worse.

A dependency kept up to date a little every week is easy. One left for two years is a project of its own.

## Step 4: keeping the pipeline itself safe
<!-- bite: 0248572c-d533-4dca-bf49-b508ec0b431a -->

The pipeline can deploy to production, so it's worth protecting like production ([[devops/05-ci-cd/13-pipeline-security|Pipeline Security]] goes deeper):

1. **Least permissions per job**, as above: read-only by default, `packages: write` only where images are pushed.
2. **Secrets only where needed**: the SSH key in the `production` environment, not in the whole repository.
3. **Pull requests from forks get no secrets.** GitHub's `pull_request` trigger already does this. Never change it to `pull_request_target` for a workflow that runs the pull request's code: that gives strangers' code your secrets.
4. **Pin third-party Actions.** A tag like `@v7` can be moved by its owner; a full commit hash can't. Dependabot will keep hashes up to date for you.
5. **Never print secrets.** GitHub hides known secrets in logs, but `echo $SECRET | base64` slips past. Don't echo them at all.

## The Python in this lesson
<!-- bite: eaeb86a3-ea1a-4e28-a517-6a086ec5b1c0 -->

1. **Both presenter shapes importable during a move-over**: v1 reads `name`, v2 reads `title` from the same row dicts; the contract tests pin both responses. Python has no compile-time exhaustiveness here — sequence plus tests carry it, stated in Step 1.
2. **Dual-write in repository SQL**: the update above sets both columns with psycopg parameters during the window, so either reader finds consistent data whichever copy serves the request.
3. **Event payload versions side by side**: both versions coexist in `contracts/events.py` during a move-over, letting producers and consumers straddle a rename exactly as the schema straddles it.
4. **`uv.lock` as the artefact Dependabot moves**: bumps land as lockfile diffs, and CI's `--frozen` sync proves them. The lockfile is committed, reviewed, and text diffs all the way down.
5. **Feature flags as `Settings` booleans**: `new_checkout_enabled: bool = False` read once at start-up per copy — flipping it is a server env change plus a roll, reverting is the same in reverse, no code deploy either way.
6. **Rollback = redeploy an old tag**: `deploy.sh <sha>` is version-agnostic; the registry's permanence (SHA tags) is what makes "previous" a name, not a search.

## Your project so far
<!-- bite: 6f1478ce-a536-4599-97eb-eb0bd7f9ce63 -->

```text
mama-put/
├── .github/
│   ├── dependabot.yml          ← NEW: pip (uv workspace), docker bases, actions — weekly, grouped minor/patch
│   └── workflows/ci.yml        ← gains nothing new here; its protections are the point (pinned actions, least privilege)
├── DECISIONS.md                ← expand/contract is the migration rule; roll forward, never down
└── api/                        ← example through-window state: dual-write repository, both presenters reading
```

Only the new and changed files are shown.

## Common mistakes
<!-- bite: 7b1b278d-93af-4196-9745-469c8e186c92 -->

1. **One-step renames/drops.** Old code breaks the instant the migration lands, and rollback breaks with it. Expand, move over, contract — three deploys.
2. **Down migrations in a panic.** Rolling data back is how you lose the column *and* the rows. Roll forward: new migration, new deploy.
3. **Big-bang deploys.** A month of changes has a month of possible causes. Small, often, with flags for the risky tenth.
4. **Stale dependencies.** Weekly small bumps are chores; yearly ones are projects (and CVEs). Dependabot + CI green-or-red, every week.
5. **Unlocked pipeline permissions.** Read-only default, write only where needed, secrets only in the production environment, actions pinned by hash. The pipeline *is* production access.

## Check your understanding
<!-- bite: d5b3513d-357d-40d5-bf4a-96dfb7fe4d42 -->

Try each one before you open the answer.

1. <!-- q: open id="a8c65d4a" -->
   A migration renames `dishes.name` to `title` in one step, and the deploy's smoke check fails, triggering rollback. Walk the failure.

   <details><summary>Answer</summary>

   The rename lands while old copies still run — their `SELECT name` now errors, so the site breaks before the new code even arrives. Rollback redeploys old images against the renamed schema, which they also can't read. Expand-first (add `title`, dual-write, read new) keeps old code working throughout, and contract waits until nothing reads `name`.

   </details>

2. <!-- q: mcq id="1ed23761" -->
   In this subject's Python shape, what enforces "both presenter shapes during the window" and the contract step's safety?

   - [x] Sequence + tests: v1 and v2 presenters coexist over row dicts, contract tests pin both shapes, and migrations ship expand-first/contract-last behind full CI
   - [ ] The type system refuses reads of the old column
   - [ ] Postgres forbids dropping a read column
   - [ ] uv workspace versioning

   <details><summary>Answer</summary>

   Python has no compile-time exhaustiveness for this. Both presenter functions are importable during the window and the repository dual-writes; CI and the contract tests are the enforcement, stated honestly instead of implied.

   </details>

3. <!-- q: exact id="9fe83705" answer="3" -->
   Expand-and-contract takes how many deploys minimum?

   <details><summary>Answer</summary>

   3 deploys minimum: expand (new code writes both, reads new), move over (stop writing old), contract (drop old). Collapsing expand+contract into one is the one-step rename that breaks rollback.

   </details>

4. <!-- q: open id="01a7712a" -->
   Checkout is failing on the new version but readiness passed. Give the by-hand rollback, and why data isn't rolled back with it.

   <details><summary>Answer</summary>

   `ssh` in, read `.current-tag`, `./deploy.sh <previous-sha>` — the same self-checking script, previous tag. Code rolls back by image; data doesn't roll back at all: the migration that shipped with the bad version already ran, so the fix-forward or the pre-planned expand/contract compatibility is what makes the old code safe against the new schema.

   </details>

5. <!-- q: mcq id="6cb04dd2" -->
   Which pipeline change is safe for fork pull requests?

   - [x] Keeping `pull_request` (no secrets for forks) with least-privilege permissions
   - [ ] Switching to `pull_request_target` so fork PRs get CI secrets
   - [ ] Granting `packages: write` to the check job
   - [ ] Echoing the deploy key into logs for debugging

   <details><summary>Answer</summary>

   Forks get no secrets under `pull_request`; `pull_request_target` would run strangers' code with production secrets attached. Permissions stay read-only except the exact jobs that need more, and secrets are never echoed.

   </details>

## Practice
<!-- bite: 881c1ee0-7bcc-4b0b-ba95-bebb32e5ec33 -->

1. Do one real rename expand-and-contract style (add column → dual-write deploy → move-over deploy → contract deploy), with both presenter shapes and contract tests through the window.
2. Add Dependabot for pip/docker/actions, pin workflow actions by hash, and practise a by-hand rollback on a quiet day.

**Done when** old and new code both serve correctly at every step of the rename (prove it by rolling copies mid-window); a rollback-by-tag completes in one command with the front door serving throughout; Dependabot opens its first grouped weekly PR and CI judges it; and no workflow file grants more than its job needs (audit the YAML by eye).

## Before moving on
<!-- bite: 9c97288f-54c5-4291-962f-8f9dec64247b -->

Changes are safe to ship and safe to undo, dependencies stay fresh by automation, and the pipeline holding the keys is itself least-privilege. The deploy machinery is complete for one server.

Next, the servers themselves become files: Terraform for the network and nodes, a three-node k3s cluster, and Mama Put running on Kubernetes — the same apps, the same probes, the same gateway logic, on infrastructure you can rebuild from a repository.

**Next:** [[backend/frameworks/flask/08-production/096-kubernetes-and-terraform-1|Kubernetes and Terraform 1: Servers from Files]]. Terraform for servers, network, firewalls, load balancer and DNS, with a three-node k3s cluster.

## Related
<!-- bite: 44c7a862-6f36-4ec8-afc0-4d8020304a07 -->

- [[backend/frameworks/flask/08-production/094-ci-and-deployment-2|Previous: CI and Deployment 2]]
- [[backend/frameworks/flask/03-designing-the-api-properly/021-versioning-1|Versioning 1]] — add, don't change, at the schema level too
- [[devops/05-ci-cd/13-pipeline-security|Pipeline Security]] — protecting the thing that can deploy

## About this lesson
<!-- bite: 093960ac-3110-49d2-8409-af4ba59893de -->

- **Not run yet:** written from [[backend/frameworks/express/08-production/095-ci-and-deployment-3|CI and Deployment 3]] in Flask idiom, and not run. Adaptations pinned: expand-and-contract is taught with this subject's honest enforcement story — v1 and v2 **presenter functions** (Versioning 1's choice) read `name` and `title` off the same row dicts during the window while the repository dual-writes in psycopg SQL, with sequence + contract tests carrying what a compiled subject would get from the type system; the example's migrations are numbered `033`/`034` continuing this subject's own sequence after [[backend/frameworks/flask/08-production/091-read-replicas-and-partitioning-2|lesson 091]]'s `032`, and the API fields the presenters emit do not change, so the pin stays **63**; rollbacks are image-tag redeploys of the previous SHA while data only rolls forward (new migrations, pre-tested backups), feature flags are `Settings` booleans flipped by server env + roll; Dependabot covers pip (uv lockfile, grouped minor/patch — with the honest caveat that lock regeneration beyond Dependabot's edit surfaces as a red CI lock check for a human `uv lock` bump), Docker bases for all three apps, and Actions, each PR judged by the full pipeline; pipeline hardening is least-per-job permissions, production-environment-only secrets, fork-PR secret isolation, hash-pinned actions, and never echoing secrets. Live risks queued: Dependabot's uv-workspace handling in the installed configuration, `uv audit` flag spelling, hash-pinning maintenance burden, and contract-test coverage of both presenter shapes during a live window.
- **Level:** Advanced. Part 3 of 3 on CI and deployment, in [[backend/frameworks/flask/index|Flask]]. Covers expand-and-contract schema change (with both presenter shapes through the window), roll-forward data discipline, by-hand rollback to a previous commit tag, feature flags as settings, Dependabot upkeep, and keeping the pipeline itself least-privilege and secret-safe.
