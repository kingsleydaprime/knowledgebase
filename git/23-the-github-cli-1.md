---
id: 51646469-0421-4d48-82c1-7be015f5ef66
---

# The GitHub CLI 1: Set-up and Pull Requests

**The GitHub CLI, called gh, is a command you type in the terminal to do GitHub jobs without opening the website.**

## Before you start
<!-- bite: bde9e987-e94b-4641-8c2f-0ed523afecae -->

You need [[git/22-github-and-ci-2|GitHub and CI 2]] done: the menu on GitHub as `origin`, with the price check and the ruleset on `main`.

After this lesson you will be able to:

- install `gh` and log in;
- open, watch and merge a pull request from the terminal;
- check out someone else's pull request to run it locally.

## What the GitHub CLI is
<!-- bite: c59edcf9-2b28-47a5-9d8c-7194f7c37641 -->

`git` predates GitHub and knows nothing about it. Pull requests, issues, reviews, Actions runs and releases are GitHub's ideas, not Git's, and until `gh` the only way to touch them was the web UI — alt-tab, find the tab, wait, click through, and lose your train of thought. The same jobs from the branch you are already on is what the GitHub CLI is for.

## Think of it like this
<!-- bite: 8e31a37f-e980-433b-9dfa-dbf26bea7070 -->

Think of `gh` as the receptionist for GitHub while `git` does the hands-on work in the workshop. You hand the receptionist a pull request to open, and it comes back with checks to watch, without you walking across to the website office.

**Where the analogy stops working.** A receptionist passes messages; `gh` also acts — creating branches for issues, merging pull requests and cutting releases — using credentials it holds for your account.

## Where we stopped
<!-- bite: 11c7eb78-43d2-47c5-88ec-01e50e1acc73 -->

`mama-put-menu` is on GitHub, `main` only takes pull requests with a green check, and you did the last one through the website.

## Terms used in the GitHub CLI
<!-- bite: a1a84b66-8b16-4835-a0b2-4d5ca4f8842b -->

1. **GitHub CLI**: The GitHub CLI is also known as **`gh`**. It is a command you type in the terminal to do GitHub jobs: pull requests, issues, checks and releases.
2. **Scope**: A permission your signed-in token carries, such as reading an organisation. `gh auth refresh` adds scopes later without logging in again.
3. **Draft pull request**: A pull request opened as work in progress. It is not ready for review until you mark it ready.
4. **Auto-merge**: A queued merge that waits for the required checks, then merges by itself. `gh pr merge --auto` sets it.

## Why it exists
<!-- bite: 5421942a-90e1-4dc4-8315-2013bd6ce52f -->

Staying in the terminal is half of it. The other half is scripting. `gh` is an authenticated GitHub API client that already knows who you are and which repo you're in, so `gh api` turns any GitHub data into something you can pipe into `jq`.

## Setup
<!-- bite: a1cc6b83-8f88-44dc-b79b-300f3f052a87 -->

```bash
# Fedora / RHEL
sudo dnf install gh
# Debian / Ubuntu
sudo apt install gh
# macOS
brew install gh

gh auth login          # interactive: choose GitHub.com, HTTPS, browser auth
gh auth status         # which account, which scopes, which host
gh auth refresh -s project,read:org   # add scopes later without re-logging in
```

One thing worth doing immediately:

```bash
gh auth setup-git      # make gh git's credential helper
```

That's what stops HTTPS pushes asking for a password. `gh` holds the token and hands it to `git` on demand — no personal access token pasted into a config file where it can leak. See [[git/01-installing-and-setting-up-git-1|Installing and Setting Up Git 1]] for the `credential.helper` setting this replaces.

## Repositories
<!-- bite: dfe78149-17d1-4ac0-93f7-f7c807c6a896 -->

```bash
gh repo create my-project --public --source=. --push   # create FROM an existing local repo
gh repo create my-project --private --clone            # create empty and clone it
gh repo clone owner/name                               # clone without typing the URL
gh repo fork --clone                                   # fork + clone + set upstream, in one
gh repo view                                           # summary in the terminal
gh repo view --web                                     # ...or just open it
gh repo list <user> --limit 100                        # someone's repos
```

`gh repo fork --clone` is the one that saves real work: it forks, clones your fork, and adds the original as `upstream` — the three-step setup from [[git/10-remotes-and-collaboration|Remotes and Collaboration]] done correctly by default.

To remove a practice repository you no longer need, on the website it is **Settings → Danger Zone → Delete this repository**. In the terminal:

```bash
gh auth refresh -h github.com -s delete_repo   # once: let gh delete repositories
gh repo delete owner/name --yes                # gone, with no question asked
```

Read the name twice before you press Enter. Leave out `--yes` and `gh` asks you to confirm first.

## Pull requests — the main event
<!-- bite: 168a1db3-f8ca-4b30-b7bf-a5331779d322 -->

```bash
gh pr create                          # interactive: title, body, base branch
gh pr create --fill                   # use the commit message as title+body
gh pr create --draft                  # open as a draft
gh pr create --base develop --title "feat: add auth" --body "Closes #42"
gh pr create --web                    # open the browser form pre-filled

gh pr list                            # open PRs on this repo
gh pr list --author "@me"             # just yours
gh pr status                          # the useful one: yours, assigned to you, needing review

gh pr view 42                         # description + comments, in the terminal
gh pr view 42 --comments
gh pr diff 42                         # the diff, without leaving the shell
gh pr checks 42                       # CI status per check
```

## Pull requests — the main event: gh pr checkout
<!-- bite: 7d930012-7258-49bf-b6cd-8b7c21d9d79a -->

This is the single most useful command in the whole tool:

```bash
gh pr checkout 42
```

It fetches PR #42's branch — *including from a fork you have no remote for* — and checks it out locally. Reviewing a PR by reading a web diff is a much worse experience than reviewing it in your editor, with your tooling, able to actually run it. Doing that manually means adding the contributor's fork as a remote and fetching their branch; `gh` does it in one command.

## Pull requests — the main event: review and merge
<!-- bite: adbd6baa-6c43-47d6-befe-d17f461489e5 -->

Then you review the pull request, and merge it when it is ready:

```bash
gh pr review 42 --approve
gh pr review 42 --request-changes --body "Auth check is missing on the delete route"
gh pr review 42 --comment --body "Nice catch on the null handling"

gh pr merge 42 --squash --delete-branch
gh pr merge 42 --rebase
gh pr merge 42 --merge
gh pr merge 42 --auto --squash     # merge as soon as checks pass
gh pr ready 42                     # draft → ready for review
gh pr close 42
```

`--auto` is worth knowing: it queues the merge behind the required status checks from [[git/22-github-and-ci-2|the ruleset]], so you don't sit watching CI.

## Seeing the git and gh loop
<!-- bite: ea9770d1-7341-4476-8ca2-d3a7a1dde373 -->

Which tool does which half of the loop:

![A left-to-right chain of three boxes, git branching committing and pushing to change commits in the repo, then gh creating pull requests, watching checks and merging to change things you would otherwise click, then gh api with jq asking GitHub questions and piping the answers.](images/git-gh-loop.svg)

## Step 1: install and log in
<!-- bite: 0daf86bb-da0a-46db-be9a-11cbfefe78eb -->

Install `gh` (`sudo dnf install gh`, `sudo apt install gh` or `brew install gh`), then:

```bash
gh auth login           # GitHub.com → SSH or HTTPS → log in with a browser
gh auth status
cd ~/git-practice/mama-put-menu
gh repo view
```

`gh repo view` should print your README: `gh` found the repository from the `origin` remote.

**Done when:** `gh auth status` says you're logged in.

## Step 2: a whole pull request from the terminal
<!-- bite: ba445305-b881-4d30-bb55-c95e018dee53 -->

```bash
git switch -c feat/add-zobo-large
printf 'zobo (large),500\n' >> prices.csv
./check-prices.sh
git commit -am "feat: add a large zobo"
git push -u origin HEAD
gh pr create --fill
gh pr checks --watch
gh pr merge --squash --delete-branch
```

`--fill` uses the commit message as the title and body. `checks --watch` waits until the check finishes. `merge --delete-branch` deletes the branch on GitHub and locally, and switches you back to `main`.

**Done when:** `gh pr list --state merged` shows two pull requests.

## Your repo so far
<!-- bite: 9f6503b2-24bc-4df0-bd50-61590b4b145a -->

```text
mama-put-menu/
└── prices.csv      + zobo (large),500
```

On GitHub: two merged pull requests, the one from the website and the one from the terminal.

---

## Check your understanding
<!-- bite: 4c1c8927-ec65-471e-a511-5db2d79a4319 -->

Try each one before you open the answer.

1. <!-- q: exact id="74425d87" answer="gh pr checkout 42" -->
   A contributor opened pull request #42 from their own fork, and you have no remote for that fork. What `gh` command fetches their branch and checks it out locally so you can run it?

   <details><summary>Answer</summary>

   `gh pr checkout 42`. It uses the GitHub API to find the fork's branch, so you don't need to add a remote.

   </details>

2. <!-- q: mcq id="4958248e" -->
   What does `gh pr merge 42 --auto --squash` do?

   - [ ] Merges straight away, even if CI is failing
   - [x] Queues a squash merge that happens by itself once the required checks pass
   - [ ] Squashes the commits but never merges
   - [ ] Closes the pull request

   <details><summary>Answer</summary>

   It queues the merge behind the required status checks from branch protection, so you don't have to sit watching CI.

   </details>

3. <!-- q: exact id="bcff95cf" answer="gh auth setup-git" -->
   HTTPS pushes keep asking for a password. Which `gh` command makes `gh` Git's credential helper, so the token is handed to `git` for you?

   <details><summary>Answer</summary>

   `gh auth setup-git`. No personal access token needs to be pasted into a config file.

   </details>

4. <!-- q: mcq id="c2e8a5f1" -->
   Your branch has one commit, `feat: add a large zobo`, and you run `gh pr create --fill`. What does `--fill` do?

   - [ ] Fills the branch with the latest commits from `main`
   - [x] Uses the commit message as the pull request's title and body
   - [ ] Merges the pull request as soon as it opens
   - [ ] Opens the browser form for you to fill in

   <details><summary>Answer</summary>

   It uses the commit message as the title and body, so you don't type them again. `--web` is the one that opens the browser form.

   </details>

## Before moving on
<!-- bite: 28945a55-a776-4a5e-8a3e-4b5bd1526867 -->

`gh` talks to GitHub the way `git` talks to a repository: a pull request can be opened, watched, checked out and merged without the browser.

**Next:** [[git/24-the-github-cli-2|The GitHub CLI 2]]. Pull requests are only part of GitHub. Next you open an issue, cut a release and ask the API directly, and see exactly where `gh` stops and `git` takes over.

## Related
<!-- bite: e41b0d4d-c8f0-4fcb-b8fd-08ce28098b89 -->

- [[git/24-the-github-cli-2|The GitHub CLI 2]] — issues, CI runs, releases and `gh api`
- [[git/22-github-and-ci-2|GitHub and CI 2]] — the rules `gh pr merge` has to satisfy
- [[git/10-remotes-and-collaboration|Remotes and Collaboration]] — the manual fork workflow `gh repo fork` automates
- [[git/index|Git course map]]

## About this lesson
<!-- bite: 81b202ae-1325-44ba-9aad-97d80ab82286 -->

**Level:** Intermediate. **Covers:** `git` talks to a repository; `gh` talks to GitHub. Setting it up, repositories and pull requests from the terminal. Part 1 of 2 on the GitHub CLI. **Position:** Lesson 23 of 28, step 16 of the practice repository. Needs a GitHub account and `gh`.
