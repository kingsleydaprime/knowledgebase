---
id: dee1db7d-3907-477e-b49c-9515be111ea5
---

# Introduction to Java

**Java is a programming language for building large programs that run on almost any computer, from bank servers to Android phones, and a program called the JVM runs code written once on different machines.**

## Before you start
<!-- bite: 4eb53b13-952a-43a7-b140-56e1d414b3a7 -->

You should have the basic ideas every language shares, such as variables, choices, loops and functions, or be ready to meet them again slowly in section 01. [[programming-fundamentals/index|Programming Fundamentals]] covers them if needed. No earlier Java is assumed: section 01 starts by installing it.

By the end of this lesson you can:

- say what Java and the JVM are for, mainly large, long-lived programs that many engineers must keep changing safely;
- name the six-section route, language, how Java runs, tooling, persistence, web and API material, and applied systems;
- say what you will write and study, small Java programs first and later system-shaped work from real projects, without mistaking reference summaries for practice;
- know what to have ready before [[languages/01-java/01-language/01-installing-and-setting-up-java|lesson 01]], which installs Java and your editor.

## What Java is
<!-- bite: f5994d05-757c-4f8f-baba-cd309f70f421 -->

Java is statically typed and compiled to bytecode before it runs. Types are declared and checked early, so a class of mistakes is caught before users meet them. The bytecode is portable, while the JVM that runs it is platform-specific. That is the practical meaning of write once, run anywhere.

The trade is deliberate verbosity for readability at scale: explicit types slow the first draft and help a large team change a codebase years later. That is why Java dominates large company backends and financial systems. This subject then goes beyond the language into the JVM, concurrency, tooling, databases and real systems, where Java earns its living.

One honesty distinction runs through the subject. Project-grounded notes are distilled from two things actually built during SIWES @ IT Consortium: a Spring Boot payment sandbox, direct-debit-sandbox-java, and a high-throughput CSV to MySQL pipeline over RabbitMQ, record-id-generator-java. They carry a Source line and real code, and the full project-embedded originals, with debugging narratives this domain trims, still live under record-id-generator-java/learning/ and direct-debit-sandbox-java/learning/.

Reference notes fill the [roadmap.sh Java](https://roadmap.sh/java) topics the projects never exercised, such as generics, collections, GC internals, testing, ORM and virtual threads. They are marked [reference — not yet exercised] where honest, and tied to project code wherever the link is genuine rather than forced. Reading about them is not having reps; the concurrency exercises are where that distinction bites.

## Think of it like this
<!-- bite: 3487df44-a060-4454-9843-b9f8ee4e99ef -->

Think of sheet music carried between orchestras. The music is written once in a shared notation, and each orchestra knows how to play it on its own instruments. Java code is similar in spirit: you write it once in a portable form, and the JVM on each machine is the player that turns that form into action there.

Where the analogy stops working is that the JVM does more than read the page aloud: later sections show it loading code, preparing it for speed, and cleaning up unused memory. Libraries, file habits and performance also still differ between machines, which is why this subject does not stop at the language.

## The key ideas, before you start
<!-- bite: 8520a3b0-016c-49f4-9bd0-1fa200bb4bea -->

Five ideas carry the whole subject. You don't need to remember them yet; each one gets its own section, named in brackets.

1. **Write once, run on the JVM.** Java is compiled to bytecode, and the JVM runs that same bytecode on any machine (section 02).
2. **Everything lives in a class.** You describe a kind of thing as a class and make objects from it (section 01).
3. **Types are checked before the program runs.** The compiler refuses a list of orders that gets a string pushed into it, and generics keep collections typed (section 01).
4. **Memory is cleaned up for you.** The garbage collector frees objects nothing points to any more (section 02).
5. **Many things can happen at once.** Java runs work on many threads, and virtual threads make thousands of them cheap (section 02).

## What you'll learn in this subject
<!-- bite: a16b4e04-cd0c-4156-b082-2f369b113059 -->

The reading order runs through six themed sections, from the language itself, to how it runs, to the tooling around it, then persistence, web and API material, and finally applied systems.

1. **01 — Language:** set up first (installing a JDK and an editor, and running a first program), then beginner to fluent, from fundamentals and object-oriented programming through generics, collections, functional programming, exceptions, modern Java and core APIs.
2. **02 — JVM and concurrency:** how Java runs, including internals, threads and the memory model, virtual threads, and unsolved exercises. This is the key section for a low-latency or systems target.
3. **03 — Tooling:** building, wiring, testing and observing, covering build tools, dependency injection, Lombok and builders, testing, and logging.
4. **04 — Persistence:** JDBC and data modelling, then ORM work with JPA and Hibernate.
5. **05 — Web and API:** moved, not duplicated, to the backend frameworks subject, because the language subject teaches the language and the frameworks subject teaches frameworks built on it. A signpost remains.
6. **06 — Applied systems:** project-grounded high-throughput work, from RabbitMQ messaging and ID generation to batch performance and Docker for Java apps, ending in a three-part capstone ([[languages/01-java/06-applied-systems/05-capstone-1-ingest-and-name-every-record|Capstone 1]], [[languages/01-java/06-applied-systems/06-capstone-2-store-idempotently-and-package|2]] and [[languages/01-java/06-applied-systems/07-capstone-3-measure-it-and-prove-it|3]]) where you build a CSV ingest pipeline that names every record, stores it idempotently, ships in Docker and is measured.

An [[languages/01-java/interview/index|interview bank]] follows, for when you can build and want to explain it under questions.

By the end, the aim is not just Java that compiles. It is understanding what the JVM does with your code, the tools and data choices around a real system, and which knowledge came from building versus reading.

**Have ready for [[languages/01-java/01-language/01-installing-and-setting-up-java|lesson 01]]:** a computer where you can install programs (Windows, macOS or Linux), a terminal you can open, and about half an hour. [[languages/01-java/01-language/01-installing-and-setting-up-java|Lesson 01]] installs a JDK and IntelliJ IDEA; nothing needs installing before it.

## Check your understanding
<!-- bite: 7593f399-967f-4b4d-a1cb-cff53f8ce4c8 -->

Try each one before you open the answer.

1. <!-- q: mcq id="1540863c" -->
   A note carries a Source line and real code distilled from the Spring Boot payment sandbox or the record pipeline. How should a reader classify it, in this subject's own terms?

   - [x] Project-grounded, because it came from one of the two things actually built and carries real code
   - [ ] Reference, because every roadmap topic is marked not yet exercised
   - [ ] A web framework lesson, because framework material lives elsewhere

   <details><summary>Answer</summary>

   Project-grounded. Reference marking is kept for topics the two projects never exercised.

   </details>

2. <!-- q: gap id="32f07743" answers="bytecode" -->
   Java source is compiled to ___, which is portable, while the JVM on each machine is the platform-specific part that loads and runs it.

   <details><summary>Answer</summary>

   Bytecode. That portability is the practical core of write once, run anywhere.

   </details>

3. <!-- q: open id="227966b5" -->
   In your own words, what does it mean that reading reference notes is not the same as having reps?

   <details><summary>Answer</summary>

   Model answer: reference notes explain topics the two real projects never exercised, and they are marked not yet exercised where honest. Understanding the explanation is useful, but it is not the same as having built, run and debugged with the idea yourself.

   </details>

## Before moving on
<!-- bite: 8b36f4d6-2fb7-42cf-a007-d95fc1a87f16 -->

Done when you can summarise, in your own words, what Java and the JVM are for, name the six sections in order, and tell a project-grounded note from a reference note.

**Next:** [[languages/01-java/01-language/01-installing-and-setting-up-java|01 — Installing and Setting Up Java]] in 01 — Language — it installs a JDK and your editor, and compiles and runs your first program.

## Related
<!-- bite: 06245487-f7ad-45e8-bbf4-1124103e0529 -->

- [[languages/index|Languages]] — the course map for every language subject.
- [[languages/01-java/01-language/01-installing-and-setting-up-java|01 — Installing and Setting Up Java]] — the next lesson: install a JDK, set up the editor, run a first program.

## About this lesson
<!-- bite: 4a701dd5-e879-4dd8-a6c4-41afb42d08fa -->

**Level:** Beginner to advanced. **Covers:** what Java and the JVM are for, the six-section route, the project-grounded versus reference distinction, and what to have ready before [[languages/01-java/01-language/01-installing-and-setting-up-java|lesson 01]]. **Sources:** the Java subject index, and Fundamentals for the typed, compiled and portable description.
