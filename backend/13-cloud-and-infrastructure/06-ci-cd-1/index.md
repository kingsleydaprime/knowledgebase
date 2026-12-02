---
id: 6092af73-69c6-42f5-8a3a-2e71200db377
---

# CI/CD 1: A Pipeline That Checks Every Change

**Continuous integration runs the same checks, the tests against a real database included, on every change before it can merge, and continuous delivery builds the image that will ship from every change that passes; the checks live in one script so they run the same on a laptop and in the pipeline.**

## What CI/CD is
<!-- bite: df862382-ae94-436d-a569-5a0f7386f74d -->

Mama Put's tests pass on the laptop of whoever last ran them. Nobody knows whether they pass on `main` right now, or whether the change in this pull request breaks them. Someone builds the image by hand before each deploy, on whatever was checked out.

**Continuous integration** (CI) means every pull request and every push to `main` runs the checks automatically, on a fresh machine, and a failing check blocks the merge. **Continuous delivery** (CD) means every change that passes is built into the image that would ship, tagged with the commit it came from, ready to deploy. Together they're a **pipeline**.

This lesson writes Mama Put's pipeline as a GitHub Actions workflow whose steps are one script, `ci.sh`, and has the lab run that script against fresh copies of the project: once as it is, once with a bug, and once with a mistake that would silently skip most tests.

## Before you start
<!-- bite: 564358da-2fcd-464a-b53b-57cfab950e8f -->

You should have finished [[backend/13-cloud-and-infrastructure/05-infrastructure-as-code/index|Infrastructure as Code]]. [[devops/05-ci-cd/index|CI/CD]] in the DevOps subject covers GitHub Actions in depth.

After this lesson you will be able to:

1. Say what CI and CD each guarantee.
2. Write a workflow that tests against a real PostgreSQL on every pull request.
3. Keep the checks in one script that runs the same everywhere.
4. Build and tag an image only from changes that passed.

## Where we stopped
<!-- bite: 31681341-04ce-4ad1-8db9-2264dbec4f75 -->

Each lab so far has run checks on the laptop. Today `project/` holds a small piece of Mama Put (`orders.ts` and its test against PostgreSQL), `ci.sh` with every check, and `.github/workflows/ci.yml`. The lab plays the part of the pipeline.

## Think of it like this
<!-- bite: 1d1611af-287b-465b-93ba-bbb92558fc07 -->

Every cook used to taste her own soup and say "it's fine". So Mama Put put a taster at the kitchen door. Every pot that leaves passes the taster first, tasted the same way every time, with a clean spoon. A pot that fails goes back, and the cook is told which test it failed.

Only pots that pass are ladled into the takeaway bowls, each bowl labelled with which pot it came from.

**Where the picture stops working.** The taster only tastes for what she's been told to. A soup with no salt passes if nobody told her to check the salt. A pipeline is as good as its tests.

## Terms used in this lesson
<!-- bite: c21e330b-510a-43a0-a5fe-7be76dd480d2 -->

1. **Continuous integration (CI)**: This is running the checks automatically on every change before it merges.
2. **Continuous delivery (CD)**: This is building a release from every change that passes, ready to deploy. Continuous deployment goes on to deploy it automatically.
3. **Pipeline**: This is the sequence of jobs a change goes through, such as test then build image.
4. **Workflow**: This is a GitHub Actions file that defines a pipeline: when it runs, its jobs and their steps.
5. **Service container**: This is a container a CI job starts beside it, here PostgreSQL, thrown away after the job.
6. **Branch protection**: This is a repository rule that a pull request can't merge until named checks pass.

## Step 1: the checks, in one script
<!-- bite: 4508eae5-ae08-40d1-b317-b555655a704f -->

Create `project/ci.sh`:

```sh
#!/bin/sh
# Every check the pipeline runs, in one script, so it runs the same on a laptop and in CI.
# Expects the PG* variables to point at an empty PostgreSQL.
set -eu
echo "== install"
npm ci --silent
echo "== lint"
# A test left as .only would silently skip every other test.
if grep -n '\.only(' *.test.ts; then echo "remove .only before merging"; exit 1; fi
echo "== tests"
node --test
echo "== all checks passed"
```

The pipeline calls this script instead of listing the steps itself, so "does it pass?" has the same answer on your laptop and in CI, and changing a check is one edit.

**Done when** `project/ci.sh` exists.

## Step 2: the workflow
<!-- bite: af0791a4-7950-4689-b661-f578afc1cd60 -->

Create `project/.github/workflows/ci.yml`:

```yaml
# Runs on every pull request and every push to main. A red check blocks the merge (a branch protection rule).
name: ci
on:
  pull_request:
  push:
    branches: [main]

jobs:
  test:
    runs-on: ubuntu-24.04
    services:
      postgres:                         # a real PostgreSQL for the tests, thrown away after the job
        image: postgres:18-alpine
        env: { POSTGRES_PASSWORD: ci }
        ports: ["5432:5432"]
        options: >-
          --health-cmd "pg_isready -U postgres" --health-interval 2s --health-retries 15
    env: { PGHOST: localhost, PGUSER: postgres, PGPASSWORD: ci, PGDATABASE: postgres }
    steps:
      - uses: actions/checkout@v5
      - uses: actions/setup-node@v5
        with: { node-version: 24, cache: npm }
      - run: sh ci.sh

  image:                                # only after the tests pass, and only for main
    needs: test
    if: github.ref == 'refs/heads/main'
    runs-on: ubuntu-24.04
    permissions: { contents: read, packages: write }
    steps:
      - uses: actions/checkout@v5
      - uses: docker/login-action@v3
        with: { registry: ghcr.io, username: "${{ github.actor }}", password: "${{ secrets.GITHUB_TOKEN }}" }
      - run: |
          image=ghcr.io/${{ github.repository }}/api:${{ github.sha }}
          docker build -t "$image" app
          docker push "$image"
```

1. **`services.postgres`** gives the job a real PostgreSQL, like the labs' `with-postgres.sh`. Tests that use a fake database miss whatever the fake gets wrong.
2. **The `image` job** runs only after `test` passes (`needs`), and only on `main`.
3. **The image tag is the commit hash**, so every image says exactly which code it holds, and an image is never overwritten by a later one with the same name.
4. **`GITHUB_TOKEN`** is created for each run and expires with it; no long-lived password is stored.

**Done when** the workflow exists.

## Step 3: a clean push
<!-- bite: 1c93bead-24f0-47dd-824c-c796d6fb0872 -->

Run `ci.sh` on a fresh copy of the project, against an empty PostgreSQL.

<details><summary>What you should see</summary>

Exit code 0, ending "all checks passed". In GitHub this shows as a green check on the pull request.

</details>

![The pipeline: on a pull request, install, lint and test against a PostgreSQL service; on main, after the tests pass, build the image and push it tagged with the commit](../../images/bk-pipeline.svg)

**Done when** the clean copy passed.

## Step 4: a bug
<!-- bite: 4ba1a3ec-fc3d-4ba8-abea-4c0a93f15ded -->

Change `portions < 1` to `portions < 0` in `orders.ts` and run `ci.sh` again.

<details><summary>What you should see</summary>

A non-zero exit, and the output names the failing test, "zero portions is refused". With branch protection on, the pull request can't merge, and its author sees which test broke without asking anyone.

</details>

**Done when** the pipeline failed on the bug.

## Step 5: a test left as `.only`
<!-- bite: 0029c1c2-d6a6-465b-b014-e40dec88f859 -->

Change one test to `test.only` and run `ci.sh`.

<details><summary>What you should see</summary>

A non-zero exit before the tests even run, at the lint step. Some test runners skip every test except the `.only` one when asked to, and a pipeline that runs one test out of hundreds is green and useless. A cheap check for a known mistake is worth a line in `ci.sh`.

</details>

**Lab:** these files are in `labs/typescript/` beside this lesson. From the vault root, `python3 labs/run.py ci-cd-1/typescript` runs `ci.sh` on copies of the project against a throwaway PostgreSQL, runs the checks, and checks this page still shows the same code.

**Done when** the `.only` was caught.

## Step 6: your turn
<!-- bite: 51b01b09-7751-4baa-8052-0f18c00e26cd -->

On your own, without the lab: Mama Put's pipeline takes 9 minutes, and developers have started pushing without waiting for it. Write down four changes that would make it faster, without removing any check.

<details><summary>What you should see</summary>

Cache dependencies between runs (`cache: npm` in `setup-node`, which this workflow already does, and the build cache for images, such as `docker/build-push-action` with `cache-from: type=gha`). Run independent jobs at the same time instead of one after another: lint, unit tests and integration tests as separate jobs. Split slow test suites across several machines (a matrix or sharding). Use the multi-stage Dockerfile from Containers 1, so a code change rebuilds only the last layers. Then measure which step is slowest before guessing; it's often installing dependencies or starting services. A pipeline under about 5 minutes is one people wait for.

</details>

**Done when** you have four changes.

## Check your understanding
<!-- bite: 60a232af-f3d0-4d05-903f-ea9e676bce95 -->

Try each one before you open the answer.

1. <!-- q: mcq id="3212fba0" -->
   What does CI guarantee that running the tests on your laptop doesn't?

   - [ ] that the code has no bugs
   - [x] that every change was checked the same way, on a fresh machine, before it merged
   - [ ] that the code is deployed
   - [ ] faster tests

   <details><summary>Answer</summary>

   A laptop has leftovers: installed tools, local files, an old database. CI starts clean every time and blocks merges that fail.

   </details>

2. <!-- q: mcq id="34e723fe" -->
   Why tag the image with the commit hash instead of `latest`?

   - [ ] `latest` is not allowed by registries
   - [x] each image then names exactly the code it holds, and a later build never overwrites an earlier one
   - [ ] hashes are shorter
   - [ ] to make builds faster

   <details><summary>Answer</summary>

   `latest` changes under you: two servers pulling `latest` an hour apart can run different code. A commit tag makes every deploy and rollback exact.

   </details>

3. <!-- q: exact id="8b73dafb" answer="1" -->
   This lesson's workflow has two jobs, `test` and `image`. On a pull request, how many of them run?

   <details><summary>Answer</summary>

   1. `image` has `if: github.ref == 'refs/heads/main'`, so on a pull request only `test` runs. Images are built only from code that has merged.

   </details>

4. <!-- q: mcq id="3b7b9218" -->
   Why do the tests run against a real PostgreSQL service instead of a mocked database?

   - [ ] mocks are slower
   - [x] a mock can't catch what only the real database does: constraints, SQL errors, transactions, types
   - [ ] GitHub requires it
   - [ ] to test PostgreSQL itself

   <details><summary>Answer</summary>

   The bugs that reach production are often in the SQL or in assumptions about the database. Testing against the real thing catches them.

   </details>

5. <!-- q: open id="66e17bab" -->
   A teammate adds `continue-on-error: true` to the test step "because a flaky test keeps failing the build". Explain what this does to the pipeline, and what to do about the flaky test instead.

   <details><summary>Answer</summary>

   The test step can now fail and the job still passes, so the pipeline stops checking anything: real failures turn green along with the flaky one, and broken code merges. Fix the flaky test instead: find why it's flaky (timing, test order, shared data, a race), mark that one test as skipped with an issue to fix it if it can't be fixed today, and keep the step blocking. A pipeline people don't trust gets ignored; one that's quietly not checking is worse.

   </details>

## Before moving on
<!-- bite: 713857bd-468b-4b5d-b1ff-752c3aa0e76e -->

The pipeline produces a tested image for every change. Deploying it is where things still break, and the most dangerous part of a deploy is usually not the code but the database: the new code expects a column the old code is still using. [[backend/13-cloud-and-infrastructure/07-ci-cd-2/index|CI/CD 2]] renames a column while both versions are running.

## Related
<!-- bite: 4a695bdd-880f-4ebb-abcd-d44e209e449c -->

- [[devops/05-ci-cd/index|CI/CD]]: GitHub Actions in depth, in the DevOps subject.
- [[backend/13-cloud-and-infrastructure/01-containers-1/index|Containers 1]]: the image the pipeline builds.
- [[backend/15-testing-and-hardening/02-testing-a-backend/index|Testing a Backend]]: what the tests themselves should cover.

## About this lesson
<!-- bite: 3c18c6ce-58ca-4509-9a59-9586fe2f99ca -->

- **Not run yet:** the lab hasn't been run, so the outputs and numbers here are what it should print, not what it printed. Listed in labs/README.md, "Labs not run yet".
- **Level:** intermediate. Part 1 of 2 on CI/CD, backend section 13.
- **Checked (once run):** the lab copies `project/` to temporary folders and runs `ci.sh` in each against a throwaway PostgreSQL, and asserts: the project as it is exits 0; with `portions < 0`, it exits non-zero and the output names "zero portions is refused"; with a `test.only`, it exits non-zero before the tests start. The workflow itself isn't run by the lab: it runs when the project is pushed to GitHub. Step 6 is the learner's own and isn't in the lab.
