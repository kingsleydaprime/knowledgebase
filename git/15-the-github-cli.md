---
id: 51646469-0421-4d48-82c1-7be015f5ef66
---

# The GitHub CLI (`gh`)

The GitHub CLI, called gh, is a command you type in the terminal to do GitHub jobs without opening the website. You can open pull requests, read issues and check test runs from the same window where you write code. It saves the time you would spend switching to the browser and clicking around.

## Before you start
<!-- bite: bde9e987-e94b-4641-8c2f-0ed523afecae -->

You need [[git/14-github-and-ci|GitHub as a Platform, and Git in CI]] done: the menu on GitHub as `origin`, with the price check and the ruleset on `main`.

After this lesson you will be able to:

- open, watch and merge a pull request from the terminal;
- open an issue and make a release with `gh`;
- ask GitHub's API a question with `gh api`.

## Where we stopped
<!-- bite: 11c7eb78-43d2-47c5-88ec-01e50e1acc73 -->

`mama-put-menu` is on GitHub, `main` only takes pull requests with a green check, and you did the last one through the website.

## Why it exists
<!-- bite: 5421942a-90e1-4dc4-8315-2013bd6ce52f -->

`git` predates GitHub and knows nothing about it. Pull requests, issues, reviews, Actions runs, releases — none of those are Git concepts. They're GitHub's, and until `gh` the only way to touch them was the web UI.

That matters more than convenience. The browser round-trip — alt-tab, find the tab, wait for the SPA, click through — is where a train of thought dies. `gh pr create` from the branch you're already on skips all of it.

The other half is scripting. `gh` is an authenticated GitHub API client that already knows who you are and which repo you're in, so `gh api` turns any GitHub data into something you can pipe into `jq`.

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

That's what stops HTTPS pushes asking for a password. `gh` holds the token and hands it to `git` on demand — no personal access token pasted into a config file where it can leak. See [[git/02-configuration-and-setup|Configuration and Setup]] for the `credential.helper` setting this replaces.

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

`gh repo fork --clone` is the one that saves real work: it forks, clones your fork, and adds the original as `upstream` — the three-step setup from [[git/08-remotes-and-collaboration|Remotes and Collaboration]] done correctly by default.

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

**The single most useful command in the whole tool:**

```bash
gh pr checkout 42
```

It fetches PR #42's branch — *including from a fork you have no remote for* — and checks it out locally. Reviewing a PR by reading a web diff is a much worse experience than reviewing it in your editor, with your tooling, able to actually run it. Doing that manually means adding the contributor's fork as a remote and fetching their branch; `gh` does it in one command.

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

`--auto` is worth knowing: it queues the merge behind the required status checks from [[git/14-github-and-ci|branch protection]], so you don't sit watching CI.

## Issues
<!-- bite: de5cda44-4f01-4e8d-8e0e-43e5b4bb3b81 -->

```bash
gh issue create --title "Bug: login fails on Safari" --body "..." --label bug
gh issue list --state open --label bug
gh issue list --assignee "@me"
gh issue view 17
gh issue close 17 --comment "Fixed in #42"
gh issue develop 17 --checkout      # create a branch for this issue and switch to it
```

`gh issue develop` links the branch to the issue on GitHub, so the issue page shows the work in progress — a small thing that removes a whole class of "which branch was that?" questions.

## CI runs
<!-- bite: 04281584-fcd3-431d-90b0-ab226293c16c -->

Directly useful here: this vault publishes through a GitHub Actions workflow, so after every push there's a run to watch.

```bash
gh run list                     # recent workflow runs
gh run list --workflow=deploy.yml
gh run watch                    # live-follow the current run until it finishes
gh run view                     # pick a run, see its jobs
gh run view --log-failed        # ONLY the failed steps' logs — the fast path to a cause
gh run rerun <run-id>
gh run rerun <run-id> --failed  # rerun only the failed jobs
gh run cancel <run-id>
```

`gh run view --log-failed` beats the web UI decisively. A failed run in the browser means expanding jobs and scrolling collapsed step output; this prints just the part that broke. See [[devops/05-ci-cd/12-troubleshooting-workflows|Troubleshooting Workflows]] for what to do with the output.

## Releases
<!-- bite: 58958e80-c976-46ca-acf2-7e9be9c94d2a -->

```bash
gh release create v1.2.3 --generate-notes          # notes auto-built from merged PRs
gh release create v1.2.3 --title "..." --notes "..."
gh release create v1.2.3 ./dist/app.tar.gz         # attach a build artifact
gh release create v1.2.3 --prerelease --target develop
gh release list
gh release download v1.2.3
```

`--generate-notes` is the payoff for the commit discipline in [[git/12-conventions-and-hygiene|Conventions and Hygiene]] — GitHub writes the changelog from your PR titles, so conventional commits turn directly into release notes. More on the versioning side in [[git/11-tags-and-versioning|Tags and Versioning]].

## `gh api` — the escape hatch
<!-- bite: 7cb62e4e-3728-4a8c-bb01-9584b681e8a9 -->

Everything above is a convenience wrapper. When there's no wrapper for what you need, `gh api` gives you the whole REST and GraphQL API, already authenticated:

```bash
gh api repos/{owner}/{repo}/branches          # {owner}/{repo} auto-fill from cwd
gh api user
gh api repos/cli/cli/releases --paginate      # follow pagination automatically

# --jq filters the JSON without a separate jq process
gh api repos/{owner}/{repo}/pulls --jq '.[] | "\(.number) \(.title)"'
gh api repos/{owner}/{repo}/commits --jq '.[].commit.author.name' | sort | uniq -c

# Write, not just read
gh api -X PATCH repos/{owner}/{repo} -f description="A better description"

# GraphQL when REST can't express it
gh api graphql -f query='{ viewer { login name } }'
```

A worked example — reading a repository's whole file tree in one call, which is how you map a large repo without cloning it:

```bash
gh api "repos/kamranahmedse/developer-roadmap/git/trees/master?recursive=1" \
  --jq '.tree[].path | select(startswith("roadmaps/devops/content/"))'
```

Most `gh` subcommands also support `--json` + `--jq` directly, which is cleaner than dropping to `gh api`:

```bash
gh pr list --json number,title,author --jq '.[] | "\(.number)\t\(.author.login)\t\(.title)"'
gh run list --json conclusion,name --jq '.[] | select(.conclusion=="failure") | .name'
```

## Odds and ends
<!-- bite: fe0f98eb-eab2-4806-ad3a-b482023b88a1 -->

```bash
gh browse                    # open the current repo in a browser
gh browse src/app.js:42      # ...at a specific file and line
gh gist create notes.md --public
gh search repos "quartz static site" --language=typescript
gh status                    # your GitHub activity across repos
```

**Aliases** — worth setting up for anything you type more than twice a day:

```bash
gh alias set prc 'pr create --fill'
gh alias set prs 'pr status'
gh alias set watch 'run watch'
gh alias list
```

**Config:**

```bash
gh config set editor nvim
gh config set git_protocol ssh    # use SSH for clones gh performs
gh config list
```

## Where `gh` stops and `git` starts
<!-- bite: afb6903e-5581-496f-abf3-87f2279ce277 -->

Worth keeping straight, because it's the thing that confuses people:

| Task | Tool | Why |
|---|---|---|
| Commit, branch, merge, rebase, stash | `git` | Repository operations — GitHub isn't involved |
| Push, pull, fetch | `git` | Transport, though `gh` supplies the credentials |
| Open/review/merge a PR | `gh` | PRs are a GitHub concept, not a Git one |
| Issues, releases, CI runs | `gh` | Same — all GitHub-side |
| Fork and set up upstream | `gh` | It does three `git` steps correctly in one |
| Check out someone's PR | `gh` | Needs the API to find the fork's branch |

If a command changes commits, it's `git`. If it changes something you'd otherwise click in a browser, it's `gh`.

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

## Step 3: an issue and a release
<!-- bite: 6ed2d9b9-4945-4f6b-b9a8-ca5e47692640 -->

```bash
gh issue create --title "Add a Sunday menu" --body "Customers keep asking what we serve on Sundays."
gh issue list
git pull
gh release create v0.3.0 --generate-notes
git fetch --tags
gh release list
```

`--generate-notes` writes the release notes from the pull requests merged since `v0.2.0`. GitHub makes the `v0.3.0` tag; `git fetch --tags` brings it to your laptop.

**Done when:** `gh release list` shows `v0.3.0` as Latest, and `git tag` lists it.

## Step 4: ask the API
<!-- bite: 6a1243c3-db20-4569-90a3-3a8fae9e226e -->

```bash
gh api repos/{owner}/{repo}/commits --jq '.[0].commit.message'
gh api repos/{owner}/{repo} --jq '.stargazers_count, .default_branch'
```

`{owner}` and `{repo}` are filled in from the current folder's remote. `--jq` picks fields out of the JSON answer.

**Done when:** the first command prints your latest commit's message, the squashed "feat: add a large zobo".

## Your repo so far
<!-- bite: 9f6503b2-24bc-4df0-bd50-61590b4b145a -->

```text
mama-put-menu/
└── prices.csv      + zobo (large),500
```

On GitHub: two merged pull requests, issue #1 "Add a Sunday menu", release `v0.3.0`.

---

## Check your understanding
<!-- bite: 4c1c8927-ec65-471e-a511-5db2d79a4319 -->

Try each one before you open the answer.

1. <!-- q: exact id="74425d87" answer="gh pr checkout 42" -->
   A contributor opened pull request #42 from their own fork, and you have no remote for that fork. What `gh` command fetches their branch and checks it out locally so you can run it?

   <details><summary>Answer</summary>

   `gh pr checkout 42`. It uses the GitHub API to find the fork's branch, so you don't need to add a remote.

   </details>

2. <!-- q: mcq id="08ef0766" -->
   A workflow run failed and you want only the logs of the steps that failed. Which command?

   - [ ] `gh run list`
   - [ ] `gh run watch`
   - [x] `gh run view --log-failed`
   - [ ] `gh pr checks`

   <details><summary>Answer</summary>

   `gh run view --log-failed`. It prints only the failed steps' output, which is the fastest way to the cause.

   </details>

3. <!-- q: mcq id="031086ca" -->
   Which of these jobs belong to `git` rather than `gh`? Choose all that apply.

   - [x] Rebasing your branch onto `main`
   - [x] Stashing your changes
   - [ ] Approving a pull request
   - [ ] Creating a GitHub release

   <details><summary>Answer</summary>

   Rebase and stash. If a command changes commits, it's `git`. Pull requests and releases are GitHub ideas, so they belong to `gh`.

   </details>

4. <!-- q: mcq id="4958248e" -->
   What does `gh pr merge 42 --auto --squash` do?

   - [ ] Merges straight away, even if CI is failing
   - [x] Queues a squash merge that happens by itself once the required checks pass
   - [ ] Squashes the commits but never merges
   - [ ] Closes the pull request

   <details><summary>Answer</summary>

   It queues the merge behind the required status checks from branch protection, so you don't have to sit watching CI.

   </details>

5. <!-- q: exact id="bcff95cf" answer="gh auth setup-git" -->
   HTTPS pushes keep asking for a password. Which `gh` command makes `gh` Git's credential helper, so the token is handed to `git` for you?

   <details><summary>Answer</summary>

   `gh auth setup-git`. No personal access token needs to be pasted into a config file.

   </details>

## Before moving on
<!-- bite: 6669b026-bd95-4f2e-8ad7-5c44f527d985 -->

`git` talks to repositories; `gh` talks to GitHub: pull requests, checks, issues, releases and the raw API. Together they make the whole loop a few commands.

**Next:** [[git/16-power-tools|Power Tools]]. Your loop is smooth for one change at a time. Next, the tools for awkward moments: fixing a price while you're halfway through something else, copying one fix to an old release, and sending a commit as a file.

## Related
<!-- bite: e41b0d4d-c8f0-4fcb-b8fd-08ce28098b89 -->
- [[git/14-github-and-ci|GitHub as a Platform, and Git in CI]] — the rules `gh pr merge` has to satisfy
- [[git/08-remotes-and-collaboration|Remotes and Collaboration]] — the manual fork workflow `gh repo fork` automates
- [[git/11-tags-and-versioning|Tags and Versioning]] — what `gh release create` is publishing
- [[devops/05-ci-cd/12-troubleshooting-workflows|Troubleshooting Workflows]] — where `gh run view --log-failed` leads
- [[devops/01-linux/03-file-operations|File Operations (Linux)]] — the pipes and filters `--jq` output feeds into
- [[git/index|Git course map]]

## About this lesson
<!-- bite: 81b202ae-1325-44ba-9aad-97d80ab82286 -->

- **Not run yet:** the steps haven't been run, so the outputs here are what Git should print, not what it printed. Listed in labs/README.md, "Labs not run yet".

**Level:** Intermediate. **Covers:** `git` talks to a repository; `gh` talks to GitHub. Pull requests, issues, releases, CI runs and the raw API, from the terminal — without the browser round-trip that breaks your flow. **Position:** Lesson 15 of 17, step 15 of the practice repository. Needs a GitHub account and `gh`.
