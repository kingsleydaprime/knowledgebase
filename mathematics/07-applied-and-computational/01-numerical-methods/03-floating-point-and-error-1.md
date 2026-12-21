---
id: 62ebe148-6be8-4375-9f61-1e176de250b7
---

# Floating Point and Error 1: Storing Numbers and Cancellation

**Floating point is the way a computer stores a decimal number: a fixed number of significant digits times a power of two, so most numbers are stored only approximately.**

## Before you start
<!-- bite: 31a41683-b5f3-4201-b452-e6ea0698a762 -->

You should know what significant figures are, and be able to use the quadratic formula $x = \frac{-b \pm \sqrt{b^2 - 4ac}}{2a}$. [[mathematics/07-applied-and-computational/01-numerical-methods/01-why-numerical-methods-1|Why Numerical Methods 1]] introduced rounding error and machine epsilon; this part looks at them closely. A calculator, or a few lines of Python, will help you check the numbers.

After this part you will be able to:

1. work out the gap between stored numbers near any value;
2. spot a subtraction that throws away digits, and rewrite it so it doesn't;
3. add a long list of numbers without losing the small ones.

## What floating point is
<!-- bite: 2b7645b0-436d-4555-a1e5-214b09523c00 -->

Why does Python say `0.1 + 0.2` is `0.30000000000000004`?

A computer keeps every number as a fixed number of binary digits times a power of two, the way scientific notation writes $1.2 \times 10^{3}$. A `double` keeps 52 binary digits after the point, which is about 16 decimal digits. $0.1$ has no exact binary form, just as $\tfrac13$ has no exact decimal form, so it is stored as the nearest number that fits. Each step of a calculation rounds again.

One rounding is tiny, about 1 part in $10^{16}$. This part is about the few places where tiny errors become big ones: subtracting nearly equal numbers, and adding many numbers.

## Think of it like this
<!-- bite: 70ebacac-7f60-4692-956d-010e661eb8ac -->

Imagine weighing a letter on a bathroom scale that reads to the nearest kilogram. You can't weigh the letter alone, so you weigh yourself holding it (80 kg), then without it (80 kg), and subtract: the letter weighs 0 kg.

The scale wasn't badly wrong. Each reading was off by less than half a kilogram, under 1% of 80. But the letter's weight was hidden inside that half kilogram, and subtracting the two big readings left only the error. That is catastrophic cancellation, the main subject of this part.

Where the picture stops working: a computer's "scale" keeps about 16 significant digits, not 2, so the two numbers must agree in many more digits before the answer is ruined.

## Terms used in this part
<!-- bite: 53a21fa5-507b-4265-bd56-42540b2f37b3 -->

1. **Floating-point number**: This is a number stored as a fixed number of significant digits times a power of two, such as $1.5 \times 2^{3} = 12$. A `double` keeps 52 binary digits after the point, about 16 decimal digits.
2. **Machine epsilon**: This is written $\epsilon$. It is the gap between 1 and the next number a `double` can store: $\epsilon = 2^{-52} \approx 2.22 \times 10^{-16}$.
3. **Gap**: This is the distance from a stored number to the next one up. It grows with the size of the number.
4. **Relative error**: This is the error divided by the true value. An error of $0.01$ on $1000$ is a relative error of $10^{-5}$.
5. **Catastrophic cancellation**: This is the loss of significant digits that happens when you subtract two nearly equal numbers.

## Machine epsilon
<!-- bite: 36bc7109-f836-42dc-80fd-04c2618eb1a1 -->

How far apart are the numbers a computer can store? It depends on how big they are.

A `double` between $2^e$ and $2^{e+1}$ is stored as $1.\text{(52 binary digits)} \times 2^e$. Changing the last digit moves the number by $2^{-52} \times 2^e$, so the gap there is

$$\text{gap} = \epsilon \times 2^e, \qquad \epsilon = 2^{-52} \approx 2.22 \times 10^{-16}$$

where $2^e$ is the largest power of two not above the number. In words: the gap is always about $10^{-16}$ of the number, wherever it sits. A `float` keeps only 23 binary digits, so its $\epsilon = 2^{-23} \approx 1.19 \times 10^{-7}$.

Storing $x$ rounds it to the nearest stored number, so the stored value $\text{fl}(x)$ is off by at most half a gap:

$$\text{fl}(x) = x(1 + \delta), \qquad |\delta| \leq \tfrac{\epsilon}{2}$$

The IEEE 754 standard promises the same for $+$, $-$, $\times$ and $\div$: each result is the true result rounded once.

## Worked example 1: the gap near a million
<!-- bite: 74d0439a-9949-4be2-a167-480dcef4c51d -->

How far apart are the doubles near $x = 10^6$?

What we know: $x = 10^6$ and $\epsilon = 2^{-52}$. First find $e$: $2^{19} = 524{,}288$ is below $10^6$ and $2^{20} = 1{,}048{,}576$ is above, so $e = 19$. What we want: $\text{gap} = ?$

$$\begin{aligned}
\text{gap} &= \epsilon \times 2^e &&\text{the formula} \\
\text{gap} &= 2^{-52} \times 2^{19} &&\text{put in } \epsilon \text{ and } e \\
\text{gap} &= 2^{-33} &&\text{add the powers} \\
\text{gap} &= 1.164 \times 10^{-10} &&\text{work out the power}
\end{aligned}$$

$$\begin{aligned}
\text{relative gap} &= \frac{\text{gap}}{x} &&\text{the formula} \\
\text{relative gap} &= \frac{1.164 \times 10^{-10}}{10^{6}} &&\text{put in the values} \\
\text{relative gap} &= 1.164 \times 10^{-16} &&\text{divide}
\end{aligned}$$

Near a million the doubles are **$1.164 \times 10^{-10}$** apart, still about $10^{-16}$ of the number. So "how many decimal places does a double keep?" is the wrong question: it keeps about 16 significant digits wherever it is.

## Seeing worked example 1
<!-- bite: 68f1eb34-eb05-4532-8857-ae55058b1203 -->

![A toy float with three binary digits after the point: stored numbers 1/8 apart from 1 to 2, 1/4 apart from 2 to 4, 1/2 apart from 4 to 8. Real doubles: gap 2.2 × 10⁻¹⁶ near 1, 1.2 × 10⁻¹⁰ near 10⁶, 2.1 × 10⁻²² near 10⁻⁶. 0.1 is stored as 0.1000000000000000055511…](../../images/sweep-num-float-spacing.svg)

A toy float with 3 binary digits after the point: the stored numbers are $\tfrac18$ apart from 1 to 2, $\tfrac14$ from 2 to 4, $\tfrac12$ from 4 to 8. Doubles do the same: the gap is $2.2 \times 10^{-16}$ near 1, $1.2 \times 10^{-10}$ near $10^6$ (worked example 1), $2.1 \times 10^{-22}$ near $10^{-6}$. $0.1$ is stored $5.6 \times 10^{-17}$ off, relatively: under $\epsilon/2$.

## Comparing two floats
<!-- bite: e5ee6753-bed5-4efc-9a0d-8237be706dae -->

Since $0.1 + 0.2$ is stored as $0.30000000000000004$, the test `0.1 + 0.2 == 0.3` is false. So never test floats with `==`; ask whether they are close.

How close? A fixed gap such as $10^{-9}$ is wrong for big numbers, where neighbouring doubles are already further apart than that. A gap relative to the size works for big numbers, but breaks when the true answer is 0, because then every error is infinitely large relative to it. So use both: relative for ordinary sizes, absolute as a floor near zero.

```python
def close(a, b, rtol=1e-9, atol=1e-12):
    return abs(a - b) <= max(rtol * max(abs(a), abs(b)), atol)
```

For $a = 0.1 + 0.2$ and $b = 0.3$: $|a - b| = 5.6 \times 10^{-17}$, and the allowance is $\max(10^{-9} \times 0.3,\ 10^{-12}) = 3 \times 10^{-10}$, so `close` says yes. Python's `math.isclose` and NumPy's `np.isclose` do the same job.

## Catastrophic cancellation
<!-- bite: dfed9b34-b38e-4ad9-8975-69f384d601dd -->

What happens when you subtract two numbers that agree in most of their digits?

```text
  1.2345678901234567
- 1.2345678901234000
  ──────────────────
  0.0000000000000567     ← 3 significant digits left, from 17
```

The inputs were good to 16 digits; the answer is good to 3. The subtraction itself was exact. The digits that agreed cancelled, and what's left is the part that was least accurate. No later step can bring the lost digits back, because the information was never there.

The quadratic formula is the classic case:

$$x = \frac{-b \pm \sqrt{b^2 - 4ac}}{2a}$$

When $b^2$ is much bigger than $4ac$, $\sqrt{b^2 - 4ac}$ is almost $|b|$. For one of the two signs, $-b$ and the square root nearly cancel, and that root loses its digits. The fix is to work out the other root, which adds instead of subtracts, then get the small root from the product of the roots, $x_1 x_2 = \frac{c}{a}$:

$$x_{\text{small}} = \frac{c}{a\,x_{\text{big}}}$$

## Worked example 2: the small root on a 4-figure calculator
<!-- bite: 44975311-65ec-46c9-af9f-f5b461a1617d -->

Find the small root of $x^2 - 1000x + 1 = 0$ on a calculator that keeps 4 significant figures, first with the textbook formula, then with the product of the roots.

What we know: $a = 1$, $b = -1000$, $c = 1$; every result is rounded to 4 significant figures. The true small root is $0.001000001$. What we want: $x_{\text{small}} = ?$

$$\begin{aligned}
b^2 - 4ac &= (-1000)^2 - 4 \times 1 \times 1 &&\text{put in } a,\ b,\ c \\
b^2 - 4ac &= 1{,}000{,}000 - 4 &&\text{square and multiply} \\
b^2 - 4ac &= 999{,}996 &&\text{subtract} \\
b^2 - 4ac &= 1{,}000{,}000 &&\text{round to 4 figures} \\
\sqrt{b^2 - 4ac} &= 1000 &&\text{square root}
\end{aligned}$$

$$\begin{aligned}
x_{\text{small}} &= \frac{-b - \sqrt{b^2 - 4ac}}{2a} &&\text{the textbook formula} \\
x_{\text{small}} &= \frac{1000 - 1000}{2} &&\text{put in the values} \\
x_{\text{small}} &= \frac{0}{2} &&\text{subtract} \\
x_{\text{small}} &= 0 &&\text{divide}
\end{aligned}$$

$$\begin{aligned}
x_{\text{big}} &= \frac{-b + \sqrt{b^2 - 4ac}}{2a} &&\text{the other root: it adds} \\
x_{\text{big}} &= \frac{1000 + 1000}{2} &&\text{put in the values} \\
x_{\text{big}} &= \frac{2000}{2} &&\text{add} \\
x_{\text{big}} &= 1000 &&\text{divide} \\
x_{\text{small}} &= \frac{c}{a\,x_{\text{big}}} &&\text{product of the roots} \\
x_{\text{small}} &= \frac{1}{1 \times 1000} &&\text{put in the values} \\
x_{\text{small}} &= 0.001000 &&\text{divide}
\end{aligned}$$

The textbook formula gives **$0$**, 100% wrong. The product of the roots gives **$0.001000$**, right to all 4 figures.

## Worked example 3: the difference of two square roots
<!-- bite: c53d827e-4e0e-478e-afe9-0526a82bed28 -->

Work out $\sqrt{10001} - \sqrt{10000}$ on the same 4-figure calculator, then rewrite it so nothing is subtracted.

What we know: $\sqrt{10001} = 100.005$ and $\sqrt{10000} = 100$; the true difference is $0.0049999$. What we want: $d = ?$

$$\begin{aligned}
d &= \sqrt{10001} - \sqrt{10000} &&\text{as written} \\
d &= 100.0 - 100.0 &&\text{round each root to 4 figures} \\
d &= 0 &&\text{subtract}
\end{aligned}$$

Multiply top and bottom by $\sqrt{10001} + \sqrt{10000}$; the top becomes $10001 - 10000 = 1$, worked out exactly:

$$\begin{aligned}
d &= \frac{1}{\sqrt{10001} + \sqrt{10000}} &&\text{the rewritten form} \\
d &= \frac{1}{100.0 + 100.0} &&\text{put in the rounded roots} \\
d &= \frac{1}{200.0} &&\text{add} \\
d &= 0.005000 &&\text{divide}
\end{aligned}$$

As written the answer is **$0$**; rewritten it is **$0.005000$**, off from $0.0049999$ by 1 part in 40,000. Same algebra, different arithmetic: the rewritten form adds where the first one subtracted.

## Seeing worked examples 2 and 3
<!-- bite: 0d3701ad-89d8-44fd-bdd0-96004459ddd5 -->

![Two rows on a 4-figure calculator. Top, the small root of x² − 1000x + 1 = 0: 999,996 rounds to 1,000,000, its root is 1000, and (1000 − 1000)/2 = 0; the stable way, big root (1000 + 1000)/2 = 1000 and small root 1/1000 = 0.001000. Bottom, √10001 − √10000: both round to 100.0 and the difference is 0; rewritten as 1/(100.0 + 100.0) it is 0.005000](../../images/sweep-num-four-digit-cancellation.svg)

In both rows the red path subtracts two numbers that agree in all 4 kept figures, and the answer is $0$. The green path rewrites the sum so it only adds, multiplies and divides, and keeps all 4 figures.

## Seeing cancellation in double precision
<!-- bite: b7019a73-c110-42e6-b830-de5f780a2110 -->

![For x² + 10⁸x + 1 = 0: √(b² − 4ac) is stored as 99999999.999999985, and −b + √ leaves −0.000000015, only rounding. The textbook formula gives −7.45 × 10⁻⁹, 25.5% wrong; the stable route q = −10⁸, c/q gives −1.0 × 10⁻⁸ exactly](../../images/sweep-num-cancellation.svg)

Sixteen digits only move the trouble further out. Take $x^2 + 10^8 x + 1 = 0$ in double precision: $\sqrt{b^2 - 4ac}$ is stored as $99{,}999{,}999.999999985$, and $-b + \sqrt{\ldots}$ leaves only that rounding. The root comes out $-7.45 \times 10^{-9}$, $25\%$ wrong. With no subtraction, the big root is $-10^8$ and $c/(a\,x_{\text{big}}) = -1.0 \times 10^{-8}$, correct.

## Other cancellations and their fixes
<!-- bite: 616a4546-9020-47fd-aba6-14369bb84d95 -->

Each of these subtracts two nearly equal numbers when $x$ is small (or, for the first, large). The right-hand forms are equal in algebra and keep the digits:

| Subtracts nearly equal numbers | Keeps the digits |
| ------------------------------ | ---------------- |
| $\sqrt{x+1} - \sqrt{x}$, large $x$ | $\dfrac{1}{\sqrt{x+1} + \sqrt{x}}$ |
| $1 - \cos x$, small $x$ | $2\sin^2(x/2)$ |
| $e^x - 1$, small $x$ | `expm1(x)` |
| $\ln(1 + x)$, small $x$ | `log1p(x)` |
| variance as $\frac1n\sum x_i^2 - \bar{x}^2$ | Welford's running update |

`expm1` and `log1p` are in every standard library for exactly this reason. The variance one matters because it is so common: the textbook formula subtracts two large, nearly equal numbers and can even give a negative variance. Welford's method updates the mean and the spread one value at a time and never makes that subtraction. → [[machine-learning/04-probability-and-statistics/02-expectation-and-variance|Expectation and Variance]]

## Summation
<!-- bite: 41df1fe4-5493-4ea5-83fd-d824d690b747 -->

Can adding numbers go wrong too? Each addition rounds once, so adding $n$ numbers piles up $n$ roundings: the error can grow like $n\epsilon$.

Worse, a small number added to a big one can vanish completely, if it is smaller than half the gap at the big number:

```python
sum([1e16, 1.0, -1e16])   # 0.0: the 1.0 is lost in 1e16 + 1.0
sum([1e16, -1e16, 1.0])   # 1.0: the same numbers in another order
```

The gap near $10^{16}$ is 2, so $10^{16} + 1$ rounds back to $10^{16}$. This also shows that floating-point addition is not associative: $(a + b) + c$ need not equal $a + (b + c)$, so the order of adding changes the answer. → [[computer-architecture/02-data-representation|Data Representation]]

## Worked example 4: ten small numbers swallowed
<!-- bite: 6b8599d6-5406-43dd-86ef-206f98dfec23 -->

On the 4-figure calculator, add $0.4$ to $1000$ ten times. Then add the ten $0.4$s to each other first.

What we know: start at $1000$, add $0.4$ ten times, round after every step. The true total is $1004$. What we want: the total $T = ?$ both ways.

One at a time:

$$\begin{aligned}
T_1 &= 1000 + 0.4 &&\text{the first addition} \\
T_1 &= 1000.4 &&\text{add} \\
T_1 &= 1000 &&\text{round to 4 figures}
\end{aligned}$$

Every later step is the same sum, $1000 + 0.4$, so every one rounds back to $1000$: after ten additions $T = 1000$.

Small ones first:

$$\begin{aligned}
S &= 0.4 + 0.4 + \dots + 0.4 &&\text{ten of them} \\
S &= 10 \times 0.4 &&\text{count them} \\
S &= 4.0 &&\text{multiply} \\
T &= 1000 + S &&\text{now add the big one} \\
T &= 1000 + 4.0 &&\text{put in } S \\
T &= 1004 &&\text{add}
\end{aligned}$$

One at a time the total is **$1000$**: all of the $4$ is lost. Small ones first, it is **$1004$**, exactly right.

## Seeing worked example 4
<!-- bite: b8936254-f4da-422b-a863-6eb90542e39d -->

![Running total against the number of 0.4s added, on a 4-figure calculator. One at a time, the red line stays flat at 1000 because each 1000.4 rounds back to 1000. The dashed green line climbs to the true 1004. Boxes: 1000 + 0.4 = 1000.4 → 1000; ten 0.4s first = 4.0; 1000 + 4.0 = 1004](../../images/sweep-num-swallowed-sum.svg)

The red line never leaves $1000$: each $0.4$ is smaller than half the gap at $1000$ (the gap is $1$ on this calculator), so it disappears. Added to each other first, the $0.4$s build up to $4.0$, big enough to survive.

## Kahan and pairwise summation
<!-- bite: 27c4da67-46da-4bcb-90db-1f2c946f0778 -->

You can't always sort the numbers before adding them. Two methods fix the sum anyway.

Kahan summation keeps the part each addition lost and feeds it back into the next one:

```python
total = 0.0; c = 0.0          # c holds what the last addition lost
for x in values:
    y = x - c                 # put back what was lost last time
    t = total + y
    c = (t - total) - y       # what this addition lost
    total = t
```

Its error stays about $\epsilon$, however many numbers you add, for about 4 times the arithmetic.

Pairwise summation splits the list in half, adds each half the same way, and adds the two results. The error grows only like $\epsilon \log_2 n$, at almost no extra cost. NumPy's `sum` works this way, which is why it is more accurate than a plain Python loop.

Parallel hardware adds in whatever order the threads finish, so the same training run on a GPU can give slightly different results each time. That is this lesson's non-associativity, not a bug, and it is why exact repeatability across different GPU counts is generally not offered. → [[gpu-and-parallel-computing/index|GPU and Parallel Computing]]

## Common pitfalls with stored numbers
<!-- bite: 276bf22f-c382-44da-a22f-13b077a9d89b -->

1. **Testing floats with `==`.** $0.1 + 0.2 \neq 0.3$ in a computer. Use a relative tolerance with an absolute floor.
2. **Using a fixed tolerance for every size.** Near $10^6$ doubles are $10^{-10}$ apart; near $10^{-6}$ they are $10^{-22}$ apart. A tolerance of $10^{-9}$ is too tight for one and too loose for the other.
3. **Blaming the subtraction.** Cancellation is exact; it only reveals the rounding already in the inputs. The fix is to rewrite the formula, not to subtract more carefully.
4. **Thinking more digits removes cancellation.** Double precision only moves the problem further out, as $x^2 + 10^8 x + 1 = 0$ shows.
5. **Adding small numbers to a big total one at a time.** They get swallowed. Add them to each other first, or use Kahan or pairwise summation.

## Check your understanding
<!-- bite: 4a53339d-69a5-4dbe-8ad3-b7848747ce2e -->

Try each one before you open the answer.

1. <!-- q: mcq id="037290ea" -->
   About how far apart are the doubles near $1{,}000{,}000$, relative to the number itself?

   - [ ] $10^{-6}$
   - [ ] $10^{-10}$
   - [x] $10^{-16}$
   - [ ] $10^{-32}$

   <details><summary>Answer</summary>

   $10^{-16}$. The gap near $10^6$ is $1.16 \times 10^{-10}$, which is $1.16 \times 10^{-16}$ of the number. Doubles are spaced relatively, so this is true near any size.

   </details>

2. <!-- q: mcq id="d0c76de2" -->
   For $x = 10^{8}$, which way of writing the same quantity loses the most significant digits?

   - [x] $\sqrt{x+1} - \sqrt{x}$
   - [ ] $\dfrac{1}{\sqrt{x+1} + \sqrt{x}}$
   - [ ] They lose the same number of digits
   - [ ] Neither loses any digits

   <details><summary>Answer</summary>

   $\sqrt{x+1} - \sqrt{x}$. The two roots agree in their first 9 or so digits, so subtracting them cancels those digits. The second form only adds and divides, so it keeps nearly all 16.

   </details>

3. <!-- q: open id="407cb7e5" -->
   Explain why adding $0.4$ to $1000$ ten times on a calculator that keeps 4 significant figures leaves the total at $1000$, and how to get $1004$.

   <details><summary>Answer</summary>

   With 4 figures the stored numbers near 1000 are 1 apart, so $1000.4$ rounds back to $1000$ every time and each $0.4$ disappears. Add the ten $0.4$s to each other first, giving $4.0$, then add $1000$: $1004$.

   </details>

## Check your understanding: worked problems
<!-- bite: 9351b25a-ca33-497a-9537-bf22b891ca85 -->

1. <!-- q: exact id="5cc5b528" answer="4.547" tolerance="0.01" -->
   The gap between doubles near a number is $\epsilon \times 2^e$, where $\epsilon = 2^{-52}$ and $2^e$ is the largest power of two not above the number. Find the gap near $3000$. Give it in units of $10^{-13}$.

   <details><summary>Answer</summary>

   What we know: $2^{11} = 2048$ is below $3000$ and $2^{12} = 4096$ is above, so $e = 11$.

   $$\begin{aligned}
   \text{gap} &= \epsilon \times 2^e &&\text{the formula} \\
   \text{gap} &= 2^{-52} \times 2^{11} &&\text{put in } \epsilon \text{ and } e \\
   \text{gap} &= 2^{-41} &&\text{add the powers} \\
   \text{gap} &= 4.547 \times 10^{-13} &&\text{work out the power}
   \end{aligned}$$

   So the answer is $4.547$.

   </details>

2. <!-- q: exact id="855111d6" answer="0.0025" tolerance="0.000001" -->
   On a calculator that keeps 4 significant figures, find the small root of $x^2 - 400x + 1 = 0$ without cancellation: work out the big root $\frac{-b + \sqrt{b^2 - 4ac}}{2a}$, then use $x_{\text{small}} = \frac{c}{a\,x_{\text{big}}}$.

   <details><summary>Answer</summary>

   What we know: $a = 1$, $b = -400$, $c = 1$.

   $$\begin{aligned}
   b^2 - 4ac &= 160{,}000 - 4 &&\text{put in } a,\ b,\ c \\
   b^2 - 4ac &= 159{,}996 &&\text{subtract} \\
   b^2 - 4ac &= 160{,}000 &&\text{round to 4 figures} \\
   \sqrt{b^2 - 4ac} &= 400.0 &&\text{square root} \\
   x_{\text{big}} &= \frac{400 + 400.0}{2} &&\text{put in the values} \\
   x_{\text{big}} &= \frac{800.0}{2} &&\text{add} \\
   x_{\text{big}} &= 400.0 &&\text{divide} \\
   x_{\text{small}} &= \frac{1}{1 \times 400.0} &&\text{product of the roots} \\
   x_{\text{small}} &= 0.002500 &&\text{divide}
   \end{aligned}$$

   The textbook formula would give $\frac{400 - 400.0}{2} = 0$.

   </details>

3. <!-- q: exact id="3730591d" answer="2" tolerance="0.001" -->
   On a calculator that keeps 4 significant figures, you add $0.4$ to $2000$ five times, rounding after each addition. How far is the result below the true total of $2002$?

   <details><summary>Answer</summary>

   $$\begin{aligned}
   T_1 &= 2000 + 0.4 &&\text{the first addition} \\
   T_1 &= 2000.4 &&\text{add} \\
   T_1 &= 2000 &&\text{round to 4 figures}
   \end{aligned}$$

   Every addition is the same, so after five the total is still $2000$.

   $$\begin{aligned}
   e &= 2002 - T &&\text{true minus computed} \\
   e &= 2002 - 2000 &&\text{put in } T \\
   e &= 2 &&\text{subtract}
   \end{aligned}$$

   </details>

## Before moving on
<!-- bite: 4620cbcc-278a-4627-a673-457fc4bc1e89 -->

You can find the gap between stored numbers near any value, rewrite a subtraction that cancels digits, and add numbers without swallowing the small ones. Each of these is one rounding error growing into a big one. The next part asks the general question: how much does any calculation magnify the errors that go into it?

**Next:** [[mathematics/07-applied-and-computational/01-numerical-methods/03-floating-point-and-error-2|03 — Floating Point and Error 2: How Error Travels]]: the condition number, forward and backward error, and NaN.

---

## Related
<!-- bite: 4f9f1a6e-a968-426b-b8f5-a146d26a5a2e -->

- [[computer-architecture/02-data-representation|Data Representation]]: the IEEE 754 format itself, bit by bit
- [[mathematics/07-applied-and-computational/01-numerical-methods/01-why-numerical-methods-1|Why Numerical Methods 1]]: rounding error against truncation error
- [[mathematics/07-applied-and-computational/01-numerical-methods/index|Numerical methods map]]

## About this lesson
<!-- bite: d49829da-a696-4639-83c1-447a8675220f -->

**Level:** Intermediate. **Covers:** machine epsilon and the gaps between stored numbers, comparing floats, catastrophic cancellation and how to rewrite it away, and accurate summation. Part 1 of 2 on floating point and error; the bit-level format is in [[computer-architecture/02-data-representation|Data Representation]]. **Sources:** Goldberg, "What Every Computer Scientist Should Know About Floating-Point Arithmetic" (1991); Higham, *Accuracy and Stability of Numerical Algorithms*. Every number in the pictures is computed and checked by `scripts/diagrams/maths_sweep7.py`.
