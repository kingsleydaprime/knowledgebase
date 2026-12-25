---
id: 6f561cbb-a664-448b-8410-ca6713117cb0
---

# Power Tools 2: Patches and Submodules

**A patch is a set of changes saved as a file, and a submodule is a whole repository kept inside another at one pinned commit.**

## Before you start
<!-- bite: 21a1fb70-c3bb-443a-a0de-ebcef66acfad -->

You need [[git/25-power-tools-1|Power Tools 1]] done: `feat/sunday-menu` checked out with the Sunday section written but not committed, and `v0.3.1` on GitHub. `ada-laptop` from [[git/10-remotes-and-collaboration|Remotes and Collaboration]] is used in Step 1.

After this lesson you will be able to:

- send a commit as a patch file and apply it, keeping its author;
- add a repository inside another as a submodule.

## What patches and submodules are
<!-- bite: 5e14d0ec-9674-421e-bcaa-4243f4b65569 -->

Part 1 copied a fix from one branch to another inside the same repository. But what if the person who needs your commit can't reach your repository at all, or your project needs another repository's files inside it?

A patch carries commits as plain files, sent by email or on a USB stick, and applied on the other side with the author kept. A submodule goes the other way: it keeps a whole second repository inside yours, pinned at one commit. This lesson does both, with the submodule on a throwaway branch.

## Think of it like this
<!-- bite: 1f001dde-c784-46fe-ada4-d9c85f3e9abc -->

Think of sharing a recipe. You can copy it onto a card and hand it over: the card is a patch, and the other cook adds it to their own book with your name on it. Or you can staple another cook's whole recipe booklet into the back of your menu, at the edition you have: that's a submodule.

**Where the analogy stops working.** A stapled booklet is all there; a submodule stores only which commit to use, and its folder stays empty until someone fetches it.

## Where we stopped
<!-- bite: 73a244ac-d59e-4482-8931-ed3855a60e77 -->

`mama-put-menu` is on `feat/sunday-menu`, with the Sunday section written but not committed. The beans fix is on `main`, and on the old release as `v0.3.1`.

## Terms used in patches and submodules
<!-- bite: 6b7ffee6-f85c-4494-8d13-9774dd3c7609 -->

1. **Patch**: A file holding a set of changes, usually written by `git diff` or `git format-patch`. Another copy can apply it with `git apply` or `git am`.
2. **Format-patch and git am**: `git format-patch` writes each commit as a patch file with its author and message. `git am` applies such patches as new commits, keeping the original author.
3. **Submodule**: A Git repository embedded inside another at a pinned commit. This is also known through its `.gitmodules` file, which records where the submodule lives and which commit the parent holds.

## Advanced diff and patch
<!-- bite: 95e18ad3-1982-48d6-bf79-f553c6022b5c -->

```bash
git diff --word-diff            # Word-level diff (good for documentation)
git diff --word-diff=color      # Coloured word diff
git diff --color-words          # Similar to word-diff=color
git diff --ignore-whitespace    # Ignore all whitespace
git diff -b                     # Ignore whitespace changes
git diff -w                     # Ignore all whitespace
git diff --ignore-blank-lines   # Ignore blank line changes
git diff --diff-filter=M        # Only modified files
git diff --diff-filter=A        # Only added files
git diff --diff-filter=D        # Only deleted files
git diff --diff-filter=R        # Only renamed files
git diff --name-only            # Only filenames, no content
git diff --name-status          # Filenames with status (M, A, D, R)
git diff --stat                 # Summary: files changed, insertions, deletions
git diff --compact-summary      # More compact stat
git diff -U10                   # Show 10 lines of context (default is 3)
```

## Creating and applying patches
<!-- bite: 582da4aa-efae-4dd0-97af-913d8b9294a5 -->

```bash
# Create a patch file
git diff > my-changes.patch                    # Working directory changes
git diff HEAD~3 > last-3-commits.patch         # Specific commits
git format-patch HEAD~3                        # 3 separate .patch files, one per commit
git format-patch -1 HEAD                      # Just the latest commit
git format-patch main..feature                # All commits in feature not in main
git format-patch main..feature --stdout > feature.patch  # Single file

# Apply patches
git apply my-changes.patch                    # Apply a diff patch
git apply --check my-changes.patch            # Check if patch applies cleanly
git apply --stat my-changes.patch             # Show what would be applied
git am feature.patch                          # Apply a format-patch patch (preserves author)
git am --abort                                # Abort failed am
git am --continue                             # Continue after resolving conflict
```

## Seeing a cherry-pick and a patch
<!-- bite: faf88a1d-3a46-40d2-bb14-e0262de2ecd2 -->

Part 1's cherry-pick next to this lesson's patch: copying one fix, and sending one commit as a file:

![Two pairs of boxes, a fix commit on main cherry-picked as a new copy onto release/0.3 branched from v0.3.0, and the file 0001-feat-add-a-Sunday-menu.patch written by format-patch then applied by Ada with git am keeping the same author with Ada as committer.](images/git-cherrypick-patch.svg)

## What submodules are
<!-- bite: 5346b5f8-b6e4-40e2-8390-0d16919a652c -->

A submodule is a Git repository embedded inside another Git repository. The parent repo stores a reference to a specific commit in the submodule — not the submodule's files directly. Useful for including shared libraries, common components, or external dependencies you want to pin to a specific version.

**Submodules are complex.** Only use them when you have a genuine need to include one repo inside another and pin it to a specific commit. Many teams use package managers instead.

## What submodules are: adding one
<!-- bite: 0295716a-5515-40b5-959c-b5c5ea8883bb -->

These commands add a submodule, then fetch it again when someone clones the project:

```bash
# Adding a submodule
git submodule add https://github.com/org/lib.git path/to/submodule
git submodule add -b main https://github.com/org/lib.git path/to/lib  # Track a branch

# This creates:
# - A directory at path/to/submodule (the submodule repo)
# - A .gitmodules file with the submodule config
# - A commit-like entry in the parent repo's tree

# Cloning a repo with submodules
git clone --recurse-submodules url
# Or for existing clones:
git submodule init
git submodule update
# Combined:
git submodule update --init --recursive
```

## Working with submodules
<!-- bite: c9d60547-5fc4-4391-a287-2569b71969f2 -->

```bash
# Update all submodules to their recorded commits
git submodule update --recursive

# Update submodules to latest commit on their tracked branch
git submodule update --remote

# Run a command in each submodule
git submodule foreach 'git pull origin main'
git submodule foreach --recursive 'git status'

# Check submodule status
git submodule status

# Change submodule URL
git submodule set-url path/to/sub new-url

# Remove a submodule
git submodule deinit path/to/sub    # Deregister
git rm path/to/sub                  # Remove from index and working tree
rm -rf .git/modules/path/to/sub     # Remove submodule's git data
```

## Step 1: send a commit as a file
<!-- bite: e3e61149-69b3-4ccb-ae2b-8832e988256d -->

Commit the Sunday menu (`feat: add a Sunday menu`), then make it a patch:

```bash
git format-patch -1 HEAD -o ~/git-practice/patches
```

Ada has no access to GitHub yet, so she applies the file:

```bash
cd ~/git-practice/ada-laptop
git pull
git am ~/git-practice/patches/0001-feat-add-a-Sunday-menu.patch
git log -1 --format='%an | %cn | %s'
```

It should print your name as author, Ada as committer, and the message. That's how the Linux kernel still takes changes: by email.

**Done when:** Ada's `menu.md` has the Sunday section.

## Step 2: a submodule
<!-- bite: 279877ca-f796-4495-a0c5-f169abaede1c -->

Say recipes live in a repository of their own. Try it on a throwaway branch, because this submodule points at a folder on your disk, which nobody on GitHub could fetch:

```bash
cd ~/git-practice
git init -b main recipes && cd recipes
printf '# Jollof rice\n\nParboil the rice...\n' > jollof.md
git add . && git commit -m "Add jollof recipe"
cd ../mama-put-menu
git switch -c try/submodule
git -c protocol.file.allow=always submodule add ~/git-practice/recipes recipes
git commit -m "chore: add recipes as a submodule"
git submodule status
```

The `-c protocol.file.allow=always` is needed only because this submodule is a folder on your disk; Git blocks that by default for safety. A GitHub URL wouldn't need it.

**Done when:** `git submodule status` shows `recipes` at a hash, and `.gitmodules` exists. Then clear it away: `git switch feat/sunday-menu`, `git branch -D try/submodule`, `rm -rf recipes .git/modules/recipes`. The switch warns `unable to rmdir 'recipes': Directory not empty`: Git leaves the submodule's files behind, which is what the `rm -rf` clears.

## Your repo so far
<!-- bite: 258631ba-60de-4f4d-9fa1-6d86b73714d2 -->

```text
mama-put-menu/                 on feat/sunday-menu
├── menu.md                    + Sunday section
├── prices.csv                 no beans yet: the fix is on main, not this branch
└── ...
```

Also: `release/0.3` with tag `v0.3.1` on GitHub; a patch in `~/git-practice/patches`; Ada has the Sunday menu.

---

## Check your understanding
<!-- bite: 898a6a51-815f-402d-a09e-f2d095e4adc5 -->

Try each one before you open the answer.

1. <!-- q: mcq id="801992a5" -->
   What does a parent repository store for a submodule?

   - [ ] A full copy of the submodule's files
   - [x] A pointer to one specific commit in the submodule
   - [ ] The submodule's latest branch, always updated
   - [ ] Nothing; submodules are separate projects

   <details><summary>Answer</summary>

   One pinned commit. The submodule stays where it is until you update it, for example with `git submodule update --remote` and a new commit in the parent.

   </details>

2. <!-- q: exact id="8feee2ec" answer="git submodule update --init --recursive" -->
   You cloned a repository without `--recurse-submodules`, and the submodule folders are empty. What single command fills them in, including submodules inside submodules?

   <details><summary>Answer</summary>

   `git submodule update --init --recursive`.

   </details>

3. <!-- q: mcq id="c61cd466" -->
   You want to send three commits by email so the receiver can apply them with the original authors and messages kept. Which pair of commands?

   - [ ] `git diff > changes.patch` and `git apply`
   - [x] `git format-patch` and `git am`
   - [ ] `git stash` and `git stash pop`
   - [ ] `git cherry-pick` and `git revert`

   <details><summary>Answer</summary>

   `git format-patch` writes each commit as a patch with its author and message, and `git am` applies them as commits. A plain `git diff` patch carries only the changes, with no commit information.

   </details>

4. <!-- q: mcq id="d47a91c3" -->
   In Step 2, `git submodule add` needs `-c protocol.file.allow=always`. Why?

   - [ ] Submodules always need it
   - [x] The submodule is a folder on your own disk, and Git blocks that kind of URL by default for safety
   - [ ] It makes the submodule follow the latest commit automatically
   - [ ] It lets GitHub fetch the folder from your laptop

   <details><summary>Answer</summary>

   Git refuses local-folder submodule URLs by default, for safety. The option allows it for this one command. A GitHub URL wouldn't need it.

   </details>

## Before moving on
<!-- bite: 51d4a276-3994-4e1d-b889-7deafad7a499 -->

A worktree is a second working folder on the same repository, `cherry-pick` copies one commit's change onto another branch, a patch carries a commit as a file, and a submodule pins another repository at one commit. You won't need them daily, but when you do, nothing else does the job.

**Next:** [[git/27-hooks-and-signing-1|Hooks and Signing 1]]. The price check runs on GitHub, after you've pushed. Next you run it on your own laptop before every commit, and sign the menu's first full release.

## Related
<!-- bite: c500ac01-6f5d-4379-ab4c-7f3688c4a036 -->

- [[git/25-power-tools-1|Power Tools 1]] — worktrees and cherry-pick
- [[git/11-investigating-history-1|Investigating History 1]] — the diff options here extend `git diff`
- [[git/02-installing-and-setting-up-git-2|Installing and Setting Up Git 2]] — `clone --recurse-submodules`
- [[git/index|Git course map]]

## About this lesson
<!-- bite: 1127e8b3-160a-415c-a747-1955e54926f1 -->

**Level:** Advanced. **Covers:** Advanced diff, patch files with `format-patch` and `git am`, and submodules. Part 2 of 2 on Git's power tools. **Position:** Step 17 of the practice repository continued.
