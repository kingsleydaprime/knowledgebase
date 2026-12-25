---
id: d6ad986f-9187-42f1-a66d-08a87c25dc08
---

# CPM and PERT Compared

**CPM and PERT are two versions of one method: both draw the network and run the passes, but CPM trusts one fixed duration per activity while PERT uses three estimates and gives a probability.**

## Before you start
<!-- bite: 32cb103c-e8c4-4da6-a1e4-b0a625f0bd1d -->

You should have read [[planning-and-scheduling/20-pert-2|20 — PERT 2]] and [[planning-and-scheduling/15-critical-path-method-2|15 — Critical Path Method 2]].

After this lesson you will be able to:

1. compare CPM and PERT on five points;
2. say which suits a given project, and why;
3. name the limits both methods share, and what GERT adds.

## What the two have in common
<!-- bite: 3aaa42f6-a5ef-406e-9d51-1a94e11e58f5 -->

Same network, same passes — so why do CPM and PERT ever disagree, and which one fits a project whose durations nobody truly knows?

Look back at parts 4 and 5. Both methods start the same way: list the activities, draw the network, run a forward and backward pass, find the critical path. PERT even uses CPM's passes, just with $t_e$ as the durations. They are two versions of one idea. The difference is in how much they trust the durations.

## Think of it like this
<!-- bite: b79f8a3b-b49c-4ce4-8dad-331887da7c27 -->

Think of measuring a table twice. With a ruler you get one number — the table is $120$ cm — and that is enough to order a cloth. Planning a picnic, you ask the weather: it might be sunny, most likely cloudy, possibly raining, and the honest answer carries a spread, not one forecast. You still decide, but you decide knowing the risk.

CPM is the ruler: one fixed duration per activity, exact arithmetic on trusted numbers. PERT is the forecast: three estimates per activity, and a probability instead of a promise. Both then do the same pass arithmetic underneath.

**Where the analogy stops working.** A ruler's number does not pretend, but a CPM duration is still somebody's estimate wearing a fixed number's clothes — the method cannot tell you that. And PERT's probability is only as honest as its three estimates, exactly like a forecast built on a guessed season.

## Terms used in comparing CPM and PERT
<!-- bite: 6ad93e90-66f1-4e20-b9b7-1245823ce80f -->

1. **Deterministic**: This describes a method using one fixed, known duration per activity. CPM is deterministic.
2. **Probabilistic**: This describes a method carrying uncertainty through three estimates and a distribution. PERT is probabilistic, assuming a beta distribution per activity.
3. **Critical path**: This is the longest chain of activities, shared by both methods — CPM on fixed times, PERT on expected times.
4. **GERT**: This is the graphical evaluation and review technique, an extension allowing probabilistic branching and loops, rarely used because networks become hard to solve by hand.
5. **Branching and loops**: These are GERT's additions — an activity that may or may not happen, and work sent back to an earlier activity after a failed test.

## The five differences
<!-- bite: 391848a5-4dfe-467f-a6d6-a8e7e8658abd -->

Asked in 2024/25 for 4 marks.

1. **The duration estimate.** CPM uses one fixed time for each activity: it is deterministic. PERT uses three times on a beta distribution: it is probabilistic.
2. **What it suits.** CPM suits repetitive, well-known work where durations are known from experience, such as construction. PERT suits new or uncertain work where nobody can give one confident time, such as research and development.
3. **The main question it answers.** CPM: "how can I trade time against cost?" PERT: "what is the chance of finishing by a given date?"
4. **Where it came from.** CPM: Du Pont, 1957, for plant construction and shutdowns. PERT: the US Navy, 1958, for the Polaris missile programme.
5. **What it adds.** CPM has time-cost crashing (part 6). PERT handles uncertainty and gives probabilities.

## Which would you use?
<!-- bite: a6470e1d-6d5e-49d3-aa82-2221e8ff9b92 -->

1. **Building the hundredth bungalow of the same design.** CPM: the builder knows exactly how long each step takes, and the useful question is whether overtime is worth paying for.
2. **Developing the first vaccine for a new disease.** PERT: nobody knows how long the trials take, and the funder wants the chance of being ready by winter.
3. **The fence and gate.** CPM is enough for a routine fence. If the site were in a flood zone and the weather mattered a lot, PERT would show how risky the deadline is.

Many real projects use both: PERT estimates for the uncertain activities, CPM for the rest, and crashing on top.

## Worked example 1: a pipeline shutdown, repetitive and cost-traded
<!-- bite: 022c093a-b3a3-47cb-9ad4-b82a43c6dc1c -->

**The test.** Ask the two deciding questions: are the durations known from repetition, and is the real question the chance of a date or the price of a shorter one?

**Knowns:** a pipeline shutdown done every year with the same valve sequence. Every duration is timed from past shutdowns. Management asks whether overtime crews are worth their cost to finish two days sooner.

**Want:** CPM or PERT, and why $=$ ?

| Question | Answer here | Points to |
|---|---|---|
| Durations known from experience? | Yes — timed on past shutdowns | **CPM**: one fixed time each is honest |
| Main question asked? | "What do two days saved cost?" | **CPM**: crashing, which is its home ground |

## Seeing worked example 1
<!-- bite: 7ec314b6-4599-4608-bb4f-b51a928cc86b -->

![CPM activities drawn as single fixed bars of 3, 5 and 2 against PERT activities drawn as ranges a to b with expected times marked: A ranges 3 to 5 with t_e 4, B ranges 4 to 8 with t_e 6, and C ranges 2 to 6 with t_e 4](images/ps-cpm-pert.svg)

Left side of the picture is this project: bars with one number each. Adding PERT ranges here would manufacture uncertainty the records do not support.

## Worked example 2: first-of-kind satellite software
<!-- bite: 9855f5fe-f13f-49f0-897a-cff7264d085d -->

**The test.** The same two questions, with the opposite answers.

**Knowns:** software for a satellite model that has never flown. Nobody can give one confident duration for the flight code or the ground tests. The funder asks for the chance of being ready before the launch window closes.

**Want:** CPM or PERT, and why $=$ ?

| Question | Answer here | Points to |
|---|---|---|
| Durations known from experience? | No — nothing like it has been timed | **PERT**: three estimates carry the doubt |
| Main question asked? | "What is the chance by the launch window?" | **PERT**: a probability, which CPM cannot give |

Right side of the picture is this project: each activity a range with its expected time marked, ready to be added along a path and turned into a chance.

## Worked example 3: a hospital with a routine half and a new half
<!-- bite: 2d5af9d7-c75c-4636-b137-5b09a35a1fda -->

**The test.** The same two questions, asked separately of each half of one project — the answer is allowed to differ by part.

**Knowns:** a hospital extension. The building work repeats the firm's last three hospitals, with timed durations, and the board asks what earlier completion would cost. The imaging software inside is the firm's first of its kind, and the board asks its chance of readiness for the opening.

**Want:** the method for each half $=$ ?

| Part | Durations known? | Question asked | Method |
|---|---|---|---|
| Building shell | Yes, from three past hospitals | "What does a week saved cost?" | **CPM** (with crashing) |
| Imaging software | No, first of its kind | "What is the chance it is ready?" | **PERT** |

Using both in one project is normal, as the list above noted: PERT estimates where durations are uncertain, CPM where they are known, crashing on the CPM part. Forcing one method over the whole hospital would either invent precision for the software or throw away timing records for the building.

## What both methods assume
<!-- bite: 6723827e-8b2b-4f37-bd54-6c61d7abe0af -->

Both rest on the same simplifications. Here they are:

1. **Every predecessor must finish before an activity starts.** Plain CPM and PERT use only finish-to-start links. (The precedence relationships of [[planning-and-scheduling/12-precedence-relationships-1|lesson 12]] and [[planning-and-scheduling/13-precedence-relationships-2|lesson 13]] relax this.)
2. **Activities can't repeat or loop back.** There is no "if the test fails, redo the design" in the network.
3. **The critical path is always the longest path.** Nothing else, such as a shortage of workers, sets the finish. (Part 7 shows how resources break this.)
4. **There is only one end event.** The project finishes in one way.

## Beyond both: GERT
<!-- bite: 340f22f7-fad8-47ae-b835-e9548ecaf2e3 -->

GERT, the graphical evaluation and review technique, is a rarely used extension that drops some of those limits. It allows **branching** (an activity may or may not happen, with a probability) and **loops** (a test that fails sends the work back). That makes it fit research projects better, but the networks are much harder to solve by hand, which is why it is rarely used.

The comparison showed one thing only CPM offers: trading time against cost. Part 6 is that trade, called crashing.

## Common pitfalls
<!-- bite: 2fe72aec-778c-49e7-a2ee-01f0272909a2 -->

1. **Saying PERT has no critical path.** It does, found with CPM's passes on the expected times.
2. **Swapping the origins.** CPM: Du Pont 1957. PERT: US Navy 1958.
3. **Calling CPM probabilistic.** CPM is deterministic.
4. **Choosing by project size instead of by uncertainty.** A huge repetitive build still suits CPM, and a tiny research task still suits PERT; the deciding questions are known durations and the question asked (worked examples 1 to 3).
5. **Presenting GERT as the standard next step.** GERT exists and answers loop-and-branch questions, but rarity is the point: hand-solved networks with loops are impractical for most projects.
6. **Assuming CPM has no uncertainty because it has no variance.** CPM hides uncertainty inside its single estimates; PERT exposes it in three numbers. Absence of a spread is a modelling choice, not knowledge.

## Limits: shared ground both methods stand on
<!-- bite: aeb7a8ef-de9e-4777-9fdb-b6a3e92268eb -->

- **Estimated inputs, exact arithmetic.** Both methods compute precisely from durations somebody estimated. A wrong network or a fantasy estimate passes through the passes untouched — the methods organise judgement, they do not replace it.
- **Finish-to-start, no loops, one finish.** The shared assumptions listed above hold for both in their standard forms; precedence relationships relax the first, GERT the second, and resources (part 7) challenge the longest-path logic itself.
- **Choosing is per project, even per half.** Worked example 3 is the normal case in real work: known parts under CPM, uncertain parts under PERT. A method forced over a whole mixed project misstates one half or the other.

## Check your understanding
<!-- bite: 0ad74a59-b51a-44a0-af05-6f129519e9db -->

Try each one before you open the answer.

1. <!-- q: mcq id="0e4a7d92" -->
   A firm builds the same model of transformer substation for the tenth time and wants to know whether paying for overtime is worth it. Which method fits best?

   - [x] CPM
   - [ ] PERT
   - [ ] GERT
   - [ ] None, it needs simulation

   <details><summary>Answer</summary>

   CPM: the work is repetitive with known durations, and the question is a time-cost trade, which CPM's crashing answers.

   </details>

2. <!-- q: gap id="5d81c3fb" answers="deterministic;probabilistic" -->
   CPM is ___ because it uses one fixed time; PERT is ___ because it uses three times on a distribution.

   <details><summary>Answer</summary>

   Deterministic, probabilistic.

   </details>

3. <!-- q: mcq id="a3f62e07" -->
   Which of these do CPM and PERT both assume? Choose all that apply.

   - [x] Activities cannot loop back
   - [x] Every predecessor must finish before an activity starts
   - [ ] Durations follow a normal distribution
   - [x] There is only one end event

   <details><summary>Answer</summary>

   The three limits. Neither assumes normal activity durations; PERT assumes beta.

   </details>

4. <!-- q: open id="f8c25b19" -->
   Give four differences between CPM and PERT.

   <details><summary>Answer</summary>

   Any four: CPM uses one fixed time (deterministic), PERT three times on a beta distribution (probabilistic); CPM suits repetitive work like construction, PERT new or uncertain work like research and development; CPM answers how to trade time and cost, PERT the chance of finishing by a date; CPM came from Du Pont in 1957, PERT from the US Navy in 1958 (Polaris); CPM has crashing, PERT handles uncertainty.

   </details>

5. <!-- q: open id="1b9e4d6a" -->
   What does GERT allow that CPM and PERT don't, and why is it rarely used?

   <details><summary>Answer</summary>

   GERT allows branching with probabilities (an activity may or may not happen) and loops (work sent back after a failed test). It is rarely used because such networks are much harder to build and solve by hand.

   </details>

## Check your understanding: worked problems
<!-- bite: c6179eaf-4f96-41ca-86a8-3b23541a0efa -->

Judge each project on its own facts, then compare your answer.

1. <!-- q: mcq id="1a5cff19" -->
   A firm is building the tenth identical warehouse from the same design, with every step timed from the previous nine. The board asks whether weekend overtime is worth paying for to open two weeks earlier. Which method fits best?
   - [x] CPM
   - [ ] PERT
   - [ ] GERT

   <details><summary>Answer</summary>

   CPM: durations are known from repetition, and the question is a time-cost trade — CPM's crashing territory, not a probability question.

   </details>

2. <!-- q: mcq id="62dd1f14" -->
   A team is running first-in-the-world trials for a new vaccine component. Nobody can give one confident duration for the trials, and the funder asks the chance of readiness before winter. Which method fits best?
   - [ ] CPM
   - [x] PERT
   - [ ] GERT

   <details><summary>Answer</summary>

   PERT: durations are genuinely uncertain with no timing history, and the question asked is a chance by a date — exactly what three estimates and a beta distribution are for.

   </details>

## Before moving on
<!-- bite: 1b4138e7-6a7b-46b9-a5a4-6e042aa9ed16 -->

You can compare CPM and PERT, pick one for a project, and name their shared limits. **Next:** [[planning-and-scheduling/24-crashing-1|24 — Crashing 1: Cost Slope and the Time-Cost Curve]].

## Related
<!-- bite: 3c5590d8-0813-4eef-ad99-07e41662cde3 -->

- Previous: [[planning-and-scheduling/22-pert-4|22 — PERT 4]] — PERT's last twists, before this comparison and the crashing part that follows.
- [[planning-and-scheduling/index|Planning and scheduling map]]

## About this lesson
<!-- bite: 6094e573-b507-414b-88c1-e36aae3f513f -->

**Level:** Intermediate. **Covers:** the five differences between CPM and PERT, choosing between them, their shared limits and GERT, with three traced choice scenarios (repetitive shutdown, first-of-kind software, and a mixed hospital).

**Where it sits:** in part 5 (PERT).

**Source:** the author's own SSG 513 study notes, section 5 (including the SIMS slides' list of limits). Brought to standard on 2026-12-13: an everyday picture, a terms list, a CPM-versus-PERT comparison picture drawn by `scripts/diagrams/planning_scheduling.py`, three traced choice examples, pitfalls extended from three to six, a limits section, and a worked-problems set. Existing quiz ids are unchanged, and the Next hand-off to [[planning-and-scheduling/24-crashing-1|lesson 24]] was verified.
