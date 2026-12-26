---
id: 736e4de7-5d11-441c-b941-bfefca4a0cca
---

# The Postulates of Systems Analysis

**Three simple rules, accepted without proof, are enough to write the equations of a whole system.**

## Before you start
<!-- bite: f1488851-735d-4aa1-8885-f73ebef63094 -->

- You know why a system can fail even when every part of it works: [[systems-engineering/01-what-systems-engineering-is|What Systems Engineering Is]].
- You can solve a small equation, such as $10q = 60$.

**What you will be able to do after this lesson:**

1. Say what a postulate is, and state the three postulates of systems analysis.
2. Tell a through variable from an across variable.
3. Use the three postulates to find what happens inside a system.
4. Test whether a system is linear.

## What the postulates are
<!-- bite: f6a32097-db77-4335-b96c-205fb8dedf92 -->

There is a fountain in front of a hotel. Today the water is only coughing. The pump man says the pump is fine. The filter man says the filter is fine. The manager is looking at you, because you are the one with the calculator.

You need a way to study all the parts **together**. That is systems analysis:

> **Systems analysis is the study of a system by breaking it into its components, describing each one, and working out how they behave together.**

But every calculation must start from somewhere. We start from three rules, and each one is called a postulate:

> **A postulate is a statement that is accepted as true without proof, as the starting point for reasoning.**

"Without proof? So you people just guessed?" No, please. **Accepted** means that everybody has tested these rules for many years, and they keep working. We don't derive them from anything simpler. We use them to derive everything else.

## Think of it like this
<!-- bite: a750a378-5f85-4d01-8741-b9b286086f64 -->

Before a game of ludo, everybody agrees on the rules: a six brings out a seed, and you move clockwise. Nobody proves them. But once they are agreed, you can work out whether any move is right.

The postulates do the same job. Agree on three rules, and you can work out any fountain, circuit or suspension.

**Where this picture stops working.** People invented the rules of ludo, and your cousin changes them when he is losing. The postulates must agree with what we **measure**. If the fountain disagrees with your equation, the fountain wins.

## The system, its components and its boundary
<!-- bite: 2209149f-f117-404f-9cbc-47e964b31bd3 -->

> **A system is a set of components that are joined together and work as a whole to do a job.**

![A fountain as a system. Water goes from the pool to the pump, through the filter, to the spout, and falls back into the pool. A dashed boundary goes round them. Electricity, wind and visitors are outside.](images/post-fountain.svg)

1. **Component**: one part that we study as a single piece. Here they are the pool, the pump, the filter and the spout.
2. **Joint**: also called a **node** or a **vertex**. It is a place where components meet.
3. **Loop**: also called a **circuit**. It is a path that brings you back to where you started. The water does this all day.
4. **Boundary**: the line that we draw between the system and everything else.
5. **Environment**: everything outside the boundary that can affect the system, such as the electricity and the wind.

**You** choose the boundary. For the hotel's light bill, you would draw it round the whole hotel.

## Two things to measure
<!-- bite: 46a69631-bd27-46f1-a922-add42c0697f0 -->

What can you measure on a filter? Only two things matter, and you measure them in two different ways.

![A filter in a pipe. One meter sits in the pipe and reads the flow that goes through, 5 litres a minute. Two gauges, one on each side, read 50 and 30 kilopascals, so the pressure across is 20.](images/post-variables.svg)

> **A through variable is a quantity that passes through a component and is measured at one point.**

> **An across variable is a quantity that is measured between the two ends of a component.**

For the filter, the **flow** goes through: 5 litres go in each minute, and the same 5 come out. The **pressure** is across: 50 kilopascals (kPa) before the filter and 30 after it, so the difference is 20 kPa.

| System | Through | Across |
| --- | --- | --- |
| Water | flow | pressure difference |
| Electricity | current | voltage |
| Springs and masses | force | difference in movement |
| Heat | heat flow | temperature difference |

Ask yourself: "Must I cut the pipe and put my meter **in** it, or can I touch the two **ends**?" In it means through. The two ends mean across.

## Postulate 1: the component postulate
<!-- bite: 2548d799-a049-47ee-adba-1b338734b9fc -->

Now that we can measure, let's describe one component.

> **The component postulate: the behaviour of a component is completely described by an equation between its across variable and its through variable, and the equation doesn't depend on what the component is joined to.**

Relax, it's saying two small things:

- **One equation tells the whole story** of that component.
- **The story doesn't change when it moves house.** Test the filter on your table, and it will obey the same equation in the fountain.

For a simple filter, twice the flow needs twice the pressure:

$$p = R \times q$$

Here $p$ is the pressure across the filter, $q$ is the flow through it, and $R$ is its **resistance**: how many kPa it takes to push 1 litre a minute through.

![A straight line graph of pressure across the filter against flow through it. It passes through 5 litres a minute at 20 kilopascals and 8 litres a minute at 32 kilopascals.](images/post-component.svg)

This is the postulate that lets the pump man and the filter man work in different towns.

## Worked example 1: test it on the table, use it in the fountain
<!-- bite: df3048c8-4d25-4fd1-a821-c93eb62e1a89 -->

**On a table, a filter needs 20 kPa to pass 5 litres a minute. In a fountain, 8 litres go through it each minute. What is the pressure across it there?**

**What we know:** on the table, $p = 20$ kPa and $q = 5$ L/min. In the fountain, $q = 8$ L/min. **What we want:** $R = ?$, then $p = ?$

Use the table test to find $R$:

$$\begin{aligned}
p &= R \times q &&\text{divide both sides by q} \\
\frac{p}{q} &= R &&\text{put the values in} \\
\frac{20}{5} &= R &&\text{divide} \\
4 &= R
\end{aligned}$$

So $R = 4$ kPa for each litre a minute. By the component postulate, it's still 4 in the fountain:

$$\begin{aligned}
p &= R \times q &&\text{put the values in} \\
p &= 4 \times 8 &&\text{multiply} \\
p &= \mathbf{32 \text{ kPa}}
\end{aligned}$$

Both points are on the line in the graph above. We never tested the filter at 8, and we didn't need to.

## Postulate 2: the continuity postulate
<!-- bite: cf36587c-11de-48c7-97bd-11206e6f483a -->

One component is not a system. What happens where they meet?

> **The continuity postulate: at any joint, the through variables add up to zero, when what comes in is counted as positive and what goes out as negative.**

It is also called the **vertex postulate**. In a circuit, it is **Kirchhoff's current law**.

In simple words: **what goes in must come out.** A joint is only a meeting place. It has no pocket to keep water in.

$$q_1 + q_2 + q_3 = 0$$

A flow that comes out negative isn't a mistake. It only says that the water is going the other way.

## Worked example 2: where the pipe splits
<!-- bite: 82775954-2c3d-4728-a24c-8a64908e2d5e -->

**A pipe brings 8 litres a minute to a joint. There the water splits: 5 litres a minute go to the spout, and the rest goes to a bird bath. How much does the bird bath get?**

**What we know:** in $= 8$ L/min, spout $= 5$ L/min. **What we want:** bird bath $q_b = ?$

$$\begin{aligned}
q_\text{in} - q_\text{spout} - q_b &= 0 &&\text{put the values in} \\
8 - 5 - q_b &= 0 &&\text{subtract 5 from 8} \\
3 - q_b &= 0 &&\text{add } q_b \text{ to both sides} \\
3 &= q_b
\end{aligned}$$

The bird bath gets **3 litres a minute**.

![A joint. A pipe brings 8 litres a minute in. One pipe takes 5 to the spout, and the other takes 3 to the bird bath.](images/post-joint.svg)

Now suppose that you measure only 2 at the bird bath. Where is the last litre? Go and look for wet ground. The postulate has just found a leak for you.

## Postulate 3: the compatibility postulate
<!-- bite: a8aacfbe-8436-456b-a7e9-2291006b1b18 -->

The joints took care of the flow. The loops take care of the pressure.

> **The compatibility postulate: around any closed loop, the across variables add up to zero, when a rise is counted as positive and a drop as negative.**

It is also called the **circuit postulate**. In electricity, it is **Kirchhoff's voltage law**.

Climb the stairs to the roof, walk about, and come back to the gate. However you walked, you went up exactly as much as you came down. If not, please check whether that is still your gate.

$$p_1 + p_2 + p_3 = 0$$

The water does the same thing. The pump lifts its pressure, the parts use it up, and it is back in the pool with nothing left.

## Worked example 3: once around the loop
<!-- bite: 0b03cff3-9f05-4088-ab96-314c26c93440 -->

**In a different fountain, the pump raises the pressure by 50 kPa, and the filter drops it by 18 kPa. Apart from the pool, the only other part is the spout. How much does the spout drop?**

**What we know:** pump $= 50$ kPa, filter $= 18$ kPa. **What we want:** spout $p_s = ?$

$$\begin{aligned}
p_\text{pump} - p_\text{filter} - p_s &= 0 &&\text{put the values in} \\
50 - 18 - p_s &= 0 &&\text{subtract 18 from 50} \\
32 - p_s &= 0 &&\text{add } p_s \text{ to both sides} \\
32 &= p_s
\end{aligned}$$

The spout drops **32 kPa**.

![The pressure on a walk around the loop. It starts at 0 in the pool, the pump lifts it to 50, the filter drops it to 32, and the spout drops it to 0 again.](images/post-loop.svg)

## The whole method on one page
<!-- bite: b6237de8-6abc-4f16-856a-0f6751e3466b -->

![Three boxes. The component postulate gives one equation for each part, the continuity postulate one for each joint, and the compatibility postulate one for each loop.](images/post-three.svg)

1. **Draw** the boundary, the components and the joints.
2. **Name** the through and the across variable of each component, and mark a direction for each one.
3. **Components:** write one equation for each part, such as $p = Rq$.
4. **Joints:** in minus out is zero.
5. **Loops:** rises minus drops is zero.
6. **Solve**, then check that every loop still adds up to zero.

**Two shortcuts.** Parts in **one line** share the same through variable. Parts **side by side**, between the same two joints, share the same across variable.

**The trap:** if you change direction in the middle of a loop, a rise becomes a drop. Pick a direction and stay with it.

## Worked example 4: the whole fountain
<!-- bite: 3481938f-5fd2-4181-a9a7-6cfbbc99a780 -->

**The hotel's pump raises the pressure by 60 kPa. The filter has a resistance of 4, and the spout has 6, in kPa for each litre a minute. They are in one loop. How much water flows, and what does each part drop?**

**What we know:** pump $= 60$ kPa, $R_f = 4$, $R_s = 6$. **What we want:** $q = ?$, $p_f = ?$, $p_s = ?$

There is no split, so by continuity the same $q$ goes through both parts. Go round the loop, and put each component's equation in:

$$\begin{aligned}
p_\text{pump} - p_f - p_s &= 0 &&\text{put in } p = Rq \text{ for each part} \\
p_\text{pump} - R_f q - R_s q &= 0 &&\text{put the values in} \\
60 - 4q - 6q &= 0 &&\text{collect the } q \text{ terms} \\
60 - 10q &= 0 &&\text{add } 10q \text{ to both sides} \\
60 &= 10q &&\text{divide both sides by 10} \\
\mathbf{6} &= q
\end{aligned}$$

So 6 litres flow each minute. Now the drops:

$$\begin{aligned}
p_f &= R_f \times q &&\text{put the values in} \\
p_f &= 4 \times 6 &&\text{multiply} \\
p_f &= \mathbf{24 \text{ kPa}}
\end{aligned}$$

$$\begin{aligned}
p_s &= R_s \times q &&\text{put the values in} \\
p_s &= 6 \times 6 &&\text{multiply} \\
p_s &= \mathbf{36 \text{ kPa}}
\end{aligned}$$

![The fountain loop with its answers. The pump raises 60 kilopascals, the filter drops 24 and the spout drops 36, and 6 litres a minute flow all the way round.](images/post-whole.svg)

Check the loop: 60 up, then 24 and 36 down. We're home. If the real fountain gives only 3 litres a minute, one of the parts isn't obeying its equation any more, and a gauge across each part will tell you which one.

## Your turn: a smaller fountain
<!-- bite: 0d474a62-035a-463b-9a8c-812eb3fcd640 -->

A school has a small fountain. Its pump raises the pressure by 45 kPa. Its filter has a resistance of 2, and its spout has 7. Find the flow and the two drops on paper, before you open the check.

<details><summary>Check</summary>

**What we want:** $q = ?$, $p_f = ?$, $p_s = ?$

$$\begin{aligned}
p_\text{pump} - R_f q - R_s q &= 0 &&\text{put the values in} \\
45 - 2q - 7q &= 0 &&\text{collect the } q \text{ terms} \\
45 - 9q &= 0 &&\text{add } 9q \text{ to both sides} \\
45 &= 9q &&\text{divide both sides by 9} \\
\mathbf{5} &= q
\end{aligned}$$

$$\begin{aligned}
p_f &= R_f \times q &&\text{put the values in} \\
p_f &= 2 \times 5 &&\text{multiply} \\
p_f &= \mathbf{10 \text{ kPa}}
\end{aligned}$$

$$\begin{aligned}
p_s &= R_s \times q &&\text{put the values in} \\
p_s &= 7 \times 5 &&\text{multiply} \\
p_s &= \mathbf{35 \text{ kPa}}
\end{aligned}$$

The drops add up to 45, so the loop closes.

</details>

## Worked example 5: two spouts side by side
<!-- bite: 109913fa-fd6d-4a3a-bfd8-aaf7ed967a25 -->

**A 60 kPa pump feeds two spouts side by side. Spout A has a resistance of 10, and spout B has 15. How much water does the pump move?**

**What we know:** pump $= 60$ kPa, $R_A = 10$, $R_B = 15$. **What we want:** $q_A = ?$, $q_B = ?$, total $q = ?$

Each spout makes its own loop with the pump, so by compatibility each one has the full 60 kPa across it.

$$\begin{aligned}
p &= R_A \times q_A &&\text{put the values in} \\
60 &= 10 \times q_A &&\text{divide both sides by 10} \\
6 &= q_A
\end{aligned}$$

$$\begin{aligned}
p &= R_B \times q_B &&\text{put the values in} \\
60 &= 15 \times q_B &&\text{divide both sides by 15} \\
4 &= q_B
\end{aligned}$$

At the joint, what goes in must come out:

$$\begin{aligned}
q &= q_A + q_B &&\text{put the values in} \\
q &= 6 + 4 &&\text{add} \\
q &= \mathbf{10 \text{ L/min}}
\end{aligned}$$

![A pump feeding two spouts side by side. Spout A takes 6 litres a minute, spout B takes 4, and the pump moves 10.](images/post-parallel.svg)

The easier road gets more water, but the harder road still gets some.

## Worked example 6: the same rules without any water
<!-- bite: 9d406531-43d3-456f-a851-0f000be61e6c -->

**A 50 N load hangs from two springs, side by side, on a bar that stays level. One spring needs 200 N to stretch by 1 metre, and the other needs 300 N. How far does the load go down?**

Now **force** is the through variable, and **stretch** is the across variable.

**What we know:** $F = 50$ N, $K_1 = 200$ N/m, $K_2 = 300$ N/m. **What we want:** $x = ?$

- **Components:** the force in a spring is $K \times x$.
- **Compatibility:** the bar stays level, so both springs stretch by the same $x$.
- **Continuity:** at the bar, the load pulls down, and the two springs pull up.

$$\begin{aligned}
F - K_1 x - K_2 x &= 0 &&\text{put the values in} \\
50 - 200x - 300x &= 0 &&\text{collect the } x \text{ terms} \\
50 - 500x &= 0 &&\text{add } 500x \text{ to both sides} \\
50 &= 500x &&\text{divide both sides by 500} \\
\mathbf{0.1 \text{ m}} &= x
\end{aligned}$$

![A level bar hanging from two springs, with a 50 newton load. Both springs stretch by 0.1 metres. One pulls up with 20 newtons and the other with 30.](images/post-springs.svg)

The load goes down by 10 cm. The springs pull with 20 N and 30 N, which add up to 50. We changed the machine completely, and the three postulates didn't even blink.

## Four assumptions that keep the sums easy
<!-- bite: 3b8600ff-f2a1-4a40-af44-263b2554181b -->

The three postulates are true for simple and difficult systems. Most first courses add four more assumptions, so that the equations can be solved by hand.

![Four boxes: lumped, linear, time-invariant and causal, each with its meaning in a few words.](images/post-assume.svg)

1. **Lumped**: each component is treated as one small piece, as if everything in it happens at one place.
2. **Time-invariant**: the component's equation is the same today and tomorrow.
3. **Causal**: the output depends on what has happened so far, never on what will happen later.
4. **Linear**: it obeys **superposition**.

> **A linear system is one in which the response to several inputs together is the sum of the responses to each input alone.**

It also means that twice the input gives exactly twice the output. Our filter is linear, because its graph is a straight line through zero.

## Worked example 7: is this pipe linear?
<!-- bite: abbc5dc8-2913-47fb-b487-8e09a150c3cb -->

**In a fast, rough pipe, the pressure drop is $p = 0.5q^2$. Is the pipe linear?**

**What we want:** $p = ?$ at a flow of 2, at 4, and at both together, 6. If it's linear, the first two add up to the third.

$$\begin{aligned}
p &= 0.5 \times q^2 &&\text{put 2 in} \\
p &= 0.5 \times 2^2 &&\text{square} \\
p &= 0.5 \times 4 &&\text{multiply} \\
p &= 2 \text{ kPa}
\end{aligned}$$

$$\begin{aligned}
p &= 0.5 \times q^2 &&\text{put 4 in} \\
p &= 0.5 \times 4^2 &&\text{square} \\
p &= 0.5 \times 16 &&\text{multiply} \\
p &= 8 \text{ kPa}
\end{aligned}$$

$$\begin{aligned}
p &= 0.5 \times q^2 &&\text{put 6 in} \\
p &= 0.5 \times 6^2 &&\text{square} \\
p &= 0.5 \times 36 &&\text{multiply} \\
p &= 18 \text{ kPa}
\end{aligned}$$

Now add the first two drops:

$$\begin{aligned}
\text{Total} &= p_\text{at 2} + p_\text{at 4} &&\text{put the values in} \\
\text{Total} &= 2 + 8 &&\text{add} \\
\text{Total} &= \mathbf{10 \text{ kPa}}
\end{aligned}$$

10 is not 18, so the pipe is **not linear**.

![The curve p equals 0.5 q squared. At 6 litres a minute the real drop is 18 kilopascals, but adding the drops at 2 and 4 gives only 10.](images/post-linear.svg)

The three postulates still work for this pipe. Only the shortcut of adding separate answers is lost.

## Mistakes to avoid
<!-- bite: dd845ebf-57fb-4654-bec3-7e5124dc9336 -->

1. **Joining parts that change each other.** The component postulate needs an equation that stays the same. If the pump heats up the filter and makes it softer, put the heat into the equation.
2. **Forgetting the leak.** If in minus out isn't zero, a path is missing from your drawing. Add the leak as a component.
3. **Giving a joint a pocket.** A tank can store water, so it is a component, not a joint.
4. **Mixing up the two rules.** Through variables add at a **joint**. Across variables add around a **loop**.
5. **Using superposition before you test for it.** A graph that isn't a straight line through zero fails the test.

## Check your understanding
<!-- bite: 8be215bc-d9d5-4643-becb-278b96f6e6bc -->

1. <!-- q: mcq id="66312eb1" -->
   What is a postulate?

   - [ ] A result that has been proved from simpler results
   - [x] A statement accepted without proof, as a starting point for reasoning
   - [ ] A guess that nobody has tested
   - [ ] The final answer of a calculation

   <details><summary>Answer</summary>

   It is where the reasoning starts. It isn't proved from anything simpler, but it must agree with what we measure.

   </details>

2. <!-- q: mcq id="fce9d7b9" -->
   Which of these are **through** variables?

   - [x] The current in a wire
   - [ ] The voltage of a battery
   - [x] The water flow in a pipe
   - [ ] The temperature difference between two sides of a wall

   <details><summary>Answer</summary>

   Current and flow pass through a part, so the meter goes in the line. A voltage and a temperature difference need two points.

   </details>

3. <!-- q: gap id="c7bb6c05" answers="joint|node|vertex;loop|circuit" -->
   The through variables add up to zero at any ___, and the across variables add up to zero around any closed ___.

   <details><summary>Answer</summary>

   The first is the continuity postulate, and the second is the compatibility postulate.

   </details>

4. <!-- q: mcq id="9bf362dc" -->
   A company tests a motor in its laboratory, writes its equation, and uses the same equation when the motor is inside a lift. Which postulate allows this?

   - [x] The component postulate
   - [ ] The continuity postulate
   - [ ] The compatibility postulate
   - [ ] Superposition

   <details><summary>Answer</summary>

   A component's equation doesn't depend on what the component is joined to.

   </details>

5. <!-- q: open id="dc4b148b" -->
   State the three postulates of systems analysis in your own words.

   <details><summary>Answer</summary>

   Component: one equation between the across and the through variable describes a component, whatever it is joined to. Continuity: at a joint, the through variables add up to zero. Compatibility: around a closed loop, the across variables add up to zero.

   </details>

6. <!-- q: open id="4256ccb1" -->
   A machine gives an output of 5 when the input is 1, and an output of 7 when the input is 2. Can it be linear? Say why.

   <details><summary>Answer</summary>

   No. In a linear system, twice the input gives twice the output. Twice 5 is 10, but this machine gives 7.

   </details>

## Check your understanding: worked problems
<!-- bite: 446114ac-798a-4024-b16a-4966d9594abc -->

1. <!-- q: exact id="f49baa32" answer="4" -->
   A pipe brings 12 litres a minute to a joint. Two pipes leave with 4.5 and 3.5 litres a minute, and a third pipe takes the rest. How many litres a minute does the third pipe carry?

   <details><summary>Answer</summary>

   **What we want:** $q_3 = ?$

   $$\begin{aligned}
   q_\text{in} - q_1 - q_2 - q_3 &= 0 &&\text{put the values in} \\
   12 - 4.5 - 3.5 - q_3 &= 0 &&\text{subtract 4.5 from 12} \\
   7.5 - 3.5 - q_3 &= 0 &&\text{subtract 3.5 from 7.5} \\
   4 - q_3 &= 0 &&\text{add } q_3 \text{ to both sides} \\
   \mathbf{4} &= q_3
   \end{aligned}$$

   </details>

2. <!-- q: exact id="cea90b4a" answer="5" accept="5 V|5 volts" -->
   A 12 V battery feeds two lamps in one loop. The first lamp drops 7 V. How many volts does the second lamp drop?

   <details><summary>Answer</summary>

   **What we want:** $V_2 = ?$

   $$\begin{aligned}
   V_\text{battery} - V_1 - V_2 &= 0 &&\text{put the values in} \\
   12 - 7 - V_2 &= 0 &&\text{subtract 7 from 12} \\
   5 - V_2 &= 0 &&\text{add } V_2 \text{ to both sides} \\
   \mathbf{5} &= V_2
   \end{aligned}$$

   </details>

3. <!-- q: exact id="86ded889" answer="6" -->
   A pump raises the pressure by 84 kPa. A filter with resistance 5 and a spout with resistance 9 are in the same loop, both in kPa for each litre a minute. How many litres a minute flow?

   <details><summary>Answer</summary>

   **What we want:** $q = ?$

   $$\begin{aligned}
   p_\text{pump} - R_f q - R_s q &= 0 &&\text{put the values in} \\
   84 - 5q - 9q &= 0 &&\text{collect the } q \text{ terms} \\
   84 - 14q &= 0 &&\text{add } 14q \text{ to both sides} \\
   84 &= 14q &&\text{divide both sides by 14} \\
   \mathbf{6} &= q
   \end{aligned}$$

   </details>

4. <!-- q: exact id="d90b9af8" answer="0.15" accept="0.15 m" -->
   A 60 N load hangs from two springs side by side, on a bar that stays level. Their stiffnesses are 150 N/m and 250 N/m. How many metres does the load go down?

   <details><summary>Answer</summary>

   **What we want:** $x = ?$

   $$\begin{aligned}
   F - K_1 x - K_2 x &= 0 &&\text{put the values in} \\
   60 - 150x - 250x &= 0 &&\text{collect the } x \text{ terms} \\
   60 - 400x &= 0 &&\text{add } 400x \text{ to both sides} \\
   60 &= 400x &&\text{divide both sides by 400} \\
   \mathbf{0.15} &= x
   \end{aligned}$$

   </details>

## Flashcards
<!-- bite: 8a024d08-15e4-40e8-8749-72e849d5e15f -->

1. <!-- card: id="0fd3e283" --> What is a postulate?

   <details><summary>Answer</summary>

   A statement accepted as true without proof, as the starting point for reasoning.

   </details>

2. <!-- card: id="bf0319a5" --> State the component postulate.

   <details><summary>Answer</summary>

   One equation between its across and through variables completely describes a component, whatever it is joined to.

   </details>

3. <!-- card: id="4d66e8e6" --> State the continuity (vertex) postulate.

   <details><summary>Answer</summary>

   At any joint, the through variables add up to zero.

   </details>

4. <!-- card: id="ba8b1e28" --> State the compatibility (circuit) postulate.

   <details><summary>Answer</summary>

   Around any closed loop, the across variables add up to zero.

   </details>

5. <!-- card: id="4137e32f" --> How do you measure a through variable, and an across variable?

   <details><summary>Answer</summary>

   Through: put the meter in the line, at one point. Across: touch the two ends.

   </details>

6. <!-- card: id="2fac737d" --> What is superposition?

   <details><summary>Answer</summary>

   The response to several inputs together is the sum of the responses to each one alone. Only linear systems obey it.

   </details>

## Practice — independent task
<!-- bite: 536492a5-5af9-4090-871c-f6715cd16b77 -->

Take a torch: a battery, a switch and a lamp.

1. Draw it. Mark the components, the joints, the loop and your boundary.
2. Name the through and the across variable of the lamp, and say how you would measure each one.
3. Write the component equation of the lamp, with a letter for its resistance.
4. Write one equation for a joint and one for the loop.
5. The torch is on, but the light is weak. Say which two measurements would tell you whether the battery or the lamp is to blame.

**Done when** you can point at each of your equations and name the postulate that it comes from.

## Before moving on
<!-- bite: a61edd14-5ed9-41d3-a3e7-552bf53e679a -->

You are done when you can, with the lesson closed:

- [ ] Define a system, a postulate and systems analysis.
- [ ] State the three postulates, with their other names.
- [ ] Find the flow and the drops in a loop with one pump and two parts.
- [ ] Test a system for superposition.

The fountain had a pump, some pipes and a loop that never ends. You are carrying one just like it in your chest, and nobody built it. **Next:** [[systems-engineering/03-systems-in-nature|Systems in Nature]].

## Related
<!-- bite: a525418f-76b4-46b2-b70a-d47ae7c6ec60 -->

- [[mechatronics/13-mechanical-system-elements|Mechanical System Elements]]: the component equations of masses, springs and dampers
- [[mechatronics/14-translational-systems|Translational Systems]]: the continuity postulate at each mass of a machine
- [[digital-signal-processing/01-signals-and-systems|Signals and Systems]]: more on linear and time-invariant systems

## About this lesson
<!-- bite: 42b72955-a24c-497a-b21c-b0efd143e856 -->

**Level:** Beginner. **Covers:** systems analysis, components and boundaries, through and across variables, the component, continuity and compatibility postulates, and linearity.

It teaches "the fundamental postulates of systems analysis" for the [[old-unilag-systems-engineering/index|Old UNILAG]] and [[unilag-ccmas-systems-engineering/index|CCMAS]] systems engineering courses. Their outlines give only that name, so the three postulates here are the ones of physical system theory, from the school of H. E. Koenig at Michigan State University. The fountains and their numbers are made up. The numbers are checked, and the pictures drawn, by `scripts/diagrams/postulates_522.py`.
