---
id: bc798b85-34ea-4ce4-9d98-7cc61185cdfb
---

# Introduction to C#

**C# is Microsoft's programming language, used for business applications, websites and games made with the Unity engine.**

## Before you start
<!-- bite: e2849d4c-730d-4102-95aa-8da3f0d1d12b -->

You need the shared programming ideas first: variables, loops and functions. [[programming-fundamentals/index|Programming Fundamentals]] teaches those, and this subject assumes them rather than repeating them.

By the end of this lesson you can:

- say in your own words what C# is for;
- name the route through this subject, from the type system to performance;
- say what kinds of programs you will be writing along that route;
- say what to have ready before [[languages/07-csharp/01-installing-and-setting-up-csharp|lesson 01]] sets up the tools, and what you will have built by the end.

## What C# is
<!-- bite: 0e98ccaf-54e5-4337-b326-42be6cdc5df6 -->

C# runs on a platform that works on Windows, Mac and Linux.

C#'s design idea in one line: it is what Java would look like if it had shipped its good ideas faster. Value types, generics that keep their type information while running, records, pattern matching, querying data in the language itself, and asynchronous code all arrived years earlier than in its closest neighbour. [[languages/07-csharp/01-installing-and-setting-up-csharp|Lesson 01]] calls it a statically typed, garbage-collected language, and the fair summary it gives is the one to carry: C# began as Microsoft's answer to Java and has since overtaken it on language design.

That shape suits large company backends, business applications, websites and games, across Windows, Mac and Linux. It is deliberately not a language for systems work that must run without a runtime underneath, for scripting and data science, or for places where a garbage collector pause is unacceptable. The web frameworks built on C# and the game engine work itself live in their own subjects; this one teaches the language and the platform around it.

## Think of it like this
<!-- bite: 4b642f42-5e23-49f0-80f5-eaf5c4f5d14d -->

Think of a well-run office building that has been modernised steadily for years. The same building houses a busy reception desk, where files move constantly, and a quiet archive floor, where boxes sit undisturbed for a long time. C# lets you choose, type by type, whether a value is copied when handed over or shared by reference, so small values can travel the cheap way and larger shared things the other way.

The analogy stops at the cost hidden inside it. Shared values are kept alive by a garbage collector, and in a place where every spare moment counts, such as a game loop, creating endless short-lived values can slow everything down. That tension between convenience and cost runs through the later lessons.

## The key ideas, before you start
<!-- bite: 70b6dd30-6dbc-4d93-97d8-a5e357530da7 -->

Five ideas carry the whole subject. You don't need to remember them yet; each one gets its own lesson, named in brackets.

1. **Value types and reference types.** A struct is copied when passed around; a class is shared, and that difference shapes everything else ([[languages/07-csharp/02-the-type-system|lesson 02]]).
2. **Classes, records and structs each have a job.** Records suit plain data such as an order line; classes suit things with behaviour ([[languages/07-csharp/03-classes-records-and-structs|lesson 03]]).
3. **LINQ asks questions of any collection.** Filtering, grouping and sorting read the same way for a list, a file or a database ([[languages/07-csharp/04-collections-and-linq|lesson 04]]).
4. **async and await wait without blocking.** A slow download frees its thread while it waits, so the program keeps working ([[languages/07-csharp/07-async-await-and-tasks|lesson 07]]).
5. **Memory is collected for you.** The garbage collector frees unused objects, and spans let you work on memory without copying when speed matters ([[languages/07-csharp/08-memory-gc-and-spans|lesson 08]]).

## What you'll learn in this subject
<!-- bite: 99a60a23-4173-4d20-b278-cce9302f5b42 -->

The route builds the model, then the features that define the language, then the runtime and the practice:

- **Set up:** [[languages/07-csharp/01-installing-and-setting-up-csharp|Installing and Setting Up C#]].
- **The model:** [[languages/07-csharp/02-the-type-system|The Type System]]; [[languages/07-csharp/03-classes-records-and-structs|Classes, Records and Structs]].
- **The features that define the language:** [[languages/07-csharp/04-collections-and-linq|Collections and LINQ]]; [[languages/07-csharp/05-generics-and-constraints|Generics and Constraints]]; [[languages/07-csharp/06-delegates-events-and-lambdas|Delegates, Events and Lambdas]]; [[languages/07-csharp/07-async-await-and-tasks|Async, Await and Tasks]].
- **The runtime and the practice:** [[languages/07-csharp/08-memory-gc-and-spans|Memory, GC and Spans]]; [[languages/07-csharp/09-error-handling|Error Handling]]; [[languages/07-csharp/10-pattern-matching-and-modern-csharp|Pattern Matching and Modern C#]]; [[languages/07-csharp/11-the-standard-library-and-ecosystem|The Standard Library and Ecosystem]]; [[languages/07-csharp/12-testing-and-tooling|Testing and Tooling]]; [[languages/07-csharp/13-performance-and-the-runtime|Performance and the Runtime]].
- **Capstone, assembled yourself:** [[languages/07-csharp/14-capstone-1-logwatch-cs-parse-and-aggregate|Capstone 1]]; [[languages/07-csharp/15-capstone-2-logwatch-cs-fetch-and-reporting|Capstone 2]]; [[languages/07-csharp/16-capstone-3-logwatch-cs-testing-and-pricing|Capstone 3]].
- **Interview bank:** [[languages/07-csharp/interview/index|C# — Interview Prep]], for when you can build and want to explain it under questions.

By the end, the programs in view are business applications and websites, plus games whose code is written in C# even where the engine itself belongs to another subject.

[[languages/07-csharp/01-installing-and-setting-up-csharp|Lesson 01]] to [[languages/07-csharp/13-performance-and-the-runtime|lesson 13]] grow one small console program, `menu/`, a step at a time. By the end you will have built `logwatch-cs`, a program that reads log lines, totals them, fetches what it needs and writes its report, reusing the mechanisms `menu/` taught you, with its own tests.

**Have ready for [[languages/07-csharp/01-installing-and-setting-up-csharp|lesson 01]]:** a computer where you can install programs (Windows, macOS or Linux), a terminal you can open, and about half an hour. [[languages/07-csharp/01-installing-and-setting-up-csharp|Lesson 01]] installs the .NET SDK and VS Code; nothing needs installing before it.

## Check your understanding
<!-- bite: e183d43d-6a26-4289-9857-75c613910f98 -->

Try each one before you open the answer.

1. <!-- q: mcq id="bb682bba" -->
   In C#, you choose whether a type is copied when handed over or shared. Which pair of choices makes that decision?
   - [x] A value type or a reference type
   - [ ] A long name or a short name
   - [ ] A private type or a public type

   <details><summary>Answer</summary>

   A value type or a reference type: the first is copied, the second is shared.

   </details>

2. <!-- q: open id="ad7e526a" -->
   Why can the same language feel relaxed in a web service and tense in a game loop?

   <details><summary>Answer</summary>

   Model answer: a garbage collector must be respected wherever timing is bounded. A web service usually has room to absorb that work, while a game loop creates values constantly and pays for each pause inside a strict frame budget.

   </details>

3. <!-- q: gap id="63cc56d9" answers="concurrent" -->
   Sequential awaited calls are not ___; overlapping them is the concurrency trick.

   <details><summary>Answer</summary>

   Concurrent.

   </details>

## Before moving on
<!-- bite: 33d22a71-f7ef-4520-b444-c32ae9a7b4c0 -->

**Done when** you can say, in your own words and without looking: what C# is for, the three big groups of the route, and where engine and framework work lives instead.

**Next:** [[languages/07-csharp/01-installing-and-setting-up-csharp|Installing and Setting Up C#]]. It installs the .NET SDK and your editor, untangles the .NET names, and starts the `menu/` program with the one `dotnet` command.

## Related
<!-- bite: 02b21f36-8c6f-4ca6-a43a-8dd37b8ecae6 -->

- [[languages/index|Languages]] — every language course, and which language suits which work.
- [[languages/07-csharp/01-installing-and-setting-up-csharp|Installing and Setting Up C#]] — the next lesson: install .NET, set up the editor, start `menu/`.

## About this lesson
<!-- bite: d8c3807d-03d3-4814-b217-b9ea93d9a74b -->

**Level:** Beginner. **Covers:** what C# is, what it is for, and the route through this subject. **Sources:** the C# subject index and [[languages/07-csharp/01-installing-and-setting-up-csharp|lesson 01]].
