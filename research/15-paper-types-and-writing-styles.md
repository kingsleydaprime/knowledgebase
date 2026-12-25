---
id: 53df4959-d002-4e27-8d1d-82d695d34e5b
---

# Paper Types and Writing Styles

**A paper type is the kind of contribution a paper makes, and a writing style is the shape, tone and length a field and a venue expect for it.**

## Before you start
<!-- bite: 3ee3253b-fe76-49a0-9fa6-1bbcd97747aa -->

Read [[research/14-figures-tables-and-presenting-data-2|Figures, Tables and Presenting Data 2]] first, and have `paper.md` with its figures and Table 1. It also helps to remember the kinds of research from [[research/01-what-research-is|What Research Is]]: empirical, theoretical, systems and qualitative.

After this lesson you will be able to:

1. name the eight common types of paper, and what carries the contribution in each;
2. say how writing conventions differ between fields;
3. write the same result in the register different readers expect;
4. work out a venue's style by reading its recent papers, and write it down as a style sheet;
5. reshape your own paper to fit the type and venue you choose.

## What paper types are
<!-- bite: 8227cd49-8586-4955-9b03-faf1069d4c63 -->

There's no single template for "a research paper". A paper that proves a theorem, one that reports an experiment and one that surveys a field are built differently, because their contributions are different: a proof, a measurement, a map.

On top of that, every field has its habits. Machine-learning papers are short and fast; civil-engineering journal papers are long and formal; biology papers follow a strict pattern. Write in the wrong style and a reviewer reads you as an outsider before they've judged your idea. This lesson is about recognising which style a piece of work needs, and switching into it.

## Where we stopped
<!-- bite: e26713d2-3eab-4641-8e7b-4e00d6c205cc -->

`paper.md` is a complete draft with two figures and Table 1. It was written in a sensible, general style. In this lesson you decide what kind of paper it is and where it's going, then reshape it so its length, sections and tone match that place.

## Think of it like this
<!-- bite: a06bd4ce-c73d-46ca-bf45-64ffbc23c6ec -->

You'd tell the same news three ways. To your lecturer: "The trial finished; app B was right on 22 of 28 days." To your friend: "That app B is actually good o!" To a radio audience: "A Yaba student checked weather apps for a month. Here's which one to trust."

Same facts, different register, because the listener expects different things. Papers work the same way: the facts don't change, but what you lead with, how formal you are and how much you explain depend on who's reading.

**Where the analogy stops working.** You pick your register for a friend by feel. A venue's register is written down, partly in its author guide and mostly in its recent papers, and you can look it up.

## Eight kinds of paper
<!-- bite: 4ae672be-a981-4845-9bc1-9ec20ce2a2e4 -->

Each type has its own contribution, and one part of the paper grows to carry it:

![Eight kinds of paper, each with what its contribution is and the part of the paper that grows to carry it: empirical, experiments, the Results; systems, a thing you built and measured, the design and evaluation; theory, definitions and proofs; hardware and robotics, a device tested in the real world; survey, a map of a field, the taxonomy; position, an argument; short or workshop, one crisp idea; reproduction, someone else's result checked. The weather study is empirical, and short](images/rs-paper-types.svg)

A paper can mix types (a systems paper always has an empirical evaluation), but one type leads. The next few bites take them in groups.

## Empirical papers
<!-- bite: 4593a9cf-1161-4103-8f44-70cd11d9a37c -->

An **empirical** paper's contribution is a measurement: you ran an experiment or a study, and here's what you found. Most machine-learning papers are empirical, and so is the weather study.

1. **What grows:** Method and Results. Baselines, ablations, tables and figures.
2. **What reviewers check:** is the comparison fair, is the evidence enough for the claim, could it be luck?
3. **Typical sentence:** "We show empirically that app B called rain more accurately than a persistence guess over 28 days."

## Systems and hardware papers
<!-- bite: 6e225f44-d8b9-4e44-b4e2-3784ed2b396e -->

A **systems** paper's contribution is a thing you built: a database, a compiler, a scheduler. The paper explains its design and the trade-offs behind it, then measures it (speed, memory, cost) against the alternatives. "We built X, here's why it's shaped this way, and here's how it performs."

A **hardware or robotics** paper is the physical cousin: a device or robot, designed and then tested in the real world. These papers often add a video, discuss safety, and admit the gap between simulation and reality. A chip paper reports area, power and timing; a robot paper reports success rates over many trials.

## Theory papers
<!-- bite: c05a2829-a6aa-49d6-92ec-905e57ce8940 -->

A **theory** paper's contribution is a proof. It defines things exactly, states theorems, and proves them.

1. **What grows:** definitions, lemmas and proofs. Experiments are optional, and only illustrate.
2. **Style:** terse and formal. Every claim is either proved or cited. "Clearly" is used rarely, and only when it really is clear.
3. **Typical sentence:** "Theorem 2. If rain on different days is independent, with chance $p$ each day, then persistence is right on a fraction $p^2 + (1 - p)^2$ of days."

You read these slowly. You write them slowly too.

## Survey, position and reproduction papers
<!-- bite: 1f938f91-df28-4bfe-8dc9-26c87a7f8f9b -->

1. **Survey (review):** no new experiments. The contribution is *organisation*: a map of a whole field, sorting the work into a taxonomy and naming the open problems. A good survey saves every newcomer months.
2. **Position (vision):** argues *for* a view or a research direction. Persuasion leads, backed by evidence. "We argue that forecast apps in West Africa should publish their hit rates."
3. **Reproduction:** you repeat someone else's study and report whether the result held. Once rare, now valued, and a good first paper, because the method is already designed.

## Short and workshop papers
<!-- bite: 28d7b223-02ff-400d-8d87-4b849b63e111 -->

A **short paper** (often 2–4 pages) or **workshop paper** presents one crisp idea with early evidence. It doesn't need a complete, polished study, just one clear result honestly reported.

For a first paper this is the best target. The weather study fits exactly: one question, one month, one clear finding, with its limits stated. Trying to stretch it into a 12-page journal paper would mean padding, and reviewers can smell padding.

## How fields differ
<!-- bite: a57d8419-1a86-4029-a19a-6d9a08c965f6 -->

Even within one type, fields have their own habits:

1. **Computer science and machine learning:** conference papers first, preprints on arXiv, strict page limits (often 8 pages plus references), code released, related work sometimes near the end. Active voice: "we show".
2. **Engineering and physics:** journals first; longer, more formal, heavy on method detail; IEEE or Elsevier house styles.
3. **Biology, chemistry and medicine:** strict **IMRaD** (Introduction, Methods, Results and Discussion), with the passive voice still common in Methods.
4. **Social sciences and humanities:** argument-led essays, qualitative evidence, footnotes and author-year citations; papers can run to 10,000 words.

None of these is right or wrong. Each is a contract with its readers.

## One result in three registers
<!-- bite: 50315ee2-4762-4b0e-8b8d-7ca49e67e44a -->

Here is the weather study's main result written for three readers:

1. **A machine-learning workshop (empirical, short):** "App B called next-day rain correctly on 79% of 28 days, against 61% for a persistence baseline (paired sign test, p ≈ 0.09)."
2. **An engineering journal (formal, method-heavy):** "Over a 28-day observation period at a single site in Yaba, Lagos, forecasts from application B agreed with gauge-measured rainfall on 22 days (78.6%). The persistence forecast agreed on 17 days (60.7%)."
3. **A position paper (persuasive):** "Free weather apps differ more than their users realise: in a month-long check in Lagos, one was right about rain four days in five, while another did worse than simply always predicting rain."

Same numbers. Different order, formality and purpose.

## Reading the target style
<!-- bite: 90d932ca-965e-43b8-a160-61049c5b7aa0 -->

The surest way to learn a venue's style is to copy its successful papers, not their words, but their shape. Pick **three to five recent papers** from the exact place you'll submit to, and note for each:

1. **Length**, in pages and roughly in words.
2. **Section names and order.** Is Related work second or near the end?
3. **Voice.** "We" and active, or passive?
4. **How much method detail**, and whether there's a separate Limitations section.
5. **Figures and tables**: how many, and what kind.
6. **Citation style**: numbered `[1]` or author-year (Smith, 2020).
7. **The template**: the venue's Word or LaTeX template, and its page limit.

Write the answers down: that's a **style sheet**, and your next two lessons follow it.

## Step 1: name your paper's type
<!-- bite: ed5b1d7b-1eb6-48a3-bfa8-963b8a6bf682 -->

In `journal.md`, write two sentences: what type your paper is, and what carries its contribution. For the weather study: *"This is an empirical paper, written as a short one: its contribution is a measurement of three apps against two baselines, and Results carries it."*

If you find yourself writing "it's a bit of everything", pick the type of your strongest section. The others support it.

**Done when** your two sentences name one type and one carrying section.

## Step 2: choose a target
<!-- bite: c374dbfc-fcd4-4d8b-af35-62b4f18f554f -->

Choose where this paper is aimed. For a first study, the default is a **short paper (4 pages) for a student or regional conference that uses the IEEE conference template**: the format many engineering conferences in Nigeria and elsewhere use. Ask a lecturer which student conferences or workshops your faculty sends papers to; [[research/19-venues-and-publication|Venues and the Publication Process]] says more about choosing well.

If you have no venue yet, write for that default anyway. It's a sensible shape, and changing later is easy.

**Done when** `journal.md` names your target (or "IEEE 4-page short paper, venue to be chosen") and its page limit.

## Step 3: read three papers and write the style sheet
<!-- bite: 9feaf718-a9b7-4729-a37f-86f864d88780 -->

Find three recent papers from your target (or, for the default, three 4-page IEEE conference papers in an area near yours: search "IEEE conference" and your topic on Google Scholar). Read each with a first pass, as in [[research/02-reading-papers|Reading Papers]], and fill in a new file, `style.md`:

```markdown
# Style sheet: <venue>

- Length: __ pages including references; about __ words
- Sections, in order: ...
- Voice: ...
- Method detail: ...
- Limitations: own section / inside Discussion
- Figures and tables: about __
- Citation style: ...
- Template: ... (link)
```

**Done when** every line is filled from what you saw in the papers, not guessed.

## Step 4: reshape the paper to fit
<!-- bite: 886161e7-10f9-4eba-b5be-e3d4129608c9 -->

Compare `paper.md` with `style.md`, line by line:

1. **Length.** A 4-page IEEE paper with two figures and a table holds roughly 2,500 words. Check yours with `wc -w paper.md`, and cut or tighten to fit ([[research/12-scientific-writing-craft|lesson 12]]'s cutting pass again).
2. **Sections.** Rename and reorder them to match. A short paper often folds Related work into the Introduction.
3. **Voice and register.** Rewrite your main result sentence in the venue's register, as in [One result in three registers](#one-result-in-three-registers).
4. **Citation style.** Note it; the next lesson converts your references to it.

**Done when** the word count is within your budget, the sections match `style.md`, and your main result sentence reads like the papers you studied.

## Your project so far
<!-- bite: 77b494d6-6510-45d4-a695-31df62a2a586 -->

```text
my-study/
├── journal.md        ← + the paper's type and its target venue
├── reading-log.md
├── lit-review.md
├── plan.md
├── data-raw.csv
├── corrections.md
├── data.csv
├── analyse.py
├── figures.py
├── figures/
├── results.md
├── credits.md
├── style.md          ← NEW: the target venue's style sheet
└── paper.md          ← reshaped to the venue: length, sections, voice
```

**Done when** `journal.md` names the type and target, `style.md` is filled from three real papers, and `paper.md` fits its length budget and section order.

## Terms used in this lesson
<!-- bite: 5b6fb3cf-f0d3-4df4-a804-800aaabc228c -->

1. A **paper type** is the kind of contribution a paper makes: a measurement, an artifact, a proof, a map of a field, an argument or a check of someone else's result.
2. **Register** is the level of formality and the tone a piece of writing uses for its readers.
3. **IMRaD** stands for Introduction, Methods, Results and Discussion, the fixed structure of most science papers.
4. A **venue** is where a paper is published or presented: a journal, a conference or a workshop.
5. A **style sheet** is your written summary of a venue's expectations, taken from its recent papers.
6. A **short paper** is a 2–4 page paper presenting one clear idea with early evidence.

## Common pitfalls and traps
<!-- bite: a8469805-681d-4826-8b27-85d991a00fce -->

1. **Writing first, choosing the venue later**, then finding the paper is twice the page limit.
2. **Padding** a small study to look like a full journal paper.
3. **Mixing registers**: a chatty introduction and a terse, formal method.
4. **Judging style from one paper**: one author's habits aren't the venue's.
5. **Copying sentences** instead of shape. Borrow structure, never words.

## Check your understanding
<!-- bite: b14d6043-9582-47d9-ac46-310b6baea7de -->

Try each one before you open the answer.

1. <!-- q: mcq id="5b0e3d72" -->
   A paper describes a new irrigation scheduler, explains why it's designed the way it is, and measures how much water it saves against two older schedulers. What type is it, mainly?

   - [ ] Theory
   - [x] Systems
   - [ ] Survey
   - [ ] Position

   <details><summary>Answer</summary>

   Systems: the contribution is the thing built, with its design and trade-offs, then an evaluation. The measurements support the artifact.

   </details>

2. <!-- q: mcq id="a6c4f190" -->
   A paper reads 60 studies on solar dryers, sorts them into four families and lists what nobody has tested yet. It runs no experiment. What type is it?

   - [ ] Empirical
   - [ ] Reproduction
   - [x] Survey
   - [ ] Short paper

   <details><summary>Answer</summary>

   A survey (review): its contribution is the organisation of a field and its open problems.

   </details>

3. <!-- q: mcq id="d21f8a5e" -->
   What's the most reliable way to learn the style a particular conference expects?

   - [ ] Follow a general writing book
   - [ ] Ask an AI tool to guess
   - [x] Read three to five of its recent papers and note their length, sections, voice and citation style
   - [ ] Write freely, and let reviewers correct the style

   <details><summary>Answer</summary>

   The venue's recent accepted papers are the real standard. Its author guide gives the rules (page limit, template), and the papers show the habits.

   </details>

4. <!-- q: mcq id="f8e3c64b" -->
   Which sentence is in the register of a position paper?

   - [ ] "Over 28 days, app B agreed with the gauge on 22 days (78.6%)."
   - [x] "Farmers deserve to know which free forecast to trust, and app makers should publish their hit rates."
   - [ ] "Theorem 1. Persistence is optimal when rain days are independent."
   - [ ] "Table 2 lists the hit rate for each app."

   <details><summary>Answer</summary>

   A position paper argues for a view or direction. The others are empirical reporting, a theory statement and a figure reference.

   </details>

5. <!-- q: mcq id="0e9b7a2d" -->
   Your study is one month of measurements at one site, with a clear but modest result. Which target fits best for a first paper?

   - [ ] A 12-page journal paper
   - [x] A 4-page short or workshop paper
   - [ ] A survey of all weather forecasting
   - [ ] A theory paper

   <details><summary>Answer</summary>

   A short paper: one clear result, honestly reported, without padding. A full journal paper would need a longer, wider study.

   </details>

6. <!-- q: open id="94c2b8e1" -->
   Rewrite this result for an engineering journal, in a formal register with the numbers in full: "The new dryer was way faster: 6 hours vs 14!"

   <details><summary>Answer</summary>

   For example: "Across five batches, the solar dryer reduced cassava moisture below 13% in a mean of 6 hours, compared with 14 hours for open-air drying." It states the conditions (five batches), the measure (moisture below 13%) and both numbers, without exclamation or slang.

   </details>

## Before moving on
<!-- bite: 0364a12f-5780-45b1-b98c-04e866ae31df -->

You're done when you can name a paper's type and what carries its contribution; say how fields differ in length, voice and structure; write one result in different registers; and build a style sheet from a venue's recent papers. Your `paper.md` is reshaped to a named target.

Recap: there's no single paper template. The type (empirical, systems, theory, hardware, survey, position, short, reproduction) decides what carries the contribution, and the field and venue decide length, voice and shape. Learn a venue's style from its recent papers, write it down, and reshape your draft to fit.

**Next:** [[research/16-citations-referencing-and-tools|Citations, Referencing and Tools]]. Your style sheet names a citation style. Next you put every source into a reference manager and let it format your citations and reference list in that style, exactly.

## Related
<!-- bite: 312cda55-a20d-4c43-bcaf-137d0aa0e585 -->

- [[research/01-what-research-is|What Research Is]]: the kinds of research behind these paper types.
- [[research/11-anatomy-of-a-paper|The Anatomy of a Paper]]: the sections this lesson reshapes.
- [[research/19-venues-and-publication|Venues and the Publication Process]]: choosing where to submit.
- [[research/12-scientific-writing-craft|Scientific Writing Craft]]: the sentence habits that hold in every register.

## About this lesson
<!-- bite: 31aac9a2-2f1d-49ca-a2fe-53a975c73d0f -->

**Level:** intermediate. Part of the research subject, part B (writing it up). It covers the eight common paper types and what carries each one's contribution, how fields differ, one result written in three registers, and reading a venue's style from its papers. It moves the running study forward: the paper gets a type and a target, `style.md` records the target's style, and `paper.md` is reshaped to fit.

**Sources:** Zobel's *Writing for Computer Science* (paper types and venues); Simon Peyton Jones, "How to Write a Great Research Paper"; the IEEE author centre's guidance on conference templates. Written to the course standard on 2026-12-08; the picture comes from `scripts/diagrams/research.py`.
