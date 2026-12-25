---
id: 57266f05-ea5a-4de8-b04b-7ec4089811b5
kind: exam
minutes: 120
choose: 4
---

# PHY 102 Mock Exam 3

This mock covers all of PHY 102: heat, temperature and its scales; the gas laws; the kinetic theory; thermal conductivity; the zeroth, first and second laws of thermodynamics, with heat engines and entropy; elasticity; pressure, buoyancy and Archimedes' principle; Bernoulli's equation; surface tension; and viscosity. Sit it closed book, on paper, in one go. You need a ruler and a scientific calculator.

**Instructions:** answer **any four questions out of six**. Each question carries 15 marks, so the paper is out of 60 marks. Time allowed: **2 hours**, about 30 minutes a question. Write the formula first, then your working. The app counts your best four questions. The worked answers open after you hand in; mark yourself honestly against them.

**Use these values:** $g = 9.8$ m/s², 0 °C = 273 K, $R = 8.31$ J/mol K, Boltzmann's constant $k = 1.38 \times 10^{-23}$ J/K, pressure of the air $1.01 \times 10^5$ Pa. For water: density 1000 kg/m³, $c = 4200$ J/kg K, $L_f = 336\,000$ J/kg, $L_v = 2\,260\,000$ J/kg, $\gamma = 0.072$ N/m, $\eta = 1.0 \times 10^{-3}$ Pa s.

## Question 1

### (a) A box of ice
<!-- q: open id="6e97d443" marks="7" -->

A cooler box has walls of foam ($k = 0.025$ W/m K) that are 4.0 cm thick, with a total area of 1.2 m². It is full of ice at 0 °C, and the outside of the box is at 30 °C. (i) Find the heat that enters each second. (ii) How much ice melts in 8 hours? (iii) Why is foam such a good insulator? (7 marks)

<details><summary>Solution</summary>

**(i)**

$$\begin{aligned}
\frac Qt &= \frac{kA\,\Delta\theta}{L} &&\text{put the values in} \\
&= \frac{0.025 \times 1.2 \times 30}{0.040} &&\text{work it out} \\
&= \mathbf{22.5 \text{ W}}
\end{aligned}$$

This earns (3 marks).

**(ii)** The heat is $22.5 \times 8 \times 3600 = 648\,000$ J (1 mark).

$$\begin{aligned}
m &= \frac{Q}{L_f} &&\text{put the values in} \\
&= \frac{648\,000}{336\,000} &&\text{divide} \\
&= \mathbf{1.93 \text{ kg}}
\end{aligned}$$

This earns (2 marks).

**(iii)** It is full of **trapped, still air**, which conducts badly and can't move to carry heat away (1 mark).

**Revise:** [[physics/07-thermal-conductivity|Thermal Conductivity]].

</details>

### (b) A new scale
<!-- q: open id="06357842" marks="8" -->

(i) What is the difference between heat and temperature? (ii) A student makes a new scale, °Z. The ice point is 20 °Z and the steam point is 170 °Z. What is 37 °C on this scale? (iii) What is 95 °Z in °C? (8 marks)

<details><summary>Solution</summary>

**(i)** Temperature is the **degree of hotness** of a body (1 mark). Heat is **energy that flows** from a hotter body to a colder one because of the difference in temperature (1 mark).

**(ii)** The gap between the fixed points is 150 °Z for 100 °C (1 mark).

$$\begin{aligned}
Z &= 20 + \frac{\theta}{100} \times 150 &&\text{put θ in} \\
&= 20 + 0.37 \times 150 &&\text{work it out} \\
&= \mathbf{75.5 °Z}
\end{aligned}$$

This earns (2 marks).

**(iii)**

$$\begin{aligned}
\theta &= \frac{Z - 20}{150} \times 100 &&\text{put Z in} \\
&= \frac{95 - 20}{150} \times 100 &&\text{work it out} \\
&= \mathbf{50 °C}
\end{aligned}$$

This earns (3 marks).

**Revise:** [[physics/04-heat-and-temperature|Heat and Temperature]].

</details>

## Question 2

### (a) A tyre in the heat
<!-- q: open id="a6f8365d" marks="8" -->

In the morning, a tyre gauge reads 200 kPa at 27 °C. The air outside has a pressure of 100 kPa. (i) What is the absolute pressure in the tyre? (ii) In the afternoon the tyre is at 47 °C, and its volume hasn't changed. What does the gauge read? (iii) What share of the air must be let out, at 47 °C, to go back to a reading of 200 kPa? (8 marks)

<details><summary>Solution</summary>

**(i)** $200 + 100 = \mathbf{300}$ **kPa** (1 mark).

**(ii)**

$$\begin{aligned}
p_2 &= p_1 \times \frac{T_2}{T_1} &&\text{put the absolute values in} \\
&= 300 \times \frac{320}{300} &&\text{multiply} \\
&= \mathbf{320 \text{ kPa}}
\end{aligned}$$

This earns (3 marks). The gauge reads $320 - 100 = \mathbf{220}$ **kPa** (1 mark).

**(iii)** With the same volume and temperature, the pressure goes with the number of moles. It must fall from 320 to 300 kPa absolute (1 mark):

$$\begin{aligned}
\text{share} &= \frac{320 - 300}{320} &&\text{work it out} \\
&= \mathbf{0.0625}
\end{aligned}$$

This earns (2 marks): about 6%.

**Revise:** [[physics/05-the-gas-laws|The Gas Laws]].

</details>

### (b) Boiling and entropy
<!-- q: open id="0093aa4e" marks="7" -->

(i) State the second law of thermodynamics with entropy. (ii) 0.20 kg of water boils away at 100 °C. By how much does its entropy rise? (iii) 900 J flows from a body at 450 K to one at 300 K. Find the total change in entropy. (7 marks)

<details><summary>Solution</summary>

**(i)** The **total entropy** of a system and its surroundings **never decreases** (2 marks).

**(ii)** The heat is $0.20 \times 2\,260\,000 = 452\,000$ J (1 mark).

$$\begin{aligned}
\Delta S &= \frac QT &&\text{put the values in, with T = 373 K} \\
&= \frac{452\,000}{373} &&\text{divide} \\
&= \mathbf{1210} \text{ J/K}
\end{aligned}$$

This earns (2 marks).

**(iii)**

$$\begin{aligned}
\Delta S &= -\frac{Q}{T_h} + \frac{Q}{T_c} &&\text{put the values in} \\
&= -\frac{900}{450} + \frac{900}{300} &&\text{work it out} \\
&= \mathbf{+1} \text{ J/K}
\end{aligned}$$

This earns (2 marks).

**Revise:** [[physics/28-heat-engines-and-entropy|The Laws of Thermodynamics 2]].

</details>

## Question 3

### (a) A pump and two other gases
<!-- q: open id="ff0f4a86" marks="7" -->

(i) A person does 90 J of work on the air in a pump, and it loses 20 J of heat. Find its change in internal energy. (ii) Gas A expands at a constant temperature and does 75 J of work. How much heat does it take in? (iii) Gas B expands with no heat flow and does 75 J of work. What happens to its temperature, and why? (iv) Which law of thermodynamics does a thermometer depend on? (7 marks)

<details><summary>Solution</summary>

**(i)** $W = -90$ J and $Q = -20$ J (1 mark).

$$\begin{aligned}
\Delta U &= Q - W &&\text{put the values in} \\
&= -20 + 90 &&\text{add} \\
&= \mathbf{70 \text{ J}}
\end{aligned}$$

This earns (2 marks).

**(ii)** $\Delta U = 0$, so $Q = W = \mathbf{75}$ **J** (1 mark).

**(iii)** It **falls** (1 mark). $Q = 0$, so $\Delta U = -75$ J: the gas pays for the work with its own internal energy (1 mark).

**(iv)** The **zeroth** law (1 mark).

**Revise:** [[physics/08-the-laws-of-thermodynamics-a-first-look|The Laws of Thermodynamics 1]].

</details>

### (b) Four molecules
<!-- q: open id="f28cbea7" marks="8" -->

(i) Four molecules move at 200, 300, 400 and 500 m/s. Find their mean speed and their rms speed. (ii) Find the average kinetic energy of one molecule of a gas at 57 °C. (iii) Oxygen ($M = 0.032$ kg/mol) and hydrogen ($M = 0.002$ kg/mol) are at the same temperature. How many times as fast does the hydrogen move? (8 marks)

<details><summary>Solution</summary>

**(i)** The mean is $\frac{1400}{4} = \mathbf{350}$ **m/s** (1 mark).

$$\begin{aligned}
c_{\text{rms}} &= \sqrt{\frac{200^2 + 300^2 + 400^2 + 500^2}{4}} &&\text{add, and divide} \\
&= \sqrt{135\,000} &&\text{take the root} \\
&= \mathbf{367 \text{ m/s}}
\end{aligned}$$

This earns (2 marks).

**(ii)**

$$\begin{aligned}
E &= \frac32kT &&\text{put the values in, with T = 330 K} \\
&= 1.5 \times 1.38 \times 10^{-23} \times 330 &&\text{multiply} \\
&= \mathbf{6.83 \times 10^{-21} \text{ J}}
\end{aligned}$$

This earns (3 marks).

**(iii)** The speed goes with $\frac{1}{\sqrt M}$, so $\sqrt{\frac{0.032}{0.002}} = \sqrt{16} = \mathbf{4}$ times (2 marks).

**Revise:** [[physics/06-the-kinetic-theory-of-gases|The Kinetic Theory of Gases]].

</details>

## Question 4

### (a) A hot-air balloon
<!-- q: open id="6338cbc2" marks="7" -->

(i) Why does the water at the bottom of a box push harder than the water at its top? (ii) A balloon holds 2000 m³ of hot air of density 0.95 kg/m³. The cold air outside has 1.20 kg/m³. The balloon, basket and burner have a mass of 350 kg. What load can it just lift? (iii) How could the pilot go down? (7 marks)

<details><summary>Solution</summary>

**(i)** The bottom is **deeper**, and the pressure grows with depth, $p = \rho gh$ (2 marks).

**(ii)** The air it displaces has a mass of $1.20 \times 2000 = 2400$ kg, and the hot air has $0.95 \times 2000 = 1900$ kg (2 marks).

$$\begin{aligned}
\text{load} &= 2400 - 1900 - 350 &&\text{subtract} \\
&= \mathbf{150 \text{ kg}}
\end{aligned}$$

This earns (2 marks).

**(iii)** Let the air inside **cool**. It gets denser, so the balloon gets heavier (1 mark).

**Revise:** [[physics/10-buoyancy-and-archimedes-principle|Buoyancy and Archimedes' Principle]].

</details>

### (b) A wick in kerosene
<!-- q: open id="551f6fda" marks="8" -->

(i) Show that a liquid rises to $h = \frac{2\gamma\cos\theta}{\rho gr}$ in a thin tube. (ii) The gaps in a wick act like tubes with a radius of 0.020 mm. Kerosene has $\gamma = 0.028$ N/m, a density of 800 kg/m³ and $\theta = 0°$. How high can it climb? (iii) Name two other places where you meet capillarity. (8 marks)

<details><summary>Solution</summary>

**(i)** The surface pulls up all round the edge: $\gamma \times 2\pi r \times \cos\theta$ (1 mark). This carries the weight of the column, $\rho \times \pi r^2h \times g$ (1 mark). Set them equal, and divide by $\rho g\pi r^2$ (1 mark).

**(ii)**

$$\begin{aligned}
h &= \frac{2\gamma\cos\theta}{\rho gr} &&\text{put the values in} \\
&= \frac{2 \times 0.028 \times 1}{800 \times 9.8 \times 2.0 \times 10^{-5}} &&\text{work it out} \\
&= \mathbf{0.36 \text{ m}}
\end{aligned}$$

This earns (3 marks).

**(iii)** Any two (2 marks): a towel, tissue in tea, damp walls, water in soil, ink on paper.

**Revise:** [[physics/12-surface-tension-and-capillarity|Surface Tension and Capillarity]].

</details>

## Question 5

### (a) A meter in the water main
<!-- q: open id="efa2d4bd" marks="8" -->

A Venturi meter sits in a level pipe. The pipe has an area of 80 cm², and its throat has 20 cm². The pressure of the water drops by 7500 Pa. (i) What is the equation of continuity, and what does it assume? (ii) Find the speed in the pipe. (iii) Find the flow in litres per second. (8 marks)

![A Venturi meter: 80 cm² in the pipe and 20 cm² in the throat.](../../physics/images/p102-3-venturi.svg)

<details><summary>Solution</summary>

**(i)** $A_1v_1 = A_2v_2$ (1 mark). The fluid is **incompressible** and the flow is steady (1 mark).

**(ii)** The throat has a quarter of the area, so $v_2 = 4v_1$ (1 mark).

$$\begin{aligned}
p_1 - p_2 &= \frac12\rho(v_2^2 - v_1^2) &&\text{put v₂ = 4v₁ in} \\
7500 &= 500 \times 15v_1^2 &&\text{divide both sides by 7500, and take the root} \\
v_1 &= \mathbf{1.0 \text{ m/s}}
\end{aligned}$$

This earns (3 marks).

**(iii)**

$$\begin{aligned}
Q &= A_1v_1 &&\text{put the values in, with 80 cm² = 0.0080 m²} \\
&= 0.0080 \times 1.0 &&\text{multiply} \\
&= \mathbf{0.0080 \text{ m}^3\text{/s}}
\end{aligned}$$

This earns (2 marks): 8.0 litres per second.

**Revise:** [[physics/11-bernoulli-s-equation|Bernoulli's Equation]].

</details>

### (b) Blood, oil and a narrow way
<!-- q: open id="01d572e7" marks="7" -->

(i) A plate of 0.030 m² slides at 0.20 m/s on a film 0.50 mm thick. The force is 0.60 N. Find $\eta$. (ii) Fat makes the radius of a blood vessel half as big. By what factor does the flow fall, if the pressure stays the same? (iii) What is the difference between streamline and turbulent flow? (7 marks)

<details><summary>Solution</summary>

**(i)**

$$\begin{aligned}
\eta &= \frac{Fd}{Av} &&\text{put the values in} \\
&= \frac{0.60 \times 0.50 \times 10^{-3}}{0.030 \times 0.20} &&\text{work it out} \\
&= \mathbf{0.050 \text{ Pa s}}
\end{aligned}$$

This earns (3 marks).

**(ii)** The flow goes with $r^4$, so it falls to $\left(\frac12\right)^4 = \mathbf{\frac{1}{16}}$ (2 marks).

**(iii)** In streamline flow the paths are **smooth and don't cross** (1 mark). In turbulent flow there are **whirls**, and the speed at a point keeps changing (1 mark).

**Revise:** [[physics/30-viscosity|Viscosity]].

</details>

## Question 6

### (a) A spring that shoots a ball
<!-- q: open id="639a7fe5" marks="8" -->

(i) State Hooke's law. (ii) A spring with $k = 800$ N/m is pressed in by 10 cm. Find the force and the energy stored. (iii) It shoots a ball of 20 g straight up. How high does the ball go, without air resistance? (8 marks)

<details><summary>Solution</summary>

**(i)** The extension is **directly proportional to the force**, as long as the **elastic limit** isn't passed (2 marks).

**(ii)**

$$\begin{aligned}
F &= ke &&\text{put the values in} \\
&= 800 \times 0.10 &&\text{multiply} \\
&= \mathbf{80 \text{ N}}
\end{aligned}$$

This earns (1 mark).

$$\begin{aligned}
W &= \frac12ke^2 &&\text{put the values in} \\
&= \frac12 \times 800 \times 0.10^2 &&\text{work it out} \\
&= \mathbf{4.0 \text{ J}}
\end{aligned}$$

This earns (2 marks).

**(iii)** All of it becomes potential energy:

$$\begin{aligned}
h &= \frac{W}{mg} &&\text{put the values in} \\
&= \frac{4.0}{0.020 \times 9.8} &&\text{work it out} \\
&= \mathbf{20.4 \text{ m}}
\end{aligned}$$

This earns (3 marks).

**Revise:** [[physics/29-elasticity|Elasticity]].

</details>

### (b) A gate in a dam
<!-- q: open id="78d11474" marks="7" -->

A gate is 5.0 m wide, and the water behind it is 4.0 m deep. (i) Find the gauge pressure at the bottom of the gate. (ii) Find the force of the water on the gate. (iii) Why is the force smaller than bottom pressure × area? (7 marks)

<details><summary>Solution</summary>

**(i)**

$$\begin{aligned}
p &= \rho gh &&\text{put the values in} \\
&= 1000 \times 9.8 \times 4.0 &&\text{multiply} \\
&= \mathbf{39\,200 \text{ Pa}}
\end{aligned}$$

This earns (2 marks).

**(ii)**

$$\begin{aligned}
F &= \frac12\rho gh \times (\text{width} \times h) &&\text{put the values in} \\
&= \frac12 \times 39\,200 \times (5.0 \times 4.0) &&\text{multiply} \\
&= \mathbf{392\,000 \text{ N}}
\end{aligned}$$

This earns (3 marks).

**(iii)** The pressure is **zero at the top** and grows steadily (1 mark). So the average is only **half** of the pressure at the bottom (1 mark).

**Revise:** [[physics/09-pressure-and-hydrostatics|Pressure and Hydrostatics]].

</details>

## About this mock exam

We hold no past paper for PHY 102, so this paper is our own, and the format (2 hours, any 4 of 6 questions, 15 marks each) is assumed. Every number is checked, and every picture drawn, by `scripts/diagrams/physics_102_mocks.py`.
