---
id: 0bb2f54a-9661-40fc-a526-296afe991a96
---

# Input Analysis 3: Four Common Data Challenges

**The four challenges of input data are little or no data, mixtures, nonstationary data and correlated data, each with its own fix before a distribution is fitted.**

## Before you start
<!-- bite: a192deb3-3ce9-4186-85de-be8a3f082cdf -->

You should have read [[systems-simulation/30-input-analysis-2|30 — Input Analysis 2]].

After this lesson you will be able to:

1. model an input when there is little or no data;
2. handle mixture distributions and nonstationary arrivals;
3. explain what goes wrong when correlated data is treated as independent, and how to model it.

## What the four challenges are
<!-- bite: 6c3ee994-b884-4647-aa40-ea51ffbc5d85 -->

[[systems-simulation/30-input-analysis-2|Lesson 30]] assumed plenty of clean, steady, independent data. But what if the data is thin, has two humps, peaks at lunchtime, or moves together with another input? These four are the heart of the exam's input-modelling and data-challenges questions. For each one: what it looks like, and what to do.

## Think of it like this
<!-- bite: 708de42a-876b-42b6-9ad8-9796a7619cc1 -->

Think of planning a journey with a torn map. Some roads are missing entirely, some are drawn twice, the busy ring road hides under a fold, and the shortcut everyone takes is not marked at all. You can still plan: ask locals where the shortcuts are, follow the roads that are drawn, and write down which parts you guessed.

Awkward data is that torn map in numbers: too little of it, two villages merged into one hump, a rush hour folded away, or roads that only make sense together. **Where the analogy stops working.** A torn map still shows true roads where it survives, while bad data can be confidently wrong everywhere — which is why each fix here ends with checking how much the guess matters.

## Terms used in the four data challenges
<!-- bite: 8a9d2bbe-2874-4f03-b0b5-5374eee6e9ec -->

1. **Mixture distribution:** This is a distribution built piece by piece, drawing from one component with one probability and another otherwise, giving two humps.
2. **Nonstationary data:** This is data whose behaviour changes over time, such as an arrival rate that peaks at lunchtime.
3. **NHPP:** This is a nonhomogeneous Poisson process, a Poisson process whose rate is a function of time since parameters.
4. **Correlated data:** This is data where variables move together, such as busy periods bringing longer service times.

## Terms used in the four data challenges: fallbacks
<!-- bite: 29726359-e9cb-4d84-b2c3-fa10fd0d9881 -->

5. **Bootstrap:** This is sampling with replacement from the empirical data itself, a fallback when no standard curve fits.
6. **Sensitivity analysis:** This is testing how much the answer moves when a guessed input moves, pricing the risk of little data.

## 1. Little or no data
<!-- bite: 6b560b9c-a2d4-4d39-9fcd-92f30f41221e -->

This turns up more often than you'd expect: there may be no data, or the data is awful, full of odd values and never cleaned. There are no great options, but you can:

1. **Ask experts** for the minimum, maximum and most likely values, and use a **uniform** or **triangular** distribution. Quantiles from the expert ("90% of jobs take under 12 minutes") are even better.
2. **Decide discrete or continuous,** then use the process: success or failure observations suggest Bernoulli, binomial, geometric or negative binomial; counts of arrivals suggest Poisson, and the gaps exponential; averages or sums suggest normal; bounded values suggest beta; reliability or job times suggest gamma, Weibull or lognormal.
3. **Think about the physical process** behind the variable.
4. Use **sensitivity analysis** ([[systems-simulation/34-verification-and-validation-2|lesson 34]]) to see how much the guess matters.

## 2. Nonstandard or mixture distributions
<!-- bite: 0d7b3d67-5f05-4173-8b29-0cca4b1135cf -->

Some data looks like two normal curves pushed together: two humps. A hospital's treatment times might mix quick check-ups and long procedures. Most fitting software can't fit that. Options:

1. **Model it as a mixture,** piece by piece: with probability 0.7 draw from the check-up distribution, otherwise from the procedure one.
2. **Sample from the empirical distribution,** or a smoothed version of it. Sampling straight from the data is a form of **bootstrapping**.

## 3. Nonstationary data
<!-- bite: 163c53fa-c5b1-4ed8-85aa-182566a018d8 -->

The arrival rate changes over time: restaurants, highway traffic, call centres, seasonal demand. Ignore it and you get GIGO, because the peaks vanish into the average.

The fix is a **nonhomogeneous Poisson process (NHPP)**: a Poisson process whose rate is a function of time. A practical way is a **constant rate within each period**, such as each hour: 10 per hour from 8 to 9, 25 per hour from 12 to 1, and so on.

## 4. Multivariate or correlated data
<!-- bite: 0fa13be6-af6f-4ef6-90df-f142ec750265 -->

Data doesn't have to be independent and identically distributed. Examples:

1. a person's height and weight are correlated;
2. monthly unemployment rates are serially correlated, each month like the last;
3. arrivals to a website jump when something goes viral;
4. a badly damaged part may need longer service at several stations in a row;
5. a tired server gives longer service times.

What to do:

1. Identify the kind of correlation and propose a model: **multivariate normal** for related variables like height and weight, **time series models** such as ARMA(p, q) or EAR(1) for serial correlation.
2. Estimate the parameters. For a multivariate normal: the means, variances and covariances.
3. Validate that the fitted model is actually good.
4. Or, with enough data, **bootstrap** from the empirical data.

## Why ignoring correlation is dangerous
<!-- bite: 310cdf79-c6dd-43f2-9d67-119617ed4368 -->

If busy periods also bring longer service, the two effects pile on top of each other: more customers *and* each taking longer. Model them as independent and the model loses that pile-up. It produces **too little variability**: queues look shorter and delays smaller than reality, and staffing decisions built on it are over-optimistic.

## Worked example 1: no records, one expert
<!-- bite: 4ae1231b-fd9e-48a9-84a6-12c4104a9b2c -->

**Formula.** With minimum $a$, mode $m$ and maximum $b$ from an expert, use Triangular$(a, m, b)$; its peak density is $2/(b - a)$, from area $1$ under the triangle.

**Knowns:** a new clinic's consultation: at least $8$, most likely $14$, at most $30$ minutes. **Want:** the distribution and peak $=?$

## Worked example 1 continued: the expert becomes a triangle
<!-- bite: 4130ef12-27a0-4bfd-9e0b-9c69faabc2b7 -->

**Put in the values:** Triangular$(8, 14, 30)$, with peak height $2/(30 - 8) = 2/22 \approx \mathbf{0.091}$ at $14$ minutes. Then run sensitivity analysis: if the mode were really $18$, how much would the waiting answers move? That prices the guess before any records exist.

## Seeing worked example 1
<!-- bite: 261266ac-d058-4239-84bf-6b25afa5bc8c -->

![An expert triangular distribution for a new consultation time: minimum 8 minutes, most likely 14 minutes, maximum 30 minutes, rising linearly to its peak at 14 and falling to zero at 30, used when no records exist yet.](images/ss-29-triangular-expert.svg)

## Worked example 2: two humps, one mean of 25
<!-- bite: c091e5b1-b6ee-4b1b-b675-fa31215fa371 -->

**Formula.** Mixture mean $=$ weight $\times$ component mean, added over components: $E[X] = 0.7 \times 10 + 0.3 \times 60$ here.

**Knowns:** treatment is a quick check‑up near $10$ minutes with probability $0.7$, otherwise a long procedure near $60$ minutes. **Want:** the overall mean, and why no single normal fits $=?$

## Worked example 2 continued: the mean sits between the humps
<!-- bite: bd9cd9b4-2da3-4011-a621-b2d819be6fe9 -->

**Put in the values:** $E[X] = 7 + 18 = \mathbf{25}$ minutes. But almost no treatment actually takes $25$ minutes: most are near $10$ or near $60$. A single normal centred at $25$ would invent plenty of medium treatments the hospital never sees, so model the mixture piece by piece, or sample the empirical data (bootstrapping).

## Seeing worked example 2
<!-- bite: 33d0c6a9-a6a8-4721-9e7c-92b9eeb02a79 -->

![A mixture distribution with two humps: with probability 0.7 a quick treatment near 10 minutes, and with probability 0.3 a long procedure near 60 minutes, giving an overall mean of 25 minutes that no single normal curve describes.](images/ss-29-mixture.svg)

## Worked example 3: rates by the hour, not one daily rate
<!-- bite: 1a0f0406-2dbb-43c1-a642-2eb8186f6b78 -->

**Formula.** Expected arrivals in a period $=$ rate $\times$ length of that period, summed period by period for an NHPP.

**Knowns:** rates $10$/hour from 8–9, $15$/hour from 9–12, $25$/hour from 12–13. **Want:** expected arrivals from 8 to 13, against one daily‑average rate $=?$

## Worked example 3 continued: 80 arrivals, peak intact
<!-- bite: 066c18d5-80f4-4188-b311-c3ef6a5825b7 -->

**Put in the values:** $10 \times 1 + 15 \times 3 + 25 \times 1 = 10 + 45 + 25 = \mathbf{80}$ expected arrivals. A single rate fitted to the whole span would spread those $80$ evenly and erase the $25$/hour lunchtime peak — precisely where the queues form. Constant rate within each period, changing between periods, is the practical NHPP.

## Seeing worked example 3
<!-- bite: 9942ba32-3f83-45a7-9c0d-8efba502e5b1 -->

![A nonhomogeneous Poisson arrival rate by hour of day: 10 per hour from 8 to 9, 15 per hour from 9 to 12, a peak of 25 per hour from 12 to 13, and 12 per hour from 13 to 17; the expected total from 8 to 13 is 10 plus 45 plus 25 equals 80 arrivals.](images/ss-29-nhpp.svg)

## Worked example 4: when the pile-up triples utilisation
<!-- bite: 0ac15a19-28a9-4b59-8fb7-c898a7883e5f -->

**Formula.** Utilisation $\rho = \lambda/\mu$. In a busy period with arrivals doubled and service times multiplied by $1.5$ (so $\mu$ divides by $1.5$): $\rho' = (2\lambda)/(\mu/1.5) = 3\rho$.

**Knowns:** base utilisation $\rho = 0.3$. **Want:** busy‑period utilisation, modelled correlated against independent $=?$

## Worked example 4 continued: 0.3 becomes 0.9
<!-- bite: 221debe2-64fa-4795-9a1d-57a4fb5cc99d -->

**Put in the values:** $\rho' = 3 \times 0.3 = \mathbf{0.9}$. Modelled independently, the busy period looks like a mild $0.3$ with short queues; modelled with the correlation, it is a near‑saturated $0.9$ where queues explode ([[systems-simulation/16-littles-law-and-the-mm1-queue|lesson 16]]). Ignoring correlation does not just miss a detail — it misses the worst hour of the day.

## Seeing worked example 4
<!-- bite: 7a3bee41-9279-4794-8f8e-fbb85f9e30de -->

![The correlation pile-up in one busy period: modelled independently the utilisation stays at 0.3, but arrivals doubling and service times lengthening by half together multiply utilisation by 3 to 0.9, where queues explode.](images/ss-29-pileup.svg)

## Common pitfalls
<!-- bite: 128ba45b-3ba9-4e3c-8447-1e43bc31a867 -->

1. **Giving up when there is no data.** Experts and the physical process still give a defensible distribution.
2. **Forcing one distribution onto two humps.** Use a mixture or the empirical data.
3. **One rate for the whole day.** Use a rate per period.
4. **Assuming independence because it's easier.** It biases the model towards optimism.
5. **Averaging a mixture into one curve.** Worked example 2's mean of $25$ minutes describes almost no real treatment; keep the humps separate.
6. **One rate for a peaked day.** Worked example 3's lunchtime $25$/hour is the hour that sizes the system; averaging it into the day staffs for a fiction.

Every challenge here starts with how the data was collected in the first place. Next lesson covers collecting and preparing data in practice, using the 2024/25 paper's hospital and bank questions.

## Limits: fixes are models too, with their own risks
<!-- bite: d4092f2e-4655-45da-8665-c7ab6ec7cfd9 -->

- **An expert triangle is still an opinion.** Worked example 1's range can be challenged by sensitivity analysis, not cured by it.
- **A mixture fitted badly is worse than empirical.** Bootstrapping the real two‑humped data beats inventing component weights nobody measured.
- **Correlation models need joint data.** Multivariate and time‑series fits ([[systems-simulation/30-input-analysis-2|lesson 30]]'s question 2) cannot be estimated from marginal samples collected separately.

## Check your understanding
<!-- bite: 2aeda242-3fa3-4dbe-a269-80ecc390b533 -->

Try each one before you open the answer.

1. <!-- q: mcq id="a3191802" -->
   A new clinic has no records. A nurse says a consultation takes between 5 and 25 minutes, most often 10. What should you do?

   - [ ] Wait until a year of data has been collected
   - [x] Use Triangular(5, 10, 25) from the nurse's estimate, and test how sensitive the results are to it
   - [ ] Assume every consultation takes 10 minutes
   - [ ] Leave consultation time out of the model

   <details><summary>Answer</summary>

   Use the expert's minimum, most likely and maximum in a triangular distribution, then check with sensitivity analysis how much the guess affects the answer.

   </details>

2. <!-- q: mcq id="52ced077" -->
   A call centre receives 40 calls an hour in the morning and 120 an hour after lunch. How should arrivals be modelled?

   - [ ] A Poisson process with the daily average of 80 per hour
   - [x] A nonhomogeneous Poisson process, with a separate rate for each period
   - [ ] A constant gap of 45 seconds
   - [ ] A normal distribution

   <details><summary>Answer</summary>

   A nonhomogeneous Poisson process: a constant rate within each period, changing between periods. The daily average would hide the afternoon peak.

   </details>

3. <!-- q: open id="10d7b3e2" -->
   A hospital's treatment-time histogram has two clear humps, one around 10 minutes and one around 60. Give two ways to model it.

   <details><summary>Answer</summary>

   Model it as a mixture: with some probability draw from a short-treatment distribution, otherwise from a long one, with the probabilities and the two distributions fitted from the data. Or sample directly from the empirical (or smoothed empirical) distribution, a form of bootstrapping.

   </details>

4. <!-- q: open id="b8fe72bf" -->
   In an emergency department, busy nights also bring sicker patients who need longer treatment. What goes wrong if the model treats arrivals and treatment times as independent?

   <details><summary>Answer</summary>

   It misses the pile-up of more patients each needing more time, so it produces too little variability. Queues and waits come out shorter than in reality, and decisions on staff and beds are over-optimistic. Model the correlation, for example with a multivariate distribution, or bootstrap from the real data.

   </details>

5. <!-- q: gap id="99c02815" answers="multivariate normal;time series|time-series" -->
   For correlated variables like height and weight, use a ___ distribution. For serial correlation, like monthly unemployment, use ___ models such as ARMA or EAR(1).

   <details><summary>Answer</summary>

   Multivariate normal, then time series models.

   </details>

## Check your understanding: worked problems
<!-- bite: 14f696aa-0acf-4910-b2df-4c5bd2f08102 -->

Fix first, compute second, on each calculable one.

1. <!-- q: mcq id="e016fb1f" -->
   A new walk‑in centre has no records. A clinician says consultations take at least $8$, most likely $14$, at most $30$ minutes. What do you model, and what do you run afterwards?

   - [ ] Normal$(14, \text{anything})$, because consultations average $14$
   - [x] Triangular$(8, 14, 30)$ from the expert, then sensitivity analysis on how much the guess matters
   - [ ] Every consultation fixed at $14$ minutes
   - [ ] Nothing, until a year of records exists

   <details><summary>Answer</summary>

   Triangular$(8, 14, 30)$ uses exactly the minimum, mode and maximum the expert supplied; sensitivity analysis then prices how wrong that guess could make the answers.

   </details>

2. <!-- q: exact id="b3e8d7de" answer="26" -->
   Treatment times mix quick cases near $10$ minutes (probability $0.6$) with long cases near $50$ minutes (probability $0.4$). What is the overall mean treatment time, in minutes?

   <details><summary>Answer</summary>

   Formula: mixture mean $= 0.6 \times 10 + 0.4 \times 50 = 6 + 20 = \mathbf{26}$ minutes — a value few actual treatments take, which is why the mixture is kept split.

   </details>

3. <!-- q: exact id="299c28d2" answer="50" -->
   A call centre's NHPP rate is $25$ calls per hour between 12:00 and 14:00. How many calls are expected in those two hours?

   <details><summary>Answer</summary>

   Formula: expected $=$ rate $\times$ period length $= 25 \times 2 = \mathbf{50}$ calls, at the constant rate held within the period.

   </details>

4. <!-- q: mcq id="47bfe0b2" -->
   In an emergency department, the busiest nights bring both more patients and sicker ones needing longer treatment. Base utilisation is $0.3$; in the busy period arrivals double and service times grow by half. What does an independent model predict for the busy period, against the correlated truth?

   - [ ] $0.3$ both ways; correlation only affects means
   - [x] $0.3$ independent against $0.9$ correlated — the model understates queues exactly when they explode
   - [ ] $0.6$ independent against $0.3$ correlated
   - [ ] $1.5$ correlated, so the department is simply impossible to model

   <details><summary>Answer</summary>

   Independent modelling keeps $\rho = 0.3$; with the pile‑up, $\rho' = 2\lambda/(\mu/1.5) = 3 \times 0.3 = 0.9$. That gap — mild on paper, near‑saturated in reality — is why ignoring correlation biases staffing optimistic.

   </details>

## Before moving on
<!-- bite: 2bb6ee85-d07f-4489-b927-3f9b26221395 -->

You can handle the four data challenges and explain the danger of ignoring correlation. **Next:** [[systems-simulation/32-collecting-and-preparing-data|32 — Collecting and Preparing Data]].

## Related
<!-- bite: d3a397bf-23fb-421c-9817-19f190f60f93 -->

- Previous: [[systems-simulation/30-input-analysis-2|30 — Input Analysis 2]] — choosing a distribution with five questions.
- [[systems-simulation/index|Systems simulation map]]

## About this lesson
<!-- bite: 9849d234-6f14-478c-a3d1-ec73475eeb41 -->

**Level:** Intermediate. **Covers:** little or no data, mixtures, nonstationary data and the nonhomogeneous Poisson process, correlated data, and why ignoring correlation biases the model.

**Where it sits:** part 3 of 3 on input analysis.

**Source:** the author's own SSG 517 study notes, sections 6 and 9 (Q4). The sensitivity-analysis tip for little data comes from the Q4 answer outline.

Brought to standard on 2026-12-14: a question opening line, an everyday-picture bite and numbered terms lists; four worked examples, one per challenge (an expert triangular from no records, a two‑humped mixture with mean $25$, hourly NHPP rates totalling $80$ arrivals by 13:00, and a correlation pile‑up tripling utilisation to $0.9$) each pictured from `scripts/diagrams/systems_simulation.py`; pitfalls extended from four to six, a limits bite, a Previous link in Related, and a worked-problems quiz taking the lesson from 5 to 9 questions.
