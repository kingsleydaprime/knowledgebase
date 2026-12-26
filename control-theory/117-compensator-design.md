---
id: 4fd824e4-b052-4490-b751-1a68430d77ae
---

# Compensator Design

**When more gain makes a loop shake and less gain makes it lazy, a compensator gives each frequency its own gain.**

## Before you start
<!-- bite: 85ef3bac-69be-4d09-aaba-86e3b8a9ce08 -->

- You can read a Bode plot, and find the crossover frequency and the phase margin: [[control-theory/45-frequency-response-3|Loop Shaping, Bandwidth and Margins]].
- You know the velocity constant $K_v$: [[control-theory/27-steady-state-error-2|Steady-State Error 2]].
- It helps to have seen the same compensators on a root locus: [[control-theory/40-root-locus-design-1|Design by Root Locus 1]].

**After this lesson you will be able to:**

1. Find the biggest phase that a lead compensator gives, and where it gives it.
2. Design a lead compensator, step by step, for a phase margin.
3. Design a lag compensator for the same job, and say what it costs.
4. Join the two into a lag-lead compensator.

## What a compensator is
<!-- bite: 1ad447a7-c3c7-4a7f-a5f6-acdc7c8dc9a5 -->

A motor turns a solar panel so that it always faces the sun. The sun never stops moving, so the panel is always a little behind. You turn the gain up to make it follow closely. It does, but now each time a cloud passes, the panel swings past the sun, back again, and past it again. Turn the gain down, and the swinging stops, but the panel lags far behind. What do you do?

You stop asking one number to do two jobs.

> **A compensator is a small system with its own poles and zeros, placed in a control loop so that the loop meets its specification.**

It "compensates", which means that it makes up for what the plant lacks. Now the words:

1. **Specification**: the numbers you were asked to meet, such as "an error under 0.1 degrees".
2. **Plant**: the thing you control. Here it is the panel and its motor.

![A loop. The error goes into the compensator Gc, then into the panel and motor G, and the angle of the panel is fed back and taken away from the direction of the sun.](images/cd-loop.svg)

## Think of it like this
<!-- bite: 24bd751e-88c4-4dac-8055-ab203dc22f8b -->

A church has one volume knob for the whole choir. When the bass is too weak and somebody turns it up, the high voices start to scream in the speaker. So they buy a mixer with a knob for low notes and a knob for high notes. Now the bass can be loud while the high notes stay calm.

Slow changes are the bass, and they decide how closely the panel follows the sun. Fast changes are the high notes, and they decide whether it swings. A compensator is the mixer.

Where it stops matching: on a mixer the knobs don't touch each other. In a loop, whenever you change the gain at some frequency, the phase moves too.

## Terms used in compensator design
<!-- bite: 78dd1f63-0c7a-4365-b910-7859e3324171 -->

1. **Phase lead**: This means that the output wave runs ahead of the input wave. It adds to the phase margin.
2. **Phase lag**: This means that the output wave runs behind. It takes away from the phase margin.
3. **Lead compensator**: This gives phase lead near the crossover frequency.
4. **Lag compensator**: This makes the gain at low frequencies bigger than at high ones. Its phase lag is the price.
5. **Lag-lead compensator**: This is also called a **lead-lag compensator**. It has one of each, in series.
6. **Corner frequency**: This is the frequency at which a zero or a pole starts to bend the Bode plot.

## One formula for both
<!-- bite: ab193da8-7d2d-40a8-a786-d818cb5a0610 -->

$$G_c(s) = K\,\dfrac{1 + \dfrac{s}{z_c}}{1 + \dfrac{s}{p_c}}$$

- $K$ is the gain for slow signals. Put $s = 0$ and only $K$ is left.
- $z_c$ is the corner of the zero, and $p_c$ is the corner of the pole, both in rad/s.

Everything depends on which corner comes first:

- **Lead**: the zero comes first, $z_c < p_c$.
- **Lag**: the pole comes first, $p_c < z_c$.

On the root locus we wrote it as $K_c\dfrac{s + z_c}{s + p_c}$. It is the same compensator, with $K = K_c\dfrac{z_c}{p_c}$.

![The Bode plot of a lead compensator. The gain climbs from 0 to 19 decibels, and the phase makes a hill whose top is at 6 radians a second.](images/cd-lead.svg)

## The top of the hill
<!-- bite: 93d8c429-1e12-45be-8ce9-67ec591d5bea -->

The phase of a lead is a hill. We want the top of the hill to stand exactly at the crossover, so we must know how high it is and where it is. Let $\alpha = \dfrac{p_c}{z_c}$, the distance between the two corners.

$$\omega_m = \sqrt{z_c\,p_c}, \qquad \sin\phi_m = \dfrac{p_c - z_c}{p_c + z_c}, \qquad \text{extra gain at } \omega_m = \sqrt{\alpha}$$

- $\omega_m$ is where the top is.
- $\phi_m$ is how high it is, in degrees.
- The lead also raises the gain at that place, by $\sqrt{\alpha}$.

When we know the phase we want and need the corners, we turn the middle one round:

$$\alpha = \dfrac{1 + \sin\phi_m}{1 - \sin\phi_m}$$

One lead can give about 60° in practice. More than that needs corners so far apart that the loop starts to hear all the noise. If you need more, use two leads.

## Worked example 1: how much lead is in it?
<!-- bite: 2dc54229-3f26-45bb-a560-6725478a640c -->

**What we know:** $G_c(s) = \dfrac{1 + s/2}{1 + s/18}$, so $z_c = 2$ and $p_c = 18$ rad/s. **What we want:** $\omega_m = ?$, $\phi_m = ?$, extra gain $= ?$

$$\begin{aligned}
\omega_m &= \sqrt{z_c\,p_c} &&\text{put the values in} \\
\omega_m &= \sqrt{2 \times 18} &&\text{multiply} \\
\omega_m &= \sqrt{36} &&\text{take the square root} \\
\omega_m &= \mathbf{6 \text{ rad/s}}
\end{aligned}$$

$$\begin{aligned}
\sin\phi_m &= \dfrac{p_c - z_c}{p_c + z_c} &&\text{put the values in} \\
\sin\phi_m &= \dfrac{18 - 2}{18 + 2} &&\text{subtract on top} \\
\sin\phi_m &= \dfrac{16}{18 + 2} &&\text{add below} \\
\sin\phi_m &= \dfrac{16}{20} &&\text{divide} \\
\sin\phi_m &= 0.8 &&\text{take the inverse sine} \\
\phi_m &= \mathbf{53.1°}
\end{aligned}$$

$$\begin{aligned}
\text{extra gain} &= \sqrt{\dfrac{p_c}{z_c}} &&\text{put the values in} \\
\text{extra gain} &= \sqrt{\dfrac{18}{2}} &&\text{divide} \\
\text{extra gain} &= \sqrt{9} &&\text{take the square root} \\
\text{extra gain} &= \mathbf{3}
\end{aligned}$$

Look back at the picture of the hill: the dashed line stands at 6 rad/s, right under the top.

**Your turn.** A lead has its zero at 5 rad/s and its pole at 20 rad/s. Find the same three numbers.

<details><summary>Check</summary>

$$\begin{aligned}
\omega_m &= \sqrt{z_c\,p_c} &&\text{put the values in} \\
\omega_m &= \sqrt{5 \times 20} &&\text{multiply} \\
\omega_m &= \sqrt{100} &&\text{take the square root} \\
\omega_m &= \mathbf{10 \text{ rad/s}}
\end{aligned}$$

$$\begin{aligned}
\sin\phi_m &= \dfrac{p_c - z_c}{p_c + z_c} &&\text{put the values in} \\
\sin\phi_m &= \dfrac{20 - 5}{20 + 5} &&\text{subtract on top} \\
\sin\phi_m &= \dfrac{15}{20 + 5} &&\text{add below} \\
\sin\phi_m &= \dfrac{15}{25} &&\text{divide} \\
\sin\phi_m &= 0.6 &&\text{take the inverse sine} \\
\phi_m &= \mathbf{36.9°}
\end{aligned}$$

The pole is 4 times the zero, so the extra gain is the square root of 4, which is **2**.

</details>

## The solar panel, with gain alone
<!-- bite: 91f6be05-aea6-4d61-969b-75ac01502736 -->

The panel and its motor have $G(s) = \dfrac{1}{s(s + 1)}$. The sun moves steadily, which makes it a ramp, and the error to a ramp is $\dfrac{1}{K_v}$ for each degree a second that it moves.

**The specification:** $K_v = 10$, and a phase margin of at least 45°.

First, the gain. $K_v$ is what is left of $sKG(s)$ at $s = 0$:

$$\begin{aligned}
K_v &= \lim_{s \to 0} sKG(s) &&\text{put the plant in, and cancel the s} \\
K_v &= \lim_{s \to 0} \dfrac{K}{s + 1} &&\text{let s become 0} \\
K_v &= K
\end{aligned}$$

So $K = \mathbf{10}$. The crossover, where the gain falls to 1, is then at $\omega_c = 3.1$ rad/s:

$$\begin{aligned}
PM &= 180° - 90° - \tan^{-1}\omega_c &&\text{put the value in} \\
PM &= 180° - 90° - \tan^{-1}3.1 &&\text{find the angle} \\
PM &= 180° - 90° - 72° &&\text{subtract} \\
PM &= \mathbf{18°}
\end{aligned}$$

We wanted 45°. With 18° the panel swings 60% past the sun, and takes 7 seconds to calm down.

![The Bode plot of the solar panel with a gain of 10. At the crossover, 3.1 radians a second, the phase is only 18 degrees above minus 180.](images/cd-plain.svg)

## Lead design on one page
<!-- bite: 5903a4df-6783-4ab2-a4b3-03567115d799 -->

1. **Set $K$** from the steady error.
2. **Find the phase margin** with $K$ alone.
3. **Phase to add:** $\phi_m = $ wanted $-$ present $+$ about 6° extra.
4. **Spread the corners:** $\alpha = \dfrac{1 + \sin\phi_m}{1 - \sin\phi_m}$.
5. **New crossover:** the frequency where the loop, with $K$ alone, has a gain of $\dfrac{1}{\sqrt{\alpha}}$. Call it $\omega_m$.
6. **Corners:** $z_c = \dfrac{\omega_m}{\sqrt{\alpha}}$ and $p_c = \omega_m\sqrt{\alpha}$.
7. **Check** the new phase margin. If it falls short, add a few degrees in step 3 and repeat.

**Traps:**

- Step 3 has a few degrees extra because the lead raises the gain. That pushes the crossover to a higher frequency, where the plant itself has less phase left.
- Step 5 uses $\dfrac{1}{\sqrt{\alpha}}$, not 1. The lead will lift that gain back to 1.

## Worked example 2: a lead for the solar panel
<!-- bite: 55de7755-f4aa-4a3f-b610-0b87beae2db9 -->

**What we know:** $K = 10$, present phase margin 18°, wanted 45°. **What we want:** $z_c = ?$, $p_c = ?$

**Phase to add.**

$$\begin{aligned}
\phi_m &= \text{wanted} - \text{present} + \text{extra} &&\text{put the values in} \\
\phi_m &= 45° - 18° + 6° &&\text{work it from the left} \\
\phi_m &= \mathbf{33°}
\end{aligned}$$

**Spread.** From a calculator, the sine of 33° is 0.545.

$$\begin{aligned}
\alpha &= \dfrac{1 + \sin\phi_m}{1 - \sin\phi_m} &&\text{put the value in} \\
\alpha &= \dfrac{1 + 0.545}{1 - 0.545} &&\text{add on top} \\
\alpha &= \dfrac{1.545}{1 - 0.545} &&\text{subtract below} \\
\alpha &= \dfrac{1.545}{0.455} &&\text{divide} \\
\alpha &= 3.4
\end{aligned}$$

Take $\alpha = \mathbf{4}$. It is a little more than we need, and its square root is a clean 2.

**New crossover.** We need the gain of $\dfrac{10}{s(s + 1)}$ to be $\dfrac{1}{2}$. Well above 1 rad/s, that gain is close to $\dfrac{10}{\omega^2}$:

$$\begin{aligned}
\dfrac{K}{\omega_m^2} &= \dfrac{1}{\sqrt{\alpha}} &&\text{put the values in} \\
\dfrac{10}{\omega_m^2} &= \dfrac{1}{2} &&\text{cross-multiply} \\
20 &= \omega_m^2 &&\text{take the square root} \\
4.47 &= \omega_m
\end{aligned}$$

The true gain is slightly smaller than $\dfrac{10}{\omega^2}$, so take $\omega_m = \mathbf{4.4}$ rad/s.

**Corners.**

$$\begin{aligned}
z_c &= \dfrac{\omega_m}{\sqrt{\alpha}} &&\text{put the values in} \\
z_c &= \dfrac{4.4}{2} &&\text{divide} \\
z_c &= \mathbf{2.2 \text{ rad/s}}
\end{aligned}$$

$$\begin{aligned}
p_c &= \omega_m\sqrt{\alpha} &&\text{put the values in} \\
p_c &= 4.4 \times 2 &&\text{multiply} \\
p_c &= \mathbf{8.8 \text{ rad/s}}
\end{aligned}$$

$$G_c(s) = 10\,\dfrac{1 + s/2.2}{1 + s/8.8}$$

## Did the lead work?
<!-- bite: 43f041ba-82d3-4286-b16e-cb83dc13094d -->

$\alpha = 4$ gives a hill of 36.9°. At 4.4 rad/s the plant takes $90° + \tan^{-1}4.4 = 167.2°$:

$$\begin{aligned}
PM &= 180° - \text{plant lag} + \phi_m &&\text{put the values in} \\
PM &= 180° - 167.2° + 36.9° &&\text{work it from the left} \\
PM &= \mathbf{49.7°}
\end{aligned}$$

That is above 45°, and $K_v$ is still 10. The panel now swings 23% past instead of 60%, and it is calm after 1.2 seconds instead of 7.

![The Bode plot with and without the lead. The lead pushes the phase up around 4.4 radians a second, where the new crossover is, and leaves the gain at low frequencies alone.](images/cd-lead-design.svg)

## Lag design on one page
<!-- bite: d01cfd6f-a3ba-43e5-86f7-90c67aea87d4 -->

A lag compensator does it the other way round. It doesn't lift the phase. It pulls the crossover **down** to a slower place, where the plant still has plenty of phase.

1. **Set $K$** from the steady error.
2. **Find a new crossover** $\omega_c$, where the loop with $K$ alone has the wanted margin plus about 6°.
3. **Read the gain there.** Call it $\beta$. The lag must divide it by $\beta$.
4. **Zero:** $z_c = \dfrac{\omega_c}{10}$, far enough below the crossover.
5. **Pole:** $p_c = \dfrac{z_c}{\beta}$.
6. **Check** the new phase margin.

**Traps:**

- The 6° pays for the last bit of the lag's own phase, which still reaches the crossover.
- Don't put the zero close to the crossover to "speed it up". Its phase lag then eats your margin.

![The Bode plot of a lag compensator. The gain falls from 0 to minus 20 decibels between the two corners, and the phase makes a valley there, then comes back to 0.](images/cd-lag.svg)

## Worked example 3: a lag for the solar panel
<!-- bite: 6ed393a9-c286-4733-ac5c-6229534f27ec -->

**What we know:** $K = 10$, wanted phase margin 45°. **What we want:** $z_c = ?$, $p_c = ?$

**New crossover.** We look for $45° + 6° = 51°$ of margin:

$$\begin{aligned}
PM &= 180° - 90° - \tan^{-1}\omega_c &&\text{put 51° in} \\
51° &= 90° - \tan^{-1}\omega_c &&\text{take the angle to the left, and 51° to the right} \\
\tan^{-1}\omega_c &= 39° &&\text{take the tangent} \\
\omega_c &= \mathbf{0.8 \text{ rad/s}}
\end{aligned}$$

**Gain there.** First the size of the $s + 1$ part, at $s = j\omega_c$:

$$\begin{aligned}
|j\omega_c + 1| &= \sqrt{\omega_c^2 + 1} &&\text{put the value in} \\
|j\omega_c + 1| &= \sqrt{0.8^2 + 1} &&\text{square 0.8} \\
|j\omega_c + 1| &= \sqrt{0.64 + 1} &&\text{add} \\
|j\omega_c + 1| &= \sqrt{1.64} &&\text{take the square root} \\
|j\omega_c + 1| &= 1.28
\end{aligned}$$

$$\begin{aligned}
\beta &= \dfrac{10}{\omega_c\,|j\omega_c + 1|} &&\text{put the values in} \\
\beta &= \dfrac{10}{0.8 \times 1.28} &&\text{multiply below} \\
\beta &= \dfrac{10}{1.024} &&\text{divide} \\
\beta &= 9.8
\end{aligned}$$

Take $\beta = \mathbf{10}$.

**Corners.**

$$\begin{aligned}
z_c &= \dfrac{\omega_c}{10} &&\text{put the value in} \\
z_c &= \dfrac{0.8}{10} &&\text{divide} \\
z_c &= \mathbf{0.08 \text{ rad/s}}
\end{aligned}$$

$$\begin{aligned}
p_c &= \dfrac{z_c}{\beta} &&\text{put the values in} \\
p_c &= \dfrac{0.08}{10} &&\text{divide} \\
p_c &= \mathbf{0.008 \text{ rad/s}}
\end{aligned}$$

$$G_c(s) = 10\,\dfrac{1 + s/0.08}{1 + s/0.008}$$

**Check.** At 0.8 rad/s the lag costs 5.1° of phase, so the margin is $51.3° - 5.1° = \mathbf{46.2°}$. That passes.

![The Bode plot with and without the lag. Between 0.008 and 0.08 radians a second the lag pulls the gain down, so the crossover moves from 3.1 to 0.8 radians a second.](images/cd-lag-design.svg)

## Same margin, different life
<!-- bite: 87ad637a-de77-4b33-98dc-17cec09c72e3 -->

Both designs have $K_v = 10$, and both have a margin of about 45°. Now watch the panel after a sudden step:

![Three step responses. With gain alone the output swings to 1.6 and rings. With the lead it rises fast, passes by 23 percent and settles in 1.2 seconds. With the lag it rises slowly, passes by 26 percent, and is still settling at 12 seconds.](images/cd-steps.svg)

| | Lead | Lag |
| :-- | :-- | :-- |
| What it does | lifts the phase | pulls the crossover down |
| New crossover | 4.4 rad/s, faster | 0.8 rad/s, slower |
| Settling time | 1.2 s | 16 s |
| Fast noise | gets louder, by $\alpha$ | no louder than the plant with a gain of 1 |
| It acts like | PD control | PI control |

So choose by asking what you lack. If the loop must be **quicker or steadier**, use a lead. If it is quick enough and the sensor is noisy, use a lag.

## Worked example 4: a lag and a lead together
<!-- bite: 3ae608da-e13b-4de4-b3a9-77c1b652c13d -->

The owner is happy with the lead design, but now wants the steady error four times smaller: $K_v = 40$. Raising the gain to 40 alone would ruin the margin. So keep the lead, and add a lag that lifts only the slow signals.

**What we know:** the lead design crosses over at 4.4 rad/s with a margin of 49.7°; $K_v$ must go from 10 to 40. **What we want:** the lag's corners $= ?$, new $PM = ?$

$$\begin{aligned}
\beta &= \dfrac{K_v \text{ wanted}}{K_v \text{ present}} &&\text{put the values in} \\
\beta &= \dfrac{40}{10} &&\text{divide} \\
\beta &= \mathbf{4}
\end{aligned}$$

Put the zero about ten times below the crossover, at $z_c = \mathbf{0.4}$ rad/s:

$$\begin{aligned}
p_c &= \dfrac{z_c}{\beta} &&\text{put the values in} \\
p_c &= \dfrac{0.4}{4} &&\text{divide} \\
p_c &= \mathbf{0.1 \text{ rad/s}}
\end{aligned}$$

$$G_c(s) = 40 \times \dfrac{1 + s/0.4}{1 + s/0.1} \times \dfrac{1 + s/2.2}{1 + s/8.8}$$

At 4.4 rad/s the lag costs only 3.9°, so the margin is $49.7° - 3.9° = \mathbf{45.8°}$. The crossover stays where it was, because far above its corners the lag divides by 4 and cancels the bigger $K$.

![Two Bode plots, with the lead only and with the lag and the lead. They are the same above 1 radian a second, but the lag-lead has more gain at low frequencies.](images/cd-both.svg)

## Lag-lead or lead-lag?
<!-- bite: f2ea87a9-624f-44f3-a454-7d7c183ea299 -->

You will meet both names, and they mean the same pair of parts. "Lag-lead" follows the frequency axis: the lag works at the low end, and the lead near the crossover. Most people design the lead first and the lag second, as we did, because the lead decides where the crossover is.

Here is what each step bought us, for a sun that moves at one degree a second:

![Three bars for the steady error. A gain of 1 gives 1 degree, the lead or the lag with a gain of 10 gives 0.1, and the lag-lead with a gain of 40 gives 0.025.](images/cd-ramp.svg)

## Common pitfalls
<!-- bite: 052afc8f-5bad-4dcc-8d78-d0c905a81e56 -->

1. **Mixing up the corners.** In a lead the zero is the smaller number. If your "lead" has its pole first, you have built a lag.
2. **Forgetting $\sqrt{\alpha}$.** The lead moves the crossover. If you design at the old one, the hill stands in the wrong place.
3. **Asking one lead for 80°.** That needs $\alpha$ of about 130, and the noise is then 130 times louder. Use two leads.
4. **Thinking that a lag's phase helps.** It never does. The lag works through its gain, and its phase is only a cost.
5. **Stopping at the margin.** Always look at the step response too. The lag passes the margin test and is still slow.

## Check your understanding
<!-- bite: b4062238-4b86-4825-a59f-1d0f1383d85a -->

1. <!-- q: mcq id="b01ca6ad" -->
   A compensator has its zero at 30 rad/s and its pole at 3 rad/s. What is it?

   - [ ] A lead compensator
   - [x] A lag compensator
   - [ ] A lag-lead compensator

   <details><summary>Answer</summary>

   A lag. The pole comes first, so the gain falls between 3 and 30 rad/s.

   </details>

2. <!-- q: mcq id="d617a9b6" -->
   A loop follows a ramp closely enough, but it swings too much and must also be faster. Which compensator do you try first?

   - [x] A lead
   - [ ] A lag
   - [ ] A smaller gain

   <details><summary>Answer</summary>

   A lead. It adds phase margin and moves the crossover up. A lag would calm the loop, but it would also make it slower. A smaller gain would spoil the ramp error.

   </details>

3. <!-- q: gap id="d9b2564a" answers="crossover;phase" -->
   A lag compensator raises the phase margin by moving the ___ frequency down, to a place where the plant has lost less ___.

   <details><summary>Answer</summary>

   Crossover, phase. The lag's own phase only gets in the way.

   </details>

4. <!-- q: mcq id="474a9e62" -->
   Why do we add about 6 extra degrees when we design a lead?

   - [ ] To make up for noise in the sensor
   - [x] Because the lead moves the crossover up, where the plant has less phase left
   - [ ] Because the lead's hill is always 6° lower than the formula says

   <details><summary>Answer</summary>

   The lead raises the gain, so the crossover moves to a higher frequency. The plant's own phase is lower there.

   </details>

5. <!-- q: open id="2ef834b0" -->
   A lead and a lag give the same phase margin and the same ramp error. Give one reason to choose the lag anyway.

   <details><summary>Answer</summary>

   The lead makes fast noise louder, and the lag doesn't. If the sensor is noisy, or the motor must not work so hard, the slower lag design is kinder.

   </details>

## Check your understanding: worked problems
<!-- bite: 02a92d04-a8e6-40f0-b2f3-f6c1292a75e9 -->

1. <!-- q: exact id="76dd9d4e" answer="12" -->
   A lead compensator has its zero at 4 rad/s and its pole at 36 rad/s. At what frequency, in rad/s, does it give its biggest phase lead?

   <details><summary>Answer</summary>

   **What we know:** $z_c = 4$, $p_c = 36$ rad/s. **What we want:** $\omega_m = ?$

   $$\begin{aligned}
   \omega_m &= \sqrt{z_c\,p_c} &&\text{put the values in} \\
   \omega_m &= \sqrt{4 \times 36} &&\text{multiply} \\
   \omega_m &= \sqrt{144} &&\text{take the square root} \\
   \omega_m &= \mathbf{12 \text{ rad/s}}
   \end{aligned}$$

   </details>

2. <!-- q: exact id="c28bd281" answer="3" -->
   A lead compensator must give 30° of phase lead. What must $\alpha$ be?

   <details><summary>Answer</summary>

   **What we know:** $\phi_m = 30°$. **What we want:** $\alpha = ?$

   $$\begin{aligned}
   \alpha &= \dfrac{1 + \sin\phi_m}{1 - \sin\phi_m} &&\text{put the value in} \\
   \alpha &= \dfrac{1 + 0.5}{1 - 0.5} &&\text{add on top} \\
   \alpha &= \dfrac{1.5}{1 - 0.5} &&\text{subtract below} \\
   \alpha &= \dfrac{1.5}{0.5} &&\text{divide} \\
   \alpha &= \mathbf{3}
   \end{aligned}$$

   </details>

3. <!-- q: exact id="07ae1c6a" answer="0.05" -->
   A lag compensator must divide the gain by 8, and the new crossover is at 4 rad/s. Put the zero ten times below the crossover. Where is the pole, in rad/s?

   <details><summary>Answer</summary>

   **What we know:** $\beta = 8$, $\omega_c = 4$ rad/s, so $z_c = 4/10 = 0.4$ rad/s. **What we want:** $p_c = ?$

   $$\begin{aligned}
   p_c &= \dfrac{z_c}{\beta} &&\text{put the values in} \\
   p_c &= \dfrac{0.4}{8} &&\text{divide} \\
   p_c &= \mathbf{0.05 \text{ rad/s}}
   \end{aligned}$$

   </details>

4. <!-- q: exact id="3083c051" answer="35" -->
   A loop has a phase margin of 20°. You want 50°, and you allow 5° extra. How many degrees must the lead give?

   <details><summary>Answer</summary>

   **What we know:** present 20°, wanted 50°, extra 5°. **What we want:** $\phi_m = ?$

   $$\begin{aligned}
   \phi_m &= \text{wanted} - \text{present} + \text{extra} &&\text{put the values in} \\
   \phi_m &= 50° - 20° + 5° &&\text{work it from the left} \\
   \phi_m &= \mathbf{35°}
   \end{aligned}$$

   </details>

## Flashcards
<!-- bite: d7959a01-381a-4a6b-8adc-57c98ea23431 -->

1. <!-- card: id="ddbc0ae4" --> How do you tell a lead from a lag by their corners?

   <details><summary>Answer</summary>

   In a lead the zero comes first, $z_c < p_c$. In a lag the pole comes first.

   </details>

2. <!-- card: id="d8b03fb4" --> At what frequency does a lead give its biggest phase?

   <details><summary>Answer</summary>

   At $\omega_m = \sqrt{z_c\,p_c}$.

   </details>

3. <!-- card: id="1ac43386" --> How do you find $\alpha$ from the phase you need?

   <details><summary>Answer</summary>

   $\alpha = \dfrac{1 + \sin\phi_m}{1 - \sin\phi_m}$: one plus the sine, over one minus the sine.

   </details>

4. <!-- card: id="cb367d82" --> How does a lag compensator raise the phase margin?

   <details><summary>Answer</summary>

   It lowers the gain, so the crossover moves down to where the plant has more phase left.

   </details>

5. <!-- card: id="c953ca0b" --> Which three-term controllers do a lead and a lag act like?

   <details><summary>Answer</summary>

   A lead acts like PD, and a lag acts like PI. A lag-lead acts like PID.

   </details>

## Practice — independent task
<!-- bite: 14dd3a66-e8e3-4116-a8a4-7953268f59bf -->

Take the plant $G(s) = \dfrac{1}{s(s + 2)}$. Ask for $K_v = 8$ and a phase margin of at least 50°.

1. Find $K$, the crossover and the phase margin with $K$ alone.
2. Design a lead. Then design a lag for the same specification.
3. Check both margins at their new crossovers.

**Done when:** both designs have $K_v = 8$ and a margin of at least 50°, and you can say which one is faster without drawing a step response.

## Before moving on
<!-- bite: e3dc3e89-d630-4f38-bb74-b23cc222d385 -->

You are done when you can, with the lesson closed:

- [ ] Write the compensator with its two corners, and say which one is a lead.
- [ ] Design a lead in seven steps, and explain the $\sqrt{\alpha}$.
- [ ] Design a lag in six steps, and say what it costs.
- [ ] Join the two when both the error and the speed matter.

Every design here trusted one model of the panel. But what if the real motor is weaker than you think, and the wind keeps pushing? **Next:** [[control-theory/118-h2-and-h-infinity-control|H2 and H-Infinity Control]], which designs for the worst case.

## Related
<!-- bite: 567a6be6-a116-42aa-a902-4dc403e0f539 -->

- [[control-theory/41-root-locus-design-2|Design by Root Locus 2]]: the same two compensators, placed by angles on the root locus
- [[control-theory/32-pid-control-1|PID Control 1]]: the three-term controller that a lag-lead imitates

## About this lesson
<!-- bite: 7ade7c61-9402-4831-8ded-6977abdb003b -->

**Level:** Intermediate. **Covers:** lead, lag and lag-lead compensators designed on the Bode plot for a steady error and a phase margin. Part of the LAG-EEG 526 (Synthesis and Analysis of Control Systems) outline in the [[unilag-ccmas-systems-engineering/index|CCMAS Systems Engineering]] course guide. The solar panel's model is made up, with easy numbers. Every number is checked, and every picture drawn, by `scripts/diagrams/compensators.py`.
