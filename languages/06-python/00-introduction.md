---
id: bdce822d-b660-4c28-abf5-e9ab223f0ffd
---

# Introduction to Python

**Python is a programming language that reads almost like English, which makes it one of the easiest to start with.**

## Before you start
<!-- bite: e9c7c69d-6181-4495-a0f5-16f825d0b316 -->

You need the shared programming ideas first: variables, loops and functions. [[programming-fundamentals/index|Programming Fundamentals]] teaches those, and this subject assumes them rather than repeating them. If Python is your first language, that course is where to begin.

By the end of this lesson you can:

- say in your own words what Python is for;
- name the route through this subject, from the data model to the runtime and practice;
- say what kinds of programs you will be writing along that route;
- say what to have ready before [[languages/06-python/01-installing-and-setting-up-python|lesson 01]] installs Python and sets up your editor.

## What Python is
<!-- bite: 4131e751-8409-4e27-bf82-2e32c06a496c -->

People use it for scripts, websites, data work and machine learning.

Python's design idea is a trade: machine time is cheap, programmer time is precious, so the language spends the first to save the second. It is one of the slowest mainstream languages at raw execution and one of the fastest to write, read and change. It wins for scripting and automation, glue between systems, backends where waiting on input and output dominates, scientific and data work, and anything where the bottleneck is understanding the problem rather than executing the solution. It does not win for heavy computation written in pure Python, hard timing requirements, or mobile work.

That trade also explains the quirks this subject keeps returning to. Assignment binds a name to an object; it never copies the object, so two names can surprise you by sharing. Types are checked while the program runs, so errors a stricter language would refuse before starting can reach production. And one lock protects the interpreter, so separate threads do not speed up computation, though they remain excellent for waiting. Knowing why turns a list of gotchas into one model.

## Think of it like this
<!-- bite: 8d701f13-9186-41c4-bc52-ee8aeea9a027 -->

Think of a conductor with a very good orchestra. The conductor reads a score written in plain, readable steps and decides what happens next, while the heavy timed work is done by the players. Much real Python works this way: Python code steers, and fast library code underneath does the heavy numeric work, which is why a language that reads slowly can still sit in front of very fast machinery.

The analogy stops at literalness. An orchestra understands intention; Python does not. Names bind to objects, types are checked only while the program runs, and a second job cannot simply share the same interpreter at full speed for heavy computation. Those three facts, all the same trade showing through, are the subject of most surprises in this course.

## The key ideas, before you start
<!-- bite: df5e07f3-b202-498d-a35d-d76f91e95223 -->

Five ideas carry the whole subject. You don't need to remember them yet; each one gets its own lesson, named in brackets.

1. **Names are labels on objects.** A variable points at an object that lives elsewhere, and assigning it again adds a label without copying ([[languages/06-python/02-the-data-model|lesson 02]]).
2. **Everything is an object.** Numbers, functions and even classes are objects you can pass around ([[languages/06-python/04-functions-and-scope|lesson 04]] and [[languages/06-python/05-classes-and-the-object-model|lesson 05]]).
3. **Values can come one at a time.** Iterators and generators produce the next item only when asked, so a huge file never has to fit in memory ([[languages/06-python/06-iterators-generators-and-comprehensions|lesson 06]]).
4. **Type hints are notes, not rules.** Python ignores them when it runs; tools read them to catch mistakes first ([[languages/06-python/08-typing-and-type-hints|lesson 08]]).
5. **One thread runs Python at a time.** Because of the GIL, threads help when waiting on the network, and separate processes help with heavy calculation ([[languages/06-python/12-concurrency-and-the-gil|lesson 12]] and [[languages/06-python/17-asyncio-in-depth|lesson 17]]).

## What you'll learn in this subject
<!-- bite: 0a73429f-7224-4c30-8983-265f409147de -->

The route sets up your machine first, builds the model, then the features every real codebase uses, then the runtime underneath, and ends with practice and a capstone build:

- **Set up:** [[languages/06-python/01-installing-and-setting-up-python|Installing and Setting Up Python]].
- **The model:** [[languages/06-python/02-the-data-model|The Data Model]]; [[languages/06-python/03-built-in-types-and-collections|Built-in Types and Collections]]; [[languages/06-python/04-functions-and-scope|Functions and Scope]].
- **Features to dip into:** [[languages/06-python/05-classes-and-the-object-model|Classes and the Object Model]]; [[languages/06-python/06-iterators-generators-and-comprehensions|Iterators, Generators and Laziness]]; [[languages/06-python/07-decorators-and-context-managers|Decorators and Context Managers]]; [[languages/06-python/08-typing-and-type-hints|Typing and Type Hints]]; [[languages/06-python/09-errors-and-exceptions|Errors and Exceptions]]; [[languages/06-python/10-modules-packages-and-imports|Modules, Packages and Imports]]; [[languages/06-python/11-the-standard-library|The Standard Library]].
- **The runtime:** [[languages/06-python/12-concurrency-and-the-gil|Concurrency and the GIL]]; [[languages/06-python/13-testing-and-tooling|Testing and Tooling]]; [[languages/06-python/14-performance-and-the-runtime|Performance and the Runtime]].
- **More of the language:** [[languages/06-python/15-files-and-io|Files and I/O]]; [[languages/06-python/16-regular-expressions|Regular Expressions]]; [[languages/06-python/17-asyncio-in-depth|asyncio in Depth]].
- **Then the reps:** [[languages/06-python/18-practice-exercises|Practice Exercises]]; [[languages/06-python/19-practice-exercises-solutions|Solutions]].
- **The capstone:** [[languages/06-python/20-capstone-1-the-spec-and-the-parser|Capstone 1: The Spec and the Parser]]; [[languages/06-python/21-capstone-2-concurrency-tests-and-atomic-reports|Capstone 2: Concurrency, Tests and Atomic Reports]]; [[languages/06-python/22-capstone-3-profiling-polish-and-shipping|Capstone 3: Profiling, Polish and Shipping]].
- **Interview prep:** [[languages/06-python/interview/index|Python interview prep]], the questions interviewers ask about all of this.

Every lesson from 01 on adds to one folder, `python-course/`, so each new idea is tried on code you already own. By the end you will have built `logwatch`, a command-line log analyser that parses web access logs, fetches URL summaries concurrently, writes reports a crash cannot half-write, and ships with tests and a profiled release.

[[languages/06-python/01-installing-and-setting-up-python|Lesson 01]] to [[languages/06-python/04-functions-and-scope|lesson 04]] are worth reading in order. This lesson installs nothing and asks you to write no code.

**Have ready for [[languages/06-python/01-installing-and-setting-up-python|lesson 01]]:** a computer running Windows, macOS or Linux where you are allowed to install programs, an internet connection, and about half an hour. [[languages/06-python/01-installing-and-setting-up-python|Lesson 01]] installs Python itself, VS Code and its Python extension.

## Check your understanding
<!-- bite: a7b343fa-99cc-45a7-a950-81520ee38c65 -->

Try each one before you open the answer.

1. <!-- q: mcq id="efaf3331" -->
   What trade sits underneath Python's design?
   - [x] Machine time is spent freely to save programmer time
   - [ ] Programmer time is spent freely to save machine time
   - [ ] Neither side matters because every program is fast

   <details><summary>Answer</summary>

   Machine time is spent to save programmer time. Python is slow at raw execution and fast to write, read and change.

   </details>

2. <!-- q: open id="4991dc1a" -->
   Two names seem to share one list, so changing the list through one name changes it through the other. Why does that happen in Python?

   <details><summary>Answer</summary>

   Model answer: assignment binds a name to an object and never copies the object. Both names therefore refer to the same list, so a change made through one is visible through the other.

   </details>

3. <!-- q: gap id="8dd5db97" answers="copies" -->
   In Python, assignment binds a name; it never ___.

   <details><summary>Answer</summary>

   Copies.

   </details>

## Before moving on
<!-- bite: 2d20ce49-de0d-45fe-b08b-5c87a8d7c736 -->

**Done when** you can say, in your own words and without looking: what Python is for, the one trade behind its quirks, and the route through this subject in its main groups.

**Next:** [[languages/06-python/01-installing-and-setting-up-python|Installing and Setting Up Python]]. It installs Python and VS Code, and sets up the working environment, including a separate home for each project's packages.

## Related
<!-- bite: 567d9f6b-7b1b-4e06-875f-8f9a08c9b608 -->

- [[languages/index|Languages]] — every language course, and which language suits which work.
- [[languages/06-python/01-installing-and-setting-up-python|Installing and Setting Up Python]] — the next lesson: installing Python and setting up your editor.

## About this lesson
<!-- bite: 0a8706bd-3e92-4d9d-bbf6-900538977db5 -->

**Level:** Beginner. **Covers:** what Python is, what it is for, and the route through this subject. **Sources:** python.org and the Python documentation.
