---
id: 6c3afb5a-825d-4c52-b656-8b086f7b4aa6
---

# Your First Commits

**A commit is a saved snapshot of every file in your project at one moment, with who saved it and why.**

## Before you start
<!-- bite: 9023cfe8-cd2d-4d1d-a1a8-fa46ff3aa20c -->

You need [[git/02-installing-and-setting-up-git-2|Installing and Setting Up Git 2]] done: Git 2.35 or newer knows your name and email, the `lg` alias works, and `~/git-practice/mama-put-menu` is an empty repository.

After this lesson you will be able to:

- save a file into Git with `git add` and `git commit`;
- read the history with `git log` and `git lg`;
- keep files out of a repository with `.gitignore`.

## What a commit is
<!-- bite: 52a734ae-221d-487d-b44a-354aee1e67d9 -->

When you save a file in most tools, the old version is gone. What if every save kept the whole folder exactly as it was, plus who saved it and why? That kept save is a commit.

Saving takes two moves. `git add` picks which changes go into the next commit, and `git commit` saves them with a message. Every commit gets a short ID, such as `3f9a2c1`, so you can name it later.

## Think of it like this
<!-- bite: b4002850-940e-45f7-8644-5074e7553580 -->

Think of a dated photo album of one folder on a shelf. Every save takes a fresh photograph of the whole folder, labels it with who changed what and why, and shelves it in order. To see an earlier state you open the earlier photograph.

**Where the analogy stops working.** Photographs store whole pictures every time; Git keeps each distinct file content only once and reuses it, so unchanged files cost nothing extra to keep.

## Where we stopped
<!-- bite: 1a97458d-2dbf-4ebe-805d-74e61223ce3f -->

`mama-put-menu` is an empty repository: Git is set up, the hidden `.git` folder exists, and nothing is saved yet. This lesson makes its first two commits.

## Terms used in your first commits
<!-- bite: fa4c787e-b15e-4f7a-837f-6b10d1ddc591 -->

1. **Commit**: A saved snapshot of every tracked file, with an author, a time, a message and a link to the commit before it.
2. **Commit ID**: The name Git gives each commit, a long string of letters and numbers made from its contents. Git usually shows only the first seven characters, such as `3f9a2c1`.
3. **Staging**: Choosing which changes go into the next commit, with `git add`. Only staged changes are saved.
4. **Tracked and untracked**: A tracked file is one Git is already keeping history for. An untracked file is in the folder, but Git has never been told to keep it.
5. **Log**: The list of commits, newest first, that `git log` prints.

## Saving with add and commit
<!-- bite: f76058e0-5021-4f9a-93c6-160d1d99dd33 -->

```bash
git status                 # what has changed, and what is staged
git add menu.md            # stage this file for the next commit
git commit -m "Add the menu"   # save everything staged, with a message
```

`git status` is the command to run whenever you are unsure. It says which branch you are on, which files changed, and which of those are staged.

A good message says what the commit does, in a few words: "Add the menu", not "update".

## Reading the history
<!-- bite: 78a2bb98-0734-4a48-83c3-0903ea780e60 -->

```bash
git log                    # every commit: ID, author, date, message
git log --oneline          # one line per commit
git lg                     # one line per commit, drawn as a graph (your alias)
git show                   # the last commit and the lines it changed
```

The newest commit is at the top. Each commit points back at the one before it, which is how Git knows the order.

## Step 1: the first commit
<!-- bite: 1c7111e8-c248-4ae2-8527-cc4a2847ce0d -->

```bash
cd ~/git-practice/mama-put-menu
printf '# Mama Put menu\n\n- Jollof rice\n- Fried rice\n- Plantain\n' > menu.md
git status
git add menu.md
git commit -m "Add the menu"
```

The first `git status` should list `menu.md` as untracked. The commit should print `[main (root-commit) 3f9a2c1] Add the menu` and `1 file changed, 5 insertions(+)`. Your seven characters will be different, because the ID is made from your name, email and the time as well as the file.

**Done when:** `git log --oneline` shows one commit.

## Step 2: a second commit, with a README and a .gitignore
<!-- bite: b23e3607-f67d-4c3f-92dc-96d67fee378d -->

```bash
printf '# Mama Put menu\n\nThe menu and prices for Mama Put, kept in Git.\n' > README.md
printf '*.tmp\n.DS_Store\n' > .gitignore
touch notes.tmp
git status
```

`git status` should list `README.md` and `.gitignore` as untracked, and say nothing about `notes.tmp`: the `.gitignore` hides it.

```bash
git add README.md .gitignore
git commit -m "Add README and .gitignore"
git lg
```

**Done when:** `git status` says `nothing to commit, working tree clean`, even though `notes.tmp` is still in the folder, and `git lg` shows two commits with "Add README and .gitignore" on top.

## Step 3: look back at the first commit
<!-- bite: b3de1977-fb66-4c6d-b9c1-64aecc05c7fa -->

```bash
git log --oneline
git show HEAD~1 --stat
```

`HEAD~1` means "one commit before the newest". `git show` on it should print "Add the menu" and `menu.md | 5 +++++`: the first commit is still there, exactly as you saved it.

**Done when:** you've seen both commits and the file each one added.

## Your repo so far
<!-- bite: 158b6d10-e585-4932-9284-b4cfcaf34471 -->

```text
~/git-practice/
└── mama-put-menu/
    ├── .git/
    ├── .gitignore     NEW: hides *.tmp and .DS_Store
    ├── menu.md        NEW
    ├── notes.tmp      ignored
    └── README.md      NEW
```

Two commits on `main`: "Add the menu", then "Add README and .gitignore".

---

## Check your understanding
<!-- bite: 81dc69c9-2e89-4a8f-9cf7-3085b991411e -->

Try each one before you open the answer.

1. <!-- q: mcq id="a7d3e915" -->
   You edited `menu.md` and ran `git commit -m "Change prices"` without running `git add`. Git prints `no changes added to commit`. Why?

   - [ ] The message is too short
   - [x] Nothing was staged, and a commit saves only staged changes
   - [ ] `menu.md` is in `.gitignore`
   - [ ] You need to run `git init` again

   <details><summary>Answer</summary>

   Nothing was staged. `git add menu.md` first, then commit. (`git commit -am` stages and commits files Git already tracks in one go; you'll use it in later lessons.)

   </details>

2. <!-- q: gap id="3c8b0f42" answers="add;commit" -->
   To save a change, you first run `git ___` to stage it, then `git ___` to save it with a message.

   <details><summary>Answer</summary>

   `git add`, then `git commit`.

   </details>

3. <!-- q: mcq id="e51f7a6d" -->
   A folder has `price-list.md`, `draft.tmp` and a `.gitignore` containing `*.tmp`. What does `git status` list as untracked?

   - [ ] `price-list.md` and `draft.tmp`
   - [x] `price-list.md` and `.gitignore`
   - [ ] Only `draft.tmp`
   - [ ] Nothing, because `.gitignore` hides everything

   <details><summary>Answer</summary>

   `price-list.md` and `.gitignore`. The pattern `*.tmp` hides `draft.tmp`; `.gitignore` itself is an ordinary file that you commit like any other.

   </details>

4. <!-- q: exact id="9b2c4e80" answer="git log --oneline" accept="git lg" -->
   What command prints the history with one line per commit (not your alias)?

   <details><summary>Answer</summary>

   `git log --oneline`. Your `lg` alias adds `--graph --decorate --all` to it.

   </details>

5. <!-- q: open id="d06a1f37" -->
   Two people run the same `git commit -m "Add the menu"` on the same file. Why do their commit IDs differ?

   <details><summary>Answer</summary>

   The ID is made from everything in the commit, not just the file: the author's name and email and the time are part of it. Different author or a different second gives a different ID.

   </details>

## Before moving on
<!-- bite: 6e1555b1-0e55-4d57-905e-5eddd776f97b -->

A commit is a snapshot of the whole project. `git add` chooses what goes in, `git commit` saves it, `git log` reads the history back, and `.gitignore` keeps clutter out.

**Next:** [[git/04-the-three-trees|The Three Trees]]. You've run `git add` and `git commit` twice without looking at what happens between them. Next: the three places a file lives, and how to commit only part of what you changed.

## Related
<!-- bite: d536908e-61a3-4221-bf8b-79a3cda08b07 -->

- [[git/01-installing-and-setting-up-git-1|Installing and Setting Up Git 1]] — where the name and email inside every commit come from
- [[git/06-how-git-works|How Git Actually Works]] — what a commit looks like inside `.git`, after you've branched
- [[git/index|Git course map]]

## About this lesson
<!-- bite: f0ad2afa-8161-4c5c-a4bd-1e7b1c88c328 -->

**Level:** Beginner. **Covers:** `git add`, `git commit`, `git status`, `git log`, `git show` and a project `.gitignore`. **Position:** Step 2 of the practice repository (`mama-put-menu`).
