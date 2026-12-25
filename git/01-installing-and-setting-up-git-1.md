---
id: 1bc19400-b9b5-4fe9-9049-75eb61def0bb
---

# Installing and Setting Up Git 1: Install, Identity and Config Levels

**Setting up Git means installing it once and telling it who you are and how you like it to behave, such as your name, your email and your default editor.**

## Before you start
<!-- bite: bb49dd84-f62f-4f4e-8d92-d79bee68b378 -->

Nothing from this course yet. You need a terminal you can type commands into: Terminal on macOS or Linux, or Git Bash on Windows (it comes with Git, in Step 1).

After this lesson you will be able to:

- install Git and check its version;
- set the configuration the rest of this course relies on;
- name the three configuration levels, and say which one wins.

## What Git is
<!-- bite: 4f2a8c61-7d3e-4b9a-a5c2-1e8f6d0b9c47 -->

Git is a program that keeps a full history of a project's files. Each time you save with it, it records the whole folder as it was, who changed it and why, so you can look at any earlier version or go back to it.

Why bother? Without it, you end up with `menu-final.md`, `menu-final-2.md` and no idea which one is right. With it, there is one folder and every old version is still there. It is also how teams share work: almost every software job expects you to know it.

## What setting up is
<!-- bite: 87df033a-9254-46fb-a3d6-de3fb5e5095b -->

A save records who made it, so Git needs to know your name and email before it will save anything. Configuration is where those facts live: set once in a file, read on every command, and overridable for a single repository when that project needs different answers.

You install Git once and set it up once, and it uses those answers for every project. This lesson sets the few answers the rest of the course relies on, and shows how to tell which file a setting came from.

## Think of it like this
<!-- bite: 71a64906-2c88-468f-b17f-48040d3ff4cc -->

Think of setting up a new phone. You tell it your name, your accounts and how you like the screen and keyboard to behave, once, and it remembers for every app. A few minutes of settings at the start save you trouble later.

**Where the analogy stops working.** A phone setting usually applies everywhere; Git settings stack in levels, so one repository can disagree with all the others, and the closest setting wins.

## Where we stopped
<!-- bite: d5eaabae-6a0c-4186-a929-56b39a8b6146 -->

This is the first lesson, so there's no project yet. You make it in part 2: **`mama-put-menu`**, a folder that will hold the menu and price list of Mama Put, a small food stall. It's plain text on purpose, so you're learning Git and not a programming language at the same time.

Every lesson after this one does something real to this repository. By [[git/28-hooks-and-signing-2|lesson 28]] it's a public GitHub repository with a protected `main` branch, automatic checks, hooks and a signed release.

## Terms used in setting up Git
<!-- bite: 3d29009f-842a-4e7d-841a-f1e42a72fdad -->

1. **Repository**: A project folder that Git is keeping history for. The history lives in a hidden `.git` folder inside it.
2. **Configuration**: The settings Git reads before it runs, stored in files such as `~/.gitconfig` and each repository's `.git/config`.
3. **System, global and local configuration**: The three levels, closest wins. System is for every user on the machine, global is yours for every repository, and local is this repository only.
4. **Alias**: A shortcut name you give a longer command, such as `lg` for the log line every later lesson uses. Git expands it before running anything.

## Installing Git
<!-- bite: 9b3e7d15-2c48-4f6a-8e1d-a07c5b2f3e98 -->

Git is one program, installed the usual way for your system. This course needs **Git 2.35 or newer**.

- **Windows**: download Git for Windows from git-scm.com and run the installer. The default answers are fine, except the screen about the initial branch name: pick `main`. It also installs **Git Bash**, the terminal this course uses on Windows. If you use `winget`, `winget install --id Git.Git -e` does the same.
- **macOS**: run `xcode-select --install`, which installs Apple's Git with the developer tools. If you use Homebrew, `brew install git` gives a newer one.
- **Linux**: `sudo dnf install git` on Fedora, `sudo apt install git` on Ubuntu or Debian.

Any text editor works for this course. VS Code shows Git changes on its own, with no extension needed.

## Config levels
<!-- bite: f8b0c820-caf8-4f6d-ba5d-31f2c9ab2935 -->

Git has three config levels, each overriding the previous:

```bash
git config --system   # /etc/gitconfig — applies to all users on the machine
git config --global   # ~/.gitconfig — applies to all your repos
git config --local    # .git/config — applies to this repo only
```

## Seeing the three config levels
<!-- bite: 845a91f7-41c7-4bea-bddb-1b5560c32c09 -->

Read the stack from the widest level down to this repository:

![Three stacked boxes in order, system for every user on the machine, then global for every repository of yours, then local for this repository only, with the local box marked as the winner.](images/git-config-levels.svg)

## Essential configuration
<!-- bite: c38bde8e-865a-46b3-a74d-d45c484dc056 -->

These are the settings you set once, on your first day: who you are, the first branch's name and your editor.

```bash
# Identity — required for commits
git config --global user.name "Kingsley Ihemelandu"
git config --global user.email "kingsley@example.com"

# Default branch name
git config --global init.defaultBranch main

# Default editor
git config --global core.editor nvim

```

## Essential configuration: pull, tools and line endings
<!-- bite: 7178ad87-55f7-480a-8a05-2cf25b3d2bf8 -->

The rest of the essential settings decide what happens on a pull, which tools open for diffs and merges, and how line endings and passwords are handled.

```bash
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

## Useful aliases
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

## Step 1: install Git and tell it who you are
<!-- bite: 9ce4c382-fb84-43b8-a10d-f3fce442017a -->

Install Git the way [Installing Git](#installing-git) shows for your system, then check it:

```bash
git --version
```

This should print a line beginning `git version`, such as `git version 2.47.1`. If it says `command not found`, the install didn't finish: close the terminal, open a new one and try again.

Every commit records who made it, so Git won't commit until it knows your name and email:

```bash
git config --global user.name "Your Name"
git config --global user.email "you@example.com"
```

**Done when:** `git --version` shows 2.35 or newer, and `git config user.name` prints your name.

## Step 2: the settings this course relies on
<!-- bite: 2449e7e2-e674-4980-86c6-97bd21e424a0 -->

```bash
git config --global init.defaultBranch main
git config --global merge.conflictstyle zdiff3
git config --global core.editor "nano"
git config --global alias.lg "log --oneline --graph --decorate --all"
git config --global alias.st status
```

`zdiff3` shows the original lines inside a conflict, which you'll want when you meet your first conflict in [[git/07-merging|lesson 07]]; it needs Git 2.35 or newer, so use `diff3` on an older one. For the editor, put whichever you're happy in: `"nano"`, `"vim"`, or `"code --wait"` for VS Code.

**Done when:** `git config --global --get merge.conflictstyle` prints `zdiff3`, and `git config --global --get alias.lg` prints the log line.

## Your set-up so far
<!-- bite: 7483b65e-9064-4d09-8c52-b72e8aac808e -->

No repository yet. Your `~/.gitconfig` has your name and email, the default branch, editor, `zdiff3` and the `lg` and `st` aliases.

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

3. <!-- q: mcq id="25b70c8b" -->
   Which config setting shows the original "base" version inside conflict markers, so you can see what both sides changed from?

   - [ ] `diff.algorithm = histogram`
   - [x] `merge.conflictstyle = diff3`
   - [ ] `pull.ff = only`
   - [ ] `rebase.autoStash = true`

   <details><summary>Answer</summary>

   `merge.conflictstyle = diff3`. It adds a `||||||| base` section between your side and theirs, which makes it much easier to understand what each side changed.

   </details>

4. <!-- q: mcq id="c4e19a73" -->
   On a new laptop, `git --version` prints `git version 2.34.1`. Which setting from this lesson's Step 2 should you change?

   - [ ] `init.defaultBranch main`, because 2.34 has no default branch setting
   - [x] `merge.conflictstyle zdiff3`, to `diff3`
   - [ ] `alias.lg`, because aliases need 2.35
   - [ ] None of them; every setting works on 2.34

   <details><summary>Answer</summary>

   `merge.conflictstyle`. `zdiff3` arrived in Git 2.35, so on 2.34 use `diff3`, which shows the same base lines a little less tidily. Or install a newer Git.

   </details>

## Before moving on
<!-- bite: 0714ec63-9b31-4a03-bc62-cd349414327d -->

Git is installed once and set up once. Settings live at three levels, and the closest one wins: the repository's `.git/config` beats your `~/.gitconfig`, which beats the system file.

**Next:** [[git/02-installing-and-setting-up-git-2|Installing and Setting Up Git 2]]. Your settings are saved, but there's nothing to use them on yet. Next you see the whole `~/.gitconfig` they live in, and make the repository the rest of the course builds on.

## Related
<!-- bite: 576888d4-3a3c-4ae1-89b3-cc809df75257 -->

- [[git/02-installing-and-setting-up-git-2|Installing and Setting Up Git 2]] — the full `~/.gitconfig`, and the course's repository
- [[devops/01-linux/10-environment-variables|Environment Variables]] — how the shell finds your editor and credentials
- [[git/index|Git course map]]

## About this lesson
<!-- bite: 1150fa7e-5487-4a3d-a6a9-dfd9fd006d20 -->

**Level:** Beginner. **Covers:** Installing Git on Windows, macOS and Linux, the three config levels, the essential settings and aliases. Part 1 of 2 on installing and setting up Git. **Position:** Lesson 1 of 28; it sets up Git, and the practice repository (`mama-put-menu`) starts in [[git/02-installing-and-setting-up-git-2|lesson 02]].
