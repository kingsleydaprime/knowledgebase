---
id: 013e3a05-89b0-4e3e-8a02-120df00b4cb5
---

# Introduction to Programming Language Theory

**Programming language theory studies programming languages with mathematics: what a program means exactly, and what you can prove about it before it ever runs.**

## Before you start
<!-- bite: 205d692b-6965-4c43-a004-4e699d0b9e4c -->

You need logic and proof techniques, and confidence in at least one programming language. [[mathematics/02-discrete-math/02-logic|Logic]] and [[mathematics/02-discrete-math/03-proof-techniques|Proof Techniques]] from discrete mathematics teach the first two. [[theory-of-computation/index|Theory of Computation]] helps, but you do not need it before you start.

By the end of this lesson you can:

- say in your own words what programming language theory studies;
- name the route through this subject, from the smallest language to types and where the field is heading;
- say what you will have done by the end: read the notation researchers use, and explain where everyday language features came from;

## What programming language theory is
<!-- bite: f417dac5-7ce6-45df-8b42-505de931b667 -->

How to make a language run is the compiler's question. This subject asks a different one: what a program means, precisely enough to prove things about it before it runs, such as that a program can never fail with a type error, or that a loop always finishes.

It sounds abstract, and it is the most abstract subject in the vault. But most features you use came out of it, often decades before they appeared in everyday languages: generics, automatic type inference, automatic memory freeing, pattern matching, safe absence values, and ownership checking.

You can be an excellent engineer without this subject. What it gives you is the ability to understand why languages are designed the way they are, and habits such as making impossible states impossible to represent. [[programming-language-theory/01-what-pl-theory-is|Lesson 01]] teaches why the mathematical description is worth doing, and how to read its notation.

## Think of it like this
<!-- bite: dfc5930d-aa86-44c7-9f36-e9188f2d1109 -->

Think of the rules of a game written down so precisely that nobody has to argue about them. The rules say what a legal move looks like, what each move does, and which positions can never happen. With rules that exact, you can prove things about a game before anyone plays it.

That is the spirit here, applied to languages. Instead of saying a program feels like it should work, the subject writes down exactly what programs mean, then proves claims about them.

**Where the analogy stops working.** A game is small and finished. A programming language keeps growing, and its rules must cover every program anyone might write, including ones nobody has imagined yet. Writing rules that complete is the hard part, and some desirable proofs turn out to be impossible.

## What you'll learn in this subject
<!-- bite: a283e912-ce90-4098-bd5b-452723809d21 -->

The lessons, in order:

- **Foundations:** **What PL Theory Is**, why describe languages mathematically; **Lambda Calculus**, a tiny language of just functions that can still compute anything; **Semantics**, three ways to define exactly what a program means.
- **Types:** **Type Systems Formally**, what makes a type system safe; **Type Inference**, how languages work out types you did not write; **Curry–Howard and Proofs**, types as statements and programs as proofs of them.
- **Where the field is going:** **Effects and Substructural Types**, tracking what code does in its type, and the theory behind ownership checking.

By the end you will be able to read the notation researchers use, explain what it means for a type system to be safe, explain how a language works out types you did not write, and explain the link between types and logical proofs.

Read in order. The first notes are foundations. The middle notes are about types, with the payoff near their end. The last note is where the field is going.

## Check your understanding
<!-- bite: 6301f191-eb44-4c00-932c-620d6f70c6c9 -->

Try each one before you open the answer.

1. <!-- q: mcq id="04ccced8" -->
   Which question belongs to this subject rather than to building a compiler?
   - [x] What does this program mean exactly, and what can be proved about it?
   - [ ] Which keys does the computer have?
   - [ ] How many users will open the app today?

   <details><summary>Answer</summary>

   The first one. Building a language to run is the compiler's work. This subject defines meaning precisely enough to prove things before running.

   </details>

2. <!-- q: open id="f3b6b2c5" -->
   Why study an abstract subject if you can be an excellent engineer without it?

   <details><summary>Answer</summary>

   Model answer: because it explains why everyday languages are designed the way they are, predicts where they are heading, and gives habits such as making invalid data impossible to represent.

   </details>

3. <!-- q: gap id="f568a3fa" answers="meaning|mean" -->
   A compiler asks how to make a language run; this subject asks what a program ___.

   <details><summary>Answer</summary>

   Means.

   </details>

## Before moving on
<!-- bite: 42941c7a-4ebd-45ce-a2be-0540b38623ba -->

**Done when** you can say, in your own words and without looking: what programming language theory studies, how it differs from building compilers, and the main groups on the route through this subject.

**Next:** [[programming-language-theory/01-what-pl-theory-is|What PL Theory Is]]. It explains why describe languages mathematically, and teaches how to read the notation the subject uses.

## Related
<!-- bite: 9df192aa-caf7-4289-9e36-ec784140d03f -->

- [[programming-language-theory/index|Programming Language Theory index]] — what the subject is, what you will be able to do, and where to start.
- [[programming-language-theory/01-what-pl-theory-is|What PL Theory Is]] — the first lesson: why describe languages mathematically, and how to read the notation.

## About this lesson
<!-- bite: 024c10d9-fdf0-4023-b5d6-6ee6deefb182 -->

**Level:** Intermediate. **Covers:** what programming language theory is, what it is for, and the route through this subject. **Sources:** the programming language theory subject index and its first lesson, What PL Theory Is.
