---
id: a3227cc9-ef47-49de-a718-573c4674e598
---

# Calculus — A Preview

**Calculus is the maths of things that change, and it answers two questions: how fast is something changing right now, and how much has built up over time.**

## Before you start
<!-- bite: 55767f91-5735-407f-90c6-36b96dea4881 -->

- You can manipulate algebraic expressions — [[03-algebraic-manipulation|algebraic manipulation]].
- You can read a graph and find the gradient of a straight line.
- You know what a function is — [[01-sets|sets]].

**What you will be able to do after this lesson:**

1. State the two central problems of calculus and say why each is hard.
2. Explain why the gradient of a curve is not defined the way a line's is.
3. Explain what a limit is informally, and why both problems need one.
4. Say what the Fundamental Theorem of Calculus claims, before being able to prove it.

---

## What calculus is
<!-- bite: 0f7c1164-1e42-4b7b-b416-e47322422607 -->

What does a speedometer measure? A car's speedometer shows the first one, and the distance it has driven shows the second.

## 1. Two questions that look unrelated
<!-- bite: 6a93c513-0cc0-4a84-ae56-0980373eeba8 -->

**The tangent problem.** How steep is a curve *at a single point*?

For a straight line this is easy: pick two points, divide the rise by the run. The answer is the same wherever you pick them.

For a curve it is not easy, and the reason is worth sitting with. **Steepness is a property of two points** — it is a ratio of change. **A single point has no change.** Asking for the gradient "at a point" is asking for $\frac{0}{0}$, which is not a number.

```text
   y                      the gradient at P:
   |        ,-'              rise / run  needs TWO points
   |      ,'                 but we want ONE
   |    ,'  P
   |  ,'
   |,'
   +------------ x
```

**The area problem.** What is the area under a curve?

For a rectangle, area is base times height. For a curve, the "height" changes continuously, so there is no single height to multiply by.

**Both problems fail for the same reason:** the quantity you want to divide by, or multiply by, is not constant. Calculus is the machinery for handling exactly that.

---

## 2. The idea underneath both: approximate, then refine
<!-- bite: 1b3a8798-e5e3-457e-8df6-32322f2f8737 -->

**The tangent problem.** You cannot use one point, so use two — one at $P$ and one nearby. That gives a *secant* line, whose gradient is close but wrong. Then slide the second point towards $P$ and watch what the gradient approaches.

```text
   secant through P and a nearby point:   gradient is close
   slide the point closer:                gradient is closer
   ...                                    approaches a value
```

**The area problem.** You cannot use one rectangle, so use many thin ones. Their total is close but wrong. Then make them thinner and watch what the total approaches.

**In both cases the answer is not computed directly. It is approached.** That approaching is called a **limit**, and it is the single idea calculus is built on. Everything else — derivatives, integrals, all the rules — is a consequence.

> [!NOTE]
> **This is why limits come first and feel unmotivated.** They are the foundation, so they are taught before the buildings that stand on them.
>
> If limits feel like pointless formalism, come back to this page. **A limit is how you answer a question whose direct calculation gives $\frac{0}{0}$ or an infinite sum** — and both of calculus's central questions do exactly that.

---

## 3. The two halves, named
<!-- bite: 9874d01b-d009-40a8-a0fd-0982ab89965e -->

| | Question | Answer | Notation |
| :--- | :--- | :--- | :--- |
| **Differential calculus** | How fast is this changing *right now*? | the **derivative** | $\frac{dy}{dx}$, $f'(x)$ |
| **Integral calculus** | How much has accumulated *in total*? | the **integral** | $\int f(x)\,dx$ |

**Differentiation** takes a quantity and gives its rate of change. Position → velocity. Velocity → acceleration.

**Integration** takes a rate and gives the accumulated total. Velocity → distance travelled. Flow rate → volume delivered.

## 4. The result that ties them together
<!-- bite: a5f7ec36-8b5d-4786-ab40-ab3a5a0226d7 -->

Those two operations look like different subjects. They are not.

**The Fundamental Theorem of Calculus:** differentiation and integration are **inverse operations**. Accumulate a rate of change and you recover the original quantity; take the rate of change of an accumulation and you recover the rate.

$$\frac{d}{dx}\int_a^x f(t)\,dt = f(x)$$

**Read it in words:** if you accumulate $f$ from $a$ up to $x$, and then ask how fast that accumulation is growing at $x$, the answer is $f(x)$ itself — because $f(x)$ is precisely the rate at which you are currently accumulating.

**This is the central result of the subject**, and it is why finding areas — which sounds geometric and hard — reduces to reversing differentiation, which is largely mechanical.

---

## Seeing the Fundamental Theorem
<!-- bite: 4cf745fa-9889-49a0-943e-e616488b9c45 -->

![The area under f(t) = 1 + 0.3t² from 0 to 2 shaded blue, with a thin orange strip from 2 to 2.4 added on top. The strip is about f(2) = 2.2 tall, so the area grows at a rate close to 2.2: strip area divided by width is 2.456, 2.261, 2.206 for widths 0.4, 0.1, 0.01](../../../images/sweep-calc-ftc.svg)

Take $f(t) = 1 + 0.3t^2$. The blue area runs from $0$ up to $x = 2$. Push $x$ on by a little $h$ and you add a thin strip, about $f(2) = 2.2$ tall and $h$ wide. So the area grows at about $f(2)$ per unit of $x$. Strip area $\div h$ is $2.456$, $2.261$, $2.206$ for $h = 0.4, 0.1, 0.01$, closing in on $2.2$. That is the theorem: the rate of growth of the accumulated area is $f$ itself.

## 5. Where you already rely on it
<!-- bite: 60b436d7-3372-416f-be61-e7afaf9898ed -->

- **Physics.** Velocity is the derivative of position; acceleration of velocity. Every equation of motion is calculus.
- **Machine learning.** Training a model means minimising a loss function, and you minimise by following its **gradient** downhill. Backpropagation is the chain rule applied systematically — see [[machine-learning/index|Machine Learning]].
- **Signal processing.** Fourier analysis is built on integrals — see [[digital-signal-processing/index|DSP]].
- **Probability.** A continuous distribution's probability is the *area* under its density curve; the total is an integral equal to 1.
- **Anything with "rate" or "total" in it.** Interest, growth, decay, flow, dosage, throughput.

## 6. What this course does and does not assume
<!-- bite: a4c50a82-3602-4f11-9c9a-e19f8bdcbe9b -->

**Assumes:** algebra, functions, graphs.

**Does not assume:** any prior calculus.

**A warning worth taking seriously:** calculus is where mathematics stops being a set of procedures to apply and starts being a structure to understand. You can pass exams by memorising rules. You cannot use it that way. **Every rule in this course is derived, and the derivations are the content.**

## Before moving on
<!-- bite: 5a87b511-661b-4dea-b042-ff6ff156b1fa -->

- [ ] State the tangent problem and say why a single point has no gradient.
- [ ] State the area problem and say why one rectangle is not enough.
- [ ] Explain what "approach a limit" means informally.
- [ ] State what the Fundamental Theorem of Calculus claims.

**Recap:** Calculus answers two questions that classical algebra cannot: the exact steepness of a curve at a point, and the exact area under one. Both fail directly — one gives $\frac{0}{0}$, the other an infinite sum — and both are solved the same way: approximate with something you *can* compute, then refine and see what the answer approaches. That approaching is a limit, and it is the foundation of everything that follows. Differentiation and integration turn out to be inverses of each other, which is the Fundamental Theorem.

**Next:** [[01-definition|The Limit of a Function]] — the idea both halves depend on, made precise.

## Related
<!-- bite: f461a13f-e405-4e26-a9c7-1eb07d07cbbb -->

- [[mathematics/index|Mathematics index]]
- [[machine-learning/index|Machine Learning]] — where derivatives do the most work

## About this lesson
<!-- bite: e5e090fd-20d7-48a9-9bf9-df1fcac29b0a -->

**Level:** Beginner → Intermediate. **Covers:** What calculus is actually about, before any of the machinery. Two questions, one idea underneath both.
