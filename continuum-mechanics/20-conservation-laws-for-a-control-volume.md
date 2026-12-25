---
id: d468237a-7d11-4929-be9b-f572f7baf40f
---

# Conservation Laws for a Control Volume

**A control volume is a region of space with a boundary you choose, and the laws for it count what crosses that boundary and what builds up inside.**

## Before you start
<!-- bite: 3bd69d48-fae2-5a6f-a9d2-ede1c2caa5dd -->

You should have worked through [[continuum-mechanics/12-conservation-laws|12 — Conservation Laws]]. You need areas of circles, and derivatives.

After this lesson you will be able to:

1. draw a control volume and say what crosses it;
2. differentiate an integral whose limits move;
3. find speeds and filling times from the mass balance;
4. find the force of a jet from the momentum balance;
5. find the power of a turbine from the steady flow energy equation.

## What a control volume is
<!-- bite: bab21d55-0d6e-50b4-b786-041b46bec464 -->

The laws of lesson 12 followed one piece of material wherever it went. But who wants to chase the water through a pump? It is easier to stand still, draw a box round the pump, and count.

> **A control volume is a chosen region of space, fixed or moving, through whose boundary (the control surface) mass, momentum and energy may pass.**

A **system**, also called a **material volume**, is the opposite: a fixed lot of matter that nothing enters or leaves.

## Think of it like this
<!-- bite: add3b889-c7a1-5ff0-b5ef-89b1cd125d3f -->

A hall has 40 people in it. You stand at the doors for a minute: 12 go in, 5 come out. You know there are now 47 inside, and you never counted heads.

![A hall with 40 people in it. In one minute 12 walk in through one door and 5 walk out through another. Now 47 are inside. You only had to stand at the doors and count](images/ce-doors.svg)

Where it stops matching: people come one at a time and only through doors. A fluid crosses the whole boundary, faster in some places than others, so we add up over the area.

## Derivatives of integrals with moving ends
<!-- bite: bbe68b22-da00-5b4f-9ecb-e2e8af7c6735 -->

Before we count what is in a box, one tool. Take an integral whose right end $b(t)$ moves. How fast does it change? In two ways: what is inside changes, and the moving end sweeps in a new strip. In words: the rate is the change inside plus the value at the end times the speed of the end.

$$\frac{d}{dt}\int_0^{b(t)} f(x,t)\,dx = \int_0^{b(t)} \frac{\partial f}{\partial t}\,dx + f(b,t)\,\frac{db}{dt}$$

This is the **Leibniz rule**. (If the left end moves too, take away the same term for it.)

![The area under f = xt from 0 to a moving end at 2t, at t = 1 and shortly after. The area grows in two ways: the line lifts, at a rate of 2, and the end moves out and sweeps in a new strip, at a rate of 4. Total 6](images/ce-leibniz.svg)

## Worked example 1: a moving end
<!-- bite: 88a3323d-56c5-5920-a17f-42e2229118dd -->

**What we know:** $f = xt$ and the end is at $b = 2t$. Find the rate of change of $I = \int_0^{b} f\,dx$ at $t = 1$.

**What we want:** $\dfrac{dI}{dt} = ?$

1. **The change inside.** Here $\dfrac{\partial f}{\partial t} = x$, and the end is at $b = 2$:

$$\begin{aligned}
\int_0^{b} x\,dx &= \dfrac{b^2}{2} &&\text{put $b = 2$ in} \\
\int_0^{b} x\,dx &= \dfrac{2^2}{2} &&\text{square} \\
\int_0^{b} x\,dx &= \dfrac{4}{2} &&\text{divide} \\
\int_0^{b} x\,dx &= 2
\end{aligned}$$

2. **The moving end.** At the end $f = 2 \times 1$, and the end moves at $\dfrac{db}{dt} = 2$:

$$\begin{aligned}
f(b,t)\,\dfrac{db}{dt} &= (b\,t)\,\dfrac{db}{dt} &&\text{put the values in} \\
f(b,t)\,\dfrac{db}{dt} &= (2 \times 1) \times 2 &&\text{multiply the bracket} \\
f(b,t)\,\dfrac{db}{dt} &= 2 \times 2 &&\text{multiply} \\
f(b,t)\,\dfrac{db}{dt} &= 4
\end{aligned}$$

3. **Add them:**

$$\begin{aligned}
\dfrac{dI}{dt} &= \text{change inside} + \text{moving end} &&\text{put the values in} \\
\dfrac{dI}{dt} &= 2 + 4 &&\text{add} \\
\dfrac{dI}{dt} &= \mathbf{6}
\end{aligned}$$

**Check:** working the integral out first gives $I = 2t^3$, whose rate is $6t^2$. At $t = 1$ that is 6.

## The Reynolds transport theorem
<!-- bite: 8c2361fc-1c99-54d6-b47c-66e3175c3a24 -->

Now do the same in three dimensions. The box is fixed and the material flows through it. Let $\phi$ be the amount of something in each cubic metre. For the material that fills the box at this moment:

> **rate of change for the material = rate of build-up inside the box + net rate of flow out through the boundary**

$$\frac{D}{Dt}\int_{V_m} \phi\,dV = \frac{\partial}{\partial t}\int_{CV}\phi\,dV + \int_{CS}\phi\,(\mathbf{v}\cdot\mathbf{n})\,dA$$

$CV$ is the control volume, $CS$ its surface, and $\mathbf{n}$ points **outwards**. So $\mathbf{v}\cdot\mathbf{n}$ is positive where fluid leaves and negative where it enters. This is the **Leibniz–Reynolds transport theorem**. It turns every law for a lump of material into a law for a box.

(If the box itself moves, use the speed of the fluid measured from the boundary in $\mathbf{v}\cdot\mathbf{n}$.)

## Mass: what comes in must go out or stay
<!-- bite: 425e0bd9-44b6-5d30-a7c7-5d7071a64c6b -->

Mass is never made or lost, so put $\phi = \rho$ and set the left side to zero:

$$\frac{\partial}{\partial t}\int_{CV}\rho\,dV + \int_{CS}\rho\,(\mathbf{v}\cdot\mathbf{n})\,dA = 0$$

Most pipes have one speed across each opening. Then the flow of mass through an opening is $\dot m = \rho A V$, and:

$$\frac{dm_{CV}}{dt} = \sum \dot m_{\text{in}} - \sum \dot m_{\text{out}}$$

**Steady** means nothing builds up inside, so $\sum \dot m_{\text{in}} = \sum \dot m_{\text{out}}$. If the density is also constant, $A_1V_1 = A_2V_2$.

## Worked example 2: a pipe that narrows
<!-- bite: 16131c4f-d017-5247-9bc7-34c771d34699 -->

**What we know:** water, $\rho = 1000$ kg/m³, enters a pipe of diameter $d_1 = 0.1$ m at $V_1 = 1.5$ m/s and leaves through $d_2 = 0.05$ m. The flow is steady.

**What we want:** $V_2 = ?$

Areas go as the square of the diameter, so $\dfrac{A_1}{A_2} = \left(\dfrac{d_1}{d_2}\right)^2$:

$$\begin{aligned}
A_1V_1 &= A_2V_2 &&\text{divide both sides by $A_2$} \\
\dfrac{A_1}{A_2}V_1 &= V_2 &&\text{swap the sides} \\
V_2 &= \dfrac{A_1}{A_2}V_1 &&\text{write the areas with the diameters} \\
V_2 &= \left(\dfrac{d_1}{d_2}\right)^2 V_1 &&\text{put the values in} \\
V_2 &= \left(\dfrac{0.1}{0.05}\right)^2 \times 1.5 &&\text{divide} \\
V_2 &= 2^2 \times 1.5 &&\text{square} \\
V_2 &= 4 \times 1.5 &&\text{multiply} \\
V_2 &= \mathbf{6} \text{ m/s}
\end{aligned}$$

![Water going from a pipe 100 mm wide into one 50 mm wide. It enters at 1.5 m/s and leaves at 6 m/s, because the area is four times smaller. 11.8 kg crosses each end every second. The dashed box is the control volume](images/ce-narrowing.svg)

## Worked example 3: a tank that fills
<!-- bite: be451d1d-659a-5416-952a-a3908dff5035 -->

**What we know:** a tank with a floor of $A = 2$ m² takes in $Q_{\text{in}} = 0.006$ m³/s and loses $Q_{\text{out}} = 0.002$ m³/s. How fast does the level $h$ rise?

**What we want:** $\dfrac{dh}{dt} = ?$

The volume inside is $Ah$, and the density cancels from every term:

$$\begin{aligned}
A\,\dfrac{dh}{dt} &= Q_{\text{in}} - Q_{\text{out}} &&\text{divide both sides by $A$} \\
\dfrac{dh}{dt} &= \dfrac{Q_{\text{in}} - Q_{\text{out}}}{A} &&\text{put the values in} \\
\dfrac{dh}{dt} &= \dfrac{0.006 - 0.002}{2} &&\text{subtract} \\
\dfrac{dh}{dt} &= \dfrac{0.004}{2} &&\text{divide} \\
\dfrac{dh}{dt} &= \mathbf{0.002} \text{ m/s}
\end{aligned}$$

That is 2 mm each second, so half a metre takes 250 seconds.

![A tank with a floor of 2 square metres. 6 litres come in and 2 litres leave every second, so the water rises 2 mm each second and gains half a metre in 250 seconds](images/ce-tank.svg)

## Momentum: force is the change in momentum flow
<!-- bite: 603a0ccb-c169-512c-b788-84275c82a417 -->

Put momentum, $\phi = \rho\mathbf{v}$, into the transport theorem. Newton's second law says the left side is the total force on what is in the box:

$$\sum\mathbf{F} = \frac{\partial}{\partial t}\int_{CV}\rho\mathbf{v}\,dV + \int_{CS}\rho\mathbf{v}\,(\mathbf{v}\cdot\mathbf{n})\,dA$$

For steady flow with one way in and one way out:

$$\sum\mathbf{F} = \dot m\,(\mathbf{v}_{\text{out}} - \mathbf{v}_{\text{in}})$$

Three things to remember:

1. It is a **vector** equation. Do each direction on its own, with signs.
2. $\sum\mathbf{F}$ is the force **on the fluid**: pressure on the openings, weight, and the push of the walls.
3. The force of the fluid on the wall is the same size, the other way.

## Worked example 4: a jet on a plate and in a cup
<!-- bite: 8d86cb0f-a54a-5594-bce3-cde6f4591848 -->

**What we know:** a water jet with $A = 0.001$ m² moves at $V = 20$ m/s along $x$. It hits (a) a flat plate and spreads sideways, (b) a cup that turns it right back at the same speed. Air pressure acts all round, so it cancels.

**What we want:** $F = ?$

1. **The mass flow:**

$$\begin{aligned}
\dot m &= \rho A V &&\text{put the values in} \\
\dot m &= 1000 \times 0.001 \times 20 &&\text{multiply $1000 \times 0.001$} \\
\dot m &= 1 \times 20 &&\text{multiply} \\
\dot m &= 20 \text{ kg/s}
\end{aligned}$$

2. **(a) The plate.** The water leaves with no speed along $x$. The push on the plate is minus the force on the water:

$$\begin{aligned}
F &= \dot m\,(v_{\text{in}} - v_{\text{out}}) &&\text{put the values in} \\
F &= 20 \times (20 - 0) &&\text{subtract} \\
F &= 20 \times 20 &&\text{multiply} \\
F &= \mathbf{400} \text{ N}
\end{aligned}$$

3. **(b) The cup.** Now the water leaves at $-20$ m/s:

$$\begin{aligned}
F &= \dot m\,(v_{\text{in}} - v_{\text{out}}) &&\text{put the values in} \\
F &= 20 \times (20 - (-20)) &&\text{subtract} \\
F &= 20 \times 40 &&\text{multiply} \\
F &= \mathbf{800} \text{ N}
\end{aligned}$$

Turning the water back doubles the push. Water turbines have cup-shaped buckets for this reason.

![A water jet at 20 m/s on two shapes. On a flat plate it spreads sideways and pushes with 400 N. In a cup it is turned right back and pushes with 800 N](images/ce-jet.svg)

## Energy: the steady flow energy equation
<!-- bite: 79834653-074a-5251-94a2-04c2517d2b44 -->

Fluid carries energy across the boundary: internal energy, energy of motion and energy of height. It also does work pushing itself in and out. That pushing work and the internal energy are put together and called **enthalpy**, $h$. For steady flow with one way in and one way out:

$$\dot Q - \dot W_s = \dot m\left[(h_2 - h_1) + \frac{V_2^2 - V_1^2}{2} + g(z_2 - z_1)\right]$$

$\dot Q$ is the heat going **in** each second and $\dot W_s$ the shaft power coming **out**. This is the **steady flow energy equation**.

Watch the units: $\dfrac{V^2}{2}$ comes out in J/kg. Divide by 1000 before adding it to $h$ in kJ/kg.

If there is no heat, no shaft and no friction, and the density is constant, it turns into Bernoulli's equation. → [[fluid-mechanics/07-bernoulli-s-equation-in-engineering|Bernoulli's Equation in Engineering]]

## Worked example 5: a steam turbine
<!-- bite: 22a3c168-1e6c-557b-a4d9-f25d42bf3c2b -->

**What we know:** $\dot m = 5$ kg/s, $h_1 = 3200$ and $h_2 = 2400$ kJ/kg, $V_1 = 50$ and $V_2 = 150$ m/s. 100 kW of heat leaks out, so $\dot Q = -100$ kW. The height hardly changes.

**What we want:** $\dot W_s = ?$

1. **The energy of motion**, in kJ/kg:

$$\begin{aligned}
\Delta e &= \dfrac{V_2^2 - V_1^2}{2 \times 1000} &&\text{put the values in} \\
\Delta e &= \dfrac{150^2 - 50^2}{2 \times 1000} &&\text{square the 150} \\
\Delta e &= \dfrac{22\,500 - 50^2}{2 \times 1000} &&\text{square the 50} \\
\Delta e &= \dfrac{22\,500 - 2500}{2 \times 1000} &&\text{subtract} \\
\Delta e &= \dfrac{20\,000}{2 \times 1000} &&\text{multiply} \\
\Delta e &= \dfrac{20\,000}{2000} &&\text{divide} \\
\Delta e &= 10 \text{ kJ/kg}
\end{aligned}$$

2. **The shaft power:**

$$\begin{aligned}
\dot Q - \dot W_s &= \dot m\left[(h_2 - h_1) + \Delta e\right] &&\text{take $\dot Q$ from both sides} \\
-\dot W_s &= \dot m\left[(h_2 - h_1) + \Delta e\right] - \dot Q &&\text{multiply both sides by $-1$} \\
\dot W_s &= \dot Q - \dot m\left[(h_2 - h_1) + \Delta e\right] &&\text{put the values in} \\
\dot W_s &= -100 - 5\left[(2400 - 3200) + 10\right] &&\text{subtract in the bracket} \\
\dot W_s &= -100 - 5\left[-800 + 10\right] &&\text{add} \\
\dot W_s &= -100 - 5 \times (-790) &&\text{multiply} \\
\dot W_s &= -100 + 3950 &&\text{add} \\
\dot W_s &= \mathbf{3850} \text{ kW}
\end{aligned}$$

![A steam turbine inside a control volume. Each second 5 kg of steam enters with 3200 kJ/kg at 50 m/s and leaves with 2400 kJ/kg at 150 m/s. 100 kW leaks out as heat and 3850 kW comes out at the shaft](images/ce-turbine.svg)

## Control volumes on one page
<!-- bite: 4e4e82b4-3a2e-5b3f-93a0-b60eec28fe7b -->

1. **Draw the box.** Cut across openings where you know the speed or want the force. Cut at right angles to the flow.
2. **Mark every crossing** with an arrow, and every force on what is inside.
3. **Ask if it is steady.** If yes, drop the build-up term.
4. **Mass:** $\sum\rho AV$ in = $\sum\rho AV$ out.
5. **Momentum**, one direction at a time: $\sum F = \dot m(v_{\text{out}} - v_{\text{in}})$.
6. **Energy:** $\dot Q - \dot W_s = \dot m\left[\Delta h + \Delta\frac{V^2}{2} + g\Delta z\right]$.
7. **Turn the sign round** if you want the force on the wall and not on the fluid.

## Common pitfalls
<!-- bite: 9ec84699-4fe8-5388-8f13-ed4ae6f8cecc -->

1. **Forgetting that velocity has a sign.** A jet turned back leaves with a negative speed, so the change is bigger, not zero.
2. **Leaving out pressure.** On a pipe bend, the pressure on both openings pushes on the fluid too.
3. **Mixing J and kJ.** $V^2/2$ is in J/kg; tables give enthalpy in kJ/kg.
4. **Dropping the build-up term when it matters.** A filling tank is not steady.

## Check your understanding
<!-- bite: 2ee9779c-8684-527d-96d5-baa4198822c7 -->

1. <!-- q: exact id="2562736f-57a4-59c8-9622-f3058f9e11c9" answer="18" -->
   Oil flows steadily at 2 m/s in a pipe 0.3 m wide, which narrows to 0.1 m. What is the speed in the narrow part, in m/s?

   <details><summary>Answer</summary>

   **What we want:** $V_2 = ?$

   $$\begin{aligned}
   V_2 &= \left(\dfrac{d_1}{d_2}\right)^2 V_1 &&\text{put the values in} \\
   V_2 &= \left(\dfrac{0.3}{0.1}\right)^2 \times 2 &&\text{divide} \\
   V_2 &= 3^2 \times 2 &&\text{square} \\
   V_2 &= 9 \times 2 &&\text{multiply} \\
   V_2 &= 18 \text{ m/s}
   \end{aligned}$$

   </details>

2. <!-- q: exact id="c0f6694a-f592-576b-bd78-5cad7fc45060" answer="2" -->
   A tank with a floor of 3 m² takes in 0.010 m³/s and loses 0.004 m³/s. How fast does the level rise, in mm/s?

   <details><summary>Answer</summary>

   **What we want:** $\dfrac{dh}{dt} = ?$

   $$\begin{aligned}
   \dfrac{dh}{dt} &= \dfrac{Q_{\text{in}} - Q_{\text{out}}}{A} &&\text{put the values in} \\
   \dfrac{dh}{dt} &= \dfrac{0.010 - 0.004}{3} &&\text{subtract} \\
   \dfrac{dh}{dt} &= \dfrac{0.006}{3} &&\text{divide} \\
   \dfrac{dh}{dt} &= 0.002 \text{ m/s}
   \end{aligned}$$

   That is 2 mm/s.

   </details>

3. <!-- q: exact id="f894fcc9-cbbc-5744-bc3a-6fede38472d6" answer="450" -->
   A water jet of area 0.002 m² at 15 m/s hits a flat wall and spreads sideways. What force does it put on the wall, in N?

   <details><summary>Answer</summary>

   **What we want:** $F = ?$

   $$\begin{aligned}
   \dot m &= \rho A V &&\text{put the values in} \\
   \dot m &= 1000 \times 0.002 \times 15 &&\text{multiply $1000 \times 0.002$} \\
   \dot m &= 2 \times 15 &&\text{multiply} \\
   \dot m &= 30 \text{ kg/s}
   \end{aligned}$$

   $$\begin{aligned}
   F &= \dot m\,(v_{\text{in}} - v_{\text{out}}) &&\text{put the values in} \\
   F &= 30 \times (15 - 0) &&\text{subtract} \\
   F &= 30 \times 15 &&\text{multiply} \\
   F &= 450 \text{ N}
   \end{aligned}$$

   </details>

4. <!-- q: mcq id="e1fa4fe3-31ef-5917-86d5-9c9284d56778" -->
   At one part of a control surface $\mathbf{v}\cdot\mathbf{n}$ is negative. What is happening there?

   - [ ] fluid is leaving
   - [x] fluid is entering
   - [ ] fluid slides along the surface
   - [ ] the flow is unsteady

   <details><summary>Answer</summary>

   $\mathbf{n}$ points outwards. A negative $\mathbf{v}\cdot\mathbf{n}$ means the fluid moves against it, so it is coming in.

   </details>

5. <!-- q: exact id="48a1675c-a226-5700-bfdc-e069b827ac1d" answer="80" -->
   Air flows steadily through a heater at 2 kg/s. Its enthalpy goes from 300 to 340 kJ/kg, there is no shaft, and changes of speed and height are small. How much heat goes in each second, in kW?

   <details><summary>Answer</summary>

   **What we want:** $\dot Q = ?$

   With no shaft, $\dot W_s = 0$:

   $$\begin{aligned}
   \dot Q &= \dot m\,(h_2 - h_1) &&\text{put the values in} \\
   \dot Q &= 2 \times (340 - 300) &&\text{subtract} \\
   \dot Q &= 2 \times 40 &&\text{multiply} \\
   \dot Q &= 80 \text{ kW}
   \end{aligned}$$

   </details>

6. <!-- q: open id="d589348c-9f5b-57d5-9495-21067b67ee4d" -->
   Say in words what the two terms on the right of the Reynolds transport theorem mean.

   <details><summary>Answer</summary>

   The first is how fast the quantity builds up inside the control volume. The second is how fast it flows out through the surface, less what flows in. Together they give the rate of change for the material that fills the box at that moment.

   </details>

## Before moving on
<!-- bite: 98d9e8f8-e831-5b02-936a-65d99070c26c -->

You can draw a box round almost any machine and find its speeds, forces and power. **Next:** [[continuum-mechanics/21-material-and-spatial-time-derivatives|21 — Material and Spatial Time Derivatives]]: how to go back and forth between the box and the material inside it.

## Related
<!-- bite: 390e167c-6430-5678-9dde-d2a3634eae0d -->

- [[continuum-mechanics/12-conservation-laws|Conservation Laws]] — the same laws at a point
- [[thermodynamics/05-the-first-law-for-open-systems|The First Law for Open Systems]] — more machines worked with the energy equation
- [[fluid-mechanics/10-momentum-and-the-forces-of-flow|Momentum and the Forces of Flow]] — bends, nozzles and vanes
- [[continuum-mechanics/index|Continuum mechanics map]]

## About this lesson
<!-- bite: e8574750-d55f-4e17-aacb-f74e75fc19c4 -->

**Level:** Intermediate. **Covers:** the transport theorem and the mass, momentum and energy balances for a fixed region. The numbers are checked by `scripts/diagrams/continuum_extra.py`.
