---
id: 20d3afaf-1772-439c-9d48-c2c88ef320c8
---

# Conventions and Hygiene 1: Commit Messages

**Git conventions are agreed ways of writing commit messages, naming branches and keeping a project's history tidy.**

## Before you start
<!-- bite: 312daca7-899b-4036-b905-ea7fd104d0ac -->

You need [[git/16-tags-and-versioning-2|Tags and Versioning 2]] done: `v0.2.0` tagged and pushed, and a `CHANGELOG.md`.

After this lesson you will be able to:

- write Conventional Commits messages, with a body when the reason matters;
- see how tools turn those messages into the next version number and a changelog;
- fix a bad message before it's pushed.

## What conventions are
<!-- bite: 13cce3f1-e5e5-417f-8b2a-8a7fe174e4af -->

A history full of messages like "Add suya" and "stuff" reads fine today and tells nobody anything next year — least of all a tool trying to write your changelog or bump your version. Agreed ways of writing those messages, naming branches and tidying the history make it readable for people and for tools at a glance.

## Think of it like this
<!-- bite: 232047af-5902-419b-8857-946a02a143a0 -->

A clear commit message is like a clear label on a box in a store room: anyone can find what they need later without opening every box to check.

**Where the analogy stops working.** A box label is only read by people; a conventional message is also parsed by tools, so its exact opening words decide version bumps and changelog sections.

## Where we stopped
<!-- bite: 97391abe-c244-4d58-b714-d6d32019d917 -->

`mama-put-menu` is at `v0.2.0` plus a changelog commit. Its messages so far are plain ("Add suya", "Add ofada rice"), and they don't say what kind of change each is.

## Terms used in commit messages
<!-- bite: fb8e3415-2a8a-490f-ba80-777bc9bdd76d -->

1. **Conventional Commit**: A commit message in the agreed shape: a type, an optional scope in brackets, a short description, then a body and a footer separated by blank lines.
2. **Type and scope**: The word at the start, such as `feat` or `fix`, and the optional area in brackets after it, such as `(auth)` or `(prices)`.
3. **Breaking change**: A change that breaks compatibility for users of what came before. It is marked with `!` after the type or with `BREAKING CHANGE:` in the footer.
4. **Imperative mood**: The grammar of commit subjects: write them as commands, "add" and "fix", not "added" or "fixes".

## The conventional commits standard
<!-- bite: 1ba3e167-e11a-42ee-9ae4-0b73f20ca4ca -->

Conventional Commits is a specification for commit messages that makes them machine-readable (for changelog generation, semantic versioning, CI triggers) and human-readable.

```text
<type>(<scope>): <short description>
<blank line>
<body>
<blank line>
<footer>
```

## The conventional commits standard: the types
<!-- bite: a6947075-3b74-411d-a7eb-5689f3d3934b -->

The type is the first word of the message. It says what kind of change the commit makes.

| Type | When to use |
|---|---|
| `feat` | A new feature |
| `fix` | A bug fix |
| `docs` | Documentation changes only |
| `style` | Formatting, missing semicolons — no logic change |
| `refactor` | Code restructuring — no feature or fix |
| `perf` | Performance improvement |
| `test` | Adding or fixing tests |
| `chore` | Build process, tooling, dependencies |
| `ci` | CI configuration changes |
| `build` | Build system changes |
| `revert` | Reverting a previous commit |

## The conventional commits standard: a full example
<!-- bite: c77a8f59-7811-446b-9703-f40f465d0c75 -->

Here is one full message with all three parts: the subject line, the body and the footer.

```text
feat(auth): add JWT refresh token rotation

Implements automatic refresh token rotation on each use.
The old refresh token is invalidated and a new one issued,
reducing the window for token theft.

- Adds RefreshToken entity with expiry
- Adds POST /auth/refresh endpoint
- Adds rotation logic in AuthService
- Adds cleanup job for expired tokens

BREAKING CHANGE: /auth/login now returns refreshToken in addition to accessToken
Closes #142
```

## The conventional commits standard: breaking changes
<!-- bite: 0d2048c8-550a-467f-af8c-18f98ae3a6d5 -->

**Breaking changes** are indicated by `BREAKING CHANGE:` in the footer, or by appending `!` after the type:

```text
feat!: change API response format for /users

BREAKING CHANGE: Users endpoint now returns { data: [...] } instead of [...]
```

## Seeing a conventional commit in three parts
<!-- bite: b1872249-ead5-45f3-85eb-2760b7caaaae -->

One message, taken apart:

![Three stacked boxes for one commit message, the subject fix(prices) raise fried rice to 1600 with its type and scope, a body saying rice went up at Mile 12 market, and a footer carrying a breaking-change note and a Closes reference for tools.](images/git-conventional-commit.svg)

## The seven rules of a great commit message
<!-- bite: 600bb35b-7905-4d0c-ae69-eccd933e7d9d -->

1. **Separate subject from body with a blank line**
2. **Limit the subject line to 50 characters** — 72 at most, because GitHub cuts longer subjects off
3. **Do not end the subject line with a period**
4. **Use the imperative mood** — "Add feature" not "Added feature" or "Adds feature"
5. **Wrap the body at 72 characters**
6. **Use the body to explain what and why, not how** — the diff shows how
7. **Reference issues and PRs in the footer**

## Examples — good vs bad
<!-- bite: f17958e6-f729-4077-a9f9-f5ffb7e9da17 -->

```bash
# BAD
git commit -m "fix"
git commit -m "changes"
git commit -m "WIP"
git commit -m "updated stuff"
git commit -m "Fixed the bug where users couldn't log in on certain browsers"
# (too long, no type, past tense)

# GOOD
git commit -m "fix(auth): resolve login failure on Safari 16"
git commit -m "feat(payments): add Paystack webhook handler"
git commit -m "refactor(db): extract query builders into repository pattern"
git commit -m "docs(api): add OpenAPI annotations to user endpoints"
git commit -m "perf(search): add GIN index on users.email column"
git commit -m "test(auth): add integration tests for token refresh flow"
```

## Automating versions from conventional commits
<!-- bite: 599e548a-2331-4fa8-93f1-23ae203ac41e -->

Because every message starts with a type, a tool can read the commits since the last tag and work out the next version by the rules from [[git/16-tags-and-versioning-2|Tags and Versioning 2]]:

```text
feat: add payment webhook          → 1.0.0 → 1.1.0  (MINOR bump)
fix: handle null in auth           → 1.1.0 → 1.1.1  (PATCH bump)
feat!: change auth token format    → 1.1.1 → 2.0.0  (MAJOR bump)
  BREAKING CHANGE: tokens are now JWT
docs: update readme                → no version change
chore: update deps                 → no version change
```

## Automating versions from conventional commits: the tools
<!-- bite: 7d745af9-d3ae-4253-bb43-8e09c66d6e23 -->

Two tools do this for you: commit-and-tag-version, which you run yourself, and semantic-release, which runs in CI. You'll still meet standard-version in older projects; it is no longer maintained, and commit-and-tag-version is its maintained fork, with the same commands.

```bash
# commit-and-tag-version (you run it)
npx commit-and-tag-version              # bump the version, write CHANGELOG.md, commit and tag
npx commit-and-tag-version --dry-run    # preview what would happen
npx commit-and-tag-version --release-as minor   # force a specific bump type

# semantic-release (runs in CI)
# Configured in .releaserc or package.json
# Reads the commits on every push to main, then tags and publishes a GitHub release
```

## Automating versions from conventional commits: a package.json set-up
<!-- bite: 33c14f18-c97d-47c6-be61-03d836e98964 -->

In a Node.js project, `package.json` gets one script for each kind of release:

```json
{
  "scripts": {
    "release": "commit-and-tag-version",
    "release:minor": "commit-and-tag-version --release-as minor",
    "release:major": "commit-and-tag-version --release-as major",
    "release:patch": "commit-and-tag-version --release-as patch"
  }
}
```

## Generating the changelog
<!-- bite: a6c2a777-7557-46f3-ab3a-5842e5f2afbb -->

The same run writes `CHANGELOG.md`, grouped by version and by type: `feat` commits under Features, `fix` under Bug Fixes, and anything with `!` or `BREAKING CHANGE` under Breaking Changes.

```markdown
## [1.2.0] - 2026-01-15
### Features
- **auth:** add JWT refresh token rotation (#142)
- **payments:** add Paystack webhook support (#138)
### Bug Fixes
- **auth:** handle null user in middleware (#145)
### BREAKING CHANGES
- **api:** response format for /users changed
```

## Step 1: a commit template for this repo
<!-- bite: f7d65377-f318-4806-99bf-48834c625e9d -->

Save this as `~/.gitmessage-menu`:

```text
# type: subject (50 characters or less, imperative: "add", not "added")
#   types: feat, fix, docs, chore, refactor, test, ci
#
# Why this change? (wrap at 72 characters)
```

```bash
git config commit.template ~/.gitmessage-menu
```

No `--global`: only this repository uses it. Lines starting with `#` are left out of the message.

**Done when:** `git commit` (with something staged) opens your editor with the template.

## Step 2: three conventional commits
<!-- bite: b9c4430e-e107-4946-b86a-8ae1a343ada2 -->

Make each change, then commit with the type that fits:

1. Fried rice goes to 1600 in `prices.csv` → `fix: raise fried rice to 1600`, with a body line: `Rice went up at Mile 12 market this week.`
2. Add `- Abacha` to `menu.md` and `abacha,1200` to `prices.csv` → `feat: add abacha`.
3. Add a `## Prices` line to `README.md` saying prices are in naira → `docs: say prices are in naira`.

Run `./check-prices.sh` before the first two.

**Done when:** `git log --oneline -3` shows three messages that each start with a type, and `git log -1 --format=%b HEAD~2` shows the Mile 12 reason.

## Step 3: fix a bad message before pushing
<!-- bite: 17b8ba53-67ab-4551-9ac8-b3e78572d3e0 -->

```bash
printf 'Cash, transfer and POS accepted.\n' >> README.md
git commit -am "stuff"
git commit --amend -m "docs: add POS as a way to pay"
git log --oneline -1
```

`--amend` replaces the last commit with a new one. It's fine here because nothing is pushed yet; on a pushed commit it's a rewrite of shared history.

**Done when:** "stuff" appears nowhere in `git log --oneline`. Then `git push`.

## Your repo so far
<!-- bite: 4736201b-7741-428c-a4e7-b6a298a8f2f0 -->

```text
mama-put-menu/
├── CHANGELOG.md
├── check-prices.sh
├── menu.md          + abacha
├── prices.csv       fried rice 1600, + abacha 1200
└── README.md        + prices in naira, + POS
```

Four new commits, all in Conventional Commits style, all pushed. `~/.gitmessage-menu` is the repo's commit template.

---

## Check your understanding
<!-- bite: c19f4cb0-74f2-4afa-9a9e-33a9ce7aea50 -->

Try each one before you open the answer.

1. <!-- q: mcq id="c54e1640" -->
   Which commit message follows Conventional Commits and the seven rules?

   - [ ] `Fixed the bug where users couldn't log in on Safari.`
   - [x] `fix(auth): resolve login failure on Safari 16`
   - [ ] `updated stuff`
   - [ ] `fix(auth): Resolved login failure on Safari 16.`

   <details><summary>Answer</summary>

   `fix(auth): resolve login failure on Safari 16`. It has a type and scope, uses the imperative mood ("resolve", not "resolved"), is short and has no full stop at the end.

   </details>

2. <!-- q: exact id="3861f017" answer="perf" -->
   You added a database index that makes search three times faster, with no change in behaviour. Which Conventional Commits type fits best?

   <details><summary>Answer</summary>

   `perf`, a performance improvement. For example `perf(search): add index on users.email`.

   </details>

3. <!-- q: exact id="46a3ad03" answer="50" -->
   How many characters should a commit subject line aim to stay under?

   <details><summary>Answer</summary>

   50. Treat 72 as the hard limit, because GitHub cuts longer subjects off. The body is wrapped at 72 characters.

   </details>

4. <!-- q: mcq id="a9d4c2e6" -->
   Which of these messages marks a breaking change?

   - [ ] `fix: correct the plantain price`
   - [x] `feat!: change the price list to one file per stall`
   - [ ] `docs: explain the price list format`
   - [ ] `feat(menu): add abacha`

   <details><summary>Answer</summary>

   `feat!: change the price list to one file per stall`. The `!` after the type marks a breaking change; a `BREAKING CHANGE:` line in the footer does the same.

   </details>

5. <!-- q: exact id="347baf2d" answer="2.0.0" accept="v2.0.0" -->
   A project is at 1.7.2. These commits go into the next release: `fix: handle empty cart`, `feat!: change the login response format`, `docs: update readme`. Following Conventional Commits, what is the new version?

   <details><summary>Answer</summary>

   2.0.0. The `!` marks a breaking change, which bumps major and resets minor and patch. The fix alone would give 1.7.3, but the largest bump wins. `docs` changes no version.

   </details>

## Before moving on
<!-- bite: a080e1fe-2c67-4b6f-b2c7-7f0a1ccbd1eb -->

A good message says what kind of change it is, what it does in under 50 characters, and why in the body. Because the type is machine-readable, tools can pick the next version and write the changelog from it. Fix messages before pushing, not after.

**Next:** [[git/18-conventions-and-hygiene-2|Conventions and Hygiene 2]]. Your messages are tidy now. But a tidy history also needs tidy commits and branches, and nothing in it that shouldn't be there. Next you clear out merged branches and learn what to do first when a secret gets committed.

## Related
<!-- bite: d49720dc-4ced-4091-a376-7de309993881 -->

- [[git/18-conventions-and-hygiene-2|Conventions and Hygiene 2]] — commit and branch hygiene, force pushes and secrets
- [[git/16-tags-and-versioning-2|Tags and Versioning 2]] — the version rules the automation follows
- [[git/27-hooks-and-signing-1|Hooks and Signing 1]] — enforcing these conventions mechanically
- [[git/11-investigating-history-1|Investigating History 1]] — the payoff for hygiene, a year later
- [[git/index|Git course map]]

## About this lesson
<!-- bite: 76fc933e-f994-4658-a222-8d454fa03ca0 -->

**Level:** Beginner → Intermediate. **Covers:** Conventional Commits, what makes a commit message worth reading, and automating versions and changelogs from commit types. Part 1 of 2 on conventions and hygiene. **Position:** Step 12 of the practice repository.
