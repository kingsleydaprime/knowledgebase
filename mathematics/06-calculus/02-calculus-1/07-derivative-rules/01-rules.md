---
id: 05ee776f-5326-44f9-93d8-942bd84bff02
---

# Derivative Rules

**The derivative rules are shortcuts for finding derivatives quickly, without going back to the limit definition every time.**

## Before you start
<!-- bite: 042c7dbd-2f51-4476-9efb-4b1f8afa79be -->

- You can differentiate from first principles — [[01-definition|defining the derivative]].
- You know the index laws — [[01-indices-and-logarithms|indices and logarithms]].

**What you will be able to do after this lesson:**

1. Apply the power, sum, product, quotient and chain rules correctly.
2. Derive the power and product rules from the definition.
3. Recognise which rule a composite expression needs, and in what order.
4. Explain why the chain rule is the foundation of backpropagation.

---

## What the derivative rules are
<!-- bite: 7f378653-5e7d-4665-8fe2-a355f731d3db -->

Do you need the limit every time? No. Each rule is the limit definition worked out once for a whole family of functions, so you can use the result straight away.

## 1. The rules
<!-- bite: 03d83960-023d-48de-9329-290c2c23b10e -->

| Rule | Statement |
| :--- | :--- |
| **Constant** | $\dfrac{d}{dx}c = 0$ |
| **Power** | $\dfrac{d}{dx}x^n = nx^{n-1}$ |
| **Constant multiple** | $\dfrac{d}{dx}[cf] = cf'$ |
| **Sum** | $\dfrac{d}{dx}[f+g] = f' + g'$ |
| **Product** | $\dfrac{d}{dx}[fg] = f'g + fg'$ |
| **Quotient** | $\dfrac{d}{dx}\dfrac{f}{g} = \dfrac{f'g - fg'}{g^2}$ |
| **Chain** | $\dfrac{d}{dx}f(g(x)) = f'(g(x))\cdot g'(x)$ |

**And the standard functions:**

$$\frac{d}{dx}\sin x = \cos x \qquad \frac{d}{dx}\cos x = -\sin x \qquad \frac{d}{dx}e^x = e^x \qquad \frac{d}{dx}\ln x = \frac{1}{x}$$

**$e^x$ is its own derivative**, and that is the *definition* of $e$ — the unique base whose exponential grows at exactly its own value. It is why $e$ appears everywhere growth is proportional to size.

## Seeing why sin turns into cos
<!-- bite: a91056a5-98e3-4fbe-9153-751ab35a8cd8 -->

![Top: sin x from 0 to 2π with short tangent lines at every eighth of a turn. Bottom: the gradient of each tangent as a dot; the dots lie on the cos x curve](../../../images/sweep-calc-sin-slopes.svg)

Top: $\sin x$ with a short tangent at nine points. Bottom: each tangent's gradient as a dot. Steepest uphill at $x = 0$ (gradient $1$), flat at the top (gradient $0$), steepest downhill at $x = \pi$ (gradient $-1$). The dots trace out $\cos x$.

## 2. Two derivations
<!-- bite: e98c5b17-c8cf-42e7-99b1-b682b0ae81aa -->

**The rules are not arbitrary.** Deriving two of them shows where they come from and makes the rest believable.

### The power rule for $n = 3$

$$\frac{d}{dx}x^3 = \lim_{h\to0}\frac{(x+h)^3 - x^3}{h} = \lim_{h\to0}\frac{3x^2h + 3xh^2 + h^3}{h}$$
$$= \lim_{h\to0}(3x^2 + 3xh + h^2) = 3x^2$$

**The general case is the same argument with the binomial theorem.** Expanding $(x+h)^n$ gives $x^n + nx^{n-1}h + (\text{terms with } h^2 \text{ or higher})$. The $x^n$ cancels, dividing by $h$ leaves $nx^{n-1} + O(h)$, and the rest vanishes.

### The product rule

**Why it is not $f'g'$:** consider area. If a rectangle has width $f$ and height $g$, growing both slightly increases the area by *two strips* — one from the width change, one from the height — plus a tiny corner.

```text
        g'  ┌───┬─┐   <- corner: f' x g', negligible
            │   │ │
         g  │ fg│ │   <- strip: f x g'
            ├───┼─┤
            └───┴─┘
              f   f'     <- strip: f' x g
```

$$\Delta(fg) \approx f'g\,\Delta x + fg'\,\Delta x + \underbrace{f'g'(\Delta x)^2}_{\text{vanishes}}$$

Divide by $\Delta x$ and take the limit: the corner term still has a $\Delta x$ in it and disappears, leaving $f'g + fg'$. **The two strips are the two terms.**

## Seeing the product rule rectangle
<!-- bite: 5d071432-c9b5-4044-9354-68fef59816ac -->

![A rectangle 3 wide and 2 tall grown to 3.3 by 2.2. The gain is a strip 0.3 × 2 = 0.6 on the side, a strip 3 × 0.2 = 0.6 on top and a corner 0.06](../../../images/sweep-calc-product-rect.svg)

The rectangle drawn with numbers: width $f = 3$ grows by $0.3$, height $g = 2$ by $0.2$. New area $3.3 \times 2.2 = 7.26 = 6 + 0.6 + 0.6 + 0.06$. The two strips are $f'g$ and $fg'$; the corner is a small change times a small change, and it dies away.

## 3. The chain rule — the important one
<!-- bite: e5951876-d5ea-4c20-8c3f-6fedefceb1ef -->

$$\frac{d}{dx}f(g(x)) = f'(g(x))\cdot g'(x)$$

**In Leibniz notation it looks like fractions cancelling**, which is the best way to remember it:

$$\frac{dy}{dx} = \frac{dy}{du}\cdot\frac{du}{dx}$$

**Read it as rates multiplying.** If $y$ changes 3× as fast as $u$, and $u$ changes 5× as fast as $x$, then $y$ changes 15× as fast as $x$.

**Worked:** differentiate $(3x^2 + 1)^5$.

Outer function: $u^5$, whose derivative is $5u^4$. Inner: $3x^2+1$, whose derivative is $6x$.

$$\frac{d}{dx}(3x^2+1)^5 = 5(3x^2+1)^4 \cdot 6x = 30x(3x^2+1)^4$$

**The commonest mistake is forgetting the inner derivative** — writing $5(3x^2+1)^4$ and stopping. **The chain rule is exactly that missing factor.**

> [!NOTE]
> **This rule is why neural networks can be trained.**
>
> A network is a deep composition: $f_n(f_{n-1}(\cdots f_1(x)))$. To adjust a weight in an early layer you need the derivative of the final loss with respect to that weight — and the chain rule says that is the product of the local derivatives along the path.
>
> **Backpropagation is the chain rule applied systematically**, computing those products from the output backwards and reusing shared sub-products. It is not a separate algorithm — it is bookkeeping over this one rule. See [[machine-learning/index|Machine Learning]] and [[build-your-own-shit/10-your-own-neural-network|build your own neural network]].

## Seeing rates multiply
<!-- bite: bc19c40c-1833-4b72-8854-7474f487e86d -->

![Three boxes: x = 1, u = 3x² + 1 = 4, y = u⁵ = 1024. Arrows marked × 6 and × 1280. A nudge of 0.001 in x becomes 0.006 in u and 7.707 in y](../../../images/sweep-calc-chain-nudge.svg)

The worked example at $x = 1$. Inside, $u = 4$ moves $6x = 6$ times as fast as $x$. Outside, $y = u^5$ moves $5u^4 = 1280$ times as fast as $u$. So $y$ moves $6 \times 1280 = 7680$ times as fast as $x$, which is $30x(3x^2 + 1)^4$ at $x = 1$. Nudge $x$ by $0.001$: $u$ moves $0.006$ and $y$ moves $7.707$.

## 4. Choosing the rule
<!-- bite: f4522565-a3cd-4905-a697-8f2ddc053d86 -->

**Work from the outside in.** Ask what operation is applied *last*:

| Expression | Outermost operation | Rule |
| :--- | :--- | :--- |
| $x^3 + \sin x$ | addition | sum |
| $x^3\sin x$ | multiplication | product |
| $\dfrac{x^3}{\sin x}$ | division | quotient |
| $\sin(x^3)$ | composition | chain |
| $\sin^3 x$ | composition (cube of sine) | chain |

**$\sin(x^3)$ and $\sin^3 x$ are different functions** and need the chain rule applied in opposite orders. Confusing them is one of the most common errors in the topic.

## 5. Practice — problems
<!-- bite: c98c9f31-b76b-48bd-a21c-365df6a1ab41 -->

1. Differentiate: (a) $5x^4 - 3x^2 + 7$  (b) $\sqrt{x}$  (c) $\dfrac{1}{x^3}$. *(Write (b) and (c) as powers first.)*
2. Product rule: (a) $x^2\sin x$  (b) $xe^x$.
3. Quotient rule: (a) $\dfrac{x}{x+1}$  (b) $\dfrac{\sin x}{x}$.
4. Chain rule: (a) $(2x+1)^7$  (b) $\sin(x^2)$  (c) $e^{3x}$  (d) $\ln(x^2+1)$.
5. **Combined:** differentiate $x^2 e^{3x}$ and $\sqrt{\sin x}$, naming each rule as you use it.
6. **Derive the quotient rule from the product rule.** *Hint: write $\frac{f}{g}$ as $f \cdot g^{-1}$ and use the chain rule on $g^{-1}$.*

<details><summary>Answers — open only after an attempt</summary>

1. (a) $20x^3 - 6x$. (b) $x^{1/2} \Rightarrow \frac{1}{2}x^{-1/2} = \frac{1}{2\sqrt x}$. (c) $x^{-3} \Rightarrow -3x^{-4} = -\frac{3}{x^4}$.
2. (a) $2x\sin x + x^2\cos x$. (b) $e^x + xe^x = e^x(1+x)$.
3. (a) $\frac{1\cdot(x+1) - x\cdot1}{(x+1)^2} = \frac{1}{(x+1)^2}$. (b) $\frac{x\cos x - \sin x}{x^2}$.
4. (a) $14(2x+1)^6$. (b) $2x\cos(x^2)$. (c) $3e^{3x}$. (d) $\frac{2x}{x^2+1}$.
5. $x^2e^{3x}$: product rule, with the chain rule on $e^{3x}$ → $2xe^{3x} + 3x^2e^{3x} = xe^{3x}(2+3x)$.<br>
$\sqrt{\sin x} = (\sin x)^{1/2}$: chain rule → $\frac{1}{2}(\sin x)^{-1/2}\cos x = \frac{\cos x}{2\sqrt{\sin x}}$.
6. $\frac{d}{dx}(f g^{-1}) = f'g^{-1} + f\cdot(-g^{-2}g') = \frac{f'}{g} - \frac{fg'}{g^2} = \frac{f'g - fg'}{g^2}$. ∎ <strong>The quotient rule is not a separate rule</strong> — it is the product and chain rules combined, which is worth knowing if you ever forget it.
</details>

## Before moving on
<!-- bite: 54fe9b1b-1e2a-4306-977c-51569f9ada47 -->

- [ ] State all seven rules from memory.
- [ ] Derive the power rule for a specific $n$ and explain the product rule geometrically.
- [ ] Identify the outermost operation and choose the right rule.
- [ ] Apply the chain rule without dropping the inner derivative.

**Recap:** The derivative rules are shortcuts for limits you could always compute directly, and each is provable from the definition — the power rule from the binomial expansion, the product rule from the two strips of a growing rectangle, the quotient rule from the product and chain rules together. Choosing a rule means identifying the operation applied last. The chain rule multiplies rates along a composition, and applying it systematically across a deep composition is exactly what backpropagation does.

**Next:** [[01-related-rates|Applications]] — using derivatives to solve problems rather than to differentiate expressions.

## Related
<!-- bite: 5ab59c6e-cfa6-4b10-964e-93a945da9a9f -->

- [[01-definition|Defining the derivative]]
- [[build-your-own-shit/10-your-own-neural-network|Build your own neural network]] — the chain rule, applied

## About this lesson
<!-- bite: 7d36bb8f-7eb2-4117-993a-c67475bed991 -->

**Level:** Intermediate. **Covers:** The shortcuts, each derived rather than asserted — and the chain rule, which is the one that actually matters.
