---
id: b26774fa-f989-48f5-9320-38526883115a
kind: exam
minutes: 120
choose: 4
---

# SSG 517 Mock Exam 4: Output, Data and Continuous Systems

A 2-hour mock in the SSG 517 format: answer four questions out of six, 15 marks each split 5 + 5 + 5, every question a short case study with fresh numbers. Sit it closed book, on paper, in one go.

**Instructions:** answer **four questions out of six**. Each question carries 15 marks, so the paper is out of 60 marks. Time allowed: **2 hours**. Show all working for calculations — method marks are in the steps, not only the final figure. Draw neat diagrams where a question asks for one. The app counts your best four questions. Worked answers open after you submit; mark long answers against them honestly, step by step.

## Question 1

### (a) A fresh confidence interval
<!-- q: exact id="66b15f88" marks="5" answer="0.936018" sigfigs="3" -->

$20$ replications give a mean wait of $7.5$ minutes with standard deviation $2$ minutes. The $t$ value for $19$ degrees of freedom at $95\%$ is $2.093$. What is the $95\%$ half-width, in minutes? (5 marks)

<details><summary>Solution</summary>

Formula: half-width $= t \cdot s/\sqrt{n} = 2.093 \times 2/\sqrt{20} \approx 4.186/4.472 \approx \mathbf{0.94}$ minutes (2 marks for the formula, 2 for substitution, 1 for the value), giving roughly $6.56$ to $8.44$ minutes.

**Revise:** [[systems-simulation/36-output-analysis|36 — Output Analysis]].

</details>

### (b) Buying a narrower interval
<!-- q: exact id="a2f3a52b" marks="5" answer="80" -->

About how many replications in total would halve the half-width of part (a)? (5 marks)

<details><summary>Solution</summary>

Half-width shrinks like $1/\sqrt{n}$ (2 marks), so halving it needs $2^2 = 4$ times the runs (2 marks): $20 \times 4 = \mathbf{80}$ replications (1 mark).

**Revise:** [[systems-simulation/36-output-analysis|36 — Output Analysis]].

</details>

### (c) Warm‑up or not?
<!-- q: open id="e5ee3a95" marks="5" -->

Decide for each: (i) a bank that opens empty at 8 am and closes at 4 pm; (ii) a warehouse that runs non‑stop and is rarely empty at midnight. Warm‑up period or not, and why? (5 marks)

<details><summary>Solution</summary>

(i) No warm‑up (2 marks): the bank is a terminating simulation — each replication is one real day starting empty, exactly as the real bank does. (ii) Warm‑up and discard (3 marks): the warehouse is steady‑state, and starting every run with empty shelves that the real warehouse rarely has would bias early averages; discard the opening stretch, then average. Warm‑up is for artificial starts, not real ones.

**Revise:** [[systems-simulation/36-output-analysis|36 — Output Analysis]].

</details>

## Question 2

### (a) Matching distributions to hospital inputs
<!-- q: mcq id="58fa89dd" marks="5" -->

Which pairing of hospital-model inputs to distributions is correct?

- [ ] Arrivals per hour: Normal; consultation time: Poisson
- [x] Arrivals per hour: Poisson (counts); consultation time: gamma or lognormal (positive, skewed times)
- [ ] Arrivals per hour: Exponential (counts); consultation time: Binomial
- [ ] Both: Uniform, since nobody knows them exactly

<details><summary>Solution</summary>

Counts are discrete and point Poisson (with exponential gaps between arrivals); consultation times are continuous, positive and skewed, pointing to gamma/Weibull/lognormal rather than a normal that can go negative. Each pairing earns its marks; swapping discrete and continuous families loses them.

**Revise:** [[systems-simulation/30-input-analysis-2|30 — Input Analysis 2]].

</details>

### (b) A two‑hump treatment mixture
<!-- q: exact id="c97e204c" marks="5" answer="20.8" -->
Treatment times mix quick cases near $8$ minutes (probability $0.6$) with long cases near $40$ minutes (probability $0.4$). What is the overall mean treatment time, in minutes? (5 marks)

<details><summary>Solution</summary>

Formula: mixture mean $= 0.6 \times 8 + 0.4 \times 40 = 4.8 + 16 = \mathbf{20.8}$ minutes (2 marks for the weighted formula, 2 for substitution, 1 for the value) — a mean almost no actual treatment takes, which is why the mixture stays split.

**Revise:** [[systems-simulation/31-input-analysis-3|31 — Input Analysis 3]].

</details>

### (c) Expected arrivals in a peak window
<!-- q: exact id="78424fdf" marks="5" answer="45" -->

A clinic's NHPP rate is $30$ arrivals per hour between 12:00 and 13:30. How many arrivals are expected in that window? (5 marks)

<details><summary>Solution</summary>

Formula: expected $=$ rate $\times$ period length $= 30 \times 1.5 = \mathbf{45}$ arrivals, at the constant rate held within the period — the per‑period NHPP handling of [[systems-simulation/29-input-analysis-1|lesson 29]], not one daily average.

**Revise:** [[systems-simulation/31-input-analysis-3|31 — Input Analysis 3]].

</details>

## Question 3

### (a) Euler on a decaying tank
<!-- q: exact id="36088863" marks="5" answer="2.5" -->

Euler on $dy/dt = -y/2$ with $h = 1$ from $y(0) = 10$: what is $y(2)$? (5 marks)

<details><summary>Solution</summary>

$y(1) = 10 + 1 \times (-5) = 5$ (2 marks); slope at $5$ is $-2.5$, so $y(2) = 5 - 2.5 = \mathbf{2.5}$ (3 marks for the second step and value), against exact $10e^{-1} \approx 3.6788$.

**Revise:** [[systems-simulation/47-simulating-continuous-systems|47 — Simulating Continuous Systems]].

</details>

### (b) RK4 on the same decay
<!-- q: exact id="22cf5061" marks="5" answer="6.067708" sigfigs="3" -->

RK4 on $dy/dt = -y/2$ with $h = 1$ from $y(0) = 10$: what is $y(1)$, to three significant figures? (5 marks)

<details><summary>Solution</summary>

Slopes: $k_1 = -5$, $k_2 = f(7.5) = -3.75$, $k_3 = f(8.125) = -4.0625$, $k_4 = f(5.9375) = -2.9688$ (3 marks for the four slopes). Increment $= (-5 + 2(-3.75) + 2(-4.0625) - 2.9688)/6 \approx -3.9323$, so $y(1) \approx 10 - 3.9323 = \mathbf{6.07}$ (2 marks), against Euler's $5$ and exact $6.0653$ at $t = 1$.

**Revise:** [[systems-simulation/47-simulating-continuous-systems|47 — Simulating Continuous Systems]].

</details>

### (c) Sketching the exact trajectory
<!-- q: sketch id="282506b5" marks="5" -->

Sketch $y(t) = 10(1 - e^{-t/2})$ volts for $0 \le t \le 4$ seconds, marking the points at $t = 1$ and $t = 2$. (5 marks)

<details><summary>Solution</summary>

![Answer trajectory sketch: the exact RC rise from 0 toward 10 volts over 4 seconds passing through 3.93 volts at t 1, with Euler h 1 points at 5 and 7.5 volts above the curve at t 1 and t 2.](../../systems-simulation/images/ss-m3-trajectory.svg)

What to check:
- starts at $(0, 0)$, concave‑down rise toward $10$ without reaching it;
- marked points $(1, 3.93)$ and $(2, 6.32)$ on the curve;
- flattening slope throughout — the exact curve, not Euler's overshooting steps.

**Revise:** [[systems-simulation/47-simulating-continuous-systems|47 — Simulating Continuous Systems]].

</details>

## Question 4

### (a) GPSS operand range
<!-- q: exact id="43838fb6" marks="5" answer="16" -->

A drill model uses `GENERATE 20,4`. What is the smallest possible inter‑arrival time, in time units? (5 marks)

<details><summary>Solution</summary>

Formula: lower bound $= A - B = 20 - 4 = \mathbf{16}$ time units (arrivals uniform from $16$ to $24$).

**Revise:** [[systems-simulation/25-gpss-1|25 — GPSS/H 1]].

</details>

### (b) Expected utilisation
<!-- q: exact id="3eb94078" marks="5" answer="0.75" accept="3/4|75%" -->

The same drill is served by `ADVANCE 15,5`, one server. What utilisation should a long run expect? (5 marks)

<details><summary>Solution</summary>

Formula: expected utilisation $=$ mean service $/$ mean inter‑arrival $= 15/20 = \mathbf{0.75}$ (2 marks for the ratio, 1 for each mean identified as the $A$ operands, 1 for the value).

**Revise:** [[systems-simulation/14-measuring-a-queue-1|14 — Measuring a Queue 1]].

</details>

### (c) Reading the report
<!-- q: open id="3429cf0d" marks="5" -->

The drill report of part (b) shows utilisation $0.71$ after $100$ castings. A student declares the model buggy. Assess the claim. (5 marks)

<details><summary>Solution</summary>

Probably not buggy (2 marks): expected utilisation is $0.75$ and one run of $100$ castings is a random sample, so a reported $0.71$ sits within sampling variation of the expectation — the same judgement as the drill report's $0.879$ against $0.9$ in [[systems-simulation/24-monte-carlo-simulation|lesson 24]]. Before declaring a bug (2 marks): check the block counts all reach the run count, the queue/facility names pair correctly, and the `GENERATE` operands match the question (a common trap). A utilisation near half the expectation, by contrast, would indict the model (1 mark).

**Revise:** [[systems-simulation/26-gpss-2|26 — GPSS/H 2]].

</details>

## Question 5

### (a) An analytic gap
<!-- q: exact id="b5f0f293" marks="5" answer="0.1" accept="10%|10" -->

An analytic formula gives an average wait of $30$ minutes for a test case; the simulation reports $27$ minutes. What is the percentage gap, relative to the formula? (5 marks)

<details><summary>Solution</summary>

Formula: gap $= (30 - 27)/30 \times 100 = \mathbf{10\%}$ (2 marks for the relative‑gap formula, 1 for substitution, 2 for the value with its judgement: a $10\%$ gap on one run is a prompt to check replications and half‑widths, not yet a verdict).

**Revise:** [[systems-simulation/34-verification-and-validation-2|34 — Verification and Validation 2]].

</details>

### (b) Which validation is this?
<!-- q: mcq id="d6041dc7" marks="5" -->

A model is built on January–March data and then asked to reproduce April–June waits it has never seen. Which validation method is this?

- [ ] Face validity
- [ ] Sensitivity analysis
- [x] Historical data validation
- [ ] Comparison with analytic results

<details><summary>Solution</summary>

Historical data validation: built on part of the data, tested on the rest — the held‑back months are what make the test honest, exactly as calibration's held‑back data does in part (c)'s lesson.

**Revise:** [[systems-simulation/34-verification-and-validation-2|34 — Verification and Validation 2]].

</details>

### (c) Held‑back data in calibration
<!-- q: open id="7ca5a07b" marks="5" -->

During calibration of a stock model, every adjustment is judged against the same six months of sales. Why must some later months be kept aside, and what goes wrong if none are? (5 marks)

<details><summary>Solution</summary>

Calibration tunes the model until it fits the data it is judged on (2 marks). Held‑back months the tuner never saw test whether it learned the system or merely memorised those six months (2 marks). With no held‑back data, a perfect fit proves only overfitting, and the first unusual month exposes it (1 mark).

**Revise:** [[systems-simulation/34-verification-and-validation-2|34 — Verification and Validation 2]].

</details>

## Question 6

### (a) A traced departure
<!-- q: exact id="85877dc0" marks="5" answer="11" -->

One server, in arrival order: arrivals at $1$, $3$, $8$ minutes with services $4$, $2$, $3$ minutes. At what minute does the third customer leave? (5 marks)

<details><summary>Solution</summary>

Customer 1: $1$ to $5$ (1 mark). Customer 2: starts $\max(3, 5) = 5$, leaves $7$ (2 marks). Customer 3: starts $\max(8, 7) = 8$, leaves $8 + 3 = \mathbf{11}$ minutes (2 marks).

**Revise:** [[systems-simulation/11-discrete-event-simulation|11 — Discrete-Event Simulation]].

</details>

### (b) Playback speed distortion
<!-- q: mcq id="6105d501" marks="5" -->

A $15$‑simulation‑minute bank day is played back in $3$ wall‑clock seconds, and a manager says the waits looked trivial. What is the chief reason the impression misleads?

- [ ] The animation omitted the queue
- [x] Playback ran at $5\times$ speed: a $2$‑minute wait occupies $0.4$ wall seconds, so felt patience is the player's clock, not the system's
- [ ] The teller was too fast
- [ ] Statistics were not collected

<details><summary>Solution</summary>

Speed distortion ([[systems-simulation/42-promodel|lesson 42]]): $15/3 = 5\times$ playback compresses every wait fivefold on screen. The simulation minutes are unchanged; only the viewing clock moved, and any shown animation must state its factor.

**Revise:** [[systems-simulation/44-animating-simulation-models|44 — Animating Simulation Models]].

</details>

### (c) Three paradigms, one queue, honestly run?
<!-- q: open id="8b7a96ae" marks="5" -->

[[systems-simulation/39-arena-3|Lesson 39]]–[[systems-simulation/41-slx|lesson 41]] trace the same bank through SLX blocks, ProModel locations and Extend blocks. A report claims "the model was run in all three packages and they agreed on departures $5$, $10$, $15$". Assess the claim against this subject's evidence. (5 marks)

<details><summary>Solution</summary>

The departures are right (1 mark) — arrivals $0$, $3$, $4$ with service $5$ give $5$, $10$, $15$ in every paradigm — but the runs never happened (2 marks): no SLX, ProModel or Extend installation exists in this vault, and each lesson ran a labelled Python hand‑simulation of the same logic instead, printing those very departures. Agreement across the three paradigm traces (2 marks) therefore evidences the shared queue arithmetic and its Python checks, not three package executions; claiming package runs would invent evidence the subject deliberately does not manufacture.

**Revise:** [[systems-simulation/41-slx|41 — SLX]], [[systems-simulation/42-promodel|42 — ProModel]] and [[systems-simulation/43-extend|43 — Extend]].

</details>

## About this mock exam

New questions in the format of the 2025/26 SSG 517 paper (2 hours, answer four of six, 15 marks split 5 + 5 + 5), applied to fresh case studies spanning output analysis, input data, continuous stepping, GPSS, verification and the language/animation lessons. Every number is asserted in `scripts/diagrams/systems_simulation.py` (`ss22_checks`) before use; the trajectory picture comes from the same script.
