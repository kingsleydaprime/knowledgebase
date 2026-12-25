---
id: 350327ef-e32d-4446-9980-820c4207b70f
---

# Investigating History 1: Log, Diff and Blame

**Investigating history is using Git's saved record to find out what changed, when, who changed it and why.**

## Before you start
<!-- bite: b91ba163-fd3d-46a9-a852-76f19c918f90 -->

You need [[git/10-remotes-and-collaboration|Remotes and Collaboration]] done: `mama-put-menu` and `ada-laptop` in step, with commits from both of you.

After this lesson you will be able to:

- add a checking script to the project;
- find who changed a line, when and why;
- search the history by path, by word and by author.

## What investigating history is
<!-- bite: bcfbf930-7ceb-4b6b-95c6-da44f322f846 -->

With commits from you and Ada in one history, memory stops being enough: who added suya, which commit set the jollof price, and which change quietly broke a price are all questions the saved record can answer. What if a wrong price last month could be traced to the single commit that wrote it, without reading forty commits by hand? Asking the record those questions is investigating history.

## Think of it like this
<!-- bite: bef351ed-6344-428c-bba5-cc71bea53745 -->

Think of checking your bank statement line by line to see where the money went. Each entry has a date, an amount and a name attached, and puzzling entries can be chased back to the transaction that caused them.

**Where the analogy stops working.** A statement only lists; Git can also show the exact lines a commit changed, and name who last touched each line now.

## Where we stopped
<!-- bite: 604053f2-1d76-43c3-9152-245ce499856f -->

The menu has commits from you and Ada, two merge commits, and a shared copy in `remote/`. Nobody has checked the prices automatically yet.

## Terms used in investigating history
<!-- bite: 9088d889-1a1a-4910-be60-3fb5f307e192 -->

1. **Commit range**: Two commits joined by dots, such as `main..feature`. It means the commits reachable from the second that are not reachable from the first.
2. **Pickaxe**: The `git log -S` search, named for digging. It lists the commits whose changes added or removed one exact string.
3. **Blame**: The report from `git blame` naming, for each line of a file, the commit that last changed it, with its author and date.

## git log
<!-- bite: 44bcd223-4403-4d93-bcc1-ea43797c280d -->

```bash
git log                        # Full log
git log --oneline              # One line per commit
git log --graph                # ASCII branch graph
git log --oneline --graph --decorate --all   # The most useful view
git log -5                     # Last 5 commits
git log --since="2 weeks ago"
git log --until="2024-01-01"
git log --author="Kingsley"
git log --grep="auth"          # Commits with "auth" in message
git log -S "function_name"     # Commits that added/removed this string (pickaxe)
git log -G "regex"             # Commits where diff matches regex
git log --follow file.txt      # Follow file through renames
git log -- file.txt            # Commits touching file.txt
git log main..feature          # Commits in feature not in main
git log feature..main          # Commits in main not in feature
git log main...feature         # Commits in either but not both (symmetric diff)
git log --stat                 # Show files changed per commit
git log --patch                # Show full diff for each commit
git log --format="%H %an %s"   # Custom format
git log --no-merges            # Exclude merge commits
git log --merges               # Show only merge commits
```

## git log: custom format specifiers
<!-- bite: c9d9c166-1065-4b74-bc5d-389ba34ef0f9 -->

`git log --format` takes a pattern built from these custom format specifiers:

```text
%H  — commit hash (full)
%h  — commit hash (abbreviated)
%an — author name
%ae — author email
%ad — author date
%ar — author date, relative
%cn — committer name
%s  — subject (first line)
%b  — body
%D  — ref names
```

## git show and diff
<!-- bite: dd23f69f-6900-43e5-a327-09875dd52b62 -->

`git show` prints one commit: its message and the lines it changed. Given a commit and a file path, it prints the file as it was then.

```bash
git show                       # Show latest commit
git show HEAD                  # Same
git show a1b2c3d               # Show specific commit
git show HEAD~2                # Show commit 2 before HEAD
git show HEAD:file.txt         # Show file contents at HEAD
git show main:src/app.js       # File contents on main branch
```

## Naming a commit
<!-- bite: 021325e8-713d-4c01-bd4f-2152ef71be17 -->

Every command in this lesson needs a commit to work on. You can give its ID, or name it by where it sits from `HEAD`, by its parent, or by a time.

```bash
# Commit references
HEAD                           # Current commit
HEAD~1 or HEAD~               # One commit back
HEAD~3                         # Three commits back
HEAD^                          # First parent (same as HEAD~1 for regular commits)
HEAD^2                         # Second parent (only for merge commits)
a1b2c3d^                       # Parent of this commit
@{yesterday}                   # Commit at yesterday's time
@{2.weeks.ago}                 # Two weeks ago
main@{1}                       # Previous position of main
```

## git diff
<!-- bite: d6f70a1c-1ca9-4e6a-8b07-5ef6da666f3e -->

`git diff` shows the lines that differ between two places: your folder, the staging area, a commit or a branch.

```bash
git diff                       # Working directory vs index
git diff --staged              # Index vs HEAD (what will be committed)
git diff HEAD                  # Working directory vs HEAD
git diff main feature          # Difference between two branches
git diff a1b2c3d b2c3d4e       # Difference between two commits
git diff HEAD~3                # Working dir vs 3 commits ago
git diff -- file.txt           # Diff only for specific file
git diff --stat                # Summary of changes
git diff --word-diff           # Word-level diff (good for prose)
git diff --ignore-whitespace   # Ignore whitespace changes
```

## git blame
<!-- bite: 2477ef83-5f42-476a-b920-881ae53aac40 -->

```bash
git blame file.txt             # Show who last changed each line
git blame -L 10,20 file.txt    # Only lines 10-20
git blame -w file.txt          # Ignore whitespace changes
git blame -C file.txt          # Detect lines moved from other files
git blame a1b2c3d -- file.txt  # Blame at a specific commit

# Reading blame output:
# SHA    (author    date    line_number) content
# a1b2c3 (Kingsley  2026-01 10)         const app = express();
```

## git shortlog
<!-- bite: d22294b4-6172-4563-b7b6-148fcb0d24b4 -->

```bash
git shortlog                   # Commits grouped by author
git shortlog -sn               # Summary: count, sorted numerically
git shortlog -sn --no-merges   # Exclude merge commits
git shortlog -sn main..feature # Commits in feature not in main
```

## Seeing blame name the merge commit
<!-- bite: af6858a3-5ace-4043-9d15-b67f409ec6b4 -->

Step 2's jollof line, traced back to the commit that wrote it:

![Two commits that changed the jollof line, Raise jollof rice to 1800 on price-rise and Jollof rice 1600 on main, both feeding the merge commit where you typed 1700 while resolving the conflict, and git blame on prices.csv naming that merge commit for the jollof line, not either of the two price commits, and the next commit, Add suya, which git log -S suya finds.](images/git-blame-merge.svg)

## Step 1: a script that checks the prices
<!-- bite: 4aa476e9-07a6-4b66-8da4-fcf1f7f69aac -->

Save this as `check-prices.sh` in `mama-put-menu`:

```bash
#!/usr/bin/env bash
# check-prices.sh: every price in prices.csv must be a whole number above 0.
status=0
while IFS=, read -r item price; do
  if ! [[ "$price" =~ ^[1-9][0-9]*$ ]]; then
    echo "bad price for $item: '$price'"
    status=1
  fi
done < <(tail -n +2 prices.csv)
if [ "$status" -eq 0 ]; then echo "all prices ok"; fi
exit "$status"
```

```bash
chmod +x check-prices.sh
./check-prices.sh                 # all prices ok
git add check-prices.sh && git commit -m "Add a script that checks prices"
git push
```

**Done when:** it prints `all prices ok`, and the commit is pushed. [[git/21-github-and-ci-1|Lesson 21]] and [[git/27-hooks-and-signing-1|lesson 27]] run this same script for you.

## Step 2: question your own history
<!-- bite: 2d2c7cbf-b677-4aa2-8206-8f9d8182dc6e -->

```bash
git log --oneline -- prices.csv     # every commit that touched prices
git log -S "Suya" --oneline         # the commit that added or removed "Suya"
git blame prices.csv                # who last changed each line
git shortlog -sn                    # commits per person
```

Look at the jollof line in `git blame`. It should name the merge commit from [[git/07-merging|lesson 07]], not "Raise jollof rice to 1800": you typed 1700 while resolving that conflict, so the merge commit wrote that line.

**Done when:** you can answer: who added suya and on what day, and which commit set jollof rice to 1700.

## Your repo so far
<!-- bite: a05d445d-5e27-4248-a8ea-4e13dfb49416 -->

```text
mama-put-menu/
├── check-prices.sh   NEW: fails on any price that isn't a whole number above 0
├── menu.md
├── prices.csv
└── README.md
```

Pushed to `remote/`.

---

## Check your understanding
<!-- bite: ee4237ad-2836-4c82-96bd-ee349987ab15 -->

Try each one before you open the answer.

1. <!-- q: mcq id="2df0d4b9" -->
   What does `git log main..feature` list?

   - [x] Commits on `feature` that aren't on `main`
   - [ ] Commits on `main` that aren't on `feature`
   - [ ] Every commit on both branches
   - [ ] Commits on either branch but not both

   <details><summary>Answer</summary>

   Commits reachable from `feature` but not from `main`: what the feature adds. `feature..main` is the other way round, and three dots (`main...feature`) gives commits on either but not both.

   </details>

2. <!-- q: exact id="8794e3bc" answer="git log -S" accept="git log -S calculateDiscount" -->
   A function called `calculateDiscount` vanished from the code and you want the commit that removed it. Which `git log` option searches for commits that added or removed a given string? Give the command and the option.

   <details><summary>Answer</summary>

   `git log -S "calculateDiscount"`, the pickaxe. It lists commits whose changes added or removed that exact string. `-G` does the same with a regular expression.

   </details>

3. <!-- q: mcq id="4a75146a" -->
   You want to see who last changed lines 40 to 55 of `server.js`. Which command?

   - [ ] `git log -5 server.js`
   - [x] `git blame -L 40,55 server.js`
   - [ ] `git show server.js`
   - [ ] `git shortlog server.js`

   <details><summary>Answer</summary>

   `git blame -L 40,55 server.js` shows the commit, author and date that last touched each of those lines.

   </details>

4. <!-- q: mcq id="6fd5e007" -->
   `HEAD` is a merge commit. Which reference names its second parent, the tip of the branch that was merged in?

   - [ ] `HEAD~2`
   - [x] `HEAD^2`
   - [ ] `HEAD~1`
   - [ ] `HEAD@{2}`

   <details><summary>Answer</summary>

   `HEAD^2`. `^` picks a parent, so `^2` is the second parent. `HEAD~2` goes back two generations along first parents, and `HEAD@{2}` is where HEAD pointed two moves ago, from the reflog.

   </details>

## Before moving on
<!-- bite: 213a9541-b8d7-46a7-9bd9-8ddc2e03280c -->

History answers questions: `log` with a path, `-S` or `--author` finds when and who, `show` and `diff` show what, and `blame` names the commit that last touched each line.

**Next:** [[git/12-investigating-history-2|Investigating History 2]]. These commands answer questions you already know how to ask. But when the price check fails today and passed a month ago, with thirty commits in between, you don't know which commit to ask about. Next you let Git halve the search for you.

## Related
<!-- bite: a06523a0-fcc1-45ad-bc79-fd461814e793 -->

- [[git/17-conventions-and-hygiene-1|Conventions and Hygiene 1]] — good messages are what make `log` searchable at all
- [[git/12-investigating-history-2|Investigating History 2]] — finding the commit that broke something, with `git bisect`
- [[git/git-troubleshooting|Troubleshooting]] — when investigation turns into recovery
- [[devops/01-linux/03-file-operations|File Operations (Linux)]] — `grep` and pipes, which most of these commands feed into
- [[git/index|Git course map]]

## About this lesson
<!-- bite: 92573c1e-3c77-4108-a825-1103c4647993 -->

**Level:** Intermediate. **Covers:** Reading the past: `log` and its filters, `show`, naming a commit, `diff`, `blame` and `shortlog`. Part 1 of 2 on investigating history. **Position:** Step 9 of the practice repository.
