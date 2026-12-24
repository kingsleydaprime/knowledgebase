---
id: 400169e4-a093-4a76-8e3f-ea8f171a669e
---

# Analysing and Interpreting Results 1: Real or Luck — the Coin-Flip Test

**Analysing results means working out what your data really shows, separating real differences from luck, and saying exactly that much and no more.**

## Before you start
<!-- bite: 7891c267-3445-4a6f-bfee-e5a3e503b59f -->

Read [[research/07-methodology-and-experiment-design-2|Methodology and Experiment Design 2]] first. You can read this lesson while your four weeks of data are coming in, but do its steps once `data.csv` is complete. You'll need Python 3 to run the analysis script (any version from the last few years).

After this lesson you will be able to:

1. score your data and compare every result with its baselines;
2. test whether a difference is bigger than luck, using the days that disagree;
3. say what a p-value means, and what it doesn't.

## What analysing results is
<!-- bite: 4e53ec1b-9d1a-4edc-ad9d-50eb0330b2bf -->

You've collected the data. Now, what does it actually mean, and is the difference real or luck? Numbers don't tell you whether they're a real difference or luck, and the pull to believe the ones that flatter you is strong. This is the easiest place in research to fool yourself.

So analysis has two jobs. First, decide whether each difference is **real or luck**. Second, **say exactly what the numbers show, and nothing more**. Both are honesty, done carefully.

## Where we stopped
<!-- bite: f624fad9-2f29-447d-820f-74d29cc0b340 -->

Your study ran for four weeks, following the method in `plan.md`. `data.csv` has a row for every app on every day, and `plan.md` says, dated, what you predicted: each app is right about rain more often than "tomorrow will be like today". Now you'll find out whether it was.

## Think of it like this
<!-- bite: df205aa7-be27-4b0f-8ce8-0b402cf10232 -->

You and your friend each flip a coin 10 times. You get 6 heads, your friend gets 4. Are you better at flipping heads? No: that's luck. Flip again and it might reverse.

Research results are like that. App B was right 22 times and the guess 17 times. Is app B really better, or did it have a lucky month? The numbers won't say. You have to work it out, and the trick is to ask: *how often would a difference this big happen if it were only coin flips?*

**Where the analogy stops working.** Everyone knows a coin is 50–50, so 6 heads is obviously luck. With apps, you don't know the true accuracy; that's the thing you're trying to find out. So you need a test.

## First, the plain numbers
<!-- bite: 1791d07e-78f0-4ed6-afe4-08c9273292df -->

Start by scoring everything with the rules in `plan.md`. Here's what the analysis script in Step 1 prints for an example four weeks (made up, the same example as the last lesson):

```text
28 days scored

                   right  hit rate  avg error
A                  18/28       64%      1.2°C
B                  22/28       79%      0.7°C
C                  15/28       54%      2.0°C
always "rain"      16/28       57%
"like today"       17/28       61%
```

Read it against the baselines first. App B beats both guesses by a clear margin. App A barely does. App C loses to "always rain". For temperature, app B is also closest, off by 0.7 °C on an average day; app C is off by 2.0 °C.

Every app was scored on the **same 28 days**. If one app is missing a reading, the script drops that day for all of them, so nobody gets an easier month.

## Only the days that disagree count
<!-- bite: 9dc30a8c-5310-4ca0-b31b-a52239c156d3 -->

Is app B's 22 against 17 real? Split the days four ways:

![The 28 days of the example split four ways, comparing app B with the guess that tomorrow will be like today. On 15 days both were right and on 4 days both were wrong; those 19 days say nothing about which is better, so they are greyed out. On 7 days only app B was right, and on 2 days only the guess was right. Only these 9 days where they disagree count: app B won 7 of them](images/rs-paired-days.svg)

On 19 days they agreed (both right or both wrong), so those days can't tell you which is better. Everything comes down to the **9 days they disagreed**: app B won 7 and the guess won 2. Now the question is sharp: *if the two were really equally good, how often would one of them win 7 or more out of 9 just by luck?*

## The coin-flip test
<!-- bite: cb8d0ee2-e9a9-473c-8e17-ab6d112ed061 -->

If app B and the guess were equally good, each disagreement day would be a coin flip. So count how often a fair coin gives 7 or more heads in 9 flips:

![The coin-flip test. If app B and the guess were really equally good, each disagreement day would be a coin flip. Left, 4 weeks: the bars show how often each number of wins out of 9 would happen by luck; the orange bars, 7 or more wins, add up to 46 in 512, about 0.09, so 7 out of 9 happens by luck about 9 times in 100. Right, 8 weeks with the same pattern, 14 wins out of 18: the orange tail, 14 or more, adds up to about 0.015, under 2 times in 100, so luck is a much poorer explanation](images/rs-coin-flip-test.svg)

Nine flips can land 2⁹ = 512 ways. The ways with 7, 8 or 9 heads are $\binom{9}{7} + \binom{9}{8} + \binom{9}{9} = 36 + 9 + 1 = 46$, where $\binom{9}{7}$ ("9 choose 7") is the number of ways to pick which 7 flips are heads. So:

$$p = \frac{46}{512} \approx 0.09$$

## What p ≈ 0.09 means
<!-- bite: fa65a0ef-ee70-487e-b689-2f88b3b862fb -->

That number is the **p-value**: the chance of a result at least this strong if there were really no difference. This test is called the **sign test** (with two methods on the same days, it's also known as McNemar's test).

Luck alone would give app B a result this good about 9 times in 100. That's not very often, but it's not rare either. Most fields use 0.05 (5 times in 100) as the line, and 0.09 is above it. So the honest conclusion is: **we can't rule out luck. Four weeks wasn't enough to show app B beats the guess.**

That's not "app B is no better". It's "this study couldn't tell". Look at the right-hand picture: with eight weeks and the same pattern (14 wins out of 18), p drops to about 0.015, and luck becomes a poor explanation. More days shrink the luck, as the last lesson said.

You tested the direction you predicted in `plan.md` (app B *better*), which is why only the right-hand tail counts. Choosing the direction before the data is part of what makes the test honest.

## Step 1: run the analysis
<!-- bite: b63f61a7-b694-4d9b-a047-83b3c1c376c2 -->

Save this script as `analyse.py` in your study folder. Check the two rules at the top match your `plan.md`, then run `python3 analyse.py data.csv`.

```python
"""Score the weather study.   python3 analyse.py data.csv"""
import csv
import sys
from math import comb

RAIN_CHANCE = 50   # the app "said rain" at this % or more (from plan.md)
RAIN_MM = 1.0      # "it rained" at this many mm or more (from plan.md)

rows = [r for r in csv.DictReader(open(sys.argv[1])) if all(r[c].strip() for c in
        ('date', 'app', 'rain_chance', 'forecast_high', 'rain_mm', 'actual_high'))]
apps = sorted({r['app'] for r in rows})
rained = {r['date']: float(r['rain_mm']) >= RAIN_MM for r in rows}
said = {(r['app'], r['date']): float(r['rain_chance']) >= RAIN_CHANCE for r in rows}
error = {(r['app'], r['date']): abs(float(r['forecast_high']) - float(r['actual_high'])) for r in rows}

# Score every app on the same days: days where every app has a reading and yesterday's rain is known.
dates = sorted(rained)
days = [d for prev, d in zip(dates, dates[1:]) if all((a, d) in said for a in apps)]
yesterday = dict(zip(dates[1:], dates))

right = {a: {d: said[a, d] == rained[d] for d in days} for a in apps}
right['always "rain"'] = {d: rained[d] for d in days}
right['"like today"'] = {d: rained[yesterday[d]] == rained[d] for d in days}

print(f'{len(days)} days scored\n')
print(f'{"":16}{"right":>8}{"hit rate":>10}{"avg error":>11}')
for name, r in right.items():
    hits = sum(r.values())
    err = f'{sum(error[name, d] for d in days) / len(days):.1f}°C' if name in apps else ''
    print(f'{name:16}{hits:>5}/{len(days):<3}{100 * hits / len(days):>8.0f}%{err:>11}')

print('\nEach app against "like today", on the days they disagree:')
for a in apps:
    wins = sum(right[a][d] and not right['"like today"'][d] for d in days)
    losses = sum(right['"like today"'][d] and not right[a][d] for d in days)
    n = wins + losses
    p = sum(comb(n, k) for k in range(wins, n + 1)) / 2 ** n if n else 1.0
    print(f'{a:16}won {wins}, lost {losses}   chance of {wins}+ wins out of {n} by luck: p = {p:.3f}')
```

Before you trust it on your data, **predict** one number by hand: count app A's right days for the first week yourself, and check the script agrees when you run it on just that week.

## Step 2: the coin-flip test by hand, once
<!-- bite: 0dd97b67-fdd4-4482-bcdc-b26786e3947f -->

Take one app's wins and losses from the script's last lines. Work out its p-value by hand, the way the coin-flip section did (count the ways to get that many wins or more, and divide by 2 to the power of the number of disagreement days), and check it matches the script. You only need to do this once, so the script's number means something to you.

## Your project so far
<!-- bite: 407118e8-a66f-44d4-bbf3-3baac9450780 -->

```text
my-study/
├── journal.md
├── reading-log.md
├── lit-review.md
├── plan.md
├── data.csv         ← complete: four weeks
└── analyse.py       ← scores every app and baseline, and runs the coin-flip test
```

**Done when** `analyse.py` prints every app's hit rate and average error next to both baselines and a coin-flip test with its p-value for each app against your planned baseline, and your hand count of one week's right days and one p-value by hand both agree with the script. Writing those numbers into claims is the next part.

## Terms used in this lesson
<!-- bite: 8c6021fe-9a48-40b6-a48a-9eb911d31882 -->

1. A **p-value** is the chance of a result at least this strong if there were really no difference.

2. The **sign test** compares two methods on the same days, counting only the days they disagree, as if each were a coin flip.

## Common pitfalls and traps
<!-- bite: c14bd62e-fcfa-4f22-acb9-df29922576e1 -->

1. **"Higher" read as "better".** A higher score in one small study can be luck.

2. **Reading p as the chance you're wrong.** It isn't; it assumes the null is true.

## Check your understanding
<!-- bite: 7250e72d-f031-4487-b879-48a9102dcebb -->

Try each one before you open the answer.

1. <!-- q: mcq id="2c7e0b95" -->
   Two phone chargers are tested on the same 20 phones. Charger X filled 12 phones faster, charger Y filled 6 faster, and on 2 phones they tied. How many phones count in a sign test?

   - [ ] 20
   - [x] 18
   - [ ] 12
   - [ ] 2

   <details><summary>Answer</summary>

   18: only the phones where they differ count. The 2 ties say nothing about which is faster.

   </details>

2. <!-- q: gap id="b80f4d16" answers="1;8;0.125" -->
   Two methods disagree on 3 days, and method X wins all 3. Treat each day as a coin flip.

   Number of ways to get 3 heads: ___. Total ways three flips can land: ___. So p = ___.

   <details><summary>Answer</summary>

   1 way (all heads) out of 8, so p = 1 ÷ 8 = 0.125. Even winning every disagreement can be luck when there are only 3 of them.

   </details>

3. <!-- q: mcq id="e41a7c58" -->
   A study reports p = 0.03 for the difference between two teaching methods. Which statement is correct?

   - [ ] There's a 3% chance the methods are equally good
   - [x] If the methods were really equally good, a difference this big would happen about 3 times in 100
   - [ ] There's a 97% chance the new method is better
   - [ ] The difference is big enough to matter

   <details><summary>Answer</summary>

   The p-value is the chance of data like this *if* there were no difference. It isn't the chance the null is true, and it says nothing about whether the difference is big.

   </details>

## Before moving on
<!-- bite: b15afa41-12c1-49f3-9f96-2c35b614828e -->

You're done when you can score results against the baselines on the same days, count only the disagreement days, run the coin-flip test, say what its p-value means, and your script and your hand working agree.

Recap: score everything on the same days and read it against the baselines. To ask "real or luck?", count only the days two methods disagree and ask how often a coin would do as well: that is the p-value. A p of about 0.09 does not rule out luck; more days shrink the luck.

**Next:** [[research/09-analyzing-and-interpreting-results-2|Analysing and Interpreting Results 2: Saying Only What You Showed]], where a small p is kept apart from a difference big enough to matter, and the numbers become the narrowest claim your data supports, written into `results.md`.

## Related
<!-- bite: 35ea588f-b793-455e-8481-c0718fb5227f -->

- [[research/07-methodology-and-experiment-design-2|Methodology and Experiment Design 2]]: the design that makes the analysis trustworthy.
- [[research/05-research-questions-and-hypotheses-2|Research Questions and Hypotheses 2]]: the null and alternative hypotheses being tested.
- [[research/09-analyzing-and-interpreting-results-2|Analysing and Interpreting Results 2: Saying Only What You Showed]]: effect size, narrow claims and writing `results.md`.
- [[data-science/03-inferential-statistics|Inferential Statistics]]: significance tests and confidence intervals in depth.

## About this lesson
<!-- bite: c3e8e07b-e2e4-4c7d-9b53-722fec71cf6d -->

**Level:** intermediate. Lesson 08 of the research subject, part A (doing the research). Part 1 of 2 on analysing and interpreting results. It covers scoring against baselines, the sign test on disagreement days, reading p-values, running `analyse.py` and checking it by hand. It moves the running study forward to a scored table and a p-value per app; `results.md` is written in part 2.

**Source:** standard statistical practice (the sign test, and McNemar's test for paired methods), *The Craft of Research*, and the reproducibility literature (Ioannidis, "Why Most Published Research Findings Are False"). Rewritten to the course standard, as a hands-on lesson, on 2026-11-26. The pictures come from `scripts/diagrams/research.py`, which asserts their numbers; the script and its example output are checked by the lab in `research/labs/weather-analysis/` (`python3 labs/run.py research/weather-analysis`).
