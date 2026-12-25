---
id: f77e854d-2fd4-4cf4-a623-18bd2d21e786
---

# Hooks and Signing 1: Hooks

**A hook is a small script that Git runs by itself at certain moments, such as just before a commit is saved.**

## Before you start
<!-- bite: 435d1a8f-569b-413d-8f5e-6b0c059c5ae2 -->

You need [[git/26-power-tools-2|Power Tools 2]] done: you're on `feat/sunday-menu` with the Sunday menu committed.

After this lesson you will be able to:

- block a commit with a bad price before it's made;
- reject commit messages that don't follow Conventional Commits;
- keep hooks in the repository, so everyone gets them.

## What hooks are
<!-- bite: a2560f1f-8235-4c41-aed7-0e44ea3da0ab -->

A check that runs after you push tells you about a mistake one step too late. What could run at the moment of committing itself, on your own laptop, and stop a bad commit before it is made?

Hooks do: they catch mistakes early and stop the commit. The other half, proving who really made a commit, is signing, in part 2.

## Think of it like this
<!-- bite: b13be2f8-2616-4eb4-b81c-f8ebd0b290b1 -->

Think of a checkpoint at the door of a workshop. Every parcel leaving is opened, checked against the order, and stamped with the checker's mark before it goes out; a parcel that fails does not leave.

**Where the analogy stops working.** A checkpoint is staffed by a person who can be waved through by friends; a hook is a plain script anyone can edit or switch off, so it catches mistakes early but proves nothing. That proof is the signature's job.

## Where we stopped
<!-- bite: 6262e500-d399-419c-8a46-7c7b9453a6f6 -->

The menu is on GitHub with a required check, `v0.3.1` is out, and the Sunday menu is on its own branch. Every check so far runs after you push.

## Terms used in hooks
<!-- bite: d4ca16ab-343a-4775-8f42-5d2cb1206147 -->

1. **Hook**: A small executable script Git runs by itself at a named moment in the workflow, such as `pre-commit`. A non-zero exit from some hooks stops the action.
2. **Client-side hook**: A hook that runs on your own machine, at commit, checkout or push time. Examples are `pre-commit`, `commit-msg` and `pre-push`.
3. **Server-side hook**: A hook that runs on the remote repository when a push arrives, such as `pre-receive`. It can reject the push for everyone.
4. **core.hooksPath**: The Git setting naming the folder Git looks for hooks in. Point it at a folder inside the repository and the hooks are versioned like everything else.

## Where hooks live
<!-- bite: 6c58990d-a7ec-4a4e-9912-92d9d40c9577 -->

Hooks are scripts that Git runs automatically at specific points in the workflow. They live in `.git/hooks/` as executable files. They're not committed to the repository (`.git/` is excluded) — each developer must set up their own hooks.

To share hooks with a team, store them in a directory like `./hooks/` in the repo and configure Git to use it:

```bash
git config core.hooksPath ./hooks     # Point Git to the shared hooks directory
```

## Client-side hooks
<!-- bite: 84b64e20-2cf0-4dbb-aaeb-917536640feb -->

Client-side hooks run on your own machine, when you commit, push or rebase. The first one is pre-commit.

**pre-commit** — runs before a commit is created. Non-zero exit aborts the commit.

## Client-side hooks: a pre-commit script
<!-- bite: 8bab8c0d-59e3-41c7-be70-a104537c8d5b -->

Here is a pre-commit script that lints, runs the tests and blocks stray `console.log` lines.

```bash
#!/bin/bash
# .git/hooks/pre-commit (or ./hooks/pre-commit)
set -e

echo "Running pre-commit checks..."

# Run linter
npm run lint || { echo "Linting failed"; exit 1; }

# Run tests
npm test || { echo "Tests failed"; exit 1; }

# Check for console.log statements
if git diff --cached | grep "console.log"; then
  echo "Error: console.log found in staged changes"
  exit 1
fi

echo "Pre-commit checks passed"
```

## Client-side hooks: prepare-commit-msg
<!-- bite: e192d7d4-2195-42f8-bb2d-6c119a9057ff -->

**prepare-commit-msg** — runs before the commit message editor opens. Can prepend branch name, ticket number, etc.

```bash
#!/bin/bash
# Prepend branch name to commit message
BRANCH_NAME=$(git branch --show-current)
TICKET=$(echo "$BRANCH_NAME" | grep -oE '[A-Z]+-[0-9]+' || true)

if [ -n "$TICKET" ]; then
  MSG_FILE=$1
  CURRENT_MSG=$(cat "$MSG_FILE")
  echo "[$TICKET] $CURRENT_MSG" > "$MSG_FILE"
fi
```

## Client-side hooks: commit-msg
<!-- bite: 94686e0b-22ed-4289-9c65-ef0fc2f8a7d4 -->

**commit-msg** — receives the commit message file. Validate message format.

```bash
#!/bin/bash
# Enforce conventional commits format
COMMIT_MSG=$(cat "$1")
PATTERN="^(feat|fix|docs|style|refactor|test|chore|perf|ci|build)(\(.+\))?: .{1,72}"

if ! echo "$COMMIT_MSG" | grep -qE "$PATTERN"; then
  echo "Error: Commit message doesn't follow conventional commits format"
  echo "Expected: type(scope): description"
  echo "Types: feat|fix|docs|style|refactor|test|chore|perf|ci|build"
  exit 1
fi
```

## Client-side hooks: post-commit
<!-- bite: 74ee7c0f-094e-4fb7-ba9d-ecbb4fe35314 -->

**post-commit** — runs after commit completes. Notification, logging, etc.

```bash
#!/bin/bash
# Notify on commit
echo "Committed: $(git log -1 --format='%h %s')"
```

## Client-side hooks: pre-push
<!-- bite: 4ebe37d8-249f-4da7-9cc2-003291ae0387 -->

**pre-push** — runs before `git push`. Good for blocking pushes to protected branches.

```bash
#!/bin/bash
# Block direct push to main
REMOTE=$1
URL=$2
BRANCH=$(git rev-parse --abbrev-ref HEAD)

if [ "$BRANCH" = "main" ]; then
  echo "Error: Direct push to main is not allowed"
  echo "Please create a feature branch and open a PR"
  exit 1
fi

# Run full test suite before pushing
npm test || { echo "Tests must pass before pushing"; exit 1; }
```

## Client-side hooks: pre-rebase
<!-- bite: 45cd3714-dad2-41f3-b074-50ad2bc446f9 -->

**pre-rebase** — runs before rebase starts.

```bash
#!/bin/bash
# Prevent rebasing main or develop
BRANCH=$(git rev-parse --abbrev-ref HEAD)
if [ "$BRANCH" = "main" ] || [ "$BRANCH" = "develop" ]; then
  echo "Error: Do not rebase main or develop"
  exit 1
fi
```

## Server-side hooks
<!-- bite: 50a4dd08-08a8-44ce-a6e4-49453b522000 -->

These run on the remote repository (GitHub/GitLab/self-hosted):

**pre-receive** — runs before any refs are updated. Can reject pushes.
**update** — runs once per branch being updated.
**post-receive** — runs after push completes. Good for notifications, deployments.

```bash
#!/bin/bash
# post-receive — trigger deployment
while read oldrev newrev refname; do
  branch="${refname#refs/heads/}"
  if [ "$branch" = "main" ]; then
    echo "Deploying to production..."
    cd /var/www/app && git pull && npm run build && pm2 restart app
  fi
done
```

## Husky — managed hooks for Node.js projects
<!-- bite: 361e3af7-0233-46ed-a758-4ca5e28dc4a5 -->

```bash
# Install
npm install --save-dev husky
npx husky init

# Add hooks
echo "npm run lint" > .husky/pre-commit
echo "npm test" > .husky/pre-push

# Make executable
chmod +x .husky/*
```

## Seeing the two hooks at work
<!-- bite: e876cb35-dcdc-4b2f-b3bd-7d23bf06f899 -->

Steps 1 and 2, three commits tried:

![Three attempts at a commit with core.hooksPath set to .githooks, a bad price abc refused by the pre-commit hook running check-prices.sh, a message stuff refused by the commit-msg hook because it has no type, and a message chore: test hooks let through and committed.](images/git-hooks-only.svg)

## Step 1: a pre-commit hook
<!-- bite: 3e33f7f2-cf83-43f9-a37b-41f20c132c78 -->

Keep hooks in the repository, so they're versioned like everything else:

```bash
mkdir -p .githooks
printf '#!/usr/bin/env bash\nexec ./check-prices.sh\n' > .githooks/pre-commit
chmod +x .githooks/pre-commit
git config core.hooksPath .githooks
```

Test it: change one price to `abc`, then `git commit -am "fix: test"`. It should print `bad price for ...` and make no commit. Put the price back with `git restore prices.csv`.

**Done when:** the bad commit was refused.

## Step 2: a commit-msg hook
<!-- bite: 65b263fa-3a92-4f91-82e6-6433bf31d55e -->

Save as `.githooks/commit-msg` and `chmod +x` it:

```bash
#!/usr/bin/env bash
# commit-msg: the first line must look like "type: subject" or "type(scope): subject".
first=$(head -n1 "$1")
if [[ "$first" =~ ^(Merge|Revert|fixup!|squash!) ]]; then exit 0; fi
if ! [[ "$first" =~ ^(feat|fix|docs|chore|refactor|test|ci|style|perf|build)(\([a-z0-9-]+\))?!?:\ .+ ]]; then
  echo "commit message must start with a type, like 'feat: add suya'"
  echo "got: $first"
  exit 1
fi
```

Git's own merge and revert messages, and `fixup!` commits, are let through. Test: `git commit --allow-empty -m "stuff"` is refused; `git commit --allow-empty -m "chore: test hooks"` works. Then `git reset --hard HEAD~1`, and commit the hooks: `git add .githooks && git commit -m "chore: add pre-commit and commit-msg hooks"`.

**Done when:** "stuff" was refused, and the hooks are committed.

## Your repo so far
<!-- bite: 0f87391d-703e-46ee-82df-f68192fd649d -->

```text
mama-put-menu/                  on feat/sunday-menu
├── .githooks/
│   ├── commit-msg              NEW: Conventional Commits or no commit
│   └── pre-commit              NEW: runs check-prices.sh
├── menu.md                     + Sunday section
└── ...
```

The hooks are committed on `feat/sunday-menu` and switched on with `core.hooksPath`. Nothing is signed yet.

---

## Check your understanding
<!-- bite: 0573c635-79a7-4b5b-b432-2fb0d54afb01 -->

Try each one before you open the answer.

1. <!-- q: mcq id="1d205764" -->
   Which hook runs before a commit is created, so a non-zero exit can stop it?

   - [x] pre-commit
   - [ ] post-commit
   - [ ] post-receive
   - [ ] pre-rebase

   <details><summary>Answer</summary>

   pre-commit. It's the usual place for lint and quick tests. post-commit runs after the commit exists, so it can't stop anything.

   </details>

2. <!-- q: mcq id="d71b70fa" -->
   Hooks in `.git/hooks/` aren't committed, so your teammates don't get them. How do you share them?

   - [ ] Push the `.git` folder
   - [x] Keep them in a folder in the repo, such as `./hooks/`, and run `git config core.hooksPath ./hooks`
   - [ ] Add them to `.gitignore`
   - [ ] Email them to each person

   <details><summary>Answer</summary>

   Commit them in a normal folder and point Git at it with `core.hooksPath`. In Node.js projects, Husky does this setup for you.

   </details>

3. <!-- q: gap id="202d7b96" answers="commit-msg;pre-push" -->
   To check that a commit message follows Conventional Commits, use the ___ hook. To run the full test suite before anything leaves your machine, use the ___ hook.

   <details><summary>Answer</summary>

   commit-msg, then pre-push. commit-msg receives the message file; pre-push runs before `git push` sends anything.

   </details>

4. <!-- q: mcq id="9445c91e" -->
   Which hook runs on the server after a push completes, and is often used to trigger a deployment?

   - [ ] pre-push
   - [ ] pre-receive
   - [x] post-receive
   - [ ] prepare-commit-msg

   <details><summary>Answer</summary>

   post-receive. pre-receive also runs on the server but before refs are updated, so it is the one that can reject a push.

   </details>

## Before moving on
<!-- bite: bc606f9d-1d7f-4618-9a45-1f7e3766573d -->

Hooks run your checks at the moment you commit, so mistakes never reach a push; `core.hooksPath` keeps them in the repository.

**Next:** [[git/28-hooks-and-signing-2|Hooks and Signing 2]]. A hook catches mistakes, but it proves nothing about who made a commit. Next you sign your commits and tags, and ship the menu's first full release.

## Related
<!-- bite: c75623e1-44b4-42f3-8916-19dd0ea84d78 -->

- [[git/28-hooks-and-signing-2|Hooks and Signing 2]] — signing commits and tags, and the 1.0.0 release
- [[git/17-conventions-and-hygiene-1|Conventions and Hygiene 1]] — the rules a pre-commit hook enforces
- [[devops/01-linux/12-bash-scripting|Bash Scripting]] — hooks are just executable scripts
- [[git/22-github-and-ci-2|GitHub and CI 2]] — server-side enforcement when hooks are not enough
- [[git/index|Git course map]]

## About this lesson
<!-- bite: f3de3637-3cc4-4a71-bd9f-d0d6c3de4790 -->

**Level:** Advanced. **Covers:** Automating checks at commit and push time: client-side and server-side hooks, and Husky. Part 1 of 2 on hooks and signing. **Position:** The first half of the last step of the practice repository.
