---
id: 1b7bb611-0067-4871-bcfe-b253a93bd110
---

# Introduction to Operating Systems

**An operating system is the main program that runs a computer and shares it out between all the other programs.**

## Before you start
<!-- bite: b86e93a5-122c-4acd-9d89-e6e2e1bf4497 -->

By the end of this lesson you can:

- say in your own words what an operating system is for;
- name the route through this subject, from organisation to memory, files, and putting it together;
- say what you will have done by the end: explain how programs share a machine, get private memory, and save data safely;
- say what to have ready before [[os/01-what-an-os-is|lesson 01]]: nothing beyond the lesson itself.

## What an operating system is
<!-- bite: ce402de9-a14f-48b6-a7d2-a4076d77cdc3 -->

When you open several apps at once, something has to decide which one gets the processor right now, give each one its own private memory so they cannot read or wreck each other's, and let them all use the same disk, screen and network without clashing. That is the operating system's job.

The core part in charge of all this is called the kernel. Everything else — your browser, terminal and scripts — runs outside that core and must ask it for the machine's help.

## Think of it like this
<!-- bite: 2416560e-1a64-49d3-95fd-f29238035cb0 -->

Think of a school timetable with one hall, many classes, and one librarian. The hall can hold one class at a time, so someone decides who uses it next. Each class keeps its own bag of books that other classes may not rummage through. And everyone shares the same shelves, doors and noticeboard, taking turns without clashing.

That deciding, separating and sharing is the daily work of an operating system. Your programs never touch the machine directly. They ask, and the operating system does the work for them.

**Where the analogy stops working.** A timetable is only a plan on paper. An operating system enforces its rules with the machine itself, so a program that breaks them is stopped rather than merely scolded. That enforcement is why a crash in one program need not bring down the whole machine.

## What you'll learn in this subject
<!-- bite: 2420dc97-3c8c-4631-a7da-6f40d23377f3 -->

The lessons, in order:

- **How the operating system is organised:** **What an OS Is**; **Processes and Threads**, what a running program is made of; **Scheduling**, deciding which program runs next.
- **Memory:** **Virtual Memory**, private memory for every program; **Memory Allocation**, asking for memory and giving it back.
- **Doing several things at once:** **Concurrency Primitives**, tools that stop shared data being corrupted.
- **Files and input/output:** **Filesystems and Storage**, and the moment saved data is truly safe; **Job Control Languages** (planned); **Record Formats and Blocking** (planned); **I/O Models**, ways a program waits for data from disks and networks.
- **Where programs meet the operating system:** **Syscalls, Interrupts and the ABI**, how a program asks the core for help; **Signals and IPC**, how programs are interrupted and talk to each other.
- **Putting it together:** **Isolation and Containers**, what a container really is; **Boot and Init**, from pressing the power button to the login screen.

By the end you will be able to explain what happens when you start a program, how each program gets private memory, why saved data is not safe until the operating system says so, and what a container really is underneath.

Read the numbered notes in order. The details throughout are Linux's, while other systems work on the same ideas and differ in detail.

## Check your understanding
<!-- bite: f912477e-4a5f-47fe-9078-17f5672704a9 -->

Try each one before you open the answer.

1. <!-- q: mcq id="4a345a6d" -->
   Who decides which running program gets the processor next?
   - [x] The operating system, through its core
   - [ ] Each program whenever it feels ready
   - [ ] The screen the person is looking at

   <details><summary>Answer</summary>

   The first one. Sharing the processor, memory, disk, screen and network fairly and safely is the operating system's job.

   </details>

2. <!-- q: open id="def4dde8" -->
   Why do programs ask the operating system instead of touching the machine directly?

   <details><summary>Answer</summary>

   Model answer: so the operating system can share the machine between programs, keep each program's memory private, and stop one program from clashing with or wrecking the others.

   </details>

3. <!-- q: gap id="efb660d1" answers="kernel" -->
   The core part in charge of the machine is called the ___.

   <details><summary>Answer</summary>

   Kernel.

   </details>

## Before moving on
<!-- bite: 42d106af-b09a-4c1b-98d7-0ba2787c2d0f -->

**Done when** you can say, in your own words and without looking: what an operating system is for, why programs must ask its core, and the main groups on the route through this subject.

**Next:** [[os/01-what-an-os-is|What an OS Is]]. It teaches the three jobs underneath the whole subject, and why the boundary is enforced by the machine itself.

## Related
<!-- bite: d7f31864-ae28-4e2b-bcd1-b42c73ccc633 -->

- [[os/index|Operating Systems index]] — what the subject is, what you will be able to do, and where to start.
- [[os/01-what-an-os-is|What an OS Is]] — the first lesson: the core, and why apps may not touch the hardware directly.

## About this lesson
<!-- bite: 51acbf79-9692-4ad5-9c10-fe8c5d16a376 -->

**Level:** Beginner to Intermediate. **Covers:** what an operating system is, what it is for, and the route through this subject. **Sources:** the operating systems subject index and its first numbered lesson, What an OS Is.
