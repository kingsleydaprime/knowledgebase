---
id: 61207652-1167-4411-ae7f-efaf8e03be86
---

# Modelling Process Quality

**Every process varies; modelling that variation with the normal, binomial and Poisson distributions lets you predict what fraction of the output will be bad.**

## Before you start
<!-- bite: af939232-9532-4786-8d62-a2dd5fc9c6cc -->

You should have read [[statistical-quality-control/01-what-statistical-quality-control-is|01 — What Statistical Quality Control Is]]. The three distributions are introduced in [[mathematics/05-probability-statistics/04-random-variables-and-distributions/01-distributions|Distributions]]; you need a normal table or a calculator with $\Phi$.

After this lesson you will be able to:

1. tell common causes from special causes of variation, and say who must act on each;
2. find the fraction of a normal process outside its specification;
3. use the binomial distribution for defectives in a sample, and the Poisson distribution for defects on a unit.

## What process variation is
<!-- bite: 7af596cc-4b53-44f0-bdc1-39cfdb43ce9d -->

A filling machine never puts exactly 500 ml in every bottle. Where does that variation come from, and which of it can you remove? Variation has two kinds of cause.

1. **Common causes** (also called chance or random causes) are the many small sources of variation that are always present: tiny differences in material, temperature, vibration. Together they form a **stable system of chance causes**, and the process is **in statistical control**: its output is predictable. Reducing them needs a change to the system itself, which is **management's** job.
2. **Special causes** (also called assignable causes) are identifiable events: a worn tool, a bad batch of material, an untrained operator, a faulty fixture. They make the process unstable. They must be found and removed, which is the **operator's or engineer's** job.

Variation also shows at three levels: **within a piece** (one shaft thicker at one end), **piece to piece**, and **time to time** (morning against afternoon).

## Think of it like this
<!-- bite: be11bf83-1376-488b-95da-eb3b635e4113 -->

Think of your bus ride to work. Most days it takes 40 to 50 minutes: traffic lights, passengers boarding and the driver's pace all add small random amounts. That is common-cause variation, and no single fix removes it. One day it takes two hours because a tanker has broken down on the bridge. That is a special cause: one event you can name.

Where it stops matching: you cannot clear the bridge yourself, but in a factory a special cause such as a worn tool can be found and removed.

## Seeing common and special causes
<!-- bite: d24ba1d2-a8b1-47b6-a497-6c755623a807 -->

![Two run charts. Top: only common causes, so the points wander randomly about one level. Bottom: a special cause at sample 11 (a new batch of material) shifts the level up by about two units.](images/sqc-02-causes.svg)

## The normal model and the fraction out of specification
<!-- bite: f3d9507f-5680-458a-a73b-c6bd889d6dc6 -->

A measured characteristic from a stable process (a length, a weight, a time) is usually close to **normal** with mean $\mu$ and standard deviation $\sigma$. The fraction **out of specification** is the area in the two tails beyond the limits:

$$p_{\text{out}} = \Phi\!\left(\frac{\text{LSL} - \mu}{\sigma}\right) + 1 - \Phi\!\left(\frac{\text{USL} - \mu}{\sigma}\right)$$

where $\Phi(z)$ is the standard normal cumulative probability. Each $z = (x - \mu)/\sigma$ says how many standard deviations a limit is from the mean.

## Worked example 1: a centred filling process
<!-- bite: 3ab86c49-7786-4ff2-90e6-f6527f1d727f -->

**Formula.** $p_{\text{out}} = \Phi(z_L) + 1 - \Phi(z_U)$.

**What we know:** bottles are filled with mean $\mu = 500$ ml and $\sigma = 2$ ml; the specification is 495 to 505 ml. **What we want:** the fraction of bottles out of specification.

**Put in the values:** $z_L = (495 - 500)/2 = -2.5$ and $z_U = (505 - 500)/2 = 2.5$. Each tail is $\Phi(-2.5) = 0.0062$, so $p_{\text{out}} = 2 \times 0.0062 = \mathbf{0.0124}$: **1.24%** of bottles.

## Seeing worked example 1
<!-- bite: 73e2910d-678d-4487-abd3-0bc65ad552d5 -->

![Worked example 1: a normal curve of fill volumes centred on 500 ml with standard deviation 2 ml. The specification limits at 495 and 505 ml are 2.5 standard deviations away; the small shaded tails beyond them hold 0.62 percent each, 1.24 percent in all.](images/sqc-02-centred.svg)

## Worked example 2: the same process drifts
<!-- bite: d6274429-ef47-489e-8db0-99ff3700ae43 -->

**Formula.** $p_{\text{out}} = \Phi(z_L) + 1 - \Phi(z_U)$.

**What we know:** the mean drifts to $\mu = 501.5$ ml; $\sigma$ is still 2 ml and the specification still 495 to 505 ml. **What we want:** the new fraction out of specification.

**Put in the values:** $z_L = (495 - 501.5)/2 = -3.25$, so the low tail is $\Phi(-3.25) = 0.0006$. $z_U = (505 - 501.5)/2 = 1.75$, so the high tail is $1 - \Phi(1.75) = 0.0401$. Total $p_{\text{out}} = \mathbf{0.0406}$: **4.06%**, more than three times as much, with no change in spread. Centring matters.

## Seeing worked example 2
<!-- bite: bbe61a67-7542-4039-97ef-63a410f61dde -->

![Worked example 2: the same normal curve shifted to a mean of 501.5 ml. The low tail beyond 495 ml almost vanishes (0.06 percent) but the high tail beyond 505 ml grows to 4.01 percent.](images/sqc-02-offcentre.svg)

## The binomial model for defectives
<!-- bite: b41b2c7c-1694-47c7-92cf-842a08b0c3e5 -->

When each item is either **defective** or not, independently, with the same probability $p$, the number of defectives $D$ in a sample of $n$ is **binomial**:

$$P(D = k) = \binom{n}{k} p^k (1 - p)^{n - k}$$

Its mean is $np$ and its variance $np(1 - p)$. This is the model behind the p and np charts ([[statistical-quality-control/06-control-charts-2|lesson 06]]) and acceptance sampling ([[statistical-quality-control/08-acceptance-sampling|lesson 08]]).

## Worked example 3: defectives in a sample
<!-- bite: a8c9d5db-c272-4363-aa73-beb07e5fb036 -->

**Formula.** $P(D = k) = \binom{n}{k} p^k (1-p)^{n-k}$.

**What we know:** a process makes 2% defective parts; an inspector takes $n = 50$. **What we want:** the chance of no defectives, of exactly one, and of two or more.

**Put in the values:** $P(0) = 0.98^{50} = \mathbf{0.3642}$. $P(1) = 50 \times 0.02 \times 0.98^{49} = \mathbf{0.3716}$. $P(2 \text{ or more}) = 1 - 0.3642 - 0.3716 = \mathbf{0.2642}$. Even with 2% defective, a sample of 50 shows no defectives more than a third of the time.

## Seeing worked example 3
<!-- bite: 4e8f7b40-5507-4f69-a99b-2ab1a67fe696 -->

![Worked example 3: binomial probabilities for 0 to 6 defectives in a sample of 50 at a 2 percent rate. The bars for 0 and 1 are 0.364 and 0.372; the bars for 2 or more, shaded, add to 0.264.](images/sqc-02-binomial.svg)

## The Poisson model for defects
<!-- bite: b7d45c15-f492-4471-bc40-994b8477630d -->

When we count **defects** (flaws) on a unit, which can have any number of them, the count $C$ is usually **Poisson** with mean $\lambda$:

$$P(C = k) = \frac{e^{-\lambda}\lambda^k}{k!}$$

Its mean and variance are both $\lambda$. This is the model behind the c and u charts ([[statistical-quality-control/06-control-charts-2|lesson 06]]).

## Worked example 4: scratches on a panel
<!-- bite: 29963bb9-88f0-425f-b973-410fb0f59877 -->

**Formula.** $P(C = k) = e^{-\lambda}\lambda^k/k!$.

**What we know:** painted panels average $\lambda = 3$ scratches. A panel with more than 5 is rejected. **What we want:** the chance a panel has no scratches, exactly 2, and the rejection rate.

**Put in the values:** $P(0) = e^{-3} = \mathbf{0.0498}$. $P(2) = e^{-3} \times 9/2 = \mathbf{0.2240}$. $P(\le 5) = e^{-3}(1 + 3 + 4.5 + 4.5 + 3.375 + 2.025) = 0.9161$, so the rejection rate is $1 - 0.9161 = \mathbf{0.0839}$, about 8.4%.

## Seeing worked example 4
<!-- bite: 9b24bd9c-e37a-4c22-b13c-e158ae61f92c -->

![Worked example 4: Poisson probabilities for 0 to 9 scratches with a mean of 3. The bars peak at 2 and 3 (0.224 each); the shaded bars for 6 or more add to 0.084, the rejection rate.](images/sqc-02-poisson.svg)

## Your turn: an over-long part
<!-- bite: d5f8bc89-b84e-42d8-93f7-96673a4fc264 -->

Lengths are normal with mean 80 mm and standard deviation 4 mm. There is only an upper limit, USL = 88 mm. What fraction of parts is too long?

<details><summary>Check</summary>

$z = (88 - 80)/4 = 2$, so $1 - \Phi(2) = \mathbf{0.0228}$: 2.28%.

</details>

## Common pitfalls
<!-- bite: 0a1cf82e-3f23-43fc-b238-7c36eb1cf0b5 -->

1. **Blaming operators for common-cause variation.** Only a change to the system reduces it.
2. **Forgetting the second tail.** With two specification limits, add both tails.
3. **Mixing up defects and defectives.** A door panel with 3 scratches and 1 dent has 4 defects but is 1 defective unit. Defectives are binomial; defects are Poisson.
4. **Using the binomial when $p$ changes from item to item.** The model needs a constant $p$ and independent items.

## Check your understanding
<!-- bite: bf21f1bd-e4ef-4886-83de-fd478b8b865b -->

Try each one before you open the answer.

1. <!-- q: mcq id="dc02d18d-5af3-49fb-aba7-745727edf116" -->
   A worn cutting tool makes diameters drift. What kind of cause is it?

   - [ ] A common cause
   - [x] A special (assignable) cause
   - [ ] A chance cause
   - [ ] Not a cause of variation

   <details><summary>Answer</summary>

   It is identifiable and removable, so it is a special cause.

   </details>

2. <!-- q: exact id="fb0da81c-2424-41bd-ba15-6a2a8c7e7b6c" answer="0.0455" sigfigs="3" -->
   A centred normal process has its specification limits 2 standard deviations either side of the mean. What fraction is out of specification?

   <details><summary>Answer</summary>

   $2\Phi(-2) = 2 \times 0.02275 = 0.0455$.

   </details>

3. <!-- q: exact id="602906b8-4b2b-4884-87ae-b12ac11cb197" answer="0.8171" sigfigs="3" -->
   A process is 2% defective. What is the probability that a sample of 10 has no defectives?

   <details><summary>Answer</summary>

   $0.98^{10} = 0.8171$.

   </details>

4. <!-- q: mcq id="422c092a-3708-4d7c-856c-c40a044c0294" -->
   Which distribution models the number of flaws on a sheet of glass?

   - [ ] Normal
   - [ ] Binomial
   - [x] Poisson
   - [ ] Uniform

   <details><summary>Answer</summary>

   Counts of defects on a unit are Poisson.

   </details>

5. <!-- q: open id="2147ad7a-1fd1-498d-b2b7-efed72cd8d8f" -->
   Explain why reducing common-cause variation is said to be management's job.

   <details><summary>Answer</summary>

   Common causes are built into the system: the machines, materials, methods and environment that management chooses. An operator cannot change them, so only management, by changing the system, can reduce that variation.

   </details>

## Before moving on
<!-- bite: 071fd1cc-eb2f-46fd-a54b-b47807e8ee7d -->

You can tell common from special causes and use the normal, binomial and Poisson models to predict how much output is bad. **Next:** [[statistical-quality-control/03-statistical-process-control|03 — Statistical Process Control]].

## Related
<!-- bite: 1589555b-ed13-40c5-bfe7-4bf541f497a0 -->

- [[mathematics/05-probability-statistics/04-random-variables-and-distributions/01-distributions|Distributions]]: the normal, binomial and Poisson distributions in full.
- [[statistical-quality-control/index|Statistical Quality Control]]

## About this lesson
<!-- bite: eca980e8-6468-4774-9d4c-44e110c2ec20 -->

**Level:** Intermediate. **Covers:** common and special causes, the normal model and the fraction out of specification, the binomial model for defectives and the Poisson model for defects. **Sources:** the SSG 432 lecture notes on variation, D. C. Montgomery's *Introduction to Statistical Quality Control*, and the course's 2021/22 paper (types of variation).
