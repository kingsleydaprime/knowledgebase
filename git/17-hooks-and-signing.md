---
id: f77e854d-2fd4-4cf4-a623-18bd2d21e786
---

# Hooks and Signing

A hook is a small script that Git runs by itself at certain moments, such as just before a commit is saved. Signing is attaching a digital signature to a commit so others can check it really came from you. Hooks catch mistakes early, and signing works like a stamp that proves who made the change.

## Before you start
<!-- bite: 435d1a8f-569b-413d-8f5e-6b0c059c5ae2 -->

You need [[git/16-power-tools|Power Tools]] done: you're on `feat/sunday-menu` with the Sunday menu committed. You need an SSH key (`ls ~/.ssh/id_ed25519.pub`; if it's missing, `ssh-keygen -t ed25519`).

After this lesson you will be able to:

- block a commit with a bad price before it's made;
- reject commit messages that don't follow Conventional Commits;
- sign commits and tags with your SSH key, and see them verified;
- ship the menu's first full release.

## Where we stopped
<!-- bite: 6262e500-d399-419c-8a46-7c7b9453a6f6 -->

The menu is on GitHub with a required check, `v0.3.1` is out, and the Sunday menu is on its own branch. Every check so far runs after you push.

## What Hooks Are
<!-- bite: 6c58990d-a7ec-4a4e-9912-92d9d40c9577 -->

Hooks are scripts that Git runs automatically at specific points in the workflow. They live in `.git/hooks/` as executable files. They're not committed to the repository (`.git/` is excluded) — each developer must set up their own hooks.

To share hooks with a team, store them in a directory like `./hooks/` in the repo and configure Git to use it:

```bash
git config core.hooksPath ./hooks     # Point Git to the shared hooks directory
```

## Client-Side Hooks
<!-- bite: 84b64e20-2cf0-4dbb-aaeb-917536640feb -->

**pre-commit** — runs before a commit is created. Non-zero exit aborts the commit.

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

**post-commit** — runs after commit completes. Notification, logging, etc.

```bash
#!/bin/bash
# Notify on commit
echo "Committed: $(git log -1 --format='%h %s')"
```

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

## Server-Side Hooks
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

## Husky — Managed Hooks for Node.js Projects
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

---

## Signing Commits and Tags
<!-- bite: a709331d-56f4-4f3a-9a0d-5d8d5875ac2b -->

### Why Sign

Signing commits with a GPG key proves that a commit was actually made by the person it claims. Without signing, anyone can set any `user.name` and `user.email` and commit as you. GitHub shows "Verified" badges on signed commits.

### GPG Setup

```bash
# Generate a GPG key
gpg --full-generate-key
# Choose: RSA and RSA, 4096 bits, no expiration (or 2 years)

# List keys
gpg --list-secret-keys --keyid-format LONG

# Output:
# /home/username/.gnupg/secring.gpg
# ----------------------------------
# sec   rsa4096/A1B2C3D4E5F6G7H8 2026-01-01 [SC]
#       FULL-KEY-FINGERPRINT-HERE
# uid   Kingsley Ihemelandu <k@example.com>

# Copy your key ID (the part after rsa4096/)
# In this example: A1B2C3D4E5F6G7H8

# Export public key for GitHub
gpg --armor --export A1B2C3D4E5F6G7H8
# Copy this output and add to GitHub → Settings → SSH and GPG keys

# Configure Git to use the key
git config --global user.signingkey A1B2C3D4E5F6G7H8
git config --global commit.gpgsign true   # Sign all commits
git config --global tag.gpgsign true      # Sign all tags

# Tell GPG which terminal to use
export GPG_TTY=$(tty)
# Add to ~/.bashrc to make permanent
```

### Signing

```bash
# Sign a commit
git commit -S -m "message"     # -S for signing
# With commit.gpgsign = true, -S is automatic

# Sign a tag
git tag -s v1.0.0 -m "Release 1.0.0"

# Verify signatures
git verify-commit HEAD
git verify-tag v1.0.0
git log --show-signature        # Show signature status in log
```

### SSH Signing (Git 2.34+)

```bash
# Use SSH key instead of GPG (simpler)
git config --global gpg.format ssh
git config --global user.signingkey "$(cat ~/.ssh/id_ed25519.pub)"
git config --global commit.gpgsign true

# Verify (requires allowed_signers file)
git config --global gpg.ssh.allowedSignersFile ~/.ssh/allowed_signers
echo "email@example.com $(cat ~/.ssh/id_ed25519.pub)" >> ~/.ssh/allowed_signers
```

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

## Step 3: sign your commits
<!-- bite: e24174a6-b72a-4cc7-a741-a6ce4599192e -->

```bash
git config gpg.format ssh
git config user.signingkey ~/.ssh/id_ed25519.pub
git config commit.gpgsign true
git config tag.gpgsign true
echo "$(git config user.email) $(cat ~/.ssh/id_ed25519.pub)" >> ~/.ssh/allowed_signers
git config gpg.ssh.allowedSignersFile ~/.ssh/allowed_signers
git commit --allow-empty -m "chore: first signed commit"
git log --show-signature -1
```

It should say `Good "git" signature for you@example.com with ED25519 key SHA256:...`. On GitHub, add the same public key under **Settings → SSH and GPG keys** with key type **Signing Key**.

**Done when:** `--show-signature` says Good.

## Step 4: ship 1.0.0
<!-- bite: ca4a4f1b-2392-4b5c-a9ac-b3193d5f19dd -->

Merge the Sunday menu through a pull request, then sign the release tag:

```bash
git push -u origin HEAD
gh pr create --fill --body "Closes #1"
gh pr checks --watch && gh pr merge --merge --delete-branch
git pull
git tag -s v1.0.0 -m "The full Mama Put menu"
git push origin v1.0.0
gh release create v1.0.0 --generate-notes
```

`Closes #1` closes the Sunday-menu issue when the pull request merges. A merge commit made on GitHub is signed by GitHub, so it shows Verified too.

**Done when:** the release page shows `v1.0.0`, issue #1 is closed, and your signed commits show **Verified** on GitHub.

## Your repo so far
<!-- bite: a162f7ff-2c31-4c86-a058-ddef4f7eed5f -->

```text
mama-put-menu/                  on GitHub, v1.0.0
├── .githooks/
│   ├── commit-msg              NEW: Conventional Commits or no commit
│   └── pre-commit              NEW: runs check-prices.sh
├── .github/workflows/check-prices.yml
├── CHANGELOG.md
├── check-prices.sh
├── CONTRIBUTING.md
├── menu.md
├── prices.csv
└── README.md
```

That's the finished project: a public repository with a protected `main`, a required check, hooks, signed commits and a signed `v1.0.0` release.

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

4. <!-- q: open id="fd3e056e" -->
   Anyone can set `user.name` and `user.email` to your name and email. What does signing a commit add, and how does GitHub show it?

   <details><summary>Answer</summary>

   A signature made with your private GPG or SSH key, which only you hold. GitHub checks it against the public key you uploaded and marks the commit as Verified. An unsigned commit with your email proves nothing about who made it.

   </details>

5. <!-- q: mcq id="9445c91e" -->
   Which hook runs on the server after a push completes, and is often used to trigger a deployment?

   - [ ] pre-push
   - [ ] pre-receive
   - [x] post-receive
   - [ ] prepare-commit-msg

   <details><summary>Answer</summary>

   post-receive. pre-receive also runs on the server but before refs are updated, so it is the one that can reject a push.

   </details>

## Before moving on
<!-- bite: 3fc17249-348f-49d3-ae65-58ddb07635d2 -->

Hooks run your checks at the moment you commit, so mistakes never reach a push; `core.hooksPath` keeps them in the repository. Signing proves a commit or tag came from your key.

**Next:** you've finished the course, and the menu is a real repository on GitHub. Put the link in your notes, then use the same habits on your next project from its first commit. If you'd like to see Git from the inside, build it: [[build-your-own-shit/02-your-own-git|Build Your Own Git]]. When something goes wrong later, start at [[git/git-troubleshooting|Git troubleshooting]].

## Related
<!-- bite: c75623e1-44b4-42f3-8916-19dd0ea84d78 -->
- [[git/12-conventions-and-hygiene|Conventions and Hygiene]] — the rules a pre-commit hook enforces
- [[cybersecurity/05-cryptography/05-digital-signatures-and-pki|Digital Signatures and PKI]] — what a GPG signature actually proves
- [[devops/01-linux/12-bash-scripting|Bash Scripting]] — hooks are just executable scripts
- [[git/14-github-and-ci|Git in CI]] — server-side enforcement when hooks are not enough
- [[git/index|Git course map]]

## About this lesson
<!-- bite: f3de3637-3cc4-4a71-bd9f-d0d6c3de4790 -->

- **Not run yet:** the steps haven't been run, so the outputs here are what Git should print, not what it printed. Listed in labs/README.md, "Labs not run yet".

**Level:** Advanced. **Covers:** Automating checks at commit and push time (client-side, server-side, and via Husky), and proving commits are yours with GPG or SSH signatures. **Position:** Lesson 17 of 17, the last step of the practice repository. Needs GitHub, `gh` and an SSH key.
