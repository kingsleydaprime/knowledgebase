---
id: 03d1d391-0650-4064-b0de-c951fa6316af
---

# Constant Coefficients 2: Variation of Parameters and the D-Operator

**Variation of parameters finds a particular solution without any guessing.**

## Before you start
<!-- bite: 30872e39-d966-4285-a65d-82698a76868d -->

- You can find $y_h$ from the characteristic equation, and you know when a guess clashes: [[mathematics/06-calculus/05-ode/06-constant-coefficients-1|Constant Coefficients 1]].
- You can work out a Wronskian, and you know what $D$ means: [[mathematics/06-calculus/05-ode/05-higher-order-linear-equations|Higher-Order Linear Equations]].
- You can integrate simple functions, such as $\dfrac1x$ and $\tan x$: [[mathematics/06-calculus/03-calculus-2/01-integration-by-parts|Integration by Parts]].

**After this lesson you will be able to:**

1. Find $y_p$ for any right side you can integrate.
2. Find $y_p$ quickly with the D-operator rules.
3. Choose the best of the three methods.

## Two more ways to the same place
<!-- bite: 5d15ecd2-a6e6-4777-afaf-833fbbc0b13a -->

Guessing is fast, but its table is short. Look at this one:

$$y'' + y = \dfrac{1}{\cos x}$$

What would you guess? Differentiate $\dfrac{1}{\cos x}$, and something new comes out every time. The guess would never end.

So here are two more tools:

1. **Variation of parameters** works for every right side. The price is two integrals.
2. **The D-operator** works for the same short list as guessing. But it is much quicker, and a clash doesn't scare it.

Both give only $y_p$. You still need $y_h$ from the last lesson, and the constants still come last.

![Three roads to the same y p: guess, vary the constants, and the D-operator.](../../images/ode-roads.svg)

## Think of it like this
<!-- bite: b7c94246-c187-4579-ad16-5e2cbdc25b9f -->

You are playing music from a phone through a speaker with two knobs, bass and treble. In $y_h = C_1y_1 + C_2y_2$, the two knobs are set once, and then nobody touches them.

But today there is noise from outside, and it changes all the time. So let somebody **turn the knobs while the music plays**. Then $C_1$ and $C_2$ are not numbers any more. They become functions, $u_1(x)$ and $u_2(x)$.

> **In the method of variation of parameters, the constants in $y_h$ are replaced by functions, and these are chosen so that $y_p = u_1y_1 + u_2y_2$ gives the right side.**

Where it stops matching: you turn a knob by ear. Here two equations tell us exactly how fast to turn.

![Two knobs. Above, both stand still at C1 and C2. Below, both turn with time as u1 of x and u2 of x.](../../images/ode-knobs.svg)

## How fast must the knobs turn?
<!-- bite: 5e07450c-3347-4db0-82e2-3d79fdcc45eb -->

Put $y_p = u_1y_1 + u_2y_2$ into $y'' + py' + qy = g$. Its slope has four terms:

$$y_p' = u_1y_1' + u_2y_2' + \underbrace{u_1'y_1 + u_2'y_2}_{\text{make this } 0}$$

We have two unknown functions and only one equation, so we are free to add a second condition. We choose the one that makes life easy: the marked part is 0.

Differentiate once more, and put everything in. $y_1$ and $y_2$ are solutions, so all their terms vanish. Only this is left:

$$u_1'y_1 + u_2'y_2 = 0 \qquad\text{and}\qquad u_1'y_1' + u_2'y_2' = g$$

Two small equations for $u_1'$ and $u_2'$. Solve them, and you divide by $y_1y_2' - y_1'y_2$. Our old friend, the Wronskian!

![A table of the two conditions. The first row, with the functions, adds up to 0. The second row, with the slopes, adds up to g.](../../images/ode-twocond.svg)

## Variation of parameters on one page
<!-- bite: 16c81d99-55ec-46d2-b958-e52ad7df4ec5 -->

1. **Standard form.** Divide, so that $y''$ stands alone. Only then read off $g$.
2. **Find** $y_1$ and $y_2$ from the characteristic equation.
3. **Wronskian:** $W = y_1y_2' - y_1'y_2$.
4. **The two speeds:**

$$u_1' = -\dfrac{y_2\,g}{W} \qquad\qquad u_2' = \dfrac{y_1\,g}{W}$$

5. **Integrate both.** Leave out the $+\,C$: you need only one $y_p$.
6. **Put together:** $y_p = u_1y_1 + u_2y_2$.

**Two traps.** The minus belongs to $u_1$. And each $u$ takes the **other** function: $u_1'$ has $y_2$ in it.

![Six boxes in a row: standard form, y1 and y2, the Wronskian, the two speeds, integrate, put together.](../../images/ode-varlist.svg)

## Worked example 1: a question we can also guess
<!-- bite: 2e89ef47-bafa-47d4-88bb-f43903b97f6d -->

Find a $y_p$ for $y'' - 3y' + 2y = e^{3x}$.

**What we know:** $r^2 - 3r + 2 = 0$ gives $r = 1$ and $r = 2$, so $y_1 = e^x$, $y_2 = e^{2x}$, and $g = e^{3x}$. **What we want:** $W = ?$, $u_1 = ?$, $u_2 = ?$, $y_p = ?$

$$\begin{aligned}
W &= y_1y_2' - y_1'y_2 &&\text{put the functions in} \\
W &= e^x \times 2e^{2x} - e^x \times e^{2x} &&\text{multiply} \\
W &= 2e^{3x} - e^{3x} &&\text{subtract} \\
W &= \mathbf{e^{3x}}
\end{aligned}$$

$$\begin{aligned}
u_1' &= -\dfrac{y_2\,g}{W} &&\text{put the functions in} \\
u_1' &= -\dfrac{e^{2x}\,e^{3x}}{e^{3x}} &&\text{cancel } e^{3x} \\
u_1' &= -e^{2x} &&\text{integrate} \\
u_1 &= \mathbf{-\tfrac12e^{2x}}
\end{aligned}$$

$$\begin{aligned}
u_2' &= \dfrac{y_1\,g}{W} &&\text{put the functions in} \\
u_2' &= \dfrac{e^x\,e^{3x}}{e^{3x}} &&\text{cancel } e^{3x} \\
u_2' &= e^x &&\text{integrate} \\
u_2 &= \mathbf{e^x}
\end{aligned}$$

$$\begin{aligned}
y_p &= u_1y_1 + u_2y_2 &&\text{put everything in} \\
y_p &= -\tfrac12e^{2x}\,e^x + e^x\,e^{2x} &&\text{multiply} \\
y_p &= -\tfrac12e^{3x} + e^{3x} &&\text{collect like terms} \\
y_p &= \mathbf{\tfrac12e^{3x}}
\end{aligned}$$

The guess $Ae^{3x}$ gives the same: $9A - 9A + 2A = 1$, so $A = \tfrac12$. Good, the two methods agree.

![The two parts u1 y1 and u2 y2 and their sum, one half of e to the 3x.](../../images/ode-ex71.svg)

## Worked example 2: the one nobody could guess
<!-- bite: bdc3cdb0-8817-4893-a68e-d6a4ec0e68f6 -->

Solve $y'' + y = \dfrac{1}{\cos x}$, for $x$ between 0 and $\dfrac{\pi}{2}$.

**What we know:** $r^2 + 1 = 0$ gives $r = \pm i$, so $y_1 = \cos x$, $y_2 = \sin x$, and $g = \dfrac{1}{\cos x}$. **What we want:** $W = ?$, $u_1 = ?$, $u_2 = ?$, $y = ?$

$$\begin{aligned}
W &= y_1y_2' - y_1'y_2 &&\text{put the functions in} \\
W &= \cos x\cos x - (-\sin x)\sin x &&\text{multiply} \\
W &= \cos^2x + \sin^2x &&\text{use } \cos^2 + \sin^2 = 1 \\
W &= \mathbf{1}
\end{aligned}$$

$$\begin{aligned}
u_1' &= -\dfrac{y_2\,g}{W} &&\text{put the functions in} \\
u_1' &= -\dfrac{\sin x}{\cos x} &&\text{integrate} \\
u_1 &= \mathbf{\ln(\cos x)}
\end{aligned}$$

$$\begin{aligned}
u_2' &= \dfrac{y_1\,g}{W} &&\text{put the functions in} \\
u_2' &= \dfrac{\cos x}{\cos x} &&\text{cancel} \\
u_2' &= 1 &&\text{integrate} \\
u_2 &= \mathbf{x}
\end{aligned}$$

So $y_p = \cos x\,\ln(\cos x) + x\sin x$, and the whole answer is

$$\mathbf{y = C_1\cos x + C_2\sin x + \cos x\,\ln(\cos x) + x\sin x}$$

Honestly, who would have guessed that? At $x = 1$, $y_p$ is $-0.333 + 0.841 = 0.509$ (from the full figures).

![The curve cos x times ln of cos x + x sin x, from 0 through 0.509 at x = 1.](../../images/ode-ex72.svg)

## Worked example 3: divide first
<!-- bite: 019258a7-197c-4446-9c42-855162e15e60 -->

Find a $y_p$ for $2y'' + 8y' + 8y = 6e^{-2x}$.

There is a 2 in front of $y''$. Divide everything by it: $y'' + 4y' + 4y = 3e^{-2x}$.

**What we know:** $r = -2$ twice, so $y_1 = e^{-2x}$, $y_2 = xe^{-2x}$, $W = e^{-4x}$, and $g = 3e^{-2x}$ (**not** 6). **What we want:** $u_1 = ?$, $u_2 = ?$, $y_p = ?$

$$\begin{aligned}
u_1' &= -\dfrac{y_2\,g}{W} &&\text{put the functions in} \\
u_1' &= -\dfrac{xe^{-2x} \times 3e^{-2x}}{e^{-4x}} &&\text{cancel } e^{-4x} \\
u_1' &= -3x &&\text{integrate} \\
u_1 &= \mathbf{-1.5x^2}
\end{aligned}$$

$$\begin{aligned}
u_2' &= \dfrac{y_1\,g}{W} &&\text{put the functions in} \\
u_2' &= \dfrac{e^{-2x} \times 3e^{-2x}}{e^{-4x}} &&\text{cancel } e^{-4x} \\
u_2' &= 3 &&\text{integrate} \\
u_2 &= \mathbf{3x}
\end{aligned}$$

$$\begin{aligned}
y_p &= u_1y_1 + u_2y_2 &&\text{put everything in} \\
y_p &= -1.5x^2e^{-2x} + 3x \times xe^{-2x} &&\text{multiply} \\
y_p &= -1.5x^2e^{-2x} + 3x^2e^{-2x} &&\text{collect like terms} \\
y_p &= \mathbf{1.5x^2e^{-2x}}
\end{aligned}$$

Here a guess would clash twice, and you would need an $x^2$. This method puts it there by itself.

**Your turn.** What would $y_p$ be if you forgot to divide, and used $g = 6e^{-2x}$?

<details><summary>Check</summary>

Both $u$'s would be twice as big, so $y_p = 3x^2e^{-2x}$. That is double the right answer, and it fails the check.

</details>

![The curve 1.5 x squared e to the minus 2x. It is highest at x = 1, where it is 0.203.](../../images/ode-ex73.svg)

## The D-operator as algebra
<!-- bite: e024a136-a76c-4316-9fbb-d130a45f7335 -->

Remember $D$, the letter for "differentiate"? Now treat it like an ordinary letter:

$$y'' + 3y' + 2y = (D^2 + 3D + 2)y = (D + 1)(D + 2)y$$

This is allowed when the coefficients are constant. Write $F(D)$ for the whole polynomial. Then $F(D)y = g$, and we "divide":

$$y_p = \dfrac{1}{F(D)}\,g$$

> **The inverse operator $\dfrac{1}{F(D)}$ gives back a function that $F(D)$ turns into $g$.**

You can't really divide by "differentiate". It's only a way of asking: *which function would give $g$?* So $\dfrac1D$ means "integrate", because integrating undoes differentiating. The rest is four small rules, and that's the next bite.

![F of D takes y p to g. The arrow back, from g to y p, is 1 over F of D.](../../images/ode-inverse.svg)

## The D-operator on one page
<!-- bite: 2f10412f-01dd-4bcd-99cb-71d70960a930 -->

| $g$ | $y_p = \dfrac{1}{F(D)}\,g$ |
| :--- | :--- |
| $ke^{ax}$ | put $a$ for $D$: $\dfrac{ke^{ax}}{F(a)}$ |
| $e^{ax}\,V(x)$, or $F(a) = 0$ | pull $e^{ax}$ out, and shift: $e^{ax}\,\dfrac{1}{F(D + a)}\,V$ |
| $\sin kx$ or $\cos kx$ | put $-k^2$ for $D^2$, and leave a single $D$ |
| a polynomial | make the plain number of $F(D)$ a 1, then use $\dfrac{1}{1 + \Box} = 1 - \Box + \Box^2 - \dots$, and stop when the derivatives are 0 |

**Why they work.** Differentiate $e^{ax}$, and only an $a$ falls out, so $D$ acts like the number $a$. Differentiate $\sin kx$ twice, and $-k^2$ falls out, so $D^2$ acts like the number $-k^2$.

**A single $D$ left below?** Multiply above and below to get a $D^2$, as in example 6.

**Never** put $-k^2$ for $D$ alone. It is for $D^2$.

![Four rows: an exponential, a clash, a sine and a polynomial, each with what to do.](../../images/ode-drules.svg)

## Worked example 4: an exponential in one line
<!-- bite: 07f5a03f-433a-4c43-82e1-887fd7356387 -->

Find a $y_p$ for $y'' + 2y' + 3y = 22e^{2x}$.

**What we know:** $F(D) = D^2 + 2D + 3$, and $a = 2$. **What we want:** $F(2) = ?$, $y_p = ?$

$$\begin{aligned}
F(D) &= D^2 + 2D + 3 &&\text{put 2 for } D \\
F(2) &= 2^2 + 2 \times 2 + 3 &&\text{square the 2} \\
F(2) &= 4 + 2 \times 2 + 3 &&\text{multiply} \\
F(2) &= 4 + 4 + 3 &&\text{add} \\
F(2) &= \mathbf{11}
\end{aligned}$$

$$\begin{aligned}
y_p &= \dfrac{ke^{ax}}{F(a)} &&\text{put the values in} \\
y_p &= \dfrac{22e^{2x}}{11} &&\text{divide} \\
y_p &= \mathbf{2e^{2x}}
\end{aligned}$$

Finished. No $A$, no matching.

![e to the 2x goes backwards through the machine. It is divided by F of 2, which is 11.](../../images/ode-ex74.svg)

## Worked example 5: a clash, and it doesn't care
<!-- bite: d380e9c6-883b-4138-95bc-6c415455f960 -->

Find a $y_p$ for $y'' - 5y' + 6y = 4e^{2x}$.

**What we know:** $F(D) = (D - 2)(D - 3)$, and $a = 2$. But $F(2) = 0$, and we can't divide by 0! So use the shift rule with $V = 4$. **What we want:** $y_p = ?$

$$\begin{aligned}
y_p &= \dfrac{1}{(D - 2)(D - 3)}\,4e^{2x} &&\text{pull } e^{2x} \text{ out, and put } D + 2 \text{ for } D \\
y_p &= e^{2x}\,\dfrac{1}{D(D - 1)}\,4 &&\text{put 0 for } D \text{ in } D - 1 \\
y_p &= e^{2x}\,\dfrac{1}{D(-1)}\,4 &&\text{divide 4 by } -1 \\
y_p &= e^{2x}\,\dfrac1D\,(-4) &&\text{integrate, because of } \dfrac1D \\
y_p &= \mathbf{-4xe^{2x}}
\end{aligned}$$

Why may we put 0 for $D$ there? The slope of the plain number 4 is 0, so on 4 the letter $D$ does nothing. And look, the extra $x$ of the last lesson came out of the $\dfrac1D$ on its own.

![The curves e to the 2x and minus 4x e to the 2x.](../../images/ode-ex75.svg)

## Worked example 6: a sine
<!-- bite: 6727c848-f53d-45bf-ba15-4837d06eb85b -->

Find a $y_p$ for $y'' + 2y' + 5y = 17\sin 2x$.

**What we know:** $F(D) = D^2 + 2D + 5$ and $k = 2$, so put $-4$ for $D^2$. **What we want:** $y_p = ?$

$$\begin{aligned}
y_p &= \dfrac{1}{D^2 + 2D + 5}\,17\sin 2x &&\text{put } -4 \text{ for } D^2 \\
y_p &= \dfrac{1}{-4 + 2D + 5}\,17\sin 2x &&\text{add } -4 \text{ and 5} \\
y_p &= \dfrac{1}{1 + 2D}\,17\sin 2x &&\text{multiply above and below by } 1 - 2D \\
y_p &= \dfrac{1 - 2D}{1 - 4D^2}\,17\sin 2x &&\text{put } -4 \text{ for } D^2 \\
y_p &= \dfrac{1 - 2D}{17}\,17\sin 2x &&\text{cancel 17} \\
y_p &= (1 - 2D)\sin 2x &&\text{open the bracket: } D\sin 2x = 2\cos 2x \\
y_p &= \mathbf{\sin 2x - 4\cos 2x}
\end{aligned}$$

Now $D$ stands on top, where it is harmless: it only says "differentiate".

![The push 17 sin 2x and the answer sin 2x - 4 cos 2x, which is 4.12 high and comes later.](../../images/ode-ex76.svg)

## Worked example 7: a polynomial
<!-- bite: 704fb96a-ec13-4268-88ae-55f46e00b450 -->

Find a $y_p$ for $y'' + y' + y = x^2$.

**What we know:** $F(D) = 1 + (D + D^2)$, so the box is $D + D^2$. On $x^2$, $D^3$ and higher give 0, so we stop at $D^2$. **What we want:** $y_p = ?$

$$\begin{aligned}
y_p &= \dfrac{1}{1 + (D + D^2)}\,x^2 &&\text{use } 1 - \Box + \Box^2 \\
y_p &= (1 - (D + D^2) + (D + D^2)^2)\,x^2 &&\text{square, and keep only up to } D^2 \\
y_p &= (1 - (D + D^2) + D^2)\,x^2 &&\text{open the bracket} \\
y_p &= (1 - D - D^2 + D^2)\,x^2 &&\text{collect like terms} \\
y_p &= (1 - D)\,x^2 &&\text{differentiate: } Dx^2 = 2x \\
y_p &= \mathbf{x^2 - 2x}
\end{aligned}$$

**Check:** $y_p'' = 2$ and $y_p' = 2x - 2$. So $2 + 2x - 2 + x^2 - 2x = x^2$. Yes!

![The parabola x squared, and the answer x squared - 2x beside it.](../../images/ode-ex77.svg)

## Which method?
<!-- bite: d295487b-a6b1-4ef3-890b-550214d28d73 -->

| | Guessing | D-operator | Variation |
| :--- | :--- | :--- | :--- |
| right sides | the short table | the short table | everything |
| work | medium | little | two integrals |
| a clash | multiply by $x$ | shift | happens by itself |
| coefficients | constant | constant | may depend on $x$ |

1. **Is $g$ in the guess table?** Guess, or use $D$. If the question names a method, use that one.
2. **Is it not in the table?** Variation of parameters.
3. **Can't you do the integrals either?** Then a computer adds them up.

![Two questions with their methods: is g in the table, and can you do the integrals.](../../images/ode-method.svg)

## Common pitfalls
<!-- bite: 765c601b-57e0-4b7d-80ff-f825fe544fb1 -->

1. **Reading $g$ too early.** In $2y'' + \dots = 6e^{-2x}$, $g$ is $3e^{-2x}$.
2. **Losing the minus of $u_1'$.**
3. **Putting the same function in.** $u_1'$ needs $y_2$, and $u_2'$ needs $y_1$.
4. **Dividing by $F(a) = 0$.** That is a clash. Use the shift.
5. **Putting $-k^2$ for a single $D$.**
6. **Stopping at $y_p$.** The answer is $y_h + y_p$.

## Check your understanding
<!-- bite: 987670d1-5b4e-4c6b-af67-4fd04b6956eb -->

1. <!-- q: mcq id="bf623c87" -->
   Which right side needs variation of parameters, because no guess ends?

   - [ ] $x^3e^{2x}$
   - [ ] $\sin 5x$
   - [x] $\tan x$

   <details><summary>Answer</summary>

   $\tan x$ gives something new each time you differentiate it. The other two are in the guess table: a polynomial times an exponential, and a sine.

   </details>

2. <!-- q: mcq id="69b94150" -->
   In $3y'' + 27y = \dfrac{6}{\sin 3x}$, what is $g$ for variation of parameters?

   - [ ] $\dfrac{6}{\sin 3x}$
   - [x] $\dfrac{2}{\sin 3x}$
   - [ ] $\dfrac{18}{\sin 3x}$

   <details><summary>Answer</summary>

   Divide everything by 3, so that $y''$ stands alone. The right side becomes $\dfrac{2}{\sin 3x}$.

   </details>

3. <!-- q: gap id="b7a4157b" answers="integrate|integration|integrating;squared" -->
   $\dfrac1D$ means ___. For $\sin kx$, we put $-k^2$ in the place of $D$ ___.

   <details><summary>Answer</summary>

   Integrate, and squared: $-k^2$ stands for $D^2$, never for $D$ alone.

   </details>

4. <!-- q: open id="b63d972a" -->
   Why may we leave out the $+\,C$ when we integrate $u_1'$ and $u_2'$?

   <details><summary>Answer</summary>

   We need only one particular solution. A constant $c_1$ in $u_1$ would add $c_1y_1$ to $y_p$, and that is already inside $y_h = C_1y_1 + C_2y_2$. It would change nothing in the final answer.

   </details>

## Check your understanding: worked problems
<!-- bite: 59714114-43ff-4514-ba8a-4fdffd83a923 -->

1. <!-- q: exact id="42c18a08" answer="5" -->
   $y'' + y' + 4y = 50e^{2x}$. The D-operator gives $y_p = Ae^{2x}$. What is $A$?

   <details><summary>Answer</summary>

   **What we know:** $F(D) = D^2 + D + 4$, $a = 2$, $k = 50$. **What we want:** $F(2) = ?$, $A = ?$

   $$\begin{aligned}
   F(D) &= D^2 + D + 4 &&\text{put 2 for } D \\
   F(2) &= 2^2 + 2 + 4 &&\text{square the 2} \\
   F(2) &= 4 + 2 + 4 &&\text{add} \\
   F(2) &= 10
   \end{aligned}$$

   $$\begin{aligned}
   A &= \dfrac{k}{F(2)} &&\text{put the values in} \\
   A &= \dfrac{50}{10} &&\text{divide} \\
   A &= \mathbf{5}
   \end{aligned}$$

   </details>

2. <!-- q: exact id="63b44ae8" answer="2" -->
   $y'' - 4y' + 3y = 4e^{3x}$ clashes, because $F(3) = 0$. The shift gives $y_p = Axe^{3x}$. What is $A$?

   <details><summary>Answer</summary>

   **What we know:** $F(D) = (D - 3)(D - 1)$. **What we want:** $A = ?$

   $$\begin{aligned}
   y_p &= \dfrac{1}{(D - 3)(D - 1)}\,4e^{3x} &&\text{pull } e^{3x} \text{ out, and put } D + 3 \text{ for } D \\
   y_p &= e^{3x}\,\dfrac{1}{D(D + 2)}\,4 &&\text{put 0 for } D \text{ in } D + 2 \\
   y_p &= e^{3x}\,\dfrac{1}{D(2)}\,4 &&\text{divide 4 by 2} \\
   y_p &= e^{3x}\,\dfrac1D\,2 &&\text{integrate} \\
   y_p &= 2xe^{3x}
   \end{aligned}$$

   So $A = \mathbf{2}$.

   </details>

3. <!-- q: exact id="3dc85311" answer="4" -->
   $y'' + 9y = 20\cos 2x$. The D-operator gives $y_p = A\cos 2x$. What is $A$?

   <details><summary>Answer</summary>

   **What we know:** $F(D) = D^2 + 9$, and $k = 2$, so put $-4$ for $D^2$. **What we want:** $A = ?$

   $$\begin{aligned}
   y_p &= \dfrac{1}{D^2 + 9}\,20\cos 2x &&\text{put } -4 \text{ for } D^2 \\
   y_p &= \dfrac{1}{-4 + 9}\,20\cos 2x &&\text{add below} \\
   y_p &= \dfrac{1}{5}\,20\cos 2x &&\text{divide 20 by 5} \\
   y_p &= 4\cos 2x
   \end{aligned}$$

   So $A = \mathbf{4}$. No single $D$ was left, so no cosine turned into a sine.

   </details>

4. <!-- q: exact id="6de96da7" answer="3" -->
   $y'' - 2y' + y = 6xe^x$ has $y_1 = e^x$, $y_2 = xe^x$ and $W = e^{2x}$. What is $u_2$ at $x = 1$, if you leave out the constant?

   <details><summary>Answer</summary>

   **What we know:** $g = 6xe^x$, $y_1 = e^x$, $W = e^{2x}$. **What we want:** $u_2 = ?$ at $x = 1$

   $$\begin{aligned}
   u_2' &= \dfrac{y_1\,g}{W} &&\text{put the functions in} \\
   u_2' &= \dfrac{e^x \times 6xe^x}{e^{2x}} &&\text{cancel } e^{2x} \\
   u_2' &= 6x &&\text{integrate} \\
   u_2 &= 3x^2 &&\text{put } x = 1 \text{ in} \\
   u_2 &= \mathbf{3}
   \end{aligned}$$

   </details>

5. <!-- q: exact id="d24ed8a0" answer="-1" -->
   $y'' + y = x^2 + 1$ has a particular solution that is a polynomial. What is its value at $x = 0$?

   <details><summary>Answer</summary>

   **What we know:** $F(D) = 1 + D^2$, so the box is $D^2$. **What we want:** $y_p = ?$ at $x = 0$

   $$\begin{aligned}
   y_p &= \dfrac{1}{1 + D^2}\,(x^2 + 1) &&\text{use } 1 - \Box \text{, and stop at } D^2 \\
   y_p &= (1 - D^2)(x^2 + 1) &&\text{differentiate twice: } D^2(x^2 + 1) = 2 \\
   y_p &= x^2 + 1 - 2 &&\text{subtract} \\
   y_p &= x^2 - 1 &&\text{put } x = 0 \text{ in} \\
   y_p &= \mathbf{-1}
   \end{aligned}$$

   </details>

## Flashcards
<!-- bite: 7bfb9088-a944-4059-a678-dc3d38e98b7b -->

1. <!-- card: id="a7fbdcc6" --> What do you do with the constants in variation of parameters?

   <details><summary>Answer</summary>

   You let them become functions: $y_p = u_1y_1 + u_2y_2$.

   </details>

2. <!-- card: id="1d2ffdb0" --> What are $u_1'$ and $u_2'$?

   <details><summary>Answer</summary>

   $u_1' = -\dfrac{y_2g}{W}$ and $u_2' = \dfrac{y_1g}{W}$, with the equation in standard form.

   </details>

3. <!-- card: id="a5a001d4" --> What does $\dfrac{1}{F(D)}$ give for $ke^{ax}$?

   <details><summary>Answer</summary>

   $\dfrac{ke^{ax}}{F(a)}$, if $F(a)$ is not 0.

   </details>

4. <!-- card: id="6321a0c0" --> What is the shift rule?

   <details><summary>Answer</summary>

   $\dfrac{1}{F(D)}\,e^{ax}V = e^{ax}\,\dfrac{1}{F(D + a)}\,V$.

   </details>

5. <!-- card: id="fe082495" --> Which method works for every right side?

   <details><summary>Answer</summary>

   Variation of parameters, as long as you can do the two integrals.

   </details>

## Practice — independent task
<!-- bite: 6ea69358-35c8-4b7e-848a-3f1f725f1cc0 -->

1. Take $y'' - y = 8e^{3x}$. Find $y_p$ three times: by guessing, by the D-operator, and by variation of parameters.
2. Take $y'' - y = 8e^{x}$, which clashes, and find $y_p$ in two ways.
3. Time yourself, and write the time beside each one.

**Done when:** all three answers to the first question are the same, and you know which method you'd use in an exam.

## Before moving on
<!-- bite: d7e51741-d929-4272-a931-3eacf4709e32 -->

You are done when you can, with the lesson closed:

- [ ] Write the two formulas for $u_1'$ and $u_2'$, with the minus in its place.
- [ ] Use them on a right side that you can't guess.
- [ ] Say the four D-operator rules.
- [ ] Choose a method for a new question.

We can now solve them. But who writes these equations in the first place, and what do $y_h$ and $y_p$ look like on a real machine? **Next:** [[mathematics/06-calculus/05-ode/08-applications-of-higher-order-equations|Applications of Higher-Order Equations]], with a trolley, a circuit and a tablet.

## Related
<!-- bite: ff9ccc56-b01f-4796-9b74-34dfb3586c7b -->

- [[control-theory/03-modelling-1|Modelling 1]]: the letter $s$ in control does nearly the same job as $D$
- [[mathematics/06-calculus/05-ode/03-first-order-odes-2|First-Order ODEs 2]]: the integrating factor, the method for order one

## About this lesson
<!-- bite: f65ffac4-d8c4-4e1b-a57d-8eaafc74ea9a -->

**Level:** Intermediate in higher-order ODEs. **Covers:** variation of parameters, the D-operator rules for exponentials, clashes, sines and polynomials, and choosing a method. Part 2 of 2 on constant coefficients, from the GEG 219 (Ordinary Differential Equations) outline. Every worked number is checked, and every picture drawn, by `scripts/diagrams/ode_lessons.py`.
