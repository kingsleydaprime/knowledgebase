---
id: 8cb6c959-1721-410f-b903-fab71084a958
---

# Remotes and Collaboration

**A remote is a copy of your Git project kept somewhere else, usually on a site like GitHub, so other people can share it.**

## Before you start
<!-- bite: aad2fa7f-2a6d-4530-8123-0b113ea42856 -->

You need [[git/09-merge-vs-rebase|Merge vs Rebase]] done, and `mama-put-menu` on `main` with a clean working tree. No GitHub account is needed yet: this lesson's shared copy is a folder on your own computer.

After this lesson you will be able to:

- push to a remote and set up tracking;
- fetch, look at what came in, then merge it;
- deal with a rejected push when someone else pushed first.

## What a remote is
<!-- bite: 142d8e28-188c-40b4-82ea-d7d7020111c2 -->

One laptop holding the only copy is a single point of failure: if it dies, the menu dies with it, and nobody else can work on it at all. What is kept elsewhere that you push your commits up to and pull other people's commits down from? That second copy is a remote, and `origin/main` is your laptop's memory of where its `main` was at the last fetch.

## Think of it like this
<!-- bite: 74c86a85-7681-4653-81d9-b43f10c51fe7 -->

It works a bit like a shared Google Drive folder, except every change is tracked and nothing is overwritten by accident. Pushing puts your newest version up for everyone, and fetching brings theirs down for you to look at first.

**Where the analogy stops working.** A shared folder holds one latest file; a remote holds the whole history, and two copies that both moved on have diverged until somebody combines them.

## Where we stopped
<!-- bite: da45d078-fe03-45fb-a139-12c98970b17c -->

`mama-put-menu` lives only on your laptop. If your laptop died, the menu would die with it, and nobody else can work on it.

## Terms used in remotes
<!-- bite: 64cfaf07-e8cf-414e-b548-9d80d806d18b -->

1. **Remote**: A copy of your repository kept somewhere else. You push your work up to it and pull other people's work down from it.
2. **Origin**: The conventional name for your main remote, usually your own copy. `origin/main` is your local memory of that remote branch at the last fetch.
3. **Upstream**: In the fork workflow, the remote pointing at the original project. You fetch from it to stay up to date, and push to your fork instead.
4. **Fetch**: Downloading remote changes without integrating them. Your files and branch do not change until you merge or rebase what arrived.
5. **Pull**: Fetching, then integrating what arrived by merging or rebasing. It is `git fetch` plus a second step.
6. **Fork**: A copy of someone else's project under your own account. Contributors without write access work in a fork and offer the work back.
7. **Bare repository**: A repository holding only the contents of a `.git` folder, with no working files beside it. That is what a shared remote is.

## Fetching and pulling
<!-- bite: cd446072-c148-439d-bea2-20516119bafa -->

```bash
# Fetch — download remote changes but don't integrate
git fetch                      # Fetch from all remotes
git fetch origin               # Fetch from origin
git fetch origin main          # Fetch specific branch
git fetch --all                # Fetch all remotes
git fetch --prune              # Also delete local refs to deleted remote branches

# Pull — fetch + integrate (merge or rebase depending on config)
git pull                       # Pull current branch from its upstream
git pull origin main           # Pull specific remote/branch
git pull --rebase              # Pull with rebase instead of merge
git pull --ff-only             # Only pull if fast-forward (safe — refuses if diverged)
git pull --no-ff               # Always create merge commit on pull

# The safest pull workflow:
git fetch origin               # Download without integrating
git log HEAD..origin/main      # See what's new
git merge origin/main          # Integrate when ready
```

## Pushing
<!-- bite: 7ea9e6e8-ec58-407b-8eb9-02ba8815206a -->

```bash
git push                       # Push current branch to its upstream
git push origin main           # Push to specific remote/branch
git push -u origin feature     # Push and set upstream tracking
git push --all                 # Push all branches
git push --tags                # Push all tags
git push origin :branch        # Delete remote branch (old syntax)
git push origin --delete branch  # Delete remote branch (modern)

# Force push (use with extreme caution)
git push --force               # DANGEROUS — overwrites remote history
git push --force-with-lease    # Safer — fails if remote has commits you haven't fetched
# Always use --force-with-lease over --force when you must force-push

# Push a specific local branch to a differently named remote branch
git push origin local-branch:remote-branch
```

## Working with forks
<!-- bite: 8dbf0da9-bad6-41bc-8c54-78cba4abec3a -->

```bash
# Fork workflow
git clone https://github.com/you/repo.git   # Clone your fork
git remote add upstream https://github.com/original/repo.git  # Add upstream

# Keep fork updated
git fetch upstream
git checkout main
git merge upstream/main        # Or: git rebase upstream/main
git push origin main           # Push to your fork

# Open a PR: push your feature branch to your fork, then PR on GitHub
git push -u origin feature/my-feature
```

## Step 1: a shared copy, no account needed
<!-- bite: add56e57-11d1-48ac-a7e9-ff3dcf06ed04 -->

A **bare** repository is just the contents of `.git`, with no working folder. That's what GitHub keeps on its servers, and you can make one yourself:

```bash
cd ~/git-practice
git init --bare -b main remote/mama-put-menu.git
cd mama-put-menu
git remote add origin ~/git-practice/remote/mama-put-menu.git
git push -u origin main
git branch -vv
```

`-u` makes `main` track `origin/main`, so later `git push` and `git status` know where to compare.

**Done when:** `git branch -vv` shows `[origin/main]` beside `main`.

## Step 2: ada's laptop
<!-- bite: 73597bd0-90b3-48ef-b159-c45222802775 -->

```bash
cd ~/git-practice
git clone remote/mama-put-menu.git ada-laptop
cd ada-laptop
git config user.name "Ada"
git config user.email "ada@example.com"
printf -- '- Suya\n' >> menu.md
git commit -am "Add suya"
git push
```

The `git config` lines have no `--global`, so they only apply to Ada's folder.

**Done when:** the push prints `main -> main`.

## Step 3: fetch, look, then merge
<!-- bite: f644d2cf-7a2e-4e29-a55e-7716cb610b9c -->

Back on your laptop:

```bash
cd ~/git-practice/mama-put-menu
git fetch
git status                         # behind 'origin/main' by 1 commit
git log --oneline main..origin/main
git merge origin/main
```

`fetch` only downloads; your files don't change until you merge. The `main..origin/main` log shows what's coming before you take it.

**Done when:** your `menu.md` has suya, and `git log -1 --format=%an` prints `Ada`.

## Step 4: a rejected push
<!-- bite: aed07c3c-9e97-4328-88cb-973f1402adb3 -->

Make a change on each laptop without pulling in between. In `ada-laptop`: add `- Puff-puff` to `menu.md`, commit, `git push`. In `mama-put-menu`: add `Open from 9am on weekdays.` to `README.md`, commit, then:

```bash
git push
```

It should be rejected: `! [rejected] main -> main (fetch first)`. Ada's commit is on the remote and not in your copy. Bring it in, then push:

```bash
git fetch
git rebase origin/main     # your commit isn't pushed yet, so rebase is safe
git push
```

Finally, in `ada-laptop`, run `git pull`.

**Done when:** `git log -1 --format=%H` prints the same hash in both laptops.

## Seeing a rejected push, then agreement
<!-- bite: f54f0447-2f76-4de1-9297-58d742d58e3c -->

Step 4, from both laptops moving at once to both agreeing:

![Ada pushing first to the shared bare remote, your laptop holding an unpushed weekday-hours commit, your push rejected with fetch first, and a final box where fetching, rebasing and pushing leave both laptops at the same HEAD hash.](images/git-remote-divergence.svg)

## Your repo so far
<!-- bite: 225deee8-5805-4bf4-a85e-ee4aec51b0b6 -->

```text
~/git-practice/
├── remote/mama-put-menu.git    NEW: the shared copy
├── ada-laptop/                 NEW: Ada's clone
└── mama-put-menu/              origin → remote/mama-put-menu.git
```

The menu now has suya and puff-puff (Ada's), and the README has weekday hours (yours).


---

## Check your understanding
<!-- bite: c3a08931-9799-4be1-9600-cab2a63401fc -->

Try each one before you open the answer.

1. <!-- q: mcq id="52a58351" -->
   What is the difference between `git fetch` and `git pull`?

   - [ ] There is none
   - [x] `fetch` downloads remote changes without touching your branch; `pull` fetches and then merges or rebases them in
   - [ ] `fetch` uploads; `pull` downloads
   - [ ] `pull` only works on `main`

   <details><summary>Answer</summary>

   `pull` is `fetch` plus integrating. Fetching first lets you look at what's new (`git log HEAD..origin/main`) before deciding to merge it.

   </details>

2. <!-- q: mcq id="238d41cd" -->
   You run `git pull --ff-only` and your branch has diverged from the remote. What happens?

   - [ ] Git makes a merge commit
   - [ ] Git rebases your commits
   - [x] Git refuses, and your branch is left unchanged
   - [ ] Git deletes your local commits

   <details><summary>Answer</summary>

   It refuses. `--ff-only` only moves your branch forward when that needs no merge. That's why it's the safest pull: it never creates a merge or rewrites anything without you deciding.

   </details>

3. <!-- q: exact id="840b8d15" answer="git push origin --delete old-feature" accept="git push origin :old-feature" -->
   What command deletes the branch `old-feature` from the remote `origin`?

   <details><summary>Answer</summary>

   `git push origin --delete old-feature`. The older form is `git push origin :old-feature`.

   </details>

4. <!-- q: gap id="072afd99" answers="origin;upstream" -->
   In the fork workflow, the remote pointing at your own fork is usually called ___, and the remote pointing at the original project is usually called ___.

   <details><summary>Answer</summary>

   `origin` for your fork, `upstream` for the original. You fetch from `upstream` to stay up to date and push to `origin`, then open a pull request.

   </details>

5. <!-- q: open id="036fa9c3" -->
   A teammate pushed two commits to your shared branch while you were rewriting it. Explain what `git push --force` and `git push --force-with-lease` would each do.

   <details><summary>Answer</summary>

   `--force` replaces the remote branch with yours, so your teammate's two commits disappear from it. `--force-with-lease` first checks that the remote is still where you last fetched it. Because it moved, the push fails, and you can fetch, include their work, and try again.

   </details>

## Before moving on
<!-- bite: b6948246-e5b5-4fb6-a19e-585a1115f278 -->

A remote is another copy of the repository, and `origin/main` is your laptop's memory of where its `main` was at the last fetch. Fetch to see, merge or rebase to take, push to share; a rejected push just means "fetch first".

**Next:** [[git/11-investigating-history-1|Investigating History 1]]. Two people now write to the menu. Next you ask the history questions that come with that: who added this, when, why, and which commit broke the prices.

## Related
<!-- bite: bbe1d025-52ab-4cce-9941-99339a3f1f24 -->

- [[git/19-branching-strategies-1|Branching Strategies 1]] — the forking workflow in full
- [[git/21-github-and-ci-1|GitHub and CI 1]] — the rules a remote enforces on push
- [[git/05-branching|Branching]] — tracking branches
- [[git/index|Git course map]]

## About this lesson
<!-- bite: f88a41b8-be5d-4cc1-9462-1b97b98efead -->

**Level:** Beginner → Intermediate. **Covers:** `fetch` vs `pull`, pushing safely (including why `--force-with-lease` exists), and the fork + upstream workflow. **Position:** Step 8 of the practice repository.
