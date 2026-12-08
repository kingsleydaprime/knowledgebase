---
id: 350327ef-e32d-4446-9980-820c4207b70f
---

# Investigating History

Investigating history is using Git's saved record to find out what changed, when, who changed it and why. Git can show you the full list of commits, the exact lines each one changed, and even help you find which commit brought in a bug. It is like checking your bank statement line by line to see where the money went.

## Before you start
<!-- bite: b91ba163-fd3d-46a9-a852-76f19c918f90 -->

You need [[git/08-remotes-and-collaboration|Remotes and Collaboration]] done: `mama-put-menu` and `ada-laptop` in step, with commits from both of you.

After this lesson you will be able to:

- add a checking script to the project;
- find who changed a line, when and why;
- find the commit that broke something with `git bisect`, by hand and automatically.

## Where we stopped
<!-- bite: 604053f2-1d76-43c3-9152-245ce499856f -->

The menu has commits from you and Ada, two merge commits, and a shared copy in `remote/`. Nobody has checked the prices automatically yet.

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

**Custom format specifiers:**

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

```bash
git show                       # Show latest commit
git show HEAD                  # Same
git show a1b2c3d               # Show specific commit
git show HEAD~2                # Show commit 2 before HEAD
git show HEAD:file.txt         # Show file contents at HEAD
git show main:src/app.js       # File contents on main branch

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


---

## Git Bisect — Finding Bugs with Binary Search
<!-- bite: 5cf07e87-2c1e-4d29-9c05-5a80fffa4163 -->

`git bisect` performs a binary search through commit history to find the commit that introduced a bug. Instead of manually checking commits, you tell Git "good" or "bad" and it narrows down to the culprit in O(log n) steps.

```bash
git bisect start                       # Start bisect session
git bisect bad                         # Current commit has the bug
git bisect good v1.0.0                 # v1.0.0 was working
# Git checks out the midpoint commit

# Test the code, then:
git bisect good                        # This commit is fine
git bisect bad                         # This commit has the bug
# Repeat until Git identifies the first bad commit

git bisect reset                       # End session, return to original HEAD

# Full example:
git bisect start
git bisect bad HEAD                    # Current HEAD is broken
git bisect good HEAD~50                # 50 commits ago it was working
# Git will need ~6 steps (log2(50)) to find the bad commit
```

### Automated Bisect

```bash
# If you have a test script that exits 0 (pass) or non-zero (fail):
git bisect start
git bisect bad HEAD
git bisect good v1.0.0
git bisect run ./test.sh               # Automatically bisects using the script

# The script receives each commit as the working directory
# and should exit 0 if good, 1 if bad, 125 if the commit can't be tested
```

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

**Done when:** it prints `all prices ok`, and the commit is pushed. Lessons 14 and 17 run this same script for you.

## Step 2: question your own history
<!-- bite: 2d2c7cbf-b677-4aa2-8206-8f9d8182dc6e -->

```bash
git log --oneline -- prices.csv     # every commit that touched prices
git log -S "Suya" --oneline         # the commit that added or removed "Suya"
git blame prices.csv                # who last changed each line
git shortlog -sn                    # commits per person
```

Look at the jollof line in `git blame`. It should name the merge commit from lesson 05, not "Raise jollof rice to 1800": you typed 1700 while resolving that conflict, so the merge commit wrote that line.

**Done when:** you can answer: who added suya and on what day, and which commit set jollof rice to 1700.

## Step 3: get the bisect repo
<!-- bite: 9ef6d7b8-1477-43e2-b8ec-b01dba04e8c9 -->

```bash
cd ~/git-practice
curl -O https://raw.githubusercontent.com/kingsleydaprime/knowledgebase/main/git/data/make-bisect.sh
bash make-bisect.sh
cd bisect-practice
./check-prices.sh
git log --oneline | wc -l
```

The check should fail with `bad price for zobo: '6OO'`: the letter O twice, which looks like 600 but isn't a number. There are 30 commits. The first one is tagged `opening-day`, and it passed.

**Done when:** you've seen the failure and know there are 30 commits to search.

## Step 4: bisect by hand
<!-- bite: 56a0bef1-5a18-49b0-befe-b0f1f2a026a4 -->

```bash
git bisect start
git bisect bad                  # the current commit is broken
git bisect good opening-day     # this one was fine
```

Git checks out a commit halfway between. Run `./check-prices.sh`, then type `git bisect good` or `git bisect bad` depending on the result. Repeat. With 30 commits it takes about 5 rounds, because each answer halves what's left.

**Done when:** Git prints `<hash> is the first bad commit` and the message is "Update zobo price". Then `git bisect reset` to go back to `main`.

## Step 5: let bisect run the test
<!-- bite: eaaedb80-ec25-4d3d-b4a0-e04c1c480961 -->

```bash
git bisect start HEAD opening-day
git bisect run ./check-prices.sh
git bisect reset
```

`bisect run` uses the script's exit code: 0 means good, anything from 1 to 127 except 125 means bad. That's why `check-prices.sh` ends with `exit "$status"`.

**Done when:** it names the same commit as Step 4 without you typing good or bad once.

## Your repo so far
<!-- bite: a05d445d-5e27-4248-a8ea-4e13dfb49416 -->

```text
mama-put-menu/
├── check-prices.sh   NEW: fails on any price that isn't a whole number above 0
├── menu.md
├── prices.csv
└── README.md
```

Pushed to `remote/`. Also in `~/git-practice`: `bisect-practice/`, which you can delete.

---

## Check your understanding
<!-- bite: ee4237ad-2836-4c82-96bd-ee349987ab15 -->

Try each one before you open the answer.

1. <!-- q: exact id="ac31e650" answer="7" -->
   You start `git bisect` with the current commit bad and a commit 100 commits back good. About how many good/bad tests does Git need, at most, to find the first bad commit?

   <details><summary>Answer</summary>

   About 7, because 2⁷ = 128 is the first power of 2 at or above 100. Each test halves the range that's left, so it takes log₂(100) ≈ 6.6 steps, rounded up.

   </details>

2. <!-- q: mcq id="2df0d4b9" -->
   What does `git log main..feature` list?

   - [x] Commits on `feature` that aren't on `main`
   - [ ] Commits on `main` that aren't on `feature`
   - [ ] Every commit on both branches
   - [ ] Commits on either branch but not both

   <details><summary>Answer</summary>

   Commits reachable from `feature` but not from `main`: what the feature adds. `feature..main` is the other way round, and three dots (`main...feature`) gives commits on either but not both.

   </details>

3. <!-- q: exact id="8794e3bc" answer="git log -S" accept="git log -S calculateDiscount" -->
   A function called `calculateDiscount` vanished from the code and you want the commit that removed it. Which `git log` option searches for commits that added or removed a given string? Give the command and the option.

   <details><summary>Answer</summary>

   `git log -S "calculateDiscount"`, the pickaxe. It lists commits whose changes added or removed that exact string. `-G` does the same with a regular expression.

   </details>

4. <!-- q: mcq id="4a75146a" -->
   You want to see who last changed lines 40 to 55 of `server.js`. Which command?

   - [ ] `git log -5 server.js`
   - [x] `git blame -L 40,55 server.js`
   - [ ] `git show server.js`
   - [ ] `git shortlog server.js`

   <details><summary>Answer</summary>

   `git blame -L 40,55 server.js` shows the commit, author and date that last touched each of those lines.

   </details>

5. <!-- q: mcq id="6fd5e007" -->
   `HEAD` is a merge commit. Which reference names its second parent, the tip of the branch that was merged in?

   - [ ] `HEAD~2`
   - [x] `HEAD^2`
   - [ ] `HEAD~1`
   - [ ] `HEAD@{2}`

   <details><summary>Answer</summary>

   `HEAD^2`. `^` picks a parent, so `^2` is the second parent. `HEAD~2` goes back two generations along first parents, and `HEAD@{2}` is where HEAD pointed two moves ago, from the reflog.

   </details>

6. <!-- q: open id="161f6546" -->
   You have a script `test.sh` that exits 0 when the bug is absent and 1 when it is present. How does `git bisect run` save you work?

   <details><summary>Answer</summary>

   After `git bisect start`, `git bisect bad` and `git bisect good <commit>`, run `git bisect run ./test.sh`. Git checks out each midpoint, runs the script, and reads its exit code as good (0) or bad (1–127, except 125, which means "can't test this one, skip it"). It repeats until it names the first bad commit, with no manual testing. Finish with `git bisect reset`.

   </details>

## Before moving on
<!-- bite: 4f31c3f6-4a03-4d45-9a05-6700cf0e9093 -->

History answers questions: `log` with `-S` or a path finds when, `blame` finds who last touched a line, and `bisect` halves the search until one commit is left. A script that exits 0 or 1 lets bisect do it alone.

**Next:** [[git/10-undoing-things|Undoing Things]]. You can now find a bad commit. Next you undo things, including the mistakes that look permanent, in a drill where you break a repository on purpose.

## Related
<!-- bite: a06523a0-fcc1-45ad-bc79-fd461814e793 -->
- [[git/12-conventions-and-hygiene|Conventions and Hygiene]] — good messages are what make `log` searchable at all
- [[git/git-troubleshooting|Troubleshooting]] — when investigation turns into recovery
- [[devops/01-linux/03-file-operations|File Operations (Linux)]] — `grep` and pipes, which most of these commands feed into
- [[git/index|Git course map]]

## About this lesson
<!-- bite: 92573c1e-3c77-4108-a825-1103c4647993 -->

- **Not run yet:** the steps haven't been run, so the outputs here are what Git should print, not what it printed. Listed in labs/README.md, "Labs not run yet".

**Level:** Intermediate. **Covers:** Reading the past: `log` and its filters, `show`, `diff`, `blame`, `shortlog`, and `bisect` for finding the commit that broke something by binary search. **Position:** Lesson 9 of 17, step 9 of the practice repository. Scenario script: `git/data/make-bisect.sh`.
