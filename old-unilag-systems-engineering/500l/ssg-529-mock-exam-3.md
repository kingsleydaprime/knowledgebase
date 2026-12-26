---
id: 71546ad5-dc5c-4d4b-a574-9f60ff293155
kind: exam
minutes: 120
choose: 4
---

# SSG 529 Mock Exam 3

A string that draws, a character that walks and runs, and a clinic on a screen. This paper covers L-systems, layers of noise, blending, cloth and water, and showing a simulation honestly. Sit it closed book, on paper, in one go.

**Instructions:** answer **any four questions out of six**. Each question carries 15 marks, so the paper is out of 60 marks. Time allowed: **2 hours**, about 30 minutes a question. Take $g = 9.81$ m/s². Start every calculation with the formula, and give the unit. The app counts your best four questions. The worked answers open after you hand in; mark yourself honestly against them.

## Question 1

### (a) A string that grows
<!-- q: open id="6c7e8110" marks="6" -->

An L-system has the axiom `A` and the rules `A → ABA` and `B → BB`. Write generations 1 and 2, and count the letters in each. Then find the number of letters in generation 3 without writing it out. (6 marks)

<details><summary>Solution</summary>

Rewrite every letter at the same time.

- Generation 1: `ABA`, 3 letters (1 mark).
- Generation 2: `ABA` + `BB` + `ABA` = `ABABBABA`, 8 letters (2 marks).

Generation 2 has 4 As and 4 Bs (1 mark). Each A becomes 3 letters, and each B becomes 2.

**What we want:** $N_3 = ?$

$$\begin{aligned}
N_3 &= 3 \times \text{As} + 2 \times \text{Bs} &&\text{put the values in} \\
N_3 &= 3 \times 4 + 2 \times 4 &&\text{multiply 3 by 4} \\
N_3 &= 12 + 2 \times 4 &&\text{multiply} \\
N_3 &= 12 + 8 &&\text{add} \\
N_3 &= \mathbf{20}
\end{aligned}$$

This earns (2 marks).

**Revise:** [[computer-graphics/27-procedural-modelling|Procedural Modelling]].

</details>

### (b) Follow the turtle
<!-- q: sketch id="26d9275b" marks="5" -->

A turtle reads `F+F-F-F+F`. `F` means go forward one step, `+` means turn left by 90°, and `-` means turn right by 90°. It starts facing right. Draw its path. (5 marks)

<details><summary>Solution</summary>

![The path goes right, up, right, down and right. It is a flat line with a square bump in the middle](../../computer-graphics/images/ssg529-m3-koch.svg)

**What to check in your drawing:**

- Five steps, all the same length (2 marks).
- The order is right, up, right, down, right (2 marks).
- It ends at the same height as it started, 3 steps to the right (1 mark).

**Revise:** [[computer-graphics/27-procedural-modelling|Procedural Modelling]].

</details>

### (c) How many steps?
<!-- q: open id="5e51e22b" marks="4" -->

With the rule `F → F+F-F-F+F` and the axiom `F`, how many `F`s are there after 3 generations? What does this say about using many generations? (4 marks)

<details><summary>Solution</summary>

Each `F` becomes 5 `F`s (1 mark).

**What we want:** $N = ?$ for $n = 3$.

$$\begin{aligned}
N &= 5^n &&\text{put the values in} \\
N &= 5^3 &&\text{cube 5} \\
N &= \mathbf{125}
\end{aligned}$$

This earns (2 marks).

The count grows very fast, so a few generations are enough, and many would fill the memory (1 mark).

**Revise:** [[computer-graphics/27-procedural-modelling|Procedural Modelling]].

</details>

## Question 2

### (a) Three layers of noise
<!-- q: open id="3d7d36f7" marks="7" -->

At one point, three octaves of noise have the values 0.3, 0.7 and 0.9. Their amplitudes are 1, 0.5 and 0.25. Find the fractal (fBm) value. (7 marks)

<details><summary>Solution</summary>

**What we know:** $a = 1,\ 0.5,\ 0.25$ and $n = 0.3,\ 0.7,\ 0.9$. **What we want:** the top $S = ?$, the bottom $A = ?$, $f = ?$

$$\begin{aligned}
S &= a_1n_1 + a_2n_2 + a_3n_3 &&\text{put the values in} \\
S &= 1 \times 0.3 + 0.5 \times 0.7 + 0.25 \times 0.9 &&\text{multiply 1 by 0.3} \\
S &= 0.3 + 0.5 \times 0.7 + 0.25 \times 0.9 &&\text{multiply 0.5 by 0.7} \\
S &= 0.3 + 0.35 + 0.25 \times 0.9 &&\text{multiply 0.25 by 0.9} \\
S &= 0.3 + 0.35 + 0.225 &&\text{add 0.35} \\
S &= 0.65 + 0.225 &&\text{add} \\
S &= \mathbf{0.875}
\end{aligned}$$

This earns (3 marks).

$$\begin{aligned}
A &= a_1 + a_2 + a_3 &&\text{put the values in} \\
A &= 1 + 0.5 + 0.25 &&\text{add 0.5} \\
A &= 1.5 + 0.25 &&\text{add} \\
A &= \mathbf{1.75}
\end{aligned}$$

This earns (2 marks).

$$\begin{aligned}
f &= \dfrac{S}{A} &&\text{put the values in} \\
f &= \dfrac{0.875}{1.75} &&\text{divide} \\
f &= \mathbf{0.5}
\end{aligned}$$

This earns (2 marks).

**Revise:** [[computer-graphics/27-procedural-modelling|Procedural Modelling]].

</details>

### (b) Big hills, small stones
<!-- q: open id="5da1d9b0" marks="4" -->

What happens to the frequency and the amplitude from one octave to the next? What does the first octave decide, and what do the later ones add? (4 marks)

<details><summary>Solution</summary>

The frequency **doubles** (1 mark), and the amplitude **halves** (1 mark). The first octave decides where the hills and valleys are (1 mark). The later ones add small detail, such as rocks and bumps (1 mark).

**Revise:** [[computer-graphics/27-procedural-modelling|Procedural Modelling]].

</details>

### (c) Rule or artist?
<!-- q: open id="06c60813" marks="4" -->

A game needs (i) a forest of 10,000 trees, and (ii) the king's palace, where the story ends. Which one should a rule build, and which one should an artist build? Give a reason for each. (4 marks)

<details><summary>Solution</summary>

1. (i) **A rule** (1 mark). Nobody can place 10,000 trees by hand, and small random changes make each one look different (1 mark).
2. (ii) **An artist** (1 mark). It must look exactly as the story needs, and a rule can't choose that (1 mark).

**Revise:** [[computer-graphics/27-procedural-modelling|Procedural Modelling]].

</details>

## Question 3

### (a) A small state machine
<!-- q: sketch id="bb1c8f0c" marks="6" -->

A character can stand, walk, run and jump. Draw a state machine for it. It can jump only from walking or running, and it lands in a walk. (6 marks)

<details><summary>Solution</summary>

![Four states: stand, walk, run and jump. Arrows go both ways between stand and walk, and between walk and run. Walk and run go to jump, and jump goes back to walk](../../computer-graphics/images/ssg529-m3-states.svg)

**What to check in your drawing:**

- Four states (1 mark).
- Stand and walk are joined both ways, and so are walk and run (2 marks).
- Arrows go to jump from walk and from run only (2 marks).
- One arrow leaves jump, and it goes to walk (1 mark).

**Revise:** [[computer-graphics/34-animation-and-simulation|Animation and Simulation]].

</details>

### (b) Between a walk and a run
<!-- q: open id="0a443d4a" marks="5" -->

A walk clip fits 1.5 m/s, and a run clip fits 5 m/s. The character moves at 2.9 m/s. Find the weight of the run clip and of the walk clip. (5 marks)

<details><summary>Solution</summary>

The weight is how far 2.9 is along the way from 1.5 to 5.

**What we know:** $v_w = 1.5$, $v_r = 5$, $v = 2.9$ m/s. **What we want:** $w_r,\ w_w = ?$

$$\begin{aligned}
w_r &= \dfrac{v - v_w}{v_r - v_w} &&\text{put the values in} \\
w_r &= \dfrac{2.9 - 1.5}{5 - 1.5} &&\text{subtract on top} \\
w_r &= \frac{1.4}{5 - 1.5} &&\text{subtract below} \\
w_r &= \frac{1.4}{3.5} &&\text{divide} \\
w_r &= \mathbf{0.4}
\end{aligned}$$

This earns (3 marks).

$$\begin{aligned}
w_w &= 1 - w_r &&\text{put the values in} \\
w_w &= 1 - 0.4 &&\text{subtract} \\
w_w &= \mathbf{0.6}
\end{aligned}$$

This earns (2 marks).

**Revise:** [[computer-graphics/34-animation-and-simulation|Animation and Simulation]].

</details>

### (c) Film and game
<!-- q: open id="94ee5a6e" marks="4" -->

A film studio and a game studio both simulate cloth. How do their needs differ? Which one can accept a slightly wrong answer, and why? (4 marks)

<details><summary>Solution</summary>

A film can take **hours for one frame**, so it goes for accuracy (1 mark). A game must finish about **60 frames in every second** (1 mark). The **game** can accept a slightly wrong answer (1 mark), because players forgive small errors, but not a cloth that explodes or a game that stops (1 mark).

**Revise:** [[computer-graphics/34-animation-and-simulation|Animation and Simulation]].

</details>

## Question 4

### (a) Which method for which thing?
<!-- q: open id="ef205984" marks="6" -->

Choose a method for each, and say in a few words how it works: (i) a flag in a game, (ii) splashing water, (iii) sparks from a welder's torch. (6 marks)

<details><summary>Solution</summary>

1. (i) **Mass-spring** or **position-based dynamics** (1 mark): points joined by springs or fixed lengths (1 mark).
2. (ii) **SPH**, or a **grid** (1 mark): particles that push on their neighbours, or a fluid solved in fixed cells (1 mark).
3. (iii) A **particle system** (1 mark): many simple points, each with its own position, speed and lifetime (1 mark).

**Revise:** [[computer-graphics/34-animation-and-simulation|Animation and Simulation]].

</details>

### (b) One spring of the cloth
<!-- q: open id="30e07f1c" marks="5" -->

A cloth is made of points joined by springs. One spring has a stiffness of 200 N/m and a rest length of 0.10 m. It is stretched to 0.13 m. It pulls on a point of mass 0.05 kg. Use $F = k(L - L_0)$ to find the force. Then find the acceleration that this spring alone gives. (5 marks)

<details><summary>Solution</summary>

**What we know:** $k = 200$ N/m, $L_0 = 0.10$ m, $L = 0.13$ m, $m = 0.05$ kg. **What we want:** $F,\ a = ?$

$$\begin{aligned}
F &= k(L - L_0) &&\text{put the values in} \\
F &= 200 \times (0.13 - 0.10) &&\text{subtract in the bracket} \\
F &= 200 \times 0.03 &&\text{multiply} \\
F &= \mathbf{6 \text{ N}}
\end{aligned}$$

This earns (2 marks).

$$\begin{aligned}
a &= \dfrac{F}{m} &&\text{put the values in} \\
a &= \dfrac{6}{0.05} &&\text{divide} \\
a &= \mathbf{120 \text{ m/s²}}
\end{aligned}$$

This earns (2 marks).

That is about 12 times $g$. Stiff springs on light points need small time steps (1 mark).

**Revise:** [[computer-graphics/34-animation-and-simulation|Animation and Simulation]].

</details>

### (c) From the screen to a real robot
<!-- q: open id="e80e23f1" marks="4" -->

A robot learns to walk in a simulator, and then falls over in the real world. What is this problem called? Give one cause, and one way to reduce it. (4 marks)

<details><summary>Solution</summary>

It is the **sim-to-real gap** (1 mark). The simulator models contact and friction badly (1 mark). **Domain randomisation** helps (1 mark): change the masses, the friction and the delays at random during training, so that the robot learns to cope with all of them (1 mark).

**Revise:** [[computer-graphics/34-animation-and-simulation|Animation and Simulation]].

</details>

## Question 5

A clinic has one nurse. Patients arrive at 0, 3, 5 and 6 minutes, and the nurse spends 4 minutes with each.

### (a) The clinic at 7 minutes
<!-- q: sketch id="ab5042ce" marks="8" -->

Make a table of start, end and wait for the four patients. Then draw the frame at 7 minutes. (8 marks)

<details><summary>Solution</summary>

Start $= \max(\text{arrival, last patient's end})$, and end = start + 4 (1 mark).

| Patient | Arrives | Starts | Ends | Waits |
| --- | --- | --- | --- | --- |
| 1 | 0 | 0 | 4 | 0 |
| 2 | 3 | 4 | 8 | 1 |
| 3 | 5 | 8 | 12 | 3 |
| 4 | 6 | 12 | 16 | 6 |

Each row earns 1 (4 marks).

![The clinic at 7 minutes. Patient 2 is with the nurse, patients 3 and 4 wait in the queue, and patient 1 has gone](../../computer-graphics/images/ssg529-m3-clinic.svg)

**What to check in your drawing:**

- Patient 2 is with the nurse (1 mark).
- Patients 3 and 4 are waiting, with 3 in front (1 mark).
- Patient 1 has gone (1 mark).

**Revise:** [[systems-simulation/44-animating-simulation-models|Animating Simulation Models]], [[systems-simulation/46-proof-animation|Proof Animation]].

</details>

### (b) How bad does it get?
<!-- q: open id="714915a8" marks="4" -->

In the clinic, the nurse is with patient 1 from 0 to 4 minutes, patient 2 from 4 to 8, patient 3 from 8 to 12 and patient 4 from 12 to 16. They arrived at 0, 3, 5 and 6. What is the longest queue, not counting the patient with the nurse, and when is it there? What is the average wait? (4 marks)

<details><summary>Solution</summary>

The longest queue is **2** patients, 3 and 4 (1 mark), from 6 to 8 minutes (1 mark).

**What we know:** the waits are 0, 1, 3 and 6 minutes. **What we want:** $\bar{w} = ?$

$$\begin{aligned}
\bar{w} &= \dfrac{\text{sum of the waits}}{\text{number of patients}} &&\text{put the values in} \\
\bar{w} &= \dfrac{0 + 1 + 3 + 6}{4} &&\text{add 1 on top} \\
\bar{w} &= \frac{1 + 3 + 6}{4} &&\text{add 3 on top} \\
\bar{w} &= \frac{4 + 6}{4} &&\text{add on top} \\
\bar{w} &= \frac{10}{4} &&\text{divide} \\
\bar{w} &= \mathbf{2.5 \text{ minutes}}
\end{aligned}$$

This earns (2 marks).

**Revise:** [[systems-simulation/44-animating-simulation-models|Animating Simulation Models]].

</details>

### (c) Moving slowly to the nurse
<!-- q: open id="9a9fb362" marks="3" -->

A designer makes patient 2 walk slowly from the queue to the nurse between 3 and 4 minutes, because it looks nicer. The model starts the service at 4 minutes. What is wrong with this? (3 marks)

<details><summary>Solution</summary>

From 3 to 4 minutes the model says that patient 2 is **waiting** (1 mark). The picture shows places that the model never worked out (1 mark). Somebody who watches it will think that the wait is shorter than it is (1 mark).

**Revise:** [[systems-simulation/46-proof-animation|Proof Animation]], [[systems-simulation/44-animating-simulation-models|Animating Simulation Models]].

</details>

## Question 6

### (a) What drives the picture?
<!-- q: open id="e1b514e6" marks="5" -->

Describe how an event-driven animation such as Proof Animation works, in four steps from the model to the screen. Who does the calculating? (5 marks)

<details><summary>Solution</summary>

1. The model works out the **events** and their times (1 mark).
2. Each event changes the **state** of a thing, such as from waiting to being served (1 mark).
3. The state tells the **shape** which position to take (1 mark).
4. The **playback** shows the frames, fast or slowly (1 mark).

The **model** does all the calculating. The animation only shows it (1 mark).

**Revise:** [[systems-simulation/46-proof-animation|Proof Animation]].

</details>

### (b) Ten hours in five minutes
<!-- q: open id="df1c1eac" marks="6" -->

A simulated run of 600 minutes must be shown in 5 minutes. Find how many simulated minutes must pass in each second. Then find for how long a wait of 7 simulated minutes is on the screen. (6 marks)

<details><summary>Solution</summary>

First, change the 5 minutes to seconds.

**What we know:** $T = 600$ simulated minutes, and 5 minutes of real time. **What we want:** $w = ?$ in seconds, $\text{rate} = ?$, $d = ?$

$$\begin{aligned}
w &= \text{minutes} \times 60 &&\text{put the values in} \\
w &= 5 \times 60 &&\text{multiply} \\
w &= \mathbf{300 \text{ seconds}}
\end{aligned}$$

This earns (2 marks).

$$\begin{aligned}
\text{rate} &= \dfrac{T}{w} &&\text{put the values in} \\
\text{rate} &= \dfrac{600}{300} &&\text{divide} \\
\text{rate} &= \mathbf{2 \text{ simulated minutes per second}}
\end{aligned}$$

This earns (2 marks).

$$\begin{aligned}
d &= \dfrac{\text{wait}}{\text{rate}} &&\text{put the values in} \\
d &= \dfrac{7}{2} &&\text{divide} \\
d &= \mathbf{3.5 \text{ seconds}}
\end{aligned}$$

This earns (2 marks).

**Revise:** [[systems-simulation/45-animation-software|Animation Software]], [[systems-simulation/44-animating-simulation-models|Animating Simulation Models]].

</details>

### (c) An honest demonstration
<!-- q: open id="90da6e5b" marks="4" -->

You will show an animated model to a manager. Give four things that you should say or show, so that the animation doesn't mislead them. (4 marks)

<details><summary>Solution</summary>

Any four, 1 each (4 marks):

1. The playback rate, such as "2 simulated minutes in each second".
2. That this is **one** run, and another run would look different.
3. The averages and intervals from many runs.
4. How the model was checked against real data.
5. What the model leaves out.

**Revise:** [[systems-simulation/45-animation-software|Animation Software]], [[systems-simulation/44-animating-simulation-models|Animating Simulation Models]].

</details>

## About this mock exam

We hold no past paper for SSG 529, so this paper is our own, and the format (2 hours, any 4 of 6 questions, 15 marks each) is assumed. The three SSG 529 mocks together touch every topic on the course page. Every number is worked out, and every picture drawn, by `scripts/diagrams/ssg529_mocks.py`.
