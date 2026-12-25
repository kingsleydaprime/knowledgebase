---
id: 6a1948e4-6d9a-415a-b8aa-8b3a6e9d2ae7
---

# Tags and Versioning 2: Semantic Versions and Changelogs

**Semantic versioning numbers each release with three numbers, major, minor and patch, so the number that goes up tells users what kind of change is inside.**

## Before you start
<!-- bite: 212fa2e7-cc2b-4ea4-b816-a9d44d7e94a4 -->

You need [[git/15-tags-and-versioning-1|Tags and Versioning 1]] done: `v0.1.0` tagged on the first menu, and "Add ofada rice" committed after it.

After this lesson you will be able to:

- choose the next version number from the kind of change;
- tag a release and push its tags;
- write a changelog between two tags.

## What semantic versioning is
<!-- bite: d3d1ab34-d474-4d62-827a-c26901ab4895 -->

Part 1 put the name `v0.1.0` on a commit. But why 0.1.0, and what should the next release be called?

Versioning is the system for choosing those numbers, so a jump from 1.1.0 to 2.0.0 tells users a breaking change is inside before they upgrade. This lesson reads the three numbers, tags a release with them, and writes the changelog that says what is inside.

## Think of it like this
<!-- bite: 08847b87-ef4e-4f66-b419-6c1d6f1a862b -->

Think of the notice Mama Put pins up when the menu changes. "Price of plantain corrected" you can ignore. "New dish: ofada rice" you can ignore too, and order it if you like. But "No more jollof" means your usual order no longer works. SemVer puts that notice into the number: patch for a correction, minor for something added, major when something people relied on is gone.

**Where the analogy stops working.** A notice can say anything; three numbers can only say what kind of change happened, not what changed. That is what the changelog is for.

## Where we stopped
<!-- bite: 92dc3f55-854e-40e9-b378-77b62f60465f -->

`mama-put-menu` has an annotated tag `v0.1.0` on the first menu, and one commit after it, "Add ofada rice". No tag has been pushed yet.

## Terms used in versioning
<!-- bite: 1bbc2de1-88a7-4726-9236-036a55fca77f -->

1. **Semantic versioning**: Semantic versioning is also known as **SemVer**. It is a numbering contract in three numbers, major, minor and patch, promising what kind of change a release contains.
2. **Major, minor and patch**: The three SemVer numbers. Major means a breaking change, minor means a backwards-compatible feature, and patch means a backwards-compatible fix.
3. **Pre-release**: A version before the release itself, such as 2.0.0-alpha.1 or 2.0.0-rc.1. It always counts lower than the release with the same numbers.
4. **Changelog**: A file listing what changed in each release, newest first. It is written from the commits between two tags.

## Semantic versioning with tags
<!-- bite: 846a446f-f91d-447c-9f82-4b9f63b270b2 -->

```bash
# MAJOR.MINOR.PATCH
# v1.0.0 — initial release
# v1.0.1 — patch (bug fix, backwards compatible)
# v1.1.0 — minor (new feature, backwards compatible)
# v2.0.0 — major (breaking change)

# Pre-release versions
git tag -a v2.0.0-alpha.1 -m "Alpha 1"
git tag -a v2.0.0-rc.1 -m "Release Candidate 1"
```

## The SemVer contract
<!-- bite: 853e2bdd-69fc-4daf-bfb4-ef305e95810f -->

SemVer (`MAJOR.MINOR.PATCH`) is a communication tool — it tells users of your software what kind of change to expect:

```text
v1.0.0   Initial stable release
v1.0.1   Bug fix — update safely, nothing will break
v1.1.0   New feature — update safely, you get new capabilities
v2.0.0   Breaking change — read the migration guide before updating

Pre-release identifiers (lower precedence than the release):
v2.0.0-alpha.1   → v2.0.0-alpha.2   → v2.0.0-beta.1   → v2.0.0-rc.1   → v2.0.0
```

The contract: if you depend on `^1.2.3` (npm) or `~>1.2` (bundler), you expect `1.2.4` and `1.3.0` to be safe updates. When the major version bumps, you read the changelog before upgrading.

## Tagging releases with Git
<!-- bite: c5a4907a-6b92-4a0f-8cf9-aa176edae3ba -->

A release gets an annotated tag, with a message listing what changed in it.

```bash
# Annotated tag for releases (recommended — stores tagger, date, message)
git tag -a v1.2.3 -m "Release 1.2.3

- Add user authentication
- Fix payment timeout issue
- Improve error messages"

# Sign a tag (if you've set up GPG)
git tag -s v1.2.3 -m "Release 1.2.3"

# Tag a specific commit (not HEAD)
git tag -a v1.2.3 a1b2c3d -m "Release 1.2.3"
```

## Tagging releases with Git: sharing and managing them
<!-- bite: 68b3eb33-e09c-4b9d-ac43-e1eb1db2c1e7 -->

Once the release is tagged, you push the tag so others see it, and list, delete or check it out the same way as any tag.

```bash
# Push tags
git push origin v1.2.3      # push specific tag
git push origin --tags      # push all tags
git push --follow-tags      # push commits AND annotated tags

# List tags
git tag                     # all tags
git tag -l "v1.*"           # filter
git tag -n                  # with messages
git show v1.2.3             # show tag details and tagged commit

# Delete tags
git tag -d v1.2.3
git push origin --delete v1.2.3

# Checkout a tag (detached HEAD)
git checkout v1.2.3
git checkout -b hotfix/v1.2.4 v1.2.3   # branch from a tag
```

## Seeing a release by the SemVer rules
<!-- bite: 2c97bae1-b852-46c1-9ea4-30718eceef34 -->

The menu's two releases, and what the next number would be for each kind of change:

![A timeline where v0.1.0 marks the first menu, the commit Add ofada rice follows, and v0.2.0 is a minor release because a dish was added, then Add a changelog after it so git describe prints v0.2.0-1, with a side box showing that from 0.2.0 a fix gives 0.2.1, an added dish gives 0.3.0 and removing a dish gives 1.0.0.](images/git-semver-release.svg)

## Step 1: release 0.2.0 and push the tags
<!-- bite: 35489ef2-be91-4bd6-b621-3fa4c894b5d0 -->

Adding a dish adds something without breaking what was there, so by [the SemVer contract](#the-semver-contract) it's a minor release. (What would be a major one? Removing a dish someone orders every day.)

```bash
git tag -a v0.2.0 -m "Adds ofada rice"
git push
git push origin v0.1.0 v0.2.0
git ls-remote --tags origin
```

Tags aren't pushed by a plain `git push`; you push them by name.

**Done when:** `ls-remote` lists both tags.

## Step 2: a changelog between two tags
<!-- bite: 8e17d4da-0c77-4832-a7cb-6f95a45d96c7 -->

```bash
git log --oneline v0.1.0..v0.2.0
```

From that, write `CHANGELOG.md` by hand:

```markdown
# Changelog

## 0.2.0
- Added ofada rice (2000 naira).

## 0.1.0
- First menu: rice, drinks and soups, with a price checker.
```

It's a new file, so add it before you commit: `git add CHANGELOG.md`, then `git commit -m "Add a changelog"` and `git push`.

**Done when:** `git log --oneline -1` shows the changelog commit, and `git describe` now says `v0.2.0-1-g...`.

## Your repo so far
<!-- bite: 54d065af-a724-4488-a246-0ea378f86f7e -->

```text
mama-put-menu/
├── CHANGELOG.md     NEW
├── check-prices.sh
├── menu.md          + ofada rice
├── prices.csv       + ofada rice,2000
└── README.md
```

Tags `v0.1.0` and `v0.2.0`, both pushed.

---

## Check your understanding
<!-- bite: 1983a1ca-5141-4002-b827-a28bf08918b4 -->

Try each one before you open the answer.

1. <!-- q: exact id="349e2992" answer="2.4.4" accept="v2.4.4" -->
   A library is at version 2.4.3. The next release only fixes a bug and changes nothing else. What is the new version?

   <details><summary>Answer</summary>

   2.4.4. A backwards-compatible bug fix bumps patch.

   </details>

2. <!-- q: exact id="4aa5fe85" answer="2.5.0" accept="v2.5.0" -->
   A library is at version 2.4.3. The next release adds a new feature and breaks nothing. What is the new version?

   <details><summary>Answer</summary>

   2.5.0. A backwards-compatible feature bumps minor and resets patch to 0.

   </details>


3. <!-- q: mcq id="29d5447b" -->
   Put these in order from lowest to highest version: `2.0.0`, `2.0.0-rc.1`, `2.0.0-alpha.1`, `2.0.0-beta.1`. Which is the lowest?

   - [x] `2.0.0-alpha.1`
   - [ ] `2.0.0-beta.1`
   - [ ] `2.0.0-rc.1`
   - [ ] `2.0.0`

   <details><summary>Answer</summary>

   `2.0.0-alpha.1`. The order is alpha, beta, rc, then the release. A pre-release is always lower than the release with the same numbers.

   </details>

4. <!-- q: mcq id="b6e20d93" -->
   You tagged `v0.2.0` and ran `git push`. On GitHub the commit is there, but the tag isn't. Why?

   - [ ] Annotated tags can't be pushed
   - [x] A plain `git push` sends branches, not tags; push the tag by name, for example `git push origin v0.2.0`
   - [ ] GitHub hides tags until you make a release
   - [ ] The tag needs `git push --force`

   <details><summary>Answer</summary>

   A plain `git push` doesn't send tags. Push them by name, `git push origin v0.2.0`, and check with `git ls-remote --tags origin`.

   </details>

## Before moving on
<!-- bite: a1582db2-a77a-42d4-b3cb-d96b1b2ddb22 -->

Version numbers promise something: major breaks, minor adds, patch fixes. A changelog, written from the commits between two tags, says what is inside each release.

**Next:** [[git/17-conventions-and-hygiene-1|Conventions and Hygiene 1]]. Your changelog was written by hand from commit messages like "Add ofada rice". Next you write messages that say what kind of change each is, so a tool could write the changelog for you.

## Related
<!-- bite: bed5e038-b7a5-4e9f-968d-905ee75d699b -->

- [[git/15-tags-and-versioning-1|Tags and Versioning 1]] — annotated tags and `git describe`
- [[git/17-conventions-and-hygiene-1|Conventions and Hygiene 1]] — the commit types that drive an automated version bump
- [[git/22-github-and-ci-2|GitHub and CI 2]] — tagging and releasing from a pipeline
- [[git/24-the-github-cli-2|The GitHub CLI 2]] — `gh release create --generate-notes` in context
- [[git/index|Git course map]]

## About this lesson
<!-- bite: 79a08da3-d88a-4876-a3a3-b4b621255a84 -->

**Level:** Intermediate. **Covers:** The semantic versioning contract, tagging and pushing releases, and writing a changelog between two tags. Part 2 of 2 on tags and versioning. **Position:** Step 11 of the practice repository continued.
