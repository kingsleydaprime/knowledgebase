---
id: ca4eb890-6604-4ea7-8501-c5f3611add20
---

# First-Order ODEs 1: Separating the Variables

**If you can put all the $y$ on one side and all the $x$ on the other, the equation is almost finished.**

## Before you start
<!-- bite: c2e06a32-4a33-4f79-8d93-d74fe5734089 -->

- You know what a differential equation is, and what $C$ is for: [[mathematics/06-calculus/05-ode/01-what-differential-equations-are|What Differential Equations Are]].
- You know that $\ln$ and $e$ undo each other: [[mathematics/01-core/01-numbers/03-indices-and-logarithms/01-indices-and-logarithms|Indices and Logarithms]].
- You can do simple integrals: [[mathematics/06-calculus/03-calculus-2/01-integration-by-parts|Integration]].

**After this lesson you will be able to:**

1. Tell when the variables can be separated.
2. Solve a separable equation and find its constant.
3. Tell when an equation is homogeneous.
4. Turn a homogeneous equation into a separable one with $y = vx$.

## What separating the variables means
<!-- bite: 8d6a3352-a7cb-4f21-8ef3-d4e51a6b681f -->

In the last lesson we solved $\dfrac{dy}{dx} = 6x$ by integrating. Now look at $\dfrac{dy}{dx} = \dfrac{x}{y}$. If you try to integrate the right side along $x$, you get stuck at once: there is a $y$ inside, and $y$ is the very thing that you don't know.

But you can move it. Multiply both sides by $y$, and it goes to live with its own people:

$$y\,dy = x\,dx$$

Now each side has only one letter, and each side can be integrated.

> **A first-order differential equation is separable if it can be written as $\dfrac{dy}{dx} = f(x)\,g(y)$: a function of $x$ alone, multiplied by a function of $y$ alone.**

- $f(x)$ and $g(y)$ only mean "something made of $x$" and "something made of $y$".
- **Multiplied** is the important word. $xy$ can be separated. $x + y$ can't, because no amount of moving takes them apart.

![Before: y and x are mixed on the right side. After: y with dy on the left, x with dx on the right.](../../images/ode-separate.svg)

## Think of it like this
<!-- bite: 62ef2e6d-4821-4d24-83d1-424233db43a3 -->

You are picking beans before you cook. Beans and stones are mixed on one tray. You don't cook the tray as it is. First you make two heaps, beans here and stones there, and then you deal with each heap in its own way.

Separating is making the two heaps. Integrating is what you do to each heap afterwards.

Where it stops matching: any tray of beans can be picked. Many equations can't be separated at all, and then you need the other methods in these lessons.

## Four integrals you will need
<!-- bite: 6a9ed71c-91a2-420a-b7bf-8a379085a41c -->

Nearly every example here uses only these:

| To integrate | You get | Check it by differentiating |
| :--- | :--- | :--- |
| $y^n$ (not $n = -1$) | $\dfrac{y^{n+1}}{n+1}$ | the power comes down by one |
| $\dfrac{1}{y}$ | $\ln y$ (for $y > 0$) | $\ln y$ changes at the rate $\dfrac1y$ |
| $\dfrac{1}{y^2}$ | $-\dfrac{1}{y}$ | it is the first row with $n = -2$ |
| $e^{ax}$ | $\dfrac{e^{ax}}{a}$ | the $a$ comes down and cancels |

The second row is the special one. The rule in the first row would divide by zero there, so $\dfrac1y$ has its own answer. If $y$ can be negative, write $\ln|y|$.

![The curve 1 over y with the area from 1 to 3 shaded. The area is ln 3, which is 1.099.](../../images/ode-lnarea.svg)

## The method on one page
<!-- bite: 3aeca4eb-f44c-40a0-83c6-c41434758789 -->

1. **Check**: can the right side be written as (something of $x$) $\times$ (something of $y$)?
2. **Separate**: put every $y$ with $dy$, and every $x$ with $dx$. $dy$ must be on top.
3. **Integrate** both sides. Write **one** $+\,C$, on the $x$ side.
4. **Use the starting value now**, if there is one, and find $C$.
5. **Make $y$ the subject**, if you can.

**Traps:**

- $C$ comes in at step 3, not at the end.
- One $C$ is enough. Two unknown numbers, one on each side, make only one unknown number.
- Whenever you divide by something with $y$ in it, ask: "what if that is zero?"

![Five boxes in a row: check, separate, integrate with plus C, find C, make y the subject.](../../images/ode-seplist.svg)

## Worked example 1: a square root at the end
<!-- bite: d102cc4b-cc45-42ae-9542-6a616fc266de -->

Solve $\dfrac{dy}{dx} = \dfrac{x}{y}$, with $y = 3$ at $x = 0$.

**What we know:** $\dfrac{dy}{dx} = \dfrac{x}{y}$, $y(0) = 3$. **What we want:** $C = ?$, and $y = ?$

$$\begin{aligned}
\dfrac{dy}{dx} &= \dfrac{x}{y} &&\text{multiply both sides by } y \\
y\,\dfrac{dy}{dx} &= x &&\text{multiply both sides by } dx \\
y\,dy &= x\,dx &&\text{integrate both sides} \\
\dfrac{y^2}{2} &= \dfrac{x^2}{2} + C &&\text{put } x = 0 \text{ and } y = 3 \text{ in} \\
\dfrac{9}{2} &= 0 + C &&\text{add} \\
\mathbf{4.5} &= C
\end{aligned}$$

$$\begin{aligned}
\dfrac{y^2}{2} &= \dfrac{x^2}{2} + 4.5 &&\text{multiply both sides by 2} \\
y^2 &= x^2 + 9 &&\text{take the square root} \\
y &= \mathbf{\sqrt{x^2 + 9}}
\end{aligned}$$

We take the positive root, because $y$ starts at $+3$. At $x = 4$ it gives $\sqrt{25} = 5$.

The line $y^2 = x^2 + 9$ is called an **implicit** solution, because $y$ is not alone in it. The last line is **explicit**: $y$ stands by itself.

![The curve from 0, 3 through 4, 5, with the slope 0.8 drawn at 4, 5.](../../images/ode-ex21.svg)

## Worked example 2: where the ln turns into an e
<!-- bite: e02f7f85-209d-4bb4-b081-55dbcabc87d7 -->

Solve $\dfrac{dy}{dx} = 2xy$, with $y = 3$ at $x = 0$.

**What we know:** $\dfrac{dy}{dx} = 2xy$, $y(0) = 3$. **What we want:** $y = ?$

$$\begin{aligned}
\dfrac{dy}{dx} &= 2xy &&\text{divide both sides by } y \\
\dfrac{1}{y}\,\dfrac{dy}{dx} &= 2x &&\text{multiply both sides by } dx \\
\dfrac{1}{y}\,dy &= 2x\,dx &&\text{integrate both sides} \\
\ln y &= x^2 + C &&\text{raise } e \text{ to both sides} \\
y &= e^{x^2 + C} &&\text{split the power} \\
y &= e^{C} \times e^{x^2} &&\text{call } e^{C} \text{ by a new name, } A \\
y &= Ae^{x^2}
\end{aligned}$$

$e^C$ is only a number, so we give it a shorter name. Now the starting value:

$$\begin{aligned}
y &= Ae^{x^2} &&\text{put } x = 0 \text{ and } y = 3 \text{ in} \\
3 &= Ae^{0} &&\text{work out the power} \\
3 &= A \times 1 &&\text{multiply} \\
\mathbf{3} &= A
\end{aligned}$$

So $\mathbf{y = 3e^{x^2}}$. Look at how the constant ended up **multiplying**, not adding. That is why it must come in at the right moment.

![The curve 3 e to the x squared rises from 3 at 0 to 8.15 at 1.](../../images/ode-ex22.svg)

## Worked example 3: a solution that blows up
<!-- bite: e5f20666-d45f-46e3-9fa2-e3446af43a39 -->

Solve $\dfrac{dy}{dx} = y^2$, with $y = 1$ at $x = 0$.

**What we know:** $\dfrac{dy}{dx} = y^2$, $y(0) = 1$. **What we want:** $C = ?$, and $y = ?$

$$\begin{aligned}
\dfrac{dy}{dx} &= y^2 &&\text{divide both sides by } y^2 \\
\dfrac{1}{y^2}\,\dfrac{dy}{dx} &= 1 &&\text{multiply both sides by } dx \\
\dfrac{1}{y^2}\,dy &= dx &&\text{integrate both sides} \\
-\dfrac{1}{y} &= x + C &&\text{put } x = 0 \text{ and } y = 1 \text{ in} \\
-1 &= 0 + C &&\text{add} \\
\mathbf{-1} &= C
\end{aligned}$$

$$\begin{aligned}
-\dfrac{1}{y} &= x - 1 &&\text{multiply both sides by } -1 \\
\dfrac{1}{y} &= 1 - x &&\text{turn both sides upside down} \\
y &= \mathbf{\dfrac{1}{1 - x}}
\end{aligned}$$

At $x = 0.5$ it is 2. At $x = 0.9$ it is 10. At $x = 1$ it is gone through the roof, because we would divide by zero. The equation looks innocent, but its solution only lives up to $x = 1$.

**Your turn.** Solve the same equation with $y = 2$ at $x = 0$. Where does it blow up?

<details><summary>Check</summary>

**What we know:** $-\dfrac1y = x + C$, $y(0) = 2$. **What we want:** $C = ?$, and the place $x = ?$

$$\begin{aligned}
-\dfrac{1}{y} &= x + C &&\text{put } x = 0 \text{ and } y = 2 \text{ in} \\
-0.5 &= 0 + C &&\text{add} \\
\mathbf{-0.5} &= C
\end{aligned}$$

$$\begin{aligned}
-\dfrac{1}{y} &= x - 0.5 &&\text{multiply both sides by } -1 \\
\dfrac{1}{y} &= 0.5 - x &&\text{turn both sides upside down} \\
y &= \mathbf{\dfrac{1}{0.5 - x}}
\end{aligned}$$

It blows up at $x = 0.5$. It started higher, so it got there sooner.

</details>

![The curve 1 over 1 minus x climbs from 1 past 2 at 0.5 and never reaches the dashed line at x = 1.](../../images/ode-ex23.svg)

## The solution you can lose
<!-- bite: 2b7fd3f3-5548-4ce4-8dfe-a46176ae3242 -->

In example 3 we divided by $y^2$. That is only allowed if $y$ is not zero. So what about $y = 0$?

Put it into $\dfrac{dy}{dx} = y^2$. The left side is 0, because a flat line doesn't change. The right side is $0^2 = 0$. They agree! So $y = 0$ is a solution, and no value of $C$ in $-\dfrac1y = x + C$ will ever give it to you.

A solution that stays at one value for ever is called an **equilibrium solution**. To find them, look at what you divide by, $g(y)$, and solve $g(y) = 0$ **before** you divide.

Control engineers love these lines. They are the places where a system can rest.

![Several solutions of y prime = y squared around the flat line y = 0, which is thick.](../../images/ode-lost.svg)

## When it won't separate: homogeneous equations
<!-- bite: 7757918b-431e-4194-b771-17b820d43a7d -->

$\dfrac{dy}{dx} = \dfrac{x + y}{x}$ won't separate, because of the plus. But it has another kind of order. Divide the top and the bottom by $x$, and it becomes $1 + \dfrac{y}{x}$. The slope doesn't care about $x$ or $y$ alone. It only cares about their **ratio**.

> **A first-order equation is homogeneous if it can be written as $\dfrac{dy}{dx} = F\!\left(\dfrac{y}{x}\right)$, a function of the ratio $\dfrac{y}{x}$ only.**

**The quick test:** every term, above and below, must have the same total power. In $\dfrac{x^2 + y^2}{xy}$ each term has power 2, and $xy$ counts as $1 + 1 = 2$. It passes. In $\dfrac{x^2 + y}{x}$ the powers are 2, 1 and 1. It fails.

**Careful:** the last lesson used the same word for a linear equation with 0 on the right. That is another meaning. The books gave one name to two children.

![Short slope lines on a grid. Along each straight line from the origin all of them point the same way.](../../images/ode-rays.svg)

## The trick: y = vx
<!-- bite: 82a3ed13-4f13-4301-b0da-025deb0f7e6c -->

The slope only cares about the ratio, so give the ratio its own name: $v = \dfrac{y}{x}$. Then $y = vx$, and we need $\dfrac{dy}{dx}$ in terms of $v$. Both $v$ and $x$ change, so use the product rule:

$$\begin{aligned}
y &= vx &&\text{differentiate with the product rule} \\
\dfrac{dy}{dx} &= v \times 1 + x\,\dfrac{dv}{dx} &&\text{multiply} \\
\dfrac{dy}{dx} &= v + x\,\dfrac{dv}{dx}
\end{aligned}$$

**The steps:**

1. Put $y = vx$ on the right side. All the $x$ cancel. If they don't, it wasn't homogeneous.
2. Put $v + x\dfrac{dv}{dx}$ on the left.
3. Take $v$ from both sides. What is left **always** separates.
4. Solve for $v$.
5. Put $v = \dfrac{y}{x}$ back. An answer in $v$ is not an answer.

![A rectangle with sides v and x and area y. When both sides grow, two strips are added: v times the growth of x, and x times the growth of v.](../../images/ode-vx.svg)

## Worked example 4: the plus that wouldn't separate
<!-- bite: a5c8a4c9-dfdf-408b-bbe4-802139836102 -->

Solve $\dfrac{dy}{dx} = \dfrac{x + y}{x}$, with $y = 2$ at $x = 1$.

**What we know:** each term has power 1, so it is homogeneous; $y(1) = 2$. **What we want:** $v = ?$, and $y = ?$

$$\begin{aligned}
\dfrac{dy}{dx} &= \dfrac{x + y}{x} &&\text{put } y = vx \text{ on the right} \\
\dfrac{dy}{dx} &= \dfrac{x + vx}{x} &&\text{divide each term by } x \\
\dfrac{dy}{dx} &= 1 + v &&\text{put } v + x\dfrac{dv}{dx} \text{ on the left} \\
v + x\,\dfrac{dv}{dx} &= 1 + v &&\text{take } v \text{ from both sides} \\
x\,\dfrac{dv}{dx} &= 1 &&\text{divide both sides by } x \\
\dfrac{dv}{dx} &= \dfrac{1}{x} &&\text{integrate both sides} \\
v &= \ln x + C
\end{aligned}$$

At the start $x = 1$ and $y = 2$, so $v = 2$. Since $\ln 1 = 0$, that makes $C = 2$:

$$\begin{aligned}
v &= \ln x + 2 &&\text{put } v = \dfrac{y}{x} \text{ back} \\
\dfrac{y}{x} &= \ln x + 2 &&\text{multiply both sides by } x \\
y &= \mathbf{x\ln x + 2x}
\end{aligned}$$

At $x = 2$ this is $1.386 + 4 = 5.386$.

![The curve x ln x plus 2x from 1, 2 to 2, 5.386.](../../images/ode-ex24.svg)

## Worked example 5: squares above, a product below
<!-- bite: 3fd751bc-2dbe-4c96-80c3-54bac5a07193 -->

Solve $\dfrac{dy}{dx} = \dfrac{x^2 + y^2}{xy}$, with $y = 2$ at $x = 1$.

**What we know:** each term has power 2; $y(1) = 2$. **What we want:** $C = ?$, and $y = ?$

$$\begin{aligned}
\dfrac{dy}{dx} &= \dfrac{x^2 + y^2}{xy} &&\text{put } y = vx \text{ on the right} \\
\dfrac{dy}{dx} &= \dfrac{x^2 + v^2x^2}{vx^2} &&\text{divide each term by } x^2 \\
\dfrac{dy}{dx} &= \dfrac{1 + v^2}{v} &&\text{split the fraction} \\
\dfrac{dy}{dx} &= \dfrac{1}{v} + v &&\text{put } v + x\dfrac{dv}{dx} \text{ on the left} \\
v + x\,\dfrac{dv}{dx} &= \dfrac{1}{v} + v &&\text{take } v \text{ from both sides} \\
x\,\dfrac{dv}{dx} &= \dfrac{1}{v}
\end{aligned}$$

It separates, as promised:

$$\begin{aligned}
x\,\dfrac{dv}{dx} &= \dfrac{1}{v} &&\text{multiply both sides by } v \\
v\,x\,\dfrac{dv}{dx} &= 1 &&\text{divide both sides by } x \\
v\,\dfrac{dv}{dx} &= \dfrac{1}{x} &&\text{multiply both sides by } dx \\
v\,dv &= \dfrac{1}{x}\,dx &&\text{integrate both sides} \\
\dfrac{v^2}{2} &= \ln x + C &&\text{put } x = 1 \text{ and } v = 2 \text{ in} \\
2 &= 0 + C &&\text{add} \\
\mathbf{2} &= C
\end{aligned}$$

$$\begin{aligned}
\dfrac{v^2}{2} &= \ln x + 2 &&\text{multiply both sides by 2} \\
v^2 &= 2\ln x + 4 &&\text{put } v = \dfrac{y}{x} \text{ back} \\
\dfrac{y^2}{x^2} &= 2\ln x + 4 &&\text{multiply both sides by } x^2 \\
y^2 &= x^2(2\ln x + 4) &&\text{take the square root} \\
y &= \mathbf{x\sqrt{2\ln x + 4}}
\end{aligned}$$

![The curve x times the root of 2 ln x plus 4, from 1, 2 to 2, 4.642.](../../images/ode-ex25.svg)

## Worked example 6: a square of the ratio
<!-- bite: 4b73d227-2d8a-478b-8a4c-c1920b178bcd -->

Solve $\dfrac{dy}{dx} = \dfrac{y}{x} + \dfrac{y^2}{x^2}$, with $y = 1$ at $x = 1$.

**What we know:** only the ratio $\dfrac{y}{x}$ appears; $y(1) = 1$, so $v = 1$ at $x = 1$. **What we want:** $C = ?$, and $y = ?$

$$\begin{aligned}
\dfrac{dy}{dx} &= \dfrac{y}{x} + \dfrac{y^2}{x^2} &&\text{write } v \text{ for } \dfrac{y}{x} \\
\dfrac{dy}{dx} &= v + v^2 &&\text{put } v + x\dfrac{dv}{dx} \text{ on the left} \\
v + x\,\dfrac{dv}{dx} &= v + v^2 &&\text{take } v \text{ from both sides} \\
x\,\dfrac{dv}{dx} &= v^2 &&\text{divide both sides by } v^2 \\
\dfrac{x}{v^2}\,\dfrac{dv}{dx} &= 1 &&\text{divide both sides by } x \\
\dfrac{1}{v^2}\,\dfrac{dv}{dx} &= \dfrac{1}{x} &&\text{multiply both sides by } dx \\
\dfrac{1}{v^2}\,dv &= \dfrac{1}{x}\,dx &&\text{integrate both sides} \\
-\dfrac{1}{v} &= \ln x + C &&\text{put } x = 1 \text{ and } v = 1 \text{ in} \\
-1 &= 0 + C &&\text{add} \\
\mathbf{-1} &= C
\end{aligned}$$

$$\begin{aligned}
-\dfrac{1}{v} &= \ln x - 1 &&\text{multiply both sides by } -1 \\
\dfrac{1}{v} &= 1 - \ln x &&\text{turn both sides upside down} \\
v &= \dfrac{1}{1 - \ln x} &&\text{put } v = \dfrac{y}{x} \text{ back} \\
\dfrac{y}{x} &= \dfrac{1}{1 - \ln x} &&\text{multiply both sides by } x \\
y &= \mathbf{\dfrac{x}{1 - \ln x}}
\end{aligned}$$

At $x = 2$ it gives 6.518. And it blows up where $\ln x = 1$, which is at $x = e = 2.718$.

![The curve x over 1 minus ln x from 1, 1 through 2, 6.518, climbing towards a dashed line at x = 2.718.](../../images/ode-ex26.svg)

## Common pitfalls
<!-- bite: 235df8b4-4f1f-4040-bbdf-02e92a832137 -->

1. **Adding $C$ at the end.** In example 2 that would give $e^{x^2} + 3$. Try it in the equation: it fails.
2. **Separating a sum.** $\dfrac{dy}{dx} = x + y$ can't be separated.
3. **Leaving $dy$ below.** $dy$ and $dx$ must both be on top.
4. **Forgetting $x\dfrac{dv}{dx}$.** If $y = vx$, the slope is not just $v$.
5. **Stopping at $v$.** Put $\dfrac{y}{x}$ back.
6. **Losing the flat solution** when you divide by something that can be zero.

## Check your understanding
<!-- bite: a677f54a-2f1f-47b1-830d-f57a0b5b74ba -->

1. <!-- q: mcq id="4b1e3153" -->
   Which of these equations are separable? Choose all that apply.

   - [x] $y' = x^2y$
   - [ ] $y' = x + y$
   - [x] $y' = \dfrac{e^x}{y}$
   - [x] $y' = 5y$

   <details><summary>Answer</summary>

   The first, third and fourth. Each is something of $x$ times something of $y$, and in $5y$ the $x$ part is just the number 5. In $x + y$ the two are added, and they can't be moved apart.

   </details>

2. <!-- q: mcq id="34c160c8" -->
   Which equation is homogeneous, in the sense that the slope depends only on $\dfrac{y}{x}$?

   - [ ] $y' = \dfrac{x + y^2}{x}$
   - [x] $y' = \dfrac{3x - y}{x + 2y}$
   - [ ] $y' = \dfrac{xy}{x + 1}$

   <details><summary>Answer</summary>

   The second. All its terms have power 1. In the first there is a power of 2 beside a power of 1, and in the third the powers are 2, 1 and 0.

   </details>

3. <!-- q: gap id="d9c0a736" answers="vx;v" -->
   To solve a homogeneous first-order equation, put $y =$ ___. Then $\dfrac{dy}{dx}$ becomes ___ $+\; x\dfrac{dv}{dx}$.

   <details><summary>Answer</summary>

   $y = vx$, and $\dfrac{dy}{dx} = v + x\dfrac{dv}{dx}$, from the product rule.

   </details>

4. <!-- q: open id="60db4e5a" -->
   A student solves $\dfrac{dy}{dx} = y$ and writes $\ln y = x$, so $y = e^x + C$. What went wrong?

   <details><summary>Answer</summary>

   The constant came in too late. It belongs in the line where we integrate: $\ln y = x + C$. Then $y = e^{x + C} = Ae^x$, so the constant multiplies. The student's $e^x + C$ fails the check: its slope is $e^x$, but $y$ is $e^x + C$.

   </details>

## Check your understanding: worked problems
<!-- bite: 9f04c69c-13b6-4bdf-b75d-e740e5515350 -->

1. <!-- q: exact id="465acb18" answer="5" -->
   Solve $\dfrac{dy}{dx} = \dfrac{x}{y}$ with $y = 4$ at $x = 0$. What is $y$ at $x = 3$?

   <details><summary>Answer</summary>

   **What we know:** $\dfrac{dy}{dx} = \dfrac{x}{y}$, $y(0) = 4$. **What we want:** $C = ?$, and $y = ?$ at $x = 3$

   $$\begin{aligned}
   y\,dy &= x\,dx &&\text{integrate both sides} \\
   \dfrac{y^2}{2} &= \dfrac{x^2}{2} + C &&\text{put } x = 0 \text{ and } y = 4 \text{ in} \\
   8 &= 0 + C &&\text{add} \\
   8 &= C
   \end{aligned}$$

   $$\begin{aligned}
   \dfrac{y^2}{2} &= \dfrac{x^2}{2} + 8 &&\text{multiply both sides by 2} \\
   y^2 &= x^2 + 16 &&\text{put } x = 3 \text{ in} \\
   y^2 &= 9 + 16 &&\text{add} \\
   y^2 &= 25 &&\text{take the square root} \\
   y &= \mathbf{5}
   \end{aligned}$$

   </details>

2. <!-- q: exact id="1d9848d6" answer="14.778112" sigfigs="3" -->
   Solve $\dfrac{dy}{dx} = 4xy$ with $y = 2$ at $x = 0$. What is $y$ at $x = 1$? Give 3 significant figures or more.

   <details><summary>Answer</summary>

   **What we know:** $\dfrac{dy}{dx} = 4xy$, $y(0) = 2$. **What we want:** $A = ?$, and $y = ?$ at $x = 1$

   $$\begin{aligned}
   \dfrac{1}{y}\,dy &= 4x\,dx &&\text{integrate both sides} \\
   \ln y &= 2x^2 + C &&\text{raise } e \text{ to both sides} \\
   y &= e^{2x^2 + C} &&\text{split the power, and write } A \text{ for } e^C \\
   y &= Ae^{2x^2}
   \end{aligned}$$

   At $x = 0$ the power is 0 and $e^0 = 1$, so $A = 2$.

   $$\begin{aligned}
   y &= 2e^{2x^2} &&\text{put } x = 1 \text{ in} \\
   y &= 2e^{2} &&\text{work out the power} \\
   y &= 2 \times 7.389 &&\text{multiply} \\
   y &= \mathbf{14.78}
   \end{aligned}$$

   </details>

3. <!-- q: exact id="9289e30f" answer="0.25" accept="1/4" -->
   The solution of $\dfrac{dy}{dx} = y^2$ with $y = 4$ at $x = 0$ blows up. At which $x$?

   <details><summary>Answer</summary>

   **What we know:** $-\dfrac{1}{y} = x + C$, $y(0) = 4$. **What we want:** $C = ?$, and the place $x = ?$

   $$\begin{aligned}
   -\dfrac{1}{y} &= x + C &&\text{put } x = 0 \text{ and } y = 4 \text{ in} \\
   -0.25 &= 0 + C &&\text{add} \\
   -0.25 &= C
   \end{aligned}$$

   So $y = \dfrac{1}{0.25 - x}$, and the bottom is zero at $x = \mathbf{0.25}$.

   </details>

4. <!-- q: exact id="15602642" answer="15.295837" sigfigs="3" -->
   Solve $\dfrac{dy}{dx} = \dfrac{x + y}{x}$ with $y = 4$ at $x = 1$. What is $y$ at $x = 3$? Use $\ln 3 = 1.0986$, and give 3 significant figures or more.

   <details><summary>Answer</summary>

   **What we know:** with $y = vx$ the equation becomes $x\dfrac{dv}{dx} = 1$; at $x = 1$, $v = 4$. **What we want:** $C = ?$, and $y = ?$ at $x = 3$

   $$\begin{aligned}
   x\,\dfrac{dv}{dx} &= 1 &&\text{divide both sides by } x \\
   \dfrac{dv}{dx} &= \dfrac{1}{x} &&\text{integrate both sides} \\
   v &= \ln x + C &&\text{put } x = 1 \text{ and } v = 4 \text{ in} \\
   4 &= 0 + C &&\text{add} \\
   4 &= C
   \end{aligned}$$

   $$\begin{aligned}
   \dfrac{y}{x} &= \ln x + 4 &&\text{multiply both sides by } x \\
   y &= x(\ln x + 4) &&\text{put } x = 3 \text{ in} \\
   y &= 3 \times (1.0986 + 4) &&\text{add in the bracket} \\
   y &= 3 \times 5.0986 &&\text{multiply} \\
   y &= \mathbf{15.30}
   \end{aligned}$$

   </details>

5. <!-- q: exact id="b62f6ef6" answer="3" -->
   The equation $\dfrac{dy}{dx} = y - 3$ has one solution that never changes. At which value of $y$ does it stay?

   <details><summary>Answer</summary>

   **What we know:** a flat solution has $\dfrac{dy}{dx} = 0$. **What we want:** $y = ?$

   $$\begin{aligned}
   \dfrac{dy}{dx} &= y - 3 &&\text{put } \dfrac{dy}{dx} = 0 \text{ in} \\
   0 &= y - 3 &&\text{add 3 to both sides} \\
   \mathbf{3} &= y
   \end{aligned}$$

   </details>

## Flashcards
<!-- bite: 036dc567-d969-49a1-86e8-689a78ee476a -->

1. <!-- card: id="4a293bcc" --> When is a first-order equation separable?

   <details><summary>Answer</summary>

   When it can be written as $\dfrac{dy}{dx} = f(x)\,g(y)$, something of $x$ **times** something of $y$.

   </details>

2. <!-- card: id="8bf462c5" --> What is the integral of $\dfrac{1}{y}$?

   <details><summary>Answer</summary>

   $\ln y$ for positive $y$, and $\ln|y|$ in general.

   </details>

3. <!-- card: id="e82b54af" --> When must $C$ be written?

   <details><summary>Answer</summary>

   In the very line where you integrate.

   </details>

4. <!-- card: id="0163b554" --> What is the quick test for a homogeneous first-order equation?

   <details><summary>Answer</summary>

   Every term above and below has the same total power, so that only $\dfrac{y}{x}$ matters.

   </details>

5. <!-- card: id="e9cb6ad7" --> If $y = vx$, what is $\dfrac{dy}{dx}$?

   <details><summary>Answer</summary>

   $v + x\dfrac{dv}{dx}$, from the product rule.

   </details>

## Practice — independent task
<!-- bite: 6e062bbe-73f1-449b-bd88-913f87bae39f -->

1. On paper, draw axes from $-3$ to $3$ both ways.
2. At every whole-number point, draw a short line with the slope $\dfrac{x}{y}$. Leave out $y = 0$.
3. Start at $(0, 1)$ and draw a curve that follows the short lines.
4. Solve the equation from that starting point, and mark four points of your formula on the drawing.

**Done when:** your formula's points lie on the curve that you drew by eye, and you can say what happens near $y = 0$.

## Before moving on
<!-- bite: 80979ae8-f2f3-4ebe-81e7-4f0cc8e9f890 -->

You are done when you can, with the lesson closed:

- [ ] Tell a separable equation from one that isn't.
- [ ] Solve one from start to finish, with $C$ in the right line.
- [ ] Find the flat solutions.
- [ ] Use $y = vx$, and come back to $y$ at the end.

$\dfrac{dy}{dx} = x + y$ has beaten both methods: it doesn't separate, and the slope depends on more than the ratio $\dfrac{y}{x}$. It is a very common kind, though. **Next:** [[mathematics/06-calculus/05-ode/03-first-order-odes-2|First-Order ODEs 2]], where one clever multiplication solves all of that kind.

## Related
<!-- bite: bed0c92b-3d7f-497c-bb98-1a791ec60983 -->

- [[mathematics/06-calculus/05-ode/12-first-order-non-linear-equations|First-Order Non-Linear Equations]]: more about resting places and scaling
- [[physics/14-damping-resonance-and-transients|Damping, Resonance and Transients]]: where $e^{-\gamma t}$ appears in a swing

## About this lesson
<!-- bite: c0f513ff-ae28-4677-989a-5e164c09e214 -->

**Level:** Beginner in ODEs. **Covers:** separable equations, implicit and explicit solutions, lost solutions, homogeneous first-order equations and the substitution $y = vx$. Part 1 of 3 on first-order ODEs, from the GEG 219 (Ordinary Differential Equations) outline. Every worked number is checked, and every picture drawn, by `scripts/diagrams/ode_lessons.py`.
