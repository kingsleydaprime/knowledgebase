---
id: 08e54c2d-26a7-40b0-8313-828c3e861978
---

# Symbolic Maths

**Symbolic maths in MATLAB keeps letters in the algebra: formulas expand, differentiate and solve symbolically, with numbers substituted last.**

## Before you start
<!-- bite: 93d7b4b5-9a4d-41be-86f0-a0ad3d052b43 -->

You should have the external-applications lesson behind you: [[languages/11-matlab/06-connecting-to-external-applications|06 — Connecting to External Applications]], with its exact text round trips. You also need the polynomial products from [[languages/11-matlab/05-toolboxes|05 — Toolboxes]] — $(s+2)(s+3)$ expanded there by hand — because the same product-by-product expansion is the first symbolic move here, now with the letter $x$ carried through instead of substituted early.

After this lesson you will be able to:

1. Declare symbolic variables and build an expression, as labelled fragments.
2. Expand a product of two brackets by hand, collecting like terms one step at a time.
3. Differentiate and integrate a small polynomial term by term, and check by reversing.
4. Solve a quadratic by its factors, verify each root by substitution, and state the numeric-versus-symbolic honesty line.

Nothing here was run on the authoring machine: every `syms`, `expand`, `diff`, `int` and `solve` spelling is a labelled fragment, and every symbolic result below was computed by hand-traced pure-Python models — exact `Fraction` coefficient lists in `scripts/diagrams/matlab_course.py` — asserted there, and labelled "computed in Python, not MATLAB output" wherever it appears. No Python-computed result is presented as a MATLAB quote or screenshot, because none exists.

## What symbolic maths is
<!-- bite: 77e307d4-55c0-44cf-9002-9d8f5a6945ab -->

Up to now, every value was a number the moment it was typed: `2*3` was $6$ before anything else happened. But what if the $x$ in $x^2 + 3x + 2$ is not a number yet — not $2$, not $10$, just the letter? **Then the expression itself is the object.** Symbolic maths keeps the letter alive through the algebra: brackets come off to give an expanded formula, the formula is differentiated to give another formula, the two are set equal to zero and the letters that make it true are solved for — all exactly, with fractions like $\frac{3}{2}$ staying fractions, never rounded decimals. Numbers only enter at the end, when a value is substituted into a finished formula.

## Think of it like this
<!-- bite: 2089cfd9-a8dc-49d4-89f7-bca191ecaf0a -->

Think of a numeric calculation as cooking one dish: potatoes in, chips out. Symbolic maths is writing the recipe: "whatever potato weight goes in, this is what comes out." The recipe is one object you can keep, copy, and cook from many times — and this recipe multiplies out, reduces, and can be run backwards, all before anyone buys a potato.

**Where the analogy stops working.** Recipe steps are approximate; symbolic algebra is exact, and it argues back. A recipe cannot tell you that $2x + 3$ is the slope of $x^2 + 3x + 2$ at every point, or that the original vanishes exactly at $x = -1$ and $x = -2$ — and no substitution, however many potatoes you cook, proves the recipe right for the next weight. Exactness needs the letter kept, not sampled.

## Where we stopped
<!-- bite: 9d346c21-1d43-4206-be43-f182965c13a0 -->

The named snippet thread — the desktop tour, `build_table.m` and `double_row.m`, `stats2`, `analyse_table.m`, `curve_data.m`, with `toolbox_trace.m` and `share_table.m` after it — is carried by name in the `mtable/` scratch folder. This lesson adds its last named snippet, `symbolic_trace.m`, written-not-run: labelled symbolic fragments over one small polynomial, with expand, differentiate, integrate and solve all traced in exact fractions in the model. Still snippets by name, still no single growing application claimed — and with this lesson the subject's seven-lesson conversion is complete.

## Terms used in this lesson
<!-- bite: b28fb641-cb4b-4ac7-ba15-a6f958e01d3f -->

1. **Symbolic variable**: A letter, such as $x$, declared as a symbol rather than given a number. `syms x` is the fragment spelling. Until a value is substituted, expressions in $x$ stay formulas.
2. **Expression**: A formula built from symbols and numbers, such as $x^2 + 3x + 2$. In the model it is stored as a coefficient list, here $[2\ 3\ 1]$ from the constant term up: $2$, then $3x$, then $x^2$.
3. **Expand**: Removing brackets by multiplying every term by every term, then collecting like terms. $(x+1)(x+2)$ expanded is $x^2 + 3x + 2$ — computed in Python below, not MATLAB output.
4. **Substitute**: Replacing the symbol by a number in a finished formula. Substituting $x = 2$ into $x^2 + 3x + 2$ gives $4 + 6 + 2 = 12$ — one numeric answer from the symbolic recipe.

## Terms used in this lesson: calculus and roots
<!-- bite: 89d18d05-9b25-45fc-8f0d-2a41a4b5cbfd -->

5. **Differentiate**: Differentiate means find how the expression changes as $x$ changes, term by term: $x^2 + 3x + 2$ differentiates to $2x + 3$. The `diff` spelling is a fragment here.
6. **Integrate**: Integrate means reverse differentiation, term by term, costing one constant of integration — written $+ C$ in the formula, set to $0$ in the modelled trace. The `int` spelling is a fragment, and the constant is this lesson's stated convention.
7. **Root**: A value of $x$ that makes the expression equal $0$. The roots of $x^2 + 3x + 2$ are $-1$ and $-2$, each verified by substitution below.
8. **Factor**: The bracket form a polynomial came from, such as $(x+1)(x+2)$. Expanding goes product-to-sum; factoring reads the product back out — and the factors hand over the roots directly.

## Step 1: declare the letter, build the expression
<!-- bite: b64fe25d-252e-4c27-af8c-ea91d72a76ea -->

The fragment shape, written-not-run. Nothing numeric happens in these lines; that is the point:

```matlab
% symbolic_trace.m: letters first, numbers later (fragments, written-not-run)
syms x                 % fragment: declare x as a symbol
f = (x + 1)*(x + 2);   % a factored expression in the letter x
```

Read it as the recipe being written down. `syms x` is stated as a spelling for your machine — fragment, not a run — and `f` holds the product $(x+1)(x+2)$ as a formula. In the model, the same object is the coefficient list of its factors, $[1\ 1]$ and $[2\ 1]$, and every trace below multiplies, differentiates, integrates and evaluates those lists with exact fractions.

**Done when** you can say what `syms x` changes about $x$ (a symbol, not a number), and write $f$ in factored form from memory.

## Seeing the symbolic trace
<!-- bite: 6a3f5f59-8537-4f90-a530-e7d5c449cf8b -->

The trace, drawn from the model — a labelled-modelled diagram computed in `matlab_course.py` with exact rational coefficients, **not** MATLAB output and not a screenshot of any symbolic toolbox:

![Labelled modelled symbolic trace diagram computed in Python not MATLAB output: the product x plus 1 times x plus 2 expands to x squared plus 3x plus 2, differentiating gives 2x plus 3, solving the expansion by its factors gives roots minus 1 and minus 2 verified by substitution, and syms expand diff int and solve spellings are labelled fragments](images/mt-symbolic-trace.svg)

## Step 2: expand — four products, then collect like terms
<!-- bite: e0fa6ecf-7493-4766-bb83-604eb725c710 -->

The rule, before any values: in $(x+1)(x+2)$, every term of the first bracket multiplies every term of the second — four products — and then like terms are collected, one collection at a time. The spellings are fragments (`expand(f)` on your machine); the arithmetic is modelled and traced in full in Worked example 1.

**Done when** you can name the four products of $(x+1)(x+2)$ before collecting anything, and say what "collect" does to the two $x$ terms.

## Step 3: differentiate and integrate — term by term, and back again
<!-- bite: 9bbdd4d1-4068-49f7-a6b3-0e506517e7e1 -->

Two fragment spellings, `diff(f)` and `int(f)`, over one modelled expression $x^2 + 3x + 2$. Differentiation acts on each term independently: the power in $x^2$ comes down as a multiplier and the exponent drops by one, giving $2x$; the term $3x$ gives its coefficient $3$; the constant $2$ gives nothing and drops away. Integration reverses each term: $x^2$ comes from $\frac{x^3}{3}$, $3x$ from $\frac{3x^2}{2}$, and $2$ from $2x$ — each exponent rises by one and the old exponent-plus-one divides the coefficient. The modelled integral sets the constant $+ C$ to $0$, stated openly, so the trace can be checked by differentiating it straight back to the original — Worked example 1 does exactly that round trip.

**Done when** you can differentiate $x^2 + 3x + 2$ term by term aloud, and integrate it back with the constant noted.

## Step 4: solve by the factors, then substitute — the honesty line
<!-- bite: 5ae6a4e4-b52a-49ad-8242-b02beb0a7fbf -->

The fragment spelling is `solve(f)` — on your machine it should return the roots as formulas in exact form. Here the roots are read off the factors and verified by substitution: $(x+1)(x+2) = 0$ when $x + 1 = 0$, that is $x = -1$, or when $x + 2 = 0$, that is $x = -2$. Substitution is the numeric door back in, and it is also the honesty line of this whole subject, stated once plainly: **a symbolic result computed in Python is labelled computed in Python, never dressed as MATLAB output.** The model evaluates $x^2 + 3x + 2$ at $x = 2$ as $12$ and at $x = 10$ as $132$ with exact fractions — those are Python evaluations of a Python model, and the `subs`-style spelling on your machine is a fragment for it to confirm.

**Done when** you can read both roots off the factors, verify one root by substitution arithmetic, and state why no line in this lesson is presented as observed MATLAB output.

## Worked example 1: expand, differentiate, integrate, solve — one polynomial, every move
<!-- bite: 3e31a448-bf83-4378-898b-f093f039f0c5 -->

**Expand** $(x+1)(x+2)$. The four products, one at a time: $x \times x = x^2$; then $x \times 2 = 2x$; then $1 \times x = x$; then $1 \times 2 = 2$. Together, then collected:

- $(x+1)(x+2) = x^2 + 2x + x + 2$ — the four products together.
- $= x^2 + 3x + 2$ — collect $2x + x = 3x$.

**Differentiate** $x^2 + 3x + 2$, term by term: $x^2$ gives $2x$ (coefficient $1 \times 2$, exponent $2 - 1 = 1$); $3x$ gives $3$; $2$ gives $0$ and is dropped. **Result:** $2x + 3$.

## Worked example 1: integrate back, then solve and verify
<!-- bite: f1df6cf0-1412-47a9-bafc-30c8489d66a3 -->

The same polynomial, run backwards and then solved. **Integrate back**, term by term with the constant set to $0$ as stated: $x^2$ comes from $\frac{1}{3}x^3$ (exponent $2 + 1 = 3$, coefficient $1 \div 3$); $3x$ comes from $\frac{3}{2}x^2$ (exponent $1 + 1 = 2$, coefficient $3 \div 2$); $2$ comes from $2x$. **Result:** $\frac{1}{3}x^3 + \frac{3}{2}x^2 + 2x$. Check by differentiating it back: $\frac{1}{3}x^3$ gives $x^2$; $\frac{3}{2}x^2$ gives $3x$; $2x$ gives $2$ — the original, exactly. All of this was computed in Python with `Fraction` coefficients $[2\ 3\ 1]$ and asserted there, not MATLAB output.

**Solve** $x^2 + 3x + 2 = 0$ by the factors: $x + 1 = 0$ gives $x = -1$; $x + 2 = 0$ gives $x = -2$. Verify $x = -1$: $(-1)^2 = 1$, then $3 \times (-1) = -3$, then $1 - 3 = -2$, then $-2 + 2 = 0$. Verify $x = -2$: $(-2)^2 = 4$, then $3 \times (-2) = -6$, then $4 - 6 = -2$, then $-2 + 2 = 0$.

**Answer:** expanded $x^2 + 3x + 2$; derivative $2x + 3$; integral $\frac{1}{3}x^3 + \frac{3}{2}x^2 + 2x$ (constant $0$); roots $-1$ and $-2$, both verified.

## Worked example 2: a negative constant — expand and solve $(x-1)(x+4)$
<!-- bite: f4e7ffac-6b01-48d8-a216-e4343e4ba98e -->

The four products: $x \times x = x^2$; then $x \times 4 = 4x$; then $-1 \times x = -x$; then $-1 \times 4 = -4$. Together, then collected:

- $(x-1)(x+4) = x^2 + 4x - x - 4$ — the four products together.
- $= x^2 + 3x - 4$ — collect $4x - x = 3x$.

**Differentiate**, term by term: $x^2$ gives $2x$; $3x$ gives $3$; $-4$ gives $0$. **Result:** $2x + 3$ — the same derivative as Worked example 1, because the two polynomials differ only in their constants, and constants differentiate away.

**Solve** by the factors: $x - 1 = 0$ gives $x = 1$; $x + 4 = 0$ gives $x = -4$. Verify $x = 1$: $1 + 3 - 4 = 0$, step by step $1 + 3 = 4$, then $4 - 4 = 0$. Verify $x = -4$: $(-4)^2 = 16$, then $3 \times (-4) = -12$, then $16 - 12 = 4$, then $4 - 4 = 0$. And at $x = 0$ the value is the constant itself, $-4$, nowhere near a root.

**Answer:** $x^2 + 3x - 4$; derivative $2x + 3$; roots $1$ and $-4$, both verified by substitution. Computed in Python, not MATLAB output.

## Worked example 3: a doubled leading term — expand and solve $(2x+1)(x+3)$
<!-- bite: 11724e9d-9e33-41c5-813a-bbc7b4a13bfc -->

The four products: $2x \times x = 2x^2$; then $2x \times 3 = 6x$; then $1 \times x = x$; then $1 \times 3 = 3$. Together, then collected:

- $(2x+1)(x+3) = 2x^2 + 6x + x + 3$ — the four products together.
- $= 2x^2 + 7x + 3$ — collect $6x + x = 7x$.

**Differentiate**, term by term: $2x^2$ gives $4x$ (coefficient $2 \times 2$, exponent $2 - 1 = 1$); $7x$ gives $7$; $3$ drops. **Result:** $4x + 7$.

**Solve** by the factors: $2x + 1 = 0$ gives $x = -\frac{1}{2}$, by dividing both sides by $2$; $x + 3 = 0$ gives $x = -3$. Verify $x = -\frac{1}{2}$, with exact fractions: $2x^2 = 2 \times \frac{1}{4} = \frac{1}{2}$; then $7x = 7 \times \left(-\frac{1}{2}\right) = -\frac{7}{2}$; then $\frac{1}{2} - \frac{7}{2} = -\frac{6}{2} = -3$; then $-3 + 3 = 0$. Verify $x = -3$: $2 \times 9 = 18$; then $7 \times (-3) = -21$; then $18 - 21 = -3$; then $-3 + 3 = 0$.

**Answer:** $2x^2 + 7x + 3$; derivative $4x + 7$; roots $-\frac{1}{2}$ and $-3$, both verified. Computed in Python, not MATLAB output.

## Worked example 4: a square, a double root, and the integral checked backwards
<!-- bite: 893f8eb4-e8cd-489d-aa3c-9fedd55a70f8 -->

**Expand** $(x+1)(x+1)$. The four products: $x \times x = x^2$; then $x \times 1 = x$; then $1 \times x = x$; then $1 \times 1 = 1$. Together, then collected:

- $(x+1)(x+1) = x^2 + x + x + 1$ — the four products together.
- $= x^2 + 2x + 1$ — collect $x + x = 2x$.

**Differentiate**, term by term: $x^2$ gives $2x$; $2x$ gives $2$; $1$ drops. **Result:** $2x + 2$, which is $2(x+1)$ wearing its bracket off.

**Solve**: both factors are the same, $x + 1 = 0$, so the single root $x = -1$ counts twice — a double root. Verify: $(-1)^2 = 1$; then $2 \times (-1) = -2$; then $1 - 2 = -1$; then $-1 + 1 = 0$. And the integral check from Worked example 1's discipline, on this new polynomial: integrate $x^2 + 2x + 1$ term by term (constant $0$) to $\frac{1}{3}x^3 + x^2 + x$, then differentiate back — $\frac{1}{3}x^3$ gives $x^2$, $x^2$ gives $2x$, $x$ gives $1$ — the original exactly.

**Answer:** $x^2 + 2x + 1$; derivative $2x + 2$; double root $-1$; integral round trip exact. Computed in Python, not MATLAB output.

## The MATLAB in this lesson
<!-- bite: 875eca53-c1ba-44b0-a153-fd0f3fa6704c -->

1. **`syms x`** (fragment spelling): declare $x$ a symbol, so expressions stay formulas. Modelled as coefficient lists with exact fractions, e.g. $[2\ 3\ 1]$ for $x^2 + 3x + 2$.
2. **`expand`** (fragment spelling): brackets off, four products, like terms collected. Modelled: $(x+1)(x+2)$ to $x^2 + 3x + 2$; $(2x+1)(x+3)$ to $2x^2 + 7x + 3$.
3. **`diff`** (fragment spelling): differentiate term by term. Modelled: $x^2 + 3x + 2$ to $2x + 3$; $2x^2 + 7x + 3$ to $4x + 7$.
4. **`int`** (fragment spelling): integrate term by term, constant $+ C$ set to $0$ in the trace. Modelled: $x^2 + 3x + 2$ to $\frac{1}{3}x^3 + \frac{3}{2}x^2 + 2x$, checked by differentiating back.
5. **`solve`** (fragment spelling): roots of the expression set to zero. Modelled by factors and verified by substitution: $-1$ and $-2$; $1$ and $-4$; $-\frac{1}{2}$ and $-3$; double root $-1$.
6. **Substitution** (fragment spelling in the `subs` shape): numbers into a finished formula. Modelled evaluations: $12$ at $x = 2$ and $132$ at $x = 10$ for $x^2 + 3x + 2$ — Python evaluations, labelled as such everywhere.

## Common pitfalls and traps
<!-- bite: 40bd3902-1452-4c42-be80-82079dc2fd6f -->

1. **Presenting a Python-computed symbol result as MATLAB output.** Every trace here is hand-modelled in exact fractions and labelled "computed in Python, not MATLAB output". A result quoted as if a symbolic toolbox produced it, on a machine with no toolbox, is fabrication — the honesty line is the lesson.
2. **Substituting early and calling it symbolic.** Putting $x = 2$ in first gives the number $12$ and throws the recipe away. Symbolic means the letter survives expansion, differentiation and solving; numbers enter at substitution, last.
3. **Skipping the collection step.** Four products are not the answer: $x^2 + 2x + x + 2$ still owns two separate $x$ terms. Collect $2x + x = 3x$ as its own line, or the expansion is unfinished.

## Common pitfalls and traps: calculus, constants and roots
<!-- bite: 9d61c849-cf3c-4019-967d-72f3d2094a70 -->

4. **Dropping terms in differentiation, or keeping constants.** The constant differentiates to nothing and must drop ($x^2 + 3x + 2$ to $2x + 3$, not $2x + 3 + 2$); the power term must lose one power ($x^2$ to $2x$, not $2x^2$). Term by term, out loud, every time.
5. **Forgetting the integration constant.** The modelled integral sets $+ C$ to $0$ and says so. On your machine the constant returns as an arbitrary symbol — omit it silently and two correct answers look like they disagree.
6. **Trusting a root without substitution.** Roots read off factors are verified by putting them back: $(-1)^2$, then the middle term, then the sum to $0$. A root that fails substitution is a factoring slip, found cheaply.

## Check your understanding
<!-- bite: 02ead3ed-4af0-4d2b-9fa4-44fa76d53114 -->

Try each one before you open the answer.

1. <!-- q: mcq id="2afb3642" -->
   After `syms x` (fragment), the expression $(x+1)(x+2)$ is assigned to `f`. What kind of object is `f`?

   - [ ] The number $6$, evaluated at once
   - [x] A symbolic expression — a formula in the letter $x$, not yet a number
   - [ ] A plot of the product

   <details><summary>Answer</summary>

   A formula in $x$. Symbolic variables stay letters through expansion, differentiation and solving; a number appears only when a value is substituted, as $12$ at $x = 2$.

   </details>

2. <!-- q: gap id="2eac9175" answers="expand" -->
   Removing brackets by multiplying every term by every term, then collecting like terms, is to ___ the expression.

   <details><summary>Answer</summary>

   Expand it. $(x+1)(x+2)$ expands through four products — $x^2$, $2x$, $x$, $2$ — then collects $2x + x = 3x$ to give $x^2 + 3x + 2$.

   </details>

3. <!-- q: exact id="64a8a451" answer="12" -->
   Substitute $x = 2$ into $x^2 + 3x + 2$. What number results?

   <details><summary>Answer</summary>

   $12$ — $(2)^2 = 4$, then $3 \times 2 = 6$, then $4 + 6 = 10$, then $10 + 2 = 12$: the modelled numeric evaluation, computed in Python, not MATLAB output.

   </details>

4. <!-- q: mcq id="1c508735" -->
   What is the derivative of $x^2 + 3x + 2$, term by term?

   - [ ] $2x + 3 + 2$ — the constant carries through
   - [x] $2x + 3$ — the constant differentiates away
   - [ ] $2x^2 + 3$ — the power stays put

   <details><summary>Answer</summary>

   $2x + 3$. $x^2$ gives $2x$, $3x$ gives $3$, and $2$ gives $0$ and drops — computed in Python with exact coefficients, a fragment spelling (`diff`) for your machine.

   </details>

5. <!-- q: open id="e0b3b047" -->
   Why is every symbolic result in this lesson labelled "computed in Python, not MATLAB output", even though the Python traces are exact?

   <details><summary>Answer</summary>

   Model answer: exactness is not the issue — provenance is. No MATLAB or symbolic toolbox exists on the authoring machine (sympy is absent too), so no toolbox ran and nothing was observed. The traces were hand-modelled in pure Python with `Fraction` coefficients and asserted there; presenting them as MATLAB's output would fabricate a run that never happened.

   </details>

6. <!-- q: mcq id="15e70aaf" -->
   The roots of $x^2 + 3x + 2$ are read from its factors. Which pair is correct?

   - [x] $-1$ and $-2$, from $x + 1 = 0$ and $x + 2 = 0$
   - [ ] $1$ and $2$, from $x - 1 = 0$ and $x - 2 = 0$
   - [ ] $-1$ only, the other factor being a duplicate

   <details><summary>Answer</summary>

   $-1$ and $-2$. Each factor set to zero gives one root, and both verify by substitution back into $x^2 + 3x + 2 = 0$.

   </details>

## Check your understanding: worked problems
<!-- bite: 46521868-9404-4144-85e6-daf61a76d672 -->

1. <!-- q: exact id="257668e1" answer="15" -->
   Expand $(x+3)(x+5)$ — four products, then collect — and give the constant term of the result.

   <details><summary>Answer</summary>

   $15$ — the products are $x^2$, $5x$, $3x$ and $3 \times 5 = 15$; collected, $x^2 + 8x + 15$, constant term $15$. Computed in Python, not MATLAB output.

   </details>

2. <!-- q: exact id="00f207ee" answer="8" -->
   Expand $(x+3)(x+5)$ by the four products and collecting like terms. What is the coefficient of $x$ in the collected result?

   <details><summary>Answer</summary>

   $8$ — the cross products are $5x$ and $3x$, and $5 + 3 = 8$: $x^2 + 8x + 15$.

   </details>

3. <!-- q: mcq id="6846ae75" -->
   The derivative of $x^2 + 8x + 15$ is computed term by term. Which is correct?

   - [ ] $2x + 8 + 15$
   - [x] $2x + 8$ — the constant $15$ differentiates away
   - [ ] $2x^2 + 8$

   <details><summary>Answer</summary>

   $2x + 8$. $x^2$ gives $2x$, $8x$ gives $8$, $15$ gives $0$ — the same term-by-term rule as $x^2 + 3x + 2$ to $2x + 3$.

   </details>

4. <!-- q: open id="99d73392" -->
   For $x^2 + 8x + 15$, read the roots off the factored form $(x+3)(x+5)$ and verify one root by substitution, step by step.

   <details><summary>Answer</summary>

   Model answer: the factors give $x + 3 = 0$, so $x = -3$, and $x + 5 = 0$, so $x = -5$. Verify $x = -3$: $(-3)^2 = 9$; then $8 \times (-3) = -24$; then $9 - 24 = -15$; then $-15 + 15 = 0$. Both roots asserted in the Python model; computed in Python, not MATLAB output.

   </details>

## Practice — independent task
<!-- bite: a26a1437-5307-4486-82db-8921ea0ddcee -->

1. Write `symbolic_trace.m` as in Step 1, with the modelled expansion $x^2 + 3x + 2$, derivative $2x + 3$ and roots $-1$, $-2$ written as comments above the fragment lines. Where a symbolic toolbox is available, run it; where it is not, keep the hand traces as the record.
2. Then work one fresh polynomial end to end by hand, predicting each stage before checking anywhere: expand $(x+3)(x+5)$, differentiate the result, integrate it back with the constant set to $0$, differentiate your integral to confirm the round trip, and verify both roots by substitution.

**Done when** the four products and the collection are written for $(x+1)(x+2)$, the derivative $2x + 3$ and both verified roots are down, the fresh polynomial $(x+3)(x+5)$ is expanded, differentiated, integrated and round-tripped with roots $-3$ and $-5$ verified — and every result is labelled computed in Python, not MATLAB output.

## Tradeoffs, limits and extensions
<!-- bite: 60232a48-4aa8-43bc-8144-b750948abc6f -->

Symbolic maths trades numbers for formulas: one recipe, exact fractions, calculus and roots for every input at once — at the price of expressions that can grow faster than the patience of anyone expanding them by hand, beyond the small polynomials traced here. The modelled discipline of this subject applies with full force: spellings are fragments, traces are exact Python models, and the honesty line — computed in Python, never dressed as MATLAB output — is what keeps the exactness worth trusting. Extensions for a machine carrying the toolbox — larger expressions, limits, simplification beyond collection — build on the same term-by-term rules taught here; nothing in those extensions changes the provenance rule.

## Before moving on
<!-- bite: 5c2404ab-7750-42b6-a0af-aa58c084c1c5 -->

Letters stayed alive to the end this time: products expanded product by product and collected, polynomials differentiated and integrated term by term with the round trip checked, roots read from factors and verified by substitution — every result computed in Python with exact fractions and labelled as such, the numeric-versus-symbolic line held throughout. With this lesson the seven-lesson MATLAB conversion is complete: environment, files, programming, visualisation, toolboxes, external connections and symbolic maths, all to the teaching standard and all honestly modelled.

**Next:** the beast-tier phase for this subject in the languages thread — deeper practice built on this foundation, gathered with the other language projects in [[languages/projects|Languages — Projects]]. Honestly stated: no MATLAB capstone project and no MATLAB interview bank exist in the vault yet, so that phase starts from the snippet thread carried by name through these seven lessons — tour, `build_table`/`double_row`/`stats2`, `analyse_table`, `curve_data`, `toolbox_trace`, `share_table`, `symbolic_trace` — and the first real MATLAB or Octave run queued in About below, rather than from a finished capstone.

## Related
<!-- bite: 38f9ac77-7ce5-4711-90e0-e39a81961edb -->

- [[languages/11-matlab/05-toolboxes|05 — Toolboxes]] — the polynomial expansion $(s+2)(s+3)$ this lesson's first move repeats with $x$
- [[languages/11-matlab/06-connecting-to-external-applications|06 — Connecting to External Applications]] — the previous lesson, whose exact fractions set the standard carried here
- [[languages/projects|Languages — Projects]] — the languages project thread this subject's next phase joins; no MATLAB capstone or interview bank exists yet
- [[languages/11-matlab/index|MATLAB]] — the subject page, with the route through all seven lessons

## About this lesson
<!-- bite: ac23d2c0-80c0-41ec-9e36-c8f60a6a0b1e -->

- **Not run yet:** no MATLAB, no Octave, no numpy and no sympy exist on the authoring machine (one bounded recheck: `which matlab octave` found nothing; `python3 -c "import numpy"` and `python3 -c "import sympy"` both fail; nothing was installed or downloaded), so every programme above is written-not-run ("should display/return" in spirit, labelled fragments in form) and every symbolic result was computed by hand-traced pure-Python models with exact `Fraction` coefficient lists and asserted in `scripts/diagrams/matlab_course.py` — $(x+1)(x+2)$ expanding to $[2\ 3\ 1]$ with derivative $[3\ 2]$, integral $[0\ 2\ \frac{3}{2}\ \frac{1}{3}]$ (constant $0$) differentiating back exactly, roots $-1$ and $-2$ verified, evaluation $12$ at $x = 2$; $(x-1)(x+4)$ to $[-4\ 3\ 1]$ with roots $1$ and $-4$; $(2x+1)(x+3)$ to $[3\ 7\ 2]$ with roots $-\frac{1}{2}$ and $-3$; $(x+1)^2$ to $[1\ 2\ 1]$ with double root $-1$; fresh $(x+3)(x+5)$ to $[15\ 8\ 1]$ with roots $-3$ and $-5$ — asserted there before drawing, computed in Python, not MATLAB output, and never presented as a MATLAB screenshot or quote. The trace picture was drawn with the script's graph flowchart from those modelled polynomials; `syms`, `expand`, `diff`, `int` and `solve` spellings are fragments. A LIVE-style queue entry for this subject puts the first real MATLAB or Octave run of these fragments first among [[languages/11-matlab/01-installing-and-setting-up-matlab|lesson 01]]–[[languages/11-matlab/04-visualisation|lesson 04]]'s risks, ahead of any symbolic-toolbox check.
- **Level:** Beginner. Part of [[languages/11-matlab/index|MATLAB]]: symbolic variables as fragments, expand, differentiate and integrate by hand-traced exact models, solve by factors with substitution checks, and the numeric-versus-symbolic honesty line.
- **Sources:** planned from the SSG 340 (Technical Computing Laboratory) outline in the [[old-unilag-systems-engineering/index|Old UNILAG Systems Engineering]] course guide.
