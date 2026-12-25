# Git — Projects

*The course's own practice project, `mama-put-menu`, runs through every lesson, and most of the exercises below are now Steps inside those lessons, so you do them on the way through. The lesson is named beside each one. The reps are unusual here: **many are recoveries from disasters you cause on purpose**, in a throwaway repo, so the real one is never the first time.*

Difficulty: 🟢 starter (hours–days) · 🟡 intermediate (a week or two) · 🔴 ambitious / portfolio-grade. ⭐ = highest signal.

## The ladder

- 🟢 ⭐ **The disaster drill** — in a scratch repo, cause and then recover from each of: a bad `reset --hard`, a force-push over a colleague's work, a commit on the wrong branch, a deleted branch, a botched rebase, a lost stash. **Done when:** you've recovered all six using `reflog`, and it took under a minute each. **Do this once and you stop being afraid of git**, which is worth more than any other rep here. **Now [[git/13-undoing-things-1|lesson 13]]–[[git/14-undoing-things-2|lesson 14]]'s Steps**, with `git/data/make-drill.sh` setting up the repo. See also [[git/git-troubleshooting|troubleshooting]].

- 🟢 **Inspect the object store by hand** — `git cat-file -p` your way from a commit to a tree to a blob. **Done when:** you've walked a commit to file contents without any porcelain command. **Now [[git/06-how-git-works|lesson 06]], Steps 1–3.**

- 🟢 **Rewrite a messy branch** — take a branch with 15 "wip" commits and interactive-rebase it into 4 meaningful ones. **Done when:** each commit builds and does one thing. **Now [[git/08-rebasing|lesson 08]], Steps 2–5**, with `git/data/make-messy-branch.sh` (15 commits into 4).

- 🟡 **Bisect a real bug** — introduce a subtle bug 30 commits back in a project, then find it with `git bisect run` and a test script. **Done when:** bisect finds it automatically. **Now [[git/12-investigating-history-2|lesson 12]], Steps 1–3**, with `git/data/make-bisect.sh`. For the full version, do it again on one of your own projects.

- 🟡 **Write hooks that earn their keep** — a pre-commit hook that formats and lints, and a commit-msg hook enforcing Conventional Commits. **Done when:** they run on your real projects and you haven't disabled them after a week. **Now [[git/27-hooks-and-signing-1|lesson 27]], Steps 1–2**, on `mama-put-menu`; then copy them to your real projects.

- 🟡 **Run a proper PR workflow on yourself** — branch protection, required checks, a real review pass on your own PR a day later. **Done when:** you've rejected your own PR for a good reason. **Now [[git/17-conventions-and-hygiene-1|lesson 17]]–[[git/22-github-and-ci-2|lesson 22]]**; the self-review is yours to add. See also [[concepts/01-best-practices/index|code review]].

- 🔴 ⭐ **Build your own git** — the guide: [[build-your-own-shit/02-your-own-git|02-your-own-git]]. **Done when:** real `git log` reads a repository your program created.

## If you only do one

**The disaster drill.** An hour, and it permanently removes the low-grade fear that makes people avoid rebase, avoid history rewriting, and commit `-m "stuff"` to main.

## Related
- [[git/index|the git course]] · [[git/git-reference|command reference]]
- [[build-your-own-shit/02-your-own-git|build your own git]]
- [[project-ideas|Project Ideas]] — the vault-wide index
