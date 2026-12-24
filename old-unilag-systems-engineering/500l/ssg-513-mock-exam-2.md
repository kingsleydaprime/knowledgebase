---
id: 5d0df32a-dc4f-4e24-b0fd-f1991364328c
kind: exam
minutes: 150
choose: 3
---

# SSG 513 Mock Exam 2: The 2024/25 Paper

This is the real 2024/2025 SSG 513 (Techniques of Planning and Scheduling) exam, set out as a timed paper. Take it after Mock 1. Sit it closed book, on paper, with a calculator and a normal table, in one go.

**Instructions:** answer **Question 1 and any other two questions**. Question 1 carries 40 marks and the others 30 each, so the paper is out of 100 marks. Time allowed: **2 hours 30 minutes**. Show all your working, because most of the marks are for the steps. Draw neat diagrams where a question asks for one. The app counts your best three questions, so answer Question 1: it is worth the most. Worked answers open after you submit; mark your long answers against them honestly.

## Question 1

### (a) The triple constraint
<!-- q: open id="912a39b8" marks="8" -->

Discuss the triple constraints that affect a project. (8 marks)

<details><summary>Solution</summary>

**The triple constraint is the three linked limits on every project: scope, time and cost. Change one, and at least one of the others must change too (4 marks).**

- **Scope:** what the project will deliver.
- **Time:** how long it may take.
- **Cost:** how much money it may use.

![The triple constraint drawn as a triangle with scope, time and cost](../../planning-and-scheduling/images/ps-triple-triangle.svg)

**How they pull on each other (4 marks):**

- **More scope:** the owner adds a second gate. The fence costs more, or takes longer.
- **Less time:** the owner wants it a week earlier. You hire more hands, so it costs more, or you leave the painting out.
- **Less cost:** the budget is cut. You build a shorter fence, or use fewer workers and finish later.

Quality sits in the middle. If you squeeze all three sides and nothing gives, the quality drops.

**Revise:** [[planning-and-scheduling/03-the-triple-constraint|03 — The Triple Constraint]].

</details>

### (b) CPM and PERT compared
<!-- q: open id="ed774b66" marks="4" -->

Compare and contrast the Critical Path Method and the Program Evaluation and Review Technique. (4 marks)

<details><summary>Solution</summary>

One mark for each difference, any four:

| | CPM | PERT |
| --- | --- | --- |
| **Time for an activity** | one fixed time | three times: optimistic, most likely, pessimistic |
| **Best for** | work done many times before, such as building | new work nobody is sure about, such as research |
| **Main question** | how do I trade time for money? | what is the chance of finishing by a date? |
| **What it adds** | crashing | probability |
| **Where it came from** | Du Pont, 1957 | the US Navy, 1958 |

**What they share:** both draw the project as a network and find its longest path, the critical path.

**Marks:** four clear differences (4 marks).

**Revise:** [[planning-and-scheduling/23-cpm-and-pert-compared|23 — CPM and PERT Compared]].

</details>

### (c) The Dangote refinery network
<!-- q: open id="bc7f7cf1" marks="22" -->

A maintenance project for Dangote Refinery is described by the following activity list.

| Activity | Duration (hours) | Job description |
| --- | --- | --- |
| A (1-2) | 24 | Preparations before project kickoff |
| B (2-3) | 16 | Remove tube bundle (Cooler 1) |
| C (2-6) | 16 | Pressure test (Cooler 2) |
| D (2-8) | 40 | Remove bottom inlets |
| E (2-9) | 24 | Regenerate catalyst |
| F (3-4) | 16 | Inspect shell (Cooler 1) |
| G (3-5) | 8 | Clean tube bundle (Cooler 1) |
| H (4-5) | - | Dummy |
| I (5-7) | 6 | Replace tube bundle (Cooler 1) |
| J (6-7) | - | Dummy |
| K (6-14) | 12 | Replace piping after test (Cooler 1) |
| L (7-14) | 36 | Test cooler 1 |
| M (8-14) | 8 | Re-install bottom inlets |
| N (9-10) | 16 | Remove tube bundle |
| O (9-13) | 4 | Test auxiliary piping |
| P (10-11) | 16 | Inspect shell |
| Q (10-12) | 24 | Fit replacement tubes |
| R (11-12) | - | Dummy |
| S (12-13) | 8 | Replace tube bundle (heat exchanger) |
| T (13-14) | 16 | Test and replace piping |
| U (14-15) | 8 | Clear project site |

(i) Draw the arrow diagram for the project. (5 marks)

(ii) Identify all the paths and indicate the critical path. (3 marks)

(iii) Compute the project duration. (2 marks)

(iv) Use a table to perform the forward and backward pass to compute the earliest and latest times. (12 marks)

<details><summary>Solution</summary>

**(i) Arrow diagram (5 marks).** H, J and R take no time, so they are dashed dummies.

![The refinery arrow network, events 1 to 15 with earliest and latest times; the critical path A-E-N-Q-S-T-U is orange and takes 120 hours](../../planning-and-scheduling/images/ssg513-refinery.svg)

**(ii) All the paths (3 marks).** There are eight:

| Path | Length (hours) |
| --- | --- |
| **A-E-N-Q-S-T-U** | **120** |
| A-E-N-P-R-S-T-U | 112 |
| A-B-F-H-I-L-U | 106 |
| A-B-G-I-L-U | 98 |
| A-C-J-L-U | 84 |
| A-D-M-U | 80 |
| A-E-O-T-U | 76 |
| A-C-K-U | 60 |

The longest path is critical: **A-E-N-Q-S-T-U**.

**(iii) Project duration (2 marks).**

$$\begin{aligned}
T &= d_A + d_E + d_N + d_Q + d_S + d_T + d_U &&\text{put the values in} \\
T &= 24 + 24 + 16 + 24 + 8 + 16 + 8 &&\text{add} \\
T &= \mathbf{120}\text{ hours}
\end{aligned}$$

**(iv) Forward and backward pass.** The forward pass takes the biggest sum at each event (5 marks). Event 14 has four arrows coming in:

$$\begin{aligned}
E_{14} &= \max(E_6 + d_K,\; E_7 + d_L,\; E_8 + d_M,\; E_{13} + d_T) &&\text{put the values in} \\
E_{14} &= \max(40 + 12,\; 62 + 36,\; 64 + 8,\; 96 + 16) &&\text{add} \\
E_{14} &= \max(52,\; 98,\; 72,\; 112) &&\text{take the biggest} \\
E_{14} &= 112
\end{aligned}$$

The backward pass takes the smallest answer at each event (5 marks). Event 2 has four arrows going out:

$$\begin{aligned}
L_2 &= \min(L_3 - d_B,\; L_6 - d_C,\; L_8 - d_D,\; L_9 - d_E) &&\text{put the values in} \\
L_2 &= \min(54 - 16,\; 76 - 16,\; 104 - 40,\; 48 - 24) &&\text{subtract} \\
L_2 &= \min(38,\; 60,\; 64,\; 24) &&\text{take the smallest} \\
L_2 &= 24
\end{aligned}$$

| Event | Earliest time | Latest time |
| --- | --- | --- |
| 1 | $0$ | $24 - 24 = 0$ |
| 2 | $0 + 24 = 24$ | $\min(54 - 16, 76 - 16, 104 - 40, 48 - 24) = 24$ |
| 3 | $24 + 16 = 40$ | $\min(70 - 16, 70 - 8) = 54$ |
| 4 | $40 + 16 = 56$ | $70 - 0 = 70$ |
| 5 | $\max(40 + 8, 56 + 0) = 56$ | $76 - 6 = 70$ |
| 6 | $24 + 16 = 40$ | $\min(76 - 0, 112 - 12) = 76$ |
| 7 | $\max(56 + 6, 40 + 0) = 62$ | $112 - 36 = 76$ |
| 8 | $24 + 40 = 64$ | $112 - 8 = 104$ |
| 9 | $24 + 24 = 48$ | $\min(64 - 16, 96 - 4) = 48$ |
| 10 | $48 + 16 = 64$ | $\min(88 - 16, 88 - 24) = 64$ |
| 11 | $64 + 16 = 80$ | $88 - 0 = 88$ |
| 12 | $\max(64 + 24, 80 + 0) = 88$ | $96 - 8 = 88$ |
| 13 | $\max(48 + 4, 88 + 8) = 96$ | $112 - 16 = 96$ |
| 14 | $\max(40 + 12, 62 + 36, 64 + 8, 96 + 16) = 112$ | $120 - 8 = 112$ |
| 15 | $112 + 8 = 120$ | $120$ |

Each activity takes ES from its first event and LF from its last. Then $EF = ES + d$, $LS = LF - d$, and float $= LS - ES$ (2 marks).

| Activity | Duration | ES | EF | LS | LF | Float |
| --- | --- | --- | --- | --- | --- | --- |
| **A (1-2)** | 24 | 0 | 24 | 0 | 24 | 0 |
| B (2-3) | 16 | 24 | 40 | 38 | 54 | 14 |
| C (2-6) | 16 | 24 | 40 | 60 | 76 | 36 |
| D (2-8) | 40 | 24 | 64 | 64 | 104 | 40 |
| **E (2-9)** | 24 | 24 | 48 | 24 | 48 | 0 |
| F (3-4) | 16 | 40 | 56 | 54 | 70 | 14 |
| G (3-5) | 8 | 40 | 48 | 62 | 70 | 22 |
| H (4-5) | 0 | 56 | 56 | 70 | 70 | 14 |
| I (5-7) | 6 | 56 | 62 | 70 | 76 | 14 |
| J (6-7) | 0 | 40 | 40 | 76 | 76 | 36 |
| K (6-14) | 12 | 40 | 52 | 100 | 112 | 60 |
| L (7-14) | 36 | 62 | 98 | 76 | 112 | 14 |
| M (8-14) | 8 | 64 | 72 | 104 | 112 | 40 |
| **N (9-10)** | 16 | 48 | 64 | 48 | 64 | 0 |
| O (9-13) | 4 | 48 | 52 | 92 | 96 | 44 |
| P (10-11) | 16 | 64 | 80 | 72 | 88 | 8 |
| **Q (10-12)** | 24 | 64 | 88 | 64 | 88 | 0 |
| R (11-12) | 0 | 80 | 80 | 88 | 88 | 8 |
| **S (12-13)** | 8 | 88 | 96 | 88 | 96 | 0 |
| **T (13-14)** | 16 | 96 | 112 | 96 | 112 | 0 |
| **U (14-15)** | 8 | 112 | 120 | 112 | 120 | 0 |

The activities in bold have no float. They are the critical path again, which is a good check.

**Revise:** [[planning-and-scheduling/16-critical-path-method-3|16 — Critical Path Method 3]], [[planning-and-scheduling/17-critical-path-method-4|17 — Critical Path Method 4]].

</details>

### (d) Choosing three projects out of twelve
<!-- q: open id="7684e92f" marks="6" -->

A project scoring model is given as

$$\text{Score} = \frac{P(\text{success}) + 2 \times \text{payoff}}{\text{cost}}$$

The aim is to rank the following projects according to their scores. As the project manager, weigh and recommend the best 3 projects. (6 marks)

| Project | Cost (₦) | P(success) | Payoff (₦) |
| --- | --- | --- | --- |
| 1 | 1.45 | 2.13 | 1.42 |
| 2 | 1.62 | 1 | 1.58 |
| 3 | 1 | 2.13 | 1 |
| 4 | 1.89 | 2.67 | 3.35 |
| 5 | 2.17 | 3.33 | 2.78 |
| 6 | 2.12 | 3.38 | 2.78 |
| 7 | 2.49 | 3.67 | 1.34 |
| 8 | 2.51 | 3.88 | 2.37 |
| 9 | 3.7 | 3.61 | 3.34 |
| 10 | 3.58 | 3.56 | 4.22 |
| 11 | 4.44 | 3.78 | 3.54 |
| 12 | 6.39 | 3.88 | 5.74 |

<details><summary>Solution</summary>

Project 4 in full (1 mark):

$$\begin{aligned}
\text{Score} &= \frac{P(\text{success}) + 2 \times \text{payoff}}{\text{cost}} &&\text{put the values in} \\
\text{Score} &= \frac{2.67 + 2 \times 3.35}{1.89} &&\text{multiply} \\
\text{Score} &= \frac{2.67 + 6.70}{1.89} &&\text{add} \\
\text{Score} &= \frac{9.37}{1.89} &&\text{divide} \\
\text{Score} &\approx \mathbf{4.96}
\end{aligned}$$

The other eleven work the same way (3 marks):

| Project | Cost (₦) | P(success) | Payoff (₦) | Top line | Score | Rank |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | 1.45 | 2.13 | 1.42 | 4.97 | 3.43 | 6 |
| 2 | 1.62 | 1 | 1.58 | 4.16 | 2.57 | 9 |
| 3 | 1 | 2.13 | 1 | 4.13 | 4.13 | 3 |
| 4 | 1.89 | 2.67 | 3.35 | 9.37 | 4.96 | 1 |
| 5 | 2.17 | 3.33 | 2.78 | 8.89 | 4.10 | 4 |
| 6 | 2.12 | 3.38 | 2.78 | 8.94 | 4.22 | 2 |
| 7 | 2.49 | 3.67 | 1.34 | 6.35 | 2.55 | 10 |
| 8 | 2.51 | 3.88 | 2.37 | 8.62 | 3.43 | 5 |
| 9 | 3.7 | 3.61 | 3.34 | 10.29 | 2.78 | 8 |
| 10 | 3.58 | 3.56 | 4.22 | 12 | 3.35 | 7 |
| 11 | 4.44 | 3.78 | 3.54 | 10.86 | 2.45 | 11 |
| 12 | 6.39 | 3.88 | 5.74 | 15.36 | 2.40 | 12 |

![Scores of the twelve projects in order: project 4 scores 4.96, 6 scores 4.22, 3 scores 4.13 and 5 scores 4.10, then the rest down to 2.40; the best three are highlighted](../../planning-and-scheduling/images/ssg513-scores.svg)

**Recommendation (2 marks):** choose projects **4, 6 and 3**. Project 5 is only 0.03 behind project 3, so compare those two again on risk before you sign.

Most of the P(success) values are above 1, which a real probability can't be. Treat them as ratings, and say so.

**Revise:** [[planning-and-scheduling/34-project-scoring-models|34 — Project Scoring Models]].

</details>

## Question 2

### (a) Five characteristics
<!-- q: open id="cb527d93" marks="5" -->

Outline 5 characteristics of a project. (5 marks)

<details><summary>Solution</summary>

**Any five, 1 mark each: the name and one line of meaning.**

1. **Objectives:** it has a goal to reach, such as a closed, painted compound.
2. **Lifecycle:** it moves through stages: plan it, build it, hand it over.
3. **Definite time:** it has a start date and a finish date.
4. **Uniqueness:** no two are the same; the next fence has different ground and a different length.
5. **Teamwork:** people must work together; the painter waits for the builder.

You can also use **change** (the owner asks for a second gate halfway) and **response to its environment** (a new estate rule on fence height).

**Marks:** five characteristics, each explained (5 marks).

**Revise:** [[planning-and-scheduling/01-what-a-project-is|01 — What a Project Is]].

</details>

### (b) Level of activity
<!-- q: sketch id="16fbe2c1" marks="8" -->

With the aid of a diagram, describe the level of activity during the 5 processes of project management. (8 marks)

<details><summary>Solution</summary>

![Five overlapping humps against project time: Initiating is a small early hump, Planning rises early and peaks before the middle, Executing is the largest hump in the middle, Monitoring and Controlling runs from early to the end rising with executing, and Closing is a small hump at the end](../../planning-and-scheduling/images/ps-level-of-activity.svg)

**What to check in your drawing (3 marks):**

- time along the bottom and level of activity up the side
- five labelled humps that overlap, not five boxes in a row
- Executing is the tallest hump

**What the diagram says (5 marks):**

1. **Initiating** is a short, small burst at the start: the project is defined and approved.
2. **Planning** rises early and is heavy before the work begins: activities, order, times and costs are worked out.
3. **Executing** is the biggest hump, in the middle: most of the people and money are used here.
4. **Monitoring and Controlling** runs from early on to the end: progress is checked against the plan and corrected.
5. **Closing** is a small burst at the end: handover, final payments and lessons learned.

**Revise:** [[planning-and-scheduling/04-pmbok-1|04 — PMBOK 1]].

</details>

### (c) Four precedence relationships
<!-- q: open id="8c95e75d" marks="8" -->

Outline four dependency relationships between activities in precedence diagramming. (8 marks)

<details><summary>Solution</summary>

Call the first activity A and the next one B. The first letter is about A and the second is about B.

1. **Finish to start (FS):** B can't start until A finishes. Pour the concrete, then build on it (2 marks).
2. **Start to start (SS):** B can't start until A starts. Once digging starts, laying the pipe behind it can start (2 marks).
3. **Finish to finish (FF):** B can't finish until A finishes. Testing can't end until the coding ends (2 marks).
4. **Start to finish (SF):** B can't finish until A starts. The night guard can't leave until the day guard's shift starts (2 marks).

![Four pairs of bars on a timeline: finish to start has B beginning when A ends; start to start has B beginning when A begins; finish to finish has B ending when A ends; and start to finish has B ending when A begins](../../planning-and-scheduling/images/ps-precedence-types.svg)

**Don't mix these up** with mandatory, discretionary, external and internal. Those are the *reasons* for a link. A precedence diagram asks *which ends* of the two activities are joined.

**Revise:** [[planning-and-scheduling/12-precedence-relationships-1|12 — Precedence Relationships 1]].

</details>

### (d) PERT with a parameter
<!-- q: open id="eb8468d9" marks="9" -->

The three time estimates $(a, m, b)$ of a certain PERT project are given in terms of a parameter $t$ as $(t^2 - t,\; t,\; t^2 + t)$. Calculate:

(i) the expected completion time $T_e$; (3 marks)

(ii) the standard deviation; (3 marks)

(iii) the probability of completing the project within a time period of $T = t^2 + 2t$. (3 marks)

<details><summary>Solution</summary>

**(i) Expected time (3 marks).**

$$\begin{aligned}
T_e &= \frac{a + 4m + b}{6} &&\text{put the three estimates in} \\
T_e &= \frac{(t^2 - t) + 4(t) + (t^2 + t)}{6} &&\text{open the brackets} \\
T_e &= \frac{t^2 - t + 4t + t^2 + t}{6} &&\text{add the $t^2$ terms} \\
T_e &= \frac{2t^2 - t + 4t + t}{6} &&\text{add the $t$ terms} \\
T_e &= \frac{2t^2 + 4t}{6} &&\text{divide top and bottom by 2} \\
T_e &= \mathbf{\frac{t^2 + 2t}{3}}
\end{aligned}$$

**(ii) Standard deviation (3 marks).**

$$\begin{aligned}
\sigma &= \frac{b - a}{6} &&\text{put the two estimates in} \\
\sigma &= \frac{(t^2 + t) - (t^2 - t)}{6} &&\text{open the brackets} \\
\sigma &= \frac{t^2 + t - t^2 + t}{6} &&\text{cancel $t^2$ and $-t^2$} \\
\sigma &= \frac{t + t}{6} &&\text{add} \\
\sigma &= \frac{2t}{6} &&\text{divide top and bottom by 2} \\
\sigma &= \mathbf{\frac{t}{3}}
\end{aligned}$$

**(iii) Probability of finishing by $T = t^2 + 2t$ (3 marks).** First find $Z$, the number of standard deviations between the expected time and the deadline.

$$\begin{aligned}
Z &= \frac{T - T_e}{\sigma} &&\text{put the values in} \\
Z &= \frac{(t^2 + 2t) - \frac{t^2 + 2t}{3}}{\frac{t}{3}} &&\text{multiply top and bottom by 3} \\
Z &= \frac{3(t^2 + 2t) - (t^2 + 2t)}{t} &&\text{subtract} \\
Z &= \frac{2(t^2 + 2t)}{t} &&\text{take $t$ out of the bracket} \\
Z &= \frac{2t(t + 2)}{t} &&\text{cancel $t$} \\
Z &= \mathbf{2(t + 2)}
\end{aligned}$$

So $P = \Phi(2(t + 2))$. The estimates must run in the order $a \le m \le b$ with $a$ not below 0, so $t$ is between 1 and 2, and $Z$ is between 6 and 8. The probability is **almost 1**: the project is practically sure to finish by then.

![Normal curve for t = 1: the expected time is 1, and the deadline 3 is six standard deviations to the right, so almost all of the area is before it](../../planning-and-scheduling/images/ssg513-parameter.svg)

**Revise:** [[planning-and-scheduling/22-pert-4|22 — PERT 4]].

</details>

## Question 3

### (a) Network short notes
<!-- q: open id="c6ab4dae" marks="12" -->

Write short notes on: (i) network diagram; (ii) critical path; (iii) dependency; (iv) work breakdown structure. (12 marks)

<details><summary>Solution</summary>

- **Network diagram:** a drawing of the project's activities in the order they must happen. Activities are boxes (AON) or arrows (AOA), and the links show which one waits for which (3 marks).
- **Critical path:** the longest path through the network. Its length is the shortest time the project can take. Its activities have no float, so a day lost on any of them delays the whole project (3 marks).
- **Dependency:** a link that says one activity must wait for another. The usual one is finish to start: the roof can't start until the walls finish (3 marks).
- **Work breakdown structure:** the whole project split into smaller and smaller pieces, down to activities you can time, cost and give to someone. It shows what must be done, not the order (3 marks).

**Revise:** [[planning-and-scheduling/08-network-diagrams-1|08 — Network Diagrams 1]], [[planning-and-scheduling/15-critical-path-method-2|15 — Critical Path Method 2]], [[planning-and-scheduling/11-types-of-dependency|11 — Types of Dependency]], [[planning-and-scheduling/06-work-breakdown-structure|06 — The Work Breakdown Structure]].

</details>

### (b) The e-library network
<!-- q: open id="00d1b0a9" marks="18" -->

The electronic filing and e-library development project of the Department of Systems Engineering assumes a probabilistic approach and has the following activities and time estimates.

| Activity | A | B | C | D | E | F | G | H | I | J | K |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Predecessor | - | - | A | A | B | C, D | E | G | F, G | H | I, J |
| a (days) | 1 | 5 | 2 | 2 | 1 | 1 | 1 | 3 | 1 | 1 | 2 |
| b (days) | 5 | 6 | 3 | 5 | 4 | 2 | 1 | 4 | 3 | 1 | 7 |
| C (days) | 9 | 7 | 4 | 8 | 7 | 3 | 1 | 5 | 5 | 1 | 12 |

(i) Draw the network diagram and compute the project duration. (7 marks)

(ii) Determine the probability of completing all paths in the network in $T_e + 2$ days if all paths are considered to be independent, where $T_e$ is the expected duration. (11 marks)

<details><summary>Solution</summary>

**The labels first.** The rows are marked $a$, $b$ and $C$. By size they are the optimistic, most likely and pessimistic times, so the middle row is the one that counts four times.

**(i) Network and duration (7 marks).** Activity K in full:

$$\begin{aligned}
t_e &= \frac{\text{optimistic} + 4(\text{most likely}) + \text{pessimistic}}{6} &&\text{put the values in} \\
t_e &= \frac{2 + 4(7) + 12}{6} &&\text{multiply} \\
t_e &= \frac{2 + 28 + 12}{6} &&\text{add} \\
t_e &= \frac{42}{6} &&\text{divide} \\
t_e &= 7
\end{aligned}$$

$$\begin{aligned}
V &= \left(\frac{\text{pessimistic} - \text{optimistic}}{6}\right)^2 &&\text{put the values in} \\
V &= \left(\frac{12 - 2}{6}\right)^2 &&\text{subtract} \\
V &= \left(\frac{10}{6}\right)^2 &&\text{divide} \\
V &= 1.6667^2 &&\text{square} \\
V &\approx 2.778
\end{aligned}$$

| Activity | Three times | $t_e$ | Variance |
| --- | --- | --- | --- |
| A | 1, 5, 9 | 5 | 1.778 |
| B | 5, 6, 7 | 6 | 0.111 |
| C | 2, 3, 4 | 3 | 0.111 |
| D | 2, 5, 8 | 5 | 1 |
| E | 1, 4, 7 | 4 | 1 |
| F | 1, 2, 3 | 2 | 0.111 |
| G | 1, 1, 1 | 1 | 0 |
| H | 3, 4, 5 | 4 | 0.111 |
| I | 1, 3, 5 | 3 | 0.444 |
| J | 1, 1, 1 | 1 | 0 |
| K | 2, 7, 12 | 7 | 2.778 |

![The A to K network with expected times in boxes; B-E-G-H-J-K is critical at 23 days](../../planning-and-scheduling/images/ssg513-elibrary.svg)

$$\begin{aligned}
T_e &= t_B + t_E + t_G + t_H + t_J + t_K &&\text{put the values in} \\
T_e &= 6 + 4 + 1 + 4 + 1 + 7 &&\text{add} \\
T_e &= \mathbf{23}\text{ days}
\end{aligned}$$

The other three paths are shorter (22, 21 and 20 days), so **B-E-G-H-J-K** is critical.

**(ii) All paths finished in $T_e + 2$ days (11 marks).** The deadline is $23 + 2 = 25$ days. Each path has its own $Z$. The path A-D-F-I-K in full:

$$\begin{aligned}
V_p &= V_A + V_D + V_F + V_I + V_K &&\text{put the values in} \\
V_p &= 1.778 + 1 + 0.111 + 0.444 + 2.778 &&\text{add} \\
V_p &\approx 6.111
\end{aligned}$$

$$\begin{aligned}
Z &= \frac{T - T_e}{\sqrt{V_p}} &&\text{put the values in} \\
Z &= \frac{25 - 22}{\sqrt{6.111}} &&\text{subtract, and take the square root} \\
Z &= \frac{3}{2.472} &&\text{divide} \\
Z &\approx 1.21
\end{aligned}$$

| Path | Expected time | Variance | $Z$ at 25 days | Probability |
| --- | --- | --- | --- | --- |
| B-E-G-H-J-K | 23 | 4.000 | 1.00 | 0.8413 |
| A-D-F-I-K | 22 | 6.111 | 1.21 | 0.8875 |
| B-E-G-I-K | 21 | 4.333 | 1.92 | 0.9727 |
| A-C-F-I-K | 20 | 5.222 | 2.19 | 0.9857 |

The paths are taken as independent, so multiply the four probabilities:

$$\begin{aligned}
P(\text{all}) &= P_1 \times P_2 \times P_3 \times P_4 &&\text{put the values in} \\
P(\text{all}) &= 0.8413 \times 0.8875 \times 0.9727 \times 0.9857 &&\text{multiply} \\
P(\text{all}) &\approx \mathbf{0.716}
\end{aligned}$$

There is about a **72%** chance. It is lower than the critical path's own 84%, because three other paths can also be late.

**Revise:** [[planning-and-scheduling/21-pert-3|21 — PERT 3]].

</details>

## Question 4

### (a) The three-point estimate
<!-- q: sketch id="35c585c0" marks="8" -->

Explain the three-point estimate. Include a diagram. (8 marks)

<details><summary>Solution</summary>

**The three-point estimate gives an activity three times instead of one, because nobody can be sure how long it will take.**

- **Optimistic time, $a$:** everything goes well.
- **Most likely time, $m$:** a normal run.
- **Pessimistic time, $b$:** things go badly.

Defining all three earns (3 marks).

**The expected time (2 marks).** The most likely time counts four times. For $a = 2$, $m = 3$ and $b = 7$ days:

$$\begin{aligned}
t_e &= \frac{a + 4m + b}{6} &&\text{put the values in} \\
t_e &= \frac{2 + 4(3) + 7}{6} &&\text{multiply} \\
t_e &= \frac{2 + 12 + 7}{6} &&\text{add} \\
t_e &= \frac{21}{6} &&\text{divide} \\
t_e &= \mathbf{3.5}\text{ days}
\end{aligned}$$

![A skewed beta curve on a time axis from 1 to 8 days: it starts at a = 2, peaks above m = 3, and tails off to b = 7; a dashed line marks the expected time 3.5, slightly right of the peak](../../planning-and-scheduling/images/ps-beta.svg)

**What to check in your drawing (3 marks):** the curve starts at $a$, is highest at $m$ and ends at $b$, and $t_e$ is marked a little to the right of the peak because the long tail pulls it.

**Revise:** [[planning-and-scheduling/19-pert-1|19 — PERT 1]].

</details>

### (b) A software development network
<!-- q: open id="bb8c4cc5" marks="22" -->

The activity list for a software development project is given in the table below.

| Task | A | B | C | D | E | F | G | H | I | J |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Time (weeks) | 3 | 5 | 7 | 8 | 5 | 5 | 4 | 5 | 6 | 4 |
| Predecessors | - | - | - | A | B | C | E | F | D | G, H |

(i) Draw the activity-on-arrow diagram. (10 marks)

(ii) Identify all the paths and indicate the critical path. Compute the project duration. (5 marks)

(iii) Compute the earliest and latest times. (7 marks)

<details><summary>Solution</summary>

**(i) Arrow diagram (10 marks).** A, B and C all start at event 1. J waits for both G and H, so both of those arrows end at event 8.

![Arrow diagram of the ten-task software project, events 1 to 9; C-F-H-J is critical at 21 weeks](../../planning-and-scheduling/images/ssg513-softdev-aoa.svg)

**What to check in your drawing:** ten arrows with their letters and times, events numbered from left to right, G and H meeting at one event, and D-I ending at the last event with J.

**(ii) Paths, critical path and duration (5 marks).**

- A-D-I: $3 + 8 + 6 = 17$ weeks
- B-E-G-J: $5 + 5 + 4 + 4 = 18$ weeks
- C-F-H-J: the longest, worked out below

$$\begin{aligned}
T &= t_C + t_F + t_H + t_J &&\text{put the values in} \\
T &= 7 + 5 + 5 + 4 &&\text{add} \\
T &= \mathbf{21}\text{ weeks}
\end{aligned}$$

The critical path is **C-F-H-J**.

**(iii) Earliest and latest times (7 marks).** At event 8 two arrows come in, so take the biggest:

$$\begin{aligned}
E_8 &= \max(E_6 + t_G,\; E_7 + t_H) &&\text{put the values in} \\
E_8 &= \max(10 + 4,\; 12 + 5) &&\text{add} \\
E_8 &= \max(14,\; 17) &&\text{take the biggest} \\
E_8 &= 17
\end{aligned}$$

Going back, event 6 has one arrow leaving it:

$$\begin{aligned}
L_6 &= L_8 - t_G &&\text{put the values in} \\
L_6 &= 17 - 4 &&\text{subtract} \\
L_6 &= 13
\end{aligned}$$

| Event | Earliest time | Latest time |
| --- | --- | --- |
| 1 | $0$ | $\min(7 - 3, 8 - 5, 7 - 7) = 0$ |
| 2 | $0 + 3 = 3$ | $15 - 8 = 7$ |
| 3 | $0 + 5 = 5$ | $13 - 5 = 8$ |
| 4 | $0 + 7 = 7$ | $12 - 5 = 7$ |
| 5 | $3 + 8 = 11$ | $21 - 6 = 15$ |
| 6 | $5 + 5 = 10$ | $17 - 4 = 13$ |
| 7 | $7 + 5 = 12$ | $17 - 5 = 12$ |
| 8 | $\max(10 + 4, 12 + 5) = 17$ | $21 - 4 = 17$ |
| 9 | $\max(11 + 6, 17 + 4) = 21$ | $21$ |

| Activity | Duration | ES | EF | LS | LF | Float |
| --- | --- | --- | --- | --- | --- | --- |
| A (1-2) | 3 | 0 | 3 | 4 | 7 | 4 |
| B (1-3) | 5 | 0 | 5 | 3 | 8 | 3 |
| **C (1-4)** | 7 | 0 | 7 | 0 | 7 | 0 |
| D (2-5) | 8 | 3 | 11 | 7 | 15 | 4 |
| E (3-6) | 5 | 5 | 10 | 8 | 13 | 3 |
| **F (4-7)** | 5 | 7 | 12 | 7 | 12 | 0 |
| G (6-8) | 4 | 10 | 14 | 13 | 17 | 3 |
| **H (7-8)** | 5 | 12 | 17 | 12 | 17 | 0 |
| I (5-9) | 6 | 11 | 17 | 15 | 21 | 4 |
| **J (8-9)** | 4 | 17 | 21 | 17 | 21 | 0 |

**Revise:** [[planning-and-scheduling/17-critical-path-method-4|17 — Critical Path Method 4]], [[planning-and-scheduling/18-critical-path-method-5|18 — Critical Path Method 5]].

</details>

## Question 5

### (a) Resource short notes
<!-- q: open id="9722ede5" marks="8" -->

Write short notes on: (i) resource scheduling; (ii) resource allocation; (iii) resource loading; (iv) workload. (8 marks)

<details><summary>Solution</summary>

- **Resource scheduling:** fixing the start and finish times of activities so that you never need more of a resource than you have, or so that the need is as even as possible (2 marks).
- **Resource allocation:** giving each activity the resources it needs, in the right amount and at the right time. For example, two workers to dig from day 0 to day 3 (2 marks).
- **Resource loading:** the amount of a resource the whole project needs in each period. Drawn as bars, day by day, it shows the busiest day (2 marks).
- **Workload:** the total work done, which is the time worked multiplied by the hours per day. It is counted in person-hours (2 marks).

**Revise:** [[planning-and-scheduling/27-resources-1|27 — Resources 1]].

</details>

### (b) Workload of four people
<!-- q: open id="d2a625a5" marks="6" -->

Oluwatobi, Jesuseun, Ginika and Josiah worked on an IT project for 4, 3, 5 and 6 days respectively. Josiah was the most productive (8 hours a day), while Oluwatobi and Ginika worked for 2 hours less than Josiah. Jesuseun worked for half the time Josiah worked. Calculate the total workload for the four resources. (6 marks)

<details><summary>Solution</summary>

**Turn the words into hours first (2 marks).** Josiah works 8 hours a day. Oluwatobi and Ginika work $8 - 2 = 6$ hours. Jesuseun works $8 \div 2 = 4$ hours.

**Then find the total (4 marks).** Workload is days multiplied by hours per day.

$$\begin{aligned}
W &= W_{\text{Oluwatobi}} + W_{\text{Jesuseun}} + W_{\text{Ginika}} + W_{\text{Josiah}} &&\text{put days times hours in for each} \\
W &= (4 \times 6) + (3 \times 4) + (5 \times 6) + (6 \times 8) &&\text{multiply} \\
W &= 24 + 12 + 30 + 48 &&\text{add} \\
W &= \mathbf{114}\text{ person-hours}
\end{aligned}$$

**Revise:** [[planning-and-scheduling/27-resources-1|27 — Resources 1]].

</details>

### (c) The A to D crash table
<!-- q: open id="2557a635" marks="16" -->

The network information for a small construction project is given below.

| Activity | Predecessor | Normal time (days) | Crash time (days) | Normal cost (₦) | Crash cost (₦) |
| --- | --- | --- | --- | --- | --- |
| A | - | 4 | 2 | 4,000 | 14,000 |
| B | A | 8 | 5 | 1,000 | 11,000 |
| C | A | 5 | 4 | 4,000 | 18,000 |
| D | C | 5 | 3 | 2,000 | 13,000 |

(i) Plot the arrow diagram and determine the normal duration of the project. (6 marks)

(ii) Compute the cost slope for each activity. (5 marks)

(iii) Calculate the normal total cost of the project, given a fixed cost of ₦3,500 per day. (5 marks)

<details><summary>Solution</summary>

**(i) Arrow diagram and normal duration (6 marks).** B and C both start when A finishes, and D follows C.

![Arrow diagram: A from 1 to 2, C from 2 to 3, D from 3 to 4 and B from 2 to 4; A-C-D is critical at 14 days](../../planning-and-scheduling/images/ssg513-abcd.svg)

$$\begin{aligned}
\text{A-C-D} &= T_A + T_C + T_D &&\text{put the values in} \\
\text{A-C-D} &= 4 + 5 + 5 &&\text{add} \\
\text{A-C-D} &= \mathbf{14}\text{ days}
\end{aligned}$$

$$\begin{aligned}
\text{A-B} &= T_A + T_B &&\text{put the values in} \\
\text{A-B} &= 4 + 8 &&\text{add} \\
\text{A-B} &= 12\text{ days}
\end{aligned}$$

The longer path decides, so the normal duration is **14 days** and A-C-D is critical.

**(ii) Cost slopes (5 marks).** The cost slope is the extra money you pay to save one day.

$$\begin{aligned}
\text{Slope of A} &= \frac{\text{crash cost} - \text{normal cost}}{\text{normal time} - \text{crash time}} &&\text{put the values in} \\
\text{Slope of A} &= \frac{14{,}000 - 4{,}000}{4 - 2} &&\text{subtract, top and bottom} \\
\text{Slope of A} &= \frac{10{,}000}{2} &&\text{divide} \\
\text{Slope of A} &= ₦\mathbf{5{,}000}\text{ per day}
\end{aligned}$$

$$\begin{aligned}
\text{Slope of B} &= \frac{\text{crash cost} - \text{normal cost}}{\text{normal time} - \text{crash time}} &&\text{put the values in} \\
\text{Slope of B} &= \frac{11{,}000 - 1{,}000}{8 - 5} &&\text{subtract, top and bottom} \\
\text{Slope of B} &= \frac{10{,}000}{3} &&\text{divide} \\
\text{Slope of B} &\approx ₦\mathbf{3{,}333}\text{ per day}
\end{aligned}$$

$$\begin{aligned}
\text{Slope of C} &= \frac{\text{crash cost} - \text{normal cost}}{\text{normal time} - \text{crash time}} &&\text{put the values in} \\
\text{Slope of C} &= \frac{18{,}000 - 4{,}000}{5 - 4} &&\text{subtract, top and bottom} \\
\text{Slope of C} &= \frac{14{,}000}{1} &&\text{divide} \\
\text{Slope of C} &= ₦\mathbf{14{,}000}\text{ per day}
\end{aligned}$$

$$\begin{aligned}
\text{Slope of D} &= \frac{\text{crash cost} - \text{normal cost}}{\text{normal time} - \text{crash time}} &&\text{put the values in} \\
\text{Slope of D} &= \frac{13{,}000 - 2{,}000}{5 - 3} &&\text{subtract, top and bottom} \\
\text{Slope of D} &= \frac{11{,}000}{2} &&\text{divide} \\
\text{Slope of D} &= ₦\mathbf{5{,}500}\text{ per day}
\end{aligned}$$

**(iii) Normal total cost (5 marks).**

$$\begin{aligned}
\text{Direct} &= C_A + C_B + C_C + C_D &&\text{put the normal costs in} \\
\text{Direct} &= 4{,}000 + 1{,}000 + 4{,}000 + 2{,}000 &&\text{add} \\
\text{Direct} &= ₦11{,}000
\end{aligned}$$

$$\begin{aligned}
\text{Total} &= \text{direct} + (\text{fixed cost per day} \times \text{days}) &&\text{put the values in} \\
\text{Total} &= 11{,}000 + (3{,}500 \times 14) &&\text{multiply} \\
\text{Total} &= 11{,}000 + 49{,}000 &&\text{add} \\
\text{Total} &= ₦\mathbf{60{,}000}
\end{aligned}$$

**Revise:** [[planning-and-scheduling/25-crashing-2|25 — Crashing 2]].

</details>

## About this mock exam

These are the questions and marks of the 2024/2025 SSG 513 paper. `scripts/diagrams/ssg513_mocks.py` works every number out again and draws the pictures.
