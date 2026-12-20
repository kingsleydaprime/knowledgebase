---
id: 09a2b807-ccc8-4146-9259-457acaf24f95
---

# Technical Reports

A technical report sets out findings for someone who has to make a decision, giving the answer and the recommendation first and the evidence after.

## Before you start
<!-- bite: effd011a-5478-43ba-ad16-0cf16d27583f -->

Read [[research/22-lab-reports|Lab Reports]] first. You need the weather study's results (`results.md`, `figures/`) and `reports/report-template.docx` from [[research/21-what-reports-are|What Reports Are]].

After this lesson you will be able to:

1. say how a technical report is ordered differently from a paper, and why;
2. write an executive summary and recommendations a busy reader can act on;
3. compare options fairly with a weighted decision matrix, and check the answer survives a change of weights;
4. turn technical results into plain statements for a non-expert, without overclaiming;
5. use numbered sections and appendices so every reader finds their part.

## What a technical report is
<!-- bite: 919a3427-fb60-4c4a-94d3-bfa9b957ea42 -->

Companies, government agencies, NGOs and consultants run on technical reports: "Which generator should the factory buy?", "Is this bridge safe to reopen?", "Should the clinic switch suppliers?". Someone gathered the facts and the numbers; someone else, often not an engineer, has to decide.

So the report is built around that decision. The answer goes on page one. The reasons follow, in plain words. The method and data are all there, for anyone who wants to check, but in appendices, out of the decision-maker's way. As an engineer, writing these well is how your work actually changes what happens.

## Where we stopped
<!-- bite: 95b69e1b-4e4b-4e72-9cd4-30e9ad703e93 -->

`reports/` has the template and a finished lab report. Your weather study answered a research question for experts. Now the same results answer a practical question for a non-expert: **which free weather app should a group of people rely on?** The reader is the chairperson of a commuters' association, a market association, or your class group's admin: someone who'll tell members what to use.

## Think of it like this
<!-- bite: 0cd3e332-e13c-44d4-a566-b8695b11f8bc -->

Think of a mechanic after checking your car. They don't start with the history of the engine. They say: "Change the brake pads this week; the tyres can wait three months. Pads are ₦18,000." Then, if you ask, they show you the worn pad.

A technical report is the mechanic's answer, written down: decision first, reasons next, the worn pad in the appendix.

**Where the analogy stops working.** You can ask the mechanic questions on the spot. A report's reader can't, so it has to answer the obvious questions before they're asked: how sure are you, what are the risks, what would change your mind?

## Answer first
<!-- bite: 98bf5c4e-a374-472b-8678-0fcc6b355e57 -->

A paper builds up to its conclusion; a technical report starts with it:

![A research paper against a technical report, top to bottom. The paper builds up to its answer: abstract, introduction, method, results, discussion, and the conclusion last. The technical report gives the answer first: an executive summary that contains the answer, then the recommendations, then background, the options compared, the findings, and the method and data moved to appendices. An arrow shows the conclusion moving from the end of the paper to the front of the report](images/rs-report-vs-paper.svg)

## The usual order
<!-- bite: daa842b4-a1e7-4a33-a8b3-8e6a90ba6c02 -->

A technical report usually runs:

1. **Title page**: title, who it's for, who wrote it, date.
2. **Executive summary**, with the answer.
3. **Recommendations**, numbered.
4. **1 Introduction**: the question, why it's being asked, the scope.
5. **2 Options**: what was compared.
6. **3 Findings**: the evidence, option by option.
7. **4 Risks and limitations.**
8. **5 Conclusion.**
9. **Appendices**: method, data, calculations.

## The executive summary
<!-- bite: 1e4b3d9c-0f7d-454c-9765-828bd2055e2f -->

One page, often less. In this order:

1. **The question**, in one sentence.
2. **The answer**: "We recommend app B."
3. **The main reason, with one number**: "It called rain right on 22 of 28 days, against 15–18 for the other apps."
4. **The main limit or risk**: "This was one month in the rainy season; check again in the dry season."
5. **What to do next.**

**Test it:** if the chairperson read only this page and told every member to use app B, would that be the right thing? If they'd be misled about how sure you are, fix the summary.

## Recommendations people can act on
<!-- bite: 61591712-fa5d-4193-ade3-001335a2e081 -->

Number each recommendation, start with a verb, and make it specific:

1. **Weak:** "App B should be considered."
2. **Strong:** "Tell members to use app B for next-day rain decisions from next week."

Good recommendations say **who** does **what** and **when**, and are in priority order. For the weather study:

1. Recommend app B to members for next-day rain forecasts.
2. Tell members not to rely on app C for rain: it did worse than simply expecting rain every day.
3. Repeat the check for four weeks in the dry season before renewing the advice.

## Comparing options: a decision matrix
<!-- bite: 228590e1-93a1-4eba-b0d1-67f37af0fb9b -->

A decision-maker cares about more than accuracy: an app that eats data or shows endless adverts may lose members. A **weighted decision matrix** compares options on several criteria at once:

1. List the **criteria** the reader cares about.
2. Give each a **weight** (they add up to 1) saying how much it matters to *this reader*.
3. **Score** each option 1–5 on each criterion, from evidence.
4. Multiply and add: the **weighted total**.

## The weather study's decision matrix
<!-- bite: 10edb6e0-8920-49c6-904f-acfda6cddc05 -->

For the weather study, with rain and temperature scores from the results, and data use and adverts scored from a week of watching each app (example scores):

| Criterion | Weight | App A | App B | App C |
|---|---|---|---|---|
| Rain accuracy | 0.50 | 3 | 5 | 1 |
| Temperature accuracy | 0.20 | 3 | 5 | 1 |
| Low data use | 0.15 | 4 | 3 | 5 |
| Few adverts | 0.15 | 3 | 2 | 4 |
| **Weighted total** | 1.00 | **3.15** | **4.25** | **2.05** |

## Does the answer survive other weights?
<!-- bite: 742011b2-c244-4fd4-a98f-1e38b6a50154 -->

Weights are a judgement, so check whether a different judgement changes the answer. This is a **sensitivity check**.

App B's total, worked: $0.5 \times 5 + 0.2 \times 5 + 0.15 \times 3 + 0.15 \times 2 = 2.5 + 1.0 + 0.45 + 0.30 = 4.25$.

Now suppose members are on tight data plans, so data use matters most: rain 0.30, temperature 0.20, data 0.35, adverts 0.15. The totals become A 3.35, B 3.85, C 2.85. **App B still wins**, by less. Say so in the report: "The recommendation holds even if data use is weighted above rain accuracy." If the winner *had* changed, the report would have to say that the choice depends on what members value most, and ask the chairperson to decide.

## Writing for a non-expert
<!-- bite: f2e3ec43-975d-4137-8b22-d292f7ba719e -->

The chairperson doesn't know what a hit rate or a p-value is, and shouldn't have to.

1. **Translate measures**: not "a hit rate of 79%", but "right about rain on about 4 days in 5".
2. **Translate certainty**: not "p ≈ 0.09", but "a clear lead, but one month isn't enough to be sure it will hold all year".
3. **Never overclaim to sound helpful.** "App B is the best app in Nigeria" is false; "App B was the most accurate of the three we checked, in Yaba, in June" is true.
4. **Keep the technical version** in an appendix, so an expert can check the translation.

## Numbered sections and appendices
<!-- bite: 6af762b0-0c41-4a29-9d4b-bf0921d0cef7 -->

Technical reports number every section and subsection (1, 1.1, 1.2, 2…), so readers can say "see 3.2" in a meeting. Your template's heading numbering does it.

Put anything only some readers need in **appendices**, each lettered and referred to from the text:

1. **Appendix A**: the method (from `paper.md`'s Method).
2. **Appendix B**: the data table and the analysis output.
3. **Appendix C**: the full decision matrix with how each score was decided.

A useful rule: the body should make sense to the decision-maker without opening a single appendix.

## Step 1: score the options
<!-- bite: 4fe34fd8-4a7c-41af-96a9-5b3c73275144 -->

Add the criteria your reader cares about beyond accuracy. For an app, watch each for a week and note data use (your phone's data-usage settings show it per app), adverts per day, and whether it works offline. Write the evidence in `reports/tech-evidence.md`.

Choose weights for *your* reader, with a one-line reason each, and fill in the decision matrix. Then do one sensitivity check with weights you think a different reader might choose.

**Done when** every score has evidence behind it, the totals are worked, and you know whether the winner survives the sensitivity check.

## Step 2: write the body
<!-- bite: 6dabb6a2-8736-478f-9afe-58b9a2a9ca4b -->

Copy `report-template.docx` to `reports/tech-app-recommendation.docx`. Write sections 1–5 in numbered headings:

1. **Introduction**: who asked (or who will use it), the question, and the scope (three apps, one site, June).
2. **Options**: the three apps, and "no app" (assume tomorrow is like today) as the baseline.
3. **Findings**: one subsection per criterion, each with one figure or table and plain statements.
4. **Risks and limitations**: one season, one site, the scores that are judgement.
5. **Conclusion**: the answer and why, in a paragraph.

**Done when** the body makes sense to someone who never opens an appendix, and contains no unexplained technical term.

## Step 3: the summary and recommendations, last
<!-- bite: c9208754-9463-413d-9ebe-6eb19ce7ed6a -->

Now write the **executive summary** in the five moves above, and the **recommendations**, numbered, each starting with a verb and saying who does what by when. Put them at the front.

Move the method, data and full matrix into **Appendices A–C**, and refer to each from the body.

**Done when** the executive summary fits on one page, contains the answer and the main limit, and every recommendation is specific enough to act on tomorrow.

## Step 4: test it on the real reader
<!-- bite: a737a8fc-08d9-4183-8394-27cd560ec264 -->

Give the executive summary page alone to someone like your reader (not a student in your field). Ask them: "What would you tell members to do, and how sure are you?" If their answer matches yours, including the limit, it works. If not, rewrite the summary, not the reader.

Then export `tech-app-recommendation.pdf`.

**Done when** a non-expert, reading only the first page, gave back your recommendation and its main limit.

## Your project so far
<!-- bite: c1dc1cef-24bb-4848-9610-9b7324320b0b -->

```text
my-study/
├── ...
└── reports/
    ├── ...                            (formats, template, plan, lab report)
    ├── tech-evidence.md               ← NEW: data use, adverts, offline, for each app
    ├── tech-app-recommendation.docx   ← NEW: the technical report
    └── tech-app-recommendation.pdf    ← NEW
```

**Done when** the report leads with its answer, compares options with a matrix and a sensitivity check, speaks plainly to its reader, and passed the first-page test.

## Terms used in this lesson
<!-- bite: 88f7b342-faef-44d9-aa4d-30dee6895378 -->

1. A **technical report** sets out findings and recommendations for someone who must decide.
2. **Recommendations** are numbered, specific actions: who does what, and when.
3. A **weighted decision matrix** scores options on several criteria, each multiplied by a weight saying how much it matters.
4. A **weight** is the share of importance given to one criterion; the weights add up to 1.
5. A **sensitivity check** asks whether the answer changes when the assumptions (here, the weights) change.
6. A **baseline option** is "do nothing" or the simplest choice, included so the others have something to beat.

## Common pitfalls and traps
<!-- bite: 7051bb65-9c2e-4a05-a88c-7ec3870b2017 -->

1. **The answer on page 9.**
2. **"It is recommended that consideration be given to…"**: a recommendation with no action in it.
3. **Weights chosen to produce the answer you wanted.** Choose them from the reader's needs, before scoring, and run a sensitivity check.
4. **Jargon the reader can't follow**, or translations that overclaim.
5. **No baseline**: comparing options only with each other, not with doing nothing.
6. **Hiding the limits** to make the recommendation look stronger.

## Check your understanding
<!-- bite: a9840bb9-1bff-478b-bf91-b518f80a3b7f -->

Try each one before you open the answer.

1. <!-- q: mcq id="5d8e2b1a" -->
   Which recommendation is best?

   - [ ] "Solar lighting should be considered for the market."
   - [ ] "It may be beneficial to explore alternative lighting."
   - [x] "The market committee should install 12 solar street lights on the north row before the rainy season, at about ₦1.8 million."
   - [ ] "Lighting is important for safety."

   <details><summary>Answer</summary>

   It says who, what, where, when and how much, so the committee can act on it. The others give nothing to act on.

   </details>

2. <!-- q: exact id="c7f4a039" answer="3.6" -->
   An option scores 4 on cost (weight 0.6) and 3 on reliability (weight 0.4). What's its weighted total?

   <details><summary>Answer</summary>

   $0.6 \times 4 + 0.4 \times 3 = 2.4 + 1.2 = 3.6$.

   </details>

3. <!-- q: mcq id="1e9a6c58" -->
   After a sensitivity check, the winning option changes when cost is weighted above reliability. What should the report do?

   - [ ] Use whichever weights make the first winner win
   - [ ] Leave the sensitivity check out
   - [x] Say that the choice depends on whether cost or reliability matters more, and ask the decision-maker to choose
   - [ ] Recommend both options

   <details><summary>Answer</summary>

   When the answer depends on a value judgement, the report's job is to make that clear, and leave the judgement to the person who owns it.

   </details>

4. <!-- q: mcq id="8b3d5f72" -->
   Which sentence suits a technical report for a non-expert reader?

   - [ ] "App B's hit rate exceeded persistence (p ≈ 0.09)."
   - [x] "App B was right about rain on about 4 days in 5; one month isn't enough to be sure that holds all year."
   - [ ] "App B is definitely the best weather app."
   - [ ] "See Appendix B."

   <details><summary>Answer</summary>

   It translates the measure and the uncertainty into plain words without overclaiming. The first is for experts; the third overclaims; the fourth says nothing on its own.

   </details>

5. <!-- q: mcq id="f6a1c8e3" -->
   Where does the full data table belong in a technical report?

   - [ ] In the executive summary
   - [ ] In the recommendations
   - [x] In an appendix, referred to from the findings
   - [ ] Nowhere

   <details><summary>Answer</summary>

   An appendix keeps it available to anyone checking, while the body stays readable for the decision-maker.

   </details>

6. <!-- q: open id="0a5e7d94" -->
   Write a two-sentence executive summary opening for a report recommending which of two water pumps a farm should buy, using made-up numbers.

   <details><summary>Answer</summary>

   For example: "We recommend pump B: over five years it costs ₦340,000 less to run than pump A and delivers enough water for the full 2-hectare plot. Its one risk is that spare parts come from Lagos, two days away, so the farm should keep a spare impeller." It gives the answer, the main reason with a number, and the main risk with what to do about it.

   </details>

## Before moving on
<!-- bite: 9b38a06d-4b6e-48e1-814c-31cd7515c5b8 -->

You're done when you can order a technical report answer first, write an executive summary and specific recommendations, compare options with a weighted matrix and a sensitivity check, write for a non-expert without overclaiming, and use numbered sections and appendices. Your app recommendation report passed the first-page test.

Recap: write for the decision. Executive summary with the answer, then numbered recommendations, then the reasons, then limits, with the method and data in appendices. Compare options fairly, including a do-nothing baseline, check that the answer survives other weights, and translate results into plain words that stay true.

**Next:** [[research/24-siwes-and-internship-reports|SIWES and Internship Reports]]. A different kind of report: not one study, but six months of work, turned from a logbook into chapters.

## Related
<!-- bite: bfa1d934-32c5-4b74-b73d-8dce40cc771d -->

- [[research/21-what-reports-are|What Reports Are]]: executive summaries against abstracts.
- [[research/08-analyzing-and-interpreting-results-1|Analysing and Interpreting Results 1]]: the results being translated here.
- [[engineering-economics/index|Engineering Economics]]: comparing options by cost over time.
- [[engineering-design-and-prototyping/index|Engineering Design and Prototyping]]: decision matrices in design.
- [[research/26-technical-proposals|Technical Proposals]]: the persuasive document that comes before the work.

## About this lesson
<!-- bite: c240b5fe-066a-483b-8c7c-26677b53dc3a -->

**Level:** beginner to intermediate. Lesson 23 of the research subject, part D (reports). It covers the answer-first order, executive summaries, specific recommendations, the weighted decision matrix with a worked sensitivity check, writing for a non-expert, and numbered sections and appendices. It moves part D forward: the weather study's results become `tech-app-recommendation`, a report for a non-expert deciding which app members should use.

**Sources:** common practice in engineering consultancy and government technical reporting; the weighted decision matrix (Pugh-style weighted scoring) as used in engineering design. The data-use and advert scores in the matrix are example values. Written to the course standard on 2026-12-08; the matrix totals and the sensitivity check are asserted by `scripts/diagrams/research.py`, which also draws the picture.
