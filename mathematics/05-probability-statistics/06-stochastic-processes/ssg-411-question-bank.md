---
id: d1d91898-0828-4d5e-9438-5b3893ed81cd
kind: reference
---

# SSG 411 Question Bank

Past questions for SSG 411 Stochastic Models (run as SSG 451 in some sessions, with the same paper), with worked answers. Each question points to the lesson that teaches it. Calculation answers sit in a hidden "Check" block.

**How to use this:** attempt each question closed-book, on paper, then open the Check block. If you are off, go to the linked lesson. Keep four decimal places in probabilities and give steady states as fractions as well as decimals.

**Paper format:** 1¾ to 2 hours. 2021/22 and 2023/24: any three questions. 2024/25: Question 1 and any two others. 2025/26: any four of six.

**What comes up every year:** short notes (stochastic process, Markov chain, steady state, regular and absorbing chains); a steady state for a 2- or 3-state chain; an n-step question; Poisson counts (ice cream, injuries, grocery arrivals); and a harder Poisson question (thinning, the ferry, competing exponentials). Renewal processes and replacement models are on the outline but have not appeared in these papers.

---

## 2025/26 paper

SSG 411, first semester 2025/2026 (answer any four; 2 hours). The SSG 451 paper that session was the same.

### Question 1

- **(a)** Develop a short note on the Bernoulli process. (4 marks) → [[mathematics/05-probability-statistics/06-stochastic-processes/01a-stochastic-processes-and-the-bernoulli-process|Stochastic Processes and the Bernoulli Process]]

  <details><summary>Check</summary>

  A discrete-time sequence of independent trials $X_1, X_2, \dots$, each a success (1) with the same probability $p$ or a failure (0). Pmf $p^k(1-p)^{1-k}$ for $k \in \{0, 1\}$; $E[X] = p$, $\operatorname{Var}(X) = p(1-p)$. Counting successes in $n$ trials gives the binomial; waiting for the first success gives the geometric.

  </details>

- **(b)** A Markov chain has states $\{1, 2, 3\}$ with stationary distribution $\pi = (0.2, 0.5, 0.3)$. The costs per visit are 4 units, 1 unit and 6 units for states 1, 2 and 3. Evaluate the long-run expected cost per step. (7 marks) → [[mathematics/05-probability-statistics/06-stochastic-processes/01c-steady-state-and-regular-chains|The Steady State and Regular Chains]]

  <details><summary>Check</summary>

  $\sum \pi_i c_i = 0.2(4) + 0.5(1) + 0.3(6) = 0.8 + 0.5 + 1.8 = 3.1$ units per step.

  </details>

- **(c)** A fast-food restaurant has one drive-in window. Cars arrive according to a Poisson distribution, with a mean of 2 cars every 5 minutes. The space in front of the window can accommodate at most 10 cars, including the one being served. Other cars can wait outside the space if necessary. The service time per customer is exponential, with a mean of 1.5 minutes. Evaluate: (i) the probability that the facility is idle (4 marks); (ii) the expected number of customers waiting to be served (4 marks); (iii) the expected time until a customer reaches the window to place an order (3 marks); (iv) the probability that the waiting line will exceed the 10-space capacity (3 marks). → [[operations-research/17a-finite-queues-by-hand|Finite Queues by Hand]]

  <details><summary>Check</summary>

  $\lambda = 24$, $\mu = 40$ an hour, $\rho = 0.6$; nobody is lost, so M/M/1. (i) $p_0 = 0.4$. (ii) $L_q = 0.36/0.4 = 0.9$ car. (iii) $W_q = 24/(40 \times 16) = 0.0375$ h $= 2.25$ min. (iv) $P(n > 10) = 0.6^{11} = 0.0036$.

  </details>

### Question 2

- **(a)** Differentiate between finite-state Markov chains and infinite-state Markov chains. (5 marks) → [[mathematics/05-probability-statistics/06-stochastic-processes/01c-steady-state-and-regular-chains|The Steady State and Regular Chains]]

  <details><summary>Check</summary>

  Finite: a finite list of states and a finite square transition matrix; if irreducible, a unique steady state exists (and is the long-run share of time). Infinite: countably many states, such as queue length or a random walk on the integers, described by a rule or infinite matrix; states may be transient or null recurrent, so a steady state may not exist.

  </details>

- **(b)** Assuming that the weekly demand for the sales of the ice cream packs in a tuck shop is a Poisson variable with $\lambda = 3$, evaluate the probability that the shop will sell: (i) at least 3 packs in a week; (ii) at most 7 packs in a week; (iii) more than 20 packs in a month. (4 marks each) → [[mathematics/05-probability-statistics/06-stochastic-processes/02-continuous-time-stochastic-processes|The Poisson Process]]

  <details><summary>Check</summary>

  (i) $1 - 8.5e^{-3} = 0.5768$. (ii) $\sum_{k \le 7} e^{-3}3^k/k! = 0.9881$. (iii) A month as 4 weeks, $\lambda = 12$: $1 - \sum_{k \le 20} e^{-12}12^k/k! = 0.0116$.

  </details>

- **(c)** Consider a Markov chain with state space $S = \{1, 2, 3\}$ and transition probability matrix $P = \begin{bmatrix} 0.5 & 0.3 & 0.2 \\ 0.4 & 0.4 & 0.2 \\ 0.2 & 0.5 & 0.3 \end{bmatrix}$. Evaluate the stationary distribution of $P$. (8 marks) → [[mathematics/05-probability-statistics/06-stochastic-processes/01c-steady-state-and-regular-chains|The Steady State and Regular Chains]]

  <details><summary>Check</summary>

  Solve $\pi P = \pi$, $\sum \pi_i = 1$: $\pi = (32/81,\ 31/81,\ 18/81) = (0.395,\ 0.383,\ 0.222)$. Check the third column: $0.2(32) + 0.2(31) + 0.3(18) = 6.4 + 6.2 + 5.4 = 18$. ✓

  </details>

### Question 3

- **(a)** Outline and explain Chebyshev's inequality. (6 marks) → [[mathematics/05-probability-statistics/04-random-variables-and-distributions/01e-chebyshevs-inequality|Chebyshev's Inequality]]

  <details><summary>Check</summary>

  For any $X$ with mean $\mu$ and variance $\sigma^2$, and any $k > 0$: $P(|X - \mu| \ge k\sigma) \le 1/k^2$, or $P(|X - \mu| < k\sigma) \ge 1 - 1/k^2$. It needs no knowledge of the distribution; e.g. at least 75% of values lie within $2\sigma$. Proof: Markov's inequality applied to $(X - \mu)^2$. It is a guarantee, often loose (the normal gives 95.45% within $2\sigma$).

  </details>

- **(b)** During the use of a machine for cutting labels, its probability of failure is 0.1 per use. Calculate the: (i) probability of no failure in 6 uses (3 marks); (ii) probability first failure occurs at 4th use (3 marks). → [[mathematics/05-probability-statistics/06-stochastic-processes/01a-stochastic-processes-and-the-bernoulli-process|Stochastic Processes and the Bernoulli Process]]

  <details><summary>Check</summary>

  (i) $0.9^6 = 0.5314$. (ii) Geometric: $0.9^3(0.1) = 0.0729$.

  </details>

- **(c)** Given the transition diagram of a Markov chain on $S_1, S_2, S_3$ with $S_1 \to S_1$ 0.2, $S_1 \to S_2$ 0.1, $S_1 \to S_3$ 0.7; $S_2 \to S_1$ 0.4, $S_2 \to S_2$ 0.1, $S_2 \to S_3$ 0.5; $S_3 \to S_1$ 0.3, $S_3 \to S_2$ 0.4, $S_3 \to S_3$ 0.3: (i) assess whether the Markov chain is A. irreducible (2 marks), B. aperiodic (2 marks), with justification; (ii) evaluate the steady-state (stationary) solution (9 marks). → [[mathematics/05-probability-statistics/06-stochastic-processes/01c-steady-state-and-regular-chains|The Steady State and Regular Chains]]

  <details><summary>Check</summary>

  (i) Irreducible: every state goes to every other in one step. Aperiodic: every state has a self-loop with positive probability. (ii) $\pi = (43/146,\ 35/146,\ 68/146) = (0.2945,\ 0.2397,\ 0.4658)$ (worked in full in the lesson).

  </details>

### Question 4

- **(a)** Describe a transition matrix (3 marks). **(b)** List 4 main properties of a transition matrix (6 marks). → [[mathematics/05-probability-statistics/06-stochastic-processes/01b-markov-chains-n-step-by-hand|Markov Chains: n-Step Probabilities by Hand]]

  <details><summary>Check</summary>

  A square matrix $P$ whose entry $p_{ij}$ is the one-step probability of moving from state $i$ to state $j$. Properties: square (one row and column per state); entries between 0 and 1; each row adds to 1; $P^k$ is also a transition matrix, its $(i, j)$ entry being the $k$-step probability; with a starting row vector $S_0$, $S_k = S_0P^k$.

  </details>

- **(c)** The probabilities $P_n$ of $n$ customers in the system for an M/M/1:(GD/5/∞) queue are: $P_0$ = 0.399, $P_1$ = 0.249, $P_2$ = 0.156, $P_3$ = 0.097, $P_4$ = 0.061, $P_5$ = 0.038. The arrival rate $\lambda$ is 5 customers per hour while the service rate $\mu$ is 8 customers per hour. Compute: (i) the probability that an arriving customer will be able to enter the system; (ii) the rate at which arriving customers will not be able to enter the system; (iii) the expected number in the system; (iv) the average waiting time in the queue. (4 marks each) → [[operations-research/17a-finite-queues-by-hand|Finite Queues by Hand]]

  <details><summary>Check</summary>

  (i) $1 - P_5 = 0.962$ (turned away with probability 0.038). (ii) $\lambda P_5 = 0.19$ an hour. (iii) $L = \sum nP_n = 1.286$. (iv) $\lambda_{\text{eff}} = 5(0.962) = 4.81$, $L_q = 1.286 - 0.601 = 0.685$, $W_q = 0.685/4.81 = 0.142$ h $\approx 8.5$ min.

  </details>

### Question 5

- **(a)** Describe a regular Markov chain. (4 marks) → [[mathematics/05-probability-statistics/06-stochastic-processes/01c-steady-state-and-regular-chains|The Steady State and Regular Chains]]

  <details><summary>Check</summary>

  A chain whose transition matrix has some power $P^n$ with every entry strictly positive. It then has a unique steady state with all entries positive, $P^n$ converges to a matrix with every row equal to $\pi$, the start is forgotten, and there are no absorbing states.

  </details>

- **(b)** Let $X_n$ denote the quality of the $n$th item produced by a production system, with $X_n = 0$ meaning 'good' and $X_n = 1$ meaning 'defective'. Suppose that $X_n$ evolves as a Markov chain whose transition probability matrix is $\begin{bmatrix} 0.99 & 0.01 \\ 0.12 & 0.88 \end{bmatrix}$. Evaluate the probability that the fourth item is defective given that the first item is defective. (8 marks) → [[mathematics/05-probability-statistics/06-stochastic-processes/01b-markov-chains-n-step-by-hand|Markov Chains: n-Step Probabilities by Hand]]

  <details><summary>Check</summary>

  Three steps: $(P^3)_{11}$. Row 1 of $P^2$ is $[0.2244,\ 0.7756]$; then $0.2244(0.01) + 0.7756(0.88) = 0.6848$.

  </details>

- **(c)** A Poisson distributed random variable (with mean $E(X)$ and variance equal to $\lambda$) takes the values $0, 1, \dots$ with probability $P(x = k) = e^{-\lambda}\lambda^k/k!$. Develop an expression for $E(X^2)$. (13 marks) → [[mathematics/05-probability-statistics/06-stochastic-processes/02-continuous-time-stochastic-processes|The Poisson Process]]

  <details><summary>Check</summary>

  $E[X(X-1)] = \sum_{k \ge 2} e^{-\lambda}\lambda^k/(k-2)! = \lambda^2$, and $E[X] = \lambda$, so $E[X^2] = E[X(X-1)] + E[X] = \lambda^2 + \lambda$ (full derivation in the lesson).

  </details>

### Question 6

- **(a)** Analyse the steady state of a Markov chain (4 marks). **(b)** Outline three properties of a steady state (6 marks). → [[mathematics/05-probability-statistics/06-stochastic-processes/01c-steady-state-and-regular-chains|The Steady State and Regular Chains]]

  <details><summary>Check</summary>

  A row vector $\pi$ with $\pi P = \pi$, $\sum \pi_i = 1$: one step leaves it unchanged, and for a regular chain $S_0P^n \to \pi$ from any start, so $\pi_i$ is the long-run fraction of time in state $i$. Properties: stationarity (same distribution every step); independence of the initial state; balance (probability flowing into each state equals that flowing out).

  </details>

- **(c)** In a Lagos harbour, a ferry leaves every $T$ minutes to cross a canal, where $T$ is fixed. Passengers arrive according to a Poisson process with rate $\lambda$. The ferry has ample capacity. Construct a formula for the expected total waiting time of all passengers joining a given crossing. (7 marks) → [[mathematics/05-probability-statistics/06-stochastic-processes/02a-memoryless-superposition-and-thinning|Memoryless Times, Superposition and Thinning]]

  <details><summary>Check</summary>

  Given $N(T) = k$, arrivals are uniform on $[0, T]$, each waiting $T/2$ on average. $E[W] = \sum_k k(T/2)P(N(T) = k) = (T/2)E[N(T)] = \lambda T^2/2$.

  </details>

- **(d)** Consider the ON/OFF system of a 2-way gang switch with initial state probabilities $\nu_0 = P(X_0 = 0)$, $\nu_1 = P(X_0 = 1) = 1 - \nu_0$. Evaluate the stationary distribution for the ON/OFF system, where $\nu = (\nu_0, \nu_1)$. (8 marks) → [[mathematics/05-probability-statistics/06-stochastic-processes/01c-steady-state-and-regular-chains|The Steady State and Regular Chains]]

  <details><summary>Check</summary>

  Let the switch go from 0 to 1 with probability $a$ and from 1 to 0 with probability $b$: $P = \begin{bmatrix} 1-a & a \\ b & 1-b \end{bmatrix}$. Balance $\nu_0 a = \nu_1 b$ with $\nu_0 + \nu_1 = 1$ gives $\nu = \left(\frac{b}{a+b},\ \frac{a}{a+b}\right)$, whatever the initial $\nu_0$ (for $0 < a + b < 2$).

  </details>

---

## 2024/25 paper

SSG 451/411, first semester 2024/2025 (Question 1 and any other two; 1 hr 45 min). A marking guide exists for this paper; the answers below follow it, with two corrections noted.

### Question 1

- **(a)** Write short notes on the following concepts on stochastic models: (i) Bernoulli process; (ii) non-stationary Poisson process; (iii) Markov-modulated batch Poisson process; (iv) discrete-time stochastic process. (2 marks each) → [[mathematics/05-probability-statistics/06-stochastic-processes/01a-stochastic-processes-and-the-bernoulli-process|Stochastic Processes and the Bernoulli Process]], [[mathematics/05-probability-statistics/06-stochastic-processes/02-continuous-time-stochastic-processes|The Poisson Process]]

  <details><summary>Check</summary>

  (i) Independent success/failure trials with constant $p$; pmf $p^k(1-p)^{1-k}$, mean $p$, variance $p(1-p)$. (ii) A Poisson process whose rate is a function of time $\lambda(t)$; counts in $(a, b]$ are Poisson with mean $\int_a^b \lambda(t)\,dt$; used when the arrival rate varies through the day. (iii) Arrivals come in batches at rates set by an underlying Markov phase (environment) process; it generalises the compound Poisson process with correlated inter-arrival times; used in teletraffic. (iv) $\{X(n), n = 0, 1, 2, \dots\}$, observed at separate instants, e.g. daily stock prices, population, queue length.

  </details>

- **(b)** A machine needs frequent maintenance to stay on. The maintenance occurs as a Poisson process with a rate $\mu$. Once the machine receives no maintenance for a time interval of length $h$, it breaks down. It then needs to be repaired, which takes a time Exp($\lambda$) (printed $e^{-\lambda}$), after which it goes back on. (i) Find the probability that the machine will break down before receiving its first maintenance after the machine is started (4 marks). (ii) Find the expected time for the first breakdown (4 marks). (iii) Find the proportion of time the machine is on (2 marks). → [[mathematics/05-probability-statistics/06-stochastic-processes/02a-memoryless-superposition-and-thinning|Memoryless Times, Superposition and Thinning]]

  <details><summary>Check</summary>

  (i) No maintenance in the first $h$: $P(T > h) = e^{-\mu h}$. (ii) Gaps shorter than $h$ keep the machine on; the number of such gaps before the first long one is geometric, mean $(1 - e^{-\mu h})/e^{-\mu h}$, and a short gap has mean $\big(1/\mu - (h + 1/\mu)e^{-\mu h}\big)/(1 - e^{-\mu h})$. So the time spent in short gaps is $E[W] = \dfrac{1 - \mu h e^{-\mu h} - e^{-\mu h}}{\mu e^{-\mu h}} = \dfrac{e^{\mu h} - 1 - \mu h}{\mu}$, and the first breakdown comes at $E[W] + h$ on average. (The marking guide prints $E[W]$ without the $1/\mu$; that is only right when $\mu = 1$, since $E[W]$ must be a time. A simulation with $\mu = 2$, $h = 0.5$ agrees with the version here, 0.3591.) (iii) On for $E[W] + h$, then off for $1/\lambda$: proportion $\dfrac{E[W] + h}{E[W] + h + 1/\lambda}$.

  </details>

- **(c)** If the likelihood of a tagged order form is 0.1, what is the probability that there are fewer than three tagged order forms in the sample of four? (4 marks) → [[mathematics/05-probability-statistics/06-stochastic-processes/01a-stochastic-processes-and-the-bernoulli-process|Stochastic Processes and the Bernoulli Process]]

  <details><summary>Check</summary>

  Binomial$(4, 0.1)$: $0.6561 + 0.2916 + 0.0486 = 0.9963$.

  </details>

- **(d)** The number of customers arriving at a grocery store is modeled as a Poisson process with intensity $\lambda = 10$ customers per hour. Calculate: (i) the probability that there are two customers between 10:00 and 10:20 (5 marks); (ii) the probability that there are three customers between 10:00 and 10:20 and 7 customers between 10:20 and 11 (3 marks). → [[mathematics/05-probability-statistics/06-stochastic-processes/02-continuous-time-stochastic-processes|The Poisson Process]]

  <details><summary>Check</summary>

  (i) $\lambda t = 10/3$: $e^{-10/3}(10/3)^2/2 = 0.1982$. (ii) Disjoint intervals are independent: $0.2202 \times 0.1478 = 0.0325$.

  </details>

### Question 2

- **(a)** Discuss the types of stochastic processes. (6 marks) → [[mathematics/05-probability-statistics/06-stochastic-processes/01a-stochastic-processes-and-the-bernoulli-process|Stochastic Processes and the Bernoulli Process]]

  <details><summary>Check</summary>

  Classify by time and state: discrete time and discrete state (Markov chain, random walk); discrete time and continuous state (daily closing prices); continuous time and discrete state (Poisson process, queue length); continuous time and continuous state (Brownian motion, temperature). Name and define the Markov, Poisson, Bernoulli processes and the random walk.

  </details>

- **(b)** Suppose that General Motors (GM), Ford (F) and Chrysler (C) each introduce a new SUV vehicle. General Motors keeps 85% of its customers but loses 10% to Ford and 5% to Chrysler. Ford keeps 80% of its customers but loses 10% to General Motors and 10% to Chrysler. Chrysler keeps 60% of its customers but loses 25% to General Motors and 15% to Ford. Find the distribution of the market in the long run. (4 marks) → [[mathematics/05-probability-statistics/06-stochastic-processes/01c-steady-state-and-regular-chains|The Steady State and Regular Chains]]

  <details><summary>Check</summary>

  $\pi = (26/53,\ 19/53,\ 8/53)$: GM 49.1%, Ford 35.8%, Chrysler 15.1%.

  </details>

- **(c)** A businessman parks his car illegally in the streets of Amsterdam twice a day for a period of exactly one hour. Parking surveillances occur according to a Poisson process with an average of $\lambda$ passes per hour. What is the probability of the businessman getting a fine on a given day? (5 marks) → [[mathematics/05-probability-statistics/06-stochastic-processes/02a-memoryless-superposition-and-thinning|Memoryless Times, Superposition and Thinning]]

  <details><summary>Check</summary>

  No pass in one hour: $e^{-\lambda}$. Two non-overlapping hours: no fine all day $e^{-2\lambda}$, so at least one fine $1 - e^{-2\lambda}$.

  </details>

### Question 3

- **(a)** What is a Markov chain? (2 marks) **(b)** Explain the steady state of a Markov chain. List 3 of its properties. (5 marks) → [[mathematics/05-probability-statistics/06-stochastic-processes/01b-markov-chains-n-step-by-hand|Markov Chains: n-Step Probabilities by Hand]], [[mathematics/05-probability-statistics/06-stochastic-processes/01c-steady-state-and-regular-chains|The Steady State and Regular Chains]]

  <details><summary>Check</summary>

  A process on a set of states where the next state depends only on the present one: $P(X_{n+1} = j \mid X_n = i, \text{past}) = p_{ij}$. Steady state: $\pi P = \pi$, $\sum \pi_i = 1$; properties: stationary, independent of the start (for a regular chain), balance of flows into and out of each state.

  </details>

- **(c)** An extensive survey of customers of three major cable companies (A, B and C) found: Company A will keep 71% of its customers, 12% will move to B and the rest will move to C. Company B will lose 32% of its customers to A and 34% to C. Company C will keep 96% of its customers, with half of the rest moving to A and half to B. Find the steady state vector. (8 marks) → [[mathematics/05-probability-statistics/06-stochastic-processes/01c-steady-state-and-regular-chains|The Steady State and Regular Chains]]

  <details><summary>Check</summary>

  $P = \begin{bmatrix} 0.71 & 0.12 & 0.17 \\ 0.32 & 0.34 & 0.34 \\ 0.02 & 0.02 & 0.96 \end{bmatrix}$. $\pi = (98/904,\ 41/904,\ 765/904) = (0.1084,\ 0.0454,\ 0.8462)$: C ends with about 85% of customers.

  </details>

### Question 4

- **(a)** Write short notes on the following: (i) state space; (ii) transition probability; (iii) stationarity; (iv) ergodicity. (1 mark each) → [[mathematics/05-probability-statistics/06-stochastic-processes/01a-stochastic-processes-and-the-bernoulli-process|Stochastic Processes and the Bernoulli Process]]

  <details><summary>Check</summary>

  State space: the set of possible values of the process. Transition probability: the probability of moving from one state to another in one step. Stationarity: the probability law does not change with time. Ergodicity: time averages along one long realisation equal averages over the distribution.

  </details>

- **(b)** A system has 2 server stations 1 and 2 with exponential service times of rates $\lambda_1$ and $\lambda_2$ (printed $e^{\lambda_1}$ and $e^{\lambda_2}$). Whenever a new customer arrives, any customer in the system immediately departs. Customer arrivals are at a rate $\mu$ Poisson process. Calculate: (i) what proportion of customers complete their service? (3 marks); (ii) what proportion of customers stay in the system for more than 1 time unit but do not complete the service? (2 marks) → [[mathematics/05-probability-statistics/06-stochastic-processes/02a-memoryless-superposition-and-thinning|Memoryless Times, Superposition and Thinning]]

  <details><summary>Check</summary>

  (i) $\dfrac{\lambda_1}{\lambda_1 + \mu}\cdot\dfrac{\lambda_2}{\lambda_2 + \mu}$. (ii) The customer is displaced at the next arrival $A \sim$ Exp$(\mu)$ and needs $A > 1$ while $A < T_1 + T_2$: $\int_1^\infty \mu e^{-\mu a}P(T_1 + T_2 > a)\,da = \dfrac{\mu e^{-(\mu+\lambda_1)}}{\lambda_1 + \mu} + \dfrac{\lambda_1\mu}{\lambda_2 - \lambda_1}\left(\dfrac{e^{-(\mu+\lambda_1)}}{\lambda_1 + \mu} - \dfrac{e^{-(\mu+\lambda_2)}}{\lambda_2 + \mu}\right)$. The first term is "still at station 1 at time 1, then displaced there"; the second is "moved to station 2, then displaced". (The marking guide's second term is printed with a different exponential factor; a simulation with $\lambda_1 = 1$, $\lambda_2 = 2$, $\mu = 0.5$ gives 0.132, matching the form here.)

  </details>

- **(c)** Given the transition matrix $P = \begin{bmatrix} 0.1 & 0.1 & 0.8 \\ 0.4 & 0.4 & 0.2 \\ 0.1 & 0.2 & 0.7 \end{bmatrix}$, draw the transition diagram. Hence, evaluate the equilibrium vector of the transition matrix. (6 marks) → [[mathematics/05-probability-statistics/06-stochastic-processes/01b-markov-chains-n-step-by-hand|Markov Chains: n-Step Probabilities by Hand]], [[mathematics/05-probability-statistics/06-stochastic-processes/01c-steady-state-and-regular-chains|The Steady State and Regular Chains]]

  <details><summary>Check</summary>

  The paper prints the last row as 0.1, 0.2, 0.1, which adds to 0.4, so it cannot be a transition matrix; the marking guide and class notes use 0.7, as above. Then $\pi = (14/83,\ 19/83,\ 50/83) = (0.1687,\ 0.2289,\ 0.6024)$. In the diagram, every pair of states is joined both ways and each state has a self-loop.

  </details>

### Question 5

- **(a)** What do you understand by an absorbing Markov chain? (2 marks) **(b)** List 3 properties and 3 examples each of an absorbing Markov chain. (6 marks) → [[mathematics/05-probability-statistics/06-stochastic-processes/01d-absorbing-chains|Absorbing Markov Chains]]

  <details><summary>Check</summary>

  A chain with at least one absorbing state ($p_{ii} = 1$) that can be reached from every state. Properties: the absorbing state has a self-loop of probability 1 and no outgoing arrows; once entered it is never left; absorption happens with probability 1; the chain is not regular. Examples: gambler's ruin; birth-death process with extinction at 0; random walk with absorbing barriers.

  </details>

- **(c)** Mice in a certain experiment involving a choice between path A and B are observed to have the following pattern: of those who choose path A one day, 30% choose path A the next day and 70% choose path B, while of those who choose path B one day, 80% choose path B the next day and 20% choose path A. Suppose 50% of the mice choose path A on Monday and 50% choose path B. Calculate: (i) what percentages of the mice choose each path on Tuesday? (4 marks); (ii) what portion of the mice will choose path A each day and path B in the long run? (3 marks) → [[mathematics/05-probability-statistics/06-stochastic-processes/01b-markov-chains-n-step-by-hand|Markov Chains: n-Step Probabilities by Hand]], [[mathematics/05-probability-statistics/06-stochastic-processes/01c-steady-state-and-regular-chains|The Steady State and Regular Chains]]

  <details><summary>Check</summary>

  (i) $[0.5, 0.5]P = [0.25, 0.75]$: 25% A, 75% B. (ii) $\pi_A = 0.2/(0.7 + 0.2) = 2/9 = 0.2222$, $\pi_B = 7/9 = 0.7778$.

  </details>

---

## 2023/24 paper

SSG 411, first semester 2023/2024 (answer any three; 2 hours).

### Question 1

- **(a)** What do you understand by a steady state solution? (3 marks) → [[mathematics/05-probability-statistics/06-stochastic-processes/01c-steady-state-and-regular-chains|The Steady State and Regular Chains]]

  <details><summary>Check</summary>

  A distribution $\pi$ with $\pi P = \pi$ and $\sum \pi_i = 1$: a step of the chain leaves it unchanged, and for a regular chain it is the limit of $S_0P^n$ from any start and the long-run share of time in each state.

  </details>

- **(b)** A market analyst is interested in whether consumers prefer Dell or Gateway computers. Two market surveys taken one year apart reveal the following: 10% of Dell owners had switched to Gateway and the rest continued with Dell; 35% of Gateway owners had switched to Dell and the rest continued with Gateway. (i) Calculate the probability of owning a Dell computer after 5 years (4 marks). (ii) Calculate the probability of owning a Gateway computer after 5 years (4 marks). (iii) Find the steady state solution (9 marks). → [[mathematics/05-probability-statistics/06-stochastic-processes/01b-markov-chains-n-step-by-hand|Markov Chains: n-Step Probabilities by Hand]], [[mathematics/05-probability-statistics/06-stochastic-processes/01c-steady-state-and-regular-chains|The Steady State and Regular Chains]]

  <details><summary>Check</summary>

  $P = \begin{bmatrix} 0.90 & 0.10 \\ 0.35 & 0.65 \end{bmatrix}$. $P^5$: from a Dell owner $[0.789,\ 0.211]$; from a Gateway owner $[0.739,\ 0.261]$. Steady state: $\pi = (0.35/0.45,\ 0.10/0.45) = (7/9,\ 2/9) = (0.778,\ 0.222)$.

  </details>

### Question 2

- **(a)** Assuming that the weekly demand for the sales of the ice cream packs in a tuck shop is a Poisson variable with $\lambda = 3$, find the probability that the shop will sell (i) at least 3 packs in a week (3 marks); (ii) at most 7 packs in a week (3 marks); (iii) more than 20 packs in a month (4 marks). → [[mathematics/05-probability-statistics/06-stochastic-processes/02-continuous-time-stochastic-processes|The Poisson Process]]

  <details><summary>Check</summary>

  0.5768; 0.9881; 0.0116 (month as 4 weeks, $\lambda = 12$).

  </details>

- **(b)** An insurance company classifies drivers as low-risk if they are accident-free for 1 year. Past records indicate that 98% of the drivers in the low-risk category (R) one year will remain in that category the next year, and 78% of the drivers who are not in the low-risk category (R′) one year will be in the low-risk category the next year. Given that 90% of the drivers in the community are in the low-risk category this year: (i) draw the transition diagram (2 marks); (ii) what is the probability that a driver chosen at random from the community will be in the low-risk category next year? (2 marks); (iii) what is the probability that a driver chosen at random from the community will be in the low-risk category in the year after the next? (2 marks) → [[mathematics/05-probability-statistics/06-stochastic-processes/01b-markov-chains-n-step-by-hand|Markov Chains: n-Step Probabilities by Hand]]

  <details><summary>Check</summary>

  (i) R loops with 0.98 and goes to R′ with 0.02; R′ goes to R with 0.78 and loops with 0.22. (ii) $0.9(0.98) + 0.1(0.78) = 0.96$. (iii) $0.96(0.98) + 0.04(0.78) = 0.972$.

  </details>

- **(c)** The number of injuries per week for a smart chip factory follows a Poisson distribution with $\lambda = 0.5$. Find the probability that in a particular week, less than two accidents occur. (4 marks) → [[mathematics/05-probability-statistics/06-stochastic-processes/02-continuous-time-stochastic-processes|The Poisson Process]]

  <details><summary>Check</summary>

  $e^{-0.5}(1 + 0.5) = 0.9098$.

  </details>

### Question 3

- **(a)** Write short notes on (i) Markov chain; (ii) transition matrix; (iii) absorbing Markov chain; (iv) regular Markov chain. (8 marks) **(b)** List 4 properties of a regular Markov chain. (4 marks) → [[mathematics/05-probability-statistics/06-stochastic-processes/01b-markov-chains-n-step-by-hand|Markov Chains: n-Step Probabilities by Hand]], [[mathematics/05-probability-statistics/06-stochastic-processes/01c-steady-state-and-regular-chains|The Steady State and Regular Chains]], [[mathematics/05-probability-statistics/06-stochastic-processes/01d-absorbing-chains|Absorbing Markov Chains]]

  <details><summary>Check</summary>

  Markov chain: next state depends only on the present. Transition matrix: square, entries $p_{ij} \in [0, 1]$, rows add to 1. Absorbing chain: at least one state with $p_{ii} = 1$, reachable from every state. Regular chain: some $P^n$ all positive. Properties of a regular chain: unique steady state with positive entries; $P^n \to$ rows all $\pi$; the start is forgotten; no absorbing states (ergodic).

  </details>

- **(c)** Customers arrive at a store at the rate of 10 per hour. Each is either male or female with a probability of ½. Assume that exactly 10 women entered within a given hour (say 10 am to 11 am). (i) Compute the probability that exactly 10 men also entered (5 marks). (ii) Compute the probability that at least 20 customers have entered (3 marks). → [[mathematics/05-probability-statistics/06-stochastic-processes/02a-memoryless-superposition-and-thinning|Memoryless Times, Superposition and Thinning]]

  <details><summary>Check</summary>

  Thinning: men are Poisson(5), independent of women. (i) $e^{-5}5^{10}/10! = 0.0181$. (ii) At least 10 men: $1 - \sum_{k=0}^{9} e^{-5}5^k/k! = 0.0318$.

  </details>

### Question 4

- **(a)** What is a stochastic process? (1 mark) → [[mathematics/05-probability-statistics/06-stochastic-processes/01a-stochastic-processes-and-the-bernoulli-process|Stochastic Processes and the Bernoulli Process]]

  <details><summary>Check</summary>

  A family of random variables $\{X(t), t \in T\}$ indexed by time: a mathematical model of something that evolves by chance.

  </details>

- **(b)** In the harbor of Lagos, a ferry leaves every $T$ minutes to cross a canal, where $T$ is fixed. Passengers arrive according to a Poisson process with rate $\lambda$. The ferry has ample capacity. What is the expected total waiting time of all passengers joining a given crossing? (6 marks) → [[mathematics/05-probability-statistics/06-stochastic-processes/02a-memoryless-superposition-and-thinning|Memoryless Times, Superposition and Thinning]]

  <details><summary>Check</summary>

  $\lambda T^2/2$ (each of the $\lambda T$ expected passengers waits $T/2$ on average, by uniformity).

  </details>

- **(c)** Two competing real estate companies are trying to buy all the farms in a particular area for future housing development. Each year, 10% of the farmers sell to company A each year, 40% sell to company B and the remainder continue farming. Neither company ever sells any of the farms they purchase. (i) Draw a transition diagram for this Markov process and determine whether the associated Markov chain is absorbing (6 marks). (ii) Write a transition matrix in standard form (2 marks). (iii) If neither company owns any farms at the beginning of this competitive buying process, estimate the percentage of farms that each company will purchase in the long run (5 marks). → [[mathematics/05-probability-statistics/06-stochastic-processes/01d-absorbing-chains|Absorbing Markov Chains]]

  <details><summary>Check</summary>

  (i) A and B are absorbing and reachable from F, so the chain is absorbing. (ii) Order A, B, F: $\begin{bmatrix} 1 & 0 & 0 \\ 0 & 1 & 0 \\ 0.1 & 0.4 & 0.5 \end{bmatrix}$. (iii) $F = (1 - 0.5)^{-1} = 2$, $FR = [0.2,\ 0.8]$: A buys 20%, B 80%.

  </details>

### Question 5

- **(a)** What is a Poisson process? (2 marks) → [[mathematics/05-probability-statistics/06-stochastic-processes/02-continuous-time-stochastic-processes|The Poisson Process]]

  <details><summary>Check</summary>

  A counting process $N(t)$ with $N(0) = 0$, independent increments, and $N(s + t) - N(s) \sim$ Poisson$(\lambda t)$; equivalently, independent exponential gaps with rate $\lambda$.

  </details>

- **(b)** The number of customers arriving at a grocery store can be modeled by a Poisson process with intensity $\lambda = 10$ customers per hour. (i) Find the probability that there are 2 customers between 10.00am and 10.20am (4 marks). (ii) Find the probability that there are 3 customers between 10.00 and 10.20 and 7 customers between 10.20 and 11am (3 marks). → [[mathematics/05-probability-statistics/06-stochastic-processes/02-continuous-time-stochastic-processes|The Poisson Process]]

  <details><summary>Check</summary>

  (i) 0.1982. (ii) 0.0325.

  </details>

- **(c)** Outline 3 features of a transition diagram. (3 marks) → [[mathematics/05-probability-statistics/06-stochastic-processes/01b-markov-chains-n-step-by-hand|Markov Chains: n-Step Probabilities by Hand]]

  <details><summary>Check</summary>

  States as nodes; transitions as directed arrows (only where $p_{ij} > 0$, with self-loops for $p_{ii} > 0$); labels giving the transition probabilities (rates in continuous time). Arrows leaving a node add to 1.

  </details>

- **(d)** On the Island of Joy, the weather each day is classified as sunny, cloudy or rainy. The next day's weather depends only on the weather of the present day and not on the weather of the previous days. If the present day is sunny, the next day will be sunny, cloudy or rainy with respective probabilities 0.70, 0.10 and 0.20. The transition probabilities are 0.50, 0.25 and 0.25 when the present day is cloudy and they are 0.40, 0.30 and 0.30 when the present day is rainy. How often is the weather sunny, cloudy and rainy over a long period of time? (8 marks) → [[mathematics/05-probability-statistics/06-stochastic-processes/01c-steady-state-and-regular-chains|The Steady State and Regular Chains]]

  <details><summary>Check</summary>

  $\pi = (90/151,\ 26/151,\ 35/151) = (0.596,\ 0.172,\ 0.232)$.

  </details>

---

## 2021/22 paper

SSG 451, first semester 2021/2022 (answer any three; 2 hours).

### Question 1

- **(a)** In the harbor of Lagos, a ferry leaves every $T$ minutes to cross a canal, where $T$ is fixed. Passengers arrive according to a Poisson process with rate $\lambda$. The ferry has ample capacity. What is the expected total waiting time of all passengers joining a given crossing? (4 marks) → [[mathematics/05-probability-statistics/06-stochastic-processes/02a-memoryless-superposition-and-thinning|Memoryless Times, Superposition and Thinning]]

  <details><summary>Check</summary>

  $\lambda T^2/2$.

  </details>

- **(b)** Island of Joy weather (sunny, cloudy, rainy), with the same transition probabilities as in 2023/24 Question 5(d). How often is the weather sunny, cloudy and rainy over a long period of time? (10 marks) → [[mathematics/05-probability-statistics/06-stochastic-processes/01c-steady-state-and-regular-chains|The Steady State and Regular Chains]]

  <details><summary>Check</summary>

  $\pi = (90/151,\ 26/151,\ 35/151) = (0.596,\ 0.172,\ 0.232)$.

  </details>

- **(c)** Let $X_n$ denote the quality of the $n$th item produced by a production system with $X_n = 0$ meaning 'good' and $X_n = 1$ meaning 'defective'. Suppose that $X_n$ evolves as a Markov chain whose transition probability matrix is $\begin{bmatrix} 0.99 & 0.01 \\ 0.12 & 0.88 \end{bmatrix}$. What is the probability that the fourth item is defective given that the first item is defective? (6 marks) → [[mathematics/05-probability-statistics/06-stochastic-processes/01b-markov-chains-n-step-by-hand|Markov Chains: n-Step Probabilities by Hand]]

  <details><summary>Check</summary>

  $(P^3)_{11} = 0.6848$.

  </details>

### Question 2

- **(a)** The insurance question of 2023/24 Question 2(b): (i) draw the transition diagram (3 marks); (ii) the probability of being low-risk next year (5 marks); (iii) the year after the next (5 marks). → [[mathematics/05-probability-statistics/06-stochastic-processes/01b-markov-chains-n-step-by-hand|Markov Chains: n-Step Probabilities by Hand]]

  <details><summary>Check</summary>

  0.96 and 0.972.

  </details>

- **(b)** The number of injuries per week for a smart chip factory follows a Poisson distribution with $\lambda = 0.5$. Find the probability that in a particular week, less than two accidents occur. (7 marks) → [[mathematics/05-probability-statistics/06-stochastic-processes/02-continuous-time-stochastic-processes|The Poisson Process]]

  <details><summary>Check</summary>

  0.9098.

  </details>

### Question 3

- **(a)** What is a Markov chain? (2 marks) **(b)** Write the transition probability matrix of the diagram: A→A 0.6, A→B 0.2, A→C 0.2; B→A 0.9, B→B 0.02, B→C 0.08; C→A 0.4, C→C 0.6. (3 marks) **(c)** Find the first three powers of that transition matrix. (9 marks) → [[mathematics/05-probability-statistics/06-stochastic-processes/01b-markov-chains-n-step-by-hand|Markov Chains: n-Step Probabilities by Hand]]

  <details><summary>Check</summary>

  $M = \begin{bmatrix} 0.6 & 0.2 & 0.2 \\ 0.9 & 0.02 & 0.08 \\ 0.4 & 0 & 0.6 \end{bmatrix}$, $M^2 = \begin{bmatrix} 0.62 & 0.124 & 0.256 \\ 0.59 & 0.1804 & 0.2296 \\ 0.48 & 0.08 & 0.44 \end{bmatrix}$, $M^3 = \begin{bmatrix} 0.586 & 0.12648 & 0.28752 \\ 0.6082 & 0.121608 & 0.270192 \\ 0.536 & 0.0976 & 0.3664 \end{bmatrix}$.

  </details>

- **(d)** Given that a transition matrix $B = \begin{bmatrix} 0.1 & 0.2 & 0.7 \\ 0.3 & 0.1 & 0.6 \\ 0.2 & 0.1 & 0.7 \end{bmatrix}$, evaluate the equilibrium vector of $B$. (7 marks) → [[mathematics/05-probability-statistics/06-stochastic-processes/01c-steady-state-and-regular-chains|The Steady State and Regular Chains]]

  <details><summary>Check</summary>

  $\pi = (21/109,\ 13/109,\ 75/109) = (0.1927,\ 0.1193,\ 0.6881)$.

  </details>

### Question 4

- **(a)** What is a stochastic process? (3 marks) → [[mathematics/05-probability-statistics/06-stochastic-processes/01a-stochastic-processes-and-the-bernoulli-process|Stochastic Processes and the Bernoulli Process]]

  <details><summary>Check</summary>

  A family of random variables $\{X(t), t \in T\}$ indexed by time, with a state space of possible values; discrete- or continuous-time according to $T$.

  </details>

- **(b)** The ice-cream question of 2023/24 Question 2(a): at least 3 packs in a week, at most 7 in a week, more than 20 in a month. (4 marks each) → [[mathematics/05-probability-statistics/06-stochastic-processes/02-continuous-time-stochastic-processes|The Poisson Process]]

  <details><summary>Check</summary>

  0.5768; 0.9881; 0.0116.

  </details>

- **(c)** For $T = \begin{bmatrix} 0 & 0.7 & 0.3 \\ 0.8 & 0 & 0.2 \\ 0.4 & 0.6 & 0 \end{bmatrix}$, draw the transition diagram and find $T^2$. (5 marks) → [[mathematics/05-probability-statistics/06-stochastic-processes/01b-markov-chains-n-step-by-hand|Markov Chains: n-Step Probabilities by Hand]]

  <details><summary>Check</summary>

  No self-loops; arrows between every pair. $T^2 = \begin{bmatrix} 0.68 & 0.18 & 0.14 \\ 0.08 & 0.68 & 0.24 \\ 0.48 & 0.28 & 0.24 \end{bmatrix}$, all positive, so the chain is regular (its steady state is $(0.4, 0.4, 0.2)$).

  </details>

---

## Related

- [[mathematics/05-probability-statistics/06-stochastic-processes/01-markov-chains|Stochastic Processes]]: the general tour of Markov chains, random walks and queues
- [[mathematics/05-probability-statistics/index|Probability and Statistics map]]
