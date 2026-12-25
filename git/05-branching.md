---
id: 97a54d0f-e435-467d-bdf0-ed674a82217c
---

# Branching

**A branch in Git is a separate line of work inside the same project, so you can try a change without touching the main version.**

## Before you start
<!-- bite: a25eb0ed-b802-4570-8991-031ca912accc -->

You need [[git/04-the-three-trees|The Three Trees]] done: `mama-put-menu` has six commits on `main` and a clean working tree.

After this lesson you will be able to:

- make a branch, commit on it and switch between branches;
- read a forked history in `git lg`;
- get into and out of a detached HEAD on purpose.

## What a branch is
<!-- bite: 4a99cdb5-c439-469e-8644-f595d0bca351 -->

Every commit so far went straight onto `main`, so a failed experiment would have changed the menu everyone gets. What if a line of work could live beside `main` until it is ready, and the files in your folder switch to match whichever line you are standing on? That separate line is a branch.

When the change is ready, you bring it back in. The next two lessons are about how that bringing-back works.

## Think of it like this
<!-- bite: 4e8d4285-5b53-4f5b-9303-86e50b106ee4 -->

Think of writing a draft essay on a copy of your notes, so the clean copy stays safe until you are happy with the draft. You can scribble, rearrange and even abandon the copy without touching the original.

**Where the analogy stops working.** A paper copy is a full duplicate; a branch here is only a name pointing at a commit, so making one copies no files at all.

## Where we stopped
<!-- bite: d38c353f-69fa-4594-bdd8-4eceb34bc62b -->

Six commits on `main`; `menu.md` and `prices.csv` hold the everyday menu. Nothing has been tried on the side yet.

## Terms used in branching
<!-- bite: 3fd59ca2-0bb0-433c-9bb2-c977cc3d6efb -->

1. **Branch**: A name pointing at a commit. Commits made while you are on it move it forward.
2. **Current branch**: The branch HEAD points at, the one you are standing on. Switching branches rewrites your folder to match its last commit.
3. **Tracking branch**: A tracking branch is also known as an **upstream branch**. It is a local branch with a relationship to a remote branch, so it knows where to push and pull by default.
4. **Detached HEAD**: The state where HEAD points directly at a commit ID, not at a branch. New commits belong to no branch until you make one there.
5. **Diverged branches**: Two branches that each have commits the other does not, since a shared base commit. Their histories have forked.

## Branch commands
<!-- bite: e8597352-2978-4bc9-a01c-830ddd3da1c5 -->

```bash
git branch                     # List local branches
git branch -r                  # List remote tracking branches
git branch -a                  # List all branches (local + remote)
git branch -v                  # Branches with last commit message
git branch -vv                 # Branches with upstream tracking info
git branch feature             # Create branch (stay on current branch)
git branch -d feature          # Delete merged branch
git branch -D feature          # Force delete (even if unmerged)
git branch -m old-name new-name  # Rename branch
git branch -m new-name         # Rename current branch
git branch --merged            # Branches merged into current
git branch --no-merged         # Branches not yet merged

# Switching branches
git checkout branch-name       # Switch to branch
git checkout -b branch-name    # Create and switch
git checkout -b feature origin/feature  # Create tracking an existing remote branch
git switch branch-name         # Modern syntax (git 2.23+)
git switch -c branch-name      # Modern: create and switch
git switch -                   # Switch to previous branch

# Create branch from specific point
git checkout -b feature main          # Branch from main
git checkout -b feature v1.2.0        # Branch from tag
git checkout -b feature a1b2c3d       # Branch from a commit ID
```

## Tracking branches
<!-- bite: 71af2e5d-4315-485f-88da-fa2b485b22f3 -->

A tracking branch is a local branch that has a relationship with a remote branch. It knows where to push and pull by default.

```bash
# Set upstream for an existing branch
git branch --set-upstream-to=origin/main main
git branch -u origin/feature feature

# Push and set upstream in one command
git push -u origin feature      # -u sets the upstream

# See tracking info
git branch -vv
# * main    a1b2c3d [origin/main] feat: add auth
#   feature b2c3d4e [origin/feature: ahead 2] feat: user profile

# ahead N  — you have N commits not pushed
# behind N — remote has N commits not pulled
# ahead 2, behind 1 — diverged (need to merge or rebase)
```

## Detached HEAD
<!-- bite: 6c8b4f41-9763-4494-920b-911524378a78 -->

Detached HEAD means HEAD points directly to a commit ID, not to a branch. Any commits you make won't belong to any branch and can be garbage-collected.

```bash
git checkout a1b2c3d            # Detach HEAD at this commit
git checkout v1.2.0             # Detach HEAD at a tag
git log --oneline HEAD~5..HEAD  # Look around without detaching

# If you made commits in detached HEAD and want to keep them:
git branch new-branch           # Create branch at current position
# Or:
git checkout -b new-branch      # Create and switch
```

## Step 1: a branch for drinks
<!-- bite: 4331a301-6068-4ee4-b6ca-048bc32c8e3a -->

```bash
git switch -c add-drinks
printf '\n## Drinks\n\n- Zobo\n- Chapman\n' >> menu.md
printf 'zobo,300\nchapman,800\n' >> prices.csv
git commit -am "Add drinks"
git lg
```

The top line should read like `* 7c1d2e3 (HEAD -> add-drinks) Add drinks`, with `(main)` one line below it: the new branch is one commit ahead.

**Done when:** `git lg` shows `add-drinks` one commit above `main`.

## Step 2: switch and watch the file change
<!-- bite: a81c49c9-aeb1-4432-aff7-4389965aa2ab -->

```bash
git switch main
cat menu.md          # no Drinks section
git switch add-drinks
cat menu.md          # Drinks are back
```

Switching changes the files in your folder to match the branch's last commit. Nothing was lost: the drinks commit was there the whole time.

**Done when:** you've seen the Drinks section disappear and come back.

## Step 3: a second branch, so history forks
<!-- bite: e5c55e39-6b6e-4d39-b3ef-fa690867c9ba -->

```bash
git switch main
git switch -c weekend-hours
printf '\nOpen Saturdays 10am to 8pm. Closed Sundays.\n' >> README.md
git commit -am "Add weekend opening hours"
git lg
git branch
```

`git lg` should now draw a fork: `add-drinks` and `weekend-hours` both grow out of the same `main` commit. `git branch` lists three branches with a `*` beside `weekend-hours`.

**Done when:** you can point at the commit where the two branches split.

## Step 4: a detached HEAD on purpose
<!-- bite: c3b3e227-b318-460a-bd99-021f990db818 -->

```bash
git switch --detach HEAD~2
git status            # HEAD detached at ...
cat menu.md           # the menu two commits ago
git switch main
```

In detached HEAD you're looking at a commit with no branch name attached. Commits made here would belong to no branch; [Detached HEAD](#detached-head) shows how to keep them if you do make some.

**Done when:** you've seen `HEAD detached at` and got back to `main`.

## Seeing the fork and a detached HEAD
<!-- bite: e27b6313-c4ca-4a00-bc56-957f12c7cb6e -->

The fork you built in Step 3, plus the detached state from Step 4:

![A graph where add-drinks and weekend-hours each have one commit growing from the same base commit on main, and a separate detached HEAD box showing HEAD holding that base commit directly with no branch name.](images/git-branch-divergence.svg)

## Your repo so far
<!-- bite: 11dfe3a5-58b2-496c-a11d-60ce04c0bdf5 -->

```text
main            6 commits
├── add-drinks      +1  Add drinks
└── weekend-hours   +1  Add weekend opening hours
```

Three branches. Files on `main` are unchanged from [[git/04-the-three-trees|lesson 04]].


---

## Check your understanding
<!-- bite: 0ec0a2fc-74ff-43fe-9364-78c846967aa5 -->

Try each one before you open the answer.

1. <!-- q: exact id="bb772af9" answer="git switch -c login-page" accept="git checkout -b login-page" -->
   What single command creates a branch called `login-page` and switches to it, using the modern syntax?

   <details><summary>Answer</summary>

   `git switch -c login-page`. The older form is `git checkout -b login-page`.

   </details>

2. <!-- q: mcq id="ded0af1e" -->
   `git branch -vv` shows `feature b2c3d4e [origin/feature: ahead 3, behind 1]`. What does this mean?

   - [ ] You have 3 unpushed commits and the remote has no new ones
   - [x] You have 3 commits the remote doesn't, and the remote has 1 you don't, so the branches have diverged
   - [ ] The remote is 3 commits ahead of you
   - [ ] There are 3 merge conflicts

   <details><summary>Answer</summary>

   Diverged. Ahead 3 means three local commits not pushed; behind 1 means one remote commit not pulled. You need to merge or rebase before you can push normally.

   </details>

3. <!-- q: mcq id="7f63532f" -->
   You try `git branch -d experiment` and Git refuses, saying the branch isn't fully merged. What does `git branch -D experiment` do differently?

   - [ ] It merges the branch first, then deletes it
   - [x] It deletes the branch anyway, even though its commits aren't merged anywhere
   - [ ] It deletes the remote branch too
   - [ ] It only renames the branch

   <details><summary>Answer</summary>

   `-D` force-deletes. The unmerged commits then belong to no branch. They can still be found in the reflog for a while, but make sure you don't need them.

   </details>

4. <!-- q: open id="a5c4dd2a" -->
   You checked out an old commit with `git checkout a1b2c3d`, made two commits, and want to keep them. Why are they at risk, and what do you do?

   <details><summary>Answer</summary>

   This is detached HEAD: HEAD points straight at a commit, not at a branch, so the new commits belong to no branch. Switch away and nothing points at them, and Git can eventually garbage-collect them. Run `git branch keep-this` (or `git switch -c keep-this`) while you're still there, so a branch points at them.

   </details>

5. <!-- q: exact id="b0737168" answer="git push -u origin search" accept="git push --set-upstream origin search" -->
   You created a local branch called `search`. What command pushes it to `origin` and sets it as the upstream, so later plain `git push` and `git pull` know where to go?

   <details><summary>Answer</summary>

   `git push -u origin search`. The `-u` sets the upstream (tracking) relationship.

   </details>

## Before moving on
<!-- bite: e916ac0f-5e75-419f-9674-8ae9905739c6 -->

A branch is a name pointing at a commit, and `HEAD` says which branch you're on. Making a branch costs nothing; switching rewrites your folder to match that branch.

**Next:** [[git/06-how-git-works|How Git Actually Works]]. You've made commits and branches for three lessons. Next you open `.git` and see what those commands actually wrote: why a branch costs nothing, and why an unchanged file is stored only once.

## Related
<!-- bite: 0d3ad197-2135-45e0-b10b-a463ce2cedaa -->

- [[git/07-merging|Merging]] — bringing a branch back
- [[git/19-branching-strategies-1|Branching Strategies 1]] — the team patterns these commands serve
- [[git/10-remotes-and-collaboration|Remotes and Collaboration]] — where tracking branches point
- [[git/index|Git course map]]

## About this lesson
<!-- bite: df9a04c9-5fa2-436d-baeb-bec77ca24f82 -->

**Level:** Beginner. **Covers:** Creating, listing, switching and deleting branches; tracking branches and what `ahead`/`behind` mean; and how to get out of a detached HEAD. **Position:** Step 4 of the practice repository.
