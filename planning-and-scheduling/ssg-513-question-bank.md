---
id: 1a6880fc-6200-4c32-bb80-410cdb4eb583
kind: reference
---

# SSG 513 Question Bank

Every question from the SSG 513 (Techniques of Planning and Scheduling) papers the author collected, in one place. The questions are left unsolved on purpose, and each one points to the lesson that teaches it. For calculation questions, the final figures sit in a hidden "Check" block so you can mark your attempt without seeing the working.

**How to use this:** attempt each question closed-book, on paper, as if in the exam. Then open the Check block, and if you're off, go to the linked lesson. The value is in the attempt.

**Paper format:** the 2025/26 paper says **answer any four questions out of six**, 25 marks each, in 2 hours 30 minutes. The papers before it say **answer Question 1 and any two others**, with Question 1 worth 40 marks and the others 30. The 2025/26, 2024/25 and 2023/24 papers are worked in full as Mock Exams 1 to 3 on the [[old-unilag-systems-engineering/500l/ssg-513-techniques-of-planning-and-scheduling|SSG 513 course page]].

**The most repeated items, so learn these cold:** the PERT A to J table (three papers), the A to D crash table (four papers), the four precedence relationships (five papers), the three-point estimate with a diagram (four papers), the resource short notes (four papers), the characteristics of a project (four papers), and the level-of-activity diagram (four papers).

---

## 2019/20 paper

### Question 1 (40 marks): resource-constrained scheduling

- **(a)** Explain the significance of resource-constraining in project scheduling. (4) → [[planning-and-scheduling/28-resources-2|28 — Resources 2]]
- **(b)** Define ACTRES, ROT, scaled SAF, RAF and CAF. (10) → [[planning-and-scheduling/30-priority-rules-1|30 — Priority Rules 1]] and [[planning-and-scheduling/31-priority-rules-2|31 — Priority Rules 2]]
- **(c)** Eight development tasks (A to H, with PERT times and Type 1 and Type 2 staff needs; available 8 and 10; w = 0.6). Compute RAF, SAF, scaled CAF, and schedule with Brooks' algorithm. (26) → [[planning-and-scheduling/31-priority-rules-2|31]] and [[planning-and-scheduling/33-brooks-algorithm-2|33]]

  <details><summary>Check</summary>

  Priority order D and H (100), E, C, B, G, F, A. Brooks' schedule ends at 30.83 weeks, against 13.33 unconstrained.

  </details>

### Question 2 (30 marks)

- **(a)** Short notes: resource allocation, resource loading, resource scheduling. → [[planning-and-scheduling/27-resources-1|27 — Resources 1]]
- **(b)** List the four dependency relationships in precedence diagramming (FS, SS, FF, SF). → [[planning-and-scheduling/12-precedence-relationships-1|12 — Precedence Relationships 1]]
- **(c)** Crash table: A (3 days, crash 1, N4,000 to N14,000), B after A (7 to 3, N1,000 to N11,000), C after A (4 to 2, N4,000 to N18,000), D after C (5 to 2, N2,000 to N13,000). Fixed cost N4,500 per day. Draw the network, find the normal duration, the cost slopes and the normal total cost. (14) → [[planning-and-scheduling/25-crashing-2|25 — Crashing 2]]

  <details><summary>Check</summary>

  Normal 12 days (A-C-D). Slopes A 5,000, B 2,500, C 7,000, D 3,667. Normal total N65,000. Crashing D twice gives the minimum, N63,333 at 10 days.

  </details>

### Question 3 (30 marks)

- **(a)** Explain the work breakdown structure. → [[planning-and-scheduling/06-work-breakdown-structure|06 — The Work Breakdown Structure]]
- **(b)** Laralek project (AON). Draw the network and find ES, EF, LS, LF, the critical path and the duration. Activities (days): A 0; B 10, C 5 and F 2 after A; D 14 and E 10 after F; G 12 after D and E; H 1 after G; I 1 after B; J 5 after C; K 0.5 after I and J; L 2 after B; M 1 after I and L; N 0.5 after H, K and M; O 0.5 after N. → [[planning-and-scheduling/15-critical-path-method-2|15]] and [[planning-and-scheduling/18-critical-path-method-5|18]]

  <details><summary>Check</summary>

  30 days, critical path A-F-D-G-H-N-O. Floats: B 16, C 18.5, E 4, I 17, J 18.5, K 17.5, L 16, M 16.

  </details>

### Question 4 (30 marks)

- **(a)** Outline the ten knowledge areas. (10) → [[planning-and-scheduling/05-pmbok-2|05 — PMBOK 2]]
- **(b)** Explain five characteristics of a project. → [[planning-and-scheduling/01-what-a-project-is|01 — What a Project Is]]
- **(c)** Workload of a team (names and hours given on the paper; note the clash in its wording). → [[planning-and-scheduling/27-resources-1|27 — Resources 1]]
- **(d)** With a diagram, explain the level of activity of the five process groups. → [[planning-and-scheduling/04-pmbok-1|04 — PMBOK 1]]

### Question 5 (30 marks)

- **(a)** Explain the three-point estimate, with a diagram. → [[planning-and-scheduling/19-pert-1|19 — PERT 1]]
- **(b)** PERT network A to J (a, m, b: A 1,2,3; B 1,1,1 after A; C 2,6,10 after A; D 1,4,7 after A; E 2,2,2 after B; F 4,5,6 after C; G 1,3,5 after D; H 2,8,14 after C and G; I 4,6,8 after E; J 3,3,3 after F, I and H). Find the expected time, the critical path, and the probability of finishing in 21 days, in 20% more than expected and in 50% more than expected. → [[planning-and-scheduling/20-pert-2|20 — PERT 2]]

  <details><summary>Check</summary>

  $T_e = 20$ days on A-D-G-H-J; $V_p = 5.556$, $\sigma = 2.357$. $P(21) \approx 0.66$; $P(24) \approx 0.955$; $P(30) \approx 1$.

  </details>

---

## 2020/21 marking scheme

The question paper itself isn't in the author's files, only the marking scheme, so the wording here is rebuilt from it.

### Question 1: CPM and crashing

A network START-P-Q-...-Y-END, crashed to meet a deadline. → [[planning-and-scheduling/25-crashing-2|25 — Crashing 2]]

<details><summary>Check</summary>

Critical path START-P-Q-S-T-W-X-Y-END, 6.4 time units. Crash X by 0.5, P by 0.1, W by 0.1 and T by 0.1, in order of lowest crash ratio, for an extra $17.5 thousand.

</details>

### Question 2: PERT, power plant

Expected times A 15.33, B 9.67, C 11.83, D 10.17, E 29.50, F 12.17, G 37.33, H 48.33, I 12.50, J 6.17, K 6.17 (network on the paper). Find the critical path, its variance, and the probability of finishing in 77 weeks, in 82 weeks, and between the two. → [[planning-and-scheduling/20-pert-2|20 — PERT 2]]

<details><summary>Check</summary>

B-D-H-J-K, $T_e = 80.5$ weeks; variance $1.00 + 6.25 + 2.78 + 0.25 + 0.25 = 10.53$, $\sigma = 3.25$. P(77) = 0.140, P(82) = 0.678, between = 0.538. (The marking scheme's 15.03 and its probabilities are wrong.)

</details>

### Question 3: precedence relationships

A 3; B 1 after A; C 2 after A; D 4 after B; E 1 after C; F 1 after C; G 4 after D and E; H 3 after G and F. Find the duration with plain logic, then with FS(A,B) = 2, SS(A,C) = 4, SS(B,D) = 2, SF(C,E) = 3, FF(C,F) = 5, SS(D,G) = 1, SF(F,H) = 8. → [[planning-and-scheduling/13-precedence-relationships-2|13 — Precedence Relationships 2]]

<details><summary>Check</summary>

15 days plain (A-B-D-G-H); 18 days with the relationships, new critical path A-C-F-H.

</details>

### Question 4: resource-constrained scheduling

Activities P to W, w = 0.4, available Type 1 = 10, Type 2 = 12 (data on the paper). Compute scaled CAF and schedule with Brooks' algorithm. → [[planning-and-scheduling/31-priority-rules-2|31]] and [[planning-and-scheduling/33-brooks-algorithm-2|33]]

<details><summary>Check</summary>

Expected times P 3.67, Q 3.00, R 9.83, S 6.17, T 2.00, U 15.83, V 2.00, W 7.67; 21.17 weeks unconstrained. Scaled CAF: P 89.89, Q 68.09, R 63.46, S 33.07, T 63.61, U 67.53, V 100.00, W 52.77, so the order is V, P, Q, U, T, R, W, S. The scheme's table ends at 31.34 weeks; with the question's own figures it is 29.33 (the scheme gives S a Type 1 need of 7, the question 0).

</details>

---

## 2023/24 paper

### Question 1 (40 marks)

- **(a)** Explain the significance of resource-constraining. (4) → [[planning-and-scheduling/28-resources-2|28 — Resources 2]]
- **(b)** Software project crashing: A 5 (crash 4, 100 to 200); B after A 3 (2, 300 to 350); C after A 2 (1, 200 to 325); D after B and C 2 (1, 250 to 300); E after C 1 (1, 400); F after D 4 (2, 500 to 900); G after E 4 (2, 150 to 350). Costs in N'000, fixed cost N100,000. Find the normal direct cost, normal duration, full-crash duration and cost, and the minimum-cost duration. → [[planning-and-scheduling/26-crashing-3|26 — Crashing 3]]

  <details><summary>Check</summary>

  Normal: N1,900k direct, 14 days (A-B-D-F), total N3,300k. Full crash: 9 days. Minimum total N3,200k at 12 days (or 11), reading the fixed cost as per day.

  </details>

### Question 2 (30 marks)

- **(a)** Resource short notes. → [[planning-and-scheduling/27-resources-1|27]]
- **(b)** The four dependency relationships in precedence diagramming (FS, SS, FF, SF). → [[planning-and-scheduling/12-precedence-relationships-1|12]]
- **(c)** The A to D crash table (A 4/2, B 8/5, C 5/4, D 5/3; costs as in [[planning-and-scheduling/25-crashing-2|lesson 25]]; fixed N3,500 per day). → [[planning-and-scheduling/25-crashing-2|25 — Crashing 2]]

  <details><summary>Check</summary>

  Normal 14 days (A-C-D), slopes A 5,000, B 3,333, C 14,000, D 5,500, normal total N60,000. No critical slope is below N3,500, so crashing never lowers the total.

  </details>

### Question 3 (30 marks)

- **(a)** Explain rolling wave planning. (4) → [[planning-and-scheduling/07-rolling-wave-planning-and-reserves|07]]
- **(b)** Distinguish management reserve from contingency reserve. (3) → [[planning-and-scheduling/07-rolling-wave-planning-and-reserves|07]]
- **(c)** Craneburg AOA network: 1-2 = 0, 1-3 = 11, 1-4 = 6, 2-4 = 5, 3-5 = 7, 3-6 = 5, 4-6 = 9, 4-7 = 10, 4-8 = 12, 5-6 = 2, 6-8 = 8, 6-9 = 12, 7-8 = 4, 8-9 = 8. Find ES, EF, LS, LF, float and the critical path. → [[planning-and-scheduling/16-critical-path-method-3|16 — Critical Path Method 3]]

  <details><summary>Check</summary>

  36 days, critical path 1-3-5-6-8-9.

  </details>

### Question 4 (30 marks)

- **(a)** Level of activity of the five process groups, with a diagram. → [[planning-and-scheduling/04-pmbok-1|04]]
- **(b)** Five characteristics of a project. → [[planning-and-scheduling/01-what-a-project-is|01]]
- **(c)** Large construction AOA network, events 1 to 23 (data on the paper). Treat the durations shown as "-" (11-22, 16-19, 18-19) as dummies. → [[planning-and-scheduling/10-network-diagrams-3|10]] and [[planning-and-scheduling/16-critical-path-method-3|16]]

  <details><summary>Check</summary>

  66 days, critical path 1-2-15-16-17-22-23. Next longest: 1-2-15-18-21-22-23 (56) and 1-2-12-14-22-23 (45). Event 22 is the big merge, where eight arrows meet.

  </details>

### Question 5 (30 marks)

- **(a)** Explain the three-point estimate, with a diagram. → [[planning-and-scheduling/19-pert-1|19]]
- **(b)** Cost PERT: A 80, 100, 150; B 40, 50, 75; C 200, 200, 200; D 50, 60, 60; E 30, 40, 60 (naira). Find the mean and variance of the total cost, and the probability it lies between N450 and N500. → [[planning-and-scheduling/22-pert-4|22 — PERT 4]]

  <details><summary>Check</summary>

  Mean N457.50, variance 197.92, σ = 14.07; P(450 to 500) ≈ 0.70.

  </details>

- **(c)** The PERT A to J network. → [[planning-and-scheduling/20-pert-2|20]] (Check as in 2019/20 Question 5b.)

---

## 2024/25 paper

### Question 1 (40 marks)

- **(a)** Explain the triple constraint. → [[planning-and-scheduling/03-the-triple-constraint|03]]
- **(b)** Compare CPM and PERT. (4) → [[planning-and-scheduling/23-cpm-and-pert-compared|23]]
- **(c)** Dangote refinery maintenance AOA network, in hours: A 1-2 24; B 2-3 16; C 2-6 16; D 2-8 40; E 2-9 24; F 3-4 16; G 3-5 8; H 4-5 dummy; I 5-7 6; J 6-7 dummy; K 6-14 12; L 7-14 36; M 8-14 8; N 9-10 16; O 9-13 4; P 10-11 16; Q 10-12 24; R 11-12 dummy; S 12-13 8; T 13-14 16; U 14-15 8. Find the critical path, duration and every activity's times and float. → [[planning-and-scheduling/16-critical-path-method-3|16]]

  <details><summary>Check</summary>

  120 hours, critical path A-E-N-Q-S-T-U. Next longest: A-E-N-P-R-S-T-U at 112. Floats: B, F, H, I, L 14; C, J 36; D, M 40; G 22; K 60; O 44; P, R 8.

  </details>

- **(d)** Project scoring model, Score = (P(success) + 2 × Payoff) / Cost, for twelve projects (data on the paper). Choose the best three as the project manager. → [[planning-and-scheduling/34-project-scoring-models|34]]

  <details><summary>Check</summary>

  Projects 4 (4.96), 6 (4.22) and 3 (4.13); project 5 (4.10) is a very close fourth.

  </details>

### Question 2 (30 marks)

- **(a)** Characteristics of a project. → [[planning-and-scheduling/01-what-a-project-is|01]]
- **(b)** The five process groups. → [[planning-and-scheduling/04-pmbok-1|04]]
- **(c)** The four dependency relationships in precedence diagramming (FS, SS, FF, SF). → [[planning-and-scheduling/12-precedence-relationships-1|12]]
- **(d)** PERT with a = t² − t, m = t, b = t² + t: find the expected time, standard deviation and the probability of finishing by t² + 2t. → [[planning-and-scheduling/22-pert-4|22]]

  <details><summary>Check</summary>

  $T_e = (t^2 + 2t)/3$, $\sigma = t/3$, probability $\Phi(2(t + 2))$.

  </details>

### Question 3 (30 marks)

- **(a)** Short notes on network terms (activity, event, critical path, WBS). → [[planning-and-scheduling/08-network-diagrams-1|08]], [[planning-and-scheduling/15-critical-path-method-2|15]] and [[planning-and-scheduling/06-work-breakdown-structure|06]]
- **(b)** E-library PERT project, eleven activities A to K (estimates on the paper, columns labelled a, b, C). Find the critical path and the probability that all paths finish by $T_e + 2$. → [[planning-and-scheduling/21-pert-3|21 — PERT 3]]

  <details><summary>Check</summary>

  B-E-G-H-J-K, $T_e = 23$ days, $V_p = 4.0$. All four paths by 25 days: $0.9857 \times 0.8875 \times 0.8413 \times 0.9727 \approx 0.716$.

  </details>

### Question 4 (30 marks)

- **(a)** Explain the three-point estimate. → [[planning-and-scheduling/19-pert-1|19]]
- **(b)** Software development network: A 3, B 5, C 7 (no predecessors); D 8 after A; E 5 after B; F 5 after C; G 4 after E; H 5 after F; I 6 after D; J 4 after G and H (weeks). → [[planning-and-scheduling/18-critical-path-method-5|18]]

  <details><summary>Check</summary>

  21 weeks, critical path C-F-H-J.

  </details>

### Question 5 (30 marks)

- **(a)** Resource short notes. → [[planning-and-scheduling/27-resources-1|27]]
- **(b)** Workload: Josiah 6 days at 8 hours; Oluwatobi and Ginika 2 hours a day less, for 4 and 5 days; Jesuseun half Josiah's hours, for 3 days. → [[planning-and-scheduling/27-resources-1|27]]

  <details><summary>Check</summary>

  114 hours (24 + 12 + 30 + 48).

  </details>

- **(c)** The A to D crash table (as 2023/24 Question 2c). → [[planning-and-scheduling/25-crashing-2|25]]

---

## 2025/26 paper

This paper changed the format: **answer any four questions out of six**, 25 marks each. It is worked in full in [[old-unilag-systems-engineering/500l/ssg-513-mock-exam-1|Mock Exam 1]].

### Question 1 (25 marks)

- **(a)** Seven characteristics of a project. (5) → [[planning-and-scheduling/01-what-a-project-is|01]]
- **(b)** Explain rolling wave planning. (4) → [[planning-and-scheduling/07-rolling-wave-planning-and-reserves|07]]
- **(c)** Four engineers work $x$ days at $(h + 2)$ hours, $(x - 1)$ days at $(h - 1)$ hours, $(x + 2)$ days at $h/2$ hours and $(x + 3)$ days at $(h + 4)$ hours. Find the total workload $W$ in terms of $x$ and $h$, then $h$ in terms of $x$ when $W = 200$. (10) → [[planning-and-scheduling/27-resources-1|27]]

  <details><summary>Check</summary>

  $W = 3.5xh + 5x + 3h + 13$, and $h = (374 - 10x)/(7x + 6)$.

  </details>

- **(d)** Level of activity, with a diagram. (6) → [[planning-and-scheduling/04-pmbok-1|04]]

### Question 2 (25 marks)

- **(a)** The three-point estimate, with a diagram. (6) → [[planning-and-scheduling/19-pert-1|19]]
- **(b)** PERT with a parameter $t$. (6) → [[planning-and-scheduling/22-pert-4|22]] (Check as in 2024/25 Question 2d.)
- **(c)** The PERT A to J network. (13) → [[planning-and-scheduling/20-pert-2|20]] (Check as in 2019/20 Question 5b.)

### Question 3 (25 marks)

- **(a)** Short notes: resource scheduling, allocation and loading. (6) → [[planning-and-scheduling/27-resources-1|27]]
- **(b)** The network of 2023/24 Question 3c, now with a node diagram as well as the arrow diagram. (19) → [[planning-and-scheduling/16-critical-path-method-3|16]]

### Question 4 (25 marks)

- **(a)** Define ACTRES, ROT, scaled SAF, scaled RAF and scaled CAF. (5) → [[planning-and-scheduling/30-priority-rules-1|30]] and [[planning-and-scheduling/31-priority-rules-2|31]]
- **(b)** The eight development tasks: scaled RAF, scaled SAF, scaled CAF and Brooks' algorithm. (20) → [[planning-and-scheduling/31-priority-rules-2|31]] and [[planning-and-scheduling/33-brooks-algorithm-2|33]] (Check as in 2019/20 Question 1c.)

### Question 5 (25 marks)

- **(a)** The triple constraint. (5) → [[planning-and-scheduling/03-the-triple-constraint|03]]
- **(b)** The A to D crash table, with a fixed cost of N4,500 per day. (11) → [[planning-and-scheduling/25-crashing-2|25]] (Check as in 2019/20 Question 2c.)
- **(c)** The Ota-Idiroko bridge, eleven activities A to K: the duration, and the probability that all paths finish by $T_e + 2$. (9) → [[planning-and-scheduling/21-pert-3|21]] (The same numbers as 2024/25 Question 3b.)

### Question 6 (25 marks)

- **(a)** The significance of resource-constraining. (3) → [[planning-and-scheduling/28-resources-2|28]]
- **(b)** Four dependency relationships in precedence diagramming. (4) → [[planning-and-scheduling/12-precedence-relationships-1|12]]
- **(c)** The software project crashing question. (18) → [[planning-and-scheduling/26-crashing-3|26]] (Check as in 2023/24 Question 1b.)

---

## Class exercises and assignments

Each one is worked in full inside the lesson that teaches its method, as a lesson exercise.

- **Class Exercise 1 (draw AOA and AON):** → [[planning-and-scheduling/08-network-diagrams-1|08]] (boxes) and [[planning-and-scheduling/09-network-diagrams-2|09]] (arrows).
- **Class Exercise 2 (fence and gate):** → [[planning-and-scheduling/15-critical-path-method-2|15]]. <details><summary>Check</summary>12 days, A-B-D-F-G-H.</details>
- **Class Exercise 3:** → [[planning-and-scheduling/14-critical-path-method-1|14]]. <details><summary>Check</summary>18 days, A-C-E-G-H.</details>
- **Class Exercise 4:** → [[planning-and-scheduling/18-critical-path-method-5|18]]. <details><summary>Check</summary>20 days, B-C-D-E-G-I.</details>
- **Assignment 1 Q1 (also Class Exercise 5; arrow diagram, events 0 to 6):** → [[planning-and-scheduling/17-critical-path-method-4|17]], and [[planning-and-scheduling/10-network-diagrams-3|10]] for the dummy. <details><summary>Check</summary>19 days; 0-1-4-6 and 0-1-2-4-6 are both critical, through the dummy 1-2.</details>
- **Assignment 1 Q2:** the Laralek network (2019/20 Question 3b) → [[planning-and-scheduling/18-critical-path-method-5|18]].
- **Assignment 2 (computer installation, columns a, b, m):** → [[planning-and-scheduling/21-pert-3|21]] (worked in full), using [[planning-and-scheduling/20-pert-2|20]]'s method. <details><summary>Check</summary>Expected times A 5.17, B 8.00, C 4.00, D 2.00, E 2.33, F 4.33, G 2.00, H 4.17. Critical path B-D-F-H, $T_e = 18.5$ weeks, $V_p = 1.25$, $P(20 \text{ weeks}) \approx 0.91$.</details>

---

## Part 1: Projects and project management — new practice

### Buying back three days

→ [[planning-and-scheduling/03-the-triple-constraint|03 — The Triple Constraint]]

**A project is planned at N600,000 over 12 days, scope fixed. The deadline moves to 9 days, and overtime costs N45,000 for each day saved. What is the new cost, and which constraint moved?**

<details><summary>Solution</summary>

Days to buy: $12 - 9 = 3$. Extra cost: $3 \times 45{,}000 = ₦135{,}000$. New cost: $600{,}000 + 135{,}000 = \mathbf{₦735{,}000}$. Scope was held and time was cut, so cost paid — the triple constraint in one line of arithmetic.

**Revise:** [[planning-and-scheduling/03-the-triple-constraint|03 — The Triple Constraint]]

</details>

### The level-of-activity humps

→ [[planning-and-scheduling/04-pmbok-1|04 — PMBOK 1]]

**Explain the shape of the level-of-activity diagram for the five process groups, hump by hump.**

<details><summary>Solution</summary>

Initiating is a short burst at the very start. Planning rises fast just after and is heavy early, never quite stopping because plans get revised. Executing builds to the largest hump in the middle, where most effort and money go. Monitoring and Controlling runs alongside from planning to the end, rising and falling with executing because there is most to check when most work happens. Closing is a short burst at the end. The humps overlap; they are not five boxes in a row.

**Revise:** [[planning-and-scheduling/04-pmbok-1|04 — PMBOK 1]]

</details>

### Calibrating the X-ray machine

→ [[planning-and-scheduling/05-pmbok-2|05 — PMBOK 2]]

**A hospital's new X-ray machine must be calibrated so its images meet the hospital's standard before patients are scanned. Which knowledge area is being managed, and why?**

<details><summary>Solution</summary>

**Quality.** The decision manages whether the work meets its requirements and standards — the images must match the hospital's standard. It is not Communications (no information duty is described) and not Scope (the deliverable is already fixed; this is checking it against its standard).

**Revise:** [[planning-and-scheduling/05-pmbok-2|05 — PMBOK 2]]

</details>

---

## Part 2: Breaking down the work — new practice

### Rolling a branch cost up

→ [[planning-and-scheduling/06-work-breakdown-structure|06 — The Work Breakdown Structure]]

**Under one WBS branch, three activities are estimated at N60,000, N85,000 and N115,000. What is the branch total, in naira?**

<details><summary>Solution</summary>

A branch total is the sum of its children: $60{,}000 + 85{,}000 + 115{,}000 = \mathbf{₦260{,}000}$. The project total is then the sum of branch totals, built bottom-up rather than guessed.

**Revise:** [[planning-and-scheduling/06-work-breakdown-structure|06 — The Work Breakdown Structure]]

</details>

### The baseline with two reserves

→ [[planning-and-scheduling/07-rolling-wave-planning-and-reserves|07 — Rolling Wave Planning and Reserves]]

**A project's base plan costs N2,400,000. A contingency reserve of N240,000 for identified risks sits inside the baseline, and a management reserve is held outside it. What is the cost baseline, in naira?**

<details><summary>Solution</summary>

Baseline $=$ base $+$ contingency $= 2{,}400{,}000 + 240{,}000 = \mathbf{₦2{,}640{,}000}$. Only contingency joins the baseline; the management reserve stays outside it until senior management releases it.

**Revise:** [[planning-and-scheduling/07-rolling-wave-planning-and-reserves|07 — Rolling Wave Planning and Reserves]]

</details>

### What the dictionary must say

→ [[planning-and-scheduling/06-work-breakdown-structure|06 — The Work Breakdown Structure]]

**A WBS box reads only "Painting". What should its dictionary entry state, and why does it matter?**

<details><summary>Solution</summary>

The entry states the element's scope, deliverables and activities — here which surfaces, how many coats, what colour and finish, what is excluded — plus dates, resources and done-when criteria. It matters because a vague box name is where scope arguments are born: without the dictionary, "painting" to the painter and "painting" to the owner are different jobs that only collide at handover.

**Revise:** [[planning-and-scheduling/06-work-breakdown-structure|06 — The Work Breakdown Structure]]

</details>

---

## Part 3: Network diagrams — new practice

### Start-to-start timing

→ [[planning-and-scheduling/12-precedence-relationships-1|12 — Precedence Relationships 1]]

**Activity P starts on day 2. Activity Q is linked by SS(P,Q) = 4. On what day can Q start at the earliest?**

<details><summary>Solution</summary>

Day **6**: $2 + 4$, counted from P's *start*. SS ties Q's start to P's start, not its finish.

**Revise:** [[planning-and-scheduling/12-precedence-relationships-1|12 — Precedence Relationships 1]]

</details>

### A mini precedence network

→ [[planning-and-scheduling/13-precedence-relationships-2|13 — Precedence Relationships 2]]

**A takes 5 days and starts the project. B takes 4 days with SS(A,B) = 3. C takes 2 days with FS(B,C) = 2. How long does the project take?**

<details><summary>Solution</summary>

B starts at $0 + 3 = 3$ and finishes at $7$. C starts at $7 + 2 = 9$ and finishes at $\mathbf{11}$ **days**. The SS link let B start two days before A finished, and the FS lag on C added the rest.

**Revise:** [[planning-and-scheduling/13-precedence-relationships-2|13 — Precedence Relationships 2]]

</details>

### Drilling waits for a permit

→ [[planning-and-scheduling/11-types-of-dependency|11 — Types of Dependency]]

**A project cannot start drilling until the state government issues an environmental permit. Classify this dependency.**

<details><summary>Solution</summary>

**External and mandatory.** External, because the issuer sits outside the team's control; mandatory, because the law requires the permit — the reverse order is legally impossible. One wait, two types: necessity and control are different questions.

**Revise:** [[planning-and-scheduling/11-types-of-dependency|11 — Types of Dependency]]

</details>

---

## Part 4: The critical path method — new practice

### A forward pass with a merge

→ [[planning-and-scheduling/14-critical-path-method-1|14 — Critical Path Method 1]]

**A project: A 3 days (no predecessor), B 2 days (after A), C 6 days (after A), D 4 days (after B and C). What is D's earliest start, and the project time?**

<details><summary>Solution</summary>

A runs $0$–$3$; B runs $3$–$5$; C runs $3$–$9$. D waits for both, so $ES_D = \max(5, 9) = \mathbf{9}$, and the project time is $9 + 4 = \mathbf{13}$ **days**.

**Revise:** [[planning-and-scheduling/14-critical-path-method-1|14 — Critical Path Method 1]]

</details>

### Float on an arrow diagram

→ [[planning-and-scheduling/16-critical-path-method-3|16 — Critical Path Method 3]]

**An arrow network has activities 1-2 = 4, 1-3 = 5, 2-4 = 3 and 3-4 = 2 (days). What is the float of activity 2-4?**

<details><summary>Solution</summary>

Event $2$ is at $4$; event $4$ is at $\max(4 + 3,\ 5 + 2) = 7$. Activity $2$-$4$: $ES = 4$ (tail event $2$), $LF = 7$ (head event $4$), so $LS = 7 - 3 = 4$ and float $= LS - ES = \mathbf{0}$. It is critical.

**Revise:** [[planning-and-scheduling/16-critical-path-method-3|16 — Critical Path Method 3]]

</details>

### Reading the longest path

→ [[planning-and-scheduling/15-critical-path-method-2|15 — Critical Path Method 2]]

**A network's complete paths are 14, 17 and 9 days long. What is the project time, and which path is critical?**

<details><summary>Solution</summary>

The project time is the longest path length, $\mathbf{17}$ **days**, and the $17$-day path is the critical path. The shorter paths hold $3$ and $8$ days of float respectively — shared along each path, not owned per activity.

**Revise:** [[planning-and-scheduling/15-critical-path-method-2|15 — Critical Path Method 2]]

</details>

---

## Part 5: PERT — new practice

### Expected time and variance

→ [[planning-and-scheduling/19-pert-1|19 — PERT 1]]

**An activity has a = 3, m = 7 and b = 15 days. Find its expected time and variance.**

<details><summary>Solution</summary>

$t_e = (3 + 4 \times 7 + 15)/6 = 46/6 \approx \mathbf{7.67}$ **days**. $\sigma = (15 - 3)/6 = 2$, so $V = 2^2 = \mathbf{4}$.

**Revise:** [[planning-and-scheduling/19-pert-1|19 — PERT 1]]

</details>

### A probability from a Z score

→ [[planning-and-scheduling/20-pert-2|20 — PERT 2]]

**A project's critical path has expected time 40 days and variance 16. Given Φ(1.5) = 0.9332, what is the probability of finishing within 46 days?**

<details><summary>Solution</summary>

$\sigma = \sqrt{16} = 4$, so $Z = (46 - 40)/4 = 1.5$ and $P = \Phi(1.5) = \mathbf{0.9332}$, about $93\%$.

**Revise:** [[planning-and-scheduling/20-pert-2|20 — PERT 2]]

</details>

### Two paths, both must finish

→ [[planning-and-scheduling/21-pert-3|21 — PERT 3]]

**Two independent paths have means 30 days (variance 4) and 32 days (variance 1). Given Φ(2) = 0.9772, what is the probability both finish within 34 days?**

<details><summary>Solution</summary>

Path 1: $Z = (34 - 30)/2 = 2$, $P = 0.9772$. Path 2: $Z = (34 - 32)/1 = 2$, $P = 0.9772$. Both, treated as independent: $0.9772 \times 0.9772 \approx \mathbf{0.9549}$ — lower than either path alone, because there are two ways to be late.

**Revise:** [[planning-and-scheduling/21-pert-3|21 — PERT 3]]

</details>

---

## Part 6: Crashing — new practice

### A fresh cost slope

→ [[planning-and-scheduling/24-crashing-1|24 — Crashing 1]]

**An activity normally takes 7 days and costs N2,500. Crashed, it takes 4 days and costs N6,100. What is its cost slope, in naira per day?**

<details><summary>Solution</summary>

$(6{,}100 - 2{,}500)/(7 - 4) = 3{,}600/3 = \mathbf{₦1{,}200}$ **per day** — cost difference over time difference, naira per day.

**Revise:** [[planning-and-scheduling/24-crashing-1|24 — Crashing 1]]

</details>

### Crashing a two-activity chain

→ [[planning-and-scheduling/25-crashing-2|25 — Crashing 2]]

**A takes 4 days (N2,000; crash 2 days, N2,600), then B takes 5 days (N3,000; crash 3 days, N3,400). Indirect cost is N250 per day. What duration gives the lowest total cost, and what is it?**

<details><summary>Solution</summary>

Slopes: A $300$/day, B $200$/day. Normal: $9$ days, direct $5{,}000$, total $5{,}000 + 250 \times 9 = 7{,}250$. Crash B (cheapest, $200 < 250$) twice: $8$ days, total $7{,}200$; $7$ days, total $\mathbf{7{,}150}$. Next only A at $300 > 250$ remains, so stop: **7 days at N7,150**.

**Revise:** [[planning-and-scheduling/25-crashing-2|25 — Crashing 2]]

</details>

### The cheapest way through a tie

→ [[planning-and-scheduling/26-crashing-3|26 — Crashing 3]]

**Three paths are tied as critical. Activity P (slope N180/day) lies on all three. Q (N90/day) lies on path 1 only and R (N120/day) on paths 2 and 3 only. What is the cheapest cost to cut one day off the project?**

<details><summary>Solution</summary>

**N180/day, by crashing P.** P alone shortens all three paths for $180$. The alternative bundle — Q plus R, covering all three paths between them — costs $90 + 120 = 210$. Compare bundles, not single slopes, once paths tie.

**Revise:** [[planning-and-scheduling/26-crashing-3|26 — Crashing 3]]

</details>

---

## Part 7: Resources — new practice

### A team's workload

→ [[planning-and-scheduling/27-resources-1|27 — Resources 1]]

**Kunle works 4 days at 9 hours a day. Funmi works 2 hours a day less than Kunle, for 5 days. Bisi works half of Kunle's daily hours, for 4 days. What is the team's total workload, in hours?**

<details><summary>Solution</summary>

Convert first: Funmi $9 - 2 = 7$ h/day; Bisi $9/2 = 4.5$ h/day. Kunle $4 \times 9 = 36$; Funmi $5 \times 7 = 35$; Bisi $4 \times 4.5 = 18$. Total $\mathbf{89}$ **hours**.

**Revise:** [[planning-and-scheduling/27-resources-1|27 — Resources 1]]

</details>

### RAF for a fresh activity

→ [[planning-and-scheduling/30-priority-rules-1|30 — Priority Rules 1]]

**An activity takes 5 weeks and needs 4 of 8 available Type 1 workers and 4 of 10 available Type 2 workers. What is its RAF?**

<details><summary>Solution</summary>

$RAF = (1/5)(4/8 + 4/10) = (1/5)(0.5 + 0.4) = \mathbf{0.18}$ — shares of what is available, totalled, divided by duration.

**Revise:** [[planning-and-scheduling/30-priority-rules-1|30 — Priority Rules 1]]

</details>

### Brooks with a skip

→ [[planning-and-scheduling/32-brooks-algorithm-1|32 — Brooks' Algorithm 1]]

**One resource: 6 workers. A (3 days, 4 workers, priority 1st), B (2 days, 3 workers, priority 2nd) and C (4 days, 2 workers, priority 3rd) all have no predecessors. With Brooks' algorithm, when does the project finish?**

<details><summary>Solution</summary>

At $0$: A fits (free $2$); B needs $3$, held; C needs $2$, fits (free $0$). A finishes at $3$ (free $4$): B starts, runs $3$–$5$. C ran $0$–$4$. Finish: day $\mathbf{5}$.

**Revise:** [[planning-and-scheduling/32-brooks-algorithm-1|32 — Brooks' Algorithm 1]]

</details>

---

## Part 8: Other planning tools — new practice

### Scoring a fresh candidate

→ [[planning-and-scheduling/34-project-scoring-models|34 — Project Scoring Models]]

**A project has P(success) = 0.85, payoff N9 million and cost N4.5 million. What is its score with Score = (P + 2 × Payoff) / Cost?**

<details><summary>Solution</summary>

$(0.85 + 18)/4.5 = 18.85/4.5 \approx \mathbf{4.19}$.

**Revise:** [[planning-and-scheduling/34-project-scoring-models|34 — Project Scoring Models]]

</details>

### Earned value, behind and over

→ [[planning-and-scheduling/39-earned-value|39 — Earned Value]]

**A project has PV = N200k, EV = N170k and AC = N190k. Find the schedule variance and the cost performance index, in thousands of naira for the variance.**

<details><summary>Solution</summary>

$SV = 170 - 200 = \mathbf{-30}$ (behind schedule). $CPI = 170/190 \approx \mathbf{0.89}$ (over budget: $89$ kobo of work per naira spent).

**Revise:** [[planning-and-scheduling/39-earned-value|39 — Earned Value]]

</details>

### A line-of-balance finish

→ [[planning-and-scheduling/35-bar-charts-line-of-balance-and-time-location-charts|35 — Bar Charts, Line of Balance and Time-Location Charts]]

**On a line-of-balance chart, the walls trade starts in week 2 and completes 1.25 houses per week. In which week does it finish the 10th house?**

<details><summary>Solution</summary>

Week $\mathbf{10}$: start offset $2 + 10/1.25 = 2 + 8 = 10$.

**Revise:** [[planning-and-scheduling/35-bar-charts-line-of-balance-and-time-location-charts|35 — Bar Charts, Line of Balance and Time-Location Charts]]

</details>

---

## About this question bank

Rebuilt from the author's SSG 513 study notes, section 9, which collect the 2019/20, 2023/24 and 2024/25 papers, the 2020/21 marking scheme, the class exercises and both assignments. Every figure in the Check blocks was recomputed in code, not copied from a marking scheme; where a scheme disagrees, the bank says so. The Part 1–8 sections at the end add new practice questions written from the lessons, with worked solutions; their figures are asserted in `scripts/diagrams/planning_scheduling.py` like the lessons'.
