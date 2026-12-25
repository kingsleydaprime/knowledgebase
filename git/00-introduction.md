---
id: c1a3545c-8820-43ad-b78e-7e1a904e7f23
---

# Introduction to Git

**Git is a tool that keeps the full history of your code, so you can see every change ever made and go back to any earlier version.**

## Before you start
<!-- bite: b2e044e7-39be-4a71-a495-8571a5df2c0c -->

Nothing from this subject is assumed. You need a small project of your own to practise on as the lessons go, and the lessons use a plain text menu project so you are learning Git and not a programming language at the same time. [[programming-fundamentals/index|Programming Fundamentals]] is a useful companion if the project you practise on is code you wrote yourself.

The first lesson installs Git and sets it up, so you need nothing installed yet.

By the end of this lesson you can:

- say what Git is for, in your own words;
- name the groups of the route in order;
- say which lesson comes first and which lesson teaches setup;
- know the one rule that comes before anything else: never rewrite history that someone else may already have downloaded.

## What Git is
<!-- bite: 5d939ed5-3ca2-4d09-ac0d-9916a2ad3a23 -->

Each save is a snapshot of all your files at that moment, and Git remembers what every file looked like then, who changed it and why.

Git is a version control tool: it stores snapshots called commits, remembers the line of snapshots that leads to the present, and lets several people work on the same code at the same time and combine their work safely. Without it, people end up with folders of final versions that multiply and confuse. With it, every change has a place in one history, and almost any mistake made on your own computer can be undone.

Most people only ever learn a few favourite operations and panic at the rest. This subject explains what Git is actually doing underneath, because once you can picture snapshots, labels and combined lines of work, the confusing parts stop being confusing. The lessons work through one small practice project, a food stall menu kept as plain text, so every idea is done on something real.

## Think of it like this
<!-- bite: 1ab7aec2-5986-4c78-aca8-866e471b7038 -->

Think of a dated photo album of one folder on a shelf. Every time you save work, Git takes a fresh photograph of the whole folder, labels it with who changed what and why, and shelves it in order. To see an earlier state, you open the earlier photograph. To try a risky idea, you start a second album from the same photograph and compare the two later.

**Where the analogy stops working:** photographs cannot merge. Two people can change the same page in two albums, and Git must help you combine both versions and read the clashes honestly. That combining, and knowing when it is safe, is most of what this subject teaches after the basics.

## The key ideas, before you start
<!-- bite: 3826ed6d-c63d-4a1e-b1c5-0807628916bb -->

Five ideas carry the whole subject. You don't need to remember them yet; each one gets its own lesson.

1. **A commit is a snapshot.** Each save records every file as it was, plus who saved it and why, not just the lines that changed.
2. **A file lives in three places.** Your folder, the staging area (what goes into the next commit), and the last commit. Most commands move a file between them.
3. **A branch is a label pointing at a commit.** Making one is instant, so you try ideas on a branch and leave `main` safe.
4. **Combining work is merging or rebasing.** Two lines of work join back together, and when both changed the same line, you decide what stays.
5. **Almost nothing is lost.** Git keeps old commits around for weeks, so most mistakes on your own computer can be undone. The exception: never rewrite history someone else has already downloaded.

## What you'll learn in this subject
<!-- bite: 027743c3-5002-4a2e-a8d5-be22fdbd00ba -->

Read in order: installing and setting up Git comes first, then you use it straight away on the project. How Git works inside comes after Branching, once you have commits and branches of your own to look at. The route falls into these groups:

- **The Basics**: **Installing and Setting Up Git**, **Your First Commits**, **The Three Trees**, **Branching** and **How Git Actually Works**.
- **Combining Work**: **Merging**, **Rebasing**, **Merge vs Rebase** and **Remotes and Collaboration**.
- **Looking Back and Fixing Mistakes**: **Investigating History**, **Undoing Things** and **Tags and Versioning**.
- **Working with a Team**: **Conventions and Hygiene**, **Branching Strategies**, **GitHub as a Platform, and Git in CI** and **The GitHub CLI**.
- **Occasional Tools**: **Power Tools** and **Hooks and Signing**.

By the end you will be able to save snapshots with messages people can read, work on a separate line without breaking the main code, combine work with other people, find who changed a line and why, and undo almost any mistake.

## Check your understanding
<!-- bite: c28c0744-ce18-47aa-a4dd-ada1179037f4 -->

Try each one before you open the answer.

1. <!-- q: mcq id="6e6af89f" -->
   What is a commit, in this subject?
   - [x] A snapshot of every file at that moment, which Git stores and points back to
   - [ ] A list of only the lines that changed, with nothing else remembered
   - [ ] A copy of the whole project sent to a website

   <details><summary>Answer</summary>

   A commit is a snapshot of every file. Git works out the differences when you ask for them, which is why undoing and branching can be so fast.

   </details>

2. <!-- q: gap id="bc9fefbb" answers="commit" -->
   A branch is just a label pointing at a ___, so making one is instant and costs almost nothing.

   <details><summary>Answer</summary>

   Commit. Because a branch is only a label, you can make separate lines of work freely and abandon one that does not work out.

   </details>

3. <!-- q: open id="9b5b623d" -->
   In your own words, in what order do the first two lessons come, and what does each one do?

   <details><summary>Answer</summary>

   Model answer: [[git/01-installing-and-setting-up-git-1|lesson 01]]–[[git/02-installing-and-setting-up-git-2|lesson 02]], Installing and Setting Up Git, install Git, tells it who you are and makes the empty project repository. [[git/03-your-first-commits|Lesson 03]], Your First Commits, saves the menu into it with `git add` and `git commit` and reads the history back. The look inside `.git` waits until [[git/06-how-git-works|lesson 06]], after you have commits and branches to look at.

   </details>

## Before moving on
<!-- bite: 9455580e-7781-47bc-8850-c12737f6457b -->

**Done when** you can summarise Git in your own words: snapshots and history, the groups of the route in order, and why you use Git before looking inside it.

**Next:** [[git/01-installing-and-setting-up-git-1|Installing and Setting Up Git 1]] is the first lesson: getting Git onto your computer and ready to use.

## Related
<!-- bite: 98209db3-78fb-4316-ae69-39588e9a606f -->

- [[git/index|Git & Version Control]] — the subject index, with the full reading order.
- [[git/01-installing-and-setting-up-git-1|Installing and Setting Up Git 1]] — the first lesson after this introduction.

## About this lesson
<!-- bite: b9ff09b3-5ab6-4140-aeef-975cb90b5823 -->

**Level:** beginner. **Covers:** what Git is for, the route groups, and the order of the first two lessons. **Sources:** the [[git/index|subject index]] for the definition, route and practice project, and [[git/01-installing-and-setting-up-git-1|Installing and Setting Up Git 1]] for the opening lesson it hands you to.
