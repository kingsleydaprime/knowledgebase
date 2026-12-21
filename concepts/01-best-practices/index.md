# Best Practices

## What best practices are

**Best practices are the engineering habits that make code easy for a team to read, change and trust, whatever the language or framework.**

Code that runs is only the start. The habits here decide whether the next person, often you in six months, can change it without fear: clear names, small focused changes, tests that catch the right things, and modules that don't drag each other along.

## By the end you'll be able to

- write names, functions and comments that explain themselves;
- pick the right kind of test and the right test double for a job;
- open a pull request a reviewer can read in one sitting;
- measure coupling in your own code and find import cycles;
- apply the SOLID principles, and know when they're over-engineering;
- plan a data migration you can safely re-run.

## Lessons
1. [[concepts/01-best-practices/01-clean-code/index|01 — Clean Code]] — naming, function scope, DRY and its limits, comments (why not what), avoiding deep nesting
2. [[concepts/01-best-practices/02-habits-that-make-change-easier|02 — Habits That Make Change Easier]] — seven at-the-keyboard habits (guard clauses, intent-revealing names, anti-corruption boundaries, unrepresentable invalid states, decisions-vs-actions, useful errors, focused changes) under one idea: **make the next change easier**
3. [[concepts/01-best-practices/03-testing-fundamentals/index|03 — Testing Fundamentals]] — unit, integration and E2E and what each can't catch · **stub, fake, spy, mock** and which to reach for · flaky tests from the clock and from test order · TDD · running it all in CI. With a lab reproducing a month-end bug
4. [[04-pr-structure|04 — Pull Request Structure]] — keeping pull requests focused, writing them for the reviewer, what to include
5. [[05-documentation-practices|05 — Documentation Practices]] — READMEs, inline comments, API docs, ADRs, and keeping documentation from rotting
6. [[concepts/01-best-practices/06-coupling-and-cohesion/index|06 — Coupling and Cohesion]] — the kinds of coupling and cohesion, worst to best; **fan-in, fan-out and instability**, with a lab that measures them and finds import cycles in your own code
7. [[concepts/01-best-practices/07-solid-principles/index|07 — SOLID Principles]] — the five principles, what each one actually buys you, and when applying them is over-engineering
8. [[concepts/01-best-practices/08-data-migrations|08 — Data Migrations]] — the five phases, **idempotency as a property of (ID scheme, write verb)**, replace vs. patch, dry runs where the safe name is the short one, count reconciliation, and why repair scripts are planned for rather than apologised for

## About this subject

- **Level:** beginner to advanced. Lessons 01–04 are for beginners; data migrations (08) is the hardest.

## Related
- [[backend/index|backend concepts]]
- [[frontend/index|frontend concepts]]
- [[git/index|the git course]]
