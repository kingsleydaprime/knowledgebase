---
id: 3fbc3200-03d6-4175-846e-d43a63087867
---

# Envelope Methods

**You can predict how big a loop's swing will be, and how fast, with one short calculation.**

## Before you start
<!-- bite: 94e6074d-17ba-41be-987c-7318b266669d -->

Read these first, in this order:

1. [[mathematics/03-geometry-trigonometry/04-trigonometry/02-graphs-and-identities|Trigonometric Graphs and Identities]], for sine waves and radians.
2. [[control-theory/93-limit-cycles-1|93 — Limit Cycles 1: Stable, Unstable and Semi-Stable]], for loops that keep a rhythm of their own, and for the dots in $\dot{y}$.
3. [[control-theory/108-absolute-stability-1|108 — Absolute Stability 1: The Circle Criterion]], for the curve $G(j\omega)$ and the danger point $-\frac{1}{k}$.

[[control-theory/111-nonlinear-design-1|Lesson 111]] goes further with the gain $N(A)$. You don't need it here.

By the end of this lesson you can:

1. describe a swing by its size and its frequency;
2. replace a relay or a saturation by a gain that depends on the size of the wave;
3. find the size where the swing settles;
4. say whether that swing is stable, and check it on a computer.

## What envelope balance is
<!-- bite: 9d271818-9c84-45e0-95a2-5b8e71c593d2 -->

An air conditioner clicks on when the room gets warm, and off when it gets cool. So the temperature keeps swinging a little. How big is that swing, and how long does one swing take? Here is one growing from almost nothing:

![A small wave grows until it settles at size 1.46. The orange line over its peaks is the envelope. It climbs, then goes flat.](images/ssg531-wave-envelope.svg)

Follow only the orange line, the size $A(t)$ of the wave. It is called the **envelope**, because it wraps the wave the way an envelope wraps a letter.

> **An envelope method follows only the slowly changing amplitude $A(t)$ of a nearly sine-shaped oscillation, and finds the steady oscillation as the size where $A$ stops changing.**

**Amplitude** is the size of the wave, from the middle to a peak. An **oscillation** is any motion that swings back and forth. Where the orange line goes flat, we say the envelope is **balanced**.

## The equivalent gain: a gain that depends on the size
<!-- bite: e9052459-f1a4-47ad-9bc6-9210600f9d17 -->

A **relay** is a switch with only two outputs, $+M$ and $-M$, like the air conditioner's on and off. Send a sine wave of size $A$ into it, and a square wave comes out:

![A sine of size A goes into a relay. A square wave of height M = 2 comes out. The biggest sine inside it is a bit taller, 4M over pi.](images/ssg531-relay-sine.svg)

A square wave is many sine waves added together. The biggest one, the **main sine**, has the same frequency as the input. The others are faster and smaller, and the loop mostly wipes them out, so we ignore them. Its height is $\frac{4M}{\pi}$, a known fact about square waves.

> **The equivalent gain $N(A)$ is the size of the main sine that comes out of the nonlinear part, divided by the size $A$ of the sine that goes in.**

$$\begin{aligned}
N(A) &= \frac{4M}{\pi} \div A &&\text{what comes out, divided by what goes in} \\
N(A) &= \frac{4M}{\pi A} &&\text{for a relay}
\end{aligned}$$

A bigger wave goes in, but the relay still gives only $M$. So the gain gets smaller as $A$ gets bigger.

## Seeing a balance curve
<!-- bite: f5315234-f050-427a-8134-74ee5391621c -->

Call the linear part $L(s)$. In one trip round the loop, the wave is multiplied by $N(A)$ and by $|L|$ (the size of $L(j\omega)$, its distance from 0). If the two together make 1, the wave keeps its size:

> **Envelope balance: a loop can keep up an oscillation of size $A$ when $N(A)\,|L(j\omega_c)| = 1$, where $\omega_c$ is the frequency at which the phase of $L$ is $-180°$.**

$\omega_c$ is the one frequency where the wave comes back in step. The terms below show why.

![Balance curves. For K = 10 the curve falls through 1 at size 1.46: smaller waves grow, bigger ones shrink. For K = 6 the curve never reaches 1.](images/ct-w34-63-sat-balance.svg)

- **Above 1**: each trip makes the wave bigger, so it grows.
- **Below 1**: each trip makes it smaller, so it shrinks.
- **Exactly 1**: it stays. That size is our prediction.

## Think of it like this
<!-- bite: c56fc0bc-0e09-446e-afc1-b64424df9bcf -->

You are pushing a child on a swing. Push at the right moment each time, and the swing goes higher. Push at the wrong moment, and you slow it down. And the higher it goes, the more it loses to the air on every trip.

At some height, your push gives back exactly what the air took. The swing stays at that height. That is envelope balance. "The right moment" is the frequency $\omega_c$, and "gives back exactly what was lost" is the 1.

**Where the picture stops working.** You decide when to push the child. Nobody pushes our loop: it pushes itself with its own wave. And that wave isn't a perfect sine, so our answer is very close, but not exact.

## Terms used in envelope methods
<!-- bite: 349be629-b1af-46c2-bccf-8e3dab731017 -->

1. **Amplitude envelope**, $A(t)$: This is also known as the **slowly varying amplitude**. It is the size of the wave, which changes slowly compared with one swing.
2. **Equivalent gain**, $N(A)$: This is also known as the **describing function**. It is the gain of the nonlinear part for a sine of size $A$.
3. **Phase**: This is how far a wave is shifted. A full swing is $360°$, so $-180°$ means half a swing late.
4. **Phase crossover frequency**, $\omega_c$: This is the frequency where $L$ makes the wave half a swing late.

![A wave goes through L and comes out upside down. The minus sign of the feedback turns it over again, so it is back in step.](images/ssg531-back-in-step.svg)

Half a swing late looks the same as upside down. The minus sign of the feedback turns the wave over once more. Now it is in step with itself, like a push at the right moment.

On the curve, $L(j\omega_c)$ is where the curve crosses the negative real axis.

## Worked example 1: a relay loop balances at A = 0.85
<!-- bite: 26392112-b4b9-43ce-9b3b-4473e7e3bf99 -->

**The question.** A relay with $M = 2$ drives $L(s) = \frac{K}{s(s + 1)(s + 2)}$ with $K = 2$, in a negative feedback loop. How big is the swing, and how long does one swing take?

**The formulas.** $N(A) = \frac{4M}{\pi A}$ and $N(A)\,|L(j\omega_c)| = 1$. One swing takes $T = \frac{2\pi}{\omega_c}$ seconds.

**What we know:** $K = 2$ and $M = 2$. **What we want:** $\omega_c = \ ?$, $|L(j\omega_c)| = \ ?$, $A = \ ?$ and $T = \ ?$

**Step 1: open the bottom of $L$.**

$$\begin{aligned}
s(s + 1)(s + 2) &= s(s^2 + 3s + 2) &&\text{open the last two brackets} \\
s(s + 1)(s + 2) &= s^3 + 3s^2 + 2s &&\text{multiply by } s
\end{aligned}$$

Put $s = j\omega$ in. Then $s^2 = -\omega^2$ and $s^3 = -j\omega^3$, so the bottom is $-j\omega^3 - 3\omega^2 + 2j\omega$.

**Step 2: the frequency.** The curve crosses the real axis when the parts with $j$ add up to 0:

$$\begin{aligned}
2\omega - \omega^3 &= 0 &&\text{the parts with } j \\
2\omega &= \omega^3 &&\text{add } \omega^3 \text{ to both sides} \\
2 &= \omega^2 &&\text{divide both sides by } \omega \\
\omega &= \sqrt{2} &&\text{take the square root} \\
\omega_c &= \mathbf{1.414} &&\text{work out the root}
\end{aligned}$$

**Step 3: the size of $L$ there.** Only $-3\omega^2$ is left at the bottom:

$$\begin{aligned}
L(j\omega_c) &= \frac{K}{-3(2)} &&\text{put } \omega^2 = 2 \text{ in} \\
L(j\omega_c) &= \frac{K}{-6} &&\text{multiply} \\
L(j\omega_c) &= \frac{2}{-6} &&\text{put } K = 2 \text{ in} \\
L(j\omega_c) &= -\frac{1}{3} &&\text{divide top and bottom by 2}
\end{aligned}$$

Its distance from 0 is $|L(j\omega_c)| = \mathbf{\frac{1}{3}}$.

![The curve of L crosses the real axis at minus one third, at omega = 1.41. So the length of L there is one third.](images/ssg531-relay-crossing.svg)

**Step 4: the size of the swing.**

$$\begin{aligned}
\frac{4M}{\pi A} \times |L(j\omega_c)| &= 1 &&\text{the balance} \\
\frac{4(2)}{\pi A} \times \frac{1}{3} &= 1 &&\text{put the values in} \\
\frac{8}{\pi A} \times \frac{1}{3} &= 1 &&\text{multiply 4 by 2} \\
\frac{8}{3\pi A} &= 1 &&\text{multiply the fractions} \\
8 &= 3\pi A &&\text{multiply both sides by } 3\pi A \\
\frac{8}{3\pi} &= A &&\text{divide both sides by } 3\pi \\
A &= \frac{8}{9.425} &&\text{multiply 3 by } \pi \\
A &= \mathbf{0.849} &&\text{divide}
\end{aligned}$$

**Step 5: the time for one swing.**

$$\begin{aligned}
T &= \frac{2\pi}{\omega_c} &&\text{the formula} \\
T &= \frac{2\pi}{1.414} &&\text{put the value in} \\
T &= \frac{6.283}{1.414} &&\text{multiply 2 by } \pi \\
T &= \mathbf{4.44} &&\text{divide}
\end{aligned}$$

**The prediction:** the loop swings with size $\mathbf{0.85}$, and one swing takes $\mathbf{4.44}$ seconds.

## Worked example 1 continued: predicted 0.85, measured 0.88
<!-- bite: 687cf2dd-334a-4479-ad60-91a8111238cf -->

![The real relay loop, simulated. It swings with size 0.88, just past the dashed lines at the predicted 0.85.](images/ct-w34-63-relay-wave.svg)

This is the real loop, worked out by a computer with nothing left out. Its size is $0.88$, and one swing takes $4.55$ seconds. We said $0.85$ and $4.44$.

So we were about 4% off on the size and 2% off on the time. Not bad for a few lines of working! The small gap comes from the faster sines that we ignored. The loop makes them weak, but not zero.

## Worked example 2: saturation balances where N(A) = 0.8
<!-- bite: 78d6c053-dbf4-41c3-a535-8ae7dde9cf01 -->

**The question.** A saturation with slope 1 and limit 1 drives $L(s) = \frac{10}{(s + 1)^3}$ in a negative feedback loop. How big is the swing?

**The formulas.** $N(A)\,|L(j\omega_c)| = 1$. The saturation copies its input up to 1, then stays at 1. So a small wave passes unchanged, and a big one gets its tops cut off:

$$N(A) = 1 \ \text{ for } A \le 1, \qquad N(A) = \frac{2}{\pi}\left[\sin^{-1}\left(\frac{1}{A}\right) + \frac{1}{A}\sqrt{1 - \frac{1}{A^2}}\right] \ \text{ for } A > 1$$

Breathe, you only need to put numbers into it. $\sin^{-1}(x)$ is the angle whose sine is $x$. Set your calculator to **radians** for it.

![Left: a wave of size 1.5 with its tops cut at 1, and the main sine inside it. Right: the gain N(A) is 1 up to size 1, then falls. It is 0.8 at size 1.46.](images/ssg531-saturation-gain.svg)

**What we know:** in [[control-theory/108-absolute-stability-1|lesson 108]] we found that $\frac{1}{(s + 1)^3}$ crosses the real axis at $-0.125$, when $\omega = \sqrt{3} = 1.732$. **What we want:** $|L(j\omega_c)| = \ ?$, $N(A) = \ ?$ and $A = \ ?$

**Step 1: the size of $L$ at the crossing.** Our $L$ is 10 times as big:

$$\begin{aligned}
L(j\omega_c) &= 10(-0.125) &&\text{10 times the old point} \\
L(j\omega_c) &= -1.25 &&\text{multiply}
\end{aligned}$$

So $|L(j\omega_c)| = \mathbf{1.25}$.

**Step 2: the gain we need.**

$$\begin{aligned}
N(A)\,|L(j\omega_c)| &= 1 &&\text{the balance} \\
N(A) \times 1.25 &= 1 &&\text{put the value in} \\
N(A) &= \frac{1}{1.25} &&\text{divide both sides by 1.25} \\
N(A) &= \mathbf{0.8} &&\text{divide}
\end{aligned}$$

**Step 3: the size that gives 0.8.** We can't turn this formula round to get $A$. So we try sizes and close in on the answer. Start with $A = 1.5$, where $\frac{1}{A} = 0.6667$:

$$\begin{aligned}
N(1.5) &= \frac{2}{\pi}\left[\sin^{-1}(0.6667) + 0.6667\sqrt{1 - 0.6667^2}\right] &&\text{put the value in} \\
N(1.5) &= \frac{2}{\pi}\left[\sin^{-1}(0.6667) + 0.6667\sqrt{1 - 0.4445}\right] &&\text{square} \\
N(1.5) &= \frac{2}{\pi}\left[\sin^{-1}(0.6667) + 0.6667\sqrt{0.5555}\right] &&\text{subtract} \\
N(1.5) &= \frac{2}{\pi}\left[\sin^{-1}(0.6667) + 0.6667(0.7453)\right] &&\text{take the square root} \\
N(1.5) &= \frac{2}{\pi}\left[\sin^{-1}(0.6667) + 0.4969\right] &&\text{multiply} \\
N(1.5) &= \frac{2}{\pi}[0.7297 + 0.4969] &&\text{find the angle, in radians} \\
N(1.5) &= \frac{2}{\pi}[1.2266] &&\text{add} \\
N(1.5) &= 0.6366 \times 1.2266 &&\text{divide 2 by } \pi \\
N(1.5) &= \mathbf{0.781} &&\text{multiply}
\end{aligned}$$

That is a bit below 0.8, so 1.5 is a bit too big. Do the same for other sizes:

| Size $A$ | $N(A)$ | Compared with 0.8 |
|---|---|---|
| 1 | 1 | too high, so $A$ is too small |
| 1.4 | 0.825 | too high, so $A$ is too small |
| 1.45 | 0.802 | just too high |
| 1.456 | 0.800 | this is it |
| 1.46 | 0.798 | just too low |
| 1.5 | 0.781 | too low, so $A$ is too big |

**The prediction:** the loop swings with size $A = \mathbf{1.456}$, about 1.46, at $\omega_c = 1.732$.

## Worked example 2 continued: solving the balance curve
<!-- bite: 879d190d-7aff-494a-b8cc-b16d93979a8d -->

![The curve of L crosses the real axis at minus 1.25. The orange line is minus 1 over N(A), which starts at minus 1 and moves left as A grows. They meet at size 1.46.](images/ct-w34-63-nyquist-sat.svg)

Remember the danger point $-\frac{1}{k}$ from [[control-theory/108-absolute-stability-1|lesson 108]]? Here the saturation acts like a slope of $N(A)$, so its danger point is $-\frac{1}{N(A)}$. It moves as the wave grows. That is the orange line.

At size 1.456 the danger point is $-\frac{1}{0.8} = -1.25$, right on the curve. So the picture gives you both answers. The orange line says *how big*, $A = 1.46$. The blue curve says *how fast*, $\omega = 1.73$.

## Worked example 3: reading existence off the envelope curve
<!-- bite: 69deeb7c-4f9b-43b7-93f3-09f33fe0c9fd -->

**The question.** Take the same saturation, with $L(s) = \frac{K}{(s + 1)^3}$. Will the loop keep swinging when $K = 10$? What about $K = 6$?

**The formula.** The **balance curve** is $B(A) = N(A)\,|L(j\omega_c)|$. If it falls through 1, there is a stable swing at that size. If it never reaches 1, no swing is predicted.

**What we know:** $\frac{1}{(s + 1)^3}$ crosses at $-0.125$. The gain $N(A)$ is 1 for $A \le 1$, then it falls: $N(1.456) = 0.8$, $N(2) = 0.609$, $N(3) = 0.416$. **What we want:** $B(A)$ for both values of $K$.

**Step 1: $K = 10$.** $|L(j\omega_c)| = 10 \times 0.125 = 1.25$, so $B(A) = 1.25\,N(A)$.

**Step 2: $K = 6$.** $|L(j\omega_c)| = 6 \times 0.125 = 0.75$, so $B(A) = 0.75\,N(A)$.

**Step 3: fill in the table.** Multiply each $N(A)$ by 1.25, then by 0.75:

| Size $A$ | $N(A)$ | $K = 10$: $1.25\,N(A)$ | $K = 6$: $0.75\,N(A)$ |
|---|---|---|---|
| 1 | 1 | 1.25 | 0.75 |
| 1.456 | 0.800 | **1.00** | 0.60 |
| 2 | 0.609 | 0.76 | 0.46 |
| 3 | 0.416 | 0.52 | 0.31 |

**The verdict for $K = 10$:** the curve starts above 1 and falls through 1 at $A = 1.456$. The loop swings at that size, and the swing is **stable**.

**The verdict for $K = 6$:** the biggest value is $0.75$, and it only falls from there. It never reaches 1, so **no swing is predicted**.

## Worked example 3 continued: one crossing, one none
<!-- bite: cb098369-2655-4855-a87c-e3713902d0d3 -->

![For K = 10 the curve falls through 1 at size 1.46, with arrows showing smaller waves growing and bigger ones shrinking. For K = 6 the curve stays below 1.](images/ct-w34-63-sat-balance.svg)

Why is the swing for $K = 10$ stable? Disturb it and see:

- Make the wave a bit **smaller** than 1.46. Now $B$ is above 1, so it grows back.
- Make it a bit **bigger**. Now $B$ is below 1, so it shrinks back.

Both ways, it returns. That is a stable limit cycle, as in [[control-theory/93-limit-cycles-1|lesson 93]].

If a curve *rises* through 1, everything is turned round. A smaller wave shrinks away and a bigger one runs off, so that limit cycle is unstable.

## Worked example 4: checking the saturation prediction by simulation
<!-- bite: 4c198c59-1d2e-4925-81d0-0aec46b6178a -->

**The question.** Worked example 2 predicted a size of $1.456$. Let a computer run the real loop, $L(s) = \frac{10}{(s + 1)^3}$ with a saturation of limit 1, starting from $y = 0.1$. How close were we?

**What we know:** the predicted size is $1.456$, and $\omega_c = 1.732$. **What we want:** the predicted time $T = \ ?$, an equation the computer can follow, and the errors.

**Step 1: the predicted time for one swing.**

$$\begin{aligned}
T &= \frac{2\pi}{\omega_c} &&\text{the formula} \\
T &= \frac{2\pi}{1.732} &&\text{put the value in} \\
T &= \frac{6.283}{1.732} &&\text{multiply 2 by } \pi \\
T &= \mathbf{3.63} &&\text{divide}
\end{aligned}$$

**Step 2: the equation.** Let $u$ go into $L$ and $y$ come out. In a transfer function, multiplying by $s$ means "take the rate of change". So $sy$ is $\dot{y}$, $s^2y$ is $\ddot{y}$, and $s^3y$ is $\dddot{y}$:

$$\begin{aligned}
y &= \frac{10}{(s + 1)^3}u &&\text{what } L \text{ does} \\
(s + 1)^3y &= 10u &&\text{multiply both sides by } (s + 1)^3 \\
(s^3 + 3s^2 + 3s + 1)y &= 10u &&\text{open the cube} \\
s^3y + 3s^2y + 3sy + y &= 10u &&\text{open the bracket} \\
\dddot{y} + 3\ddot{y} + 3\dot{y} + y &= 10u &&\text{each } s \text{ is a rate of change}
\end{aligned}$$

$u$ is what the saturation gives for the input $-y$ (the minus is the negative feedback). It equals $-y$, but it never goes past 1 or $-1$.

**Step 3: run it.** The computer takes tiny steps in time and waits for the wave to settle. It measures a size of $\mathbf{1.462}$, and $\mathbf{3.64}$ seconds for one swing.

**Step 4: the errors.**

$$\begin{aligned}
\text{size error} &= \frac{1.462 - 1.456}{1.456} \times 100\% &&\text{put the values in} \\
\text{size error} &= \frac{0.006}{1.456} \times 100\% &&\text{subtract} \\
\text{size error} &= \mathbf{0.4\%} &&\text{divide, then multiply by 100}
\end{aligned}$$

$$\begin{aligned}
\text{time error} &= \frac{3.64 - 3.63}{3.63} \times 100\% &&\text{put the values in} \\
\text{time error} &= \frac{0.01}{3.63} \times 100\% &&\text{subtract} \\
\text{time error} &= \mathbf{0.3\%} &&\text{divide, then multiply by 100}
\end{aligned}$$

**The verdict:** the prediction is right to within half a percent.

## Worked example 4 continued: 1.462 against 1.46
<!-- bite: fa5bd92c-c702-4f2e-b921-ce761a2423cf -->

![The real saturation loop, simulated. Its peaks touch the dashed lines at the predicted size, 1.46.](images/ct-w34-63-sat-wave.svg)

Why is this so much closer than the relay's 4%? Compare what comes out of each part:

- A relay turns the sine into a square wave. The second-biggest sine inside it is 33% of the main one.
- This saturation only cuts the tops a little. Its second-biggest sine is just 14% of the main one.

Then $L$ makes these faster sines weaker still: about 2.3% of the main one in the relay loop, and 0.8% here. The less we throw away, the better the answer.

## Runnable check: simulate the relay loop
<!-- bite: 36280b96-bcac-4b3c-a430-2d74680704ef -->

Now measure worked example 1 yourself. The linear part is $\frac{2}{s(s + 1)(s + 2)}$, which gives $\dddot{y} + 3\ddot{y} + 2\dot{y} = 2u$. The relay gives $u = -2$ when $y$ is positive, and $u = 2$ when it isn't.

The program keeps three numbers: `y`, its rate of change `v`, and the rate of change of that, `a`. It moves them forward in steps of 0.005 seconds. (`k1` to `k4` are four looks at the slope, mixed together to make each step more accurate.) After 45 seconds it starts to measure the peaks.

You need Python, and nothing else. Save the program in the next section as `relay_loop.py`. Open a terminal in the same folder and run:

```bash
python3 relay_loop.py
```

Before you run it, write down the size and time that we predicted.

## Runnable check continued: the program
<!-- bite: 303d0293-b6d5-45e7-a07b-c37af0a10bdc -->

This is the whole program:

```python
# relay_loop.py — run: python3 relay_loop.py
def simulate(h=0.005, t_end=70.0):
    y, v, a = 0.1, 0.0, 0.0
    t = 0.0
    ys, ts = [], []
    def deriv(y, v, a):
        u = -2 if y > 0 else 2
        return v, a, -3 * a - 2 * v + 2 * u
    while t < t_end:
        ts.append(t); ys.append(y)
        k1 = deriv(y, v, a)
        k2 = deriv(y + h/2*k1[0], v + h/2*k1[1], a + h/2*k1[2])
        k3 = deriv(y + h/2*k2[0], v + h/2*k2[1], a + h/2*k2[2])
        k4 = deriv(y + h*k3[0], v + h*k3[1], a + h*k3[2])
        y += h/6*(k1[0]+2*k2[0]+2*k3[0]+k4[0])
        v += h/6*(k1[1]+2*k2[1]+2*k3[1]+k4[1])
        a += h/6*(k1[2]+2*k2[2]+2*k3[2]+k4[2])
        t += h
    peaks = [ys[i] for i in range(2, len(ys)-2) if ts[i] > 45 and ys[i] > ys[i-1] and ys[i] >= ys[i+1]]
    ptimes = [ts[i] for i in range(2, len(ys)-2) if ts[i] > 45 and ys[i] > ys[i-1] and ys[i] >= ys[i+1]]
    return max(peaks), ptimes[-1] - ptimes[-2]

amp, per = simulate()
print(f"measured amplitude {amp:.2f}, period {per:.2f} s")
```

## Runnable check continued: what you should see
<!-- bite: 47d61031-df8c-4daf-b245-2291c2a82b2e -->

```text
measured amplitude 0.88, period 4.55 s
```

We predicted $0.85$ and $4.44$ seconds. The program is right, and our answer is a very good guess.

Try it: change the first `0.1` in the program to `3.0`, so the wave starts big. It still settles at $0.88$. That is what a stable limit cycle does: it doesn't care where you start.

## Common pitfalls
<!-- bite: ca22b7d2-c464-4c3b-b3df-7daefb2bb721 -->

1. **Using the wrong frequency.** First find $\omega_c$, where the phase is $-180°$. Only then work out $|L|$. Don't use the frequency where $|L| = 1$: that is a different one.
2. **Forgetting that $N$ changes with $A$.** For a saturation, $N = 1$ only for small waves. The size of the swing is where the *falling* part of $N(A)$ meets the balance.
3. **Saying "it never swings" when the curve never reaches 1.** The method only says that no swing is *predicted* at this frequency. If $L$ crosses the negative real axis again at another frequency, check that one too.

## Common pitfalls continued: stability of the crossing
<!-- bite: 21f388e3-32ed-4e37-aa56-81bb4011e553 -->

4. **Calling every crossing stable.** Only a curve that *falls* through 1 gives a stable swing. A curve that *rises* through 1 gives an unstable one, and the wave runs away from it on both sides.
5. **Trusting the sine when $L$ is a poor filter.** We threw the faster sines away because $L$ makes them weak. If $L$ makes them *stronger*, the wave isn't close to a sine, and the answer can be badly wrong.
6. **Quoting the prediction as exact.** Worked example 1 said $0.85$, and the real size was $0.88$. Say "about 0.85", and check it on a computer when it matters.

## Limits: an approximation with a sine inside
<!-- bite: acf00017-e850-4163-9482-f1742e69646f -->

- **Everything rests on the sine.** The method pretends that the wave going into the nonlinear part is a pure sine. $L$ must be good at making fast waves weak.
- **It is not a proof.** A predicted swing may not be there, and one that wasn't predicted may be. For a promise, use the criteria in [[control-theory/108-absolute-stability-1|lesson 108]] and [[control-theory/109-absolute-stability-2|lesson 109]].
- **There can be more than one crossing.** If the curve crosses the negative real axis at two frequencies, each one needs its own balance curve.
- **Real parts aren't perfect.** A real relay takes time to switch, and a real saturation bends slowly and has no sharp corner. Both change the answer a little.

## Check your understanding
<!-- bite: fc1fda13-3c3b-47a4-ac42-21f870b9963f -->

Try each one before you open the answer.

1. <!-- q: mcq id="7d232432" -->
   At the present size of the wave, $N(A)\,|L(j\omega_c)|$ is more than 1. What happens next?

   - [ ] The wave starts to swing faster
   - [x] The wave grows, because each trip round the loop gives back more than it took
   - [ ] The loop is absolutely stable
   - [ ] The wave stays at this size

   <details><summary>Answer</summary>

   Each trip multiplies the size by more than 1, so the wave gets bigger. If $N(A)$ falls as $A$ grows, this goes on until the product is exactly 1.

   </details>

2. <!-- q: exact id="2ea4878d" answer="0.42441" sigfigs="3" -->
   A relay with $M = 1$ drives $L(s) = \frac{2}{s(s + 1)(s + 2)}$, and $|L(j\omega_c)| = \frac{1}{3}$. Use $\frac{4M}{\pi A} \times \frac{1}{3} = 1$. What is the size $A$ of the swing?

   <details><summary>Answer</summary>

   $$\begin{aligned}
   \frac{4(1)}{\pi A} \times \frac{1}{3} &= 1 &&\text{put } M = 1 \text{ in} \\
   \frac{4}{3\pi A} &= 1 &&\text{multiply the fractions} \\
   4 &= 3\pi A &&\text{multiply both sides by } 3\pi A \\
   A &= \frac{4}{3\pi} &&\text{divide both sides by } 3\pi \\
   A &= \frac{4}{9.425} &&\text{multiply 3 by } \pi \\
   A &= \mathbf{0.424} &&\text{divide}
   \end{aligned}$$

   </details>

3. <!-- q: mcq id="0223c9e4" -->
   A balance curve $B(A)$ *rises* through 1 at $A = 2$. What kind of limit cycle is predicted there?

   - [ ] Stable
   - [x] Unstable: smaller waves shrink away from it, and bigger ones grow away
   - [ ] Semi-stable
   - [ ] None: a balance curve must always fall

   <details><summary>Answer</summary>

   Just below $A = 2$, $B$ is less than 1, so the wave shrinks. Just above, $B$ is more than 1, so it grows. Both ways the wave leaves $A = 2$, so the limit cycle is unstable.

   </details>

4. <!-- q: open id="fbc0c740" -->
   Why do we work out the balance at the frequency where the phase of $L$ is $-180°$, and not at any other?

   <details><summary>Answer</summary>

   Model answer: a phase of $-180°$ makes the wave half a swing late, which is upside down. The minus sign of the feedback turns it over again, so it comes back in step with itself and can keep itself going. At any other frequency it comes back out of step, so it can't keep a steady swing.

   </details>

5. <!-- q: open id="d1a1e62b" -->
   A saturation loop has $N(A) \le 1$ for every $A$, and $|L(j\omega_c)| = 0.75$. So its balance curve never reaches 1. Does that prove that the loop can never swing in any way?

   <details><summary>Answer</summary>

   Model answer: no. It says that no swing *close to a sine* is predicted at $\omega_c$. The method is an approximation, so it isn't a proof. A swing with a very different shape is outside what it can see. To prove that the loop settles, use a test like the circle or the Popov criterion.

   </details>

## Check your understanding: worked problems
<!-- bite: dbc3af33-2526-4fea-a1a3-c73ca448350d -->

Work each one out on paper first, then type your answer.

1. <!-- q: exact id="1f5ca538" answer="0.315" sigfigs="2" -->
   For a saturation with slope 1 and limit 1, $N(A) = \frac{2}{\pi}\left[\sin^{-1}\left(\frac{1}{A}\right) + \frac{1}{A}\sqrt{1 - \frac{1}{A^2}}\right]$ when $A > 1$. What is $N(4)$? (Use radians.)

   <details><summary>Answer</summary>

   $$\begin{aligned}
   N(4) &= \frac{2}{\pi}\left[\sin^{-1}(0.25) + 0.25\sqrt{1 - 0.25^2}\right] &&\text{put } \tfrac{1}{A} = 0.25 \text{ in} \\
   N(4) &= \frac{2}{\pi}\left[\sin^{-1}(0.25) + 0.25\sqrt{1 - 0.0625}\right] &&\text{square} \\
   N(4) &= \frac{2}{\pi}\left[\sin^{-1}(0.25) + 0.25\sqrt{0.9375}\right] &&\text{subtract} \\
   N(4) &= \frac{2}{\pi}\left[\sin^{-1}(0.25) + 0.25(0.9682)\right] &&\text{take the square root} \\
   N(4) &= \frac{2}{\pi}\left[\sin^{-1}(0.25) + 0.2421\right] &&\text{multiply} \\
   N(4) &= \frac{2}{\pi}[0.2527 + 0.2421] &&\text{find the angle, in radians} \\
   N(4) &= \frac{2}{\pi}[0.4948] &&\text{add} \\
   N(4) &= 0.6366 \times 0.4948 &&\text{divide 2 by } \pi \\
   N(4) &= \mathbf{0.315} &&\text{multiply}
   \end{aligned}$$

   </details>

2. <!-- q: exact id="4025e015" answer="0.8" -->
   For $L(s) = \frac{10}{(s + 1)^3}$, $|L(j\omega_c)| = 1.25$. What must $N(A)$ be for the envelope to balance?

   <details><summary>Answer</summary>

   $$\begin{aligned}
   N(A) \times 1.25 &= 1 &&\text{the balance} \\
   N(A) &= \frac{1}{1.25} &&\text{divide both sides by 1.25} \\
   N(A) &= \mathbf{0.8} &&\text{divide}
   \end{aligned}$$

   </details>

3. <!-- q: mcq id="0649c4bb" -->
   A saturation (slope 1, limit 1) drives $L(s) = \frac{6}{(s + 1)^3}$, so $|L(j\omega_c)| = 0.75$. The loop starts with a big wave. What does the envelope method predict?

   - [ ] A stable swing at $A = 1.46$
   - [x] No steady swing: the balance curve is never above 0.75, so the wave shrinks
   - [ ] A wave that grows for ever
   - [ ] An unstable limit cycle at $A = 0.75$

   <details><summary>Answer</summary>

   $N(A)$ is never more than 1, so $B(A) = 0.75\,N(A)$ is never more than $0.75$. Each trip round the loop makes the wave smaller, whatever its size.

   </details>

4. <!-- q: sketch id="b9378d49" -->
   A saturation (slope 1, limit 1) is in two loops, one with $|L(j\omega_c)| = 1.25$ and one with $0.75$. Sketch both balance curves $B(A) = N(A)\,|L(j\omega_c)|$. Draw the line $B = 1$ and mark any crossing.

   <details><summary>Answer</summary>

   ![Answer sketch: the upper curve starts at 1.25 and falls through 1 at size 1.46. The lower curve starts at 0.75 and stays below 1.](images/ct-w34-63-sat-balance.svg)

   What to check:
   - Both curves are flat up to $A = 1$, at $1.25$ and $0.75$. Then both fall.
   - Only the upper curve crosses $B = 1$, at about $A = 1.46$. It is falling there, so the swing is stable.
   - The lower curve never reaches 1, so no swing is predicted.

   </details>

## Before moving on
<!-- bite: 39a67599-4af4-4b0d-bf51-f013e001c77b -->

Find where $L$ crosses the negative real axis. Its distance from 0 is $|L(j\omega_c)|$. Then find the size $A$ that makes $N(A)\,|L(j\omega_c)| = 1$.

**Done when** you can do worked example 1 without looking, and explain why a falling balance curve means a stable swing.

**Next:** [[control-theory/111-nonlinear-design-1|111 — Nonlinear Design 1: Describing Functions and Gain Scheduling]], which uses the same gain $N(A)$ to design loops, so you can see a swing coming before you build anything.

## Related
<!-- bite: c2136f7a-3bdd-47fd-8fe6-a5da800d1e75 -->

- Previous: [[control-theory/109-absolute-stability-2|109 — Absolute Stability 2: The Popov Criterion]], which proves that some loops always settle.
- [[control-theory/93-limit-cycles-1|93 — Limit Cycles 1: Stable, Unstable and Semi-Stable]], with the same kind of swing seen on the phase plane.
- [[control-theory/index|Control theory map]]

## About this lesson
<!-- bite: bc7f3daa-06b7-4473-a3ba-89a7d26e351b -->

**Level:** Advanced, written for a beginner who has read the lessons listed at the top. **Covers:** the amplitude envelope, the equivalent gain of a relay and a saturation, finding the size and frequency of a swing, telling a stable swing from an unstable one, and checking the answer by simulation.

**Where it sits:** lesson 110 of 122, between absolute stability ([[control-theory/108-absolute-stability-1|lesson 108]] and [[control-theory/109-absolute-stability-2|lesson 109]]) and nonlinear design, which starts at [[control-theory/111-nonlinear-design-1|lesson 111]].

**Source:** the SSG 531 course outline in the [[old-unilag-systems-engineering/index|Old UNILAG Systems Engineering]] course guide. Pictures and numbers are checked in `scripts/diagrams/control_wave34.py` and `control_ssg531.py`.
