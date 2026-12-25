---
id: 6829975f-baa9-407b-a6c2-98425eafacb0
---

# Introduction to Dart

**Dart is the programming language you write Flutter apps in, so one Dart codebase can become an Android app, an iPhone app and a website.**

## Before you start
<!-- bite: b00584ba-26e5-47b0-8671-cca6099d7c5a -->

You should already know the basic programming ideas that every language shares, such as variables, choices, loops and functions. [[programming-fundamentals/index|Programming Fundamentals]] covers those ideas if you need a refresher.

By the end of this lesson you can:

- say what Dart is for, mainly writing client apps with Flutter for phones and the web;
- name the route through this subject, from the two compilation modes and types through classes, background work, errors and project tools;
- say what you will write, which is small Dart programs and examples that later become Flutter app code, rather than a whole Flutter interface in this language subject;
- know what to have ready before [[languages/10-dart/01-installing-and-setting-up-dart|lesson 01]], which installs Dart and your editor.

## What Dart is
<!-- bite: cb5bbbf4-fed6-4671-a355-70f8b64b504b -->

This short introduction says what Dart is for, why it exists beside Flutter, and where this subject goes next.

Dart is Google's language for client applications, and in practice it is the language you learn in order to use Flutter. It is statically typed, cleans up memory automatically, and is organised around objects. If you already know Java, C# or TypeScript, the surface should feel familiar. This short subject therefore spends less time on what is unsurprising and more on what is different.

Dart's one clever decision is shipping both a JIT compiler and an AOT compiler from the same source. JIT is used while developing and buys Flutter's sub-second stateful hot reload, where the interface updates while keeping its current state. AOT is used for release and buys native performance without an interpreter warming up. Most languages pick one of those trades. Dart choosing both is what justifies the language here.

The honest scope note belongs in the introduction, not as a surprise later. Learning Dart means committing to Flutter. Dart on the server is niche, Dart for the web outside Flutter is legacy, and as a general-purpose language Dart has no strong argument against Kotlin, TypeScript or Go. That commitment can be a very reasonable one. Just make it knowingly.

## Think of it like this
<!-- bite: b2250a6b-395f-432c-a679-0751702d71dc -->

Think of one script used in two ways. During rehearsals, the actors can change a line and immediately see the scene with the change in it, without losing where everyone is standing. For the real performance, the same script is prepared in advance so the show runs smoothly from the first minute. Dart's whole reason for existing is offering that pair of experiences from the same source.

Where the analogy stops working is that Dart is not two languages and the prepared version is not just the rehearsal version read faster. The same Dart code is handled in two different ways at different moments, one friendly to quick change while you build and one friendly to a finished app. The script picture helps you remember why both ways matter. It does not explain how either way works.

## The key ideas, before you start
<!-- bite: b0371a0d-a1b1-4163-b9cc-fcc4e1bb43fd -->

Five ideas carry the whole subject. You don't need to remember them yet; each one gets its own lesson, named in brackets.

1. **Fast to try, fast to ship.** Dart runs your code at once while you develop, and compiles it ahead of time for the finished app ([[languages/10-dart/01-installing-and-setting-up-dart|lesson 01]]).
2. **Null safety is sound.** A value that may be missing is marked in its type, and the compiler makes you handle it ([[languages/10-dart/02-types-and-null-safety|lesson 02]]).
3. **Everything is an object.** Numbers, functions and collections all come from classes ([[languages/10-dart/03-classes-and-collections|lesson 03]]).
4. **Async work uses futures; parallel work uses isolates.** An isolate has its own memory and talks to others only by messages ([[languages/10-dart/04-async-and-isolates|lesson 04]]).
5. **Code generation writes the boring parts.** Tools generate repetitive code, such as turning JSON into classes, from what you declare ([[languages/10-dart/06-tooling-and-codegen|lesson 06]]).

## What you'll learn in this subject
<!-- bite: ad659b7c-4ed3-4fbd-84ab-31753a7f6443 -->

This subject has six lessons and a three-part capstone. It is shorter than the other language subjects on purpose, because Dart holds few surprises for anyone who knows a mainstream typed language. The lessons concentrate on the parts that affect Flutter work every day.

1. Installing Dart and your editor, running a first program, the two compilation modes that make hot reload possible, the package tools, and where Dart is weaker.
2. Types and missing-value safety with no platform-type hole, plus records, patterns and sealed classes.
3. Classes and collections, including habits that make interface trees readable and lazy collections that must be finished before use.
4. Background work on a single-threaded event loop, and separate isolates for heavy work that would otherwise freeze the interface.
5. Errors without much compiler help, so result types earn their place, and the three levels of Flutter testing.
6. Project tools and generated code, where a build step does repetitive work because macro support is missing.

Then a three-part capstone, [[languages/10-dart/07-capstone-1-logwatch-dart-parse-and-aggregate|Capstone 1]], [[languages/10-dart/08-capstone-2-logwatch-dart-fetch-and-report|2]] and [[languages/10-dart/09-capstone-3-logwatch-dart-testing-and-pricing|3]], where you build `logwatch-dart`, a tool that reads log lines, totals them, fetches what it needs and writes a tested report; and an [[languages/10-dart/interview/index|interview bank]] for when you can build and want to explain it under questions.

By the end you should be able to explain, in plain words, why a Flutter developer changes code and sees the screen update at once during development, yet ships a prepared app for real users.

**Have ready for [[languages/10-dart/01-installing-and-setting-up-dart|lesson 01]]:** a computer where you can install programs (Windows, macOS or Linux), a terminal you can open, and about half an hour. [[languages/10-dart/01-installing-and-setting-up-dart|Lesson 01]] installs the Dart SDK (or Flutter, which brings it) and VS Code; nothing needs installing before it.

## Check your understanding
<!-- bite: 6bc4fa3b-5eba-4d0f-b625-395ab79667b7 -->

Try each one before you open the answer.

1. <!-- q: mcq id="da9223aa" -->
   A developer wants one codebase for an Android and iPhone app with Flutter, and wants interface changes to appear quickly during development while keeping the current screen state. Which language choice fits this subject?

   - [x] Dart, because Flutter apps are written in Dart and its development mode supports stateful hot reload
   - [ ] Swift, because it is Apple's language for iPhone and Mac apps
   - [ ] Kotlin, because it is Google's recommended language for Android apps

   <details><summary>Answer</summary>

   Dart. It is the language of Flutter, and the development compilation mode is what makes sub-second stateful hot reload possible.

   </details>

2. <!-- q: gap id="efcf7343" answers="JIT;AOT" -->
   Dart ships two compilation modes from the same source: ___ in development for hot reload, and ___ in release for native performance.

   <details><summary>Answer</summary>

   JIT in development, and AOT in release. The pair is the design decision that justifies Dart beside Flutter.

   </details>

3. <!-- q: open id="852f9f59" -->
   In your own words, why should a learner make the Flutter commitment knowingly before studying Dart in depth?

   <details><summary>Answer</summary>

   Model answer: Dart's ecosystem and strongest reason for existing sit inside Flutter. Server use is niche and web use outside Flutter is legacy, so outside that commitment Dart has little argument against languages such as Kotlin, TypeScript or Go.

   </details>

## Before moving on
<!-- bite: 98f351bf-462f-43a2-8448-7be6aded027e -->

Done when you can summarise, in your own words, what Dart is for, why the same source is handled two ways, and the order this subject follows from compilation modes and types through background work to errors and project tools.

**Next:** [[languages/10-dart/01-installing-and-setting-up-dart|01 — Installing and Setting Up Dart]] — it installs Dart and your editor, runs your first program, and shows the two compilation modes behind Flutter's working rhythm.

## Related
<!-- bite: 225ed3a9-6f7e-43fa-9fcc-d39ab51efff8 -->

- [[languages/index|Languages]] — the course map for every language subject.
- [[languages/10-dart/01-installing-and-setting-up-dart|01 — Installing and Setting Up Dart]] — the next lesson: install Dart, set up the editor, run a first program.

## About this lesson
<!-- bite: 432aadcb-0872-4ba5-aa08-19416d1dae42 -->

**Level:** Beginner. **Covers:** what Dart is for, why it belongs with Flutter, the route through the six lessons, and what to have ready before [[languages/10-dart/01-installing-and-setting-up-dart|lesson 01]]. **Sources:** the Dart subject index and lesson 01 in this subject.
