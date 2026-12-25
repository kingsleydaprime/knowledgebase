---
id: 67576b84-37e2-4d65-a6f3-b7f37b7bb907
---

# Introduction to Data Structures and Algorithms

**A data structure is a way of organising information so it is easy to use, and an algorithm is a step-by-step method for solving a problem.**

## Before you start
<!-- bite: d3069764-c1c0-4258-847c-4a7a66301aeb -->

You should be able to read a short program. [[programming-fundamentals/index|Programming Fundamentals]] teaches that starting point, and this subject assumes it rather than repeating how to code.

By the end of this lesson you can:

- say in your own words what data structures and algorithms are;
- name the route through this subject, from measuring cost to containers, trees, graphs and classic methods;
- say what you will have done by the end: pick the right container for a job, estimate how code slows down, and solve practice problems with a repeatable process;
- say what to have ready before [[dsa/01-loops-and-what-they-cost|lesson 01]]: nothing to install here, and only the short-program reading above.

## What data structures and algorithms are
<!-- bite: 6cffa279-14dc-4e54-9b23-f99d5d8b0c1d -->

Take a long list of names. Reading every name one by one works, but for a very long list it is slow. Halving an ordered list each time finds an item in far fewer steps. That difference, between a method that takes hours and one that takes a fraction of a second, is what this subject is about.

You will rarely build these from scratch at work, because languages provide them. But you will choose between them every day, and the choice decides whether your code is fast or painfully slow. They are also what most coding interviews test.

## Think of it like this
<!-- bite: 09a55c53-de65-419b-8eae-c517ef74d5d3 -->

Think of a contacts list. You could write names in the order you met people, which makes adding someone easy, but finding a name means reading the whole list. Or you could keep them in alphabetical order, which makes finding someone fast, but adding someone means squeezing them into the right place.

Neither way is best at everything. Each way of organising is good at some jobs and slow at others, and choosing well is most of the skill. The method you use to search the list is then a separate choice, and it can change the searching time from painfully slow to almost instant.

**Where the analogy stops working.** A paper list only needs writing and reading. In a computer, every container also has a cost in memory and in the work its own growth creates behind the scenes. Those hidden costs are part of what the lessons measure.

## What you'll learn in this subject
<!-- bite: 9391eac0-945e-4483-a8e0-1589c0d727ee -->

The lessons, in order:

- **Measuring how fast code is:** **Loops and What They Cost**; **Growth and Asymptotic Notation**, the shorthand for how code slows down.
- **The basic containers:** **Arrays**; **Dynamic Arrays**; **Hash Maps & Hash Sets**; **Linked Lists**; **Stacks and Queues**.
- **Recursion:** solving a problem by solving smaller copies of it.
- **Trees:** **Trees**; **Tree Traversal**; **Heaps & Priority Queues**; **Tries / Prefix Trees**, trees for words.
- **Graphs:** **Graphs**; **Graph Traversal**; **Graph Algorithms**; **Union-Find / Disjoint Set Union**; **Sparse Matrices** (planned).
- **Classic algorithms:** **Searching**; **Divide and Conquer**; **Sorting**; **Greedy Algorithms**; **Dynamic Programming**.
- **Extra techniques, read as needed:** **Amortised Analysis**; **Number Theory Basics**; **Leader / Majority**; **Max Slice**; **Bit Manipulation**; **Math and Geometry**.

By the end you will be able to estimate how code slows down as input grows, pick the right container for a job, explain how trees and graphs store connected things, search and sort efficiently, and recognise common problem shapes.

Read the lessons in order. Measuring cost comes first, because everything after it uses that language. Short question banks sit beside many lessons in this subject. They are practice for after a lesson, not lessons in their own right.

## Check your understanding
<!-- bite: c22641e2-0b5b-4305-b407-f2f12527673e -->

Try each one before you open the answer.

1. <!-- q: mcq id="1563f3fc" -->
   What is the main lesson of the contacts list picture?
   - [x] Each way of organising is fast at some jobs and slow at others
   - [ ] One ordering is best for adding, finding and every other job
   - [ ] The way of organising never affects speed

   <details><summary>Answer</summary>

   The first one. Choosing a container means choosing which jobs will be fast and which will be slow.

   </details>

2. <!-- q: open id="38556271" -->
   Why does this subject teach measuring cost before the containers?

   <details><summary>Answer</summary>

   Model answer: because the later lessons judge every container and method by what it costs as input grows. Measuring first gives the language for those judgements.

   </details>

3. <!-- q: gap id="91b0a2a0" answers="containers" -->
   The short question banks beside lessons are later practice, not lessons; the route itself goes through the real lessons, starting with loops and the basic ___.

   <details><summary>Answer</summary>

   Containers.

   </details>

## Before moving on
<!-- bite: 239d98a7-1278-4b4e-a61f-79f117d23d59 -->

**Done when** you can say, in your own words and without looking: what data structures and algorithms are, why no container is best at everything, and the main steps on the route through this subject.

**Next:** [[dsa/01-loops-and-what-they-cost|01 — Loops and What They Cost]]. It teaches the first skill of the subject: counting how many times code repeats.

## Related
<!-- bite: b5d66e92-b9d2-4408-8509-2e31d32c7415 -->

- [[dsa/index|Data Structures and Algorithms index]] — what the subject is, what you will be able to do, and where to start.
- [[dsa/01-loops-and-what-they-cost|01 — Loops and What They Cost]] — the first real lesson: counting how many times code repeats.

## About this lesson
<!-- bite: 5373e9cd-aacf-43e8-a207-94fec7e39c7c -->

**Level:** Beginner. **Covers:** what data structures and algorithms are, what they are for, and the route through this subject in order. **Sources:** the data structures and algorithms subject index and its first real lesson, Loops and What They Cost.
