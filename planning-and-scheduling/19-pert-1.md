---
id: 31db10f2-18f3-44b0-910d-70b8875b3917
---

# PERT 1: The Three-Point Estimate

**PERT (Program Evaluation and Review Technique) gives each activity three time estimates — optimistic, most likely and pessimistic — and turns them into an expected time and a spread.**

## Before you start
<!-- bite: 4a0fa0eb-ae7e-4846-a71c-bf607be3144e -->

You should have read [[planning-and-scheduling/18-critical-path-method-5|18 — Critical Path Method 5]]. You need the idea of an average; standard deviation is explained here.

After this lesson you will be able to:

1. say what PERT adds to CPM and where it came from;
2. define the optimistic, most likely and pessimistic times;
3. compute an activity's expected time, standard deviation and variance;
4. sketch the beta distribution with a, m and b marked.

## What PERT is
<!-- bite: 39012799-84e8-441a-9a7a-74f2026eea1b -->

Ask the builder "how long to erect the fence?" and honestly you get three answers — best case, likely case, bad case. What do you do with all three?

CPM gave every fence activity one number. "Erect fence: 3 days." But ask the builder honestly and you get something like: "If everything goes well, 2 days. Most likely 3. If it rains or the wood is warped, could be 7." One number throws that away.

PERT keeps it. It was built by the US Navy in 1958 for the Polaris missile programme, a project so new that nobody could give one confident duration for anything. It gives each activity three times, works out an average and a spread from them, and then (next lesson) answers the question CPM can't: what is the chance we finish by a given date?

## Think of it like this
<!-- bite: e49770b9-560c-43ea-a7cd-c86856b0a09d -->

Think of asking a driver how long the trip to Lagos will take. A confident driver with one number says "four hours" — and is often wrong. An honest driver says: "Three and a half if the road is clear, four most likely, six if we hit traffic or rain." Three numbers, and the middle one is not the whole story: the bad case is much further from the likely case than the good case is, so the trip is more likely to run long than short.

PERT is that honest answer made into arithmetic: three estimates per activity, a weighted average that counts the likely case most, and a spread that says how much to trust the average.

**Where the analogy stops working.** A driver's traffic guess is experience; PERT's three numbers are still estimates people choose, and the formulas assume a particular curve shape (the beta distribution) behind them. The arithmetic is exact; the honesty of the inputs is not.

## Terms used in the three-point estimate
<!-- bite: e683ebed-1c53-46b0-9362-387963fcb4a0 -->

1. **Optimistic time ($a$)**: This is how long an activity takes if things go well — the smallest of the three estimates.
2. **Most likely time ($m$)**: This is the best single estimate, the middle value, counted four times in the expected-time average.
3. **Pessimistic time ($b$)**: This is how long an activity takes if things go badly but not disastrously — the largest estimate.
4. **Expected time ($t_e$)**: This is the weighted average $(a + 4m + b)/6$. The weights $1, 4, 1$ add to $6$.
5. **Standard deviation ($\sigma$) and variance ($V$)**: These measure the spread. PERT takes the whole range $a$ to $b$ as six standard deviations, so $\sigma = (b - a)/6$ and $V = \sigma^2$.

## The three estimates
<!-- bite: 8cb7debc-a3b0-4ee7-b73d-0bf3215806bc -->

Asked every year, for 5 to 8 marks, usually with "include a diagram".

1. **Optimistic time (a)**: This is how long the activity takes if things go well. For erecting the fence: 2 days.
2. **Most likely time (m)**: This is the best single estimate, the time it takes most often. For the fence: 3 days.
3. **Pessimistic time (b)**: This is how long it takes if things go badly (but not a disaster). For the fence: 7 days.

## The beta distribution
<!-- bite: 31a2bd05-ca9d-41b5-8b3f-a42187dea56f -->

PERT assumes an activity's duration follows a **beta distribution**: a curve that starts at a, peaks over m, and ends at b. It is usually **skewed**, because things can go much more wrong than they can go right. The fence can't be built in less than 2 days, but it can easily take 7.

![A skewed beta curve on a time axis from 1 to 8 days for erecting the fence: it starts at a = 2, peaks above m = 3, and tails off to b = 7; a dashed line marks the expected time 3.5, slightly right of the peak](images/ps-beta.svg)

To draw it in the exam: a time axis, a hump with a on the far left, b on the far right, m under the peak, and the expected time marked just to the right of m when the curve leans right.

## The expected time
<!-- bite: 722e5b86-45d5-4511-8e35-5a7b938b01d9 -->

**The expected time is a weighted average of the three estimates: the most likely time counts four times, the other two once each, and you divide by the total weight of six.**

$$t_e = \frac{a + 4m + b}{6}$$

For the fence: $t_e = (2 + 4 \times 3 + 7)/6 = 21/6 =$ **3.5 days**. It is more than $m$, because b is far out to the right and pulls the average with it. That's the skew showing up in the number.

## The spread: standard deviation and variance
<!-- bite: a818e1f1-623c-4a20-9077-9d98a3123a04 -->

**PERT treats the whole range from a to b as six standard deviations**, so one standard deviation is a sixth of the range.

$$\sigma = \frac{b - a}{6}, \qquad V = \sigma^2 = \left(\frac{b - a}{6}\right)^2$$

Here σ (sigma) is the **standard deviation**, a measure of how spread out the likely durations are, and V is the **variance**, its square.

For the fence: σ = (7 − 2) / 6 = 0.833 days and V = 0.694. A bigger variance means the expected time is less reliable: the activity might come in far from 3.5. An activity with a = m = b has variance 0; it is certain.

## Seeing the spread on the curve
<!-- bite: 3954685c-9f64-4b24-88df-3a38d104aea1 -->

![A skewed beta curve on a time axis from 1 to 8 days for erecting the fence: it starts at a = 2, peaks above m = 3, and tails off to b = 7; a dashed line marks the expected time 3.5, slightly right of the peak](images/ps-beta.svg)

The spread is the distance from $a$ to $b$ along that axis: $7 - 2 = 5$ days, treated as six standard deviations. The long right tail is why $b$ pulls the expected time away from the peak — and why the variance is not zero.

## Reading the columns: a warning
<!-- bite: 5fde3abf-20d7-472a-9023-f10f92dce472 -->

Papers label the three columns differently. Some write a, m, b; others o, m, p; the 2024/25 e-library question labels them a, b, C. Assignment 2 even gives them in the order a, b, m.

Remember this one: whatever the labels, **the smallest number is optimistic, the middle is most likely and the largest is pessimistic**. If the headings confuse you, sort each row by size, and say in your answer that you did.

Each activity now has a mean and a variance. Next lesson adds them up along the critical path and turns them into a probability of finishing on time.

## Worked example 1: erecting the fence, formula first
<!-- bite: 487bdbb1-0fcd-42e8-aadb-8944a9be59e7 -->

**Formula.** $t_e = \dfrac{a + 4m + b}{6}$, then $\sigma = \dfrac{b - a}{6}$ and $V = \sigma^2$.

**Knowns:** $a = 2$, $m = 3$, $b = 7$ days.

**Want:** $t_e = ?$, $\sigma = ?$, $V = ?$

| Quantity | Working | Value |
|---|---|---|
| $t_e$ | $(2 + 4 \times 3 + 7)/6 = 21/6$ | $\mathbf{3.5}$ days |
| $\sigma$ | $(7 - 2)/6 = 5/6$ | $\mathbf{0.833}$ days |
| $V$ | $(5/6)^2 = 25/36$ | $\mathbf{0.694}$ |

Meaning: erecting the fence is expected to take three and a half days, half a day more than its most likely time, because the bad case ($7$) sits much further right than the good case ($2$). The picture above is this activity's curve.

## Worked example 2: a symmetric activity
<!-- bite: 681eda59-7a68-4dcd-8fe5-49f35cb7657e -->

**Formula.** The same two formulas — symmetry should simplify them, and checking that it does is the point of this case.

**Knowns:** $a = 3$, $m = 5$, $b = 7$ days. The good and bad cases are equally far from the likely case.

**Want:** $t_e = ?$, $\sigma = ?$, $V = ?$

## Worked example 2 continued: expected time lands on m
<!-- bite: 8b72c51e-6ece-49c4-8648-b14cadba80a1 -->

| Quantity | Working | Value |
|---|---|---|
| $t_e$ | $(3 + 4 \times 5 + 7)/6 = 30/6$ | $\mathbf{5}$ days |
| $\sigma$ | $(7 - 3)/6 = 4/6$ | $\mathbf{0.667}$ days |
| $V$ | $(4/6)^2 = 16/36$ | $\mathbf{0.444}$ |

![A symmetric beta curve on a time axis from 2 to 8 days: it starts at a = 3, peaks above m = 5, and ends at b = 7, with the expected time t_e = 5 marked by an orange dashed line exactly at the peak, since both tails are equally long](images/ps-beta-symmetric.svg)

Here $t_e = m = 5$: with equal tails the skew pulls nothing, and the expected time sits under the peak. Compare worked example 1, where the long bad tail pulled $t_e$ right of $m$.

## Worked example 3: a certain activity
<!-- bite: d23bd169-b2a2-49dd-8f56-c44cd6edb767 -->

**Formula.** The same formulas, with all three estimates equal.

**Knowns:** $a = m = b = 6$ days — a supplier delivers a prefabricated panel in exactly six days, in good weather and bad.

**Want:** $t_e = ?$ and $V = ?$

| Quantity | Working | Value |
|---|---|---|
| $t_e$ | $(6 + 4 \times 6 + 6)/6 = 36/6$ | $\mathbf{6}$ days |
| $\sigma$ | $(6 - 6)/6$ | $\mathbf{0}$ |
| $V$ | $0^2$ | $\mathbf{0}$ |

Meaning: a certain activity behaves exactly like CPM's single fixed duration. Zero variance here is not a rounding — it says there is genuinely nothing to be uncertain about, which is rare and worth noticing when a table gives it.

## Worked example 4: columns in the wrong order
<!-- bite: 19dac077-e930-4ed0-8fa9-72adaf30038e -->

**The rule in words.** Sort each row by size first — smallest is optimistic, middle is most likely, largest is pessimistic — whatever the headings say, and say that you did.

**Knowns:** a table headed $a, b, m$ gives one row as $7, 12, 8$ weeks.

**Want:** $t_e = ?$ and $V = ?$

Sorted: $a = 7$, $m = 8$, $b = 12$. Then $t_e = (7 + 4 \times 8 + 12)/6 = 51/6 = \mathbf{8.5}$ **weeks**, $\sigma = (12 - 7)/6 = 5/6 \approx 0.833$, and $V = (5/6)^2 \approx \mathbf{0.694}$. Taking the headings at face value — treating $12$ as most likely — would give $t_e = (7 + 48 + 8)/6 = 10.5$, a different answer from the same row. The sort is not housekeeping; it changes the result.

## Common pitfalls
<!-- bite: 38d0fe68-f69c-4db8-b86d-7c9442f54e6c -->

1. **Dividing by 3 instead of 6.** The weights are 1, 4 and 1, which add to 6.
2. **Forgetting to square for the variance.** σ = (b − a)/6; V is its square.
3. **Drawing a symmetric bell.** PERT's beta is usually skewed right, with $t_e$ to the right of m.
4. **Trusting the column labels.** Sort by size.
5. **Using the range $b - a$ as the expected-time input.** $t_e$ needs all three numbers weighted; the range alone gives only the spread, never the mean.
6. **Reading $t_e$ as the most likely time.** They differ exactly when the tails are unequal (worked examples 1 and 2); $m$ is the peak, $t_e$ is the weighted average.

## Limits: three estimates are still estimates
<!-- bite: aa8f020b-003c-45e1-b48e-e3fb0164ab85 -->

- **The beta shape and the six-sigma range are assumptions.** PERT *treats* $a$ to $b$ as six standard deviations and the duration as beta-distributed. If the real uncertainty is wider or shaped differently, $t_e$ and $V$ inherit the error.
- **Pessimistic excludes disasters.** $b$ is "things go badly", not "the site floods". A true catastrophe sits outside the three numbers entirely.
- **The skew is a judgement call.** Worked examples 1 and 2 differ only in where $b$ sits, yet $t_e$ moves half a day. Whoever picks $b$ steers the answer.

## Check your understanding
<!-- bite: 54d294df-b3c2-4853-9c19-3531ff70c2e3 -->

Try each one before you open the answer.

1. <!-- q: exact id="6d3f1a92" answer="6" -->
   An activity has a = 2, m = 5 and b = 14 days. What is its expected time?

   <details><summary>Answer</summary>

   6 days: (2 + 20 + 14) / 6 = 36 / 6.

   </details>

2. <!-- q: exact id="b0e94c28" answer="4" -->
   An activity has a = 2, m = 5 and b = 14 days. What is its variance?

   <details><summary>Answer</summary>

   4: σ = (14 − 2) / 6 = 2, and V = 2² = 4.

   </details>

3. <!-- q: exact id="3a8c6e15" answer="5.5" -->
   A table's columns read "a, b, m" and one row says 4, 9, 5 (weeks). What is the expected time?

   <details><summary>Answer</summary>

   5.5 weeks. Sorted by size: optimistic 4, most likely 5, pessimistic 9. $t_e = (4 + 20 + 9)/6 = 33/6 = 5.5$.

   </details>

4. <!-- q: mcq id="f27b5d03" -->
   An activity has a = 3, m = 4, b = 11. Where does its expected time sit?

   - [ ] Exactly at m
   - [ ] To the left of m
   - [x] To the right of m, because b is far from m
   - [ ] Exactly halfway between a and b

   <details><summary>Answer</summary>

   To the right: $t_e = (3 + 16 + 11)/6 = 5$, above $m = 4$, because the long tail towards b pulls the average up.

   </details>

5. <!-- q: sketch id="9e1c4a7b" -->
   Sketch the PERT duration curve for an activity with a = 2, m = 3 and b = 7 days, marking a, m, b and the expected time.

   <details><summary>Answer</summary>

   ![A skewed beta curve on a time axis from 1 to 8 days for erecting the fence: it starts at a = 2, peaks above m = 3, and tails off to b = 7; a dashed line marks the expected time 3.5, slightly right of the peak](images/ps-beta.svg)

   What to check:
   - a time axis, with the curve starting at 2 and ending at 7;
   - the peak above 3;
   - a long tail on the right, so the curve is skewed;
   - the expected time 3.5 marked just right of the peak.

   </details>

## Check your understanding: worked problems
<!-- bite: 68ad1225-fbf9-4403-923b-2c575a0d73bf -->

Work each one out on paper first, then type your answer.

1. <!-- q: exact id="ed4bf12b" answer="7.5" -->
   An activity has a = 4, m = 7 and b = 13 days. What is its expected time?

   <details><summary>Answer</summary>

   **7.5 days**: $t_e = (4 + 4 \times 7 + 13)/6 = 45/6 = 7.5$.

   </details>

2. <!-- q: exact id="40339d2a" answer="2.25" sigfigs="3" -->
   An activity has a = 1, m = 4 and b = 10 days. What is its variance?

   <details><summary>Answer</summary>

   **2.25**: $\sigma = (10 - 1)/6 = 1.5$, so $V = 1.5^2 = 2.25$. The most likely time is not used in the variance at all.

   </details>

## Before moving on
<!-- bite: 46a17663-c59f-478e-b7ed-93d9546cf417 -->

You can compute $t_e$, $\sigma$ and $V$ and draw the beta curve. **Next:** [[planning-and-scheduling/20-pert-2|20 — PERT 2: The Chance of Finishing on Time]].

## Related
<!-- bite: 505f8453-aacd-44fc-a5a1-ebddf647a8b7 -->

- Previous: [[planning-and-scheduling/18-critical-path-method-5|18 — Critical Path Method 5]] — the one-number durations this lesson replaces with three.
- [[planning-and-scheduling/index|Planning and scheduling map]]

## About this lesson
<!-- bite: 995cf275-61fd-4abd-a643-83a61703d41b -->

**Level:** Intermediate. **Covers:** why PERT exists, the three estimates, the beta distribution, expected time, standard deviation and variance, and reading mislabelled columns, through four formula-first cases (skewed, symmetric, certain, mislabelled).

**Where it sits:** in part 5 (PERT). Part 1 of 4 on PERT.

**Source:** the author's own SSG 513 study notes, section 5. The fence's three estimates are added for this lesson. The curve comes from `scripts/diagrams/planning_scheduling.py`. Brought to standard on 2026-12-13: an everyday picture, a terms list, a Seeing bite beside the spread formula, four asserted worked examples (one with a new symmetric-beta picture), pitfalls extended from four to six, a limits section, and a worked-problems set. Existing quiz ids are unchanged.
