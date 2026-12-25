---
id: dfadaa96-eeb4-4dc9-87ed-a6ce5ab735db
---

# Introduction to Systems Engineering

**Systems engineering is making a large, complicated thing work as a whole when many teams build its parts and nobody understands every part alone.**

## Before you start
<!-- bite: c1ef0dd8-cd10-4991-ac5e-b353c612f0e8 -->

No special background is needed, though some experience building software or hardware helps everything click. There is no mathematics prerequisite to refresh first; the subject is mainly about clear language, requirements, interfaces and honest checking.

By the end of this lesson you can:

1. say what systems engineering is for, in one plain sentence;
2. explain why a system can fail even when every part passes its own test;
3. name the broad order of the route from framing a need to handling risk.

## What systems engineering is
<!-- bite: 592179d5-22be-40b6-b953-938b634a3793 -->

Systems engineering exists because failures often live between the parts. One team assumes another team handled a connection, a unit, a timing rule or a safety interlock. Each part meets its own specification, and the assembled whole still fails. The subject owns those gaps: turning vague needs into clear, testable requirements; breaking a system into parts and defining exactly how they connect; comparing design choices fairly instead of rigging the scoring; checking that the finished system is both built right and the right system; and hunting for likely failures before they happen in real life.

It began in aerospace and defence, where nobody can hold a whole aircraft or power grid in one head, but the same problem now appears in software and industry. A system can also have behaviour no single part has — flight, throughput, deadlock or a cascading failure. Because that behaviour belongs to the whole, it cannot be proved by inspecting parts one at a time. Most lifetime cost is also decided early, which is why clear requirements matter most when they feel like mere paperwork.

## Think of it like this
<!-- bite: ed0b2330-e762-4059-aa8f-a8abe4e3e9cf -->

Think of a large building project with separate teams for structure, power, plumbing and lifts. Each team can finish its own work correctly, yet the finished building can still fail people: the lift shaft was not left where the lift team expected, or the power room cannot be reached for maintenance. Somebody has to own the joins between the teams, not just the work inside each team. That somebody is the systems engineer, which is why systems engineers call themselves the "engineer of engineers": they don't build the structure, the power or the lifts, they make all of those engineers' work fit together and work as one building.

**Where the analogy stops working.** A building mostly stands still once finished. Many systems keep changing, being operated, upgraded and repaired for years, and their failures often appear only in use, under load, or when two changes meet. That is why this subject follows a system through its whole life, not only to the day it is handed over.

## What you'll learn in this subject
<!-- bite: b66e9ef3-b9ce-469b-a25a-462e1a462f6b -->

The route should be read in order.

- **What systems engineering is** — behaviour no single part has, classic system-level failures, and why early decisions lock in cost.
- **The postulates of systems analysis** — coming soon: the basic assumptions the analysis starts from.
- **Systems in nature** — coming soon: natural systems seen with the same vocabulary.
- **System dynamics** — coming soon: stocks, flows and feedback loops over time.
- **Requirements** — what makes a requirement good, why "can it be tested?" catches most bad ones, and tracing each requirement through the design.
- **The lifecycle and the V-model** — the standard stages, checking you built it right versus built the right thing, and how this relates to agile work.
- **Architecture and interfaces** — splitting a system by what it does, writing down exactly how parts connect, and leaving spare capacity.
- **Trade studies** — comparing design options fairly, spotting rigged scoring, and testing how sensitive the answer is.
- **Verification and validation** — the ways of checking a system, testing in realistic conditions, and why passing component tests is not the same as confidence in the whole.
- **Model-based systems engineering and modelling** — describing a system as a model instead of only documents, and digital twins.
- **Risk and failure analysis** — failure-mode tables, fault trees, failures hitting several parts at once, and how warning signs become normal.
- **Case study of an operational system** — coming soon: one real system followed through its whole life.

By the end you should be able to explain whole-system failure, write testable requirements and trace them, describe a lifecycle, break a system into parts with owned interfaces, compare options fairly, distinguish building it right from building the right thing, and find likely failures early with simple structured methods.

Read the lessons in order.

## Check your understanding
<!-- bite: 8d98202a-9ca4-4f61-976e-e1263cd13459 -->

Try each one before you open the answer.

1. <!-- q: mcq id="7e17a2a9" -->
   How can a system fail when every part meets its own specification?

   - [x] The parts were built for wrong, missing or mismatched assumptions between them
   - [ ] It cannot; passing parts guarantee a passing whole
   - [ ] Only if a part is obviously broken
   - [ ] Only after the system is switched off

   <details><summary>Answer</summary>

   The failure lives between the parts, or in an assumption nobody owned. Correct parts can still form a failing whole.

   </details>

2. <!-- q: open id="af598aee" -->
   In your own words, what is the difference between checking that something was built right and checking that it is the right thing?

   <details><summary>Answer</summary>

   Model answer: built right means it matches its specification and design. The right thing means it actually satisfies the original need in its real environment. A system can pass the first check and still fail the second.

   </details>

3. <!-- q: gap id="fc156aa1" answers="testable|tested" -->
   If you cannot write the test for a requirement, the requirement is not finished — a good requirement can be ___.

   <details><summary>Answer</summary>

   Tested. "Can it be tested?" is the quickest way to expose a vague requirement.

   </details>

## Before moving on
<!-- bite: d2d341ab-ae31-4b70-8b7e-6795fd1ea226 -->

Done when you can summarise this subject in your own words: what systems engineering owns, why correct parts can make a failing whole, and the broad order from requirements to risk.

**Next:** [[systems-engineering/01-what-systems-engineering-is|What Systems Engineering Is]] — behaviour no single part has, and why most cost is decided early.

## Related
<!-- bite: c2ec2eeb-e879-44bb-a0b0-bfa43f791da4 -->

- [[systems-engineering/index|Systems Engineering]] — the subject index, with the full route and which notes are coming soon.
- [[systems-engineering/01-what-systems-engineering-is|What Systems Engineering Is]] — [[systems-engineering/01-what-systems-engineering-is|lesson 01]], where the subject proper begins.

## About this lesson
<!-- bite: 624b76d8-f2a4-4064-a08a-eba168010b00 -->

- **Level:** Beginner. It covers what systems engineering is, the route in outline, and the honest coming-soon stops.
- **Sources:** the [[systems-engineering/index|subject index]] and [[systems-engineering/01-what-systems-engineering-is|lesson 01]]. Read this first, then [[systems-engineering/01-what-systems-engineering-is|lesson 01]].
