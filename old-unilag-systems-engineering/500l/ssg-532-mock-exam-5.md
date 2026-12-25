---
id: 5d8b8bf4-27fd-445a-98a8-36998ad4e5e4
kind: exam
minutes: 120
choose: 4
---

# SSG 532 Mock Exam 5: The Calculation Topics

This is our own SSG 532 (Engineering Design and Prototyping) paper, in the format of the 2025/2026 exam. It covers the topics on the course outline that you can calculate. Sit it closed book, on paper, with a calculator, in one go.

**Instructions:** answer **any four of the six questions**. Each question carries 15 marks, so the paper is out of 60 marks. Time allowed: **2 hours**, about 30 minutes for each question. Credit is given for orderly presentation. The app counts your best four questions. Worked answers open after you submit; mark your answers against them honestly.

## Question 1

Six solar water pumps have been designed. A village wants a **low** cost and a **high** flow of water.

| Pump | Cost (₦100,000s) | Flow (litres per minute) |
| --- | --- | --- |
| A | 3 | 20 |
| B | 4 | 35 |
| C | 5 | 30 |
| D | 6 | 50 |
| E | 8 | 50 |
| F | 9 | 60 |

### (a) The Pareto front
<!-- q: open id="0c5cc9f5" marks="5" -->

Explain when one design dominates another, and find the pumps on the Pareto front. (5 marks)

<details><summary>Solution</summary>

**Domination (1 mark):** one design dominates another when it is at least as good on every goal, and better on at least one.

**Going down the list from the cheapest (3 marks),** a pump stays only if its flow is higher than every flow above it:

| Pump | Flow | Highest flow above it | Keep? |
| --- | --- | --- | --- |
| A | 20 | none yet | Yes |
| B | 35 | 20 | Yes |
| C | 30 | 35 | No, B is cheaper and gives more |
| D | 50 | 35 | Yes |
| E | 50 | 50 | No, D gives the same for less |
| F | 60 | 50 | Yes |

**The front (1 mark):** A, B, D and F.

**Revise:** [[engineering-design-and-prototyping/22-multi-objective-design-optimisation|Multi-Objective Design Optimisation]].

</details>

### (b) Drawing the front
<!-- q: sketch id="f13459ca" marks="4" -->

Plot the six pumps, with cost across and flow up. Mark the good corner, and draw the front. (4 marks)

<details><summary>Solution</summary>

![Six pumps plotted with cost across and flow up: A, B, D and F are joined as the front along the top left, with C below B and E to the right of D](../../engineering-design-and-prototyping/images/ssg532-m5-pareto.svg)

**What to check in your drawing:**

- Both axes labelled, with their units **(1 mark)**.
- The six points in the right places **(1 mark)**.
- The good corner at the **top left**: low cost and high flow **(1 mark)**.
- A line through A, B, D and F only **(1 mark)**.

**Revise:** [[engineering-design-and-prototyping/22-multi-objective-design-optimisation|Multi-Objective Design Optimisation]].

</details>

### (c) Choosing with weights
<!-- q: open id="5be2d9ce" marks="6" -->

The village can't spend more than ₦800,000. Its weights are 0.4 for cost and 0.6 for flow. Scale each goal from 0 (best) to 1 (worst) among the pumps left on the front, and choose one. (6 marks)

<details><summary>Solution</summary>

**The limit (1 mark):** F costs ₦900,000, so it is out. A, B and D are left. The best cost is 3 and the worst is 6. The best flow is 50 and the worst is 20.

**Scaling B (2 marks, 1 each).** A and D are at the ends, so they scale to 0 or 1.

$$\begin{aligned}
c &= \frac{\text{value} - \text{best}}{\text{worst} - \text{best}} &&\text{put the values in} \\
c &= \frac{4 - 3}{6 - 3} &&\text{subtract} \\
c &= \frac{1}{3} &&\text{divide} \\
c &= \mathbf{0.333}
\end{aligned}$$

$$\begin{aligned}
q &= \frac{\text{value} - \text{best}}{\text{worst} - \text{best}} &&\text{put the values in} \\
q &= \frac{35 - 50}{20 - 50} &&\text{subtract} \\
q &= \frac{-15}{-30} &&\text{divide} \\
q &= \mathbf{0.5}
\end{aligned}$$

**The totals (2 marks),** from $\text{Total} = (0.4 \times c) + (0.6 \times q)$:

| Pump | $c$ | $q$ | $0.4 \times c$ | $0.6 \times q$ | Total |
| --- | --- | --- | --- | --- | --- |
| A | 0 | 1 | 0 | 0.6 | **0.600** |
| B | 0.333 | 0.5 | 0.133 | 0.3 | **0.433** |
| D | 1 | 0 | 0.4 | 0 | **0.400** |

**The choice (1 mark):** pump D, because the lowest total wins when 0 is best.

**Revise:** [[engineering-design-and-prototyping/22-multi-objective-design-optimisation|Multi-Objective Design Optimisation]].

</details>

## Question 2

An aluminium plate, 100 mm by 70 mm and 6 mm thick, is cut on a CNC machine. The cutter is 8 mm wide and has 2 teeth. The cutting speed is 150 metres per minute, and each tooth bites off 0.04 mm.

### (a) Speed and feed
<!-- q: open id="ff1ce0b1" marks="5" -->

Calculate the spindle speed. Then round it to 6,000 rev/min and calculate the feed rate. Use $\pi = 3.1416$. (5 marks)

<details><summary>Solution</summary>

**The spindle speed (3 marks):** $V = 150$, $D = 8$, $N = ?$

$$\begin{aligned}
N &= \frac{1000 \times V}{\pi \times D} &&\text{put the values in} \\
N &= \frac{1000 \times 150}{3.1416 \times 8} &&\text{multiply} \\
N &= \frac{150000}{25.13} &&\text{divide} \\
N &= \mathbf{5969\ rev/min}
\end{aligned}$$

**The feed rate (2 marks):** $f = 0.04$, $z = 2$, $N = 6000$, $F = ?$

$$\begin{aligned}
F &= f \times z \times N &&\text{put the values in} \\
F &= 0.04 \times 2 \times 6000 &&\text{multiply} \\
F &= \mathbf{480\ mm/min}
\end{aligned}$$

**Revise:** [[engineering-design-and-prototyping/29-cam-programming|CAM Programming]].

</details>

### (b) The path and the time
<!-- q: open id="7c4a1ea1" marks="7" -->

The bottom left corner of the plate is X0 Y0. Draw the path of the cutter's centre round the outside, with its corners labelled. The cut goes 6.2 mm deep, in passes of at most 2 mm. Calculate the cutting time. (7 marks)

<details><summary>Solution</summary>

**The path (3 marks):** the cutter's radius is $8 \div 2 = 4$ mm, so every side moves out by 4 mm.

![The 100 by 70 mm plate with a dashed path 4 mm outside it, whose corners are X-4 Y-4, X-4 Y74, X104 Y74 and X104 Y-4](../../engineering-design-and-prototyping/images/ssg532-m5-path.svg)

**What to check in your drawing:** the path is outside the plate, and its corners are X-4 Y-4, X-4 Y74, X104 Y74 and X104 Y-4.

**The passes (1 mark):** $6.2 \div 2 = 3.1$, which rounds **up** to 4.

**The length of one pass (1 mark):** the path is 108 mm by 78 mm.

$$\begin{aligned}
L &= 2 \times (\text{length} + \text{width}) &&\text{put the values in} \\
L &= 2 \times (108 + 78) &&\text{add} \\
L &= 2 \times 186 &&\text{multiply} \\
L &= \mathbf{372\ mm}
\end{aligned}$$

**The time (2 marks):**

$$\begin{aligned}
T &= \frac{L \times \text{passes}}{F} &&\text{put the values in} \\
T &= \frac{372 \times 4}{480} &&\text{multiply} \\
T &= \frac{1488}{480} &&\text{divide} \\
T &= \mathbf{3.1\ minutes}
\end{aligned}$$

**Revise:** [[engineering-design-and-prototyping/29-cam-programming|CAM Programming]].

</details>

### (c) Reading G-code
<!-- q: open id="a0704580" marks="3" -->

Say what each line does: (i) `G0 X-4 Y-4`; (ii) `G1 Z-2 F100`; (iii) `G1 Y74 F480`. (3 marks)

<details><summary>Solution</summary>

**(3 marks, 1 each):**

- (i) Move fast through the air to the point X-4 Y-4, the starting corner.
- (ii) Go straight down to 2 mm below the top of the metal, slowly, at 100 mm per minute.
- (iii) Cut in a straight line up to Y74 at 480 mm per minute. X stays at −4 and Z stays at −2.

**Revise:** [[engineering-design-and-prototyping/29-cam-programming|CAM Programming]].

</details>

## Question 3

### (a) A lifting rod
<!-- q: open id="1d24a8f0" marks="5" -->

A steel rod carries a load of 8,000 N. Its cross-section is 100 mm², and the steel's yield strength is 240 MPa. Calculate the stress in the rod and its factor of safety. (5 marks)

<details><summary>Solution</summary>

**The stress (2 marks):**

$$\begin{aligned}
\text{stress} &= \frac{\text{force}}{\text{area}} &&\text{put the values in} \\
\text{stress} &= \frac{8000}{100} &&\text{divide} \\
\text{stress} &= \mathbf{80\ MPa}
\end{aligned}$$

**The factor of safety (2 marks):**

$$\begin{aligned}
\text{factor of safety} &= \frac{\text{yield strength}}{\text{stress}} &&\text{put the values in} \\
\text{factor of safety} &= \frac{240}{80} &&\text{divide} \\
\text{factor of safety} &= \mathbf{3}
\end{aligned}$$

**What it means (1 mark):** the rod could carry three times this load, 24,000 N, before it starts to stretch for good.

**Revise:** [[engineering-design-and-prototyping/25-factor-of-safety|Factor of Safety]].

</details>

### (b) Sizing a new rod
<!-- q: open id="b84985fc" marks="5" -->

A new rod of the same steel must carry 12,000 N with a factor of safety of 2.5. Find the smallest cross-section it can have. (5 marks)

<details><summary>Solution</summary>

**The allowable stress (2 marks):**

$$\begin{aligned}
\text{allowable stress} &= \frac{\text{yield strength}}{\text{factor of safety}} &&\text{put the values in} \\
\text{allowable stress} &= \frac{240}{2.5} &&\text{divide} \\
\text{allowable stress} &= \mathbf{96\ MPa}
\end{aligned}$$

**The area (3 marks):**

$$\begin{aligned}
\text{stress} &= \frac{\text{force}}{\text{area}} &&\text{multiply both sides by the area} \\
\text{stress} \times \text{area} &= \text{force} &&\text{divide both sides by the stress} \\
\text{area} &= \frac{\text{force}}{\text{stress}} &&\text{put the values in} \\
\text{area} &= \frac{12000}{96} &&\text{divide} \\
\text{area} &= \mathbf{125\ mm^2}
\end{aligned}$$

**Revise:** [[engineering-design-and-prototyping/25-factor-of-safety|Factor of Safety]].

</details>

### (c) Trusting a simulation
<!-- q: open id="d83bc6ab" marks="5" -->

A bracket is simulated with a finer and finer mesh. The highest stress comes out as 90, 104, 110 and 111 MPa. Can the last answer be trusted? What else would you check before relying on it? (5 marks)

<details><summary>Solution</summary>

**The mesh (2 marks):** the changes are 14, 6 and 1 MPa. They get smaller and smaller, so the answer is settling at about 111 MPa. This is called **mesh convergence**.

**What else to check (3 marks, 1 each for any three):**

1. The supports: is the bracket held in the model the way it is really held?
2. The loads: are their size and direction right, including shocks?
3. The material values: are they for the steel really being used?
4. A simple calculation by hand gives an answer of about the same size.
5. A real bracket is tested.

A settled mesh only means the sums are right. If the supports are wrong, it is a very exact wrong answer.

**Revise:** [[engineering-design-and-prototyping/20-cad-and-simulation|CAD and Simulation]].

</details>

## Question 4

A water system works only if its pump, controller and filter all work. For one year, their reliabilities are 0.90, 0.98 and 0.96.

![The three parts in a row: pump 0.90, controller 0.98 and filter 0.96; below it, the same row with two pumps side by side in place of one](../../engineering-design-and-prototyping/images/ssg532-m5-blocks.svg)

### (a) The system's reliability
<!-- q: open id="ade07d18" marks="3" -->

Calculate the reliability of the system with one pump. (3 marks)

<details><summary>Solution</summary>

All three must work, so they are in **series** and their reliabilities multiply **(1 mark)**.

**The calculation (2 marks):**

$$\begin{aligned}
R &= R_1 \times R_2 \times R_3 &&\text{put the values in} \\
R &= 0.90 \times 0.98 \times 0.96 &&\text{multiply the first two} \\
R &= 0.882 \times 0.96 &&\text{multiply} \\
R &= \mathbf{0.847}
\end{aligned}$$

**Revise:** [[engineering-design-and-prototyping/31-reliability|Reliability]].

</details>

### (b) Adding a spare pump
<!-- q: open id="a438690b" marks="5" -->

A second, identical pump is added, and either pump can do the job alone. Calculate the new reliability of the system, and comment on it. (5 marks)

<details><summary>Solution</summary>

**The two pumps in parallel (2 marks):**

$$\begin{aligned}
R_p &= 1 - (1 - R_1)(1 - R_1) &&\text{put the values in} \\
R_p &= 1 - (1 - 0.90)(1 - 0.90) &&\text{subtract inside the brackets} \\
R_p &= 1 - (0.10)(0.10) &&\text{multiply} \\
R_p &= 1 - 0.01 &&\text{subtract} \\
R_p &= \mathbf{0.99}
\end{aligned}$$

**The system (2 marks):**

$$\begin{aligned}
R &= R_p \times R_2 \times R_3 &&\text{put the values in} \\
R &= 0.99 \times 0.98 \times 0.96 &&\text{multiply the first two} \\
R &= 0.9702 \times 0.96 &&\text{multiply} \\
R &= \mathbf{0.931}
\end{aligned}$$

**The comment (1 mark):** the spare went to the weakest part, so the system gains a lot. The price is more cost, mass and space.

**Revise:** [[engineering-design-and-prototyping/31-reliability|Reliability]].

</details>

### (c) Running without a failure
<!-- q: open id="6b6d4c2f" marks="4" -->

The pump has a constant failure rate and a mean time between failures (MTBF) of 3,000 hours. Calculate the chance that it runs for 600 hours without failing. (4 marks)

<details><summary>Solution</summary>

$$\begin{aligned}
R(t) &= e^{-t/MTBF} &&\text{put the values in} \\
R(600) &= e^{-600/3000} &&\text{divide} \\
R(600) &= e^{-0.2} &&\text{use the } e^x \text{ key} \\
R(600) &= \mathbf{0.819}
\end{aligned}$$

**(3 marks for the working.)**

**In words (1 mark):** there is about an 82% chance that it runs for 600 hours without failing.

**Revise:** [[engineering-design-and-prototyping/31-reliability|Reliability]].

</details>

### (d) Availability
<!-- q: open id="b80608a9" marks="3" -->

Each repair takes 20 hours on average. Calculate the pump's availability, and say what it means. (3 marks)

<details><summary>Solution</summary>

**The calculation (2 marks):**

$$\begin{aligned}
A &= \frac{MTBF}{MTBF + MTTR} &&\text{put the values in} \\
A &= \frac{3000}{3000 + 20} &&\text{add} \\
A &= \frac{3000}{3020} &&\text{divide} \\
A &= \mathbf{0.993}
\end{aligned}$$

**The meaning (1 mark):** the pump is ready to work about 99.3% of the time.

**Revise:** [[engineering-design-and-prototyping/31-reliability|Reliability]].

</details>

## Question 5

A company is checking a pressure cooker before making it. The team rates three failures from 1 to 10.

| Failure mode | Severity (S) | Occurrence (O) | Detection (D) |
| --- | --- | --- | --- |
| The rubber seal hardens and leaks | 6 | 5 | 4 |
| The safety valve blocks with food | 10 | 3 | 5 |
| The handle works loose | 5 | 4 | 2 |

### (a) Ranking the failures
<!-- q: open id="45d00c06" marks="5" -->

Calculate the risk priority number of each failure, and put them in the order you would fix them. (5 marks)

<details><summary>Solution</summary>

**The formula (1 mark):** $RPN = S \times O \times D$.

**The three numbers (3 marks, 1 each):**

- Seal: $6 \times 5 \times 4 = \mathbf{120}$
- Valve: $10 \times 3 \times 5 = \mathbf{150}$
- Handle: $5 \times 4 \times 2 = \mathbf{40}$

**The order (1 mark):** the valve, then the seal, then the handle.

**Revise:** [[engineering-design-and-prototyping/30-failure-mode-and-effects-analysis|Failure Mode and Effects Analysis]].

</details>

### (b) After the fix
<!-- q: open id="4299d99c" marks="3" -->

The team adds a guard that keeps food out of the valve, and a test at the factory. Occurrence falls to 1 and detection falls to 3. Calculate the new RPN. Why has the severity not changed? What should be fixed next? (3 marks)

<details><summary>Solution</summary>

- **The new number (1 mark):** $RPN = 10 \times 1 \times 3 = \mathbf{30}$.
- **Severity (1 mark):** a blocked valve is now less likely, but if it happens the cooker can still burst. The harm is the same.
- **Next (1 mark):** the seal, which is now the highest, at 120.

**Revise:** [[engineering-design-and-prototyping/30-failure-mode-and-effects-analysis|Failure Mode and Effects Analysis]].

</details>

### (c) Risk and the order of controls
<!-- q: open id="2f39fc82" marks="7" -->

Hot steam can burn someone who opens the lid too early. The likelihood is 3 and the severity is 4, each out of 5. Calculate the risk score. Then suggest one control from each of four levels of the hierarchy of controls, in the right order. (7 marks)

<details><summary>Solution</summary>

**The score (2 marks: 1 for the number, 1 for its meaning):**

$$\begin{aligned}
\text{risk score} &= \text{likelihood} \times \text{severity} &&\text{put the values in} \\
\text{risk score} &= 3 \times 4 &&\text{multiply} \\
\text{risk score} &= \mathbf{12}
\end{aligned}$$

That is high, so it must be reduced before the cooker is sold.

**The controls, strongest first (4 marks, 1 each):**

1. **Eliminate:** cook without pressure, so there is no steam to escape.
2. **Substitute:** use a lower pressure.
3. **Engineering control:** a lock that keeps the lid shut until the pressure is gone.
4. **Administrative control:** a warning on the lid, and clear instructions.

(Protective equipment, such as oven gloves, comes last.)

**The best choice (1 mark):** removing the pressure would remove the product, so the lid lock is the best real answer. A warning label alone is weak, because it only works if people read it and obey.

**Revise:** [[engineering-design-and-prototyping/32-safety-and-risk|Safety and Risk]].

</details>

## Question 6

A plastic phone holder can be made in two ways. **3D printing** needs no tooling and costs ₦3,500 for each part. **Injection moulding** needs a mould that costs ₦2,400,000, and then ₦500 for each part.

### (a) The break-even quantity
<!-- q: open id="8b3c48f7" marks="5" -->

Calculate the number of parts at which the two processes cost the same. (5 marks)

<details><summary>Solution</summary>

Let $n$ be the number of parts. **(2 marks: 1 for the two costs, 1 for making them equal.)**

**The working (3 marks):**

$$\begin{aligned}
\text{cost of printing} &= \text{cost of moulding} &&\text{put the values in} \\
3500n &= 2400000 + 500n &&\text{subtract } 500n \text{ from both sides} \\
3000n &= 2400000 &&\text{divide both sides by } 3000 \\
n &= \mathbf{800\ parts}
\end{aligned}$$

**Revise:** [[engineering-design-and-prototyping/34-manufacturing-processes|Manufacturing Processes]].

</details>

### (b) Which process?
<!-- q: open id="dee73ec5" marks="5" -->

Which process would you choose for 500 parts, and which for 2,000? Support your answer with total costs. (5 marks)

<details><summary>Solution</summary>

**The costs (4 marks, 1 each),** from $\text{total} = \text{tooling} + (\text{cost per part} \times n)$:

| Parts | 3D printing | Injection moulding | Cheaper |
| --- | --- | --- | --- |
| 500 | 0 + (3,500 × 500) = ₦1,750,000 | 2,400,000 + (500 × 500) = ₦2,650,000 | Printing |
| 2,000 | 0 + (3,500 × 2,000) = ₦7,000,000 | 2,400,000 + (500 × 2,000) = ₦3,400,000 | Moulding |

**The choice (1 mark):** print 500, mould 2,000. The first is below the 800 break-even point and the second is above it.

![Two cost lines: printing starts at zero and climbs steeply, moulding starts at 2.4 million naira and climbs slowly, and they cross at 800 parts](../../engineering-design-and-prototyping/images/ssg532-m5-break-even.svg)

**Revise:** [[engineering-design-and-prototyping/34-manufacturing-processes|Manufacturing Processes]].

</details>

### (c) Verification and validation
<!-- q: open id="4e087992" marks="5" -->

Explain the difference between verification and validation, and name the four ways to verify a requirement, with one check on the phone holder for each. (5 marks)

<details><summary>Solution</summary>

**The difference (1 mark):** verification asks, "did we build it right?", by checking it against the written requirements. Validation asks, "did we build the right thing?", by checking it with real users.

**The four ways (4 marks, 1 each):**

1. **Inspection:** measure that the slot is 12 mm wide.
2. **Analysis:** calculate that the clip won't snap under the phone's weight.
3. **Demonstration:** fit it to a car vent without tools.
4. **Test:** shake it for an hour, and see if the phone stays in.

**Revise:** [[engineering-design-and-prototyping/33-verification-validation-and-testing|Verification, Validation and Testing]].

</details>

## About this mock exam

This is our own paper, not a real one. It follows the 2025/2026 format (any four of six, 15 marks each, 2 hours) and covers design optimisation, CAM programming, factor of safety, simulation, reliability, failure analysis, risk, break-even and verification. The ratings, costs and products are made up. The numbers, marks and links are checked by `scripts/diagrams/ssg532_mocks.py`, which also draws the pictures.
