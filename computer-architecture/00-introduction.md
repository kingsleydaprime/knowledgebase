---
id: f9798e07-754b-44f2-8b31-0335f31c57ac
---

# Introduction to Computer Architecture

**Computer architecture is how a processor is designed: how it reads and runs your program's instructions, and how it gets data from memory fast enough to keep busy.**

## Before you start
<!-- bite: e63fa07b-4112-491a-93f2-7f7d759b9923 -->

You need basic programming, and an understanding of how code slows down as its input grows. [[dsa/03-algorithms/01-complexity-analysis/01-growth-and-asymptotic-notation|Big-O notation]] teaches that measuring language. Reading [[how-computers-work/index|How Computers Work]] first helps a lot, but it is not required.

By the end of this lesson you can:

- say in your own words what computer architecture studies;
- name the route through this subject, from stored bits to measuring speed;
- say what you will have done by the end: explain why equally fast-looking code can differ greatly in speed, and lay out data so it is fast to read;
- say what to have ready before [[computer-architecture/01-what-architecture-is|lesson 01]]: nothing to install here, and the basic programming and growth ideas above.

## What computer architecture is
<!-- bite: 1a792576-b25d-47a3-ad2e-42f3ddee5091 -->

Your code is translated into very simple instructions, such as adding two numbers or copying a value from memory. The processor runs billions of them a second. To manage that, it uses tricks: it works on several instructions at once, guesses which way conditional statements will go before it knows, and keeps recently used data in small, very fast memories called caches.

Those tricks are why two pieces of code that look equally fast can differ by ten or thirty times. Measuring how code slows down as input grows explains part of the story. This subject explains the rest, and mostly the answer is memory.

## Think of it like this
<!-- bite: 87b8257d-e261-43eb-a42b-fcd7f2159b73 -->

Think of a very fast cook working from recipe cards. The cards tell the cook one simple step at a time. The cook can prepare several steps at once, guess what the next card will ask for, and keep the ingredients used most often on the bench within reach. Fetching an ingredient from a distant storeroom takes far longer than reaching for one on the bench.

That bench-versus-storeroom difference is most of this subject. The processor is rarely waiting for its own thinking. It is waiting for data.

**Where the analogy stops working.** A cook decides what to do next. A processor follows simple instructions at enormous speed, and its guesses and shortcuts are built into the machine, not chosen dish by dish. The same program can therefore run at very different speeds on different machines.

## What you'll learn in this subject
<!-- bite: 6502cac7-4c75-427b-a98f-ffbf72d1f135 -->

The lessons, in order:

- **Foundations:** **What Computer Architecture Is**; **Data Representation**, how numbers, decimals and text are stored as bits; **Instruction Sets**, the instructions a processor understands; **Assembly**, reading the processor's instructions; **Macro Assemblers and Conditional Assembly** (planned).
- **How a processor goes fast:** **The Datapath**, the steps taken to run each instruction; **Pipelining**, working on several instructions at once; **Branch Prediction and Speculation**, guessing which way a conditional will go.
- **Memory:** **The Memory Hierarchy**, caches and why reading memory in order is fast; **Caches in Depth**, how caches are organised and kept in agreement.
- **More speed, several cores, and measuring:** **Out-of-Order and Superscalar**, running instructions out of order when it is safe; **Multicore and Memory Models**, several processors sharing memory; **Performance**, measuring first, then fixing the biggest thing.

By the end you will be able to read simple assembly, explain why memory is usually the bottleneck, lay out data so it is fast to read, and measure where a program's time actually goes.

Read in order. The early notes are foundations. Then come the parts about how a processor goes fast, the parts about memory, and finally several cores and measuring speed.

## Check your understanding
<!-- bite: c460a0b6-1e99-4f65-8d6d-b9867556078c -->

Try each one before you open the answer.

1. <!-- q: mcq id="c5f532e2" -->
   Why can two loops with the same growth rate run at very different speeds?
   - [x] One may wait far more often for data from memory than the other
   - [ ] One loop is always written in a different colour
   - [ ] The faster loop has fewer letters in its name

   <details><summary>Answer</summary>

   The first one. Growth measures how work rises with input size. Architecture explains the waits for data and other machine effects that growth alone does not show.

   </details>

2. <!-- q: open id="25586a01" -->
   In plain words, what is the processor usually waiting for in this subject's picture?

   <details><summary>Answer</summary>

   Model answer: data from memory. Keeping recently used data in very fast nearby memories helps, because fetching it from slower memory takes much longer.

   </details>

3. <!-- q: gap id="93971926" answers="memory" -->
   To predict speed in this subject, count how much ___ you touch, not only how many operations you do.

   <details><summary>Answer</summary>

   Memory.

   </details>

## Before moving on
<!-- bite: 7b5c806f-10f0-4121-b8d1-3d187e226922 -->

**Done when** you can say, in your own words and without looking: what computer architecture studies, why memory explains so many speed differences, and the main groups on the route through this subject.

**Next:** [[computer-architecture/01-what-architecture-is|What Computer Architecture Is]]. It teaches the agreement between software and processor, and how long different operations take.

## Related
<!-- bite: 7c4f310c-2954-4256-993f-6344eb254dc9 -->

- [[computer-architecture/index|Computer Architecture index]] — what the subject is, what you will be able to do, and where to start.
- [[computer-architecture/01-what-architecture-is|What Computer Architecture Is]] — the first lesson: the agreement between software and processor.

## About this lesson
<!-- bite: 5963022e-18d4-454a-a36f-0fa75b32cac8 -->

**Level:** Beginner to Intermediate. **Covers:** what computer architecture is, what it is for, and the route through this subject. **Sources:** the computer architecture subject index and its first lesson, What Computer Architecture Is.
