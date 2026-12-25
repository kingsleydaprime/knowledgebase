---
id: 3c6b1061-6513-438f-bb07-41c691f87104
---

# Installing and Setting Up Git 2: The Config File and Your First Repository

**A repository is a project folder that Git keeps history for: you make a new one with `git init`, or copy one that exists with `git clone`.**

## Before you start
<!-- bite: 937ced54-77ca-4da2-8e6b-9eee414702b4 -->

You need [[git/01-installing-and-setting-up-git-1|Installing and Setting Up Git 1]] done: Git 2.35 or newer, and the Step 2 settings in your `~/.gitconfig`.

After this lesson you will be able to:

- read a complete `~/.gitconfig`, and copy the parts you want;
- make the empty repository the course builds on;
- clone a repository and connect it to a remote;
- tell which file a setting comes from, and override it for one repository.

## What a repository is
<!-- bite: 19b8df9b-fd34-4aa3-ab35-2efaebab799a -->

Part 1 set the few answers the course relies on, one `git config` command at a time. But where do those answers actually go, and where will the project itself live?

Every `git config --global` writes a line into one file, `~/.gitconfig`, and this lesson shows a complete one worth copying. Then you make the repository the rest of the course builds on: a folder with a hidden `.git` inside it, where Git keeps the history.

## Think of it like this
<!-- bite: 5220da18-99ec-40cd-a509-420a440343f8 -->

Think of a shop's ledger book. Before you write any sales, you need the book itself, and a few rules on its inside cover about how you keep it. The book is the repository; the rules are the config.

**Where the analogy stops working.** A ledger is one book. A Git repository can be copied whole, history and all, with one command, and every copy is a full ledger of its own.

## Where we stopped
<!-- bite: 40382dfe-8184-4463-a412-3dc59bc16ad1 -->

Git is installed, and your `~/.gitconfig` has your name and email, the default branch `main`, your editor, `zdiff3` and the `lg` and `st` aliases. There is no project yet.

## Terms used in repositories
<!-- bite: 2ff43745-41d6-44a5-9be0-f55e50729c6e -->

These three terms are about the files Git reads and the copies of a repository you can make.

1. **.gitignore**: A file listing filename patterns Git should not track. It hides files such as editor backups and operating-system clutter.
2. **Bare repository**: A repository holding only the contents of a `.git` folder, with no working files beside it. Servers and shared copies are usually bare.
3. **Clone**: A copy made from another repository, with its history brought over and a remote pointing back at the original.

## The ~/.gitconfig file
<!-- bite: c6bb5e66-48da-41c1-8ab5-ebd1edf83a4f -->

Every `git config --global` command writes a line into one file, `~/.gitconfig`, in your home folder. Here is a full one, in three parts, starting with who you are and the basics.

```ini
[user]
	name = Kingsley Ihemelandu
	email = kingsley@example.com
	signingkey = YOUR_GPG_KEY_ID

[core]
	editor = nvim
	autocrlf = input
	excludesfile = ~/.gitignore_global

[init]
	defaultBranch = main

[pull]
	rebase = false

[push]
	default = current           # Push to same-name branch on remote
	autoSetupRemote = true      # Auto set upstream on first push
```

## The ~/.gitconfig file: signing, rebase, merge and diff
<!-- bite: 91ee511b-9826-4490-8abc-7b8c965a443b -->

The file carries on with the settings for signing, rebasing, merging and diffs.

```ini

[commit]
	gpgsign = true              # Sign all commits

[tag]
	gpgsign = true              # Sign all tags

[rebase]
	autoStash = true            # Auto stash/unstash during rebase
	autoSquash = true           # Auto apply fixup! and squash! commits

[merge]
	conflictstyle = zdiff3      # Show base in conflict markers (Git 2.35+)
	tool = vimdiff

[diff]
	algorithm = histogram       # Better diff algorithm than default myers
	colorMoved = zebra          # Colour moved lines differently from added/removed
```

## The ~/.gitconfig file: aliases, colour and credentials
<!-- bite: 2813527d-e88f-4035-b5cf-3e41dedd4e49 -->

The file ends with the aliases, colour and how long Git remembers your password.

```ini

[alias]
	st = status
	co = checkout
	br = branch -vv
	ci = commit
	lg = log --oneline --graph --decorate --all
	lgs = log --oneline --graph --decorate
	unstage = reset HEAD --
	last = log -1 HEAD --stat
	amend = commit --amend --no-edit
	pushf = push --force-with-lease
	aliases = config --get-regexp alias
	wip = "!git add -A && git commit -m 'WIP'"
	undo = reset HEAD~1 --mixed
	stash-all = stash save --include-untracked

[color]
	ui = auto

[credential]
	helper = cache --timeout=3600
```

## Global .gitignore
<!-- bite: ade20a6c-cf1b-4d6a-b356-c2e25bdfbdb5 -->

```bash
git config --global core.excludesfile ~/.gitignore_global
```

```text
# ~/.gitignore_global — ignored in all repos
.DS_Store
.DS_Store?
._*
.Spotlight-V100
.Trashes
Thumbs.db
*.swp
*.swo
*~
.idea/
.vscode/
*.log
```

## Repository setup and cloning
<!-- bite: b7c21859-03e7-46bf-8670-2fb0b9822779 -->

A repository starts one of two ways: you make a new one with `git init`, or you copy one that exists with `git clone`.

```bash
# Initialise
git init                           # Initialise in current directory
git init project-name              # Create directory and initialise
git init --bare repo.git           # Bare repo — no working tree (for servers)

# Clone
git clone url                      # Clone into directory named from URL
git clone url directory-name       # Clone into specific directory
git clone --depth 1 url            # Shallow clone — only latest commit (fast)
git clone --branch feature url     # Clone specific branch
git clone --single-branch url      # Only clone current branch (not all branches)
git clone --recurse-submodules url # Clone with all submodules
git clone --mirror url             # Mirror clone — for backups (bare + all refs)
```

## Adding remotes
<!-- bite: 5150ed0a-e09b-47f0-bea5-91617814dbc2 -->

Once a repository exists, these commands connect it to copies elsewhere, such as the one on GitHub.

```bash
git remote add origin url          # Add remote named origin
git remote add upstream url        # Add upstream (for forks)
git remote -v                      # List remotes with URLs
git remote show origin             # Detailed remote info
git remote rename origin old-name  # Rename remote
git remote remove origin           # Remove remote
git remote set-url origin new-url  # Change remote URL
```

## Seeing init, clone and a bare repository
<!-- bite: e3b63fc0-bc04-4758-a621-6da515cf670c -->

Three ways a repository starts, side by side:

![Three boxes, git init making an empty repository with a .git folder and no commits yet on branch main, git clone copying a repository with all its commits and a remote called origin pointing back at the original, and git init --bare making a repository with only the contents of a .git folder and no working files, the kind servers and shared copies use.](images/git-init-clone.svg)

## Step 1: make the project's repository
<!-- bite: 6d81c3a2-5e94-4b7f-9c0a-3f2b8e1d7a56 -->

```bash
mkdir -p ~/git-practice/mama-put-menu
cd ~/git-practice/mama-put-menu
git init
git status
```

`git init` should print `Initialized empty Git repository in …/mama-put-menu/.git/`. `git status` should say `On branch main` and `No commits yet`: the branch is `main` because of the `init.defaultBranch` setting from part 1.

**Done when:** `git status` in `~/git-practice/mama-put-menu` says `No commits yet`.

## Step 2: see where a setting lives, then override it
<!-- bite: 2227627e-9a50-40a6-a2d8-193c71bcf9a0 -->

```bash
cd ~/git-practice/mama-put-menu
git config --show-origin user.email         # file:/home/you/.gitconfig ...
git config user.email "menu@mamaput.example"
git config --show-origin user.email         # file:.git/config ...
git config --unset user.email
git config --show-origin user.email         # back to ~/.gitconfig
```

The setting without `--global` goes into this repository's `.git/config` and wins over the global one, only here. That's how you'd use a work email in work repositories and a personal one everywhere else.

**Done when:** you've seen the local value win, and then removed it.

## Your repo so far
<!-- bite: e833262f-0c78-438b-b44e-1177793e6e29 -->

```text
~/git-practice/
└── mama-put-menu/
    └── .git/          NEW: an empty repository
```

No commits yet. Your `~/.gitconfig` has your name and email, the default branch, editor, `zdiff3` and the `lg` and `st` aliases.

---

## Check your understanding
<!-- bite: c7302f04-d368-4817-a0b3-272135a4b98c -->

Try each one before you open the answer.

1. <!-- q: exact id="8cdbd877" answer="git clone --depth 1" accept="git clone --depth=1" -->
   You want only the latest commit of a huge repository, not its whole history. What command (without the URL) makes that kind of clone?

   <details><summary>Answer</summary>

   `git clone --depth 1 <url>`, a shallow clone. It is much faster, but you don't have the older history locally.

   </details>

2. <!-- q: open id="5bdce47a" -->
   Why put `.DS_Store`, `*.swp` and `.idea/` in a global gitignore instead of in each project's `.gitignore`?

   <details><summary>Answer</summary>

   Those files come from your own machine, operating system and editor, not from the project. A global ignore file (`core.excludesfile`) keeps them out of every repo you touch, without filling each project's `.gitignore` with rules about one person's tools.

   </details>

3. <!-- q: mcq id="d1a7e3c5" -->
   You run `git clone https://example.com/shop/menu.git`. Which remote does the new copy have, and where does it point?

   - [x] `origin`, pointing back at `https://example.com/shop/menu.git`
   - [ ] `upstream`, pointing at GitHub
   - [ ] No remote; you have to add one with `git remote add`
   - [ ] `main`, pointing at the original branch

   <details><summary>Answer</summary>

   `origin`, pointing back at the URL you cloned from. `git remote -v` shows it. You only add remotes by hand when the repository started with `git init`, or when you want a second one such as `upstream`.

   </details>

4. <!-- q: mcq id="6b2f9d08" -->
   What does `git init --bare shared.git` make?

   - [ ] A repository with no history
   - [x] A repository with only the contents of a `.git` folder and no working files, the kind servers and shared copies use
   - [ ] A shallow clone of the current repository
   - [ ] A repository that ignores every file

   <details><summary>Answer</summary>

   A bare repository: just the history and settings, with no working files beside them. Nobody edits files in it; people push to it and pull from it.

   </details>

## Before moving on
<!-- bite: b7e66fb4-b34b-4d5b-84de-d10eeff83518 -->

Every `git config --global` lands in `~/.gitconfig`, and `--show-origin` tells you which file a value came from. A repository starts with `git init` or `git clone`, and remotes connect it to copies elsewhere.

**Next:** [[git/03-your-first-commits|Your First Commits]]. `mama-put-menu` is an empty repository. Next you save the menu into it and read the history back.

## Related
<!-- bite: 8b6ec3ba-6d43-49d0-8737-d80306d0b4b6 -->

- [[git/01-installing-and-setting-up-git-1|Installing and Setting Up Git 1]] — install, identity and the three config levels
- [[git/03-your-first-commits|Your First Commits]] — the first things saved into this repository
- [[git/28-hooks-and-signing-2|Hooks and Signing 2]] — what `commit.gpgsign` and `tag.gpgsign` above actually turn on
- [[git/index|Git course map]]

## About this lesson
<!-- bite: a4342494-b598-4d81-90bf-6ffa60f31e8a -->

**Level:** Beginner. **Covers:** The `~/.gitconfig` worth copying, a global `.gitignore`, and the full set of `init` / `clone` / `remote` options. Part 2 of 2 on installing and setting up Git. **Position:** Step 1 of the practice repository (`mama-put-menu`).
