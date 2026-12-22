# Git & Version Control

## What Git is

**Git is a tool that keeps the full history of your code, so you can see every change ever made and go back to any earlier version.**

Without it, people end up with folders like `project-final`, `project-final-2` and `project-final-REALLY`. Git replaces all of that. Every time you save a snapshot (called a **commit**), Git remembers exactly what every file looked like at that moment, who changed it and why. It also lets several people work on the same code at the same time and combine their work safely. Almost every software team in the world uses it, and GitHub is the most popular website for sharing code stored with Git.

Most people only learn three commands: `add`, `commit` and `push`. This course explains what Git is actually doing underneath, because once you can picture that, the confusing parts of Git stop being confusing.

## What you'll be able to do

By the end you will be able to:
- save snapshots of your work and write messages that explain them;
- work on a new idea in a separate **branch** without breaking the main code;
- combine your work with other people's, and sort out the clashes when two people changed the same lines;
- find out who changed a line, when, and why;
- undo almost any mistake, including ones that look permanent;
- work the way real teams do: pull requests, code review and automatic checks on GitHub.

## The practice project

You don't just read this course; you do it in one repository of your own, **`mama-put-menu`**: the menu and price list of Mama Put, a small food stall, kept as plain text in `~/git-practice`. Lesson 02 makes the empty repository, lesson 03 its first commit, and every lesson after it does something real to it: branches for new dishes, a conflict over the jollof price, a shared copy and a second laptop (Ada's), a script that checks prices, tags, a GitHub repository with a required check, hooks and signed commits. Each lesson opens with **Where we stopped**, works through numbered **Steps** that end in **Done when**, and shows **Your repo so far**.

By the end you'll have a public GitHub repository with a protected `main` branch, a check that runs on every pull request, hooks that stop bad commits on your laptop, and a signed `v1.0.0` release.

Some situations are slow to set up by hand, so four scripts in [[git/data/README|git/data]] build them for you to break and fix again: a merge conflict, a branch of fifteen "wip" commits, thirty commits hiding one bug, and a team to force-push over. Lessons 13–14's disaster drill uses the last one.

## Where to start

The notes build on each other, so read them in order. Notes 01–14 are Git on your own computer; 15–24 are Git with a team; 25–28 are tools you'll only need now and then.

**One rule to know before anything else:** never rewrite history that someone else may already have downloaded. Almost every other mistake in Git can be undone, but that one breaks other people's copies and you can't fix it for them.

### The basics

0. [[git/00-introduction|Introduction]]: what Git is and what you will be learning in this subject.
1. [[git/01-installing-and-setting-up-git-1|Installing and Setting Up Git 1: Install, Identity and Config Levels]]: installing Git, telling it who you are, and where its settings live.
2. [[git/02-installing-and-setting-up-git-2|Installing and Setting Up Git 2: The Config File and Your First Repository]]: the full settings file, and making the empty project repository.
3. [[git/03-your-first-commits|Your First Commits]]: saving the menu with `git add` and `git commit`, reading the history, and keeping clutter out with `.gitignore`.
4. [[git/04-the-three-trees|The Three Trees]]: the three places your files live (your folder, the staging area, and the last commit), and how files move between them.
5. [[git/05-branching|Branching]]: making a separate line of work, switching between branches, and getting unstuck.
6. [[git/06-how-git-works|How Git Actually Works]]: what your commits and branches look like inside the hidden `.git` folder, once you've made some. It makes merging, rebasing and undoing easier to follow.

### Combining work

7. [[git/07-merging|Merging]]: joining two branches back together, and fixing the clashes when both changed the same lines.
8. [[git/08-rebasing|Rebasing]]: another way to combine branches, by moving your commits on top of someone else's. Also tidying up your commits before sharing them.
9. [[git/09-merge-vs-rebase|Merge vs Rebase]]: when to use which, with a simple decision chart.
10. [[git/10-remotes-and-collaboration|Remotes and Collaboration]]: sending your work to GitHub and getting other people's work back.

### Looking back and fixing mistakes

11. [[git/11-investigating-history-1|Investigating History 1: Log, Diff and Blame]]: searching the history, seeing what changed, and finding who wrote a line.
12. [[git/12-investigating-history-2|Investigating History 2: Finding the Bad Commit with Bisect]]: tracking down which commit broke something, by halving the search.
13. [[git/13-undoing-things-1|Undoing Things 1: Reset, Revert and Restore]]: the different ways to undo, and which one you want. Starts with a decision chart, because this is where most Git panic happens.
14. [[git/14-undoing-things-2|Undoing Things 2: The Reflog, Stashing and Recovery]]: getting back commits, branches and stashes that look lost, in a drill where you break things on purpose.
15. [[git/15-tags-and-versioning-1|Tags and Versioning 1: Annotated Tags and git describe]]: marking a commit as a release, like "version 1.2.0".
16. [[git/16-tags-and-versioning-2|Tags and Versioning 2: Semantic Versions and Changelogs]]: what the three numbers mean, and writing a changelog between two releases.

### Working with a team

17. [[git/17-conventions-and-hygiene-1|Conventions and Hygiene 1: Commit Messages]]: writing commit messages people and tools can read.
18. [[git/18-conventions-and-hygiene-2|Conventions and Hygiene 2: Keeping a Repository Clean and Safe]]: tidy commits and branches, safe force pushes, and keeping secrets out.
19. [[git/19-branching-strategies-1|Branching Strategies 1: GitHub Flow, Forks and Branch Names]]: the simple way most teams organise their branches, contributing through a fork, and naming branches.
20. [[git/20-branching-strategies-2|Branching Strategies 2: GitFlow, Trunk-Based and Choosing]]: the strategies for scheduled releases and for shipping many times a day, and choosing between them.
21. [[git/21-github-and-ci-1|GitHub and CI 1: Branch Rules, Reviews and a First Check]]: putting the project on GitHub, the rules you can put on the main branch, code owners, pull requests, and a check that runs on every change.
22. [[git/22-github-and-ci-2|GitHub and CI 2: Git in the Pipeline, and Protecting Main]]: what Git looks like inside an automatic check, and making the main branch refuse a change that fails it.
23. [[git/23-the-github-cli-1|The GitHub CLI 1: Set-up and Pull Requests]]: doing the pull requests from notes 21–22 from the terminal instead of the website.
24. [[git/24-the-github-cli-2|The GitHub CLI 2: Issues, Releases and the API]]: issues, CI runs, releases and anything else GitHub does, from the terminal.

### Occasional tools

25. [[git/25-power-tools-1|Power Tools 1: Worktrees and Cherry-Pick]]: several branches checked out at once, and copying single commits between branches.
26. [[git/26-power-tools-2|Power Tools 2: Patches and Submodules]]: sending a commit as a file, and a project inside a project.
27. [[git/27-hooks-and-signing-1|Hooks and Signing 1: Hooks]]: running checks automatically before each commit.
28. [[git/28-hooks-and-signing-2|Hooks and Signing 2: Signing Commits and Tags]]: proving a commit really came from you, and the signed 1.0.0 release.

## For quick lookup

- [[git/git-reference|Git command reference]]: the commands, grouped by what you're trying to do. For looking things up, not reading through.
- [[git/git-troubleshooting|Git troubleshooting]]: fixes for when something has gone wrong, such as "I committed to the wrong branch" or "I committed my passwords file". Written for the moment you're panicking.

## Practice

- The practice project runs through every lesson (above). [[git/projects|Projects]] lists the bigger exercises it includes, and which lesson each is in.
- The best practice is real use. Type every Git command yourself in your own projects instead of letting a tool do it for you. The Gees Arise and SocioBoom logs show what that looked like on real projects, mistakes included.

## Key ideas to remember

1. **A commit is a snapshot of every file, not a list of changes.** Git works out the changes when you ask for them. → [[git/03-your-first-commits|03]], [[git/06-how-git-works|06]]
2. **A branch is just a label pointing at a commit.** Making one is instant and costs nothing, so make them freely. → [[git/05-branching|05]]
3. **Most "lost" work isn't lost.** Git keeps a log of where you've been for about 30 days, so you can usually get commits back. → [[git/14-undoing-things-2|14]]
4. **Never rewrite history others have downloaded.** Rebase your own unshared work freely; merge shared work. → [[git/09-merge-vs-rebase|09]]
5. **Fix a merge clash by reading both sides,** not by picking one and hoping. → [[git/07-merging|07]]

## Related

- [[programming-fundamentals/index|Programming Fundamentals]]: start Git on your first project, not your fifth.
- [[software-engineering/index|Software Engineering]]: how teams work together around code.
- [[devops/index|DevOps]]: what happens to your code after it leaves Git: testing, building and shipping it.

---

## About this course

- **Size:** 28 lessons after the introduction, plus a command reference and a troubleshooting guide. Split in August 2026 out of one very long reference file; made hands-on in December 2026, with the `mama-put-menu` practice repository running through every lesson and four scenario scripts in `git/data/`.
- **Checked:** every lesson's steps and the scenario scripts were run on Git 2.56.1, the GitHub lessons against a real GitHub repository with gh 2.96.0; outputs match apart from hashes and dates.
- **Not covered yet:** how Git compresses and maintains its storage; tools for very large repositories (sparse checkout, partial clone, rewriting a repository's history with `git filter-repo`); GitLab and Bitbucket, which are only mentioned in passing.
