---
id: 45fe0cab-bf61-4167-aaa5-2c5625d76674
---

# Multiple Integrals

**A multiple integral adds up a quantity over a whole area or space, instead of along a single line.**

## Before you start
<!-- bite: fca3f8b5-b833-4093-8149-dd9d80fa0894 -->

- You can evaluate definite integrals — [[01-integration-by-parts|integration]].
- You understand partial derivatives — [[01-partial-derivatives|partial derivatives]].

**What you will be able to do after this lesson:**

1. Evaluate a double integral as an iterated integral.
2. Set up the limits for a non-rectangular region.
3. Change the order of integration and say when it is necessary.
4. Convert to polar coordinates and explain the Jacobian factor.

---

## What a multiple integral is
<!-- bite: 79ab822f-e267-4b37-a9e3-5f87e94a1b7d -->

How much rain fell on the whole farm? You could use one to find the total rainfall over a farm when the rain was heavier in some parts than others.

## 1. From intervals to regions
<!-- bite: e350b554-0e07-4ebd-b063-2a62e5fea213 -->

**A single integral accumulates along a line:** $\int_a^b f(x)\,dx$ adds up strips of width $dx$.

**A double integral accumulates over an area:**

$$\iint_R f(x,y)\,dA$$

**One slice is now a tiny rectangle** of area $dA = dx\,dy$, and $f(x,y)$ is its height — so the whole thing is a volume under a surface, just as the single integral was an area under a curve.

## Seeing volume as columns
<!-- bite: 0afe5a6a-ec64-430d-8d88-c3345838e579 -->

![24 columns standing on a 0.5 by 0.5 grid over the rectangle 0 to 2 in x and 0 to 3 in y, each as tall as xy at its centre. They total 9](../../images/sweep-mi-columns.svg)

The volume under $z = xy$ over the rectangle, built from $24$ columns. Each stands on a small square of area $dA = 0.25$ and is as tall as the surface at its centre. Together they make $9$, the double integral worked out next.

## 2. Iterated integration
<!-- bite: e0cef87d-33f5-4975-86d4-7b55d911a510 -->

**You never evaluate a double integral directly. You do two ordinary integrals, one inside the other.**

$$\iint_R f\,dA = \int_c^d\left[\int_a^b f(x,y)\,dx\right]dy$$

**The inner integral treats $y$ as a constant** — exactly like a partial derivative in reverse. The result is a function of $y$, which the outer integral then handles.

**Worked, over the rectangle $0\le x\le2$, $0\le y\le3$:**

$$\int_0^3\int_0^2 xy\,dx\,dy = \int_0^3\left[\frac{x^2y}{2}\right]_0^2 dy = \int_0^3 2y\,dy = \left[y^2\right]_0^3 = 9$$

**Over a rectangle with fixed limits, the order does not matter** — Fubini's theorem. Over anything else, it can matter a great deal.

## Seeing the inner and outer integral
<!-- bite: efca4f98-ca24-4871-973b-e324256181f5 -->

![Left: slices of xy at y = 1, 2, 3 as lines; the slice at y = 2 has area 4 under it. Right: the slice areas 2y plotted against y, with area 9 under them](../../images/sweep-mi-iterated.svg)

Left, the inner integral: hold $y = 2$ and the slice is the line $2x$ from $0$ to $2$, area $4$. In general the slice area is $2y$. Right, the outer integral: add up those slice areas from $y = 0$ to $3$ and get $9$.

## 3. Non-rectangular regions
<!-- bite: fcc29a9e-74be-4644-9bfa-9a08cebf0f7b -->

**When the region is bounded by curves, the inner limits become functions.**

For the region under $y = x^2$, between $x=0$ and $x=2$:

$$\int_0^2\int_0^{x^2} f(x,y)\,dy\,dx$$

**Read it inside out:** for each fixed $x$, $y$ runs from $0$ up to $x^2$; then $x$ runs across $[0,2]$.

**The rule that prevents most errors: the outer limits must be constants.** If your outer integral still has a variable in its limits, the setup is wrong — there would be nothing left to substitute it with.

> [!NOTE]
> **Always sketch the region.** Nearly every mistake in multiple integration is a limits mistake, and limits are geometry — they are far easier to see than to derive algebraically.
>
> Sketch it, decide whether to slice vertically or horizontally, and read the limits off the picture.

## Seeing the limits on the region
<!-- bite: 7362962a-533e-47f7-ba4c-305568520a5e -->

![The region under y = x² from 0 to 2 shaded, with a vertical strip at x = 1.2 running from y = 0 to 1.44](../../images/sweep-mi-region.svg)

Slice the region vertically. The strip at $x = 1.2$ runs from $y = 0$ up to $1.2^2 = 1.44$: for each $x$, $y$ goes from $0$ to $x^2$, the inner limits. Then the strips run from $x = 0$ to $2$, the outer limits, which are plain numbers.

## 4. Changing the order
<!-- bite: 21a46067-807e-4f1c-ae53-9c1d20e5a6d0 -->

**Sometimes reversing the order turns an impossible integral into an easy one.**

$$\int_0^1\int_x^1 e^{y^2}\,dy\,dx$$

**The inner integral cannot be done** — $\int e^{y^2}dy$ has no elementary antiderivative, as [[01-integration-by-parts|noted earlier]].

**Sketch the region:** $x$ from 0 to 1, and $y$ from $x$ to 1. That is the triangle above the line $y = x$ inside the unit square.

**Describe the same triangle the other way:** $y$ from 0 to 1, and for each $y$, $x$ runs from 0 to $y$:

$$\int_0^1\int_0^y e^{y^2}\,dx\,dy = \int_0^1 e^{y^2}\left[x\right]_0^y dy = \int_0^1 y\,e^{y^2}\,dy$$

**Now it is a substitution.** With $u = y^2$, $du = 2y\,dy$:

$$= \frac12\left[e^{y^2}\right]_0^1 = \frac{e-1}{2}$$

**The integral was always solvable — the first ordering just hid it.** That extra factor of $y$, which appeared from integrating $dx$ over $[0,y]$, is exactly what the substitution needed.

## Seeing the triangle sliced two ways
<!-- bite: 76558fc8-5ed3-4787-8ac0-7f9c96d5a48c -->

![The triangle above y = x in the unit square, twice. Left: vertical strips from y = x up to 1. Right: horizontal strips from x = 0 across to x = y](../../images/sweep-mi-order.svg)

One triangle, two ways to slice it. Vertical strips (left) leave you integrating $e^{y^2}$ first, which has no formula. Horizontal strips (right) run from $x = 0$ to $x = y$, so the inner integral gives a factor of $y$, and $\int_0^1 ye^{y^2}\,dy = \frac{e - 1}{2} \approx 0.859$.

## 5. Polar coordinates
<!-- bite: 2ef1e51c-6d7d-4f8d-89f8-ebd23b77d7bb -->

**Circular regions are painful in $x$ and $y$** — the limits involve $\sqrt{1-x^2}$ and similar.

**In polar coordinates** $x = r\cos\theta$, $y = r\sin\theta$, and:

$$dA = r\,dr\,d\theta$$

**That extra $r$ is not optional, and it is not a convention.** A small polar rectangle spanning $dr$ and $d\theta$ is not a rectangle of area $dr\,d\theta$ — it is a curved patch whose arc length grows with radius. **Its area is $r\,dr\,d\theta$**, because the arc subtended by $d\theta$ at radius $r$ has length $r\,d\theta$.

```text
        the patch at large r is WIDER
        than the patch at small r
        for the same dθ

           ,--.___
         ,'   |   `--.
        /  dr |         <- arc length = r dθ
       |______|_____
        small r   large r
```

**Forgetting the $r$ is the single most common error in polar integration**, and it produces answers that are wrong by a factor that varies with the region.

**Example — area of a circle of radius $a$:**

$$\int_0^{2\pi}\int_0^a r\,dr\,d\theta = \int_0^{2\pi}\frac{a^2}{2}d\theta = \pi a^2 \checkmark$$

**And the Gaussian integral**, which cannot be done in one dimension, becomes possible in two:

$$\left(\int_{-\infty}^{\infty}e^{-x^2}dx\right)^2 = \iint e^{-(x^2+y^2)}dA = \int_0^{2\pi}\int_0^\infty e^{-r^2}r\,dr\,d\theta = \pi$$

so the original integral is $\sqrt\pi$. **The $r$ from the Jacobian is precisely what makes the substitution work** — this is the classic demonstration that the factor is real.

## Seeing why dA = r dr dθ
<!-- bite: 929ceace-ff26-4d9b-83a1-f2d8f5f8aba1 -->

![A disc of radius 2 cut into rings 0.5 wide and wedges of angle π/6. An inner patch from r = 0.5 to 1 has area 0.196; an outer patch from r = 1.5 to 2 has area 0.458](../../images/sweep-mi-polar.svg)

Both shaded patches span the same $dr = 0.5$ and $d\theta = \frac{\pi}{6}$, but the outer one is much bigger: $0.458$ against $0.196$. Each is about $r\,dr\,d\theta$ with $r$ the middle radius: $0.75 \times 0.5 \times \frac{\pi}{6}$ and $1.75 \times 0.5 \times \frac{\pi}{6}$. That growing width is the extra $r$.

## 6. Practice — problems
<!-- bite: 0c725ad0-9fa2-4470-b8af-c350f3ee8973 -->

1. Evaluate $\int_0^2\int_0^1 (x+y)\,dy\,dx$.
2. Evaluate $\int_0^1\int_0^{x} xy\,dy\,dx$. Sketch the region first.
3. Set up (do not evaluate) the double integral for the area between $y=x$ and $y=x^2$, both orders.
4. Reverse the order: $\int_0^1\int_{y}^{1}\sin(x^2)\,dx\,dy$, then evaluate.
5. Use polar coordinates to find $\iint_R (x^2+y^2)\,dA$ over the disc $x^2+y^2 \le 4$.
6. **Explain** why $dA = r\,dr\,d\theta$ rather than $dr\,d\theta$, in one sentence about arc length.

<details><summary>Answers — open only after an attempt</summary>

1. Inner: $\int_0^1(x+y)dy = x + \frac12$. Outer: $\int_0^2(x+\frac12)dx = 2 + 1 = 3$.
2. Inner: $\int_0^x xy\,dy = \frac{x^3}{2}$. Outer: $\int_0^1\frac{x^3}{2}dx = \frac18$. The region is the triangle below $y=x$ over $[0,1]$.
3. The curves meet at $x=0$ and $x=1$, with $x \ge x^2$ between. <strong>$dy\,dx$:</strong> $\int_0^1\int_{x^2}^{x}dy\,dx$. <strong>$dx\,dy$:</strong> $\int_0^1\int_{y}^{\sqrt y}dx\,dy$ — note the limits swap roles because the same region is now sliced horizontally.
4. The region is $0\le y\le1$, $y\le x\le1$ — the triangle above $y=x$. Reversed: $\int_0^1\int_0^x \sin(x^2)dy\,dx = \int_0^1 x\sin(x^2)dx = \left[-\frac{\cos(x^2)}{2}\right]_0^1 = \frac{1-\cos 1}{2}$.
5. $x^2+y^2 = r^2$, so $\int_0^{2\pi}\int_0^2 r^2\cdot r\,dr\,d\theta = \int_0^{2\pi}\left[\frac{r^4}{4}\right]_0^2 d\theta = 4\cdot2\pi = 8\pi$.
6. Because the patch swept by a fixed angle $d\theta$ has arc length $r\,d\theta$, which grows with radius — so a patch far from the origin covers more area than one near it, and the $r$ accounts for that stretching.
</details>

## Before moving on
<!-- bite: a8462b73-53bb-43a4-944b-37ccadb9a4f5 -->

- [ ] Evaluate a double integral as two nested ordinary integrals.
- [ ] Set up limits for a non-rectangular region, keeping the outer limits constant.
- [ ] Reverse the order of integration and explain when it helps.
- [ ] Explain the $r$ in $dA = r\,dr\,d\theta$ geometrically.

**Recap:** A double integral accumulates over a region, and is evaluated as two nested single integrals with the inner one treating the outer variable as constant. Over a rectangle the order is free; over a curved region the inner limits become functions and the outer limits must remain constants. Reversing the order can turn an impossible inner integral into a routine substitution. Polar coordinates simplify circular regions, and the Jacobian factor $r$ is required because a patch's area grows with its distance from the origin.

**Next:** [[03-optimization|Optimisation]] — finding extrema of a function of several variables, with and without constraints.

## Related
<!-- bite: 6d0a1649-b2a4-451b-a89a-d0d79f355bca -->

- [[01-partial-derivatives|Partial derivatives]] · [[01-integration-by-parts|Integration]]

## About this lesson
<!-- bite: a2d606ce-2394-48e0-a8c9-b82c0a6e7732 -->

**Level:** Intermediate → Advanced. **Covers:** Accumulating over a region rather than an interval, and why changing the order of integration is sometimes the whole solution.
