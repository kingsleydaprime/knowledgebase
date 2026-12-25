---
id: 8bfc8544-b3a9-4175-b881-92b210d2ada1
---

# Lab Work 3: Heat

**Heat always tries to escape while you measure it, so a good heat experiment is mostly about keeping it in.**

## Before you start
<!-- bite: 915284a6-3127-4c9c-b07f-1eb077dcd571 -->

- You can turn a formula into a straight line, and find its slope: [[physics/03-errors-and-graphs|Errors and Graphs]].
- You have seen how an experiment is planned: [[physics/25-lab-work-2-mechanics-and-resonance|Lab Work 2]].

**What you will be able to do after this lesson:**

1. Find a specific heat capacity by mixing.
2. Find it with an electric heater and a graph.
3. Read a cooling curve, and predict a temperature.

## What specific heat capacity is
<!-- bite: 99764a8b-de1a-4c29-9cea-188679c9ccc1 -->

Put a pot of water and an empty pot on two fires. After one minute, the empty pot can burn you and the water is hardly warm. Water needs much more heat to get hot.

> **The specific heat capacity, $c$, of a substance is the heat needed to raise the temperature of 1 kg of it by 1 °C.**

Heat is a form of energy, and we measure it in joules (J). So:

$$Q = mc\,\Delta\theta$$

- $Q$ is the heat, in joules.
- $m$ is the mass, in kilograms.
- $\Delta\theta$ ("delta theta") is the change in temperature, in °C.

Water has $c = 4200$ J/kg °C, and copper has only about 400. That is why the empty pot heats up ten times faster.

## Experiment 1: the method of mixtures
<!-- bite: 15519c43-095d-425b-b391-004774b50f8c -->

Drop a hot thing into cool water. The hot thing cools, the water warms, and they meet in the middle. If no heat escapes:

> **Heat lost by the hot body = heat gained by the cold bodies.**

![A metal block is heated to 100 °C in boiling water, and then moved quickly into cool water, which warms from 25 to 33 °C.](images/lab-mixtures.svg)

## Experiment 1: method and precautions
<!-- bite: 92d68eb2-26a4-463f-939a-b17f603298c6 -->

**Method:** weigh the metal, and leave it in boiling water for some minutes until it is at 100 °C. Weigh some cool water in a **calorimeter**, a small copper cup made for heat experiments. Read its temperature. Move the metal across quickly, stir, and read the **highest** temperature reached.

**Precautions:** move the metal quickly, and shake off the hot water. Stir gently. Wrap the calorimeter in cotton wool, and cover it, so that heat doesn't escape.

## Worked example 1: which metal is it?
<!-- bite: 6c9f0c39-fadc-42c9-85d3-99cf5bb78cfb -->

**A 0.200 kg metal block at 100 °C is dropped into 0.150 kg of water at 25 °C, in a copper calorimeter of mass 0.100 kg. The final temperature is 33 °C. Find the specific heat capacity of the metal. (Water: 4200, copper: 400 J/kg °C.)**

The block falls from 100 to 33, a change of 67 °C. The water and the cup rise from 25 to 33, a change of 8 °C.

$$\begin{aligned}
\text{Heat lost} &= \text{heat gained} &&\text{write } mc\,\Delta\theta \text{ for each body} \\
m_b\,c \times 67 &= m_w c_w \times 8 + m_c c_c \times 8 &&\text{put the values in} \\
0.200 \times c \times 67 &= 0.150 \times 4200 \times 8 + 0.100 \times 400 \times 8 &&\text{multiply} \\
13.4c &= 5040 + 320 &&\text{add} \\
13.4c &= 5360 &&\text{divide both sides by 13.4} \\
c &= \mathbf{400 \text{ J/kg °C}}
\end{aligned}$$

That is the value for copper, so the block is probably copper.

Don't forget the cup! It warmed up too. Without it you would get 376.

## Experiment 2: heating with electricity
<!-- bite: 781f2693-6a04-4715-926c-fc1e1114a1ac -->

Put a small electric heater in a hole in a metal block, and a thermometer in another hole.

![A metal block with a heater and a thermometer in it. The supply gives 12 V and 4 A.](images/lab-heater.svg)

## Experiment 2: the formula and the graph
<!-- bite: d6ac72d5-af50-47df-ba6a-640dbdc420d1 -->

An electric heater gives $V \times I$ joules every second. That is its **power**, in watts (W). In $t$ seconds it gives $VIt$ joules. If it all stays in the block:

$$VIt = mc\,(\theta - \theta_0)$$

Here $\theta_0$ is the starting temperature. Make $\theta$ the subject, and it is a straight line:

$$\theta = \frac{VI}{mc} \times t + \theta_0$$

So plot temperature against time. The slope is $\dfrac{VI}{mc}$, and the intercept is the starting temperature.

**Precautions:** wrap the block in foam. Put a drop of oil in the thermometer's hole, so that it touches the metal well. Keep the current steady.

## Worked example 2: an aluminium block
<!-- bite: 3904fb35-fd6f-43b0-b26c-e0629e3f561c -->

**The block has a mass of 1.0 kg, and the heater runs at 12 V and 4 A. Find $c$.**

| Time (s) | 0 | 60 | 120 | 180 | 240 | 300 |
| :--- | :-: | :-: | :-: | :-: | :-: | :-: |
| Temperature (°C) | 25.0 | 28.3 | 31.4 | 34.5 | 37.8 | 41.0 |

![Temperature against time. The best line goes from (0, 25) to (300 s, 41 °C).](images/lab-heater-graph.svg)

$$\begin{aligned}
\text{slope} &= \frac{y_2 - y_1}{x_2 - x_1} &&\text{put two points on the line in} \\
&= \frac{41 - 25}{300 - 0} &&\text{subtract} \\
&= \frac{16}{300} &&\text{divide} \\
&= 0.0533 \text{ °C/s}
\end{aligned}$$

$$\begin{aligned}
\text{slope} &= \frac{VI}{mc} &&\text{swap the slope and } c \\
c &= \frac{VI}{m \times \text{slope}} &&\text{put the values in} \\
&= \frac{12 \times 4}{1.0 \times 0.0533} &&\text{multiply} \\
&= \frac{48}{0.0533} &&\text{divide} \\
&= \mathbf{900 \text{ J/kg °C}}
\end{aligned}$$

If heat leaks out, the block warms more slowly. The slope is smaller, so $c$ comes out **too big**. That is a systematic error, and foam is the cure.

## Experiment 3: how things cool
<!-- bite: 915a58ee-0048-4d27-8a3e-d573e0cf006a -->

Pour hot tea and watch it. At first it cools fast, and later slowly. When it reaches the temperature of the room, it stops. What matters is not how hot it is, but how much hotter than the **room** it is. That difference is the **excess temperature**.

> **Newton's law of cooling: the rate at which a body loses heat is proportional to the difference between its temperature and that of its surroundings.**

So over equal times, the excess is always multiplied by the same number. If it halves in 10 minutes, it halves again in the next 10.

**Precautions:** stir before each reading. Keep the draught steady. Start the clock and the thermometer together.

## Worked example 3: a cooling curve
<!-- bite: a7b03a31-84b1-4655-97c2-54a6eca30a13 -->

**Water cools in a room at 25 °C. Show that Newton's law fits these readings, and predict the temperature after 30 minutes.**

| Time (min) | 0 | 5 | 10 | 15 | 20 |
| :--- | :-: | :-: | :-: | :-: | :-: |
| Temperature (°C) | 85.0 | 67.4 | 55.0 | 46.2 | 40.0 |
| Excess over 25 °C | 60.0 | 42.4 | 30.0 | 21.2 | 15.0 |

Look at the excess every 10 minutes: $60 \to 30 \to 15$. It halves each time ✓. The steps in between agree: $\dfrac{42.4}{60.0} = 0.707$, and $\dfrac{21.2}{30.0} = 0.707$.

After 10 more minutes the excess halves again:

$$\begin{aligned}
\text{Temperature} &= \text{room} + \text{excess} &&\text{put the values in} \\
&= 25 + \frac{15}{2} &&\text{divide} \\
&= 25 + 7.5 &&\text{add} \\
&= \mathbf{32.5 \text{ °C}}
\end{aligned}$$

![A cooling curve that falls from 85 °C towards the room at 25 °C. The excess is 60, then 30, then 15.](images/lab-cooling.svg)

## Check your understanding
<!-- bite: a5332f80-15b0-4aaa-a20c-f89ffaf50d61 -->

1. <!-- q: mcq id="5fd2783f" -->
   In an electrical heating experiment, some heat escapes to the room. What happens to the value of $c$ that you calculate?

   - [x] It is too big
   - [ ] It is too small
   - [ ] It is not affected
   - [ ] It is random

   <details><summary>Answer</summary>

   The block warms less than it should, so the heat *seems* to be needed for a smaller rise. That makes $c$ too big, every time: a systematic error.

   </details>

2. <!-- q: mcq id="d760afb7" -->
   In the method of mixtures, which temperature do you record at the end?

   - [ ] The temperature the moment the metal goes in
   - [x] The highest temperature that the water reaches
   - [ ] The temperature after ten minutes
   - [ ] The temperature of the room

   <details><summary>Answer</summary>

   Heat keeps moving from the metal to the water until they are equal. That is when the water is at its highest. After that, it only loses heat to the room.

   </details>

3. <!-- q: open id="82736961" -->
   Tea at 85 °C and tea at 45 °C stand in the same room at 25 °C. Which one loses heat faster at that moment, and how many times faster?

   <details><summary>Answer</summary>

   The rate depends on the excess over the room. The excesses are $85 - 25 = 60$ °C and $45 - 25 = 20$ °C, so the hotter tea loses heat $\dfrac{60}{20} = \mathbf{3}$ times faster.

   </details>

4. <!-- q: gap id="fe84b406" answers="lost;gained" -->
   In the method of mixtures, heat ___ by the hot body equals heat ___ by the cold bodies.

   <details><summary>Answer</summary>

   Lost, and gained. This is true only if no heat escapes, so wrap and cover the cup.

   </details>

## Check your understanding: worked problems
<!-- bite: dcde5083-3233-4459-9893-10d739a7cfba -->

1. <!-- q: exact id="f6eb2857" answer="700" accept="700 J/kg °C" -->
   A 0.050 kg metal piece cools by 60 °C in water, and warms 0.100 kg of water by 5 °C. Ignore the cup. Find the specific heat capacity of the metal in J/kg °C. (Water: 4200.)

   <details><summary>Answer</summary>

   $$\begin{aligned}
   \text{Heat lost} &= \text{heat gained} &&\text{put the values in} \\
   0.050 \times c \times 60 &= 0.100 \times 4200 \times 5 &&\text{multiply} \\
   3c &= 2100 &&\text{divide both sides by 3} \\
   c &= \mathbf{700 \text{ J/kg °C}}
   \end{aligned}$$

   </details>

2. <!-- q: exact id="7c8a5ed9" answer="500" accept="500 J/kg °C" -->
   A 50 W heater runs for 420 s in a 2 kg metal block, and warms it by 21 °C. No heat escapes. Find $c$ in J/kg °C.

   <details><summary>Answer</summary>

   $$\begin{aligned}
   \text{power} \times t &= mc\,\Delta\theta &&\text{put the values in} \\
   50 \times 420 &= 2 \times c \times 21 &&\text{multiply} \\
   21\,000 &= 42c &&\text{divide both sides by 42} \\
   c &= \mathbf{500 \text{ J/kg °C}}
   \end{aligned}$$

   </details>

3. <!-- q: exact id="6026b9e6" answer="35" accept="35 °C" -->
   A drink in a 20 °C room is at 80 °C at the start, and at 50 °C after 8 minutes. What is its temperature after 16 minutes, in °C?

   <details><summary>Answer</summary>

   The excess goes from 60 to 30 in 8 minutes, so it halves. In 8 more minutes it halves again, to 15.

   $$\begin{aligned}
   \text{Temperature} &= \text{room} + \text{excess} &&\text{put the values in} \\
   &= 20 + 15 &&\text{add} \\
   &= \mathbf{35 \text{ °C}}
   \end{aligned}$$

   </details>

## Flashcards
<!-- bite: a9a82140-b899-417e-bd77-fc4affb3b574 -->

1. <!-- card: id="6a353c4f" --> What is specific heat capacity?

   <details><summary>Answer</summary>

   The heat needed to raise the temperature of 1 kg of a substance by 1 °C.

   </details>

2. <!-- card: id="8c541c65" --> State the formula for the heat needed to warm a body.

   <details><summary>Answer</summary>

   $Q = mc\,\Delta\theta$

   </details>

3. <!-- card: id="3828fba7" --> State Newton's law of cooling.

   <details><summary>Answer</summary>

   The rate of heat loss is proportional to the difference between the temperature of the body and that of its surroundings.

   </details>

4. <!-- card: id="4a1be1a4" --> What do you plot in the electrical heating experiment, and what is the slope?

   <details><summary>Answer</summary>

   Temperature against time. The slope is $\dfrac{VI}{mc}$.

   </details>

5. <!-- card: id="162b6fef" --> Does lost heat make the measured $c$ too big or too small, when you heat a block electrically?

   <details><summary>Answer</summary>

   Too big.

   </details>

## Before moving on
<!-- bite: 617b632a-b8e2-4c8e-807f-0651876dddb1 -->

You are done when you can, with the lesson closed:

- [ ] Find $c$ by mixtures, without forgetting the cup.
- [ ] Find $c$ from the slope of a heating graph.
- [ ] Use the halving of the excess to predict a temperature.

Heat is finished. Two things are left on the bench: a ray of light that bends, and a ball that sinks slowly. **Next:** [[physics/27-lab-work-4-light-and-viscosity|Lab Work 4: Light and Viscosity]].

## Related
<!-- bite: d8da8cfa-b604-414e-ba20-1c530d1d9a36 -->

- [[physics/07-thermal-conductivity|Thermal Conductivity]]: how heat travels through a solid
- [[physics/04-heat-and-temperature|Heat and Temperature]]: what heat is

## About this lesson
<!-- bite: 64bab5a7-7815-4f21-b3a6-eb541b7870ea -->

**Level:** Foundation. Part 3 of 4 on lab work. **Covers:** specific heat capacity by mixtures and by electrical heating, and Newton's law of cooling. The readings are made up to behave like real ones. Every answer is checked, and every picture drawn, by `scripts/diagrams/lab_100.py`.
