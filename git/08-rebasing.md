---
id: 90538810-ed41-4dd2-b3d5-549c6f4a9a66
---

# Rebasing

**Rebasing is moving your commits so they sit on top of a newer version of another branch, as if you had started your work from there.**

## Before you start
<!-- bite: 0c14d52b-20d9-4c12-bfcc-2814b98372d7 -->

You need [[git/07-merging|Merging]] done: `main` holds the drinks, the weekend hours and the 1700 jollof price, and the side branches are deleted.

After this lesson you will be able to:

- rebase a branch onto `main`, and see that its commits get new hashes;
- squash fifteen messy commits into four clean ones with `git rebase -i`;
- fix an old commit with a `fixup!` commit and `--autosquash`.

## What rebasing is
<!-- bite: b77b6288-d29b-4fb8-964f-e70bb97d65c6 -->

Merging joins two lines and leaves the fork and the join in the history forever. What if, instead, your commits were lifted off your branch and set down on top of a newer `main`, as if you had started from there all along? Moving commits that way is rebasing, and the result reads as one straight line.

The catch is in what moving does to hashes, and it is safe only on commits nobody else has yet. The golden rule of this lesson is: never rebase commits that have been pushed to a shared branch.

## Think of it like this
<!-- bite: a3028da9-01b9-4f9a-8a9a-9c6a5ec36ca8 -->

Think of rewriting your notes neatly after the teacher updated the board, instead of squeezing the new bits into the margins. You copy your own additions onto the fresh board in order, and the page reads front to back.

**Where the analogy stops working.** Copied notes keep the same words; replayed commits get new hashes because a commit's hash covers its parent, so nobody else's copy matches yours until they take the new ones.

## Where we stopped
<!-- bite: 41ae6824-c304-4abb-8fbf-71f12c89b6cf -->

`main` has the full menu so far, with two merge commits in its history. No other branches.

## Terms used in rebasing
<!-- bite: 6001899e-22c1-477d-b3c4-e1be3380ce07 -->

1. **Rebase**: Moving commits so they sit on top of a newer commit on another branch. Git replays each change as a new commit there.
2. **Replay**: Applying a commit's change again on a different parent. The change can be the same while the commit is new.
3. **Interactive rebase**: A rebase opened in your editor, usually with `git rebase -i`, where you can reorder, edit, squash, reword or drop commits before they are replayed.
4. **Fixup**: Folding a commit into the one above it in an interactive rebase and throwing its message away. A `fixup!` commit names the commit it belongs to.
5. **Squash**: Like a fixup, folding a commit into the one above it, but keeping both messages for you to edit into one.
6. **Autosquash**: The `--autosquash` behaviour that moves each `fixup!` or `squash!` commit next to the commit its message names and marks it. With `rebase.autoSquash` set, every interactive rebase does this.
7. **Orphaned commit**: A commit no branch or tag points at any more, such as the old version left behind by a rebase. It still exists until Git removes it.

## What rebase does
<!-- bite: 9bddd1a0-96d4-4510-b4c9-5bc295e5164b -->

Rebase moves or replays commits from one branch onto another. Instead of a merge commit, it creates new commits with the same changes but different parent commits.

```text
Before:          After rebase (feature onto main):
     A---B---C  feature             A'--B'--C'  feature
    /                              /
D---E---F---G  main      D---E---F---G  main
```

A', B', C' are new commits — same changes as A, B, C but with different SHAs because their parent changed. The old A, B, C commits become orphaned.

**The golden rule of rebasing: never rebase commits that have been pushed to a shared remote branch.** Rebasing rewrites history. If others have based work on your old commits, rewriting them creates a nightmare.

## Seeing a rebase straighten the line
<!-- bite: f3b28ef5-9a8b-48d4-afe7-e4f010d71168 -->

Before and after, on the same base:

![Two rows from one shared base, the top row the three feature commits A B C on their fork, the bottom row A prime B prime C prime replayed in a straight line on top of a new main commit, each with a different hash.](images/git-rebase-linear.svg)

## Basic rebase
<!-- bite: 02d1890a-ac65-4e97-9caf-346082c0fe48 -->

```bash
git checkout feature
git rebase main                 # Replay feature commits on top of main

# What rebase does step by step:
# 1. Find the common ancestor of feature and main
# 2. Save the diff of each commit since the ancestor
# 3. Reset feature to the same commit as main
# 4. Apply each saved diff as a new commit
```

## Interactive rebase
<!-- bite: 4bc9bcbd-7516-4edb-82d2-5a7b6eda6fd7 -->

Interactive rebase (`-i`) is one of Git's most powerful features. It lets you rewrite the history of a series of commits before sharing them: reorder, edit, squash, drop, or split commits.

```bash
git rebase -i HEAD~5            # Interactively rebase last 5 commits
git rebase -i main              # Interactively rebase everything since branching from main
git rebase -i a1b2c3d           # Interactively rebase since a specific commit
```

The editor opens with a list of commits (oldest first) and commands:

## Interactive rebase: commands
<!-- bite: 8039186e-d8cc-4765-bd0c-420b4072b4b2 -->

The editor lists your commits oldest first, one `pick` line each, with the commands you can use underneath:

```text
pick a1b2c3d feat: add login endpoint
pick b2c3d4e fix: correct typo in login
pick c3d4e5f feat: add logout endpoint
pick d4e5f60 test: add auth tests
pick e5f6071 docs: update auth docs

# Commands:
# p, pick   = use commit as-is
# r, reword = use commit, but edit the commit message
# e, edit   = use commit, but stop for amending
# s, squash = meld into previous commit (keeps both messages)
# f, fixup  = like squash but discard this commit's message
# d, drop   = remove commit entirely
# x, exec   = run shell command
# b, break  = stop here (continue rebase later with git rebase --continue)
# l, label  = label current HEAD with a name
# t, reset  = reset HEAD to a label
# m, merge  = create a merge commit
```

## Interactive rebase: common operations
<!-- bite: c39a6036-6b69-4b9c-a4f7-6ce40f39d24f -->

These are the common interactive rebase operations. Each one is a change to the word at the start of a line, or to the order of the lines:

```bash
# Squash the typo fix into the feature commit:
pick a1b2c3d feat: add login endpoint
fixup b2c3d4e fix: correct typo in login   # ← change pick to fixup
pick c3d4e5f feat: add logout endpoint

# Reorder commits:
pick c3d4e5f feat: add logout endpoint     # ← moved up
pick a1b2c3d feat: add login endpoint
pick d4e5f60 test: add auth tests

# Drop a commit:
drop e5f6071 docs: update auth docs        # ← this commit disappears

# Edit a commit (stop and amend it):
edit a1b2c3d feat: add login endpoint      # ← git stops here
# Then: make changes, git add, git commit --amend, git rebase --continue
```

## Fixup commits
<!-- bite: 17b646a3-0a39-49b0-bbdc-02bc62b0e34a -->

`fixup!` and `squash!` are special commit message prefixes that work with `git rebase --autosquash`:

```bash
# Make a normal commit
git commit -m "feat: add payment processing"

# Later, realise you have a small fix for that commit
git add fix.js
git commit -m "fixup! feat: add payment processing"
# The message must match exactly (or be a prefix of) the target commit

# When you rebase with --autosquash, Git automatically
# moves the fixup! commit next to its target and marks it as fixup
git rebase -i --autosquash main

# With autoSquash = true in config (recommended), --autosquash is always on
```

## Rebase onto another branch
<!-- bite: 1c39ae5c-f143-45c4-a7f2-e8c610c60f46 -->

```bash
# Move a branch to a different base
# Before: feature-b was branched from feature-a (which is unmerged)
# You want to move feature-b to be based on main instead

git rebase --onto main feature-a feature-b
# --onto target  from  branch
# "Replay commits that are on feature-b but not on feature-a, onto main"
```

## Handling rebase conflicts
<!-- bite: ae2afc11-f696-4bed-8e66-a2aa33e083a3 -->

```bash
git rebase main                 # Conflict on commit B

# The conflict is in a single commit — resolve it, then:
git add resolved-file.txt
git rebase --continue           # Apply next commit

# Skip a commit entirely (use with care)
git rebase --skip

# Abort and return to pre-rebase state
git rebase --abort
```

## Step 1: a basic rebase
<!-- bite: 133e4357-4e75-4c57-9e3a-3600caa61ba2 -->

```bash
git switch -c add-soups
printf '\n## Soups\n\n- Pepper soup\n- Egusi\n' >> menu.md
git commit -am "Add soups"
git log --oneline -1          # note this hash
git switch main
printf 'Cash and transfer accepted.\n' >> README.md
git commit -am "Say how to pay"
git switch add-soups
git rebase main
git log --oneline -1          # same message, new hash
```

**Done when:** `git lg` shows `add-soups` sitting straight on top of `main` with no fork, and you've written down the two different hashes for "Add soups". Then `git switch main && git merge --ff-only add-soups && git branch -d add-soups`.

## Step 2: get the messy branch
<!-- bite: 9f5c760d-ee6d-480a-825c-f1a6e4654650 -->

```bash
cd ~/git-practice
curl -O https://raw.githubusercontent.com/kingsleydaprime/knowledgebase/main/git/data/make-messy-branch.sh
bash make-messy-branch.sh
cd messy-branch
git lg
git log --oneline main..weekend-specials
```

The last command should list 15 commits with messages like `wip`, `stuff` and `oops wrong price`, adding four weekend specials: asun, pepper soup, ofada rice and small chops. `main` has also moved on by one commit ("Add opening hours").

**Done when:** you can say which commits belong to which special (`git show <hash>` helps).

## Step 3: rebase it onto main
<!-- bite: f1b34387-3442-4393-9dbc-54805a994fbb -->

```bash
git switch weekend-specials
git rebase main
git lg
```

There's no conflict, because `main` only changed `README.md`. The fork should be gone: the 15 commits now sit on top of "Add opening hours".

**Done when:** `git log --oneline main..weekend-specials` still shows 15 commits, and `git merge-base main weekend-specials` prints the same hash as `git rev-parse main`.

## Step 4: squash fifteen into four
<!-- bite: 7d9299c5-9983-4b68-b546-825ffca784ac -->

```bash
git rebase -i main
```

Your editor opens with 15 `pick` lines, oldest first. Keep one `pick` per special and turn the rest into `f` (fixup: fold in, drop its message). Change the first `pick` of each special to `r` (reword) so you can rename it:

```text
r 1111111 wip              ← becomes "Add asun"
f 2222222 fix typo
f 3333333 price
r 4444444 wip              ← becomes "Add pepper soup"
f 5555555 more
f 6666666 add price
...
```

Save. Git stops four times for the new messages.

**Done when:** `git log --oneline main..` shows exactly 4 commits, one per special, and `git diff ORIG_HEAD` prints nothing (same files as before, tidier history).

## Step 5: fix an old commit with fixup!
<!-- bite: 0593bf27-04c7-48c5-b5d1-1e7e80c16566 -->

Asun's price goes up. Edit `specials.md`, change `2500 naira` to `2700 naira`, then:

```bash
git commit -a --fixup=":/Add asun"
git rebase -i --autosquash main
```

`:/Add asun` means "the newest commit whose message contains *Add asun*". The rebase todo list opens with the fixup already moved under "Add asun" and marked `fixup`. Save without changing anything. The rebase then stops with a conflict in `specials.md`: the fixup was written against the finished file, whose later specials are not in the rebuilt "Add asun" commit yet. Resolve it by keeping only the header and the Asun line — now at 2700 — and deleting the other specials and the markers from this stage (later commits add them back), then `git add specials.md` and `git rebase --continue`.

It stops once more, at "Add pepper soup": that commit adds its line right under the Asun line, and the Asun line has just changed, so Git won't guess. Keep both lines, Asun at 2700 and the pepper soup line under it, then `git add specials.md` and `git rebase --continue` again. Ofada rice and small chops go through by themselves.

**Done when:** still 4 commits, and `git show ":/Add asun"` shows 2700.

## Your repo so far
<!-- bite: 7abc8099-a0b5-40fd-a69b-fd75194711b4 -->

```text
mama-put-menu/
├── menu.md        + Soups section (pepper soup, egusi)
├── prices.csv
└── README.md      + how to pay
```

`main` is linear since the last merge: "Say how to pay", then "Add soups". In `~/git-practice/messy-branch`, `weekend-specials` is 4 clean commits on top of `main`.


---

## Check your understanding
<!-- bite: 48b668dd-4c8a-471a-877c-14598eb42f06 -->

Try each one before you open the answer.

1. <!-- q: mcq id="9f9e52e6" -->
   You rebase `feature` (commits A, B, C) onto the latest `main`. What happens to the commit SHAs?

   - [ ] They stay the same, because the changes are the same
   - [x] Git makes new commits A', B', C' with new SHAs, because their parents changed
   - [ ] Only A gets a new SHA
   - [ ] The three commits are merged into one

   <details><summary>Answer</summary>

   New commits with new SHAs. A commit's hash covers its parent, so replaying the same change on a different parent makes a different commit. The old A, B, C are left with no branch pointing at them.

   </details>

2. <!-- q: mcq id="86a5ca55" -->
   Which of these breaks the golden rule of rebasing?

   - [ ] Rebasing your local, unpushed feature branch onto `main`
   - [ ] Squashing your own commits before opening a pull request
   - [x] Rebasing `develop` after three teammates have pulled it
   - [ ] Rebasing a branch only you have ever touched

   <details><summary>Answer</summary>

   Rebasing a shared, pushed branch. Your teammates' work is built on the old commits, and rebasing replaces those with new ones, so their history and yours no longer agree.

   </details>

3. <!-- q: exact id="323d6d09" answer="fixup" accept="f" -->
   In an interactive rebase, which command melds a commit into the one above it and throws away its commit message?

   <details><summary>Answer</summary>

   `fixup` (or `f`). `squash` also melds the commit, but keeps both messages for you to edit.

   </details>

4. <!-- q: exact id="70f3f876" answer="git rebase -i HEAD~4" accept="git rebase --interactive HEAD~4" -->
   What command opens an interactive rebase of your last 4 commits?

   <details><summary>Answer</summary>

   `git rebase -i HEAD~4`. The editor lists those 4 commits oldest first, each starting with `pick`.

   </details>

5. <!-- q: mcq id="7e35be72" -->
   A rebase stops with a conflict in the second of five commits, and you want to go back to exactly how things were before you started. What do you run?

   - [ ] `git rebase --continue`
   - [ ] `git rebase --skip`
   - [x] `git rebase --abort`
   - [ ] `git reset --hard`

   <details><summary>Answer</summary>

   `git rebase --abort` puts the branch back as it was before the rebase. `--continue` goes on after you've resolved the conflict, and `--skip` drops that one commit.

   </details>

6. <!-- q: open id="297660e8" -->
   You commit "feat: add payment processing", then later find a small bug in it. How do `fixup!` commits and `--autosquash` let you fold the fix in cleanly?

   <details><summary>Answer</summary>

   Commit the fix with the message `fixup! feat: add payment processing`. When you run `git rebase -i --autosquash main`, Git moves that commit next to the one its message names and marks it `fixup`, so it is folded in and its message dropped. With `rebase.autoSquash = true` in your config, this happens on every interactive rebase.

   </details>

## Before moving on
<!-- bite: 6892ff93-79f7-471c-979a-a19c0780ab23 -->

Rebase replays your commits on top of another commit, so each one gets a new hash. Interactive rebase lets you squash, reword, reorder and drop them first. All of it is safe on commits nobody else has.

**Next:** [[git/09-merge-vs-rebase|Merge vs Rebase]]. You've now combined work both ways. Next you put the two side by side on the same change and learn which one to reach for.

## Related
<!-- bite: bf3bde7d-270a-4d31-93a4-b6e35e0c9bf9 -->

- [[git/09-merge-vs-rebase|Merge vs Rebase]] — the rules for when this is safe
- [[git/06-how-git-works|How Git Actually Works]] — why rewriting produces new SHAs
- [[git/14-undoing-things-2|Undoing Things 2]] — the reflog is how you survive a bad rebase
- [[git/index|Git course map]]

## About this lesson
<!-- bite: ceec7cf2-9e2c-4323-97fa-e8df571d2da2 -->

**Level:** Intermediate → Advanced. **Covers:** What replaying commits actually does to their SHAs, interactive rebase as a history-editing tool, `fixup!` commits, and `--onto`. **Position:** Step 6 of the practice repository. Scenario script: `git/data/make-messy-branch.sh`.
