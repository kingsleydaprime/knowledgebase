---
id: 043bf18a-056c-4c7d-8e23-af0f37cddca3
---

# Introduction to Compilers

**A compiler is a program that translates code you write into instructions a computer can actually run.**

## Before you start
<!-- bite: 2b199231-5491-45eb-abbe-1d90a767d740 -->

You need solid programming first, and some knowledge of data structures, trees especially. [[dsa/index|Data Structures and Algorithms]] teaches the structures this subject builds on. [[theory-of-computation/index|Theory of Computation]] explains why compilers are built in these steps, but you do not need it before you start.

By the end of this lesson you can:

- say in your own words what a compiler does;
- name the route through this subject, from understanding code to producing instructions to running programs;
- say what you will have done by the end: explain each step, and build a small language of your own that runs on a simple imaginary machine;
- say what to have ready before [[compilers/01-what-a-compiler-is|lesson 01]]: your programming and tree knowledge from the earlier work above.

## What a compiler is
<!-- bite: 293e1739-c6a5-437c-b4bf-3976981f7456 -->

A processor only understands very simple instructions in binary, such as adding two numbers or jumping to another instruction. You write something much easier to read. A compiler bridges that gap: it reads your text, checks it makes sense, and works out the processor instructions that do the same thing, often making them faster along the way.

The steps are split into a front half and a back half. The front half understands the language you wrote in. The back half produces instructions for a particular processor. They meet at a simpler in-between form, which is why one back half can serve many languages, and one front half can aim at many processors.

This subject covers both compiled languages and interpreted ones, and the mix of the two that most real languages use. [[compilers/01-what-a-compiler-is|Lesson 01]] teaches the steps themselves, and the range from interpreters to compilers.

## Think of it like this
<!-- bite: b66d7e9a-a234-49f9-b690-de448bc5b599 -->

Think of a careful translator working on a factory line. Your code arrives as readable text. The first workers split it into words. The next workers work out how the words fit together in a tree. Later workers check that the values being used together make sense. Then the text is rewritten in a simpler in-between form, improved, and finally turned into the simple instructions the processor understands.

No one worker has to understand the whole job. Each step passes a tidier result to the next.

**Where the analogy stops working.** A translator usually passes meaning into another human language. A compiler must preserve exactly what the program does while changing its form completely, and it may also make the result faster. Some languages also mix in a program that reads and runs code directly, without producing a separate file first.

## What you'll learn in this subject
<!-- bite: 57c56864-b748-41d8-bbae-094a9c28ef01 -->

The lessons fall into three groups:

- **The front end: understanding your code:** **What a Compiler Is**; **Lexical Analysis**, splitting text into words; **Parsing**, building a tree from the grammar; **ASTs and Semantic Analysis**, working out what each name refers to; **Type Systems and Checking**, checking that values are used correctly.
- **The back end: producing instructions:** **Intermediate Representations**, the simpler in-between form; **Optimisation**, making code faster without changing what it does; **Code Generation**, choosing processor instructions and deciding where values live; **Linking and Loading**, joining compiled pieces into one program.
- **Runtimes: running your code:** **Bytecode and Virtual Machines**, instructions for a simple imaginary machine; **Garbage Collection**, freeing memory automatically; **JIT Compilation**, compiling code while the program runs.

By the end you will be able to explain each step from text to running program, explain how type errors are caught before a program runs, explain how programs are linked and loaded, and build a small language of your own.

Read in order. The early lessons understand your code. The middle lessons produce processor instructions. The last lessons run code with the help of runtimes.

## Check your understanding
<!-- bite: d1405620-7f3c-4134-b519-68fe514ab8fe -->

Try each one before you open the answer.

1. <!-- q: mcq id="56fca303" -->
   What does a compiler produce from the code you write?
   - [x] Instructions a computer can run, worked out and checked from your text
   - [ ] The pictures shown on the screen
   - [ ] The passwords for the computer

   <details><summary>Answer</summary>

   The first one. The compiler reads readable text, checks it, and produces simple instructions that do the same thing.

   </details>

2. <!-- q: open id="e9508b95" -->
   Why split a compiler into a front half and a back half?

   <details><summary>Answer</summary>

   Model answer: because the front half understands one language and the back half produces instructions for one kind of processor. Meeting at a shared in-between form lets one side be reused without rewriting the other.

   </details>

3. <!-- q: gap id="0da8fb74" answers="front" -->
   This subject first learns to understand code in the ___ end, and only later learns to produce processor instructions in the back end.

   <details><summary>Answer</summary>

   Front.

   </details>

## Before moving on
<!-- bite: f06189a8-bee8-4bd1-9dfb-2345c08e8d3a -->

**Done when** you can say, in your own words and without looking: what a compiler is for, why its work is split in two halves, and the three groups on the route through this subject.

**Next:** [[compilers/01-what-a-compiler-is|What a Compiler Is]]. It teaches the steps themselves, why they are split, and where most languages sit between interpreting and compiling.

## Related
<!-- bite: dab3c119-b878-4eec-afd7-a16661a7b73a -->

- [[compilers/index|Compilers index]] — what the subject is, what you will be able to do, and where to start.
- [[compilers/01-what-a-compiler-is|What a Compiler Is]] — the first lesson: the steps a compiler takes, from text to running program.

## About this lesson
<!-- bite: 23f2bf87-93c7-417e-8bcc-c905641dfc7d -->

**Level:** Beginner to Intermediate. **Covers:** what a compiler is, what it is for, and the route through this subject. **Sources:** the compilers subject index and its first lesson, What a Compiler Is.
