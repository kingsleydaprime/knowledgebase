---
id: 1bc19400-b9b5-4fe9-9049-75eb61def0bb
---

# Configuration and Setup

Configuration is telling Git who you are and how you like it to behave, such as your name, your email and your default editor. You set it once and Git uses it for every project. It is like setting up a new phone: a few minutes of settings at the start save you trouble later.

## Before you start
<!-- bite: bb49dd84-f62f-4f4e-8d92-d79bee68b378 -->

You need [[git/01-how-git-works|How Git Actually Works]] done: `~/git-practice/mama-put-menu` exists with one commit, and Git knows your name and email.

After this lesson you will be able to:

- set the configuration the rest of this course relies on;
- tell which file a setting comes from, and override it for one repository;
- keep files out of a repository with `.gitignore`.

## Where we stopped
<!-- bite: d5eaabae-6a0c-4186-a929-56b39a8b6146 -->

`mama-put-menu` has one commit, "Add the menu". Git knows your name and email, and nothing else about how you like to work.

## Config Levels
<!-- bite: f8b0c820-caf8-4f6d-ba5d-31f2c9ab2935 -->

Git has three config levels, each overriding the previous:

```bash
git config --system   # /etc/gitconfig — applies to all users on the machine
git config --global   # ~/.gitconfig — applies to all your repos
git config --local    # .git/config — applies to this repo only
```

## Essential Configuration
<!-- bite: c38bde8e-865a-46b3-a74d-d45c484dc056 -->

```bash
# Identity — required for commits
git config --global user.name "Kingsley Ihemelandu"
git config --global user.email "kingsley@example.com"

# Default branch name
git config --global init.defaultBranch main

# Default editor
git config --global core.editor nvim

# Default merge strategy
git config --global pull.rebase false    # merge on pull (explicit)
git config --global pull.rebase true     # rebase on pull
git config --global pull.ff only         # only fast-forward on pull (safest)

# Diff and merge tools
git config --global merge.tool vimdiff
git config --global diff.tool vimdiff

# Colour output
git config --global color.ui auto

# Credential caching
git config --global credential.helper cache               # Cache for 15 minutes
git config --global credential.helper 'cache --timeout=3600'  # 1 hour

# Line ending handling
git config --global core.autocrlf input    # Linux/Mac: convert CRLF to LF on commit
git config --global core.autocrlf true     # Windows: convert LF to CRLF on checkout

# Aliases (see "Useful Aliases" below)
```

## Useful Aliases
<!-- bite: 6dbf11bd-346c-4ea3-9889-8f4a322d7902 -->

```bash
git config --global alias.st status
git config --global alias.co checkout
git config --global alias.br branch
git config --global alias.ci commit
git config --global alias.lg "log --oneline --graph --decorate --all"
git config --global alias.unstage "reset HEAD --"
git config --global alias.last "log -1 HEAD"
git config --global alias.visual "!gitk"
git config --global alias.aliases "config --get-regexp alias"
git config --global alias.amend "commit --amend --no-edit"
git config --global alias.pushf "push --force-with-lease"  # Safe force push

# View all config
git config --list
git config --list --show-origin  # Show which file each setting comes from

# View specific setting
git config user.email
git config --global core.editor
```

## The ~/.gitconfig File
<!-- bite: c6bb5e66-48da-41c1-8ab5-ebd1edf83a4f -->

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

[commit]
	gpgsign = true              # Sign all commits

[tag]
	gpgsign = true              # Sign all tags

[rebase]
	autoStash = true            # Auto stash/unstash during rebase
	autoSquash = true           # Auto apply fixup! and squash! commits

[merge]
	conflictstyle = diff3       # Show base in conflict markers (very useful)
	tool = vimdiff

[diff]
	algorithm = histogram       # Better diff algorithm than default myers
	colorMoved = zebra          # Colour moved lines differently from added/removed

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

---

## Repository Setup and Cloning
<!-- bite: b7c21859-03e7-46bf-8670-2fb0b9822779 -->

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

# Adding remotes
git remote add origin url          # Add remote named origin
git remote add upstream url        # Add upstream (for forks)
git remote -v                      # List remotes with URLs
git remote show origin             # Detailed remote info
git remote rename origin old-name  # Rename remote
git remote remove origin           # Remove remote
git remote set-url origin new-url  # Change remote URL
```

## Step 1: the settings this course relies on
<!-- bite: 2449e7e2-e674-4980-86c6-97bd21e424a0 -->

```bash
git config --global init.defaultBranch main
git config --global merge.conflictstyle zdiff3
git config --global core.editor "nano"
git config --global alias.lg "log --oneline --graph --decorate --all"
git config --global alias.st status
```

`zdiff3` shows the original lines inside a conflict, which you'll want when you meet your first conflict in lesson 05; it needs Git 2.35 or newer, so use `diff3` on an older one. For the editor, put whichever you're happy in: `"nano"`, `"vim"`, or `"code --wait"` for VS Code.

**Done when:** `git config --global --get merge.conflictstyle` prints `zdiff3`, and `git lg` prints your one commit.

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

## Step 3: a README and a .gitignore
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
```

**Done when:** `git status` says `nothing to commit, working tree clean`, even though `notes.tmp` is still in the folder.

## Your repo so far
<!-- bite: e833262f-0c78-438b-b44e-1177793e6e29 -->

```text
mama-put-menu/
├── .git/
├── .gitignore     NEW: hides *.tmp and .DS_Store
├── menu.md
├── notes.tmp      ignored
└── README.md      NEW
```

Two commits on `main`. Your `~/.gitconfig` has the default branch, editor, `zdiff3` and the `lg` and `st` aliases.

---

## Check your understanding
<!-- bite: 8e47f291-ed84-4462-91c1-ce812036f4c4 -->

Try each one before you open the answer.

1. <!-- q: mcq id="07b8fd2f" -->
   Your `~/.gitconfig` sets `user.email` to your personal address, and one work repo's `.git/config` sets it to your work address. Which email do commits in that work repo use?

   - [ ] The personal one, because global applies everywhere
   - [x] The work one, because the repo-level setting overrides the global one
   - [ ] Git refuses to commit until you remove one
   - [ ] Both, one per commit

   <details><summary>Answer</summary>

   The work one. The levels are system, then global, then local, and each one overrides the one before. `git config --list --show-origin` shows which file each value came from.

   </details>

2. <!-- q: gap id="61391502" answers="global;local" -->
   `git config --___` writes to `~/.gitconfig` and applies to all your repos. `git config --___` writes to `.git/config` and applies to this repo only.

   <details><summary>Answer</summary>

   Global, then local. `--system` is the third level, in `/etc/gitconfig`, for every user on the machine.

   </details>

3. <!-- q: exact id="8cdbd877" answer="git clone --depth 1" accept="git clone --depth=1" -->
   You want only the latest commit of a huge repository, not its whole history. What command (without the URL) makes that kind of clone?

   <details><summary>Answer</summary>

   `git clone --depth 1 <url>`, a shallow clone. It is much faster, but you don't have the older history locally.

   </details>

4. <!-- q: mcq id="25b70c8b" -->
   Which config setting shows the original "base" version inside conflict markers, so you can see what both sides changed from?

   - [ ] `diff.algorithm = histogram`
   - [x] `merge.conflictstyle = diff3`
   - [ ] `pull.ff = only`
   - [ ] `rebase.autoStash = true`

   <details><summary>Answer</summary>

   `merge.conflictstyle = diff3`. It adds a `||||||| base` section between your side and theirs, which makes it much easier to understand what each side changed.

   </details>

5. <!-- q: open id="5bdce47a" -->
   Why put `.DS_Store`, `*.swp` and `.idea/` in a global gitignore instead of in each project's `.gitignore`?

   <details><summary>Answer</summary>

   Those files come from your own machine, operating system and editor, not from the project. A global ignore file (`core.excludesfile`) keeps them out of every repo you touch, without filling each project's `.gitignore` with rules about one person's tools.

   </details>

## Before moving on
<!-- bite: b7e66fb4-b34b-4d5b-84de-d10eeff83518 -->

Settings live at three levels, and the closest one wins: the repository's `.git/config` beats your `~/.gitconfig`, which beats the system file. `--show-origin` tells you which file a value came from.

**Next:** [[git/03-the-three-trees|The Three Trees]]. You've run `git add` and `git commit` twice without looking at what happens between them. Next: the three places a file lives, and how to commit only part of what you changed.

## Related
<!-- bite: 576888d4-3a3c-4ae1-89b3-cc809df75257 -->
- [[git/03-the-three-trees|The Three Trees]] — the next step once a repo exists
- [[git/17-hooks-and-signing|Hooks and Signing]] — what `commit.gpgsign` and `tag.gpgsign` above actually turn on
- [[devops/01-linux/10-environment-variables|Environment Variables]] — how the shell finds your editor and credentials
- [[git/index|Git course map]]

## About this lesson
<!-- bite: 1150fa7e-5487-4a3d-a6a9-dfd9fd006d20 -->

- **Not run yet:** the steps haven't been run, so the outputs here are what Git should print, not what it printed. Listed in labs/README.md, "Labs not run yet".

**Level:** Beginner. **Covers:** The three config levels, the `~/.gitconfig` worth copying, a global `.gitignore`, and the full set of `init` / `clone` / `remote` options. **Position:** Lesson 2 of 17, step 2 of the practice repository.
