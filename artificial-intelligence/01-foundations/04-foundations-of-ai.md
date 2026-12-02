---
id: 25ab4e43-35bb-4fa7-9e81-6176153090d4
---

# Foundations of AI

AI is built on ideas borrowed from six older fields, and people were dreaming of thinking machines long before there was a computer to build one on.

## Before you start
<!-- bite: a29087e1-d076-4b56-b7b3-de578e82b611 -->

Read [[artificial-intelligence/01-foundations/03-the-four-approaches-to-ai|The Four Approaches to AI]] first. This lesson links the six fields back to those four approaches.

After this lesson you will be able to:

1. name the six fields AI is founded on, and say what each one gave it;
2. name the thinkers before computers whose ideas AI grew from;
3. list the advantages and disadvantages of AI that the course gives.

## What this lesson covers
<!-- bite: a2a2becc-899f-41a5-ad9d-d361df7a0911 -->

AI didn't come from nowhere. Before anyone built a computer, philosophers were asking whether the mind works like a machine, and mathematicians were inventing logic and probability. AI took those ideas and turned them into programs.

This lesson is about those roots: the six fields AI stands on, and the people who dreamed of thinking machines before there was any machine to try it on. The next two lessons tell the story of what happened once computers arrived.

## Think of it like this
<!-- bite: 3132d6f4-d962-4bc4-9b66-59ec78c72c8a -->

Think of AI as a new house built with bricks from six older houses. Philosophy gave the question "can thinking be done by a machine?" Maths gave the tools to write thinking down exactly. Psychology showed how people actually think. Computer engineering built the machine to run it on. Control theory showed how a machine can correct itself. Linguistics showed how language is put together.

**Where the analogy stops working.** A house is finished one day. AI keeps borrowing new bricks, from statistics, from neuroscience, from economics, and it also hands its own ideas back to the older fields.

## Seeing the six fields
<!-- bite: 3730297d-ca8d-47f9-aa98-e0fd67951ab5 -->

Here are the six, each with the one thing it gave AI. The next two bites take them in turn.

![Six older fields feed into AI: philosophy (can a machine think?), mathematics (logic, computation, probability), psychology (how people think), computer engineering (the machine to run it on), control theory (feedback: act, check, adjust) and linguistics (how language is built), each joined to a central box labelled artificial intelligence.](../images/ai-foundations-fields.svg)

## The six foundations, part 1: philosophy, maths, psychology
<!-- bite: 812f23a0-0485-4234-9673-9e1c663154a4 -->

1. **Philosophy** asked the first question: is the mind a kind of machine? Long before computers, philosophers started describing thinking as a process with internal steps. Without that idea, "artificial intelligence" makes no sense.
2. **Mathematics** made those steps exact, in three areas. **Logic** gave rules for correct reasoning. **Computation** asked which problems can be computed at all, which led to complexity theory: which problems are fast and which are hopelessly slow. **Probability** gave a "degree of belief" for handling uncertainty. And **decision theory** joined probability with utility (how much you value an outcome) to say how to choose well.
3. **Psychology** studied how humans and animals think and act, and gave AI models of reasoning. It also strengthened the idea that people and animals can be seen as information-processing machines.

## The six foundations, part 2: computers, control, language
<!-- bite: 817653e8-7892-489c-9caf-6d49b53c3a8d -->

4. **Computer engineering** built the machine. Without fast computers, AI is just theory, and every jump in computer power has let AI attack bigger problems. AI gave back too: time-sharing, the linked list and object-oriented programming all came partly out of AI research.
5. **Control theory and cybernetics** asked how a machine can run itself. A thermostat measures the room, compares it with what you want, and adjusts. That loop of acting, getting feedback and adjusting to do better over time is exactly what an AI agent does.
6. **Linguistics** studied how language is built: formal grammars, syntax (structure) and semantics (meaning). AI needs all three to understand language, and they also shaped knowledge representation.

Notice how the six map onto the four approaches from the last lesson. Psychology feeds "think like humans". Logic feeds "think rationally". Decision theory and control theory feed "act rationally".

## Before computers: the dreamers
<!-- bite: f288c4ef-ff98-4505-a089-abfb443d426e -->

People have dreamed of thinking machines since ancient Greece. A few names built the road AI later walked on:

1. **Aristotle** wrote down rules for correct reasoning, the start of logic.
2. **Al-Khwarizmi** described step-by-step methods for calculation. The word "algorithm" comes from his name.
3. **George Boole** turned true and false into an algebra you can calculate with, the maths every computer runs on.
4. **Charles Babbage** designed a mechanical computer in the 1800s, a century too early to build it well.
5. **John von Neumann** described the stored-program computer in 1945, where the program sits in memory beside the data. Almost every computer since is built that way.

All of this was ideas, or machines that couldn't run them. AI as a field is only as old as the electronic computer.

## Advantages and disadvantages of AI
<!-- bite: 2cef5d7c-76e6-46ea-888a-f6e83330467f -->

The course lists these. Learn them as lists, because they're asked for directly.

**Advantages:**

1. More powerful and more useful computers.
2. New and improved interfaces, such as speaking to a device instead of typing.
3. Solving new problems that ordinary programs can't handle.
4. Better handling of information.
5. Relief from information overload: the system sorts and filters so you don't have to.
6. Turning information into knowledge.

## The disadvantages of AI
<!-- bite: 770dff57-8003-419b-9816-a27ebf200ad0 -->

And here are the disadvantages the course lists:

1. Increased costs.
2. Software development is difficult, slow and expensive.
3. There are few experienced programmers.
4. Few practical products have reached the market yet.

The last two points date from when the slides were written. Today there are many AI products, but the cost and difficulty points still hold.

## Terms used in this lesson
<!-- bite: 579a325c-c7e5-4eb8-9682-46e016f654ea -->

1. **Decision theory**: This is the mathematics of choosing well. It combines probability (how likely each outcome is) with utility (how much you value each outcome).
2. **Cybernetics**: This is the study of machines and living things that control themselves through feedback, such as a thermostat or a body keeping its temperature steady.
3. **Stored-program computer**: This is a computer that keeps its program in memory alongside its data, so it can be given a new program without being rewired. John von Neumann described it in 1945.

## Common pitfalls and traps
<!-- bite: 7b5b8634-a9c2-4209-98d9-c620eb42c203 -->

- **Listing only computer science as a foundation.** The course names six fields. Philosophy, psychology and linguistics are just as much a part of it as maths and engineering.
- **Mixing up the advantages and the disadvantages lists.** "Relief from information overload" and "new interfaces" are advantages; "increased costs" and "few experienced programmers" are disadvantages.

## Check your understanding
<!-- bite: 42d142c7-138a-48ca-bda5-c4cadd765d20 -->

Try each one before you open the answer.

1. <!-- q: mcq id="a5c2bec9" -->
   Which foundation of AI gave it the "degree of belief" used to handle uncertainty?

   - [ ] Philosophy
   - [x] Mathematics (probability)
   - [ ] Linguistics
   - [ ] Computer engineering

   <details><summary>Answer</summary>

   Mathematics, through probability. Decision theory then combines probability with utility to decide what to do.

   </details>

2. <!-- q: mcq id="652119b8" -->
   A thermostat measures the room, compares it with the setting, and switches the heater to close the gap. Which foundation of AI studies machines like this?

   - [ ] Linguistics
   - [ ] Psychology
   - [x] Control theory and cybernetics
   - [ ] Philosophy

   <details><summary>Answer</summary>

   Control theory and cybernetics: machines that run themselves through feedback. An AI agent's loop of acting, sensing and adjusting comes from the same idea.

   </details>

3. <!-- q: mcq id="dce3c330" -->
   The word "algorithm" comes from the name of which thinker?

   - [ ] Aristotle
   - [x] Al-Khwarizmi
   - [ ] George Boole
   - [ ] Charles Babbage

   <details><summary>Answer</summary>

   Al-Khwarizmi, who described step-by-step methods for calculation. Aristotle gave logic, Boole the algebra of true and false, and Babbage an early mechanical computer.

   </details>

4. <!-- q: mcq id="b856c883" -->
   Which of these are disadvantages of AI listed in the course? (choose all that apply)

   - [x] Increased costs
   - [x] Software development is difficult, slow and expensive
   - [ ] It relieves information overload
   - [x] There are few experienced programmers
   - [ ] It gives new and improved interfaces

   <details><summary>Answer</summary>

   Increased costs, slow and expensive development, and few experienced programmers are disadvantages. Relieving information overload and new interfaces are on the advantages list.

   </details>

## Before moving on
<!-- bite: a5af8a03-ebec-4d1b-a6af-c4ee2e8266f9 -->

You're done when you can name the six foundations with one thing each gave AI, name three thinkers from before computers and what each gave, and recite the advantages and disadvantages.

Recap: AI stands on philosophy, mathematics (logic, computation, probability, decision theory), psychology, computer engineering, control theory and linguistics. Aristotle, Al-Khwarizmi, Boole, Babbage and von Neumann laid the road, but until electronic computers there was nothing to run a thinking program on.

**Next:** [[artificial-intelligence/01-foundations/05-history-of-ai-1|History of AI 1: From Turing to the First AI Winter]]. The computer arrived in the 1940s, and one man had already worked out on paper what a computer could do, and then asked whether it could think: Alan Turing.

## Related
<!-- bite: cbd9bcc2-3b29-4bf3-8465-6d5146dd0077 -->

- [[control-theory/index|Control Theory]]: the feedback idea that AI borrowed, in depth.
- [[information-theory/index|Information Theory]]: another branch of the mathematics AI stands on.

## About this lesson
<!-- bite: 7e1b13dd-cda4-4242-beb7-5f90a6de6e99 -->

**Level:** introductory, no maths. Lesson 4 of section 01 (foundations). It covers the six foundations of AI, the thinkers before computers, and the advantages and disadvantages of AI.

**Source:** University of Lagos SSG 518 Module 1 slides, *Introduction/History* (the foundations, and advantages and disadvantages). Until 2026-12-01 this lesson was "Foundations and History of AI"; the history now has two lessons of its own, [[artificial-intelligence/01-foundations/05-history-of-ai-1|History of AI 1]] and [[artificial-intelligence/01-foundations/06-history-of-ai-2|History of AI 2]], told from Turing onwards.
