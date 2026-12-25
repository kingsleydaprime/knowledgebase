---
id: 9cc38acc-8e90-4eda-bc91-2c716d64be69
---

# Introduction to Kotlin

**Kotlin is a programming language for Android apps that runs on the same platform as Java, with shorter and safer code.**

## Before you start
<!-- bite: bd5ca698-f40b-4861-96ee-7460dab84725 -->

You should already know the basic programming ideas that every language shares, such as variables, choices, loops and functions. [[programming-fundamentals/index|Programming Fundamentals]] covers those ideas if you need a refresher.

By the end of this lesson you can:

- say what Kotlin is for, mainly Android apps, with server work and shared code across platforms as secondary uses;
- name the route through this subject, from what carries over from Java through missing values and data holders to background work, testing and shared-platform code;
- say what you will write, which is small Kotlin programs and examples for app-style problems, data holders and background work, while the Android platform itself is taught in the mobile track;
- know what to ready before the first lesson, which is an honest note of your starting point, either Java experience to build on or no Java experience and a willingness to use the [[languages/01-java/index|Java subject]] when a shared platform idea needs explaining.

## What Kotlin is
<!-- bite: d2e433b8-558e-4aa3-8ee7-f286ed50c1f8 -->

This short introduction says what it is for, why this subject is shorter than the Java subject, and where the Kotlin lessons go next.

Kotlin was built by JetBrains as a language on the JVM. Google made it Android's official language in 2017 and Kotlin-first in 2019. It runs everywhere Java runs and can call Java, while Java can call Kotlin, in the same project. That is why a team could adopt it gradually instead of rewriting everything at once.

The design aim is concise, null-safe code without giving up Java's ecosystem. The pattern is a series of inverted defaults: classes are closed unless opened, a value is non-null unless you say it might be missing, properties replace much of the older getter and setter ceremony, choices return values as expressions, and background work is expressed with coroutines rather than raw thread handling.

Being honest about the limits helps. Kotlin is still on the JVM, so startup, memory use and clean-up pauses belong to that world. Null safety also stops at the Java boundary, because Kotlin cannot prove what older Java code will hand back. The subject is deliberately short for that reason: the Java subject already covers the shared platform, and these eight Kotlin lessons cover what Kotlin adds.

## Think of it like this
<!-- bite: 8598a8ad-6cea-48a0-8519-a35e89f4fe6b -->

Think of moving into the same house with the same foundations, pipes and road outside, but with the rooms relabelled and the clumsy switches replaced. Kotlin keeps the building it shares with Java, including the libraries and tools already there. What changes is how clearly the labels warn you before you touch something risky.

Where the analogy stops working is that a nicer set of labels does not change the foundations. The house still has the costs of the platform underneath it, and a doorway inherited from older Java code can still surprise you. Kotlin improves the everyday writing experience a great deal. It does not make the shared platform disappear.

## The key ideas, before you start
<!-- bite: e4f6ba20-684b-4260-b7ec-13df9df2fd25 -->

Five ideas carry the whole subject. You don't need to remember them yet; each one gets its own lesson, named in brackets.

1. **Null is part of the type.** A value that may be missing is marked, and the compiler makes you handle it ([[languages/09-kotlin/02-null-safety|lesson 02]]).
2. **Data classes hold plain data.** One line gives you equality, copying and printing for something like an order ([[languages/09-kotlin/03-types-and-data-classes|lesson 03]]).
3. **Coroutines wait without blocking.** Slow work pauses and resumes without holding a thread, and flows stream values over time ([[languages/09-kotlin/05-coroutines-and-flow|lesson 05]]).
4. **Kotlin works with Java.** It calls Java libraries directly and runs on the same JVM ([[languages/09-kotlin/06-classes-objects-and-interop|lesson 06]]).
5. **One codebase, several platforms.** Kotlin Multiplatform shares the logic between Android, iPhone and other targets ([[languages/09-kotlin/08-multiplatform-and-performance|lesson 08]]).

## What you'll learn in this subject
<!-- bite: a985ac56-9b56-467b-9dd0-51df65988dd8 -->

This subject has eight lessons. Lessons two and five carry the most weight. Lesson two is the missing-value safety Kotlin is known for. Lesson five, on background work, is the most important lesson here and the one that takes longest to learn properly.

1. Installing a JDK and Kotlin, compiling and running a first file, and what transfers from Java.
2. Missing values in the type system, and the hole where Java code crosses the boundary.
3. Types and data holders, including sealed hierarchies that force every case to be handled.
4. Functions and the everyday idioms that make Kotlin code read smoothly.
5. Coroutines and flow, the structured way to run background work and streams of values.
6. Classes and objects, delegating behaviour, and calling between Kotlin and Java.
7. Saving and loading data, and testing with fakes and controlled time.
8. Sharing code across platforms, and where Kotlin's costs actually are.

By the end you should be able to look at Kotlin app code and ask the Kotlin questions first: could this be missing, is this value meant to change, and who is responsible for stopping background work when it is no longer needed?

**Have ready for [[languages/09-kotlin/01-installing-and-setting-up-kotlin|lesson 01]]:** a computer where you can install programs (Windows, macOS or Linux), a terminal you can open, and about half an hour. [[languages/09-kotlin/01-installing-and-setting-up-kotlin|Lesson 01]] installs a JDK, Kotlin and IntelliJ IDEA; nothing needs installing before it.

## Check your understanding
<!-- bite: ff3e4722-a3ea-4f03-a9ef-3c9aa5f14de7 -->

Try each one before you open the answer.

1. <!-- q: mcq id="8ff29217" -->
   A team is starting a new Android app, knows Java libraries well, and wants shorter code without leaving the Java platform. Which language fits the subject's account?

   - [x] Kotlin, because it is Google's recommended Android language and runs on the JVM alongside Java
   - [ ] Swift, because it is Apple's language for iPhone and Mac apps
   - [ ] Dart, because it is used to write apps with Flutter

   <details><summary>Answer</summary>

   Kotlin. Android is its main home, and it keeps the Java platform and libraries while changing the language surface.

   </details>

2. <!-- q: gap id="3ea5939a" answers="nullability" -->
   Kotlin puts ___ in the type system, so a value that might be missing must be marked as possibly missing instead of being passed around as an ordinary value.

   <details><summary>Answer</summary>

   Nullability. That is the safety Kotlin is best known for, even though the Java boundary still has a hole.

   </details>

3. <!-- q: open id="ee229447" -->
   In your own words, why is this Kotlin subject only eight lessons when the Java subject is much longer?

   <details><summary>Answer</summary>

   Model answer: Kotlin and Java share the JVM platform, its memory model, clean-up behaviour, collections and libraries, and the Java subject already teaches those. This subject deliberately covers only what Kotlin changes or adds.

   </details>

## Before moving on
<!-- bite: 42929914-89b2-48b5-965e-8cc526e9b112 -->

Done when you can summarise, in your own words, what Kotlin is for, what it keeps from Java, and the order this subject follows from missing values through data holders and functions to coroutines, testing and shared code.

**Next:** [[languages/09-kotlin/01-installing-and-setting-up-kotlin|01 — Installing and Setting Up Kotlin]] — it installs a JDK, Kotlin and IntelliJ IDEA, runs your first two programs, and shows what transfers from Java.

## Related
<!-- bite: 0a04ca98-404a-498c-a2e8-b077c15ede9c -->

- [[languages/index|Languages]] — the course map for every language subject.
- [[languages/09-kotlin/01-installing-and-setting-up-kotlin|01 — Installing and Setting Up Kotlin]] — the next lesson: install Kotlin, set up the editor, run a first file.

## About this lesson
<!-- bite: f6716cb2-ae21-4807-adc4-2c70815df2f1 -->

**Level:** Beginner. **Covers:** what Kotlin is for, the route through the eight lessons, and what to have ready in mind before [[languages/09-kotlin/01-installing-and-setting-up-kotlin|lesson 01]]. **Sources:** the Kotlin subject index and lesson 01 in this subject.
