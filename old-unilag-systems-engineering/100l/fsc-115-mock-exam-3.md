---
id: 1220d85e-d26a-4ca8-941f-47d6445cda4f
kind: exam
minutes: 120
choose: 4
---

# FSC 115 Mock Exam 3

This mock covers all of FSC 115: space, time, units and dimensions; vectors and the calculus of vectors; motion in a line, along a curve and seen from a moving body; Newton's laws and the equations of motion; energy, momentum and collisions; systems of particles and the centre of mass; torque, angular momentum and moments of inertia; gyroscopes; and gravitation, orbits and escape velocity. Sit it closed book, on paper, in one go. You need a simple calculator. Take $g = 10$ m/s² and $G = 6.67 \times 10^{-11}$ N m²/kg², unless a question says otherwise.

**Instructions:** answer **any four questions out of six**. Each question carries 15 marks, so the paper is out of 60 marks. Time allowed: **2 hours**, about 30 minutes a question. Show all your working, because most of the marks are for the steps. The app counts your best four questions. The worked answers open after you hand in; mark yourself honestly against them.

## Question 1

### (a) Which way does it turn?
<!-- q: open id="2084f1bc" marks="7" -->

A force $\mathbf F = (3, 4, 0)$ N acts at the point $\mathbf r = (2, 1, 0)$ m of a body that can turn about the origin. (i) Find its torque. (ii) Which way does the body turn? (iii) A star shrinks to half its radius with no loss of mass. Its moment of inertia goes as $R^2$. What happens to its angular velocity? Explain. (7 marks)

<details><summary>Solution</summary>

**(i)** Only the $z$ part is left:

$$\begin{aligned}
\tau_z &= xF_y - yF_x &&\text{put the values in} \\
&= 2 \times 4 - 1 \times 3 &&\text{multiply, and subtract} \\
&= \mathbf{5 \text{ N m}}
\end{aligned}$$

This earns (3 marks).

**(ii)** It is plus, so the body turns **anticlockwise** (1 mark).

**(iii)** No outside torque acts, so $I\omega$ stays the same (1 mark). $I$ becomes a quarter (1 mark), so $\omega$ becomes $\mathbf{4}$ **times** as big (1 mark).

**Revise:** [[rigid-body-dynamics/10-angular-velocity-and-angular-momentum|Angular Velocity and Angular Momentum]].

</details>

### (b) A disc on a nail
<!-- q: open id="88112ddf" marks="8" -->

A 4 kg disc has a radius of 0.2 m. Find its moment of inertia about (i) its axle, (ii) an axis through its rim, parallel to the axle, (iii) a diameter. (iv) Which theorem did you use in (iii), and when may it be used? (8 marks)

<details><summary>Solution</summary>

**(i)** $\frac12mR^2 = \frac12 \times 4 \times 0.04 = \mathbf{0.08 \text{ kg m}^2}$ (2 marks).

**(ii)**

$$\begin{aligned}
I &= I_G + md^2 &&\text{put d = R in} \\
&= 0.08 + 4 \times 0.04 &&\text{multiply, and add} \\
&= \mathbf{0.24 \text{ kg m}^2}
\end{aligned}$$

This earns (2 marks).

**(iii)** $I_x + I_y = I_z$ and $I_x = I_y$, so $I_x = \dfrac{0.08}{2} = \mathbf{0.04 \text{ kg m}^2}$ (2 marks).

**(iv)** The **perpendicular axis theorem** (1 mark), for thin **flat** bodies only (1 mark).

![A disc hung from a nail at its rim.](../../rigid-body-dynamics/images/moi-ex4.svg)

**Revise:** [[rigid-body-dynamics/08-moments-and-products-of-inertia|Moments and Products of Inertia]].

</details>

## Question 2

### (a) Small and square
<!-- q: open id="3933287b" marks="7" -->

(i) A hair is 80 µm thick. Write this in metres. (ii) Change 250 cm² into m². (iii) Show that energy and torque have the same dimensions. Are they the same quantity? (7 marks)

<details><summary>Solution</summary>

**(i)** $80 \times 10^{-6} = \mathbf{8 \times 10^{-5} \text{ m}}$ (1 mark).

**(ii)** 1 m² is $10^4$ cm², so it is $\dfrac{250}{10^4} = \mathbf{0.025 \text{ m}^2}$ (2 marks).

**(iii)** Both are a force times a distance: $\text{MLT}^{-2} \times \text{L} = \mathbf{ML^2T^{-2}}$ (2 marks). **No** (1 mark): in a torque the distance is **across** the force, and in work it is **along** it (1 mark).

**Revise:** [[physics/01-units-and-dimensions|Units and Dimensions]].

</details>

### (b) The speed of sound
<!-- q: open id="f0ecbbad" marks="8" -->

(i) The speed $v$ of sound in a gas depends on its pressure $p$ and its density $\rho$. Find a formula. (ii) Can the method tell you the number in front? What can? (8 marks)

<details><summary>Solution</summary>

**(i)** Let $v = kp^a\rho^b$ (1 mark).

$$\begin{aligned}
\text{LT}^{-1} &= (\text{ML}^{-1}\text{T}^{-2})^a(\text{ML}^{-3})^b &&\text{collect the powers of each letter} \\
&= \text{M}^{a+b}\ \text{L}^{-a-3b}\ \text{T}^{-2a}
\end{aligned}$$

This earns (2 marks). T: $a = \frac12$ (1 mark). M: $b = -\frac12$ (1 mark). Check with L: $-\frac12 + \frac32 = 1$, which agrees.

So $\boldsymbol{v = k\sqrt{\dfrac p\rho}}$ (1 mark).

**(ii)** **No**, pure numbers have no dimensions (1 mark). An **experiment** or a full theory gives $k$ (1 mark).

**Revise:** [[physics/02-dimensional-analysis|Dimensional Analysis]].

</details>

## Question 3

### (a) Three parts of a ride
<!-- q: open id="c5a36fb6" marks="8" -->

A cyclist starts from rest and speeds up at 2 m/s² for 5 s, keeps a steady speed for 20 s, and then slows evenly to rest in 4 s. (i) Sketch the velocity-time graph. (ii) Find the total distance. (iii) Find the average speed. (8 marks)

<details><summary>Solution</summary>

**(i)** The top speed is $2 \times 5 = \mathbf{10 \text{ m/s}}$ (1 mark). A line up, a flat line and a line down (2 marks).

![A velocity-time graph: up to 10 m/s in 5 s, flat for 20 s, down to zero in 4 s.](../../rigid-body-dynamics/images/phy-f3-ride.svg)

**(ii)** The distance is the area under the graph:

$$\begin{aligned}
s &= \frac12(5)(10) + 20(10) + \frac12(4)(10) &&\text{work out each part} \\
&= 25 + 200 + 20 &&\text{add} \\
&= \mathbf{245 \text{ m}}
\end{aligned}$$

This earns (3 marks).

**(iii)** $\dfrac{245}{29} = \mathbf{8.45 \text{ m/s}}$ (2 marks).

**Revise:** [[rigid-body-dynamics/01-kinematics-of-a-particle/01-kinematics-of-a-particle-1|Kinematics of a Particle 1]].

</details>

### (b) Off the cliff
<!-- q: open id="730bbf3e" marks="7" -->

A stone is thrown level from a cliff 45 m high, at 20 m/s. Find (i) the time to reach the sea, (ii) how far out it lands, (iii) its speed as it hits the water. (7 marks)

<details><summary>Solution</summary>

**(i)** Downwards it starts from rest:

$$\begin{aligned}
h &= \frac12gt^2 &&\text{make t the subject} \\
t &= \sqrt{\frac{2h}{g}} &&\text{put the values in} \\
&= \sqrt{\frac{90}{10}} &&\text{take the root} \\
&= \mathbf{3 \text{ s}}
\end{aligned}$$

This earns (3 marks).

**(ii)** $20 \times 3 = \mathbf{60 \text{ m}}$ (1 mark).

**(iii)** Down: $10 \times 3 = 30$ m/s (1 mark).

$$\begin{aligned}
v &= \sqrt{20^2 + 30^2} &&\text{add, and take the root} \\
&= \mathbf{36.1 \text{ m/s}}
\end{aligned}$$

This earns (2 marks).

**Revise:** [[rigid-body-dynamics/01-kinematics-of-a-particle/02-kinematics-of-a-particle-2|Kinematics of a Particle 2]].

</details>

## Question 4

### (a) Push the pair
<!-- q: open id="7f2b26a7" marks="7" -->

Blocks of 2 kg and 4 kg touch on a smooth level floor. A force of 18 N pushes the 2 kg block towards the 4 kg one. Find (i) the acceleration, (ii) the force between the blocks. (iii) Which of Newton's laws says that each block feels the same force there? (iv) The push now comes from the other side, on the 4 kg block. What is the force between them? (7 marks)

<details><summary>Solution</summary>

**(i)** $a = \dfrac{F}{m_1 + m_2} = \dfrac{18}{6} = \mathbf{3 \text{ m/s}^2}$ (2 marks).

**(ii)** It alone pushes the 4 kg block: $4 \times 3 = \mathbf{12 \text{ N}}$ (2 marks).

**(iii)** The **third** law (1 mark).

**(iv)** Now it alone pushes the 2 kg block: $2 \times 3 = \mathbf{6 \text{ N}}$ (2 marks).

![A push of 18 N on a 2 kg block that touches a 4 kg block.](../../rigid-body-dynamics/images/phy-f3-pair.svg)

**Revise:** [[statics/01-forces-and-newtons-laws|Forces and Newton's Laws]] and [[rigid-body-dynamics/02-kinetics-of-a-particle/01-kinetics-of-a-particle-1|Kinetics of a Particle 1]].

</details>

### (b) Over the hump
<!-- q: open id="0fc41114" marks="8" -->

An 800 kg car goes over the top of a round hump of radius 40 m. (i) Find the push of the road at 10 m/s. (ii) At what speed does the car just leave the road? (iii) How do the passengers feel at that speed? Why? (8 marks)

<details><summary>Solution</summary>

**(i)** At the top the centre is **below** the car (1 mark).

$$\begin{aligned}
mg - N &= \frac{mv^2}{r} &&\text{make N the subject} \\
N &= mg - \frac{mv^2}{r} &&\text{put the values in} \\
&= 8000 - \frac{800 \times 100}{40} &&\text{work it out} \\
&= \mathbf{6000 \text{ N}}
\end{aligned}$$

This earns (3 marks).

**(ii)** The road stops pushing, so $N = 0$ (1 mark):

$$\begin{aligned}
v &= \sqrt{gr} &&\text{put the values in} \\
&= \sqrt{400} &&\text{take the root} \\
&= \mathbf{20 \text{ m/s}}
\end{aligned}$$

This earns (1 mark).

**(iii)** **Weightless** (1 mark): the seat no longer pushes them (1 mark).

**Revise:** [[rigid-body-dynamics/02-kinetics-of-a-particle/02-kinetics-of-a-particle-2|Kinetics of a Particle 2]].

</details>

## Question 5

### (a) What the engine gives
<!-- q: open id="3dc3f94b" marks="8" -->

A 1000 kg car meets a steady resistance of 500 N. (i) What power keeps it at 20 m/s on a level road? (ii) What power does it need, at 20 m/s, to speed up at 0.8 m/s²? (iii) The engine is cut and the brakes make the total force against it 5000 N. How far does it go? (8 marks)

<details><summary>Solution</summary>

**(i)** $P = Fv = 500 \times 20 = \mathbf{10 \text{ kW}}$ (2 marks).

**(ii)** The engine must beat the resistance and give $ma = 800$ N as well, 1300 N in all (2 marks). $P = 1300 \times 20 = \mathbf{26 \text{ kW}}$ (1 mark).

**(iii)**

$$\begin{aligned}
Fd &= \frac12mv^2 &&\text{make d the subject} \\
d &= \frac{mv^2}{2F} &&\text{put the values in} \\
&= \frac{1000 \times 400}{10\,000} &&\text{divide} \\
&= \mathbf{40 \text{ m}}
\end{aligned}$$

This earns (3 marks).

**Revise:** [[rigid-body-dynamics/03-energy-and-momentum-methods/01-energy-and-momentum-methods-1|Energy and Momentum Methods 1]].

</details>

### (b) A firework
<!-- q: open id="94d15d3b" marks="7" -->

A 10 kg firework moves level at 30 m/s and bursts into two. A 4 kg piece goes on at 60 m/s along the same line. Find (i) the velocity of the other piece, (ii) the velocity of the centre of mass after the burst, (iii) the energy that the powder gave. (7 marks)

<details><summary>Solution</summary>

**(i)**

$$\begin{aligned}
10 \times 30 &= 4 \times 60 + 6v &&\text{subtract 240} \\
60 &= 6v &&\text{divide} \\
v &= \mathbf{10 \text{ m/s}}
\end{aligned}$$

This earns (3 marks), forwards.

**(ii)** Still $\mathbf{30 \text{ m/s}}$: the burst is an inside force (1 mark).

**(iii)** Before: $\frac12 \times 10 \times 900 = 4500$ J (1 mark). After: $\frac12 \times 4 \times 3600 + \frac12 \times 6 \times 100 = 7500$ J (1 mark). The powder gave $\mathbf{3000 \text{ J}}$ (1 mark).

**Revise:** [[rigid-body-dynamics/03-energy-and-momentum-methods/02-energy-and-momentum-methods-2|Energy and Momentum Methods 2]] and [[rigid-body-dynamics/11-systems-of-particles-and-rigid-bodies|Systems of Particles and Rigid Bodies]].

</details>

## Question 6

### (a) From acceleration to place
<!-- q: open id="026e54ef" marks="8" -->

(i) $\mathbf p = (2, 3)$ and $\mathbf q = (4, -1)$. Find $\mathbf p + \mathbf q$ and its length. (ii) A ball starts at the origin with velocity $(5, 12)$ m/s and has the acceleration $(0, -10)$ m/s². Find its velocity and its place after 2 s. (8 marks)

<details><summary>Solution</summary>

**(i)** $\mathbf p + \mathbf q = \mathbf{(6, 2)}$ (1 mark). Its length is $\sqrt{36 + 4} = \mathbf{6.32}$ (1 mark).

**(ii)** Integrate each part, and add the starting value:

$$\begin{aligned}
\mathbf v &= (5,\ 12 - 10t) &&\text{put t = 2 in} \\
&= \mathbf{(5, -8) \text{ m/s}}
\end{aligned}$$

This earns (3 marks).

$$\begin{aligned}
\mathbf r &= (5t,\ 12t - 5t^2) &&\text{put t = 2 in} \\
&= \mathbf{(10, 4) \text{ m}}
\end{aligned}$$

This earns (3 marks).

**Revise:** [[mathematics/04-linear-algebra/02-vectors/01-vectors-1|Vectors 1]] and [[mathematics/06-calculus/07-vector-calculus/01-vector-functions|Vector Functions]].

</details>

### (b) An asteroid and a top
<!-- q: open id="369afee2" marks="7" -->

(i) An asteroid's average distance from the Sun is 4 times the Earth's. How long is its year? (ii) Its path is an ellipse. Where on it does it move fastest, and why? (iii) A top precesses at 2 rad/s when it spins at 300 rad/s. How fast does it precess at 150 rad/s? (7 marks)

<details><summary>Solution</summary>

**(i)** $T^2 = 4^3 = 64$, so $T = \mathbf{8}$ **years** (2 marks).

**(ii)** **Nearest to the Sun** (1 mark). The Sun's pull has no torque about the Sun, so the angular momentum stays the same, and a smaller distance needs a bigger speed (2 marks).

**(iii)** $\Omega = \dfrac{mgr}{I\omega}$, so half the spin gives **twice** the precession: $\mathbf{4 \text{ rad/s}}$ (2 marks).

**Revise:** [[rigid-body-dynamics/23-gravitation-and-orbits|Gravitation and Orbits]] and [[rigid-body-dynamics/15-spinning-tops-and-gyrostats|Spinning Tops and Gyrostats]].

</details>

## About this mock exam

We hold no past paper for FSC 115, so this paper is our own, and the format (2 hours, any 4 of 6 questions, 15 marks each) is assumed. Every number is checked, and every picture drawn, by `scripts/diagrams/physics_101_mocks.py`.
