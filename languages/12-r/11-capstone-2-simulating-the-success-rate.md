---
id: 0b530ca1-9a46-45a6-98fa-86f68a8ef922
---

# Capstone 2: Simulating the Success Rate

**Logwatch simulates independent requests succeeding with the fixture's success probability $\frac{3}{4}$, and reads the running proportion checkpoint by checkpoint.**

## Before you start
<!-- bite: 580cb136-503b-4de6-a187-123e77db4d95 -->

You should be able to aggregate the fixture and state its success rate from [[languages/12-r/10-capstone-1-parsing-and-aggregating-logwatch|10 — Capstone 1: Parsing and Aggregating Logwatch]], and read a running proportion from [[languages/12-r/06-probability-ideas-in-r-1|06 — Probability Ideas in R 1: Conditioning, Bayes, Convolution and the Law of Large Numbers]].

After this lesson you will be able to:

1. Turn the fixture rate $\frac{18}{24}$ into a Bernoulli probability, stated as a model assumption.
2. Describe one seeded simulation exactly: seed, probability, draws, and checkpoints.
3. Read the running proportion's settling and separate theorem from this-seed-this-machine.
4. Say what the simulation cannot establish about real traffic.

Nothing here was run on the authoring machine: there is no R there (one bounded recheck: `which Rscript R` found nothing; `/usr/lib/R` and `/opt/R*` do not exist; nothing was installed or downloaded), so every R line below is written-not-run. The trace is a seeded pure-Python model in `scripts/diagrams/r_course.py`, labelled modelled-not-R wherever it appears, because R's `set.seed` stream differs.

## What simulating the success rate is
<!-- bite: 89c62f87-a611-4c4c-8174-68eb12b3c52f -->

[[languages/12-r/10-capstone-1-parsing-and-aggregating-logwatch|Lesson 10]] counted $18$ successes in $24$ fixture lines. But what would a long run of similar requests look like? Simulation answers by replacing the fixture with a rule — each request succeeds independently with probability $\frac{3}{4}$ — and drawing that rule many times. The running proportion over the draws is the picture: early checkpoints swing, later ones settle near $\frac{3}{4}$.

## Think of it like this
<!-- bite: 59572cbd-29b7-4723-84aa-5dec449f763f -->

Think of flipping a bent coin whose heads share is three in four. The first flips shout whatever they like. After thousands, the running share of heads quietens near three quarters, because each new flip moves the average less than the last one did.

**Where the analogy stops working.** A real bent coin has one fixed bias. The fixture's $\frac{3}{4}$ is just $18$ of $24$ teaching lines, and real requests arrive in bursts, retries and outages — not as independent flips. The simulation shows what independence would settle to, never that traffic is independent.

## Where we stopped
<!-- bite: 374d5c0d-8168-4487-a14b-560da9bd542d -->

Capstone 1 left the thread at counted fields: $24$ parsed rows, class-2xx successes $18$, overall rate $\frac{3}{4}$, and host rates $\frac{3}{4}$, $\frac{5}{8}$ and $\frac{7}{8}$. This lesson takes the overall rate into one seeded simulation. The host differences stay in the fixture; the simulation deliberately uses one probability for every draw.

## Terms used in this lesson
<!-- bite: b7442c31-e65a-4db3-98aa-229b89e1890b -->

1. **Bernoulli trial**: One yes-no draw: success with probability $p$, failure with probability $1 - p$. Here success means a simulated class-2xx response.
2. **Running proportion**: Successes so far divided by draws so far, recomputed at each checkpoint.
3. **Checkpoint**: A chosen run length at which the running proportion is recorded, here $10$ up to $20000$ draws.

## Terms used in this lesson: what the seed fixes
<!-- bite: 95d3852d-e7a2-4214-a561-f27226b625af -->

4. **Seed**: The starting value that makes one generator repeat its own stream. Python seed $4242$ here; R's `set.seed(4242)` would start a different stream.
5. **Expected value**: The long-run average the running proportion heads for: for Bernoulli($p$), it is $p$ itself, here $\frac{3}{4}$.
6. **Simulation check**: A seeded run used to check a shape or a rate behaves as expected — exact about its own draws, approximate about any rule beyond them.

## Step 1: from fixture rate to Bernoulli probability
<!-- bite: 3d950485-6dd0-47ae-99d3-0c2f922c298a -->

The model assumption is stated before any draw: simulated requests succeed independently with the fixture's overall probability.

$$p = \frac{18}{24} = \frac{3}{4} = 0.75$$

Independent is doing real work in that sentence. It is false of real traffic in obvious ways — one outage fails many requests in a row — and the lesson keeps it visible rather than burying it. What the assumption buys is a clean question: under independence at $p = 0.75$, where does the running proportion settle?

**Done when** you can write the probability from the fixture counts and name the independence assumption in one breath.

## Seeing the simulation settle
<!-- bite: ce003736-a574-43e0-ba0d-737231070270 -->

The seeded run drawn as a trace — modelled in Python with seed $4242$, not an R plot:

![Running proportion of successes in Bernoulli draws with probability three quarters, modelled in Python with seed 4242, not an R plot: 0.8 after 10 draws, 0.741 after 1000 draws and 0.7512 after 20000 draws near the dashed line at 0.75, the fixture success rate 18 over 24](images/r-logwatch-lln.svg)

## Step 2: the seeded setup, stated completely
<!-- bite: d71832f7-fe6e-4c43-8b8f-1cee026d8baf -->

One run, fully specified: Python `random.Random(4242)`, Bernoulli($0.75$), $20000$ draws, successes counted cumulatively, proportions recorded at $10, 50, 100, 500, 1000, 5000, 10000$ and $20000$ draws. Anyone re-running the model gets this stream; nobody gets it from R, whose generator differs under any seed. The R fragment shape is the same setup in R spellings:

```r
set.seed(4242)                    # fragment: R's own stream, not this trace
sim <- rbinom(20000, 1, 0.75)     # fragment: 20000 zeros and ones
```

**Done when** you can recite the setup — seed, probability, draws, checkpoints — without looking.

## Step 3: the checkpoint table
<!-- bite: c8490ff2-72b8-4525-a354-314bca84a008 -->

The seeded run, checkpoint by checkpoint:

| Draws so far $n$ | Successes so far | Running proportion |
|---|---|---|
| $10$ | $8$ | $0.8$ |
| $50$ | $42$ | $0.84$ |
| $100$ | $78$ | $0.78$ |
| $500$ | $366$ | $0.732$ |
| $1000$ | $741$ | $0.741$ |

## Step 3: the checkpoint table, the long run
<!-- bite: 4f1c3f31-fa8e-4875-bb4a-a504df69c6bf -->

The later checkpoints of the same seeded run:

| Draws so far $n$ | Successes so far | Running proportion |
|---|---|---|
| $5000$ | $3746$ | $0.7492$ |
| $10000$ | $7543$ | $0.7543$ |
| $20000$ | $15024$ | $0.7512$ |

Each row is exact for this seed in the Python model, asserted there before drawing. Early rows swing either side of $0.75$; from $n = 5000$ onward every row sits within $0.005$ of it.

**Done when** you can point at the first checkpoint above $0.75$, the first below, and the run length where the swing shrinks to thousandths.

## Step 4: reading the checkpoints like a scientist
<!-- bite: 22846c5b-7554-4119-bbba-43859c7deb8c -->

Two readings at once. The theorem's part: the distance to $0.75$ shrinks overall, from $0.05$ at $n = 10$ to $0.0012$ at $n = 20000$, heading for the expected value. This seed's part: the route — above at $10$, $50$ and $100$, below at $500$ and $1000$, a hair above at the end. Another seed traces another route to the same neighbourhood, and R's stream under `set.seed(4242)` would be that other route, not this one.

**Done when** you can split any checkpoint claim into its theorem part and its this-seed part.

## Worked build 1: two checkpoints by division
<!-- bite: 5c926d31-ee8c-4690-9317-db90ed5acb83 -->

At $n = 100$: successes $78$, so the running proportion is $\frac{78}{100} = 0.78$. Distance from $0.75$: $0.78 - 0.75 = 0.03$. At $n = 1000$: $\frac{741}{1000} = 0.741$, distance $0.75 - 0.741 = 0.009$ below. Ten times the draws cut the distance roughly threefold here — the wobble dying at the pace [[languages/12-r/06-probability-ideas-in-r-1|lesson 06]] described, about $1/\sqrt{n}$.

**Done when** you can compute both checkpoints and their distances from the counts alone.

## Worked build 2: expected counts against observed counts
<!-- bite: be4050a9-ff71-446e-8215-f7cf77f0a341 -->

Under the model, expected successes in $5000$ draws are $5000 \times 0.75 = 3750$. The seeded run shows $3746$: $4$ below expectation. At $n = 20000$ the expectation is $15000$ and the run shows $15024$: $24$ above, on a base twenty times larger. Counts wobble by growing amounts; proportions wobble by shrinking ones. That split is exactly why checkpoints record proportions.

**Done when** you can state both expectations, both observed counts, and why the proportion is the honest thing to watch.

## Worked build 3: what this simulation cannot say about the fixture
<!-- bite: 8487297f-2a29-466c-88d2-40cbaf0f2bb9 -->

The run cannot upgrade $\frac{18}{24}$ into a truth about traffic. The fixture rate came from $24$ generated teaching lines; the simulation assumes that rate and independence, then echoes the rate back through a long run. What it genuinely adds is shape knowledge: how fast a proportion settles, how misleading the first $100$ draws can be, and how a checkpoint table should be read. Real bursts and dependencies would need a different model, stated as plainly as this one.

**Done when** you can say, in two sentences, what the simulation establishes and what it borrows from its assumptions.

## The R in this lesson
<!-- bite: 704180be-45f1-45ff-acff-ebc94db259e3 -->

1. **Draw**: `rbinom(20000, 1, 0.75)` — fragment from [[languages/12-r/04-sampling-from-distributions-1|lesson 04]]; should return $20000$ zeros and ones from R's own stream.
2. **Seed**: `set.seed(4242)` before the draw — fragment; makes a given R machine repeat its own trace, never this Python trace.
3. **Running proportion**: a cumulative sum divided by run length, the lesson-03 fragment shape over `sim`.
4. **Checkpoints**: read the running proportion at the stated run lengths only; the endpoint neighbourhood is the check, the path is the seed's.

## Common pitfalls and traps
<!-- bite: eb9b4dcf-e937-466e-b3ee-0a96e5bb6ab1 -->

1. **Quoting the route as the theorem.** Seed $4242$ opened at $0.8$ and $0.84$. Another seed opens elsewhere; only settling towards $0.75$ is guaranteed.
2. **Expecting R's stream from a Python seed.** Same seed number, different generator. Values here teach shape; an R run checks neighbourhood, not digits.
3. **Believing independence because the simulation used it.** Real requests retry, burst and fail together. The assumption is the model's, stated in Step 1, not traffic's.
4. **Reading early checkpoints as verdicts.** At $n = 50$ the proportion was $0.84$. Fifty draws shout; $20000$ whisper near $0.75$.
5. **Upgrading the fixture rate.** $\frac{3}{4}$ summarises $24$ generated lines. The simulation borrows it; it does not confirm it.

## Check your understanding
<!-- bite: e65c453e-2c75-4da7-a0fe-e0bc89c03086 -->

Try each one before you open the answer.

1. <!-- q: mcq id="9f200cf0" -->
   In this simulation, what does one Bernoulli($0.75$) draw represent?

   - [x] One simulated request succeeding with probability $0.75$, independently
   - [ ] One real fixture line, copied from `log_frame`
   - [ ] The success rate of the whole $24$-line fixture

   <details><summary>Answer</summary>

   The first. Each draw is one simulated request under the stated independence assumption; the fixture rate supplied the probability, not the draws.

   </details>

2. <!-- q: exact id="9504278a" answer="0.741" -->
   In the seeded run, $741$ of the first $1000$ draws are successes. What is the running proportion?

   <details><summary>Answer</summary>

   $0.741$ — $\frac{741}{1000}$, sitting $0.009$ below the expected value $0.75$ on this seed.

   </details>

3. <!-- q: gap id="05322c4a" answers="expected value|mean" -->
   As draws grow, the running proportion settles towards the variable's ___.

   <details><summary>Answer</summary>

   Expected value, here $0.75$ itself. The route is the seed's; the destination is the theorem's.

   </details>

4. <!-- q: mcq id="3813acb0" -->
   Why would `set.seed(4242)` in R not reproduce the checkpoint table?

   - [ ] R ignores seeds
   - [x] Python's `random.Random(4242)` and R's generator are different streams
   - [ ] Bernoulli draws cannot be seeded

   <details><summary>Answer</summary>

   Different generators, different streams. The seed restarts whichever generator owns it; reproducibility holds within one programme.

   </details>

5. <!-- q: open id="ab4f4c9e" -->
   What is wrong with claiming the simulation proves real logwatch traffic succeeds $75\%$ of the time?

   <details><summary>Answer</summary>

   Model answer: the run assumes $p = 0.75$ and independence, borrowing both from the $24$-line fixture. It can show how a proportion settles under those assumptions, never that real traffic — bursty, retrying, outage-prone — obeys them.

   </details>

6. <!-- q: exact id="622a357f" answer="0.0012" accept="0.0012" -->
   At $n = 20000$ the running proportion is $0.7512$. How far is it from $0.75$?

   <details><summary>Answer</summary>

   $0.0012$ — $0.7512 - 0.75$, after $20000$ draws on this seed.

   </details>

## Check your understanding: worked problems
<!-- bite: ba89a140-85d2-44c9-b658-4738ca7db4a6 -->

1. <!-- q: exact id="338fff96" answer="0.745" sigfigs="3" -->
   A seeded run has $2980$ successes in its first $4000$ draws. What is the running proportion?

   <details><summary>Answer</summary>

   $0.745$ — $\frac{2980}{4000} = 0.745$.

   </details>

2. <!-- q: exact id="87d68811" answer="6000" -->
   Under Bernoulli($0.75$), how many successes are expected in $8000$ draws?

   <details><summary>Answer</summary>

   $6000$ — $8000 \times 0.75$. An observed count may sit either side; the expectation is the heading value.

   </details>

3. <!-- q: exact id="1b2d9d03" answer="0.03" -->
   A run shows proportion $0.78$ at some checkpoint, against expected value $0.75$. What is the distance, and which side?

   <details><summary>Answer</summary>

   $0.03$ above — $0.78 - 0.75$. The side is this seed's property; the shrinking distance is the theorem's shape.

   </details>

4. <!-- q: exact id="628117e2" answer="3750" -->
   How many successes does the model expect in the first $5000$ draws at $p = 0.75$?

   <details><summary>Answer</summary>

   $3750$ — $5000 \times 0.75$. The capstone seed showed $3746$, just $4$ below.

   </details>

## Practice — independent task
<!-- bite: 4dc857be-105b-47b7-b93c-f9af6a0822a5 -->

Fill the simulation part of logwatch-r yourself, from the spec in this lesson:

1. Write the setup line by line: probability from the fixture counts, seed $4242$, $20000$ draws, checkpoint lengths. Predict the endpoint neighbourhood before computing anything.
2. Produce the checkpoint table and mark each row above or below $0.75$. With a machine running R, run the fragments and check the endpoint neighbourhood only — never the path against this Python trace.

**Done when** your checkpoints land on $0.8, 0.84, 0.78, 0.732, 0.741, 0.7492, 0.7543, 0.7512$ in the model, the above-below split matches rows $10, 50, 100, 10000, 20000$ above and $500, 1000, 5000$ below, and your reading separates theorem from seed in writing.

## Tradeoffs, limits and extensions
<!-- bite: a37e949b-72b5-48a0-add8-c73394bcdce7 -->

Simulation reaches the shape of any rule you can state, and repays exactness with wobble that only length buys down. Here the exact part is one line — the expected value is $p$ itself — so the simulation earns its place as a reading exercise and a sanity shape, not as a calculator. Real traffic models would need dependence stated and defended; that extension starts only after this independence assumption can be recited, challenged and replaced on purpose.

## Before moving on
<!-- bite: 93e4f196-861c-4d0a-bf1c-0f299d0d45f8 -->

One seeded run at $p = \frac{3}{4}$: $0.8$ at $n = 10$, $0.741$ at $n = 1000$, $0.7512$ at $n = 20000$, distances shrinking towards the expected value while the route stays this seed's property. The trace is modelled-not-R, the R spellings are fragments, and the independence assumption is on the table where it belongs.

**Next:** [[languages/12-r/12-capstone-3-fitting-and-reporting-logwatch|12 — Capstone 3: Fitting and Reporting Logwatch]] — because counts and a settling proportion still leave one logwatch question open: how do the daily counts trend, and where does a fitted line stop being evidence?

## Related
<!-- bite: 9587109d-5bfb-4194-8090-5c0015e4e744 -->

- [[languages/12-r/10-capstone-1-parsing-and-aggregating-logwatch|10 — Capstone 1: Parsing and Aggregating Logwatch]] — the fixture rate simulated here
- [[languages/12-r/06-probability-ideas-in-r-1|06 — Probability Ideas in R 1: Conditioning, Bayes, Convolution and the Law of Large Numbers]] — the settle-down reading this capstone reuses
- [[languages/index|Languages]] — the other language subjects, R among them

## About this lesson
<!-- bite: eefae8d1-c4de-4fde-a5b6-15199986f7c0 -->

- **Not run yet:** no R and no Rscript exist on the authoring machine (one bounded recheck: `which Rscript R` found nothing; `/usr/lib/R` and `/opt/R*` do not exist; nothing was installed or downloaded), so `set.seed(4242)` and `rbinom(20000, 1, 0.75)` above are fragments — what they should return, never recorded R behaviour. The trace is one seeded pure-Python run (`random.Random(4242)`, Bernoulli $0.75$): $0.8$ at $n = 10$, $0.78$ at $n = 100$, $0.741$ at $n = 1000$, $0.7492$ at $n = 5000$, $0.7512$ at $n = 20000$ — asserted in `scripts/diagrams/r_course.py` before drawing, labelled this-seed-this-machine wherever it appears, and the picture is labelled modelled-not-R-plot. Extraction in this subject means the lesson fences' modelled traces re-verified by re-running those script models; no R extraction run is claimed without an interpreter. A LIVE-style queue entry puts the first real R run of [[languages/12-r/01-installing-and-setting-up-r|lesson 01]]–[[languages/12-r/12-capstone-3-fitting-and-reporting-logwatch|lesson 12]] first among its risks: install R, record `Rscript --version`, run everything, and check this simulation's endpoint neighbourhood in R's own stream.
- **Level:** Beginner. Capstone lesson 2 of 3 in [[languages/12-r/index|R]]: simulating the fixture success rate.
- **Sources:** planned from the GEG 222 outline in the [[old-unilag-systems-engineering/index|Old UNILAG Systems Engineering]] course guide.
