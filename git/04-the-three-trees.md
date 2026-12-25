---
id: 615f55c0-1fb4-4ee7-96c5-9dccb734209f
---

# The Three Trees — Working Directory, Index, HEAD

**The three trees are the three places Git keeps a file's versions at once: your folder, the staging area, and the last commit.**

## Before you start
<!-- bite: ae001931-2f11-4734-9c94-5537204c2175 -->

You need [[git/03-your-first-commits|Your First Commits]] done: `mama-put-menu` has two commits, and the `lg` alias from [[git/01-installing-and-setting-up-git-1|Installing and Setting Up Git 1]] works.

After this lesson you will be able to:

- say which version of a file is in your folder, the staging area and the last commit;
- commit only what's staged, and only part of a file;
- unstage a change, and throw a change away.

## What the three trees are
<!-- bite: f7ac31c3-3ad2-483f-bb15-241fef76ef69 -->

You have run `git add` and `git commit` since [[git/03-your-first-commits|lesson 03]] without looking between them, but a file can hold three different versions at once — the one in your folder, the one staged for the next commit, and the one in the last commit. Most Git commands are just choosing which two of those three to compare or move.

Those three places are the working directory, the index and HEAD. Learning to say which version sits where makes `git diff`, `git status` and `git reset` predictable instead of mysterious, which is why this is the most important model for understanding Git commands.

## Think of it like this
<!-- bite: 17fb8ef6-f578-4de1-a2f4-2409c7046177 -->

Think of a market stall at the end of the day. The crates in front of you are what you can still change by hand. The packed box by the door for tomorrow morning is staged and ready to hand over. The receipt book is the last sale already recorded.

**Where the analogy stops working.** A real box moves once; here all three copies can exist and differ at the same time for the same file, and commands compare them without moving anything.

## Where we stopped
<!-- bite: b5c50d4b-fdf8-4923-9794-f760977af4c5 -->

`mama-put-menu` has two commits ("Add the menu", "Add README and .gitignore") and a clean working tree.

## Terms used in the three trees
<!-- bite: f9720912-8bbe-41d6-abfe-65f051e22cd9 -->

1. **Working directory**: This is also known as the **working tree**. It is the actual files in your folder that you see in your editor.
2. **Index**: This is also known as the **staging area**. It holds a proposed snapshot of your next commit, in the binary file at `.git/index`.
3. **HEAD**: A pointer to the last commit on your current branch. It represents the current snapshot of the repository.
4. **Tracked and untracked**: A tracked file is one Git knows about. An untracked file is a new file Git does not know about yet.
5. **Staged and unstaged**: A staged change is in the staging area, ready for the next commit. An unstaged change is in your folder but not yet staged.
6. **Hunk**: One piece of a diff, shown at a time by `git add -p`. You can stage, skip or split a hunk on its own.

## The three areas
<!-- bite: e669044f-8f34-4588-b1d4-ec00553bac13 -->

**Working Directory** — The actual files on your disk. What you see in your editor. Untracked changes live here.

**Index (Staging Area)** — A proposed snapshot of your next commit. When you `git add`, you're moving changes from the working directory into the staging area. The staging area is a binary file at `.git/index`.

**HEAD** — A pointer to the last commit on your current branch. Represents the current snapshot of the repository.

```text
Working Directory  →  git add  →  Index (Staging)  →  git commit  →  HEAD (Repository)

git diff               = Working Directory vs Index
git diff --staged      = Index vs HEAD
git diff HEAD          = Working Directory vs HEAD
```

## File states
<!-- bite: 708bba4d-497f-4b4f-a5a5-140764d4bc20 -->

```bash
git status             # Show state of all files

# States:
# Untracked    — new file Git doesn't know about yet
# Tracked      — file Git knows about; can be:
#   Unmodified — same as HEAD
#   Modified   — changed in working directory but not staged
#   Staged     — in index, ready for next commit
# Ignored      — matched by .gitignore

git status -s          # Short status
# ?? file              — untracked
# A  file              — staged new file
# M  file              — modified and staged
#  M file              — modified but not staged
# MM file              — modified, partially staged
# D  file              — staged deletion
```

---

## Seeing the three trees with two files
<!-- bite: f5b91c31-d2e1-4414-b911-0688ffe6ef9e -->

Two files, each changed in a different tree only:

![Three boxes left to right for working directory, staging area and HEAD, with menu.md changed only in the folder, prices.csv staged only in the staging area, and neither change in HEAD yet, so one diff shows menu.md and the staged diff shows prices.csv.](images/git-three-trees.svg)

## Staging and committing
<!-- bite: d89b8c24-7b21-4fde-a72b-48bdb1e877c5 -->

```bash
git add file.txt               # Stage specific file
git add directory/             # Stage entire directory
git add .                      # Stage all changes in current directory
git add -A                     # Stage all changes in entire repo
git add -u                     # Stage modifications and deletions (not new files)
git add -p                     # Interactive — stage hunks (chunks) selectively
git add -i                     # Interactive staging menu

# Interactive hunk staging (-p) — extremely useful
# y — stage this hunk
# n — skip this hunk
# s — split into smaller hunks
# e — manually edit the hunk
# q — quit
# a — stage all remaining hunks in this file
# d — skip all remaining hunks in this file
# ? — help

git restore --staged file.txt  # Unstage a file (keep working directory changes)
git restore file.txt           # Discard working directory changes (dangerous — unrecoverable)
```

## Committing
<!-- bite: 2422b5c3-6146-42ed-b8c0-a5ac42db4b11 -->

```bash
git commit                     # Open editor to write commit message
git commit -m "message"        # Inline commit message
git commit -am "message"       # Stage all tracked changes and commit (skip git add)
git commit --amend             # Amend last commit (opens editor)
git commit --amend --no-edit   # Amend last commit keeping same message
git commit --amend -m "new"    # Amend with new message
git commit --allow-empty -m "trigger CI"  # Commit with no changes (useful for CI)

# Commit with detailed message (title + body)
git commit -m "feat: add user auth

Implements JWT-based authentication with:
- Login endpoint with bcrypt password validation
- Token refresh mechanism
- Role-based middleware guards

Closes #42"
```

## .gitignore
<!-- bite: 2eb93a7f-c5a0-4d5b-b10f-5d692d179356 -->

```bash
# Patterns
file.txt               # Ignore specific file
*.log                  # Ignore all .log files
/build                 # Ignore build/ in root only (not src/build/)
build/                 # Ignore any directory named build
!important.log         # Un-ignore (negate a pattern)
**/logs                # Ignore logs/ in any subdirectory
doc/*.txt              # Ignore .txt in doc/ but not doc/sub/file.txt
doc/**/*.pdf           # Ignore all .pdf files anywhere under doc/

# Check why a file is ignored
git check-ignore -v filename

# Force-add an ignored file
git add -f ignored-file.txt

# List all ignored files
git ls-files --ignored --exclude-standard

# .gitignore only affects untracked files
# To stop tracking a file already committed:
git rm --cached file.txt           # Remove from index only (keep on disk)
git rm --cached -r directory/      # Recursive
echo "file.txt" >> .gitignore      # Then add to .gitignore
git commit -m "stop tracking file.txt"
```

## Step 1: one file staged, one not
<!-- bite: 79a9b107-f6b9-43cb-937b-5827689a753c -->

```bash
printf 'item,price\njollof rice,1500\nfried rice,1500\nplantain,500\n' > prices.csv
git add prices.csv
printf -- '- Moi moi\n' >> menu.md
git status
git diff
git diff --staged
```

`git status` should show `prices.csv` under "Changes to be committed" and `menu.md` under "Changes not staged for commit". `git diff` (folder against staging area) shows only the moi moi line; `git diff --staged` (staging area against last commit) shows only `prices.csv`.

**Done when:** for each of the two files, you can say which of the three trees holds which version.

## Step 2: commit only what's staged
<!-- bite: ef23092a-c080-46a1-b6dc-f6ea1882a3a6 -->

```bash
git commit -m "Add the price list"
git status                    # menu.md still modified
git add menu.md
git commit -m "Add moi moi"
```

The first commit took `prices.csv` and left the moi moi change sitting in your folder, because it was never staged.

**Done when:** `git lg` shows four commits and `git status` is clean.

## Step 3: stage part of a file
<!-- bite: 241076e7-5a89-4f3f-9642-2ae355c1e365 -->

Open `menu.md` and make two changes: change `- Plantain` to `- Plantain (dodo)`, and add `- Beans` at the end. Then:

```bash
git add -p menu.md
```

Git shows the changes one piece (a **hunk**) at a time and asks whether to stage this hunk. If both changes come as one hunk, press `s` to split it. Answer `y` for the dodo line and `n` for beans.

```bash
git commit -m "Call plantain dodo"
git commit -am "Add beans"
```

**Done when:** `git lg` shows the dodo change and the beans change as two separate commits.

## Step 4: unstage, then throw away
<!-- bite: 5f9215c4-93d0-4e2c-ae95-9314bdc8d181 -->

```bash
printf -- '- Pounded yam\n' >> menu.md
git add menu.md
git restore --staged menu.md     # out of the staging area, still in your folder
git status                       # modified, not staged
git restore menu.md              # gone from your folder too
```

The second `restore` really deletes your change: there's no copy anywhere, because it was never committed or stashed.

**Done when:** `git status` is clean and `menu.md` has no pounded yam.

## Your repo so far
<!-- bite: 4904df52-c457-48e8-9029-9fe2d3eb4316 -->

```text
mama-put-menu/
├── .gitignore
├── menu.md        jollof, fried rice, plantain (dodo), moi moi, beans
├── prices.csv     NEW: jollof 1500, fried rice 1500, plantain 500
└── README.md
```

Six commits on `main`, the last two made from one editing session.


---

## Check your understanding
<!-- bite: 7f3b1dad-0cae-4f8d-931c-c04f7eeae565 -->

Try each one before you open the answer.

1. <!-- q: gap id="9477f3d3" answers="working directory|working tree;index|staging area" -->
   `git add` moves changes from the ___ into the ___, and `git commit` turns the staging area into a new commit at HEAD.

   <details><summary>Answer</summary>

   From the working directory into the staging area. The staging area is your proposed next snapshot.

   </details>

2. <!-- q: mcq id="66d38127" -->
   You staged `app.js` and then edited it again. Which command shows only the changes you have staged?

   - [ ] `git diff`
   - [x] `git diff --staged`
   - [ ] `git diff HEAD`
   - [ ] `git status -s`

   <details><summary>Answer</summary>

   `git diff --staged` compares the staging area with HEAD. Plain `git diff` shows working directory against index, which here is the newer, unstaged edit. `git diff HEAD` shows both together.

   </details>

3. <!-- q: mcq id="968e2855" -->
   `git status -s` prints `MM app.js`. What does that mean?

   - [ ] The file was merged twice
   - [x] Some changes are staged and there are more unstaged changes on top
   - [ ] The file is untracked
   - [ ] The file was deleted and re-added

   <details><summary>Answer</summary>

   Modified and partially staged. The first column is the staging area, the second the working directory. `M ` would be fully staged, ` M` not staged at all.

   </details>

4. <!-- q: mcq id="f68406bd" -->
   A file called `.env` was committed a month ago. You add `.env` to `.gitignore`, but Git still shows changes to it. Why?

   - [ ] `.gitignore` only works after a restart
   - [x] `.gitignore` only affects untracked files, and `.env` is already tracked
   - [ ] The pattern needs to be `/.env`
   - [ ] Hidden files can't be ignored

   <details><summary>Answer</summary>

   `.gitignore` never applies to files Git already tracks. Run `git rm --cached .env` to stop tracking it (it stays on disk), then commit. If it held secrets, they are still in the history, so rotate them.

   </details>

5. <!-- q: exact id="30011dd8" answer="git add -p" accept="git add --patch" -->
   You changed two unrelated things in one file and want to commit them separately. What command lets you stage the file hunk by hunk?

   <details><summary>Answer</summary>

   `git add -p`. It shows each hunk and asks: `y` to stage, `n` to skip, `s` to split it smaller.

   </details>

6. <!-- q: mcq id="17a9f06d" -->
   Which of these destroys work that can't be recovered from Git?

   - [ ] `git restore --staged notes.md`
   - [x] `git restore notes.md` on a file with unstaged edits
   - [ ] `git rm --cached notes.md`
   - [ ] `git commit --amend --no-edit`

   <details><summary>Answer</summary>

   `git restore notes.md` throws away the unstaged edits in the working directory. They were never committed or staged, so Git has no copy. `--staged` only unstages, `rm --cached` keeps the file on disk, and an amended commit can still be found in the reflog.

   </details>

## Before moving on
<!-- bite: 6adfa6b4-116a-42cb-a3a1-a5dd55cdc06b -->

A file can be in three places at once: your folder, the staging area and the last commit. `git add` copies from the folder to the staging area, `git commit` turns the staging area into a commit, and `git restore` copies back the other way.

**Next:** [[git/05-branching|Branching]]. Every commit so far went straight onto `main`. Next you try new menu ideas on separate branches, so `main` stays the menu Mama Put actually serves.

## Related
<!-- bite: 78255e00-f2ae-4064-a094-8078eed9c7fb -->

- [[git/06-how-git-works|How Git Actually Works]] — what the staging area is a binary file *of*
- [[git/13-undoing-things-1|Undoing Things 1]] — `reset` is defined entirely in terms of these three trees
- [[git/17-conventions-and-hygiene-1|Conventions and Hygiene 1]] — what to put in the message you just learned to write
- [[git/index|Git course map]]

## About this lesson
<!-- bite: 38136c11-11c3-40ac-82a8-33c92cd3644d -->

**Level:** Beginner. **Covers:** The most important mental model in Git, and the staging, committing and `.gitignore` mechanics that sit on top of it. **Position:** Step 3 of the practice repository.
