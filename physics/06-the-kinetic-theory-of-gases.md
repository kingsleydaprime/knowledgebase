---
id: 6c230486-d9b3-4a81-982b-4cb4ab27d274
---

# The Kinetic Theory of Gases

**A gas pushes on its walls because billions of tiny molecules crash into them every second.**

## Before you start
<!-- bite: 26883f39-e933-481f-9e1e-5eb65cdf51a6 -->

- You know $pV = nRT$ and Boyle's law: [[physics/05-the-gas-laws|The Gas Laws]].
- You know momentum, $mv$, and that force is the change of momentum in each second: [[rigid-body-dynamics/index|Rigid-Body Dynamics]].

**What you will be able to do after this lesson:**

1. State the assumptions of the kinetic theory.
2. Explain pressure and temperature with molecules.
3. Derive $p = \frac13\rho\,\overline{c^2}$.
4. Find the root mean square speed of a gas.

## What the kinetic theory is
<!-- bite: 0ed6e19c-105c-486e-b525-02ecb6bf5d09 -->

Someone opens a bottle of perfume in the front row. A minute later the back row smells it. Nobody carried it there. The molecules went by themselves.

> **The kinetic theory of gases explains the behaviour of a gas by the motion of its molecules, which move all the time, in all directions, at random.**

*Kinetic* means "of motion". *At random* means with no plan: no direction is special.

You can see a sign of it. Look at smoke in a beam of light under a microscope. The smoke grains jerk about, because air molecules hit them from all sides. This is **Brownian motion**.

![Molecules move in all directions in a box, and a smoke grain takes a zigzag path.](images/kin-what.svg)

## The assumptions
<!-- bite: fb97bdb2-3534-4df6-a479-08caac56d58f -->

To do any mathematics, we take a simple picture of the gas:

1. There are **very many** molecules, and they move at random.
2. The molecules themselves take up **almost no room** compared with the container.
3. They **don't pull or push** one another, except when they collide.
4. The collisions are **perfectly elastic**: no kinetic energy is lost.
5. A collision takes **almost no time** compared with the time between collisions.

A gas that fits this picture is an **ideal gas**.

![Five small pictures, one for each assumption.](images/kin-five.svg)

## Why a gas has pressure
<!-- bite: 6ec703ef-1b68-4215-969b-0ac49ca50307 -->

Throw a ball at a wall. It bounces back, and the wall feels a push. Now throw a million small balls every second. The wall feels one **steady** push.

1. A molecule hits the wall and bounces back.
2. Its momentum changes.
3. So the wall pushes on it, and it pushes on the wall.
4. The push of all the molecules on each square metre is the **pressure**.

![A molecule hits the wall with momentum mu and leaves with minus mu.](images/kin-hit.svg)

## The gas laws, explained
<!-- bite: 58efcb48-c537-4765-8a8c-cd598ce0900e -->

- **Boyle.** Halve the box, and each molecule reaches a wall twice as often. The pressure doubles.
- **The pressure law.** Warm the gas, and the molecules move faster. They hit harder **and** more often.
- **Charles.** Warm the gas, but let the box grow. The molecules hit harder, but they have further to go, so the pressure can stay the same.

![The same molecules in half the space hit the walls twice as often.](images/kin-boyle.svg)

## The force of one molecule
<!-- bite: 4be617aa-c30a-4387-85c6-56d10fc4d840 -->

One molecule of mass $m$ flies across a box of side $L$ with speed $u$, hits the wall and flies back.

1. Its momentum changes from $mu$ to $-mu$. The change is $2mu$.
2. It comes back to the same wall after a trip of $2L$, so the time between hits is $\frac{2L}{u}$.

$$\begin{aligned}
F &= \frac{\text{change of momentum}}{\text{time}} &&\text{put both in} \\
&= \frac{2mu}{2L/u} &&\text{simplify} \\
&= \mathbf{\frac{mu^2}{L}}
\end{aligned}$$

![A molecule crosses a box of side L and comes back: 2L for each hit.](images/kin-box.svg)

## Worked example 1: one tiny push
<!-- bite: de09782f-2652-4270-8fb7-d44d1df2dbe3 -->

**A nitrogen molecule has a mass of $4.65 \times 10^{-26}$ kg. It moves at 500 m/s across a box of side 0.20 m. Find the average force it puts on one wall.**

$$\begin{aligned}
F &= \frac{mu^2}{L} &&\text{put the values in} \\
&= \frac{4.65 \times 10^{-26} \times 500^2}{0.20} &&\text{work it out} \\
&= \mathbf{5.81 \times 10^{-20} \text{ N}}
\end{aligned}$$

You would need an unthinkable number of them to feel anything. And there is one: 1 litre of air holds more than $10^{22}$.

![A box of side 0.20 m with one molecule at 500 m/s.](images/kin-ex1.svg)

## The pressure of all of them
<!-- bite: 6af2668d-a3ab-4501-8124-f2bb77edf24b -->

Now take $N$ molecules in a box of volume $V = L^3$. Molecules move in three directions, and no direction is special. So on average, only **a third** of the square of the speed belongs to one direction: $\overline{u^2} = \frac13\overline{c^2}$. The bar means "the average of".

$$\begin{aligned}
p &= \frac{\text{force}}{\text{area}} &&\text{put N molecules and the area L² in} \\
&= \frac{N m\,\overline{u^2}}{L \times L^2} &&\text{put a third of the mean square speed in, and V = L³} \\
&= \frac13\,\frac{Nm}{V}\,\overline{c^2} &&\text{Nm is the mass of the gas, so Nm/V is its density ρ} \\
&= \mathbf{\frac13\,\rho\,\overline{c^2}}
\end{aligned}$$

![The speed c of a molecule and its three parts along the box.](images/kin-third.svg)

## Which average is this?
<!-- bite: 10357100-9120-48ff-b85a-39c091ba5e71 -->

> **The root mean square speed, $c_{\text{rms}}$, is the square root of the average of the squares of the speeds.**

Read the name from right to left: **square** each speed, take the **mean**, take the **root**.

$$c_{\text{rms}} = \sqrt{\frac{c_1^2 + c_2^2 + \dots + c_N^2}{N}} = \sqrt{\frac{3p}{\rho}}$$

The second form comes from $p = \frac13\rho\,\overline{c^2}$.

![Square, mean and root as three steps.](images/kin-rms.svg)

## Worked example 2: three molecules
<!-- bite: 01807e4c-b4d4-4088-b2ab-b0c9bdd9fe52 -->

**Three molecules move at 300, 400 and 500 m/s. Find their mean speed and their rms speed.**

$$\begin{aligned}
\bar c &= \frac{c_1 + c_2 + c_3}{3} &&\text{put the speeds in} \\
&= \frac{300 + 400 + 500}{3} &&\text{work it out} \\
&= \mathbf{400 \text{ m/s}}
\end{aligned}$$

$$\begin{aligned}
c_{\text{rms}} &= \sqrt{\frac{c_1^2 + c_2^2 + c_3^2}{3}} &&\text{put the speeds in} \\
&= \sqrt{\frac{90\,000 + 160\,000 + 250\,000}{3}} &&\text{add, and divide} \\
&= \sqrt{166\,667} &&\text{take the root} \\
&= \mathbf{408 \text{ m/s}}
\end{aligned}$$

The rms is a little bigger, because squaring gives the fast ones more say.

![Three bars of 300, 400 and 500, with lines at 400 and 408.](images/kin-ex2.svg)

## Worked example 3: the air in this room
<!-- bite: 7363faf9-0834-4bf0-adc7-d4d5cbe081c2 -->

**Air has a density of 1.2 kg/m³ at a pressure of $1.01 \times 10^5$ Pa. How fast do its molecules move?**

$$\begin{aligned}
p &= \frac13\,\rho\,c_{\text{rms}}^2 &&\text{multiply both sides by 3, and divide by ρ} \\
c_{\text{rms}} &= \sqrt{\frac{3p}{\rho}} &&\text{put the values in} \\
&= \sqrt{\frac{3 \times 1.01 \times 10^5}{1.2}} &&\text{work out the inside} \\
&= \sqrt{252\,500} &&\text{take the root} \\
&= \mathbf{502 \text{ m/s}}
\end{aligned}$$

That is faster than a jet liner, and faster than sound. Then why does perfume take a minute? Because each molecule bumps into others all the way, like you at a crowded bus stop.

![502 m/s against sound at 340 and a jet liner at 250.](images/kin-ex3.svg)

## What temperature really is
<!-- bite: 61aab7e4-6e5d-494b-8aab-b65c4bc6a176 -->

Compare the theory with the gas law. For one mole, $Nm = M$:

$$\begin{aligned}
pV &= \frac13 M\,\overline{c^2} &&\text{pV = RT for one mole} \\
RT &= \frac13 M\,\overline{c^2} &&\text{multiply both sides by 3, and divide by M} \\
c_{\text{rms}} &= \mathbf{\sqrt{\frac{3RT}{M}}}
\end{aligned}$$

For a single molecule, the same step gives

$$\frac12 m\,\overline{c^2} = \frac32 kT$$

Here $k = 1.38 \times 10^{-23}$ J/K is **Boltzmann's constant**, the gas constant for one molecule.

> **The kelvin temperature of a gas is a measure of the average kinetic energy of its molecules.**

Hot means fast. That is all.

![Slow molecules in a cold gas, and fast ones in a hot gas.](images/kin-temp.svg)

## Worked example 4: oxygen in your nose
<!-- bite: c55a53cc-bba0-4f48-963d-ac70b7b22220 -->

**Find the rms speed of oxygen at 27 °C. Take $M = 0.032$ kg/mol and $R = 8.31$ J/mol K.**

$$\begin{aligned}
c_{\text{rms}} &= \sqrt{\frac{3RT}{M}} &&\text{put the values in, with T = 300 K} \\
&= \sqrt{\frac{3 \times 8.31 \times 300}{0.032}} &&\text{work out the inside} \\
&= \sqrt{233\,719} &&\text{take the root} \\
&= \mathbf{483 \text{ m/s}}
\end{aligned}$$

$M$ must be in **kilograms**. With 32 in place of 0.032 you get 15 m/s, which is slower than a bus.

![Lighter gases move faster at the same temperature.](images/kin-ex4.svg)

## Worked example 5: twice as fast
<!-- bite: 8a3a9350-2d06-4ffd-9fc3-6f5a7df0daad -->

**(a) Find the average kinetic energy of one gas molecule at 300 K. (b) At what temperature do the molecules move twice as fast?**

(a)

$$\begin{aligned}
E &= \frac32 kT &&\text{put the values in} \\
&= 1.5 \times 1.38 \times 10^{-23} \times 300 &&\text{multiply} \\
&= \mathbf{6.21 \times 10^{-21} \text{ J}}
\end{aligned}$$

(b) $T$ goes with the **square** of the speed.

$$\begin{aligned}
\frac{T_2}{T_1} &= \left(\frac{c_2}{c_1}\right)^2 &&\text{put 2 in, and multiply by T₁} \\
T_2 &= 2^2 \times 300 &&\text{work it out} \\
&= \mathbf{1200 \text{ K}}
\end{aligned}$$

![Speed against temperature: 300 K and 1200 K, with twice the speed.](images/kin-ex5.svg)

## Common pitfalls
<!-- bite: 5117db65-a23a-4cca-9dd4-52df1530e1b6 -->

- **Using the mean speed in place of the rms speed.** They are different numbers.
- **Putting $M$ in grams.** Use kg/mol.
- **Putting $T$ in °C.** Kelvin again.
- **Thinking that twice the temperature gives twice the speed.** It gives $\sqrt2 = 1.41$ times the speed.
- **Saying that hot molecules are bigger.** They are only faster, and further apart.

## Check your understanding
<!-- bite: fa241ef9-a440-4012-b7c9-a69c5c1b8b6f -->

1. <!-- q: mcq id="45cb484f" -->
   Why does a gas press on the walls of its container?

   - [ ] its molecules are heavy
   - [ ] its molecules repel each other
   - [x] its molecules hit the walls and bounce back
   - [ ] the walls pull on its molecules

   <details><summary>Answer</summary>

   Each bounce changes the momentum of a molecule, and that needs a force.

   </details>

2. <!-- q: mcq id="59700ee3" -->
   Oxygen and hydrogen are at the same temperature. Their molecules have the same

   - [ ] rms speed
   - [x] average kinetic energy
   - [ ] mass
   - [ ] momentum

   <details><summary>Answer</summary>

   The average kinetic energy is $\frac32kT$, which depends only on $T$. The lighter hydrogen moves faster.

   </details>

3. <!-- q: mcq id="67eaefe4" -->
   A gas is heated from 100 K to 400 K. Its rms speed becomes

   - [ ] 4 times as big
   - [x] twice as big
   - [ ] 16 times as big
   - [ ] half as big

   <details><summary>Answer</summary>

   The speed goes with $\sqrt T$, and $\sqrt4 = 2$.

   </details>

4. <!-- q: open id="cf4caa15" -->
   State four assumptions of the kinetic theory of gases.

   <details><summary>Answer</summary>

   Any four: very many molecules in random motion; the molecules have almost no volume of their own; no forces between them except in collisions; perfectly elastic collisions; collisions take almost no time.

   </details>

5. <!-- q: open id="74610b80" -->
   Use the kinetic theory to explain why the pressure in a closed tin rises when it is heated.

   <details><summary>Answer</summary>

   The molecules move faster. So each hit changes the momentum more, and the hits come more often. Both make the force on each square metre bigger.

   </details>

## Check your understanding: worked problems
<!-- bite: 8542300d-4290-40bd-9ddc-0e6bcddf2db1 -->

1. <!-- q: exact id="fa6a27d6" answer="383" sigfigs="3" -->
   Three molecules move at 200, 200 and 600 m/s. Find their rms speed in m/s.

   <details><summary>Answer</summary>

   $$\begin{aligned}
   c_{\text{rms}} &= \sqrt{\frac{c_1^2 + c_2^2 + c_3^2}{3}} &&\text{put the speeds in} \\
   &= \sqrt{\frac{40\,000 + 40\,000 + 360\,000}{3}} &&\text{work it out} \\
   &= \mathbf{383 \text{ m/s}}
   \end{aligned}$$

   </details>

2. <!-- q: exact id="40d522a5" answer="1370" sigfigs="3" -->
   Find the rms speed of helium at 300 K, in m/s. ($M = 0.004$ kg/mol, $R = 8.31$ J/mol K.)

   <details><summary>Answer</summary>

   $$\begin{aligned}
   c_{\text{rms}} &= \sqrt{\frac{3RT}{M}} &&\text{put the values in} \\
   &= \sqrt{\frac{3 \times 8.31 \times 300}{0.004}} &&\text{work it out} \\
   &= \mathbf{1370 \text{ m/s}}
   \end{aligned}$$

   </details>

3. <!-- q: exact id="30d644d5" answer="102000" sigfigs="3" -->
   Hydrogen has a density of 0.090 kg/m³, and its rms speed is 1840 m/s. Find its pressure in Pa.

   <details><summary>Answer</summary>

   $$\begin{aligned}
   p &= \frac13\,\rho\,c_{\text{rms}}^2 &&\text{put the values in} \\
   &= \frac13 \times 0.090 \times 1840^2 &&\text{work it out} \\
   &= \mathbf{1.02 \times 10^5 \text{ Pa}}
   \end{aligned}$$

   </details>

4. <!-- q: exact id="30eb04c1" answer="900" -->
   A gas is at 100 K. At what temperature, in K, do its molecules move three times as fast?

   <details><summary>Answer</summary>

   $$\begin{aligned}
   T_2 &= T_1\left(\frac{c_2}{c_1}\right)^2 &&\text{put the values in} \\
   &= 100 \times 3^2 &&\text{work it out} \\
   &= \mathbf{900 \text{ K}}
   \end{aligned}$$

   </details>

## Flashcards
<!-- bite: e9e7cca4-98b9-4ed9-a24d-9b56066b579a -->

1. <!-- card: id="74eeace6" --> What does the kinetic theory say?

   <details><summary>Answer</summary>

   A gas is made of molecules that move all the time, at random, and this motion explains its pressure and temperature.

   </details>

2. <!-- card: id="7befde42" --> Name the five assumptions.

   <details><summary>Answer</summary>

   Many molecules at random; almost no volume of their own; no forces except in collisions; elastic collisions; very short collisions.

   </details>

3. <!-- card: id="48fd3848" --> Give the pressure of a gas from its density.

   <details><summary>Answer</summary>

   $p = \frac13\rho\,\overline{c^2}$

   </details>

4. <!-- card: id="62a59ce6" --> What does rms mean?

   <details><summary>Answer</summary>

   Square the speeds, take the mean, take the root.

   </details>

5. <!-- card: id="27b438f3" --> Give the rms speed from the temperature.

   <details><summary>Answer</summary>

   $c_{\text{rms}} = \sqrt{\frac{3RT}{M}}$, with $M$ in kg/mol.

   </details>

6. <!-- card: id="3f0d207a" --> What is the average kinetic energy of a molecule?

   <details><summary>Answer</summary>

   $\frac32kT$

   </details>

7. <!-- card: id="1d40ec62" --> What is Brownian motion?

   <details><summary>Answer</summary>

   The jerky motion of small grains, such as smoke, as molecules hit them from all sides.

   </details>

8. <!-- card: id="e9ad6a49" --> Where does the third in the pressure formula come from?

   <details><summary>Answer</summary>

   Motion is shared equally between three directions.

   </details>

## Before moving on
<!-- bite: 75055a9a-7491-47c6-94ca-debd9ff673a2 -->

You are done when you can, with the lesson closed:

- [ ] Go from one bouncing molecule to $p = \frac13\rho\,\overline{c^2}$ on a blank page.
- [ ] Explain Boyle's law to a friend with nothing but bouncing balls.
- [ ] Find the rms speed of nitrogen ($M = 0.028$ kg/mol) at 27 °C. You should get 517 m/s.

In a gas, the fast molecules run about and mix. In a solid they are stuck in place. So how does the end of a spoon get hot when only the other end is in the pot? **Next:** [[physics/07-thermal-conductivity|Thermal Conductivity]].

## Related
<!-- bite: fc5beace-3b05-46a1-9833-a2a8cafd93d9 -->

- [[physics/05-the-gas-laws|The Gas Laws]]: what this theory explains
- [[thermodynamics/index|Engineering Thermodynamics]]: the same energy, on the scale of engines

## About this lesson
<!-- bite: 5626d053-eb7c-427c-a013-527ce55e0dcc -->

**Level:** Foundation. **Covers:** the assumptions, Brownian motion, the origin of pressure, the derivation of $p = \frac13\rho\,\overline{c^2}$, rms speed, and temperature as average kinetic energy. Every answer is checked, and every picture drawn, by `scripts/diagrams/physics_102.py`.
