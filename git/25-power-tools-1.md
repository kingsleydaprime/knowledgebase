---
id: e4c37a1b-9732-450f-af6f-1b9fd4eab157
---

# Power Tools 1: Worktrees and Cherry-Pick

**Git's power tools are the less common features you reach for in special cases, such as submodules, worktrees and patches.**

## Before you start
<!-- bite: bc50dcc4-077f-473d-a508-bf86880c8cb5 -->

You need [[git/24-the-github-cli-2|The GitHub CLI 2]] done: release `v0.3.0` exists, and issue #3 asks for a Sunday menu.

After this lesson you will be able to:

- fix something urgent in a second worktree without touching unfinished work;
- copy one commit to another branch with `cherry-pick`.

## What the power tools are
<!-- bite: 8a60544a-5c96-4317-86ad-bf90d9958c36 -->

Some moments a single folder and a single branch cannot hold at once: unfinished Sunday work in one hand and an urgent price fix in the other, one fix needed on an old release, or a commit that must travel as a file to somebody with no access. Reach-for-occasionally features exist for exactly those shapes of problem, and most days you will not need them.

## Think of it like this
<!-- bite: 447a2a66-47ed-4ace-adec-2807880c1573 -->

Think of the powerful drawer in a toolbox. The everyday screwdriver stays on the bench, and the odd-shaped tools come out only for the awkward bolt — worth knowing where they are and what each one grips.

**Where the analogy stops working.** These tools are not stronger versions of the daily ones; each solves a different shape of problem, and using one where a plain branch or clone fits usually makes life harder.

## Where we stopped
<!-- bite: 70aeda5c-dfa2-4f63-9f45-747ce82fb195 -->

`mama-put-menu` is at `v0.3.0` on GitHub, with issue #3 open: "Add a Sunday menu".

## Terms used in power tools
<!-- bite: 030f484a-37c2-49ca-8c38-67843e3c00bf -->

1. **Worktree**: A linked working folder attached to a repository. It is also known as a **linked worktree**, and it shares the repository's one history with the main folder.
2. **Cherry-pick**: Copying one commit's change onto your current branch as a new commit. Use it to carry a single fix somewhere without merging everything else.

## Git worktrees
<!-- bite: 3498d30d-b996-427c-b1cb-f32ff75aae96 -->

A worktree is a linked working directory attached to a repository. Instead of cloning the repo again to work on two branches simultaneously, you create a new worktree — same git history, different branch, different directory.

**Use case:** You're deep in a feature and need to make an urgent hotfix on main. Instead of stashing everything and switching branches, create a worktree for the hotfix.

## Git worktrees: the commands
<!-- bite: 0820bc21-0cc1-4048-b295-2b3eb74f2700 -->

These are the commands to create a worktree, work in it, and clean it up:

```bash
# Create a worktree for hotfix on main
git worktree add ../hotfix main         # Create ../hotfix directory on main branch
git worktree add ../hotfix -b hotfix/critical  # Create with new branch

# Work in the new worktree (different terminal/directory)
cd ../hotfix
# Make changes, commit, push

# List worktrees
git worktree list

# Remove a worktree
git worktree remove ../hotfix          # Remove linked worktree
git worktree prune                     # Clean up stale worktree info
```

## Worktrees vs cloning again
<!-- bite: 89222857-68cc-4f2d-8653-b9573885e640 -->

| | Worktree | Clone |
|---|---|---|
| Shared git history | Yes | No (separate .git) |
| Disk usage | Minimal | Full copy |
| Can be on same branch | No | Yes |
| Setup time | Instant | Slow (download) |
| Best for | Quick context switches | Independent experiments |

## Seeing two worktrees on one repository
<!-- bite: fe981d78-cd3f-4e28-be67-5ec6c2d74a65 -->

The urgent fix, without disturbing the unfinished work:

![One shared repository history at the top with two folder boxes below it, mama-put-menu holding feat/sunday-menu with its Sunday edit still uncommitted, and menu-hotfix holding a clean fix/beans-price branch where the urgent fix is committed.](images/git-worktrees.svg)

## Cherry-pick
<!-- bite: 057108b5-4a15-43ad-bd57-44b3ee9ce912 -->

Cherry-pick applies the changes from a specific commit onto your current branch. Useful for pulling a specific bug fix from one branch to another without merging everything.

```bash
git cherry-pick a1b2c3d                       # Apply commit a1b2c3d
git cherry-pick a1b2c3d b2c3d4e               # Apply two commits
git cherry-pick a1b2c3d..e5f6071              # Apply a range
git cherry-pick -n a1b2c3d                    # Apply without committing (stage only)
git cherry-pick -x a1b2c3d                    # Append "(cherry picked from commit...)" to message
git cherry-pick --edit a1b2c3d                # Edit message before committing
git cherry-pick --abort                       # Abort on conflict
git cherry-pick --continue                    # Continue after resolving conflict
```

## Step 1: an urgent fix while you're mid-change
<!-- bite: ffb3feb4-262f-4590-be69-b0dca258c374 -->

Start the Sunday menu, and don't commit it:

```bash
git switch -c feat/sunday-menu
printf '\n## Sunday\n\n- Jollof rice and chicken\n' >> menu.md
```

Now a customer points out that beans, on the menu since [[git/04-the-three-trees|lesson 04]], has no price: it should be 900, today. Instead of stashing, open a second folder on a new branch:

```bash
git fetch
git worktree add ../menu-hotfix -b fix/beans-price origin/main
cd ../menu-hotfix
```

**Done when:** `git worktree list` shows two folders, and `git status` in `menu-hotfix` is clean.

## Step 2: fix it in the second folder
<!-- bite: 07416480-9fbe-4ede-a206-b4602e49d775 -->

In `~/git-practice/menu-hotfix`, add `beans,900` to the end of `prices.csv`, check, commit `fix: beans is 900`, then `git push -u origin HEAD && gh pr create --fill && gh pr checks --watch && gh pr merge --squash`.

```bash
cd ../mama-put-menu
git worktree list
git worktree remove ../menu-hotfix
git branch -D fix/beans-price
git push origin --delete fix/beans-price
git status                    # your Sunday edit is still here
```

**Done when:** the fix is merged on GitHub and `git status` still shows `menu.md` modified.

## Step 3: copy the fix to the old release
<!-- bite: 2e6c2560-a436-4886-a313-b0b583c40803 -->

Someone still prints menus from `v0.3.0`. Give that release the fix too:

```bash
git stash
git fetch
git switch -c release/0.3 v0.3.0
git cherry-pick <hash of the squashed beans commit on origin/main>
./check-prices.sh
git tag -a v0.3.1 -m "Beans is 900"
git push -u origin release/0.3 && git push origin v0.3.1
git switch feat/sunday-menu && git stash pop
```

Find the hash with `git log --oneline -3 origin/main`: it is the top line, `fix: beans is 900 (#4)`. The cherry-pick also prints `Author:` and `Date:` lines, because GitHub made the original commit when it squash-merged. `cherry-pick` makes a new commit on `release/0.3` with the same change.

**Done when:** `git log --oneline -2 release/0.3` shows the beans fix on top of `v0.3.0`.

## Your repo so far
<!-- bite: fb501f36-26ad-4d00-80b9-0c7d93a92edc -->

```text
mama-put-menu/                 on feat/sunday-menu
├── menu.md                    + Sunday section, not committed yet
├── prices.csv                 no beans yet: the fix is on main, not this branch
└── ...
```

Also: `release/0.3` with tag `v0.3.1` on GitHub.

---

## Check your understanding
<!-- bite: ae3749f2-e0d6-4991-b40e-453532ebdbf6 -->

Try each one before you open the answer.

1. <!-- q: mcq id="413f4878" -->
   A bug fix landed on `develop` as commit `a1b2c3d`, and you need exactly that fix on `release/2.0` without bringing anything else from `develop`. What do you use?

   - [ ] `git merge develop`
   - [x] `git cherry-pick a1b2c3d`
   - [ ] `git rebase develop`
   - [ ] `git submodule update`

   <details><summary>Answer</summary>

   Cherry-pick. It applies the changes of that one commit as a new commit on your current branch. Add `-x` to record where it came from in the message.

   </details>

2. <!-- q: mcq id="5da0af28" -->
   You are halfway through a feature and need to fix an urgent bug on `main` without stashing anything. Which tool lets you have both branches checked out at once in two folders, sharing one history?

   - [ ] A second `git clone`
   - [x] `git worktree add ../hotfix main`
   - [ ] `git submodule add`
   - [ ] `git stash branch`

   <details><summary>Answer</summary>

   A worktree. It is a second working folder linked to the same repository, so it is instant and uses almost no extra disk. A fresh clone would also work, but it downloads everything again and has a separate history.

   </details>

3. <!-- q: mcq id="5e9b2d71" -->
   The hotfix in `../menu-hotfix` is merged. How do you get rid of that second folder properly?

   - [ ] `rm -rf ../menu-hotfix`, and nothing else
   - [x] `git worktree remove ../menu-hotfix`
   - [ ] `git branch -D menu-hotfix`
   - [ ] `git stash drop`

   <details><summary>Answer</summary>

   `git worktree remove ../menu-hotfix`. It deletes the folder and tells the repository the worktree is gone. Deleting the folder by hand leaves a stale entry until `git worktree prune` cleans it up.

   </details>

4. <!-- q: mcq id="a83c0f5e" -->
   You cherry-pick commit `4f1e2a9` from `main` onto `release/0.3`. What is on `release/0.3` afterwards?

   - [ ] The same commit, `4f1e2a9`, now on two branches
   - [x] A new commit with the same change and message, and a different hash
   - [ ] Every commit from `main` up to `4f1e2a9`
   - [ ] A merge commit joining the two branches

   <details><summary>Answer</summary>

   A new commit with the same change and message but a new hash, because its parent is different. Only that one change comes across.

   </details>

## Before moving on
<!-- bite: dfca517d-a1aa-4945-b0e9-fe561c8b8e73 -->

A worktree is a second working folder on the same repository, so unfinished work never has to move. `cherry-pick` copies one commit's change onto another branch as a new commit.

**Next:** [[git/26-power-tools-2|Power Tools 2]]. Both of those work inside your own repository. Next you send a commit, as a file, to someone who can't reach it, and put a whole repository inside another.

## Related
<!-- bite: 98143d97-dec3-473a-b61a-2218b333d0db -->

- [[git/26-power-tools-2|Power Tools 2]] — patches and submodules
- [[git/08-rebasing|Rebasing]] — cherry-pick is the same replay machinery, one commit at a time
- [[git/14-undoing-things-2|Undoing Things 2]] — stashing, the other way to set unfinished work aside
- [[git/index|Git course map]]

## About this lesson
<!-- bite: f11f5f5b-6f73-4ebc-b532-3c50c8d926d9 -->

**Level:** Advanced. **Covers:** Worktrees and cherry-pick: an urgent fix without disturbing unfinished work, and carrying it to an old release. Part 1 of 2 on Git's power tools. **Position:** Step 17 of the practice repository. Needs GitHub and `gh`.
