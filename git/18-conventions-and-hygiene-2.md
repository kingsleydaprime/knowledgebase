---
id: c496da79-c0bc-49e3-adc8-ef56a698f8a0
---

# Conventions and Hygiene 2: Keeping a Repository Clean and Safe

**Repository hygiene is the set of habits that keep a project's history clean and safe: small working commits, merged branches deleted, junk ignored and secrets kept out.**

## Before you start
<!-- bite: ee375cbf-1674-449c-b062-6d3ab9318af6 -->

You need [[git/17-conventions-and-hygiene-1|Conventions and Hygiene 1]] done: four Conventional Commits pushed, and the commit template set.

After this lesson you will be able to:

- clear out merged and stale branches;
- keep junk and secrets out of a repository, and know what to do first when a secret leaks;
- force-push without destroying a teammate's work.

## What hygiene is
<!-- bite: e229208e-28cf-48e5-8b43-2bee1d12ae65 -->

Part 1 made each commit message say what kind of change it is. But what about the commits themselves, the branches piling up beside `main`, and the file that should never have been committed at all?

Hygiene is the habits that keep a repository usable: one change per commit, branches deleted once merged, a `.gitignore` that keeps junk out, force pushes that can't destroy a teammate's work, and a plan for the day a secret leaks.

## Think of it like this
<!-- bite: f38a2cb5-2eab-400b-b250-2509e2cb3e6a -->

Think of a kitchen at the end of service. Wash each pot as you finish with it, throw out what's spoiled and lock the knives away, and tomorrow starts clean. Leave it all for the weekend, and nobody can find anything.

**Where the analogy stops working.** A dirty kitchen can be cleaned in one go. A secret committed to Git stays in the history, and on every copy, even after you delete the file, so changing the secret comes first and cleaning up comes second.

## Where we stopped
<!-- bite: 3950a127-8e64-45fb-a968-eeb91d5131a5 -->

`mama-put-menu` has four new Conventional Commits from part 1, all pushed, and a commit template. Branches from earlier lessons are still lying around, some of them merged long ago.

## Terms used in hygiene
<!-- bite: eba5022f-b872-4492-a411-704d3ab2ceb2 -->

1. **Atomic commit**: A commit holding one logical change. If describing it needs the word and, it probably should be split.
2. **Rotation**: Replacing a secret that may have leaked with a new one, and revoking the old. Deleting the leaked one from history is not enough on its own.

## Commit hygiene
<!-- bite: b8bff462-e602-409a-8d8f-b6cfeb6c1409 -->

**Commit early, commit often** — during development. Then clean up with interactive rebase before sharing. Small commits are easier to review, easier to bisect, and easier to revert.

**Each commit should be atomic** — it should represent one logical change. If you have to use "and" to describe what the commit does, consider splitting it.

**Every commit should leave the code in a working state** — tests pass, app starts, no syntax errors. This makes `git bisect` reliable.

**Never commit directly to main or develop** — always through a branch and PR.

**Never commit secrets** — not even temporarily. If you do, the secret is compromised regardless of whether you delete it later. Rotate the secret immediately, then use `git filter-repo` or BFG Repo-Cleaner to scrub the history.

## Branch hygiene
<!-- bite: 64d1877c-90bc-4707-975d-e780a1d2b16d -->

```bash
# Delete branches after merging
git branch -d feature/done         # Local
git push origin --delete feature/done  # Remote

# Prune stale remote tracking branches
git fetch --prune
git remote prune origin

# Keep feature branches short-lived — hours to days, not weeks
# Long-lived branches → big PRs → hard reviews → painful merges
```

## The .gitignore you always need
<!-- bite: a9e38641-9391-4f61-9140-7f6d9b30c4e3 -->

A `.gitignore` file lists the files Git should never track. This one covers Node.js, Python, and the junk your editor and operating system leave behind.

```bash
# Node.js
node_modules/
dist/
build/
.env
.env.*
!.env.example
*.log
npm-debug.log*
.npm
coverage/
.nyc_output/

# Python
__pycache__/
*.py[cod]
.venv/
venv/
.env
dist/
*.egg-info/
.pytest_cache/

# General
.DS_Store
Thumbs.db
*.swp
*.swo
.idea/
.vscode/
*.log
```

## Force push safety
<!-- bite: 0f8ccfa7-cb16-4b50-bd47-d041a723fe84 -->

```bash
# NEVER:
git push --force origin main       # Can destroy teammates' work

# ALWAYS use instead:
git push --force-with-lease        # Fails if remote has commits you haven't fetched
git push --force-with-lease --force-if-includes  # Even safer (git 2.30+)

# When is force push acceptable:
# - Your own feature branch (no one else has based work on it)
# - After interactive rebase to clean history before PR
# - To fix a botched merge before others pull
```

## Repository health
<!-- bite: df1f683d-bc1d-4d82-8526-4f14881c88bf -->

```bash
# Verify repo integrity
git fsck                           # Check object database

# Optimise the repo
git gc                             # Garbage collect — pack loose objects, prune reflog
git gc --aggressive                # More thorough (slower)
git prune                          # Remove unreachable objects
git repack -ad                     # Repack all objects into one packfile

# Count objects
git count-objects -v

# See repo size
du -sh .git
```

## Security practices
<!-- bite: 18b937a9-80cf-4181-9727-74a7eae3a42b -->

Rotate a committed secret first; cleaning the history comes after. For the cleaning, Git's own manual recommends `git filter-repo` over the old built-in `git filter-branch`, which is slow and easy to get wrong.

```bash
# Step 1: Rotate the secret immediately (assume it's compromised)

# Step 2: Remove it from history, in a fresh clone
# git filter-repo (install: pip install git-filter-repo, or your package manager)
git filter-repo --invert-paths --path path/to/secret.env   # delete the file everywhere
git filter-repo --replace-text passwords.txt               # or replace the secret's text
git remote add origin <url>        # filter-repo removes origin so you can't push by accident
# BFG Repo-Cleaner does the same job, if you have Java:
java -jar bfg.jar --delete-files id_rsa repo.git

# Step 3: Force push all branches and tags
git push origin --force --all
git push origin --force --tags

# Step 4: Tell all contributors to re-clone

# Prevent future secret commits
# Use tools like gitleaks, detect-secrets, or truffleHog as pre-commit hooks
```

## The git config settings that actually matter
<!-- bite: d110f5e3-55b6-442f-bf4c-e7e5ca0898d1 -->

```bash
# Safer defaults
git config --global pull.ff only              # Refuse to merge on pull (must be explicit)
git config --global push.default current      # Push to same-named remote branch
git config --global rebase.autoStash true     # Auto-stash before rebase
git config --global rebase.autoSquash true    # Auto-apply fixup! commits
git config --global merge.conflictstyle zdiff3 # Show merge base in conflicts (Git 2.35+)
git config --global diff.algorithm histogram  # Better diff

# Convenience
git config --global fetch.prune true          # Always prune on fetch
git config --global help.autocorrect 20       # Auto-correct mistyped commands (2s delay)
git config --global core.excludesfile ~/.gitignore_global
```

## Seeing which branches are safe to delete
<!-- bite: 0aa160be-3996-47ee-8576-bd88ecb0d460 -->

The two lists from Step 1, on an example repository, and what `git branch -d` does with each:

![Two branches beside main, add-drinks already merged so it appears in git branch --merged main and git branch -d deletes it, and try-chapman with a commit main doesn't have so it appears in git branch --no-merged main and git branch -d refuses because it is not fully merged.](images/git-branch-hygiene.svg)

## Step 1: branch hygiene
<!-- bite: 01a28b9d-ac28-4192-a594-b40ac8bc79df -->

```bash
git branch --merged main          # branches already in main: safe to delete
git branch --no-merged main       # branches with work main doesn't have
git config --global fetch.prune true
git fetch                         # now also forgets deleted remote branches
```

Delete anything in the `--merged` list except `main` with `git branch -d <name>`.

**Done when:** `git branch` shows only branches with unmerged work, plus `main`.

## Your repo so far
<!-- bite: 7ac62eeb-8b48-4f7b-a560-6bbed90d0eba -->

No new commits in this lesson: `mama-put-menu` has the same files as at the end of part 1. Merged branches are deleted, and `fetch.prune` is on in your global config.

---

## Check your understanding
<!-- bite: 3441ef31-5c15-4ab7-8752-6a18b1625ed2 -->

Try each one before you open the answer.

1. <!-- q: mcq id="0a64c117" -->
   You pushed a commit containing a live API key, and five minutes later pushed another commit deleting it. What must you do first?

   - [ ] Nothing; the key is deleted now
   - [ ] Run BFG to clean the history, then you're safe
   - [x] Rotate the key at once, because it is compromised either way
   - [ ] Make the repository private

   <details><summary>Answer</summary>

   Rotate it. The key is still in the history and may already have been copied. Cleaning the history with BFG and force-pushing comes after, and a pre-commit scanner such as gitleaks helps stop it happening again.

   </details>

2. <!-- q: open id="92621303" -->
   Why should every commit leave the code working, with tests passing and the app starting?

   <details><summary>Answer</summary>

   So `git bisect` works. Bisect checks out commits in the middle of the history and asks whether the bug is there. If some commits don't build or fail for unrelated reasons, you can't tell good from bad and the search breaks down. Working commits are also safe to revert or deploy on their own.

   </details>

3. <!-- q: mcq id="382516b4" -->
   Why keep feature branches short-lived, hours to days rather than weeks?

   - [ ] Git slows down with old branches
   - [x] Long branches turn into big pull requests, hard reviews and painful merges
   - [ ] GitHub deletes branches after a week
   - [ ] Short branches don't need commit messages

   <details><summary>Answer</summary>

   The longer a branch lives, the more `main` moves away from it, so the pull request grows, reviewers struggle and conflicts pile up.

   </details>

4. <!-- q: mcq id="f2b8e5d1" -->
   You rebased your own feature branch and need to push it again. A teammate may have pushed a commit to it since you last fetched. Which push is safest?

   - [ ] `git push --force`
   - [x] `git push --force-with-lease`
   - [ ] `git push --delete`
   - [ ] `git push --tags`

   <details><summary>Answer</summary>

   `git push --force-with-lease`. It refuses if the remote branch has commits you haven't fetched, so you can't wipe out your teammate's work by accident. `--force` overwrites whatever is there.

   </details>

## Before moving on
<!-- bite: 241282bc-b1f4-4fee-a4ec-baebe8f71cf3 -->

Keep each commit to one working change, delete branches once they're merged, keep junk out with `.gitignore`, and force-push only with `--force-with-lease`. When a secret is committed, rotate it first; cleaning the history comes after.

**Next:** [[git/19-branching-strategies-1|Branching Strategies 1]]. You've been branching whenever it felt right. Next you choose a strategy for the menu, write it down, and follow it for one change.

## Related
<!-- bite: de3b77c2-4d30-4b42-a758-c454ad7880cc -->

- [[git/17-conventions-and-hygiene-1|Conventions and Hygiene 1]] — Conventional Commits and the seven rules
- [[git/12-investigating-history-2|Investigating History 2]] — why every commit should leave the code working
- [[git/27-hooks-and-signing-1|Hooks and Signing 1]] — a pre-commit scanner that stops secrets going in
- [[git/index|Git course map]]

## About this lesson
<!-- bite: 21812b02-b6e2-40b8-9c57-72338b66ab05 -->

**Level:** Intermediate. **Covers:** The commit, branch and repository hygiene that keeps a history usable a year later: atomic commits, branch clean-up, `.gitignore`, safe force pushes, repository health, secrets and the config settings that matter. Part 2 of 2 on conventions and hygiene. **Position:** Step 12 of the practice repository continued.
