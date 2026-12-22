---
id: f0130e72-4ea4-43ba-85f1-8220f1a0a983
---

# Acceptance Sampling

**Acceptance sampling inspects a random sample from a lot and accepts or rejects the whole lot on the result.**

## Before you start
<!-- bite: fa8ead6d-30c6-4cd7-b6ba-16041e1288cd -->

You should have read [[statistical-quality-control/02-modelling-process-quality|02 — Modelling Process Quality]]: this lesson uses the binomial distribution throughout.

After this lesson you will be able to:

1. describe single, double, multiple and sequential sampling plans;
2. compute and read the OC curve, the producer's risk at the AQL and the consumer's risk at the LTPD;
3. compute the average outgoing quality and its limit;
4. weigh the advantages and limits of acceptance sampling against SPC.

## What acceptance sampling is
<!-- bite: ade052f9-e15b-48e3-889e-db8d253363a8 -->

A lorry delivers 1,000 bearings. Checking all of them is slow, and if the test destroys the bearing, impossible. How do you decide whether to take the delivery? With a **sampling plan**. A **single sampling plan** $(n, c)$ takes $n$ items from a lot of $N$ and accepts if the number of defectives $d \le c$, the **acceptance number**.

Other plans:

1. **Double sampling:** a second sample only when the first is inconclusive.
2. **Multiple** (more stages) and **sequential** sampling (one item at a time until a decision is clear).
3. **Standard tables:** MIL-STD-105E (now ISO 2859, ANSI Z1.4) give plans by lot size and AQL.

## Think of it like this
<!-- bite: c880d08b-0fde-4b2a-862d-be1c069a37fd -->

Think of buying oranges by the basket at the market. You cannot taste every orange, so you try a few from the basket. If they are all sweet you buy it; if two or three are sour you walk on. Sometimes unlucky picks make you reject a good basket (the seller's loss), and sometimes lucky picks hide a bad one (your loss). Those are the producer's and the consumer's risks.

Where it stops matching: at the market you choose which oranges to taste, but a sampling plan must pick them at random, or the sample stops telling the truth about the lot.

## The OC curve
<!-- bite: b5eb35d1-484a-4832-ba02-a8a139efff42 -->

The **operating characteristic (OC) curve** plots the probability of accepting a lot, $P_a$, against the lot's fraction defective $p$. For a single plan, $d$ is binomial, so $P_a(p) = \sum_{d=0}^{c}\binom{n}{d}p^d(1-p)^{n-d}$.

Two points on it describe the plan:

1. The **acceptable quality level (AQL)**: a quality the producer considers good. The chance of **rejecting** such a lot is the **producer's risk**, $\alpha = 1 - P_a(\text{AQL})$.
2. The **lot tolerance percent defective (LTPD)**: a quality the consumer considers bad. The chance of **accepting** such a lot is the **consumer's risk**, $\beta = P_a(\text{LTPD})$.

An ideal plan would accept every lot better than the target and reject every worse one; a real OC curve slopes. Larger samples make it steeper.

## Worked example 1: the chance of acceptance
<!-- bite: 8068e49e-ca45-4dc9-8cd4-87e8925e49c8 -->

**Formula.** $P_a = P(d \le c)$ with $d$ binomial.

**What we know:** plan $n = 50$, $c = 1$; a lot is 2% defective. **What we want:** $P_a$.

**Put in the values:** $P(0) = 0.98^{50} = 0.3642$ and $P(1) = 50 \times 0.02 \times 0.98^{49} = 0.3716$. $P_a = \mathbf{0.7358}$: a 2% lot is accepted about three times in four.

## Worked example 2: the two risks
<!-- bite: 8f9b0598-47f1-4f1d-a02f-d66dcd48affa -->

**Formula.** $\alpha = 1 - P_a(\text{AQL})$; $\beta = P_a(\text{LTPD})$.

**What we know:** the same plan; AQL = 1%, LTPD = 8%. **What we want:** $\alpha$ and $\beta$.

**Put in the values:** $P_a(0.01) = 0.99^{50} + 50(0.01)(0.99^{49}) = 0.9106$, so $\alpha = \mathbf{0.089}$: about 9% of good lots are wrongly rejected. $P_a(0.08) = 0.0827$, so $\beta = \mathbf{0.083}$: about 8% of bad lots get through. At 5%, $P_a = 0.279$.

## Seeing worked examples 1 and 2
<!-- bite: 4d4f4fea-23be-4a68-a67a-818bf25f9437 -->

![Worked examples 1 and 2: the OC curve of the plan n = 50, c = 1, falling from 1 at p = 0. A lot 1 percent defective (the AQL) is accepted with probability 0.911; 2 percent, 0.736; 8 percent (the LTPD), only 0.083.](images/sqc-07-oc.svg)

## Average outgoing quality
<!-- bite: 1bcfb818-f85f-4fa3-876a-a762559d8964 -->

With **rectifying inspection**, every rejected lot is inspected 100% and its defectives replaced. Then the outgoing lots are a mix of accepted lots (still holding some defectives) and screened lots (holding none). The **average outgoing quality** is

$$\text{AOQ} = \frac{P_a\,p\,(N - n)}{N} \approx P_a\,p$$

At low $p$ almost all lots pass, so AOQ ≈ $p$; at high $p$ most lots are screened, so AOQ falls. Its maximum over all $p$ is the **average outgoing quality limit (AOQL)**: the worst average quality the customer can receive.

## Worked example 3: AOQ and AOQL
<!-- bite: c992fe9f-62ec-4e24-a695-f4beb3345d08 -->

**Formula.** $\text{AOQ} = P_a\,p\,(N - n)/N$.

**What we know:** lots of $N = 1000$, plan $n = 50$, $c = 1$, rejected lots screened. **What we want:** the AOQ at $p = 0.02$, and the AOQL.

**Put in the values:** $\text{AOQ} = 0.7358 \times 0.02 \times 950/1000 = \mathbf{0.0140}$: 1.40% outgoing. Evaluating AOQ over all $p$, it peaks at about $p = 0.032$ with $\text{AOQL} \approx \mathbf{0.0159}$: whatever comes in, outgoing quality averages no worse than about 1.6%.

## Seeing worked example 3
<!-- bite: c658d1cd-b9a1-4010-a11d-5a71f7af554e -->

![Worked example 3: the AOQ curve for the plan n = 50, c = 1 with lots of 1000. It rises from zero, passes 0.0140 at p = 0.02, peaks at the AOQL of about 0.0159 near p = 0.032, then falls as more lots are screened.](images/sqc-07-aoq.svg)

## Worked example 4: a double sampling plan
<!-- bite: 35ec3e58-4167-4b01-bd5d-ed6c22708191 -->

**Formula.** $P_a = P(d_1 = 0) + P(d_1 = 1)P(d_2 \le 1) + P(d_1 = 2)P(d_2 = 0)$ for the plan below.

**What we know:** take $n_1 = 30$: accept if $d_1 = 0$, reject if $d_1 \ge 3$; otherwise take $n_2 = 30$ more and accept if $d_1 + d_2 \le 2$. The lot is 3% defective. **What we want:** $P_a$ and the average number inspected.

**Put in the values:** with $n = 30$, $p = 0.03$: $P(0) = 0.4010$, $P(1) = 0.3721$, $P(2) = 0.1669$, $P(\le 1) = 0.7731$. $P_a = 0.4010 + 0.3721 \times 0.7731 + 0.1669 \times 0.4010 = \mathbf{0.7556}$. A second sample is needed with probability $0.3721 + 0.1669 = 0.539$, so the average sample number is $30 + 30 \times 0.539 = \mathbf{46.2}$, fewer than a single plan of similar strength.

## Seeing worked example 4
<!-- bite: b33efcc4-b31f-4cdd-a177-c80e0055bebb -->

![Worked example 4: a decision diagram. Sample 30 and count d1: accept on 0, reject on 3 or more; on 1 or 2, sample 30 more and accept if d1 plus d2 is 2 or fewer, reject otherwise.](images/sqc-07-double.svg)

## Advantages and limits
<!-- bite: e0c493a9-0c12-42b2-8cec-302f9d36db6b -->

**Advantages:** cheaper and less handling than 100% inspection; the only option for destructive tests; fewer inspection errors from fatigue; rejecting whole lots puts pressure on suppliers to improve.

**Disadvantages:** the risk of wrong decisions ($\alpha$ and $\beta$); less information about the product; planning and documentation; and above all, **it does not improve the process**. It sorts lots after they are made. That is why it cannot replace SPC, and why Deming urged firms to stop depending on mass inspection: quality has to be built into the process.

## Your turn: zero-acceptance plan
<!-- bite: bb05d0b3-e2fe-4f03-bf8c-6f675da04028 -->

A plan takes $n = 20$ and accepts only if $d = 0$. What is $P_a$ for a lot 5% defective?

<details><summary>Check</summary>

$P_a = 0.95^{20} = \mathbf{0.3585}$.

</details>

## Common pitfalls
<!-- bite: f029a35d-ee07-494e-ae59-cc7305089c9b -->

1. **Swapping the risks.** The producer's risk is rejecting a good lot; the consumer's risk is accepting a bad one.
2. **Reading AOQ as the quality of every lot.** It is a long-run average with rectifying inspection.
3. **Thinking a bigger lot needs a proportionally bigger sample.** The OC curve depends mainly on $n$ and $c$, not on $N$.
4. **Treating acceptance sampling as process control.** It judges lots; it does not stabilise the process.

## Check your understanding
<!-- bite: 158a7674-c2fe-4aba-96a7-209ad15f465c -->

Try each one before you open the answer.

1. <!-- q: mcq id="36284191-7379-4376-a2c8-aa0930481de7" -->
   The probability of rejecting a lot of acceptable quality is called the:

   - [x] Producer's risk
   - [ ] Consumer's risk
   - [ ] AOQL
   - [ ] LTPD

   <details><summary>Answer</summary>

   Rejecting a good lot hurts the producer.

   </details>

2. <!-- q: exact id="2e085e10-4549-475a-8688-c5898d659190" answer="0.9044" sigfigs="3" -->
   A plan takes $n = 10$ with $c = 0$. What is $P_a$ for a lot 1% defective?

   <details><summary>Answer</summary>

   $0.99^{10} = 0.9044$.

   </details>

3. <!-- q: mcq id="b40f9e53-ec8c-4a43-8ae7-4fde3cb5047a" -->
   A lot of 2,000 is sampled with $n = 100$, $c = 3$. The sample has 5 defectives. What happens?

   - [ ] Accept the lot
   - [x] Reject the lot
   - [ ] Take a second sample
   - [ ] Inspect only the 5 defectives

   <details><summary>Answer</summary>

   $5 > 3$, so the lot is rejected.

   </details>

4. <!-- q: mcq id="011cd4f3-10c2-4347-bb4a-515f835fe897" -->
   Why does the AOQ curve fall at high incoming fraction defective?

   - [ ] Inspectors work harder
   - [x] Most lots are rejected and screened 100%, so their defectives are removed
   - [ ] The sample size grows
   - [ ] The AQL changes

   <details><summary>Answer</summary>

   With rectifying inspection, bad lots are screened.

   </details>

5. <!-- q: open id="5faa066c-90b0-4215-b95f-a84786887ce1" -->
   Define acceptance sampling and explain why it cannot replace statistical process control.

   <details><summary>Answer</summary>

   Acceptance sampling inspects a random sample from a lot and accepts or rejects the whole lot from the result, using a plan such as $(n, c)$ with its OC curve, AQL, LTPD and risks. It only sorts lots after they are made and does nothing to find or remove the causes of defects, whereas SPC watches the process while it runs and prevents defects.

   </details>

## Before moving on
<!-- bite: 6bffa554-5f44-4e12-9875-37bb2da64afc -->

You can describe sampling plans, compute an OC curve, both risks, AOQ and AOQL, and explain the limits of sampling. **Next:** [[statistical-quality-control/09-process-improvement|09 — Process Improvement]].

## Related
<!-- bite: 0859fa55-d8b8-4e7f-8bf2-288825d7d7fa -->

- [[statistical-quality-control/02-modelling-process-quality|02 — Modelling Process Quality]]: the binomial model.
- [[statistical-quality-control/index|Statistical Quality Control]]

## About this lesson
<!-- bite: b4ccd6d9-c244-4fba-ae28-da52d999fbeb -->

**Level:** Intermediate. **Covers:** single, double, multiple and sequential plans, the OC curve, AQL and LTPD with producer's and consumer's risks, AOQ and AOQL, and the advantages and limits of acceptance sampling. **Sources:** the SSG 432 lecture notes on product control, D. C. Montgomery's *Introduction to Statistical Quality Control*, and the course's 2021/22 paper.
