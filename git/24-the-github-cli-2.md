---
id: d14bade0-7e34-4e0d-b2f8-9a32862d9a05
---

# The GitHub CLI 2: Issues, Releases and the API

**Beyond pull requests, `gh` drives the rest of GitHub from the terminal: issues, CI runs, releases, and any API call through `gh api`.**

## Before you start
<!-- bite: fb4475cb-64b8-4ae0-b38c-14c06c169fb5 -->

You need [[git/23-the-github-cli-1|The GitHub CLI 1]] done: `gh` logged in, and the large-zobo pull request merged.

After this lesson you will be able to:

- open an issue and make a release with `gh`;
- read CI runs and their logs from the terminal;
- ask GitHub's API a question with `gh api`;
- say which jobs belong to `git` and which to `gh`.

## What issues, releases and the API are
<!-- bite: 0d8cced1-39b9-401d-a675-56de7dcc45cd -->

Part 1 ran a whole pull request from the terminal. But a project on GitHub is more than pull requests: someone asks for a Sunday menu, a release goes out, a CI run fails and you need its logs.

Issues track requests and bugs, releases publish a tagged version with notes, and `gh api` reaches anything GitHub can do that has no `gh` command of its own. This lesson covers those, then draws the line between what `gh` does and what stays with `git`.

## Think of it like this
<!-- bite: bd4c34ef-37e4-4f6a-84a9-223f4a944b75 -->

Think of the market association office. Besides your own stall's business, it keeps the complaints book, pins up announcements, and answers any question if you know which form to fill in. Issues are the complaints book, releases are the announcements, and `gh api` is the form for everything else.

**Where the analogy stops working.** The office can refuse a form. `gh api` does anything your login is allowed to, changes included, so a typo in a write command really changes your repository.

## Where we stopped
<!-- bite: b51af0e4-1ffc-4782-b4ab-93cddd1e9101 -->

`mama-put-menu` is on GitHub, and `gh` is logged in. Part 1's pull request added a large zobo and was squash-merged, so GitHub shows two merged pull requests.

## Terms used in issues, releases and the API
<!-- bite: 51bad575-1558-419f-af26-a83a14ac4ece -->

1. **Issue**: A numbered note on GitHub, such as #1, that tracks a bug, a request or a task. Pull requests can close it by mentioning its number.
2. **Release**: A GitHub page tied to a tag, with notes and files attached. `gh release create` makes the page, and the tag too if it doesn't exist yet.
3. **`gh api`**: The escape hatch command that calls GitHub's API directly, already authenticated. The `--jq` flag filters its JSON answer in the same command.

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

`gh run view --log-failed` beats the web UI decisively. A failed run in the browser means expanding jobs and scrolling collapsed step output; this prints just the part that broke. See [[devops/05-ci-cd/15-troubleshooting-workflows|Troubleshooting Workflows]] for what to do with the output.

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

`--generate-notes` is the payoff for the commit discipline in [[git/17-conventions-and-hygiene-1|Conventions and Hygiene 1]] — GitHub writes the changelog from your PR titles, so conventional commits turn directly into release notes. More on the versioning side in [[git/16-tags-and-versioning-2|Tags and Versioning 2]].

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

## `gh api` — the escape hatch: a worked example
<!-- bite: 4bea6337-2ef6-4b38-beeb-d989aec180bd -->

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

## Seeing where a release's tag lives
<!-- bite: 65576fd1-4511-4b9e-8277-9a2b6ad1acef -->

Step 1's release, from GitHub to your laptop:

![A chain where gh release create v0.3.0 makes the v0.3.0 tag on GitHub only, git tag on your laptop does not list it yet, git fetch --tags brings the tag down, and git tag then lists v0.3.0 next to v0.1.0 and v0.2.0.](images/git-gh-release.svg)

## Step 1: an issue and a release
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

## Step 2: ask the API
<!-- bite: 6a1243c3-db20-4569-90a3-3a8fae9e226e -->

```bash
gh api repos/{owner}/{repo}/commits --jq '.[0].commit.message'
gh api repos/{owner}/{repo} --jq '.stargazers_count, .default_branch'
```

`{owner}` and `{repo}` are filled in from the current folder's remote. `--jq` picks fields out of the JSON answer.

**Done when:** the first command prints your latest commit's message, the squashed "feat: add a large zobo".

## Your repo so far
<!-- bite: d10bff4f-4eb9-4e7d-9046-4cf55e7dc195 -->

No new files in this lesson: `prices.csv` still ends with the large zobo from part 1. On GitHub: two merged pull requests, issue #1 "Add a Sunday menu", and release `v0.3.0`, whose tag is now on your laptop too.

---

## Check your understanding
<!-- bite: 4fd12065-450b-4d25-aebf-ba24279ce6a4 -->

Try each one before you open the answer.

1. <!-- q: mcq id="08ef0766" -->
   A workflow run failed and you want only the logs of the steps that failed. Which command?

   - [ ] `gh run list`
   - [ ] `gh run watch`
   - [x] `gh run view --log-failed`
   - [ ] `gh pr checks`

   <details><summary>Answer</summary>

   `gh run view --log-failed`. It prints only the failed steps' output, which is the fastest way to the cause.

   </details>

2. <!-- q: mcq id="031086ca" -->
   Which of these jobs belong to `git` rather than `gh`? Choose all that apply.

   - [x] Rebasing your branch onto `main`
   - [x] Stashing your changes
   - [ ] Approving a pull request
   - [ ] Creating a GitHub release

   <details><summary>Answer</summary>

   Rebase and stash. If a command changes commits, it's `git`. Pull requests and releases are GitHub ideas, so they belong to `gh`.

   </details>

3. <!-- q: mcq id="7f1c3b96" -->
   You run `gh release create v0.3.0 --generate-notes` and the tag `v0.3.0` didn't exist yet. Then `git tag` on your laptop doesn't list it. Why?

   - [ ] The release failed
   - [x] GitHub made the tag on its copy; `git fetch --tags` brings it to your laptop
   - [ ] Releases never have tags
   - [ ] `git tag` only lists lightweight tags

   <details><summary>Answer</summary>

   GitHub made the tag on its copy of the repository, not on yours. `git fetch --tags` downloads it, and then `git tag` lists it.

   </details>

4. <!-- q: exact id="2d9e6a40" answer="--jq" -->
   `gh api repos/{owner}/{repo}` returns a big JSON answer, and you only want `default_branch` out of it. Which `gh api` flag filters the JSON in the same command?

   <details><summary>Answer</summary>

   `--jq`, as in `gh api repos/{owner}/{repo} --jq '.default_branch'`. It runs a jq filter without a separate `jq` process.

   </details>

## Before moving on
<!-- bite: 6669b026-bd95-4f2e-8ad7-5c44f527d985 -->

`git` talks to repositories; `gh` talks to GitHub: pull requests, checks, issues, releases and the raw API. Together they make the whole loop a few commands.

**Next:** [[git/25-power-tools-1|Power Tools 1]]. Your loop is smooth for one change at a time. Next, the tools for awkward moments: fixing a price while you're halfway through something else, copying one fix to an old release, and sending a commit as a file.

## Related
<!-- bite: d9ccb0bd-6fa4-457f-8829-de93de1f2c79 -->

- [[git/23-the-github-cli-1|The GitHub CLI 1]] — set-up and pull requests
- [[git/16-tags-and-versioning-2|Tags and Versioning 2]] — what `gh release create` is publishing
- [[devops/05-ci-cd/15-troubleshooting-workflows|Troubleshooting Workflows]] — where `gh run view --log-failed` leads
- [[devops/01-linux/03-file-operations|File Operations (Linux)]] — the pipes and filters `--jq` output feeds into
- [[git/index|Git course map]]

## About this lesson
<!-- bite: db5997b4-fe07-4cf2-9c35-937656897066 -->

- **Not run yet:** the steps haven't been run, so the outputs here are what Git should print, not what it printed. Listed in labs/README.md, "Labs not run yet".

**Level:** Intermediate. **Covers:** Issues, CI runs, releases and the raw API from the terminal, and where `gh` stops and `git` starts. Part 2 of 2 on the GitHub CLI. **Position:** Lesson 24 of 28, step 16 of the practice repository continued. Needs a GitHub account and `gh`.
