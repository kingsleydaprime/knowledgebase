---
id: 16a4237f-983f-409d-9c3b-408572484c77
---

# Genetic Algorithms by Hand: Decoding, Fitness and One Generation

**Running a genetic algorithm by hand means doing each step on paper: decoding each chromosome, scoring it, selecting parents, crossing them and mutating the children.**

## Before you start
<!-- bite: f87b12c0-89c7-4fa6-bf87-de912124538e -->

You should have read [[artificial-intelligence/03-heuristic-search/11-genetic-algorithms|11 — Genetic Algorithms]]: the parts of a genetic algorithm and one generation of the "maximise $x^2$" example.

After this lesson you will be able to:

1. decode a binary chromosome onto any range, one variable or several, and read a decimal-coded chromosome;
2. turn objective values into fitness for maximising and for minimising, and select parents with a roulette wheel;
3. apply one-point crossover, mutation and elitism by hand, and keep track of the best so far.

## What running a genetic algorithm by hand is
<!-- bite: aba42585-44af-45b2-b186-b7177210ec86 -->

Can you run a genetic algorithm with only a pencil? Yes, and exams ask you to.

By hand you run one generation, maybe two, and write every number down in a table. That table is the answer the exam wants.

The work is always the same five steps, in this order:

1. **Decode:** turn each chromosome's bits into the real values of the variables.
2. **Score:** put those values into the objective, then turn the objective into fitness.
3. **Select:** spin the roulette wheel to pick the parents.
4. **Cross over:** swap the tails of two parents to make two children.
5. **Mutate:** flip the odd bit in a child, and keep the best so far.

Before step 1, though, a few things are fixed for the whole run.

## The parameters you fix first
<!-- bite: b5b443ca-505f-40cc-923d-8ef54dbfdfb9 -->

Before generation 0, a genetic algorithm (GA) fixes:

1. **Population size**, usually kept constant, and the **number of generations**.
2. **Encoding:** binary, decimal (real) or ordinal; and how many bits per variable.
3. **Crossover probability** $P_c$, often 0.6 to 0.9, and the crossover type (one-point or two-point).
4. **Mutation probability** $P_m$, small: 0.01 to 0.2.
5. **Selection method:** roulette wheel, elitism, or both.
6. **Stopping rule:** a number of generations, or no improvement for a while.

## Decoding a binary string onto a range
<!-- bite: 0121a9b9-5984-4843-ae4e-4a9d532ea990 -->

A string of $n$ bits can hold whole numbers from $0$ to $2^n - 1$. To use it for a variable with bounds $L \le x \le U$, stretch that range onto $[L, U]$:

$$x = L + (U - L)\,\frac{d}{2^n - 1}$$

where $d$ is the decimal value of the string (the rightmost bit is worth $2^0$). All 0s gives $L$; all 1s gives $U$. Always add $L$ **after** the division.

## Worked example 1: decoding one variable
<!-- bite: 96d18f5a-e742-486b-8d4f-003a6f26f6ba -->

**Formula.** $x = L + (U - L)\,d/(2^n - 1)$.

**What we know:** the 5-bit string $10011$, with $1 \le x \le 7$. **What we want:** $x$.

**Put in the values:** $d = 16 + 2 + 1 = 19$ and $2^5 - 1 = 31$, so $x = 1 + 6 \times 19/31 = \mathbf{4.677}$.

![Worked example 1: the 5-bit string 10011 is 19 out of a largest value of 31, so it sits 19/31 of the way from 1 to 7, at x = 4.677.](images/hs-ga11a-we1-decode.svg)

## Worked example 2: a two-variable chromosome
<!-- bite: 6380d292-4831-4dd4-baba-4803de599f9c -->

**Formula.** Split the chromosome into one string per variable, decode each with its own bounds, then evaluate.

**What we know:** the chromosome $1010\,|\,0110$, four bits per variable, with $0 \le x_1 \le 3$ and $-2 \le x_2 \le 2$; maximise $f = x_1^2 - x_2 + 3$. **What we want:** $x_1$, $x_2$ and $f$.

**Put in the values:** $1010 = 10$, so $x_1 = 0 + 3 \times 10/15 = \mathbf{2.0}$. $0110 = 6$, so $x_2 = -2 + 4 \times 6/15 = \mathbf{-0.4}$. Then $f = 4 + 0.4 + 3 = \mathbf{7.4}$.

A **decimal-coded** chromosome skips the decoding: $2507\,|\,1164$ simply means $x_1 = 25.07$ and $x_2 = 11.64$. If a value falls outside its bounds, repair it to the nearest bound.

## Fitness for maximising and minimising
<!-- bite: a7d4102d-11f6-4899-ae53-f6fdf64f972d -->

1. **Maximising:** fitness $F = f(x)$, as long as every $f$ is positive.
2. **Minimising:** smaller $f$ must give bigger fitness, so use $F = \dfrac{1}{1 + f}$, or $F = K - f$ with $K$ larger than every $f$.
3. **Negative values:** roulette selection needs positive fitness, so add a constant to shift them all above 0.

## Worked example 3: the roulette wheel
<!-- bite: b87b429d-f382-49ca-9a54-e326849f65e3 -->

**Formula.** Cumulative fitness $\text{Cum}(p) = \text{Cum}(p - 1) + F_p$. For a random $R$ between 0 and 1, pick the chromosome whose range contains $R \times \text{Cum(total)}$.

**What we know:** four chromosomes with fitness $7.4$, $3.0$, $5.6$ and $4.0$, and the random numbers $0.45$, $0.83$, $0.12$, $0.61$. **What we want:** the four parents chosen.

**Put in the values:** the cumulative totals are $7.4$, $10.4$, $16.0$, $20.0$. Then $0.45 \times 20 = 9.0$ lands in C2's range ($7.4$ to $10.4$); $16.6$ lands in **C4**; $2.4$ in **C1**; $12.2$ in **C3**. Parents: **C2, C4, C1, C3**.

C1 has the widest slice (37%), so it is the most likely pick, but chance still decides: here each chromosome was picked once.

## Seeing worked example 3
<!-- bite: 6e7fa81e-9d88-48c2-8451-0a0a09cc926b -->

![Worked example 3: a roulette wheel with slices 7.4, 3.0, 5.6 and 4.0 out of 20; the pointer at 0.45 of the wheel (9.0) lands in chromosome 2, the one at 0.83 (16.6) in chromosome 4.](images/hs-ga11a-we3-roulette.svg)

## Worked example 4: fitness when minimising
<!-- bite: 8467d449-eb78-4d55-85b6-f624f2403d73 -->

**Formula.** $F = \dfrac{1}{1 + f}$, then the selection probability is $F / \sum F$.

**What we know:** three chromosomes with objective values $f = 12$, $5$ and $20$, to be **minimised**. **What we want:** their fitness and selection probabilities.

**Put in the values:** $F = 1/13 = 0.0769$, $1/6 = 0.1667$ and $1/21 = 0.0476$, which sum to $0.2912$. The probabilities are $\mathbf{0.264}$, $\mathbf{0.572}$ and $\mathbf{0.164}$.

The chromosome with the smallest $f$ (5) now has the biggest slice, more than half the wheel, as it should.

## Crossover, mutation and elitism
<!-- bite: c5b881b9-e743-4dc1-8c40-df47e69fa1e8 -->

1. **Crossover:** pick two parents. Draw $R$; if $R \le P_c$, choose a cut point and swap the tails (one-point), or swap a middle piece (two-point). If $R > P_c$, the children are copies of the parents.
2. **Mutation:** for each child, draw $R$; if $R \le P_m$, flip the chosen bit ($0 \leftrightarrow 1$). In a decimal-coded GA, change the chosen digit and repair to the bounds.
3. **Elitism:** copy the best chromosome or two unchanged into the next generation, so the best answer is never lost.
4. **Best so far:** after each generation, compare its best with the best ever found, and keep the better one. Report that at the end.

## Worked example 5: one crossover and one mutation
<!-- bite: 23bf418c-ab37-4dcc-a321-826237c98110 -->

**Formula.** One-point crossover at position $k$: child 1 = parent 1's first $k$ bits + parent 2's tail; child 2 = the other way round.

**What we know:** parents $10110010$ and $01101100$, $P_c = 0.8$, crossover draw $R = 0.35$, cut after bit 3. Then $P_m = 0.1$; child 1's mutation draw is $0.07$, at bit 6. **What we want:** the two children after crossover, and child 1 after mutation.

**Put in the values:** $0.35 \le 0.8$, so cross. Child 1 $= 101 + 01100 = \mathbf{10101100}$; child 2 $= 011 + 10010 = \mathbf{01110010}$. Then $0.07 \le 0.1$, so bit 6 of child 1 flips from 1 to 0: $\mathbf{10101000}$.

## Seeing worked example 5
<!-- bite: 6818ed7f-c342-4da9-bcad-8d2d753b2522 -->

![Worked example 5: parents 10110010 and 01101100 are cut after bit 3 and swap tails, giving 10101100 and 01110010; mutation then flips bit 6 of the first child, giving 10101000.](images/hs-ga11a-we5-crossover.svg)

## Your turn: decode a gene
<!-- bite: c802c7a3-8022-40de-b7f9-fd713cd0544c -->

Decode the 5-bit string $01101$ for a variable with $2 \le x \le 5$.

<details><summary>Check</summary>

$01101 = 8 + 4 + 1 = 13$, so $x = 2 + 3 \times 13/31 = 3.258$.

</details>

## Common pitfalls and limits
<!-- bite: 0d80cef1-94cb-4e28-b635-28ce500414e2 -->

1. **Adding $L$ before dividing.** $x = L + (U - L)d/(2^n - 1)$, not $(L + (U - L)d)/(2^n - 1)$.
2. **Dividing by $2^n$ instead of $2^n - 1$.** Then all 1s would never reach $U$.
3. **Using $f$ as fitness when minimising.** The worst answer would get the biggest slice. Use $1/(1 + f)$ or $K - f$.
4. **Picking the same parent twice.** If two draws point at the same chromosome, draw again.
5. **Losing the best answer.** Without elitism or a best-so-far record, a good chromosome can vanish in one generation.
6. **Expecting the true optimum.** A GA is a metaheuristic; check its answer against what you know, such as a corner of the bounds.

## Check your understanding
<!-- bite: 3889399d-3b41-457e-980b-37fec092850f -->

Try each one before you open the answer.

1. <!-- q: exact id="b6e1d4a8-3c2f-4b70-9e15-8d7a2c9f0b34" answer="1" -->
   A 3-bit string $111$ codes a variable with $-1 \le x \le 1$. What is $x$?

   <details><summary>Answer</summary>

   $1$. All 1s always decodes to the upper bound: $-1 + 2 \times 7/7 = 1$.

   </details>

2. <!-- q: exact id="2f9c7a31-5e8b-4d16-a0c4-6b3e8d1f7a92" answer="5" -->
   A 4-bit string $0101$ codes a variable with $0 \le x \le 15$. What is $x$?

   <details><summary>Answer</summary>

   $5$: $0101 = 5$ and $15 \times 5/15 = 5$. With $U - L = 2^n - 1$, the decoded value is just the integer.

   </details>

3. <!-- q: mcq id="7d4b2e9f-1a6c-4f38-b2d5-9e0a3c7f8b16" -->
   You are minimising. Which fitness gives the best chromosome the biggest slice of the roulette wheel?

   - [ ] $F = f$
   - [x] $F = 1/(1 + f)$
   - [ ] $F = f^2$
   - [ ] $F = -f$ with no shift

   <details><summary>Answer</summary>

   $F = 1/(1 + f)$: the smaller $f$, the bigger $F$, and it stays positive. $F = -f$ can be negative, which the roulette wheel can't use.

   </details>

4. <!-- q: mcq id="c3a8f5d2-9b1e-4e67-8f40-2d6c9a1b5e73" -->
   With $P_c = 0.7$, a pair of parents draws $R = 0.82$. What happens?

   - [ ] They are crossed at a random point
   - [x] The children are copies of the parents
   - [ ] Both children are mutated
   - [ ] The parents are discarded

   <details><summary>Answer</summary>

   The children are copies, because $0.82 > 0.7$. Crossover happens only when $R \le P_c$.

   </details>

5. <!-- q: open id="e8f2b6c4-4d9a-4a31-b7e3-1c5f8a2d9e60" -->
   What does elitism protect against, and what is its risk?

   <details><summary>Answer</summary>

   It stops the best chromosome being lost through unlucky selection, crossover or mutation, so the best score never falls. Its risk is that the elite copies can take over the population and reduce variety, so the GA settles too early.

   </details>

## Before moving on
<!-- bite: 4cbc80e0-104a-4219-a3e3-d81d732d3c66 -->

You can decode chromosomes, score them for maximising or minimising, spin the roulette wheel, and cross and mutate by hand. That's the end of section 03. **Next:** [[artificial-intelligence/04-adversarial-search/01-games-as-search|Games as Search]] starts section 04, adversarial search: what changes when there's an opponent trying to make you lose, and the minimax and alpha-beta algorithms.

## Related
<!-- bite: 0fcf9400-f8a6-4f87-8fa0-4cc1cffdf759 -->

- Previous: [[artificial-intelligence/03-heuristic-search/11-genetic-algorithms|11 — Genetic Algorithms]].
- [[bio-inspired-computing/07-particle-swarm-optimisation|Particle Swarm Optimisation]] and [[bio-inspired-computing/08-teaching-learning-based-optimisation|Teaching-Learning-Based Optimisation]]: two more population searches.

## About this lesson
<!-- bite: 8a7a9f84-5f83-4d80-aad7-6290ba086b4a -->

**Level:** Intermediate. **Covers:** GA parameters, decoding binary and decimal chromosomes, fitness for maximising and minimising, roulette-wheel selection, crossover, mutation, elitism and the best-so-far record.

**Where it sits:** lesson 12 of section 03 (heuristic search), the last of the section, after [[artificial-intelligence/03-heuristic-search/11-genetic-algorithms|11]].

**Source:** the author's SSG 438 study notes on genetic algorithms (the decoding formula, parameters and roulette-wheel procedure). The worked examples use fresh numbers. Every number is asserted in `scripts/diagrams/bio_inspired_ssg438.py`, which also draws the pictures.
