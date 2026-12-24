---
id: 03d7ee52-6a67-4bd4-aa62-1bdf3b852794
kind: interview-bank
---

# Concepts Interview Questions: Patterns, Code Quality and Review

**This round tests whether you can work in a codebase with other people, and it is marked on judgement, not recall.**

## Patterns and principles

It shows up as a design-patterns question, a code-review exercise, or "how would you refactor this".

### A design pattern you've used
<!-- q: interview id="d3c874b1" level="intermediate" hot="2" -->

Name a design pattern you've used, and tell me why you used it.

<details><summary>Strong answer</summary>

**Strong answer covers:**

- A specific problem from your own work, not a textbook definition; the pattern's name is the least interesting part.
- The alternative you rejected and why, for example a `switch` on the provider name that you'd have to find and edit in four places for every new provider.
- What the pattern bought you, such as "adding a payment provider is now a new file, not an edit to checkout".
- That you know the common ones by the problem they solve: Strategy swaps an algorithm, Adapter hides an awkward interface, Observer notifies many listeners, Decorator adds behaviour without subclassing, Repository keeps storage out of business logic.

**Follow-up:** Have you ever removed a pattern? Why?

**Detail worth adding:** The strongest answers include one: an interface with a single implementation, or a factory that only ever built one thing, removed because the indirection cost every reader something and the variation never came. Patterns are vocabulary, not a goal; adding them speculatively is how you get `AbstractRequestHandlerFactoryBean`.

**Revise:** [[concepts/02-design-patterns/03-behavioral-patterns/index|Behavioral Patterns]], [[concepts/02-design-patterns/02-structural-patterns/index|Structural Patterns]].

</details>

### What's wrong with a Singleton
<!-- q: interview id="f4fc342e" level="intermediate" hot="2" -->

What's wrong with the Singleton pattern?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- It's global mutable state with a nicer name.
- Tests can't swap it out, and its state leaks from one test into the next, so tests pass or fail depending on their order.
- A class that reaches for a singleton has a dependency its signature doesn't show, so you can't tell what it needs by reading it.
- Shared mutable state across threads needs locking, and its start-up and shut-down order is out of your control.
- The fix: make one instance and inject it, which gives you "only one" *and* the ability to substitute it.

**Follow-up:** Is a Singleton ever defensible?

**Detail worth adding:** For something truly process-wide and stateless or nearly so: a logger, or a connection pool. Even then, create it once at start-up and pass it in rather than letting code reach for it. "There should be one" and "anyone can grab it from anywhere" are different demands, and the Singleton pattern wrongly ties them together.

**Revise:** [[concepts/02-design-patterns/01-creational-patterns/index|Creational Patterns]].

</details>

### SOLID, with an opinion
<!-- q: interview id="3cf9fe15" level="intermediate" hot="2" -->

Which SOLID principle do you use most, and which one is overrated?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- An opinion, not five definitions, because reciting them is what everyone does and scores nothing.
- Single Responsibility, read as "one reason to change", is the one that prevents the 2,000-line service.
- Dependency Inversion is what makes code testable: depend on an interface you can swap.
- Open/Closed is the one to argue with: it dates from when recompiling and shipping was expensive; with tests and CI, editing a class is cheap, and speculative extension points add indirection for changes that never come.
- Liskov matters, and breaking it usually means inheritance that shouldn't exist (the square-and-rectangle case is really an argument for composition).

**Follow-up:** Does SOLID still apply in a functional or data-oriented codebase?

**Detail worth adding:** The goals carry over (small pieces, explicit dependencies, parts you can swap), but the five rules are shaped for classes and don't map one to one. Saying they're rules of thumb, not laws, is the senior answer.

**Revise:** [[concepts/01-best-practices/07-solid-principles/index|SOLID Principles]], [[concepts/01-best-practices/06-coupling-and-cohesion/index|Coupling and Cohesion]].

</details>

### Duplication or abstraction
<!-- q: interview id="e420210c" level="advanced" hot="1" -->

When is duplication better than abstraction?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- More often than DRY's reputation suggests.
- The failure is abstracting two things that *look* alike but are different ideas; when they drift apart you get a shared function with a boolean flag, then two, then a config object.
- The rule of three: wait for a third copy before extracting, because two examples don't show a pattern.
- Ask whether the two would always change together for the same reason; if not, they're two ideas that happen to look the same today.
- "Duplication is far cheaper than the wrong abstraction" (Sandi Metz), partly because undoing an abstraction is harder than making one once callers pile up.

**Follow-up:** So what is DRY actually about?

**Detail worth adding:** Knowledge, not characters: "every piece of knowledge should have a single authoritative representation". Two identical validation functions that encode *different* business rules, which happen to agree today, are not a DRY violation, and merging them couples rules that will change separately.

**Revise:** [[concepts/01-best-practices/06-coupling-and-cohesion/index|Coupling and Cohesion]], [[concepts/01-best-practices/02-habits-that-make-change-easier|Habits That Make Change Easier]].

</details>

## Code quality and review

### Reviewing a pull request
<!-- q: interview id="3c3b7d21" level="intermediate" hot="2" -->

Here's a pull request. What do you comment on, and in what order?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- First, does it do the right thing? Read the description and the tests before the diff, because a well-built wrong feature is the most expensive outcome.
- Then correctness: edge cases, error paths, concurrency, and the empty, zero and null cases.
- Then security: injection, authorization on any new endpoint, secrets, unchecked input.
- Then the tests: do they assert anything, and would they fail if the code were wrong?
- Readability and naming last, and leave style to a formatter, not to you.
- Mark blocking comments apart from preferences ("nit:"), ask instead of ordering, and praise something specific.

**Follow-up:** What does a team lose when PRs sit unreviewed for two days?

**Detail worth adding:** More than most review comments save. The author has moved on and must reload the context, the branch drifts from main and picks up conflicts, and people start batching work into bigger PRs to avoid the wait, which then get reviewed worse. Mentioning review *latency* unprompted is a strong signal.

**Revise:** [[concepts/01-best-practices/04-pr-structure|PR Structure]].

</details>

### Good tests and testing theatre
<!-- q: interview id="bdb4b8c4" level="intermediate" hot="1" -->

What makes a good test, and what is testing theatre?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- A good test fails when behaviour breaks and passes otherwise, which sounds obvious and rules out most bad tests.
- Theatre: tests with no meaningful assertion, which run code, prove nothing and inflate coverage.
- Theatre: testing the framework (that the ORM saves, that `useState` updates) instead of your code.
- Theatre: mocking everything, so the test checks your assumptions, not the system; and tests that restate the implementation, so they break on every refactor.
- Coverage measures what ran, not what was checked, so it's a poor target.

**Follow-up:** How do you judge whether a test suite is actually good?

**Detail worth adding:** Ask whether it would survive an internal rewrite that kept the behaviour the same. The point of tests is to let you change code safely; a suite that has to be rewritten with every refactor is a cost, not a safety net. Mocks belong only at real boundaries: the network, time, randomness and paid APIs.

**Revise:** [[concepts/01-best-practices/03-testing-fundamentals/index|Testing Fundamentals]].

</details>

### Refactoring code you don't understand
<!-- q: interview id="61b510e1" level="intermediate" hot="1" -->

How do you approach refactoring a codebase you don't understand?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- Get it under test first: characterisation tests record what it does today, right or wrong, as a safety net.
- Take small, reversible steps, each one shippable; a three-week refactor branch is a rewrite with worse odds.
- Find the seams, the natural boundaries where you can put an interface without touching everything.
- Never mix refactoring with behaviour change: a reviewer can check "nothing changed" or "the new behaviour is right", not both at once.
- Use the editor's automated renames and extractions, which are safer than hand edits.

**Follow-up:** How do you justify refactoring time to your team?

**Detail worth adding:** Tie it to a change you're about to make: "make the change easy, then make the easy change". Refactoring with no feature behind it is hard to defend against everything else on the backlog, and saying so honestly shows judgement.

**Revise:** [[concepts/01-best-practices/02-habits-that-make-change-easier|Habits That Make Change Easier]], [[concepts/01-best-practices/01-clean-code/index|Clean Code]].

</details>

## Related
<!-- bite: 6d8a4140-48bb-40dc-afc9-a9658a7ba31f -->
- [[concepts/interview/01-apis-auth-and-practices|APIs, auth and practices]]
- [[concepts/02-design-patterns/index|Design patterns]] · [[concepts/01-best-practices/index|Best practices]]
- [[software-engineering/index|Software engineering]]: what the profession is
- [[backend/interview/index|Backend interview prep]]
