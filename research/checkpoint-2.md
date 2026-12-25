---
id: 3bdca7aa-2f78-4b02-9d58-873453d106b2
kind: checkpoint
minutes: 60
---

# Research and Paper Writing Checkpoint 2: Validity, Honest Results and Writing

A 1-hour test on [[research/01-what-research-is|lesson 01]] to [[research/13-figures-tables-and-presenting-data-1|lesson 13]], leaning on the newest lessons (07 to 13): validity and threats, the coin-flip test and honest claims, ethics, the anatomy of a paper, writing craft, and choosing and drawing figures honestly. Take it when you have finished [[research/13-figures-tables-and-presenting-data-1|lesson 13]], before drawing figures from data.

**Instructions:** answer **all 19 questions**. The paper is out of 60 marks. Time allowed: **1 hour**; you can pause it. Have paper, a pen and a calculator ready. The short questions are marked for you; for the longer ones, write your answer on paper, then mark yourself against the worked answer after you submit. All the questions use fresh examples, so you apply what you learned rather than remember the lessons' own examples.


## Question 1
<!-- q: mcq id="16557d88" marks="3" -->

Which of these is empirical research?

- [ ] Proving a theorem about sorting networks from first principles
- [x] Timing three sorting programs on the same thousand lists and reporting the measured times
- [ ] Building a sorting program and describing its design, with no timing at all
- [ ] Summarising a textbook's chapter on sorting into notes

<details><summary>Solution</summary>

Empirical research learns by measuring the world: timing the programs on the same lists is measurement. Proving is theoretical; building and describing with no evaluation is systems work unevaluated; summarising a textbook is a report.

**Revise:** [[research/01-what-research-is|01 — What Research Is]].

</details>

## Question 2
<!-- q: gap id="17cb9484" marks="3" answers="seminal" -->
The paper that founded an area and that almost everyone in it cites is called a ___ paper.

<details><summary>Solution</summary>

**Seminal.** Mapping a field starts from a survey, then follows citations backward to the seminal paper and forward to newer work that cites it — the paper almost everyone cites is the one that shaped the area.

**Revise:** [[research/02-reading-papers|02 — Reading Papers]].

</details>

## Question 3
<!-- q: mcq id="181694c0" marks="3" -->

A literature review that goes "Smith did this, then Lee did that, then Okafor did the other" in date order is weak because it…

- [ ] cites too few papers
- [x] shows reading but no understanding, and reveals no gap
- [ ] is too short
- [ ] uses author–year citations

<details><summary>Solution</summary>

A list in date order proves you read the papers but argues nothing: no themes are compared, no agreement or disagreement is stated, and no gap appears for your study to fill. Group the papers by theme and end at the gap.

**Revise:** [[research/03-finding-a-problem-and-literature-review|03 — Finding a Problem and the Literature Review]].

</details>

## Question 4
<!-- q: mcq id="19c21a37" marks="3" -->

A study tests whether a new ceiling fan cools a room faster. What is the null hypothesis?

- [ ] The new fan is faster
- [x] The new fan cools no faster than the old fan
- [ ] The old fan is faster
- [ ] Room temperature cannot be measured

<details><summary>Solution</summary>

The null is the boring default — no effect, no difference in cooling speed. The study then asks whether the data let you reject it; you never prove the alternative outright, and failing to reject the null does not prove there is no effect.

**Revise:** [[research/05-research-questions-and-hypotheses-2|05 — Research Questions and Hypotheses 2: Variables, Falsifiable Hypotheses and a Dated Plan]].

</details>

## Question 5
<!-- q: mcq id="19fc0442" marks="3" -->

A study claims students "engaged more" because they opened the course app more times. Which validity is weakest?

- [ ] Internal
- [x] Construct
- [ ] External
- [ ] Statistical

<details><summary>Solution</summary>

Construct validity: opening an app is not engagement. A student can open it fifty times and learn nothing, or open it once and study for hours. The metric must measure the thing you care about, not a nearby countable thing.

**Revise:** [[research/07-methodology-and-experiment-design-2|07 — Methodology and Experiment Design 2: Validity, Threats and the Pilot]].

</details>

## Question 6
<!-- q: gap id="1a0a09e6" marks="3" answers="external" -->
A result found in one rainy season in one town may not hold in a dry-season town. The reader questioning that is asking about ___ validity.

<details><summary>Solution</summary>

**External** validity: whether the result holds beyond your exact setup. It sits beside internal (down to what you changed?), construct (measuring what you mean?) and statistical (bigger than luck?) — the four questions every threats-to-validity section must answer for its own study.

**Revise:** [[research/07-methodology-and-experiment-design-2|07 — Methodology and Experiment Design 2: Validity, Threats and the Pilot]].

</details>

## Question 7
<!-- q: exact id="1c69f80b" marks="3" answer="0.073" -->
Two pumps disagree on 12 days; the new pump wins 9 and the old wins 3. Treat each disagreement as a fair coin flip. To three decimal places, what is the p-value for winning at least 9 of 12? (3 marks)

<details><summary>Solution</summary>

Ways to win 9–12 of 12: C(12,9)+C(12,10)+C(12,11)+C(12,12) = 220+66+12+1 = 299, out of 2¹² = 4096. p = 299 ÷ 4096 ≈ **0.073** — above the usual 0.05 line, so on 12 disagreement days luck cannot yet be ruled out, however good 9–3 looks.

**Revise:** [[research/08-analyzing-and-interpreting-results-1|08 — Analysing and Interpreting Results 1: Real or Luck — the Coin-Flip Test]].

</details>

## Question 8
<!-- q: mcq id="1d3da103" marks="3" -->

Two chargers are timed on the same 30 phones. Charger X is faster on 14, Y on 9, and they tie on 7. How many phones count in a sign test?

- [ ] 30
- [x] 23
- [ ] 14
- [ ] 7

<details><summary>Solution</summary>

**23**: the 7 ties say nothing about which charger is faster. Only disagreement days count — that is the whole trick that turns "14 versus 9" into a testable coin-flip question.

**Revise:** [[research/08-analyzing-and-interpreting-results-1|08 — Analysing and Interpreting Results 1: Real or Luck — the Coin-Flip Test]].

</details>

## Question 9
<!-- q: exact id="1ddcd23d" marks="3" answer="0.01" -->
You run five tests and use the Bonferroni correction on the 0.05 line. What is the per-test line? Give a decimal. (3 marks)

<details><summary>Solution</summary>

Divide the line by the number of tests: 0.05 ÷ 5 = **0.01**. Five tests at 0.05 would flatter one of them by luck about one time in twenty families; the correction keeps the family honest, and the dated plan stops a sixth, unreported test.

**Revise:** [[research/09-analyzing-and-interpreting-results-2|09 — Analysing and Interpreting Results 2: Saying Only What You Showed]].

</details>

## Question 10
<!-- q: mcq id="1f57c0ad" marks="3" -->

Which is the narrowest honest claim from "over 30 days in Kano, pump P used less fuel than pump Q on 21 days"?

- [ ] "Pump P is the most fuel-efficient pump."
- [ ] "Pump P should replace Q everywhere."
- [x] "Over 30 days in Kano, pump P used less fuel than pump Q on 21 days."
- [ ] "Pump P is proven better."

<details><summary>Solution</summary>

The third states exactly what was measured, where and when — the claim your data supports, with its scope attached. A full version adds how much less fuel and the test's p-value. Anything wider ("most efficient", "everywhere") claims more than you tested.

**Revise:** [[research/09-analyzing-and-interpreting-results-2|09 — Analysing and Interpreting Results 2: Saying Only What You Showed]].

</details>

## Question 11
<!-- q: mcq id="1fe7f953" marks="3" -->

A researcher invents readings for a gauge on days she forgot to read it, so her table has no gaps. What is this?

- [ ] An honest mistake, already corrected by the invention
- [ ] A grey-zone shortcut
- [x] Fabrication — making up data
- [ ] Falsification of real readings

<details><summary>Solution</summary>

Fabrication: numbers that were never measured presented as measurements — one of the three bright lines with falsification and plagiarism. The honest version of a missed day is a gap in the table, a note in the data trail, and the same-days scoring dropping that day for every app.

**Revise:** [[research/10-research-ethics-and-integrity|10 — Research Ethics and Integrity]].

</details>

## Question 12
<!-- q: gap id="1ff47c7b" marks="3" answers="data trail" -->
The chain — raw data never edited, corrections logged with dates, cleaned data, script, results — that lets anyone follow a number back to what was first written down is the ___.

<details><summary>Solution</summary>

**Data trail.** It is what separates an honest mistake (fix it openly, log it) from misconduct (hide it): with the trail, a stranger can check every step; without it, even true results cannot be trusted or repeated.

**Revise:** [[research/10-research-ethics-and-integrity|10 — Research Ethics and Integrity]].

</details>

## Question 13
<!-- q: mcq id="20e23646" marks="3" -->

In what order should a paper's sections be drafted?

- [ ] Title, abstract, introduction, then everything else
- [x] Results first, then discussion, method, introduction — title and abstract last
- [ ] Introduction first, exactly as it will be read
- [ ] References first, so the list is finished early

<details><summary>Solution</summary>

Middle out: Results, Discussion, Method, Introduction/Related work, Conclusion — title and abstract last, because the abstract shrinks the finished paper into its five moves and cannot be written before the results exist. The storyline sentence comes before all of it, so each section serves one argument.

**Revise:** [[research/11-anatomy-of-a-paper|11 — The Anatomy of a Paper]].

</details>

## Question 14
<!-- q: gap id="23c786d4" marks="3" answers="storyline" -->
The one sentence the whole paper argues — "This study shows that ___" — is its ___.

<details><summary>Solution</summary>

**Storyline.** Write it before the skeleton: if a section cannot be tied back to that sentence, it does not belong in the paper. The hourglass (broad problem, narrow method and results, broad meaning) is that storyline given a shape.

**Revise:** [[research/11-anatomy-of-a-paper|11 — The Anatomy of a Paper]].

</details>

## Question 15
<!-- q: mcq id="24e477df" marks="3" -->

A draft's topic sentences, listed in order, are generalities with the result buried in paragraph six. What does the reverse outline tell the writer to fix first?

- [ ] The spelling of technical terms
- [x] The structure — lead with the point, before polishing sentences
- [ ] The font sizes
- [ ] The reference list formatting

<details><summary>Solution</summary>

The reverse outline is a structure check: read only the topic sentences and ask whether they form an argument. Generalities first and the point buried sixth means restructure — point first, paragraph by paragraph — and only then revise in passes for clarity, precision and tightness.

**Revise:** [[research/12-scientific-writing-craft|12 — Scientific Writing Craft]].

</details>

## Question 16
<!-- q: exact id="28ad3c87" marks="3" answer="2.33" -->
Scores of 85% and 65% are drawn as bars on an axis starting at 50%. To two decimal places, how many times taller does the 85% bar look than the 65% bar? (3 marks)

<details><summary>Solution</summary>

Visible lengths from 50: 85−50 = 35 and 65−50 = 15, ratio 35 ÷ 15 ≈ **2.33**. Honestly (axis from 0) the ratio is 85 ÷ 65 ≈ 1.31. For a bar chart the length is the value, so the axis starts at zero; a dot or line chart of changes may zoom, if labelled.

**Revise:** [[research/13-figures-tables-and-presenting-data-1|13 — Figures, Tables and Presenting Data 1: Choosing a Form and Drawing It Honestly]].

</details>

## Question 17
<!-- q: mcq id="2c5d449a" marks="3" -->

Which caption stands on its own for a chart of dryer times?

- [ ] "Figure 2. Results."
- [ ] "Figure 2. See Section 4."
- [x] "Figure 2. The solar dryer took cassava below 13% moisture in 6 hours, against 14 hours in open air (5 batches each, Ogbomoso, March)."
- [ ] "Figure 2. Dryer results are interesting."

<details><summary>Solution</summary>

The third says what was measured, what to notice, how many, and where and when — a skimmer gets the result from figure plus caption alone, which is exactly how most readers meet a paper: figures before text. Table captions go above their tables; figure captions below.

**Revise:** [[research/13-figures-tables-and-presenting-data-1|13 — Figures, Tables and Presenting Data 1: Choosing a Form and Drawing It Honestly]].

</details>

## Question 18
<!-- q: sketch id="2e54e346" marks="4" -->
Draw the honest chart for this table. Over 40 days: method X right on 34 days, method Y right on 26 days, best simple guess right on 22 days. (4 marks)

<details><summary>Solution</summary>

![The honest chart: method X right on 85 percent of days, method Y on 65 percent, and the best simple guess on 55 percent, drawn as bars from a zero axis with each value labelled on its bar, so the differences look the size they are](images/rs-cp2-honest-bars.svg)

What to check:
- bar axis starts at 0 (not at 50);
- each bar labelled with its value (85%, 65%, 55% — from 34/40, 26/40, 22/40);
- the best simple guess drawn on the same chart, so every method is judged against it at a glance;
- axis labelled with what is measured, its unit and n = 40 somewhere (axis or caption).

(1 mark for the zero axis, 1 for the three labelled values, 1 for including the guess, 1 for axis/caption labelling.)

**Revise:** [[research/13-figures-tables-and-presenting-data-1|13 — Figures, Tables and Presenting Data 1: Choosing a Form and Drawing It Honestly]].

</details>

## Question 19
<!-- q: open id="2e565486" marks="5" -->
A study gives students a one-page summary before a test and claims scores rose. Name one threat to validity of each of the four kinds for this study, and the check or design move that answers it. (5 marks)

<details><summary>Solution</summary>

Any four threats, one per kind, with its answer (1 mark for naming the kind correctly with a study-specific threat, 1 mark for the matching move): internal — the summary group also sat a revision class that week (confound: same contact time for both groups, or random allocation). Construct — pages read or time-on-page is not understanding (measure with test items that require using the material, not recalling its headings). External — one course, one lecturer, one week (repeat in another course/term before claiming it generalises). Statistical — a handful of students and a small gap could be luck (decide the number of students before looking; report the gap with its test, counting only informative cases). A threat named with no move against it earns only half its mark: the threats section exists to show you looked.

**Revise:** [[research/07-methodology-and-experiment-design-2|07 — Methodology and Experiment Design 2: Validity, Threats and the Pilot]].

</details>

## About this checkpoint

Covers [[research/01-what-research-is|lesson 01]]–[[research/13-figures-tables-and-presenting-data-1|lesson 13]], leaning on [[research/07-methodology-and-experiment-design-2|lesson 07]]–[[research/13-figures-tables-and-presenting-data-1|lesson 13]] (at least one question on every lesson from 07 to 13). Every example is fresh, and every number is asserted in `scripts/diagrams/research.py` (`wave28_cp_checks`, plus the earlier functions). The chart in Question 18 is drawn by the same script (`cp2_honest_bars`).
