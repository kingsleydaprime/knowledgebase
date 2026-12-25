---
id: 18eef2a6-632f-4267-87c2-a647b46ea57c
---

# Branching Strategies 1: GitHub Flow, Forks and Branch Names

**A branching strategy is the set of rules a team agrees on for how branches are made, named and merged.**

## Before you start
<!-- bite: be19c5d1-8382-4773-8ca3-01ba28197bb2 -->

You need [[git/18-conventions-and-hygiene-2|Conventions and Hygiene 2]] done: Conventional Commits messages and only `main` left as a branch.

After this lesson you will be able to:

- pick a branching strategy for a project and write it down;
- name, push, merge and delete a branch the way that strategy says;
- contribute to a repository you can't push to, through a fork.

## What a branching strategy is
<!-- bite: a82a4b61-a324-4fb9-8903-3b1240ebe61f -->

Without agreed rules, some people commit straight to `main`, others branch for every keystroke, pull requests sit unreviewed for days, and nobody can say whether `main` is safe to serve at any given moment. A branching strategy is the social contract that ends that: written once, known by everyone, never negotiated again.

## Think of it like this
<!-- bite: 66ce4a7a-73bf-499c-b98a-41f5f124603a -->

It is like a school timetable: everyone knows where to be and when, so classes do not clash. A new teacher reads the timetable instead of negotiating where to be every morning.

**Where the analogy stops working.** A timetable only says who is where; a strategy also decides what may enter `main`, how it gets reviewed, and how a release is cut from it.

## Where we stopped
<!-- bite: 59a36a5c-02bb-415f-84a6-99f3fb3084b3 -->

`mama-put-menu` has a tidy `main`, tags `v0.1.0` and `v0.2.0`, and a shared copy that both you and Ada push to. There's no written rule for how changes reach `main`.

## Terms used in branching strategies
<!-- bite: 3d94f7ed-4915-4182-8b21-01931aabeb63 -->

1. **Branching strategy**: The team's agreed rules for how branches are made, named and merged. It settles how work reaches the main version.
2. **Deployable**: Safe to put in front of users right now. A deployable `main` means the menu it holds is the one you would serve.
3. **GitHub Flow**: The strategy of one always-deployable `main`, with short feature branches opened as pull requests, checked, merged and deleted.

## GitHub flow — simple, continuous deployment
<!-- bite: 1cceca71-ce06-4b2c-9eb9-121613273cbb -->

The most practical strategy for most teams. One rule: `main` is always deployable.

```text
main ─────────────────────────────────────────→ (protected, always deployable)
      │             │              │
      └─ feat/a     └─ fix/b       └─ feat/c
         │               │              │
         ├─ commits       ├─ commit      ├─ commits
         └─ PR → CI → review → squash merge
```

## GitHub flow — simple, continuous deployment: the workflow
<!-- bite: cf13d706-1001-42fc-a75a-6d426acc0f68 -->

The workflow starts with work on a branch: begin from the latest `main`, commit in small steps, and keep up with `main`.

```bash
# 1. Always start from latest main
git checkout main && git pull
git checkout -b feature/user-auth

# 2. Work in small, frequent commits
git add -p
git commit -m "feat(auth): add JWT token generation"
git commit -m "feat(auth): add token validation middleware"
git commit -m "test(auth): add unit tests for JWT service"

# 3. Keep branch up to date with main (daily, or before opening PR)
git fetch origin
git rebase origin/main
```

## GitHub flow — simple, continuous deployment: shipping the branch
<!-- bite: 171441e7-bdff-431f-893a-9e18797b99e0 -->

Then the branch ships: push it, open a pull request, merge it, and delete it.

```bash
# 4. Push and open PR
git push -u origin feature/user-auth
# Open PR on GitHub

# 5. After approval and CI green: squash merge via GitHub UI
# This collapses all feature commits into one clean commit on main

# 6. Delete branch
git branch -d feature/user-auth
git push origin --delete feature/user-auth
```

## GitHub flow — simple, continuous deployment: merge strategies
<!-- bite: f132c724-4514-48c8-932b-6eb8ec9e08ea -->

When a pull request is ready, GitHub offers three merge strategies:

- **Squash and merge** — All feature commits collapse into one commit on main. Clean history. Good for most teams.
- **Rebase and merge** — Feature commits are replayed onto main linearly. Preserves individual commits. Good when commits are already clean.
- **Create a merge commit** — Standard merge, preserves branch in history. Use with `--no-ff` if you want to see branches in git log.

**Best for:** Small to medium teams, continuous deployment, web services, any team that ships multiple times per day.

## Forking workflow (Open source)
<!-- bite: db1f3ad4-2cb6-430f-9ce7-6060fe0cd801 -->

Used when contributors don't have write access to the main repository.

```text
Upstream (org/project)  ← PR from fork
         │
         └─ Fork (contributor/project)
                  │
                  └─ feature branch → PR → upstream
```

## Forking workflow (Open source): setting up the fork
<!-- bite: bab81ccd-ad87-4785-bf7a-01745f2aa0c7 -->

First you set up the fork once: fork it, clone it, and point a second remote at the original.

```bash
# 1. Fork the repo on GitHub

# 2. Clone your fork
git clone https://github.com/you/project.git
cd project

# 3. Add upstream remote
git remote add upstream https://github.com/org/project.git
git remote -v
# origin   https://github.com/you/project.git (your fork)
# upstream https://github.com/org/project.git (original)
```

## Forking workflow (Open source): contributing a change
<!-- bite: cb6bb358-d3ce-4e85-b6e6-bd299bd8317f -->

Then every contribution follows the same steps: branch from upstream, commit, stay up to date, and open a pull request.

```bash
# 4. Always branch from latest upstream
git fetch upstream
git checkout -b feature/my-contribution upstream/main

# 5. Work and commit
git commit -m "feat: add awesome feature"

# 6. Keep up to date with upstream during development
git fetch upstream
git rebase upstream/main

# 7. Push to your fork and open PR to upstream
git push -u origin feature/my-contribution
# Open PR: your fork → upstream repo
```

## Branch naming — complete convention
<!-- bite: eb3ee900-658b-426d-b305-5475e2910a75 -->

Every branch name follows one format: a type, an optional ticket id, then a short description.

```text
# Format
<type>/<optional-ticket-id>-<short-description>

# Feature work
feature/user-authentication
feature/PROJ-142-payment-integration
feature/add-dark-mode

# Bug fixes
fix/login-safari-bug
fix/PROJ-89-null-pointer-checkout
bugfix/cart-total-calculation

# Hotfixes (urgent production bugs)
hotfix/critical-xss-vulnerability
hotfix/payment-gateway-timeout

# Release branches (GitFlow)
release/v1.2.0
release/2.0.0-rc1
```

## Branch naming — complete convention: maintenance, experiments and the rules
<!-- bite: 8a415d6b-fba0-45f0-9b38-eacce14b07db -->

The other types cover maintenance, docs and throwaway experiments, and the rules apply to every branch name.

```text
# Chores, maintenance
chore/update-dependencies
chore/remove-deprecated-api
deps/upgrade-node-20

# Documentation
docs/api-reference
docs/onboarding-guide

# Experiments (disposable, no PR required)
experiment/new-caching-strategy
spike/postgres-migration

# Rules:
# - All lowercase
# - Hyphens, not underscores or spaces
# - Short but descriptive (3-5 words after the type)
# - Include ticket number when possible (links PR to issue tracker)
# - Type matches conventional commit type where applicable
```

## Seeing one change go through GitHub Flow
<!-- bite: e206af24-df60-4cfe-8077-b77cebd4b24c -->

Step 2's change, from a fresh branch to a remote with only `main` on it:

![A chain where feat/price-suya is made from main, gets one commit pricing suya at 1000, is pushed to origin, merged into main with --no-ff so the merge commit has two parents, then deleted locally and on the remote, leaving git ls-remote --heads origin listing only main.](images/git-github-flow.svg)

## Step 1: write the strategy down
<!-- bite: 1840cfe3-d611-4cb5-a836-f7284a329de6 -->

The menu is small, changes go out as soon as they're right, and there are two people: [GitHub Flow](#github-flow--simple-continuous-deployment) fits. Make the rule its own change:

```bash
git switch -c docs/contributing
```

Write `CONTRIBUTING.md`:

```markdown
# Contributing

- `main` is always the menu we serve.
- Every change goes on its own branch from `main`: `feat/...`, `fix/...` or `docs/...`.
- Run `./check-prices.sh` before you commit.
- Merge into `main` when it's done, then delete the branch.
```

```bash
git add CONTRIBUTING.md && git commit -m "docs: add contributing rules"
```

**Done when:** the commit is on `docs/contributing` and not on `main`.

## Step 2: follow it once, all the way
<!-- bite: 516924d0-ea68-4987-b5b3-807006af04b4 -->

```bash
git switch main && git merge --no-ff docs/contributing -m "Merge docs/contributing"
git branch -d docs/contributing
git switch -c feat/price-suya
```

Ada added suya in [[git/10-remotes-and-collaboration|lesson 10]] but no price. Add `suya,1000` to `prices.csv`, check, commit `feat: price suya at 1000`, then push the branch so Ada could look at it:

```bash
git push -u origin feat/price-suya
git switch main && git merge --no-ff feat/price-suya -m "Merge feat/price-suya"
git push
git branch -d feat/price-suya
git push origin --delete feat/price-suya
```

**Done when:** `git ls-remote --heads origin` lists only `main`.

## Your repo so far
<!-- bite: 6178c6ed-924f-42e2-905f-8977ad40d596 -->

```text
mama-put-menu/
├── CHANGELOG.md
├── check-prices.sh
├── CONTRIBUTING.md   NEW: GitHub Flow, branch names, run the checker
├── menu.md
├── prices.csv        + suya,1000
└── README.md
```

Two `--no-ff` merges on `main`, both pushed. No branches left on the remote except `main`.

---

## Check your understanding
<!-- bite: 78f0bce5-befe-4749-a30e-02ef37e25242 -->

Try each one before you open the answer.

1. <!-- q: mcq id="c0367e18" -->
   A team of four builds a web app and deploys several times a day. Which branching strategy fits best?

   - [x] GitHub Flow
   - [ ] GitFlow
   - [ ] Forking workflow
   - [ ] One long-lived branch per developer

   <details><summary>Answer</summary>

   GitHub Flow. `main` is always deployable, and short branches go through a pull request, CI and review. It is the right default for most teams.

   </details>

2. <!-- q: mcq id="85561bcd" -->
   Which branch name follows the lesson's naming rules?

   - [ ] `Fix_Login_Bug`
   - [x] `fix/PROJ-89-null-pointer-checkout`
   - [ ] `kingsleys branch`
   - [ ] `feature`

   <details><summary>Answer</summary>

   `fix/PROJ-89-null-pointer-checkout`: a type, a ticket number, then a short description, all lowercase with hyphens.

   </details>

3. <!-- q: mcq id="4d7e1b93" -->
   You forked `org/project` to `you/project` and cloned your fork. Which remote should point at `org/project`, and why?

   - [ ] `origin`, because that is where you push
   - [x] `upstream`, so you can fetch the latest work from the original and branch from it
   - [ ] `main`, because it is the main repository
   - [ ] None; a fork can't follow the original

   <details><summary>Answer</summary>

   `upstream`. `origin` is your fork, where you push your branches. `upstream` is the original, which you fetch from so your branches start from its latest `main`.

   </details>

4. <!-- q: mcq id="9a3f6c20" -->
   Under GitHub Flow, your pull request has been merged into `main`. What happens to its branch?

   - [ ] It stays, in case you need it again
   - [ ] It becomes the new `main`
   - [x] It is deleted, locally and on the remote
   - [ ] It is merged into `develop`

   <details><summary>Answer</summary>

   It is deleted, locally and on the remote. Its work is in `main` now, and keeping old branches only hides the ones that are still in progress.

   </details>

## Before moving on
<!-- bite: 8236eafe-01c5-4d5b-9156-10bd641f6898 -->

A branching strategy is a team's agreement about how work reaches `main`. GitHub Flow keeps one deployable `main` with short branches, merged and deleted; a fork gives the same flow to people who can't push. The branch names follow from it.

**Next:** [[git/20-branching-strategies-2|Branching Strategies 2]]. GitHub Flow suits the menu, but it isn't the only way. Next you see the strategies at the two other ends, GitFlow and trunk-based development, and how to choose between all four.

## Related
<!-- bite: c283da08-6a5d-46a7-9ca6-54a9777a4b23 -->

- [[git/20-branching-strategies-2|Branching Strategies 2]] — GitFlow, trunk-based development, and choosing
- [[git/09-merge-vs-rebase|Merge vs Rebase]] — the per-commit decision inside each strategy
- [[git/21-github-and-ci-1|GitHub and CI 1]] — branch protection is how a strategy gets enforced
- [[git/index|Git course map]]

## About this lesson
<!-- bite: 4d889b7f-2cac-4e18-a2e0-7f7536403fc8 -->

**Level:** Intermediate. **Covers:** GitHub Flow, the forking workflow, and the branch naming convention that goes with them. Part 1 of 2 on branching strategies. **Position:** Step 13 of the practice repository.
