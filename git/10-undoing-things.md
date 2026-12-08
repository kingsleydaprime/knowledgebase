---
id: c0ced81a-24af-418b-afc6-913900de0832
---

# Undoing Things

This is where most confusion happens. There are multiple ways to undo in Git, and choosing the wrong one can make things worse.

## Before you start
<!-- bite: f6df0631-9887-46f9-bb02-7e1eac0db77b -->

You need [[git/09-investigating-history|Investigating History]] done, and the remotes from [[git/08-remotes-and-collaboration|Remotes and Collaboration]]: this lesson's drill has a shared copy and two laptops, just like yours.

After this lesson you will be able to recover, in under a minute each, from:

- a commit on the wrong branch, a `reset --hard` too far, and a deleted branch;
- a dropped stash and a rebase that lost a commit;
- a force-push over someone else's work.

## Where we stopped
<!-- bite: 87fdc6fd-545d-4950-bb73-2d71b64fa903 -->

`mama-put-menu` has a price checker and a shared copy. This lesson leaves it alone: you break a throwaway copy instead, so your real repository is never where you try a recovery for the first time.

## The Undo Decision Tree
<!-- bite: 0fb459e0-5d78-477e-adf3-a6d06143b5c4 -->

```text
What do you want to undo?
│
├── Unstage a file (keep changes in working directory)
│   └── git restore --staged file.txt
│
├── Discard working directory changes (unrecoverable without stash)
│   └── git restore file.txt
│   └── git checkout -- file.txt  (older syntax)
│
├── Undo the last commit (keep changes staged)
│   └── git reset --soft HEAD~1
│
├── Undo the last commit (keep changes unstaged)
│   └── git reset --mixed HEAD~1  (default)
│   └── git reset HEAD~1
│
├── Undo the last commit (discard changes entirely)
│   └── git reset --hard HEAD~1  (DANGEROUS)
│
├── Undo a commit that has been pushed (safe — adds a new commit)
│   └── git revert HEAD
│   └── git revert a1b2c3d
│
└── Fix the last commit message or add a file
    └── git commit --amend
```

## git reset — The Three Modes
<!-- bite: 73841b44-a954-4962-ac66-01a08e48db61 -->

```bash
# git reset moves HEAD (and the branch) to a different commit
# The difference is what happens to your working directory and index

git reset --soft HEAD~1
# HEAD moves back one commit
# Index: stays as-is (files are staged, ready to recommit)
# Working directory: unchanged
# Use: "I want to redo the last commit differently"

git reset --mixed HEAD~1      # Default mode
# HEAD moves back one commit
# Index: reset to match the new HEAD
# Working directory: unchanged (changes show as unstaged)
# Use: "I want to un-commit and un-stage my last commit's changes"

git reset --hard HEAD~1
# HEAD moves back one commit
# Index: reset to match the new HEAD
# Working directory: reset to match the new HEAD (CHANGES LOST)
# Use: "I want to completely discard my last commit and its changes"
# WARNING: Working directory changes are permanently lost (unless stashed)

# Reset a specific file (doesn't move HEAD)
git reset HEAD file.txt       # Unstage file (index reset to HEAD, working dir unchanged)
git reset a1b2c3d file.txt    # Reset file in index to a specific commit
```

## git revert — Safe Undo for Shared History
<!-- bite: fff6ad80-4249-48be-a59d-5d834fed79db -->

`git revert` creates a new commit that undoes the changes of a previous commit. The old commit remains in history — nothing is rewritten. This is the **only safe way to undo commits that have been pushed to a shared branch**.

```bash
git revert HEAD                # Revert last commit
git revert a1b2c3d             # Revert a specific commit
git revert HEAD~3..HEAD        # Revert last 3 commits (one revert commit each)
git revert -n HEAD~3..HEAD     # Stage reverts without committing (then commit once)
git revert --no-edit HEAD      # Don't open editor for message
git revert -m 1 merge-commit   # Revert a merge commit (1 = keep first parent's changes)
```

## Restoring Files
<!-- bite: ffd72d6b-0891-4c25-b3cd-c5d402f256d8 -->

```bash
# Restore file to state at HEAD
git restore file.txt                        # Modern syntax
git checkout -- file.txt                    # Old syntax

# Restore file to state at specific commit
git restore --source HEAD~2 file.txt
git restore --source a1b2c3d file.txt

# Restore file from another branch
git restore --source feature file.txt

# Restore deleted file
git restore deleted-file.txt                # If deletion is unstaged
git restore --staged deleted-file.txt       # If deletion is staged
```

## Recovering Lost Commits
<!-- bite: 3a61359e-dc9b-4682-9b01-3601fca14cf7 -->

If you did `git reset --hard` and lost commits, or if you deleted a branch — the commits aren't gone immediately. Git keeps them in the reflog for 30 days (90 days for unreachable commits with `gc.reflogExpireUnreachable`).

See **The Reflog — Your Safety Net** below.

---

## The Reflog — Your Safety Net
<!-- bite: 7dd4ebcc-4cdc-48e8-8026-fb868c271f5e -->

### What the Reflog Is

The reflog (reference log) records every time HEAD or a branch ref moves — commits, checkouts, resets, rebases, merges. It's local only (not pushed to remotes) and is the single most important tool for recovering from mistakes.

```bash
git reflog                     # Show reflog for HEAD
git reflog show main           # Reflog for main branch
git reflog show --all          # All reflogs
git reflog expire              # Normally runs automatically; cleans old entries

# Reflog output:
# a1b2c3d HEAD@{0}: commit: feat: add login
# b2c3d4e HEAD@{1}: rebase: fast-forward
# c3d4e5f HEAD@{2}: checkout: moving from main to feature
# d4e5f6g HEAD@{3}: reset: moving to HEAD~1
```

### Recovering with Reflog

```bash
# Scenario: you did git reset --hard and lost commits
git reflog                     # Find the SHA of the lost commit
git reset --hard a1b2c3d       # Reset to it
# Or: create a branch at that point
git branch recovered-work a1b2c3d

# Scenario: you deleted a branch
git reflog                     # Find the last commit SHA that was on the branch
git checkout -b recovered-branch a1b2c3d

# Scenario: rebase went wrong
git reflog                     # Find the SHA before the rebase started
git reset --hard HEAD@{5}      # Go back to before the rebase

# Scenario: merge was a mistake
git reflog
git reset --hard ORIG_HEAD     # Git saves the pre-merge position in ORIG_HEAD
```

### Finding a Lost Commit's SHA

```bash
git fsck --lost-found          # Find all unreachable objects
ls .git/lost-found/commit/     # SHA files for each lost commit
git show sha                   # Inspect each one
git cat-file -p sha            # See commit details
```

---

## Stashing
<!-- bite: c1454cef-3db8-4949-8939-ef95ba9b7b92 -->

### Basic Stashing

```bash
git stash                      # Stash tracked modifications and staged changes
git stash push -m "message"    # Stash with a description
git stash -u                   # Also stash untracked files
git stash -a                   # Also stash ignored files
git stash list                 # List all stashes
git stash show                 # Show summary of latest stash
git stash show -p              # Show diff of latest stash
git stash show stash@{2}       # Show specific stash

git stash pop                  # Apply latest stash and delete it
git stash apply                # Apply latest stash but keep it
git stash apply stash@{2}      # Apply specific stash
git stash drop                 # Delete latest stash
git stash drop stash@{2}       # Delete specific stash
git stash clear                # Delete all stashes

# Create a branch from a stash
git stash branch feature stash@{1}   # Create branch, apply stash, drop stash
```

### Partial Stashing

```bash
git stash -p                   # Interactively stash specific hunks (like git add -p)
git stash push -- file.txt     # Stash only a specific file
git stash push path/to/dir/    # Stash only a directory
```

### When to Stash vs When to Commit

```text
Use stash when:
- You need to switch context quickly and changes aren't ready to commit
- You want to test something on a clean working directory
- You need to pull but have uncommitted changes

Use a WIP commit instead when:
- Changes will be gone for more than a few hours
- You're switching machines
- Stash history gets complicated

WIP commit approach:
git add -A && git commit -m "WIP: [description]"
# Later: git reset HEAD~1 to un-commit
```

## Step 1: set up the drill
<!-- bite: 5a0ed7a3-e309-4794-89de-4664ad5e0429 -->

```bash
cd ~/git-practice
curl -O https://raw.githubusercontent.com/kingsleydaprime/knowledgebase/main/git/data/make-drill.sh
bash make-drill.sh
cd drill/you
git lg
```

You should see four commits on `main` (pushed to `drill/remote.git`) and a local branch `add-drinks` with two more. `drill/ada` is Ada's laptop, in step with `main`.

Each step below: cause the disaster, look at the damage, recover, check. If a step goes badly wrong, delete `drill` and run the script again.

**Done when:** `git lg` matches that description.

## Step 2: committed on the wrong branch
<!-- bite: cadadca5-51a1-4656-9c70-dbc3ae768538 -->

**Cause it:** on `main`, add `- Egusi` to `menu.md` and `git commit -am "Add egusi"`. It was meant for a new branch.

**Recover:**

```bash
git branch add-egusi          # a label on the commit, so it's kept
git reset --hard HEAD~1       # main back one commit
git switch add-egusi
```

This is safe because the commit wasn't pushed.

**Done when:** on `main`, `git status` says `up to date with 'origin/main'`, and `git log --oneline -1 add-egusi` shows "Add egusi".

## Step 3: reset --hard too far
<!-- bite: 2c059693-ff6c-41ab-a9a7-9946c9216bec -->

**Cause it:**

```bash
git switch main
git reset --hard HEAD~2       # two pushed commits gone from main
git log --oneline             # only two commits left
```

**Recover:** the reflog remembers where `HEAD` was before.

```bash
git reflog                    # HEAD@{1}: the commit before the reset
git reset --hard HEAD@{1}
```

**Done when:** `git log --oneline -1` matches `git log --oneline -1 origin/main`.

## Step 4: deleted a branch
<!-- bite: 3de78ea9-1eff-4c37-9c7e-eaaece4ee93c -->

**Cause it:**

```bash
git branch -D add-drinks      # Deleted branch add-drinks (was 1a2b3c4).
```

`-D` deletes even though the branch was never merged. Its two commits now have no name.

**Recover:** use the hash Git just printed.

```bash
git branch add-drinks 1a2b3c4
```

If that line has scrolled away, `git reflog` still lists `checkout: moving from add-drinks` with the hash, as long as you'd switched to the branch at some point.

**Done when:** `git log --oneline main..add-drinks` shows "Add zobo" and "Add chapman".

## Step 5: dropped a stash
<!-- bite: ff7f411b-55f3-4c78-be87-3fc03c9dc92c -->

**Cause it:** add `- Moi moi` to `menu.md`, then:

```bash
git stash
git stash drop                # Dropped refs/stash@{0} (9f8e7d6...)
```

**Recover:** the stash is a commit, and the hash was in that message.

```bash
git stash apply 9f8e7d6
```

If you lost the message, `git fsck --no-reflog | grep commit` lists unreachable commits; a stash shows up as one of them.

**Done when:** `git diff` shows the moi moi line again. Then `git restore menu.md`.

## Step 6: a rebase that lost a commit
<!-- bite: 3a5e98eb-d6ff-48f3-ae69-79ea642e7feb -->

**Cause it:**

```bash
git switch add-drinks
git rebase -i main
```

In the todo list, delete the `pick ... Add chapman` line, save. The rebase succeeds, and chapman is gone.

**Recover:** before a rebase, Git saves where the branch was as `ORIG_HEAD`.

```bash
git reset --hard ORIG_HEAD
```

`git reflog add-drinks` would also show the old tip, as `add-drinks@{1}`.

**Done when:** `git log --oneline main..add-drinks` shows both commits again.

## Step 7: force-pushed over Ada
<!-- bite: 3eee9d73-eb20-4ee1-98bb-d73d67098d68 -->

**Cause it:** Ada pushes, then you force-push without fetching.

```bash
cd ../ada && printf -- '- Suya\n' >> menu.md && git commit -am "Add suya" && git push
cd ../you && git switch main
printf 'Open 10am to 8pm.\n' >> menu.md && git commit -am "Add hours"
git push --force              # Ada's "Add suya" is gone from the remote
```

**Recover:** Ada still has her commit. In `../ada`: `git fetch`, `git rebase origin/main`, `git push`. Then in `you`: `git pull`.

**Prevent:** make another commit in `ada` and push it, commit in `you`, and try `git push --force-with-lease`. It should refuse with `stale info`, because the remote moved since you last fetched.

**Done when:** `git log --oneline origin/main` in `you` has both "Add suya" and "Add hours", and you've seen `--force-with-lease` refuse.

## Your repo so far
<!-- bite: 34b54f77-daef-426e-916e-b1bd89ef847a -->

No change to `mama-put-menu`. In `~/git-practice/drill`, you broke and recovered six things. Delete it, run `make-drill.sh` again next week, and time yourself: the goal is under a minute each.

---

## Check your understanding
<!-- bite: 58a2ae78-4f8c-4fd3-80ff-9031773e1f73 -->

Try each one before you open the answer.

1. <!-- q: mcq id="a6b1bac4" -->
   You committed too early and want to undo the last commit, keeping its changes staged so you can recommit them differently. Which command?

   - [x] `git reset --soft HEAD~1`
   - [ ] `git reset --mixed HEAD~1`
   - [ ] `git reset --hard HEAD~1`
   - [ ] `git revert HEAD`

   <details><summary>Answer</summary>

   `--soft`. It moves HEAD back and leaves both the index and your files alone, so everything is still staged. `--mixed` unstages the changes, and `--hard` throws them away.

   </details>

2. <!-- q: mcq id="f93f93c3" -->
   A bad commit was pushed to `main` an hour ago and three teammates have already pulled. How do you undo it?

   - [ ] `git reset --hard HEAD~1`, then force-push
   - [x] `git revert <sha>`, then push
   - [ ] `git commit --amend`
   - [ ] Delete the branch and push it again

   <details><summary>Answer</summary>

   `git revert`. It adds a new commit that undoes the bad one, so no history is rewritten and your teammates' copies stay valid. Resetting and force-pushing would rewrite history they already have.

   </details>

3. <!-- q: gap id="96ed726f" answers="index;working directory|working tree" -->
   `git reset --mixed HEAD~1` moves HEAD back one commit and resets the ___ to match it, but leaves the ___ unchanged, so the changes show as unstaged.

   <details><summary>Answer</summary>

   The index, then the working directory. `--mixed` is the default mode of `git reset`.

   </details>

4. <!-- q: mcq id="628d99d4" -->
   You ran `git reset --hard HEAD~3` and lost three commits you needed. What is the first thing to look at?

   - [ ] `git log`
   - [x] `git reflog`
   - [ ] `git stash list`
   - [ ] Nothing; they are gone for good

   <details><summary>Answer</summary>

   The reflog. It records every move of HEAD, including where it was before the reset. Find that SHA and run `git reset --hard <sha>` or `git branch recovered <sha>`. Unreachable commits stay recoverable for weeks before garbage collection.

   </details>

5. <!-- q: mcq id="74da0d61" -->
   What is the difference between `git stash pop` and `git stash apply`?

   - [ ] `pop` applies all stashes, `apply` only the newest
   - [x] `pop` applies the newest stash and deletes it; `apply` applies it and keeps it
   - [ ] `apply` also stashes untracked files
   - [ ] There is no difference

   <details><summary>Answer</summary>

   `pop` = apply then drop. `apply` keeps the stash in the list, which is handy if you want to apply it to more than one branch.

   </details>

6. <!-- q: open id="6097aced" -->
   Your changes need to wait for two days while you work on something urgent on another branch. Why does the lesson suggest a WIP commit instead of a stash here?

   <details><summary>Answer</summary>

   Stashes are easy to lose track of over days: the list grows, the names are vague, and they live only on this machine. A WIP commit sits on its own branch where you'll find it, and you can push it. When you come back, `git reset HEAD~1` turns it back into uncommitted changes.

   </details>

## Before moving on
<!-- bite: b61db532-559c-467e-983c-b1fab1fc587e -->

Almost nothing in Git is lost straight away: a commit with no branch still exists, and the reflog, `ORIG_HEAD` and the hashes Git prints lead back to it. The one real loss is someone else's pushed work, which is why `--force-with-lease` exists.

**Next:** [[git/11-tags-and-versioning|Tags and Versioning]]. You can now get back to any commit. Next you give the important ones permanent names: the menu's first release, `v0.1.0`.

## Related
<!-- bite: 310dff3d-de2c-47d5-ba99-bc5b575fb2c2 -->
- [[git/git-troubleshooting|Troubleshooting]] — the symptom-first version of this note
- [[git/03-the-three-trees|The Three Trees]] — `reset --soft/--mixed/--hard` maps exactly onto them
- [[git/01-how-git-works|How Git Actually Works]] — why nothing is really gone until `gc` runs
- [[git/index|Git course map]]

## About this lesson
<!-- bite: 6ec3bfca-8150-40d2-8697-2c83914fe5e6 -->

- **Not run yet:** the steps haven't been run, so the outputs here are what Git should print, not what it printed. Listed in labs/README.md, "Labs not run yet".

**Level:** Intermediate. **Covers:** Where most Git confusion lives. A decision tree first, then `reset` vs `revert` vs `restore`, the reflog as a safety net, and stashing. **Position:** Lesson 10 of 17, step 10 of the practice repository (the disaster drill, in a throwaway `drill/`). Scenario script: `git/data/make-drill.sh`.
