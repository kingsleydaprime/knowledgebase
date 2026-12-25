---
id: 0b368484-fd48-4ff3-b848-18eaa7289216
kind: checkpoint
minutes: 60
---

# SSG 517 Checkpoint 3: Data, V&V, Output and Arena Begins

A 1-hour test on [[systems-simulation/01-what-simulation-is|lesson 01]] to [[systems-simulation/37-arena-1|lesson 37]]: the whole subject so far in outline — systems, queues, random numbers, GPSS/H and model building — leaning on its newest part: input analysis and data, verification and validation, output analysis, and the start of Arena. Take it when you have finished [[systems-simulation/37-arena-1|lesson 37]], before Arena's time mechanics in [[systems-simulation/38-arena-2|lesson 38]].

**Instructions:** answer **all 20 questions**. The paper is out of 60 marks. Time allowed: **1 hour**; you can pause it. Have paper, a pen and a calculator ready. The short questions are marked for you; for the longer ones, write your answer on paper, then mark yourself against the worked answer after you submit. All the questions use fresh examples, so you apply what you learned rather than remember the lessons' own examples.

## Question 1
<!-- q: mcq id="b2938207" marks="3" -->

A clinic model is designed to send $30\%$ of patients to X‑ray, but a trace shows the code sends $3\%$. Which check found this?

- [x] Verification: the program doesn't match its design
- [ ] Validation: the model doesn't match reality
- [ ] Accreditation
- [ ] Calibration

<details><summary>Solution</summary>

Verification. Program against design is verification's comparison; whether $30\%$ matches the real clinic is validation's later question.

**Revise:** [[systems-simulation/33-verification-and-validation-1|33 — Verification and Validation 1]].

</details>

## Question 2
<!-- q: gap id="3bd22590" marks="3" answers="verification;validation" -->

"Did I build the model right?" is the question of ___. "Did I build the right model?" is the question of ___.

<details><summary>Solution</summary>

**Verification**, then **validation**.

**Revise:** [[systems-simulation/33-verification-and-validation-1|33 — Verification and Validation 1]].

</details>

## Question 3
<!-- q: exact id="3a09632e" marks="3" answer="2.287346" sigfigs="3" -->
$12$ replications give a mean wait of $15$ minutes with standard deviation $3.6$ minutes. The $t$ value for $11$ degrees of freedom at $95\%$ is $2.201$. What is the $95\%$ half-width? (3 marks)

<details><summary>Solution</summary>

Formula: half-width $= t \cdot s/\sqrt{n} = 2.201 \times 3.6/\sqrt{12} \approx \mathbf{2.29}$ minutes, giving roughly $12.71$ to $17.29$ minutes.

**Revise:** [[systems-simulation/36-output-analysis|36 — Output Analysis]].

</details>

## Question 4
<!-- q: sketch id="58a65e0f" marks="3" -->

Using Question 3's numbers (mean $15$ minutes, half-width $2.29$ minutes), sketch the $95\%$ confidence interval on a number line from $10$ to $20$ minutes. (3 marks)

<details><summary>Solution</summary>

![A confidence interval sketch for checkpoint 3: 12 replications average 15 minutes with standard deviation 3.6 and t value 2.201, half-width 2.29 minutes, so the interval runs from 12.71 to 17.29 minutes.](images/ss-cp3-ci-sketch.svg)

What to check:
- the mean $15$ marked inside the interval, not at an end;
- ends at $15 - 2.29 = 12.71$ and $15 + 2.29 = 17.29$;
- symmetric about the mean, labelled $95\%$.

**Revise:** [[systems-simulation/36-output-analysis|36 — Output Analysis]].

</details>

## Question 5
<!-- q: exact id="5ddc4fa4" marks="3" answer="0.1" accept="10%|10" -->
A calibrated model's route time is $54$ minutes against a real $60$ minutes. By what percentage is the model fast? (3 marks)

<details><summary>Solution</summary>

Formula: error $= (\text{real} - \text{model})/\text{real} = (60 - 54)/60 = \mathbf{10\%}$ fast.

**Revise:** [[systems-simulation/34-verification-and-validation-2|34 — Verification and Validation 2]].

</details>

## Question 6
<!-- q: exact id="0dff4322" marks="3" answer="0.2" accept="1/5|20%" -->
An M/M/2 queue has $\lambda = 4$ per minute and $\mu = 3$ per minute. What is $P_0$? (3 marks)

<details><summary>Solution</summary>

$a = 4/3 \approx 1.333$, $\rho = a/2 \approx 0.667$. Sum: $1 + 1.333 = 2.333$. Last term: $(1.333^2/2)/(1 - 0.667) \approx 0.889/0.333 \approx 2.667$. So $P_0 = 1/(2.333 + 2.667) = \mathbf{0.2}$.

**Revise:** [[systems-simulation/17-the-mmc-queue|17 — The M/M/c Queue]].

</details>

## Question 7
<!-- q: exact id="f4b1a72d" marks="3" answer="0.266667" sigfigs="2" -->
Same M/M/2 queue: $\lambda = 4$ per minute, $\rho \approx 0.667$, $P(\text{wait}) \approx 0.533$. What is $W_q$, the average wait in minutes? (3 marks)

<details><summary>Solution</summary>

Formula: $L_q = P(\text{wait}) \times \rho/(1-\rho) \approx 0.533 \times 2 \approx 1.067$ customers, then $W_q = L_q/\lambda \approx 1.067/4 \approx \mathbf{0.27}$ minutes.

**Revise:** [[systems-simulation/17-the-mmc-queue|17 — The M/M/c Queue]].

</details>

## Question 8
<!-- q: mcq id="ce9cb9f9" marks="3" -->

Which of these is filled in as a data module in the spreadsheet, rather than dragged into the flowchart?

- [ ] CREATE
- [ ] PROCESS
- [x] QUEUE (defined as a data module, then used by PROCESS)
- [ ] DISPOSE

<details><summary>Solution</summary>

QUEUE is a data module: RESOURCE, QUEUE, ENTITY and VARIABLE are filled in, not dragged. CREATE, PROCESS and DISPOSE are flowchart modules.

**Revise:** [[systems-simulation/37-arena-1|37 — Arena 1]].

</details>

## Question 9
<!-- q: exact id="ec3e0608" marks="3" answer="EXPO(2.5)" accept="EXPO(2.5)|expo(2.5)" -->
Customers arrive as a Poisson process at $24$ per hour. Write the Arena expression for the time between arrivals, in minutes. (3 marks)

<details><summary>Solution</summary>

Mean gap $= 60/24 = 2.5$ minutes, and EXPO takes the mean: `EXPO(2.5)`.

**Revise:** [[systems-simulation/37-arena-1|37 — Arena 1]].

</details>

## Question 10
<!-- q: exact id="c9f0988b" marks="3" answer="6.666667" sigfigs="2" -->
A service time is TRIA$(2, 7, 11)$ minutes. What is its mean, in minutes? (3 marks)

<details><summary>Solution</summary>

Formula: triangular mean $= (2 + 7 + 11)/3 = 20/3 \approx \mathbf{6.7}$ minutes.

**Revise:** [[systems-simulation/37-arena-1|37 — Arena 1]].

</details>

## Question 11
<!-- q: exact id="b7833a39" marks="3" answer="EXPO(5)" accept="EXPO(5.0)|expo(5)" -->
Customers arrive as a Poisson process at $12$ per hour. Write the Arena expression for the time between arrivals, in minutes. (3 marks)

<details><summary>Solution</summary>

Mean gap $= 60/12 = 5$ minutes, and EXPO takes the mean: `EXPO(5)`.

**Revise:** [[systems-simulation/37-arena-1|37 — Arena 1]].

</details>

## Question 12
<!-- q: mcq id="afa7b282" marks="3" -->

A warehouse model runs non‑stop and starts every replication with empty shelves, although the real shelves are rarely empty at midnight. What must output analysis do before averaging?

- [ ] Nothing; empty starts are realistic
- [x] Discard a warm‑up period so the artificial empty start does not bias the averages
- [ ] Stop each run at midnight as a terminating simulation
- [ ] Increase the replication length to exactly one day

<details><summary>Solution</summary>

This is steady‑state behaviour: keep the long runs, but throw away the opening warm‑up until stock behaves like the real warehouse, then average.

**Revise:** [[systems-simulation/36-output-analysis|36 — Output Analysis]].

</details>

## Question 13
<!-- q: exact id="95ecd44e" marks="3" answer="120" -->
A confidence interval from $30$ replications is too wide. About how many replications in total would halve its half-width? (3 marks)

<details><summary>Solution</summary>

Formula: half-width shrinks like $1/\sqrt{n}$, so halving needs $2^2 = 4$ times the runs: $30 \times 4 = \mathbf{120}$ replications.

**Revise:** [[systems-simulation/36-output-analysis|36 — Output Analysis]].

</details>

## Question 14
<!-- q: gap id="fe460c9f" marks="3" answers="face validity" -->

Experts who know the system judge whether the model's logic and behaviour look reasonable. That quick, subjective first check is ___.

<details><summary>Solution</summary>

**Face validity** — valuable and cheap, but subjective, so always backed by data‑based tests.

**Revise:** [[systems-simulation/34-verification-and-validation-2|34 — Verification and Validation 2]].

</details>

## Question 15
<!-- q: mcq id="708e232e" marks="3" -->

A model is built using January–March data, then tested on how well it reproduces April–June. Which validation method is this?

- [ ] Face validity
- [ ] Sensitivity analysis
- [x] Historical data validation
- [ ] A Turing test

<details><summary>Solution</summary>

Historical data validation: built on part of the data, tested on the rest — April–June is the held‑back test the model never tuned against.

**Revise:** [[systems-simulation/34-verification-and-validation-2|34 — Verification and Validation 2]].

</details>

## Question 16
<!-- q: open id="e66d677f" marks="3" -->

During calibration of a pharmacy stock model, every adjustment is judged against the same six months of sales. Why must some later months be kept aside, and what goes wrong if none are? (3 marks)

<details><summary>Solution</summary>

Calibration tunes the model until it fits the data it is judged on (1 mark). Held‑back months the tuner never saw test whether it learned the system or merely memorised those six months (1 mark). With no held‑back data, a perfect fit proves only overfitting, and the first unusual month exposes it (1 mark).

**Revise:** [[systems-simulation/34-verification-and-validation-2|34 — Verification and Validation 2]].

</details>

## Question 17
<!-- q: exact id="7229a1fa" marks="3" answer="0.888889" sigfigs="2" -->
One server, FIFO: arrivals at $0$ and $6$ minutes with service times $5$ and $3$ minutes, run ending at the last departure. What is the utilisation? (3 marks)

<details><summary>Solution</summary>

Departures at $5$ and $9$, so $T = 9$. Busy time $B = 5 + 3 = 8$, and $\rho = B/T = 8/9 \approx \mathbf{0.89}$.

**Revise:** [[systems-simulation/14-measuring-a-queue-1|14 — Measuring a Queue 1]].

</details>

## Question 18
<!-- q: mcq id="42a34eb8" marks="3" -->

In the telephone model, what does `GATE SNF Sets,Occupied` do?

- [ ] Always sends callers to Occupied
- [x] Lets the caller through if the storage Sets is not full; otherwise sends it to Occupied to redial
- [ ] Records the caller in a table
- [ ] Ends the call

<details><summary>Solution</summary>

SNF means "storage not full": a free line passes the gate; both lines busy sends the caller to the redial wait and back through TRANSFER.

**Revise:** [[systems-simulation/26-gpss-2|26 — GPSS/H 2]].

</details>

## Question 19
<!-- q: exact id="b9a81a9d" marks="3" answer="0.5" accept="1/2" -->
A system holds $L = 15$ customers on average with arrivals at $\lambda = 30$ per hour. By Little's law, what is the average time in the system $W$, in hours? (3 marks)

<details><summary>Solution</summary>

Formula: $L = \lambda W$ rearranged gives $W = L/\lambda = 15/30 = \mathbf{0.5}$ hours.

**Revise:** [[systems-simulation/16-littles-law-and-the-mm1-queue|16 — Little's Law and the M/M/1 Queue]].

</details>

## Question 20
<!-- q: open id="c5f706e9" marks="3" -->

A hospital waiting‑time model validated for a single clinic is proposed for sizing inpatient beds across the whole hospital. Which V&V error is risked, whose risk is it, and what must happen before the reuse? (3 marks)

<details><summary>Solution</summary>

A **Type III** risk (1 mark): a model valid for one purpose used for a different one, and the risk sits with the accreditor who certifies the new use (1 mark). The reuse needs its own validation for bed‑sizing inputs and bounds of validity documented, because waiting‑room behaviour says nothing about inpatient occupancy (1 mark).

**Revise:** [[systems-simulation/35-verification-and-validation-3|35 — Verification and Validation 3]].

</details>

## About this checkpoint

Where the questions came from: fresh examples written from [[systems-simulation/01-what-simulation-is|lesson 01]]–[[systems-simulation/37-arena-1|lesson 37]], leaning on the newest part (31–35, each covered at least once). Every number is asserted in `scripts/diagrams/systems_simulation.py` (`ss22_checks`) before use; the interval picture comes from the same script.
