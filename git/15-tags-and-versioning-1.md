---
id: 9867fd3d-5a0a-4c6f-9979-86f4f988489b
---

# Tags and Versioning 1: Annotated Tags and git describe

**A tag is a permanent name you stick on one commit, such as v1.2.0, to mark a release.**

## Before you start
<!-- bite: b6f26052-f4db-4f1c-a8b2-c9d543cfc17e -->

You need [[git/14-undoing-things-2|Undoing Things 2]] done, and `mama-put-menu` pushed to its remote from [[git/10-remotes-and-collaboration|Remotes and Collaboration]].

After this lesson you will be able to:

- make an annotated tag and tell it apart from a lightweight one;
- read `git describe`;
- push, list, delete and check out tags.

## What a tag is
<!-- bite: 454df51d-d502-4f24-a446-43d4fabe18ec -->

A history with no marks is hard to release from: which commit was the menu Mama Put actually served last month? A tag sticks a permanent name on one commit for exactly that moment.

## Think of it like this
<!-- bite: d6e265a3-b927-4443-aeb5-5948db3ba1ed -->

When your phone says an app updated from 4.1 to 5.0, that version number came from a system like this: a name stuck on one release, with the size of the change readable from the number itself.

**Where the analogy stops working.** An app-store version is just a label in a shop listing; a Git tag is stored in the repository, and an annotated tag also records who tagged it, when and why.

## Where we stopped
<!-- bite: 644263be-caf2-48a5-8074-2beb9d35e588 -->

`mama-put-menu` has the full menu, a price checker and a shared copy. Nothing in its history is marked as a release.

## Terms used in tags and versioning
<!-- bite: e987fd7c-d7d4-4ee1-8d70-dd4aa8cbef97 -->

1. **Lightweight tag**: Just a named pointer to a commit, like a branch that does not move. It carries no message, date or tagger.
2. **Annotated tag**: A full Git object of its own, with tagger name, email, date and message, and optionally a signature. Use annotated tags for releases.

## Lightweight vs annotated tags
<!-- bite: e963fdbd-d13b-4bc0-8274-efc7755d1776 -->

**Lightweight tag** — just a named pointer to a commit. Like a branch that doesn't move. No metadata.

**Annotated tag** — a full Git object with tagger name, email, date, message, and optionally a GPG signature. Use for releases.

## Making and listing tags
<!-- bite: 1ca4b055-8ea7-4d49-991d-882958c7738c -->

These commands make each kind of tag, then list and inspect the tags you have.

```bash
# Lightweight
git tag v1.0.0                         # Tag current commit
git tag v1.0.0 a1b2c3d                 # Tag a specific commit

# Annotated (use for releases)
git tag -a v1.0.0 -m "Release 1.0.0"  # Annotated tag
git tag -a v1.0.0 a1b2c3d -m "Release 1.0.0"  # Specific commit

# Signed (requires GPG setup — see lesson 28, Hooks and Signing 2)
git tag -s v1.0.0 -m "Release 1.0.0"

# Listing tags
git tag                                # List all tags
git tag -l "v1.*"                      # List matching pattern
git tag -n                             # List with tag messages

# Inspecting
git show v1.0.0                        # Show tag and tagged commit
```

## Pushing, deleting and checking out tags
<!-- bite: 706fc4cc-4574-4b07-adb2-8e1d2144de96 -->

A tag stays on your computer until you push it. These commands push tags, delete them, and open the code as it was at a tag.

```bash
# Pushing tags
git push origin v1.0.0                 # Push specific tag
git push origin --tags                 # Push all tags
git push origin --follow-tags          # Push only annotated tags

# Deleting tags
git tag -d v1.0.0                      # Delete local tag
git push origin --delete v1.0.0        # Delete remote tag

# Checking out a tag (detached HEAD)
git checkout v1.0.0
git checkout -b hotfix/1.0.1 v1.0.0   # Create branch from tag
```

## Seeing annotated and lightweight tags
<!-- bite: 28d88313-69c8-42ab-81c6-5dcf923ae46b -->

Two kinds of name for the same commit:

![A timeline where the annotated tag v0.1.0 is its own object pointing at the first menu commit, one later commit is described by git describe as v0.1.0 then 1 commit then its hash, and the annotated v0.2.0 tag marks that newer commit as the minor release.](images/git-tags.svg)

## Step 1: tag the first release
<!-- bite: 5022f971-b279-4ca6-84a5-887c1333ed32 -->

```bash
cd ~/git-practice/mama-put-menu
git switch main
git tag -a v0.1.0 -m "First menu: rice, drinks, soups"
git show v0.1.0 | head -8
```

The output should start with `tag v0.1.0`, `Tagger: ...` and your message, then the commit. Compare a lightweight tag:

```bash
git tag try-light
git cat-file -t try-light     # commit: just a name for a commit
git cat-file -t v0.1.0        # tag: an object of its own, with who, when and why
git tag -d try-light
```

**Done when:** `git tag` lists only `v0.1.0`.

## Step 2: one change later, describe it
<!-- bite: 464972c8-271d-4fbe-9af9-f1891e5eb580 -->

Add `- Ofada rice` to `menu.md` and `ofada rice,2000` to `prices.csv`, then:

```bash
./check-prices.sh
git commit -am "Add ofada rice"
git describe
```

`git describe` should print something like `v0.1.0-1-g4d5e6f7`: one commit since `v0.1.0`, at commit `4d5e6f7`. Build tools use this as a version number between releases.

**Done when:** you can read each part of your `describe` output.

## Your repo so far
<!-- bite: 85d4ee83-5f15-450c-83af-33fce00f4a53 -->

```text
mama-put-menu/
├── check-prices.sh
├── menu.md          + ofada rice
├── prices.csv       + ofada rice,2000
└── README.md
```

Tag `v0.1.0` on the first menu, not pushed yet; "Add ofada rice" is one commit after it.

---

## Check your understanding
<!-- bite: 20f7b485-26f5-483e-8771-4b4354414ac5 -->

Try each one before you open the answer.

1. <!-- q: mcq id="f4806e6e" -->
   Why use an annotated tag rather than a lightweight one for a release?

   - [ ] Annotated tags move with the branch
   - [x] Annotated tags are full objects with the tagger, date, message and optional signature
   - [ ] Lightweight tags can't be pushed
   - [ ] Annotated tags take less space

   <details><summary>Answer</summary>

   An annotated tag records who tagged it, when and why, and can be signed. A lightweight tag is only a name pointing at a commit. `git push --follow-tags` also pushes only annotated tags.

   </details>

2. <!-- q: mcq id="b5d2e8a1" -->
   You run `git tag try-light`, then `git cat-file -t try-light`. What does it print?

   - [x] `commit`
   - [ ] `tag`
   - [ ] `tree`
   - [ ] `blob`

   <details><summary>Answer</summary>

   `commit`. A lightweight tag is only a name for a commit, so asking for its type gives the commit's type. An annotated tag is an object of its own, and `git cat-file -t` on it prints `tag`.

   </details>

3. <!-- q: exact id="e41c7a39" answer="4" -->
   `git describe` prints `v1.3.0-4-g9ab12cd`. How many commits have been made since the `v1.3.0` tag?

   <details><summary>Answer</summary>

   4. The format is the nearest tag, then the number of commits since it, then `g` and the short hash of the current commit (`9ab12cd`).

   </details>

4. <!-- q: mcq id="0f93b6d4" -->
   You tagged `v1.0.0` and ran a plain `git push`. A teammate fetches and can't see the tag. Why?

   - [ ] Tags can only be pushed by the repository owner
   - [x] A plain `git push` doesn't send tags; you push them by name, with `--tags`, or with `--follow-tags`
   - [ ] Tags are only stored on your machine and can never be shared
   - [ ] The teammate needs to run `git tag --fetch`

   <details><summary>Answer</summary>

   A plain push sends branches, not tags. `git push origin v1.0.0` pushes one tag, `--tags` pushes all of them, and `--follow-tags` pushes the annotated tags that point at the commits you're pushing.

   </details>

## Before moving on
<!-- bite: 740cd0c0-6555-4ff4-bf2c-2215c7057f98 -->

A tag is a permanent name for one commit; an annotated tag also records who made it, when and why, so use those for releases. `git describe` names any commit by the nearest tag and the commits since it.

**Next:** [[git/16-tags-and-versioning-2|Tags and Versioning 2]]. You called the first release 0.1.0, but nothing said why that number. Next you learn what each of the three numbers promises, release 0.2.0 by those rules, and write its changelog.

## Related
<!-- bite: ad5a9d1d-44e3-47fb-ae90-63679bcf7bfd -->

- [[git/16-tags-and-versioning-2|Tags and Versioning 2]] — what the version numbers promise, and changelogs between tags
- [[git/06-how-git-works|How Git Works]] — the tag object next to commits, trees and blobs
- [[git/28-hooks-and-signing-2|Hooks and Signing 2]] — signed tags
- [[git/index|Git course map]]

## About this lesson
<!-- bite: 0ff54d49-9196-4f68-a3c2-a73f1ed4451b -->

**Level:** Intermediate. **Covers:** Lightweight vs annotated tags: making, listing, pushing, deleting and checking them out, and `git describe`. Part 1 of 2 on tags and versioning. **Position:** Step 11 of the practice repository.
