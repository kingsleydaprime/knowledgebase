---
id: 629d86ec-1492-457e-9173-60d6964afd6b
---

# Analysis of Variance

**One-way analysis of variance (ANOVA) tests whether several group means are all equal by comparing the spread between the group means with the spread within the groups.**

## Before you start
<!-- bite: 4edc17bc-44ef-425c-83c7-93f923575c52 -->

You should have worked through [[mathematics/05-probability-statistics/05-inference-and-estimation/02-regression-analysis|Regression Analysis]] (sums of squares) and [[mathematics/05-probability-statistics/05-inference-and-estimation/01a-sampling-distributions-by-hand|Sampling Distributions by Hand]] (the F distribution).

After this lesson you will be able to:

1. state the hypotheses and assumptions of one-way ANOVA;
2. split the total sum of squares into between-group and within-group parts, by definition or with the shortcut formulas;
3. build an ANOVA table and compute $F$;
4. compare $F$ with the table value and state a conclusion.

## What ANOVA compares
<!-- bite: 12a6266a-c250-4566-a420-4cf7668c2be0 -->

Three processes, four fertilisers, five suppliers: do their means really differ, or is it noise? Testing every pair with a $t$-test inflates the chance of a false alarm.

$k$ groups, $n_j$ observations in group $j$, $N$ in total, group means $\bar x_j$ and grand mean $\bar x$. $H_0$: $\mu_1 = \cdots = \mu_k$; $H_1$: not all equal. Assume independent normal samples with a common variance.

- $\text{SSB} = \sum_j n_j(\bar x_j - \bar x)^2$: between groups, $k - 1$ degrees of freedom.
- $\text{SSW} = \sum_j\sum_i(x_{ij} - \bar x_j)^2$: within groups, $N - k$ degrees of freedom.
- $\text{SST} = \text{SSB} + \text{SSW}$, $N - 1$ degrees of freedom.

## Think of it like this
<!-- bite: 9a6e410d-a5ee-44af-9e6e-539d3014aa68 -->

Think of three classes sitting the same test. If the class averages differ by a few marks but the marks inside each class run from 20 to 90, the gap between classes is lost in the noise. If each class's marks are tightly bunched and the averages are far apart, the classes really differ. ANOVA's $F$ ratio is the spread between classes divided by the spread within them.

Where it stops matching: a large $F$ tells you that some means differ, not which ones; that needs a follow-up comparison.

## The ANOVA table
<!-- bite: 9758aadc-163b-4ccb-b85c-282a1ef2ba81 -->

| Source | SS | df | Mean square | $F$ |
| :--- | :--- | :--- | :--- | :--- |
| Between | SSB | $k - 1$ | MSB = SSB/($k - 1$) | MSB/MSW |
| Within | SSW | $N - k$ | MSW = SSW/($N - k$) | |
| Total | SST | $N - 1$ | | |

If $H_0$ is true, $F$ follows $F(k - 1, N - k)$, so reject $H_0$ when $F > F_\alpha(k - 1, N - k)$. Large $F$ means the group means differ by more than the within-group noise explains.

## Worked example 1: three fertilisers
<!-- bite: acfa3bdc-bc24-46a7-aabe-47780f148803 -->

**Formula.** SSB, SSW and $F$ as above.

**What we know:** crop yields: A: 20, 22, 21, 23; B: 25, 27, 26, 26; C: 22, 23, 24, 23. **What we want:** test equal means at 5%.

**Put in the values.**

- Means 21.5, 26, 23; grand mean 23.5.
- SSB $= 4[(-2)^2 + 2.5^2 + (-0.5)^2] = 4(4 + 6.25 + 0.25) = \mathbf{42}$, df 2.
- SSW: A $2.25 + 0.25 + 0.25 + 2.25 = 5$; B $1 + 1 + 0 + 0 = 2$; C $1 + 0 + 1 + 0 = 2$; total $\mathbf 9$, df 9.
- $F = (42/2)/(9/9) = \mathbf{21}$, far above $F_{0.05}(2, 9) = 4.26$: **reject $H_0$**; the fertilisers differ.

## Worked example 2: the shortcut formulas
<!-- bite: 387047dc-9898-427f-904a-3050d45211e9 -->

**Formula.** With group totals $T_j$ and grand total $T$: correction $\text{CF} = T^2/N$; $\text{SST} = \sum x^2 - \text{CF}$; $\text{SSB} = \sum T_j^2/n_j - \text{CF}$; $\text{SSW} = \text{SST} - \text{SSB}$.

**What we know:** the fertiliser data. **What we want:** the same sums of squares without computing deviations.

**Put in the values.**

- Totals 86, 104, 92; $T = 282$; $\text{CF} = 282^2/12 = 6627$.
- $\sum x^2 = 6678$, so SST $= \mathbf{51}$.
- SSB $= (86^2 + 104^2 + 92^2)/4 - 6627 = 6669 - 6627 = \mathbf{42}$; SSW $= 51 - 42 = \mathbf 9$ ✓.

## Worked example 3: tensile strength
<!-- bite: b099bf60-f2df-4c69-8315-5c36bf991261 -->

**Formula.** As in worked example 1.

**What we know:** tensile strengths from three processes: P1: 2, 5, 10, 11; P2: 7, 11, 14, 16; P3: 3, 8, 9, 12. **What we want:** test equal means at 5%.

**Put in the values.**

- Means 7, 12, 8; grand mean 9.
- SSB $= 4(4 + 9 + 1) = \mathbf{56}$, df 2; MSB $= 28$.
- SSW $= 54 + 46 + 42 = \mathbf{142}$, df 9; MSW $= 15.78$.
- $F = 28/15.78 = \mathbf{1.77} < 4.26$: **do not reject $H_0$**. The means look different, but the processes are so variable that the difference could be chance.

## Seeing worked examples 1 to 3
<!-- bite: 214e6aa6-c569-4a7a-8e9b-7ceebdcda89b -->

![Two dot plots of three groups each, with red bars at the group means and a dashed grand mean. Left, the fertilisers: tight groups with well-separated means, F = 21. Right, tensile strength: widely spread groups whose means differ by less than their spread, F = 1.77.](../../images/geg413-anova-groups.svg)

![The F(2, 9) pdf with its 5% tail beyond 4.26 shaded. The tensile F = 1.77 lies well inside the acceptance region; the fertiliser F = 21 is off the right edge.](../../images/geg413-anova-f.svg)

## Your turn: three small groups
<!-- bite: a342d339-8ab3-4e4b-8371-ac5ae00a8bde -->

Groups: 4, 5, 6; 6, 7, 8; 8, 9, 10. Build the ANOVA table and test at 5% ($F_{0.05}(2, 6) = 5.14$).

<details><summary>Check</summary>

Means 5, 7, 9; grand mean 7. SSB $= 3(4 + 0 + 4) = 24$ (df 2, MSB 12). SSW $= 2 + 2 + 2 = 6$ (df 6, MSW 1). $F = 12 > 5.14$: reject $H_0$.

</details>

## Common pitfalls
<!-- bite: 18046c0c-0887-4df2-a162-64d3c9d221e8 -->

1. **Forgetting the $n_j$** in SSB.
2. **Using $N - 1$ instead of $N - k$** for the within degrees of freedom.
3. **Concluding which groups differ** from $F$ alone. ANOVA only says "not all equal".
4. **Running many pairwise $t$-tests**, which inflates the overall Type I error.

## Check your understanding
<!-- bite: 73129a2e-8bb9-4c3e-9242-a47b274e0f9f -->

Try each one before you open the answer.

1. <!-- q: exact id="11cd51c0-aa05-4f23-b7ae-92bf1b3e5ab1" answer="21" sigfigs="2" -->
   What is $F$ for the fertiliser data?

   <details><summary>Answer</summary>

   $(42/2)/(9/9) = 21$.

   </details>

2. <!-- q: exact id="eedcaa4d-5911-4c18-a248-b1f669c8c20d" answer="142" sigfigs="3" -->
   What is SSW for the tensile-strength data?

   <details><summary>Answer</summary>

   $54 + 46 + 42 = 142$.

   </details>

3. <!-- q: mcq id="32623e17-088d-475a-bbb6-d1364f4592a9" -->
   With 3 groups of 4 observations, the degrees of freedom of $F$ are:

   - [ ] (3, 12)
   - [x] (2, 9)
   - [ ] (2, 11)
   - [ ] (3, 9)

   <details><summary>Answer</summary>

   $k - 1 = 2$ and $N - k = 12 - 3 = 9$.

   </details>

4. <!-- q: open id="9597e74a-8b9c-49c8-be06-e04690275d6c" -->
   The tensile means 7, 12 and 8 look different. Why does ANOVA not reject equal means?

   <details><summary>Answer</summary>

   The within-group spread is large (MSW 15.78), so the between-group spread (MSB 28) is under twice the noise; $F = 1.77$ is well below the 5% point 4.26.

   </details>

## Before moving on
<!-- bite: 95521c66-5359-48a6-a5e2-463862bb20c9 -->

You can run and interpret a one-way ANOVA by hand. **Next:** [[mathematics/05-probability-statistics/06-stochastic-processes/01-markov-chains|Stochastic Processes]].

## Related
<!-- bite: bdab5773-6769-4b3d-894f-1f7492f375e2 -->

- [[mathematics/05-probability-statistics/05-inference-and-estimation/01a-sampling-distributions-by-hand|Sampling Distributions by Hand]]: the F distribution and its table
- [[mathematics/05-probability-statistics/geg-413-question-bank|GEG 413 question bank]]: the ANOVA question from the past papers
- [[mathematics/05-probability-statistics/index|Probability and Statistics map]]

## About this lesson
<!-- bite: d9f6201e-732d-452f-a0aa-209c045c42cc -->

**Level:** Intermediate. **Covers:** one-way ANOVA hypotheses and assumptions, SSB, SSW and SST by definition and by shortcut, the ANOVA table and the F test. **Sources:** the GEG 413 course outline and past papers on analysis of variance.
