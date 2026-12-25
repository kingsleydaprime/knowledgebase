---
id: 3843b066-bc37-47ff-837d-ff322137e49b
---

# Introduction to Artificial Intelligence

**Artificial intelligence is building computer systems that do things we would call intelligent if a person did them, and this subject teaches the classical side: describing a problem exactly, then searching, reasoning and planning your way to a good answer.**

## Before you start
<!-- bite: 90b3a50d-4771-4a53-b5cc-86b48c46e66e -->

Nothing beyond school maths is needed to start. A few lessons use simple sums and the idea of a tree, a diagram that branches. Graphs, queues and stacks from [[dsa/index|Data Structures and Algorithms]] make the search lessons feel familiar, but they explain everything they use.

Before [[artificial-intelligence/01-foundations/01-what-ai-is|lesson 01]], think of one familiar intelligent-seeming system: finding a route, playing a computer game, building a clash-free timetable. You do not need to analyse it here.

By the end of this lesson you can:

- say in your own words what this subject is about;
- say how it differs from the learning side of AI;
- name its sections in order;
- say what you will have done, and what to have ready before [[artificial-intelligence/01-foundations/01-what-ai-is|lesson 01]].

## What artificial intelligence is
<!-- bite: eab355b1-758e-4215-bcb7-2dfeb0beb4f9 -->

The wider field covers systems that do what would need intelligence in a person, whether knowledge is written down as readable symbols or learned inside many numbers. This subject deliberately teaches one side, often called classical AI: describing problems, searching for solutions, playing games against an opponent, satisfying constraints, reasoning with logic, and planning actions.

The other side, where a system learns its rules from examples, is [[machine-learning/index|Machine Learning]]. [[ai-engineering/index|AI Engineering]] builds products on today's large language models trained by other people. Those neighbours are not this subject's job: a searching route planner or game player already does the work studied here.

That focus explains the running example: a hand-traced trip from Lagos to Abuja on a seven-city map.

## Think of it like this
<!-- bite: 2c6159d5-8992-48ba-a6cb-61cf23fcae7b -->

Think of a careful travel planner with a map and a notebook. At each junction they note roads tried, cost so far, and where they turned back. They carry a method for working a journey out, rather than memorising every journey.

Classical AI often works in that spirit. The problem is written down as named places, roads, states and rules, and the system explores possibilities in an organised way until it finds a route, move, plan or proof.

The analogy stops where the notebook fills up. Real search spaces grow explosively, information may be hidden, an opponent may change the position, and some problems have no single best exit. The route therefore covers measuring, guiding and pruning search, and representing knowledge.

## What you'll learn in this subject
<!-- bite: 5082a7a0-0d67-47de-83e2-04166102a1dc -->

Read the sections in order. Section 01 sets up the shared words, the small map recurs, and a checkpoint test comes after each of the first three sections.

- **01 Foundations** — what AI is, ways of knowing, approaches, history, agents, problem solving, and why possibilities multiply out of reach.
- **02 Uninformed search** — what search is, measuring methods, the basic methods on a map, comparisons, and puzzles as search.
- **03 Heuristic search** — guiding search with an estimate, trading guarantees for speed, local search, and choosing among methods.
- **04 Adversarial search** — games as search, choosing a move by looking ahead, and skipping branches that cannot matter.
- **05 Constraint satisfaction** — variables, allowed values and constraints, solved by backtracking.
- **06 Logic and knowledge** — representing knowledge, reasoning, programs as facts and rules, and expert systems.
- **07 Planning** — states, actions and goals, and searching for a plan.
- **08 Reasoning under uncertainty** — degrees of belief when rules must not be all or nothing.

More classical AI topics will be added later; the closing sections are where the subject currently ends.

By the end you will describe a task as a solvable problem, run the main searches by hand and choose between them, use estimates knowing when they keep the best answer, choose a game move by looking ahead, and backtrack through rule-defined puzzles.

## Check your understanding
<!-- bite: 912f7ce5-b47e-49bc-8fc5-1a8d087b1457 -->

Try each one before you open the answer.

1. <!-- q: mcq id="5c5e45c1" -->
   A timetable program tries assignments of rooms and times, backs out when a clash appears, and keeps going until every constraint is satisfied. It learns nothing between runs. How should it be classified?
   - [x] Classical AI: a described problem solved by searching possibilities
   - [ ] Machine learning, because timetables involve data
   - [ ] Not AI, because nothing was learned from examples
   - [ ] AI engineering, because it is a finished product

   <details><summary>Answer</summary>

   Classical AI. The knowledge is written as variables, values and constraints, and the program searches through possibilities. Learning is one way to do AI, not its definition.

   </details>

2. <!-- q: open id="01193947" -->
   In your own words, why does this subject spend its early sections on search rather than starting with language models or learning from data?

   <details><summary>Answer</summary>

   Model answer: this subject teaches the classical side, where problems are described exactly and explored. Search underlies routes, games, puzzles and planning, so it comes before its guided and adversarial versions.

   </details>

3. <!-- q: gap id="627e5dfa" answers="searching|search" -->
   In this subject's classical picture, the system describes the problem, then works towards an answer by ___ through the possibilities.

   <details><summary>Answer</summary>

   Searching. Lay out the possible states or actions, then look through them in an organised way.

   </details>

## Before moving on
<!-- bite: 33e87991-3c0d-4bdb-80fb-e050e60f3576 -->

This subject is the classical side of artificial intelligence: describe a problem in named parts, then search, reason, plan or play from that description.

**Done when** you can summarise in your own words what this subject is about, name its sections, and say what you will have done. Have ready before [[artificial-intelligence/01-foundations/01-what-ai-is|lesson 01]]: school maths, a branching tree, and one familiar system.

**Next:** [[artificial-intelligence/01-foundations/01-what-ai-is|01 — What Artificial Intelligence Is]] — the definition, the two families of AI, and the areas of the field.

## Related
<!-- bite: 9d041915-3445-41f1-a1ea-79f2229e168b -->

- [[artificial-intelligence/index|Artificial Intelligence]] — the subject index, with every section and checkpoint in reading order.
- [[artificial-intelligence/01-foundations/01-what-ai-is|01 — What Artificial Intelligence Is]] — [[artificial-intelligence/01-foundations/01-what-ai-is|lesson 01]], where the definition and families are taught properly.

## About this lesson
<!-- bite: e0619b21-2d59-42c0-b448-fd116e9a0e18 -->

**Level:** introductory, no maths needed to begin. **Covers:** what this subject is about, its classical neighbours, and the route through eight sections. **Sources:** the Artificial Intelligence subject index and [[artificial-intelligence/01-foundations/01-what-ai-is|lesson 01]].
