---
id: 6e2c7a38-636a-4d54-bbd2-1d0bc8985dc0
---

# Arena 3: Building and Running a Single-Server Queue

**The bank model is a one-teller bank built in Arena from three modules, CREATE, PROCESS and DISPOSE, and checked against queueing theory.**

## Before you start
<!-- bite: d4a7d0d9-7501-4cc1-96a5-cee2c9b61fe2 -->

You should have read [[systems-simulation/38-arena-2|38 — Arena 2]] and [[systems-simulation/16-littles-law-and-the-mm1-queue|16 — Little's Law and the M/M/1 Queue]].

After this lesson you will be able to:

1. build a single-server queue in Arena step by step;
2. set the replication length, number of replications and base time units;
3. read Arena's output and check it against queueing theory, including the M/G/1 formula.

## What the bank model is
<!-- bite: f324629e-3cf5-4070-a8f1-c159237e2a82 -->

[[systems-simulation/38-arena-2|Lesson 38]] wrote the bank as pseudo-code. But can three modules really run a whole bank queue? This is the exam's Arena question (Q6, 2025/26) worked through: a bank with one teller. It builds the model from the pseudo-code of [[systems-simulation/38-arena-2|lesson 38]], sets up the run, then does what [[systems-simulation/34-verification-and-validation-2|lesson 34]] called comparison with known results: checking the output against a formula.

## Think of it like this
<!-- bite: 50496254-5f05-4b00-9309-64ce45d8a7b8 -->

Think of a single‑lane bridge with a toll booth. Cars appear at one end, queue at the barrier, pay, cross, and vanish at the far end. The booth operator is the resource, the payment is the service, and the whole bridge's behaviour is just: arrivals, queue, service, departure — three stations' worth of logic.

Arena's bank model is that bridge with the toll booth replaced by a teller: CREATE is the near end, PROCESS the booth, DISPOSE the far end. **Where the analogy stops working.** Cars cross at a toll booth's pace whatever the queue, while a teller's service time here is drawn from a normal distribution each visit — randomness [[systems-simulation/38-arena-2|lesson 38]]'s calendar then has to schedule entity by entity.

## Terms used in building the bank
<!-- bite: 2eac612e-e74f-49c9-817b-06b5e68cf5de -->

1. **CREATE:** This is the flowchart module bringing entities into the model in a pattern, here `EXPO(5)` minute arrivals.
2. **PROCESS:** This is the module where an entity seizes a resource, delays, and releases it in one Seize, Delay, Release action.
3. **DISPOSE:** This is the module removing entities that have finished, Arena's `TERMINATE`.
4. **Replication length:** This is how long one run lasts, the real opening hours for this terminating bank.

## Terms used in building the bank: checking
<!-- bite: 5ee12cd5-fbdf-48fe-9f37-cc97ec25c5ed -->

5. **Base time units:** This is the model's time unit, minutes here, so reports come out in matching units.
6. **Pollaczek-Khinchine formula:** This is the M/G/1 average‑wait formula $W_q = \lambda E[S^2]/(2(1-\rho))$ used to check the report.

## The bank
<!-- bite: 35ffc503-4def-4c18-a49e-20515fec0054 -->

Inter-arrival times are exponential with mean 5 minutes. Service times are normal with mean 4 and standard deviation 1 minute. One teller, first come first served. In Kendall's notation it is **M/G/1**: exponential arrivals, a general (here normal) service distribution, one server.

## Worked example 1: building the bank in seven steps
<!-- bite: 0aae7f7c-c6dc-4d30-8c1a-4788f57a860a -->

**Setup.** Build [[systems-simulation/38-arena-2|lesson 38]]'s pseudo‑code for the exam bank — `EXPO(5)` arrivals, `NORM(4, 1)` service, one teller — module by module.

1. **Drag and connect:** CREATE, PROCESS, DISPOSE in that order from Basic Process.
2. **Fill CREATE and PROCESS:** EXPO mean $5$ minutes in; PROCESS action Seize, Delay, Release with the teller resource and delay expression `NORM(4, 1)`.

## Worked example 1 continued: building it, step by step
<!-- bite: af18fd84-67d9-4f95-a58f-87bb30c0fc33 -->

1. **Drag** CREATE, PROCESS and DISPOSE from the Basic Process panel, and connect them in that order.
2. **CREATE:** time between arrivals Random (Expo), mean 5, units minutes, entities per arrival 1, maximum arrivals infinite.
3. **RESOURCE (data module):** add the teller with capacity 1.
4. **PROCESS:** action **Seize, Delay, Release**. Add the teller resource, quantity 1. Delay type Expression: `NORM(4, 1)`, units minutes.
5. **Queue:** Arena creates one for the PROCESS module automatically. The default discipline is first in, first out.
6. **Run > Setup > Replication Parameters:** set the replication length, the number of replications and the base time unit (minutes).
7. **Run,** then open the report.

## Seeing worked example 1
<!-- bite: 5169a6ed-b4d8-4a03-994a-363ed02e0a78 -->

The finished model is three connected modules.

![An Arena flowchart for the bank: a CREATE module named Customers arrive, with EXPO(5), connected to a PROCESS module named Teller serves, with seize, delay NORM(4,1) and release, connected to a DISPOSE module named Customers leave.](images/ss-arena-bank.svg)

## Worked example 2: setting the run for a bank that closes
<!-- bite: b3ccf5f5-1aa6-42b6-89d0-d3d510992441 -->

**Setup.** Decide the three run parameters before pressing Run.

1. **Replication length = the real opening hours:** the bank closes, so this is terminating ([[systems-simulation/36-output-analysis|lesson 36]]) — no warm‑up, each run starts as the real day starts.
2. **Replications $10$–$30$:** independent runs forming the random sample whose mean and half‑width the report shows.
3. **Base time units = minutes:** matching the model's units, so no hours‑for‑minutes mix‑up in the report.

## Worked example 2 continued: run parameters
<!-- bite: db4fed47-ec7b-4d08-bd1d-51d4d992e53f -->

1. **Replication length:** the bank closes, so use its real opening hours. That makes it a terminating simulation ([[systems-simulation/36-output-analysis|lesson 36]]). For long-run behaviour you would use a very long run and a warm-up period instead.
2. **Number of replications:** each is an independent run, so the results form a random sample. Ten to thirty is a typical minimum.
3. **Base time units:** match the model's units, so reports come out in minutes.

## Seeing worked example 2
<!-- bite: ab89aa1e-5152-46b1-876e-2e81616130af -->

![Arena run parameters for the closing bank: replication length set to the real opening hours because the bank closes, making it a terminating simulation; number of replications 10 to 30 independent runs forming a random sample; base time units minutes so reports come out in minutes.](images/ss-37-run-panel.svg)

## Reading the output
<!-- bite: 2d680054-fc32-400c-bff6-9e8d0a75b42f -->

Arena collects these automatically from the PROCESS module: waiting time in queue, number waiting, time in system, and resource utilisation. Use RECORD for anything else. Each average comes with its **95% half-width**, the ± around it.

Three measures, and what each is for:

1. **Average waiting time:** service quality. An average of 8 minutes may lead to adding a second teller.
2. **Utilisation:** staff workload and cost.
3. **Queue length:** space, and customer patience.

## Worked example 3: checking against theory
<!-- bite: d3d57fa2-6edb-4566-aed9-b72b3becbf29 -->

**Utilisation** should be close to mean service ÷ mean inter-arrival = 4 ÷ 5 = **0.8**.

For the wait, M/M/1 doesn't apply, because service is normal, not exponential. But the **Pollaczek-Khinchine formula** for M/G/1 does:

$$W_q = \frac{\lambda\,E[S^2]}{2(1-\rho)}$$

Here λ = 1/5 = 0.2 per minute, ρ = 0.8, and E[S²] = variance + mean² = 1 + 16 = 17. So Wq = 0.2 × 17 ÷ (2 × 0.2) = **8.5 minutes**, and by Little's law Lq = λ Wq = 0.2 × 8.5 = **1.7 customers**.

If Arena's report gives roughly these values, within its half-widths, the model passes a basic validation. This check is an extra; an exam answer may not need it.

## Seeing worked example 3
<!-- bite: 362d8fcd-6d11-4433-9104-23513431cd78 -->

![The Pollaczek-Khinchine check for the bank: arrival rate 0.2 per minute, utilisation 0.8, second moment of service 17, giving an average wait of 8.5 minutes and by Little's law an average queue of 1.7 customers, against which the Arena report is checked.](images/ss-37-pk-seeing.svg)

## Worked example 4: a fresh PK check, EXPO(8) against NORM(5, 1.5)
<!-- bite: a6c9bb9f-b871-4778-b528-1e825aefd1ef -->

**Formula.** $W_q = \lambda E[S^2]/(2(1-\rho))$ with $E[S^2] = \text{variance} + \text{mean}^2$, then $L_q = \lambda W_q$.

**Knowns:** arrivals EXPO$(8)$ minutes ($\lambda = 0.125$ per minute), service NORM$(5, 1.5)$, one server. **Want:** $\rho$, $E[S^2]$, $W_q$, $L_q = ?$

## Worked example 4 continued: the second check
<!-- bite: f416e9a3-7ce8-4b98-b83d-7a0f87ace8a7 -->

**Put in the values:** $\rho = 5/8 = \mathbf{0.625}$; $E[S^2] = 1.5^2 + 5^2 = 2.25 + 25 = \mathbf{27.25}$; $W_q = 0.125 \times 27.25/(2 \times 0.375) = 3.406/0.75 \approx \mathbf{4.54}$ minutes; $L_q = 0.125 \times 4.54 \approx \mathbf{0.57}$ customers. A report near those values, within its half‑widths, passes the same validation as worked example 3.

## Seeing worked example 4
<!-- bite: 36046f40-ef1d-4e5f-b9d2-fc83780a6c2c -->

![A fresh Pollaczek-Khinchine case with EXPO(8) arrivals and NORM(5, 1.5) service: arrival rate 0.125 per minute, utilisation 0.625, second moment 27.25, giving an average wait of 4.54 minutes and an average queue of 0.57 customers.](images/ss-37-pk-fresh.svg)

## Common pitfalls
<!-- bite: d6b1d9f7-4a6a-411c-ba62-ca687bd7bef1 -->

1. **Using M/M/1 formulas for normal service.** Use M/G/1 (Pollaczek-Khinchine), or rely on the simulation.
2. **Base time units that don't match.** The report then comes out in hours while you think in minutes.
3. **One replication.** Report the average and its half-width from several.
4. **Mismatch between run length and reality.** A terminating bank run far past closing invents evening customers who never existed (worked example 2).
5. **Checking with M/M/1 on normal service.** The $\rho^2/(1-\rho)$ queue length needs exponential service; with NORM service the PK check of worked examples 3–4 is the tool.
6. **Reading utilisation without its expectation.** $0.8$ means nothing until set against mean service over mean inter‑arrival ($4/5$ here).

The bank has one path through it. Real systems branch: some customers are turned away, some leave the line. Next lesson adds DECIDE modules, an airport security problem, and Arena's other tools.

## Limits: three modules, a long list of settings
<!-- bite: 5347634b-4b64-4aaa-b493-9cbdbbaa408b -->

- **The formula check covers only means.** Pollaczek‑Khinchine predicts average wait and queue length for M/G/1; maxima and percentiles still need the simulation's own statistics.
- **PK assumes its queue.** Exponential arrivals, one server, infinite capacity and population — [[systems-simulation/17-the-mmc-queue|lesson 17]]'s warnings apply unchanged.
- **Run settings are part of the model.** Wrong base units or a steady‑state length on a terminating bank (worked example 2) corrupt correct modules silently.

## Check your understanding
<!-- bite: bea96d6b-6363-4f3c-923a-f24816d63736 -->

Try each one before you open the answer.

1. <!-- q: exact id="e90f749c" answer="0.6" accept="60%|3/5" -->
   An Arena model has CREATE with EXPO(10) minutes and PROCESS with delay NORM(6, 2) minutes, one server. What utilisation should the report show, roughly?

   <details><summary>Answer</summary>

   About 0.6: mean service ÷ mean inter-arrival = 6 ÷ 10.

   </details>

2. <!-- q: exact id="2cff8de4" answer="5" -->
   Same model: arrivals EXPO(10), service NORM(6, 2), one server. Using the Pollaczek-Khinchine formula, what is the expected average wait in the queue, in minutes?

   <details><summary>Answer</summary>

   5 minutes. λ = 0.1, ρ = 0.6, E[S²] = 2² + 6² = 40. Wq = 0.1 × 40 ÷ (2 × 0.4) = 4 ÷ 0.8.

   </details>

3. <!-- q: mcq id="349eb507" -->
   In the PROCESS module for a teller, what should the action be?

   - [ ] Delay only
   - [ ] Seize, Delay
   - [x] Seize, Delay, Release
   - [ ] Delay, Release

   <details><summary>Answer</summary>

   Seize, Delay, Release: take the teller, serve, give the teller back. Without Release the teller would stay busy forever.

   </details>

4. <!-- q: mcq id="85712975" -->
   Arena reports an average wait of 8.3 minutes with a half-width of 0.9. What does the half-width mean?

   - [ ] The wait varied by 0.9 minutes in one run
   - [x] With 95% confidence, the true average wait is between 7.4 and 9.2 minutes
   - [ ] 0.9% of customers waited
   - [ ] The model is 0.9 minutes too slow

   <details><summary>Answer</summary>

   It is the ± of a 95% confidence interval across replications: 8.3 ± 0.9.

   </details>

5. <!-- q: open id="c7181f43" -->
   For the bank model, name three output measures and say what decision each supports.

   <details><summary>Answer</summary>

   Average waiting time, for service quality (a long wait may justify another teller). Utilisation, for staff workload and cost (very high utilisation means overwork; very low means a teller could be moved). Queue length, for space and customer patience (a long line may cause balking).

   </details>

## Check your understanding: worked problems
<!-- bite: 2869310d-1ce2-4abb-82b6-1aa009a5edf7 -->

Mean first, formula second, on each calculable one.

1. <!-- q: exact id="939fe8c6" answer="0.625" accept="5/8|62.5%" -->
   An Arena model has CREATE with EXPO$(8)$ minutes and PROCESS delay NORM$(5, 1.5)$ minutes, one server. What utilisation should the report show, roughly?

   <details><summary>Answer</summary>

   Formula: $\rho \approx$ mean service $/$ mean inter‑arrival $= 5/8 = \mathbf{0.625}$.

   </details>

2. <!-- q: exact id="766d8837" answer="4.541667" sigfigs="3" -->
   Same model: arrivals EXPO$(8)$, service NORM$(5, 1.5)$, one server. Using Pollaczek‑Khinchine, what is the expected average wait in the queue, in minutes?

   <details><summary>Answer</summary>

   Formula: $\lambda = 0.125$, $\rho = 0.625$, $E[S^2] = 1.5^2 + 5^2 = 27.25$. $W_q = 0.125 \times 27.25/(2 \times 0.375) \approx \mathbf{4.54}$ minutes.

   </details>

3. <!-- q: exact id="7b5b4bb5" answer="0.567708" sigfigs="2" -->
   Same model again: $\lambda = 0.125$ per minute and average wait $W_q \approx 4.54$ minutes. What average queue length $L_q$ should the report show?

   <details><summary>Answer</summary>

   Formula: Little's law $L_q = \lambda W_q = 0.125 \times 4.54 \approx \mathbf{0.57}$ customers.

   </details>

4. <!-- q: mcq id="ddeb6877" -->
   A bank model is set to run $10{,}000$ hours with a warm‑up period, although the real bank closes every evening and starts empty. What is wrong?

   - [ ] Nothing; longer is always better
   - [x] It is terminating: replication length should be the real opening hours starting empty, not a steady‑state marathon
   - [ ] The base time units should be hours
   - [ ] It needs more replications instead

   <details><summary>Answer</summary>

   The bank has natural daily ends, so each replication is one real day from empty (worked example 2). A $10{,}000$‑hour steady‑state run answers a question about a bank that never closes.

   </details>

## Before moving on
<!-- bite: d84c3008-492c-467c-8ae9-10b79f01321a -->

You can build, run and check a single-server queue in Arena. **Next:** [[systems-simulation/40-arena-4|40 — Arena 4]]: branching models and Arena's other tools.

## Related
<!-- bite: 16b3c7d1-dd42-4941-addb-c84f3c239077 -->

- Previous: [[systems-simulation/38-arena-2|38 — Arena 2]] — the event calendar, entity states and activity diagram.
- [[systems-simulation/index|Systems simulation map]]

## About this lesson
<!-- bite: 7544a947-4019-4bed-a21a-0a9734bf6587 -->

**Level:** Intermediate. **Covers:** building the M/G/1 bank queue in Arena, run parameters, output measures, and the utilisation and Pollaczek-Khinchine checks.

**Where it sits:** part 3 of 4 on Arena.

**Source:** the author's own SSG 517 study notes, sections 8 and 9 (Q6). The Pollaczek-Khinchine check was added in the study notes, not the class notes. The flowchart comes from `scripts/diagrams/systems_simulation.py`.

Brought to standard on 2026-12-14: a question opening line, an everyday-picture bite and numbered terms lists; four worked examples (building the bank module by module, setting terminating run parameters, the original Pollaczek‑Khinchine check — its Seeing bite also fixing this lesson's previously lonely equation — and a fresh EXPO(8)/NORM(5, 1.5) check) each pictured from `scripts/diagrams/systems_simulation.py`; pitfalls extended from three to six, a limits bite, a Previous link in Related, and a worked-problems quiz taking the lesson from 5 to 9 questions.
