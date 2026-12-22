---
id: 67e14139-7d33-41d3-8c4d-01a97168c3b0
---

# Hooks and Signing 2: Signing Commits and Tags

**Signing a commit or tag attaches a signature made with your private key, so anyone with your public key can check it really came from you.**

## Before you start
<!-- bite: 57cde254-02fa-4cbb-a2a4-3d35825588ac -->

You need [[git/27-hooks-and-signing-1|Hooks and Signing 1]] done: the two hooks committed in `.githooks/` on `feat/sunday-menu`. You need an SSH key (`ls ~/.ssh/id_ed25519.pub`; if it's missing, `ssh-keygen -t ed25519`).

After this lesson you will be able to:

- sign commits and tags with your SSH key, and see them verified;
- ship the menu's first full release.

## What signing is
<!-- bite: c244117b-b526-4198-ad7b-a286aa3cd49f -->

Part 1's hooks stop bad commits on your own laptop. But anyone can set `user.name` and `user.email` to your values and commit as you, and a hook is a plain script anyone can switch off. What proof survives after the commit is made?

A signature does. It is made with your private key, which only you hold, and GitHub checks it against your public key and marks the commit Verified. This lesson sets signing up with GPG and with SSH, then signs the menu's first full release.

## Think of it like this
<!-- bite: d09048f1-c3ef-4268-96d3-3676449f3c19 -->

Think of the stamp a market association puts on a trader's receipt book. Anyone can write "Mama Put" at the top of a receipt, but only the real stall has the stamp, and the association can check it against its records. Your private key is the stamp; your public key on GitHub is the association's record.

**Where the analogy stops working.** A rubber stamp can be copied from a good photo. A signature can't be forged without your private key, so that file never leaves your laptop.

## Where we stopped
<!-- bite: a2427992-457d-4b57-8985-5dfe69d0743f -->

`.githooks/` holds a pre-commit and a commit-msg hook, committed and switched on with `core.hooksPath`. You're on `feat/sunday-menu` with the Sunday menu committed, and nothing is signed yet.

## Terms used in signing
<!-- bite: f9285c11-cbe2-4401-8fc9-92fd8bbf564b -->

1. **Signing**: Attaching a digital signature made with your private key, a GPG or SSH key, to a commit or tag. Anyone with your public key can then check it says Good.
2. **Verified**: The badge GitHub shows on a commit or tag whose signature checks out against a public key uploaded to the account.
3. **Allowed signers file**: The file that says which SSH public key belongs to which email, so Git can check SSH signatures. `gpg.ssh.allowedSignersFile` points Git at it.

## Signing commits and tags
<!-- bite: a709331d-56f4-4f3a-9a0d-5d8d5875ac2b -->

Signing commits with a GPG key proves that a commit was actually made by the person it claims. Without signing, anyone can set any `user.name` and `user.email` and commit as you. GitHub shows "Verified" badges on signed commits.

## GPG setup
<!-- bite: e2d3f6dd-a087-4081-8333-cc9e30217c8c -->

GPG setup has two parts. First you make a key and give its public half to GitHub:

```bash
# Generate a GPG key
gpg --full-generate-key
# Choose: RSA and RSA, 4096 bits, no expiration (or 2 years)

# List keys
gpg --list-secret-keys --keyid-format LONG

# Output:
# /home/username/.gnupg/pubring.kbx
# ----------------------------------
# sec   rsa4096/A1B2C3D4E5F60718 2026-01-01 [SC]
#       FULL-KEY-FINGERPRINT-HERE
# uid   Kingsley Ihemelandu <k@example.com>

# Copy your key ID (the part after rsa4096/)
# In this example: A1B2C3D4E5F60718

# Export public key for GitHub
gpg --armor --export A1B2C3D4E5F60718
# Copy this output and add to GitHub → Settings → SSH and GPG keys
```

## GPG setup: telling Git to use the key
<!-- bite: c628b7ce-da2a-4ff8-afc2-25928996fc17 -->

Then you tell Git which key to sign with, and turn signing on for every commit and tag:

```bash
# Configure Git to use the key
git config --global user.signingkey A1B2C3D4E5F60718
git config --global commit.gpgsign true   # Sign all commits
git config --global tag.gpgsign true      # Sign all tags

# Tell GPG which terminal to use
export GPG_TTY=$(tty)
# Add to ~/.bashrc to make permanent
```

## Signing
<!-- bite: 77ccbdd7-b4ee-45d7-bc32-167194aa3022 -->

```bash
# Sign a commit
git commit -S -m "message"     # -S for signing
# With commit.gpgsign = true, -S is automatic

# Sign a tag
git tag -s v1.0.0 -m "Release 1.0.0"

# Verify signatures
git verify-commit HEAD
git verify-tag v1.0.0
git log --show-signature        # Show signature status in log
```

## SSH signing (Git 2.34+)
<!-- bite: 3f50b093-f433-45be-91c8-5d1838d094f8 -->

```bash
# Use SSH key instead of GPG (simpler)
git config --global gpg.format ssh
git config --global user.signingkey "$(cat ~/.ssh/id_ed25519.pub)"
git config --global commit.gpgsign true

# Verify (requires allowed_signers file)
git config --global gpg.ssh.allowedSignersFile ~/.ssh/allowed_signers
echo "email@example.com $(cat ~/.ssh/id_ed25519.pub)" >> ~/.ssh/allowed_signers
```

## Seeing hooks block, then signing prove
<!-- bite: bcd67e3f-a084-4701-83ca-b9598216e94c -->

The two guards, part 1's hooks and this lesson's signature, at the commit moment:

![Three boxes where a commit with a bad price is blocked by the pre-commit hook exiting non-zero, a commit message of stuff is refused by the commit-msg hook, and a typed message with good prices is committed and SSH-signed showing a Good signature.](images/git-hooks-signing.svg)

## Step 1: sign your commits
<!-- bite: e24174a6-b72a-4cc7-a741-a6ce4599192e -->

```bash
git config gpg.format ssh
git config user.signingkey ~/.ssh/id_ed25519.pub
git config commit.gpgsign true
git config tag.gpgsign true
echo "$(git config user.email) $(cat ~/.ssh/id_ed25519.pub)" >> ~/.ssh/allowed_signers
git config gpg.ssh.allowedSignersFile ~/.ssh/allowed_signers
git commit --allow-empty -m "chore: first signed commit"
git log --show-signature -1
```

It should say `Good "git" signature for you@example.com with ED25519 key SHA256:...`. On GitHub, add the same public key under **Settings → SSH and GPG keys** with key type **Signing Key**. GitHub marks a commit **Verified** only when its email, `git config user.email`, is one of the verified emails on your account; the `…@users.noreply.github.com` address from **Settings → Emails** counts.

**Done when:** `--show-signature` says Good.

## Step 1 from the terminal: give GitHub the key
<!-- bite: 3c11aa37-0ef6-42f2-85c3-88ae2ebf60af -->

`gh` can add the signing key, in place of the **SSH and GPG keys** page:

```bash
gh auth refresh -h github.com -s admin:ssh_signing_key   # once: let gh add signing keys
gh ssh-key add ~/.ssh/id_ed25519.pub --type signing
```

Don't leave out `--type signing`. Without it, `gh` adds the key for logging in, and your commits won't show **Verified**.

## Step 2: ship 1.0.0
<!-- bite: ca4a4f1b-2392-4b5c-a9ac-b3193d5f19dd -->

Merge the Sunday menu through a pull request, then sign the release tag:

```bash
git push -u origin HEAD
gh pr create --fill --body "Closes #3"
gh pr checks --watch && gh pr merge --merge --delete-branch
git pull
git tag -s v1.0.0 -m "The full Mama Put menu"
git push origin v1.0.0
gh release create v1.0.0 --generate-notes
```

`Closes #3` closes the Sunday-menu issue (#3, because issues and pull requests share one numbering, and pull requests #1 and #2 came first) when the pull request merges. A merge commit made on GitHub is signed by GitHub, so it shows Verified too.

**Done when:** the release page shows `v1.0.0`, issue #3 is closed, and your signed commits show **Verified** on GitHub.

## Your repo so far
<!-- bite: a162f7ff-2c31-4c86-a058-ddef4f7eed5f -->

```text
mama-put-menu/                  on GitHub, v1.0.0
├── .githooks/
│   ├── commit-msg              NEW: Conventional Commits or no commit
│   └── pre-commit              NEW: runs check-prices.sh
├── .github/workflows/check-prices.yml
├── CHANGELOG.md
├── check-prices.sh
├── CONTRIBUTING.md
├── menu.md
├── prices.csv
└── README.md
```

That's the finished project: a public repository with a protected `main`, a required check, hooks, signed commits and a signed `v1.0.0` release.

---

## Check your understanding
<!-- bite: c85ecc45-5cbb-49cf-ac5b-c2afed70f502 -->

Try each one before you open the answer.

1. <!-- q: open id="fd3e056e" -->
   Anyone can set `user.name` and `user.email` to your name and email. What does signing a commit add, and how does GitHub show it?

   <details><summary>Answer</summary>

   A signature made with your private GPG or SSH key, which only you hold. GitHub checks it against the public key you uploaded and marks the commit as Verified. An unsigned commit with your email proves nothing about who made it.

   </details>

2. <!-- q: mcq id="8b3d1e64" -->
   Which setting makes Git sign every commit without typing `-S` each time?

   - [ ] `tag.gpgsign true`
   - [x] `commit.gpgsign true`
   - [ ] `gpg.format ssh`
   - [ ] `user.signingkey`

   <details><summary>Answer</summary>

   `commit.gpgsign true`. `tag.gpgsign` does the same for tags, `gpg.format ssh` says to sign with an SSH key instead of GPG, and `user.signingkey` says which key.

   </details>

3. <!-- q: exact id="e5a07c2b" answer="git tag -s v1.0.0" accept="git tag -s v1.0.0 -m|git tag -s" -->
   You want a signed annotated tag `v1.0.0` on the current commit. Which command makes it (leave out the message)?

   <details><summary>Answer</summary>

   `git tag -s v1.0.0`. `-s` makes an annotated tag and signs it with your signing key; add `-m "..."` for the message.

   </details>

4. <!-- q: mcq id="37c9f0a8" -->
   `git log --show-signature -1` prints `Good "git" signature for you@example.com with ED25519 key`. What does that tell you?

   - [ ] The commit message follows Conventional Commits
   - [x] The commit was signed with the SSH key that the allowed signers file links to that email
   - [ ] The commit has been pushed to GitHub
   - [ ] The pre-commit hook passed

   <details><summary>Answer</summary>

   The signature checks out: it was made with the private half of the ED25519 key that `~/.ssh/allowed_signers` lists for that email. It says nothing about hooks or pushing.

   </details>

## Before moving on
<!-- bite: 3fc17249-348f-49d3-ae65-58ddb07635d2 -->

Signing proves a commit or tag came from your key, and GitHub shows it as Verified. Together with part 1's hooks, mistakes are caught before a commit and the commits that remain carry proof of who made them.

**Next:** you've finished the course, and the menu is a real repository on GitHub. Put the link in your notes, then use the same habits on your next project from its first commit. If you'd like to see Git from the inside, build it: [[build-your-own-shit/02-your-own-git|Build Your Own Git]]. When something goes wrong later, start at [[git/git-troubleshooting|Git troubleshooting]].

## Related
<!-- bite: 68374b40-01d5-4846-a53c-3ed4fa9799e8 -->

- [[git/27-hooks-and-signing-1|Hooks and Signing 1]] — hooks, the checks that run as you commit
- [[cybersecurity/05-cryptography/05-digital-signatures-and-pki|Digital Signatures and PKI]] — what a GPG signature actually proves
- [[git/15-tags-and-versioning-1|Tags and Versioning 1]] — annotated tags, which `git tag -s` signs
- [[git/index|Git course map]]

## About this lesson
<!-- bite: 34634177-f915-4963-b806-72826a20edc2 -->

**Level:** Advanced. **Covers:** Proving commits and tags are yours with GPG or SSH signatures, and the signed 1.0.0 release. Part 2 of 2 on hooks and signing. **Position:** Lesson 28 of 28, the last step of the practice repository. Needs GitHub, `gh` and an SSH key.
