---
id: 135297c6-b8bb-4d69-81f3-1913b24c9658
---

# Input Analysis 1: Garbage In, Garbage Out, and the Four Steps

**Input analysis is choosing the right distribution for each random input of a model, such as inter-arrival times, service times and breakdown times.**

## Before you start
<!-- bite: 11546713-63ed-4a53-b9fa-730ba68c5e28 -->

You should have read [[systems-simulation/28-model-building-2|28 — Model Building 2]].

After this lesson you will be able to:

1. explain garbage in, garbage out with examples of how inputs go wrong;
2. list the four steps of input analysis;
3. use a histogram, a stem-and-leaf diagram and a scatter diagram to look at data.

## What input analysis is
<!-- bite: 08a42c26-9ab4-48a0-bd7a-da27e6ba6c14 -->

[[systems-simulation/28-model-building-2|Lesson 28]] listed a case's assumptions. But what happens when the random inputs are wrong? Your flow chart can be perfect and your model can run without errors, but if the inputs are wrong, the outputs are wrong. This is **garbage in, garbage out (GIGO)**.

Two of the six questions on the 2025/26 paper come straight from input analysis, so this lesson and the next three are worth care. This one gives the method. [[systems-simulation/30-input-analysis-2|Lesson 30]] chooses the distribution, [[systems-simulation/31-input-analysis-3|lesson 31]] handles awkward data, and [[systems-simulation/32-collecting-and-preparing-data|lesson 32]] covers collecting and cleaning it.

## Think of it like this
<!-- bite: 9d228c56-6cb3-45b6-9351-bfbac1ae448d -->

Think of a cake baked from a misread recipe that says grams where it meant ounces. The oven, the mixing and the timing can all be perfect, and the cake is still ruined, because the recipe was the input. Nobody blames the oven.

Input analysis is proofreading the recipe before anyone bakes: look at the real numbers first, choose a shape that fits them, and only then build the model around it. **Where the analogy stops working.** A cake recipe is either right or wrong, while an input distribution is a judgement that a goodness‑of‑fit test can only support, never prove — step 4 of this lesson exists for exactly that reason.

## Terms used in input analysis
<!-- bite: 894e25ab-80d9-4404-83a5-969eef40a9c6 -->

1. **GIGO:** This is garbage in, garbage out: wrong inputs giving wrong outputs however well the model is built.
2. **Goodness of fit:** This is how well a chosen distribution matches the data, checked by a test such as chi‑square or Kolmogorov‑Smirnov.
3. **Histogram:** This is bars showing how many values fall in each range, whose shape suggests a distribution.
4. **Stem:** This is the leading digits of a value in a stem‑and‑leaf diagram, such as the tens digit.
5. **Leaf:** This is usually the last digit of a value, kept beside its stem so every number survives.
6. **Scatter diagram:** This is one variable plotted against another, to show whether they move together.

## How inputs go wrong
<!-- bite: be6b8cb8-0cc2-4e1a-b795-2a6fb04523df -->

1. **Wrong shape.** Assume constant gaps between arrivals when they are really exponential, and you may never see a line form, because constant gaps never bunch up.
2. **Wrong pattern over time.** Assume one arrival rate all day when it actually changes, and the lunchtime rush disappears from the model.
3. **Wrong rate.** Get the distribution right but the rate wrong, and the whole system is sized wrongly: too few tellers, or too many.

## The four steps
<!-- bite: 23c7f57d-600b-40e9-8c15-76243704b90c -->

1. **Collect data** on the real process. Know what data you need before you start: understand the process (arrival, service, departure) and draw it as a flow chart first.
2. **Choose the distribution** that describes the data, such as Normal(30, 8).
3. **Estimate its parameters:** mean, standard deviation, minimum, maximum, as the distribution needs.
4. **Test the fit** with a goodness-of-fit test, such as chi-square or Kolmogorov-Smirnov (the same tests as [[systems-simulation/21-testing-random-numbers-1|lesson 21]] and [[systems-simulation/22-testing-random-numbers-2|lesson 22]], now comparing data with a fitted distribution).

The attitude: choose a reasonable distribution, then test that it isn't ridiculous. If you think the data is normal, it should fall roughly on a straight line on a normal probability plot, and pass a goodness-of-fit test for normality.

## Look at the data first
<!-- bite: f19fd28f-50ed-4423-a008-22f509ab9dfa -->

Three pictures, each answering a different question.

1. **Histogram:** bars showing how many values fall in each range. Its shape suggests the distribution: a tall bar on the left with a long tail to the right looks exponential; a symmetric hump looks normal; a flat top looks uniform. With enough data it converges to the true shape.
2. **Stem-and-leaf diagram:** a sideways histogram that keeps every number. Each value splits into a **stem** (the leading digits, such as the tens) and a **leaf** (usually the last digit).
3. **Scatter diagram:** plots one variable against another, to show whether they are related. This matters for correlated data ([[systems-simulation/31-input-analysis-3|lesson 31]]).

## Worked example 1: reading a histogram shape first
<!-- bite: 0cf2d7bc-0158-4872-8d04-e3b764c6884f -->

**Formula.** No fitting yet: shape first. Tall bar on the left with a long right tail suggests exponential; a symmetric hump suggests normal; a flat top suggests uniform.

**Knowns:** three histograms from the lesson's picture below. **Want:** a first distribution guess for each, before any test $=?$

## Seeing worked example 1
<!-- bite: 8f400734-2be4-4826-bf1a-6d4ab0072338 -->

Here are the three shapes the histogram most often suggests.

![Three histogram shapes side by side: an exponential shape, tall on the left with a long tail to the right; a normal shape, a symmetric hump; and a uniform shape, roughly flat across its range.](images/ss-histogram-shapes.svg)

## Seeing the shape matching
<!-- bite: fffd6082-8fa8-4041-aa82-4fc6f77389bc -->

![Reading a histogram shape into a first distribution guess: a tall bar on the left with a long tail to the right suggests exponential, a symmetric hump suggests normal, and a flat top suggests uniform, before any fitting or goodness-of-fit test.](images/ss-27-shape-read.svg)

## Worked example 2: reading a stem-and-leaf diagram
<!-- bite: 439728bf-2023-4cc9-8be4-92f5baa10c98 -->

**Formula.** Split each value into stem (tens) and leaf (units): value $=$ stem $\times 10 +$ leaf.

**Knowns:** service times $23$, $27$, $31$, $34$, $34$, $38$, $42$, $45$, $51$ minutes. **Want:** the stem‑and‑leaf diagram and each stem's count $=?$

## Worked example 2 continued: reading a stem-and-leaf diagram
<!-- bite: e808ebb1-3e28-4ec1-a6d1-98c98e1882fa -->

These are service times in minutes: 23, 27, 31, 34, 34, 38, 42, 45, 51.

| Stem (tens) | Leaves (units) |
| --- | --- |
| 2 | 3 7 |
| 3 | 1 4 4 8 |
| 4 | 2 5 |
| 5 | 1 |

Read the stem 3 row as 31, 34, 34 and 38. Turned on its side, the leaves make the bars of a histogram, and you can still read back every original value.

## Seeing worked example 2
<!-- bite: 20ec1375-211c-408c-9870-a04699972d0c -->

![A stem-and-leaf diagram of service times 23, 27, 31, 34, 34, 38, 42, 45 and 51 minutes: stem 2 has leaves 3 and 7, stem 3 has leaves 1, 4, 4 and 8, stem 4 has leaves 2 and 5, and stem 5 has leaf 1, keeping every original value.](images/ss-27-stemleaf.svg)

## Worked example 3: a scatter that warns of correlation
<!-- bite: ba403e31-13c8-4165-97ad-260dea7d19bd -->

**Formula.** Plot one variable against the other and read the trend before modelling either alone.

**Knowns:** four periods with (arrival rate per hour, mean service minutes) equal to $(10, 5)$, $(20, 7)$, $(30, 9)$, $(40, 12)$. **Want:** the relationship and its modelling consequence $=?$

## Worked example 3 continued: service climbs with arrivals
<!-- bite: 5220d355-c46c-4f79-bd2e-280f7252a3be -->

**Put in the values:** every doubling of the arrival rate comes with longer service — $5$, $7$, $9$, then $12$ minutes — a clear upward trend. The two inputs are **correlated**: busy periods bring longer jobs as well as more of them. Modelling service from its overall average alone would understate peak queues, the pile‑up [[systems-simulation/31-input-analysis-3|lesson 31]] returns to.

## Seeing worked example 3
<!-- bite: 8e8df513-c13e-4800-91de-ee374d8d77de -->

![A scatter diagram of service time against arrival rate for four periods: at rates 10, 20, 30 and 40 the service times are 5, 7, 9 and 12 minutes, rising together, so the two inputs are correlated and must not be modelled as independent.](images/ss-27-scatter.svg)

## Worked example 4: same mean gap, opposite queues
<!-- bite: a54362ab-e8c1-4e11-a5c6-235a714256fe -->

**Formula.** Mean gap alone does not settle queueing; the pattern of gaps does. Compare constant gaps of $10$ minutes with gaps $2$, $18$, $3$, $17$ minutes: both average $(10 \times 4)/4$ and $(2 + 18 + 3 + 17)/4 = 10$ minutes.

**Knowns:** $40$ minutes, a server taking longer than $2$ minutes per customer. **Want:** where queues form under each pattern $=?$

## Worked example 4 continued: bunching is the whole story
<!-- bite: 7b473a0c-ca55-4197-9644-5e6796c4b73e -->

**Put in the values:** constant arrivals at $0$, $10$, $20$, $30$, $40$ never bunch, so a customer arriving just after a departure finds the server free. Bunched arrivals at $0$, $2$, $20$, $23$, $40$ put two customers within $2$ and $3$ minutes of each other, and the second of each pair queues. Same mean, different system — wrong‑shape input, GIGO in action.

## Seeing worked example 4
<!-- bite: 70f6ae4b-9081-4800-b58d-a2474a4bd980 -->

![Two arrival patterns with the same mean gap of 10 minutes over 40 minutes: constant gaps put arrivals exactly every 10 minutes and never bunch, while exponential-style gaps of 2, 18, 3 and 17 minutes bunch arrivals at minutes 2 and 23, where queues form.](images/ss-27-garbage-gaps.svg)

## Common pitfalls
<!-- bite: 83a0a67b-33b1-449b-9025-60323a32b28d -->

1. **Choosing a distribution before looking.** Plot the data first.
2. **Skipping the goodness-of-fit test.** A histogram suggests; the test checks.
3. **Collecting data without a flow chart.** You end up missing the stage you most needed.
4. **Reading shape as proof.** A hump suggests normal and a tail suggests exponential; step 4's goodness‑of‑fit test is what checks the suggestion.
5. **Averaging away the pattern.** Two inputs with the same mean can queue oppositely (worked example 4); report the gaps, not just their mean.
6. **Ignoring a rising scatter.** Correlated inputs modelled independently lose the peak pile‑up (worked example 3), biasing every queue estimate down.

The histogram suggests a shape. Next lesson gives the full list of distributions to choose from, and the questions that point you to the right one.

## Limits: pictures suggest, tests check, samples mislead
<!-- bite: e2dafd59-bebc-44fb-abf3-4bffdd69157d -->

- **A histogram shape is a guess with good instincts.** Small samples fake humps and tails, which is why fitting waits for the test in step 4.
- **Stem‑and‑leaf keeps values, not volume.** It shines on tens of numbers and drowns on thousands, where the histogram takes over.
- **Correlation seen is not correlation modelled.** Worked example 3's rising scatter warns you; [[systems-simulation/31-input-analysis-3|lesson 31]]–[[systems-simulation/32-collecting-and-preparing-data|lesson 32]] deal with fitting the joint behaviour.

## Check your understanding
<!-- bite: beb48a4e-5660-4e88-9b8d-2f0568f8b32b -->

Try each one before you open the answer.

1. <!-- q: mcq id="0adda004" -->
   A model of a restaurant assumes the same arrival rate all evening, but customers actually pour in between 7 and 8 pm. What will the model get wrong?

   - [ ] Nothing, if the average rate is right
   - [x] It will smooth away the peak, so it underestimates the queues and waits at the busy time
   - [ ] It will overestimate every queue
   - [ ] It will crash

   <details><summary>Answer</summary>

   It hides the rush. With one average rate, the 7 to 8 pm crowd is spread over the evening, so the model shows shorter queues than customers really face. That's garbage in, garbage out.

   </details>

2. <!-- q: gap id="18d35926" answers="collect data|collect the data|data collection;choose the distribution|determine the distribution|choose a distribution;estimate the parameters|estimate parameters|parameter estimation;test the fit|goodness-of-fit test|test the suitability" -->
   The four steps of input analysis are: ___, ___, ___ and ___.

   <details><summary>Answer</summary>

   Collect data, choose the distribution, estimate its parameters, and test the fit with a goodness-of-fit test.

   </details>

3. <!-- q: exact id="74af8ab5" answer="5" -->
   Inspection times in seconds are 61, 64, 70, 72, 72, 75, 79, 83 and 90. In a stem-and-leaf diagram with the tens as stems, how many leaves are on stem 7?

   <details><summary>Answer</summary>

   5: the values 70, 72, 72, 75 and 79 are all in the seventies, so stem 7 has the leaves 0 2 2 5 9.

   </details>

4. <!-- q: mcq id="4607b5c8" -->
   A histogram of times between machine breakdowns has its tallest bar near zero and a long tail to the right. Which distribution does it suggest?

   - [ ] Normal
   - [ ] Uniform
   - [x] Exponential
   - [ ] Triangular

   <details><summary>Answer</summary>

   Exponential: most gaps are short, a few are very long.

   </details>

5. <!-- q: open id="fb472800" -->
   Why should you draw a scatter diagram of service time against arrival rate before modelling them separately?

   <details><summary>Answer</summary>

   To see whether they are related. If busy periods also bring longer service times, the two are correlated, and modelling them as independent would make the model underestimate queues ([[systems-simulation/31-input-analysis-3|lesson 31]]).

   </details>

## Check your understanding: worked problems
<!-- bite: 72f7b91b-9508-4857-979d-30fe1e230b7f -->

Plot, split and average from the data given, on each calculable one.

1. <!-- q: exact id="249a741a" answer="4" -->
   Inspection times in seconds are $62$, $65$, $71$, $74$, $77$, $79$, $83$. In a stem‑and‑leaf diagram with tens as stems, how many leaves are on stem $7$?

   <details><summary>Answer</summary>

   The seventies are $71$, $74$, $77$, $79$: stem $7$ has leaves $1$, $4$, $7$, $9$, a count of $\mathbf{4}$.

   </details>

2. <!-- q: exact id="813dc9c1" answer="21" -->
   Four service times in minutes are $12$, $18$, $24$, $30$. What is their mean, the first parameter any fitted distribution needs?

   <details><summary>Answer</summary>

   Formula: mean $= (12 + 18 + 24 + 30)/4 = 84/4 = \mathbf{21}$ minutes.

   </details>

3. <!-- q: mcq id="7ca056a5" -->
   Checkout times at a kiosk, plotted as a histogram, spread almost evenly from $1$ to $9$ minutes with no hump and no tail. Which distribution does the shape suggest first?

   - [ ] Exponential
   - [ ] Normal
   - [x] Uniform
   - [ ] Poisson

   <details><summary>Answer</summary>

   Uniform: a flat top over a bounded range is its signature. The goodness‑of‑fit test in step 4 would then check the suggestion.

   </details>

4. <!-- q: open id="b1d044be" -->
   Periods give (arrival rate, mean service) pairs $(10, 4)$, $(20, 6)$, $(30, 11)$, $(40, 15)$. What should the modeller conclude before fitting separate distributions, and why?

   <details><summary>Answer</summary>

   Service climbs steadily as arrivals climb, so the two inputs are correlated — busy periods bring longer jobs too and the effects pile up. Fitting independent distributions would lose that pile‑up and understate peak queues; the scatter diagram has warned you before any fitting began (worked example 3's lesson).

   </details>

## Before moving on
<!-- bite: bfa24b7d-b8f2-432e-b072-73e783792f91 -->

You can explain GIGO, list the four steps and look at data three ways. **Next:** [[systems-simulation/30-input-analysis-2|30 — Input Analysis 2]]: choosing a distribution.

## Related
<!-- bite: 61145f6a-a41a-435d-b952-13e05bc79819 -->

- Previous: [[systems-simulation/28-model-building-2|28 — Model Building 2]] — collecting data well, on the production control case.
- [[systems-simulation/index|Systems simulation map]]
- [[data-analysis/index|Data Analysis]]: exploring data before modelling it.

## About this lesson
<!-- bite: 67a7de99-c309-46da-a245-81e427549ce8 -->

**Level:** Beginner. **Covers:** garbage in, garbage out, how inputs go wrong, the four steps of input analysis, and the histogram, stem-and-leaf and scatter diagrams.

**Where it sits:** part 1 of 3 on input analysis.

**Source:** the author's own SSG 517 study notes, section 6. The stem-and-leaf data is added for this lesson; the histograms come from `scripts/diagrams/systems_simulation.py`.

Brought to standard on 2026-12-14: a question opening line, an everyday-picture bite and a numbered terms list; four worked examples (reading histogram shapes, the stem‑and‑leaf service times, a rising scatter warning of correlation, and constant against bunched gaps at the same mean) each pictured from `scripts/diagrams/systems_simulation.py`; pitfalls extended from three to six, a limits bite, a Previous link in Related, and a worked-problems quiz taking the lesson from 5 to 9 questions.
