---
id: 49b07415-8a51-4589-ab59-bef708fa5a81
---

# Introduction to C++

**C++ is C with extra tools for organising big programs, while staying just as fast.**

## Before you start
<!-- bite: 5d93fcf0-f056-4fd0-8458-221be583e988 -->

You need the shared programming ideas first: variables, loops and functions. [[programming-fundamentals/index|Programming Fundamentals]] teaches those, and this subject assumes them rather than repeating them. You also need C itself. Read the C course first, because C++ only makes sense as a reaction to C, and every lesson here assumes you know what it is fixing. That course is [[languages/04-c/index|C]].

By the end of this lesson you can:

- say in your own words what C++ is for;
- name the route through this subject, and say what the central idea is;
- say what kinds of programs you will be writing along that route;
- say what to have ready before [[languages/05-cpp/01-installing-and-setting-up-cpp|lesson 01]] sets up the tools.

## What C++ is
<!-- bite: b8d3fd3e-b5a7-4477-aacc-4ebee8e86129 -->

Games, web browsers and trading systems are written in it.

C++ began with a clear premise, stated in [[languages/05-cpp/02-what-cpp-added|lesson 02]] as a principle it has never compromised: what you do not use, you do not pay for, and what you do use, you could not hand-code any better. There is no garbage collector and no runtime doing work for you. Instead, abstraction is built into types, so a container or a string manages its own memory, and a resource is acquired when an object is created and released when that object ends. Putting the clean-up in the type, rather than at every place the resource is used, is the central idea of this subject, and everything else is in service of it or in reaction to it.

Just as important is what C++ kept. It is almost a superset of C, so raw pointers, manual memory handling and the hazards they bring are all still there. C++ is safer than C when used well, and it is not safe: nothing checks you. It is also, in effect, several languages accumulated over decades, which is why learning C++ is mostly learning which subset to write. It suits game engines, browsers, trading systems, databases and any large existing codebase where speed and abstraction are both needed. It is a poor fit where building speed and easy onboarding matter more.

## Think of it like this
<!-- bite: 4c21f965-422c-4d2b-8995-44990a464837 -->

Think of an old workshop that gained a whole new set of well-made tools, while every old tool stayed on the wall. Nothing was taken away, because too much work depends on it, so the room now holds several ways to do the same job. Skilled use of C++ is largely knowing which tool on that wall to reach for, and leaving the rest alone.

The analogy stops at safety. Tools on a wall do not quietly become dangerous when picked up a certain way, but old habits carried into C++ can waste the very protection the new tools offer. The subject returns to that gap often, and a later lesson names the subset to actually write.

## The key ideas, before you start
<!-- bite: ecb73858-6514-41e2-9464-91d735d5b0e9 -->

Five ideas carry the whole subject. You don't need to remember them yet; each one gets its own lesson, named in brackets.

1. **C plus tools, at the same speed.** C++ adds classes, templates and a standard library, and you pay nothing for the parts you don't use ([[languages/05-cpp/02-what-cpp-added|lesson 02]]).
2. **Objects clean up after themselves.** An object releases its memory, files or locks when it goes out of scope; this is called RAII ([[languages/05-cpp/04-classes-and-raii|lesson 04]]).
3. **Moving hands over, copying duplicates.** A move passes an object's insides to another without copying them, which keeps big objects cheap ([[languages/05-cpp/05-copy-move-and-the-rule-of-five|lesson 05]]).
4. **Smart pointers say who owns memory.** One owner or shared owners, written in the type, so memory is freed at the right time ([[languages/05-cpp/06-smart-pointers-and-ownership|lesson 06]]).
5. **Templates write code once for many types.** The standard containers and algorithms are built this way ([[languages/05-cpp/09-templates-and-concepts|lesson 09]] to [[languages/05-cpp/11-iterators-and-algorithms|lesson 11]]).

## What you'll learn in this subject
<!-- bite: aca2b86a-fada-4b70-a8d4-6dc61b5a62bb -->

The route starts from C, builds the central idea of resource management in types, and then works through the rest of the language in widening circles:

- **Set up:** [[languages/05-cpp/01-installing-and-setting-up-cpp|Installing and Setting Up C++]].
- **Getting oriented:** [[languages/05-cpp/02-what-cpp-added|What C++ Added]]; [[languages/05-cpp/03-references-and-const|References and const]].
- **The core:** [[languages/05-cpp/04-classes-and-raii|Classes and RAII]]; [[languages/05-cpp/05-copy-move-and-the-rule-of-five|Copy, Move and the Rule of Five]]; [[languages/05-cpp/06-smart-pointers-and-ownership|Smart Pointers and Ownership]].
- **Polymorphism:** [[languages/05-cpp/07-inheritance-and-virtual-dispatch|Inheritance and Virtual Dispatch]]; [[languages/05-cpp/08-operator-overloading|Operator Overloading]]; [[languages/05-cpp/09-templates-and-concepts|Templates and Concepts]].
- **The standard library:** [[languages/05-cpp/10-the-stl-containers|The STL Containers]]; [[languages/05-cpp/11-iterators-and-algorithms|Iterators and Algorithms]].
- **The hard parts:** [[languages/05-cpp/12-exceptions-and-error-handling|Exceptions and Error Handling]]; [[languages/05-cpp/13-constexpr-and-compile-time|constexpr and Compile-Time Computation]]; [[languages/05-cpp/14-concurrency|Concurrency]].
- **Practice:** [[languages/05-cpp/15-modern-cpp-and-modules|Modern C++ and Modules]]; [[languages/05-cpp/16-build-tooling-and-ecosystem|Build Tooling and Ecosystem]].

By the end, the programs in view are large, fast systems built from types that clean up after themselves, using the modern subset of the language rather than everything it permits.

**Have ready for [[languages/05-cpp/01-installing-and-setting-up-cpp|lesson 01]]:** a computer where you can install programs (Windows, macOS or Linux), a terminal you can open, and about half an hour. If you set up the C subject, you already have the compiler. [[languages/05-cpp/01-installing-and-setting-up-cpp|Lesson 01]] installs it and VS Code otherwise; nothing needs installing before it.

## Check your understanding
<!-- bite: 1103f38b-7e07-40e5-8e0f-68e7202d1e74 -->

Try each one before you open the answer.

1. <!-- q: mcq id="aa951d4c" -->
   A type acquires a resource when it is created and releases it when it ends. What is that idea called?
   - [x] Resource management tied to object lifetime, with clean-up in the type
   - [ ] Cleaning up by hand at every place of use
   - [ ] Leaving clean-up to a garbage collector

   <details><summary>Answer</summary>

   Resource management tied to object lifetime. The clean-up lives in the type, so no caller can forget it.

   </details>

2. <!-- q: open id="30820d48" -->
   [[languages/05-cpp/02-what-cpp-added|Lesson 02]] says C++ is several languages in one. What does that mean for how you should learn it?

   <details><summary>Answer</summary>

   Model answer: forty-five years of features were kept, so several styles all compile, some of them decades old. Learning C++ is mostly learning which modern subset to write, and being deliberate about leaving the rest alone.

   </details>

3. <!-- q: gap id="c13af6a1" answers="pay" -->
   The principle C++ never compromised says: what you do not use, you do not ___ for.

   <details><summary>Answer</summary>

   Pay.

   </details>

## Before moving on
<!-- bite: 9a2ab93d-99d8-410a-82c1-20d813b1574c -->

**Done when** you can say, in your own words and without looking: what C++ is for, why the C course comes first, the central idea of clean-up in the type, and the route through this subject in its main groups.

**Next:** [[languages/05-cpp/01-installing-and-setting-up-cpp|Installing and Setting Up C++]]. It installs a C++ compiler and your editor, and builds the first `menu/` program with `g++` and every useful warning on.

## Related
<!-- bite: 2618b822-b3c3-4fa9-b2c5-da140aa2bda1 -->

- [[languages/index|Languages]] — every language course, and which language suits which work.
- [[languages/05-cpp/01-installing-and-setting-up-cpp|Installing and Setting Up C++]] — the next lesson: install a compiler, set up the editor, build `menu/`.

## About this lesson
<!-- bite: 7179254f-51c2-4caa-b7fb-2e05d6e2c8d0 -->

**Level:** Beginner to Intermediate. **Covers:** what C++ is, what it is for, and the route through this subject. **Sources:** the C++ subject index and [[languages/05-cpp/01-installing-and-setting-up-cpp|lesson 01]].
