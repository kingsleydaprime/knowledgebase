---
id: 18eef2a6-632f-4267-87c2-a647b46ea57c
---

# Branching Strategies

A branching strategy is the set of rules a team agrees on for how branches are made, named and merged. Without one, everyone works differently and the main version breaks often. It is like a school timetable: everyone knows where to be and when, so classes do not clash.

## Before you start
<!-- bite: be19c5d1-8382-4773-8ca3-01ba28197bb2 -->

You need [[git/12-conventions-and-hygiene|Conventions and Hygiene]] done: Conventional Commits messages and only `main` left as a branch.

After this lesson you will be able to:

- pick a branching strategy for a project and write it down;
- name, push, merge and delete a branch the way that strategy says;
- say what the same release would look like under GitFlow.

## Where we stopped
<!-- bite: 59a36a5c-02bb-415f-84a6-99f3fb3084b3 -->

`mama-put-menu` has a tidy `main`, tags `v0.1.0` and `v0.2.0`, and a shared copy that both you and Ada push to. There's no written rule for how changes reach `main`.

## Why Strategy Matters
<!-- bite: bd77a61b-e930-4a6b-97bf-cff6d06bee62 -->

Without an agreed branching strategy, teams develop inconsistent habits: some people work directly on main, others create branches for every keystroke, PRs sit unreviewed for days, and no one is sure if main is deployable at any given moment. A branching strategy is a social contract — everyone on the team knows the rules without asking.

## GitHub Flow — Simple, Continuous Deployment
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

**The workflow:**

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

# 4. Push and open PR
git push -u origin feature/user-auth
# Open PR on GitHub

# 5. After approval and CI green: squash merge via GitHub UI
# This collapses all feature commits into one clean commit on main

# 6. Delete branch
git branch -d feature/user-auth
git push origin --delete feature/user-auth
```

**Merge strategies on GitHub:**

- **Squash and merge** — All feature commits collapse into one commit on main. Clean history. Good for most teams.
- **Rebase and merge** — Feature commits are replayed onto main linearly. Preserves individual commits. Good when commits are already clean.
- **Create a merge commit** — Standard merge, preserves branch in history. Use with `--no-ff` if you want to see branches in git log.

**Best for:** Small to medium teams, continuous deployment, web services, any team that ships multiple times per day.

---

## GitFlow — Structured Release Management
<!-- bite: 710cf6e0-b1ec-4cc6-850d-07b2a018a634 -->

For products with scheduled release cycles — mobile apps, versioned APIs, enterprise software shipped to customers.

**Branch structure:**

```text
main ─────────────────────────────────────────────────────→ (tagged releases only)
   │                                                    │
   └─ develop ──────────────────────────────────────→  │
          │                    │                    │   │
          └─ feature/auth      └─ feature/payments  │   │
                   │                 │              │   │
                   └─ merge develop  └─ merge        │   │
                             │                      │   │
                             └─ release/2.0 ─────────┘   │
                                      │               │   │
                                 bugfix only      merge  │
                                                 main+   │
                                                 develop  │
                                                          │
                                                hotfix/2.0.1
                                                     │
                                              merge main+develop
```

**Commands for each branch type:**

```bash
# Feature branch
git checkout develop
git checkout -b feature/payment-integration
# work, commit...
git checkout develop && git merge --no-ff feature/payment-integration
git branch -d feature/payment-integration

# Release branch (when develop is ready to release)
git checkout develop
git checkout -b release/2.0.0
# Only bug fixes here — no new features
git commit -m "fix: resolve edge case in payment flow"
git commit -m "chore(release): bump version to 2.0.0"

# Finish the release
git checkout main && git merge --no-ff release/2.0.0
git tag -a v2.0.0 -m "Release 2.0.0"
git checkout develop && git merge --no-ff release/2.0.0
git branch -d release/2.0.0

# Hotfix (urgent production bug)
git checkout main
git checkout -b hotfix/2.0.1
git commit -m "fix: resolve critical XSS vulnerability"

# Finish the hotfix
git checkout main && git merge --no-ff hotfix/2.0.1
git tag -a v2.0.1 -m "Hotfix 2.0.1"
git checkout develop && git merge --no-ff hotfix/2.0.1
git branch -d hotfix/2.0.1
```

**git-flow CLI (automates all of the above):**

```bash
# Install
brew install git-flow-avh   # macOS
sudo apt install git-flow   # Ubuntu

# Initialise in a repo
git flow init   # accepts all defaults with -d

# Feature
git flow feature start user-auth
git flow feature finish user-auth   # merges to develop, deletes branch

# Release
git flow release start 2.0.0
git flow release finish 2.0.0   # merges to main+develop, tags, deletes

# Hotfix
git flow hotfix start 2.0.1
git flow hotfix finish 2.0.1
```

**Best for:** Mobile apps (App Store review cycles), versioned SDKs/libraries, enterprise software, teams maintaining multiple live versions.

---

## Trunk-Based Development — Maximum Velocity
<!-- bite: eee3b5fa-02e9-4743-b5f9-a25c2c7b9968 -->

Developers commit directly to `main` or via branches that live less than one day. No long-running branches. Feature flags control what users see.

```text
main ─────────────────────────────────────────────→
  c1 c2 c3       c6 c7       c10 c11 c12
         │            │
         c4 c5─merge  c8 c9─merge
        (< 1 day)    (< 1 day)
```

**Key disciplines:**

```bash
# Never let a branch live more than a day
# If it's going to take longer → use a feature flag

# Commit directly to main for small changes
git checkout main && git pull
# make a small change
git commit -m "fix: correct typo in error message"
git push

# For slightly larger work: short-lived branch
git checkout -b fix/auth-null-pointer
git commit -m "fix(auth): handle null user in middleware"
git push -u origin fix/auth-null-pointer
# Open PR, get fast review (hours, not days), merge same day

# Feature flags in code
if (featureFlags.isEnabled('new-checkout-v2', userId)) {
  return newCheckoutFlow();
}
return legacyCheckout();
```

**What makes trunk-based work:**
- CI runs in < 10 minutes — slow CI blocks everyone
- High test coverage — need confidence that `main` always works
- Feature flags — incomplete features are hidden, not branched
- Small, frequent commits — easier to review, less risk
- On-call culture — whoever breaks main fixes it immediately

**Best for:** Google-scale teams, companies with strong CI/CD infrastructure, teams that ship dozens of times per day. Hard to adopt without existing test coverage and feature flag infrastructure.

---

## Forking Workflow (Open Source)
<!-- bite: db1f3ad4-2cb6-430f-9ce7-6060fe0cd801 -->

Used when contributors don't have write access to the main repository.

```text
Upstream (org/project)  ← PR from fork
         │
         └─ Fork (contributor/project)
                  │
                  └─ feature branch → PR → upstream
```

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

---

## Choosing a Strategy
<!-- bite: faf3680b-bffe-40e8-b2a8-0257049c2ef9 -->

```text
Small team (1-5 people), continuous deployment?
  → GitHub Flow

Large team, scheduled quarterly releases, multiple versions in production?
  → GitFlow

Elite team, extreme CI/CD, strong test coverage, feature flags?
  → Trunk-based development

Open source, or contributors without write access?
  → Forking workflow

Most teams at most companies?
  → GitHub Flow
```

The honest summary: GitHub Flow is the right default and the other three are answers to specific constraints. Adopt GitFlow because you genuinely ship versioned releases, not because it looks rigorous — its overhead is real and most teams that adopt it end up working around it.

---

## Branch Naming — Complete Convention
<!-- bite: eb3ee900-658b-426d-b305-5475e2910a75 -->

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

Ada added suya in lesson 08 but no price. Add `suya,1000` to `prices.csv`, check, commit `feat: price suya at 1000`, then push the branch so Ada could look at it:

```bash
git push -u origin feat/price-suya
git switch main && git merge --no-ff feat/price-suya -m "Merge feat/price-suya"
git push
git branch -d feat/price-suya
git push origin --delete feat/price-suya
```

**Done when:** `git ls-remote --heads origin` lists only `main`.

## Step 3: the same release under GitFlow
<!-- bite: da36afe1-9301-4396-946b-b97f89ee21e0 -->

On paper, write the branches GitFlow would need to ship `v0.3.0` with suya's price, and then to fix a wrong price in `v0.3.0` after it's out. Then check.

<details><summary>Answer</summary>

`feat/price-suya` branches from `develop` and merges back into `develop`. `release/0.3.0` branches from `develop`, gets only fixes, then merges into `main` (tagged `v0.3.0`) and back into `develop`. The wrong price is a `hotfix/0.3.1` from `main`, merged into `main` (tagged `v0.3.1`) and into `develop`. Five branches where GitHub Flow used one, which is why it's too much for a menu.

</details>

**Done when:** your branches and merges match.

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

2. <!-- q: mcq id="ba3c1c12" -->
   A company ships a mobile app through App Store review every six weeks and has to support two released versions at once. Which strategy was designed for this?

   - [ ] GitHub Flow
   - [x] GitFlow
   - [ ] Trunk-based development
   - [ ] Forking workflow

   <details><summary>Answer</summary>

   GitFlow. Its `develop`, `release/*` and `hotfix/*` branches exist for scheduled, versioned releases. Its overhead is real, so only adopt it when you truly ship that way.

   </details>

3. <!-- q: mcq id="670c9d27" -->
   In GitFlow, a hotfix branch `hotfix/2.0.1` is finished. Where is it merged?

   - [ ] Into `main` only
   - [ ] Into `develop` only
   - [x] Into both `main` and `develop`
   - [ ] Into the current release branch only

   <details><summary>Answer</summary>

   Both. `main` gets the fix and the `v2.0.1` tag; `develop` gets it so the bug doesn't come back in the next release.

   </details>

4. <!-- q: open id="0b45bc42" -->
   In trunk-based development, branches live less than a day. How does a team ship a feature that takes three weeks to build?

   <details><summary>Answer</summary>

   With a feature flag. The unfinished code is merged into `main` in small pieces every day, but hidden behind a check such as `if featureFlags.isEnabled('new-checkout-v2')`. Users don't see it until the flag is turned on. The incomplete feature is hidden, not kept on a branch.

   </details>

5. <!-- q: mcq id="85561bcd" -->
   Which branch name follows the lesson's naming rules?

   - [ ] `Fix_Login_Bug`
   - [x] `fix/PROJ-89-null-pointer-checkout`
   - [ ] `kingsleys branch`
   - [ ] `feature`

   <details><summary>Answer</summary>

   `fix/PROJ-89-null-pointer-checkout`: a type, a ticket number, then a short description, all lowercase with hyphens.

   </details>

## Before moving on
<!-- bite: 5b7ed25d-6995-46ac-a8a4-1e0d24cd3658 -->

A branching strategy is a team's agreement about how work reaches `main`. Pick the lightest one that fits how often you ship, write it down, and the branch names follow from it.

**Next:** [[git/14-github-and-ci|GitHub as a Platform, and Git in CI]]. `CONTRIBUTING.md` says "run the checker", but nothing makes anyone do it. Next you put the menu on GitHub, where a check runs on every change and `main` refuses anything that fails.

## Related
<!-- bite: c283da08-6a5d-46a7-9ca6-54a9777a4b23 -->
- [[git/07-merge-vs-rebase|Merge vs Rebase]] — the per-commit decision inside each strategy
- [[git/14-github-and-ci|GitHub as a Platform]] — branch protection is how a strategy gets enforced
- [[devops/05-ci-cd/01-ci-cd-concepts|CI/CD Concepts]] — trunk-based development assumes a fast, trustworthy pipeline
- [[git/index|Git course map]]

## About this lesson
<!-- bite: 4d889b7f-2cac-4e18-a2e0-7f7536403fc8 -->

- **Not run yet:** the steps haven't been run, so the outputs here are what Git should print, not what it printed. Listed in labs/README.md, "Labs not run yet".

**Level:** Intermediate. **Covers:** GitHub Flow, GitFlow, trunk-based development and the forking workflow: what each optimises for, when it fits, and the branch naming convention that goes with them. **Position:** Lesson 13 of 17, step 13 of the practice repository.
