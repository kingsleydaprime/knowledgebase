---
id: fe75e813-1216-4dce-bd39-a085f2db416b
kind: exam
minutes: 120
choose: 4
---

# PHS 121 Mock Exam 2

This mock covers all of PHS 121: heat, temperature and its scales; the gas laws; the kinetic theory; thermal conductivity; the zeroth, first and second laws of thermodynamics, with heat engines and entropy; elasticity; pressure, buoyancy and Archimedes' principle; Bernoulli's equation; surface tension; and viscosity. Sit it closed book, on paper, in one go. You need a ruler and a scientific calculator.

**Instructions:** answer **any four questions out of six**. Each question carries 15 marks, so the paper is out of 60 marks. Time allowed: **2 hours**, about 30 minutes a question. Write the formula first, then your working. The app counts your best four questions. The worked answers open after you hand in; mark yourself honestly against them.

**Use these values:** $g = 9.8$ m/s², 0 °C = 273 K, $R = 8.31$ J/mol K, Boltzmann's constant $k = 1.38 \times 10^{-23}$ J/K, pressure of the air $1.01 \times 10^5$ Pa. For water: density 1000 kg/m³, $c = 4200$ J/kg K, $L_f = 336\,000$ J/kg, $L_v = 2\,260\,000$ J/kg, $\gamma = 0.072$ N/m, $\eta = 1.0 \times 10^{-3}$ Pa s.

## Question 1

### (a) Along a copper bar
<!-- q: open id="d8ca82b3" marks="7" -->

A lagged copper bar is 60 cm long, with an area of $3.0 \times 10^{-4}$ m² and $k = 400$ W/m K. Its ends are kept at 90 °C and 30 °C. (i) What is the steady state? (ii) Find the temperature gradient. (iii) Find the heat that flows each second. (iv) Find the temperature 20 cm from the hot end. (7 marks)

<details><summary>Solution</summary>

**(i)** Every point of the bar **keeps its temperature** as time goes on (1 mark).

**(ii)**

$$\begin{aligned}
\text{gradient} &= \frac{\theta_1 - \theta_2}{L} &&\text{put the values in} \\
&= \frac{90 - 30}{0.60} &&\text{divide} \\
&= \mathbf{100 °C\text{/m}}
\end{aligned}$$

This earns (2 marks).

**(iii)**

$$\begin{aligned}
\frac Qt &= kA \times \text{gradient} &&\text{put the values in} \\
&= 400 \times 3.0 \times 10^{-4} \times 100 &&\text{multiply} \\
&= \mathbf{12 \text{ W}}
\end{aligned}$$

This earns (2 marks).

**(iv)** It falls by $100 \times 0.20 = 20$ °C, so it is $\mathbf{70}$ **°C** (2 marks).

**Revise:** [[physics/07-thermal-conductivity|Thermal Conductivity]].

</details>

### (b) Helium in a balloon
<!-- q: open id="6f3b1106" marks="8" -->

(i) A molecule of mass $m$ moves at speed $u$ between two walls that are $L$ apart. Show that its average force on one wall is $\frac{mu^2}{L}$. (ii) Helium has a density of 0.164 kg/m³ at $1.01 \times 10^5$ Pa. Find the rms speed of its molecules. (iii) Will oxygen at the same temperature be faster or slower? Why? (8 marks)

<details><summary>Solution</summary>

**(i)** At each hit the momentum changes from $mu$ to $-mu$, which is $2mu$ (1 mark). The time between two hits on the same wall is $\frac{2L}{u}$ (1 mark). Force is change of momentum divided by time: $\frac{2mu}{2L/u} = \frac{mu^2}{L}$ (1 mark).

**(ii)**

$$\begin{aligned}
c_{\text{rms}} &= \sqrt{\frac{3p}{\rho}} &&\text{put the values in} \\
&= \sqrt{\frac{3 \times 1.01 \times 10^5}{0.164}} &&\text{work it out} \\
&= \mathbf{1360 \text{ m/s}}
\end{aligned}$$

This earns (3 marks).

**(iii)** **Slower** (1 mark). The average kinetic energy is the same at the same temperature, and oxygen molecules have a bigger mass (1 mark).

**Revise:** [[physics/06-the-kinetic-theory-of-gases|The Kinetic Theory of Gases]].

</details>

## Question 2

### (a) An engine and its entropy
<!-- q: open id="72c6f493" marks="8" -->

An engine works between 527 °C and 127 °C. In each cycle it takes in 1000 J and does 350 J of work. (i) Find its efficiency. (ii) Find the highest efficiency possible between these temperatures. (iii) Find the total change in entropy of the hot body and the cold body in one cycle. (iv) What does the sign tell you? (8 marks)

<details><summary>Solution</summary>

**(i)** $\frac{350}{1000} = \mathbf{0.35}$, or 35% (1 mark).

**(ii)**

$$\begin{aligned}
\eta_{\max} &= 1 - \frac{T_c}{T_h} &&\text{put the kelvin temperatures in} \\
&= 1 - \frac{400}{800} &&\text{work it out} \\
&= \mathbf{0.50}
\end{aligned}$$

This earns (2 marks).

**(iii)** The cold body gets $1000 - 350 = 650$ J (1 mark).

$$\begin{aligned}
\Delta S &= -\frac{Q_h}{T_h} + \frac{Q_c}{T_c} &&\text{put the values in} \\
&= -\frac{1000}{800} + \frac{650}{400} &&\text{divide} \\
&= -1.25 + 1.625 &&\text{add} \\
&= \mathbf{+0.375} \text{ J/K}
\end{aligned}$$

This earns (3 marks).

**(iv)** It is positive, so the second law **allows** this engine (1 mark).

**Revise:** [[physics/28-heat-engines-and-entropy|The Laws of Thermodynamics 2]].

</details>

### (b) Oil in a car jack
<!-- q: open id="43f4f28b" marks="7" -->

(i) Name the three moduli of elasticity, and say which kind of force goes with each. (ii) The pressure in the oil of a jack rises by $3.0 \times 10^7$ Pa. The oil has a bulk modulus of $1.5 \times 10^9$ Pa and a volume of 500 cm³. By how much does it shrink? (7 marks)

<details><summary>Solution</summary>

**(i)** **Young's** modulus: pulling or pushing along a length (1 mark). **Shear** modulus: a sideways force along a face (1 mark). **Bulk** modulus: pressure from all sides (1 mark).

**(ii)**

$$\begin{aligned}
\frac{\Delta V}{V} &= \frac{\Delta p}{K} &&\text{put the values in} \\
&= \frac{3.0 \times 10^7}{1.5 \times 10^9} &&\text{divide} \\
&= \mathbf{0.020}
\end{aligned}$$

$$\begin{aligned}
\Delta V &= 0.020 \times V &&\text{put V in} \\
&= 0.020 \times 500 &&\text{multiply} \\
&= \mathbf{10 \text{ cm}^3}
\end{aligned}$$

This earns (4 marks).

**Revise:** [[physics/29-elasticity|Elasticity]].

</details>

## Question 3

### (a) A bath for a baby
<!-- q: open id="ab03ec14" marks="8" -->

A nurse pours 0.30 kg of water at 90 °C into 0.20 kg of water at 20 °C. No heat is lost. (i) What is thermal equilibrium? (ii) Find the final temperature. (iii) Write it in °F. (iv) Is this safe for a baby? (8 marks)

<details><summary>Solution</summary>

**(i)** Both bodies have the **same temperature**, so no heat flows between them (2 marks).

**(ii)** Heat lost = heat gained, and $c$ cancels (1 mark):

$$\begin{aligned}
0.30(90 - \theta) &= 0.20(\theta - 20) &&\text{open the brackets} \\
27 - 0.30\theta &= 0.20\theta - 4 &&\text{collect θ on one side} \\
31 &= 0.50\theta &&\text{divide both sides by 0.50} \\
\theta &= \mathbf{62 °C}
\end{aligned}$$

This earns (3 marks).

**(iii)** $\frac95 \times 62 + 32 = \mathbf{143.6}$ **°F** (1 mark).

**(iv)** No. The body is at 37 °C, so 62 °C burns (1 mark).

**Revise:** [[physics/04-heat-and-temperature|Heat and Temperature]].

</details>

### (b) A barometer on a hill
<!-- q: open id="ed2cc5ff" marks="7" -->

(i) How does a mercury barometer work? (ii) On a high mountain the mercury stands only 60 cm high. Find the pressure of the air there. (Mercury: 13 600 kg/m³.) (iii) How tall would a barometer with water have to be, at $1.01 \times 10^5$ Pa? (7 marks)

<details><summary>Solution</summary>

**(i)** The air presses on the mercury in the dish (1 mark) and holds up a column whose pressure $\rho gh$ equals its own. Above the column there is a **vacuum** (1 mark).

**(ii)**

$$\begin{aligned}
p &= \rho gh &&\text{put the values in} \\
&= 13\,600 \times 9.8 \times 0.60 &&\text{multiply} \\
&= \mathbf{8.0 \times 10^4 \text{ Pa}}
\end{aligned}$$

This earns (3 marks).

**(iii)**

$$\begin{aligned}
h &= \frac{p_0}{\rho g} &&\text{put water in} \\
&= \frac{1.01 \times 10^5}{1000 \times 9.8} &&\text{divide} \\
&= \mathbf{10.3 \text{ m}}
\end{aligned}$$

This earns (2 marks).

**Revise:** [[physics/09-pressure-and-hydrostatics|Pressure and Hydrostatics]].

</details>

## Question 4

### (a) Testing a battery
<!-- q: open id="6aad48e3" marks="7" -->

A hydrometer has a mass of 20 g. The thin stem has an area of 0.50 cm². (i) What does a hydrometer measure? (ii) What volume is under the surface in water, and in battery acid with a density of 1.25 g/cm³? (iii) How much higher does it stand in the acid? (7 marks)

<details><summary>Solution</summary>

**(i)** The **density** of a liquid (1 mark).

**(ii)** It floats, so it displaces 20 g of the liquid (1 mark).

$$\begin{aligned}
V &= \frac m\rho &&\text{put the water in} \\
&= \frac{20}{1.00} &&\text{divide} \\
&= \mathbf{20 \text{ cm}^3}
\end{aligned}$$

$$\begin{aligned}
V &= \frac m\rho &&\text{put the acid in} \\
&= \frac{20}{1.25} &&\text{divide} \\
&= \mathbf{16 \text{ cm}^3}
\end{aligned}$$

This earns (3 marks).

**(iii)** 4 cm³ more of the stem is out of the liquid: $\frac{4}{0.50} = \mathbf{8.0}$ **cm** (2 marks).

**Revise:** [[physics/10-buoyancy-and-archimedes-principle|Buoyancy and Archimedes' Principle]].

</details>

### (b) A sealed pot
<!-- q: open id="fc99ff12" marks="8" -->

A pot is closed when its air is at 27 °C and 100 kPa. Leave out the steam. (i) Which gas law fits, and what does it say? (ii) Find the pressure of the air at 117 °C. (iii) The valve opens at 150 kPa. At what temperature is that, in °C? (8 marks)

<details><summary>Solution</summary>

**(i)** The **pressure law** (1 mark): at a constant volume, the pressure of a fixed mass of gas is **directly proportional to its kelvin temperature** (2 marks).

**(ii)**

$$\begin{aligned}
p_2 &= p_1 \times \frac{T_2}{T_1} &&\text{put the values in} \\
&= 100 \times \frac{390}{300} &&\text{multiply} \\
&= \mathbf{130 \text{ kPa}}
\end{aligned}$$

This earns (2 marks).

**(iii)**

$$\begin{aligned}
T_2 &= T_1 \times \frac{p_2}{p_1} &&\text{put the values in} \\
&= 300 \times \frac{150}{100} &&\text{multiply} \\
&= 450 \text{ K} &&\text{take 273 away} \\
\theta &= \mathbf{177 °C}
\end{aligned}$$

This earns (3 marks).

**Revise:** [[physics/05-the-gas-laws|The Gas Laws]].

</details>

## Question 5

### (a) The wing of a small plane
<!-- q: open id="117d2164" marks="7" -->

Air moves at 70 m/s over a wing and at 60 m/s under it. The density of the air is 1.2 kg/m³, and the wing has an area of 15 m². (i) Where is the pressure lower, and which principle says so? (ii) Find the pressure difference. (iii) Find the lift. (7 marks)

![Fast air above a wing and slower air below it.](../../physics/images/p121-2-wing.svg)

<details><summary>Solution</summary>

**(i)** **Above** the wing, where the air is faster (1 mark), by **Bernoulli's principle** (1 mark).

**(ii)**

$$\begin{aligned}
\Delta p &= \frac12\rho(v_1^2 - v_2^2) &&\text{put the values in} \\
&= \frac12 \times 1.2 \times (70^2 - 60^2) &&\text{work it out} \\
&= \mathbf{780 \text{ Pa}}
\end{aligned}$$

This earns (3 marks).

**(iii)** $F = \Delta p \times A = 780 \times 15 = \mathbf{11\,700}$ **N** (2 marks).

**Revise:** [[physics/11-bernoulli-s-equation|Bernoulli's Equation]].

</details>

### (b) Stretching a soap film
<!-- q: open id="253a7152" marks="8" -->

A soap film ($\gamma = 0.025$ N/m) hangs on a frame with a sliding wire 6.0 cm long. (i) Why does a film pull twice? (ii) What force holds the wire? (iii) The wire is pulled out slowly by 4.0 cm. Find the work from force × distance. (iv) Find the work from the new surface, and compare. (8 marks)

<details><summary>Solution</summary>

**(i)** It has **two surfaces**, a front and a back (1 mark).

**(ii)**

$$\begin{aligned}
F &= \gamma \times 2L &&\text{put the values in} \\
&= 0.025 \times 2 \times 0.060 &&\text{multiply} \\
&= \mathbf{3.0 \times 10^{-3} \text{ N}}
\end{aligned}$$

This earns (3 marks).

**(iii)** $W = Fd = 3.0 \times 10^{-3} \times 0.040 = \mathbf{1.2 \times 10^{-4}}$ **J** (2 marks).

**(iv)** The new area is $2 \times 0.060 \times 0.040 = 0.0048$ m², so $W = 0.025 \times 0.0048 = \mathbf{1.2 \times 10^{-4}}$ **J**. It is the same (2 marks).

**Revise:** [[physics/12-surface-tension-and-capillarity|Surface Tension and Capillarity]].

</details>

## Question 6

### (a) Mist over the lagoon
<!-- q: open id="f78b3ee8" marks="7" -->

A droplet of mist has a radius of $2.0 \times 10^{-5}$ m. For air, $\eta = 1.8 \times 10^{-5}$ Pa s, and its density may be left out. (i) State Stokes' law. (ii) Find the terminal velocity of the droplet. (iii) How long does it take to fall 10 m? (iv) Does air get more or less viscous when it is hot? (7 marks)

<details><summary>Solution</summary>

**(i)** The drag on a small ball that moves slowly through a fluid is $F = 6\pi\eta rv$ (1 mark).

**(ii)**

$$\begin{aligned}
v &= \frac{2r^2\rho_sg}{9\eta} &&\text{put the values in} \\
&= \frac{2 \times (2.0 \times 10^{-5})^2 \times 1000 \times 9.8}{9 \times 1.8 \times 10^{-5}} &&\text{work it out} \\
&= \mathbf{0.048 \text{ m/s}}
\end{aligned}$$

This earns (3 marks).

**(iii)** $\frac{10}{0.0484} = \mathbf{207}$ **s**, about 3 and a half minutes (2 marks).

**(iv)** **More** (1 mark).

**Revise:** [[physics/30-viscosity|Viscosity]].

</details>

### (b) A cycle with three corners
<!-- q: open id="e7fe6897" marks="8" -->

A gas starts at A, with $2.0 \times 10^5$ Pa and 1.0 litre. It expands to B at a constant pressure, until it has 3.0 litres. It cools to C at a constant volume. Then it is squeezed back to A at a constant temperature, and 220 J of work is done on it. (i) Find the work of the gas from A to B. (ii) Find its work from B to C. (iii) Find the net work of the cycle. (iv) How much net heat goes in? Give your reason. (8 marks)

![The cycle on the p–V graph: level from A to B, straight down to C, and along a curve back to A.](../../physics/images/p121-2-cycle.svg)

<details><summary>Solution</summary>

**(i)**

$$\begin{aligned}
W &= p\,\Delta V &&\text{put the values in} \\
&= 2.0 \times 10^5 \times 2.0 \times 10^{-3} &&\text{multiply} \\
&= \mathbf{400 \text{ J}}
\end{aligned}$$

This earns (3 marks).

**(ii)** $\mathbf{0}$: the volume stays the same (1 mark).

**(iii)** $400 + 0 - 220 = \mathbf{180}$ **J** (2 marks).

**(iv)** $\mathbf{180}$ **J** (1 mark). The gas is back at A, so $\Delta U = 0$ and $Q = W$ (1 mark).

**Revise:** [[physics/08-the-laws-of-thermodynamics-a-first-look|The Laws of Thermodynamics 1]].

</details>

## About this mock exam

We hold no past paper for PHS 121, so this paper is our own, and the format (2 hours, any 4 of 6 questions, 15 marks each) is assumed. Every number is checked, and every picture drawn, by `scripts/diagrams/physics_102_mocks.py`.
