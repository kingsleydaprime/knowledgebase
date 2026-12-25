---
id: eda32b5a-e75b-4de2-975a-02938655c069
kind: exam
minutes: 120
choose: 4
---

# PHY 102 Mock Exam 2

This mock covers all of PHY 102: heat, temperature and its scales; the gas laws; the kinetic theory; thermal conductivity; the zeroth, first and second laws of thermodynamics, with heat engines and entropy; elasticity; pressure, buoyancy and Archimedes' principle; Bernoulli's equation; surface tension; and viscosity. Sit it closed book, on paper, in one go. You need a ruler and a scientific calculator.

**Instructions:** answer **any four questions out of six**. Each question carries 15 marks, so the paper is out of 60 marks. Time allowed: **2 hours**, about 30 minutes a question. Write the formula first, then your working. The app counts your best four questions. The worked answers open after you hand in; mark yourself honestly against them.

**Use these values:** $g = 9.8$ m/s², 0 °C = 273 K, $R = 8.31$ J/mol K, Boltzmann's constant $k = 1.38 \times 10^{-23}$ J/K, pressure of the air $1.01 \times 10^5$ Pa. For water: density 1000 kg/m³, $c = 4200$ J/kg K, $L_f = 336\,000$ J/kg, $L_v = 2\,260\,000$ J/kg, $\gamma = 0.072$ N/m, $\eta = 1.0 \times 10^{-3}$ Pa s.

## Question 1

### (a) From one molecule to the pressure
<!-- q: open id="750ad3bc" marks="8" -->

(i) Show that the pressure of a gas is $p = \frac13\rho\,\overline{c^2}$, starting from one molecule in a box of side $L$. (ii) A gas at $1.0 \times 10^5$ Pa has an rms speed of 500 m/s. Find its density. (8 marks)

<details><summary>Solution</summary>

**(i)** One molecule of mass $m$ moves at $u$ towards a wall. Its momentum changes by $2mu$ at each hit (1 mark), and it comes back after a time $\frac{2L}{u}$ (1 mark).

$$\begin{aligned}
F &= \frac{2mu}{2L/u} &&\text{simplify} \\
&= \frac{mu^2}{L}
\end{aligned}$$

This earns (1 mark). For $N$ molecules, on an area $L^2$:

$$\begin{aligned}
p &= \frac{Nm\,\overline{u^2}}{L^3} &&\text{motion is shared by three directions, so put a third of the mean square speed in} \\
&= \frac13\,\frac{Nm}{V}\,\overline{c^2} &&\text{Nm/V is the density} \\
&= \mathbf{\frac13\,\rho\,\overline{c^2}}
\end{aligned}$$

This earns (2 marks).

**(ii)**

$$\begin{aligned}
\rho &= \frac{3p}{c_{\text{rms}}^2} &&\text{put the values in} \\
&= \frac{3 \times 1.0 \times 10^5}{500^2} &&\text{work it out} \\
&= \mathbf{1.2 \text{ kg/m}^3}
\end{aligned}$$

This earns (3 marks).

**Revise:** [[physics/06-the-kinetic-theory-of-gases|The Kinetic Theory of Gases]].

</details>

### (b) An electric kettle
<!-- q: open id="45ff741b" marks="7" -->

A kettle of 2000 W holds 0.80 kg of water at 25 °C. Leave out all losses. (i) How long does it take to reach 100 °C? (ii) It stays on for 113 s more. How much water boils away? (iii) Why doesn't the temperature rise in that time? (7 marks)

<details><summary>Solution</summary>

**(i)**

$$\begin{aligned}
Q &= mc\,\Delta\theta &&\text{put the values in} \\
&= 0.80 \times 4200 \times 75 &&\text{multiply} \\
&= \mathbf{252\,000 \text{ J}}
\end{aligned}$$

This earns (2 marks). The time is $\frac{252\,000}{2000} = \mathbf{126}$ **s** (1 mark).

**(ii)** The heat is $2000 \times 113 = 226\,000$ J (1 mark).

$$\begin{aligned}
m &= \frac{Q}{L_v} &&\text{put the values in} \\
&= \frac{226\,000}{2\,260\,000} &&\text{divide} \\
&= \mathbf{0.10 \text{ kg}}
\end{aligned}$$

This earns (2 marks).

**(iii)** The heat pulls the molecules **apart**. It is latent heat, and it doesn't make them faster (1 mark).

**Revise:** [[physics/04-heat-and-temperature|Heat and Temperature]].

</details>

## Question 2

### (a) A fridge in a small kitchen
<!-- q: open id="9661f5a9" marks="7" -->

A fridge has a coefficient of performance of 2.5, and takes 500 J from its food each second. (i) Find the power it uses. (ii) Find the heat it gives to the kitchen each second. (iii) Somebody leaves its door open to cool the kitchen. Explain what happens. (iv) What is entropy? (7 marks)

<details><summary>Solution</summary>

**(i)**

$$\begin{aligned}
W &= \frac{Q_c}{\text{COP}} &&\text{put the values in} \\
&= \frac{500}{2.5} &&\text{divide} \\
&= \mathbf{200 \text{ W}}
\end{aligned}$$

This earns (2 marks).

**(ii)** $Q_h = Q_c + W = 500 + 200 = \mathbf{700}$ **W** (2 marks).

**(iii)** The kitchen gets **warmer** (1 mark), because the back gives out more heat than the front takes in (1 mark).

**(iv)** A measure of how **spread out** the energy of a system is, or of its **disorder** (1 mark).

**Revise:** [[physics/28-heat-engines-and-entropy|The Laws of Thermodynamics 2]].

</details>

### (b) Two bars, one joint
<!-- q: open id="629b060d" marks="8" -->

An aluminium bar ($k = 200$ W/m K) and a steel bar ($k = 50$ W/m K) are joined end to end. Each is 0.25 m long with an area of $1.0 \times 10^{-3}$ m², and both are lagged. The free end of the aluminium is at 120 °C and that of the steel is at 20 °C. (i) What does "lagged" mean, and why does it matter? (ii) Find the temperature of the joint. (iii) Find the heat that flows each second. (8 marks)

![Two lagged bars joined end to end, at 120 °C and 20 °C.](../../physics/images/p102-2-bars.svg)

<details><summary>Solution</summary>

**(i)** The sides are **wrapped** in an insulator (1 mark), so no heat leaves on the way, and the same heat passes through every cross-section (1 mark).

**(ii)** The heat per second is the same in both, and $A$ and $L$ cancel:

$$\begin{aligned}
200(120 - \theta) &= 50(\theta - 20) &&\text{divide both sides by 50} \\
4(120 - \theta) &= \theta - 20 &&\text{open the bracket, and collect θ} \\
500 &= 5\theta &&\text{divide both sides by 5} \\
\theta &= \mathbf{100 °C}
\end{aligned}$$

This earns (3 marks).

**(iii)**

$$\begin{aligned}
\frac Qt &= \frac{kA\,\Delta\theta}{L} &&\text{put the aluminium in} \\
&= \frac{200 \times 1.0 \times 10^{-3} \times 20}{0.25} &&\text{work it out} \\
&= \mathbf{16 \text{ W}}
\end{aligned}$$

This earns (3 marks).

**Revise:** [[physics/07-thermal-conductivity|Thermal Conductivity]].

</details>

## Question 3

### (a) Oxygen for one night
<!-- q: open id="fcab47a8" marks="8" -->

A hospital cylinder of 0.020 m³ holds oxygen at $3.0 \times 10^6$ Pa and 27 °C. In the morning its pressure is $1.2 \times 10^6$ Pa, at the same temperature. (i) What is an ideal gas? (ii) How many moles were there at first? (iii) What mass of oxygen was used? ($M = 0.032$ kg/mol.) (8 marks)

<details><summary>Solution</summary>

**(i)** A gas that obeys $pV = nRT$ **exactly** (1 mark).

**(ii)**

$$\begin{aligned}
n &= \frac{pV}{RT} &&\text{put the values in} \\
&= \frac{3.0 \times 10^6 \times 0.020}{8.31 \times 300} &&\text{work it out} \\
&= \mathbf{24.1 \text{ mol}}
\end{aligned}$$

This earns (3 marks).

**(iii)** Only the pressure changed, so use the drop in pressure:

$$\begin{aligned}
\Delta n &= \frac{\Delta p\,V}{RT} &&\text{put the values in} \\
&= \frac{1.8 \times 10^6 \times 0.020}{8.31 \times 300} &&\text{work it out} \\
&= \mathbf{14.4 \text{ mol}}
\end{aligned}$$

This earns (2 marks).

$$\begin{aligned}
m &= \Delta n \times M &&\text{put the values in} \\
&= 14.4 \times 0.032 &&\text{multiply} \\
&= \mathbf{0.46 \text{ kg}}
\end{aligned}$$

This earns (2 marks).

**Revise:** [[physics/05-the-gas-laws|The Gas Laws]].

</details>

### (b) Once round a rectangle
<!-- q: open id="4e9c30d5" marks="7" -->

(i) What do isothermal, adiabatic, isobaric and isochoric mean? (ii) A gas goes once round a rectangle on the $p$–$V$ graph, between 120 and 280 kPa and between 1.0 and 4.0 litres. Find the net work and the net heat. (7 marks)

![A rectangle on the p–V graph, from 1 to 4 litres and from 120 to 280 kPa.](../../physics/images/p102-2-loop.svg)

<details><summary>Solution</summary>

**(i)** Constant **temperature**; **no heat** in or out; constant **pressure**; constant **volume** (4 marks).

**(ii)** The net work is the area inside:

$$\begin{aligned}
W &= \text{height} \times \text{width} &&\text{put the values in, in Pa and m³} \\
&= 160 \times 10^3 \times 3.0 \times 10^{-3} &&\text{multiply} \\
&= \mathbf{480 \text{ J}}
\end{aligned}$$

This earns (2 marks). The gas is back where it started, so $\Delta U = 0$, and the net heat is also $\mathbf{480}$ **J** (1 mark).

**Revise:** [[physics/08-the-laws-of-thermodynamics-a-first-look|The Laws of Thermodynamics 1]].

</details>

## Question 4

### (a) A leaking tank and a flying roof
<!-- q: open id="c7d0d9d2" marks="8" -->

(i) Use Bernoulli's equation to show that water leaves a small hole at $v = \sqrt{2gh}$. (ii) A hole of 2.0 cm² is 1.6 m below the surface of the water. Find the speed of the jet, and the volume lost in each second. (iii) Why can a storm lift a roof? (8 marks)

<details><summary>Solution</summary>

**(i)** The surface and the hole both touch the air, so $p$ is the same (1 mark). The wide surface hardly moves, so $v_1 = 0$ (1 mark). What is left is $\rho gh = \frac12\rho v^2$, which gives $v = \sqrt{2gh}$ (1 mark).

**(ii)**

$$\begin{aligned}
v &= \sqrt{2gh} &&\text{put the values in} \\
&= \sqrt{2 \times 9.8 \times 1.6} &&\text{work it out} \\
&= \mathbf{5.6 \text{ m/s}}
\end{aligned}$$

$$\begin{aligned}
Q &= Av &&\text{put the values in, with 2.0 cm² = 2.0 × 10⁻⁴ m²} \\
&= 2.0 \times 10^{-4} \times 5.6 &&\text{multiply} \\
&= \mathbf{1.12 \times 10^{-3} \text{ m}^3\text{/s}}
\end{aligned}$$

This earns (3 marks).

**(iii)** The fast air above the roof has a **lower pressure** than the still air inside (1 mark). The air inside pushes the roof **up** (1 mark).

**Revise:** [[physics/11-bernoulli-s-equation|Bernoulli's Equation]].

</details>

### (b) A pad and a ball
<!-- q: open id="2e2f7d48" marks="7" -->

(i) What is the bulk modulus? Why is it so small for a gas? (ii) A rubber pad has a shear modulus of $2.0 \times 10^6$ Pa. Its top face has an area of 0.040 m², and it is 30 mm high. A sideways force of 4000 N acts along its top. How far does the top move? (7 marks)

<details><summary>Solution</summary>

**(i)** The ratio of the **extra pressure** on a body to the **fraction by which its volume shrinks** (2 marks). A gas is easy to squeeze: a small pressure gives a big change of volume (1 mark).

**(ii)**

$$\begin{aligned}
\text{shear stress} &= \frac FA &&\text{put the values in} \\
&= \frac{4000}{0.040} &&\text{divide} \\
&= \mathbf{1.0 \times 10^5 \text{ Pa}}
\end{aligned}$$

$$\begin{aligned}
\frac xh &= \frac{\text{shear stress}}{G} &&\text{put the values in} \\
&= \frac{1.0 \times 10^5}{2.0 \times 10^6} &&\text{divide} \\
&= \mathbf{0.050}
\end{aligned}$$

$$\begin{aligned}
x &= 0.050 \times h &&\text{put h in} \\
&= 0.050 \times 30 &&\text{multiply} \\
&= \mathbf{1.5 \text{ mm}}
\end{aligned}$$

This earns (4 marks).

**Revise:** [[physics/29-elasticity|Elasticity]].

</details>

## Question 5

### (a) A steel ball in oil
<!-- q: open id="01ce8553" marks="7" -->

(i) Name the three forces on a ball that falls through a liquid, with their directions. When does it reach its terminal velocity? (ii) A steel ball (7800 kg/m³) of radius 1.0 mm falls through oil (900 kg/m³) with $\eta = 0.50$ Pa s. Find its terminal velocity. (7 marks)

<details><summary>Solution</summary>

**(i)** Its **weight**, down; the **upthrust**, up; the **viscous drag**, up (2 marks). It reaches the terminal velocity when weight = upthrust + drag (1 mark).

**(ii)**

$$\begin{aligned}
v &= \frac{2r^2(\rho_s - \rho_f)g}{9\eta} &&\text{put the values in} \\
&= \frac{2 \times (1.0 \times 10^{-3})^2 \times 6900 \times 9.8}{9 \times 0.50} &&\text{work it out} \\
&= \mathbf{0.030 \text{ m/s}}
\end{aligned}$$

This earns (4 marks).

**Revise:** [[physics/30-viscosity|Viscosity]].

</details>

### (b) A raft of drums
<!-- q: open id="10f56b49" marks="8" -->

A raft has 10 closed drums. Each has a volume of 0.20 m³ and a mass of 15 kg. The deck has a mass of 250 kg. (i) State the law of flotation. (ii) Which fraction of the drums is under water when nobody is on it? (iii) What is the biggest load the raft can carry before the drums are fully under? (iv) What changes in the sea, whose water is denser? (8 marks)

<details><summary>Solution</summary>

**(i)** A floating body displaces **its own weight** of the fluid in which it floats (2 marks).

**(ii)** The mass is $10 \times 15 + 250 = 400$ kg (1 mark). It displaces 0.40 m³ out of 2.0 m³, so the fraction is $\mathbf{0.20}$ (2 marks).

**(iii)** Fully under, the drums displace 2000 kg of water. The load is $2000 - 400 = \mathbf{1600}$ **kg** (2 marks).

**(iv)** The same volume pushes up more, so the raft floats **higher** and can carry more (1 mark).

**Revise:** [[physics/10-buoyancy-and-archimedes-principle|Buoyancy and Archimedes' Principle]].

</details>

## Question 6

### (a) Pressure in the sea
<!-- q: open id="3c7e2702" marks="7" -->

(i) Show that the pressure of a liquid of depth $h$ is $\rho gh$. (ii) A diver is 30 m down in the sea (1025 kg/m³). Find the gauge pressure and the absolute pressure. (7 marks)

<details><summary>Solution</summary>

**(i)** A column of area $A$ and height $h$ has the mass $\rho Ah$, so its weight is $\rho Ahg$ (1 mark). Divide by $A$: $p = \rho gh$ (1 mark).

**(ii)**

$$\begin{aligned}
p &= \rho gh &&\text{put the values in} \\
&= 1025 \times 9.8 \times 30 &&\text{multiply} \\
&= \mathbf{3.01 \times 10^5 \text{ Pa}}
\end{aligned}$$

This earns (3 marks). The absolute pressure is $3.01 \times 10^5 + 1.01 \times 10^5 = \mathbf{4.02 \times 10^5}$ **Pa** (2 marks).

**Revise:** [[physics/09-pressure-and-hydrostatics|Pressure and Hydrostatics]].

</details>

### (b) Blowing bubbles
<!-- q: open id="31d68cef" marks="8" -->

(i) Show that the extra pressure inside a soap bubble of radius $r$ is $\frac{4\gamma}{r}$. (ii) A bubble has a radius of 1.5 cm, and $\gamma = 0.030$ N/m. Find its extra pressure. (iii) Find the work needed to blow it. (8 marks)

<details><summary>Solution</summary>

**(i)** Cut the bubble in half in your mind. The extra pressure pushes the halves apart with $\Delta p \times \pi r^2$ (1 mark). The film has **two** surfaces, and each pulls along the rim $2\pi r$, so the pull is $2 \times \gamma \times 2\pi r$ (1 mark). Set them equal, and divide by $\pi r^2$: $\Delta p = \frac{4\gamma}{r}$ (1 mark).

**(ii)**

$$\begin{aligned}
\Delta p &= \frac{4\gamma}{r} &&\text{put the values in} \\
&= \frac{4 \times 0.030}{0.015} &&\text{divide} \\
&= \mathbf{8.0 \text{ Pa}}
\end{aligned}$$

This earns (2 marks).

**(iii)**

$$\begin{aligned}
W &= \gamma \times 2 \times 4\pi r^2 &&\text{put the values in} \\
&= 0.030 \times 8\pi \times 0.015^2 &&\text{multiply} \\
&= \mathbf{1.70 \times 10^{-4} \text{ J}}
\end{aligned}$$

This earns (3 marks).

**Revise:** [[physics/12-surface-tension-and-capillarity|Surface Tension and Capillarity]].

</details>

## About this mock exam

We hold no past paper for PHY 102, so this paper is our own, and the format (2 hours, any 4 of 6 questions, 15 marks each) is assumed. Every number is checked, and every picture drawn, by `scripts/diagrams/physics_102_mocks.py`.
