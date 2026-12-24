---
id: a147a0a8-d863-49b8-92d0-bf988ba61369
---

# Methodology and Experiment Design 2: Validity, Threats and the Pilot

**A small trial run finds the problems in your study before they can ruin it.**

## Before you start
<!-- bite: 884eee1f-fca3-4ea1-a3ba-8bc8878f6e51 -->

Read [[research/06-methodology-and-experiment-design-1|Methodology and Experiment Design 1: Changing Only What You Test]] first, and have its baselines and instruments in `plan.md` and your `data.csv` columns ready. This part turns that setup into a procedure you can follow every day without thinking.

After this lesson you will be able to:

1. name the four kinds of validity and write down the threats to your own study;
2. fix your rules before you look, repeat enough to beat luck, and write so a stranger could repeat the study;
3. write the daily procedure and run a short pilot before the real study.

## What validity is
<!-- bite: 81742b37-9366-4679-87a8-867ef1499a71 -->

**Validity means your result is what you say it is.** A fair comparison can still be wrong four ways: the difference may be a confound rather than your change, your metric may not measure what you mean, the result may not hold beyond your setup, or the difference may be no bigger than luck. This part names those four threats for your own study, fixes the rules, and puts the procedure and pilot in `plan.md`.

## Where we stopped
<!-- bite: 3027e8c6-a207-4756-8275-6547612d780f -->

Part 1 ended with baselines chosen, instruments set up and described, and `data.csv` created with its columns. No daily procedure is written yet and no data has been collected. Now you name the threats to this exact setup, write the procedure, and pilot it for three days before the real four weeks.

## Four ways a study can be wrong
<!-- bite: 8ea98459-be45-488f-8758-6e414601ea4d -->

**Validity** means your result is what you say it is. There are four kinds, and each is a question to ask of your design:

![The four kinds of validity, each with its question and a threat from the weather study. Internal: is the difference down to the app? Guarded by reading all apps on the same days at the same time. Construct: are you measuring what you mean? Reading the gauge at 7 am means 7 hours of the next day spill into each reading. External: does the result hold beyond your setup? Only one season and one area of Lagos were tested. Statistical: is the difference bigger than luck? Over 28 days, a gap of 2 days may be chance](images/rs-validity.svg)

1. **Internal validity**: is the difference really down to what you changed, or a confound? This is the most important one.
2. **Construct validity**: does your metric measure the thing you care about?
3. **External validity**: does the result hold beyond your exact setup?
4. **Statistical validity**: is the difference bigger than luck?

## Naming your own threats
<!-- bite: aeee5151-b345-4fd9-a654-b4293502481b -->

No study is perfect, so good papers include a short section called **threats to validity** that names the ways their own study could be wrong. It reads as strength, not weakness: it shows you looked.

The weather study's construct threat is a good example. Your 7 am gauge reading holds rain from 7 am yesterday to 7 am today, but the app forecast midnight to midnight. So up to 7 hours of each reading belong to the wrong day. You can't fix it with one tin, but you can name it, and say whether it could favour any app. (It can't: every app is scored against the same readings.)

## Fix your rules before you look
<!-- bite: 6b128f16-78e1-4cd4-99f4-9f873a42a283 -->

Once data starts coming in, it's tempting to adjust: "50% made app B look bad; maybe 40% is a fairer line". Don't. Changing your rules after seeing the data lets you tune the result to what you hoped, often without meaning to. Your thresholds and metrics are in `plan.md`, dated; stick to them, and if you try another rule later, report it as exploratory.

In machine learning the same idea is the **test set**: data you check only once, at the end, and never use to make choices. Letting it influence any choice is called **data leakage**. See [[machine-learning/03-working-with-data/03-train-val-test-splits|train, validation and test splits]].

## How much data is enough?
<!-- bite: 4244049c-b77f-4754-a21f-b470d8d78f35 -->

One week can't tell you much. In the week from the last lesson, an app with a true hit rate of 70% could easily get 4, 5 or 6 days right out of 7 by luck alone. More days shrink the luck. Four weeks is a sensible minimum for one person; two months would be stronger.

The general rule: **repeat your measurement enough times that luck can't explain the difference you're looking for**, and decide how many before you start. Bigger differences need fewer repeats; small ones need many. [[research/08-analyzing-and-interpreting-results-1|Analysing results]] shows how to check whether your gap is bigger than luck.

## Could a stranger repeat it?
<!-- bite: aaca4a0c-d241-45b3-ab04-4e3c75dbb307 -->

A result nobody can repeat is a story, not a finding. Many published results in psychology, medicine and machine learning failed when others tried to repeat them; this is called the **replication crisis**, and it made **reproducibility** a first-class duty.

For the weather study that means writing down: the three apps and their versions, the location set in each, the exact times, how the gauge and thermometer were made and placed, and the rules for "said rain", "rained" and the error. Keep every raw reading, never only the totals. In software, it means releasing code, data, settings and versions.

Keep asking: *could a careful stranger repeat this from what I've written?*

## In other fields
<!-- bite: c5c542e0-3f6d-4c2d-a5e4-bd97cd7c7ffd -->

The same ideas take different forms:

1. **Machine learning**: several datasets, proper splits, several runs with different random seeds, ablations, released code.
2. **Systems benchmarks**: throw away the warm-up runs, report percentiles such as p95 as well as the average, repeat runs, and state the hardware exactly.
3. **Robotics and hardware**: calibrate your instruments, run many physical trials, and say clearly what was simulated and what was built and measured.

## Step 3: write the procedure
<!-- bite: d9c95db2-ec42-4929-b6e6-69102b8e1bca -->

Under **Method**, write the daily procedure as numbered steps someone else could follow: when you read the apps, how you shuffle the order, what you copy down, when you read the instruments, and what you do about a missed day. Then add **Threats to validity**: at least one threat for each of the four kinds, and what you did about it.

## Step 4: run a three-day pilot
<!-- bite: e9b95cc2-effe-41da-b5df-ed05ccab89d3 -->

Follow your procedure for three days, filling `data.csv` as if it were real. This is a **pilot**: a small trial run to find problems while they're cheap. Expect to find some: an app that changes its forecast after 8 pm, a gauge that overflows, a column you forgot.

Fix every problem in `plan.md`, add a dated line saying what you changed and why, and commit. Then clear the pilot rows (keep a copy) and **start the four weeks**.

## Your project so far
<!-- bite: eb6f35f4-8838-40b0-9816-1dd152f313e0 -->

```text
my-study/
├── journal.md
├── reading-log.md
├── lit-review.md
├── plan.md          ← + Method: baselines, instruments, daily procedure, threats to validity, pilot changes
├── data.csv         ← one row per app per day, filling up
└── pilot-data.csv   ← the three pilot days, kept
```

**Done when** `plan.md` has a Method section a stranger could follow, with two or more baselines and a threat for each kind of validity; the three-day pilot is done and its fixes are written down and dated; and the real four weeks have started. Read [[research/08-analyzing-and-interpreting-results-1|the next lesson]] while you collect, and do its steps once your data is in.

## Terms used in this lesson
<!-- bite: 1125d872-8e57-4a14-8195-20d3e44750e6 -->

1. **Validity** means a result is what it claims to be: down to what you changed (internal), measuring what you meant (construct), holding elsewhere (external), and bigger than luck (statistical). A paper's **threats to validity** section names how its study could be wrong.

2. **Reproducibility** means a stranger can repeat the study from what you wrote and get the same answer.

3. A **pilot** is a small trial run of a study, done to find problems before the real thing.

## Common pitfalls and traps
<!-- bite: 6fba3a83-6e3f-412e-b888-0a7f18eb1b36 -->

1. **Moving the rules mid-study.** Thresholds chosen after seeing the data.

2. **Too few repeats.** One good week, or one lucky run, isn't a finding.

3. **Skipping the pilot.** Finding a broken instrument in week three costs you three weeks.

4. **Keeping only totals.** Without the raw readings, nobody can check or repeat your work.

## Check your understanding
<!-- bite: 23f26238-ace1-40c5-9a28-8a7b47152462 -->

Try each one before you open the answer.

1. <!-- q: mcq id="3f6c0a92" -->
   A study finds that cyclists wearing bright vests had fewer near-misses, using only riders in central Abuja during the dry season. A reader asks whether it also holds in Lagos traffic during the rains. Which validity is the reader questioning?

   - [ ] Internal
   - [ ] Construct
   - [x] External
   - [ ] Statistical

   <details><summary>Answer</summary>

   External validity: whether the result holds beyond the setting it was tested in.

   </details>

2. <!-- q: mcq id="81d7b5e3" -->
   A school measures "how much students learned" by counting how many classes each student attended. Which validity is weakest?

   - [ ] Internal
   - [x] Construct
   - [ ] External
   - [ ] Statistical

   <details><summary>Answer</summary>

   Construct validity: attendance isn't learning. A student can attend every class and learn little. A test score is closer to what's meant.

   </details>

3. <!-- q: mcq id="d06a4f18" -->
   Two weeks into a study, a researcher sees that her chosen threshold makes her favourite app look bad, and switches to a lower one. What's the problem?

   - [ ] Thresholds should always be 50%
   - [x] Changing a rule after seeing the data lets her steer the result toward what she hoped
   - [ ] She should have changed it after one week
   - [ ] There is no problem if she explains the new threshold

   <details><summary>Answer</summary>

   Rules set after seeing the data can be tuned, even without meaning to, to produce the result she wanted. The honest version keeps the dated rule and reports the new threshold as exploratory.

   </details>

4. <!-- q: open id="f84b1d29" -->
   A student times how long a borehole pump takes to fill a 1,000-litre tank at three times of day. List five things a stranger would need written down to repeat the study.

   <details><summary>Answer</summary>

   For example: the pump's make, model and power; the depth of the borehole; how "full" is judged (a mark, an overflow); the exact times of day and how many days; the stopwatch or phone used and when it starts; the starting water level in the tank; and any power source (grid or generator), since voltage can change pump speed.

   </details>

## Before moving on
<!-- bite: 4f0a0da1-70e7-4294-9bcd-b07d94602958 -->

You're done when you can name the four kinds of validity with a threat to each in your own study; your rules are fixed in the dated plan before the data decides them; a stranger could repeat the study from what you wrote; and your pilot is done, its fixes dated, with the real four weeks under way.

Recap: name the threats to internal, construct, external and statistical validity. Fix your rules before you look, repeat enough to beat luck, keep every raw reading, and pilot first.

**Next:** [[research/08-analyzing-and-interpreting-results-1|Analysing and Interpreting Results 1: Real or Luck — the Coin-Flip Test]], where your four weeks of data become an honest answer.

## Related
<!-- bite: 67ab5e4c-07db-4322-b685-bebe66b21c25 -->

- [[research/06-methodology-and-experiment-design-1|Methodology and Experiment Design 1: Changing Only What You Test]]: baselines, equal effort and instruments.
- [[research/08-analyzing-and-interpreting-results-1|Analysing and Interpreting Results 1: Real or Luck — the Coin-Flip Test]]: turning the measurements into honest conclusions.
- [[research/10-research-ethics-and-integrity|Research Ethics and Integrity]]: where moving the rules turns into misconduct.
- [[data-science/06-experimentation-and-ab-testing|Experimentation and A/B Testing]]: controlled experiments in practice.
- [[machine-learning/05-model-evaluation/08-validation-and-tuning-1|Validation and Tuning 1]] and [[machine-learning/03-working-with-data/03-train-val-test-splits|Train, Validation and Test Splits]]: the machine-learning version of fixing your rules first.

## About this lesson
<!-- bite: 5aa578ed-ca25-40dc-96e3-ad45506fbc38 -->

**Level:** intermediate. Lesson 07 of the research subject, part A (doing the research). Part 2 of 2 on methodology and experiment design. It covers the four kinds of validity and threats to validity, fixing rules before looking, how much data is enough, reproducibility, notes for other fields, the daily procedure, and a three-day pilot. It moves the running study forward to a written method a stranger could follow, a finished pilot, and the start of four weeks of data collection.

**Source:** *The Craft of Research* (Booth, Colomb and Williams), Zobel's *Writing for Computer Science*, the validity framework of Shadish, Cook and Campbell, and standard forecast-verification practice (simple baselines such as persistence). Rewritten to the course standard, as a hands-on lesson, on 2026-11-26; the picture comes from `scripts/diagrams/research.py`, which asserts the example numbers.
