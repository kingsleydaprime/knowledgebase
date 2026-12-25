---
id: 4d5e3134-8200-455f-a087-b3e243c26d12
kind: exam
minutes: 120
choose: 4
---

# PHS 121 Mock Exam 3

This mock covers all of PHS 121: heat, temperature and its scales; the gas laws; the kinetic theory; thermal conductivity; the zeroth, first and second laws of thermodynamics, with heat engines and entropy; elasticity; pressure, buoyancy and Archimedes' principle; Bernoulli's equation; surface tension; and viscosity. Sit it closed book, on paper, in one go. You need a ruler and a scientific calculator.

**Instructions:** answer **any four questions out of six**. Each question carries 15 marks, so the paper is out of 60 marks. Time allowed: **2 hours**, about 30 minutes a question. Write the formula first, then your working. The app counts your best four questions. The worked answers open after you hand in; mark yourself honestly against them.

**Use these values:** $g = 9.8$ m/s², 0 °C = 273 K, $R = 8.31$ J/mol K, Boltzmann's constant $k = 1.38 \times 10^{-23}$ J/K, pressure of the air $1.01 \times 10^5$ Pa. For water: density 1000 kg/m³, $c = 4200$ J/kg K, $L_f = 336\,000$ J/kg, $L_v = 2\,260\,000$ J/kg, $\gamma = 0.072$ N/m, $\eta = 1.0 \times 10^{-3}$ Pa s.

## Question 1

### (a) The air in a classroom
<!-- q: open id="ff3fdb55" marks="8" -->

A classroom is 5.0 m by 4.0 m by 3.0 m. Its air is at $1.0 \times 10^5$ Pa and 27 °C. (i) How many moles of air does it hold? (ii) Find the mass of the air. ($M = 0.029$ kg/mol.) (iii) The room warms to 37 °C, and the pressure stays the same. What share of the air goes out through the windows? (8 marks)

<details><summary>Solution</summary>

**(i)** The volume is 60 m³ (1 mark).

$$\begin{aligned}
n &= \frac{pV}{RT} &&\text{put the values in} \\
&= \frac{1.0 \times 10^5 \times 60}{8.31 \times 300} &&\text{work it out} \\
&= \mathbf{2410 \text{ mol}}
\end{aligned}$$

This earns (3 marks).

**(ii)** $m = nM = 2407 \times 0.029 = \mathbf{69.8}$ **kg** (2 marks).

**(iii)** With $p$ and $V$ the same, $n$ goes with $\frac1T$. The part that stays is $\frac{300}{310} = 0.968$, so $\mathbf{3.2\%}$ goes out (2 marks).

**Revise:** [[physics/05-the-gas-laws|The Gas Laws]].

</details>

### (b) An air conditioner
<!-- q: open id="6e9a47b1" marks="7" -->

An air conditioner has a coefficient of performance of 3.5, and takes 7000 J from a room each second. (i) Find the electric power it needs. (ii) Find the heat it gives out outside each second. (iii) It moves heat from a cold room to a hot street. Why doesn't this break the second law? (7 marks)

<details><summary>Solution</summary>

**(i)**

$$\begin{aligned}
W &= \frac{Q_c}{\text{COP}} &&\text{put the values in} \\
&= \frac{7000}{3.5} &&\text{divide} \\
&= \mathbf{2000 \text{ W}}
\end{aligned}$$

This earns (3 marks).

**(ii)** $7000 + 2000 = \mathbf{9000}$ **W** (2 marks).

**(iii)** The law says that heat can't go from cold to hot **by itself** (1 mark). Here the compressor does **work** (1 mark).

**Revise:** [[physics/28-heat-engines-and-entropy|The Laws of Thermodynamics 2]].

</details>

## Question 2

### (a) A thermometer that lies
<!-- q: open id="c8b33339" marks="7" -->

A cheap thermometer has equal marks, but it shows 2 °C in melting ice and 97 °C in steam. (i) It shows 40 °C in a pot. What is the true temperature? (ii) What does it show at a true 60 °C? (iii) State the zeroth law of thermodynamics, on which every thermometer depends. (7 marks)

<details><summary>Solution</summary>

**(i)** The gap between its fixed points is $97 - 2 = 95$ marks (1 mark).

$$\begin{aligned}
\theta &= \frac{40 - 2}{95} \times 100 &&\text{work it out} \\
&= \mathbf{40 °C}
\end{aligned}$$

This earns (2 marks). Just here it tells the truth.

**(ii)**

$$\begin{aligned}
X &= 2 + \frac{60}{100} \times 95 &&\text{work it out} \\
&= \mathbf{59 °C}
\end{aligned}$$

This earns (2 marks).

**(iii)** If two bodies are each in thermal equilibrium with a **third** body, they are in thermal equilibrium **with each other** (2 marks).

**Revise:** [[physics/04-heat-and-temperature|Heat and Temperature]].

</details>

### (b) The hatch of a submarine
<!-- q: open id="cfb0c751" marks="8" -->

A submarine is 50 m down in the sea (1025 kg/m³). Its hatch has an area of 0.50 m², and the air inside is at normal pressure. (i) Find the gauge pressure outside the hatch. (ii) Find the force that holds the hatch shut. (iii) Why don't we need the pressure of the air here? (iv) Does the shape of the submarine change the pressure at the hatch? (8 marks)

<details><summary>Solution</summary>

**(i)**

$$\begin{aligned}
p &= \rho gh &&\text{put the values in} \\
&= 1025 \times 9.8 \times 50 &&\text{multiply} \\
&= \mathbf{5.02 \times 10^5 \text{ Pa}}
\end{aligned}$$

This earns (3 marks).

**(ii)**

$$\begin{aligned}
F &= pA &&\text{put the values in} \\
&= 5.02 \times 10^5 \times 0.50 &&\text{multiply} \\
&= \mathbf{2.51 \times 10^5 \text{ N}}
\end{aligned}$$

This earns (2 marks).

**(iii)** It presses on **both sides**, through the water and from the inside, so it cancels (2 marks).

**(iv)** No. The pressure depends only on **depth and density** (1 mark).

**Revise:** [[physics/09-pressure-and-hydrostatics|Pressure and Hydrostatics]].

</details>

## Question 3

### (a) A double window
<!-- q: open id="776d5ecc" marks="8" -->

A double window has an area of 2.0 m². It has two panes of glass, each 4.0 mm thick ($k = 0.80$ W/m K), with 12 mm of still air between them ($k = 0.025$ W/m K). Its outer faces differ by 9.8 °C. (i) Find the heat that passes each second. (ii) Find it for one pane alone, with the same difference. (iii) Say what does the work here. (8 marks)

![Two panes of glass with still air between them.](../../physics/images/p121-3-window.svg)

<details><summary>Solution</summary>

**(i)**

$$\begin{aligned}
R_{\text{glass}} &= \frac{L}{kA} &&\text{put one pane in} \\
&= \frac{0.0040}{0.80 \times 2.0} &&\text{divide} \\
&= 0.0025 \text{ K/W}
\end{aligned}$$

$$\begin{aligned}
R_{\text{air}} &= \frac{L}{kA} &&\text{put the air in} \\
&= \frac{0.012}{0.025 \times 2.0} &&\text{divide} \\
&= 0.240 \text{ K/W}
\end{aligned}$$

This earns (3 marks).

$$\begin{aligned}
\frac Qt &= \frac{\Delta\theta}{R_{\text{glass}} + R_{\text{air}} + R_{\text{glass}}} &&\text{put the values in} \\
&= \frac{9.8}{0.245} &&\text{divide} \\
&= \mathbf{40 \text{ W}}
\end{aligned}$$

This earns (2 marks).

**(ii)** $\frac{9.8}{0.0025} = \mathbf{3920}$ **W** (2 marks).

**(iii)** The **still air**, not the second pane (1 mark).

**Revise:** [[physics/07-thermal-conductivity|Thermal Conductivity]].

</details>

### (b) Through a thin pipe
<!-- q: open id="ae28a772" marks="7" -->

(i) State Poiseuille's law in words. (ii) Water flows through a tube 10 cm long with a radius of 0.50 mm. The pressure difference is 2000 Pa. Find the flow. (iii) How long does it take to collect 100 cm³? (7 marks)

<details><summary>Solution</summary>

**(i)** The volume that flows each second through a thin tube is proportional to the **pressure difference** and to the **fourth power of the radius** (1 mark), and inversely proportional to the **viscosity** and the **length** (1 mark).

**(ii)**

$$\begin{aligned}
Q &= \frac{\pi r^4\,\Delta p}{8\eta L} &&\text{put the values in} \\
&= \frac{\pi \times (5.0 \times 10^{-4})^4 \times 2000}{8 \times 1.0 \times 10^{-3} \times 0.10} &&\text{work it out} \\
&= \mathbf{4.91 \times 10^{-7} \text{ m}^3\text{/s}}
\end{aligned}$$

This earns (3 marks).

**(iii)**

$$\begin{aligned}
t &= \frac VQ &&\text{put the values in, with 100 cm³ = 1.0 × 10⁻⁴ m³} \\
&= \frac{1.0 \times 10^{-4}}{4.91 \times 10^{-7}} &&\text{divide} \\
&= \mathbf{204 \text{ s}}
\end{aligned}$$

This earns (2 marks).

**Revise:** [[physics/30-viscosity|Viscosity]].

</details>

## Question 4

### (a) Mean and root mean square
<!-- q: open id="9e1b8372" marks="7" -->

Four molecules move at 200, 200, 300 and 500 m/s. (i) Find their mean speed. (ii) Find their rms speed. (iii) Why do we use the rms speed for the pressure of a gas? (iv) What happens to the rms speed when the kelvin temperature becomes 9 times as big? (7 marks)

<details><summary>Solution</summary>

**(i)** $\frac{1200}{4} = \mathbf{300}$ **m/s** (1 mark).

**(ii)**

$$\begin{aligned}
c_{\text{rms}} &= \sqrt{\frac{200^2 + 200^2 + 300^2 + 500^2}{4}} &&\text{add, and divide} \\
&= \sqrt{105\,000} &&\text{take the root} \\
&= \mathbf{324 \text{ m/s}}
\end{aligned}$$

This earns (3 marks).

**(iii)** The force of a molecule, $\frac{mu^2}{L}$, goes with the **square** of its speed, so we need the average of the squares (2 marks).

**(iv)** It becomes $\sqrt9 = \mathbf{3}$ times as big (1 mark).

**Revise:** [[physics/06-the-kinetic-theory-of-gases|The Kinetic Theory of Gases]].

</details>

### (b) A log in the river
<!-- q: open id="69d76ee8" marks="8" -->

A log has a volume of 0.50 m³ and a density of 700 kg/m³. (i) Find its mass. (ii) Which fraction of it is under water? (iii) What mass can sit on it before it is fully under? (iv) A person of 65 kg wants to know how many people of that mass it can carry. Answer. (8 marks)

<details><summary>Solution</summary>

**(i)** $m = \rho V = 700 \times 0.50 = \mathbf{350}$ **kg** (2 marks).

**(ii)**

$$\begin{aligned}
\frac{V_d}{V} &= \frac{\rho}{\rho_f} &&\text{put the values in} \\
&= \frac{700}{1000} &&\text{divide} \\
&= \mathbf{0.70}
\end{aligned}$$

This earns (2 marks).

**(iii)** Fully under, it displaces $1000 \times 0.50 = 500$ kg of water. So it can carry $500 - 350 = \mathbf{150}$ **kg** (3 marks).

**(iv)** $\frac{150}{65} = 2.3$, so **two** people (1 mark).

**Revise:** [[physics/10-buoyancy-and-archimedes-principle|Buoyancy and Archimedes' Principle]].

</details>

## Question 5

### (a) Fill in the table
<!-- q: open id="8189d7f6" marks="7" -->

Four gases go through a change. Find the four missing values, and name the changes of C and D.

| Gas | $Q$ (J) | $W$ (J) | $\Delta U$ (J) |
| --- | --- | --- | --- |
| A | 400 | 150 | ? |
| B | −100 | ? | 200 |
| C | 0 | ? | −180 |
| D | 90 | ? | 0 | (7 marks)

<details><summary>Solution</summary>

Use $\Delta U = Q - W$, so $W = Q - \Delta U$ (1 mark).

- **A:** $400 - 150 = \mathbf{250}$ **J** (1 mark).
- **B:** $-100 - 200 = \mathbf{-300}$ **J**: work is done on the gas (1 mark).
- **C:** $0 + 180 = \mathbf{180}$ **J** (1 mark). No heat flows: **adiabatic** (1 mark).
- **D:** $90 - 0 = \mathbf{90}$ **J** (1 mark). The temperature stays: **isothermal** (1 mark).

**Revise:** [[physics/08-the-laws-of-thermodynamics-a-first-look|The Laws of Thermodynamics 1]].

</details>

### (b) The cable of a lift
<!-- q: open id="21316cee" marks="8" -->

A steel cable is 50 m long, with an area of $5.0 \times 10^{-4}$ m² and $E = 2.0 \times 10^{11}$ Pa. It carries a lift of 20 000 N. (i) Find the stress. (ii) Find the extension in mm. (iii) Find the energy stored in the cable. (iv) The stress may not pass $1.0 \times 10^8$ Pa. Find the largest load. (8 marks)

<details><summary>Solution</summary>

**(i)**

$$\begin{aligned}
\sigma &= \frac FA &&\text{put the values in} \\
&= \frac{20\,000}{5.0 \times 10^{-4}} &&\text{divide} \\
&= \mathbf{4.0 \times 10^7 \text{ Pa}}
\end{aligned}$$

This earns (2 marks).

**(ii)**

$$\begin{aligned}
e &= \frac{\sigma L}{E} &&\text{put the values in} \\
&= \frac{4.0 \times 10^7 \times 50}{2.0 \times 10^{11}} &&\text{work it out} \\
&= 0.010 \text{ m} &&\text{times 1000} \\
&= \mathbf{10 \text{ mm}}
\end{aligned}$$

This earns (2 marks).

**(iii)**

$$\begin{aligned}
W &= \frac12Fe &&\text{put the values in} \\
&= \frac12 \times 20\,000 \times 0.010 &&\text{multiply} \\
&= \mathbf{100 \text{ J}}
\end{aligned}$$

This earns (2 marks).

**(iv)** $F = \sigma A = 1.0 \times 10^8 \times 5.0 \times 10^{-4} = \mathbf{50\,000}$ **N** (2 marks).

**Revise:** [[physics/29-elasticity|Elasticity]].

</details>

## Question 6

### (a) A jet from a tank
<!-- q: open id="ea814bb4" marks="8" -->

A tank stands on the ground. A small hole in its side is 1.225 m above the ground, and the water surface is 1.225 m above the hole. (i) State Torricelli's theorem. (ii) Find the speed of the jet as it leaves. (iii) How long does the water take to reach the ground? (iv) How far from the tank does it land? (8 marks)

![A tank with a hole halfway up, and a jet that lands on the ground.](../../physics/images/p121-3-jet.svg)

<details><summary>Solution</summary>

**(i)** A liquid leaves a small hole as fast as if it had **fallen freely from the surface**: $v = \sqrt{2gh}$ (2 marks).

**(ii)**

$$\begin{aligned}
v &= \sqrt{2gh} &&\text{put the values in} \\
&= \sqrt{2 \times 9.8 \times 1.225} &&\text{work it out} \\
&= \mathbf{4.9 \text{ m/s}}
\end{aligned}$$

This earns (2 marks).

**(iii)** It leaves level, so it falls from rest: $s = \frac12gt^2$.

$$\begin{aligned}
t &= \sqrt{\frac{2s}{g}} &&\text{put the values in} \\
&= \sqrt{\frac{2 \times 1.225}{9.8}} &&\text{work it out} \\
&= \mathbf{0.50 \text{ s}}
\end{aligned}$$

This earns (2 marks).

**(iv)** $4.9 \times 0.50 = \mathbf{2.45}$ **m** (2 marks).

**Revise:** [[physics/11-bernoulli-s-equation|Bernoulli's Equation]].

</details>

### (b) A liquid that half wets the glass
<!-- q: open id="3699692b" marks="7" -->

(i) What is the contact angle? What does it say when it is below 90°? (ii) A liquid has $\gamma = 0.050$ N/m, a density of 800 kg/m³ and a contact angle of 60°. How high does it rise in a tube with a radius of 0.25 mm? (iii) Name two ways to make the surface tension of water smaller. (7 marks)

<details><summary>Solution</summary>

**(i)** The angle between the wall and the surface of the liquid, measured **inside the liquid** (1 mark). Below 90° the liquid **wets** the wall and rises (1 mark).

**(ii)**

$$\begin{aligned}
h &= \frac{2\gamma\cos\theta}{\rho gr} &&\text{put the values in} \\
&= \frac{2 \times 0.050 \times 0.50}{800 \times 9.8 \times 0.25 \times 10^{-3}} &&\text{work it out} \\
&= \mathbf{0.026 \text{ m}}
\end{aligned}$$

This earns (3 marks): 2.6 cm.

**(iii)** **Heat** it, or add **soap** (2 marks).

**Revise:** [[physics/12-surface-tension-and-capillarity|Surface Tension and Capillarity]].

</details>

## About this mock exam

We hold no past paper for PHS 121, so this paper is our own, and the format (2 hours, any 4 of 6 questions, 15 marks each) is assumed. Every number is checked, and every picture drawn, by `scripts/diagrams/physics_102_mocks.py`.
