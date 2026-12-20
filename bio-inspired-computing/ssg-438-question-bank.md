---
id: dd07544a-57cf-4f75-aee4-6dd5612a2020
kind: reference
---

# SSG 438 Question Bank

Every question from the SSG 438 (Bio-Inspired Computing) 2020/21 paper, plus the class exercises the author collected, in one place. The questions are left unsolved on purpose, and each one points to the lesson that teaches it. For calculation questions, the final figures sit in a hidden "Check" block so you can mark your attempt without seeing the working.

**How to use this:** attempt each question closed-book, on paper, as if in the exam. Then open the Check block, and if you're off, go to the linked lesson. The value is in the attempt.

**Paper format:** the 2020/21 paper says **answer any three** of four questions: genetic algorithms, neural networks, TLBO and emergence.

Some figures on the paper could not be read. Where that happens the question says what was assumed.

---

## 2020/21 paper

### Question 1: genetic algorithms

- **(a)** Name the operators of a genetic algorithm. Which is the main reproductive operator, and how does it work? → [[artificial-intelligence/03-heuristic-search/11-genetic-algorithms|Genetic Algorithms]]

  <details><summary>Check</summary>

  Selection, crossover and mutation. Crossover is the main reproductive operator: two parents are chosen, and with probability $P_c$ a cut point is picked and the segments after it are swapped, giving two children that mix the parents' genes.

  </details>

- **(b)** Five chromosomes each hold two 5-bit genes, $T_H$ and $T_E$, decoded linearly onto $11 \le R_H \le 20$ and $14 \le R_E \le 40$. The chromosomes are $01001|10010$, $10011|10101$, $00100|01010$, $01100|10001$ and $10010|00110$. With $f = 3R_H + R_E - 2R_ER_H + 7$, where smaller is fitter, find the three fittest. → [[artificial-intelligence/03-heuristic-search/11a-genetic-algorithms-by-hand|11a — Genetic Algorithms by Hand]]

  <details><summary>Check</summary>

  $f = -715.25$, $-956.08$, $-478.64$, $-739.86$ and $-542.92$. The three fittest are chromosomes **2, 4 and 1**. State the decoding you assumed ($R = L + (U - L)d/31$).

  </details>

- **(c)** Minimise $z = x_1^2 + 2x_2^2 - x_1x_2 - x_1 + 2x_2$ with $10 \le x_1 \le 29$ and $0 \le x_2 \le 19$, using decimal-coded chromosomes ($1238|0839$ means $x_1 = 12.38$, $x_2 = 8.39$). Evaluate the initial population, select with a roulette wheel using the given random numbers, cross ($P_c = 0.85$) and mutate ($P_m = 0.20$), and report the best after two generations. → [[artificial-intelligence/03-heuristic-search/11a-genetic-algorithms-by-hand|11a]]

  <details><summary>Check</summary>

  Initial $z$: $(12.38, 8.39)$ gives 194.58; $(27.17, 3.07)$ 652.62; $(28.04, 14.54)$ 802.40; $(23.65, 9.60)$ 512.15; $(15.92, 19.15)$ 704.40. The chromosome reading $x_1 = 1.42$ is below its bound: repair it to 10, giving $(10, 17.82)$ and 582.54. Use fitness $1/(1 + z)$ for the wheel. The true minimum is $z = 82$ at $(10, 2)$, so the best should move towards it.

  </details>

### Question 2: artificial neural networks

- **(a)** Compare feedforward and feedback networks, and supervised and unsupervised training, and match the parts of a biological neuron to an artificial one. → [[bio-inspired-computing/03-biological-neural-networks|03 — Biological Neural Networks]]
- **(b)** A 2-2-1 network has inputs $I_1 = 2$, $I_2 = -1$ and weights $W_1 = 0.35$ ($I_1 \to H_1$), $W_2 = 0.42$ ($I_2 \to H_1$), $W_3 = 0.54$ ($I_1 \to H_2$), $W_4 = 0.13$ ($I_2 \to H_2$), $W_5 = 0.38$ ($H_1 \to O$), $W_6 = 0.55$ ($H_2 \to O$), as read from the figure. Find the output with a Gaussian activation ($a = 2$, $b = 2.6$, $c = 1.5$) and with a sigmoid. → [[machine-learning/08-deep-learning/02a-backpropagation-by-hand|02a — Backpropagation by Hand]]

  <details><summary>Check</summary>

  Hidden net inputs 0.28 and 0.95. Gaussian: hidden outputs 0.6047 and 1.0921, output net 0.8305, output **0.9973**. Sigmoid: hidden outputs 0.5695 and 0.7211, output **0.6486**.

  </details>

- **(c)** With the sigmoid and a target of 1, find the error and do one backpropagation step (take the learning rate as 1). → [[machine-learning/08-deep-learning/02a-backpropagation-by-hand|02a]]

  <details><summary>Check</summary>

  Error $1 - 0.6486 = 0.3514$; squared error 0.1235 (or 0.0617 with the $\tfrac{1}{2}$). Output delta 0.0801; hidden deltas 0.00746 and 0.00886. New weights: $W_5 = 0.4256$, $W_6 = 0.6077$, $W_1 = 0.3649$, $W_2 = 0.4125$, $W_3 = 0.5577$, $W_4 = 0.1211$.

  </details>

### Question 3: teaching-learning-based optimisation

- **(a)** Explain the principle of TLBO, and the terms greedy selection, learning partner and corner bounding. → [[bio-inspired-computing/08-teaching-learning-based-optimisation|08 — Teaching-Learning-Based Optimisation]]
- **(a)(iii)** A learner $X = (1.02, 0.58, 5.48, 5.98)$ is better than its partner $(6, 2, 8, 3)$. With $r = (0.09, 0.7, 0.1, 0.6)$, find its learner-phase update. → [[bio-inspired-computing/08-teaching-learning-based-optimisation|08]]

  <details><summary>Check</summary>

  $X + r(X - X_p) = (0.5718,\ -0.414,\ 5.228,\ 7.768)$.

  </details>

- **(b)** Maximise $f = 2x_1^2 - x_2^2 + x_3^2 - 2x_4^2$ with $0 \le x \le 8$, from the five starting learners and random numbers on the paper (fitnesses 16, −63, 158, −119 and 51). Do one full iteration: teacher phase, then learner phase, with bounding and greedy selection. → [[bio-inspired-computing/08-teaching-learning-based-optimisation|08]]

  <details><summary>Check</summary>

  The teacher is learner 3, $(7, 2, 8, 0)$ with $f = 158$. After one iteration the best is $(8, 1.552, 8, 0)$ with $f = 189.59$, then about $(7.589, 0.605, 7.16, 0)$ with $f \approx 166.1$. The true maximum is $(8, 0, 8, 0)$ with $f = 192$.

  </details>

### Question 4: emergence

- Define emergence and tell weak from strong emergence; explain the ways cooperation evolves and the three kinds of symbiosis; and describe self-organisation and adaptation. → [[bio-inspired-computing/01-what-bio-inspired-computing-is|01 — What Bio-Inspired Computing Is]]

---

## Class exercises

- **Particle swarm.** Maximise $f = x_1^2 - x_1x_2 + x_2^2 + 2x_1 + 4x_2 + 3$ on $-5 \le x \le 5$ with five particles, $c_1 = c_2 = 1.5$ and $w = 0.9$. → [[bio-inspired-computing/07-particle-swarm-optimisation|07 — Particle Swarm Optimisation]]

  <details><summary>Check</summary>

  The best point on the box is the corner $(-5, 5)$, with $f = 88$. The class notes give the corner $(5, 5)$ with $f = 58$, but checking all four corners shows $(-5, 5)$ is higher; a run that stops at $(5, 5)$ has settled on a local maximum.

  </details>

- **Particle swarm, minimising.** Minimise $z = x_1^3 + x_2^3 - 3x_1x_2$ with $-3 \le x_1 \le 3$ and $0 \le x_2 \le 4$. → [[bio-inspired-computing/07-particle-swarm-optimisation|07]]

  <details><summary>Check</summary>

  The interior stationary point $(1, 1)$ gives $z = -1$, but the minimum on the box is at the boundary, $(-3, 0)$, with $z = -27$.

  </details>

- **Genetic algorithm.** Minimise $f = xyz + xy + xz + yz - x - y - z$ with $2 \le x \le 5$, $5 \le y \le 10$ and $10 \le z \le 15$: population 6, 5-bit strings, roulette selection, $P_c = 0.85$ one-point crossover, $P_m = 0.20$. Then repeat with real coding and with elitism. → [[artificial-intelligence/03-heuristic-search/11a-genetic-algorithms-by-hand|11a]]

  <details><summary>Check</summary>

  The minimum is at the lower corner $(2, 5, 10)$, where $f = 163$. Use it to check the GA is moving the right way.

  </details>

---

## About this page

The questions come from the SSG 438 2020/21 paper and class exercises, reworded. Every figure in a Check block is asserted in `scripts/diagrams/bio_inspired_ssg438.py`.

Related: [[bio-inspired-computing/index|Bio-Inspired Computing]].
