---
id: ef98f801-f33c-4f68-a49c-77d0c9864cb8
---

# Continuity

**A continuous function is one whose graph you can draw without lifting your pen, with no gaps or sudden jumps.**

## Before you start
<!-- bite: cbca5b38-afb0-4b91-bf49-9bb47ed6f715 -->

- You can evaluate limits and know when they fail — [[01-definition|the limit of a function]], [[01-laws|limit laws]].

**What you will be able to do after this lesson:**

1. State the three conditions for continuity at a point.
2. Classify a discontinuity as removable, jump or infinite.
3. State the Intermediate Value Theorem and use it to prove a root exists.
4. Explain why continuity is what justifies evaluating a limit by substitution.

---

## What continuity is
<!-- bite: f1216b1f-f9a7-410d-8599-a5787ddcdaba -->

Can you draw the graph without lifting your pen? Continuity is what lets you find a limit by simply putting the number in, and one of its results is the same idea as hunting for a bug by cutting the search in half each time.

## 1. The definition
<!-- bite: 700e7e42-3519-4813-9375-e399d4a60977 -->

**$f$ is continuous at $a$ when three things all hold:**

1. $f(a)$ **is defined** — the point exists
2. $\lim_{x\to a} f(x)$ **exists** — the function approaches something
3. $\lim_{x\to a} f(x) = f(a)$ — **and it approaches the value it actually has**

**All three are needed, and each can fail independently.** The third is the interesting one: a function can be defined at a point and approach a *different* value there, as the piecewise example in [[01-definition|the limits lesson]] showed.

**Informally:** you can draw the graph through $a$ without lifting your pen. That intuition is correct and is not a definition — the three conditions are.

> [!NOTE]
> **This is what makes substitution legal.** Every time you evaluate $\lim_{x\to 3}(x^2+1)$ by writing $10$, you are using continuity — condition 3 says the limit *equals* the value, so computing the value answers the limit.
>
> Polynomials are continuous everywhere, which is why substitution never fails for them. The moment a function is not continuous at the point, substitution is not a valid method and you need the techniques from the previous lessons.

## 2. Three ways to be discontinuous
<!-- bite: 84f0e2ee-7d08-499f-8133-7753bef1ef41 -->

**Removable** — the limit exists but disagrees with the value (or the value is missing). A single point is wrong; redefining it fixes everything.

$$f(x) = \frac{x^2-1}{x-1} \quad\text{at } x=1$$

The limit is 2; the function is undefined. Define $f(1) = 2$ and it becomes continuous — hence *removable*.

**Jump** — both one-sided limits exist but differ. No redefinition can fix it; the function genuinely leaps.

$$f(x) = \frac{|x|}{x} \quad\text{at } x=0$$

**Infinite** — the function grows without bound.

$$f(x) = \frac{1}{x} \quad\text{at } x=0$$

```text
   removable            jump              infinite
      ,-o-,           ---,               |
    ,'     ',            |    ,---       |
   '         '           '----'          |____
        ^                    ^                ^
   one point wrong      a genuine step    unbounded
```

## Seeing the three discontinuities
<!-- bite: 81fd7cc8-0488-44bc-b399-ac5f84bbd603 -->

![Three graphs. Removable: the line x + 1 with one point missing at (1, 2). Jump: a step from −1 to +1 at 0. Infinite: 1/x shooting off to plus and minus infinity at 0](../../../images/sweep-calc-discontinuities.svg)

The three examples drawn. The removable one is a line with a single point missing; put $f(1) = 2$ in the hole and it is fixed. The jump is a real step: no single value could join $-1$ to $+1$. The infinite one has no height to fill in at all.

## 3. Which functions are continuous
<!-- bite: de3fc11e-524e-4f76-b570-042204816b2e -->

**Continuous everywhere they are defined:**

- polynomials (everywhere, no exceptions)
- $\sin x$, $\cos x$, $e^x$ (everywhere)
- rational functions, except where the denominator is zero
- $\sqrt{x}$ for $x \ge 0$, $\ln x$ for $x > 0$

**And continuity survives combination:** sums, differences, products, quotients (where the denominator is non-zero) and compositions of continuous functions are continuous.

**Practical consequence:** almost every function you write down is continuous almost everywhere, and the exceptions are exactly where you divided by something that can be zero, or took a root or log of something that can be non-positive. **Those are also the places your code throws exceptions**, which is not a coincidence.

## 4. The Intermediate Value Theorem
<!-- bite: f131bd67-ce44-4d8c-aa74-5855034abba4 -->

**If $f$ is continuous on $[a,b]$, then it takes every value between $f(a)$ and $f(b)$ somewhere in that interval.**

Obvious once stated: to get from one height to another without lifting the pen, you must pass through every height between.

**But it is not obvious that it needs continuity** — and it does. $\frac{1}{x}$ goes from $-1$ at $x=-1$ to $+1$ at $x=1$ without ever being 0, because it is not continuous on that interval.

### Using it to prove a root exists

Does $x^3 - x - 1 = 0$ have a solution between 1 and 2?

$$f(1) = 1 - 1 - 1 = -1 \qquad f(2) = 8 - 2 - 1 = 5$$

$f$ is a polynomial, so continuous. It goes from $-1$ to $5$, so it must pass through $0$ somewhere in between. **A root exists in $(1,2)$** — proved without finding it.

> [!NOTE]
> **This is bisection, and you have used it.** Halve the interval, check which side changes sign, repeat. It is exactly [[dsa/04-patterns/09-modified-binary-search|binary search]] over a continuous domain, and it is how numerical root-finders work — see [[mathematics/07-applied-and-computational/01-numerical-methods/index|numerical methods]].
>
> It is also `git bisect`: the "function" is *does the build pass*, the interval is your commit history, and you are finding where it changed sign.

## Seeing the Intermediate Value Theorem
<!-- bite: e2b4f6e3-5c83-42a5-a12a-68cae4eba433 -->

![The curve x³ − x − 1 from x = 1, where it is −1, to x = 2, where it is 5, crossing zero in between. A table of bisection steps: midpoint 1.5 gives 0.875, 1.25 gives −0.297, 1.375 gives 0.225, leaving the root in [1.25, 1.375]](../../../images/sweep-calc-ivt.svg)

The curve starts below $0$ at $x = 1$ and ends above at $x = 2$, and it has no breaks, so it must cross $0$ in between. Bisection uses that again and again: $f(1.5) = 0.875$ is above $0$, so the root is in $[1, 1.5]$; $f(1.25) = -0.297$ is below, so $[1.25, 1.5]$; $f(1.375) = 0.225$ is above, so $[1.25, 1.375]$.

## 5. The Extreme Value Theorem
<!-- bite: 10630690-76a3-4f18-bacc-fcacf777418f -->

**A continuous function on a closed interval $[a,b]$ attains a maximum and a minimum on it.**

**Both conditions are necessary.** On the *open* interval $(0,1)$, $f(x) = x$ gets arbitrarily close to 1 but never reaches it — no maximum. And a discontinuous function can jump over its own supremum.

**This is what guarantees optimisation problems have answers**, and it is why [[01-related-rates|the applications lesson]] can talk about finding a maximum at all.

## 6. Practice — problems
<!-- bite: 2658979b-2005-4092-945b-0ed08b397612 -->

1. For $f(x) = \begin{cases}x^2 & x<1\\ 3 & x=1\\ 2x & x>1\end{cases}$, check all three conditions at $x=1$. Is it continuous? What kind of discontinuity, and can it be removed?
2. Where is $f(x) = \frac{x+1}{x^2-4}$ discontinuous? Classify each.
3. Find $k$ making $f(x) = \begin{cases}x^2+k & x\le 2\\ 3x & x>2\end{cases}$ continuous at $x=2$.
4. Use the IVT to show $\cos x = x$ has a solution in $[0,1]$. (Use $\cos 0 = 1$, $\cos 1 \approx 0.54$.)
5. **Explain** why the IVT needs a *closed* interval and continuity, giving a counterexample for dropping each.
6. **Connect it to code.** You are bisecting 1024 commits to find one that broke a test. How many builds must you run? Which theorem are you relying on, and what assumption about the bug does it encode?

<details><summary>Answers — open only after an attempt</summary>

1. $f(1) = 3$ is defined ✓. Left limit $= 1$, right limit $= 2$ — <strong>they disagree, so the limit does not exist</strong> ✗. It is a <strong>jump</strong> discontinuity and cannot be removed: no choice of $f(1)$ fixes a genuine step.
2. Discontinuous at $x = 2$ and $x = -2$, where the denominator vanishes. Both are <strong>infinite</strong> discontinuities, since the numerator is non-zero there.
3. Continuity needs $\lim_{x\to2^-} = \lim_{x\to2^+}$: $4 + k = 6$, so $k = 2$.
4. Let $g(x) = \cos x - x$. Then $g(0) = 1 > 0$ and $g(1) \approx -0.46 < 0$. $g$ is continuous, so it crosses zero in $(0,1)$ — that crossing is the solution.
5. <strong>Open interval:</strong> $f(x)=x$ on $(0,1)$ never attains 1 (this breaks the Extreme Value Theorem). <strong>Discontinuity:</strong> $\frac{1}{x}$ on $[-1,1]$ runs from $-1$ to $1$ without ever equalling 0, so it skips an intermediate value.
6. $\log_2 1024 = \mathbf{10}$ builds. You are relying on the <strong>Intermediate Value Theorem</strong> — and the assumption it encodes is that the test result changed <em>exactly once</em>, monotonically. If the bug was introduced and fixed and reintroduced, the "function" is not monotone and bisection can land on the wrong commit. That is why `git bisect` misleads on flaky tests.
</details>

## Before moving on
<!-- bite: 4ae89ad6-86c8-4828-b25a-81ca75f1bac0 -->

- [ ] State the three conditions for continuity and give a function failing each.
- [ ] Classify removable, jump and infinite discontinuities.
- [ ] Explain why continuity is what makes substitution valid.
- [ ] Use the IVT to prove a root exists without finding it.

**Recap:** $f$ is continuous at $a$ when $f(a)$ exists, the limit exists, and the two are equal — and that third condition is what makes evaluating a limit by substitution legitimate. Discontinuities are removable (one point wrong), jump (one-sided limits disagree) or infinite. Continuity guarantees the Intermediate Value Theorem, which proves roots exist without locating them and underpins bisection, and the Extreme Value Theorem, which guarantees optimisation problems on closed intervals have answers.

**Next:** [[01-epsilon-delta|The Precise Definition of a Limit]] — making "arbitrarily close" mean something exact.

## Related
<!-- bite: 8300b879-6117-4fec-9134-cfb17e541645 -->

- [[01-laws|Limit laws]] · [[mathematics/07-applied-and-computational/01-numerical-methods/index|numerical methods]]

## About this lesson
<!-- bite: 54573db0-ddcb-4fb6-b265-0dfcd5d51bb0 -->

**Level:** Intermediate. **Covers:** The property that makes substitution legal, stated precisely — and the theorems it unlocks, one of which you already use to debug code.
