---
id: 7007129f-7fb9-412e-9f20-9659e3b60b2e
---

# GitHub and CI 2: Git in the Pipeline, and Protecting Main

**A CI pipeline is a list of jobs that a server runs on every push and pull request, starting from a fresh clone of your repository.**

## Before you start
<!-- bite: ef19fe33-713f-4e20-883c-9111747b64e0 -->

You need [[git/21-github-and-ci-1|GitHub and CI 1]] done: the menu on GitHub as `origin`, and a green "check prices" run in the **Actions** tab.

After this lesson you will be able to:

- set how much history a pipeline's checkout gets, and read Git values like the short hash and the last tag inside a job;
- tag, commit back and detect changed files from a pipeline without looping it;
- protect `main` so a failing change can't reach it, and see that happen.

## What a CI pipeline is
<!-- bite: 5d8c16af-efaa-4101-b68d-3c5e8ab8d363 -->

Part 1 put the menu on GitHub, and the price check now runs on every push. But what does that check actually see of your repository, and what stops a red change from landing anyway?

Every job starts on a fresh machine that has never seen your code. Its first step clones the repository with Git, and how much of the history it gets decides which Git commands work there. So this lesson looks at Git from inside the pipeline first, then turns the check from advice into a rule on `main`.

## Think of it like this
<!-- bite: 99c1b3a6-19d4-48d8-90d4-171cb682dd05 -->

Think of a relief cook who comes in for one shift. They get a copy of today's order slip and nothing else. If they need last week's orders, someone has to hand them the whole book, and at the end of the shift they leave with nothing.

**Where the analogy stops working.** A relief cook remembers yesterday's shift if they come back; a pipeline job forgets everything when it ends, and the next one starts from an empty machine again.

## Where we stopped
<!-- bite: db17ace5-5b15-4b4d-801b-f83a2b7daaa9 -->

`mama-put-menu` is on GitHub as `origin`, with the folder remote kept as `local`. Every push and pull request runs `check-prices.sh` in GitHub Actions. But anyone can still push straight to `main`, even with a red check.

## Git in CI/CD pipelines
<!-- bite: 0b02af29-9c14-4d40-91f8-ef84509db5ed -->

CI systems (GitHub Actions, GitLab CI, Jenkins) clone your repository, run jobs, and interact with Git. Understanding how they check out code and what git information is available prevents common pipeline bugs.

## Checkout depth — shallow vs full
<!-- bite: cfb96533-10f1-4531-952a-9c01149360f6 -->

By default, `actions/checkout` does a shallow clone (depth=1) — only the latest commit. This is fast but breaks commands that need history:

## Checkout depth — shallow vs full: the three options
<!-- bite: 8d9eb6d0-6c75-47c2-b695-2bd03714a378 -->

You choose the depth on the checkout step of the workflow file. There are three options:

```yaml
# Shallow clone (default) — fast, but git log only shows one commit
- uses: actions/checkout@v7

# Full clone — needed for changelog generation, git log, version tools
- uses: actions/checkout@v7
  with:
    fetch-depth: 0   # 0 = full history

# Specific depth — for git log last N commits
- uses: actions/checkout@v7
  with:
    fetch-depth: 50

# Why full history matters:
# - semantic-release needs history to determine version bumps
# - git log --oneline to generate changelogs
# - git describe to get the last tag
# - Checking if a file changed since last release
```

## Git information available in pipelines
<!-- bite: f254c85a-8e3a-4a10-aef7-0f8ca49eb902 -->

```yaml
# Common git values available via github context
${{ github.sha }}          # current commit SHA (full)
${{ github.ref }}          # refs/heads/main or refs/tags/v1.0.0
${{ github.ref_name }}     # main or v1.0.0
${{ github.event.before }} # previous commit SHA (on push)

# Deriving values from git in a step
- name: Get git info
  run: |
    # Short SHA (first 7 chars) — common for image tagging
    SHORT_SHA=$(git rev-parse --short HEAD)
    echo "short_sha=$SHORT_SHA" >> $GITHUB_OUTPUT

    # Last tag reachable from HEAD
    LAST_TAG=$(git describe --tags --abbrev=0 2>/dev/null || echo "v0.0.0")
    echo "last_tag=$LAST_TAG" >> $GITHUB_OUTPUT

    # Commits since last tag (for build numbers)
    COMMITS_SINCE=$(git rev-list $LAST_TAG..HEAD --count)
    echo "commits_since_tag=$COMMITS_SINCE" >> $GITHUB_OUTPUT

    # Branch name
    BRANCH=$(git rev-parse --abbrev-ref HEAD)
    echo "branch=$BRANCH" >> $GITHUB_OUTPUT
```

## Tagging from CI
<!-- bite: aeaee8bf-f416-4a8b-b8c1-3d36b4928c39 -->

```yaml
# Create and push a tag from a CI pipeline
- name: Create release tag
  run: |
    git config user.name "github-actions[bot]"
    git config user.email "github-actions[bot]@users.noreply.github.com"
    git tag -a "v${{ steps.version.outputs.value }}" \
      -m "Release v${{ steps.version.outputs.value }}"
    git push origin "v${{ steps.version.outputs.value }}"

# Using a ready-made third-party action
- uses: rickstaa/action-create-tag@v1
  with:
    tag: v${{ steps.version.outputs.value }}
    message: Release v${{ steps.version.outputs.value }}
```

## Committing back to the repository from CI
<!-- bite: 2761b3c2-3c0a-489c-8660-d0f94493452e -->

```yaml
# Bump version in package.json and commit back
- name: Bump version
  run: |
    git config user.name "github-actions[bot]"
    git config user.email "github-actions[bot]@users.noreply.github.com"
    npm version patch --no-git-tag-version
    git add package.json package-lock.json
    git commit -m "chore(release): bump version [skip ci]"
    git push

# IMPORTANT: [skip ci] prevents an infinite loop where the commit triggers CI again
# GitHub also respects [ci skip], [no ci], [skip actions]
```

## Detecting what changed
<!-- bite: 4ff914eb-4e41-4d03-86bd-a5f371f78528 -->

A pipeline can check which files a change touched, and skip the expensive steps when their files didn't change. The easiest way is a ready-made filter action.

```yaml
# Check if specific files changed — decide whether to run expensive steps
- name: Detect changes
  id: changes
  uses: dorny/paths-filter@v3
  with:
    filters: |
      backend:
        - 'src/**'
        - 'package*.json'
        - 'Dockerfile'
      docs:
        - 'docs/**'
        - '*.md'
      infra:
        - 'terraform/**'
        - '.github/workflows/**'
```

## Detecting what changed: using the result
<!-- bite: fca7403e-5f5b-41c4-852b-46781cbb1cfe -->

Later steps then run only when their filter matched.

```yaml
- name: Run backend tests
  if: steps.changes.outputs.backend == 'true'
  run: npm test

- name: Deploy docs
  if: steps.changes.outputs.docs == 'true'
  run: ./deploy-docs.sh
```

## Detecting what changed: with git diff
<!-- bite: f51cdf2d-a7f4-463b-813d-8783914bedbe -->

You can also detect a change yourself, with `git diff --name-only`.

```yaml
# Manual change detection with git diff
- name: Check if Dockerfile changed
  id: dockerfile
  run: |
    if git diff --name-only HEAD~1 HEAD | grep -q "Dockerfile"; then
      echo "changed=true" >> $GITHUB_OUTPUT
    else
      echo "changed=false" >> $GITHUB_OUTPUT
    fi

- name: Rebuild image (only if Dockerfile changed)
  if: steps.dockerfile.outputs.changed == 'true'
  run: docker build .
```

## PR validation — enforcing conventions in CI
<!-- bite: aff14a26-3cf8-482d-86bf-1ade56857a26 -->

```yaml
# Validate PR title follows Conventional Commits
- name: Validate PR title
  if: github.event_name == 'pull_request'
  run: |
    TITLE="${{ github.event.pull_request.title }}"
    PATTERN="^(feat|fix|docs|style|refactor|test|chore|perf|ci|build|revert)(\(.+\))?: .{1,72}"
    if ! echo "$TITLE" | grep -qE "$PATTERN"; then
      echo "❌ PR title does not follow Conventional Commits format"
      echo "Expected: type(scope): description"
      echo "Examples:"
      echo "  feat(auth): add JWT refresh tokens"
      echo "  fix(payments): handle timeout on Paystack webhook"
      exit 1
    fi
    echo "✅ PR title is valid"

# Check commits on the PR branch
- name: Lint commit messages
  uses: wagoid/commitlint-github-action@v6
  with:
    configFile: commitlint.config.js
```

## Git LFS in CI
<!-- bite: b7353e5b-4eff-40ed-9516-63562186b69d -->

Large file storage (LFS) stores large binary files outside the git history:

```bash
# Install LFS locally
git lfs install
git lfs track "*.psd"
git lfs track "*.zip"
git add .gitattributes
git commit -m "chore: configure LFS for design assets"
```

```yaml
# In GitHub Actions — checkout skips LFS files unless you ask for them
- uses: actions/checkout@v7
  with:
    lfs: true   # explicitly enable LFS (default is false for speed)
```

## Step 1: protect main
<!-- bite: 7be0b617-6097-4612-a72f-d32581d823c4 -->

On GitHub: **Settings → Rules → Rulesets → New branch ruleset**. Name it `main`, set Enforcement to **Active**, add the target **Include default branch**, and tick:

- **Require a pull request before merging** (required approvals: 0, since you can't approve your own);
- **Require status checks to pass**, and add `check`;
- **Block force pushes**.

Leave the bypass list empty, so it applies to you too. Then test it:

```bash
git commit --allow-empty -m "chore: test the rule"
git push                      # rejected: GH013: Repository rule violations
git reset --hard origin/main
```

**Done when:** the direct push is rejected.

## Step 1 from the terminal: write the rules
<!-- bite: 2677dad0-7978-4114-ac2c-7533542c0113 -->

The same ruleset can be made without the website. This needs `gh`, GitHub's own command, which [[git/23-the-github-cli-1|The GitHub CLI 1]] installs. Skip this if you clicked it in already. Save this as `/tmp/ruleset.json`:

```json
{
  "name": "main", "target": "branch", "enforcement": "active",
  "conditions": { "ref_name": { "include": ["~DEFAULT_BRANCH"], "exclude": [] } },
  "rules": [
    { "type": "pull_request", "parameters": {
        "required_approving_review_count": 0, "dismiss_stale_reviews_on_push": false,
        "require_code_owner_review": false, "require_last_push_approval": false,
        "required_review_thread_resolution": false } },
    { "type": "required_status_checks", "parameters": {
        "strict_required_status_checks_policy": false,
        "required_status_checks": [{ "context": "check" }] } },
    { "type": "non_fast_forward" }
  ]
}
```

## Step 1 from the terminal: send the rules to GitHub
<!-- bite: cfff803b-6a06-4525-b2ff-542455d89840 -->

With the rules saved in `/tmp/ruleset.json`, run this inside the repository. `gh` fills in `{owner}` and `{repo}` itself:

```bash
gh api -X POST 'repos/{owner}/{repo}/rulesets' --input /tmp/ruleset.json
```

The three rules are the three boxes you would tick, in the same order. `non_fast_forward` is the one that blocks force pushes.

## Step 2: watch it catch a bad price
<!-- bite: 0e44ca79-5e7b-4a21-9522-baf372072c0c -->

```bash
git switch -c fix/plantain-price
```

Change plantain to `6OO` (letter O) on purpose, commit `fix: plantain is 600`, and `git push -u origin fix/plantain-price`. On GitHub, open a pull request. The check should go red, and the merge button should be blocked.

Now fix it: change `6OO` to `600`, commit `fix: use digits in plantain price`, push. The check goes green. Merge with **Squash and merge**, and delete the branch.

**Done when:** you've seen red, then green, and `main` has one squashed commit. Locally: `git switch main && git pull && git branch -D fix/plantain-price` (`-D`, because the squash means Git can't see it as merged).

## Seeing the gate on main
<!-- bite: ce2cdac1-1517-4ac9-ac67-33592cb54d4b -->

The red and green runs from Step 2, as one gate:

![A left-to-right chain where a ci/check-prices branch push opens a pull request, CI runs check-prices.sh with a bad 6OO price going red and good prices going green, a ruleset on main requires the check and blocks force pushes, and a passing change squash-merges with its branch deleted.](images/git-github-ci-gate.svg)

## Your repo so far
<!-- bite: 5790dbe3-558e-41ab-9225-adaa5bba22a4 -->

```text
mama-put-menu/
├── .github/workflows/
│   └── check-prices.yml   runs ./check-prices.sh on pushes and PRs
├── CHANGELOG.md
├── check-prices.sh
├── CONTRIBUTING.md
├── menu.md
├── prices.csv             plantain 600
└── README.md
```

Remotes: `origin` = GitHub (with a ruleset on `main`), `local` = the folder from [[git/10-remotes-and-collaboration|lesson 10]].

---

## Check your understanding
<!-- bite: 099df60e-6a8b-425e-a2e3-ab759f991fa6 -->

Try each one before you open the answer.

1. <!-- q: mcq id="61c8d8a8" -->
   Your release job uses `actions/checkout@v7` with no options, and `git describe --tags` fails to find any tag. Why?

   - [ ] Tags can't be read inside CI
   - [x] The default checkout is a shallow clone of one commit, so the history and tags aren't there
   - [ ] `git describe` only works on Windows runners
   - [ ] The job needs admin rights

   <details><summary>Answer</summary>

   The default is `fetch-depth: 1`. Set `fetch-depth: 0` to get the full history, which version and changelog tools need.

   </details>

2. <!-- q: exact id="4540282f" answer="[skip ci]" accept="[ci skip]|[no ci]|[skip actions]" -->
   A CI job bumps the version and pushes a commit back to the repository. What do you put in that commit's message so it doesn't start CI again and loop forever?

   <details><summary>Answer</summary>

   `[skip ci]`. GitHub also accepts `[ci skip]`, `[no ci]` and `[skip actions]`.

   </details>

X. <!-- q: mcq id="5b1e7c42" -->
   A pipeline uses `dorny/paths-filter` with a `docs` filter of `'docs/**'`. A pull request changes only `src/api.ts`. What happens to a step marked `if: steps.changes.outputs.docs == 'true'`?

   - [ ] It runs, because every step runs on every pull request
   - [x] It is skipped, because no file under `docs/` changed
   - [ ] The whole pipeline fails
   - [ ] It runs, but only after the backend tests

   <details><summary>Answer</summary>

   It is skipped. The filter sets `docs` to `true` only when a changed file matches `docs/**`, and `src/api.ts` doesn't.

   </details>

X. <!-- q: mcq id="9c4d2a17" -->
   A repository keeps its design files in Git LFS. A CI job uses `actions/checkout@v7` with no options and then opens `logo.psd`. What does it find?

   - [ ] The full design file, because LFS files always come with a checkout
   - [x] A small pointer file, because checkout skips LFS files unless `lfs: true` is set
   - [ ] Nothing, because LFS files can't be used in CI
   - [ ] An error before the checkout starts

   <details><summary>Answer</summary>

   A small pointer file. Checkout leaves LFS files out by default, for speed; set `lfs: true` on the checkout step to get the real files.

   </details>

## Before moving on
<!-- bite: e43009ed-23ab-4fd8-bc6d-e15f0129a44c -->

A pipeline starts from a fresh clone, so how much history it fetches decides what Git can tell it. The ruleset is what turns the check into a rule: the check is your own script; GitHub only decides that `main` won't take a change until it passes.

**Next:** [[git/23-the-github-cli-1|The GitHub CLI 1]]. You opened that pull request by clicking around the website. Next you do the whole loop, from branch to merged pull request to release, without leaving the terminal.

## Related
<!-- bite: 134f7155-36c7-482b-be14-529d694b4641 -->

- [[git/21-github-and-ci-1|GitHub and CI 1]] — branch protection, CODEOWNERS and rulesets, the rules this lesson turns on
- [[devops/05-ci-cd/02-ci-cd-tools|CI/CD Tools]] — GitHub Actions dissected via this vault's own deploy pipeline
- [[git/23-the-github-cli-1|The GitHub CLI 1]] — the rules `gh pr merge` has to satisfy
- [[devops/05-ci-cd/index|DevOps → CI/CD]] — GitHub Actions itself, in depth, across 10 notes
- [[git/16-tags-and-versioning-2|Tags and Versioning 2]] — releases cut from CI
- [[git/index|Git course map]]

## About this lesson
<!-- bite: 8c624cf9-b7e9-4605-ba1b-047aa09505c0 -->

**Level:** Intermediate. **Covers:** How a CI system interacts with your repository (checkout depth, Git values in a job, tagging and committing back, change detection, PR validation, LFS), then a ruleset that makes `main` refuse a failing change. Part 2 of 2 on GitHub and CI. **Position:** Step 15 of the practice repository. Needs a GitHub account.
