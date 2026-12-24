---
id: 0f1c3a94-ddcb-44a2-9d70-012fa7a9a435
---

# Introduction to Build Your Own

**Building your own small version of a familiar tool is how a tool stops being mysterious.**

## Before you start
<!-- bite: 78d05f27-b8d2-4ce2-a349-096188814432 -->

You should be able to write and run small programs in at least one language. [[programming-fundamentals/index|Programming Fundamentals]] covers that starting point if you need it. Each guide names anything else it needs first, and links to the subject that teaches it, so you do not need to have finished another whole subject before you start.

By the end of this lesson you can:

- say what this series is for, in your own words;
- describe the build-along way each guide works;
- name the groups the builds fall into;
- pick a sensible first build for your goal.

## What this series is
<!-- bite: 90540dcd-f45d-4fc7-a11c-0b80d26c2830 -->

This series gives you one build at a time: you make a simple version of something you use every day, watch it work in small steps, and learn what the real thing is doing underneath.

This is a build-a-tool-per-guide series. Guides 1 to 24 are written, and more are planned. Each guide builds a small version of a tool you may already rely on, such as a web server, a shell, a database or even a processor, in whatever programming language you choose. Everywhere else in the vault is mostly reading. Here, reading turns into building, because you write the small version yourself, step by step.

Each guide follows the same plan. It says what you are building and what you are deliberately leaving out. It names what you need to know first, with links. Then it gives a build order of small steps, each of which is meant to run and be tested, so you always have something working. It notes what common languages give you, warns in advance about what will trip you up, says how to know the build works, usually by checking it against the real tool, and says where to stop.

## Think of it like this
<!-- bite: 0be92438-2f46-4b7f-ab62-5bb3ae82be41 -->

Think of an apprentice who learns about hammers by making one. Reading about hammer shapes helps, but holding a handle you fitted yourself, striking a nail, and noticing why the head must be heavy teaches things a picture cannot. The mistakes are cheap because the apprentice hammer is not yet expected to do a builder's whole week of work.

**Where the analogy stops working:** a finished hammer is meant to be used for years, while these small builds are meant to be learned from. Each guide deliberately leaves out hard parts of the real tool, says so in advance, and tells you where to stop, before a learning project turns into a never-ending one.

## What you'll learn in this subject
<!-- bite: 8098a07e-4c88-4fd7-a335-98ce1df783e8 -->

You do not have to build them all in order. Pick by what you are curious about. The guides fall into these groups:

- **Web Server**, **Git** and **Redis**: everyday tools you can run or connect to and compare with the real thing.
- **Programming Language**, **Database** and **Shell**: the tools that run and store programs themselves.
- **Operating System**, **Container**, **Regex Engine** and **Neural Network**: bigger systems made small enough to finish.
- **Memory Allocator**, **Physics Engine**, **React**, **Blockchain**, **Smart Contract VM** and **Token and Wallet**: single ideas built by hand until their rules make sense.
- **CPU**, **Compiler**, **TCP/IP Stack**, **Raft Key-Value Store**, **Compressor**, **Ray Tracer**, **Debugger** and **LLM**: deeper builds, several of them sequels to earlier guides in this list.

By the end of any one guide you will have built a small working version of that tool, seen where it stops short of the real thing, and have a clearer reason to trust or question the tools you use daily.

## Check your understanding
<!-- bite: 831609f3-89a9-469a-b40f-d3d8ea7cc651 -->

Try each one before you open the answer.

1. <!-- q: mcq id="9cf57513" -->
   What is this series mainly for?
   - [x] Building a small version of a familiar tool, step by step, so it stops being mysterious
   - [ ] Reading a survey of many tools without building any of them
   - [ ] Replacing the real tools with your small version for daily work

   <details><summary>Answer</summary>

   Building small versions yourself. Each guide is a build-along project, not a survey, and each one deliberately leaves the hard production parts out.

   </details>

2. <!-- q: gap id="51541b40" answers="runs" -->
   In each guide, the build order is a series of small steps, and each step ___ and can be tested before you move on.

   <details><summary>Answer</summary>

   Runs. Small runnable steps are the point: you always have something working instead of one large unfinished build.

   </details>

3. <!-- q: open id="1f7d91a6" -->
   In your own words, why does each guide say what it is deliberately leaving out?

   <details><summary>Answer</summary>

   Model answer: naming the omissions keeps a learning build finite and honest. You learn the core idea, you know where your small version stops short of the real tool, and you know where to stop instead of drifting into a never-ending project.

   </details>

## Before moving on
<!-- bite: 37bf4b1d-b797-468a-bd50-1bfb7bbcc046 -->

**Done when** you can summarise this series in your own words: what you will build, how the build-along steps work, and which group of builds you want first.

**Next:** [[build-your-own-shit/01-http-server|Web Server]] is the best first project.

## Related
<!-- bite: d301e3bb-cc1a-4e53-8b6d-8e828da7ef8e -->

- [[build-your-own-shit/index|Build Your Own]] — the subject index, with the full guide list and where to start for each goal.
- [[build-your-own-shit/01-http-server|Web Server]] — the first guide after this introduction.

## About this lesson
<!-- bite: 08f0a5b9-f1ea-4b8c-b424-ceb8af039bd9 -->

**Level:** beginner for someone who can already write small programs. **Covers:** what this series is, the build-along way each guide works, and the groups of builds. **Sources:** the [[build-your-own-shit/index|subject index]] for the guide plan and route, and the first guide, [[build-your-own-shit/01-http-server|Web Server]], for what a guide asks of you first.
