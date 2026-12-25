---
id: c9365aba-edc1-4cee-97b5-6c7d5cfd251e
kind: reference
---

# Research and Paper Writing Question Bank

Extra practice questions for the whole subject, grouped by part, each with a worked solution. Use it alongside the quizzes at the end of each lesson: the quizzes test one lesson, these questions make you pick the right lesson's ideas yourself. Try each question closed-book first, open the solution only after you have an answer, then compare step by step.

**Where the questions come from:** every question here was written from the lessons, with fresh examples and fresh numbers. There is no past paper for this subject in the vault's sources, so no question carries a paper label. Every number in a solution is asserted in `scripts/diagrams/research.py` (`wave28_bank_checks`, plus the earlier diagram functions) before use.

## Part A: Doing the research

[[research/01-what-research-is|Lesson 01]]–[[research/10-research-ethics-and-integrity|lesson 10]]: what research is, reading and finding a question, sharpening it into metrics and a hypothesis, designing a fair study, analysing it honestly, and keeping it honest.

### Report or research? (from the lessons)

**A student's school-magazine article summarises what a textbook says about how vaccines work, accurately and in her own words. Is it research or a report, and what is missing for it to become research?**

<details><summary>Solution</summary>

It is a report: it gathers and summarises knowledge that already exists, however well written. Research needs a contribution — one new thing nobody knew before, produced by measuring, proving, building or observing something yourself, explained so others can check it. The article becomes research only if she adds such a checkable new piece, for example measuring how a local clinic's cold-chain actually performs and reporting what she found.

**Revise:** [[research/01-what-research-is|01 — What Research Is]].

</details>

### Choosing the next pass (from the lessons)

**You have skimmed a paper's title, abstract, headings and figures, and you want to decide whether its main claim is correct enough to cite in your literature review. Which pass do you do next, and what do you do in it?**

<details><summary>Solution</summary>

Pass 2, the walk-through: read the whole paper, skipping proofs, but study every figure and check the argument's steps in order. Pass 1 (the flyover: category, context, correctness, contributions and clarity) only decides whether a paper deserves Pass 2. Pass 3, the deep dive — rebuilding the work yourself — is for the few papers your study depends on, not for a claim you merely cite.

**Revise:** [[research/02-reading-papers|02 — Reading Papers]].

</details>

### FINER on a new question (from the lessons)

**A student proposes: "What is the best borehole pump for Nigerian villages?" Run FINER on it and rewrite it as a question that passes.**

<details><summary>Solution</summary>

Feasible: "best" for all of Nigeria is not doable by one student — fail. Interesting and relevant: yes, water matters. Novel: too broad to be novel about anything specific. Ethical: yes. Relevant: yes. The rewrite pins the fuzzy words down: "For three hand pumps sold in one market town, which fills a 1,000-litre overhead tank fastest over 20 timed fills in the rainy season?" Now the population, the options, the measure (fill time), and the scope are all fixed, and one student can actually run it.

**Revise:** [[research/03-finding-a-problem-and-literature-review|03 — Finding a Problem and the Literature Review]].

</details>

### Hit rate and average error on a fresh week (from the lessons)

**An app is scored for 12 days: it is right about rain on 9 days. For four days its forecast highs are 28, 31, 30, 33 °C and the measured highs are 27, 32, 30, 30 °C. Find its rain hit rate and its average temperature error.**

<details><summary>Solution</summary>

Hit rate = days right ÷ days counted = 9 ÷ 12 = **0.75, or 75%**. Daily errors, ignoring sign: |28−27| = 1, |31−32| = 1, |30−30| = 0, |33−30| = 3 degrees. Average error = (1+1+0+3) ÷ 4 = 5 ÷ 4 = **1.25 °C**. Both numbers needed the exact rules from the plan first — what counts as "said rain", what counts as "rained", and that error ignores which way the forecast was wrong.

**Revise:** [[research/04-research-questions-and-hypotheses-1|04 — Research Questions and Hypotheses 1: Turning Fuzzy Words into Measurements]].

</details>

### A falsifiable hypothesis for a solar dryer (from the lessons)

**Write a falsifiable hypothesis and its null for a study of a new solar dryer, and name the result that would prove the hypothesis wrong.**

<details><summary>Solution</summary>

Hypothesis (H₁): "Cassava slices dried in the new solar dryer reach 13% moisture at least 2 hours sooner than slices dried in open air, over 10 batches." Null (H₀): "The solar dryer takes no longer than open air to reach 13% moisture." Turned wrong by data: if the dryer's average drying time is equal to or slower than open air's across the batches, H₁ falls. "The dryer is better" would not do — no result could prove it wrong, because "better" has no number attached.

**Revise:** [[research/05-research-questions-and-hypotheses-2|05 — Research Questions and Hypotheses 2: Variables, Falsifiable Hypotheses and a Dated Plan]].

</details>

### Beating "always pass" (from the lessons)

**A model predicts whether students pass a course and is right 86% of the time. In the same data, 84% of students pass. What does the baseline tell you?**

<details><summary>Solution</summary>

The simple baseline "always say pass" is already right 84% of the time, so the model beats a guess anyone could make by only 2 percentage points. Without the baseline, 86% sounds strong; with it, the model has learned almost nothing beyond the majority answer. A result means something only next to the baselines it must beat — here, always-pass, and then the best prior-work result from the literature review.

**Revise:** [[research/06-methodology-and-experiment-design-1|06 — Methodology and Experiment Design 1: Changing Only What You Test]].

</details>

### Which validity is under attack? (from the lessons)

**A pump study measures "how much people trust the pump" by counting how many times each household uses it in a day. A reader objects: "Use is not trust — a household with no other water source uses a pump it distrusts." Name the validity attacked and one threat of each of the other three kinds for this study.**

<details><summary>Solution</summary>

Construct validity: the metric (uses per day) does not measure the thing cared about (trust). Internal threat: households given the new pump also got a new drilled borehole the same week, so any change could be the borehole, not the pump. External threat: one village in one rainy season — the result may not hold in a dry-season town with different soils. Statistical threat: with very few households, a gap of a few uses could be luck rather than a real difference. Naming all four, with what was done about each, is exactly what a threats-to-validity section is for.

**Revise:** [[research/07-methodology-and-experiment-design-2|07 — Methodology and Experiment Design 2: Validity, Threats and the Pilot]].

</details>

### The sign test by hand (from the lessons)

**Two methods disagree on 11 days. Method X wins 8 of those days and Y wins 3. Treat each disagreement day as a fair coin flip if the methods are equally good. Find the p-value for X winning at least 8.**

<details><summary>Solution</summary>

The days both methods got right or both wrong say nothing about which is better, so only the 11 disagreement days count. Ways for X to win 8, 9, 10 or 11 of 11: C(11,8) + C(11,9) + C(11,10) + C(11,11) = 165 + 55 + 11 + 1 = 232, out of 2¹¹ = 2048 equally likely outcomes. So p = 232 ÷ 2048 ≈ **0.113**: if the methods were equally good, a split this lopsided would happen about 11 times in 100 by luck — above the usual 0.05 line, so luck cannot be ruled out on 11 days.

**Revise:** [[research/08-analyzing-and-interpreting-results-1|08 — Analysing and Interpreting Results 1: Real or Luck — the Coin-Flip Test]].

</details>

### Correcting for four tests (from the lessons)

**You test four apps against a baseline, each at the usual 0.05 line. What line should each test use under the Bonferroni correction, and why?**

<details><summary>Solution</summary>

Divide the line by the number of tests: 0.05 ÷ 4 = **0.0125 per test**. Run four tests and, by luck alone, about one in twenty such families of tests produces a "significant" result at 0.05 even when nothing is really better — more tests, more chances for luck to flatter one of them. The correction makes the whole family keep the 0.05 standard, and the dated plan is what stops you quietly testing a fifth way and reporting only that one.

**Revise:** [[research/09-analyzing-and-interpreting-results-2|09 — Analysing and Interpreting Results 2: Saying Only What You Showed]].

</details>

### Mistake, grey zone, or misconduct? (from the lessons)

**Classify each act: (a) a typo copied a reading of 32 for 23, corrected the next day with a dated note; (b) a researcher drops the one storm week "because it was unusual" and does not mention it; (c) a missed gauge reading is filled in from memory so the table looks complete.**

<details><summary>Solution</summary>

(a) An honest mistake: fixed openly and logged, so the data trail still shows what happened. (b) The grey zone — a questionable research practice: quietly dropping inconvenient data makes the work look stronger than it is, even without inventing anything. (c) Fabrication, one of the three bright lines (fabrication, falsification, plagiarism): numbers that were never measured are presented as measurements. The cure for all three is the same habit: keep the raw data, log every correction with its date, and report what you actually did, including the storm week.

**Revise:** [[research/10-research-ethics-and-integrity|10 — Research Ethics and Integrity]].

</details>

## Part B: Writing the paper

[[research/11-anatomy-of-a-paper|Lesson 11]]–[[research/18-authoring-tools|lesson 18]]: the paper's shape and order, writing clearly, figures and tables, paper types and venues' styles, citations, and authoring tools.

### Writing a paper results-first (from the lessons)

**In what order should you draft a paper's sections, and why not title-and-abstract first?**

<details><summary>Solution</summary>

Draft from the middle out: Results first, then Discussion, Method, Introduction and Related work, and Conclusion, with Acknowledgements and References alongside — and the title and abstract last of all. The abstract must shrink the finished paper into five moves (problem, gap, what you did, key result, why it matters), so writing it first means guessing at results you do not have yet. The storyline sentence — "This study shows that ___" — is written before the skeleton, so every section can be checked against the one argument the paper makes.

**Revise:** [[research/11-anatomy-of-a-paper|11 — The Anatomy of a Paper]].

</details>

### Reading a draft backwards (from the lessons)

**A draft's topic sentences read: (1) "Rain gauges matter in Lagos farms." (2) "App B was right on 22 of 28 days, against 17 for guessing like today." (3) "The weather has always been important to people." What does a reverse outline tell you?**

<details><summary>Solution</summary>

List the topic sentences in order and read them as the argument. Sentence 2 is the point; sentences 1 and 3 are general background that could open — or pad — any paper, and 3 adds nothing the argument needs. The fix is structural, not cosmetic: lead with the point (or the gap sentence 2 answers), move the general background into one short opening, and cut sentence 3. If a draft's topic sentences do not form an argument on their own, fix the structure before polishing sentences.

**Revise:** [[research/12-scientific-writing-craft|12 — Scientific Writing Craft]].

</details>

### How much does a cut axis exaggerate? (from the lessons)

**Two bar charts show scores of 72% and 48%. The dishonest chart starts its axis at 40%. How many times taller does the 72% bar look than the 48% bar, and what is the honest ratio?**

<details><summary>Solution</summary>

On the cut axis the visible bar lengths are 72−40 = 32 and 48−40 = 8 units, so the taller looks **4.0 times** the shorter. From zero the lengths are 72 and 48, a ratio of 72 ÷ 48 = **1.5 times** — what the numbers actually say. Nothing on the dishonest chart is false, and the reader still leaves with the wrong picture, because for a bar chart the bar's length is the value.

**Revise:** [[research/13-figures-tables-and-presenting-data-1|13 — Figures, Tables and Presenting Data 1: Choosing a Form and Drawing It Honestly]].

</details>

### Script or spreadsheet? (from the lessons)

**A number in your results table is corrected after the paper is drafted. Why must the figures come from a script and the data file rather than a spreadsheet drawn by hand?**

<details><summary>Solution</summary>

A hand-drawn chart silently goes out of date the moment a number changes: nothing forces you to redraw it, and nobody can tell how it was made. A script redraws every figure from the data file on every run — rerun it after the correction and every bar, label and axis is right again — and the script itself is the record of how each figure was made, which anyone (including you next month) can rerun and check. That is the same reproducibility duty as keeping the raw data behind the numbers.

**Revise:** [[research/14-figures-tables-and-presenting-data-2|14 — Figures, Tables and Presenting Data 2: Readable Figures, Drawn from Data]].

</details>

### Name the paper type (from the lessons)

**A paper designs a new low-cost water filter, builds three prototypes, and measures turbidity removed by each against a market filter. What type leads, and which part of the paper must grow to carry it?**

<details><summary>Solution</summary>

A systems paper leads: its contribution is a thing built and evaluated, and the design-and-evaluation part grows to carry it — what was built, why this design, and how it was measured. The turbidity measurements make it also empirical (a systems paper always has an empirical evaluation), but the ranking test is what "leads": remove the built filter and there is no paper left, while the measurements alone would just be a comparison of three filters. Naming the type first is what lets length, tone and shape be matched to the target venue from its recent papers.

**Revise:** [[research/15-paper-types-and-writing-styles|15 — Paper Types and Writing Styles]].

</details>

### Patchwriting or paraphrase? (from the lessons)

**A student takes a source sentence, swaps three words for synonyms, keeps its structure and order, and adds a citation. Has she paraphrased acceptably?**

<details><summary>Solution</summary>

No — that is patchwriting, and it is still plagiarism despite the citation. A citation credits the source of the idea; it does not license copying the source's sentences with a few words changed. An acceptable paraphrase restates the idea in your own words *and your own structure*, with the citation attached. If the source's exact wording is worth keeping, quote it in quotation marks and cite it; otherwise close the source and write the point yourself, then check your version against it.

**Revise:** [[research/16-citations-referencing-and-tools|16 — Citations, Referencing and Tools]].

</details>

### What updates itself? (from the lessons)

**You insert a new figure before Figure 1 in a word-processed paper and build the results text around cross-references. What happens to the numbers, and what would have happened with hand-typed numbers?**

<details><summary>Solution</summary>

Caption numbers and cross-references are fields: the word processor works them out and updates them when the document changes, so the inserted figure becomes Figure 1, the old Figure 1 becomes Figure 2, and every "Figure 2 shows…" in the text follows automatically. Hand-typed numbers stay wrong — the text would point at the wrong figures until someone renumbers the whole paper by eye. The same discipline as styles over direct formatting: define each thing once, in one place, and let the tool carry it everywhere.

**Revise:** [[research/18-authoring-tools|18 — Authoring Tools]].

</details>

## Part C: Getting it out

[[research/19-venues-and-publication|Lesson 19]]–[[research/21-presenting-and-defending|lesson 21]]: choosing where to publish, surviving peer review, and presenting and defending the work.

### Impact factor and h-index (from the lessons)

**A journal published 48 papers in the window and those papers have received 240 citations. A researcher's papers are cited 14, 9, 8, 4, 2 and 1 times. Find the journal's impact factor and the researcher's h-index.**

<details><summary>Solution</summary>

Impact factor = citations ÷ papers = 240 ÷ 48 = **5.0** average recent citations per paper. For the h-index, sorted citations are 14, 9, 8, 4, 2, 1: the largest h with at least h papers cited at least h times is **h = 4** (four papers have at least 4 citations; only three have at least 5). Both are rough signals of attention, not quality — chase them and they stop meaning anything.

**Revise:** [[research/19-venues-and-publication|19 — Venues and the Publication Process]].

</details>

### Legitimate venue or predatory? (from the lessons)

**A new journal promises peer review in four days, acceptance guaranteed if you pay its charge, and lists an editorial board you cannot find anywhere else. What is it, and what do you do?**

<details><summary>Solution</summary>

That is a predatory venue: it charges to publish without real peer review, and the guaranteed acceptance and advertised fast turnaround are the giveaway — real venues reject papers every week. Walk away and use a venue you reached through the literature instead: find where the papers you cite were published, check that the venue is run by a known society or publisher, and read three of its recent papers — which also gives you its style sheet. Paying a predatory charge buys a website, not a publication anyone trusts.

**Revise:** [[research/19-venues-and-publication|19 — Venues and the Publication Process]].

</details>

### Sorting reviews (from the lessons)

**Three reviews arrive. R1: "The baseline is missing, so the 79% claim means nothing; add the always-rain baseline." R2: "Table 2's caption is missing a unit." R3: "The topic is unimportant." Sort them, and state the rule for the reply to each.**

<details><summary>Solution</summary>

R1 is a major concern: it attacks soundness, and it is right — answer it by adding the baseline, then thank the reviewer and point to exactly where the change is, with page and line. R2 is a minor issue: fix the caption, thank, and point to it. R3 attacks significance, the judgement call: reply respectfully with evidence of who cares (the gap in your literature review), without arguing tone. Every concern gets: thank, say what you changed (quote the new text if you can), and never answer only the easy ones.

**Revise:** [[research/20-peer-review-and-rebuttals|20 — Peer Review and Rebuttals]].

</details>

### Answering "why does it matter?" (from the lessons)

**A reviewer writes: "The method is sound, but the result does not matter." Draft the skeleton of your reply's first three moves — without promising the change you cannot make.**

<details><summary>Solution</summary>

Thank the reviewer and restate the concern fairly, in one sentence, so the editor sees you understood it. Then bring evidence, not adjectives: who decided differently because of this result, with the numbers — for example, five more right days a month for a trader deciding whether to carry stock, from the effect size you reported. Close by pointing to where that significance argument now sits in the revised paper (introduction's "so what?" and the discussion's scope), quoting the added lines. If the evidence truly is thin, say what narrower claim you now make instead of inflating this one.

**Revise:** [[research/20-peer-review-and-rebuttals|20 — Peer Review and Rebuttals]].

</details>

### A five-minute talk budget (from the lessons)

**Budget a 5-minute talk in the six parts (hook, problem, what we did, key result, limits, takeaway). Give seconds for each part, check the total, and say which part gets the most time and why.**

<details><summary>Solution</summary>

Hook 20 s, problem 40 s, what we did 60 s, key result 120 s, limits 40 s, takeaway 20 s — total **300 s = 5 minutes**. The key result gets the most time, 120 s or 40% of the talk (more than a third), because the talk exists to land that one figure; the hook and takeaway are short bookends carrying the same sentence. About one slide per minute keeps the slide count honest against this budget.

**Revise:** [[research/21-presenting-and-defending|21 — Presenting and Defending]].

</details>

## Part D: Reports

[[research/22-what-reports-are|Lesson 22]]–[[research/26-project-and-final-year-reports|lesson 26]]: reports against papers, the lab report, the technical report with its decision matrix, the SIWES report, and the final-year project report.

### Front matter, body, back matter (from the lessons)

**A report must number its front matter i, ii, iii… and its body 1, 2, 3…. What document feature makes two numbering styles possible, and where do the title page and the appendices sit?**

<details><summary>Solution</summary>

A section break between the front matter and the body: it lets the two parts number pages differently (Roman in the first section, Arabic starting at 1 in the second, with the title page itself usually showing no number). Front matter is everything before the body — title page, certification, abstract, contents and lists of figures and tables; back matter is what follows it — references and appendices holding raw data, code and forms a reader may want but should not have to read through.

**Revise:** [[research/22-what-reports-are|22 — What Reports Are]].

</details>

### Theory depth for a fresh tin (from the lessons)

**A straight-sided tin has inside diameter 8.0 cm. How deep should 120 mL of water stand in it, according to theory? Show the area first.**

<details><summary>Solution</summary>

Base area A = π(d/2)² = π × 4.0² = π × 16 ≈ **50.27 cm²**. Depth h = V ÷ A = 120 ÷ 50.27 ≈ 2.387 cm = **23.87 mm** (multiply by 10, since V in mL is cm³ and A in cm² gives h in cm). The aim is checkable, the theory defines every symbol, and the measurement that follows can be compared with this number — that comparison, with its uncertainty, is where the report earns its marks.

**Revise:** [[research/23-lab-reports|23 — Lab Reports]].

</details>

### From diameter uncertainty to area uncertainty (from the lessons)

**A tin's diameter is 12.0 ± 0.24 cm. What percentage uncertainty does that give in the base area, and why does the percentage double?**

<details><summary>Solution</summary>

Diameter uncertainty = 0.24 ÷ 12.0 = 2%. Area depends on d², so a 1% change in d makes about a 2% change in area — the percentage doubles: **about 4% in the area**, and therefore about 4% in every theory depth calculated from it. Any measured–theory gap inside that 4% cannot be called a real difference until the diameter is measured more precisely.

**Revise:** [[research/23-lab-reports|23 — Lab Reports]].

</details>

### A decision matrix that can flip (from the lessons)

**Three apps are scored 1–5 on rain (weight 0.40), temperature (0.30), low data use (0.20) and few adverts (0.10). App X scores 4, 3, 5, 2; app Y scores 5, 4, 3, 3; app Z scores 2, 2, 4, 5. Find the winner. Then re-weight data use to 0.35 (rain 0.25, temperature 0.25, adverts 0.15) and find the new totals. What must the report say?**

<details><summary>Solution</summary>

First weights: X = 0.4×4 + 0.3×3 + 0.2×5 + 0.1×2 = 1.6 + 0.9 + 1.0 + 0.2 = **3.70**; Y = 2.0 + 1.2 + 0.6 + 0.3 = **4.10**; Z = 0.8 + 0.6 + 0.8 + 0.5 = **2.70** — Y wins. Under the data-heavy weights: X = 1.0 + 0.75 + 1.75 + 0.3 = **3.80**; Y = 1.25 + 1.0 + 1.05 + 0.45 = **3.75**; Z = 0.5 + 0.5 + 1.4 + 0.75 = **3.15** — X wins by a hair. The sensitivity check has done its job: the report must say the choice between X and Y depends on what members value most (rain accuracy against data use), and put that decision to the reader instead of hiding it inside one set of weights.

**Revise:** [[research/24-technical-reports|24 — Technical Reports]].

</details>

### From logbook weeks to report themes (from the lessons)

**A SIWES logbook holds ten weekly entries: repairing pumps (weeks 1–3), learning the workshop's safety checks (week 4), more pump repairs with a first solo fault-find (weeks 5–7), stockkeeping (week 8), and pump repairs plus training a new intern (weeks 9–10). How should Chapter 3 be organised, and why not week by week?**

<details><summary>Solution</summary>

By theme, not by week: (1) pump repair, growing from supervised to solo work; (2) safety checks and workshop practice; (3) stockkeeping and training others — each theme gathering its weeks' entries, with the logbook weeks cited as evidence. A week-by-week chapter forces the reader to reassemble your training themselves and buries what you actually learned to do; themes show competence growing. The organisation chapter then describes the company from its chart, and recommendations follow the problems the themes exposed, addressed to someone specific.

**Revise:** [[research/25-siwes-and-internship-reports|25 — SIWES and Internship Reports]].

</details>

### A 60-page budget that adds up (from the lessons)

**A supervisor agrees a final-year report body of 60 pages. Using the typical chapter ranges (Ch.1: 6–8, Ch.2: 12–15, Ch.3: 12–15, Ch.4: 15–18, Ch.5: 4–5 pages), check the ranges against 60 and propose one exact allocation.**

<details><summary>Solution</summary>

The ranges sum to a minimum of 6+12+12+15+4 = **49 pages** and a maximum of 8+15+15+18+5 = **61 pages**, so 60 sits inside the typical shape but near its top — every chapter must run long. One exact allocation totalling 60: Ch.1 **8**, Ch.2 **15**, Ch.3 **15**, Ch.4 **18**, Ch.5 **4** (8+15+15+18+4 = 60), appendices excluded from the count. If a chapter runs far over its share, detail moves to an appendix; far under usually means a choice went unexplained.

**Revise:** [[research/26-project-and-final-year-reports|26 — Project and Final-Year Reports]].

</details>

### Answer first (from the lessons)

**A technical report buries its recommendation on page 9, after three pages of background the reader did not ask for. Restructure its opening in three moves.**

<details><summary>Solution</summary>

An executive summary first: the answer ("Adopt Y, because…"), with the key numbers, in the first lines — for a reader who may read nothing else. Then the specific recommendations, numbered, each saying who does what and by when. Only then the background, the options compared (decision matrix included, baseline option and all), and the workings in the body and appendices. A report is written for a known reader who must decide something; making them hunt for the decision on page 9 is the failure the format exists to prevent.

**Revise:** [[research/24-technical-reports|24 — Technical Reports]].

</details>

## About this question bank

Every question was written from the lessons listed in its **Revise:** line, with fresh scenarios and numbers; there is no past paper for this subject in the vault's sources, so nothing here is labelled with a paper or year and nothing is copied from an examination. Every number in a solution is asserted in `scripts/diagrams/research.py` (`wave28_bank_checks`, plus the earlier functions it builds on). The bank keeps growing: questions that miss the final cut of a checkpoint or mock belong here.
