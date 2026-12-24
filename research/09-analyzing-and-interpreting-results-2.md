---
id: adeaf9a3-adec-4dd6-82fc-0e804e95387e
---

# Analysing and Interpreting Results 2: Saying Only What You Showed

**A difference can be real and still be too small to matter.**

## Before you start
<!-- bite: 92d68e41-a256-40a3-98ae-4c43c8685bad -->

Read [[research/08-analyzing-and-interpreting-results-1|Analysing and Interpreting Results 1: Real or Luck — the Coin-Flip Test]] first, and have its printed output: the scored table against both baselines, and for each app the wins, losses and p-value from `analyse.py`, with one p-value also worked by hand. You need Python 3 only to rerun that script; the rest of this part is reading and writing.

After this lesson you will be able to:

1. say what a p-value is not, and why 0.05 is a habit rather than a law;
2. report the effect size in plain units, and tell statistical significance from practical significance;
3. write the narrowest claim your data supports, after hunting for boring explanations;
4. spot the ways analysis fools people: p-hacking, testing many things, and cherry-picking, and write `results.md`.

## What interpreting results is
<!-- bite: 645bbe18-5354-4b67-b1c5-841ab9715ee8 -->

A test can tell you a difference is probably not luck without telling you whether it matters, or how far the claim may go. **Interpreting results is saying exactly what the numbers show, and nothing more**: how big the difference is in plain units, compared with what, where and when, and how sure you are. This part does that second job, and writes it into `results.md`.

## Where we stopped
<!-- bite: 4eb5a3d7-771f-4b1f-a900-f1a879f912b0 -->

Part 1 ended with app B against the "tomorrow will be like today" guess: 7 wins, 2 losses, p ≈ 0.09, so luck cannot be ruled out on four weeks. The script's numbers and your hand workings agree. Now you decide what those numbers mean, how big they are, and what claim they support.

## What a p-value is not
<!-- bite: 2178b466-a42b-4111-b9f9-0fd595294d2b -->

The p-value is the most used and most misread number in science. It is **not**:

1. **The chance the null hypothesis is true.** It's the chance of your data *if* the null were true, which is a different thing.
2. **A law at 0.05.** The 0.05 line is a habit, not a law of nature. A p of 0.049 and a p of 0.051 are practically the same evidence.
3. **A measure of importance.** With enough data, a tiny, useless difference can get a very small p-value.

![Effect size in plain units. App B was right on 79 percent of days and the tomorrow-will-be-like-today guess on 61 percent: a gap of 18 percentage points, about five more right days in 28. A gap of 1 percentage point is about one day in three months, even if a huge sample made it significant](images/rs-effect-size-gap.svg)

That last one matters so much it gets its own section.

## Big enough to matter?
<!-- bite: cf24199b-a098-431b-9af3-abf090fa0f33 -->

"Is the difference real?" and "is the difference big?" are separate questions. The size of a difference is its **effect size**, and you should always report it in plain units, not only the p-value.

For the weather study: app B was right on 79% of days and the guess on 61%, a gap of 18 percentage points. That's about **five more right days a month**. For someone deciding whether to carry an umbrella, five days a month matters. A gap of 1 percentage point (one day in about three months) wouldn't matter to anyone, even if a year of data made it "significant".

This is the difference between **statistical significance** (bigger than luck) and **practical significance** (big enough to care about). A good results section gives both.

## Say only what you showed
<!-- bite: 6a290116-b88d-47f9-b088-c1055606f281 -->

The most common mistake in interpreting results is jumping from *"A scored higher than B in my study"* to *"A is better than B"*. The data only supports the first. Write the **narrowest claim** your evidence supports, with its scope attached:

1. Too big: *"App B is the most accurate weather app."*
2. Honest: *"Over 28 days of June 2026 in Yaba, Lagos, app B was right about next-day rain on 22 days, against 17 for the 'tomorrow will be like today' guess. The difference was not statistically significant (sign test, one-sided, p ≈ 0.09); a longer study is needed."*

The honest version says where, when, how much, compared with what, and how sure. It's the version that survives review.

## Hunt the boring explanation
<!-- bite: d198ddd8-1d3a-449d-8776-37788712bd53 -->

Before you believe a result, try to kill it. Assume it's an accident, and look for the dull reason:

1. **One event.** Did a single storm week decide everything? Score each week separately and see whether the pattern holds.
2. **A confound.** Did something else change along with the app? An app update mid-study, a change in your reading time? Check the `notes` column.
3. **Measurement.** Could the gauge's 7 am reading, which mixes two days, favour one app? (Here, no: every app is scored on the same readings.)
4. **Luck.** That's what the test is for.

If a result looks too good, be suspicious first. The results that survive your own hardest attempts to explain them away are the ones worth reporting.

## A null result is a result
<!-- bite: 582c68df-7dfe-4ba3-b796-2fae0d8dda2d -->

"We couldn't show a difference" is real knowledge. App C losing to "always rain" is a finding that would save someone from trusting it. But studies like that often go unpublished: journals and authors prefer exciting positive results. Negative results end up in a drawer, and the published literature makes things look better than they are. This is called **publication bias**, or the **file-drawer problem**.

The fix starts with you: report what you found, including what didn't work.

## Ways analysis fools people
<!-- bite: 6a98a415-cd53-4365-b09f-c4ea36bf02f4 -->

These are usually done without meaning to, which is why you need to know them:

1. **p-hacking**: trying different thresholds, subsets or metrics until something drops below 0.05, then reporting only that one.
2. **Testing many things**: run 20 tests and, by luck alone, about one will come in under 0.05. You're testing three apps, so you're running three tests. A simple, strict fix is to divide the line by the number of tests (0.05 ÷ 3 ≈ 0.017); this is called the **Bonferroni correction**.
3. **Cherry-picking**: showing the best week, or the best app, and hiding the rest.
4. **HARKing**: presenting a pattern you found as though you'd predicted it.

The cures are the ones you already have: the dated plan, reporting everything you tried, and labelling anything new as exploratory.

## From numbers to meaning
<!-- bite: 169ed856-991a-4801-8f9b-fa80b1546a1b -->

Last, connect the numbers back to the question. What did you learn? Why might it have come out this way: does app B use a local weather service, or a newer model? (That's a guess about a cause, so label it as one; it's a question for a future study.) And where does the result stop: one season, one part of Lagos, three apps.

Not every study is numbers. In **qualitative** research, such as interviews, analysis means sorting what people said into themes (called **coding**), checking them against other sources, and having a second person code the same material to see if they agree.

## Step 3: write your results
<!-- bite: 82b7eed6-ce48-4010-9873-c2596663118a -->

Create `results.md` with four parts:

1. **The table**: paste the script's output.
2. **The test**: for each app, wins, losses and p, and whether it passes your line (use the Bonferroni line if you're testing more than one app).
3. **The claims**: one narrowest-claim sentence per app, with where, when, how much, compared with what, and how sure; plus the effect size in plain units ("about N more right days a month").
4. **Boring explanations checked**: score each week separately, read your `notes`, and write what you found.

Anything you tried that wasn't in `plan.md` goes under a heading **Exploratory**.

## Your project so far
<!-- bite: 6c680e13-5cd8-459e-9e79-3698d11d44b3 -->

```text
my-study/
├── journal.md
├── reading-log.md
├── lit-review.md
├── plan.md
├── data.csv         ← complete: four weeks
├── analyse.py       ← scores every app and baseline, and runs the coin-flip test
└── results.md       ← table, tests, narrowest claims with effect sizes, boring explanations checked
```

**Done when** `results.md` gives every app's hit rate and average error next to both baselines, a coin-flip test with its p-value for each app against your planned baseline, one narrowest-claim sentence per app with its effect size, a week-by-week check, and anything unplanned labelled exploratory.

## Terms used in this lesson
<!-- bite: b29d0c48-2cfc-42c6-b451-5c817f122aa9 -->

1. **Effect size** is how big a difference is, in plain units.

2. **Statistical significance** means a difference is bigger than luck; **practical significance** means it's big enough to care about.

3. **p-hacking** is trying analyses until one gives a small p-value and reporting only that one.

4. The **Bonferroni correction** divides the 0.05 line by the number of tests you run.

5. **Publication bias** (the file-drawer problem) is when negative results go unpublished, so the literature looks better than the truth.

## Common pitfalls and traps
<!-- bite: 951d9a3b-3a2d-4531-b561-52a5c5dca0fc -->

1. **Reporting p without effect size.** A real difference can be too small to matter.

2. **Claiming more than you tested.** One month in one place isn't "the best app".

3. **Hiding what didn't work.** Null and negative results are findings.

4. **Running many tests and reporting the lucky one.** Correct for the number of tests, and report them all.

## Check your understanding
<!-- bite: 295b9ea1-e682-4908-bd13-4d206452f3d6 -->

Try each one before you open the answer.

1. <!-- q: mcq id="7f3b9e20" -->
   A study of 2 million online shoppers finds a new checkout button raises sales by 0.01%, with p = 0.001. What's the best summary?

   - [ ] A large, important effect
   - [x] Almost certainly real, but too small to matter for most shops
   - [ ] Probably luck
   - [ ] Proof the button is better in every shop

   <details><summary>Answer</summary>

   Statistically significant (a huge sample makes even tiny effects show up), but the effect size, 0.01%, is practically nothing.

   </details>

2. <!-- q: mcq id="c95d2a07" -->
   Over one month in Ibadan, pump brand P used less fuel than brand Q on 21 of 30 days. Which is the most honest claim?

   - [ ] "Brand P is more fuel-efficient than brand Q."
   - [ ] "Brand P is the best pump in Nigeria."
   - [x] "Over 30 days in Ibadan, brand P used less fuel than brand Q on 21 days."
   - [ ] "Brand Q should not be sold."

   <details><summary>Answer</summary>

   The third states exactly what was measured, where and when. A full version would add the test's p-value and how much less fuel.

   </details>

3. <!-- q: mcq id="6a0e8f31" -->
   A researcher tests 20 different foods to see if any affects exam scores, and finds one with p = 0.04. What's the most likely explanation?

   - [ ] That food improves exam scores
   - [x] With 20 tests, about one is expected under 0.05 by luck alone
   - [ ] The other 19 foods were tested wrongly
   - [ ] 0.04 is too close to 0.05

   <details><summary>Answer</summary>

   Testing many things. With the Bonferroni correction the line is 0.05 ÷ 20 = 0.0025, and 0.04 is nowhere near it.

   </details>

4. <!-- q: open id="d3f61b84" -->
   A student's new spam filter catches more spam than the old one on a test week, and she's delighted. Name three boring explanations she should check before believing it.

   <details><summary>Answer</summary>

   For example: that week had unusually easy spam (one event: test other weeks); she tuned the new filter on the same emails she tested it on (leakage); the old filter ran with default settings while the new one was tuned (unequal effort); or it's luck (run a sign test on the emails where they disagree).

   </details>

## Before moving on
<!-- bite: 1d9b0662-c282-4a1d-84f4-49dad97db668 -->

You're done when you can read a p-value without misreading it, report an effect size in plain units alongside it, write the narrowest honest claim with its scope, report what didn't work, correct for running many tests, and your own `results.md` exists.

Recap: a small p means "probably not luck", not "important": report the effect size in plain units. Claim only what you tested, with its scope. Hunt the boring explanation, report the null results too, and correct for every test you ran.

**Next:** [[research/10-research-ethics-and-integrity|Research Ethics and Integrity]], where honest analysis meets the rules of the research community.

## Related
<!-- bite: e94b2477-8b22-494b-b679-ca58030071cf -->

- [[research/08-analyzing-and-interpreting-results-1|Analysing and Interpreting Results 1: Real or Luck — the Coin-Flip Test]]: the sign test and the p-value this part interprets.
- [[research/10-research-ethics-and-integrity|Research Ethics and Integrity]]: where p-hacking crosses into misconduct.
- [[data-science/03-inferential-statistics|Inferential Statistics]]: significance tests and confidence intervals in depth.
- [[machine-learning/04-probability-and-statistics/index|Probability and Statistics]]: the foundations underneath.

## About this lesson
<!-- bite: 7fefdc91-4297-4079-8cb2-6071cd01d0f5 -->

**Level:** intermediate. Lesson 09 of the research subject, part A (doing the research). Part 2 of 2 on analysing and interpreting results. It covers what a p-value is not, effect size and practical significance, narrow claims, boring explanations, null results and publication bias, p-hacking, multiple tests and the Bonferroni correction, qualitative analysis in brief, and writing `results.md`. It moves the running study forward to `results.md`: table, tests, narrowest claims with effect sizes, and boring explanations checked.

**Source:** standard statistical practice (the sign test, and McNemar's test for paired methods), *The Craft of Research*, and the reproducibility literature (Ioannidis, "Why Most Published Research Findings Are False"). Rewritten to the course standard, as a hands-on lesson, on 2026-11-26. The effect-size picture comes from `scripts/diagrams/research.py`, which asserts the gap it draws (79% against 61% over 28 days).
