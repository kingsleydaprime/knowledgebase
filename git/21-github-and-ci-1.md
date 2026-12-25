---
id: 7f8bb123-c851-4949-a99a-4f940264160d
---

# GitHub and CI 1: Branch Rules, Reviews and a First Check

**GitHub is a website that hosts Git projects and adds team features such as pull requests, reviews and rules about who can change what.**

## Before you start
<!-- bite: c02e5129-8369-4934-b70e-1eaeefab3183 -->

You need [[git/20-branching-strategies-2|Branching Strategies 2]] done: `CONTRIBUTING.md` on `main`. You also need a free GitHub account, and a way to push to it: an SSH key added to GitHub under **Settings → SSH and GPG keys** (make one with `ssh-keygen -t ed25519` if `~/.ssh/id_ed25519.pub` doesn't exist).

After this lesson you will be able to:

- put a repository on GitHub next to an existing remote;
- run `check-prices.sh` on every push and pull request;
- choose the rules GitHub can put on `main`: branch protection, code owners, a merge strategy and rulesets.

## What GitHub and CI are
<!-- bite: f87813a0-e088-42b1-9c15-222f5dccf865 -->

A written rule on your laptop enforces itself not at all: anyone with write access can still push straight to `main`, force-push over history, or merge a change whose price check fails. Who could refuse the change itself, before it lands, even from the person who wrote the rule? A hosting site running checks on every push can, and that pair of machinery is GitHub plus CI.

CI, which is also known in full as continuous integration, means having tests and checks run automatically every time someone pushes code. Together they stop broken code from slipping into the main version unnoticed.

## Think of it like this
<!-- bite: a2d8bad1-4ca1-4146-8714-4d78bc823f18 -->

Think of a market gate with a checker. Deliveries for the main stall arrive through the gate, the checker runs through the delivery notes against the order, and the stall keeper refuses anything that fails, however senior the driver is.

**Where the analogy stops working.** A gate checker can be persuaded or bypassed with a key; the ruleset refuses the push itself, and with administrators included it refuses even the person who wrote the rule.

## Where we stopped
<!-- bite: eb3b08fe-e2ea-4ed0-8c27-888d8faaf1d4 -->

`mama-put-menu` follows GitHub Flow, with a written rule to run the checker. Its only remote is the folder `remote/mama-put-menu.git`, and nothing enforces the rule.

## Terms used in GitHub and CI
<!-- bite: c4f317bb-3253-4a67-9e5c-27fe4a6f0502 -->

1. **Pull request**: A pull request is also known as a **PR**. It is a proposed merge of one branch into another, reviewed on the hosting site before it lands.
2. **Continuous integration**: Continuous integration is also known as **CI**. It is tests and checks run automatically on every push and pull request.
3. **Status check**: A named check a change must pass before merging, such as the price checker run by CI. Its result gates the merge button.
4. **Branch protection**: Rules on a branch that refuse some pushes, such as requiring a pull request, a passing check, or no force pushes. The newer form is a ruleset.
5. **Ruleset**: The newer GitHub form of branch protection. One ruleset can target several branches and carries its own bypass list.
6. **CODEOWNERS**: A file at `.github/CODEOWNERS` naming who must review changes to each path. Reviewers are requested automatically when a pull request touches their paths.

## Why branch protection matters
<!-- bite: 09b1e644-cf34-417c-bfab-87b1ebca1706 -->

Protection rules stop direct pushes to `main`, force-pushes over its history and deleting it. They enforce your team's branching strategy at the GitHub level, apply even to admins if you choose, and can't be bypassed by individual developers.

## Recommended settings for `main`
<!-- bite: 26d116ee-9da1-4368-be90-6a22d7ba432d -->

Branch protection rules live under the repository's settings. These are the core protections to switch on for `main`:

```text
Settings → Branches → Add branch protection rule

Branch name pattern: main

Core protections:
☑ Require a pull request before merging
    Required approvals: 1 (small team) | 2 (larger team)
    ☑ Dismiss stale pull request approvals when new commits are pushed
    ☑ Require review from Code Owners (if CODEOWNERS file exists)
    ☑ Require approval of the most recent reviewable push

☑ Require status checks to pass before merging
    ☑ Require branches to be up to date before merging
    Required status checks: (these are your CI job names)
      - CI / Lint & Format
      - CI / Unit Tests
      - CI / Integration Tests
      - CI / Build Docker Image

☑ Require conversation resolution before merging
```

## Recommended settings for `main`: quality, security and danger zone
<!-- bite: 638c826c-3931-4a69-954c-0bda00519f64 -->

The rest of the settings keep history clean, stop anyone getting around the rules, and block force pushes and deletions.

```text
Quality controls:
☑ Require linear history
    (enforces squash or rebase merge — no merge commits on main)

☑ Require signed commits
    (GPG or SSH signed — proves identity, not just email header)

Security:
☑ Do not allow bypassing the above settings
    ☑ Include administrators
    (even you cannot force-push to main)

Danger zone:
☐ Allow force pushes     ← leave unchecked
☐ Allow deletions        ← leave unchecked
```

## CODEOWNERS
<!-- bite: 7c08fe6d-3213-4cc4-a777-08b2f393f132 -->

The `.github/CODEOWNERS` file defines who must review changes to specific files or directories. Reviewers are automatically requested when a PR touches those paths.

## CODEOWNERS: an example file
<!-- bite: 1fd3c78b-850d-46c5-9245-a5c83667f088 -->

Here is an example file. Each line is a path pattern, then the people or teams who must review changes to it.

```text
# .github/CODEOWNERS

# Default: any change requires review from backend-team
*                           @org/backend-team

# Auth and security code requires security team review
/src/auth/                  @org/security-team
/src/middleware/             @org/security-team

# Payment code requires both payments team and a finance lead
/src/payments/              @org/payments-team @finance-lead

# CI/CD changes require devops review
/.github/                   @org/devops-team
/Dockerfile                 @org/devops-team
/docker-compose*.yml        @org/devops-team

# Migrations require DBA or tech lead sign-off
/migrations/                @tech-lead @dba-team

# Documentation managed by docs team
/docs/                      @org/docs-team
/index.md                  @org/docs-team
```

## Setting merge strategy
<!-- bite: bceb6682-3dcf-4362-94e6-ce57416ea3a4 -->

Enforce a specific merge strategy to maintain clean history:

```text
Settings → General → Pull Requests

For GitHub Flow (squash history):
  ☐ Allow merge commits    ← disable
  ☐ Allow rebase merging   ← disable
  ☑ Allow squash merging   ← only this
  
  Squash merge commit title: Pull request title
  Squash merge commit message: Pull request body

For feature-branch preservation:
  ☐ Allow merge commits
  ☑ Allow rebase merging   ← clean linear history with individual commits
  ☐ Allow squash merging

Auto-delete head branches:
  ☑ Automatically delete head branches   ← clean up after merge
```

## Rulesets (Newer, more powerful)
<!-- bite: a2cbae3f-6b22-46b0-bee2-ec4489a79be5 -->

GitHub Rulesets (generally available since 2023) replace branch protection rules for organisations. They can target multiple branches with a single rule and have bypass lists for specific roles.

## Rulesets (Newer, more powerful): an example ruleset
<!-- bite: cc59b54f-c923-4559-8a86-27ec17b0e970 -->

Here is an example ruleset that protects `main` and every `release/` branch with one rule.

```text
Settings → Rules → Rulesets → New branch ruleset

Name: Production Branch Protection
Enforcement: Active
Bypass list: Role: Organization admin (emergency bypass)

Target branches:
  Include by pattern: main
  Include by pattern: release/**

Rules:
  ☑ Restrict deletions
  ☑ Require linear history
  ☑ Require signed commits
  ☑ Require a pull request before merging
    Required approvals: 2
    ☑ Dismiss stale reviews on push
  ☑ Require status checks
    Required checks: CI, Security Scan
  ☑ Block force pushes
```

## Pull request best practices
<!-- bite: d6f5b9d2-4fbf-4f25-b69c-e52e96ea53d3 -->

A good pull request is easy to review and easy to trust later:

```text
A good PR:
- Has a clear title following conventional commits format
- Has a description explaining WHY (not just what the diff shows)
- References the issue/ticket it closes
- Is small — ideally < 400 lines of diff
- Has tests covering the changes
- Has no unresolved console.logs, TODOs from this PR, or debug code
- Is self-reviewed by the author before requesting review
```

## Pull request best practices: a description template
<!-- bite: d8cb1dcc-710a-4e94-ac40-d17921b627f2 -->

A description template gives every pull request the same sections, so reviewers know where to look.

```text
PR description template:
## What
Brief description of what changed.

## Why
The motivation and context. What problem does this solve?

## How
Any non-obvious implementation details worth explaining.

## Testing
How was this tested? What edge cases were considered?

## Screenshots (if UI changes)

Closes #42
```

## Step 1: put it on GitHub
<!-- bite: c2d74415-efb2-4dbe-ac67-f5b904ee3d6a -->

On github.com, make a new **empty**, **public** repository called `mama-put-menu` (no README, no licence). Public, because [[git/22-github-and-ci-2|lesson 22]]'s rule on `main` is only enforced on private repositories with a paid plan. Then:

```bash
cd ~/git-practice/mama-put-menu
git remote rename origin local
git remote add origin git@github.com:<your-username>/mama-put-menu.git
git push -u origin main
git push origin --tags
git remote -v
```

The folder remote keeps working as `local`; GitHub is now `origin`, which is where `gh` ([[git/23-the-github-cli-1|lesson 23]]) looks.

**Done when:** your repository's page shows the files, and the tags list shows `v0.1.0` and `v0.2.0`.

## Step 2: run the checker on every change
<!-- bite: 3f06c2f3-336d-41f4-81f0-29e7db5b0e14 -->

```bash
git switch -c ci/check-prices
mkdir -p .github/workflows
```

Save as `.github/workflows/check-prices.yml`:

```yaml
name: check prices
on:
  push:
    branches: [main]
  pull_request:
jobs:
  check:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v7
      - run: ./check-prices.sh
```

**Done when:** the file is saved at exactly `.github/workflows/check-prices.yml`; GitHub only looks there.

## Step 3: commit it and watch it run
<!-- bite: aa050641-9d21-498d-bc62-5ed342664962 -->

```bash
git add .github && git commit -m "ci: check prices on every change"
git switch main && git merge --no-ff ci/check-prices -m "Merge ci/check-prices"
git push && git branch -d ci/check-prices
```

**Done when:** the **Actions** tab shows a green "check prices" run.

## Seeing the two remotes and the check
<!-- bite: 24477d62-b4d2-4f3d-ae66-1a75dfd5d7f0 -->

Steps 1–3 leave the menu with two remotes, and a check that runs on every push:

![Your clone of mama-put-menu with two remotes, local pointing at the remote/mama-put-menu.git folder from lesson 10 and origin pointing at GitHub, where every push and pull request runs check-prices.yml and shows a green run in the Actions tab, while nothing yet stops a push straight to main.](images/git-github-remotes.svg)

## Your repo so far
<!-- bite: 28399a32-35a4-4606-a38c-3f4af9b30333 -->

```text
mama-put-menu/
├── .github/workflows/
│   └── check-prices.yml   NEW: runs ./check-prices.sh on pushes and PRs
├── CHANGELOG.md
├── check-prices.sh
├── CONTRIBUTING.md
├── menu.md
├── prices.csv
└── README.md
```

Remotes: `origin` = GitHub, `local` = the folder from [[git/10-remotes-and-collaboration|lesson 10]]. Nothing protects `main` on GitHub yet.

---

## Check your understanding
<!-- bite: 64118f9e-7fd1-48cc-a578-fbb9d08071f3 -->

Try each one before you open the answer.

1. <!-- q: mcq id="3488574c" -->
   The `.github/CODEOWNERS` file contains `/src/payments/  @org/payments-team`. What happens when a pull request changes `src/payments/refund.ts`?

   - [ ] The pull request is blocked forever
   - [x] The payments team is automatically requested as reviewers
   - [ ] Only the payments team can open pull requests
   - [ ] The file is ignored by CI

   <details><summary>Answer</summary>

   The payments team is asked to review. With "Require review from Code Owners" turned on, their approval is also needed before merging.

   </details>

2. <!-- q: mcq id="3fcd521f" -->
   Which branch protection setting forces every change to `main` to arrive by squash or rebase, with no merge commits?

   - [ ] Require signed commits
   - [x] Require linear history
   - [ ] Require conversation resolution
   - [ ] Dismiss stale approvals

   <details><summary>Answer</summary>

   Require linear history. A merge commit would add a second line to the graph, so it is refused.

   </details>

3. <!-- q: open id="d3babc29" -->
   Why turn on "Dismiss stale pull request approvals when new commits are pushed"?

   <details><summary>Answer</summary>

   Without it, someone could get an approval and then push new, unreviewed commits, and the old approval would still let them merge. Dismissing stale approvals means the approval always covers the code that actually gets merged.

   </details>

4. <!-- q: exact id="d9675b45" answer="400" -->
   According to the lesson, a good pull request should ideally be smaller than how many lines of diff?

   <details><summary>Answer</summary>

   400. Small pull requests get reviewed properly; huge ones get skimmed.

   </details>

## Before moving on
<!-- bite: 58d99334-da82-47a2-a11a-c0577a25e5a3 -->

GitHub adds rules on top of Git: branch protection, code owners, a merge strategy and rulesets, plus pull requests to review a change before it lands. The menu is on GitHub now, and the price check runs on every push and pull request.

**Next:** [[git/22-github-and-ci-2|GitHub and CI 2]]. The check runs, but it is only advice: a red change can still land on `main`. Next you see what Git looks like inside the pipeline, then make `main` refuse anything the check hasn't passed.

## Related
<!-- bite: 27687957-74ac-4fcb-9563-b13e3362cdaf -->

- [[git/22-github-and-ci-2|GitHub and CI 2]] — Git inside the pipeline, and the ruleset that makes the check count
- [[git/19-branching-strategies-1|Branching Strategies 1]] — what the protection rules are protecting
- [[git/23-the-github-cli-1|The GitHub CLI 1]] — every rule on this page, driven from the terminal
- [[git/index|Git course map]]

## About this lesson
<!-- bite: d5d21ad1-0acb-42df-965f-1db675b4564d -->

**Level:** Intermediate. **Covers:** The layer above Git itself: branch protection, CODEOWNERS, merge strategy, rulesets and pull request practice. Part 1 of 2 on GitHub and CI. **Position:** Step 14 of the practice repository. Needs a GitHub account.
