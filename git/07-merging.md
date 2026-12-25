---
id: a6c85929-128a-48ae-be4f-62de6404a892
---

# Merging

**Merging is joining the work from one branch into another, so both sets of changes end up together.**

## Before you start
<!-- bite: 760a69d1-52c6-4254-8946-13994bc95c42 -->

You need [[git/05-branching|Branching]] done: `main` plus `add-drinks` and `weekend-hours`, one commit each. Your `merge.conflictstyle` should be `zdiff3` (or `diff3`) from [[git/01-installing-and-setting-up-git-1|Installing and Setting Up Git 1]].

After this lesson you will be able to:

- do a fast-forward merge and a three-way merge, and tell them apart in `git lg`;
- resolve a conflict by reading all three versions;
- abort a merge you don't want to finish.

## What merging is
<!-- bite: bbb53fe0-f4ce-4bd0-a756-96b888ba4a07 -->

`add-drinks` and `weekend-hours` are finished, sitting beside `main` with one new commit each. Bringing that work into `main` sounds simple until `main` moves too: then Git has to combine two histories, and when both changed the same lines it stops and asks you to choose. Joining one branch into another is merging, and that asking is a merge conflict.

## Think of it like this
<!-- bite: aad36c9e-fde6-486d-9817-718231577ca1 -->

Think of two cooks writing changes on the same recipe card in different kitchens. If one fixes the spelling and the other adds a price, both notes fit on the card. If both rewrite the same line with different prices, a person has to read both and decide the one line.

**Where the analogy stops working.** Git combines changes by comparing each side with the version both branches started from, so far-apart edits to the same file combine without asking anyone.

## Where we stopped
<!-- bite: 01f50d6e-ef78-495c-bfb1-a7e454fe7193 -->

`main` has six commits. `add-drinks` and `weekend-hours` each have one more, and they forked from the same `main` commit.

## Terms used in merging
<!-- bite: 8e8ba696-2d3f-4149-9aaa-5e9179c37b7c -->

1. **Merge**: Joining the work from one branch into another. The result holds both sets of changes, either by moving a pointer or by a new merge commit.
2. **Merge base**: The merge base is also known as the **common ancestor**. It is the newest commit both branches share, the version each side changed from.
3. **Fast-forward merge**: A merge where the target branch has not moved since branching, so Git simply moves its pointer up to the other tip. No merge commit is needed.
4. **Three-way merge**: A merge of diverged branches, done in three parts: find the merge base, compare each side with it, and apply both sets of changes.
5. **Merge conflict**: The stop Git reaches when both sides changed the same lines since the merge base. It shows every version and waits for you to choose.
6. **Squash merge**: Applying all of a branch's changes as one uncommitted change, then committing them yourself as a single commit. No merge commit is made.

## What merge does
<!-- bite: f45c4e7c-3a1a-4475-a784-97189654154e -->

Merge takes two branch tips and creates a new commit that has both as parents. The new commit's tree represents the combined state of both branches. Git's merge algorithm finds the common ancestor (merge base) and applies changes from both sides.

```text
Before:          After merge:
     A---B---C  feature        A---B---C  feature
    /                         /           \
D---E---F---G  main      D---E---F---G---H  main
                                           ↑
                                     merge commit
                                     (two parents: C and G)
```

## Fast-forward merge
<!-- bite: 633ac79b-7177-417b-9f5a-6b6603c841d1 -->

If the target branch hasn't moved since the feature branch was created, Git can simply move the branch pointer forward — no merge commit needed. The history is linear.

```text
Before:          After ff merge:
     A---B---C  feature        
    /                         
D---E  main      D---E---A---B---C  main (feature)
```

```bash
git checkout main
git merge feature                     # Fast-forward if possible
git merge --ff-only feature           # Fail if fast-forward isn't possible
git merge --no-ff feature             # Always create a merge commit
git merge --no-ff -m "merge message" feature  # Custom merge commit message
```

## Three-way merge
<!-- bite: 5153a9d6-2f40-4881-907a-ece75ae3500b -->

When both branches have diverged (both have commits since their common ancestor), Git performs a three-way merge:
1. Find the merge base (common ancestor)
2. Compare each branch's changes to the base
3. Apply both sets of changes to the base

If changes touch different parts of the code — automatic merge. If both branches changed the same lines — **merge conflict**.

## Seeing fast-forward and three-way merges
<!-- bite: 400e1e2f-2aff-43b7-bb04-22fabbef4465 -->

The same merge command, two different shapes of history:

![Two small graphs side by side, on the left a fast-forward where main simply moves up to the feature tip with no merge commit, and on the right a three-way merge commit with two parents joining a moved main tip and a feature tip.](images/git-merge-graphs.svg)

## Resolving merge conflicts
<!-- bite: 66c194e7-28d6-4e0a-b5fe-c14e6b0b5c2b -->

A conflict happens when both branches changed the same lines. Git stops the merge and writes both versions into the file, between markers.

```bash
git merge feature               # Conflict!
git status                      # Shows conflicting files

# Conflict markers in the file:
<<<<<<< HEAD
    current branch content
=======
    incoming branch content
>>>>>>> feature

# With diff3 style (set merge.conflictstyle = diff3 in config):
<<<<<<< HEAD
    current branch content
||||||| base
    original content (the merge base)
=======
    incoming branch content
>>>>>>> feature
# Seeing the base is extremely helpful for understanding what changed
```

## Resolving merge conflicts: finishing the merge
<!-- bite: 1f9a48fc-5f10-4da3-92d4-e7723fae26b9 -->

Once you can read the markers, you pick what stays, mark the file resolved and finish, or call the whole merge off.

```bash
# Resolution options:
git checkout --ours file.txt    # Take our version entirely
git checkout --theirs file.txt  # Take their version entirely
# Or manually edit the file to the correct state

# After resolving:
git add file.txt                # Mark as resolved
git merge --continue            # Continue merge
# Or:
git commit                      # Complete the merge

# Abort a merge
git merge --abort               # Return to pre-merge state
```

## Merge strategies
<!-- bite: 6a2200fe-7580-439d-b51b-accbbc898b5a -->

```bash
# Default — recursive (for two branches)
git merge feature

# Ours — always take our version (useful for "overwrite with our version")
git merge -s ours feature

# Subtree — like recursive but remaps the tree
git merge -s subtree --squash feature

# Octopus — merge more than two branches at once
git merge feature1 feature2 feature3

# Squash merge — apply all feature commits as a single unstaged change
git merge --squash feature
git commit -m "feat: implement feature X"
# Use when you want a clean single commit but don't want to rebase
```

## Step 1: a fast-forward
<!-- bite: dc2eedae-77fd-492a-bc4e-43980f481c7d -->

```bash
git switch main
git merge add-drinks
```

Git should print `Fast-forward`. `main` hadn't moved since `add-drinks` was made, so Git just moved the `main` label up to the drinks commit. No merge commit.

**Done when:** `git lg` shows `(HEAD -> main, add-drinks)` on the same commit.

## Step 2: a three-way merge
<!-- bite: 79196d26-bf6a-4303-81b4-77ffc06d5779 -->

```bash
git merge weekend-hours
```

Now both sides have new commits, so Git makes a merge commit and opens your editor with the message `Merge branch 'weekend-hours'`. Save and close.

```bash
git lg
git log --merges --oneline
```

`git lg` should show the two lines joining again, and `--merges` lists exactly one commit.

**Done when:** `git show --format='%P' -s HEAD` prints two hashes: the merge commit's two parents.

## Step 3: cause a conflict in your own repo
<!-- bite: 3aebc730-a92e-4ae3-b541-fdae8b64b741 -->

```bash
git switch -c price-rise
```

Open `prices.csv`, change `jollof rice,1500` to `jollof rice,1800`, save, then `git commit -am "Raise jollof rice to 1800"`. Then:

```bash
git switch main
```

Change the same line to `jollof rice,1600`, save, `git commit -am "Jollof rice 1600"`, and merge:

```bash
git merge price-rise
```

Git should stop with `CONFLICT (content): Merge conflict in prices.csv`.

**Done when:** `git status` lists `prices.csv` under "Unmerged paths".

## Step 4: reading the conflict
<!-- bite: b0251965-ee88-4a19-bd2d-e587dc35e66b -->

Open `prices.csv`. Because of `zdiff3`, you should see all three versions:

```text
<<<<<<< HEAD
jollof rice,1600
||||||| 1a2b3c4
jollof rice,1500
=======
jollof rice,1800
>>>>>>> price-rise
```

Top is `main`, the middle is the merge base (what both started from), the bottom is `price-rise`. Both raised the price, by different amounts. Mama Put decides on 1700: replace all seven lines with `jollof rice,1700`.

```bash
git add prices.csv
git commit                   # or: git merge --continue
git branch -d add-drinks weekend-hours price-rise
```

**Done when:** `grep -c '<<<' prices.csv` prints `0`, `git lg` shows the merge, and `git branch` lists only `main`.

## Seeing the three versions in a conflict
<!-- bite: f1e186b3-f310-4827-82c5-2d1d8e9e9b1e -->

The conflict from Step 3, with all three versions of the one line:

![Three boxes for the jollof line, HEAD on main at 1600, the shared merge base at 1500, and price-rise at 1800, all pointing at a fourth box where you decide on 1700 and commit.](images/git-merge-conflict.svg)

## Step 5: more conflicts from the scenario script
<!-- bite: 37645fa0-9032-4f62-8e1f-bbcb6a44edb6 -->

Practise until it's boring. Download the script once:

```bash
cd ~/git-practice
curl -O https://raw.githubusercontent.com/kingsleydaprime/knowledgebase/main/git/data/make-conflict.sh
bash make-conflict.sh
cd conflict-practice && git merge price-rise
```

Resolve it. Then make a fresh one with `bash make-conflict.sh again` (in `~/git-practice`), merge, and this time back out with `git merge --abort`. The plantain line changed on one side only, so Git merges it by itself: only jollof conflicts.

**Done when:** you've resolved one conflict and aborted another, and `git status` in the aborted one is clean.

## Your repo so far
<!-- bite: 0e4c2b5d-c612-48c3-b4df-bf29f1c32c05 -->

```text
mama-put-menu/
├── menu.md        + Drinks section (zobo, chapman)
├── prices.csv     jollof 1700 (after the conflict), + zobo 300, chapman 800
└── README.md      + weekend opening hours
```

`main` holds everything, including two merge commits. Every side branch is merged and deleted. In `~/git-practice` there are also `conflict-practice/` and `again/`; delete them whenever you like.


---

## Check your understanding
<!-- bite: a2057f58-13f5-496e-99e2-f9620a931499 -->

Try each one before you open the answer.

1. <!-- q: mcq id="ebdca70f" -->
   `main` hasn't moved since you branched `feature` off it, and `feature` has 3 new commits. What does `git merge feature` on `main` do?

   - [ ] Creates a merge commit with two parents
   - [x] Fast-forwards: moves the `main` pointer up to the tip of `feature`
   - [ ] Squashes the 3 commits into one
   - [ ] Refuses, because the branches have diverged

   <details><summary>Answer</summary>

   A fast-forward. No merge commit is needed, because `main` can simply move forward along `feature`'s commits. Use `--no-ff` if you want a merge commit anyway.

   </details>

2. <!-- q: exact id="23f6858c" answer="2" -->
   `main` and `feature` both have new commits since they split. You merge `feature` into `main` and Git creates a merge commit. How many parents does it have?

   <details><summary>Answer</summary>

   2: the previous tip of `main` and the tip of `feature`. That's how the history records that two lines of work joined.

   </details>

3. <!-- q: mcq id="cd207efa" -->
   When does a three-way merge stop with a conflict?

   - [ ] Whenever both branches changed the same file
   - [x] When both branches changed the same lines since the merge base
   - [ ] Whenever the branches have diverged
   - [ ] When one branch deleted a commit

   <details><summary>Answer</summary>

   Same lines. Git compares each side with the merge base, their common ancestor. Changes in different parts of the same file merge on their own.

   </details>

4. <!-- q: mcq id="07d784d2" -->
   You resolved the conflict markers in `config.yml` by editing the file. What comes next?

   - [ ] `git merge --abort`
   - [x] `git add config.yml`, then `git merge --continue` (or `git commit`)
   - [ ] `git checkout --theirs config.yml`
   - [ ] Nothing; Git notices the markers are gone

   <details><summary>Answer</summary>

   Stage the file to mark it as resolved, then finish the merge. `git merge --abort` would throw the merge away and go back to how things were before it.

   </details>

5. <!-- q: open id="3a351ec2" -->
   What does `git merge --squash feature` do, and when would you use it?

   <details><summary>Answer</summary>

   It applies all of `feature`'s changes to your branch as one uncommitted change, with no merge commit. You then commit it yourself as a single commit. Use it when the feature's history is messy ("wip", "fix typo") and you want one clean commit on `main` without rebasing.

   </details>

## Before moving on
<!-- bite: a1422ef3-db9b-4a7f-ba43-3a47e0f1fae1 -->

A merge finds the commit both branches started from, compares each side with it, and keeps both sets of changes. When both changed the same lines, it stops and shows you all three versions, and you decide.

**Next:** [[git/08-rebasing|Rebasing]]. Merging keeps the fork in the history. Next you move commits on top of `main` instead, and clean up a branch full of "wip" commits before anyone sees it.

## Related
<!-- bite: 0118d34e-651d-4c3b-8bd0-067f377cd617 -->

- [[git/08-rebasing|Rebasing]] — the other way to integrate
- [[git/09-merge-vs-rebase|Merge vs Rebase]] — choosing between them
- [[git/05-branching|Branching]] — what you are merging
- [[git/index|Git course map]]

## About this lesson
<!-- bite: 3ee9792d-77fc-46e3-8b0b-9e83927d9340 -->

**Level:** Intermediate. **Covers:** Fast-forward vs three-way merges, reading and resolving conflict markers, and the merge strategies beyond the default. **Position:** Step 5 of the practice repository. Scenario script: `git/data/make-conflict.sh`.
