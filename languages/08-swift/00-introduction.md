---
id: 59bd071e-0531-45b1-91ec-43bce405274d
---

# Introduction to Swift

**Swift is Apple's programming language for building apps for the iPhone, iPad and Mac.**

## Before you start
<!-- bite: 0096b484-1542-4158-97f2-b908a72af6a8 -->

You should already be comfortable with the basic programming ideas that every language shares, such as variables, choices, loops and functions. [[programming-fundamentals/index|Programming Fundamentals]] covers those ideas if they still feel shaky.

By the end of this lesson you can:

- say what Swift is for, and say plainly where it is not the natural choice outside Apple platforms;
- name the route through this subject, from the first three lessons that set up the language model to the later lessons on language features, running several things at once, testing and working with older code;
- say what to have ready before [[languages/08-swift/01-installing-and-setting-up-swift|lesson 01]] sets up the tools, and what you will have built by the end.

## What Swift is
<!-- bite: 2010edd4-3f9d-4d66-b504-ae6b74bea8e6 -->

This short introduction says what it is for, where this subject goes next, and what to have in mind before the first lesson gets practical.

Swift is Apple's replacement for Objective-C and was opened for use beyond Apple in 2015. In this subject the important point is simpler: it is a modern, type-checked compiled language made first for building iPhone, iPad and Mac apps, with related Apple platforms following the same tools and habits.

Its design goal is safe by default, quick and expressive: safe by making unsafety explicit. A possibly missing value is described as possibly missing, and copied values are the default while shared objects remain available when sharing is really meant. Deliberate ways outside the safer path stand out rather than blending into ordinary code.

The honest limit matters as much as the praise. Swift is a strong language tied in practice to one company's platforms. Learn it to build for Apple platforms; as a general-purpose language its ecosystem is centred elsewhere and server use is niche.

## Think of it like this
<!-- bite: ac262506-fc09-4feb-b5ad-a99818e93c25 -->

Think of Swift as a well-run workshop for making Apple apps. Every tool has a labelled place, a box that might be empty must say so on the label, and anything risky has to be picked up deliberately where everyone can see it. That is the feeling the language is aiming for: the common accidents are made harder to have by mistake.

Where the analogy stops working is that a real workshop depends on people remembering habits every time. Swift checks many habits automatically, so the checking does not get tired. It still cannot make your app well designed; it can only stop familiar mistakes.

## The key ideas, before you start
<!-- bite: d8f8a28f-cfd7-436d-9948-f85faa064b44 -->

Five ideas carry the whole subject. You don't need to remember them yet; each one gets its own lesson, named in brackets.

1. **A missing value is an optional.** You must unwrap it before use, so a forgotten check is caught before the app runs ([[languages/08-swift/02-values-references-and-optionals|lesson 02]]).
2. **Structs are copied, classes are shared.** Most Swift types are structs, so changing one copy never surprises another part of the app ([[languages/08-swift/02-values-references-and-optionals|lesson 02]] and [[languages/08-swift/08-structs-classes-and-initialisation|lesson 08]]).
3. **ARC counts references.** An object is freed when nothing points to it, and two objects pointing at each other must be broken apart by hand ([[languages/08-swift/03-memory-and-arc|lesson 03]]).
4. **Protocols describe abilities.** A type promises what it can do, and generic code works with any type that keeps the promise ([[languages/08-swift/04-protocols-and-generics|lesson 04]]).
5. **Actors protect shared data.** Only one task at a time can touch an actor's data, so concurrent code stays safe ([[languages/08-swift/10-concurrency-and-actors|lesson 10]]).

## What you'll learn in this subject
<!-- bite: c2ebf6bd-a7aa-4ff6-841f-439c1d73c0d8 -->

This subject has twelve lessons. Read the first three in order, because they set up the mental model that the feature lessons rely on. Lessons four to nine cover the main language features. Lessons ten to twelve turn to running several things at once, testing and tools, and working with older Apple and C code.

1. Installing Swift, running a first file and a first package, and which jobs need a Mac.
2. Values, references and missing values, the two ideas that define Swift.
3. How memory is managed, including the shared-object trap that the safer defaults do not remove.
4. Protocols and generics for shared behaviour without a large base class.
5. Enums and matching patterns, so possible states are listed and handled deliberately.
6. Handling errors, including where a shortcut hides a failure you need to see.
7. Closures and collections, and why text is not a simple character list.
8. Structs, classes and starting values, including what screen-state tools hold.
9. Turning data into a portable text form and back, with care for dates and unexpected values.
10. Running several things at once safely, where newer Swift treats some races as preparation failures.
11. Testing and everyday Apple project tools.
12. Working with older Apple and C code, and where Swift's costs appear.

Then a three-part capstone, [[languages/08-swift/13-capstone-1-logwatch-swift-parse-and-aggregate|Capstone 1]], [[languages/08-swift/14-capstone-2-logwatch-swift-fetch-and-report|2]] and [[languages/08-swift/15-capstone-3-logwatch-swift-testing-and-pricing|3]], where you build `logwatch-swift`, a tool that reads log lines, totals them, fetches what it needs and writes a tested report; and an [[languages/08-swift/interview/index|interview bank]] for when you can build and want to explain it under questions.

By the end you should be able to read ordinary Swift app code with the right questions in mind: is this shared or copied, is this value possibly missing, and has the risky part been made visible?

**Have ready for [[languages/08-swift/01-installing-and-setting-up-swift|lesson 01]]:** any computer (macOS, Linux or Windows), a terminal you can open, and about half an hour. A Mac matters only if you want iPhone apps; these lessons run anywhere Swift installs.

## Check your understanding
<!-- bite: 98b59819-e917-4c57-8d2c-532bed2355d1 -->

Try each one before you open the answer.

1. <!-- q: mcq id="a2a9d97c" -->
   A developer wants the first-class language for a new iPhone app and wants the compiler to force missing values to be handled. Which choice fits this subject?

   - [x] Swift, because it is Apple's language for iPhone apps and treats a possibly missing value explicitly
   - [ ] Kotlin, because it is the recommended language for Android apps
   - [ ] Dart, because it is the language written in Flutter apps

   <details><summary>Answer</summary>

   Swift. It is made for Apple platforms, and possibly missing values are part of the type rather than a surprise found later.

   </details>

2. <!-- q: gap id="1ee05e87" answers="absence" -->
   Swift does not leave a possibly missing value to chance: ___ is part of the type, so code must deal with it deliberately.

   <details><summary>Answer</summary>

   Absence. That explicit handling is one of the language's defining ideas in this subject.

   </details>

3. <!-- q: open id="497b94cc" -->
   In your own words, why does this subject warn that Swift is a poor general-purpose choice outside Apple platforms, even while praising the language itself?

   <details><summary>Answer</summary>

   Model answer: Swift is well designed, but its tools, libraries and opportunities are centred on Apple platforms. Server and command-line use exists and is niche, so learning Swift mainly buys you Apple app development rather than a language that competes everywhere.

   </details>

## Before moving on
<!-- bite: 4204988d-dd74-40c1-8410-6b35a26e2e8b -->

Done when you can summarise, in your own words, what Swift is for, why missing values and copied values matter in it, and the order this subject follows from the language model through features to concurrency, testing and older code.

**Next:** [[languages/08-swift/01-installing-and-setting-up-swift|01 — Installing and Setting Up Swift]] — it installs Swift and your editor, runs your first file and package, and shows which jobs need a Mac.

## Related
<!-- bite: 39386b49-5a58-4c7e-8b71-9d62e2ceb798 -->

- [[languages/index|Languages]] — the course map for every language subject.
- [[languages/08-swift/01-installing-and-setting-up-swift|01 — Installing and Setting Up Swift]] — the next lesson: install Swift, set up the editor, run a first file.

## About this lesson
<!-- bite: 42786e5c-7931-47c6-8546-f14cd9842c4f -->

**Level:** Beginner. **Covers:** what Swift is for, the route through the twelve lessons, and what to have ready in mind before [[languages/08-swift/01-installing-and-setting-up-swift|lesson 01]]. **Sources:** the Swift subject index and lesson 01 in this subject.
