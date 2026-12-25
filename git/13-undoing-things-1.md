---
id: c0ced81a-24af-418b-afc6-913900de0832
---

# Undoing Things 1: Reset, Revert and Restore

**Undoing in Git means moving HEAD back to an earlier commit, restoring files from a commit, or adding a new commit that cancels an old one.**

## Before you start
<!-- bite: f6df0631-9887-46f9-bb02-7e1eac0db77b -->

You need [[git/12-investigating-history-2|Investigating History 2]] done, and the remotes from [[git/10-remotes-and-collaboration|Remotes and Collaboration]]: this lesson's drill has a shared copy and two laptops, just like yours.

After this lesson you will be able to:

- choose between reset, revert and restore by what should happen to your changes;
- say what each reset mode does to the staging area and your files;
- move a commit made on the wrong branch to a new one.

## What undoing is
<!-- bite: 9688d6e0-cdf9-4495-b993-5f675f18dc1a -->

There are several ways to undo in Git, and they look alike until they differ in what happens to your staged changes and your files: one keeps them, one unstages them, and one deletes them for good. Most confusion comes from reaching for a command before deciding which of those outcomes you actually want.

This lesson separates resetting, reverting and restoring by that outcome, then starts a drill on a throwaway copy, where you fix your first mistake.

## Think of it like this
<!-- bite: e87fdef1-6470-4e5b-ba04-1594248c4ac0 -->

Think of rewinding a tape to replay a scene. Soft is rewinding the counter but keeping the tape threaded ready to re-record, mixed is rewinding and ejecting so the tape sits loose, and hard is rewinding and recording blank over it.

**Where the analogy stops working.** A rewound tape is gone; Git keeps reflog entries and unreachable commits for weeks, so even the hard version is often recoverable. The real danger is overwriting work somebody else already has.

## Where we stopped
<!-- bite: 87fdc6fd-545d-4950-bb73-2d71b64fa903 -->

`mama-put-menu` has a price checker and a shared copy. This lesson leaves it alone: you break a throwaway copy instead, so your real repository is never where you try a recovery for the first time.

## Terms used in undoing things
<!-- bite: 6d66aa7a-31f2-4aaf-8ce6-9ea0e6767338 -->

1. **Soft reset**: `git reset --soft` moves HEAD and the branch back, leaving the staging area and your files alone. The change stays staged.
2. **Mixed reset**: `git reset --mixed`, the default, moves HEAD back and resets the staging area to match it, leaving your files unchanged. The change shows as unstaged.
3. **Hard reset**: `git reset --hard` moves HEAD back and resets both the staging area and your files to match. Uncommitted changes are lost.
4. **Revert**: Adding a new commit that undoes an earlier commit's changes. Nothing is rewritten, so it is the safe undo for shared history.

## The undo decision tree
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

## git reset — the three modes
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

## Seeing the three reset modes
<!-- bite: 37695511-28a0-4f60-965e-27c14978dc9b -->

One commit back, three different endings for its change:

![Three boxes for resetting the same last commit, soft keeping the change staged, mixed leaving it unstaged in the folder, and hard throwing it away, all with HEAD moved back, plus the reflog remembering the tip from before the reset.](images/git-reset-modes.svg)

## git revert — safe undo for shared history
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

## Restoring files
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

## Your drill so far
<!-- bite: 4ef03454-be92-4a12-ac94-e4546ba6bda7 -->

No change to `mama-put-menu`. In `~/git-practice/drill/you`, `main` is back in step with `origin/main`, and the egusi commit sits on its own branch, `add-egusi`. Keep the `drill` folder: part 2 carries on in it.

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

   `--soft`. It moves HEAD back and leaves both the staging area and your files alone, so everything is still staged. `--mixed` unstages the changes, and `--hard` throws them away.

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

   The staging area, then the working directory. `--mixed` is the default mode of `git reset`.

   </details>

4. <!-- q: mcq id="3c8e1f72" -->
   You ran `git add prices.csv` by mistake. You want it out of the staging area, but you want to keep your edits in the file. Which command?

   - [x] `git restore --staged prices.csv`
   - [ ] `git restore prices.csv`
   - [ ] `git reset --hard`
   - [ ] `git revert prices.csv`

   <details><summary>Answer</summary>

   `git restore --staged prices.csv`. It unstages the file and leaves your edits alone. Without `--staged`, `git restore` throws away the edits in the file, and `reset --hard` throws away every uncommitted change.

   </details>

## Before moving on
<!-- bite: 01fd728c-2929-4786-89f9-6b024c7c0e75 -->

Reset moves the branch back and decides what happens to your changes: soft keeps them staged, mixed unstages them, hard throws them away. Revert undoes a pushed commit with a new commit, so nobody's history is rewritten.

**Next:** [[git/14-undoing-things-2|Undoing Things 2]]. You moved `main` back one commit on purpose. But what if you move it back too far by mistake, delete a branch, or drop a stash? Next you get all of those back with the reflog, in the same drill.

## Related
<!-- bite: 310dff3d-de2c-47d5-ba99-bc5b575fb2c2 -->

- [[git/14-undoing-things-2|Undoing Things 2]] — the reflog, stashing and the rest of the drill
- [[git/04-the-three-trees|The Three Trees]] — `reset --soft/--mixed/--hard` maps exactly onto them
- [[git/git-troubleshooting|Troubleshooting]] — the symptom-first version of this note
- [[git/index|Git course map]]

## About this lesson
<!-- bite: 6ec3bfca-8150-40d2-8697-2c83914fe5e6 -->

**Level:** Intermediate. **Covers:** Where most Git confusion lives: a decision tree first, then `reset` vs `revert` vs `restore`. Part 1 of 2 on undoing things. **Position:** Step 10 of the practice repository (the disaster drill, in a throwaway `drill/`).
